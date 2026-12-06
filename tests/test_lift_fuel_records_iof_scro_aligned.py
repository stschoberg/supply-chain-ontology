"""The aligned SCRO reading of the fuel records: the SCRO reading with BFO and SCRO design-pattern
fixes."""

import pytest
from pyoxigraph import RdfFormat, Store
from rdflib import OWL, RDF, RDFS, Graph, Namespace
from rdflib.compare import to_isomorphic

from data import lift, protege
from sco import graph, iof_stack
from sco.namespaces import DATA, IOF, OBO, SCO

READING = lift.MAPPINGS_DIR / "fuel_records" / "iof-scro-aligned"
FUEL = Namespace(DATA["synthetic/fuel/"])


@pytest.fixture(scope="module")
def source():
    return Graph().parse(lift.MAPPINGS_DIR / "fuel_records" / "source.nt")


@pytest.fixture(scope="module")
def lifted():
    return Graph().parse(READING / "lifted.ttl")


@pytest.fixture(scope="module")
def stack():
    return Graph().parse(iof_stack.BUILD / "iof-reasoned.ttl")


@pytest.fixture(scope="module")
def reasoned(lifted, stack):
    # OWL 2 RL, as for the SCRO reading, with the SCO editors' file for sample (ADR-0008).
    return graph.reason(stack + Graph().parse(graph.EDIT_FILE) + lifted)


def members(g, cls):
    return {s for s in g.subjects(RDF.type, cls) if str(s).startswith(FUEL)}


def test_lifted_is_up_to_date_with_the_rules(source, lifted):
    rebuilt = lift.build_reading("fuel_records", READING)
    rebuilt = Graph().parse(data=rebuilt.serialize(format="turtle"), format="turtle")
    assert to_isomorphic(rebuilt) == to_isomorphic(lifted), "run `make lift-examples` and commit"


def test_the_reading_is_found_and_never_released():
    assert READING in lift.readings("fuel_records")
    assert all(
        READING != lift.rules(source, model) for source in lift.ROW_CLASSES for model in lift.MODELS
    )


def test_rules_use_only_terms_the_pinned_iof_release_declares(lifted, stack):
    used = {t for triple in lifted for t in triple if str(t).startswith((str(IOF), str(OBO)))}
    assert used
    assert not {t for t in used if (t, RDF.type, None) not in stack}


def test_everything_said_is_about_the_invented_records(lifted):
    assert all(str(s).startswith(FUEL) for s in lift.records(lifted).subjects())


def test_only_lot_and_lot_identifier_are_asserted_of_what_scro_defines(lifted):
    # ADR-0007: the one exception to asserting no defined class.
    assert len(members(lifted, IOF.Lot)) == 4 and len(members(lifted, IOF.LotIdentifier)) == 4
    others = [IOF.Sublot, IOF.Shipment, IOF.TraceableResourceUnit, IOF.Classifier,
              IOF.IndustrialInventory, IOF.MaterialProduct, IOF.Container, IOF.Supplier, IOF.Buyer,
              IOF.Customer, IOF.MeasurementInformationContentEntity]  # fmt: skip
    assert not any(members(lifted, cls) for cls in others)
    assert not members(lifted, SCO.Sample)


def test_nothing_is_classified_by_two_grades(lifted):
    classified = list(lifted.subject_objects(IOF.classifies))
    for target in {t for _, t in classified}:
        assert len({g for g, t in classified if t == target}) == 1, target


def test_an_injection_makes_new_fuel(lifted):
    injecting = FUEL["additive-injection/AI-001/injecting"]
    before, after = FUEL["tank/ZA0001/T1/fuel/R-002"], FUEL["tank/ZA0001/T1/fuel/AI-001"]
    assert set(lifted.objects(injecting, IOF.hasInput)) == {
        before,
        FUEL["additive-injection/AI-001/additive"],
    }
    assert set(lifted.objects(injecting, IOF.hasOutput)) == {after}
    # Records before the injection are about the fuel before; records after it, the new fuel.
    assert set(lifted.subjects(OBO.BFO_0000176, before)) == {
        FUEL["shipment/ZE0600-26-F-0102-01/fuel"]
    }
    assert set(lifted.subjects(OBO.BFO_0000176, after)) == {
        FUEL["shipment/ZA00016046J801/fuel"],
        FUEL["sample/S-2026-0041/material"],
    }


def test_a_receipt_into_fuel_already_there_makes_new_fuel(lifted):
    # ADR-0002: a receipt into a tank that already holds fuel mixes the two and makes new fuel; a
    # receipt into an empty tank puts out the tank's starting fuel.
    def receiving(receipt):
        process = FUEL[f"receipt/{receipt}/receiving"]
        return set(lifted.objects(process, IOF.hasInput)), set(
            lifted.objects(process, IOF.hasOutput)
        )

    assert receiving("R-001") == (
        {FUEL["shipment/ZE0600-26-F-0101-01/fuel"]},
        {FUEL["tank/ZA0001/T1/fuel"]},
    )
    assert receiving("R-002") == (
        {FUEL["shipment/ZE0600-26-F-0102-01/fuel"], FUEL["tank/ZA0001/T1/fuel"]},
        {FUEL["tank/ZA0001/T1/fuel/R-002"]},
    )
    assert receiving("R-003") == (
        {FUEL["shipment/ZA00016046J801/fuel"]},
        {FUEL["tank/ZB0002/T3/fuel"]},
    )
    assert receiving("R-004") == (
        {FUEL["shipment/ZE0600-26-F-0201-01/fuel"], FUEL["tank/ZB0002/T3/fuel"]},
        {FUEL["tank/ZB0002/T3/fuel/R-004"]},
    )
    # What is drawn out is drawn from the fuel in the tank on its date.
    assert (
        lifted.value(FUEL["sample/S-2026-0057/material"], SCO.drawnFrom)
        == FUEL["tank/ZB0002/T3/fuel"]
    )
    assert (
        lifted.value(FUEL["sale/SA-001/fuel"], SCO.drawnFrom) == FUEL["tank/ZB0002/T3/fuel/R-004"]
    )


def test_a_regrade_and_a_downgrade_read_differently(lifted):
    regrade, downgrade = (FUEL[f"grade-change/{c}/change"] for c in ("GC-002", "GC-003"))
    assert (regrade, RDF.type, IOF.BusinessProcess) in lifted
    assert (downgrade, RDF.type, IOF.Change) in lifted
    for change, fuel in ((regrade, "T2"), (downgrade, "T4")):
        before = lifted.value(change, IOF.hasPreMaterialState)
        after = lifted.value(change, IOF.hasPostMaterialState)
        tank_fuel = FUEL[f"tank/ZA0001/{fuel}/fuel"]
        assert lifted.value(before, IOF.isMaterialStateOf) == tank_fuel
        assert lifted.value(after, IOF.isMaterialStateOf) == tank_fuel
        assert (FUEL["grade/JP5"], IOF.classifies, before) in lifted
        assert (FUEL["grade/JP8"], IOF.classifies, after) in lifted


def test_the_handover_says_who_hands_over(lifted):
    parts = set(lifted.objects(FUEL["account-transfer/AT-001"], OBO.BFO_0000117))
    assert parts == {FUEL["person/P-001/appointment/loss"], FUEL["person/P-002/appointment/gain"]}


def test_fuel_is_located_in_its_tanks_interior(lifted):
    for fuel in lifted.subjects(IOF.hasRole, None):
        if "/tank/" in str(fuel):
            interior = lifted.value(fuel, OBO.BFO_0000171)
            assert (interior, RDF.type, OBO.BFO_0000029) in lifted
            assert str(lifted.value(interior, OBO.BFO_0000171)) in str(fuel)


def test_a_result_is_about_the_sample_and_describes_its_quality(lifted):
    result = FUEL["test-result/S-2026-0062/flash%20point"]
    sample = FUEL["sample/S-2026-0062/material"]
    quality = lifted.value(result, IOF.describes)
    assert lifted.value(result, IOF.isAbout) == sample
    assert (sample, OBO.BFO_0000196, quality) in lifted
    value = lifted.value(result, OBO.BFO_0000178)
    assert lifted.value(value, IOF.isMeasuredValueOfAtSomeTime) == quality
    assert float(lifted.value(value, IOF.hasSimpleExpressionValue)) == 58


def test_the_dfsp_stores_dla_energys_fuel_as_a_service(lifted):
    dla, dfsp = FUEL["activity/ZE0001"], FUEL["activity/ZA0001"]
    service = FUEL["activity/ZA0001/storage-service"]
    assert (service, RDF.type, IOF.LogisticsService) in lifted
    assert set(lifted.objects(service, OBO.BFO_0000117)) == {
        FUEL[f"tank/ZA0001/{t}/fuel/storage"] for t in ("T1", "T2", "T4")
    }
    assert (dfsp, IOF.agentIn, service) in lifted
    assert (lifted.value(dfsp, IOF.hasRole), RDF.type, IOF.LogisticsServiceProviderRole) in lifted
    for fuel in ("T1/fuel", "T1/fuel/AI-001", "T2/fuel", "T4/fuel"):
        assert lifted.value(FUEL[f"tank/ZA0001/{fuel}"], IOF.ownedBy) == dla


def test_dla_energy_sells_at_the_dfsp(lifted):
    dla, dfsp, unit = FUEL["activity/ZE0001"], FUEL["activity/ZB0002"], FUEL["activity/ZU0101"]
    supplying, buying = FUEL["sale/SA-001/supplying"], FUEL["sale/SA-001/buying"]
    assert {dla, dfsp} <= set(lifted.subjects(IOF.agentIn, supplying))
    assert (dfsp, IOF.actsOnBehalfOfAtSomeTime, dla) in lifted
    assert (FUEL["activity/ZE0001/supplier-role"], OBO.BFO_0000054, supplying) in lifted
    assert (unit, IOF.agentIn, buying) in lifted
    assert (FUEL["activity/ZB0002/site"], IOF.isSiteOf, supplying) in lifted
    assert lifted.value(FUEL["sale/SA-001/fuel"], IOF.ownedBy) == unit


def individuals(g):
    return {t for s, _, o in g for t in (s, o) if str(t).startswith(FUEL)}


def test_every_individual_has_one_label(lifted):
    for node in individuals(lifted):
        assert len(list(lifted.objects(node, RDFS.label))) == 1, node


def test_no_two_individuals_share_a_label(lifted):
    labels = [str(lifted.value(node, RDFS.label)) for node in individuals(lifted)]
    assert len(labels) == len(set(labels)), sorted(
        label for label in labels if labels.count(label) > 1
    )


def test_the_reasoner_places_every_material_entity_in_a_defined_class(lifted, reasoned):
    def labelled(cls):
        return {str(lifted.value(s, RDFS.label)) for s in members(reasoned, cls)}

    assert labelled(SCO.Sample) == {f"sample S-2026-00{n}" for n in ("30", "41", "57", "62")}
    assert labelled(IOF.MaterialComponent) == {"383 gal of FSII (DiEGME) injected on AI-001"}
    assert (
        len(members(reasoned, IOF.IndustrialInventory)) == 7
    )  # every tank's fuel, before and after
    assert len(members(reasoned, IOF.Shipment)) == 4
    assert labelled(IOF.MaterialProduct) >= {"fuel sold on SA-001"}
    material = members(lifted, OBO.BFO_0000040)
    defined = [SCO.Sample, IOF.MaterialComponent, IOF.IndustrialInventory, IOF.Shipment,
               IOF.MaterialProduct, IOF.Lot]  # fmt: skip
    assert all(any((m, RDF.type, cls) in reasoned for cls in defined) for m in material)


def test_the_refinery_produced_its_batches_and_shipped_them(lifted):
    refinery = FUEL["activity/ZR0001"]
    for batch, shipment in (("RB-101", "ZE0600-26-F-0101-01"), ("RB-102", "ZE0600-26-F-0102-01")):
        production, preparation = (
            FUEL[f"lot/{batch}/production"],
            FUEL[f"shipment/{shipment}/preparation"],
        )
        assert (refinery, IOF.agentIn, production) in lifted
        assert (production, IOF.hasOutput, FUEL[f"lot/{batch}"]) in lifted
        assert (refinery, IOF.agentIn, preparation) in lifted
        assert (FUEL["activity/ZR0001/site"], IOF.isSiteOf, preparation) in lifted
    assert (
        FUEL["activity/ZR0001/site/ship-from-role"],
        RDF.type,
        IOF.ShipFromLocationRole,
    ) in lifted
    assert (FUEL["activity/ZB0002/site/ship-to-role"], RDF.type, IOF.ShipToLocationRole) in lifted


def run(query_name, with_sco=False, **replace):
    store = Store()
    store.load((READING / "lifted.ttl").read_bytes(), format=RdfFormat.TURTLE)
    if with_sco:  # for the units' gallons per unit (ADR-0009)
        store.load(graph.EDIT_FILE.read_bytes(), format=RdfFormat.TURTLE)
    query = (READING / "queries" / f"{query_name}.rq").read_text()
    for old, new in replace.items():
        query = query.replace(old, new)
    return [tuple(v.value if v is not None else "" for v in row) for row in store.query(query)]


def test_fuel_can_be_traced_from_the_refinery_to_everything_it_went_into():
    rows = run("trace-refinery-to-dfsp")
    reached = {}
    for refinery, country, lot, _, _, portion, _ in rows:
        reached.setdefault((refinery, country, lot), set()).add(portion)
    assert reached[("Refinery R2", "South Korea", "lot RB-201")] == {
        "fuel shipped on ZE0600-26-F-0201-01",
        "fuel in tank T3 at ZB0002 after R-004",
        "fuel sold on SA-001",
    }
    texas = reached[("Refinery R1", "United States", "lot RB-101")]
    assert {"fuel in tank T1 at ZA0001 after AI-001", "fuel in tank T3 at ZB0002",
            "sample S-2026-0057", "fuel sold on SA-001"} <= texas  # fmt: skip
    # Dated events come in date order.
    dates = [r[3] for r in rows if r[2] == "lot RB-101" and r[3]]
    assert dates == sorted(dates)


def test_each_refinery_is_in_a_region_in_a_country(lifted):
    for refinery, region, country in (("ZR0001", "Texas", "United States"),
                                      ("ZR0002", "Ulsan", "South Korea")):  # fmt: skip
        region_node = lifted.value(FUEL[f"activity/{refinery}/site"], OBO.BFO_0000171)
        assert str(lifted.value(region_node, RDFS.label)) == f"{region}, {country}"
        country_node = lifted.value(region_node, OBO.BFO_0000171)
        assert str(lifted.value(country_node, RDFS.label)) == country


def test_the_refineries_behind_t3_are_in_texas_and_south_korea():
    found = {(fuel, lot, country) for fuel, lot, _, _, country in run("refineries-behind-a-tank")}
    before, after = "fuel in tank T3 at ZB0002", "fuel in tank T3 at ZB0002 after R-004"
    assert found == {
        (before, "lot RB-101", "United States"),
        (before, "lot RB-102", "United States"),
        (after, "lot RB-101", "United States"),
        (after, "lot RB-102", "United States"),
        (after, "lot RB-201", "South Korea"),
    }


def test_no_refinery_is_guessed_for_a_tank_with_no_recorded_delivery():
    assert not run("refineries-behind-a-tank", **{"tank T3 at ZB0002": "tank T2 at ZA0001"})


def test_the_reasoner_traces_what_is_drawn_after_mixing_and_nothing_before(reasoned):
    # sco:containsMaterialFrom is transitive, with output-of-input as a chain and drawn from below
    # it.
    def lots(node):
        found = reasoned.objects(FUEL[node], SCO.containsMaterialFrom)
        return {str(o).rsplit("/", 1)[-1] for o in found if str(o).startswith(FUEL["lot/"])}

    assert lots("sale/SA-001/fuel") == {"RB-101", "RB-102", "RB-201"}  # drawn Mar 20, after R-004
    assert lots("sample/S-2026-0057/material") == {"RB-101", "RB-102"}  # drawn Feb 18, before it
    assert lots("tank/ZA0001/T1/fuel") == {"RB-101"}  # before RB-102 arrived


# ---------------------------------------------------------------- Volumes and units (ADR-0009)

FR = Namespace("https://w3id.org/sco/source/fuel_records/")


def gallons(g, expression):
    return int(g.value(expression, IOF.hasSimpleExpressionValue))


def test_every_gallon_figure_is_in_gallons_of_a_volume_or_a_capacity(lifted):
    expressions = [e for e in lifted.subjects(SCO.hasUnit, None)]
    assert (
        len(expressions) == 36
    )  # 8 shipment, 14 receipt, 1 sale, 2 injection, 3 transfer, 4 sample, 4 tank
    for e in expressions:
        assert lifted.value(e, SCO.hasUnit) == SCO.gallon, e
        measured = lifted.value(e, IOF.isMeasuredValueOfAtSomeTime)
        rated = lifted.value(e, IOF.isValueExpressionOfAtSomeTime)
        assert (measured, RDF.type, SCO.Volume) in lifted or (
            rated,
            RDF.type,
            SCO.VolumetricCapacity,
        ) in lifted, e
        assert (None, OBO.BFO_0000178, e) in lifted, e  # part of the record that states it


def test_the_gallons_are_the_records_gallons(source, lifted):
    for receipt in source.subjects(RDF.type, FR.Receipt):
        for prop, figure in ((FR.netGallons, "net-volume"), (FR.grossGallons, "gross-volume"),
                             (FR.closingNetGallons, "closing-volume")):  # fmt: skip
            assert gallons(
                lifted, FUEL[f"receipt/{source.value(receipt, FR.receipt)}/{figure}"]
            ) == int(source.value(receipt, prop))


def test_the_receipt_variance_follows_from_the_gallons(source, lifted):
    for receipt in source.subjects(RDF.type, FR.Receipt):
        rid, shipment = source.value(receipt, FR.receipt), source.value(receipt, FR.shipment)
        shipped = gallons(
            lifted, FUEL[f"shipment/{source.value(shipment, FR.documentNumber)}/net-volume"]
        )
        received = gallons(lifted, FUEL[f"receipt/{rid}/net-volume"])
        # The records round the variance to two or three places.
        assert (
            abs((received - shipped) / shipped * 100 - float(source.value(receipt, FR.variancePct)))
            < 0.005
        ), rid


def test_t3_holds_698150_net_gallons_after_r004(lifted):
    volume = FUEL["tank/ZB0002/T3/fuel/R-004/volume"]
    assert {
        gallons(lifted, e) for e in lifted.subjects(IOF.isMeasuredValueOfAtSomeTime, volume)
    } == {698150}
    opening, received = (
        gallons(lifted, FUEL["receipt/R-004/opening-volume"]),
        gallons(lifted, FUEL["receipt/R-004/net-volume"]),
    )
    assert opening + received == 698150


def test_no_tank_holds_more_than_its_capacity(lifted):
    for tank in lifted.subjects(OBO.BFO_0000196, None):
        capacity = lifted.value(tank, OBO.BFO_0000196)
        if (capacity, RDF.type, SCO.VolumetricCapacity) not in lifted:
            continue
        rated = gallons(lifted, next(lifted.subjects(IOF.isValueExpressionOfAtSomeTime, capacity)))
        measured = lifted.subject_objects(IOF.isMeasuredValueOfAtSomeTime)
        held = [gallons(lifted, e) for e, v in measured if str(v).startswith(f"{tank}/fuel")]
        assert held and max(held) <= rated, tank


def test_a_sample_represents_the_fuel_it_was_drawn_from(lifted):
    sample = FUEL["sample/S-2026-0041/material"]
    fuel = FUEL["tank/ZA0001/T1/fuel/AI-001"]
    assert lifted.value(sample, SCO.represents) == fuel == lifted.value(sample, SCO.drawnFrom)
    represented = FUEL["sample/S-2026-0041/gallons-represented"]
    assert (
        lifted.value(represented, IOF.isMeasuredValueOfAtSomeTime)
        == FUEL["tank/ZA0001/T1/fuel/AI-001/volume"]
    )
    # The injection's fuel and additive gallons add up to what the sample represents.
    assert gallons(lifted, FUEL["additive-injection/AI-001/fuel-volume"]) + gallons(
        lifted, FUEL["additive-injection/AI-001/additive-volume"]
    ) == gallons(lifted, represented)


def test_the_fuel_sold_is_three_sevenths_korean(lifted):
    # GROUP_CONCAT joins the lots in no set order, so compare them as a set.
    rows = {
        input_: (float(share), int(gal), int(bbl), frozenset(lots.split(", ")))
        for _, input_, share, gal, bbl, lots in run("share-of-a-mixing", with_sco=True)
    }
    assert rows == {
        "fuel shipped on ZE0600-26-F-0201-01": (42.86, 8573, 204, {"lot RB-201"}),
        "fuel in tank T3 at ZB0002": (57.14, 11427, 272, {"lot RB-101", "lot RB-102"}),
    }


# ------------------------------------------------------------- The Protégé file (data/protege.py)

PROTEGE_HEADER = READING / "fuel-scro-aligned.header.ttl"


@pytest.fixture(scope="module")
def protege_file():
    return Graph().parse(protege.output(PROTEGE_HEADER))


def test_the_protege_file_is_up_to_date(protege_file):
    rebuilt = Graph().parse(
        data=protege.build(PROTEGE_HEADER).serialize(format="turtle"), format="turtle"
    )
    assert to_isomorphic(rebuilt) == to_isomorphic(protege_file), (
        "run `make lift-examples` and commit"
    )


def test_the_protege_file_declares_everything_it_uses(protege_file, lifted):
    kinds = (OWL.ObjectProperty, OWL.DatatypeProperty, OWL.AnnotationProperty)
    for prop in {
        p for p in protege_file.predicates() if str(p).startswith((str(IOF), str(OBO), str(SCO)))
    }:
        assert any((prop, RDF.type, k) in protege_file for k in kinds), prop
    for node in individuals(lifted):
        assert (node, RDF.type, OWL.NamedIndividual) in protege_file, node
    # The SCO terms the data uses travel with it, and so does sample, which rests on one of them.
    for term in (SCO.Volume, SCO.gallon, SCO.netBasis, SCO.drawnFrom, SCO.SampleRole, SCO.Sample):
        assert protege_file.value(term, RDFS.label), term


def test_the_catalog_resolves_the_import_to_the_pinned_release():
    import xml.etree.ElementTree as ET

    entries = {
        e.get("name"): e.get("uri") for e in ET.parse(READING / "catalog-v001.xml").getroot()
    }
    imported = {str(o) for o in Graph().parse(PROTEGE_HEADER).objects(None, OWL.imports)}
    assert imported <= set(entries)
    for uri in entries.values():
        assert (READING / uri).resolve().is_file(), uri
