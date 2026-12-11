"""Regenerate structured JSONL from the pinned bundled scripture sources."""
import argparse
import gzip
import hashlib
import io
import json
from pathlib import Path
import tempfile

from library import EDITIONS, ROOT, read_json
from parse import parse, ud_treebank_records


def source_bytes(edition):
    data = (ROOT / edition["sourceFile"]).read_bytes()
    if edition["sourceFormat"] in {"txt", "json"}:
        data = gzip.decompress(data)
    if hashlib.sha256(data).hexdigest() != edition["sourceSha256"]:
        raise ValueError(f"Source bytes changed for {edition['id']}")
    return data


def numbered_source(edition, data):
    if edition["parser"] == "ud-treebank":
        for locator, text, filename, metadata in ud_treebank_records(data):
            yield locator, text, edition["sourceFiles"][filename], {"upstreamFile": filename, **metadata}
        return
    selection = ({row["locator"]: row for row in json.loads(data)}
                 if edition["parser"] == "selection" else {})
    for locator, text in parse(edition, data):
        selected = selection.get(locator, {})
        yield locator, text, selected.get("sourceUrl", edition["sourceUrl"]), selected.get("passageMetadata")


def passages(edition, data):
    key = edition["id"]
    seen = set()
    for locator, text, url, metadata in numbered_source(edition, data):
        if locator in seen:
            raise ValueError(f"Duplicate passage: {key}/{locator}")
        row = dict(id=f"{key}/{locator}", sourceId=key, locator=locator, text=text,
                   language=edition["language"], rights=edition["rights"],
                   sourceUrl=url)
        if metadata is not None:
            row["passageMetadata"] = metadata
        if not seen and edition.get("notice"):
            row["notice"] = edition["notice"]
        if not text.strip():
            row["upstreamBlank"] = True
        seen.add(locator)
        yield row
    if len(seen) != edition["passages"]:
        raise ValueError(f"Source coverage changed for {key}: {len(seen)} rows")


def build(edition):
    data = source_bytes(edition)
    target = ROOT / edition["datasetFile"]
    with tempfile.NamedTemporaryFile(dir=target.parent, delete=False) as handle:
        temp = Path(handle.name)
        try:
            with gzip.GzipFile(filename="", fileobj=handle, mode="wb", mtime=0) as compressed:
                with io.TextIOWrapper(compressed, encoding="utf-8", newline="\n") as out:
                    for row in passages(edition, data):
                        out.write(json.dumps(row, ensure_ascii=False) + "\n")
            temp.replace(target)
        finally:
            temp.unlink(missing_ok=True)
    return edition["passages"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--edition", action="append", help="Limit to specific edition IDs")
    options = parser.parse_args()
    editions = {s["id"]: s for s in read_json(EDITIONS) if s["status"] == "bundled"}
    if options.edition and set(options.edition) - editions.keys():
        parser.error("Unknown or unavailable edition")
    print(json.dumps({key: build(editions[key]) for key in options.edition or editions}, indent=2))


if __name__ == "__main__":
    main()
