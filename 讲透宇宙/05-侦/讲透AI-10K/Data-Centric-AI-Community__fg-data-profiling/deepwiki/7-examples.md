<!-- source: DeepWiki mcp.deepwiki.com · repo Data-Centric-AI-Community/fg-data-profiling · page 7 Examples · fetched 2026-11-19 -->

# Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [examples/census/census.py](examples/census/census.py)
- [examples/meteorites/meteorites.ipynb](examples/meteorites/meteorites.ipynb)
- [examples/titanic/titanic.ipynb](examples/titanic/titanic.ipynb)
- [examples/titanic/titanic.py](examples/titanic/titanic.py)
- [examples/usaairquality/usaairquality.ipynb](examples/usaairquality/usaairquality.ipynb)
- [examples/usaairquality/usaairquality.py](examples/usaairquality/usaairquality.py)

</details>



The `examples/` directory serves as a practical gallery for the `data-profiling` library, demonstrating how to handle diverse data types, configure advanced analysis settings, and integrate with notebook environments. These examples range from canonical machine learning datasets to complex time-series and multi-entity scenarios.

### Overview of Example Workflows

Most examples follow a standardized pattern using the `ProfileReport` class and the `cache_file` utility to fetch remote data. The following diagram maps the typical flow from raw data to a rendered report as seen in the example scripts.

**Example Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Load Dataset"] --> B["Prepare Data"]
        B --> C["Generate Profile"]
        C --> D["Export/Display"]
    end

    subgraph "Code Entity Space"
        E["cache_file()"] --> F["pd.read_csv()"]
        F --> G["ProfileReport()"]
        G --> H["to_file() / to_widgets()"]
    end

    A --- E
    B --- F
    C --- G
    D --- H
```
Sources: [examples/titanic/titanic.py:3-15](), [examples/usaairquality/usaairquality.py:6-32]()

---

## Standard Dataset Examples

The library includes several "canonical" examples that highlight specific statistical challenges or configuration requirements.

| Example | Primary Focus | Key Features Demonstrated |
| :--- | :--- | :--- |
| **Titanic** | Classification | Basic profiling, `explorative=True` mode, and Jupyter widget integration. |
| **Meteorites** | Mixed Types | Handling coordinates, constant variables, and highly correlated features. |
| **Census** | Metadata | Using `Dataset` configuration for column definitions and author metadata. |
| **USA Air Quality** | Time-Series | Multi-entity profiling using `tsmode=True` and `sortby` parameters. |

### Time-Series Profiling
The USA Air Quality example demonstrates the library's ability to handle temporal data. By setting `tsmode=True`, the `ProfileReport` shifts from standard histograms to line plots and includes Autocorrelation (ACF) and Partial Autocorrelation (PACF) analysis [examples/usaairquality/usaairquality.ipynb:131-138](). It also introduces the `timeseries_heatmap` to visualize data density across different entities [examples/usaairquality/usaairquality.py:8-25]().

### Metadata and Descriptions
The Census example illustrates how to enrich reports with business context. It uses the `data_profiling.config.Dataset` model to inject descriptions, copyright info, and URLs into the final HTML output [examples/census/census.py:50-57]().

For details, see [Standard Dataset Examples](#7.1).

Sources: [examples/titanic/titanic.py:1-16](), [examples/meteorites/meteorites.ipynb:99-118](), [examples/census/census.py:43-62](), [examples/usaairquality/usaairquality.py:27-32]()

---

## Feature-Specific Examples

Beyond full datasets, specific scripts in `examples/features/` (and specialized notebooks) showcase individual library capabilities.

**Feature Mapping to Code Entities**
```mermaid
graph LR
    subgraph "Library Features"
        "Time-Series Support" --> TS["tsmode=True"]
        "Interactive UI" --> WIDGETS["to_widgets()"]
        "Rich Metadata" --> DESC["variables.descriptions"]
        "Deep Analysis" --> EXPLORATIVE["explorative=True"]
    end

    subgraph "Implementation Site"
        TS --- "ProfileReport"
        WIDGETS --- "data_profiling.ProfileReport"
        DESC --- "data_profiling.config.Dataset"
        EXPLORATIVE --- "ProfileReport.__init__"
    end
```
Sources: [examples/usaairquality/usaairquality.ipynb:171-176](), [examples/titanic/titanic.ipynb:97-98](), [examples/census/census.py:57-60]()

### Advanced Analytics
*   **Correlations:** Examples demonstrate the "Auto" correlation mode which selects the best measure (Pearson, Spearman, etc.) based on the data type.
*   **Unicode/Text:** Demonstrates Russian vocabulary analysis and character-level profiling.
*   **Sensitive Data:** Scripts showing how to mask PII or redact specific summaries using the `sensitive` preset.
*   **Image/URL:** Specialized profiling for EXIF metadata in images and structure analysis for URLs.
*   **Spark:** Large-scale profiling using the PySpark backend.

For details, see [Feature-Specific Examples](#7.2).

Sources: [examples/meteorites/meteorites.ipynb:161-173](), [examples/usaairquality/usaairquality.ipynb:131-139]()

---

