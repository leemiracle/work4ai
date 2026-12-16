<!-- source: DeepWiki mcp.deepwiki.com · repo PaddlePaddle/PaddleNLP · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/pipelines.yml](.github/workflows/pipelines.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [Makefile](Makefile)
- [README.md](README.md)
- [README_en.md](README_en.md)
- [docs/.readthedocs.yaml](docs/.readthedocs.yaml)
- [llm/README.md](llm/README.md)
- [llm/application/distill/README.md](llm/application/distill/README.md)
- [llm/application/information_extraction/README.md](llm/application/information_extraction/README.md)
- [llm/application/information_extraction/doccano.md](llm/application/information_extraction/doccano.md)
- [llm/docs/predict/best_practices.md](llm/docs/predict/best_practices.md)
- [llm/docs/predict/deepseek.md](llm/docs/predict/deepseek.md)
- [llm/docs/predict/inference.md](llm/docs/predict/inference.md)
- [llm/docs/predict/installation.md](llm/docs/predict/installation.md)
- [llm/docs/predict/llama.md](llm/docs/predict/llama.md)
- [llm/docs/predict/mixtral.md](llm/docs/predict/mixtral.md)
- [llm/docs/predict/qwen.md](llm/docs/predict/qwen.md)
- [llm/docs/predict/speculative_decoding.md](llm/docs/predict/speculative_decoding.md)
- [llm/server/README.md](llm/server/README.md)
- [llm/server/docs/deploy_usage_tutorial.md](llm/server/docs/deploy_usage_tutorial.md)
- [llm/server/docs/general_model_inference.md](llm/server/docs/general_model_inference.md)
- [llm/server/docs/static_models.md](llm/server/docs/static_models.md)
- [paddlenlp/__init__.py](paddlenlp/__init__.py)
- [pyproject.toml](pyproject.toml)
- [requirements-dev.txt](requirements-dev.txt)
- [requirements.txt](requirements.txt)
- [scripts/get_modified_files.py](scripts/get_modified_files.py)
- [scripts/should_deploy.py](scripts/should_deploy.py)
- [setup.py](setup.py)
- [tests/requirements.txt](tests/requirements.txt)

</details>



## Introduction to PaddleNLP

PaddleNLP is a Large Language Model (LLM) development suite based on the PaddlePaddle deep learning framework. It provides comprehensive tools and capabilities for efficient large model training, lossless compression, and high-performance inference across various hardware devices. PaddleNLP is designed with two core principles: simplicity of use and extreme performance optimization, aiming to help developers achieve efficient industrial applications of large language models.

The library serves as a one-stop solution for NLP tasks, supporting the full lifecycle from data processing and model training to deployment, with special focus on large language model capabilities. PaddleNLP version 3.0 represents a significant upgrade with enhanced support for large models and production-level applications.

Sources:
- [README.md:30-32](/)
- [README_en.md:30-32](/)
- [paddlenlp/__init__.py:23-28](/)

## System Architecture

PaddleNLP's architecture is organized into several core systems that work together to provide a comprehensive NLP development environment. The diagram below illustrates the high-level architecture:

```mermaid
graph TD
    subgraph "Core Foundation"
        Transformers["Transformer Models Framework"]
        Datasets["Dataset Processing"]
        Utils["Utilities"]
    end
    
    subgraph "Model Implementation"
        LLMs["Large Language Models"]
        ERNIE["ERNIE/BERT Family"]
        ChatGLM["ChatGLM/Bloom/OPT"]
        Electra["Electra/Albert/RoFormer"]
    end
    
    subgraph "Training & Optimization"
        Trainer["Trainer Framework"]
        PEFT["Parameter-Efficient Fine-Tuning"]
        Generation["Text Generation"]
    end
    
    subgraph "Applications & Deployment"
        Taskflow["Taskflow API"]
        Inference["Inference System"]
        Serving["Model Serving"]
    end
    
    Transformers --> LLMs
    Transformers --> ERNIE
    Transformers --> ChatGLM
    Transformers --> Electra
    
    Datasets --> Trainer
    Datasets --> Taskflow
    
    LLMs --> Trainer
    LLMs --> PEFT
    LLMs --> Inference
    
    ERNIE --> Taskflow
    ERNIE --> Trainer
    
    Trainer --> PEFT
    Trainer --> Generation
    
    Generation --> Inference
    Inference --> Serving
    
    PEFT --> Inference
    
    Utils --> Transformers
    Utils --> Datasets
    Utils --> Trainer
```

Sources:
- [README.md:63-179](/)
- [llm/README.md:9-15](/)

## Key Features

### Multi-Hardware Training and Inference

PaddleNLP supports model training and inference across multiple hardware platforms, including NVIDIA GPUs, Kunlun XPU, Ascend NPU, Enflame GCU, and Hygon DCU. The toolkit's interface design allows for quick hardware switching, significantly reducing the research and development costs associated with hardware transitions.

### Efficient and Easy-to-Use Pre-training

The framework supports 4D high-performance training with various parallelism strategies:
- Data parallelism
- Sharding parallelism
- Tensor model parallelism
- Pipeline model parallelism

The Trainer API supports configurable distributed strategies, reducing the complexity of implementing distributed training. Additionally, the Unified Checkpoint large model storage tool supports dynamic scaling of machine resources during training, providing both speed improvements and storage space savings.

```mermaid
graph TD
    subgraph "Training Infrastructure"
        Trainer["Trainer"]
        AutoTrainer["AutoTrainer"]
        TrainingArgs["TrainingArguments"]
        UnifiedCheckpoint["Unified Checkpoint"]
    end
    
    subgraph "Parallelism Strategies"
        DataParallel["Data Parallelism"]
        TensorParallel["Tensor Parallelism"]
        PipelineParallel["Pipeline Parallelism"]
        ShardingParallel["Sharding Parallelism"]
    end
    
    subgraph "PEFT Methods"
        LoRA["LoRA"]
        PrefixTuning["Prefix Tuning"]
        QLoRA["QLoRA"]
        MoRA["MoRA"]
        RsLoRA["RsLoRA+"]
    end
    
    Trainer --> DataParallel
    Trainer --> TensorParallel
    Trainer --> PipelineParallel
    Trainer --> ShardingParallel
    
    Trainer --> PEFT["PEFT Techniques"]
    PEFT --> LoRA
    PEFT --> PrefixTuning
    PEFT --> QLoRA
    PEFT --> MoRA
    PEFT --> RsLoRA
    
    Trainer --> UnifiedCheckpoint
    UnifiedCheckpoint --> AsyncSave["Async Save (95% Faster)"]
    UnifiedCheckpoint --> Compression["Checkpoint Compression (78.5% Savings)"]
```

Sources:
- [README.md:66-67](/)
- [README_en.md:40-42](/)
- [llm/README.md:11-12](/)
- [llm/README.md:72-77](/)

### Efficient Fine-tuning

PaddleNLP's fine-tuning system is deeply integrated with zero-padding data streams and FlashMask high-performance operators, which reduce invalid data padding and computation during training. This significantly improves fine-tuning throughput. The framework supports a wide range of Parameter-Efficient Fine-Tuning (PEFT) methods, including LoRA, Prefix Tuning, and more advanced techniques like RsLoRA+.

### Lossless Compression and High-Performance Inference

The high-performance inference module of the large model toolkit incorporates dynamic insertion and operator fusion strategies throughout the entire process, greatly accelerating parallel inference speed. The framework supports:

- FP16/BF16 precision
- Weight-only INT8 and INT4 quantization
- Activation and KV cache quantization (INT8, FP8)
- Multi-platform deployment

```mermaid
graph TD
    subgraph "Inference Components"
        BasePredictor["BasePredictor"]
        DygraphPredictor["DygraphPredictor"]
        StaticGraphPredictor["StaticGraphPredictor"]
    end
    
    subgraph "Model Optimization"
        FusedTransformer["FusedMultiTransformer"]
        FlashAttention["FlashAttention"]
        BlockAttn["Block Attention"]
        AppendAttn["Append Attention"]
        Quantization["Quantization"]
        SpeculativeDecoding["Speculative Decoding"]
    end
    
    subgraph "Serving Components"
        FlaskServer["Flask Server"]
        TritonServer["Triton-based Server"]
        ExportModel["export_model.py"]
    end
    
    BasePredictor --> DygraphPredictor
    BasePredictor --> StaticGraphPredictor
    
    DygraphPredictor --> FlaskServer
    StaticGraphPredictor --> ExportModel
    
    ExportModel --> TritonServer
    
    FusedTransformer --> DygraphPredictor
    FusedTransformer --> StaticGraphPredictor
    FlashAttention --> FusedTransformer
    BlockAttn --> StaticGraphPredictor
    AppendAttn --> StaticGraphPredictor
    Quantization --> StaticGraphPredictor
    Quantization --> DygraphPredictor
    SpeculativeDecoding --> DygraphPredictor
    SpeculativeDecoding --> StaticGraphPredictor
```

Sources:
- [README.md:82-83](/)
- [README.md:147-175](/)
- [llm/README.md:14-15](/)
- [llm/docs/predict/inference.md:8-20](/)
- [llm/server/README.md:3-7](/)

## Supported Models and Capabilities

PaddleNLP supports a wide range of large language models, including:

| Model Family | Examples |
|--------------|----------|
| LLaMA series | LLaMA, LLaMA-2, LLaMA-3, LLaMA-3.1, LLaMA-3.2, LLaMA-3.3 |
| Qwen series | Qwen, Qwen1.5, Qwen2, Qwen2.5, QwQ |
| DeepSeek series | DeepSeek-V2, DeepSeek-V3, DeepSeek-R1 |
| Baichuan series | Baichuan, Baichuan2 |
| ChatGLM series | ChatGLM-6B, ChatGLM2, ChatGLM3 |
| Bloom series | Bloom, BloomZ |
| Mistral series | Mistral, Mixtral |
| Others | OPT, Gemma, Yuan2 |

The system provides comprehensive support for each stage of the LLM lifecycle:

```mermaid
graph LR
    subgraph "Model Development Lifecycle"
        direction LR
        Pretrain["Pretrain"]
        Finetune["Finetune (SFT)"]
        PEFT["PEFT (LoRA, Prefix Tuning, etc.)"]
        Alignment["Alignment (DPO, KTO, RLHF)"]
        Merge["Model Merging"]
        Quantize["Quantization"]
        Deploy["Inference & Deployment"]
    end
    
    Pretrain --> Finetune
    Pretrain --> PEFT
    Finetune --> Alignment
    PEFT --> Alignment
    Finetune --> Merge
    PEFT --> Merge
    Alignment --> Merge
    Merge --> Quantize
    Finetune --> Quantize
    PEFT --> Quantize
    Quantize --> Deploy
    Finetune --> Deploy
    PEFT --> Deploy
```

Sources:
- [README.md:91-123](/)
- [llm/README.md:17-36](/)
- [llm/docs/predict/inference.md:25-38](/)

## Core Components

### Transformer Models Framework

The core of PaddleNLP is its Transformer Models Framework, which provides the foundation for working with transformer-based models. This framework includes base classes for models, tokenizers, and configurations, as well as auto classes for easy model loading.

```mermaid
graph TD
    subgraph "Transformer Framework Base Classes"
        PretrainedModel["PretrainedModel"]
        PretrainedTokenizer["PretrainedTokenizer"]
        PretrainedConfig["PretrainedConfig"]
    end
    
    subgraph "Auto Classes"
        AutoModel["AutoModel"]
        AutoTokenizer["AutoTokenizer"]
        AutoModelForCausalLM["AutoModelForCausalLM"]
        AutoConfig["AutoConfig"]
    end
    
    subgraph "Model Categories"
        LLMs["LLMs (Llama, Qwen, etc.)"]
        EncoderOnly["Encoder-Only (BERT, ERNIE, etc.)"]
        DecoderOnly["Decoder-Only (GPT, OPT, etc.)"]
        EncoderDecoder["Encoder-Decoder (T5, BART, etc.)"]
    end
    
    PretrainedModel --> LLMs
    PretrainedModel --> EncoderOnly
    PretrainedModel --> DecoderOnly
    PretrainedModel --> EncoderDecoder
    
    AutoModel --> PretrainedModel
    AutoTokenizer --> PretrainedTokenizer
    AutoConfig --> PretrainedConfig
    AutoModelForCausalLM --> PretrainedModel
    
    GenerationMixin["GenerationMixin"] --> DecoderOnly
    GenerationMixin --> EncoderDecoder
```

Sources:
- [README.md:91-123](/)
- [paddlenlp/__init__.py:43-64](/)

### Taskflow API

The Taskflow API provides an easy-to-use interface for executing various NLP tasks, including information extraction, sentiment analysis, and more. It acts as a high-level abstraction over the underlying models and pipelines.

```mermaid
graph TD
    subgraph "Taskflow Components"
        TaskflowClass["Taskflow"]
        TaskClass["Task"]
        UIETask["UIETask"]
        WordTagTask["WordTagTask"]
        TextGenerationTask["TextGenerationTask"]
    end
    
    subgraph "Models Used"
        UIE["PP-UIE Information Extraction"]
        ERNIE["ERNIE Models"]
        LLMModels["LLM Models"]
    end
    
    TaskflowClass --> TaskClass
    TaskClass --> UIETask
    TaskClass --> WordTagTask
    TaskClass --> TextGenerationTask
    
    UIETask --> UIE
    WordTagTask --> ERNIE
    TextGenerationTask --> LLMModels
```

Sources:
- [llm/application/information_extraction/README.md:19-29](/)
- [paddlenlp/__init__.py:64-64](/)

### Training and Inference

PaddleNLP offers a comprehensive training and inference system that supports distributed training, parameter-efficient fine-tuning, model quantization, and optimized inference.

```mermaid
graph TD
    subgraph "Training Infrastructure"
        Trainer["Trainer"]
        TrainingArgs["TrainingArguments"]
        SFTTrainer["SFTTrainer"]
    end
    
    subgraph "Inference System"
        Predictor["Predictor"]
        ExportModel["ExportModel"]
        Server["Server Components"]
    end
    
    subgraph "Optimization Techniques"
        FlashMask["FlashMask"]
        UnifiedCheckpoint["Unified Checkpoint"]
        Quantization["Quantization (INT8, INT4, FP8)"]
        MTP["MTP (Multi-Token Prediction)"]
    end
    
    Trainer --> SFTTrainer
    Trainer --> TrainingArgs
    
    SFTTrainer --> FlashMask
    Trainer --> UnifiedCheckpoint
    
    Predictor --> Quantization
    ExportModel --> Server
    Predictor --> MTP
    
    SFTTrainer --> ExportModel
    Trainer --> ExportModel
```

Sources:
- [llm/README.md:45-186](/)
- [llm/README.md:291-375](/)
- [llm/docs/predict/inference.md:21-74](/)

## Installation and Usage

PaddleNLP can be installed using pip. The library requires Python 3.8 or above and PaddlePaddle 3.0.0rc1 or higher.

```bash
# Install the latest stable release
pip install --upgrade paddlenlp==3.0.0b4

# Or install the latest development version
pip install --pre --upgrade paddlenlp -f https://www.paddlepaddle.org.cn/whl/paddlenlp.html
```

Basic usage example for text generation with a large language model:

```python
from paddlenlp.transformers import AutoTokenizer, AutoModelForCausalLM

tokenizer = AutoTokenizer.from_pretrained("Qwen/Qwen2-0.5B")
model = AutoModelForCausalLM.from_pretrained("Qwen/Qwen2-0.5B", dtype="float16")
input_features = tokenizer("Hello, how are you?", return_tensors="pd")
outputs = model.generate(**input_features, max_new_tokens=128)
print(tokenizer.batch_decode(outputs[0], skip_special_tokens=True))
```

For more advanced usage, including model training, fine-tuning, and deployment, please refer to the respective components of the library.

Sources:
- [README.md:177-196](/)
- [README_en.md:66-84](/)
- [llm/README.md:38-48](/)

## Conclusion

PaddleNLP provides a comprehensive toolkit for NLP development, with a strong focus on large language models. Its architecture is designed to support the entire lifecycle of LLM development, from pre-training and fine-tuning to deployment and serving. The library offers high-performance implementations, distributed training capabilities, and multi-hardware support, making it suitable for both research and production applications.

Sources:
- [README.md:30-32](/)
- [README_en.md:30-32](/)
- [llm/README.md:9-15](/)

---

