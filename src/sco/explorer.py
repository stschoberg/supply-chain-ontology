"""Assemble the data explorer: a static page that answers SPARQL over the fuel study in the browser.

Usage:
  uv run python -m sco.explorer [--out site]

The page (index.html) runs Oxigraph, a SPARQL engine compiled to WebAssembly, in the visitor's tab,
with YASGUI's editor and results table. Nothing is served but files, so it can live on GitHub Pages.
This script puts everything the page needs in one directory:

  index.html       the page
  vendor/          Oxigraph and YASGUI, pinned by version and checksum
  data/            the study as one N-Quads file
  manifest.json    the dataset's graphs, and the example queries

The dataset is the fuel study (ADR-0006), built from what is committed, so the page needs no
release. It is one file, and a query runs over all of it unless it says otherwise, but each part
keeps its own named graph: the records in their own terms, one graph per reading, and the IOF
ontology. The readings name the same records with the same IRIs, so a query that compares them
says which is which with GRAPH. A reading's graph holds its graph.ttl and everything OWL 2 RL
infers about the records with the IOF ontology, such as which fuel is a shipment.

Examples come from two places. The queries in examples/<NN-slug>.rq run over the whole dataset.
Each reading's competency questions (`cq/CQ-NNN.rq`) are examples too, pinned to that reading's
graph with FROM. In either place, a file's comment opens with the question and ends it at the first
line ending in "?"; the rest of the comment says what the answer shows.

Serve the result with `python -m http.server -d site` and open it. Add `?check` to the address to
run every example and report how many rows each returned.
"""

import argparse
import json
import re
import shutil
import subprocess
from pathlib import Path

from rdflib import OWL, RDF, RDFS, BNode, Dataset, Graph, Literal, URIRef

from sco import fetching, graph, iof_stack, lift
from sco.namespaces import DATA, PREFIXES

PAGE_DIR = graph.ROOT / "explorer"
EXAMPLES_DIR = PAGE_DIR / "examples"
STUDY = "fuel_records"
RECORDS_DIR = lift.source_dir(STUDY)
DATASET = "fuel-study.nq.gz"
CDN = "https://cdn.jsdelivr.net/npm"
# file in vendor/ -> (package path on the CDN, sha256)
VENDOR = {
    "web.js": (
        "oxigraph@0.5.11/web.js",
        "2fcfdcadc79c9146cee98028a273aebc93df3282eb0299c248595bc529deca41",
    ),
    "web_bg.wasm": (
        "oxigraph@0.5.11/web_bg.wasm",
        "b95b15accb6b789667b8d8b0b8f139d5de588e572499672ff37ce9ba01c4a428",
    ),
    "yasgui.min.js": (
        "@zazuko/yasgui@4.6.2/build/yasgui.min.js",
        "55034eaac74c55f55fbd1eeed008ae38a79053651cbed2b453f1fcfd895a4b75",
    ),
    "yasgui.min.css": (
        "@zazuko/yasgui@4.6.2/build/yasgui.min.css",
        "085b94556b97f9928981bdedb6848fd11ad4d8d950e821f0d698c58ca538fc55",
    ),
}
RECORDS, IOF, SCO = "records", "iof", "sco"
# How the page names each graph for a visitor, who won't know what a reading is.
# A reading not listed here is named by its README's heading.
NAMES = {
    RECORDS: (
        "The records, as written",
        "The invented DoD fuel records: one class per table, one property per column.",
    ),
    "scro-as-is": (
        "In SCRO, as is",
        "The records mapped into IOF Core and SCRO using only what SCRO gives, plus what a "
        "reasoner infers. Where SCRO leaves a choice open, the simplest choice.",
    ),
    "scro-with-fixes": (
        "In SCRO, with modeling fixes",
        "The same records and terms, with BFO and SCRO design patterns applied where they help: "
        "lots asserted, new fuel after an injection, states for a regrade.",
    ),
    SCO: (
        "SCO, our ontology",
        "Our own BFO-aligned ontology. The fixes mapping uses a few of its terms: sample, volume, "
        "and units such as the barrel.",
    ),
    IOF: (
        "The IOF ontology",
        "IOF Core and SCRO, release 202603, with BFO 2020: the classes and properties the mappings "
        "use, with their definitions.",
    ),
}


def named(graph_id: str, readme: Path | None = None) -> tuple[str, str]:
    if graph_id in NAMES:
        return NAMES[graph_id]
    return readme.read_text().splitlines()[0].removeprefix("# ").strip(), ""


def graphs() -> list[dict]:
    """The dataset's named graphs: the records, each mapping, and the ontologies they use."""
    found = [{"id": RECORDS, "path": RECORDS_DIR}]
    found += [{"id": reading.name, "path": reading} for reading in lift.readings(STUDY)]
    found.append({"id": IOF, "path": iof_stack.IOF_DIR})
    found.append({"id": SCO, "path": graph.ONTOLOGY_DIR})
    for g in found:
        g["label"], g["description"] = named(g["id"], g["path"] / "README.md")
        g["iri"] = str(DATA[f"study/{STUDY}/{g['id']}"])
        g["link"] = str(g.pop("path").relative_to(graph.ROOT))
    return found


def parse(path: Path) -> tuple[str, str, str]:
    """A query file's question (its comment up to the line ending in "?"), its note (the rest of the
    comment), and the query."""
    comments, _, query = path.read_text().partition("\n\n")
    lines = [line.removeprefix("#").strip() for line in comments.splitlines()]
    ends = next((i for i, line in enumerate(lines) if line.endswith("?")), 0)
    title = " ".join(lines[: ends + 1])
    return title, " ".join(line for line in lines[ends + 1 :] if line), query.strip() + "\n"


def pinned(query: str, *iris: str) -> str:
    """A query that reads only the named graphs given: FROM each, before the WHERE."""
    froms = "".join(f"FROM <{iri}>\n" for iri in iris)
    pinned_query, count = re.subn(r"^WHERE\b", f"{froms}WHERE", query, count=1, flags=re.M)
    if not count:
        raise SystemExit("error: a competency question needs its WHERE at the start of a line")
    return pinned_query


def examples() -> list[dict]:
    """The example queries, grouped as the page lists them."""
    found = []
    for path in sorted(EXAMPLES_DIR.glob("*.rq")):
        title, note, query = parse(path)
        found.append(
            {"id": path.stem, "group": "Explore", "title": title, "note": note, "query": query}
        )
    # Each mapping's queries for the study's questions, <mapping>/queries/CQ-NNN.rq. Each runs over
    # its mapping, with SCO for the units some use (ADR-0009).
    sco_iri = next(g["iri"] for g in graphs() if g["id"] == SCO)
    for g in graphs():
        for path in sorted((graph.ROOT / g["link"] / "queries").glob("CQ-*.rq")):
            title, note, query = parse(path)
            found.append(
                {
                    "id": f"{g['id']}/{path.stem}",
                    "group": f"Competency questions ({g['label']})",
                    "title": title,
                    "note": note,
                    "query": pinned(query, g["iri"], sco_iri),
                }
            )
    return found


def content(g: dict, stack: Graph) -> Graph:
    """What one named graph holds, before its header."""
    if g["id"] == RECORDS:
        return Graph().parse(RECORDS_DIR / "source.nt").parse(RECORDS_DIR / "schema.ttl")
    if g["id"] == IOF:
        return stack
    if g["id"] == SCO:
        return Graph().parse(graph.EDIT_FILE)
    lifted = Graph().parse(graph.ROOT / g["link"] / "graph.ttl")
    # What OWL 2 RL infers about the records. Reflexive sameAs and owl:Thing hold of everything, and
    # membership in an anonymous class expression of the ontology names nothing a query can use.
    inferred = graph.reason(stack + lifted)
    out = Graph()
    for s, p, o in inferred:
        if (
            str(s).startswith(DATA)
            and p != OWL.sameAs
            and o != OWL.Thing
            and not isinstance(o, BNode)
        ):
            out.add((s, p, o))
    return out


def dataset(built: str, stack: Graph) -> Dataset:
    """The study as the page loads it: each part in a named graph that names itself."""
    out = Dataset()
    for g in graphs():
        iri = URIRef(g["iri"])
        named = out.graph(iri)
        named += content(g, stack)
        named.add((iri, RDF.type, OWL.Ontology))
        named.add((iri, RDFS.label, Literal(g["label"], lang="en")))
        named.add((iri, OWL.versionInfo, Literal(built)))
    return out


def version() -> str:
    """The commit the page was built from, as the page shows it."""
    sha = subprocess.run(
        ["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=graph.ROOT
    ).stdout.strip()
    return f"commit {sha}" if sha else "a local build"


def manifest(built: str) -> dict:
    return {
        "built": built,
        "dataset": DATASET,
        "graphs": graphs(),
        "examples": examples(),
        "prefixes": {prefix: str(namespace) for prefix, namespace in PREFIXES.items()},
    }


def vendor(out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    for name, (package_path, expected) in VENDOR.items():
        fetching.download(f"{CDN}/{package_path}", out / name)
        if (actual := fetching.sha256(out / name)) != expected:
            raise SystemExit(f"error: {package_path} has sha256 {actual}, expected {expected}")


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", default=str(graph.ROOT / "site"))
    args = parser.parse_args(argv)
    out = Path(args.out).resolve()
    # The site also holds the research notebook, in notebook/, so clear only the page's own files.
    out.mkdir(parents=True, exist_ok=True)
    for stale in (out / "index.html", out / "manifest.json"):
        stale.unlink(missing_ok=True)
    for stale in (out / "vendor", out / "data"):
        shutil.rmtree(stale, ignore_errors=True)

    shutil.copy(PAGE_DIR / "index.html", out / "index.html")
    vendor(out / "vendor")
    built = version()
    stack = Graph().parse(iof_stack.BUILD / "iof-reasoned.ttl")
    quads = sorted(set(dataset(built, stack).serialize(format="nquads").splitlines()) - {""})
    lift.write_triples(out / "data" / DATASET, quads)
    page = manifest(built)
    (out / "manifest.json").write_text(json.dumps(page, indent=1) + "\n")
    print(f"  {len(page['examples'])} examples over {[g['id'] for g in page['graphs']]}")
    print(f"Wrote {out} ({built}). Serve it: python -m http.server -d {out}")


if __name__ == "__main__":
    main()
