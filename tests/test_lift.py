"""Lift a fixture release into RDF and check it against the tables, mappings, and schema."""

import csv
import gzip
import re

import pytest
import yaml
from rdflib import OWL, RDF, RDFS, XSD, Graph, Literal
from rdflib.namespace import SKOS

from data import lift, release
from sco import graph
from sco.namespaces import DATA, DLMS_SYNTH, IOF, PREFIXES, USAS

FIXTURE_SNAPSHOT = graph.ROOT / "tests" / "fixtures" / "usaspending"
ROW_CLASSES = {**lift.ROW_CLASSES, **lift.STUDY_ROW_CLASSES}
SOURCES = sorted(ROW_CLASSES)
# Each table mapping, and its source (a study's are in its records/, not a folder named for it).
SOURCE_OF = {m: source for source in SOURCES for m in lift.source_dir(source).glob("*.yml")}
MAPPINGS = sorted(SOURCE_OF)


@pytest.fixture(scope="module")
def tables(tmp_path_factory):
    out = tmp_path_factory.mktemp("dist")
    release.main(
        ["build", "--tag", "data-test", "--out", str(out),
         "--snapshot", f"usaspending={FIXTURE_SNAPSHOT}"]
    )  # fmt: skip
    return out


@pytest.fixture(scope="module")
def lifted(tables):
    return tables / "usaspending.nt.gz"  # a release build lifts its own tables


@pytest.fixture(scope="module")
def g(lifted):
    return Graph().parse(data=gzip.decompress(lifted.read_bytes()), format="nt")


@pytest.fixture(scope="module", params=MAPPINGS, ids=lambda p: p.stem)
def mapping_file(request):
    return request.param


def award(g, piid):
    return g.value(predicate=USAS.piid, object=Literal(piid))


def test_every_award_row_is_lifted(g):
    assert len(set(g.subjects(RDF.type, USAS.Award))) == 8


def test_foreign_keys_become_links_and_other_columns_literals(g):
    a = award(g, "SPRTA123P0105")
    assert g.value(a, USAS.nsn) == Literal("3110009898923")
    assert isinstance(g.value(a, USAS.psc), Literal)
    recipient = g.value(a, USAS.recipient)
    assert recipient == DATA[f"uei/{g.value(recipient, USAS.uei)}"]
    assert g.value(recipient, USAS.name) == g.value(a, USAS.recipientName)


def test_every_link_reaches_a_row_of_the_entities_table(g):
    entities = set(g.subjects(RDF.type, USAS.Entity))
    assert entities
    for link in (USAS.recipient, USAS.recipientParent):
        assert set(g.objects(predicate=link)) <= entities


def test_missing_values_produce_no_triples(g):
    assert g.value(award(g, "SPMYM123P0797"), USAS.nsn) is None
    assert not [t for t in g.subjects() if re.search(r"/(None|nan|null)?$", str(t))]
    assert not [o for o in g.objects() if isinstance(o, Literal) and str(o) in ("", "None", "nan")]


def test_values_are_typed(g):
    a = award(g, "SPE4A022P0831")
    assert g.value(a, USAS.totalObligatedAmount).datatype == XSD.decimal
    assert g.value(a, USAS.baseActionDate).datatype == XSD.date
    assert g.value(a, USAS.lastModifiedAt).datatype == XSD.dateTime
    assert g.value(a, USAS.lastModifiedAt).value is not None  # a valid xsd:dateTime
    assert g.value(a, USAS.dlaReferenceNumber) == Literal("8509067712")
    assert g.value(a, USAS.performanceEndDate).datatype == XSD.date
    assert isinstance(g.value(a, USAS.recipientIsManufacturer).value, bool)


def test_lifting_is_deterministic(tables, lifted, tmp_path):
    again = lift.lift("usaspending", tables, tmp_path, version="data-test")
    assert again.read_bytes() == lifted.read_bytes()


def test_each_model_gets_one_graph_across_sources(lifted, tmp_path):
    sources = {"usaspending": lifted, "dlms_synth": lifted.with_name("dlms_synth.nt.gz")}
    path = lift.lift_models(sources, tmp_path)["iof-scro"]
    assert path.name == "iof-scro.experimental.nt.gz"  # the name says it's unsettled
    assert (tmp_path / "iof-scro.schema.ttl").exists()
    first = path.read_bytes()
    iof = Graph().parse(data=gzip.decompress(first), format="nt")
    assert len(set(iof.subjects(RDF.type, IOF.PurchaseOrder))) == 8
    assert len(set(iof.subjects(RDF.type, IOF.AdvanceShipmentNotice))) >= 8
    assert lift.lift_models(sources, tmp_path)["iof-scro"].read_bytes() == first


def test_committed_model_schemas_are_current():
    for model in lift.MODELS:
        lift.model_schema(model)  # exits if stale: run `make lift-schemas`


def test_synthetic_source_is_lifted_apart_from_real_data_and_points_into_it(tables, g):
    synthetic = Graph().parse(
        data=gzip.decompress((tables / "dlms_synth.nt.gz").read_bytes()), format="nt"
    )
    receipts = set(synthetic.subjects(RDF.type, DLMS_SYNTH.Receipt))
    assert len(receipts) >= 8
    # Every invented node is under synthetic/, and none of its statements is about a real node.
    described = {s for s in synthetic.subjects() if str(s).startswith(str(DATA))}
    assert all(
        str(s).startswith(str(DATA["synthetic/"])) for s in described - {DATA["graph/dlms_synth"]}
    )
    # Its links out land on real awards, and its links within land on rows that exist.
    assert set(synthetic.objects(predicate=DLMS_SYNTH.award)) <= set(
        g.subjects(RDF.type, USAS.Award)
    )
    shipments = set(synthetic.subjects(RDF.type, DLMS_SYNTH.ShipmentNotice))
    assert set(synthetic.objects(predicate=DLMS_SYNTH.shipment)) <= shipments
    activities = set(synthetic.subjects(RDF.type, DLMS_SYNTH.Activity))
    assert set(synthetic.objects(predicate=DLMS_SYNTH.storageActivity)) <= activities
    assert all(o.value is True for o in synthetic.objects(predicate=DLMS_SYNTH.synthetic))
    header = DATA["graph/dlms_synth"]
    assert "SYNTHETIC" in str(synthetic.value(header, RDFS.label))
    assert DATA["graph/usaspending"] in set(synthetic.objects(header, lift.PROV.wasDerivedFrom))


def test_mapping_uses_the_shared_namespaces(mapping_file):
    prefixes = yaml.safe_load(mapping_file.read_text())["prefixes"]
    assert SOURCE_OF[mapping_file] in prefixes or "usas" in prefixes
    for prefix, namespace in prefixes.items():
        if prefix in PREFIXES:
            assert namespace == str(PREFIXES[prefix]), prefix


def test_mapping_is_one_block_covering_every_column_of_its_table(mapping_file, tables):
    if SOURCE_OF[mapping_file] in lift.STUDY_ROW_CLASSES:
        tables = mapping_file.parent / "tables"
    with (tables / f"{mapping_file.stem}.csv").open(newline="") as fh:
        columns = set(next(csv.reader(fh)))
    assert len(yaml.safe_load(mapping_file.read_text())["mappings"]) == 1
    assert columns == set(re.findall(r"\$\((\w+)\)", mapping_file.read_text()))


@pytest.mark.parametrize("source", SOURCES)
def test_schema_defines_exactly_the_mapped_terms(source):
    vocabulary = Graph().parse(lift.source_dir(source) / "schema.ttl")
    namespaces = {prefix: str(namespace) for prefix, namespace in PREFIXES.items()}
    mapped = set()
    for table in ROW_CLASSES[source]:
        mapping = yaml.safe_load((lift.source_dir(source) / f"{table}.yml").read_text())
        for block in mapping["mappings"].values():
            for predicate, obj, *_ in block["po"]:
                prefix, _, name = (obj if predicate == "a" else predicate).partition(":")
                mapped.add(namespaces[prefix] + name)
    defined = {
        s
        for kind in (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty)
        for s in vocabulary.subjects(RDF.type, kind)
    }
    assert mapped == {str(term) for term in defined}
    for term in defined:
        assert vocabulary.value(term, RDFS.label) and vocabulary.value(term, SKOS.definition), term
