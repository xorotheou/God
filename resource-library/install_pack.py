"""Install a selected public resource pack into a low-memory offline SQLite store."""
import argparse
from contextlib import closing, contextmanager
import gzip
import io
import json
from pathlib import Path
import re
import sqlite3
import tempfile
from urllib.parse import urljoin, urlsplit
from urllib.request import urlopen
import zipfile

from android_packs import MAX_COMPRESSED, verify

SCHEMA = """
CREATE TABLE installed (metadata TEXT NOT NULL);
CREATE TABLE records (id TEXT PRIMARY KEY, source_id TEXT, title TEXT NOT NULL,
                      body TEXT NOT NULL, payload TEXT NOT NULL);
CREATE TABLE sources (id TEXT PRIMARY KEY, payload TEXT NOT NULL);
CREATE TABLE edges (id TEXT PRIMARY KEY, subject TEXT NOT NULL, object TEXT NOT NULL,
                    relation TEXT NOT NULL, payload TEXT NOT NULL);
CREATE INDEX edges_subject ON edges(subject, relation);
CREATE VIRTUAL TABLE search USING fts5(title, body);
PRAGMA user_version=1;
"""


@contextmanager
def https_open(url):
    if urlsplit(url).scheme != "https":
        raise ValueError("Resource packs require HTTPS")
    with urlopen(url, timeout=30) as response:
        if urlsplit(response.url).scheme != "https":
            raise ValueError("Resource download redirected away from HTTPS")
        yield response


def select_pack(index, pack_id):
    if index.get("format") != 1:
        raise ValueError("Unsupported resource pack index format")
    packs = index["packs"]
    ids = [row["id"] for row in packs]
    if len(set(ids)) != len(ids):
        raise ValueError("Duplicate resource pack IDs")
    chosen = next((row for row in packs if row["id"] == pack_id), None)
    if chosen is None:
        raise ValueError(f"Unknown pack: {pack_id}")
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", pack_id):
        raise ValueError("Invalid pack ID")
    for field in ("version", "sha256"):
        if not re.fullmatch(r"[a-f0-9]{64}", chosen[field]):
            raise ValueError(f"Invalid pack {field}")
    if chosen["file"] != f'{pack_id}-{chosen["version"][:16]}.zip':
        raise ValueError("Resource pack filename differs from its ID or version")
    if type(chosen["bytes"]) is not int or not 1 <= chosen["bytes"] <= MAX_COMPRESSED:
        raise ValueError("Invalid pack transfer size")
    return chosen


def store_rows(db, handle, is_edges):
    for line in handle:
        payload = line.rstrip("\n")
        row = json.loads(payload)
        if is_edges:
            db.execute("INSERT INTO edges VALUES (?,?,?,?,?)",
                       (row["id"], row["subject"], row["object"], row["relation"], payload))
        else:
            title = row.get("title", row.get("locator", row["id"]))
            cursor = db.execute("INSERT INTO records VALUES (?,?,?,?,?)",
                                (row["id"], row.get("sourceId"), title, row["text"], payload))
            db.execute("INSERT INTO search(rowid,title,body) VALUES (?,?,?)",
                       (cursor.lastrowid, title, row["text"]))


def prepare_database(pack, target, metadata):
    with zipfile.ZipFile(pack) as archive, closing(sqlite3.connect(target)) as db:
        db.execute("PRAGMA cache_size=-4096")
        db.executescript(SCHEMA)
        with db:
            db.execute("INSERT INTO installed VALUES (?)", (json.dumps(metadata),))
            for name in archive.namelist():
                if name in {"edition-index.json", "source-index.json", "source-library/sources.json"}:
                    entries = json.loads(archive.read(name))
                    if name == "edition-index.json":
                        entries = {entry["id"]: entry for entry in entries}
                    db.executemany("INSERT INTO sources VALUES (?,?)",
                                   ((key, json.dumps(value, ensure_ascii=False)) for key, value in entries.items()))
                elif name.endswith(".jsonl.gz"):
                    with archive.open(name) as stream, gzip.open(stream, "rt", encoding="utf-8") as text:
                        store_rows(db, text, is_edges=False)
                elif name.endswith(".jsonl"):
                    with archive.open(name) as stream, io.TextIOWrapper(stream, encoding="utf-8") as text:
                        store_rows(db, text, is_edges=name == "knowledge-graph/edges.jsonl")
        if db.execute("PRAGMA quick_check").fetchone()[0] != "ok":
            raise ValueError("Installed SQLite index failed its integrity check")


def install(index_url, pack_id, storage):
    with https_open(index_url) as response:
        data = response.read(1024 * 1024 + 1)
    if len(data) > 1024 * 1024:
        raise ValueError("Resource pack index exceeds its byte limit")
    selected = select_pack(json.loads(data), pack_id)
    storage.mkdir(parents=True, exist_ok=True)
    pack_dir = storage / pack_id
    target = pack_dir / selected["version"]
    if target.is_dir():
        if verify(target / "pack.zip", selected["sha256"])["id"] != pack_id:
            raise ValueError("Installed archive ID differs")
        with closing(sqlite3.connect(target / "library.sqlite")) as db:
            existing = json.loads(db.execute("SELECT metadata FROM installed").fetchone()[0])
            if existing["version"] != selected["version"] or db.execute("PRAGMA quick_check").fetchone()[0] != "ok":
                raise ValueError("Previously installed SQLite index failed its integrity check")
        return target
    pack_dir.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=pack_dir) as temporary:
        staging = Path(temporary) / "version"
        staging.mkdir()
        archive = staging / "pack.zip"
        with https_open(urljoin(index_url, selected["file"])) as response, archive.open("wb") as handle:
            remaining = selected["bytes"]
            while remaining:
                chunk = response.read(min(remaining, 64 * 1024))
                if not chunk:
                    raise ValueError("Truncated resource pack")
                handle.write(chunk)
                remaining -= len(chunk)
            if response.read(1):
                raise ValueError("Resource pack exceeds its advertised size")
        result = verify(archive, selected["sha256"])
        if any(result[key] != selected[key] for key in result):
            raise ValueError("Resource pack metadata differs from the index")
        prepare_database(archive, staging / "library.sqlite", selected)
        try:
            staging.rename(target)
        except OSError:
            if not target.is_dir() or verify(target / "pack.zip", selected["sha256"]) != result:
                raise
    return target


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("index_url")
    parser.add_argument("pack_id")
    parser.add_argument("storage", type=Path)
    args = parser.parse_args()
    target = install(args.index_url, args.pack_id, args.storage)
    print(json.dumps({"directory": str(target), "installedBytes": sum(f.stat().st_size for f in target.iterdir())}))


if __name__ == "__main__":
    main()
