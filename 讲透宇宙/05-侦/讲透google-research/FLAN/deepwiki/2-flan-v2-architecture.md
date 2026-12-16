<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/FLAN · page 2 FLAN v2 Architecture · fetched 2026-11-24 -->

# FLAN v2 Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flan/v2/README.md](flan/v2/README.md)
- [flan/v2/constants.py](flan/v2/constants.py)
- [flan/v2/run_example.py](flan/v2/run_example.py)
- [flan/v2/setup.sh](flan/v2/setup.sh)
- [flan/v2/utils.py](flan/v2/utils.py)

</details>



This document provides a comprehensive overview of the architecture of FLAN v2 (Finetuned Language Net version 2), a framework for instruction tuning language models. It explains the system design, main components, and how these components interact to create effective instruction-tuned models. 

For detailed information on individual task configurations and their registration process, see [Task Configuration and Registration](#3). For a deeper look at data preprocessing, refer to [Data Preprocessing](#4).

## System Overview

FLAN v2 is designed to create and process diverse instruction datasets for language model training. At its core, FLAN v2 builds on the instruction tuning approach introduced in the original FLAN and extends it with a larger collection of datasets, more varied templates, and specialized components like few-shot learning and chain-of-thought reasoning.

```mermaid
flowchart TD
    subgraph "Data Sources"
        Flan2021["Flan 2021 Datasets"]
        T0["T0/P3 Datasets"]
        NIv2["Natural Instructions v2"]
        CoT["Chain-of-Thought Datasets"]
        Dialog["Dialog Datasets"]
    end

    subgraph "Task Processing"
        TaskConfig["Task Configuration"]
        TaskReg["Task Registration"]
        Preproc["Preprocessors"]
        Templates["Template System"]
        FewShot["Few-Shot System"]
    end

    subgraph "Mixture Creation"
        SubMix["Sub-mixtures"]
        FinalMix["Final Mixture"]
    end

    Flan2021 --> TaskConfig
    T0 --> TaskConfig
    NIv2 --> TaskConfig
    CoT --> TaskConfig
    Dialog --> TaskConfig
    
    TaskConfig --> TaskReg
    Templates --> Preproc
    FewShot --> Preproc
    Preproc --> TaskReg
    
    TaskReg --> SubMix
    SubMix --> FinalMix
    
    FinalMix --> Training["Model Training"]
```

Sources: [flan/v2/README.md:5-9](), [flan/v2/run_example.py:25-73]()

The FLAN v2 architecture consists of three main layers:

1. **Data Sources**: Collection of diverse datasets from different sources
2. **Task Processing**: Configuration, registration, and preprocessing of tasks
3. **Mixture Creation**: Formation of sub-mixtures and the final mixture for training

## Core Components

### Dataset Collection

FLAN v2 compiles datasets from five main sources:

| Source | Description | Mixing Weight |
|--------|-------------|---------------|
| Flan 2021 | Original FLAN datasets | 40% |
| T0 | P3 datasets (excluding Flan 2021) | 32% |
| NIv2 | Super-Natural Instructions datasets | 20% |
| CoT | Chain-of-Thought reasoning datasets | 5% |
| Dialog | Dialog-based datasets | 3% |

Each source contributes unique task types and formats that help with instruction tuning. This diversity is critical for developing models that can follow a wide range of instructions.

Sources: [flan/v2/README.md:7-17](), [flan/v2/run_example.py:65-73]()

### Template System

FLAN v2 implements a templating system that formats each task in multiple ways:

```mermaid
flowchart LR
    subgraph "Template Types"
        ZSOPT["Zero-shot with options (zsopt)"]
        FSOPT["Few-shot with options (fsopt)"]
        ZSNOOPT["Zero-shot without options (zsnoopt)"]
        FSNOOPT["Few-shot without options (fsnoopt)"]
    end

    Example["Raw Dataset Example"] --> Templating["Templating Process"]
    Templating --> ZSOPT & FSOPT & ZSNOOPT & FSNOOPT
    
    ZSOPT --> FormattedZSOPT["Formatted Example\n(zero-shot with options)"]
    FSOPT --> FormattedFSOPT["Formatted Example\n(few-shot with options)"]
    ZSNOOPT --> FormattedZSNOOPT["Formatted Example\n(zero-shot without options)"]
    FSNOOPT --> FormattedFSNOOPT["Formatted Example\n(few-shot without options)"]
```

Sources: [flan/v2/README.md:8-9](), [flan/v2/run_example.py:20-25]()

The template types are:

- **Zero-shot with options (zsopt)**: Provides instructions with answer options in the prompt
- **Few-shot with options (fsopt)**: Includes example Q&A pairs and answer options
- **Zero-shot without options (zsnoopt)**: Provides instructions without answer options
- **Few-shot without options (fsnoopt)**: Includes example Q&A pairs but no answer options

These template variations ensure models learn to handle instructions in different formats.

### Sub-mixtures and Mixture Creation

FLAN v2 organizes datasets into sub-mixtures based on their source:

```mermaid
flowchart TD
    subgraph "Sub-mixtures"
        flan2021["flan2021_submix"]
        t0["t0_submix"]
        niv2["niv2_submix"]
        cot["cot_submix"]
        dialog["dialog_submix"]
    end

    subgraph "Template Variations"
        flan2021 --> flan_zsopt["flan_zsopt (25%)"]
        flan2021 --> flan_fsopt["flan_fsopt (25%)"]
        flan2021 --> flan_zsnoopt["flan_zsnoopt (25%)"]
        flan2021 --> flan_fsnoopt["flan_fsnoopt (25%)"]
        
        t0 --> t0_zsopt["t0_zsopt (25%)"]
        t0 --> t0_fsopt["t0_fsopt (25%)"]
        t0 --> t0_zsnoopt["t0_zsnoopt (25%)"]
        t0 --> t0_fsnoopt["t0_fsnoopt (25%)"]
        
        niv2 --> niv2_zsopt["niv2_zsopt (50%)"]
        niv2 --> niv2_fsopt["niv2_fsopt (50%)"]
        
        cot --> cot_zsopt["cot_zsopt (50%)"]
        cot --> cot_fsopt["cot_fsopt (50%)"]
        
        dialog --> dialog_zsopt["dialog_zsopt (50%)"]
        dialog --> dialog_fsopt["dialog_fsopt (50%)"]
    end
    
    flan2021 -->|40%| FinalMix["flan2022_submix"]
    t0 -->|32%| FinalMix
    niv2 -->|20%| FinalMix
    cot -->|5%| FinalMix
    dialog -->|3%| FinalMix
```

Sources: [flan/v2/run_example.py:25-73]()

Each sub-mixture combines different template variations with specific mixing weights. These sub-mixtures are then combined into the final `flan2022_submix` according to the percentages shown.

## Data Flow

The FLAN v2 system processes data through a well-defined flow from raw datasets to model-ready examples:

```mermaid
flowchart LR
    RawData["Raw Datasets"] --> TaskConfig["Task Configuration"]
    TaskConfig --> TaskReg["Task Registration"]
    TaskReg --> SubMix["Sub-mixtures"]
    
    Templates["Template System"] --> PreProc["Preprocessors"]
    PreProc --> TaskReg
    
    FewShotEx["Few-shot Examples"] --> FewShotSys["Few-Shot System"]
    FewShotSys --> TaskReg
    
    SubMix --> FinalMix["Final Mixture"]
    FinalMix --> Training["Model-Ready Data"]
```

Sources: [flan/v2/run_example.py:94-104](), [flan/v2/utils.py:187-191]()

The key stages in this flow are:

1. **Task Configuration**: Defines data sources, splits, and basic preprocessing
2. **Task Registration**: Registers tasks with SeqIO, applying task-specific preprocessing
3. **Sub-mixture Creation**: Groups registered tasks into source-specific sub-mixtures
4. **Final Mixture Creation**: Combines sub-mixtures at specified rates
5. **Training Data Generation**: Processes the final mixture into model-ready data

## Integration with SeqIO

FLAN v2 is deeply integrated with [SeqIO](https://github.com/google/seqio), a library for data processing and task management:

```mermaid
flowchart TD
    subgraph "FLAN v2 Components"
        TaskConfigObj["TaskConfig Objects"]
        Preprocessors["Preprocessor Functions"]
        MixtureRates["Mixture Rates"]
    end
    
    subgraph "SeqIO System"
        TaskReg["TaskRegistry"]
        MixReg["MixtureRegistry"]
        DataPipeline["Data Processing Pipeline"]
    end
    
    TaskConfigObj --> TaskReg
    Preprocessors --> DataPipeline
    MixtureRates --> MixReg
    
    TaskReg --> MixReg
    MixReg --> DataPipeline
    
    DataPipeline --> ModelData["Model-Ready Data"]
```

Sources: [flan/v2/run_example.py:25-73](), [flan/v2/utils.py:30-45]()

FLAN v2 uses SeqIO in the following ways:

1. **Task Registration**: Tasks are registered with `seqio.TaskRegistry`
2. **Mixture Creation**: Sub-mixtures and the final mixture are created with `seqio.MixtureRegistry.add()`
3. **Data Processing**: SeqIO processes examples through the configured pipeline
4. **Feature Conversion**: Custom feature converters handle model-specific formatting

## Few-Shot Learning System

FLAN v2 includes a specialized system for few-shot learning, which enriches examples with demonstrations:

```mermaid
flowchart TD
    NIv2Data["NIv2 Exemplar Data"] --> FewShotPrep["Few-Shot Preprocessor"]
    TaskEx["Task Example"] --> FewShotPrep
    
    FewShotPrep --> GetExemplars["Select Exemplars"]
    GetExemplars --> CountTokens["Count Tokens"]
    CountTokens --> PruneByTemplate["Prune by Template"]
    PruneByTemplate --> PruneByLength["Prune by Length"]
    PruneByLength --> AppendToPrompt["Append to Prompt"]
    
    AppendToPrompt --> EnrichedEx["Few-Shot Enriched Example"]
```

Sources: [flan/v2/setup.sh:3-13](), [flan/v2/constants.py:35]()

The few-shot system:

1. Loads exemplar data from NIv2 (Natural Instructions v2)
2. Selects appropriate exemplars for a given task
3. Prunes exemplars based on template compatibility and length
4. Formats and appends exemplars to the input prompt

The constant `FEW_SHOT_MAX_LEN = 1920` in [flan/v2/constants.py:35]() defines the maximum length for few-shot examples.

## Template Variations

FLAN v2 uses different template variations to format tasks in multiple ways:

| Template Type | Description | Used For |
|---------------|-------------|----------|
| Zero-shot with options | Provides instructions with answer options | Multiple-choice tasks |
| Zero-shot without options | Provides instructions without answer options | Generation tasks |
| Few-shot with options | Includes examples and answer options | Learning from demonstrations |
| Few-shot without options | Includes examples without answer options | Open-ended tasks |

Each template type is applied to tasks, creating multiple versions of the same task with different formatting approaches.

Sources: [flan/v2/README.md:8-9](), [flan/v2/run_example.py:20-24]()

## Usage and Instantiation

The FLAN v2 system can be instantiated and used as shown in the example code:

```mermaid
flowchart TD
    subgraph "Basic Usage Flow"
        GetMixture["Get Mixture or Task"]
        GetDataset["Get Dataset with Parameters"]
        ProcessExamples["Process Examples"]
    end
    
    GetMixture --> |"seqio.get_mixture_or_task('cot_zsopt')"| GetDataset
    GetDataset --> |"mixture.get_dataset(...)"| ProcessExamples
    ProcessExamples --> TrainModel["Train Model"]
    
    Options["Configuration Options:\n- sequence_length\n- num_epochs\n- shuffle\n- passthrough_features"] --> GetDataset
```

Sources: [flan/v2/run_example.py:80-103]()

FLAN v2 can be used for:

1. Accessing individual template variants (e.g., `cot_zsopt`)
2. Using specific sub-mixtures (e.g., `cot_submix`)
3. Utilizing the full FLAN Collection (`flan2022_submix`)

## Conclusion

The FLAN v2 architecture provides a flexible framework for instruction tuning of language models. By combining diverse datasets, multiple template formats, and specialized components like few-shot learning, FLAN v2 creates rich instruction tuning data that has been shown to improve language model capabilities across a wide range of tasks.

The architecture's modular design allows for easy extension with new datasets, template styles, and mixing strategies, making it a valuable resource for advancing instruction-tuned language models.

---

