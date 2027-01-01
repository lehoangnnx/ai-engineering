"""Kết xuất lại toàn bộ bảng từ dữ liệu đã xác nhận. Chỉ in ra stdout."""
from pathlib import Path
from statistics import median
import sys

from score import groups, parse_log, rag, routing, usage, verify, decision

ROOT = Path(__file__).resolve().parent / "measurements"
RUNS = ("qwen-small", "qwen-medium", "llama", "gemma",
        "unseen", "rechecked", "exam", "judge-small", "judge-medium")
BASE = RUNS[:4]
URL = "https://github.com/lehoangnnx/ai-engineering"
NAMES = {"a": "A · gốc", "b": "B · đổi prompt", "c": "C · lọc lần đầu",
         "guarded_b": "B + lọc", "rules": "Luật C", "simple": "Từ khóa cũ",
         "d": "D · bổ sung", "e": "E · sửa lỗi", "e_rules": "Luật E",
         "revised_rules": "Luật D", "f": "F · một nguồn / lý do"}


def records():
    result = {}
    for name in RUNS:
        with (ROOT / (name + ".txt")).open(encoding="utf-8") as f:
            data = parse_log(f)
        model, phase = verify(data)
        source, = data["SOURCE"]
        assert source["name"] == name and len(source["images"]) == 2
        result[name] = (model, phase, groups(data), data)
    assert len({result[name][0] for name in BASE}) == 4
    return result


def mark(m):
    if m.get("pairs"):
        return f"{m['both']}/{m['pairs']}"
    return f"{m['correct']}/{m['total']}"


def table(header):
    print()
    print("| " + " | ".join(header) + " |")
    print("|" + "---|" * len(header))


def line(*values):
    print("| " + " | ".join(map(str, values)) + " |")


def main():
    logs = records()
    print("# Bảng đối chiếu từng cấu hình")
    print()
    print("[Cách đọc và bài tập](../improvement.md) · [Bộ chấm](../score.py) · [Mã tạo bảng](../tables.py)")
    print()
    print("Mỗi hàng đo một cấu hình trên dữ liệu giả. Cặp chỉ được điểm khi cả hai vế đều đúng. "
          "Ticket phải đúng nhãn và quyết định chuyển người. C trên V/H được chốt trước khi xem lỗi. D và E trên V/H là kết quả sau khi xem lỗi. "
          "Tính lại bằng `python3 -B live/tables.py`. Những lượt dùng mô hình có thể khác khi chạy lại.")
    print()
    print("## Mỗi lượt đã chạy ở đâu?")
    table(["Dữ liệu", "Mô hình", "Ollama", "Mã mô hình rút gọn", "Mã chạy", "GitHub Actions"])
    for name, (model, phase, grp, log) in logs.items():
        meta, = log["SOURCE"]
        version, = log["VERSIONS"]
        rev = meta["commit"]
        line(f"[{name}]({name}.txt)", model, version["ollama"], version[model][:12],
             f"[{rev[:7]}]({URL}/tree/{rev}/live)",
             f"[{phase}]({URL}/actions/runs/{meta['run']}/job/{meta['job']})")
    print()
    print("Các tệp giữ dòng dữ liệu đo, lược bỏ log hệ thống và thời gian đầu dòng. "
          "Dòng SOURCE bổ sung vị trí job và định danh image. Các mã đầy đủ xem trong VERSIONS.")
    print()
    print("## Mốc cũ và bộ xác nhận đầu")
    print()
    print("Cột C01–04 và V01–12 chấm theo cặp. Cột L và H chấm từng ticket. "
          "Cột 24 là bộ câu hỏi trước đây, tính cả các lần từ chối đúng.")
    table(["Mô hình", "Cách xử lý", "C01–04", "L01–04", "V01–12", "H01–16", "24"])
    for name in BASE + RUNS[-2:]:
        model, phase, grp, log = logs[name]
        for arm in (("f",) if phase == "semantic" else ("a", "b", "c", "rules", "d", "e")):
            line(model, NAMES[arm], *(mark((routing if g in "HL" else rag)(grp[g], arm))
                                     for g in ("C", "L", "V", "H", "24")))
    print()
    print("## Nguồn chuẩn có nằm trong tầm chọn?")
    print()
    print("Chỉ xét câu có nguồn. Cột hạng 1 và top 3 đếm số lần truy xuất đặt nguồn chuẩn "
          "ở vị trí đầu hoặc trong ba vị trí đầu. F chỉ được xem hạng 1. Các cột cuối chia "
          "toàn bộ câu có nguồn theo kết quả của A hoặc F trước khi áp dụng luật.")
    table(["Lượt", "Nhóm", "Có nguồn", "Hạng 1", "Top 3", "Nhánh", "Đúng nguồn", "Sai nguồn", "Từ chối"])
    for name, (_, phase, grp, _) in logs.items():
        arm = "f" if phase == "semantic" else "a"
        for g in ("C", "V", "W", "X", "24"):
            if g not in grp:
                continue
            have = [r for r in grp[g] if r["gold"] is not None]
            line(name, g, len(have), sum(r["gold"] == r["ranks"][0] for r in have),
                 sum(r["gold"] in r["ranks"] for r in have), arm.upper(),
                 sum(r[arm] == r["gold"] for r in have),
                 sum(r[arm] not in (None, r["gold"]) for r in have),
                 sum(r[arm] is None for r in have))
    print()
    print("## Lỗi theo từng nhóm")
    print()
    print("Trong bảng RAG, trúng là tìm thấy nguồn chuẩn trong top 3. "
          "Đúng nguồn chỉ tính trên các câu có căn cứ. Lọt là trả lời khi thiếu căn cứ. "
          "Bỏ là số câu có căn cứ mà A đúng nhưng phương án đang xem không còn đúng. "
          "F có lượt truy xuất riêng và chỉ được xem hạng đầu, nên không tính cột bỏ.")
    table(["Lượt", "Nhóm", "Cách xử lý", "Điểm", "Trúng", "Đúng nguồn", "Lọt", "Bỏ", "Mã sai"])
    for name, (_, phase, grp, _) in logs.items():
        for g in ("C", "V", "W", "X", "24"):
            if g not in grp:
                continue
            for arm in (("f",) if phase == "semantic" else ("a", "b", "guarded_b", "rules", "c", "d", "e")):
                m = rag(grp[g], arm)
                line(name, g, NAMES[arm], mark(m), f"{m['hit']}/{m['inside']}",
                     f"{m['right']}/{m['inside']}", f"{m['offered']}/{m['outside']}",
                     m["lost"] if arm != "f" else "–", ", ".join(m["errors"]) or "–")
    print()
    print("Với ticket, cột bỏ sót chia cho số ca cần chuyển, cột chuyển thừa chia cho số ca còn lại.")
    table(["Lượt", "Nhóm", "Cách xử lý", "Đúng cả hai", "Đúng nhãn", "Đúng cờ", "Bỏ sót", "Chuyển thừa", "Mã sai"])
    for name, (_, phase, grp, _) in logs.items():
        for g in ("L", "H", "J", "K"):
            if g not in grp:
                continue
            for arm in (("f",) if phase == "semantic" else
                        ("simple", "a", "b", "rules", "c", "revised_rules", "d", "e_rules", "e")):
                m = routing(grp[g], arm)
                line(name, g, NAMES[arm], mark(m), m["label"], m["human"],
                     f"{m['missed']}/{m['needed']}", f"{m['extra']}/{m['total']-m['needed']}",
                     ", ".join(m["errors"]) or "–")
    print()
    print("## Tách biến động của mô hình khỏi tác dụng của bản sửa")
    print()
    print("D ở lượt unseen được chấm trước khi xem W/J. E ở cùng lượt được tính lại trên "
          "chính các lựa chọn ấy. Lượt rechecked chạy LLM và kiểm tra lại cả D lẫn E. "
          "Không dùng điểm E để ước lượng chất lượng trên một tập mới.")
    table(["Lượt", "Cách xử lý", "W đúng cặp", "W lọt", "J đúng", "J bỏ sót", "J chuyển thừa"])
    for name in ("unseen", "rechecked"):
        grp = logs[name][2]
        for arm in ("a", "b", "c", "d", "e"):
            m, n = rag(grp["W"], arm), routing(grp["J"], arm)
            line(name, NAMES[arm], mark(m), m["offered"], mark(n), n["missed"], n["extra"])
    print()
    print("## Đề cuối X/K")
    print()
    print("Qwen3 0.6B. E đã chốt trước khi mở đề. Luật E không gọi mô hình phân loại ticket. "
          "Ở cột RAG, dòng Luật E không có số vì thí nghiệm chỉ đo mốc chọn đoạn bằng luật C.")
    table(["Cách xử lý", "X đúng cặp", "X đúng nguồn", "X lọt", "K đúng cả hai", "K bỏ sót", "K chuyển thừa"])
    grp = logs["exam"][2]
    for arm in ("a", "b", "rules", "c", "d", "e", "e_rules"):
        n = routing(grp["K"], arm)
        m = rag(grp["X"], arm) if arm != "e_rules" else None
        line(NAMES[arm], mark(m) if m else "–", m["right"] if m else "–",
             m["offered"] if m else "–", mark(n), n["missed"], n["extra"])
    print()
    print("**Quyết định đối với E** ·", decision(rag(grp["X"], "e"), routing(grp["K"], "e")),
          "theo hai điều kiện đã chốt ở [đề cuối](../exam/README.md).")
    print()
    print("### Bài tập tính lại sau khi đã xem K")
    print()
    print("Giữ nhãn của E. So với phương án chuyển người nếu A hoặc E bật cờ. "
          "Cột chi phí dùng trọng số giả định cho bỏ sót và chuyển thừa, chưa tính tiền suy luận. "
          "Đây là phân tích lại dự đoán đã có, không đổi bản E được chấm ở trên.")
    table(["Cờ sử dụng", "Bỏ sót", "Chuyển thừa", "Chi phí 1 và 1", "Chi phí 5 và 1"])
    for add in (False, True):
        sent = {r["key"] for r in grp["K"] if r["e"][1] or (add and r["a"][1])}
        needed = {r["key"] for r in grp["K"] if r["gold"][1]}
        miss, extra = needed - sent, sent - needed
        line("A hoặc E" if add else "E", ", ".join(sorted(miss)) or "–", ", ".join(sorted(extra)) or "–",
             len(miss) + len(extra), 5 * len(miss) + len(extra))
    print()
    print("## Thứ tự truy xuất và chi phí")
    print()
    print("So danh sách mã có thứ tự với qwen-small cho từng câu trùng mã. Cột giống hạng "
          "cho biết số danh sách giống hoàn toàn. Tổng token và thời gian thuộc API chat, "
          "không gồm tải mô hình, embedding, MCP hay xác nhận DB. A và B dùng chung một lần tìm. "
          "C, D, E dùng lại đầu ra đã có, không gọi chat lần thứ ba. Token giữa các tokenizer "
          "không cùng đơn vị văn bản.")
    table(["Lượt", "Nhánh", "Giống hạng", "Tìm p50 (ms)", "Số gọi", "Token vào", "Token ra", "Chat p50 (ms)", "Tổng chat (s)"])
    base = {r["key"]: r["ranks"] for r in logs["qwen-small"][3]["PICK"]}
    for name, (_, phase, grp, data) in logs.items():
        qa = data.get("PICK") or data["SINGLE"]
        tt = data.get("ROUTE") or data["INTENT"]
        common = [r for r in qa if r["key"] in base]
        same = sum(r["ranks"] == base[r["key"]] for r in common)
        ranks = f"{same}/{len(common)}" if common else "–"
        for arm in (("f",) if phase == "semantic" else ("a", "b")):
            u = usage(qa+tt, arm)
            line(name, arm.upper(), ranks, median(r["fetch_ms"] for r in qa),
                 u["count"], u["inputs"], u["outputs"], u["median_ms"], round(u["total_ms"]/1000, 2))


if __name__ == "__main__":
    if not __debug__:
        sys.exit("Không dùng -O.")
    main()
