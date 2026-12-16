<!-- source: DeepWiki mcp.deepwiki.com · repo fivetran/great_expectations · page 3 Expectations · fetched 2026-11-19 -->

# Expectations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/scripts/build_gallery.py](assets/scripts/build_gallery.py)
- [docs/docusaurus/docs/snippets/unexpected_row_expectation.py](docs/docusaurus/docs/snippets/unexpected_row_expectation.py)
- [great_expectations/compatibility/google.py](great_expectations/compatibility/google.py)
- [great_expectations/compatibility/pip.py](great_expectations/compatibility/pip.py)
- [great_expectations/core/__init__.py](great_expectations/core/__init__.py)
- [great_expectations/expectations/__init__.py](great_expectations/expectations/__init__.py)
- [great_expectations/expectations/core/__init__.py](great_expectations/expectations/core/__init__.py)
- [great_expectations/expectations/expectation.py](great_expectations/expectations/expectation.py)
- [great_expectations/expectations/metrics/__init__.py](great_expectations/expectations/metrics/__init__.py)
- [great_expectations/expectations/metrics/column_aggregate_metric_provider.py](great_expectations/expectations/metrics/column_aggregate_metric_provider.py)
- [great_expectations/expectations/metrics/meta_metric_provider.py](great_expectations/expectations/metrics/meta_metric_provider.py)
- [great_expectations/expectations/metrics/metric_provider.py](great_expectations/expectations/metrics/metric_provider.py)
- [great_expectations/expectations/model_field_types.py](great_expectations/expectations/model_field_types.py)
- [great_expectations/expectations/registry.py](great_expectations/expectations/registry.py)
- [great_expectations/render/renderer/inline_renderer.py](great_expectations/render/renderer/inline_renderer.py)
- [great_expectations/self_check/util.py](great_expectations/self_check/util.py)
- [reqs/requirements-dev-mysql.txt](reqs/requirements-dev-mysql.txt)
- [tests/expectations/test_expectation.py](tests/expectations/test_expectation.py)
- [tests/integration/test_setup.py](tests/integration/test_setup.py)
- [tests/test_deprecation.py](tests/test_deprecation.py)
- [tests/test_setup.py](tests/test_setup.py)

</details>



Expectations are the fundamental unit of data quality in Great Expectations (GX). They are declarative assertions about data that can be expressed in a language-agnostic way and validated against different execution engines. The Expectation system handles the registration, configuration, and execution of these assertions, bridging the gap between high-level business logic and low-level metric computation.

### The Expectation System Lifecycle

The following diagram illustrates how an Expectation transitions from a code definition to a validated result.

**Expectation Validation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["'Column A should never be null'"]
    end

    subgraph "Code Entity Space"
        E_Class["Expectation Class (e.g., ExpectColumnValuesToNotBeNull)"]
        E_Config["ExpectationConfiguration"]
        E_Suite["ExpectationSuite"]
        Validator["Validator.validate()"]
        EVR["ExpectationValidationResult"]
    end

    UserIntent --> E_Class
    E_Class --> E_Config
    E_Config --> E_Suite
    E_Suite --> Validator
    Validator --> EVR
```
**Sources:** [great_expectations/expectations/expectation.py:1-41](), [great_expectations/core/expectation_suite.py:4-8](), [great_expectations/validator/validator.py:84-84]()

---

### Core Components

#### 1. The Expectation Base Class
All expectations inherit from the `Expectation` base class [great_expectations/expectations/expectation.py:30-30](). This class leverages Pydantic for schema validation and provides the interface for:
*   **Configuration**: Managing `domain_kwargs` (what data to look at) and `success_kwargs` (what criteria to meet).
*   **Validation**: Interacting with the `Validator` to resolve metrics.
*   **Rendering**: Transforming technical results into human-readable Data Docs.

For a deep dive into base classes and the configuration schema, see [Expectation Base Classes and Configuration](#3.1).

#### 2. The MetaExpectation Registry
Expectations are automatically registered upon definition via the `MetaExpectation` metaclass. This allows the system to look up expectation classes by their `expectation_type` string (e.g., `expect_table_row_count_to_equal`) during deserialization or when running a suite.

**Registry Mechanism**
```mermaid
graph LR
    subgraph "Registry Logic"
        ME["MetaExpectation.__new__"]
        Reg["_registered_expectations"]
    end

    subgraph "Expectation Definitions"
        E1["ExpectColumnMeanToBeBetween"]
        E2["ExpectTableRowCountToEqual"]
    end

    E1 -- "registers" --> ME
    E2 -- "registers" --> ME
    ME -- "populates" --> Reg
```
**Sources:** [great_expectations/expectations/registry.py:41-41](), [great_expectations/expectations/registry.py:150-161]()

#### 3. Metrics: The Engine of Validation
Expectations do not usually calculate data statistics directly. Instead, they define dependencies on **Metrics**. A metric is a specific property of the data (like `column.mean` or `table.row_count`) computed by an `ExecutionEngine`.

For details on how metrics are defined and resolved, see [Metrics System](#3.3).

---

### Expectation Categories

Built-in expectations are organized into functional families based on the data domain they address:

| Category | Description | Example |
| :--- | :--- | :--- |
| **Table** | Assertions about the whole table. | `expect_table_row_count_to_be_between` |
| **Column Map** | Row-by-row assertions (often using `mostly`). | `expect_column_values_to_match_regex` |
| **Column Aggregate** | Assertions on summary statistics. | `expect_column_mean_to_be_between` |
| **Column Pair** | Relations between two columns in the same row. | `expect_column_pair_values_A_to_be_greater_than_B` |
| **Multi-Column** | Assertions involving a set of columns. | `expect_multicolumn_values_to_be_unique` |

A full catalog is available in [Built-in Expectation Library](#3.2).

---

### Customization and Diagnostics

The system is designed to be extensible. Developers can create **Custom Expectations** by subclassing `Expectation` or specialized providers like `ColumnMapExpectation`. GX provides the `ExpectationDoctor` and diagnostic tools to ensure custom expectations work across all supported backends (Pandas, Spark, and SQL).

For instructions on authoring and testing new expectations, see [Custom Expectations and Diagnostics](#3.4).

**Sources:** [great_expectations/expectations/expectation.py:46-55](), [great_expectations/expectations/registry.py:189-200](), [assets/scripts/build_gallery.py:23-30]()

---

