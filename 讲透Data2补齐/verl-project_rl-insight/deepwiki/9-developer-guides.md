<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/rl-insight · page 9 Developer Guides · fetched 2026-11-22 -->

# Developer Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/recipe/data/data_specification.md](docs/recipe/data/data_specification.md)
- [docs/recipe/developer_guides/baseclusterparser_interface.md](docs/recipe/developer_guides/baseclusterparser_interface.md)
- [docs/recipe/developer_guides/extending_guide.md](docs/recipe/developer_guides/extending_guide.md)
- [docs/recipe/developer_guides/rule_extending_guide.md](docs/recipe/developer_guides/rule_extending_guide.md)
- [docs/recipe/overview/architecture.md](docs/recipe/overview/architecture.md)
- [docs/recipe/utils/mstx_preprocessing.md](docs/recipe/utils/mstx_preprocessing.md)

</details>



This page provides an overview of the extension points within the `rl-insight` recipe subsystem and introduces applied tuning case studies. It is designed for developers who wish to integrate new profiler backend parsers, implement custom validation rules, define entirely new analysis pipelines, or diagnose complex performance bottlenecks using RL-Insight tools [docs/recipe/developer_guides/extending_guide.md:7-44]().

The framework is built on a modular architecture that decouples data validation, parsing, visualization, and orchestration using registries and abstract base classes [docs/recipe/developer_guides/extending_guide.md:7-44](), [docs/recipe/overview/architecture.md:25-32]().

### Extension Points Overview

The framework provides primary layers for customization and extension:
1.  **DataRule**: Defines data contracts and validation logic for inputs and intermediate results across pipeline boundaries [docs/recipe/developer_guides/extending_guide.md:7-14]().
2.  **Parser/Visualizer**: Implements the logic for transforming raw hardware/profiler data into structured events (`EventRow`, `GmmRow`, `MemoryEventRow`) and then into visual artifacts [docs/recipe/developer_guides/extending_guide.md:16-36](), [docs/recipe/developer_guides/baseclusterparser_interface.md:42-67]() [docs/recipe/data/data_specification.md:1-189]().
3.  **Pipeline**: Orchestrates the execution flow between data checkers, parsers, and visualizers [docs/recipe/developer_guides/extending_guide.md:38-44]().

**RL-Insight Extension Architecture**
```mermaid
graph TD
    subgraph "RegistrySpace"
        PR["recipe/parser/parser.py::CLUSTER_PARSER_REGISTRY"]
        VR["recipe/visualizer/visualizer.py::CLUSTER_VISUALIZER_REGISTRY"]
        PLR["recipe/main.py::SUPPORTED_PIPELINE_TYPES"]
    end

    subgraph "LogicSpace"
        BCP["recipe/parser/parser.py::BaseClusterParser"]
        BV["recipe/visualizer/visualizer.py::BaseVisualizer"]
        OP["recipe/pipeline/offline_insight_pipeline.py::OfflineInsightPipeline"]
        DC["recipe/data/data_checker.py::DataChecker"]
    end

    subgraph "DataContractSpace"
        DE["recipe/data/data_checker.py::DataEnum"]
        VR_RULE["recipe/data/rules.py::ValidationRule"]
    end

    OP -->|calls| DC
    OP -->|orchestrates| BCP
    OP -->|orchestrates| BV
    
    BCP -.->|registers_in| PR
    BV -.->|registers_in| VR
    DC -.->|uses| DE
    DE -.->|binds| VR_RULE
```
Sources: [docs/recipe/developer_guides/extending_guide.md:7-44](), [docs/recipe/overview/architecture.md:25-32]()

---

### 1. Extending DataRules

`DataRule` instances describe the morphology and constraints of data across pipeline boundaries [docs/recipe/developer_guides/extending_guide.md:7-10](). Developers extend this layer when introducing new input formats or modifying semantic fields.

The extension process involves:
*   Adding a new identifier to `DataEnum` [docs/recipe/developer_guides/extending_guide.md:11]().
*   Implementing a `ValidationRule` subclass in `recipe/data/rules.py` by overriding `check(data)` and exposing `error_message` [docs/recipe/developer_guides/extending_guide.md:12](), [docs/recipe/developer_guides/rule_extending_guide.md:9-23]().
*   Mounting the rule in `DataChecker.rules` within `recipe/data/data_checker.py` [docs/recipe/developer_guides/extending_guide.md:12](), [docs/recipe/developer_guides/rule_extending_guide.md:32-37]().
*   Setting the `input_type` attribute on corresponding consumers to match the new `DataEnum` [docs/recipe/developer_guides/extending_guide.md:13]().

For detailed implementation steps and multi-step rule chaining patterns, see [BaseClusterParser Interface Reference and DataRule Extension](#9.2).

Sources: [docs/recipe/developer_guides/extending_guide.md:7-15](), [docs/recipe/developer_guides/rule_extending_guide.md:7-57]()

---

### 2. Extending Parsers and Visualizers

Parsers and Visualizers serve as the functional engines of `OfflineInsightPipeline` [docs/recipe/developer_guides/extending_guide.md:16-18](). 
*   **Parsers**: Inherit from `BaseClusterParser` to process backend-specific profiling artifacts into a unified `EventRow` format [docs/recipe/developer_guides/baseclusterparser_interface.md:7-21](), [docs/recipe/developer_guides/baseclusterparser_interface.md:42-49]().
*   **Visualizers**: Inherit from `BaseVisualizer` to consume structured parser outputs and produce HTML timelines, static charts, or heatmaps [docs/recipe/developer_guides/extending_guide.md:28-34]().

**System Integration Flow**
```mermaid
graph LR
    subgraph "ParserImplementation"
        CP["recipe/parser/parser.py::BaseClusterParser"] -->|register_cluster_parser| PREG["recipe/parser/parser.py::CLUSTER_PARSER_REGISTRY"]
        CP -->|implements| BCP_RUN["recipe/parser/parser.py::BaseClusterParser.run"]
    end

    subgraph "VisualizerImplementation"
        CV["recipe/visualizer/visualizer.py::BaseVisualizer"] -->|register_cluster_visualizer| VREG["recipe/visualizer/visualizer.py::CLUSTER_VISUALIZER_REGISTRY"]
        CV -->|implements| BV_RUN["recipe/visualizer/visualizer.py::BaseVisualizer.run"]
    end

    PREG --> Main["recipe/main.py"]
    VREG --> Main
```
Sources: [docs/recipe/developer_guides/extending_guide.md:16-36](), [docs/recipe/developer_guides/baseclusterparser_interface.md:9-21]()

For step-by-step guides on implementing the `BaseClusterParser` execution lifecycle (`allocate_prof_data` and `parse_analysis_data`) or `BaseVisualizer`, see [Extending Parsers, Visualizers, and Pipelines](#9.1).

Sources: [docs/recipe/developer_guides/extending_guide.md:16-36](), [docs/recipe/developer_guides/baseclusterparser_interface.md:1-67]()

---

### 3. Extending Pipelines

Pipelines define high-level execution flows and manage parser-visualizer bindings [docs/recipe/developer_guides/extending_guide.md:38-40](). Developers create custom pipelines when introducing alternative execution paradigms, such as custom preprocessing stages or streaming multi-process steps [docs/recipe/developer_guides/extending_guide.md:38-40]().

Custom pipelines must implement `__init__(self, config)` and `run(self)` and register themselves within `SUPPORTED_PIPELINE_TYPES` [docs/recipe/developer_guides/extending_guide.md:42-43]().

For implementation details and configuration bindings, see [Extending Parsers, Visualizers, and Pipelines](#9.1).

Sources: [docs/recipe/developer_guides/extending_guide.md:38-44]()

---

### 4. Applied Tuning Case Studies

RL-Insight includes detailed applied tuning tutorials that demonstrate how timeline analysis and dashboard metrics are leveraged in real-world reinforcement learning deployments:
- **Async Mode Tuning**: Diagnosing and tuning asynchronous rollout/training overlap using timeline visualizations [docs/tuning_case/async_mode_tuning_tutorial.md]() (see [Async Mode Tuning Case Study](#9.3)).
- **Multimodal Model Tuning**: Analyzing throughput, memory bottlenecks, KV-cache utilization, and FSDP OOM errors for multimodal workloads like Qwen3-Omni on NPU hardware [docs/tuning_case/multimodal_model_tuning_using_rl_insight.md]() (see [Multimodal Model Tuning Case Study](#9.4)).

Sources: [docs/recipe/developer_guides/extending_guide.md:1-44]()

---

### Child Pages
- [Extending Parsers, Visualizers, and Pipelines](#9.1) — Documents the four-step process for extending `DataRule` (add `DataEnum` value, mount `ValidationRule` in `DataChecker.rules`, set `input_type`, update `data_specification.md`), and the registration patterns for new `Parser`, `Visualizer`, and `Pipeline` implementations using `GmmParser` and `MemoryClusterParser` as examples.
- [BaseClusterParser Interface Reference and DataRule Extension](#9.2) — Provides the full contract for `BaseClusterParser` (lifecycle, `allocate_prof_data` and `parse_analysis_data` inputs/outputs, `EventRow` requirements) and detailed instructions for implementing and chaining `ValidationRule` objects within `DataChecker`.
- [Async Mode Tuning Case Study](#9.3) — Walks through how RL-Insight timelines and dashboards are used to diagnose and tune asynchronous rollout/training overlap.
- [Multimodal Model Tuning Case Study](#9.4) — Walks through Qwen3-Omni on NPU deployment comparisons, throughput/memory/KV-cache diagnostics, FSDP OOM and bookkeeping errors.

Sources: [docs/recipe/developer_guides/extending_guide.md:1-44](), [docs/recipe/developer_guides/baseclusterparser_interface.md:1-67]()

---

