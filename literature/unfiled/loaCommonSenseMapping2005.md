---
citekey: loaCommonSenseMapping2005
title: "CommonSenseMapping (mapping DOLCE and DnS to commonsense notions; DLP plugin, version 397)"
year: 2005
status: to-read
read_by: []
relevance: supporting
approach: [dolce, non-bfo]
component: ontology
tags: [dolce, commonsense, commerce-role, contract, place, owl, loa]
informs: []
---

> Claude-drafted from the file itself, parsed with an XML parser (not loaded in Protégé, not run through a reasoner). Year is the 2005 ISTC-CNR copyright date in README.txt. Verify in Protégé before relying on counts or definitions.

## Summary
"Some classes used to map DOLCE and DnS to commonsense notions, e.g. from OntoWordNet" (Gangemi). Imports ModalDescriptions and FunctionalParticipation; imported by the DLP aggregator. 26 classes, 7 object properties, and 2 datatype properties carry this module's namespace, with 13 restrictions. Classes include commerce-role, contract, legal-possession-entity, norm, principle, rationale, physical-place, geographical-place, non-physical-place, country, political-geographic-object, measurement-unit, functional-matter, and several role types (locative, collection, causal, phase, qualitative, substance, feature).

## Key claims
- Commerce-role is a role played by a substance or object within a commercial transaction description.
- Contract is a binding agreement that is possibly enforceable by law.
- Legal-possession-entity is a role played by assets in a legal possession description.
- Physical-place and geographical-place classes, plus time and duration properties (duration, happens-at, unit), cover the commonsense end of where and when.

## Method / data
OWL (DL). A mapping layer for commonsense categories, not a domain ontology; definitions are short.

## Relevance to our project
Working framing (hypothesis, not a conclusion): the only module in the folder with commerce vocabulary. Commerce-role, contract, and legal-possession-entity are the DOLCE-side counterparts to the IOF Supplier Role, Customer Role, Agreement, Purchase Order, and the owns / owned-by properties, and the place classes line up with Geospatial Site and Supply Chain Node. It would be the first stop for a DOLCE column in a supplier-customer comparison. It is generic, so it does not address warehousing, manufacturing, or transport on its own.
