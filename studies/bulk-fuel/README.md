# Bulk fuel

**Can a BFO-based supply chain ontology trace bulk stuff?** Bulk fuel is mixed in tanks, re-batched, regraded,
sampled, and changes custody, so "the same fuel" is exactly what's in question. We wrote invented DoD fuel records
that put each of those cases on paper once, and mapped them into the Supply Chain Reference Ontology (SCRO), which
is built on BFO through IOF Core, in two ways. This is the case study of the article.

| | |
|---|---|
| [The records](../../data/sources/fuel_records/) | The invented records, kept with the other data in `data/sources/fuel_records/`: 14 tables, their mappings into RDF, and [source.nt](../../data/sources/fuel_records/source.nt) |
| [scro-baseline/](scro-baseline/README.md) | **Baseline:** each record mapped to the nearest SCRO term, as SCRO is published, and where that runs out (the findings). Its `rules/`, the `graph.ttl` they make, and its `queries/` |
| [scro-extended/](scro-extended/README.md) | **Extended:** BFO's patterns applied more fully, with terms of our own for what SCRO lacks. Laid out the same way |
| [questions/](questions/README.md) | The competency questions the study asks, CQ-003 to CQ-009, and what each mapping answers |
| [The explorer](https://stschoberg.github.io/supply-chain-ontology/) | Query the records and both mappings with SPARQL in your browser |
| [Download](https://github.com/stschoberg/supply-chain-ontology/releases/tag/bulk-fuel-2026-12-09) | The tables as CSV, the records in RDF, and both graphs with what a reasoner infers from each, as release `bulk-fuel-2026-12-09`. Cite that tag |

The records follow DoD Manual 4140.25 (Vols. 1, 9, 12) and MIL-STD-3004D, and every row cites the section it
follows in its `follows` column. The values and events are made up: the DoD's fuel systems are not public. They are
never in a data release ([ADR-0006](../../decisions/0006-readings-of-the-study-records.md)); the study has releases of
its own, tagged `bulk-fuel-YYYY-MM-DD`.

## The story

Ten events at two fuel support points (DFSPs), February–March 2026, built so each traceability case occurs once.
The fuel comes from two refineries: R1 in Texas and R2 in Ulsan, South Korea.
Quantities are net gallons.

| # | Date | Event | Case |
|---|---|---|---|
| 1 | Feb 2–4 | Refinery batch RB-101 of Jet A, from R1 in Texas, arrives at ZA0001 by barge and goes into tank T1 (199,640 gal). | mixing |
| 2 | Feb 5–6 | Batch RB-102 arrives by pipeline into the same tank (279,580 gal). Nothing records that the two are now mixed. | mixing |
| 3 | Feb 9 | 383 gal of additive (FSII) is injected into T1, which turns Jet A into JP-8. | grade change |
| 4 | Feb 10 | Sample S-2026-0041, standing for all 479,603 gal in T1, passes its test. | sampling |
| 5 | Feb 15–19 | 400,000 gal ships from T1 to tank T3 at ZB0002. A certificate re-batches it as CA-55, "from RB-101 and RB-102". | re-batching |
| 6 | Mar 2 | T2's JP-5, on specification, is **regraded** to JP-8 to meet a need. The fuel does not change. | grade change |
| 7 | Mar 5–12 | T4's JP-5 fails its flash point test and is **downgraded** to JP-8. | grade change |
| 8 | Mar 15 | ZA0001's responsible officer hands the account to a successor (DD Form 2920). No fuel moves. | accountability |
| 9 | Mar 20 | 20,000 gal from T3 is sold to a unit. Ownership passes from the DWCF. | ownership |
| 10 | Feb 10–25 | Batch RB-201 of JP-8, from R2 in South Korea, arrives at ZB0002 by tanker and goes into T3 (299,250 gal), on top of the fuel from ZA0001. Nothing records that T3 now holds fuel from two countries. | mixing across sources |

Events 6 and 7 are the same change on paper, JP-5 to JP-8; only the sample results tell them apart. Event 10 was
added later, so it is numbered out of date order; the sale in event 9 comes after it.

## The data

The 14 tables in [tables/](../../data/sources/fuel_records/tables/) are the records the manuals describe:

- **Movements:** shipments, receipts, ledger transactions, sales.
- **Quality:** certificates (and the batches a certificate re-batches from), samples, test results.
- **Changes:** grade changes, additive injections.
- **Who's responsible:** activities (DFSPs and other parties), tanks, officer appointments, account transfers.

What the manuals show, and the records keep:

- **No record names a portion of fuel.** Records name a document, a tank, or a grade at a site.
- **A batch number is on shipments and certificates, never on a tank.** Mixing the same grade in a tank leaves no
  record at all (MIL-STD-3004 §5.9.3.3).
- **Grade changes only by approved events,** and a regrade and a downgrade are entered the same way in the ledger.
- **Responsibility attaches to the account, not the fuel.** Officers are appointed to a DFSP, and the fuel is owned
  by the DWCF until it is sold.

[`test_bulk_fuel_tables.py`](../../tests/test_bulk_fuel_tables.py) checks the tables agree with each other: quantities
balance, keys resolve, the handover totals match the books.

## The two mappings

Two steps, as for the other sources ([ADR-0005](../../decisions/0005-two-layer-lifting.md)):

1. **Records into RDF, as they are:** [`<table>.yml`](../../data/sources/fuel_records/tanks.yml) turns each row into a node, giving
   [source.nt](../../data/sources/fuel_records/source.nt). Nothing is a portion of fuel or a batch yet, because no record is one.
2. **The baseline graph:** the rules in [scro-baseline/](scro-baseline/README.md) decide what the records are about, one
   decision per rule, each marked as SCRO's or ours. Output: [scro-baseline/graph.ttl](scro-baseline/graph.ttl). What
   the mapping shows (no lot is ever inferred; parthood has no time; a regrade and a downgrade come out the same)
   is in [its findings](scro-baseline/README.md#findings).
3. **The extended graph:** the rules in [scro-extended/](scro-extended/README.md) read the same
   records, applying BFO's and SCRO's design patterns more fully, with a few SCO terms where SCRO has none: new fuel
   after an injection, material states for a regrade or downgrade, lots asserted
   ([ADR-0007](../../decisions/0007-asserting-lots-in-the-aligned-scro-reading.md)), and DLA Energy's fuel stored
   and sold at the DFSP. Output: [scro-extended/graph.ttl](scro-extended/graph.ttl).

`make graphs` rebuilds all three.
