# Corpus ingestion
Source manifest is a candidate list, not a verified corpus. Download only after verifying edition, licence, territory and redistribution rights. Store original checksum, source URL, translator, language, licence and stable passage identifiers. Parse into JSONL with book/chapter/verse or tradition-specific locator. Never invent missing passages. Build keyword and semantic indexes; retain original text and distinguish paraphrases. Do not bundle restricted editions.
## Bundled editions

`editions.json` is the release catalogue. `sources.json` is the original candidate list. Only edition records marked `bundled` have local source and dataset files. `sourceSha256` hashes the decoded source bytes for gzip-wrapped text and JSON, or the container bytes for ZIP and TAR.GZ archives. The root manifest hashes files as stored in Git. For source selections extracted from Wikisource, the source file includes edition text and pinned revision URLs.

Each `*.jsonl.gz` file is UTF-8 JSON Lines. Its IDs are prefixed with the edition ID. Locators follow chapter, verse, original segment, or edition paragraph divisions as documented per edition. `upstreamBlank` flags a source record that explicitly carries an empty reading. Ancient witness lacunae and upstream verse-number gaps are preserved where present.

Read a dataset with `gzip -dc sacred-texts/corpus/tanzil-uthmani.jsonl.gz`. Rebuild all JSONL from local source files with `python resource-library/prepare.py`.

The illustrated Book of the Dead HTML edition is preserved byte for byte in the ordered `egyptian-renouf-illustrated.zip.part*` files. Reassemble it with `cat sacred-texts/corpus/egyptian-renouf-illustrated.zip.part* > egyptian-renouf-illustrated.zip` and extract into a fresh directory. Its complete ZIP SHA-256 and publisher URL are under `supplementalArchive` in the edition record.
