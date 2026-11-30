# MLDA CW1 (student 17920): every project command in one place.
# Run `make help` to list the targets.

ID       := 17920
ZIP      := MLDA.CW1.$(ID).zip
DATA_URL := https://ncses.nsf.gov/822/assets/0/files/college_grads_2023.zip
DATA_ZIP := data/raw/college_grads_2023.zip
NB       := notebooks/cw1

.PHONY: help setup lock requirements data notebook nb-build nb-run app docker report zip clean

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  %-14s %s\n", $$1, $$2}'

setup: ## Create .venv from uv.lock (exact versions)
	uv sync

lock: ## Re-resolve uv.lock and re-export requirements.txt
	uv lock
	$(MAKE) requirements

requirements: ## Export requirements.txt from uv.lock (for pip users)
	uv export --no-hashes --no-dev -o requirements.txt

data: $(DATA_ZIP) ## Download + unzip the NSCG 2023 dataset (64 MB; NSF server is slow, so retry/resume)
	cd data/raw && unzip -n college_grads_2023.zip

$(DATA_ZIP):
	mkdir -p data/raw
	until curl -L -C - -y 30 -Y 1000 -o $@ $(DATA_URL); do echo "retrying..."; sleep 2; done

nb-build: ## Convert notebooks/cw1.py (jupytext) -> cw1.ipynb
	uv run jupytext --to ipynb $(NB).py

nb-run: ## Execute cw1.ipynb in place from a fresh kernel
	uv run jupyter nbconvert --to notebook --execute --inplace $(NB).ipynb

notebook: nb-build nb-run ## Build and execute the notebook

app: ## Run the Streamlit app locally
	uv run streamlit run app/Home.py

docker: ## Build and run the app in Docker on :8501
	docker build -t mlda-cw1 .
	docker run --rm -p 8501:8501 mlda-cw1

report: ## Convert report/report.md -> report/report.docx (with TOC)
	uv run python -c "import pypandoc; pypandoc.convert_file('report/report.md', 'docx', outputfile='report/report.docx', extra_args=['--toc', '--resource-path=report'])"

zip: ## Build the submission zip MLDA.CW1.17920.zip
	rm -f $(ZIP)
	zip -r $(ZIP) report/report.docx $(NB).ipynb $(DATA_ZIP) src requirements.txt pyproject.toml uv.lock -x '*__pycache__*'

clean: ## Remove caches and build outputs
	find . -name __pycache__ -not -path "./.venv/*" -exec rm -rf {} +
	rm -rf .ipynb_checkpoints $(ZIP)
