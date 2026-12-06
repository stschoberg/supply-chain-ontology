---
citekey: prudhommeSemanticApproachMapping2025
title: "A semantic approach to mapping the Provenance Ontology to Basic Formal Ontology"
year: 2025
status: to-read
read_by: []
relevance: supporting
approach: [bfo, alignment]
component: academic
tags: [bfo, cco, ro, prov-o, ontology-alignment, mapping, interoperability, methodology]
informs: []
---

> Claude-drafted from the full text (text extraction; Figures 1-12 did not extract and were not seen). Verify against the PDF before relying on it. Page numbers are the journal's (Scientific Data 12:282, pp. 1-15). Read closely: Introduction, Methods, Results through p. 8, and pp. 11-15. Skimmed or not read: the Expanded-terms mappings (Person, Organization, etc., pp. 8-10) and the data-property mappings (p. 13).

## Summary
Prudhomme, De Colle, Liebers, Sculley, Xie, Cohen, and Beverley (NCOR, University at Buffalo) align the W3C Provenance Ontology (PROV-O) and its extensions to BFO, the Common Core Ontologies (CCO), and the OBO Relations Ontology (RO). The paper first states criteria for a good alignment (mapping relation types, coherence and consistency, conservativity, totality, then interpretability and synonymy as targets). It then maps all 153 PROV-O classes and object properties, tests the result with HermiT reasoning, SPARQL, and the ROBOT toolchain, and publishes the alignments as versioned OWL files.

## Key claims
- The "ontology silo problem": data organized by independent ontologies is not interoperable with each other, so mappings are needed (p. 1).
- Criteria: equivalence and subsumption mappings carry inferential force, SKOS mappings do not (pp. 2-3). An alignment must be coherent, consistent, conservative (no change to subsumptions within either ontology), and total (p. 3). The stronger targets are interpretability and synonymy, summarized as "interpretability enhances interoperability" (pp. 3-4).
- Result: total alignment of all 153 classes and object properties. 35 terms are explicitly mapped to BFO (6 equivalence, 24 subsumption, 8 SWRL rules), 37 to CCO, 25 to RO; the rest are entailed (p. 6). The alignments are coherent and conservative at the level of subsumption. They do entail new disjointness between PROV-O terms (p. 5).
- Testing used 312 canonical PROV-O example instances: two are inconsistent with PROV-O itself and two with the alignment, which the authors present as error detection ("a feature, not a bug") (pp. 4-5, 14-15).
- Versions used: PROV-O 2013-04-13, BFO 2020 (2024-01-29), CCO 2024-11-06, RO 2024-04-24 (p. 6).
- Cases where BFO's commitments force a choice against the source ontology: PROV allows an agent to be an activity, but mapping Agent to continuant and Activity to process makes them disjoint, which the authors accept because continuant/occurrent disjointness is core to BFO (pp. 7-8). PROV "Influence" is defined as a capacity but remapped to process or process boundary (p. 11). PROV Role maps to a subclass of BFO role, not equivalence, and PROV Plan to information content entity, not CCO Plan (p. 12).
- Guidance: do not add terms to either ontology just to create equivalences; reuse existing terms (p. 15).

## Method / data
Manual, semi-automated mapping (conceptual analysis of necessary and sufficient conditions, plus SPARQL to narrow candidate properties by domain and range). Quality control by HermiT consistency checks, SPARQL totality queries, and ROBOT diff for conservativity, in a GitHub Actions pipeline. Alignments are in OWL 2 DL, Turtle, with SSSOM-style annotations (pp. 4-6). No user study or application evaluation.

## Relevance to our project
Working framing (hypothesis, not a conclusion): two uses. First, methodology: our goal of linked ontologies bridging different viewpoints needs criteria for what counts as a good link, and this paper supplies testable ones (coherence, consistency, conservativity, totality). The same tests could be applied to a link between a BFO-grounded supply chain model and a non-BFO one such as a SCOR-derived OWL model or a DOLCE-based one.

Second, evidence for the "cost" side of BFO. The PROV agent/activity case is a documented instance of a source ontology's modeling requirement being overridden by BFO's continuant/occurrent split, with the authors saying why. The reading-list note on Carter et al. (agent-relative, perspectival supply chains) points to the same kind of tension. This paper does not touch supply chains, so any transfer to our domain is by analogy.

Caution: PROV-O is a generic ontology and the alignment is one-directional (PROV into BFO); the authors say a BFO-to-PROV total alignment is not possible (p. 4).
