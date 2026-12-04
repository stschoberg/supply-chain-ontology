# ADR-0002: Representing time and change

- **Status:** Proposed
- **Date:** 2026-10-04 (draft decision added 2026-12-03)
- **Deciders:**

## Context

Supply chain scenarios are inherently temporal: a supplier holds a role *during* a contract, inventory levels
change, a port is closed *from* one date *to* another, and a shipment is delayed. BFO 2020 relations like
`bearer of` and `has participant` are temporally unqualified in the OWL release, so we need a pattern for facts that
hold only at certain times.

The fuel records show the problem concretely (finding 2 of the SCRO reading): one node per tank stands for its fuel
from February to March, and a regraded tank's fuel is classified by both its grades at once.

## Options

1. **Ignore time in the TBox.** Each scenario is a snapshot, and temporal facts become data properties queried in
   SPARQL. Simple, but weak on reasoning.
2. **Processes and temporal regions.** Temporal facts are tied to processes (`occupies temporal region`) and the
   processes carry the timing. Most BFO-idiomatic, and works well for supply and transport processes.
3. **Reified temporal qualification,** e.g. CCO-style or role-holding intervals. Expressive, but verbose and
   harder to reason over.

## Decision

_Draft, proposed for acceptance; not yet decided._ Tried in the aligned SCRO reading
(`data/mappings/fuel_records/iof-scro-aligned/`). It refines option 2:

- **Processes carry the dates.** Processes occur on dated temporal regions, as in both SCRO readings.
- **New material, new entity.** When a process changes what a portion of stuff is made of, its output is a new
  material entity: an additive injection takes the fuel before and the additive as inputs and makes new fuel as
  output (rules 03 and 11). The tank then holds its starting fuel and one new fuel per injection. A record dated
  after the injection is about the new fuel.
- **Same material, new state.** When the stuff stays the same and only something about it changes, it stays one
  entity, and the change has a pre and a post material state (IOF Core). What holds for a period attaches to the
  state, not the entity. A regrade or downgrade redesignates the same fuel, so the grade codes classify its states
  (rules 12 and 13).
- **Gaining or losing parts does not make new stuff.** Receipts, shipments out, samples, and sales leave the
  tank's fuel the same entity, as BFO allows.

Using two entities for the same matter is ruled out. A regrade's fuel before and after is exactly the same matter,
and BFO does not allow two material entities to coincide.

## Consequences

- No entity is classified by two grades.
- Queries for "the fuel in tank T on day d" must choose the latest portion made by then. Each aligned rule that
  dates a record does this inside the rule, because the rules don't read each other's output.
- A regrade's two material states differ only in designation, not in any quality of the fuel. That stretches IOF
  Core's material state, which is meant for physical states. If that is not acceptable, a regrade needs another
  carrier for its dates, such as dated designation records.
- Material states carry no dates of their own; the change between them does.
- To accept this, change the status, and decide whether the baseline SCRO reading keeps its one node per tank as
  the record of what SCRO alone gives.
