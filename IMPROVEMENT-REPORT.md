# Improvement report: Algorithmic management in the workplace

| | |
|---|---|
| Study | Algorithmic management in the workplace: New evidence from an OECD employer survey |
| Authors | Anna Milanez, Annikka Lemmens and Carla Ruggiu, 2025 |
| Version used | OECD Artificial Intelligence Papers No. 31, February 2025, the version that replaces the one of 6 February 2025, https://doi.org/10.1787/287c13c4-en |
| Census score before | 2 of 6: code and data not published; the survey's microdata are given on application only |
| Census score after | 3 of 6: code now exists, and it cannot run without the survey's answers; mark "our code" |
| Date | 23 December 2026 |
| Done by | Claude Opus 5.6, under the census project's improvement protocol |
| Cost | 3.14 dollars at API list prices: 1.87 for the searches, the code and its checks and 1.27 for the second check and this repository |

## 1. Summary
The authors published the paper and its questionnaire, without code, and the OECD gives the answers on application only. This repository adds code, written from the paper, that turns the answers into the adoption shares of Figures 1 to 5 with the survey weights. The new score means that the calculation is now written down and tested on made-up files; the 90 percent for the United States has not been recomputed.

## 2. What the authors published
The paper, with the full questionnaire (Annex B) and a description of the sample and weights (Annex A). The publisher's support page, opened in a browser on 22 December 2026, holds a technical report and an application form for the microdata, and no data file. The technical report was not read for this work, because the site refuses scripts.

Searched for more on 22 and 23 December 2026: DataCite (which covers Harvard Dataverse, openICPSR, Zenodo and Dryad), GitHub, Zenodo, Hugging Face, Crossref, OSF by title and the web. Nothing of the authors was found. The list is in `improved/out/places.tsv`.

## 3. What was improved
- Code from the answers to the shares (`improved/code/prepare.py`, `improved/code/weights.py`, `improved/code/tables.py`, `improved/code/run.py`): the screening rules, the sector and size groups, the recode of adopters printed in the questionnaire, the weights, Figures 1 to 5 and the three tables of Annex A.
- A comparison for whoever holds the answers (`improved/code/compare.py`): it sets a result beside the 191 printed values.
- Checks of the paper's own numbers (`improved/code/read_paper.py`, `improved/code/printed_checks.py`): the values printed, and the heights drawn in Figures 1 and 2, set against each other.

## 4. How it was checked
- 23 tests on made-up files, all passed (`improved/test/RESULT.txt`). They include a second calculation of the shares that shares no code with the first. No number from these files is reported.
- 15 checks of the paper's numbers (`improved/out/checks_printed.txt`). 13 hold. The two that do not:
  - Figure 2 (PDF page 22, printed page 21). Its 15 points add up to 100 percent in each of the six countries, not to the adoption rate of Figure 1. So its shares are of the firms with at least one tool. As drawn, 76.8 percent of these U.S. firms have ten or more tools (the text prints 76), which is about 69 percent of all U.S. firms. In Japan 29.2 percent of these firms have one tool (the text prints 29), which is about 12 percent of all Japanese firms. The note under the figure says "averaging over all firms".
  - Box 1 (PDF page 23) gives 88 percent of U.S. employers for monitoring the completion of work activities. Figure 4 and its text (PDF page 26) give 86, and 88 for monitoring working time.
- The base of Figure 2 was checked in two other ways. The centers of the 90 markers, measured apart from the lines, add up to 100.1 in every country. And if the shares were of all firms, U.S. firms would use 1 052 tools per 100 firms. The 14 shares printed in Figures 3 to 5 add up to 918. The one tool without a printed share would then need 134 firms in 100.
- Among those that hold: the bar for the United States is drawn at 90.13 percent, printed 90. The averages of the text, 79 percent for Europe and 74 percent for the six countries, come back from the drawn bars (78.62 and 74.14). The totals of Table A A.3 are simple averages of the countries, as the paper says.
- A second run of the same model, which did not write the code, ran everything again with the same outputs, reread the passages of the paper, and recomputed the shares on made-up files by another route, with equal results. It corrected no calculation. It added one choice to the list and the two other checks of Figure 2.

## 5. What it does not do
- It does not recompute the 90 percent. That needs the answers.
- It does not cover Figure 6 or the later sections (reasons for non-adoption, effects on managers, governance), nor the tests of differences, which the authors ran in Stata.
- It gives no margin of error. The paper prints none for these shares.
- It does not judge the survey. The response rate was between 2 and 6 percent, and the question covers software with or without AI.

## 6. Choices the paper does not state
- The firm counts behind the weights: the paper names no source, so the user supplies them. Table A A.3 tells whether they are the right ones.
- "Don't know" counts as no, from the recode printed in the questionnaire.
- The base of Figure 2 is the firms with at least one tool, from the sum of its points (section 4).
- Partial interviews are left out. A cell with firms and no interview is left out, with a message.
- The weight is the number of firms in the cell over the interviews in the cell. The paper names only the number of firms.
- All eleven choices are in `improved/out/choices.tsv`.

## 7. How to get the data
- The answers of 6 047 firms: held by the OECD, on application, with the form on the publication's support page. Not requested in this work.
- Firm counts by country, sector and size: source not stated in the paper. Not obtained.
- The repository holds no data, only numbers printed or drawn in the paper (CC BY 4.0).

## 8. How to run it
Python 3.11, pandas 2.2.3, numpy 1.26.4. `improved/code/read_paper.py` also needs PyMuPDF. From the folder `improved/`:

    python3 code/printed_checks.py inputs out/checks_printed.txt
    python3 test/run_tests.py
    python3 code/run.py answers.csv result firms=firms.csv
    python3 code/compare.py result

The layout of the two input files and the switches are in `improved/README.md`.

## 9. Files
- `improved/code/`: the scripts. `improved/inputs/`: the numbers read from the paper. `improved/test/`: the tests. `improved/out/`: the checks, the choices and the places searched.
- Nothing of the authors is here: they published no code or data, and the paper is at the address above.
