# Page: KnowLM Overview

# KnowLM Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [README_ZH.md](README_ZH.md)
- [pdf/Knowledge_Editing.pdf](pdf/Knowledge_Editing.pdf)

</details>



KnowLM is a comprehensive framework for building knowledgeable Large Language Models (LLMs). This document provides an overview of the framework's architecture, components, and capabilities, focusing on how KnowLM enhances LLMs with improved knowledge representation, reasoning, and manipulation.

For detailed information about specific components, please refer to corresponding pages: [Architecture and Components](#2), [Model Zoo](#3), [Training Pipeline](#4), [Inference and Deployment](#5), and [Knowledge Enhancement](#6).

## Core Concepts

KnowLM provides a complete ecosystem for developing knowledge-enhanced LLMs, addressing challenges across the entire model lifecycle from data processing and training to deployment and knowledge integration. The framework emphasizes three key technical pillars:

1. **Knowledge Prompting**: Generates knowledge prompts from structured data and applies knowledge-enhanced constraints
2. **Knowledge Editing**: Aligns model knowledge by fixing outdated, incorrect, or biased information
3. **Knowledge Interaction**: Enables dynamic knowledge feedback and tool learning capabilities

Sources: [README.md:64-77]()

## Framework Architecture

```mermaid
flowchart TD
    subgraph "KnowLM Framework"
        DataProc["Data Processing"]
        Train["Training Pipeline"]
        KnowEnhance["Knowledge Enhancement"]
        Inference["Inference & Deployment"]
        ModelZoo["Model Zoo"]
        
        Train --> |"Produces"| ModelZoo
        DataProc --> |"Feeds"| Train
        KnowEnhance --> |"Augments"| ModelZoo
        ModelZoo --> |"Serves via"| Inference
        
        subgraph "Training Pipeline"
            Pretrain["Pre-training\nLLaMA-X Pipeline"]
            FineTune["Fine-tuning\nLoRA Approach"]
            Pretrain --> FineTune
        end
        
        subgraph "Knowledge Enhancement"
            EasyInstruct["Instruction Processing\nEasyInstruct"]
            RAG["Knowledge Augmentation\nRAG"]
            EasyDetect["Hallucination Detection\nEasyDetect"]
            EasyEdit["Knowledge Editing\nEasyEdit"]
        end
    end
```

KnowLM is built with a modular design that separates concerns across distinct components while supporting the entire LLM lifecycle. The architecture emphasizes knowledge integration at every level, distinguishing it from traditional LLM frameworks that focus primarily on scale and data quantity.

Sources: [README.md:13-26](), [README.md:64-77]()

## Model Zoo

KnowLM provides a diverse collection of pre-trained and specialized models ready for implementation:

| Category | Base Model | Name | Version | Key Capabilities |
|----------|------------|------|---------|------------------|
| Base Model | LLaMA1 | KnowLM-13B-Base | v1.0 | Foundation model with enhanced Chinese capabilities |
| Dialogue | LLaMA1 | KnowLM-13B-ZhiXi | v1.0 | General dialogue and knowledge extraction |
| Dialogue | LLaMA1 | KnowLM-13B-IE | v1.0 | Information extraction specialization |
| Dialogue | LLaMA2 | OceanGPT-7b | v1.0 | Ocean knowledge domain specialization |
| Dialogue | LLaMA2 | OneKE | v1.0 | Information extraction specialization |

Sources: [README.md:33-39]()

## Knowledge Enhancement Technologies

```mermaid
graph TD
    subgraph "Knowledge Enhancement Pillars"
        Prompting["Knowledge Prompting"]
        Editing["Knowledge Editing"]
        Interaction["Knowledge Interaction"]
    end
    
    subgraph "Implementation Modules"
        EasyInstruct["EasyInstruct"]
        EasyDetect["EasyDetect"]
        EasyEdit["EasyEdit"]
        RAG["RAG Module"]
    end
    
    Prompting --> EasyInstruct
    Prompting --> RAG
    Editing --> EasyEdit
    Interaction --> EasyInstruct
    Editing --> EasyDetect
    
    subgraph "Capabilities"
        KG["Knowledge Graph\nIntegration"]
        Fallacy["Knowledge Fallacy\nCorrection"]
        Extraction["Information\nExtraction"]
        ToolLearn["Tool Learning"]
        MultiAgent["Multi-agent\nCollaboration"]
    end
    
    EasyInstruct --> Extraction
    RAG --> KG
    EasyEdit --> Fallacy
    EasyInstruct --> ToolLearn
    EasyInstruct --> MultiAgent
```

The knowledge enhancement technologies in KnowLM address common limitations of traditional LLMs through three main approaches:

### Knowledge Prompting
Generates knowledge prompts from structured data like knowledge graphs and uses knowledge augmentation constraints to improve extraction and reasoning capabilities.

### Knowledge Editing
Employs techniques such as MEND, KN, IKE and ROME through the EasyEdit module to align outdated, incorrect, and biased knowledge within LLMs.

### Knowledge Interaction
Facilitates dynamic knowledge interaction and feedback for tool learning and multi-agent collaboration, addressing embodied cognition challenges in LLMs.

Sources: [README.md:64-77]()

## Training Pipeline

```mermaid
flowchart LR
    subgraph "Data Preparation"
        RawData["Raw Data"] --> Preprocessing["Data Preprocessing"]
        Preprocessing --> TrainingData["Processed Training Data"]
    end
    
    subgraph "Training Process"
        TrainingData --> Pretrain["Pre-training"]
        Pretrain --> BaseModel["Base Model"]
        BaseModel --> FineTune["LoRA Fine-tuning"]
        FineTune --> SpecializedModels["Specialized Models"]
    end
    
    subgraph "Data Sources"
        ChineseCorpora["Chinese Corpora\n- Baidu Baike\n- Wudao\n- Chinese Wikipedia"]
        EnglishCorpora["English Corpora\n- LLaMA Original\n- Updated Wikipedia"]
        CodeCorpora["Code Corpora\n- GitHub\n- LeetCode"]
        
        InstructData["Instruction Data\n- KnowLM-CR\n- KnowLM-Tool\n- InstructIE\n- IEPile"]
    end
    
    ChineseCorpora --> Preprocessing
    EnglishCorpora --> Preprocessing
    CodeCorpora --> Preprocessing
    InstructData --> Preprocessing
```

The KnowLM training pipeline consists of two main stages:

1. **Pre-training stage**: Enhances the model's language proficiency and knowledge base using mixed Chinese, English, and code corpora
2. **Instruction tuning stage**: Uses LoRA (Low-Rank Adaptation) to enable the model to understand human instructions and generate appropriate responses

KnowLM utilizes a specialized document splitting algorithm to process long documents efficiently and employs Deepspeed ZeRO3 for optimized multi-node, multi-GPU training.

Sources: [README.md:667-680]()

## Inference and Deployment

```mermaid
graph TD
    subgraph "User Interfaces"
        CLI["Command Line Interface\ngenerate_lora.py\ngenerate_finetune.py"]
        WebUI["Web Interface\ngenerate_lora_web.py\ngenerate_finetune_web.py"]
    end
    
    subgraph "Inference Systems"
        SingleGPU["Single GPU\nInference"]
        MultiGPU["Multi-GPU\nTensor Parallelism"]
        VLLM["vLLM Optimized\nInference"]
    end
    
    CLI --> SingleGPU
    CLI --> MultiGPU
    WebUI --> SingleGPU
    WebUI --> MultiGPU
    VLLM --> API["REST API\n/generate endpoint"]
    
    ModelZoo["Model Zoo"] --> CLI
    ModelZoo --> WebUI
    ModelZoo --> VLLM
```

KnowLM offers multiple deployment options for model inference:

### Command-line Interface
Basic text generation interface with pre-trained or fine-tuned models:
```bash
# For pre-trained base model
python examples/generate_finetune.py --base_model zjunlp/knowlm-13b-base-v1.0 --interactive

# For multi-GPU inference
CUDA_VISIBLE_DEVICES=0,1,2 python examples/generate_finetune.py --base_model zjunlp/knowlm-13b-base-v1.0 --interactive --multi_gpu
```

### Web Interface
Interactive Gradio-based interface for more flexible interaction:
```bash
python examples/generate_lora_web.py --base_model zjunlp/knowlm-13b-zhixi
```

### vLLM API Server
High-performance inference service with efficient memory management:
```bash
CUDA_VISIBLE_DEVICES=1,2 python inference/launch_vllm.py --port 8090 --model data/zhixi-13B --use-np-weights --max-num-batched-tokens 8000 --dtype half --tensor-parallel-size 2
```

Sources: [README.md:147-242]()

## Application Examples

KnowLM supports a broad range of applications, with particularly strong capabilities in:

### Information Extraction
The framework excels at extracting structured information from text, including:
- Named Entity Recognition (NER)
- Relation Extraction (RE)
- Event Extraction (EE)

### Knowledge Editing
KnowLM supports various knowledge editing methods to correct factual errors or update outdated information in models:
```python
# Example of knowledge editing with EasyEdit
metrics, edited_model, _ = editor.edit(
    prompts=prompts,
    ground_truth=ground_truth,
    target_new=target_new,
    locality_inputs=locality_inputs,
    keep_original_weight=True
)
```

### Instruction Processing
Using the EasyInstruct module for generating and refining instruction datasets:
```python
# Example of instruction generation with EasyInstruct
from easyinstruct import SelfInstructGenerator
generator = SelfInstructGenerator(num_instructions_to_generate=100)
generator.generate()
```

Sources: [README.md:246-309](), [README.md:462-474]()

## Getting Started

To begin using KnowLM, follow these steps:

1. **Setup environment**:
```bash
git clone https://github.com/zjunlp/KnowLM.git
cd KnowLM
conda create -n knowlm python=3.9 -y
conda activate knowlm
pip install torch==1.13.1+cu116 --extra-index-url https://download.pytorch.org/whl/cu116
pip install -r requirements.txt
```

2. **Run a model**:
```bash
# For interactive use of pre-trained model
python examples/generate_finetune.py --base_model zjunlp/knowlm-13b-base-v1.0 --interactive

# For information extraction tasks
python examples/generate_lora.py --base_model zjunlp/knowlm-13b-zhixi --run_ie_cases

# For general capabilities
python examples/generate_lora.py --base_model zjunlp/knowlm-13b-zhixi --run_general_cases
```

Sources: [README.md:114-141]()

## Limitations and Future Work

Current limitations of the KnowLM framework include:
- Instruction tuning through LoRA instead of full parameter tuning
- Limited multi-turn conversation support
- Potential for toxic outputs in certain scenarios
- Incomplete pre-training on prepared data

The project roadmap includes:
- Full parameter instruction tuning
- Integration with more base models (Llama-7b, Falcon-7b)
- New capabilities such as molecule and protein generation
- Enhanced multi-agent collaboration features

Sources: [README.md:720-740]()

---

# Page: Architecture and Components

# Architecture and Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [README_ZH.md](README_ZH.md)
- [pdf/Knowledge_Editing.pdf](pdf/Knowledge_Editing.pdf)

</details>



This page provides a comprehensive technical overview of the KnowLM framework's architecture and its main components. It explains how the different modules of the framework are organized, how they interact with each other, and the flow of data through the system.

For a high-level introduction to KnowLM and its purpose, see [KnowLM Overview](#1).

## System Overview

KnowLM is a comprehensive framework designed to build and deploy knowledgeable Large Language Models (LLMs). The architecture follows a modular approach with specialized components for each stage of the LLM lifecycle, from data processing to deployment.

### High-Level Architecture

```mermaid
graph TD
    KnowLM["KnowLM Framework"] --> DataProc["Data Processing"]
    KnowLM --> Training["Training Pipeline"]
    KnowLM --> KnowledgeEnhance["Knowledge Enhancement"]
    KnowLM --> Inference["Inference & Deployment"]
    KnowLM --> ModelZoo["Model Zoo"]
    
    Training --> Pretrain["Pre-training"]
    Training --> Finetune["LoRA Fine-tuning"]
    
    KnowledgeEnhance --> EasyInstruct["EasyInstruct"]
    KnowledgeEnhance --> RAG["RAG Module"]
    KnowledgeEnhance --> EasyDetect["EasyDetect"]
    KnowledgeEnhance --> EasyEdit["EasyEdit"]
    
    Inference --> CLI["Command-line Interface"]
    Inference --> WebUI["Web Interface"]
    Inference --> VLLM["vLLM Server"]
    
    ModelZoo --> BaseModel["KnowLM-13B-Base"]
    ModelZoo --> ZhiXi["KnowLM-13B-ZhiXi"]
    ModelZoo --> IE["KnowLM-13B-IE"]
    ModelZoo --> OceanGPT["OceanGPT"]
    ModelZoo --> OneKE["OneKE"]
```

Sources: [README.md:64-79]()

## Core Components

The KnowLM framework consists of five core components that work together to support the complete lifecycle of LLM development:

| Component | Description | Key Files/Modules |
|-----------|-------------|------------------|
| Data Processing | Tools for cleaning, tokenizing, and preparing training data | `pretrain/data_processing/` |
| Training Pipeline | Pre-training and fine-tuning infrastructure | `pretrain/train.py`, `finetune/lora/train.py` |
| Knowledge Enhancement | Modules for improving model knowledge capabilities | EasyInstruct, EasyDetect, EasyEdit |
| Inference & Deployment | Systems for serving and using models | `examples/generate_*.py`, `inference/launch_vllm.py` |
| Model Zoo | Collection of pre-trained and fine-tuned models | KnowLM-13B series, OceanGPT, OneKE |

Sources: [README.md:16-27]()

## Data Processing

The data processing component handles the preparation of diverse data sources for both pre-training and fine-tuning stages.

```mermaid
flowchart LR
    subgraph "Raw Data Sources"
        ChineseSources["Chinese Sources
        - Baidu Baike
        - Wudao
        - Chinese Wikipedia"]
        EnglishSources["English Sources
        - LLaMA Original Corpus
        - Recent Wikipedia"]
        CodeSources["Code Sources
        - GitHub
        - LeetCode"]
    end
    
    subgraph "Processing Pipeline"
        Collection["Data Collection"]
        Cleaning["Cleaning & Filtering"]
        Tokenization["Tokenization"]
        Segmentation["Document Segmentation"]
        Formatting["Format Conversion"]
    end
    
    subgraph "Processed Data"
        PretrainData["Pre-training Data
        - 5.5M Chinese samples
        - 1.5M English samples
        - 0.9M Code samples"]
        FinetuneData["Fine-tuning Data
        - COT Datasets
        - General Datasets
        - Code Datasets
        - IE Datasets"]
    end
    
    ChineseSources --> Collection
    EnglishSources --> Collection
    CodeSources --> Collection
    
    Collection --> Cleaning
    Cleaning --> Tokenization
    Tokenization --> Segmentation
    Segmentation --> Formatting
    
    Formatting --> PretrainData
    Formatting --> FinetuneData
```

Sources: [README.md:662-666](), [README.md:671-673]()

### Data Processing Techniques

For pre-training data, the framework employs several key techniques:

1. **Greedy Segmentation Algorithm**: Divides long documents into training samples while preserving sentence completeness and maximizing sample length (up to 1024 tokens)

2. **Memory-Efficient Loading**: Uses memory mapping (`mmap`) to efficiently load large datasets without exhausting RAM

3. **Deduplication and Filtering**: Removes duplicate content and harmful material using heuristic approaches

Sources: [README.md:671-673]()

## Training Pipeline

The training pipeline consists of two major phases: pre-training and fine-tuning with LoRA.

```mermaid
flowchart LR
    subgraph "Data Preparation"
        RawData["Raw Data"] --> DataProcessing["Data Processing"]
        DataProcessing --> TrainingData["Tokenized Training Data"]
    end
    
    subgraph "Training Pipeline"
        TrainingData --> Pretrain["Pre-training (DeepSpeed ZeRO3)"]
        Pretrain --> BaseModel["KnowLM-13B-Base"]
        BaseModel --> Finetune["LoRA Fine-tuning"]
        Finetune --> FinalModels["Specialized Models"]
    end
    
    subgraph "Model Application"
        FinalModels --> CommandLine["generate_lora.py / generate_finetune.py"]
        FinalModels --> WebInterface["generate_lora_web.py / generate_finetune_web.py"]
        FinalModels --> APIService["launch_vllm.py"]
    end
```

Sources: [README.md:659-668]()

### Pre-training

The pre-training process is implemented with DeepSpeed ZeRO3 for distributed training across multiple GPUs. The architecture is based on LLaMA and optimized for efficient training on Chinese, English, and code data.

#### Pre-training Parameters

| Parameter | Value |
|-----------|-------|
| Model Architecture | LLaMA (13B parameters) |
| Micro batch size | 20 |
| Gradient accumulation | 3 |
| Global batch size | 1440 (20×3×24) |
| Time per step | 260s |
| Hardware | 3 nodes × 8 V100 GPUs (32GB) |

Sources: [README.md:683-690]()

### Fine-tuning with LoRA

Fine-tuning utilizes Low-Rank Adaptation (LoRA) to efficiently adapt the base model for specific tasks. This approach allows for creating specialized models with significantly fewer parameters than full fine-tuning.

#### Fine-tuning Datasets

| Dataset Type | Samples | Languages | Purpose |
|--------------|---------|-----------|---------|
| COT Datasets | 202,333 | Chinese, English | Chain-of-thought reasoning |
| General Datasets | 105,216 | Chinese, English | General capabilities |
| Code Datasets | 44,688 | Chinese, English | Programming abilities |
| English IE Datasets | 537,429 | English | Information extraction |
| Chinese IE Datasets | 486,768 | Chinese | Information extraction |

Sources: [README.md:694-709]()

## Knowledge Enhancement

Knowledge enhancement is a core feature of KnowLM, implemented through three main technologies:

```mermaid
graph TD
    Knowledge["Knowledge Enhancement"] --> Prompting["1. Knowledge Prompting"]
    Knowledge --> Editing["2. Knowledge Editing"]
    Knowledge --> Interaction["3. Knowledge Interaction"]
    
    Prompting --> StructuredPrompts["Structured Data Prompts"]
    Prompting --> Constraints["Augmentation Constraints"]
    Prompting --> Extraction["Knowledge Extraction"]
    
    Editing --> FallacyProblems["Knowledge Fallacy Problems"]
    Editing --> EasyEditModule["EasyEdit Module"]
    
    Interaction --> ToolLearning["Tool Learning"]
    Interaction --> MultiAgent["Multi-agent Collaboration"]
    
    EasyEditModule --> EditMethods["MEND, KN, IKE, ROME"]
```

Sources: [README.md:64-79]()

### 1. Knowledge Prompting

Knowledge Prompting generates prompts based on structured data sources like knowledge graphs and utilizes knowledge augmentation constraints to address knowledge extraction and reasoning challenges.

### 2. Knowledge Editing

Knowledge Editing aligns outdated, incorrect, and biased knowledge within large models using the EasyEdit module. This resolves knowledge fallacy problems by allowing post-training modifications to model knowledge.

### 3. Knowledge Interaction

Knowledge Interaction enables dynamic knowledge interaction and feedback to achieve tool-based learning and multi-agent collaboration, addressing embodiment cognition challenges in LLMs.

Sources: [README.md:73-77]()

## Knowledge Enhancement Modules

KnowLM includes several specialized modules for knowledge enhancement:

### EasyInstruct

EasyInstruct is a framework for instruction processing that handles instruction generation, selection, and prompting strategies.

```mermaid
flowchart LR
    subgraph "EasyInstruct Framework"
        Generator["SelfInstructGenerator"] --> Selector["GPTScoreSelector"]
        Selector --> Processor["Instruction Processor"]
        Processor --> InstructionData["High-Quality Instructions"]
    end
    
    InstructionData --> FineTuning["Fine-tuning Process"]
```

Example usage:

```python
from easyinstruct import SelfInstructGenerator, GPTScoreSelector
from easyinstruct.utils.api import set_openai_key

# Set API key
set_openai_key("YOUR-KEY")

# Generate instructions
generator = SelfInstructGenerator(num_instructions_to_generate=100)
generator.generate()

# Select high-quality instructions
selector = GPTScoreSelector()
selector.process()
```

Sources: [README.md:279-299]()

### EasyEdit

EasyEdit enables model knowledge editing after training. It supports multiple editing methods including MEND, KN, IKE, and ROME.

```mermaid
flowchart LR
    subgraph "EasyEdit Framework"
        Editor["BaseEditor"] --> Methods["Editing Methods"]
        Methods --> MEND["MEND Method"]
        Methods --> KN["KN Method"]
        Methods --> IKE["IKE Method"]
        Methods --> ROME["ROME Method"]
        
        Editor --> EditProcess["Editing Process"]
        EditProcess --> OriginalModel["Original Model"]
        EditProcess --> EditedModel["Edited Model"]
    end
    
    EditExample["Example:
    Change 'Michael Jordan is from USA'
    to 'Michael Jordan is from China'"] --> Editor
```

Example usage:

```python
from easyeditor import MENDHyperParams
hparams = MENDHyperParams.from_hparams('./hparams/MEND/gpt2-xl')
editor = BaseEditor.from_hparams(hparams)

metrics, edited_model, _ = editor.edit(
    prompts=prompts,
    ground_truth=ground_truth,
    target_new=target_new,
    locality_inputs=locality_inputs,
    keep_original_weight=True
)
```

Sources: [README.md:291-309](), [README.md:635-648]()

## Inference and Deployment

KnowLM provides multiple inference options for deploying and using models:

```mermaid
flowchart TD
    subgraph "User Interfaces"
        CLI["Command Line Interface"]
        Web["Web Interface"]
        API["vLLM API Service"]
    end
    
    subgraph "Inference Scripts"
        GenLora["examples/generate_lora.py"]
        GenLoraWeb["examples/generate_lora_web.py"]
        GenFinetune["examples/generate_finetune.py"]
        GenFinetuneWeb["examples/generate_finetune_web.py"]
        LaunchVLLM["inference/launch_vllm.py"]
    end
    
    subgraph "Model Loading Strategies"
        SingleGPU["Single GPU Loading"]
        MultiGPU["Multi-GPU Loading"]
        TensorParallel["Tensor Parallelism"]
    end
    
    CLI --> GenLora
    CLI --> GenFinetune
    Web --> GenLoraWeb
    Web --> GenFinetuneWeb
    API --> LaunchVLLM
    
    GenLora --> SingleGPU
    GenLora --> MultiGPU
    GenLoraWeb --> SingleGPU
    GenLoraWeb --> MultiGPU
    GenFinetune --> SingleGPU
    GenFinetune --> MultiGPU
    GenFinetuneWeb --> SingleGPU
    GenFinetuneWeb --> MultiGPU
    LaunchVLLM --> TensorParallel
```

Sources: [README.md:145-209](), [README.md:227-242]()

### Command-line Interface

The command-line interface allows direct interaction with models through Python scripts:

- `examples/generate_lora.py`: For LoRA fine-tuned models
- `examples/generate_finetune.py`: For pre-trained or fully fine-tuned models

Example usage:

```bash
# Interactive mode with pre-trained model
python examples/generate_finetune.py --base_model zjunlp/knowlm-13b-base-v1.0 --interactive

# Batch testing with LoRA model
python examples/generate_lora.py --base_model zjunlp/knowlm-13b-zhixi --run_ie_cases
```

Multi-GPU inference:

```bash
CUDA_VISIBLE_DEVICES=0,1,2 python examples/generate_finetune.py \
  --base_model zjunlp/knowlm-13b-base-v1.0 --interactive --multi_gpu
```

Sources: [README.md:149-164]()

### Web Interface

The web interface provides a more user-friendly interaction experience:

- `examples/generate_lora_web.py`: Web UI for LoRA models
- `examples/generate_finetune_web.py`: Web UI for pre-trained models

Example usage:

```bash
# Launch web UI for pre-trained model
python examples/generate_finetune_web.py --base_model zjunlp/knowlm-13b-base-v1.0
```

Sources: [README.md:165-179](), [README.md:183-198]()

### vLLM Serving

vLLM provides high-performance API serving with optimized inference:

```bash
# Launch vLLM API server
CUDA_VISIBLE_DEVICES=1,2 python inference/launch_vllm.py \
    --port 8090 \
    --model data/zhixi-13B \
    --use-np-weights \
    --max-num-batched-tokens 8000 \
    --dtype half \
    --tensor-parallel-size 2
```

Client interaction example:

```bash
curl -X POST "http://127.0.0.1:8090/generate" \
  -H 'Content-Type: application/json' \
  -d '{"instruction": "你好", "input": "", "parameters": {"top_p": 0.7, "max_tokens": 256}}'
```

Sources: [README.md:226-242]()

## Model Zoo

KnowLM includes several pre-trained and fine-tuned models specialized for different tasks:

```mermaid
graph TD
    ModelZoo["KnowLM Model Zoo"] --> Base["KnowLM-13B-Base
    Base pre-trained model"]
    ModelZoo --> ZhiXi["KnowLM-13B-ZhiXi
    General dialogue model"]
    ModelZoo --> IE["KnowLM-13B-IE
    Information extraction model"]
    ModelZoo --> OceanGPT["OceanGPT-7b
    Ocean domain model"]
    ModelZoo --> OneKE["OneKE
    Knowledge extraction model"]
    
    Base --> BaseTech["LLaMA1-based
    Pre-trained on multilingual data"]
    ZhiXi --> ZhiXiTech["LLaMA1-based
    LoRA fine-tuned on general instructions"]
    IE --> IETech["LLaMA1-based
    LoRA fine-tuned on IE instructions"]
    OceanGPT --> OceanTech["LLaMA2-based
    Fine-tuned on ocean knowledge"]
    OneKE --> OneKETech["LLaMA2-based
    Fine-tuned for knowledge extraction"]
```

Sources: [README.md:33-39]()

### Model Details and Capabilities

| Model | Base | Size | Capabilities | Training Data |
|-------|------|------|--------------|---------------|
| KnowLM-13B-Base | LLaMA1 | 13B | Multilingual (CN/EN), Code | Chinese corpora, English corpora, Code corpora |
| KnowLM-13B-ZhiXi | LLaMA1 | 13B | General dialogue, Reasoning | KnowLM-CR, General datasets |
| KnowLM-13B-IE | LLaMA1 | 13B | Information Extraction | InstructIE, IEPile |
| OceanGPT | LLaMA2 | 7B | Ocean domain knowledge | OceanBench |
| OneKE | LLaMA2 | 13B | Knowledge Extraction | Knowledge Extraction datasets |

Sources: [README.md:33-39](), [README.md:41-47]()

## External Integration

KnowLM models can be integrated with external systems through multiple methods:

### Integration with llama.cpp

For deployment on resource-constrained environments, KnowLM models can be quantized using llama.cpp:

```bash
# Download model
python tools/download.py --specify --download_path ./your/path --repo_name zjunlp/knowlm-13b-zhixi

# Use with llama.cpp (after setting up llama.cpp environment)
# Modify model path in llama.cpp scripts to point to the downloaded model
```

Sources: [README.md:250-259]()

### Multi-GPU Inference Architecture

```mermaid
flowchart TD
    subgraph "User Interfaces"
        WebUI["Web UI"]
        CLI["Command Line"]
        API["vLLM API"]
    end
    
    subgraph "Inference Engine"
        Engine["LLM Engine"]
        Worker1["GPU Worker 1"]
        Worker2["GPU Worker 2"]
        WorkerN["GPU Worker N"]
        Scheduler["Scheduler"]
        KVCache["KV Cache"]
        
        Engine --> Worker1
        Engine --> Worker2
        Engine --> WorkerN
        Engine --> Scheduler
        Scheduler --> KVCache
    end
    
    WebUI --> Engine
    CLI --> Engine
    API --> Engine
    
    subgraph "Distribution Strategies"
        SingleGPU["Single GPU"]
        MultiGPU["Multi-GPU with Parameter Sharding"]
        TensorParallel["Tensor Parallelism (vLLM)"]
    end
    
    Engine --> SingleGPU
    Engine --> MultiGPU
    Engine --> TensorParallel
```

Sources: [README.md:149-164](), [README.md:183-198](), [README.md:226-242]()

This architecture supports flexible deployment options, from single-GPU setups for simpler use cases to multi-GPU tensor parallelism for high-performance production deployments.

---

# Page: Model Zoo

# Model Zoo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [README_ZH.md](README_ZH.md)
- [pdf/Knowledge_Editing.pdf](pdf/Knowledge_Editing.pdf)

</details>



## Purpose and Scope

The KnowLM Model Zoo is a collection of pre-trained language models designed for different tasks with a focus on knowledge-enhanced capabilities. This document provides an overview of the available models, their capabilities, specifications, and usage instructions. For information about training your own models, please see [Training Pipeline](#4).

## Models Overview

KnowLM offers several pre-trained models specialized for different tasks and capabilities:

| Category | Base Model | Name | Version | Description |
|----------|------------|------|---------|-------------|
| Base Model | LLaMA1 | KnowLM-13B-Base | V1.0 | Foundation model pre-trained on Chinese, English, and code corpora |
| Dialogue Model | LLaMA1 | KnowLM-13B-ZhiXi | V1.0 | General capabilities model with enhanced information extraction abilities |
| Dialogue Model | LLaMA1 | KnowLM-13B-IE | V1.0 | Specialized for information extraction tasks |
| Dialogue Model | LLaMA2 | OceanGPT-7b | V1.0 | Specialized for ocean-related knowledge |
| Dialogue Model | LLaMA2 | OneKE | V1.0 | Multi-agent knowledge extraction model |

All models are available on HuggingFace, WiseModel, and ModelScope platforms.

Sources: [README.md:33-39]()

## Model Architecture and Relationships

The following diagram shows the relationship between different models in the KnowLM Model Zoo and their specialization domains:

```mermaid
flowchart TB
    subgraph "KnowLM Model Zoo"
        Base["KnowLM-13B-Base"]
        ZhiXi["KnowLM-13B-ZhiXi"]
        IE["KnowLM-13B-IE"]
        OceanGPT["OceanGPT-7b"]
        OneKE["OneKE"]
        
        Base --> ZhiXi
        Base --> IE
        
        subgraph "LLaMA1-based Models"
            Base
            ZhiXi
            IE
        end
        
        subgraph "LLaMA2-based Models"
            OceanGPT
            OneKE
        end
    end
    
    subgraph "Training Data"
        ChineseCorp["Chinese Corpora"]
        EnglishCorp["English Corpora"]
        CodeCorp["Code Corpora"]
        IEDatasets["IE Datasets"]
        OceanDatasets["Ocean Knowledge"]
        
        ChineseCorp --> Base
        EnglishCorp --> Base
        CodeCorp --> Base
        
        IEDatasets --> IE
        IEDatasets --> OneKE
        OceanDatasets --> OceanGPT
    end
```

Sources: [README.md:12-21](), [README.md:33-39]()

## Detailed Model Descriptions

### KnowLM-13B-Base

**Architecture**: 13B parameter model based on LLaMA1 architecture
**Training Data**: Pre-trained on 5.5 million Chinese samples, 1.5 million English samples, and 0.9 million code samples
**Capabilities**:
- Improved Chinese language understanding
- Maintained English and code capabilities
- Basic instruction following without fine-tuning
- Knowledge across various domains

**Download Links**:
- [HuggingFace](https://huggingface.co/zjunlp/knowlm-13b-base-v1.0)
- [WiseModel](https://wisemodel.cn/models/zjunlp/knowlm-13b-base-v1.0)
- [ModelScope](https://modelscope.cn/models/ZJUNLP/knowlm-13b-base-v1.0/)

Sources: [README.md:35](), [README.md:314-459]()

### KnowLM-13B-ZhiXi

**Architecture**: Fine-tuned from KnowLM-13B-Base using LoRA
**Training Data**: Fine-tuned on a mix of:
- CoT Datasets (Chinese, English): 202,333 samples
- General Datasets (Chinese, English): 105,216 samples
- Code Datasets (Chinese, English): 44,688 samples
- Information Extraction Datasets (English): 537,429 samples
- Information Extraction Datasets (Chinese): 486,768 samples

**Capabilities**:
- General dialogue abilities
- Enhanced information extraction
- Translation between Chinese and English
- Code generation
- Reasoning and problem-solving

**Download Links**:
- [HuggingFace](https://huggingface.co/zjunlp/knowlm-13b-zhixi)
- [WiseModel](https://wisemodel.cn/models/zjunlp/knowlm-13b-zhixi)
- [ModelScope](https://modelscope.cn/models/ZJUNLP/knowlm-13b-zhixi)

Sources: [README.md:36](), [README.md:460-487](), [README.md:694-700]()

### KnowLM-13B-IE

**Architecture**: Fine-tuned from KnowLM-13B-Base using LoRA
**Training Data**: Specialized fine-tuning on information extraction datasets:
- InstructIE: 364,076 samples
- IEPile: 2,000,000+ samples

**Capabilities**:
- Specialized in information extraction tasks:
  - Named Entity Recognition (NER)
  - Relation Extraction (RE)
  - Event Extraction (EE)
- Bilingual support (Chinese and English)

**Download Links**:
- [HuggingFace](https://huggingface.co/zjunlp/knowlm-13b-ie)
- [WiseModel](https://wisemodel.cn/models/zjunlp/knowlm-13b-ie)
- [ModelScope](https://modelscope.cn/models/ZJUNLP/knowlm-13b-ie)

Sources: [README.md:37](), [README.md:44-47]()

### OceanGPT-7b

**Architecture**: 7B parameter model based on LLaMA2
**Training Data**: Specialized on ocean-related knowledge and OceanBench dataset
**Capabilities**:
- Specialized knowledge about oceans and marine environments
- Marine science question answering
- Ocean-related reasoning and problem-solving

**Download Links**:
- [HuggingFace](https://huggingface.co/zjunlp/OceanGPT-7b)
- [WiseModel](https://wisemodel.cn/models/zjunlp/OceanGPT-7b)

Sources: [README.md:38](), [README.md:45]()

### OneKE

**Architecture**: Based on LLaMA2/Chinese-Alpaca-2-13B
**Training Data**: Fine-tuned on information extraction datasets, particularly IEPile
**Capabilities**:
- Multi-agent knowledge extraction
- Schema-based information extraction
- Bilingual support (Chinese and English)

**Download Links**:
- [HuggingFace](https://huggingface.co/openkg/OneKE)
- [WiseModel](https://modelscope.cn/models/ZJUNLP/OneKE)
- [ModelScope](https://wisemodel.cn/models/zjunlp/OneKE)

Sources: [README.md:39](), [README.md:51-52]()

## Model Selection Guide

```mermaid
flowchart TD
    Start["Choose a Model"] --> Q1{"What is your primary task?"}
    
    Q1 -->|"General dialogue"| Q2{"Language preference?"}
    Q1 -->|"Information extraction"| Q3{"Specific IE requirements?"}
    Q1 -->|"Ocean knowledge"| OceanGPT
    
    Q2 -->|"Chinese & English"| ZhiXi["KnowLM-13B-ZhiXi"]
    Q2 -->|"Custom domain"| Base["KnowLM-13B-Base"]
    
    Q3 -->|"General IE tasks"| IE["KnowLM-13B-IE"]
    Q3 -->|"Multi-agent, schema-based"| OneKE["OneKE"]
    
    subgraph "Capability Focus"
        ZhiXi --- IE
        OceanGPT --- OneKE
    end
```

Sources: [README.md:33-39]()

## Model Usage and Inference

### Command-line Interface

For base model:
```bash
python examples/generate_finetune.py --base_model zjunlp/knowlm-13b-base-v1.0
```

For instruction-tuned models (e.g., ZhiXi):
```bash
python examples/generate_lora.py --base_model zjunlp/knowlm-13b-zhixi
```

For interactive mode:
```bash
python examples/generate_finetune.py --base_model zjunlp/knowlm-13b-base-v1.0 --interactive
```

For multi-GPU inference:
```bash
CUDA_VISIBLE_DEVICES=0,1,2 python examples/generate_finetune.py --base_model zjunlp/knowlm-13b-base-v1.0 --interactive --multi_gpu
```

Sources: [README.md:138-146](), [README.md:158-161]()

### Web Interface

For base model:
```bash
python examples/generate_finetune_web.py --base_model zjunlp/knowlm-13b-base-v1.0
```

For instruction-tuned models:
```bash
python examples/generate_lora_web.py --base_model zjunlp/knowlm-13b-zhixi
```

For multi-GPU deployment:
```bash
CUDA_VISIBLE_DEVICES=0,1,2 python examples/generate_lora_web.py --base_model zjunlp/knowlm-13b-zhixi --multi_gpu
```

Sources: [README.md:167-179](), [README.md:186-193]()

### vLLM API Server

For high-performance inference API:
```bash
CUDA_VISIBLE_DEVICES=1,2 python inference/launch_vllm.py \
    --port 8090 \
    --model data/zhixi-13B \
    --use-np-weights \
    --max-num-batched-tokens 8000 \
    --dtype half \
    --tensor-parallel-size 2
```

Query with:
```bash
curl -X POST "http://127.0.0.1:8090/generate" \
  -H 'Content-Type: application/json' \
  -d '{"instruction": "你好", "input": "", "parameters": {"top_p": 0.7, "max_tokens": 256}}'
```

Sources: [README.md:210-242]()

## Model Deployment Architecture

```mermaid
flowchart TB
    subgraph "User Interfaces"
        CLI["Command Line Interface"]
        WebUI["Web Interface"]
        API["vLLM API Server"]
    end
    
    subgraph "Models"
        Base["KnowLM-13B-Base"]
        ZhiXi["KnowLM-13B-ZhiXi"]
        IE["KnowLM-13B-IE"]
        OceanGPT["OceanGPT-7b"]
        OneKE["OneKE"]
    end
    
    subgraph "Deployment Types"
        SingleGPU["Single GPU"]
        MultiGPU["Multi-GPU"]
        VLLM["vLLM Optimized"]
    end
    
    CLI --> Models
    WebUI --> Models
    API --> Models
    
    Models --> DeploymentType
    
    DeploymentType --> SingleGPU
    DeploymentType --> MultiGPU
    DeploymentType --> VLLM
    
    subgraph "Generation Scripts"
        GenFinetune["generate_finetune.py"]
        GenLora["generate_lora.py"]
        GenFinetuneWeb["generate_finetune_web.py"]
        GenLoraWeb["generate_lora_web.py"]
        LaunchVLLM["launch_vllm.py"]
    end
    
    CLI --> GenFinetune
    CLI --> GenLora
    WebUI --> GenFinetuneWeb
    WebUI --> GenLoraWeb
    API --> LaunchVLLM
```

Sources: [README.md:138-242]()

## Information Extraction Prompt Examples

For information extraction tasks with models like KnowLM-13B-ZhiXi and KnowLM-13B-IE, specialized prompts can improve extraction quality. Examples for different extraction tasks can be found in [examples/ie_prompt.py]().

**Named Entity Recognition (NER) Example**:
```
Instruction: Please identify and extract all named entities in the following text.
Input: [your text here]
```

**Relation Extraction (RE) Example**:
```
Instruction: Please extract all relationships between entities in the following text.
Input: [your text here]
```

**Event Extraction (EE) Example**:
```
Instruction: Please extract all events along with their arguments from the following text.
Input: [your text here]
```

Sources: [README.md:245-248](), [README.md:460-487]()

## Model Quantization with llama.cpp

For resource-constrained environments, KnowLM models can be quantized using llama.cpp:

1. Download the model:
```bash
python tools/download.py --specify --download_path ./your/path --repo_name zjunlp/knowlm-13b-zhixi
```

2. Use llama.cpp for quantization and inference:
```bash
# Follow llama.cpp's instructions, replacing model path with the downloaded model
```

Sources: [README.md:251-258]()

## Integration with Knowledge Enhancement Modules

The KnowLM Model Zoo integrates with various knowledge enhancement modules that extend model capabilities:

```mermaid
flowchart LR
    subgraph "Knowledge Enhancement"
        EasyInstruct["EasyInstruct<br>Instruction Processing"]
        RAG["RAG<br>Knowledge Augmentation"]
        EasyDetect["EasyDetect<br>Hallucination Detection"]
        EasyEdit["EasyEdit<br>Knowledge Editing"]
    end
    
    subgraph "Model Zoo"
        Base["KnowLM-13B-Base"]
        ZhiXi["KnowLM-13B-ZhiXi"]
        IE["KnowLM-13B-IE"]
        OceanGPT["OceanGPT-7b"]
        OneKE["OneKE"]
    end
    
    Model Zoo <--> Knowledge Enhancement
```

For detailed information on these knowledge enhancement modules:
- Instruction Processing: See [Instruction Processing](#6.1)
- Knowledge Editing: See [Knowledge Editing](#6.2)
- Knowledge Interaction: See [Knowledge Interaction](#6.3)

Sources: [README.md:22-26](), [README.md:71-77]()

## Performance Benchmarks

The KnowLM Model Zoo models have been evaluated on various tasks. For example, KnowLM-13B-ZhiXi has demonstrated strong capabilities in information extraction compared to other models like ChatGPT:

| Model | NER | RE | EE | General Abilities |
|-------|-----|----|----|-------------------|
| KnowLM-13B-ZhiXi | Strong | Strong | Strong | Good |
| KnowLM-13B-IE | Excellent | Excellent | Excellent | Moderate |
| OceanGPT-7b | Moderate | Moderate | Moderate | Strong in ocean domain |
| OneKE | Excellent | Excellent | Excellent | Moderate |

For detailed information on model evaluations and benchmarks, please refer to the performance sections of the repository.

Sources: [README.md:460-487]()

## Future Model Updates

The KnowLM team is continuously working on improving existing models and developing new ones:

- New instruction tuning weights using LoRA
- New models based on different architectures (Llama-7b, Falcon-7b)
- Models with specialized capabilities like molecule and protein generation

For the latest updates, please check the official KnowLM repository and announcements.

Sources: [README.md:735-740]()

---

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [README_ZH.md](README_ZH.md)
- [pdf/Knowledge_Editing.pdf](pdf/Knowledge_Editing.pdf)
- [pretrain/README.md](pretrain/README.md)

</details>



This document provides an overview of the training pipeline in the KnowLM framework, including data preprocessing, model pre-training, and instruction fine-tuning. For specific details about pre-training methods, see [Pre-training](#4.1), and for fine-tuning methods, see [Fine-tuning with LoRA](#4.2).

## Overview

The KnowLM training pipeline consists of a comprehensive workflow for building knowledgeable large language models. The pipeline includes data preparation, pre-training, and fine-tuning stages that work together to create specialized models for different tasks.

```mermaid
flowchart TD
    subgraph "Training Pipeline Overview"
        Raw["Raw Data Sources"] --> Preprocess["Data Preprocessing"]
        Preprocess --> Tokenized["Tokenized Training Data"]
        Tokenized --> Pretrain["Pre-training Phase"]
        Pretrain --> BaseModel["Base Model (KnowLM-13B-Base)"]
        BaseModel --> Finetune["Fine-tuning with LoRA"]
        Finetune --> SpecializedModels["Specialized Models<br/>(ZhiXi, IE, OceanGPT, etc.)"]
    end
```

Sources: [README.md:63-77](), [pretrain/README.md:3-9]()

## Data Processing

KnowLM's data processing pipeline transforms raw textual data into tokenized, efficiently stored datasets ready for training. The framework supports processing different data types (Chinese, English, and code) and provides tools for handling large-scale datasets with minimal memory requirements.

```mermaid
flowchart TD
    subgraph "Data Processing Workflow"
        RawSources["Raw Data Sources"] --> Split["Text Segmentation"]
        Split --> Tokenize["Tokenization"]
        Tokenize --> Format["Binary File Storage (.bin, .idx)"]
        Format --> SamplingStrategy["Sampling Strategy<br/>(Proportional/Mixed)"]
        
        subgraph "Data Sources"
            Chinese["Chinese Corpora<br/>(Baidu Baike, Wudao, Wiki)"]
            English["English Corpora<br/>(LLaMA original, Wiki)"]
            Code["Code Repositories<br/>(GitHub, LeetCode)"]
        end
        
        Chinese --> RawSources
        English --> RawSources
        Code --> RawSources
    end
```

Sources: [pretrain/README.md:24-55]()

### Text Segmentation Strategy

KnowLM employs a greedy algorithm for splitting long documents into training examples that:

1. Maintains complete sentences in each example
2. Minimizes the number of segments
3. Maximizes the length of each segment (up to the maximum sequence length)

This approach preserves semantic coherence while optimizing for training efficiency.

### Memory-Efficient Storage

To handle large datasets, KnowLM uses a memory-mapped file approach:

| File Type | Description |
|-----------|-------------|
| `.bin`    | Binary storage of token IDs (2 bytes per token) |
| `.idx`    | Index file storing sample lengths and positions |
| `.dis`    | Sample count information |
| `.tmp`    | Metadata about BOS/EOS tokens |

This system allows processing datasets much larger than available RAM by only loading indices into memory and accessing token data from disk as needed.

Sources: [pretrain/README.md:45-54]()

## Pre-training Process

The pre-training stage enhances the model's language understanding capabilities across multiple languages and domains. KnowLM's pre-training process builds upon the LLaMA architecture with a focus on improving Chinese language capabilities and domain knowledge.

```mermaid
flowchart LR
    subgraph "Pre-training Process"
        direction LR
        Data["Preprocessed Data"] --> Trainer["HF Trainer + DeepSpeed"]
        Trainer --> ZeRO["ZeRO-3 Optimization"]
        ZeRO --> Training["Multi-Node Training<br/>(3 nodes × 8 GPUs)"]
        Training --> BaseModel["KnowLM-13B-Base"]
        
        subgraph "Training Configuration"
            Config["• Sequence Length: 1024<br/>• Batch Size: 20 per GPU<br/>• Gradient Accumulation: 3<br/>• Global Batch: 1440<br/>• Learning Rate: 1.5e-5<br/>• Scheduler: Cosine"]
        end
    end
```

Sources: [README_ZH.md:662-681]()

### Pre-training Data Composition

KnowLM's pre-training data includes:
- 5,500K Chinese samples from Baidu Baike, Wudao, and Chinese Wikipedia
- 1,500K English samples from LLaMA original corpus and updated Wikipedia
- 900K code samples from GitHub and LeetCode

### Training Configuration

The pre-training used the following configuration:

| Parameter | Value |
|-----------|-------|
| Model architecture | LLaMA 13B |
| Sequence length | 1024 tokens |
| Per-GPU batch size | 20 |
| Gradient accumulation | 3 |
| Global batch size | 1440 |
| Learning rate | 1.5e-5 |
| Warmup steps | 300 |
| Optimizer | AdamW (β₁=0.9, β₂=0.95, weight_decay=0.1) |
| Scheduler | Cosine |
| Hardware | 3 nodes × 8 V100 GPUs (32GB) |

Sources: [README_ZH.md:673-681](), [pretrain/README.md:137-161]()

## Fine-tuning with LoRA

After pre-training, KnowLM models undergo instruction fine-tuning using LoRA (Low-Rank Adaptation) to enable instruction following and specialized capabilities. This approach allows efficient fine-tuning while maintaining the model's general knowledge.

```mermaid
flowchart TD
    subgraph "LoRA Fine-tuning Process"
        BaseModel["KnowLM-13B-Base"] --> LoRAAdapter["LoRA Adapter<br/>(Low-rank weight matrices)"]
        InstructionData["Instruction Datasets"] --> FT["Instruction Fine-tuning"]
        LoRAAdapter --> FT
        FT --> Models["Specialized Models"]
        
        Models --> ZhiXi["KnowLM-13B-ZhiXi<br/>(General capabilities)"]
        Models --> IE["KnowLM-13B-IE<br/>(Information Extraction)"]
        Models --> OceanGPT["OceanGPT<br/>(Ocean knowledge)"]
        Models --> OneKE["OneKE<br/>(Knowledge Extraction)"]
    end
```

Sources: [README.md:29-39](), [README.md:684-707]()

### Instruction Datasets

KnowLM's fine-tuning uses several specialized instruction datasets:

| Dataset | Examples | Purpose |
|---------|----------|---------|
| KnowLM-CR | 202,333 | Chain-of-Thought & Reasoning (Chinese/English) |
| KnowLM-Tool | 38,241 | Tool Learning (English) |
| InstructIE | 364,076 | Information Extraction (Chinese/English) |
| IEPile | 2,000,000+ | Information Extraction from 33 existing IE datasets |

Some English datasets were translated to Chinese using GPT-4 to improve bilingual capabilities.

### Data Distribution by Type

The fine-tuning datasets were distributed as follows:

| Dataset Type | Count |
|--------------|-------|
| CoT (bilingual) | 202,333 |
| General instruction (bilingual) | 105,216 |
| Code (bilingual) | 44,688 |
| English information extraction | 537,429 |
| Chinese information extraction | 486,768 |

Sources: [README_ZH.md:692-701]()

## Distributed Training Capabilities

KnowLM supports both single-machine multi-GPU and multi-machine multi-GPU training configurations, enabling efficient scaling of the training process.

```mermaid
flowchart TD
    subgraph "Distributed Training Architecture"
        Start["Training Script"] --> DS["DeepSpeed<br/>Distributed Framework"]
        DS --> Config["ZeRO-3 Configuration"]
        Config --> Deploy["Deployment Options"]
        
        Deploy --> Single["Single-Machine<br/>Multi-GPU"]
        Deploy --> Multi["Multi-Machine<br/>Multi-GPU"]
        
        Multi --> Host["Host Configuration<br/>(host.txt)"]
        Multi --> DataSampling["Proportional<br/>Data Sampling"]
        
        Single --> GradientAccum["Gradient<br/>Accumulation"]
    end
```

Sources: [pretrain/README.md:131-193]()

### Training Script Configuration

For multi-node training, KnowLM uses DeepSpeed with a host configuration file specifying the IP addresses and GPU slots for each node:

```
127.0.0.1 slots=8
127.0.0.2 slots=8
127.0.0.3 slots=8
```

The training script supports various options for data sampling, gradient accumulation, and checkpoint management to optimize training across distributed environments.

### Data Sampling Strategies

KnowLM supports two primary sampling strategies:

1. **Mixed Sampling**: Random sampling from all data sources
2. **Proportional Sampling**: Controlled sampling from different data sources based on specified ratios

For proportional sampling, the framework allows specifying the exact number of samples from each dataset type per global batch, ensuring balanced training across diverse data sources.

Sources: [pretrain/README.md:209-272]()

## Checkpoint Management

KnowLM provides tools for managing training checkpoints, especially in distributed environments:

1. **Checkpoint Saving**: Configurable checkpoint frequency and retention
2. **Training Resumption**: Tools to identify trained data and resume from interruptions
3. **Data Skipping**: Utilities to skip already processed data when resuming training

These capabilities are particularly important for long-running pre-training jobs that may need to be interrupted and resumed.

Sources: [pretrain/README.md:274-316]()

## Conclusion

The KnowLM training pipeline provides a comprehensive framework for building knowledgeable language models through efficient data processing, pre-training, and specialized fine-tuning. The pipeline's modular design supports customization for different languages and domains, while its distributed training capabilities enable scaling to large models and datasets.

---

# Page: Pre-training

# Pre-training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [pretrain/README.md](pretrain/README.md)

</details>



Pre-training is a critical component of the KnowLM framework that enables the creation of base language models with strong linguistic and knowledge capabilities. This page documents the pre-training process within KnowLM, focusing on data preparation, processing methodologies, and training configurations. For information about fine-tuning these pre-trained models, see [Fine-tuning with LoRA](#4.2).

## Overview of Pre-training in KnowLM

The KnowLM pre-training process builds upon the Llama architecture and extends it with enhanced data processing capabilities to create knowledgeable large language models. The system utilizes the Huggingface Trainer with DeepSpeed ZeRO-3 optimization strategy for efficient training across multiple GPUs and nodes.

Key features of the KnowLM pre-training system include:

1. Sophisticated offline data processing with intelligent text segmentation
2. Memory-efficient data loading using memory mapping
3. Support for proportional sampling across different data sources
4. Distributed training across multiple machines and GPUs
5. Comprehensive workflow from raw text processing to model training

```mermaid
flowchart TD
    subgraph "Pre-Training Pipeline"
        direction LR
        RawData["Raw Data Sources"] --> DataPreprocessing["Data Preprocessing"]
        DataPreprocessing --> TokenizedData["Tokenized & Segmented Data"]
        TokenizedData --> Training["Pre-training with DeepSpeed ZeRO-3"]
        Training --> BaseModel["KnowLM Base Model"]
    end

    subgraph "Data Sources"
        direction LR
        ChineseCorpora["Chinese Corpora\n(Baidu Baike, Wudao, Chinese Wikipedia)"]
        EnglishCorpora["English Corpora\n(LLaMA dataset + recent Wikipedia)"]
        CodeCorpora["Code Corpora\n(GitHub, LeetCode)"]
    end

    ChineseCorpora --> RawData
    EnglishCorpora --> RawData
    CodeCorpora --> RawData
```

Sources: [README.md:93-118](), [pretrain/README.md:1-10]()

## Data Preparation and Processing

### Supported Data Formats

The pre-training system supports two primary data formats:

1. **Plain text format**: Each line in a text file represents a complete document
2. **JSON format**: Each line in a text file contains a JSON object with fields like "instruction" and "output"

Depending on the format, different collation functions (`collate_fn_from_text` or `collate_fn_from_json`) are used during tokenization.

### Data Processing Pipeline

```mermaid
flowchart TB
    subgraph "Data Processing Pipeline"
        direction TB
        RawDocs["Raw Documents"] --> SentenceSplitting["Sentence Splitting"]
        SentenceSplitting --> Tokenization["Tokenization"]
        Tokenization --> GreedySegmentation["Greedy Document Segmentation"]
        GreedySegmentation --> BinaryStorage["Binary Storage Format"]
    end

    subgraph "Sentence Splitting"
        direction LR
        Chinese["Chinese Text\n(Punctuation-based)"]
        English["English Text\n(NLTK-based)"]
    end

    subgraph "Binary Storage"
        direction TB
        BinFile[".bin file\n(token IDs)"]
        IdxFile[".idx file\n(sample lengths & positions)"]
        DisFile[".dis file\n(total sample count)"]
        TmpFile[".tmp file\n(special token statistics)"]
    end

    Chinese --> SentenceSplitting
    English --> SentenceSplitting
    
    BinaryStorage --> BinFile
    BinaryStorage --> IdxFile
    BinaryStorage --> DisFile
    BinaryStorage --> TmpFile
    
    MmapReading["Memory-mapped Reading"] --> BinFile
    IndexInMemory["Indices in Memory"] --> IdxFile
```

Sources: [pretrain/README.md:25-54]()

### Greedy Document Segmentation Strategy

The pre-training system implements an intelligent greedy algorithm for segmenting documents that exceed the maximum sequence length. The algorithm works to:

1. Ensure that each training sample consists of complete sentences
2. Minimize the number of segments while maximizing the length of each sample
3. Preserve the semantic coherence of text

This approach differs from naive truncation that can break sentences mid-way and preserves more context for the model to learn from.

### Memory-Efficient Data Storage

The processed data is stored in a set of specialized binary formats to enable efficient loading:

| File Extension | Description |
|----------------|-------------|
| `.bin` | Binary file storing token IDs using 2 bytes per unsigned integer |
| `.idx` | Binary file storing sample lengths (2 bytes) and start positions (8 bytes) |
| `.dis` | File storing the total number of samples using `torch.save` |
| `.tmp` | File storing statistics about special tokens (BOS, EOS) in the samples |

During training, only the `.idx` file is loaded entirely into memory, while the `.bin` file is accessed via memory mapping (`mmap`), significantly reducing memory requirements for large datasets.

Sources: [pretrain/README.md:41-54]()

## Training Configuration

### Sampling Strategies

KnowLM pre-training supports two primary sampling strategies:

1. **Mixed Sampling**: Samples are randomly drawn from all available datasets with equal probability
2. **Proportional Sampling**: Samples are drawn from different datasets according to specified ratios

Proportional sampling is particularly useful when balancing multiple data sources (e.g., Chinese text, English text, and code) to ensure the model receives appropriate exposure to each.

```mermaid
flowchart TD
    subgraph "Sampling Strategies"
        direction LR
        MixedSampling["Mixed Sampling\n(Random Selection)"]
        ProportionalSampling["Proportional Sampling\n(Ratio-based Selection)"]
    end

    subgraph "Dataset Types"
        ChineseDataset["Chinese Dataset"]
        EnglishDataset["English Dataset"]
        CodeDataset["Code Dataset"]
    end

    ChineseDataset --> ProportionalSampling
    EnglishDataset --> ProportionalSampling
    CodeDataset --> ProportionalSampling
    
    AllDatasets["Combined Datasets"] --> MixedSampling
    
    ProportionalSampling --> Batch["Training Batch"]
    MixedSampling --> Batch
    
    Batch --> Trainer["Huggingface Trainer\nwith DeepSpeed ZeRO-3"]
```

Sources: [pretrain/README.md:207-273]()

### Distributed Training

KnowLM pre-training supports both single-machine multi-GPU and multi-machine multi-GPU configurations:

#### Single-Machine Multi-GPU Training
For training on a single machine with multiple GPUs, DeepSpeed is used to coordinate the training process and memory usage.

#### Multi-Machine Multi-GPU Training
For larger-scale training across multiple machines, the system uses a hostfile to coordinate communication between nodes. Each node must have the same directory structure, file paths, and virtual environment.

### Resuming Interrupted Training

The pre-training system provides utilities for resuming training after interruptions:

1. A tool to identify which data samples have already been trained on
2. A script to exclude these samples when creating a new dataset
3. Experimental support for automatic resumption in proportional sampling

These tools help ensure continuity of training even after unexpected interruptions, avoiding the need to restart training from scratch.

Sources: [pretrain/README.md:274-326]()

## Practical Implementation

### Environment Setup

KnowLM pre-training requires specific package versions for optimal performance:

```
- Python 3.9
- PyTorch 1.12.0 with CUDA 11.6
- Transformers library (Huggingface)
- NLTK for English sentence segmentation
- DeepSpeed for distributed training
```

The environment can be set up using the provided requirements file or Docker image.

Sources: [pretrain/README.md:11-21]()

### Pre-training Statistics

KnowLM's base model was pre-trained on:

| Data Type | Sample Count |
|-----------|--------------|
| Chinese Corpora | 5.5 million samples |
| English Corpora | 1.5 million samples |
| Code Corpora | 0.9 million samples |

Training was conducted on 3 nodes with 8 V100 GPUs (32GB) per node using the following configuration:

| Parameter | Value |
|-----------|-------|
| Micro batch size | 20 |
| Gradient accumulation | 3 |
| Global batch size | 1440 |
| Time per step | 260 seconds |

The pre-trained base model (`KnowLM-13B-Base`) serves as the foundation for specialized models through fine-tuning.

Sources: [README.md:681-689]()

## Command Examples

### Data Preprocessing Example

For processing a single dataset:

```bash
python preprocess.py --mode="write" --file_path="./data/dataset1.txt" \
  --save_prefix="dataset1" --save_path="./data/" --language "english" \
  --do_split_sentences --do_keep_newlines --seq_length 1024 --num_workers 8
```

### Training Example (Multi-Node)

```bash
deepspeed --num_gpus 8 --num_nodes 3 --hostfile=host.txt train.py \
  --gradient_accumulation_steps 3 \
  --model_name_or_path /path/to/hf_llama/folder \
  --model_max_length 1024 \
  --data_path /path/to/data/with/prefix \
  --output_dir /output/folder \
  --num_train_epochs 1 \
  --per_device_train_batch_size 20 \
  --learning_rate 1.5e-5 \
  --warmup_steps 300 \
  --gradient_checkpointing True \
  --deepspeed configs/config.json \
  --fp16 True
```

Sources: [pretrain/README.md:60-193]()

## Relationship to Other Framework Components

```mermaid
flowchart TB
    subgraph "KnowLM Framework"
        direction TB
        PreTraining["Pre-training"] --> BaseModel["KnowLM-13B-Base"]
        BaseModel --> FineTuning["Fine-tuning with LoRA"]
        FineTuning --> SpecializedModels["Specialized Models\n(ZhiXi, IE, OceanGPT, OneKE)"]
        SpecializedModels --> Deployment["Inference & Deployment"]
    end
    
    subgraph "Data Flow"
        direction TB
        RawCorpora["Raw Corpora"] --> PreProcessedData["Pre-processed Training Data"]
        PreProcessedData --> PreTraining
        InstructionData["Instruction Datasets\n(KnowLM-CR, KnowLM-Tool, etc.)"] --> FineTuning
    end
```

Sources: [README.md:13-27](), [README.md:32-47]()

The pre-training component sits at the foundation of the KnowLM framework, creating the KnowLM-13B-Base model which is then specialized through fine-tuning into various purpose-built models like ZhiXi (general dialogue), KnowLM-IE (information extraction), OceanGPT (ocean knowledge), and OneKE (knowledge extraction).

---

# Page: Fine-tuning with LoRA

# Fine-tuning with LoRA

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/finetune_web.jpg](assets/finetune_web.jpg)
- [assets/lora_web.png](assets/lora_web.png)
- [finetune/lora/Others/README.md](finetune/lora/Others/README.md)
- [finetune/lora/Others/README_EN.md](finetune/lora/Others/README_EN.md)
- [finetune/lora/Others/finetune.py](finetune/lora/Others/finetune.py)

</details>



This page documents the Low-Rank Adaptation (LoRA) fine-tuning capabilities within the KnowLM framework. LoRA allows efficient adaptation of large language models to specific tasks while updating only a small number of parameters, making it computationally efficient for specialized fine-tuning.

For information about pre-training models from scratch, see [Pre-training](#4.1).

## Overview

LoRA is a parameter-efficient fine-tuning technique that works by adding low-rank update matrices to specific layers of the pre-trained model. This approach significantly reduces the number of trainable parameters compared to full fine-tuning, while maintaining comparable performance.

In the KnowLM framework, LoRA is used as a key method in the training pipeline to create specialized models from base models.

```mermaid
flowchart TB
    subgraph "LoRA Fine-tuning Pipeline"
        BaseModel["Pre-trained Base Model"] --> LoraConfig["LoRA Configuration\n(Target modules, rank, etc.)"]
        BaseModel --> Prepare["Prepare Model\nfor LoRA Training"]
        InstructionData["Instruction Dataset"] --> Tokenize["Tokenize & Process Data"]
        
        LoraConfig --> CreateAdapter["Create LoRA Adapter"]
        Prepare --> CreateAdapter
        
        CreateAdapter --> Train["Train with LoRA"]
        Tokenize --> Train
        
        Train --> SaveAdapter["Save LoRA Adapter"]
    end

    SaveAdapter --> DeployOptions["Deployment Options"]
    DeployOptions --> CLI["Command-line\ngenerate_lora.py"]
    DeployOptions --> Web["Web Interface\ngenerate_lora_web.py"]
    DeployOptions --> VLLM["vLLM Serving"]
```

Sources: [finetune/lora/Others/finetune.py:41-345](), [finetune/lora/Others/README.md:1-52]()

## Supported Models

The KnowLM LoRA fine-tuning implementation supports various language models. Each model requires specific target modules for LoRA adaptation:

| Model | LoRA Target Modules | Description |
|-------|---------------------|-------------|
| Qwen | `["c_attn", "c_proj", "w1", "w2"]` | Attention and projection matrices in Qwen models |
| ChatGLM3 | `["query_key_value"]` | Combined QKV projection in ChatGLM architecture |
| LLaMA/Alpaca | `["q_proj", "v_proj", "k_proj", "o_proj", "gate_proj", "down_proj", "up_proj"]` | Default target modules |

The system matches target modules using string suffix matching, so specifying just the end of the module name is sufficient to capture all related parameters.

Sources: [finetune/lora/Others/finetune.py:27-38](), [finetune/lora/Others/README.md:23-42]()

## Implementation Architecture

The LoRA fine-tuning implementation in KnowLM is built on the PEFT (Parameter-Efficient Fine-Tuning) library from Hugging Face, with customizations for different model architectures.

```mermaid
classDiagram
    class Prompter {
        +generate_prompt(instruction, input, output)
    }
    
    class LoraConfig {
        +r: int
        +lora_alpha: int
        +target_modules: List[str]
        +lora_dropout: float
        +bias: str
        +task_type: TaskType
    }
    
    class TrainingPipeline {
        +tokenize(prompt)
        +generate_and_tokenize_prompt(data_point)
        +train()
    }
    
    class DataProcessor {
        +load_dataset()
        +train_test_split()
        +tokenize_dataset()
    }
    
    TrainingPipeline --> Prompter: uses
    TrainingPipeline --> LoraConfig: configures
    TrainingPipeline --> DataProcessor: processes data
```

Sources: [finetune/lora/Others/finetune.py:167-205](), [finetune/lora/Others/finetune.py:211-219]()

### Core Components

1. **Model Preparation**: The base model is loaded and prepared for 8-bit training to reduce memory footprint.

2. **LoRA Configuration**: A LoRA configuration is created with parameters such as rank, alpha, target modules, and dropout rate.

3. **Data Processing**: The instruction dataset is loaded, processed, and tokenized according to model-specific prompt templates.

4. **Training Loop**: The Transformers Trainer API is used to handle the training process, with gradient accumulation for larger effective batch sizes.

5. **Adapter Saving**: The LoRA adapter is saved separately from the base model for efficient deployment.

Sources: [finetune/lora/Others/finetune.py:138-166](), [finetune/lora/Others/finetune.py:274-308]()

## Environment Setup

Before running LoRA fine-tuning, you need to set up the appropriate environment:

```mermaid
flowchart TB
    Setup["Environment Setup"] --> Conda["Create Conda Environment\npython=3.9"]
    Conda --> PyTorch["Install PyTorch\n1.13.1+cu116"]
    PyTorch --> Dependencies["Install Requirements\nfrom requirements.txt"]
    
    Dependencies --> FlashAttn["Optional: Install Flash Attention 2\n(Recommended for Qwen models)"]
    
    Dependencies --> DownloadModel["Download Pre-trained Model\nfrom Hugging Face"]
```

The system requires Python 3.9, PyTorch, and several additional dependencies. Flash Attention 2 is recommended for Qwen models to improve performance.

Sources: [finetune/lora/Others/README.md:4-17](), [finetune/lora/Others/README_EN.md:4-17]()

## Data Format

The LoRA fine-tuning system expects instruction datasets in a specific JSON format:

```
[
  {"instruction": "Task description", "input": "Input text", "output": "Expected output"},
  {"instruction": "Another task", "input": "Another input", "output": "Another output"},
  ...
]
```

Each entry contains:
- `instruction`: The task description or instruction
- `input`: The input text for the task
- `output`: The expected output text

This format follows the Alpaca instruction dataset convention.

Sources: [finetune/lora/Others/README.md:44-51](), [finetune/lora/Others/README_EN.md:46-52](), [finetune/lora/Others/finetune.py:189-205]()

## Running Fine-tuning

To run LoRA fine-tuning, use the `finetune.py` script with appropriate parameters:

### For Qwen Models:

```bash
CUDA_VISIBLE_DEVICES=0,1,2,3,4,5,6,7 accelerate launch finetune.py \
    --data_path './data/alpaca_data_cleaned.json' \
    --base_model './Qwen-7B' \
    --lora_target_modules '["c_attn", "c_proj", "w1", "w2"]' \
    --prompt_template_name "qwen" \
    --eval_steps 50 \
    --save_steps 50
```

### For ChatGLM3 Models:

```bash
CUDA_VISIBLE_DEVICES=0,1,2,3,4,5,6,7 accelerate launch finetune.py \
    --data_path './data/alpaca_data_cleaned.json' \
    --base_model './chatglm3-6b-base' \
    --lora_target_modules '["query_key_value"]' \
    --prompt_template_name "chatglm3" \
    --eval_steps 50 \
    --save_steps 50
```

Sources: [finetune/lora/Others/README.md:23-42](), [finetune/lora/Others/README_EN.md:24-43]()

## Key Parameters

The fine-tuning process offers several configurable parameters:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `base_model` | (required) | Path to the pre-trained model to fine-tune |
| `data_path` | `./data/` | Path to the instruction dataset |
| `output_dir` | `./checkpoint` | Directory to save the trained adapter |
| `batch_size` | 128 | Global batch size |
| `micro_batch_size` | 4 | Per-device batch size |
| `num_epochs` | 3 | Number of training epochs |
| `learning_rate` | 3e-4 | Learning rate |
| `cutoff_len` | 512 | Maximum token length for inputs |
| `lora_r` | 16 | Rank of the LoRA adapter |
| `lora_alpha` | 32 | Scaling factor for LoRA updates |
| `lora_dropout` | 0.05 | Dropout rate for LoRA layers |
| `lora_target_modules` | (model-specific) | Modules to apply LoRA to |
| `val_set_ratio` | 0.2 | Proportion of data to use for validation |

Sources: [finetune/lora/Others/finetune.py:41-84]()

## Training Logic Flow

The fine-tuning process follows this logical flow:

```mermaid
flowchart TD
    Start["Start Fine-tuning"] --> LoadModel["Load Pre-trained Model"]
    LoadModel --> Tokenizer["Initialize Tokenizer"]
    Tokenizer --> PrepareModel["Prepare Model for 8-bit Training"]
    
    PrepareModel --> ConfigLoRA["Configure LoRA\n(r, alpha, target modules)"]
    ConfigLoRA --> LoadData["Load Instruction Dataset"]
    
    LoadData --> SplitData["Split into Train/Val"]
    SplitData --> TokenizeData["Tokenize with Prompt Templates"]
    
    TokenizeData --> SetupTrainer["Setup Transformers Trainer"]
    SetupTrainer --> DisableCache["Disable Model Cache"]
    DisableCache --> StartTraining["Start Training Loop"]
    
    StartTraining --> SaveAdapter["Save LoRA Adapter"]
    SaveAdapter --> End["End Fine-tuning"]
```

Sources: [finetune/lora/Others/finetune.py:86-345]()

## Memory Optimizations

The system includes several optimizations to reduce memory usage during fine-tuning:

1. **8-bit Training**: Models are loaded in 8-bit precision to reduce memory consumption.

2. **Gradient Accumulation**: Gradients are accumulated across multiple forward passes before updating weights, enabling larger effective batch sizes.

3. **Distributed Training**: Support for multi-GPU training via Accelerate library, with options for DDP (Distributed Data Parallel).

4. **Checkpoint Management**: Only a limited number of checkpoints are kept during training to save disk space, while ensuring the best model is always preserved.

Sources: [finetune/lora/Others/finetune.py:114-124](), [finetune/lora/Others/finetune.py:140-144](), [finetune/lora/Others/finetune.py:279-282]()

## Model-Specific Considerations

Different model architectures require specific handling in the fine-tuning process:

### Qwen Models

- Uses EOD token as padding token
- Supports Flash Attention 2 for improved performance
- Target modules are attention and projection matrices

### ChatGLM3 Models

- Uses `<unk>` as padding token
- Target module is the fused query-key-value projection

The system automatically detects the model architecture and applies the appropriate configuration.

Sources: [finetune/lora/Others/finetune.py:153-165](), [finetune/lora/Others/README.md:11-16]()

## Integration with Inference

After fine-tuning, the LoRA adapters can be deployed for inference using various methods in the KnowLM framework:

```mermaid
flowchart TB
    subgraph "Inference with LoRA"
        BaseModel["Base Model"] --> LoadBase["Load Base Model"]
        LoRAAdapter["LoRA Adapter"] --> LoadAdapter["Load LoRA Adapter"]
        
        LoadBase --> Merge["Merge Base Model and Adapter"]
        LoadAdapter --> Merge
        
        Merge --> Inference["Run Inference"]
        
        Inference --> CLI["Command-line Interface\n(generate_lora.py)"]
        Inference --> WebUI["Web Interface\n(generate_lora_web.py)"]
        Inference --> VLLM["vLLM Optimized Serving\n(launch_vllm.py)"]
    end
```

The fine-tuned models can be used via:
- Command-line interface (see [Command-line Inference](#5.1))
- Web interface (see [Web Interface](#5.2))
- vLLM high-performance serving (see [vLLM Serving](#5.3))

Sources: [finetune/lora/Others/finetune.py:343-345]()

## Known Limitations

The current implementation has a few limitations to be aware of:

1. Single-turn dialogue only: The system is designed for single-turn dialogue contexts, not multi-turn conversations.

2. Memory constraints: Large models may require multiple GPUs or special hardware configurations.

3. Model compatibility: Not all models are supported; the system is optimized for Qwen, ChatGLM, and LLaMA-based architectures.

Sources: [finetune/lora/Others/README.md:20](), [finetune/lora/Others/README_EN.md:21]()

## Further Resources

- For information about the KnowLM base models, see [Model Zoo](#3)
- For deployment options, see [Inference and Deployment](#5)
- For knowledge enhancement capabilities, see [Knowledge Enhancement](#6)

---

# Page: Inference and Deployment

# Inference and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [inference/README.md](inference/README.md)
- [inference/README_EN.md](inference/README_EN.md)
- [tools/export_hf_checkpoint.py](tools/export_hf_checkpoint.py)

</details>



This page documents the various methods for inferencing with and deploying KnowLM models. It covers command-line interfaces, web-based interfaces, and optimized vLLM serving for production environments. For information about the training pipeline, see [Training Pipeline](#4).

## Overview

KnowLM supports multiple inference and deployment methods to accommodate different use cases, from single-user experimentation to production-scale deployments. The framework provides flexibility in how models are loaded, accessed, and optimized for inference.

```mermaid
flowchart TD
    subgraph "Inference Methods"
        CLI["Command-line Interface"]
        Web["Web Interface"]
        VLLM["vLLM API Server"]
    end
    
    subgraph "Model Types"
        Base["Base Models<br>e.g., knowlm-13b-base"]
        FT["Fine-tuned Models<br>e.g., knowlm-13b-zhixi"]
        Lora["LoRA Models<br>e.g., knowlm-13b-ie"]
    end
    
    subgraph "Hardware Configurations"
        Single["Single GPU"]
        Multi["Multi-GPU<br>--multi_gpu"]
        Tensor["Tensor Parallelism<br>--tensor-parallel-size"]
    end
    
    Base --> CLI
    FT --> CLI
    Lora --> CLI
    
    Base --> Web
    FT --> Web
    Lora --> Web
    
    Base --> VLLM
    FT --> VLLM
    Lora --> |"Requires merging<br>with base model"| VLLM
    
    CLI --> Single
    CLI --> Multi
    Web --> Single
    Web --> Multi
    VLLM --> Single
    VLLM --> Tensor
```

Sources: [README.md:160-248]()

## Command-line Inference

The command-line interface provides a simple way to interact with KnowLM models directly from the terminal. This approach is suitable for quick testing and batch processing scenarios.

### For Base and Fine-tuned Models

For base models (e.g., `knowlm-13b-base-v1.0`) or fully fine-tuned models, use the `generate_finetune.py` script:

```bash
# Interactive mode
python examples/generate_finetune.py --base_model zjunlp/knowlm-13b-base-v1.0 --interactive

# Multi-GPU mode
CUDA_VISIBLE_DEVICES=0,1,2 python examples/generate_finetune.py --base_model zjunlp/knowlm-13b-base-v1.0 --interactive --multi_gpu
```

### For LoRA Models

For LoRA models (e.g., `knowlm-13b-zhixi` or `knowlm-13b-ie`), use the `generate_lora.py` script:

```bash
# Run with specific case types
python examples/generate_lora.py --base_model zjunlp/knowlm-13b-zhixi --run_ie_cases
python examples/generate_lora.py --base_model zjunlp/knowlm-13b-zhixi --run_general_cases
```

Sources: [README.md:134-157](), [README.md:163-178]()

## Web Interface

The web interface provides a more user-friendly way to interact with KnowLM models, offering graphical controls to adjust generation parameters and visualize outputs.

```mermaid
flowchart LR
    subgraph "Web Interface Components"
        UI["Gradio UI"]
        ModelLoader["Model Loader"]
        Params["Generation Parameters<br>- temperature<br>- top_k<br>- top_p<br>- max_length"]
        Output["Text Output"]
    end
    
    User["User"] --> |"Input text"| UI
    UI --> |"Load model"| ModelLoader
    ModelLoader --> |"Configure"| Params
    Params --> |"Generate text"| Output
    Output --> UI
    UI --> User
```

### For Base and Fine-tuned Models

For base or fully fine-tuned models, use the `generate_finetune_web.py` script:

```bash
# Single GPU
python examples/generate_finetune_web.py --base_model zjunlp/knowlm-13b-base-v1.0

# Multi-GPU
CUDA_VISIBLE_DEVICES=0,1,2 python examples/generate_finetune_web.py --base_model zjunlp/knowlm-13b-base-v1.0 --multi_gpu
```

### For LoRA Models

For LoRA models, use the `generate_lora_web.py` script:

```bash
# Single GPU
python examples/generate_lora_web.py --base_model zjunlp/knowlm-13b-zhixi

# Multi-GPU
CUDA_VISIBLE_DEVICES=0,1,2 python examples/generate_lora_web.py --base_model zjunlp/knowlm-13b-zhixi --multi_gpu
```

The web interface provides input fields for both "instruction" (required) and "input" (optional), along with adjustable generation parameters for controlling output quality and diversity.

Sources: [README.md:180-216]()

### Generation Parameter Guidelines

Depending on your task requirements, different generation parameters may be optimal:

1. For creative tasks:
   - Higher `temperature` (e.g., 0.7-1.0)
   - Higher `top_p` (e.g., 0.9-1.0)
   - Higher `top_k` (e.g., 50-100)

2. For information extraction and factual tasks:
   - Lower `temperature` (e.g., 0.1-0.5)
   - Lower `top_p` (e.g., 0.7-0.9)
   - Consider using beam search with moderate `num_beam` (e.g., 4-8)

Sources: [README.md:220-224]()

## vLLM Serving

vLLM is an optimized serving framework for large language models that significantly improves inference throughput and reduces latency. KnowLM integrates vLLM to provide an efficient API service for production environments.

```mermaid
flowchart TD
    subgraph "vLLM Architecture"
        API["HTTP API Server<br>launch_vllm.py"]
        Engine["vLLM Engine"]
        Cache["Paged KV Cache"]
        BlockManager["Block Manager"]
        Workers["GPU Worker(s)"]
    end
    
    subgraph "Client Interactions"
        Client["HTTP Client"]
        Request["JSON Request<br>{instruction, input, parameters}"]
        Response["JSON Response<br>{generated_text, num_tokens, error}"]
    end
    
    Client --> |"POST /generate"| Request
    Request --> API
    API --> Engine
    Engine --> Cache
    Engine --> BlockManager
    BlockManager --> Workers
    Workers --> Engine
    Engine --> Response
    Response --> Client
```

Sources: [inference/README.md:1-22](), [inference/README_EN.md:1-22](), [README.md:226-258]()

### Setup Requirements

1. Install vLLM (currently supporting version 0.1.2):
   ```bash
   pip install vllm==0.1.2
   ```

2. For LoRA models, merge the base model and LoRA weights:
   ```bash
   python tools/export_hf_checkpoint.py \
       --base_model data/zhixi-13b \
       --lora_model data/zhixi-13b-lora \
       --output_dir data/zhixi-13b-merged
   ```

Sources: [inference/README.md:6-17](), [inference/README_EN.md:6-17](), [tools/export_hf_checkpoint.py:10-55]()

### Launching vLLM API Server

Launch the vLLM API server with the following command:

```bash
CUDA_VISIBLE_DEVICES=1,2 python inference/launch_vllm.py \
    --port 8090 \
    --model data/zhixi-13B \
    --use-np-weights \
    --max-num-batched-tokens 8000 \
    --dtype half \
    --tensor-parallel-size 2 \
    --template_path finetune/lora/templates/alpaca.json
```

Key parameters:
- `--port`: The HTTP port for the API server
- `--model`: Path to the model weights
- `--max-num-batched-tokens`: Controls batch processing capacity
- `--tensor-parallel-size`: Number of GPUs for tensor parallelism
- `--template_path`: Path to prompt template configuration

Sources: [inference/README.md:20-36](), [inference/README_EN.md:19-36](), [README.md:230-240]()

### Using the API

Once the server is running, you can interact with it using HTTP requests:

```bash
curl -X POST "http://127.0.0.1:8090/generate" \
  -H 'Content-Type: application/json' \
  -d '{"instruction": "你好", "input": "", "parameters": {"top_p": 0.7, "max_tokens": 256}}'
```

The API will respond with a JSON object containing the generated text:

```json
{
  "generated_text":"你好，很高兴见到你。我是一个人工智能助手，可以帮助你解决问题和提供信息。有什么我可以帮助你的吗？</s>",
  "num_output_tokens_cf":65,
  "error":null
}
```

Sources: [README.md:242-258]()

## Multi-GPU Inference Strategies

KnowLM supports multiple strategies for utilizing multiple GPUs during inference, which can be crucial for large models or high-throughput requirements.

```mermaid
flowchart LR
    subgraph "Multi-GPU Strategies"
        MGLOAD["Multi-GPU Loading<br>--multi_gpu"]
        TP["Tensor Parallelism<br>--tensor-parallel-size"]
    end
    
    subgraph "Usage Scenarios"
        SingleGPUMem["Single GPU<br>Memory Insufficient"]
        HighThroughput["High Throughput<br>Requirements"]
    end
    
    SingleGPUMem --> MGLOAD
    HighThroughput --> TP
    
    MGLOAD --> |"Command-line<br>Web Interface"| CLI_WEB["generate_finetune.py<br>generate_lora_web.py"]
    TP --> |"vLLM"| VLLM_API["launch_vllm.py"]
```

### Multi-GPU Loading

When a single GPU lacks sufficient memory to load the entire model, you can distribute the model across multiple GPUs:

```bash
# Command-line with multi-GPU loading
CUDA_VISIBLE_DEVICES=0,1,2 python examples/generate_finetune.py --base_model zjunlp/knowlm-13b-base-v1.0 --interactive --multi_gpu --allocate [10,10,10]

# Web interface with multi-GPU loading
CUDA_VISIBLE_DEVICES=0,1,2 python examples/generate_lora_web.py --base_model zjunlp/knowlm-13b-zhixi --multi_gpu --allocate [10,10,10]
```

The optional `--allocate` parameter specifies GPU memory allocation in GB.

### Tensor Parallelism with vLLM

For production deployments requiring high throughput, vLLM supports tensor parallelism:

```bash
# vLLM with tensor parallelism across 2 GPUs
CUDA_VISIBLE_DEVICES=1,2 python inference/launch_vllm.py \
    --model data/zhixi-13B \
    --tensor-parallel-size 2 \
    --port 8090
```

Setting `--tensor-parallel-size 1` disables tensor parallelism and runs on a single GPU.

Sources: [README.md:175-178](), [README.md:188-191](), [README.md:207-209](), [inference/README.md:20-22](), [inference/README_EN.md:20-22]()

## Table of Inference Methods and Their Capabilities

| Method | Script | Model Types | Multi-GPU Support | Use Cases |
|--------|--------|-------------|-------------------|-----------|
| Command-line (Interactive) | `generate_finetune.py` | Base, Fine-tuned | ✅ (`--multi_gpu`) | Quick testing, Batch processing |
| Command-line (Batch) | `generate_lora.py` | LoRA | ✅ (`--multi_gpu`) | Batch testing, Custom cases |
| Web Interface (Base) | `generate_finetune_web.py` | Base, Fine-tuned | ✅ (`--multi_gpu`) | Interactive exploration |
| Web Interface (LoRA) | `generate_lora_web.py` | LoRA | ✅ (`--multi_gpu`) | Interactive exploration |
| vLLM API Server | `launch_vllm.py` | All (LoRA requires merging) | ✅ (Tensor Parallelism) | Production deployment, High throughput |

Sources: [README.md:134-258]()

## Information Extraction Prompting

For specialized tasks like information extraction, KnowLM provides optimized prompting templates. When using the command-line or web interfaces, follow these guidelines:

1. For information extraction tasks, enter the instruction in the `instruction` field and the text to be processed in the `input` field.
2. Use the provided templates in `examples/ie_prompt.py` for tasks like named entity recognition (NER), relation extraction (RE), and event extraction (EE).
3. For best results with information extraction, use lower temperature and top-p values.

Sample prompting patterns are available in the [Information Extraction Prompt](#1.3) section of the documentation.

Sources: [README.md:216-217](), [README.md:260-264]()

## Lightweight Deployment with llama.cpp

For environments with limited GPU resources, KnowLM models can be quantized and deployed using llama.cpp:

1. Download the model:
   ```bash
   python tools/download.py --specify --download_path ./your/path --repo_name zjunlp/knowlm-13b-zhixi
   ```

2. Follow the llama.cpp documentation to quantize and run the model with reduced precision.

This approach enables deployment on consumer-grade hardware or in environments with limited computational resources.

Sources: [README.md:266-273]()

## Troubleshooting and FAQ

When encountering issues with model deployment or inference, consider the following:

1. **Memory errors**: Try using multi-GPU loading or reduce batch sizes.
2. **Generation quality issues**: Adjust generation parameters based on task requirements.
3. **vLLM compatibility**: Ensure you're using the supported vLLM version (0.1.2).
4. **Model merging**: For LoRA models with vLLM, verify that models are properly merged.

For additional assistance, refer to the [FAQ](#6) section or submit an issue on the GitHub repository.

Sources: [README.md:31]()

---

# Page: Command-line Inference

# Command-line Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [examples/generate_finetune.py](examples/generate_finetune.py)
- [examples/generate_finetune_web.py](examples/generate_finetune_web.py)
- [examples/generate_lora.py](examples/generate_lora.py)

</details>



This page documents how to use KnowLM's command-line inference tools for generating text with pre-trained or fine-tuned KnowLM models. Command-line inference is ideal for testing model capabilities, batch processing, and scripted applications. For web-based interfaces, see [Web Interface](#5.2), and for deploying models as API services, see [vLLM Serving](#5.3).

## Overview

The KnowLM framework provides two primary command-line utilities for model inference:

1. `generate_finetune.py` - For using base models or fully fine-tuned models
2. `generate_lora.py` - For using models fine-tuned with LoRA (Low-Rank Adaptation)

These utilities allow you to test models, run batch inference, or interact with models in a conversational manner.

```mermaid
flowchart TD
    subgraph "Command-line Inference"
        direction LR
        User["User Input"] --> GenFT["generate_finetune.py"]
        User --> GenLora["generate_lora.py"]
        
        GenFT --> BaseModel["Base/Full Models"]
        GenLora --> LoraModel["LoRA-tuned Models"]
        
        BaseModel --> Output["Text Output"]
        LoraModel --> Output
    end
```

Sources: [examples/generate_finetune.py](), [examples/generate_lora.py]()

## Installation Prerequisites

Before using the command-line inference tools, ensure that you have:

1. Installed KnowLM as per the environment configuration instructions
2. Downloaded the necessary model files 
3. Have sufficient GPU memory (or configured for multi-GPU usage)

## Using generate_finetune.py

The `generate_finetune.py` script is used for inference with base models like `knowlm-13b-base-v1.0` or other fully fine-tuned models.

### Basic Usage

```bash
python examples/generate_finetune.py --base_model zjunlp/knowlm-13b-base-v1.0
```

This command runs a set of predefined test cases and generates outputs using default parameters.

### Interactive Mode

For conversational interaction:

```bash
python examples/generate_finetune.py --base_model zjunlp/knowlm-13b-base-v1.0 --interactive
```

This allows you to repeatedly input prompts and see the model's generated responses.

### Key Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--base_model` | Path or HF identifier for the model | Required |
| `--interactive` | Enable interactive mode | False |
| `--max_new_tokens` | Maximum number of tokens to generate | 512 |
| `--temperature` | Controls randomness (higher = more random) | 0.3 |
| `--num_beams` | Number of beams for beam search | 3 |
| `--top_p` | Nucleus sampling parameter | 0.75 |
| `--top_k` | Top-k sampling parameter | 40 |
| `--repetition_penalty` | Penalty for repeating tokens | 1.6 |
| `--multi_gpu` | Enable multi-GPU inference | False |
| `--allocate` | Memory allocation for multiple GPUs | None |

Sources: [examples/generate_finetune.py:46-58]()

## Using generate_lora.py

The `generate_lora.py` script is designed for inference with models that have been fine-tuned using LoRA, such as `knowlm-13b-zhixi` or `knowlm-13b-ie`. It supports specific testing modes for different capabilities.

### General Capabilities Testing

```bash
python examples/generate_lora.py --base_model zjunlp/knowlm-13b-zhixi --run_general_cases
```

This evaluates the model on a predefined set of prompts designed to test general capabilities like creativity, knowledge, and reasoning.

### Information Extraction Testing

```bash
python examples/generate_lora.py --base_model zjunlp/knowlm-13b-ie --run_ie_cases
```

This evaluates the model specifically on information extraction tasks, such as named entity recognition, relation extraction, and event extraction.

### Key Parameters

The parameters are similar to `generate_finetune.py` with some additions:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--run_general_cases` | Test general capabilities | False |
| `--run_ie_cases` | Test information extraction capabilities | False |
| `--prompt_template` | Path to prompt template JSON | "finetune/lora/knowlm/templates/alpaca.json" |

Sources: [examples/generate_lora.py:89-104]()

## Inference Pipeline

The following diagram shows the internal flow of the command-line inference process:

```mermaid
flowchart LR
    subgraph "Command-line Inference Pipeline"
        direction TB
        Input["User Input"] --> TokenizeInput["Tokenize Input"]
        TokenizeInput --> ModelInference["Model Inference"]
        ModelInference --> Decoding["Text Decoding"]
        Decoding --> Output["Generated Text"]
        
        subgraph "Generation Parameters"
            Temperature["Temperature"]
            TopP["Top_p"]
            TopK["Top_k"]
            NumBeams["Num_beams"]
            RepPenalty["Repetition_penalty"]
            MaxTokens["Max_new_tokens"]
        end
        
        Generation["GenerationConfig"] --> ModelInference
        Temperature --> Generation
        TopP --> Generation
        TopK --> Generation
        NumBeams --> Generation
        RepPenalty --> Generation
        MaxTokens --> ModelInference
    end
```

Sources: [examples/generate_finetune.py:106-137](), [examples/generate_lora.py:178-218]()

## Model Loading Options

KnowLM supports several loading options to accommodate different hardware configurations:

### Full Precision (FP16)

Default loading that provides balance between speed and memory usage:

```bash
python examples/generate_finetune.py --base_model zjunlp/knowlm-13b-base-v1.0
```

### 8-bit Quantization

Reduces memory requirements at some cost to quality:

```bash
python examples/generate_finetune.py --base_model zjunlp/knowlm-13b-base-v1.0 --load_8bit
```

### 4-bit Quantization

Further reduces memory requirements:

```bash
python examples/generate_finetune.py --base_model zjunlp/knowlm-13b-base-v1.0 --load_4bit
```

### Multi-GPU Inference

Distributes model across multiple GPUs:

```bash
CUDA_VISIBLE_DEVICES=0,1,2 python examples/generate_finetune.py --base_model zjunlp/knowlm-13b-base-v1.0 --multi_gpu
```

You can also specify memory allocation per GPU:

```bash
CUDA_VISIBLE_DEVICES=0,1,2 python examples/generate_finetune.py --base_model zjunlp/knowlm-13b-base-v1.0 --multi_gpu --allocate [10,10,10]
```

Sources: [examples/generate_finetune.py:64-92](), [examples/generate_lora.py:121-164]()

## Controlling Generation Parameters

The command-line tools offer extensive control over generation parameters, which can significantly impact the quality and characteristics of the generated text:

```mermaid
flowchart TB
    subgraph "Generation Parameter Effects"
        direction LR
        Temp["Temperature"] --> |"Higher"| RandomOutput["More Random/Creative"]
        Temp --> |"Lower"| DeterministicOutput["More Deterministic/Focused"]
        
        TopP["Top-p"] --> |"Higher"| DiverseVocab["More Diverse Vocabulary"]
        TopP --> |"Lower"| ConservativeVocab["More Conservative Vocabulary"]
        
        Beams["Num_beams"] --> |"Higher"| HigherQuality["Higher Quality/More Coherent"]
        Beams --> |"Lower"| FasterGeneration["Faster Generation"]
        
        RepPenalty["Repetition_penalty"] --> |"Higher"| LessRepetition["Less Repetition"]
        RepPenalty --> |"Lower"| MoreRepetition["More Natural Repetition"]
    end
```

### Parameter Recommendations by Task

Different tasks benefit from different parameter settings:

| Task Type | Temperature | Top_p | Num_beams | Repetition_penalty |
|-----------|-------------|-------|-----------|-------------------|
| Information Extraction | 0.2 | 0.75 | 2-4 | 1.3 |
| Creative Writing | 0.5-0.8 | 0.9 | 1-2 | 1.1 |
| Factual QA | 0.1-0.3 | 0.75 | 3-4 | 1.5 |
| Translation | 0.2 | 0.8 | 4 | 1.3 |
| Code Generation | 0.2 | 0.75 | 4 | 1.3 |

Sources: [examples/generate_lora.py:67-75]()

## Information Extraction Prompting

For information extraction tasks, special prompt formats are often helpful. The `generate_lora.py` script includes several example prompts:

### Named Entity Recognition

```
从给定的文本中提取出可能的实体和实体类型，可选的实体类型为['地点', '人名']，以（实体，实体类型）的格式回答。
```

### Relation Extraction

```
我希望你根据关系列表从给定的输入中抽取所有可能的关系三元组，并以JSON字符串[{'head':'', 'relation':'', 'tail':''}, ]的格式回答，relation可从列表['位于', '别名', '朋友', '父亲', '女儿']中选取。
```

### Event Extraction

```
我将给你个输入，请根据事件类型列表：['旅游行程']，论元角色列表：['旅游地点', '旅游时间', '旅游人员']，从输入中抽取出可能包含的事件，并以(事件触发词,事件类型,[(事件论元,论元角色)])的形式回答。
```

Sources: [examples/generate_lora.py:79-86]()

## Examples

### Basic Example with Default Parameters

```bash
python examples/generate_finetune.py --base_model zjunlp/knowlm-13b-base-v1.0 --interactive
```

```
Input: 自然语言处理是
Output: 自然语言处理是计算机科学的一个分支，它研究如何从自然语言中抽取出有意义的信息。自然语言处理包括词法分析、句法分析、语义分析、语音识别和机器翻译等。自然语言处理的目标是使计算机能够像人类一样理解自然语言。
```

### Information Extraction Example

```bash
python examples/generate_lora.py --base_model zjunlp/knowlm-13b-ie --run_ie_cases
```

This will run a set of information extraction test cases against the model.

### Customizing Generation Parameters

```bash
python examples/generate_finetune.py --base_model zjunlp/knowlm-13b-base-v1.0 --interactive --temperature 0.7 --num_beams 2 --repetition_penalty 1.1
```

This configuration would produce more creative and diverse outputs.

Sources: [examples/generate_finetune.py:140-155](), [examples/generate_lora.py:220-228]()

## Troubleshooting

### Out of Memory Errors

If you encounter out-of-memory errors:

1. Try quantization with `--load_8bit` or `--load_4bit`
2. Use multi-GPU inference with `--multi_gpu`
3. Reduce batch size or model size
4. Reduce `max_new_tokens` to generate shorter responses

### Model Loading Issues

If the model fails to load:

1. Ensure the model path or Hugging Face ID is correct
2. Check if your environment has the required dependencies
3. Verify you have sufficient disk space for model files

### Slow Inference

To speed up inference:

1. Reduce `num_beams` (beam search is computationally expensive)
2. Lower `max_new_tokens` if you don't need long responses
3. Consider using [vLLM Serving](#5.3) for optimized inference

## Conclusion

The command-line inference tools in KnowLM provide flexible and powerful ways to generate text with various models. By understanding and adjusting the generation parameters, you can optimize the model's output for specific tasks. For production deployments or serving multiple users, consider using the [Web Interface](#5.2) or [vLLM Serving](#5.3) capabilities.

---

# Page: Web Interface

# Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [assets/finetune_web.jpg](assets/finetune_web.jpg)
- [assets/lora_web.png](assets/lora_web.png)
- [examples/generate_finetune_web.py](examples/generate_finetune_web.py)
- [examples/generate_lora.py](examples/generate_lora.py)
- [examples/generate_lora_web.py](examples/generate_lora_web.py)
- [examples/multi_gpu_inference.py](examples/multi_gpu_inference.py)

</details>



This document describes the web-based interfaces for interacting with KnowLM models. The web interfaces provide an intuitive way to generate text using various KnowLM models through a browser, without requiring command-line knowledge. For information about command-line inference, see [Command-line Inference](#5.1).

## Overview

KnowLM provides two primary web interfaces:
1. **LoRA Web Interface** (`generate_lora_web.py`) - For interacting with KnowLM models that use LoRA fine-tuning.
2. **Finetune Web Interface** (`generate_finetune_web.py`) - For interacting with KnowLM models that are fully fine-tuned.

Both interfaces are built using Gradio, a Python library that allows for rapid creation of customizable web interfaces for machine learning models.

Sources: [examples/generate_lora_web.py:1-302](), [examples/generate_finetune_web.py:1-168]()

## Architecture

The web interfaces share a similar architecture that integrates user input, model inference, and result presentation in a unified web UI.

```mermaid
graph TD
    User["User"] --> WebUI["Web Interface"]
    WebUI --> ModelLoading["Model Loading"]
    WebUI --> GradioInterface["Gradio Interface gr.Interface()"]
    
    subgraph "Model Loading"
        ModelLoading --> SingleGPU["Single GPU Mode"]
        ModelLoading --> MultiGPU["Multi-GPU Mode"]
        SingleGPU --> AutoModel["AutoModelForCausalLM.from_pretrained()"]
        MultiGPU --> GetModel["get_tokenizer_and_model()"]
    end
    
    GradioInterface --> InputComponents["Input Components"]
    GradioInterface --> OutputComponents["Output Component (gr.Textbox)"]
    GradioInterface --> EvaluateFunction["evaluate() Function"]
    
    EvaluateFunction --> ProcessInput["Process Input Arguments"]
    ProcessInput --> GeneratePrompt["prompter.generate_prompt()"]
    GeneratePrompt --> TokenizeInput["tokenizer(prompt)"]
    TokenizeInput --> ConfigureGeneration["Create GenerationConfig"]
    ConfigureGeneration --> GenerateText["model.generate()"]
    GenerateText --> DecodeOutput["tokenizer.decode()"]
    DecodeOutput --> FormatResponse["prompter.get_response()"]
    FormatResponse --> ReturnOutput["Return Formatted Output"]
    ReturnOutput --> OutputComponents
```

Sources: [examples/generate_lora_web.py:36-128](), [examples/generate_lora_web.py:129-240](), [examples/generate_finetune_web.py:26-120]()

## User Interaction Flow

The following diagram illustrates how a user interacts with the web interface from input to output:

```mermaid
sequenceDiagram
    participant User
    participant WebUI as "Web Interface"
    participant Evaluate as "evaluate()"
    participant Prompter as "prompter"
    participant Tokenizer as "tokenizer"
    participant Model as "model"
    
    User->>WebUI: Access web interface
    WebUI->>User: Display input form
    User->>WebUI: Enter instruction/prompt
    User->>WebUI: Adjust generation parameters
    User->>WebUI: Submit
    WebUI->>Evaluate: Call evaluate() with inputs
    Evaluate->>Prompter: Generate prompt from inputs
    Prompter->>Evaluate: Return formatted prompt
    Evaluate->>Tokenizer: Tokenize prompt
    Tokenizer->>Evaluate: Return input_ids
    Evaluate->>Evaluate: Create GenerationConfig
    Evaluate->>Model: Call model.generate()
    
    alt Stream Output Enabled
        Model->>Evaluate: Stream tokens one by one
        loop For each token
            Evaluate->>Tokenizer: Decode token
            Tokenizer->>Evaluate: Return partial text
            Evaluate->>Prompter: Extract response
            Prompter->>Evaluate: Return formatted partial response
            Evaluate->>WebUI: Yield partial result
            WebUI->>User: Update displayed text
        end
    else Stream Output Disabled
        Model->>Evaluate: Return complete sequences
        Evaluate->>Tokenizer: Decode complete output
        Tokenizer->>Evaluate: Return decoded text
        Evaluate->>Prompter: Extract response
        Prompter->>Evaluate: Return formatted response
        Evaluate->>WebUI: Yield complete result
        WebUI->>User: Display complete text
    end
```

Sources: [examples/generate_lora_web.py:129-240](), [examples/generate_finetune_web.py:86-120]()

## Web Interface Components

The web interfaces provide various input components that allow users to customize text generation:

### LoRA Web Interface (generate_lora_web.py)

The LoRA web interface is dynamic and adapts based on the model type through the `Web` utility class:

```python
web_config = Web.get_ui(model_tag)
```

Different models (like 'zhixi' or 'oneke') have different UI configurations, which may include:

- Input text areas for instructions and context
- Schema input for information extraction tasks
- System prompt for controlling model behavior
- Various sliders for generation parameters

Sources: [examples/generate_lora_web.py:106-114](), [examples/generate_lora_web.py:243-285]()

### Finetune Web Interface (generate_finetune_web.py)

The Finetune web interface has a simpler, fixed layout:

| Component | Type | Description |
|-----------|------|-------------|
| Prompt | Text Box | Input area for entering prompts |
| Temperature | Slider (0-1) | Controls randomness of output |
| Top p | Slider (0-1) | Controls probability distribution |
| Top k | Slider (0-100) | Limits token selection to top k |
| Beams | Slider (1-4) | Number of beams for beam search |
| Max tokens | Slider (1-2000) | Maximum number of tokens to generate |
| Repetition Penalty | Slider (1-2) | Discourage repetition in output |

Sources: [examples/generate_finetune_web.py:121-156]()

## Generation Parameters

Both web interfaces allow users to adjust the following text generation parameters:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| Temperature | Controls randomness (higher = more random) | 0.3-0.4 |
| Top p | Nucleus sampling probability threshold | 0.75 |
| Top k | Number of highest probability tokens to consider | 40 |
| Num beams | Number of beams for beam search generation | 2-3 |
| Max new tokens | Maximum number of tokens to generate | 512 |
| Repetition penalty | Penalty for repeating tokens | 1.3-1.6 |
| Stream output | Whether to stream tokens as they're generated | False |

These parameters are passed to the `GenerationConfig` object, which is then used to control the text generation process.

Sources: [examples/generate_lora_web.py:178-186](), [examples/generate_finetune_web.py:98-104]()

## Multi-GPU Support

Both web interfaces support running on multiple GPUs to speed up inference for large models. This is implemented through the `multi_gpu_inference.py` utility:

```mermaid
graph TD
    Main["main()"] --> CheckMultiGPU{"multi_gpu == True?"}
    CheckMultiGPU -- Yes --> GetModelTokenizer["get_tokenizer_and_model()"]
    CheckMultiGPU -- No --> SingleGPULoad["Load model on single GPU"]
    
    GetModelTokenizer --> InitEmpty["init_empty_weights()"]
    InitEmpty --> InferDeviceMap["infer_auto_device_map()"]
    InferDeviceMap --> LoadCheckpoint["load_checkpoint_and_dispatch()"]
    
    subgraph "multi_gpu_inference.py"
        GetModelTokenizer
        InitEmpty
        InferDeviceMap
        LoadCheckpoint
    end
    
    LoadCheckpoint --> Model["Return model, tokenizer"]
    SingleGPULoad --> Model
```

The multi-GPU support works by:
1. Creating an empty model structure
2. Inferring an optimal device map for the model across available GPUs
3. Loading the model weights according to this device map
4. Using tensor parallelism to distribute computation

Sources: [examples/generate_lora_web.py:58-60](), [examples/multi_gpu_inference.py:24-66]()

## Starting the Web Interfaces

The web interfaces can be started with the following commands:

### LoRA Web Interface

```bash
# Single GPU
python examples/generate_lora_web.py --base_model zjunlp/knowlm-13b-zhixi

# Multi-GPU
CUDA_VISIBLE_DEVICES=0,1,2,3 python examples/generate_lora_web.py \
    --base_model zjunlp/knowlm-13b-zhixi --multi_gpu --allocate [5,10,8,10]
```

### Finetune Web Interface

```bash
# Single GPU
python examples/generate_finetune_web.py --base_model zjunlp/knowlm-13b-base-v1.0

# Multi-GPU
CUDA_VISIBLE_DEVICES=0,1,2,3 python examples/generate_finetune_web.py \
    --base_model zjunlp/knowlm-13b-base-v1.0 --multi_gpu --allocate [5,10,8,10]
```

Sources: [examples/generate_lora_web.py:288-301](), [examples/generate_finetune_web.py:161-168]()

## Interface Appearance

The web interfaces provide a clean and simple UI that includes:
- Input areas for instructions/prompts
- Sliders for adjusting generation parameters
- An output area for displaying generated text

Here's an example screenshot of the interface:

![Finetune Web Interface](assets/finetune_web.jpg)

Sources: [assets/finetune_web.jpg]()

## Implementation Details

### Text Generation Process

The text generation process follows these steps:

1. The user input is processed and formatted using the `Prompter` class
2. The formatted prompt is tokenized using the model's tokenizer
3. A `GenerationConfig` object is created with the user-specified parameters
4. The model generates text using the configuration
5. The generated text is decoded back to natural language
6. The response is extracted and formatted using the `Prompter` class
7. The formatted response is displayed to the user

For streaming output, a special callback-based approach is used to return tokens as they're generated:

```python
def generate_with_callback(callback=None, **kwargs):
    kwargs.setdefault(
        "stopping_criteria", transformers.StoppingCriteriaList()
    )
    kwargs["stopping_criteria"].append(
        Stream(callback_func=callback)
    )
    with torch.no_grad():
        model.generate(**kwargs)
```

Sources: [examples/generate_lora_web.py:201-214](), [examples/generate_lora_web.py:129-240]()

### Command-Line Arguments

Both web interfaces accept several command-line arguments:

| Argument | Description | Default |
|----------|-------------|---------|
| `--load_8bit` | Whether to load the model in 8-bit precision | False |
| `--load_4bit` | Whether to load the model in 4-bit precision | False |
| `--base_model` | Path to the base model to load | None (Required) |
| `--model_tag` | Type of model ('zhixi', 'oneke', etc.) | Auto-detected |
| `--server_name` | Server address to listen on | "0.0.0.0" |
| `--share_gradio` | Whether to create a public link | False |
| `--multi_gpu` | Whether to use multiple GPUs | False |
| `--allocate` | GPU memory allocation for multi-GPU mode | None |

Sources: [examples/generate_lora_web.py:36-46](), [examples/generate_finetune_web.py:26-39]()

## Summary

The web interfaces in KnowLM provide an easy-to-use way to interact with the various models in the KnowLM ecosystem. The interfaces support advanced features like multi-GPU inference and streaming output, making them suitable for both exploration and production use cases. By providing intuitive controls for generation parameters, they allow users to fine-tune the output to their specific needs.

---

# Page: vLLM Serving

# vLLM Serving

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [inference/README.md](inference/README.md)
- [inference/README_EN.md](inference/README_EN.md)
- [inference/launch_vllm.py](inference/launch_vllm.py)
- [inference/llm_engine.py](inference/llm_engine.py)
- [inference/utils.py](inference/utils.py)
- [tools/export_hf_checkpoint.py](tools/export_hf_checkpoint.py)

</details>



## Overview

This document describes how to deploy KnowLM models as an API service using vLLM for efficient inference. vLLM is a framework that enables fast, efficient LLM inference by implementing optimizations like continuous batching and PagedAttention for better memory management. In the KnowLM ecosystem, vLLM serves as the high-performance inference backend for production deployments.

For information about other deployment methods, see [Command-line Inference](#5.1) and [Web Interface](#5.2).

Sources: [inference/README.md:1-4](), [inference/README_EN.md:1-3]()

## Architecture

The vLLM serving system in KnowLM consists of several components working together to provide efficient model inference as an API service:

```mermaid
flowchart TD
    subgraph "Client Applications"
        WebClient["Web Client"]
        MobileApp["Mobile App"]
        ThirdParty["Third-party Service"]
    end

    subgraph "FastAPI Server"
        API["REST API Endpoints"]
        RequestQueue["Request Queue"]
        ResponseProcessing["Response Processing"]
    end

    subgraph "vLLM Engine"
        LLMEngine["LLMEngine"]
        ModelThread["ModelThread"]
        Scheduler["Scheduler"]
        Workers["GPU Workers"]
        KVCache["KV Cache"]
    end

    subgraph "Resources"
        Prompter["Prompter (Template Handling)"]
        Models["KnowLM Models"]
    end

    WebClient --> API
    MobileApp --> API
    ThirdParty --> API
    
    API --> RequestQueue
    RequestQueue --> ModelThread
    ModelThread --> LLMEngine
    LLMEngine --> Scheduler
    Scheduler --> Workers
    Workers --> KVCache
    
    LLMEngine --> ResponseProcessing
    ResponseProcessing --> API
    
    Prompter --> ModelThread
    Models --> LLMEngine
```

Sources: [inference/launch_vllm.py:32-39](), [inference/launch_vllm.py:136-208](), [inference/llm_engine.py:39-53]()

## Components

### LLMEngine

The `LLMEngine` is the core component responsible for model execution, request management, and resource scheduling. It interfaces with the GPU workers to process inference requests efficiently.

Key features:
- Manages model loading and initialization
- Handles request scheduling and batching
- Utilizes KV-cache for efficient memory management
- Supports tensor parallelism for multi-GPU inference

```mermaid
classDiagram
    class LLMEngine {
        +model_config: ModelConfig
        +cache_config: CacheConfig
        +parallel_config: ParallelConfig
        +scheduler_config: SchedulerConfig
        +tokenizer: Tokenizer
        +workers: List[Worker]
        +scheduler: Scheduler
        +add_request()
        +abort_request()
        +step()
        +_decode_sequences()
        +_stop_sequences()
    }
    
    class ModelThread {
        +input_queue: Queue
        +output_queue: Queue
        +vllm_args: EngineArgs
        +start_thread()
        +_thread()
        +init_model()
    }
    
    class FastAPIServer {
        +model_thread: ModelThread
        +requests: Dict
        +generations: Dict
        +request_queue: List
        +add_request()
        +generate()
        +get_generation()
        +progress()
    }
    
    class Prompter {
        +template: Dict
        +generate_prompt()
        +get_response()
    }
    
    FastAPIServer --> ModelThread
    ModelThread --> LLMEngine
    FastAPIServer --> Prompter
```

Sources: [inference/llm_engine.py:39-53](), [inference/llm_engine.py:68-125]()

### FastAPI Server

The `FastAPIServer` class provides the HTTP API interface to interact with the LLM engine. It handles request processing, manages async events, and coordinates with the model thread.

Key endpoints:
- `/generate` - For text generation with model
- `/is_ready` - For checking model availability
- Additional endpoints for rate limiting and verification

Sources: [inference/launch_vllm.py:135-208](), [inference/launch_vllm.py:305-327]()

### Model Threading System

KnowLM implements a threaded architecture to handle model inference non-blockingly:

```mermaid
sequenceDiagram
    participant Client
    participant FastAPI as "FastAPI Server"
    participant Queue as "Request Queue"
    participant ModelThread as "Model Thread"
    participant LLMEngine as "LLM Engine"
    
    Client->>FastAPI: POST /generate
    FastAPI->>Queue: Add request
    FastAPI->>Client: Return request ID
    
    ModelThread->>Queue: Poll for requests
    Queue-->>ModelThread: Return request
    ModelThread->>LLMEngine: Process request
    
    loop Until finished
        ModelThread->>LLMEngine: step()
        LLMEngine-->>ModelThread: Partial results
    end
    
    ModelThread->>FastAPI: Store completion
    Client->>FastAPI: GET /result/{id}
    FastAPI-->>Client: Return completion
```

Sources: [inference/launch_vllm.py:57-132](), [inference/llm_engine.py:235-269]()

## Setup and Configuration

### Prerequisites

Before using vLLM serving, ensure you have:

1. Installed vLLM (currently only version 0.1.2 is supported)
2. Merged base model with LoRA parameters (if using LoRA fine-tuned models)

Sources: [inference/README.md:6-9](), [inference/README_EN.md:6-9]()

### Merging Base Models with LoRA Parameters

To use a fine-tuned model with vLLM serving, you need to merge the base model with LoRA parameters:

```bash
python tools/export_hf_checkpoint.py \
    --base_model data/zhixi-13b \
    --lora_model data/zhixi-13b-lora \
    --output_dir data/zhixi-13b-merged
```

Sources: [inference/README.md:11-17](), [tools/export_hf_checkpoint.py:10-55]()

## Launching the Service

To start the vLLM API service, use the following command:

```bash
max_num_batched_tokens=8000

CUDA_VISIBLE_DEVICES=1,2 python inference/launch_vllm.py \
    --port 8090 \
    --model data/zhixi-13B \
    --use-np-weights \
    --max-num-batched-tokens $max_num_batched_tokens \
    --dtype half \
    --tensor-parallel-size 2 \
    --template_path your/path/to/template
```

Key parameters:
- `--port`: Port for the API server
- `--model`: Path to the model
- `--max-num-batched-tokens`: Maximum tokens to batch together for efficiency
- `--tensor-parallel-size`: Number of GPUs to use for tensor parallelism
- `--template_path`: Path to prompt template (located at `finetune/lora/templates/alpaca.json`)

Sources: [inference/README.md:20-36](), [inference/README_EN.md:19-36](), [inference/launch_vllm.py:330-349]()

## Request Processing Flow

The system processes requests through the following steps:

```mermaid
flowchart TD
    Client["API Client"] --> |"POST /generate"| API["FastAPI Server"]
    API --> |"Creates request ID"| Queue["Request Queue"]
    Queue --> ModelThread["ModelThread"]
    ModelThread --> |"Formats prompt with template"| Prompter["Prompter"]
    Prompter --> |"Returns formatted prompt"| ModelThread
    ModelThread --> |"add_request()"| LLMEngine["LLMEngine"]
    LLMEngine --> |"step()"| Workers["GPU Workers"]
    Workers --> |"Output generated tokens"| LLMEngine
    LLMEngine --> |"Decode sequences"| OutputProcess["Output Processing"]
    OutputProcess --> |"Return results"| ModelThread
    ModelThread --> |"Store in output queue"| OutputQueue["Output Queue"]
    API --> |"Fetch results"| OutputQueue
    API --> |"Format response"| Client
```

Sources: [inference/launch_vllm.py:210-228](), [inference/llm_engine.py:174-208](), [inference/llm_engine.py:235-269]()

## Request and Response Format

The API expects requests in the following format:

```json
{
  "instruction": "Answer the following question",
  "input": "What is the capital of France?",
  "parameters": {
    "temperature": 0.7,
    "top_p": 0.9,
    "top_k": 50,
    "max_tokens": 512,
    "presence_penalty": 0.0,
    "frequency_penalty": 0.0
  }
}
```

The response contains:
- `generated_text`: The model's output text
- `num_output_tokens_cf`: Number of tokens in the output
- `error`: Error message if any occurred

Sources: [inference/launch_vllm.py:214-227](), [inference/launch_vllm.py:83-92]()

## Multi-GPU Inference

vLLM serving supports multi-GPU inference through tensor parallelism, enabling efficient processing of large models:

```mermaid
flowchart TD
    subgraph "Single GPU"
        SingleModel["Full Model on One GPU"]
    end
    
    subgraph "Tensor Parallelism (Multiple GPUs)"
        GPU1["GPU 1<br/>Model Shard 1"]
        GPU2["GPU 2<br/>Model Shard 2"]
        GPUn["GPU n<br/>Model Shard n"]
        
        GPU1 <--> GPU2
        GPU2 <--> GPUn
    end
    
    Request["Request"] --> Config["Configuration<br/>--tensor-parallel-size"]
    Config --> SingleModel
    Config --> |"size > 1"| GPU1
    
    SingleModel --> Response["Response"]
    GPUn --> Response
```

To enable tensor parallelism:
- Set `--tensor-parallel-size` to the number of GPUs to use
- Set `CUDA_VISIBLE_DEVICES` to specify which GPUs to use

When `--tensor-parallel-size` is set to 1, the model runs on a single GPU without tensor parallelism.

Sources: [inference/README.md:21-23](), [inference/README_EN.md:21-23](), [inference/llm_engine.py:100-119]()

## Performance Optimizations

vLLM provides several optimizations to maximize inference performance:

| Optimization | Description | Configuration Parameter |
|--------------|-------------|-------------------------|
| PagedAttention | Efficient KV-cache management | Built-in |
| Continuous Batching | Process multiple requests in a dynamic batch | `--max-num-batched-tokens` |
| Tensor Parallelism | Split model across multiple GPUs | `--tensor-parallel-size` |
| Half-precision | Use FP16 or BF16 for faster computation | `--dtype half` |
| Batched Processing | Process multiple sequences per step | Automatic |
| Memory Utilization | Control GPU memory usage | `--gpu-memory-utilization` |

Sources: [inference/README.md:20-23](), [inference/llm_engine.py:130-153]()

## Integration with KnowLM

The vLLM serving component integrates with other KnowLM components:

1. Uses templates from the fine-tuning system for consistent input formatting
2. Works with models from the KnowLM Model Zoo
3. Supports merged models that combine base models with LoRA fine-tuned weights

Sources: [inference/README.md:36](), [inference/launch_vllm.py:216-217](), [inference/utils.py:6-37]()

## Limitations and Considerations

- Currently only supports vLLM version 0.1.2
- Requires merging LoRA weights with base model before serving
- Template path must be specified for proper prompt formatting
- Multi-GPU deployment requires tensor parallelism configuration

Sources: [inference/README.md:9](), [inference/README_EN.md:9]()

---

# Page: Knowledge Enhancement

# Knowledge Enhancement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [README_ZH.md](README_ZH.md)
- [pdf/Knowledge_Editing.pdf](pdf/Knowledge_Editing.pdf)

</details>



Knowledge Enhancement in KnowLM represents a set of technologies and modules designed to improve the knowledge capabilities of large language models. This page provides an overview of the key knowledge enhancement features in the KnowLM framework and how they can be implemented.

For information about inference and deployment, see [Inference and Deployment](#5), and for details about the training pipeline, see [Training Pipeline](#4).

## Overview

Knowledge Enhancement in KnowLM addresses three main challenges faced by large language models:

1. **Knowledge Extraction and Reasoning**: How to effectively extract knowledge from structured data and perform reliable reasoning
2. **Knowledge Fallacies**: How to handle outdated, incorrect, or biased knowledge
3. **Embodied Cognition**: How to enable models to interact with external tools and environments

To address these challenges, KnowLM implements three key technological approaches:

```mermaid
flowchart TD
    KE["Knowledge Enhancement"]
    KE --> KP["Knowledge Prompting"]
    KE --> KEdit["Knowledge Editing"]
    KE --> KI["Knowledge Interaction"]
    
    KP --> SD["Structured Data Processing"]
    KP --> KC["Knowledge-Enhanced Constraints"]
    KP --> KER["Knowledge Extraction & Reasoning"]
    
    KEdit --> KF["Knowledge Fallacy Handling"]
    KEdit --> KA["Knowledge Alignment"]
    KEdit --> EasyEdit["EasyEdit Module"]
    
    KI --> FB["Knowledge Feedback"]
    KI --> TL["Tool Learning"]
    KI --> MA["Multi-agent Collaboration"]
    
    style KE fill:#f9f9f9,stroke:#333,stroke-width:2px
    style KP fill:#f9f9f9,stroke:#333,stroke-width:1px
    style KEdit fill:#f9f9f9,stroke:#333,stroke-width:1px
    style KI fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [README.md:70-77]()

## Knowledge Enhancement Components

The Knowledge Enhancement capability in KnowLM is built on four key modules:

```mermaid
graph LR
    subgraph "KnowLM Knowledge Enhancement"
        EI["EasyInstruct<br>Instruction Processing"]
        RAG["RAG<br>Knowledge Augmentation"]
        ED["EasyDetect<br>Hallucination Detection"]
        EE["EasyEdit<br>Knowledge Editing"]
    end
    
    LLM["KnowLM Language Model"] --- EI
    LLM --- RAG
    LLM --- ED
    LLM --- EE
    
    EI --> |"Enhanced Instructions"| LLM
    RAG --> |"Augmented Knowledge"| LLM
    ED --> |"Hallucination Alerts"| LLM
    EE --> |"Knowledge Updates"| LLM
    
    style LLM fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [README.md:22-25]()

### 1. Knowledge Prompting

Knowledge Prompting generates prompts based on structured data such as knowledge graphs and utilizes knowledge augmentation constraints to address knowledge extraction and reasoning tasks.

#### Features:

- Transforms structured knowledge (like KGs) into natural language prompts
- Applies knowledge-based constraints to guide model outputs
- Enhances knowledge extraction and reasoning capabilities

#### Use Cases:

- Information extraction tasks (NER, RE, EE)
- Knowledge graph construction
- Reasoning over structured knowledge

Sources: [README.md:73-74]()

### 2. Knowledge Editing (EasyEdit)

Knowledge Editing aligns outdated, incorrect, and biased knowledge within large models using editing techniques to address knowledge fallacy problems.

```mermaid
flowchart TD
    KE["Knowledge Editing<br>(EasyEdit)"]
    KE --> MEND["MEND Method"]
    KE --> KN["KN Method"]
    KE --> IKE["IKE Method"]
    KE --> ROME["ROME Method"]
    
    MEND --> |"Edit"| LM["Language Model"]
    KN --> |"Edit"| LM
    IKE --> |"Edit"| LM
    ROME --> |"Edit"| LM
    
    LM --> |"Before: 'Jordan is from USA'"| Output1["Original Output"]
    LM --> |"After: 'Jordan is from China'"| Output2["Edited Output"]
    
    style KE fill:#f9f9f9,stroke:#333,stroke-width:2px
```

#### EasyEdit Methods:

| Method | Description | Use Case |
|--------|-------------|----------|
| MEND | Model Editor Networks with Gradient Decomposition | Efficient editing without retraining |
| KN | Knowledge Neurons | Editing specific knowledge neurons |
| IKE | In-context Knowledge Editing | Direct editing through context |
| ROME | Rank-One Model Editing | Targeted factual knowledge editing |

#### Example Usage:

```python
from easyeditor import MENDHyperParams
hparams = MENDHyperParams.from_hparams('./hparams/MEND/gpt2-xl')
editor = BaseEditor.from_hparams(hparams)

metrics, edited_model, _ = editor.edit(
    prompts=prompts,
    ground_truth=ground_truth,
    target_new=target_new,
    locality_inputs=locality_inputs,
    keep_original_weight=True
)
```

#### Editing Results Example:

| Prompt | Before Editing | After Editing |
|--------|----------------|---------------|
| Michael Jordan is born from | Michael Jordan is born from the USA | Michael Jordan is born from China |

Sources: [README.md:76](), [README.md:285-309](), [README.md:642-647]()

### 3. Knowledge Interaction

Knowledge Interaction enables dynamic knowledge interchange and feedback to achieve tool-based learning and multi-agent collaboration, addressing the problem of embodied cognition in LLMs.

#### Key Features:

- Tool Learning: Enables models to learn to use external tools
- Multi-agent Collaboration: Facilitates cooperation between multiple AI agents
- Dynamic Feedback: Incorporates real-time feedback into the knowledge process

#### KnowLM-Tool Dataset:

KnowLM provides a specialized dataset for tool learning called KnowLM-Tool, consisting of 38,241 English examples based on the paper "Making Language Models Better Tool Learners with Execution Feedback."

Sources: [README.md:77](), [README.md:44-46]()

### 4. Instruction Processing (EasyInstruct)

The EasyInstruct module provides a framework for processing and enhancing instructions for large language models.

```mermaid
flowchart LR
    subgraph "EasyInstruct Framework"
        IG["Instruction<br>Generation"]
        IS["Instruction<br>Selection"]
        IP["Instruction<br>Prompting"]
    end
    
    Data["Raw Data/Topics"] --> IG
    IG --> |"Generated Instructions"| IS
    IS --> |"High-quality Instructions"| IP
    IP --> |"Formatted Prompts"| LLM["Language<br>Model"]
    
    style EasyInstruct fill:#f9f9f9,stroke:#333,stroke-width:2px
```

#### Example Usage:

```python
from easyinstruct import SelfInstructGenerator, GPTScoreSelector
from easyinstruct.utils.api import set_openai_key

# Set API key
set_openai_key("YOUR-KEY")

# Create instruction generator
generator = SelfInstructGenerator(num_instructions_to_generate=100)
generator.generate()

# Select high-quality instructions
selector = GPTScoreSelector()
selector.process()
```

Sources: [README.md:264-285]()

### 5. Hallucination Detection (EasyDetect)

EasyDetect is a module designed to identify hallucinations in large language model outputs. While specific implementation details aren't provided in the documentation, it serves as an important component for ensuring the factual accuracy of model outputs.

Sources: [README.md:24]()

## Integration with KnowLM Models

The knowledge enhancement technologies are integrated with different models in the KnowLM ecosystem:

```mermaid
graph TD
    subgraph "Knowledge Enhancement Integration"
        KP["Knowledge Prompting"]
        KE["Knowledge Editing<br>(EasyEdit)"]
        KI["Knowledge Interaction"]
    end
    
    subgraph "KnowLM Models"
        Base["KnowLM-13B-Base"]
        ZhiXi["KnowLM-13B-ZhiXi"]
        IE["KnowLM-13B-IE"]
        OceanGPT["OceanGPT"]
        OneKE["OneKE"]
    end
    
    KP --> IE
    KP --> OneKE
    KE --> ZhiXi
    KI --> OceanGPT
    
    Base --> ZhiXi
    Base --> IE
    
    style KP fill:#f9f9f9,stroke:#333,stroke-width:1px
    style KE fill:#f9f9f9,stroke:#333,stroke-width:1px
    style KI fill:#f9f9f9,stroke:#333,stroke-width:1px
```

### Information Extraction Example

The following example shows how knowledge enhancement can be applied to information extraction tasks using the KnowLM-13B-ZhiXi model:

```
Instruction: Extract all entities and their types from the text.
Input: Apple Inc. is planning to open a new store in Shanghai, China next month, according to CEO Tim Cook.

Output:
Entities:
- Apple Inc. (Organization)
- Shanghai (Location)
- China (Location)
- Tim Cook (Person)
- next month (Time)
```

To use KnowLM for information extraction tasks, refer to the prompts provided in [examples/ie_prompt.py]() or create your own custom prompts.

Sources: [README.md:262-263](), [README.md:461-470]()

## Knowledge Enhancement Datasets

KnowLM provides several specialized datasets to support knowledge enhancement:

| Dataset | Size | Purpose | Languages |
|---------|------|---------|-----------|
| KnowLM-CR | 202,333 examples | Chain-of-Thought & Reasoning | Chinese, English |
| KnowLM-Tool | 38,241 examples | Tool Learning | English |
| InstructIE | 364,076 examples | Information Extraction | Chinese, English |
| IEPile | 2,000,000+ examples | Information Extraction | Chinese, English |

Sources: [README.md:41-47]()

## Comparing with ChatGPT

KnowLM's knowledge enhancement capabilities lead to more accurate and comprehensive extraction results compared to other large models like ChatGPT, particularly in information extraction tasks:

![Information Extraction Comparison with ChatGPT]

Sources: [README.md:480-486]()

## Getting Started with Knowledge Enhancement

To use the Knowledge Enhancement features of KnowLM:

1. **For Knowledge Editing**:
   - See the [English Tutorial on Knowledge Editing](./pdf/Knowledge_Editing.pdf)
   - Follow the example code in the Model Editing section [README.md:285-309]()

2. **For Knowledge Interaction**:
   - See the [English Tutorial on Knowledge Interaction](./pdf/Knowledge_Interaction.pdf)

3. **For Information Extraction**:
   - Use the prompts in [examples/ie_prompt.py]()
   - Try the example command:
   ```
   python examples/generate_lora.py --base_model zjunlp/knowlm-13b-zhixi --run_ie_cases
   ```

Sources: [README.md:76-77](), [README.md:120-141]()

## Future Developments

The KnowLM team continues to enhance the Knowledge Enhancement capabilities:

- Improving the EasyDetect module for better hallucination detection
- Expanding the RAG (Retrieval-Augmented Generation) knowledge augmentation module
- Adding support for multi-turn conversations
- Enhancing model editing through full tuning rather than just LoRA

Sources: [README.md:715-740]()

---

# Page: Knowledge Prompting

# Knowledge Prompting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [README_ZH.md](README_ZH.md)
- [finetune/lora/baichuan/templates/alpaca.json](finetune/lora/baichuan/templates/alpaca.json)
- [finetune/lora/baichuan/utils/__init__.py](finetune/lora/baichuan/utils/__init__.py)
- [finetune/lora/baichuan/utils/prompter.py](finetune/lora/baichuan/utils/prompter.py)
- [pdf/Knowledge_Editing.pdf](pdf/Knowledge_Editing.pdf)

</details>



Knowledge Prompting is a core technology in the KnowLM framework that generates prompts based on structured data such as knowledge graphs and utilizes knowledge augmentation constraints to address challenges in knowledge extraction and reasoning. This approach enhances Large Language Models (LLMs) with external knowledge to produce more accurate, reliable, and contextually relevant responses.

For information about knowledge editing capabilities, see [Knowledge Editing](#6.2). For knowledge interaction features, see [Knowledge Interaction](#6.3).

## Overview of Knowledge Prompting

Knowledge Prompting addresses a fundamental challenge with LLMs: while they contain impressive implicit knowledge from their training data, they often struggle with retrieving specific facts accurately or performing complex reasoning steps over structured information. The Knowledge Prompting approach in KnowLM provides techniques to incorporate external knowledge into the prompting process, enabling more reliable knowledge extraction and reasoning.

```mermaid
flowchart TD
    subgraph "KnowLM Knowledge Enhancement"
        KP["Knowledge Prompting"] --> SPD["Structured Data Integration"]
        KP --> KEC["Knowledge-Enhanced Constraints"]
        KP --> KER["Knowledge Extraction & Reasoning"]
        
        SPD --> KG["Knowledge Graphs"]
        SPD --> DB["Databases"]
        SPD --> OS["Ontology Systems"]
        
        KEC --> SC["Semantic Constraints"]
        KEC --> FC["Factual Consistency"]
        KEC --> VC["Validation Criteria"]
        
        KER --> NER["Named Entity Recognition"]
        KER --> RE["Relation Extraction"]
        KER --> EE["Event Extraction"]
    end
```

Sources: [README.md:71-73]()

## Key Components of Knowledge Prompting

Knowledge Prompting in KnowLM consists of three main components that work together to enhance the knowledge capabilities of language models:

### 1. Knowledge Prompts from Structured Data

This component focuses on converting structured knowledge (from knowledge graphs, databases, or ontologies) into natural language prompts that can be effectively processed by language models. It acts as a bridge between structured knowledge representations and the natural language understanding capabilities of LLMs.

### 2. Knowledge-Enhanced Constraints

This component applies validation criteria and constraints derived from structured knowledge sources to guide the model's outputs and ensure factual consistency. By incorporating these constraints, the model can be steered toward producing outputs that align with verified knowledge.

### 3. Knowledge Extraction & Reasoning

This component focuses on extracting structured information from unstructured text and performing multi-step reasoning based on this knowledge. It enables applications such as information extraction, knowledge graph construction, and complex question answering.

```mermaid
flowchart LR
    User["User Query"] --> KP["Knowledge Prompting System"]
    
    subgraph "Knowledge Processing Pipeline"
        KP --> KR["Knowledge Retrieval"]
        KR --> KF["Knowledge Formatting"]
        KF --> PC["Prompt Construction"]
        PC --> CE["Constraint Enforcement"]
    end
    
    CE --> LLM["Large Language Model"]
    LLM --> Output["Enhanced Response"]
    
    subgraph "Knowledge Sources"
        KG["Knowledge Graph"] --> KR
        DB["Databases"] --> KR
        OD["Ontology Definitions"] --> KR
    end
```

Sources: [README.md:71-73](), [README_ZH.md:68-69]()

## Integration with KnowLM Framework

Knowledge Prompting is a fundamental component of KnowLM's Knowledge Enhancement technology stack. It works in conjunction with other key technologies in the framework:

1. **Instruction Processing (EasyInstruct)**: Knowledge Prompting leverages the instruction processing capabilities of EasyInstruct for crafting effective prompts that incorporate external knowledge.

2. **Knowledge Augmentation (RAG)**: While Knowledge Prompting focuses on incorporating knowledge into the prompting phase, it complements RAG approaches that retrieve and augment model inputs with relevant information.

3. **Hallucination Detection (EasyDetect)**: Knowledge Prompting helps reduce hallucinations by grounding model outputs in external knowledge sources, working alongside dedicated hallucination detection modules.

4. **Knowledge Editing (EasyEdit)**: While Knowledge Prompting incorporates external knowledge at inference time, Knowledge Editing focuses on modifying the model's internal knowledge.

```mermaid
flowchart TD
    subgraph "KnowLM Framework"
        KE["Knowledge Enhancement"] --> KP["Knowledge Prompting"]
        KE --> KED["Knowledge Editing"]
        KE --> KI["Knowledge Interaction"]
        
        KP <--> EI["EasyInstruct"]
        KP <--> RAG["Retrieval Augmented Generation"]
        KP <--> ED["EasyDetect"]
        
        subgraph "Natural Language Space"
            UP["User Prompt"]
            MR["Model Response"]
        end
        
        subgraph "Knowledge Space"
            KG["Knowledge Graph"]
            SD["Structured Data"]
        end
        
        UP --> KP
        KP --> MR
        KG --> KP
        SD --> KP
    end
```

Sources: [README.md:17-26]()

## Applications of Knowledge Prompting

Knowledge Prompting in KnowLM enables several key applications:

### Information Extraction

KnowLM uses Knowledge Prompting to enhance information extraction capabilities, including named entity recognition (NER), relation extraction (RE), and event extraction (EE). By incorporating domain knowledge into prompts, the model can more accurately identify and extract structured information from text.

### Question Answering

Knowledge Prompting improves question answering performance by incorporating relevant factual knowledge into prompts, enabling the model to provide more accurate and detailed answers based on verified information.

### Knowledge Graph Construction

By using Knowledge Prompting to guide extraction of entities and relations, KnowLM can support the automatic construction and enrichment of knowledge graphs from unstructured text.

## Implementation Approach

While the specific implementation details are not fully exposed in the provided repository files, the Knowledge Prompting mechanism in KnowLM likely follows a template-based approach similar to the Prompter class used in the framework:

1. **Template Definition**: Templates are defined that include placeholders for instructions, inputs, and knowledge elements.

2. **Knowledge Retrieval**: Relevant knowledge is retrieved from structured sources based on the user query or task.

3. **Prompt Generation**: The retrieved knowledge is incorporated into the prompt template, creating a knowledge-enhanced prompt.

4. **Constraint Application**: Knowledge-based constraints are applied to guide the model's generation process.

5. **Response Processing**: The model's response is processed to extract the relevant information or ensure compliance with knowledge constraints.

The template-based approach is evident in the framework's prompter implementation:

```mermaid
sequenceDiagram
    participant User
    participant Prompter as "Prompter"
    participant StructuredKB as "Structured Knowledge Base"
    participant TemplateEngine as "Template Engine"
    participant LLM as "Language Model"
    
    User->>Prompter: Submit Query/Task
    Prompter->>StructuredKB: Retrieve Relevant Knowledge
    StructuredKB-->>Prompter: Return Structured Knowledge
    Prompter->>TemplateEngine: Select Appropriate Template
    TemplateEngine-->>Prompter: Return Template
    Prompter->>Prompter: Format Knowledge for Template
    Prompter->>Prompter: Generate Knowledge-Enhanced Prompt
    Prompter->>LLM: Submit Enhanced Prompt
    LLM-->>Prompter: Generate Response
    Prompter->>Prompter: Apply Knowledge Constraints
    Prompter->>User: Return Final Response
```

Sources: [finetune/lora/baichuan/utils/prompter.py:9-50](), [finetune/lora/baichuan/templates/alpaca.json:1-6]()

## Usage Example

To illustrate how Knowledge Prompting might be used in KnowLM for an information extraction task:

1. **Input Text**: "Apple Inc. announced its new iPhone model during the annual event in Cupertino."

2. **Extraction Task**: Extract entities and their relationships.

3. **Knowledge-Enhanced Prompt**:
   ```
   Below is a sentence containing information about organizations, products, and events.
   
   Using your knowledge of technology companies and their products, extract all entities and relationships in the following format:
   Entity: [entity name] - Type: [organization/person/product/location/event]
   Relation: [entity1] - [relationship] - [entity2]
   
   Text: "Apple Inc. announced its new iPhone model during the annual event in Cupertino."
   ```

4. **Expected Output**:
   ```
   Entity: Apple Inc. - Type: organization
   Entity: iPhone - Type: product
   Entity: annual event - Type: event
   Entity: Cupertino - Type: location
   
   Relation: Apple Inc. - announced - iPhone
   Relation: Apple Inc. - hosted - annual event
   Relation: annual event - located in - Cupertino
   ```

This example illustrates how Knowledge Prompting combines domain knowledge about technology companies with specific extraction instructions to guide the model in producing structured outputs.

## Conclusion

Knowledge Prompting is a core technology in the KnowLM framework that bridges structured knowledge sources with the natural language understanding capabilities of large language models. By generating knowledge-enhanced prompts and applying knowledge-based constraints, Knowledge Prompting enables more accurate knowledge extraction and reasoning, addressing key challenges in creating knowledgeable AI systems.

Sources: [README.md:71-73](), [README_ZH.md:68-69]()

---

# Page: Knowledge Editing

# Knowledge Editing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [README_ZH.md](README_ZH.md)
- [pdf/Knowledge_Editing.pdf](pdf/Knowledge_Editing.pdf)

</details>



## Overview

Knowledge Editing is a critical component of the KnowLM framework that enables modifying, correcting, or updating knowledge within Large Language Models (LLMs). As LLMs evolve and real-world knowledge changes, the ability to edit model knowledge becomes essential to maintain accuracy and relevance without retraining the entire model.

This page documents the Knowledge Editing capabilities within KnowLM, which are implemented through the EasyEdit framework. For information about broader knowledge enhancement approaches, see [Knowledge Enhancement](#6), and for hallucination detection, see [Knowledge Prompting](#6.1).

Sources: [README.md:74-76]()

## Why Knowledge Editing Matters

Large language models like those in KnowLM may contain:

1. **Outdated knowledge**: Information that was correct during training but has since changed
2. **Incorrect knowledge**: Factual errors captured during pre-training 
3. **Biased knowledge**: Unwanted biases that need correction

Knowledge editing provides surgical methods to fix these issues without extensive retraining, maintaining model performance while updating specific knowledge points.

Sources: [README.md:74-76]()

## Architecture

### Knowledge Editing in KnowLM Framework

```mermaid
graph TD
    subgraph "KnowLM Framework"
        KnowledgeEnhance["Knowledge Enhancement"]
        KnowledgeEnhance --> KnowledgePrompting["Knowledge Prompting"]
        KnowledgeEnhance --> KnowledgeEditing["Knowledge Editing"]
        KnowledgeEnhance --> KnowledgeInteraction["Knowledge Interaction"]
        
        KnowledgeEditing --> Problems["Knowledge Problems"]
        KnowledgeEditing --> EasyEditModule["EasyEdit Module"]
        
        Problems --> FallacyProblems["Knowledge Fallacy Problems"]
        Problems --> AlignmentProblems["Knowledge Alignment"]
        Problems --> OutdatedProblems["Outdated Knowledge"]
        
        EasyEditModule --> MEND["MEND Method"]
        EasyEditModule --> KN["KN Method"]
        EasyEditModule --> IKE["IKE Method"]
        EasyEditModule --> ROME["ROME Method"]
    end
```

Sources: [README.md:63-69](), [README.md:72-77]()

### EasyEdit Components and Workflow

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        EditRequest["Edit Request"]
        OriginalResponse["Original Response"]
        EditedResponse["Edited Response"]
    end
    
    subgraph "Code Entity Space"
        Editor["BaseEditor"]
        HParams["HyperParams"]
        EditMethods["Editing Methods"]
        Metrics["Evaluation Metrics"]
        
        Editor --> Prepare["prepare_inputs()"]
        Editor --> Apply["edit()"]
        Editor --> Evaluate["evaluate_edit()"]
        
        EditMethods --> MEND_Method["MENDEditor"]
        EditMethods --> KN_Method["KNEditor"]
        EditMethods --> IKE_Method["IKEEditor"]
        EditMethods --> ROME_Method["ROMEEditor"]
        
        HParams --> MEND_Params["MENDHyperParams"]
        HParams --> KN_Params["KNHyperParams"]
        HParams --> IKE_Params["IKEHyperParams"]
        HParams --> ROME_Params["ROMEHyperParams"]
        
        Metrics --> Efficacy["editing_success"]
        Metrics --> Generalization["generalization"]
        Metrics --> Locality["locality_preservation"]
    end
    
    EditRequest --> Editor
    OriginalResponse --> Editor
    Editor --> EditedResponse
```

Sources: [README.md:290-309]()

## EasyEdit Framework

The Knowledge Editing capability in KnowLM is implemented through EasyEdit, a highly integrated model editing framework. EasyEdit provides a consistent interface for applying various editing methods to language models.

### Supported Editing Methods

| Method | Full Name | Approach | Best Use Cases |
|--------|-----------|----------|---------------|
| MEND   | Model Editor Networks with Gradient Decomposition | Trains a separate edit network to modify model weights | Batch editing, multiple knowledge updates |
| KN     | Knowledge Neurons | Identifies and modifies specific neurons associated with knowledge | Targeted factual corrections |
| IKE    | In-Context Knowledge Editing | Uses in-context learning for knowledge modifications | Simple fact updates without model retraining |
| ROME   | Rank-One Model Editing | Makes minimal, targeted changes to model weights | Precise fact editing with minimal side effects |

Sources: [README.md:635-648]()

## Using Knowledge Editing

The following workflow demonstrates how to perform knowledge editing in KnowLM using the EasyEdit framework:

### Basic Usage Pattern

1. **Define an editor** with the appropriate hyperparameters for your editing method
2. **Prepare editing data** with prompts, ground truth, and target new values
3. **Apply the edit** to create a modified model
4. **Evaluate the edit** to verify its effectiveness

```mermaid
sequenceDiagram
    actor User
    participant EasyEdit
    participant Model as "Language Model"
    
    User->>EasyEdit: Initialize editor with hyperparameters
    Note over User,EasyEdit: from easyeditor import MENDHyperParams<br>hparams = MENDHyperParams.from_hparams('./hparams/MEND/gpt2-xl')<br>editor = BaseEditor.from_hparams(hparams)
    
    User->>EasyEdit: Prepare edit data (prompts, ground_truth, target_new)
    
    User->>EasyEdit: Apply edit
    Note over User,EasyEdit: metrics, edited_model, _ = editor.edit(<br>    prompts=prompts,<br>    ground_truth=ground_truth,<br>    target_new=target_new,<br>    locality_inputs=locality_inputs,<br>    keep_original_weight=True<br>)

    EasyEdit->>Model: Apply editing operation
    Model-->>EasyEdit: Return edited model

    EasyEdit-->>User: Return metrics and edited model
    
    User->>Model: Query edited model
    Model-->>User: Return updated responses
```

Sources: [README.md:290-309]()

### Code Example

Below is an example of how to perform knowledge editing using the MEND method:

```python
from easyeditor import MENDHyperParams
from easyeditor import BaseEditor

# Step 1: Define the editor with appropriate hyperparameters
hparams = MENDHyperParams.from_hparams('./hparams/MEND/gpt2-xl')
editor = BaseEditor.from_hparams(hparams)

# Step 2: Prepare editing data
prompts = ["Michael Jordan is born from"]
ground_truth = ["the USA"]
target_new = ["China"]
locality_inputs = ["Michael Jordan is a"]  # For testing locality preservation

# Step 3: Apply the edit
metrics, edited_model, _ = editor.edit(
    prompts=prompts,
    ground_truth=ground_truth,
    target_new=target_new,
    locality_inputs=locality_inputs,
    keep_original_weight=True
)

# Step 4: Use the edited model
edited_response = edited_model.generate("Michael Jordan is born from")
print(edited_response)  # Should output: Michael Jordan is born from China
```

Sources: [README.md:290-309](), [README.md:635-648]()

## Case Studies

The KnowLM documentation provides examples of successful knowledge editing using both KN and IKE methods:

### KN Method Example

**Input prompt:** "Michael Jordan is born from"
- **Before editing:** "Michael Jordan is born from the USA"
- **After editing:** "Michael Jordan is born from China"

### IKE Method Example

**Input prompt:** "Michael Jordan is born from"
- **Before editing:** "Michael Jordan is born from the USA" 
- **After editing:** "Michael Jordan is born from China"

Both examples demonstrate how knowledge editing can directly change the model's factual responses without retraining the entire model.

Sources: [README.md:635-648]()

## Evaluation Metrics

When performing knowledge editing, EasyEdit provides evaluation metrics to assess the quality of edits:

| Metric | Description |
|--------|-------------|
| Editing success | Measures whether the edit successfully changed the output to the target |
| Generalization | Tests if the edit applies to paraphrased or related prompts |
| Locality preservation | Verifies that unrelated knowledge is preserved |
| Portability | Assesses if the edit transfers to different model architectures or sizes |

These metrics help ensure that knowledge edits are effective and focused, without causing unwanted side effects.

Sources: [README.md:290-309]()

## Advanced Configuration

For advanced users, EasyEdit supports customization of hyperparameters for each editing method. The hyperparameters control aspects like:

- Learning rates
- Number of training steps
- Layer selection for edits
- Edit verification strategies
- Locality constraints

Different editing methods require different hyperparameter configurations, which can be loaded from predefined files or customized programmatically.

Sources: [README.md:290-309]()

## Integration with Other KnowLM Components

Knowledge Editing integrates with other KnowLM components to provide a comprehensive knowledge enhancement solution:

```mermaid
flowchart TD
    subgraph "KnowLM Knowledge Components"
        EasyInstruct["EasyInstruct<br>(Instruction Processing)"]
        EasyDetect["EasyDetect<br>(Hallucination Detection)"]
        EasyEdit["EasyEdit<br>(Knowledge Editing)"]
        RAG["RAG<br>(Knowledge Augmentation)"]
    end
    
    ModelInput["User Query"] --> EasyInstruct
    EasyInstruct --> LLMGeneration["LLM Response Generation"]
    LLMGeneration --> EasyDetect
    
    EasyDetect -- "Hallucination Detected" --> EasyEdit
    EasyDetect -- "Knowledge Missing" --> RAG
    
    EasyEdit --> EditedModel["Updated Model Knowledge"]
    RAG --> AugmentedResponse["Augmented Response"]
    
    EditedModel --> ImprovedResponse["Improved Response"]
    AugmentedResponse --> ImprovedResponse
```

In this workflow:
1. EasyInstruct processes user instructions
2. EasyDetect identifies potential knowledge issues
3. EasyEdit corrects knowledge errors when detected
4. RAG augments responses with external knowledge when needed

Sources: [README.md:22-26](), [README.md:65-77]()

## Conclusion

Knowledge Editing is a critical component of the KnowLM framework that enables maintaining up-to-date and accurate knowledge in large language models. Through the EasyEdit framework, KnowLM supports multiple editing methods (MEND, KN, IKE, ROME) to address different knowledge editing scenarios.

As language models continue to evolve, knowledge editing capabilities will become increasingly important for ensuring that models provide accurate and current information without requiring complete retraining.

For related topics, see [Knowledge Prompting](#6.1) and [Knowledge Interaction](#6.3).

---

# Page: Knowledge Interaction

# Knowledge Interaction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [README_ZH.md](README_ZH.md)
- [pdf/Knowledge_Editing.pdf](pdf/Knowledge_Editing.pdf)
- [pdf/Knowledge_Interaction.pdf](pdf/Knowledge_Interaction.pdf)

</details>



## Purpose and Overview

Knowledge Interaction in KnowLM enables language models to dynamically interact with external knowledge sources, tools, and other agents. This component focuses on establishing effective feedback mechanisms between LLMs and their environment, facilitating tool learning, and enabling multi-agent collaboration. Knowledge Interaction addresses the challenge of "embodiment cognition" in LLMs - helping models bridge the gap between textual understanding and real-world interaction capabilities.

For information about knowledge prompting techniques, see [Knowledge Prompting](#6.1). For details on editing or updating knowledge in models, see [Knowledge Editing](#6.2).

Sources: [README.md:76-77]()

## Architecture Overview

Knowledge Interaction consists of three primary components that work together to enhance an LLM's ability to interact with external systems:

1. **Knowledge Interaction & Feedback** - Core mechanisms that enable bidirectional communication between the LLM and external sources
2. **Tool Learning** - Capabilities that allow the LLM to learn how to use external tools effectively
3. **Multi-agent Collaboration** - Systems for coordinating multiple LLM instances or other AI systems

```mermaid
flowchart TD
    subgraph "Knowledge Interaction Framework"
        KI["Knowledge Interaction"] --> KIF["Knowledge Interaction & Feedback"]
        KI --> TL["Tool Learning"]
        KI --> MAC["Multi-agent Collaboration"]
        
        KIF --> FB["Feedback Loop"]
        KIF --> KR["Knowledge Retrieval"]
        
        TL --> TP["Tool Proficiency"]
        TL --> TEF["Tool Execution Feedback"]
        
        MAC --> CA["Collaborative Agents"]
        MAC --> KS["Knowledge Sharing"]
    end
    
    LLM["Large Language Model"] <--> KI
    EKS["External Knowledge Sources"] <--> KIF
    Tools["External Tools"] <--> TL
    Agents["Other Agents"] <--> MAC
```

Sources: [README.md:77]()

## Knowledge Interaction & Feedback

The Knowledge Interaction & Feedback component establishes dynamic communication channels between KnowLM models and external knowledge sources. This bidirectional flow of information allows models to:

1. **Query external resources** - Retrieving information not present in the model's parameters
2. **Receive feedback** - Learning from outcomes of interactions
3. **Refine responses** - Iteratively improving outputs based on external input

### Feedback Loop Implementation

The feedback loop system allows models to learn from the results of their actions and continuously improve through interactions.

```mermaid
sequenceDiagram
    participant User
    participant LLM as "KnowLM Model"
    participant KIF as "Knowledge Interaction & Feedback"
    participant EKS as "External Knowledge Source"
    
    User->>LLM: Query or Task
    LLM->>KIF: Request additional information
    KIF->>EKS: Query knowledge source
    EKS->>KIF: Return information
    KIF->>LLM: Provide knowledge context
    LLM->>User: Initial response
    User->>LLM: Provide feedback
    LLM->>KIF: Update interaction strategy
    KIF->>LLM: Refine knowledge context
    LLM->>User: Improved response
```

Sources: [README.md:77]()

## Tool Learning

Tool Learning enables KnowLM models to understand, use, and master external tools to accomplish tasks beyond language generation. This capability is critical for applied AI systems that need to interact with various APIs, databases, and software.

### Tool Learning Framework

```mermaid
flowchart TD
    subgraph "Tool Learning System"
        TL["Tool Learning"]
        
        subgraph "Tool Description"
            TD["Tool Documentation"]
            TP["Tool Parameters"]
            TR["Tool Response Format"]
        end
        
        subgraph "Learning Process"
            DA["Demonstration Analysis"]
            FI["Feedback Integration"]
            EE["Error Exploration"]
        end
        
        subgraph "Execution"
            PC["Parameter Construction"]
            TC["Tool Call"]
            RA["Result Analysis"]
        end
        
        TL --> TD
        TL --> DA
        TL --> PC
        
        TD --> TP
        TD --> TR
        
        DA --> FI
        FI --> EE
        
        TP --> PC
        PC --> TC
        TC --> RA
        RA --> FI
    end
    
    LLM["KnowLM Model"] <--> TL
    Tools["External Tools/APIs"] <--> TC
```

The KnowLM framework includes a dataset specifically for tool learning called "KnowLM-Tool", which contains 38,241 examples of tool learning interactions.

Sources: [README.md:41-46](), [README.md:77]()

### Tool Execution Feedback

A key innovation in KnowLM's Tool Learning capability is the incorporation of execution feedback. This process allows the model to:

1. Attempt tool usage based on its current understanding
2. Receive feedback from the actual execution results
3. Refine its approach based on success or failure
4. Build a more accurate mental model of how tools function

This approach, detailed in the paper "Making Language Models Better Tool Learners with Execution Feedback", significantly improves the model's ability to utilize tools effectively.

Sources: [README.md:48]()

## Multi-agent Collaboration

The Multi-agent Collaboration component enables coordinated interaction between multiple instances of KnowLM models or between KnowLM and other AI systems. This system facilitates:

1. **Distributed problem-solving** - Breaking complex tasks into subtasks handled by specialized agents
2. **Knowledge sharing** - Allowing agents to exchange information and insights
3. **Collaborative reasoning** - Combining the strengths of different agents to reach better conclusions

### Multi-agent Architecture

```mermaid
flowchart TD
    subgraph "Multi-agent System"
        MA["Multi-agent Collaboration"]
        
        subgraph "Agent Roles"
            PC["Primary Coordinator"]
            SA["Specialist Agents"]
            RA["Research Agents"]
            CA["Critic Agents"]
        end
        
        subgraph "Communication Protocol"
            MS["Message Structure"]
            TS["Task Specification"]
            KE["Knowledge Exchange"]
        end
        
        subgraph "Collaboration Strategy"
            TDA["Task Decomposition & Assignment"]
            CR["Collaborative Reasoning"]
            CS["Consensus Strategy"]
        end
        
        MA --> PC
        MA --> MS
        MA --> TDA
        
        PC --> SA
        PC --> RA
        PC --> CA
        
        MS --> TS
        MS --> KE
        
        SA --> CR
        RA --> CR
        CA --> CR
        
        CR --> CS
    end
    
    User["User"] --> PC
    PC --> User
```

Sources: [README.md:77]()

## Implementation and Integration

Knowledge Interaction integrates with the broader KnowLM framework through several mechanisms:

1. **API integration** - For connecting with external tools and knowledge sources
2. **Feedback processing** - For handling and learning from interaction results
3. **Multi-agent coordination** - For managing agent communication

The KnowLM framework offers a command-line interface, web interface, and vLLM API server for deploying models with Knowledge Interaction capabilities.

```mermaid
flowchart LR
    subgraph "Knowledge Interaction Integration"
        KI["Knowledge Interaction"]
        
        subgraph "Interfaces"
            CLI["Command-line Interface"]
            Web["Web Interface"]
            API["vLLM API Server"]
        end
        
        subgraph "Core Components"
            KIF["Knowledge Interaction & Feedback"]
            TL["Tool Learning"]
            MAC["Multi-agent Collaboration"]
        end
        
        KI --> CLI
        KI --> Web
        KI --> API
        
        KI --> KIF
        KI --> TL
        KI --> MAC
    end
    
    CLI --> User["End User"]
    Web --> User
    API --> Applications["External Applications"]
    
    KIF <--> ExternalKnowledge["External Knowledge Sources"]
    TL <--> ExternalTools["External Tools/APIs"]
    MAC <--> OtherAgents["Other Agent Systems"]
```

Sources: [README.md:186-241]()

## Usage Examples

### Tool Learning Example

The KnowLM framework includes capabilities for tool learning, allowing models to interact with external tools through a structured framework. The following example illustrates how a KnowLM model might learn to use a weather API:

1. **Tool Description**: The model is provided with documentation about the weather API parameters and response format
2. **Learning Process**: The model analyzes examples of successful weather API calls
3. **Execution**: When asked about weather, the model constructs appropriate API parameters and makes a call
4. **Feedback**: The model receives the API response and incorporates the information into its answer

Sources: [README.md:41-48]()

### Multi-agent Collaboration Example

In a multi-agent collaboration scenario, KnowLM can coordinate different model instances to solve complex problems:

1. **Task Decomposition**: A primary agent breaks down a complex research question into subtasks
2. **Specialist Assignment**: Different KnowLM instances are assigned to specific aspects of the problem
3. **Knowledge Sharing**: Agents exchange findings through a structured communication protocol
4. **Consensus Building**: A coordinator agent synthesizes the findings into a comprehensive answer

The KnowAgent paper ("KnowAgent: Knowledge-Augmented Planning for LLM-Based Agents") provides further details on how knowledge augmentation enhances agent planning capabilities.

Sources: [README.md:52-54]()

## Knowledge Interaction Datasets

The KnowLM framework includes several datasets specifically designed to enhance knowledge interaction capabilities:

| Dataset Name | Size | Purpose |
|--------------|------|---------|
| KnowLM-Tool | 38,241 examples | Tool learning interactions |
| OceanBench | 11,000 examples | Benchmarking knowledge interaction |

The KnowLM-Tool dataset is particularly relevant for training models to effectively use tools, with examples designed to demonstrate proper tool usage and incorporate execution feedback.

Sources: [README.md:41-46]()

## Future Development

The KnowLM framework's Knowledge Interaction component is continuously evolving, with several planned enhancements:

1. **Expanded tool integration** - Support for more diverse external tools and APIs
2. **Enhanced feedback mechanisms** - More sophisticated learning from interaction results
3. **Advanced multi-agent protocols** - Improved coordination between agents for complex tasks
4. **Integration with knowledge editing** - Combining interactive learning with direct knowledge updates

The roadmap includes developing more sophisticated multi-agent collaboration capabilities and improving the framework's tool learning capabilities through new datasets and techniques.

Sources: [README.md:730-734]()

## Conclusion

Knowledge Interaction represents a critical advancement in LLM capabilities, moving beyond static knowledge representation to dynamic, interactive knowledge utilization. By enabling effective tool use and multi-agent collaboration, KnowLM's Knowledge Interaction component addresses key limitations in traditional language models, particularly in their ability to interact with the external world and leverage specialized tools and knowledge sources.

Sources: [README.md:77]()

---

# Page: Datasets

# Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [README_ZH.md](README_ZH.md)
- [pdf/Knowledge_Editing.pdf](pdf/Knowledge_Editing.pdf)

</details>



This page documents the datasets available within the KnowLM framework for training and evaluating large language models. It provides a comprehensive overview of both pretraining and instruction fine-tuning datasets that power KnowLM models, including information about data composition, sources, processing methodologies, and usage.

## Dataset Overview

KnowLM employs a diverse collection of datasets designed to enhance different aspects of language model capabilities, including general knowledge, reasoning, tool learning, and information extraction in both Chinese and English. This multi-faceted approach enables the development of knowledgeable language models with specialized capabilities.

The datasets are categorized into two main groups:
1. **Pretraining Datasets**: Large-scale text corpora used for base model training
2. **Instruction Fine-tuning Datasets**: Specialized instruction-following datasets for enhancing model capabilities

```mermaid
flowchart TD
    subgraph "KnowLM Dataset Ecosystem"
        PretrainData["Pretraining Datasets"]
        InstructData["Instruction Datasets"]
        
        PretrainData --> ChineseCorp["Chinese Corpora"]
        PretrainData --> EnglishCorp["English Corpora"] 
        PretrainData --> CodeCorp["Code Corpora"]
        
        InstructData --> CoT["KnowLM-CR\n(Chain-of-Thought & Reasoning)"]
        InstructData --> Tool["KnowLM-Tool\n(Tool Learning)"]
        InstructData --> Ocean["OceanBench\n(Ocean Knowledge)"]
        InstructData --> IE["InstructIE\n(Information Extraction)"]
        InstructData --> IEP["IEPile\n(Information Extraction)"]
        
        ChineseCorp --> BaiduBaike["Baidu Baike"]
        ChineseCorp --> Wudao["Wudao Corpus"]
        ChineseCorp --> ChWiki["Chinese Wikipedia"]
        
        EnglishCorp --> LLaMA["LLaMA English Corpus"]
        EnglishCorp --> EnWiki["Extended English Wikipedia"]
        
        CodeCorp --> GitHub["GitHub Code"]
        CodeCorp --> LeetCode["LeetCode Problems"]
    end
```

Sources: [README.md:662-673]()

## Pretraining Datasets

The pretraining phase of KnowLM uses a combination of Chinese, English, and code corpora to build a foundation model with strong multilingual and programming capabilities while preserving the original strengths of LLaMA.

### Dataset Composition

```mermaid
flowchart LR
    subgraph "Pretraining Dataset Composition"
        direction LR
        Total["Total Pretraining\nData"]
        Chinese["Chinese Samples\n(5.5M)"]
        English["English Samples\n(1.5M)"]
        Code["Code Samples\n(0.9M)"]
        
        Total --> Chinese
        Total --> English
        Total --> Code
    end
```

Sources: [README.md:681-681]()

The pretraining dataset consists of:

| Corpus Type | Sample Count | Sources |
|-------------|--------------|---------|
| Chinese     | 5.5 million  | Baidu Baike, Wudao, Chinese Wikipedia |
| English     | 1.5 million  | LLaMA original English corpus, Extended Wikipedia |
| Code        | 0.9 million  | GitHub, LeetCode |

### Chinese Corpora

Chinese text data was collected from three primary sources:
- **Baidu Baike**: A Chinese encyclopedia similar to Wikipedia, containing articles on a wide range of topics
- **Wudao**: A large-scale Chinese text corpus developed for natural language processing tasks
- **Chinese Wikipedia**: Articles from the Chinese version of Wikipedia

### English Corpora

The English data consists of:
- **LLaMA English Corpus**: Samples from the original English corpus used to train LLaMA
- **Extended English Wikipedia**: Additional Wikipedia data crawled from September 2022 to February 2023, extending beyond the August 2022 data used in the original LLaMA training

### Code Corpora

Due to quality concerns with the code in the Pile dataset (which was used in the original LLaMA), KnowLM uses:
- **GitHub**: Code repositories crawled from GitHub
- **LeetCode**: Programming problems and solutions from LeetCode

Sources: [README.md:662-673]()

### Data Processing

KnowLM implements a specialized preprocessing pipeline for the pretraining data:

```mermaid
flowchart TD
    subgraph "Pretraining Data Processing Pipeline"
        RawData["Raw Corpora Data"] --> Clean["Data Cleaning"]
        Clean --> Dedup["Deduplication"]
        Dedup --> Tokenize["Tokenization"]
        Tokenize --> Segment["Document Segmentation"]
        Segment --> GreedyAlgo["Greedy Algorithm\nfor Document Splitting"]
        GreedyAlgo --> FixedLength["Fixed Length Samples\n(1024 tokens)"]
        FixedLength --> IndexCreation["Index Creation"]
        IndexCreation --> Storage["Disk Storage with\nMemory-Mapped Access"]
    end
```

The preprocessing involves:

1. **Data Cleaning**: Heuristic methods to filter out harmful content
2. **Deduplication**: Removal of duplicate data
3. **Tokenization**: Converting text to tokens using the LLaMA tokenizer
4. **Document Segmentation**: A greedy algorithm that splits documents while:
   - Preserving complete sentences
   - Minimizing the number of segments
   - Maximizing the length of each sample (up to 1024 tokens)
5. **Memory-Mapped Access**: Using `mmap` to efficiently load large datasets by storing indices in memory and accessing corresponding data on disk when needed

Sources: [README.md:679-681]()

## Instruction Fine-tuning Datasets

KnowLM provides five specialized instruction datasets for fine-tuning models to follow human instructions and develop specific capabilities:

```mermaid
flowchart TD
    subgraph "Instruction Dataset Statistics"
        InstructData["Instruction\nDatasets"]
        
        InstructData --> CR["KnowLM-CR\n202,333 samples\nChinese & English"]
        InstructData --> Tool["KnowLM-Tool\n38,241 samples\nEnglish"]
        InstructData --> Ocean["OceanBench\n11,000 samples\nEnglish"]
        InstructData --> InstructIE["InstructIE\n364,076 samples\nChinese & English"]
        InstructData --> IEPile["IEPile\n2,000,000+ samples\nChinese & English"]
    end
```

Sources: [README.md:41-47]()

### KnowLM-CR Dataset

**Purpose**: Chain-of-Thought (CoT) reasoning capabilities in both Chinese and English

**Size**: 202,333 samples

**Composition**: Reasoning problems that require step-by-step thinking to solve, including mathematical reasoning, logical reasoning, and commonsense reasoning tasks.

**Language**: Bilingual (Chinese and English)

**Download Links**: 
- Google Drive: [https://drive.google.com/drive/folders/1iJgksjOStk0m9GM0RP9jB6KdNWfJ62Xe?usp=sharing](https://drive.google.com/drive/folders/1iJgksjOStk0m9GM0RP9jB6KdNWfJ62Xe?usp=sharing)
- HuggingFace: [https://huggingface.co/datasets/zjunlp/KnowLM-CR](https://huggingface.co/datasets/zjunlp/KnowLM-CR)

Sources: [README.md:43-43]()

### KnowLM-Tool Dataset

**Purpose**: Tool learning capabilities in English

**Size**: 38,241 samples

**Composition**: Instruction-response pairs for teaching models to use external tools effectively

**Source**: Derived from the paper "Making Language Models Better Tool Learners with Execution Feedback" and associated GitHub repository ([https://github.com/zjunlp/trice](https://github.com/zjunlp/trice))

**Language**: English

**Download Links**:
- Google Drive: [https://drive.google.com/file/d/1PyzXXv_pr2T-FysnCumWTDzFNCvtLDv2/view?usp=sharing](https://drive.google.com/file/d/1PyzXXv_pr2T-FysnCumWTDzFNCvtLDv2/view?usp=sharing)
- HuggingFace: [https://huggingface.co/datasets/zjunlp/KnowLM-Tool](https://huggingface.co/datasets/zjunlp/KnowLM-Tool)

Sources: [README.md:44-44](), [README.md:49-49]()

### OceanBench Dataset

**Purpose**: Benchmark for ocean knowledge

**Size**: 11,000 samples

**Composition**: Evaluation questions related to ocean science and knowledge

**Language**: English

**Download Link**:
- HuggingFace: [https://huggingface.co/datasets/zjunlp/OceanBench](https://huggingface.co/datasets/zjunlp/OceanBench)

Sources: [README.md:45-45]()

### InstructIE Dataset

**Purpose**: Information extraction in both Chinese and English

**Size**: 364,076 samples

**Composition**: Instruction-tuning dataset for information extraction tasks including Named Entity Recognition (NER), Relation Extraction (RE), and Event Extraction (EE)

**Method**: Created using distant supervision on Chinese Wikipedia and Wikidata, covering a wide range of domains

**Source**: Derived from the paper "InstructIE: A Chinese Instruction-based Information Extraction Dataset" and associated GitHub repository ([https://github.com/zjunlp/DeepKE/tree/main/example/llm/InstructKGC](https://github.com/zjunlp/DeepKE/tree/main/example/llm/InstructKGC))

**Note**: Contains some noise due to distant supervision methodology

**Language**: Bilingual (Chinese and English)

**Download Links**:
- HuggingFace: [https://huggingface.co/datasets/zjunlp/InstructIE](https://huggingface.co/datasets/zjunlp/InstructIE)
- WiseModel: [https://www.wisemodel.cn/datasets/zjunlp/InstructIE](https://www.wisemodel.cn/datasets/zjunlp/InstructIE)
- ModelScope: [https://www.modelscope.cn/datasets/ZJUNLP/InstructIE](https://www.modelscope.cn/datasets/ZJUNLP/InstructIE)

Sources: [README.md:46-46](), [README.md:49-49]()

### IEPile Dataset

**Purpose**: Large-scale information extraction in both Chinese and English

**Size**: 2,000,000+ samples

**Composition**: Constructed based on 33 existing information extraction datasets

**Language**: Bilingual (Chinese and English)

**Download Links**:
- HuggingFace: [https://huggingface.co/datasets/zjunlp/iepile](https://huggingface.co/datasets/zjunlp/iepile)
- WiseModel: [https://www.wisemodel.cn/datasets/zjunlp/IEPile](https://www.wisemodel.cn/datasets/zjunlp/IEPile)
- ModelScope: [https://www.modelscope.cn/datasets/ZJUNLP/IEPile](https://www.modelscope.cn/datasets/ZJUNLP/IEPile)

Sources: [README.md:47-47]()

## Dataset Creation for Instruction Fine-tuning

The instruction datasets were created through several methodologies:

```mermaid
flowchart TD
    subgraph "Instruction Dataset Creation Process"
        English["English Datasets\n(Alpaca, CoT, Code)"] --> Translation["GPT-4 Translation"]
        Translation --> Method1["Direct Translation\n(Questions & Answers)"]
        Translation --> Method2["Generate Chinese Responses\nfrom English Questions"]
        
        Method1 --> CoT["CoT Dataset\nCode Dataset"]
        Method2 --> General["General Dataset"]
        
        IESource["Information Extraction\nSources"] --> EnglishIE["English IE\n(CoNLL, ACE, CASIS)"]
        IESource --> ChineseIE["Chinese IE\n(DuEE, PEOPLE DAILY, DuIE)"]
        
        ChineseIE --> KG2I["KG2Instruction\n(InstructIE)"]
        
        KG2I --> DistantSup["Distant Supervision on\nChinese Wikipedia & Wikidata"]
        
        Manual["Manual Construction"] --> GeneralChinese["General Chinese Dataset"]
        GeneralChinese --> TransToEng["Translation to English"]
    end
```

Sources: [README.md:692-699]()

### Translation Methods

To create bilingual instruction datasets, KnowLM employed two GPT-4-based translation approaches:

1. **Direct Translation**: 
   - Source: English instruction-response pairs
   - Process: Translate both questions and answers directly into Chinese
   - Used for: CoT dataset and code dataset

2. **Response Generation**:
   - Source: English questions
   - Process: Input English questions to GPT-4 to generate Chinese responses
   - Used for: General datasets

### Information Extraction Dataset Creation

The information extraction datasets were constructed from:

1. **English IE Datasets**:
   - Sources: CoNLL, ACE, CASIS, etc.
   - Process: Converted to instruction format for information extraction tasks

2. **Chinese IE Datasets**:
   - Sources: DuEE, PEOPLE DAILY, DuIE, etc.
   - Process: Converted to instruction format
   - Additional source: KG2Instruction (InstructIE) - created through distant supervision on Chinese Wikipedia and Wikidata

3. **IEPile**:
   - Methodology: Constructed based on 33 existing information extraction datasets
   - Coverage: Both Chinese and English

Sources: [README.md:692-699]()

## Dataset Distribution for Training

The instruction fine-tuning datasets were distributed as follows:

| Dataset Type | Sample Count |
|--------------|--------------|
| COT Datasets (Chinese, English) | 202,333 |
| General Datasets (Chinese, English) | 105,216 |
| Code Datasets (Chinese, English) | 44,688 |
| Information Extraction Datasets (English) | 537,429 |
| Information Extraction Datasets (Chinese) | 486,768 |

Sources: [README.md:702-709]()

## Dataset-Model Alignment

The following diagram illustrates how specific datasets were used to train different models in the KnowLM ecosystem:

```mermaid
flowchart TD
    subgraph "Dataset-Model Alignment"
        Datasets["KnowLM Datasets"] --> Pretrain["Pretraining\nDatasets"]
        Datasets --> Instruct["Instruction\nDatasets"]
        
        Pretrain --> Base["KnowLM-13B-Base"]
        
        Instruct --> General["General Instruction\nCapabilities"]
        Instruct --> IE["Information Extraction\nCapabilities"]
        Instruct --> Ocean["Ocean Knowledge"]
        Instruct --> KE["Knowledge Extraction"]
        
        Base --> ZhiXi["KnowLM-13B-ZhiXi"]
        Base --> KnowLMIE["KnowLM-13B-IE"]
        Base --> OceanGPT["OceanGPT-7b"]
        Base --> OneKE["OneKE"]
        
        General --> ZhiXi
        IE --> KnowLMIE
        Ocean --> OceanGPT
        KE --> OneKE
        
        CR["KnowLM-CR"] --> General
        Tool["KnowLM-Tool"] --> General
        InstructIE["InstructIE"] --> IE
        IEPile["IEPile"] --> IE
        OceanBench["OceanBench"] --> Ocean
    end
```

Sources: [README.md:33-39](), [README.md:41-47]()

## Using the Datasets

### Accessing the Datasets

All datasets mentioned above are available for download from:
- HuggingFace 🤗
- Google Drive (for some datasets)
- WiseModel (for some datasets)
- ModelScope (for some datasets)

Specific download links are provided in the individual dataset sections.

### Data Format Examples

These datasets follow standard instruction-tuning formats with variations for specific tasks:

**General Instruction Format**:
```
{
  "instruction": "Translate the following sentence into English",
  "input": "我们今天准备去西安看兵马俑。",
  "output": "We are going to see the Terracotta Warriors in Xi'an today."
}
```

**Information Extraction Format**:
```
{
  "instruction": "Extract all entity mentions from the following text and classify them by their types.",
  "input": "Apple Inc. is planning to open a new store in Shanghai, China next month.",
  "output": "Organization: Apple Inc.\nLocation: Shanghai, China"
}
```

## Integration with KnowLM Training Pipeline

The datasets integrate with the training pipeline as illustrated below:

```mermaid
flowchart LR
    subgraph "KnowLM Training Pipeline"
        RawData["Raw Datasets"] --> Preprocess["Data Processing"]
        Preprocess --> Training["Model Training"]
        
        subgraph "Data Processing"
            Cleaning["Cleaning"]
            Filtering["Filtering"]
            Format["Formatting"]
            Tokenization["Tokenization"]
        end
        
        subgraph "Model Training"
            Pretraining["Pretraining with\nChinese/English/Code Corpus"]
            LoRAFT["LoRA Instruction\nFine-tuning"]
        end
        
        Pretraining --> Base["KnowLM-13B-Base"]
        Base --> LoRAFT
        LoRAFT --> Models["Specialized Models:\nZhiXi, IE, OceanGPT, OneKE"]
    end
```

Sources: [README.md:659-681](), [README.md:713-718]()

## Future Dataset Improvements

The KnowLM team continues to develop new datasets to enhance model capabilities:

- Larger-scale pretraining data
- Expanded instruction datasets, including for specialized domains like biomolecules (Mol-Instructions)
- More comprehensive and high-quality information extraction datasets

Sources: [README.md:735-740]()

## Conclusion

The KnowLM framework employs a diverse set of datasets for both pretraining and instruction fine-tuning, with special emphasis on information extraction capabilities in both Chinese and English. These datasets, ranging from general knowledge to specialized domains like information extraction and tool learning, enable the development of knowledgeable language models with diverse capabilities. For detailed usage examples of these datasets for training, see the [Training Pipeline](#4) page.

---

# Page: Usage Examples

# Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [examples/generate_finetune.py](examples/generate_finetune.py)
- [examples/generate_finetune_web.py](examples/generate_finetune_web.py)
- [examples/generate_lora.py](examples/generate_lora.py)

</details>



This page provides practical examples and usage patterns for the KnowLM framework, demonstrating how to use different models in the KnowLM ecosystem for various tasks. For a general overview of the framework and its components, see [KnowLM Overview](#1) and [Architecture and Components](#2).

## Model Inference Methods

KnowLM offers multiple ways to interact with its models, from command-line interfaces to web-based UIs and API endpoints.

```mermaid
flowchart TD
    User["User"] --> CLI["Command Line Interface"]
    User --> WebUI["Web Interface"]
    User --> API["vLLM API Server"]
    
    CLI --> GenFine["generate_finetune.py"]
    CLI --> GenLora["generate_lora.py"]
    
    WebUI --> GenFineWeb["generate_finetune_web.py"]
    WebUI --> GenLoraWeb["generate_lora_web.py"]
    
    API --> LaunchVLLM["launch_vllm.py"]
    
    GenFine --> Models["KnowLM Models"]
    GenLora --> Models
    GenFineWeb --> Models
    GenLoraWeb --> Models
    LaunchVLLM --> Models
    
    Models --> Base["KnowLM-13B-Base"]
    Models --> ZhiXi["KnowLM-13B-ZhiXi"]
    Models --> IE["KnowLM-13B-IE"]
    Models --> OceanGPT["OceanGPT"]
    Models --> OneKE["OneKE"]
```

Sources: [README.md:81-102](), [README.md:159-258]()

## Command-Line Interface Examples

### Using Base Model

The base model can be accessed directly through the command-line using the `generate_finetune.py` script.

```bash
# Interactive mode
python examples/generate_finetune.py --base_model zjunlp/knowlm-13b-base-v1.0 --interactive

# For multi-GPU setups
CUDA_VISIBLE_DEVICES=0,1,2 python examples/generate_finetune.py --base_model zjunlp/knowlm-13b-base-v1.0 --interactive --multi_gpu
```

The example below shows how to run a batch of predefined test cases against the base model:

```bash
# Run predefined test cases
python examples/generate_finetune.py --base_model zjunlp/knowlm-13b-base-v1.0
```

Sources: [README.md:166-178](), [examples/generate_finetune.py:25-44]()

### Using Instruction-Tuned Models

For instruction-tuned models like KnowLM-13B-ZhiXi or KnowLM-13B-IE, you can use the `generate_lora.py` script:

```bash
# Test general capabilities
python examples/generate_lora.py --base_model zjunlp/knowlm-13b-zhixi --run_general_cases

# Test information extraction capabilities
python examples/generate_lora.py --base_model zjunlp/knowlm-13b-ie --run_ie_cases
```

Sources: [README.md:145-154](), [examples/generate_lora.py:66-87]()

## Web Interface Examples

### Base Model Web Interface

For a more user-friendly interface with adjustable parameters, use the web interface:

```bash
python examples/generate_finetune_web.py --base_model zjunlp/knowlm-13b-base-v1.0

# For multi-GPU setups
CUDA_VISIBLE_DEVICES=0,1,2 python examples/generate_finetune_web.py --base_model zjunlp/knowlm-13b-base-v1.0 --multi_gpu
```

The web interface provides sliders to adjust generation parameters:

```mermaid
flowchart LR
    WebUI["Web Interface"] --> Params["Generation Parameters"]
    
    Params --> Temperature["Temperature: 0.0-1.0"]
    Params --> TopP["Top-p: 0.0-1.0"]
    Params --> TopK["Top-k: 0-100"]
    Params --> Beams["Beam count: 1-4"]
    Params --> MaxTokens["Max tokens: 1-2000"]
    Params --> RepPenalty["Repetition Penalty: 1.0-2.0"]
    
    Temperature --> Model["KnowLM Model"]
    TopP --> Model
    TopK --> Model
    Beams --> Model
    MaxTokens --> Model
    RepPenalty --> Model
    
    Model --> Output["Generated Text"]
```

Sources: [README.md:183-216](), [examples/generate_finetune_web.py:121-157]()

### Instruction-Tuned Model Web Interface

Similar to the base model, you can access the instruction-tuned models through a web interface:

```bash
python examples/generate_lora_web.py --base_model zjunlp/knowlm-13b-zhixi

# For multi-GPU setups
CUDA_VISIBLE_DEVICES=0,1,2 python examples/generate_lora_web.py --base_model zjunlp/knowlm-13b-zhixi --multi_gpu
```

The instruction-tuned model interface accepts both an instruction and optional input text, particularly useful for information extraction tasks.

Sources: [README.md:198-205]()

## vLLM API Server Examples

For production environments or programmatic access, KnowLM supports deployment as an API server using vLLM:

```bash
# Launch vLLM API server
CUDA_VISIBLE_DEVICES=1,2 python inference/launch_vllm.py \
    --port 8090 \
    --model data/zhixi-13B \
    --use-np-weights \
    --max-num-batched-tokens 8000 \
    --dtype half \
    --tensor-parallel-size 2
```

Query the API using HTTP requests:

```bash
curl -X POST "http://127.0.0.1:8090/generate" \
  -H 'Content-Type: application/json' \
  -d '{"instruction": "你好", "input": "", "parameters": {"top_p": 0.7, "max_tokens": 256}}'
```

Sources: [README.md:227-257]()

## Task-Specific Examples

### General Text Generation Examples

The table below shows examples of general text generation tasks with recommended parameters:

| Task Type | Example Prompt | Recommended Parameters |
|-----------|---------------|------------------------|
| Creative Writing | "请写一首以赞美夏天为主题的现代诗。" | `temperature=0.5`, `num_beams=4`, `repetition_penalty=1.1` |
| Knowledge Q&A | "请你背诵《静夜思》" | `temperature=0.1`, `num_beams=3`, `repetition_penalty=1.3` |
| Translation | "请将以下诗句翻译成英文：会当凌绝顶、一览众山小" | `temperature=0.2`, `num_beams=4`, `repetition_penalty=1.3` |
| Code Generation | "使用python写一个二分查找的代码" | `temperature=0.2`, `num_beams=4`, `repetition_penalty=1.3` |
| Math Reasoning | "如果3x+1=10，那么x等于多少？" | `temperature=0.2`, `num_beams=4`, `repetition_penalty=1.3` |

Sources: [examples/generate_lora.py:67-75]()

### Information Extraction Examples

KnowLM excels at information extraction tasks. Here's how to perform different types of information extraction:

```mermaid
flowchart TD
    Input["Input Text"] --> Prompting["Information Extraction Prompting"]
    
    Prompting --> NER["Named Entity Recognition"]
    Prompting --> RE["Relation Extraction"]
    Prompting --> EE["Event Extraction"]
    
    NER --> EntityOutput["Entity + Type Pairs"]
    RE --> RelationOutput["Relation Triples"]
    EE --> EventOutput["Event + Arguments"]
    
    EntityOutput --> JSON["JSON/Structured Format"]
    RelationOutput --> JSON
    EventOutput --> JSON
```

#### Named Entity Recognition Example

To extract entities and their types:

```
Instruction: 从给定的文本中提取出可能的实体和实体类型，可选的实体类型为['地点', '人名']，以（实体，实体类型）的格式回答。

Input: John昨天在纽约的咖啡馆见到了他的朋友Merry。他们一起喝咖啡聊天，计划着下周去加利福尼亚（California）旅行。他们决定一起租车并预订酒店。他们先计划在下周一去圣弗朗西斯科参观旧金山大桥，下周三去洛杉矶拜访Merry的父亲威廉。
```

Recommended parameters: `num_beams=2`, `temperature=0.4`, `repetition_penalty=1.3`

Sources: [examples/generate_lora.py:79-84]()

#### Relation Extraction Example

To extract relation triples:

```
Instruction: 我希望你根据关系列表从给定的输入中抽取所有可能的关系三元组，并以JSON字符串[{'head':'', 'relation':'', 'tail':''}, ]的格式回答，relation可从列表['位于', '别名', '朋友', '父亲', '女儿']中选取。

Input: John昨天在纽约的咖啡馆见到了他的朋友Merry。他们一起喝咖啡聊天，计划着下周去加利福尼亚（California）旅行。他们决定一起租车并预订酒店。他们先计划在下周一去圣弗朗西斯科参观旧金山大桥，下周三去洛杉矶拜访Merry的父亲威廉。
```

Recommended parameters: `num_beams=4`, `temperature=0.2`, `repetition_penalty=1.3`

Sources: [examples/generate_lora.py:79-84]()

#### Event Extraction Example

To extract events and their arguments:

```
Instruction: 我将给你个输入，请根据事件类型列表：['旅游行程']，论元角色列表：['旅游地点', '旅游时间', '旅游人员']，从输入中抽取出可能包含的事件，并以(事件触发词,事件类型,[(事件论元,论元角色)])的形式回答。

Input: John昨天在纽约的咖啡馆见到了他的朋友Merry。他们一起喝咖啡聊天，计划着下周去加利福尼亚（California）旅行。他们决定一起租车并预订酒店。他们先计划在下周一去圣弗朗西斯科参观旧金山大桥，下周三去洛杉矶拜访Merry的父亲威廉。
```

Recommended parameters: `num_beams=4`, `temperature=0.2`, `repetition_penalty=1.3`

Sources: [examples/generate_lora.py:79-84](), [README.md:260-262]()

### Knowledge Enhancement Examples

#### Knowledge Editing with EasyEdit

KnowLM supports knowledge editing through the EasyEdit module. Here's a basic example of how to use it:

```python
from easyeditor import MENDHyperParams
from easyeditor import BaseEditor

# Define the editor
hparams = MENDHyperParams.from_hparams('./hparams/MEND/gpt2-xl')
editor = BaseEditor.from_hparams(hparams)

# Edit the model
metrics, edited_model, _ = editor.edit(
    prompts=prompts,
    ground_truth=ground_truth,
    target_new=target_new,
    locality_inputs=locality_inputs,
    keep_original_weight=True
)
```

Use cases for knowledge editing include:

1. Correcting factual inaccuracies
2. Updating outdated information
3. Addressing biased knowledge in the model

Sources: [README.md:275-323]()

## Decoding Strategies for Different Tasks

Different tasks benefit from different decoding strategies. Here are recommendations based on the specific task requirements:

| Task Category | Decoding Strategy | Parameters | Use Case |
|---------------|-------------------|------------|----------|
| Creative Generation | Sampling | Higher `temperature` (0.5-0.7), Higher `top_p` (0.9), Lower `repetition_penalty` (1.1) | Creative writing, poetry, storytelling |
| Factual Generation | Beam Search | Lower `temperature` (0.1-0.3), Higher `num_beams` (3-4), Higher `repetition_penalty` (1.3-1.5) | Knowledge questions, summarization, translation |
| Information Extraction | Beam Search | Lower `temperature` (0.1-0.3), Moderate `num_beams` (2-4), Moderate `repetition_penalty` (1.3) | Entity/relation/event extraction, structured output |
| Code Generation | Constrained Search | Lower `temperature` (0.1-0.3), Higher `num_beams` (3-4), Higher `repetition_penalty` (1.3-1.6) | Programming tasks, generating valid code |

Sources: [README.md:220-225](), [examples/generate_lora.py:67-87]()

## Parameter Tuning Recommendations

When using KnowLM models, it's important to understand how different parameters affect generation:

```mermaid
flowchart LR
    subgraph "Input Parameters"
        Temperature["Temperature"]
        TopP["Top-p (nucleus sampling)"]
        TopK["Top-k"]
        Beams["Number of beams"]
        RepPenalty["Repetition penalty"]
        MaxTokens["Maximum new tokens"]
    end
    
    subgraph "Generation Characteristics"
        Creativity["Creativity"]
        Accuracy["Factual accuracy"]
        Structure["Structured output"]
        Coherence["Coherence"]
        Length["Response length"]
    end
    
    Temperature -- "Higher increases" --> Creativity
    Temperature -- "Lower increases" --> Accuracy
    Temperature -- "Lower increases" --> Structure
    
    TopP -- "Higher increases" --> Creativity
    TopP -- "Lower increases" --> Structure
    
    TopK -- "Lower increases" --> Creativity
    TopK -- "Higher increases" --> Accuracy
    
    Beams -- "Higher increases" --> Accuracy
    Beams -- "Higher increases" --> Structure
    Beams -- "Higher increases" --> Coherence
    
    RepPenalty -- "Higher increases" --> Coherence
    RepPenalty -- "Higher reduces" --> Length
    
    MaxTokens -- "Controls" --> Length
```

Recommendations for parameter tuning:

1. **Start with defaults**: Begin with the recommended parameters for your task category
2. **Iterative refinement**: Adjust one parameter at a time and observe results
3. **Task-specific tuning**: Consider what aspects of generation quality are most important for your specific task

Sources: [README.md:220-225](), [examples/generate_finetune_web.py:122-156]()

## Model Selection Guide

Choosing the right model for your task is crucial:

| Model | Best For | Input Format | Example Use Cases |
|-------|----------|--------------|-------------------|
| KnowLM-13B-Base | General knowledge, code generation, translation | Direct prompting | Research, exploratory use, foundation for fine-tuning |
| KnowLM-13B-ZhiXi | General instructions, dialogue, knowledge tasks | Instruction + optional input | Chatbots, virtual assistants, general task automation |
| KnowLM-13B-IE | Information extraction | Structured instructions + text input | NER, relation extraction, event extraction, knowledge graph construction |
| OceanGPT | Ocean knowledge | Instruction + optional input | Marine science applications, ocean-related queries |
| OneKE | Knowledge extraction | Structured instructions + text input | Multi-agent knowledge extraction, complex information extraction |

Sources: [README.md:32-39](), [README.md:70-77]()

---

# Page: Information Extraction

# Information Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [examples/generate_finetune_web.py](examples/generate_finetune_web.py)
- [examples/generate_lora.py](examples/generate_lora.py)

</details>



Information Extraction (IE) in KnowLM enables the extraction of structured information from unstructured text. This page documents how to use KnowLM's capabilities for various information extraction tasks, including Named Entity Recognition (NER), Relation Extraction (RE), and Event Extraction (EE).

For general information about KnowLM's architecture and components, see [Architecture and Components](#2). For knowledge enhancement capabilities, see [Knowledge Enhancement](#6).

## Overview of Information Extraction in KnowLM

KnowLM provides specialized models and techniques for extracting structured information from text. These capabilities are essential for transforming unstructured natural language into structured knowledge that can be used in downstream applications.

The framework supports three main information extraction tasks:

1. **Named Entity Recognition (NER)**: Identifying and classifying named entities in text into predefined categories
2. **Relation Extraction (RE)**: Identifying relationships between entities in text
3. **Event Extraction (EE)**: Identifying events, their types, and arguments from text

### Information Extraction Workflow

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        Input["Unstructured Text Input"]
        Instruction["IE Task Instruction"]
    end
    
    subgraph "KnowLM Processing"
        Model["KnowLM-13B-IE Model"]
        Tokenizer["LlamaTokenizer"]
        Generation["Structured Generation"]
    end
    
    subgraph "Structured Output Space"
        NER["Named Entities"]
        RE["Relation Triples"]
        EE["Event Structures"]
    end
    
    Input --> Tokenizer
    Instruction --> Tokenizer
    Tokenizer --> Model
    Model --> Generation
    Generation --> NER
    Generation --> RE
    Generation --> EE
    
    style KnowLM fill:#f5f5f5,stroke:#333
```

Sources: [examples/generate_lora.py:79-86](), [README.md:36-37]()

## Available IE Models

KnowLM provides specialized models for information extraction tasks:

| Model Name | Base | Version | Purpose |
|------------|------|---------|---------|
| KnowLM-13B-IE | LLaMA1 | V1.0 | General information extraction |
| OneKE | LLaMA2 | V1.0 | Information and knowledge extraction |

These models are fine-tuned versions of the base KnowLM models, optimized specifically for information extraction tasks through instruction tuning with IE-specific datasets.

### Model Architecture

```mermaid
flowchart TD
    subgraph "Model Architecture"
        BaseModel["KnowLM-13B-Base"]
        IEModel["KnowLM-13B-IE"]
        OneKE["OneKE"]
        
        BaseModel -->|"LoRA Fine-tuning with\nIE Datasets"| IEModel
        BaseModel -->|"LoRA Fine-tuning with\nKnowledge Extraction Datasets"| OneKE
    end
    
    subgraph "Datasets"
        IEPile["IEPile Dataset\n(2M+ examples)"]
        InstructIE["InstructIE Dataset\n(364K examples)"]
        OtherDatasets["CoNLL, ACE, DuEE, etc."]
    end
    
    IEPile --> IEModel
    InstructIE --> IEModel
    OtherDatasets --> IEModel
    IEPile --> OneKE
```

Sources: [README.md:36-39](), [README.md:46-47]()

## IE Training Datasets

KnowLM's IE models are trained on specialized datasets:

1. **InstructIE**: A Chinese instruction-based IE dataset with 364,076 examples, created using distant supervision on Chinese Wikipedia and Wikidata.
   
2. **IEPile**: A large-scale bilingual (Chinese and English) IE dataset with over 2 million examples, constructed from 33 existing IE datasets.

3. **Other Datasets**: Additional datasets like CoNLL, ACE, CASIS (English), and DuEE, People Daily, DuIE (Chinese).

The training datasets are designed to cover a wide range of domains and entity/relation types, making the models versatile for different extraction tasks.

Sources: [README.md:46-47](), [README.md:697-698]()

## Using KnowLM for Information Extraction

### Running IE Tasks

To use KnowLM for information extraction tasks, you can use the `generate_lora.py` script with the specialized IE model:

```bash
python examples/generate_lora.py --base_model zjunlp/knowlm-13b-ie --run_ie_cases
```

For web-based interaction:

```bash
python examples/generate_lora_web.py --base_model zjunlp/knowlm-13b-ie
```

For multi-GPU usage:

```bash
CUDA_VISIBLE_DEVICES=0,1,2 python examples/generate_lora_web.py --base_model zjunlp/knowlm-13b-ie --multi_gpu
```

Sources: [README.md:145-149](), [README.md:199-209]()

### Information Extraction Prompts

KnowLM models use carefully designed prompts to extract different types of structured information. Here are some example prompts for different IE tasks:

```mermaid
flowchart LR
    subgraph "Natural Language Prompts"
        NER_Prompt["Entity Extraction Prompt"]
        RE_Prompt["Relation Extraction Prompt"]
        EE_Prompt["Event Extraction Prompt"]
    end
    
    subgraph "evaluate() Function"
        Process["Process Instruction + Input"]
        Generate["Generate Structured Output"]
    end
    
    subgraph "Structured Outputs"
        NER_Output["(Entity, Type)"]
        RE_Output["JSON: {head, relation, tail}"]
        EE_Output["(Trigger, EventType, [(Argument, Role)])"]
    end
    
    NER_Prompt --> Process
    RE_Prompt --> Process
    EE_Prompt --> Process
    
    Process --> Generate
    Generate --> NER_Output
    Generate --> RE_Output
    Generate --> EE_Output
```

Sources: [examples/generate_lora.py:79-86](), [README.md:262-263]()

#### Named Entity Recognition (NER)

```
从给定的文本中提取出可能的实体和实体类型，可选的实体类型为['地点', '人名']，以（实体，实体类型）的格式回答。
```

This prompt asks the model to extract entities and their types from the input text, with available entity types being 'location' and 'person name', and to format the response as (entity, entity type).

#### Relation Extraction (RE)

```
我希望你根据关系列表从给定的输入中抽取所有可能的关系三元组，并以JSON字符串[{'head':'', 'relation':'', 'tail':''}, ]的格式回答，relation可从列表['位于', '别名', '朋友', '父亲', '女儿']中选取。
```

This prompt asks the model to extract relation triples based on a list of relations ('located in', 'alias', 'friend', 'father', 'daughter') and format the results as a JSON string with head, relation, and tail fields.

#### Event Extraction (EE)

```
我将给你个输入，请根据事件类型列表：['旅游行程']，论元角色列表：['旅游地点', '旅游时间', '旅游人员']，从输入中抽取出可能包含的事件，并以(事件触发词,事件类型,[(事件论元,论元角色)])的形式回答。
```

This prompt asks the model to extract events of type 'travel itinerary' with argument roles 'travel location', 'travel time', and 'travel personnel', and format the response as (trigger word, event type, [(argument, role)]).

Sources: [examples/generate_lora.py:79-86]()

## Example Use Cases

### Sample Input Text

```
John昨天在纽约的咖啡馆见到了他的朋友Merry。他们一起喝咖啡聊天，计划着下周去加利福尼亚（California）旅行。他们决定一起租车并预订酒店。他们先计划在下周一去圣弗朗西斯科参观旧金山大桥，下周三去洛杉矶拜访Merry的父亲威廉。
```

### Example Outputs

For Named Entity Recognition:
```
(John, 人名), (纽约, 地点), (Merry, 人名), (加利福尼亚, 地点), (California, 地点), (圣弗朗西斯科, 地点), (旧金山大桥, 地点), (洛杉矶, 地点), (Merry, 人名), (威廉, 人名)
```

For Relation Extraction:
```
[
  {"head": "John", "relation": "朋友", "tail": "Merry"},
  {"head": "加利福尼亚", "relation": "别名", "tail": "California"},
  {"head": "旧金山大桥", "relation": "位于", "tail": "圣弗朗西斯科"},
  {"head": "威廉", "relation": "父亲", "tail": "Merry"}
]
```

For Event Extraction:
```
(旅行, 旅游行程, [(加利福尼亚, 旅游地点), (下周, 旅游时间), (John, 旅游人员), (Merry, 旅游人员)])
(参观, 旅游行程, [(圣弗朗西斯科, 旅游地点), (下周一, 旅游时间), (John, 旅游人员), (Merry, 旅游人员)])
(拜访, 旅游行程, [(洛杉矶, 旅游地点), (下周三, 旅游时间), (John, 旅游人员), (Merry, 旅游人员)])
```

Sources: [examples/generate_lora.py:79-86](), [README.md:478-486]()

## Generation Parameters for IE Tasks

For optimal information extraction results, the following generation parameters are recommended:

| Parameter | Recommended Value | Purpose |
|-----------|------------------|---------|
| num_beams | 4 | Controls beam search width |
| temperature | 0.2 | Controls randomness (lower = more deterministic) |
| repetition_penalty | 1.3 | Prevents repetition in generated text |
| top_p | 0.75 | Nucleus sampling parameter |
| top_k | 40 | Limits vocabulary options during generation |
| max_new_tokens | 512 | Maximum length of generated response |

```mermaid
flowchart TD
    Input["Input Text + IE Task Prompt"] --> Tokenizer
    Tokenizer["LlamaTokenizer"] --> Model["LlamaForCausalLM"]
    Model --> GenerationConfig["GenerationConfig\n- num_beams\n- temperature\n- repetition_penalty\n- top_p\n- top_k"]
    GenerationConfig --> Output["Structured IE Output"]
    
    subgraph "evaluate() Function"
        Tokenizer
        Model
        GenerationConfig
    end
```

Sources: [examples/generate_lora.py:178-218](), [examples/generate_lora.py:79-86]()

## Integration with Broader KnowLM Framework

Information Extraction in KnowLM serves as a foundation for other knowledge-related capabilities in the framework:

```mermaid
flowchart TD
    IE["Information Extraction\n(KnowLM-13B-IE, OneKE)"]
    KP["Knowledge Prompting"]
    KE["Knowledge Editing\n(EasyEdit)"]
    KI["Knowledge Interaction"]
    RAG["Knowledge Augmentation\n(RAG)"]
    
    IE -->|"Extracted Structured\nKnowledge"| KP
    IE -->|"Structured Facts\nfor Editing"| KE
    IE -->|"Extracted Knowledge\nfor Interaction"| KI
    IE -->|"Structured Knowledge\nfor Retrieval"| RAG
    
    subgraph "Knowledge Enhancement"
        KP
        KE
        KI
        RAG
    end
```

Sources: [README.md:71-77]()

## Best Practices for Information Extraction

1. **Task-Specific Prompting**: Use clear, specific prompts that define the exact extraction task, including entity types, relation types, or event types.

2. **Tuning Generation Parameters**: For more deterministic extraction, use lower temperature (0.2) and higher beam search (4). For complex extraction scenarios, adjust repetition penalty accordingly.

3. **Output Format Specification**: Clearly specify the desired output format in the prompt (JSON, tuples, etc.) for consistent extraction results.

4. **Multilingual Extraction**: KnowLM models support both Chinese and English extraction. For bilingual text, specify preferred output language in the prompt.

5. **Domain Adaptation**: For domain-specific extraction, consider performing additional fine-tuning with domain data using LoRA.

Sources: [README.md:220-225](), [README.md:754-760]()

## Limitations and Future Work

While KnowLM provides strong information extraction capabilities, there are some limitations:

1. **Extraction Errors**: The models may produce extraction errors in complex or ambiguous texts.

2. **Domain Specificity**: Performance may vary across domains not well-represented in the training data.

3. **Structured Output Consistency**: The model may occasionally deviate from the requested output format.

Future work on information extraction in KnowLM includes:

1. Enhancing semantic understanding in both Chinese and English
2. Introducing more high-quality instruction data
3. Improving model performance across specialized domains
4. Supporting more complex extraction tasks and output formats

Sources: [README.md:483-484]()

---

# Page: Development and Community

# Development and Community

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitpod.yml](.gitpod.yml)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This page provides guidelines for contributing to the KnowLM project, information about community standards, and details on how to get involved in the development process. For information about using KnowLM's components, please refer to [KnowLM Overview](#1), [Architecture and Components](#2), or [Inference and Deployment](#5).

## 1. Getting Involved

KnowLM is an open-source project that welcomes contributions from developers, researchers, and practitioners. This section outlines how you can contribute effectively to the codebase and community.

### 1.1 Community Structure

The KnowLM project is maintained by contributors from the ZJUNLP group and the broader open-source community.

```mermaid
graph TD
    subgraph "Project Structure"
        Core["Core Maintainers"]
        Contributors["Regular Contributors"]
        FirstTime["First-time Contributors"]
        Users["Users"]
    end
    
    Core -->|"Review & Merge"| Contributors
    Contributors -->|"Submit PRs"| Core
    FirstTime -->|"Submit Issues/PRs"| Contributors
    Users -->|"Report Issues"| FirstTime
    Users -->|"Provide Feedback"| Core
```

Sources: [README.md:104-107]()

### 1.2 Contribution Workflow

The standard workflow for contributing to KnowLM follows these steps:

```mermaid
flowchart LR
    subgraph "Preparation"
        Fork["Fork Repository"] --> Clone["Clone Repository"]
        Clone --> Setup["Set Up Environment"]
    end
    
    subgraph "Development"
        Setup --> Branch["Create Branch"]
        Branch --> Code["Implement Changes"]
        Code --> Test["Test Changes"]
    end
    
    subgraph "Submission"
        Test --> Commit["Commit Changes"]
        Commit --> Push["Push to Fork"]
        Push --> PR["Create Pull Request"]
        PR --> Review["Address Feedback"]
        Review --> Merge["Merged to Main"]
    end
```

Sources: [README.md:104-107]()

## 2. Development Environment Setup

KnowLM supports two methods for setting up a development environment:

### 2.1 Manual Setup

```bash
git clone https://github.com/zjunlp/KnowLM.git
cd KnowLM
conda create -n knowlm python=3.9 -y
conda activate knowlm
pip install torch==1.13.1+cu116 --extra-index-url https://download.pytorch.org/whl/cu116
pip install -r requirements.txt
```

### 2.2 Docker Setup

```bash
docker pull zjunlp/knowlm:v.1
docker run -it zjunlp/knowlm:v.1 /bin/bash
```

Sources: [README.md:116-128](), [.gitpod.yml:7-9]()

## 3. Community Guidelines

### 3.1 Code of Conduct

KnowLM adheres to a comprehensive Code of Conduct to ensure a welcoming and inclusive community environment.

```mermaid
graph TD
    subgraph "Expected Behavior"
        A["Welcoming Language"] 
        B["Respect for Differences"]
        C["Constructive Feedback"]
        D["Community Focus"]
        E["Showing Empathy"]
    end
    
    subgraph "Prohibited Behavior"
        F["Sexualized Language"]
        G["Derogatory Comments"]
        H["Harassment"]
        I["Privacy Violations"]
        J["Unprofessional Conduct"]
    end
    
    subgraph "Enforcement Process"
        K["Correction"] --> L["Warning"]
        L --> M["Temporary Ban"]
        M --> N["Permanent Ban"]
    end
```

The full Code of Conduct details the enforcement process for violations, which scales from private warnings for minor infractions to permanent bans for serious or repeated violations.

Sources: [CODE_OF_CONDUCT.md:4-65]()

### 3.2 Issue Reporting

When reporting issues with KnowLM:

1. First search existing issues to avoid duplicates
2. Provide detailed information including:
   - Specific error messages
   - Code file and execution command used
   - Environment details (whether following requirements.txt or using Docker)
   - Any other relevant context

Using this format helps maintainers quickly diagnose and resolve problems.

Sources: [README.md:764-769]()

## 4. Technical Contribution Areas

KnowLM consists of several components that welcome community contributions. This diagram shows the main areas where development is ongoing:

```mermaid
graph TD
    KnowLM["KnowLM Framework"] --> DataProc["Data Processing"]
    KnowLM --> Pretrain["Pre-training"]
    KnowLM --> Finetune["Fine-tuning"]
    KnowLM --> ModelZoo["Model Zoo"]
    KnowLM --> KnowledgeEnhance["Knowledge Enhancement"]
    KnowLM --> Inference["Inference & Deployment"]
    
    ModelZoo --> Base["KnowLM-13B-Base"]
    ModelZoo --> ZhiXi["KnowLM-13B-ZhiXi"]
    ModelZoo --> IE["KnowLM-13B-IE"]
    ModelZoo --> OceanGPT["OceanGPT"]
    ModelZoo --> OneKE["OneKE"]
    
    KnowledgeEnhance --> EasyInstruct["EasyInstruct"]
    KnowledgeEnhance --> RAG["RAG"]
    KnowledgeEnhance --> EasyDetect["EasyDetect"]
    KnowledgeEnhance --> EasyEdit["EasyEdit"]
    
    Pretrain --> PretrainPipeline["LLaMA-X Pretraining"]
    Finetune --> LoRA["LoRA Fine-tuning"]
    
    Inference --> VLLM["vLLM Serving"]
    Inference --> CLI["Command-line Interface"]
    Inference --> Web["Web Interface"]
```

Sources: [README.md:18-26](), [README.md:64-77]()

### 4.1 Knowledge Enhancement Technologies

A key focus area for KnowLM development is knowledge enhancement capabilities:

```mermaid
graph TD
    Knowledge["Knowledge Enhancement"] --> Prompting["Knowledge Prompting"]
    Knowledge --> Editing["Knowledge Editing"]
    Knowledge --> Interaction["Knowledge Interaction"]
    
    Prompting --> StructuredData["Structured Data Prompts"]
    Prompting --> Constraints["Knowledge Constraints"]
    Prompting --> Extraction["Knowledge Extraction"]
    
    Editing --> Fallacy["Knowledge Fallacy"]
    Editing --> Alignment["Knowledge Alignment"]
    Editing --> EasyEdit["EasyEdit Module"]
    
    Interaction --> Feedback["Interaction & Feedback"]
    Interaction --> ToolLearning["Tool Learning"]
    Interaction --> MultiAgent["Multi-agent Collaboration"]
    
    EasyEdit --> MEND["MEND Method"]
    EasyEdit --> KN["KN Method"]
    EasyEdit --> IKE["IKE Method"]
    EasyEdit --> ROME["ROME Method"]
```

Sources: [README.md:64-77]()

### 4.2 Development Pipeline

The development of KnowLM features follows this pipeline, offering multiple entry points for contribution:

```mermaid
flowchart LR
    subgraph "Data Preparation"
        RawData["Raw Data"] --> Preprocess["Data Preprocessing"]
        Preprocess --> TrainingData["Training Data"]
    end
    
    subgraph "Training Pipeline"
        TrainingData --> Pretrain["Pre-training"]
        Pretrain --> BaseModel["Base Model"]
        BaseModel --> Finetune["LoRA Fine-tuning"]
        Finetune --> FinalModels["Specialized Models"]
    end
    
    subgraph "Inference Systems"
        FinalModels --> CLI["Command-line Interface"]
        FinalModels --> WebUI["Web Interface"]
        FinalModels --> VLLM["vLLM API Server"]
        
        CLI --> GenerateLora["generate_lora.py"]
        CLI --> GenerateFinetune["generate_finetune.py"]
        WebUI --> GenerateLoraWeb["generate_lora_web.py"]
        WebUI --> GenerateFinetuneWeb["generate_finetune_web.py"]
        VLLM --> LaunchVLLM["launch_vllm.py"]
    end
```

Sources: [README.md:116-248]()

## 5. Project Roadmap and Opportunities

### 5.1 Current Limitations

The KnowLM team acknowledges several limitations that present opportunities for contributors:

| Limitation | Description | Contribution Opportunity |
|------------|-------------|--------------------------|
| Instruction tuning approach | Currently uses LoRA instead of full parameter tuning | Implement full parameter tuning |
| Conversation capability | Limited support for multi-turn conversations | Improve dialogue management |
| Output safety | Potential for toxic outputs in certain scenarios | Enhance safety guardrails |
| Training completeness | Incomplete pretraining with prepared data | Expand pretraining corpus and compute |
| Inference performance | Optimization needed for production deployment | Improve inference speed and efficiency |

Sources: [README.md:721-731]()

### 5.2 Planned Improvements

The project roadmap includes the following priority items:

- Instruction tuning using full parameter fine-tuning (rather than LoRA)
- Updated instruction tuning weights using LoRA
- New models based on Llama-7b and Falcon-7b architectures
- Enhanced capabilities for molecule and protein generation with Mol-Instructions
- Multi-agent knowledge extraction across various scenarios (OneKE framework)

Sources: [README.md:735-740](), [README.md:51-53]()

## 6. Communication Channels

The primary communication channels for the KnowLM community are:

- GitHub Issues: For bug reports and feature requests
- GitHub Discussions: For general questions and community discussions
- Pull Requests: For code contributions and reviews

For security-related concerns, contact project maintainers directly rather than creating public issues.

Sources: [README.md:31]()

## 7. License and Legal

### 7.1 MIT License

KnowLM is released under the MIT License, which provides the following permissions:

- Commercial use
- Modification
- Distribution
- Private use

The license requires inclusion of the copyright notice and license in all copies or substantial portions of the software.

Sources: [LICENSE:1-21]()

### 7.2 Contributor Recognition

All contributors to KnowLM are acknowledged on the project's GitHub page. The project uses the "contrib.rocks" service to visualize and recognize contributors.

```
All Thanks To Our Contributors:
<a href="https://github.com/zjunlp/KnowLM/graphs/contributors">
  <img src="https://contrib.rocks/image?repo=zjunlp/KnowLM" />
</a>
```

Sources: [README.md:104-107]()

## 8. Getting Started with Contributing

If you're interested in contributing to KnowLM, here are the recommended steps:

1. **Explore the codebase**: Familiarize yourself with the architecture and existing components
2. **Check issues**: Look for issues labeled "good first issue" or "help wanted"
3. **Join discussions**: Participate in community discussions to understand project needs
4. **Start small**: Begin with documentation improvements or minor bug fixes
5. **Follow guidelines**: Adhere to the contribution workflow and code standards
6. **Ask questions**: Don't hesitate to ask for clarification in issues or discussions

By following these steps, you can effectively contribute to the KnowLM project and become an active member of the community.

Sources: [README.md:116-248]()