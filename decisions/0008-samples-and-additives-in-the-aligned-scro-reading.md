# ADR-0008: Samples, additives, and tank fuel in the aligned SCRO reading

- **Status:** Proposed
- **Date:** 2026-12-04
- **Deciders:**

## Context

In the aligned SCRO reading (`studies/fuel/readings/iof-scro-aligned/`), several material entities ended up only
as BFO's material entity, even after reasoning:

- **Samples.** IOF Core and SCRO have no sample, specimen, or anything like it.
- **The additive** injected on AI-001. Rule 11 makes it a separate material entity, with no further type.
- **The fuel in each tank.** It has SCRO's industrial inventory role, but SCRO only infers an industrial inventory
  for something that is also a material artifact, component, product, or raw material.

Following [ADR-0006](0006-readings-of-the-study-records.md) and [ADR-0007](0007-asserting-lots-in-the-aligned-scro-reading.md),
the reading asserts roles, not defined classes, and the reasoner should place each individual under a class.

## Decision

- **Samples:** add `sco:SampleRole` (a BFO role) and the defined class `sco:Sample` (a material entity that bears a
  sample role) to `ontologies/sco/src/sco-edit.ttl`. This follows the pattern of `sco:Supplier` there and of IOF Core's
  role-defined classes such as material component. Rule 14 gives each sample a sample role, and the reasoner infers
  it to be a sample. The class uses only BFO, so it does not settle [ADR-0001](0001-mid-level-ontology.md). It plays
  the part of OBI's specimen role (OBI_0000112); importing OBI for one class was not worth it.
- **Additive:** rule 11 gives it IOF Core's material component role. Core's definition, "held by a material entity
  when it is a proper part of another material entity", fits FSII once it is in the JP-8. The reasoner infers a
  material component.
- **Tank fuel:** rule 03 also gives each tank's fuel IOF Core's material product role. It is DLA Energy's product,
  held to be supplied. With both roles, the reasoner infers a material product and an industrial inventory.

## Consequences

- Under OWL 2 RL, every material entity in the aligned reading is in a defined class: sample, material component,
  industrial inventory, shipment, material product, or lot. The aligned reading's tests check this.
- `sco:Sample` is the first SCO class used by a reading. A graph of the aligned reading needs the SCO editors' file
  as well as IOF: its lifted.ttl imports SCO, and the tests reason with both.
- Tanks are still only BFO objects, for the reason in ADR-0007.
