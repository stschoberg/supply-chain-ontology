---
citekey: loaSpatialRelations2005
title: "SpatialRelations (spatial relations extending DOLCE locations; DLP plugin, version 397)"
year: 2005
status: to-read
read_by: []
relevance: background
approach: [dolce, non-bfo]
component: ontology
tags: [dolce, spatial, location, place, owl, loa]
informs: []
---

> Claude-drafted from the file itself, parsed with an XML parser (not loaded in Protégé, not run through a reasoner). Year is the 2005 ISTC-CNR copyright date in README.txt. Verify in Protégé before relying on counts or definitions.

## Summary
"An Ontology of spatial relations, extending the location relations from DOLCE" (Gangemi). Properties only: no classes. Imports DOLCE-Lite; imported by ExtendedDnS. 20 object properties carry this module's namespace (23 named in the file including three DOLCE-Lite ones): spatial-location, approximate-location, exact-location, place, material-place, participant-place, descriptive-place, origin, descriptive-origin, d-spatial-location, p-spatial-location, each with an inverse.

## Key claims
- By property names, it has separate relations for location, place, material place, participant place, and descriptive place, plus origin and approximate versus exact location. I did not read domains, ranges, or comments.

## Method / data
Property declarations only (the file's own contents; no axioms to evaluate).

## Relevance to our project
Working framing (hypothesis, not a conclusion): ship-from and ship-to locations, supply chain nodes, and the start and end of a transport process are location facts. The IOF file handles them with Geospatial Site, Site, occurs-at, starts-at, ends-at, and is-site-of. This module is the DOLCE-side set for the same job, with explicit approximate-versus-exact location. Low priority for the paper unless the comparison goes down to location modeling.
