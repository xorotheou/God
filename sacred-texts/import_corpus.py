"""Fetch only editions explicitly approved by the repository maintainer."""
import argparse, hashlib, json, pathlib, urllib.request
p=argparse.ArgumentParser()
p.add_argument("manifest")
p.add_argument("--out",default="sacred-texts/corpus")
a=p.parse_args()
out=pathlib.Path(a.out); out.mkdir(parents=True,exist_ok=True)
for s in json.loads(pathlib.Path(a.manifest).read_text()):
    if s.get("approved") is not True: continue
    for k in ("id","download_url","rights","edition","sha256"):
        if not s.get(k): raise ValueError("Missing "+k)
    if not s["id"].replace("-","").isalnum(): raise ValueError("Invalid id")
    if not s["download_url"].startswith("https://"): raise ValueError("HTTPS required")
    with urllib.request.urlopen(s["download_url"],timeout=60) as r: data=r.read(50_000_001)
    if len(data)>50_000_000: raise ValueError("Too large")
    if hashlib.sha256(data).hexdigest()!=s["sha256"]: raise ValueError("Checksum mismatch")
    (out/(s["id"]+".txt")).write_bytes(data)
    (out/(s["id"]+".metadata.json")).write_text(json.dumps(s,indent=2))
