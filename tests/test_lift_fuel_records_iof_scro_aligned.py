"""The aligned SCRO reading of the fuel records: the SCRO reading with BFO and SCRO design-pattern fixes."""

import pytest
from rdflib import RDF, Graph, Namespace
from rdflib.compare import to_isomorphic

from data import lift
from sco import graph, iof_stack
from sco.namespaces import DATA, IOF, OBO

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


def members(g, cls):
    return {s for s in g.subjects(RDF.type, cls) if str(s).startswith(FUEL)}


def test_lifted_is_up_to_date_with_the_rules(source, lifted):
    rebuilt = graph.construct(source, READING)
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
    assert all(str(s).startswith(FUEL) for s in lifted.subjects())


def test_only_lot_and_lot_identifier_are_asserted_of_what_scro_defines(lifted):
    # ADR-0007: the one exception to asserting no defined class.
    assert len(members(lifted, IOF.Lot)) == 3 and len(members(lifted, IOF.LotIdentifier)) == 3
    others = [IOF.Sublot, IOF.Shipment, IOF.TraceableResourceUnit, IOF.Classifier,
              IOF.IndustrialInventory, IOF.MaterialProduct, IOF.Container, IOF.Supplier, IOF.Buyer,
              IOF.Customer, IOF.MeasurementInformationContentEntity]  # fmt: skip
    assert not any(members(lifted, cls) for cls in others)


def test_nothing_is_classified_by_two_grades(lifted):
    classified = list(lifted.subject_objects(IOF.classifies))
    for target in {t for _, t in classified}:
        assert len({g for g, t in classified if t == target}) == 1, target


def test_an_injection_makes_new_fuel(lifted):
    injecting = FUEL["additive-injection/AI-001/injecting"]
    before, after = FUEL["tank/ZA0001/T1/fuel"], FUEL["tank/ZA0001/T1/fuel/AI-001"]
    assert set(lifted.objects(injecting, IOF.hasInput)) == {
        before, FUEL["additive-injection/AI-001/additive"]
    }
    assert set(lifted.objects(injecting, IOF.hasOutput)) == {after}
    # Records before the injection are about the fuel before; records after it, the new fuel.
    assert set(lifted.subjects(OBO.BFO_0000176, before)) == {
        FUEL["shipment/ZE0600-26-F-0101-01/fuel"], FUEL["shipment/ZE0600-26-F-0102-01/fuel"]
    }
    assert set(lifted.subjects(OBO.BFO_0000176, after)) == {
        FUEL["shipment/ZA00016046J801/fuel"], FUEL["sample/S-2026-0041/material"]
    }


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
