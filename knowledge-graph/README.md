# Belief knowledge graph

The Python resource library imports the domain entry datasets, the source registry and `edges.jsonl` into the tables defined in [schema.sql](schema.sql). Entries and edges have stable IDs, revisions and source provenance. Edges classify historical claims, explicit reference relationships, conceptual comparisons and speculative comparisons separately. Similarities between narratives do not establish an influence.

Use `python resource-library/knowledge.py --help` for validation and neighborhood lookup. Citation IDs lead to the relevant source revision and any pinned passage locator. Revision values identify the current record and Git preserves the published revision history. The graph remains incomplete across entity types and world regions.
