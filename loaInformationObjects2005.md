---
citekey: loaInformationObjects2005
title: "InformationObjects (information objects and communication theory; DLP plugin, version 397)"
year: 2005
status: to-read
read_by: []
relevance: supporting
approach: [dolce, non-bfo]
component: ontology
tags: [dolce, information-objects, communication, semiotics, owl, loa]
informs: []
---

> Claude-drafted from the file itself, parsed with an XML parser (not loaded in Protégé, not run through a reasoner). Year is the 2005 ISTC-CNR copyright date in README.txt. Verify in Protégé before relying on counts or definitions.

## Summary
"A minimal ontology of information objects and communication theory, plugin to DnS" (Gangemi). Imports ExtendedDnS; imported by SocialUnits. 19 classes, 10 object properties, and 1 datatype property carry this module's namespace, with 32 restrictions. Classes include information-realization, linguistic-object, text, word, formal-expression, diagrammatic-object, iconic-object, narrative, classification-system, formal-system, grammar, and the realization forms voicing, writing, and gesturing. It also names classes from a separate semiotic-communication namespace (communication-role, communication-situation, interpretation-situation, language, semiotic-code).

## Key claims
- Information objects are separated from their realizations and from the encoding system that orders them (ExtendedDnS defines information-object and information-encoding-system; this module specializes them).
- Properties include identifies / identified-by, refers-to / referred-by, broader-than / narrower-than, and prototype / prototype-for.
- Classes for communication situations and communication roles (semiotic namespace) are named in the file, which suggests communication is treated as a situation with roles, not as a bare event.

## Method / data
OWL (DL). The module is small and general (language and sign systems); it contains nothing specific to commerce or documents.

## Relevance to our project
Working framing (hypothesis, not a conclusion): information flow is one of Mentzer's central flows and a core concern of Morrow and of the 2019 SCRO paper, which models it as an act of communication with an information entity participating. In the IOF file, bill of lading, advance shipment notice, packing list, purchase order, and location identification scheme are information content entities. This module is the DOLCE-side way to ask what such a document is (an information object, realized in a concrete form, ordered by an encoding system). Useful as a contrast on the document side of the comparison. Not supply-chain-specific.
