---
citekey: morrowDevelopingBasicFormal2021
title: "Developing a Basic Formal Supply Chain Ontology to Improve Communication and Interoperability"
year: 2021
status: to-read
read_by: []
relevance: supporting
approach: [scor, non-bfo, supply-chain]
component: academic
tags: [scor, owl, protege, design-science, dissertation, afit, supply-chain, non-bfo-comparator]
informs: []
---

> Claude-drafted from the text (the uploaded ".pdf" is actually a plain-text file, not a real PDF, so there are no figures at all; the 34,500-word text was read selectively, not in full). Read: abstract, Chapter I, the start of Chapter II, the model-comparison criteria (pp. 35-48), Chapter IV (pp. 65-88) and the opening of Chapter V (pp. 89-91). Not read: most of the literature review (pp. 16-34), Sections 3.3-3.7 in detail, Recommendations for Future Research (pp. 92-97), Appendix A (the OWL model). Verify against the DTIC PDF before relying on it. Page numbers are the dissertation's printed pages.

## Summary
AFIT dissertation (Morrow, 2021; AFIT-ENS-DS-21-J-060) arguing that supply chain management lacks a common language and that an ontology can supply one. Using design science, it compares four process frameworks (SCMI, APQC, SCOR, UN/CEFACT), picks SCOR, and builds an OWL ontology of SCOR 12.0 in Protégé down to level-three processes, linking processes to metrics, practices, skills, inputs, and outputs. It is checked only with the Protégé Reasoner.

## Key claims
- Research questions: what elements a basic formal supply chain ontology needs (RQ1), which reference model is the best foundation (RQ2), what uses follow (RQ3) (p. 12).
- The lowercase phrase "basic formal ontology" is used generically throughout. I searched the text for BFO, "upper ontology", "top-level", "DOLCE" and found no top-level ontology named or imported. The only link is citation of Arp, Smith, and Spear's BFO book as a source of best practice (p. 35) and of four principles used as selection criteria: realism, perspectivism, fallibilism, adequatism (pp. 46-48).
- Model comparison (Table 1, p. 48) favors SCOR: version control, global use, mapping of supply chains to processes, and being the only candidate already used to build an ontology (p. 48).
- Earlier SCOR ontologies used older versions; SCORVoc (SCOR 11.0) covered only the order/invoice process and ran to over 150 pages of OWL (p. 9).
- Build: SCOR's four sections (performance, processes, practices, people) become top classes; level-one processes are plan, source, make, deliver, return, enable (pp. 73-74). Level-two classes and KPIs are set disjoint (pp. 80-81).
- Integration is through five object-property predicates (hasMetric, hasSkill, hasInput, hasOutput, hasPractice) defined for each of 211 level-three processes, giving 1,055 domain/range/predicate sets (p. 83). The text describes the level-three processes themselves being used as object properties, with the received input recorded in an annotation (p. 83).
- Evaluation: the Reasoner reported no issues (p. 86). A "natural" evaluation in a real supply chain was not carried out (p. 88).
- Self-identified gaps: SCOR is operational more than strategic, and weak on acquisition (pp. 89-91).

## Method / data
Design science research. Construction by manual assertion of the SCOR 12.0 work breakdown structure in Protégé 5.0 (pp. 70-71). The only evaluation is the artificial one (consistency check by the Reasoner). A reasoner pass shows logical consistency, not that the model answers cross-firm questions. No competency questions are reported in the parts I read.

## Relevance to our project
Working framing (hypothesis, not a conclusion): this is the clearest example in our set of a supply chain ontology with no top-level grounding, so it can serve as the non-BFO comparator. It is also a caution for citation: do not cite it as a "BFO-based" source because of its title; "basic formal ontology" here is not BFO.

What the text suggests it does well: it is process-centric, which matches SCOR's Make, Deliver, and Return scope, and it ties metrics and practices to processes. What it may cost, to be checked against Appendix A: in the sections I read, the four top classes do not include an organization or agent class, so the cross-firm structure that Mentzer's definition needs (three or more entities) is not visibly modeled. If that holds in the OWL, a cross-firm competency question would fail for this model for a structural reason, not because it lacks BFO. That is a fairer test of BFO versus non-BFO than a pure consistency check, and it could come out in the non-BFO model's favor on coverage of processes and metrics.

Scope: SCOR does not cover maintenance (per our reading list scope note), so this model leaves out one of our four areas.
