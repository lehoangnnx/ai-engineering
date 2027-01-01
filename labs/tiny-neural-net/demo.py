"""Mạng XOR 2–2–1. Mọi phép tính dùng Python thuần và thư viện chuẩn."""

import argparse
from math import exp, isfinite, log1p, tanh
from random import Random

XOR = ((0, 0, 0), (0, 1, 1), (1, 0, 1), (1, 1, 0))
NAMES = ("a", "b", "c", "d", "e", "f", "v", "w", "z")


def initialize(seed=42):
    rng = Random(seed)
    return [rng.uniform(-1, 1) for _ in NAMES]


def forward(params, x1, x2):
    """Trả về hai kích hoạt ẩn, logit và xác suất lớp 1."""
    a, b, c, d, e, f, v, w, z = params
    h = tanh(a * x1 + b * x2 + c)
    j = tanh(d * x1 + e * x2 + f)
    logit = v * h + w * j + z
    # Cả hai nhánh đều dùng số mũ không dương.
    t = exp(-abs(logit))
    probability = 1 / (1 + t) if logit >= 0 else t / (1 + t)
    return h, j, logit, probability


def loss(params):
    """Binary cross-entropy trung bình, tính trực tiếp từ logit."""
    total = 0.0
    for x1, x2, y in XOR:
        _, _, logit, _ = forward(params, x1, x2)
        total += max(logit, 0) - y * logit + log1p(exp(-abs(logit)))
    return total / len(XOR)


def backward(params):
    """Gradient của mất mát trung bình theo thứ tự NAMES."""
    v, w = params[6:8]
    gradient = [0.0] * len(NAMES)
    for x1, x2, y in XOR:
        h, j, _, probability = forward(params, x1, x2)
        delta = (probability - y) / len(XOR)
        # Đạo hàm tanh(u) bằng 1 - tanh(u)^2.
        dh = delta * v * (1 - h * h)
        dj = delta * w * (1 - j * j)
        row = (dh * x1, dh * x2, dh, dj * x1, dj * x2, dj,
               delta * h, delta * j, delta)
        for i, contribution in enumerate(row):
            gradient[i] += contribution
    return gradient


def gradient_errors(params, epsilon=1e-5):
    """Sai số tuyệt đối so với sai phân trung tâm, riêng từng tham số."""
    if epsilon <= 0 or not isfinite(epsilon):
        raise ValueError("epsilon phải là số hữu hạn dương")
    analytical = backward(params)
    errors = {}
    for i, name in enumerate(NAMES):
        left, right = list(params), list(params)
        left[i] -= epsilon
        right[i] += epsilon
        estimate = (loss(right) - loss(left)) / (2 * epsilon)
        errors[name] = abs(estimate - analytical[i])
    return errors


def train(params, epochs=2000, rate=0.5):
    """Mỗi epoch là một bước gradient descent trên cả bốn hàng."""
    if epochs < 0 or rate <= 0 or not isfinite(rate):
        raise ValueError("Cần epochs >= 0 và tốc độ học hữu hạn dương")
    current = list(params)
    for _ in range(epochs):
        grad = backward(current)
        current = [p - rate * g for p, g in zip(current, grad)]
        if not all(map(isfinite, current)):
            raise ArithmeticError("Trọng số không hữu hạn, hãy giảm tốc độ học")
    return current


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--epochs", type=int, default=2000)
    parser.add_argument("--rate", type=float, default=0.5)
    args = parser.parse_args()
    params = initialize(args.seed)
    errors = gradient_errors(params)
    worst = max(errors, key=errors.get)
    print(f"max |gradient error| = {errors[worst]:.3e} ({worst})")
    if not all(error < 1e-7 for error in errors.values()):
        raise SystemExit(f"Sai gradient. Kiểm tra các tham số: {errors}")
    try:
        learned = train(params, args.epochs, args.rate)
    except (ValueError, ArithmeticError) as exc:
        parser.error(str(exc))
    print(f"loss = {loss(params):.6f} -> {loss(learned):.6f}")
    hits = 0
    for x1, x2, y in XOR:
        probability = forward(learned, x1, x2)[-1]
        prediction = int(probability >= 0.5)
        hits += int(prediction == y)
        print(f"x=({x1},{x2})  p={probability:.6f}  pred={prediction}  y={y}")
    print(f"train accuracy = {hits}/{len(XOR)}")


if __name__ == "__main__":
    main()
