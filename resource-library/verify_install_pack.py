"""Verify selected HTTPS pack installation and offline SQLite queries."""
import argparse
from contextlib import closing, contextmanager
import io
import json
from pathlib import Path
import sqlite3
import tempfile
from unittest.mock import patch

from install_pack import https_open, install


def exercise(index_url):
    with tempfile.TemporaryDirectory() as tmp:
        storage = Path(tmp)
        early = install(index_url, "scripture-early-christian-writings", storage)
        symbols = install(index_url, "belief-sacred-symbolism", storage)
        graph = install(index_url, "belief-graph", storage)
        assert install(index_url, "scripture-early-christian-writings", storage) == early

        with closing(sqlite3.connect(early / "library.sqlite")) as db:
            witness = db.execute("SELECT body FROM records WHERE id = ?",
                                 ("gospel-thomas-coptic-scriptorium/0",)).fetchone()
            assert witness[0].startswith("ⲛⲁⲉⲓ ⲛⲉ"), "Coptic retrieval changed"
            assert db.execute("SELECT count(*) FROM search WHERE search MATCH ?",
                              ("Nanak OR Thomas OR Jesus",)).fetchone()[0] > 0
            assert db.execute("SELECT count(*) FROM sources").fetchone()[0] > 0
        with closing(sqlite3.connect(symbols / "library.sqlite")) as db:
            assert db.execute("SELECT count(*) FROM search WHERE search MATCH 'lotus'").fetchone()[0] > 0
        with closing(sqlite3.connect(graph / "library.sqlite")) as db:
            assert db.execute("SELECT count(*) FROM edges WHERE relation = 'appears-in'").fetchone()[0] > 0

        with https_open(index_url) as response:
            updated = json.load(response)
        selected = next(row for row in updated["packs"] if row["id"] == "scripture-early-christian-writings")
        selected["version"] = "f" * 64
        selected["file"] = f'{selected["id"]}-{selected["version"][:16]}.zip'

        @contextmanager
        def truncated(url):
            data = json.dumps(updated).encode() if url == index_url else b"truncated"
            yield io.BytesIO(data)

        with patch("install_pack.https_open", truncated):
            try:
                install(index_url, selected["id"], storage)
            except ValueError as error:
                assert "Truncated" in str(error)
            else:
                raise AssertionError("Truncated transfer was accepted")
        assert list(early.parent.iterdir()) == [early], "Failed update left staging files"
        assert (early / "library.sqlite").exists(), "Failed update replaced active version"
        return {
            "publicInstalls": 3,
            "offlineCopticAndFts": "pass",
            "offlineSymbolAndGraph": "pass",
            "sameVersionReuse": "pass",
            "truncatedTransferRollback": "pass",
            "installedBytes": sum(p.stat().st_size for p in storage.rglob("*") if p.is_file()),
        }


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("index_url")
    print(json.dumps(exercise(cli.parse_args().index_url), indent=2))
