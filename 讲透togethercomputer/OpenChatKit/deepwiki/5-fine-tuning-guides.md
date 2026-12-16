<!-- source: DeepWiki mcp.deepwiki.com · repo togethercomputer/OpenChatKit · page 5 Fine-tuning Guides · fetched 2026-12-02 -->

# Fine-tuning Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/GPT-NeoXT-Chat-Base-20B.md](docs/GPT-NeoXT-Chat-Base-20B.md)

</details>



This document provides comprehensive guidance on fine-tuning language models using the OpenChatKit framework. It covers the standard fine-tuning process, parameter-efficient fine-tuning with LoRA, and model-specific considerations for different architectures. This page focuses on the technical aspects of fine-tuning, including preparation steps, execution, and post-training conversion.

For information about the specific models available in OpenChatKit, see [Models](#4). For details about data preparation for fine-tuning, see [Data Preparation](#6.2).

## Fine-tuning Overview

OpenChatKit supports fine-tuning several base models, including GPT-NeoX variants (20B, 7B) and Llama variants. The framework provides a distributed training pipeline with support for both pipeline parallelism and data parallelism to efficiently handle large models across multiple GPUs.

The fine-tuning process consists of four main steps:
1. Preparing the base model
2. Preparing training data
3. Executing the fine-tuning script
4. Converting trained weights to Hugging Face format

### Fine-tuning Process Flow

```mermaid
flowchart TD
    subgraph "Preparation"
        A["Base Model Preparation"]
        B["Training Data Preparation"]
    end
    
    subgraph "Fine-tuning"
        C["Fine-tuning Script Configuration"]
        D["Distributed Training Execution"]
        E["Checkpoint Saving"]
    end
    
    subgraph "Post-processing"
        F["Checkpoint to HF Format Conversion"]
        G["Inference Testing"]
    end
    
    A --> C
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
```

Sources: [README.md:112-164](), [README.md:165-258](), [docs/GPT-NeoXT-Chat-Base-20B.md:99-124]()

### Supported Model Architectures

```mermaid
graph TD
    subgraph "OpenChatKit Fine-tuning"
        subgraph "GPT-NeoX Architecture"
            NeoX20B["GPT-NeoXT-Chat-Base-20B\n(20B parameters)"]
            Pythia["Pythia-Chat-Base-7B\n(7B parameters)"]
        end
        
        subgraph "Llama Architecture"
            Llama["Llama-2-7B-32K-beta\n(7B parameters, 32K context)"]
        end
    end
    
    Data["Training Data\n(OIG dataset, MultiQA, BookSum, etc.)"] --> NeoX20B
    Data --> Pythia
    Data --> Llama
```

Sources: [README.md:5-11]()

## Standard Fine-tuning

Standard fine-tuning involves updating all parameters of the model. This approach provides the best performance but requires significant computational resources, especially for larger models.

### Preparation Steps

Before starting the fine-tuning process, you need to:

1. Download and prepare the base model
2. Download the training data
3. Configure your training environment

Let's look at the preparation for each supported model:

#### GPT-NeoX Model Preparation

```bash
# For GPT-NeoX-20B
python pretrained/GPT-NeoX-20B/prepare.py

# For a specific Pythia model variant
python pretrained/GPT-NeoX-20B/prepare.py --model-name EleutherAI/pythia-6.9b-deduped
```

#### Llama Model Preparation

```bash
# For Llama-2-7B-32K-beta
python pretrained/Llama-2-7B-32K-beta/prepare.py
```

### Training Data Preparation

For most fine-tuning scenarios, you'll use the OIG dataset:

```bash
python data/OIG/prepare.py
```

For task-specific fine-tuning of the Llama-2-7B-32K model, specialized datasets can be used:
- Multi-document natural questions dataset
- BookSum dataset

### Distributed Training Configuration

OpenChatKit uses a combination of pipeline parallelism and data parallelism to efficiently distribute training across multiple GPUs:

```mermaid
flowchart LR
    subgraph "Distributed Training Architecture"
        subgraph "Pipeline Parallelism"
            PP1["GPU 1\n(Layers 1-6)"]
            PP2["GPU 2\n(Layers 7-12)"]
            PP3["GPU 3\n(Layers 13-18)"]
            PP4["GPU 4\n(Layers 19-24)"]
        end
        
        subgraph "Data Parallelism"
            DP1["Pipeline Replica 1\n(GPUs 1-4)"]
            DP2["Pipeline Replica 2\n(GPUs 5-8)"]
        end
    end
    
    Input["Input Batches"] --> DP1
    Input --> DP2
    DP1 --> |"AllReduce\nGradients"| DP2
    
    PP1 --> PP2 --> PP3 --> PP4
```

Sources: [README.md:133-139](), [docs/GPT-NeoXT-Chat-Base-20B.md:109-123]()

### Running Fine-tuning

OpenChatKit provides shell scripts for fine-tuning each supported model:

1. For GPT-NeoXT-Chat-Base-20B:
```bash
bash training/finetune_GPT-NeoXT-Chat-Base-20B.sh
```

2. For Pythia-Chat-Base-7B:
```bash
bash training/finetune_Pythia-Chat-Base-7B.sh
```

3. For Llama-2-7B-32K on multi-document natural questions:
```bash
bash training/finetune_llama-2-7b-32k-mqa.sh
```

4. For Llama-2-7B-32K on BookSum dataset:
```bash
bash training/finetune_llama-2-7b-32k-booksum.sh
```

During training, checkpoints are periodically saved to the `model_ckpts` directory at the specified intervals.

Sources: [README.md:133-139](), [README.md:201-205](), [docs/GPT-NeoXT-Chat-Base-20B.md:109-117]()

### 8-bit Adam Optimization (Optional)

To reduce memory usage during training, you can optionally use 8-bit Adam by installing the `bitsandbytes` package:

```bash
pip install bitsandbytes
```

The training scripts will automatically detect and use 8-bit Adam if available.

Sources: [README.md:193-195](), [docs/GPT-NeoXT-Chat-Base-20B.md:101-107]()

### Converting Trained Weights

After fine-tuning, the trained weights need to be converted to Hugging Face format for inference:

For GPT-NeoX based models:
```bash
python tools/convert_to_hf_gptneox.py \
    --config-name EleutherAI/pythia-6.9b-deduped \
    --ckpt-path model_ckpts/Pythia-Chat-Base-7B/checkpoint_100 \
    --save-path huggingface_models/Pythia-Chat-Base-7B \
    --n-stages 4 \
    --n-layer-per-stage 8 \
    --fp16
```

For Llama-based models:
```bash
python tools/convert_to_hf_llama.py \
    --config-name togethercomputer/Llama-2-7B-32K-beta \
    --ckpt-path model_ckpts/llama-2-7b-32k-mqa/checkpoint_10 \
    --save-path huggingface_models/llama-2-7b-32k-mqa \
    --n-stages 4 \
    --n-layer-per-stage 8 \
    --fp16
```

Sources: [README.md:151-162](), [README.md:212-225](), [docs/GPT-NeoXT-Chat-Base-20B.md:129-152]()

## Low-Rank Adaptation (LoRA)

While the repository doesn't explicitly mention LoRA in the provided files, this section can serve as a placeholder for parameter-efficient fine-tuning approaches that might be added in the future.

Low-Rank Adaptation (LoRA) is a parameter-efficient fine-tuning technique that significantly reduces the number of trainable parameters by adding small, trainable rank decomposition matrices to existing weights in the network.

## Model-Specific Configurations

### GPT-NeoXT-Chat-Base-20B Configuration

For fine-tuning the 20B parameter model, the default configuration uses:
- Pipeline-parallel degree: 8
- Data-parallel degree: 1
- Total GPUs required: 8
- 6 layers per GPU in the pipeline

Sources: [docs/GPT-NeoXT-Chat-Base-20B.md:117-119]()

### Pythia-Chat-Base-7B Configuration

For fine-tuning the 7B parameter model, the default configuration uses:
- Pipeline-parallel degree: 4
- Data-parallel degree: 2
- Total GPUs required: 8
- 8 layers per GPU in the pipeline

Sources: [docs/GPT-NeoXT-Chat-Base-20B.md:123-124]()

### Llama-2-7B-32K Configuration

The Llama model can be fine-tuned on different datasets for specific tasks:
- Multi-document natural questions dataset (MQA)
- BookSum dataset (for summarization tasks)

Each dataset requires specific prompt formatting that is handled by the respective fine-tuning scripts.

Sources: [README.md:112-139]()

## Monitoring and Logging

OpenChatKit provides multiple options for monitoring training progress:

1. Default: Simple loss printing to console
2. Loguru: File-based logging with `--train-log-backend loguru`
3. Weights & Biases: Web-based experiment tracking with `--train-log-backend wandb`

To use Weights & Biases:
```bash
wandb login
# Add --train-log-backend wandb to your training script
```

Sources: [README.md:261-277](), [docs/GPT-NeoXT-Chat-Base-20B.md:189-206]()

## Fine-tuning Code Architecture

```mermaid
flowchart TD
    subgraph "Fine-tuning Components"
        TrainingScript["dist_clm_train.py\n(Main training script)"]
        
        subgraph "Model Components"
            GPTNeoXModules["hf_gptneox_modules.py\n(GPT-NeoX architecture)"]
            LlamaModules["llama_modules.py\n(Llama architecture)"]
        end
        
        subgraph "Data Components"
            StreamDataset["StreamDataset\n(Single dataset loading)"]
            StreamDatasetList["StreamDatasetList\n(Multiple dataset loading)"]
        end
        
        subgraph "Training Utilities"
            Checkpointing["save_checkpoint()/load_checkpoint()"]
            EventReporting["EventReporter\n(Training metrics)"]
            UploadManager["UploadManager\n(S3 upload)"]
        end
    end
    
    TrainingScript --> GPTNeoXModules
    TrainingScript --> LlamaModules
    TrainingScript --> StreamDatasetList
    StreamDatasetList --> StreamDataset
    TrainingScript --> Checkpointing
    TrainingScript --> EventReporting
    Checkpointing --> UploadManager
```

Sources: [README.md:133-139](), [README.md:201-205](), [docs/GPT-NeoXT-Chat-Base-20B.md:109-117]()

## Testing After Fine-tuning

After converting the model, you can test it using the provided command-line interface:

```bash
python inference/bot.py --model ./huggingface_models/your-model-name
```

This interactive shell allows you to interact with your fine-tuned model and evaluate its performance.

Sources: [README.md:235-242](), [docs/GPT-NeoXT-Chat-Base-20B.md:159-185]()

---

