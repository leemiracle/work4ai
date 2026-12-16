<!-- source: DeepWiki mcp.deepwiki.com · repo ymcui/Chinese-LLaMA-Alpaca · page 2 Model Usage · fetched 2026-11-19 -->

# Model Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [SHA256.md](SHA256.md)
- [notebooks/gradio_web_demo.ipynb](notebooks/gradio_web_demo.ipynb)
- [pics/banner.png](pics/banner.png)
- [pics/models.png](pics/models.png)
- [pics/screencast.gif](pics/screencast.gif)

</details>



This page provides a comprehensive guide on using the Chinese-LLaMA-Alpaca models, covering the end-to-end workflow from downloading model weights to running inference. For information about training your own models, see [Training System](#3).

## Model Usage Workflow Overview

The complete workflow for using Chinese-LLaMA and Chinese-Alpaca models involves several steps, from downloading to deployment:

```mermaid
flowchart TD
    Start([Start]) --> DownloadLoRA["Download LoRA Weights"]
    Start --> ObtainLLaMA["Obtain Original LLaMA"]
    
    DownloadLoRA --> VerifyLoRA["Verify with SHA256"]
    ObtainLLaMA --> VerifyLLaMA["Verify with SHA256"]
    
    VerifyLoRA --> MergeModel["Merge Model"]
    VerifyLLaMA --> MergeModel
    
    MergeModel --> OutputFormat{"Choose Output Format"}
    OutputFormat -->|HF Format| HFOutput["Hugging Face Model"]
    OutputFormat -->|PyTorch Format| PTHOutput["PyTorch Model (.pth)"]
    
    HFOutput --> Deploy["Deploy for Inference"]
    PTHOutput --> Deploy
    
    Deploy --> DeploymentOptions{"Select Deployment Method"}
    DeploymentOptions --> Transformers["🤗 Transformers"]
    DeploymentOptions --> LLamaCPP["llama.cpp (Quantized)"]
    DeploymentOptions --> GradioUI["Gradio Web UI"]
    DeploymentOptions --> OpenAIAPI["OpenAI-compatible API"]
    DeploymentOptions --> LangChain["LangChain Integration"]
```

Sources: [README.md:62-75]()(section "内容导引"), [README.md:176-183]()(section "合并模型"), [README.md:186-200]()(section "本地推理与快速部署")

## Model Selection Guide

Before downloading, understand the differences between the available models to choose the most appropriate one for your needs.

### LLaMA vs Alpaca Models

Chinese-LLaMA and Chinese-Alpaca serve different purposes:

| Feature | Chinese-LLaMA | Chinese-Alpaca |
|---------|--------------|----------------|
| **Training method** | Traditional CLM (on general corpus) | Instruction fine-tuning |
| **Model type** | Base model | Instruction-following model (similar to ChatGPT) |
| **Training data** | Unsupervised free text | Supervised instruction data |
| **Suitable for** | Text continuation/generation | Instruction understanding (Q&A, writing, etc.) and multi-turn conversations |
| **Not suitable for** | Instruction understanding, multi-turn chat | Unrestricted free text generation |
| **Input format** | No template required | Requires specific prompt template |
| **Known issues** | May continue generating until reaching output length limit | Plus versions may give short responses (use Pro versions for longer responses) |

### Model Variants

Multiple model variants are available with different capabilities:

```mermaid
flowchart LR
    subgraph "Base Models (Chinese-LLaMA)"
        LLaMA["Base Version (20G data)"]
        LLaMAPlus["Plus Version (120G data)"]
    end
    
    subgraph "Instruction Models (Chinese-Alpaca)"
        Alpaca["Base Version (2-3M instructions)"]
        AlpacaPlus["Plus Version (4M instructions)"]
        AlpacaPro["Pro Version (4.3M instructions, optimized for longer responses)"]
    end
    
    subgraph "Parameter Sizes"
        Size7B["7B"]
        Size13B["13B"]
        Size33B["33B"]
    end
    
    LLaMA --- Size7B
    LLaMA --- Size13B
    LLaMA --- Size33B
    
    LLaMAPlus --- Size7B
    LLaMAPlus --- Size13B
    LLaMAPlus --- Size33B
    
    Alpaca --- Size7B
    Alpaca --- Size13B
    Alpaca --- Size33B
    
    AlpacaPlus --- Size7B
    AlpacaPlus --- Size13B
    AlpacaPlus --- Size33B
    
    AlpacaPro --- Size7B
    AlpacaPro --- Size13B
    AlpacaPro --- Size33B
```

### Recommended Models

For most use cases, prefer the following models:

- **For text continuation**: Chinese-LLaMA-Plus (larger training data)
- **For instruction following**: Chinese-Alpaca-Pro (better for longer responses)
- **For resource-constrained environments**: 7B models
- **For better quality with sufficient resources**: 13B or 33B models

Sources: [README.md:92-108]()(section "模型选择指引"), [README.md:114-126]()(section "推荐模型下载")

## Model Download and Verification

### Download Locations

Models can be downloaded from multiple sources:

1. Baidu Netdisk
2. Google Drive
3. Hugging Face Model Hub
4. ModelScope

### File Structure and Verification

After downloading, verify the SHA256 checksums to ensure file integrity:

```bash
# In Linux
sha256sum your-model-file

# In macOS
shasum -a 256 your-model-file

# In Windows
certutil -hashfile your-model-file sha256
```

The downloaded LoRA package contains these files (example for Chinese-LLaMA-7B):

```
chinese_llama_lora_7b/
  - adapter_config.json    # LoRA weight configuration file
  - adapter_model.bin      # LoRA weight file
  - special_tokens_map.json  # special_tokens_map file
  - tokenizer_config.json  # tokenizer configuration file
  - tokenizer.model        # tokenizer file
```

Sources: [README.md:77-109]()(section "模型下载"), [README.md:134-141]()(section on file structure), [SHA256.md:102-121]()(section "How To Check SHA256")

## Model Merging

The downloaded LoRA weights must be merged with the original LLaMA model before use.

### Merging Methods

Two approaches are available:

1. **Online Conversion**: Using Colab notebook for online merging and quantization
2. **Manual Conversion**: Offline merging to generate models in different formats

### Merged Model Sizes

| Model Size | Original (FP16) | 8-bit Quantized | 4-bit Quantized |
|------------|-----------------|-----------------|-----------------|
| 7B         | 13 GB           | 7.8 GB          | 3.9 GB          |
| 13B        | 24 GB           | 14.9 GB         | 7.8 GB          |
| 33B        | 60 GB           | 32.4 GB         | 17.2 GB         |

### Special Cases: Alpaca-Plus and Alpaca-Pro

When merging Alpaca-Plus or Alpaca-Pro models, you need both:
1. Original LLaMA weights
2. Chinese-LLaMA-Plus LoRA weights

These require a special multi-LoRA merging process detailed in the Wiki.

Sources: [README.md:167-184]()(section "合并模型"), [README.md:130-131]()(note about Alpaca Plus model merging)

## Inference Methods

### Inference Options Comparison

| Method | Platform | CPU Support | GPU Support | Quantization | UI | Key Features |
|--------|----------|-------------|-------------|--------------|----|--------------| 
| **llama.cpp** | Cross-platform | ✅ | ✅ | ✅ | ❌ | Rich quantization options, efficient local inference |
| **🤗 Transformers** | Cross-platform | ✅ | ✅ | ✅ | ✅ | Native Transformers API |
| **text-generation-webui** | Cross-platform | ✅ | ✅ | ✅ | ✅ | Web UI deployment |
| **LlamaChat** | macOS | ✅ | ❌ | ✅ | ✅ | macOS graphical interface |
| **LangChain** | Cross-platform | ✅ | ✅ | ✅ | ❌ | LLM application framework |
| **privateGPT** | Cross-platform | ✅ | ✅ | ✅ | ❌ | Multi-document Q&A framework |
| **OpenAI API Server** | Cross-platform | ✅ | ✅ | ✅ | ❌ | OpenAI API-compatible server |

```mermaid
flowchart TD
    subgraph "Models"
        BaseLLaMA["Original LLaMA"]
        MergedModel["Merged Chinese-LLaMA/Alpaca"]
        QuantModel["Quantized Models"]
    end
    
    subgraph "Inference Options"
        direction LR
        subgraph "Local Development"
            Transformers["🤗 Transformers\nPython API"]
            LangChain["LangChain\nApplication Framework"]
        end
        
        subgraph "UI Options"
            TextGenWeb["text-generation-webui\nWeb Interface"]
            GradioDemo["Gradio Demo\nLightweight UI"]
            LlamaChat["LlamaChat\nmacOS App"]
        end
        
        subgraph "Efficient Inference"
            LLamaCpp["llama.cpp\nQuantized Models"]
            APIServer["OpenAI API Server\nREST API"]
            PrivateGPT["privateGPT\nDocument Q&A"]
        end
    end
    
    BaseLLaMA --> MergedModel
    MergedModel --> QuantModel
    MergedModel --> Transformers
    MergedModel --> TextGenWeb
    MergedModel --> GradioDemo
    MergedModel --> LangChain
    MergedModel --> APIServer
    
    QuantModel --> LLamaCpp
    QuantModel --> LlamaChat
    QuantModel --> PrivateGPT
```

### Common Usage Examples

#### For Chinese-LLaMA Model:

- With **llama.cpp**: Use `-p` parameter to specify context for text continuation
- With **Transformers**: No special prompt template needed

#### For Chinese-Alpaca Model:

- With **llama.cpp**: Use `-ins` parameter to enable instruction understanding + chat mode
- With **Transformers**: Add `--with_prompt` parameter
- With **text-generation-webui**: Use `--cpu` to run without a GPU
- With **LlamaChat**: Choose "Alpaca" when loading the model
- With **Gradio Web Demo**: Simply provide the Alpaca model location

Sources: [README.md:186-202]()(section "本地推理与快速部署"), [README.md:92-109]()(section on model usage comparison)

## Example Deployment Instructions

### Hugging Face Transformers

Basic inference using the `inference_hf.py` script:

```bash
# For LLaMA models
python scripts/inference/inference_hf.py \
    --base_model path_to_merged_llama_model \
    --interactive

# For Alpaca models
python scripts/inference/inference_hf.py \
    --base_model path_to_merged_alpaca_model \
    --with_prompt \
    --interactive
```

### Gradio Web Interface

Run the Gradio web UI for interactive chat:

```bash
# Basic usage
python scripts/inference/gradio_demo.py \
    --base_model path_to_merged_alpaca_model

# With 4-bit quantization for lower memory usage
python scripts/inference/gradio_demo.py \
    --base_model path_to_merged_alpaca_model \
    --load_in_4bit
```

### Google Colab

For those without local GPU resources, use the Colab notebook:

```python
# Clone the repository
!git clone https://github.com/ymcui/Chinese-LLaMA-Alpaca.git

# Install dependencies
!pip install -r Chinese-LLaMA-Alpaca/requirements.txt
!pip install peft==0.3.0
!pip install gradio
!pip install sentencepiece

# For 8-bit quantization (if using T4 GPU in Colab)
!pip install bitsandbytes

# Launch web demo
!python Chinese-LLaMA-Alpaca/scripts/inference/gradio_demo.py \
    --base_model llama-7b-hf-transformers-4.29 \
    --lora_model chinese-alpaca-lora-7b \
    --load_in_8bit
```

Sources: [notebooks/gradio_web_demo.ipynb:121-133]()(Colab demo launch code)

## Important Notes and Limitations

1. **Memory Requirements**: Even with quantization, these models require significant RAM:
   - 7B models: ~4GB (4-bit) to ~13GB (FP16)
   - 13B models: ~8GB (4-bit) to ~24GB (FP16)
   - 33B models: ~17GB (4-bit) to ~60GB (FP16)

2. **Response Generation**:
   - Chinese-LLaMA will continue generating text until reaching output length limit if not controlled
   - Chinese-Alpaca-Plus models may give short responses (use Pro versions for longer responses)

3. **Windows-specific Issues**: On Windows, some users report issues with Chinese understanding or slow generation speed

4. **Performance Considerations**:
   - CPU inference is much slower than GPU
   - Quantization reduces memory requirements but may slightly impact model quality

5. **Known Limitations**:
   - Models may produce unpredictable or harmful content
   - Chinese understanding ability is still being improved
   - No online interactive demo is available (users must deploy locally)

Sources: [README.md:265-272]()(section "局限性"), [README.md:244-260]()(section "FAQ")

## Next Steps

- For detailed model merging instructions, see [Model Merging](#2.2)
- For specific inference methods, see [Inference Methods](#2.3)
- For evaluation of model performance, see [Evaluation](#4)
- For integration with other tools and frameworks, see [Integrations](#5)

---

