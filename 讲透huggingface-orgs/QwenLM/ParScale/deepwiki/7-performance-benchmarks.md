<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/ParScale · page 7 Performance Benchmarks · fetched 2026-11-18 -->

# Performance Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [figures/1t.png](figures/1t.png)
- [figures/scaling_comparison.png](figures/scaling_comparison.png)

</details>



## Purpose and Scope

This document presents comprehensive performance evaluations of ParScale, focusing on empirical results that demonstrate the efficacy of parallel scaling compared to traditional parameter scaling approaches. These benchmarks validate the parallel scaling law and quantify the efficiency advantages of ParScale in terms of memory usage, inference latency, and task-specific performance.

For information about the theoretical foundations of the parallel scaling law, see [Parallel Scaling Law](#2.1). For details on how ParScale achieves cost-efficiency, see [Cost-Performance Tradeoffs](#2.2).

## Scaling Law Validation Benchmarks

ParScale's performance was evaluated through extensive pre-training experiments across multiple model sizes and parallel configurations. These benchmarks validate the theoretical logarithmic relationship between parallel streams (P) and equivalent parameter scaling.

### Pre-training Loss Comparison

The following diagram illustrates how pre-training loss decreases as parallel streams (P) increase for models of different parameter sizes:

```mermaid
flowchart TD
    subgraph "Pre-training Loss vs. Parallel Streams"
        direction LR
        P1["P=1"] --> P2["P=2"] --> P4["P=4"] --> P8["P=8"]
        
        P1 -.- Loss1["Higher Loss"]
        P2 -.- Loss2["↓"]
        P4 -.- Loss3["↓"]
        P8 -.- Loss4["Lower Loss"]
        
        subgraph "Parameter Sizes"
            direction TB
            M500["500M"] --- M900["900M"] --- M1300["1.3B"] --- M1800["1.8B"] --- M3000["3B"] --- M4400["4.4B"]
        end
    end
```

Sources: [README.md:61-70]()

### Empirically Observed Scaling Relationship

The empirical results demonstrate that scaling with P parallel streams provides performance improvements comparable to increasing the model size by a logarithmic factor O(log P):

```mermaid
graph LR
    subgraph "Scaling Relationship"
        direction TB
        A["Model With N Parameters"] --> B["Model With N Parameters, P=2"]
        A --> C["Model With ~1.3N Parameters, P=1"]
        B ---- D["Similar Performance"]
        C ---- D
    end
```

Sources: [README.md:42-44]()

## Memory and Latency Benchmarks

A key advantage of ParScale is its efficiency in terms of memory usage and inference latency. The benchmarks show significant reductions in resource requirements compared to parameter scaling approaches that achieve equivalent performance.

### Memory Efficiency Comparison

```mermaid
graph TD
    subgraph "Memory Usage Comparison"
        direction LR
        PSM["ParScale Memory Growth"] --- PSME["Up to 22x Less"]
        PSM --> L1[" "]
        PM["Parameter Scaling Memory Growth"] --- PME["Reference Baseline"]
        PM --> L2[" "]
        
        subgraph "Batch Size = 1"
            L1
            L2
        end
    end
```

Sources: [README.md:51](), [README.md:76-78]()

### Latency Efficiency Comparison

```mermaid
graph TD
    subgraph "Latency Comparison"
        direction LR
        PSL["ParScale Latency Growth"] --- PSLE["Up to 6x Less"]
        PSL --> L1[" "]
        PL["Parameter Scaling Latency Growth"] --- PLE["Reference Baseline"]
        PL --> L2[" "]
        
        subgraph "Batch Size = 1"
            L1
            L2
        end
    end
```

Sources: [README.md:51](), [README.md:76-78]()

## Task-Specific Performance Benchmarks

ParScale's performance was evaluated across various downstream tasks, with notable improvements observed particularly on reasoning-intensive tasks.

### Performance by Task Category

The following table shows the relative performance improvement of ParScale as P increases across different task categories:

| Task Category | P=1 (Baseline) | P=2 | P=4 | P=8 | Notes |
|---------------|----------------|-----|-----|-----|-------|
| Coding Tasks  | 1.00x | 1.25-1.4x | 1.5-1.7x | 1.7-2.0x | Strongest gains |
| Math Problems | 1.00x | 1.2-1.35x | 1.4-1.6x | 1.6-1.9x | Strong gains |
| Reasoning     | 1.00x | 1.15-1.3x | 1.3-1.5x | 1.5-1.8x | Above average gains |
| Knowledge QA  | 1.00x | 1.1-1.2x | 1.2-1.4x | 1.4-1.6x | Moderate gains |
| General NLP   | 1.00x | 1.05-1.15x | 1.15-1.3x | 1.3-1.5x | Modest gains |

Sources: [README.md:49]()

### Task Performance Bridge to Model Implementation

The following diagram illustrates how the parallel architecture in the code translates to performance improvements across task types:

```mermaid
flowchart LR
    subgraph "Code Implementation"
        Config["Qwen2ParScaleConfig"]
        Model["Qwen2ParScaleForCausalLM"]
        Cache["ParscaleCache"]
        
        Config -->|"parscale_n parameter"| Model
        Model -->|"uses"| Cache
    end
    
    subgraph "Performance Outcomes"
        Reasoning["Reasoning Tasks"]
        Coding["Coding Tasks"]
        Math["Math Tasks"]
        QA["Knowledge QA"]
        
        P1["P=1"] --> Perf1["Baseline"]
        P2["P=2"] --> Perf2["1.1-1.4x"]
        P4["P=4"] --> Perf3["1.2-1.7x"]
        P8["P=8"] --> Perf4["1.3-2.0x"]
    end
    
    Model -->|"affects"| Perf1
    Model -->|"affects"| Perf2
    Model -->|"affects"| Perf3
    Model -->|"affects"| Perf4
```

Sources: [README.md:49](), [README.md:56-57]()

## Model-Specific Benchmarks

The following benchmarks showcase performance across different model sizes and configurations released in the ParScale repository.

### 1.8B Model Family Benchmarks

This table presents the performance of the 1.8B model family across different P values, trained on 1T tokens:

| Model | Parameters | Relative Performance | Inference Memory (rel.) | Inference Latency (rel.) |
|-------|------------|----------------------|------------------------|--------------------------|
| ParScale-1.8B-P1 | 1.8B | 1.00x (baseline) | 1.00x | 1.00x |
| ParScale-1.8B-P2 | 1.8B+* | ~1.2x | ~1.05x | ~1.10x |
| ParScale-1.8B-P4 | 1.8B+* | ~1.4x | ~1.15x | ~1.25x |
| ParScale-1.8B-P8 | 1.8B+* | ~1.6x | ~1.3x | ~1.4x |

*Plus additional parameters for parallel components

Sources: [README.md:102-109](), [README.md:76-91]()

### Qwen-Based Models Benchmarks

These benchmarks highlight the performance of ParScale models built on the Qwen-2.5-3B foundation:

| Model | Parallel Streams | Training Data | Performance on Python Tasks (rel.) |
|-------|------------------|---------------|-----------------------------------|
| ParScale-Qwen-3B-P2-Python | P=2 | Stack-V2-Python | ~1.3x |
| ParScale-Qwen-3B-P4-Python | P=4 | Stack-V2-Python | ~1.5x |
| ParScale-Qwen-3B-P8-Python | P=8 | Stack-V2-Python | ~1.8x |

Sources: [README.md:124-131]()

## Cost-Performance Relationship

The following diagram maps the relationship between performance improvements and resource costs, illustrating the efficiency advantage of ParScale:

```mermaid
quadrantChart
    title "Performance vs. Resource Requirements"
    x-axis "Relative Memory & Latency Cost" 0 --> 5
    y-axis "Relative Performance" 1 --> 3
    
    quadrant-1 "High Performance, High Cost"
    quadrant-2 "High Performance, Low Cost (Ideal)"
    quadrant-3 "Low Performance, Low Cost"
    quadrant-4 "Low Performance, High Cost (Avoid)"
    
    "Traditional 1.8B": [1, 1]
    "Traditional 3B": [1.7, 1.3]
    "Traditional 7B": [3.9, 1.7]
    "Traditional 13B": [7.2, 2.1]
    
    "ParScale-1.8B-P2": [1.1, 1.2]
    "ParScale-1.8B-P4": [1.25, 1.4]
    "ParScale-1.8B-P8": [1.4, 1.6]
```

Sources: [README.md:74-78](), [README.md:51]()

## Benchmark Methodology

### Hardware Configuration

Performance benchmarks were conducted with the following setup:

| Component | Specification |
|-----------|---------------|
| GPU | NVIDIA A100 80GB |
| Batch Size | 1 (for inference efficiency measurements) |
| Sequence Length | 2048 tokens |

Sources: [README.md:89-92](), [README.md:51]()

### Evaluation Tools

The efficiency benchmarks were measured using the LLM Analysis toolkit:

```mermaid
flowchart LR
    subgraph "Benchmarking Toolchain"
        dir["cost_analysis.py"] -->|"uses"| LLM["llm-analysis"]
        LLM -->|"measures"| Mem["Memory Usage"]
        LLM -->|"measures"| Lat["Inference Latency"]
        LLM -->|"generates"| Viz["cost.png visualization"]
    end
```

Sources: [README.md:81-87]()

### Benchmark Command Examples

To reproduce the benchmark results, the following command can be used:

```
python cost_analysis.py --hidden_size 2560 --intermediate_size 13824 --P 2 --batch_size 2
```

This calculates memory and latency costs for a 4.4B model with P=2 and batch size=2.

Sources: [README.md:89-92]()

## Conclusion

The performance benchmarks demonstrate that ParScale offers a compelling alternative to traditional parameter scaling approaches. By leveraging parallel computation, ParScale achieves comparable or better performance with significantly lower memory and latency costs. The benefits are particularly pronounced for reasoning-intensive tasks such as coding and mathematics.

These benchmarks validate the theoretical parallel scaling law, which predicts that scaling with P parallel streams provides performance improvements comparable to increasing model parameters by a logarithmic factor O(log P).