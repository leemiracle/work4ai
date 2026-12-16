<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/duo-attention · page 4 Evaluation Framework · fetched 2026-11-22 -->

# Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/run_efficiency.sh](scripts/run_efficiency.sh)
- [scripts/run_longbench.sh](scripts/run_longbench.sh)
- [scripts/run_niah.sh](scripts/run_niah.sh)

</details>



The Evaluation Framework in DuoAttention provides a comprehensive suite of tools and methodologies for assessing the performance, efficiency, and accuracy of DuoAttention compared to standard full attention mechanisms. This framework validates that DuoAttention maintains long-context capabilities while delivering significant efficiency improvements.

This page describes the evaluation components, metrics, and workflow. For information about the architecture of DuoAttention itself, see [Architecture](#2). For details on attention pattern training, see [Attention Pattern Training](#3).

## Framework Overview

The Evaluation Framework consists of three primary components, each designed to measure different aspects of DuoAttention's performance:

```mermaid
graph TD
    subgraph "Evaluation Framework"
        eval["Evaluation System"]
        eval --> efficiency["Efficiency Evaluation"]
        eval --> niah["Needle-in-a-Haystack (NIAH)"]
        eval --> longbench["LongBench Evaluation"]
    end
    
    subgraph "Performance Metrics"
        efficiency --> decMem["Decoding Memory Usage"]
        efficiency --> decLat["Decoding Latency"]
        efficiency --> prefillMem["Pre-filling Memory"]
        efficiency --> prefillLat["Pre-filling Latency"]
        
        niah --> niahAcc["Information Retrieval Accuracy"]
        
        longbench --> tasks["Multiple NLP Tasks"]
        tasks --> sum["Summarization"]
        tasks --> qa["Question Answering"]
        tasks --> multi["Multi-document Reasoning"]
        tasks --> other["Other Tasks"]
    end
    
    subgraph "Supported Models"
        models["Model Types"]
        models --> mha["MHA Models (Llama-2-7B-32K)"]
        models --> gqa["GQA Models (Llama-3-8B, Mistral-7B)"]
    end
    
    eval --- models
```

Sources: [README.md:186-209](). [scripts/run_efficiency.sh:1-21]().

## Evaluation Workflow

The typical workflow for evaluating DuoAttention follows these steps:

```mermaid
sequenceDiagram
    participant User
    participant Scripts as "Evaluation Scripts"
    participant Model as "LLM Model"
    participant DuoAttn as "DuoAttention Module"
    participant Metrics as "Performance Metrics"
    
    User->>Scripts: Select evaluation type
    User->>Scripts: Configure model & parameters
    Scripts->>Model: Load model
    Scripts->>DuoAttn: Load attention pattern
    Note over DuoAttn: From load_attn_pattern()
    Scripts->>DuoAttn: Set sparsity level
    Note over DuoAttn: Using sparsify_attention_heads()
    Scripts->>DuoAttn: Apply to model
    Note over DuoAttn: Via enable_duo_attention_eval()
    
    alt Efficiency Evaluation
        Scripts->>Model: Run with varying context lengths
        Model->>Metrics: Measure memory usage & latency
    else NIAH Evaluation
        Scripts->>Model: Run with needle in haystack tests
        Model->>Metrics: Measure retrieval accuracy
    else LongBench Evaluation
        Scripts->>Model: Run multiple NLP tasks
        Model->>Metrics: Calculate task-specific metrics
    end
    
    Metrics->>User: Return evaluation results
```

Sources: [README.md:118-136](). [README.md:162-184]().

## Efficiency Evaluation

The Efficiency Evaluation component measures memory usage and processing latency of DuoAttention compared to standard full attention across varying context lengths.

### Evaluation Configuration

```mermaid
flowchart TD
    input["Input Configuration"]
    input --> model["Model Selection"]
    input --> pattern["Attention Pattern"]
    input --> sparsity["Sparsity Level"]
    input --> context["Context Length Range"]
    
    model --> run["run_efficiency.sh"]
    pattern --> run
    sparsity --> run
    context --> run
    
    run --> metrics["Efficiency Metrics"]
    metrics --> decMem["Decoding Memory"]
    metrics --> decLat["Decoding Latency"]
    metrics --> prefillMem["Pre-filling Memory"]
    metrics --> prefillLat["Pre-filling Latency"]
```

The efficiency evaluation script tests both MHA models (e.g., Llama-2-7B-32K) and GQA models (e.g., Llama-3-8B) with different sparsity levels and across a range of context lengths. For example:

- Llama-3-8B (GQA): Context lengths from 100K to 1M tokens, sparsity of 0 and 0.5
- Llama-2-7B (MHA): Context lengths from 20K to 200K tokens, sparsity of 0 and 0.75

Sources: [scripts/run_efficiency.sh:1-21](). [README.md:190-209]().

### Metrics and Results

The efficiency evaluation produces four key metrics:

1. **Decoding Memory Usage**: Memory consumed during token generation
2. **Decoding Latency**: Time taken per token generation
3. **Pre-filling Memory Usage**: Memory consumed during initial context processing
4. **Pre-filling Latency**: Time taken to process the input context

As demonstrated in the README, DuoAttention achieves significant improvements across all metrics:

| Model Type | Memory Reduction | Latency Reduction |
|------------|------------------|-------------------|
| MHA (Llama-2-7B) | Up to 2.55x | Up to 2.18x |
| GQA (Llama-3-8B) | Up to 1.67x | Up to 1.50x |

Pre-filling optimizations are also substantial:

| Model Type | Pre-filling Memory Reduction | Pre-filling Latency Reduction |
|------------|------------------------------|-------------------------------|
| MHA (Llama-2-7B) | Up to 2.38x | Up to 1.73x |
| GQA (Llama-3-8B) | Up to 1.53x | Up to 1.63x |

Sources: [README.md:196-208]().

## Needle-in-a-Haystack Evaluation

The Needle-in-a-Haystack (NIAH) evaluation tests the model's ability to retrieve specific information embedded in a long context. This evaluation is crucial for ensuring that DuoAttention maintains the retrieval capabilities of the original model despite using a reduced KV cache.

### Evaluation Process

```mermaid
flowchart TD
    config["NIAH Configuration"] --> model["Model Selection"]
    config --> pattern["Attention Pattern"]
    config --> sparsity["Sparsity Level"]
    config --> minCtx["Minimum Context Length"]
    config --> maxCtx["Maximum Context Length"]
    
    model --> script["run_niah.sh"]
    pattern --> script
    sparsity --> script
    minCtx --> script
    maxCtx --> script
    
    script --> test["Needle-in-Haystack Test"]
    test --> embed["Embed Information in Context"]
    test --> query["Query for Embedded Information"]
    test --> measure["Measure Retrieval Accuracy"]
    
    measure --> results["NIAH Results"]
```

The NIAH evaluation is run with specific configurations for different model types:

- Llama-3-8B (GQA): Minimum context length of 80K, sparsity of 0.5
- Llama-2-7B (MHA): Minimum context length of 2K, sparsity of 0.75

Sources: [scripts/run_niah.sh:1-17](). [README.md:171-178]().

### Results Interpretation

The NIAH evaluation demonstrates that DuoAttention provides comparable accuracy to full attention on information retrieval tasks, even with significantly reduced KV cache usage. This confirms that:

1. For MHA models (e.g., Llama-2-7B), using just 25% of attention heads as retrieval heads maintains information retrieval capabilities
2. For GQA models (e.g., Llama-3-8B), using 50% of attention heads as retrieval heads preserves accuracy

This validates a key premise of DuoAttention: that only a subset of attention heads (retrieval heads) are critical for processing long contexts, while the rest (streaming heads) can use a lightweight KV cache.

Sources: [README.md:175-178]().

## LongBench Evaluation

LongBench is a comprehensive benchmark suite for evaluating long-context understanding in LLMs. It includes diverse tasks that require reasoning over extended contexts, summarization of long documents, and retrieval of information from lengthy texts.

### Tasks and Categories

The LongBench evaluation in DuoAttention covers 20 tasks across multiple categories:

```mermaid
flowchart LR
    lb["LongBench Tasks"]
    
    lb --> sum["Summarization"]
    sum --> samsum["samsum"]
    sum --> govreport["gov_report"]
    sum --> qmsum["qmsum"]
    sum --> multinews["multi_news"]
    sum --> vcsum["vcsum"]
    
    lb --> qa["Question Answering"]
    qa --> narrativeqa["narrativeqa"]
    qa --> qasper["qasper"]
    qa --> triviaqa["triviaqa"]
    qa --> hotpotqa["hotpotqa"]
    qa --> wikimqa["2wikimqa"]
    qa --> musique["musique"]
    
    lb --> multi["Multi-document Tasks"]
    multi --> multien["multifieldqa_en"]
    multi --> multizh["multifieldqa_zh"]
    multi --> dureader["dureader"]
    
    lb --> other["Other Tasks"]
    other --> classification["Classification (trec, lsht)"]
    other --> passage["Passage Tasks"]
    other --> code["Code Understanding"]
```

Sources: [scripts/run_longbench.sh:6-6](). [README.md:180-184]().

### Evaluation Configuration

The LongBench evaluation script runs the benchmark with:

1. Different models (Llama-2-7B-32K-Instruct, Llama-3-8B-Instruct-Gradient-1048k)
2. Multiple sparsity levels (0, 0.5, 0.75)
3. All supported LongBench tasks

The script first runs the tasks individually and then aggregates results using the LongBench evaluation system.

```mermaid
flowchart TD
    config["LongBench Configuration"]
    config --> model["Model Selection"]
    config --> pattern["Attention Pattern"]
    config --> sparsity["Sparsity Levels"]
    config --> tasks["Task Selection"]
    
    model --> script["run_longbench.sh"]
    pattern --> script
    sparsity --> script
    tasks --> script
    
    script --> run["Run Individual Tasks"]
    run --> agg["Aggregate Results"]
    agg --> eval["Calculate Metrics"]
    
    eval --> results["Task-specific Performance"]
    eval --> avg["Category Averages"]
    eval --> overall["Overall Performance"]
```

Sources: [scripts/run_longbench.sh:1-19](). [README.md:180-184]().

### Results Analysis

The LongBench evaluation demonstrates that DuoAttention provides a better KV cache budget and accuracy trade-off compared to other optimization approaches. Even with significantly reduced memory usage, DuoAttention maintains performance across diverse long-context tasks.

The results validate that by properly identifying and preserving retrieval heads while using lightweight streaming heads, DuoAttention achieves both efficiency and effectiveness in long-context scenarios.

Sources: [README.md:186-187]().

## Supported Models

The Evaluation Framework supports multiple long-context models:

| Model | Type | Context Length | DuoAttention Configuration |
|-------|------|---------------|----------------------------|
| Llama-2-7B-32K-Instruct | MHA | 32K | 25% retrieval heads |
| Llama-3-8B-Instruct-Gradient-1048k | GQA | 1048K | 50% retrieval heads |
| Llama-3-8B-Instruct-Gradient-4194k | GQA | 4194K | 50% retrieval heads |
| Mistral-7B-Instruct-v0.2 | GQA | Varies | 50% retrieval heads |
| Mistral-7B-Instruct-v0.3 | GQA | Varies | 50% retrieval heads |

The framework can also evaluate quantized models, with the README demonstrating that W8A8KV4 quantization combined with DuoAttention enables processing up to 3.3 million tokens on a single A100-80G GPU.

Sources: [README.md:97-113](). [README.md:210-214]().

## Running Evaluations

To run evaluations with the framework, use the provided scripts:

1. For efficiency evaluation:
   ```bash
   bash scripts/run_efficiency.sh
   ```

2. For Needle-in-a-Haystack evaluation:
   ```bash
   bash scripts/run_niah.sh
   ```

3. For LongBench evaluation:
   ```bash
   bash scripts/run_longbench.sh
   ```

Each script can be configured with different model paths, attention patterns, sparsity levels, and context lengths by modifying the script parameters.

Sources: [README.md:162-194]().

## Summary

The Evaluation Framework provides a robust system for assessing DuoAttention across three critical dimensions:

1. **Efficiency**: Measuring memory usage and latency improvements
2. **Information Retrieval**: Ensuring the model can still find specific information in long contexts
3. **Long-context Tasks**: Verifying comprehensive performance across diverse NLP tasks

The framework demonstrates that DuoAttention achieves substantial efficiency improvements without compromising model capabilities, validating the central premise that attention heads can be effectively bifurcated into retrieval and streaming categories.

For implementation details on applying DuoAttention to your own models, see [Quick Start Implementation](#5.2). For training your own attention patterns, see [Training Configuration](#3.1).

---

