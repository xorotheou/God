"""Integration checks with bundled corpora and an isolated SGGS import."""
import argparse
import gzip
import json
from pathlib import Path
import tempfile

import android_packs
import knowledge
import library
from ritual_calendar import generate
from sggs_import import import_private


def must(condition, diagnostic):
    if not condition:
        raise AssertionError(diagnostic)


def execute(packs):
    with tempfile.TemporaryDirectory() as folder:
        folder=Path(folder)
        db_path=folder/"test.sqlite"
        db=library.open_db(db_path)
        try:
            indexed=library.ingest(db)
            must(indexed["records"]>175000,"expanded corpus not indexed")
            must(not library.ingest(db)["updated"],"identical import changed resources")
            for query, source in (
                ("Hercules","belief:mythology"), ("bairn","belief:superstition"),
                ("tortoise","belief:folklore"),("Borobudur","belief:sacred-places"),
                ("Bodhisattva","lotus-kern"),("Koine","belief:sacred-languages"),
                ("ੴ","sggs-shabados-gurmukhi"),("Zarathushtra","avesta-yasna-ae"),
                ("Josias","apocrypha-pg124"),("exodus","jubilees-charles-1902"),
                ("Agni","rigveda-griffith-en"),
                ("नचिकेता","katha-upanishad-sa"),("Brahma","upanishads-hume-1921")
            ):
                if source=="sggs-shabados-gurmukhi":
                    query="ਸਤਿ"
                must(library.context(db,query,source=source),f"no results for {source}")
            first_esdras=library.citation(db,"apocrypha-pg124/1-esdras/1:1")
            must(first_esdras["text"].startswith("And Josias held the feast"),"Apocrypha verse locator")
            first_hymn=library.citation(db,"rigveda-griffith-en/1.1")
            must(first_hymn["text"].startswith("I laud Agni") and "oldid=" in first_hymn["url"],
                 "Griffith hymn text or pinned citation")
            original_hymn=library.citation(db,"rigveda-accented-sa/1.1")
            must("अ॒ग्निमी॑ळे" in original_hymn["text"],"Accented Sanskrit Rigveda locator")
            must(library.citation(db,"rigveda-griffith-en/10.191")["text"],"Closing hymn missing")
            must(library.citation(db,"atharvaveda-shaunaka-accented-sa/Kanda/20")["text"],"Atharvaveda Book 20 missing")
            thomas = library.citation(db,"gospel-thomas-coptic-scriptorium/0")
            must(thomas["text"].startswith("ⲛⲁⲉⲓ ⲛⲉ"),"Coptic prologue text")
            must(library.citation(db,"gospel-thomas-coptic-scriptorium/114")["text"],
                 "Final Coptic saying missing")
            must(library.context(db,"Nanak",source="sikh-religion-macauliffe-1"),
                 "Historical Sikh literature not searchable")
            gatha = library.citation(db,"avesta-ud-gathas-ae/GY28.0.0")
            aligned = library.citation(db,"avesta-ud-gathas-en/GY28.0.0")
            must(gatha["text"].startswith("yānīm. manō.") and
                 aligned["text"].startswith("The thought to request"),"Aligned Avestan sentence changed")
            must(library.context(db,"Narayana",source="mandukya-har-narayana-1895"),
                 "Historical bilingual Upanishad OCR not indexed")
            source=library.citation(db,"sggs-shabados-gurmukhi/ang-0001/0NVY")
            must(source["text"].startswith("ੴ ਸਤਿ ਨਾਮੁ") and source["metadata"]["passageMetadata"]["ang"]==1,
                 "SGGS exact first line and Ang")
            hit=library.context(db,"bairn",source="belief:superstition")[0]
            must(hit["evidence"]=="documented-folklore" and hit["culture"],"RAG misses source context")
            must(library.context(db,"Sirozah",source="avesta-sbe-2"),"Sirozah reference not retrievable")
            must(library.context(db,"Abigor",source="belief:supernatural-entities"),"French headword not indexed")
            ad = db.execute("SELECT id FROM records WHERE id = ?",
                            ("mythological-concept:ellis/the-speaker-series",)).fetchone()
            must(ad is None,"Publisher advertisement returned as mythology")
            regional = library.context(db,"Hattusha",source="belief:ancient-religions/near-east")
            must(regional and regional[0]["region"] == "Central Anatolia","Regional search lost geography")
            community = library.context(db,"Haudenosaunee",source="belief:indigenous-religions/north-america")
            must(community and community[0]["access"]["visibility"] == "metadata-only",
                 "Community access policy missing in retrieval")
            must(library.context(db,"Ikhnaton",source="egypt-breasted-1906-2"),
                 "Historical Amarna witness not indexed")
            pyramid = library.citation(db,"egyptian-pc-ud/PT_Sethe_13_9b_Neferkare")
            must(pyramid["metadata"]["passageMetadata"]["spell"] == "13"
                 and "egy_pc-ud-dev.conllu" in pyramid["url"],"Pyramid Text provenance lost")
            hittite = library.citation(db,"hittite-hittb-ud/5.7")
            must(hittite["metadata"]["passageMetadata"]["source"].startswith("KBo 6.2"),
                 "Hittite tablet locator lost")
            must(library.context(db,"GIBIL",source="akkadian-pisandub-ud"),"Akkadian witness search failed")
            anzu = library.citation(db,"akkadian-mcong-anzu/oracc.org_cams_anzu_Q002770/test/1")
            must(anzu["text"].startswith("Ninurta"),"Epic witness text or locator changed")
            must(library.context(db,"Puʻukoholā",source="belief:indigenous-religions/oceania"),
                 "Native Hawaiian public site context is not searchable")
            khmer = library.citation(db,"dharma-khmer-inscriptions/DHARMA_INSCIK00011")
            must(khmer["metadata"]["passageMetadata"]["fileLicence"].endswith("by-sa/4.0/") and
                 "Kunthea Chhom" in khmer["metadata"]["passageMetadata"]["editors"],
                 "Inscription-level licence or attribution missing")
            must(library.context(db,"Gudea",source="belief:archaeological-evidence"),
                 "Museum artefact metadata not indexed")
            graph=knowledge.validate()
            must(graph["datasets"]["supernatural-entities"]>=300,"Supernatural encyclopedia record target")
            knowledge.index(db)
            geodata = knowledge.site_map(db)
            must(geodata["type"] == "FeatureCollection" and len(geodata["features"]) == 10,
                 "Public map coverage changed")
            must(all(item["properties"]["precision"] == "approximate-public-area"
                     and not item["id"].startswith("p3:community-") for item in geodata["features"]),
                 "Map exposes a non-public or unclassified location")

            flood = knowledge.compare_motifs(db,"p3:eridu-flood","p3:genesis-flood")
            must([match["motif"]["id"] for match in flood["sharedMotifs"]] == ["p3:flood-motif"]
                 and flood["sources"]["source:web-classic"]["url"].startswith("https://"),
                 "Flood comparison lacks a shared motif or resolved source")
            gates = knowledge.compare_motifs(db,"p3:kojiki-yomi","p3:inanna-descent")
            must([match["motif"]["id"] for match in gates["sharedMotifs"]] == ["p3:realm-boundary"],
                 "Underworld comparison failed")
            must(not knowledge.compare_motifs(db,"p3:kojiki-yomi","p3:ymir-body")["sharedMotifs"],
                 "Independent witnesses returned a false shared motif")

            timeline = knowledge.timeline(db, from_year=-1350, to_year=-1340,
                                          dataset="religious-timelines", region="Middle and Upper Egypt",
                                          evidence="inscription", visibility="public")
            must([row["id"] for row in timeline] == ["p3:period-aten-reform"],
                 "Timeline date overlap or evidence filter is incorrect")
            protected = knowledge.timeline(db, from_year=1790, to_year=1800, visibility="metadata-only")
            must(any(row["id"] == "p3:period-hawaiian-heiau" and "coordinates" not in row for row in protected),
                 "Timeline omitted public context or exposed restricted locations")

            must(knowledge.neighbors(db,"p3:divine-combat","shares-motif-with","conceptual-similarity"),
                 "Phase III motif relationships missing")
            must(db.execute("PRAGMA foreign_key_check").fetchall()==[],"SQLite graph foreign keys")
            must(knowledge.neighbors(db,"myth:enoch-watchers","shares-motif-with","conceptual-similarity"),
                 "documented cross-cultural motif comparison")
            must(not knowledge.neighbors(db,"myth:enoch-watchers","influenced-by"),"motif assigned historical influence")

            # Exercise the fallback with a real, cleared scripture line. Require full Ang coverage by default.
            payload=folder/"source.jsonl.gz"
            with gzip.open(payload,"wt",encoding="utf-8") as handle:
                handle.write(json.dumps({"ang":1,"sequence":1,"gurmukhi":source["text"]},ensure_ascii=False)+"\n")
            args=(payload,folder/"private.sqlite","test subset",source["url"],"Bundled original Gurmukhi")
            try:
                import_private(*args)
            except ValueError as error:
                must("Missing 1429 Angs" in str(error),"unexpected coverage result")
            else:
                raise AssertionError("partial input passed the default coverage check")
            private=import_private(*args,allow_partial=True)
            must(private["passages"]==1 and private["missingAngs"]==1429,"private import result")
            local=library.open_db(args[1])
            try:
                must(library.citation(local,"private-sggs/ang-0001/1")["text"]==source["text"],
                     "private scripture changed")
                try:
                    library.ingest(local)
                except ValueError:
                    pass
                else:
                    raise AssertionError("public ingestion replaced a private library")
            finally:
                local.close()
            spec=json.loads((library.ROOT/"religious-calendars/fictional-example.json").read_bytes())
            dates=generate(spec,8)
            must(dates[0]["civilDate"]=="2032-01-01","incorrect civil epoch")
            must([r["year"] for r in dates if r["id"]=="extra-light"]==[4,8],"incorrect leap recurrence")
            must(all(r["weekday"]=="Still" for r in dates if r["id"]=="lantern-work"),"incorrect weekday recurrence")
            spec["startYear"]=99
            must(not any(r["id"]=="extra-light" for r in generate(spec,2)),"incorrect century skip")
            spec["startYear"]=399
            must(any(r["id"]=="extra-light" and r["year"]==400 for r in generate(spec,2)),"incorrect leap restoration")
        finally:
            db.close()
        # This is the actual SQLite on disk, including the FTS and graph indexes built above.
        return dict(ingestion="pass",unchangedImport="pass",indexedRecords=indexed["records"],
                    sqliteWithFtsAndGraphBytes=db_path.stat().st_size,keywordRetrieval="pass",
                    passageAndAng="pass",ragContextLabeling="pass",graphForeignKeys="pass",
                    motifComparison="pass",privateImport="pass",calendar="pass",
                    graph=graph,android=android_packs.build(packs))


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--packs",type=Path,required=True)
    opt=cli.parse_args()
    print(json.dumps(execute(opt.packs),ensure_ascii=False,indent=2))
