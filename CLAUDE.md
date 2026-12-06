# CLAUDE.md

BFO 2020–aligned supply chain ontology. See README.md for layout and workflow.

## Commands

- `make test`: pytest (CQ tests, SHACL, structural checks). Must pass.
- `make reason`: HermiT consistency check. ROBOT runs in Docker when there's no local Java.
- `make components`: regenerate after editing `ontology/src/templates/*.tsv`. Commit the output.
- `uv run sco query CQ-NNN -s <scenario>`: run one CQ.
- `make research-build`: regenerate `research/reference/iof-scro/build/` after `make refresh-iof`. Commit the output.
- `make lift`: lift the tables in `data/dist/` into RDF in `data/graph/` after editing `data/mappings/`.
  `make dist` already includes the graph in a release.
- `make lift-schemas`: regenerate `data/schemas/` after `make research-build` changes the IOF ontology. Commit the output.
- `make lift-examples`: regenerate each mapping's `example/lifted.ttl`, and `data/mappings/fuel_records/source.nt`
  and its readings, after editing rules, mappings, or tables. Commit the output.
- `data/mappings/fuel_records/` is hand-written study data, never released (ADR-0006). Every row cites the manual
  section it follows.
- `dlms_synth__*` tables are a generated source: `make transform` derives them from the awards, in
  `data/transform/models/dlms_synth/`. Everything in them is invented. They are published, so every table's
  description must start with "Synthetic" and every row must have `synthetic = true`.
- `make query-page`: assemble the data explorer (SPARQL over the fuel study, in the browser) in `site/`. Its examples
  are `data/query/examples/*.rq` and each reading's `cq/CQ-NNN.rq`.
- `make data-docs`: regenerate `data/DICTIONARY.md` after editing a published dbt model's YAML. Commit the output.

## Rules

- Every `sco:` class needs `rdfs:label`, `skos:definition` (genus–differentia), and a path to a BFO class.
- Reference BFO by OBO IRI with a label comment: `obo:BFO_0000196  # bearer of`. Verify IRIs against
  `ontology/imports/bfo-core.owl`; don't guess them.
- Never assert membership in a defined class (e.g. `sco:Supplier`); the reasoner infers it.
- Keep TBox (`ontology/`) and ABox (`scenarios/`) separate.
- Record modeling decisions in `docs/adr/`. Don't silently resolve an open ADR.
- `docs/literature/library.bib` is a Zotero auto-export; never edit it by hand. Paper notes go in
  `docs/literature/notes/<citekey>.md`, copied from `docs/literature/_template.md`. Link them with
  `informs: [CQ-NNN, ADR-NNNN]`, and cite in CQs/ADRs as `[@citekey]`.
