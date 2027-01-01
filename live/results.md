# Tìm đúng tài liệu, tại sao vẫn trả lời sai?

[Phòng thực hành](README.md) · [Mã nguồn đã chạy](https://github.com/lehoangnnx/ai-engineering/tree/58f2daf0a3286da3e8ab311eec503a4019d56845/live) · [Lần đo gốc](https://github.com/lehoangnnx/ai-engineering/actions/runs/53112970812) · [Dữ liệu từng câu](evidence/observed.json)

Chạy `python3 -B live/replay.py` từ thư mục gốc để tính lại kết quả. Có 24 câu, trong đó 16 câu có nguồn phù hợp. Tra cứu kết hợp xếp nguồn đúng ở vị trí đầu cho cả 16 câu. Luồng hoàn chỉnh chỉ ra quyết định đúng ở 20/24 câu. Hãy tìm trong log ba trường hợp kho thiếu nguồn nhưng hệ thống vẫn đề xuất trả lời.
