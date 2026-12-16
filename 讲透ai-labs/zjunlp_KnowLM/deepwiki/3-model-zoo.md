<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/KnowLM · page 3 Model Zoo · fetched 2026-11-19 -->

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

