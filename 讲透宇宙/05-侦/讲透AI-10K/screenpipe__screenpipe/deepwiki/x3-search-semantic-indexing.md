<!-- source: DeepWiki mcp.deepwiki.com · repo screenpipe/screenpipe · extra page Search & Semantic Indexing · fetched 2026-11-19 -->

# Search & Semantic Indexing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/screenpipe-app-tauri/components/settings/__tests__/compact-markdown.test.tsx](apps/screenpipe-app-tauri/components/settings/__tests__/compact-markdown.test.tsx)
- [apps/screenpipe-app-tauri/components/ui/multi-select.tsx](apps/screenpipe-app-tauri/components/ui/multi-select.tsx)
- [apps/screenpipe-app-tauri/lib/frame-thumbnails.test.ts](apps/screenpipe-app-tauri/lib/frame-thumbnails.test.ts)
- [apps/screenpipe-app-tauri/lib/frame-thumbnails.ts](apps/screenpipe-app-tauri/lib/frame-thumbnails.ts)
- [apps/screenpipe-app-tauri/lib/hooks/use-sql-autocomplete.tsx](apps/screenpipe-app-tauri/lib/hooks/use-sql-autocomplete.tsx)
- [apps/screenpipe-app-tauri/src-tauri/src/audio_exclusions.rs](apps/screenpipe-app-tauri/src-tauri/src/audio_exclusions.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/icons.rs](apps/screenpipe-app-tauri/src-tauri/src/icons.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/server.rs](apps/screenpipe-app-tauri/src-tauri/src/server.rs)
- [crates/screenpipe-audio-eval/src/bin/pipeline_replay.rs](crates/screenpipe-audio-eval/src/bin/pipeline_replay.rs)
- [crates/screenpipe-audio/examples/exclusion_probe.rs](crates/screenpipe-audio/examples/exclusion_probe.rs)
- [crates/screenpipe-db/benches/search_accuracy.rs](crates/screenpipe-db/benches/search_accuracy.rs)
- [crates/screenpipe-db/src/db/accessibility.rs](crates/screenpipe-db/src/db/accessibility.rs)
- [crates/screenpipe-db/src/db/elements.rs](crates/screenpipe-db/src/db/elements.rs)
- [crates/screenpipe-db/src/db/frames.rs](crates/screenpipe-db/src/db/frames.rs)
- [crates/screenpipe-db/src/db/memories.rs](crates/screenpipe-db/src/db/memories.rs)
- [crates/screenpipe-db/src/db/search.rs](crates/screenpipe-db/src/db/search.rs)
- [crates/screenpipe-db/src/db/tests.rs](crates/screenpipe-db/src/db/tests.rs)
- [crates/screenpipe-db/src/db/text_positions.rs](crates/screenpipe-db/src/db/text_positions.rs)
- [crates/screenpipe-db/src/migrations/20260415000000_frames_fts_external_content.sql](crates/screenpipe-db/src/migrations/20260415000000_frames_fts_external_content.sql)
- [crates/screenpipe-db/src/migrations/20260616120000_speaker_filter_autocomplete_indexes.sql](crates/screenpipe-db/src/migrations/20260616120000_speaker_filter_autocomplete_indexes.sql)
- [crates/screenpipe-db/src/migrations/20260702000000_add_frames_snapshot_pending_index.sql](crates/screenpipe-db/src/migrations/20260702000000_add_frames_snapshot_pending_index.sql)
- [crates/screenpipe-db/src/text_normalizer.rs](crates/screenpipe-db/src/text_normalizer.rs)
- [crates/screenpipe-db/tests/audio_segment_search_test.rs](crates/screenpipe-db/tests/audio_segment_search_test.rs)
- [crates/screenpipe-db/tests/db.rs](crates/screenpipe-db/tests/db.rs)
- [crates/screenpipe-db/tests/fts_contention_test.rs](crates/screenpipe-db/tests/fts_contention_test.rs)
- [crates/screenpipe-db/tests/fts_dots_test.rs](crates/screenpipe-db/tests/fts_dots_test.rs)
- [crates/screenpipe-db/tests/heavy_read_test.rs](crates/screenpipe-db/tests/heavy_read_test.rs)
- [crates/screenpipe-db/tests/keyword_search_accessibility_test.rs](crates/screenpipe-db/tests/keyword_search_accessibility_test.rs)
- [crates/screenpipe-db/tests/query_plan_test.rs](crates/screenpipe-db/tests/query_plan_test.rs)
- [crates/screenpipe-db/tests/search_ocr_snapshot_test.rs](crates/screenpipe-db/tests/search_ocr_snapshot_test.rs)
- [crates/screenpipe-db/tests/tag_autocomplete_query_test.rs](crates/screenpipe-db/tests/tag_autocomplete_query_test.rs)
- [crates/screenpipe-db/tests/tag_filter_bench.rs](crates/screenpipe-db/tests/tag_filter_bench.rs)
- [crates/screenpipe-db/tests/timeline_frameless_audio_test.rs](crates/screenpipe-db/tests/timeline_frameless_audio_test.rs)
- [crates/screenpipe-engine/src/routes/elements.rs](crates/screenpipe-engine/src/routes/elements.rs)
- [crates/screenpipe-engine/src/routes/response_format.rs](crates/screenpipe-engine/src/routes/response_format.rs)
- [crates/screenpipe-engine/src/routes/retranscribe.rs](crates/screenpipe-engine/src/routes/retranscribe.rs)
- [crates/screenpipe-engine/src/routes/speakers.rs](crates/screenpipe-engine/src/routes/speakers.rs)
- [crates/screenpipe-engine/tests/endpoint_test.rs](crates/screenpipe-engine/tests/endpoint_test.rs)
- [crates/screenpipe-engine/tests/tags_test.rs](crates/screenpipe-engine/tests/tags_test.rs)

</details>



## Purpose and Scope

The search and semantic indexing subsystem provides fast, multi-modal retrieval across all captured user context in Screenpipe, including optical character recognition (OCR) text from frames, audio transcriptions, input events, UI accessibility elements, and user-defined memories. This subsystem spans relational SQLite tables, FTS5 virtual keyword indexes, external content table triggers, text normalization filters, query planners, and the `screenpipe-semantic` crate for vector embeddings and semantic trees.

Sources: [crates/screenpipe-db/src/db/search.rs:1-60](), [crates/screenpipe-db/tests/query_plan_test.rs:1-35]()

---

## FTS5 Keyword Search & Text Normalization

Screenpipe implements full-text keyword search via SQLite's `FTS5` extension. To optimize storage footprint and avoid data duplication, FTS5 tables are configured as **external content tables** referencing the primary relational tables (`frames`, `audio_transcriptions`, etc.).

### Text Normalization Pipeline
Before content is committed to FTS5 or relational storage, raw strings pass through a text normalization pipeline (`screenpipe-db::text_normalizer`). This phase strips control characters, normalizes Unicode whitespace, handles multi-script case folding, and strips noise artifacts common in raw OCR outputs and STT transcriptions.

### External Content FTS5 Schema & Triggers
External content FTS5 tables avoid duplicating table content by pointing directly to rowids of base tables, synchronized via SQLite `AFTER INSERT` and `AFTER UPDATE` triggers.

```mermaid
graph TD
    sub5["RawCaptureData"] -->|Normalize| sub6["TextNormalizer"]
    sub6 -->|Insert Row| sub1["framesTable"]
    sub1 -->|Trigger| sub2["FramesFtsVirtualTable"]
    sub3["AudioTranscriptionsTable"] -->|Trigger| sub4["AudioFtsVirtualTable"]
    sub2 -->|Match Query| sub7["DatabaseManagerSearch"]
    sub4 -->|Match Query| sub7

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Diagram 1: Data flow from raw capture ingestion to FTS5 external content synchronization and search execution.*

Sources: [crates/screenpipe-db/src/migrations/20260415000000_frames_fts_external_content.sql:1-45](), [crates/screenpipe-db/src/db/search.rs:60-120]()

---

## Query Plans & Performance Engineering

Hot-path search queries in Screenpipe are verified using deterministic SQLite execution plans (`EXPLAIN QUERY PLAN`) rather than wall-clock benchmarks. Test suites explicitly assert that queries utilize index lookups (`SEARCH`) instead of full table scans (`SCAN TABLE`).

### Hot-Path Query Optimizations
1. **Time-Bounded Window Scans**: Searches enforce `start_time` and `end_time` filters bound to timestamp indexes on `frames` and `audio_transcriptions`.
2. **Lightweight Search Projections**: For API and remote consumers, `search_with_tags_ordered_lightweight` avoids reading multi-megabyte `text_json` bounding box payloads from SQLite.
3. **Connection Pool Management**: Heavy OCR scans are guarded by a semaphore in `DatabaseManager` to prevent connection pool starvation during concurrent pipe execution.

```mermaid
graph TD
    sub1["APIQueryEndpoint"] -->|Call| sub2["DatabaseManagerSearchWithTags"]
    sub2 -->|Check Time Bounds| sub3["FramesTimestampIndex"]
    sub2 -->|Evaluate FTS5| sub4["FramesFtsVirtualTable"]
    sub3 -->|Fetch Rowids| sub5["SqliteConnectionPool"]
    sub4 -->|Fetch Rowids| sub5
    sub5 -->|Return Projection| sub6["SearchResultVector"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Diagram 2: Query execution routing through `DatabaseManager` combining timestamp indexes and FTS5 matches.*

Sources: [crates/screenpipe-db/tests/query_plan_test.rs:70-175](), [crates/screenpipe-db/src/db/search.rs:174-215]()

---

## The `screenpipe-semantic` Crate & Memory Stores

While FTS5 handles exact and fuzzy keyword matching, semantic recall and higher-level agentic context are managed by the `screenpipe-semantic` crate and the relational `memories` table.

### Memories Table & JSON Tagging
The `memories` table stores synthesized notes, user summaries, and high-level agentic outputs alongside a JSON-serialized `tags` column. Tag autocomplete queries leverage `json_each` to aggregate tag distributions across vision, audio, and memory stores.

### Semantic Tree Building & Projections
The `screenpipe-semantic` crate provides builders (`SemanticTreeBuilder`, `ValidatedProjection`) that assemble hierarchical context trees for AI consumption, subject to strict output budgets (`OutputBudget`, `TreeBudget`) and platform scopes (`ParserScope`).

Sources: [crates/screenpipe-engine/tests/endpoint_test.rs:15-30](), [crates/screenpipe-db/tests/tag_autocomplete_query_test.rs:1-45]()

---

## Tag Autocomplete & Multi-Modal Union Search

To power multi-modal interfaces (such as `useSqlAutocomplete` and chat filters), Screenpipe unifies tag lookup and filtering across vision junction tables (`vision_tags`), audio junction tables (`audio_tags`), and JSON memory tags.

- **Autocomplete API**: `GET /tags/autocomplete` executes a consolidated query uniting counts from all three domains while safely guarding against malformed JSON or empty tag strings.
- **Ordered Pagination**: Pagination offsets are applied strictly at the SQL query layer (`LIMIT` / `OFFSET`) to prevent redundant skipping in Rust code.

Sources: [apps/screenpipe-app-tauri/lib/hooks/use-sql-autocomplete.tsx:1-40](), [crates/screenpipe-db/tests/tag_autocomplete_query_test.rs:165-201]()

---

