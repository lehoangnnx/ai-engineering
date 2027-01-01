"""Theo dõi 40 bài trên máy này. Chỉ đánh dấu khi bạn đã tự làm bài tập."""
import argparse
from pathlib import Path
from tempfile import NamedTemporaryFile

import study

TOPICS = study.TRACKS["all"]
FILE = study.ROOT / "runs" / "learn-v1.txt"
GITHUB = "https://github.com/lehoangnnx/ai-engineering/blob/main/"


def read_done(path):
    if not path.exists():
        return set()
    done = set(path.read_text(encoding="utf-8").split())
    if done.difference(TOPICS):
        raise ValueError(f"Có mã bài không hợp lệ trong {path}. Hãy kiểm tra tệp trước khi ghi.")
    return done


def save_done(path, done):
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=path.parent, mode="w", encoding="utf-8", delete=False) as f:
        f.writelines(key + "\n" for key in TOPICS if key in done)
    Path(f.name).replace(path)


def main(argv=None, path=FILE):
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--done", metavar="MÃ", type=str.upper, help="Đánh dấu đã học, ví dụ 01")
    group.add_argument("--undo", metavar="MÃ", type=str.upper, help="Bỏ đánh dấu, ví dụ A1")
    args = parser.parse_args(argv)
    key = args.done if args.done is not None else args.undo
    if key is not None and key not in TOPICS:
        parser.error("Mã bài không hợp lệ. Dùng mã trong mục lục, ví dụ 01, A1 hoặc R2.")

    cards = study.load_cards()
    try:
        done = read_done(path)
        if key is not None:
            updated = done | {key} if args.done else done - {key}
            if updated != done:
                save_done(path, updated)
                done = updated
                print("Đã đánh dấu hoàn thành bài" if args.done else "Đã bỏ đánh dấu bài", key)
            else:
                print(f"Bài {key} đã được đánh dấu trước đó." if args.done
                      else f"Bài {key} chưa được đánh dấu.")
    except (ValueError, OSError) as exc:
        parser.error(f"Không thể cập nhật tiến độ. {exc}")

    print(f"Đã hoàn thành {len(done)}/{len(TOPICS)} bài.")
    for topic in TOPICS:
        if topic not in done:
            print(f"Học tiếp bài {topic} · {cards[topic]['task']}")
            print(GITHUB + study.lesson(topic))
            print(f"Khi làm xong, chạy python3 practice/learn.py --done {topic}")
            return
    print("Thử đánh giá một bản phát hành agent trên tình huống mới.")
    print(GITHUB + "practice/release/README.md")


if __name__ == "__main__":
    main()
