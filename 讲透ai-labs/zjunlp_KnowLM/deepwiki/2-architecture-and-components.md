<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/KnowLM · page 2 Architecture and Components · fetched 2026-11-19 -->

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

