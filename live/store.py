"""PostgreSQL 17 + pgvector 0.8.1. Chỉ bootstrap() cần quyền quản trị."""

import json
import math
import os
from contextlib import contextmanager

import psycopg
from psycopg import sql
from psycopg.conninfo import conninfo_to_dict


def _vector(values: list[float]) -> str:
    if len(values) != 768 or not all(type(x) in (int, float) and math.isfinite(x) for x in values):
        raise ValueError("Cần 768 tọa độ hữu hạn")
    if not any(values):
        raise ValueError("Cosine không xác định cho vector 0")
    # Truyền chuỗi dưới dạng tham số %s::vector. Không nội suy vào SQL.
    return json.dumps(values, allow_nan=False, separators=(",", ":"))


def _reader_dsn() -> str:
    dsn = os.environ["COURSE_READER_DSN"]
    params = conninfo_to_dict(dsn)
    if (params.get("dbname") != "course_lab" or params.get("user") != "course_sen"
            or not params.get("password")):
        raise ValueError("Cần DSN của course_sen trên course_lab kèm mật khẩu")
    return dsn


def _connect(dsn: str):
    return psycopg.connect(dsn, connect_timeout=5, prepare_threshold=None,
                           options="-c statement_timeout=15000 -c search_path=pg_catalog,public")


def bootstrap(records: list[dict], vectors: list[list[float]]) -> None:
    """Chỉ chạy một lần trên cluster lab mới. Lỗi bất kỳ sẽ rollback toàn bộ."""
    if len(records) != len(vectors):
        raise ValueError("Mỗi bản ghi cần đúng một vector")
    if not {(r["tenant"] == "sen", r["active"]) for r in records} >= {
        (True, True), (True, False), (False, True)
    }:
        raise ValueError("Cần bản hiện hành, bản hết hiệu lực và bản thuộc tổ chức khác")

    admin = os.environ["COURSE_ADMIN_DSN"]
    reader = conninfo_to_dict(_reader_dsn())
    params = conninfo_to_dict(admin)
    if any(params.get(key) != reader.get(key) for key in ("host", "port", "dbname")):
        raise ValueError("Hai DSN phải cùng trỏ tới course_lab")
    with _connect(admin) as db:
        if db.info.dbname != "course_lab" or db.info.server_version // 10000 != 17:
            raise RuntimeError("Chỉ khởi tạo course_lab trên PostgreSQL 17")
        if db.execute("""
            SELECT EXISTS (SELECT FROM pg_roles WHERE rolname = 'course_sen')
                OR EXISTS (SELECT FROM pg_tables WHERE schemaname NOT IN
                           ('pg_catalog', 'information_schema'))
        """).fetchone()[0]:
            raise RuntimeError("Cần cluster lab mới, đã có role hoặc bảng")
        db.execute("CREATE EXTENSION IF NOT EXISTS vector WITH SCHEMA public VERSION '0.8.1'")
        if db.execute("SELECT extversion FROM pg_extension WHERE extname='vector'").fetchone() != ("0.8.1",):
            raise RuntimeError("Lab dùng pgvector 0.8.1")

        # CREATE ROLE không nhận bind parameter. libpq tạo verifier trước khi gửi.
        verifier = db.pgconn.encrypt_password(
            reader["password"].encode(), b"course_sen", b"scram-sha-256"
        )
        db.execute(sql.SQL("""
            CREATE ROLE course_sen LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE
                NOINHERIT NOREPLICATION NOBYPASSRLS PASSWORD {}
        """).format(sql.Literal(verifier.decode("ascii"))))
        db.execute("REVOKE TEMPORARY ON DATABASE course_lab FROM PUBLIC")
        db.execute("CREATE SCHEMA course")
        db.execute("""
            CREATE TABLE course.documents (
                tenant text NOT NULL, id text NOT NULL, version integer NOT NULL,
                active boolean NOT NULL, body text NOT NULL,
                terms tsvector GENERATED ALWAYS AS (to_tsvector('simple', body)) STORED,
                embedding vector(768) NOT NULL,
                PRIMARY KEY (tenant, id, version)
            )
        """)
        db.execute("CREATE UNIQUE INDEX one_active ON course.documents (tenant,id) WHERE active")
        with db.cursor() as cur:
            cur.executemany("""
                INSERT INTO course.documents (tenant,id,version,active,body,embedding)
                VALUES (%s,%s,%s,%s,%s,%s::vector)
            """, [(r["tenant"], r["id"], r["version"], r["active"], r["text"], _vector(v))
                  for r, v in zip(records, vectors, strict=True)])
        db.execute("CREATE INDEX terms_gin ON course.documents USING gin (terms)")
        db.execute("CREATE INDEX docs_hnsw ON course.documents USING hnsw (embedding vector_cosine_ops)")
        db.execute("ANALYZE course.documents")
        db.execute("ALTER TABLE course.documents ENABLE ROW LEVEL SECURITY")
        db.execute("ALTER TABLE course.documents FORCE ROW LEVEL SECURITY")
        db.execute("""
            CREATE POLICY sen_active ON course.documents FOR SELECT TO course_sen
            USING (current_user = 'course_sen' AND tenant = 'sen' AND active)
        """)
        db.execute("GRANT USAGE ON SCHEMA course TO course_sen")
        db.execute("GRANT SELECT ON course.documents TO course_sen")


@contextmanager
def _reader(*, probe_write=False):
    with _connect(_reader_dsn()) as db:
        db.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ")
        if not probe_write:
            db.execute("SET TRANSACTION READ ONLY")
        ok = db.execute("""
            SELECT current_database() = 'course_lab'
                AND session_user = 'course_sen' AND current_user = 'course_sen'
                AND row_security_active('course.documents'::regclass)
        """).fetchone()[0]
        if not ok:
            raise RuntimeError("Sai DB, sai role hoặc RLS không hoạt động")
        # Cố ý đọc không kèm WHERE để phát hiện chính sách quá rộng trên fixture nhỏ.
        count, allowed = db.execute("""
            SELECT count(*), bool_and(tenant = 'sen' AND active) FROM course.documents
        """).fetchone()
        if not count or not allowed:
            raise RuntimeError("Phạm vi đọc không đúng với fixture")
        yield db


_LEXICAL = """
    SELECT id, version, body FROM course.documents, plainto_tsquery('simple', %s) AS q
    WHERE terms @@ q ORDER BY ts_rank_cd(terms, q) DESC, id LIMIT %s
"""
_EXACT = """
    SELECT id, version, body FROM course.documents
    ORDER BY embedding <=> %s::vector, id LIMIT %s
"""
_ANN = """
    SELECT id, version, body FROM course.documents
    ORDER BY embedding <=> %s::vector LIMIT %s
"""


def _rrf(*rankings):
    scores = {}
    for ranking in rankings:
        for rank, row in enumerate(ranking, start=1):
            scores[row] = scores.get(row, 0.0) + 1 / (60 + rank)
    return sorted(scores, key=lambda row: (-scores[row], row[0]))


def search(query: str, vector: list[float], k: int = 3, mode: str = "hybrid") -> list[dict]:
    if mode not in ("lexical", "dense", "hybrid") or type(k) is not int or not 1 <= k <= 20:
        raise ValueError("Chọn lexical/dense/hybrid và k từ 1 đến 20")
    limit = 2 * k if mode == "hybrid" else k
    with _reader() as db:
        if mode != "dense":
            lexical = db.execute(_LEXICAL, (query, limit)).fetchall()
        if mode != "lexical":
            db.execute("SET LOCAL enable_indexscan = off")
            dense = db.execute(_EXACT, (_vector(vector), limit)).fetchall()
        if mode == "hybrid":
            rows = _rrf(lexical, dense)
        else:
            rows = dense if mode == "dense" else lexical
    return [dict(id=key, version=version, text=body) for key, version, body in rows[:k]]


def confirm(doc_id: str, version: int, text: str) -> bool:
    """Dùng một snapshot mới trước khi phát. Mọi ngoại lệ cũng phải chặn phát."""
    with _reader() as db:
        return db.execute("""
            SELECT EXISTS (SELECT FROM course.documents
                           WHERE id = %s AND version = %s AND body = %s)
        """, (doc_id, version, text)).fetchone()[0]


def _scans(plan: dict):
    if plan.get("Actual Loops", 0) > 0 and plan.get("Relation Name") == "documents":
        yield plan
    for child in plan.get("Plans", []):
        yield from _scans(child)


def checks(query: str, vector: list[float]) -> dict:
    """Đo trên cùng một snapshot. Không đưa plan, vector, câu hỏi hay tài liệu vào báo cáo."""
    k = 3
    args = (_vector(vector), k)
    with _reader(probe_write=True) as db:
        try:
            with db.transaction():  # savepoint để chỉ rollback phép thử bị từ chối
                db.execute("UPDATE course.documents SET active = active WHERE false")
        except psycopg.errors.InsufficientPrivilege:
            pass
        else:
            raise RuntimeError("Quyền UPDATE đang mở")
        postgres, pgvector = db.execute("""
            SELECT current_setting('server_version'), extversion
            FROM pg_extension WHERE extname = 'vector'
        """).fetchone()
        lexical_count = len(db.execute(_LEXICAL, (query, k)).fetchall())
        explain = "EXPLAIN (ANALYZE, FORMAT JSON) "
        db.execute("SET LOCAL enable_indexscan = off")
        db.execute("SET LOCAL enable_bitmapscan = off")
        plan = db.execute(explain + _EXACT, args).fetchone()[0][0]["Plan"]
        if not any(p["Node Type"] == "Seq Scan" for p in _scans(plan)):
            raise RuntimeError("Chưa chứng minh quét chính xác")
        exact = {row[:2] for row in db.execute(_EXACT, args)}

        db.execute("SET LOCAL enable_indexscan = on")
        db.execute("SET LOCAL enable_seqscan = off")
        # Nếu chỉ tắt Seq Scan, planner vẫn có thể chọn B-tree rồi Sort.
        db.execute("SET LOCAL enable_sort = off")
        db.execute("SET LOCAL hnsw.iterative_scan = strict_order")
        plan = db.execute(explain + _ANN, args).fetchone()[0][0]["Plan"]
        if not any(p.get("Index Name") == "docs_hnsw" for p in _scans(plan)):
            raise RuntimeError("Chưa chứng minh chạy HNSW")
        ann = {row[:2] for row in db.execute(_ANN, args)}
        if not exact or not ann:
            raise RuntimeError("Thiếu kết quả để đo trên fixture")
        overlap = len(exact & ann)
        return dict(postgres_version=postgres, pgvector_version=pgvector, rls=True,
                    write_denied=True, hnsw_plan=True, lexical_count=lexical_count,
                    k=k, exact_count=len(exact), hnsw_count=len(ann),
                    overlap_count=overlap, overlap_at_k=overlap / len(exact))
