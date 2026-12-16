# Page: Overview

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

# Page: FLAN v2 Architecture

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

# Page: System Components

# System Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flan/v2/README.md](flan/v2/README.md)
- [flan/v2/run_example.py](flan/v2/run_example.py)
- [flan/v2/setup.sh](flan/v2/setup.sh)
- [flan/v2/utils.py](flan/v2/utils.py)

</details>



This document details the main components of the FLAN v2 system and how they interact with each other. FLAN (Finetuned Language Net) is a framework for instruction tuning language models through a collection of datasets formatted with various prompting techniques.

For information about the overall data flow through the system, see [Data Flow](#2.2).

## Core System Architecture

The FLAN v2 instruction tuning framework consists of several interconnected components that enable the creation and use of diverse instructional datasets.

### Component Interaction Diagram

```mermaid
graph TD
    DataSources["Data Sources"] --> TaskConfigs["Task Configurations"]
    TaskConfigs --> TaskRegistry["Task Registration"]
    TaskRegistry --> Mixtures["Mixture Creation"]
    Mixtures --> Training["Model Training & Evaluation"]
    
    Preprocessors["Preprocessors"] --> TaskRegistry
    Preprocessors --> Mixtures
    
    FewShotSystem["Few-Shot Learning System"] --> TaskRegistry
    FewShotSystem --> Preprocessors
    
    Utils["Utility Functions"] --> TaskRegistry
    Utils --> Mixtures
    Utils --> Preprocessors
    
    SeqIO["SeqIO Library"] -.-> TaskRegistry
    SeqIO -.-> Mixtures
```

Sources: [flan/v2/README.md:1-47](), [flan/v2/run_example.py:1-120]()

## Task Configuration System

Task configurations define how raw datasets are converted into instruction tuning tasks. This is a foundational component that specifies data sources, transformations, and evaluation methods.

### Task Configuration Structure

```mermaid
graph TD
    TConfig["TaskConfig"] --> |"Defines tasks"| TaskReg["seqio.TaskRegistry.add()"]
    
    subgraph "TaskConfig Components"
        Source["source: TfdsDataSource"]
        Preproc["preprocessors: List[Callable]"]
        PostProc["postprocess_fn: Callable"]
        Metrics["metric_fns: List[Callable]"]
    end
    
    TConfig --> Source & Preproc & PostProc & Metrics
    
    TaskReg --> SeqIO["SeqIO TaskRegistry"]
```

Sources: [flan/v2/utils.py:30-31](), [flan/v2/utils.py:252-316]()

The `TaskConfig` class is defined in `task_configs_v1.py` and is imported in `utils.py`:

```python
TaskConfig = task_configs_v1.TaskConfig
```

For FLAN v2, many task configurations are modified versions of the original FLAN v1 configurations, with the 30k example limit removed:

```python
new_flan_configs = reset_split_maxes_on_flan_v0_configs(original_flan_configs)
```

## Preprocessor System

Preprocessors transform raw examples into the format required for instruction tuning. The system includes several specialized preprocessors for different data transformation needs.

### Preprocessor Pipeline

```mermaid
flowchart LR
    Raw["Raw Examples"] --> BasicProc["add_source_info"]
    BasicProc --> TaskProc["Task-specific Processing"]
    TaskProc --> Formatting["apply_template"]
    Formatting --> Tokenize["tokenize"]
    Tokenize --> Ready["Model-Ready Data"]
    
    subgraph "Few-Shot Processing"
        FewData["Few-shot Examples"] --> GetTokens["count_tokens"]
        GetTokens --> PruneTemp["prune_by_template"]
        PruneTemp --> PruneLen["prune_by_length"]
        PruneLen --> FilterZS["filter_zeroshot"]
        FilterZS --> FSReady["Few-shot Ready Data"]
    end
    
    TaskProc --> FewData
    FSReady --> Formatting
```

Sources: [flan/v2/utils.py:305-306]()

Key preprocessors include:

| Preprocessor | Function |
|--------------|----------|
| `add_source_info` | Adds metadata about the task source and name |
| `apply_template` | Applies prompt templates (zero-shot/few-shot) |
| `tokenize` | Converts text to tokens for model input |
| `create_fewshot_examples` | Creates few-shot examples using NIv2 exemplars |
| `prune_by_length` | Ensures examples fit within token limits |
| `filter_zeroshot` | Filters examples for zero-shot variants |

## Few-Shot Learning System

The few-shot learning system enables tasks to include in-context examples in their prompts, supporting different learning paradigms.

### Few-Shot Data Flow

```mermaid
graph TD
    NIV2Data["niv2_exemplars.jsonl"] --> |"Used for examples"| FewShotReg["create_fewshot_examples"]
    FewShotReg --> FewShotTask["Few-Shot Tasks"]
    
    FewShotPrep["prune_by_length & filter_zeroshot"] --> FewShotReg
    
    FewShotTask --> SeqIO["SeqIO TaskRegistry"]
```

Sources: [flan/v2/setup.sh:3-13]()

The few-shot exemplar data is stored in the `niv2_few_shot_data` directory as a series of JSONL files that are extracted during setup:

```bash
unzip flan/v2/niv2_few_shot_data/niv2_exemplars.jsonl-00000-of-00010.zip -d flan/v2/niv2_few_shot_data/
# ... more unzip commands for other shards
```

## Mixture Creation System

FLAN v2 defines several submixtures that are combined to create the final training mixture. This component enables precise control over the proportions of different task types.

### Sub-mixture Registration

```mermaid
flowchart TD
    Tasks["SeqIO TaskRegistry"] --> |"get_mixture_or_task"| SubMix["Sub-mixtures"]
    
    subgraph "Sub-mixture Registration"
        F2021["seqio.MixtureRegistry.add('flan2021_submix')"]
        T0["seqio.MixtureRegistry.add('t0_submix')"]
        NIV2["seqio.MixtureRegistry.add('niv2_submix')"]
        COT["seqio.MixtureRegistry.add('cot_submix')"]
        DIAL["seqio.MixtureRegistry.add('dialog_submix')"]
    end
    
    SubMix --> F2021 & T0 & NIV2 & COT & DIAL
    
    F2021 --> |"mixing rates"| Final["seqio.MixtureRegistry.add('flan2022_submix')"]
    T0 --> |"mixing rates"| Final
    NIV2 --> |"mixing rates"| Final
    COT --> |"mixing rates"| Final
    DIAL --> |"mixing rates"| Final
```

Sources: [flan/v2/run_example.py:16-73](), [flan/v2/README.md:7-19]()

The mixture creation system defines template variations for each task:

| Template Type | Code Name | Description |
|---------------|-----------|-------------|
| Zero-shot with options | `zsopt` | Includes answer options in the prompt |
| Few-shot with options | `fsopt` | Includes examples and answer options |
| Zero-shot without options | `zsnoopt` | No answer options in the prompt |
| Few-shot without options | `fsnoopt` | Includes examples but no answer options |

The final `flan2022_submix` mixture combines the submixtures with specific weights:

```python
seqio.MixtureRegistry.add(
    'flan2022_submix',
    tasks=[
        ('flan2021_submix', 0.4),  # mixing weight = 40%
        ('t0_submix', 0.32),       # mixing weight = 32%
        ('niv2_submix', 0.2),      # mixing weight = 20%
        ('cot_submix', 0.05),      # mixing weight = 5%
        ('dialog_submix', 0.03),   # mixing weight = 3%
    ])
```

Sources: [flan/v2/run_example.py:65-73]()

## Dataset Access System

The dataset access system provides a unified interface for retrieving dataset examples for model training and evaluation.

### Dataset Processing Flow

```mermaid
flowchart LR
    MixReg["seqio.MixtureRegistry"] --> |"get_mixture_or_task"| SelMix["selected_mixture"]
    SelMix --> |"get_dataset"| Dataset["TensorFlow Dataset"]
    Dataset --> |"take/enumerate"| Examples["Training Examples"]
    
    subgraph "Dataset Features"
        Inputs["inputs_pretokenized"]
        Targets["targets_pretokenized"]
        Meta["_task_name, _template_type, etc."]
    end
    
    Dataset --> Inputs & Targets & Meta
```

Sources: [flan/v2/run_example.py:76-119]()

To use a FLAN v2 mixture, you access it through SeqIO and convert it to a dataset:

```python
selected_mixture = seqio.get_mixture_or_task('flan2022_submix')
dataset = selected_mixture.get_dataset(
    sequence_length={"inputs": INPUT_SEQ_LEN, "targets": TARGET_SEQ_LEN},
    num_epochs=1,
    shuffle=True,
    copy_pretokenized=True,
    passthrough_features=["_template_idx", "_task_source", "_task_name", 
                          "_template", "_template_type"]
)
```

The resulting dataset can then be iterated to extract examples:

```python
for i, ex in enumerate(dataset.take(NUM_SAMPLES)):
    save_data.append((ex["inputs_pretokenized"].numpy().decode(),
                      ex["targets_pretokenized"].numpy().decode()))
```

Sources: [flan/v2/run_example.py:96-103](), [flan/v2/run_example.py:112-114]()

## Utility Components

The FLAN v2 system includes several utility components that support the main systems:

1. **Feature Converters**: Classes like `DecoderOnlyTaskIdFeatureConverter` in [flan/v2/utils.py:46-184]() that convert task features to model features
2. **Task ID Utilities**: Functions like `add_task_id` in [flan/v2/utils.py:187-191]() that add task IDs to examples
3. **Mixture Statistics**: Functions like `compute_stats` in [flan/v2/utils.py:225-249]() that compute statistics for mixtures
4. **Name Mapping**: Functions like `t_name_to_flan_pattern_name` in [flan/v2/utils.py:319-355]() that map task names to pattern names

These utilities ensure the smooth functioning of the main components and provide additional functionality for analysis and debugging.

---

# Page: Data Flow

# Data Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flan/v2/README.md](flan/v2/README.md)
- [flan/v2/preprocessors.py](flan/v2/preprocessors.py)
- [flan/v2/run_example.py](flan/v2/run_example.py)
- [flan/v2/setup.sh](flan/v2/setup.sh)
- [flan/v2/utils.py](flan/v2/utils.py)

</details>



This page describes the data flow through the FLAN v2 system, from raw datasets to model-ready training examples. It explains how data is transformed, processed, and combined to create the instruction tuning datasets used for training FLAN models. For information about task configuration and registration, see [Task Configuration and Registration](#3). For details on specific preprocessors, see [Data Preprocessing](#4).

## Overview of Data Flow

The FLAN v2 system processes data through a pipeline that transforms raw datasets into formatted, tokenized, and properly mixed examples for instruction tuning. The data flows through several major stages:

```mermaid
flowchart LR
    subgraph "Data Sources"
        RawData["Raw Datasets"]
    end
    
    subgraph "Task Configuration"
        TaskConfig["Task Configurations"]
    end
    
    subgraph "Task Registration"
        TaskReg["Task Registration"]
        FewShotReg["Few-Shot Registration"]
    end
    
    subgraph "Preprocessing"
        Preproc["Preprocessors"]
        Templates["Templates"]
    end
    
    subgraph "Mixture Creation"
        SubMix["Sub-mixtures"]
        FinalMix["Final Mixtures"]
    end
    
    subgraph "Training Ready"
        ModelData["Model-Ready Data"]
    end
    
    RawData --> TaskConfig
    TaskConfig --> TaskReg
    TaskConfig --> FewShotReg
    TaskReg --> Preproc
    FewShotReg --> Preproc
    Templates --> Preproc
    Preproc --> SubMix
    SubMix --> FinalMix
    FinalMix --> ModelData
```

Sources: [flan/v2/README.md:1-47](), [flan/v2/run_example.py:1-120]()

## From Raw Data to Task Configurations

Data begins as raw datasets from various sources. These are configured into tasks through `TaskConfig` objects that specify:

1. **Data source** - The source dataset (e.g., TFDS, files)
2. **Preprocessors** - Functions that transform the data
3. **Postprocessing functions** - Additional processing after model outputs
4. **Metric functions** - Functions to evaluate model performance

```mermaid
flowchart TD
    subgraph "Data Sources"
        FLAN2021["FLAN 2021 Datasets"]
        T0["T0/P3 Datasets"]
        NIV2["Natural Instructions v2"]
        COT["Chain-of-Thought Datasets"]
        DIALOG["Dialog Datasets"]
    end
    
    subgraph "Task Configuration"
        TConfig["TaskConfig Objects"]
        TConfig --> Source["source: Dataset location"]
        TConfig --> Preproc["preprocessors: Data transformation"]
        TConfig --> Post["postprocess_fn: Output processing"]
        TConfig --> Metrics["metric_fns: Evaluation metrics"]
    end
    
    FLAN2021 & T0 & NIV2 & COT & DIALOG --> TConfig
```

Sources: [flan/v2/utils.py:252-316]()

## Task Registration Process

Tasks are registered with SeqIO's TaskRegistry, making them available for preprocessing and mixture creation:

```mermaid
flowchart TD
    TConfig["TaskConfig Objects"] --> TaskReg["SeqIO TaskRegistry"]
    
    subgraph "Task Registration Types"
        TaskReg --> RegularTasks["Regular Tasks"]
        TaskReg --> FewShotTasks["Few-Shot Tasks"]
    end
    
    subgraph "Task Metadata Addition" 
        RegularTasks & FewShotTasks --> AddSourceInfo["add_source_info preprocessor\nAdds task_name and task_source"]
        RegularTasks & FewShotTasks --> AddTemplate["add_template_info preprocessor\nAdds template_type"]
    end
```

Sources: [flan/v2/preprocessors.py:451-463]()

## Preprocessing Pipeline

The preprocessing pipeline transforms raw examples into model-ready training data:

```mermaid
flowchart LR
    RawEx["Raw Examples"] --> FormatEx["Format Examples"]
    FormatEx --> ApplyTemp["Apply Templates"]
    ApplyTemp --> TokenizeEx["Tokenize Examples"]
    TokenizeEx --> FinalEx["Final Examples"]
    
    subgraph "Template Application"
        ZeroShot["Zero-shot Templates"]
        FewShot["Few-shot Templates"]
        WithOptions["Templates with Options"]
        NoOptions["Templates without Options"]
    end
    
    ZeroShot & FewShot & WithOptions & NoOptions --> ApplyTemp
```

Sources: [flan/v2/preprocessors.py:15-307]()

### Key Preprocessors and Transformations

The main transformations applied to data include:

1. **Formatting** - Applying templates to raw data
2. **Few-shot example processing** - Handling examples for few-shot learning
3. **Tokenization** - Converting text to tokens
4. **Special processing** - Task-specific processing (e.g., dialog, multiple-choice)

Here's a detailed view of the preprocessing flow:

```mermaid
flowchart TD
    RawEx["Raw Examples"] --> BasicProc["Basic Preprocessing"]
    BasicProc --> TaskSpec["Task-specific Processing"]
    
    subgraph "Template Application"
        TaskSpec --> Batch["Batch Examples"]
        Batch --> RemoveUnbatchable["Remove Unbatchable Features"]
        RemoveUnbatchable --> ApplyTemplate["Apply Templates (batch_apply_template)"]
        ApplyTemplate --> Unbatch["Unbatch Examples"]
        Unbatch --> Merge["Merge with Original Features"]
    end
    
    subgraph "Few-Shot Processing" 
        TaskSpec --> FewShotEx["Few-shot Examples"]
        FewShotEx --> CountTokens["Compute Token Counts"]
        CountTokens --> PruneByTemplate["Prune by Template (prune_fewshot_examples_by_template_idx)"]
        PruneByTemplate --> PruneByLength["Prune by Length (prune_fewshot_examples_by_length)"]
        PruneByLength --> FilterZero["Filter Zero-shot (filter_zero_shot_in_few_shot)"]
        FilterZero --> FewShotReady["Few-shot Ready Examples"]
    end
    
    FewShotReady --> Merge
    Merge --> Format["Formatting Final Examples"]
    Format --> Tokenize["Tokenization (FLAN_TOKENIZE or FLAN_TOKENIZE_LM)"]
    Tokenize --> ModelReady["Model-Ready Data"]
```

Sources: [flan/v2/preprocessors.py:35-201](), [flan/v2/preprocessors.py:514-569]()

### Multiple-Choice and Dialog Processing

Special preprocessors handle multiple-choice tasks and dialog tasks:

```mermaid
flowchart LR
    subgraph "Multiple-Choice Processing"
        MCTask["Multiple-Choice Task"] --> FormatOptions["format_options or format_options_non_deterministic"]
        FormatOptions --> RankClass["rank_classification_from_options"]
    end
    
    subgraph "Dialog Processing"
        DialogTask["Dialog Task"] --> FormatDialog["format_dialog or format_dialog_non_deterministic"]
        FormatDialog --> AddDelimiter["add_delimiter_after_x"]
    end
```

Sources: [flan/v2/preprocessors.py:158-177](), [flan/v2/preprocessors.py:662-726](), [flan/v2/preprocessors.py:395-447]()

## Mixture Creation

The system creates sub-mixtures by task source and template style, then combines them into the final mixture:

### Sub-mixture Creation

```mermaid
flowchart TD
    subgraph "Task Sources"
        Flan2021["FLAN 2021 Tasks"]
        T0["T0/P3 Tasks"]
        NIV2["Natural Instructions v2 Tasks"]
        COT["Chain-of-Thought Tasks"]
        Dialog["Dialog Tasks"]
    end
    
    subgraph "Template Styles"
        ZeroShotOpt["Zero-shot with options (zsopt)"]
        ZeroShotNoOpt["Zero-shot no options (zsnoopt)"]
        FewShotOpt["Few-shot with options (fsopt)"]
        FewShotNoOpt["Few-shot no options (fsnoopt)"]
    end
    
    subgraph "Sub-mixtures"
        Flan2021Submix["flan2021_submix"]
        T0Submix["t0_submix"]
        NIV2Submix["niv2_submix"]
        COTSubmix["cot_submix"]
        DialogSubmix["dialog_submix"]
    end
    
    Flan2021 --> Flan2021Submix
    T0 --> T0Submix
    NIV2 --> NIV2Submix
    COT --> COTSubmix
    Dialog --> DialogSubmix
    
    ZeroShotOpt & ZeroShotNoOpt & FewShotOpt & FewShotNoOpt --> Flan2021Submix & T0Submix
    ZeroShotOpt & FewShotOpt --> NIV2Submix & COTSubmix & DialogSubmix
```

Sources: [flan/v2/run_example.py:17-62]()

### Final Mixture

```mermaid
flowchart LR
    Flan2021Submix["flan2021_submix (40%)"] --> FinalMix
    T0Submix["t0_submix (32%)"] --> FinalMix
    NIV2Submix["niv2_submix (20%)"] --> FinalMix
    COTSubmix["cot_submix (5%)"] --> FinalMix
    DialogSubmix["dialog_submix (3%)"] --> FinalMix
    
    FinalMix["flan2022_submix"] --> ModelTraining["Model Training Dataset"]
```

Sources: [flan/v2/run_example.py:64-73]()

## Dataset Generation for Training

The final mixture is transformed into a training dataset with the following characteristics:

1. **Sequence Length** - Configured input and target lengths (e.g., 2056 and 512 tokens)
2. **Epochs** - Number of passes through the data
3. **Shuffling** - Random shuffling of examples
4. **Metadata** - Task source, template type, and other metadata preserved

```mermaid
flowchart TD
    FinalMix["flan2022_submix"] --> GetDataset["mixture.get_dataset()"]
    
    subgraph "Dataset Parameters"
        GetDataset --> SeqLen["sequence_length: Input and target lengths"]
        GetDataset --> NumEpochs["num_epochs: Number of passes through data"]
        GetDataset --> Shuffle["shuffle: Random shuffling"]
        GetDataset --> PassFeatures["passthrough_features: Metadata"]
    end
    
    GetDataset --> FinalDataset["Final Training Dataset"]
```

Sources: [flan/v2/run_example.py:76-119]()

## Few-Shot Data Handling

Few-shot learning requires special handling of exemplars:

```mermaid
flowchart TD
    NIV2Data["NIV2 Exemplar Data"] --> FewShotReg["Few-Shot Registration"]
    FewShotReg --> TokenCount["Count Tokens (get_fewshot_num_tokens)"]
    TokenCount --> PruneTemplate["Prune by Template (prune_fewshot_examples_by_template_idx)"]
    PruneTemplate --> PruneLength["Prune by Length (prune_fewshot_examples_by_length)"]
    PruneLength --> FilterZeroShot["Filter Zero-shot (filter_zero_shot_in_few_shot)"]
    FilterZeroShot --> FewShotReady["Few-shot Ready Examples"]
```

Sources: [flan/v2/preprocessors.py:514-569](), [flan/v2/setup.sh:1-13]()

## Example Data Flow for a Single Example

To make the data flow concrete, here's how a single example flows through the system:

1. **Raw Example**:
   ```
   {
     "question": "What is the capital of France?",
     "answer": "Paris"
   }
   ```

2. **After Template Application** (for zero-shot with options):
   ```
   {
     "inputs": "Question: What is the capital of France?\nChoose from the following options:\n(A) Madrid\n(B) Paris\n(C) Rome\n(D) Berlin",
     "targets": "Paris"
   }
   ```

3. **After Tokenization**:
   ```
   {
     "inputs": [10245, 287, 8213, 1297, 3478, 10, 35234, 876, ...],
     "targets": [7843, 1, 0, 0, 0, ...],
     "inputs_pretokenized": "Question: What is the capital of France?\nChoose from the following options:\n(A) Madrid\n(B) Paris\n(C) Rome\n(D) Berlin",
     "targets_pretokenized": "Paris"
   }
   ```

4. **Example with Metadata**:
   ```
   {
     "inputs": [10245, 287, 8213, 1297, 3478, 10, 35234, 876, ...],
     "targets": [7843, 1, 0, 0, 0, ...],
     "inputs_pretokenized": "Question: What is the capital of France?\nChoose from the following options:\n(A) Madrid\n(B) Paris\n(C) Rome\n(D) Berlin",
     "targets_pretokenized": "Paris",
     "_task_name": "trivia_qa",
     "_task_source": "Flan2021",
     "_template_type": "zsopt"
   }
   ```

## Conclusion

The FLAN v2 data flow transforms raw data from various sources into a cohesive instruction tuning dataset. The system uses a modular architecture that applies task-specific preprocessing, template variations, and controlled mixture rates to create a comprehensive training dataset for instruction tuning large language models.

The core of the data flow involves:
1. Configuring tasks from raw datasets
2. Registering tasks with SeqIO
3. Applying various preprocessors, including templates
4. Creating sub-mixtures by task source and template style
5. Combining sub-mixtures with specific rates
6. Generating the final dataset for model training

This process ensures that models are trained on a diverse set of instruction-following examples with various formats and domains.

---

# Page: Task Configuration and Registration

# Task Configuration and Registration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flan/v2/task_configs.py](flan/v2/task_configs.py)
- [flan/v2/task_configs_v1.py](flan/v2/task_configs_v1.py)
- [flan/v2/tasks.py](flan/v2/tasks.py)

</details>



This document explains how tasks are configured and registered in the FLAN (Finetuned Language Net) framework. Task configuration defines the data sources, processing steps, and evaluation metrics for each task. Task registration makes these tasks available to the training and mixture creation systems. For information on how mixtures are created from these registered tasks, see [Mixture Creation](#5).

## 1. Overview of Task Configuration and Registration

The FLAN system provides a structured way to define training tasks and register them with the [SeqIO](https://github.com/google/seqio) library. This process involves:

1. Defining task configurations that specify data sources and processing steps
2. Registering these tasks with various template patterns and formats
3. Creating few-shot variations of the registered tasks
4. Building special handling for different task families (FLAN 2021, T0/P3, Natural Instructions, CoT, Dialog)

### Task Registration Flow

```mermaid
flowchart TD
    A["TaskConfig Definition"] --> B["Task Registration"] 
    B --> C1["Zero-shot Registration"]
    B --> C2["Few-shot Registration"]
    B --> C3["NIv2 Few-shot Registration"]
    C1 --> D["SeqIO TaskRegistry"]
    C2 --> D
    C3 --> D
    E["Template Patterns"] --> C1
    E --> C2
    E --> C3
    F["Few-shot Exemplars"] --> C2
    G["NIv2 Exemplars"] --> C3
```

Sources: [flan/v2/tasks.py:60-163](), [flan/v2/task_configs.py:30-42]()

## 2. TaskConfig Structure

The `TaskConfig` is the fundamental dataclass that defines how a task should be processed and evaluated.

### 2.1 TaskConfig Definition

```mermaid
classDiagram
    class TaskConfig {
        +seqio.DataSource source
        +List[Callable] preprocessors
        +Optional[Callable] postprocess_fn
        +List[Callable] metric_fns
        +int num_multi_shots
        +Optional[Mapping] source_args
    }
    
    TaskConfig -- seqio.DataSource : uses
    TaskConfig -- preprocessors : applies
    TaskConfig -- postprocess_fn : applies to output
    TaskConfig -- metric_fns : evaluates with
```

Each TaskConfig contains:

| Field | Description |
|-------|-------------|
| `source` | A SeqIO DataSource specifying the dataset source (TFDS, files, etc.) |
| `preprocessors` | List of functions to transform raw examples into model inputs/targets |
| `postprocess_fn` | Function to convert model output back to the format needed for evaluation |
| `metric_fns` | List of functions that compute evaluation metrics |
| `num_multi_shots` | Default number of examples to use in few-shot settings |
| `source_args` | Additional arguments for configuring the data source |

Sources: [flan/v2/task_configs_v1.py:35-46]()

### 2.2 Task Configuration Types

FLAN organizes tasks into several main categories:

```mermaid
flowchart TD
    A["ALL_CANDIDATE_TASK_CONFIGS"] --> B["FLAN_V0_TASK_CONFIGS"]
    A --> C["COT_TASK_CONFIGS"]
    A --> D["DIALOG_TASK_CONFIGS"]
    A --> E["T0_TASK_CONFIGS"]
    A --> F["NIV2_TASK_CONFIGS"]
    A --> G["COT_II_TASK_CONFIGS"]
    A --> H["DIALOG_II_TASK_CONFIGS"]
```

Sources: [flan/v2/task_configs.py:264-282]()

## 3. Task Registration Process

### 3.1 Zero-Shot Task Registration

The `register_zero_shot_task` function registers a task for zero-shot learning:

```mermaid
flowchart LR
    A["TaskConfig"] --> B["register_zero_shot_task"]
    C["Template Patterns"] --> B
    B --> D["Pattern Formatter"]
    D --> E["SeqIO TaskRegistry.add()"]
    F["Template Metadata"] --> E
    G["Tokenization"] --> E
```

Key steps:
1. For each task configuration, the system creates formatters based on template patterns
2. It adds template metadata to track template types
3. It registers the task with SeqIO using the configured preprocessors and formatters

Sources: [flan/v2/tasks.py:60-80]()

### 3.2 Few-Shot Task Registration Process

Few-shot registration is more complex, as it requires handling exemplars:

```mermaid
flowchart TD
    A["Base Task"] --> B["register_few_shot_version_of_task"]
    C["Number of Shots"] --> B
    D["Max Input Length"] --> B
    E["Template Formatting Options"] --> B
    B --> F["Few-Shot Task"]
    F --> G["SeqIO TaskRegistry"]
```

The few-shot registration process:
1. Starts with a registered base task
2. Specifies the number of shots (examples) to include
3. Adds constraints like maximum input length
4. Provides formatting parameters for the examples
5. Registers the new few-shot task with SeqIO

Sources: [flan/v2/tasks.py:194-217](), [flan/v2/tasks.py:237-261]()

### 3.3 NIv2 Few-Shot Task Registration

Natural Instructions v2 (NIv2) tasks use a special registration process:

```mermaid
flowchart LR
    A["NIv2 TaskConfig"] --> B["register_niv2_few_shot_task"]
    C["NIv2 Exemplar Lookups"] --> B
    D["Few-shot Patterns"] --> B
    B --> E["SeqIO TaskRegistry.add()"]
    F["Template Metadata"] --> E
    G["Exemplar Features"] --> E
    H["Pattern Formatters"] --> E
    I["Tokenization"] --> E
```

The NIv2 few-shot registration:
1. Uses pre-loaded exemplars stored in lookup tables
2. Adds these exemplars as features to each example
3. Applies template patterns and formatters
4. Registers the task with SeqIO

Sources: [flan/v2/tasks.py:84-103](), [flan/v2/tasks.py:300-328]()

## 4. Template Variations

FLAN uses multiple template variations for each task:

### 4.1 Template Categories

```mermaid
flowchart TD
    A["Template Variations"] --> B["Zero-shot\nwith options\n(zs_opt)"]
    A --> C["Zero-shot\nno options\n(zs_noopt)"]
    A --> D["Few-shot\nwith options\n(fs_opt)"]
    A --> E["Few-shot\nno options\n(fs_noopt)"]
```

For each task, FLAN registers multiple versions using different template types:
- Zero-shot with options: Input includes answer choices
- Zero-shot without options: Input does not include answer choices
- Few-shot with options: Input includes examples and answer choices
- Few-shot without options: Input includes examples but no answer choices

Sources: [flan/v2/tasks.py:110-124](), [flan/v2/tasks.py:175-183]()

### 4.2 Template Mixing

FLAN also creates mixed-template variations:

```mermaid
flowchart TD
    T["Task"] --> T1["Single Template\n(template_0, template_1, etc.)"]
    T --> T2["Mixed Templates\n(template_mix)"]
    T --> T3["Multiple Templates\n(template_0to10)"]
    T1 --> V1["Regular Task"]
    T2 --> V2["Mixed Template Task"]
    T3 --> V3["Multiple Template Task"]
    V1 --> FS1["Few-shot Variations"]
    V2 --> FS2["Few-shot Variations"]
    V3 --> FS3["Few-shot Variations"]
```

FLAN creates several template combinations:
1. Single templates (using just one template pattern)
2. Mixed templates (combining multiple templates)
3. Multiple templates (applying several templates to the same task)

Each of these can also have few-shot variations with different numbers of shots.

Sources: [flan/v2/tasks.py:219-235](), [flan/v2/tasks.py:263-298]()

## 5. Non-Deterministic Formatting

For certain tasks, FLAN creates variations with non-deterministic formatting:

### 5.1 Options and Dialog Formatting

```mermaid
flowchart TD
    A["Task with Options/Dialog"] --> B["Create Non-deterministic Copy"]
    B --> C["Replace format_options with\nformat_options_non_deterministic"]
    B --> D["Replace format_dialog with\nformat_dialog_non_deterministic"]
    C --> E["Register Task"]
    D --> E
```

For tasks that include multiple-choice options or dialog formatting, FLAN creates non-deterministic variations:
- Non-deterministic options: Randomizes the format of option strings
- Non-deterministic dialog: Randomizes the format of dialog strings

This helps the model generalize to different formatting styles.

Sources: [flan/v2/tasks.py:134-160](), [flan/v2/task_configs.py:283-290]()

## 6. Task Categories and Families

FLAN organizes tasks into several main families:

### 6.1 Task Family Organization

```mermaid
graph TD
    subgraph "Task Families"
        A["FLAN 2021 (FLAN_V0)"]
        B["Chain-of-Thought (CoT)"]
        C["Dialog Tasks"]
        D["T0/P3 Tasks"]
        E["Natural Instructions v2"]
    end
    
    subgraph "Template Types"
        F["Zero-shot with options"]
        G["Zero-shot without options"]
        H["Few-shot with options"]
        I["Few-shot without options"]
    end
    
    A --> F & G & H & I
    B --> F & H
    C --> F & H
    D --> F & G & H & I
    E --> H
```

Each task family has specific characteristics:
- **FLAN 2021**: Original FLAN tasks covering various formats
- **Chain-of-Thought (CoT)**: Tasks with reasoning traces
- **Dialog Tasks**: Conversational tasks
- **T0/P3 Tasks**: Tasks from the T0 instruction tuning dataset
- **Natural Instructions v2**: Tasks with natural language instructions

Sources: [flan/v2/task_configs.py:39-44](), [flan/v2/tasks.py:166-170](), [flan/v2/tasks.py:300-304]()

## 7. Example Task Registration

Let's examine the registration of a specific task type:

### 7.1 BoolQ Task Registration Flow

```mermaid
flowchart TD
    A["BoolQ TaskConfig"] --> B["Preprocessing with format_options"]
    B --> C["register_zero_shot_task"]
    C --> D["BoolQ_template_0_zero_shot"]
    C --> E["BoolQ_template_0to10_zero_shot"]
    C --> F["BoolQ_template_0to10_no_opt_zero_shot"]
    C --> G["BoolQ_template_0to10_non_deter_opt_zero_shot"]
    D & E & F & G --> H["register_few_shot_version_of_task"]
    H --> I["Few-shot variations\n(one_shot, two_shot, five_shot)"]
    I --> J["SeqIO TaskRegistry"]
```

This example shows:
1. Starting with a BoolQ TaskConfig
2. Creating different zero-shot variations with different templates
3. Creating few-shot versions of these tasks
4. Registering all variations with SeqIO

Sources: [flan/v2/task_configs_v1.py:113-121](), [flan/v2/tasks.py:106-145]()

## 8. NIv2 Exemplar Handling

Natural Instructions v2 tasks require special handling for few-shot examples:

### 8.1 NIv2 Exemplar Lookup System

```mermaid
flowchart TD
    A["NIv2 Few-shot Exemplars"] --> B["Load into Memory"]
    B --> C["Create TF Lookup Tables"]
    C --> D["_niv2_exemplar_inputs_lookup"]
    C --> E["_niv2_exemplar_targets_lookup"]
    D & E --> F["niv2_few_shot_exemplar_lookup_fn"]
    F --> G["Add Exemplars to Examples"]
    G --> H["Apply Template Patterns"]
    H --> I["Register with SeqIO"]
```

The NIv2 exemplar system:
1. Loads all exemplars into memory
2. Creates lookup tables for fast retrieval
3. Adds relevant exemplars to examples during preprocessing
4. Formats them according to the template patterns

Sources: [flan/v2/tasks.py:36-57](), [flan/v2/tasks.py:84-103]()

## 9. Summary

The FLAN task configuration and registration system provides a flexible framework for defining, processing, and evaluating diverse NLP tasks. Key components include:

1. **TaskConfig**: Defines data sources, processing steps, and evaluation metrics
2. **Registration Functions**: Register tasks with different template variations
3. **Template Patterns**: Format inputs and outputs in different ways
4. **Few-Shot Handling**: Add examples to inputs for few-shot learning
5. **Task Families**: Organize tasks by type and origin

This system enables FLAN to create a comprehensive mixture of tasks for instruction tuning, with consistent formatting and evaluation across diverse data sources.

---

# Page: TaskConfig Structure

# TaskConfig Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flan/v2/task_configs.py](flan/v2/task_configs.py)
- [flan/v2/task_configs_v1.py](flan/v2/task_configs_v1.py)

</details>



This document describes the `TaskConfig` structure in the FLAN (Finetuned Language Net) codebase, which defines how datasets are loaded, processed, and evaluated. `TaskConfig` is a core component that enables the systematic creation of diverse instruction tuning tasks. For information about how tasks are registered with SeqIO, see [Task Registration Process](#3.2).

## Overview

`TaskConfig` is a dataclass that encapsulates all the necessary information for defining a task in FLAN. It specifies the data source, preprocessing functions, postprocessing functions, and evaluation metrics for each task. These configurations are used to register tasks with SeqIO, which then handles data loading and preprocessing during training and evaluation.

```mermaid
flowchart LR
    subgraph "TaskConfig Structure"
        DS["Data Source"]
        PP["Preprocessors"]
        PO["Postprocessor"]
        MF["Metric Functions"]
        MS["Multi-Shot Config"]
        SA["Source Args"]
    end
    
    DS --> TC["TaskConfig"]
    PP --> TC
    PO --> TC
    MF --> TC
    MS --> TC
    SA --> TC
    
    TC --> TR["Task Registration"]
    TR --> MX["Mixture Creation"]
    MX --> TRN["Training & Evaluation"]
```

Sources: [flan/v2/task_configs_v1.py:35-44]()

## Class Definition

The `TaskConfig` class is defined as a dataclass with the following fields:

```python
@dataclasses.dataclass
class TaskConfig:
  """Dataclass for FLAN task config."""
  source: seqio.DataSource
  preprocessors: List[Callable[..., tf.data.Dataset]]
  postprocess_fn: Optional[Callable[..., Any]]
  metric_fns: List[seqio.MetricFnCallable]
  num_multi_shots: int = 1
  source_args: Optional[Mapping[str, Any]] = None
```

| Field | Type | Description |
|-------|------|-------------|
| `source` | `seqio.DataSource` | Specifies where to load data from (e.g., TfdsDataSource, TextLineDataSource) |
| `preprocessors` | `List[Callable]` | List of functions that transform the dataset examples |
| `postprocess_fn` | `Optional[Callable]` | Function to post-process model outputs for evaluation |
| `metric_fns` | `List[seqio.MetricFnCallable]` | List of metric functions for evaluating model outputs |
| `num_multi_shots` | `int` | Number of examples to use for few-shot learning (default: 1) |
| `source_args` | `Optional[Mapping]` | Additional arguments passed to the data source |

Sources: [flan/v2/task_configs_v1.py:35-44]()

## TaskConfig in FLAN Architecture

`TaskConfig` plays a crucial role in the FLAN instruction tuning pipeline:

```mermaid
flowchart TD
    Raw["Raw Datasets"] --> |"Define source & splits"| TC["TaskConfig"]
    
    PP["Preprocessors"] --> |"Define transformations"| TC
    PO["Postprocessors"] --> |"Define output handling"| TC
    MF["Metric Functions"] --> |"Define evaluation"| TC
    
    TC --> |"Define tasks"| TR["Task Registration"]
    TR --> |"Register with SeqIO"| ST["SeqIO Tasks"]
    ST --> |"Combine"| MIX["Mixtures"]
    MIX --> |"Train"| MOD["Model"]

    subgraph "Key TaskConfig Collections"
        FLAN["FLAN_V0_TASK_CONFIGS"]
        COT["COT_TASK_CONFIGS"]
        DIAL["DIALOG_TASK_CONFIGS"]
        T0["T0_TASK_CONFIGS"]
        NIV2["NIV2_TASK_CONFIGS"]
    end
    
    FLAN & COT & DIAL & T0 & NIV2 --> TR
```

Sources: [flan/v2/task_configs.py:36-46]()

## Components of TaskConfig

### Data Sources

The `source` field specifies where the data comes from. FLAN primarily uses two types of data sources:

1. **TfdsDataSource**: Loads data from TensorFlow Datasets (TFDS)
2. **TextLineDataSource**: Loads data from text files

Example of a TfdsDataSource:

```python
source=seqio.TfdsDataSource(
    tfds_name="lambada:1.0.0", 
    splits=["train"]
)
```

Example of a TextLineDataSource:

```python
source=seqio.TextLineDataSource(
    {"train": os.path.join(COT_DATA_PATH, f"{dataset_name}_train.tsv")},
    num_input_examples={"train": nlines}
)
```

Sources: [flan/v2/task_configs.py:65-70](), [flan/v2/task_configs.py:91-98]()

### Preprocessors

The `preprocessors` field contains a list of functions that transform the dataset. Common preprocessors in FLAN include:

1. **Task-specific preprocessors**: Transform raw examples into a standardized format
2. **Format preprocessors**: Apply templates to format examples for instruction tuning
3. **Source info preprocessors**: Add metadata about the task source

For example, the preprocessors for the "lambada" task:

```python
preprocessors=[_process_lambada, lambada_prep_fn]
```

Where:
- `_process_lambada`: Extracts the relevant fields from the raw example
- `lambada_prep_fn`: Adds source information to the example

Sources: [flan/v2/task_configs.py:50-60](), [flan/v2/task_configs.py:63-64]()

### Postprocessors

The `postprocess_fn` field specifies how to process model outputs for evaluation. Common postprocessors include:

1. **take_first_word**: Extracts only the first word from the output
2. **take_first_line**: Extracts only the first line from the output
3. **qa**: Post-processes question-answering outputs

For example, the lambada task uses:

```python
postprocess_fn=post.take_first_word
```

Sources: [flan/v2/task_configs.py:68]()

### Metric Functions

The `metric_fns` field specifies functions for evaluating model outputs. Common metrics include:

1. **accuracy**: For classification and multiple-choice tasks
2. **rouge**: For text generation tasks
3. **bleu**: For translation tasks
4. **squad**: For question answering tasks

For example:

```python
metric_fns=[t5_metrics.accuracy]
```

Sources: [flan/v2/task_configs.py:69]()

## TaskConfig Collections

FLAN organizes task configurations into several collections:

| Collection | Description | Example Tasks |
|------------|-------------|--------------|
| `FLAN_V0_TASK_CONFIGS` | Original FLAN tasks | lambada, unified_qa_science_inst |
| `COT_TASK_CONFIGS` | Chain-of-Thought tasks | cot_gsm8k, cot_strategyqa |
| `DIALOG_TASK_CONFIGS` | Dialog tasks | wiki_dialog, qrecc |
| `T0_TASK_CONFIGS` | P3 (T0) tasks | Various T0 tasks |
| `NIV2_TASK_CONFIGS` | Natural Instructions v2 tasks | natural_instructions |
| `COT_II_TASK_CONFIGS` | Input-inverted Chain-of-Thought | cot_input_inversion_gsm8k |
| `DIALOG_II_TASK_CONFIGS` | Input-inverted Dialog | wiki_dialog_input_inversion |

These collections are combined to create the comprehensive `ALL_CANDIDATE_TASK_CONFIGS`.

```mermaid
flowchart TD
    subgraph "Task Config Collections"
        FLAN["FLAN_V0_TASK_CONFIGS"]
        COT["COT_TASK_CONFIGS"]
        DIAL["DIALOG_TASK_CONFIGS"]
        T0["T0_TASK_CONFIGS"]
        NIV2["NIV2_TASK_CONFIGS"]
        COT_II["COT_II_TASK_CONFIGS"]
        DIAL_II["DIALOG_II_TASK_CONFIGS"]
    end
    
    FLAN --> ALL["ALL_CANDIDATE_TASK_CONFIGS"]
    COT --> ALL
    DIAL --> ALL
    T0 --> ALL
    NIV2 --> ALL
    COT_II --> ALL
    DIAL_II --> ALL
    
    ALL --> |"Used for"| MIX["Mixture Creation"]
    
    subgraph "Example Tasks"
        lambada["lambada"]
        cot_gsm8k["cot_gsm8k"]
        wiki_dialog["wiki_dialog"]
        t0_task["t0_multiple_choice"]
        niv2["natural_instructions"]
    end
    
    FLAN --> lambada
    COT --> cot_gsm8k
    DIAL --> wiki_dialog
    T0 --> t0_task
    NIV2 --> niv2
```

Sources: [flan/v2/task_configs.py:264-270](), [flan/v2/task_configs.py:274-282]()

## Creating a TaskConfig Instance

Here's an example of creating a TaskConfig for a Chain-of-Thought (CoT) task:

```python
cot_prep_fn = functools.partial(prep.add_source_info,
    task_name=f"{cot_type}_{dataset_name}", task_source="CoT")
COT_TASK_CONFIGS[f"{cot_type}_{dataset_name}"] = TaskConfig(
    source=seqio.TextLineDataSource(
        {"train": os.path.join(COT_DATA_PATH, f"{dataset_name}_train.tsv")},
        num_input_examples={"train": nlines}),
    preprocessors=[prep.simple_cot_tsv, cot_prep_fn],
    postprocess_fn=None,
    metric_fns=[],
)
```

This example:
1. Creates a partial function `cot_prep_fn` that adds source information
2. Defines a TextLineDataSource for loading CoT data from a TSV file
3. Specifies preprocessors for CoT data
4. Does not specify a postprocessor
5. Does not specify metric functions (as these might be added later)

Sources: [flan/v2/task_configs.py:89-98]()

## Non-Deterministic Tasks

Some task configurations in FLAN are marked as "non-deterministic" if they use certain preprocessors:

```python
NON_DETER_TASK_NAMES = []
for t_name, config in ALL_CANDIDATE_TASK_CONFIGS.items():
  if prep.format_dialog in config.preprocessors or (prep.format_options
                                                  in config.preprocessors):
    # Tasks that have prep.format_dialog and prep.format_options
    # preprocessors will have non-deterministic versions.
    NON_DETER_TASK_NAMES.append(t_name)
```

These tasks use preprocessors that introduce non-deterministic elements (like random ordering of options or dialog formats) and are handled specially during mixture creation.

Sources: [flan/v2/task_configs.py:284-290]()

## Summary

The `TaskConfig` structure is a central component of the FLAN instruction tuning framework that:

1. Defines the data source, preprocessors, postprocessors, and metrics for each task
2. Enables systematic organization of diverse tasks into collections
3. Provides a consistent interface for task registration with SeqIO
4. Supports features like few-shot learning and non-deterministic processing

By abstracting task configuration into a well-defined structure, FLAN enables flexible experimentation with different dataset compositions and processing strategies for instruction tuning of large language models.

Sources: [flan/v2/task_configs_v1.py:15-20](), [flan/v2/task_configs_v1.py:35-44]()

---

# Page: Task Registration Process

# Task Registration Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flan/v2/tasks.py](flan/v2/tasks.py)
- [flan/v2/utils.py](flan/v2/utils.py)

</details>



This document describes the process by which tasks are registered within the FLAN v2 system. Task registration is the critical bridge between task configurations and SeqIO-compatible tasks that can be used for training and evaluation. This page covers the specific mechanisms for registering both zero-shot and few-shot tasks, how templates are applied, and how task variants are created.

For information about task configuration structures, see [TaskConfig Structure](#3.1). For details on the available tasks in the system, see [Available Tasks](#3.3).

## 1. Task Registration Overview

The FLAN v2 system registers tasks with SeqIO to create standardized interfaces for data processing. Task registration takes task configurations defined in `task_configs.py` and registers them with SeqIO's `TaskRegistry` while applying appropriate preprocessors, templates, and formatting options.

```mermaid
flowchart TD
    TaskConfigsFile["task_configs.py<br>Task Definitions"] --> |"Imported by"| TasksFile["tasks.py<br>Registration Logic"]
    TasksFile --> |"register_zero_shot_task()"| ZeroShot["Zero-Shot Tasks"]
    TasksFile --> |"register_niv2_few_shot_task()"| NIv2FewShot["NIv2 Few-Shot Tasks"]
    TasksFile --> |"register_few_shot_version_of_task()"| RegularFewShot["Regular Few-Shot Tasks"]
    
    Templates["templates.py<br>Prompt Templates"] --> TasksFile
    Preprocessors["preprocessors.py<br>Data Transformations"] --> TasksFile
    
    ZeroShot --> |"Added to"| SeqIORegistry["SeqIO TaskRegistry"]
    NIv2FewShot --> |"Added to"| SeqIORegistry
    RegularFewShot --> |"Added to"| SeqIORegistry
    
    subgraph "Task Variants"
        TemplateZero["Template 0"]
        Template0to10["Templates 0-10"]
        TemplateMix["Mixed Templates"]
        WithOptions["With Options"]
        NoOptions["Without Options"]
        NonDeterministic["Non-Deterministic"]
    end
    
    ZeroShot --> TemplateZero & Template0to10 & TemplateMix
    ZeroShot --> WithOptions & NoOptions & NonDeterministic
```

Sources: [flan/v2/tasks.py:15-62](). [flan/v2/tasks.py:106-160]()

## 2. Core Registration Functions

FLAN v2 implements several primary registration functions to handle different types of tasks:

| Function | Purpose | Location |
|----------|---------|----------|
| `register_zero_shot_task()` | Registers standard zero-shot tasks with various template options | [flan/v2/tasks.py:61-80]() |
| `register_niv2_few_shot_task()` | Registers NIv2-specific few-shot tasks with exemplar lookup | [flan/v2/tasks.py:84-103]() |
| `register_few_shot_version_of_task()` | Creates few-shot versions of existing tasks (imported from `few_shot.py`) | N/A (imported) |

Each task is registered with different variants of templates and formatting options, creating a rich set of task variations for instruction tuning.

Sources: [flan/v2/tasks.py:61-103]()

## 3. Zero-Shot Task Registration

Zero-shot tasks are registered using the `register_zero_shot_task()` function, which takes a task name, configuration, and templates as input.

```mermaid
flowchart LR
    Config["TaskConfig"] --> |"Source + Preprocessors"| Register["register_zero_shot_task()"]
    Patterns["Template Patterns"] --> Register
    TemplateType["Template Type<br>(zs_opt, zs_noopt)"] --> Register
    
    Register --> |"Single Template"| SingleFormat["get_formatter()"]
    Register --> |"Multiple Templates"| BatchFormat["get_batch_formatter()"]
    
    SingleFormat & BatchFormat --> AddMetadata["add_template_info()"]
    
    AddMetadata --> |"For Each Output Feature Set"| TaskReg["seqio.TaskRegistry.add()"]
    
    TaskReg --> |"Multiple Versions"| TaskVar["Task Variants:<br>template_0_zero_shot<br>template_0to10_zero_shot<br>template_0to10_no_opt_zero_shot<br>template_0to10_non_deter_opt_zero_shot"]
```

The task registration process for zero-shot tasks:

1. Takes a task configuration from `task_configs.py`
2. Applies templates from `templates.py`
3. Creates a formatter based on the template patterns
4. Adds template metadata
5. Registers tasks with SeqIO for each output feature set
6. Creates multiple variants with different template options

Sources: [flan/v2/tasks.py:61-80](), [flan/v2/tasks.py:106-160]()

## 4. Few-Shot Task Registration

Few-shot task registration comes in two forms:

1. **Regular Few-Shot Tasks**: Created from existing zero-shot tasks
2. **NIv2 Few-Shot Tasks**: Use Natural Instructions v2 exemplars

### 4.1 Regular Few-Shot Task Registration

Regular few-shot tasks are registered by first creating a zero-shot base task, then creating few-shot versions with different numbers of shots:

```mermaid
flowchart TD
    BaseTask["Base Task Registration"] --> |"register_few_shot_version_of_task()"| FewShot["Few-Shot Task"]
    
    subgraph "Shot Configurations"
        FiveShot["ShotConfig.FIVE (5 shots)"]
        TwoShot["ShotConfig.TWO (2 shots)"]
        OneShot["ShotConfig.ONE (1 shot)"]
        XShot["X-Shot (variable)"]
    end
    
    FewShot --> FiveShot & TwoShot & OneShot & XShot
    
    subgraph "Task Naming"
        T0["template_0_five_shot"]
        T1["template_1_two_shot"]
        T2["template_2_one_shot"]
        TMix["template_mix_five_shot"]
        TAll["template_0to10_x_shot"]
    end
    
    FiveShot --> T0 & TMix
    TwoShot --> T1
    OneShot --> T2
    XShot --> TAll
```

Sources: [flan/v2/tasks.py:170-298]()

### 4.2 NIv2 Few-Shot Task Registration

For Natural Instructions v2 tasks, few-shot examples are loaded from stored exemplars:

```mermaid
flowchart LR
    NIv2Data["NIv2 Exemplar Data<br>(Loaded at Startup)"] --> |"Stored in"| Lookup["_niv2_exemplar_inputs_lookup<br>_niv2_exemplar_targets_lookup"]
    
    TaskName["Task Name"] --> |"register_niv2_few_shot_task()"| NIv2Task["NIv2 Few-Shot Task"]
    Patterns["Few-Shot Patterns"] --> NIv2Task
    TemplateType["Template Type<br>(fs_opt, fs_noopt)"] --> NIv2Task
    
    NIv2Task --> AddExemplarFn["add_exemplar_features_fn"]
    Lookup --> AddExemplarFn
    
    AddExemplarFn --> |"Added to preprocessors"| TaskReg["seqio.TaskRegistry.add()"]
    
    TaskReg --> FewShotVariants["NIv2 Few-Shot Variants:<br>template_mix_five_shot<br>template_0to10_x_shot"]
```

The NIv2 few-shot registration process:
1. Loads exemplars from stored JSON files (done at startup)
2. Creates TensorFlow lookup tables for inputs and targets
3. Uses `register_niv2_few_shot_task()` to register tasks
4. Adds exemplar lookup functionality to preprocessors
5. Registers task variants with SeqIO

Sources: [flan/v2/tasks.py:36-57](), [flan/v2/tasks.py:84-103](), [flan/v2/tasks.py:300-328]()

## 5. Template Variations

Each task is registered with multiple template variations to provide diverse instruction formats:

| Template Type | Description | Naming Pattern |
|---------------|-------------|----------------|
| `zs_opt` | Zero-shot with answer options | `*_template_0_zero_shot`, `*_template_0to10_zero_shot` |
| `zs_noopt` | Zero-shot without answer options | `*_template_0to10_no_opt_zero_shot` |
| `fs_opt` | Few-shot with answer options | `*_template_0_five_shot`, `*_template_mix_five_shot` |
| `fs_noopt` | Few-shot without answer options | `*_template_0_no_opt_five_shot` |
| Non-deterministic | Random format options | `*_template_0to10_non_deter_opt_zero_shot` |

```mermaid
flowchart TD
    TaskConfig["Task Configuration"] --> |"t_name_to_flan_pattern_name()"| PatternName["FLAN Pattern Name"]
    
    PatternName --> |"templates.PATTERNS"| WithOptions["With Options<br>Templates"]
    PatternName --> |"templates.PATTERNS_NO_OPTIONS"| NoOptions["No Options<br>Templates"]
    PatternName --> |"templates.FEWSHOT_PATTERNS"| FewShot["Few-Shot<br>Templates"]
    PatternName --> |"templates.FEWSHOT_PATTERNS_NO_OPTIONS"| FewShotNoOpt["Few-Shot<br>No Options<br>Templates"]
    PatternName --> |"templates.INLINE_FS_PATTERNS"| InlineFS["Inline Few-Shot<br>Templates"]
    
    subgraph "Template Specializations"
        NonDeterOpt["Non-Deterministic<br>format_options_non_deterministic"]
        NonDeterDialog["Non-Deterministic<br>format_dialog_non_deterministic"]
    end
    
    WithOptions --> NonDeterOpt
    WithOptions --> NonDeterDialog
```

For each task, multiple variations are created by combining:
1. Different template sets (template_0, template_0to10, template_mix)
2. Different shot configurations (zero-shot, one-shot, two-shot, five-shot, x-shot)
3. Different option formats (with options, without options, non-deterministic)

Sources: [flan/v2/tasks.py:106-160](), [flan/v2/utils.py:319-355]()

## 6. Registration Process Flow

The full task registration process follows this sequence:

```mermaid
sequenceDiagram
    participant TC as task_configs.py
    participant Tasks as tasks.py
    participant Templates as templates.py
    participant Utils as utils.py
    participant SeqIO as SeqIO.TaskRegistry
    
    TC->>Tasks: Import ALL_CANDIDATE_TASK_CONFIGS
    Tasks->>Tasks: Load NIv2 few-shot exemplars
    
    loop For each task config
        Tasks->>Utils: t_name_to_flan_pattern_name(t_name)
        Utils-->>Tasks: Returns flan_pattern_name
        Tasks->>Templates: Get PATTERNS[flan_pattern_name]
        Templates-->>Tasks: Returns template patterns
        
        Tasks->>Tasks: Register zero-shot with options
        Tasks->>SeqIO: TaskRegistry.add(t_name_template_0_zero_shot)
        Tasks->>SeqIO: TaskRegistry.add(t_name_template_0to10_zero_shot)
        
        Tasks->>Templates: Get PATTERNS_NO_OPTIONS[flan_pattern_name]
        Templates-->>Tasks: Returns no-options patterns
        Tasks->>SeqIO: TaskRegistry.add(t_name_template_0to10_no_opt_zero_shot)
        
        alt Task has format_options or format_dialog
            Tasks->>Tasks: Create non-deterministic variant
            Tasks->>SeqIO: TaskRegistry.add(t_name_non_deter_opt_zero_shot)
        end
    end
    
    loop For each non-NIv2 task
        Tasks->>Tasks: Register few-shot variants
        Tasks->>SeqIO: TaskRegistry.add(t_name_template_*_*_shot)
    end
    
    loop For each NIv2 task
        Tasks->>Tasks: Register NIv2 few-shot variants
        Tasks->>SeqIO: TaskRegistry.add(t_name_template_mix_five_shot)
        Tasks->>SeqIO: TaskRegistry.add(t_name_template_0to10_x_shot)
    end
```

Sources: [flan/v2/tasks.py:106-328]()

## 7. Example Task Registration

Here's a concrete example of how a task traverses the registration process:

| Step | Example | Code Reference |
|------|---------|----------------|
| 1. Task Configuration | `task_configs.ALL_CANDIDATE_TASK_CONFIGS["arc_challenge"]` | [flan/v2/tasks.py:106]() |
| 2. Get Pattern Name | `flan_pattern_name = "arc"` | [flan/v2/utils.py:334-335]() |
| 3. Get Templates | `patterns_list = templates.PATTERNS["arc"]` | [flan/v2/tasks.py:108]() |
| 4. Register Zero-Shot | `"arc_challenge_template_0_zero_shot"` | [flan/v2/tasks.py:112]() |
| 5. Register with All Templates | `"arc_challenge_template_0to10_zero_shot"` | [flan/v2/tasks.py:116]() |
| 6. Register No-Options | `"arc_challenge_template_0to10_no_opt_zero_shot"` | [flan/v2/tasks.py:122]() |
| 7. Register Non-Deterministic | `"arc_challenge_template_0to10_non_deter_opt_zero_shot"` | [flan/v2/tasks.py:143]() |
| 8. Register Few-Shot | `"arc_challenge_template_0_five_shot"` | [flan/v2/tasks.py:211]() |
| 9. Register Few-Shot with Mix | `"arc_challenge_template_mix_five_shot"` | [flan/v2/tasks.py:249]() |
| 10. Register X-Shot | `"arc_challenge_template_0to10_x_shot"` | [flan/v2/tasks.py:289]() |

Sources: [flan/v2/tasks.py:106-298](), [flan/v2/utils.py:319-355]()

## 8. Special Task Types

The FLAN v2 system handles several special task types differently:

### 8.1 NIv2 Tasks

NIv2 tasks use a specialized few-shot registration process with stored exemplars that are loaded at system startup. These exemplars are stored in lookup tables and accessed during preprocessing.

Sources: [flan/v2/tasks.py:36-57](), [flan/v2/tasks.py:300-328]()

### 8.2 Tasks with Options

Tasks that include multiple-choice options use special preprocessors (`format_options` and `format_options_non_deterministic`) to handle formatting of the options in different ways.

Sources: [flan/v2/tasks.py:134-144]()

### 8.3 Dialog Tasks

Dialog tasks have specialized preprocessors (`format_dialog` and `format_dialog_non_deterministic`) for formatting multi-turn conversations.

Sources: [flan/v2/tasks.py:150-160]()

---

# Page: Available Tasks

# Available Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flan/v2/task_configs.py](flan/v2/task_configs.py)
- [flan/v2/task_configs_v1.py](flan/v2/task_configs_v1.py)
- [flan/v2/tasks.py](flan/v2/tasks.py)

</details>



This page provides a comprehensive overview of the tasks available in the FLAN v2 instruction tuning framework. FLAN (Finetuned Language Net) contains a diverse collection of NLP tasks that are used to create instruction tuning mixtures for language models. For information about how these tasks are registered with SeqIO, see [Task Registration Process](#3.2).

## Task Organization

Tasks in FLAN v2 are organized into several major families, each comprising related datasets formatted with consistent templates. The FLAN v2 system combines these task families into sub-mixtures which are then mixed together according to specified ratios.

### Task Taxonomy

```mermaid
flowchart TD
    subgraph "ALL_CANDIDATE_TASK_CONFIGS"
        FLANV0["FLAN_V0_TASK_CONFIGS\n(Original FLAN/FLAN 2021)"]
        COT["COT_TASK_CONFIGS\n(Chain-of-Thought)"]
        DIALOG["DIALOG_TASK_CONFIGS\n(Dialog Tasks)"]
        T0["T0_TASK_CONFIGS\n(T0/P3)"]
        NIV2["NIV2_TASK_CONFIGS\n(Natural Instructions v2)"]
        COTII["COT_II_TASK_CONFIGS\n(CoT with Input Inversion)"]
        DIALOGII["DIALOG_II_TASK_CONFIGS\n(Dialog with Input Inversion)"]
    end
    
    subgraph "Template Variants"
        ZSOPT["Zero-shot with Options"]
        ZSNOOPT["Zero-shot without Options"]
        FSOPT["Few-shot with Options"]
        FSNOOPT["Few-shot without Options"]
    end
    
    FLANV0 --> ZSOPT & ZSNOOPT & FSOPT & FSNOOPT
    COT --> ZSOPT & FSOPT
    DIALOG --> ZSOPT & FSOPT
    T0 --> ZSOPT & ZSNOOPT & FSOPT & FSNOOPT
    NIV2 --> ZSOPT & FSOPT
    COTII --> ZSOPT & FSOPT
    DIALOGII --> ZSOPT & FSOPT
```

Sources: [flan/v2/task_configs.py:264-282](). [flan/v2/tasks.py:106-160]()

## Task Families

FLAN v2 organizes tasks into five primary families, each with distinct characteristics and sources.

### 1. FLAN 2021 (Original FLAN)

These tasks come from the original FLAN paper and include a wide range of standard NLP benchmarks.

| Category | Example Tasks |
|----------|--------------|
| Classification | BoolQ, RTE, WiC, COPA, CB, CoLA, SST2, MNLI |
| Multiple Choice QA | PIQA, HellaSwag, OpenBookQA, ARC |
| Question Answering | SQuAD, TriviaQA, Natural Questions |
| Summarization | CNN/DailyMail, XSum, SAMSum |
| Translation | WMT, ParaCrawl |
| Text Generation | CommonGen, E2E NLG, WebNLG |
| Other | TrueCase, FixPunct, WordSegment |

Sources: [flan/v2/task_configs_v1.py:113-1394](). [flan/v2/task_configs.py:40-40]()

### 2. Chain-of-Thought (CoT)

These tasks include reasoning datasets with step-by-step solutions.

| Dataset | Type | Examples | Description |
|---------|------|----------|-------------|
| gsm8k | cot | 7473 | Grade school math problems |
| strategyqa | cot | 2061 | Strategy questions requiring reasoning |
| creak | cot | 6915 | Commonsense reasoning |
| qasc | cot | 1084 | Multi-hop reasoning on science facts |
| esnli | cot | 36174 | Explanations for natural language inference |
| ecqa | cot | 7112 | Explanatory commonsense QA |
| sensemaking | cot | 6070 | Commonsense reasoning tasks |
| aqua | stream | 2728 | Algebraic word problems |
| qed | stream | 5154 | Explanatory question answering |

Sources: [flan/v2/task_configs.py:73-104]()

### 3. Dialog Tasks

Conversational datasets that involve multi-turn interactions.

| Dataset | Description |
|---------|-------------|
| wiki_dialog | Conversations derived from Wikipedia |
| qrecc | Question-based conversations with answers |

Sources: [flan/v2/task_configs.py:125-157]()

### 4. T0/P3 Training Tasks

Tasks from the T0 (previously P3) paper, which include a variety of prompt-based tasks.

```mermaid
flowchart TD
    T0["T0/P3 Tasks"] --> MCQ["Multiple Choice"]
    T0 --> QA["Question Answering"]
    
    MCQ --> |"With Separate Options"| MCQ1["Format options applied"]
    MCQ --> |"Hard-coded Options"| MCQ2["No options formatting"]
    
    QA --> |"Single Word"| QA1["Take first word postprocessing"]
    QA --> |"Multiple Words"| QA2["Take first line postprocessing"]
```

Sources: [flan/v2/task_configs.py:159-195]()

### 5. Natural Instructions v2 (NIv2)

Tasks from the Natural Instructions v2 dataset, which provides a unified framework for diverse NLP tasks with instructions.

```mermaid
flowchart TD
    NIV2["Natural Instructions v2"] --> MetaData["Task Metadata Lookup"]
    NIV2 --> TaskData["Task Examples"]
    NIV2 --> ExemplarData["Few-shot Exemplars"]
    
    MetaData --> |"Contains"| Definitions["Task Definitions"]
    MetaData --> |"Contains"| PosExamples["Positive Examples"]
    
    ExemplarData --> |"Stored in"| NIV2FS["niv2_few_shot_data directory"]
    
    TaskData --> |"Filtered"| NoMMLL["Remove MMLU Tasks"]
```

Sources: [flan/v2/task_configs.py:197-260](). [flan/v2/tasks.py:36-57]()

## Task Registration and Variants

FLAN v2 registers each task with multiple variants, creating a rich set of task configurations to use during instruction tuning.

### Task Registration Process

```mermaid
flowchart TD
    TaskConfig["Task Configuration"] --> |"For each task"| RegZS["Register Zero-Shot Variants"]
    TaskConfig --> |"For NIv2 tasks"| RegNIFS["Register NIv2 Few-Shot Variants"]
    TaskConfig --> |"For non-NIv2 tasks"| RegFS["Register Few-Shot Variants"]
    
    RegZS --> |"Template 0"| ZS0["Single template zero-shot"]
    RegZS --> |"Templates 0-10"| ZS0to10["Multiple templates zero-shot"]
    RegZS --> |"No options templates"| ZSNoOpt["Zero-shot without options"]
    RegZS --> |"For applicable tasks"| ZSNonDet["Non-deterministic options/dialog"]
    
    RegFS --> |"Template 0"| FS5["Five-shot"]
    RegFS --> |"Template 1"| FS2["Two-shot"]
    RegFS --> |"Template 2"| FS1["One-shot"]
    RegFS --> |"Mixed templates"| FSMix["Five-shot mixed templates"]
    RegFS --> |"Templates 0-10"| FSX["X-shot with variable shots"]
    
    RegNIFS --> |"Mixed templates"| NIFS["Five-shot with exemplars"]
    RegNIFS --> |"Templates 0-10"| NIFSVar["X-shot with exemplars"]
```

Sources: [flan/v2/tasks.py:60-162](). [flan/v2/tasks.py:166-329]()

### Task Variants

Each task is registered with multiple variants, creating a rich set of configurations:

| Variant Type | Pattern | Example Task Name |
|--------------|---------|------------------|
| Zero-shot single template | `{task_name}_template_0_zero_shot` | `bool_q_template_0_zero_shot` |
| Zero-shot multiple templates | `{task_name}_template_0to10_zero_shot` | `rte_template_0to10_zero_shot` |
| Zero-shot no options | `{task_name}_template_0to10_no_opt_zero_shot` | `wic_template_0to10_no_opt_zero_shot` |
| Non-deterministic options | `{task_name}_template_0to10_non_deter_opt_zero_shot` | `mnli_template_0to10_non_deter_opt_zero_shot` |
| Five-shot | `{task_name}_template_0_five_shot` | `cosmos_qa_template_0_five_shot` |
| Two-shot | `{task_name}_template_1_two_shot` | `copa_template_1_two_shot` |
| One-shot | `{task_name}_template_2_one_shot` | `winogrande_template_2_one_shot` |
| Mixed template five-shot | `{task_name}_template_mix_five_shot` | `squad_v1_template_mix_five_shot` |
| X-shot variable | `{task_name}_template_0to10_x_shot` | `trivia_qa_template_0to10_x_shot` |
| NIv2 five-shot | `{task_name}_template_mix_five_shot` | `tfds_natural_instructions_template_mix_five_shot` |
| NIv2 x-shot | `{task_name}_template_0to10_x_shot` | `tfds_natural_instructions_template_0to10_x_shot` |

Sources: [flan/v2/tasks.py:106-162](). [flan/v2/tasks.py:193-255](). [flan/v2/tasks.py:312-328]()

## Task Configuration Structure

Each task in FLAN v2 is defined using a `TaskConfig` object that specifies its data source, preprocessing functions, postprocessing function, and evaluation metrics.

```mermaid
classDiagram
    class TaskConfig {
      +DataSource source
      +List[Callable] preprocessors
      +Callable postprocess_fn
      +List[Callable] metric_fns
      +int num_multi_shots
      +Dict source_args
    }
    
    TaskConfig -- DataSource : uses
    TaskConfig -- Preprocessor : applies
    TaskConfig -- Postprocessor : applies
    TaskConfig -- MetricFn : evaluates with
    
    class DataSource {
      +load_dataset()
    }
    
    class Preprocessor {
      +process(dataset)
    }
    
    class Postprocessor {
      +process(output, example)
    }
    
    class MetricFn {
      +compute(targets, predictions)
    }
```

Sources: [flan/v2/task_configs_v1.py:35-45]()

## Task Statistics and Coverage

The FLAN v2 system includes a diverse set of tasks across multiple domains and task types:

| Task Family | Number of Tasks | Notable Characteristics |
|-------------|----------------|------------------------|
| FLAN 2021 | 60+ | Diverse NLP tasks from standard benchmarks |
| Chain-of-Thought | 9 | Reasoning tasks with step-by-step explanations |
| Dialog | 2 | Multi-turn conversational tasks |
| T0/P3 | 100+ | Prompt-based tasks from the T0 collection |
| Natural Instructions v2 | 1 (containing many subtasks) | Diverse tasks with natural language instructions |

The total number of task variants (including different shots and template configurations) exceeds 1,000, providing a rich foundation for instruction tuning.

Sources: [flan/v2/task_configs.py:264-282]()

## Task Examples and Formats

Each task is processed with various templates that format the input in different ways. Here are examples of how the same task data is formatted with different templates:

### Classification Example (BoolQ)

```
# Zero-shot with options
Question: {question}
Passage: {text}
Options:
- yes
- no
Answer:

# Zero-shot without options
Question: {question}
Passage: {text}
Answer:

# Few-shot with options
Question: Is a plant-based diet healthy?
Passage: Plant-based diets have been shown to reduce the risk of heart disease and certain cancers.
Options:
- yes
- no
Answer: yes

Question: {question}
Passage: {text}
Options:
- yes
- no
Answer:
```

### Question Answering Example (SQuAD)

```
# Zero-shot format
Context: {context}
Question: {question}
Answer:

# Few-shot format
Context: The Norman conquest of England was the 11th-century invasion of England by William the Conqueror.
Question: When did the Norman conquest of England take place?
Answer: 11th-century

Context: {context}
Question: {question}
Answer:
```

Sources: [flan/v2/tasks.py:60-162]()

## Integrating Custom Tasks

To add new tasks to FLAN v2, users need to:

1. Create a `TaskConfig` object defining the data source and processing functions
2. Register the task with various templates and configurations
3. Add the task to the appropriate task family dictionary (e.g., `FLAN_V0_TASK_CONFIGS`)
4. Update `ALL_CANDIDATE_TASK_CONFIGS` to include the new task

Custom tasks will then be available for use in mixtures and can be configured with the same template variations as existing tasks.

Sources: [flan/v2/task_configs.py:264-290]()

---

# Page: Data Preprocessing

# Data Preprocessing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flan/v2/preprocessors.py](flan/v2/preprocessors.py)
- [flan/v2/utils.py](flan/v2/utils.py)

</details>



## Purpose and Scope

This page documents the data preprocessing pipeline in the FLAN system. Data preprocessing is the critical bridge between raw datasets and model-ready training examples, responsible for transforming diverse data formats into consistent, properly formatted instruction-response pairs for instruction tuning. For information about task configuration that determines which preprocessors are applied to which data sources, see [Task Configuration and Registration](#3).

The FLAN preprocessing system supports a wide range of task types (multiple-choice, open-ended, dialog) and instruction formats (zero-shot, few-shot, with/without options) through a flexible composition of preprocessors.

## Preprocessing Pipeline Overview

The FLAN preprocessing pipeline transforms raw examples through several sequential stages before they become ready for model training:

```mermaid
flowchart LR
    Raw["Raw Examples"] --> BasicProc["Basic Preprocessing"]
    BasicProc --> TaskProc["Task-specific Processing"]
    TaskProc --> Formatting["Template Application"]
    Formatting --> Tokenize["Tokenization"]
    Tokenize --> Ready["Model-Ready Data"]
    
    subgraph "Few-Shot Processing"
        FewData["Few-shot Examples"] --> GetTokens["Count Tokens"]
        GetTokens --> PruneTemp["Prune by Template"]
        PruneTemp --> PruneLen["Prune by Length"]
        PruneLen --> FilterZS["Filter Zero-shot"]
        FilterZS --> FSReady["Few-shot Ready Data"]
    end
    
    TaskProc --> FewData
    FSReady --> Formatting
```

Sources: [flan/v2/preprocessors.py:513-569]()

The pipeline involves:

1. **Basic Preprocessing**: Handles common tasks like text normalization, cleaning, and formatting
2. **Task-specific Processing**: Applies specialized processing for different task types
3. **Template Application**: Applies prompt templates to format data as instructions
4. **Tokenization**: Converts text into tokens for model input
5. **Few-Shot Processing**: For few-shot tasks, handles example selection and pruning

## Preprocessor Types

FLAN provides various preprocessors to handle different data transformation needs:

```mermaid
classDiagram
    class BasicPreprocessors {
        tokenize()
        format_from_feature_dictionary()
        reformat_passthrough()
        concatenate()
        negate()
    }
    
    class TemplatePreprocessors {
        get_formatter()
        get_batch_formatter()
        batch_apply_template()
        reformat_batched_example()
    }
    
    class TaskSpecificPreprocessors {
        format_options()
        format_options_non_deterministic()
        format_dialog()
        format_dialog_non_deterministic()
        rank_classification_from_options()
    }
    
    class FewShotPreprocessors {
        get_fewshot_num_tokens()
        prune_fewshot_examples_by_template_idx()
        prune_fewshot_examples_by_length()
        filter_zero_shot_in_few_shot()
    }
    
    class UtilityPreprocessors {
        add_template_info()
        add_source_info()
        remove_trailing_spaces()
        shuffle_dataset()
        filter_non_strings()
        filter_long_strings()
    }
    
    BasicPreprocessors <|-- TemplatePreprocessors
    BasicPreprocessors <|-- TaskSpecificPreprocessors
    BasicPreprocessors <|-- FewShotPreprocessors
    BasicPreprocessors <|-- UtilityPreprocessors
```

Sources: [flan/v2/preprocessors.py:27-156](), [flan/v2/preprocessors.py:226-236](), [flan/v2/preprocessors.py:317-492]()

### Basic Preprocessors

The fundamental preprocessing functions include:

- **Tokenization**: Converts text strings into token IDs using a specific vocabulary
  - `tokenize`: Basic tokenization using the specified vocabulary
  - `FLAN_TOKENIZE` and `FLAN_TOKENIZE_LM`: Standard tokenization pipelines

- **Text Manipulation**:
  - `format_from_feature_dictionary`: Formats strings using template patterns
  - `concatenate`: Combines multiple fields into one
  - `negate`: Negates numeric fields (used for masking)

Sources: [flan/v2/preprocessors.py:35-59](), [flan/v2/preprocessors.py:62-154](), [flan/v2/preprocessors.py:196-214]()

### Template Application Preprocessors

These preprocessors manage the application of templates to examples:

```mermaid
flowchart TD
    subgraph "Template Application Process"
        Raw["Raw Example"] --> Remove["Remove Unbatchable Features"]
        Remove --> Batch["Batch Examples"]
        Batch --> Apply["Apply Templates"]
        Apply --> Unbatch["Unbatch Examples"]
        Unbatch --> Merge["Merge Back Unbatchable Features"]
        Merge --> Final["Final Formatted Example"]
    end
```

- **Template Formatters**:
  - `get_formatter`: Creates simple template formatters
  - `get_batch_formatter`: Creates formatters for handling multiple templates

- **Batch Processing**:
  - `batch_apply_template`: Efficiently applies templates to batches
  - `reformat_batched_example`: Formats batched examples with templates
  - `example_batch_to_list` and `example_list_to_batch`: Convert between batch and list formats

Sources: [flan/v2/preprocessors.py:226-393]()

## Task-Specific Preprocessors

FLAN provides specialized preprocessors for different task types:

### Multiple-Choice Processing

```mermaid
flowchart LR
    Ex["Example with Options"] --> Format["format_options/format_options_non_deterministic"]
    Format --> Formatted["Formatted Options with Prompts"]
    Formatted --> Eval["rank_classification_from_options (for evaluation)"]
    Eval --> RCEx["Rank Classification Example"]
```

Multiple-choice processing involves:

- `format_options`: Deterministically formats options
- `format_options_non_deterministic`: Formats options with random variations
- `rank_classification_from_options`: Prepares examples for rank-based classification evaluation

The system supports a variety of multiple-choice formats with configurable option formatting:

| Format Type | Example |
|-------------|---------|
| Letter format | (A) option1 (B) option2 |
| Numbered format | 1. option1 2. option2 |
| Bullet format | • option1 • option2 |

Sources: [flan/v2/preprocessors.py:157-177](), [flan/v2/preprocessors.py:395-447](), [flan/v2/preprocessors.py:588-658]()

### Dialog Processing

```mermaid
flowchart LR
    Ex["Example with Dialog"] --> Format["format_dialog/format_dialog_non_deterministic"]
    Format --> Formatted["Formatted Dialog with Speaker Attribution"]
```

Dialog processing functions:

- `format_dialog`: Deterministically formats dialog turns
- `format_dialog_non_deterministic`: Formats dialog with random variations in speaker attribution

Dialog formatting supports various speaker attribution styles:

| Format Type | Example |
|-------------|---------|
| Person style | Person 1: ... Person 2: ... |
| Agent style | User: ... Assistant: ... |
| Custom style | Speaker A: ... Speaker B: ... |

Sources: [flan/v2/preprocessors.py:663-726](), [flan/v2/preprocessors.py:1189-1311]()

## Few-Shot Learning Support

FLAN provides robust support for few-shot learning through specialized preprocessors:

```mermaid
flowchart TD
    Examples["Few-shot Examples"] --> Count["get_fewshot_num_tokens()"]
    Count --> PruneTemp["prune_fewshot_examples_by_template_idx()"]
    PruneTemp --> PruneLen["prune_fewshot_examples_by_length()"]
    PruneLen --> Filter["filter_zero_shot_in_few_shot()"]
    Filter --> Ready["Few-shot Ready Examples"]
```

Key few-shot preprocessors:

- `get_fewshot_num_tokens`: Counts tokens in few-shot examples to manage context length
- `prune_fewshot_examples_by_template_idx`: Ensures exemplars match the same template as the input
- `prune_fewshot_examples_by_length`: Removes excessive exemplars to fit within input length limits
- `filter_zero_shot_in_few_shot`: Filters out cases with no exemplars
- `niv2_few_shot_exemplar_lookup_fn`: Looks up exemplars from NIv2 dataset for few-shot tasks

Sources: [flan/v2/preprocessors.py:513-569](), [flan/v2/preprocessors.py:1489-1512]()

## Utility Preprocessors

FLAN includes various utility preprocessors for common data manipulation needs:

- **Metadata Addition**:
  - `add_template_info`: Adds template type metadata
  - `add_source_info`: Adds source and dataset metadata
  
- **Text Cleaning**:
  - `remove_trailing_spaces`: Trims whitespace and newlines
  - `remove_trailing_spaces_escape_newlines`: Removes trailing spaces while preserving newlines
  
- **Data Filtering**:
  - `filter_non_strings`: Removes examples with empty fields
  - `filter_long_strings`: Filters examples with excessively long fields
  
- **Dataset Manipulation**:
  - `shuffle_dataset`: Randomly shuffles dataset
  - `strip_field`: Removes whitespace from specified fields

Sources: [flan/v2/preprocessors.py:451-464](), [flan/v2/preprocessors.py:467-510](), [flan/v2/preprocessors.py:1546-1586]()

## Task-Specific Data Processors

FLAN includes specialized preprocessors for common datasets and benchmarks:

```mermaid
flowchart LR
    TFDS["TFDS Sources"] --> TaskPrep["Task-Specific Preprocessors"]
    TaskPrep --> Formatted["Formatted Examples"]
    
    subgraph "Task-Specific Preprocessors"
        QA["trivia_qa(), nq_open(), tydiqa()"]
        MC["boolq(), rte(), arc(), anli(), hellaswag()"]
        Dialog["wiki_dialog(), task_master(), qrecc()"]
        COT["simple_cot_tsv()"]
        Code["drrepair(), dmcc()"]
    end
```

Examples include:

- **Question Answering**: `trivia_qa`, `nq_open`, `tydiqa`
- **Multiple Choice**: `boolq`, `rte`, `arc`, `anli`, `hellaswag`
- **Dialog**: `wiki_dialog`, `task_master`, `qrecc`
- **Chain-of-Thought**: `simple_cot_tsv`, `strip_the_answer_is_in_cot`
- **Code**: `drrepair`, `dmcc`

Each preprocessor handles dataset-specific quirks to convert them into a consistent format appropriate for instruction tuning.

Sources: [flan/v2/preprocessors.py:780-1485]()

## Integration with Task Registration

The preprocessors are integrated into the task registration system through task configurations. Each task configuration specifies a sequence of preprocessors to be applied to the data:

```mermaid
flowchart LR
    Data["Data Source"] --> TaskConfig["Task Configuration"]
    TaskConfig --> TaskReg["Task Registration"]
    
    subgraph "Task Configuration"
        Source["Source Definition"]
        Preprocessors["Preprocessor Sequence"]
        Metrics["Metric Functions"]
    end
    
    Preprocessors --> P1["Basic Preprocessors"]
    Preprocessors --> P2["Task-Specific Preprocessors"]
    Preprocessors --> P3["Template Formatters"]
    Preprocessors --> P4["Tokenization"]
```

Preprocessors are typically composed in a pipeline, with each preprocessor taking the output of the previous one and producing input for the next one.

Sources: [flan/v2/utils.py:252-316]()

## Template Variations and Few-Shot Learning

FLAN supports various template variations for instruction tuning:

| Template Type | Description | Example |
|---------------|-------------|---------|
| Zero-shot with options | Presents options with the question | "Answer this question: [Question]? Options: A. [Option A], B. [Option B]" |
| Zero-shot without options | No options presented | "Answer this question: [Question]?" |
| Few-shot with options | Provides examples before question with options | "Example 1: [Q1] Options: [Options] Answer: [A1] Now answer: [Q] Options: [Options]" |
| Few-shot without options | Examples without options | "Example 1: [Q1] Answer: [A1] Now answer: [Q]" |

These template variations are achieved through the combination of various preprocessors and template functions.

Sources: [flan/v2/preprocessors.py:237-316]()

## Conclusion

The FLAN data preprocessing system provides a flexible and powerful framework for transforming diverse datasets into a consistent format for instruction tuning. Through a combination of basic preprocessors, template formatters, and task-specific processors, FLAN supports a wide range of instruction formats and task types, enabling effective instruction tuning of large language models.

---

# Page: Preprocessor Types

# Preprocessor Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flan/v2/preprocessors.py](flan/v2/preprocessors.py)

</details>



## Purpose and Scope

This document details the various preprocessor types available in the FLAN instruction tuning framework and explains their functionality. Preprocessors are essential components that transform raw input data into formats suitable for model training and evaluation. They handle tasks such as tokenization, formatting with templates, dialog structuring, and specialized processing for specific dataset types.

For information about how templates are defined and used with these preprocessors, see [Template-Based Formatting](#4.2).

Sources: [flan/v2/preprocessors.py:15-16]()

## Preprocessor Categories Overview

FLAN's preprocessors can be categorized into several functional groups:

```mermaid
flowchart TD
    Raw["Raw Examples"] --> Preproc["Preprocessors"]
    Preproc --> Ready["Model-Ready Data"]
    
    subgraph "Preprocessor Categories"
        Basic["Basic Data Manipulation"]
        Template["Template-Based Formatting"]
        MCDialog["Multiple-Choice & Dialog"]
        FewShot["Few-Shot Learning"]
        DatasetSpec["Dataset-Specific"]
        Filter["Filtering & Utility"]
        PreConfig["Pre-Configured Chains"]
    end
    
    Preproc --> Basic & Template & MCDialog & FewShot & DatasetSpec & Filter & PreConfig
    
    Basic --> |"tokenize()"| Ready
    Template --> |"batch_apply_template()"| Ready
    MCDialog --> |"format_options()"| Ready
    FewShot --> |"prune_fewshot_examples_by_length()"| Ready
    DatasetSpec --> |"boolq(), arc(), etc."| Ready
    Filter --> |"filter_non_strings()"| Ready
    PreConfig --> |"FLAN_TOKENIZE"| Ready
```

Sources: [flan/v2/preprocessors.py:35-58](), [flan/v2/preprocessors.py:196-214]()

## Preprocessor Pipeline

The following diagram illustrates how data flows through the FLAN preprocessor pipeline:

```mermaid
flowchart LR
    Raw["Raw Examples"] --> DatasetPreproc["Dataset-Specific Processing"]
    DatasetPreproc --> TemplateFormatting["Template-Based Formatting"]
    TemplateFormatting --> DialogMC["Dialog/Multiple-Choice Processing"]
    DialogMC --> FewShotProc["Few-Shot Processing"]
    FewShotProc --> TokenizeProc["Tokenization"]
    TokenizeProc --> ModelReady["Model-Ready Data"]
    
    FilterUtils["Filtering & Utility Functions"] -.-> DatasetPreproc & TemplateFormatting & DialogMC & FewShotProc & TokenizeProc
```

Sources: [flan/v2/preprocessors.py:27-57]()

## Basic Data Manipulation Preprocessors

These preprocessors handle fundamental transformations of the input data.

### Tokenization and Feature Manipulation

- **`tokenize`**: Tokenizes specified keys using the vocabulary for a given key
- **`negate`**: Negates one or more fields, used for creating input/target distinctions
- **`concatenate`**: Combines several fields into one, useful for creating sequence-to-sequence examples

Sources: [flan/v2/preprocessors.py:35-154]()

### Text Formatting and Cleaning

- **`format_from_feature_dictionary`**: Creates strings by substituting values from a feature dictionary into a format string
- **`reformat_passthrough`**: Reformats examples while preserving existing features
- **`remove_trailing_spaces`**: Trims white spaces and newlines
- **`remove_trailing_spaces_escape_newlines`**: Removes trailing white spaces but preserves newlines
- **`capitalize`**: Capitalizes text features
- **`strip_field`**: Removes whitespace from a specified field

Sources: [flan/v2/preprocessors.py:62-101](), [flan/v2/preprocessors.py:468-510](), [flan/v2/preprocessors.py:1527-1586]()

### Metadata Management

- **`add_template_info`**: Adds template type metadata to examples
- **`add_source_info`**: Adds task name and source metadata to examples
- **`add_constant_text_features`**: Adds constant text features to examples

Sources: [flan/v2/preprocessors.py:451-464](), [flan/v2/preprocessors.py:1536-1543]()

## Template-Based Formatting Preprocessors

Template-based formatting is a core feature of FLAN that allows for diverse instruction formats. These preprocessors handle the application of templates to examples.

```mermaid
flowchart TD
    Examples["Input Examples"] --> Batchable["Remove Unbatchable Features"]
    Batchable --> Batch["Batch Examples"]
    Batch --> ApplyTemplates["Apply Templates to Batch"]
    ApplyTemplates --> Unbatch["Unbatch Examples"]
    Unbatch --> Merge["Merge Unbatchable Features"]
    Merge --> Formatted["Formatted Examples"]
    
    subgraph "Template Application Process"
        ApplyTemplates --> BatchToList["batch_to_list()"]
        BatchToList --> FormatSingle["reformat_single_example()"]
        FormatSingle --> ListToBatch["list_to_batch()"]
    end
```

Sources: [flan/v2/preprocessors.py:217-392]()

### Template Formatter Functions

- **`get_formatter`**: Returns formatters for specified inputs and targets patterns
- **`get_batch_formatter`**: Returns formatters for applying multiple templates within a task
- **`batch_apply_template`**: Core function that batches a dataset, applies templates, and unbatches

Sources: [flan/v2/preprocessors.py:226-392]()

### Example Conversion Functions

- **`example_batch_to_list`**: Converts a batched example to a list of individual examples
- **`example_list_to_batch`**: Converts a list of examples back to a batched format
- **`reformat_batched_example`**: Applies formatting to a batch of examples
- **`reformat_single_example`**: Applies formatting to a single example

Sources: [flan/v2/preprocessors.py:239-318]()

### Template Pattern Processing

- **`get_training_keys`**: Extracts feature keys needed for training from template patterns
- **`remove_unbatchable_items_ds`**: Removes features that can't be batched from a dataset
- **`remove_unbatchable_items_ex`**: Removes features that can't be batched from an example

Sources: [flan/v2/preprocessors.py:356-386]()

## Multiple-Choice and Dialog Preprocessors

These preprocessors handle the special formatting needs of multiple-choice tasks and dialog interactions.

### Multiple-Choice Formatting

- **`format_options`**: Formats multiple-choice options with a consistent structure
- **`format_options_non_deterministic`**: Formats options with random variations for data augmentation
- **`rank_classification_from_options`**: Prepares examples for rank classification evaluation
- **`rank_classification`**: Prepares examples for scoring evaluation with options
- **`GLM_RANK_CLASSIFICATION`**: A variant for GLM-style rank classification

```mermaid
flowchart LR
    Examples["Examples with options"] --> FormatOptions["format_options()"]
    FormatOptions --> NonDeterministic["format_options_non_deterministic()"]
    NonDeterministic --> RankClass["rank_classification()"]
    RankClass --> ModelReady["Model-Ready Options"]
    
    subgraph "Options Format Types"
        CharFormat["(A), (B), (C), ..."]
        BulletFormat["• Option 1\n• Option 2"]
        NumberFormat["1. Option 1\n2. Option 2"]
    end
    
    FormatOptions --> CharFormat & BulletFormat & NumberFormat
```

Sources: [flan/v2/preprocessors.py:157-177](), [flan/v2/preprocessors.py:395-447](), [flan/v2/preprocessors.py:577-658](), [flan/v2/preprocessors.py:729-776]()

### Dialog Formatting

- **`format_dialog`**: Formats dialog turns with a consistent structure
- **`format_dialog_non_deterministic`**: Formats dialog with random variations
- **`reformat_with_dialog_prompt`**: Reformats examples with a dialog-specific prompt structure
- **`add_delimiter_after_x`**: Adds a delimiter after the inputs part for dialog formatting
- **`numbered_items_str`**: Returns a string of numbered items for structured dialog

Sources: [flan/v2/preprocessors.py:217-223](), [flan/v2/preprocessors.py:573-726]()

## Few-Shot Learning Preprocessors

Few-shot learning is a key capability in FLAN. These preprocessors handle the preparation and management of few-shot examples.

```mermaid
flowchart TD
    FewshotDS["Few-shot Dataset"] --> GetTokens["get_fewshot_num_tokens()"]
    GetTokens --> PruneTemplate["prune_fewshot_examples_by_template_idx()"]
    PruneTemplate --> PruneLength["prune_fewshot_examples_by_length()"]
    PruneLength --> FilterZero["filter_zero_shot_in_few_shot()"]
    FilterZero --> ReadyFS["Few-shot Ready Examples"]
    
    subgraph "NIv2 Exemplar Handling"
        LookupFn["niv2_few_shot_exemplar_lookup_fn()"]
        LookupFn --> GetSamples["Sample Exemplars"]
        GetSamples --> FormatExemplars["Format with Template"]
        FormatExemplars --> ReadyFS
    end
```

Sources: [flan/v2/preprocessors.py:513-569](), [flan/v2/preprocessors.py:1489-1512]()

### Few-Shot Example Processing

- **`get_fewshot_num_tokens`**: Computes the number of tokens for few-shot examples
- **`prune_fewshot_examples_by_template_idx`**: Removes exemplars that don't match the template of the input case
- **`prune_fewshot_examples_by_length`**: Removes excessive exemplars based on max input length
- **`filter_zero_shot_in_few_shot`**: Removes cases without any exemplars

Sources: [flan/v2/preprocessors.py:513-569]()

### NIv2 Exemplar Handling

- **`niv2_few_shot_exemplar_lookup_fn`**: Looks up and samples exemplars for NIv2 few-shot learning

Sources: [flan/v2/preprocessors.py:1489-1512]()

## Dataset-Specific Preprocessors

FLAN includes specialized preprocessors for various dataset families. These preprocessors handle the specific formatting and processing needs of each dataset type.

### Natural Language Understanding

- **`boolq`**: Processes BoolQ examples (yes/no questions with passages)
- **`rte`**: Processes RTE (Recognizing Textual Entailment) examples
- **`anli`**: Processes ANLI (Adversarial NLI) examples
- **`arc`**: Processes ARC (AI2 Reasoning Challenge) examples
- **`hellaswag`**: Processes HellaSwag examples (sentence completion)

Sources: [flan/v2/preprocessors.py:779-880](), [flan/v2/preprocessors.py:884-917](), [flan/v2/preprocessors.py:1054-1083]()

### Question Answering

- **`trivia_qa`**: Processes TriviaQA examples
- **`nq_open`**: Processes Natural Questions Open examples
- **`tydiqa`**: Processes TyDi QA examples
- **`strategyqa`**: Processes StrategyQA examples

Sources: [flan/v2/preprocessors.py:975-989](), [flan/v2/preprocessors.py:1121-1163](), [flan/v2/preprocessors.py:1167-1185]()

### Dialog Systems

- **`wiki_dialog`**: Processes Wiki Dialog examples
- **`task_master`**: Processes Task Master dialog examples
- **`qrecc`**: Processes QReCC (Question Rewriting in Conversational Context) examples

Sources: [flan/v2/preprocessors.py:1188-1378]()

### Arithmetic and Reasoning

- **`arithmetic_addition`**: Processes arithmetic addition examples
- **`simple_tsv`**, **`simple_cot_tsv`**: Processes simple TSV files with or without chain-of-thought
- **`strip_the_answer_is_in_cot`**: Removes "the answer is" part in chain-of-thought examples

Sources: [flan/v2/preprocessors.py:924-972](), [flan/v2/preprocessors.py:1087-1118](), [flan/v2/preprocessors.py:1572-1579]()

### Code and Programming

- **`drrepair`**: Processes DrRepair code correction examples
- **`dmcc`**: Processes DeepMind CodeContests examples

Sources: [flan/v2/preprocessors.py:1429-1485]()

### T0/P3 Preprocessing

- **`t0`**: Processes T0/P3 examples with support for multiple-choice formatting

Sources: [flan/v2/preprocessors.py:1381-1426]()

## Filtering and Utility Preprocessors

These preprocessors provide utility functions for filtering and dataset management.

### Filtering Functions

- **`filter_unified_qa_science_inst`**: Filters UnifiedQA examples to have exactly 4 options
- **`filter_non_strings`**: Filters examples with empty string fields
- **`filter_long_strings`**: Filters examples with string fields that exceed a specified length
- **`filter_qrecc`**: Filters QReCC examples based on turn_id

Sources: [flan/v2/preprocessors.py:996-1004](), [flan/v2/preprocessors.py:1315-1318](), [flan/v2/preprocessors.py:1546-1562]()

### Utility Functions

- **`shuffle_dataset`**: Randomly shuffles a dataset
- **`sparse_to_dense`**: Converts sparse tensors to dense tensors
- **`tf_capitalize`**: TensorFlow function for capitalization

Sources: [flan/v2/preprocessors.py:180-182](), [flan/v2/preprocessors.py:1516-1524](), [flan/v2/preprocessors.py:1566-1569]()

## Pre-Configured Preprocessor Chains

FLAN provides pre-configured chains of preprocessors for common use cases:

- **`FLAN_TOKENIZE`**: A set of processors for `delimited_lm` tokenizations
  ```python
  FLAN_TOKENIZE = [
      seqio.preprocessors.tokenize,
      seqio.CacheDatasetPlaceholder(),
      seqio.preprocessors.append_eos_after_trim,
  ]
  ```

- **`FLAN_TOKENIZE_LM`**: A set of processors for `lm` tokenizations
  ```python
  FLAN_TOKENIZE_LM = [
      tokenize,
      # negative ids mean no loss on input segment
      functools.partial(negate, keys=["inputs"]),
      functools.partial(
          concatenate,
          input_keys=["inputs", "targets"],
          output_key="targets",
      ),
      seqio.CacheDatasetPlaceholder(),
  ]
  ```

Sources: [flan/v2/preprocessors.py:196-214]()

## Integration with SeqIO

Most FLAN preprocessors are designed to work with SeqIO, a library for sequence model data processing. They use decorators like `@seqio.map_over_dataset` to integrate with SeqIO's data processing pipeline.

```mermaid
flowchart LR
    RawData["Raw Data"] --> SeqIO["SeqIO TaskRegistry"]
    SeqIO --> FLANPreproc["FLAN Preprocessors"]
    FLANPreproc --> TaskMix["Task Mixtures"]
    TaskMix --> Training["Model Training"]
    
    subgraph "SeqIO Integration"
        SeqIOPreproc["@seqio.map_over_dataset"]
        SeqIOPreproc --> TokenizePreproc["seqio.preprocessors.tokenize"]
        TokenizePreproc --> CachePreproc["seqio.CacheDatasetPlaceholder()"]
    end
    
    FLANPreproc --> SeqIOPreproc
```

Sources: [flan/v2/preprocessors.py:157-158](), [flan/v2/preprocessors.py:196-214]()

## Usage Guidelines

When using FLAN preprocessors, consider the following best practices:

1. **Preprocessing Order**: Apply dataset-specific preprocessors before template formatters
2. **Template Application**: Use `batch_apply_template` to efficiently apply templates to a dataset
3. **Few-Shot Processing**: Apply few-shot pruning and filtering after template formatting
4. **Tokenization**: Apply tokenization as the final preprocessing step before model training
5. **Pre-Configured Chains**: Use `FLAN_TOKENIZE` or `FLAN_TOKENIZE_LM` for standard tokenization use cases

For most tasks, the preprocessing pipeline will involve a combination of dataset-specific processors, template formatters, and tokenization.

| Processor Type | Common Use Case | Example |
|----------------|----------------|---------|
| Dataset-Specific | Convert raw data to standard format | `boolq`, `arc`, `t0` |
| Template Formatting | Apply instruction templates | `batch_apply_template`, `get_formatter` |
| Multiple-Choice | Format options for classification | `format_options`, `rank_classification` |
| Dialog | Format conversational examples | `format_dialog`, `wiki_dialog` |
| Few-Shot | Prepare few-shot examples | `prune_fewshot_examples_by_length` |
| Tokenization | Convert text to token IDs | `FLAN_TOKENIZE`, `tokenize` |

Sources: [flan/v2/preprocessors.py:35-58](), [flan/v2/preprocessors.py:196-214](), [flan/v2/preprocessors.py:513-569]()

---

# Page: Template-Based Formatting

# Template-Based Formatting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flan/v2/preprocessors.py](flan/v2/preprocessors.py)
- [flan/v2/tasks.py](flan/v2/tasks.py)

</details>



This page documents the template-based formatting system used in FLAN (Finetuned Language Net), which is a critical component for transforming raw data into instruction-formatted examples for training. Templates define the structure and presentation of tasks, enabling diverse prompting strategies for instruction tuning.

For information about preprocessor types in general, see [Preprocessor Types](#4.1). For details on multiple-choice and dialog-specific processing, see [Multiple-Choice and Dialog Processing](#4.3).

## Overview of Template-Based Formatting

Template-based formatting in FLAN converts raw task data into natural language instructions by applying predefined patterns. These templates inject consistency across diverse tasks while enabling multiple formatting variants per task, which improves model generalization.

The formatting system supports both zero-shot and few-shot learning configurations, with or without answer options, providing flexibility for different instruction-tuning scenarios.

```mermaid
flowchart LR
    RawData["Raw Task Data"] --> TemplateSystem["Template System"]
    PatternDefs["Template Pattern Definitions"] --> TemplateSystem
    TemplateSystem --> FormattedExamples["Formatted Examples"]
    
    subgraph "Key Components"
        Formatters["Formatter Functions"]
        TemplatePatterns["Template Patterns"]
        BatchProcessing["Batch Processing"]
    end
    
    Formatters --> TemplateSystem
    TemplatePatterns --> TemplateSystem
    BatchProcessing --> TemplateSystem
    
    FormattedExamples --> ModelTraining["Model Training"]
```

Sources: [flan/v2/preprocessors.py:62-101](), [flan/v2/preprocessors.py:226-235](), [flan/v2/tasks.py:60-80]()

## Template Structure

Templates in FLAN are string patterns with placeholders that get replaced with actual task data. Each template consists of an input pattern and a target pattern. The placeholders in these patterns are enclosed in curly braces `{}` and reference fields in the example data.

```mermaid
flowchart TD
    Example["Example Data Dictionary"] --> Formatter["format_from_feature_dictionary()"]
    InputPattern["Input Pattern: 'Question: {question}'"] --> Formatter
    TargetPattern["Target Pattern: '{answer}'"] --> Formatter
    Formatter --> FormattedInput["Formatted Input: 'Question: What is 2+2?'"]
    Formatter --> FormattedTarget["Formatted Target: '4'"]
```

The formatting process extracts values from a feature dictionary and inserts them into the placeholders in template strings. This is implemented in `format_from_feature_dictionary`, which identifies placeholders in curly braces and replaces them with values from the example dictionary.

Sources: [flan/v2/preprocessors.py:62-101](), [flan/v2/preprocessors.py:226-235]()

## Template Types

FLAN supports several template types for different instructional scenarios:

| Template Type | Description | Code Identifier |
|---------------|-------------|----------------|
| Zero-shot with options | Presents a task with multiple possible answers | `zs_opt` |
| Zero-shot without options | Presents a task without listing answer choices | `zs_noopt` |
| Few-shot with options | Includes examples before the actual task, with answer choices | `fs_opt` |
| Few-shot without options | Includes examples before the actual task, without answer choices | `fs_noopt` |

The template type is stored as metadata in each example for tracking and analysis through the `add_template_info` function.

```mermaid
flowchart LR
    subgraph "Template Variations"
        ZS["Zero-shot Templates"]
        FS["Few-shot Templates"]
        
        ZS --> ZSO["With Options: zs_opt"]
        ZS --> ZSNO["No Options: zs_noopt"]
        FS --> FSO["With Options: fs_opt"]
        FS --> FSNO["No Options: fs_noopt"]
    end
    
    Templates["Templates Dictionary"] --> ZS
    Templates --> FS
    
    ZSO & ZSNO & FSO & FSNO --> TaskRegistration["Task Registration"]
```

Sources: [flan/v2/tasks.py:112-122](), [flan/v2/preprocessors.py:450-455]()

## Template Application Process

The template application process involves several steps:

1. Loading template patterns from the templates module
2. Selecting which pattern(s) to apply to a task
3. Creating formatter functions with those patterns
4. Applying the formatters during task registration

For single template application, the system uses the `get_formatter` function, while for multiple templates it uses `get_batch_formatter`.

```mermaid
sequenceDiagram
    participant TD as "Task Definition"
    participant TP as "Template Patterns"
    participant PR as "Preprocessors"
    participant TR as "Task Registry"
    
    TD->>TP: Get pattern for task
    TP-->>TD: Return template patterns
    TD->>PR: Create formatter with patterns
    PR-->>TD: Return formatter function
    TD->>TR: Register task with formatter
    Note over PR: format_from_feature_dictionary<br>applies templates to examples
```

The batch template application is more complex and involves:

1. Removing unbatchable features from the dataset
2. Batching the dataset based on template count
3. Applying the templates to the batched examples
4. Unbatching the dataset
5. Merging back any removed features

Sources: [flan/v2/tasks.py:60-80](), [flan/v2/preprocessors.py:321-353]()

## Batch Template Processing

When multiple templates need to be applied to the same task (to create different variants), FLAN uses batch processing to efficiently handle this. The `batch_apply_template` function processes a dataset with multiple templates in parallel.

```mermaid
flowchart TD
    Dataset["Dataset"] --> StripUnbatchable["Remove Unbatchable Features"]
    StripUnbatchable --> BatchDS["Batch Dataset"]
    BatchDS --> ApplyTemplates["Apply Templates"]
    ApplyTemplates --> UnbatchDS["Unbatch Dataset"]
    UnbatchDS --> MergeFeatures["Merge Back Unbatchable Features"]
    
    subgraph "For Each Batch"
        BatchToList["example_batch_to_list()"]
        FormatEach["reformat_single_example()"]
        ListToBatch["example_list_to_batch()"]
        
        BatchToList --> FormatEach
        FormatEach --> ListToBatch
    end
    
    ApplyTemplates --> BatchToList
```

The batch processing workflow:
1. First converts a batch to a list of individual examples
2. Applies formatting to each example with a different template
3. Converts back to a batch structure 
4. Continues with further processing

Sources: [flan/v2/preprocessors.py:238-268](), [flan/v2/preprocessors.py:321-353]()

## Non-deterministic Templates

FLAN supports non-deterministic template formatting for multiple-choice options and dialogs, which helps improve model generalization by exposing it to different formatting styles.

For example, option formatting can be randomized between styles like:
- "Options: A. Apple B. Banana C. Cherry"
- "Choices: (1) Apple (2) Banana (3) Cherry"
- "Select one: + Apple + Banana + Cherry"

```mermaid
flowchart LR
    subgraph "Non-deterministic Formatting"
        Options["Options Array"] --> Processor["format_options_non_deterministic()"]
        RandomStart["Random Start String"] --> Processor
        RandomNames["Random Item Names"] --> Processor
        RandomEndings["Random Item Endings"] --> Processor
        Processor --> FormattedString["Formatted Options String"]
    end
    
    Dialog["Dialog Array"] --> DialogProcessor["format_dialog_non_deterministic()"]
    DialogProcessor --> FormattedDialog["Formatted Dialog"]
```

The non-deterministic formatters randomly select formatting elements from predefined candidates:
- Start strings (e.g., "OPTIONS:", "CHOICES:", "Select from below:")
- Item names (e.g., "A)", "(1)", "+")
- Item endings (e.g., ".", ";", "")

Sources: [flan/v2/preprocessors.py:587-659](), [flan/v2/tasks.py:135-160]()

## Custom Template Creation Process

To create new templates for FLAN tasks, you need to:

1. Define input and target patterns in the templates module
2. Create formatter functions using `get_formatter` or `get_batch_formatter`
3. Include these formatters in task registration

This process allows researchers to experiment with different instruction formats and prompting strategies.

```mermaid
flowchart TD
    DefinePatterns["Define Template Patterns"] --> CreateFormatters["Create Formatters"]
    CreateFormatters --> RegisterTasks["Register Tasks"]
    RegisterTasks --> TrainModel["Train Model"]
    
    subgraph "Pattern Definition"
        InputPattern["Input Pattern"]
        TargetPattern["Target Pattern"]
        PatternOptions["Pattern Options"]
    end
    
    InputPattern & TargetPattern & PatternOptions --> DefinePatterns
```

When creating templates, it's important to consider:
- Clear and concise instructions
- Consistent formatting across related tasks
- Appropriate placement of task inputs and expected outputs
- Compatibility with both zero-shot and few-shot configurations

Sources: [flan/v2/tasks.py:106-122](), [flan/v2/tasks.py:171-217]()

## Integration with Task Registration

Templates are a key component of task registration in FLAN. During task registration, the system selects and applies templates based on the task type.

```mermaid
flowchart LR
    Config["Task Config"] --> TaskReg["Task Registration"]
    Patterns["Template Patterns"] --> TaskReg
    
    subgraph "Registration Process"
        ZSReg["register_zero_shot_task()"]
        FSReg["register_few_shot_task()"]
    end
    
    TaskReg --> ZSReg & FSReg
    ZSReg & FSReg --> SeqIORegistry["SeqIO Task Registry"]
    
    Templates["Templates Module"] --> Patterns
    Preprocessors["Preprocessors Module"] --> TaskReg
```

Task registration functions like `register_zero_shot_task` and `register_niv2_few_shot_task` take templates as inputs and incorporate them into the task's preprocessing pipeline.

Sources: [flan/v2/tasks.py:60-80](), [flan/v2/tasks.py:84-103](), [flan/v2/tasks.py:106-329]()

## Template Selection and Mixing

FLAN creates diverse training examples by mixing different template styles within tasks. A key feature is the template mixing strategy, which applies multiple templates to the same task and combines them at specified ratios.

```mermaid
flowchart TD
    Task["Task"] --> TemplateVariants["Template Variants"]
    TemplateVariants --> Mixture["Task Mixture"]
    
    subgraph "Template Selection"
        SingleTemplate["Single Template"]
        TemplateMix["Template Mix"]
        TemplateRange["Templates 0-10"]
    end
    
    TemplateVariants --> SingleTemplate & TemplateMix & TemplateRange
    
    subgraph "Template Mix Construction"
        SelectPatterns["Select Mix Patterns"]
        BuildFormatter["Build Mix Formatter"]
        RegisterMixTask["Register Mix Task"]
    end
    
    TemplateMix --> SelectPatterns --> BuildFormatter --> RegisterMixTask
```

The system supports several template selection strategies:
- Single template (simplest format)
- Template mix (combination of compatible templates)
- Template range (using all available templates)

Sources: [flan/v2/tasks.py:219-261](), [flan/v2/tasks.py:262-298]()

## Conclusion

Template-based formatting is a foundational component of FLAN that transforms raw task data into instruction-formatted examples. By providing consistent structure across diverse tasks while enabling format variations, the template system plays a crucial role in effective instruction tuning.

The flexibility of the template system allows researchers to experiment with different instruction formats and prompting strategies, contributing to improved model performance and generalization across a wide range of tasks.

---

# Page: Multiple-Choice and Dialog Processing

# Multiple-Choice and Dialog Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flan/v2/preprocessors.py](flan/v2/preprocessors.py)

</details>



## Purpose and Scope

This document details how the FLAN system processes multiple-choice questions and dialog tasks. It covers the specialized preprocessors, formatting functions, and task-specific processors that transform raw data into structured inputs suitable for language model training and evaluation. For information about general preprocessing patterns, see [Template-Based Formatting](#4.2).

## Multiple-Choice Processing Overview

The FLAN codebase provides an extensive system for processing multiple-choice tasks, handling various formats from different datasets and converting them into standardized representations. This includes formatting options, rank classification for evaluation, and task-specific processors.

```mermaid
flowchart TD
    Raw["Raw Dataset"]
    TaskProc["Task-Specific Processor"]
    OptFormat["Option Formatting"]
    RankClass["Rank Classification"]
    ModelReady["Model-Ready Data"]
    
    Raw --> TaskProc
    TaskProc --> OptFormat
    OptFormat --> |"Training"| ModelReady
    OptFormat --> |"Evaluation"| RankClass
    RankClass --> ModelReady
    
    subgraph "Task-Specific Processors"
        ARC["arc()"]
        ANLI["anli()"]
        BoolQ["boolq()"]
        RTE["rte()"]
        HS["hellaswag()"]
        T0["t0()"]
    end
    
    TaskProc --- ARC & ANLI & BoolQ & RTE & HS & T0
    
    subgraph "Option Formatters"
        FO["format_options()"]
        FOND["format_options_non_deterministic()"]
    end
    
    OptFormat --- FO & FOND
```

Sources: [flan/v2/preprocessors.py:157-177](), [flan/v2/preprocessors.py:587-659](), [flan/v2/preprocessors.py:395-443]()

### Option Formatting

Multiple-choice questions require proper formatting of answer options. FLAN provides two primary mechanisms for this:

1. **Standard Option Formatting**: The `format_options` function formats options with either character-based labels ((A), (B), etc.) or simple bullet points.

2. **Non-deterministic Option Formatting**: The `format_options_non_deterministic` function introduces variety by randomly selecting from different formatting templates, enhancing the model's ability to understand multiple-choice questions regardless of formatting style.

```python
# Example output from format_options with character options
OPTIONS:
(A) First option
(B) Second option
(C) Third option

# Example output from format_options with bullet points
OPTIONS:
- First option
- Second option
- Third option
```

#### Character Option Constants

The system defines a standard set of character-based option labels:

```python
CHAR_OPTIONS = ["(A)", "(B)", "(C)", ... "(Z)"]
```

This constant is used across multiple functions to ensure consistent option labeling.

Sources: [flan/v2/preprocessors.py:30-32](), [flan/v2/preprocessors.py:157-177](), [flan/v2/preprocessors.py:587-659]()

### Rank Classification for Evaluation

For evaluating multiple-choice tasks, FLAN uses rank classification, which:

1. Creates separate examples for each answer choice
2. Assigns correctness labels to each option
3. Allows the model to score each option independently

This is implemented through two main functions:

- `rank_classification_from_options`: A general-purpose function that prepares examples for rank classification evaluation
- `rank_classification`: A specialized function with configurable option and answer keys

The GLM-style rank classification (via `GLM_RANK_CLASSIFICATION`) adapts this process to work with GLM-specific option formatting.

```mermaid
flowchart TD
    Input["Input Example\n(question + options + answer)"]
    RankClass["Rank Classification"]
    Expanded["Expanded Examples\n(one per option)"]
    Scoring["Model Scoring"]
    Results["Evaluation Results"]
    
    Input --> RankClass
    RankClass --> Expanded
    Expanded --> Scoring
    Scoring --> Results
    
    subgraph "Example Transformation"
        direction TB
        Original["Original:\n{\n  question: 'What color is the sky?',\n  options: ['Red', 'Blue', 'Green'],\n  answer: 'Blue'\n}"]
        
        Transformed1["Example 1:\n{\n  inputs: 'What color is the sky?',\n  targets: 'Red',\n  is_correct: false\n}"]
        Transformed2["Example 2:\n{\n  inputs: 'What color is the sky?',\n  targets: 'Blue',\n  is_correct: true\n}"]
        Transformed3["Example 3:\n{\n  inputs: 'What color is the sky?',\n  targets: 'Green',\n  is_correct: false\n}"]
    end
```

Sources: [flan/v2/preprocessors.py:395-443](), [flan/v2/preprocessors.py:729-776]()

### Task-Specific Multiple-Choice Processors

FLAN includes processors for various multiple-choice datasets, each converting dataset-specific formats to a standardized representation:

| Processor | Dataset | Function | Description |
|-----------|---------|----------|-------------|
| `boolq` | BoolQ | [flan/v2/preprocessors.py:780-807]() | Yes/no questions with passages |
| `rte` | RTE | [flan/v2/preprocessors.py:811-846]() | Recognizing textual entailment |
| `arc` | ARC | [flan/v2/preprocessors.py:850-880]() | Science multiple-choice questions |
| `anli` | ANLI | [flan/v2/preprocessors.py:884-922]() | Adversarial NLI with three-way classification |
| `hellaswag` | HellaSwag | [flan/v2/preprocessors.py:1054-1083]() | Commonsense reasoning about events |
| `unified_qa_science_inst` | UnifiedQA | [flan/v2/preprocessors.py:1009-1050]() | Science questions with formatted options |
| `t0` | T0/P3 | [flan/v2/preprocessors.py:1382-1425]() | General multiple-choice task processor |

These processors standardize varied dataset formats into a common structure with fields like:
- `question`: The core question text
- `options`: A list of possible answers
- `answer`: The correct answer

Sources: [flan/v2/preprocessors.py:780-922](), [flan/v2/preprocessors.py:1009-1050](), [flan/v2/preprocessors.py:1054-1083](), [flan/v2/preprocessors.py:1382-1425]()

## Dialog Processing Overview

Dialog tasks involve multi-turn conversations where the model must generate appropriate responses. FLAN implements specialized processors for formatting and handling dialog data.

```mermaid
flowchart TD
    Raw["Raw Dialog Dataset"]
    TaskProc["Dialog Task Processor"]
    DialogFormat["Dialog Formatting"]
    ModelReady["Model-Ready Data"]
    
    Raw --> TaskProc
    TaskProc --> DialogFormat
    DialogFormat --> ModelReady
    
    subgraph "Dialog Task Processors"
        WD["wiki_dialog()"]
        TM["task_master()"]
        QR["qrecc()"]
    end
    
    TaskProc --- WD & TM & QR
    
    subgraph "Dialog Formatters"
        FD["format_dialog()"]
        FDND["format_dialog_non_deterministic()"]
        RDP["reformat_with_dialog_prompt()"]
    end
    
    DialogFormat --- FD & FDND & RDP
```

Sources: [flan/v2/preprocessors.py:663-726](), [flan/v2/preprocessors.py:1189-1378]()

### Dialog Formatting

Dialog formatting transforms conversation turns into a structured format suitable for language model training. FLAN provides:

1. **Deterministic Dialog Formatting**: The `format_dialog` function creates a standardized representation with a fixed template.

2. **Non-deterministic Dialog Formatting**: The `format_dialog_non_deterministic` function introduces variety by randomly selecting from different dialog templates, helping the model generalize across formatting styles.

3. **Dialog Prompt Formatting**: The `reformat_with_dialog_prompt` function adds specific tokens to mark dialog turns, using a format like "0 {inputs} X 1".

```python
# Example output from format_dialog
DIALOG:
- User: Can you help me book a flight?
- Assistant: Sure, where would you like to go?
- User: I'm thinking about Hawaii.
- 
```

The non-deterministic formatter selects from various templates defined in `templates.py`, including different speaker identifiers (e.g., "Person 1:", "User:", "Human:") and formatting styles.

Sources: [flan/v2/preprocessors.py:663-726](), [flan/v2/preprocessors.py:217-223]()

### Dialog Task Processors

FLAN includes processors for several dialog datasets:

```mermaid
classDiagram
    class DialogProcessor {
        +process_dialog()
        +extract_turns()
        +format_conversation()
    }
    
    class WikiDialog {
        +wiki_dialog()
        +random_turn: bool
        +process utterances
    }
    
    class TaskMaster {
        +task_master()
        +random_turn: bool
        +process text array
    }
    
    class QReCC {
        +qrecc()
        +random_turn: bool
        +process context
        +filter_qrecc()
    }
    
    DialogProcessor <|-- WikiDialog
    DialogProcessor <|-- TaskMaster
    DialogProcessor <|-- QReCC
```

1. **Wiki Dialog Processor**: Processes conversations about Wikipedia entities, handling multi-turn interactions.

2. **Task Master Processor**: Handles task-oriented dialogs, such as booking appointments or making reservations.

3. **QReCC Processor**: Processes Question Rewriting in Conversational Context dataset with follow-up questions.

Each processor:
- Extracts conversation turns from dataset-specific formats
- Optionally selects a random conversation turn for training
- Formats the dialog history and expected response

Standard output format includes:
- `dialog`: Array of conversation turns
- `answer`: The next turn in the conversation
- `answers`: List containing potential acceptable answers

Sources: [flan/v2/preprocessors.py:1189-1245](), [flan/v2/preprocessors.py:1249-1312](), [flan/v2/preprocessors.py:1322-1378]()

## Integration with the FLAN System

Both multiple-choice and dialog processors integrate with the broader FLAN system through the task configuration and mixture creation pipeline:

```mermaid
flowchart TD
    TaskConfig["Task Configuration"]
    TaskReg["Task Registration"]
    Mixtures["Mixture Creation"]
    
    TaskConfig --> TaskReg
    TaskReg --> Mixtures
    
    subgraph "Preprocessors"
        MCPrep["Multiple-Choice\nProcessors"]
        DialogPrep["Dialog\nProcessors"]
        OtherPrep["Other\nPreprocessors"]
    end
    
    MCPrep & DialogPrep & OtherPrep --> TaskReg
    
    subgraph "Applications"
        ZS["Zero-shot\nTasks"]
        FS["Few-shot\nTasks"]
    end
    
    TaskReg --> ZS & FS
```

Multiple-choice and dialog processors are applied during task registration and incorporated into training mixtures, enabling the model to learn from diverse task types with consistent formatting.

Sources: [flan/v2/preprocessors.py:1-14]()

## Summary

The FLAN system provides robust support for multiple-choice and dialog processing through:

1. **For multiple-choice tasks**:
   - Structured option formatting with consistent templates
   - Rank classification for effective evaluation
   - Task-specific processors for diverse datasets

2. **For dialog tasks**:
   - Flexible dialog formatting with various templates
   - Support for multi-turn conversations
   - Task-specific processors for dialog datasets

These processors transform raw data into structured formats suitable for language model training and evaluation, representing an essential component of FLAN's instruction tuning framework.

---

# Page: Mixture Creation

# Mixture Creation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flan/v2/README.md](flan/v2/README.md)
- [flan/v2/mixtures.py](flan/v2/mixtures.py)
- [flan/v2/mixtures_utils.py](flan/v2/mixtures_utils.py)
- [flan/v2/run_example.py](flan/v2/run_example.py)
- [flan/v2/setup.sh](flan/v2/setup.sh)

</details>



## Purpose and Scope

This document describes the mixture creation system in FLAN v2, which is responsible for combining tasks, templates, and datasets into training mixtures for instruction tuning. The mixture creation process defines what data is used for training and in what proportions, enabling the construction of diverse instruction datasets that can be used to train language models.

For information about task registration, see [Task Configuration and Registration](#3). For template-based formatting, see [Template-Based Formatting](#4.2).

## Mixture Architecture Overview

In FLAN, a "mixture" refers to a collection of tasks that have been formatted with specific templates and combined in certain proportions. The system uses a hierarchical approach:

1. **Tasks**: Individual datasets registered in the task registry
2. **Sub-mixtures**: Groups of related tasks combined with specific templates
3. **Final mixture**: Combination of sub-mixtures at specified rates

```mermaid
flowchart TD
    Tasks["Task Registry"] --> |combine with templates| SubMix["Sub-mixtures"]
    Templates["Templates"] --> |format tasks| SubMix
    
    subgraph "Sub-mixture Creation"
        F2021["flan2021_submix"]
        T0["t0_submix"]
        NIV2["niv2_submix"]
        COT["cot_submix"]
        DIAL["dialog_submix"]
    end
    
    SubMix --> F2021 & T0 & NIV2 & COT & DIAL
    
    F2021 & T0 & NIV2 & COT & DIAL --> |combined with rates| Final["flan2022_submix\n(Final Mixture)"]
```

Sources: [flan/v2/run_example.py:25-73](), [flan/v2/README.md:7-9]()

## Template Variations

Each sub-mixture can be created with different template formats based on two key dimensions:

1. **Shot Type**: Zero-shot vs. Few-shot
   - Zero-shot: No examples are provided in the prompt
   - Few-shot: Examples are included in the prompt before the test question

2. **Options Type**: With options vs. Without options
   - With options: For multiple-choice tasks, the answer options are included in the prompt
   - Without options: Answer options are not included

```mermaid
flowchart TD
    subgraph "Template Variants"
        ZSOPT["Zero-shot with options\n(zsopt)"]
        FSOPT["Few-shot with options\n(fsopt)"]
        ZSNOOPT["Zero-shot without options\n(zsnoopt)"]
        FSNOOPT["Few-shot without options\n(fsnoopt)"]
    end
    
    Task["Task"] --> ZSOPT & FSOPT & ZSNOOPT & FSNOOPT
    ZSOPT & FSOPT & ZSNOOPT & FSNOOPT --> |combined in ratio| SubMix["Sub-mixture"]
```

Sources: [flan/v2/README.md:9-10](), [flan/v2/mixtures_utils.py:61-74]()

## Sub-mixtures

FLAN v2 defines five main sub-mixtures, each representing a group of related tasks:

| Sub-mixture | Description | Template Variations | Max Examples |
|-------------|-------------|---------------------|--------------|
| flan2021_submix | Original FLAN datasets | zsopt, fsopt, zsnoopt, fsnoopt | 30,000 |
| t0_submix | P3 datasets excluding FLAN 2021 | zsopt, fsopt, zsnoopt, fsnoopt | 20,000 |
| niv2_submix | Super-Natural Instructions | zsopt, fsopt | 5,000 |
| cot_submix | Chain-of-Thought datasets | zsopt, fsopt | 100,000 |
| dialog_submix | Dialog datasets | zsopt, fsopt | 200,000 |

Each sub-mixture is registered with SeqIO, specifying the tasks to include and their mixing weights.

```mermaid
flowchart LR
    subgraph "flan2021_submix Creation"
        FLAN["FLAN Tasks"] --> |format with templates| F_ZSOPT["flan_zsopt"]
        FLAN --> |format with templates| F_FSOPT["flan_fsopt"]
        FLAN --> |format with templates| F_ZSNOOPT["flan_zsnoopt"]
        FLAN --> |format with templates| F_FSNOOPT["flan_fsnoopt"]
        
        F_ZSOPT & F_FSOPT & F_ZSNOOPT & F_FSNOOPT --> |equal 25% weights| FM["flan2021_submix"]
    end
```

Sources: [flan/v2/run_example.py:25-62](), [flan/v2/mixtures.py:27-36]()

## Creating Sub-mixtures

Sub-mixtures are created by combining tasks with templates and registering them with SeqIO. The process involves several key steps:

1. Define which tasks to include in the sub-mixture
2. Apply template variations (zsopt, fsopt, zsnoopt, fsnoopt) to the tasks
3. Set maximum examples per task
4. Register the sub-mixture with SeqIO

The code to register a sub-mixture looks like:

```mermaid
flowchart TD
    TaskList["Task List"] --> |filtered by| Filter["Task Filter Function"]
    Filter --> |formatted with| Templates["Template Patterns"]
    Templates --> |example capped| RegMix["register_mixture()"]
    RegMix --> |registered with SeqIO| SubMix["Sub-mixture"]
```

The main function for creating sub-mixtures is `register_submixture_variants` in [flan/v2/mixtures_utils.py:170-257](), which creates the specified permutations of mixtures for different template variations.

Sources: [flan/v2/mixtures_utils.py:77-141](), [flan/v2/mixtures_utils.py:170-257]()

## Final Mixture Creation

The final FLAN 2022 mixture is created by combining the sub-mixtures at specified mixing rates:

```mermaid
flowchart TD
    F["flan2021_submix\n(40%)"] --> Final["flan2022_submix"]
    T["t0_submix\n(32%)"] --> Final
    N["niv2_submix\n(20%)"] --> Final
    C["cot_submix\n(5%)"] --> Final
    D["dialog_submix\n(3%)"] --> Final
```

The mixing rates are specified in [flan/v2/run_example.py:65-73]():

```
seqio.MixtureRegistry.add(
    'flan2022_submix',
    tasks=[
        ('flan2021_submix', 0.4),  # mixing weight = 40%
        ('t0_submix', 0.32),       # mixing weight = 32%
        ('niv2_submix', 0.2),      # mixing weight = 20%
        ('cot_submix', 0.05),      # mixing weight = 5%
        ('dialog_submix', 0.03),   # mixing weight = 3%
    ])
```

This final mixture combines all the sub-mixtures, with their template variations, into a single training mixture for instruction tuning.

Sources: [flan/v2/run_example.py:65-73](), [flan/v2/mixtures_utils.py:143-162]()

## Mixture Utility Functions

The mixture creation system is built on several key utility functions in `mixtures_utils.py`:

| Function | Purpose |
|----------|---------|
| `register_mixture` | Creates a mixture from task-template IDs |
| `register_mixture_of_mixtures` | Combines multiple mixtures at specified rates |
| `register_submixture_variants` | Creates template variations (ZS/FS, Opt/NoOpt) |
| `generate_mixture_suites` | Creates a top-level mixture from submixtures |

```mermaid
flowchart TD
    genMix["generate_mixture_suites()"] --> |for each template variation| regSubMix["register_submixture_variants()"]
    regSubMix --> |for each template| regMix["register_mixture()"]
    regMix --> |registers tasks| SeqIO["SeqIO MixtureRegistry"]
    regSubMix --> |combines templates| regMixMix["register_mixture_of_mixtures()"]
    regMixMix --> |registers mixtures| SeqIO
```

These utility functions handle the complex process of creating and combining mixtures, handling template variations, and registering everything with SeqIO.

Sources: [flan/v2/mixtures_utils.py:77-342]()

## Example Caps and Mixing Rates

Each sub-mixture has a maximum number of examples per task and a mixing rate in the final mixture. These are defined in `mixtures.py`:

```mermaid
flowchart LR
    subgraph "DEFAULT_MIXTURE_MAX_EXAMPLES"
        ME_FLAN["FLAN: 30,000"]
        ME_T0["T0: 20,000"]
        ME_COT["CoT: 100,000"]
        ME_NIV2["NIv2: 5,000"]
        ME_DIAL["Dialog: 200,000"]
    end
    
    subgraph "DEFAULT_MIXTURE_RATES"
        MR_FLAN["FLAN: 4"]
        MR_T0["T0: 3"]
        MR_COT["CoT: 1"]
        MR_NIV2["NIv2: 1"]
        MR_DIAL["Dialog: 1"]
    end
```

These settings control how many examples are taken from each task and how they're weighted in the final mixture.

Sources: [flan/v2/mixtures.py:27-46]()

## Creating Custom Mixtures

You can create custom mixtures by:

1. Defining which sub-mixtures to include
2. Setting example caps for each sub-mixture
3. Specifying mixing rates for the sub-mixtures
4. Setting the ratio of zero-shot to few-shot examples
5. Setting the ratio of with-options to without-options examples

The process uses the `generate_mixture_suites` function in [flan/v2/mixtures_utils.py:261-341]():

```mermaid
flowchart TD
    InputParams["Mixture Parameters:
    - submixtures
    - example_caps
    - mixing_rates
    - ratio_zero_shot
    - ratio_answer_opts"] 
    --> GenMix["generate_mixture_suites()"]
    
    GenMix --> |for each submixture| SubMixCreation["Create Submixture Variants"]
    SubMixCreation --> |combine at specified rates| FinalMix["Final Custom Mixture"]
```

Sources: [flan/v2/mixtures_utils.py:261-341](), [flan/v2/mixtures.py:70-94]()

## Usage Examples

To use the mixture creation system, you can:

1. Import the mixtures module:
   ```python
   import flan.v2.mixtures
   ```

2. Get a specific mixture:
   ```python
   import seqio
   selected_mixture = seqio.get_mixture_or_task('flan2022_submix')
   ```

3. Create a dataset from the mixture:
   ```python
   dataset = selected_mixture.get_dataset(
       sequence_length={"inputs": 2056, "targets": 512},
       num_epochs=1,
       shuffle=True,
       copy_pretokenized=True,
       passthrough_features=["_template_idx", "_task_source", "_task_name", "_template", "_template_type"]
   )
   ```

You can also create custom mixtures by defining your own sub-mixtures and combining them at specified rates, as shown in [flan/v2/run_example.py:79-89]().

Sources: [flan/v2/run_example.py:79-119](), [flan/v2/README.md:21-31]()

---

# Page: Sub-mixtures

# Sub-mixtures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flan/v2/README.md](flan/v2/README.md)
- [flan/v2/mixtures.py](flan/v2/mixtures.py)
- [flan/v2/mixtures_utils.py](flan/v2/mixtures_utils.py)
- [flan/v2/run_example.py](flan/v2/run_example.py)
- [flan/v2/setup.sh](flan/v2/setup.sh)

</details>



## Purpose and Scope

This document details the sub-mixtures component in the FLAN instruction tuning framework. Sub-mixtures are an essential intermediary layer in the mixture creation architecture, where tasks are grouped by dataset families and template variants before being combined into the final mixture for training. For information about how these sub-mixtures are configured and mixed together, see [Mixture Configuration](#5.2).

## Overview of Sub-mixtures

Sub-mixtures in FLAN represent categorical groupings of datasets with similar characteristics. They serve as an organizational layer for managing the complex combination of diverse task types and prompt templates used in instruction tuning.

```mermaid
flowchart TD
    subgraph "Sub-mixture Types"
        F["Flan2021_submix"] 
        T["T0_submix"]
        N["NIv2_submix"]
        C["CoT_submix"]
        D["Dialog_submix"]
    end
    
    subgraph "Template Variations"
        ZO["Zero-shot with options\n(zsopt)"]
        ZNO["Zero-shot without options\n(zsnoopt)"]
        FO["Few-shot with options\n(fsopt)"]
        FNO["Few-shot without options\n(fsnoopt)"]
    end
    
    F --> ZO & ZNO & FO & FNO
    T --> ZO & ZNO & FO & FNO
    N --> ZO & FO
    C --> ZO & FO
    D --> ZO & FO
    
    ZO & ZNO & FO & FNO --> FM["Final Mixture\n(flan2022_submix)"]
```

**Sub-mixture Flow Diagram: Composition and Aggregation**

Sources: [flan/v2/run_example.py:25-73](), [flan/v2/README.md:7-19]()

## Sub-mixture Types

FLAN v2 defines five main sub-mixture types, each representing a different dataset family:

| Sub-mixture | Source | Description | Example Cap | Mix Rate |
|-------------|--------|-------------|------------|----------|
| flan2021_submix | Flan 2021 | Original FLAN datasets | 30,000 | 40% |
| t0_submix | T0/P3 | P3 datasets excluding Flan 2021 | 20,000 | 32% |
| niv2_submix | Natural Instructions v2 | Instruction following datasets | 5,000 | 20% |
| cot_submix | Chain-of-Thought | Reasoning datasets | 100,000 | 5% |
| dialog_submix | Dialog | Conversational datasets | 200,000 | 3% |

Each sub-mixture has an example cap that limits the maximum number of examples pulled from each constituent dataset, and a mix rate that determines its proportion in the final mixture.

Sources: [flan/v2/mixtures.py:27-46](), [flan/v2/run_example.py:65-73]()

## Template Variations

Each sub-mixture is further divided by template variation, which determines how prompts are formatted:

```mermaid
flowchart LR
    subgraph "Task Registration"
        TR["Tasks in Registry"]
    end
    
    subgraph "Template Application"
        ZOT["Zero-shot\nwith options\n(ZS_OPT_TEMPLATES)"]
        ZNOT["Zero-shot\nno options\n(ZS_NOOPT_TEMPLATES)"]
        FOT["Few-shot\nwith options\n(FS_OPT_TEMPLATES)"]
        FNOT["Few-shot\nno options\n(FS_NOOPT_TEMPLATES)"]
    end
    
    TR --> ZOT & ZNOT & FOT & FNOT
    
    subgraph "Variant Mixtures"
        ZSOPT["TaskName_zsopt"]
        ZSNOOPT["TaskName_zsnoopt"]
        FSOPT["TaskName_fsopt"]  
        FSNOOPT["TaskName_fsnoopt"]
    end
    
    ZOT --> ZSOPT
    ZNOT --> ZSNOOPT
    FOT --> FSOPT
    FNOT --> FSNOOPT
    
    ZSOPT & ZSNOOPT & FSOPT & FSNOOPT --> SUB["TaskName_submix"]
```

**Template Variant Application Process**

Sources: [flan/v2/mixtures_utils.py:61-74](), [flan/v2/mixtures.py:70-94]()

### Template Types

1. **Zero-shot with options (zsopt)**:
   - Prompts that directly ask the model to perform a task
   - For classification tasks, answer choices are provided in the prompt
   - Example template format: `{t_name}_template_0to10_non_deter_opt_zero_shot{suffix}`

2. **Zero-shot without options (zsnoopt)**:
   - Similar to zsopt, but without providing answer choices
   - Example template format: `{t_name}_template_0to10_no_opt_zero_shot{suffix}`

3. **Few-shot with options (fsopt)**:
   - Includes examples of the task in the prompt before asking the model to perform it
   - Answer choices are provided
   - Example template format: `{t_name}_template_mix_five_shot{suffix}`

4. **Few-shot without options (fsnoopt)**:
   - Few-shot prompts without answer choices
   - Example template format: `{t_name}_template_0to10_no_opt_x_shot{suffix}`

Note that some sub-mixtures (CoT, NIv2, and Dialog) only use the "with options" template variations.

Sources: [flan/v2/mixtures_utils.py:61-74](), [flan/v2/mixtures.py:81-83]()

## Sub-mixture Registration Process

The process of creating sub-mixtures involves registering them with the SeqIO framework:

```mermaid
flowchart TD
    TASK["Task Definitions"] --> TEMPLATE["Template Application"]
    TEMPLATE --> REG["Register with SeqIO"]
    
    subgraph "Sub-mixture Registration Process"
        R1["register_mixture()"]
        R2["register_submixture_variants()"]
        R3["register_mixture_of_mixtures()"]
    end
    
    REG --> R1
    R1 --> VR["Variant Registration"]
    VR --> |"ZS+Opt"| ZSOPT["ZSOpt Variant"]
    VR --> |"ZS+NoOpt"| ZSNOOPT["ZSNoOpt Variant"]
    VR --> |"FS+Opt"| FSOPT["FSOpt Variant"]
    VR --> |"FS+NoOpt"| FSNOOPT["FSNoOpt Variant"]
    
    R2 --> VARIANTS["Submixture with\nAll Variants"]
    ZSOPT & ZSNOOPT & FSOPT & FSNOOPT --> VARIANTS
    
    VARIANTS --> R3
    R3 --> FINAL["Final Mixture"]
```

**Sub-mixture Registration Process Flow**

Sources: [flan/v2/mixtures_utils.py:77-162](), [flan/v2/mixtures.py:70-94]()

### Registration Flow

1. **Individual Template Variants**: Each task is registered with different template formats using `register_mixture()`
2. **Sub-mixture Creation**: The `register_submixture_variants()` function creates submixture variants combining different prompt templates
3. **Mixture of Mixtures**: The `register_mixture_of_mixtures()` function combines all sub-mixtures at specified rates

The code defines template dictionaries (`ZS_OPT_TEMPLATES`, `ZS_NOOPT_TEMPLATES`, etc.) that are used to format tasks according to their template types.

Sources: [flan/v2/mixtures_utils.py:77-162](), [flan/v2/mixtures_utils.py:170-257]()

## Example Cap and Mixing Rate

Each sub-mixture has a specific example cap and a mixing rate in the final mixture:

```mermaid
flowchart LR
    subgraph "Example Caps"
        FCAP["FLAN: 30,000"]
        TCAP["T0: 20,000"]
        NIVCAP["NIv2: 5,000"]
        CCAP["CoT: 100,000"]
        DCAP["Dialog: 200,000"]
    end
    
    subgraph "Mix Rates"
        FRATE["FLAN: 40%"]
        TRATE["T0: 32%"]
        NIVRATE["NIv2: 20%"]
        CRATE["CoT: 5%"]
        DRATE["Dialog: 3%"]
    end
    
    FCAP --> |"Cap per task"| F["flan2021_submix"]
    TCAP --> |"Cap per task"| T["t0_submix"]
    NIVCAP --> |"Cap per task"| N["niv2_submix"]
    CCAP --> |"Cap per task"| C["cot_submix"]
    DCAP --> |"Cap per task"| D["dialog_submix"]
    
    F --> |"40%"| FINAL["flan2022_submix"]
    T --> |"32%"| FINAL
    N --> |"20%"| FINAL
    C --> |"5%"| FINAL
    D --> |"3%"| FINAL
```

**Example Caps and Mixing Rates Diagram**

Sources: [flan/v2/mixtures.py:27-46](), [flan/v2/run_example.py:65-73]()

The example caps limit the number of examples from each dataset within a sub-mixture, ensuring no single dataset dominates the training. The mixing rates determine the proportion of each sub-mixture in the final mixture.

## Implementation Details

### Sub-mixture Definition in Code

Sub-mixtures are registered using the SeqIO `MixtureRegistry.add()` method, which combines tasks with specified weights. In `run_example.py`, we can see how the sub-mixtures are defined:

```python
seqio.MixtureRegistry.add(
    'cot_submix',
    tasks=[
        ('cot_zsopt', 1),    # mixing weight = 50%
        ('cot_fsopt', 1),    # mixing weight = 50%
    ])
```

For each sub-mixture, the template variants are mixed with equal weights within that sub-mixture. For example, in `flan2021_submix`, each of the four template variants gets 25% of the mixture.

Sources: [flan/v2/run_example.py:25-62]()

### Final Mixture Configuration

The final `flan2022_submix` combines all sub-mixtures with their specified mixing rates:

```python
seqio.MixtureRegistry.add(
    'flan2022_submix',
    tasks=[
        ('flan2021_submix', 0.4),  # mixing weight = 40%
        ('t0_submix', 0.32),       # mixing weight = 32%
        ('niv2_submix', 0.2),      # mixing weight = 20%
        ('cot_submix', 0.05),      # mixing weight = 5%
        ('dialog_submix', 0.03),   # mixing weight = 3%
    ])
```

This final mixture is what is used for instruction tuning in the FLAN framework.

Sources: [flan/v2/run_example.py:65-73]()

## Sub-mixture Generation

The sub-mixture generation process is handled by a loop in `mixtures.py` that iterates through tasks and template settings:

```mermaid
flowchart TD
    START["Start"] --> LOOP["For each task in\n[FLAN, T0, CoT, Dialog, NIv2]"]
    LOOP --> TLOOP["For each template setting\n(ZSOpt, ZSNoOpt, FSOpt, FSNoOpt)"]
    TLOOP --> CHECK["Check if valid\ncombination"]
    CHECK --> |"No"| NEXT["Next combination"]
    CHECK --> |"Yes"| GEN["Generate mixture\nusing generate_mixture_suites()"]
    GEN --> NEXT
    NEXT --> |"Loop"| TLOOP
    TLOOP --> |"Done"| LOOP
    LOOP --> |"Done"| END["End"]
```

**Sub-mixture Generation Process Flow**

Sources: [flan/v2/mixtures.py:70-94]()

The `generate_mixture_suites()` function handles the creation of variations for each sub-mixture, applying different zero-shot/few-shot and options/no-options ratios.

## Accessing Sub-mixtures

You can directly use or combine sub-mixtures with code like this:

```python
# Get a single sub-mixture
cot_submix = seqio.get_mixture_or_task('cot_submix')

# Get the full Flan Collection mixture
flan2022_submix = seqio.get_mixture_or_task('flan2022_submix')
```

The sub-mixtures are also available for direct download from Hugging Face, as listed in the README.

Sources: [flan/v2/run_example.py:80-86](), [flan/v2/README.md:11-19]()

## Summary

Sub-mixtures are a critical organizational layer in the FLAN instruction tuning framework that group tasks by dataset family and apply different template variations before combining them into the final mixture. Each sub-mixture has its own example cap and mixing rate, ensuring a balanced and diverse training dataset. The template variations (zero-shot/few-shot, with/without options) provide different ways of formatting prompts, allowing the model to learn from a variety of instruction formats.

---

# Page: Mixture Configuration

# Mixture Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flan/v2/mixtures.py](flan/v2/mixtures.py)
- [flan/v2/mixtures_utils.py](flan/v2/mixtures_utils.py)

</details>



## Purpose and Scope

This document explains how mixtures are configured in the FLAN instruction tuning framework. Mixture configuration defines how different tasks are combined, weighted, and capped to create training data for language models. This includes setting example caps, mixing rates, and controlling the proportions of different task variants. For information about the available sub-mixtures, see [Sub-mixtures](#5.1), and for details on template variations used in mixtures, see [Template Variations](#5.3).

## Mixture Configuration Overview

FLAN's mixture configuration system allows researchers to create customized mixtures of instruction-tuned tasks by:

1. Selecting which task families to include (FLAN, T0, CoT, NIv2, Dialog)
2. Setting maximum examples per task family
3. Defining mixing rates between task families
4. Controlling the ratio of zero-shot vs. few-shot examples
5. Controlling the ratio of examples with answer options vs. without options

```mermaid
flowchart TD
    subgraph "Mixture Configuration Parameters"
        TaskFamilies["Task Families Selection"]
        ExampleCaps["Example Caps"]
        MixingRates["Mixing Rates"]
        ZeroShotRatio["Zero-shot Ratio"]
        AnswerOptsRatio["Answer Options Ratio"]
    end

    subgraph "Mixture Creation Process"
        TaskFamilies --> CreateSubmixtures["Create Submixtures"]
        ExampleCaps --> CreateSubmixtures
        ZeroShotRatio --> CreateSubmixtures
        AnswerOptsRatio --> CreateSubmixtures
        CreateSubmixtures --> CombineSubmixtures["Combine Submixtures"]
        MixingRates --> CombineSubmixtures
        CombineSubmixtures --> FinalMixture["Final Mixture"]
    end
```

Sources: [flan/v2/mixtures_utils.py:260-342]()

## Default Configuration Parameters

FLAN provides default configurations for each task family that can be customized as needed.

### Example Caps

Example caps limit the number of examples per task family in a mixture:

| Task Family | Default Example Cap |
|-------------|---------------------|
| FLAN        | 30,000              |
| T0          | 20,000              |
| CoT         | 100,000             |
| NIv2        | 5,000               |
| Dialog      | 200,000             |
| CoT-II      | 100,000             |
| Dialog-II   | 200,000             |

Sources: [flan/v2/mixtures.py:27-36]()

### Default Mixing Rates

Mixing rates determine the relative weight of each task family in the final mixture:

| Task Family | Default Rate |
|-------------|--------------|
| FLAN        | 4            |
| T0          | 3            |
| CoT         | 1            |
| NIv2        | 1            |
| Dialog      | 1            |
| CoT-II      | 0.3          |
| Dialog-II   | 0.3          |

Sources: [flan/v2/mixtures.py:38-46]()

## Mixture Hierarchy

The FLAN mixture system follows a hierarchical structure, from individual tasks to the final mixture.

```mermaid
flowchart TD
    Tasks["Individual Tasks"] --> TaskVariants["Task Variants"]
    TaskVariants --> Submixtures["Submixtures"]
    Submixtures --> FinalMixture["Final Mixture"]
    
    subgraph "Task Variants"
        ZSOpt["Zero-Shot with Options"]
        ZSNoOpt["Zero-Shot without Options"]
        FSOpt["Few-Shot with Options"]
        FSNoOpt["Few-Shot without Options"]
    end
    
    subgraph "Submixtures"
        FLAN["FLAN Submixture"]
        T0["T0 Submixture"]
        CoT["CoT Submixture"]
        NIv2["NIv2 Submixture"]
        Dialog["Dialog Submixture"]
    end
    
    ZSOpt & ZSNoOpt & FSOpt & FSNoOpt --> FLAN & T0 & CoT & NIv2 & Dialog
```

Sources: [flan/v2/mixtures_utils.py:77-140](), [flan/v2/mixtures_utils.py:170-257]()

## Core Configuration Functions

### `register_mixture`

This function selects task-template combinations and creates a mixture with the specified example cap.

```mermaid
flowchart LR
    MixPrefix["mix_prefix"] --> RegisterMixture["register_mixture()"]
    MixExCap["mix_ex_cap"] --> RegisterMixture
    TaskSuffix["task_suffix"] --> RegisterMixture
    TasksObj["tasks_obj"] --> RegisterMixture
    Templates["templates"] --> RegisterMixture
    FilterFn["filter_fn"] --> RegisterMixture
    UseAllTemplates["use_all_templates"] --> RegisterMixture
    
    RegisterMixture --> SeqIORegistry["SeqIO.MixtureRegistry.add()"]
    SeqIORegistry --> RegisteredMixture["Registered Mixture"]
```

Sources: [flan/v2/mixtures_utils.py:77-140]()

### `register_submixture_variants`

This function creates variants of a submixture combining zero-shot/few-shot and with/without answer options.

```mermaid
flowchart TD
    SubmixKey["submix_key"] --> RegisterSubmixVariants["register_submixture_variants()"]
    SubmixExCaps["submix_ex_caps"] --> RegisterSubmixVariants
    RatioZeroShot["ratio_zero_shot"] --> RegisterSubmixVariants
    RatioAnswerOpts["ratio_answer_opts"] --> RegisterSubmixVariants
    TSuffix["tsuffix"] --> RegisterSubmixVariants
    MixtureName["mixture_name"] --> RegisterSubmixVariants
    
    RegisterSubmixVariants --> ZSOpt["Register ZS-Opt Mixture"]
    RegisterSubmixVariants --> ZSNoOpt["Register ZS-NoOpt Mixture"]
    RegisterSubmixVariants --> FSOpt["Register FS-Opt Mixture"]
    RegisterSubmixVariants --> FSNoOpt["Register FS-NoOpt Mixture"]
    
    ZSOpt & ZSNoOpt & FSOpt & FSNoOpt --> MixtureMixtures["register_mixture_of_mixtures()"]
    MixtureMixtures --> FinalSubmixture["Final Submixture"]
```

Sources: [flan/v2/mixtures_utils.py:170-257]()

### `generate_mixture_suites`

This function creates a top-level mixture from specified submixtures with configurable parameters.

```mermaid
flowchart TD
    Submixtures["submixtures"] --> GenerateMixSuites["generate_mixture_suites()"]
    SubmixExCaps["submix_ex_caps"] --> GenerateMixSuites
    SubmixRates["submix_rates"] --> GenerateMixSuites
    RatioZeroShot["ratio_zero_shot"] --> GenerateMixSuites
    RatioAnswerOpts["ratio_answer_opts"] --> GenerateMixSuites
    OverrideMixName["override_mix_name"] --> GenerateMixSuites
    TaskSuffixes["task_suffixes"] --> GenerateMixSuites
    
    GenerateMixSuites --> ForEachSubmix["For each submixture"]
    ForEachSubmix --> RegisterVariants["register_submixture_variants()"]
    RegisterVariants --> AllSubmixtures["All submixture variants"]
    AllSubmixtures --> RegisterFinalMix["register_mixture_of_mixtures()"]
    RegisterFinalMix --> FinalMixture["Final Mixture"]
```

Sources: [flan/v2/mixtures_utils.py:260-342]()

## Template Configuration

Templates define the formatting of tasks in mixtures. FLAN provides predefined templates for different instruction formats:

| Template Type | Description | Configuration Dictionary |
|--------------|--------------|--------------------------|
| Zero-Shot with Options | Tasks with answer choices but no examples | `ZS_OPT_TEMPLATES` |
| Zero-Shot without Options | Tasks without answer choices or examples | `ZS_NOOPT_TEMPLATES` |
| Few-Shot with Options | Tasks with answer choices and examples | `FS_OPT_TEMPLATES` |
| Few-Shot without Options | Tasks without answer choices but with examples | `FS_NOOPT_TEMPLATES` |

Sources: [flan/v2/mixtures_utils.py:61-74]()

## Creating Custom Mixtures

The system allows creating custom mixtures by specifying:

1. Which submixtures to include
2. Example caps for each submixture
3. Relative weights of each submixture
4. Ratio of zero-shot to few-shot examples (0.0 to 1.0)
5. Ratio of examples with answer options to without (0.0 to 1.0)

```mermaid
flowchart TD
    subgraph "Custom Mixture Creation"
        SpecifySubmixes["1. Specify Submixtures"]
        SetExCaps["2. Set Example Caps"]
        SetRates["3. Set Mixing Rates"]
        SetZSRatio["4. Set Zero-Shot Ratio"]
        SetOptsRatio["5. Set Options Ratio"]
        SpecifySubmixes --> SetExCaps --> SetRates --> SetZSRatio --> SetOptsRatio
    end
    
    SetOptsRatio --> GenerateMixSuites["generate_mixture_suites()"]
    GenerateMixSuites --> FinalMixture["Final Custom Mixture"]
```

For example, to create a mixture that emphasizes dialog tasks with few-shot examples and answer options:

```python
# Example (not actual code)
generate_mixture_suites(
    submixtures=['Dialog', 'CoT'],  # Only include Dialog and CoT
    submix_ex_caps={'Dialog': 300000, 'CoT': 50000},  # Higher cap for Dialog
    submix_rates={'Dialog': 3, 'CoT': 1},  # Weight Dialog 3:1
    ratio_zero_shot=0.2,  # 80% few-shot, 20% zero-shot
    ratio_answer_opts=0.9,  # 90% with answer options
)
```

Sources: [flan/v2/mixtures_utils.py:260-342]()

## Standard Submixture Configurations

FLAN provides standard configurations for common submixtures. These are defined in the `mixtures.py` file:

```mermaid
flowchart LR
    subgraph "Standard Submixture Configs"
        FLAN_ZSOpt["flan_zsopt"]
        FLAN_ZSNoOpt["flan_zsnoopt"]
        FLAN_FSOpt["flan_fsopt"]
        FLAN_FSNoOpt["flan_fsnoopt"]
        T0_ZSOpt["t0_zsopt"]
        T0_FSOpt["t0_fsopt"]
        CoT_ZSOpt["cot_zsopt"]
        CoT_FSOpt["cot_fsopt"]
        NIv2_ZSOpt["niv2_zsopt"]
        NIv2_FSOpt["niv2_fsopt"]
        Dialog_ZSOpt["dialog_zsopt"]
        Dialog_FSOpt["dialog_fsopt"]
    end
```

Sources: [flan/v2/mixtures.py:69-94]()

## Naming Conventions

Mixture names in FLAN follow a structured format:

- Standard submixtures: `{task_family_lowercase}_{zs/fs}{opt/noopt}`
- Auto-generated submixture names: `palmflan_{task_family_lowercase}_{zs/fs}_{opt/noopt}`
- Final mixtures: `palmflan_{task_descriptions}_zs({ratio})_opts({ratio})`
- With override: `{override_name}{task_suffix}`

Sources: [flan/v2/mixtures_utils.py:177-183](), [flan/v2/mixtures_utils.py:318-334]()

## SeqIO Integration

FLAN mixtures are ultimately registered with SeqIO through the `seqio.MixtureRegistry.add()` method. This integration allows for efficient data loading and preprocessing during model training.

Sources: [flan/v2/mixtures_utils.py:136-140](), [flan/v2/mixtures_utils.py:158-162]()

---

# Page: Template Variations

# Template Variations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flan/v2/README.md](flan/v2/README.md)
- [flan/v2/mixtures_utils.py](flan/v2/mixtures_utils.py)
- [flan/v2/run_example.py](flan/v2/run_example.py)
- [flan/v2/setup.sh](flan/v2/setup.sh)

</details>



## Purpose and Scope

This document details the template variations used in the FLAN instruction tuning framework. Template variations refer to the different ways prompts are formatted when preparing data for model training. These variations are a key component in the mixture creation process, which is discussed more broadly in [Mixture Creation](#5). For specific details on sub-mixtures, see [Sub-mixtures](#5.1), and for mixture configuration information, see [Mixture Configuration](#5.2).

## Overview of Template Types

The FLAN instruction tuning framework utilizes four main template variations, created by combining two key dimensions:

1. **Instruction Format**: Zero-shot vs. Few-shot
2. **Answer Presentation**: With options vs. Without options

These combinations result in the following template variations:

| Template Type | Description |
|---------------|-------------|
| Zero-shot with options (ZSOPT) | Tasks presented with instructions only (no examples) and includes possible answers in the prompt |
| Zero-shot without options (ZSNOOPT) | Tasks presented with instructions only (no examples) and without listing possible answers |
| Few-shot with options (FSOPT) | Tasks presented with instructions and examples, including possible answers in the prompt |
| Few-shot without options (FSNOOPT) | Tasks presented with instructions and examples, without listing possible answers |

Sources: [flan/v2/README.md:8-9](), [flan/v2/run_example.py:20-23]()

## Template Definitions in Code

The template types are defined in the codebase as template format strings that are applied to tasks.

```mermaid
flowchart LR
    subgraph "Template Type Definitions"
        ZsOpt["ZS_OPT_TEMPLATES"]
        ZsNoopt["ZS_NOOPT_TEMPLATES"]
        FsOpt["FS_OPT_TEMPLATES"]
        FsNoopt["FS_NOOPT_TEMPLATES"]
    end
    
    subgraph "Template Format Examples"
        ZsOpt --> |"contains"| ZsOptEx["{t_name}_template_0to10_zero_shot{suffix}"]
        ZsNoopt --> |"contains"| ZsNooptEx["{t_name}_template_0to10_no_opt_zero_shot{suffix}"]
        FsOpt --> |"contains"| FsOptEx["{t_name}_template_mix_five_shot{suffix}"]
        FsNoopt --> |"contains"| FsNooptEx["{t_name}_template_0to10_no_opt_x_shot{suffix}"]
    end
    
    Templates["Templates Dictionary"] --> ZsOpt & ZsNoopt & FsOpt & FsNoopt
    
    ZsOptEx & ZsNooptEx & FsOptEx & FsNooptEx --> TaskFormat["Task Formatting"]
```

Sources: [flan/v2/mixtures_utils.py:61-74]()

## Template Registration and Mixture Creation

When creating mixtures, the system registers different template variations for each task and combines them at specified ratios.

```mermaid
flowchart TD
    subgraph "Template Registration Flow"
        RegisterMix["register_submixture_variants()"]
        GenPrefix["generate_submix_prefix()"]
        RegMixture["register_mixture()"]
        RegMixOfMix["register_mixture_of_mixtures()"]
        
        RegisterMix --> GenPrefix
        GenPrefix --> |"creates prefix names"| RegMixture
        RegMixture --> |"registers individual templates"| RegMixOfMix
        RegMixOfMix --> |"combines template variants"| FinalMix["Final Submixture"]
    end
    
    subgraph "Template Types Registration"
        RegMixture --> |"for ZS+Opt"| ZsOptMix["ZS_OPT Mixture"]
        RegMixture --> |"for ZS+NoOpt"| ZsNoOptMix["ZS_NOOPT Mixture"]
        RegMixture --> |"for FS+Opt"| FsOptMix["FS_OPT Mixture"]
        RegMixture --> |"for FS+NoOpt"| FsNoOptMix["FS_NOOPT Mixture"]
        
        ZsOptMix & ZsNoOptMix & FsOptMix & FsNoOptMix --> RegMixOfMix
    end
    
    ratio_zs["ratio_zero_shot"] --> |"controls ZS vs FS ratio"| RegisterMix
    ratio_opt["ratio_answer_opts"] --> |"controls Opt vs NoOpt ratio"| RegisterMix
```

Sources: [flan/v2/mixtures_utils.py:170-257]()

## Template Variation Ratios

The distribution of different template variations in the final mixture is controlled by two ratio parameters:

1. `ratio_zero_shot`: Controls the ratio of zero-shot to few-shot templates (1.0 = all zero-shot, 0.0 = all few-shot)
2. `ratio_answer_opts`: Controls the ratio of templates with answer options to those without (1.0 = all with options, 0.0 = all without options)

These ratios are used to calculate the mixing weights for each template variation:

```mermaid
flowchart LR
    subgraph "Template Variation Weights Calculation"
        RatioZS["ratio_zero_shot"]
        RatioOpt["ratio_answer_opts"]
        
        RatioZS & RatioOpt --> |"ZS+Opt weight"| ZsOptWeight["ratio_zero_shot * ratio_answer_opts"]
        RatioZS & RatioOpt --> |"FS+Opt weight"| FsOptWeight["(1-ratio_zero_shot) * ratio_answer_opts"]
        RatioZS & RatioOpt --> |"ZS+NoOpt weight"| ZsNoOptWeight["ratio_zero_shot * (1-ratio_answer_opts)"]
        RatioZS & RatioOpt --> |"FS+NoOpt weight"| FsNoOptWeight["(1-ratio_zero_shot) * (1-ratio_answer_opts)"]
    end
    
    ZsOptWeight & FsOptWeight & ZsNoOptWeight & FsNoOptWeight --> |"applied to"| TemplateMix["Template Mixtures"]
```

Sources: [flan/v2/mixtures_utils.py:236-242]()

## Template Variations in Sub-mixtures

Each dataset family (FLAN 2021, T0, NIv2, CoT, Dialog) has different template variants available:

```mermaid
flowchart TD
    subgraph "Dataset Families"
        Flan2021["FLAN 2021"]
        T0["T0/P3"]
        NIv2["Natural Instructions v2"]
        CoT["Chain-of-Thought"]
        Dialog["Dialog Tasks"]
    end
    
    subgraph "Template Variants"
        ZsOpt["Zero-shot with options (ZSOPT)"]
        ZsNoOpt["Zero-shot without options (ZSNOOPT)"]
        FsOpt["Few-shot with options (FSOPT)"]
        FsNoOpt["Few-shot without options (FSNOOPT)"]
    end
    
    Flan2021 --- ZsOpt & ZsNoOpt & FsOpt & FsNoOpt
    T0 --- ZsOpt & ZsNoOpt & FsOpt & FsNoOpt
    NIv2 --- ZsOpt & FsOpt
    CoT --- ZsOpt & FsOpt
    Dialog --- ZsOpt & FsOpt
    
    ZsOpt & ZsNoOpt & FsOpt & FsNoOpt --> |"combined with rates"| FinalMix["flan2022_submix"]
```

Sources: [flan/v2/run_example.py:25-73](), [flan/v2/README.md:8-9]()

## Template Variation Implementation

The implementation of template variations in the codebase involves several key functions:

```mermaid
classDiagram
    class register_submixture_variants {
        +str submix_key
        +Dict submix_ex_caps
        +float ratio_zero_shot
        +float ratio_answer_opts
        +str tsuffix
        +str mixture_name
        +register ZS+Opt variation
        +register ZS+NoOpt variation
        +register FS+Opt variation
        +register FS+NoOpt variation
        +calculate combination scores
        +return mixture name
    }
    
    class register_mixture {
        +str mix_prefix
        +int mix_ex_cap
        +str task_suffix
        +Dict/List tasks_obj
        +Dict templates
        +function filter_fn
        +bool use_all_templates
        +format templates for tasks
        +register SeqIO mixture
        +return mixture name
    }
    
    class generate_mixture_suites {
        +List submixtures
        +Dict submix_ex_caps
        +Dict submix_rates
        +float ratio_zero_shot
        +float ratio_answer_opts
        +str override_mix_name
        +List task_suffixes
        +create all submixture variants
        +combine into final mixture
    }
    
    generate_mixture_suites --> register_submixture_variants : calls
    register_submixture_variants --> register_mixture : calls for each variant
    register_submixture_variants --> register_mixture_of_mixtures : combines variants
```

Sources: [flan/v2/mixtures_utils.py:77-341]()

## Example Submixture Registration

The following example demonstrates how template variations are registered for different submixtures:

```mermaid
flowchart LR
    subgraph "Submixture Registration Example"
        direction TB
        seqioReg["seqio.MixtureRegistry.add()"]
        
        seqioReg --> |"register"| CotMix["cot_submix"]
        seqioReg --> |"register"| DialogMix["dialog_submix"]
        seqioReg --> |"register"| Niv2Mix["niv2_submix"]
        seqioReg --> |"register"| FlanMix["flan2021_submix"]
        seqioReg --> |"register"| T0Mix["t0_submix"]
        
        CotMix --> |"contains"| CotZsOpt["cot_zsopt"] & CotFsOpt["cot_fsopt"]
        DialogMix --> |"contains"| DialogZsOpt["dialog_zsopt"] & DialogFsOpt["dialog_fsopt"]
        Niv2Mix --> |"contains"| Niv2ZsOpt["niv2_zsopt"] & Niv2FsOpt["niv2_fsopt"]
        
        FlanMix --> |"contains"| FlanZsOpt["flan_zsopt"] & FlanFsOpt["flan_fsopt"] & FlanZsNoOpt["flan_zsnoopt"] & FlanFsNoOpt["flan_fsnoopt"]
        T0Mix --> |"contains"| T0ZsOpt["t0_zsopt"] & T0FsOpt["t0_fsopt"] & T0ZsNoOpt["t0_zsnoopt"] & T0FsNoOpt["t0_fsnoopt"]
        
        FlanMix & T0Mix & Niv2Mix & CotMix & DialogMix --> |"combined into"| FinalMix["flan2022_submix"]
    end
```

Sources: [flan/v2/run_example.py:25-73]()

## Final Mixture Composition

The final FLAN 2022 mixture combines all submixtures with specific mixing weights:

```mermaid
flowchart TD
    subgraph "FLAN 2022 Final Mixture Composition"
        direction LR
        FinalMix["flan2022_submix"] --> |"40%"| Flan["flan2021_submix"]
        FinalMix --> |"32%"| T0["t0_submix"]
        FinalMix --> |"20%"| Niv2["niv2_submix"]
        FinalMix --> |"5%"| CoT["cot_submix"]
        FinalMix --> |"3%"| Dialog["dialog_submix"]
    end
    
    subgraph "Template Variation Distribution"
        Flan --> |"25% each"| FlanVar["ZSOPT, FSOPT, ZSNOOPT, FSNOOPT"]
        T0 --> |"25% each"| T0Var["ZSOPT, FSOPT, ZSNOOPT, FSNOOPT"]
        Niv2 --> |"50% each"| Niv2Var["ZSOPT, FSOPT"]
        CoT --> |"50% each"| CoTVar["ZSOPT, FSOPT"]
        Dialog --> |"50% each"| DialogVar["ZSOPT, FSOPT"]
    end
```

Sources: [flan/v2/run_example.py:64-73]()

## Practical Considerations for Template Variations

When working with template variations in the FLAN framework, consider the following:

1. **Task Type Compatibility**: Not all template variations are compatible with all task types. For example, NIv2, CoT, and Dialog tasks only use the ZSOPT and FSOPT template variations.

2. **Example Caps**: Each submixture can have a maximum number of examples per dataset controlled by the `mix_ex_cap` parameter in the `register_mixture` function.

3. **Dataset Requirements**: Some datasets may have specific requirements for how they should be formatted, which may limit the template variations that can be applied.

4. **Mixing Rates**: The final performance of the model can be sensitive to the mixing rates of different template variations.

5. **Custom Templates**: The system allows for defining custom templates by modifying the template dictionary definitions.

Sources: [flan/v2/mixtures_utils.py:77-140](), [flan/v2/README.md:8-9]()

---

# Page: Few-Shot Learning

# Few-Shot Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flan/v2/few_shot.py](flan/v2/few_shot.py)
- [flan/v2/niv2_few_shot_data/niv2_exemplars.jsonl-00000-of-00010.zip](flan/v2/niv2_few_shot_data/niv2_exemplars.jsonl-00000-of-00010.zip)

</details>



## Purpose and Scope

This document describes the Few-Shot Learning system in the FLAN (Finetuned Language Net) instruction tuning framework. Few-shot learning enables language models to perform tasks with only a small number of examples provided in the input context. This page explains how the FLAN framework implements and supports few-shot learning, including the task registration process, example selection, and preprocessing pipeline. For information about preprocessing in general, see [Data Preprocessing](#4), and for details about specific few-shot task configurations, see [Few-Shot Task Registration](#6.1).

## System Overview

The Few-Shot Learning system in FLAN is designed to transform regular tasks into few-shot versions by prepending example input-output pairs to the test input. This allows models to learn from in-context examples, which is especially valuable for tasks where limited training data is available.

```mermaid
flowchart TD
    BaseTask["Base Task"] --> |"register_few_shot_version_of_task()"| FSTask["Few-Shot Version of Task"]
    
    FSTask --> SeqIO["SeqIO TaskRegistry"]
    FewShotDataSource["FewshotDataSource"] --> FSTask
    
    subgraph "Few-Shot Processing"
        ExampleSelection["Example Selection"] --> FewShotFormatting["Few-Shot Formatting"]
        FewShotFormatting --> Pruning["Example Pruning"]
        Pruning --> TokenCounting["Token Counting"]
    end
    
    FewShotDataSource --> ExampleSelection
    
    subgraph "Configuration"
        ShotConfig["ShotConfig Enum"] --> |"Number of shots"| FSTask
        FormatOptions["Formatting Options"] --> |"Delimiters, prefixes"| FewShotFormatting
    end
    
    FSTask --> Mixtures["Mixture Creation"]
    
    style FewShotDataSource fill:#f9f
    style ShotConfig fill:#f9f
```

Sources: [flan/v2/few_shot.py:15-41](flan/v2/few_shot.py:15-41), [flan/v2/few_shot.py:102-109](flan/v2/few_shot.py:102-109)

## Core Components

### ShotConfig Enum

The `ShotConfig` enum defines the number of few-shot exemplars to include in the input prompt:

```mermaid
classDiagram
    class ShotConfig {
        ZERO = 0
        ONE = 1
        TWO = 2
        THREE = 3
        FIVE = 5
        TEN = 10
        MULTI = 'multi'
        name_suffix() str
    }
```

Each configuration represents a specific number of examples:
- `ZERO`: No examples (equivalent to zero-shot learning)
- `ONE`, `TWO`, `THREE`, `FIVE`, `TEN`: Exactly 1, 2, 3, 5, or 10 examples
- `MULTI`: Task-specific number of examples

The `name_suffix()` method provides a suffix for task naming conventions (e.g., `_one_shot`, `_two_shot`).

Sources: [flan/v2/few_shot.py:25-40](flan/v2/few_shot.py:25-40)

### Few-Shot Task Registration Function

The primary function for creating few-shot versions of tasks is `register_few_shot_version_of_task`, which takes a base task and registers a new version with few-shot capabilities:

```
register_few_shot_version_of_task(
    base_task_name: str,
    new_task_name: str,
    num_shots: int,
    x_y_delimiter: str = '\n\n',
    inputs_prefix: str = '',
    targets_prefix: str = '',
    example_separator: str = '\n\n\n',
    final_suffix: str = '',
    input_pattern: str = '{{inputs}}{final_suffix}',
    prune_exemplars: bool = False,
    max_input_length: Optional[int] = None,
    prune_based_on_template_idx: Optional[bool] = False,
    strip_targets: Optional[bool] = False,
)
```

This function serves as the main entry point for creating few-shot tasks in the FLAN system.

Sources: [flan/v2/few_shot.py:43-57](flan/v2/few_shot.py:43-57)

## Few-Shot Task Registration Process

The following diagram illustrates the process of registering a few-shot version of a task:

```mermaid
sequenceDiagram
    participant Caller
    participant Registry as "SeqIO TaskRegistry"
    participant FewShot as "register_few_shot_version_of_task"
    participant DataSource as "FewshotDataSource"
    participant Preproc as "Preprocessors"
    
    Caller->>FewShot: Call with base_task_name, num_shots
    FewShot->>Registry: Get base task
    Registry-->>FewShot: Return base task
    
    Note over FewShot: 1. Extract single example preprocessors
    Note over FewShot: 2. Remove tokenization steps
    Note over FewShot: 3. Add x-y delimiter
    
    FewShot->>DataSource: Create with original_source, num_shots
    Note over DataSource: Handles selection of few-shot examples
    
    FewShot->>Preproc: Configure few-shot preprocessors
    Note over Preproc: For formatting, pruning, tokenization
    
    FewShot->>Registry: Add new few-shot task
    Registry-->>Caller: Few-shot task registered
```

Sources: [flan/v2/few_shot.py:43-181](flan/v2/few_shot.py:43-181)

### Preprocessing Pipeline for Few-Shot Tasks

When registering a few-shot task, the function performs several key preprocessing steps:

1. **Extract Single Example Preprocessors**: The function first extracts the preprocessors from the base task that should be applied to individual examples.

2. **Remove Tokenization Steps**: Tokenization of individual examples is postponed until after few-shot examples are formed.

3. **Add X-Y Delimiter**: A delimiter is added between inputs and targets of each example.

4. **Create FewshotDataSource**: This specialized data source manages the selection of few-shot examples.

5. **Configure Full Example Preprocessors**: After few-shot examples are formed, additional preprocessors are applied, including:
   - Pruning examples by template index (if enabled)
   - Pruning examples by length (if enabled)
   - Filtering zero-shot examples from few-shot tasks
   - Formatting the few-shot examples with appropriate prefixes and separators
   - Reintroducing tokenization steps

Sources: [flan/v2/few_shot.py:60-167](flan/v2/few_shot.py:60-167)

## Example Formatting and Pruning

The few-shot learning system provides sophisticated capabilities for formatting and pruning examples:

```mermaid
flowchart TD
    InputEx["Input Examples"] --> FewShotDataSource["FewshotDataSource"]
    FewShotDataSource --> |"Select n examples"| SelectedEx["Selected Examples"]
    
    SelectedEx --> |"Format with prefixes"| FormattedEx["Formatted Examples"]
    FormattedEx --> |"Check template_idx"| TemplateCheck{"Prune by template?"}
    
    TemplateCheck -->|"Yes"| TemplatePrune["Prune by template_idx"]
    TemplateCheck -->|"No"| LengthCheck{"Prune by length?"}
    TemplatePrune --> LengthCheck
    
    LengthCheck -->|"Yes"| TokenCount["Count tokens"]
    LengthCheck -->|"No"| FilterZS["Filter zero-shot"]
    TokenCount --> LengthPrune["Prune by max_input_length"]
    LengthPrune --> FilterZS
    
    FilterZS --> FinalFormat["Final formatting"]
    FinalFormat --> TokenizeEx["Tokenize examples"]
    TokenizeEx --> ModelInput["Model-ready input"]
```

Sources: [flan/v2/few_shot.py:114-167](flan/v2/few_shot.py:114-167)

### Example Formatting Options

The few-shot system offers several parameters to customize how examples are formatted:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `x_y_delimiter` | `'\n\n'` | Delimiter between inputs and targets in each example |
| `inputs_prefix` | `''` | Prefix added to each input |
| `targets_prefix` | `''` | Prefix added to each target |
| `example_separator` | `'\n\n\n'` | Separator between examples |
| `final_suffix` | `''` | Suffix added to the final input |
| `input_pattern` | `'{{inputs}}{final_suffix}'` | Pattern for formatting the input |

These options allow for flexible formatting of few-shot examples to match various task requirements.

Sources: [flan/v2/few_shot.py:46-52](flan/v2/few_shot.py:46-52), [flan/v2/few_shot.py:134-138](flan/v2/few_shot.py:134-138)

### Example Pruning

The system provides two methods for pruning few-shot examples:

1. **Template-Based Pruning**: Prunes examples based on template indices to ensure consistent formatting.
   - Enabled by setting `prune_based_on_template_idx=True`

2. **Length-Based Pruning**: Prunes examples to prevent exceeding a maximum input length.
   - Enabled by setting `prune_exemplars=True` and providing `max_input_length`
   - Uses token counting to determine which examples to keep

Sources: [flan/v2/few_shot.py:114-128](flan/v2/few_shot.py:114-128)

## Integration with FLAN Architecture

The Few-Shot Learning system integrates with other components of the FLAN architecture:

```mermaid
flowchart TD
    TaskConfig["Task Configurations"] --> |"Define base tasks"| TaskReg["Task Registration"]
    FewShot["Few-Shot System"] --> |"Create few-shot tasks"| TaskReg
    
    TaskReg --> |"Register tasks"| SeqIO["SeqIO TaskRegistry"]
    SeqIO --> |"Provide tasks"| Mixtures["Mixture Creation"]
    
    Preproc["Preprocessors"] --> |"Format and tokenize"| FewShot
    FewShot --> |"Use for processing"| Preproc
    
    subgraph "Few-Shot Variants"
        FSO["Few-shot with options"]
        FSNO["Few-shot without options"]
    end
    
    FewShot --> FSO & FSNO
    FSO & FSNO --> Mixtures
    
    Mixtures --> Training["Model Training"]
```

The Few-Shot Learning system plays a critical role in the FLAN architecture by:

1. Creating few-shot versions of existing tasks
2. Supporting different few-shot configurations (1-shot, 2-shot, etc.)
3. Enabling template variations with and without options
4. Providing properly formatted examples for model training

Sources: [flan/v2/few_shot.py:43-181](flan/v2/few_shot.py:43-181)

## Usage Example

To create a few-shot version of a task, you would call the `register_few_shot_version_of_task` function with appropriate parameters:

```python
# Create a 3-shot version of a task
register_few_shot_version_of_task(
    base_task_name="my_base_task",
    new_task_name="my_base_task_three_shot",
    num_shots=3,
    inputs_prefix="Input: ",
    targets_prefix="Output: ",
    example_separator="\n\n",
    prune_exemplars=True,
    max_input_length=1024
)
```

This would register a new task called "my_base_task_three_shot" that includes 3 examples from the training set as few-shot exemplars.

Sources: [flan/v2/few_shot.py:43-181](flan/v2/few_shot.py:43-181)

---

# Page: Few-Shot Task Registration

# Few-Shot Task Registration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flan/v2/few_shot.py](flan/v2/few_shot.py)

</details>



## Purpose and Scope

This document explains the few-shot task registration system in FLAN v2, which allows for creating and registering few-shot versions of existing tasks. Few-shot learning enables models to learn from a small number of examples provided within the prompt. This page covers the mechanisms for creating few-shot tasks from existing tasks, configuring the number of exemplars, and managing the preprocessing pipeline for few-shot examples. For information about the exemplar data used in few-shot learning, see [NIv2 Exemplar Data](#6.2). For details on how few-shot examples are pruned and filtered, see [Few-Shot Pruning and Filtering](#6.3).

## Few-Shot Learning Overview

Few-shot learning in FLAN v2 involves providing example input-output pairs (exemplars) before the actual query, allowing the model to learn from these examples. The system provides flexible configuration for the number of shots and handles the complexities of merging exemplars with the actual task input.

```mermaid
flowchart LR
    BaseTask["Base Task"] --> |"register_few_shot_version_of_task()"| FewShotTask["Few-Shot Task"]
    
    subgraph "Few-Shot Configuration"
        NumShots["Number of Shots"]
        Formatting["Formatting Options"]
        PruningOptions["Pruning Options"]
    end
    
    NumShots & Formatting & PruningOptions --> FewShotTask
    
    subgraph "Example Structure"
        Exemplar1["Exemplar 1 Input + Output"]
        Exemplar2["Exemplar 2 Input + Output"]
        ExemplarN["Exemplar N Input + Output"]
        Query["Query Input"]
    end
    
    FewShotTask --> |"Creates"| Exemplar1
    Exemplar1 --> Exemplar2
    Exemplar2 --> ExemplarN
    ExemplarN --> Query
    Query --> |"Model Generates"| Output["Expected Output"]
```

Sources: [flan/v2/few_shot.py:15-24](flan/v2/few_shot.py:15-24), [flan/v2/few_shot.py:43-58](flan/v2/few_shot.py:43-58)

## Shot Configuration

The `ShotConfig` enum defines different configurations for the number of few-shot exemplars to include in the input prompt:

| Shot Configuration | Value | Description |
|-------------------|-------|-------------|
| ZERO | 0 | No few-shot exemplars |
| ONE | 1 | Exactly one few-shot exemplar |
| TWO | 2 | Exactly two few-shot exemplars |
| THREE | 3 | Exactly three few-shot exemplars |
| FIVE | 5 | Exactly five few-shot exemplars |
| TEN | 10 | Exactly ten few-shot exemplars |
| MULTI | 'multi' | Task-specific number of few-shot exemplars |

The enum also provides a `name_suffix` property that returns a suffix to be added to task or mixture names, e.g., `_one_shot`, `_two_shot`.

Sources: [flan/v2/few_shot.py:25-40](flan/v2/few_shot.py:25-40)

## Few-Shot Task Registration Process

The core of the few-shot system is the `register_few_shot_version_of_task` function, which creates and registers a few-shot version of an existing task. This function handles the complexities of creating few-shot examples, applying preprocessors at the right stages, and registering the new task with SeqIO.

### Registration Function Parameters

```mermaid
classDiagram
    class register_few_shot_version_of_task {
        base_task_name: str
        new_task_name: str
        num_shots: int
        x_y_delimiter: str
        inputs_prefix: str
        targets_prefix: str
        example_separator: str
        final_suffix: str
        input_pattern: str
        prune_exemplars: bool
        max_input_length: Optional[int]
        prune_based_on_template_idx: Optional[bool]
        strip_targets: Optional[bool]
    }
```

- `base_task_name`: Name of the original task to create a few-shot version from
- `new_task_name`: Name for the new few-shot task
- `num_shots`: Number of few-shot examples to include
- `x_y_delimiter`: Delimiter between inputs and targets within each exemplar
- `inputs_prefix`: Prefix for the inputs portion of each exemplar
- `targets_prefix`: Prefix for the targets portion of each exemplar
- `example_separator`: Separator between different exemplars
- `final_suffix`: Suffix to add after all exemplars
- `input_pattern`: Pattern for formatting the final input
- `prune_exemplars`: Whether to prune excessive exemplars
- `max_input_length`: Maximum length for pruning purposes
- `prune_based_on_template_idx`: Whether to prune based on template index
- `strip_targets`: Whether to strip trailing spaces from targets

Sources: [flan/v2/few_shot.py:43-57](flan/v2/few_shot.py:43-57)

### Registration Process Flow

```mermaid
flowchart TD
    Start["Start Registration"] --> FetchTask["Fetch original task from SeqIO registry"]
    FetchTask --> PrepPre["Prepare single example preprocessors"]
    PrepPre --> RemoveToken["Remove tokenization from single example preprocessors"]
    RemoveToken --> RemoveRank["Remove rank classification if present"]
    RemoveRank --> AddDelim["Add delimiter after inputs"]
    AddDelim --> CreateFSSource["Create FewshotDataSource"]
    
    subgraph "Full Example Preprocessor Setup"
        PrepFullPre["Prepare full example preprocessors"]
        TemplateIdx["Add template index pruning if needed"]
        PruneLen["Add length-based pruning if needed"]
        Filter["Add zero-shot filtering"]
        FSPreProc["Add few-shot preprocessor"]
        Format["Add formatting preprocessors"]
        ReAddRank["Re-add rank classification if needed"]
        ReAddToken["Re-add tokenization"]
    end
    
    CreateFSSource --> PrepFullPre
    PrepFullPre --> TemplateIdx
    TemplateIdx --> PruneLen
    PruneLen --> Filter
    Filter --> FSPreProc
    FSPreProc --> Format
    Format --> ReAddRank
    ReAddRank --> ReAddToken
    
    ReAddToken --> Register["Register new task with SeqIO"]
    Register --> End["End Registration"]
```

Sources: [flan/v2/few_shot.py:59-181](flan/v2/few_shot.py:59-181)

## Preprocessing Pipeline for Few-Shot Tasks

The preprocessing pipeline for few-shot tasks is divided into two main stages:

1. **Single Example Preprocessors**: Applied to individual exemplars before combining them
2. **Full Example Preprocessors**: Applied to the combined few-shot example

### Single Example Preprocessor Handling

When creating a few-shot version of a task, the system starts with the preprocessors from the original task, but modifies them:

1. Removes tokenization steps (to postpone tokenization until after forming few-shot examples)
2. Removes rank classification steps (if present)
3. Adds a delimiter between inputs and targets for each exemplar

```mermaid
flowchart LR
    OrigTask["Original Task Preprocessors"] --> RemoveToken["Remove Tokenization"]
    RemoveToken --> RemoveRank["Remove Rank Classification"]
    RemoveRank --> AddDelim["Add X-Y Delimiter"]
    AddDelim --> SinglePreproc["Single Example Preprocessors"]
    
    SinglePreproc --> |"Applied to"| Exemplars["Individual Exemplars"]
    Exemplars --> |"Combined into"| FewShotEx["Few-Shot Example"]
    FewShotEx --> |"Processed by"| FullPreproc["Full Example Preprocessors"]
```

Sources: [flan/v2/few_shot.py:60-99](flan/v2/few_shot.py:60-99)

### Full Example Preprocessors

After forming few-shot examples, the system applies a series of preprocessors to the combined examples:

1. **Pruning and Filtering**:
   - Prune examples based on template index (if enabled)
   - Count tokens and prune examples based on length (if enabled)
   - Filter zero-shot examples from few-shot tasks

2. **Few-Shot Formatting**:
   - Apply few-shot preprocessor to format exemplars with appropriate prefixes and separators
   - Remove trailing spaces and escape newlines
   - Strip targets if needed
   - Apply final formatting using input_pattern

3. **Re-introduction of Original Steps**:
   - Re-add rank classification (if it was present in the original task)
   - Re-add tokenization steps

Sources: [flan/v2/few_shot.py:110-167](flan/v2/few_shot.py:110-167)

## Few-Shot Data Source

The few-shot system uses `seqio.experimental.FewshotDataSource` to create few-shot examples from the original task source. This data source:

1. Uses the original task's data as a source
2. Selects `num_shots` examples from the training split to use as exemplars
3. Applies single example preprocessors to the exemplars
4. Combines exemplars with the actual example to form few-shot examples

The system also adjusts the number of input examples to account for the exemplars used.

```mermaid
flowchart TD
    OrigSource["Original Task Source"] --> FSDataSource["FewshotDataSource"]
    
    subgraph "FewshotDataSource Configuration"
        NumShots["num_shots: Number of examples"]
        TrainPreproc["train_preprocessors: Single example preprocessors"]
        EvalPreproc["eval_preprocessors: Single example preprocessors"]
        TrainSplit["train_split: 'train'"]
        FeatureKeys["feature_keys: 'inputs', 'targets', '_template_idx'"]
    end
    
    NumShots & TrainPreproc & EvalPreproc & TrainSplit & FeatureKeys --> FSDataSource
    
    FSDataSource --> |"Creates"| FSExamples["Few-Shot Examples"]
    FSExamples --> |"Processed by"| FullPreproc["Full Example Preprocessors"]
    FullPreproc --> RegisteredTask["Registered Few-Shot Task"]
```

Sources: [flan/v2/few_shot.py:102-109](flan/v2/few_shot.py:102-109), [flan/v2/few_shot.py:169-181](flan/v2/few_shot.py:169-181)

## Example Few-Shot Task Registration

Here's an example of how a few-shot task might be registered:

```python
# Register a 3-shot version of a task
register_few_shot_version_of_task(
    base_task_name="my_original_task",
    new_task_name="my_original_task_three_shot",
    num_shots=3,
    inputs_prefix="Input: ",
    targets_prefix="Output: ",
    example_separator="\n\n",
    prune_exemplars=True,
    max_input_length=1024
)
```

This would:
1. Take the original task "my_original_task"
2. Create a new task "my_original_task_three_shot"
3. Include 3 exemplars from the training set
4. Format each exemplar with "Input: " and "Output: " prefixes
5. Separate exemplars with double newlines
6. Prune exemplars if they would exceed 1024 tokens

Sources: [flan/v2/few_shot.py:43-57](flan/v2/few_shot.py:43-57)

## Integration with FLAN System

The few-shot task registration system integrates with other components of FLAN v2:

```mermaid
flowchart TD
    BaseTask["Base Tasks"] --> |"register_few_shot_version_of_task()"| FewShotTask["Few-Shot Tasks"]
    
    subgraph "Task Registration System"
        BaseTask
        FewShotTask
        ZSOptTask["Zero-Shot with Options Tasks"]
        ZSNoOptTask["Zero-Shot without Options Tasks"]
        FSOptTask["Few-Shot with Options Tasks"]
        FSNoOptTask["Few-Shot without Options Tasks"]
    end
    
    FewShotTask --> FSOptTask & FSNoOptTask
    BaseTask --> ZSOptTask & ZSNoOptTask
    
    subgraph "Mixture Creation"
        FSOptTask & FSNoOptTask --> FSMixtures["Few-Shot Mixtures"]
        ZSOptTask & ZSNoOptTask --> ZSMixtures["Zero-Shot Mixtures"]
        FSMixtures & ZSMixtures --> FinalMixture["Final Training Mixture"]
    end
    
    subgraph "Template Variations"
        TemplateSystem["Template System"]
    end
    
    TemplateSystem --> FSOptTask & FSNoOptTask & ZSOptTask & ZSNoOptTask
```

The few-shot task registration system creates few-shot versions of tasks that are then used in creating mixtures for training. These tasks can be combined with different template variations (with options or without options) to create a diverse training mixture.

Sources: [flan/v2/few_shot.py:15-24](flan/v2/few_shot.py:15-24), [flan/v2/few_shot.py:175-181](flan/v2/few_shot.py:175-181)

---

# Page: NIv2 Exemplar Data

# NIv2 Exemplar Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flan/v2/niv2_few_shot_data/niv2_exemplars.jsonl-00000-of-00010.zip](flan/v2/niv2_few_shot_data/niv2_exemplars.jsonl-00000-of-00010.zip)
- [flan/v2/niv2_few_shot_data/niv2_exemplars.jsonl-00001-of-00010.zip](flan/v2/niv2_few_shot_data/niv2_exemplars.jsonl-00001-of-00010.zip)

</details>



## Purpose and Scope

This document details the Natural Instructions v2 (NIv2) exemplar data used in the FLAN framework for few-shot learning. It covers the structure, implementation, and usage of NIv2 exemplars that serve as demonstration examples when constructing few-shot prompts. For information about how these exemplars are processed during few-shot task creation, see [Few-Shot Task Registration](#6.1) and [Few-Shot Pruning and Filtering](#6.3).

## Overview of NIv2 Dataset

Natural Instructions v2 (NIv2) is a large collection of diverse NLP tasks with detailed instructions and example inputs/outputs. In the FLAN framework, a subset of this data serves as a repository of exemplars (demonstration examples) that can be inserted into few-shot prompts to help models understand task requirements through examples.

The NIv2 dataset contains over 1,600 diverse language tasks covering classification, generation, and other NLP tasks. Each task includes a definition, instructions, positive/negative examples, and input/output instances - making it particularly valuable for few-shot learning.

```mermaid
graph TD
    subgraph "NIv2 Dataset Structure"
        NIv2["Natural Instructions v2"] --> Tasks["1,600+ Tasks"]
        Tasks --> TaskComponents["Task Components"]
        TaskComponents --> Definition["Definition"]
        TaskComponents --> Instructions["Instructions"]
        TaskComponents --> PositiveExamples["Positive Examples"]
        TaskComponents --> NegativeExamples["Negative Examples"]
        TaskComponents --> Instances["Input/Output Instances"]
    end
```

Sources: Based on the system diagrams provided

## NIv2 Exemplar Data Structure

In FLAN, the NIv2 exemplar data is organized as a dictionary mapping task names to lists of exemplar instances. Each exemplar is a structured example that can be used for few-shot demonstrations.

```mermaid
flowchart TD
    subgraph "NIv2 Exemplar Data"
        NIExData["NIv2 Exemplar Dictionary"] --> TaskA["Task A Exemplars"]
        NIExData --> TaskB["Task B Exemplars"]
        NIExData --> TaskC["Task C Exemplars"]
        NIExData --> OtherTasks["..."]
        
        TaskA --> ExA1["Exemplar A1"]
        TaskA --> ExA2["Exemplar A2"]
        
        subgraph "Exemplar Structure"
            ExA1 --> Input["Input"]
            ExA1 --> Output["Output"]
            ExA1 --> Metadata["Metadata"]
        end
    end
```

Each exemplar typically contains:
- Input text for the task
- Expected output/answer
- Metadata relevant to the task (e.g., options for multiple-choice tasks)

Sources: Based on the system diagrams provided

## Integration with Few-Shot Learning System

NIv2 exemplar data integrates with the FLAN few-shot learning system to provide demonstration examples that help models understand tasks through examples rather than just instructions.

```mermaid
flowchart LR
    subgraph "Few-Shot System"
        NIv2Ex["NIv2 Exemplar Data"] --> ExSelector["Exemplar Selector"]
        ExSelector --> ExPruner["Exemplar Pruner"]
        ExPruner --> FSTaskCreator["Few-Shot Task Creator"]
        
        TaskDef["Task Definition"] --> FSTaskCreator
        FSTemplate["Few-Shot Template"] --> FSTaskCreator
        
        FSTaskCreator --> FSTask["Few-Shot Task"]
        FSTask --> SeqIO["SeqIO TaskRegistry"]
    end
    
    subgraph "Exemplar Selection Process"
        ExSelector --> FilterByTask["Filter by Task Type"]
        FilterByTask --> SelectN["Select N Examples"]
        SelectN --> FormatExemplars["Format Exemplars"]
    end
```

The few-shot learning system:
1. Selects relevant exemplars from the NIv2 dictionary based on the task
2. Prunes and filters exemplars to fit within token constraints
3. Formats the exemplars according to the specified template
4. Combines exemplars with task instructions to create few-shot prompts

Sources: Based on the system diagrams provided

## Technical Implementation

The NIv2 exemplar data is implemented through several key components in the FLAN codebase:

```mermaid
classDiagram
    class NIv2ExemplarData {
        +task_to_exemplars: Dict
        +load_exemplars()
        +get_exemplars_for_task()
    }
    
    class FewShotSelector {
        +select_exemplars()
        +filter_exemplars()
        +format_exemplars()
    }
    
    class FewShotTaskRegistry {
        +register_few_shot_task()
        +create_few_shot_version()
    }
    
    NIv2ExemplarData --> FewShotSelector: provides exemplars
    FewShotSelector --> FewShotTaskRegistry: formatted exemplars
```

The exemplar selection and integration process typically follows these steps:

1. Load the NIv2 exemplar data from source files
2. For a given task, retrieve relevant exemplars
3. Select and prune exemplars based on token constraints and task requirements
4. Format the exemplars according to the few-shot template pattern
5. Create a few-shot version of the task with the formatted exemplars
6. Register the few-shot task with the SeqIO task registry

Sources: Based on the system diagrams provided

## Exemplar Usage in Mixtures

NIv2 exemplar data is used specifically in few-shot variants of tasks when creating mixtures. The following diagram shows how exemplars flow through the mixture creation process:

```mermaid
flowchart TD
    NIv2Ex["NIv2 Exemplar Data"] --> FSPrep["Few-Shot Preprocessor"]
    RawTasks["Task Definitions"] --> TaskReg["Task Registration"]
    FSPrep --> TaskReg
    
    TaskReg --> RegularTasks["Regular Tasks"]
    TaskReg --> FSTaskCreation["Few-Shot Task Creation"]
    
    NIv2Ex --> FSTaskCreation
    FSTemplate["Few-Shot Templates"] --> FSTaskCreation
    
    FSTaskCreation --> FSTasks["Few-Shot Tasks"]
    
    RegularTasks --> niv2_submix["niv2_submix Creation"]
    FSTasks --> niv2_submix
    
    niv2_submix --> zs_opt["Zero-shot with options"]
    niv2_submix --> fs_opt["Few-shot with options"]
    
    zs_opt --> final_mix["Final FLAN Mixture"]
    fs_opt --> final_mix
```

When creating the `niv2_submix`, the system generates both zero-shot and few-shot variants of tasks. The few-shot variants utilize the NIv2 exemplar data to create demonstrations before the actual task input.

Sources: Based on the system diagrams provided

## Usage Example

A typical workflow for working with NIv2 exemplar data in FLAN involves:

1. Loading the exemplar data
2. Creating few-shot tasks using the exemplars
3. Including these tasks in mixtures

Here's a simplified representation of how NIv2 exemplar data is used in few-shot task creation:

```
Task Input → Without Exemplars → "Classify the text: [INPUT]"
Task Input → With NIv2 Exemplars → "Classify the text:
Example 1 - Input: [EXEMPLAR_INPUT_1] Output: [EXEMPLAR_OUTPUT_1]
Example 2 - Input: [EXEMPLAR_INPUT_2] Output: [EXEMPLAR_OUTPUT_2]
Now classify: [INPUT]"
```

This demonstrates how NIv2 exemplars transform a zero-shot task into a few-shot task by providing demonstration examples.

Sources: Based on the system diagrams provided

## Configuration Options

When working with NIv2 exemplar data, several configuration options can affect exemplar selection and formatting:

| Configuration Option | Description | Default |
|----------------------|-------------|---------|
| `num_exemplars` | Number of exemplars to include | 2 |
| `exemplar_selection_method` | How to select exemplars (random, similar, etc.) | random |
| `max_exemplar_tokens` | Maximum tokens allowed for exemplars | 1024 |
| `exemplar_format` | Format template for exemplars | "Input: {input}\nOutput: {output}" |

These options can be configured when registering few-shot tasks to control how NIv2 exemplars are used.

Sources: Based on the system diagrams provided

---

# Page: Few-Shot Pruning and Filtering

# Few-Shot Pruning and Filtering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flan/v2/few_shot.py](flan/v2/few_shot.py)
- [flan/v2/preprocessors.py](flan/v2/preprocessors.py)

</details>



## Purpose and Scope

This document describes the few-shot pruning and filtering mechanisms in the FLAN instruction tuning framework. These mechanisms ensure that when few-shot examples are incorporated into task inputs, they are appropriately selected and truncated to fit model context windows while maintaining relevance. For information about general few-shot learning in FLAN, see [Few-Shot Learning](#6) and [Few-Shot Task Registration](#6.1).

## Overview

Few-shot pruning and filtering are crucial components of the FLAN architecture that address two key challenges:

1. **Context Length Management**: Language models have limited context windows. Few-shot examples need to be pruned to ensure they don't exceed these limits.
2. **Template Consistency**: In FLAN, examples can use different templates. Maintaining template consistency between few-shot examples and the input case is important for performance.

```mermaid
flowchart TD
    subgraph "Few-Shot Pruning and Filtering Pipeline"
        FewShotExample["Few-Shot Examples"]
        TokenCount["Token Counting"]
        TemplateCheck["Template Matching"]
        LengthPruning["Length-Based Pruning"]
        ZeroShotFilter["Zero-Shot Filtering"]
        FinalExamples["Pruned Examples"]
        
        FewShotExample --> TokenCount
        FewShotExample --> TemplateCheck
        TokenCount --> LengthPruning
        TemplateCheck --> TemplatePruning["Template-Based Pruning"]
        LengthPruning --> ZeroShotFilter
        TemplatePruning --> ZeroShotFilter
        ZeroShotFilter --> FinalExamples
    end
```

Sources: [flan/v2/preprocessors.py:514-569](), [flan/v2/few_shot.py:114-131]()

## Token-Based Pruning

Token-based pruning ensures that the combined length of few-shot examples and the input case doesn't exceed the model's context window.

### Token Counting Mechanism

Before pruning can occur, the system needs to determine the token count of each example:

1. The `get_fewshot_num_tokens` preprocessor computes token counts for both inputs and targets of each example
2. These counts are stored in the example as `inputs_num_tokens` and `targets_num_tokens`

### Length-Based Pruning Process

Once token counts are available, the `prune_fewshot_examples_by_length` preprocessor:

1. Calculates the cumulative sum of token lengths across all examples
2. Creates a boolean mask identifying which examples fit within the remaining context window
3. Applies this mask to keep only examples that fit
4. Updates the `num_exemplars` field to reflect the new count

```mermaid
sequenceDiagram
    participant Examples as "Few-Shot Examples"
    participant Counter as "get_fewshot_num_tokens"
    participant Pruner as "prune_fewshot_examples_by_length"
    participant Final as "Pruned Examples"
    
    Examples->>Counter: Pass examples
    Counter->>Counter: Count tokens for each example
    Counter->>Pruner: Examples with token counts
    Pruner->>Pruner: Calculate cumulative token sum
    Pruner->>Pruner: Create boolean mask for examples that fit
    Pruner->>Pruner: Apply mask to keep valid examples
    Pruner->>Final: Return pruned examples
```

Sources: [flan/v2/preprocessors.py:514-527](), [flan/v2/preprocessors.py:545-560]()

## Template-Based Pruning

FLAN uses various templates to format examples. To ensure consistency, template-based pruning filters out examples that don't match the template of the input case.

### Template Matching Process

The `prune_fewshot_examples_by_template_idx` preprocessor:

1. Compares the `_template_idx` of each training example with the input case
2. Creates a boolean mask identifying examples with matching templates
3. Applies this mask to keep only template-consistent examples
4. Updates the `num_exemplars` field to reflect the new count

This ensures that all few-shot examples use the same prompt template as the input example, which leads to more consistent model behavior.

```mermaid
flowchart TD
    Input["Input Example\n(template_idx = X)"]
    ExampleA["Example A\n(template_idx = X)"]
    ExampleB["Example B\n(template_idx = Y)"]
    ExampleC["Example C\n(template_idx = X)"]
    
    Input --> Check["Template Matching\n(prune_fewshot_examples_by_template_idx)"]
    ExampleA --> Check
    ExampleB --> Check
    ExampleC --> Check
    
    Check --> |"Matches"| Result["Pruned Examples"]
    
    Result --> ExampleA
    Result --> ExampleC
    
    class ExampleB dropped
    class ExampleA kept
    class ExampleC kept
```

Sources: [flan/v2/preprocessors.py:530-541]()

## Zero-Shot Filtering

After any pruning operation, an example might end up with zero exemplars. The `filter_zero_shot_in_few_shot` preprocessor removes these cases to ensure that every example intended for few-shot learning actually contains exemplars.

This filter is essential because:
1. It prevents degenerate cases where a few-shot task has no examples
2. It ensures evaluation metrics are consistent by excluding examples that would effectively be zero-shot

The implementation is straightforward:
```python
def filter_zero_shot_in_few_shot(dataset):
  def my_fn(example):
    return tf.greater(example["eval"]["num_exemplars"], 0)
  return dataset.filter(my_fn)
```

Sources: [flan/v2/preprocessors.py:563-569]()

## Integration with Task Registration

The pruning and filtering mechanisms are integrated into the FLAN system through the `register_few_shot_version_of_task` function in `few_shot.py`. This function creates few-shot versions of existing tasks with optional pruning and filtering.

### Configuration Parameters

Key parameters that control pruning and filtering:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `prune_exemplars` | Whether to apply length-based pruning | `False` |
| `max_input_length` | Maximum token length for inputs (required if `prune_exemplars=True`) | `None` |
| `prune_based_on_template_idx` | Whether to apply template-based pruning | `False` |

### Pruning Pipeline Integration

The function assembles a preprocessing pipeline that includes the necessary pruning and filtering steps:

```mermaid
flowchart TB
    subgraph "register_few_shot_version_of_task"
        Register["Task Registration"]
        
        subgraph "Preprocessing Pipeline Assembly"
            CheckTemplate{{"prune_based_on_template_idx?"}}
            CheckTemplate -->|"Yes"| AddTemplatePruning["Add Template Pruning"]
            CheckTemplate -->|"No"| SkipTemplatePruning["Skip Template Pruning"]
            
            CheckLength{{"prune_exemplars?"}}
            CheckLength -->|"Yes"| AddTokenCounter["Add Token Counter"]
            AddTokenCounter --> AddLengthPruning["Add Length Pruning"]
            CheckLength -->|"No"| SkipLengthPruning["Skip Length Pruning"]
            
            CheckAnyPruning{{"Any pruning enabled?"}}
            AddTemplatePruning --> CheckAnyPruning
            SkipTemplatePruning --> CheckAnyPruning
            AddLengthPruning --> CheckAnyPruning
            SkipLengthPruning --> CheckAnyPruning
            
            CheckAnyPruning -->|"Yes"| AddZeroShotFilter["Add Zero-Shot Filter"]
            CheckAnyPruning -->|"No"| SkipZeroShotFilter["Skip Zero-Shot Filter"]
        end
        
        Register --> CheckTemplate
        AddZeroShotFilter --> FinalPipeline["Final Preprocessing Pipeline"]
        SkipZeroShotFilter --> FinalPipeline
    end
```

Sources: [flan/v2/few_shot.py:114-131]()

## Code Organization

The few-shot pruning and filtering system is implemented across two main files:

1. **preprocessors.py**: Contains the core preprocessing functions that perform the actual pruning and filtering
   - `get_fewshot_num_tokens`: Token counting
   - `prune_fewshot_examples_by_template_idx`: Template-based pruning
   - `prune_fewshot_examples_by_length`: Length-based pruning
   - `filter_zero_shot_in_few_shot`: Zero-shot filtering

2. **few_shot.py**: Integrates the pruning and filtering into the task registration process
   - `register_few_shot_version_of_task`: Configures and applies pruning and filtering

```mermaid
classDiagram
    class FewShotPruningSystem {
        <<System>>
    }
    
    class TokenCounter {
        get_fewshot_num_tokens()
    }
    
    class TemplatePruner {
        prune_fewshot_examples_by_template_idx()
    }
    
    class LengthPruner {
        prune_fewshot_examples_by_length(max_input_length)
    }
    
    class ZeroShotFilter {
        filter_zero_shot_in_few_shot()
    }
    
    class TaskRegistration {
        register_few_shot_version_of_task(prune_exemplars, max_input_length, prune_based_on_template_idx)
    }
    
    FewShotPruningSystem --> TokenCounter
    FewShotPruningSystem --> TemplatePruner
    FewShotPruningSystem --> LengthPruner
    FewShotPruningSystem --> ZeroShotFilter
    FewShotPruningSystem --> TaskRegistration
    
    TaskRegistration ..> TokenCounter : uses
    TaskRegistration ..> TemplatePruner : uses
    TaskRegistration ..> LengthPruner : uses
    TaskRegistration ..> ZeroShotFilter : uses
```

Sources: [flan/v2/preprocessors.py:514-569](), [flan/v2/few_shot.py:43-181]()

## Example Usage

To create a task with few-shot pruning and filtering:

```python
register_few_shot_version_of_task(
    base_task_name="my_task",
    new_task_name="my_task_few_shot",
    num_shots=5,
    prune_exemplars=True,
    max_input_length=1024,
    prune_based_on_template_idx=True
)
```

This will create a few-shot version of "my_task" that:
1. Includes up to 5 few-shot examples
2. Prunes examples to fit within a 1024 token context window
3. Only includes examples that use the same template as the input case
4. Filters out any examples that end up with zero exemplars after pruning

Sources: [flan/v2/few_shot.py:43-181]()

---

# Page: Chain-of-Thought (CoT) Support

# Chain-of-Thought (CoT) Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flan/v2/cot_data/gsm8k_train.tsv](flan/v2/cot_data/gsm8k_train.tsv)
- [flan/v2/task_configs.py](flan/v2/task_configs.py)

</details>



Chain-of-Thought (CoT) is a key capability within the FLAN instruction tuning framework that enables models to generate step-by-step reasoning paths before producing final answers. This document covers the CoT implementation in FLAN v2, including dataset support, task configuration, and integration with the broader FLAN system. For information about Few-Shot learning capabilities, see [Few-Shot Learning](#6).

## 1. Overview of Chain-of-Thought

Chain-of-Thought support enables language models to explain their reasoning process, breaking down complex problems into intermediate steps before arriving at a final answer. In FLAN, CoT is implemented through specialized datasets where inputs are paired with not just answers but also reasoning steps.

```mermaid
flowchart LR
    subgraph "Chain-of-Thought Example"
        Input["Problem: If John has 5 apples and \ngives 2 to Mary, how many does he have left?"]
        Reasoning["Reasoning: John started with 5 apples. \nHe gave 2 apples to Mary. \nSo he has 5 - 2 = 3 apples left."]
        Answer["Answer: 3"]
        Input --> Reasoning --> Answer
    end
```

CoT enables models to learn explicit reasoning patterns, which can improve performance on complex tasks like mathematical word problems, logical reasoning, and multi-step inference.

Sources: [flan/v2/task_configs.py:74-104]()

## 2. CoT Datasets

FLAN incorporates several Chain-of-Thought datasets covering diverse reasoning tasks. These datasets are categorized into two types based on annotation quality:

1. **High-quality CoT datasets** (prefix: `cot_`)
2. **Lower-quality CoT datasets** (prefix: `stream_`)

### 2.1 Available CoT Datasets

| Dataset Name | Type | Description | Examples |
|--------------|------|-------------|----------|
| gsm8k | cot | Grade school math word problems | 7,473 |
| strategyqa | cot | Strategic reasoning questions | 2,061 |
| creak | cot | Commonsense reasoning | 6,915 |
| qasc | cot | Question answering | 1,084 |
| esnli | cot | Natural language inference with explanations | 36,174 |
| ecqa | cot | Commonsense question answering with explanations | 7,112 |
| sensemaking | cot | Common sense reasoning | 6,070 |
| aqua | stream | Algebraic word problems | 2,728 |
| qed | stream | Explanations for question answering | 5,154 |

The datasets are stored in TSV format with each example containing a problem statement, answer, and a reasoning path.

Sources: [flan/v2/task_configs.py:78-88](), [flan/v2/cot_data/gsm8k_train.tsv:1-20]()

### 2.2 CoT Dataset Structure

CoT datasets are structured as tab-separated values (TSV) files with three columns:

```
Question<tab>Answer<tab>Reasoning
```

For example, from the GSM8K dataset:

```
Natalia sold clips to 48 of her friends in April, and then she sold half as many clips in May. How many clips did Natalia sell altogether in April and May?	72	Natalia sold 48 / 2 = 24 clips in May. Natalia sold 48 + 24 = 72 clips altogether in April and May.
```

These datasets are designed to teach models to reproduce human-like reasoning paths.

Sources: [flan/v2/cot_data/gsm8k_train.tsv:1-3]()

## 3. CoT Task Configuration and Registration

CoT tasks are configured and registered in the FLAN system similar to other task types but with specific preprocessing requirements.

```mermaid
flowchart TB
    subgraph "CoT Task Registration Process"
        Data["CoT Dataset (.tsv)"]
        Config["Create TaskConfig"]
        Preproc["Add simple_cot_tsv preprocessor"]
        SourceInfo["Add source_info preprocessor"]
        Register["Register task in COT_TASK_CONFIGS"]
        
        Data --> Config
        Config --> Preproc
        Preproc --> SourceInfo
        SourceInfo --> Register
        
        subgraph "Optional Input Inversion"
            II_Copy["Copy task config"]
            II_SourceInfo["Update source_info with '_ii' suffix"]
            Register --> II_Copy
            II_Copy --> II_SourceInfo
            II_SourceInfo --> II_Register["Register in COT_II_TASK_CONFIGS"]
        end
    end
```

### 3.1 Task Configuration

CoT tasks are configured using the `TaskConfig` class with specialized preprocessors. For each dataset, a configuration is created that:

1. Defines the data source (path to TSV file)
2. Specifies the preprocessors for handling CoT data
3. Adds metadata about the source
4. Optionally creates an input-inverted version

A typical CoT task configuration looks like:

```python
COT_TASK_CONFIGS[f"{cot_type}_{dataset_name}"] = TaskConfig(
    source=seqio.TextLineDataSource(
        {"train": os.path.join(COT_DATA_PATH, f"{dataset_name}_train.tsv")},
        num_input_examples={"train": nlines}),
    preprocessors=[prep.simple_cot_tsv, cot_prep_fn],
    postprocess_fn=None,
    metric_fns=[],
)
```

Sources: [flan/v2/task_configs.py:90-98]()

### 3.2 Input Inversion

FLAN also supports "input inversion" for CoT tasks, where the model learns to generate questions given reasoning and answers. This provides additional training flexibility. Input inverted tasks are registered with the prefix `cot_input_inversion_`:

```python
cot_ii_tname = f"{cot_type}_input_inversion_{dataset_name}"
COT_II_TASK_CONFIGS[cot_ii_tname] = copy.deepcopy(COT_TASK_CONFIGS[f"{cot_type}_{dataset_name}"])
cot_ii_prep_fn = functools.partial(prep.add_source_info,
    task_name=f"{cot_type}_{dataset_name}_ii", task_source="CoT")
COT_II_TASK_CONFIGS[cot_ii_tname].preprocessors = COT_II_TASK_CONFIGS[cot_ii_tname].preprocessors[:-1] + [cot_ii_prep_fn]
```

Sources: [flan/v2/task_configs.py:99-104]()

## 4. CoT Preprocessing

Chain-of-Thought preprocessing in FLAN transforms the raw TSV data into the format needed for model training.

### 4.1 Simple CoT TSV Preprocessor

The main preprocessor for CoT data is `simple_cot_tsv`, which:

1. Parses the tab-separated entries
2. Extracts the question, answer, and reasoning path
3. Formats them according to FLAN's data structure

Additionally, each task receives a source info preprocessor (`add_source_info`) that adds metadata such as task name and source.

### 4.2 Preprocessor Data Flow

```mermaid
flowchart LR
    TSV["TSV File\n(Question, Answer, Reasoning)"] --> Parse["Parse Line"]
    Parse --> Extract["Extract Fields"]
    Extract --> Format["Format as FLAN Example"]
    Format --> Metadata["Add Source Metadata"]
    Metadata --> Final["Model-Ready Example"]
```

The preprocessed examples are then ready to be incorporated into different mixture templates, such as zero-shot or few-shot variations.

Sources: [flan/v2/task_configs.py:95]()

## 5. Integration with FLAN System

Chain-of-Thought capability is fully integrated with the broader FLAN instruction tuning system, enabling it to be part of different training mixtures.

### 5.1 CoT in FLAN Mixture Hierarchy

```mermaid
flowchart TD
    subgraph "FLAN Mixture Hierarchy"
        ALL["All Tasks"]
        
        ALL --> FLAN2021["FLAN 2021 Tasks"]
        ALL --> T0["T0/P3 Tasks"]
        ALL --> NIV2["Natural Instructions v2"]
        ALL --> COT["Chain-of-Thought Tasks"]
        ALL --> DIALOG["Dialog Tasks"]
        
        COT --> COT_HQ["High-Quality CoT\n(cot prefix)"]
        COT --> COT_LQ["Lower-Quality CoT\n(stream prefix)"]
        COT --> COT_II["Input Inverted CoT"]
        
        subgraph "Template Variations"
            ZS["Zero-shot"]
            FS["Few-shot"]
            OPT["With Options"]
            NOOPT["Without Options"]
        end
        
        COT_HQ & COT_LQ & COT_II --> ZS & FS & OPT & NOOPT
    end
```

CoT tasks can be used with different prompting templates (zero-shot, few-shot, with/without options) during mixture creation. The inclusion of CoT tasks in the FLAN mixture helps the model develop reasoning capabilities across different domains.

### 5.2 Task Mixing Process

After registration, CoT tasks become available for inclusion in FLAN's task mixtures:

1. CoT tasks are stored in the `COT_TASK_CONFIGS` and `COT_II_TASK_CONFIGS` dictionaries
2. These dictionaries are merged into `ALL_CANDIDATE_TASK_CONFIGS`
3. The mixture creation system selects tasks from this dictionary based on the desired mixture configuration
4. Tasks can be combined with different templates and rates to create the final training mixture

The system includes a special `cot_submix` that includes all Chain-of-Thought tasks grouped together.

Sources: [flan/v2/task_configs.py:267-270](), [flan/v2/task_configs.py:273-282]()

## 6. Use Cases and Benefits

Chain-of-Thought support in FLAN provides several key benefits:

1. **Improved reasoning capabilities**: Models learn to break down complex problems into steps
2. **Interpretability**: The reasoning paths make model thinking more transparent
3. **Versatility**: CoT can be applied to diverse reasoning tasks, from math to commonsense reasoning
4. **Instruction diversity**: Adds another dimension to FLAN's instruction tuning approach

The inclusion of both high-quality and lower-quality reasoning datasets provides robust training signal for models to develop step-by-step reasoning capabilities.

Sources: [flan/v2/task_configs.py:74-104]()

## Summary

Chain-of-Thought support is a crucial component of the FLAN instruction tuning framework, enabling models to learn explicit reasoning strategies. Through specialized datasets, task configurations, and preprocessing, FLAN incorporates CoT across various reasoning domains and integrates it seamlessly with the broader instruction tuning approach. The CoT capability contributes significantly to FLAN's effectiveness in training language models to solve complex reasoning tasks.

---

# Page: CoT Datasets

# CoT Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flan/v2/cot_data/gsm8k_train.tsv](flan/v2/cot_data/gsm8k_train.tsv)
- [flan/v2/cot_data/strategyqa_train.tsv](flan/v2/cot_data/strategyqa_train.tsv)
- [flan/v2/task_configs.py](flan/v2/task_configs.py)

</details>



This page provides detailed information about the Chain-of-Thought (CoT) datasets used in FLAN. Chain-of-Thought datasets contain examples with explicit step-by-step reasoning paths that lead to answers, designed to train language models to decompose complex problems into logical steps. For information about how CoT processing works, see [CoT Processing](#7.2).

## Overview of Chain-of-Thought Datasets

Chain-of-Thought (CoT) refers to a specific format of examples where the model is provided with not just input-output pairs, but also explicit reasoning steps that lead from the input to the output. This approach helps models learn to break down complex problems into intermediate steps, similar to how humans approach problems by thinking through them step-by-step.

In the FLAN framework, CoT datasets are one of the key dataset families that contribute to the overall instruction tuning mixture, alongside FLAN 2021, T0/P3, Natural Instructions v2, and Dialog Tasks.

```mermaid
flowchart TD
    Raw["Raw Datasets"] --> CoT["Chain-of-Thought Datasets"]
    CoT --> TaskReg["Task Registration"]
    TaskReg --> Mixtures["Mixture Creation"]
    
    subgraph "CoT Dataset Types"
        HighQuality["High-quality (cot)"]
        LowQuality["Low-quality (stream)"]
    end
    
    CoT --> HighQuality
    CoT --> LowQuality
    
    HighQuality --> |"gsm8k, strategyqa, creak, etc."| TaskReg
    LowQuality --> |"aqua, qed"| TaskReg
```

Sources: [flan/v2/task_configs.py:73-88]()

## Available CoT Datasets

FLAN includes several CoT datasets with varying numbers of examples:

| Dataset Name | Quality Type | Number of Examples | Description |
|--------------|--------------|-------------------|-------------|
| gsm8k | cot | 7,473 | Grade school math word problems |
| strategyqa | cot | 2,061 | Multi-step reasoning yes/no questions |
| creak | cot | 6,915 | Commonsense reasoning |
| qasc | cot | 1,084 | Question answering via sentence composition |
| esnli | cot | 36,174 | Natural language inference with explanations |
| ecqa | cot | 7,112 | Commonsense question answering with explanations |
| sensemaking | cot | 6,070 | Commonsense reasoning problems |
| aqua | stream | 2,728 | Algebraic word problems |
| qed | stream | 5,154 | Explanations for multiple-choice questions |

Sources: [flan/v2/task_configs.py:78-88]()

### Dataset Quality Types

CoT datasets are categorized into two quality types:

- **cot**: High-quality annotations with carefully curated reasoning paths
- **stream**: Lower-quality annotations that may contain less structured reasoning

This distinction helps the FLAN system apply appropriate processing to each dataset type.

Sources: [flan/v2/task_configs.py:75-76]()

## Data Format

CoT datasets in FLAN are stored as TSV (Tab-Separated Values) files with the following format:

```
question[TAB]answer[TAB]reasoning_path
```

For example, from the gsm8k dataset:

```
Natalia sold clips to 48 of her friends in April, and then she sold half as many clips in May. How many clips did Natalia sell altogether in April and May?[TAB]72[TAB]Natalia sold 48 / 2 = 24 clips in May. Natalia sold 48 + 24 = 72 clips altogether in April and May.
```

This format captures:
1. The input question/problem
2. The final answer
3. The step-by-step reasoning process leading to the answer

Sources: [flan/v2/cot_data/gsm8k_train.tsv:1-5](), [flan/v2/cot_data/strategyqa_train.tsv:1-5]()

## Dataset Examples

### GSM8K Example

GSM8K (Grade School Math 8K) contains grade school math word problems that require multi-step reasoning:

```
Question: Weng earns $12 an hour for babysitting. Yesterday, she just did 50 minutes of babysitting. How much did she earn?

Answer: 10

Reasoning: Weng earns 12 / 60 = $0.2 per minute. Working 50 minutes, she earned 0.2 x 50 = $10.
```

### StrategyQA Example

StrategyQA contains yes/no questions requiring multi-step reasoning:

```
Question: Are more people today related to Genghis Khan than Julius Caesar?

Answer: yes

Reasoning: Julius Caesar had three children. Genghis Khan had sixteen children. Modern geneticists have determined that out of every 200 men today has DNA that can be traced to Genghis Khan.
```

Sources: [flan/v2/cot_data/gsm8k_train.tsv:2](), [flan/v2/cot_data/strategyqa_train.tsv:1]()

## CoT Dataset Configuration in FLAN

The CoT datasets are configured in the task_configs.py file, where each dataset is assigned a task configuration:

```mermaid
flowchart LR
    CoTData["CoT Data Files"] --> TaskConfig["Task Configuration"]
    
    subgraph "Task Configuration Components"
        Source["Source (TextLineDataSource)"]
        Preprocessors["Preprocessors (simple_cot_tsv)"]
        MetaInfo["Source Info (task_name, task_source)"]
    end
    
    TaskConfig --> Source
    TaskConfig --> Preprocessors
    TaskConfig --> MetaInfo
    
    TaskConfig --> TaskRegistry["Task Registry"]
    TaskConfig --> II_Config["Input Inversion Configuration"]
    
    TaskRegistry --> Mixtures["Mixture Creation"]
    II_Config --> Mixtures
```

Sources: [flan/v2/task_configs.py:89-104]()

### Task Configuration Implementation

Each CoT dataset is registered using the `TaskConfig` structure with the following components:

1. **Source**: Uses `TextLineDataSource` to read from the TSV files stored in the CoT data directory
2. **Preprocessors**: Uses the `simple_cot_tsv` preprocessor to convert the raw data into the format needed for training
3. **Source Information**: Adds metadata about the task name and source (marked as "CoT")

For example, the task configuration for the "gsm8k" dataset would look like:

```python
COT_TASK_CONFIGS["cot_gsm8k"] = TaskConfig(
    source=seqio.TextLineDataSource(
        {"train": os.path.join(COT_DATA_PATH, "gsm8k_train.tsv")},
        num_input_examples={"train": 7473}),
    preprocessors=[prep.simple_cot_tsv, cot_prep_fn],
    postprocess_fn=None,
    metric_fns=[],
)
```

Sources: [flan/v2/task_configs.py:89-98]()

### Input Inversion Configuration

In addition to the standard configuration, each CoT dataset also has an "_input_inversion" configuration that allows for flipping the input and output format:

```python
cot_ii_tname = f"{cot_type}_input_inversion_{dataset_name}"
COT_II_TASK_CONFIGS[cot_ii_tname] = copy.deepcopy(COT_TASK_CONFIGS[f"{cot_type}_{dataset_name}"])
```

This creates alternative versions of each dataset that can be used for different types of training tasks.

Sources: [flan/v2/task_configs.py:99-104]()

## Integration with FLAN Architecture

CoT datasets are integrated into the FLAN architecture as part of the overall task configuration system:

```mermaid
flowchart TD
    subgraph "FLAN Task Configurations"
        FLAN_V0["FLAN_V0_TASK_CONFIGS"]
        COT["COT_TASK_CONFIGS"]
        DIALOG["DIALOG_TASK_CONFIGS"]
        T0["T0_TASK_CONFIGS"]
        NIV2["NIV2_TASK_CONFIGS"]
        COT_II["COT_II_TASK_CONFIGS"]
        DIALOG_II["DIALOG_II_TASK_CONFIGS"]
    end
    
    COT --> ALL["ALL_CANDIDATE_TASK_CONFIGS"]
    FLAN_V0 --> ALL
    DIALOG --> ALL
    T0 --> ALL
    NIV2 --> ALL
    COT_II --> ALL
    DIALOG_II --> ALL
    
    ALL --> Mixtures["Mixture Creation"]
    Mixtures --> |"training"| Model["Model Training"]
```

Sources: [flan/v2/task_configs.py:40-46](), [flan/v2/task_configs.py:274-282]()

All task configurations, including CoT, are added to the `ALL_CANDIDATE_TASK_CONFIGS` dictionary, which is then used for creating the various mixtures used in training.

## Significance in FLAN

CoT datasets play a crucial role in the FLAN instruction tuning framework because they:

1. Teach models to break down complex problems into smaller, manageable steps
2. Provide examples of explicit reasoning, which helps improve model transparency
3. Support training models to generate not just answers but also explanations for their answers
4. Enhance performance on tasks requiring multi-step reasoning

By including CoT datasets in the training mixture, FLAN helps create models that can better handle complex reasoning tasks and provide explanations for their answers.

Sources: [flan/v2/task_configs.py:73-104]()

---

# Page: CoT Processing

# CoT Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flan/v2/preprocessors.py](flan/v2/preprocessors.py)
- [flan/v2/task_configs.py](flan/v2/task_configs.py)

</details>



This document explains how Chain-of-Thought (CoT) data is processed within the FLAN instruction tuning framework. CoT is a reasoning technique where a language model generates intermediate reasoning steps before providing a final answer. This page details how CoT datasets are configured, preprocessed, and integrated into the FLAN training mixtures.

For information about available CoT datasets, see [CoT Datasets](#7.1).

## Overview of CoT Processing

Chain-of-Thought processing in FLAN enables models to learn step-by-step reasoning by providing examples where the path to an answer is explicitly shown. The CoT processing pipeline handles dataset loading, text preprocessing, and formatting for both high-quality and lower-quality reasoning annotations.

```mermaid
flowchart TD
    subgraph "CoT Processing Pipeline"
        TSV["CoT TSV Files"] --> Parser["simple_cot_tsv Parser"]
        Parser --> FieldExtraction["Extract question, answer, chain_of_thought"]
        FieldExtraction --> Formatting["Format with Templates"]
        Formatting --> Tokenization["Tokenize for Model"]
    end
    
    subgraph "CoT Data Types"
        HighQ["High-quality Annotations\n(cot)"]
        LowQ["Lower-quality Annotations\n(stream)"]
    end
    
    TSV --> HighQ & LowQ
    
    SourceInfo["Add source metadata"] --> Formatting
    MetaData["Task Configuration"] --> TSV
```

Sources: [flan/v2/preprocessors.py:926-940](), [flan/v2/task_configs.py:77-104]()

## CoT Data Configuration

FLAN's Chain-of-Thought datasets are configured in two quality tiers:
- **cot**: High-quality annotations with carefully crafted reasoning chains
- **stream**: Lower-quality annotations with more variable reasoning patterns

The system loads CoT data from TSV files with a consistent format. Each dataset is registered with task configurations that specify its source, preprocessors, and metadata.

| Dataset | Type | Examples | Description |
|---------|------|----------|-------------|
| gsm8k | cot | 7,473 | Grade school math problems |
| strategyqa | cot | 2,061 | Questions requiring multi-step reasoning |
| creak | cot | 6,915 | Commonsense reasoning examples |
| qasc | cot | 1,084 | Science question answering |
| esnli | cot | 36,174 | Natural language inference |
| ecqa | cot | 7,112 | Commonsense QA |
| sensemaking | cot | 6,070 | Reasoning about scenarios |
| aqua | stream | 2,728 | Algebraic word problems |
| qed | stream | 5,154 | Explanations for QA pairs |

Sources: [flan/v2/task_configs.py:77-104]()

## CoT Data Preprocessing

The preprocessing of CoT data involves several stages that transform raw TSV files into model-ready examples.

```mermaid
sequenceDiagram
    participant TSV as "TSV Data"
    participant Parser as "simple_cot_tsv"
    participant Clean as "Text Cleaning"
    participant Format as "Template Formatting"
    participant Model as "Model-Ready Data"
    
    TSV->>Parser: Raw TSV line
    Parser->>Clean: Extract fields
    Note over Parser: Split by tab separator
    Parser->>Clean: question, answer, chain_of_thought
    Clean->>Clean: Handle escape sequences
    Clean->>Clean: Fix newlines
    Clean->>Format: Structured example
    Format->>Format: Apply template pattern
    Format->>Model: Formatted inputs/targets
```

Sources: [flan/v2/preprocessors.py:926-940](), [flan/v2/task_configs.py:89-98]()

### TSV Data Parsing

The primary preprocessor for CoT data is `simple_cot_tsv`, which processes tab-separated files where:
- First column contains the question
- Second column contains the answer
- Third column contains the chain-of-thought reasoning steps

The function handles proper newline formatting and creates a structured example with separate fields:

```python
{
    "question": "...",
    "answer": "...",
    "chain_of_thought": "..."
}
```

Sources: [flan/v2/preprocessors.py:926-940]()

### CoT Text Cleaning

Several text cleaning operations are performed during processing:
- Converting escape sequences (`\\n`) to actual newlines
- Replacing `\n` with newlines
- Removing answer phrases from the chain-of-thought with `strip_the_answer_is_in_cot`

Sources: [flan/v2/preprocessors.py:930-934](), [flan/v2/preprocessors.py:1578-1580]()

## Template Application

CoT datasets support multiple template variations, allowing the same data to be formatted in different ways for training.

```mermaid
flowchart LR
    subgraph "CoT Template Variants"
        ZS["Zero-shot\nNo Exemplars"]
        FS["Few-shot\nWith Exemplars"]
        OPT["With Options\nMultiple Choice"]
        NOOPT["Without Options\nFree Response"]
    end
    
    CoT["CoT Example"] --> ZS & FS
    ZS --> OPT & NOOPT
    FS --> OPT & NOOPT
    
    Template["Template Patterns"] --> |Format| CoT
    
    subgraph "Example Templates"
        Q["Question: {question}"]
        QA["Question: {question}\nAnswer: {answer}"]
        QCA["Question: {question}\nLet me think: {chain_of_thought}\nAnswer: {answer}"]
    end
```

Sources: [flan/v2/preprocessors.py:227-235](), [flan/v2/task_configs.py:99-104]()

### Input Inversion Variants

FLAN supports "input inversion" variants for CoT tasks, where the input and output formats are swapped. This allows the system to train models on both:
- Forward direction: Given a question, generate reasoning + answer
- Inverted direction: Given reasoning steps, generate the question

These variants are created as separate tasks with "_input_inversion" in their names.

Sources: [flan/v2/task_configs.py:100-104]()

## Integration with FLAN Mixtures

The CoT tasks are integrated into FLAN's mixture system as a specific dataset family, alongside FLAN 2021, T0, NIv2, and Dialog datasets.

```mermaid
flowchart TD
    subgraph "Dataset Registry"
        CoTReg["CoT Task Registration"]
    end
    
    subgraph "Mixture Creation"
        CoTMix["cot_submix"]
        FinalMix["flan2022_submix"]
    end
    
    subgraph "Template Types"
        ZSO["Zero-shot with options"]
        ZSNO["Zero-shot no options"]
        FSO["Few-shot with options"]
        FSNO["Few-shot no options"]
    end
    
    CoTReg --> CoTMix
    CoTMix --> ZSO & ZSNO & FSO & FSNO
    ZSO & ZSNO & FSO & FSNO --> FinalMix
    
    TaskConfigs["CoT Task Configs"] --> CoTReg
    Preprocessors["CoT Preprocessors"] --> CoTReg
```

Sources: [flan/v2/task_configs.py:41-45](), [flan/v2/task_configs.py:273-278]()

## Technical Implementation Details

### Core Components

1. **CoT Task Configurations**: Defined in `task_configs.py`, these specify data sources, preprocessing functions, and metadata.

2. **CoT TSV Parser**: The `simple_cot_tsv` function in `preprocessors.py` that parses the raw TSV data.

3. **CoT Text Cleaning**: Functions like `strip_the_answer_is_in_cot` that handle specific aspects of CoT text formatting.

4. **Template Application**: A system of formatter functions that apply different prompt templates to the CoT data.

Sources: [flan/v2/task_configs.py:77-104](), [flan/v2/preprocessors.py:926-940]()

### Data Structure

The internal data structure for CoT examples after preprocessing includes:

```
{
  "question": The original question text,
  "answer": The final answer,
  "chain_of_thought": Step-by-step reasoning,
  "_task_name": Name of the CoT task,
  "_task_source": "CoT" (source identifier),
  "_template_idx": Template index (for multiple templates)
}
```

Sources: [flan/v2/preprocessors.py:926-940](), [flan/v2/task_configs.py:89-91]()

## Conclusion

The Chain-of-Thought processing system in FLAN enables the incorporation of reasoning-focused datasets that can help language models learn to solve complex problems through step-by-step thinking. The system supports both high-quality and lower-quality reasoning annotations, multiple template variations, and integration with the broader FLAN mixture framework.

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flan/v2/README.md](flan/v2/README.md)
- [flan/v2/run_example.py](flan/v2/run_example.py)
- [flan/v2/setup.sh](flan/v2/setup.sh)

</details>



This document provides comprehensive instructions on how to use the FLAN (Finetuned Language Net) collection for instruction tuning of language models. It covers setup procedures, how to use the provided mixtures, and techniques to create custom mixtures for specific use cases. For information about the overall architecture of FLAN v2, see [FLAN v2 Architecture](#2).

## 8.1 Setup and Installation

Setting up the FLAN repository requires installing the necessary dependencies and unzipping the Natural Instructions v2 (NIv2) exemplar data used for few-shot learning.

### Requirements and Initial Setup

```bash
# Install required packages
bash setup.sh
```

The setup script performs the following key operations:
1. Upgrades pip
2. Installs dependencies listed in `requirements.txt`
3. Extracts the NIv2 exemplar data files needed for few-shot learning

Sources: [flan/v2/setup.sh:1-13]()

### File Structure Overview

```mermaid
flowchart TD
    subgraph "FLAN Repository"
        root["FLAN Root"]
        v2["flan/v2/"]
        mixtures["mixtures.py"]
        run["run_example.py"]
        setup["setup.sh"]
        niv2["niv2_few_shot_data/"]
        exemplars["niv2_exemplars.jsonl-*"]
    end
    
    root --> v2
    v2 --> mixtures
    v2 --> run
    v2 --> setup
    v2 --> niv2
    niv2 --> exemplars
```

Sources: [flan/v2/README.md:1-48](), [flan/v2/setup.sh:1-13]()

## 8.2 Example Usage

FLAN provides pre-defined mixtures that can be used for instruction tuning. These mixtures combine different datasets in specific proportions, with various template styles.

### Available Mixtures

The FLAN Collection consists of several sub-mixtures, each representing different types of tasks and instruction formats:

| Submixture | Description | Content |
|------------|-------------|---------|
| `flan2021_submix` | Original FLAN datasets | Various NLP tasks from Flan 2021 |
| `t0_submix` | P3 datasets | Tasks from P3 excluding Flan 2021 |
| `niv2_submix` | Super-Natural Instructions | Diverse task instructions |
| `cot_submix` | Chain-of-Thought datasets | Reasoning-focused datasets |
| `dialog_submix` | Dialog datasets | Conversational tasks |

Each submixture is available in different template variations:
- `zsopt`: Zero-shot prompts with answer options included
- `fsopt`: Few-shot prompts with answer options included
- `zsnoopt`: Zero-shot prompts without answer options
- `fsnoopt`: Few-shot prompts without answer options

Sources: [flan/v2/README.md:7-18](), [flan/v2/run_example.py:16-73]()

### Using Predefined Mixtures

Here's how to use the predefined mixtures in your code:

```python
import seqio
import flan.v2.mixtures

# Example 1: Using just the chain-of-thought zero-shot data
cot_zs_mixture = seqio.get_mixture_or_task('cot_zsopt')

# Example 2: Using all chain-of-thought templates together
cot_mixture = seqio.get_mixture_or_task('cot_submix')

# Example 3: Using the full Flan Collection
flan_collection = seqio.get_mixture_or_task('flan2022_submix')
```

The mixtures can be used to retrieve datasets for model training or evaluation:

```python
# Configure sequence lengths for inputs and targets
dataset = selected_mixture.get_dataset(
    sequence_length={"inputs": 2056, "targets": 512},
    num_epochs=1,
    shuffle=True,
    copy_pretokenized=True,
    # Track metadata for each example
    passthrough_features=["_template_idx", "_task_source", "_task_name", 
                         "_template", "_template_type"]
)
```

Sources: [flan/v2/run_example.py:76-103]()

### Mixture Architecture and Composition

The following diagram illustrates how the different mixtures are composed and their relationships:

```mermaid
flowchart TD
    subgraph "Submixtures"
        flan["flan2021_submix"]
        t0["t0_submix"]
        niv2["niv2_submix"]
        cot["cot_submix"]
        dialog["dialog_submix"]
    end
    
    subgraph "Template Variations"
        zsopt["Zero-shot with options (zsopt)"]
        fsopt["Few-shot with options (fsopt)"]
        zsnoopt["Zero-shot no options (zsnoopt)"]
        fsnoopt["Few-shot no options (fsnoopt)"]
    end
    
    flan --> zsopt & fsopt & zsnoopt & fsnoopt
    t0 --> zsopt & fsopt & zsnoopt & fsnoopt
    niv2 --> zsopt & fsopt
    cot --> zsopt & fsopt
    dialog --> zsopt & fsopt
    
    zsopt & fsopt & zsnoopt & fsnoopt --> final["flan2022_submix (Final Collection)"]
    
    style flan fill:#f5f5f5,stroke:#333,stroke-width:1px
    style t0 fill:#f5f5f5,stroke:#333,stroke-width:1px
    style niv2 fill:#f5f5f5,stroke:#333,stroke-width:1px
    style cot fill:#f5f5f5,stroke:#333,stroke-width:1px
    style dialog fill:#f5f5f5,stroke:#333,stroke-width:1px
    style final fill:#f5f5f5,stroke:#333,stroke-width:2px
```

The final `flan2022_submix` combines the submixtures with the following mixing rates:
- `flan2021_submix`: 40%
- `t0_submix`: 32%
- `niv2_submix`: 20%
- `cot_submix`: 5%
- `dialog_submix`: 3%

Sources: [flan/v2/run_example.py:25-73]()

### Data Processing Flow

```mermaid
flowchart LR
    subgraph "Mixture Selection"
        mix["seqio.get_mixture_or_task()"]
    end
    
    subgraph "Dataset Generation"
        get["mixture.get_dataset()"]
        params["sequence_length, num_epochs, shuffle"]
        features["passthrough_features"]
    end
    
    subgraph "Data Iteration"
        iterate["enumerate(dataset)"]
        extract["Extract inputs_pretokenized, targets_pretokenized"]
        metadata["Extract _task_name, _template_type, etc."]
    end
    
    mix --> get
    params --> get
    features --> get
    get --> iterate
    iterate --> extract
    iterate --> metadata
    
    style mix fill:#f5f5f5,stroke:#333,stroke-width:1px
    style get fill:#f5f5f5,stroke:#333,stroke-width:1px
    style iterate fill:#f5f5f5,stroke:#333,stroke-width:1px
```

Sources: [flan/v2/run_example.py:76-119]()

### Extracting and Saving Data

You can extract and save data from your selected mixture using the following pattern:

```python
# Initialize storage for examples and counters
save_data = []
source_counter = defaultdict(lambda: 0)
NUM_SAMPLES = 100  # Adjust as needed

# Iterate through the dataset (use dataset.take(NUM_SAMPLES) for a limited sample)
for i, ex in enumerate(dataset.take(NUM_SAMPLES)):
    # Track data sources
    source_counter[ex["_task_name"].numpy()] += 1
    
    # Save the input and target text
    save_data.append((
        ex["inputs_pretokenized"].numpy().decode(),
        ex["targets_pretokenized"].numpy().decode()
    ))
    
    # Optional progress reporting
    if i % 100000 == 0:
        print(i)

# Print statistics and samples
print(f"Data Submixture Counts: {source_counter}")
print(save_data[0])  # Print first example
```

Sources: [flan/v2/run_example.py:105-119]()

## 8.3 Creating Custom Mixtures

You can create custom mixtures by modifying the mixing rates of existing submixtures or by defining entirely new submixtures.

### Custom Mixing Rates

To create a custom mixture with different mixing rates:

```python
import seqio

# Create a custom mixture with modified weights
seqio.MixtureRegistry.add(
    'my_custom_mixture',
    tasks=[
        ('flan2021_submix', 0.5),    # 50% Flan 2021
        ('cot_submix', 0.3),         # 30% Chain-of-Thought
        ('dialog_submix', 0.2),      # 20% Dialog
    ])

# Use your custom mixture
custom_mixture = seqio.get_mixture_or_task('my_custom_mixture')
```

Sources: [flan/v2/run_example.py:64-73]()

### Creating New Submixtures

You can create new submixtures by combining different template variations:

```python
# Create a custom submixture with just zero-shot templates
seqio.MixtureRegistry.add(
    'zeroshot_only_submix',
    tasks=[
        ('flan_zsopt', 0.5),      # 50% Flan zero-shot with options
        ('flan_zsnoopt', 0.5),    # 50% Flan zero-shot without options
    ])

# Create a custom submixture with just few-shot templates
seqio.MixtureRegistry.add(
    'fewshot_only_submix',
    tasks=[
        ('flan_fsopt', 0.5),      # 50% Flan few-shot with options
        ('flan_fsnoopt', 0.5),    # 50% Flan few-shot without options
    ])
```

Sources: [flan/v2/run_example.py:25-62]()

### Downloading Pre-generated Submixtures

If you don't want to generate the submixtures yourself, you can download pre-generated versions from Hugging Face:

| Submixture | Hugging Face Dataset |
|------------|----------------------|
| Flan2021   | conceptofmind/flan2021_submix_original |
| T0         | conceptofmind/t0_submix_original |
| NIv2       | conceptofmind/niv2_submix_original |
| CoT        | conceptofmind/cot_submix_original |
| Dialog     | conceptofmind/dialog_submix_original |

To create the final Flan Collection mixture, simply mix these 5 submixtures according to the mixture rates defined in the `flan2022_submix`.

Sources: [flan/v2/README.md:11-19]()

### Caching Recommendations

Since the FLAN collection involves downloading and processing large amounts of data, it's recommended to:

1. Start with individual submixtures rather than the full collection
2. Cache datasets when using SeqIO/T5X for training
3. For the full collection, first cache each submixture separately:
   - `cot_submix`
   - `flan2021_submix`
   - `dialog_submix`
   - `t0_submix`
   - `niv2_submix`

Sources: [flan/v2/README.md:29-30](), [flan/v2/run_example.py:86-89]()

### Potential Issues and Solutions

Be aware of potential issues when working with the FLAN collection:

1. **Data Volume**: Processing dozens of GBs of data might not be feasible in a single run.
2. **Checksum Errors**: If you encounter checksum errors from Tensorflow Datasets (TFDS), try:
   - Updating to the latest `tfds-nightly`
   - Loading problematic datasets directly with `tfds.load(...)`
3. **Dataset Availability**: Some datasets may require manual download or approval over time.

Sources: [flan/v2/README.md:29-33]()

---

# Page: Setup and Installation

# Setup and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flan/v2/README.md](flan/v2/README.md)
- [flan/v2/run_example.py](flan/v2/run_example.py)
- [flan/v2/setup.sh](flan/v2/setup.sh)

</details>



This document provides instructions for setting up and installing the FLAN v2 instruction tuning framework. It covers the prerequisites, installation steps, verification of your setup, and common troubleshooting issues. For information on using FLAN v2 after installation, see [Example Usage](#8.2) and [Creating Custom Mixtures](#8.3).

## Prerequisites

Before installing FLAN v2, you should have:

- Python 3.7 or higher
- Git installed
- Sufficient disk space (>50GB recommended) for dataset caching
- GPU resources for actual training (though installation and example runs can work on CPU)

## Installation Process Overview

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Install Dependencies"]
    B --> C["Extract NIv2 Data"]
    C --> D["Verify Installation"]
    D --> E["Configure PYTHONPATH"]
    E --> F["Run Example Script"]
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
    style D stroke-width:2px
```

Sources: [flan/v2/setup.sh](), [flan/v2/README.md:24-27]()

## Detailed Installation Steps

### 1. Clone the Repository

```bash
git clone https://github.com/google-research/FLAN.git
cd FLAN
```

### 2. Run the Setup Script

The setup script installs the required dependencies and extracts necessary data files:

```bash
bash setup.sh
```

This script performs the following operations:
- Updates pip to the latest version
- Installs dependencies from requirements.txt
- Extracts the NIv2 exemplar data files needed for few-shot learning

Sources: [flan/v2/setup.sh:1-13]()

### 3. Set Up Python Path

To ensure Python can find all necessary modules, set the PYTHONPATH environment variable:

```bash
export PYTHONPATH=.
# Or for a single command:
PYTHONPATH=. python flan/v2/run_example.py
```

Sources: [flan/v2/README.md:25-26]()

## System Component Relationships

```mermaid
flowchart LR
    subgraph "Installation Components"
        requirements["requirements.txt"] --> setup["setup.sh"]
        niv2zip["NIv2 Exemplar Data\n(Zipped)"] --> setup
    end
    
    subgraph "Runtime Components"
        setup --> mixtures["flan/v2/mixtures.py"]
        setup --> runscript["flan/v2/run_example.py"]
        mixtures --> runscript
    end
    
    runscript --> OUTPUT["Generated Examples"]
    
    style requirements stroke-width:1px
    style setup stroke-width:2px
    style mixtures stroke-width:2px
    style runscript stroke-width:2px
```

Sources: [flan/v2/setup.sh](), [flan/v2/README.md:21-22](), [flan/v2/run_example.py:13]()

## Verifying Installation

To verify that your installation is working correctly, run the example script:

```bash
PYTHONPATH=. python flan/v2/run_example.py
```

This script demonstrates how to use various mixtures from FLAN v2 and outputs sample examples from the selected mixture.

### Expected Output

The script will:
1. Instantiate a submixture (default is 'cot_zsopt')
2. Create a dataset from the mixture
3. Sample and display a few examples
4. Show the distribution of task sources in the samples

You should see output similar to:

```
Data Submixture Counts: defaultdict(<function <lambda> at 0x...>, {'task_name_1': X, 'task_name_2': Y, ...})
(b'input text example', b'target text example')
```

Sources: [flan/v2/run_example.py:76-119]()

## Available Submixtures

FLAN v2 provides several submixtures that you can experiment with after installation:

| Submixture | Description | Components |
|------------|-------------|------------|
| cot_submix | Chain-of-thought datasets | cot_zsopt, cot_fsopt |
| dialog_submix | Dialog datasets | dialog_zsopt, dialog_fsopt |
| niv2_submix | Super-Natural Instructions | niv2_zsopt, niv2_fsopt |
| flan2021_submix | Original Flan 2021 datasets | flan_zsopt, flan_fsopt, flan_zsnoopt, flan_fsnoopt |
| t0_submix | P3 datasets (excluding Flan 2021) | t0_zsopt, t0_fsopt, t0_zsnoopt, t0_fsnoopt |
| flan2022_submix | The complete Flan Collection | All submixtures with specific mixing rates |

Sources: [flan/v2/run_example.py:19-73](), [flan/v2/README.md:7-9]()

## Data Processing Flow

```mermaid
flowchart TD
    subgraph "Post-Installation Data Flow"
        mixture["Mixture Selection\ne.g., 'cot_zsopt'"] --> dataset["Dataset Creation\nsequence_length, shuffle, etc."]
        dataset --> processing["Processing\nPretokenization, Feature Extraction"]
        processing --> examples["Generated Examples\nInputs/Targets pairs"]
    end
    
    subgraph "Important Parameters"
        seqlen["Sequence Lengths:\nINPUT_SEQ_LEN = 2056\nTARGET_SEQ_LEN = 512"]
        features["Passthrough Features:\n_template_idx, _task_source\n_task_name, _template\n_template_type"]
    end
    
    seqlen --> dataset
    features --> dataset
    
    style mixture stroke-width:2px
    style dataset stroke-width:2px
    style processing stroke-width:2px
    style examples stroke-width:2px
```

Sources: [flan/v2/run_example.py:94-104]()

## Common Issues and Troubleshooting

### Dataset Processing Limitations

The FLAN v2 scripts download and process dozens of gigabytes of data, which may not be feasible in a single run. It's recommended to:

- Start with individual submixtures like `cot_submix`, `flan2021_submix`, etc.
- Use SeqIO/T5X caching for training purposes
- Collect raw text/JSON data using the example script if not using SeqIO

Sources: [flan/v2/README.md:29]()

### Missing Datasets

Some datasets from the original Flan Collection are not included in these generation scripts due to legal constraints:
- Dr Repair datasets
- Deepmind Code Contests
- Task Master

As a result, there is no Program Synthesis submixture as described in the paper.

Sources: [flan/v2/README.md:31]()

### Checksum Errors

If you encounter checksum errors from Tensorflow Datasets (TFDS):

1. Update to the latest `tfds-nightly`
2. Try loading the problematic dataset directly with `tfds.load(...)`
3. Be aware that some datasets may require manual download or may no longer be available

Sources: [flan/v2/README.md:33]()

### Large Dataset Memory Requirements

When running the full `flan2022_submix`, you may encounter memory issues. To mitigate:

1. Cache individual submixtures separately:
   - `cot_submix`
   - `flan2021_submix`
   - `dialog_submix`
   - `t0_submix`
   - `niv2_submix`
2. Then combine them using the mixing rates defined in the example script

Sources: [flan/v2/README.md:87-89](), [flan/v2/run_example.py:65-73]()

## Next Steps

After successful installation, you can:
- Explore different submixtures and their templates
- Create custom mixtures for specific use cases
- Use the processed data for instruction tuning of language models

For more details on how to use FLAN v2, see [Example Usage](#8.2) and [Creating Custom Mixtures](#8.3).

Sources: [flan/v2/README.md:21-22]()

---

# Page: Example Usage

# Example Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flan/v2/README.md](flan/v2/README.md)
- [flan/v2/run_example.py](flan/v2/run_example.py)
- [flan/v2/setup.sh](flan/v2/setup.sh)

</details>



This page provides a practical guide to using the FLAN instruction tuning framework. It demonstrates how to access and utilize the predefined FLAN mixtures and how to process the resulting datasets. For information on initial setup and installation, see [Setup and Installation](#8.1). For instructions on creating your own custom mixtures, see [Creating Custom Mixtures](#8.3).

## Basic Usage Flow

The typical workflow for using FLAN involves selecting one or more mixtures, loading the corresponding datasets, and processing the examples for model training or analysis.

```mermaid
flowchart LR
    Setup["Setup Environment"] --> Import["Import Mixtures"]
    Import --> Select["Select Mixture/Task"]
    Select --> Load["Load Dataset"]
    Load --> Process["Process Examples"]
    Process --> Train["Train Model"]
    Process --> Analyze["Analyze Data"]
    
    subgraph "FLAN Usage Phases"
        Import
        Select
        Load
        Process
    end
```

Sources: [flan/v2/README.md:21-22](), [flan/v2/run_example.py:76-93]()

## Setting Up and Importing FLAN

After completing the installation steps described in [Setup and Installation](#8.1), you can import the FLAN mixtures module and access the predefined mixtures:

```mermaid
flowchart TD
    Setup["Run setup.sh"] --> Import["Import flan.v2.mixtures"]
    Import --> Access["Access predefined mixtures"]
    Access --> Submixtures["Available Submixtures"]
    Submixtures --> COT["cot_submix"]
    Submixtures --> DIALOG["dialog_submix"]
    Submixtures --> NIV2["niv2_submix"]
    Submixtures --> FLAN2021["flan2021_submix"]
    Submixtures --> T0["t0_submix"]
    Submixtures --> FLAN2022["flan2022_submix"]
```

Sources: [flan/v2/README.md:24-27](), [flan/v2/setup.sh:1-13]()

## Selecting Mixtures

FLAN offers several predefined mixtures that you can use depending on your requirements. The key distinction between mixtures is their template styles:

- **ZS**: Zero-shot prompts (no examples provided in the prompt)
- **FS**: Few-shot prompts (includes examples in the prompt)
- **OPT**: Answer options included in the template (for multiple-choice tasks)
- **NOOPT**: Answer options not included in the template

Here are three common usage examples:

1. **Using a specific template type**: For example, to use only chain-of-thought zero-shot data:
   ```python
   selected_mixture = seqio.get_mixture_or_task('cot_zsopt')
   ```

2. **Using a submixture**: To use all chain-of-thought templates together:
   ```python
   selected_mixture = seqio.get_mixture_or_task('cot_submix')
   ```

3. **Using the full FLAN collection**: To use the complete FLAN mixture:
   ```python
   selected_mixture = seqio.get_mixture_or_task('flan2022_submix')
   ```

Sources: [flan/v2/run_example.py:20-24](), [flan/v2/run_example.py:79-89]()

## FLAN Mixture Composition

The FLAN collection is composed of various submixtures, each with specific template variations and mixing rates. The structure of these mixtures and their components can be represented as follows:

```mermaid
flowchart TD
    FLAN2022["flan2022_submix"]
    
    FLAN2022 --> |40%| FLAN2021["flan2021_submix"]
    FLAN2022 --> |32%| T0["t0_submix"]
    FLAN2022 --> |20%| NIV2["niv2_submix"]
    FLAN2022 --> |5%| COT["cot_submix"]
    FLAN2022 --> |3%| DIALOG["dialog_submix"]
    
    FLAN2021 --> |25%| FLAN_ZSOPT["flan_zsopt"]
    FLAN2021 --> |25%| FLAN_FSOPT["flan_fsopt"]
    FLAN2021 --> |25%| FLAN_ZSNOOPT["flan_zsnoopt"]
    FLAN2021 --> |25%| FLAN_FSNOOPT["flan_fsnoopt"]
    
    T0 --> |25%| T0_ZSOPT["t0_zsopt"]
    T0 --> |25%| T0_FSOPT["t0_fsopt"]
    T0 --> |25%| T0_ZSNOOPT["t0_zsnoopt"]
    T0 --> |25%| T0_FSNOOPT["t0_fsnoopt"]
    
    NIV2 --> |50%| NIV2_ZSOPT["niv2_zsopt"]
    NIV2 --> |50%| NIV2_FSOPT["niv2_fsopt"]
    
    COT --> |50%| COT_ZSOPT["cot_zsopt"]
    COT --> |50%| COT_FSOPT["cot_fsopt"]
    
    DIALOG --> |50%| DIALOG_ZSOPT["dialog_zsopt"]
    DIALOG --> |50%| DIALOG_FSOPT["dialog_fsopt"]
```

Sources: [flan/v2/run_example.py:25-73]()

## Loading and Processing Datasets

After selecting a mixture, you can load the corresponding dataset and process the examples:

```mermaid
flowchart LR
    Select["seqio.get_mixture_or_task()"] --> Load["selected_mixture.get_dataset()"]
    Load --> Process["Process Examples"]
    Process --> Extract["Extract Data Fields"]
    
    subgraph "Dataset Configuration Parameters"
        SEQ_LEN["sequence_length"]
        EPOCHS["num_epochs"]
        SHUFFLE["shuffle"]
        PRETOK["copy_pretokenized"]
        FEATURES["passthrough_features"]
    end
    
    SEQ_LEN & EPOCHS & SHUFFLE & PRETOK & FEATURES --> Load
```

Here's an example of loading a dataset with specific configuration parameters:

```python
INPUT_SEQ_LEN = 2056
TARGET_SEQ_LEN = 512
dataset = selected_mixture.get_dataset(
    sequence_length={"inputs": INPUT_SEQ_LEN, "targets": TARGET_SEQ_LEN},
    num_epochs=1,
    shuffle=True,
    copy_pretokenized=True,
    # Track metadata for each example
    passthrough_features=["_template_idx", "_task_source", "_task_name", "_template", "_template_type"]
)
```

Sources: [flan/v2/run_example.py:94-103]()

## Extracting and Analyzing Examples

Once you have loaded the dataset, you can extract and analyze the examples:

```mermaid
flowchart TD
    Dataset["dataset"] --> Iterate["Iterate Through Examples"]
    Iterate --> Extract["Extract Fields"]
    Extract --> Input["inputs_pretokenized"]
    Extract --> Target["targets_pretokenized"]
    Extract --> Metadata["Metadata Fields"]
    Metadata --> TaskName["_task_name"]
    Metadata --> TaskSource["_task_source"]
    Metadata --> Template["_template"]
    Metadata --> TemplateType["_template_type"]
    
    Input & Target & Metadata --> Process["Process or Store"]
    Process --> Count["Count by Source"]
    Process --> Save["Save Examples"]
    Process --> Analyze["Analysis"]
```

Here's an example of extracting data and counting examples by source:

```python
save_data = []
source_counter = defaultdict(lambda: 0)
NUM_SAMPLES = 100

for i, ex in enumerate(dataset.take(NUM_SAMPLES)):
    source_counter[ex["_task_name"].numpy()] += 1
    save_data.append((
        ex["inputs_pretokenized"].numpy().decode(),
        ex["targets_pretokenized"].numpy().decode()
    ))
    if i % 100000 == 0:
        print(i)

print(f"Data Submixture Counts: {source_counter}")
print(save_data[0])
```

Sources: [flan/v2/run_example.py:105-119]()

## Example Dataset Structure

Each example in a FLAN dataset typically has the following structure:

| Field | Description |
|-------|-------------|
| `inputs_pretokenized` | The instruction prompt (input) as text |
| `targets_pretokenized` | The expected output as text |
| `_task_name` | The name of the task this example came from |
| `_task_source` | The source dataset (e.g., flan2021, t0, niv2) |
| `_template` | The specific template used to format the example |
| `_template_type` | The template type (e.g., zsopt, fsopt, zsnoopt) |
| `_template_idx` | The index of the template used |

Sources: [flan/v2/run_example.py:102-114]()

## Practical Considerations

When working with FLAN mixtures, keep these practical considerations in mind:

1. **Data Size**: The full FLAN collection consists of dozens of GB of data, which may be too large to process in a single run. Consider starting with individual submixtures.

2. **Caching**: If you're using SeqIO/T5X for training, it's recommended to cache the datasets for better performance.

3. **Processing Options**:
   - For a full epoch: Use `enumerate(dataset)` without limiting iterations
   - For a fixed number of samples: Use `dataset.take(NUM_SAMPLES)`

4. **Resource Requirements**: Processing large mixtures like `flan2022_submix` requires significant computational resources. Start with smaller submixtures like `cot_submix` if resources are limited.

Sources: [flan/v2/README.md:29-33](), [flan/v2/run_example.py:87-89]()

## Complete Usage Example

Here's a complete example showing the typical usage flow for FLAN:

```python
# Import required modules
import seqio
import tensorflow as tf
from collections import defaultdict
import flan.v2.mixtures

# Select a mixture (start with a smaller one if resources are limited)
selected_mixture = seqio.get_mixture_or_task('cot_submix')

# Configure and load the dataset
INPUT_SEQ_LEN = 2056
TARGET_SEQ_LEN = 512
dataset = selected_mixture.get_dataset(
    sequence_length={"inputs": INPUT_SEQ_LEN, "targets": TARGET_SEQ_LEN},
    num_epochs=1,
    shuffle=True,
    copy_pretokenized=True,
    passthrough_features=["_template_idx", "_task_source", "_task_name", "_template", "_template_type"]
)

# Process examples
save_data = []
source_counter = defaultdict(lambda: 0)
NUM_SAMPLES = 100

for i, ex in enumerate(dataset.take(NUM_SAMPLES)):
    source_counter[ex["_task_name"].numpy()] += 1
    save_data.append((
        ex["inputs_pretokenized"].numpy().decode(),
        ex["targets_pretokenized"].numpy().decode()
    ))

# Print statistics
print(f"Data Submixture Counts: {source_counter}")
print(f"Example input: {save_data[0][0]}")
print(f"Example target: {save_data[0][1]}")
```

Sources: [flan/v2/run_example.py:1-119]()

---

# Page: Creating Custom Mixtures

# Creating Custom Mixtures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flan/v2/README.md](flan/v2/README.md)
- [flan/v2/mixtures_utils.py](flan/v2/mixtures_utils.py)
- [flan/v2/run_example.py](flan/v2/run_example.py)
- [flan/v2/setup.sh](flan/v2/setup.sh)

</details>



## Purpose and Scope

This document explains how to create custom mixtures in the FLAN instruction tuning framework. Mixtures are collections of tasks combined with specific mixing rates and template formats used for model training. For information about predefined submixtures, see [Sub-mixtures](#5.1). For details on configuring existing mixtures, see [Mixture Configuration](#5.2).

The FLAN codebase provides utilities for:
- Combining different task types (FLAN 2021, T0, NIv2, CoT, Dialog) with controlled proportions
- Applying template styles (zero-shot/few-shot with/without options)
- Setting example caps to limit dataset contributions
- Creating specialized training data for targeted model capabilities

Sources: [flan/v2/README.md:22-27](), [flan/v2/mixtures_utils.py:15-16]()

## Mixture Architecture

The following diagram illustrates how mixtures are structured in the FLAN system:

```mermaid
flowchart TD
    TaskReg["seqio.TaskRegistry"] --> |"get tasks"| SubM["Sub-mixtures"]
    Templates["Template Dictionaries"] --> |"formatting"| SubM
    
    subgraph "Sub-mixture Creation"
        F2021["flan2021_submix"]
        T0["t0_submix"]
        NIV2["niv2_submix"]
        COT["cot_submix"]
        DIAL["dialog_submix"]
    end
    
    SubM --> F2021 & T0 & NIV2 & COT & DIAL
    
    subgraph "Template Variants"
        ZSOPT["zsopt"]
        FSOPT["fsopt"]
        ZSNOOPT["zsnoopt"]
        FSNOOPT["fsnoopt"]
    end
    
    F2021 & T0 --> |"variants"| ZSOPT & FSOPT & ZSNOOPT & FSNOOPT
    NIV2 & COT & DIAL --> |"variants"| ZSOPT & FSOPT
    
    ZSOPT & FSOPT & ZSNOOPT & FSNOOPT --> |"seqio.MixtureRegistry.add()"| Final["flan2022_submix"]
```

Sources: [flan/v2/mixtures_utils.py:15-360](), [flan/v2/run_example.py:65-73]()

## Understanding Submixtures

FLAN organizes tasks into several submixtures based on their source and characteristics:

| Submixture | Task Config Source | Template Variants | Default Mixing Weight |
|-------------|-------------------|-------------------|---------------------------|
| `flan2021_submix` | `FLAN_V0_TASK_CONFIGS` | `zsopt`, `fsopt`, `zsnoopt`, `fsnoopt` | 40% |
| `t0_submix` | `T0_TASK_CONFIGS` | `zsopt`, `fsopt`, `zsnoopt`, `fsnoopt` | 32% |
| `niv2_submix` | `NIV2_TASK_CONFIGS` | `zsopt`, `fsopt` | 20% |
| `cot_submix` | `COT_TASK_CONFIGS` | `zsopt`, `fsopt` | 5% |
| `dialog_submix` | `DIALOG_TASK_CONFIGS` | `zsopt`, `fsopt` | 3% |

Each submixture is defined in `DEFAULT_MIXTURE_TASKS` in `mixtures_utils.py`.

Sources: [flan/v2/mixtures_utils.py:30-38](), [flan/v2/run_example.py:65-73]()

## Template Style Constants

Template styles are defined as constants in `mixtures_utils.py`:

```python
ZS_OPT_TEMPLATES = {
    '{t_name}_template_0to10_non_deter_opt_zero_shot{suffix}': 'zero_shot',
    '{t_name}_template_0to10_zero_shot{suffix}': 'zero_shot',
}
ZS_NOOPT_TEMPLATES = {
    '{t_name}_template_0to10_no_opt_zero_shot{suffix}': 'zero_shot',
}
FS_OPT_TEMPLATES = {
    '{t_name}_template_mix_five_shot{suffix}': 'five_shot',
    '{t_name}_template_0to10_x_shot{suffix}': 'x_shot',
}
FS_NOOPT_TEMPLATES = {
    '{t_name}_template_0to10_no_opt_x_shot{suffix}': 'x_shot',
}
```

These template dictionaries map template pattern strings to template types and are used in the `register_mixture()` function.

Sources: [flan/v2/mixtures_utils.py:61-74]()

## Creating Basic Mixtures

### Using SeqIO's MixtureRegistry

The basic pattern for registering a mixture using SeqIO is:

```mermaid
flowchart LR
    Tasks["Task Names with Weights"] --> |"seqio.MixtureRegistry.add()"| Mix["Registered Mixture"]
    Mix --> |"seqio.get_mixture_or_task()"| Usage["Dataset Generation"]
```

Sources: [flan/v2/run_example.py:25-37](), [flan/v2/run_example.py:80-103]()

### Example: Creating a Simple Submixture

The following example shows how to create a submixture combining Chain-of-Thought tasks:

```python
seqio.MixtureRegistry.add(
    'cot_submix',
    tasks=[
        ('cot_zsopt', 1),    # mixing weight = 50%
        ('cot_fsopt', 1),    # mixing weight = 50%
    ])
```

This registers a mixture named `cot_submix` that combines zero-shot and few-shot chain-of-thought tasks with equal weights.

Sources: [flan/v2/run_example.py:25-30]()

### Example: Creating the FLAN 2022 Collection

The FLAN 2022 Collection combines multiple submixtures with specific mixing rates:

```python
seqio.MixtureRegistry.add(
    'flan2022_submix',
    tasks=[
        ('flan2021_submix', 0.4),  # mixing weight = 40%
        ('t0_submix', 0.32),       # mixing weight = 32%
        ('niv2_submix', 0.2),      # mixing weight = 20%
        ('cot_submix', 0.05),      # mixing weight = 5%
        ('dialog_submix', 0.03),   # mixing weight = 3%
    ])
```

This creates a mixture that combines five main submixtures with carefully tuned proportions.

Sources: [flan/v2/run_example.py:65-73]()

### Accessing a Mixture

To use a registered mixture:

```python
selected_mixture = seqio.get_mixture_or_task('cot_zsopt')
dataset = selected_mixture.get_dataset(
    sequence_length={"inputs": INPUT_SEQ_LEN, "targets": TARGET_SEQ_LEN},
    num_epochs=1,
    shuffle=True,
    copy_pretokenized=True,
    passthrough_features=["_template_idx", "_task_source", "_task_name", "_template", "_template_type"]
)
```

The `passthrough_features` parameter enables tracking the source, task, and template information for each example.

Sources: [flan/v2/run_example.py:80-103]()

## Creating Advanced Mixtures

### Core Utility Functions

```mermaid
flowchart TD
    subgraph "mixtures_utils.py Functions"
        regMix["register_mixture()"]
        regMixMix["register_mixture_of_mixtures()"]
        regSubVar["register_submixture_variants()"]
        genSuite["generate_mixture_suites()"]
    end
    
    regMix --> |"creates basic mixtures"| Mix["Basic Mixture"]
    Mix --> |"combined into"| MixMix["Mixture of Mixtures"]
    regMixMix --> |"registers"| MixMix
    
    regSubVar --> |"creates template variants"| SubVar["Submixture Variants"]
    SubVar --> |"combined into"| MixMix
    
    genSuite --> |"creates comprehensive suite"| Suite["Mixture Suite"]
    regMix & regMixMix & regSubVar --> |"used by"| genSuite
```

Sources: [flan/v2/mixtures_utils.py:77-341]()

### The `register_mixture()` Function

```python
def register_mixture(mix_prefix: str,
                     mix_ex_cap: int,
                     task_suffix: str,
                     tasks_obj: typing.Union[typing.Dict[str, typing.Any],
                                             typing.List[str]],
                     templates: typing.List[str],
                     filter_fn: typing.Optional[typing.Callable[[str], bool]],
                     use_all_templates: bool = True) -> str:
```

This function:
1. Creates a mixture name from `mix_prefix` and `task_suffix`
2. Selects task-template combinations based on `tasks_obj` and `templates`
3. Applies `filter_fn` to exclude specific tasks
4. Applies `mix_ex_cap` to limit examples per dataset
5. Registers the mixture with SeqIO

Sources: [flan/v2/mixtures_utils.py:77-140]()

### The `register_mixture_of_mixtures()` Function

```python
def register_mixture_of_mixtures(
    new_mix_name: str,
    submix_rates: typing.List[typing.Tuple[str, float]],
) -> str:
```

This function combines existing mixtures into a new mixture with specified rates. It's used to create higher-level mixtures from submixtures.

Sources: [flan/v2/mixtures_utils.py:143-162]()

### The `register_submixture_variants()` Function

```python
def register_submixture_variants(
    submix_key: str,
    submix_ex_caps: typing.Dict[str, int],
    ratio_zero_shot: float,
    ratio_answer_opts: float,
    tsuffix: str,
    mixture_name: str,
) -> str:
```

This function creates variants of a submixture with different template styles:
1. Zero-shot with options (`zs_opt`)
2. Zero-shot without options (`zs_noopt`)
3. Few-shot with options (`fs_opt`)
4. Few-shot without options (`fs_noopt`)

It then combines these variants with weights determined by `ratio_zero_shot` and `ratio_answer_opts`.

Sources: [flan/v2/mixtures_utils.py:170-257]()

### The `generate_mixture_suites()` Function

```python
def generate_mixture_suites(
    submixtures: typing.List[str],
    submix_ex_caps: typing.Dict[str, int],
    submix_rates: typing.Dict[str, float],
    ratio_zero_shot: float,
    ratio_answer_opts: float,
    override_mix_name: typing.Optional[str] = None,
    task_suffixes: typing.List[str] = TRAIN_TASK_SUFFIXES,
):
```

This function creates a comprehensive mixture suite by:
1. Creating template variants for each submixture using `register_submixture_variants()`
2. Combining these variants into a final mixture using `register_mixture_of_mixtures()`
3. Applying submixture mixing rates from `submix_rates`

Sources: [flan/v2/mixtures_utils.py:261-341]()

## Practical Examples

### Example 1: Using Only Chain-of-Thought Zero-Shot Data

```python
# Get just the chain-of-thought zero-shot data:
selected_mixture = seqio.get_mixture_or_task('cot_zsopt')
```

Sources: [flan/v2/run_example.py:79-80]()

### Example 2: Using All Chain-of-Thought Templates

```python
# Get all chain-of-thought templates together:
selected_mixture = seqio.get_mixture_or_task('cot_submix')
```

Sources: [flan/v2/run_example.py:82-83]()

### Example 3: Using the Full FLAN Collection

```python
# Get the complete FLAN 2022 Collection:
selected_mixture = seqio.get_mixture_or_task('flan2022_submix')
```

Sources: [flan/v2/run_example.py:85-86]()

### Example 4: Creating a Custom Mixture From Scratch

To create a custom mixture from scratch:

```python
# Step 1: Create individual submixtures
seqio.MixtureRegistry.add(
    'custom_cot_submix',
    tasks=[
        ('cot_zsopt', 3),    # mixing weight = 75%
        ('cot_fsopt', 1),    # mixing weight = 25%
    ])

seqio.MixtureRegistry.add(
    'custom_dialog_submix',
    tasks=[
        ('dialog_zsopt', 2),    # mixing weight = 67%
        ('dialog_fsopt', 1),    # mixing weight = 33%
    ])

# Step 2: Combine submixtures into final mixture
seqio.MixtureRegistry.add(
    'custom_final_mixture',
    tasks=[
        ('custom_cot_submix', 0.7),    # mixing weight = 70%
        ('custom_dialog_submix', 0.3),  # mixing weight = 30%
    ])
```

Sources: Based on patterns in [flan/v2/run_example.py:25-73]()

## Using Advanced Mix Creation Functions

For creating more complex custom mixtures, you can leverage the utility functions in `mixtures_utils.py`:

```python
# Example: Create a custom mixture using register_submixture_variants
register_submixture_variants(
    submix_key='CoT',  # Use CoT task configs
    submix_ex_caps={'CoT': 10000},  # Limit to 10k examples per dataset
    ratio_zero_shot=0.7,  # 70% zero-shot, 30% few-shot
    ratio_answer_opts=0.8,  # 80% with options, 20% without options
    tsuffix='_train',  # Task suffix
    mixture_name='my_custom_cot_mix_train'  # Name for the new mixture
)

# Example: Create a mixture suite with multiple submixtures
generate_mixture_suites(
    submixtures=['FLAN', 'CoT'],  # Submixtures to include
    submix_ex_caps={'FLAN': 50000, 'CoT': 10000},  # Example caps
    submix_rates={'FLAN': 0.8, 'CoT': 0.2},  # Mixing rates
    ratio_zero_shot=0.6,  # 60% zero-shot, 40% few-shot
    ratio_answer_opts=0.7,  # 70% with options, 30% without options
    override_mix_name='my_custom_mixture',  # Name for the final mixture
)
```

Sources: Based on function signatures in [flan/v2/mixtures_utils.py:170-341]()

## Best Practices

### Performance Considerations

- Large mixtures can be computationally expensive to generate
- For efficient training with SeqIO, cache mixtures following SeqIO's caching instructions
- Start with smaller submixtures like `cot_submix` or `dialog_submix` for testing

Sources: [flan/v2/README.md:29-31]()

### Recommended Mixing Strategies

Based on the FLAN 2022 Collection:
- Allocate higher weights to diverse task collections (`flan2021_submix` at 40%, `t0_submix` at 32%)
- Include specialized task types at appropriate rates (`cot_submix` at 5%, `dialog_submix` at 3%)
- Balance zero-shot and few-shot examples
- Include both with-options and without-options templates

Sources: [flan/v2/run_example.py:65-73]()

### Tracking Dataset Statistics

To verify your mixture is generating data with the expected proportions:

```python
source_counter = defaultdict(lambda: 0)
for i, ex in enumerate(dataset.take(NUM_SAMPLES)):
    source_counter[ex["_task_name"].numpy()] += 1
print(f"Data Submixture Counts: {source_counter}")
```

This code tracks the distribution of tasks in your mixture, allowing you to verify that mixing rates are working as expected.

Sources: [flan/v2/run_example.py:107-118]()