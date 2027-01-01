"""Thay ba hàm này bằng lời giải của bạn. Không thay chuẩn chấm."""
from desk import writer


def parse(proposal):
    # Chỉ nhận đúng sku, qty và unit. Từ chối dữ liệu không hợp lệ bằng None.
    return None


def price(db, org, fields, day):
    # Tìm điều khoản có hiệu lực, trả về (version, total) hoặc None.
    return None


def issue(db, confirmed, proposal, *, allowed=False, day='2027-01-08', fault=None):
    # Dùng writer(db), parse và price ở trên. Xem yêu cầu trong README.
    return 'review'

