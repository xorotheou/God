"""Build and validate independent downloadable GOD resource packs."""
import argparse
from collections import defaultdict
import gzip
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import shutil
import tempfile
import zipfile

from knowledge import ROOT, SOURCE, inputs

MAX_COMPRESSED = 32 * 1024 * 1024
MAX_EXPANDED = 96 * 1024 * 1024


def digest_bytes(data):
    return hashlib.sha256(data).hexdigest()


def file_digest(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle,"sha256").hexdigest()


def safe_id(category):
    return re.sub(r"[^a-z0-9]+","-",category.lower()).strip("-")


def targets():
    catalogue = json.loads((ROOT/"sacred-texts/editions.json").read_bytes())
    grouped = defaultdict(list)
    for edition in catalogue:
        if edition["status"] == "bundled":
            category = edition["category"].casefold()
            grouped[category].append(edition)
    for name, editions in sorted(grouped.items()):
        selected=[]
        payload={}
        for edition in editions:
            path=edition["datasetFile"]
            metadata=dict(edition)
            for key in ("sourceFile","supplementalArchive"):
                metadata.pop(key,None)
            selected.append(metadata)
            payload[path]=ROOT/path
        payload["edition-index.json"]=json.dumps(selected,ensure_ascii=False,sort_keys=True).encode()
        yield "scripture-"+safe_id(name),payload
    for name,path,rows,sources in inputs():
        citations={ref["source"] for row in rows for ref in row["citations"]}
        yield "belief-"+safe_id(name),{str(path.relative_to(ROOT)):path,
                             "source-index.json":json.dumps({key:sources[key] for key in citations},
                                                            ensure_ascii=False,sort_keys=True).encode()}
    yield "belief-graph", {name:ROOT/name for name in (
        "knowledge-graph/edges.jsonl","knowledge-graph/schema.sql","source-library/sources.json")}
    for path in sorted((ROOT / "visual-assets").glob("phase*/manifest.json")):
        manifest=json.loads(path.read_bytes())
        payload={item["path"]:ROOT/item["path"] for item in manifest}
        payload[str(path.relative_to(ROOT))]=path
        yield "art-"+path.parent.name,payload


def verify(path, expected=None):
    if path.stat().st_size>MAX_COMPRESSED:
        raise ValueError(f"Oversize Android pack: {path.name}")
    digest=file_digest(path)
    if expected and expected!=digest:
        raise ValueError("Android pack download checksum mismatch")
    with zipfile.ZipFile(path) as archive:
        members=archive.infolist()
        names=[m.filename for m in members]
        if len(set(names)) != len(names) or not all(
           not PurePosixPath(n).is_absolute() and ".." not in PurePosixPath(n).parts and "\\" not in n for n in names):
            raise ValueError("Invalid archive member list")
        if sum(m.file_size for m in members)>MAX_EXPANDED:
            raise ValueError("Android expansion budget exceeded")
        metadata=json.loads(archive.read("pack.json"))
        if metadata.get("format") != 1 or not re.fullmatch(r"[a-z0-9][a-z0-9-]*", metadata.get("id", "")):
            raise ValueError("Invalid resource pack format or ID")
        version = digest_bytes(json.dumps(metadata["files"],sort_keys=True).encode())
        if version != metadata.get("version"):
            raise ValueError("Resource pack version does not match the payload manifest")
        if set(metadata["files"])!=set(names)-{"pack.json"}:
            raise ValueError("Android pack manifest differs from archive")
        decoded_bytes=0
        for name,record in metadata["files"].items():
            with archive.open(name) as handle:
                if hashlib.file_digest(handle,"sha256").hexdigest()!=record["sha256"]:
                    raise ValueError(f"Android payload checksum mismatch: {name}")
            if archive.getinfo(name).file_size!=record["bytes"]:
                raise ValueError(f"Android payload size mismatch: {name}")
            if name.endswith(".gz"):
                with archive.open(name) as wrapped, gzip.GzipFile(fileobj=wrapped) as decoded:
                    while block := decoded.read(64 * 1024):
                        decoded_bytes+=len(block)
                        if decoded_bytes>MAX_EXPANDED:
                            raise ValueError("Android decoded dataset budget exceeded")
            else:
                decoded_bytes+=record["bytes"]
                if decoded_bytes>MAX_EXPANDED:
                    raise ValueError("Android decoded dataset budget exceeded")
        # The streaming digest above also verifies ZIP CRCs.
    return dict(id=metadata["id"],version=metadata["version"],sha256=digest,bytes=path.stat().st_size,
                expandedBytes=sum(m.file_size for m in members),decodedDatasetBytes=decoded_bytes,
                payloadFiles=len(metadata["files"]))


def build(destination):
    destination.mkdir(parents=True,exist_ok=True)
    results=[]
    ids = set()
    for pack,payload in targets():
        if pack in ids:
            raise ValueError(f"Duplicate Android pack ID: {pack}")
        ids.add(pack)
        hashes={}
        for name,value in sorted(payload.items()):
            length=value.stat().st_size if isinstance(value,Path) else len(value)
            sha=file_digest(value) if isinstance(value,Path) else digest_bytes(value)
            hashes[name]=dict(bytes=length,sha256=sha)
        version=digest_bytes(json.dumps(hashes,sort_keys=True).encode())
        metadata=dict(id=pack,format=1,version=version,files=hashes)
        with tempfile.TemporaryDirectory(dir=destination) as folder:
            temp=Path(folder)/"pack.zip"
            with zipfile.ZipFile(temp,"w",compression=zipfile.ZIP_DEFLATED) as archive:
                def member(name):
                    info=zipfile.ZipInfo(name)
                    info.compress_type=zipfile.ZIP_DEFLATED
                    return info
                for name,value in sorted(payload.items()):
                    if isinstance(value,Path):
                        with archive.open(member(name),"w") as out, value.open("rb") as infile:
                            shutil.copyfileobj(infile,out,64*1024)
                    else:
                        archive.writestr(member(name),value)
                archive.writestr(member("pack.json"),json.dumps(metadata,sort_keys=True))
            result=verify(temp)
            filename=f"{pack}-{version[:16]}.zip"
            temp.replace(destination/filename)
        results.append(dict(result,file=filename))
    index=dict(format=1,packs=results,compressedBytes=sum(r["bytes"] for r in results),
               expandedBytes=sum(r["expandedBytes"] for r in results),
               decodedDatasetBytes=sum(r["decodedDatasetBytes"] for r in results))
    with tempfile.NamedTemporaryFile(dir=destination,mode="w",delete=False) as out:
        json.dump(index,out,indent=2)
        out.write("\n")
    Path(out.name).replace(destination/"index.json")
    return index


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("path",type=Path)
    cli.add_argument("--verify",action="store_true")
    cli.add_argument("--sha256")
    args=cli.parse_args()
    print(json.dumps(verify(args.path,args.sha256) if args.verify else build(args.path),indent=2))
