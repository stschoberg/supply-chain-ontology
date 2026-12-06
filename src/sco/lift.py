"""Lift a data release's tables into RDF graphs: one per source, then one per model.

Usage:
  uv run python -m sco.lift [--tables data/dist] [--out data/graph]   # make lift
  uv run python -m sco.lift --examples                                # make graphs
  uv run python -m sco.lift --schemas                                 # make lift-schemas

The two layers of ADR-0005. Each graph is written as a pair:

  <name>.schema.ttl   its classes and properties, with no instance data
  <name>.nt.gz        the schema plus all the instance data: the one file to load and query

1. Source graphs, one per source: the tables in the source's own terms, written by running the
   YARRRML mappings in data/sources/<source>/ (`<table>.yml`) over the release's CSV files with
   Morph-KGC. The schema is that directory's `schema.ttl`. This layer is data: what was recorded.
2. Model graphs, one per model in MODELS: every source's graph mapped into that model's terms by
   the SPARQL CONSTRUCT rules of a study's reading, such as
   studies/dod-procurement/scro/<source>/.
   This layer is a study: what an ontology makes of the data. The schema is the model's own
   ontology. A model graph says things about the same nodes as the source graphs, so the two can
   be loaded together. An experimental model's graph is named `<model>.experimental.nt.gz`.

A release build (`sco.release`) does all of this on its own tables and ships the results.

`--tables` is any directory holding a release's files: data/dist/ after `make dist`, or a downloaded
release. `--examples` instead rebuilds each mapping's committed `example/graph.ttl` from its
`example/source.nt`, and each study source's `source.nt` and readings (ADR-0006). `--schemas`
rebuilds data/schemas/, after a model's ontology changes.

Morph-KGC runs as a pinned tool in its own environment (`uv run --no-project`), as ROBOT does:
its dependency pins conflict with this project's.

Output is sorted N-Triples, gzipped without a timestamp, so the same tables always give the same
bytes.
"""

import argparse
import csv
import gzip
import shutil
import subprocess
import tempfile
from functools import cache
from pathlib import Path

from rdflib import OWL, RDF, RDFS, Graph, Literal, Namespace, URIRef
from rdflib.compare import to_canonical_graph

from sco import fetching, graph
from sco.namespaces import DATA, DLMS_SYNTH, FUEL_RECORDS, PREFIXES, USAS

MORPH_KGC = "morph-kgc==2.10.0"
# Layer 1 of every source, released or not: its mappings and schema, and a study source's tables.
SOURCES_DIR = graph.ROOT / "data" / "sources"
SCHEMAS_DIR = graph.ROOT / "data" / "schemas"
TABLES_DIR = graph.ROOT / "data" / "dist"
GRAPH_DIR = graph.ROOT / "data" / "graph"
PROV = Namespace("http://www.w3.org/ns/prov#")
# Per source: each mapped table and the class its rows are lifted to. There is one mapping file per
# table, named after it.
ROW_CLASSES = {
    "usaspending": {"stg_usaspending__awards": USAS.Award, "entities": USAS.Entity},
    "dlms_synth": {
        "dlms_synth__activities": DLMS_SYNTH.Activity,
        "dlms_synth__due_ins": DLMS_SYNTH.DueIn,
        "dlms_synth__shipment_notices": DLMS_SYNTH.ShipmentNotice,
        "dlms_synth__acceptance_reports": DLMS_SYNTH.AcceptanceReport,
        "dlms_synth__receipts": DLMS_SYNTH.Receipt,
        "dlms_synth__discrepancy_reports": DLMS_SYNTH.DiscrepancyReport,
        "dlms_synth__requisitions": DLMS_SYNTH.Requisition,
        "dlms_synth__release_orders": DLMS_SYNTH.ReleaseOrder,
        "dlms_synth__issues": DLMS_SYNTH.Issue,
    },
}
SOURCE_LABELS = {
    "usaspending": "USAspending.gov contract awards, in the source's own terms",
    "dlms_synth": "SYNTHETIC DoD logistics records, invented for the USAspending awards",
}
# Sources generated from other sources, whose graphs theirs point into.
DERIVED_FROM = {"dlms_synth": ["usaspending"]}
# Study sources: hand-written tables in data/sources/<source>/tables/, never released (ADR-0006).
# Each is read by one study: each folder of rules in its study folder (ADR-0006's readings).
STUDY_READINGS = {"fuel_records": graph.ROOT / "studies" / "bulk-fuel"}
STUDY_ROW_CLASSES = {
    "fuel_records": {
        "activities": FUEL_RECORDS.Activity,
        "tanks": FUEL_RECORDS.Tank,
        "appointments": FUEL_RECORDS.Appointment,
        "account_transfers": FUEL_RECORDS.AccountTransferEntry,
        "certificates": FUEL_RECORDS.Certificate,
        "certificate_sources": FUEL_RECORDS.CertificateSource,
        "shipments": FUEL_RECORDS.Shipment,
        "receipts": FUEL_RECORDS.Receipt,
        "ledger_transactions": FUEL_RECORDS.LedgerEntry,
        "additive_injections": FUEL_RECORDS.AdditiveInjection,
        "grade_changes": FUEL_RECORDS.GradeChange,
        "samples": FUEL_RECORDS.Sample,
        "test_results": FUEL_RECORDS.TestResult,
        "sales": FUEL_RECORDS.Sale,
    },
}
# The models sources are mapped into. `schema` is the model's ontology as one file. An experimental
# model's rules are incomplete and will change; its graph says so in its file name, so nobody
# mistakes one in a release for settled data.
MODELS = {
    "iof-scro": {
        "label": "Every source in the terms of IOF Core and its Supply Chain Reference Ontology",
        "schema": graph.EXTERNAL_DIR / "iof" / "build" / "iof-reasoned.ttl",
        # The DoD procurement study's mappings into SCRO, one folder per source it covers.
        "mappings": graph.ROOT / "studies" / "dod-procurement" / "scro",
        "experimental": True,
    },
}


def run_mappings(mappings: list[Path], tables: Path) -> list[str]:
    """Run Morph-KGC from `tables`, where the mappings' sources are, and return sorted triples."""
    with tempfile.TemporaryDirectory() as tmp:
        config, output = Path(tmp) / "config.ini", Path(tmp) / "graph.nt"
        config.write_text(
            f"[CONFIGURATION]\noutput_file: {output}\nlogging_level: WARNING\n"
            f"[DataSource]\nmappings: {','.join(str(m) for m in mappings)}\n"
        )
        subprocess.run(
            ["uv", "run", "--no-project", "--python", "3.12", "--with", MORPH_KGC,
             "python", "-m", "morph_kgc", str(config)],
            cwd=tables,
            check=True,
        )  # fmt: skip
        return sorted(set(output.read_text().splitlines()))


def check_rows(table: str, row_class: str, triples: list[str], tables: Path) -> None:
    """Every row became a node, and no node was made that isn't a row (a dangling foreign key)."""
    with (tables / f"{table}.csv").open(newline="") as fh:
        rows = sum(1 for _ in csv.reader(fh)) - 1
    typed = f"<{RDF.type}> <{row_class}> ."
    lifted = sum(1 for t in triples if t.endswith(typed))
    if lifted != rows:
        raise SystemExit(f"error: {table} has {rows:,} rows but {lifted:,} were lifted")


def write_triples(path: Path, triples: list[str]) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    # No file name or mtime in the gzip header: the same triples always produce the same file.
    with path.open("wb") as fh, gzip.GzipFile(filename="", fileobj=fh, mode="wb", mtime=0) as gz:
        gz.write(("\n".join(triples) + "\n").encode())
    print(f"  {path.name:32} {len(triples):>9,} triples {path.stat().st_size / 1e6:8.2f} MB")
    return path


def graph_iri(name: str) -> str:
    """A graph's own name, as an N-Triples term."""
    return f"<{DATA}graph/{name}>"


def hydrate(name: str, label: str, version: str, schema: list[str], instances: list[str],
            derived_from: list[str]) -> list[str]:  # fmt: skip
    """A graph's schema and instance triples under one header naming the graph and its release.

    The schema's own ontology header is replaced by the graph's, which points back to it, so OWL
    tools find a single ontology in the file.
    """
    typed = f" <{RDF.type}> <{OWL.Ontology}> ."
    ontologies = [line.removesuffix(typed) for line in schema if line.endswith(typed)]
    schema = [line for line in schema if not line.startswith(tuple(f"{o} " for o in ontologies))]
    iri = graph_iri(name)
    header = [
        f"{iri} <{RDF.type}> <{OWL.Ontology}> .",
        f"{iri} <{RDFS.label}> {Literal(label, lang='en').n3()} .",
        f"{iri} <{OWL.versionInfo}> {Literal(version).n3()} .",
        *(f"{iri} <{PROV.wasDerivedFrom}> {origin} ." for origin in [*derived_from, *ontologies]),
    ]
    return sorted({*header, *schema, *instances})


def lift(source: str, tables: Path, out: Path, version: str = "unreleased") -> Path:
    """Layer 1: a release's tables as a graph in the source's own terms, with its schema."""
    row_classes = ROW_CLASSES[source]
    triples = run_mappings([source_dir(source) / f"{t}.yml" for t in row_classes], tables)
    for table, row_class in row_classes.items():
        check_rows(table, row_class, triples, tables)
    out.mkdir(parents=True, exist_ok=True)
    schema_file = source_dir(source) / "schema.ttl"
    shutil.copy(schema_file, out / f"{source}.schema.ttl")
    schema = Graph().parse(schema_file).serialize(format="nt").splitlines()
    origins = [graph_iri(origin) for origin in DERIVED_FROM.get(source, [])]
    hydrated = hydrate(source, SOURCE_LABELS[source], version, schema, triples, origins)
    return write_triples(out / f"{source}.nt.gz", hydrated)


def schema_stamp(model: str) -> str:
    """First line of data/schemas/<model>.nt: which ontology file it was built from."""
    schema = MODELS[model]["schema"]
    return f"# sha256 of {schema.relative_to(graph.ROOT)}: {fetching.sha256(schema)}"


def build_schemas() -> None:
    """Rewrite data/schemas/<model>.nt: each model's ontology as N-Triples with stable names for
    its unnamed nodes, so graphs that include it are the same bytes every time. Naming them takes
    most of a minute, which is why the result is committed and not redone on every lift."""
    for model, config in MODELS.items():
        canonical = to_canonical_graph(Graph().parse(config["schema"]))
        triples = sorted(set(canonical.serialize(format="nt").splitlines()) - {""})
        path = SCHEMAS_DIR / f"{model}.nt"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("\n".join([schema_stamp(model), *triples]) + "\n")
        print(f"  {path.relative_to(graph.ROOT)}: {len(triples):,} triples")


def model_schema(model: str) -> list[str]:
    path = SCHEMAS_DIR / f"{model}.nt"
    stamp, *triples = path.read_text().splitlines()
    if stamp != schema_stamp(model):
        raise SystemExit(
            f"error: {path.relative_to(graph.ROOT)} is out of date with the model's ontology; "
            "run 'make lift-schemas' and commit"
        )
    return triples


def mapping_dir(source: str, model: str) -> Path:
    """One source's mapping into one model's terms: its README, rules/, and example/, in the study
    the model is built from."""
    return MODELS[model]["mappings"] / source


def rules(source: str, model: str) -> Path:
    """The SPARQL CONSTRUCT rules that map one source into one model's terms."""
    return mapping_dir(source, model) / "rules"


def sources_of(model: str) -> list[str]:
    """The sources that have rules into a model, and so appear in its graph."""
    return [source for source in ROW_CLASSES if any(rules(source, model).glob("*.rq"))]


def lift_models(source_graphs: dict[str, Path], out: Path, version: str = "unreleased") -> dict:
    """Layer 2: one graph per model, holding every source that has rules for it, with the model's
    schema. Returns {model: file}."""
    paths = {}
    for model, config in MODELS.items():
        sources = [source for source in sources_of(model) if source in source_graphs]
        if not sources:
            continue
        instances = set()
        for source in sources:
            data = gzip.decompress(source_graphs[source].read_bytes())
            instances.update(graph.construct_triples(data, rules(source, model)))
        out.mkdir(parents=True, exist_ok=True)
        shutil.copy(config["schema"], out / f"{model}.schema.ttl")
        hydrated = hydrate(
            model, config["label"], version, model_schema(model), sorted(instances),
            [graph_iri(source) for source in sources],
        )  # fmt: skip
        name = f"{model}.experimental" if config["experimental"] else model
        paths[model] = write_triples(out / f"{name}.nt.gz", hydrated)
    return paths


def source_dir(source: str) -> Path:
    """A source's layer 1: its table mappings and schema, and for a study source its tables and
    source.nt."""
    return SOURCES_DIR / source


def lift_study(source: str) -> list[str]:
    """Layer 1 for a study source: its hand-written tables in its own terms, as sorted N-Triples."""
    tables = source_dir(source) / "tables"
    row_classes = STUDY_ROW_CLASSES[source]
    triples = run_mappings([source_dir(source) / f"{t}.yml" for t in row_classes], tables)
    for table, row_class in row_classes.items():
        check_rows(table, row_class, triples, tables)
    return triples


# What a mapping's output declares about the terms it uses, so OWL tools read it as written.
DECLARATIONS = (
    OWL.Ontology,
    OWL.Class,
    OWL.ObjectProperty,
    OWL.DatatypeProperty,
    OWL.AnnotationProperty,
)


@cache
def schema_graph(model: str) -> Graph:
    return Graph().parse(MODELS[model]["schema"])


@cache
def sco_graph() -> Graph:
    """SCO's own terms, which a reading may use beside the model's (ADR-0008)."""
    return Graph().parse(graph.EDIT_FILE)


def declared(g: Graph, iri: str, model: str = "iof-scro") -> Graph:
    """A mapping's output as an OWL ontology that OWL tools read as written: a header importing the
    model's ontology (and SCO's, if it uses SCO terms), a declaration for each class and property it
    uses, and each node it names as an individual.

    An OWL parser reads an undeclared property as an annotation, which a reasoner ignores, so
    without these HermiT infers nothing through the properties the rules write.
    """
    schema, sco = schema_graph(model), sco_graph()
    out = Graph()
    out += g
    ontology = URIRef(iri)
    out.add((ontology, RDF.type, OWL.Ontology))
    for imported in schema.objects(None, OWL.versionIRI):
        out.add((ontology, OWL.imports, imported))
    uses_sco = False
    for term in set(g.predicates()) | set(g.objects(None, RDF.type)):
        for kind in DECLARATIONS[1:]:
            if (term, RDF.type, kind) in schema:
                out.add((term, RDF.type, kind))
            elif (term, RDF.type, kind) in sco:
                out.add((term, RDF.type, kind))
                uses_sco = True
    if uses_sco:
        for imported in sco.subjects(RDF.type, OWL.Ontology):
            out.add((ontology, OWL.imports, imported))
    for node in set(g.subjects()) | set(g.objects()):
        if isinstance(node, URIRef) and node.startswith(DATA):
            out.add((node, RDF.type, OWL.NamedIndividual))
    return out


def declarations(g: Graph) -> set:
    """The terms `declared` adds a header or declaration for, as opposed to the records."""
    return {s for kind in DECLARATIONS for s in g.subjects(RDF.type, kind)}


def records(g: Graph) -> Graph:
    """What `declared` was given: the graph without its header and declarations."""
    declared_terms = declarations(g)
    out = Graph()
    for s, p, o in g:
        if s not in declared_terms and (p, o) != (RDF.type, OWL.NamedIndividual):
            out.add((s, p, o))
    return out


def build_reading(source: str, reading: Path) -> Graph:
    """A study source's reading (ADR-0006): its rules run over the source's committed source.nt."""
    built = graph.construct(Graph().parse(source_dir(source) / "source.nt"), reading / "rules")
    return declared(built, DATA[f"study/{source}/{reading.name}"])


def build_example(source: str, model: str) -> Graph:
    """A mapping's example: its rules run over the example's source.nt."""
    example = mapping_dir(source, model) / "example"
    built = graph.construct(Graph().parse(example / "source.nt"), rules(source, model))
    return declared(built, DATA[f"example/{source}/{model}"], model)


def readings(source: str) -> list[Path]:
    """A study source's readings (ADR-0006): each mapping folder, with its rules/, in its study."""
    return sorted({rule.parent.parent for rule in STUDY_READINGS[source].glob("*/rules/*.rq")})


def write_turtle(g: Graph, path: Path) -> None:
    for prefix, namespace in PREFIXES.items():
        g.bind(prefix, namespace)
    g.serialize(path, format="turtle")
    print(f"  {path.relative_to(graph.ROOT)}: {len(g):,} triples")


def build_examples() -> None:
    """Rewrite each study source's source.nt and readings, and each mapping's example/graph.ttl."""
    for source in sorted(STUDY_ROW_CLASSES):
        path = source_dir(source) / "source.nt"
        path.write_text("\n".join(lift_study(source)) + "\n")
        print(f"  {path.relative_to(graph.ROOT)}: {path.read_text().count(chr(10)):,} triples")
        for reading in readings(source):
            write_turtle(build_reading(source, reading), reading / "graph.ttl")
    for source in sorted(ROW_CLASSES):
        for model in MODELS:
            example = mapping_dir(source, model) / "example"
            if example.exists():
                write_turtle(build_example(source, model), example / "graph.ttl")


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--tables", default=str(TABLES_DIR), help="directory of a release's files")
    parser.add_argument("--out", default=str(GRAPH_DIR))
    parser.add_argument("--examples", action="store_true", help="rebuild the committed examples")
    parser.add_argument("--schemas", action="store_true", help="rebuild data/schemas/")
    args = parser.parse_args(argv)
    if args.examples or args.schemas:
        build_examples() if args.examples else build_schemas()
        return
    tables, out = Path(args.tables).resolve(), Path(args.out).resolve()
    if not any(tables.glob("*.csv")):
        raise SystemExit(f"error: no tables in {tables}; run 'make dist' or download a release")
    lift_models({source: lift(source, tables, out) for source in sorted(ROW_CLASSES)}, out)


if __name__ == "__main__":
    main()
