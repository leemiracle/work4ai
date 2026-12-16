<!-- source: DeepWiki mcp.deepwiki.com · repo OpenBMB/MiniCPM · page 6 Model Quantization · fetched 2026-11-19 -->

# Model Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [quantize/awq_quantize.py](quantize/awq_quantize.py)
- [quantize/gptq_quantize.py](quantize/gptq_quantize.py)
- [quantize/quantize_eval.py](quantize/quantize_eval.py)
- [quantize/quantize_eval.sh](quantize/quantize_eval.sh)
- [quantize/readme.md](quantize/readme.md)

</details>



## Purpose and Scope

Model quantization in MiniCPM reduces memory footprint and computational requirements by converting model weights from higher precision (typically 16-bit) to lower precision formats (4-bit or 8-bit) while maintaining acceptable performance. This system supports three primary quantization methods: AWQ (Activation-aware Weight Quantization), GPTQ (General Purpose Quantization), and BitsAndBytes quantization.

For fine-tuning quantized models, see [LoRA Fine-tuning](#5.2) and [LLaMA-Factory Integration](#5.4). For inference with quantized models, see [Inference and Deployment](#4).

> **Note:** The scripts in the `quantize/` directory primarily support the MiniCPM 1B / 2B and MiniCPM3 series. For MiniCPM5-1B and newer models, deployment-specific quantization formats like GGUF or MLX are recommended. [quantize/readme.md:1-4]()

## Quantization Methods Overview

The MiniCPM quantization system provides three distinct approaches, each with specific trade-offs between compression ratio, inference speed, and model quality:

```mermaid
graph TB
    subgraph "Quantization Methods"
        AWQ["AWQ Quantization<br/>AutoAWQForCausalLM<br/>4-bit/8-bit weights"]
        GPTQ["GPTQ Quantization<br/>AutoGPTQForCausalLM<br/>2-bit/3-bit/4-bit weights"]
        BNB["BitsAndBytes<br/>BnbQuantizationConfig<br/>4-bit/8-bit with NF4"]
    end
    
    subgraph "Calibration Data Sources"
        WIKI["WikiText Dataset<br/>load_wikitext()"]
        ALPACA["Alpaca Dataset<br/>load_alpaca()"]
        CUSTOM["Custom Data<br/>load_cust_data()"]
    end
    
    subgraph "Evaluation Framework"
        EVAL["Perplexity Evaluation<br/>evaluate_perplexity()"]
        MEMORY["GPU Memory Usage<br/>GPUtil monitoring"]
    end
    
    WIKI --> AWQ
    ALPACA --> GPTQ
    CUSTOM --> AWQ
    
    AWQ --> EVAL
    GPTQ --> EVAL
    BNB --> EVAL
    
    AWQ --> MEMORY
    GPTQ --> MEMORY
    BNB --> MEMORY
```

**Sources:** [quantize/awq_quantize.py:1-75](), [quantize/gptq_quantize.py:1-243](), [quantize/quantize_eval.py:1-133]()

## AWQ Quantization Implementation

AWQ quantization uses activation-aware weight quantization to preserve model performance during compression. The implementation centers around the `AutoAWQForCausalLM` class with configurable calibration data sources. For details, see [AWQ Quantization](#6.1).

### AWQ Configuration and Data Loading

```mermaid
graph TB
    subgraph "AWQ Configuration"
        CONFIG["quant_config<br/>{zero_point: True<br/>q_group_size: 128<br/>w_bit: 4<br/>version: GEMM}"]
        PATHS["Path Configuration<br/>model_path<br/>quant_path<br/>quant_data_path"]
        SAMPLES["quant_samples = 512"]
    end
    
    subgraph "Data Loading Functions"
        WIKI_FUNC["load_wikitext()<br/>Dataset text filtering"]
        ALPACA_FUNC["load_alpaca()<br/>chat template formatting<br/>concatenate_data()"]
        CUSTOM_FUNC["load_cust_data()<br/>tokenizer.apply_chat_template()"]
    end
    
    subgraph "Model Operations"
        LOAD["AutoAWQForCausalLM.from_pretrained()"]
        QUANTIZE["model.quantize()<br/>calib_data parameter"]
        SAVE["model.save_quantized()<br/>tokenizer.save_pretrained()"]
    end
    
    CONFIG --> QUANTIZE
    PATHS --> LOAD
    SAMPLES --> WIKI_FUNC
    SAMPLES --> ALPACA_FUNC
    
    WIKI_FUNC --> QUANTIZE
    ALPACA_FUNC --> QUANTIZE
    CUSTOM_FUNC --> QUANTIZE
    
    LOAD --> QUANTIZE
    QUANTIZE --> SAVE
```

The AWQ quantization process supports multiple data sources through specialized loading functions. The `load_wikitext()` function filters text by length and content quality [quantize/awq_quantize.py:61-63](), while `load_alpaca()` processes instruction-following data with proper chat formatting [quantize/awq_quantize.py:29-59]().

**Sources:** [quantize/awq_quantize.py:9-23](), [quantize/awq_quantize.py:61-67]()

### AWQ Chat Template Processing

The AWQ implementation handles different model architectures through conditional chat template application:

| Model Architecture | Template Processing | Format |
|-------------------|-------------------|--------|
| `MiniCPM3ForCausalLM` | `tokenizer.apply_chat_template()` | Standard ChatML-style format [quantize/awq_quantize.py:52-54]() |
| Other architectures | Custom format | `<用户>instruction<AI>output` [quantize/awq_quantize.py:55-56]() |

**Sources:** [quantize/awq_quantize.py:52-56]()

## GPTQ Quantization Implementation

GPTQ quantization provides efficient compression with support for 2-bit, 3-bit, and 4-bit quantization. The implementation requires a specialized AutoGPTQ fork with MiniCPM compatibility. For details, see [GPTQ Quantization](#6.2).

### GPTQ Architecture and Configuration

The GPTQ implementation uses a sophisticated data processing pipeline that handles conversation formatting and length constraints. The `tokenize()` function [quantize/gptq_quantize.py:44-83]() applies chat templates and ensures proper truncation to `model_max_length`.

Key optimization features include:
- Triton kernel acceleration via `use_triton` parameter [quantize/gptq_quantize.py:132-135]().
- Metadata preservation using `copy_missing_files()` to ensure configuration files are transferred to the quantized directory [quantize/gptq_quantize.py:26-34]().

**Sources:** [quantize/gptq_quantize.py:35-103](), [quantize/gptq_quantize.py:182-222]()

## BitsAndBytes Integration

BitsAndBytes quantization integrates directly with the Transformers library through `BitsAndBytesConfig` (or `BnbQuantizationConfig` in evaluation contexts). This method supports both 4-bit and 8-bit quantization with specialized data types. For details, see [BitsAndBytes Quantization](#6.3).

### BitsAndBytes Configuration Structure

```mermaid
graph LR
    subgraph "BnbQuantizationConfig Parameters"
        LOAD4["load_in_4bit: True"]
        DTYPE["bnb_4bit_compute_dtype<br/>torch.bfloat16"]
        QTYPE["bnb_4bit_quant_type<br/>nf4"]
        DOUBLE["bnb_4bit_use_double_quant<br/>True"]
    end
    
    subgraph "Model Loading"
        CONFIG_CREATE["BnbQuantizationConfig()"]
        MODEL_LOAD["AutoModelForCausalLM<br/>quantization_config"]
    end
    
    LOAD4 --> CONFIG_CREATE
    DTYPE --> CONFIG_CREATE
    QTYPE --> CONFIG_CREATE
    DOUBLE --> CONFIG_CREATE
    
    CONFIG_CREATE --> MODEL_LOAD
```

The BitsAndBytes implementation frequently uses Normal Float 4-bit (NF4) quantization, which is specifically designed for neural network weights following normal distributions [quantize/quantize_eval.py:123](), [quantize/readme.md:20]().

**Sources:** [quantize/quantize_eval.py:122-123](), [quantize/readme.md:15-27]()

## Quantization Evaluation Framework

The evaluation system measures quantization impact through perplexity calculation and memory usage monitoring. For details, see [Quantization Evaluation](#6.4).

### Perplexity Evaluation Implementation

```mermaid
graph TB
    subgraph "Evaluation Pipeline"
        DATA_LOAD["load_dataset()<br/>WikiText test split"]
        TOKENIZE["tokenizer()<br/>return_tensors=pt"]
        CHUNKING ["Sequence Chunking<br/>seqlen = 2048"]
    end
    
    subgraph "Perplexity Calculation"
        FORWARD["model.forward()<br/>logits computation"]
        LOSS_CALC["CrossEntropyLoss<br/>shift_logits processing"]
        PPL_COMPUTE["torch.exp()<br/>final perplexity"]
    end
    
    subgraph "Memory Monitoring"
        GPU_USAGE["GPUtil.getGPUs()[0]<br/>memoryUsed tracking"]
    end
    
    DATA_LOAD --> TOKENIZE
    TOKENIZE --> CHUNKING
    CHUNKING --> FORWARD
    FORWARD --> LOSS_CALC
    LOSS_CALC --> PPL_COMPUTE
    
    PPL_COMPUTE --> GPU_USAGE
```

The `evaluate_perplexity()` function [quantize/quantize_eval.py:50-85]() processes text in 2048-token chunks and computes negative log-likelihood using shifted logits to account for autoregressive prediction. GPU memory is tracked via `GPUtil` to measure the actual footprint reduction [quantize/quantize_eval.py:95-96]().

**Sources:** [quantize/quantize_eval.py:50-85](), [quantize/quantize_eval.py:95-132]()

### Comparative Evaluation Process

The shell script `quantize_eval.sh` orchestrates the evaluation process by calling `quantize_eval.py` with appropriate model paths for AWQ, GPTQ, and BnB models [quantize/quantize_eval.sh:3-8]().

**Sources:** [quantize/quantize_eval.py:87-132](), [quantize/quantize_eval.sh:1-8]()

---

