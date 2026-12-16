<!-- source: DeepWiki mcp.deepwiki.com · repo comet-ml/opik · extra page Python CLI, Export/Import and Query Language · fetched 2026-11-19 -->

# Python CLI, Export/Import and Query Language

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/opik-documentation/documentation/fern/docs-v2/changelog/2026-09-21.mdx](apps/opik-documentation/documentation/fern/docs-v2/changelog/2026-09-21.mdx)
- [apps/opik-documentation/documentation/fern/docs-v2/faq.mdx](apps/opik-documentation/documentation/fern/docs-v2/faq.mdx)
- [apps/opik-documentation/documentation/fern/docs-v2/observability/export_data.mdx](apps/opik-documentation/documentation/fern/docs-v2/observability/export_data.mdx)
- [apps/opik-documentation/documentation/fern/docs-v2/tracing/advanced/log_multimodal_traces.mdx](apps/opik-documentation/documentation/fern/docs-v2/tracing/advanced/log_multimodal_traces.mdx)
- [sdks/python/src/opik/api_objects/helpers.py](sdks/python/src/opik/api_objects/helpers.py)
- [sdks/python/src/opik/api_objects/opik_query_language.py](sdks/python/src/opik/api_objects/opik_query_language.py)
- [sdks/python/src/opik/api_objects/rest_helpers.py](sdks/python/src/opik/api_objects/rest_helpers.py)
- [sdks/python/src/opik/api_objects/rest_stream_parser.py](sdks/python/src/opik/api_objects/rest_stream_parser.py)
- [sdks/python/src/opik/api_objects/search_helpers.py](sdks/python/src/opik/api_objects/search_helpers.py)
- [sdks/python/src/opik/cli/exports/__init__.py](sdks/python/src/opik/cli/exports/__init__.py)
- [sdks/python/src/opik/cli/exports/all.py](sdks/python/src/opik/cli/exports/all.py)
- [sdks/python/src/opik/cli/exports/dataset.py](sdks/python/src/opik/cli/exports/dataset.py)
- [sdks/python/src/opik/cli/exports/experiment.py](sdks/python/src/opik/cli/exports/experiment.py)
- [sdks/python/src/opik/cli/exports/project.py](sdks/python/src/opik/cli/exports/project.py)
- [sdks/python/src/opik/cli/exports/prompt.py](sdks/python/src/opik/cli/exports/prompt.py)
- [sdks/python/src/opik/cli/exports/utils.py](sdks/python/src/opik/cli/exports/utils.py)
- [sdks/python/src/opik/cli/imports/__init__.py](sdks/python/src/opik/cli/imports/__init__.py)
- [sdks/python/src/opik/cli/imports/all.py](sdks/python/src/opik/cli/imports/all.py)
- [sdks/python/src/opik/cli/imports/dataset.py](sdks/python/src/opik/cli/imports/dataset.py)
- [sdks/python/src/opik/cli/imports/experiment.py](sdks/python/src/opik/cli/imports/experiment.py)
- [sdks/python/src/opik/cli/imports/project.py](sdks/python/src/opik/cli/imports/project.py)
- [sdks/python/src/opik/cli/imports/prompt.py](sdks/python/src/opik/cli/imports/prompt.py)
- [sdks/python/src/opik/cli/imports/utils.py](sdks/python/src/opik/cli/imports/utils.py)
- [sdks/python/src/opik/cli/migrate/_resolver.py](sdks/python/src/opik/cli/migrate/_resolver.py)
- [sdks/python/src/opik/cli/migrate/checkpoint.py](sdks/python/src/opik/cli/migrate/checkpoint.py)
- [sdks/python/src/opik/cli/migrate/datasets/executor.py](sdks/python/src/opik/cli/migrate/datasets/executor.py)
- [sdks/python/src/opik/cli/migrate/datasets/experiments.py](sdks/python/src/opik/cli/migrate/datasets/experiments.py)
- [sdks/python/src/opik/cli/migrate/datasets/planner.py](sdks/python/src/opik/cli/migrate/datasets/planner.py)
- [sdks/python/src/opik/cli/migrate/datasets/resolver.py](sdks/python/src/opik/cli/migrate/datasets/resolver.py)
- [sdks/python/src/opik/cli/migrate/datasets/resume.py](sdks/python/src/opik/cli/migrate/datasets/resume.py)
- [sdks/python/src/opik/cli/migrate/datasets/version_replay.py](sdks/python/src/opik/cli/migrate/datasets/version_replay.py)
- [sdks/python/src/opik/cli/migrate/errors.py](sdks/python/src/opik/cli/migrate/errors.py)
- [sdks/python/src/opik/cli/migrate/main.py](sdks/python/src/opik/cli/migrate/main.py)
- [sdks/python/src/opik/cli/migration_manifest.py](sdks/python/src/opik/cli/migration_manifest.py)
- [sdks/python/tests/e2e/cli/_cascade_comparison.py](sdks/python/tests/e2e/cli/_cascade_comparison.py)
- [sdks/python/tests/e2e/cli/conftest.py](sdks/python/tests/e2e/cli/conftest.py)
- [sdks/python/tests/e2e/cli/test_migrate_dataset_cross_project_cascade_e2e.py](sdks/python/tests/e2e/cli/test_migrate_dataset_cross_project_cascade_e2e.py)
- [sdks/python/tests/e2e/cli/test_migrate_dataset_e2e.py](sdks/python/tests/e2e/cli/test_migrate_dataset_e2e.py)
- [sdks/python/tests/e2e/cli/test_migrate_dataset_evaluate_shape_e2e.py](sdks/python/tests/e2e/cli/test_migrate_dataset_evaluate_shape_e2e.py)
- [sdks/python/tests/e2e/cli/test_migrate_dataset_resume_e2e.py](sdks/python/tests/e2e/cli/test_migrate_dataset_resume_e2e.py)
- [sdks/python/tests/e2e/cli/test_migrate_test_suite_e2e.py](sdks/python/tests/e2e/cli/test_migrate_test_suite_e2e.py)
- [sdks/python/tests/e2e/test_cli_import_export.py](sdks/python/tests/e2e/test_cli_import_export.py)
- [sdks/python/tests/unit/api_objects/dataset/test_rate_limit_retry.py](sdks/python/tests/unit/api_objects/dataset/test_rate_limit_retry.py)
- [sdks/python/tests/unit/api_objects/test_opik_query_language.py](sdks/python/tests/unit/api_objects/test_opik_query_language.py)
- [sdks/python/tests/unit/api_objects/test_rest_stream_parser.py](sdks/python/tests/unit/api_objects/test_rest_stream_parser.py)
- [sdks/python/tests/unit/api_objects/test_search_helpers.py](sdks/python/tests/unit/api_objects/test_search_helpers.py)
- [sdks/python/tests/unit/cli/_migrate_helpers.py](sdks/python/tests/unit/cli/_migrate_helpers.py)
- [sdks/python/tests/unit/cli/test_attachments.py](sdks/python/tests/unit/cli/test_attachments.py)
- [sdks/python/tests/unit/cli/test_export_dataset_prompt_errors.py](sdks/python/tests/unit/cli/test_export_dataset_prompt_errors.py)
- [sdks/python/tests/unit/cli/test_export_project_rate_limiting.py](sdks/python/tests/unit/cli/test_export_project_rate_limiting.py)
- [sdks/python/tests/unit/cli/test_import_experiment.py](sdks/python/tests/unit/cli/test_import_experiment.py)
- [sdks/python/tests/unit/cli/test_import_trace_ids.py](sdks/python/tests/unit/cli/test_import_trace_ids.py)
- [sdks/python/tests/unit/cli/test_migrate_dataset_checkpoint.py](sdks/python/tests/unit/cli/test_migrate_dataset_checkpoint.py)
- [sdks/python/tests/unit/cli/test_migrate_dataset_experiments_cascade.py](sdks/python/tests/unit/cli/test_migrate_dataset_experiments_cascade.py)
- [sdks/python/tests/unit/cli/test_migrate_dataset_planner.py](sdks/python/tests/unit/cli/test_migrate_dataset_planner.py)
- [sdks/python/tests/unit/cli/test_migrate_dataset_resume_reconstruct.py](sdks/python/tests/unit/cli/test_migrate_dataset_resume_reconstruct.py)
- [sdks/python/tests/unit/cli/test_migrate_dataset_version_replay.py](sdks/python/tests/unit/cli/test_migrate_dataset_version_replay.py)
- [sdks/python/tests/unit/cli/test_migration_manifest.py](sdks/python/tests/unit/cli/test_migration_manifest.py)
- [sdks/python/tests/unit/test_export_import_all.py](sdks/python/tests/unit/test_export_import_all.py)
- [sdks/typescript/src/opik/query/OpikQueryLanguage.ts](sdks/typescript/src/opik/query/OpikQueryLanguage.ts)
- [sdks/typescript/src/opik/query/configs/OQLConfig.ts](sdks/typescript/src/opik/query/configs/OQLConfig.ts)
- [sdks/typescript/src/opik/query/configs/PromptOQLConfig.ts](sdks/typescript/src/opik/query/configs/PromptOQLConfig.ts)
- [sdks/typescript/src/opik/query/configs/PromptVersionOQLConfig.ts](sdks/typescript/src/opik/query/configs/PromptVersionOQLConfig.ts)
- [sdks/typescript/src/opik/query/configs/SpanOQLConfig.ts](sdks/typescript/src/opik/query/configs/SpanOQLConfig.ts)
- [sdks/typescript/src/opik/query/configs/ThreadOQLConfig.ts](sdks/typescript/src/opik/query/configs/ThreadOQLConfig.ts)
- [sdks/typescript/src/opik/query/configs/TraceOQLConfig.ts](sdks/typescript/src/opik/query/configs/TraceOQLConfig.ts)
- [sdks/typescript/src/opik/query/configs/index.ts](sdks/typescript/src/opik/query/configs/index.ts)
- [sdks/typescript/src/opik/query/constants.ts](sdks/typescript/src/opik/query/constants.ts)
- [sdks/typescript/src/opik/query/index.ts](sdks/typescript/src/opik/query/index.ts)
- [sdks/typescript/src/opik/query/parsers/FieldParser.ts](sdks/typescript/src/opik/query/parsers/FieldParser.ts)
- [sdks/typescript/src/opik/query/parsers/OperatorParser.ts](sdks/typescript/src/opik/query/parsers/OperatorParser.ts)
- [sdks/typescript/src/opik/query/parsers/ValueParser.ts](sdks/typescript/src/opik/query/parsers/ValueParser.ts)
- [sdks/typescript/src/opik/query/types.ts](sdks/typescript/src/opik/query/types.ts)
- [sdks/typescript/src/opik/query/validators.ts](sdks/typescript/src/opik/query/validators.ts)
- [sdks/typescript/src/opik/utils/searchHelpers.ts](sdks/typescript/src/opik/utils/searchHelpers.ts)
- [sdks/typescript/tests/unit/client/client-searchTraces.test.ts](sdks/typescript/tests/unit/client/client-searchTraces.test.ts)
- [sdks/typescript/tests/unit/query/OpikQueryLanguage.test.ts](sdks/typescript/tests/unit/query/OpikQueryLanguage.test.ts)
- [sdks/typescript/tests/unit/utils/searchHelpers.test.ts](sdks/typescript/tests/unit/utils/searchHelpers.test.ts)
- [sdks/typescript/tests/unit/utils/searchHelpersMocks.ts](sdks/typescript/tests/unit/utils/searchHelpersMocks.ts)

</details>



## Purpose and Scope
This section covers the technical architecture and implementation details of the Opik Python CLI, data export and import pipelines, dataset migration tooling, and the Opik Query Language (OQL) parser. These subsystems provide administrative capabilities, bulk data portability, offline-to-online workspace migrations, and expressive query parsing for tracing, span, and thread records.

---

## 1. Opik Query Language (OQL) and Parsing Engine

The Opik Query Language (OQL) subsystem parses, validates, and translates human-readable filter strings into structured backend query expressions. It supports filtering across traces, spans, and threads using specialized configuration classes.

### OQL Configuration Classes and Schema Mapping
OQL configuration is anchored by the abstract base class `OQLConfig` defined in `sdks/python/src/opik/api_objects/opik_query_language.py:67-87`. Concrete implementations define columns, supported operators, and nested dictionary fields:
- `TraceOQLConfig` (`sdks/python/src/opik/api_objects/opik_query_language.py:88-167`) mirrors the backend's `TraceField` enum, supporting columns such as `id`, `name`, `start_time`, `input_json`, `metadata`, `total_estimated_cost`, `usage.total_tokens`, `feedback_scores`, and `annotation_queue_ids`.
- `SpanOQLConfig` (`sdks/python/src/opik/api_objects/opik_query_language.py:169-202`) maps span-specific dimensions like `model`, `provider`, `trace_id`, and `type`.

```mermaid
graph TD
    UserQuery["User Query String"] -->|parsed by| OQL["OpikQueryLanguage (opik_query_language.py)"]
    OQL -->|uses config| Config["OQLConfig (TraceOQLConfig / SpanOQLConfig)"]
    Config -->|validates against| Operators["Operator Maps (STRING_OPERATORS, NUMBER_OPERATORS, etc.)"]
    OQL -->|produces| Expressions["Filter Expressions List"]
    Expressions -->|passed to| Parser["parse_filter_expressions (helpers.py)"]
    Parser -->|instantiates| PublicFilter["SpanFilterPublic / TraceFilterPublic"]

    subCode["Code Entity Space"]
    subCode --> OQL
    subCode --> Config
    subCode --> Parser
```
*Figure 1: Natural Language Space to Code Entity Space for OQL Parsing.*

Sources: `sdks/python/src/opik/api_objects/opik_query_language.py:1-215`, `sdks/python/src/opik/api_objects/helpers.py:138-172`

### Operator Definitions and Validation
OQL defines strict operator lists for different data types to prevent invalid queries from reaching the backend:
- `STRING_OPERATORS`: `=`, `!=`, `contains`, `not_contains`, `starts_with`, `ends_with`, `>`, `<` (`sdks/python/src/opik/api_objects/opik_query_language.py:10-19`).
- `STRING_STATE_DB_OPERATORS`: `=`, `!=`, `contains`, `not_contains`, `starts_with`, `ends_with` (`sdks/python/src/opik/api_objects/opik_query_language.py:24-31`).
- `DATE_TIME_OPERATORS` & `NUMBER_OPERATORS`: `=`, `!=`, `>`, `>=`, `<`, `<=` (`sdks/python/src/opik/api_objects/opik_query_language.py:32-33`).
- `FEEDBACK_SCORES_OPERATORS`: `=`, `!=`, `>`, `>=`, `<`, `<=`, `is_empty`, `is_not_empty` (`sdks/python/src/opik/api_objects/opik_query_language.py:34-43`).
- `DICTIONARY_FIELDS`: Supports nested key access via dot notation (e.g., `feedback_scores."Answer Relevance" < 0.8`, `input_json.model = "gpt-4"`) (`sdks/python/src/opik/api_objects/opik_query_language.py:83-85`, `sdks/python/tests/unit/api_objects/test_opik_query_language.py:32-41`).

Sources: `sdks/python/src/opik/api_objects/opik_query_language.py:1-65`, `sdks/python/tests/unit/api_objects/test_opik_query_language.py:1-209`

---

## 2. Python CLI and Export/Import Subsystem

The Opik CLI provides commands to export and import projects, datasets, prompts, and experiment data.

### Project and Resource Export
Export functionality is split across domain modules (`sdks/python/src/opik/cli/exports/project.py`, `dataset.py`, `prompt.py`). 
- `export_single_dataset` (`sdks/python/src/opik/cli/exports/dataset.py:23-94`) retrieves dataset items, formats them excluding internal IDs, resolves dataset-level tags from versions, and serializes them in JSON or CSV format.
- `export_single_prompt` handles prompt container serialization along with history and tag resolution (`sdks/python/src/opik/cli/exports/prompt.py:211-212`).
- Project exports use robust rate limiting and exponential backoff via `_export_rest_retry` (`sdks/python/src/opik/cli/exports/project.py:132-137`), honoring server-side `Retry-After` headers and `opik-search-spans-remaining-limit-ttl-millis` rate limit headers (`sdks/python/src/opik/cli/exports/project.py:63-86`).

Sources: `sdks/python/src/opik/cli/exports/project.py:1-137`, `sdks/python/src/opik/cli/exports/dataset.py:23-94`, `sdks/python/src/opik/cli/exports/prompt.py:211-212`

### Stream Parsing and Resilience
Large REST responses and stream reads are managed by `rest_stream_parser.py`.
- `read_and_parse_full_stream` (`sdks/python/src/opik/api_objects/rest_stream_parser.py:37-43`) handles pagination cursors and adaptive page-size shrinking when encountering size-correlated errors such as `httpx.RemoteProtocolError`, `httpx.ReadTimeout`, or `httpx.ConnectError` (`sdks/python/src/opik/api_objects/rest_stream_parser.py:27-31`). If a stream read drops records or times out due to heavy ClickHouse SELECT throughput, the batch size is halved down to `MIN_ENDPOINT_BATCH_SIZE = 50` (`sdks/python/src/opik/api_objects/rest_stream_parser.py:16, 84-95`).

Sources: `sdks/python/src/opik/api_objects/rest_stream_parser.py:1-157`, `sdks/python/tests/unit/api_objects/test_rest_stream_parser.py:1-195`

### Project and Trace Import Pipeline
Imports (`sdks/python/src/opik/cli/imports/project.py`) restore exported projects, traces, spans, and attachments.
- `import_traces_from_directory` (`sdks/python/src/opik/cli/imports/project.py:105-131`) loads trace JSON files chronologically, recreates traces and spans with freshly minted IDs to guarantee uniqueness, and preserves original timestamps while storing the source ID in metadata under `_import_id`.
- `_upload_attachments_for_trace` queues non-blocking background attachment uploads via the SDK streamer, translating span IDs through `span_id_map` (`sdks/python/src/opik/cli/imports/project.py:31-103`).

```mermaid
graph TD
    CLI["opik import command"] -->|reads files| ProjectImport["import_traces_from_directory (project.py)"]
    ProjectImport -->|loads json| TraceData["Trace JSON & Spans"]
    TraceData -->|recreates IDs & maps| MintedTrace["Minted Trace & Spans"]
    MintedTrace -->|queues attachments| Streamer["client.queue_attachment_upload"]
    ProjectImport -->|calls| RecreateExp["recreate_experiments (experiment.py)"]

    subExportImport["Code Entity Space"]
    subExportImport --> CLI
    subExportImport --> ProjectImport
    subExportImport --> Streamer
    subExportImport --> RecreateExp
```
*Figure 2: Natural Language Space to Code Entity Space for Export/Import Pipeline.*

Sources: `sdks/python/src/opik/cli/imports/project.py:31-189`, `sdks/python/src/opik/cli/imports/experiment.py:1-75`

---

## 3. Dataset Migration Tooling

The dataset migration tool (`opik migrate dataset`) executes multi-slice dataset and experiment migrations across workspaces.

### Cascade-Copy Semantics and Slices
Migration follows a multi-slice architecture:
1. **Slice 1 (Dataset Copy)**: Copies dataset definitions and items to the destination project.
2. **Slice 2 (Version History Replay)**: Replays dataset version history and builds item ID maps.
3. **Slice 3 (Experiment & Trace Cascade)**: Recreates experiments referencing the migrating dataset under the destination project (`sdks/python/src/opik/cli/migrate/datasets/experiments.py:1-45`).
   - Cascade-copy is non-destructive; source experiments remain intact while destination experiments get new IDs referencing destination datasets, versions, and items.
   - Foreign key remapping maps source IDs to destination IDs (`dataset_id`, `dataset_version_id`, `dataset_item_id`, `trace_id`, `project_id`). `prompt_versions` and `optimization_id` pointers are stripped on the destination to prevent dangling references (`sdks/python/src/opik/cli/migrate/datasets/experiments.py:23-36`).
   - Spans cascade alongside their parent traces, sorted topologically via `sort_spans_topologically` to ensure `parent_span_id` remap entries exist prior to child span processing (`sdks/python/src/opik/cli/migrate/datasets/experiments.py:37-40`).

Sources: `sdks/python/src/opik/cli/migrate/datasets/experiments.py:1-146`, `sdks/python/tests/unit/cli/test_migrate_dataset_experiments_cascade.py:1-100`

---

## Summary Table of Key Query and Migration Symbols

| Symbol / Component | File Location | Role / Description |
| :--- | :--- | :--- |
| `OpikQueryLanguage` | `sdks/python/src/opik/api_objects/opik_query_language.py` | Main entry point for OQL query parsing and validation. |
| `TraceOQLConfig` / `SpanOQLConfig` | `sdks/python/src/opik/api_objects/opik_query_language.py` | Configuration schemas defining valid columns and operators for traces and spans. |
| `parse_filter_expressions` | `sdks/python/src/opik/api_objects/helpers.py` | Translates OQL expressions into SDK public filter data models. |
| `read_and_parse_full_stream` | `sdks/python/src/opik/api_objects/rest_stream_parser.py` | Handles robust stream chunking, pagination cursors, and error recovery. |
| `cascade_experiments` | `sdks/python/src/opik/cli/migrate/datasets/experiments.py` | Executes Slice 3 experiment and trace/span migration cascade. |
| `import_traces_from_directory` | `sdks/python/src/opik/cli/imports/project.py` | Recreates imported traces, span trees, and queues background attachments. |

Sources: `sdks/python/src/opik/api_objects/opik_query_language.py:67-202`, `sdks/python/src/opik/api_objects/helpers.py:138-172`, `sdks/python/src/opik/api_objects/rest_stream_parser.py:37-51`, `sdks/python/src/opik/cli/migrate/datasets/experiments.py:37-40`, `sdks/python/src/opik/cli/imports/project.py:105-131`

---

