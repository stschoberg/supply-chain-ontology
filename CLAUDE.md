# CLAUDE.md

BFO 2020–aligned supply chain ontology. See README.md for layout and workflow.

## Commands

- `make test`: pytest (CQ tests, SHACL, structural checks). Must pass.
- `make reason`: HermiT consistency check. ROBOT runs in Docker when there's no local Java.
- `make components`: regenerate after editing `ontologies/sco/src/templates/*.tsv`. Commit the output.
- `uv run sco query CQ-NNN -s <scenario>`: run one CQ.
- `make research-build`: regenerate `ontologies/external/iof/build/` after `make refresh-iof`. Commit the output.
- `make lift`: lift the tables in `data/dist/` into RDF in `data/graph/` after editing `data/sources/`.
  `make dist` already includes the graph in a release.
- `make lift-schemas`: regenerate `data/schemas/` after `make research-build` changes the IOF ontology. Commit the output.
- `make lift-examples`: regenerate each reading's `lifted.ttl` (a released model's `example/lifted.ttl`, and the fuel
  study's readings) and `data/sources/fuel_records/source.nt`, after editing rules, mappings, or tables. Commit the output.
- `data/` is what was recorded: each source's tables, mappings, and schema (layer 1) in `data/sources/<source>/`.
  `studies/` is what ontologies make of it: each set of rules (layer 2) is a study's reading, in
  `studies/<study>/readings/<model>/`.
- `data/sources/fuel_records/` is hand-written data for the fuel study, never released (ADR-0006). Every row cites
  the manual section it follows.
- `dlms_synth__*` tables are a generated source: `make transform` derives them from the awards, in
  `data/transform/models/dlms_synth/`. Everything in them is invented. They are published, so every table's
  description must start with "Synthetic" and every row must have `synthetic = true`.
- `make query-page`: assemble the data explorer (SPARQL over the fuel study, in the browser) in `site/`. Its examples
  are `explorer/examples/*.rq` and each reading's `cq/CQ-NNN.rq`.
- `make data-docs`: regenerate `data/DICTIONARY.md` after editing a published dbt model's YAML. Commit the output.

## Rules

- Every `sco:` class needs `rdfs:label`, `skos:definition` (genus–differentia), and a path to a BFO class.
- Reference BFO by OBO IRI with a label comment: `obo:BFO_0000196  # bearer of`. Verify IRIs against
  `ontologies/external/bfo/bfo-core.owl`; don't guess them.
- Never assert membership in a defined class (e.g. `sco:Supplier`); the reasoner infers it.
- Keep TBox (`ontologies/sco/`) and ABox (`ontologies/sco/scenarios/`) separate.
- Record modeling decisions in `decisions/`. Don't silently resolve an open ADR.
- `literature/library.bib` is a Zotero auto-export; never edit it by hand. Paper notes go in
  `literature/notes/<citekey>.md`, copied from `literature/_template.md`. Link them with
  `informs: [CQ-NNN, ADR-NNNN]`, and cite in CQs/ADRs as `[@citekey]`.
