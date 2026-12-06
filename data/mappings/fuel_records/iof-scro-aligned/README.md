# The fuel records in SCRO, aligned

The [SCRO reading](../iof-scro/README.md) with BFO and SCRO design-pattern fixes applied. It reads the same
[fuel records](../README.md) with the same IOF Core and SCRO terms. Where the SCRO reading takes what SCRO gives
and records what is missing, this one fixes what can be fixed with those terms. [lifted.ttl](lifted.ttl) is the
result. The SCRO reading, its findings, and its tests are unchanged; compare the two.

## What changes

| Problem in the SCRO reading | Fix here | Rules |
|---|---|---|
| One fuel node per tank for all time, classified by both grades after a change | New fuel where the fuel physically changed: an injection makes new fuel, and so does a receipt into a tank that already holds fuel, which mixes the two. The receiving takes the shipment and the fuel already there as inputs and puts out the tank's fuel after the receipt. Material states where only the designation changed: a regrade or downgrade has a pre and post state, and the grades classify those. A record dated after an injection is about the new fuel. ([ADR-0002](../../../../docs/adr/0002-time-and-change.md), proposed) | 03, 08–14, 16, 17 |
| Regrade, downgrade, and additization read alike | By kind. Additization is the injection (manufacturing). A regrade is a business process that redesignates the fuel. A downgrade is a change (Core). | 11, 13 |
| A lot is never recognized (finding 1) | Lot and lot identifier asserted, the one exception to asserting no defined class ([ADR-0007](../../../../docs/adr/0007-asserting-lots-in-the-aligned-scro-reading.md)) | 05 |
| Activity code left as a string | An identifier that designates the organization; Core makes that an organization identifier | 01 |
| A DFSP is only an organization | Also a storage facility (SCRO) located in a geospatial site (SCRO), available to the organization, as in the DLMS rules. Tanks are part of the facility and located in the site. The site is the site of the DFSP's processes. | 21 |
| A tank is a bare object, with the fuel located in the tank | The tank has a containment function. Its interior is a site (BFO), located in the tank, and the fuel is located in the interior. | 03 |
| Storage stands in for custody | DLA Energy owns the fuel in the tanks. The DFSP stores it as a service to DLA Energy: a logistics service with the storage as its parts, and a provider role on the DFSP, which SCRO defines as a storage service and a storage service provider role. | 04 |
| The handover doesn't say who hands over | The handover has as parts the outgoing officer's loss of role and the incoming officer's gain of role | 17 |
| Gain and loss of role don't involve the role | Gain has the role as output, loss as input (Core) | 20 |
| Nothing ties an officer to the fuel | The officer's role is realized in the storage of the fuel at their DFSP | 20 |
| A test result describes the sample, as text | Core's measurement pattern: about the sample, describes a quality the sample bears, with a value expression as part (a number where there is one) | 15 |
| A sale is an "offering for sale", with the DFSP as seller | A point-of-sale transaction: DLA Energy's supplying business process, in which the DFSP issues the fuel on DLA Energy's behalf, and the customer's buying business process. Supplier, buyer, and customer roles; the fuel sold has a material product role. | 16, 18 |
| An injection's input and output are the same fuel | The fuel before and the additive go in, new fuel comes out | 11 |
| Samples, the additive, and the tanks' fuel are only material entities, even after reasoning | Roles that defined classes rest on: a sample role (SCO's own class; IOF and SCRO have no sample), a material component role for the additive, and a material product role for the tanks' fuel. The reasoner infers sample, material component, and material product and industrial inventory ([ADR-0008](../../../../docs/adr/0008-samples-and-additives-in-the-aligned-scro-reading.md)). | 03, 11, 14 |
| The refinery is connected to nothing | Each refinery batch is the output of a production process (SCRO's lot role already requires one), with the refinery as agent, at its site. Each shipment is prepared (SCRO's shipment role already requires that) at a site with a ship-from location role, and received at a site with a ship-to location role. Each refinery's site is located in a site for its region, located in one for its country (IOF and SCRO have no country). [queries/trace-refinery-to-dfsp.rq](queries/trace-refinery-to-dfsp.rq) traces each batch from its refinery to every DFSP tank it reached; [queries/refineries-behind-a-tank.rq](queries/refineries-behind-a-tank.rq) works back from a tank to the refineries and countries its fuel came from. | 18, 21, 22 |
| Part of can't say which way fuel moved, so nothing could be inferred about where a portion came from | `sco:drawnFrom` for portions taken out of something (shipments, samples, sale portions), and `sco:containsMaterialFrom`: transitive, with "an output contains material from its inputs" as a property chain and drawn from below it. A reasoner infers, for example, that the fuel sold on SA-001 contains material from the South Korean lot, and that sample S-2026-0057, drawn before that lot arrived, does not. | 07, 08, 09, 14, 16 |
| No gallons: the data could say which lots were behind a portion but not how much | Each portion of fuel bears a volume, a BFO quality, and each tank a volumetric capacity, a BFO disposition (SCO's own classes; IOF and SCRO have neither). Every figure on a record is an IOF value expression of one of them, part of the record, in gallons (`sco:gallon`, matched to QUDT), on a net or gross basis. Barrels are computed from `sco:gallonsPerUnit`. A sample represents the fuel it was drawn from. ([ADR-0009](../../../../docs/adr/0009-volumes-and-units.md)) | 03, 06, 11, 14, 16, 23 |
| Most nodes have no label, and two officers' appointments share one | Every node gets a label, and no two are the same | all |

## Choices that differ from the assessment

- **Batch and cargo numbers are unchanged.** The assessment said a shipment's batch number designates the refinery
  lot. It doesn't: CG-2601, PB-7781, and PB-7790 are barge cargo and pipeline batch numbers, which identify the
  movement. The refinery batch is on the certificate, and rule 07 already makes the shipped fuel part of that lot.
- **Container is not asserted.** Core defines it, and its definition needs a material artifact, which needs a
  designed function prescribed by a design specification. No record gives one, so tanks are not inferred to be
  containers either.
- **Storage provider and supplier roles make organizations business organizations.** SCRO's provider role and
  Core's owned by both require a business organization or a person. So the reasoner concludes that the DFSPs,
  DLA Energy, and the customer unit are business organizations. That fits DWCF activities, which are run like
  businesses.

## Tracing a tank back to its refineries

For T3 at Bravo, [refineries-behind-a-tank.rq](queries/refineries-behind-a-tank.rq) gives, for T3's fuel before the
Korean receipt, R1 in Texas (batches RB-101 and RB-102, through T1 and injection AI-001). For T3's fuel after it, it
gives those and R2 in South Korea (batch RB-201). It follows only drawn from and process inputs and outputs, which
say which way the fuel moved, through any number of steps. It says which refineries contributed, not how much of the
tank came from each; [share-of-a-mixing.rq](queries/share-of-a-mixing.rq) does that. For a tank with no recorded
refinery delivery, such as T2, it returns nothing.
[trace-refinery-to-dfsp.rq](queries/trace-refinery-to-dfsp.rq) goes the other way: everything each refinery lot's
fuel went into, in date order, down to the fuel sold. Neither query needs a reasoner; with one,
`sco:containsMaterialFrom` gives the same answers as single triples.

## Opening it in Protégé

Open [fuel-scro-aligned.ttl](fuel-scro-aligned.ttl) from this directory. It is lifted.ttl as one OWL ontology: a
header that imports SCRO 202603, the SCO terms the data uses (copied from `ontology/src/sco-edit.ttl`), and a
declaration of every class, property, and individual, so Protégé shows each property in bold where it is used.
[catalog-v001.xml](catalog-v001.xml) resolves the import, and SCRO's own imports, to the pinned release in
`research/reference/iof-scro/`, with no network. `make lift-examples` rebuilds the file with lifted.ttl
(`data/protege.py`), and a test fails if it is stale. Edit the metadata (version, abstract, citation) in
[fuel-scro-aligned.header.ttl](fuel-scro-aligned.header.ttl), never in the generated file.

## How much came from where

[share-of-a-mixing.rq](queries/share-of-a-mixing.rq) starts from a portion, goes back to the receipt into fuel
already there that made what it was drawn from, and divides each input's net gallons on that receipt by the closing
gallons. For the 20,000 gallons sold on SA-001 out of T3: 42.86% came from the Korean shipment (8,573 gallons, 204
barrels, lot RB-201) and 57.14% from the fuel already in T3 (11,427 gallons, 272 barrels, lots RB-101 and RB-102).
It assumes the tank was well mixed, and it is one mixing deep: the fuel already in T3 came from both Texas lots by
way of T1, and the query lists both without splitting its share. It needs `ontology/src/sco-edit.ttl` loaded for the
barrel.

The SCRO reading's CQ-003 still answers only RB-101 and RB-102 for T3. It follows only the re-batching
certificate, so it misses the Korean batch that went into T3 directly.

## Still open

- Temperature, API gravity, and the ledger are not mapped; gallons are (ADR-0009), but the conversion from gross to
  net stays on the record.
- Owned by still has no time: the tank fuel is DLA Energy's and the fuel sold the unit's, with no dates.
- Failing a specification is still unsaid. Neither test result is linked to the grade change it was the reason
  for.
- Core has no unit of measure, so units stay in the value's text.
- The study's competency questions (CQ-003 to CQ-006) are not yet written for this reading.

The reading uses one class outside IOF: `sco:Sample`, from [sco-edit.ttl](../../../../ontology/src/sco-edit.ttl). Load
that file alongside IOF to reason over [lifted.ttl](lifted.ttl).

`make lift-examples` reruns the rules and rebuilds [lifted.ttl](lifted.ttl).
