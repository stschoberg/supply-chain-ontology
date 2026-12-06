# SCO: the Supply Chain Ontology

Our own BFO 2020–aligned supply chain ontology, with the competency questions, scenario, and shapes that test it.
It is the project's baseline: what a small ontology built directly on BFO looks like for supply chains, beside the
published IOF stack the studies examine. The fuel study also uses a few of its terms (sample, volume, units).

| | |
|---|---|
| [src/sco-edit.ttl](src/sco-edit.ttl) | **The ontology (TBox).** Edit this in Protégé or a text editor. |
| [src/templates/](src/templates/) | Spreadsheet-maintained classes ([ROBOT templates](https://robot.obolibrary.org/template)). Run `make components` after editing. |
| [components/](components/) | OWL generated from the templates. Committed so Python tooling works without Java. |
| [../external/bfo/](../external/bfo/) | BFO 2020 core, which SCO imports, pinned with the other external ontologies. |
| [catalog-v001.xml](catalog-v001.xml) | Maps import IRIs to local files, for Protégé and ROBOT. |
| [competency-questions/](competency-questions/) | `CQ-NNN.md` (the question and why it matters) and `CQ-NNN.rq` (the SPARQL that answers it). |
| [scenarios/](scenarios/) | Hand-written instance data (ABox), one folder per scenario, with each CQ's expected results. |
| [shapes/](shapes/) | SHACL shapes: closed-world data-quality checks. |
| [modeling-patterns.md](modeling-patterns.md) | Patterns we reuse, such as roles instead of subclasses. |
| `release/` | Build outputs (`make release`). Gitignored; CI uploads them as artifacts. |

## Quick start

```bash
uv sync                          # Python deps (rdflib, owlrl, pyshacl)
make test                        # CQ tests, SHACL validation, structural checks
uv run sco list                  # list competency questions and scenarios
uv run sco query CQ-002          # run a CQ against a reasoned scenario
```

ROBOT targets (the OWL toolchain) run in Docker, so you don't need to install Java. If a working local Java is
found, as in CI, it's used instead.

```bash
make reason                      # OWL 2 DL consistency check with HermiT
make report                      # ontology quality report
make release                     # build release/
make help                        # all targets
```

## Adding to the ontology

1. **Add a competency question:** write `competency-questions/CQ-NNN.md` and `CQ-NNN.rq`.
2. **Extend the ontology** to support it: `sco-edit.ttl` or a template. Every class needs a label and a
   `skos:definition`, and must be rooted in BFO.
3. **Add or extend a scenario,** with expected results in `scenarios/<name>/expected/CQ-NNN.csv`.
4. `make test && make reason` should pass. CI enforces both on every PR.
5. **Record non-obvious modeling choices** as an ADR in [decisions/](../../decisions/).

## How the pieces fit

```
  competency question ──► SPARQL query (.rq) ──┐
                                               ▼
  TBox (sco-edit + imports) ─┐            ┌─ query results ──► compare to scenarios/*/expected/*.csv
                             ├─► reason ──┤
  scenario ABox (data.ttl) ──┘            └─ SHACL validate ──► data-quality report
```

- **OWL reasoning** (open world) classifies things and infers facts, e.g. an organization bearing a supplier role
  *is* a supplier.
- **SHACL** (closed world) checks that data is complete, e.g. a supply process with no product is an error.
- **SPARQL** answers the CQs over the reasoned graph, including closed-world questions like "exactly one supplier".

Tests use OWL 2 RL (pure Python, fast). `make reason` runs full OWL 2 DL with HermiT over the TBox.

## Conventions

- Namespace: `https://w3id.org/sco/` (prefix `sco:`). Not yet registered with w3id; see
  [ADR-0003](../../decisions/0003-iri-scheme.md).
- BFO terms are referenced by their OBO IRIs (`obo:BFO_0000196`), with the label in a trailing comment.
- Classes are UpperCamelCase, properties lowerCamelCase, and labels are lowercase English.
- Definitions use the genus–differentia form: "A *[parent]* that *[distinguishing features]*."
