# The fuel records in SCRO, aligned

The [SCRO reading](../iof-scro/README.md) with BFO and SCRO design-pattern fixes applied. It reads the same
[fuel records](../README.md) with the same IOF Core and SCRO terms. Where the SCRO reading takes what SCRO gives
and records what is missing, this one fixes what can be fixed with those terms. [lifted.ttl](lifted.ttl) is the
result. The SCRO reading, its findings, and its tests are unchanged; compare the two.

## What changes

| Problem in the SCRO reading | Fix here | Rules |
|---|---|---|
| One fuel node per tank for all time, classified by both grades after a change | New fuel where the fuel physically changed: an injection makes new fuel. Material states where only the designation changed: a regrade or downgrade has a pre and post state, and the grades classify those. A record dated after an injection is about the new fuel. ([ADR-0002](../../../../docs/adr/0002-time-and-change.md), proposed) | 03, 08–14, 16, 17 |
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

## Still open

- Quantities: gallons, gauge readings, receipt variance, and the ledger are not mapped.
- Owned by still has no time: the tank fuel is DLA Energy's and the fuel sold the unit's, with no dates.
- Failing a specification is still unsaid. Neither test result is linked to the grade change it was the reason
  for.
- The ship-from and ship-to roles of the DFSP sites (SCRO) are not mapped.
- Core has no unit of measure, so units stay in the value's text.
- The study's competency questions (CQ-003 to CQ-006) are not yet written for this reading.

`make lift-examples` reruns the rules and rebuilds [lifted.ttl](lifted.ttl).
