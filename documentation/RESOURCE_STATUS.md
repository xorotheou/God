# Production resource status

## Phase III regional release

The current library bundles 107 editions and 211,844 religious-text records. The knowledge graph has 4,826 nodes and 4,224 relationships. The 73 offline packs total 28,529,643 compressed bytes. See [Phase III scope](PHASE_III.md) and the [completion report](../resource-completion.json).

## Phase II resource release

The final Phase II release bundled 95 editions with 204,697 scripture and religious-literature records. The knowledge library has 4,185 entries and 4,613 graph nodes connected by 4,147 edges. Seventeen knowledge datasets, 18 additional SVGs and the fictional creation templates are included. The broader corpus is still in progress.

The measured desktop SQLite index is 400,134,144 bytes. The 46 modular Android packs total 26,678,456 compressed bytes. Package sizes and versions are in the [Android pack index](ANDROID_PACK_INDEX.json). Native Room integration and device measurements are pending.

See [Phase II coverage](PHASE_II.md), the [edition catalogue](../sacred-texts/editions.json), the [licence register](../sacred-texts/licence-register.md) and the [completion report](../resource-completion.json).

## Phase I snapshot

The following figures and scripture gaps describe Phase I. Use the Phase II coverage and edition catalogue for the current release.

The repository includes an offline resource library and a reproducible integrity audit. Production clearance remains open for the items below. [Completion report](../resource-completion.json) · [File manifest](../resource-manifest.json)

## Sacred texts

| Requested resource | Bundled scope | Open work |
| --- | --- | --- |
| Bible | Publisher's full ecumenical World English Bible Classic, plus the Open Scriptures Hebrew Bible and Tischendorf-based Greek New Testament. | Other original-language witnesses are outside this release. |
| Quran | Complete Tanzil Uthmani Arabic, with literal verse strings and full notice. Complete historical Rodwell English edition. | Other readings and modern translations have separate rights. |
| Book of Mormon | All 15 books and 6,604 numbered verses from Gutenberg #17. Source retains the front matter. | Exact print ancestor of this Gutenberg transcription remains unspecified by the digital publisher. |
| Torah and Tanakh | Complete Open Scriptures Hebrew Bible, based on the Westminster Leningrad Codex. Its Torah comprises the first five books. | Additional manuscript traditions are outside this edition. |
| Bhagavad Gita | Arnold's 18 chapters and the Gita API 18-chapter Sanskrit witness with 701 numbered verse records. | Further critical and manuscript collation is pending. |
| Upanishads | Paramananda’s Isa, Katha and Kena; Müller’s Kena, Katha, Mundaka and Prashna; original Sanskrit Īśa and Māṇḍūkya. | Other major Upanishads, including the complete Sanskrit Chāndogya and Bṛhadāraṇyaka, remain pending. |
| Selected Vedas | Rigveda Book 1 hymns 1–10 in original Vedic Sanskrit and Griffith’s English. | Selections from the Sāmaveda, Yajurveda and Atharvaveda remain pending. |
| Dhammapada | Müller English text covers verses 1–423, including combined passages. Bilara Pali and Sujato English cover all 26 chapters in edition-specific segments. | Müller introductions, notes and index were omitted upstream. |
| Buddhist sutras | Fifteen complete early discourses in Pali and Sujato English, Gemmell’s Diamond Sutra, and the 28-chapter Classical Chinese Lotus Sutra alongside Soothill’s abridged English rendering. | A complete English Lotus translation and other Sanskrit, Chinese and Tibetan witnesses remain pending. |
| Tao Te Ching | Complete Legge translation and all 81 chapters of the Classical Chinese Fu Yi recension. | Edition collation against other witnesses is pending. |
| Zhuangzi | All 33 chapters in Giles English and Classical Chinese Wikisource transcriptions. | Text-critical review of variants is pending. |
| Analects | All 20 books in Legge's bilingual edition and the Classical Chinese Wikisource text. | Transcription variants remain edition-specific. |
| Guru Granth Sahib | Source reference only. | The candidate distributor's MIT licence expressly excludes scripture data. A cleared, complete Gurmukhi transcription or licensed translation is required. |
| Avesta | Latin-script Avestan transcriptions of all 22 Vendidad and 24 Visperad divisions, with upstream abbreviations, and Darmesteter’s English Vendidad I–III. | The full Avesta remains unavailable. The Yasna candidate carries a separate copyright notice. Other collections and English Vendidad IV–XXII need clearance or collation. |
| Ancient Egyptian religious texts | Full Gutenberg transcription of Renouf and Naville’s 1904 Book of the Dead edition, with a byte-identical illustrated HTML archive. | Hieroglyphic figures are available in the illustrated archive; their glyphs are still unindexed. Pyramid and Coffin Texts and separate original-language editions remain pending. |
| Ancient Greek religious texts | All 33 Homeric Hymns in Evelyn-White English and Greek Perseus TEI, plus the Greek Theogony, Works and Days and Shield of Heracles with line locators. | The Orphic Hymns and other collections remain outside this selection. |
| Norse Eddas | Both volumes of Bellows’s Poetic Edda and the Norrœna Society Thorpe and Blackwell volume. | The latter includes selected Prose Edda material. A complete Prose Edda and original Old Norse editions remain pending. |

Each edition lists its exact source, edition scope, attribution, rights and checksums. The validator checks passage rows against the pinned source. It recognizes the publisher's upstream numbering in the packaged Bible and marks upstream blanks explicitly. Historical public-domain assertions for Gutenberg editions apply to the United States. The original book front and back matter, including Gutenberg's licence, remains in each source. [Edition catalogue](../sacred-texts/editions.json) · [Licence register](../sacred-texts/licence-register.md)

## Comparative religion

The catalogue has 47 traditions across Ninian Smart's seven dimensions. Its citations distinguish scholarly references, reference encyclopedia entries and institutional self-descriptions. Source checks verify reference accessibility. Independent claim-level corroboration and field-by-field editorial review remain pending, especially where a single reference entry gives uneven coverage of cosmology, afterlife, schisms and internal diversity. [Catalogue](../religion-profiles/catalogue.json)

## Demonstrations and art

The five original project folders contain 12-chapter scriptures, 15-page A5 PDFs, constitutions, governance procedures, calendars, prayers, hymn lyrics, glossaries, and machine-readable and Mermaid doctrine graphs. The original short books and example fixtures remain in their original paths. The original SVG collection contains 64 icons, 30 geometry designs, 20 landscapes, 20 sanctuaries, 20 sacred objects, 15 cover templates, 12 banners and 10 manuscript ornament collections. [Fictional projects](../example-religions/) · [Visual manifest](../visual-assets/manifest.json)

The six pre-existing UI examples are described in the existing UI README. The source PNGs were absent from the base checkout and still require transfer. [UI examples](../UI%20examples/README.md)

## Retrieval and validation

The Python tools index scripture, comparative material and fictional chapters into local SQLite. The tools support incremental ingestion, FTS5, optional local semantic vectors, comparison, stable citations, branch snapshots and explicit scoped proposition checks. The RAG interface accepts an injected text-generation provider. Semantic models are installed independently. An English model and a multilingual model can both generate and search vectors. Modeled-proposition detection covers explicit contradictions. Full multilingual ranking evaluation, live LLM integration and theological inference over unstructured doctrine remain open. [Tool instructions](../resource-library/README.md)
