"""Pool the per-entry rates into the sample-size-weighted averages of the paper (footnote 5, Appendix A).

Rule (fixed before any result): an entry enters when its N is an exact number (digits with optional
thousands commas). Weighted mean for men and women with weight N; absolute gap = men - women;
relative gap = (men - women) / women. Switches for planted-error tests: weighted, shift_n, rel_denominator.
"""
import re

EXACT_N = re.compile(r"^\d{1,3}(,\d{3})+$|^\d+$")


def exact_n(n_text):
    return int(n_text.replace(",", "")) if EXACT_N.match(n_text.strip()) else None


def pool(rows, weighted=True, shift_n=False, rel_denominator="women", rates=None, keep=None):
    """rows: dicts with entry, n_text, men, women. rates: optional {entry: (men, women)} overriding the reading.
    keep: optional function row -> bool, applied after the exact-N rule."""
    ns = [exact_n(r["n_text"]) for r in rows]
    if shift_n:  # planted error T3: sample sizes one row off against the rates
        ns = ns[1:] + ns[:1]
    used = []
    for r, n in zip(rows, ns):
        if n is None or (keep is not None and not keep(r)):
            continue
        m, f = (rates or {}).get(r["entry"], (r["men"], r["women"]))
        used.append((r["entry"], n, m, f))
    w = [n if weighted else 1 for _, n, _, _ in used]
    sw = float(sum(w))
    m = sum(wi * mi for wi, (_, _, mi, _) in zip(w, used)) / sw
    f = sum(wi * fi for wi, (_, _, _, fi) in zip(w, used)) / sw
    den = f if rel_denominator == "women" else m
    return dict(entries=len(used), sum_n=sum(n for _, n, _, _ in used), men=m, women=f,
                abs_gap=m - f, rel_gap=100.0 * (m - f) / den,
                excluded=[r["entry"] for r, n in zip(rows, ns) if n is None])
