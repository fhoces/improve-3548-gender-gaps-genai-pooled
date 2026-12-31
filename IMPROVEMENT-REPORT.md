# Improvement report: Global Evidence on Gender Gaps and Generative AI Over Time

| | |
|---|---|
| Study | Global Evidence on Gender Gaps and Generative AI Over Time |
| Authors | Katelyn Cranney, Solène Delecourt and Rembrand Koning, 2026 |
| Version used | Harvard Business School Working Paper 25-023, revision of May 2026, https://www.hbs.edu/faculty/publications/66548 |
| Census score before | 2 of 6: method described in detail; no code or data published |
| Census score after | 3 of 6 since 31 December 2026: pooling results that other surveys printed is arithmetic, not a run on data; mark "inputs read off a figure; sample sizes as printed". Before that date: 5 of 6: the pooled adoption rates are computed again from the per-source rates and sample sizes the paper prints, and match; mark "inputs read off a figure; sample sizes as printed" |
| Date | 28 December 2026 |
| Done by | Claude Opus 5.5, under the census project's improvement protocol |
| Cost | 5.42 dollars at API list prices: 2.40 for the searches, the code and its checks and 3.02 for the second check and this repository |

## 1. Summary
The paper pools 54 surveys and studies into one number: 47.8 percent of men and 39.3 percent of women use generative AI, a relative gap of 22 percent, over 318,924 respondents. The authors did not post their data file or code. This improvement reads each source's male and female rate off the paper's Figure 1, takes each sample size from the figure's labels, applies the pooling rule the paper states, and gets 47.8, 39.3 and 22 percent again, with every secondary number of the paper that the same inputs allow.

## 2. What the authors published
The paper names a "meta-analysis data file" of its sources, which is not posted. It prints every source with its sample size (Table A1, Figure 1 labels), the survey question and coding notes for each plotted entry (Table A2), and draws each pair of rates in Figure 1. It prints many of the rates in words in Table A2, but not all.
Places searched on 28 December 2026: GitHub repository search (two queries, nothing), DataCite (nothing), Zenodo (nothing related), Harvard Dataverse (refused the script), the first author's personal site (no code or data link). Earlier searches by the census project on 23 December 2026 (GitHub, Zenodo, DataCite, Hugging Face, the authors' pages) found nothing. The page of the 2024 version on OSF (preprint h6a7c) and the pages of Harvard Business School refused scripts; they were not tried again.

## 3. What was improved
A reader of Figure 1 (folder `code/`, file `read_figure.py`). Figure 1 is a vector drawing, so each circle (men) and triangle (women) has exact coordinates in the PDF. The reader turns each marker's horizontal position into a percent from the five axis ticks, and attaches each pair to its row label, which gives the entry number, the sample size and the last month of data collection.
The pooling step (`code/pool.py`). Weighted averages of the men's and women's rates, with each entry's total sample size as the weight, over the entries whose sample size is an exact number, as footnote 5 and Appendix A of the paper say. Relative gap = (men minus women) divided by women.
A cross-check of sample sizes against Table A1 (`code/read_table_a1.py`), and the checks with planted errors (`test/check.py`, with `test/read_a2.py`). One command runs all.

## 4. How it was checked
The builder ran the checks below. A second check by a new agent then wrote its own reader of Figure 1 and its own pooling from the paper and the note fixed before any result, before it opened this code. Its readings equal these within 0.0002 points, and its pooled numbers are the same to four decimals. It found one error: the check script ended without an error code when a check failed; this is fixed, and no number moved. It planted three errors of its own (approximate sample sizes let in, the relative gap taken as the mean of the entries' relative gaps, the women's markers read at their left edge); the checks caught each one.
- Main number: men 47.79 against 47.8, women 39.27 against 39.3, relative gap 21.68 against 22 percent. All three within 4 percent and rounding to the printed digits: passed.
- Gates: 54 entries enter, as printed; their sizes sum to exactly 318,924; the four entries left out are those the paper names (Public First UK Workers, Eurostat, Salesforce/YouGov, ZipRecruiter); 56 positive and 2 negative raw gaps over 58 entries, as printed.
- Footnote 5: relative gap 21.68 against 21.7; absolute gap 8.51 against 8.5; unweighted means 54.18 and 44.43 against 54.2 and 44.4. All passed.
- The gap since 2025 (footnote 1): the entries whose last month of data collection is in 2025 or 2026 are 16, with sizes summing to exactly 113,981, as printed; men 39.82 against 39.8, women 34.41 against 34.4, relative gap 15.71 against 15.7. All passed.
- Reading of the figure: 26 entries, chosen before any result, have both rates printed in their notes in Table A2. In the build, the readings agreed with the 26 printed pairs within 0.001 percentage points. In this repository the test reads Table A2 from the PDF itself: both readings of 25 of those entries, and the men's reading of the 26th (whose women's rate is printed in words), equal a percentage printed in the entry's own note within 0.05 points. Over all 58 entries, 35 have both readings among the percentages of their note.
- Sample sizes: the 54 exact sizes in the figure labels equal those in Table A1.
- Planted errors, each caught by the main check: an unweighted mean, men and women swapped, sample sizes one row off, the men's rate as denominator. A wrong axis (the panel edges taken as 0 and 100) is caught too.
- A run from a clean copy gave identical outputs.
- A further test of the reading, with no typed values: the grey segment drawn in each of the 58 rows starts and ends on the two markers within 0.001 points.
- The note that fixed the reading method, the pooling rule and the checks was written before any marker was read. One line was added after the first run stopped on the legend, which sits inside the plot; it drops the two legend markers and changes nothing else.
- One line of the paper does not follow from its own numbers: footnote 5 gives the unweighted gaps as 8.5 points and 21.7 percent, while 54.2 and 44.4 give 9.8 points and about 22 percent.

## 5. What it does not do
It does not go back to the 58 original surveys and studies to check each rate against its source. The 26 rates that Table A2 quotes were checked against those quotes only. It does not redo the literature search behind the 76 sources. It does not rebuild the trend over time (Figure 2) beyond the 2025 to 2026 average, the analysis of web traffic (that data comes from SimilarWeb, a commercial vendor), or the review of mechanisms.

## 6. Choices the paper does not state
- Which size is the weight: the total sample size in the Figure 1 labels (footnote 5 says "total sample size"; Appendix A says "exact numeric analytic sample sizes"). The two agree with Table A1 for all 54 entries.
- The two Lyttelton entries (AI use and coding-agent use, same 935 respondents) both enter, since the paper counts source-outcome entries; the printed total of 318,924 needs both.
- "2025 to 2026 sources" in footnote 1 is read as the last month of data collection in the Figure 1 label; the count of 16 and the total of 113,981 match.
- How a marker is read: the horizontal centre of its shape, with the axis fitted on the five ticks. The largest gap between a tick and the fitted axis is 0.0004 points.
Every choice and its place in the paper is in `out/choices.tsv`.

## 7. How to get the data
The only input is the paper itself, the May 2026 revision of Harvard Business School Working Paper 25-023, from the publisher's page above (the site may refuse scripts: download it in a browser). Save it as `paper-2026-05.pdf` in `improved/inputs/`. The code checks it by sha256 (in `improved/inputs/SOURCES.tsv`) and stops when it differs. The repository holds no data: the rates read off Figure 1 are written by each run to `out/figure1_readings.tsv`, which git ignores.

## 8. How to run it
Python 3.11 with PyMuPDF 1.27. From the folder `improved/`: `python3 code/run_all.py inputs`. It writes `out/figure1_readings.tsv`, `out/pooled.tsv`, `out/choices.tsv`, `out/reading_meta.txt` and `out/checks.txt`, prints the main number and the checks, and exits with code 1 when any check fails.

## 9. Files
- `improved/code/`: the figure reader, the Table A1 reader, the pooling step, the one command.
- `improved/test/`: `check.py` (checks against the numbers the paper prints, the two tests of the reading, the planted errors) and `read_a2.py` (reads the percentages of Table A2 from the PDF).
- `improved/out/`: the pooled numbers (`pooled.tsv`), the checks, the choices, the axis fit.
- `improved/inputs/SOURCES.tsv`: the paper's address and checksum.

## Note of 31 December 2026: the level of the study

Some levels of the census changed on this date, after a second assessment of its studies. Nothing in the code or the results of this repository changed. The level with this improvement went from 5 to 3: pooling results that other surveys printed is arithmetic, not a run on data. The pooled numbers still match the printed ones. What the repository adds is the pooling rule as code, and the check that the rates and sample sizes in the paper give its main numbers.

31 December 2026: as published 2 of 6, unchanged; with this improvement 5 to 3 of 6.
