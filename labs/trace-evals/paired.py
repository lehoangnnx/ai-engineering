"""Small teaching example. Enumerate every ordered case or tenant resample."""
import argparse
from collections import Counter
from fractions import Fraction
from itertools import product
from math import ceil
from pathlib import Path
from evaluator import evaluate, load

HERE = Path(__file__).resolve().parent


def grouped(cases, k, reports, unit):
    """Keep the two versions, the trials and each cluster together."""
    if unit not in ("case", "tenant"):
        raise ValueError("Expected case or tenant")
    groups = {}
    for key, case in cases.items():
        name = key if unit == "case" else case["tenant"]
        gain = reports["candidate"]["counts"][key] - reports["baseline"]["counts"][key]
        groups.setdefault(name, []).append(Fraction(gain, k))
    return {name: sum(values) / len(values) for name, values in groups.items()}


def distribution(values):
    values = tuple(values)
    n = len(values)
    if not 1 <= n <= 6:
        raise ValueError("Enumeration is limited to 1–6 groups")
    return Counter(sum(sample, Fraction()) / n for sample in product(values, repeat=n))


def rank(histogram, p):
    if not histogram or not 0 < p <= 1:
        raise ValueError("Empty sample or invalid quantile")
    target = ceil(p * sum(histogram.values()))
    for value in sorted(histogram):
        target -= histogram[value]
        if target <= 0:
            return value
    raise ValueError("Invalid frequencies")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--unit", choices=("case", "tenant"), default="case")
    opts = parser.parse_args()
    cases, k, rows = load(HERE / "manifest.json", HERE / "traces.jsonl")
    reports, _, reasons = evaluate(cases, k, rows)
    gains = grouped(cases, k, reports, opts.unit)
    hist = distribution(gains.values())
    low, high = rank(hist, Fraction(1, 40)), rank(hist, Fraction(39, 40))
    print("Đơn vị", opts.unit, "·", {i: str(v) for i, v in gains.items()})
    mean = sum(gains.values()) / len(gains)
    print(f"Chênh lệch trung bình {float(100 * mean):.2f} điểm phần trăm")
    print(f"Phân vị 2,5% và 97,5% · {low} đến {high}")
    print("Số mẫu chênh lệch không dương", sum(c for x, c in hist.items() if x <= 0),
          "/", sum(hist.values()))
    print("HOLD" if reasons else "REVIEW", "·", ", ".join(reasons))


if __name__ == "__main__":
    main()
