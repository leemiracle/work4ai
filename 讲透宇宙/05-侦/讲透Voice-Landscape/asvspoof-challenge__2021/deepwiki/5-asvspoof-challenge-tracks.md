<!-- source: DeepWiki mcp.deepwiki.com · repo asvspoof-challenge/2021 · page 5 ASVspoof Challenge Tracks · fetched 2026-12-09 -->

# ASVspoof Challenge Tracks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides an overview of the three challenge tracks in the ASVspoof 2021 challenge: Logical Access (LA), Physical Access (PA), and Deepfake (DF). Each track represents different attack scenarios and conditions for speech spoofing detection. This page describes their general purposes, differences, and relationships to the evaluation framework. For detailed information about specific tracks, see the dedicated pages for [Logical Access](#5.1), [Physical Access](#5.2), and [Deepfake](#5.3).

## Introduction to ASVspoof Challenge Tracks

The ASVspoof 2021 challenge is structured around three distinct tracks, each addressing different types of spoofing attacks and scenarios. These tracks form the foundation for evaluating countermeasures in the context of automatic speaker verification (ASV) security.

```mermaid
graph TD
    A["ASVspoof 2021 Challenge"] --> B["Logical Access (LA)"]
    A --> C["Physical Access (PA)"]
    A --> D["Deepfake (DF)"]
    
    B --> E["Synthetic speech<br>and voice conversion"]
    C --> F["Replay attacks<br>through physical devices"]
    D --> G["Deepfake audio<br>in the wild"]
    
    H["Countermeasures<br>(CMs)"] --> B & C & D
    
    I["Evaluation<br>Framework"] --> B & C & D
    
    subgraph "Metrics"
        J["EER"]
        K["min t-DCF"]
    end
    
    I --- J & K
```

Sources: [README.md:9-14]()

## Track Characteristics

Each track in the ASVspoof 2021 challenge has distinct characteristics reflecting different real-world spoofing scenarios:

| Track | Attack Type | Environment | Main Focus | Challenge |
|-------|------------|-------------|------------|-----------|
| Logical Access (LA) | Speech synthesis & voice conversion | Direct system input | Detection of synthesized speech | Advancing speech synthesis technologies |
| Physical Access (PA) | Replay attacks | Physical acoustic environment | Detection of replayed speech | Environmental and channel variability |
| Deepfake (DF) | Manipulated audio | "In the wild" conditions | Detection of manipulated media | Diverse sources and unknown manipulation techniques |

The tracks are designed to address complementary aspects of the speech spoofing detection problem, covering both controlled laboratory conditions and real-world scenarios.

Sources: [README.md:9-14](), [README.md:27-31]()

## Track Datasets and Keys

Each track uses dedicated datasets with corresponding keys and meta-labels that allow for detailed performance evaluation:

```mermaid
graph LR
    A["Track Datasets<br>& Keys"] --> B["LA-keys-full.tar.gz"]
    A --> C["PA-keys-full.tar.gz"]
    A --> D["DF-keys-full.tar.gz"]
    
    B --> E["LA Dataset<br>Meta-labels"]
    C --> F["PA Dataset<br>Meta-labels"]
    D --> G["DF Dataset<br>Meta-labels"]
    
    E & F & G --> H["Decomposed<br>Evaluation"]
    
    subgraph "Evaluation Process"
        I["CM Scores"] --> J["evaluation_API"]
        K["ASV Scores<br>(optional)"] --> J
        E & F & G --> J
        J --> L["Track-specific<br>Results"]
    end
```

The datasets include both bonafide (genuine) speech samples and various types of spoofed speech specific to each track. The meta-labels enable evaluation across different conditions, providing a more nuanced assessment of countermeasure performance.

Sources: [README.md:25-33]()

## Baseline Countermeasures Across Tracks

All four baseline countermeasures are available for each of the three tracks, allowing for consistent comparison across different spoofing scenarios:

| Baseline CM | Implementation | Feature | Classifier | LA | PA | DF |
|-------------|----------------|---------|------------|----|----|-----|
| CQCC-GMM | Matlab & Python | CQCC | GMM | ✓ | ✓ | ✓ |
| LFCC-GMM | Matlab & Python | LFCC | GMM | ✓ | ✓ | ✓ |
| LFCC-LCNN | PyTorch | LFCC | LCNN (DNN) | ✓ | ✓ | ✓ |
| RawNet2 | PyTorch | Raw Audio | End-to-End DNN | ✓ | ✓ | ✓ |

This cross-track approach enables researchers to understand the generalization capabilities of different countermeasure techniques across varying attack scenarios.

Sources: [README.md:7-14]()

## Track Configuration and Evaluation

Each track has a specific configuration used in the evaluation process. These configurations are defined in the evaluation package and determine how the metrics are calculated for each track:

```mermaid
flowchart TD
    A["Track Configurations"] --> B["ConfigLA"]
    A --> C["ConfigPA"]
    A --> D["ConfigDF"]
    
    B & C & D --> E["evaluation_API"]
    
    F["CM Scores"] --> E
    G["Keys & Meta-labels"] --> E
    
    E --> H["compute_decomposed_mintdcf_eer"]
    
    H --> I["Pooled min t-DCF"]
    H --> J["Pooled EER"]
    H --> K["Decomposed min t-DCF"]
    H --> L["Decomposed EER"]
    
    subgraph "Track-specific Results"
        I & J & K & L
    end
```

The evaluation pipeline takes countermeasure scores and track-specific configurations to calculate various performance metrics. The decomposed metrics provide insights into system performance under different conditions within each track.

Sources: [README.md:16-23]()

## Evaluation Metrics Across Tracks

The ASVspoof challenge employs two primary metrics for evaluating countermeasure performance across all tracks:

1. **Equal Error Rate (EER)** - Measures the standalone performance of the countermeasure
2. **Minimum tandem Detection Cost Function (min t-DCF)** - Measures the performance of the countermeasure when used in tandem with an ASV system

These metrics are calculated both as pooled values (across all test data) and as decomposed values (for specific subsets of the data based on meta-labels) for each track.

```mermaid
graph TD
    A["Evaluation Metrics"] --> B["Equal Error Rate<br>(EER)"]
    A --> C["Minimum tandem Detection<br>Cost Function (min t-DCF)"]
    
    B --> D["Pooled EER"]
    B --> E["Decomposed EER<br>by Condition"]
    
    C --> F["Pooled min t-DCF"]
    C --> G["Decomposed min t-DCF<br>by Condition"]
    
    subgraph "Track LA"
        H["LA Conditions"]
        D & F --> I["LA Overall Performance"]
        E & G --> J["LA Detailed Performance"]
        H --> E & G
    end
    
    subgraph "Track PA"
        K["PA Conditions"]
        D & F --> L["PA Overall Performance"]
        E & G --> M["PA Detailed Performance"]
        K --> E & G
    end
    
    subgraph "Track DF"
        N["DF Conditions"]
        D & F --> O["DF Overall Performance"]
        E & G --> P["DF Detailed Performance"]
        N --> E & G
    end
```

Sources: [README.md:16-21](), [README.md:85-102]()

## Track Workflow and File Organization

The repository organizes files and resources by track, with specific directories and scripts for each:

```mermaid
graph TD
    A["ASVspoof 2021 Repository"] --> B["LA/<br>Logical Access Track"]
    A --> C["PA/<br>Physical Access Track"]
    A --> D["DF/<br>Deepfake Track"]
    A --> E["eval-package/<br>Evaluation Tools"]
    
    B & C & D --> F["00_download.sh<br>Download components"]
    B & C & D --> G["01_wrapper_eval.sh<br>Evaluate models"]
    B & C & D --> H["00_train.sh<br>Train models"]
    
    F --> I["Pre-trained Models<br>& Toy Dataset"]
    G --> J["Score Files"]
    H --> K["New CM Models"]
    
    J --> L["evaluation_API"]
    E --> L
    
    L --> M["Track-specific<br>Results"]
```

This organization allows researchers to work with each track independently while maintaining a consistent workflow across all tracks.

Sources: [README.md:7-14](), [README.md:16-23]()

## Summary

The ASVspoof 2021 challenge is organized into three distinct tracks (LA, PA, and DF), each addressing different spoofing attack scenarios. All tracks use the same set of baseline countermeasures and evaluation metrics, but with track-specific configurations and datasets. This structured approach enables comprehensive evaluation of spoofing countermeasures across a range of realistic scenarios, from synthetic speech to deepfakes "in the wild."

For detailed information about each track, please refer to the dedicated pages:
- [Logical Access (LA)](#5.1)
- [Physical Access (PA)](#5.2)
- [Deepfake (DF)](#5.3)

---

