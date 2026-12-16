<!-- source: DeepWiki mcp.deepwiki.com · repo Canner/WrenAI · extra page Importing and Exporting: Ossie, dbt, OpenMetadata · fetched 2026-11-19 -->

# Importing and Exporting: Ossie, dbt, OpenMetadata

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/wren/.claude/CLAUDE.md](core/wren/.claude/CLAUDE.md)
- [core/wren/src/wren/dbt.py](core/wren/src/wren/dbt.py)
- [core/wren/src/wren/openmetadata.py](core/wren/src/wren/openmetadata.py)
- [core/wren/src/wren/ossie.py](core/wren/src/wren/ossie.py)
- [core/wren/src/wren/skills_content/generate-mdl/SKILL.md](core/wren/src/wren/skills_content/generate-mdl/SKILL.md)
- [core/wren/tests/fixtures/dbt/quoted_columns/README.md](core/wren/tests/fixtures/dbt/quoted_columns/README.md)
- [core/wren/tests/fixtures/dbt/quoted_columns/catalog.json](core/wren/tests/fixtures/dbt/quoted_columns/catalog.json)
- [core/wren/tests/fixtures/dbt/quoted_columns/manifest.json](core/wren/tests/fixtures/dbt/quoted_columns/manifest.json)
- [core/wren/tests/fixtures/dbt/quoted_columns/run_results.json](core/wren/tests/fixtures/dbt/quoted_columns/run_results.json)
- [core/wren/tests/fixtures/openmetadata/README.md](core/wren/tests/fixtures/openmetadata/README.md)
- [core/wren/tests/fixtures/openmetadata/database_service.json](core/wren/tests/fixtures/openmetadata/database_service.json)
- [core/wren/tests/fixtures/openmetadata/system_version.json](core/wren/tests/fixtures/openmetadata/system_version.json)
- [core/wren/tests/fixtures/openmetadata/tables_page_1.json](core/wren/tests/fixtures/openmetadata/tables_page_1.json)
- [core/wren/tests/fixtures/openmetadata/tables_page_2.json](core/wren/tests/fixtures/openmetadata/tables_page_2.json)
- [core/wren/tests/fixtures/ossie/minimal.yaml](core/wren/tests/fixtures/ossie/minimal.yaml)
- [core/wren/tests/fixtures/ossie/multi_semantic_model.yaml](core/wren/tests/fixtures/ossie/multi_semantic_model.yaml)
- [core/wren/tests/fixtures/ossie/ref_sql_source.yaml](core/wren/tests/fixtures/ossie/ref_sql_source.yaml)
- [core/wren/tests/fixtures/ossie/tpcds_full.yaml](core/wren/tests/fixtures/ossie/tpcds_full.yaml)
- [core/wren/tests/unit/test_dbt.py](core/wren/tests/unit/test_dbt.py)
- [core/wren/tests/unit/test_openmetadata.py](core/wren/tests/unit/test_openmetadata.py)
- [core/wren/tests/unit/test_ossie.py](core/wren/tests/unit/test_ossie.py)
- [docs/core/README.md](docs/core/README.md)
- [docs/core/guides/dbt-integration.md](docs/core/guides/dbt-integration.md)
- [docs/core/guides/manage_project.md](docs/core/guides/manage_project.md)
- [docs/core/guides/openmetadata-integration.md](docs/core/guides/openmetadata-integration.md)
- [docs/core/guides/ossie.md](docs/core/guides/ossie.md)

</details>



## Purpose and Scope
This document details the external interchange pathways supported by WrenAI for importing and exporting semantic metadata and catalog definitions. WrenAI serves as an open context layer, enabling bidirectional synchronization with standard industry specifications: Apache Ossie (formerly OSI), dbt core artifacts (`manifest.json`, `catalog.json`), and OpenMetadata catalogs. These pathways feed or extract from WrenAI's internal Semantic Model Definition (MDL) layer.

---

## 1. Apache Ossie (OSI) Import and Export (`ossie.py`)

Apache Ossie is a vendor-neutral semantic model specification. The engine uses `core/wren/src/wren/ossie.py` to translate Ossie YAML/JSON payloads into Wren MDL manifests and vice versa [core/wren/src/wren/ossie.py:1-7].

### Spec Versions and Layouts
Two document versions are supported [core/wren/src/wren/ossie.py:48-50, docs/core/guides/ossie.md:28-32]:
- **`0.1.1`**: Released specification utilizing a `semantic_model: [...]` wrapper list.
- **`0.2.0.dev0`**: Draft layout featuring document root definitions (`name`, `datasets`, `relationships`, `metrics`) and `datatype` enums on fields.

### Key Classes and Functions
- `WrenConfig`: Dataclass aggregating configuration resolved from vendor blocks, specifying `dialect`, `metrics_mode`, `default_semantic_model`, `column_types`, and `primary_key_pick` [core/wren/src/wren/ossie.py:84-104].
- `parse_ossie()`: Reads YAML or JSON structures based on file suffixes [core/wren/src/wren/ossie.py:109-114].
- `select_semantic_model()`: Resolves a single model from multi-model files using explicit names, root configuration, or fallback logic [core/wren/src/wren/ossie.py:148-182].
- `_extract_wren_block()`: Parses custom extensions under `custom_extensions: [{vendor_name: "WREN", data: "..."}]` [core/wren/src/wren/ossie.py:121-145].

### CLI Usage
```bash
# Build target/mdl.json from Ossie without persistence
wren context build --from-ossie semantic_model.yaml --data-source postgres

# Import Ossie file as a native wren project
wren context import ossie --file semantic_model.yaml --data-source postgres --path my_project

# Export native Wren MDL to Ossie spec
wren context export ossie --output semantic_model.yaml
```

Diagram: Ossie Interchange Architecture
```mermaid
graph TD
    A["Ossie YAML/JSON File"] -->|parse_ossie| B[parse_ossie]
    B -->|select_semantic_model| C[_extract_wren_block]
    C -->|WrenConfig Resolution| D[WrenConfig]
    D -->|build_manifest_from_ossie| E["target/mdl.json"]
    E -->|export_ossie_from_manifest| F["Ossie Export File"]
```
Sources: `core/wren/src/wren/ossie.py:1-114`, `core/wren/tests/unit/test_ossie.py:44-54`, `docs/core/guides/ossie.md:9-18`

---

## 2. dbt Manifest and Profile Import (`dbt.py`)

WrenAI imports models, dependencies, relationships, and connection profiles directly from dbt projects via `core/wren/src/wren/dbt.py` [core/wren/src/wren/dbt.py:1-12].

### Key Classes and Structures
- `DbtTarget`: Resolved dbt profile configuration holding project directories, adapter types, and datasource mappings [core/wren/src/wren/dbt.py:69-82].
- `DbtArtifacts`: Holds loaded contents of `manifest.json`, `catalog.json`, `run_results.json`, and compiled SQL paths [core/wren/src/wren/dbt.py:84-94].
- `DbtProjectImport`: Summary metrics of imported assets including model and source counts [core/wren/src/wren/dbt.py:96-106].

### Core Resolution Logic
- `map_dbt_adapter_to_wren()`: Translates dbt adapter names (e.g., `duckdb`, `snowflake`, `sqlserver`) to Wren's native datasource vocabulary [core/wren/src/wren/dbt.py:113-123].
- `resolve_env_vars()`: Recursively processes `{{ env_var('VAR', 'default') }}` expressions inside dbt YAML configurations [core/wren/src/wren/dbt.py:125-148].
- `resolve_dbt_target()`: Validates `dbt_project.yml` and `profiles.yml` targets [core/wren/src/wren/dbt.py:190-218].

### CLI Usage
```bash
wren context import dbt --project-dir ./my_dbt_project --profile jaffle_shop --target dev
```
Sources: `core/wren/src/wren/dbt.py:1-106`, `core/wren/tests/unit/test_dbt.py:14-29`

---

## 3. OpenMetadata Catalog Import (`openmetadata.py`)

The OpenMetadata integration (`core/wren/src/wren/openmetadata.py`) connects to an OpenMetadata REST API endpoint, traverses database schemas using pagination cursors, and translates catalog metadata into Wren MDL models.

### Key Components
- `OpenMetadataClient`: Handles authenticated API sessions, version checks against supported servers (e.g., `2.0.5`), and endpoint paging (`/api/v1/tables` with `after` cursors) [core/wren/tests/unit/test_openmetadata.py:52-73, 177-191].
- `OpenMetadataSelection`: Filters entities by service name, database, schema, and specific table lists [core/wren/tests/unit/test_openmetadata.py:83-85].
- Fully Qualified Name (FQN) Helpers: `split_fqn()` and `build_fqn()` manage complex dotted and quoted database namespaces [core/wren/tests/unit/test_openmetadata.py:145-155].
- `map_service_type_to_wren()`: Converts service types (e.g., `Postgres` $\to$ `postgres`, `MariaDB` $\to$ `mysql`) [core/wren/tests/unit/test_openmetadata.py:156-160].

### CLI Usage
```bash
wren context import openmetadata --host http://localhost:8585 --token <jwt> --service shop_pg --database shop --schema shop --path ./my_project
```

Diagram: OpenMetadata Catalog to Wren Project Flow
```mermaid
graph TD
    A["OpenMetadata Server API"] -->|OpenMetadataClient.list_tables| B[OpenMetadataClient]
    B -->|Pagination Cursor after| C[split_fqn]
    C -->|map_service_type_to_wren| D[OpenMetadataSelection]
    D -->|import_openmetadata_project| E["Wren MDL Project Files"]
```
Sources: `core/wren/src/wren/openmetadata.py:1-30`, `core/wren/tests/unit/test_openmetadata.py:19-115`

---

## 4. Test Fixtures and Verification

Interchange pathways are verified through comprehensive test suites utilizing recorded and synthetic fixtures:

- **Ossie Fixtures**: Located under `core/wren/tests/fixtures/ossie/` (e.g., `minimal.yaml`, `tpcds_full.yaml`), tested via `core/wren/tests/unit/test_ossie.py` [core/wren/tests/unit/test_ossie.py:34-38].
- **dbt Fixtures**: Located under `core/wren/tests/fixtures/dbt/` (e.g., `quoted_columns/`), exercising manifest parsing, catalog metadata mapping, and run results verification [core/wren/tests/unit/test_dbt.py:32-89].
- **OpenMetadata Fixtures**: Located under `core/wren/tests/fixtures/openmetadata/` (`system_version.json`, `database_service.json`, `tables_page_1.json`, `tables_page_2.json`), replayed via `RecordedSession` mocks in `core/wren/tests/unit/test_openmetadata.py` [core/wren/tests/fixtures/openmetadata/README.md:1-24, core/wren/tests/unit/test_openmetadata.py:52-73].

Sources: `core/wren/tests/unit/test_ossie.py:32-38`, `core/wren/tests/unit/test_dbt.py:32-90`, `core/wren/tests/unit/test_openmetadata.py:38-74`, `core/wren/tests/fixtures/openmetadata/README.md:1-24`

---

