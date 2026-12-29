"""Read Figure 1 of the paper (a vector drawing) into one row per plotted entry.

Plain description: the figure draws, for each of 58 entries, a black circle at the share of men who use
generative AI and a red triangle at the share of women. The PDF keeps every shape as exact coordinates.
This script finds the shapes, turns their horizontal position into a percent with the axis ticks, and
attaches each pair to its row label, which gives the entry number, the sample size N and the date.

The reading method was fixed before any result. Switches for the planted-error tests are
arguments: swap_gender, axis_mode ("ticks" or "panel").
"""
import re

import fitz  # PyMuPDF

DARK = (0.2, 0.2, 0.2)
BLACK = (0.0, 0.0, 0.0)
RED = (0.78039, 0.13725, 0.14902)
LEGEND_BORDER = (0.66275, 0.66275, 0.66275)


def _close(c, ref, tol=0.01):
    return c is not None and len(c) == 3 and all(abs(a - b) < tol for a, b in zip(c, ref))


def _centre(rect):
    return ((rect.x0 + rect.x1) / 2.0, (rect.y0 + rect.y1) / 2.0)


def find_figure_page(doc):
    for i, page in enumerate(doc):
        if page.get_text().lstrip().startswith("Figure 1: Generative AI Adoption by Gender"):
            return i
    raise SystemExit("Figure 1 not found in the PDF")


def read_figure1(pdf_path, swap_gender=False, axis_mode="ticks"):
    doc = fitz.open(pdf_path)
    page = doc[find_figure_page(doc)]
    drawings = page.get_drawings()

    circles, triangles, row_ticks, x_ticks, panel, legend = [], [], [], [], None, None
    for g in drawings:
        kinds = "".join(it[0] for it in g["items"])
        if g.get("type") == "f" and _close(g.get("fill"), BLACK) and kinds == "cccc":
            circles.append(g)
        elif g.get("type") == "f" and _close(g.get("fill"), RED) and kinds == "lll":
            triangles.append(g)
        elif g.get("type") == "s" and _close(g.get("color"), DARK) and kinds == "l":
            p1, p2 = g["items"][0][1], g["items"][0][2]
            if abs(p1.y - p2.y) < 1e-6:
                row_ticks.append((p1.y + p2.y) / 2.0)
            elif abs(p1.x - p2.x) < 1e-6:
                x_ticks.append((p1.x + p2.x) / 2.0)
        elif g.get("type") == "s" and _close(g.get("color"), DARK) and kinds == "re":
            panel = g["rect"]
        elif g.get("type") == "fs" and _close(g.get("color"), LEGEND_BORDER) and kinds == "re":
            legend = g["rect"]
    if legend is None:
        raise SystemExit("legend box not found")

    # Tick labels of the x axis: text spans "0", "25", "50", "75", "100" below the lowest row.
    lowest_row = max(row_ticks)
    words = page.get_text("words")
    tick_labels = [(float(w[4]), (w[0] + w[2]) / 2.0) for w in words
                   if w[4] in ("0", "25", "50", "75", "100") and w[1] > lowest_row]
    pairs = []
    for xt in x_ticks:
        val, _ = min(tick_labels, key=lambda t: abs(t[1] - xt))
        pairs.append((xt, val))
    if sorted(v for _, v in pairs) != [0.0, 25.0, 50.0, 75.0, 100.0]:
        raise SystemExit("axis ticks not matched one to one: %s" % pairs)
    if axis_mode == "ticks":
        n = len(pairs)
        mx = sum(x for x, _ in pairs) / n
        my = sum(v for _, v in pairs) / n
        b = sum((x - mx) * (v - my) for x, v in pairs) / sum((x - mx) ** 2 for x, _ in pairs)
        a = my - b * mx
    elif axis_mode == "panel":  # planted error T5: 0 and 100 at the panel edges
        b = 100.0 / (panel.x1 - panel.x0)
        a = -b * panel.x0
    else:
        raise ValueError(axis_mode)
    axis_resid = max(abs(a + b * x - v) for x, v in pairs)

    # Row labels: a line holding "[k]" and the next line holding "(..., N=..., date)".
    lines = []
    for block in page.get_text("dict")["blocks"]:
        for line in block.get("lines", []):
            text = "".join(s["text"] for s in line["spans"]).strip()
            if text:
                lines.append((text, fitz.Rect(line["bbox"])))
    heads = [(int(re.search(r"\[(\d+)\]\s*$", t).group(1)), t, r) for t, r in lines
             if re.search(r"\[(\d+)\]\s*$", t)]
    details = [(t, r) for t, r in lines if t.startswith("(") and "N=" in t]
    labels = {}
    for k, t, r in heads:
        below = [(d, dr) for d, dr in details if dr.y0 >= r.y0 + 1 and abs(dr.x0 - r.x0) < 200]
        d, dr = min(below, key=lambda z: z[1].y0 - r.y0)
        m = re.match(r"\((.*), N=(.*), (\d\d)-([A-Za-z]{3})\)$", d)
        if not m:
            raise SystemExit("row label not parsed: %r" % d)
        labels[k] = dict(entry=k, label=re.sub(r"\s*\[\d+\]\s*$", "", t), author=m.group(1),
                         n_text=m.group(2), year=2000 + int(m.group(3)), month=m.group(4),
                         ycentre=((r.y0 + r.y1) / 2.0 + (dr.y0 + dr.y1) / 2.0) / 2.0)
    if sorted(labels) != list(range(1, 59)):
        raise SystemExit("row labels are not 1 to 58: %s" % sorted(labels))

    row_ticks = sorted(row_ticks)
    if len(row_ticks) != 58:
        raise SystemExit("expected 58 row ticks, found %d" % len(row_ticks))
    spacing = (row_ticks[-1] - row_ticks[0]) / 57.0
    tick_entry = {}
    for y in row_ticks:
        k = min(labels, key=lambda kk: abs(labels[kk]["ycentre"] - y))
        if k in tick_entry.values():
            raise SystemExit("two row ticks matched to label %d" % k)
        tick_entry[y] = k

    def assign(shapes, kind):
        out = {}
        for g in shapes:
            cx, cy = _centre(g["rect"])
            if legend.contains(fitz.Point(cx, cy)):
                continue  # legend (rule added after the first run stopped on it, before any rate was pooled)
            y = min(row_ticks, key=lambda t: abs(t - cy))
            if abs(y - cy) > spacing / 2.0:
                continue  # legend
            k = tick_entry[y]
            if k in out:
                raise SystemExit("two %s in row %d" % (kind, k))
            if kind == "triangle":  # apex x must equal the box centre
                pts = [it[1] for it in g["items"]] + [g["items"][-1][2]]
                apex = min(pts, key=lambda p: p.y)
                if abs(apex.x - cx) > 0.05:
                    raise SystemExit("triangle in row %d is not symmetric" % k)
            out[k] = a + b * cx
        if sorted(out) != list(range(1, 59)):
            raise SystemExit("%s: rows with no marker: %s" % (kind, sorted(set(range(1, 59)) - set(out))))
        return out

    men = assign(circles, "circle")
    women = assign(triangles, "triangle")
    if swap_gender:  # planted error T2
        men, women = women, men
    rows = []
    for k in range(1, 59):
        r = dict(labels[k])
        r.pop("ycentre")
        r["men"] = men[k]
        r["women"] = women[k]
        rows.append(r)
    meta = dict(axis_a=a, axis_b=b, axis_max_residual=axis_resid, row_spacing=spacing,
                n_circles=len(circles), n_triangles=len(triangles))
    return rows, meta
