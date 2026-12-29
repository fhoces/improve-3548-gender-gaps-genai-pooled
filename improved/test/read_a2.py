"""Test material only, never imported by code/. Reads the coding notes of Table A2 (one block per plotted entry) from the
paper's PDF and returns, for each entry, every number printed with a percent sign in its note. No value is typed here.

Plain description: Table A2 runs over several pages; each entry's note starts on a line "<entry number> <Author>". The notes
print the male and female rates for many entries ("93.8% of male students ..."). The reading test asks whether both figure
readings of an entry appear among the percentages of its own note."""
import re

import fitz  # PyMuPDF


def a2_percentages(pdf_path):
    doc = fitz.open(pdf_path)
    pages = [i for i, p in enumerate(doc) if "Survey question or measurement as reported" in p.get_text()]
    lines = []
    for i in pages:
        lines += doc[i].get_text().splitlines()
    blocks, k = {}, 0
    for ln in lines:
        if re.match(r"^%d [A-Z]" % (k + 1), ln):  # next entry number, then an author's name
            k += 1
            blocks[k] = []
        if k:
            blocks[k].append(ln)
    if sorted(blocks) != list(range(1, 59)):
        raise SystemExit("Table A2: entry blocks are not 1 to 58: %s" % sorted(blocks))
    return {k: [float(x) for x in re.findall(r"(\d{1,3}(?:\.\d+)?)\s?%", " ".join(v))] for k, v in blocks.items()}
