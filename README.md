# Improvement of "Global Evidence on Gender Gaps and Generative AI Over Time" (Cranney, Delecourt and Koning)

Katelyn Cranney, Solène Delecourt and Rembrand Koning, Harvard Business School Working Paper 25-023, revision of May 2026, https://www.hbs.edu/faculty/publications/66548.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

**Level since 31 December 2026.** The study as published: 2 of 6. With this improvement: 3 of 6. The level with this improvement went from 5 to 3: pooling results that other surveys printed is arithmetic, not a run on data. See the note of that date at the end of the report.

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code that computes the
paper's main result, the sample-size-weighted share of men and of women who use generative AI across 54 surveys and studies (47.8 and 39.3
percent, a relative gap of 22 percent, over 318,924 respondents), from the rates drawn in Figure 1 of the paper and the sample sizes printed in
its row labels. All three numbers match, and so do the other pooled numbers of the paper that the same inputs allow. By the census rules the
study scores 3 of 6 with this code. Everything is in `improved/`. It holds none of the authors' materials and no input data.

## The rates and the figure

The authors' data file of sources is not public. Figure 1 of the paper is a vector drawing: each source's two rates are exact coordinates in
the PDF. The code reads them from the paper's PDF each time it runs. **Running it writes the rates read from the figure to
`improved/out/figure1_readings.tsv` on your own machine.** This repository holds none of those values, and git ignores that file. Do not publish it.

## Where to get the original materials

- **The paper**: the publication page of Harvard Business School, https://www.hbs.edu/faculty/publications/66548, the revision of May 2026.
  The site may refuse scripts: download it in a browser and save it as `improved/inputs/paper-2026-05.pdf`. The authors published no code and
  no data for it. Section 2 of the report lists the places searched.
- **The 58 original surveys and studies**: cited in the paper's Table A1. They are not needed here.

The checksum of the paper is in `improved/inputs/SOURCES.tsv`. The code stops when the file differs from the one used.

## Running

Python 3.11 with PyMuPDF 1.27. From `improved/`:

    python3 code/run_all.py inputs      # reads the figure, pools, runs the checks and the planted errors, a few seconds

See `improved/README.md` for the scripts.
