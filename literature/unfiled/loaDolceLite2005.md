---
citekey: loaDolceLite2005
title: "DOLCE-Lite (DOLCE and DnS core, OWL, version 397)"
year: 2005
status: to-read
read_by: []
relevance: core
approach: [dolce, non-bfo]
component: ontology
tags: [dolce, dolce-lite, foundational-ontology, endurant, perdurant, owl, loa, istc-cnr]
informs: []
---

> Claude-drafted from the file itself, parsed with an XML parser (not loaded in Protégé, not run through a reasoner). Year is the 2005 ISTC-CNR copyright date in README.txt; the OWL file carries no date, only versionInfo "397" and "classified". Verify in Protégé before relying on counts. The reading list says the current OWL rendering of DOLCE is DOLCEbasicOWL (Porello et al., FOIS 2024); this file is the older library version.

## Summary
The backbone of the DOLCE-Lite-Plus library: DOLCE's upper-level categories as OWL, engineered by Aldo Gangemi at ISTC-CNR (Laboratory for Applied Ontology). 37 classes and 67 object properties are defined in this file. It imports nothing; every other module in the folder builds on it. Top-level split in the file: endurant (with physical-endurant, physical-object, amount-of-matter, arbitrary-sum, non-physical-endurant, non-physical-object), perdurant (event with achievement and accomplishment; stative with state and process), quality (with physical, temporal, and abstract qualities), and abstract/region/quale/quality-space classes.

## Key claims
- Endurants are described in the file as independent essential wholes that can genuinely change in time; perdurants (occurrences) cover events, processes, phenomena, activities, and states, and can have temporal parts.
- Physical objects are endurants with unity but no single unity criterion. Amounts of matter are endurants with no unity and are mereologically invariant.
- Qualities are particulars, not properties; "quality" is explicitly distinguished from the everyday sense of "property".
- Non-physical-object is "formerly known as description": a unitary non-physical endurant that depends on an agent and a communication act. This is the hook for the Descriptions and Situations extension (see loaExtendedDnS2005).
- Participation, constituency, location, parthood, and dependence are among the 67 object properties (e.g. participant, constant-participant, exact-location, atomic-part, inherent-in).

## Method / data
OWL (DL) with 42 restriction axioms and no datatype properties or individuals. The README gives the whole library's profile as SHION(D) within OWL-DL, with 205 classes, 311 object properties, and 39 individuals; I counted per file and did not reconcile with those totals.

## Relevance to our project
Working framing (hypothesis, not a conclusion): DOLCE is the main non-BFO foundational alternative named in the reading list, and the 2019 SCRO paper says a DOLCE-based version of SCRO was planned. This file lets the BFO-versus-non-BFO question be asked at the category level: DOLCE's endurant/perdurant and quality split looks comparable to BFO's continuant/occurrent and quality, but "comparable" is my reading and should be checked against the D18 comparison in the WonderWeb deliverable before use.

Likely points of difference for supply chain modeling: physical-object versus amount-of-matter (units, lots, bulk cargo) and qualities as particulars. This file is an older OWL rendering, so any claim about "DOLCE" in the paper should either use the 2024 OWL version or say it is using DOLCE-Lite 397.
