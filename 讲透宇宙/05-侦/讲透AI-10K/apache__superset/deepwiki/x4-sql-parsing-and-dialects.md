<!-- source: DeepWiki mcp.deepwiki.com · repo apache/superset · extra page SQL Parsing and Dialects · fetched 2026-11-19 -->

# SQL Parsing and Dialects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [superset-frontend/src/database/actions.test.ts](superset-frontend/src/database/actions.test.ts)
- [superset-frontend/src/database/actions.ts](superset-frontend/src/database/actions.ts)
- [superset-frontend/src/database/reducers.ts](superset-frontend/src/database/reducers.ts)
- [superset-frontend/src/database/types.ts](superset-frontend/src/database/types.ts)
- [superset/commands/database/validate_sql.py](superset/commands/database/validate_sql.py)
- [superset/commands/sql_lab/estimate.py](superset/commands/sql_lab/estimate.py)
- [superset/commands/sql_lab/results.py](superset/commands/sql_lab/results.py)
- [superset/connectors/sqla/models.py](superset/connectors/sqla/models.py)
- [superset/db_engine_specs/base.py](superset/db_engine_specs/base.py)
- [superset/db_engine_specs/bigquery.py](superset/db_engine_specs/bigquery.py)
- [superset/db_engine_specs/postgres.py](superset/db_engine_specs/postgres.py)
- [superset/db_engine_specs/snowflake.py](superset/db_engine_specs/snowflake.py)
- [superset/extensions/__init__.py](superset/extensions/__init__.py)
- [superset/jinja_context.py](superset/jinja_context.py)
- [superset/migrations/versions/2026-07-31_10-00_16755d4ca4ae_drop__customer_location_uc_take_2.py](superset/migrations/versions/2026-07-31_10-00_16755d4ca4ae_drop__customer_location_uc_take_2.py)
- [superset/models/helpers.py](superset/models/helpers.py)
- [superset/models/sql_lab.py](superset/models/sql_lab.py)
- [superset/sql/dialects/__init__.py](superset/sql/dialects/__init__.py)
- [superset/sql/dialects/db2.py](superset/sql/dialects/db2.py)
- [superset/sql/dialects/dremio.py](superset/sql/dialects/dremio.py)
- [superset/sql/dialects/firebolt.py](superset/sql/dialects/firebolt.py)
- [superset/sql/dialects/opensearch.py](superset/sql/dialects/opensearch.py)
- [superset/sql/dialects/starrocks.py](superset/sql/dialects/starrocks.py)
- [superset/sql/dialects/vertica.py](superset/sql/dialects/vertica.py)
- [superset/sql/parse.py](superset/sql/parse.py)
- [superset/sql_lab.py](superset/sql_lab.py)
- [superset/sql_validators/presto_db.py](superset/sql_validators/presto_db.py)
- [superset/sqllab/api.py](superset/sqllab/api.py)
- [superset/sqllab/query_render.py](superset/sqllab/query_render.py)
- [superset/sqllab/schemas.py](superset/sqllab/schemas.py)
- [superset/utils/core.py](superset/utils/core.py)
- [superset/utils/database.py](superset/utils/database.py)
- [superset/utils/rls.py](superset/utils/rls.py)
- [superset/views/sql_lab/schemas.py](superset/views/sql_lab/schemas.py)
- [tests/integration_tests/cache_tests.py](tests/integration_tests/cache_tests.py)
- [tests/integration_tests/conftest.py](tests/integration_tests/conftest.py)
- [tests/integration_tests/datasource_tests.py](tests/integration_tests/datasource_tests.py)
- [tests/integration_tests/db_engine_specs/base_engine_spec_tests.py](tests/integration_tests/db_engine_specs/base_engine_spec_tests.py)
- [tests/integration_tests/db_engine_specs/bigquery_tests.py](tests/integration_tests/db_engine_specs/bigquery_tests.py)
- [tests/integration_tests/sql_lab/api_tests.py](tests/integration_tests/sql_lab/api_tests.py)
- [tests/integration_tests/sql_lab/commands_tests.py](tests/integration_tests/sql_lab/commands_tests.py)
- [tests/integration_tests/sql_lab/test_execute_sql_statements.py](tests/integration_tests/sql_lab/test_execute_sql_statements.py)
- [tests/integration_tests/sqla_models_tests.py](tests/integration_tests/sqla_models_tests.py)
- [tests/integration_tests/sqllab_tests.py](tests/integration_tests/sqllab_tests.py)
- [tests/integration_tests/utils_tests.py](tests/integration_tests/utils_tests.py)
- [tests/unit_tests/commands/databases/validate_sql_test.py](tests/unit_tests/commands/databases/validate_sql_test.py)
- [tests/unit_tests/commands/sql_lab/test_estimate.py](tests/unit_tests/commands/sql_lab/test_estimate.py)
- [tests/unit_tests/connectors/sqla/models_test.py](tests/unit_tests/connectors/sqla/models_test.py)
- [tests/unit_tests/db_engine_specs/test_base.py](tests/unit_tests/db_engine_specs/test_base.py)
- [tests/unit_tests/db_engine_specs/test_bigquery.py](tests/unit_tests/db_engine_specs/test_bigquery.py)
- [tests/unit_tests/db_engine_specs/test_postgres.py](tests/unit_tests/db_engine_specs/test_postgres.py)
- [tests/unit_tests/db_engine_specs/test_snowflake.py](tests/unit_tests/db_engine_specs/test_snowflake.py)
- [tests/unit_tests/jinja_context_test.py](tests/unit_tests/jinja_context_test.py)
- [tests/unit_tests/models/helpers_test.py](tests/unit_tests/models/helpers_test.py)
- [tests/unit_tests/models/sql_lab_test.py](tests/unit_tests/models/sql_lab_test.py)
- [tests/unit_tests/models/test_time_filter_timezone.py](tests/unit_tests/models/test_time_filter_timezone.py)
- [tests/unit_tests/sql/dialects/db2_tests.py](tests/unit_tests/sql/dialects/db2_tests.py)
- [tests/unit_tests/sql/dialects/dremio_tests.py](tests/unit_tests/sql/dialects/dremio_tests.py)
- [tests/unit_tests/sql/dialects/opensearch_tests.py](tests/unit_tests/sql/dialects/opensearch_tests.py)
- [tests/unit_tests/sql/dialects/vertica_tests.py](tests/unit_tests/sql/dialects/vertica_tests.py)
- [tests/unit_tests/sql/parse_tests.py](tests/unit_tests/sql/parse_tests.py)
- [tests/unit_tests/sql/test_firebolt_dialect.py](tests/unit_tests/sql/test_firebolt_dialect.py)
- [tests/unit_tests/sql_lab_test.py](tests/unit_tests/sql_lab_test.py)
- [tests/unit_tests/sqllab/api_test.py](tests/unit_tests/sqllab/api_test.py)
- [tests/unit_tests/utils/test_core.py](tests/unit_tests/utils/test_core.py)
- [tests/unit_tests/utils/test_database.py](tests/unit_tests/utils/test_database.py)

</details>



## Purpose and Scope
This document provides a deep dive into Superset's SQL parsing, translation, templating, and execution subsystems housed primarily within `superset/sql/`, `superset/jinja_context.py`, and `superset/sql_lab.py`. Superset leverages `sqlglot` for robust, cross-dialect abstract syntax tree (AST) manipulation, table extraction, row-level security (RLS) injection, and SQL validation.

Sources: [superset/sql/parse.py:28-60](), [superset/jinja_context.py:17-48]()

---

## 1. Core Parsing Infrastructure (`superset/sql/`)

Superset abstracts raw SQL text into structured representations via `SQLScript` and `BaseSQLStatement` classes defined in `superset/sql/parse.py`. Before parsing any user-submitted script, Superset enforces a strict byte-length guard using `_check_script_length` to protect parser memory and CPU resources against denial-of-service payloads [superset/sql/parse.py:68-104]().

### SQLScript and BaseSQLStatement
* **`SQLScript`**: Represents a multi-statement SQL script. It splits scripts into individual statements, manages database-specific dialects, and aggregates table references across all statements.
* **`Table`**: A frozen, hashable dataclass representing a fully qualified table reference (`catalog`, `schema`, `table`) with automatic URL-safe escaping for special characters [tests/unit_tests/sql/parse_tests.py:57-73]().

```mermaid
graph TD
    subcode["Code Entity Space"]
        A["_check_script_length"] --> B["sqlglot.parse"]
        B --> C["SQLScript"]
        C --> D["BaseSQLStatement"]
        D --> E["Table"]
    end
    
    sub_natural["Natural Language Space"]
        NL1["Byte-length Guard"] --> NL2["Dialect-aware Parsing"] --> NL3["Statement Decomposition"] --> NL4["Table Extraction"]
    end

    NL1 -.-> A
    NL2 -.-> B
    NL3 -.-> C
    NL4 -.-> E

    style subcode fill:none
    style sub_natural fill:none
```
Sources: [superset/sql/parse.py:68-104](), [tests/unit_tests/sql/parse_tests.py:57-73]()

---

## 2. Custom Dialects and Engine Mapping

Superset maps SQLAlchemy database engine specifications (`BaseEngineSpec` subclasses) to `sqlglot` dialects via the `SQLGLOT_DIALECTS` dictionary [superset/sql/parse.py:107-171](). 

While `sqlglot` provides built-in support for major engines (PostgreSQL, Snowflake, BigQuery, Presto, Trino, MySQL, etc.), Superset implements custom dialects in `superset/sql/dialects/` to handle engine-specific syntax variations, type casting rules, and tokenizers.

### Custom Dialect Implementations
* **Firebolt**: Handles Firebolt-specific DDL/DML syntax and data types (`superset/sql/dialects/firebolt.py`).
* **DB2**: Manages IBM DB2 specific identifier quoting and scalar functions (`superset/sql/dialects/db2.py`).
* **Dremio**: Accommodates Dremio's flavor of Apache Arrow Flight SQL (`superset/sql/dialects/dremio.py`).
* **OpenSearch**: Adapts SQL-to-OpenSearch query DSL mapping (`superset/sql/dialects/opensearch.py`).
* **StarRocks**: Supports StarRocks analytical extensions (`superset/sql/dialects/starrocks.py`).
* **Vertica**: Handles Vertica-specific analytic clauses and date functions (`superset/sql/dialects/vertica.py`).

```mermaid
graph TD
    DB["DatabaseEngineSpec"] --> M["SQLGLOT_DIALECTS Lookup"]
    M -->|Built-in| SGL["sqlglot.dialects.Dialects"]
    M -->|Custom| CD["superset/sql/dialects/*"]
    CD --> FB["Firebolt"]
    CD --> DB2["DB2"]
    CD --> DR["Dremio"]
    CD --> OS["OpenSearch"]
    CD --> SR["StarRocks"]
    CD --> VT["Vertica"]

    style DB fill:none
    style M fill:none
    style SGL fill:none
    style CD fill:none
    style FB fill:none
    style DB2 fill:none
    style DR fill:none
    style OS fill:none
    style SR fill:none
    style VT fill:none
```
Sources: [superset/sql/parse.py:107-171](), [superset/sql/dialects/firebolt.py](), [superset/sql/dialects/db2.py](), [superset/sql/dialects/dremio.py](), [superset/sql/dialects/opensearch.py]()

---

## 3. Jinja Templating in SQL Lab and Datasets

SQL queries in SQL Lab and virtual datasets support Jinja templating, processed via `JinjaTemplateProcessor` backed by a sandboxed Jinja environment (`SandboxedEnvironment`) [superset/jinja_context.py:32-45]().

### Security and Safe Containers
To prevent SQL injection while allowing dynamic template expansion, Superset implements safe collection wrappers:
* **`SQLSafeList`**: Joins dialect-escaped list elements with `", "` without wrapping strings in unescaped external quotation marks [superset/jinja_context.py:121-143]().
* **`SQLSafeDict`**: Mirrors `SQLSafeList` for dictionary mappings [superset/jinja_context.py:145-164]().
* **`ExtraCache`**: Exposes context macros such as `filter_values()`, `get_filters()`, and custom user attributes (`g.user`) [superset/jinja_context.py:185-]().

```mermaid
graph TD
    subcode["Code Entity Space"]
        A["JinjaTemplateProcessor"] --> B["SandboxedEnvironment"]
        B --> C["ExtraCache"]
        C --> D["SQLSafeList"]
        C --> E["SQLSafeDict"]
    end

    sub_natural["Natural Language Space"]
        NL1["Template Rendering"] --> NL2["Security Sandbox"] --> NL3["Context Macro Injection"] --> NL4["Safe SQL Interop"]
    end

    NL1 -.-> A
    NL2 -.-> B
    NL3 -.-> C
    NL4 -.-> D

    style subcode fill:none
    style sub_natural fill:none
```
Sources: [superset/jinja_context.py:32-45](), [superset/jinja_context.py:121-164]()

---

## 4. Row-Level Security (RLS) AST Transformers

Row-Level Security (RLS) filters are applied dynamically to queries via AST manipulation using `sqlglot` or SQLAlchemy visitor patterns. 

When a dataset is queried, `superset/utils/rls.py` retrieves applicable RLS rules for the current user and roles. It then parses the dataset query, injects predicate clauses into the `WHERE` (or `HAVING`) scope of the abstract syntax tree, and recompiles the query back into the target database dialect.

Sources: [superset/models/helpers.py:159](), [superset/utils/rls.py]()

---

## 5. SQL Validation and SQL Lab Execution

### SQL Validation
Superset validates clauses and expressions using `has_aggregate()` and expression validators [superset/sql/parse.py:174-197](). `has_aggregate` parses expressions like `SELECT {expression}` under the appropriate dialect to detect aggregate functions while safely ignoring windowed aggregates (`SUM(x) OVER (...)`) that do not collapse rows [superset/sql/parse.py:174-197]().

### SQL Lab Execution Dataflow
When a user executes a query in SQL Lab:
1. The request hits the SQL Lab API (`superset/sqllab/api.py`).
2. The asynchronous Celery task `get_sql_results` processes the query [superset/sql_lab.py:181-191]().
3. Jinja templating is rendered using `process_jinja_sql` [superset/models/sql_lab.py:97-104]().
4. Row-level security predicates are injected.
5. The statement blocks are built and executed against the target database via SQLAlchemy / DBAPI [superset/sql/execution/executor.py]().
6. Results are stored in the results backend (e.g., Redis, S3) and returned to the client.

```mermaid
graph TD
    API["superset/sqllab/api.py"] --> Task["sql_lab.get_sql_results"]
    Task --> Jinja["process_jinja_sql"]
    Jinja --> RLS["apply_rls Predicate Injection"]
    RLS --> Parse["SQLScript / BaseSQLStatement Validation"]
    Parse --> Exec["build_statement_blocks & Execution"]
    Exec --> DB[(Target Database)]
    DB --> RB[(Results Backend)]

    style API fill:none
    style Task fill:none
    style Jinja fill:none
    style RLS fill:none
    style Parse fill:none
    style Exec fill:none
    style DB fill:none
    style RB fill:none
```
Sources: [superset/sql/parse.py:174-197](), [superset/models/sql_lab.py:97-104](), [superset/sql_lab.py:181-191]()

---

