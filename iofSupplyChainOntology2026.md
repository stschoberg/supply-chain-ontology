---
citekey: iofSupplyChainOntology2026
title: "Industrial Ontology Foundry (IOF) Supply Chain Ontology (SupplyChain.rdf)"
year: 2026
status: to-read
read_by: []
relevance: core
approach: [bfo, iof, supply-chain]
component: ontology
tags: [scro, iof, bfo, iof-core, owl, supply-chain, logistics, storage, manufacturing, transport]
informs: []
---

> Claude-drafted from the file itself, parsed with an XML parser (not loaded in Protégé, not run through a reasoner). Counts are of elements in the RDF/XML. Verify in Protégé before relying on counts or axioms. The two PNG diagrams (SCRO-continuants.png, SCRO-Occurrents.png) were viewed at low resolution only; they appear to predate this release (see below). IRI: https://spec.industrialontologies.org/ontology/supplychain/SupplyChain/ ; version IRI .../202603/supplychain/SupplyChain/.

## Summary
The IOF Supply Chain Ontology (acronym SCO in the file; "SCRO" in the 2019 paper and our notes), released, MIT-licensed, March 2026 version. Per its own abstract it represents generic supply chain and logistics constructs, uses BFO as the top-level ontology and IOF Core as the mid-level ontology, and is meant as a foundation for consistency across supply chain and logistics ontologies built on IOF. It imports IOF Core only (catalog-v001.xml maps this IRI to the local file; Core itself is not in the project, so it must be fetched for the imports to resolve). Contents: 111 classes defined here, 18 object properties, 1 datatype property (has text value), 1 named individual (the GS1 GLN scheme). 66 of the 111 classes carry isPrimitive = true, meaning the file itself says necessary and sufficient conditions are not yet available for them.

## Key claims
- Supply chain is an engineered system. SupplyChainSystem is a subclass of Engineered System, with synonym "Supply Chain". Its natural-language definition: an engineered system of agents, facilities, machines, and information systems designed to deliver products and services to end customers through an engineered flow of information, material, and cash. Its FOL axiom requires a group of suppliers as member part, participation in a commercial service or product production process, and a supply chain plan specification that prescribes it.
- Group of suppliers is separate: subclass of Organized Group of Agents, synonym "Supply Network", primitive. Its members are business organizations bearing a supplier role that depends on a supply relationship prescribed by a plan specification. The FOL annotation shows no minimum-member count (cf. Mentzer's three-or-more).
- Supply relationship is a specifically dependent continuant (BFO), depending on a customer role and a supplier role and prescribed by an agreement; primitive.
- Supply chain process is a business process with a supply chain agent as participant that concretizes a supply chain plan specification (planned-process framing). Supply chain agent is a person or business organization bearing a supply chain agent role.
- Supply chain node is a geospatial site bearing a node role. Material flow classes: transport, travel, departure, arrival (all material location change processes). Traceability is a system capability, primitive.
- Provenance and change tracking: contributors from NIST, Arizona State, and Ontogenesis; a change note says Gain of Role, Loss of Role, Group of Persons, and Artifact Function were deprecated here and moved to IOF Core, linked by equivalence. Annotations record sources such as GS1, APICS, ISO 9001:2015, and CCO.

## Method / data
Coverage by our four areas (class names as in the file):
- Warehousing/storage: Storage Facility, Distribution Center, Storage Capability, Storage Process, Storage Service, Warehousing Process, Warehousing Plan Specification, Industrial Inventory (and role), Inventory Management Process, Receiving Process.
- Manufacturing: Factory (primitive; has some production capability), Production Capability with make-to-order and make-to-stock subclasses, Manufacturing Service, Manufacturing Supply Chain, Supplier Evaluation Process.
- Transportation/logistics: Shipment, Cargo, Load, Lot, Logistic Unit, Carrier, Freight Forwarder, Consignee, Consignor (class name Shipper), Bill of Lading, Advance Shipment Notice, Packing List, Purchase Order, Airway, Seaway, Shipping Route, Trailer, Wagon, Freight Container, Ship From/To Location, Global Location Number.
- Maintenance: no maintenance class. "Maintenance" appears twice, in explanatory notes only. This is consistent with the reading-list note that IOF treats maintenance as a separate domain.

## Relevance to our project
Working framing (hypothesis, not a conclusion): this is the BFO-side artifact for the comparison. It is the current state of the ontology the 2019 paper (ameriModelingSupplyChain2019) drafted, and it covers three of our four areas (storage, manufacturing, transport) with maintenance explicitly outside.

Observations to test: (1) "Supply chain" moved from the 2019 group-of-organizations definition (preprint Table 2, p. 5) to an engineered-system class, with the group of suppliers split out as "Supply Network". The paper must state which referent it means by "supply chain", and this bears directly on Mentzer's entity-set definition. (2) The 66 primitives mark where BFO plus Core did not yet yield definitions, which is an honest measure of what grounding bought so far. Which of them sit at the cross-firm joints (supply relationship, group of suppliers) is worth counting. (3) The diagrams look older than the file: they still show Gain of Role, Loss of Role, and Group of Persons as SCRO classes, and show service-provider-role subclasses (casting, forging, machining) that I did not find in this RDF. Use the RDF, not the PNGs, as the reference.
