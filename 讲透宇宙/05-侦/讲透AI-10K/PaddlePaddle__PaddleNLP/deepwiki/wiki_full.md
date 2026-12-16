# Page: Overview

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

# Page: Transformer Models Framework

# Transformer Models Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [paddlenlp/taskflow/text2text_generation.py](paddlenlp/taskflow/text2text_generation.py)
- [paddlenlp/transformers/__init__.py](paddlenlp/transformers/__init__.py)
- [paddlenlp/transformers/artist/tokenizer.py](paddlenlp/transformers/artist/tokenizer.py)
- [paddlenlp/transformers/auto/configuration.py](paddlenlp/transformers/auto/configuration.py)
- [paddlenlp/transformers/auto/modeling.py](paddlenlp/transformers/auto/modeling.py)
- [paddlenlp/transformers/auto/processing.py](paddlenlp/transformers/auto/processing.py)
- [paddlenlp/transformers/auto/tokenizer.py](paddlenlp/transformers/auto/tokenizer.py)
- [paddlenlp/transformers/bloom/tokenizer.py](paddlenlp/transformers/bloom/tokenizer.py)
- [paddlenlp/transformers/chatglm/tokenizer.py](paddlenlp/transformers/chatglm/tokenizer.py)
- [paddlenlp/transformers/chatglm_v2/tokenizer.py](paddlenlp/transformers/chatglm_v2/tokenizer.py)
- [paddlenlp/transformers/configuration_utils.py](paddlenlp/transformers/configuration_utils.py)
- [paddlenlp/transformers/conversion_utils.py](paddlenlp/transformers/conversion_utils.py)
- [paddlenlp/transformers/convert_slow_tokenizer.py](paddlenlp/transformers/convert_slow_tokenizer.py)
- [paddlenlp/transformers/dallebart/tokenizer.py](paddlenlp/transformers/dallebart/tokenizer.py)
- [paddlenlp/transformers/feature_extraction_utils.py](paddlenlp/transformers/feature_extraction_utils.py)
- [paddlenlp/transformers/gemma/tokenizer.py](paddlenlp/transformers/gemma/tokenizer.py)
- [paddlenlp/transformers/gpt/tokenizer.py](paddlenlp/transformers/gpt/tokenizer.py)
- [paddlenlp/transformers/image_processing_utils.py](paddlenlp/transformers/image_processing_utils.py)
- [paddlenlp/transformers/llama/tokenizer.py](paddlenlp/transformers/llama/tokenizer.py)
- [paddlenlp/transformers/mamba/tokenizer.py](paddlenlp/transformers/mamba/tokenizer.py)
- [paddlenlp/transformers/model_utils.py](paddlenlp/transformers/model_utils.py)
- [paddlenlp/transformers/qwen/tokenizer.py](paddlenlp/transformers/qwen/tokenizer.py)
- [paddlenlp/transformers/tokenizer_utils.py](paddlenlp/transformers/tokenizer_utils.py)
- [paddlenlp/transformers/tokenizer_utils_base.py](paddlenlp/transformers/tokenizer_utils_base.py)
- [paddlenlp/transformers/tokenizer_utils_fast.py](paddlenlp/transformers/tokenizer_utils_fast.py)
- [paddlenlp/transformers/utils.py](paddlenlp/transformers/utils.py)
- [paddlenlp/transformers/visualglm/modeling.py](paddlenlp/transformers/visualglm/modeling.py)
- [paddlenlp/utils/env.py](paddlenlp/utils/env.py)
- [paddlenlp/utils/import_utils.py](paddlenlp/utils/import_utils.py)
- [tests/fixtures/chat_template.json](tests/fixtures/chat_template.json)
- [tests/fixtures/chat_template_with_context.json](tests/fixtures/chat_template_with_context.json)
- [tests/taskflow/test_text2text_generation.py](tests/taskflow/test_text2text_generation.py)
- [tests/transformers/auto/test_confiugration.py](tests/transformers/auto/test_confiugration.py)
- [tests/transformers/auto/test_modeling.py](tests/transformers/auto/test_modeling.py)
- [tests/transformers/auto/test_tokenizer.py](tests/transformers/auto/test_tokenizer.py)
- [tests/transformers/bert/test_tokenizer.py](tests/transformers/bert/test_tokenizer.py)
- [tests/transformers/chatglm/test_tokenizer.py](tests/transformers/chatglm/test_tokenizer.py)
- [tests/transformers/ernie/test_tokenizer.py](tests/transformers/ernie/test_tokenizer.py)
- [tests/transformers/llama/test_tokenizer.py](tests/transformers/llama/test_tokenizer.py)
- [tests/transformers/qwen/test_tokenizer.py](tests/transformers/qwen/test_tokenizer.py)
- [tests/transformers/test_chat_template.py](tests/transformers/test_chat_template.py)
- [tests/transformers/test_configuration_utils.py](tests/transformers/test_configuration_utils.py)
- [tests/transformers/test_tokenizer_common.py](tests/transformers/test_tokenizer_common.py)

</details>



The Transformer Models Framework in PaddleNLP provides the core infrastructure for working with transformer-based models. This page documents the foundational classes, their relationships, and the mechanisms that enable loading, saving, and utilizing transformer models within the PaddleNLP ecosystem.

For information about specific transformer model implementations, see [Large Language Models](#2.1), [ERNIE Model Family](#2.2), and [Other Transformer Models](#2.3).

## Core Components

The Transformer Models Framework is built around three primary base classes that provide the foundation for all transformer models in PaddleNLP:

```mermaid
graph TD
    subgraph "Core Classes"
        PretrainedModel["PretrainedModel"]
        PretrainedTokenizer["PretrainedTokenizer"]
        PretrainedConfig["PretrainedConfig"]
    end

    subgraph "Auto Classes"
        AutoModel["AutoModel"]
        AutoTokenizer["AutoTokenizer"]
        AutoConfig["AutoConfig"]
    end

    subgraph "Mixins"
        GenerationMixin["GenerationMixin"]
        ConversionMixin["ConversionMixin"]
    end

    PretrainedModel --> GenerationMixin
    PretrainedModel --> ConversionMixin
    
    AutoModel --> PretrainedModel
    AutoTokenizer --> PretrainedTokenizer
    AutoConfig --> PretrainedConfig
```

Sources:
- [paddlenlp/transformers/model_utils.py:972-980](paddlenlp/transformers/model_utils.py:972-980)
- [paddlenlp/transformers/tokenizer_utils.py:70-78](paddlenlp/transformers/tokenizer_utils.py:70-78)
- [paddlenlp/transformers/configuration_utils.py:326-372](paddlenlp/transformers/configuration_utils.py:326-372)
- [paddlenlp/transformers/__init__.py:16-18](paddlenlp/transformers/__init__.py:16-18)

### Base Classes

#### PretrainedModel

`PretrainedModel` is the foundational class for all transformer model implementations in PaddleNLP. It inherits from `paddle.nn.Layer` and includes the necessary methods for loading pretrained weights, saving models, and performing inference.

Key features:
- Loading pretrained weights from local files or Hugging Face Hub
- Saving model weights and configurations
- Supporting sequence generation (via `GenerationMixin`)
- Handling model conversion (via `ConversionMixin`)
- Managing distributed training and inference

Sources:
- [paddlenlp/transformers/model_utils.py:972-1420](paddlenlp/transformers/model_utils.py:972-1420)

#### PretrainedTokenizer

`PretrainedTokenizer` serves as the base class for all tokenizers in PaddleNLP. It provides methods for converting text to token IDs and vice versa, handling special tokens, and preparing inputs for model processing.

Key features:
- Text tokenization and detokenization
- Vocabulary management
- Special token handling
- Input preparation (padding, truncation, etc.)
- Chat template support for conversational models

Sources:
- [paddlenlp/transformers/tokenizer_utils.py:70-780](paddlenlp/transformers/tokenizer_utils.py:70-780)
- [paddlenlp/transformers/tokenizer_utils_base.py:222-407](paddlenlp/transformers/tokenizer_utils_base.py:222-407)

#### PretrainedConfig

`PretrainedConfig` is the base configuration class for all transformer models. It stores model architecture parameters and provides methods for loading and saving these configurations.

Key features:
- Configuration loading and saving
- Attribute validation and conversion
- Support for various model architectures and hyperparameters

Sources:
- [paddlenlp/transformers/configuration_utils.py:326-600](paddlenlp/transformers/configuration_utils.py:326-600)

## Auto Classes System

The Auto Classes system provides a convenient way to instantiate the appropriate model, tokenizer, or configuration class based on a pretrained model name or path. This allows users to work with different model architectures using a consistent interface.

```mermaid
flowchart TD
    subgraph "Auto Classes Workflow"
        start["User calls AutoModel.from_pretrained('model-name')"]
        lookup["Lookup model name in mapping"]
        resolve["Resolve to specific model class"]
        instantiate["Instantiate specific model"]
        end_node["Return model instance"]
    end
    
    start --> lookup
    lookup --> resolve
    resolve --> instantiate
    instantiate --> end_node

    subgraph "Mapping Examples"
        BERT["'bert' → BertModel"]
        GPT["'gpt' → GPTModel"]
        LLAMA["'llama' → LlamaModel"]
        ERNIE["'ernie' → ErnieModel"]
    end

    lookup --> BERT
    lookup --> GPT
    lookup --> LLAMA
    lookup --> ERNIE
```

Sources:
- [paddlenlp/transformers/auto/modeling.py:399-468](paddlenlp/transformers/auto/modeling.py:399-468)
- [paddlenlp/transformers/auto/tokenizer.py:335-511](paddlenlp/transformers/auto/tokenizer.py:335-511)
- [paddlenlp/transformers/auto/configuration.py:339-403](paddlenlp/transformers/auto/configuration.py:339-403)

### AutoModel

`AutoModel` automatically instantiates the appropriate model class based on the provided pretrained model name or path. It supports various model types and provides a unified interface for working with different architectures.

Key features:
- Automatic model class selection
- Support for different model tasks (e.g., sequence classification, token classification)
- Configuration-based model initialization

Sources:
- [paddlenlp/transformers/auto/modeling.py:399-468](paddlenlp/transformers/auto/modeling.py:399-468)

### AutoTokenizer

`AutoTokenizer` automatically instantiates the appropriate tokenizer class based on the provided pretrained model name or path. This enables seamless tokenization for different model architectures.

Key features:
- Automatic tokenizer class selection
- Support for fast tokenizers (when available)
- Consistent tokenization interface across model types

Sources:
- [paddlenlp/transformers/auto/tokenizer.py:335-511](paddlenlp/transformers/auto/tokenizer.py:335-511)

### AutoConfig

`AutoConfig` automatically instantiates the appropriate configuration class based on the provided pretrained model name or path. This ensures that models are initialized with the correct architecture parameters.

Key features:
- Automatic configuration class selection
- Support for custom configuration options
- Configuration validation and normalization

Sources:
- [paddlenlp/transformers/auto/configuration.py:339-403](paddlenlp/transformers/auto/configuration.py:339-403)

## Model Loading and Initialization

The framework provides a standardized mechanism for loading and initializing transformer models.

```mermaid
flowchart TD
    start["AutoModel.from_pretrained(pretrained_model_name_or_path)"]
    check_local["Check if local path"]
    check_hf["Check if model from Hugging Face Hub"]
    check_builtin["Check if built-in model name"]
    get_config["Get model configuration"]
    instantiate["Instantiate model class"]
    load_weights["Load model weights"]
    end_node["Return initialized model"]
    
    start --> check_local
    check_local -- Yes --> get_config
    check_local -- No --> check_hf
    check_hf -- Yes --> get_config
    check_hf -- No --> check_builtin
    check_builtin --> get_config
    get_config --> instantiate
    instantiate --> load_weights
    load_weights --> end_node
    
    subgraph "Weight Loading Process"
        check_sharded["Check if weights are sharded"]
        load_safetensors["Load from safetensors format"]
        load_paddle["Load from paddle format"]
        convert_weights["Convert weights if needed"]
        set_state_dict["Set model state dict"]
    end
    
    load_weights --> check_sharded
    check_sharded -- Sharded --> load_sharded
    check_sharded -- Not Sharded --> load_unified
    load_sharded["Load sharded weights"] --> convert_weights
    load_unified["Load unified weights"] --> format_check
    format_check["Check file format"] --> load_safetensors
    format_check --> load_paddle
    load_safetensors --> convert_weights
    load_paddle --> convert_weights
    convert_weights --> set_state_dict
```

Sources:
- [paddlenlp/transformers/model_utils.py:417-493](paddlenlp/transformers/model_utils.py:417-493)
- [paddlenlp/transformers/model_utils.py:721-807](paddlenlp/transformers/model_utils.py:721-807)
- [paddlenlp/transformers/auto/modeling.py:278-346](paddlenlp/transformers/auto/modeling.py:278-346)

### Tokenizer System

The tokenizer system in PaddleNLP supports various tokenization algorithms and provides a unified interface for working with different tokenizers.

```mermaid
graph TD
    subgraph "Tokenizer Hierarchy"
        PretrainedTokenizer["PretrainedTokenizer"]
        BPETokenizer["BPETokenizer"]
        WordPiece["WordPiece Tokenizers<br>(BERT, ERNIE, etc.)"]
        SentencePiece["SentencePiece Tokenizers<br>(LLAMA, T5, etc.)"]
        TikToken["TikToken Tokenizers<br>(QWen, etc.)"]
        
        PretrainedTokenizer --> BPETokenizer
        PretrainedTokenizer --> WordPiece
        PretrainedTokenizer --> SentencePiece
        PretrainedTokenizer --> TikToken
    end
    
    subgraph "Tokenization Process"
        text["Input Text"]
        tokenize["Tokenize"]
        convert["Convert to IDs"]
        prepare["Prepare Input Features"]
        model_input["Model Input"]
        
        text --> tokenize
        tokenize --> convert
        convert --> prepare
        prepare --> model_input
    end
```

Sources:
- [paddlenlp/transformers/tokenizer_utils.py:70-780](paddlenlp/transformers/tokenizer_utils.py:70-780)
- [paddlenlp/transformers/gpt/tokenizer.py:57-701](paddlenlp/transformers/gpt/tokenizer.py:57-701)
- [paddlenlp/transformers/llama/tokenizer.py:31-157](paddlenlp/transformers/llama/tokenizer.py:31-157)
- [paddlenlp/transformers/qwen/tokenizer.py:56-93](paddlenlp/transformers/qwen/tokenizer.py:56-93)

## Specific Tokenizer Implementations

PaddleNLP provides implementations for various tokenization algorithms to support different model architectures.

### WordPiece Tokenizers

Used by models like BERT, ERNIE, and other BERT-derived architectures. These tokenizers split words into subwords based on a predefined vocabulary.

Example: `BertTokenizer`

Sources:
- [paddlenlp/transformers/bert/tokenizer.py](paddlenlp/transformers/bert/tokenizer.py)

### SentencePiece Tokenizers

Used by models like LLAMA, T5, and others. These tokenizers use the SentencePiece algorithm for subword tokenization.

Example: `LlamaTokenizer`

Sources:
- [paddlenlp/transformers/llama/tokenizer.py:31-157](paddlenlp/transformers/llama/tokenizer.py:31-157)

### ChatGLM Tokenizers

Specialized tokenizers for ChatGLM models. They use a combination of techniques to handle both English and Chinese text.

Example: `ChatGLMTokenizer`

Sources:
- [paddlenlp/transformers/chatglm/tokenizer.py:26-156](paddlenlp/transformers/chatglm/tokenizer.py:26-156)
- [paddlenlp/transformers/chatglm_v2/tokenizer.py:19-130](paddlenlp/transformers/chatglm_v2/tokenizer.py:19-130)

### TikToken Tokenizers

Used by models like QWen. These tokenizers use the TikToken algorithm for efficient tokenization.

Example: `QWenTokenizer`

Sources:
- [paddlenlp/transformers/qwen/tokenizer.py:56-93](paddlenlp/transformers/qwen/tokenizer.py:56-93)

## Utility Mixins

The framework includes several mixins that provide additional functionality to transformer models.

### GenerationMixin

Provides text generation capabilities to transformer models, including beam search, sampling, and other decoding strategies.

Sources:
- [paddlenlp/transformers/__init__.py:77-77](paddlenlp/transformers/__init__.py:77-77)

### ConversionMixin

Facilitates model conversion between different frameworks (e.g., PyTorch to Paddle).

Sources:
- [paddlenlp/transformers/conversion_utils.py:60-95](paddlenlp/transformers/conversion_utils.py:60-95)
- [paddlenlp/transformers/__init__.py:18-18](paddlenlp/transformers/__init__.py:18-18)

## Chat Templates

To support conversational models, PaddleNLP includes a chat template system that formats conversations for different model architectures.

```mermaid
graph TD
    subgraph "Chat Template System"
        ChatTemplate["ChatTemplate"]
        apply_chat_template["apply_chat_template()"]
        render_conversation["render_conversation()"]
        render_system["render_system()"]
        
        ChatTemplate --> apply_chat_template
        ChatTemplate --> render_conversation
        ChatTemplate --> render_system
    end
    
    subgraph "Usage Flow"
        conversation["User Conversation"]
        format["Format with Template"]
        tokenize["Tokenize"]
        model_input["Model Input"]
        
        conversation --> format
        format --> tokenize
        tokenize --> model_input
    end
```

Sources:
- [paddlenlp/transformers/tokenizer_utils.py:517-626](paddlenlp/transformers/tokenizer_utils.py:517-626)
- [paddlenlp/transformers/tokenizer_utils.py:626-746](paddlenlp/transformers/tokenizer_utils.py:626-746)

## Usage Examples

### Loading a Model and Tokenizer

```python
from paddlenlp.transformers import AutoModel, AutoTokenizer

# Load model and tokenizer
model = AutoModel.from_pretrained("bert-base-uncased")
tokenizer = AutoTokenizer.from_pretrained("bert-base-uncased")

# Tokenize text
inputs = tokenizer("Hello, world!", return_tensors="pd")

# Forward pass
outputs = model(**inputs)
```

### Fine-tuning a Model

```python
from paddlenlp.transformers import AutoModelForSequenceClassification, AutoTokenizer

# Load model and tokenizer for sequence classification
model = AutoModelForSequenceClassification.from_pretrained("bert-base-uncased", num_classes=2)
tokenizer = AutoTokenizer.from_pretrained("bert-base-uncased")

# Prepare inputs
inputs = tokenizer(["I love PaddleNLP!", "This is terrible."], padding=True, return_tensors="pd")
labels = paddle.to_tensor([1, 0])

# Forward pass with labels
loss = model(**inputs, labels=labels).loss

# Backward pass and update
loss.backward()
optimizer.step()
```

### Generating Text with a Language Model

```python
from paddlenlp.transformers import AutoModelForCausalLM, AutoTokenizer

# Load model and tokenizer
model = AutoModelForCausalLM.from_pretrained("gpt2-en")
tokenizer = AutoTokenizer.from_pretrained("gpt2-en")

# Tokenize prompt
inputs = tokenizer("Once upon a time", return_tensors="pd")

# Generate text
outputs = model.generate(**inputs, max_length=50, num_beams=5)

# Decode generated text
generated_text = tokenizer.decode(outputs[0], skip_special_tokens=True)
print(generated_text)
```

## Conclusion

The Transformer Models Framework in PaddleNLP provides a comprehensive infrastructure for working with transformer-based models. With its unified interfaces for models, tokenizers, and configurations, it makes it easy to use and customize a wide range of transformer architectures for various NLP tasks.

---

# Page: Large Language Models

# Large Language Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [paddlenlp/data/blendable_dataset.py](paddlenlp/data/blendable_dataset.py)
- [paddlenlp/data/causal_dataset.py](paddlenlp/data/causal_dataset.py)
- [paddlenlp/data/indexed_dataset.py](paddlenlp/data/indexed_dataset.py)
- [paddlenlp/transformers/gemma/modeling.py](paddlenlp/transformers/gemma/modeling.py)
- [paddlenlp/transformers/gpt/configuration.py](paddlenlp/transformers/gpt/configuration.py)
- [paddlenlp/transformers/gpt/modeling.py](paddlenlp/transformers/gpt/modeling.py)
- [paddlenlp/transformers/gpt/modeling_pp.py](paddlenlp/transformers/gpt/modeling_pp.py)
- [paddlenlp/transformers/llama/configuration.py](paddlenlp/transformers/llama/configuration.py)
- [paddlenlp/transformers/llama/fusion_ops.py](paddlenlp/transformers/llama/fusion_ops.py)
- [paddlenlp/transformers/llama/modeling.py](paddlenlp/transformers/llama/modeling.py)
- [paddlenlp/transformers/llama/modeling_pp.py](paddlenlp/transformers/llama/modeling_pp.py)
- [paddlenlp/transformers/qwen/configuration.py](paddlenlp/transformers/qwen/configuration.py)
- [paddlenlp/transformers/qwen/modeling.py](paddlenlp/transformers/qwen/modeling.py)
- [paddlenlp/transformers/qwen/modeling_pp.py](paddlenlp/transformers/qwen/modeling_pp.py)
- [paddlenlp/transformers/qwen2/configuration.py](paddlenlp/transformers/qwen2/configuration.py)
- [paddlenlp/transformers/qwen2/modeling.py](paddlenlp/transformers/qwen2/modeling.py)
- [paddlenlp/transformers/qwen2/modeling_pp.py](paddlenlp/transformers/qwen2/modeling_pp.py)
- [paddlenlp/utils/tools.py](paddlenlp/utils/tools.py)
- [tests/transformers/gpt/test_modeling.py](tests/transformers/gpt/test_modeling.py)
- [tests/transformers/llama/test_modeling.py](tests/transformers/llama/test_modeling.py)
- [tests/transformers/qwen/test_modeling.py](tests/transformers/qwen/test_modeling.py)
- [tests/transformers/roberta/test_modeling.py](tests/transformers/roberta/test_modeling.py)

</details>



This page documents the implementation of Large Language Models (LLMs) in PaddleNLP, including the supported architectures, key components, and customization options. For information about training and fine-tuning LLMs, see [Training System](#3) and [Parameter-Efficient Fine-Tuning](#3.2). For deployment and inference, see [Inference and Serving](#4).

## Overview of LLM Support

PaddleNLP provides implementations for multiple popular LLM architectures, enabling both training and inference with state-of-the-art language models. The framework offers a unified API across different model families while preserving architecture-specific optimizations.

```mermaid
graph TD
    subgraph "Model Families"
        LLaMA["LLaMA Family"]
        GPT["GPT Family"]
        QWen["QWen Family"]
        Other["Other Models<br>(ChatGLM, Bloom, etc.)"]
    end
    
    subgraph "Common Components"
        BaseClass["PretrainedModel"]
        ModelOutputs["ModelOutputs"]
        GenMixin["GenerationMixin"]
    end
    
    subgraph "Implementation Details"
        Attn["Attention Mechanisms"]
        PosEmb["Position Embeddings"]
        ActFns["Activation Functions"]
        LayerNorms["Normalization Types"]
    end
    
    BaseClass --> LLaMA
    BaseClass --> GPT
    BaseClass --> QWen
    BaseClass --> Other
    
    ModelOutputs --> LLaMA
    ModelOutputs --> GPT
    ModelOutputs --> QWen
    ModelOutputs --> Other
    
    LLaMA --> Attn
    GPT --> Attn
    QWen --> Attn
    
    LLaMA --> PosEmb
    GPT --> PosEmb
    QWen --> PosEmb
    
    LLaMA --> ActFns
    GPT --> ActFns
    QWen --> ActFns
    
    LLaMA --> LayerNorms
    GPT --> LayerNorms
    QWen --> LayerNorms
```

Sources:
- [paddlenlp/transformers/llama/modeling.py:68-109](paddlenlp/transformers/llama/modeling.py:68-109)
- [paddlenlp/transformers/gpt/modeling.py:75-87](paddlenlp/transformers/gpt/modeling.py:75-87)
- [paddlenlp/transformers/qwen/modeling.py:74-82](paddlenlp/transformers/qwen/modeling.py:74-82)
- [paddlenlp/transformers/qwen2/modeling.py:85-93](paddlenlp/transformers/qwen2/modeling.py:85-93)

## Model Architectures

### Common Architectural Elements

All LLM implementations in PaddleNLP follow the transformer-based architecture with decoder-only designs optimized for causal language modeling. Despite their individual differences, they share common components:

| Component | Description |
|-----------|-------------|
| Transformer Decoder Layers | Stack of decoder layers with self-attention and feed-forward networks |
| Multi-head Attention | Attention mechanism with multiple heads to capture different aspects of the input |
| Position Embeddings | Method to encode token positions (Rotary, Alibi, etc.) |
| Normalization Layers | Layer normalization types (LayerNorm, RMSNorm) |
| Feed-forward Networks | MLP layers with various activation functions |
| Vocabulary Embeddings | Token embeddings with large vocabulary sizes |

### Model Class Hierarchy

```mermaid
graph TD
    subgraph "Base Classes"
        PretrainedModel["PretrainedModel"]
    end
    
    subgraph "Model Classes"
        LlamaModel["LlamaModel"]
        LlamaForCausalLM["LlamaForCausalLM"]
        
        GPTModel["GPTModel"]
        GPTForCausalLM["GPTForCausalLM"]
        
        QWenModel["QWenModel"]
        QWenForCausalLM["QWenForCausalLM"]
        
        Qwen2Model["Qwen2Model"]
        Qwen2ForCausalLM["Qwen2ForCausalLM"]
    end
    
    PretrainedModel --> LlamaModel
    PretrainedModel --> GPTModel
    PretrainedModel --> QWenModel
    PretrainedModel --> Qwen2Model
    
    LlamaModel --> LlamaForCausalLM
    GPTModel --> GPTForCausalLM
    QWenModel --> QWenForCausalLM
    Qwen2Model --> Qwen2ForCausalLM
```

Sources:
- [paddlenlp/transformers/llama/modeling.py:102-109](paddlenlp/transformers/llama/modeling.py:102-109)
- [paddlenlp/transformers/gpt/modeling.py:75-87](paddlenlp/transformers/gpt/modeling.py:75-87)
- [paddlenlp/transformers/qwen/modeling.py:74-82](paddlenlp/transformers/qwen/modeling.py:74-82)
- [paddlenlp/transformers/qwen2/modeling.py:85-93](paddlenlp/transformers/qwen2/modeling.py:85-93)

## LLaMA Implementation

The LLaMA model in PaddleNLP closely follows the original architecture with additional optimizations. It supports both the original LLaMA versions and variants (like Alpaca, Vicuna, etc.).

### Key Components

```mermaid
graph TD
    subgraph "LlamaModel Components"
        LlamaConfig["LlamaConfig"]
        LlamaPretrainedModel["LlamaPretrainedModel"]
        LlamaModel["LlamaModel"]
        LlamaForCausalLM["LlamaForCausalLM"]
    end
    
    subgraph "Layer Components"
        LlamaDecoderLayer["LlamaDecoderLayer"]
        LlamaAttention["LlamaAttention"]
        LlamaMLP["LlamaMLP"]
        LlamaRMSNorm["LlamaRMSNorm"]
        RotaryEmbedding["LlamaRotaryEmbedding"]
    end
    
    LlamaConfig --> LlamaPretrainedModel
    LlamaPretrainedModel --> LlamaModel
    LlamaModel --> LlamaForCausalLM
    
    LlamaModel --> LlamaDecoderLayer
    LlamaDecoderLayer --> LlamaAttention
    LlamaDecoderLayer --> LlamaMLP
    LlamaDecoderLayer --> LlamaRMSNorm
    LlamaAttention --> RotaryEmbedding
```

Sources:
- [paddlenlp/transformers/llama/modeling.py:102-109](paddlenlp/transformers/llama/modeling.py:102-109)
- [paddlenlp/transformers/llama/modeling.py:375-411](paddlenlp/transformers/llama/modeling.py:375-411)
- [paddlenlp/transformers/llama/modeling.py:614-690](paddlenlp/transformers/llama/modeling.py:614-690)
- [paddlenlp/transformers/llama/modeling.py:692-742](paddlenlp/transformers/llama/modeling.py:692-742)
- [paddlenlp/transformers/llama/configuration.py:68-212](paddlenlp/transformers/llama/configuration.py:68-212)

### Key Features

1. **Configuration Options**:
   - Flexible attention mechanism with support for Multi-Query Attention (MQA) and Grouped-Query Attention (GQA)
   - Different rotary embedding scaling strategies
   - Support for long context extensions
   
2. **Rotary Position Embeddings**:
   - Multiple types: standard, linear scaling, NTK scaling, and dynamic NTK scaling
   - Support for fused rotary position embedding operations

3. **Optimizations**:
   - Flash Attention support for faster training and inference
   - Fused operations for efficiency
   - Support for various hardware (GPU, NPU, MLU, GCU, etc.)

Sources:
- [paddlenlp/transformers/llama/modeling.py:426-591](paddlenlp/transformers/llama/modeling.py:426-591)
- [paddlenlp/transformers/llama/fusion_ops.py:58-164](paddlenlp/transformers/llama/fusion_ops.py:58-164)
- [paddlenlp/transformers/llama/configuration.py:131-207](paddlenlp/transformers/llama/configuration.py:131-207)

## GPT Implementation

PaddleNLP provides comprehensive implementations of GPT-style models, including variants like GPT-2 and GPT-3.

### Key Components

```mermaid
graph TD
    subgraph "GPTModel Components"
        GPTConfig["GPTConfig"]
        GPTPretrainedModel["GPTPretrainedModel"]
        GPTModel["GPTModel"]
        GPTForCausalLM["GPTForCausalLM"]
    end
    
    subgraph "Layer Components"
        MultiHeadAttention["MultiHeadAttention"]
        GPTDecoderLayer["GPTDecoderLayer"]
        GPTEmbeddings["GPTEmbeddings"]
        GPTLayerNorm["GPTLayerNorm"]
        TransformerDecoder["TransformerDecoder"]
    end
    
    GPTConfig --> GPTPretrainedModel
    GPTPretrainedModel --> GPTModel
    GPTModel --> GPTForCausalLM
    
    GPTModel --> TransformerDecoder
    TransformerDecoder --> GPTDecoderLayer
    GPTDecoderLayer --> MultiHeadAttention
    GPTDecoderLayer --> GPTLayerNorm
    GPTModel --> GPTEmbeddings
```

Sources:
- [paddlenlp/transformers/gpt/modeling.py:75-87](paddlenlp/transformers/gpt/modeling.py:75-87)
- [paddlenlp/transformers/gpt/modeling.py:183-315](paddlenlp/transformers/gpt/modeling.py:183-315)
- [paddlenlp/transformers/gpt/modeling.py:447-546](paddlenlp/transformers/gpt/modeling.py:447-546)
- [paddlenlp/transformers/gpt/modeling.py:569-714](paddlenlp/transformers/gpt/modeling.py:569-714)
- [paddlenlp/transformers/gpt/modeling.py:717-774](paddlenlp/transformers/gpt/modeling.py:717-774)

### Key Features

1. **Configuration Options**:
   - Customizable hidden size, number of layers, and attention heads
   - Flexible feed-forward network configurations
   - Support for positional embeddings

2. **Attention Implementation**:
   - Standard multi-head attention
   - Optional fused QKV projections
   - Flash attention support

3. **Optimizations**:
   - Fused operations for performance
   - Recompute strategies for memory efficiency
   - Support for sequence parallelism

Sources:
- [paddlenlp/transformers/gpt/configuration.py:22-212](paddlenlp/transformers/gpt/configuration.py:22-212)
- [paddlenlp/transformers/gpt/modeling.py:183-315](paddlenlp/transformers/gpt/modeling.py:183-315)
- [tests/transformers/gpt/test_modeling.py:178-326](tests/transformers/gpt/test_modeling.py:178-326)

## QWen Implementation

PaddleNLP supports the QWen model family, including both QWen and QWen2 versions, which are advanced transformer-based architectures.

### Key Components

```mermaid
graph TD
    subgraph "QWen1 Components"
        QWenConfig["QWenConfig"]
        QWenPretrainedModel["QWenPretrainedModel"]
        QWenModel["QWenModel"]
        QWenForCausalLM["QWenForCausalLM"]
    end
    
    subgraph "QWen2 Components"
        Qwen2Config["Qwen2Config"]
        Qwen2PretrainedModel["Qwen2PretrainedModel"]
        Qwen2Model["Qwen2Model"]
        Qwen2ForCausalLM["Qwen2ForCausalLM"]
    end
    
    subgraph "Layer Components"
        QWenBlock["QWenBlock"]
        QWenAttention["QWenAttention"]
        QWenMLP["QWenMLP"]
        QWenRMSNorm["QWenRMSNorm"]
        
        Qwen2DecoderLayer["Qwen2DecoderLayer"]
        Qwen2Attention["Qwen2Attention"]
        Qwen2MLP["Qwen2MLP"]
        Qwen2RMSNorm["Qwen2RMSNorm"]
    end
    
    QWenConfig --> QWenPretrainedModel
    QWenPretrainedModel --> QWenModel
    QWenModel --> QWenForCausalLM
    
    Qwen2Config --> Qwen2PretrainedModel
    Qwen2PretrainedModel --> Qwen2Model
    Qwen2Model --> Qwen2ForCausalLM
    
    QWenModel --> QWenBlock
    QWenBlock --> QWenAttention
    QWenBlock --> QWenMLP
    QWenBlock --> QWenRMSNorm
    
    Qwen2Model --> Qwen2DecoderLayer
    Qwen2DecoderLayer --> Qwen2Attention
    Qwen2DecoderLayer --> Qwen2MLP
    Qwen2DecoderLayer --> Qwen2RMSNorm
```

Sources:
- [paddlenlp/transformers/qwen/modeling.py:74-82](paddlenlp/transformers/qwen/modeling.py:74-82)
- [paddlenlp/transformers/qwen/modeling.py:141-314](paddlenlp/transformers/qwen/modeling.py:141-314)
- [paddlenlp/transformers/qwen/modeling.py:423-498](paddlenlp/transformers/qwen/modeling.py:423-498)
- [paddlenlp/transformers/qwen/modeling.py:501-556](paddlenlp/transformers/qwen/modeling.py:501-556)
- [paddlenlp/transformers/qwen2/modeling.py:85-93](paddlenlp/transformers/qwen2/modeling.py:85-93)
- [paddlenlp/transformers/qwen2/configuration.py:24-208](paddlenlp/transformers/qwen2/configuration.py:24-208)

### Key Features

1. **Architectural Specialties**:
   - Support for dynamic NTK scaling
   - Logarithmic attention for improved modeling of long-range dependencies
   - Optimized rotary embeddings

2. **QWen vs QWen2**:
   - QWen2 introduces improved architecture elements and configurations
   - Enhanced performance on various benchmarks
   - Better scaling properties for larger models

3. **Optimization Features**:
   - Flash attention integration
   - Fused operations for performance
   - Support for various hardware accelerators

Sources:
- [paddlenlp/transformers/qwen/configuration.py:20-87](paddlenlp/transformers/qwen/configuration.py:20-87)
- [paddlenlp/transformers/qwen/modeling.py:228-253](paddlenlp/transformers/qwen/modeling.py:228-253)
- [paddlenlp/transformers/qwen2/modeling.py:494-492](paddlenlp/transformers/qwen2/modeling.py:494-492)

## Attention Mechanisms

PaddleNLP implements various attention mechanisms optimized for LLMs:

### Types of Attention

1. **Standard Multi-head Attention**:
   - Used in GPT models
   - Splits queries, keys, and values into multiple heads

2. **Grouped-Query Attention (GQA)**:
   - Implemented in LLaMA and QWen2
   - Reduces memory footprint by sharing key-value heads across query heads
   - Configurable via `num_key_value_heads` parameter

3. **Multi-Query Attention (MQA)**:
   - Special case of GQA where all query heads share a single key-value head
   - Memory-efficient for inference

4. **Flash Attention**:
   - Optimized implementation for faster computation and lower memory usage
   - Available across model families with hardware-specific optimizations

```mermaid
graph TD
    subgraph "Attention Types"
        MHA["Multi-head<br>Attention"]
        GQA["Grouped-Query<br>Attention"]
        MQA["Multi-Query<br>Attention"]
    end
    
    subgraph "Optimizations"
        Flash["Flash Attention"]
        Fused["Fused Operations"]
        Scaling["Attention Scaling"]
    end
    
    subgraph "Implementation"
        SDPA["scaled_dot_product_attention"]
        FlashImpl["flash_attention"]
        FusionOps["fusion_flash_attention"]
    end
    
    MHA --> SDPA
    GQA --> SDPA
    MQA --> SDPA
    
    Flash --> FlashImpl
    Flash --> FusionOps
    
    Fused --> FusionOps
    Scaling --> SDPA
```

Sources:
- [paddlenlp/transformers/llama/modeling.py:217-251](paddlenlp/transformers/llama/modeling.py:217-251)
- [paddlenlp/transformers/llama/modeling.py:692-742](paddlenlp/transformers/llama/modeling.py:692-742)
- [paddlenlp/transformers/gpt/modeling.py:183-315](paddlenlp/transformers/gpt/modeling.py:183-315)
- [paddlenlp/transformers/llama/fusion_ops.py:166-313](paddlenlp/transformers/llama/fusion_ops.py:166-313)
- [paddlenlp/transformers/qwen2/modeling.py:168-251](paddlenlp/transformers/qwen2/modeling.py:168-251)

### Attention Implementations

The framework includes several implementations of attention mechanisms optimized for different hardware and use cases:

| Attention Type | Key Features | Used In |
|----------------|--------------|---------|
| Standard Scaled Dot-Product | Basic matrix multiplication with scaling | All models |
| Flash Attention | Memory-efficient, faster computation | All models with hardware support |
| Fused Attention | Hardware-specific optimizations | Model-specific implementations |
| Context-Parallel Attention | Distributed processing of context | Advanced distributed training |

Sources:
- [paddlenlp/transformers/llama/modeling.py:217-251](paddlenlp/transformers/llama/modeling.py:217-251)
- [paddlenlp/transformers/llama/fusion_ops.py:166-313](paddlenlp/transformers/llama/fusion_ops.py:166-313)
- [paddlenlp/transformers/qwen/modeling.py:141-314](paddlenlp/transformers/qwen/modeling.py:141-314)

## Position Embeddings

Position embeddings are crucial components in transformer-based LLMs to provide positional information:

### Types of Position Embeddings

1. **Rotary Position Embeddings (RoPE)**:
   - Used in LLaMA, QWen, and many other models
   - Encodes absolute positions while maintaining relative positions
   - Multiple variants for different scaling strategies:
     - Standard RoPE
     - Linear Scaling RoPE
     - NTK Scaling RoPE
     - Dynamic NTK Scaling RoPE
     - Llama3 RoPE

2. **Alibi Position Embeddings**:
   - Optional alternative in LLaMA models
   - Adds bias to attention scores based on position differences

3. **Absolute Position Embeddings**:
   - Used in GPT models
   - Directly adds learned position embeddings to token embeddings

```mermaid
graph TD
    subgraph "Position Embedding Types"
        RoPE["Rotary Position<br>Embeddings"]
        Alibi["Alibi Position<br>Embeddings"]
        Absolute["Absolute Position<br>Embeddings"]
    end
    
    subgraph "RoPE Variations"
        StandardRoPE["LlamaRotaryEmbedding"]
        LinearRoPE["LlamaLinearScalingRotaryEmbedding"]
        NTKRoPE["LlamaNTKScalingRotaryEmbedding"]
        DynamicNTKRoPE["LlamaDynamicNTKScalingRotaryEmbedding"]
        Llama3RoPE["Llama3RotaryEmbedding"]
    end
    
    subgraph "Implementation"
        ApplyRoPE["apply_rotary_pos_emb"]
        BuildAlibi["build_alibi_tensor"]
        FusedRoPE["fused_rotary_position_embedding"]
    end
    
    RoPE --> StandardRoPE
    RoPE --> LinearRoPE
    RoPE --> NTKRoPE
    RoPE --> DynamicNTKRoPE
    RoPE --> Llama3RoPE
    
    StandardRoPE --> ApplyRoPE
    LinearRoPE --> ApplyRoPE
    NTKRoPE --> ApplyRoPE
    DynamicNTKRoPE --> ApplyRoPE
    Llama3RoPE --> ApplyRoPE
    
    RoPE --> FusedRoPE
    Alibi --> BuildAlibi
```

Sources:
- [paddlenlp/transformers/llama/modeling.py:426-591](paddlenlp/transformers/llama/modeling.py:426-591)
- [paddlenlp/transformers/llama/modeling.py:598-611](paddlenlp/transformers/llama/modeling.py:598-611)
- [paddlenlp/transformers/gpt/modeling.py:717-774](paddlenlp/transformers/gpt/modeling.py:717-774)
- [paddlenlp/transformers/qwen/modeling.py:228-253](paddlenlp/transformers/qwen/modeling.py:228-253)
- [paddlenlp/transformers/qwen2/modeling.py:331-363](paddlenlp/transformers/qwen2/modeling.py:331-363)

### Long Context Extensions

PaddleNLP provides support for extending the context length beyond the training context window through various strategies:

- **Linear RoPE Scaling**: Scales the RoPE base to effectively extend context
- **NTK-aware RoPE Scaling**: Uses Neural Tangent Kernel-inspired scaling
- **Dynamic NTK Scaling**: Adapts scaling based on the actual context length
- **Plug-in Long Sequence Strategies**: Via the `LongSequenceStrategies` module

Sources:
- [paddlenlp/transformers/llama/modeling.py:472-507](paddlenlp/transformers/llama/modeling.py:472-507)
- [paddlenlp/transformers/llama/configuration.py:177-195](paddlenlp/transformers/llama/configuration.py:177-195)
- [paddlenlp/transformers/qwen/modeling.py:215-224](paddlenlp/transformers/qwen/modeling.py:215-224)

## Normalization Layers

LLMs use different normalization techniques:

| Normalization Type | Description | Used In |
|--------------------|-------------|---------|
| RMSNorm | Root Mean Square Layer Normalization | LLaMA, QWen |
| LayerNorm | Standard Layer Normalization | GPT |

These normalizations can often be fused for performance:

```python
# Standard RMSNorm
variance = hidden_states.pow(2).mean(-1, keepdim=True)
hidden_states = paddle.rsqrt(variance + self.variance_epsilon) * hidden_states

# Fused RMSNorm
hidden_states = fusion_ops.fusion_rms_norm(hidden_states, self.weight, self.variance_epsilon, self.use_fast_layer_norm)
```

Sources:
- [paddlenlp/transformers/llama/modeling.py:375-411](paddlenlp/transformers/llama/modeling.py:375-411)
- [paddlenlp/transformers/gpt/modeling.py:779-791](paddlenlp/transformers/gpt/modeling.py:779-791)
- [paddlenlp/transformers/qwen2/modeling.py:296-328](paddlenlp/transformers/qwen2/modeling.py:296-328)
- [paddlenlp/transformers/llama/fusion_ops.py:143-163](paddlenlp/transformers/llama/fusion_ops.py:143-163)

## Feed-Forward Networks

The feed-forward networks in LLMs typically use:

1. **SwiGLU Activation**:
   - Used in LLaMA and QWen models
   - Combination of SiLU (Sigmoid Linear Unit) and linear projection
   - Often implemented with fused operations

2. **GELU Activation**:
   - Used in GPT models
   - Classic activation function for transformer models

```mermaid
graph TD
    subgraph "Feed-Forward Network"
        Input["Input Hidden States"]
        GateProj["Gate Projection"]
        UpProj["Up Projection"]
        Activation["Activation (SwiGLU/GELU)"]
        Multiply["Multiply"]
        DownProj["Down Projection"]
        Output["Output Hidden States"]
    end
    
    Input --> GateProj
    Input --> UpProj
    GateProj --> Activation
    Activation --> Multiply
    UpProj --> Multiply
    Multiply --> DownProj
    DownProj --> Output
```

Sources:
- [paddlenlp/transformers/llama/modeling.py:614-690](paddlenlp/transformers/llama/modeling.py:614-690)
- [paddlenlp/transformers/gpt/modeling.py:569-714](paddlenlp/transformers/gpt/modeling.py:569-714)
- [paddlenlp/transformers/qwen/modeling.py:423-498](paddlenlp/transformers/qwen/modeling.py:423-498)
- [paddlenlp/transformers/qwen2/modeling.py:388-477](paddlenlp/transformers/qwen2/modeling.py:388-477)

## Hardware-Specific Optimizations

PaddleNLP provides optimizations for various hardware platforms:

| Hardware | Optimizations |
|----------|---------------|
| GPU | Flash Attention, Fused Operations |
| NPU | Custom NPU-optimized kernels |
| MLU | Custom MLU-optimized kernels |
| GCU | Custom GCU-optimized kernels |
| Intel HPU | Custom HPU-optimized kernels |

The framework automatically detects the hardware environment and applies the appropriate optimizations:

```python
def get_env_device():
    if paddle.is_compiled_with_cuda():
        return "gpu"
    elif "npu" in paddle.device.get_all_custom_device_type():
        return "npu"
    elif "mlu" in paddle.device.get_all_custom_device_type():
        return "mlu"
    # ... more device types
    return "cpu"
```

Sources:
- [paddlenlp/utils/tools.py:119-137](paddlenlp/utils/tools.py:119-137)
- [paddlenlp/transformers/llama/fusion_ops.py:58-96](paddlenlp/transformers/llama/fusion_ops.py:58-96)
- [paddlenlp/transformers/llama/fusion_ops.py:166-313](paddlenlp/transformers/llama/fusion_ops.py:166-313)

## Pipeline Parallelism Support

PaddleNLP provides pipeline parallelism implementations for LLMs to enable efficient training of large models across multiple devices:

```mermaid
graph TD
    subgraph "Pipeline Parallelism Components"
        ModelPipe["LlamaForCausalLMPipe/GPTForCausalLMPipe/QWenForCausalLMPipe"]
        PipelineLayer["PipelineLayer"]
        LayerDesc["LayerDesc"]
        SharedLayerDesc["SharedLayerDesc"]
    end
    
    subgraph "Pipeline Stages"
        EmbeddingStage["Embedding Layer"]
        DecoderStages["Decoder Layers"]
        NormStage["Final Norm Layer"]
        LMHeadStage["LM Head Layer"]
    end
    
    ModelPipe --> PipelineLayer
    LayerDesc --> PipelineLayer
    SharedLayerDesc --> PipelineLayer
    
    PipelineLayer --> EmbeddingStage
    PipelineLayer --> DecoderStages
    PipelineLayer --> NormStage
    PipelineLayer --> LMHeadStage
    
    EmbeddingStage --> DecoderStages
    DecoderStages --> NormStage
    NormStage --> LMHeadStage
```

Key pipeline implementations:
- `LlamaForCausalLMPipe`: Pipeline parallelism for LLaMA models
- `GPTForCausalLMPipe`: Pipeline parallelism for GPT models
- `QWenForCausalLMPipe`: Pipeline parallelism for QWen models

Each implementation breaks down the model into pipeline stages that can be distributed across different devices.

Sources:
- [paddlenlp/transformers/llama/modeling_pp.py:340-571](paddlenlp/transformers/llama/modeling_pp.py:340-571)
- [paddlenlp/transformers/gpt/modeling_pp.py:158-241](paddlenlp/transformers/gpt/modeling_pp.py:158-241)
- [paddlenlp/transformers/qwen/modeling_pp.py:75-181](paddlenlp/transformers/qwen/modeling_pp.py:75-181)
- [paddlenlp/transformers/qwen2/modeling_pp.py:341-527](paddlenlp/transformers/qwen2/modeling_pp.py:341-527)

## Memory Optimizations

PaddleNLP implements various memory optimizations for training large LLMs:

1. **Activation Recomputation (Gradient Checkpointing)**:
   - Configurable recomputation granularity: `full`, `full_attn`, or `core_attn`
   - Recompute intervals for pipeline parallelism
   - Refined recomputation to skip certain operations

2. **Flash Attention**:
   - Memory-efficient attention implementation
   - Reduces both memory usage and computation time

3. **Tensor Parallelism**:
   - Splits model parameters across devices
   - Reduces per-device memory requirements

4. **Sequence Parallelism**:
   - Partitions sequences across devices
   - Complements tensor parallelism for better memory scaling

Sources:
- [paddlenlp/transformers/llama/modeling.py:722-742](paddlenlp/transformers/llama/modeling.py:722-742)
- [paddlenlp/transformers/llama/modeling_pp.py:281-308](paddlenlp/transformers/llama/modeling_pp.py:281-308)
- [paddlenlp/transformers/refined_recompute.py](paddlenlp/transformers/refined_recompute.py)
- [paddlenlp/transformers/llama/fusion_ops.py:166-313](paddlenlp/transformers/llama/fusion_ops.py:166-313)

## Dataset Support

PaddleNLP provides specialized datasets optimized for LLM training:

### Causal Dataset

`CausalDataset` is designed for autoregressive language modeling, supporting efficient storage and retrieval of token sequences:

```mermaid
graph TD
    subgraph "Dataset Components"
        CausalDataset["CausalDataset"]
        IndexedDataset["IndexedDataset"]
        BlendableDataset["BlendableDataset"]
    end
    
    subgraph "Dataset Creation"
        BuildDatasets["build_train_valid_test_datasets"]
        GetSplit["get_train_valid_test_split_"]
        GetWeights["get_datasets_weights_and_num_samples"]
    end
    
    CausalDataset --> IndexedDataset
    BlendableDataset --> CausalDataset
    
    BuildDatasets --> GetSplit
    BuildDatasets --> GetWeights
    BuildDatasets --> CausalDataset
    BuildDatasets --> BlendableDataset
```

Key dataset features:
- Efficient storage with MMap-based access
- Support for blending multiple datasets with different weights
- Train/validation/test splitting
- Document-level indexing

Sources:
- [paddlenlp/data/causal_dataset.py:112-199](paddlenlp/data/causal_dataset.py:112-199)
- [paddlenlp/data/indexed_dataset.py:56-73](paddlenlp/data/indexed_dataset.py:56-73)
- [paddlenlp/data/blendable_dataset.py:31-68](paddlenlp/data/blendable_dataset.py:31-68)

## Model Configurations

Model configurations define the architecture and behavior of LLMs:

### LLaMA Configuration

```python
class LlamaConfig(PretrainedConfig):
    def __init__(
        self,
        vocab_size=32000,
        hidden_size=4096,
        intermediate_size=11008,
        num_hidden_layers=32,
        num_attention_heads=32,
        num_key_value_heads=None,  # For GQA/MQA
        max_position_embeddings=2048,
        rope_theta=10000.0,
        rope_scaling_type=None,
        rope_scaling_factor=1.0,
        use_cache=True,
        # More parameters...
    ):
        # ...
```

### GPT Configuration

```python
class GPTConfig(PretrainedConfig):
    def __init__(
        self,
        vocab_size=30522,
        hidden_size=768,
        num_hidden_layers=12,
        num_attention_heads=12,
        intermediate_size=3072,
        hidden_act="gelu",
        hidden_dropout_prob=0.1,
        max_position_embeddings=512,
        # More parameters...
    ):
        # ...
```

### QWen Configuration

```python
class QWenConfig(PretrainedConfig):
    def __init__(
        self,
        vocab_size=151936,
        hidden_size=4096,
        num_hidden_layers=32,
        num_attention_heads=32,
        intermediate_size=22016,
        kv_channels=128,
        rotary_pct=1.0,
        use_dynamic_ntk=True,
        use_logn_attn=True,
        # More parameters...
    ):
        # ...
```

Sources:
- [paddlenlp/transformers/llama/configuration.py:68-212](paddlenlp/transformers/llama/configuration.py:68-212)
- [paddlenlp/transformers/gpt/configuration.py:163-212](paddlenlp/transformers/gpt/configuration.py:163-212)
- [paddlenlp/transformers/qwen/configuration.py:20-87](paddlenlp/transformers/qwen/configuration.py:20-87)
- [paddlenlp/transformers/qwen2/configuration.py:24-208](paddlenlp/transformers/qwen2/configuration.py:24-208)

## Conclusion

PaddleNLP provides comprehensive support for modern Large Language Models, with optimized implementations of popular architectures like LLaMA, GPT, and QWen. The framework offers a unified API while preserving architecture-specific optimizations, along with extensive performance optimizations for different hardware platforms. Advanced features like distributed training, memory optimizations, and specialized datasets make it suitable for both research and production deployment of large-scale language models.

For more information on training and fine-tuning, see [Training System](#3) and [Parameter-Efficient Fine-Tuning](#3.2). For deployment and inference, see [Inference and Serving](#4).

---

# Page: ERNIE Model Family

# ERNIE Model Family

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [paddlenlp/transformers/bert/modeling.py](paddlenlp/transformers/bert/modeling.py)
- [paddlenlp/transformers/bert/tokenizer.py](paddlenlp/transformers/bert/tokenizer.py)
- [paddlenlp/transformers/distilbert/configuration.py](paddlenlp/transformers/distilbert/configuration.py)
- [paddlenlp/transformers/distilbert/modeling.py](paddlenlp/transformers/distilbert/modeling.py)
- [paddlenlp/transformers/distilbert/tokenizer.py](paddlenlp/transformers/distilbert/tokenizer.py)
- [paddlenlp/transformers/ernie/modeling.py](paddlenlp/transformers/ernie/modeling.py)
- [paddlenlp/transformers/ernie/tokenizer.py](paddlenlp/transformers/ernie/tokenizer.py)
- [paddlenlp/transformers/mbart/tokenizer.py](paddlenlp/transformers/mbart/tokenizer.py)
- [paddlenlp/transformers/nezha/__init__.py](paddlenlp/transformers/nezha/__init__.py)
- [paddlenlp/transformers/nezha/configuration.py](paddlenlp/transformers/nezha/configuration.py)
- [paddlenlp/transformers/nezha/modeling.py](paddlenlp/transformers/nezha/modeling.py)
- [paddlenlp/transformers/nezha/tokenizer.py](paddlenlp/transformers/nezha/tokenizer.py)
- [paddlenlp/transformers/roberta/modeling.py](paddlenlp/transformers/roberta/modeling.py)
- [paddlenlp/transformers/roberta/tokenizer.py](paddlenlp/transformers/roberta/tokenizer.py)
- [paddlenlp/transformers/t5/tokenizer.py](paddlenlp/transformers/t5/tokenizer.py)
- [tests/transformers/codegen/test_tokenizer.py](tests/transformers/codegen/test_tokenizer.py)
- [tests/transformers/distilbert/__init__.py](tests/transformers/distilbert/__init__.py)
- [tests/transformers/distilbert/test_modeling.py](tests/transformers/distilbert/test_modeling.py)
- [tests/transformers/gpt/test_tokenizer.py](tests/transformers/gpt/test_tokenizer.py)
- [tests/transformers/nezha/__init__.py](tests/transformers/nezha/__init__.py)
- [tests/transformers/nezha/test_modeling.py](tests/transformers/nezha/test_modeling.py)
- [tests/transformers/nezha/test_tokenizer.py](tests/transformers/nezha/test_tokenizer.py)
- [tests/transformers/roberta/test_tokenizer.py](tests/transformers/roberta/test_tokenizer.py)
- [tests/transformers/t5/test_tokenizer.py](tests/transformers/t5/test_tokenizer.py)

</details>



The ERNIE (Enhanced Representation through kNowledge IntEgration) model family is a series of pre-trained language models implemented in PaddleNLP. This document provides a technical overview of the architecture, components, and variants of ERNIE models, focusing on their implementation details in the codebase.

For information about large language models like Llama and GPT, see [Large Language Models](#2.1).

## Overview

ERNIE models are transformer-based architectures similar to BERT but with specific enhancements for knowledge integration. The model family includes multiple generations (1.0, 2.0, 3.0) and various sizes (from nano to large), with special adaptations for Chinese language understanding.

```mermaid
graph TD
    subgraph "ERNIE Model Family Architecture"
        Base["ErniePretrainedModel"]
        Model["ErnieModel"]
        
        Task1["ErnieForSequenceClassification"]
        Task2["ErnieForTokenClassification"]
        Task3["ErnieForQuestionAnswering"] 
        Task4["ErnieForPretraining"]
        Task5["ErnieForMaskedLM"]
        Task6["ErnieForMultipleChoice"]
        Task7["UIE"]
        Task8["UTC"]
        
        Base --> Model
        Model --> Task1
        Model --> Task2
        Model --> Task3
        Model --> Task4
        Model --> Task5
        Model --> Task6
        Model --> Task7
        Model --> Task8
    end
```

Sources:
- [paddlenlp/transformers/ernie/modeling.py:44-56](paddlenlp/transformers/ernie/modeling.py:44-56)
- [paddlenlp/transformers/ernie/modeling.py:183-380](paddlenlp/transformers/ernie/modeling.py:183-380)
- [paddlenlp/transformers/ernie/modeling.py:147-164](paddlenlp/transformers/ernie/modeling.py:147-164)

## Core Architecture

The ERNIE model is based on a transformer encoder architecture with specific embedding components. The base model consists of the following key components:

```mermaid
graph TD
    subgraph "ErnieModel Components"
        Input["Input IDs"] --> Embeddings["ErnieEmbeddings"]
        Embeddings --> Encoder["Transformer Encoder"]
        Encoder --> Output["Hidden States"]
        Output --> Pooler["ErniePooler"]
        
        subgraph "ErnieEmbeddings"
            Word["Word Embeddings"]
            Position["Position Embeddings"]
            TokenType["Token Type Embeddings"]
            TaskType["Task Type Embeddings (Optional)"]
            LayerNorm["Layer Normalization"]
            
            Word --> CombinedEmb
            Position --> CombinedEmb["Combined Embeddings"]
            TokenType --> CombinedEmb
            TaskType --> CombinedEmb
            CombinedEmb --> LayerNorm
        end
    end
```

Sources:
- [paddlenlp/transformers/ernie/modeling.py:59-129](paddlenlp/transformers/ernie/modeling.py:59-129)
- [paddlenlp/transformers/ernie/modeling.py:132-144](paddlenlp/transformers/ernie/modeling.py:132-144)
- [paddlenlp/transformers/ernie/modeling.py:183-380](paddlenlp/transformers/ernie/modeling.py:183-380)

### ErnieModel

The `ErnieModel` class is the core implementation of the ERNIE architecture. It inherits from `ErniePretrainedModel` and contains:

1. Embeddings layer (`ErnieEmbeddings`) - Processes input IDs into embedded representations
2. Transformer encoder - A stack of transformer encoder layers for contextualized representations
3. Pooler layer (`ErniePooler`) - Processes the output for sentence-level tasks

```python
# Code structure of ErnieModel forward method
def forward(
    self,
    input_ids: Optional[Tensor] = None,
    token_type_ids: Optional[Tensor] = None,
    position_ids: Optional[Tensor] = None,
    attention_mask: Optional[Tensor] = None,
    task_type_ids: Optional[Tensor] = None,
    past_key_values: Optional[Tuple[Tuple[Tensor]]] = None,
    inputs_embeds: Optional[Tensor] = None,
    use_cache: Optional[bool] = None,
    output_hidden_states: Optional[bool] = None,
    output_attentions: Optional[bool] = None,
    return_dict: Optional[bool] = None,
):
    # 1. Get embeddings
    embedding_output = self.embeddings(...)
    
    # 2. Pass through encoder
    encoder_outputs = self.encoder(...)
    
    # 3. Pool the output
    sequence_output = encoder_outputs[0]
    pooled_output = self.pooler(sequence_output)
    
    # 4. Return outputs based on options
    return (sequence_output, pooled_output) + encoder_outputs[1:]
```

Sources:
- [paddlenlp/transformers/ernie/modeling.py:227-380](paddlenlp/transformers/ernie/modeling.py:227-380)

### Task-Specific Models

ERNIE provides several task-specific models that extend the base `ErnieModel`:

| Model Class | Purpose | Implementation Details |
|-------------|---------|------------------------|
| `ErnieForSequenceClassification` | Text classification | Adds a classification head on top of pooled output |
| `ErnieForTokenClassification` | Token-level classification (e.g., NER) | Adds a classification head on top of token representations |
| `ErnieForQuestionAnswering` | QA tasks like SQuAD | Adds a span prediction head to identify answer spans |
| `ErnieForPretraining` | Pre-training with MLM and NSP | Implements masked language modeling and next sentence prediction |
| `ErnieForMaskedLM` | Masked language modeling | Focuses on word prediction in masked positions |
| `ErnieForMultipleChoice` | Multiple choice tasks | Adapts the model for multiple choice selection |
| `UIE` | Universal Information Extraction | Specialized for extracting structured information |
| `UTC` | Universal Text Classification | Specialized for unified text classification |

Sources:
- [paddlenlp/transformers/ernie/modeling.py:383-508](paddlenlp/transformers/ernie/modeling.py:383-508)
- [paddlenlp/transformers/ernie/modeling.py:511-632](paddlenlp/transformers/ernie/modeling.py:511-632)
- [paddlenlp/transformers/ernie/modeling.py:635-738](paddlenlp/transformers/ernie/modeling.py:635-738)

## Model Variants

The ERNIE family includes multiple versions and sizes to accommodate different use cases and resource constraints.

```mermaid
graph TD
    subgraph "ERNIE Model Variants"
        ERNIE["ERNIE Family"]
        
        ERNIE1["ERNIE 1.0"] 
        ERNIE2["ERNIE 2.0"] 
        ERNIE3["ERNIE 3.0"]
        ERNIETiny["ERNIE Tiny"]
        
        ERNIE1_Base["ernie-1.0-base-zh"]
        ERNIE1_Large["ernie-1.0-large-zh-cw"]
        
        ERNIE2_Base_ZH["ernie-2.0-base-zh"]
        ERNIE2_Large_ZH["ernie-2.0-large-zh"]
        ERNIE2_Base_EN["ernie-2.0-base-en"]
        ERNIE2_Large_EN["ernie-2.0-large-en"]
        
        ERNIE3_Base["ernie-3.0-base-zh"]
        ERNIE3_Mini["ernie-3.0-mini-zh"]
        ERNIE3_Micro["ernie-3.0-micro-zh"]
        ERNIE3_Nano["ernie-3.0-nano-zh"]
        ERNIE3_XBase["ernie-3.0-xbase-zh"]
        ERNIE3_Tiny["ernie-3.0-tiny-*"]
        
        ERNIE --> ERNIE1
        ERNIE --> ERNIE2
        ERNIE --> ERNIE3
        ERNIE --> ERNIETiny
        
        ERNIE1 --> ERNIE1_Base
        ERNIE1 --> ERNIE1_Large
        
        ERNIE2 --> ERNIE2_Base_ZH
        ERNIE2 --> ERNIE2_Large_ZH
        ERNIE2 --> ERNIE2_Base_EN
        ERNIE2 --> ERNIE2_Large_EN
        
        ERNIE3 --> ERNIE3_Base
        ERNIE3 --> ERNIE3_Mini
        ERNIE3 --> ERNIE3_Micro
        ERNIE3 --> ERNIE3_Nano
        ERNIE3 --> ERNIE3_XBase
        ERNIE3 --> ERNIE3_Tiny
    end
```

Sources:
- [paddlenlp/transformers/ernie/tokenizer.py:30-109](paddlenlp/transformers/ernie/tokenizer.py:30-109)
- [paddlenlp/transformers/ernie/tokenizer.py:162-242](paddlenlp/transformers/ernie/tokenizer.py:162-242)

### ERNIE Generations

The ERNIE model has evolved through several generations:

1. **ERNIE 1.0**: The initial version with basic knowledge integration capabilities
2. **ERNIE 2.0**: Enhanced with continual pre-training and multi-task learning
3. **ERNIE 3.0**: The latest generation with unified framework and stronger language understanding

### Size Variations

ERNIE models come in different sizes to accommodate various resource constraints:

| Size | Description | Typical Use Cases |
|------|-------------|-------------------|
| Large | Largest model with highest capacity | State-of-the-art performance for resource-rich environments |
| Base | Standard size, good balance of performance and efficiency | General-purpose applications |
| Medium | Reduced size with reasonable performance | Applications with moderate resource constraints |
| Mini | Small size for efficiency | Resource-constrained environments |
| Micro | Very small model | Edge devices or applications with strict latency requirements |
| Nano | Extremely small model | Highly constrained environments |
| Tiny | Specialized small model variants | Specific applications with size constraints |

Sources:
- [paddlenlp/transformers/ernie/tokenizer.py:30-109](paddlenlp/transformers/ernie/tokenizer.py:30-109)

### Task-Specific Variants

ERNIE also offers task-specific variants:

1. **RocketQA**: Optimized for retrieval and question-answering tasks
2. **UIE (Universal Information Extraction)**: Specialized for extracting structured information
3. **UTC (Universal Text Classification)**: Unified framework for text classification tasks

Sources:
- [paddlenlp/transformers/ernie/tokenizer.py:162-242](paddlenlp/transformers/ernie/tokenizer.py:162-242)

## Tokenization

ERNIE uses specialized tokenizers with emphasis on Chinese language processing.

```mermaid
graph TD
    subgraph "ERNIE Tokenization Process"
        Text["Input Text"] --> BasicTokenizer["BasicTokenizer"]
        BasicTokenizer --> WordTokens["Word Tokens"]
        WordTokens --> WordpieceTokenizer["WordpieceTokenizer"]
        WordpieceTokenizer --> Subwords["Subword Tokens"]
        Subwords --> TokenIDs["Token IDs"]
        
        subgraph "BasicTokenizer Operations"
            Clean["Clean Text"]
            Chinese["Handle Chinese Chars"]
            Lower["Lowercase (Optional)"]
            Punctuation["Split Punctuation"]
            
            Clean --> Chinese
            Chinese --> Lower
            Lower --> Punctuation
        end
    end
```

Sources:
- [paddlenlp/transformers/ernie/tokenizer.py:112-445](paddlenlp/transformers/ernie/tokenizer.py:112-445)
- [paddlenlp/transformers/bert/tokenizer.py:36-197](paddlenlp/transformers/bert/tokenizer.py:36-197)
- [paddlenlp/transformers/bert/tokenizer.py:200-281](paddlenlp/transformers/bert/tokenizer.py:200-281)

### ErnieTokenizer

The `ErnieTokenizer` class handles tokenization for ERNIE models. Key features include:

1. Uses WordPiece tokenization, similar to BERT
2. Has special handling for Chinese characters
3. Supports adding special tokens like `[CLS]`, `[SEP]`, `[PAD]`, and `[MASK]`
4. Can build attention masks and token type IDs for model inputs

```python
# Typical usage of ErnieTokenizer
from paddlenlp.transformers import ErnieTokenizer

# Initialize tokenizer
tokenizer = ErnieTokenizer.from_pretrained('ernie-1.0')

# Tokenize text
inputs = tokenizer('Welcome to use PaddlePaddle and PaddleNLP!')
# Result: {'input_ids': [101, 4444, 4385, 1545, 6712, 10062, 9568, 9756, 9500, 102], 'token_type_ids': [0, 0, 0, 0, 0, 0, 0, 0, 0, 0]}
```

Sources:
- [paddlenlp/transformers/ernie/tokenizer.py:112-445](paddlenlp/transformers/ernie/tokenizer.py:112-445)

### ErnieTinyTokenizer

For ERNIE-Tiny models, a specialized tokenizer (`ErnieTinyTokenizer`) is provided that uses SentencePiece for tokenization:

1. Uses a Chinese word segmentation model
2. Applies SentencePiece to segment words into subwords
3. Specifically optimized for ERNIE-Tiny models

Sources:
- [paddlenlp/transformers/ernie/tokenizer.py:575-628](paddlenlp/transformers/ernie/tokenizer.py:575-628)

## Relationship to Other Models

ERNIE shares architectural similarities with other transformer-based models but has unique features, especially for Chinese language processing.

```mermaid
graph LR
    subgraph "Transformer-Based Model Family"
        BERT["BERT"]
        RoBERTa["RoBERTa"]
        ERNIE["ERNIE"]
        NeZha["NeZha"]
        DistilBERT["DistilBERT"]
        
        BERT -->|"Extended with knowledge integration"| ERNIE
        RoBERTa -->|"Influenced"| ERNIE
        ERNIE -->|"Knowledge distillation"| DistilBERT
        ERNIE -->|"Relative position encoding"| NeZha
    end
```

Sources:
- [paddlenlp/transformers/bert/modeling.py:65-105](paddlenlp/transformers/bert/modeling.py:65-105)
- [paddlenlp/transformers/roberta/modeling.py:67-126](paddlenlp/transformers/roberta/modeling.py:67-126)
- [paddlenlp/transformers/ernie/modeling.py:59-129](paddlenlp/transformers/ernie/modeling.py:59-129)

### Comparison with BERT

ERNIE extends BERT with:

1. Knowledge integration through pre-training tasks
2. Optimizations for Chinese language understanding
3. Support for task-specific embeddings
4. Extended positional embeddings (up to 2048 for some variants)

Sources:
- [paddlenlp/transformers/bert/modeling.py:65-105](paddlenlp/transformers/bert/modeling.py:65-105)
- [paddlenlp/transformers/ernie/modeling.py:59-129](paddlenlp/transformers/ernie/modeling.py:59-129)

### Comparison with RoBERTa

ERNIE incorporates some improvements similar to RoBERTa:

1. Dynamic masking strategies during pre-training
2. Larger batch sizes and more training data
3. Removing next sentence prediction in some variants

Sources:
- [paddlenlp/transformers/roberta/modeling.py:67-126](paddlenlp/transformers/roberta/modeling.py:67-126)
- [paddlenlp/transformers/ernie/modeling.py:59-129](paddlenlp/transformers/ernie/modeling.py:59-129)

## Usage Examples

### Basic Usage

```python
# Load pre-trained ERNIE model and tokenizer
from paddlenlp.transformers import ErnieModel, ErnieTokenizer

tokenizer = ErnieTokenizer.from_pretrained('ernie-1.0')
model = ErnieModel.from_pretrained('ernie-1.0')

# Process text
inputs = tokenizer("Welcome to use PaddlePaddle and PaddleNLP!")
inputs = {k: paddle.to_tensor([v]) for (k, v) in inputs.items()}

# Get model outputs
sequence_output, pooled_output = model(**inputs)
```

Sources:
- [paddlenlp/transformers/ernie/modeling.py:304-316](paddlenlp/transformers/ernie/modeling.py:304-316)

### Sequence Classification

```python
# Load pre-trained model for sequence classification
from paddlenlp.transformers import ErnieForSequenceClassification, ErnieTokenizer

tokenizer = ErnieTokenizer.from_pretrained('ernie-1.0')
model = ErnieForSequenceClassification.from_pretrained('ernie-1.0')

# Process text
inputs = tokenizer("Welcome to use PaddlePaddle and PaddleNLP!")
inputs = {k: paddle.to_tensor([v]) for (k, v) in inputs.items()}

# Get classification logits
logits = model(**inputs)
```

Sources:
- [paddlenlp/transformers/ernie/modeling.py:447-459](paddlenlp/transformers/ernie/modeling.py:447-459)

### Question Answering

```python
# Load pre-trained model for question answering
from paddlenlp.transformers import ErnieForQuestionAnswering, ErnieTokenizer

tokenizer = ErnieTokenizer.from_pretrained('ernie-1.0')
model = ErnieForQuestionAnswering.from_pretrained('ernie-1.0')

# Process text
inputs = tokenizer("Welcome to use PaddlePaddle and PaddleNLP!")
inputs = {k: paddle.to_tensor([v]) for (k, v) in inputs.items()}

# Get start and end logits for answer span
logits = model(**inputs)
```

Sources:
- [paddlenlp/transformers/ernie/modeling.py:575-587](paddlenlp/transformers/ernie/modeling.py:575-587)

## Pre-trained Weights

ERNIE provides numerous pre-trained models with different capabilities:

| Model Name | Languages | Size | Context Length | Features |
|------------|-----------|------|---------------|----------|
| ernie-1.0-base-zh | Chinese | Base | 513 | Basic Chinese language understanding |
| ernie-1.0-large-zh-cw | Chinese | Large | 512 | Enhanced with Chinese word knowledge |
| ernie-2.0-base-zh | Chinese | Base | 513 | Multi-task pre-training for Chinese |
| ernie-2.0-large-zh | Chinese | Large | 512 | Large model with multi-task pre-training |
| ernie-2.0-base-en | English | Base | 512 | English language understanding |
| ernie-3.0-base-zh | Chinese | Base | 2048 | Unified framework with longer context |
| ernie-3.0-mini-zh | Chinese | Mini | 2048 | Smaller model with long context support |
| ernie-3.0-micro-zh | Chinese | Micro | 2048 | Very small model with long context |
| ernie-3.0-nano-zh | Chinese | Nano | 2048 | Extremely small model with long context |

Sources:
- [paddlenlp/transformers/ernie/tokenizer.py:30-109](paddlenlp/transformers/ernie/tokenizer.py:30-109)
- [paddlenlp/transformers/ernie/tokenizer.py:162-242](paddlenlp/transformers/ernie/tokenizer.py:162-242)

## Conclusion

The ERNIE model family provides a comprehensive set of pre-trained language models with special focus on Chinese language understanding. With various sizes and task-specific variants, ERNIE offers flexible options for different NLP applications. Its architecture builds upon transformer-based models like BERT and RoBERTa while introducing unique features for knowledge integration and multilingual support.

---

# Page: Other Transformer Models

# Other Transformer Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [paddlenlp/datasets/bellegroup.py](paddlenlp/datasets/bellegroup.py)
- [paddlenlp/layers/__init__.py](paddlenlp/layers/__init__.py)
- [paddlenlp/layers/linear.py](paddlenlp/layers/linear.py)
- [paddlenlp/transformers/albert/modeling.py](paddlenlp/transformers/albert/modeling.py)
- [paddlenlp/transformers/blip_2/modeling.py](paddlenlp/transformers/blip_2/modeling.py)
- [paddlenlp/transformers/bloom/configuration.py](paddlenlp/transformers/bloom/configuration.py)
- [paddlenlp/transformers/bloom/modeling.py](paddlenlp/transformers/bloom/modeling.py)
- [paddlenlp/transformers/chatglm/configuration.py](paddlenlp/transformers/chatglm/configuration.py)
- [paddlenlp/transformers/chatglm/modeling.py](paddlenlp/transformers/chatglm/modeling.py)
- [paddlenlp/transformers/chatglm_v2/configuration.py](paddlenlp/transformers/chatglm_v2/configuration.py)
- [paddlenlp/transformers/chatglm_v2/modeling.py](paddlenlp/transformers/chatglm_v2/modeling.py)
- [paddlenlp/transformers/codegen/configuration.py](paddlenlp/transformers/codegen/configuration.py)
- [paddlenlp/transformers/electra/modeling.py](paddlenlp/transformers/electra/modeling.py)
- [paddlenlp/transformers/electra/tokenizer.py](paddlenlp/transformers/electra/tokenizer.py)
- [paddlenlp/transformers/ernie_gram/modeling.py](paddlenlp/transformers/ernie_gram/modeling.py)
- [paddlenlp/transformers/ernie_m/modeling.py](paddlenlp/transformers/ernie_m/modeling.py)
- [paddlenlp/transformers/glm/configuration.py](paddlenlp/transformers/glm/configuration.py)
- [paddlenlp/transformers/glm/modeling.py](paddlenlp/transformers/glm/modeling.py)
- [paddlenlp/transformers/glm/tokenizer.py](paddlenlp/transformers/glm/tokenizer.py)
- [paddlenlp/transformers/jamba/__init__.py](paddlenlp/transformers/jamba/__init__.py)
- [paddlenlp/transformers/jamba/configuration.py](paddlenlp/transformers/jamba/configuration.py)
- [paddlenlp/transformers/jamba/modeling.py](paddlenlp/transformers/jamba/modeling.py)
- [paddlenlp/transformers/jamba/tokenizer.py](paddlenlp/transformers/jamba/tokenizer.py)
- [paddlenlp/transformers/mixtral/modeling.py](paddlenlp/transformers/mixtral/modeling.py)
- [paddlenlp/transformers/opt/configuration.py](paddlenlp/transformers/opt/configuration.py)
- [paddlenlp/transformers/opt/modeling.py](paddlenlp/transformers/opt/modeling.py)
- [paddlenlp/transformers/roformer/modeling.py](paddlenlp/transformers/roformer/modeling.py)
- [paddlenlp/transformers/skep/modeling.py](paddlenlp/transformers/skep/modeling.py)
- [paddlenlp/transformers/tinybert/modeling.py](paddlenlp/transformers/tinybert/modeling.py)
- [tests/transformers/albert/test_tokenizer.py](tests/transformers/albert/test_tokenizer.py)
- [tests/transformers/bloom/test_modeling.py](tests/transformers/bloom/test_modeling.py)
- [tests/transformers/chatglm_v2/test_modeling.py](tests/transformers/chatglm_v2/test_modeling.py)
- [tests/transformers/electra/test_modeling.py](tests/transformers/electra/test_modeling.py)
- [tests/transformers/ernie/test_modeling.py](tests/transformers/ernie/test_modeling.py)
- [tests/transformers/ernie_gram/test_modeling.py](tests/transformers/ernie_gram/test_modeling.py)
- [tests/transformers/ernie_gram/test_tokenizer.py](tests/transformers/ernie_gram/test_tokenizer.py)
- [tests/transformers/ernie_m/test_modeling.py](tests/transformers/ernie_m/test_modeling.py)
- [tests/transformers/glm/test_modeling.py](tests/transformers/glm/test_modeling.py)
- [tests/transformers/mbart/test_tokenizer.py](tests/transformers/mbart/test_tokenizer.py)
- [tests/transformers/mbart50/test_tokenizer.py](tests/transformers/mbart50/test_tokenizer.py)
- [tests/transformers/opt/test_modeling.py](tests/transformers/opt/test_modeling.py)
- [tests/transformers/roformer/test_modeling.py](tests/transformers/roformer/test_modeling.py)
- [tests/transformers/roformer/test_tokenizer.py](tests/transformers/roformer/test_tokenizer.py)
- [tests/transformers/skep/test_modeling.py](tests/transformers/skep/test_modeling.py)
- [tests/transformers/skep/test_tokenizer.py](tests/transformers/skep/test_tokenizer.py)
- [tests/transformers/tinybert/test_modeling.py](tests/transformers/tinybert/test_modeling.py)
- [tests/transformers/unified_transformer/test_tokenizer.py](tests/transformers/unified_transformer/test_tokenizer.py)
- [tests/transformers/xlm/test_modeling.py](tests/transformers/xlm/test_modeling.py)
- [tests/transformers/xlm/test_tokenizer.py](tests/transformers/xlm/test_tokenizer.py)
- [tests/transformers/xlnet/test_modeling.py](tests/transformers/xlnet/test_modeling.py)

</details>



This page documents the various transformer-based models in PaddleNLP beyond the large language models (covered in [Large Language Models](#2.1)) and ERNIE family models (covered in [ERNIE Model Family](#2.2)). These models represent a diverse collection of architectures that cater to specific NLP tasks or implement novel attention mechanisms and positional encoding strategies.

## Model Overview

PaddleNLP implements a wide range of transformer models in addition to LLMs and ERNIE. These include models focused on efficient training, specialized architectures, and models with task-specific designs.

```mermaid
graph TD
    subgraph "Other Transformer Models"
        direction TB
        
        ChatGLM["ChatGLM Family"]
        BLOOM["BLOOM Models"]
        Electra["ELECTRA"]
        Albert["ALBERT"]
        GLM["GLM"]
        OPT["OPT"]
        RoFormer["RoFormer"]
        EGram["ERNIE-Gram"]
        EM["ERNIE-M"]
        SKEP["SKEP"]
        TinyBERT["TinyBERT"]
    end
    
    ChatGLM --> |"variants"| ChatGLM2["ChatGLM v2"]
    ChatGLM --> |"base"| ChatGLMBase["ChatGLM"]
    
    Electra --> |"components"| Generator["Generator"]
    Electra --> |"components"| Discriminator["Discriminator"]
    
    RoFormer --> |"feature"| Rotary["Rotary Position Embeddings"]
    
    Albert --> |"feature"| ParamSharing["Parameter Sharing"]
    Albert --> |"feature"| FactorizedEmbed["Factorized Embeddings"]
    
    SKEP --> |"focus"| SentimentAnalysis["Sentiment Analysis"]
    
    TinyBERT --> |"technique"| KnowledgeDistillation["Knowledge Distillation"]
```

Sources: [paddlenlp/transformers/chatglm/modeling.py](https://github.com/PaddlePaddle/PaddleNLP/blob/develop/paddlenlp/transformers/chatglm/modeling.py), [paddlenlp/transformers/chatglm_v2/modeling.py](https://github.com/PaddlePaddle/PaddleNLP/blob/develop/paddlenlp/transformers/chatglm_v2/modeling.py), [paddlenlp/transformers/bloom/modeling.py](https://github.com/PaddlePaddle/PaddleNLP/blob/develop/paddlenlp/transformers/bloom/modeling.py), [paddlenlp/transformers/electra/modeling.py](https://github.com/PaddlePaddle/PaddleNLP/blob/develop/paddlenlp/transformers/electra/modeling.py), [paddlenlp/transformers/albert/modeling.py](https://github.com/PaddlePaddle/PaddleNLP/blob/develop/paddlenlp/transformers/albert/modeling.py), [paddlenlp/transformers/glm/modeling.py](https://github.com/PaddlePaddle/PaddleNLP/blob/develop/paddlenlp/transformers/glm/modeling.py), [paddlenlp/transformers/opt/modeling.py](https://github.com/PaddlePaddle/PaddleNLP/blob/develop/paddlenlp/transformers/opt/modeling.py), [paddlenlp/transformers/roformer/modeling.py](https://github.com/PaddlePaddle/PaddleNLP/blob/develop/paddlenlp/transformers/roformer/modeling.py)

## Class Hierarchy and Implementation Pattern

All transformer models in PaddleNLP follow a similar implementation pattern. They inherit from `PretrainedModel` and typically include a base model class, along with task-specific variants.

```mermaid
classDiagram
    PretrainedModel <|-- ModelSpecificPretrainedModel
    ModelSpecificPretrainedModel <|-- BaseModel
    BaseModel <|-- ForSequenceClassification
    BaseModel <|-- ForTokenClassification
    BaseModel <|-- ForQuestionAnswering
    BaseModel <|-- ForMultipleChoice
    BaseModel <|-- ForCausalLM

    class PretrainedModel {
        +pretrained_init_configuration
        +pretrained_resource_files_map
        +base_model_prefix
        +from_pretrained()
        +save_pretrained()
    }
    
    class ModelSpecificPretrainedModel {
        +config_class
        +_init_weights()
    }
    
    class BaseModel {
        +embeddings
        +encoder/transformer
        +pooler
        +forward()
    }
    
    class ForSequenceClassification {
        +classifier
        +forward()
    }
    
    class ForTokenClassification {
        +classifier
        +forward()
    }
```

Sources: [paddlenlp/transformers/electra/modeling.py:141-262](https://github.com/PaddlePaddle/PaddleNLP/blob/develop/paddlenlp/transformers/electra/modeling.py), [paddlenlp/transformers/albert/modeling.py:347-412](https://github.com/PaddlePaddle/PaddleNLP/blob/develop/paddlenlp/transformers/albert/modeling.py), [paddlenlp/transformers/chatglm/modeling.py:612-682](https://github.com/PaddlePaddle/PaddleNLP/blob/develop/paddlenlp/transformers/chatglm/modeling.py)

## ChatGLM Models

ChatGLM is a General Language Model designed for conversational AI applications. PaddleNLP implements both ChatGLM and its successor ChatGLM v2.

### Architecture

```mermaid
graph TD
    subgraph "ChatGLM Model Architecture"
        direction TB
        Input[/"Input Tokens"/]
        Embeddings["ChatGLMEmbeddings"]
        Blocks["ChatGLMBlock × N"]
        FinalLayerNorm["Final LayerNorm"]
        Output[/"Hidden States"/]
        LMHead["ChatGLMHead"]
        Prediction[/"Token Predictions"/]
        
        subgraph "ChatGLMBlock"
            LayerNorm1["LayerNorm"]
            Attention["ChatGLMAttention"]
            LayerNorm2["LayerNorm"]
            MLP["ChatGLMMLP"]
        end
        
        subgraph "ChatGLMAttention"
            QKV["query_key_value"]
            CoreAttn["Core Attention"]
            Dense["dense"]
        end
        
        Input --> Embeddings
        Embeddings --> Blocks
        Blocks --> FinalLayerNorm
        FinalLayerNorm --> Output
        Output --> LMHead
        LMHead --> Prediction
        
        LayerNorm1 --> Attention
        Attention --> |"+ residual"| LayerNorm2
        LayerNorm2 --> MLP
        MLP --> |"+ residual"| Blocks
    end
```

Key features of ChatGLM:
- Uses rotary position embeddings for better handling of positional information
- Implements multi-query attention for efficient inference
- Includes flash attention support for faster computation
- Provides tensor parallelism for distributed training

The model is implemented with the following key classes:
- `ChatGLMModel`: The base model that outputs hidden states
- `ChatGLMForCausalLM`: Adds a language modeling head on top of the base model
- `ChatGLMAttention`: Implements the attention mechanism with support for caching
- `ChatGLMMLP`: Implements the feed-forward network in each block

Sources: [paddlenlp/transformers/chatglm/modeling.py:42-802](https://github.com/PaddlePaddle/PaddleNLP/blob/develop/paddlenlp/transformers/chatglm/modeling.py), [paddlenlp/transformers/chatglm_v2/modeling.py:56-475](https://github.com/PaddlePaddle/PaddleNLP/blob/develop/paddlenlp/transformers/chatglm_v2/modeling.py)

## BLOOM Models

BLOOM is a large language model developed by HuggingFace. PaddleNLP's implementation provides the model architecture and utilities for generation.

### Architecture

```mermaid
graph TD
    subgraph "BLOOM Model Architecture"
        direction TB
        Input[/"Input Tokens"/]
        WordEmbeddings["word_embeddings"]
        Blocks["BloomBlock × N"]
        LNFinal["ln_f (Final LayerNorm)"]
        Output[/"Hidden States"/]
        LMHead["lm_head"]
        Prediction[/"Token Predictions"/]
        
        subgraph "BloomBlock"
            InputLN["input_layernorm"]
            SelfAttn["self_attention"]
            PostAttnLN["post_attention_layernorm"]
            MLP["mlp"]
        end
        
        subgraph "BloomAttention"
            QKV["query_key_value"]
            Attention["Core Attention with Alibi"]
            Dense["dense"]
        end
        
        Input --> WordEmbeddings
        WordEmbeddings --> Blocks
        Blocks --> LNFinal
        LNFinal --> Output
        Output --> LMHead
        LMHead --> Prediction
        
        InputLN --> SelfAttn
        SelfAttn --> |"+ residual"| PostAttnLN
        PostAttnLN --> MLP
        MLP --> |"+ residual"| Blocks
    end
```

Key features of BLOOM:
- ALiBi (Attention with Linear Biases) for handling longer sequences
- Uses a modified GeLU activation function
- Supports tensor parallelism for distributed training
- Provides flash attention support

The model is implemented with the following key classes:
- `BloomModel`: The base model that processes input tokens and outputs hidden states
- `BloomForCausalLM`: Adds a language modeling head on top of the base model
- `BloomAttention`: Implements the attention mechanism with ALiBi
- `BloomMLP`: Implements the feed-forward network in each block

Sources: [paddlenlp/transformers/bloom/modeling.py:50-800](https://github.com/PaddlePaddle/PaddleNLP/blob/develop/paddlenlp/transformers/bloom/modeling.py)

## ELECTRA Models

ELECTRA (Efficiently Learning an Encoder that Classifies Token Replacements Accurately) is a pre-training approach that trains two transformer models: a generator and a discriminator. The generator replaces tokens with alternatives, and the discriminator predicts which tokens were replaced.

### Architecture

```mermaid
graph TD
    subgraph "ELECTRA Architecture"
        direction TB
        
        subgraph "Generator"
            GInput[/"Input Tokens"/]
            GEmbeddings["ElectraEmbeddings"]
            GEncoder["TransformerEncoder"]
            GPredictions["ElectraGeneratorPredictions"]
            GLMHead["generator_lm_head"]
            GOutput[/"Replaced Tokens"/]
        end
        
        subgraph "Discriminator"
            DInput[/"Input with Replacements"/]
            DEmbeddings["ElectraEmbeddings"]
            DEncoder["TransformerEncoder"]
            DPredictions["ElectraDiscriminatorPredictions"]
            DOutput[/"Replacement Predictions"/]
        end
        
        GInput --> GEmbeddings
        GEmbeddings --> GEncoder
        GEncoder --> GPredictions
        GPredictions --> GLMHead
        GLMHead --> GOutput
        
        GOutput --> DInput
        DInput --> DEmbeddings
        DEmbeddings --> DEncoder
        DEncoder --> DPredictions
        DPredictions --> DOutput
    end
```

Key components of ELECTRA:
- `ElectraModel`: The base model containing the embeddings and encoder
- `ElectraGenerator`: Model that generates plausible alternatives for selected tokens
- `ElectraDiscriminator`: Model that detects which tokens were replaced by the generator
- `ElectraForPretraining`: Combines generator and discriminator for pre-training
- Task-specific models for sequence classification, token classification, etc.

ELECTRA is more efficient during pre-training than masked language models like BERT and achieves better performance with fewer compute resources.

Sources: [paddlenlp/transformers/electra/modeling.py:63-483](https://github.com/PaddlePaddle/PaddleNLP/blob/develop/paddlenlp/transformers/electra/modeling.py)

## ALBERT Models

ALBERT (A Lite BERT) is a memory-efficient version of BERT that incorporates parameter reduction techniques while maintaining performance.

### Architecture

```mermaid
graph TD
    subgraph "ALBERT Model Architecture"
        direction TB
        Input[/"Input Tokens"/]
        Embeddings["AlbertEmbeddings"]
        EmbeddingProject["embedding_hidden_mapping_in"]
        TransformerEncoder["AlbertTransformer"]
        Pooler["AlbertPooler"]
        Output[/"Hidden States & Pooled Output"/]
        
        subgraph "AlbertTransformer"
            LayerGroups["Albert Layer Groups"]
        end
        
        subgraph "AlbertLayerGroup"
            SharedLayers["Albert Layers (Shared)"]
        end
        
        Input --> Embeddings
        Embeddings --> EmbeddingProject
        EmbeddingProject --> TransformerEncoder
        TransformerEncoder --> Output
        Output --> Pooler
        
        LayerGroups --> SharedLayers
    end
```

Key features of ALBERT:
1. **Factorized Embedding Parameterization**: Separates the size of the hidden layers from the size of vocabulary embeddings
2. **Cross-layer Parameter Sharing**: Shares parameters across layers to reduce model size
3. **Sentence Ordering Prediction (SOP)**: A self-supervised loss that focuses on modeling inter-sentence coherence

The model is implemented with the following key classes:
- `AlbertModel`: The base model implementing the ALBERT architecture
- `AlbertEmbeddings`: Handles input embeddings with factorized embedding parameterization
- `AlbertTransformer`: Implements the transformer encoder with parameter sharing
- Task-specific variants for classification, token classification, question answering, etc.

Sources: [paddlenlp/transformers/albert/modeling.py:94-544](https://github.com/PaddlePaddle/PaddleNLP/blob/develop/paddlenlp/transformers/albert/modeling.py)

## GLM Models

GLM (General Language Model) is a versatile language model that can handle various NLP tasks with a unified framework.

Key features:
- Supports both understanding and generation tasks
- Uses a 2D positional encoding scheme
- Implements block position embeddings for better positioning

The model is structured around these core components:
- `GLMModel`: The base model for token processing
- `GLMForConditionalGeneration`: Extension for generation tasks
- `GLMAttention`: Implementation of self-attention with masking
- `GLMBlock`: Building block containing attention and MLP layers

Sources: [paddlenlp/transformers/glm/modeling.py:53-426](https://github.com/PaddlePaddle/PaddleNLP/blob/develop/paddlenlp/transformers/glm/modeling.py)

## OPT Models

OPT (Open Pre-trained Transformer) models are a series of open-source large language models trained by Meta AI.

Key components:
- `OPTModel`: The base architecture implementing the OPT model
- `OPTForCausalLM`: Extension for causal language modeling
- `OPTForConditionalGeneration`: Variant for conditional generation tasks
- `MultiHeadAttention`: Implementation of multi-head attention with caching

Features:
- Uses a decoder-only transformer architecture
- Supports various model sizes from 125M to 175B parameters
- Includes tensor parallelism for distributed training

Sources: [paddlenlp/transformers/opt/modeling.py:46-283](https://github.com/PaddlePaddle/PaddleNLP/blob/develop/paddlenlp/transformers/opt/modeling.py)

## RoFormer Models

RoFormer introduces rotary position embeddings (RoPE) as an alternative to absolute or relative position embeddings.

### Architecture

```mermaid
graph TD
    subgraph "RoFormer Model Architecture"
        direction TB
        Input[/"Input Tokens"/]
        Embeddings["RoFormerEmbeddings"]
        Encoder["TransformerEncoderWithRotary"]
        Pooler["RoFormerPooler"]
        Output[/"Hidden States & Pooled Output"/]
        
        subgraph "TransformerEncoderWithRotary"
            EncoderLayers["TransformerEncoderLayerWithRotary × N"]
        end
        
        subgraph "TransformerEncoderLayerWithRotary"
            SelfAttention["MultiHeadAttentionWithRotary"]
            FeedForward["Feed Forward Network"]
        end
        
        subgraph "MultiHeadAttentionWithRotary"
            RotaryPosEmb["RotaryPositionEmbedding"]
            Attention["Attention Computation"]
        end
        
        Input --> Embeddings
        Embeddings --> Encoder
        Encoder --> Output
        Output --> Pooler
        
        EncoderLayers --> SelfAttention
        SelfAttention --> FeedForward
        
        RotaryPosEmb --> Attention
    end
```

Key features of RoFormer:
- **Rotary Position Embedding (RoPE)**: Encodes absolute positions through a rotation matrix, enabling better relative position modeling
- Avoids position embedding matrix normalization, reducing information loss
- Provides better extrapolation to longer sequences than trained on

The model is implemented with these key classes:
- `RoFormerModel`: The base model with token processing capabilities
- `RotaryPositionEmbedding`: Implements the rotary position encoding
- `MultiHeadAttentionWithRotary`: Attention mechanism with RoPE integration
- `TransformerEncoderLayerWithRotary`: Encoder layer with rotary embeddings
- Task-specific variants for classification, question answering, etc.

Sources: [paddlenlp/transformers/roformer/modeling.py:54-110](https://github.com/PaddlePaddle/PaddleNLP/blob/develop/paddlenlp/transformers/roformer/modeling.py)

## ERNIE-Gram Models

ERNIE-Gram enhances the original ERNIE by incorporating n-gram representation in the pre-training stage.

Key features:
- Leverages n-gram information to capture word-level and phrase-level semantics
- Uses explicit n-gram representations rather than implicit modeling
- Effective for Chinese text understanding tasks

The model consists of:
- `ErnieGramModel`: Base model implementing the ERNIE-Gram architecture
- `ErnieGramEmbeddings`: Token embeddings with positional and token type information
- Task-specific variants for classification, token classification, etc.

Sources: [paddlenlp/transformers/ernie_gram/modeling.py:45-147](https://github.com/PaddlePaddle/PaddleNLP/blob/develop/paddlenlp/transformers/ernie_gram/modeling.py)

## ERNIE-M Models

ERNIE-M is a cross-lingual model designed for multilingual NLP tasks.

Key features:
- Trained on multilingual corpora with cross-lingual alignments
- Supports cross-lingual transfer learning
- Effective for machine translation and cross-lingual classification

The model includes:
- `ErnieMModel`: Base model for multilingual representations
- `ErnieMEmbeddings`: Token and position embeddings adapted for multilingual input
- Task-specific extensions for various downstream applications

Sources: [paddlenlp/transformers/ernie_m/modeling.py:49-187](https://github.com/PaddlePaddle/PaddleNLP/blob/develop/paddlenlp/transformers/ernie_m/modeling.py)

## SKEP Models

SKEP (Sentiment Knowledge Enhanced Pre-training) is specialized for sentiment analysis and opinion mining.

Key features:
- Incorporates sentiment knowledge during pre-training
- Designed specifically for sentiment analysis tasks
- Supports token-level and sentence-level sentiment prediction

The model consists of:
- `SkepModel`: The base model implementing the SKEP architecture
- `SkepEmbeddings`: Token embeddings with positional and token type information
- `SkepCrfForTokenClassification`: Extension with CRF layer for token classification
- Task-specific variants for sequence classification and token classification

Sources: [paddlenlp/transformers/skep/modeling.py:52-129](https://github.com/PaddlePaddle/PaddleNLP/blob/develop/paddlenlp/transformers/skep/modeling.py)

## TinyBERT Models

TinyBERT implements knowledge distillation for BERT model compression.

Key features:
- Reduces model size while preserving performance
- Uses a teacher-student framework for knowledge transfer
- Distills knowledge at embedding, attention, and hidden states levels

The model includes:
- `TinyBertModel`: The student model with smaller architecture
- Task-specific variants for sequence classification, multiple choice, etc.

Sources: [paddlenlp/transformers/tinybert/modeling.py:48-82](https://github.com/PaddlePaddle/PaddleNLP/blob/develop/paddlenlp/transformers/tinybert/modeling.py)

## Common Usage Pattern

All models follow a similar usage pattern, leveraging the `from_pretrained` method for loading pre-trained weights:

```python
from paddlenlp.transformers import ModelClass, TokenizerClass

# Load pre-trained model and tokenizer
model = ModelClass.from_pretrained('model-name')
tokenizer = TokenizerClass.from_pretrained('model-name')

# Tokenize input
inputs = tokenizer("Example text", return_tensors="pd")

# Forward pass
outputs = model(**inputs)

# Get predictions
predictions = outputs[0]
```

These models can be adapted for downstream tasks through fine-tuning or by using the task-specific variants directly.

## Model Selection Guide

When choosing from these transformer models, consider the following factors:

| Model | Key Strength | Best For | Size |
|-------|--------------|----------|------|
| ChatGLM | Conversational AI | Dialogue systems, chatbots | Medium-Large |
| BLOOM | Multilingual capability | Multilingual applications | Large |
| ELECTRA | Efficient pre-training | Token-level tasks | Small-Medium |
| ALBERT | Memory efficiency | Resource-constrained environments | Small |
| GLM | Versatility | Both understanding and generation | Medium-Large |
| OPT | Open-source alternative to GPT | Text generation | Medium-Large |
| RoFormer | Position modeling | Long sequences | Small-Medium |
| ERNIE-Gram | N-gram modeling | Chinese text understanding | Medium |
| ERNIE-M | Multilingual support | Cross-lingual tasks | Medium |
| SKEP | Sentiment analysis | Opinion mining | Small-Medium |
| TinyBERT | Model compression | Edge devices | Very Small |

## Integration with Training System

These models can be seamlessly integrated with PaddleNLP's training system:

```mermaid
graph TD
    subgraph "Model Integration with Training"
        Model["Transformer Model"]
        Trainer["PaddleNLP Trainer"]
        PEFT["PEFT Methods"]
        DataLoader["Dataset Loader"]
        Optimizer["Optimizer"]
        
        DataLoader --> Trainer
        Model --> Trainer
        PEFT --> |"Optional"| Model
        Optimizer --> Trainer
        
        Trainer --> TrainedModel["Fine-tuned Model"]
    end
```

Models can be fine-tuned using the standard training pipeline or with Parameter-Efficient Fine-Tuning (PEFT) techniques like LoRA, which are particularly useful for adapting large models efficiently.

Sources: [paddlenlp/transformers/electra/modeling.py:486-551](https://github.com/PaddlePaddle/PaddleNLP/blob/develop/paddlenlp/transformers/electra/modeling.py), [paddlenlp/transformers/chatglm/modeling.py:802-875](https://github.com/PaddlePaddle/PaddleNLP/blob/develop/paddlenlp/transformers/chatglm/modeling.py)

---

# Page: Training System

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llm/auto_parallel/gpt-3/run_pretrain_auto.py](llm/auto_parallel/gpt-3/run_pretrain_auto.py)
- [llm/auto_parallel/llama/run_pretrain_auto.py](llm/auto_parallel/llama/run_pretrain_auto.py)
- [llm/docs/unified_checkpoint.md](llm/docs/unified_checkpoint.md)
- [paddlenlp/trainer/auto_trainer.py](paddlenlp/trainer/auto_trainer.py)
- [paddlenlp/trainer/auto_training_args.py](paddlenlp/trainer/auto_training_args.py)
- [paddlenlp/trainer/trainer.py](paddlenlp/trainer/trainer.py)
- [paddlenlp/trainer/trainer_callback.py](paddlenlp/trainer/trainer_callback.py)
- [paddlenlp/trainer/trainer_utils.py](paddlenlp/trainer/trainer_utils.py)
- [paddlenlp/trainer/training_args.py](paddlenlp/trainer/training_args.py)
- [paddlenlp/trainer/utils/ckpt_converter.py](paddlenlp/trainer/utils/ckpt_converter.py)
- [paddlenlp/trainer/utils/helper.py](paddlenlp/trainer/utils/helper.py)
- [paddlenlp/trainer/utils/reshard/__init__.py](paddlenlp/trainer/utils/reshard/__init__.py)
- [paddlenlp/trainer/utils/reshard/common.py](paddlenlp/trainer/utils/reshard/common.py)
- [paddlenlp/trainer/utils/reshard/pp_reshard.py](paddlenlp/trainer/utils/reshard/pp_reshard.py)
- [paddlenlp/trainer/utils/reshard/sharding_v1.py](paddlenlp/trainer/utils/reshard/sharding_v1.py)
- [paddlenlp/trainer/utils/reshard/sharding_v2.py](paddlenlp/trainer/utils/reshard/sharding_v2.py)
- [paddlenlp/trainer/utils/sharding_io.py](paddlenlp/trainer/utils/sharding_io.py)
- [paddlenlp/trainer/utils/zero_cost_checkpoint.py](paddlenlp/trainer/utils/zero_cost_checkpoint.py)
- [paddlenlp/transformers/llama/modeling_auto.py](paddlenlp/transformers/llama/modeling_auto.py)
- [paddlenlp/trl/dpo_auto_trainer.py](paddlenlp/trl/dpo_auto_trainer.py)
- [paddlenlp/trl/sft_auto_trainer.py](paddlenlp/trl/sft_auto_trainer.py)
- [paddlenlp/utils/fault_tolerance.py](paddlenlp/utils/fault_tolerance.py)
- [scripts/distribute/ci_case_auto.sh](scripts/distribute/ci_case_auto.sh)
- [scripts/distribute/ci_case_dy.sh](scripts/distribute/ci_case_dy.sh)
- [scripts/distribute/run_ci.sh](scripts/distribute/run_ci.sh)
- [scripts/regression/README.md](scripts/regression/README.md)
- [scripts/regression/build.sh](scripts/regression/build.sh)
- [scripts/regression/ci_case.sh](scripts/regression/ci_case.sh)
- [scripts/regression/ci_normal_case.py](scripts/regression/ci_normal_case.py)
- [scripts/regression/gen_allure_report.py](scripts/regression/gen_allure_report.py)
- [scripts/regression/get_model_list.py](scripts/regression/get_model_list.py)
- [scripts/regression/requirements_ci.txt](scripts/regression/requirements_ci.txt)
- [scripts/regression/run_ci.sh](scripts/regression/run_ci.sh)
- [scripts/regression/run_refactor_training_loop.sh](scripts/regression/run_refactor_training_loop.sh)
- [scripts/regression/run_release.sh](scripts/regression/run_release.sh)
- [scripts/regression/test_taskflow.py](scripts/regression/test_taskflow.py)
- [scripts/unit_test/ci_unit.sh](scripts/unit_test/ci_unit.sh)
- [tests/testing_utils.py](tests/testing_utils.py)
- [tests/trainer/test_auto_argparser.py](tests/trainer/test_auto_argparser.py)
- [tests/trainer/test_lora_unified_checkpoint.py](tests/trainer/test_lora_unified_checkpoint.py)
- [tests/trainer/test_unified_checkpoint.py](tests/trainer/test_unified_checkpoint.py)

</details>



The PaddleNLP Training System provides a comprehensive framework for training and fine-tuning language models. It supports various training scenarios from single-device training to complex distributed training with multiple parallelism strategies. The system is designed to be flexible, efficient, and easy to use while enabling advanced features for large-scale model training.

This document focuses on the training infrastructure itself. For specifics about Parameter-Efficient Fine-Tuning (PEFT) methods, see [PEFT](#3.2). For details about distributed training strategies, see [Distributed Training](#3.1).

## 1. Training System Overview

The PaddleNLP Training System is built around the `Trainer` class and its variants, providing a high-level API for training models with minimal code. The system handles the training loop, evaluation, inference, checkpointing, and many other aspects of the machine learning workflow.

```mermaid
flowchart TD
    subgraph "Training System Components"
        Trainer["Trainer Class"]
        AutoTrainer["AutoTrainer Class"]
        Args["TrainingArguments"]
        AutoArgs["AutoTrainingArguments"]
        Callbacks["Callback System"]
        Utils["Utility Functions"]
        Checkpoint["Checkpoint Management"]
    end

    User["User Code"] --> Trainer
    User --> AutoTrainer
    
    Trainer --> Args
    Trainer --> Callbacks
    Trainer --> Utils
    Trainer --> Checkpoint
    
    AutoTrainer --> AutoArgs
    AutoTrainer --> Trainer
    AutoTrainer --> Utils
    AutoTrainer --> Checkpoint
```

Sources: [paddlenlp/trainer/trainer.py](paddlenlp/trainer/trainer.py), [paddlenlp/trainer/auto_trainer.py](paddlenlp/trainer/auto_trainer.py), [paddlenlp/trainer/training_args.py](paddlenlp/trainer/training_args.py), [paddlenlp/trainer/auto_training_args.py](paddlenlp/trainer/auto_training_args.py)

### 1.1 Key Features

- **Unified API**: Consistent interface for various training scenarios
- **Distributed Training**: Support for data parallelism, tensor parallelism, pipeline parallelism, and sharding
- **Mixed Precision**: FP16 and BF16 support for memory-efficient training
- **Optimization Techniques**: Gradient accumulation, gradient clipping, recompute (gradient checkpointing)
- **Checkpoint Management**: Saving and loading model states, optimizer states, and training states
- **Customizable**: Extensible through the callback system
- **Auto Parallelism**: Automatic parallelization of models with minimal code changes (via `AutoTrainer`)

## 2. Core Training Components

### 2.1 The Trainer Class

The `Trainer` class is the central component of the training system, orchestrating the entire training process. It handles data loading, forward and backward passes, optimization, evaluation, and checkpointing.

```mermaid
classDiagram
    class Trainer {
        +model
        +args: TrainingArguments
        +data_collator
        +train_dataset
        +eval_dataset
        +tokenizer
        +optimizer
        +lr_scheduler
        +callbacks
        
        +train()
        +evaluate()
        +predict()
        +save_model()
        +_wrap_model()
        +_prepare_inputs()
        +create_optimizer_and_scheduler()
    }
    
    Trainer -- TrainingArguments
    Trainer -- CallbackHandler
    Trainer -- PretrainedModel
    Trainer -- Dataset
```

Sources: [paddlenlp/trainer/trainer.py:224-276](paddlenlp/trainer/trainer.py:224-276)

#### 2.1.1 Initialization

The `Trainer` is initialized with several components:

```python
trainer = Trainer(
    model=model,                     # The model to train
    args=training_args,              # Training arguments
    data_collator=data_collator,     # Function to create batches
    train_dataset=train_dataset,     # Training dataset
    eval_dataset=eval_dataset,       # Evaluation dataset
    tokenizer=tokenizer,             # Tokenizer
    compute_metrics=compute_metrics  # Function to compute metrics
)
```

Sources: [paddlenlp/trainer/trainer.py:283-296](paddlenlp/trainer/trainer.py:283-296)

#### 2.1.2 Training Loop

The `train()` method manages the training loop, handling:

- Dataset preparation and loading
- Forward and backward passes
- Optimization steps
- Checkpointing
- Logging and metric computation
- Callbacks at various stages

```mermaid
flowchart TD
    Start["Start Training"] --> PrepareData["Prepare Datasets"]
    PrepareData --> WrapModel["Wrap Model (for distributed training)"]
    WrapModel --> CreateOptim["Create Optimizer & Scheduler"]
    CreateOptim --> TrainLoop["Training Loop"]
    
    subgraph "Training Loop"
        GetBatch["Get Batch"] --> PrepareInputs["Prepare Inputs"]
        PrepareInputs --> ForwardPass["Forward Pass"]
        ForwardPass --> ComputeLoss["Compute Loss"]
        ComputeLoss --> BackwardPass["Backward Pass"]
        BackwardPass --> UpdateParams["Update Parameters"]
        UpdateParams --> LogMetrics["Log Metrics"]
        LogMetrics --> CheckSaveEval["Checkpoint/Evaluation?"]
        CheckSaveEval -- "Yes" --> SaveEval["Save/Evaluate"]
        CheckSaveEval -- "No" --> GetBatch
    end
    
    TrainLoop --> FinishTraining["Finish Training"]
```

Sources: [paddlenlp/trainer/trainer.py:813-1058](paddlenlp/trainer/trainer.py:813-1058)

### 2.2 The AutoTrainer Class

The `AutoTrainer` extends the `Trainer` class with automatic parallelism capabilities, leveraging Paddle's distributed APIs for efficient multi-device training.

```mermaid
classDiagram
    class Trainer {
        +train()
        +evaluate()
        +predict()
    }
    
    class AutoTrainer {
        +parallel_model()
        +_wrap_for_dist_loader()
        +_wrap_for_auto()
    }
    
    Trainer <|-- AutoTrainer
```

Sources: [paddlenlp/trainer/auto_trainer.py:68-140](paddlenlp/trainer/auto_trainer.py:68-140)

The `AutoTrainer` provides methods to:

- Automatically parallelize models (`parallel_model()`)
- Wrap dataloaders for distributed training (`_wrap_for_dist_loader()`)
- Configure models and optimizers for automatic parallelism (`_wrap_for_auto()`)

### 2.3 Configuration with TrainingArguments

Training behavior is configured through the `TrainingArguments` class, which provides a comprehensive set of parameters for controlling the training process.

```mermaid
classDiagram
    class TrainingArguments {
        +output_dir: str
        +per_device_train_batch_size: int
        +per_device_eval_batch_size: int
        +gradient_accumulation_steps: int
        +learning_rate: float
        +num_train_epochs: float
        +max_steps: int
        +warmup_steps: int
        +weight_decay: float
        +logging_steps: int
        +save_steps: int
        +eval_steps: int
        +fp16: bool
        +bf16: bool
        +recompute: bool
        +sharding: str
        +tensor_parallel_degree: int
        +pipeline_parallel_degree: int
    }
    
    class AutoTrainingArguments {
        +use_intermediate_api: bool
        +fused_linear: bool
        +fused_linear_param_grad_add: bool
    }
    
    TrainingArguments <|-- AutoTrainingArguments
```

Sources: [paddlenlp/trainer/training_args.py:76-406](paddlenlp/trainer/training_args.py:76-406), [paddlenlp/trainer/auto_training_args.py:24-54](paddlenlp/trainer/auto_training_args.py:24-54)

Some key configuration parameters include:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| output_dir | Directory for outputs | Required |
| per_device_train_batch_size | Batch size per device for training | 8 |
| learning_rate | Learning rate | 5e-5 |
| num_train_epochs | Number of training epochs | 1.0 |
| max_steps | Max number of training steps (overrides epochs) | -1 |
| fp16 | Enable mixed precision training (FP16) | False |
| bf16 | Enable mixed precision training (BF16) | False |
| recompute | Enable gradient checkpointing | False |
| tensor_parallel_degree | Number of devices for tensor parallelism | -1 |
| pipeline_parallel_degree | Number of devices for pipeline parallelism | -1 |
| sharding | Sharding strategy | "" |

Sources: [paddlenlp/trainer/training_args.py:407-595](paddlenlp/trainer/training_args.py:407-595)

### 2.4 Callback System

The `Trainer` uses a callback system to allow customization of the training process at various points, such as at the start/end of training, epochs, or steps.

```mermaid
classDiagram
    class TrainerCallback {
        +on_init_end()
        +on_train_begin()
        +on_train_end()
        +on_epoch_begin()
        +on_epoch_end()
        +on_step_begin()
        +on_step_end()
        +on_evaluate()
        +on_predict()
        +on_save()
        +on_log()
    }
    
    class CallbackHandler {
        +callbacks: List[TrainerCallback]
        +handle_event()
    }
    
    class DefaultFlowCallback {
    }
    
    class ProgressCallback {
    }
    
    class PrinterCallback {
    }
    
    class EarlyStoppingCallback {
        +patience: int
        +threshold: float
    }
    
    TrainerCallback <|-- DefaultFlowCallback
    TrainerCallback <|-- ProgressCallback
    TrainerCallback <|-- PrinterCallback
    TrainerCallback <|-- EarlyStoppingCallback
    
    CallbackHandler -- TrainerCallback
```

Sources: [paddlenlp/trainer/trainer_callback.py:44-443](paddlenlp/trainer/trainer_callback.py:44-443)

## 3. Distributed Training

PaddleNLP's training system supports various parallelism strategies for distributed training, enabling efficient training of large models across multiple devices.

```mermaid
flowchart TD
    subgraph "Parallelism Strategies"
        DP["Data Parallelism (DP)"]
        TP["Tensor Parallelism (TP)"]
        PP["Pipeline Parallelism (PP)"]
        SP["Sequence Parallelism (SP)"]
        CP["Context Parallelism (CP)"]
        Sharding["Sharding"]
    end
    
    subgraph "Hybrid Parallelism Combinations"
        DP_TP["DP + TP"]
        DP_PP["DP + PP"]
        TP_PP["TP + PP"]
        DP_TP_PP["DP + TP + PP"]
        DP_TP_PP_Sharding["DP + TP + PP + Sharding"]
    end
    
    DP --> DP_TP
    DP --> DP_PP
    DP --> DP_TP_PP
    DP --> DP_TP_PP_Sharding
    
    TP --> DP_TP
    TP --> TP_PP
    TP --> DP_TP_PP
    TP --> DP_TP_PP_Sharding
    
    PP --> DP_PP
    PP --> TP_PP
    PP --> DP_TP_PP
    PP --> DP_TP_PP_Sharding
    
    Sharding --> DP_TP_PP_Sharding
```

Sources: [paddlenlp/trainer/training_args.py:225-300](paddlenlp/trainer/training_args.py:225-300)

### 3.1 Parallelism Types

| Parallelism Type | Description | Configuration |
|------------------|-------------|---------------|
| Data Parallelism (DP) | Replicates the model across devices and each process handles a subset of the data | Default when distributed training is enabled |
| Tensor Parallelism (TP) | Splits individual layers across devices | `tensor_parallel_degree` > 1 |
| Pipeline Parallelism (PP) | Splits the model's layers across devices | `pipeline_parallel_degree` > 1 |
| Sequence Parallelism (SP) | Splits sequences across devices | `sequence_parallel` = True |
| Context Parallelism (CP) | Segments data in the sequence dimension | `context_parallel_degree` > 1 |
| Sharding | Optimizer state/gradients/parameters partitioning | `sharding` = "stage1", "stage2", "stage3" |

Sources: [paddlenlp/trainer/training_args.py:230-257](paddlenlp/trainer/training_args.py:230-257)

### 3.2 Auto Parallel Configuration

For automatic parallelism, the training system leverages Paddle's auto parallel APIs through the `AutoTrainer` class:

```python
# Initialize the model
model = LlamaForCausalLM3DAuto(config)

# Parallelize the model
model, auto_dist_config = AutoTrainer.parallel_model(model, training_args)

# Create the trainer
trainer = AutoTrainer(
    model=model,
    args=training_args,
    auto_dist_config=auto_dist_config,
    train_dataset=train_dataset,
    ...
)
```

Sources: [llm/auto_parallel/llama/run_pretrain_auto.py:104-121](llm/auto_parallel/llama/run_pretrain_auto.py:104-121)

## 4. Optimization Techniques

The training system offers multiple optimization techniques to improve training speed, memory efficiency, and model performance.

### 4.1 Mixed Precision Training

Mixed precision training reduces memory usage and increases computation speed by using lower precision formats (FP16 or BF16) for certain operations while maintaining model accuracy.

```mermaid
flowchart TD
    subgraph "Mixed Precision Training"
        FP["Full Precision (FP32)"] --> MP["Mixed Precision"]
        MP --> FP16["FP16 Format"]
        MP --> BF16["BF16 Format"]
        MP --> OptLevels["Optimization Levels"]
        OptLevels --> O1["O1: Some Ops in Lower Precision"]
        OptLevels --> O2["O2: Almost All Ops in Lower Precision"]
    end
```

Configuration:
```python
training_args = TrainingArguments(
    fp16=True,              # Enable FP16 mixed precision
    # bf16=True,            # Or enable BF16 mixed precision
    fp16_opt_level="O2",    # Optimization level
    scale_loss=1024,        # Initial scale for loss
    amp_master_grad=True,   # Use FP32 for weight gradients
)
```

Sources: [paddlenlp/trainer/trainer.py:510-552](paddlenlp/trainer/trainer.py:510-552)

### 4.2 Gradient Accumulation

Gradient accumulation allows training with larger effective batch sizes by accumulating gradients over multiple forward and backward passes before updating the model parameters.

```mermaid
flowchart LR
    subgraph "Gradient Accumulation"
        Batch1["Batch 1"] --> FwdBwd1["Forward/Backward"]
        FwdBwd1 --> Accum1["Accumulate Gradients"]
        Batch2["Batch 2"] --> FwdBwd2["Forward/Backward"]
        FwdBwd2 --> Accum2["Accumulate Gradients"]
        Batch3["Batch N"] --> FwdBwd3["Forward/Backward"]
        FwdBwd3 --> Accum3["Accumulate Gradients"]
        Accum1 --> Update["Update Parameters"]
        Accum2 --> Update
        Accum3 --> Update
    end
```

Configuration:
```python
training_args = TrainingArguments(
    per_device_train_batch_size=4,    # Actual batch size per device
    gradient_accumulation_steps=4,    # Number of steps to accumulate
    # Effective batch size = per_device_train_batch_size * gradient_accumulation_steps * num_devices
)
```

Sources: [paddlenlp/trainer/trainer.py:438-445](paddlenlp/trainer/trainer.py:438-445)

### 4.3 Recompute (Gradient Checkpointing)

Recompute (also known as gradient checkpointing) reduces memory usage by discarding intermediate activations during the forward pass and recomputing them during the backward pass.

```mermaid
flowchart TD
    subgraph "Without Recompute"
        FwdNormal["Forward Pass"] --> StoreAll["Store All Activations"]
        StoreAll --> BwdNormal["Backward Pass"]
    end
    
    subgraph "With Recompute"
        FwdRecomp["Forward Pass"] --> StoreCheckpoints["Store Only Checkpoints"]
        StoreCheckpoints --> BwdRecomp["Backward Pass with Recomputation"]
        BwdRecomp --> Recompute["Recompute Activations as Needed"]
    end
```

Configuration:
```python
training_args = TrainingArguments(
    recompute=True,                   # Enable recompute
    recompute_granularity="full",     # Granularity of recomputation
)
```

Sources: [paddlenlp/trainer/training_args.py:302-313](paddlenlp/trainer/training_args.py:302-313), [paddlenlp/trainer/trainer.py:480-488](paddlenlp/trainer/trainer.py:480-488)

### 4.4 Flash Attention and Fused Operations

The training system supports various fused operations to improve computational efficiency, such as Flash Attention, fused RMS norm, and fused linear operations.

```mermaid
flowchart TD
    subgraph "Fusion Optimizations"
        FA["Flash Attention"] --> ImprovedAttention["Improved Attention Computation"]
        FRN["Fused RMS Norm"] --> ImprovedNorm["Improved Normalization"]
        FLP["Fused Linear Projection"] --> ImprovedLinear["Improved Linear Computation"]
    end
```

Configuration in model-specific code:
```python
config = LlamaConfig.from_pretrained(
    model_name_or_path,
    use_flash_attention=True,
    use_fused_rope=True,
    use_fused_rms_norm=True,
)
```

Sources: [paddlenlp/transformers/llama/modeling_auto.py:131-153](paddlenlp/transformers/llama/modeling_auto.py:131-153)

## 5. Checkpoint Management

The training system provides robust checkpoint management for saving and loading model states, optimizer states, and training progress.

### 5.1 Standard Checkpointing

Standard checkpointing saves model weights, optimizer states, training states, and other necessary information for resuming training.

```mermaid
flowchart TD
    subgraph "Standard Checkpoint Components"
        ModelState["Model State"]
        OptimizerState["Optimizer State"]
        TrainerState["Trainer State"]
        ScalerState["AMP Scaler State"]
        LRState["Learning Rate Scheduler State"]
        RNGState["Random Number Generator State"]
    end
    
    ModelState --> Checkpoint["Checkpoint Directory"]
    OptimizerState --> Checkpoint
    TrainerState --> Checkpoint
    ScalerState --> Checkpoint
    LRState --> Checkpoint
    RNGState --> Checkpoint
```

Sources: [paddlenlp/trainer/trainer.py:644-742](paddlenlp/trainer/trainer.py:644-742)

### 5.2 Unified Checkpoint System

For distributed training scenarios, PaddleNLP provides a unified checkpoint system that enables saving and loading checkpoints regardless of the distributed strategy used.

```mermaid
flowchart TD
    subgraph "Unified Checkpoint"
        Models["Model Weights"] --> Unified["Unified Format"]
        Optimizer["Optimizer States"] --> Unified
        Training["Training States"] --> Unified
        
        Unified --> Storage["Storage Format (safetensors)"]
        
        Storage --> LoadScenarios["Loading Scenarios"]
        LoadScenarios --> ContinueTraining["Continue Training"]
        LoadScenarios --> ChangeParallelism["Change Parallelism Strategy"]
        LoadScenarios --> Inference["Inference"]
    end
```

Sources: [paddlenlp/trainer/trainer.py:657-676](paddlenlp/trainer/trainer.py:657-676), [llm/docs/unified_checkpoint.md:14-75](llm/docs/unified_checkpoint.md:14-75)

### 5.3 Sharding I/O

For models using sharding parallelism, the training system includes a `ShardingIO` component to handle the complexities of saving and loading sharded model states.

```mermaid
flowchart TD
    subgraph "Sharding I/O"
        FilterParams["Filter Sharded Parameters"]
        SaveSharded["Save Sharded Parameters"]
        LoadSharded["Load Sharded Parameters"]
        Reshard["Reshard Parameters"]
    end
    
    ShardedModel["Sharded Model"] --> FilterParams
    FilterParams --> SaveSharded
    SaveSharded --> ShardedCheckpoint["Sharded Checkpoint"]
    
    ShardedCheckpoint --> LoadSharded
    LoadSharded --> Reshard
    Reshard --> LoadedModel["Loaded Model"]
```

Sources: [paddlenlp/trainer/utils/sharding_io.py:126-156](paddlenlp/trainer/utils/sharding_io.py:126-156)

## 6. Training Workflow Example

To illustrate how the training system works in practice, here's an example workflow for training a Llama model using automatic parallelism:

```mermaid
sequenceDiagram
    participant User as User Code
    participant Args as Training Arguments
    participant Model as LlamaModel
    participant AT as AutoTrainer
    participant DL as DataLoader
    participant CP as Checkpoint
    
    User->>Args: Create AutoTrainingArguments
    User->>Model: Create model configuration
    User->>Model: Initialize model
    
    User->>AT: AutoTrainer.parallel_model(model, args)
    AT->>Model: Parallelize model
    Model-->>AT: Return parallelized model & config
    
    User->>DL: Prepare dataset
    User->>AT: Initialize AutoTrainer
    AT->>DL: Wrap dataloader for distributed training
    
    User->>AT: trainer.train()
    AT->>AT: Training loop
    
    loop Each training step
        AT->>DL: Get batch
        AT->>Model: Forward pass
        AT->>Model: Backward pass
        AT->>Model: Optimizer step
        AT->>CP: Periodic checkpointing
    end
    
    AT-->>User: Return training results
    User->>CP: Save final model
```

Sources: [llm/auto_parallel/llama/run_pretrain_auto.py:400-540](llm/auto_parallel/llama/run_pretrain_auto.py:400-540)

## 7. Conclusion

The PaddleNLP Training System provides a comprehensive solution for training language models at any scale. Its flexibility allows for simple fine-tuning on a single device or complex distributed training across hundreds of devices. The system's components work together to abstract away much of the complexity of distributed training, allowing researchers and practitioners to focus on their models and data rather than infrastructure.

Key advantages of the system include:

1. **Ease of use**: High-level APIs that simplify training setup
2. **Scalability**: Support for various parallelism strategies
3. **Performance optimizations**: Mixed precision, recompute, fused operations
4. **Flexibility**: Customizable through arguments and callbacks
5. **Robustness**: Comprehensive checkpoint management

For specific training scenarios, the system can be configured to meet various needs, from memory efficiency to training speed, making it suitable for a wide range of language model training tasks.

---

# Page: Distributed Training

# Distributed Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llm/auto_parallel/gpt-3/run_pretrain_auto.py](llm/auto_parallel/gpt-3/run_pretrain_auto.py)
- [llm/auto_parallel/llama/run_pretrain_auto.py](llm/auto_parallel/llama/run_pretrain_auto.py)
- [llm/docs/unified_checkpoint.md](llm/docs/unified_checkpoint.md)
- [paddlenlp/trainer/auto_trainer.py](paddlenlp/trainer/auto_trainer.py)
- [paddlenlp/trainer/auto_training_args.py](paddlenlp/trainer/auto_training_args.py)
- [paddlenlp/trainer/trainer.py](paddlenlp/trainer/trainer.py)
- [paddlenlp/trainer/trainer_callback.py](paddlenlp/trainer/trainer_callback.py)
- [paddlenlp/trainer/trainer_utils.py](paddlenlp/trainer/trainer_utils.py)
- [paddlenlp/trainer/training_args.py](paddlenlp/trainer/training_args.py)
- [paddlenlp/trainer/utils/ckpt_converter.py](paddlenlp/trainer/utils/ckpt_converter.py)
- [paddlenlp/trainer/utils/helper.py](paddlenlp/trainer/utils/helper.py)
- [paddlenlp/trainer/utils/reshard/__init__.py](paddlenlp/trainer/utils/reshard/__init__.py)
- [paddlenlp/trainer/utils/reshard/common.py](paddlenlp/trainer/utils/reshard/common.py)
- [paddlenlp/trainer/utils/reshard/pp_reshard.py](paddlenlp/trainer/utils/reshard/pp_reshard.py)
- [paddlenlp/trainer/utils/reshard/sharding_v1.py](paddlenlp/trainer/utils/reshard/sharding_v1.py)
- [paddlenlp/trainer/utils/reshard/sharding_v2.py](paddlenlp/trainer/utils/reshard/sharding_v2.py)
- [paddlenlp/trainer/utils/sharding_io.py](paddlenlp/trainer/utils/sharding_io.py)
- [paddlenlp/trainer/utils/zero_cost_checkpoint.py](paddlenlp/trainer/utils/zero_cost_checkpoint.py)
- [paddlenlp/transformers/llama/modeling_auto.py](paddlenlp/transformers/llama/modeling_auto.py)
- [paddlenlp/trl/dpo_auto_trainer.py](paddlenlp/trl/dpo_auto_trainer.py)
- [paddlenlp/trl/sft_auto_trainer.py](paddlenlp/trl/sft_auto_trainer.py)
- [paddlenlp/utils/fault_tolerance.py](paddlenlp/utils/fault_tolerance.py)
- [scripts/distribute/ci_case_auto.sh](scripts/distribute/ci_case_auto.sh)
- [scripts/distribute/ci_case_dy.sh](scripts/distribute/ci_case_dy.sh)
- [scripts/distribute/run_ci.sh](scripts/distribute/run_ci.sh)
- [scripts/regression/README.md](scripts/regression/README.md)
- [scripts/regression/build.sh](scripts/regression/build.sh)
- [scripts/regression/ci_case.sh](scripts/regression/ci_case.sh)
- [scripts/regression/ci_normal_case.py](scripts/regression/ci_normal_case.py)
- [scripts/regression/gen_allure_report.py](scripts/regression/gen_allure_report.py)
- [scripts/regression/get_model_list.py](scripts/regression/get_model_list.py)
- [scripts/regression/requirements_ci.txt](scripts/regression/requirements_ci.txt)
- [scripts/regression/run_ci.sh](scripts/regression/run_ci.sh)
- [scripts/regression/run_refactor_training_loop.sh](scripts/regression/run_refactor_training_loop.sh)
- [scripts/regression/run_release.sh](scripts/regression/run_release.sh)
- [scripts/regression/test_taskflow.py](scripts/regression/test_taskflow.py)
- [scripts/unit_test/ci_unit.sh](scripts/unit_test/ci_unit.sh)
- [tests/testing_utils.py](tests/testing_utils.py)
- [tests/trainer/test_auto_argparser.py](tests/trainer/test_auto_argparser.py)
- [tests/trainer/test_lora_unified_checkpoint.py](tests/trainer/test_lora_unified_checkpoint.py)
- [tests/trainer/test_unified_checkpoint.py](tests/trainer/test_unified_checkpoint.py)

</details>



This document provides an overview of PaddleNLP's distributed training capabilities, explaining how to efficiently train large language models (LLMs) across multiple GPUs and nodes. It covers data parallelism, tensor parallelism, pipeline parallelism, and various sharding strategies, along with their implementation in the Trainer framework.

For model parallelism implementation details, see [Transformer Models Framework](#2). For sequential model processing and generation, see [Text Generation](#7).

## Distributed Training Strategies

PaddleNLP supports multiple parallel training strategies that can be combined to efficiently scale model training across GPUs and machines:

```mermaid
flowchart TD
    subgraph "PaddleNLP Distributed Training Strategies"
        DP["Data Parallelism (DP)"]
        TP["Tensor Parallelism (TP)"]
        PP["Pipeline Parallelism (PP)"]
        SP["Sequence Parallelism (SP)"]
        CP["Context Parallelism (CP)"]
        Sharding["Sharding (Stage1/2/3)"]

        DP --> Combined["Hybrid Parallelism"]
        TP --> Combined
        PP --> Combined
        SP --> Combined
        CP --> Combined
        Sharding --> Combined
    end

    Combined --> Performance["Increased Training Performance"]
    Combined --> MaxSize["Larger Model Training"]
    Combined --> Efficiency["Memory Efficiency"]
```

Sources:
- [paddlenlp/trainer/training_args.py:231-301](paddlenlp/trainer/training_args.py:231-301)
- [paddlenlp/trainer/trainer.py:337-443](paddlenlp/trainer/trainer.py:337-443)
- [scripts/distribute/ci_case_auto.sh:96-142](scripts/distribute/ci_case_auto.sh:96-142)

### Data Parallelism (DP)

Data parallelism is the simplest distributed training strategy, where:
- The model is replicated across multiple devices
- Each device processes different batches of data
- Gradients are synchronized across devices after each forward/backward pass
- Model parameters remain identical across all devices

```mermaid
flowchart LR
    subgraph "GPU 0"
        Model1["Model Copy"] --> Data1["Batch 1"]
        Data1 --> Grad1["Gradients"]
    end
    
    subgraph "GPU 1"
        Model2["Model Copy"] --> Data2["Batch 2"]
        Data2 --> Grad2["Gradients"]
    end
    
    subgraph "GPU 2"
        Model3["Model Copy"] --> Data3["Batch 3"]
        Data3 --> Grad3["Gradients"]
    end
    
    Grad1 --> AllReduce["All-Reduce<br>Average Gradients"]
    Grad2 --> AllReduce
    Grad3 --> AllReduce
    
    AllReduce --> Update1["Update Model"]
    AllReduce --> Update2["Update Model"]
    AllReduce --> Update3["Update Model"]
```

Data parallelism configuration options include:

| Option | Description |
|--------|-------------|
| `enable_allreduce_avg_in_gradinent_scale` | Replace `allreduce_sum + scale` with `allreduce_avg` when scaling gradients to improve performance |
| `gradient_sync_after_accumulate` | Move gradient sync operations from backward to optimizer step when gradient accumulation is enabled |

Sources:
- [paddlenlp/trainer/training_args.py:258-262](paddlenlp/trainer/training_args.py:258-262)
- [paddlenlp/trainer/auto_trainer.py:88-100](paddlenlp/trainer/auto_trainer.py:88-100)
- [paddlenlp/trainer/trainer.py:372-373](paddlenlp/trainer/trainer.py:372-373)

### Tensor Parallelism (TP)

Tensor parallelism divides individual model layers across multiple devices, enabling efficient training of very large models:
- Partitions large tensors (weights, activations) across devices
- Typically distributes attention heads and feed-forward networks across GPUs
- Requires communication between devices during forward and backward passes
- Particularly effective for LLMs with large matrix operations

The implementation in PaddleNLP is based on the technique introduced in Megatron-LM (https://arxiv.org/pdf/2104.04473.pdf).

```mermaid
flowchart LR
    subgraph "GPU 0"
        InputA["Input"] --> W1["Weights Part 1"]
        W1 --> OutputA["Partial Output"]
    end
    
    subgraph "GPU 1"
        InputB["Input"] --> W2["Weights Part 2"]
        W2 --> OutputB["Partial Output"]
    end
    
    Input["Input Data"] --> InputA
    Input --> InputB
    
    OutputA --> AllGather["All-Gather/Reduce"]
    OutputB --> AllGather
    
    AllGather --> Result["Final Output"]
```

Tensor parallelism configuration options include:

| Option | Description |
|--------|-------------|
| `enable_mp_async_allreduce` | Overlap all_reduce(dx) with matmul(dw) in ColumnParallelLinear backward |
| `enable_mp_skip_c_identity` | Skip c_identity in ColumnParallelLinear and RowParallelLinear |
| `enable_mp_fused_linear_param_grad_add` | Use fused_linear_param_grad_add in ColumnParallelLinear |
| `replace_with_parallel_cross_entropy` | Replace 'cross_entropy_with_softmax' with 'c_softmax_with_cross_entropy' |

Sources:
- [paddlenlp/trainer/training_args.py:239-243](paddlenlp/trainer/training_args.py:239-243)
- [paddlenlp/trainer/training_args.py:264-274](paddlenlp/trainer/training_args.py:264-274)
- [paddlenlp/transformers/llama/modeling_auto.py:87-138](paddlenlp/transformers/llama/modeling_auto.py:87-138)

### Pipeline Parallelism (PP)

Pipeline parallelism splits the model layers sequentially across multiple devices:
- Different GPUs process different sequential parts of the model
- Data flows through devices in a pipelined manner
- Reduces memory requirements per GPU
- Enables scaling to extremely large models
- May create bubbles (idle time) that can be mitigated with micro-batching

```mermaid
flowchart LR
    subgraph "GPU 0"
        Embed["Embedding Layers"]
    end
    
    subgraph "GPU 1"
        Layer1["Transformer Layers 1-4"]
    end
    
    subgraph "GPU 2"
        Layer2["Transformer Layers 5-8"]
    end
    
    subgraph "GPU 3"
        Layer3["Transformer Layers 9-12<br>+ Output Layer"]
    end
    
    Input["Input Data"] --> Embed
    Embed -- "Forward (Activation)" --> Layer1
    Layer1 -- "Forward (Activation)" --> Layer2
    Layer2 -- "Forward (Activation)" --> Layer3
    Layer3 -- "Backward (Gradient)" --> Layer2
    Layer2 -- "Backward (Gradient)" --> Layer1
    Layer1 -- "Backward (Gradient)" --> Embed
```

Pipeline parallelism configuration options include:

| Option | Description |
|--------|-------------|
| `disable_p2p_cache_shape` | Disable caching of shapes for varying sequence lengths |
| `disable_partial_send_recv` | Optimize send speed for tensor parallel |
| `enable_delay_scale_loss` | Accumulate gradients until optimizer step |
| `enable_dp_comm_overlap` | Fuse data parallel gradient communication |
| `enable_release_grads` | Reduce memory usage by releasing gradients after iteration |
| `enable_overlap_p2p_comm` | Overlap p2p communication with computation |

Sources:
- [paddlenlp/trainer/training_args.py:244-249](paddlenlp/trainer/training_args.py:244-249)
- [paddlenlp/trainer/training_args.py:276-288](paddlenlp/trainer/training_args.py:276-288)
- [paddlenlp/trainer/trainer.py:383-386](paddlenlp/trainer/trainer.py:383-386)

### Sequence Parallelism and Context Parallelism

These are specialized parallelism strategies:

- **Sequence Parallelism (SP)**: Partitions activations along the sequence dimension, reducing memory requirements per GPU. This is particularly useful for long sequences.
- **Context Parallelism (CP)**: Segments training data in the sequence dimension, using Ring FlashAttention to ensure correct attention results after segmentation.

Sources:
- [paddlenlp/trainer/training_args.py:250-257](paddlenlp/trainer/training_args.py:250-257)
- [paddlenlp/transformers/llama/modeling_auto.py:118-189](paddlenlp/transformers/llama/modeling_auto.py:118-189)

### Sharding

Sharding is a technique that distributes optimizer states and gradients across devices to save memory:

- **Stage 1**: Optimizer state segmentation
- **Stage 2**: Optimizer state + gradient segmentation  
- **Stage 3**: Parameter + gradient + optimizer state segmentation
- **Offload**: Optionally offload parameters to CPU

```mermaid
flowchart TD
    subgraph "Sharding Strategies"
        Stage1["Stage 1<br>Optimizer State Partitioning"]
        Stage2["Stage 2<br>Optimizer State + Gradient Partitioning"]
        Stage3["Stage 3<br>Full Partitioning<br>(Params + Grads + Optimizer)"]
        
        Stage1 --> |"Increasing Memory Efficiency"| Stage2
        Stage2 --> |"Increasing Memory Efficiency"| Stage3
        
        CPUOffload["CPU Offload<br>(Additional Memory Savings)"]
        Stage2 -.-> CPUOffload
        Stage3 -.-> CPUOffload
    end
```

Sharding configuration options include:

| Option | Description |
|--------|-------------|
| `enable_stage1_tensor_fusion` | Fuse small tensors into chunks for efficient communication |
| `enable_tensor_fusion` | Fuse small tensors in semi auto mode |
| `enable_stage1_overlap` | Overlap communication with backward computation |
| `enable_stage2_overlap` | Overlap stage2 NCCL communication with computation |
| `enable_fuse_optimizer_states` | Fuse optimizer states into a single storage |

Sources:
- [paddlenlp/trainer/training_args.py:222-230](paddlenlp/trainer/training_args.py:222-230)
- [paddlenlp/trainer/training_args.py:289-301](paddlenlp/trainer/training_args.py:289-301)
- [paddlenlp/trainer/auto_trainer.py:194-214](paddlenlp/trainer/auto_trainer.py:194-214)
- [paddlenlp/trainer/utils/sharding_io.py:64-97](paddlenlp/trainer/utils/sharding_io.py:64-97)

## Trainer Implementation

PaddleNLP implements distributed training primarily through the `Trainer` and `AutoTrainer` classes, which handle the complex setup and coordination of distributed training strategies.

```mermaid
classDiagram
    class TrainingArguments {
        +sharding: str
        +tensor_parallel_degree: int
        +pipeline_parallel_degree: int
        +sharding_parallel_degree: int
        +seq_parallel_degree: int
        +context_parallel_degree: int
        +data_parallel_config: str
        +tensor_parallel_config: str
        +pipeline_parallel_config: str
        +sharding_parallel_config: str
    }
    
    class AutoTrainingArguments {
        +fused_linear: bool
        +fused_linear_param_grad_add: bool
        +fuse_allreduce_split_to_reducescatter: bool
        +use_intermediate_api: bool
    }
    
    class Trainer {
        -model
        -model_wrapped
        -optimizer
        -args: TrainingArguments
        +train()
        +evaluate()
        +predict()
        -_wrap_model()
        -_load_from_checkpoint()
        -_load_optimizer_and_scheduler()
    }
    
    class AutoTrainer {
        -auto_dist_config
        +parallel_model()
        -_wrap_for_auto()
        -_wrap_for_dist_loader()
    }
    
    TrainingArguments <|-- AutoTrainingArguments
    Trainer <|-- AutoTrainer
```

Sources:
- [paddlenlp/trainer/trainer.py:224-743](paddlenlp/trainer/trainer.py:224-743)
- [paddlenlp/trainer/auto_trainer.py:68-139](paddlenlp/trainer/auto_trainer.py:68-139)
- [paddlenlp/trainer/training_args.py:74-405](paddlenlp/trainer/training_args.py:74-405)

### Communication Groups

The Trainer creates and manages multiple communication groups to enable efficient communication between devices for different parallel strategies:

```mermaid
flowchart TD
    subgraph "Communication Groups"
        WorldGroup["World Group<br>(All Devices)"]
        
        WorldGroup --> DPGroup["Data Parallel Group<br>(Same Model Parts)"]
        WorldGroup --> TPGroup["Tensor Parallel Group<br>(Same Layer Parts)"]
        WorldGroup --> PPGroup["Pipeline Parallel Group<br>(Connected Layers)"]
        WorldGroup --> ShardingGroup["Sharding Group<br>(Parameter Sharing)"]
        WorldGroup --> SepGroup["Sequence Parallel Group"]
    end
    
    subgraph "Communication Patterns"
        DPGroup --> AllReduce["All-Reduce<br>(Gradient Averaging)"]
        TPGroup --> AllGather["All-Gather<br>(Tensor Re-assembly)"]
        PPGroup --> P2P["Point-to-Point<br>(Activation/Gradient Transfer)"]
        ShardingGroup --> RS["Reduce-Scatter<br>(Parameter Updates)"]
        SepGroup --> ReduceScatter["Reduce-Scatter<br>(Activation Sharding)"]
    end
```

Sources:
- [paddlenlp/trainer/trainer.py:336-342](paddlenlp/trainer/trainer.py:336-342)
- [paddlenlp/trainer/trainer_utils.py:76-152](paddlenlp/trainer/trainer_utils.py:76-152)
- [paddlenlp/transformers/llama/modeling_auto.py:97-115](paddlenlp/transformers/llama/modeling_auto.py:97-115)

## Setting Up Distributed Training

### Basic Configuration

To use distributed training in PaddleNLP, you need to set the appropriate arguments in `TrainingArguments`. The most common parameters for configuring distributed training are:

```python
from paddlenlp.trainer import TrainingArguments

training_args = TrainingArguments(
    # Basic distributed training settings
    sharding="",  # Empty for no sharding, or "stage1", "stage2", "stage3", etc.
    tensor_parallel_degree=1,  # Number of GPUs for tensor parallelism
    pipeline_parallel_degree=1,  # Number of GPUs for pipeline parallelism
    
    # Advanced settings for data parallelism
    data_parallel_config="enable_allreduce_avg_in_gradinent_scale gradient_sync_after_accumulate",
    
    # Advanced settings for tensor parallelism
    tensor_parallel_config="enable_mp_async_allreduce enable_mp_fused_linear_param_grad_add",
    
    # Advanced settings for pipeline parallelism
    pipeline_parallel_config="enable_dp_comm_overlap enable_release_grads",
    
    # Advanced settings for sharding
    sharding_parallel_config="enable_stage1_tensor_fusion enable_stage1_overlap",
)
```

Sources:
- [llm/auto_parallel/llama/run_pretrain_auto.py:209-224](llm/auto_parallel/llama/run_pretrain_auto.py:209-224)
- [paddlenlp/trainer/training_args.py:406-1044](paddlenlp/trainer/training_args.py:406-1044)

### Hybrid Parallelism Example

Here's an example of how to set up hybrid parallelism combining multiple strategies:

```python
# Example for training a large model with hybrid parallelism
from paddlenlp.trainer import AutoTrainingArguments, AutoTrainer
from paddlenlp.transformers import LlamaForCausalLM3DAuto, LlamaTokenizer

# Define training arguments with hybrid parallelism
training_args = AutoTrainingArguments(
    output_dir="./output",
    
    # Hybrid parallelism configuration
    tensor_parallel_degree=4,  # Split tensors across 4 GPUs
    pipeline_parallel_degree=2,  # Split model across 2 stages
    sharding="stage1",          # Use sharding stage1 for optimizer states
    
    # Performance optimizations
    bf16=True,                  # Use bfloat16 mixed precision
    fp16_opt_level="O2",
    amp_master_grad=True,
    
    # Flash attention and other optimizations
    use_flash_attention=True,
    fuse_attention_qkv=True,
    fused_linear_param_grad_add=True,
)

# Initialize model
model = LlamaForCausalLM3DAuto.from_pretrained("meta-llama/Llama-2-7b")
tokenizer = LlamaTokenizer.from_pretrained("meta-llama/Llama-2-7b")

# Initialize trainer
trainer = AutoTrainer(
    model=model,
    args=training_args,
    train_dataset=train_dataset,
    tokenizer=tokenizer,
)

# Start training
trainer.train()
```

Sources:
- [scripts/distribute/ci_case_auto.sh:99-204](scripts/distribute/ci_case_auto.sh:99-204)
- [llm/auto_parallel/llama/run_pretrain_auto.py:402-452](llm/auto_parallel/llama/run_pretrain_auto.py:402-452)

## Checkpoint Management

PaddleNLP provides robust checkpoint management for distributed training, supporting:

1. Saving and loading hybrid parallel checkpoints
2. Converting between different formats (e.g., tensor parallel to data parallel)
3. Unified checkpoint format for better compatibility

```mermaid
flowchart TD
    subgraph "Checkpoint Management Flow"
        Train["Training Process"] --> SaveCkpt["Save Checkpoint"]
        
        SaveCkpt --> HybridCkpt["Hybrid Parallel Checkpoint<br>(Distributed Format)"]
        SaveCkpt --> UnifiedCkpt["Unified Checkpoint<br>(Consolidated Format)"]
        
        HybridCkpt --> ConvertFormat["Format Conversion"]
        ConvertFormat --> RegularCkpt["Regular Model Checkpoint<br>(For Inference)"]
        
        UnifiedCkpt --> LoadTrain["Load for Training<br>(Any Parallelism Strategy)"]
        UnifiedCkpt --> LoadInfer["Load for Inference"]
        
        RegularCkpt --> LoadInfer
    end
```

### Unified Checkpoint

The unified checkpoint feature provides a format-agnostic way to save and load model weights, making it easier to:
- Switch between different parallel strategies during training
- Load checkpoints for inference without manual merging
- Support changes in training node count and distributed strategy

```python
# Enable unified checkpoint in training arguments
training_args = TrainingArguments(
    # ... other args
    unified_checkpoint=True,
    unified_checkpoint_config="async_save prefetch skip_save_optimizer weight_safetensors",
)
```

Sources:
- [paddlenlp/trainer/trainer.py:374-376](paddlenlp/trainer/trainer.py:374-376)
- [paddlenlp/trainer/trainer.py:658-676](paddlenlp/trainer/trainer.py:658-676)
- [paddlenlp/trainer/utils/ckpt_converter.py:42-78](paddlenlp/trainer/utils/ckpt_converter.py:42-78)
- [llm/docs/unified_checkpoint.md:1-13](llm/docs/unified_checkpoint.md:1-13)

### Sharding IO 

For sharded models, the `ShardingIO` class provides utilities to manage checkpoint loading and saving:

```python
# Example of how ShardingIO is used in the Trainer
sharding_io = ShardingIO(args, model, optimizer)

# Loading state dict with resharding
state_dict = sharding_io.load_state_dict_from_checkpoint_with_reshard(
    resume_from_checkpoint,
    base_weight_name=weight_name,
    model_wrapped=model_wrapped,
)
```

Sources:
- [paddlenlp/trainer/trainer.py:693-704](paddlenlp/trainer/trainer.py:693-704)
- [paddlenlp/trainer/utils/sharding_io.py:126-143](paddlenlp/trainer/utils/sharding_io.py:126-143)

## Advanced Features

### Zero-Cost Checkpoint

For very large models with limited memory, PaddleNLP provides a zero-cost checkpoint mechanism that:
- Saves model weights asynchronously without interrupting training
- Uses worker processes to handle checkpoint saving in the background
- Saves memory by using EMA (Exponential Moving Average) weights

```python
# Enable zero-cost checkpoint in training arguments
training_args = TrainingArguments(
    # ... other args
    enable_zero_cost_checkpoint=True,
    zcc_workers_num=2,  # Number of worker processes
    zcc_pipeline_hooks_capacity_usage=0.5,  # Memory usage for checkpointing
    zcc_save_ema_coef=0.999,  # EMA coefficient
)
```

Sources:
- [paddlenlp/trainer/trainer.py:422-443](paddlenlp/trainer/trainer.py:422-443)
- [paddlenlp/trainer/trainer.py:760-812](paddlenlp/trainer/trainer.py:760-812)

### Mixed Precision Training

PaddleNLP supports mixed precision training to speed up computation and reduce memory usage:

```python
# Enable mixed precision in training arguments
training_args = TrainingArguments(
    # ... other args
    fp16=True,  # Use float16 precision
    # or
    bf16=True,  # Use bfloat16 precision (better numerical stability)
    fp16_opt_level="O2",  # Optimization level
    amp_master_grad=True,  # Use master grad for better stability
    scale_loss=1024,  # Initial loss scaling factor
)
```

The implementation handles distributed scaler setup for different parallel strategies.

Sources:
- [paddlenlp/trainer/trainer.py:510-553](paddlenlp/trainer/trainer.py:510-553)
- [paddlenlp/trainer/auto_trainer.py:236-252](paddlenlp/trainer/auto_trainer.py:236-252)

### Gradient Accumulation

To effectively increase batch size without increasing memory usage, you can use gradient accumulation:

```python
# Enable gradient accumulation in training arguments
training_args = TrainingArguments(
    # ... other args
    per_device_train_batch_size=4,  # Actual batch size per device
    gradient_accumulation_steps=8,  # Accumulate gradients for 8 steps
    # Effective batch size = per_device_train_batch_size * gradient_accumulation_steps * num_devices
)
```

In distributed settings, gradient communication optimization can be applied to improve performance.

Sources:
- [paddlenlp/trainer/training_args.py:438-441](paddlenlp/trainer/training_args.py:438-441)
- [paddlenlp/trainer/auto_trainer.py:273-334](paddlenlp/trainer/auto_trainer.py:273-334)

## Conclusion

PaddleNLP provides a comprehensive distributed training system that supports various parallel strategies to efficiently train large language models. By configuring the `TrainingArguments` and using the `Trainer` or `AutoTrainer` classes, you can easily scale your training to multiple GPUs and nodes, enabling you to train larger models with better performance.

The system is highly configurable, allowing you to customize the distributed training strategy based on your hardware resources and model requirements. The checkpoint management features ensure that you can save and load models efficiently, even in complex distributed settings.

---

# Page: Parameter-Efficient Fine-Tuning (PEFT)

# Parameter-Efficient Fine-Tuning (PEFT)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llm/auto_parallel/run_finetune_auto.py](llm/auto_parallel/run_finetune_auto.py)
- [llm/config/llama/lora_argument.json](llm/config/llama/lora_argument.json)
- [llm/config/llama/pretrain_argument.yaml](llm/config/llama/pretrain_argument.yaml)
- [llm/config/llama/reft_argument.json](llm/config/llama/reft_argument.json)
- [llm/config/llama/sft_argument.json](llm/config/llama/sft_argument.json)
- [llm/config/qwen/emb_argument.json](llm/config/qwen/emb_argument.json)
- [llm/config/xlm_roberta/emb_argument.json](llm/config/xlm_roberta/emb_argument.json)
- [llm/docs/finetune.md](llm/docs/finetune.md)
- [llm/predict/reft_predictor.py](llm/predict/reft_predictor.py)
- [llm/run_embedding.py](llm/run_embedding.py)
- [llm/run_finetune.py](llm/run_finetune.py)
- [llm/run_pretrain.py](llm/run_pretrain.py)
- [llm/run_quantization.py](llm/run_quantization.py)
- [llm/tools/merge_lora_params.py](llm/tools/merge_lora_params.py)
- [llm/utils/argument.py](llm/utils/argument.py)
- [llm/utils/data.py](llm/utils/data.py)
- [paddlenlp/data/data_collator.py](paddlenlp/data/data_collator.py)
- [paddlenlp/datasets/embedding_dataset.py](paddlenlp/datasets/embedding_dataset.py)
- [paddlenlp/peft/__init__.py](paddlenlp/peft/__init__.py)
- [paddlenlp/peft/lora/__init__.py](paddlenlp/peft/lora/__init__.py)
- [paddlenlp/peft/lora/auto_lora_model.py](paddlenlp/peft/lora/auto_lora_model.py)
- [paddlenlp/peft/lora/lora_config.py](paddlenlp/peft/lora/lora_config.py)
- [paddlenlp/peft/lora/lora_layers.py](paddlenlp/peft/lora/lora_layers.py)
- [paddlenlp/peft/lora/lora_model.py](paddlenlp/peft/lora/lora_model.py)
- [paddlenlp/peft/lora/lora_quant_layers.py](paddlenlp/peft/lora/lora_quant_layers.py)
- [paddlenlp/peft/lora/lora_quantization_layers.py](paddlenlp/peft/lora/lora_quantization_layers.py)
- [paddlenlp/peft/lora/utils.py](paddlenlp/peft/lora/utils.py)
- [paddlenlp/peft/reft/__init__.py](paddlenlp/peft/reft/__init__.py)
- [paddlenlp/peft/reft/interventions.py](paddlenlp/peft/reft/interventions.py)
- [paddlenlp/peft/reft/modeling_utils.py](paddlenlp/peft/reft/modeling_utils.py)
- [paddlenlp/peft/reft/predict.py](paddlenlp/peft/reft/predict.py)
- [paddlenlp/quantization/qlora.py](paddlenlp/quantization/qlora.py)
- [paddlenlp/quantization/quantization_config.py](paddlenlp/quantization/quantization_config.py)
- [paddlenlp/quantization/quantization_linear.py](paddlenlp/quantization/quantization_linear.py)
- [paddlenlp/quantization/quantization_utils.py](paddlenlp/quantization/quantization_utils.py)
- [paddlenlp/trainer/argparser.py](paddlenlp/trainer/argparser.py)
- [paddlenlp/transformers/contrastive_loss.py](paddlenlp/transformers/contrastive_loss.py)
- [paddlenlp/transformers/embedding_utils.py](paddlenlp/transformers/embedding_utils.py)
- [paddlenlp/transformers/xlm_roberta/modeling.py](paddlenlp/transformers/xlm_roberta/modeling.py)
- [paddlenlp/trl/embedding_trainer.py](paddlenlp/trl/embedding_trainer.py)
- [paddlenlp/trl/model_config.py](paddlenlp/trl/model_config.py)
- [paddlenlp/utils/__init__.py](paddlenlp/utils/__init__.py)
- [paddlenlp/utils/memory_utils.py](paddlenlp/utils/memory_utils.py)
- [tests/fixtures/llm/mora.yaml](tests/fixtures/llm/mora.yaml)
- [tests/llm/test_mora.py](tests/llm/test_mora.py)
- [tests/llm/test_reft.py](tests/llm/test_reft.py)
- [tests/peft/test_lora.py](tests/peft/test_lora.py)
- [tests/peft/test_mora.py](tests/peft/test_mora.py)
- [tests/peft/test_prefix.py](tests/peft/test_prefix.py)
- [tests/peft/test_quant_lora.py](tests/peft/test_quant_lora.py)
- [tests/trainer/test_argparser.py](tests/trainer/test_argparser.py)

</details>



This document provides a technical overview of Parameter-Efficient Fine-Tuning (PEFT) methods implemented in PaddleNLP. PEFT enables the adaptation of large language models to specific tasks while training only a small subset of parameters, significantly reducing memory requirements and computational costs compared to full fine-tuning.

## Table of Contents
- [Introduction to PEFT](#introduction-to-peft)
- [PEFT Methods in PaddleNLP](#peft-methods-in-paddlenlp)
- [Core Implementation Architecture](#core-implementation-architecture)
- [Usage Examples](#usage-examples)
- [Advanced Topics](#advanced-topics)

## Introduction to PEFT

Parameter-Efficient Fine-Tuning (PEFT) refers to a family of techniques that allow for adapting large pre-trained models to downstream tasks without updating all parameters. As language models continue to grow in size (with models now reaching hundreds of billions or even trillions of parameters), full fine-tuning becomes increasingly impractical due to memory constraints and computational costs.

PEFT methods typically add a small number of trainable parameters to a frozen pre-trained model, resulting in several key advantages:

- **Memory efficiency**: Only a small fraction of parameters need to be stored in memory with gradients
- **Storage efficiency**: Adaptation parameters are often <1% of the full model size
- **Computational efficiency**: Significantly reduced training time and resource requirements
- **Comparable performance**: Results that often match or approach full fine-tuning quality

### PEFT vs. Full Fine-tuning

The following diagram illustrates the fundamental difference between full fine-tuning and parameter-efficient approaches:

```mermaid
flowchart LR
    subgraph "Full Fine-tuning"
        A1["Pre-trained Model"] --> B1["Update All Parameters"]
        B1 --> C1["Fine-tuned Model"]
    end
    
    subgraph "Parameter-Efficient Fine-tuning"
        A2["Pre-trained Model"] --> B2["Freeze Original Parameters"]
        B2 --> C2["Add Small Trainable Components"]
        C2 --> D2["Adapted Model"]
    end
```

Sources: 
- [llm/docs/finetune.md:15-31]()
- [llm/run_finetune.py:512-623]()

## PEFT Methods in PaddleNLP

PaddleNLP supports multiple PEFT techniques, each with unique characteristics and use cases:

### Low-Rank Adaptation (LoRA)

LoRA is the most widely used PEFT method that injects trainable low-rank decomposition matrices into each layer of the Transformer architecture. It works by parameterizing weight updates using low-rank decomposition:

```mermaid
flowchart LR
    subgraph "LoRA Architecture"
        X["Input"] --> W["Frozen Weight Matrix"]
        X --> |"Low-rank path"| A["Low-rank Matrix A\n(r × d)"]
        A --> B["Low-rank Matrix B\n(d × r)"]
        B --> S["Scaling Factor\n(α/r)"]
        W --> |"Original path"| Y["Output"]
        S --> |"+"| Y
    end
```

Key characteristics of LoRA:
- **Rank (r)**: Controls the expressiveness and parameter count of the adaptation
- **Alpha (α)**: Scaling factor that affects the magnitude of the LoRA contribution
- **Target modules**: Can selectively apply LoRA to specific layers or components

Sources:
- [paddlenlp/peft/lora/lora_layers.py:53-290]()
- [paddlenlp/peft/lora/lora_model.py:134-266]()
- [paddlenlp/peft/lora/lora_config.py:25-68]()

### Advanced LoRA Variants

PaddleNLP implements several LoRA variants with additional optimizations:

- **QLoRA**: Combines LoRA with quantization for further memory savings
- **rsLoRA**: Rescaled LoRA with improved stability
- **LoRA+**: Uses different learning rates for A and B matrices
- **PiSSA**: Parameter-efficient initialization using SVD
- **MoRA**: Modified RoPE attention LoRA with higher efficiency
- **MosLoRA**: Mixer of low-rank adaptations

Sources:
- [paddlenlp/peft/lora/lora_layers.py:70-145]()
- [paddlenlp/peft/lora/lora_config.py:38-96]()
- [llm/docs/finetune.md:90-98]()

### Prefix Tuning

Prefix Tuning prepends trainable prefix vectors to the keys and values in the attention layers:

```mermaid
flowchart LR
    subgraph "Prefix Tuning"
        P["Trainable Prefix\nParameters"] --> PT["Prefix\nTransformation"]
        PT --> PK["Prefix Key\nVectors"]
        PT --> PV["Prefix Value\nVectors"]
        I["Input Embedding"] --> A["Attention\nLayer"]
        PK ---> |"Prepend"| A
        PV ---> |"Prepend"| A
        A --> O["Layer\nOutput"]
    end
```

Sources:
- [llm/run_finetune.py:517-537]()
- [paddlenlp/peft/__init__.py:6-13]()
- [tests/peft/test_prefix.py:20-31]()

### Other PEFT Methods

PaddleNLP supports several additional PEFT methods:

- **VeRA (Vector-based Random Matrix Adaptation)**: Uses random projection matrices with trainable vectors
- **LoKr (Low-rank Kronecker product)**: Represents weight updates as Kronecker products of smaller matrices
- **ReFT (Representation Fine-Tuning)**: Fine-tunes specific representation points in the network

Sources:
- [llm/run_finetune.py:610-623]()
- [llm/docs/finetune.md:127-197]()

## Core Implementation Architecture

PaddleNLP's PEFT system is designed with modularity and flexibility in mind:

```mermaid
classDiagram
    class LoRAConfig {
        +int r
        +List target_modules
        +List trainable_modules
        +int lora_alpha
        +float lora_dropout
        +bool merge_weights
        +to_dict()
        +save_pretrained()
        +from_pretrained()
    }
    
    class LoRAModel {
        +model
        +lora_config
        +merged: bool
        +get_lora_model()
        +mark_only_lora_as_trainable()
        +merge()
        +unmerge()
        +save_pretrained()
        +from_pretrained()
        +print_trainable_parameters()
    }
    
    class LoRALinear {
        +weight: Tensor
        +lora_A: Tensor
        +lora_B: Tensor
        +scaling: float
        +merged: bool
        +forward()
        +get_delta_weight()
        +merge()
        +unmerge()
    }
    
    class LoRAConfig --> LoRAModel: configures
    class LoRAModel --> LoRALinear: creates
```

The PEFT system consists of three main components:

1. **Configuration Classes**: Define parameters for each PEFT method (e.g., `LoRAConfig`)
2. **Model Wrappers**: Manage the integration of PEFT with base models (e.g., `LoRAModel`)
3. **Layer Implementations**: Implement the specific PEFT mechanism (e.g., `LoRALinear`)

Sources:
- [paddlenlp/peft/lora/lora_model.py:134-766]()
- [paddlenlp/peft/lora/lora_config.py:25-196]()
- [paddlenlp/peft/lora/lora_layers.py:53-290]()

### LoRA Implementation Details

The core of LoRA implementation involves:

1. **Layer Replacement**: Original linear layers are replaced with LoRA-enabled equivalents
2. **Training Isolation**: Only LoRA parameters are set trainable while base model parameters are frozen
3. **Weight Computation**: During forward pass, the output is computed as `Y = WX + (A·B)X·(α/r)`

The implementation supports multiple parallel strategies, with specialized LoRA layers for different parallelism techniques:

```mermaid
flowchart TB
    LL["LoRALinear"] --> CPLL["ColumnParallelLoRALinear"]
    LL --> RPLL["RowParallelLoRALinear"]
    LL --> CSPLL["ColumnSequenceParallelLoRALinear"]
    LL --> RSPLL["RowSequenceParallelLoRALinear"]
    
    LL -.-> QLL["QuantizationLoRALinear"]
    CPLL -.-> CPQLL["ColumnParallelQuantizationLoRALinear"]
    RPLL -.-> RPQLL["RowParallelQuantizationLoRALinear"]
    
    subgraph "Base LoRA Layers"
        LL
        CPLL
        RPLL
        CSPLL
        RSPLL
    end
    
    subgraph "Quantization-aware LoRA Layers"
        QLL
        CPQLL
        RPQLL
    end
```

Sources:
- [paddlenlp/peft/lora/lora_layers.py:53-290]()
- [paddlenlp/peft/lora/lora_layers.py:292-444]()
- [paddlenlp/peft/lora/lora_layers.py:446-554]()
- [paddlenlp/peft/lora/lora_quantization_layers.py:31-67]()

## Usage Examples

### Basic LoRA Fine-tuning

Here's a simplified flow for fine-tuning a model with LoRA:

```mermaid
flowchart LR
    A["1. Load Base Model"] --> B["2. Create LoRA Config\nSpecify target modules, rank, etc."]
    B --> C["3. Initialize LoRA Model"]
    C --> D["4. Mark Only LoRA Parameters\nas Trainable"]
    D --> E["5. Train Model"]
    E --> F["6. Save LoRA Weights"]
    F --> G["7. (Optional) Merge\nLoRA Parameters"]
```

Implementation example:

```python
# 1. Load the base model
model = AutoModelForCausalLM.from_pretrained("base_model_path")

# 2-3. Create LoRA configuration and initialize LoRA model
lora_config = LoRAConfig(
    target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
    r=8,
    lora_alpha=16,
    lora_dropout=0.05
)
lora_model = LoRAModel(model, lora_config)

# 4. Parameters are automatically marked as trainable by the LoRAModel

# 5-6. Train and save (managed by Trainer class)
trainer = SFTTrainer(model=lora_model, ...)
trainer.train()
trainer.save_model()
```

Sources:
- [llm/run_finetune.py:540-566]()
- [paddlenlp/peft/lora/lora_model.py:766-772]()
- [llm/docs/finetune.md:76-107]()

### Advanced Usage with QLoRA

QLoRA combines LoRA with quantization for additional memory savings:

```python
# Define quantization configuration
quantization_config = {
    "weight_quantize_algo": "nf4",  # Can be nf4, fp4, weight_only_int4, etc.
    "qlora_weight_blocksize": 64,
    "qlora_weight_double_quant": True,
    "qlora_weight_double_quant_block_size": 256
}

# Load model with quantization
model_config = AutoConfig.from_pretrained(
    model_name_or_path,
    quantization_config=quantization_config
)
model = AutoModelForCausalLM.from_pretrained(
    model_name_or_path,
    config=model_config
)

# Create LoRA configuration
lora_config = LoRAConfig(...)
lora_model = LoRAModel(model, lora_config)
```

Sources:
- [llm/run_quantization.py:107-119]()
- [paddlenlp/quantization/quantization_config.py:22-62]()
- [paddlenlp/peft/lora/lora_model.py:108-131]()

## Advanced Topics

### Parameter Merging

After training a LoRA model, you can merge the LoRA parameters with the base model weights:

```mermaid
flowchart TB
    subgraph "Merging LoRA Parameters"
        A["LoRA Model"] --> B["Calculate Delta Weights\nΔW = (A·B)·(α/r)"]
        B --> C["Add to Base Weights\nW' = W + ΔW"]
        C --> D["Save Merged Model"]
    end
```

This can be done using:

```python
# Method 1: Using LoRAModel methods
lora_model.merge()  # In-place merge
lora_model.save_pretrained("merged_model_path")

# Method 2: Using the merge_lora_params.py script
# python merge_lora_params.py --model_name_or_path ./base_model --lora_path ./lora_ckpts --output_path ./merged_model
```

Sources:
- [paddlenlp/peft/lora/lora_model.py:242-264]()
- [llm/tools/merge_lora_params.py:14-32]()
- [llm/docs/finetune.md:99-116]()

### Distributed Training with PEFT

PaddleNLP supports various parallel training strategies with PEFT:

- **Tensor Parallelism**: Splits model layers across devices
- **Pipeline Parallelism**: Divides model into stages executed on different devices
- **Sharding Parallelism**: Distributes optimizer states and gradients
- **Sequence Parallelism**: Splits sequence dimension for additional parallelism

These strategies can be combined with PEFT methods to enable efficient training of large models:

```mermaid
flowchart TB
    LoRA["LoRA + Parallel Strategies"] --> TP["Tensor Parallel\n(tensor_parallel_degree)"]
    LoRA --> PP["Pipeline Parallel\n(pipeline_parallel_degree)"]
    LoRA --> SP["Sharding Parallel\n(sharding_parallel_degree)"]
    LoRA --> SEQ["Sequence Parallel"]
    
    TP --> CPLL["ColumnParallelLoRALinear"]
    TP --> RPLL["RowParallelLoRALinear"]
    SEQ --> CSPLL["ColumnSequenceParallelLoRALinear"]
    SEQ --> RSPLL["RowSequenceParallelLoRALinear"]
```

Sources:
- [paddlenlp/peft/lora/lora_model.py:371-422]()
- [llm/docs/finetune.md:7-10]()
- [llm/run_finetune.py:96-147]()

### Custom PEFT Extensions

PaddleNLP's modular design allows for creating custom PEFT methods by extending the base classes:

1. Define a configuration class (extends base config class)
2. Implement custom layer replacements
3. Create a model wrapper to manage the overall process

Sources:
- [paddlenlp/peft/lora/lora_model.py:134-766]()
- [paddlenlp/peft/lora/lora_config.py:25-196]()

## Conclusion

Parameter-Efficient Fine-Tuning methods in PaddleNLP provide powerful tools for adapting large language models with minimal computational resources. By selecting the appropriate PEFT technique and configuration, you can achieve performance comparable to full fine-tuning while dramatically reducing memory requirements and training time.

For practical examples of using PEFT with specific models, see the training scripts and configuration examples in the PaddleNLP repository.

Sources: 
- [paddlenlp/peft/__init__.py:1-14]()
- [llm/docs/finetune.md:1-302]()

---

# Page: Inference and Serving

# Inference and Serving

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [csrc/gpu/fused_rotary_position_encoding.cu](csrc/gpu/fused_rotary_position_encoding.cu)
- [csrc/gpu/get_position_ids_and_mask_encoder_batch.cu](csrc/gpu/get_position_ids_and_mask_encoder_batch.cu)
- [csrc/gpu/speculate_decoding_kernels/draft_model_kernels/draft_model_preprocess.cu](csrc/gpu/speculate_decoding_kernels/draft_model_kernels/draft_model_preprocess.cu)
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
- [llm/predict/export_model.py](llm/predict/export_model.py)
- [llm/predict/predictor.py](llm/predict/predictor.py)
- [llm/server/README.md](llm/server/README.md)
- [llm/server/docs/deploy_usage_tutorial.md](llm/server/docs/deploy_usage_tutorial.md)
- [llm/server/docs/general_model_inference.md](llm/server/docs/general_model_inference.md)
- [llm/server/docs/static_models.md](llm/server/docs/static_models.md)
- [paddlenlp/experimental/transformers/__init__.py](paddlenlp/experimental/transformers/__init__.py)
- [paddlenlp/experimental/transformers/bloom/modeling.py](paddlenlp/experimental/transformers/bloom/modeling.py)
- [paddlenlp/experimental/transformers/chatglm/modeling.py](paddlenlp/experimental/transformers/chatglm/modeling.py)
- [paddlenlp/experimental/transformers/chatglm_v2/modeling.py](paddlenlp/experimental/transformers/chatglm_v2/modeling.py)
- [paddlenlp/experimental/transformers/deepseek_v2/modeling.py](paddlenlp/experimental/transformers/deepseek_v2/modeling.py)
- [paddlenlp/experimental/transformers/deepseek_v3/modeling.py](paddlenlp/experimental/transformers/deepseek_v3/modeling.py)
- [paddlenlp/experimental/transformers/fused_transformer_layers.py](paddlenlp/experimental/transformers/fused_transformer_layers.py)
- [paddlenlp/experimental/transformers/generation_utils.py](paddlenlp/experimental/transformers/generation_utils.py)
- [paddlenlp/experimental/transformers/gpt/modeling.py](paddlenlp/experimental/transformers/gpt/modeling.py)
- [paddlenlp/experimental/transformers/llama/modeling.py](paddlenlp/experimental/transformers/llama/modeling.py)
- [paddlenlp/experimental/transformers/mixtral/modeling.py](paddlenlp/experimental/transformers/mixtral/modeling.py)
- [paddlenlp/experimental/transformers/opt/modeling.py](paddlenlp/experimental/transformers/opt/modeling.py)
- [paddlenlp/experimental/transformers/proposers.py](paddlenlp/experimental/transformers/proposers.py)
- [paddlenlp/experimental/transformers/qwen/__init__.py](paddlenlp/experimental/transformers/qwen/__init__.py)
- [paddlenlp/experimental/transformers/qwen/modeling.py](paddlenlp/experimental/transformers/qwen/modeling.py)
- [paddlenlp/experimental/transformers/qwen2/modeling.py](paddlenlp/experimental/transformers/qwen2/modeling.py)
- [paddlenlp/experimental/transformers/qwen2_moe/modeling.py](paddlenlp/experimental/transformers/qwen2_moe/modeling.py)
- [paddlenlp/trl/llm_utils.py](paddlenlp/trl/llm_utils.py)

</details>



## Purpose and Scope

This document outlines PaddleNLP's inference and serving capabilities for language models. It covers the framework for running inference with different execution modes (dynamic, static, optimized inference), model optimization techniques, and deployment options. For information about model training, please refer to the [Training System](#3) page, and for details about the supported models, see the [Transformer Models Framework](#2) page.

## Inference Architecture Overview

PaddleNLP provides a comprehensive framework for efficient model inference with different execution modes and optimization techniques.

```mermaid
graph TD
    subgraph "Predictor Framework"
        BasePredictor["BasePredictor"]
        DygraphPredictor["DygraphPredictor"]
        StaticGraphPredictor["StaticGraphPredictor"] 
        InferencePredictor["InferencePredictorMixin"]
        BlockInferencePredictor["BlockInferencePredictorMixin"]
        
        BasePredictor --> DygraphPredictor
        BasePredictor --> StaticGraphPredictor
        BasePredictor --> InferencePredictor
        InferencePredictor --> BlockInferencePredictor
    end
    
    subgraph "Model Optimization"
        FusedTransformer["FusedMultiTransformer"]
        Quantization["Quantization"]
        FlashAttention["FlashAttention"]
        BlockAttention["BlockAttention"]
        SpeculativeDecoding["SpeculativeDecoding"]
        
        FusedTransformer --> FlashAttention
        FusedTransformer --> Quantization
        BlockInferencePredictor --> BlockAttention
        BlockInferencePredictor --> SpeculativeDecoding
    end
    
    subgraph "Generation System"
        GenerationModel["GenerationInferenceModel"]
        GenerationBlockModel["GenerationBlockInferenceModel"]
        GenerationAvxModel["GenerationAvxInferenceModel"]
        LogitsProcessor["LogitsProcessor"]
        
        GenerationModel --> LogitsProcessor
        GenerationModel --> GenerationBlockModel
    end
    
    BasePredictor --> GenerationModel
    InferencePredictor --> FusedTransformer
```

Sources: [llm/predict/predictor.py:227-304](). [paddlenlp/experimental/transformers/generation_utils.py:52-129](). [paddlenlp/experimental/transformers/fused_transformer_layers.py:83-97]()

### Predictor Framework

The Predictor Framework is built on a hierarchy of predictor classes that handle different execution modes:

```mermaid
classDiagram
    class BasePredictor {
        +__init__(config, tokenizer, model)
        +_preprocess(source)
        +_infer(inputs)
        +_postprocess(predictions)
        +predict(input_texts, return_tokens)
    }
    
    class DygraphPredictor {
        +__init__(config, tokenizer, model)
        +_infer(inputs)
        +stream_predict(inputs)
    }
    
    class StaticGraphPredictor {
        +__init__(config, tokenizer, model)
        +_preprocess(input_text)
        +_infer(inputs)
    }
    
    class InferencePredictorMixin {
        +__init__(config, tokenizer, model)
        +_preprocess(source)
        +_postprocess(predictions)
    }
    
    class StaticGraphInferencePredictor {
        +__init__(config, tokenizer, model)
        +_create_predictor(predictor_args)
        +_infer(inputs)
    }
    
    class DygraphInferencePredictor {
        +__init__(config, tokenizer, model)
        +_infer(inputs)
    }
    
    class BlockInferencePredictorMixin {
        +__init__(config, tokenizer, model)
    }
    
    BasePredictor <|-- DygraphPredictor
    BasePredictor <|-- StaticGraphPredictor
    BasePredictor <|-- InferencePredictorMixin
    InferencePredictorMixin <|-- StaticGraphInferencePredictor
    InferencePredictorMixin <|-- DygraphInferencePredictor
    InferencePredictorMixin <|-- BlockInferencePredictorMixin
```

#### BasePredictor

The `BasePredictor` class provides the foundation interface for all predictor implementations with a standard pipeline:

1. `_preprocess`: Converts input text to model inputs
2. `_infer`: Executes the model on processed inputs
3. `_postprocess`: Converts model outputs back to readable text
4. `predict`: Public method that runs the full pipeline

```python
def predict(self, input_texts: str | list[str], return_tokens=False):
    tokenized_source = self._preprocess(input_texts)
    predictions = self._infer(tokenized_source)
    decoded_predictions = self._postprocess(predictions, return_tokens=return_tokens)
    return decoded_predictions
```

Sources: [llm/predict/predictor.py:227-304]()

#### DygraphPredictor

`DygraphPredictor` implements inference using Paddle's dynamic graph mode, suitable for development and experimentation. It supports both standard generation and streaming output.

Key features:
- Direct use of Paddle models
- Support for streaming text generation
- Flexible for debugging and experimentation

Sources: [llm/predict/predictor.py:306-385]()

#### StaticGraphPredictor

`StaticGraphPredictor` implements inference using Paddle's static graph mode, optimized for production environments.

Key features:
- Better performance than dynamic graph
- Lower memory usage
- Better for production deployment

Sources: [llm/predict/predictor.py:387-438]()

#### Inference Predictors

The inference predictors (`InferencePredictorMixin`, `StaticGraphInferencePredictor`, `DygraphInferencePredictor`, `BlockInferencePredictorMixin`) provide optimized inference using custom operators for high-performance generation.

Key features:
- Use of optimized custom operators from `paddlenlp_ops`
- Support for advanced optimizations like fused transformers
- BlockInferencePredictorMixin adds block-wise attention for efficient memory usage

Sources: [llm/predict/predictor.py:441-797]()

### Model Optimization Techniques

PaddleNLP provides various techniques to optimize inference performance:

#### FusedTransformer

The FusedMultiTransformer module fuses operations in transformer layers to reduce memory access and improve throughput:

```mermaid
graph TD
    subgraph "FusedTransformer Classes"
        FMTBase["FusedMultiTransformerBase"]
        FMTPL["FusedMultiTransformerPostLayernorm"]
        FMTWOPL["FusedMultiTransformerWeightOnlyPostLayernorm"]
        FMTWO["FusedMultiTransformerWeightOnly"]
        FMTA8W8["FusedMultiTransformerA8W8"]
        FMTBlock["FusedBlockMultiTransformer"]
        FMTBlockWO["FusedBlockMultiTransformerWeightOnly"]
        FMTBlockA8W8["FusedBlockMultiTransformerA8W8"]
        FMTBlockFP8["FusedBlockMultiTransformerFP8"]
        
        FMTBase --> FMTPL
        FMTBase --> FMTWO
        FMTBase --> FMTA8W8
        FMTBase --> FMTBlock
        FMTPL --> FMTWOPL
        FMTBlock --> FMTBlockWO
        FMTBlock --> FMTBlockA8W8
        FMTBlock --> FMTBlockFP8
    end
```

Sources: [paddlenlp/experimental/transformers/fused_transformer_layers.py:83-97](), [paddlenlp/experimental/transformers/fused_transformer_layers.py:368-725]()

#### Quantization Options

Quantization reduces model precision to improve performance and reduce memory usage:

| Quantization Type | Description | Configuration Parameter |
|-------------------|-------------|-------------------------|
| Weight-Only INT8 | 8-bit integer quantization for weights | `--quant_type weight_only_int8` |
| Weight-Only INT4 | 4-bit integer quantization for weights | `--quant_type weight_only_int4` |
| A8W8 | 8-bit activation and weight quantization | `--quant_type a8w8` |
| A8W8C8 | 8-bit activation, weight, and cache quantization | `--quant_type a8w8c8` |
| FP8 | 8-bit floating point quantization | `--quant_type a8w8_fp8` or `--quant_type a8w8c8_fp8` |

Sources: [llm/predict/predictor.py:99-121](), [paddlenlp/experimental/transformers/llama/modeling.py:396-417]()

#### Attention Optimizations

PaddleNLP provides specialized attention implementations for improved performance:

| Optimization | Description | Configuration Parameter |
|--------------|-------------|-------------------------|
| Flash Attention | Memory-efficient attention implementation | `--use_flash_attention True` |
| Block Attention | Attention mechanism that processes blocks of tokens | `--block_attn True` |
| Append Attention | Efficiently handles appending new tokens | `--append_attn True` |
| Cache KV INT8 | Uses INT8 quantization for KV cache | `--cachekv_int8_type dynamic` or `--cachekv_int8_type static` |

Sources: [llm/predict/predictor.py:132-146](), [paddlenlp/experimental/transformers/fused_transformer_layers.py:24-43]()

#### Speculative Decoding

Speculative decoding techniques generate text faster by predicting multiple tokens at once:

| Method | Description | Configuration Parameters |
|--------|-------------|--------------------------|
| Inference with Reference | Uses n-gram matching to predict completions | `--speculate_method inference_with_reference --speculate_max_draft_token_num N --speculate_max_ngram_size M` |
| Eagle | Uses a small model to draft tokens for verification by main model | `--speculate_method eagle --draft_model_name_or_path PATH` |
| Multi-Token Prediction (MTP) | Predicts multiple tokens at once | `--speculate_method mtp --draft_model_name_or_path PATH` |

Sources: [llm/docs/predict/speculative_decoding.md:9-25](), [llm/predict/predictor.py:152-171]()

### Generation System

The Generation System provides the infrastructure for text generation with language models:

```mermaid
graph TD
    subgraph "Generation Base Classes"
        GM["GenerationMixin"]
        GIM["GenerationInferenceModel"]
        GBIM["GenerationBlockInferenceModel"]
        GAIM["GenerationAvxInferenceModel"]
        
        GM --> GIM
        GIM --> GBIM
        GM --> GAIM
    end
    
    subgraph "Model-Specific Implementations"
        L["LlamaForCausalLMInferenceModel"]
        Q["Qwen2ForCausalLMInferenceModel"]
        CG["ChatGLMForCausalLMInferenceModel"]
        M["MixtralForCausalLMInferenceModel"]
        
        GIM --> L
        GIM --> Q
        GIM --> CG
        GBIM --> M
    end
    
    subgraph "Generation Process"
        Sample["sample() method"]
        Processors["LogitsProcessors"]
        Decode["update_model_kwargs_for_generation()"]
        
        GIM --> Sample
        Sample --> Processors
        Sample --> Decode
    end
```

Sources: [paddlenlp/experimental/transformers/generation_utils.py:52-408]()

The `GenerationInferenceModel` class extends `GenerationMixin` to provide optimized generation capabilities:

- Handles different generation strategies (sampling, greedy search)
- Manages attention caching for efficient generation
- Supports various decoding strategies and parameters
- Provides streaming token output capability

Model-specific implementations inherit from these base classes to tailor generation for specific model architectures (Llama, Qwen, ChatGLM, etc.).

Sources: [paddlenlp/experimental/transformers/llama/modeling.py:121-380](), [paddlenlp/experimental/transformers/qwen2/modeling.py:90-266](), [paddlenlp/experimental/transformers/chatglm/modeling.py:44-116]() 

## Serving Architecture

PaddleNLP provides multiple options for deploying models as services:

```mermaid
graph TD
    subgraph "Model Deployment"
        DynamicDeployment["Dynamic Graph Deployment"]
        StaticDeployment["Static Graph Deployment<br/>(export_model.py)"]
    end
    
    subgraph "Serving Methods"
        FlaskServer["Flask Server<br/>(flask_server.py)"]
        GradioUI["Gradio UI Interface"]
        TritonServer["Triton-based Server"]
    end
    
    subgraph "Client Interfaces"
        RESTAPI["REST API"]
        GRPCAPI["gRPC API"]
        OpenAIAPI["OpenAI Compatible API"]
        WebUI["Web UI"]
    end
    
    DynamicDeployment --> FlaskServer
    StaticDeployment --> FlaskServer
    StaticDeployment --> TritonServer
    
    FlaskServer --> GradioUI
    FlaskServer --> RESTAPI
    FlaskServer --> OpenAIAPI
    
    TritonServer --> RESTAPI
    TritonServer --> GRPCAPI
    
    GradioUI --> WebUI
```

Sources: [llm/README.md:366-489](), [llm/server/docs/deploy_usage_tutorial.md:1-121]()

### Flask & Gradio UI Serving

The Flask & Gradio UI serving option provides a lightweight, easy-to-use deployment solution:

1. `flask_server.py`: Handles API requests and model inference
2. Gradio UI: Provides a web interface for interactive use
3. OpenAI-compatible API: Follows OpenAI's API structure for easy integration

Key features:
- Simple setup and configuration
- Suitable for development and small-scale deployment
- Interactive UI for demonstration and testing

Example deployment command:
```bash
python llm/predict/flask_server.py \
    --model_name_or_path Qwen/Qwen2.5-0.5B-Instruct \
    --port 8010 \
    --flask_port 8011 \
    --dtype float16
```

Sources: [llm/README.md:393-457]()

### Triton-based Serving

For production deployment, PaddleNLP provides a Triton-based serving solution:

Key features:
- High throughput and low latency
- Dynamic batching for efficient processing
- Streaming output capability
- Support for both HTTP and gRPC protocols
- Monitoring and metrics

Deployment workflow:
1. Export model using `export_model.py`
2. Configure server parameters
3. Start server with appropriate settings
4. Access via HTTP/gRPC API

Example deployment command:
```bash
# Export model first
python llm/predict/export_model.py \
    --model_name_or_path Qwen/Qwen2.5-0.5B-Instruct \
    --inference_model \
    --output_path ./inference \
    --dtype float16

# Deploy with Triton
export MODEL_PATH=${MODEL_PATH:-$PWD}
export model_name=${model_name:-"deepseek-ai/DeepSeek-R1-Distill-Llama-8B/weight_only_int8"}
docker run -i --rm  --gpus all --shm-size 32G --network=host --privileged --cap-add=SYS_PTRACE \
-v $MODEL_PATH:/models -e "model_name=${model_name}" \
-dit ccr-2vdh3abv-pub.cnc.bj.baidubce.com/paddlepaddle/paddlenlp:llm-serving-cuda124-cudnn9-v2.3 /bin/bash \
-c -ex 'start_server $model_name && tail -f /dev/null'
```

Sources: [llm/server/docs/deploy_usage_tutorial.md:42-121](), [llm/predict/export_model.py:1-102]()

## Performance Considerations

### Model Optimization Impact

The following optimizations can significantly improve inference performance:

| Optimization Technique | Performance Impact | Memory Impact | Use Case |
|------------------------|-------------------|---------------|----------|
| Weight-Only INT8 | 1.5-2x speedup | ~50% reduction | General deployment |
| Weight-Only INT4 | 2-3x speedup | ~75% reduction | Memory-constrained environments |
| A8W8 Quantization | 2-3x speedup | ~60% reduction | High-performance deployment |
| FP8 Quantization | 1.5-2x speedup | ~50% reduction | Accuracy-sensitive deployment |
| Flash Attention | 1.2-1.5x speedup | ~30% reduction | Long sequence generation |
| Block Attention | 1.3-1.8x speedup | ~40% reduction | Memory-efficient generation |
| Speculative Decoding | 2-4x speedup | Increased usage | Latency-sensitive applications |

Sources: [llm/README.md:319-334](), [llm/docs/predict/inference.md:15-22]()

### Serving Configuration

For optimal performance with Triton-based serving, consider these parameters:

| Parameter | Description | Recommendation |
|-----------|-------------|----------------|
| `BATCH_SIZE` | Maximum concurrent requests | Based on GPU memory, typically 32-128 |
| `BLOCK_BS` | KV cache block batch size | Set to 5-10 for A100, lower for less memory |
| `BLOCK_RATIO` | Block allocation ratio | 0.75 for balanced, lower for long outputs |
| `MP_NUM` | Model parallel degree | Number of GPUs for model parallelism |
| `DISABLE_STREAMING` | Disable token streaming | Enable (1) for throughput, disable (0) for latency |

Sources: [llm/server/docs/deploy_usage_tutorial.md:167-189](), [llm/server/docs/deploy_usage_tutorial.md:423-441]()

## End-to-End Workflow Examples

### Dynamic Graph Inference Example

```python
from llm.predict.predictor import PredictorArgument, DygraphPredictor
from paddlenlp.transformers import AutoTokenizer, AutoModelForCausalLM

# 1. Configure the predictor
args = PredictorArgument(
    model_name_or_path="Qwen/Qwen2.5-0.5B-Instruct",
    dtype="float16",
    max_length=100,
    top_p=0.7,
    temperature=0.95
)

# 2. Load tokenizer and model
tokenizer = AutoTokenizer.from_pretrained(args.model_name_or_path)
model = AutoModelForCausalLM.from_pretrained(
    args.model_name_or_path, 
    dtype=args.dtype
)

# 3. Create predictor and run inference
predictor = DygraphPredictor(args, tokenizer, model)
outputs = predictor.predict("Hello, how are you?")
print(outputs)
```

Sources: [llm/predict/predictor.py:227-385]()

### Static Graph Deployment Example

```bash
# 1. Export the model to static graph
python llm/predict/export_model.py \
    --model_name_or_path Qwen/Qwen2.5-0.5B-Instruct \
    --inference_model \
    --output_path ./inference \
    --dtype float16

# 2. Run static graph inference
python llm/predict/predictor.py \
    --model_name_or_path ./inference \
    --inference_model \
    --dtype float16 \
    --mode static
```

Sources: [llm/predict/export_model.py:1-102](), [llm/README.md:374-390]()

### Triton Serving Example

```bash
# 1. Start the server
export MODEL_DIR=${MODEL_DIR:-"/models"}
export MP_NUM=1
export CUDA_VISIBLE_DEVICES=0
export BATCH_SIZE=32
export BLOCK_BS=5
export SERVICE_HTTP_PORT=9965
start_server

# 2. Make a request
curl 127.0.0.1:9965/v1/chat/completions \
  -H 'Content-Type: application/json' \
  -d '{"text": "Hello, how are you?"}'
```

Sources: [llm/server/docs/deploy_usage_tutorial.md:206-230](), [llm/server/docs/deploy_usage_tutorial.md:258-294]()

## Conclusion

PaddleNLP's Inference and Serving system provides a comprehensive framework for deploying language models. By leveraging optimizations like quantization, fused operators, and efficient attention mechanisms, users can achieve significant performance improvements. The system supports both lightweight development deployments with Flask and Gradio UI, as well as high-performance production deployments with Triton-based serving.

For model-specific deployment guides, refer to:
- [LLaMA Inference Guide](#)
- [Qwen Inference Guide](#)
- [DeepSeek Inference Guide](#)
- [Mixtral Inference Guide](#)

Sources: [llm/docs/predict/inference.md:1-40](), [llm/server/docs/static_models.md:1-159]()

---

# Page: Predictor Framework

# Predictor Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [csrc/gpu/fused_rotary_position_encoding.cu](csrc/gpu/fused_rotary_position_encoding.cu)
- [csrc/gpu/get_position_ids_and_mask_encoder_batch.cu](csrc/gpu/get_position_ids_and_mask_encoder_batch.cu)
- [csrc/gpu/speculate_decoding_kernels/draft_model_kernels/draft_model_preprocess.cu](csrc/gpu/speculate_decoding_kernels/draft_model_kernels/draft_model_preprocess.cu)
- [llm/predict/export_model.py](llm/predict/export_model.py)
- [llm/predict/predictor.py](llm/predict/predictor.py)
- [paddlenlp/experimental/transformers/__init__.py](paddlenlp/experimental/transformers/__init__.py)
- [paddlenlp/experimental/transformers/bloom/modeling.py](paddlenlp/experimental/transformers/bloom/modeling.py)
- [paddlenlp/experimental/transformers/chatglm/modeling.py](paddlenlp/experimental/transformers/chatglm/modeling.py)
- [paddlenlp/experimental/transformers/chatglm_v2/modeling.py](paddlenlp/experimental/transformers/chatglm_v2/modeling.py)
- [paddlenlp/experimental/transformers/deepseek_v2/modeling.py](paddlenlp/experimental/transformers/deepseek_v2/modeling.py)
- [paddlenlp/experimental/transformers/deepseek_v3/modeling.py](paddlenlp/experimental/transformers/deepseek_v3/modeling.py)
- [paddlenlp/experimental/transformers/fused_transformer_layers.py](paddlenlp/experimental/transformers/fused_transformer_layers.py)
- [paddlenlp/experimental/transformers/generation_utils.py](paddlenlp/experimental/transformers/generation_utils.py)
- [paddlenlp/experimental/transformers/gpt/modeling.py](paddlenlp/experimental/transformers/gpt/modeling.py)
- [paddlenlp/experimental/transformers/llama/modeling.py](paddlenlp/experimental/transformers/llama/modeling.py)
- [paddlenlp/experimental/transformers/mixtral/modeling.py](paddlenlp/experimental/transformers/mixtral/modeling.py)
- [paddlenlp/experimental/transformers/opt/modeling.py](paddlenlp/experimental/transformers/opt/modeling.py)
- [paddlenlp/experimental/transformers/proposers.py](paddlenlp/experimental/transformers/proposers.py)
- [paddlenlp/experimental/transformers/qwen/__init__.py](paddlenlp/experimental/transformers/qwen/__init__.py)
- [paddlenlp/experimental/transformers/qwen/modeling.py](paddlenlp/experimental/transformers/qwen/modeling.py)
- [paddlenlp/experimental/transformers/qwen2/modeling.py](paddlenlp/experimental/transformers/qwen2/modeling.py)
- [paddlenlp/experimental/transformers/qwen2_moe/modeling.py](paddlenlp/experimental/transformers/qwen2_moe/modeling.py)
- [paddlenlp/trl/llm_utils.py](paddlenlp/trl/llm_utils.py)

</details>



The Predictor Framework is PaddleNLP's unified inference system for large language models (LLMs). It provides a set of classes and utilities for efficient model inference, with support for various optimizations including quantization, KV-caching, speculative decoding, and more. This framework bridges the gap between trained models and deployment-ready inference solutions, offering flexible options for both dynamic and static execution.

For information about model-specific optimization techniques, see [Model Optimization](#4.2), and for deployment solutions, see [Model Serving](#4.3).

## Architecture Overview

The Predictor Framework is built around a hierarchy of predictor classes that handle different inference scenarios. Each predictor implements a common interface while specializing in specific execution modes or optimizations.

```mermaid
classDiagram
    class BasePredictor {
        +tokenizer
        +model
        +config
        +_preprocess()
        +_infer()
        +_postprocess()
        +predict()
    }
    
    class DygraphPredictor {
        +_infer()
        +stream_predict()
    }
    
    class StaticGraphPredictor {
        +predictor
        +_preprocess()
        +_infer()
    }
    
    class InferencePredictorMixin {
        +cache_kvs
        +attention_mask
        +_preprocess()
        +_postprocess()
    }
    
    class DygraphInferencePredictor {
        +model
        +_infer()
    }
    
    class StaticGraphInferencePredictor {
        +predictor
        +_create_predictor()
        +_infer()
    }
    
    class BlockInferencePredictorMixin {
        +max_block_nums
        +block_size
        +k_quant_scales
        +v_quant_scales
    }
    
    BasePredictor <|-- DygraphPredictor
    BasePredictor <|-- StaticGraphPredictor
    BasePredictor <|.. InferencePredictorMixin
    InferencePredictorMixin <|-- DygraphInferencePredictor
    InferencePredictorMixin <|-- StaticGraphInferencePredictor
    BasePredictor <|.. BlockInferencePredictorMixin
```

Sources: [llm/predict/predictor.py:68-226](llm/predict/predictor.py:68-226), [llm/predict/predictor.py:227-306](llm/predict/predictor.py:227-306), [llm/predict/predictor.py:387-439](llm/predict/predictor.py:387-439), [llm/predict/predictor.py:441-670](llm/predict/predictor.py:441-670), [llm/predict/predictor.py:687-763](llm/predict/predictor.py:687-763), [llm/predict/predictor.py:765-795](llm/predict/predictor.py:765-795), [llm/predict/predictor.py:797-1544](llm/predict/predictor.py:797-1544)

## Predictor Classes

### BasePredictor

The `BasePredictor` serves as the foundation for all predictors, defining the core interface and common functionality.

```python
class BasePredictor:
    def __init__(self, config: PredictorArgument, tokenizer: PretrainedTokenizer = None, model: PretrainedModel = None):
        # Initialize configuration, tokenizer, and model
        
    def _preprocess(self, source):
        # Transform input text to model-compatible format
        
    def _infer(self, inputs):
        # Run inference with the model (abstract method)
        
    def _postprocess(self, predictions, return_tokens=False):
        # Convert model outputs back to text
        
    def predict(self, input_texts: str | list[str], return_tokens=False):
        # End-to-end prediction pipeline
```

The `BasePredictor` handles:
- Initializing the tokenizer and model
- Managing configuration for generation
- Preparing inputs in the correct format
- Converting model outputs back to human-readable text

Sources: [llm/predict/predictor.py:227-303](llm/predict/predictor.py:227-303)

### DygraphPredictor

The `DygraphPredictor` implements inference using Paddle's dynamic graph mode, which is more flexible but typically slower than static graph execution.

```python
class DygraphPredictor(BasePredictor):
    def __init__(self, config: PredictorArgument, tokenizer: PretrainedTokenizer = None, model: PretrainedModel = None, **kwargs):
        # Initialize with dynamic graph model
        
    @paddle.no_grad()
    def _infer(self, inputs: dict[str, paddle.Tensor]):
        # Execute model in dynamic graph mode
        
    def stream_predict(self, inputs: dict[str, paddle.Tensor]):
        # Support streaming output for chat interfaces
```

Key features:
- Uses Paddle's dynamic graph execution
- Supports streaming generation with `TextIteratorStreamer`
- Easier to debug compared to static graph

Sources: [llm/predict/predictor.py:306-385](llm/predict/predictor.py:306-385)

### StaticGraphPredictor

The `StaticGraphPredictor` uses Paddle's static graph inference API for better performance.

```python
class StaticGraphPredictor(BasePredictor):
    def __init__(self, config: PredictorArgument, tokenizer: PretrainedTokenizer = None, model: PretrainedModel = None, **kwargs):
        # Initialize with static graph inference config
        
    def _preprocess(self, input_text: str | list[str]):
        # Format inputs for static graph
        
    def _infer(self, inputs: dict[str, np.ndarray]):
        # Execute with Paddle Inference API
```

Key features:
- Uses Paddle's inference API for improved performance
- Operates on compiled static graph
- Supports both GPU and CPU inference

Sources: [llm/predict/predictor.py:387-438](llm/predict/predictor.py:387-438)

### Inference-Optimized Predictors

For more advanced inference scenarios, the framework provides specialized predictors:

#### InferencePredictorMixin

A mixin class that adds optimized inference capabilities:
- Pre-allocates cache for key-value pairs
- Handles different attention mask formats for various model architectures
- Manages position offsets and custom routing

Sources: [llm/predict/predictor.py:441-670](llm/predict/predictor.py:441-670)

#### DygraphInferencePredictor & StaticGraphInferencePredictor

These classes combine the inference optimizations with either dynamic or static graph execution:

```python
class DygraphInferencePredictor(InferencePredictorMixin):
    def __init__(self, config: PredictorArgument, tokenizer: PretrainedTokenizer = None, model: PretrainedModel = None, **kwargs):
        # Initialize with inference-optimized model
        
    @paddle.no_grad()
    def _infer(self, inputs: dict[str, paddle.Tensor]):
        # Execute with optimized cache handling
```

```python
class StaticGraphInferencePredictor(InferencePredictorMixin):
    def __init__(self, config: PredictorArgument, tokenizer: PretrainedTokenizer = None, model: PretrainedModel = None, **kwargs):
        # Initialize with static graph and inference optimizations
        
    def _create_predictor(self, predictor_args: PredictorArgument):
        # Create optimized static graph predictor
        
    @paddle.no_grad()
    def _infer(self, inputs):
        # Execute with Paddle Inference API and optimized operators
```

Sources: [llm/predict/predictor.py:765-795](llm/predict/predictor.py:765-795), [llm/predict/predictor.py:687-763](llm/predict/predictor.py:687-763)

#### BlockInferencePredictorMixin

For memory-efficient processing of longer sequences:

```python
class BlockInferencePredictorMixin(BasePredictor):
    def __init__(self, config: PredictorArgument, tokenizer: PretrainedTokenizer = None, model: PretrainedModel = None):
        # Initialize with block-based inference configuration
        
    # Methods for managing blocked attention and KV cache
```

This mixin implements block-based attention and KV-caching mechanisms, which are essential for processing very long sequences efficiently.

Sources: [llm/predict/predictor.py:797-861](llm/predict/predictor.py:797-861)

## Inference Workflow

The inference process follows a consistent pattern across all predictor types:

```mermaid
flowchart TD
    A["Input Text"] --> B["_preprocess()"]
    B --> C["Tokenized Inputs"]
    C --> D["_infer()"]
    D --> E["Model Outputs"]
    E --> F["_postprocess()"]
    F --> G["Generated Text"]
    
    subgraph "BasePredictor.predict()"
        B
        C
        D
        E
        F
    end
```

The workflow consists of these key steps:

1. **Preprocessing** - Converts input text to tokenized inputs suitable for the model
   - Handles tokenization with appropriate padding and truncation
   - Applies chat templates if provided
   - Formats attention masks and position IDs

2. **Inference** - Executes the model to generate predictions
   - Different for each predictor subclass
   - May involve dynamic or static graph execution
   - Manages key-value caching for efficient generation

3. **Postprocessing** - Converts model outputs to readable text
   - Decodes token IDs back to text
   - Handles special tokens removal
   - Returns tokens if requested

Sources: [llm/predict/predictor.py:257-303](llm/predict/predictor.py:257-303)

## Generation Configurations

The predictor framework supports a rich set of generation parameters through the `PredictorArgument` class:

```python
@dataclass
class PredictorArgument:
    model_name_or_path: str  # Model directory
    model_prefix: str = "model"  # Prefix name for static model
    src_length: int = None  # Max length of source text
    min_length: int = 1  # Min length for decoding
    max_length: int = 1024  # Max length for decoding
    top_k: int = 0  # Top-k parameter
    top_p: float = 0.7  # Top-p parameter
    temperature: float = 0.95  # Temperature
    repetition_penalty: float = 1.0  # Repetition penalty
    device: str = "gpu"  # Device type
    dtype: str = None  # Model dtype
    mode: str = "dynamic"  # Predictor type
    # ... and many more parameters for advanced features
```

These configuration options control both the model loading behavior and the generation strategies.

Sources: [llm/predict/predictor.py:68-191](llm/predict/predictor.py:68-191)

## Optimizations and Advanced Features

The Predictor Framework supports multiple optimization techniques to improve inference performance:

### Quantization

Supports various quantization approaches:
- Weight-only quantization (INT4, INT8)
- Activation and weight quantization (A8W8)
- Cache KV quantization (dynamic or static)

```python
# Example configuration for weight-only quantization
predictor_args = PredictorArgument(
    model_name_or_path="llama-7b-model",
    quant_type="weight_only_int8",
    dtype="float16"
)
```

Sources: [llm/predict/predictor.py:99-106](llm/predict/predictor.py:99-106), [paddlenlp/experimental/transformers/llama/modeling.py:400-418](paddlenlp/experimental/transformers/llama/modeling.py:400-418)

### Speculative Decoding

Implements various speculative decoding strategies for faster generation:
- Inference with reference
- Eagle method
- Other draft model techniques

```python
# Example configuration for speculative decoding
predictor_args = PredictorArgument(
    model_name_or_path="llama-7b-model",
    speculate_method="eagle",
    speculate_max_draft_token_num=5,
    draft_model_name_or_path="llama-7b-draft"
)
```

Sources: [llm/predict/predictor.py:152-170](llm/predict/predictor.py:152-170), [paddlenlp/experimental/transformers/proposers.py:35-227](paddlenlp/experimental/transformers/proposers.py:35-227)

### CPU Optimizations with AVX

For CPU-based inference, supports AVX instructions:

```python
# Example configuration for AVX-optimized CPU inference
predictor_args = PredictorArgument(
    model_name_or_path="llama-7b-model",
    device="cpu",
    avx_model=True,
    avx_type="fp16"
)
```

Sources: [llm/predict/predictor.py:107-121](llm/predict/predictor.py:107-121), [paddlenlp/experimental/transformers/llama/modeling.py:98-128](paddlenlp/experimental/transformers/llama/modeling.py:98-128)

### Block Attention

For efficient processing of long sequences with limited memory:

```python
# Example configuration for block-based attention
predictor_args = PredictorArgument(
    model_name_or_path="llama-7b-model",
    block_attn=True,
    block_size=64
)
```

Sources: [llm/predict/predictor.py:130-131](llm/predict/predictor.py:130-131), [paddlenlp/experimental/transformers/generation_utils.py:409-555](paddlenlp/experimental/transformers/generation_utils.py:409-555)

## Model to Predictor Mapping

Different model architectures are mapped to specific optimized predictor implementations:

```mermaid
graph TD
    subgraph "Model Architectures"
        Llama["LlamaForCausalLM"]
        ChatGLM["ChatGLMForCausalLM"]
        Qwen["QWenForCausalLM"]
        Qwen2["Qwen2ForCausalLM"]
        Bloom["BloomForCausalLM"]
        Mixtral["MixtralForCausalLM"]
        Deepseek["DeepseekForCausalLM"]
        OPT["OPTForCausalLM"]
    end
    
    subgraph "Inference Models"
        LlamaInfer["LlamaInferenceModel"]
        ChatGLMInfer["ChatGLMForCausalLMInferenceModel"]
        QwenInfer["QWenForCausalLMInferenceModel"]
        Qwen2Infer["Qwen2ForCausalLMInferenceModel"]
        BloomInfer["BloomForCausalLMInferenceModel"]
        MixtralInfer["MixtralForCausalLMInferenceModel"]
        DeepseekInfer["DeepseekForCausalLMInferenceModel"]
        OPTInfer["OPTForCausalLMInferenceModel"]
    end
    
    subgraph "Predictor Modes"
        DyGraph["DygraphPredictor"]
        DyInf["DygraphInferencePredictor"]
        StaticGraph["StaticGraphPredictor"]
        StaticInf["StaticGraphInferencePredictor"]
        BlockInf["Block Inference"]
    end
    
    Llama --> LlamaInfer
    ChatGLM --> ChatGLMInfer
    Qwen --> QwenInfer
    Qwen2 --> Qwen2Infer
    Bloom --> BloomInfer
    Mixtral --> MixtralInfer
    Deepseek --> DeepseekInfer
    OPT --> OPTInfer
    
    LlamaInfer --> DyGraph
    LlamaInfer --> DyInf
    LlamaInfer --> StaticGraph
    LlamaInfer --> StaticInf
    LlamaInfer --> BlockInf
    
    ChatGLMInfer --> DyInf
    ChatGLMInfer --> StaticInf
    ChatGLMInfer --> BlockInf
    
    QwenInfer --> DyInf
    QwenInfer --> StaticInf
    
    Qwen2Infer --> DyInf
    Qwen2Infer --> StaticInf
    Qwen2Infer --> BlockInf
```

Each model architecture has specific inference implementations that work with various predictor types, depending on the model's architecture and supported optimizations.

Sources: [paddlenlp/experimental/transformers/llama/modeling.py:71-77](paddlenlp/experimental/transformers/llama/modeling.py:71-77), [paddlenlp/experimental/transformers/chatglm/modeling.py:44-44](paddlenlp/experimental/transformers/chatglm/modeling.py:44-44), [paddlenlp/experimental/transformers/qwen/modeling.py:45-45](paddlenlp/experimental/transformers/qwen/modeling.py:45-45), [paddlenlp/experimental/transformers/bloom/modeling.py:44-49](paddlenlp/experimental/transformers/bloom/modeling.py:44-49), [paddlenlp/experimental/transformers/mixtral/modeling.py:62-67](paddlenlp/experimental/transformers/mixtral/modeling.py:62-67), [paddlenlp/experimental/transformers/deepseek_v2/modeling.py:58-58](paddlenlp/experimental/transformers/deepseek_v2/modeling.py:58-58), [paddlenlp/experimental/transformers/opt/modeling.py:41-41](paddlenlp/experimental/transformers/opt/modeling.py:41-41)

## Usage Examples

### Basic Dynamic Graph Inference

```python
from llm.predict.predictor import PredictorArgument, DygraphPredictor
from paddlenlp.transformers import AutoTokenizer, AutoModelForCausalLM

# Initialize configuration
predictor_args = PredictorArgument(
    model_name_or_path="llama-7b-model",
    max_length=512,
    top_p=0.8,
    temperature=0.7,
    dtype="float16",
    device="gpu"
)

# Load tokenizer and model
tokenizer = AutoTokenizer.from_pretrained(predictor_args.model_name_or_path)
model = AutoModelForCausalLM.from_pretrained(
    predictor_args.model_name_or_path,
    dtype=predictor_args.dtype
)

# Create predictor
predictor = DygraphPredictor(predictor_args, tokenizer, model)

# Run inference
result = predictor.predict("Translate this to French: Hello, how are you?")
print(result)
```

### Optimized Static Graph Inference

```python
from llm.predict.predictor import PredictorArgument, StaticGraphInferencePredictor
from paddlenlp.transformers import AutoTokenizer, AutoInferenceModelForCausalLM

# Initialize configuration
predictor_args = PredictorArgument(
    model_name_or_path="llama-7b-model",
    max_length=512,
    top_p=0.8,
    temperature=0.7,
    dtype="float16",
    device="gpu",
    mode="static",
    inference_model=True
)

# Load tokenizer and model
tokenizer = AutoTokenizer.from_pretrained(predictor_args.model_name_or_path)
model = AutoInferenceModelForCausalLM.from_pretrained(
    predictor_args.model_name_or_path,
    dtype=predictor_args.dtype
)

# Create predictor
predictor = StaticGraphInferencePredictor(predictor_args, tokenizer, model)

# Run inference
result = predictor.predict("Translate this to French: Hello, how are you?")
print(result)
```

### Streaming Generation

```python
from llm.predict.predictor import PredictorArgument, DygraphPredictor
from paddlenlp.transformers import AutoTokenizer, AutoModelForCausalLM

# Initialize configuration
predictor_args = PredictorArgument(
    model_name_or_path="llama-7b-model",
    max_length=512,
    top_p=0.8,
    temperature=0.7,
    dtype="float16",
    device="gpu"
)

# Load tokenizer and model
tokenizer = AutoTokenizer.from_pretrained(predictor_args.model_name_or_path)
model = AutoModelForCausalLM.from_pretrained(
    predictor_args.model_name_or_path,
    dtype=predictor_args.dtype
)

# Create predictor
predictor = DygraphPredictor(predictor_args, tokenizer, model)

# Get streamer
streamer = predictor.stream_predict("Explain quantum computing in simple terms.")

# Read streaming output
for text in streamer:
    print(text, end="", flush=True)
```

Sources: [llm/predict/predictor.py:299-303](llm/predict/predictor.py:299-303), [llm/predict/predictor.py:363-384](llm/predict/predictor.py:363-384)

## Model Export

To deploy models for inference, you can export them to static graph format:

```python
from llm.predict.export_model import main as export_model

# Export model to static graph format
export_model()
```

The export process:
1. Creates an appropriate predictor based on configuration
2. Converts the model to static graph format
3. Saves the model, configuration, and tokenizer for deployment

This enables faster inference and integration with deployment frameworks.

Sources: [llm/predict/export_model.py:42-100](llm/predict/export_model.py:42-100)

## Integration with Generation Framework

The predictor framework integrates with PaddleNLP's generation framework, particularly through the `GenerationInferenceModel` and `GenerationBlockInferenceModel` classes:

```mermaid
graph TD
    subgraph "Generation Framework"
        GenMixin["GenerationMixin"]
        GenInf["GenerationInferenceModel"]
        GenBlockInf["GenerationBlockInferenceModel"]
        GenAvxInf["GenerationAvxInferenceModel"]
    end
    
    subgraph "Model Architecture"
        LlamaFCLM["LlamaForCausalLM"]
        ChatGLMFCLM["ChatGLMForCausalLM"]
        QwenFCLM["QwenForCausalLM"]
    end
    
    subgraph "Inference Models"
        LlamaIM["LlamaInferenceModel"]
        ChatGLMIM["ChatGLMInferenceModel"]
        QwenIM["QwenInferenceModel"]
    end
    
    GenMixin --> GenInf
    GenMixin --> GenBlockInf
    GenMixin --> GenAvxInf
    
    GenInf --> LlamaIM
    GenBlockInf --> LlamaIM
    GenAvxInf --> LlamaIM
    
    GenInf --> ChatGLMIM
    GenBlockInf --> ChatGLMIM
    
    GenInf --> QwenIM
    
    LlamaIM --> LlamaFCLM
    ChatGLMIM --> ChatGLMFCLM
    QwenIM --> QwenFCLM
```

These classes extend PaddleNLP's `GenerationMixin` class to provide optimized generation capabilities:

1. `GenerationInferenceModel`:
   - Implements efficient sampling for sequence generation
   - Handles KV caching for faster generation
   - Supports custom logits processors

2. `GenerationBlockInferenceModel`:
   - Extends inference capabilities with block-based attention
   - Optimizes memory usage for long-context generation
   - Supports both memory-efficient and high-throughput generation modes

3. `GenerationAvxInferenceModel`:
   - Specialized for CPU inference with AVX instructions
   - Optimizes computation for x86 architectures
   - Supports AVX-specific cache implementations

Sources: [paddlenlp/experimental/transformers/generation_utils.py:52-407](paddlenlp/experimental/transformers/generation_utils.py:52-407), [paddlenlp/experimental/transformers/generation_utils.py:409-739](paddlenlp/experimental/transformers/generation_utils.py:409-739)

## Supported Models

The predictor framework supports a wide range of model architectures, each with specific optimization strategies:

| Model Family | Inference Classes | Block Inference | Quantization Support | Speculative Decoding |
|--------------|-------------------|----------------|----------------------|----------------------|
| LLaMA        | LlamaInferenceModel, LlamaForCausalLMInferenceModel | ✓ | INT4, INT8, A8W8, FP8 | ✓ |
| ChatGLM      | ChatGLMForCausalLMInferenceModel | ✓ | INT4, INT8 | ✓ |
| Qwen         | QWenForCausalLMInferenceModel | ✓ | INT4, INT8 | ✓ |
| Qwen2        | Qwen2ForCausalLMInferenceModel | ✓ | INT4, INT8, A8W8 | ✓ |
| Bloom        | BloomForCausalLMInferenceModel | ✓ | INT4, INT8 | ✓ |
| Mixtral      | MixtralForCausalLMInferenceModel | ✓ | INT4, INT8, A8W8 | ✓ |
| Deepseek     | DeepseekForCausalLMInferenceModel | ✓ | INT4, INT8 | ✓ |
| OPT          | OPTForCausalLMInferenceModel | ✓ | INT4, INT8 | ✓ |

Each model family implements the appropriate predictor interfaces with model-specific optimizations.

Sources: [paddlenlp/experimental/transformers/__init__.py:15-26](paddlenlp/experimental/transformers/__init__.py:15-26), [paddlenlp/experimental/transformers/llama/modeling.py:71-77](paddlenlp/experimental/transformers/llama/modeling.py:71-77), [paddlenlp/experimental/transformers/qwen/modeling.py:45-45](paddlenlp/experimental/transformers/qwen/modeling.py:45-45), [paddlenlp/experimental/transformers/qwen2/modeling.py:68-73](paddlenlp/experimental/transformers/qwen2/modeling.py:68-73)

## Summary

The Predictor Framework provides a comprehensive solution for efficient LLM inference in PaddleNLP:

1. **Flexible Architecture**: Supports various execution modes (dynamic/static graph) and optimization strategies
2. **Optimized Performance**: Implements techniques like KV caching, quantization, and speculative decoding
3. **Model Support**: Works with a wide range of model architectures including LLaMA, ChatGLM, Qwen, Bloom, and more
4. **Deployment Ready**: Provides tools to export models for production deployment
5. **Streaming Capabilities**: Supports streaming generation for chat interfaces

This framework serves as the bridge between trained models and efficient deployment solutions, enabling both researchers and engineers to run inference with state-of-the-art performance.

---

# Page: Model Optimization

# Model Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [csrc/gpu/fused_rotary_position_encoding.cu](csrc/gpu/fused_rotary_position_encoding.cu)
- [csrc/gpu/get_position_ids_and_mask_encoder_batch.cu](csrc/gpu/get_position_ids_and_mask_encoder_batch.cu)
- [csrc/gpu/speculate_decoding_kernels/draft_model_kernels/draft_model_preprocess.cu](csrc/gpu/speculate_decoding_kernels/draft_model_kernels/draft_model_preprocess.cu)
- [docs/generate_model_list.py](docs/generate_model_list.py)
- [llm/docs/flashmask.md](llm/docs/flashmask.md)
- [llm/docs/torch2paddle.md](llm/docs/torch2paddle.md)
- [llm/predict/export_model.py](llm/predict/export_model.py)
- [llm/predict/predictor.py](llm/predict/predictor.py)
- [paddlenlp/experimental/transformers/__init__.py](paddlenlp/experimental/transformers/__init__.py)
- [paddlenlp/experimental/transformers/bloom/modeling.py](paddlenlp/experimental/transformers/bloom/modeling.py)
- [paddlenlp/experimental/transformers/chatglm/modeling.py](paddlenlp/experimental/transformers/chatglm/modeling.py)
- [paddlenlp/experimental/transformers/chatglm_v2/modeling.py](paddlenlp/experimental/transformers/chatglm_v2/modeling.py)
- [paddlenlp/experimental/transformers/deepseek_v2/modeling.py](paddlenlp/experimental/transformers/deepseek_v2/modeling.py)
- [paddlenlp/experimental/transformers/deepseek_v3/modeling.py](paddlenlp/experimental/transformers/deepseek_v3/modeling.py)
- [paddlenlp/experimental/transformers/fused_transformer_layers.py](paddlenlp/experimental/transformers/fused_transformer_layers.py)
- [paddlenlp/experimental/transformers/generation_utils.py](paddlenlp/experimental/transformers/generation_utils.py)
- [paddlenlp/experimental/transformers/gpt/modeling.py](paddlenlp/experimental/transformers/gpt/modeling.py)
- [paddlenlp/experimental/transformers/llama/modeling.py](paddlenlp/experimental/transformers/llama/modeling.py)
- [paddlenlp/experimental/transformers/mixtral/modeling.py](paddlenlp/experimental/transformers/mixtral/modeling.py)
- [paddlenlp/experimental/transformers/opt/modeling.py](paddlenlp/experimental/transformers/opt/modeling.py)
- [paddlenlp/experimental/transformers/proposers.py](paddlenlp/experimental/transformers/proposers.py)
- [paddlenlp/experimental/transformers/qwen/__init__.py](paddlenlp/experimental/transformers/qwen/__init__.py)
- [paddlenlp/experimental/transformers/qwen/modeling.py](paddlenlp/experimental/transformers/qwen/modeling.py)
- [paddlenlp/experimental/transformers/qwen2/modeling.py](paddlenlp/experimental/transformers/qwen2/modeling.py)
- [paddlenlp/experimental/transformers/qwen2_moe/modeling.py](paddlenlp/experimental/transformers/qwen2_moe/modeling.py)
- [paddlenlp/trl/llm_utils.py](paddlenlp/trl/llm_utils.py)

</details>



Model optimization in PaddleNLP focuses on improving inference performance, reducing memory consumption, and accelerating model execution for Large Language Models (LLMs). This page documents the key techniques and systems used to optimize model performance in PaddleNLP, particularly for inference scenarios.

For information on training optimization methods, see [Training System](#3).

## Overview of Optimization Techniques

PaddleNLP offers several approaches to model optimization, each addressing different aspects of model performance:

```mermaid
graph TD
    subgraph "PaddleNLP Model Optimization"
        FusedTrans["Fused Transformer Layers"]
        FlashAttn["Flash Attention & FlashMask"]
        BlockAttn["Block Attention"]
        Quant["Model Quantization"]
        CacheOpt["Cache KV Optimization"]
        SpecDec["Speculative Decoding"]
    end
    
    FusedTrans -->|"Optimizes"| ComputeEff["Compute Efficiency"]
    FlashAttn -->|"Optimizes"| MemoryUse["Memory Usage"]
    FlashAttn -->|"Optimizes"| ComputeEff
    BlockAttn -->|"Optimizes"| MemoryUse
    Quant -->|"Optimizes"| ModelSize["Model Size"]
    Quant -->|"Optimizes"| ComputeEff
    CacheOpt -->|"Optimizes"| MemoryUse
    SpecDec -->|"Optimizes"| InferSpeed["Inference Speed"]
```

Sources: [paddlenlp/experimental/transformers/fused_transformer_layers.py](https://github.com/PaddlePaddle/PaddleNLP/blob/develop/paddlenlp/experimental/transformers/fused_transformer_layers.py), [llm/predict/predictor.py](https://github.com/PaddlePaddle/PaddleNLP/blob/develop/llm/predict/predictor.py)

## Fused Transformer Layers

Fused transformer implementations combine multiple operations into optimized implementations, reducing memory transfers and improving computational efficiency.

```mermaid
graph TD
    subgraph "Fused Transformer Variants"
        FMTConfig["FusedMultiTransformerConfig"]
        FMTBase["FusedMultiTransformerBase"]
        FMTWO["FusedMultiTransformerWeightOnly"]
        FMTA8W8["FusedMultiTransformerA8W8"]
        FBT["FusedBlockMultiTransformer"]
        FBTWO["FusedBlockMultiTransformerWeightOnly"]
        FBTA8W8["FusedBlockMultiTransformerA8W8"]
        FBTFP8["FusedBlockMultiTransformerFP8"]
    end
    
    FMTConfig --> FMTBase
    FMTConfig --> FMTWO
    FMTConfig --> FMTA8W8
    FMTConfig --> FBT
    FMTConfig --> FBTWO
    FMTConfig --> FBTA8W8
    FMTConfig --> FBTFP8
```

Sources: [paddlenlp/experimental/transformers/fused_transformer_layers.py:83-97](https://github.com/PaddlePaddle/PaddleNLP/blob/develop/paddlenlp/experimental/transformers/fused_transformer_layers.py#L83-L97)

The `FusedMultiTransformerConfig` class provides a comprehensive configuration interface for these layers, with parameters for:

- Model architecture (embedding dimensions, number of heads, etc.)
- Quantization settings
- Layer normalization configuration
- Attention mechanisms
- Custom optimizations (MoE, Flash Attention, etc.)

Sources: [paddlenlp/experimental/transformers/fused_transformer_layers.py:208-366](https://github.com/PaddlePaddle/PaddleNLP/blob/develop/paddlenlp/experimental/transformers/fused_transformer_layers.py#L208-L366)

## Model Quantization

PaddleNLP supports multiple quantization methods to reduce model size and accelerate computation with minimal impact on model quality.

```mermaid
graph TD
    subgraph "Quantization Methods"
        WO["Weight-Only Quantization"]
        A8W8["Activation + Weight Quantization"]
        FP8["FP8 Quantization"]
        Cache["Cache KV Quantization"]
    end
    
    WO --> WOI4["INT4"]
    WO --> WOI8["INT8"]
    
    A8W8 --> A8W8Normal["A8W8 (Standard)"]
    A8W8 --> A8W8C8["A8W8C8 (with Cache Quant)"]
    
    FP8 --> FP8Normal["FP8 (Standard)"]
    FP8 --> FP8DynQ["FP8 Dynamic Quantization"]
    
    Cache --> CacheDyn["Dynamic Quantization"]
    Cache --> CacheStat["Static Quantization"]
```

Sources: [llm/predict/predictor.py:101-106](https://github.com/PaddlePaddle/PaddleNLP/blob/develop/llm/predict/predictor.py#L101-L106), [paddlenlp/experimental/transformers/llama/modeling.py:403-442](https://github.com/PaddlePaddle/PaddleNLP/blob/develop/paddlenlp/experimental/transformers/llama/modeling.py#L403-L442)

### Weight-Only Quantization

Weight-only quantization reduces model size by quantizing only the weight parameters to lower precision (INT4 or INT8) while keeping activations in FP16/BF16. This method is implemented in classes like `FusedMultiTransformerWeightOnly` and `FusedBlockMultiTransformerWeightOnly`.

### Activation + Weight Quantization (A8W8)

This approach quantizes both model weights and activations to 8-bit precision, providing greater memory savings and compute acceleration. The implementation in `FusedMultiTransformerA8W8` includes optional shift and smooth parameters to maintain accuracy.

### FP8 Quantization

FP8 quantization uses 8-bit floating point format instead of integer quantization, providing a balance between precision and efficiency.

### Cache KV Quantization

During inference, the Key-Value cache can consume significant memory, especially for long sequences. PaddleNLP supports quantizing this cache to INT8 precision, either dynamically during inference or using static quantization parameters.

Sources: [paddlenlp/experimental/transformers/generation_utils.py:430-473](https://github.com/PaddlePaddle/PaddleNLP/blob/develop/paddlenlp/experimental/transformers/generation_utils.py#L430-L473)

## Attention Optimizations

### FlashMask and Flash Attention

FlashMask is an optimization technique that provides efficient attention mask implementation, significantly reducing memory usage and computation time for attention operations. This is particularly important for long sequence processing.

Sources: [llm/docs/flashmask.md](https://github.com/PaddlePaddle/PaddleNLP/blob/develop/llm/docs/flashmask.md)

### Block Attention

Block attention processes data in blocks to optimize memory usage during inference. This is implemented in `FusedBlockMultiTransformer` and related classes.

```mermaid
graph TB
    subgraph "Block Attention"
        Input["Input Sequence"] --> Blocking["Block Division"]
        Blocking --> Process["Block Processing"]
        Process --> CacheBlock["Block-based KV Cache"]
        CacheBlock --> Output["Output Generation"]
    end
    
    subgraph "Memory Efficiency"
        CacheBlock --> ReducedMemory["Reduced Peak Memory"]
        CacheBlock --> ImprovedLocality["Improved Memory Locality"]
    end
```

Sources: [paddlenlp/experimental/transformers/fused_transformer_layers.py:797-849](https://github.com/PaddlePaddle/PaddleNLP/blob/develop/paddlenlp/experimental/transformers/fused_transformer_layers.py#L797-L849)

## Speculative Decoding

Speculative decoding accelerates text generation by predicting multiple tokens in a single pass, then verifying them. PaddleNLP supports several approaches:

1. **Draft Model Speculation**: Uses a smaller, faster model to predict tokens that the main model verifies
2. **Eagle-based Speculation**: A specialized prediction method for efficient multi-token generation
3. **Inference with Reference Proposer**: Leverages reference samples for faster generation

```mermaid
graph LR
    subgraph "Speculative Decoding Process"
        BaseModel["Base LLM"] --> Tokens["Generate Tokens"]
        DraftModel["Draft/Eagle Model"] --> DraftTokens["Predict Multiple Tokens"]
        DraftTokens --> Verification["Verify with Base Model"]
        Verification --> Accept["Accept Verified Tokens"]
        Accept --> Tokens
    end
```

Sources: [paddlenlp/experimental/transformers/proposers.py:15-29](https://github.com/PaddlePaddle/PaddleNLP/blob/develop/paddlenlp/experimental/transformers/proposers.py#L15-L29), [llm/predict/predictor.py:159-170](https://github.com/PaddlePaddle/PaddleNLP/blob/develop/llm/predict/predictor.py#L159-L170)

## Inference Predictor Framework

PaddleNLP provides a flexible predictor framework for optimized inference, with different implementations for various optimization combinations.

```mermaid
graph TD
    subgraph "Predictor Hierarchy"
        BasePredictor["BasePredictor"]
        BasePredictor --> DygraphPredictor["DygraphPredictor"]
        BasePredictor --> StaticGraphPredictor["StaticGraphPredictor"]
        BasePredictor --> InferencePredictor["InferencePredictorMixin"]
        BasePredictor --> BlockInferencePredictor["BlockInferencePredictorMixin"]
        
        InferencePredictor --> DygraphInference["DygraphInferencePredictor"]
        InferencePredictor --> StaticGraphInference["StaticGraphInferencePredictor"]
        
        BlockInferencePredictor --> BlockImplementations["Block-based Predictors"]
    end
```

Sources: [llm/predict/predictor.py:227-796](https://github.com/PaddlePaddle/PaddleNLP/blob/develop/llm/predict/predictor.py#L227-L796)

### Predictor Types

- **DygraphPredictor**: For dynamic graph execution, offering flexibility but less optimization
- **StaticGraphPredictor**: Uses static graph execution for better performance
- **InferencePredictorMixin**: Base for inference-optimized predictors with features like cache management
- **BlockInferencePredictorMixin**: Specializes in block-based attention for memory efficiency

Each predictor type handles the preprocessing, inference, and postprocessing steps with different optimization strategies.

## Generation Models

PaddleNLP implements optimized generation models for all major architectures:

```mermaid
graph TD
    subgraph "Generation Base Classes"
        GenInf["GenerationInferenceModel"]
        BlockGenInf["GenerationBlockInferenceModel"]
        AvxGenInf["GenerationAvxInferenceModel"]
    end
    
    subgraph "Model Implementations"
        GenInf --> LlamaInf["LlamaInferenceModel"]
        GenInf --> QwenInf["QWenInferenceModel"]
        GenInf --> ChatGLMInf["ChatGLMForCausalLMInferenceModel"]
        GenInf --> GPTInf["GPTInferenceModel"]
        
        BlockGenInf --> LlamaBlock["LlamaForCausalLMBlockInferenceModel"]
        BlockGenInf --> Qwen2Block["Qwen2ForCausalLMBlockInferenceModel"]
        BlockGenInf --> MixtralBlock["MixtralForCausalLMBlockInferenceModel"]
        
        AvxGenInf --> LlamaAvx["LlamaForCausalLMAvxInferenceModel"]
    end
```

Sources: [paddlenlp/experimental/transformers/generation_utils.py:52-407](https://github.com/PaddlePaddle/PaddleNLP/blob/develop/paddlenlp/experimental/transformers/generation_utils.py#L52-L407), [paddlenlp/experimental/transformers/__init__.py:15-26](https://github.com/PaddlePaddle/PaddleNLP/blob/develop/paddlenlp/experimental/transformers/__init__.py#L15-L26)

### Model-Specific Optimizations

Different model architectures have different optimization implementations:

- **LLaMA family**: Full range of optimizations including AVX for CPU
- **Qwen/Qwen2**: Multiple quantization options and block-based inference
- **ChatGLM**: Specialized attention mask handling
- **Mixtral**: MoE-specific optimizations for expert routing
- **DeepSeek**: Advanced RoPE implementation with scaling

Sources: [paddlenlp/experimental/transformers/llama/modeling.py](https://github.com/PaddlePaddle/PaddleNLP/blob/develop/paddlenlp/experimental/transformers/llama/modeling.py), [paddlenlp/experimental/transformers/qwen2/modeling.py](https://github.com/PaddlePaddle/PaddleNLP/blob/develop/paddlenlp/experimental/transformers/qwen2/modeling.py)

## Model Export and Deployment

PaddleNLP provides tools to export optimized models for deployment:

```python
predictor = create_predictor(predictor_args, model_args)
predictor.model.to_static(
    output_path,
    {
        "dtype": predictor_args.dtype,
        "export_precache": predictor_args.export_precache,
        "cachekv_int8_type": predictor_args.cachekv_int8_type,
        "speculate_method": predictor_args.speculate_method,
    },
)
```

Sources: [llm/predict/export_model.py:73-84](https://github.com/PaddlePaddle/PaddleNLP/blob/develop/llm/predict/export_model.py#L73-L84)

The exported models can be used with the appropriate predictor for inference:

```mermaid
graph TD
    subgraph "Model Export & Deployment Flow"
        OptModel["Optimized Model"] --> Export["Export to Static Graph"]
        Export --> SavedModel["Saved Model Files"]
        SavedModel --> Deploy["Deployment"]
        
        Deploy --> ServerDeployment["Server Deployment"]
        Deploy --> EdgeDeployment["Edge Deployment"]
        Deploy --> MobileDeployment["Mobile Deployment"]
    end
```

## Usage Considerations

When selecting optimization techniques, consider:

1. **Hardware constraints**: Some optimizations (like AVX) are hardware-specific
2. **Memory requirements**: Quantization reduces memory but may affect accuracy
3. **Sequence length**: Block attention and FlashMask are particularly beneficial for long sequences
4. **Model architecture**: Different models benefit from different optimizations
5. **Latency vs. throughput**: Some optimizations improve throughput at the cost of initial latency

## Conclusion

PaddleNLP's model optimization techniques provide a comprehensive toolkit for improving inference performance across a wide range of deployment scenarios. By combining these techniques appropriately, you can achieve significant speedups and memory savings while maintaining model quality.

Sources: [llm/predict/predictor.py](https://github.com/PaddlePaddle/PaddleNLP/blob/develop/llm/predict/predictor.py), [paddlenlp/experimental/transformers/fused_transformer_layers.py](https://github.com/PaddlePaddle/PaddleNLP/blob/develop/paddlenlp/experimental/transformers/fused_transformer_layers.py)

---

# Page: Model Serving

# Model Serving

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [csrc/gpu/fused_rotary_position_encoding.cu](csrc/gpu/fused_rotary_position_encoding.cu)
- [csrc/gpu/get_position_ids_and_mask_encoder_batch.cu](csrc/gpu/get_position_ids_and_mask_encoder_batch.cu)
- [csrc/gpu/speculate_decoding_kernels/draft_model_kernels/draft_model_preprocess.cu](csrc/gpu/speculate_decoding_kernels/draft_model_kernels/draft_model_preprocess.cu)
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
- [llm/predict/export_model.py](llm/predict/export_model.py)
- [llm/predict/predictor.py](llm/predict/predictor.py)
- [llm/server/README.md](llm/server/README.md)
- [llm/server/docs/deploy_usage_tutorial.md](llm/server/docs/deploy_usage_tutorial.md)
- [llm/server/docs/general_model_inference.md](llm/server/docs/general_model_inference.md)
- [llm/server/docs/static_models.md](llm/server/docs/static_models.md)
- [paddlenlp/experimental/transformers/__init__.py](paddlenlp/experimental/transformers/__init__.py)
- [paddlenlp/experimental/transformers/bloom/modeling.py](paddlenlp/experimental/transformers/bloom/modeling.py)
- [paddlenlp/experimental/transformers/chatglm/modeling.py](paddlenlp/experimental/transformers/chatglm/modeling.py)
- [paddlenlp/experimental/transformers/chatglm_v2/modeling.py](paddlenlp/experimental/transformers/chatglm_v2/modeling.py)
- [paddlenlp/experimental/transformers/deepseek_v2/modeling.py](paddlenlp/experimental/transformers/deepseek_v2/modeling.py)
- [paddlenlp/experimental/transformers/deepseek_v3/modeling.py](paddlenlp/experimental/transformers/deepseek_v3/modeling.py)
- [paddlenlp/experimental/transformers/fused_transformer_layers.py](paddlenlp/experimental/transformers/fused_transformer_layers.py)
- [paddlenlp/experimental/transformers/generation_utils.py](paddlenlp/experimental/transformers/generation_utils.py)
- [paddlenlp/experimental/transformers/gpt/modeling.py](paddlenlp/experimental/transformers/gpt/modeling.py)
- [paddlenlp/experimental/transformers/llama/modeling.py](paddlenlp/experimental/transformers/llama/modeling.py)
- [paddlenlp/experimental/transformers/mixtral/modeling.py](paddlenlp/experimental/transformers/mixtral/modeling.py)
- [paddlenlp/experimental/transformers/opt/modeling.py](paddlenlp/experimental/transformers/opt/modeling.py)
- [paddlenlp/experimental/transformers/proposers.py](paddlenlp/experimental/transformers/proposers.py)
- [paddlenlp/experimental/transformers/qwen/__init__.py](paddlenlp/experimental/transformers/qwen/__init__.py)
- [paddlenlp/experimental/transformers/qwen/modeling.py](paddlenlp/experimental/transformers/qwen/modeling.py)
- [paddlenlp/experimental/transformers/qwen2/modeling.py](paddlenlp/experimental/transformers/qwen2/modeling.py)
- [paddlenlp/experimental/transformers/qwen2_moe/modeling.py](paddlenlp/experimental/transformers/qwen2_moe/modeling.py)
- [paddlenlp/trl/llm_utils.py](paddlenlp/trl/llm_utils.py)

</details>



This page documents the model serving capabilities in PaddleNLP, which provides high-performance deployment solutions for large language models (LLMs). The system offers both local inference options and production-ready server deployment approaches with optimized performance for various hardware configurations.

For information about model optimization techniques like quantization, see [Model Optimization](#4.2). For details about the underlying predictor framework that powers inference, see [Predictor Framework](#4.1).

## Architecture Overview

The model serving system in PaddleNLP is designed with two primary deployment patterns:

1. **Local Inference**: Using the Predictor API for direct model inference
2. **Server Deployment**: Production-ready deployment with HTTP/gRPC endpoints

```mermaid
flowchart TB
    subgraph "Model Serving System"
        direction TB
        
        subgraph "Local Inference"
            Predictor["Predictor API"]
            DyGraph["Dynamic Graph\nInference"]
            StaticGraph["Static Graph\nInference"]
            Predictor --> DyGraph
            Predictor --> StaticGraph
        end
        
        subgraph "Server Deployment"
            FlaskServer["Flask Server"]
            TritonServer["Triton-based Server"]
            DockerDeploy["Docker Deployment"]
            
            FlaskServer --> DyGraph
            TritonServer --> StaticGraph
            DockerDeploy --> TritonServer
        end
        
        subgraph "Optimization Techniques"
            Quantization["Quantization\n(INT8/INT4/FP8)"]
            FlashAttn["Flash Attention"]
            Speculative["Speculative Decoding"]
            BlockAttn["Block Attention"]
            KVCache["KV Cache Optimization"]
        end
        
        Optimization["Optimization Techniques"] --> DyGraph
        Optimization["Optimization Techniques"] --> StaticGraph
        Optimization --> Quantization
        Optimization --> FlashAttn
        Optimization --> Speculative
        Optimization --> BlockAttn
        Optimization --> KVCache
    end
```

Sources: [llm/predict/predictor.py:1-795], [paddlenlp/experimental/transformers/generation_utils.py:1-400], [llm/server/docs/deploy_usage_tutorial.md:1-100]

## Predictor Types

PaddleNLP provides several predictor types to handle different inference needs:

| Predictor Type | Description | Use Case |
|----------------|-------------|----------|
| `DygraphPredictor` | Standard dynamic graph inference | Development and flexibility |
| `StaticGraphPredictor` | Standard static graph inference | Improved performance |
| `InferencePredictorMixin` | Base mixin for optimized inference | Common optimization utilities |
| `DygraphInferencePredictor` | Optimized dynamic graph inference | Better performance than standard dynamic |
| `StaticGraphInferencePredictor` | Optimized static graph inference | Production performance |
| `BlockInferencePredictorMixin` | Block attention optimizations | Advanced optimizations |

```mermaid
classDiagram
    class BasePredictor {
        +PredictorArgument config
        +PretrainedTokenizer tokenizer
        +PretrainedModel model
        +_preprocess(source)
        +_infer(inputs)
        +_postprocess(predictions)
        +predict(input_texts, return_tokens)
    }
    
    class DygraphPredictor {
        +_infer(inputs)
        +stream_predict(inputs)
    }
    
    class StaticGraphPredictor {
        +_preprocess(input_text)
        +_infer(inputs)
    }
    
    class InferencePredictorMixin {
        +cache_kvs
        +attention_mask
        +tgt_generation_mask
        +_preprocess(source)
        +_postprocess(predictions)
    }
    
    class DygraphInferencePredictor {
        +_infer(inputs)
    }
    
    class StaticGraphInferencePredictor {
        +_create_predictor(predictor_args)
        +_infer(inputs)
    }
    
    BasePredictor <|-- DygraphPredictor
    BasePredictor <|-- StaticGraphPredictor
    BasePredictor <|-- InferencePredictorMixin
    InferencePredictorMixin <|-- DygraphInferencePredictor
    InferencePredictorMixin <|-- StaticGraphInferencePredictor
```

Sources: [llm/predict/predictor.py:227-795]

## Local Inference

### Using Predictors

The Predictor framework provides a unified API for model inference with various optimization options. Here's how to use it for local inference:

```python
# Dynamic graph model inference
python ./predict/predictor.py --model_name_or_path Qwen/Qwen2.5-0.5B-Instruct --inference_model --dtype float16

# Static graph model inference (after export)
python ./predict/export_model.py --model_name_or_path Qwen/Qwen2.5-0.5B-Instruct --inference_model --output_path ./inference --dtype float16
python ./predict/predictor.py --model_name_or_path ./inference --inference_model --dtype "float16" --mode "static"
```

Key parameters for the predictor:
- `--inference_model`: Enables high-performance custom operators
- `--mode`: Selects between `dynamic` and `static` graph modes
- `--dtype`: Sets inference precision (float16, bfloat16, float32)
- `--quant_type`: Sets quantization type for weight-only quantization

Sources: [llm/README.md:365-388], [llm/predict/predictor.py:68-121]

### Export Process

To convert a dynamic graph model to a static graph for better inference performance:

```mermaid
flowchart LR
    Model["Dynamic Graph\nModel"] --> Export["export_model.py"]
    Export --> StaticModel["Static Graph\nModel Files\n- model.pdmodel\n- model.pdiparams"]
    StaticModel --> Predictor["StaticGraphPredictor\nor\nStaticGraphInferencePredictor"]
    Predictor --> Inference["Efficient\nInference"]
```

The export process captures the computation graph and optimizes it for inference, saving:
- Model structure (model.pdmodel)
- Model weights (model.pdiparams)
- Configuration and tokenizer files

Sources: [llm/predict/export_model.py:1-103], [llm/server/docs/deploy_usage_tutorial.md:59-71]

## Server Deployment

PaddleNLP supports two main approaches for server deployment:

1. **Flask & Gradio UI Server**: Simple development and testing deployment
2. **Triton-based Production Server**: High-performance production deployment

### Flask & Gradio UI Server

This provides a simple way to deploy models with a web UI and REST API:

```mermaid
flowchart TB
    User["User"] --> GradioUI["Gradio UI\n(port 8010)"]
    Client["API Client"] --> FlaskAPI["Flask API\n(port 8011)"]
    GradioUI --> DynamicPredictor["DygraphPredictor or\nDygraphInferencePredictor"]
    FlaskAPI --> DynamicPredictor
    DynamicPredictor --> Model["LLM Model"]
```

Deployment command:
```bash
python ./predict/flask_server.py \
    --model_name_or_path Qwen/Qwen2.5-0.5B-Instruct \
    --port 8010 \
    --flask_port 8011 \
    --dtype "float16"
```

This server provides both a Gradio UI and a Flask API that's compatible with the OpenAI API format.

Sources: [llm/README.md:392-465]

### Triton-based Production Server

For production deployment, PaddleNLP provides a high-performance serving solution based on NVIDIA Triton:

```mermaid
flowchart TB
    Client["HTTP/gRPC Client"] --> Server["Triton Server"]
    Server --> BatchScheduler["Continuous Batch\nScheduler"]
    BatchScheduler --> CacheManager["KV Cache\nManager"]
    CacheManager --> ModelBackend["Paddle Inference\nBackend"]
    ModelBackend --> QuantizedModel["Optimized\nStatic Graph Model"]
```

Key features:
- Continuous batching for high throughput
- HTTP/gRPC endpoints
- Streaming token output
- Configurable for different hardware and model sizes

Deployment command:
```bash
export MODEL_PATH=/path/to/model
export model_name="deepseek-ai/DeepSeek-R1-Distill-Llama-8B/weight_only_int8"
docker run -i --rm --gpus all --shm-size 32G --network=host --privileged \
-v $MODEL_PATH:/models -e "model_name=${model_name}" \
-dit ccr-2vdh3abv-pub.cnc.bj.baidubce.com/paddlepaddle/paddlenlp:llm-serving-cuda124-cudnn9-v2.3 \
/bin/bash -c -ex 'start_server $model_name && tail -f /dev/null'
```

Sources: [llm/server/docs/deploy_usage_tutorial.md:1-122], [llm/server/README.md:1-50]

## Advanced Optimization Techniques

### Speculative Decoding

Speculative decoding significantly reduces inference latency by predicting multiple tokens at once:

```mermaid
flowchart LR
    Input["Input Prompt"] --> BaseModel["Base Model"]
    Input --> DraftModel["Draft Model\n(smaller, faster)"]
    DraftModel -->|"Predict k tokens"| DraftTokens["Draft Tokens"]
    BaseModel -->|"Verify draft tokens"| Accepted["Accepted Tokens"]
    DraftTokens --> Accepted
    Accepted --> Output["Output Sequence"]
```

PaddleNLP supports several speculative decoding methods:
- **inference_with_reference**: Uses n-gram matching from the prompt
- **MTP (Multi-Token Prediction)**: Uses a specialized draft model
- **eagle**: Advanced draft model approach

Usage example:
```bash
python predictor.py --model_name_or_path meta-llama/Llama-2-7b-chat --inference_model \
  --dtype float16 --speculate_method inference_with_reference \
  --speculate_max_draft_token_num 5 --speculate_max_ngram_size 2
```

Sources: [llm/docs/predict/speculative_decoding.md:1-200]

### Block Attention and KV Cache Optimization

```mermaid
flowchart TB
    subgraph "Traditional KV Cache"
        Traditional["Fixed Size\nper Sequence"]
    end
    
    subgraph "Block Attention"
        BlockKV["Block-based\nKV Cache"]
        BlockAllocation["Dynamic Block\nAllocation"]
        BlockReuse["Block Reuse"]
        
        BlockKV --> BlockAllocation
        BlockKV --> BlockReuse
    end
    
    subgraph "Cache Optimizations"
        INT8Cache["INT8 KV Cache"]
        FP8Cache["FP8 KV Cache"]
        AppendAttn["Append Attention"]
    end
    
    Traditional --> BlockKV
    BlockKV --> INT8Cache
    BlockKV --> FP8Cache
    BlockKV --> AppendAttn
```

Key optimizations:
- **Block Attention**: Divides KV cache into reusable blocks for better memory utilization
- **Append Attention**: Optimizes attention computation for newly generated tokens
- **KV Cache Quantization**: Reduces memory footprint through INT8 or FP8 quantization

Sources: [paddlenlp/experimental/transformers/fused_transformer_layers.py:50-120], [llm/predict/predictor.py:797-853]

## Supported Models and Hardware

PaddleNLP's model serving system supports a wide range of models and hardware configurations:

### Supported Models

| Model Family | Examples |
|--------------|----------|
| LLaMA | LLaMA-2, LLaMA-3, LLaMA-3.1 |
| Qwen | Qwen-1.5, Qwen-2, Qwen-2.5 |
| DeepSeek | DeepSeek-V2, DeepSeek-V3, DeepSeek-R1 |
| ChatGLM | ChatGLM-2, ChatGLM-3 |
| Mixtral | Mixtral-8x7B, Mixtral-8x22B |
| Baichuan | Baichuan-2 |
| Bloom | Bloom series models |

### Hardware Support

| Hardware | Supported Features |
|----------|-------------------|
| NVIDIA A100/H100 | All optimizations including FP8 |
| NVIDIA A10/A30/L20 | Most optimizations |
| NVIDIA V100/T4 | Basic optimizations, Block-Attn |
| CPU (x86) | AVX optimizations |
| Other hardware | XPU, NPU, GCU with varying optimization levels |

Sources: [llm/server/docs/static_models.md:1-50], [llm/docs/predict/inference.md:26-35]

## Configuration Parameters

The model serving system offers numerous configuration options:

### Predictor Arguments

Key arguments for the predictor include:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `model_name_or_path` | Path to model or HF model name | Required |
| `model_prefix` | Prefix name of static model | "model" |
| `src_length` | Max length of source text | None |
| `max_length` | Max length for decoding | 1024 |
| `top_k` | top-k parameter for generation | 0 |
| `top_p` | top-p parameter for generation | 0.7 |
| `temperature` | Temperature parameter | 0.95 |
| `repetition_penalty` | Repetition penalty | 1.0 |
| `dtype` | Model dtype (float16, bfloat16, etc.) | None |
| `mode` | Predictor type (dynamic, static) | "dynamic" |
| `inference_model` | Whether to use InferenceModel | False |
| `quant_type` | Quantization type | "" |
| `batch_size` | Batch size for inference | 1 |
| `use_flash_attention` | Whether to use flash attention | False |
| `block_attn` | Whether to use block attention | False |
| `append_attn` | Whether to use append attention | False |
| `speculate_method` | Speculative decoding method | None |

Sources: [llm/predict/predictor.py:68-121]

### Server Deployment Parameters

For Triton-based server deployment:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `MP_NUM` | Model parallel degree | 1 |
| `CUDA_VISIBLE_DEVICES` | GPUs to use | "0" |
| `SERVICE_HTTP_PORT` | HTTP service port | 9965 |
| `SERVICE_GRPC_PORT` | gRPC service port | 8811 |
| `BATCH_SIZE` | Max batch size | 50 |
| `BLOCK_BS` | Block size for KV cache | 50 |
| `BLOCK_RATIO` | Ratio for block allocation | 0.75 |
| `MAX_SEQ_LEN` | Max input sequence length | 8192 |
| `MAX_DEC_LEN` | Max output length | 1024 |

Sources: [llm/server/docs/deploy_usage_tutorial.md:147-421]

## Client Usage Examples

### REST API Usage

```python
import requests
import json

url = "http://127.0.0.1:9965/v1/chat/completions"
data = {
    "text": "Hello, how are you?",
    "max_dec_len": 64,
    "stream": True,
}

response = requests.post(url, json=data, stream=True)
for line in response.iter_lines():
    print(json.loads(line))
```

### OpenAI Compatible API

```python
from openai import OpenAI

client = OpenAI(
    api_key="EMPTY",
    base_url="http://localhost:9965/v1/",
)

response = client.chat.completions.create(
    model="default",
    messages=[
        {"role": "user", "content": "PaddleNLP好厉害！这句话的感情色彩是？"}
    ],
    max_tokens=1024,
    stream=True,
)

for chunk in response:
    print(chunk.choices[0].delta.content, end="")
```

Sources: [llm/server/docs/deploy_usage_tutorial.md:258-380], [llm/README.md:429-465]

---

# Page: Taskflow API

# Taskflow API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [paddlenlp/taskflow/__init__.py](paddlenlp/taskflow/__init__.py)
- [paddlenlp/taskflow/dependency_parsing.py](paddlenlp/taskflow/dependency_parsing.py)
- [paddlenlp/taskflow/information_extraction.py](paddlenlp/taskflow/information_extraction.py)
- [paddlenlp/taskflow/knowledge_mining.py](paddlenlp/taskflow/knowledge_mining.py)
- [paddlenlp/taskflow/lexical_analysis.py](paddlenlp/taskflow/lexical_analysis.py)
- [paddlenlp/taskflow/models/dependency_parsing_model.py](paddlenlp/taskflow/models/dependency_parsing_model.py)
- [paddlenlp/taskflow/models/lexical_analysis_model.py](paddlenlp/taskflow/models/lexical_analysis_model.py)
- [paddlenlp/taskflow/named_entity_recognition.py](paddlenlp/taskflow/named_entity_recognition.py)
- [paddlenlp/taskflow/poetry_generation.py](paddlenlp/taskflow/poetry_generation.py)
- [paddlenlp/taskflow/pos_tagging.py](paddlenlp/taskflow/pos_tagging.py)
- [paddlenlp/taskflow/question_answering.py](paddlenlp/taskflow/question_answering.py)
- [paddlenlp/taskflow/sentiment_analysis.py](paddlenlp/taskflow/sentiment_analysis.py)
- [paddlenlp/taskflow/task.py](paddlenlp/taskflow/task.py)
- [paddlenlp/taskflow/taskflow.py](paddlenlp/taskflow/taskflow.py)
- [paddlenlp/taskflow/text_correction.py](paddlenlp/taskflow/text_correction.py)
- [paddlenlp/taskflow/text_generation.py](paddlenlp/taskflow/text_generation.py)
- [paddlenlp/taskflow/utils.py](paddlenlp/taskflow/utils.py)
- [paddlenlp/taskflow/word_segmentation.py](paddlenlp/taskflow/word_segmentation.py)
- [paddlenlp/transformers/ernie_ctm/configuration.py](paddlenlp/transformers/ernie_ctm/configuration.py)
- [tests/transformers/ernie_ctm/__init__.py](tests/transformers/ernie_ctm/__init__.py)

</details>



## Overview

Taskflow is a user-friendly API in PaddleNLP designed to simplify access to various NLP capabilities through a unified interface. It serves as a high-level abstraction layer that allows users to execute complex NLP tasks with minimal code while handling model loading, preprocessing, inference, and postprocessing internally.

Taskflow provides out-of-the-box solutions for common NLP tasks such as word segmentation, part-of-speech tagging, named entity recognition, sentiment analysis, dependency parsing, and more. The API is designed to be intuitive, requiring just a few lines of code to perform sophisticated NLP operations.

Sources: [paddlenlp/taskflow/taskflow.py:817-921](). [paddlenlp/taskflow/__init__.py:1-16]()

## Architecture

Taskflow follows a modular architecture with a centralized entry point that dispatches to task-specific implementations.

```mermaid
graph TD
    subgraph "Client Code"
        UserCode["User Code"]
    end

    subgraph "Taskflow API"
        TaskflowClass["Taskflow Class"]
        TaskInterface["Task Abstract Base Class"]
        
        subgraph "Task Implementations"
            WordTagTask["WordTagTask"]
            LacTask["LacTask"]
            UIETask["UIETask"]
            DDParserTask["DDParserTask"]
            SentaTask["SentaTask"]
            SkepTask["SkepTask"]
            UIESentaTask["UIESentaTask"]
            UIELLMTask["UIELLMTask"]
            Others["Other Tasks..."]
        end
        
        subgraph "Resources"
            ModelState["Model State"]
            Tokenizers["Tokenizers"]
            Vocabs["Vocabularies"]
            ConfigFiles["Configuration Files"]
        end
    end

    UserCode --> TaskflowClass
    TaskflowClass --> TaskInterface
    TaskInterface --> WordTagTask
    TaskInterface --> LacTask
    TaskInterface --> UIETask
    TaskInterface --> DDParserTask
    TaskInterface --> SentaTask
    TaskInterface --> SkepTask
    TaskInterface --> UIESentaTask
    TaskInterface --> UIELLMTask
    TaskInterface --> Others
    
    WordTagTask --> Resources
    LacTask --> Resources
    UIETask --> Resources
    DDParserTask --> Resources
    SentaTask --> Resources
    SkepTask --> Resources
    UIESentaTask --> Resources
    UIELLMTask --> Resources
    Others --> Resources
```

Sources: [paddlenlp/taskflow/taskflow.py:817-921](), [paddlenlp/taskflow/task.py:34-558]()

## Core Components

### Taskflow Class

The `Taskflow` class is the primary entry point for users. It initializes the appropriate task implementation based on the specified task name and model.

```mermaid
classDiagram
    class Taskflow {
        +__init__(task, model, mode, device_id, from_hf_hub, **kwargs)
        +__call__(*inputs, **kwargs)
        +help()
        +tasks()
        +from_segments(*inputs)
        +interactive_mode(max_turn)
        +set_schema(schema)
        +set_argument(argument)
    }
```

Key methods:
- `__init__`: Initializes the task with specified parameters
- `__call__`: The main method for processing inputs
- `help()`: Displays usage information for the task
- `tasks()`: Returns a list of available tasks
- `set_schema()`: Sets the schema for tasks that support it (e.g., information extraction)

Sources: [paddlenlp/taskflow/taskflow.py:818-927]()

### Task Base Class

The `Task` abstract base class defines the interface that all task implementations must follow.

```mermaid
classDiagram
    class Task {
        <<abstract>>
        #_model
        #_tokenizer
        #_task_path
        +__init__(model, task, priority_path, **kwargs)
        +__call__(*args, **kwargs)
        +help()
        #_construct_model(model)*
        #_construct_tokenizer(model)*
        #_preprocess(inputs, padding, add_special_tokens)*
        #_run_model(inputs)*
        #_postprocess(inputs)*
        #_construct_input_spec()*
    }
```

Key abstract methods that task implementations must override:
- `_construct_model`: Builds the inference model
- `_construct_tokenizer`: Initializes the tokenizer
- `_preprocess`: Transforms raw text to model inputs
- `_run_model`: Executes the model with the inputs
- `_postprocess`: Converts model outputs to user-friendly results

Sources: [paddlenlp/taskflow/task.py:34-558]()

## Task Execution Flow

When a Taskflow instance is called with input text, it executes the following pipeline:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant TF as "Taskflow Instance"
    participant Task as "Task Implementation"
    participant Model as "Model"
    
    User->>TF: __call__(inputs)
    TF->>Task: __call__(inputs)
    Task->>Task: _preprocess(inputs)
    Note over Task: Convert raw text to model inputs
    Task->>Model: _run_model(processed_inputs)
    Note over Model: Execute model inference
    Model-->>Task: model_outputs
    Task->>Task: _postprocess(model_outputs)
    Note over Task: Convert model outputs to results
    Task-->>TF: results
    TF-->>User: formatted_results
```

Sources: [paddlenlp/taskflow/task.py:554-558]()

## Supported Tasks

Taskflow supports a wide range of NLP tasks, each with its own implementation and default models.

### Task Categories and Implementations

```mermaid
graph LR
    subgraph "Text Analysis"
        WordSeg["word_segmentation"]
        POS["pos_tagging"]
        NER["ner"]
        DP["dependency_parsing"]
        SA["sentiment_analysis"]
        TC["text_classification"]
        ZSTC["zero_shot_text_classification"]
    end
    
    subgraph "Information Extraction"
        IE["information_extraction"]
        KM["knowledge_mining"]
        QA["question_answering"]
        TS["text_summarization"]
        QG["question_generation"]
        DOC["document_intelligence"]
    end
    
    subgraph "Text Generation"
        TG["text2text_generation"]
        PG["poetry_generation"]
        CG["code_generation"]
        TCor["text_correction"]
        DL["dialogue"]
    end
    
    subgraph "Feature Extraction"
        FE["feature_extraction"]
        FMask["fill_mask"]
    end
```

Sources: [paddlenlp/taskflow/taskflow.py:48-744]()

### Task Implementations Table

| Task Name | Primary Implementation | Main Purpose |
|-----------|------------------------|-------------|
| word_segmentation | SegLACTask, SegJiebaTask, SegWordTagTask | Split text into words |
| pos_tagging | POSTaggingTask | Assign part-of-speech tags |
| ner | NERWordTagTask, NERLACTask | Identify named entities |
| dependency_parsing | DDParserTask | Parse sentence structure |
| sentiment_analysis | SentaTask, SkepTask, UIESentaTask | Analyze sentiment |
| information_extraction | UIETask, UIELLMTask, GPTask | Extract structured information |
| knowledge_mining | WordTagTask, NPTagTask | Extract knowledge entities |
| text_correction | CSCTask | Correct text errors |
| text_similarity | TextSimilarityTask | Calculate text similarity |
| text_classification | TextClassificationTask | Classify text |
| question_answering | QuestionAnsweringTask | Answer questions |
| text_generation | ChatGLMTask | Generate text |
| dialogue | DialogueTask | Handle conversational interactions |

Sources: [paddlenlp/taskflow/taskflow.py:48-744]()

## Task Registration System

The Taskflow API employs a registration system to map task names to their implementations, models, and default configurations. This is implemented through a dictionary structure in the `taskflow.py` file.

```mermaid
graph TD
    subgraph "Task Registration"
        TASKS["TASKS Dictionary"]
        TaskEntry["Task Entry"]
        Models["Models"]
        Default["Default Settings"]
        TaskClass["Task Class"]
        TaskFlag["Task Flag"]
    end
    
    TASKS --> TaskEntry
    TaskEntry --> Models
    TaskEntry --> Default
    Models --> TaskClass
    Models --> TaskFlag
```

Example of task registration for `dependency_parsing`:

```python
"dependency_parsing": {
    "models": {
        "ddparser": {
            "task_class": DDParserTask,
            "task_flag": "dependency_parsing-biaffine",
        },
        "ddparser-ernie-1.0": {
            "task_class": DDParserTask,
            "task_flag": "dependency_parsing-ernie-1.0",
        },
        "ddparser-ernie-gram-zh": {
            "task_class": DDParserTask,
            "task_flag": "dependency_parsing-ernie-gram-zh",
        },
    },
    "default": {
        "model": "ddparser",
    },
}
```

Sources: [paddlenlp/taskflow/taskflow.py:48-538]()

## Resource Management

Taskflow manages model resources through a unified system that downloads pre-trained models, vocabularies, and other necessary files.

```mermaid
graph TD
    subgraph "Resource Management"
        Task["Task Instance"]
        ResourceFiles["resource_files_names"]
        ResourceURLs["resource_files_urls"]
        CheckTask["_check_task_files()"]
        Download["download_file()"]
        TaskPath["_task_path"]
    end
    
    Task --> ResourceFiles
    Task --> ResourceURLs
    Task --> CheckTask
    CheckTask --> Download
    Download --> TaskPath
```

Each task implementation specifies required resources:

```python
resource_files_names = {
    "model_state": "model_state.pdparams",
    "vocab_file": "vocab.txt",
    "special_tokens_map": "special_tokens_map.json",
    "tokenizer_config": "tokenizer_config.json",
}
```

And their corresponding URLs:

```python
resource_files_urls = {
    "uie-base": {
        "model_state": [
            "https://bj.bcebos.com/paddlenlp/taskflow/information_extraction/uie_base_v1.1/model_state.pdparams",
            "47b93cf6a85688791699548210048085",
        ],
        # Other resources...
    }
}
```

Sources: [paddlenlp/taskflow/task.py:141-171](), [paddlenlp/taskflow/information_extraction.py:427-612]()

## Model and Tokenizer Construction

Taskflow dynamically constructs models and tokenizers based on the task and model specified:

```mermaid
graph TD
    subgraph "Model Construction Pipeline"
        TaskInit["Task.__init__()"]
        ConstructModel["_construct_model()"]
        ConstructTokenizer["_construct_tokenizer()"]
        CheckFiles["_check_task_files()"]
        GetInferenceModel["_get_inference_model()"]
        ConvertToStatic["_convert_dygraph_to_static()"]
    end
    
    TaskInit --> CheckFiles
    TaskInit --> ConstructTokenizer
    TaskInit --> GetInferenceModel
    GetInferenceModel --> ConstructModel
    GetInferenceModel --> ConvertToStatic
```

Example of model construction for `UIETask`:

```python
def _construct_model(self, model):
    """
    Construct the inference model for the predictor.
    """
    model_instance = UIE.from_pretrained(self._task_path)
    model_instance.eval()
    self._model = model_instance
```

Sources: [paddlenlp/taskflow/task.py:92-96](), [paddlenlp/taskflow/information_extraction.py:166-172]()

## Using Taskflow API

### Basic Usage

The Taskflow API is designed for simplicity. Here's how to use it:

```python
from paddlenlp import Taskflow

# Initialize a task
seg = Taskflow("word_segmentation")

# Process a single text
result = seg("这是一个测试句子")
print(result)  # ['这是', '一个', '测试', '句子']

# Process multiple texts
results = seg(["这是第一个句子", "这是第二个句子"])
print(results)  # [['这是', '第一个', '句子'], ['这是', '第二个', '句子']]
```

### Task-Specific Configurations

Many tasks support additional configurations:

```python
# Using a specific model
ner = Taskflow("ner", model="wordtag")

# Using a specific mode
seg = Taskflow("word_segmentation", mode="accurate")

# Setting batch size for processing
senta = Taskflow("sentiment_analysis", batch_size=2)

# Information extraction with schema
schema = [{'Person': ['Company', 'Position']}]
ie = Taskflow('information_extraction', schema=schema, model='uie-base')

# Setting device
senta = Taskflow("sentiment_analysis", device_id=0)  # Use GPU 0
```

Sources: [paddlenlp/taskflow/taskflow.py:816-927]()

## Error Handling and Edge Cases

The Taskflow API includes various error handling mechanisms:

1. Input validation to ensure inputs are in the expected format
2. Automatic splitting of long texts to fit model constraints
3. Resource checking and downloading when needed
4. Error messages for incompatible configurations

Example of input validation:

```python
def _check_input_text(self, inputs):
    """
    Check whether the input text meet the requirement.
    """
    inputs = inputs[0]
    if isinstance(inputs, str):
        if len(inputs) == 0:
            raise ValueError("Invalid inputs, input text should not be empty text, please check your input.")
        inputs = [inputs]
    elif isinstance(inputs, list):
        if not (isinstance(inputs[0], str) and len(inputs[0].strip()) > 0):
            raise TypeError(
                "Invalid inputs, input text should be list of str, and first element of list should not be empty text."
            )
    else:
        raise TypeError(
            "Invalid inputs, input text should be str or list of str, but type of {} found!".format(type(inputs))
        )
    return inputs
```

Sources: [paddlenlp/taskflow/task.py:421-439]()

## Advanced Features

### Schema-Based Information Extraction

For information extraction tasks, Taskflow supports schema-based extraction:

```python
schema = [{'Person': ['Company', 'Position']}]
ie = Taskflow('information_extraction', schema=schema)
ie('In 1997, Steve was excited to become the CEO of Apple.')
```

Implementation of schema tree building:

```mermaid
graph TD
    subgraph "Schema Management"
        SetSchema["set_schema()"]
        BuildTree["_build_tree()"]
        SchemaTree["SchemaTree"]
        MultiStagePredict["_multi_stage_predict()"]
    end
    
    SetSchema --> BuildTree
    BuildTree --> SchemaTree
    SchemaTree --> MultiStagePredict
```

Sources: [paddlenlp/taskflow/information_extraction.py:284-385](), [paddlenlp/taskflow/utils.py:154-255]()

### Custom Dictionaries

Some tasks support custom dictionaries for better performance:

```python
lac = Taskflow("lexical_analysis", user_dict="user_dict.txt")
```

Implementation of custom dictionary support:

```python
if self._user_dict:
    self._custom = Customization()
    self._custom.load_customization(self._user_dict)
else:
    self._custom = None
```

Sources: [paddlenlp/taskflow/lexical_analysis.py:114-118]()

## Adding New Tasks

To add a new task to Taskflow, developers need to:

1. Create a new task implementation class inheriting from `Task`
2. Override the required abstract methods
3. Register the task in the `TASKS` dictionary

Example of task registration:

```python
TASKS = {
    "new_task": {
        "models": {
            "model_name": {
                "task_class": NewTaskClass,
                "task_flag": "new_task-model_name",
            },
        },
        "default": {
            "model": "model_name",
        },
    },
    # Other tasks...
}
```

Sources: [paddlenlp/taskflow/taskflow.py:48-744]()

## Summary

Taskflow is a powerful and user-friendly API that simplifies access to a wide range of NLP capabilities. Its modular architecture, extensive task support, and resource management system make it an essential tool for NLP applications. The API's design focuses on ease of use without sacrificing functionality, allowing users to leverage sophisticated NLP models with minimal code.

---

# Page: Dataset Processing

# Dataset Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.readthedocs.yaml](.readthedocs.yaml)
- [docs/requirements.txt](docs/requirements.txt)
- [paddlenlp/datasets/cote.py](paddlenlp/datasets/cote.py)
- [paddlenlp/datasets/dataset.py](paddlenlp/datasets/dataset.py)
- [paddlenlp/datasets/seabsa16.py](paddlenlp/datasets/seabsa16.py)
- [paddlenlp/server/predictor.py](paddlenlp/server/predictor.py)
- [paddlenlp/taskflow/dialogue.py](paddlenlp/taskflow/dialogue.py)
- [paddlenlp/taskflow/multimodal_feature_extraction.py](paddlenlp/taskflow/multimodal_feature_extraction.py)
- [paddlenlp/taskflow/text_similarity.py](paddlenlp/taskflow/text_similarity.py)
- [paddlenlp/transformers/semantic_search/modeling.py](paddlenlp/transformers/semantic_search/modeling.py)
- [tests/dataset/test_iter_datasets.py](tests/dataset/test_iter_datasets.py)
- [tests/taskflow/test_text_similarity.py](tests/taskflow/test_text_similarity.py)

</details>



This page explains the dataset processing system in PaddleNLP, which provides flexible APIs for loading, transforming, and working with NLP datasets. The system supports both random-access (map-style) and sequential-access (iterable-style) datasets, along with various operations for data transformation and preprocessing.

Sources: [paddlenlp/datasets/dataset.py:44-44]()

## System Overview

PaddleNLP's dataset processing system is built around two main dataset classes and a flexible loading mechanism:

```mermaid
flowchart TD
    subgraph "Dataset Types"
        MapDataset["MapDataset\n(Random Access)"]
        IterDataset["IterDataset\n(Sequential Access)"]
    end
    
    subgraph "Dataset Loading"
        LoadDataset["load_dataset()"]
        DatasetBuilder["DatasetBuilder"]
        CustomDataset["Custom Reading Function"]
        HFDataset["Hugging Face Datasets"]
    end
    
    subgraph "Processing Operations"
        Map["map()"]
        Filter["filter()"] 
        Shard["shard()"]
    end
    
    LoadDataset --> |"Built-in datasets"| DatasetBuilder
    LoadDataset --> |"Custom function"| CustomDataset
    LoadDataset --> |"External library"| HFDataset
    
    DatasetBuilder --> |"lazy=False"| MapDataset
    DatasetBuilder --> |"lazy=True"| IterDataset
    CustomDataset --> |"Create"| MapDataset
    CustomDataset --> |"Create"| IterDataset
    HFDataset --> |"Convert"| MapDataset
    HFDataset --> |"Convert"| IterDataset
    
    MapDataset --> Map
    MapDataset --> Filter
    MapDataset --> Shard
    
    IterDataset --> Map
    IterDataset --> Filter
    IterDataset --> Shard
```

Sources: [paddlenlp/datasets/dataset.py:44-44](), [paddlenlp/datasets/dataset.py:154-185](), [paddlenlp/datasets/dataset.py:234-234](), [paddlenlp/datasets/dataset.py:400-400](), [paddlenlp/datasets/dataset.py:520-520]()

## Dataset Types

PaddleNLP provides two main types of datasets, each optimized for different use cases:

### MapDataset

`MapDataset` is a map-style dataset implementation that wraps data objects supporting the `__getitem__` and `__len__` methods. It provides random access to data samples via indexing and is suitable for scenarios where you need to:

- Access data samples randomly
- Support multi-process data loading
- Store the entire dataset in memory for faster access

```python
# Example: Creating a MapDataset
from paddlenlp.datasets import MapDataset
data = [{"text": "Hello, world!", "label": 1}, {"text": "PaddleNLP is great", "label": 0}]
dataset = MapDataset(data)
sample = dataset[0]  # Random access via indexing
```

Sources: [paddlenlp/datasets/dataset.py:236-397]()

### IterDataset

`IterDataset` is an iterable-style dataset that wraps objects implementing the `__iter__` method. It provides sequential access to data samples via iteration and is suitable for:

- Processing large datasets that don't fit in memory
- Stream-based data loading
- Online generation of data samples

```python
# Example: Creating an IterDataset
from paddlenlp.datasets import IterDataset
data_generator = ({"text": f"Sample {i}", "label": i % 2} for i in range(1000))
dataset = IterDataset(data_generator)
for sample in dataset:  # Sequential access via iteration
    process(sample)
```

Sources: [paddlenlp/datasets/dataset.py:400-517]()

### Comparison

| Feature | MapDataset | IterDataset |
|---------|------------|-------------|
| Access Pattern | Random (via indexing) | Sequential (via iteration) |
| Memory Usage | Stores all data in memory | Can stream data on-the-fly |
| Multi-processing | Fully supported | Limited support |
| Shuffling | Efficient | Requires materialization |
| Suitable For | Smaller datasets, random batch sampling | Large datasets, streaming processing |

Sources: [paddlenlp/datasets/dataset.py:236-517]()

## Loading Datasets

The `load_dataset` function is the primary entry point for loading datasets in PaddleNLP. It supports multiple data sources with a unified API.

```mermaid
flowchart TD
    Start["load_dataset()"] --> IsCustomFunc{"Is path_or_read_func\na function?"}
    
    IsCustomFunc -->|"Yes"| CustomMode["Custom Mode\nSimpleBuilder"]
    IsCustomFunc -->|"No"| ImportClass{"Try to import\ndataset class"}
    
    ImportClass -->|"Success"| BuiltInMode["Built-in Mode\nDatasetBuilder"]
    ImportClass -->|"Fail"| HFMode["HuggingFace Mode\nload_from_hf()"]
    
    CustomMode --> ReturnDataset["Return Dataset(s)"]
    BuiltInMode --> ReturnDataset
    HFMode --> ReturnDataset
    
    subgraph "Built-in Mode Details"
        BuiltInMode --> GetData["_get_data()\nDownload & prepare data"]
        GetData --> ReadData["_read()\nRead data into examples"]
        ReadData --> ConvertLabels["Convert labels to IDs"]
    end
    
    subgraph "Return Types"
        ReturnDataset --> MapDS["MapDataset"]
        ReturnDataset --> IterDS["IterDataset"]
        ReturnDataset --> DatasetTuple["DatasetTuple\n(multiple splits)"]
    end
```

Sources: [paddlenlp/datasets/dataset.py:154-233](), [paddlenlp/datasets/dataset.py:540-623]()

### Using Built-in Datasets

PaddleNLP provides many built-in datasets that can be loaded with a simple name reference:

```python
from paddlenlp.datasets import load_dataset

# Load a built-in dataset
train_ds, dev_ds, test_ds = load_dataset('glue', 'sst-2', splits=['train', 'dev', 'test'])

# Dataset with a specific configuration
train_ds = load_dataset('cote', 'dp', splits='train')
```

Built-in datasets are implemented using the `DatasetBuilder` class, which handles:
- Downloading and caching data files
- Reading and parsing the data
- Converting labels to indices
- Returning the appropriate dataset type

Sources: [paddlenlp/datasets/dataset.py:520-766](), [paddlenlp/datasets/cote.py:26-106](), [paddlenlp/datasets/seabsa16.py:26-100]()

### Using Custom Data

You can create datasets from custom data sources by providing a reading function:

```python
from paddlenlp.datasets import load_dataset

# Define a custom reading function
def read_custom_data():
    data = [{"text": f"Sample {i}", "label": i % 2} for i in range(100)]
    return data

# Load as MapDataset
map_ds = load_dataset(read_custom_data, lazy=False)

# Load as IterDataset
iter_ds = load_dataset(read_custom_data, lazy=True)
```

Sources: [paddlenlp/datasets/dataset.py:186-198](), [paddlenlp/datasets/dataset.py:769-788]()

### Using Hugging Face Datasets

PaddleNLP seamlessly integrates with Hugging Face's datasets library:

```python
from paddlenlp.datasets import load_dataset

# Load a dataset from Hugging Face
dataset = load_dataset('glue', 'mrpc')

# Load a dataset with specific splits
train_ds, test_ds = load_dataset('squad', splits=['train', 'test'])
```

When a dataset is not found in PaddleNLP's built-in datasets, it attempts to load it from Hugging Face and convert it to PaddleNLP's dataset format.

Sources: [paddlenlp/datasets/dataset.py:113-151](), [paddlenlp/datasets/dataset.py:203-206]()

## Dataset Processing Operations

Both `MapDataset` and `IterDataset` provide methods for data transformation and processing:

```mermaid
flowchart LR
    subgraph "MapDataset Operations"
        direction TB
        MapDS["MapDataset"] --> MapMap["map(fn, lazy, batched, num_workers)"]
        MapDS --> MapFilter["filter(fn, num_workers)"]
        MapDS --> MapShard["shard(num_shards, index, contiguous)"]
    end
    
    subgraph "IterDataset Operations"
        direction TB
        IterDS["IterDataset"] --> IterMap["map(fn)"]
        IterDS --> IterFilter["filter(fn)"]
        IterDS --> IterShard["shard(num_shards, index)"]
        IterDS --> IterSkip["skip(n)"]
    end
    
    subgraph "Pipeline Example"
        RawDS["Dataset"] --> |"1. Filter"| FilteredDS["Filtered Dataset"]
        FilteredDS --> |"2. Map"| ProcessedDS["Processed Dataset"] 
        ProcessedDS --> |"3. Shard"| ShardedDS["Sharded Dataset"]
    end
```

Sources: [paddlenlp/datasets/dataset.py:236-517]()

### Map Operation

The `map` operation applies a function to each example in the dataset:

```python
# Apply preprocessing to each example
def preprocess_fn(example):
    return {
        "input_ids": tokenizer(example["text"]),
        "labels": example["label"]
    }

# Apply to MapDataset
processed_dataset = dataset.map(preprocess_fn)

# Apply with batching for efficiency
batched_dataset = dataset.map(preprocess_fn, batched=True)

# Apply with multiprocessing for speed
parallel_dataset = dataset.map(preprocess_fn, num_workers=4)
```

For `MapDataset`, the `map` operation supports:
- Lazy mode: Transformations are applied on-demand
- Batched mode: Process multiple examples at once
- Multi-processing: Parallel processing across multiple workers

For `IterDataset`, the `map` operation is always lazy, applying the transformation as examples are iterated.

Sources: [paddlenlp/datasets/dataset.py:351-397](), [paddlenlp/datasets/dataset.py:506-517]()

### Filter Operation

The `filter` operation selects examples based on a predicate function:

```python
# Keep only examples with positive labels
def filter_fn(example):
    return example["label"] > 0

# Apply to dataset
filtered_dataset = dataset.filter(filter_fn)

# Apply with multiprocessing (MapDataset only)
parallel_filtered = dataset.filter(filter_fn, num_workers=4)
```

For `MapDataset`, filtering supports multi-processing for faster execution.
For `IterDataset`, filtering is applied lazily during iteration.

Sources: [paddlenlp/datasets/dataset.py:278-311](), [paddlenlp/datasets/dataset.py:465-477]()

### Shard Operation

The `shard` operation splits a dataset into parts for distributed training:

```python
# For worker 0 of 4
worker_dataset = dataset.shard(num_shards=4, index=0)
```

Both dataset types support different sharding strategies:
- `MapDataset`: Can use contiguous or modulo-based sharding
- `IterDataset`: Uses modulo-based sharding during iteration

Sources: [paddlenlp/datasets/dataset.py:313-349](), [paddlenlp/datasets/dataset.py:479-504](), [tests/dataset/test_iter_datasets.py:22-34]()

### Skip Operation (IterDataset Only)

The `IterDataset` provides a `skip` operation to skip the first N examples:

```python
# Skip the first 10 examples
skipped_dataset = iter_dataset.skip(10)
```

This is useful for resuming iteration or implementing pagination.

Sources: [paddlenlp/datasets/dataset.py:459-463](), [tests/dataset/test_iter_datasets.py:22-34]()

## Integration with Training and Applications

The dataset processing system integrates with other components in PaddleNLP:

```mermaid
flowchart TD
    subgraph "Dataset System"
        LoadDS["load_dataset()"]
        MapDS["MapDataset"]
        IterDS["IterDataset"]
    end
    
    subgraph "Training"
        Trainer["Trainer"]
        DataCollator["DataCollator"]
    end
    
    subgraph "Applications"
        Taskflow["Taskflow API"]
        TextSimilarity["TextSimilarityTask"]
        Dialogue["DialogueTask"]
        FeatureExtraction["MultimodalFeatureExtractionTask"]
    end
    
    LoadDS --> MapDS
    LoadDS --> IterDS
    
    MapDS --> |"batch_sampler"| Trainer
    IterDS --> |"batch_sampler"| Trainer
    
    MapDS --> DataCollator
    IterDS --> DataCollator
    
    MapDS --> Taskflow
    IterDS --> Taskflow
    
    Taskflow --> TextSimilarity
    Taskflow --> Dialogue
    Taskflow --> FeatureExtraction
    
    subgraph "Data Processing Functions"
        Pad["Pad"]
        Tuple["Tuple"]
        Tokenizer["Tokenizer"]
    end
    
    DataCollator --> Pad
    TextSimilarity --> Pad
    Dialogue --> Pad
    
    TextSimilarity --> Tuple
    Dialogue --> Tuple
```

Sources: [paddlenlp/taskflow/text_similarity.py:52-352](), [paddlenlp/taskflow/dialogue.py:54-370](), [paddlenlp/taskflow/multimodal_feature_extraction.py:61-464]()

### Text Similarity Processing

The Text Similarity task demonstrates how datasets are processed for specific applications:

```python
# From paddlenlp/taskflow/text_similarity.py
def _preprocess(self, inputs):
    """
    Transform the raw text to the model inputs, two steps involved:
       1) Transform the raw text to token ids.
       2) Generate the other model inputs from the raw text and token ids.
    """
    inputs = self._check_input_text(inputs)
    
    examples = []
    for data in inputs:
        text1, text2 = data[0], data[1]
        # Process text pair
        encoded_inputs = self._tokenizer(text=text1, text_pair=text2, max_length=self._max_length)
        examples.append((encoded_inputs["input_ids"], encoded_inputs["token_type_ids"]))

    # Batch examples
    batches = [examples[idx : idx + self._batch_size] for idx in range(0, len(examples), self._batch_size)]
    
    # Define batchify function using data processing operations
    batchify_fn = lambda samples, fn=Tuple(
        Pad(axis=0, pad_val=self._tokenizer.pad_token_id, dtype="int64"),  # input ids
        Pad(axis=0, pad_val=self._tokenizer.pad_token_type_id, dtype="int64"),  # token type ids
    ): [data for data in fn(samples)]
    
    outputs = {}
    outputs["data_loader"] = batches
    outputs["text"] = inputs
    self._batchify_fn = batchify_fn
    return outputs
```

This shows how raw text inputs are:
1. Validated and structured
2. Tokenized and encoded
3. Batched and padded
4. Processed with data operations like `Pad` and `Tuple`

Sources: [paddlenlp/taskflow/text_similarity.py:221-267]()

### Semantic Search

PaddleNLP provides specialized models for semantic search, which rely on dataset processing for working with text pairs:

```python
from paddlenlp.transformers import ErnieDualEncoder

# Create model for computing text embeddings
model = ErnieDualEncoder("rocketqa-zh-dureader-query-encoder", "rocketqa-zh-dureader-para-encoder")

# Get embeddings for semantic search
query_embedding = model.get_pooled_embedding(**tokenized_query_inputs)
title_embedding = model.get_pooled_embedding(**tokenized_title_inputs, is_query=False)

# Compute similarity
similarity = paddle.sum(query_embedding * title_embedding, axis=-1)
```

The `ErnieDualEncoder` class provides a framework for encoding queries and documents for retrieval tasks, while the `ErnieCrossEncoder` provides direct similarity scoring between text pairs.

Sources: [paddlenlp/transformers/semantic_search/modeling.py:53-229](), [paddlenlp/transformers/semantic_search/modeling.py:232-312]()

## Best Practices

Here are some recommendations for working with the dataset processing system:

1. **Choose the Right Dataset Type**
   - Use `MapDataset` for smaller datasets that fit in memory
   - Use `IterDataset` for large datasets or streaming scenarios

2. **Optimize Data Processing Pipelines**
   - Use `batched=True` with `map` for more efficient processing
   - Use `num_workers` to parallelize data processing
   - Apply heavier transformations late in the pipeline to minimize work

3. **Caching and Reuse**
   - Consider saving processed datasets to disk for reuse
   - Use `lazy=True` for initial exploration and `lazy=False` for training

4. **Memory Management**
   - For large datasets, process data in chunks
   - Use streaming with `IterDataset` to avoid OOM errors
   - Apply filtering early to reduce memory requirements

Sources: [paddlenlp/datasets/dataset.py:154-185](), [paddlenlp/datasets/dataset.py:351-397](), [paddlenlp/datasets/dataset.py:520-623]()

## Related Systems

- For information about training with datasets, see Training System (#3)
- For information about text generation functions, see Text Generation (#7)
- For information about using datasets with specific tasks, see Taskflow API (#5)

---

# Page: Text Generation

# Text Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [paddlenlp/generation/configuration_utils.py](paddlenlp/generation/configuration_utils.py)
- [paddlenlp/generation/utils.py](paddlenlp/generation/utils.py)
- [paddlenlp/transformers/auto/image_processing.py](paddlenlp/transformers/auto/image_processing.py)
- [paddlenlp/transformers/bart/modeling.py](paddlenlp/transformers/bart/modeling.py)
- [paddlenlp/transformers/convbert/modeling.py](paddlenlp/transformers/convbert/modeling.py)
- [paddlenlp/transformers/mbart/modeling.py](paddlenlp/transformers/mbart/modeling.py)
- [paddlenlp/transformers/t5/modeling.py](paddlenlp/transformers/t5/modeling.py)
- [paddlenlp/transformers/unified_transformer/modeling.py](paddlenlp/transformers/unified_transformer/modeling.py)
- [paddlenlp/transformers/unified_transformer/tokenizer.py](paddlenlp/transformers/unified_transformer/tokenizer.py)
- [paddlenlp/transformers/unimo/modeling.py](paddlenlp/transformers/unimo/modeling.py)
- [tests/transformers/bart/test_modeling.py](tests/transformers/bart/test_modeling.py)
- [tests/transformers/mbart/test_modeling.py](tests/transformers/mbart/test_modeling.py)
- [tests/transformers/t5/test_modeling.py](tests/transformers/t5/test_modeling.py)
- [tests/transformers/test_generation_utils.py](tests/transformers/test_generation_utils.py)
- [tests/transformers/unified_transformer/test_modeling.py](tests/transformers/unified_transformer/test_modeling.py)
- [tests/transformers/unimo/test_modeling.py](tests/transformers/unimo/test_modeling.py)

</details>



The Text Generation system in PaddleNLP provides a flexible framework for generating text with various language models. This page documents the core components, generation strategies, and configuration options available for text generation tasks.

The system handles automatic text generation for a wide variety of sequence generation models including BART, T5, Unified Transformer, UNIMO, and encoder-decoder models. For information about training language models, see [Training System](#3).

## Core Components

The text generation system is built around a central mixin class that can be included in model implementations to provide standardized generation capabilities.

```mermaid
graph TD
    subgraph "Core Generation Components"
        GenMixin["GenerationMixin"]
        GenConfig["GenerationConfig"]
        LogitsProc["LogitsProcessorList"]
        BeamScorer["BeamSearchScorer"]
        BeamHypo["BeamHypotheses"]
        StopCrit["StoppingCriteriaList"]
        Streamer["BaseStreamer"]
    end

    GenMixin --> GenConfig
    GenMixin --> LogitsProc
    GenMixin --> BeamScorer
    BeamScorer --> BeamHypo
    GenMixin --> StopCrit
    GenMixin --> Streamer

    subgraph "Decoding Strategies"
        GreedySearch["greedy_search()"]
        Sampling["sample()"]
        BeamSearch["beam_search()"]
        GroupBeamSearch["group_beam_search()"]
    end

    GenMixin --> GreedySearch
    GenMixin --> Sampling
    GenMixin --> BeamSearch
    GenMixin --> GroupBeamSearch

    subgraph "Logits Processors"
        MinLength["MinLengthLogitsProcessor"]
        RepPenalty["RepetitionPenaltyLogitsProcessor"]
        TopK["TopKProcess"]
        TopP["TopPProcess"]
        NoRepeatNGram["NoRepeatNGramLogitsProcessor"]
        ForcedBOS["ForcedBOSTokenLogitsProcessor"]
        ForcedEOS["ForcedEOSTokenLogitsProcessor"]
        HammingDiv["HammingDiversityLogitsProcessor"]
    end

    LogitsProc --> MinLength
    LogitsProc --> RepPenalty
    LogitsProc --> TopK
    LogitsProc --> TopP
    LogitsProc --> NoRepeatNGram
    LogitsProc --> ForcedBOS
    LogitsProc --> ForcedEOS
    LogitsProc --> HammingDiv
```

Sources: [paddlenlp/generation/utils.py:33-63](), [paddlenlp/generation/utils.py:318-580](), [paddlenlp/generation/configuration_utils.py:62-143]()

### GenerationMixin

The `GenerationMixin` class is the core component that provides text generation capabilities to model classes. It is designed to be inherited by model classes like `BartForConditionalGeneration`, `T5ForConditionalGeneration`, and `UnifiedTransformerLMHeadModel`.

The mixin provides the following key methods:

1. `generate()` - The main entry point for text generation that supports multiple decoding strategies
2. `greedy_search()` - Implementation of greedy decoding
3. `sample()` - Implementation of sampling-based decoding
4. `beam_search()` - Implementation of beam search decoding
5. `group_beam_search()` - Implementation of diverse beam search

These methods are supported by utility methods for preparing inputs, handling attention masks, updating model states, and processing outputs.

Sources: [paddlenlp/generation/utils.py:318-580](), [paddlenlp/generation/utils.py:608-3402]()

### Generation Configuration

Generation parameters are managed through the `GenerationConfig` class, which can be used to control various aspects of the generation process including maximum length, decoding strategy, and parameters specific to each strategy.

```mermaid
classDiagram
    class GenerationConfig {
        +max_new_tokens: int
        +min_new_tokens: int
        +max_length: int
        +min_length: int
        +early_stopping: bool
        +diversity_rate: float
        +temperature: float
        +top_k: int
        +top_p: float
        +repetition_penalty: float
        +length_penalty: float
        +no_repeat_ngram_size: int
        +forced_bos_token_id: int
        +forced_eos_token_id: int
        +num_beams: int
        +num_beam_groups: int
        +num_return_sequences: int
        +pad_token_id: int
        +bos_token_id: int
        +eos_token_id: int
        +decode_strategy: str
        +update(kwargs)
        +_get_generation_mode()
        +from_model_config(model_config)
    }
```

Sources: [paddlenlp/generation/configuration_utils.py:62-313]()

## Generation Strategies

PaddleNLP supports several text generation strategies, each with different characteristics and use cases.

```mermaid
graph TB
    subgraph "Generation Strategies"
        Generate["generate()"]
        
        subgraph "Decoding Methods"
            Greedy["greedy_search()"]
            Sample["sample()"]
            Beam["beam_search()"]
            GroupBeam["group_beam_search()"]
        end
        
        Generate --> Greedy
        Generate --> Sample
        Generate --> Beam
        Generate --> GroupBeam
        
        subgraph "GreedySearch"
            Direction1["Select token with highest probability at each step"]
            Det1["Deterministic output"]
            Fast1["Fast computation"]
            LessDiv1["Less diverse outputs"]
        end
        
        subgraph "Sampling"
            Direction2["Sample from probability distribution"]
            Rand2["Random/non-deterministic"]
            Temp2["Temperature parameter"]
            TopK2["Top-K filtering"]
            TopP2["Top-P/nucleus sampling"]
            MoreDiv2["More diverse outputs"]
        end
        
        subgraph "BeamSearch"
            Direction3["Track top-K sequences"]
            Breadth3["Explore multiple paths"]
            Score3["Score sequences"]
            LenPen3["Length penalty"]
            BetterQual3["Better quality on average"]
            SlowerComp3["Slower computation"]
        end
        
        subgraph "GroupBeamSearch"
            Direction4["Apply beam search with diversity"]
            Groups4["Multiple beam groups"]
            DivRate4["Diversity rate parameter"]
            MoreDiv4["More diverse outputs than regular beam search"]
        end
        
        Greedy --> Direction1
        Greedy --> Det1
        Greedy --> Fast1
        Greedy --> LessDiv1
        
        Sample --> Direction2
        Sample --> Rand2
        Sample --> Temp2
        Sample --> TopK2
        Sample --> TopP2
        Sample --> MoreDiv2
        
        Beam --> Direction3
        Beam --> Breadth3
        Beam --> Score3
        Beam --> LenPen3
        Beam --> BetterQual3
        Beam --> SlowerComp3
        
        GroupBeam --> Direction4
        GroupBeam --> Groups4
        GroupBeam --> DivRate4
        GroupBeam --> MoreDiv4
    end
```

Sources: [paddlenlp/generation/utils.py:608-843](), [tests/transformers/test_generation_utils.py:216-633]()

### Greedy Search

In greedy search, the model selects the token with the highest probability at each step. The implementation is in the `greedy_search()` method of `GenerationMixin`.

Key features:
- Deterministic output for the same input
- Fast computation
- Often produces repetitive text
- Limited exploration of possible sequences

Sources: [paddlenlp/generation/utils.py:608-843](), [tests/transformers/test_generation_utils.py:216-245]()

### Sampling

Sampling-based decoding selects tokens based on their probability distribution, introducing randomness into the generation process. The implementation is in the `sample()` method of `GenerationMixin`.

Key parameters:
- `temperature`: Controls the sharpness of the probability distribution (lower values make the distribution more peaked)
- `top_k`: Limits sampling to the top-k most probable tokens
- `top_p`: Limits sampling to the smallest set of tokens whose cumulative probability exceeds p (nucleus sampling)

This strategy often produces more diverse outputs compared to greedy search.

Sources: [paddlenlp/generation/utils.py:608-843](), [tests/transformers/test_generation_utils.py:266-318]()

### Beam Search

Beam search keeps track of the top-k most probable sequences at each step. The implementation is in the `beam_search()` method of `GenerationMixin`.

Key parameters:
- `num_beams`: Number of beams to maintain
- `num_return_sequences`: Number of sequences to return (must be ≤ `num_beams`)
- `length_penalty`: Penalty applied to longer sequences (> 0 favors longer sequences, < 0 favors shorter ones)
- `early_stopping`: Whether to stop when at least `num_beams` sequences have reached the EOS token

Beam search typically produces higher quality outputs than greedy search but is computationally more expensive.

Sources: [paddlenlp/generation/utils.py:608-843](), [tests/transformers/test_generation_utils.py:320-374]()

### Group Beam Search

Group beam search extends beam search by encouraging diversity between beam groups. The implementation is in the `group_beam_search()` method of `GenerationMixin`.

Key parameters:
- `num_beams`: Total number of beams
- `num_beam_groups`: Number of groups for diverse beam search
- `diversity_rate`: Strength of diversity penalty (higher values encourage more diversity)

This strategy is useful when you want to generate multiple diverse outputs.

Sources: [paddlenlp/generation/utils.py:608-843](), [tests/transformers/test_generation_utils.py:377-434]()

## Logits Processors

Logits processors modify the logits (raw model outputs) before token selection, enabling various controls over the generation process.

```mermaid
graph LR
    subgraph "Logits Processing Flow"
        ModelOutput["Raw Model Logits"] --> LogitsProcs["LogitsProcessorList"]
        LogitsProcs --> ModifiedLogits["Modified Logits"]
        ModifiedLogits --> TokenSelection["Token Selection Mechanism"]
    end

    subgraph "Logits Processors"
        MinLength["MinLengthLogitsProcessor"]
        RepPenalty["RepetitionPenaltyLogitsProcessor"]
        TopK["TopKProcess"]
        TopP["TopPProcess"]
        NoRepeat["NoRepeatNGramLogitsProcessor"]
        ForcedBOS["ForcedBOSTokenLogitsProcessor"]
        ForcedEOS["ForcedEOSTokenLogitsProcessor"]
        HammingDiv["HammingDiversityLogitsProcessor"]
    end

    LogitsProcs --> MinLength
    LogitsProcs --> RepPenalty
    LogitsProcs --> TopK
    LogitsProcs --> TopP
    LogitsProcs --> NoRepeat
    LogitsProcs --> ForcedBOS
    LogitsProcs --> ForcedEOS
    LogitsProcs --> HammingDiv
```

Sources: [paddlenlp/generation/utils.py:33-45](), [paddlenlp/generation/utils.py:364-410]()

The `LogitsProcessorList` class manages a list of logits processors that are applied sequentially during generation. Common processors include:

1. `MinLengthLogitsProcessor`: Prevents generation of EOS token before reaching minimum length
2. `RepetitionPenaltyLogitsProcessor`: Penalizes tokens that have appeared already to reduce repetition
3. `TopKProcess` and `TopPProcess`: Filter logits for top-k and nucleus sampling
4. `NoRepeatNGramLogitsProcessor`: Prevents repetition of n-grams
5. `ForcedBOSTokenLogitsProcessor` and `ForcedEOSTokenLogitsProcessor`: Force specific tokens at the beginning/end
6. `HammingDiversityLogitsProcessor`: Encourages diversity in group beam search

Sources: [paddlenlp/generation/utils.py:33-45](), [tests/transformers/test_generation_utils.py:97-146]()

## Usage Examples

### Basic Generation

To generate text with a pretrained model, you can use the `generate()` method:

```python
from paddlenlp.transformers import AutoTokenizer, AutoModelForCausalLM

# Load model and tokenizer
tokenizer = AutoTokenizer.from_pretrained("model-name")
model = AutoModelForCausalLM.from_pretrained("model-name")

# Tokenize input
inputs = tokenizer("Your input text here", return_tensors="pd")

# Generate
outputs = model.generate(**inputs)

# Decode
generated_text = tokenizer.decode(outputs[0], skip_special_tokens=True)
print(generated_text)
```

### Customizing Generation Parameters

You can customize generation by passing a `GenerationConfig` or specific parameters:

```python
from paddlenlp.generation import GenerationConfig

# Using a configuration object
generation_config = GenerationConfig(
    max_new_tokens=50,
    decode_strategy="beam_search",
    num_beams=5,
    top_k=50,
    top_p=0.95,
    repetition_penalty=1.2
)

outputs = model.generate(**inputs, generation_config=generation_config)

# Or directly passing parameters
outputs = model.generate(
    **inputs,
    max_new_tokens=50,
    decode_strategy="sampling",
    top_k=50,
    top_p=0.95
)
```

Sources: [paddlenlp/generation/utils.py:608-843](), [paddlenlp/transformers/bart/modeling.py:1775-1792]()

## Model Integration

Various models in PaddleNLP implement text generation capabilities by inheriting from the `GenerationMixin` class. The diagram below shows the relationship between model classes and generation components:

```mermaid
graph TD
    subgraph "GenerationMixin Core Components"
        GenMixin["GenerationMixin"]
        Generate["generate()"]
        GreedySearch["greedy_search()"]
        Sample["sample()"]
        BeamSearch["beam_search()"]
        GroupBeamSearch["group_beam_search()"]
    end

    GenMixin --> Generate
    Generate --> GreedySearch
    Generate --> Sample
    Generate --> BeamSearch
    Generate --> GroupBeamSearch

    subgraph "Model Implementation"
        BaseModel["PretrainedModel"]
        BartModel["BartForConditionalGeneration"]
        T5Model["T5ForConditionalGeneration"]
        UnifiedModel["UnifiedTransformerLMHeadModel"]
        UNIMOModel["UNIMOForConditionalGeneration"]
        MBartModel["MBartForConditionalGeneration"]
    end

    BaseModel --> BartModel
    BaseModel --> T5Model
    BaseModel --> UnifiedModel
    BaseModel --> UNIMOModel
    BaseModel --> MBartModel

    GenMixin --> BartModel
    GenMixin --> T5Model
    GenMixin --> UnifiedModel
    GenMixin --> UNIMOModel
    GenMixin --> MBartModel
```

Sources: [paddlenlp/transformers/bart/modeling.py:1775-1792](), [paddlenlp/transformers/t5/modeling.py:3400-3417](), [paddlenlp/transformers/unified_transformer/modeling.py:354-740](), [paddlenlp/transformers/unimo/modeling.py:334-717](), [paddlenlp/transformers/mbart/modeling.py:801-818]()

## Advanced Features

### Stopping Criteria

You can implement custom stopping criteria by inheriting from the `StoppingCriteria` class and passing a `StoppingCriteriaList` to the `generate()` method. This allows you to stop generation based on custom conditions.

Sources: [paddlenlp/generation/utils.py:46-50]()

### Streaming Generation

For generating text incrementally (e.g., for chat interfaces), you can use the `BaseStreamer` class to implement streaming generation. This is particularly useful for real-time applications.

Sources: [paddlenlp/generation/utils.py:51](), [paddlenlp/generation/utils.py:613-616]()

### Fast Generation

PaddleNLP provides optimized generation paths for some models using the `use_fast` parameter. This can significantly improve generation speed, especially for beam search.

Sources: [paddlenlp/generation/utils.py:769-842]()

## Summary

The Text Generation system in PaddleNLP provides a comprehensive framework for generating text with various strategies and customizations. Key components include:

1. `GenerationMixin`: Core class providing generation capabilities
2. Decoding strategies: Greedy search, sampling, beam search, and group beam search
3. `GenerationConfig`: Configuration class for controlling generation parameters
4. Logits processors: For modifying logits during generation
5. Integration with various model architectures

This flexibility allows users to optimize text generation for different use cases, balancing quality, diversity, and computational efficiency.

---

# Page: End-to-End Examples

# End-to-End Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [csrc/gpu/fused_rotary_position_encoding.cu](csrc/gpu/fused_rotary_position_encoding.cu)
- [csrc/gpu/get_position_ids_and_mask_encoder_batch.cu](csrc/gpu/get_position_ids_and_mask_encoder_batch.cu)
- [csrc/gpu/speculate_decoding_kernels/draft_model_kernels/draft_model_preprocess.cu](csrc/gpu/speculate_decoding_kernels/draft_model_kernels/draft_model_preprocess.cu)
- [llm/README.md](llm/README.md)
- [llm/application/distill/README.md](llm/application/distill/README.md)
- [llm/application/information_extraction/README.md](llm/application/information_extraction/README.md)
- [llm/application/information_extraction/doccano.md](llm/application/information_extraction/doccano.md)
- [llm/auto_parallel/run_finetune_auto.py](llm/auto_parallel/run_finetune_auto.py)
- [llm/config/llama/lora_argument.json](llm/config/llama/lora_argument.json)
- [llm/config/llama/pretrain_argument.yaml](llm/config/llama/pretrain_argument.yaml)
- [llm/config/llama/reft_argument.json](llm/config/llama/reft_argument.json)
- [llm/config/llama/sft_argument.json](llm/config/llama/sft_argument.json)
- [llm/config/qwen/emb_argument.json](llm/config/qwen/emb_argument.json)
- [llm/config/xlm_roberta/emb_argument.json](llm/config/xlm_roberta/emb_argument.json)
- [llm/docs/finetune.md](llm/docs/finetune.md)
- [llm/docs/predict/best_practices.md](llm/docs/predict/best_practices.md)
- [llm/docs/predict/deepseek.md](llm/docs/predict/deepseek.md)
- [llm/docs/predict/inference.md](llm/docs/predict/inference.md)
- [llm/docs/predict/installation.md](llm/docs/predict/installation.md)
- [llm/docs/predict/llama.md](llm/docs/predict/llama.md)
- [llm/docs/predict/mixtral.md](llm/docs/predict/mixtral.md)
- [llm/docs/predict/qwen.md](llm/docs/predict/qwen.md)
- [llm/docs/predict/speculative_decoding.md](llm/docs/predict/speculative_decoding.md)
- [llm/predict/export_model.py](llm/predict/export_model.py)
- [llm/predict/predictor.py](llm/predict/predictor.py)
- [llm/predict/reft_predictor.py](llm/predict/reft_predictor.py)
- [llm/run_embedding.py](llm/run_embedding.py)
- [llm/run_finetune.py](llm/run_finetune.py)
- [llm/run_pretrain.py](llm/run_pretrain.py)
- [llm/run_quantization.py](llm/run_quantization.py)
- [llm/server/README.md](llm/server/README.md)
- [llm/server/docs/deploy_usage_tutorial.md](llm/server/docs/deploy_usage_tutorial.md)
- [llm/server/docs/general_model_inference.md](llm/server/docs/general_model_inference.md)
- [llm/server/docs/static_models.md](llm/server/docs/static_models.md)
- [llm/tools/merge_lora_params.py](llm/tools/merge_lora_params.py)
- [llm/utils/argument.py](llm/utils/argument.py)
- [llm/utils/data.py](llm/utils/data.py)
- [paddlenlp/data/data_collator.py](paddlenlp/data/data_collator.py)
- [paddlenlp/datasets/embedding_dataset.py](paddlenlp/datasets/embedding_dataset.py)
- [paddlenlp/experimental/transformers/__init__.py](paddlenlp/experimental/transformers/__init__.py)
- [paddlenlp/experimental/transformers/bloom/modeling.py](paddlenlp/experimental/transformers/bloom/modeling.py)
- [paddlenlp/experimental/transformers/chatglm/modeling.py](paddlenlp/experimental/transformers/chatglm/modeling.py)
- [paddlenlp/experimental/transformers/chatglm_v2/modeling.py](paddlenlp/experimental/transformers/chatglm_v2/modeling.py)
- [paddlenlp/experimental/transformers/deepseek_v2/modeling.py](paddlenlp/experimental/transformers/deepseek_v2/modeling.py)
- [paddlenlp/experimental/transformers/deepseek_v3/modeling.py](paddlenlp/experimental/transformers/deepseek_v3/modeling.py)
- [paddlenlp/experimental/transformers/fused_transformer_layers.py](paddlenlp/experimental/transformers/fused_transformer_layers.py)
- [paddlenlp/experimental/transformers/generation_utils.py](paddlenlp/experimental/transformers/generation_utils.py)
- [paddlenlp/experimental/transformers/gpt/modeling.py](paddlenlp/experimental/transformers/gpt/modeling.py)
- [paddlenlp/experimental/transformers/llama/modeling.py](paddlenlp/experimental/transformers/llama/modeling.py)
- [paddlenlp/experimental/transformers/mixtral/modeling.py](paddlenlp/experimental/transformers/mixtral/modeling.py)
- [paddlenlp/experimental/transformers/opt/modeling.py](paddlenlp/experimental/transformers/opt/modeling.py)
- [paddlenlp/experimental/transformers/proposers.py](paddlenlp/experimental/transformers/proposers.py)
- [paddlenlp/experimental/transformers/qwen/__init__.py](paddlenlp/experimental/transformers/qwen/__init__.py)
- [paddlenlp/experimental/transformers/qwen/modeling.py](paddlenlp/experimental/transformers/qwen/modeling.py)
- [paddlenlp/experimental/transformers/qwen2/modeling.py](paddlenlp/experimental/transformers/qwen2/modeling.py)
- [paddlenlp/experimental/transformers/qwen2_moe/modeling.py](paddlenlp/experimental/transformers/qwen2_moe/modeling.py)
- [paddlenlp/peft/reft/__init__.py](paddlenlp/peft/reft/__init__.py)
- [paddlenlp/peft/reft/interventions.py](paddlenlp/peft/reft/interventions.py)
- [paddlenlp/peft/reft/modeling_utils.py](paddlenlp/peft/reft/modeling_utils.py)
- [paddlenlp/peft/reft/predict.py](paddlenlp/peft/reft/predict.py)
- [paddlenlp/quantization/quantization_config.py](paddlenlp/quantization/quantization_config.py)
- [paddlenlp/quantization/quantization_linear.py](paddlenlp/quantization/quantization_linear.py)
- [paddlenlp/quantization/quantization_utils.py](paddlenlp/quantization/quantization_utils.py)
- [paddlenlp/trainer/argparser.py](paddlenlp/trainer/argparser.py)
- [paddlenlp/transformers/contrastive_loss.py](paddlenlp/transformers/contrastive_loss.py)
- [paddlenlp/transformers/embedding_utils.py](paddlenlp/transformers/embedding_utils.py)
- [paddlenlp/transformers/xlm_roberta/modeling.py](paddlenlp/transformers/xlm_roberta/modeling.py)
- [paddlenlp/trl/embedding_trainer.py](paddlenlp/trl/embedding_trainer.py)
- [paddlenlp/trl/llm_utils.py](paddlenlp/trl/llm_utils.py)
- [paddlenlp/trl/model_config.py](paddlenlp/trl/model_config.py)
- [paddlenlp/utils/__init__.py](paddlenlp/utils/__init__.py)
- [paddlenlp/utils/memory_utils.py](paddlenlp/utils/memory_utils.py)
- [tests/fixtures/llm/mora.yaml](tests/fixtures/llm/mora.yaml)
- [tests/llm/test_mora.py](tests/llm/test_mora.py)
- [tests/llm/test_reft.py](tests/llm/test_reft.py)
- [tests/peft/test_mora.py](tests/peft/test_mora.py)
- [tests/trainer/test_argparser.py](tests/trainer/test_argparser.py)

</details>



This page provides practical examples demonstrating how to use PaddleNLP for complete large language model (LLM) workflows, from training to deployment. These examples show how to implement common tasks with PaddleNLP's LLM toolkit, including model training, fine-tuning, inference, and deployment. For more detailed information about specific components like model architectures or training configurations, please refer to their respective documentation pages.

## Overview of Example Workflows

PaddleNLP provides several end-to-end examples that demonstrate the entire lifecycle of working with large language models:

```mermaid
graph TD
    subgraph "Model Development Workflow"
        A["Data Preparation"] --> B["Pretraining"]
        B --> C["Fine-tuning"]
        C --> D["Quantization"]
        D --> E["Inference"]
        E --> F["Deployment"]
    end

    subgraph "Optimization Options"
        G["Parameter-Efficient Fine-Tuning (PEFT)"]
        H["Weight Quantization (INT8/INT4)"]
        I["Speculative Decoding"]
        J["Flash Attention"]
        K["Model Fusion"]
    end

    B -.-> G
    C -.-> G
    D -.-> H
    E -.-> I
    B -.-> J
    C -.-> J
    E -.-> J
    C -.-> K
```

Sources:
- [llm/README.md:9-15]()
- [llm/run_pretrain.py:45-47]()
- [llm/run_finetune.py:50-78]()
- [llm/docs/predict/inference.md:1-23]()

## Pretraining Examples

PaddleNLP provides a unified interface for pretraining large language models, supporting multiple model architectures and Paddle's 4D parallelism strategy.

### Basic Pretraining Example

Here's an example of how to run pretraining with LLaMA model:

1. **Data Preparation**: Prepare tokenized data in the required format
2. **Configuration Setup**: Create or modify a configuration file (JSON format)
3. **Launch Training**: Run the training script with the configuration

```
# Download sample data for testing
wget https://bj.bcebos.com/paddlenlp/models/transformers/llama/data/llama_openwebtext_100k.bin
wget https://bj.bcebos.com/paddlenlp/models/transformers/llama/data/llama_openwebtext_100k.idx

# Place data files in a directory
mkdir data
mv llama_openwebtext_100k.bin ./data
mv llama_openwebtext_100k.idx ./data

# Run pretraining with a specific configuration file
python -u run_pretrain.py ./config/llama/pretrain_argument.json
```

For distributed training on multiple GPUs:

```
# Multi-GPU training example
python -u -m paddle.distributed.launch --devices "0,1,2,3,4,5,6,7" run_pretrain.py ./config/llama/pretrain_argument.json

# Multi-node training example
python -u -m paddle.distributed.launch --devices "0,1,2,3,4,5,6,7" --master=192.168.1.1:8090 --nnodes=2 run_pretrain.py ./config/llama/pretrain_argument.json
```

Sources:
- [llm/run_pretrain.py:1-47]()
- [llm/README.md:45-107]()

### Pretraining Workflow

```mermaid
graph TD
    subgraph "Pretraining Process"
        A["Data Preparation"] --> B["Configure Training Args"]
        B --> C["Initialize Model"]
        C --> D["Load Dataset"]
        D --> E["Create Trainer"]
        E --> F["Start Training"]
    end

    subgraph "PreTrainingArguments"
        G["TrainingArguments"] --> H["PreTrainingArguments"]
        H -- "Configures" --> B
    end

    subgraph "Parallel Strategies"
        I["Data Parallel"]
        J["Tensor Parallel"]
        K["Pipeline Parallel"]
        L["Sharding Parallel"]
    end

    E -- "Utilizes" --> I
    E -- "Utilizes" --> J
    E -- "Utilizes" --> K
    E -- "Utilizes" --> L
```

Sources:
- [llm/run_pretrain.py:57-103]()
- [llm/run_pretrain.py:182-255]()
- [llm/README.md:45-58]()

## Fine-tuning Examples

PaddleNLP provides a unified interface for fine-tuning large language models, supporting various techniques like SFT (Supervised Fine-Tuning), LoRA (Low-Rank Adaptation), and Prefix Tuning.

### Data Format

The fine-tuning examples expect data in a specific JSON format:

```
{"src": "Give three tips for staying healthy.", "tgt": "1.Eat a balanced diet and make sure to include plenty of fruits and vegetables. \n2. Exercise regularly to keep your body active and strong. \n3. Get enough sleep and maintain a consistent sleep schedule."}
```

Key fields:
- `src`: The instruction or prompt (input to the model)
- `tgt`: The desired output (target for the model to generate)

Sources:
- [llm/README.md:127-139]()

### Full-Parameter Fine-tuning (SFT)

Here's how to run full-parameter supervised fine-tuning:

```
# Single GPU
python -u run_finetune.py ./config/qwen/sft_argument_0p5b.json

# Multi-GPU
python -u -m paddle.distributed.launch --devices "0,1,2,3,4,5,6,7" run_finetune.py ./config/qwen/sft_argument.json
```

Sources:
- [llm/README.md:149-163]()
- [llm/run_finetune.py:101-127]()

### Parameter-Efficient Fine-tuning (PEFT)

PaddleNLP supports multiple PEFT techniques:

#### LoRA (Low-Rank Adaptation)

```
# Smaller model (requires ~9GB VRAM)
python run_finetune.py ./config/qwen/lora_argument_0p5b.json

# Larger model (requires ~29GB VRAM)
python run_finetune.py ./config/qwen/lora_argument.json
```

#### Prefix Tuning

```
# Smaller model (requires ~10GB VRAM)
python run_finetune.py ./config/qwen/pt_argument_0p5b.json

# Larger model (requires ~30GB VRAM)
python run_finetune.py ./config/qwen/pt_argument.json
```

Sources:
- [llm/README.md:166-185]()
- [llm/run_finetune.py:317-367]()

### Fine-tuning Workflow

```mermaid
graph TD
    subgraph "Fine-tuning Process"
        A["Data Preparation"] --> B["Configure Training Args"]
        B --> C["Load Tokenizer & Model"]
        C --> D["Transform Dataset"]
        D --> E["Apply PEFT (Optional)"]
        E --> F["Create Trainer"]
        F --> G["Start Training"]
    end

    subgraph "PEFT Options"
        H["LoRA"]
        I["Prefix Tuning"]
        J["LoKr"]
        K["VeRA"]
        L["MoRA"]
        M["ReFT"]
    end

    E -- "Options" --> H
    E -- "Options" --> I
    E -- "Options" --> J
    E -- "Options" --> K
    E -- "Options" --> L
    E -- "Options" --> M

    subgraph "ZeroPadding Optimization"
        N["ZeroPaddingIterableDataset"]
        O["ZeroPaddingMapDataset"]
    end

    D -- "Can use" --> N
    D -- "Can use" --> O
```

Sources:
- [llm/run_finetune.py:108-369]()
- [llm/README.md:112-116]()
- [llm/docs/finetune.md:1-5]()

## Inference Examples

PaddleNLP provides various modes for model inference, including dynamic graph inference, static graph inference, and optimized inference for production deployments.

### Dynamic Graph Inference

For easy experimentation with dynamic models:

```
python ./predict/predictor.py \
    --model_name_or_path Qwen/Qwen2.5-0.5B-Instruct \
    --inference_model \
    --dtype float16
```

Sources:
- [llm/README.md:375-377]()
- [llm/predict/predictor.py:227-306]()

### Static Graph Inference

For optimized inference with static graphs:

```
# Step 1: Export the model to static graph format
python ./predict/export_model.py \
    --model_name_or_path Qwen/Qwen2.5-0.5B-Instruct \
    --inference_model \
    --output_path ./inference \
    --dtype float16

# Step 2: Run inference with the exported model
python ./predict/predictor.py \
    --model_name_or_path ./inference \
    --inference_model \
    --dtype "float16" \
    --mode "static"
```

Sources:
- [llm/README.md:378-384]()
- [llm/predict/export_model.py:42-86]()

### Inference Optimizations

PaddleNLP offers several optimizations for inference:

1. **Quantization**: INT8, INT4, and other formats
2. **Flash Attention**: For faster attention computation
3. **Speculative Decoding**: For accelerated token generation
4. **BlockAttention**: For optimized memory usage
5. **AppendAttention**: For efficient attention computation with append tokens

Sources:
- [llm/docs/predict/inference.md:5-23]()
- [llm/predict/predictor.py:68-191]()

### Inference Architecture

```mermaid
graph TD
    subgraph "Inference Classes"
        A["BasePredictor"] --> B["DygraphPredictor"]
        A --> C["StaticGraphPredictor"]
        A --> D["InferencePredictorMixin"]
        D --> E["StaticGraphInferencePredictor"]
        D --> F["DygraphInferencePredictor"]
        A --> G["BlockInferencePredictorMixin"]
    end

    subgraph "Model Types"
        H["GenerationInferenceModel"]
        I["GenerationBlockInferenceModel"]
        J["GenerationAvxInferenceModel"]
    end

    subgraph "Optimization Techniques"
        K["FlashAttention"]
        L["FusedMultiTransformer"]
        M["Weight Quantization"]
        N["Speculative Decoding"]
    end

    B -- "Uses" --> H
    C -- "Uses" --> H
    E -- "Uses" --> L
    F -- "Uses" --> H
    G -- "Uses" --> I

    H -- "Can use" --> K
    H -- "Can use" --> M
    H -- "Can use" --> N
    I -- "Can use" --> L
    I -- "Can use" --> M
```

Sources:
- [llm/predict/predictor.py:227-795]()
- [paddlenlp/experimental/transformers/generation_utils.py:51-196]()
- [paddlenlp/experimental/transformers/fused_transformer_layers.py:367-434]()

### Speculative Decoding

PaddleNLP supports advanced speculative decoding techniques to accelerate inference:

```mermaid
graph TD
    subgraph "Speculative Decoding Methods"
        A["Inference with Reference"] 
        B["Multi-Token Prediction (MTP)"]
        C["Eagle"]
    end

    subgraph "Implementation"
        D["AppendAttention Mechanism"]
        E["BlockAttention Mechanism"]
        F["Draft Token Generation"]
        G["Token Verification"]
    end

    A -- "Uses" --> F
    A -- "Uses" --> G
    B -- "Uses" --> D
    B -- "Uses" --> E
    B -- "Uses" --> F
    B -- "Uses" --> G
    C -- "Uses" --> D
    C -- "Uses" --> E
    C -- "Uses" --> F
    C -- "Uses" --> G

    subgraph "Parameters"
        H["speculate_method"]
        I["speculate_max_draft_token_num"]
        J["speculate_max_ngram_size"]
        K["draft_model_name_or_path"]
    end

    H -- "Configures" --> A
    H -- "Configures" --> B
    H -- "Configures" --> C
    I -- "Limits" --> F
    J -- "Configures" --> A
    K -- "Required for" --> B
    K -- "Required for" --> C
```

Sources:
- [llm/docs/predict/speculative_decoding.md:1-65]()
- [paddlenlp/experimental/transformers/fused_transformer_layers.py:154-166]()
- [llm/predict/predictor.py:154-164]()

## Quantization Examples

PaddleNLP provides tools to quantize models for more efficient inference without significant loss in quality.

### PTQ (Post-Training Quantization)

To apply PaddleNLP's custom LLM.PTQ quantization:

```
python run_quantization.py ./config/llama/ptq_argument.json
```

### GPTQ Quantization

For GPTQ weight quantization to 4-bit integers:

```
python run_quantization.py ./config/llama/gptq_argument.json
```

### W8A8C8 Quantization

For 8-bit quantization of weights, activations, and cache:

```
python run_quantization.py ./config/llama/ptq_c8_argument.json
```

### FP8 Quantization

For FP8 quantization:

```
python run_quantization.py ./config/llama/fp8_ptq_argument.json
```

Sources:
- [llm/README.md:336-348]()
- [llm/docs/predict/inference.md:18-20]()

## Deployment Examples

PaddleNLP provides different options for deploying models as services.

### Flask & Gradio UI Deployment

For simple API and UI deployment:

```
python ./predict/flask_server.py \
    --model_name_or_path Qwen/Qwen2.5-0.5B-Instruct \
    --port 8010 \
    --flask_port 8011 \
    --dtype "float16"
```

Then access:
- UI interface: `http://127.0.0.1:8010`
- API endpoint: `http://127.0.0.1:8011/v1/chat/completions`

Sources:
- [llm/README.md:393-465]()

### Triton-based Server Deployment

For high-performance server deployment using NVIDIA Triton Inference Server:

```
export MODEL_PATH=${MODEL_PATH:-$PWD}
export model_name=${model_name:-"deepseek-ai/DeepSeek-R1-Distill-Llama-8B/weight_only_int8"}
docker run -i --rm --gpus all --shm-size 32G --network=host --privileged --cap-add=SYS_PTRACE \
-v $MODEL_PATH:/models -e "model_name=${model_name}" \
-dit ccr-2vdh3abv-pub.cnc.bj.baidubce.com/paddlepaddle/paddlenlp:llm-serving-cuda124-cudnn9-v2.3 /bin/bash \
-c -ex 'start_server $model_name && tail -f /dev/null'
```

Sources:
- [llm/README.md:471-481]()
- [llm/server/docs/deploy_usage_tutorial.md:1-20]()
- [llm/server/docs/static_models.md:1-42]()

### Service Architecture

```mermaid
graph TD
    subgraph "Deployment Options"
        A["Flask & Gradio UI"] 
        B["Triton-based Server"]
    end

    subgraph "API Interfaces"
        C["HTTP REST API"]
        D["OpenAI Compatible API"]
        E["gRPC Interface"]
        F["Web UI Interface"]
    end

    subgraph "Server Components"
        G["InferencePredictor"]
        H["Continuous Batching"]
        I["Token Streaming"]
        J["Request Queue"]
    end

    A -- "Provides" --> C
    A -- "Provides" --> D
    A -- "Provides" --> F
    B -- "Provides" --> C
    B -- "Provides" --> D
    B -- "Provides" --> E

    A -- "Uses" --> G
    B -- "Uses" --> G
    B -- "Uses" --> H
    A -- "Uses" --> I
    B -- "Uses" --> I
    B -- "Uses" --> J
```

Sources:
- [llm/README.md:393-465]()
- [llm/server/docs/deploy_usage_tutorial.md:147-175]()

## Integration Examples

PaddleNLP provides examples showing how different components integrate together for end-to-end solutions.

### Complete LLM Workflow

```mermaid
graph LR
    subgraph "Data Stage"
        A["Data Collection"]
        B["Data Processing"]
        C["Tokenization"]
    end
    
    subgraph "Training Stage"
        D["Pretraining"]
        E["SFT/Fine-tuning"]
        F["PEFT (LoRA/Prefix Tuning)"]
        G["Alignment (DPO/KTO/RLHF)"]
        H["Model Fusion"]
    end
    
    subgraph "Optimization Stage"
        I["Quantization (PTQ/GPTQ)"]
        J["Model Export"]
    end
    
    subgraph "Deployment Stage"
        K["Flask/Gradio Service"]
        L["Triton Server"]
        M["OpenAI API Compatibility"]
    end
    
    A --> B --> C --> D
    D --> E --> G
    E --> F --> G
    G --> H --> I --> J
    E --> I
    J --> K
    J --> L
    K --> M
    L --> M
```

Sources:
- [llm/README.md:17-36]()
- [llm/README.md:101-494]()

### Component Interactions

```mermaid
graph TD
    subgraph "Code Components"
        A["run_pretrain.py"] 
        B["run_finetune.py"]
        C["run_quantization.py"]
        D["predict/predictor.py"]
        E["predict/export_model.py"]
        F["predict/flask_server.py"]
    end

    subgraph "PaddleNLP System"
        G["AutoModelForCausalLM"]
        H["Trainer"]
        I["PEFT (LoRA/Prefix)"]
        J["GenerationInferenceModel"]
        K["ZeroPaddingDataset"]
        L["FusedMultiTransformer"]
    end

    A -- "Uses" --> G
    A -- "Uses" --> H
    B -- "Uses" --> G
    B -- "Uses" --> H
    B -- "Uses" --> I
    B -- "Uses" --> K
    C -- "Uses" --> G
    D -- "Uses" --> G
    D -- "Uses" --> J
    D -- "Uses" --> L
    E -- "Uses" --> J
    E -- "Uses" --> L
    F -- "Uses" --> D

    subgraph "Configuration Files"
        M["pretrain_argument.json"]
        N["sft_argument.json"]
        O["lora_argument.json"]
        P["pt_argument.json"]
        Q["ptq_argument.json"]
    end

    A -- "Reads" --> M
    B -- "Reads" --> N
    B -- "Reads" --> O
    B -- "Reads" --> P
    C -- "Reads" --> Q
```

Sources:
- [llm/run_pretrain.py:111-122]()
- [llm/run_finetune.py:110-125]()
- [llm/predict/predictor.py:227-245]()
- [llm/predict/export_model.py:42-88]()

## Common End-to-End Examples

Here are some of the most common end-to-end examples with PaddleNLP:

### Customized Fine-tuning and Deployment

This example demonstrates how to fine-tune a model on custom data and deploy it as a service:

1. **Data Preparation**:
   - Prepare data in JSON format with `src` and `tgt` fields

2. **Fine-tune with LoRA**:
   ```
   python run_finetune.py ./config/llama/lora_argument.json
   ```

3. **Quantize the Model**:
   ```
   python run_quantization.py ./config/llama/ptq_argument.json
   ```

4. **Export to Static Graph**:
   ```
   python ./predict/export_model.py \
       --model_name_or_path ./checkpoint \
       --inference_model \
       --output_path ./inference \
       --dtype float16
   ```

5. **Deploy as Service**:
   ```
   python ./predict/flask_server.py \
       --model_name_or_path ./inference \
       --port 8010 \
       --flask_port 8011 \
       --dtype "float16"
   ```

Sources:
- [llm/README.md:149-185]()
- [llm/README.md:336-348]()
- [llm/README.md:375-465]()

### Pretraining to Deployment

This example demonstrates the full workflow from pretraining to deployment:

1. **Pretraining**:
   ```
   python -u -m paddle.distributed.launch --devices "0,1,2,3,4,5,6,7" run_pretrain.py ./config/llama/pretrain_argument.json
   ```

2. **Supervised Fine-tuning**:
   ```
   python -u -m paddle.distributed.launch --devices "0,1,2,3,4,5,6,7" run_finetune.py ./config/llama/sft_argument.json
   ```

3. **Alignment with DPO**:
   ```
   python -u -m paddle.distributed.launch --devices "0,1,2,3,4,5,6,7" ./alignment/dpo/run_dpo.py ./config/llama/dpo_argument.json
   ```

4. **Quantization**:
   ```
   python run_quantization.py ./config/llama/ptq_argument.json
   ```

5. **High-performance Server Deployment**:
   ```
   export MODEL_PATH=${MODEL_PATH:-$PWD}
   export model_name=${model_name:-"custom-model"}
   docker run -i --rm --gpus all --shm-size 32G --network=host --privileged --cap-add=SYS_PTRACE \
   -v $MODEL_PATH:/models \
   -dit ccr-2vdh3abv-pub.cnc.bj.baidubce.com/paddlepaddle/paddlenlp:llm-serving-cuda124-cudnn9-v2.3 /bin/bash \
   -c -ex 'start_server $model_name && tail -f /dev/null'
   ```

Sources:
- [llm/README.md:81-98]()
- [llm/README.md:149-163]()
- [llm/README.md:229-231]()
- [llm/README.md:336-348]()
- [llm/README.md:471-481]()

## Available Configuration Examples

Here's a table of example configuration files for different tasks:

| Task | Model | Configuration File | Description |
|------|-------|-------------------|-------------|
| Pretraining | LLaMA | `./config/llama/pretrain_argument.json` | Full model pretraining |
| Pretraining | Qwen | `./config/qwen/pretrain_argument_0p5b.json` | Smaller model pretraining (0.5B) |
| SFT | Qwen | `./config/qwen/sft_argument.json` | Full parameter fine-tuning |
| SFT | Qwen | `./config/qwen/sft_argument_0p5b.json` | Smaller model fine-tuning (0.5B) |
| LoRA | Qwen | `./config/qwen/lora_argument.json` | LoRA fine-tuning |
| LoRA | Qwen | `./config/qwen/lora_argument_0p5b.json` | Smaller model LoRA fine-tuning (0.5B) |
| Prefix Tuning | Qwen | `./config/qwen/pt_argument.json` | Prefix Tuning fine-tuning |
| Prefix Tuning | Qwen | `./config/qwen/pt_argument_0p5b.json` | Smaller model Prefix Tuning (0.5B) |
| DPO | LLaMA | `./config/llama/dpo_argument.json` | Full parameter DPO alignment |
| DPO | LLaMA | `./config/llama/dpo_lora_argument.json` | LoRA DPO alignment |
| KTO | LLaMA | `./config/llama/kto_argument.json` | Full parameter KTO alignment |
| KTO | LLaMA | `./config/llama/kto_lora_argument.json` | LoRA KTO alignment |
| PTQ | LLaMA | `./config/llama/ptq_argument.json` | Post-training quantization |
| GPTQ | LLaMA | `./config/llama/gptq_argument.json` | GPTQ weight-only quantization |

Sources:
- [llm/README.md:81-98]()
- [llm/README.md:149-185]()
- [llm/README.md:229-246]()
- [llm/README.md:336-348]()

## Summary

This page has provided an overview of the end-to-end examples available in PaddleNLP for working with large language models. These examples cover the entire lifecycle from pretraining to deployment, including fine-tuning, optimization, and serving. By following these examples, users can quickly implement common LLM workflows using PaddleNLP's unified and performance-optimized APIs.

For more detailed information on specific topics, please refer to these resources:
- For model architectures and details, see [Transformer Models Framework](#2)
- For training systems, see [Training System](#3)
- For inference and serving details, see [Inference and Serving](#4)
- For fine-tuning techniques, see [Parameter-Efficient Fine-Tuning (PEFT)](#3.2)
- For task-specific implementations, see [Taskflow API](#5)

Sources:
- [llm/README.md:1-13]()
- [llm/README.md:17-36]()