# GOD offline resource library

Python 3.11 or newer and SQLite with FTS5 are sufficient for indexing, citation lookup, keyword search and doctrine operations. Poppler's `pdfinfo` and `pdftotext` are used by the validator. Install ReportLab only when rebuilding the demonstration PDFs.

```sh
python resource-library/library.py ingest
python resource-library/library.py search "mercy and judgment" --source web-classic
python resource-library/library.py cite 'tanzil-uthmani/1:1'
python resource-library/library.py compare doctrinal theravada mahayana
python resource-library/library.py search "letter" --source fiction:second-revelation
python resource-library/validate.py
```

`--db` takes a path before the command. Ingestion uses one transaction and replaces only changed sources. Removed editions are pruned on the next ingest. Hashes include edition metadata and dataset contents. Source queries use edition IDs, `profile:<id>`, or `fiction:<id>`. Keyword search uses SQLite's Unicode tokenizer and uses exact substring matching for Han-script queries. Chinese word segmentation is pending.

## Semantic search

Install the optional [dependencies](semantic-requirements.txt) and obtain the Apache-2.0 [all-MiniLM-L6-v2 model](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2) at revision `1110a243fdf4706b3f48f1d95db1a4f5529b4d41`. On AVX2 hardware download `onnx/model_quint8_avx2.onnx` as `model.onnx` and retain `tokenizer.json` from the model root in the same folder. Other hardware can use the appropriate MiniLM ONNX export. The tested AVX2 model SHA-256 is `b941bf19f1f1283680f449fa6a7336bb5600bdcd5f84d10ddc5cd72218a0fd21`; tokenizer SHA-256 is `be50c3628f2bf5bb5e3a7f17b1f74611b2561a3a27eeab05e5aa30f411572037`.

```sh
python -m pip install -r resource-library/semantic-requirements.txt
python resource-library/library.py --model /path/to/minilm embed
python resource-library/library.py --model /path/to/minilm search "acting without attachment" --source gita-arnold
```

`embed --source EDITION_ID` limits vector generation to one source. The encoder normalizes mean-pooled token representations, and search ranks available chunks by cosine similarity. Fingerprints identify the model used by the SQLite database. Changed sources invalidate only their vectors; changing the encoder replaces all vectors. Once the files are local, indexing and retrieval run without network access. The model was trained mainly for English semantic similarity. Alternatively, use the Apache-2.0 [paraphrase-multilingual-MiniLM-L12-v2 model](https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2) at revision `e8f8c211226b894fcb81acc59f3b34ba3efd5f42` with the same model layout. Its tested AVX2 model SHA-256 is `98a01d88b7de996cdea58c32ca71208c09968d143798814b2ea09d3439dc334f` and tokenizer SHA-256 is `2c3387be76557bd40970cec13153b3bbf80407865484b209e655e5e4729076b8`. Ancient-language and cross-language ranking quality has not been evaluated across the library.

## Bounded generation and doctrine

Import `library.generate` and pass a completion callback that takes system instructions and a JSON evidence payload, then returns a JSON object with `answer` and `citationIds`. The library retrieves short excerpts within the character budget, marks fictional records and rejects output that cites IDs outside the returned context. A provider adapter can use a local model. Citation ID validation establishes provenance; evaluating whether a generated conclusion follows from its sources remains a separate editorial task.

`seed-fiction unwritten` creates the demonstration doctrine after ingestion. `branch unwritten my-branch --changes changes.json` stores a parent snapshot and inherits unspecified entries. The optional JSON maps parent doctrine IDs to actions. A modified entry needs `action: "modify"`, a `rationale`, `body`, and revised `assertions`. It enters the child as a draft. Rejections need a rationale. Every inherited or modified record includes the original project, ID and revision. `doctrine FILE` creates a new revision from a JSON doctrine entry using the existing doctrine schema. An optional `assertions` array takes objects with a stable `proposition` string, boolean `truth`, and optional `scope` string. `contradictions PROJECT` reports canon records asserting opposite values for the same proposition and scope. The detector depends on explicitly curated propositions.

## Rebuild and audit

```sh
python resource-library/prepare.py
python resource-library/illustrate.py
python resource-library/render_books.py
python resource-library/validate.py --write-manifest
python resource-library/validate.py --links --output /tmp/god-validation.json
```

Use `--write-manifest` after intentional resource changes. The default compares the Git checkout with the committed SHA-256 manifest. The completion report records the executed release audit and outstanding work. Source accessibility and textual support remain distinct review tasks.
