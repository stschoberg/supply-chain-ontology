# ADR-0009: Volumes and units

- **Status:** Proposed
- **Date:** 2026-12-06
- **Deciders:**

## Context

Every fuel record states gallons: a shipment's net and gross gallons, a receipt's opening, closing, net and gross
gallons, a sale's, an injection's, a DD Form 2920 row's, a sample's gallons represented, a tank's rated capacity. The
aligned SCRO reading (`data/mappings/fuel_records/iof-scro-aligned/`) mapped none of them, so it could say which
refinery lots stand behind a portion of fuel but not how much of the portion came from each.

IOF Core has value expressions (`iof:ValueExpression`, `iof:hasSimpleExpressionValue`) and relates them to what they
measure (`iof:isMeasuredValueOfAtSomeTime`) or express (`iof:isValueExpressionOfAtSomeTime`). It has no units of
measure and no quality of volume. SCRO adds neither. BFO has quality and disposition but no particular qualities.

Bulk fuel adds two wrinkles. A volume of petroleum is stated either as observed (gross) or corrected to 60 °F (net,
ASTM D1250 / API MPMS 11.1); DoD accounts in net gallons. And the industry counts in both gallons and 42-gallon
barrels.

## Decision

- **Volume is a quality** (`sco:Volume` ⊑ BFO quality), borne by each portion of fuel, each shipment's fuel, the fuel
  sold and the additive. A portion bears one volume quality through its life; each figure on a record is a value
  expression that measures it at some time. Closely matches PATO's volume (PATO_0000918).
- **Net and gross are bases, not two qualities.** Both are value expressions of the same volume, with `sco:onBasis`
  `sco:netBasis` or `sco:grossBasis` (instances of `sco:VolumeBasis`, a generically dependent continuant). A sample's
  gallons represented are taken as net, the basis of the book inventory they match. The additive's gallons have no
  stated basis and get none.
- **Capacity is a disposition** (`sco:VolumetricCapacity` ⊑ BFO disposition) of the tank. Its rated gallons are a
  value expression of it (`iof:isValueExpressionOfAtSomeTime`), not a measurement of any fuel.
- **Units are SCO terms matched to QUDT.** `sco:UnitOfMeasure` (a generically dependent continuant) with `sco:gallon`
  and `sco:barrel`, each `skos:exactMatch` its QUDT unit (`unit:GAL_US`, `unit:BBL_US`). `sco:hasUnit` relates a value
  expression to its unit, and `sco:gallonsPerUnit` (1 and 42) lets a query convert. QUDT is not imported: it is
  large, outside BFO, and its unit class would be a second root. If [ADR-0001](0001-mid-level-ontology.md) chooses
  CCO, its measurement unit replaces `sco:UnitOfMeasure`.
- **Records keep the unit they used.** Every figure is stated in gallons, as on the record; barrels are computed at
  query time, never stored, so nothing has to be kept in step.
- **Each value expression is part of the record that states it** (BFO has continuant part), as IOF Core's measurement
  results are in rule 15. That is how a query finds the opening, input and closing gallons of one receipt.
- **What a sample represents.** `sco:represents` relates a sample to the fuel whose qualities its results stand for
  (rule 14). It is not a sub-property of drawn from: a composite sample can represent fuel it was not drawn from in
  full.

Rule 23 maps the figures; rules 03, 06, 11 and 16 give each portion its volume and each tank its capacity.
`queries/share-of-a-mixing.rq` computes how much of a portion came from each input of the mixing it was drawn from.

## Consequences

- The data can say that the 20,000 gallons sold on SA-001 are 42.86% fuel from the Korean lot (8,573 gallons, 204
  barrels) and 57.14% the fuel already in tank T3, from the Texas lots. That rests on two assumptions the query states:
  the tank was well mixed, and the share is one mixing deep (an input that was itself a mixture lists its lots without
  splitting its share).
- Checks become possible on the data, not just the tables: a receipt's opening plus received gallons equal its
  closing gallons; the receipt variance follows from the shipped and received net gallons; no tank holds more than
  its capacity.
- Temperature and API gravity, which convert gross to net, are not mapped; the conversion stays on the record.
- **Out of scope:** the ledger's book entries (`ledger_transactions.csv`) are accounting records about the fuel, not
  measurements of it; mapping them needs a decision on accounts and balances, deferred to a later ADR.
