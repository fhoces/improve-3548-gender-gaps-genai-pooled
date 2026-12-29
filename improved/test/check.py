"""Checks against the numbers the paper prints, and planted errors that must fail.

Usage: python3 -I test/check.py <inputs folder> <out folder>
Printed targets live here only, never in code/. Rule (fixed before any result): within 4 percent in levels and
same direction AND rounds to the printed digits.
"""
import csv
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "code"))
sys.path.insert(0, os.path.join(ROOT, "test"))
from read_figure import read_figure1  # noqa: E402
from pool import exact_n, pool  # noqa: E402
from read_table_a1 import read_table_a1_n  # noqa: E402
from read_a2 import a2_percentages  # noqa: E402


def match(value, target, decimals):
    """Within 4 percent of the target, same sign, and rounds to the printed digits."""
    band = abs(value - target) <= 0.04 * abs(target) and (value > 0) == (target > 0)
    rounds = round(value, decimals) == round(target, decimals)
    return band and rounds


def main_ok(r):
    return match(r["men"], 47.8, 1) and match(r["women"], 39.3, 1) and match(r["rel_gap"], 22, 0)


def segment_gap(pdf, rows, meta):
    """Largest distance, in percentage points, between the ends of each row's grey segment and its two markers."""
    import fitz
    page = next(p for p in fitz.open(pdf) if p.get_text().lstrip().startswith("Figure 1: Generative AI Adoption by Gender"))
    a, b = meta["axis_a"], meta["axis_b"]
    segs = []
    for g in page.get_drawings():
        c = g.get("color")
        if g.get("type") == "s" and c and all(abs(x - 0.75) < 0.01 for x in c) and abs((g.get("width") or 0) - 1.165) < 0.01:
            p1, p2 = g["items"][0][1], g["items"][0][2]
            segs.append((min(p1.x, p2.x), max(p1.x, p2.x), p1.y))
    ys = sorted({round(y, 1) for _, _, y in segs})
    if len(ys) != 58:
        raise SystemExit("expected grey segments on 58 rows, found %d" % len(ys))
    worst = 0.0
    for r, y in zip(rows, ys):  # rows are 1 to 58 from the top, as the segments sorted by height
        ss = [s for s in segs if round(s[2], 1) == y]
        lo, hi = min(r["men"], r["women"]), max(r["men"], r["women"])
        worst = max(worst, abs(a + b * min(s[0] for s in ss) - lo), abs(a + b * max(s[1] for s in ss) - hi))
    return worst


def main():
    inputs, out = sys.argv[1], sys.argv[2]
    pdf = os.path.join(inputs, "paper-2026-05.pdf")
    rows, meta = read_figure1(pdf)
    lines, fails = [], 0

    def check(name, value, target, decimals, kind="secondary"):
        nonlocal fails
        ok = match(value, target, decimals)
        fails += 0 if ok else 1
        lines.append("%s\t%s\tours %.4f\tpaper %s\t%s" % (kind, name, value, target, "PASSED" if ok else "FAILED"))

    def gate(name, ok, detail):
        nonlocal fails
        fails += 0 if ok else 1
        lines.append("gate\t%s\t%s\t%s" % (name, detail, "PASSED" if ok else "FAILED"))

    m = pool(rows)
    gate("entries in the weighted average", m["entries"] == 54, "ours %d, paper 54" % m["entries"])
    gate("sum of sample sizes", m["sum_n"] == 318924, "ours %d, paper 318924" % m["sum_n"])
    gate("entries left out", sorted(m["excluded"]) == [18, 23, 34, 48], "ours %s, paper 18 23 34 48" % m["excluded"])
    gate("axis fit", meta["axis_max_residual"] < 0.05, "largest residual %.6f points" % meta["axis_max_residual"])
    check("men, weighted (abstract)", m["men"], 47.8, 1, "MAIN")
    check("women, weighted (abstract)", m["women"], 39.3, 1, "MAIN")
    check("relative gap, percent (abstract)", m["rel_gap"], 22, 0, "MAIN")
    check("relative gap, percent (footnote 5)", m["rel_gap"], 21.7, 1)
    check("absolute gap, points (footnote 5)", m["abs_gap"], 8.5, 1)
    u = pool(rows, weighted=False)
    check("men, unweighted (footnote 5)", u["men"], 54.2, 1)
    check("women, unweighted (footnote 5)", u["women"], 44.4, 1)
    pos = sum(1 for r in rows if r["men"] > r["women"])
    neg = sum(1 for r in rows if r["men"] < r["women"])
    gate("raw gaps positive / negative over 58", (pos, neg) == (56, 2), "ours %d / %d, paper 56 / 2" % (pos, neg))
    s = pool(rows, keep=lambda r: r["year"] >= 2025)
    gate("subset since 2025: entries and sum N", (s["entries"], s["sum_n"]) == (16, 113981),
         "ours %d and %d, paper 16 and 113981" % (s["entries"], s["sum_n"]))
    check("subset since 2025: men (footnote 1)", s["men"], 39.8, 1)
    check("subset since 2025: women (footnote 1)", s["women"], 34.4, 1)
    check("subset since 2025: relative gap (footnote 1)", s["rel_gap"], 15.7, 1)

    # Reading test against Table A2, read from the PDF (no typed values). The entries fixed before any result as those whose
    # note prints both rates; entry 36 prints the women's rate in words ("Thirty-three percent"), so only its men's rate is tested.
    A2_LIST = [1, 2, 4, 6, 9, 10, 11, 13, 14, 19, 20, 22, 23, 24, 25, 30, 34, 35, 36, 38, 47, 48, 52, 53, 55, 58]
    a2 = a2_percentages(pdf)
    byk = {r["entry"]: r for r in rows}
    for k in A2_LIST:
        found = [any(abs(byk[k][g] - v) <= 0.05 for v in a2[k]) for g in ("men", "women")]
        need = found[:1] if k == 36 else found
        ok = all(need)
        fails += 0 if ok else 1
        lines.append("reading\tentry %d vs its Table A2 note\tmen %s, women %s (within 0.05 points)\t%s" % (
            k, "found" if found[0] else "not found", "found" if found[1] else ("in words" if k == 36 else "not found"),
            "PASSED" if ok else "FAILED"))
    both = sum(1 for k in range(1, 59) if all(any(abs(byk[k][g] - v) <= 0.05 for v in a2[k]) for g in ("men", "women")))
    lines.append("diagnostic\tentries whose two readings both appear in their Table A2 note\t%d of 58\tREPORTED" % both)

    # Reading test with the drawing itself: the grey segment of each row runs from one marker to the other.
    worst = segment_gap(pdf, rows, meta)
    ok = worst < 0.01
    fails += 0 if ok else 1
    lines.append("reading\tgrey segment ends against the two markers, 58 rows\tlargest gap %.4f points\t%s" % (
        worst, "PASSED" if ok else "FAILED"))

    # Diagnostic (fixed before any result): exact sample sizes in Table A1 equal those in the Figure 1 labels.
    t = read_table_a1_n(pdf)
    diff = [r["entry"] for r in rows if exact_n(r["n_text"]) is not None
            and exact_n(t.get(r["entry"], "")) != exact_n(r["n_text"])]
    lines.append("diagnostic\texact N, Table A1 against Figure 1 labels\t%d entries read in Table A1, %d disagree %s\t%s" % (
        len(t), len(diff), diff, "AGREE" if not diff else "DISAGREE"))

    # Planted errors: the main check must fail under each.
    planted = [
        ("T1 unweighted", pool(rows, weighted=False)),
        ("T2 genders swapped", pool(read_figure1(pdf, swap_gender=True)[0])),
        ("T3 sample sizes one row off", pool(rows, shift_n=True)),
        ("T4 men as denominator", pool(rows, rel_denominator="men")),
    ]
    for name, r in planted:
        caught = not main_ok(r)
        fails += 0 if caught else 1
        lines.append("planted\t%s\tmen %.2f women %.2f rel %.2f\t%s" % (
            name, r["men"], r["women"], r["rel_gap"], "CAUGHT" if caught else "NOT CAUGHT"))
    t5 = pool(read_figure1(pdf, axis_mode="panel")[0])
    lines.append("planted\tT5 axis from the panel edges (reported only)\tmen %.2f women %.2f rel %.2f\t%s" % (
        t5["men"], t5["women"], t5["rel_gap"], "CAUGHT" if not main_ok(t5) else "NOT CAUGHT"))

    with open(os.path.join(out, "checks.txt"), "w") as fh:
        fh.write("kind\tcheck\tnumbers\tresult\n")
        fh.write("\n".join(lines) + "\n")
        fh.write("failures (main, gates, secondary, reading, planted): %d\n" % fails)
    print("\n".join(l for l in lines if l.startswith(("MAIN", "gate", "planted"))))
    print("failures: %d" % fails)
    return 1 if fails else 0  # second check, 28 December 2026: was always 0


if __name__ == "__main__":
    sys.exit(main())
