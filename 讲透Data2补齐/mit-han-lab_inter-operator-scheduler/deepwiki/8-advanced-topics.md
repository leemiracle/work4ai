<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/inter-operator-scheduler · page 8 Advanced Topics · fetched 2026-11-22 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/ios/models/common.py](python/ios/models/common.py)
- [python/ios/optimizer.py](python/ios/optimizer.py)

</details>



This document covers advanced usage patterns, internal system mechanisms, and extension points for power users and developers working with the IOS (Inter-Operator Scheduler) system. Topics include understanding the dynamic programming optimization algorithm, developing custom cost models, advanced graph construction patterns, and performance debugging techniques.

For basic usage and getting started with IOS, see [Getting Started](#2). For information about the core runtime system implementation, see [Core Architecture](#3).

## Understanding the Optimization Algorithm

The IOS optimization engine uses dynamic programming to find optimal execution schedules by exploring the space of valid operator groupings and execution strategies. The core algorithm is implemented in the `optimize()` function and supporting dynamic programming routines.

### Dynamic Programming State Representation

The optimizer represents computation states using bitsets where each bit corresponds to an operator in the current block. The state space is explored systematically using memoized dynamic programming.

```mermaid
graph TD
    subgraph "State Representation"
        A[s_binary_state] --> B["state2iset()"]
        B --> C["Set of Operator Indices"]
        C --> D["state2nset()"]
        D --> E["Set of Node Objects"]
    end
    
    subgraph "Dynamic Programming Core"
        F["dop(s, ...)"] --> G{"s == 0?"}
        G -->|Yes| H["Return 0.0"]
        G -->|No| I{"s in dp?"}
        I -->|Yes| J["Return dp[s]"]
        I -->|No| K["Explore Transitions"]
        K --> L["ending_iterator()"]
        K --> M["check_merge()"] 
        L --> N["Parallel Execution"]
        M --> O["Operator Merge"]
        N --> P["latency()"]
        O --> P
        P --> Q["Update dp[s], ep[s]"]
    end
    
    subgraph "Schedule Construction"
        R["get_stage_list()"] --> S["Extract Optimal Path"]
        S --> T["construct()"]
        T --> U["Build Optimized Graph"]
    end
    
    Q --> R
```

**Dynamic Programming State Management**

Sources: [python/ios/optimizer.py:513-594]()

The `dop()` function implements the core dynamic programming recursion. Each state `s` represents a subset of operators that need to be scheduled, encoded as a bitset. The function explores two types of transitions:

1. **Merge transitions** - combining compatible operators into fused kernels
2. **Parallel transitions** - executing independent operator groups concurrently

### Optimization Strategies and Parameters

The optimizer supports multiple scheduling strategies controlled by the `opt_type` parameter:

| Strategy | Description | Use Case |
|----------|-------------|----------|
| `dp_parallel_merge` | Both parallel execution and operator merging | General optimization (default) |
| `dp_parallel` | Only parallel execution | Memory-constrained scenarios |
| `dp_merge` | Only operator merging | Single-stream execution |
| `sequential` | No optimization | Baseline comparison |

**Key Optimization Parameters:**

```mermaid
graph LR
    subgraph "Search Space Control"
        A["max_num_groups"] --> B["Parallel Group Limit"]
        C["max_group_size"] --> D["Operators per Group"]
        E["max_part_size"] --> F["Block Partitioning"]
    end
    
    subgraph "Cost Model Integration"
        G["cost_model"] --> H["IOSCostModel"]
        G --> I["RandomCostModel"]
        G --> J["Custom CostModel"]
    end
    
    subgraph "Measurement Parameters"
        K["warmup"] --> L["Profiling Setup"]
        M["number"] --> L
        N["repeat"] --> L
        L --> O["Stage Latency"]
    end
```

Sources: [python/ios/optimizer.py:37-98](), [python/ios/optimizer.py:456-511]()

## Advanced Graph Construction Patterns

The IOS IR system provides flexible primitives for constructing complex computation graphs through the utilities in `common.py`.

### Compound Operator Construction

Advanced models often require compound operators that combine multiple primitive operations. The system provides several pre-built compound operators and utilities for creating custom ones.

```mermaid
graph TB
    subgraph "Primitive Operators"
        A["conv2d()"] --> B["Conv Node"]
        C["pool2d()"] --> D["Pool Node"] 
        E["relu()"] --> F["Relu Node"]
        G["identity()"] --> H["Identity Node"]
    end
    
    subgraph "Compound Operators"
        I["sep_conv()"] --> J["DepthwiseConv + PointwiseConv"]
        K["relu_conv()"] --> L["Relu + Conv"]
        M["relu_sep_conv()"] --> N["Relu + SeparableConv"]
        O["sequential()"] --> P["Custom Node Sequence"]
    end
    
    subgraph "Advanced Patterns"
        Q["get_parts()"] --> R["Block Partitioning"]
        S["Value Concatenation"] --> T["Multi-input Operators"]
        U["Residual Connections"] --> V["Skip Connection Patterns"]
    end
    
    J --> P
    L --> P
    N --> P
    P --> W["Block Construction"]
    R --> W
    T --> W
    V --> W
```

**Sequential Operator Construction Pattern:**

Sources: [python/ios/models/common.py:327-363](), [python/ios/models/common.py:365-403]()

The `sequential()` function creates compound operators by chaining multiple primitive operators together. This pattern is used extensively in separable convolutions and other compound operations:

- `sep_conv()` - Creates depthwise + pointwise convolution pairs
- `relu_sep_conv()` - Adds activation before separable convolution  
- `relu_conv()` - Combines activation with standard convolution

### Block Partitioning for Large Graphs

For computation graphs with many operators, the `get_parts()` utility enables controlled partitioning of blocks to manage optimization complexity.

```mermaid
graph LR
    subgraph "Large Block Problem"
        A["Block with N Operators"] --> B{"N > max_part_size?"}
        B -->|Yes| C["Automatic Partitioning"]
        B -->|No| D["Single Part"]
    end
    
    subgraph "Manual Partitioning"
        E["split_vars"] --> F["get_parts()"]
        F --> G["Custom Part Boundaries"]
        G --> H["Guided Optimization"]
    end
    
    subgraph "Optimization Impact"
        I["State Space Size"] --> J["2^N complexity"]
        K["Partitioned Blocks"] --> L["2^(N/k) per part"]
        L --> M["Manageable Complexity"]
    end
    
    C --> K
    G --> K
    J --> N["Exponential Blowup"]
    M --> O["Tractable Optimization"]
```

Sources: [python/ios/models/common.py:486-517](), [python/ios/optimizer.py:132-138]()

## Custom Cost Model Development

The optimization quality depends heavily on accurate cost models that predict the execution time of operator groups. The system provides extensible cost model interfaces for custom hardware or execution strategies.

### Cost Model Architecture

```mermaid
graph TB
    subgraph "CostModel Interface"
        A["CostModel"] --> B["get_stage_latency()"]
        B --> C["stage_seqs: List[List[Node]]"]
        B --> D["batch_size: int"]
        B --> E["measurement_params"]
    end
    
    subgraph "Built-in Models"
        F["IOSCostModel"] --> G["Hardware Execution"]
        G --> H["CUDA Runtime"]
        H --> I["Actual Measurements"]
        
        J["RandomCostModel"] --> K["Synthetic Costs"]
        K --> L["Testing/Debugging"]
    end
    
    subgraph "Custom Model Development"
        M["Custom CostModel"] --> N["Implement get_stage_latency()"]
        N --> O["Hardware-specific Logic"]
        N --> P["Analytical Models"]
        N --> Q["Learned Models"]
    end
    
    A --> F
    A --> J
    A --> M
```

**Cost Model Integration Points:**

Sources: [python/ios/optimizer.py:297-341]()

The `latency()` function shows how cost models are integrated into the optimization process:

1. **Merge Cost Evaluation** - For operator fusion candidates
2. **Parallel Cost Evaluation** - For concurrent execution groups  
3. **Stage Latency Caching** - Results cached in `merge_latency` and `parallel_latency` dictionaries

### Implementing Custom Cost Models

Custom cost models should inherit from the base `CostModel` class and implement the `get_stage_latency()` method. The method receives:

- `stage_seqs` - List of operator sequences to execute
- `batch_size` - Input batch size for measurements
- `warmup`, `number`, `repeat` - Measurement parameters

## Optimization State Space Analysis

Understanding the optimization state space is crucial for debugging performance issues and tuning optimization parameters.

### Chain Decomposition and Endings

The optimizer uses graph chain decomposition to structure the search space efficiently. This technique identifies independent execution paths that can be optimized separately.

```mermaid
graph TB
    subgraph "Graph Analysis"
        A["build_graph()"] --> B["Operator Dependency Graph"]
        B --> C["topological_order()"]
        B --> D["graph_transitive_closure()"]
        C --> E["Valid Execution Orders"]
        D --> F["Dependency Relationships"]
    end
    
    subgraph "Chain Decomposition" 
        G["graph_chain_decomposition()"] --> H["longest_chain()"]
        H --> I["Extract Critical Path"]
        I --> J["Remove Chain Operators"]
        J --> K["Repeat Until Empty"]
        K --> L["List of Chains"]
    end
    
    subgraph "Ending Generation"
        M["ending_iterator()"] --> N["Valid Operator Groups"]
        N --> O["Parallel Execution Candidates"]
        L --> M
        F --> M
    end
    
    B --> G
    E --> O
```

**Chain Decomposition Algorithm:**

Sources: [python/ios/optimizer.py:435-447](), [python/ios/optimizer.py:405-422]()

The chain decomposition process:
1. `longest_chain()` finds the critical path through the dependency graph
2. Operators in the longest chain are removed from consideration
3. Process repeats until all operators are assigned to chains
4. `ending_iterator()` uses chain structure to generate valid parallel execution groups

### State Space Debugging

The optimization process can be instrumented with debugging information to understand the search space exploration:

```mermaid
graph LR
    subgraph "Debug Information Collection"
        A["debug_dp_info"] --> B["#states"]
        A --> C["#transitions"] 
        A --> D["#schedules"]
        A --> E["width"]
        A --> F["stage_latency"]
        A --> G["dp"]
    end
    
    subgraph "State Space Metrics"
        H["Total States Explored"] --> I["Optimization Complexity"]
        J["Transition Count"] --> I
        K["Schedule Candidates"] --> L["Solution Quality"]
        M["Maximum Width"] --> N["Parallelism Level"]
    end
    
    B --> H
    C --> J
    D --> K  
    E --> M
    F --> O["Performance Predictions"]
    G --> P["Optimal Subproblems"]
```

Sources: [python/ios/optimizer.py:104-115](), [python/ios/optimizer.py:159-185]()

## Performance Debugging and Profiling

Advanced users often need to diagnose optimization performance issues or understand why certain scheduling decisions were made.

### Optimization Parameter Tuning

The optimization behavior can be significantly affected by parameter choices:

```mermaid
graph TD
    subgraph "Search Space Parameters"
        A["max_num_groups"] --> B["Parallel Overhead vs Opportunity"]
        C["max_group_size"] --> D["Memory vs Parallelism Tradeoff"]  
        E["max_part_size"] --> F["Optimization Time vs Quality"]
    end
    
    subgraph "Measurement Parameters"
        G["warmup"] --> H["Stable Measurements"]
        I["number"] --> J["Statistical Accuracy"]
        K["repeat"] --> J
    end
    
    subgraph "Strategy Selection"
        L["opt_type"] --> M["Optimization Focus"]
        M --> N["dp_parallel_merge: General"]
        M --> O["dp_parallel: Memory Constrained"]  
        M --> P["dp_merge: Single Stream"]
    end
```

**Parameter Impact Analysis:**

| Parameter | Impact on Optimization | Recommended Range |
|-----------|----------------------|-------------------|
| `max_num_groups` | Controls maximum parallel streams | 4-16 for modern GPUs |
| `max_group_size` | Limits operators per parallel group | 1-5 for most workloads |
| `max_part_size` | Block subdivision for large graphs | 50-200 operators |
| `warmup` | Measurement stability | 2-5 iterations |
| `number` × `repeat` | Measurement accuracy | 36-100 total measurements |

Sources: [python/ios/optimizer.py:75-89]()

### Optimization Progress Monitoring

For large optimization problems, progress monitoring helps understand the optimization timeline:

Sources: [python/ios/optimizer.py:118-123](), [python/ios/optimizer.py:591-593]()

The optimizer provides progress tracking through:
- State exploration progress bars using `tqdm`
- State count estimation via `graph_dp_summary()`
- Real-time updates during `dop()` execution

This advanced usage information enables power users to effectively tune the IOS system for specific workloads and hardware configurations, develop custom cost models for specialized scenarios, and debug optimization performance issues.

---

