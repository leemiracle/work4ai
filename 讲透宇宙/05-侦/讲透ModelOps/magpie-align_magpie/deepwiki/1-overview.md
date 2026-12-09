<!-- source: DeepWiki mcp.deepwiki.com · repo magpie-align/magpie · page 1 Overview · fetched 2026-11-28 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides an introduction to Magpie, a system for generating high-quality alignment data for Large Language Models (LLMs) by leveraging already-aligned LLMs. Magpie's key innovation is using model templates to generate both instructions and responses without relying on manual prompt engineering or seed questions.

For specific information about running the data generation process, see [Data Generation](#2). For details on data processing and enhancement, see [Data Processing](#3).

Sources: [README.md:7-11]()

## System Architecture

Magpie is designed around a modular architecture that focuses on generating, processing, and utilizing synthetic instruction-response pairs for LLM alignment. The core components work together to create diverse, high-quality datasets.

```mermaid
flowchart TD
    subgraph "Core Components"
        DataGen["Data Generation"]
        DataProc["Data Processing"]
        Config["Configuration Management"]
    end
    
    subgraph "Frontend"
        Datasets["Dataset Management"]
        Recipes["Fine-Tuning Recipes"]
    end
    
    subgraph "Models"
        LlamaModels["Llama Models"]
        QwenModels["Qwen Models"]
        PhiModels["Phi-3 Models"]
        GemmaModels["Gemma-2 Models"]
    end
    
    Config --> DataGen
    DataGen --> DataProc
    DataProc --> Datasets
    Datasets --> Recipes
    Models --> DataGen

    class DataGen,DataProc,Config,Datasets,Recipes,Models;
```

**Core Components:**
- **Data Generation**: Creates instructions and responses using aligned LLMs
- **Data Processing**: Filters, tags, and enhances generated data
- **Configuration Management**: Provides model-specific templates and parameters

**Frontend Components:**
- **Dataset Management**: Organizes processed datasets for various use cases
- **Fine-Tuning Recipes**: Provides scripts and configurations for model fine-tuning

**Supported Model Families:**
- Llama 3/3.1/3.3
- Qwen2/2.5
- Phi-3
- Gemma-2
- And others (experimental support)

Sources: [README.md:33-56]()

## Data Generation Workflow

The core functionality of Magpie revolves around its data generation workflow, which transforms model configurations into high-quality instruction-response pairs.

```mermaid
flowchart TD
    A["Model Configuration<br>model_configs.json"] --> B["gen_ins.py<br>Instruction Generation"]
    B -->|"prompts"| C["gen_res.py<br>Response Generation"]
    C --> D{"Data Processing"}
    D -->|"Filter"| E["Filtered SFT Data"]
    D -->|"Tag"| F["unitag.py<br>Tagged Dataset"]
    D -->|"Extend"| G["Multi-turn Conversations"]
    D -->|"Distance"| H["gen_dis.py<br>Duplicate Removal"]
    
    subgraph "Data Enhancement"
        F
        G
        H
    end
    
    E --> I["SFT Dataset"]
    E --> J["gen_po_multi_res.py<br>Best-of-N Sampling"]
    J --> K["DPO Dataset"]
    
    class B,C,D,F,H,J;
```

The workflow begins with model configurations that specify templates and parameters for each supported LLM. These configurations drive the instruction generation (`gen_ins.py`) and response generation (`gen_res.py`) processes. Generated data then undergoes various processing steps:

1. **Tagging**: Adding metadata on quality, difficulty, safety, etc. using `unitag.py`
2. **Filtering**: Removing low-quality or problematic examples
3. **Extension**: Converting single-turn pairs to multi-turn conversations
4. **Deduplication**: Removing duplicates using distance calculations via `gen_dis.py`

The resulting datasets can be used for Supervised Fine-Tuning (SFT) or converted to Direct Preference Optimization (DPO) datasets through Best-of-N sampling.

Sources: [README.md:100-138]()

## Code Architecture

The following diagram illustrates the relationships between the key components in the Magpie codebase:

```mermaid
graph LR
    subgraph "Shell Scripts"
        magpie["magpie.sh"]
        magpieSpecific["Model-Specific Scripts<br>magpie-llama3-70b.sh, etc."]
        multiTurn["magpie-multi-turn.sh"]
        unitagShell["unitag.sh"]
    end
    
    subgraph "Core Python Modules"
        genIns["gen_ins.py"]
        genRes["gen_res.py"]
        genDis["gen_dis.py"]
        unitagPy["unitag.py"]
        genPo["gen_po_multi_res.py"]
        genRewards["gen_po_rewards.py"]
        strUtils["str_utils.py"]
    end
    
    subgraph "Configuration & Data"
        modelConfig["model_configs.json"]
        datasets["Generated Datasets"]
        utils["utils.py"]
    end
    
    magpie --> genIns
    magpie --> genRes
    magpieSpecific --> genIns
    magpieSpecific --> genRes
    multiTurn --> datasets
    unitagShell --> unitagPy
    
    genIns --> strUtils
    genRes --> strUtils
    genIns --> modelConfig
    genRes --> modelConfig
    genIns --> datasets
    genRes --> datasets
    genDis --> datasets
    
    genPo --> genRewards
    
    class genIns,genRes,unitagPy,magpie,magpieSpecific,modelConfig;
```

The architecture is based on:

- **Orchestration**: Shell scripts (`magpie.sh`, model-specific variants) coordinate execution
- **Core Functionality**: Python modules implement key operations
  - `gen_ins.py`: Generates instructions from model templates
  - `gen_res.py`: Generates responses to instructions
  - `unitag.py`: Tags data with quality, safety, etc.
  - `gen_dis.py`: Calculates distances for deduplication
  - `gen_po_multi_res.py` and `gen_po_rewards.py`: Handle preference optimization
- **Configuration**: JSON files (`model_configs.json`) define model-specific parameters
- **Utilities**: Support modules (`str_utils.py`, `utils.py`) provide common functions

Sources: [README.md:100-147]()

## Dataset Ecosystem

Magpie produces several categories of datasets, each with specific characteristics and use cases:

```mermaid
graph TD
    subgraph "Model Families"
        llama["Llama 3/3.1/3.3"]
        qwen["Qwen2/2.5"]
        phi["Phi-3"]
        gemma["Gemma-2"]
    end
    
    subgraph "Dataset Types"
        pro["Pro Series<br>From 70B/72B models"]
        air["Air Series<br>From 7B/8B models"]
        reasoning["CoT Reasoning<br>Datasets"]
        domain["Domain-Specific<br>Datasets"]
        dpo["DPO Datasets"]
    end
    
    llama --> pro
    llama --> air
    llama --> reasoning
    llama --> dpo
    
    qwen --> pro
    qwen --> air
    qwen --> reasoning
    qwen --> domain
    
    phi --> pro
    gemma --> pro
    
    subgraph "Specialized Datasets"
        codeMath["Coding & Math"]
        chinese["Chinese Language"]
        english["English Language"]
    end
    
    domain --> codeMath
    domain --> chinese
    domain --> english
    
    class pro,air,dpo,llama,qwen;
```

The main dataset categories include:

- **Pro Series**: High-quality datasets generated from larger models (70B/72B)
- **Air Series**: Datasets generated from smaller models (7B/8B)
- **Reasoning Datasets**: Focused on Chain-of-Thought reasoning
- **Domain-Specific Datasets**: Specialized for coding, math, or specific languages
- **DPO Datasets**: Created specifically for Direct Preference Optimization

These datasets are available on Hugging Face and can be used for various alignment tasks.

Sources: [README.md:15-31](), [README.md:58]()

## Key Concepts

### Instruction Generation

Magpie generates instructions by prompting an already-aligned LLM with just its pre-query template. For example, when prompting Llama-3-Instruct with only the template parts that normally appear before user input, the model will generate a plausible user query. This is a key innovation that eliminates the need for manual prompt engineering.

### Response Generation

After generating instructions, Magpie generates responses to those instructions using the same or different models. This creates instruction-response pairs that can be used for alignment training.

### Data Processing

Generated data undergoes comprehensive processing:

```mermaid
flowchart TD
    raw["Raw Instruction-Response Pairs"] --> tagging["unitag.py<br>Tagging System"]
    
    subgraph "Tagging Categories"
        quality["Quality Rating"]
        difficulty["Difficulty Assessment"]
        classification["Task Classification"]
        safety["Safety Evaluation"]
        reward["Reward Scoring"]
        language["Language Detection"]
    end
    
    tagging --> quality
    tagging --> difficulty
    tagging --> classification
    tagging --> safety
    tagging --> reward
    tagging --> language
    
    quality & difficulty & classification & safety & reward & language --> tagged["Tagged Dataset"]
    
    tagged --> filtering["Filtering Processes"]
    filtering --> distance["gen_dis.py<br>Distance Calculation<br>for Deduplication"]
    filtering --> custom["Custom Filter Rules"]
    
    distance & custom --> filtered["Filtered Dataset"]
    filtered --> concatenate["Data Concatenation"]
    filtered --> mt["Multi-turn Extension"]
    
    class tagging,filtering,quality,difficulty,classification,distance;
```

1. **Tagging**: Adding metadata such as quality, difficulty, task type, safety, etc.
2. **Filtering**: Removing low-quality or problematic examples
3. **Deduplication**: Removing duplicates using distance calculations
4. **Enhancement**: Creating multi-turn conversations, concatenating datasets

### Dataset Usage

The processed datasets can be used for:

1. **Supervised Fine-Tuning (SFT)**: Training models to follow instructions
2. **Direct Preference Optimization (DPO)**: Further aligning models using preference data
3. **Specialized Training**: Enhancing specific capabilities like reasoning, coding, or language proficiency

Sources: [README.md:118-147]()

## Summary

Magpie is a comprehensive system for generating high-quality alignment data from scratch using already-aligned LLMs. Its innovative approach eliminates the need for manual prompt engineering or seed questions, making it possible to create diverse, high-quality datasets efficiently. The system supports various model families and produces different types of datasets for various alignment tasks.

For more detailed information on the actual data generation process, see [Data Generation](#2). For specifics on data processing techniques, see [Data Processing](#3).

Sources: [README.md:7-11](), [README.md:67-69]()

---

