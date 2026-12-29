# Sample-size-weighted adoption of generative AI by gender, pooled from Figure 1

Cranney, Delecourt and Koning, Harvard Business School Working Paper 25-023, revision of May 2026. The report is in [../IMPROVEMENT-REPORT.md](../IMPROVEMENT-REPORT.md).

**Result: men 47.79 (paper 47.8), women 39.27 (39.3), relative gap 21.68 percent (22 in the abstract, 21.7 in footnote 5), over 54 entries
whose sample sizes sum to 318,924, as printed. Since 2025: 16 entries, 113,981 respondents, men 39.82 (39.8), women 34.41 (34.4), relative
gap 15.71 (15.7).**

## Run

Put the paper in `inputs/` as `paper-2026-05.pdf` (address and checksum in `inputs/SOURCES.tsv`). Then, from this folder:

    python3 code/run_all.py inputs

It exits with code 1 when any check fails.

## Scripts

- `code/read_figure.py`: reads the two markers of each of the 58 rows of Figure 1 and the row labels (entry, sample size, last month of data collection).
- `code/pool.py`: the weighted averages of footnote 5, over the entries with an exact sample size.
- `code/read_table_a1.py`: reads the sample sizes of Table A1, for a cross-check.
- `code/run_all.py`: the one command; checks the paper by sha256, writes `out/`, then runs `test/check.py`.
- `test/check.py`: the checks against the numbers the paper prints, two tests of the reading, and the planted errors that must be caught.
- `test/read_a2.py`: reads the percentages printed in each entry's note of Table A2, for the test of the reading.

## Not in this repository

- The paper. `run_all.py` stops with a one-line message that says what is missing and where to get it.
- `out/figure1_readings.tsv`, written by a run and ignored by git: the rates read off the paper's figure.

The choices are in `out/choices.tsv`.
