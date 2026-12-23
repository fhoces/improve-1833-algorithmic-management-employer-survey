# Improvement of "Algorithmic management in the workplace: New evidence from an OECD employer survey" (Milanez, Lemmens and Ruggiu)

OECD Artificial Intelligence Papers No. 31, February 2025.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code, written from the paper
by the census project, that turns answers to the survey's questionnaire into the adoption shares of Figures 1 to 5, with the survey weights. It has
not run on the survey's answers, which are not public. It also holds checks of the paper's printed and drawn numbers against each other.
Everything is in `improved/`. It holds no survey data and none of the authors' files.

## Where to get the original materials

- **The paper, with the questionnaire** (Annex B, PDF pages 65 to 72): https://doi.org/10.1787/287c13c4-en. The authors published no code. Section 2 of the report lists the places
  searched.
- **The survey's answers** (6 047 interviews): from the OECD, on application, with the form on
  https://www.oecd.org/en/publications/algorithmic-management-in-the-workplace_287c13c4-en/support-materials.html.
- **Firm counts by country, sector and size**, for the weights: the paper names no source.

## Running

Python 3.11 with pandas 2.2.3 and numpy 1.26.4. From `improved/`:

    python3 code/printed_checks.py inputs out/checks_printed.txt   # the paper's numbers against each other
    python3 test/run_tests.py                                      # made-up files, under a minute
    python3 code/run.py answers.csv result firms=firms.csv         # needs the survey's answers
    python3 code/compare.py result                                 # the result against the printed values

The layout of the two input files is in `improved/README.md`.
