"""Run everything: read Figure 1, pool, write the outputs, run the checks.

Usage: python3 code/run_all.py <inputs folder> [<out folder>]
The inputs folder must hold paper-2026-05.pdf (the paper, revision of May 2026), checked by sha256.
"""
import csv
import hashlib
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from read_figure import read_figure1  # noqa: E402
from pool import exact_n, pool  # noqa: E402

CHOICES = [
    ("sample size used as weight", "the N in the Figure 1 row label (total sample size)",
     "footnote 5 (page 8) and Figure 1 caption (page 30)"),
    ("entries that enter", "N is an exact number; NA, Not stated, over 1,000 and 1,500+ are out",
     "footnote 5 (page 8) and footnote 12 (page 40)"),
    ("both Lyttelton entries enter", "they are two source-outcome entries with N=935 each",
     "Appendix A (page 40): 54 source-outcome entries"),
    ("relative gap denominator", "the women's rate", "formula on page 2; 'men are about 22% more likely' (page 8)"),
    ("rates", "read off Figure 1 for all entries, no rounding", "Figure 1 (page 29) draws the two rates of each entry"),
    ("reading of a marker", "horizontal centre of its bounding box; axis from the 5 ticks, least squares",
     "fixed before any result (report, section 6)"),
    ("subset since 2025", "last month of data collection in the Figure 1 label is in 2025 or 2026",
     "footnote 1 (page 2): '2025-2026 systematic review sources'"),
]

PAPER = "paper-2026-05.pdf"
PAPER_SHA256 = "fd1fbd9fa67bb4c3f0e14fd28075f50a2fa79fc7809bce4dbc091214ec477c0f"
PAPER_URL = "https://www.hbs.edu/faculty/publications/66548 (Harvard Business School Working Paper 25-023, revision of May 2026)"


def checked_paper(inputs):
    pdf = os.path.join(inputs, PAPER)
    if not os.path.exists(pdf):
        raise SystemExit("STOP: input missing: %s. Download the May 2026 revision of the paper from %s and save it under that name."
                         % (pdf, PAPER_URL))
    with open(pdf, "rb") as fh:
        h = hashlib.sha256(fh.read()).hexdigest()
    if h != PAPER_SHA256:
        raise SystemExit("STOP: %s is not the file used (sha256 %s, expected %s). Get the May 2026 revision from %s."
                         % (pdf, h, PAPER_SHA256, PAPER_URL))
    return pdf


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    inputs = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(HERE), "out")
    pdf = checked_paper(inputs)
    os.makedirs(out, exist_ok=True)

    rows, meta = read_figure1(pdf)
    with open(os.path.join(out, "figure1_readings.tsv"), "w", newline="") as fh:
        w = csv.writer(fh, delimiter="\t")
        w.writerow(["entry", "label", "author", "n_text", "n_exact", "year", "month", "men", "women"])
        for r in rows:
            w.writerow([r["entry"], r["label"], r["author"], r["n_text"], exact_n(r["n_text"]) or "",
                        r["year"], r["month"], "%.4f" % r["men"], "%.4f" % r["women"]])
    with open(os.path.join(out, "reading_meta.txt"), "w") as fh:
        for k, v in meta.items():
            fh.write("%s\t%s\n" % (k, v))

    results = {
        "main": pool(rows),
        "unweighted": pool(rows, weighted=False),
        "subset_2025_2026": pool(rows, keep=lambda r: r["year"] >= 2025),
    }
    with open(os.path.join(out, "pooled.tsv"), "w", newline="") as fh:
        w = csv.writer(fh, delimiter="\t")
        w.writerow(["variant", "entries", "sum_n", "men", "women", "abs_gap", "rel_gap_pct", "excluded_entries"])
        for name, r in results.items():
            w.writerow([name, r["entries"], r["sum_n"], "%.4f" % r["men"], "%.4f" % r["women"],
                        "%.4f" % r["abs_gap"], "%.4f" % r["rel_gap"], " ".join(map(str, r["excluded"]))])
    with open(os.path.join(out, "choices.tsv"), "w", newline="") as fh:
        w = csv.writer(fh, delimiter="\t")
        w.writerow(["choice", "option taken", "place in the paper"])
        w.writerows(CHOICES)
    print("main: men %.2f, women %.2f, relative gap %.2f%%, %d entries, N %d" % (
        results["main"]["men"], results["main"]["women"], results["main"]["rel_gap"],
        results["main"]["entries"], results["main"]["sum_n"]))
    test = os.path.join(os.path.dirname(HERE), "test", "check.py")
    if os.path.exists(test):
        return subprocess.call([sys.executable, "-I", test, inputs, out])
    return 0


if __name__ == "__main__":
    sys.exit(main())
