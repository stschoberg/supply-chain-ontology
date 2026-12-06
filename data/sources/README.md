# Sources

Each source's records, and how they become RDF in their own terms. Tables become instance data in two layers
([ADR-0005](../../decisions/0005-two-layer-lifting.md)), and the line between them is the line between `data/` and
`studies/`:

- **Layer 1 is data:** what was recorded, in the source's own terms. It lives here, one directory per source.
- **Layer 2 is a study:** what an ontology makes of the records. Its rules are a study's reading, in
  `studies/<study>/readings/<model>/`, such as the [procurement study](../../studies/procurement/README.md)'s reading
  into SCRO and the [fuel study](../../studies/fuel/README.md)'s two.

```
release tables ──► layer 1: a graph per source, in its terms ──► layer 2: a graph per model
  (data/dist/)       <source>.nt.gz + <source>.schema.ttl      <model>.nt.gz + <model>.schema.ttl
```

```bash
make dist             # build a release in data/dist/, including the graphs of both layers
make lift             # lift data/dist/'s tables into data/graph/: layer 1, then every layer 2 target
make lift-examples    # regenerate each layer 2 target's example/lifted.ttl after editing its rules
```

Mappings are [YARRRML](https://rml.io/yarrrml/), run by [Morph-KGC](https://morph-kgc.readthedocs.io/):

```
data/sources/<source>/
  README.md          where the source comes from, and what it can't tell you
  schema.ttl         layer 1: the source's terms
  <table>.yml        layer 1: one mapping per published table
studies/<study>/readings/<model>/<source>/
  NN-*.rq            layer 2: rules into one model's terms
  example/           source.nt (a few real rows) and lifted.ttl (what the rules make of them)
```

Each `lifted.ttl`, and each study reading's, is an OWL ontology of its own: it imports the model's ontology and
declares every class, property, and individual it uses. Without the declarations an OWL parser reads the
properties as annotations, and a reasoner such as HermiT infers nothing through them. With them, the file opens as
written in Protégé or ROBOT (with `ontologies/external/iof/catalog-v001.xml` to resolve the import offline).

## Layer 1: the source in its own terms

| Source | Graph | Schema |
|---|---|---|
| [`usaspending/`](usaspending/) | `usaspending.nt.gz`: awards and entities | `usas:` |
| [`dlms_synth/`](dlms_synth/) | `dlms_synth.nt.gz`: **synthetic** logistics records, one class per kind of DLMS transaction | `dlms_synth:` |

[`fuel_records/`](fuel_records/) is a study source: hand-written tables, with their `source.nt`, invented for the
[fuel study](../../studies/fuel/README.md) and never released ([ADR-0006](../../decisions/0006-readings-of-the-study-records.md)).

A synthetic source's nodes live under `https://w3id.org/sco/data/synthetic/`, so no invented statement is ever
about a real node. Its records link out to the real awards they were generated for, which is how the two graphs
join when loaded together.

The rules:

- **Entities are decided in dbt.** A thing is a node when it has its own published table with a key. To add one,
  add the table (with key and foreign-key tests), not a clever mapping.
- **One mapping per table, and it is mechanical.** A row is a node, every column is one property named after it
  (`total_obligated_amount` → `usas:totalObligatedAmount`), and a foreign key is a link. Tests fail if a column is
  unmapped or a mapping has more than one block.
- **Codes without a table stay literals** (PSC, NSN, CAGE).
- **No interpretation.** No suppliers, products, or roles, and nothing under BFO. That's layer 2.
- **Instance IRIs come from identifiers:** `https://w3id.org/sco/data/<kind>/<identifier>`, the same in every release.
- **Missing values produce no triple.**

Prefixes in a mapping must match `sco.namespaces` (`USAS`, `DATA`).

`uv run python -m sco.lift --tables <dir>` lifts any directory holding a release's files, such as a downloaded
release. Morph-KGC is fetched on first use into its own environment; it isn't a project dependency.

### Adding a source

1. `<source>/schema.ttl` and a `<source>/<table>.yml` per published table, following `usaspending/`.
2. Its namespace in `sco.namespaces`, and its tables in `ROW_CLASSES` in [`lift.py`](../../src/sco/lift.py).
3. Tests like `tests/test_lift.py`.

## Layer 2: a model's terms

Rules from a source's layer 1 graph into the terms of one model: an ontology we want to see the data in. Each set of
rules is a study's reading; a model in a data release is built from the reading `MODELS` names.

| Target | Model | Status |
|---|---|---|
| [`procurement/readings/iof-scro/usaspending/`](../../studies/procurement/readings/iof-scro/usaspending/README.md) | IOF Core + SCRO, the published BFO-based stack | First trial: parties, identifiers, amount |
| [`procurement/readings/iof-scro/dlms_synth/`](../../studies/procurement/readings/iof-scro/dlms_synth/README.md) | The same model graph, from the **synthetic** source | Shipments, transport, receiving, places |
| a reading into SCO | Our own ontology | Not started |

The rules:

- **Rules run in [Oxigraph](https://github.com/oxigraph/oxigraph)**, the same engine the query page uses, so a rule
  behaves the same in a release build and in the browser, and a full release maps in seconds.
- **One SPARQL CONSTRUCT rule per modeling decision**, in a numbered `.rq` file whose name says what it claims
  (`02-recipient-is-organization-with-supplier-role.rq`). Each reads only the layer 1 graph, never another rule's
  output, so a rule can be argued about, changed, or dropped on its own.
- **Assert the least.** Give a recipient a supplier role and let the reasoner infer it is a supplier.
- **Leave out what doesn't fit**, and list it in the target's README. An unmapped property is a result.
- **Keep a small example** of real rows and what the rules make of them. Tests check it is current, uses only
  terms the target ontology declares, and gives the expected inferences.

### One graph per model

A model graph holds every source that has rules for that model, with the same node identifiers as the source
graphs, and asserted facts only ([ADR-0005](../../decisions/0005-two-layer-lifting.md)).

Models are listed in `MODELS` in [`lift.py`](../../src/sco/lift.py), each with its ontology file. An experimental model's
graph is written as `<model>.experimental.nt.gz`, and the release notes say its mapping is incomplete and will
change. Clear the flag once its rules are settled enough to cite.

## Stable schemas

Every graph is published as `<name>.schema.ttl` and `<name>.nt.gz` ([release assets](../ENGINEERING.md#data-releases)).
A model's ontology has unnamed nodes, which get random names each time a file is read. So that a graph is the same
bytes on every build, `data/schemas/<model>.nt` holds each ontology with stable names. It is committed, and
`make lift-schemas` rebuilds it (about a minute) when the ontology changes; a test fails if it is out of date.
