<!-- source: DeepWiki mcp.deepwiki.com · repo fivetran/great_expectations · page 11 Contrib and Extension Packages · fetched 2026-11-19 -->

# Contrib and Extension Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/scripts/build_package_gallery.py](assets/scripts/build_package_gallery.py)
- [contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/metrics/__init__.py](contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/metrics/__init__.py)
- [contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/metrics/data_profiler_metrics/__init__.py](contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/metrics/data_profiler_metrics/__init__.py)
- [contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/metrics/data_profiler_metrics/data_profiler_column_profiler_report.py](contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/metrics/data_profiler_metrics/data_profiler_column_profiler_report.py)
- [contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/metrics/data_profiler_metrics/data_profiler_profile_diff.py](contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/metrics/data_profiler_metrics/data_profiler_profile_diff.py)
- [contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/metrics/data_profiler_metrics/data_profiler_profile_numeric_columns.py](contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/metrics/data_profiler_metrics/data_profiler_profile_numeric_columns.py)
- [contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/metrics/data_profiler_metrics/data_profiler_profile_percent_diff.py](contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/metrics/data_profiler_metrics/data_profiler_profile_percent_diff.py)
- [contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/metrics/data_profiler_metrics/data_profiler_profile_report.py](contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/metrics/data_profiler_metrics/data_profiler_profile_report.py)
- [contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/metrics/data_profiler_metrics/data_profiler_table_column_infos.py](contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/metrics/data_profiler_metrics/data_profiler_table_column_infos.py)
- [contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/metrics/data_profiler_metrics/data_profiler_table_column_list.py](contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/metrics/data_profiler_metrics/data_profiler_table_column_list.py)
- [contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/rule_based_profiler/data_assistant/data_profiler_structured_data_assistant.py](contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/rule_based_profiler/data_assistant/data_profiler_structured_data_assistant.py)
- [contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/rule_based_profiler/domain_builder/data_profiler_column_domain_builder.py](contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/rule_based_profiler/domain_builder/data_profiler_column_domain_builder.py)
- [contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/tests/conftest.py](contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/tests/conftest.py)
- [contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/tests/expectations/metrics/test_core.py](contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/tests/expectations/metrics/test_core.py)
- [contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/tests/rule_based_profiler/data_assistant/test_data_profiler_structured_data_assistant.py](contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/tests/rule_based_profiler/data_assistant/test_data_profiler_structured_data_assistant.py)
- [contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/tests/rule_based_profiler/domain_builder/test_data_profiler_column_domain_builder.py](contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/tests/rule_based_profiler/domain_builder/test_data_profiler_column_domain_builder.py)
- [contrib/cli/README.md](contrib/cli/README.md)
- [contrib/cli/great_expectations_contrib/cli.py](contrib/cli/great_expectations_contrib/cli.py)
- [contrib/cli/great_expectations_contrib/commands.py](contrib/cli/great_expectations_contrib/commands.py)
- [contrib/cli/great_expectations_contrib/package.py](contrib/cli/great_expectations_contrib/package.py)
- [contrib/cli/setup.py](contrib/cli/setup.py)
- [contrib/cli/tests/test_package.py](contrib/cli/tests/test_package.py)
- [contrib/experimental/great_expectations_experimental/expectations/expect_column_discrete_entropy_to_be_between.py](contrib/experimental/great_expectations_experimental/expectations/expect_column_discrete_entropy_to_be_between.py)
- [contrib/experimental/great_expectations_experimental/expectations/expect_column_distribution_to_match_benfords_law.py](contrib/experimental/great_expectations_experimental/expectations/expect_column_distribution_to_match_benfords_law.py)
- [contrib/experimental/great_expectations_experimental/expectations/expect_column_kurtosis_to_be_between.py](contrib/experimental/great_expectations_experimental/expectations/expect_column_kurtosis_to_be_between.py)
- [contrib/experimental/great_expectations_experimental/expectations/expect_column_skew_to_be_between.py](contrib/experimental/great_expectations_experimental/expectations/expect_column_skew_to_be_between.py)
- [contrib/experimental/great_expectations_experimental/expectations/expect_column_values_number_of_decimal_places_to_equal.py](contrib/experimental/great_expectations_experimental/expectations/expect_column_values_number_of_decimal_places_to_equal.py)
- [contrib/experimental/great_expectations_experimental/expectations/expect_column_values_to_be_normally_distributed.py](contrib/experimental/great_expectations_experimental/expectations/expect_column_values_to_be_normally_distributed.py)
- [contrib/experimental/great_expectations_experimental/expectations/expect_column_values_to_change_between.py](contrib/experimental/great_expectations_experimental/expectations/expect_column_values_to_change_between.py)
- [contrib/experimental/great_expectations_experimental/expectations/expect_column_values_to_follow_rule.py](contrib/experimental/great_expectations_experimental/expectations/expect_column_values_to_follow_rule.py)
- [contrib/experimental/great_expectations_experimental/expectations/expect_column_values_to_not_be_outliers.py](contrib/experimental/great_expectations_experimental/expectations/expect_column_values_to_not_be_outliers.py)
- [contrib/experimental/great_expectations_experimental/expectations/expect_column_wasserstein_distance_to_be_less_than.py](contrib/experimental/great_expectations_experimental/expectations/expect_column_wasserstein_distance_to_be_less_than.py)

</details>



The `contrib/` directory serves as the primary hub for community-driven extensions to Great Expectations (GX). This ecosystem allows users to share custom Expectations, Profilers, and integrations without requiring them to be part of the core library. The framework includes a dedicated CLI for package management, a standardized manifest system for metadata, and an experimental gallery for discovery.

### Contrib Ecosystem Overview

The contrib architecture is designed to bridge the gap between user-defined code and the formal GX Expectation library. Packages within `contrib/` typically include custom `Expectation` classes, specialized `MetricProvider` implementations, and often integration with external data science libraries like `scipy` or `DataProfiler`.

#### Contrib vs. Core
| Feature | Core GX | Contrib Packages |
| :--- | :--- | :--- |
| **Maintenance** | GX Core Team | Community Contributors |
| **Stability** | Production-ready | Variable (Concept to Production) |
| **Testing** | Full CI/CD suite | Package-specific tests |
| **Maturity** | `Maturity.PRODUCTION` | Defined in `package_info.yml` |

**Sources:**
- [contrib/cli/great_expectations_contrib/package.py:71-76]()
- [contrib/cli/great_expectations_contrib/package.py:79-94]()

---

### Package Management and Metadata

Every contrib package is governed by a manifest system that tracks its maturity, dependencies, and contributors. The `GreatExpectationsContribPackageManifest` class [contrib/cli/great_expectations_contrib/package.py:79-97]() acts as the central data structure for this metadata.

#### Manifest Components
- **Maturity Status**: Packages progress through `CONCEPT_ONLY`, `EXPERIMENTAL`, `BETA`, and `PRODUCTION` [contrib/cli/great_expectations_contrib/package.py:71-76]().
- **Expectation Diagnostics**: The system automatically parses Expectations to generate diagnostic reports [contrib/cli/great_expectations_contrib/package.py:106-113]().
- **Social Metadata**: Tracks `DomainExpert` [contrib/cli/great_expectations_contrib/package.py:62-69]() and `GitHubUser` [contrib/cli/great_expectations_contrib/package.py:42-46]() info for community recognition.

For details on using the management tools, see [Contrib CLI and Package Management](#11.1).

**Sources:**
- [contrib/cli/great_expectations_contrib/package.py:1-120]()
- [assets/scripts/build_package_gallery.py:25-40]()

---

### Notable Extension Families

The `contrib/` directory hosts several high-impact integrations and experimental statistical suites.

#### 1. DataProfiler Integration
The `capitalone_dataprofiler_expectations` package provides a deep integration with Capital One's DataProfiler. It includes:
- **`DataProfilerColumnDomainBuilder`**: Emits domains based on DataProfiler reports [contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/rule_based_profiler/domain_builder/data_profiler_column_domain_builder.py:29-32]().
- **`DataProfilerStructuredDataAssistant`**: A specialized Data Assistant for automated profiling [contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/rule_based_profiler/data_assistant/data_profiler_structured_data_assistant.py:34-37]().

#### 2. Experimental Statistical Expectations
The `great_expectations_experimental` suite contains advanced statistical Expectations such as:
- **Kurtosis & Skew**: `ExpectColumnKurtosisToBeBetween` [contrib/experimental/great_expectations_experimental/expectations/expect_column_kurtosis_to_be_between.py:102]() and `ExpectColumnSkewToBeBetween` [contrib/experimental/great_expectations_experimental/expectations/expect_column_skew_to_be_between.py:160]().
- **Distributional Distance**: `ExpectColumnWassersteinDistanceToBeLessThan` [contrib/experimental/great_expectations_experimental/expectations/expect_column_wasserstein_distance_to_be_less_than.py:134]().
- **Normality Tests**: `ExpectColumnValuesToBeNormallyDistributed` [contrib/experimental/great_expectations_experimental/expectations/expect_column_values_to_be_normally_distributed.py:123]().

For a full list of available extensions, see [Notable Contrib Packages](#11.2).

**Sources:**
- [contrib/capitalone_dataprofiler_expectations/capitalone_dataprofiler_expectations/rule_based_profiler/data_assistant/data_profiler_structured_data_assistant.py:34-70]()
- [contrib/experimental/great_expectations_experimental/expectations/expect_column_kurtosis_to_be_between.py:19-58]()
- [contrib/experimental/great_expectations_experimental/expectations/expect_column_wasserstein_distance_to_be_less_than.py:16-38]()

---

### Architecture: From Contrib Code to Gallery

The following diagrams illustrate how community-contributed code is processed into the global GX ecosystem.

#### Package Discovery and Registration
This diagram shows how the `build_package_gallery.py` script bridges the physical file structure to the serialized manifest used by the web gallery.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Contrib Directory"]
        B["Package Info"]
        C["Expectation Gallery"]
    end

    subgraph "Code Entity Space"
        A --> D["contrib/ (File System)"]
        D --> E["gather_all_contrib_package_paths()"]
        E --> F["package_info.yml"]
        F --> G["GreatExpectationsContribPackageManifest"]
        G --> H["sync_package()"]
        H --> I["package_manifests--staging.json"]
        I --> C
    end
    
    style A stroke-dasharray: 5 5
    style B stroke-dasharray: 5 5
    style C stroke-dasharray: 5 5
```
**Sources:**
- [assets/scripts/build_package_gallery.py:25-40]()
- [assets/scripts/build_package_gallery.py:43-76]()
- [contrib/cli/great_expectations_contrib/package.py:79-97]()

#### Metric Implementation Flow
This diagram maps how experimental expectations utilize the `ExecutionEngine` to resolve custom metrics defined in `contrib/`.

```mermaid
graph LR
    subgraph "Natural Language Space"
        J["Custom Expectation"]
        K["Metric Calculation"]
        L["Data Backend"]
    end

    subgraph "Code Entity Space"
        J --> M["ColumnAggregateExpectation"]
        M --> N["metric_dependencies"]
        N --> O["ColumnAggregateMetricProvider"]
        O --> P["@column_aggregate_value"]
        P --> Q["PandasExecutionEngine"]
        P --> R["SparkDFExecutionEngine"]
        Q --> L
        R --> L
    end

    style J stroke-dasharray: 5 5
    style K stroke-dasharray: 5 5
    style L stroke-dasharray: 5 5
```
**Sources:**
- [contrib/experimental/great_expectations_experimental/expectations/expect_column_kurtosis_to_be_between.py:19-26]()
- [contrib/experimental/great_expectations_experimental/expectations/expect_column_kurtosis_to_be_between.py:55-57]()
- [contrib/experimental/great_expectations_experimental/expectations/expect_column_discrete_entropy_to_be_between.py:39-49]()

---

### Child Pages
- **[Contrib CLI and Package Management](#11.1)**: Deep dive into the `great_expectations_contrib` tool, automated diagnostic generation, and the publishing workflow.
- **[Notable Contrib Packages](#11.2)**: Detailed breakdown of the DataProfiler integration, statistical suites, and specialized geospatial/time-series packages.

---

