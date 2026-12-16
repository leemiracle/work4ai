<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/InternLM · page 4 Development and Training · fetched 2026-11-19 -->

# Development and Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chat/lmdeploy.md](chat/lmdeploy.md)
- [chat/lmdeploy_zh_cn.md](chat/lmdeploy_zh_cn.md)
- [finetune/README.md](finetune/README.md)
- [finetune/README_zh-CN.md](finetune/README_zh-CN.md)
- [requirements.txt](requirements.txt)
- [tools/README.md](tools/README.md)
- [tools/convert2llama.py](tools/convert2llama.py)

</details>



This document covers the essential components, workflows, and tools for developing and training InternLM models. It provides technical guidance for users who want to understand the training process, fine-tune existing models, or convert models between different formats. For information about using pre-trained models, see [Usage and Interfaces](#3).

## Development and Training Framework

InternLM models can be developed and trained using specialized tools that target different use cases and scales. This section outlines the primary frameworks available in the ecosystem.

### Development Tool Overview

```mermaid
flowchart TD
    InternEvo["InternEvo Framework"] --> PreTraining["Pre-training"]
    XTuner["XTuner"] --> FineTuning["Fine-tuning"]
    Convert2llama["tools/convert2llama.py"] --> ModelConversion["Model Format Conversion"]
    
    PreTraining --> InternLMModels["InternLM Models"]
    FineTuning --> InternLMModels
    InternLMModels --> ModelConversion --> LlamaFormat["LLaMA Format Models"]
```

*Diagram: Key development tools in the InternLM ecosystem*

Sources: [finetune/README.md](), [tools/README.md]()

The InternLM development workflow typically involves:

1. **Pre-training** with InternEvo for building large-scale foundational models
2. **Fine-tuning** with XTuner to adapt models for specific tasks or to improve performance
3. **Model conversion** with tools like `convert2llama.py` to transform models into compatible formats

## Fine-tuning with XTuner

[XTuner](https://github.com/InternLM/xtuner) is the recommended tool for fine-tuning InternLM models. It offers efficient, flexible fine-tuning capabilities with minimal computational requirements.

### Key Features

- Fine-tune 7B models on a single 8GB GPU or larger models (70B+) across multiple nodes
- Support for various fine-tuning techniques including QLoRA, LoRA, and full-parameter tuning
- Integration with DeepSpeed for advanced optimization strategies
- Seamless compatibility with deployment (LMDeploy) and evaluation tools (OpenCompass)

### Installation

```bash
# Create a Python 3.10 environment
conda create --name xtuner-env python=3.10 -y
conda activate xtuner-env

# Install XTuner with DeepSpeed integration
pip install -U 'xtuner[deepspeed]>=0.1.22'
```

### Fine-tuning Workflow

The XTuner fine-tuning workflow follows a clear progression from configuration to deployment:

```mermaid
flowchart LR
    ConfigPhase["Configuration Phase"] --> TrainingPhase["Training Phase"] --> ConversionPhase["Conversion Phase"] --> UsagePhase["Usage Phase"]
    
    ConfigPhase --- ListConfig["xtuner list-cfg -p internlm2"]
    ConfigPhase --- CopyConfig["xtuner copy-cfg CONFIG_NAME SAVE_PATH"]
    TrainingPhase --- Train["xtuner train CONFIG_NAME_OR_PATH --deepspeed deepspeed_zero2"]
    ConversionPhase --- Convert["xtuner convert pth_to_hf CONFIG_NAME_OR_PATH PTH SAVE_PATH"]
    UsagePhase --- Chat["xtuner chat NAME_OR_PATH_TO_LLM --prompt-template internlm2_chat"]
```

*Diagram: The XTuner fine-tuning pipeline*

Sources: [finetune/README.md:36-88]()

#### Configuration Phase

1. List available configuration templates:
   ```bash
   xtuner list-cfg -p internlm2
   ```

2. Copy and customize a configuration:
   ```bash
   xtuner copy-cfg CONFIG_NAME SAVE_PATH
   ```

#### Training Phase

Start the fine-tuning process:
```bash
# Single GPU
xtuner train CONFIG_NAME_OR_PATH --deepspeed deepspeed_zero2

# Multiple GPUs with distributed training
NPROC_PER_NODE=NUM_GPUS xtuner train CONFIG_NAME_OR_PATH --deepspeed deepspeed_zero2

# SLURM environment
srun SRUN_ARGS xtuner train CONFIG_NAME_OR_PATH --launcher slurm --deepspeed deepspeed_zero2
```

The `--deepspeed` argument enables DeepSpeed optimizations like ZeRO-1, ZeRO-2, or ZeRO-3.

#### Conversion Phase

After training, convert the saved PTH model to a HuggingFace-compatible format:
```bash
xtuner convert pth_to_hf CONFIG_NAME_OR_PATH PTH SAVE_PATH
```

#### Usage Phase

Test your fine-tuned model with the built-in chat interface:
```bash
xtuner chat NAME_OR_PATH_TO_LLM --prompt-template internlm2_chat
```

Sources: [finetune/README.md:36-88]()

## Pre-training with InternEvo

[InternEvo](https://github.com/InternLM/InternEvo/) is a powerful training framework designed for large-scale pre-training and fine-tuning of foundation models. It's particularly useful for training larger models or when you need more control over the training process than what XTuner provides.

This section is currently under development. For the latest information, please refer to the InternEvo repository.

Sources: [finetune/README.md:90-92]()

## Model Conversion Tools

InternLM provides tools for converting models between different formats to ensure compatibility with various deployment options and toolkits.

### Converting InternLM2 to LLaMA Format

The `convert2llama.py` script allows you to convert InternLM2 models in HuggingFace format to LLaMA-compatible models in HuggingFace format. This conversion is useful for integration with tools that are specifically designed for LLaMA models.

```mermaid
flowchart TD
    InternLM2["InternLM2 HF Format"] --> ConvertFunction["convert() function"]
    ConvertFunction --> LoadWeights["weight_load() function"]
    LoadWeights --> TransformWeights["Weight Transformation"]
    TransformWeights --> SaveOutput["Save Transformed Model"]
    
    TransformWeights --- SplitWQKV["Split WQKV matrices (lines 92-109)"]
    TransformWeights --- RenameKeys["Rename keys to LLaMA format (lines 111-132)"]
    SaveOutput --- SaveState["Save weights (lines 140-147)"]
    SaveOutput --- SaveTokenizer["Save tokenizer (line 156)"]
    SaveOutput --- SaveConfig["save_conifg() function (line 160)"]
```

*Diagram: Weight transformation flow in convert2llama.py*

Sources: [tools/convert2llama.py:53-162]()

#### Key Transformations

The conversion process performs several key transformations:

1. **Weight Matrix Splitting**: InternLM2 uses a single `WQKV` matrix for efficiency, which is split into separate `WQ`, `WK`, and `WV` matrices for LLaMA compatibility [tools/convert2llama.py:92-109]()

2. **Key Renaming**: Attention and feed-forward keys are renamed to match LLaMA's naming conventions [tools/convert2llama.py:111-132]()

3. **Configuration Adaptation**: Model configuration is adapted to be compatible with LLaMA standards [tools/convert2llama.py:34-50]()

#### Usage

```bash
python tools/convert2llama.py --src /path/to/internlm2/ckpt --tgt /path/to/target/ckpt
```

The script processes each model file, converting the weights and saving them in LLaMA-compatible format, along with the tokenizer and configuration.

#### Performance Note

While conversion to LLaMA format provides compatibility benefits, it's worth noting that InternLM2's native format is optimized for training efficiency. The integrated `WQKV` matrix design offers approximately a 5% speed increase during training compared to separate matrices, which can lead to significant cost savings in large-scale training scenarios.

Sources: [tools/README.md:1-16](), [tools/convert2llama.py:1-178]()

## NPU Support

InternLM provides support for training and inference on Neural Processing Units (NPUs). This section covers configuration and optimization for NPU-based training.

This section is currently under development. Future updates will include details on NPU-specific configurations, best practices, and performance optimizations.

## Integration with Deployment Tools

After training or fine-tuning a model, you'll likely want to deploy it for inference. InternLM models can be deployed using various tools, with [LMDeploy](https://github.com/InternLM/lmdeploy) being the recommended option for efficient serving.

### LMDeploy Integration

LMDeploy provides efficient model deployment capabilities with support for features like:

- Offline batch processing for efficient inference
- Dynamic ntk support for processing texts up to 200K tokens in length
- REST API server deployment with OpenAI-compatible endpoints

Basic usage example:

```python
from lmdeploy import pipeline
pipe = pipeline("internlm/internlm2_5-7b-chat")
response = pipe(["Hi, pls intro yourself", "Shanghai is"])
print(response)
```

For more information about deployment options, see [LMDeploy for Inference](#3.3).

Sources: [chat/lmdeploy.md:1-59](), [chat/lmdeploy_zh_cn.md:1-59]()

## Summary

The InternLM development and training ecosystem offers comprehensive tools for every stage of the model lifecycle:

| Tool | Primary Use | Key Features |
|------|-------------|--------------|
| InternEvo | Pre-training and large-scale fine-tuning | Supports large-scale distributed training |
| XTuner | Efficient fine-tuning | Low resource requirements, supports QLoRA, LoRA, and full-parameter fine-tuning |
| convert2llama.py | Model format conversion | Converts InternLM2 models to LLaMA format |
| LMDeploy | Model deployment | Efficient serving with API compatibility |

By leveraging these tools, you can develop, train, fine-tune, and deploy InternLM models for a wide range of applications.

---

