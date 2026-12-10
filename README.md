# supply-chain-ontology

**What can BFO do for supply chains?** We asked it through a few studies of a published BFO-based supply chain
ontology (the Industrial Ontologies Foundry's SCRO), an ontology of our own, and real and invented DoD records.
The article, [*Following the Fuel: Testing a BFO-Based Supply Chain Ontology on Bulk Fuel*](https://stschoberg.github.io/supply-chain-ontology/), tells the story;
this repository holds the evidence.

[PHI 598, BFO Intro, Fall 2026](https://aowiki.nsm.buffalo.edu/index.php/BFO-Intro-Fall-2026) · Sam Eskew &
Sam Schoberg · **[Read the article](https://stschoberg.github.io/supply-chain-ontology/)** · [Explore the data in your browser](https://stschoberg.github.io/supply-chain-ontology/explorer/)

## The studies

| Study | Question | Where |
|---|---|---|
| **Bulk fuel** | Can a BFO-based ontology trace bulk stuff that is mixed, re-batched, and regraded? The article's case study. | [studies/bulk-fuel/](studies/bulk-fuel/README.md) |
| **BFO in SCRO** | How does BFO shape IOF Core and SCRO, layer by layer? | [studies/bfo-in-scro/](studies/bfo-in-scro/README.md), [the notebook](https://stschoberg.github.io/supply-chain-ontology/notebook/) |
| **DoD procurement** | Do real DoD contract awards, and synthetic logistics records for them, fit SCRO? | [studies/dod-procurement/](studies/dod-procurement/README.md) |

Each study reads records from [data/](data/README.md), which holds what was recorded, in the records' own terms;
the studies hold what ontologies make of them. They share an ontology of our own, **[SCO](ontologies/sco/README.md)**:
a BFO 2020–aligned baseline with its own competency questions, scenario, and shapes.

## What we found

- **Roles carry most of SCRO's weight.** Sorted into BFO's hierarchy, the largest single group of SCRO's 114 classes
  is roles (27). Supplier, shipment, lot, inventory, and node are each defined as an ordinary thing bearing a role.
- **SCRO says which fuel, not when.** Being part of a tank's fuel, being classified by a grade, and being owned all
  hold only "at some time", so one node stands for a tank's fuel for two months. This comes from BFO 2020's OWL
  release, whose parthood is not indexed by time. [The baseline graph](studies/bulk-fuel/scro-baseline/README.md#findings),
  [F-002](studies/bfo-in-scro/findings/F-002.md).
- **SCRO never recognizes a lot.** Lot and lot identifier are each defined through the other, so no reasoner can
  conclude either; the batches only ever come out as "traceable resource units". Confirmed with HermiT (OWL 2 DL).
  [The baseline graph](studies/bulk-fuel/scro-baseline/README.md#findings).
- **Careful modeling fixes some of this, not time.** An extended graph of the same records, with SCRO's terms and a
  few of our own, fixes grades, lots, and custody, but still dates nothing but processes.
  [The extended graph](studies/bulk-fuel/scro-extended/README.md).

## What's here

| | |
|---|---|
| [studies/](studies/) | The [bulk fuel](studies/bulk-fuel/README.md), [BFO in SCRO](studies/bfo-in-scro/README.md), and [DoD procurement](studies/dod-procurement/README.md) studies: what ontologies make of the data |
| [ontologies/](ontologies/) | [SCO](ontologies/sco/README.md), our ontology and its test bench, and the [pinned external ontologies](ontologies/external/) (BFO, IOF Core, SCRO) |
| [explorer/](explorer/) | The page that runs SPARQL over the fuel study in the browser, [published here](https://stschoberg.github.io/supply-chain-ontology/explorer/) |
| [data/](data/README.md) | What was recorded: [each source](data/sources/README.md) in its own terms (USAspending, synthetic DLMS, the fuel records), the dbt pipeline, and the public data releases |
| [literature/](literature/README.md) | Notes on the papers we read, and the Zotero bibliography |
| [decisions/](decisions/) | The modeling decisions we made, and why |
| `src/sco/`, `tests/` | All the Python (lifting, releases, the explorer build) and the test suite |

## Reproduce it

```bash
uv sync           # Python dependencies
make test         # every test, including each study's findings
make reason       # OWL 2 DL consistency check with HermiT (runs in Docker if Java isn't installed)
make explorer     # build the explorer in site/explorer/; serve it with python -m http.server -d site
make help         # every target
```

## Limits

- **The fuel records are invented.** The DoD's fuel systems aren't public. The records follow the manuals' structure,
  which is what the study tests: what an ontology can *express* about records shaped like these.
- **One domain ontology.** We test SCRO, release 202603. Mapping the records into CCO and Keet's Stuff Ontology is future work.
- **Open decisions stay open.** Which mid-level ontology SCO uses ([ADR-0001](decisions/0001-mid-level-ontology.md))
  and how it represents time ([ADR-0002](decisions/0002-time-and-change.md)) are still proposals.
- **SCO is a baseline,** not a finished ontology: two competency questions and one scenario.

## Working on it

- **SCO:** building, testing, and extending the ontology is in [its README](ontologies/sco/README.md).
- **The bulk fuel study:** `make graphs` rebuilds the records' graph and each mapping's `graph.ttl` after a table,
  mapping, or rule changes ([studies/bulk-fuel/](studies/bulk-fuel/README.md#the-two-mappings)).
- **Data releases:** `make fetch-usaspending`, `make transform`, and `make dist` build a release of the procurement
  tables and graphs. How to use the data: [data/README.md](data/README.md). Publishing and adding a source:
  [data/ENGINEERING.md](data/ENGINEERING.md). Lifting tables into RDF: [data/sources/](data/sources/README.md).
- **The BFO in SCRO study:** its method is in [its README](studies/bfo-in-scro/README.md); the notebook is rebuilt and
  published on every push to `main`. `make refresh-iof` and `make iof-build` update the pinned IOF release in
  [ontologies/external/iof/](ontologies/external/iof/README.md) and the tables derived from it.
