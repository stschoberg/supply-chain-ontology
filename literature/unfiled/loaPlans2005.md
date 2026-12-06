---
citekey: loaPlans2005
title: "Plans (the Plan Ontology; DLP plugin, version 397)"
year: 2005
status: to-read
read_by: []
relevance: supporting
approach: [dolce, non-bfo]
component: ontology
tags: [dolce, plans, tasks, goals, scheduling, execution, owl, loa]
informs: []
---

> Claude-drafted from the file itself, parsed with an XML parser (not loaded in Protégé, not run through a reasoner). Year is the 2005 ISTC-CNR copyright date in README.txt. Verify in Protégé before relying on counts or definitions.

## Summary
"The Plan Ontology" (Gangemi), a plugin that imports FunctionalParticipation. 22 classes, 26 object properties, and 1 datatype property are defined in this file, with 60 restrictions. Classes include plan variants (abstract-plan, circumstantial-plan, saturated-plan, subplan), task types (elementary, complex, sequential, bag, control, action, maximal task), goal classes (goal-situation, goal-qua-main), and execution and assessment classes (plan-execution, planning-activity, decision-activity, decision-state, plan-assessment, information-gathering, schedule). Properties cover preconditions, postconditions, exit conditions, sub-goals, and iteration.

## Key claims
- Plan-execution is a situation that proactively satisfies a plan; sub-plan executions are proper parts of the whole.
- Schedule is a task that cannot be executed twice because its temporal parameter is restricted to one value.
- Precondition, postcondition, exit-condition, and task-level pre/postcondition properties are declared.

## Method / data
OWL (DL). Imports FunctionalParticipation and, through it, ExtendedDnS.

## Relevance to our project
Working framing (hypothesis, not a conclusion): the IOF file makes plan specifications central (supply chain plan specification, shipment plan, warehousing plan, packaging plan) and requires them to prescribe the supply chain system and its processes. This module is the DOLCE-side treatment of the same material, with an explicit plan/execution/assessment cycle and pre/postconditions. It is the natural place to test whether a non-BFO model handles planning-versus-execution (SCOR's Plan versus Make/Deliver) better or worse than the information-content-entity route. No supply chain content here; use is by analogy.
