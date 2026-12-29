"""Read the N column of Table A1, Panel A (a landscape table), for a cross-check of the sample sizes.

Plain description: on each page of the table, the entry number sits under the header "#" and the sample size
under the header "N" on the same printed line. The two are matched by their position on the page.
"""
import re

import fitz  # PyMuPDF


def read_table_a1_n(pdf_path):
    doc = fitz.open(pdf_path)
    out = {}
    for page in doc:
        text = page.get_text()
        if "Table A1" not in text and "Panel A" not in text and not out:
            continue
        words = page.get_text("words")
        hash_hdr = [w for w in words if w[4] == "#"]
        n_hdr = [w for w in words if w[4] == "N" and hash_hdr and abs(w[0] - hash_hdr[0][0]) < 2]
        if not hash_hdr or not n_hdr:
            if out:
                break
            continue
        hy = (hash_hdr[0][1] + hash_hdr[0][3]) / 2.0
        ny0 = n_hdr[0][1]
        for e in words:
            if re.fullmatch(r"\d{1,2}", e[4]) and abs((e[1] + e[3]) / 2.0 - hy) < 6 and e[0] > hash_hdr[0][0] + 2:
                cand = [w for w in words if abs(w[0] - e[0]) < 2 and abs(w[1] - ny0) < 2]
                if cand:
                    out.setdefault(int(e[4]), " ".join(w[4] for w in cand))
        if "Panel B" in text:
            break
    return {k: v for k, v in out.items() if 1 <= k <= 58}
