---
citekey: loaExtendedDnS2005
title: "ExtendedDnS (Descriptions and Situations with extended vocabulary, OWL, version 397)"
year: 2005
status: to-read
read_by: []
relevance: core
approach: [dolce, non-bfo]
component: ontology
tags: [dolce, dns, descriptions-and-situations, roles, social-objects, plans, owl, loa]
informs: []
---

> Claude-drafted from the file itself, parsed with an XML parser (not loaded in Protégé, not run through a reasoner). Year is the 2005 ISTC-CNR copyright date in README.txt. Verify in Protégé before relying on counts or definitions.

## Summary
The largest module in the folder (about 190 KB): DOLCE's Descriptions and Situations (DnS) ontology with extended vocabulary for social reification, by Gangemi. It imports DOLCE-Lite, SpatialRelations, and TemporalRelations. 58 classes and 118 object properties are defined in this file. Main groups: descriptions and what they define (description, concept, role, task, plan, method, goal, regulation, practice, theory, project, status), situations that satisfy them, agents and social objects (agent, rational-agent, agentive and non-agentive figures and social objects, collection, collective, social-relationship, social-role), and information objects with their encoding systems.

## Key claims
- A description is a social object representing a conceptualization, generically dependent on an agent and communicable; descriptions define or use concepts and can be satisfied by situations. A situation exists in the domain because a description carves it out.
- Role is a concept (the file calls it the descriptive counterpart of an endurant) that classifies endurants, as used in some description; social-role is a role created and maintained by a society.
- Plan is a method; it must use at least one role played by an agent and at least one task, and has a goal as proper part. Task is a course that sequences activities. Activity is an action dependent on a plan shared by participants.
- Collective is a collection whose only members are agents.
- Information-object is a social object, ordered by an encoding system and dependent on a concrete realization.

## Method / data
OWL (DL), 91 restrictions, no datatype properties or individuals in this file.

## Relevance to our project
Working framing (hypothesis, not a conclusion): this is where DOLCE differs most from BFO in a way that matters for supply chains. Roles, plans, agreements, and organizations are modeled as descriptions satisfied by situations, rather than as realizable entities and information content entities attached to continuants and occurrents. The IOF SupplyChain file defines supplier role, supply relationship, and plan specification the BFO/Core way, so the DnS treatment of the same notions is the natural second column in a BFO-versus-non-BFO comparison of the supplier/customer relationship.

Cost to weigh: DnS is more reified and the module is large; whether that helps or hurts on a cross-firm competency question is untested here. The file also has a collective class that could be set against SCRO's Group of Suppliers.
