"""A separate Vietnamese catalog. EmbeddingGemma + PostgreSQL text search + rank fusion."""
import json
import psycopg
from models import embed

CATALOG = [
    ("V01","Đầm maxi đi biển dáng rộng màu kem",True),
    ("V02","Váy đi biển màu sáng dáng rộng",False),
    ("V03","Váy dạ hội màu đen bó sát",True),
    ("A10","Áo khoác chống mưa màu tối",True),
    ("T20","Túi vải đựng đồ đi chơi",True),
    ("G40","Giày thể thao chạy bộ đế êm",True)]
QUERIES = [("váy đi biển màu sáng","V01"),("trang phục chống mưa","A10"),
           ("giày để tập chạy","G40"),("đầm maxi màu kem","V01")]


def search(db):
    with psycopg.connect(**db) as conn:
        conn.execute("CREATE EXTENSION vector")
        conn.execute("CREATE TABLE products(sku text PRIMARY KEY, title text, stock boolean, v vector(768))")
        vectors = embed([p[1] for p in CATALOG],documents=True)
        for item,vector in zip(CATALOG,vectors):
            conn.execute("INSERT INTO products VALUES(%s,%s,%s,%s::vector)", (*item,json.dumps(vector)))
        report = []
        for (question,gold),vec in zip(QUERIES,embed([q for q,_ in QUERIES])):
            # Exclude unavailable products inside both candidate generators.
            lexical = conn.execute("""
                WITH input AS (SELECT to_tsquery('simple',%s) AS q)
                SELECT sku FROM products,input
                WHERE stock AND to_tsvector('simple',title) @@ q
                ORDER BY ts_rank(to_tsvector('simple',title),q) DESC,sku LIMIT 3
            """, (" | ".join(question.split()),)).fetchall()
            dense = conn.execute("""SELECT sku FROM products WHERE stock
                ORDER BY v <=> %s::vector, sku LIMIT 3""",(json.dumps(vec),)).fetchall()
            scores = {}
            for ranking in (lexical,dense):
                for rank,(sku,) in enumerate(ranking,1):
                    scores[sku] = scores.get(sku,0)+1/(60+rank)
            fused = sorted(scores,key=lambda s:(-scores[s],s))
            assert "V02" not in fused and len(fused)>=3
            report.append(dict(gold=gold,lexical=lexical[0][0] if lexical else None,
                               dense=dense[0][0],rrf=fused[0],top3=fused[:3]))
        return {"rows":report,"hits_at_1":{k:sum(r[k]==r["gold"] for r in report)
                                          for k in ("lexical","dense","rrf")}}
