<!-- source: DeepWiki mcp.deepwiki.com · repo jwkirchenbauer/lm-watermarking · page 6 Research & Experiments · fetched 2026-11-28 -->

# Research & Experiments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experiments/README.md](experiments/README.md)
- [watermark_reliability_release/README.md](watermark_reliability_release/README.md)

</details>



This page documents the research components and experimental infrastructure in the LM watermarking repository. It covers the experimental pipelines, reliability analysis, and evaluation methodologies used to assess watermark effectiveness under various conditions. For information about using the watermarking system with your own models, see [Usage and Demos](#4).

## Overview of Research Focus

The repository contains experimental code related to two primary research efforts:

1. The original watermarking work introducing the core technique
2. Follow-up research on watermark reliability analysis ("On the Reliability of Watermarks for Large Language Models")

The experimental infrastructure allows for systematic evaluation of watermark robustness against various transformations and adversarial attacks, as well as measurement of the quality impact of watermarking on generated text.

```mermaid
graph TD
    subgraph "Research Focus Areas"
        O["Original Watermarking Research"]
        R["Watermark Reliability"]
    end
    
    subgraph "Experimental Components"
        EP["Experimental Pipeline"]
        WA["Watermark Analysis"]
        WE["Watermark Evaluation"]
    end
    
    subgraph "Code Locations"
        EX["experiments/ directory"]
        WR["watermark_reliability_release/ directory"]
    end
    
    O --> EX
    R --> WR
    
    EX --> EP
    WR --> EP
    EP --> WA
    EP --> WE
```

Sources: [watermark_reliability_release/README.md:1-11](), [experiments/README.md:1-19]()

## Experimental Pipeline Architecture

The experimental infrastructure is built around a pipeline with distinct phases to facilitate systematic evaluation of watermarking effectiveness. The current implementation is in the `watermark_reliability_release` directory, which extends the core watermarking classes with additional seeding schemes and detection strategies.

### Pipeline Structure

The experimental pipeline consists of three main phases:

1. **Generation Phase**: Produces watermarked text samples with various parameter configurations
2. **Attack Phase**: Simulates paraphrasing and other modifications to the watermarked text
3. **Evaluation Phase**: Detects watermarks and computes metrics to assess reliability

Data flows between these phases as JSON Lines files (`.jsonl`) with associated metadata files (`.json`) that track parameter settings.

```mermaid
flowchart TB
    subgraph "Experimental Pipeline Workflow"
        direction TB
        G["Generation Phase"] --> |watermarked_samples.jsonl| A["Attack Phase"]
        A --> |attacked_samples.jsonl| E["Evaluation Phase"]
        E --> |metrics_and_results.jsonl| R["Results Analysis"]
    end

    subgraph "Components"
        direction TB
        EWP["ExtendedWatermarkProcessor"]
        EWD["ExtendedWatermarkDetector"]
        PP["Paraphrasing Pipeline"]
        MM["Metrics Measurement"]
    end

    G --> EWP
    A --> PP
    E --> EWD
    E --> MM
```

Sources: [watermark_reliability_release/README.md:7-20]()

### Code Structure Relationship

The experimental code extends the core watermarking components to enable more sophisticated experiments:

```mermaid
graph TD
    subgraph "Core Components"
        WB["WatermarkBase"]
        WLP["WatermarkLogitsProcessor"]
        WD["WatermarkDetector"]
    end
    
    subgraph "Extended Research Components"
        EWP["ExtendedWatermarkProcessor"] 
        EWD["ExtendedWatermarkDetector"]
        PPS["ParaphraseStrategies"]
        MMT["MetricsMeasurementTools"]
    end
    
    subgraph "Experimental Pipeline"
        GP["Generation Pipeline"]
        AP["Attack Pipeline"]
        EP["Evaluation Pipeline"]
    end
    
    WB --> EWP
    WB --> EWD
    WLP --> EWP
    WD --> EWD
    
    EWP --> GP
    PPS --> AP
    EWD --> EP
    MMT --> EP
```

Sources: [watermark_reliability_release/README.md:7-11](), [experiments/README.md:9-19]()

## Watermark Reliability Analysis

The watermark reliability research explores how robust the watermarking scheme is against various types of transformations and attacks. The experiments systematically evaluate:

1. **Resistance to paraphrasing**: How well the watermark survives when text is rewritten
2. **Threshold sensitivity**: How detection threshold settings affect false positive/negative rates
3. **Parameter impact**: How watermarking hyperparameters affect reliability and text quality

### Evaluation Metrics

The experimental pipeline computes several key metrics to evaluate watermark performance:

| Metric Category | Specific Metrics | Purpose |
|-----------------|------------------|---------|
| Detection Performance | Z-scores, ROC curves | Measure detectability of watermarks |
| Text Quality | Perplexity, BLEU | Measure impact on generation quality |
| Robustness | Detection rates after attacks | Measure resistance to modifications |

Sources: [experiments/README.md:67-82](), [watermark_reliability_release/README.md:14-20]()

## Legacy Experimental Pipeline

The `experiments` directory contains deprecated code used for the original watermarking research. While this code is no longer actively maintained, it documents the original experimental approach:

### Two-Stage Process

1. **Generate watermarked samples** (`run_watermarking.py`)
   - Loads a HuggingFace dataset for prompts
   - Applies watermarking during generation
   - Computes initial quality metrics

2. **Compute metrics** (`process_rows.py`)
   - Detects watermarks in generated samples
   - Computes additional performance metrics
   - Combines results from multiple hyperparameter settings

```mermaid
flowchart TB
    subgraph "Legacy Experimental Flow"
        direction TB
        DS["Dataset Loading"] --> TG["Text Generation"]
        TG --> WM["Watermark Application"]
        WM --> PP["Perplexity Calculation"]
        PP --> MT["Metrics Computation"]
        MT --> AN["Analysis"]
    end
    
    subgraph "Implementation Files"
        RW["run_watermarking.py"]
        PR["process_rows.py"]
        WP["watermark.py"]
        WA["watermarking_analysis.ipynb"]
    end
    
    DS --> RW
    TG --> RW
    WM --> WP
    PP --> RW
    MT --> PR
    AN --> WA
```

Sources: [experiments/README.md:15-91]()

## Using the Experimental Pipeline

The `watermark_reliability_release/PIPELINE.md` document provides detailed instructions for running experiments using the pipeline. Results can be analyzed through:

1. **Weights & Biases (wandb)** integration: Experimental metrics are pushed to wandb for visualization
2. **Direct analysis**: Output JSON files can be loaded into pandas for custom analysis
3. **ROC analysis**: The pipeline computes detection statistics at various threshold settings

### Pipeline Output Structure

Each phase of the experimental pipeline produces structured output files:

| Phase | Output Files | Contents |
|-------|-------------|----------|
| Generation | `*.jsonl`, `*.json` | Generated watermarked samples and metadata |
| Attack | `*.jsonl`, `*.json` | Modified samples after paraphrasing/attacks |
| Evaluation | `*.jsonl`, metrics in wandb | Detection scores and performance metrics |

Sources: [watermark_reliability_release/README.md:13-20]()

## Research Papers

The experimental code in this repository supports the following published research:

1. Original watermarking work (core methodology and first implementation)
2. "On the Reliability of Watermarks for Large Language Models" - focused on analyzing watermark robustness

The code enables reproducibility of the experiments described in these publications, allowing researchers to validate findings and extend the work with additional experiments.

Sources: [watermark_reliability_release/README.md:1-6](), [experiments/README.md:1-6]()

---

