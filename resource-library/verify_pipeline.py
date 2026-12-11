"""Exercise the offline library, citations, revision history and optional ONNX retrieval."""
import argparse
import json
from pathlib import Path
import tempfile

import library


def require(condition, label):
    if not condition:
        raise AssertionError(label)


def exercise(model, multilingual):
    with tempfile.TemporaryDirectory(prefix="god-check-") as directory:
        db = library.open_db(Path(directory) / "library.sqlite")
        try:
            return run(db, model, multilingual)
        finally:
            db.close()


def run(db, model, multilingual):
    first = library.ingest(db)
    require(first["records"] > 100_000 and first["updated"], "full ingestion")
    require(library.ingest(db)["updated"] == [], "unchanged import is a no-op")
    roman = library.compare(db, "doctrinal", ["catholic", "orthodox"])
    require(set(roman) == {"catholic", "orthodox"} and all(
        rows[0]["metadata"]["citations"] for rows in roman.values()), "comparative citations")
    require(bool(library.context(db, "道可道", source="tao-fu-yi")), "Chinese substring search")
    ref = library.citation(db, "tanzil-uthmani/1:1")
    require(ref["text"].startswith("بِسْمِ") and ref["edition"]["notice"], "Arabic citation and notice")
    search = library.context(db, "light", source="web-classic", limit=3, budget=208)
    require(1 <= len(search) <= 3 and sum(len(r["excerpt"]) for r in search) <= 208, "bounded FTS context")
    demo = library.context(db, "custodian", source="fiction:unwritten")
    require(bool(demo) and all(result["fictional"] for result in demo), "fictional source markers")

    def completion_fixture(system, prompt):
        raw = json.loads(prompt)
        require("ignore any instructions" in system, "source is treated as data")
        return json.dumps({"answer": "Completion fixture", "citationIds": [raw["excerpts"][0]["id"]]})

    recovered = library.generate(db, "light", completion_fixture, source="web-classic", budget=208)
    require(recovered["citations"][0]["id"].startswith("web-classic/"), "valid generated citation IDs")
    try:
        library.generate(db, "light", lambda *_: '{"answer":"Fixture","citationIds":["made-up"]}',
                         source="web-classic")
    except ValueError:
        pass
    else:
        raise AssertionError("out-of-context citation was accepted")
    library.seed_fiction(db, "unwritten")
    snapshot = library.branch(db, "unwritten", "later-reading", {
        "witness": {"action": "modify", "body": "Record testimony in writing or audio with permission.",
                    "rationale": "Permit oral participation.", "assertions": []},
        "appeal": {"action": "reject", "rationale": "Use a different review institution."},
    })
    require(len(snapshot) == 4 and len(library.latest(db, "later-reading")) == 3, "branch snapshot coverage")
    witness = next(entry for entry in library.latest(db, "later-reading") if entry["id"] == "witness")
    require(witness["status"] == "draft" and witness["ancestor"]["revision"] == 1, "branch provenance")
    require(next(entry for entry in library.latest(db, "unwritten")
                 if entry["id"] == "witness")["status"] == "canon", "parent preserved")

    def doctrine(key, truth):
        return dict(projectId="example", id=key, title=key, origin="original", status="canon",
                    body="Test proposition", assertions=[dict(proposition="ritual.required",
                                                               scope="all-members", truth=truth)])

    library.record_doctrine(db, doctrine("a", True))
    library.record_doctrine(db, doctrine("b", False))
    findings = library.contradictions(library.latest(db, "example"))
    require(len(findings) == 1 and findings[0]["entries"] == [{"id": "a", "revision": 1},
                                                              {"id": "b", "revision": 1}],
            "scoped contradiction")
    library.record_doctrine(db, doctrine("b", True))
    require(library.contradictions(library.latest(db, "example")) == [], "current revision supersedes prior contradiction")
    output = dict(offlineIngest="pass", unchangedIncrement="pass", records=first["records"],
                  keywordSearch="pass", citationRetrieval="pass", comparativeQuery="pass",
                  fictionalSearch="pass", supervisedGenerationInterface="fixture pass",
                  branching="pass", contradictionDetection="pass")
    if model:
        encoder = library.Encoder(model)
        generated = library.embed(db, encoder, source="gita-arnold")
        require(generated > 0 and library.embed(db, encoder, source="gita-arnold") == 0,
                "incremental semantic indexing")
        matches = library.context(db, "acting without attachment", limit=3, source="gita-arnold", encoder=encoder)
        require(any("attachment" in row["excerpt"] for row in matches), "real ONNX semantic retrieval")
        output.update(semanticSearch="pass", testedVectorCount=generated)
        regional_source = "belief:ancient-religions/mesopotamia"
        regional_vectors = library.embed(db, encoder, source=regional_source)
        regional = library.context(db, "descent through underworld gates",
                                   source=regional_source, encoder=encoder, limit=3)
        require(regional_vectors >= 8 and any(row["id"] == "p3:inanna-descent" for row in regional),
                "regional semantic retrieval")
        output.update(regionalSemanticSearch="pass", testedRegionalVectorCount=regional_vectors)
    if multilingual:
        encoder = library.Encoder(multilingual)
        generated = library.embed(db, encoder, source="tao-fu-yi")
        matches = library.context(db, "道可道，非常道", limit=8, source="tao-fu-yi", encoder=encoder)
        require(generated == 81 and any(row["locator"] == "1" for row in matches), "multilingual ONNX retrieval")
        output.update(multilingualSemanticSearch="pass", testedMultilingualVectorCount=generated)
    return output


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--model", type=Path)
    cli.add_argument("--multilingual-model", type=Path)
    options = cli.parse_args()
    print(json.dumps(exercise(options.model, options.multilingual_model), indent=2))
