# GOD — Religion Creator

Android-first creative studio for building fictional religions and publishing original doctrine. Light UI, optional religious branching, sourced research, AI-assisted writing and PDF export. Start with `prompts/00_MASTER_PROMPT.md`, then implement modules 01–15. These are development specifications, not an implemented app. No credentials or private user data belong in this repository.

- [ 00_MASTER_PROMPT ](prompts/00_MASTER_PROMPT.md)
- [ 01_ARCHITECTURE ](prompts/01_ARCHITECTURE.md)
- [ 02_UI_UX ](prompts/02_UI_UX.md)
- [ 03_RELIGION_FRAMEWORK ](prompts/03_RELIGION_FRAMEWORK.md)
- [ 04_THEOLOGY_STUDIO ](prompts/04_THEOLOGY_STUDIO.md)
- [ 05_SCRIPTURE_EDITOR ](prompts/05_SCRIPTURE_EDITOR.md)
- [ 06_RELIGIOUS_BRANCHING ](prompts/06_RELIGIOUS_BRANCHING.md)
- [ 07_RESEARCH_LIBRARY ](prompts/07_RESEARCH_LIBRARY.md)
- [ 08_AI_ENGINE ](prompts/08_AI_ENGINE.md)
- [ 09_DOCTRINE_ANALYSIS ](prompts/09_DOCTRINE_ANALYSIS.md)
- [ 10_LIVE_NEWS ](prompts/10_LIVE_NEWS.md)
- [ 11_RELIGIOUS_IDENTITY ](prompts/11_RELIGIOUS_IDENTITY.md)
- [ 12_INSTITUTIONAL_STRUCTURE ](prompts/12_INSTITUTIONAL_STRUCTURE.md)
- [ 13_PUBLISHING_ENGINE ](prompts/13_PUBLISHING_ENGINE.md)
- [ 14_INTERACTIVE_FEATURES ](prompts/14_INTERACTIVE_FEATURES.md)
- [ 15_TESTING_DEPLOYMENT ](prompts/15_TESTING_DEPLOYMENT.md)
## Production resource library

- [Resource status and remaining gaps](documentation/RESOURCE_STATUS.md)
- [Scripture editions and provenance](sacred-texts/editions.json)
- [Comparative religion catalogue](religion-profiles/catalogue.json)
- [Five fictional demonstrations](example-religions/)
- [Editorial SVG collection](visual-assets/manifest.json)
- [Offline ingestion, search, RAG and validation](resource-library/README.md)
- [SHA-256 file manifest](resource-manifest.json) and [machine-readable completion report](resource-completion.json)

Run `python resource-library/library.py ingest` to build the local SQLite database. Run `python resource-library/validate.py` from a Git checkout to audit the release. The status page records edition coverage and pending production work.

## Phase II belief library

- [Scope and remaining source work](documentation/PHASE_II.md)
- [Knowledge graph](knowledge-graph/)
- [Android resource packs](documentation/ANDROID_RESOURCES.md)
- [External source and permissions register](source-library/availability.json)

## Phase III regional knowledge

[Regional coverage, permissions and remaining scope](documentation/PHASE_III.md)
