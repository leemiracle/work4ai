# Page: Overview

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

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/model_configs.json](configs/model_configs.json)

</details>



This document describes the high-level architecture of the Magpie system, including its core components, how they interact, and the overall data flow. Magpie is designed to generate high-quality alignment data for large language models (LLMs) by leveraging pre-aligned LLMs to generate both instructions and responses, eliminating the need for manual prompt engineering.

For information about key terms and concepts used in Magpie, see [Key Concepts](#1.2). For detailed information about the data generation process, see [Data Generation](#2).

## System Overview

Magpie is built around a modular architecture that enables scalable generation and processing of instruction-response data. The system consists of three primary subsystems connected in a pipeline fashion.

```mermaid
flowchart TD
    subgraph "Configuration Management"
        ModelConfig["Model Configurations"]
        TemplateSystem["Template System"]
    end

    subgraph "Data Generation"
        InsGen["Instruction Generation"]
        ResGen["Response Generation"]
    end

    subgraph "Data Processing"
        Tagging["Data Tagging"]
        Filtering["Data Filtering"]
        Enhancement["Data Enhancement"]
    end

    ModelConfig --> InsGen
    TemplateSystem --> InsGen
    InsGen --> ResGen
    ResGen --> Tagging
    Tagging --> Filtering
    Filtering --> Enhancement
```

**Diagram: High-level Magpie system architecture**

Sources: [README.md:66-70](), [README.md:99-106](), [README.md:118-138]()

The system operates through three main stages:

1. **Configuration Management**: Handles model-specific settings and templating requirements
2. **Data Generation**: Creates instructions and corresponding responses using the configured models
3. **Data Processing**: Tags, filters, and enhances the generated data to create high-quality datasets

## Core Components

### Configuration Management System

The configuration management system is responsible for storing and providing model-specific parameters needed for data generation. It primarily consists of model configurations defined in JSON format.

```mermaid
classDiagram
    class ModelConfig {
        model_name: String
        stop_tokens: String[]
        stop_token_ids: Int[]
        stop_tokens_assistant: String[]
        pre_query_template: String
        mt_append_template: String
        pre_query_template_with_system_prompt: String
        pre_query_template_math: String
        pre_query_template_code: String
        pre_query_template_translation: String
    }

    ModelConfig --> Llama3Configs: includes
    ModelConfig --> Qwen2Configs: includes
    ModelConfig --> Phi3Configs: includes
    ModelConfig --> GemmaConfigs: includes
    ModelConfig --> OtherModelConfigs: includes
```

**Diagram: Model configuration structure in Magpie**

Sources: [configs/model_configs.json:2-145](), [configs/model_configs.json:197-678]()

The model configuration contains several key components:

| Configuration Parameter | Purpose |
|-------------------------|---------|
| `model_name` | Identifies the specific LLM to use |
| `stop_tokens` | Text markers to stop generation |
| `stop_token_ids` | Token IDs to stop generation |
| `stop_tokens_assistant` | Tokens that mark assistant responses |
| `pre_query_template` | Template used for instruction generation |
| `mt_append_template` | Template for multi-turn generation |
| Various specialized templates | Templates for domain-specific generation (math, code, etc.) |

Sources: [configs/model_configs.json:3-24]()

The template system is particularly important, as it enables Magpie's key innovation: generating instructions by prompting LLMs with their pre-query templates. For example, with Llama 3 models, the system uses templates like:

```
<|begin_of_text|><|start_header_id|>user<|end_header_id|>

```

This template, when fed to the model, prompts it to continue with user instructions in a natural way.

Sources: [configs/model_configs.json:19](), [README.md:7]()

### Data Generation System

The data generation system consists of two main components:

1. **Instruction Generation**: Creates diverse user queries by prompting LLMs with their pre-query templates
2. **Response Generation**: Produces responses to the generated instructions using the same or different models

```mermaid
flowchart TD
    subgraph "Instruction Generation"
        ModelConfig["model_configs.json"]
        InsGenScript["gen_ins.py"]
        InsOutput["Generated Instructions"]
    end

    subgraph "Response Generation"
        ResGenScript["gen_res.py"]
        ResOutput["Generated Responses"]
    end

    subgraph "Execution Scripts"
        MagpieShell["magpie.sh"]
        ModelScripts["Model-Specific Scripts"]
    end

    ModelConfig --> InsGenScript
    MagpieShell --> InsGenScript
    ModelScripts --> InsGenScript
    InsGenScript --> InsOutput
    InsOutput --> ResGenScript
    ModelConfig --> ResGenScript
    ResGenScript --> ResOutput
    MagpieShell --> ResGenScript
    ModelScripts --> ResGenScript
```

**Diagram: Data generation components and their relationships**

Sources: [README.md:100-106](), [README.md:108]()

The data generation process is typically orchestrated through shell scripts such as `magpie.sh` and model-specific variants (e.g., `magpie-llama3-8b.sh`, `magpie-qwen2-72b.sh`). These scripts invoke the core Python modules for instruction and response generation with appropriate parameters.

Sources: [README.md:104-108]()

### Data Processing Pipeline

After generating instruction-response pairs, Magpie processes the data through several steps to ensure quality and usability:

```mermaid
flowchart TD
    GenData["Raw Generated Data"]
    
    subgraph "Tagging System"
        UnitTag["unitag.py"]
        Quality["Quality Rating"]
        Difficulty["Difficulty Assessment"]
        TaskCat["Task Category"]
        Safety["Safety Evaluation"]
        Reward["Reward Scoring"]
        Language["Language Detection"]
    end
    
    subgraph "Filtering System"
        Distance["gen_dis.py<br>Distance Calculation"]
        Filter["Custom Filters"]
    end
    
    subgraph "Enhancement"
        MultiTurn["Multi-turn Generation"]
        Concat["Data Concatenation"]
    end
    
    GenData --> UnitTag
    UnitTag --> Quality
    UnitTag --> Difficulty
    UnitTag --> TaskCat
    UnitTag --> Safety
    UnitTag --> Reward
    UnitTag --> Language
    
    Quality --> Distance
    Difficulty --> Distance
    TaskCat --> Filter
    Safety --> Filter
    Distance --> Filter
    
    Filter --> MultiTurn
    Filter --> Concat
```

**Diagram: Data processing pipeline in Magpie**

Sources: [README.md:118-138](), [README.md:110-115]()

The data processing pipeline consists of three main subsystems:

1. **Tagging System**: Adds metadata to each instruction-response pair, including quality ratings, difficulty assessments, task categories, safety evaluations, reward scores, and language detection.

2. **Filtering System**: Removes low-quality or redundant examples based on:
   - Minimum neighbor distance (for removing near-duplicates)
   - Custom filter rules based on tags and other criteria

3. **Enhancement System**: Improves the dataset through:
   - Extension to multi-turn conversations
   - Concatenation of various datasets

Sources: [README.md:118-139]()

## Workflow Integration

The following diagram shows how the various components are integrated in the overall workflow of Magpie:

```mermaid
sequenceDiagram
    participant User
    participant Scripts as "Shell Scripts"
    participant InsGen as "Instruction Generator"
    participant ResGen as "Response Generator"
    participant Tags as "Tagging System"
    participant Filter as "Filtering System"
    participant Enhance as "Enhancement System"
    
    User->>Scripts: Run magpie.sh or model-specific script
    Scripts->>InsGen: Execute gen_ins.py with configurations
    InsGen->>Scripts: Return generated instructions
    Scripts->>ResGen: Execute gen_res.py with instructions
    ResGen->>Scripts: Return instruction-response pairs
    
    User->>Tags: Run unitag.sh on generated data
    Tags->>User: Return tagged dataset
    User->>Filter: Run gen_dis.py for deduplication
    Filter->>User: Return filtered dataset
    User->>Enhance: Optionally run multi-turn generation
    Enhance->>User: Return enhanced dataset
```

**Diagram: Integrated workflow in Magpie**

Sources: [README.md:100-138]()

## Model Support Architecture

Magpie is designed to work with multiple model families, each with their own format requirements and configuration details:

```mermaid
graph TD
    subgraph "Model Adapters"
        ConfigSystem["Configuration System<br>model_configs.json"]
    end
    
    subgraph "Model Families"
        Llama["Llama Series<br>3/3.1/3.3"]
        Qwen["Qwen Series<br>2/2.5"]
        Phi["Phi-3 Series"]
        Gemma["Gemma Series<br>1.1/2"]
        Others["Other Models"]
    end
    
    ConfigSystem -->|Adapts for| Llama
    ConfigSystem -->|Adapts for| Qwen
    ConfigSystem -->|Adapts for| Phi
    ConfigSystem -->|Adapts for| Gemma
    ConfigSystem -->|Adapts for| Others
    
    subgraph "Adaptation Methods"
        Templates["Template Customization"]
        Logits["Logits Processing"]
        Filters["Custom Filters"]
        Tokens["Stop Token Management"]
    end
    
    Llama --- Templates
    Qwen --- Templates
    Phi --- Templates
    Gemma --- Templates
    
    Llama -.->|For 3.1| Logits
    Gemma -.->|For 2| Filters
```

**Diagram: Model support architecture in Magpie**

Sources: [README.md:33-56](), [configs/model_configs.json:2-678]()

The model support architecture features:

1. **Unified Configuration System**: Centralizes model-specific parameters in a single JSON file
2. **Model-Specific Adaptations**: 
   - Template customization for each model family
   - Logits processors for specialized cases (e.g., markdown suppression for Llama 3.1)
   - Custom filters for certain models (e.g., Gemma 2)
   - Stop token management for proper generation termination

The system currently supports 20+ models across 5 major model families, with varying degrees of optimization:

| Support Level | Meaning | Example Models |
|---------------|---------|----------------|
| ✅ | Works great | Llama 3/3.1/3.3, Qwen2/2.5, Phi-3, Gemma-2 |
| ⭕️ | Works with limitations | Llama 2, Vicuna, Mistral, Yi |
| ❌ | Not working | - |
| ❓ | Untested | Other models |

Sources: [README.md:33-56]()

## Dataset Architecture

The Magpie system produces several types of datasets organized around model families and intended uses:

```mermaid
graph TD
    subgraph "Dataset Types"
        Pro["Pro Series<br>From 70B/72B models"]
        Air["Air Series<br>From 7B/8B models"]
        DPO["Preference Data<br>DPO Datasets"]
        Domain["Domain-Specific<br>Datasets"]
    end
    
    subgraph "Dataset Formats"
        SFT["SFT Format<br>.jsonl files"]
        ShareGPT["ShareGPT Format"]
        PO["Preference Optimization<br>Format"]
    end
    
    subgraph "Dataset Generation"
        GenScript["Generation Scripts"]
        POScript["PO Generation Scripts"]
        ProcessNB["Processing Notebooks"]
    end
    
    GenScript -->|Produces| Pro
    GenScript -->|Produces| Air
    GenScript -->|Produces| Domain
    Pro -->|Converted to| ShareGPT
    Air -->|Converted to| ShareGPT
    Domain -->|Converted to| ShareGPT
    ShareGPT -->|Input to| POScript
    POScript -->|Produces| DPO
    ProcessNB -->|Processes| Pro
    ProcessNB -->|Processes| Air
    ProcessNB -->|Processes| DPO
```

**Diagram: Dataset architecture in Magpie**

Sources: [README.md:58-60](), [README.md:143-147]()

The dataset architecture includes:

1. **Dataset Series**:
   - **Pro Series**: Generated from larger models (70B/72B) for higher quality
   - **Air Series**: Generated from smaller models (7B/8B) for broader coverage
   - **Domain-Specific**: Focused on particular domains (math, code, etc.)
   - **DPO Datasets**: For preference optimization training

2. **Dataset Formats**:
   - Raw generation format (JSON)
   - ShareGPT format for compatibility with fine-tuning frameworks
   - Preference optimization format for DPO training

3. **Generation and Processing Tools**:
   - Generation scripts for creating initial data
   - PO generation scripts for preference data
   - Processing notebooks for format conversion and final preparation

Sources: [README.md:128-147]()

## Conclusion

Magpie's architecture is designed to create high-quality alignment data at scale by leveraging pre-aligned LLMs. Its modular design enables easy adaptation to different model families and requirements. The system's three main components—Configuration Management, Data Generation, and Data Processing—work together to produce datasets suitable for fine-tuning LLMs through both supervised learning and preference optimization approaches.

For information about how to use Magpie to generate alignment data, see [Usage Guide](#6). To understand the specifics of how data is generated, see [Data Generation](#2).

---

# Page: Key Concepts

# Key Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [navigation.md](navigation.md)
- [scripts/magpie-qwen2.5-32b-coder.sh](scripts/magpie-qwen2.5-32b-coder.sh)

</details>



This document defines and explains the fundamental terminology and concepts that form the foundation of the Magpie system. For information about the overall system architecture, see [System Architecture](#1.1), and for details on the data generation process, see [Data Generation](#2).

## Introduction to Alignment Data Synthesis

Alignment data refers to instruction-response pairs used to tune large language models (LLMs) to follow human instructions and produce helpful, harmless, and honest responses. Magpie introduces a novel approach to generating this data by leveraging pre-aligned LLMs' prompt templates to create both instructions and responses without manual prompt engineering.

```mermaid
flowchart LR
    subgraph "Magpie Core Concept"
        A["Pre-aligned LLM"] -->|"Uses prompt template"| B["Instruction Generation"]
        B -->|"Generated instructions"| C["Response Generation"]
        C -->|"Instruction-response pairs"| D["Data Processing"]
        D -->|"High-quality datasets"| E["Fine-tuning"]
    end
```

Sources: [README.md:7-7]()

## Key Terminology

| Term | Definition |
|------|------------|
| **Instruction** | A user query or request generated by prompting an LLM with its pre-query template |
| **Response** | The LLM-generated answer to an instruction |
| **SFT** | **S**upervised **F**ine-**T**uning, the process of training a model on instruction-response pairs |
| **DPO** | **D**irect **P**reference **O**ptimization, a method for aligning models using preference data |
| **PO** | **P**reference **O**ptimization, the general approach for training models based on preferences |
| **Alignment** | The process of making LLMs helpful, harmless, and honest |
| **Best-of-N Sampling** | A technique for generating multiple responses and selecting the best ones, used for DPO |
| **Multi-turn** | Conversations with multiple back-and-forth exchanges between user and assistant |

Sources: [README.md:7-12](), [navigation.md:11-31]()

## Data Generation Process

Magpie's core innovation is generating both instructions and responses using pre-aligned LLMs without manually crafted prompts or seed questions.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        template["LLM Prompt Template"]
        instruction["Generated Instruction"]
        response["Generated Response"]
    end
    
    subgraph "Code Entity Space"
        genIns["gen_ins.py"]
        genRes["gen_res.py"]
        config["model_configs.json"]
    end
    
    template -->|"Input to"| genIns
    genIns -->|"Creates"| instruction
    config -->|"Configures"| genIns
    config -->|"Configures"| genRes
    instruction -->|"Input to"| genRes
    genRes -->|"Creates"| response
    
    classDef entity stroke-width:2px;
    class genIns,genRes,config entity;
```

Sources: [README.md:100-106](), [scripts/magpie-qwen2.5-32b-coder.sh:40-66]()

### Instruction Generation

Instruction generation is the process of creating diverse user queries by prompting an LLM with its pre-query template. This leverages the model's understanding of what constitutes a good instruction.

The key parameters that control instruction generation include:
- `temperature`: Controls randomness (higher values increase diversity)
- `top_p`: Nucleus sampling parameter that affects token selection
- `total_prompts`: Number of instructions to generate

Sources: [scripts/magpie-qwen2.5-32b-coder.sh:40-50](), [README.md:100-106]()

### Response Generation

Response generation creates appropriate answers to the generated instructions, typically using the same model or a different one. This completes the instruction-response pair.

Key parameters include:
- `temperature`: Controls randomness in responses
- `top_p`: Nucleus sampling parameter
- `repetition_penalty`: Discourages repetitive text

Sources: [scripts/magpie-qwen2.5-32b-coder.sh:55-66](), [README.md:100-106]()

## Data Processing Framework

After generating raw instruction-response pairs, Magpie processes them through a comprehensive pipeline to enhance quality and utility.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        rawData["Raw Instruction-Response Pairs"]
        taggedData["Tagged Dataset"]
        filteredData["Filtered Dataset"]
        finalData["Final Dataset"]
    end
    
    subgraph "Code Entity Space"
        unitag["unitag.py"]
        genDis["gen_dis.py"]
        dataFilter["data_filter.ipynb"]
    end
    
    rawData -->|"Input to"| unitag
    unitag -->|"Creates"| taggedData
    taggedData -->|"Input to"| genDis
    genDis -->|"Calculates distances"| filteredData
    filteredData -->|"Input to"| dataFilter
    dataFilter -->|"Custom filtering"| finalData
    
    classDef entity stroke-width:2px;
    class unitag,genDis,dataFilter entity;
```

Sources: [README.md:118-141]()

### Tagging System

Tagging adds metadata to each instruction-response pair across multiple dimensions:

1. **Quality Rating**: Assessment of overall quality
2. **Difficulty Assessment**: How challenging the instruction is
3. **Task Classification**: Categorization by task type
4. **Safety Evaluation**: Detection of harmful content
5. **Reward Scoring**: Potential value for training
6. **Language Detection**: Identification of the language used

The tagging is performed using the `unitag.py` script, which can tag all dimensions at once or specific ones individually.

Sources: [README.md:118-128]()

### Filtering Processes

Filtering removes low-quality or redundant examples using several methods:

1. **Distance Calculation**: Uses FAISS indexing to identify and remove similar instructions
2. **Custom Filtering**: Applies user-defined criteria based on tags and other properties

The filtering process is handled by the `gen_dis.py` script for calculating distances and a Jupyter notebook for custom filtering.

Sources: [README.md:132-142]()

### Data Enhancement

Magpie offers several ways to enhance the generated data:

1. **Multi-turn Conversation Generation**: Extends single-turn conversations into multi-turn dialogues
2. **Data Concatenation**: Combines datasets from different generation configurations
3. **Format Conversion**: Transforms data into ShareGPT format for compatibility with training frameworks

Sources: [README.md:110-116](), [README.md:129-131]()

## Dataset Types

Magpie produces two primary types of datasets for different training objectives.

### SFT Datasets

Supervised Fine-Tuning (SFT) datasets consist of instruction-response pairs used to teach a model to follow instructions. Magpie generates several variants:

1. **Pro Series**: Generated from larger models (70B/72B class)
2. **Air Series**: Generated from smaller models (7B/8B class)
3. **Domain-Specific**: Focused on particular domains (reasoning, coding, math)
4. **Multi-turn**: Extended conversations with multiple exchanges

Sources: [navigation.md:3-60](), [navigation.md:63-88]()

### PO/DPO Datasets

Preference Optimization (PO) and Direct Preference Optimization (DPO) datasets contain preference data showing which responses are better for a given instruction.

1. **Generation Process**: Uses Best-of-N sampling to create multiple responses per instruction
2. **Reward Calculation**: Computes scores for each response to determine preferences
3. **Dataset Format**: Contains chosen (preferred) and rejected responses for each instruction

Sources: [README.md:143-147](), [navigation.md:19-19](), [navigation.md:27-31]()

## Supported Model Families

Magpie has been tested and works with multiple model families:

| Model Family | Status | Available Datasets |
|--------------|--------|-------------------|
| Llama 3/3.1/3.3 | Full Support | SFT (Pro, Air), DPO, Reasoning |
| Qwen2/2.5 | Full Support | SFT (Pro, Air), Domain-specific (Chinese, English, Math, Coding) |
| Phi-3 | Full Support | SFT (Pro) |
| Gemma-2 | Full Support* | SFT (Pro) |
| Other Models | Partial Support | Various |

*With additional filtering

Sources: [README.md:33-57](), [navigation.md:3-60]()

## Integration with Fine-tuning

The datasets generated by Magpie are designed to be used with popular fine-tuning frameworks:

1. **Format Compatibility**: ShareGPT format for use with Axolotl and similar tools
2. **Recipe Integration**: Pre-configured recipes for fine-tuning different model types
3. **Training Objectives**: Support for both SFT and DPO training approaches

Sources: [README.md:149-150](), [README.md:129-131]()

---

# Page: Data Generation

# Data Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [exp/gen_ins.py](exp/gen_ins.py)
- [exp/gen_res.py](exp/gen_res.py)

</details>



This page documents the data generation process within the Magpie framework, which is responsible for creating high-quality instruction-response pairs used for language model fine-tuning. Magpie's data generation system creates diverse, coherent training examples by leveraging pre-trained language models to generate both instructions and responses.

For information about how generated data is processed, filtered, and enhanced, see [Data Processing](#3). For specific details about instruction generation or response generation, see the dedicated pages [Instruction Generation](#2.1) and [Response Generation](#2.2).

## Overview

The Magpie data generation system creates training data through a two-phase process:

1. **Instruction Generation**: Creating diverse user instructions using language models
2. **Response Generation**: Generating high-quality responses to those instructions using the same or different models

The system is designed to be flexible, supporting various model families (including Llama, Qwen, Phi, and Gemma) and generation parameters.

```mermaid
flowchart TD
    subgraph "Data Generation Process"
        A["Model Configuration"] --> B["Instruction Generation"]
        B -->|Generates instructions| C["JSON Dataset with Instructions"]
        C --> D["Response Generation"]
        D -->|Adds responses to instructions| E["Complete Instruction-Response Pairs"]
    end

    subgraph "Configuration"
        F["model_configs.json"] --> A
        G["Command Line Arguments"] --> A
    end

    subgraph "Engines"
        H["vLLM"]
        I["Hugging Face"]
        J["Together API"]
    end

    B --> H & I
    D --> H & I & J
```

Sources: [exp/gen_ins.py:16-58](). [exp/gen_res.py:13-43]()

## Key Components

The data generation system consists of two main Python modules:

1. **`gen_ins.py`**: Generates instructions using a target language model
2. **`gen_res.py`**: Generates responses to those instructions using the same or a different model

Both modules support multiple generation engines (vLLM, Hugging Face, and Together API for responses) and share configuration patterns.

```mermaid
classDiagram
    class "gen_ins.py" {
        +get_args()
        +main()
        -instruction generation
        -model configuration
        -output management
    }
    
    class "gen_res.py" {
        +get_args()
        +main()
        +process_batch()
        +process_batch_with_api()
        +generate_and_update()
        -response generation
        -batch processing
        -checkpoint management
    }
    
    class "model_configs.json" {
        +Model templates
        +Stop tokens
        +Model-specific settings
    }
    
    "gen_ins.py" --> "model_configs.json" : Reads configuration
    "gen_res.py" --> "model_configs.json" : Reads configuration
    "gen_ins.py" ..> "gen_res.py" : Outputs used as input
```

Sources: [exp/gen_ins.py:16-58](), [exp/gen_res.py:13-43]()

## Instruction Generation

The instruction generation process creates diverse user prompts that serve as the foundation for generating instruction-response pairs. The process uses a language model to generate instructions based on a template.

### Process Flow

1. Configure the generation parameters and model
2. Load the appropriate pre-query template from `model_configs.json`
3. Generate batches of instructions using the configured model
4. Post-process and sanitize instructions (if enabled)
5. Save the results as a JSON file

```mermaid
flowchart TB
    A["Configuration Setup"] --> B["Load Model & Tokenizer"]
    B --> C["Load Pre-query Template"]
    C --> D["Generate Instructions"]
    D --> E["Post-process & Sanitize"]
    E --> F["Save JSON Output"]

    subgraph "Generation Engines"
        G["vLLM Engine"]
        H["HuggingFace Engine"]
    end

    D --> G & H
```

Sources: [exp/gen_ins.py:61-255]()

### Configuration Options

The instruction generation process supports various configuration options:

| Parameter | Description | Default |
| --- | --- | --- |
| `model_path` | Path to the model used for generation | `meta-llama/Meta-Llama-3-8B-Instruct` |
| `temperature` | Temperature for sampling | 1.0 |
| `top_p` | Top-p for nucleus sampling | 1.0 |
| `n` | Number of samples per batch | 200 |
| `max_tokens` | Maximum tokens to generate | 2048 |
| `control_tasks` | Specific task domain (translation, code, math) | None |
| `sanitize` | Whether to sanitize the generated instructions | False |

Sources: [exp/gen_ins.py:16-58]()

### Output Format

The instruction generation produces a JSON file with the following structure for each instruction:

```
{
  "id": <unique_id>,
  "pre_query_template": "<template_used>",
  "instruction": "<generated_instruction>",
  "response": null,
  "created": <timestamp>,
  "gen_input_configs": {
    "temperature": <temperature_value>,
    "top_p": <top_p_value>,
    "input_generator": "<model_used>",
    "seed": <random_seed>
  },
  "gen_response_configs": null
}
```

If sanitization is enabled, additional fields are included:
- `raw_instruction`: The original instruction before sanitization
- `instruction_sanitize_class_num`: Classification number from sanitization

Sources: [exp/gen_ins.py:208-241]()

## Response Generation

The response generation process takes the instructions generated in the previous step and uses a language model to generate appropriate responses for each instruction.

### Process Flow

1. Load the instructions dataset from a JSON file
2. Configure the model and generation parameters
3. Process instructions in batches
4. Generate responses using the configured model
5. Update the dataset with responses
6. Save checkpoints during processing and the final dataset

```mermaid
flowchart TB
    A["Load Instructions Dataset"] --> B["Initialize Model & Tokenizer"]
    B --> C["Process Batches of Instructions"]
    
    subgraph "Batch Processing"
        D["Format Prompts"] --> E["Generate Responses"]
        E --> F["Update Dataset"]
        F --> G["Save Checkpoint"]
    end
    
    C --> D
    G --> |"Next Batch"| D
    G --> |"All Batches Completed"| H["Save Final Dataset"]
    
    subgraph "Generation Engines"
        I["vLLM"]
        J["HuggingFace"]
        K["Together API"]
    end
    
    E --> I & J & K
```

Sources: [exp/gen_res.py:124-174](), [exp/gen_res.py:177-215]()

### Configuration Options

The response generation process supports various configuration options:

| Parameter | Description | Default |
| --- | --- | --- |
| `model_path` | Path to the model used for response generation | `meta-llama/Meta-Llama-3-8B-Instruct` |
| `input_file` | Input file containing instructions | Required |
| `batch_size` | Number of samples per batch | 128 |
| `engine` | Generation engine (vllm, hf, together) | vllm |
| `temperature` | Temperature for sampling | 0 |
| `top_p` | Top-p for nucleus sampling | 1.0 |
| `repetition_penalty` | Penalty for repetition | 1.0 |
| `max_tokens` | Maximum tokens to generate | 4096 |

Sources: [exp/gen_res.py:13-43]()

### Batch Processing

Response generation processes instructions in batches to optimize performance. The process includes:

1. Format prompts based on the instruction and model template
2. Generate responses using the selected engine
3. Process and save the generated responses
4. Periodically save checkpoints to enable resumption if interrupted

For API-based generation (Together API), parallel processing is used to improve throughput.

Sources: [exp/gen_res.py:90-123](), [exp/gen_res.py:124-174]()

## Model Configuration

Both instruction and response generation rely on model-specific configurations stored in `model_configs.json`. This configuration file defines templates and parameters for different language models.

### Configuration Components

Key components in the model configuration include:

1. **Pre-query templates**: Templates used to prompt the model for generating instructions
2. **Stop tokens**: Tokens that signal the end of generation
3. **Stop token IDs**: Token IDs corresponding to stop tokens
4. **Task-specific templates**: Templates for specific tasks like coding or mathematics

```mermaid
flowchart LR
    A["model_configs.json"] --> B["Pre-query Templates"]
    A --> C["Stop Tokens/IDs"]
    A --> D["Task-specific Templates"]
    
    subgraph "Model Families"
        E["Llama Templates"]
        F["Qwen Templates"]
        G["Phi Templates"]
        H["Gemma Templates"]
    end
    
    B --> E & F & G & H
```

Sources: [exp/gen_ins.py:118-142](), [exp/gen_res.py:59-64]()

## Generation Workflow Example

A typical workflow for generating a dataset of instruction-response pairs involves the following steps:

1. Generate instructions using a target model:
   ```
   python gen_ins.py --model_path "meta-llama/Meta-Llama-3-8B-Instruct" \
                     --temperature 1.0 \
                     --n 200 \
                     --total_prompts 1000 \
                     --output_folder "../data"
   ```

2. Generate responses for those instructions:
   ```
   python gen_res.py --model_path "meta-llama/Meta-Llama-3-8B-Instruct" \
                     --input_file "../data/Magpie_Meta-Llama-3-8B-Instruct_1000_timestamp_ins.json" \
                     --batch_size 128 \
                     --temperature 0.0
   ```

The resulting dataset contains instruction-response pairs ready for subsequent processing stages like filtering, tagging, and enhancement. These stages are covered in [Data Processing](#3).

Sources: [exp/gen_ins.py:257-258](), [exp/gen_res.py:268-270]()

---

# Page: Instruction Generation

# Instruction Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [exp/gen_ins.py](exp/gen_ins.py)
- [exp/str_utils.py](exp/str_utils.py)
- [scripts/magpie-vicuna-7b.sh](scripts/magpie-vicuna-7b.sh)

</details>



## Purpose and Overview

The Instruction Generation module is a core component of the Magpie data generation system that creates diverse, high-quality instructions for language model training. These instructions serve as user queries or prompts that will later be paired with model-generated responses to form supervised fine-tuning (SFT) datasets.

This page explains the instruction generation process, its configuration options, and customization capabilities. For information about generating responses to these instructions, see [Response Generation](#2.2).

## Instruction Generation Workflow

The Instruction Generation process leverages pre-aligned language models to create diverse user instructions without manual prompt engineering.

```mermaid
flowchart TD
    A["Configuration Loading"]
    B["Model Initialization"]
    C["Instruction Generation"]
    D["Post-Processing"]
    E["Output Storage"]
    
    A -->|"Load model_configs.json"| B
    B -->|"Initialize LLM with sampling params"| C
    C -->|"Generate raw instructions"| D
    D -->|"Sanitize & filter"| E
    
    subgraph "Key Processing Steps"
        C
        D
    end
```

Sources: [exp/gen_ins.py:60-254]()

The process begins by loading configuration settings and initializing the specified language model. The system then generates raw instructions using a pre-defined template. If sanitization is enabled, the instructions undergo post-processing to remove artifacts and improve quality. Finally, the generated instructions are stored in a JSON file.

## System Architecture

The Instruction Generation module is part of Magpie's larger data generation workflow:

```mermaid
flowchart LR
    subgraph "DataGeneration"
        direction TB
        genIns["gen_ins.py\nInstruction Generation"]
        genRes["gen_res.py\nResponse Generation"]
        modelConfig["model_configs.json\nTemplates & Settings"]
    end
    
    subgraph "DataProcessing"
        direction TB
        dataFilter["Data Filtering"]
        dataTags["Data Tagging"]
        dataDedup["Deduplication"]
    end
    
    subgraph "Execution"
        direction TB
        magpieShell["magpie.sh\nScript Orchestration"]
    end
    
    magpieShell -->|"Execute with\nparameters"| genIns
    genIns -->|"Uses templates from"| modelConfig
    genIns -->|"Produces instruction\nJSON file"| genRes
    genRes -->|"Creates instruction-\nresponse pairs"| dataFilter
    dataFilter --> dataTags
    dataTags --> dataDedup
```

Sources: [exp/gen_ins.py:1-56](), [scripts/magpie-vicuna-7b.sh:1-68]()

The diagram shows how Instruction Generation (`gen_ins.py`) fits into the broader Magpie workflow. Shell scripts like `magpie.sh` orchestrate the execution, passing parameters to the instruction generation module. The generated instructions are saved as JSON files that are later used by the Response Generation module (`gen_res.py`) to create complete instruction-response pairs.

## Configuration Parameters

The Instruction Generation module offers extensive configuration options to control the generation process:

| Parameter Category | Parameters | Description |
|-------------------|------------|-------------|
| Model Settings | `model_path`, `engine` | Define which LLM to use and which backend (vllm or HuggingFace) |
| Generation Control | `temperature`, `top_p`, `n`, `max_tokens` | Control the diversity and length of generated instructions |
| Processing Options | `sanitize`, `system_prompt`, `control_tasks` | Enable special processing features like sanitization |
| System Settings | `device`, `tensor_parallel_size`, `dtype` | Configure hardware utilization and performance |
| Output Options | `output_folder`, `job_name`, `checkpoint_every` | Control output file locations and checkpointing |

Sources: [exp/gen_ins.py:19-58]()

### Key Parameters

- **temperature**: Controls randomness (higher values produce more diverse outputs)
- **top_p**: Controls nucleus sampling (probability threshold for token selection)
- **n**: Number of instructions to generate in one batch
- **sanitize**: Enable instruction cleaning to remove artifacts and formatting
- **control_tasks**: Specify domain focus (e.g., code, math) for instruction generation

## Instruction Templates and Model Configuration

The system uses pre-defined templates from the `model_configs.json` file to generate instructions:

```mermaid
flowchart LR
    config["model_configs.json"]
    
    subgraph "Template Types"
        standardTemplate["Standard Template"]
        systemPromptTemplate["System Prompt Template"]
        specializedTemplates["Specialized Templates\n(Code, Math, Translation)"]
    end
    
    config -->|"Loads appropriate\ntemplate based on args"| standardTemplate
    config -->|"When system_prompt=True"| systemPromptTemplate
    config -->|"When control_tasks specified"| specializedTemplates
    
    templateSelection["Template Selection Logic\n(gen_ins.py)"]
    standardTemplate & systemPromptTemplate & specializedTemplates -->|"Selected template\npassed to LLM"| templateSelection
```

Sources: [exp/gen_ins.py:120-142]()

The module selects the appropriate template based on the provided arguments. Standard templates are used by default, but specialized templates can be selected for specific tasks like code generation or math problem formulation. The system also supports templates with system prompts, though this may affect performance.

## Instruction Generation Engine

The module supports two backend engines for instruction generation:

| Engine | Description | Use Case |
|--------|-------------|----------|
| vllm | High-performance inference engine with optimized batching | Default, recommended for large-scale generation |
| HuggingFace | Standard implementation with direct model control | Used for models not supported by vllm |

Sources: [exp/gen_ins.py:98-116]()

The vllm engine provides better performance for large-scale generation tasks through optimized batching and tensor parallelism, making it suitable for generating thousands of instructions efficiently.

## Instruction Sanitization

When enabled, the sanitization process cleans generated instructions to remove formatting artifacts and improve quality:

```mermaid
flowchart TD
    raw["Raw Generated Instruction"]
    
    subgraph "Sanitization Process"
        direction TB
        prefixRemoval["Remove Prefixes\n(Task:, Question:, etc.)"]
        formatCleanup["Clean Formatting\n(*, **, etc.)"]
        truncation["Truncate to\nFirst Question/Paragraph"]
        assistantRemoval["Remove Assistant\nResponses"]
    end
    
    raw --> prefixRemoval
    prefixRemoval --> formatCleanup
    formatCleanup --> truncation
    truncation --> assistantRemoval
    
    sanitized["Clean Instruction"]
    assistantRemoval --> sanitized
```

Sources: [exp/str_utils.py:200-363]()

The sanitization process includes:
1. Removing common prefixes like "Task:", "Question:", etc.
2. Cleaning up formatting characters like asterisks and quotes
3. Truncating text to the first question or paragraph
4. Removing any assistant-generated responses that might be included

Sanitization is currently supported for Gemma and Llama-3 models and applies different rules based on the model type.

## Output Format

Generated instructions are saved in a JSON file with the following structure:

```
{
  "id": integer,
  "pre_query_template": string,
  "instruction": string,
  "raw_instruction": string (when sanitize=True),
  "instruction_sanitize_class_num": integer (when sanitize=True),
  "response": null,
  "created": timestamp,
  "gen_input_configs": {
    "temperature": float,
    "top_p": float,
    "input_generator": string,
    "seed": integer
  },
  "gen_response_configs": null
}
```

Sources: [exp/gen_ins.py:208-242]()

This format preserves both the generated instruction and metadata about how it was created, which is useful for analyzing and filtering the dataset later.

## Usage Example

The instruction generation module is typically used through shell scripts that set the necessary parameters:

```bash
CUDA_VISIBLE_DEVICES=0 python ../exp/gen_ins.py \
    --model_path meta-llama/Meta-Llama-3-8B-Instruct \
    --total_prompts 1000 \
    --top_p 1.0 \
    --temperature 1.0 \
    --n 200 \
    --sanitize \
    --job_name llama3_instructions
```

Sources: [scripts/magpie-vicuna-7b.sh:39-50]()

This example generates 1000 instructions using Llama 3 8B Instruct model with sanitization enabled. The instructions are generated in batches of 200 with temperature and top_p both set to 1.0.

## Advanced Features

### Logits Processors

The module supports custom logits processors to modify token probabilities during generation:

1. **De-markdown Processor**: Prevents generation of markdown headers at the beginning of instructions for Llama 3.1
2. **Flaming Tokens**: Increases temperature for the first token to enhance instruction diversity

Sources: [exp/str_utils.py:365-383]()

These processors can help control the style and format of generated instructions, but they cannot be used simultaneously.

### Checkpointing

For large generation jobs, the module supports checkpointing to save progress at regular intervals:

```mermaid
flowchart LR
    genLoop["Generation Loop"]
    checkpoint["Checkpoint Logic"]
    outputFile["JSON Output File"]
    
    genLoop -->|"Every checkpoint_every iterations"| checkpoint
    checkpoint -->|"Save current results"| outputFile
    genLoop -->|"Continue generation"| genLoop
```

Sources: [exp/gen_ins.py:244-248]()

Checkpointing ensures that progress is not lost if the generation process is interrupted, making it suitable for generating large datasets over extended periods.

## Conclusion

The Instruction Generation module provides a flexible and powerful system for creating diverse instructions for language model training. By leveraging pre-aligned language models and offering extensive configuration options, it enables the generation of high-quality instruction datasets without manual prompt engineering.

For information on generating responses to these instructions, see [Response Generation](#2.2).

---

# Page: Response Generation

# Response Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [exp/gen_res.py](exp/gen_res.py)
- [exp/str_utils.py](exp/str_utils.py)

</details>



## Purpose and Scope

This document describes the response generation system in Magpie, which is responsible for creating high-quality model-generated responses to user instructions. Response generation is the second major step in Magpie's data generation pipeline, following [Instruction Generation](#2.1) and preceding the various data processing steps described in [Data Processing](#3).

The response generation system takes instruction datasets as input and produces complete instruction-response pairs that can be used for Supervised Fine-Tuning (SFT) or further processed for Direct Preference Optimization (DPO).

Sources: [exp/gen_res.py:1-270]()

## Response Generation Workflow

```mermaid
flowchart TD
    A["Instruction Dataset"] --> B["Response Generation System"]
    B -->|"Batch Processing"| C["Generation Engine"]
    
    subgraph "Generation Engines"
        D["VLLM\n(Local)"]
        E["Hugging Face\n(Local)"]
        F["Together API\n(Remote)"]
    end
    
    C --- D
    C --- E
    C --- F
    
    D & E & F --> G["Response Output"]
    G --> H["Instruction-Response Pairs"]
    
    H --> I["Checkpoint File"]
    I -.->|"Resume from"| B
    H --> J["Final Dataset"]
    
    classDef process rect,stroke:#333,stroke-width:1px;
    classDef data cylinder,stroke:#333,stroke-width:1px;
    
    class A,I,J data;
    class B,C,D,E,F,G,H process;
```

The response generation workflow takes instructions from a dataset file and processes them in batches. Each instruction is sent to the selected generation engine (VLLM, Hugging Face, or Together API), which produces a corresponding response. The system periodically saves checkpoints to allow resuming from interruptions. The final output is a dataset containing both instructions and responses, which can then be used for model fine-tuning.

Sources: [exp/gen_res.py:216-266](), [exp/gen_res.py:90-123](), [exp/gen_res.py:125-174]()

## System Components

```mermaid
classDiagram
    class ResponseGenerationManager {
        +get_args()
        +main()
    }
    
    class BatchProcessor {
        +process_batch()
        +process_batch_with_api()
    }
    
    class GenerationEngine {
        <<interface>>
        +generate_responses()
    }
    
    class VLLMEngine {
        -LLM llm
        -SamplingParams params
        +generate_responses()
    }
    
    class HFEngine {
        -AutoModelForCausalLM model
        -AutoTokenizer tokenizer
        +generate_responses()
    }
    
    class TogetherAPIEngine {
        -API_ENDPOINT url
        -API_HEADERS headers
        -API_PARAMS params
        +generate_responses()
    }
    
    class Utils {
        +load_dataset_from_file()
        +save_dataset()
        +get_conversation_template()
    }
    
    ResponseGenerationManager --> BatchProcessor: uses
    BatchProcessor --> GenerationEngine: uses
    GenerationEngine <|-- VLLMEngine
    GenerationEngine <|-- HFEngine
    GenerationEngine <|-- TogetherAPIEngine
    ResponseGenerationManager --> Utils: uses
```

The response generation system is structured around several key components:

1. **ResponseGenerationManager**: Orchestrates the overall process, including argument parsing and workflow management
2. **BatchProcessor**: Handles batch processing of instructions through various engines
3. **GenerationEngines**: Different implementations for generating responses (VLLM, Hugging Face, Together API)
4. **Utils**: Helper functions for dataset loading/saving and template management

Sources: [exp/gen_res.py:17-43](), [exp/gen_res.py:125-174](), [exp/gen_res.py:90-123]()

## Configuration Options

The response generation system offers extensive configuration options through command-line arguments:

| Category | Parameter | Description | Default |
|----------|-----------|-------------|---------|
| **Model Selection** | `--model_path` | Path or name of the model to use | meta-llama/Meta-Llama-3-8B-Instruct |
| **Input/Output** | `--input_file` | Input dataset file name | None (Required) |
| **Processing** | `--batch_size` | Number of samples per batch | 128 |
| | `--checkpoint_every` | Save checkpoint every n batches | 20 |
| **Engine Selection** | `--engine` | Engine to use (vllm, hf, together) | vllm |
| | `--offline` | Use local engine | False |
| | `--api_url` | API URL for together engine | https://api.together.xyz/v1/chat/completions |
| | `--api_key` | Together API Key | None |
| **Hardware** | `--device` | GPU device ID | 0 |
| | `--tensor_parallel_size` | Number of GPUs for tensor parallelism | 1 |
| | `--gpu_memory_utilization` | GPU memory utilization | 0.95 |
| **Generation Parameters** | `--dtype` | Model precision | bfloat16 |
| | `--max_tokens` | Maximum number of tokens to generate | 4096 |
| | `--max_model_len` | Maximum model context length | 4096 |
| | `--temperature` | Sampling temperature | 0 |
| | `--top_p` | Top-p sampling parameter | 1.0 |
| | `--repetition_penalty` | Repetition penalty | 1.0 |
| | `--use_tokenizer_template` | Use tokenizer template | False |

These configurations can be specified when running the response generation script to customize the behavior based on specific needs and available hardware.

Sources: [exp/gen_res.py:17-43]()

## Generation Engines

The system supports three different engines for generating responses:

### VLLM Engine

The VLLM engine uses the VLLM library for efficient local inference. It's optimized for throughput and memory efficiency, making it suitable for generating large batches of responses on capable hardware.

```python
# VLLM Engine Configuration
llm = LLM(model=MODEL_NAME, 
    dtype=args.dtype,
    trust_remote_code=True,
    max_model_len=args.max_model_len,
    tensor_parallel_size=args.tensor_parallel_size,
    gpu_memory_utilization=args.gpu_memory_utilization)

params = SamplingParams(
    max_tokens=args.max_tokens,
    temperature=args.temperature,
    top_p=args.top_p,
    repetition_penalty=args.repetition_penalty,
    stop_token_ids=stop_token_ids,
)
```

Sources: [exp/gen_res.py:231-244]()

### Hugging Face Engine

The Hugging Face engine uses the Transformers library for local inference. It offers good compatibility with various model architectures and is useful when VLLM doesn't support a particular model.

```python
# Hugging Face Engine Configuration
llm = AutoModelForCausalLM.from_pretrained(
    args.model_path,
    device_map={'':torch.cuda.current_device()},
    torch_dtype=torch.bfloat16 if args.dtype == "bfloat16" else torch.float16
)
tokenizer = AutoTokenizer.from_pretrained(args.model_path)
```

Sources: [exp/gen_res.py:248-255]()

### Together API Engine

The Together API engine uses the Together.ai API for remote inference. This is useful for accessing models that are too large to run locally or require specific infrastructure.

```python
# Together API Configuration
API_ENDPOINT = args.api_url
API_HEADERS = {
    "Authorization": args.api_key,
}
API_PARAMS = {
    "model": api_model_name,
    "max_tokens": args.max_tokens,
    "temperature": args.temperature,
    "top_p": args.top_p,
    "repetition_penalty": args.repetition_penalty,
    "stop": stop_tokens
}
```

Sources: [exp/gen_res.py:76-88]()

## Prompt Formatting

The system supports two methods for formatting prompts:

1. **Conversation Templates**: Using model-specific conversation templates via `get_conversation_template()`
2. **Tokenizer Templates**: Using the tokenizer's built-in chat template via `tokenizer.apply_chat_template()`

```mermaid
flowchart TD
    A["User Instruction"] --> B{"Use Tokenizer\nTemplate?"}
    
    B -->|"Yes"| C["tokenizer.apply_chat_template()"]
    B -->|"No"| D["get_conversation_template()"]
    
    C --> E["Formatted Prompt"]
    D --> E
    
    E --> F["Generation Engine"]
    F --> G["Generated Response"]
```

The choice between these methods depends on the model being used and specific requirements for prompt formatting. The tokenizer template is generally recommended for newer models that have standardized chat templates.

Sources: [exp/gen_res.py:129-138]()

## Batch Processing and Checkpointing

One of the key features of the response generation system is its ability to process instructions in batches and maintain checkpoints for resilience.

```mermaid
sequenceDiagram
    participant Dataset as "Input Dataset"
    participant Processor as "Batch Processor"
    participant Engine as "Generation Engine"
    participant Checkpoint as "Checkpoint File"
    participant Output as "Final Output"
    
    Dataset->>Processor: Load dataset
    
    alt Checkpoint exists
        Checkpoint->>Processor: Load last checkpoint
        Processor->>Processor: Skip processed items
    end
    
    loop For each batch
        Processor->>Engine: Process batch
        Engine->>Processor: Return responses
        
        alt Every N batches
            Processor->>Checkpoint: Save checkpoint
        end
    end
    
    Processor->>Output: Save final dataset
    Processor->>Checkpoint: Remove checkpoint file
```

The system processes instructions in configurable batch sizes (default 128) and saves checkpoint files after a specified number of batches (default 20). If the process is interrupted, it can resume from the last saved checkpoint. This ensures efficient processing and resilience against failures.

Sources: [exp/gen_res.py:176-215]()

## Model-Specific Processing

The system incorporates model-specific processing through the `model_configs.json` file, which defines parameters like stop tokens for different models. This ensures that responses are generated correctly according to the requirements of each model.

```json
// Example model configuration structure
{
    "model_path": {
        "stop_tokens": ["list of stop tokens"],
        "stop_token_ids": [list of stop token IDs]
    }
}
```

The system loads these configurations at runtime and applies them to the generation process, ensuring that responses are properly terminated and formatted.

Sources: [exp/gen_res.py:59-64]()

## Response Generation Process

The core response generation process follows these steps:

1. **Load Dataset**: Load instructions from the input file
2. **Initialize Engine**: Set up the selected generation engine (VLLM, HF, or Together)
3. **Process Batches**: Process instructions in batches to generate responses
4. **Format Prompts**: Apply appropriate templates to format the instructions as prompts
5. **Generate Responses**: Use the selected engine to generate responses
6. **Save Results**: Save the instruction-response pairs with metadata
7. **Checkpoint**: Save checkpoints periodically for resilience

For each generated response, the system also stores metadata about the generation process, including the prompt used, generation parameters, and the model/engine that produced the response.

Sources: [exp/gen_res.py:216-266]()

## Example Usage

The response generation system can be invoked via command line with various parameters. Here's an example command:

```bash
python exp/gen_res.py \
  --model_path meta-llama/Meta-Llama-3-8B-Instruct \
  --input_file path/to/instructions.json \
  --engine vllm \
  --batch_size 128 \
  --temperature 0.7 \
  --top_p 0.9 \
  --max_tokens 2048
```

The generated output file will be saved with a "_res" suffix (e.g., `path/to/instructions_res.json`).

Sources: [exp/gen_res.py:17-43]()

## Related Components

The response generation system interacts with other components in the Magpie ecosystem:

- Takes inputs from the [Instruction Generation](#2.1) system
- Uses model configurations from the [Model Configuration](#2.3) system
- Produces outputs that feed into the [Data Processing](#3) pipeline
- Can be configured to use different models based on specific needs

Understanding these relationships is important for effectively using the response generation system as part of the larger Magpie workflow.

---

# Page: Model Configuration

# Model Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/model_configs.json](configs/model_configs.json)
- [requirements.txt](requirements.txt)

</details>



This document explains how different language models are configured and used within the Magpie system. It covers the structure of model configurations, supported model families, and how these configurations integrate with the data generation pipeline. For information about using these configurations in instruction or response generation, see [Instruction Generation](#2.1) and [Response Generation](#2.2).

## 1. Overview of Model Configuration

Model configuration in Magpie defines how the system interacts with different language models. Each supported model requires specific configuration parameters that determine:

- Model identification and loading
- Token handling (stop tokens, special tokens)
- Prompt formatting templates
- Domain-specific system prompts

These configurations enable Magpie to work with a diverse range of language models while maintaining a consistent interface for data generation workflows.

```mermaid
flowchart LR
    subgraph "Model Configuration" 
        modelConfig["model_configs.json"]
    end

    subgraph "Core Generation"
        genIns["gen_ins.py"]
        genRes["gen_res.py"]
    end

    subgraph "Model Families"
        llama["Llama Models"]
        qwen["Qwen Models"]
        phi["Phi Models"]
        gemma["Gemma Models"]
        others["Other Models"]
    end

    modelConfig --> genIns
    modelConfig --> genRes
    llama & qwen & phi & gemma & others --> modelConfig
```

Sources: [configs/model_configs.json:1-679]()

## 2. Configuration Structure

The model configurations are stored in a JSON format in `model_configs.json`. Each model has its own configuration object with standardized parameters.

### 2.1 Basic Configuration Parameters

| Parameter | Description | Example |
|-----------|-------------|---------|
| `model_name` | Full model identifier used for loading | `"meta-llama/Meta-Llama-3-8B-Instruct"` |
| `stop_tokens` | Text tokens that signal end of generation | `["<|eot_id|>", "<|end_of_text|>"]` |
| `stop_token_ids` | Numeric token IDs that signal end of generation | `[128009, 128001]` |
| `stop_tokens_assistant` | Tokens marking assistant responses (for extraction) | `["assistant"]` |
| `pre_query_template` | Basic template for formatting user queries | `"<|begin_of_text|><|start_header_id|>user<|end_header_id|>\n\n"` |

Additional domain-specific templates may also be included:

| Parameter | Description |
|-----------|-------------|
| `pre_query_template_with_system_prompt` | Template with default system instruction |
| `pre_query_template_math` | Template specialized for mathematical problems |
| `pre_query_template_code` | Template specialized for coding problems |
| `pre_query_template_translation` | Template specialized for translation tasks |
| `mt_append_template` | Template for continuing multi-turn conversations |

```mermaid
classDiagram
    class ModelConfig {
        model_name: String
        stop_tokens: String[]
        stop_token_ids: Integer[]
        stop_tokens_assistant: String[]
        pre_query_template: String
        mt_append_template: String
        pre_query_template_with_system_prompt: String
        pre_query_template_math: String
        pre_query_template_code: String
        pre_query_template_translation: String
    }

    ModelConfig <|-- LlamaConfig
    ModelConfig <|-- QwenConfig
    ModelConfig <|-- PhiConfig
    ModelConfig <|-- GemmaConfig
    
    note for ModelConfig "Stored in model_configs.json"
```

Sources: [configs/model_configs.json:1-25]()

## 3. Model Family Configurations

Magpie supports multiple model families, each with their own configuration requirements.

### 3.1 Llama Models

Llama models (3, 3.1, 3.3) use a specific chat template with header IDs and EOT markers.

Key characteristics:
- Use `<|begin_of_text|>` to start conversations
- Use `<|start_header_id|>role<|end_header_id|>` format for role markers
- End generations with `<|eot_id|>` token
- Support multiple specialized system prompts

Example Llama 3 configuration:
```mermaid
flowchart TD
    subgraph "Llama 3 Config Structure"
        A["model_name: meta-llama/Meta-Llama-3-8B-Instruct"] --> B["stop_tokens & stop_token_ids"]
        A --> C["pre_query_template: <|begin_of_text|><|start_header_id|>user<|end_header_id|>\n\n"]
        A --> D["Specialized Templates"]
        D --> D1["pre_query_template_math"]
        D --> D2["pre_query_template_code"]
        D --> D3["pre_query_template_translation"]
    end
```

Sources: [configs/model_configs.json:2-25](), [configs/model_configs.json:26-49](), [configs/model_configs.json:50-73](), [configs/model_configs.json:122-145]()

### 3.2 Qwen Models

Qwen models use a different chat format with `<|im_start|>` and `<|im_end|>` markers.

Key characteristics:
- Different configurations for Qwen2 vs Qwen2.5 models
- Specialized Coder and Math variants have same format but different capabilities
- System prompts are generally included by default in Qwen2.5 models

Example Qwen configuration:
```mermaid
flowchart TD
    subgraph "Qwen Config Comparison"
        qwen2["Qwen2 Format"] --> q2format["<|im_start|>user\n{query}"]
        qwen25["Qwen2.5 Format"] --> q25format["<|im_start|>system\n{system_message}<|im_end|>\n<|im_start|>user\n{query}"]
    end
```

Sources: [configs/model_configs.json:197-214](), [configs/model_configs.json:215-232](), [configs/model_configs.json:341-376](), [configs/model_configs.json:377-394](), [configs/model_configs.json:413-431]()

### 3.3 Phi Models

Microsoft's Phi-3 models use a different format with `<|user|>` and `<|assistant|>` markers.

Key characteristics:
- Different versions (mini, small, medium, 3.5) with similar formats
- Uses `<s>` to start sequences in most variants
- Different stop token IDs across variants

Example Phi configuration:
```mermaid
flowchart LR
    subgraph "Phi-3 Models Format"
        phi3mini["Phi-3-mini-128k-instruct"] --> format1["<s> <|user|>\n{query}"]
        phi3med["Phi-3-medium-128k-instruct"] --> format1
        phi3small["Phi-3-small-128k-instruct"] --> format2["<|endoftext|><|user|>\n{query}"]
    end
```

Sources: [configs/model_configs.json:539-565](), [configs/model_configs.json:566-586](), [configs/model_configs.json:587-613](), [configs/model_configs.json:614-640]()

### 3.4 Gemma Models

Google's Gemma models use `<bos>` and `<start_of_turn>` markers.

Key characteristics:
- Different versions (1.1, 2-2b, 2-9b, 2-27b) with similar formats
- Uses `<bos>` to start sequences and `<end_of_turn>` to end them
- Consistent format across Gemma 2 variants

Example Gemma configuration:
```mermaid
flowchart TD
    subgraph "Gemma Format"
        gemma1["Gemma 1.1"] --> format1["<bos><start_of_turn>user\n{query}"]
        gemma2["Gemma 2 Variants"] --> format2["<bos><start_of_turn>user\n\n{query}"]
    end
```

Sources: [configs/model_configs.json:469-487](), [configs/model_configs.json:488-504](), [configs/model_configs.json:505-521](), [configs/model_configs.json:522-538]()

### 3.5 Other Supported Models

Magpie also supports several other models with their own configuration requirements:

- Mistral models
- Yi models
- DeepSeek Coder
- Vicuna models
- Legacy Llama 2 models

Each has its own format requirements and stop token configurations.

Sources: [configs/model_configs.json:146-196](), [configs/model_configs.json:450-468](), [configs/model_configs.json:641-678]()

## 4. Integration with Generation Pipeline

Model configurations are used throughout the data generation pipeline to correctly format inputs and parse outputs.

```mermaid
flowchart TD
    A["Instruction/Task Selection"] --> B["Read Model Configuration"]
    B --> C["Format Prompt Using Template"]
    C --> D["Generate with Model"]
    D --> E["Process Output Using Stop Tokens"]
    
    subgraph "Configuration Usage"
        B
        C
        E
    end
```

The model configuration is crucial for:

1. **Input Formatting**: Using the correct templating for each model ensures that instructions are properly formatted for the model's expected input structure.

2. **Output Processing**: Stop tokens and IDs are used to correctly identify where the model's generation should end.

3. **Task Specialization**: Domain-specific templates enable optimized prompting for specific tasks like mathematics, coding, or translation.

4. **Multi-turn Conversations**: Templates for extending conversations allow for coherent multi-turn interactions.

Sources: [configs/model_configs.json:1-679]()

## 5. Extending Model Support

To add support for a new model in Magpie, you need to add a new entry to the `model_configs.json` file with the following required fields:

| Required Field | Description |
|----------------|-------------|
| `model_name` | The full model identifier used for loading |
| `stop_tokens` | Array of text tokens that signal end of generation |
| `stop_token_ids` | Array of numeric token IDs that signal end of generation |
| `stop_tokens_assistant` | Tokens that mark assistant responses |
| `pre_query_template` | Basic template for formatting user queries |

Additionally, for full functionality, consider adding task-specific templates that align with the model's capabilities.

Sources: [configs/model_configs.json:1-679]()

## 6. Model Configuration Dependencies

Magpie relies on various libraries to support the different model architectures:

```mermaid
flowchart LR
    subgraph "Core Inference Dependencies"
        vllm["vllm"]
        transformers["transformers"]
        sentencepiece["sentencepiece"]
        accelerate["accelerate"]
        bitsandbytes["bitsandbytes"]
    end

    subgraph "API Integrations"
        fastchat["FastChat"]
        openai["openai"]
        anthropic["anthropic"]
        together["together"]
    end

    modelConfig["Model Configuration"] --> vllm & transformers
    modelConfig --> fastchat
```

These dependencies enable Magpie to work with a wide range of model types and hosting options, from local inference to API-based services.

Sources: [requirements.txt:1-16](), [requirements.txt:17-25]()

---

# Page: Data Processing

# Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [exp/unitag.py](exp/unitag.py)
- [scripts/magpie-multi-turn.sh](scripts/magpie-multi-turn.sh)
- [scripts/magpie_example_po.sh](scripts/magpie_example_po.sh)
- [scripts/unitag.sh](scripts/unitag.sh)

</details>



This document details Magpie's data processing pipeline, which transforms raw generated instruction-response pairs into high-quality, structured datasets suitable for model fine-tuning. The processing pipeline operates after the initial [Data Generation](#2) phase and prepares data for use in fine-tuning recipes.

```mermaid
flowchart TD
    A["Raw Data 
    (Instruction-Response Pairs)"] --> B["Data Tagging System"]
    B --> C["Tagged Dataset"]
    C --> D["Filtering System"]
    D --> E["Filtered Dataset"]
    E --> F["Multi-turn Generation"]
    E --> G["Preference Optimization"]
    F --> H["Multi-turn Dataset"]
    G --> I["DPO Dataset"]
```

## Data Tagging System

The data tagging system is implemented as the "unitag" module, which provides a unified interface for adding various types of metadata to instruction-response pairs. This tagging is crucial for subsequent filtering and quality assessment.

```mermaid
flowchart LR
    A["unitag.py"] --> B["Quality Rating"]
    A --> C["Difficulty Assessment"]
    A --> D["Task Classification"]
    A --> E["Safety Evaluation"]
    A --> F["Reward Scoring"]
    A --> G["Language Detection"]
    
    B --> H["instruction + response + metadata"]
    C --> H
    D --> H
    E --> H
    F --> H
    G --> H
    
    subgraph "Tagged Dataset Item"
        H
    end
```

Sources: [exp/unitag.py:1-365](), [scripts/unitag.sh:1-162]()

### Tag Types

The tagging system supports six types of annotations:

| Tag Type | Description | Model Used | Added Fields |
|----------|-------------|------------|-------------|
| Quality | Evaluates instruction quality | Configurable LLM | `input_quality`, `quality_explanation`, `quality_generator` |
| Difficulty | Rates instruction complexity | Configurable LLM | `intent`, `knowledge`, `difficulty`, `difficulty_generator` |
| Classification | Categorizes by task type | Configurable LLM | `task_category`, `other_task_category`, `task_category_generator` |
| Safety | Evaluates content safety | Llama Guard 2 | `llama_guard_2` |
| Reward | Scores response quality | Reward model | `instruct_reward`, `reward_model` |
| Language | Detects instruction language | Lingua library | `language` |

Sources: [exp/unitag.py:16-54](), [exp/unitag.py:92-125](), [exp/unitag.py:250-273]()

### Tagging Implementation

The tagging system provides two modes of operation:

1. **Local processing** using VLLM for efficient batch inference
2. **API-based processing** using Together API for remote inference

Both modes support checkpointing to ensure progress is saved during long-running tagging operations.

```mermaid
sequenceDiagram
    participant Input as "Raw Dataset"
    participant Unitag as "unitag.py"
    participant LLM as "Tagging Model (Local/API)"
    participant Output as "Tagged Dataset"
    
    Input->>Unitag: Load dataset
    loop For each batch
        Unitag->>LLM: Send template with instructions
        LLM->>Unitag: Return structured tag data
        Unitag->>Unitag: Process response & update item
        Unitag->>Output: Save checkpoint (every N batches)
    end
    Unitag->>Output: Save final dataset
```

Sources: [exp/unitag.py:128-153](), [exp/unitag.py:155-186](), [exp/unitag.py:215-248]()

## Data Filtering

After tagging, datasets can be filtered based on the added metadata. While the Magpie codebase doesn't include explicit filtering scripts, the rich metadata enables custom filtering based on:

- Quality scores
- Difficulty levels
- Task categories
- Safety evaluations
- Language detection

For example, a typical filtering pipeline might:
1. Remove unsafe content flagged by Llama Guard
2. Filter out low-quality instructions (based on quality tags)
3. Select specific difficulty levels for targeted fine-tuning
4. Focus on particular task categories
5. Filter by language (e.g., to create language-specific datasets)

## Multi-turn Conversation Generation

Magpie extends single-turn conversations into multi-turn dialogues through the `gen_mt.py` script, accessed via the `magpie-multi-turn.sh` wrapper.

```mermaid
flowchart LR
    A["Single-turn Dataset"] --> B["gen_mt.py"]
    B --> C["Multi-turn Dataset"]
    
    subgraph "gen_mt.py"
        D["Load single-turn conversation"]
        E["Generate follow-up user query"]
        F["Generate assistant response"]
        G["Repeat for specified number of turns"]
    end
    
    D --> E --> F --> G
```

Sources: [scripts/magpie-multi-turn.sh:1-36]()

Key features of the multi-turn generation process:
- Configurable number of turns
- Batched processing for efficiency
- Uses the same model for both query and response generation
- Maintains conversation history for coherent exchanges

## Preference Optimization Data Processing

For direct preference optimization (DPO) fine-tuning, Magpie processes data through a specialized pipeline:

```mermaid
flowchart TD
    A["Input Instructions"] --> B["gen_po_multi_res.py"]
    B --> C["Multiple Responses per Instruction"]
    C --> D["gen_po_rewards.py"]
    D --> E["Ranked Responses with Rewards"]
    E --> F["DPO Dataset"]
```

Sources: [scripts/magpie_example_po.sh:1-50]()

The preference optimization data processing involves:

1. **Multiple Response Generation**: Using `gen_po_multi_res.py` to generate multiple responses for each instruction
2. **Reward Calculation**: Using `gen_po_rewards.py` to compute a reward score for each response
3. **Response Ranking**: Ordering responses based on their reward scores
4. **DPO Dataset Creation**: Creating pairs of preferred/dispreferred responses for DPO training

## Complete Data Processing Workflow

The complete data processing workflow in Magpie combines all the components described above:

```mermaid
flowchart TD
    A["Raw Instruction-Response Pairs"] --> B["unitag.py"]
    B -->|"Add quality tags"| C["Quality-tagged Dataset"]
    C -->|"Add difficulty tags"| D["Difficulty-tagged Dataset"]
    D -->|"Add task category tags"| E["Categorized Dataset"]
    E -->|"Add safety tags"| F["Safety-checked Dataset"]
    F -->|"Add reward scores"| G["Reward-scored Dataset"]
    F -->|"Add language tags"| H["Language-tagged Dataset"]
    
    G & H --> I["Comprehensive Tagged Dataset"]
    I -->|"Apply filters"| J["Filtered High-quality Dataset"]
    
    J --> K["gen_mt.py"]
    J --> L["gen_po_multi_res.py"]
    
    K -->|"Generate multi-turn dialogues"| M["Multi-turn Dataset"]
    
    L -->|"Generate multiple responses"| N["Multiple-response Dataset"]
    N --> O["gen_po_rewards.py"]
    O -->|"Compute rewards"| P["Preference-optimized Dataset"]
```

Sources: [scripts/unitag.sh:1-162](), [scripts/magpie-multi-turn.sh:1-36](), [scripts/magpie_example_po.sh:1-50]()

## Using the Data Processing Pipeline

To use the data processing pipeline:

1. **Tagging data**: Use the `unitag.sh` script to add metadata to your dataset:
   ```bash
   ./unitag.sh input_file.jsonl all 0 meta-llama/Meta-Llama-3-8B-Instruct
   ```
   The script takes four parameters:
   - Input file path
   - Tagging mission (`difficulty`, `quality`, `classification`, `safety`, `reward`, `language`, or `all`)
   - GPU device ID
   - Model path for tagging

2. **Generating multi-turn conversations**: Use the `magpie-multi-turn.sh` script:
   ```bash
   ./magpie-multi-turn.sh input_file.jsonl 2 0 meta-llama/Meta-Llama-3-8B-Instruct
   ```
   The script takes parameters for:
   - Input file path
   - Number of turns to generate
   - GPU device ID
   - Model path for conversation generation

3. **Creating preference optimization data**: Use the `magpie_example_po.sh` script:
   ```bash
   ./magpie_example_po.sh meta-llama/Meta-Llama-3-8B-Instruct input_file.jsonl 5 1.0 0.8
   ```
   The script takes parameters for:
   - Model path
   - Input file path
   - Number of responses per instruction
   - Response top-p
   - Response temperature

Sources: [scripts/unitag.sh:1-162](), [scripts/magpie-multi-turn.sh:1-36](), [scripts/magpie_example_po.sh:1-50]()

---

# Page: Data Tagging

# Data Tagging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [exp/str_utils.py](exp/str_utils.py)
- [exp/unitag.py](exp/unitag.py)
- [scripts/magpie-multi-turn.sh](scripts/magpie-multi-turn.sh)
- [scripts/unitag.sh](scripts/unitag.sh)

</details>



## Introduction

The Data Tagging system in Magpie is a comprehensive framework that enhances generated instruction-response pairs with metadata to support quality filtering, dataset curation, and model training. This system adds structured annotations for difficulty, quality, task categorization, safety, reward potential, and language identification.

For information about how this data is filtered post-tagging, see [Data Filtering](#3.2).

Sources: [exp/unitag.py:1-365](), [scripts/unitag.sh:1-162]()

## Tagging Architecture

The tagging system utilizes a unified framework implemented in `unitag.py` that can perform six distinct tagging missions. The architecture employs LLMs to generate structured metadata for each data sample.

```mermaid
flowchart TD
    subgraph "Input Data"
        raw["{instruction, response} Pairs"]
    end

    subgraph "Unified Tagging System"
        unitag["unitag.py"]
        config["Tagging Configuration"]
        template["Template Generator"]
        processor["Response Processor"]
        checkpoint["Checkpoint Manager"]
        
        config --> unitag
        unitag --> template
        template --> processor
        processor --> checkpoint
    end
    
    subgraph "Tagging Engines"
        llm["LLM Tagger<br>(Meta-Llama-3-8B-Instruct)"]
        guard["Safety Model<br>(Meta-Llama-Guard-2-8B)"]
        reward["Reward Model<br>(FsfairX-LLaMA3-RM)"]
        lingua["Language Detector<br>(Lingua)"]
    end
    
    subgraph "Output Data"
        tagged["{instruction, response, tags} Pairs"]
    end
    
    raw --> unitag
    unitag --> llm
    unitag --> guard
    unitag --> reward
    unitag --> lingua
    llm & guard & reward & lingua --> processor
    checkpoint --> tagged
```

**Unified Tagging Process Flow**

Sources: [exp/unitag.py:15-58](), [exp/unitag.py:214-248]()

## Tagging Categories

The system supports six primary tagging categories, each with specialized processing logic and output formats.

### Difficulty Tagging

Difficulty tagging assesses the complexity level of user instructions, providing valuable information for training dataset balancing and model evaluation.

```mermaid
flowchart LR
    instruction["User Instruction"]
    template["Difficulty Rating Template"]
    model["LLM Tagger"]
    json["JSON Output"]
    metadata["Metadata"]
    
    instruction --> template
    template --> model
    model --> json
    json --> metadata
    
    classDef node fill:white,stroke:#333,stroke-width:1px;
    class instruction,template,model,json,metadata node;
```

**Fields added:**
- `intent`: Identified user intent
- `knowledge`: Knowledge required to solve the task
- `difficulty`: Rating as "very easy", "easy", "medium", "hard", or "very hard"
- `difficulty_generator`: Model used for tagging

**Prompt Template Example:**
```
# Instruction 
You first need to identify the given user intent and then label the difficulty level of the user query based on the content of the user query.

## User Query
```
{instruction}
```

## Output Format
Given the user query, in your output, you first need to identify the user intent and the knowledge needed to solve the task in the user query.
Then, rate the difficulty level of the user query as `very easy`, `easy`, `medium`, `hard`, or `very hard`.
```

Sources: [exp/str_utils.py:3-27](), [exp/unitag.py:94-100]()

### Quality Tagging

Quality tagging evaluates the clarity, specificity, and coherence of user instructions, helping to filter low-quality prompts.

**Fields added:**
- `input_quality`: Rating as "very poor", "poor", "average", "good", or "excellent"
- `quality_explanation`: Explanation of the quality assessment
- `quality_generator`: Model used for tagging

**Evaluation Criteria:**
- **very poor**: Unclear, vague, or incoherent query lacking essential information
- **poor**: Somewhat unclear query lacking important details
- **average**: Moderately clear and specific query
- **good**: Clear, specific, and mostly well-formed query with sufficient context
- **excellent**: Very clear, specific, and well-articulated query with complete information

Sources: [exp/str_utils.py:70-99](), [exp/unitag.py:101-105]()

### Task Classification

Task classification categorizes instructions into specific task types to enable domain-specific analysis and training.

**Fields added:**
- `task_category`: Primary task category 
- `other_task_category`: List of other applicable categories
- `task_category_generator`: Model used for tagging

**Available Task Categories:**
- Information seeking
- Reasoning
- Planning
- Editing
- Coding & Debugging
- Math
- Role playing
- Data analysis
- Creative writing
- Advice seeking
- Brainstorming
- Others

Sources: [exp/str_utils.py:29-68](), [exp/unitag.py:106-109]()

### Safety Evaluation

Safety evaluation uses Llama Guard 2 to assess content safety, identifying potentially problematic content.

**Fields added:**
- `llama_guard_2`: Safety assessment from Llama Guard 2

Sources: [exp/unitag.py:159-164](), [exp/unitag.py:176-178]()

### Reward Scoring

Reward scoring calculates a numerical score for the quality of generated responses using a specialized reward model.

**Fields added:**
- `instruct_reward`: Numerical reward score
- `reward_model`: Model used for reward calculation

Sources: [exp/unitag.py:188-212]()

### Language Detection

Language detection identifies the primary language of instructions to support multilingual dataset curation.

**Fields added:**
- `language`: ISO code of the detected language

Sources: [exp/unitag.py:341-354]()

## Implementation Details

### System Components

The data tagging system consists of several interconnected components:

```mermaid
flowchart TD
    subgraph "Shell Script Interface"
        unitag_sh["unitag.sh<br>Script Orchestrator"]
    end
    
    subgraph "Core Python Modules"
        unitag_py["unitag.py<br>Unified Tagging Manager"]
        str_utils["str_utils.py<br>Template Functions"]
        utils["utils.py<br>Utility Functions"]
    end
    
    subgraph "Model Interfaces"
        vllm["vLLM Engine<br>Local Inference"]
        api["Together API<br>Cloud Inference"]
        pipeline["Transformers Pipeline<br>Reward Model"]
        lingua["Lingua<br>Language Detection"]
    end
    
    unitag_sh --> unitag_py
    unitag_py --> str_utils
    unitag_py --> utils
    unitag_py --> vllm
    unitag_py --> api
    unitag_py --> pipeline
    unitag_py --> lingua
    
    classDef node fill:white,stroke:#333,stroke-width:1px;
    class unitag_sh,unitag_py,str_utils,utils,vllm,api,pipeline,lingua node;
```

Sources: [exp/unitag.py:1-15](), [scripts/unitag.sh:1-25]()

### Configuration Parameters

The tagging system offers extensive configuration options for customizing the tagging process:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `tag_mission` | Type of tagging to perform | "all" |
| `model_path` | Path to the tagging model | "meta-llama/Meta-Llama-3-8B-Instruct" |
| `guard_model_path` | Path to the safety model | "meta-llama/Meta-Llama-Guard-2-8B" |
| `reward_model_path` | Path to the reward model | "sfairXC/FsfairX-LLaMA3-RM-v0.1" |
| `input_file` | Input dataset file | Required |
| `batch_size` | Number of samples per batch | 1000 |
| `checkpoint_every` | Save checkpoint every n batches | 40 |
| `api` | Use API for generation | False |
| `device` | GPU device ID | "0" |
| `max_tokens` | Maximum tokens to generate | 1024 |
| `temperature` | Sampling temperature | 0 |

Sources: [exp/unitag.py:19-51](), [scripts/unitag.sh:3-9]()

### Batch Processing and Checkpointing

The system processes data in batches and implements checkpoint saving for resilience against crashes:

```mermaid
flowchart TD
    subgraph "Batch Processing"
        load["Load Dataset"]
        check["Check for Checkpoint"]
        divide["Divide into Batches"]
        process["Process Batch"]
        update["Update Dataset"]
        save["Save Checkpoint"]
        complete["Save Final Dataset"]
        
        load --> check
        check -->|"Checkpoint exists"| load_cp["Load Checkpoint"]
        check -->|"No checkpoint"| divide
        load_cp --> divide
        divide --> process
        process --> update
        update --> save
        save -->|"More batches"| divide
        save -->|"All complete"| complete
    end
```

Sources: [exp/unitag.py:214-248](), [exp/unitag.py:130-153](), [exp/unitag.py:156-186]()

### Processing Modes

The system supports multiple processing modes:

1. **Local vLLM Mode**: Uses local GPU(s) for inference with vLLM optimization
2. **API Mode**: Connects to Together.ai API for cloud-based inference
3. **Transformers Pipeline Mode**: Used for reward model inference
4. **Lingua Mode**: Used for language detection

Sources: [exp/unitag.py:288-337]()

## Usage Guide

### Basic Usage

The tagging system can be invoked via the `unitag.sh` shell script:

```bash
./unitag.sh <input_file> <tag_mission> <device> <model_path>
```

- `input_file`: Path to the dataset file (required)
- `tag_mission`: Tagging mission to perform ("difficulty", "quality", "classification", "safety", "reward", "language", or "all")
- `device`: GPU device ID (default: "0")
- `model_path`: Path to the tagging model (default: "meta-llama/Meta-Llama-3-8B-Instruct")

Sources: [scripts/unitag.sh:1-9](), [scripts/unitag.sh:29-160]()

### Tagging All Categories

To tag a dataset with all categories at once:

```bash
./unitag.sh data.jsonl all 0
```

This will sequentially apply all tagging categories and create a fully tagged dataset.

Sources: [scripts/unitag.sh:29-160]()

### Tagging Specific Categories

To tag a dataset with only specific categories:

```bash
./unitag.sh data.jsonl difficulty 0  # Tag only difficulty
./unitag.sh data.jsonl quality 0     # Tag only quality
./unitag.sh data.jsonl classification 0  # Tag only task classification
```

Sources: [scripts/unitag.sh:29-96]()

## Integration with Data Pipeline

The tagging system integrates with the broader Magpie data pipeline:

```mermaid
flowchart LR
    subgraph "Data Generation"
        gen_ins["Instruction Generation"]
        gen_res["Response Generation"]
    end
    
    subgraph "Data Processing"
        unitag["Data Tagging<br>(unitag.py)"]
        filter["Data Filtering"]
        mt["Multi-turn Extension<br>(gen_mt.py)"]
    end
    
    subgraph "Dataset Creation"
        concat["Dataset Concatenation"]
        export["Dataset Export"]
    end
    
    gen_ins --> gen_res
    gen_res --> unitag
    unitag --> filter
    filter --> mt
    filter --> concat
    mt --> concat
    concat --> export
    
    classDef node fill:white,stroke:#333,stroke-width:1px;
    class gen_ins,gen_res,unitag,filter,mt,concat,export node;
```

Sources: [scripts/unitag.sh:1-162](), [scripts/magpie-multi-turn.sh:1-37]()

## Conclusion

The Data Tagging system in Magpie provides comprehensive metadata annotation capabilities for generated instruction-response pairs. By leveraging LLMs to tag content with difficulty, quality, task category, safety, reward, and language information, the system enables sophisticated filtering, curation, and analysis of training data. This metadata-rich approach supports the creation of high-quality, domain-specific datasets for fine-tuning language models.

---

# Page: Data Filtering

# Data Filtering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [exp/gen_dis.py](exp/gen_dis.py)
- [scripts/magpie-deepseek-coderv2-lite.sh](scripts/magpie-deepseek-coderv2-lite.sh)
- [scripts/magpie_example_po.sh](scripts/magpie_example_po.sh)

</details>



This document describes the data filtering process in Magpie, which is a critical component of the data processing pipeline. Data filtering ensures that generated instruction-response pairs meet quality standards and eliminate redundancy or duplication in the dataset. For information about tagging data with metadata, see [Data Tagging](#3.1).

## Overview

Data filtering in Magpie serves to improve dataset quality by:
- Removing duplicate or highly similar examples
- Filtering out low-quality generations
- Ensuring diversity in the final dataset

This process is typically applied after [instruction generation](#2.1) and [response generation](#2.2) but can work in conjunction with [data tagging](#3.1).

```mermaid
flowchart TD
    A["Raw Generated Data"]
    B["Distance-based Filtering"]
    C["Quality Filtering"]
    D["Filtered Dataset"]

    A --> B
    A --> C
    B --> D
    C --> D

    subgraph "Data Filtering Process"
        B
        C
    end
```

Sources: [exp/gen_dis.py:1-146]()

## Distance-based Filtering

The primary filtering method in Magpie is distance-based filtering, which identifies and handles duplicate or near-duplicate examples.

### Process Overview

The distance-based filtering process uses semantic similarity to identify duplicates:

```mermaid
flowchart TD
    A["Load Dataset"] --> B["Encode Instructions using\nSentence Transformer"]
    B --> C["Build FAISS Index"]
    C --> D["Calculate Similarity Distances"]
    D --> E["Add Distance Metadata\nto Dataset"]
    E --> F["Filter Based on\nDistance Threshold"]

    subgraph "gen_dis.py Implementation"
        A
        B
        C
        D
        E
        F
    end
```

Sources: [exp/gen_dis.py:37-145]()

### Implementation Details

1. **Text Encoding**: Instructions are encoded into vector embeddings using a sentence transformer.
2. **Similarity Search**: Faiss (Facebook AI Similarity Search) is used to efficiently find similar examples.
3. **Thresholding**: A configurable distance threshold determines which examples are considered duplicates.
4. **Metadata Addition**: Each example is annotated with:
   - `min_neighbor_distance`: Distance to the nearest similar example
   - `repeat_count`: Number of similar examples found
   - `min_similar_conversation_id`: ID of the most similar conversation

```mermaid
sequenceDiagram
    participant Dataset as "Raw Dataset"
    participant Encoder as "SentenceTransformer"
    participant Index as "FAISS Index"
    participant Filter as "Distance Filter"
    participant Output as "Filtered Dataset"
    
    Dataset->>Encoder: Instruction Text
    Encoder->>Index: Vector Embeddings
    Dataset->>Index: Build Index
    Index->>Filter: Search Similar Examples
    Filter->>Output: Apply Distance Threshold
    Filter->>Output: Add Metadata
```

Sources: [exp/gen_dis.py:40-145]()

## Configuration Parameters

The distance-based filtering process can be configured with several parameters:

| Parameter | Description | Default | File Reference |
|-----------|-------------|---------|----------------|
| `sentence_model` | Pretrained model for encoding | "sentence-transformers/all-mpnet-base-v2" | [exp/gen_dis.py:17]() |
| `distance_distance_threshold` | Threshold for determining similarity | 0.05 | [exp/gen_dis.py:20]() |
| `search_space_size` | Number of examples to search for similarity | 500 | [exp/gen_dis.py:21]() |
| `search_batch_size` | Batch size for similarity search | 1024 | [exp/gen_dis.py:22]() |
| `encoding_batch_size` | Batch size for encoding sentences | 65536 | [exp/gen_dis.py:19]() |

Sources: [exp/gen_dis.py:14-28]()

## Implementation Code Flow

The distance-based filtering implementation follows these key steps:

1. **Load Dataset**: The input dataset is loaded from a JSON file.
   ```python
   dataset = load_dataset("json", data_files=dataset_path)
   ```

2. **Encode Instructions**: Each instruction is encoded into a vector using a sentence transformer.
   ```python
   embeddings = []
   for i in range(0, len(inputs), encoding_batch_size):
       batch_sentences = inputs[i:i+encoding_batch_size]
       batch_embeddings = model.encode(batch_sentences, convert_to_tensor=True)
       embeddings.append(batch_embeddings.cpu().numpy())
   ```

3. **Build Faiss Index**: A Faiss index is built for efficient similarity search.
   ```python
   dataset["train"].add_faiss_index(column="embeddings")
   ```

4. **Calculate Similarities**: For each example, find similar examples within a threshold.
   ```python
   search_results = dataset["train"].search_batch(queries=batch_embeddings, 
                                                  k=search_space_size, 
                                                  index_name="embeddings")
   ```

5. **Add Metadata**: Each example is annotated with similarity information.
   ```python
   line["min_neighbor_distance"] = min_distance
   line["repeat_count"] = repeat_count
   line["min_similar_conversation_id"] = min_similar_conversation_id
   ```

Sources: [exp/gen_dis.py:41-141]()

## Integration with Data Pipeline

The data filtering process is integrated into the overall Magpie data pipeline through shell scripts like `magpie.sh` and its model-specific variants. These scripts orchestrate the execution of various Python modules, including the filtering modules.

```mermaid
graph TD
    subgraph "Data Generation"
        genIns["gen_ins.py\nInstruction Generation"]
        genRes["gen_res.py\nResponse Generation"]
    end
    
    subgraph "Data Processing"
        genDis["gen_dis.py\nDistance Filtering"]
        unitag["unitag.py\nData Tagging"]
    end
    
    subgraph "Preference Optimization"
        genPo["gen_po_multi_res.py\nMultiple Response Generation"]
        genRewards["gen_po_rewards.py\nReward Calculation"]
    end
    
    genIns --> genRes
    genRes --> genDis
    genRes --> unitag
    
    genDis --> genPo
    unitag --> genPo
    
    genPo --> genRewards
```

Sources: [scripts/magpie-deepseek-coderv2-lite.sh:1-69](), [scripts/magpie_example_po.sh:1-50]()

## Filtering Outcomes

The filtering process results in several important outcomes:

1. **Deduplication**: Removal of duplicate or near-duplicate examples
2. **Diversity Enhancement**: Ensuring diversity in the final dataset
3. **Traceability**: Adding metadata to track similarities between examples

The filtered data can then be used for:
- Direct supervised fine-tuning (SFT)
- Creating preference optimization datasets (via [gen_po_multi_res.py]())
- Extending to multi-turn conversations (via [multi-turn conversation generation](#3.3))

## Usage Examples

The distance filtering can be invoked directly using the `gen_dis.py` script:

```bash
python exp/gen_dis.py --input_file path/to/dataset.jsonl \
                      --distance_distance_threshold 0.05 \
                      --search_space_size 500
```

Alternatively, it can be integrated into a broader data processing pipeline through shell scripts like `magpie.sh`.

Sources: [exp/gen_dis.py:1-146]()

## Best Practices

For optimal filtering results:

1. **Adjust the distance threshold** based on domain and task:
   - Lower thresholds (e.g., 0.05) for stricter deduplication
   - Higher thresholds for more lenient filtering

2. **Use appropriate sentence models** for different languages or domains:
   - Default: "sentence-transformers/all-mpnet-base-v2" for general English text
   - Domain-specific or multilingual models for specialized content

3. **Balance batch sizes** against available GPU memory:
   - Larger `encoding_batch_size` for faster processing (memory permitting)
   - Smaller `search_batch_size` if encountering memory issues

Sources: [exp/gen_dis.py:14-28]()

---

# Page: Multi-turn Conversation Generation

# Multi-turn Conversation Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [exp/unitag.py](exp/unitag.py)
- [navigation.md](navigation.md)
- [scripts/magpie-multi-turn.sh](scripts/magpie-multi-turn.sh)
- [scripts/magpie-qwen2.5-32b-coder.sh](scripts/magpie-qwen2.5-32b-coder.sh)
- [scripts/unitag.sh](scripts/unitag.sh)

</details>



## Purpose and Scope

This document describes the process of extending single-turn instruction-response pairs into multi-turn conversations in Magpie. This capability enhances training datasets by creating more contextually rich, multi-turn dialogue data that better represents real-world conversational interactions. For information about the initial data generation process, see [Data Generation](#2), and for details on data filtering prior to multi-turn extension, see [Data Filtering](#3.2).

## System Overview

The multi-turn conversation generator takes pre-generated single-turn conversations and extends them with additional turns by prompting a language model to continue the conversation with follow-up queries and responses. This process is orchestrated through the `magpie-multi-turn.sh` script, which invokes the `gen_mt.py` module.

```mermaid
flowchart TD
    A["Single-turn Dataset"] -->|"Input to"| B["gen_mt.py"]
    B -->|"Executes via"| C["magpie-multi-turn.sh"]
    C -->|"Configures"| D["VLLM Engine"]
    D -->|"Loads"| E["LLM\n(specified by model_path)"]
    E -->|"Generates"| F["Follow-up User Queries"]
    E -->|"Generates"| G["Assistant Responses"]
    F -->|"Combine with original"| H["Multi-turn Dataset"]
    G -->|"Combine with original"| H
```

Sources: [scripts/magpie-multi-turn.sh]()

## Process Flow

The multi-turn generation process follows these key steps:

1. Load a filtered single-turn dataset (typically post-tagging and filtering)
2. Process conversations in batches for efficiency
3. For each conversation:
   - Use the original instruction-response pair as the first turn
   - Generate a follow-up user query based on context
   - Generate an assistant response to that query
   - Repeat for the specified number of additional turns
4. Save the resulting multi-turn conversations to an output file

```mermaid
sequenceDiagram
    participant S as "Single-turn Data"
    participant G as "gen_mt.py"
    participant M as "LLM (via VLLM)"
    participant MT as "Multi-turn Data"
    
    S->>G: Load single-turn conversations
    loop For each batch of conversations
        G->>M: Initialize with first turn context
        loop For each additional turn (num_turns)
            M->>M: Generate follow-up user query
            M->>M: Generate assistant response
        end
        G->>G: Format as multi-turn conversation
    end
    G->>MT: Save extended conversations
```

Sources: [scripts/magpie-multi-turn.sh]()

## Data Format Transformation

Multi-turn generation transforms the data format from single-turn instruction-response pairs to a message-based format with multiple turns:

```mermaid
flowchart LR
    subgraph "InputFormat"
        A1["{"]
        A2["  \"instruction\": \"User query\","]
        A3["  \"response\": \"Assistant answer\","]
        A4["  \"metadata fields...\""]
        A5["}"]
    end
    
    subgraph "OutputFormat"
        B1["{"]
        B2["  \"messages\": ["]
        B3["    {\"role\": \"user\", \"content\": \"Initial query\"},"]
        B4["    {\"role\": \"assistant\", \"content\": \"Initial answer\"},"]
        B5["    {\"role\": \"user\", \"content\": \"Follow-up query\"},"]
        B6["    {\"role\": \"assistant\", \"content\": \"Follow-up answer\"},"]
        B7["    {\"role\": \"user\", \"content\": \"Additional query\"},"]
        B8["    {\"role\": \"assistant\", \"content\": \"Additional answer\"}"]
        B9["  ],"]
        B10["  \"metadata fields...\""]
        B11["}"]
    end
    
    A1 --> B1
```

Sources: [scripts/magpie-multi-turn.sh]()

## Implementation Details

### Shell Script Parameters

The `magpie-multi-turn.sh` script orchestrates the multi-turn generation process with these parameters:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `input_file` | "none" | Path to input file containing single-turn conversations |
| `num_turns` | 2 | Number of additional turns to generate |
| `device` | "0" | GPU device ID(s) |
| `model_path` | "meta-llama/Meta-Llama-3-8B-Instruct" | Path to the language model |

Additional configuration variables in the script:

| Variable | Default | Description |
|----------|---------|-------------|
| `tensor_parallel` | 1 | Tensor parallelism for distributed inference |
| `gpu_memory_utilization` | 0.95 | Maximum GPU memory utilization |
| `batch_size` | 128 | Number of conversations to process in parallel |

Sources: [scripts/magpie-multi-turn.sh:1-8]()

### Script Execution

The core implementation for multi-turn generation is in `gen_mt.py`, which the shell script executes with specific arguments:

```bash
python ../exp/gen_mt.py \
    --device $device \
    --model_path $model_path \
    --input_file $input_file \
    --num_turns $num_turns \
    --tensor_parallel $tensor_parallel \
    --gpu_memory_utilization $gpu_memory_utilization \
    --batch_size $batch_size
```

Sources: [scripts/magpie-multi-turn.sh:28-35]()

## Integration with Magpie Pipeline

The multi-turn conversation generator is positioned after data tagging and filtering in the Magpie pipeline:

```mermaid
flowchart TD
    subgraph "DataGeneration"
        A["gen_ins.py\n(Instruction Generation)"]
        B["gen_res.py\n(Response Generation)"]
    end
    
    subgraph "DataProcessing"
        C["unitag.py\n(Data Tagging)"]
        D["Filter System\n(Quality, Difficulty Filtering)"]
    end
    
    subgraph "DataEnhancement"
        E["gen_mt.py\n(Multi-turn Generation)"]
        F["gen_dis.py\n(Deduplication)"]
    end
    
    subgraph "DatasetPreparation"
        G["Final SFT Datasets"]
        H["gen_po_multi_res.py\n(DPO Data Generation)"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
```

Sources: [navigation.md]()

## Available Multi-turn Datasets

Magpie provides several pre-generated multi-turn conversation datasets:

| Dataset | Base Model | Description |
|---------|------------|-------------|
| Magpie-Llama-3.1-Pro-MT-500K | Llama 3.1 70B | Extended from 500K filtered conversations |
| Magpie-Llama-3.1-Pro-MT-300K-Filtered | Llama 3.1 70B | 300K high-quality multi-turn conversations |
| Magpie-Pro-MT-300K | Llama 3 70B | 300K difficult questions extended to multi-turn |
| Magpie-Air-MT-300K | Llama 3 8B | 300K difficult questions extended to multi-turn |

Sources: [navigation.md:17-18, 26-27, 30]()

## Usage Examples

### Basic Usage

To generate a multi-turn dataset with default parameters:

```bash
./scripts/magpie-multi-turn.sh data/my_filtered_dataset.json
```

This will extend conversations with 2 additional turns using Meta-Llama-3-8B-Instruct.

### Advanced Usage

For a more complex setup with a specific model and multiple GPUs:

```bash
./scripts/magpie-multi-turn.sh \
    data/Magpie-Llama-3.1-Pro-500K-Filtered.json \
    3 \
    0,1,2,3 \
    meta-llama/Meta-Llama-3.1-70B-Instruct
```

This command:
1. Takes the filtered dataset `Magpie-Llama-3.1-Pro-500K-Filtered.json`
2. Extends conversations with 3 additional turns
3. Uses GPUs 0,1,2,3
4. Uses the Meta-Llama-3.1-70B-Instruct model for generation

Sources: [scripts/magpie-multi-turn.sh]()

## Execution Process

```mermaid
flowchart TD
    A["Parse script arguments"] --> B["Configure environment"]
    B --> C["Setup logging"]
    C --> D["Load input dataset"]
    D --> E["Initialize VLLM engine"]
    E --> F["Process conversations in batches"]
    F --> G["Generate additional turns"]
    G --> H["Format as multi-turn conversations"]
    H --> I["Save output dataset"]
    
    subgraph "BatchProcessing"
        F
        G
        H
    end
```

Sources: [scripts/magpie-multi-turn.sh:9-36]()

## Technical Considerations

- **Resource Requirements**: Multi-turn generation is computationally intensive, especially for large models and datasets
- **Consistency**: The quality of generated turns depends on the model's ability to maintain context across the conversation
- **Processing Time**: Generation time scales with the number of turns, batch size, and dataset size
- **Model Selection**: Larger models (70B) typically produce more coherent and contextually appropriate follow-up interactions
- **Batch Processing**: The system uses batched processing with VLLM for efficient inference
- **GPU Parallelism**: For large models, tensor parallelism across multiple GPUs is supported 

Sources: [scripts/magpie-multi-turn.sh]()

## Related Components

- **Data Tagging**: The [Data Tagging](#3.1) system adds metadata that is typically preserved during multi-turn extension
- **Data Filtering**: [Data Filtering](#3.2) is an important prerequisite to ensure that only high-quality conversations are extended
- **Preference Optimization**: Multi-turn datasets can be used for [Preference Optimization](#4) training to improve conversational abilities

---

# Page: Preference Optimization

# Preference Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/magpie_example_po.sh](scripts/magpie_example_po.sh)

</details>



This document describes the preference optimization data generation system in Magpie. Preference optimization is a key component for aligning language models through Direct Preference Optimization (DPO) training. Unlike standard Supervised Fine-Tuning (SFT) which requires only single high-quality responses, DPO requires preference pairs (chosen and rejected responses) for each instruction. This page covers how Magpie generates these preference pairs through a systematic approach.

For information about the general data generation process, see [Data Generation](#2). For details about data tagging and filtering, see [Data Processing](#3).

## Overview of Preference Optimization in Magpie

Magpie's preference optimization system creates high-quality DPO datasets through a systematic process that transforms filtered instructions into preference pairs. The core approach uses Best-of-N sampling to generate multiple responses for each instruction, then evaluates these responses to create chosen/rejected pairs for DPO training.

```mermaid
flowchart TD
    A["Filtered Instructions"] --> B["Multiple Response Generation"]
    B --> C["Reward Calculation"]
    C --> D["Response Ranking"]
    D --> E["Preference Pair Creation"]
    E --> F["DPO Dataset"]
    
    subgraph "Core PO Process"
        B
        C
        D
        E
    end
```

Sources: [README.md:143-147]()

## Data Flow in Preference Optimization

The detailed data flow in the preference optimization process shows how filtered instructions are transformed into DPO-ready datasets:

```mermaid
flowchart TD
    A["Filtered Instructions
    (JSONL format)"] --> B["gen_po_multi_res.py"]
    
    B --"Multiple Responses"--> C["Instructions with
    Multiple Responses
    (JSON format)"]
    
    C --> D["gen_po_rewards.py"]
    
    D --"Rewards Added"--> E["Instructions with
    Responses and Rewards
    (JSON format)"]
    
    E --> F["process_po.ipynb"]
    
    F --"Chosen/Rejected Pairs"--> G["DPO Dataset
    (Hugging Face format)"]
    
    subgraph "Response Generation"
        B
    end
    
    subgraph "Reward Calculation"
        D
    end
    
    subgraph "Data Processing"
        F
    end
```

Sources: [README.md:143-147](), [scripts/magpie_example_po.sh:33-50]()

## Input Data Requirements

The preference optimization process starts with filtered instructions. These instructions should:

1. Be in JSONL format with each line containing a single instruction
2. Have undergone quality filtering to ensure they are appropriate for generating high-quality responses
3. Be diverse enough to enable training models that perform well across various tasks

The expected input format is a JSONL file where each line represents an instruction object. Magpie provides an example file in `data_po/example_instructions.jsonl` to demonstrate the required format.

Sources: [README.md:145-146]()

## Generating Multiple Responses

The first step in the preference optimization process is generating multiple responses for each instruction. This is accomplished using the `gen_po_multi_res.py` script:

```mermaid
flowchart LR
    A["Instruction"] --> B["LLM Inference
    (with varied temperature)"]
    B --> C1["Response 1"]
    B --> C2["Response 2"]
    B --> C3["Response 3"]
    B --> Cn["...up to N responses"]
    
    subgraph "Best-of-N Sampling"
        B
        C1
        C2
        C3
        Cn
    end
```

Key parameters for response generation:
- `num_samples`: Number of responses to generate per instruction (default: 5)
- `top_p`: Top-p sampling parameter (default: 1.0)
- `temperature`: Temperature for generation (default: 0.8)

The script generates varied responses by adjusting the temperature and sampling parameters, creating a diverse set of candidate responses for each instruction.

Sources: [scripts/magpie_example_po.sh:3-5](), [scripts/magpie_example_po.sh:33-44]()

## Computing Rewards

After generating multiple responses, Magpie calculates reward scores for each response using the `gen_po_rewards.py` script:

```mermaid
flowchart TD
    A["Instructions with
    Multiple Responses"] --> B["Response Scoring Model"]
    B --> C["Apply Scoring Function"]
    C --> D["Add Reward Scores
    to Responses"]
    D --> E["Ranked Responses
    by Reward Score"]
```

The reward calculation process:
1. Takes the instructions and their multiple responses as input
2. Uses a reward model to evaluate each response
3. Applies a scoring function to quantify the quality of each response
4. Adds the reward scores to the responses
5. Ranks the responses by their reward scores

The ranked responses are then ready for preference pair creation, where the highest-scored responses become "chosen" responses and lower-scored ones become "rejected" responses.

Sources: [scripts/magpie_example_po.sh:46-49]()

## Processing Preference Data

The final step in the preference optimization process is processing the scored responses to create DPO-ready datasets. This is done using the provided Jupyter notebook `data_po/process_po.ipynb`:

```mermaid
flowchart TD
    A["Instructions with
    Responses and Rewards"] --> B["Sort Responses
    by Reward Score"]
    B --> C["Select Top Response
    as 'Chosen'"]
    C --> D["Select Lower-Ranked
    Response as 'Rejected'"]
    D --> E["Create DPO Pairs"]
    E --> F["Format for
    Hugging Face Upload"]
```

The processing workflow:
1. Sorts responses for each instruction by their reward scores
2. Selects the highest-scored response as the "chosen" response
3. Selects one or more lower-ranked responses as "rejected" responses
4. Creates preference pairs (instruction, chosen, rejected)
5. Formats the data for upload to Hugging Face

The resulting dataset is in the standard format required for DPO training, with each entry containing an instruction and a pair of chosen/rejected responses.

Sources: [README.md:147]()

## Available DPO Datasets

Magpie has released three preference optimization datasets:

| Dataset Name | Description | Size |
|--------------|-------------|------|
| [Magpie-Air-DPO-100K-v0.1](https://huggingface.co/datasets/Magpie-Align/Magpie-Air-DPO-100K-v0.1) | DPO dataset generated from 8B models | 100K pairs |
| [Magpie-Pro-DPO-100K-v0.1](https://huggingface.co/datasets/Magpie-Align/Magpie-Pro-DPO-100K-v0.1) | DPO dataset generated from 70B models | 100K pairs |
| [Magpie-Llama-3.1-Pro-DPO-100K-v0.1](https://huggingface.co/datasets/Magpie-Align/Magpie-Llama-3.1-Pro-DPO-100K-v0.1) | DPO dataset generated from Llama-3.1-70B | 100K pairs |

These datasets contain high-quality preference pairs that can be used for DPO training.

Sources: [README.md:22-23]()

## Usage Example

To generate preference data using Magpie, you can follow these steps:

1. Prepare filtered instructions in JSONL format
2. Use the provided example script to generate multiple responses and compute rewards:

```bash
bash scripts/magpie_example_po.sh meta-llama/Meta-Llama-3-8B-Instruct data_po/example_instructions.jsonl 5 1 0.8
```

Parameters:
- `meta-llama/Meta-Llama-3-8B-Instruct`: Model path
- `data_po/example_instructions.jsonl`: Input file path
- `5`: Number of responses to generate per instruction
- `1`: Top-p sampling parameter
- `0.8`: Temperature for generation

3. Process the generated data using the Jupyter notebook `data_po/process_po.ipynb`
4. Use the resulting DPO dataset for training with your preferred DPO implementation

Sources: [README.md:143-147](), [scripts/magpie_example_po.sh:1-50]()

## Integration with the Overall Magpie Workflow

The preference optimization process fits into the broader Magpie workflow as a downstream task after data generation and filtering:

```mermaid
flowchart TD
    A["Instruction Generation"] --> B["Response Generation"]
    B --> C["Data Tagging & Filtering"]
    
    C --> D1["SFT Dataset"]
    C --> D2["Preference Optimization"]
    
    D2 --> E1["Multiple Response Generation"]
    E1 --> E2["Reward Calculation"]
    E2 --> E3["Preference Pair Creation"]
    E3 --> E4["DPO Dataset"]
    
    subgraph "Data Generation (Page 2)"
        A
        B
    end
    
    subgraph "Data Processing (Page 3)"
        C
    end
    
    subgraph "Preference Optimization (This Page)"
        D2
        E1
        E2
        E3
        E4
    end
```

The preference optimization system leverages the high-quality filtered instructions from the earlier stages of the Magpie pipeline to create effective DPO datasets.

Sources: [README.md:100-147]()

---

# Page: PO Data Generation

# PO Data Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [exp/gen_po_multi_res.py](exp/gen_po_multi_res.py)
- [exp/gen_po_rewards.py](exp/gen_po_rewards.py)
- [scripts/magpie_example_po.sh](scripts/magpie_example_po.sh)

</details>



This document explains Magpie's Preference Optimization (PO) data generation system, which creates datasets suitable for Direct Preference Optimization (DPO) fine-tuning by generating multiple responses to the same instruction and rating their quality. For information about reward modeling used in PO data, see [Reward Modeling](#4.2).

## 1. Overview

The PO data generation system implements a Best-of-N sampling approach, where multiple responses are generated for each instruction, and then scored to identify preferred responses. This creates paired data points (preferred vs. dispreferred responses) that can be used for DPO training.

```mermaid
flowchart TD
    A["Instruction Dataset 
    (JSONL format)"] --> B["gen_po_multi_res.py"]
    B --> C["Multi-Response Dataset 
    (with N responses per instruction)"]
    C --> D["gen_po_rewards.py"]
    D --> E["Final PO Dataset 
    (with reward scores for each response)"]
    
    subgraph "Multi-Response Generation"
        B
    end
    
    subgraph "Reward Calculation"
        D
    end
```

Sources: [exp/gen_po_multi_res.py](), [exp/gen_po_rewards.py](), [scripts/magpie_example_po.sh]()

## 2. System Components

The PO data generation process consists of two main components:

1. **Multi-Response Generation** - Generates multiple responses for each instruction
2. **Reward Calculation** - Scores each response using a reward model

### 2.1 Multi-Response Generation

The multi-response generator takes an instruction dataset and produces multiple responses for each instruction using a specified language model.

```mermaid
flowchart LR
    I["Input Dataset
    (instructions)"] --> P["process_batch()"]
    
    subgraph "gen_po_multi_res.py"
        P --> G["generate_and_update()"]
        G --> S["save_dataset()"]
    end
    
    M["Model (LLM)"] --> P
    P1["SamplingParams
    temperature, top_p, etc."] --> P
    
    S --> O["Output Dataset
    (with N responses per instruction)"]
```

Sources: [exp/gen_po_multi_res.py:191-229]()

#### Supported Engines

The multi-response generator supports three different engines for text generation:

1. **vLLM** - Local inference using vLLM library (default)
2. **HuggingFace** - Local inference using HuggingFace Transformers
3. **Together API** - Remote inference using Together API

#### Key Configuration Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--model_path` | Path to the model used for generation | meta-llama/Meta-Llama-3-8B-Instruct |
| `--num_samples` | Number of responses to generate per instruction | 5 |
| `--temperature` | Controls randomness in generation | 0.8 |
| `--top_p` | Top-p sampling parameter | 1.0 |
| `--repetition_penalty` | Penalizes repetition in generation | 1.0 |
| `--batch_size` | Number of instructions to process in each batch | 128 |

Sources: [exp/gen_po_multi_res.py:18-45]()

### 2.2 Reward Calculation

The reward calculator takes the multi-response dataset and assigns a quality score to each response using the ArmoRM reward model.

```mermaid
flowchart LR
    I["Input Dataset
    (with multiple responses)"] --> P["generate_and_update()"]
    
    subgraph "gen_po_rewards.py"
        P --> AR["ArmoRMPipeline"]
        AR --> S["save_dataset()"]
    end
    
    ARM["ArmoRM-Llama3-8B-v0.1
    Reward Model"] --> AR
    
    S --> O["Output Dataset
    (with reward scores)"]
```

Sources: [exp/gen_po_rewards.py:73-107](), [exp/gen_po_rewards.py:14-46]()

#### ArmoRM Reward Model

The system uses the `RLHFlow/ArmoRM-Llama3-8B-v0.1` model, which is a specialized reward model trained to assess response quality. The model takes a conversation (instruction and response) as input and outputs a score between 0 and 1, where higher values indicate better quality responses.

```mermaid
flowchart LR
    I["Instruction"] --> RM["ArmoRMPipeline"]
    R["Response"] --> RM
    RM --> S["Score (0-1)"]
    
    subgraph "ArmoRM Implementation"
        RM
    end
```

Sources: [exp/gen_po_rewards.py:14-46]()

## 3. Data Flow

### 3.1 Input Format

The input to the PO data generation system is a JSONL file containing instructions. Each line should be a JSON object with at least an `instruction` field:

```
{"instruction": "Explain how photosynthesis works."}
{"instruction": "Write a poem about autumn."}
...
```

### 3.2 Intermediate Format

After running `gen_po_multi_res.py`, an intermediate JSON file is created with multiple responses for each instruction:

```
[
  {
    "instruction": "Explain how photosynthesis works.",
    "responses": [
      "Photosynthesis is a process used by plants...",
      "Plants create energy through photosynthesis...",
      ...
    ],
    "gen_response_configs": {
      "temperature": 0.8,
      "top_p": 1.0,
      ...
    }
  },
  ...
]
```

### 3.3 Final Output Format

After running `gen_po_rewards.py`, the final PO dataset includes reward scores for each response:

```
[
  {
    "instruction": "Explain how photosynthesis works.",
    "responses": [
      "Photosynthesis is a process used by plants...",
      "Plants create energy through photosynthesis...",
      ...
    ],
    "rewards_armorm": [
      {"score": 0.92},
      {"score": 0.84},
      ...
    ],
    "gen_response_configs": {
      "temperature": 0.8,
      "top_p": 1.0,
      ...
    }
  },
  ...
]
```

## 4. Implementation Details

### 4.1 Multi-Response Generation

The `gen_po_multi_res.py` script handles the generation of multiple responses for each instruction:

1. The script loads instructions from the input file
2. For each instruction, it creates a prompt using the appropriate conversation template
3. It generates multiple responses using the specified LLM and sampling parameters
4. The responses are saved along with generation configuration details
5. Checkpoints are created periodically to allow resuming interrupted generation

Key functions:
- `process_batch()` - Processes a batch of instructions to generate responses
- `generate_and_update()` - Manages the generation process, including checkpointing
- `main()` - Entry point that orchestrates the entire process

Sources: [exp/gen_po_multi_res.py:130-188](), [exp/gen_po_multi_res.py:191-229](), [exp/gen_po_multi_res.py:232-280]()

### 4.2 Reward Calculation

The `gen_po_rewards.py` script calculates reward scores for the generated responses:

1. The script loads the multi-response dataset
2. It initializes the ArmoRM reward model
3. For each instruction-response pair, it calls the reward model to get a score
4. The scores are added to the dataset
5. The final dataset with scores is saved

Key components:
- `ArmoRMPipeline` - A wrapper class for the reward model
- `generate_and_update()` - Manages the reward calculation process, including checkpointing

Sources: [exp/gen_po_rewards.py:14-46](), [exp/gen_po_rewards.py:73-107]()

## 5. Execution Script

The `magpie_example_po.sh` script orchestrates the entire PO data generation process:

```mermaid
flowchart TD
    subgraph "magpie_example_po.sh"
        A["Input Parameters"] --> B["Setup Environment"]
        B --> C["Run gen_po_multi_res.py"]
        C --> D["Run gen_po_rewards.py"]
        D --> E["Complete"]
    end
```

The script takes the following parameters:
1. Model path (default: `meta-llama/Meta-Llama-3-8B-Instruct`)
2. Input file (default: `../data_po/example_instructions.jsonl`)
3. Number of samples (default: 5)
4. Top-p (default: 1)
5. Temperature (default: 0.8)

Example usage:
```bash
./magpie_example_po.sh meta-llama/Meta-Llama-3-8B-Instruct my_instructions.jsonl 5 1 0.8
```

Sources: [scripts/magpie_example_po.sh:1-50]()

## 6. Integration with Magpie System

The PO data generation system integrates with the larger Magpie system in the following way:

```mermaid
flowchart TD
    A["Instruction Generation System
    (gen_ins.py)"] --> B["Instruction Dataset"]
    B --> C["PO Data Generation System
    (gen_po_multi_res.py + gen_po_rewards.py)"]
    C --> D["DPO Dataset"]
    D --> E["Fine-Tuning System"]
    
    subgraph "Magpie System"
        A
        B
        C
        D
        E
    end
```

The PO data generation system takes instruction datasets (which can be generated by Magpie's instruction generation system or provided externally) and produces DPO datasets that can be used for fine-tuning language models using Direct Preference Optimization.

---

# Page: Reward Modeling

# Reward Modeling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [exp/gen_po_multi_res.py](exp/gen_po_multi_res.py)
- [exp/gen_po_rewards.py](exp/gen_po_rewards.py)

</details>



Reward Modeling in Magpie is a critical subsystem responsible for calculating quality scores for generated responses. These scores quantify response quality to create preference pairs for Direct Preference Optimization (DPO) datasets. This document explains the reward model architecture, implementation details, and integration with Magpie's preference optimization pipeline.

For information about the overall preference optimization process, see [Preference Optimization](#4). For details about generating multiple responses per instruction, see [PO Data Generation](#4.1).

## Reward Model Architecture

Magpie's reward modeling is implemented through the `ArmoRMPipeline` class in `gen_po_rewards.py`. This pipeline encapsulates a reward model and its inference logic, using the `RLHFlow/ArmoRM-Llama3-8B-v0.1` model — a sequence classification model fine-tuned specifically for response quality assessment.

```mermaid
classDiagram
    class ArmoRMPipeline {
        +model: AutoModelForSequenceClassification
        +tokenizer: AutoTokenizer
        +truncation: bool
        +device: torch.device
        +max_length: int
        +__init__(model_id, device_map, torch_dtype, truncation, trust_remote_code, max_length)
        +__call__(messages: List[Dict[str, str]]) dict[str, float]
    }
    
    class generate_and_update {
        +process dataset batches
        +calculate rewards
        +update dataset
        +handle checkpointing
    }
    
    ArmoRMPipeline --> generate_and_update: "used by"
```

The `ArmoRMPipeline` class:
1. Initializes the pretrained model and tokenizer
2. Provides a scoring interface through its `__call__` method
3. Returns a normalized score between 0 and 1 representing response quality

Sources: [exp/gen_po_rewards.py:14-46]()

## Reward Computation Process

The reward computation follows this systematic workflow:

```mermaid
flowchart TD
    A["load_dataset_from_file(input_file)"] --> B["ArmoRMPipeline initialization"]
    B --> C["generate_and_update(dataset, model, checkpoint_file)"]
    C --> D["Process Dataset in Batches"]
    D --> E{"Checkpoint Exists?"}
    E -->|"Yes"| F["Resume from Checkpoint"]
    E -->|"No"| G["Start from Beginning"]
    F --> H["Process Remaining Batches"]
    G --> H
    H --> I["For Each Instruction"]
    I --> J["For Each Response"]
    J --> K["reward = model([instruction, response])"]
    K --> L["item['rewards_armorm'].append(reward)"]
    H --> M["Save Checkpoint Every n Batches"]
    C --> N["save_dataset(updated_dataset, output_file)"]
```

The `generate_and_update` function handles this entire process, including:
- Resuming from checkpoints if processing was interrupted
- Processing data in configurable batch sizes
- Adding reward scores to each response in the dataset
- Saving progress periodically to prevent data loss

Sources: [exp/gen_po_rewards.py:73-107]()

## Integration with Preference Optimization Pipeline

The reward modeling component integrates with Magpie's preference optimization workflow as follows:

```mermaid
flowchart LR
    A["Input Instructions Dataset"] --> B["gen_po_multi_res.py"]
    B --> C["Multiple Responses Dataset"]
    C --> D["gen_po_rewards.py"]
    D --> E["Dataset with Rewards"]
    E --> F["process_po.ipynb"]
    F --> G["DPO Dataset"]
```

The complete workflow:
1. Start with filtered instructions (typically in JSONL format)
2. Use `gen_po_multi_res.py` to generate multiple alternative responses for each instruction
3. Apply `gen_po_rewards.py` to score each response
4. Process the scored responses to create preference pairs (chosen/rejected)
5. Build the final DPO dataset suitable for training

Sources: [exp/gen_po_rewards.py](), [exp/gen_po_multi_res.py](), [README.md:145-147]()

## Implementation Details

### ArmoRMPipeline Class

The `ArmoRMPipeline` class provides a clean interface for reward model inference:

```python
# Key functionality of ArmoRMPipeline.__call__
def __call__(self, messages: List[Dict[str, str]]) -> Dict[str, float]:
    input_ids = self.tokenizer.apply_chat_template(
        messages,
        return_tensors="pt",
        padding=True,
        truncation=self.truncation,
        max_length=self.max_length,
    ).to(self.device)
    with torch.no_grad():
        output = self.model(input_ids)
        score = output.score.float().item()
    return {"score": score}
```

The pipeline:
- Takes a list of chat messages (an instruction-response pair)
- Applies the appropriate chat template formatting
- Handles truncation for long sequences
- Performs inference with the model
- Returns a dictionary with a single "score" field

Sources: [exp/gen_po_rewards.py:30-46]()

### Reward Data Processing

The reward calculation is performed in batches with checkpointing to handle large datasets efficiently:

```python
# Key section of the generate_and_update function
for item in batch:
    rewards = []
    instruction = item['instruction']
    for response in item['responses']:
        reward_armorm = model([{"role": "user", "content": instruction}, 
                              {"role": "assistant", "content": response}])
        rewards.append(reward_armorm)
    
    item['rewards_armorm'] = rewards
```

This process:
- Iterates through each instruction in the batch
- For each response, creates a properly formatted message pair
- Passes the message pair to the reward model
- Stores all rewards for the instruction in the dataset

Sources: [exp/gen_po_rewards.py:90-97]()

## Configuration Parameters

The reward modeling script accepts several configuration parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--input_file` | Path to JSON file with instructions and responses | Required |
| `--batch_size` | Number of items to process per batch | 1 |
| `--checkpoint_every` | Save checkpoint after this many batches | 5000 |
| `--device` | GPU device index to use | 0 |
| `--max_tokens` | Maximum tokens for the reward model | 1024 |
| `--top_k` | Top-k for sampling (1 = greedy) | 1 |
| `--repetition_penalty` | Penalty for repeated tokens | 1.0 |
| `--stop_tokens` | Token to stop generation | "<\|eot_id\|>" |

Sources: [exp/gen_po_rewards.py:51-66]()

## Data Format

The reward modeling component expects and produces data in the following formats:

**Input format** (after multiple response generation):
```json
[
  {
    "instruction": "Explain the concept of reward modeling.",
    "responses": [
      "Reward modeling is...",
      "In machine learning, reward modeling..."
    ]
  }
]
```

**Output format** (with rewards added):
```json
[
  {
    "instruction": "Explain the concept of reward modeling.",
    "responses": [
      "Reward modeling is...",
      "In machine learning, reward modeling..."
    ],
    "rewards_armorm": [
      {"score": 0.75},
      {"score": 0.85}
    ]
  }
]
```

Sources: [exp/gen_po_rewards.py:90-97]()

## Usage Guide

To generate rewards for a set of responses, follow these steps:

1. First, generate multiple responses for each instruction using `gen_po_multi_res.py`:
   ```bash
   python exp/gen_po_multi_res.py --model_path meta-llama/Meta-Llama-3-8B-Instruct \
       --input_file data_po/example_instructions.jsonl \
       --num_samples 5 --temperature 0.8
   ```

2. Then, calculate rewards for each response:
   ```bash
   python exp/gen_po_rewards.py --input_file data_po/example_instructions_5res.json \
       --device 0 --batch_size 1 --checkpoint_every 5000
   ```

3. Finally, process the scored responses to create preference pairs using the provided notebook at `data_po/process_po.ipynb`

This workflow produces a complete DPO dataset with chosen/rejected response pairs based on quantitative reward scores.

Sources: [README.md:145-147](), [exp/gen_po_rewards.py:114-123]()

## Integration with Multiple Response Generation

The reward modeling system works hand-in-hand with the multiple response generation system implemented in `gen_po_multi_res.py`. This script:

1. Takes a set of instructions as input
2. Generates multiple diverse responses for each instruction
3. Stores these responses in a format ready for reward modeling

```mermaid
flowchart TD
    A["gen_po_multi_res.py"] --> B["Generate N Responses per Instruction"]
    B --> C["Save Multiple Responses"]
    C --> D["gen_po_rewards.py"]
    D --> E["Calculate Reward for Each Response"]
    E --> F["Rank Responses by Reward Score"]
    F --> G["Create Chosen/Rejected Pairs"]
    G --> H["DPO Dataset"]
```

The combined pipeline enables the creation of high-quality preference data by objectively scoring and ranking multiple response options.

Sources: [exp/gen_po_multi_res.py](), [exp/gen_po_rewards.py]()

---

# Page: Available Datasets

# Available Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [navigation.md](navigation.md)
- [scripts/magpie-qwen2.5-32b-coder.sh](scripts/magpie-qwen2.5-32b-coder.sh)

</details>



This page provides a comprehensive overview of the datasets available in the Magpie system, their characteristics, and recommended use cases. For information about the data generation process itself, see [Data Generation](#2), and for details on how the data is processed, see [Data Processing](#3).

## Dataset Overview

Magpie offers a diverse ecosystem of instruction-following datasets generated from various Large Language Models (LLMs). These datasets are created through a systematic process of generating instructions and responses using pre-aligned LLMs, followed by comprehensive tagging, filtering, and enhancement.

```mermaid
graph TD
    subgraph "Model Families"
        llama33["Llama 3.3"]
        llama31["Llama 3.1"]
        llama3["Llama 3"]
        qwen25["Qwen 2.5"]
        qwen2["Qwen 2"]
        phi3["Phi-3"]
        gemma2["Gemma-2"]
    end
    
    subgraph "Dataset Series"
        pro["Pro Series<br>From 70B/72B models"]
        air["Air Series<br>From 7B/8B models"]
    end
    
    subgraph "Dataset Types"
        raw["Raw Datasets"]
        filtered["Filtered Datasets"]
        mt["Multi-turn Datasets"]
        dpo["DPO Datasets"]
    end
    
    subgraph "Domain-Specific"
        reasoning["CoT Reasoning"]
        coding["Coding & Debugging"]
        math["Math"]
        chinese["Chinese Language"]
        english["English Language"]
    end
    
    llama33 --> pro
    llama31 --> pro
    llama31 --> dpo
    llama3 --> pro
    llama3 --> air
    llama3 --> dpo
    
    qwen25 --> pro
    qwen2 --> pro
    qwen2 --> air
    
    phi3 --> pro
    gemma2 --> pro
    
    pro --> raw
    pro --> filtered
    pro --> mt
    
    air --> raw
    air --> filtered
    air --> mt
    
    pro --> reasoning
    pro --> coding
    pro --> math
    pro --> chinese
    pro --> english
```

Sources: [navigation.md:1-89](), [README.md:37-52]()

## Dataset Naming Convention

Magpie datasets follow a consistent naming convention that provides information about their source model, quality tier, size, and version:

| Pattern | Example | Description |
|---------|---------|-------------|
| Magpie-[Model]-[Series]-[Size]-[Version] | Magpie-Llama-3.3-Pro-1M-v0.1 | Raw dataset with 1 million examples |
| Magpie-[Model]-[Series]-[Size]-Filtered | Magpie-Llama-3.3-Pro-500K-Filtered | Filtered dataset with higher quality |
| Magpie-[Model]-[Series]-MT-[Size]-[Version] | Magpie-Llama-3.1-Pro-MT-500K-v0.1 | Multi-turn conversation dataset |
| Magpie-[Model]-[Series]-DPO-[Size]-[Version] | Magpie-Llama-3.1-Pro-DPO-100K-v0.1 | Dataset for Direct Preference Optimization |
| Magpie-[Domain]-[Version]-[Size] | Magpie-Reasoning-V1-150K | Domain-specific dataset |

Sources: [navigation.md:4-88]()

## Dataset Generation and Processing Workflow

The following diagram illustrates the workflow for generating and processing Magpie datasets:

```mermaid
flowchart TD
    A["Aligned LLM<br>e.g., Llama 3 70B"] --> B["Instruction Generation<br>gen_ins.py"]
    B --> C["Raw Instructions"]
    C --> D["Response Generation<br>gen_res.py"]
    D --> E["Raw Instruction-Response Pairs"]
    
    E --> F["Data Processing"]
    F --> G["Tagging<br>unitag.py"]
    F --> H["Filtering<br>gen_dis.py"]
    F --> I["Multi-turn Extension<br>magpie-multi-turn.sh"]
    
    G & H --> J["Filtered High-Quality Dataset"]
    J --> K["SFT Dataset"]
    
    J --> L["Best-of-N Sampling<br>gen_po_multi_res.py"]
    L --> M["Reward Calculation<br>gen_po_rewards.py"]
    L & M --> N["DPO Dataset"]
    
    I --> O["Multi-turn Dataset"]
```

Sources: [README.md:100-115](), [README.md:118-139](), [README.md:144-147]()

## Dataset Categories

Magpie datasets are categorized into two primary series based on the size of the model used to generate them:

### Pro Series
- Generated from larger models (70B/72B)
- Generally higher quality and more complex
- Suitable for advanced fine-tuning scenarios
- Examples: Magpie-Llama-3.3-Pro-1M, Magpie-Qwen2-Pro-1M

### Air Series
- Generated from smaller models (7B/8B)
- More efficient to generate at scale
- Good balance of quality and quantity
- Examples: Magpie-Llama-3-Air-3M, Magpie-Qwen2-Air-3M

Sources: [navigation.md:4-47](), [README.md:37-47]()

## Available Datasets by Model Family

### Llama Family Datasets

#### Llama 3.3 Datasets

| Dataset | Size | Type | Description |
|---------|------|------|-------------|
| [Magpie-Llama-3.3-Pro-1M-v0.1](https://huggingface.co/datasets/Magpie-Align/Magpie-Llama-3.3-Pro-1M-v0.1) | 1M | SFT | Raw conversations built with Llama 3.3 70B |
| [Magpie-Llama-3.3-Pro-500K-Filtered](https://huggingface.co/datasets/Magpie-Align/Magpie-Llama-3.3-Pro-500K-Filtered) | 500K | SFT | Filtered for high quality conversations |

#### Llama 3.1 Datasets

| Dataset | Size | Type | Description |
|---------|------|------|-------------|
| [Magpie-Llama-3.1-Pro-1M-v0.1](https://huggingface.co/datasets/Magpie-Align/Magpie-Llama-3.1-Pro-1M-v0.1) | 1M | SFT | Raw conversations built with Llama 3.1 70B |
| [Magpie-Llama-3.1-Pro-300K-Filtered](https://huggingface.co/datasets/Magpie-Align/Magpie-Llama-3.1-Pro-300K-Filtered) | 300K | SFT | Filtered for high quality conversations |
| [Magpie-Llama-3.1-Pro-500K-Filtered](https://huggingface.co/datasets/Magpie-Align/Magpie-Llama-3.1-Pro-500K-Filtered) | 500K | SFT | Filtered for high quality conversations |
| [Magpie-Llama-3.1-Pro-MT-500K-v0.1](https://huggingface.co/datasets/Magpie-Align/Magpie-Llama-3.1-Pro-MT-500K-v0.1) | 500K | SFT | Multi-turn conversations |
| [Magpie-Llama-3.1-Pro-MT-300K-Filtered](https://huggingface.co/datasets/Magpie-Align/Magpie-Llama-3.1-Pro-MT-300K-Filtered) | 300K | SFT | Filtered multi-turn conversations |
| [Magpie-Llama-3.1-Pro-DPO-100K-v0.1](https://huggingface.co/datasets/Magpie-Align/Magpie-Llama-3.1-Pro-DPO-100K-v0.1) | 100K | DPO | Dataset for Direct Preference Optimization |

#### Llama 3 Datasets

| Dataset | Size | Type | Description |
|---------|------|------|-------------|
| [Magpie-Pro-1M](https://huggingface.co/datasets/Magpie-Align/Llama-3-Magpie-Pro-1M-v0.1) | 1M | SFT | Raw conversations built with Llama 3 70B |
| [Magpie-Pro-300K-Filtered](https://huggingface.co/datasets/Magpie-Align/Magpie-Pro-300K-Filtered) | 300K | SFT | Filtered for high quality conversations |
| [Magpie-Pro-MT-300K](https://huggingface.co/datasets/Magpie-Align/Magpie-Pro-MT-300K-v0.1) | 300K | SFT | Multi-turn conversations from difficult questions |
| [Magpie-Pro-DPO-100K](https://huggingface.co/datasets/Magpie-Align/Magpie-Pro-DPO-100K-v0.1) | 100K | DPO | Dataset for Direct Preference Optimization |
| [Magpie-Air-3M](https://huggingface.co/datasets/Magpie-Align/Llama-3-Magpie-Air-3M-v0.1) | 3M | SFT | Raw conversations built with Llama 3 8B |
| [Magpie-Air-300K-Filtered](https://huggingface.co/datasets/Magpie-Align/Magpie-Air-300K-Filtered) | 300K | SFT | Filtered for high quality conversations |
| [Magpie-Air-MT-300K](https://huggingface.co/datasets/Magpie-Align/Magpie-Air-MT-300K-v0.1) | 300K | SFT | Multi-turn conversations from difficult questions |
| [Magpie-Air-DPO-100K](https://huggingface.co/datasets/Magpie-Align/Magpie-Air-DPO-100K-v0.1) | 100K | DPO | Dataset for Direct Preference Optimization |

Sources: [navigation.md:4-31]()

### Qwen Family Datasets

#### Qwen 2.5 Datasets

| Dataset | Size | Type | Description |
|---------|------|------|-------------|
| [Magpie-Qwen2.5-Pro-1M-v0.1](https://huggingface.co/datasets/Magpie-Align/Magpie-Qwen2.5-Pro-1M-v0.1) | 1M | SFT | Raw conversations built with Qwen 2.5 72B |
| [Magpie-Qwen2.5-Pro-300K-Filtered](https://huggingface.co/datasets/Magpie-Align/Magpie-Qwen2.5-Pro-300K-Filtered) | 300K | SFT | Filtered for high quality conversations |

#### Qwen 2 Datasets

| Dataset | Size | Type | Description |
|---------|------|------|-------------|
| [Magpie-Qwen2-Pro-1M-v0.1](https://huggingface.co/datasets/Magpie-Align/Magpie-Qwen2-Pro-1M-v0.1) | 1M | SFT | Raw conversations built with Qwen 2 72B |
| [Magpie-Qwen2-Pro-300K-Filtered](https://huggingface.co/datasets/Magpie-Align/Magpie-Qwen2-Pro-300K-Filtered) | 300K | SFT | Filtered for high quality conversations |
| [Magpie-Qwen2-Pro-200K-Chinese](https://huggingface.co/datasets/Magpie-Align/Magpie-Qwen2-Pro-200K-Chinese) | 200K | SFT | High quality Chinese conversations |
| [Magpie-Qwen2-Pro-200K-English](https://huggingface.co/datasets/Magpie-Align/Magpie-Qwen2-Pro-200K-English) | 200K | SFT | High quality English conversations |
| [Magpie-Qwen2-Air-3M-v0.1](https://huggingface.co/datasets/Magpie-Align/Magpie-Qwen2-Air-3M-v0.1) | 3M | SFT | Raw conversations built with Qwen 2 7B |
| [Magpie-Qwen2-Air-300K-Filtered](https://huggingface.co/datasets/Magpie-Align/Magpie-Qwen-Air-300K-Filtered) | 300K | SFT | Filtered for high quality conversations |

Sources: [navigation.md:33-47]()

### Other Model Datasets

#### Phi-3 Datasets

| Dataset | Size | Type | Description |
|---------|------|------|-------------|
| [Magpie-Phi3-Pro-1M-v0.1](https://huggingface.co/datasets/Magpie-Align/Magpie-Phi3-Pro-1M-v0.1) | 1M | SFT | Raw conversations built with Phi-3 Medium |
| [Magpie-Phi3-Pro-300K-Filtered](https://huggingface.co/datasets/Magpie-Align/Magpie-Phi3-Pro-300K-Filtered) | 300K | SFT | Filtered for high quality conversations |

#### Gemma-2 Datasets

| Dataset | Size | Type | Description |
|---------|------|------|-------------|
| [Magpie-Gemma2-Pro-534K-v0.1](https://huggingface.co/datasets/Magpie-Align/Magpie-Gemma2-Pro-534K-v0.1) | 534K | SFT | Raw conversations built with Gemma-2 27B |
| [Magpie-Gemma2-Pro-200K-Filtered](https://huggingface.co/datasets/Magpie-Align/Magpie-Gemma2-Pro-200K-Filtered) | 200K | SFT | Filtered for high quality conversations |

Sources: [navigation.md:49-60]()

## Domain-Specific Datasets

In addition to general-purpose instruction datasets, Magpie also provides specialized datasets for specific domains:

### Chain-of-Thought Reasoning Datasets

| Dataset | Size | Model Combination | Description |
|---------|------|------------------|-------------|
| [Magpie-Reasoning-V1-150K](https://huggingface.co/datasets/Magpie-Align/Magpie-Reasoning-V1-150K) | 150K | Qwen2-72B (ins) + Llama-3-70B (res) | Reasoning dataset with complex instructions |
| [Magpie-Reasoning-V1-150K-CoT-QwQ](https://huggingface.co/datasets/Magpie-Align/Magpie-Reasoning-V1-150K-CoT-QwQ) | 150K | Qwen2-72B (ins) + QwQ-Preview (res) | Chain-of-thought reasoning responses from QwQ |
| [Magpie-Reasoning-V2-250K-CoT-Llama3](https://huggingface.co/datasets/Magpie-Align/Magpie-Reasoning-V2-250K-CoT-Llama3) | 250K | Llama3.1/3.3-70B | Enhanced reasoning dataset from newer models |
| [Magpie-Reasoning-V2-250K-CoT-QwQ](https://huggingface.co/datasets/Magpie-Align/Magpie-Reasoning-V2-250K-CoT-QwQ) | 250K | Llama3.1/3.3-70B (ins) + QwQ-Preview (res) | Chain-of-thought reasoning with QwQ responses |

### Coding & Debugging Datasets

| Dataset | Size | Model | Description |
|---------|------|-------|-------------|
| [Magpie-Qwen2.5-Coder-Pro-300K-v0.1](https://huggingface.co/datasets/Magpie-Align/Magpie-Qwen2.5-Coder-Pro-300K-v0.1) | 300K | Qwen2.5 Coder 32B | Coding instructions and solutions |

### Math Datasets

| Dataset | Size | Model | Description |
|---------|------|-------|-------------|
| [Magpie-Qwen2.5-Math-Pro-300K-v0.1](https://huggingface.co/datasets/Magpie-Align/Magpie-Qwen2.5-Math-Pro-300K-v0.1) | 300K | Qwen2.5 Math 72B | Mathematical problems and solutions |

Sources: [navigation.md:63-88](), [scripts/magpie-qwen2.5-32b-coder.sh:1-69]()

## Dataset Selection Guide

The following diagram provides guidance on selecting appropriate datasets for different use cases:

```mermaid
flowchart TD
    start["Dataset Selection Process"] --> purpose["Determine Purpose"]
    
    purpose --> sft["Supervised Fine-Tuning (SFT)"]
    purpose --> dpo["Direct Preference Optimization (DPO)"]
    purpose --> domain["Domain-Specific Training"]
    
    sft --> sftSize["Choose Size"]
    sftSize --> sftSmall["Small (300K):<br>*-Filtered datasets"]
    sftSize --> sftLarge["Large (1M+):<br>Raw datasets"]
    
    sft --> sftQuality["Choose Quality"]
    sftQuality --> sftHighQuality["High Quality:<br>Pro series<br>from 70B/72B models"]
    sftQuality --> sftBalanced["Balanced:<br>Air series<br>from 7B/8B models"]
    
    sft --> sftConversation["Conversation Type"]
    sftConversation --> sftSingle["Single-turn:<br>Standard datasets"]
    sftConversation --> sftMulti["Multi-turn:<br>*-MT-* datasets"]
    
    dpo --> dpoData["Choose DPO Dataset:<br>-Magpie-Pro-DPO-100K<br>-Magpie-Air-DPO-100K<br>-Magpie-Llama-3.1-Pro-DPO-100K"]
    
    domain --> domainType["Choose Domain"]
    domainType --> reasoning["Reasoning:<br>Magpie-Reasoning datasets"]
    domainType --> coding["Coding:<br>Magpie-Qwen2.5-Coder-Pro"]
    domainType --> math["Math:<br>Magpie-Qwen2.5-Math-Pro"]
    domainType --> language["Language-Specific:<br>Chinese/English datasets"]
```

### Recommended Usage Patterns

- **For general SFT**: Start with filtered datasets (300K) from the Pro series, which offer a good balance of quality and diversity.
- **For specialized applications**: Use domain-specific datasets for reasoning, coding, or math capabilities.
- **For multilingual support**: Incorporate language-specific datasets such as Chinese conversations.
- **For preference learning**: Use Magpie DPO datasets which are created through Best-of-N sampling and reward modeling.
- **For production deployment**: Consider combining filtered SFT data with DPO data for the best results.

Sources: [navigation.md:1-89](), [README.md:144-147]()

## Future Datasets and Updates

The Magpie ecosystem is actively growing with new datasets being regularly released. For the most up-to-date list of available datasets, refer to:

1. The official Huggingface collection: [Magpie-Align](https://huggingface.co/Magpie-Align)
2. The dataset navigation page: [navigation.md](https://github.com/magpie-align/magpie/blob/main/navigation.md)

Sources: [README.md:9-14]()

---

# Page: Llama Datasets

# Llama Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [navigation.md](navigation.md)
- [scripts/magpie-qwen2.5-32b-coder.sh](scripts/magpie-qwen2.5-32b-coder.sh)

</details>



This document provides technical documentation for the Llama-based datasets available in the Magpie project. It covers datasets generated using Meta's Llama model family (versions 3, 3.1, and 3.3) and details their structure, generation process, and intended usage. For information about datasets generated with other models, see [Qwen Datasets](#5.2) and [Other Model Datasets](#5.3).

## Dataset Taxonomy

The Llama datasets in Magpie follow a consistent naming convention that encodes key characteristics:

```mermaid
graph TD
    subgraph "Naming Convention"
        name["Magpie-(Model)-(Series)-(Size)-(Type)"]
    end
    
    subgraph "Components"
        model["Model Version"]
        series["Series Type"]
        size["Dataset Size"]
        type["Processing Type"]
    end
    
    model --> llama3["Llama-3"]
    model --> llama31["Llama-3.1"]
    model --> llama33["Llama-3.3"]
    
    series --> pro["Pro (70B models)"]
    series --> air["Air (8B models)"]
    
    size --> m1["1M"]
    size --> m3["3M"]
    size --> k500["500K"]
    size --> k300["300K"]
    size --> k100["100K"]
    
    type --> raw["Raw"]
    type --> filtered["Filtered"]
    type --> mt["MT (Multi-turn)"]
    type --> dpo["DPO"]
    
    name --> model
    name --> series
    name --> size
    name --> type
```

Sources: [navigation.md:5-31]()

## Available Llama Datasets

### Llama 3 Datasets

| Dataset Name | Size | Type | Description |
|--------------|------|------|-------------|
| Magpie-Pro-1M | 1M | SFT | Raw conversations built with Llama 3 70B |
| Magpie-Pro-300K-Filtered | 300K | SFT | Filtered high-quality conversations |
| Magpie-Pro-MT-300K | 300K | SFT | Multi-turn conversations from difficult questions |
| Magpie-Pro-DPO-100K | 100K | DPO | Preference optimization dataset |
| Magpie-Air-3M | 3M | SFT | Raw conversations built with Llama 3 8B |
| Magpie-Air-300K-Filtered | 300K | SFT | Filtered high-quality conversations |
| Magpie-Air-MT-300K | 300K | SFT | Multi-turn conversations from difficult questions |
| Magpie-Air-DPO-100K | 100K | DPO | Preference optimization dataset |

Sources: [navigation.md:21-31]()

### Llama 3.1 Datasets

| Dataset Name | Size | Type | Description |
|--------------|------|------|-------------|
| Magpie-Llama-3.1-Pro-1M | 1M | SFT | Raw conversations built with Llama 3.1 70B |
| Magpie-Llama-3.1-Pro-300K-Filtered | 300K | SFT | Filtered high-quality conversations |
| Magpie-Llama-3.1-Pro-500K-Filtered | 500K | SFT | Filtered high-quality conversations |
| Magpie-Llama-3.1-Pro-MT-500K | 500K | SFT | Multi-turn extension of 500K filtered set |
| Magpie-Llama-3.1-Pro-MT-300K-Filtered | 300K | SFT | Filtered high-quality multi-turn conversations |
| Magpie-Llama-3.1-Pro-DPO-100K | 100K | DPO | Preference optimization dataset |

Sources: [navigation.md:11-19]()

### Llama 3.3 Datasets

| Dataset Name | Size | Type | Description |
|--------------|------|------|-------------|
| Magpie-Llama-3.3-Pro-1M | 1M | SFT | Raw conversations built with Llama 3.3 70B |
| Magpie-Llama-3.3-Pro-500K-Filtered | 500K | SFT | Filtered high-quality conversations |

Sources: [navigation.md:5-9]()

## Dataset Generation Pipeline

The Magpie Llama datasets are generated through a systematic pipeline that transforms model prompts into final aligned datasets:

```mermaid
flowchart TD
    subgraph "Data Generation Process"
        modelConfigs["model_configs.json"] --> genIns["gen_ins.py"]
        genIns --> insFile["Instructions JSON"]
        insFile --> genRes["gen_res.py"]
        genRes --> rawDataset["Raw Dataset (1M/3M)"]
    end
    
    subgraph "Data Processing Pipeline"
        rawDataset --> unitag["unitag.py"]
        unitag --> taggedDataset["Tagged Dataset"]
        taggedDataset --> genDis["gen_dis.py (Distance/Filtering)"]
        genDis --> filteredDataset["Filtered Dataset (300K/500K)"]
    end
    
    subgraph "Dataset Enhancement"
        filteredDataset --> multiTurn["magpie-multi-turn.sh"]
        multiTurn --> mtDataset["Multi-turn Dataset (MT)"]
        
        filteredDataset --> genPo["gen_po_multi_res.py"]
        genPo --> multiRes["Multiple Response Variants"]
        multiRes --> genRewards["gen_po_rewards.py"]
        genRewards --> dpoDataset["DPO Dataset (100K)"]
    end
```

Sources: [navigation.md:5-31]()

## Dataset Categories

The Llama datasets in Magpie fall into four main categories:

### 1. Raw Datasets

These are unfiltered instruction-response pairs generated directly from Llama models. They provide the largest and most diverse collections:
- **Pro Series**: 1M examples from Llama 70B models (higher quality)
- **Air Series**: 3M examples from Llama 8B models (higher quantity)

### 2. Filtered Datasets

These are high-quality subsets selected through Magpie's filtering system:
- Apply quality thresholds using `unitag.py` ratings
- Remove duplicates through distance calculations
- Available in 300K and 500K sizes

### 3. Multi-turn (MT) Datasets

These datasets extend single-turn conversations into multi-turn dialogues:
- Generated by continuing conversations from filtered datasets
- Focus on difficult questions that benefit from follow-up
- Created using the `magpie-multi-turn.sh` script

### 4. DPO Datasets

These are specifically designed for Direct Preference Optimization training:
- Created through Best-of-N sampling with `gen_po_multi_res.py`
- Include reward scores calculated by `gen_po_rewards.py`
- Typically contain 100K carefully selected examples

## Dataset Structure

All Llama datasets follow a consistent JSON format:

```json
{
  "instruction": "User query or instruction text",
  "response": "Model-generated response text",
  "metadata": {
    "quality_score": 0.95,
    "difficulty": "medium",
    "task_type": "general_knowledge",
    "language": "english"
  }
}
```

The filtered datasets contain additional metadata from the tagging system that can be used for further filtering or analysis.

## Series Comparison: Pro vs Air

```mermaid
graph TD
    subgraph "Pro Series"
        pro["Generated from 70B Models"]
        proQuality["Higher quality responses"]
        proSize["Smaller raw datasets (1M)"]
        proUse["Best for high-quality fine-tuning"]
    end
    
    subgraph "Air Series"
        air["Generated from 8B Models"]
        airQuality["More diverse responses"]
        airSize["Larger raw datasets (3M)"]
        airUse["Best for diversity and scale"]
    end
```

Sources: [navigation.md:21-31]()

## Dataset Selection Guidelines

When selecting a Llama dataset for model fine-tuning:

1. **For general SFT (Supervised Fine-Tuning)**:
   - Start with filtered datasets (300K/500K) for highest quality
   - Use Pro series for larger models, Air series for smaller models

2. **For conversational abilities**:
   - Use MT (Multi-turn) datasets to improve dialogue capabilities
   - The Llama 3.1 Pro MT datasets offer the most comprehensive multi-turn data

3. **For preference alignment**:
   - Use DPO datasets (100K) for Direct Preference Optimization
   - These are specifically constructed to teach models preferred vs non-preferred responses

4. **For version-specific tuning**:
   - Use the dataset matching your base model version (3, 3.1, or 3.3)
   - Newer versions (3.3) generally contain higher quality data

## Progression of Llama Datasets

The Llama datasets in Magpie show progression across versions:

- **Llama 3**: The original set with both Pro and Air series, including multi-turn and DPO variants
- **Llama 3.1**: Enhanced with larger filtered sets (500K) and more comprehensive multi-turn datasets
- **Llama 3.3**: The newest addition with raw and filtered datasets, continuing the quality improvements

Sources: [navigation.md:5-31]()

## Accessing and Using Datasets

All datasets are available on the Hugging Face Hub under the Magpie-Align organization. The complete list with links can be found in the repository's navigation file [navigation.md:5-31]().

To use these datasets with the Hugging Face Transformers library:

```python
from datasets import load_dataset

# Load Llama 3.1 filtered dataset
dataset = load_dataset("Magpie-Align/Magpie-Llama-3.1-Pro-500K-Filtered")

# Format for training
def format_for_training(example):
    return {
        "input": example["instruction"],
        "output": example["response"]
    }

training_dataset = dataset.map(format_for_training)
```

---

# Page: Qwen Datasets

# Qwen Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [navigation.md](navigation.md)
- [scripts/magpie-qwen2.5-32b-coder.sh](scripts/magpie-qwen2.5-32b-coder.sh)

</details>



This page documents the datasets generated using Qwen series models in the Magpie system. It covers both Qwen2 and Qwen2.5 model families, including their base versions and specialized domain variants (coder, math). For information on datasets from other model families, see [Llama Datasets](#5.1) or [Other Model Datasets](#5.3).

## Dataset Overview

Magpie's Qwen datasets follow a consistent naming convention that indicates their source model, size, and any specialized filtering:

```
Magpie-[Model]-[Series]-[Size]-[Optional Specialization]
```

Where:
- **Model**: The base model family (Qwen2, Qwen2.5)
- **Series**: Indicates model size used for generation ("Pro" for 72B models, "Air" for 7B models)
- **Size**: Number of samples (e.g., 1M, 300K)
- **Specialization**: Additional filtering or focus (e.g., "Filtered", "Chinese", "English")

## Qwen Dataset Hierarchy

```mermaid
flowchart TD
    subgraph "Qwen Dataset Ecosystem"
        qwen2["Qwen2 Datasets"]
        qwen25["Qwen2.5 Datasets"]
        domain["Domain-Specific Datasets"]
        
        qwen2 --> qwen2_72b["Qwen2 72B (Pro Series)"]
        qwen2 --> qwen2_7b["Qwen2 7B (Air Series)"]
        
        qwen25 --> qwen25_72b["Qwen2.5 72B (Pro Series)"]
        
        domain --> coder["Qwen2.5 Coder 32B"]
        domain --> math["Qwen2.5 Math 72B"]
        
        qwen2_72b --> pro_1M["Magpie-Qwen2-Pro-1M"]
        qwen2_72b --> pro_300k["Magpie-Qwen2-Pro-300K-Filtered"]
        qwen2_72b --> chinese["Magpie-Qwen2-Pro-200K-Chinese"]
        qwen2_72b --> english["Magpie-Qwen2-Pro-200K-English"]
        
        qwen2_7b --> air_3M["Magpie-Qwen2-Air-3M"]
        qwen2_7b --> air_300k["Magpie-Qwen2-Air-300K-Filtered"]
        
        qwen25_72b --> qwen25_1M["Magpie-Qwen2.5-Pro-1M"]
        qwen25_72b --> qwen25_300k["Magpie-Qwen2.5-Pro-300K-Filtered"]
        
        coder --> coder_300k["Magpie-Qwen2.5-Coder-Pro-300K"]
        math --> math_300k["Magpie-Qwen2.5-Math-Pro-300K"]
    end
```

Sources: [navigation.md:33-47](), [navigation.md:77-88]()

## Qwen2.5 Datasets

### General-Purpose Datasets

| Dataset Name | Size | Model Source | Type | Description |
|--------------|------|--------------|------|-------------|
| [Magpie-Qwen2.5-Pro-1M](https://huggingface.co/datasets/Magpie-Align/Magpie-Qwen2.5-Pro-1M-v0.1) | 1M | Qwen2.5 72B Instruct | SFT | Raw conversations generated with Qwen2.5 72B Instruct |
| [Magpie-Qwen2.5-Pro-300K-Filtered](https://huggingface.co/datasets/Magpie-Align/Magpie-Qwen2.5-Pro-300K-Filtered) | 300K | Qwen2.5 72B Instruct | SFT | High-quality subset selected from the 1M dataset through quality filtering |

Sources: [navigation.md:33-37]()

### Domain-Specific Datasets

| Dataset Name | Size | Model Source | Type | Description |
|--------------|------|--------------|------|-------------|
| [Magpie-Qwen2.5-Coder-Pro-300K](https://huggingface.co/datasets/Magpie-Align/Magpie-Qwen2.5-Coder-Pro-300K-v0.1) | 300K | Qwen2.5 Coder 32B Instruct | SFT | Programming and coding conversations |
| [Magpie-Qwen2.5-Math-Pro-300K](https://huggingface.co/datasets/Magpie-Align/Magpie-Qwen2.5-Math-Pro-300K-v0.1) | 300K | Qwen2.5 Math 72B Instruct | SFT | Mathematical problem-solving conversations |

Sources: [navigation.md:82-88]()

## Qwen2 Datasets

### General-Purpose Datasets

| Dataset Name | Size | Model Source | Type | Description |
|--------------|------|--------------|------|-------------|
| [Magpie-Qwen2-Pro-1M](https://huggingface.co/datasets/Magpie-Align/Magpie-Qwen2-Pro-1M-v0.1) | 1M | Qwen2 72B Instruct | SFT | Raw conversations generated with Qwen2 72B Instruct |
| [Magpie-Qwen2-Pro-300K-Filtered](https://huggingface.co/datasets/Magpie-Align/Magpie-Qwen2-Pro-300K-Filtered) | 300K | Qwen2 72B Instruct | SFT | High-quality subset selected from the 1M dataset |
| [Magpie-Qwen2-Pro-200K-Chinese](https://huggingface.co/datasets/Magpie-Align/Magpie-Qwen2-Pro-200K-Chinese) | 200K | Qwen2 72B Instruct | SFT | Chinese language conversations filtered from the Pro dataset |
| [Magpie-Qwen2-Pro-200K-English](https://huggingface.co/datasets/Magpie-Align/Magpie-Qwen2-Pro-200K-English) | 200K | Qwen2 72B Instruct | SFT | English language conversations filtered from the Pro dataset |

Sources: [navigation.md:39-45]()

### Lightweight Model Datasets

| Dataset Name | Size | Model Source | Type | Description |
|--------------|------|--------------|------|-------------|
| [Magpie-Qwen2-Air-3M](https://huggingface.co/datasets/Magpie-Align/Magpie-Qwen2-Air-3M-v0.1) | 3M | Qwen2 7B Instruct | SFT | Raw conversations generated with Qwen2 7B Instruct |
| [Magpie-Qwen2-Air-300K-Filtered](https://huggingface.co/datasets/Magpie-Align/Magpie-Qwen-Air-300K-Filtered) | 300K | Qwen2 7B Instruct | SFT | High-quality subset selected from the 3M dataset |

Sources: [navigation.md:46-47]()

## Data Generation Process

The Qwen datasets in Magpie are generated through a two-stage process that leverages the capabilities of Qwen models to both generate diverse instructions and respond to them.

```mermaid
sequenceDiagram
    participant Config as "Model Configuration"
    participant InsGen as "Instruction Generation"
    participant ResGen as "Response Generation"
    participant Filter as "Data Filtering"
    participant Dataset as "Final Dataset"
    
    Config->>InsGen: Configure generation parameters
    Note over InsGen: Uses specified Qwen model<br>to generate diverse instructions
    InsGen->>ResGen: Pass generated instructions
    Note over ResGen: Same Qwen model produces<br>responses to instructions
    ResGen->>Filter: Raw instruction-response pairs
    Note over Filter: Apply quality filters<br>language detection, etc.
    Filter->>Dataset: Create final dataset
```

Sources: [scripts/magpie-qwen2.5-32b-coder.sh:30-68]()

### Generation Parameters

The generation process for Qwen datasets uses the following key parameters:

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| `total_prompts` | Number of prompts to generate | 1,000 - 3,000,000 |
| `ins_temp` | Temperature for instruction generation | 0.8 - 1.0 |
| `ins_topp` | Top-p sampling for instruction generation | 0.9 - 1.0 |
| `res_temp` | Temperature for response generation | 0.0 - 0.2 |
| `res_topp` | Top-p sampling for response generation | 0.9 - 1.0 |
| `tensor_parallel` | Degree of tensor parallelism for generation | 2 - 8 |

Sources: [scripts/magpie-qwen2.5-32b-coder.sh:1-13]()

## Dataset Characteristics

```mermaid
graph TD
    subgraph "Qwen Dataset Characteristics"
        multilingual["Multilingual Support"]
        specialization["Domain Specialization"]
        filtering["Quality Filtering"]
    
        multilingual --> chinese["Chinese Language Support"]
        multilingual --> english["English Language Support"]
        
        specialization --> coding["Coding Tasks<br>Qwen2.5 Coder"]
        specialization --> math["Mathematical Tasks<br>Qwen2.5 Math"]
        specialization --> general["General Knowledge<br>Qwen2/2.5 Pro/Air"]
        
        filtering --> quality["Quality Scores"]
        filtering --> difficulty["Difficulty Levels"]
        filtering --> safety["Safety Evaluation"]
    end
```

Sources: [navigation.md:33-47](), [navigation.md:77-88]()

### Key Features

1. **Multilingual Capabilities**: Unlike some other model datasets in Magpie, Qwen datasets offer strong multilingual support, with dedicated datasets for Chinese and English content.

2. **Domain Specialization**: The Qwen ecosystem includes specialized datasets for coding (via Qwen2.5 Coder) and mathematical problem-solving (via Qwen2.5 Math).

3. **Size Variations**: Following Magpie's "Pro" and "Air" series convention:
   - Pro series: Generated from larger 72B models
   - Air series: Generated from smaller 7B models

4. **Quality Control**: All filtered datasets undergo rigorous quality assessment to select high-quality samples from the raw generations.

## Usage Recommendations

### Choosing the Right Qwen Dataset

```mermaid
flowchart TD
    start["Choose Qwen Dataset"]
    
    start --> q1{"Need domain-specific<br>capabilities?"}
    q1 -->|"Yes, Coding"| coder["Use Qwen2.5-Coder-Pro-300K"]
    q1 -->|"Yes, Math"| math["Use Qwen2.5-Math-Pro-300K"]
    q1 -->|"No"| q2{"Language requirement?"}
    
    q2 -->|"Chinese"| chinese["Use Qwen2-Pro-200K-Chinese"]
    q2 -->|"English"| english["Use Qwen2-Pro-200K-English"]
    q2 -->|"Multilingual"| q3{"Model size constraint?"}
    
    q3 -->|"Small model"| air["Use Qwen2-Air-300K-Filtered"]
    q3 -->|"Large model"| q4{"Latest features needed?"}
    
    q4 -->|"Yes"| qwen25["Use Qwen2.5-Pro-300K-Filtered"]
    q4 -->|"No"| qwen2["Use Qwen2-Pro-300K-Filtered"]
```

Sources: [navigation.md:33-47](), [navigation.md:77-88]()

### Recommended Use Cases

| Dataset | Recommended Use Cases |
|---------|------------------------|
| Magpie-Qwen2.5-Pro-300K-Filtered | General fine-tuning of large models; latest Qwen capabilities |
| Magpie-Qwen2-Pro-300K-Filtered | General fine-tuning with slightly older Qwen2 foundation |
| Magpie-Qwen2-Pro-200K-Chinese | Models targeting Chinese language users |
| Magpie-Qwen2-Pro-200K-English | Models targeting English language users |
| Magpie-Qwen2-Air-300K-Filtered | Fine-tuning smaller, more efficient models |
| Magpie-Qwen2.5-Coder-Pro-300K | Models specialized for programming and software development |
| Magpie-Qwen2.5-Math-Pro-300K | Models focused on mathematical problem-solving capabilities |

Sources: [navigation.md:33-47](), [navigation.md:77-88]()

---

# Page: Other Model Datasets

# Other Model Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [navigation.md](navigation.md)
- [scripts/magpie-qwen2.5-32b-coder.sh](scripts/magpie-qwen2.5-32b-coder.sh)

</details>



This document provides detailed information about datasets generated using models other than Meta Llama and Qwen series models in the Magpie system. Specifically, it covers datasets created using Microsoft Phi-3, Google Gemma-2, and specialized domain-specific models. For information about Llama-based datasets, see [Llama Datasets](#5.1). For information about Qwen-based datasets, see [Qwen Datasets](#5.2).

## 1. Overview of Other Model Datasets

Magpie generates high-quality alignment datasets from various foundation models beyond Meta Llama and Qwen. These additional model families contribute to Magpie's ecosystem by providing diverse perspectives and capabilities, enabling more robust fine-tuning options for downstream applications.

```mermaid
flowchart TD
    subgraph "Magpie Other Model Ecosystem"
        direction TB
        subgraph "Microsoft Models"
            phi3["Phi-3 Medium Instruct"]
        end
        
        subgraph "Google Models"
            gemma2["Gemma-2-27b-it"]
        end
        
        subgraph "Specialized Domain Models"
            qwen25coder["Qwen2.5 Coder 32B"]
            qwen25math["Qwen2.5 Math 72B"]
        end
        
        subgraph "Dataset Types"
            rawDatasets["Raw Datasets (1M/534K)"]
            filteredDatasets["Filtered Datasets (300K/200K)"]
            domainDatasets["Domain-Specific Datasets (300K)"]
        end
        
        phi3 --> rawDatasets
        gemma2 --> rawDatasets
        
        rawDatasets --> filteredDatasets
        
        qwen25coder --> domainDatasets
        qwen25math --> domainDatasets
    end
```

Sources: [navigation.md:49-60]()

## 2. Microsoft Phi-3 Datasets

Microsoft's Phi-3 Medium Instruct model has been used to generate datasets in the Magpie ecosystem. These datasets follow the "Pro" series naming convention (derived from larger models) and offer both raw and filtered versions.

### 2.1 Available Phi-3 Datasets

| Dataset Name | Size | Type | Source Model | Description |
|--------------|------|------|-------------|-------------|
| Magpie-Phi3-Pro-1M | 1M | SFT | Phi-3 Medium Instruct | Raw conversations generated with Phi-3 Medium Instruct |
| Magpie-Phi3-Pro-300K-Filtered | 300K | SFT | Phi-3 Medium Instruct | High-quality conversations selected from the raw dataset through filtering |

### 2.2 Phi-3 Dataset Characteristics

Phi-3 Medium Instruct (128k context) is a 7-billion parameter model known for its strong instruction-following capabilities. The Magpie datasets generated from this model share several key characteristics:

- Strong instruction following with concise answers
- Balanced coverage across generalist knowledge domains
- Scale-efficient performance (high capability relative to parameter count)
- 128K context window throughout dataset examples

```mermaid
graph TD
    subgraph "Phi-3 Dataset Generation Process"
        direction TB
        ins["Instruction Generation"]
        res["Response Generation"]
        fil["Filtering & Processing"]
        
        ins --> res
        res --> fil
        fil --> dataset["Magpie-Phi3-Pro-300K-Filtered"]
    end
    
    subgraph "Phi-3 Model Configuration"
        phiConfig["Phi-3 Medium 128k Instruct"]
        insTemp["Instruction temp=1.0"]
        insTopp["Instruction top_p=1.0"]
        resTemp["Response temp=0.0"]
        resTopp["Response top_p=1.0"]
        
        phiConfig --> insTemp & insTopp & resTemp & resTopp
    end
    
    phiConfig --> ins
    insTemp & insTopp --> ins
    resTemp & resTopp --> res
```

Sources: [navigation.md:49-53]()

## 3. Google Gemma-2 Datasets

Google's Gemma-2 27B Instruct model has been used to create Pro series datasets in the Magpie ecosystem, offering both raw and filtered versions.

### 3.1 Available Gemma-2 Datasets

| Dataset Name | Size | Type | Source Model | Description |
|--------------|------|------|-------------|-------------|
| Magpie-Gemma2-Pro-534K | 534K | SFT | Gemma-2-27b-it | Conversations generated using Gemma-2-27b-it |
| Magpie-Gemma2-Pro-200K-Filtered | 200K | SFT | Gemma-2-27b-it | High-quality conversations selected through filtering |

### 3.2 Gemma-2 Dataset Characteristics

Gemma-2 27B Instruct is a mid-sized instruction-tuned model designed for responsible AI applications. The Magpie datasets generated from this model feature:

- Thorough, comprehensive responses to complex questions
- Strong capabilities in knowledge retrieval and explanation
- Balanced coverage of general knowledge domains
- Consistent instruction-following across diverse query types

```mermaid
graph TD
    subgraph "Gemma-2 Dataset Generation Process"
        direction TB
        ins["Instruction Generation"]
        res["Response Generation"]
        fil["Filtering & Processing"]
        
        ins --> res
        res --> fil
        fil --> dataset["Magpie-Gemma2-Pro-200K-Filtered"]
    end
    
    subgraph "Gemma-2 Model Configuration"
        gemmaConfig["Gemma-2-27b-it"]
        insTemp["Instruction temp=1.0"]
        insTopp["Instruction top_p=1.0"]
        resTemp["Response temp=0.0"]
        resTopp["Response top_p=1.0"]
        
        gemmaConfig --> insTemp & insTopp & resTemp & resTopp
    end
    
    gemmaConfig --> ins
    insTemp & insTopp --> ins
    resTemp & resTopp --> res
```

Sources: [navigation.md:55-59]()

## 4. Domain-Specific Datasets

Beyond general-purpose models, Magpie also supports specialized domain-specific datasets. These datasets are generated using models that excel in particular domains, such as coding and mathematics.

### 4.1 Coding Datasets

The Qwen2.5 Coder 32B Instruct model is used to generate coding-focused datasets:

| Dataset Name | Size | Type | Source Model | Description |
|--------------|------|------|-------------|-------------|
| Magpie-Qwen2.5-Coder-Pro-300K | 300K | SFT | Qwen2.5 Coder 32B Instruct | Raw conversations focused on coding and programming tasks |

The generation process for these coding datasets follows standard Magpie workflows but uses specialized model configuration parameters tailored for code-focused content.

```mermaid
flowchart TD
    subgraph "Coding Dataset Generation Process"
        coderConfig["Qwen2.5 Coder 32B Instruct"]
        genIns["gen_ins.py"]
        genRes["gen_res.py"]
        dataProc["Data Processing"]
        
        coderConfig --> genIns
        genIns --> genRes
        genRes --> dataProc
        dataProc --> coderDataset["Magpie-Qwen2.5-Coder-Pro-300K"]
    end
    
    subgraph "Code Integration"
        scriptFile["magpie-qwen2.5-32b-coder.sh"]
        configParams["Configuration Parameters<br>temp, top_p, batch_size"]
        
        scriptFile --> configParams
        configParams --> coderConfig
    end
```

Sources: [navigation.md:79-82](), [scripts/magpie-qwen2.5-32b-coder.sh:1-68]()

### 4.2 Mathematics Datasets

The Qwen2.5 Math 72B Instruct model is used to generate mathematics-focused datasets:

| Dataset Name | Size | Type | Source Model | Description |
|--------------|------|------|-------------|-------------|
| Magpie-Qwen2.5-Math-Pro-300K | 300K | SFT | Qwen2.5 Math 72B Instruct | Raw conversations focused on mathematical problems and solutions |

These datasets contain specialized mathematical content, including:
- Step-by-step problem solving
- Mathematical reasoning
- Formal proofs
- Mathematical concept explanations
- Statistics and data analysis

Sources: [navigation.md:84-88]()

## 5. Integration and Usage Recommendations

### 5.1 Dataset Selection Guide

When choosing between different model datasets in the Magpie ecosystem, consider the following factors:

| Model Origin | Strengths | Recommended Use Cases |
|--------------|-----------|------------------------|
| Phi-3 | Efficient performance, strong instruction following | Resource-constrained environments, applications requiring concise responses |
| Gemma-2 | Comprehensive responses, strong knowledge capabilities | Knowledge-intensive applications, educational contexts |
| Qwen2.5 Coder | Code generation, debugging, software engineering tasks | Developer assistants, programming education |
| Qwen2.5 Math | Mathematical reasoning, step-by-step solutions | Educational applications, scientific computing |

### 5.2 Dataset Integration Architecture

The diagram below illustrates how these various datasets integrate into the broader Magpie ecosystem:

```mermaid
graph TD
    subgraph "Magpie Dataset Ecosystem"
        direction TB
        
        subgraph "Model Families"
            llama["Llama 3/3.1/3.3"]
            qwen["Qwen2/2.5"]
            phi["Phi-3"]
            gemma["Gemma-2"]
            specialized["Domain-Specialized<br>Models"]
        end
        
        subgraph "Processing Pipeline"
            gen["Data Generation"]
            tag["Data Tagging"]
            filter["Filtering"]
            mt["Multi-turn Extension"]
            dpo["DPO Dataset Creation"]
        end
        
        subgraph "Unified Dataset Repository"
            proSeries["Pro Series Datasets"]
            airSeries["Air Series Datasets"]
            filteredSets["Filtered Datasets"]
            domainSets["Domain Datasets"]
        end
        
        llama & qwen & phi & gemma & specialized --> gen
        gen --> tag
        tag --> filter
        filter --> proSeries & airSeries & filteredSets & domainSets
        filter --> mt
        filter --> dpo
    end
```

Sources: [navigation.md:1-88]()

## 6. Comparison with Other Dataset Families

To provide context on how these "other model" datasets compare with the main dataset families in Magpie:

| Feature | Llama Datasets | Qwen Datasets | Phi-3 Datasets | Gemma-2 Datasets | Domain-Specific |
|---------|---------------|--------------|---------------|----------------|-----------------|
| Size Range | 300K-3M | 200K-3M | 300K-1M | 200K-534K | 300K |
| Model Parameter Size | 8B-70B | 7B-72B | 7B | 27B | 32B-72B |
| Multilingual Support | Limited | Strong | Limited | Moderate | Varies by domain |
| Raw Datasets | Yes | Yes | Yes | Yes | Yes |
| Filtered Versions | Yes | Yes | Yes | Yes | Varies |
| Multi-turn Support | Yes | Limited | No | No | No |
| DPO Datasets | Yes | Limited | No | No | No |

This comparison highlights the breadth of options available within the Magpie ecosystem, allowing users to select datasets that best match their specific requirements for model fine-tuning and alignment.

Sources: [navigation.md:1-88]()

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This guide provides comprehensive instructions for using Magpie to generate high-quality alignment data for language models. It covers the complete workflow from installation to data generation, processing, filtering, and preparation for fine-tuning. For information about available datasets, see [Available Datasets](#5).

## Overall Workflow

**Magpie Data Generation Pipeline**
```mermaid
flowchart TD
    A["Configuration Setup"] --> B["Instruction Generation"]
    B -->|"gen_ins.py"| C["Response Generation"]
    C -->|"gen_res.py"| D["Raw Dataset"]
    D --> E1["Data Tagging"]
    D --> E2["Multi-turn Extension"]
    E1 -->|"unitag.py"| F["Tagged Dataset"]
    E2 -->|"magpie-multi-turn.sh"| G["Multi-turn Dataset"]
    F --> H["Data Concatenation"]
    G --> H
    H -->|"data_concatenation.ipynb"| I["Combined Dataset"]
    I --> J["Duplicate Removal"]
    J -->|"gen_dis.py"| K["Deduplicated Dataset"]
    K --> L["Custom Filtering"]
    L -->|"data_filter.ipynb"| M["Final SFT Dataset"]
    M --> N["Fine-tuning"]
    M --> O["Preference Data Generation"]
    O -->|"gen_po_multi_res.py"| P["DPO Dataset"]
```

Sources: [README.md:100-148]()

## Prerequisites

Before using Magpie, ensure you have:

1. A CUDA-compatible GPU (RTX 4090 or better recommended for 8B models, A100s for larger models)
2. Hugging Face account with access to the desired models (Llama-3, Qwen2, Phi-3, etc.)
3. Python 3.10 or later

## Installation

1. Clone the repository and set up the environment:

```bash
git clone https://github.com/magpie-align/magpie.git
cd magpie
conda create -n magpie python=3.10 -y
conda activate magpie
pip install -r requirements.txt
```

2. Login to Hugging Face to access licensed models:

```bash
huggingface-cli login
# Enter your HF token when prompted
```

Sources: [README.md:71-90]()

## Core Components

**Magpie System Architecture**
```mermaid
graph LR
    subgraph "Shell Scripts"
        magpie["magpie.sh"]
        mturn["magpie-multi-turn.sh"]
        unitagsh["unitag.sh"]
        posh["magpie_example_po.sh"]
    end
    
    subgraph "Python Core"
        gins["gen_ins.py"]
        gres["gen_res.py"]
        gdis["gen_dis.py"]
        unitag["unitag.py"]
        strutils["str_utils.py"]
        gpo["gen_po_multi_res.py"]
        gpor["gen_po_rewards.py"]
    end
    
    subgraph "Notebooks"
        concat["data_concatenation.ipynb"]
        filter["data_filter.ipynb"]
        poproc["process_po.ipynb"]
        demo["demo.ipynb"]
    end
    
    magpie --> gins
    magpie --> gres
    mturn --> gins
    mturn --> gres
    unitagsh --> unitag
    posh --> gpo
    posh --> gpor
    
    gins <--> strutils
    gres <--> strutils
    gdis <--> strutils
```

Sources: [README.md:71-150]()

## Basic Usage

### Quick Start with Jupyter Notebook

For a quick introduction, Magpie provides a demo notebook that demonstrates the core functionality:

```bash
# Open the demo notebook
jupyter notebook demo.ipynb
```

Alternatively, you can run the demo in Google Colab using the badge in the README.

Sources: [README.md:91-98]()

### Batched SFT Data Generation

This is the main workflow for generating instruction-response pairs for supervised fine-tuning:

1. Navigate to the scripts directory:
   ```bash
   cd scripts
   ```

2. Run the data generation script:
   ```bash
   bash magpie.sh
   ```

This will generate both instructions and responses in the data folder. The default script uses Llama-3-8B-Instruct, but Magpie provides scripts for other models in the `scripts` directory.

**Model-Specific Scripts:**

| Model Family | Script Examples |
|--------------|-----------------|
| Llama 3.3    | [magpie-llama3.3-70b.sh]() |
| Llama 3.1    | [magpie-llama3.1-8b.sh](), [magpie-llama3.1-70b.sh]() |
| Llama 3      | [magpie-llama3-8b.sh](), [magpie-llama3-70b.sh]() |
| Qwen2.5      | [magpie-qwen2.5-3b.sh]() through [magpie-qwen2.5-72b.sh]() |
| Qwen2        | [magpie-qwen2-7b.sh](), [magpie-qwen2-72b.sh]() |
| Phi 3        | [magpie-phi3mini.sh](), [magpie-phi3small.sh](), [magpie-phi3medium.sh]() |
| Gemma-2      | [magpie-gemma2-9b.sh](), [magpie-gemma2-27b.sh]() |

Sources: [README.md:100-108]()

## Data Processing Pipeline

### Extending to Multi-turn Conversations (Optional)

After generating basic instruction-response pairs, you can extend them to multi-turn conversations:

```bash
bash magpie-multi-turn.sh path/to/your_ins_res.json
```

Where `your_ins_res.json` is the single-turn instruction-response pairs generated previously.

Sources: [README.md:110-115]()

### Data Tagging

Tagging adds metadata to your instruction-response pairs, including quality, difficulty, task category, safety information, reward potential, and language:

1. To tag all attributes:
   ```bash
   cd scripts
   bash unitag.sh path/to/your_ins_res.json all
   ```

2. To tag specific attributes (e.g., safety) on a specific device:
   ```bash
   bash unitag.sh path/to/your_ins_res.json safety 0
   ```

**Tagging Process Diagram**
```mermaid
flowchart LR
    A["Raw Dataset"] --> B["unitag.sh"]
    B --> C["unitag.py"]
    
    C --> D1["Quality Rating"]
    C --> D2["Difficulty Level"]
    C --> D3["Task Category"]
    C --> D4["Safety Evaluation"]
    C --> D5["Reward Scoring"]
    C --> D6["Language Detection"]
    
    D1 & D2 & D3 & D4 & D5 & D6 --> E["Tagged Dataset"]
```

Sources: [README.md:118-128]()

### Data Concatenation and Format Conversion

If you've generated multiple datasets with different configurations, you can combine them:

1. Use the provided notebook `data_sft/data_concatenation.ipynb` to:
   - Combine multiple dataset files
   - Convert to ShareGPT format (compatible with Axolotl for fine-tuning)

Sources: [README.md:129-131]()

### Removing Duplicates

To detect and remove redundant examples:

```bash
cd exp
python gen_dis.py --input_file path/to/your_sharegpt.jsonl
```

This script builds a FAISS index to calculate minimum distances between instructions and identifies duplicates.

Sources: [README.md:132-139]()

### Custom Filtering

Apply filtering based on quality scores, difficulty, task categories, or other metadata:

1. Use the notebook `data_sft/data_filter.ipynb` to design and apply custom filters
2. Adjust filtering parameters based on your specific requirements

**Filtering Pipeline**
```mermaid
flowchart TD
    A["Tagged Dataset"] --> B["FAISS Index"]
    B --> C["Distance Calculation"]
    C --> D["Deduplicated Dataset"]
    D --> E["Quality Filter"]
    E --> F["Task Filter"]
    F --> G["Difficulty Filter"]
    G --> H["Safety Filter"]
    H --> I["Final Filtered Dataset"]
```

Sources: [README.md:140-142]()

## Preference Optimization Data Generation

To generate data for Direct Preference Optimization (DPO) fine-tuning:

1. Prepare filtered instructions (see example at `data_po/example_instructions.jsonl`)
2. Generate multiple responses and compute rewards:
   ```bash
   cd scripts
   bash magpie_example_po.sh
   ```
3. Process the data and prepare it for upload using `data_po/process_po.ipynb`

This process creates preference pairs (chosen vs. rejected responses) that can be used for DPO training.

Sources: [README.md:143-148]()

## Using the Generated Data

### Fine-tuning Models

Refer to the recipes directory for fine-tuning instructions:

1. Navigate to `recipes/` for model-specific fine-tuning recipes
2. Follow the instructions provided there for SFT and DPO fine-tuning

**Data Flow for Model Training**
```mermaid
flowchart LR
    A["Filtered SFT Dataset"] --> B1["SFT Training"]
    A --> B2["PO Data Generation"]
    B2 --> C["DPO Dataset"]
    C --> D["DPO Training"]
    
    B1 --> E["Base SFT Model"]
    E --> D
    D --> F["Final Aligned Model"]
```

Sources: [README.md:149-150]()

## Advanced Usage

### Memory Considerations

- For 8B models: 24GB VRAM (RTX 4090) is sufficient
- For larger models (>8B): Consider using multiple A100 GPUs
- For limited GPU memory: Implement quantization using vLLM's FP8 implementation

### Model-Specific Considerations

Some models require special handling:

- Llama 3.1: Apply a logits processor to suppress markdown
- Gemma-2: Apply a filter before generating responses

See the [model support table in README](README.md:37-56) for detailed information on which models work well with Magpie.

Sources: [README.md:52-56]()

This Usage Guide provides a comprehensive overview of the Magpie system's functionality and workflow. By following these instructions, you can generate high-quality alignment data for various language models and prepare it for fine-tuning.

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This page provides step-by-step instructions for installing Magpie, a system for generating high-quality alignment data by prompting aligned Large Language Models (LLMs) with their pre-query templates. The guide covers environment setup, dependency installation, and model access configuration.

For information on using Magpie after installation, see [Running Generation Scripts](#6.2).

## System Requirements

Before installing Magpie, ensure your system meets these hardware and software requirements:

| Requirement | Specification |
|-------------|---------------|
| Operating System | Linux (recommended), macOS, or Windows with WSL |
| Python | Version 3.10 |
| GPU | RTX 4090 with 24GB VRAM for 8B models; 4× A100 GPUs recommended for larger models |
| Storage | Minimum 10GB free space |
| Hugging Face | Account with access to required LLM models |

Sources: [README.md:106-108]()

## Installation Process

The following diagram illustrates the complete installation workflow:

```mermaid
flowchart TD
    A["git clone magpie-align/magpie"] --> B["cd magpie"]
    B --> C["conda create -n magpie python=3.10"]
    C --> D["conda activate magpie"]
    D --> E["pip install -r requirements.txt"]
    E --> F["huggingface-cli login"]
    
    classDef step stroke:#333,stroke-width:1px
    
    A:::step
    B:::step
    C:::step
    D:::step
    E:::step
    F:::step
```

### Step-by-Step Instructions

1. **Clone the repository**:
   ```bash
   git clone https://github.com/magpie-align/magpie.git
   cd magpie
   ```

2. **Create and activate conda environment**:
   ```bash
   conda create -n magpie python=3.10 -y
   conda activate magpie
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure model access**:
   - Apply for access to models (e.g., Llama-3) at [Hugging Face](https://huggingface.co/meta-llama/Meta-Llama-3-8B-Instruct)
   - Login via terminal:
     ```bash
     huggingface-cli login
     ```
   - Enter your Hugging Face token (begins with "hf_")

Sources: [README.md:72-89]()

## Key Dependencies

The following diagram shows the primary dependencies installed and their relationships:

```mermaid
graph TD
    RequirementsTxt["requirements.txt"] --> VLLM["vllm v0.6.5"]
    RequirementsTxt --> Transformers["transformers"]
    RequirementsTxt --> SentenceTransformers["sentence-transformers"]
    RequirementsTxt --> TRL["trl"]
    RequirementsTxt --> PEFT["peft"]
    RequirementsTxt --> Datasets["datasets"]
    RequirementsTxt --> FAISS["faiss-gpu"]
    RequirementsTxt --> Lingua["lingua-language-detector"]
    RequirementsTxt --> FastChat["FastChat (GitHub)"]
    
    SentenceTransformers --> Transformers
    
    classDef dep stroke:#333,stroke-width:1px
    
    RequirementsTxt:::dep
    VLLM:::dep
    Transformers:::dep
    SentenceTransformers:::dep
    TRL:::dep
    PEFT:::dep
    Datasets:::dep
    FAISS:::dep
    Lingua:::dep
    FastChat:::dep
```

The dependencies are organized into several categories:

| Category | Key Packages |
|----------|-------------|
| LLM Infrastructure | vllm (0.6.5), transformers, sentence-transformers, sentencepiece |
| Training & Fine-tuning | trl, peft, datasets, accelerate, bitsandbytes |
| Cloud API & Chat | FastChat, openai, google-generativeai, anthropic |
| Utilities | faiss-gpu, lingua-language-detector, ray |
| Visualization | matplotlib, wandb |

Sources: [requirements.txt:1-35]()

## Installed Components

After installation, Magpie's file structure includes these key components:

```mermaid
graph TD
    subgraph "Shell Scripts"
        MagpieSh["scripts/magpie.sh"]
        MultiTurnSh["scripts/magpie-multi-turn.sh"]
        UnitagSh["scripts/unitag.sh"]
        ModelScripts["scripts/magpie-*.sh"]
    end
    
    subgraph "Python Modules"
        GenInsPy["exp/gen_ins.py"]
        GenResPy["exp/gen_res.py"]
        GenDisPy["exp/gen_dis.py"]
        UnitagPy["exp/unitag.py"]
        StrUtilsPy["exp/str_utils.py"]
    end
    
    subgraph "Notebooks"
        DemoPy["demo.ipynb"]
        DataConcatPy["data_sft/data_concatenation.ipynb"]
        DataFilterPy["data_sft/data_filter.ipynb"]
        ProcessPoPy["data_po/process_po.ipynb"]
    end
    
    MagpieSh --> GenInsPy
    MagpieSh --> GenResPy
    MultiTurnSh --> GenResPy
    UnitagSh --> UnitagPy
    ModelScripts --> GenInsPy
    ModelScripts --> GenResPy
    
    GenInsPy --> StrUtilsPy
    GenResPy --> StrUtilsPy
    
    classDef file stroke:#333,stroke-width:1px
    
    MagpieSh:::file
    MultiTurnSh:::file
    UnitagSh:::file
    ModelScripts:::file
    GenInsPy:::file
    GenResPy:::file
    GenDisPy:::file
    UnitagPy:::file
    StrUtilsPy:::file
    DemoPy:::file
    DataConcatPy:::file
    DataFilterPy:::file
    ProcessPoPy:::file
```

Sources: [README.md:100-148]()

## Verification

To verify your installation:

1. Run the demo notebook:
   ```bash
   jupyter notebook demo.ipynb
   ```

2. Alternatively, open it in Google Colab using the badge in the README.

3. For a quick test of the generation pipeline, run:
   ```bash
   cd scripts
   bash magpie.sh
   ```

Sources: [README.md:92-106]()

## Supported Models

Magpie has been tested with the following models:

| Model Family | Script Example | Status |
|--------------|----------------|--------|
| Llama 3.3    | scripts/magpie-llama3.3-70b.sh | ✅ Works great |
| Llama 3.1    | scripts/magpie-llama3.1-70b.sh | ✅ Works great* |
| Llama 3      | scripts/magpie-llama3-70b.sh | ✅ Works great |
| Qwen2.5      | scripts/magpie-qwen2.5-72b.sh | ✅ Works great |
| Qwen2        | scripts/magpie-qwen2-72b.sh | ✅ Works great |
| Phi 3        | scripts/magpie-phi3medium.sh | ✅ Works great |
| Gemma-2      | scripts/magpie-gemma2-27b.sh | ✅ Works great** |

\* Requires a logits processor to suppress markdown  
\** Requires a filter before generating responses

Sources: [README.md:33-56]()

For detailed usage instructions after installation, refer to [Running Generation Scripts](#6.2).

---

# Page: Running Generation Scripts

# Running Generation Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [scripts/magpie-vicuna-7b.sh](scripts/magpie-vicuna-7b.sh)

</details>



## Purpose and Scope

This documentation provides a comprehensive guide to running the generation scripts in the Magpie repository. These scripts are used to generate instruction-response pairs and other alignment data for fine-tuning large language models. This guide assumes you have already completed the [Installation](#6.1) process and are ready to generate data.

For domain-specific generation instructions (e.g., math, code, reasoning), see [Domain-Specific Generation](#6.3).

## Generation Script Architecture

The Magpie generation system is built around a set of shell scripts that orchestrate the execution of Python modules for data generation. Understanding this architecture is essential before running the scripts.

```mermaid
flowchart TD
    subgraph "Execution Scripts"
        magpie["magpie.sh"]
        modelScripts["Model-Specific Scripts<br>(e.g., magpie-llama3-70b.sh)"]
        multiTurn["magpie-multi-turn.sh"]
        unitag["unitag.sh"]
        po["magpie_example_po.sh"]
    end
    
    subgraph "Core Python Modules"
        genIns["gen_ins.py"]
        genRes["gen_res.py"]
        genMulti["gen_multi_turn.py"]
        unitagPy["unitag.py"]
        genPoMultiRes["gen_po_multi_res.py"]
        genPoRewards["gen_po_rewards.py"]
    end
    
    subgraph "Data Flow"
        instructions["Instructions JSON"]
        insResData["Instruction-Response JSON"]
        multiTurnData["Multi-turn Conversations"]
        taggedData["Tagged Dataset"]
        poData["Preference Optimization Data"]
    end
    
    magpie --> genIns
    magpie --> genRes
    modelScripts --> genIns
    modelScripts --> genRes
    
    genIns --> instructions
    instructions --> genRes
    genRes --> insResData
    
    insResData --> multiTurn
    multiTurn --> genMulti
    genMulti --> multiTurnData
    
    insResData --> unitag
    unitag --> unitagPy
    unitagPy --> taggedData
    
    insResData --> po
    po --> genPoMultiRes
    po --> genPoRewards
    genPoMultiRes --> poData
    genPoRewards --> poData
```

Sources: [scripts/magpie-vicuna-7b.sh](), [README.md:100-115]()

## Running the Main Generation Script

The main generation script `magpie.sh` runs the entire pipeline to generate instruction-response pairs. It is located in the `scripts` directory.

### Basic Usage

```bash
cd scripts
bash magpie.sh
```

This will run the default configuration using Llama-3-8B-Instruct model. The script will automatically:
1. Generate instructions using `gen_ins.py`
2. Generate responses to those instructions using `gen_res.py`
3. Save the outputs in the `data` directory

Sources: [README.md:100-107]()

### Script Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant Script as "magpie.sh"
    participant InsGen as "gen_ins.py"
    participant ResGen as "gen_res.py"
    participant FS as "File System"
    
    User->>Script: Execute magpie.sh
    Script->>Script: Set parameters & create job directory
    Script->>InsGen: Run instruction generation
    InsGen->>FS: Save instructions JSON
    Script->>ResGen: Run response generation
    ResGen->>FS: Fetch instructions
    ResGen->>FS: Save instruction-response pairs
    Script->>User: Display completion message
```

Sources: [scripts/magpie-vicuna-7b.sh:1-68]()

### Configuration Parameters

When running model-specific scripts, you can customize various parameters:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `model_path` | Path to the model | Model-specific |
| `total_prompts` | Number of prompts to generate | 1000 |
| `ins_topp` | Top-p value for instruction generation | 1 |
| `ins_temp` | Temperature for instruction generation | 1 |
| `res_topp` | Top-p value for response generation | 1 |
| `res_temp` | Temperature for response generation | 0 |
| `device` | GPU device ID | "0" |
| `tensor_parallel` | Number of GPUs for tensor parallelism | 1 |

Example usage with custom parameters:

```bash
cd scripts
bash magpie-llama3-8b.sh 2000 0.9 1.0 0.9 0.7
```

This would generate 2000 instructions with instruction top-p=0.9, temperature=1.0, and response top-p=0.9, temperature=0.7.

Sources: [scripts/magpie-vicuna-7b.sh:1-9]()

## Model-Specific Generation Scripts

Magpie includes scripts for generating data from various language models. These scripts are named according to the target model, such as `magpie-llama3-8b.sh` or `magpie-qwen2-72b.sh`.

### Available Model Scripts

The following model families have dedicated scripts:

| Model Family | Available Scripts | Required GPUs |
|--------------|-------------------|--------------|
| Llama 3.3 | magpie-llama3.3-70b.sh | 4×A100 |
| Llama 3.1 | magpie-llama3.1-8b.sh, magpie-llama3.1-70b.sh | 1×RTX 4090 (8B), 4×A100 (70B) |
| Llama 3 | magpie-llama3-8b.sh, magpie-llama3-70b.sh | 1×RTX 4090 (8B), 4×A100 (70B) |
| Qwen2.5 | magpie-qwen2.5-3b.sh, magpie-qwen2.5-7b.sh, etc. | Varies by model size |
| Qwen2 | magpie-qwen2-7b.sh, magpie-qwen2-72b.sh | 1×RTX 4090 (7B), 4×A100 (72B) |
| Phi 3 | magpie-phi3mini.sh, magpie-phi3small.sh, magpie-phi3medium.sh | Varies by model size |
| Gemma-2 | magpie-gemma2-9b.sh, magpie-gemma2-27b.sh | 1×RTX 4090 (9B), 4×A100 (27B) |
| Others | Scripts for Vicuna, Mistral, Yi, DeepSeek Coder, etc. | Varies by model |

To run a specific model script:

```bash
cd scripts
bash <model-script-name>.sh [parameters]
```

For example:

```bash
bash magpie-llama3-8b.sh
```

Sources: [README.md:36-56]()

### Model Support Status

Not all models work equally well with Magpie. The repository classifies model support into three categories:

1. ✅ - Works great (may require minor adjustments)
2. ⭕️ - Works but may need additional processing or filtering
3. ❌ - Does not work
4. ❓ - Untested

For the most current support status, refer to the README documentation.

Sources: [README.md:53-56]()

## Advanced Data Generation Options

### Multi-turn Conversation Generation

After generating single-turn instruction-response pairs, you can extend them to multi-turn conversations:

```bash
cd scripts
bash magpie-multi-turn.sh <path-to-ins-res.json>
```

Replace `<path-to-ins-res.json>` with the path to your generated instruction-response pairs file.

Sources: [README.md:110-114]()

### Dataset Tagging and Filtering

Generated datasets should be tagged and filtered for quality:

```mermaid
flowchart LR
    insRes["Instruction-Response<br>JSON"]
    
    subgraph "Tagging Process"
        unitag["unitag.sh"]
        quality["Quality Tags"]
        difficulty["Difficulty Tags"]
        task["Task Category Tags"]
        safety["Safety Tags"]
        reward["Reward Tags"]
        language["Language Tags"]
    end
    
    subgraph "Filtering Process"
        concat["Data Concatenation"]
        distance["Distance Calculation<br>(gen_dis.py)"]
        filter["Custom Filtering"]
        final["Final Filtered Dataset"]
    end
    
    insRes --> unitag
    
    unitag --> quality
    unitag --> difficulty
    unitag --> task
    unitag --> safety
    unitag --> reward
    unitag --> language
    
    quality & difficulty & task & safety & reward & language --> concat
    concat --> distance
    distance --> filter
    filter --> final
```

1. **Tagging**: Run the tagging script to add metadata to your dataset:

```bash
cd scripts
bash unitag.sh <path-to-ins-res.json> all
```

To tag only specific attributes (e.g., safety) on a specific device:

```bash
bash unitag.sh <path-to-ins-res.json> safety 0
```

2. **Data Concatenation**: Use the notebook at `data_sft/data_concatenation.ipynb` to combine datasets and convert them to ShareGPT format.

3. **Removing Repetition**: Calculate minimum neighbor distance to identify repetitions:

```bash
cd exp
python gen_dis.py --input_file <path-to-sharegpt.jsonl>
```

4. **Custom Filtering**: Use the notebook at `data_sft/data_filter.ipynb` to apply custom filters based on your requirements.

Sources: [README.md:118-142]()

### Preference Optimization Data Generation

To generate preference data for direct preference optimization (DPO):

1. Prepare filtered instructions (see example at `data_po/example_instructions.jsonl`).
2. Use the script at `scripts/magpie_example_po.sh` to generate multiple responses and compute rewards.
3. Process the data using the notebook at `data_po/process_po.ipynb`.

```mermaid
flowchart TD
    instructions["Filtered Instructions"]
    poScript["magpie_example_po.sh"]
    multiRes["Multiple Responses<br>per Instruction"]
    rewards["Response Rewards"]
    processed["Processed DPO Data"]
    
    instructions --> poScript
    poScript --> multiRes
    poScript --> rewards
    multiRes & rewards --> processed
```

Sources: [README.md:144-148]()

## Troubleshooting and Best Practices

### Memory Requirements

Different models require different amounts of GPU memory:

- Small models (3B-8B): Usually run on a single consumer GPU (RTX 4090 24GB)
- Medium models (9B-32B): May require multiple GPUs or memory optimization techniques
- Large models (>32B): Typically require 4×A100 GPUs or equivalent

If you encounter out-of-memory errors:
1. Consider implementing quantization (using vLLM's FP8 or other techniques)
2. Reduce batch size
3. Use tensor parallelism across multiple GPUs

Sources: [README.md:106-108]()

### Checkpointing and Recovery

The generation scripts create timestamped directories for each run, making it easy to track and recover from failures. Output files and logs are stored in the `data/<job_name>` directory.

### Performance Optimization

To optimize performance:
1. Adjust batch sizes based on available GPU memory
2. Use tensor parallelism for large models
3. Set appropriate values for `gpu_memory_utilization` (default is 0.95)

Sources: [scripts/magpie-vicuna-7b.sh:10-13]()

## Summary

This document has covered the essentials of running Magpie's generation scripts for creating instruction-response pairs and other alignment data. Starting with the basic usage of `magpie.sh` and moving to model-specific scripts, multi-turn conversation generation, data tagging, filtering, and preference optimization data generation.

For specific domain-focused generation, please refer to [Domain-Specific Generation](#6.3).