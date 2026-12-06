"""Package a study reading for Protégé: its lifted.ttl as one OWL ontology file.

A reading's lifted.ttl is bare instance data. Protégé needs more to show it well: an ontology header
that imports the model, the SCO terms the data uses (they are in the editors' file, not in any
import), and a declaration of every class, property, and individual, without which Protégé lists a
property but does not show it in bold as used.

A reading opts in with a `<name>.header.ttl` beside its lifted.ttl, holding the ontology header (the
metadata is edited there). `make lift-examples` then writes `<name>.ttl` beside it: the header,
lifted.ttl, the SCO terms, and the declarations. A `catalog-v001.xml` in the same directory lets
Protégé resolve the import to the pinned IOF release.
"""

from pathlib import Path

from rdflib import OWL, RDF, BNode, Graph, Namespace, URIRef

from sco import graph, iof_stack
from sco.namespaces import DATA, IOF, OBO, PREFIXES, SCO

DC = Namespace("http://purl.org/dc/elements/1.1/")
DCTERMS = Namespace("http://purl.org/dc/terms/")
SKOS = Namespace("http://www.w3.org/2004/02/skos/core#")
HEADER_SUFFIX = ".header.ttl"
# The IOF release the model imports, for the kinds of its terms (iof_stack.LAYER_FILES and its
# annotation vocabulary).
IOF_FILES = ("SupplyChain.rdf", "Core.rdf", "AnnotationVocabulary.rdf", "bfo.rdf")


def headers(reading: Path) -> list[Path]:
    return sorted(reading.glob(f"*{HEADER_SUFFIX}"))


def output(header: Path) -> Path:
    return header.with_name(header.name.removesuffix(HEADER_SUFFIX) + ".ttl")


def is_term(node, namespace) -> bool:
    name = str(node)
    return (
        isinstance(node, URIRef)
        and name.startswith(str(namespace))
        and not name.startswith(str(DATA))
    )


def sco_terms(data: Graph, edit: Graph) -> Graph:
    """The SCO terms the data uses, with every axiom about them, and the SCO terms those axioms use.

    Also any SCO class whose definition rests on one of them (sco:Sample, defined by
    sco:SampleRole), so the reasoner can infer it.
    """

    def described(term) -> Graph:
        out, todo = Graph(), [term]
        while todo:
            for triple in edit.triples((todo.pop(), None, None)):
                out.add(triple)
                if isinstance(triple[2], BNode):
                    todo.append(triple[2])
        return out

    wanted = {t for triple in data for t in triple if is_term(t, SCO)}
    terms, done = Graph(), set()
    while wanted - done:
        term = (wanted - done).pop()
        done.add(term)
        about = described(term)
        terms += about
        wanted |= {t for triple in about for t in triple if is_term(t, SCO)}
        if not wanted - done:  # then the classes defined in terms of what we have
            for subject in set(edit.subjects()) - done:
                uses = {t for triple in described(subject) for t in triple[1:]}
                if is_term(subject, SCO) and uses & done:
                    wanted.add(subject)
    return terms


def declare(g: Graph, closure: Graph) -> None:
    """Declare every class, property, and individual the file uses, as its imports define them."""

    def modelled(node) -> bool:
        return is_term(node, IOF) or is_term(node, OBO) or is_term(node, SCO)

    for cls in {o for o in g.objects(None, RDF.type) if modelled(o)} | {
            o for o in g.objects(None, OWL.someValuesFrom) if isinstance(o, URIRef)}:  # fmt: skip
        g.add((cls, RDF.type, OWL.Class))
    used = {p for p in g.predicates() if modelled(p)} | set(g.objects(None, OWL.onProperty))
    # A property chain names its properties only in an RDF list.
    kinds_of = (OWL.ObjectProperty, OWL.DatatypeProperty, OWL.AnnotationProperty)
    used |= {o for o in g.objects(None, RDF.first)
             if modelled(o) and any((o, RDF.type, k) in closure for k in kinds_of)}  # fmt: skip
    for prop in used:
        kinds = [k for k in kinds_of if (prop, RDF.type, k) in closure]
        if len(kinds) != 1:
            raise SystemExit(f"error: {prop} is declared as {kinds or 'nothing'} in the imports")
        g.add((prop, RDF.type, kinds[0]))
    for node in {t for triple in g for t in (triple[0], triple[2])}:
        if isinstance(node, URIRef) and str(node).startswith(str(DATA["synthetic/"])):
            g.add((node, RDF.type, OWL.NamedIndividual))
    for prop in {
        p for p in g.predicates() if str(p).startswith((str(DC), str(DCTERMS), str(SKOS)))
    }:
        g.add((prop, RDF.type, OWL.AnnotationProperty))


def build(header: Path) -> Graph:
    """The Protégé file for the reading `header` sits in."""
    edit = Graph().parse(graph.EDIT_FILE)
    closure = Graph().parse(graph.EDIT_FILE)
    for name in IOF_FILES:
        closure.parse(iof_stack.IOF_DIR / name, format="xml")
    g = Graph().parse(header)
    data = Graph().parse(header.parent / "lifted.ttl")
    g += data
    g += sco_terms(data, edit)
    declare(g, closure)
    for prefix, namespace in {**PREFIXES, "dc": DC, "dcterms": DCTERMS, "skos": SKOS}.items():
        g.bind(prefix, namespace, override=True)
    g.bind("fuel", DATA["synthetic/fuel/"], override=True)
    return g


def write(reading: Path) -> None:
    for header in headers(reading):
        path, g = output(header), build(header)
        g.serialize(path, format="turtle")
        print(f"  {path.relative_to(graph.ROOT)}: {len(g):,} triples")
