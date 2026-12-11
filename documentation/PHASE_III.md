# Phase III regional knowledge library

The first Phase III release adds researched records for 17 regional datasets and eight thematic datasets, plus four historical volumes of Egyptian inscriptions. Existing Phase I and II content remains available.

## Coverage in this release

| Area | Records and witnesses |
|---|---|
| Mesopotamia | Sumerian city traditions, Babylonian and Assyrian cult, 14 pantheon profiles, five narrative summaries, and three documented comparative motifs. The Oxford ETCSL references cover Inana’s descent, Enki and the World Order, Lugal-e and the Sumerian flood narrative. The previously bundled King Enūma Eliš is cross-referenced. |
| Near East and Cyprus | Hattusha, Late Bronze Age Ugarit, Punic Carthage and public archaeological context for Palaipaphos. |
| Egypt and northeastern Africa | Old Kingdom funerary architecture, Thebes, Amarna and Aksum. Four historical Breasted volumes contain searchable inscription translations and editorial material from the First through Twenty-Sixth Dynasties within the scope of his selection. |
| The Americas | Teotihuacan, Palenque, Chavín, Tiwanaku and imperial Inca contexts, with separate public records for Haudenosaunee, Mapuche, and Taíno contexts. |
| Africa and the Atlantic | Public research records for Yorùbá, Akan and Haitian Vodou. |
| Europe and Asia | Etruscan cult, historical Tengri, Evenki, Indus and Moenjodaro, late Shang divination, Angkor and Champa. |
| Oceania and prehistoric evidence | Public Rapa Nui and Māori context. Four separate prehistoric records describe observation and interpretation at Göbekli Tepe, Çatalhöyük, Newgrange and Stonehenge. |
| Historical and living movements | Manichaean history and contemporary Mandaean communities are treated separately. |

Historical translations retain early scholarly conventions and OCR defects. Verify quotations against the original scans. ETCSL, UNESCO, Britannica, university and community websites supply edition or catalogue references. The release includes original summaries and does not redistribute their prose, photographs or complete datasets. ORACC's public endpoints returned HTTP 503 during this work. CDLI catalogue pages were accessible. No ORACC or CDLI corpus was copied.

## Evidence, permissions and retrieval

Phase III records carry a stable ID, provenance, period, region, evidence class, qualitative confidence, limitations and an access policy. Confidence describes the scope of support for the documented statement. It does not measure biocultural authority or assign a probability to beliefs. Community-focused entries use metadata-only scope. They omit restricted narratives, coordinates and ritual instructions. No Traditional Knowledge or Biocultural Labels were assigned. See the [Local Contexts overview](https://localcontexts.org/labels/traditional-knowledge-labels/) and the [schema](../data-schemas/phase-iii-entry.schema.json).

Search and graph exploration use the existing Python index. Regional sources can be selected by dataset path, for example `belief:ancient-religions/mesopotamia`. Retrieved contexts expose evidence, limitations and access metadata. Android packs map the same regional paths to stable, hyphenated pack IDs. Geographic labels refer to broad public regions and are suitable for textual filtering. A GIS gazetteer, coordinates and a comprehensive timeline remain open.

## Remaining scope

The proposed counts are expansion targets. This release adds focused profiles and archaeological records, with most requested traditions and subtopics still requiring independent research. The release does not add complete modern Akkadian or Sumerian corpora, a licensed Baal Cycle, Indigenous oral collections, or the requested body of Egyptian-language texts. Further original-language editions, non-Greco-Roman folklore expansion, myth and pantheon coverage, institutional studies, timelines and artwork remain open. Obtain community authorization before adding restricted site or narrative details. Claim-level editorial review, live generative workflows and native Android testing remain pending.

## Original-language expansion

The second Phase III release adds pinned Universal Dependencies treebanks for pre-Coptic Egyptian, Akkadian and Hittite. The Egyptian license covers the text as well as the annotations. Its 3,764 records include 3,714 tagged with a Pyramid Text spell, with monarch, section, genre and transcription metadata where supplied. The remaining records represent other Egyptian texts, including several stages of the language. The two Akkadian datasets add 1,975 royal-inscription sentences, and the Hittite sample adds 136 records. See the [edition catalogue](../sacred-texts/editions.json) for exact coverage and licences.

The release also adds 15 public archaeological site records and four inscription records that point to exact passages in these editions. These extend coverage in Anatolia, the Levant, Arabian and Nubian historical contexts, Cyprus, Mesoamerica, South America, Europe, Southeast and East Asia, Central Asia, and Micronesia. Regional sources continue to distinguish archaeological evidence from retrospective interpretation.

## Third regional release

The third release focuses on additional ancient script and literature alongside targeted regional coverage. The Akkadian MCONG extracts add 540 explicit text fields across Anzû, Bārûtu and Neo-Assyrian prophecies. Their original document identifiers distinguish three Anzû witnesses, three Bārûtu witnesses and eleven prophecy witnesses. The selection excludes synthetic examples and other unselected treebank content. Exact repeated fields within a manuscript are removed while witness-specific text remains searchable.

Langdon’s 1915 Sumerian publication adds a preserved scan and historical OCR. Its title reflects an early interpretation of the composition now studied as *Enki and Ninḫursaĝa*. The Oxford edition is cited separately. Neither the title nor the OCR is used to infer a historical Sumerian doctrine of the fall of humanity.

The new knowledge entries cover Elam, Urartu, Lycia, Phrygia, Thracian and Scythian evidence, Mitla and Moche, Zhou, Ājīvika and Donatist movements, living Samaritan, Druze and Yazidi communities, Kongo and Fon, and public history for Puʻukoholā Heiau. Community-focused entries have metadata-only access. The larger coverage, community permissions and technical gaps listed above remain open.

## Chronology and evidence queries

Fifteen dated research records connect existing records to approximate evidence windows, including Sumerian city traditions, Aten reform, Shang royal divination, Classic Maya, Inca, Ryūkyū and public Hawaiian history. A date window is scoped to the described evidence. It does not set the beginning or end of a culture. The chronology preserves evidence classification, provenance, uncertainty, geographic context and access policy. The timeline CLI can query either the local knowledge graph or an installed pack database using date overlap, dataset, region, evidence and visibility. Community metadata omits coordinates.

## Comparative motif queries

Three paired examples now have documented motif links and a reproducible query. Flood survival connects the Eridu and Genesis witnesses with a separately cited Deucalion and Pyrrha comparison. Passage between the living and the dead links the Sumerian descent and the Kojiki Yomi episode. The body and cosmos comparison links the Rigvedic Puruṣa hymn and the Norse verse about Ymir. The query returns the witness-specific evidence and source citations. These links support literary comparison without asserting common origin.

## Epigraphy, material evidence, and public geography

This release indexes 1,328 Khmer and 308 Nusantara inscriptions from pinned ERC DHARMA revisions. The exact document-level licence is CC BY-SA 4.0. Original TEI files preserve individual editor credit, spelling, date, and editorial apparatus. Search records cover only the edition elements and mark gaps and supplied or uncertain lettering. Each archive identifies excluded files and why they were excluded. These include malformed XML, different or absent document-level terms, and files without indexed text, a title or a named editor.

The Cleveland Museum of Art collection adds 35 artefact records and eight CC0 collection photographs. Original catalogue attribution and uncertainty are retained. The collection photographs are resized museum works. Six Indigenous public governance records use community self-descriptions with metadata-only access. They do not supply ceremonial descriptions or represent authorization to republish restricted knowledge.

Ten single-point public archaeological property locations drawn from the UNESCO World Heritage List are rounded to 0.1 degrees. Use `python resource-library/knowledge.py --db god-knowledge.sqlite site-map` to export GeoJSON. This is a coarse public-area map with citation pointers. Metadata-only records and precise or unclassified positions are excluded.
