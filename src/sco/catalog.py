"""The explorer's catalog: the data and process of the bulk fuel study, and the graphs it queries.

  ontology   BFO 2020, IOF Core, SCRO: the terms the graphs are written in. Not browsed here; their
             classes say which layer defines each class a graph uses
  records    the fuel records: what happened, as tables, and as RDF in their own terms
  graph      a data product: the records in SCRO's terms, made by a set of rules, with what a
             reasoner infers from it
  question   a competency question, and each graph's query for it

The records' one-to-one RDF (source.nt) is the step between the tables and the rules, not a product.
The catalog shows what was built and how; what it shows about BFO is the article's to argue, so a
question carries its query and why it is asked, not its answer.

Everything is read off the repository's files, so a new table, rule, or question appears without
code. The data is one N-Quads dataset, a named graph per asset; a graph's inferences are a named
graph of their own, so a page can tell what the rules asserted from what a reasoner added. The
dataset also holds two graphs the catalog doesn't list: SCO, whose units some questions use, and
the reasoned IOF stack, which gives every class its superclasses.
"""

from __future__ import annotations

import csv
import re
from dataclasses import dataclass, field
from pathlib import Path

import yaml
from pyoxigraph import RdfFormat, Store, serialize
from rdflib import OWL, RDF, RDFS, SKOS, BNode, Dataset, Graph, Literal, URIRef

from sco import graph, iof_stack, lift
from sco.namespaces import DATA

ROOT = graph.ROOT
REPO = "https://github.com/stschoberg/supply-chain-ontology/blob/main"
STUDY = ROOT / "studies" / "bulk-fuel"
SOURCE = "fuel_records"
MAPPING_NAMES = {"scro-as-is": "SCRO, as is", "scro-with-fixes": "SCRO, with fixes"}
# How the two readings differ, in one line each, as SCRO, with fixes' README puts it: the as-is
# mapping takes what SCRO gives and records what is missing; the other fixes what can be fixed.
CONTRASTS = {
    "scro-as-is": "Takes what SCRO gives, and records what is missing.",
    "scro-with-fixes": "The same terms, fixing what can be fixed with them.",
}


@dataclass
class Asset:
    id: str
    type: str  # ontology, records, graph, question
    title: str
    summary: str = ""
    path: str = ""
    stats: dict = field(default_factory=dict)
    upstream: list[str] = field(default_factory=list)
    downstream: list[str] = field(default_factory=list)
    extra: dict = field(default_factory=dict)

    def json(self) -> dict:
        out = {k: v for k, v in self.__dict__.items() if k != "extra" and v not in ("", [], {})}
        out |= self.extra
        if self.path:
            out["url"] = f"{REPO}/{self.path}"
        return out


def iri(name: str) -> str:
    """The named graph an asset's data is in."""
    return str(DATA[f"catalog/{name}"])


SCO_GRAPH = iri("sco")
IOF_GRAPH = iri("iof-reasoned")


def rel(path: Path) -> str:
    return str(path.relative_to(ROOT))


def comment(path: Path) -> str:
    """A query file's leading comment, as prose."""
    lines = []
    for line in path.read_text().splitlines():
        if not line.startswith("#"):
            break
        lines.append(line.removeprefix("#").strip())
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()


def title_of(markdown: str) -> str:
    return next((ln[2:].strip() for ln in markdown.splitlines() if ln.startswith("# ")), "")


def section(markdown: str, heading: str) -> str:
    """One `## heading` section of a Markdown file, without its heading."""
    parts = re.split(rf"^## {re.escape(heading)}\n", markdown, maxsplit=1, flags=re.M)
    return parts[1].split("\n## ", 1)[0].strip() if len(parts) == 2 else ""


def plain(markdown: str) -> str:
    """A Markdown paragraph as one line of text, its links reduced to their words."""
    return " ".join(re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", markdown).split())


def without_answers(markdown: str) -> str:
    """A question's page without its title, its table of each graph's answer, or its link here."""
    blocks = markdown.split("\n\n")
    keep = [b for b in blocks if not b.startswith(("# ", "|", "Try it in the"))]
    return "\n\n".join(keep).strip()


def fields(mapping: Path) -> list[dict]:
    """What a table's YARRRML mapping makes of its columns: each property, the columns it reads, and
    what kind of value it holds (a datatype, text, or a link to another record)."""
    rules = next(iter(yaml.safe_load(mapping.read_text())["mappings"].values()))
    out = []
    for p, o, *datatype in rules["po"]:
        if p == "a":
            continue
        if datatype:
            kind = datatype[0].split(":")[-1]
        elif o.endswith("~iri"):
            kind = "link to " + o.split("/$(")[0].rsplit("/", 1)[-1]
        else:
            kind = "text"
        out.append({"property": p, "columns": re.findall(r"\$\((\w+)\)", o), "kind": kind})
    return out


def records(path: Path) -> Graph:
    """A mapping's graph.ttl without the declarations that make it an OWL ontology."""
    return lift.records(Graph().parse(path))


def inferred(asserted: Graph, tbox: Graph) -> Graph:
    """What OWL 2 RL adds about the asserted graph's own nodes. Reflexive sameAs, owl:Thing, and
    membership in an anonymous class expression hold of everything and say nothing."""
    subjects = set(asserted.subjects())
    out = Graph()
    for s, p, o in graph.reason(tbox + asserted):
        if s in subjects and p != OWL.sameAs and o != OWL.Thing and not isinstance(o, BNode):
            if (s, p, o) not in asserted:
                out.add((s, p, o))
    return out


def class_counts(asserted: Graph, added: Graph, named: Graph) -> list[dict]:
    """How many nodes of a graph belong to each class, asserted and inferred, most first. `named`
    holds the classes' labels."""
    counts: dict = {}
    for key, g in (("asserted", asserted), ("inferred", added)):
        for node, cls in g.subject_objects(RDF.type):
            if isinstance(cls, URIRef) and cls not in (OWL.NamedIndividual, OWL.Thing):
                counts.setdefault(cls, {"asserted": set(), "inferred": set()})[key].add(node)
    rows = [
        {"iri": str(c), "label": str(named.value(c, RDFS.label) or ""),
         "asserted": len(n["asserted"]), "inferred": len(n["inferred"] - n["asserted"])}
        for c, n in counts.items()
    ]  # fmt: skip
    return sorted(rows, key=lambda r: (-r["asserted"], -r["inferred"], r["label"] or r["iri"]))


def rule_output(source: bytes, rule: Path) -> list[str]:
    """The triples one rule makes from the records, as sorted N-Triples."""
    store = Store()
    store.bulk_load(source, format=RdfFormat.N_TRIPLES)
    made = serialize(store.query(rule.read_text()), format=RdfFormat.N_TRIPLES)
    return sorted(set(made.decode().splitlines()) - {""})


def own_classes(g: Graph, exclude: set) -> set:
    return {c for c in g.subjects(RDF.type, OWL.Class) if isinstance(c, URIRef)} - exclude


def own_properties(g: Graph, exclude: set) -> set:
    kinds = (OWL.ObjectProperty, OWL.DatatypeProperty)
    return {p for t in kinds for p in g.subjects(RDF.type, t) if isinstance(p, URIRef)} - exclude


class Catalog:
    def __init__(self) -> None:
        self.assets: dict[str, Asset] = {}
        self.data = Dataset()
        self.stack = iof_stack.reasoned_graph()
        self.sco = graph.load_tbox()

    def add(self, asset: Asset) -> Asset:
        self.assets[asset.id] = asset
        return asset

    def link(self, up: str, down: str) -> None:
        if down not in self.assets[up].downstream:
            self.assets[up].downstream.append(down)
        if up not in self.assets[down].upstream:
            self.assets[down].upstream.append(up)

    def put(self, name: str, g: Graph, label: str = "") -> None:
        named = self.data.graph(URIRef(iri(name)))
        named += g
        if label:
            named.add((URIRef(iri(name)), RDFS.label, Literal(label)))

    # ------------------------------------------------------------------ ontologies

    def ontologies(self) -> None:
        """BFO, IOF Core, and SCRO, each with only the terms it adds to the layer below."""
        layers = (
            ("bfo", "BFO 2020", Graph().parse(graph.BFO_CORE), graph.BFO_CORE,
             "Basic Formal Ontology, the top-level ontology. IOF Core builds on it."),
            ("iof-core", "IOF Core", iof_stack.layer_graph("CORE"), iof_stack.IOF_DIR / "Core.rdf",
             "The Industrial Ontologies Foundry's mid-level ontology, release 202603."),
            ("scro", "SCRO", iof_stack.layer_graph("SCRO"), iof_stack.IOF_DIR / "SupplyChain.rdf",
             "The IOF Supply Chain Reference Ontology, release 202603, on IOF Core."),
        )  # fmt: skip
        below_classes, below_props, previous = set(), set(), None
        for oid, title, g, path, summary in layers:
            classes = own_classes(g, below_classes)
            props = own_properties(g, below_props)
            aid = f"ontology/{oid}"
            self.add(Asset(
                aid, "ontology", title, summary, rel(path),
                stats={"classes": len(classes), "properties": len(props)},
                extra={"graph": iri(aid), "classes": sorted(map(str, classes))},
            ))  # fmt: skip
            self.put(aid, g, title)
            if previous:
                self.link(previous, aid)
            below_classes |= classes
            below_props |= props
            previous = aid
        self.put("iof-reasoned", self.stack, "IOF Core and SCRO, with BFO, classified by HermiT")
        self.put("sco", self.sco, "SCO")

    # ------------------------------------------------------------------ records

    def records(self) -> None:
        base = lift.source_dir(SOURCE)
        source_nt = base / "source.nt"
        schema = Graph().parse(base / "schema.ttl")
        g = Graph().parse(source_nt)
        row_classes = lift.STUDY_ROW_CLASSES[SOURCE]
        tables = []
        for mapping in sorted(base.glob("*.yml")):
            with (base / "tables" / f"{mapping.stem}.csv").open(newline="") as fh:
                header, *rows = csv.reader(fh)
            row_class = row_classes.get(mapping.stem)
            definition = schema.value(row_class, SKOS.definition) if row_class else None
            tables.append({
                "name": mapping.stem, "columns": header, "rows": rows,
                "definition": re.sub(r"^Synthetic: invented, not a record of anything that "
                                     r"happened\. ", "", str(definition or "")),
                "mapping": mapping.read_text(), "mappingPath": rel(mapping),
                "path": rel(base / "tables" / f"{mapping.stem}.csv"),
                "rowClass": str(row_class or ""), "fields": fields(mapping),
            })  # fmt: skip
        readme = (STUDY / "README.md").read_text()
        self.add(Asset(
            "records/fuel", "records", "Fuel records",
            "Invented DoD bulk fuel records: ten events at two fuel support points, "
            "February–March 2026.",
            rel(base),
            stats={"tables": len(tables), "rows": sum(len(t["rows"]) for t in tables),
                   "triples": len(g)},
            extra={"graph": iri("records/fuel"), "tables": tables,
                   "contents": class_counts(g, Graph(), schema),
                   "story": section(readme, "The story")},
        ))  # fmt: skip
        self.put("records/fuel", g + schema, "Fuel records")
        self.source_bytes = g.serialize(format="nt").encode()

    # ------------------------------------------------------------------ graphs

    def graphs(self) -> None:
        tbox = self.stack + self.sco
        for folder in lift.readings(SOURCE):
            mid = folder.name
            aid = f"graph/{mid}"
            asserted = records(folder / "graph.ttl")
            added = inferred(asserted, tbox)
            rules = []
            for rule in sorted((folder / "rules").glob("*.rq")):
                made = rule_output(self.source_bytes, rule)
                rules.append({
                    "id": rule.stem[:2], "title": rule.stem[3:].replace("-", " "),
                    "comment": comment(rule), "query": rule.read_text(), "path": rel(rule),
                    "triples": len(made), "sample": made[:40],
                })  # fmt: skip
            readme = (folder / "README.md").read_text()
            self.add(Asset(
                aid, "graph", MAPPING_NAMES.get(mid, mid),
                plain(readme.split("\n\n", 2)[1]),
                rel(folder),
                stats={"rules": len(rules), "asserted": len(asserted), "inferred": len(added)},
                extra={"graph": iri(aid), "inferredGraph": iri(aid + "/inferred"),
                       "contrast": CONTRASTS.get(mid, ""),
                       "contents": class_counts(asserted, added, tbox + asserted),
                       "readme": readme, "rules": rules},
            ))  # fmt: skip
            label = MAPPING_NAMES.get(mid, mid)
            self.put(aid, asserted, label)
            self.put(aid + "/inferred", added, f"{label} (inferred)")
            self.link("records/fuel", aid)
            self.link("ontology/scro", aid)

    # ------------------------------------------------------------------ questions

    def questions(self) -> None:
        for page in sorted((STUDY / "questions").glob("CQ-*.md")):
            cq = page.stem
            text = page.read_text()
            queries = [
                {"graph": f"graph/{q.parents[1].name}", "query": q.read_text(), "path": rel(q)}
                for q in sorted(STUDY.glob(f"*/queries/{cq}.rq"))
            ]
            qid = f"question/{cq}"
            self.add(Asset(
                qid, "question", cq, title_of(text).split(": ", 1)[-1], rel(page),
                extra={"page": without_answers(text), "queries": queries},
            ))  # fmt: skip
            for q in queries:
                self.link(q["graph"], qid)

    def build(self) -> None:
        self.ontologies()
        self.records()
        self.graphs()
        self.questions()


def build() -> tuple[dict, Dataset]:
    """The catalog's assets as JSON, and the dataset their graphs are in."""
    cat = Catalog()
    cat.build()
    return {aid: a.json() for aid, a in cat.assets.items()}, cat.data
