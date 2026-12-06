---
citekey: loaTemporalRelations2005
title: "TemporalRelations (temporal relations adapted from Allen's interval calculus; DLP plugin, version 397)"
year: 2005
status: to-read
read_by: []
relevance: background
approach: [dolce, non-bfo]
component: ontology
tags: [dolce, temporal, allen-intervals, owl, loa]
informs: []
---

> Claude-drafted from the file itself, parsed with an XML parser (not loaded in Protégé, not run through a reasoner). Year is the 2005 ISTC-CNR copyright date in README.txt. Verify in Protégé before relying on counts or definitions.

## Summary
"An Ontology of temporal relations, adapted from Allen's interval calculus" (Gangemi). Properties only: no classes. Imports DOLCE-Lite; imported by ExtendedDnS. 17 object properties carry this module's namespace (20 named in the file): meets / met-by, starts / started-by, concludes / concluded-by, temporally-overlaps, temporally-coincides, temporally-connected, temporal-location, e-temporal-location, present-at, time-of-presence-of, and temporal-relation parents.

## Key claims
- By property names, it has the Allen-style interval relations plus separate presence and temporal-location relations (present-at, e-temporal-location). I did not read domains, ranges, or comments.

## Method / data
Property declarations only.

## Relevance to our project
Working framing (hypothesis, not a conclusion): sequence and timing in a supply chain (receiving before storage, departure before arrival, lead times) are interval relations. The IOF file has occurs-on and the Core and BFO temporal vocabulary, and the 2019 paper's role axioms are indexed by time. This module is the DOLCE-side set. Low priority; mention only if temporal modeling becomes a comparison dimension.
