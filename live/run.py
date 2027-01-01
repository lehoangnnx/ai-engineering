"""Dựng môi trường tạm, chạy demo và chỉ xóa những container vừa tạo."""
import argparse
import contextlib
import json
import os
from pathlib import Path
import secrets
import subprocess
import sys
import tempfile
import time
import venv

from roster import CHAT_MODELS, EMBED, STUDY_MODELS

ROOT = Path(__file__).resolve().parents[1]
LIVE = ROOT / "live"
PG = "pgvector/pgvector:0.8.1-pg17"
OLLAMA = "ollama/ollama:0.13.5"
GEMMA_RUNTIME = "ollama/ollama:0.40.26"


def command(*args, env=None, timeout=600, quiet=False):
    return subprocess.run(args, cwd=ROOT, check=True, env=env, timeout=timeout,
                          stdout=subprocess.PIPE if quiet else None, text=True,
                          stderr=subprocess.PIPE if quiet else None).stdout


@contextlib.contextmanager
def container(image, port, variables, ready):
    # Không tái sử dụng hoặc dọn container/volume sẵn có. Không gắn thư mục host.
    env = {**os.environ, **variables}
    name = "course-" + secrets.token_hex(12)
    opts = [arg for key in variables for arg in ("--env", key)]
    print("Starting", image, flush=True)
    try:
        cid = command("docker", "run", "--detach", "--name", name,
                      "--publish", f"127.0.0.1::{port}", *opts, image, env=env, quiet=True).strip()
    except subprocess.CalledProcessError as failure:
        # Mật khẩu được chuyển qua môi trường, không ghi lên dòng lệnh.
        safe = failure.stderr[-380:]
        for value in variables.values():
            safe = safe.replace(value, "***")
        raise RuntimeError(f"Docker {image}: {safe}") from None
    try:
        digest = command("docker", "image", "inspect", "--format", "{{index .RepoDigests 0}}",
                         image, quiet=True).strip()
        print("IMAGE", digest, flush=True)
        for _ in range(60):
            try:
                command("docker", "exec", cid, *ready, timeout=6, quiet=True)
                break
            except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
                time.sleep(1)
        else:
            raise RuntimeError(f"Dịch vụ chưa sẵn sàng: {image}")
        address = command("docker", "port", cid, f"{port}/tcp", quiet=True).strip()
        if not address.startswith("127.0.0.1:"):
            raise RuntimeError("Cổng thử nghiệm phải giới hạn ở loopback")
        yield cid, int(address.split(":")[1])
    finally:
        command("docker", "rm", "-f", "-v", cid, quiet=True, timeout=45)
        print("Removed", name, flush=True)


def pull_reason(message):
    # Không chép stderr chứa URL có chữ ký vào log công khai.
    for marker in ("not found", "does not exist", "no such host", "connection refused",
                   "requires a newer version", "unauthorized", "timeout", "too many requests",
                   "forbidden", "no space left", "tls", "401", "403", "404", "429", "500", "502", "503"):
        if marker in (message or "").lower():
            return marker
    return "unclassified"


def pull_chat(cid, model):
    print("Pull", model, flush=True)
    for attempt in range(3):
        try:
            command("docker", "exec", cid, "ollama", "pull", model, quiet=True)
            break
        except subprocess.CalledProcessError as failure:
            print("PULL_FAILED", model, attempt+1, pull_reason(failure.stderr), flush=True)
            if attempt == 2:
                raise RuntimeError(f"Không tải được {model}") from None
            time.sleep(4 * (attempt+1))


def check_r2(pg_cid):
    """Chạy đúng bài SQL sáu dòng trong DB tạm, sau khi đã cài vector."""
    fixture = (LIVE / "r2.sql").read_text(encoding="utf-8")
    result = subprocess.run(
        ["docker", "exec", "-i", pg_cid, "psql", "-XqAt", "-v", "ON_ERROR_STOP=1",
         "-U", "postgres", "-d", "course_lab"],
        input=fixture, check=True, timeout=30, capture_output=True, text=True,
    )
    version, *lines = result.stdout.splitlines()
    ids = [row.split("|", 1)[0] for row in lines]
    if version != "0.8.1" or len(ids) != 6 or ids[3:] != ["A", "C", "B"]:
        raise RuntimeError("Bài R2 không trả đủ hai bộ kết quả hoặc sai thứ tự mốc.")
    if len(set(ids[:3])) != 3 or not set(ids[:3]) <= {"A", "B", "C", "D"}:
        raise RuntimeError("Bài R2 trả hàng ngoài phạm vi hoặc lặp ID.")
    print("R2", json.dumps({"default": ids[:3], "indexscan_off": ids[3:]}), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="Tải model và chạy container tạm")
    parser.add_argument("--smoke", action="store_true", help="Chỉ kiểm tra SDK, model, kết nối DB")
    parser.add_argument("--repeat", type=int, choices=(1, 2, 3), default=1)
    parser.add_argument("--compare", choices=CHAT_MODELS, help="So sánh prompt và bộ kiểm tra cho một model")
    cohort = parser.add_mutually_exclusive_group()
    cohort.add_argument("--exam", action="store_true", help="Bộ đánh giá cuối X/K")
    cohort.add_argument("--semantic", action="store_true", help="Thử một nguồn và phân loại lý do")
    cohort.add_argument("--regression", action="store_true", help="Chỉ bốn cặp C và bốn ticket L")
    cohort.add_argument("--extension", action="store_true", help="Thử vòng hai trên nhóm W/J và C/L")
    parser.add_argument("--study", choices=STUDY_MODELS, help="Thử khả năng áp dụng cho câu mới")
    parser.add_argument("--batch", choices=("xk", "yn", "cl", "zd", "mt"))
    parser.add_argument("--policy", choices=("G", "E", "H", "I"))
    parser.add_argument("--specialists", action="store_true", help="P dùng 4B cho ticket và 9B cho RAG")
    args = parser.parse_args()
    if args.specialists:
        if args.study or args.policy:
            parser.error("--specialists tự chọn hai model và phương pháp.")
        args.study, args.policy = "qwen3.5:9b", "P"
    if args.study:
        if args.compare or args.smoke or args.repeat != 1 or not args.batch or not args.policy:
            parser.error("--study cần --batch và --policy, chạy độc lập.")
    elif args.batch or args.policy:
        parser.error("--batch và --policy cần --study.")
    if (args.extension or args.regression or args.semantic or args.exam) and not args.compare:
        parser.error("Chọn --compare trước khi chọn bộ câu hỏi.")
    if args.compare and (args.smoke or args.repeat != 1):
        parser.error("Chạy --compare tách biệt với --smoke hoặc --repeat.")
    if not args.live:
        print("Chạy với --live để bật Docker, tải model và gọi SDK.")
        return
    if sys.version_info[:2] != (3, 12) or not __debug__ or os.environ.get("PYTHONOPTIMIZE"):
        parser.error("Dùng Python 3.12, bỏ cờ tối ưu để giữ các kiểm tra.")
    try:
        command("docker", "info", timeout=15, quiet=True)
    except (FileNotFoundError, subprocess.SubprocessError):
        parser.error("Cần Docker đang chạy và có quyền tạo container tạm.")
    with tempfile.TemporaryDirectory(prefix="ai-course-") as tmp:
        venv.create(tmp, with_pip=True)
        py = Path(tmp) / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
        command(py, "-m", "pip", "install", "--disable-pip-version-check", "--only-binary=:all:",
                "-q", "-r", LIVE / "requirements.txt")
        command(py, "-m", "pip", "check")
        command(py, "-B", "practice/solutions/sdk_trial.py")
        password, reader = secrets.token_hex(24), secrets.token_hex(24)
        config = {"POSTGRES_DB": "course_lab", "POSTGRES_PASSWORD": password}
        settings = {"OLLAMA_NO_CLOUD": "1", "OLLAMA_NUM_PARALLEL": "1",
                    "OLLAMA_MAX_LOADED_MODELS": "2"}
        runtime = GEMMA_RUNTIME if args.study or args.compare == "gemma3:1b" else OLLAMA
        # Chỉ giữ một kho model tạm mỗi lúc. Tiến trình phân loại không có DSN.
        if args.specialists:
            with container(runtime, 11434, settings, ["ollama", "list"]) as (cid, port):
                pull_chat(cid, "qwen3.5:4b")
                limited = {k: v for k, v in os.environ.items() if k in
                           {"PATH", "HOME", "LANG", "SYSTEMROOT", "TEMP", "TMP", "TMPDIR"}}
                limited.update(COURSE_CHAT_MODEL="qwen3.5:4b", COURSE_OLLAMA_PORT=str(port), PYTHONUTF8="1")
                command(py, "-B", "-u", "live/ticket_worker.py", args.batch,
                        str(Path(tmp) / "decisions.json"), env=limited, timeout=1200)
        with container(PG, 5432, config, ["pg_isready", "-h", "127.0.0.1", "-U", "postgres",
                                        "-d", "course_lab"]) as (pg_cid, port), \
                container(runtime, 11434, settings, ["ollama", "list"]) as (cid, llm_port):
            chat = args.study or args.compare or CHAT_MODELS[0]
            for model in (chat, EMBED):
                pull_chat(cid, model)
            common = {k: v for k, v in os.environ.items() if k in
                      {"PATH", "HOME", "LANG", "SYSTEMROOT", "TEMP", "TMP", "TMPDIR"}}
            db = f"@127.0.0.1:{port}/course_lab?sslmode=disable"
            common.update(COURSE_OLLAMA_PORT=str(llm_port), COURSE_CHAT_MODEL=chat,
                          COURSE_READER_DSN=f"postgresql://course_sen:{reader}{db}",
                          PYTHONUTF8="1")
            seed = dict(common, COURSE_ADMIN_DSN=f"postgresql://postgres:{password}{db}")
            extra = ["--rooms"] if args.batch in ("zd", "mt") else []
            command(py, "-B", "-u", "live/seed.py", *extra, env=seed)
            check_r2(pg_cid)
            if args.smoke:
                return
            if args.study:
                handoff = [str(Path(tmp) / "decisions.json")] if args.specialists else []
                command(py, "-B", "-u", "live/transfer_study.py", args.batch, args.policy, *handoff,
                        env=common, timeout=2700)
            elif args.compare:
                phase = "extension" if args.extension else "validation"
                if args.exam:
                    phase = "exam"
                if args.semantic:
                    phase = "semantic"
                if args.regression:
                    phase = "regression"
                command(py, "-B", "-u", "live/compare.py", phase, env=common, timeout=1800)
            else:
                command(py, "-B", "-u", "live/evaluate.py", str(args.repeat), env=common, timeout=720)
                # The mail task only receives a localhost port, not the database DSN.
                command(py, "-B", "-u", "projects/quotes/mailbench.py", "--model", chat,
                        env={"COURSE_OLLAMA_PORT": str(llm_port), "PYTHONUTF8": "1"}, timeout=240)
            # Chỉ bộ dựng môi trường có quyền thao tác với container tạm.
            command(py, "-B", "live/revoke.py", "before", env=common)
            changed = command("docker", "exec", pg_cid, "psql", "-U", "postgres",
                              "-d", "course_lab", "-v", "ON_ERROR_STOP=1", "-XAtq", "-c",
                              "UPDATE course.documents SET active=false WHERE tenant='sen' "
                              "AND id='P4' AND active RETURNING id", quiet=True, timeout=20)
            if changed.strip() != "P4":
                raise RuntimeError("Chưa xác nhận thu hồi đúng một tài liệu")
            command(py, "-B", "live/revoke.py", "after", env=common)


if __name__ == "__main__":
    main()
