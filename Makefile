# MLDA CW1 (student 17920): every project command in one place.
# Run `make help` to list the targets.

ID       := 17920
ZIP      := MLDA.CW1.$(ID).zip
DATA_URL := https://ncses.nsf.gov/822/assets/0/files/college_grads_2023.zip
DATA_ZIP := data/college_grads_2023.zip
# Stage notebooks, run in this order (each also runs alone).
NOTEBOOKS := notebooks/EDA notebooks/Preparation notebooks/Models notebooks/Evaluation
BUILD    := build

# Report sections, in order. Pandoc concatenates them itself.
METADATA := report/metadata.yaml
SECTIONS := report/1-introduction.md \
	report/2-eda.md \
	report/3-data-preparation.md \
	report/4-modelling.md \
	report/5-conclusion.md \
	report/6-references.md
# pandoc binary shipped with the pypandoc-binary dev dependency (no download).
PANDOC    = $(shell uv run python -c "import pypandoc; print(pypandoc.get_pandoc_path())")
REFERENCE := $(BUILD)/reference.docx

.PHONY: help setup lock requirements requirements-docker data columns metadata occupations clean-data notebook evaluate check check-app app docker report zip all clean

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  %-14s %s\n", $$1, $$2}'

setup: ## Create .venv from uv.lock (exact versions)
	uv sync

lock: ## Re-resolve uv.lock and re-export both requirements files
	uv lock
	$(MAKE) requirements
	$(MAKE) requirements-docker

requirements: ## Export requirements.txt from uv.lock (for pip users; includes the notebook group)
	uv export --no-hashes --no-dev -o requirements.txt

requirements-docker: ## Export requirements-docker.txt: app runtime only, no Jupyter (keeps the image small)
	uv export --no-hashes --no-dev --no-group notebook -o requirements-docker.txt

data: $(DATA_ZIP) ## Download + unzip the NSCG 2023 dataset (64 MB; NSF server is slow, so retry/resume)
	cd data && unzip -n college_grads_2023.zip

columns: ## Select + rename survey columns once (data/column_names.csv) -> data/nscg.csv
	uv run python scripts/rename_columns.py

metadata: ## Read the Excel data dictionary -> data/metadata.csv
	uv run python scripts/fetch_metadata.py

occupations: ## Extract official occupation codes + labels from the codebook -> data/occupations.csv
	uv run python scripts/extract_occupations.py

clean-data: ## Save the modelling table data/clean.csv + data/prep_summary.json (read by the app)
	uv run python scripts/save_clean.py

$(DATA_ZIP):
	mkdir -p data
	until curl -L -C - -y 30 -Y 1000 -o $@ $(DATA_URL); do echo "retrying..."; sleep 2; done

notebook: ## Execute every stage notebook in place, in order, from a fresh kernel
	for nb in $(NOTEBOOKS); do uv run jupyter nbconvert --to notebook --execute --inplace $$nb.ipynb || exit 1; done

evaluate: ## Re-run only the evaluation notebook (loads models/, ~3 min, no refitting)
	uv run jupytext --to ipynb --update notebooks/Evaluation.py
	uv run jupyter nbconvert --to notebook --execute --inplace notebooks/Evaluation.ipynb

check: ## Fast check: notebooks executed without errors, no placeholders, report figures exist
	uv run python scripts/check.py

app: ## Run the Streamlit app locally
	uv run streamlit run app/Home.py

check-app: ## Open every Streamlit page headlessly and fail on any exception
	uv run python scripts/check_app.py

docker: ## Build and run the app in Docker on :8501
	docker build -t mlda-cw1 .
	docker run --rm -p 8501:8501 mlda-cw1

report: $(BUILD)/report.docx ## Combine report/*.md sections -> build/report.docx (cover, TOC, ID header, page numbers)
	@echo "Compiled report: $(BUILD)/report.docx (in Word: Ctrl+A, F9 to refresh TOC/page numbers)"

# Word style template: Arial 12, single-spaced, A4, ID header, page numbers.
$(REFERENCE): scripts/build_reference_docx.py
	mkdir -p $(BUILD)
	$(PANDOC) -o $(BUILD)/reference-base.docx --print-default-data-file reference.docx
	uv run python scripts/build_reference_docx.py $(BUILD)/reference-base.docx $@ $(ID)

$(BUILD)/report.docx: Makefile $(METADATA) $(SECTIONS) $(REFERENCE) $(wildcard report/figures/*)
	$(PANDOC) $(SECTIONS) -o $@ --metadata-file=$(METADATA) \
		--reference-doc=$(REFERENCE) --toc --toc-depth=2 \
		--resource-path=report

zip: report ## Build the submission zip MLDA.CW1.17920.zip (report, notebooks, dataset, code)
	uv run python scripts/make_zip.py

all: data columns occupations notebook clean-data report ## Everything from scratch, in order

clean: ## Remove caches and build outputs
	find . -name __pycache__ -not -path "./.venv/*" -exec rm -rf {} +
	rm -rf .ipynb_checkpoints $(ZIP) $(BUILD)
