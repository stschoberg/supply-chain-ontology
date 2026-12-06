"""The data explorer: its dataset is the fuel study, and its examples give the answers the study
records."""

import csv

import pytest
from rdflib import OWL, RDFS, Graph, Literal, URIRef

from data import explorer as build
from data import lift
from sco import iof_stack

# rdflib's SPARQL engine still calls its own deprecated Dataset methods on every quad it reads.
pytestmark = pytest.mark.filterwarnings("ignore:Dataset.*deprecated:DeprecationWarning")

EXAMPLES = build.examples()
EXPLORE = [e for e in EXAMPLES if e["group"] == "Explore"]


@pytest.fixture(scope="module")
def dataset():
    """The dataset as the page loads it. Queries run over every graph, as on the page."""
    stack = Graph().parse(iof_stack.BUILD / "iof-reasoned.ttl")
    ds = build.dataset("a test build", stack)
    ds.default_union = True
    return ds


def rows(g, query):
    return sorted(tuple("" if v is None else str(v) for v in row) for row in g.query(query))


def test_the_dataset_holds_the_records_every_reading_and_the_ontology():
    described = [g["id"] for g in build.graphs()]
    readings = [reading.name for reading in lift.readings(build.STUDY)]
    assert described == [build.RECORDS, *readings, build.IOF]


def test_every_graph_names_and_describes_itself(dataset):
    for g in build.graphs():
        iri = URIRef(g["iri"])
        named = dataset.graph(iri)
        assert (iri, RDFS.label, Literal(g["label"], lang="en")) in named
        assert (iri, OWL.versionInfo, Literal("a test build")) in named
        assert g["label"] and g["description"]


@pytest.mark.parametrize("example", EXPLORE, ids=lambda e: e["id"])
def test_every_example_returns_rows(example, dataset):
    assert example["title"].endswith("?") and example["note"]
    found = len(dataset.query(example["query"]))
    # Nine events: an example that returns hundreds of rows has lost a join.
    assert 0 < found < 200, f"{example['id']} returned {found} rows"


@pytest.mark.parametrize("reading", lift.readings(build.STUDY), ids=lambda r: r.name)
def test_each_competency_question_gives_the_recorded_answer_on_its_graph(reading, dataset):
    (g,) = [g for g in build.graphs() if g["id"] == reading.name]
    for cq in sorted((reading / "cq").glob("CQ-*.rq")):
        (example,) = [e for e in EXAMPLES if e["id"] == f"{reading.name}/{cq.stem}"]
        assert f"FROM <{g['iri']}>\nWHERE" in example["query"]
        with (reading / "cq" / "expected" / f"{cq.stem}.csv").open(newline="") as fh:
            expected = sorted(tuple(row) for row in list(csv.reader(fh))[1:])
        # What FROM picks out: the reading's graph alone, with its inferences.
        assert rows(dataset.graph(URIRef(g["iri"])), cq.read_text()) == expected, cq.stem


def test_the_lot_example_shows_shipments_but_no_lot_in_scro_as_is(dataset):
    (example,) = [e for e in EXAMPLES if e["id"] == "04-shipments-and-lots"]
    as_is = build.NAMES["iof-scro"][0]
    classes = {cls for graph, cls, _ in rows(dataset, example["query"]) if graph == as_is}
    assert classes == {"shipment", "traceable resource unit"}
