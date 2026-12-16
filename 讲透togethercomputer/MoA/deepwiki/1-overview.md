<!-- source: DeepWiki mcp.deepwiki.com · repo togethercomputer/MoA · page 1 Overview · fetched 2026-12-02 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/moa.jpg](assets/moa.jpg)
- [moa.py](moa.py)

</details>



## Purpose and Scope

This document provides a comprehensive introduction to the Mixture-of-Agents (MoA) architecture, a novel approach that leverages the collective strengths of multiple Large Language Models (LLMs) to enhance performance beyond what individual models can achieve. This page explains the fundamental concepts, high-level architecture, key components, and workflow of the MoA system. For detailed implementation specifics, please refer to the dedicated pages for [Core Architecture](#2), [Basic Implementation](#2.1), and [Advanced Implementation](#2.2).

Sources: [README.md:23-25]()

## What is MoA?

Mixture-of-Agents is a layered architecture that orchestrates multiple LLMs to work together to produce high-quality responses. By combining the outputs from different models and using additional models to synthesize these outputs, MoA achieves state-of-the-art performance, significantly outperforming individual models including proprietary ones like GPT-4 Omni on benchmarks such as AlpacaEval 2.0.

The key innovation of MoA is its ability to leverage the diverse strengths of different models while mitigating their individual weaknesses through a structured aggregation process.

Sources: [README.md:23-25](), [README.md:128-130]()

## Architectural Overview

MoA employs a layered architecture where each layer serves a specific purpose in the overall workflow:

```mermaid
flowchart TD
    subgraph "MoA Architecture"
        UserInput["User Input"] --> ReferenceLayer["Layer 1: Reference Models"]
        
        subgraph "ReferenceLayer"
            Model1["Reference Model 1"]
            Model2["Reference Model 2"]
            Model3["Reference Model 3"]
            Model4["Reference Model 4"]
        end
        
        UserInput --> Model1
        UserInput --> Model2
        UserInput --> Model3
        UserInput --> Model4
        
        Model1 --> Responses["Model Responses"]
        Model2 --> Responses
        Model3 --> Responses
        Model4 --> Responses
        
        Responses --> AggregatorLayer["Layer 2: Aggregator Model"]
        UserInput --> AggregatorLayer
        
        AggregatorLayer --> FinalResponse["Final Response"]
        
        %% Optional additional layers
        FinalResponse -.-> RefinerLayer["Layer 3+: Additional Refinement (Advanced MoA)"]
        RefinerLayer -.-> EnhancedResponse["Enhanced Response"]
    end
```

The basic MoA implementation consists of:
1. **Layer 1 (Reference Models)**: Multiple LLMs process the user query independently
2. **Layer 2 (Aggregator Model)**: A model that synthesizes the outputs from reference models into a unified response

The advanced implementation extends this with:
3. **Layer 3+ (Refinement)**: Additional layers that further enhance the response through iterative refinement

Sources: [README.md:34-35](), [README.md:45](), [moa.py:10-16]()

## Code Structure and Components

The MoA repository contains several key components that implement the architecture:

```mermaid
graph TD
    subgraph "Core Components"
        moa["moa.py: Basic 2-layer MoA Implementation"]
        advanced["advanced-moa.py: Multi-layer MoA Implementation"]
        utils["utils.py: Utility Functions"]
    end
    
    subgraph "User Interface"
        bot["bot.py: Interactive CLI Demo"]
    end
    
    subgraph "Evaluation Framework"
        eval_alpaca["run_eval_alpaca_eval.sh: AlpacaEval Benchmark"]
        eval_mt["run_eval_mt_bench.sh: MT-Bench Benchmark"]
        eval_flask["run_eval_flask.sh: FLASK Benchmark"]
    end
    
    moa --> utils
    advanced --> utils
    bot --> moa
    bot --> advanced
    
    moa --> eval_alpaca
    moa --> eval_mt
    moa --> eval_flask
    
    advanced --> eval_alpaca
    advanced --> eval_mt
    advanced --> eval_flask
```

Key files and their roles:
- **moa.py**: Minimal implementation of the 2-layer MoA architecture (~50 lines of code)
- **advanced-moa.py**: Extended implementation with 3+ layers for enhanced refinement
- **bot.py**: Interactive CLI demo for testing MoA with multi-turn conversations
- **Evaluation scripts**: Tools for benchmarking MoA performance on standard datasets

Sources: [README.md:27-33](), [README.md:37-43](), [README.md:47-75]()

## Data Flow in MoA

The following sequence diagram illustrates how data flows through the MoA system:

```mermaid
sequenceDiagram
    participant User
    participant RefModels as "Reference Models"
    participant Aggregator as "Aggregator Model"
    
    User->>RefModels: Send prompt
    activate RefModels
    Note right of RefModels: Multiple models process<br>the same prompt in parallel
    
    par Process in parallel
        RefModels->>RefModels: Model 1 generates response
        RefModels->>RefModels: Model 2 generates response
        RefModels->>RefModels: Model 3 generates response
        RefModels->>RefModels: Model 4 generates response
    end
    
    RefModels->>Aggregator: Send all model responses
    deactivate RefModels
    
    User->>Aggregator: Send original prompt
    activate Aggregator
    Note right of Aggregator: Synthesize reference outputs<br>into a coherent response
    
    Aggregator->>User: Return final response
    deactivate Aggregator
```

This process occurs in the basic implementation, while the advanced implementation adds further iterations through additional aggregator/refiner layers.

Sources: [moa.py:21-49]()

## Code-to-Concept Mapping

The following diagram maps the conceptual components of MoA to the actual code implementation:

```mermaid
graph TD
    subgraph "Conceptual Architecture"
        L1["Layer 1: Reference Models"]
        L2["Layer 2: Aggregator"]
        L3["Layer 3+: Refiners (Advanced)"]
    end
    
    subgraph "Code Implementation"
        RM["reference_models List<br>in moa.py"]
        AM["aggregator_model Variable<br>in moa.py"]
        ASP["aggreagator_system_prompt<br>in moa.py"]
        run_llm["run_llm() Function<br>in moa.py"]
        main["main() Function<br>in moa.py"]
    end
    
    L1 --> RM
    L1 --> run_llm
    L2 --> AM
    L2 --> ASP
    L2 --> main
    
    RM -.-> run_llm
    run_llm -.-> main
    AM -.-> main
    ASP -.-> main
```

The reference models are defined in `reference_models` list [moa.py:10-15](), while the aggregator model is specified in `aggregator_model` [moa.py:16](). The system prompt for the aggregator (`aggreagator_system_prompt`) [moa.py:17-19]() provides instructions for synthesizing the reference outputs.

The actual execution flow is handled by the `run_llm()` function [moa.py:21-35]() for reference models and the `main()` function [moa.py:37-48]() for coordinating the entire process.

Sources: [moa.py:10-48]()

## Performance Highlights

MoA has demonstrated impressive results on multiple benchmarks:

| Benchmark | MoA Performance | Comparison |
|-----------|----------------|------------|
| AlpacaEval 2.0 | 65.1% | 7.6% better than GPT-4 Omni (57.5%) |
| MT-Bench | Top performance | Among the best performing systems |
| FLASK | Superior in multiple dimensions | Outperforms Qwen1.5-110B-Chat in 8 dimensions |

MoA achieves these results using only open-source models, making it a powerful and accessible alternative to proprietary systems.

Sources: [README.md:128-137]()

## Relation to Other Wiki Pages

This Overview provides the foundation for understanding the MoA system. For more detailed information about specific aspects, refer to:

- [Core Architecture](#2): Detailed explanation of the architectural design
- [Basic Implementation](#2.1): Deep dive into the 2-layer implementation in `moa.py`
- [Advanced Implementation](#2.2): Explanation of the multi-layer implementation in `advanced-moa.py`
- [Interactive Demo](#3): Documentation for the CLI demo in `bot.py`
- [Evaluation Framework](#4): Overview of benchmarking tools and results

Sources: [README.md:11-18]()

---

