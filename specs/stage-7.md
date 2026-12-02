# Stage 7: reproducibility and submission (tasks T33 to T35)

Shared rules and decisions: `specs/README.md` (read it first).

- `README.md`: summary, dataset and licence, setup with `uv sync` and with `pip install -r requirements.txt`, how to run the notebooks and the app, structure, live app link (placeholder until the user deploys).
- `make all`: data, columns, occupations, notebooks, clean data, report, in order. Re-export `requirements.txt` after the last dependency change and check it matches `uv.lock`.
- `make zip` builds `MLDA.CW1.17920.zip` with the report, the stage notebooks, the dataset, `src/`, `requirements.txt`, `pyproject.toml` and `uv.lock`. Print its size (the intranet may have a limit).
- `docs/viva.md`: one page: the pipeline in 5 steps, why each model, each hyperparameter, why these metrics, key numbers, limitations.
