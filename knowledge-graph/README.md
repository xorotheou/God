# Belief knowledge graph

The Python resource library imports the domain entry datasets, the source registry and `edges.jsonl` into the tables defined in [schema.sql](schema.sql). Entries and edges have stable IDs, revisions and source provenance. Edges classify historical claims, explicit reference relationships, conceptual comparisons and speculative comparisons separately. Similarities between narratives do not establish an influence.

Use `python resource-library/knowledge.py --help` for validation and neighborhood lookup. Citation IDs lead to the relevant source revision and any pinned passage locator. Revision values identify the current record and Git preserves the published revision history. The graph remains incomplete across entity types and world regions.

## Phase III

Regional datasets use `p3:` IDs and cite stable source IDs. Relationships point to indexed entities and retain their evidence class. `shares-motif-with` identifies conceptual similarity. `appears-in` identifies the textual witness for a figure. `documented-at`, `documented-during` and `archaeologically-associated-with` carry the stated archaeological or textual scope. Community metadata retains access restrictions in search and retrieval. [Phase III scope](../documentation/PHASE_III.md)

## Timeline research

After indexing, use `python resource-library/knowledge.py --db god-knowledge.sqlite timeline --from-year -1400 --to-year -1300`. Add dataset, region, evidence or visibility filters as needed. Date ranges use signed historical year numbers, with negative values for BCE. Results include any documented date window overlapping the inclusive query bounds. The source citation, access policy and precision accompany each record. Date windows describe the selected evidence and leave sites or traditions undated when appropriate.

The same command supports `--installed-pack` against the `library.sqlite` in an installed pack. For that mode, the optional dataset filter uses the pack ID. The chronology pack ID is `belief-religious-timelines`.

## Compare two textual witnesses

Run `python resource-library/knowledge.py --db god-knowledge.sqlite compare-motifs p3:eridu-flood p3:genesis-flood` after indexing. The command returns each witness, their explicitly shared motif nodes, separately cited relationships for each witness, and the matching source records. Empty results mean no shared motif is currently recorded for that pair. The query draws only on `shares-motif-with` relationships classified as conceptual similarity. It does not infer a line of transmission or a historical connection.
