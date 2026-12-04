---
citekey: ameriModelingSupplyChain2019
title: "Modeling a Supply Chain Reference Ontology Based on a Top-Level Ontology"
year: 2019
status: to-read
read_by: []
relevance: core
approach: [bfo, supply-chain]
component: academic
tags: [scro, iof, bfo, cco, reference-ontology, supply-chain, top-level-ontology]
informs: []
---

> Claude-drafted from the full text (text extraction; Figures 1-13 and the Figure 10 template did not extract and were not seen, so the class diagrams and the SPARQL query are not checked). Verify against the PDF before relying on it. Page numbers are the preprint's (pp. 1-13, ASME IDETC/CIE 2019 copyright line). The reference list was not read in detail.

## Summary
Ameri (Texas State) and Kulvatunyou (NIST) present a draft Supply Chain Reference Ontology (SCRO) developed inside the Industrial Ontologies Foundry (IOF). It imports BFO as the single top-level ontology, plus Common Core Ontologies (CCO) and the IOF proof-of-concept top-down ontology as mid-level layers. Development is bottom-up from four use cases (supplier discovery, supply-chain configuration, bidding automation, traceability), with about 80 candidate terms, informal definitions first, then Aristotelian formal definitions and draft FOL axioms. The authors validate it by extending SCRO into an application ontology for agent-based supplier discovery and evaluation, with a capability-inference proof-of-concept tool. They conclude BFO's coverage was adequate for commonly used supply chain entities, but flag abstract entities as a problem.

## Key claims
- Existing supply chain ontologies fail to deliver interoperability. The authors lean on Grubic and Fan's finding of weak methods, static views, missing traceability and service coverage, and taxonomies dominating over formal definitions (pp. 1-2).
- Rationale for trying BFO first: large user base (including military and intelligence), only 35 classes, good documentation, and a realist stance (ontology as a reality model, not a data model) (p. 3).
- The authors explicitly do not claim BFO is the best choice. They say no single top-level ontology fully meets IOF working-group needs without workarounds, that IOF has not committed to one, and that multiple TLOs, merged TLOs, or none are all under consideration. They plan a parallel exercise with DOLCE (p. 3).
- Requirements: SCRO should be small and modular; every class must be a subclass of a mid- or top-level class; existing relations should be reused (p. 5).
- Core axioms (draft): organization is a subclass of object aggregate; person of object; an agent is a person or organization; a supplier is an agent bearing a supplier role, realized in an act of selling (pp. 6-7). A manufacturing supply chain is "a group of suppliers connected by supply chain links" (p. 6).
- Roles are used both as the BFO template for context-dependent categories and as a workaround to keep a single inheritance hierarchy (p. 6).
- Network view: nodes are organizations, edges are flows. A material flow is modeled as participation in an Act of Shipment (a CCO Act of Location Change) with sender and receiver; an information flow as an Act of Communication with the information entity participating (p. 9).
- Capability inference (surface finish, material, process, production) rests on is-a hierarchies and fallback to superclass or vendor-generic machine values. The authors call the results approximations of latent capability (pp. 10-12).
- Closing evaluation: BFO's breadth was adequate, and its axioms gave logical consistency for the investigated use cases. More testing is needed for use cases centered on interoperability and application integration. BFO's realism makes abstract notions (e.g. supply chain models for simulation) awkward and needs workarounds (p. 12).

## Method / data
Design and draft-axiomatization paper, not an empirical study. Method: use-case template (problem statement, role of ontology, key terms, at least five competency questions), term list and definition-curation procedure (Fig. 2, p. 4), then BFO/IOF-class placement and OWL axioms. Validation is one use case (supplier discovery) with a proof-of-concept tool (Fig. 13). I did not see a table of competency-question results in the text, so "validated" here means demonstrated on one use case, not tested systematically. Text on p. 11 refers to the "capability module of SCOR"; that is probably a typo for SCRO.

## Relevance to our project
Working framing (hypothesis, not a conclusion): this is the primary source for what a BFO-grounded supply chain structure looked like at the start, and it is unusually candid that BFO was a trial, not a settled choice. That makes it a citable basis for treating "what does BFO buy or cost here" as an open comparison, not a foregone conclusion.

Three things worth carrying into the paper. (1) It maps cleanly onto the three categorizations in the reading list: Mentzer's aggregate becomes an object aggregate of suppliers, the Carter et al. network becomes supply chain links and flows, and processes and flows become occurrents (acts of shipment and communication). (2) Its stated BFO costs (abstract entities, role workarounds) are concrete candidates for the "cost" side of the ledger. (3) The 2019 definition of supply chain as a group of organizations (Table 2, p. 5) differs from the structure in the current SupplyChain.rdf, where "supply chain" is a synonym of an engineered system (see iofSupplyChainOntology2026), so the paper should say which version it is analyzing.

Scope check: the use cases are supplier discovery, configuration, bidding, and traceability. Maintenance, warehousing/storage, and transportation are not use cases here, so this paper does not speak to our four-area structure directly.
