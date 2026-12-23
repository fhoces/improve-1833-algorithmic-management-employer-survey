# Code for the adoption shares of "Algorithmic management in the workplace"

Milanez, Lemmens and Ruggiu, "Algorithmic management in the workplace: New evidence from an OECD employer survey", OECD Artificial Intelligence Papers No. 31 (2025), https://doi.org/10.1787/287c13c4-en.
The OECD published the paper with its questionnaire. It gives the survey's answers on application only, and published no code. This folder holds code written from the paper.
**It has never run on the survey's answers.** It ran only on made-up files that test it. What was improved and how it was checked: [IMPROVEMENT-REPORT.md](../IMPROVEMENT-REPORT.md).

Main output: 90 percent of firms in the United States have adopted at least one algorithmic management tool (Figure 1).

## What each file does

- `code/prepare.py`: from the answers to one row per interview: screening, five sector groups, three size classes, adopter or not.
- `code/weights.py`: the survey weights.
- `code/tables.py`, `code/run.py`: Figures 1 to 5, the shares by firm size, Tables A A.1 to A A.3.
- `code/compare.py`: compares a result with every number the paper prints for these figures and tables.
- `code/read_paper.py`: how the printed numbers, and the heights of the bars and points of Figures 1 and 2, were read from the paper's PDF.
- `code/printed_checks.py`: checks of these numbers against each other. Needs no answers. Result: `out/checks_printed.txt`.
- `test/`: the tests, on made-up files that are deleted at the end. Result: `test/RESULT.txt`.
- `inputs/`: the 191 numbers printed in the paper and the 96 heights measured on its figures, as read by `read_paper.py`.
- `out/choices.tsv`: every choice the paper leaves open. `out/places.tsv`: where materials were searched for.

## Run

Python 3.11 with pandas 2.2.3 and numpy 1.26.4. `read_paper.py` also needs PyMuPDF. From this folder:

    python3 code/printed_checks.py inputs out/checks_printed.txt
    python3 test/run_tests.py
    python3 code/run.py answers.csv result firms=firms.csv
    python3 code/compare.py result

`run.py` writes `results.csv` (table, item, group, value) and `run.txt` (switches, interviews left out at each step, messages).

## The two input files

The layout of the OECD's file is not known here. Rename its columns to these. Codes are those of the questionnaire (Annex B, PDF pages 65 to 68).

`answers.csv`, one line per interview:

| Column | Content |
|---|---|
| id | any label |
| country | FR, DE, IT, JP, ES or US |
| complete | 1 if the interview was completed, else 0 |
| nace | letter of the NACE rev. 2 section of the answer to QA1 (or of QA2 once classified) |
| qb1 | number of employees, code 1 to 5, 998 or 999 |
| qc1 | at least 5 employees at this workplace: 1, 2, 998 or 999 |
| q3_none | 1 if the answer to Q3 is "none of the above", else 0 |
| q4a_1 to q4a_4, q5a_1 to q5a_7, q6a_1 to q6a_4 | the 15 use cases: 1 yes, 2 no, 998 don't know |
| weight | only for `weights=supplied` |

`firms.csv`, one line per cell: `country`, `sector` (1 to 5), `size` (1 to 3), `firms` (number of firms in the population).

## Switches

`switch=value` after the output folder. The first value is the default.

- `weights=counts`, `margins` or `supplied`: firms in the cell over interviews in the cell (Annex A; needs `firms=<file>`); weights fitted to the printed percentages of Table A A.3; the weights of the file.
- `dk=nonadopter` or `exclude`: what an answer "don't know" means.
- `fig2_base=adopters` or `all`: the firms over which Figure 2 is taken.

## How to get the data

- Answers: on application to the OECD. The form is on the support page of the publication, https://www.oecd.org/en/publications/algorithmic-management-in-the-workplace_287c13c4-en/support-materials.html.
- Firm counts: the paper names no source. The right source gives back Table A A.3 to two decimals (`compare.py` says so). The technical report on the same page may name it.
