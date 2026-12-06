# ADR-0007: Asserting lots in the aligned SCRO reading

- **Status:** Proposed
- **Date:** 2026-12-03
- **Deciders:**

## Context

[ADR-0006](0006-readings-of-the-study-records.md) says a reading asserts no defined class: what the ontology
defines, the reasoner decides, and what it fails to infer is a finding. The SCRO reading follows that, and finding 1
is the result. SCRO defines a *lot* as something designated by a *lot identifier*, and a *lot identifier* as an
identifier that designates a *lot*. Neither definition can fire first, so no batch is ever inferred to be a lot.

The aligned reading (`data/mappings/fuel_records/iof-scro-aligned/`) applies BFO and SCRO design-pattern fixes to
the SCRO reading, to show what the records look like once SCRO's gaps are worked around. A lot that never becomes a
lot leaves lot traceability, which is what SCRO's lot is for, out of the aligned graph.

## Options

1. **Keep the rule.** Lots stay unrecognized in the aligned reading too.
2. **Assert `iof:Lot` and `iof:LotIdentifier` only.** This breaks the circle at its smallest point. Every other
   defined class is still left to the reasoner.
3. **Assert defined classes wherever a fix calls for one,** e.g. container, shipment, material product.

## Decision

Option 2, in the aligned reading only. Rule 05 asserts each batch to be a lot and its number to be a lot
identifier. The SCRO reading is unchanged and still records finding 1.

Elsewhere, the aligned reading gives the reasoner what a definition needs instead of asserting the class:
- a containment function for a tank, so it is a material containment function;
- a material product role for sold fuel;
- supplier, buyer, and customer roles;
- a measured value for a test result.

## Consequences

- The aligned reading departs from ADR-0006 in this one respect, on purpose, and its README says so.
- Lot-based questions (what lot a shipment or a tank's fuel came from) can be answered in the aligned graph.
- Container is still not inferred for tanks. Core's material artifact also needs a designed function, prescribed
  by a design specification, and the records name none.
- The SCRO reading already asserts some classes Core defines: organization, descriptive information content entity,
  gain of role, loss of role, and temporal instant value expression. Its test checks only a narrower list. That is a
  question for ADR-0006 and is not decided here.
