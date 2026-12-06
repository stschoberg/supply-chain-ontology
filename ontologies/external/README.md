# External ontologies

Pinned copies of the ontologies the studies build on. Never edit them: refresh them with the Makefile targets below,
on purpose, since findings cite these exact releases.

| | |
|---|---|
| [bfo/](bfo/) | BFO 2020 core (`bfo-core.owl`), which SCO imports. `make refresh-imports` re-downloads it. |
| [iof/](iof/README.md) | IOF Core and SCRO, release 202603, with IOF's own copy of BFO (`bfo.rdf`) and the tables derived from them in `build/`. `make refresh-iof` and `make research-build` update them. |

The two BFO files differ: IOF's `bfo.rdf` labels BFO's relations with their time quantifier and adds 24 "at all
times" relations that `bfo-core.owl` lacks ([F-002](../../studies/bfo-in-scro/findings/F-002.md)).

Each has its own `catalog-v001.xml` beside it, which Protégé and ROBOT use to resolve imports without the network.
