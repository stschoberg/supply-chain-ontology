"""The explorer's catalog: the study's four kinds of thing, linked, and every question's queries
running on the graph they are pinned to."""

import pytest
from rdflib import RDF, Graph, URIRef

from sco import catalog, explorer

LOT = URIRef("https://spec.industrialontologies.org/ontology/construct/Lot")


@pytest.fixture(scope="module")
def built():
    assets, data = catalog.build()
    explorer.pin_queries(assets)
    return assets, data


def of(assets, kind):
    return [a for a in assets.values() if a["type"] == kind]


def test_the_catalog_is_the_study(built):
    assets, _ = built
    assert [a["id"] for a in of(assets, "ontology")] == [
        "ontology/bfo",
        "ontology/iof-core",
        "ontology/scro",
    ]
    assert [a["id"] for a in of(assets, "records")] == ["records/fuel"]
    assert {a["id"] for a in of(assets, "graph")} == {
        "graph/scro-baseline",
        "graph/scro-extended",
    }
    assert len(of(assets, "question")) == 7


def test_every_link_names_an_asset_and_goes_both_ways(built):
    assets, _ = built
    for aid, a in assets.items():
        for up in a.get("upstream", []):
            assert aid in assets[up]["downstream"], f"{up} -> {aid}"
        for down in a.get("downstream", []):
            assert aid in assets[down]["upstream"], f"{aid} -> {down}"


def test_each_ontology_layer_adds_its_own_classes(built):
    assets, _ = built
    seen = set()
    for a in of(assets, "ontology"):
        assert a["classes"] and not seen & set(a["classes"]), a["id"]
        seen |= set(a["classes"])
    assert str(LOT) in assets["ontology/scro"]["classes"]


def test_a_question_shows_why_it_is_asked_not_its_answer(built):
    assets, _ = built
    for q in of(assets, "question"):
        assert "Why it matters" in q["page"], q["id"]
        assert "| Answer |" not in q["page"] and not q["page"].startswith("#"), q["id"]


def test_every_rule_makes_triples(built):
    assets, _ = built
    for m in of(assets, "graph"):
        assert m["rules"], m["id"]
        for rule in m["rules"]:
            assert rule["triples"] and rule["sample"], f"{m['id']} rule {rule['id']}"


def test_the_as_is_graph_has_no_lot_and_the_fixes_have_four(built):
    assets, data = built

    def lots(aid):
        a = assets[aid]
        g = data.graph(URIRef(a["graph"])) + data.graph(URIRef(a["inferredGraph"]))
        return len(set(g.subjects(RDF.type, LOT)))

    assert lots("graph/scro-baseline") == 0
    assert lots("graph/scro-extended") == 4


def test_every_question_runs_on_the_graph_it_is_pinned_to(built):
    assets, data = built
    for a in of(assets, "question"):
        assert a["queries"], a["id"]
        for q in a["queries"]:
            m = assets[q["graph"]]
            assert f"FROM <{m['graph']}>\nFROM <{m['inferredGraph']}>" in q["query"]
            pinned = Graph()
            for iri in (m["graph"], m["inferredGraph"], catalog.SCO_GRAPH):
                pinned += data.graph(URIRef(iri))
            body = explorer.parse(catalog.ROOT / q["path"])[2]
            assert len(pinned.query(body)), f"{a['id']} on {q['mapping']}"
