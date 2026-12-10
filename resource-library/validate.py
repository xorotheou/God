"""Audit the assembled library and generate a machine-readable validation report."""
import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
import gzip
import hashlib
import io
from itertools import zip_longest
import json
from pathlib import Path
import re
import subprocess
import urllib.request
import xml.etree.ElementTree as ET
import zipfile

from library import EDITIONS, PROFILES, ROOT, jsonl, read_json
from prepare import passages

MINIMUM_ASSETS = {
    "icons": 60, "geometry": 30, "landscapes": 20, "sanctuaries": 20,
    "objects": 20, "covers": 15, "banners": 12, "ornaments": 10,
}
SVG = "{http://www.w3.org/2000/svg}"
BASELINE = "3f93a3ae49ce7abca44e28d4a938c7e8a7311004"
GENERATED = {"resource-manifest.json", "resource-completion.json"}
KNOWN_SOURCE_GAPS = {
    "web-classic": {
        "ESG/4": [6], "ESG/9": [5, 30], "SIR/11": [16], "SIR/16": [16],
        "SIR/19": [19], "SIR/22": [10], "SIR/26": list(range(20, 28)),
    },
}


def digest(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def write(path, content):
    path.write_text(json.dumps(content, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


class Audit:
    def __init__(self):
        self.errors = []
        self.pending = []
        self.urls = set()
        self.ids = {}

    def require(self, ok, message):
        if not ok:
            self.errors.append(message)

    def identifier(self, domain, name):
        ids = self.ids.setdefault(domain, set())
        self.require(bool(name) and name not in ids, f"Missing or duplicate {domain} ID: {name}")
        ids.add(name)

    def url(self, url, label):
        self.require(isinstance(url, str) and url.startswith("https://"), f"Missing HTTPS reference: {label}")
        if isinstance(url, str) and url.startswith("https://"):
            self.urls.add(url)

    def editions(self):
        results = []
        for edition in read_json(EDITIONS):
            key = edition["id"]
            self.identifier("edition", key)
            self.url(edition.get("sourceUrl"), key)
            if edition["status"] == "unavailable_for_bundling":
                self.require(bool(edition.get("reason")), f"No rights/acquisition explanation for {key}")
                self.require(not (edition.get("sourceFile") or edition.get("datasetFile")),
                             f"Unavailable edition has bundled paths: {key}")
                self.pending.append({"resource": key, "reason": edition["reason"]})
                results.append(dict(id=key, status=edition["status"]))
                continue
            self.require(bool(edition.get("rights") and edition.get("edition") and edition.get("translator")),
                         f"Missing rights or edition attribution for {key}")
            self.url(edition.get("licenseUrl"), key + " licence")
            for url in edition.get("primarySources", []):
                if url.startswith("https://"):
                    self.url(url, key)
            try:
                result = self.edition(edition)
                results.append(result)
            except (OSError, ValueError, KeyError) as error:
                self.errors.append(f"Could not validate {key}: {error}")
        return results

    def edition(self, edition):
        key = edition["id"]
        path = ROOT / edition["sourceFile"]
        data = path.read_bytes()
        if edition["sourceFormat"] in {"txt", "json"}:
            data = gzip.decompress(data)
        self.require(hashlib.sha256(data).hexdigest() == edition["sourceSha256"], f"Source checksum differs for {key}")
        archive = edition.get("supplementalArchive")
        if archive:
            self.url(archive["downloadUrl"], key + " illustrated archive")
            packaged = b"".join((ROOT / part).read_bytes() for part in archive["parts"])
            self.require(hashlib.sha256(packaged).hexdigest() == archive["sha256"],
                         f"Illustrated archive checksum differs for {key}")
            with zipfile.ZipFile(io.BytesIO(packaged)) as downloaded:
                self.require(len(downloaded.namelist()) == archive["entries"] and downloaded.testzip() is None,
                             f"Missing or damaged illustrated source entries for {key}")
        actual = jsonl(ROOT / edition["datasetFile"])
        expected = passages(edition, data)
        count = 0
        blanks = 0
        groups = defaultdict(list)
        angs = set()
        for row, original in zip_longest(actual, expected):
            if row is None or original is None:
                self.errors.append(f"Missing or extra passage after row {count} in {key}")
                break
            locator = original["locator"]
            self.identifier("passage", row.get("id"))
            self.require(row == original, f"Passage, attribution or locator differs from source: {original['id']}")
            self.require(isinstance(row.get("sourceUrl"), str) and row["sourceUrl"].startswith("https://"),
                         f"Invalid passage source URL: {original['id']}")
            count += 1
            blanks += bool(row.get("upstreamBlank"))
            if key == "sggs-shabados-gurmukhi":
                angs.add(row["passageMetadata"]["ang"])
            if key in {"rigveda-griffith-en", "rigveda-accented-sa"}:
                mandala, hymn = locator.split(".")
                groups[mandala].append(int(hymn))
            separator = "." if key == "oshb-wlc" else ":"
            if key in {"tanzil-uthmani", "mormon-pg17", "oshb-wlc", "web-classic", "tischendorf-grc"}:
                chapter, _, verse = locator.rpartition(separator)
                groups[chapter].append(int(verse))
            elif key == "dhammapada-muller":
                first, _, last = locator.partition("-")
                groups["verses"].extend(range(int(first), int(last or first) + 1))
        self.require(count == edition["passages"] and count > 0, f"Unexpected passage count for {key}: {count}")
        if edition.get("expectedPassages") is not None:
            self.require(count == edition["expectedPassages"], f"Pinned coverage differs for {key}")
        gaps = {chapter: absent for chapter, verses in groups.items()
                if (absent := sorted(set(range(1, max(verses) + 1)) - set(verses)))}
        if key == "rigveda-griffith-en":
            sizes = (191, 43, 62, 58, 87, 75, 104, 103, 114, 191)
            coverage = {}
            for mandala, total in enumerate(sizes, 1):
                included = set(groups[str(mandala)])
                expected = set(range(1, total + 1))
                self.require(included <= expected, f"Out-of-range Rigveda hymn in Maṇḍala {mandala}")
                coverage[str(mandala)] = {"witnessHymns": total, "bundled": len(included),
                                          "missing": sorted(expected - included)}
            self.require(coverage == edition["hymnCoverage"], "Rigveda hymn coverage differs from catalogue")
            gaps = {mandala: details["missing"] for mandala, details in coverage.items()
                    if details["missing"]}
        elif key == "rigveda-accented-sa":
            sizes = (191, 43, 62, 58, 87, 75, 104, 103, 114, 191)
            self.require({int(book): sorted(hymns) for book, hymns in groups.items()} ==
                         {book: list(range(1, count + 1)) for book, count in enumerate(sizes, 1)},
                         "Accented Sanskrit Rigveda hymn coverage changed")
        else:
            self.require(gaps == KNOWN_SOURCE_GAPS.get(key, edition.get("upstreamNumberingGaps", {})),
                         f"New internal verse gaps in {key}: {gaps}")
        fixed_groups = {"tanzil-uthmani": 114, "mormon-pg17": 239, "oshb-wlc": 929, "web-classic": 1402, "tischendorf-grc": 260}
        if key in fixed_groups:
            self.require(len(groups) == fixed_groups[key], f"Edition chapter count differs for {key}")
        if key == "dhammapada-muller":
            self.require(groups["verses"] == list(range(1, 424)), "Dhammapada verse ranges do not cover 1–423")
        if key == "sggs-shabados-gurmukhi":
            self.require(angs == set(range(1,1431)), "Guru Granth Sahib Ang coverage changed")
        return {"id": key, "status": "bundled", "passages": count, "upstreamNumberingGaps": gaps,
                "blankSourceSegments": blanks, **({"angs": len(angs)} if angs else {})}

    def profiles(self):
        catalogue = read_json(PROFILES)
        sources = catalogue["citations"]
        profiles = catalogue["profiles"]
        claims = 0
        self.require(len(profiles) >= 40, "Comparative catalogue has fewer than 40 profiles")
        self.url(catalogue["framework"]["sourceUrl"], "Smart framework")
        expected = set(catalogue["framework"]["dimensions"])
        for key, source in sources.items():
            self.identifier("citation", key)
            self.url(source.get("url"), key)
            self.require(source.get("linkCheck") == "reachable", f"Unverified citation URL: {key}")
            self.require(bool(source.get("sourceType") and source.get("locator")), f"No citation type or locator: {key}")
        for profile in profiles:
            key = profile["id"]
            self.identifier("profile", key)
            self.require(set(profile["dimensions"]) == expected, f"Incomplete seven dimensions: {key}")
            for dimension, statements in profile["dimensions"].items():
                self.require(bool(statements), f"Missing {dimension} claims in {key}")
                for claim in statements:
                    refs = claim.get("citations", [])
                    self.require(bool(refs) and all(ref in sources for ref in refs)
                                 and bool(claim.get("text")), f"Uncited statement: {key}/{dimension}")
                    if claim.get("perspective") == "denominational self-description":
                        self.require(all(sources.get(ref, {}).get("sourceType") == "denominational self-description"
                                         for ref in refs), f"Misclassified denominational source in {key}")
                    claims += 1
        self.pending.append({"resource": "comparative claims",
                             "reason": "Independent statement-level corroboration and topic-by-topic completeness review remain pending. A reachable source is insufficient proof of every attached statement."})
        return {"profiles": len(profiles), "statements": claims, "sources": len(sources),
                "statementLevelAudit": "pending", "sourceLinkAudit": "recorded"}

    def fiction(self):
        folders = [ROOT / "example-religions" / slug for slug in
                   ("unwritten", "refrigeration", "continuum", "second-revelation", "balance")]
        results = []
        for folder in folders:
            data = read_json(folder / "project.json")
            key = data["id"]
            chapters = re.split(r"^## .+$", (folder / "scripture.md").read_text(), flags=re.M)[1:]
            self.identifier("fictional project", key)
            self.require(len(chapters) >= 12 and len(chapters) == len(data["chapters"])
                         and all(len(c.split()) >= 75 for c in chapters), f"Fewer than 12 substantive chapters: {key}")
            for field in ("theology", "ethics", "rituals", "calendar", "prayer", "hymn",
                          "government", "dictionary", "symbol", "relations", "doctrines"):
                self.require(bool(data.get(field)), f"Missing demonstration {field}: {key}")
            for field in ("sacred", "creation", "personhood", "afterlife", "authority"):
                self.require(bool(data["theology"].get(field)), f"Missing {key} theology field: {field}")
            for field in ("structure", "term", "budget", "appeal", "amendment", "exit"):
                self.require(bool(data["government"].get(field)), f"Missing {key} constitution field: {field}")
            for chapter in data["chapters"]:
                self.identifier("fictional chapter", chapter["id"])
            ids = {node["id"] for node in data["doctrines"]}
            self.require(len(ids) == len(data["doctrines"]), f"Duplicate doctrine in {key}")
            self.require(all(node["chapterId"] in self.ids["fictional chapter"] for node in data["doctrines"]),
                         f"Invalid doctrine chapter in {key}")
            self.require(all(edge["source"] in ids and edge["target"] in ids for edge in data["relations"]),
                         f"Broken doctrine relation in {key}")
            self.require((folder / data["relationsFile"]).is_file(), f"Missing visual doctrine graph: {key}")
            pdf = folder / "scripture.pdf"
            info = subprocess.run(["pdfinfo", str(pdf)], check=True, capture_output=True, text=True).stdout
            pages = int(re.search(r"^Pages:\s+(\d+)", info, re.M)[1])
            self.require(pages == len(chapters) + 3, f"Unexpected PDF pagination in {key}")
            extracted = subprocess.run(["pdftotext", str(pdf), "-"], check=True,
                                       capture_output=True, text=True).stdout
            for chapter in data["chapters"]:
                self.require(chapter["title"] in " ".join(extracted.split()), f"Chapter missing from PDF: {chapter['id']}")
            results.append({"id": key, "chapters": len(chapters), "pdfPages": pages})
        return results

    def assets(self):
        metadata = read_json(ROOT / "visual-assets/manifest.json")
        counts = Counter()
        known = set()
        for item in metadata["assets"]:
            self.identifier("asset", item["id"])
            self.require(bool(item.get("usage") and item.get("provenance")), f"Missing asset usage or provenance: {item['id']}")
            path = ROOT / item["path"]
            known.add(path)
            counts[item["category"]] += 1
            self.require((ROOT / item["licence"]).is_file(), f"No licence for {item['id']}")
            try:
                root = ET.parse(path).getroot()
                self.require(root.tag == SVG+"svg" and root.get("width") == str(item["width"])
                             and root.get("height") == str(item["height"]), f"SVG dimensions differ: {path.name}")
                identifiers = [e.get("id") for e in root.iter() if e.get("id")]
                self.require(len(identifiers) == len(set(identifiers)), f"Duplicate SVG IDs: {path.name}")
                for element in root.iter():
                    self.require(element.tag not in {SVG+"script", SVG+"foreignObject"},
                                 f"Unexpected active SVG content in {path.name}")
            except (ET.ParseError, OSError) as error:
                self.errors.append(f"Corrupted or missing SVG {item['id']}: {error}")
        self.require(known == set((ROOT / "visual-assets/library").rglob("*.svg")), "Missing or unregistered visual assets")
        self.require(counts == metadata["counts"], "Asset counts do not match their manifest")
        for category, count in MINIMUM_ASSETS.items():
            self.require(counts[category] >= count, f"Insufficient visual assets in {category}")
        return dict(counts)


def files():
    import os

    output = subprocess.check_output(["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"], cwd=ROOT)
    paths = sorted(set(map(os.fsdecode, output.split(b"\0"))) - {"", *GENERATED})
    return [dict(path=name, bytes=(ROOT / name).stat().st_size, sha256=digest(ROOT / name))
            for name in paths]


def preserve_baseline(audit):
    original = subprocess.check_output(["git", "ls-tree", "-r", "--name-only", BASELINE],
                                       cwd=ROOT, text=True).splitlines()
    permitted = {"README.md", "documentation/RESOURCE_STATUS.md", "sacred-texts/README.md",
                 "sacred-texts/licence-register.md", "visual-assets/README.md",
                 "documentation/AI_STUDIO_HANDOFF.md"}
    protected = [name for name in original if name not in permitted]
    command = ["git", "diff", "--name-only", BASELINE, "--", *protected]
    changed = subprocess.check_output(command, cwd=ROOT, text=True).splitlines()
    audit.require(not changed, f"Existing resource changed unexpectedly: {changed}")


def live_check(url):
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 GOD-resource-validation"})
    try:
        with urllib.request.urlopen(request, timeout=16) as response:
            return dict(url=url, status=response.status, resolved=response.url)
    except OSError as error:
        return dict(url=url, error=str(error))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write-manifest", action="store_true", help="Regenerate checksums after intentional changes")
    cli.add_argument("--links", action="store_true", help="Recheck external references over HTTPS")
    cli.add_argument("--output", type=Path, help="Machine-readable validation report destination")
    args = cli.parse_args()
    audit = Audit()
    preserve_baseline(audit)
    for item in files():
        path = ROOT / item["path"]
        if path.suffix == ".json":
            try:
                read_json(path)
            except (OSError, ValueError) as error:
                audit.errors.append(f"Invalid JSON {item['path']}: {error}")
    editions = audit.editions()
    profiles = audit.profiles()
    fictional = audit.fiction()
    visuals = audit.assets()
    from knowledge import SOURCE, validate as validate_knowledge
    try:
        knowledge = validate_knowledge()
        for source in read_json(SOURCE).values():
            audit.url(source["url"], source["title"])
        for item in read_json(ROOT / "source-library/availability.json"):
            audit.require(bool(item["reason"]), f"Missing availability reason: {item['resource']}")
            audit.url(item["url"], item["resource"])
    except (OSError, ValueError, KeyError) as error:
        audit.errors.append(f"Knowledge validation: {error}")
        knowledge = {}
    manifest = {"algorithm": "SHA-256", "files": files(),
                "excludedGeneratedReports": sorted(GENERATED)}
    path = ROOT / "resource-manifest.json"
    if args.write_manifest and not audit.errors:
        write(path, manifest)
    elif not args.write_manifest:
        audit.require(path.is_file() and read_json(path) == manifest, "Resource manifest differs from files/checksums")
    links = []
    if args.links:
        with ThreadPoolExecutor(max_workers=8) as executor:
            links = list(executor.map(live_check, sorted(audit.urls)))
        for result in links:
            audit.require("status" in result, f"External reference could not be verified: {result}")
    report = {"integrity": "fail" if audit.errors else "pass",
              "productionComplete": False, "errors": audit.errors,
              "openItems": audit.pending, "scripture": editions, "comparative": profiles,
              "fictional": fictional, "visualAssets": visuals, "knowledge": knowledge,
              "fileCount": len(manifest["files"]),
              "linkChecks": links if args.links else "skipped by invocation"}
    if args.output:
        write(args.output, report)
    print(json.dumps({key: report[key] for key in ("integrity", "productionComplete", "errors", "fileCount")},
                     ensure_ascii=False, indent=2))
    return bool(audit.errors)


if __name__ == "__main__":
    raise SystemExit(main())
