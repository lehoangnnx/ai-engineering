"""Offline recall practice. Record topic IDs and correctness, never raw answers."""
import argparse
import csv
from datetime import date, timedelta
import json
from pathlib import Path
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
BANK = Path(__file__).with_name("checkpoints.csv")
LOG = ROOT / "runs" / "study-v1.jsonl"
CORE = tuple(f"{i:02}" for i in range(1, 21))
AGENTS = tuple(f"A{i}" for i in range(1, 9))
DEEP = {
    "M1": "memory.md",
    "M2": "memory-lab.md",
    "P1": "protocols.md",
    "P2": "mcp/README.md",
    "R1": "retrieval.md",
    "R2": "retrieval-lab.md",
    "W1": "workflows.md",
    "W2": "workflows-lab.md",
    "I1": "serving.md",
    "I2": "serving-lab.md",
    "E1": "evidence.md",
    "E2": "judges.md",
}
TRACKS = {
    "agents": ("07", "08", "09", "10", "A1", "A2", "11", "A3", "A4",
               "12", "15", "A5", "A6", "A7", "14", "A8"),
    "core": CORE,
    "deep": tuple(DEEP),
    "all": CORE + AGENTS + tuple(DEEP),
}
DELAYS = (1, 3, 7, 21)


def load_cards():
    with BANK.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    if tuple(row["id"] for row in rows) != TRACKS["all"]:
        raise ValueError("Unexpected topic order")
    return {r["id"]: r for r in rows}


def lesson(topic):
    if topic in DEEP:
        return "deep/" + DEEP[topic]
    folder = "agents" if topic.startswith("A") else "lessons"
    num = int(topic.lstrip("A"))
    path, = (ROOT / folder).glob(f"{num:02}-*.md")
    return path.relative_to(ROOT).as_posix()


def normalize(text):
    base = unicodedata.normalize("NFD", text.strip().casefold())
    return "".join(c for c in base if not unicodedata.combining(c)).strip()


def check(card, form, answer):
    value = normalize(answer)
    if "%" in card[f"q{form}"] and value.endswith("%"):
        value = value[:-1].strip()
    return normalize(card[f"a{form}"]) == value


def previous(log, today):
    if not log.exists():
        return {}
    results = {}
    with log.open(encoding="utf-8") as src:
        for idx, line in enumerate(src, 1):
            try:
                e = json.loads(line)
                if (not isinstance(e, dict) or e["topic"] not in TRACKS["all"]
                        or type(e["ok"]) is not bool or type(e["form"]) is not int
                        or e["form"] not in (1, 2)):
                    raise ValueError
                d = date.fromisoformat(e["date"])
                items = results.setdefault(e["topic"], [])
                if d > today or (items and d < items[-1][0]):
                    raise ValueError
                items.append((d, e["form"], e["ok"]))
            except (ValueError, TypeError, KeyError) as exc:
                raise ValueError(f"Kiểm tra ngày và cấu trúc ở dòng {idx} của {log}") from exc
    return results


def progress(items):
    # Voluntary early practice cannot accelerate the schedule.
    streak, due, form = 0, None, 1
    for day, used, correct in items:
        if not correct:
            streak, due, form = 0, day + timedelta(days=1), used
        elif due is None or day >= due:
            streak = min(len(DELAYS), streak + 1)
            due = day + timedelta(days=DELAYS[streak - 1])
            form = 3 - used
    return streak, due, form


def schedule(topics, records, today):
    review, fresh, later = [], [], []
    for topic in topics:
        _, due, _ = progress(records.get(topic, []))
        if due is None:
            fresh.append(topic)
        elif due <= today:
            review.append((due, topic))
        else:
            later.append((due, topic))
    review.sort(key=lambda pair: pair[0])
    return [t for _, t in review] + fresh, sorted(later)


def record(log, day, topic, form, ok):
    log.parent.mkdir(parents=True, exist_ok=True)
    event = dict(date=day.isoformat(), topic=topic, form=form, ok=ok)
    with log.open("a", encoding="utf-8") as out:
        print(json.dumps(event), file=out)


def main(argv=None, log=LOG):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--track", choices=TRACKS, default="agents")
    parser.add_argument("--quiz", action="store_true", help="Trả lời câu hỏi ngắn")
    parser.add_argument("--count", type=int, default=3)
    parser.add_argument("--topic", type=str.upper, choices=TRACKS["all"])
    parser.add_argument("--dry", action="store_true", help="Không lưu kết quả mới")
    args = parser.parse_args(argv)
    if args.count < 1:
        parser.error("--count phải dương")
    today = date.today()
    cards, history = load_cards(), previous(log, today)
    topics = (args.topic,) if args.topic else TRACKS[args.track]
    queue, later = schedule(topics, history, today)
    if args.topic:
        queue = list(topics)
    print("Ngày máy", today, "· Ưu tiên ôn đến hạn, sau đó đến bài mới.")
    if not queue:
        print("Lượt kế tiếp", later[0][0], "·", later[0][1])
        return
    if args.quiz:
        print("Gõ ? khi chưa biết, q để dừng. Với %, gõ số như 80.")
        print("Chế độ thử" if args.dry else "Ghi điểm trên máy vào runs/study-v1.jsonl")
    for topic in queue[:args.count]:
        row, items = cards[topic], history.get(topic, [])
        streak, due, form = progress(items)
        print(f"\n{topic} · {lesson(topic)} ·", "mới" if due is None else f"hẹn {due}")
        if not args.quiz:
            print("Bài thực hành:", row["task"])
            continue
        try:
            answer = input(row[f"q{form}"] + " ").strip()
        except EOFError:
            return
        if answer.casefold() == "q" or not answer:
            return
        ok = check(row, form, answer)
        if not args.dry:
            record(log, today, topic, form, ok)
        print("Đúng." if ok else "Cần ôn.", row[f"a{form}"], "·", row[f"why{form}"])
        print("Tự làm:", row["task"])
        next_day = progress(items + [(today, form, ok)])[1]
        print("Mốc ôn gợi ý:", next_day)
    if not args.quiz:
        print("\nThêm --quiz để tự kiểm tra. Điểm nhớ không thay thế bài thực hành.")


if __name__ == "__main__":
    main()
