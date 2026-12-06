---
citekey: loaFunctionalParticipation2005
title: "FunctionalParticipation (functional participation relations; DLP plugin, version 397)"
year: 2005
status: to-read
read_by: []
relevance: supporting
approach: [dolce, non-bfo]
component: ontology
tags: [dolce, participation, thematic-roles, relations, owl, loa]
informs: []
---

> Claude-drafted from the file itself, parsed with an XML parser (not loaded in Protégé, not run through a reasoner). Year is the 2005 ISTC-CNR copyright date in README.txt. Verify in Protégé before relying on counts or definitions.

## Summary
"An Ontology of functional participation relations, based on traditional literature on thematic roles" (Gangemi). Properties only: no classes, no restrictions, no individuals. It imports ExtendedDnS and is imported by Plans and CommonSenseMapping. 30 object properties carry this module's namespace (33 named in the file including three from DOLCE-Lite), most with inverses.

## Key claims
- The relation set is thematic-role style: functional-participant, performed-by / performs, patient, instrument, theme, target, substrate, resource, product, result, and generic-target, each with an "-of" inverse.
- Process-ordering and state relations: causally-precedes / causally-follows, has-state / state-of, use-of / used-in.
- Prescription: prescribes / prescribed-by are also declared here; I did not read their domains and ranges.

## Method / data
Property declarations only. The module is a vocabulary for linking perdurants to their participants by function; any real axioms live in the modules that use it (Plans, CommonSenseMapping).

## Relevance to our project
Working framing (hypothesis, not a conclusion): supply chain flows are participation facts (a lot is the product of a make process, a shipment is the theme of a transport process, a machine is the instrument). In the IOF file these are carried by BFO has participant plus roles and by Core input/output relations. This module is the DOLCE-side vocabulary for the same facts, so it is where a BFO-versus-non-BFO comparison of "what flows through a process" would be made. Whether finer-grained thematic relations help or add overhead on a competency question is not tested.
