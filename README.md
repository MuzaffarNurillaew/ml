# Programming vs business vs teaching: what drives pay and job satisfaction?

MLDA CW1 (6COSC017C-n), student ID 17920.

Predicts **salary** (regression) and **being very satisfied with the job** (classification) for US college graduates, then compares what drives each target for software developers, business/finance professionals and teachers.

## Dataset

**National Survey of College Graduates (NSCG) 2023, public-use file.** Published by the National Center for Science and Engineering Statistics (NCSES), U.S. National Science Foundation. It has 94,606 respondents and 548 variables.

- Listing: https://ncses.nsf.gov/explore-data/microdata/national-survey-college-graduates
- File: https://ncses.nsf.gov/822/assets/0/files/college_grads_2023.zip (64 MB)
- Licence: US federal public-use data (public domain).

The raw files are too big for git. `make data` downloads them, or `load_data()` does it automatically on first use.

## Setup

With [uv](https://docs.astral.sh/uv/) (recommended, exact versions from `uv.lock`):

```bash
make setup        # = uv sync
make data         # download the dataset
```

With pip:

```bash
python3.12 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

## Running

| Command         | What it does                                    |
|-----------------|-------------------------------------------------|
| `make notebook` | run the stage notebooks (EDA, Preparation, ...) |
| `make app`      | run the Streamlit app locally                   |
| `make docker`   | run the app in Docker                           |
| `make report`   | combine `report/*.md` into `build/report.docx` |
| `make lock`     | update `uv.lock` and re-export `requirements.txt` |
| `make help`     | list every target                               |

Live app: _TBD_

## Structure

```
data/        dataset (downloaded) + codebook
notebooks/       one notebook per stage: EDA, Preparation, Models
src/             shared pipeline code (loading, cleaning, models)
models/          saved fitted pipelines + metrics.json
app/             Streamlit multi-page app
report/          report sections (one .md each) + figures; `make report` -> build/report.docx
```

## Licence

MIT, see `LICENSE`.
