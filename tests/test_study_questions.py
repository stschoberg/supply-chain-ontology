"""Every study's competency questions are written down, and every query that asks one runs.

A study writes each question once, in studies/<study>/questions/CQ-NNN.md, with each mapping's
answer. A mapping asks it in its own terms in <mapping>/queries/CQ-NNN.rq. Each query runs over its
mapping's graph.ttl as asserted, with SCO's terms loaded for the units some queries use (ADR-0009).
The answers that matter to a finding are checked by that mapping's own tests.
"""

import pytest
from pyoxigraph import RdfFormat, Store

from sco import graph

QUERIES = sorted((graph.ROOT / "studies").glob("*/*/queries/CQ-*.rq"))


def test_every_query_asks_a_written_question():
    assert QUERIES
    for query in QUERIES:
        question = query.parents[2] / "questions" / f"{query.stem}.md"
        assert question.exists(), (
            f"{query.parents[1].name}/queries/{query.name}: no {question.name}"
        )


@pytest.mark.parametrize("query", QUERIES, ids=[f"{q.parents[1].name}:{q.stem}" for q in QUERIES])
def test_the_query_runs_on_its_mapping_and_finds_something(query):
    store = Store()
    store.load((query.parents[1] / "graph.ttl").read_bytes(), format=RdfFormat.TURTLE)
    store.load(graph.EDIT_FILE.read_bytes(), format=RdfFormat.TURTLE)
    assert list(store.query(query.read_text())), query.stem
