<!-- source: DeepWiki mcp.deepwiki.com · repo LSPosed/dexsql-release · extra page Chart Generation (render_chart.py) · fetched 2026-11-16 -->

# Chart Generation (render_chart.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/agent-audit/charts/goals.svg](benchmarks/agent-audit/charts/goals.svg)
- [benchmarks/agent-audit/charts/session.svg](benchmarks/agent-audit/charts/session.svg)
- [benchmarks/agent-audit/charts/total.svg](benchmarks/agent-audit/charts/total.svg)
- [benchmarks/agent-audit/render_chart.py](benchmarks/agent-audit/render_chart.py)

</details>



This page details the `render/render_goals/render_total` pipeline implemented in `benchmarks/agent-audit/render_chart.py` [benchmarks/agent-audit/render_chart.py:1-275]() for generating SVG charts from agent-audit benchmark data. The primary outputs are `session.svg`, `goals.svg`, and `total.svg`, which visualize the performance of DexSQL and `rasc` (a baseline tool) during the Douyin audit replay.

## Overview of `render_chart.py`

The `render_chart.py` script is responsible for loading benchmark results, processing them, and generating various SVG charts using `matplotlib`. It defines styling, data loading, and plotting functions to create informative visualizations of the agent-audit benchmark performance.

Sources:
* [benchmarks/agent-audit/render_chart.py:1-275]()

### Key Functions and Data Flow

The script follows a clear data flow:

1.  **Styling**: The `style()` function [benchmarks/agent-audit/render_chart.py:14-18]() sets global `matplotlib` parameters for consistent chart appearance, including font family, size, and colors.
2.  **Decoration**: The `decorate()` function [benchmarks/agent-audit/render_chart.py:21-30]() customizes the appearance of individual chart axes, such as hiding spines and adding grid lines.
3.  **Geometric Mean Calculation**: The `geomean()` function [benchmarks/agent-audit/render_chart.py:33-34]() calculates the geometric mean of a list of numbers, used for aggregating performance metrics.
4.  **Data Loading**: The `load()` function [benchmarks/agent-audit/render_chart.py:37-50]() reads benchmark results from JSON files located in the `data` subdirectory. It extracts relevant metrics like median wall times, startup times, and thread sweep data for both DexSQL and `rasc`.
5.  **Bar Chart Generation**: The `bars()` function [benchmarks/agent-audit/render_chart.py:53-65]() is a helper for creating bar charts, setting titles, labels, and limits.
6.  **Rendering Pipeline**: The `render()` function [benchmarks/agent-audit/render_chart.py:68-131]() orchestrates the chart generation. It calls `load()` to get the data, applies styling, and then creates multiple subplots for different visualizations.

#### Data Sources

The `load()` function [benchmarks/agent-audit/render_chart.py:37-50]() reads data from the following JSON files:

*   `data/dexsql_benchmark.json`: Contains benchmark results for DexSQL.
*   `data/rasc_benchmark.json`: Contains benchmark results for `rasc`.
*   `data/dexsql_thread_confirmation.json`: Contains thread confirmation data for DexSQL.
*   `data/dexsql_whole_suite.json`: Contains whole suite benchmark results for DexSQL.
*   `data/rasc_whole_suite.json`: Contains whole suite benchmark results for `rasc`.

These files are expected to be in the `benchmarks/agent-audit/data` directory.

Sources:
* [benchmarks/agent-audit/render_chart.py:14-18]()
* [benchmarks/agent-audit/render_chart.py:21-30]()
* [benchmarks/agent-audit/render_chart.py:33-34]()
* [benchmarks/agent-audit/render_chart.py:37-50]()
* [benchmarks/agent-audit/render_chart.py:53-65]()
* [benchmarks/agent-audit/render_chart.py:68-131]()

### Chart Generation Process

The `render()` function [benchmarks/agent-audit/render_chart.py:68-131]() generates three main types of charts:

1.  **Per-goal performance**: This bar chart compares the geometric mean of "hot" (dataset already open) and "cold" (including startup and APK opening) performance for DexSQL and `rasc` across 17 analysis goals [benchmarks/agent-audit/render_chart.py:78-86]().
2.  **Opening and whole session performance**: This bar chart compares the time taken for opening the APK, starting the MCP server, and the total time for the entire 17-goal session for both DexSQL and `rasc` [benchmarks/agent-audit/render_chart.py:88-96]().
3.  **Cumulative time as questions accumulate**: This line chart extrapolates the cumulative time for DexSQL and `rasc` as the number of goals increases, highlighting the break-even point where DexSQL's session-based approach becomes more efficient [benchmarks/agent-audit/render_chart.py:97-117]().

The generated charts are saved as SVG files in the `benchmarks/agent-audit/charts` directory. If a `preview_dir` argument is provided, PNG previews are also saved.

Sources:
* [benchmarks/agent-audit/render_chart.py:68-131]()
* [benchmarks/agent-audit/render_chart.py:78-86]()
* [benchmarks/agent-audit/render_chart.py:88-96]()
* [benchmarks/agent-audit/render_chart.py:97-117]()
* [benchmarks/agent-audit/render_chart.py:124-131]()

### `session.svg` Output

The `session.svg` chart [benchmarks/agent-audit/charts/session.svg:1-231]() is generated by the `render()` function [benchmarks/agent-audit/render_chart.py:68-131]() and combines the three types of visualizations described above into a single figure. It provides a comprehensive overview of DexSQL's performance advantages over `rasc` in a session-based context.

Title: "session.svg"
```mermaid
graph TD
    A[Start render_chart.py] --> B{Call render()};
    B --> C[Load Data (load())];
    C --> D[Apply Styling (style())];
    D --> E[Create Figure and GridSpec];
    E --> F[Generate "Per goal" Bar Chart (bars())];
    F --> G[Generate "Opening and whole session" Bar Chart (bars())];
    G --> H[Generate "Cumulative time" Line Chart];
    H --> I[Add Annotations and Notes];
    I --> J[Save session.svg];
    J --> K[End];

    subgraph Data Loading
        C --> C1[Read dexsql_benchmark.json];
        C --> C2[Read rasc_benchmark.json];
        C --> C3[Read dexsql_thread_confirmation.json];
        C --> C4[Read dexsql_whole_suite.json];
        C --> C5[Read rasc_whole_suite.json];
    end

    subgraph Chart Components
        F --> F1["Per goal · geometric mean of 17 goals"];
        G --> G1["Opening and the whole 17-goal session"];
        H --> H1["Cumulative time as questions accumulate"];
    end

    style C1 fill:#ace,stroke:#333,stroke-width:2px
    style C2 fill:#ace,stroke:#333,stroke-width:2px
    style C3 fill:#ace,stroke:#333,stroke-width:2px
    style C4 fill:#ace,stroke:#333,stroke-width:2px
    style C5 fill:#ace,stroke:#333,stroke-width:2px
    style J fill:#afa,stroke:#333,stroke-width:2px
```
Sources:
* [benchmarks/agent-audit/render_chart.py:68-131]()
* [benchmarks/agent-audit/charts/session.svg:1-231]()

### `goals.svg` Output

The `goals.svg` chart [benchmarks/agent-audit/charts/goals.svg:1-231]() is a standalone visualization focusing on the per-goal performance comparison between DexSQL and `rasc`. While not explicitly generated as a separate file in the provided `render()` function, it represents a logical component of the overall `session.svg` output, specifically the "Per goal · geometric mean of 17 goals" section.

Sources:
* [benchmarks/agent-audit/charts/goals.svg:1-231]()

### `total.svg` Output

The `total.svg` chart [benchmarks/agent-audit/charts/total.svg:1-215]() is another standalone visualization, focusing on the overall session performance and the cumulative time analysis. Similar to `goals.svg`, it represents logical components within the `session.svg` output, specifically the "Opening and the whole 17-goal session" and "Cumulative time as questions accumulate" sections.

Sources:
* [benchmarks/agent-audit/charts/total.svg:1-215]()

### Code Entity to Output Mapping

Title: "Code Entity to Output Mapping"
```mermaid
graph TD
    subgraph Python Script
        A[benchmarks/agent-audit/render_chart.py] --> B{load()};
        B --> C{style()};
        B --> D{decorate()};
        B --> E{geomean()};
        B --> F{bars()};
        B --> G{render()};
    end

    subgraph Data Inputs
        DI1[data/dexsql_benchmark.json] --> B;
        DI2[data/rasc_benchmark.json] --> B;
        DI3[data/dexsql_thread_confirmation.json] --> B;
        DI4[data/dexsql_whole_suite.json] --> B;
        DI5[data/rasc_whole_suite.json] --> B;
    end

    subgraph Chart Outputs
        CO1[charts/session.svg];
        CO2[charts/goals.svg];
        CO3[charts/total.svg];
    end

    G -- orchestrates --> CO1;
    G -- implicitly contains --> CO2;
    G -- implicitly contains --> CO3;

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style DI1 fill:#afa,stroke:#333,stroke-width:2px
    style DI2 fill:#afa,stroke:#333,stroke-width:2px
    style DI3 fill:#afa,stroke:#333,stroke-width:2px
    style DI4 fill:#afa,stroke:#333,stroke-width:2px
    style DI5 fill:#afa,stroke:#333,stroke-width:2px
    style CO1 fill:#add8e6,stroke:#333,stroke-width:2px
    style CO2 fill:#add8e6,stroke:#333,stroke-width:2px
    style CO3 fill:#add8e6,stroke:#333,stroke-width:2px
```
Sources:
* [benchmarks/agent-audit/render_chart.py:1-275]()
* [benchmarks/agent-audit/charts/session.svg:1-231]()
* [benchmarks/agent-audit/charts/goals.svg:1-231]()
* [benchmarks/agent-audit/charts/total.svg:1-215]()

---

