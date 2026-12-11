"""Load and query sourced human-belief entries and their relationships."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import sqlite3

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "source-library/sources.json"
ENTITY_TYPES = set("""religion denomination scripture passage deity myth legend superstition
ritual symbol sacred-place historical-person philosophical-concept supernatural-entity
religious-institution calendar festival sacred-object language source architecture
sociological-concept psychological-concept legal-concept esoteric-tradition mythological-concept civilization community tradition period site inscription artifact motif practice landscape oral-tradition script specialist political-institution""".split())
RELATIONS = {"originated-from", "influenced-by", "associated-with", "appears-in",
             "interpreted-as", "symbolizes", "contradicts", "derived-from", "shares-motif-with",
             "historically-preceded", "belongs-to", "practised-by", "celebrated-on",
             "located-in", "alternative-interpretation-of", "worshipped-by", "documented-at", "documented-during",
             "interacted-with", "syncretized-with", "reconstructed-from", "archaeologically-associated-with", "succeeded"}
CONTEXT = {"primary-narrative", "historical-attestation", "scholarly-interpretation",
           "community-description", "comparative-analysis", "documented-folklore", "archaeology",
           "inscription", "primary-text", "oral-tradition", "colonial-account", "later-account",
           "disputed-interpretation", "speculative-hypothesis", "modern-reconstruction"}
EDGE_CLASSES = {"explicit-in-source", "documented-historical-influence", "conceptual-similarity",
                "speculative-comparison", "scholarly-interpretation"}
DATASETS = """mythology folklore superstition supernatural-entities sacred-symbolism
ritual-anthropology sacred-places religious-architecture religious-calendars religious-philosophy
sociology-of-religion psychology-of-religion modern-religious-movements sacred-languages
esoteric-traditions religious-law source-library""".split()


REGIONAL_ROOTS = ("ancient-religions", "indigenous-religions", "regional-religions")
PHASE_III_DATASETS = ("prehistoric-religion", "historical-religious-movements",
                      "comparative-cosmology", "comparative-pantheons", "historical-religious-institutions",
                      "religious-timelines", "sacred-geography", "archaeological-evidence")


def dataset_paths():
    for name in (*DATASETS, *PHASE_III_DATASETS):
        path = ROOT / name / "entries.jsonl"
        if path.is_file():
            yield name, path
    for root in REGIONAL_ROOTS:
        for path in sorted((ROOT / root).glob("*/entries.jsonl")):
            yield path.parent.relative_to(ROOT).as_posix(), path


def read_lines(path):
    with path.open(encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def inputs():
    sources = json.loads(SOURCE.read_bytes())
    for name, path in dataset_paths():
        yield name, path, read_lines(path), sources


def visual_dimensions(path):
    if path.suffix == ".png":
        with path.open("rb") as handle:
            header = handle.read(24)
        if header[:16] != b"\x89PNG\r\n\x1a\n\x00\x00\x00\x0dIHDR" or len(header) != 24:
            raise ValueError(f"Invalid PNG header: {path}")
        return tuple(int.from_bytes(header[offset:offset+4], "big") for offset in (16,20))
    import xml.etree.ElementTree as ET
    element = ET.parse(path).getroot()
    return int(element.get("width")), int(element.get("height"))


def validate():
    sources = json.loads(SOURCE.read_bytes())
    editions = {s["id"]: s for s in json.loads((ROOT / "sacred-texts/editions.json").read_bytes())}
    nodes = set(sources)
    for key, source in sources.items():
        required = ("title", "author", "edition", "url", "retrieved", "rights", "licenceUrl", "territory",
                    "classification")
        if not all(source.get(field) for field in required):
            raise ValueError(f"Incomplete source provenance: {key}")
        if not all(source[field].startswith("https://") for field in ("url", "licenceUrl")):
            raise ValueError(f"Invalid source URL: {key}")
        if source.get("editionId") and source["editionId"] not in editions:
            raise ValueError(f"Missing edition for {key}")
        if source.get("localFile"):
            from hashlib import file_digest
            local = (ROOT / source["localFile"]).resolve()
            if not local.is_relative_to(ROOT):
                raise ValueError(f"Source outside the repository: {key}")
            with local.open("rb") as handle:
                if file_digest(handle, "sha256").hexdigest() != source.get("sha256"):
                    raise ValueError(f"Source checksum mismatch: {key}")
    edition_passages = {}
    catalogue_assets = json.loads((ROOT/"visual-assets/manifest.json").read_bytes())
    assets = {asset["id"] for asset in catalogue_assets["assets"]}
    for supplemental in sorted((ROOT / "visual-assets").glob("phase*/manifest.json")):
        from hashlib import file_digest
        added = json.loads(supplemental.read_bytes())
        for asset in added:
            if asset["id"] in assets or not all(asset.get(k) for k in ("alt","licence","provenance")):
                raise ValueError(f"Invalid supplemental art: {asset['id']}")
            path = ROOT/asset["path"]
            if visual_dimensions(path) != (asset["width"], asset["height"]):
                raise ValueError(f"Wrong dimensions: {asset['id']}")
            with path.open("rb") as handle:
                if file_digest(handle,"sha256").hexdigest() != asset["sha256"]:
                    raise ValueError(f"Supplemental art checksum mismatch: {asset['id']}")
            assets.add(asset["id"])

    def references(refs, key):
        if not refs:
            raise ValueError(f"Missing citations: {key}")
        for ref in refs:
            if ref.get("source") not in sources or not ref.get("locator"):
                raise ValueError(f"Invalid citation: {key}")
            if ref.get("passage"):
                import gzip
                edition_id = ref["passage"].split("/", 1)[0]
                if edition_id not in edition_passages:
                    edition = editions.get(edition_id, {})
                    if edition.get("status") != "bundled":
                        raise ValueError(f"Invalid evidence edition: {edition_id}")
                    with gzip.open(ROOT / edition["datasetFile"], "rt", encoding="utf-8") as handle:
                        edition_passages[edition_id] = {json.loads(line)["id"] for line in handle}
                if ref["passage"] not in edition_passages[edition_id]:
                    raise ValueError(f"Missing passage evidence: {key}")

    totals = Counter()
    for dataset, _, records, _ in inputs():
        for entry in records:
            key = entry["id"]
            if key in nodes or not re.fullmatch(r"[a-z0-9][a-z0-9._:/-]+", key):
                raise ValueError(f"Duplicate or invalid entity ID: {key}")
            if entry["type"] not in ENTITY_TYPES or entry["evidence"] not in CONTEXT:
                raise ValueError(f"Invalid entity classification: {key}")
            if not all(entry.get(k) for k in ("title", "text", "culture", "period", "sensitivity")):
                raise ValueError(f"Missing context: {key}")
            if entry.get("fictional") is not False or not isinstance(entry.get("revision"), int) or entry["revision"] < 1:
                raise ValueError(f"Missing factual/fictional label or data revision: {key}")
            if set(entry.get("assets", [])) - assets:
                raise ValueError(f"Broken asset link: {key}")
            if dataset not in DATASETS:
                policy = entry.get("access", {})
                if (policy.get("visibility") not in {"public", "metadata-only"}
                    or not all(policy.get(k) for k in ("reuse", "seasonality", "siteSensitivity"))
                    or not all(entry.get(k) for k in ("region", "traditionStatus", "limitations"))
                    or entry.get("confidence") not in {"high", "moderate", "low"}):
                    raise ValueError(f"Missing Phase III evidence or access classification: {key}")
                if entry["traditionStatus"] not in {"historical", "living", "extinct", "reconstructed"}:
                    raise ValueError(f"Unknown tradition status: {key}")
                if "timeRange" in entry:
                    dates = entry["timeRange"]
                    if (type(dates.get("startYear")) is not int or type(dates.get("endYear")) is not int
                        or dates["startYear"] > dates["endYear"] or not dates.get("precision")):
                        raise ValueError(f"Invalid historical date range: {key}")
                if "coordinates" in entry:
                    location = entry["coordinates"]
                    lon, lat = location.get("longitude"), location.get("latitude")
                    if (type(lon) not in (int, float) or type(lat) not in (int, float)
                        or not -180 <= lon <= 180 or not -90 <= lat <= 90
                        or location.get("precision") != "approximate-public-area"):
                        raise ValueError(f"Invalid public map coordinates: {key}")
                if policy["visibility"] == "metadata-only" and any(k in entry for k in ("coordinates", "narrative")):
                    raise ValueError(f"Sensitive material in metadata-only entry: {key}")
            references(entry.get("citations"), key)
            nodes.add(key)
            totals[dataset] += 1
    edge_ids = set()
    edges = read_lines(ROOT / "knowledge-graph/edges.jsonl")
    for edge in edges:
        key = edge["id"]
        if key in edge_ids or edge["subject"] not in nodes or edge["object"] not in nodes:
            raise ValueError(f"Duplicate ID or broken edge: {key}")
        if edge["relation"] not in RELATIONS or edge["classification"] not in EDGE_CLASSES:
            raise ValueError(f"Invalid relationship: {key}")
        if edge["relation"] in {"influenced-by", "originated-from", "historically-preceded", "interacted-with", "syncretized-with", "succeeded"} and edge["classification"] in {"conceptual-similarity", "speculative-comparison"}:
            raise ValueError(f"Historical predicate given speculative support: {key}")
        if edge["relation"] == "shares-motif-with" and edge["classification"] != "conceptual-similarity":
            raise ValueError(f"Motif comparison must identify conceptual similarity: {key}")
        if edge.get("confidence") not in {"high", "moderate", "low"} or not isinstance(edge.get("revision"), int) or edge["revision"] < 1:
            raise ValueError(f"Missing edge confidence or revision: {key}")
        references(edge.get("citations"), key)
        edge_ids.add(key)
    return dict(datasets=totals, entries=sum(totals.values()), nodes=len(nodes), edges=len(edges), sources=len(sources))


def index(db):
    validate()
    db.executescript((ROOT / "knowledge-graph/schema.sql").read_text())
    sources = json.loads(SOURCE.read_bytes())
    with db:
        db.execute("BEGIN IMMEDIATE")
        db.execute("DELETE FROM belief_edges")
        db.execute("DELETE FROM belief_nodes")
        db.executemany("INSERT INTO belief_nodes VALUES (?,?,?,?,?,?)",
                       ((key, "source", entry["title"], "source-library", 1, json.dumps(entry,ensure_ascii=False))
                        for key, entry in sources.items()))
        for name, _, entries, _ in inputs():
            db.executemany("INSERT INTO belief_nodes VALUES (?,?,?,?,?,?)",
                           ((entry["id"], entry["type"], entry["title"], name, entry["revision"],
                             json.dumps(entry,ensure_ascii=False)) for entry in entries))
        db.executemany("INSERT INTO belief_edges VALUES (?,?,?,?,?,?,?)",
                       ((e["id"], e["subject"], e["relation"], e["object"], e["classification"],
                         e["revision"], json.dumps(e,ensure_ascii=False))
                        for e in read_lines(ROOT/"knowledge-graph/edges.jsonl")))


def neighbors(db, node, relation=None, classification=None):
    rows = db.execute("""SELECT payload FROM belief_edges
        WHERE (subject=? OR object=?) AND (? IS NULL OR relation=?)
        AND (? IS NULL OR classification=?) ORDER BY id""",
        (node,node,relation,relation,classification,classification))
    return [json.loads(row[0]) for row in rows]


def compare_motifs(db, first, second):
    """Return motif nodes independently linked to both witnesses, with cited evidence."""
    if first == second:
        raise ValueError("Choose two distinct witness IDs")
    witnesses = db.execute("SELECT id, payload FROM belief_nodes WHERE id IN (?, ?)", (first, second))
    by_id = {key: json.loads(payload) for key, payload in witnesses}
    if set(by_id) != {first, second}:
        raise ValueError("One or both witness IDs are absent from this index")
    rows = db.execute("""
        WITH links AS (
            SELECT subject AS witness, object AS motif, payload FROM belief_edges
            WHERE relation = 'shares-motif-with' AND classification = 'conceptual-similarity'
            UNION ALL
            SELECT object AS witness, subject AS motif, payload FROM belief_edges
            WHERE relation = 'shares-motif-with' AND classification = 'conceptual-similarity'
        )
        SELECT nodes.payload, a.payload, b.payload
        FROM links a
        JOIN links b ON a.motif = b.motif
        JOIN belief_nodes nodes ON nodes.id = a.motif AND nodes.type = 'motif'
        WHERE a.witness = ? AND b.witness = ?
        ORDER BY nodes.id, a.payload, b.payload
    """, (first, second))
    matches = {}
    for motif_text, first_edge, second_edge in rows:
        motif = json.loads(motif_text)
        match = matches.setdefault(motif["id"], {"motif": motif, "witnessLinks": {first: {}, second: {}}})
        for key, raw in ((first, first_edge), (second, second_edge)):
            edge = json.loads(raw)
            match["witnessLinks"][key][edge["id"]] = edge
    for match in matches.values():
        match["witnessLinks"] = {key: list(edges.values()) for key, edges in match["witnessLinks"].items()}
    sources = {}
    for entry in [*by_id.values(), *(m["motif"] for m in matches.values()),
                  *(edge for match in matches.values() for edges in match["witnessLinks"].values() for edge in edges)]:
        for citation in entry.get("citations", ()):
            key = citation["source"]
            if key not in sources:
                found = db.execute("SELECT payload FROM belief_nodes WHERE id = ? AND type = 'source'", (key,)).fetchone()
                if found:
                    sources[key] = json.loads(found[0])
    return {"witnesses": [by_id[first], by_id[second]], "sharedMotifs": list(matches.values()), "sources": sources}


def timeline(db, *, dataset=None, region=None, from_year=None, to_year=None,
             evidence=None, visibility=None, limit=100, installed_pack=False):
    """Return research records whose documented date ranges overlap the query."""
    if from_year is not None and to_year is not None and from_year > to_year:
        raise ValueError("Timeline start year must be on or before its end year")
    if not 1 <= limit <= 1000:
        raise ValueError("Timeline limit must be between 1 and 1000")
    records = ("SELECT id, json_extract(installed.metadata, '$.id') AS dataset, payload "
               "FROM records CROSS JOIN installed" if installed_pack
               else "SELECT id, dataset, payload FROM belief_nodes")
    rows = db.execute(f"""
        WITH catalog AS ({records}), dated AS (
            SELECT id, dataset, payload,
                   json_extract(payload, '$.timeRange.startYear') AS start_year,
                   json_extract(payload, '$.timeRange.endYear') AS end_year
            FROM catalog
            WHERE json_type(payload, '$.timeRange.startYear') = 'integer'
              AND json_type(payload, '$.timeRange.endYear') = 'integer'
        )
        SELECT payload FROM dated
        WHERE (:dataset IS NULL OR dataset = :dataset)
          AND (:region IS NULL OR json_extract(payload, '$.region') = :region COLLATE NOCASE)
          AND (:evidence IS NULL OR json_extract(payload, '$.evidence') = :evidence)
          AND (:visibility IS NULL OR json_extract(payload, '$.access.visibility') = :visibility)
          AND (:from_year IS NULL OR end_year >= :from_year)
          AND (:to_year IS NULL OR start_year <= :to_year)
        ORDER BY start_year, end_year, id
        LIMIT :limit
    """, {"dataset": dataset, "region": region, "evidence": evidence, "visibility": visibility,
          "from_year": from_year, "to_year": to_year, "limit": limit})
    return [json.loads(row[0]) for row in rows]


def site_map(db, *, region=None):
    """Export the indexed public, approximate site locations as GeoJSON."""
    rows = db.execute("""
        SELECT payload FROM belief_nodes
        WHERE json_extract(payload, '$.access.visibility') = 'public'
          AND json_extract(payload, '$.coordinates.precision') = 'approximate-public-area'
          AND (:region IS NULL OR json_extract(payload, '$.region') = :region COLLATE NOCASE)
        ORDER BY id
    """, {"region": region})
    features = []
    for (payload,) in rows:
        record = json.loads(payload)
        coordinates = record["coordinates"]
        features.append({
            "type": "Feature", "id": record["id"],
            "geometry": {"type": "Point", "coordinates": [coordinates["longitude"], coordinates["latitude"]]},
            "properties": {"title": record["title"], "region": record["region"],
                           "precision": coordinates["precision"], "citations": record["citations"]},
        })
    return {"type": "FeatureCollection", "features": features}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", default="god-knowledge.sqlite")
    commands=parser.add_subparsers(dest="action",required=True)
    commands.add_parser("index")
    commands.add_parser("validate")
    query=commands.add_parser("neighbors")
    query.add_argument("id")
    query.add_argument("--relation", choices=sorted(RELATIONS))
    query.add_argument("--classification", choices=sorted(EDGE_CLASSES))
    compare = commands.add_parser("compare-motifs", help="Compare two witnesses using shared motif links")
    compare.add_argument("first")
    compare.add_argument("second")
    chronological = commands.add_parser("timeline", help="Filter dated research records")
    chronological.add_argument("--dataset")
    chronological.add_argument("--region")
    chronological.add_argument("--from-year", type=int)
    chronological.add_argument("--to-year", type=int)
    chronological.add_argument("--evidence", choices=sorted(CONTEXT))
    chronological.add_argument("--visibility", choices=("public", "metadata-only"))
    chronological.add_argument("--limit", type=int, default=100)
    chronological.add_argument("--installed-pack", action="store_true", help="Query an installed pack database")
    geographic = commands.add_parser("site-map", help="Export coarse public site locations")
    geographic.add_argument("--region")
    args=parser.parse_args()
    if args.action=="validate":
        result=validate()
    else:
        db=sqlite3.connect(args.db)
        try:
            if args.action=="index":
                index(db)
                result={"nodes":db.execute("SELECT COUNT(*) FROM belief_nodes").fetchone()[0],
                        "edges":db.execute("SELECT COUNT(*) FROM belief_edges").fetchone()[0]}
            elif args.action == "site-map":
                result = site_map(db, region=args.region)
            elif args.action == "compare-motifs":
                try:
                    result = compare_motifs(db, args.first, args.second)
                except ValueError as error:
                    parser.error(str(error))
            elif args.action == "timeline":
                try:
                    result = timeline(db, dataset=args.dataset, region=args.region, from_year=args.from_year,
                                      to_year=args.to_year, evidence=args.evidence,
                                      visibility=args.visibility, limit=args.limit, installed_pack=args.installed_pack)
                except ValueError as error:
                    parser.error(str(error))
            else:
                result=neighbors(db,args.id,args.relation,args.classification)
        finally:
            db.close()
    print(json.dumps(result,ensure_ascii=False,indent=2))


if __name__=="__main__":
    main()
