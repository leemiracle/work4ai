<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/FLAN · page 1 Overview · fetched 2026-11-24 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [flan/v2/README.md](flan/v2/README.md)
- [flan/v2/run_example.py](flan/v2/run_example.py)
- [flan/v2/setup.sh](flan/v2/setup.sh)

</details>



This document provides a comprehensive introduction to the FLAN (Finetuned Language Net) repository, which is designed for instruction tuning large language models. The FLAN codebase offers a modular framework for creating diverse instruction-formatted dataset mixtures to fine-tune language models into better instruction followers.

For detailed information about specific architecture components, see [FLAN v2 Architecture](#2); for task configuration details, see [Task Configuration and Registration](#3); and for mixture creation specifics, see [Mixture Creation](#5).

## What is FLAN?

FLAN is a framework for instruction tuning language models, which involves fine-tuning models on diverse tasks formatted as instructions. This process enhances a model's ability to follow natural language instructions and perform well on previously unseen tasks.

The repository has evolved through two major versions:

1. **FLAN 2021**: The original instruction tuning collection described in "Finetuned Language Models are Zero-Shot Learners"
2. **FLAN Collection (2022)**: An expanded version with additional datasets and template styles used to train Flan-T5 and Flan-PaLM models

```mermaid
flowchart TD
    subgraph "FLAN Repository"
        FLAN2021["FLAN 2021"]
        FLAN2022["FLAN Collection (2022)"]
    end
    
    FLAN2021 --> FLAN2022
    
    subgraph "Models Using FLAN"
        FlanT5["Flan-T5"]
        FlanPaLM["Flan-PaLM"]
    end
    
    FLAN2022 --> FlanT5
    FLAN2022 --> FlanPaLM
```

Sources: [README.md:1-5](), [flan/v2/README.md:1-7]()

## System Architecture

The FLAN system follows a modular architecture centered around task configurations, preprocessing, and mixture creation:

```mermaid
flowchart TD
    subgraph "Task Definition & Registration"
        TaskConfig["Task Configurations"]
        TaskReg["Task Registration"]
    end
    
    subgraph "Data Processing"
        Preproc["Preprocessors"]
        Templates["Template Patterns"]
        FewShot["Few-Shot System"]
    end
    
    subgraph "Mixture Creation"
        SubMix["Sub-mixtures"]
        MixRates["Mixture Rates"]
        FinalMix["Final Mixture"]
    end
    
    TaskConfig --> TaskReg
    Templates --> Preproc
    Preproc --> TaskReg
    FewShot --> TaskReg
    
    TaskReg --> SubMix
    SubMix --> FinalMix
    MixRates --> FinalMix
```

Sources: [flan/v2/README.md:5-10](), [flan/v2/run_example.py:16-73]()

## Dataset Collections

The FLAN Collection consists of five major sub-mixtures, each containing data from different sources:

1. **FLAN 2021** (`flan2021_submix`): The original FLAN datasets
2. **T0** (`t0_submix`): Tasks from P3 (excluding FLAN 2021)
3. **NIv2** (`niv2_submix`): Super-Natural Instructions datasets
4. **CoT** (`cot_submix`): Chain-of-Thought datasets
5. **Dialog** (`dialog_submix`): Dialog-based tasks

Each sub-mixture is available in different template variations:

| Template Type | Description | Code Identifier |
|---------------|-------------|----------------|
| Zero-shot with options | No examples, with answer options | `zsopt` |
| Zero-shot without options | No examples, without answer options | `zsnoopt` |
| Few-shot with options | Few examples, with answer options | `fsopt` |
| Few-shot without options | Few examples, without answer options | `fsnoopt` |

```mermaid
flowchart TD
    subgraph "FLAN Collection Sub-mixtures"
        FLAN2021["flan2021_submix"]
        T0["t0_submix"]
        NIV2["niv2_submix"]
        COT["cot_submix"]
        DIALOG["dialog_submix"]
    end
    
    subgraph "Template Variations"
        ZSOPT["Zero-shot with options (zsopt)"]
        ZSNOOPT["Zero-shot no options (zsnoopt)"]
        FSOPT["Few-shot with options (fsopt)"]
        FSNOOPT["Few-shot no options (fsnoopt)"]
    end
    
    FLAN2021 --> ZSOPT & ZSNOOPT & FSOPT & FSNOOPT
    T0 --> ZSOPT & ZSNOOPT & FSOPT & FSNOOPT
    NIV2 --> ZSOPT & FSOPT
    COT --> ZSOPT & FSOPT
    DIALOG --> ZSOPT & FSOPT
    
    ZSOPT & ZSNOOPT & FSOPT & FSNOOPT --> FlanCollection["flan2022_submix"]
```

Sources: [flan/v2/README.md:7-9](), [flan/v2/run_example.py:25-73]()

## Data Flow

The FLAN system processes data through several stages to create model-ready training examples:

```mermaid
flowchart LR
    RawData["Raw Data Sources"] --> TaskConfig["Task Configuration"]
    TaskConfig --> TaskReg["Task Registration"]
    TaskReg --> SubMixtures["Sub-mixtures"]
    SubMixtures --> FinalMixture["Final Mixture"]
    
    Templates["Template Patterns"] --> Preproc["Preprocessors"]
    Preproc --> TaskReg
    
    subgraph "Few-Shot Processing"
        NIV2Data["NIV2 Exemplar Data"]
        ExampleSelection["Example Selection"]
        PruneFilter["Pruning & Filtering"]
    end
    
    NIV2Data --> ExampleSelection
    ExampleSelection --> PruneFilter
    PruneFilter --> TaskReg
```

Sources: [flan/v2/README.md:5-10](), [flan/v2/run_example.py:16-73](), [flan/v2/setup.sh:1-13]()

## The FLAN Collection Mixture

The final FLAN Collection mixture (`flan2022_submix`) combines the five sub-mixtures with specific mixing weights:

| Sub-mixture | Weight | Description |
|-------------|--------|-------------|
| `flan2021_submix` | 40% | Original FLAN datasets |
| `t0_submix` | 32% | P3 datasets (excluding FLAN 2021) |
| `niv2_submix` | 20% | Super-Natural Instructions |
| `cot_submix` | 5% | Chain-of-Thought datasets |
| `dialog_submix` | 3% | Dialog tasks |

```mermaid
flowchart TD
    subgraph "flan2022_submix (FLAN Collection)"
        FLAN["flan2021_submix (40%)"]
        T0["t0_submix (32%)"]
        NIV2["niv2_submix (20%)"]
        COT["cot_submix (5%)"]
        DIALOG["dialog_submix (3%)"]
    end
    
    subgraph "SeqIO MixtureRegistry"
        MixReg["seqio.MixtureRegistry.add()"]
    end
    
    FLAN & T0 & NIV2 & COT & DIALOG --> MixReg
    MixReg --> FinalMix["Final FLAN Collection Mixture"]
```

Sources: [flan/v2/run_example.py:65-73](), [flan/v2/README.md:11-19]()

## Basic Usage

The FLAN system is implemented in Python and uses SeqIO for dataset processing. You can use the mixtures or create custom ones by following these steps:

1. Set up the environment:
   ```bash
   bash setup.sh
   ```

2. Run example code:
   ```bash
   PYTHONPATH=. python flan/v2/run_example.py
   ```

3. Access mixtures or individual sub-mixtures:
   - For specific template types: `cot_zsopt`
   - For sub-mixtures: `cot_submix` 
   - For the complete collection: `flan2022_submix`

```mermaid
flowchart TD
    Setup["bash setup.sh"] --> LoadMixtures["Import flan.v2.mixtures"]
    LoadMixtures --> AccessMixture["Access Mixture: seqio.get_mixture_or_task()"]
    AccessMixture --> GetDataset["Get Dataset: mixture.get_dataset()"]
    GetDataset --> ProcessData["Process Data"]
```

Sources: [flan/v2/README.md:21-33](), [flan/v2/run_example.py:76-119]()

## Implementation Note

The FLAN system is primarily implemented in the `flan/v2` directory, with key files:

| File | Purpose |
|------|---------|
| `mixtures.py` | Defines and registers mixtures and sub-mixtures |
| `run_example.py` | Shows example usage and accessing mixtures |
| `setup.sh` | Sets up dependencies and extracts NIv2 exemplar data |

Some datasets from the original FLAN Collection paper (Dr Repair, Deepmind Code Contests, and Task Master) are not included in the public repository due to legal constraints. However, these represent a small portion of the training examples and should have minimal impact on results.

Sources: [flan/v2/README.md:29-31]()

---

