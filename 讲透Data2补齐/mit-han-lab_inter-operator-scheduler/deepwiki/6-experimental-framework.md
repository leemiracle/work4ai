<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/inter-operator-scheduler · page 6 Experimental Framework · fetched 2026-11-22 -->

# Experimental Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experiments/latency/main.py](experiments/latency/main.py)
- [experiments/utilization/main.py](experiments/utilization/main.py)

</details>



## Purpose and Scope

The Experimental Framework provides a comprehensive benchmarking and evaluation system for measuring the performance of the IOS (Inter-Operator Scheduler) system. This framework enables systematic comparison of IOS optimization strategies against other deep learning frameworks and execution methods, including TensorRT, TVM, TASO, and TensorFlow.

The framework encompasses latency benchmarking across multiple neural network models, GPU utilization analysis, and automated result collection. For specific details about running latency experiments, see [Latency Benchmarking](#6.1). For GPU utilization profiling, see [Utilization Analysis](#6.2). For comparing IOS against external frameworks, see [Framework Comparisons](#6.3).

## Framework Architecture

The experimental framework is organized around two main experiment categories: latency measurement and utilization analysis. The system provides automated orchestration of experiments across different models, batch sizes, and optimization strategies.

### Experiment Execution Flow

```mermaid
graph TD
    A["main()"] --> B["Parse Arguments"]
    B --> C{"Optimization Type"}
    
    C -->|"trt"| D["trt_runtime.graph_latency()"]
    C -->|"tf/tf_xla"| E["ios.tf_utils.graph_latency()"]
    C -->|"taso/taso_seq"| F["ios.taso_utils.graph_latency()"]
    C -->|"tvm_cudnn/tvm_tune"| G["ios.tvm_utils.graph_latency_local()"]
    C -->|"sequential/greedy"| H["graph.sequential_schedule()"]
    C -->|"dp_*"| I["optimize()"]
    
    H --> J["IOSCostModel"]
    I --> J
    J --> K["cost_model.get_graph_latency()"]
    
    D --> L["Results Collection"]
    E --> L
    F --> L
    G --> L
    K --> L
    
    L --> M["Output Generation"]
    M --> N["summary.txt"]
    M --> O["latency.json"]
    M --> P["Graph Visualization"]
```

Sources: [experiments/latency/main.py:77-175]()

### Model and Optimization Support Matrix

The framework supports multiple neural network models and optimization strategies through a unified interface:

| Component | Supported Options | Code Reference |
|-----------|-------------------|----------------|
| **Models** | `inception_v3`, `randwire`, `nasnet`, `squeezenet` | [experiments/latency/main.py:34-39]() |
| **IOS Optimizations** | `sequential`, `greedy`, `dp_parallel_merge`, `dp_parallel`, `dp_merge` | [experiments/latency/main.py:20-21]() |
| **External Frameworks** | `trt`, `tf`, `tf_xla`, `tvm_cudnn`, `tvm_tune`, `taso`, `taso_seq` | [experiments/latency/main.py:20-21]() |
| **Hardware Targets** | `1080ti`, `1080`, `v100`, `titanxp`, `2080ti`, `cpu`, `k80` | [experiments/latency/main.py:15-16]() |

Sources: [experiments/latency/main.py:15-21](), [experiments/latency/main.py:34-39]()

## Experiment Types and Configuration

### Latency Experiment Configuration

The latency experiments are configured through command-line arguments that specify the experimental parameters:

```mermaid
graph LR
    A["Experiment Configuration"] --> B["--model"]
    A --> C["--opt_type"]
    A --> D["--device"]
    A --> E["--bs (batch_size)"]
    A --> F["--warmup"]
    A --> G["--number"]
    A --> H["--repeat"]
    
    B --> I["name2model mapping"]
    C --> J["Framework Selection"]
    D --> K["Hardware Target"]
    E --> L["Batch Size"]
    F --> M["Warmup Iterations"]
    G --> N["Measurement Iterations"]
    H --> O["Repeat Count"]
```

Sources: [experiments/latency/main.py:12-27]()

### Utilization Experiment Design

The utilization experiments focus on GPU profiling metrics using CUPTI events:

```mermaid
graph TD
    A["Utilization Experiments"] --> B["event2index mapping"]
    B --> C["active_warps_pm"]
    B --> D["l2_subp0_read_sector_misses"]
    B --> E["l2_subp0_total_read_sector_queries"]
    B --> F["l2_subp1_read_sector_misses"]
    B --> G["l2_subp1_total_read_sector_queries"]
    
    H["model_a()"] --> I["Custom Graph Generation"]
    I --> J["Sequential Schedule"]
    I --> K["IOS Schedule"]
    
    J --> L["IOSCostModel.get_graph_latency()"]
    K --> L
    L --> M["Profile Data Collection"]
```

Sources: [experiments/utilization/main.py:24-30](), [experiments/utilization/main.py:7-18]()

## Data Collection and Output Management

### Output Directory Structure

The framework creates organized output directories for experiment results:

```
./outputs/{ename}/{device}-{model}-bs{bs}-{opt_type}-idx{index}-r{r}-s{s}-{warmup}-{number}-{repeat}/
├── summary.txt          # Human-readable summary
├── latency.json         # Raw latency measurements
├── arguments.txt        # Experiment configuration
├── {model_name}.png     # Graph visualization
├── {model_name}.json    # Graph configuration export
└── {model_name}_blocks/ # Per-block visualizations
    ├── 0.png
    ├── 1.png
    └── ...
```

Sources: [experiments/latency/main.py:29-32](), [experiments/latency/main.py:159-164]()

### Performance Metrics Collection

The framework collects comprehensive performance metrics for each optimization strategy:

```mermaid
graph TD
    A["Performance Metrics"] --> B["Optimization Time"]
    A --> C["Graph Latency"]
    A --> D["Block-level Latency"]
    A --> E["Statistical Analysis"]
    
    B --> F["t2 - t1 measurement"]
    C --> G["graph_latency array"]
    D --> H["block_latency per block"]
    E --> I["np.mean()"]
    E --> J["np.std()"]
    
    K["logs dictionary"] --> L["latency"]
    K --> M["opt_time"]
    K --> N["mean"]
    K --> O["std"]
    K --> P["block_latency"]
```

Sources: [experiments/latency/main.py:147-157]()

## Integration with IOS Core Components

### Cost Model Integration

The experimental framework integrates closely with the IOS optimization engine through the `IOSCostModel` class:

```mermaid
graph LR
    A["Experiment Framework"] --> B["IOSCostModel()"]
    B --> C["get_graph_latency()"]
    B --> D["get_block_latency()"]
    
    E["optimize()"] --> F["Graph Optimization"]
    F --> G["Optimized Schedule"]
    G --> C
    
    H["External Frameworks"] --> I["trt_runtime"]
    H --> J["ios.tf_utils"]
    H --> K["ios.taso_utils"]
    H --> L["ios.tvm_utils"]
    
    I --> M["Comparative Measurements"]
    J --> M
    K --> M
    L --> M
```

Sources: [experiments/latency/main.py:132-149](), [experiments/latency/main.py:81-130]()

### Graph Visualization and Export

The framework provides comprehensive visualization and configuration export capabilities:

- **Graph Visualization**: Uses `draw()` function to generate PNG visualizations of optimized graphs
- **Block Visualization**: Generates per-block visualizations using `draw_block()` for detailed analysis
- **Configuration Export**: Exports graph configurations to JSON format using `graph.export_config()`

Sources: [experiments/latency/main.py:158-164]()

The experimental framework serves as the primary validation system for IOS performance claims, enabling reproducible benchmarking across different hardware configurations, neural network models, and optimization strategies.

---

