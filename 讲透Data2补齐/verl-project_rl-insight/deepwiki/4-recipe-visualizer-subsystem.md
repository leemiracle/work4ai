<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/rl-insight · page 4 Recipe: Visualizer Subsystem · fetched 2026-11-22 -->

# Recipe: Visualizer Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recipe/data/data_checker.py](recipe/data/data_checker.py)
- [recipe/data/rules.py](recipe/data/rules.py)
- [recipe/visualizer/__init__.py](recipe/visualizer/__init__.py)
- [recipe/visualizer/memory_template.html](recipe/visualizer/memory_template.html)
- [recipe/visualizer/memory_visualizer.py](recipe/visualizer/memory_visualizer.py)

</details>



The **Visualizer Subsystem** is the final stage of the RL-Insight offline analysis pipeline. It transforms processed performance data (typically in the form of a `pd.DataFrame`) into visual representations, primarily interactive HTML Gantt charts, static PNG images, expert load heatmaps for Mixture-of-Experts (MoE) models, or specialized NPU memory allocation timelines. This layer is decoupled from the data parsing logic, allowing the same visualization engine to support multiple profiler sources as long as they conform to the required data schema [recipe/visualizer/visualizer.py:23-31]().

As a parent page, this section provides a high-level overview of the visualizer registry and its four primary implementations. For deeper technical details, refer to the respective child pages linked below:
- [BaseVisualizer, Registry, and RLTimelineVisualizer](#4.1) — Documents base classes, registry decorators, and pipeline wiring.
- [Gantt Chart Generation](#4.2) — Deep dive into preprocessing, downsampling, and Plotly figure assembly.
- [GMM Expert Load Heatmap Visualizer](#4.3) — Documents MoE expert load heatmaps and phase detection.
- [Memory Visualizer (Interactive HTML Timeline)](#4.4) — Documents dual-chart memory timeline generation, sidecars, and large-scale segmentation.

### High-Level Architecture

The subsystem employs a registry pattern to manage different visualization outputs. The `RLTimelineVisualizer`, `RLTimelinePNGVisualizer`, `GmmVisualizer`, and `MemoryVisualizer` act as the primary orchestrators for their respective formats, while the `CLUSTER_VISUALIZER_REGISTRY` maintains a mapping of available visualization implementations [recipe/visualizer/visualizer.py:34-44]().

#### System Component Mapping
The following diagram illustrates how high-level visualization concepts map to specific code entities within the `recipe/visualizer/` directory.

**Visualizer Logic Flow**
```mermaid
graph TD
    subgraph Natural_Language_Space
        A["VisualizerFactory"]
        B["HTMLVisualization"]
        C["PNGVisualization"]
        D["GMMHeatmap"]
        E["MemoryTimeline"]
        F["AbstractInterface"]
        G["RegistryStorage"]
    end

    subgraph Code_Entity_Space
        A1["get_cluster_visualizer_cls"]
        B1["RLTimelineVisualizer"]
        C1["RLTimelinePNGVisualizer"]
        D1["GmmVisualizer"]
        E1["MemoryVisualizer"]
        F1["BaseVisualizer"]
        G1["CLUSTER_VISUALIZER_REGISTRY"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1
    E --- E1
    F --- F1
    G --- G1

    A1 -->|"looks up in"| G1
    A1 -->|"returns"| B1
    A1 -->|"returns"| C1
    A1 -->|"returns"| D1
    A1 -->|"returns"| E1
    B1 --"inherits"--> F1
    C1 --"inherits"--> F1
    D1 --"inherits"--> F1
    E1 --"inherits"--> F1
```
Sources: [recipe/visualizer/visualizer.py:23-52](), [recipe/visualizer/__init__.py:15-32](), [recipe/visualizer/memory_visualizer.py:33-43]()

---

### BaseVisualizer, Registry, and RLTimelineVisualizer

The visualizer layer is built on an extensible registration system that allows the `OfflineInsightPipeline` to swap between output formats via configuration [recipe/visualizer/visualizer.py:23-52]().

*   **BaseVisualizer**: An abstract base class defining the `run(data)` interface and setting the default input handling [recipe/visualizer/visualizer.py:23-31]().
*   **Registry Pattern**: Uses `CLUSTER_VISUALIZER_REGISTRY` to store mappings between strings and their corresponding `BaseVisualizer` subclasses [recipe/visualizer/visualizer.py:34-44]().
*   **Factory Method**: `get_cluster_visualizer_cls(name)` retrieves the appropriate class from the registry based on the pipeline configuration [recipe/visualizer/visualizer.py:47-52]().
*   **Implementations**:
    *   `RLTimelineVisualizer`: Registered as `"html"`, generates interactive Plotly-based HTML files [recipe/visualizer/timeline_visualizer.py:15-16]().
    *   `RLTimelinePNGVisualizer`: Registered as `"png"`, generates static images using the `kaleido` engine [recipe/visualizer/timeline_visualizer.py:16-16]().

For details on the visualizer class hierarchy, the configuration parameters, and the `run()` dispatch logic, see **[BaseVisualizer, Registry, and RLTimelineVisualizer](#4.1)**.

Sources: [recipe/visualizer/visualizer.py:23-52](), [recipe/visualizer/__init__.py:15-32](), [recipe/visualizer/timeline_visualizer.py:15-16]()

---

### Gantt Chart Generation

The primary logic for creating the RL Timeline resides in a series of data processing steps. Both HTML and PNG visualizers share similar logic for preparing the data before rendering.

**Data Transformation Pipeline**
```mermaid
flowchart LR
    input["RawDataFrame"] --> preprocess["load_and_preprocess"]
    preprocess --> merge["merge_short_events"]
    merge --> downsample["downsample_if_needed"]
    downsample --> build["build_traces"]
    build --> assemble["assemble_figure / assemble_static_figure"]
    assemble --> output["HTML / PNG File"]
```
Sources: [recipe/visualizer/timeline_visualizer.py:15-16]()

#### Key Pipeline Stages:
1.  **Preprocessing**: Normalizes column names, filters invalid rows, and aligns all timestamps to a relative offset [recipe/visualizer/timeline_visualizer.py:15-16]().
2.  **Event Merging**: Consolidates events shorter than a specific threshold to reduce visual noise [recipe/visualizer/timeline_visualizer.py:15-16]().
3.  **Downsampling**: Performs per-domain sampling when record counts exceed limits to ensure performance [recipe/visualizer/timeline_visualizer.py:15-16]().
4.  **Y-Axis Mapping**: Calculates vertical spacing and labels based on the combination of roles and rank IDs [recipe/visualizer/timeline_visualizer.py:15-16]().
5.  **Figure Assembly**: Generates Plotly traces and assembles the final figure with layout configurations [recipe/visualizer/timeline_visualizer.py:15-16]().

For a deep dive into the helper functions and `FigureConfig` fields, see **[Gantt Chart Generation](#4.2)**.

Sources: [recipe/visualizer/timeline_visualizer.py:15-16]()

---

### GMM Expert Load Heatmap Visualizer

The `GmmVisualizer` is a specialized visualizer for Mixture-of-Experts (MoE) workloads, visualizing load distribution across experts over training steps and layers [recipe/visualizer/gmm_visualizer.py:21-22]().

*   **Phase Detection**: Detects forward phases by identifying consecutive identical expert load signatures and truncates backward/recompute phases using a `gmm_per_layer` threshold [recipe/visualizer/gmm_visualizer.py:21-22]().
*   **Heatmap Assembly**: Uses `matplotlib` to render a heatmap where the Y-axis represents layers and the X-axis represents expert indices [recipe/visualizer/gmm_visualizer.py:21-22]().
*   **Visual Cues**: Includes a segment color bar on the left to distinguish between steps, roles, and ranks [recipe/visualizer/gmm_visualizer.py:21-22]().

For details on the phase detection algorithm, heatmap assembly, and output configuration, see **[GMM Expert Load Heatmap Visualizer](#4.3)**.

Sources: [recipe/visualizer/gmm_visualizer.py:21-22]()

---

### Memory Visualizer (Interactive HTML Timeline)

The `MemoryVisualizer` generates a specialized interactive HTML timeline for analyzing Ascend NPU memory allocation behavior [recipe/visualizer/memory_visualizer.py:33-40]().

*   **Dual-Chart Architecture**: Produces a self-contained HTML page using `memory_template.html` [recipe/visualizer/memory_template.html:1-42]() that features:
    *   **Chart 1**: A cumulative memory usage trend line over time [recipe/visualizer/memory_visualizer.py:59-60]().
    *   **Chart 2**: An operator Gantt chart showing individual allocation lifecycles [recipe/visualizer/memory_visualizer.py:61-62]().
*   **Data Optimization**: Employs `_MAX_TIMELINE_POINTS=2000` downsampling for the trend line and deduplication mechanisms to manage file sizes [recipe/visualizer/memory_visualizer.py:45-45](), [recipe/visualizer/memory_visualizer.py:177-182]().
*   **Interactive Details**: Provides a detail panel displaying operator metadata and full call stacks when a bar is clicked [recipe/visualizer/memory_template.html:44-46]().
*   **Large-Data Handling**: Supports segmentation logic to split results into multiple HTML files for million-scale events [recipe/visualizer/memory_visualizer.py:115-119]().

For details on the interactive HTML output, sidecar data handling, and large-data segmentation logic, see **[Memory Visualizer (Interactive HTML Timeline)](#4.4)**.

Sources: [recipe/visualizer/memory_visualizer.py:33-182](), [recipe/visualizer/memory_template.html:1-120]()

---

### Summary of Visualizer Components

| Component | File Reference | Responsibility |
| :--- | :--- | :--- |
| `CLUSTER_VISUALIZER_REGISTRY` | [recipe/visualizer/visualizer.py:34-44]() | Dictionary mapping string keys to visualizer classes. |
| `BaseVisualizer` | [recipe/visualizer/visualizer.py:23-31]() | Abstract interface for all visualization modules. |
| `RLTimelineVisualizer` | [recipe/visualizer/timeline_visualizer.py:15-15]() | Main class for interactive HTML timeline generation. |
| `RLTimelinePNGVisualizer` | [recipe/visualizer/timeline_visualizer.py:16-16]() | Main class for static PNG timeline generation using Kaleido. |
| `GmmVisualizer` | [recipe/visualizer/gmm_visualizer.py:21-22]() | Specialized visualizer for MoE expert load heatmaps. |
| `MemoryVisualizer` | [recipe/visualizer/memory_visualizer.py:33-40]() | Specialized visualizer for NPU memory allocation timelines. |
| `get_cluster_visualizer_cls` | [recipe/visualizer/visualizer.py:47-52]() | Factory function to retrieve registered visualizers. |

Sources: [recipe/visualizer/visualizer.py:23-52](), [recipe/visualizer/__init__.py:15-32](), [recipe/visualizer/memory_visualizer.py:33-42]()

---

