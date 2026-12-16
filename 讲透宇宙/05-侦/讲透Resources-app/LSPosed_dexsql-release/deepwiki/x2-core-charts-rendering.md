<!-- source: DeepWiki mcp.deepwiki.com · repo LSPosed/dexsql-release · extra page Core Charts & Rendering · fetched 2026-11-16 -->

# Core Charts & Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/charts/calls.svg](benchmarks/charts/calls.svg)
- [benchmarks/charts/compound.svg](benchmarks/charts/compound.svg)
- [benchmarks/charts/memory.svg](benchmarks/charts/memory.svg)
- [benchmarks/charts/private-memory.svg](benchmarks/charts/private-memory.svg)
- [benchmarks/charts/startup.svg](benchmarks/charts/startup.svg)
- [benchmarks/charts/warm.svg](benchmarks/charts/warm.svg)
- [benchmarks/render_charts.py](benchmarks/render_charts.py)

</details>



This page details the chart rendering subsystem implemented in `benchmarks/render_charts.py` and the resulting SVG visualization assets (`startup.svg`, `warm.svg`, `calls.svg`, `compound.svg`, `memory.svg`, `private-memory.svg`) located in the benchmarks directory.

---

## 1. Subsystem Architecture & Configuration

The chart generation pipeline reads expanded JSON benchmark datasets and produces publication-grade vector graphics using `matplotlib`. The rendering engine is configured in headless aggregation mode (`Agg`) to prevent GUI dependencies during automated builds.

The global styling, backend ordering, color palettes, and axis limits are defined at the module level of `benchmarks/render_charts.py`:
- `ORDER` and `LABELS`: Dictates the sequence and display names for query engines and analysis tools (e.g., `dexsql`, `dexdec`, `ddc`, `asc`, `garlic`, `jadx-core`, `jadx-mcp`, `droidsaw-cli`) [benchmarks/render_charts.py:10-11]().
- `COLORS`: Assigns consistent hexadecimal color codes to each backend [benchmarks/render_charts.py:12]().
- `AXIS_LIMITS`: Sets hard boundaries or scaling thresholds for distinct query categories (`class`, `method`, `string`, `callers`, `twohop`, `string_call`, `four_fact`, `complex`) [benchmarks/render_charts.py:13-14]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language & Configuration Space"]
        N1["QQ 9.3.55 Expanded JSON Results"] --> N2["Backend Labels & Query Descriptions"]
    end
    subgraph CodeEntitySpace["Code Entity Space (render_charts.py)"]
        N2 --> C1["ORDER and LABELS dicts"]
        C1 --> C2["timing() function"]
        C1 --> C3["memory() function"]
        C2 --> C4["decorate() and style()"]
        C3 --> C4
        C4 --> C5["save() function"]
        C5 --> C6["Matplotlib SVG & PNG Export"]
    end
```
*Sources: [benchmarks/render_charts.py:1-99]()*

---

## 2. Core Rendering Functions & Data Flow

The script exposes two primary plotting drivers: `timing()` for query latencies across different complexity categories, and `memory()` for measuring RSS and Private Bytes across process trees.

### Styling and Layout Helpers
- `style()`: Updates `matplotlib.rcParams` to set `'DejaVu Sans'` as the base font family, embeds vector paths instead of live text fonts (`svg.fonttype='path'`), and enforces a strict color schema for axes and labels [benchmarks/render_charts.py:16-18]().
- `decorate()`: Removes top, left, and right chart spines, enables gridlines on the x-axis, and pads tick parameters [benchmarks/render_charts.py:28-31]().
- `save()`: Exports figures to `benchmarks/charts/` as clean SVG files with stripped metadata timestamps, optionally saving PNG previews if requested [benchmarks/render_charts.py:19-26]().

### Timing and Latency Charts (`timing`)
The `timing()` function constructs multi-panel vertical subplots corresponding to query kinds. It iterates through the execution status (`ok`, `timeout`, `name_only_result`) to render horizontal bars, handles clipped bars with directional markers (`>`), and annotates exact millisecond metrics [benchmarks/render_charts.py:32-74]().

### Memory Profiling (`memory`)
The `memory()` function aggregates RSS or Private Bytes metrics [benchmarks/render_charts.py:76-99](). It parses peak memory consumption from common class-lookup workflows versus suite-wide peak executions, converting raw byte values into GiB for horizontal bar representations [benchmarks/render_charts.py:84-92]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Memory & Latency Metrics"]
        M1["QQ Query Latency Summary"] --> P1["timing()"]
        M2["Process RSS & Private Bytes"] --> P2["memory()"]
    end
    subgraph CodeEntitySpace["Matplotlib Pipeline"]
        P1 --> S1["benchmarks/charts/calls.svg"]
        P1 --> S2["benchmarks/charts/compound.svg"]
        P1 --> S3["benchmarks/charts/startup.svg"]
        P1 --> S4["benchmarks/charts/warm.svg"]
        P2 --> S5["benchmarks/charts/memory.svg"]
        P2 --> S6["benchmarks/charts/private-memory.svg"]
    end
```
*Sources: [benchmarks/render_charts.py:32-99](), [benchmarks/charts/calls.svg:1-10](), [benchmarks/charts/compound.svg:1-10](), [benchmarks/charts/memory.svg:1-10](), [benchmarks/charts/private-memory.svg:1-10](), [benchmarks/charts/startup.svg:1-10](), [benchmarks/charts/warm.svg:1-10]()*

---

## 3. Generated SVG Chart Artifacts

The rendering scripts write directly into the `benchmarks/charts/` folder. The primary generated SVG outputs include:

| SVG File | Description | Primary Code Source |
| :--- | :--- | :--- |
| `startup.svg` | Cold-start process initialization latencies | [benchmarks/charts/startup.svg:1-15]() |
| `warm.svg` | Warm query execution durations | [benchmarks/charts/warm.svg:1-15]() |
| `calls.svg` | Direct and multi-hop call traversal speeds | [benchmarks/charts/calls.svg:1-15]() |
| `compound.svg` | Complex signature and multi-predicate queries | [benchmarks/charts/compound.svg:1-15]() |
| `memory.svg` | Resident Set Size (RSS) peak process tree memory | [benchmarks/charts/memory.svg:1-15]() |
| `private-memory.svg` | Committed Private Bytes memory profiling | [benchmarks/charts/private-memory.svg:1-15]() |

*Sources: [benchmarks/render_charts.py:1-124](), [benchmarks/charts/startup.svg:1-15](), [benchmarks/charts/warm.svg:1-15](), [benchmarks/charts/calls.svg:1-15](), [benchmarks/charts/compound.svg:1-15](), [benchmarks/charts/memory.svg:1-15](), [benchmarks/charts/private-memory.svg:1-15]()*

---

