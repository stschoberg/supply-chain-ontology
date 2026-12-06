# The procurement study

**Do real DoD procurement records fit SCRO?** USAspending.gov publishes the Defense Department's contract awards,
which say who agreed to supply what. We read the awards for bearings (FY2023–25) into IOF Core and the Supply Chain
Reference Ontology (SCRO), and, since awards stop at the contract, synthetic logistics records generated for each
award in the shape of the DoD's own transaction standard (DLMS): shipment notices, receipts, requisitions, issues.

| | |
|---|---|
| [readings/iof-scro/usaspending/](readings/iof-scro/usaspending/README.md) | The awards in SCRO: parties, identifiers, amounts, and what had no home |
| [readings/iof-scro/dlms_synth/](readings/iof-scro/dlms_synth/README.md) | The **synthetic** logistics records in SCRO: shipments, transport, receiving, places, and what SCRO lacks |
| [data/sources/](../../data/sources/README.md) | The records themselves, in their own terms ([USAspending](../../data/sources/usaspending/README.md), [DLMS, synthetic](../../data/sources/dlms_synth/README.md)) |
| [data/](../../data/README.md) | The public data releases: the tables, and the graphs of both layers |

What it found, in short:

- **The awards fit, and the reasoner does its part.** Every award maps, and OWL 2 RL infers that the recipients are
  suppliers and the agencies buyers, and, by SCRO's definitions, customers too.
- **Much of an award has no home.** The rules use 8 of the source's 25 properties. Product codes, competition, and
  dates are left out: a product in IOF is a particular physical thing, and an agreement is a continuant with no
  process to date.
- **DoD's logistics vocabulary is largely missing.** SCRO has no acceptance, inspection, or discrepancy class;
  requisitions against stock and due-ins have no clear home; and the records' single activity code is a place, a
  building, and an organization at once.

Every data release ships this study's reading as its `iof-scro` model graph, flagged experimental: its rules are
listed in `MODELS` in [`lift.py`](../../src/sco/lift.py), and their status is in [data/sources/](../../data/sources/README.md#layer-2-a-models-terms).
