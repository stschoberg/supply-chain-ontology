# supply-chain-ontology

**What can BFO do for supply chains?** We asked it through a few studies of a published BFO-based supply chain
ontology (the Industrial Ontologies Foundry's SCRO), an ontology of our own, and real and invented DoD records.
The article, *Following the Fuel: Testing a BFO Supply Chain Ontology on Bulk Goods* (link TBD), tells the story;
this repository holds the evidence.

[PHI 598, BFO Intro, Fall 2026](https://aowiki.nsm.buffalo.edu/index.php/BFO-Intro-Fall-2026) · Sam Eskew &
Sam Schoberg · **[Explore the data in your browser](https://stschoberg.github.io/supply-chain-ontology/)**

## The studies

| Study | Question | Where |
|---|---|---|
| **Fuel** | Can a BFO-based ontology trace bulk stuff that is mixed, re-batched, and regraded? The article's case study. | [studies/fuel/](studies/fuel/README.md) |
| **IOF layers** | How does BFO shape IOF Core and SCRO, layer by layer? | [research/](research/README.md), [the notebook](https://stschoberg.github.io/supply-chain-ontology/notebook/) |
| **Procurement** | Do real DoD contract awards, and synthetic logistics records for them, fit SCRO? | [data/](data/README.md) |

They share an ontology of our own, **[SCO](ontologies/sco/README.md)**: a BFO 2020–aligned baseline with its own
competency questions, scenario, and shapes.

## What we found

- **Roles carry most of SCRO's weight.** Sorted into BFO's hierarchy, the largest single group of SCRO's 114 classes
  is roles (27). Supplier, shipment, lot, inventory, and node are each defined as an ordinary thing bearing a role.
- **SCRO says which fuel, not when.** Being part of a tank's fuel, being classified by a grade, and being owned all
  hold only "at some time", so one node stands for a tank's fuel for two months. This comes from BFO 2020's OWL
  release, whose parthood is not indexed by time. [The SCRO reading](studies/fuel/readings/iof-scro/README.md#findings),
  [F-002](research/findings/F-002.md).
- **SCRO never recognizes a lot.** Lot and lot identifier are each defined through the other, so no reasoner can
  conclude either; the batches only ever come out as "traceable resource units". Confirmed with HermiT (OWL 2 DL).
  [The SCRO reading](studies/fuel/readings/iof-scro/README.md#findings).
- **Careful modeling fixes some of this, not time.** A second reading of the same records, with the same terms, fixes
  grades, lots, and custody, but still dates nothing but processes.
  [The aligned reading](studies/fuel/readings/iof-scro-aligned/README.md).

## What's here

| | |
|---|---|
| [studies/fuel/](studies/fuel/README.md) | The fuel study: the records, both readings of them, and their findings |
| [ontologies/sco/](ontologies/sco/README.md) | Our ontology and its test bench |
| [explorer/](explorer/) | The page that runs SPARQL over the fuel study in the browser, [published here](https://stschoberg.github.io/supply-chain-ontology/) |
| [research/](research/README.md) | The IOF layers study: the pinned IOF release, the notebook, and the findings |
| [data/](data/README.md) | The procurement study's pipeline and its public data releases, and the code that lifts tables into RDF |
| [literature/](literature/README.md) | Notes on the papers we read, and the Zotero bibliography |
| [decisions/](decisions/) | The modeling decisions we made, and why |
| `src/`, `tests/` | Shared Python and the test suite |

## Reproduce it

```bash
uv sync           # Python dependencies
make test         # every test, including each study's findings
make reason       # OWL 2 DL consistency check with HermiT (runs in Docker if Java isn't installed)
make query-page   # build the explorer in site/; serve it with python -m http.server -d site
make help         # every target
```

## Limits

- **The fuel records are invented.** The DoD's fuel systems aren't public. The records follow the manuals' structure,
  which is what the study tests: what an ontology can *express* about records shaped like these.
- **One domain ontology.** We test SCRO, release 202603. Readings in CCO and Keet's Stuff Ontology are future work.
- **Open decisions stay open.** Which mid-level ontology SCO uses ([ADR-0001](decisions/0001-mid-level-ontology.md))
  and how it represents time ([ADR-0002](decisions/0002-time-and-change.md)) are still proposals.
- **SCO is a baseline,** not a finished ontology: two competency questions and one scenario.

## Working on it

- **SCO:** building, testing, and extending the ontology is in [its README](ontologies/sco/README.md).
- **The fuel study:** `make lift-examples` rebuilds the records' graph and each reading's `lifted.ttl` after a table,
  mapping, or rule changes ([studies/fuel/](studies/fuel/README.md#the-readings)).
- **Data releases:** `make fetch-usaspending`, `make transform`, and `make dist` build a release of the procurement
  tables and graphs. How to use the data: [data/README.md](data/README.md). Publishing and adding a source:
  [data/ENGINEERING.md](data/ENGINEERING.md). Lifting tables into RDF: [data/mappings/](data/mappings/README.md).
- **The IOF layers study:** method and findings in [research/README.md](research/README.md); the notebook is rebuilt
  and published on every push to `main`.
