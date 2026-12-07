"""Build the explorer: a static site that catalogs the repository and answers SPARQL in the browser.

Usage:
  uv run python -m sco.explorer [--out site]                       # make explorer

The site browses the bulk fuel study as a catalog (sco.catalog): the ontologies, the records, the
graphs we made from the records in SCRO's terms, and the competency questions. Queries run in the
visitor's tab, in Oxigraph compiled to WebAssembly, so nothing is served but files and it can live
on GitHub Pages.

  index.html, app.js, style.css   the page (explorer/)
  vendor/                         Oxigraph, YASGUI, marked, and Cytoscape, pinned by checksum
  data/repository.nq.gz           every graph and ontology, each a named graph
  catalog.json                    the assets, and the query console's examples

A question's queries are pinned with FROM to the graph that answers them: its asserted triples,
what a reasoner infers from them, and SCO's terms, which some queries use for units (ADR-0009).
Example queries (explorer/examples/*.rq) run over everything. In either, a file's comment opens
with the question and ends it at the first line ending in "?"; the rest says what it shows.

Serve it with `python -m http.server -d site`. Add `?check` to the address to run every question
and example in the browser and report how many rows each returned.
"""

import argparse
import json
import re
import shutil
import subprocess
from pathlib import Path

from rdflib import OWL, RDF, RDFS, XSD

from sco import catalog, fetching, graph, lift
from sco.namespaces import PREFIXES

PAGE_DIR = graph.ROOT / "explorer"
EXAMPLES_DIR = PAGE_DIR / "examples"
PAGE_FILES = ("index.html", "app.js", "style.css")
DATASET = "repository.nq.gz"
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
    "marked.min.js": (
        "marked@12.0.2/marked.min.js",
        "15fabce5b65898b32b03f5ed25e9f891a729ad4c0d6d877110a7744aa847a894",
    ),
    "cytoscape.min.js": (
        "cytoscape@3.30.2/dist/cytoscape.min.js",
        "83e8c54a6bec655bfd81df07df605649c268af69aeca67a5ea2da54ea42dac81",
    ),
}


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
    """The query console's examples, which run over every graph."""
    found = []
    for path in sorted(EXAMPLES_DIR.glob("*.rq")):
        title, note, query = parse(path)
        found.append({"id": path.stem, "title": title, "note": note, "query": query})
    return found


def pin_queries(assets: dict) -> None:
    """Pin each question's queries to the graph that answers them, with its inferences and SCO."""
    for asset in assets.values():
        for q in asset.get("queries", []):
            m = assets[q["graph"]]
            body = parse(graph.ROOT / q["path"])[2]
            q["query"] = pinned(body, m["graph"], m["inferredGraph"], catalog.SCO_GRAPH)


def prefixes() -> dict:
    """The prefixes the pages and the console shorten IRIs with, longest namespace first, so that
    fuel_records: wins over sco:, whose namespace contains it."""
    known = {"rdf": str(RDF), "rdfs": str(RDFS), "owl": str(OWL), "xsd": str(XSD)}
    known |= {prefix: str(namespace) for prefix, namespace in PREFIXES.items()}
    return dict(sorted(known.items(), key=lambda kv: -len(kv[1])))


def version() -> str:
    """The commit the site was built from, as the page shows it."""
    sha = subprocess.run(
        ["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=graph.ROOT
    ).stdout.strip()
    return f"commit {sha}" if sha else "a local build"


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
    # The site also holds the research notebook, in notebook/, so clear only the explorer's files.
    out.mkdir(parents=True, exist_ok=True)
    for stale in (*PAGE_FILES, "catalog.json", "manifest.json"):
        (out / stale).unlink(missing_ok=True)
    for stale in (out / "vendor", out / "data"):
        shutil.rmtree(stale, ignore_errors=True)
    for name in PAGE_FILES:
        shutil.copy(PAGE_DIR / name, out / name)
    vendor(out / "vendor")

    assets, data = catalog.build()
    pin_queries(assets)
    quads = sorted(set(data.serialize(format="nquads").splitlines()) - {""})
    lift.write_triples(out / "data" / DATASET, quads)
    site = {
        "built": version(),
        "dataset": DATASET,
        "assets": assets,
        "examples": examples(),
        "prefixes": prefixes(),
    }
    (out / "catalog.json").write_text(json.dumps(site, separators=(",", ":")))
    print(f"  {len(assets)} assets, {len(site['examples'])} examples")
    print(f"Wrote {out} ({site['built']}). Serve it: python -m http.server -d {out}")


if __name__ == "__main__":
    main()
