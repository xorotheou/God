"""Validate and index a user's privately supplied Guru Granth Sahib JSONL export."""
import argparse
import gzip
import json
from pathlib import Path
import re
import sqlite3
import tempfile

from library import chunks, open_db


def entries(path):
    opener = gzip.open if path.suffix.casefold() == ".gz" else open
    with opener(path, "rt", encoding="utf-8-sig") as file:
        for index, line in enumerate(file, 1):
            value = json.loads(line)
            if not isinstance(value, dict):
                raise ValueError(f"Expected an object at input line {index}")
            ang, sequence = value.get("ang"), value.get("sequence")
            text = value.get("gurmukhi")
            if type(ang) is not int or not 1 <= ang <= 1430 or type(sequence) is not int or sequence < 1:
                raise ValueError(f"Invalid Ang or sequence at input line {index}")
            if not isinstance(text, str) or not re.search(r"[\u0a05-\u0a39]", text):
                raise ValueError(f"Missing Gurmukhi at input line {index}")
            allowed = {"ang", "sequence", "gurmukhi", "raga", "author", "transliteration", "translation"}
            if value.keys() - allowed:
                raise ValueError(f"Unknown field at input line {index}")
            for name in allowed - {"ang", "sequence", "gurmukhi"}:
                if name in value and not isinstance(value[name], str):
                    raise ValueError(f"Expected text for {name} at input line {index}")
            yield value


def import_private(path, destination, edition, source, rights, allow_partial=False):
    if not edition.strip() or not rights.strip() or not source.startswith("https://"):
        raise ValueError("Provide edition, HTTPS source reference and rights declaration")
    if destination.exists() or destination.resolve() == path.resolve():
        raise FileExistsError("Choose a new private SQLite path")
    destination.parent.mkdir(parents=True, exist_ok=True)
    metadata = dict(title="Guru Granth Sahib", edition=edition, sourceUrl=source,
                    rights=rights, distribution="user-supplied private", language="pa-Guru")
    by_ang = {}
    count = 0
    with tempfile.TemporaryDirectory(dir=destination.parent) as tmp:
        staging = Path(tmp) / "library.sqlite"
        db = open_db(staging)
        try:
            with db:
                db.execute("INSERT INTO materials VALUES (?,?,?)", ("private-sggs", "private", json.dumps(metadata)))
                for item in entries(path):
                    ang, seq = item["ang"], item["sequence"]
                    by_ang.setdefault(ang, set()).add(seq)
                    locator = f"ang-{ang:04}/{seq}"
                    key = "private-sggs/" + locator
                    text = item["gurmukhi"]
                    combined = "\n".join(filter(None, (text,item.get("transliteration"),item.get("translation"))))
                    ref = dict(item, privateUse=True, id=key, sourceId="private-sggs", locator=locator)
                    db.execute("INSERT INTO records VALUES (?,?,?,?,?,?)",
                               (key,"private-sggs",locator,text,source,json.dumps(ref,ensure_ascii=False)))
                    db.executemany("INSERT INTO search(record_id,chunk) VALUES (?,?)",
                                   ((key,c) for c in chunks(combined) if c))
                    count += 1
                missing = sorted(set(range(1,1431)) - by_ang.keys())
                if not count or any(len(seq) != max(seq) for seq in by_ang.values()):
                    raise ValueError("No passages or an internal sequence gap")
                if missing and not allow_partial:
                    raise ValueError(f"Missing {len(missing)} Angs; first is {missing[0]}")
        except sqlite3.IntegrityError as error:
            raise ValueError("Duplicate Ang/sequence passage ID") from error
        finally:
            db.close()
        # A hard link publishes the committed database without replacing a competing import.
        destination.hardlink_to(staging)
    return {"passages":count,"angs":len(by_ang),"missingAngs":len(missing),"distribution":"private"}


if __name__ == "__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("input",type=Path)
    cli.add_argument("database",type=Path)
    for key in ("edition","source","rights"):
        cli.add_argument("--"+key,required=True)
    cli.add_argument("--allow-partial",action="store_true")
    args=cli.parse_args()
    print(json.dumps(import_private(args.input,args.database,args.edition,args.source,args.rights,args.allow_partial)))
