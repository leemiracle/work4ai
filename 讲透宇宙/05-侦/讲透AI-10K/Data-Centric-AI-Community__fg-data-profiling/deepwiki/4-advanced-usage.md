<!-- source: DeepWiki mcp.deepwiki.com · repo Data-Centric-AI-Community/fg-data-profiling · page 4 Advanced Usage · fetched 2026-11-19 -->

# Advanced Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/features/big_data.md](docs/features/big_data.md)
- [docs/features/sensitive_data.md](docs/features/sensitive_data.md)
- [setup.py](setup.py)
- [src/ydata_profiling/__init__.py](src/ydata_profiling/__init__.py)

</details>



The `fg-data-profiling` library provides a suite of advanced features designed for power users and production workflows. Beyond standard univariate and multivariate analysis, the system supports comparing multiple datasets (e.g., for detecting training/serving drift), handling sensitive PII data through redaction and mocking, and integrating with data quality frameworks like Great Expectations.

The following diagram maps the high-level advanced features to their primary entry points in the codebase.

### Advanced Feature Map
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Dataset Comparison"]
        B["PII Handling"]
        C["Data Quality Validation"]
        D["Persistence & Performance"]
    end

    subgraph "Code Entity Space"
        A --> COMPARE["compare() in src/data_profiling/compare_reports.py"]
        B --> SENSITIVE["redact_summary() in src/data_profiling/model/summarizer.py"]
        C --> GX["ExpectationsReport in src/data_profiling/expectations_report.py"]
        D --> SERIAL["SerializeReport in src/data_profiling/serialize_report.py"]
    end

    COMPARE --- PR["ProfileReport"]
    GX --- PR
    SERIAL --- PR
```
**Sources:** [src/ydata_profiling/__init__.py:11-13](), [docs/features/sensitive_data.md:9-11]()

---

## Dataset Comparison
The comparison feature allows users to visualize differences between two or more datasets side-by-side in a single report. This is commonly used for analyzing train/test splits or monitoring temporal drift in data distributions.

The logic is driven by the `compare()` function, which merges multiple `ProfileReport` objects. Internally, it utilizes `_update_merge_dict` to align statistics across reports and renders them using distinct color schemes defined in the `primary_colors` configuration.

For details, see [Dataset Comparison](#4.1).

**Sources:** [src/ydata_profiling/__init__.py:11-11](), [README.md:109-109]()

---

## Sensitive Data and PII Handling
For datasets containing Private Identifiable Information (PII), the library offers a `sensitive=True` preset. This configuration automatically disables potentially leaky features such as raw data samples and duplicate row listings.

Users can further customize this behavior by:
- Using `redact_summary()` to mask specific variable types (e.g., `CatVars`, `TextVars`).
- Injecting custom mock data into the sample section using the `sample` parameter in `ProfileReport`.
- Disabling specific aggregates that might leak information (min/max on sensitive strings).

For details, see [Sensitive Data and PII Handling](#4.2).

**Sources:** [docs/features/sensitive_data.md:1-42](), [README.md:134-134]()

---

## Great Expectations Integration
The library integrates with [Great Expectations](https://greatexpectations.io/) via the `ExpectationsReport` mixin. This allows users to automatically generate an Expectation Suite based on the profiling results.

The `ExpectationHandler` maps internal profiling types to specific validation algorithms. Users can export these suites using `to_expectation_suite()`, which supports integration with a `data_context` for automated validation and Data Docs generation.

For details, see [Great Expectations Integration](#4.3).

**Sources:** [src/data_profiling/expectations_report.py:1-50](), [README.md:110-110]()

---

## Serialization and Caching
To support long-running analysis and distributed workflows, `ProfileReport` implements the `SerializeReport` mixin. This enables saving the state of a report (including the computed `BaseDescription`) using `pickle`.

The system manages a four-stage internal cache:
1. `_description_set`: Raw statistical data.
2. `_report`: The presentation structure.
3. `_html`: Rendered HTML string.
4. `_widgets`: Jupyter widget objects.

Users can utilize `lazy=True` to initialize a report without immediate computation, or `invalidate_cache()` to force re-computation after configuration changes.

For details, see [Serialization and Caching](#4.4).

**Sources:** [src/data_profiling/serialize_report.py:1-30](), [docs/features/big_data.md:114-121]()

---

## System Integration Flow
The following diagram illustrates how advanced components interact with the core `ProfileReport` lifecycle.

```mermaid
sequenceDiagram
    participant U as User Code
    participant PR as ProfileReport
    participant SR as SerializeReport
    participant GX as ExpectationsReport
    participant CR as compare_reports

    U->>PR: init(df, lazy=True)
    Note over PR: Cache is empty
    U->>PR: to_file()
    PR->>PR: describe()
    PR->>SR: _description_set cached
    U->>GX: to_expectation_suite()
    GX->>PR: reads _description_set
    U->>CR: compare([report1, report2])
    CR->>U: side-by-side HTML
```
**Sources:** [src/data_profiling/profile_report.py:1-100](), [src/data_profiling/serialize_report.py:1-20]()

---

