# Data targets: fetch sources, transform with dbt, package releases. Included by the root Makefile,
# so run them from the repo root (`make transform`); paths are relative to it.

.PHONY: fetch-usaspending transform dist lift graphs lift-schemas explorer data-docs

# Newest snapshot of each source, as an absolute path so warehouse views work from any directory.
# Override with e.g. `make transform USASPENDING_SNAPSHOT=$PWD/data/sources/usaspending/raw/2026-10-04`.
USASPENDING_SNAPSHOT ?= $(abspath $(lastword $(sort $(wildcard data/sources/usaspending/raw/20*))))
DBT := uv run dbt
DBT_FLAGS := --project-dir data/transform --profiles-dir data/transform \
	--vars '{usaspending_snapshot: $(USASPENDING_SNAPSHOT)}'

fetch-usaspending: ## Download DoD bearing awards (PSC 31, FY2023-25) to data/sources/usaspending/raw/
	uv run python -m sco.fetch_usaspending

transform: ## Build data/warehouse.duckdb from the newest snapshots with dbt, and run its tests
	@test -n "$(USASPENDING_SNAPSHOT)" || { echo "No USAspending snapshot; run 'make fetch-usaspending'"; exit 1; }
	$(DBT) build $(DBT_FLAGS)

dist: ## Build a data release in data/dist/: Parquet tables, RDF graph, DuckDB catalog, raw archive, notes
	uv run python -m sco.release build

lift: ## Lift the tables in data/dist/ into RDF graphs in data/graph/: one per source, one per model
	uv run python -m sco.lift

graphs: ## Regenerate every mapping's graph.ttl (each study's, and each released model's example) and the fuel records' source.nt
	uv run python -m sco.lift --examples

lift-schemas: ## Regenerate data/schemas/ after a model's ontology changes (takes about a minute)
	uv run python -m sco.lift --schemas

explorer: ## Assemble the data explorer (SPARQL over the fuel study, in the browser) in site/explorer/
	uv run python -m sco.explorer

data-docs: ## Regenerate data/DICTIONARY.md from the published models' YAML
	uv run python -m sco.dictionary
