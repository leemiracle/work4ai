<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/LLaVA-UHD · page 3 VLMEvalKit Framework · fetched 2026-11-22 -->

# VLMEvalKit Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VLMEvalKit/README.md](VLMEvalKit/README.md)

</details>



VLMEvalKit is an open-source evaluation toolkit for Large Vision-Language Models (LVLMs/VLMs) that enables standardized, reproducible evaluation across 60+ benchmarks and 80+ models. The framework provides a unified interface for VLM evaluation through generation-based testing, supporting both exact matching and LLM-based answer extraction. As part of the LLaVA-UHD repository, VLMEvalKit serves as the evaluation infrastructure for assessing LLaVA-UHD v2's performance, though it functions as an independent, general-purpose evaluation system.

For detailed information about:
- Setting up and running evaluations, see [Getting Started](#3.1)
- Internal architecture and design patterns, see [Architecture and Design](#3.2)
- Integrating custom models, see [Integrating New VLMs](#3.5.2)
- Implementing custom benchmarks, see [Implementing Custom Benchmarks](#3.5.1)
- Information about the LLaVA-UHD v2 model being evaluated, see [LLaVA-UHD v2 System](#2)

## Overview

VLMEvalKit addresses a critical challenge in multimodal AI research: the complexity of evaluating vision-language models across diverse benchmarks. Rather than requiring researchers to navigate multiple repositories with different data formats and evaluation protocols, VLMEvalKit provides a centralized, one-command evaluation system.

### Design Philosophy

The framework is built on two core principles [VLMEvalKit/README.md:175-184]():

1. **Easy reproduction**: Provide an easy-to-use toolkit that makes evaluation results reproducible for researchers and developers
2. **Minimal integration overhead**: VLM developers only need to implement a single `generate_inner()` function; all other tasks (data downloading, preprocessing, inference, metric calculation) are automated

The system explicitly uses generation-based evaluation for all models, with optional LLM-based answer extraction, ensuring consistency across different model architectures [VLMEvalKit/README.md:24]().

### Key Capabilities

| Capability | Description |
|------------|-------------|
| **Model Support** | 80+ models including API-based (GPT-4V, Gemini, Claude) and open-source (LLaVA, InternVL, Qwen-VL) |
| **Benchmark Coverage** | 60+ benchmarks for image understanding, 4+ for video understanding |
| **Task Types** | MCQ, VQA, Yes/No, Caption, Multi-turn, Multi-image inputs |
| **Evaluation Methods** | Exact matching for structured tasks, LLM-based extraction for open-ended responses |
| **Integration** | Single-function interface, centralized model registry |
| **Output** | Results published to OpenVLM Leaderboard and HuggingFace Records |

Sources: [VLMEvalKit/README.md:1-89]()

## System Architecture

The following diagram illustrates VLMEvalKit's high-level architecture, showing how the main components interact during the evaluation process:

**VLMEvalKit High-Level Architecture**

```mermaid
graph TB
    subgraph "Entry Points"
        RUNPY["run.py<br/>Main evaluation script"]
    end
    
    subgraph "Model Layer"
        CONFIG["vlmeval/config.py<br/>supported_VLM registry"]
        API_MODELS["API Models<br/>GPT-4V, Gemini, Claude<br/>vlmeval/vlm/"]
        LOCAL_MODELS["PyTorch Models<br/>LLaVA, InternVL, Qwen<br/>vlmeval/vlm/"]
        INTERFACE["generate_inner()<br/>Unified inference interface"]
    end
    
    subgraph "Dataset Layer"
        DATASET_UTILS["vlmeval/dataset/<br/>Dataset implementations"]
        BUILD_PROMPT["build_prompt()<br/>Format inputs"]
        LOAD_DATA["load_dataset()<br/>Data loader"]
    end
    
    subgraph "Evaluation Engine"
        INFERENCE["Inference Loop<br/>Call generate_inner()"]
        EXTRACT["Answer Extraction<br/>vlmeval/smp/vlm.py"]
        EXACT["Exact Matching<br/>Pattern matching"]
        LLM_JUDGE["LLM-based Judge<br/>GPT/Claude extraction"]
    end
    
    subgraph "Metrics & Output"
        EVALUATE["evaluate()<br/>Metric calculation"]
        RESULTS["Results Output<br/>.csv, .xlsx files"]
        LEADERBOARD["OpenVLM Leaderboard<br/>Published metrics"]
    end
    
    RUNPY --> CONFIG
    CONFIG --> API_MODELS
    CONFIG --> LOCAL_MODELS
    API_MODELS --> INTERFACE
    LOCAL_MODELS --> INTERFACE
    
    RUNPY --> DATASET_UTILS
    DATASET_UTILS --> BUILD_PROMPT
    DATASET_UTILS --> LOAD_DATA
    
    BUILD_PROMPT --> INFERENCE
    INTERFACE --> INFERENCE
    LOAD_DATA --> INFERENCE
    
    INFERENCE --> EXTRACT
    EXTRACT --> EXACT
    EXTRACT --> LLM_JUDGE
    
    EXACT --> EVALUATE
    LLM_JUDGE --> EVALUATE
    
    DATASET_UTILS --> EVALUATE
    EVALUATE --> RESULTS
    RESULTS --> LEADERBOARD
```

Sources: [VLMEvalKit/README.md:24-89](), [VLMEvalKit/README.md:156-162]()

## Core Components

### Model Registry Pattern

VLMEvalKit uses a centralized registry pattern to manage supported models. The `supported_VLM` dictionary in [vlmeval/config.py]() maps model identifiers to their implementation classes:

```python
# Example usage from README
from vlmeval.config import supported_VLM
model = supported_VLM['idefics_9b_instruct']()
ret = model.generate(['assets/apple.jpg', 'What is in this image?'])
```

This design enables:
- **Dynamic model loading**: Models are instantiated on-demand by name
- **Version management**: Different model versions are registered as separate entries
- **Easy extension**: New models are added by implementing the interface and registering in the dictionary

Sources: [VLMEvalKit/README.md:144-154]()

### Unified Model Interface

All VLMs, whether API-based or locally hosted, implement a common interface centered on the `generate_inner()` function. This abstraction handles the complexity of different model architectures, input formats, and inference methods:

**Model Interface Pattern**

```mermaid
graph LR
    subgraph "API Models"
        GPT4V["GPT-4V"]
        GEMINI["Gemini"]
        CLAUDE["Claude"]
    end
    
    subgraph "PyTorch Models"
        LLAVA["LLaVA"]
        INTERNVL["InternVL"]
        QWEN["Qwen-VL"]
    end
    
    subgraph "Unified Interface"
        GEN_INNER["generate_inner()<br/>Args: message, dataset<br/>Returns: prediction"]
        OPTIONAL["Optional:<br/>use_custom_prompt()<br/>chat_inner()"]
    end
    
    GPT4V --> GEN_INNER
    GEMINI --> GEN_INNER
    CLAUDE --> GEN_INNER
    LLAVA --> GEN_INNER
    INTERNVL --> GEN_INNER
    QWEN --> GEN_INNER
    
    GEN_INNER --> OPTIONAL
```

The interface allows models to:
- Accept single or multiple images as input [VLMEvalKit/README.md:148-153]()
- Support video inputs for capable models [VLMEvalKit/README.md:92-97]()
- Handle multi-turn conversations
- Apply custom prompt templates through `use_custom_prompt()` [VLMEvalKit/README.md:178-184]()

Sources: [VLMEvalKit/README.md:144-154](), [VLMEvalKit/README.md:178-184]()

### Dataset Management

VLMEvalKit organizes benchmarks in the `vlmeval/dataset/` directory. Each benchmark implements two key methods:

1. **`build_prompt(line)`**: Formats raw data into model inputs
2. **`evaluate(eval_file, **kwargs)`**: Calculates metrics from predictions

Supported dataset categories [VLMEvalKit/README.md:51-89]():

| Category | Task Types | Example Benchmarks |
|----------|------------|-------------------|
| **Multi-Choice** | MCQ | MMBench, MMStar, MMMU, AI2D |
| **Yes/No** | Binary classification | MME, HallusionBench, POPE |
| **VQA** | Open-ended QA | MM-Vet, TextVQA, DocVQA, ChartQA |
| **Caption** | Image description | COCO Caption |
| **Multi-Image** | MTI tasks | Core-MM, BLINK, MMT-Bench |
| **Multi-Turn** | Conversation | MMDU, MMT-Bench |
| **Video** | Temporal understanding | MMBench-Video, Video-MME |

The system uses special markers in dataset names [VLMEvalKit/README.md:54]():
- `MCQ`: Multi-choice question
- `Y/N`: Yes-or-No questions
- `MTT`: Multi-turn conversations
- `MTI`: Multi-image inputs

Sources: [VLMEvalKit/README.md:51-89]()

## Evaluation Pipeline

The following sequence diagram shows how VLMEvalKit processes an evaluation request from start to finish:

**Evaluation Execution Flow**

```mermaid
sequenceDiagram
    participant USER as "User/Script"
    participant RUN as "run.py"
    participant CONFIG as "vlmeval/config.py"
    participant DATASET as "Dataset Class"
    participant MODEL as "VLM Instance"
    participant EXTRACT as "Answer Extractor"
    participant EVAL as "evaluate()"
    participant OUTPUT as "Results"
    
    USER->>RUN: "python run.py --model llava --data MMBench"
    RUN->>CONFIG: "Load supported_VLM['llava']"
    CONFIG-->>RUN: "Return model class"
    RUN->>MODEL: "Instantiate model()"
    
    RUN->>DATASET: "Load benchmark data"
    DATASET-->>RUN: "Return test samples"
    
    loop For each sample
        RUN->>DATASET: "build_prompt(sample)"
        DATASET-->>RUN: "Formatted prompt"
        RUN->>MODEL: "generate_inner(prompt)"
        MODEL-->>RUN: "Raw prediction"
        RUN->>EXTRACT: "Extract answer"
        alt Exact Matching
            EXTRACT->>EXTRACT: "Pattern match: A/B/C/D/Yes/No"
        else LLM-based Judge
            EXTRACT->>EXTRACT: "Call judge LLM (GPT/Claude)"
        end
        EXTRACT-->>RUN: "Extracted answer"
    end
    
    RUN->>EVAL: "evaluate(predictions)"
    EVAL->>EVAL: "Calculate metrics"
    EVAL-->>OUTPUT: "Write .csv/.xlsx"
    OUTPUT-->>USER: "Return results"
```

Sources: [VLMEvalKit/README.md:24](), [VLMEvalKit/README.md:90]()

### Answer Extraction Methods

VLMEvalKit provides two extraction approaches [VLMEvalKit/README.md:90]():

1. **Exact Matching**: Pattern-based extraction for structured outputs
   - Searches for keywords: "Yes", "No", "A", "B", "C", "D", etc.
   - Applicable to binary questions and multiple-choice tasks
   - Fast and deterministic

2. **LLM-based Judge**: Uses language models to extract answers from free-form text
   - Configurable judge models (GPT, Claude, etc.)
   - Handles open-ended VQA and caption tasks
   - Requires API key configuration

The extraction method is selected based on:
- Task type (MCQ/Y/N uses exact matching by default)
- API key availability (enables LLM judge when configured)
- Dataset requirements (some benchmarks require specific extractors)

Sources: [VLMEvalKit/README.md:90]()

## Model Support Categories

VLMEvalKit distinguishes between API-based and locally-hosted models:

**Model Support Structure**

```mermaid
graph TB
    subgraph "API Models - vlmeval/vlm/"
        API_GPT["GPT-4V, GPT-4o<br/>OpenAI API"]
        API_GEM["Gemini 1.0/1.5<br/>Google API"]
        API_CLA["Claude 3/3.5<br/>Anthropic API"]
        API_QW["Qwen-VL Plus/Max<br/>Alibaba API"]
        API_OTHER["Step-1V, GLM-4v<br/>BlueLM-V, etc."]
    end
    
    subgraph "PyTorch/HF Models - vlmeval/vlm/"
        LOCAL_LLAVA["LLaVA variants<br/>v1, v1.5, NeXT"]
        LOCAL_INTERN["InternVL series<br/>Chat V1/V2"]
        LOCAL_QWEN["Qwen-VL<br/>Open-source"]
        LOCAL_MINI["MiniCPM-V<br/>V1/V2/2.5/2.6"]
        LOCAL_OTHER["80+ models<br/>See registry"]
    end
    
    subgraph "Special Capabilities"
        CAP_VIDEO["Video Support 🎬<br/>Video-LLaVA, Chat-UniVi"]
        CAP_MULTI["Multi-Image 🎞️<br/>InternVL, Qwen2-VL"]
        CAP_EASY["Zero-config 🚅<br/>Most recent models"]
    end
    
    API_GPT -.-> CAP_MULTI
    API_GEM -.-> CAP_MULTI
    LOCAL_INTERN -.-> CAP_MULTI
    LOCAL_QWEN -.-> CAP_MULTI
    LOCAL_OTHER -.-> CAP_VIDEO
```

Model capability markers [VLMEvalKit/README.md:124-128]():
- 🎞️: Supports multiple images as inputs
- 🚅: Can be used without additional configuration
- 🎬: Supports video as inputs

### Transformer Version Requirements

Different models require specific `transformers` library versions [VLMEvalKit/README.md:130-139]():

| Transformers Version | Supported Models |
|---------------------|------------------|
| `4.33.0` | Qwen series, Monkey, InternLM-XComposer, mPLUG-Owl2 |
| `4.37.0` | LLaVA series, CogVLM, EMU2, Yi-VL, DeepSeek-VL |
| `4.40.0` | Bunny-Llama3, MiniCPM-Llama3-V2.5, Phi-3-Vision |
| `latest` | LLaVA-Next, PaliGemma, Qwen2-VL, Llama-3.2 |

Sources: [VLMEvalKit/README.md:99-143]()

## Integration with LLaVA-UHD v2

VLMEvalKit evaluates LLaVA-UHD v2 as one of many supported VLMs. The integration follows the standard pattern:

**LLaVA-UHD v2 Evaluation Integration**

```mermaid
graph LR
    subgraph "LLaVA-UHD v2 System"
        LLAVA_MODEL["LLaVA-UHD v2<br/>llava-uhd-144-7b"]
        VDIM["VDIM Component"]
        HIWIN["Hiwin Transformer"]
    end
    
    subgraph "VLMEvalKit Integration"
        REGISTRY["supported_VLM registry<br/>Register as 'llava-uhd-144-7b'"]
        INTERFACE_IMPL["Implement generate_inner()<br/>Handle inference"]
    end
    
    subgraph "Evaluation"
        BENCHMARKS["Run on benchmarks<br/>MME, DocVQA, etc."]
        RESULTS["Performance metrics<br/>+3.7% avg improvement"]
    end
    
    LLAVA_MODEL --> REGISTRY
    VDIM -.part of.-> LLAVA_MODEL
    HIWIN -.part of.-> LLAVA_MODEL
    
    REGISTRY --> INTERFACE_IMPL
    INTERFACE_IMPL --> BENCHMARKS
    BENCHMARKS --> RESULTS
```

The evaluation demonstrates LLaVA-UHD v2's improvements:
- +3.7% average across 14 benchmarks
- +9.3% on DocVQA specifically
- Strong performance on high-resolution tasks

Sources: [VLMEvalKit/README.md:1-24](), Referenced from main README diagrams

## Results and Publishing

VLMEvalKit outputs evaluation results in multiple formats:

1. **Local Files**: `.csv` and `.xlsx` files containing detailed predictions and metrics
2. **OpenVLM Leaderboard**: Published to [OpenCompass Leaderboard](https://rank.opencompass.org.cn/leaderboard-multimodal) [VLMEvalKit/README.md:11]()
3. **HuggingFace Records**: Archived in [VLMEval/OpenVLMRecords](https://huggingface.co/datasets/VLMEval/OpenVLMRecords) dataset [VLMEvalKit/README.md:19]()

The results enable:
- **Reproducibility**: All evaluation records are publicly accessible
- **Comparison**: Standardized metrics across different models
- **Verification**: Community can validate results against published data

Sources: [VLMEvalKit/README.md:18-21](), [VLMEvalKit/README.md:47-49]()

## Community and Ecosystem

VLMEvalKit is maintained as an open-source project with active community contributions:

- **Contributors**: 20+ active contributors implementing models and benchmarks [VLMEvalKit/README.md:43]()
- **Discord**: Community support channel at discord.gg/evDT4GZmxN [VLMEvalKit/README.md:20]()
- **Documentation**: Multi-language support (English, Chinese, Japanese) [VLMEvalKit/README.md:9]()
- **Citation**: Technical report available at [arXiv:2407.11691](https://arxiv.org/abs/2407.11691) [VLMEvalKit/README.md:21]()

Contributors with 3+ major contributions (implementing models, benchmarks, or features) can join the author list of the technical report [VLMEvalKit/README.md:166-171]().

Sources: [VLMEvalKit/README.md:164-172](), [VLMEvalKit/README.md:186-204]()

---

