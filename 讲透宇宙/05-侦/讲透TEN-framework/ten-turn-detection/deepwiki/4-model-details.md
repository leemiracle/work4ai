<!-- source: DeepWiki mcp.deepwiki.com · repo TEN-framework/ten-turn-detection · page 4 Model Details · fetched 2026-11-25 -->

# Model Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [inference.py](inference.py)

</details>



This document provides technical specifications for the TEN_Turn_Detection model, including its Qwen2.5-7B foundation architecture, model loading and initialization procedures, generation parameters, and acquisition methods from HuggingFace Hub. The model performs semantic analysis of conversational text to classify utterances into three turn states. For information about the classification states themselves, see [Turn Classification System](#5). For installation and usage instructions, see [Installation and Setup](#3).

## Base Model Architecture

TEN_Turn_Detection is built on Qwen2.5-7B, a 7-billion parameter transformer-based language model fine-tuned for three-state turn classification. The model is loaded via `AutoModelForCausalLM` and tokenized via `AutoTokenizer` from the HuggingFace Transformers library.

### Qwen2.5-7B Foundation Model Specifications

| Specification | Value |
|---------------|-------|
| **Model Identifier** | `TEN-framework/TEN_Turn_Detection` |
| **Base Architecture** | Qwen2.5-7B transformer decoder |
| **Model Class** | `AutoModelForCausalLM` |
| **Tokenizer Class** | `AutoTokenizer` |
| **Parameters** | ~7 billion |
| **Precision** | `torch.bfloat16` |
| **Vocabulary Size** | ~150,000 tokens |
| **Device Placement** | CUDA GPU (via `model.cuda()`) |
| **Inference Mode** | `model.eval()` with dropout disabled |

**Sources:** [inference.py:44-53](), [inference.py:96](), [README.md:90]()

### Transformer Decoder Architecture

The model employs a multi-layer transformer decoder architecture that processes tokenized input through self-attention mechanisms and feed-forward layers to produce turn state classifications:

**Transformer Processing Pipeline**
```mermaid
graph TB
    subgraph INPUT["Input Processing"]
        TEXT["user_input string parameter"]
        MESSAGES["inf_messages list creation"]
        TEMPLATE["tokenizer.apply_chat_template()"]
        INPUTIDS["input_ids tensor"]
    end
    
    subgraph TRANSFORMER["Qwen2.5-7B Decoder Layers"]
        EMBED["Token embeddings layer"]
        DECODER["32 transformer decoder layers"]
        ATTENTION["Multi-head self-attention"]
        FFN["Feed-forward networks"]
        NORM["Layer normalization"]
    end
    
    subgraph GENERATION["Generation and Classification"]
        GENERATE["model.generate()"]
        MAXTOKEN["max_new_tokens=1"]
        SAMPLE["do_sample=True"]
        TOPP["top_p=0.1"]
        TEMP["temperature=0.1"]
        OUTPUT["Single token output"]
    end
    
    subgraph DECODING["Output Decoding"]
        SLICE["outputs[0][input_ids.shape[-1]:]"]
        DECODE["tokenizer.decode()"]
        RESULT["finished / wait / unfinished"]
    end
    
    TEXT --> MESSAGES
    MESSAGES --> TEMPLATE
    TEMPLATE --> INPUTIDS
    INPUTIDS --> EMBED
    EMBED --> DECODER
    DECODER --> ATTENTION
    ATTENTION --> FFN
    FFN --> NORM
    NORM --> GENERATE
    MAXTOKEN --> GENERATE
    SAMPLE --> GENERATE
    TOPP --> GENERATE
    TEMP --> GENERATE
    GENERATE --> OUTPUT
    OUTPUT --> SLICE
    SLICE --> DECODE
    DECODE --> RESULT
```

**Sources:** [README.md:90](), [inference.py:57-89]()
</thinking>

The transformer decoder processes input through 32 layers of self-attention and feed-forward networks, then generates a single-token classification output constrained by generation parameters.

## Model Configuration

### Model Loading Configuration

The `load_model()` function in [inference.py:33-55]() initializes the model with specific configuration parameters:

**`load_model(model_id)` Configuration Flow**
```mermaid
graph TB
    subgraph PARAMS["Function Parameters"]
        MODELID["model_id: str parameter"]
        DEFAULT["Default: 'TEN-framework/TEN_Turn_Detection'"]
    end
    
    subgraph AUTOMODEL["AutoModelForCausalLM.from_pretrained()"]
        TRUST["trust_remote_code=True"]
        DTYPE["torch_dtype=torch.bfloat16"]
        DOWNLOAD["Download from HuggingFace Hub"]
    end
    
    subgraph AUTOTOK["AutoTokenizer.from_pretrained()"]
        TOKID["model_id parameter"]
        TOKTRUST["trust_remote_code=True"]
    end
    
    subgraph DEVICE["GPU Initialization"]
        CUDA["model.cuda()"]
        EVAL["model.eval()"]
    end
    
    subgraph RETURN["Return Values"]
        MODEL["model: AutoModelForCausalLM"]
        TOKENIZER["tokenizer: AutoTokenizer"]
        TUPLE["return model, tokenizer"]
    end
    
    MODELID --> AUTOMODEL
    MODELID --> AUTOTOK
    DEFAULT --> MODELID
    TRUST --> AUTOMODEL
    DTYPE --> AUTOMODEL
    DOWNLOAD --> AUTOMODEL
    TOKID --> AUTOTOK
    TOKTRUST --> AUTOTOK
    
    AUTOMODEL --> CUDA
    CUDA --> EVAL
    EVAL --> MODEL
    AUTOTOK --> TOKENIZER
    MODEL --> TUPLE
    TOKENIZER --> TUPLE
```

**Key Configuration Parameters:**

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `model_id` | `"TEN-framework/TEN_Turn_Detection"` | HuggingFace model repository identifier |
| `trust_remote_code` | `True` | Allow execution of custom model code from repository |
| `torch_dtype` | `torch.bfloat16` | 16-bit brain floating point precision for memory efficiency |

**Sources:** [inference.py:33-55](), [inference.py:96-100]()

### `torch.bfloat16` Precision

The model uses `torch.bfloat16` (Brain Floating Point 16-bit) for memory efficiency:

- **Memory footprint**: ~14-16 GB GPU VRAM
- **Precision**: 8-bit exponent, 7-bit mantissa
- **Configuration**: Set via `torch_dtype=torch.bfloat16` in `from_pretrained()`
- **Hardware requirement**: CUDA-compatible GPU

**Sources:** [inference.py:47]()

### Generation Parameters

The `infer()` function in [inference.py:57-89]() calls `model.generate()` with constrained parameters for deterministic single-token classification:

| Parameter | Value | Implementation Purpose |
|-----------|-------|----------------------|
| `input_ids` | `input_ids.cuda()` | Tokenized input tensor on GPU device |
| `max_new_tokens` | `1` | Generate exactly one classification token |
| `do_sample` | `True` | Enable sampling from probability distribution |
| `top_p` | `0.1` | Nucleus sampling: consider only top 10% probability mass |
| `temperature` | `0.1` | Low temperature for high-confidence, deterministic predictions |
| `pad_token_id` | `tokenizer.eos_token_id` | Set padding token to end-of-sequence token |

The single-token output is extracted via `outputs[0][input_ids.shape[-1]:]` and decoded using `tokenizer.decode(response, skip_special_tokens=True)` to produce one of three classification strings: `"finished"`, `"wait"`, or `"unfinished"`.

**Sources:** [inference.py:78-89]()

## Model Loading and Initialization

### `load_model()` Function Implementation

The `load_model(model_id)` function in [inference.py:33-55]() handles model acquisition, initialization, and device placement:

**Model Initialization Sequence**
```mermaid
sequenceDiagram
    participant MAIN as "main block at line 96"
    participant LOAD as "load_model()"
    participant HF as "HuggingFace Hub API"
    participant AUTO as "AutoModelForCausalLM"
    participant TOK as "AutoTokenizer"
    participant GPU as "CUDA device"
    
    MAIN->>LOAD: "load_model('TEN-framework/TEN_Turn_Detection')"
    LOAD->>HF: "from_pretrained() model request"
    HF->>HF: "Check local cache ~/.cache/huggingface/"
    alt Model cached locally
        HF->>AUTO: "Load from local cache"
    else Model not cached
        HF->>HF: "Download model weights (~13GB)"
        HF->>AUTO: "Load downloaded model"
    end
    AUTO->>AUTO: "Initialize model with torch.bfloat16"
    AUTO->>GPU: "model.cuda() transfer to GPU"
    GPU->>AUTO: "Model allocated on CUDA device"
    AUTO->>AUTO: "model.eval() set inference mode"
    LOAD->>HF: "from_pretrained() tokenizer request"
    HF->>TOK: "Load tokenizer configuration"
    TOK->>LOAD: "Return tokenizer object"
    LOAD->>MAIN: "return (model, tokenizer)"
    MAIN->>MAIN: "Store in global MODEL, TOKENIZER variables"
```

The function returns a tuple of `(model, tokenizer)` which are stored in module-level global variables for subsequent inference calls.

**Sources:** [inference.py:33-55](), [inference.py:96-100]()

### CUDA Memory Allocation

The model requires CUDA GPU with sufficient VRAM:

- **VRAM requirement**: ~14-16 GB for `torch.bfloat16`
- **Allocation**: `model.cuda()` transfers model to GPU memory
- **Inference mode**: `model.eval()` disables dropout and batch normalization updates

**Sources:** [inference.py:52-53]()

## Semantic Analysis and Context-Aware Turn Management

### Context-Aware Semantic Analysis

TEN_Turn_Detection performs semantic analysis through the Qwen2.5-7B transformer architecture, which processes utterances to identify linguistic patterns and conversational context for turn completion classification.

**Key Processing Capabilities:**
- **Semantic understanding**: Transformer layers analyze utterance meaning and speaker intent
- **Linguistic pattern recognition**: Identifies completion cues (e.g., falling intonation markers), pause indicators (e.g., "wait", "hold on"), and continuation signals (e.g., incomplete phrases)
- **Context-aware classification**: Considers conversation flow beyond individual utterance syntax
- **Multilingual semantic processing**: Unified model handles both English and Chinese linguistic structures through shared transformer weights

The model's context-awareness enables intelligent turn-taking management as described in [README.md:94-100]().

**Sources:** [README.md:90](), [README.md:94-100]()

### `infer()` Function Implementation

The `infer(model, tokenizer, system_prompt, user_input)` function in [inference.py:57-89]() implements the complete inference pipeline from text input to classification output:

**`infer()` Function Data Flow**
```mermaid
graph TB
    subgraph PARAMS["Function Parameters"]
        MODEL["model: AutoModelForCausalLM"]
        TOKENIZER["tokenizer: AutoTokenizer"]
        SYSTEM["system_prompt: str optional"]
        USER["user_input: str"]
    end
    
    subgraph MSGPREP["Message Preparation"]
        IFCHECK["if system_prompt check"]
        MSGSYS["inf_messages with system role"]
        MSGUSER["inf_messages with user role"]
    end
    
    subgraph TOKENIZATION["Tokenization"]
        TEMPLATE["tokenizer.apply_chat_template()"]
        ADDGEN["add_generation_prompt=True"]
        RETTYPE["return_tensors='pt'"]
        INPUTIDS["input_ids tensor"]
        CUDAMOVE["input_ids.cuda()"]
    end
    
    subgraph GENERATION["model.generate() Call"]
        GENINPUT["input_ids parameter"]
        GENMAX["max_new_tokens=1"]
        GENSAMPLE["do_sample=True"]
        GENTOPP["top_p=0.1"]
        GENTEMP["temperature=0.1"]
        GENPAD["pad_token_id=tokenizer.eos_token_id"]
        OUTPUTS["outputs tensor"]
    end
    
    subgraph DECODE["Output Extraction"]
        SLICE["outputs[0][input_ids.shape[-1]:]"]
        RESPONSE["response tensor"]
        TOKDECODE["tokenizer.decode()"]
        SKIPSPEC["skip_special_tokens=True"]
        RESULT["return result string"]
    end
    
    MODEL --> GENERATION
    TOKENIZER --> TOKENIZATION
    SYSTEM --> IFCHECK
    USER --> MSGUSER
    IFCHECK -->|"if system_prompt"| MSGSYS
    MSGSYS --> TEMPLATE
    MSGUSER --> TEMPLATE
    TEMPLATE --> INPUTIDS
    ADDGEN --> TEMPLATE
    RETTYPE --> TEMPLATE
    INPUTIDS --> CUDAMOVE
    
    CUDAMOVE --> GENINPUT
    GENINPUT --> GENERATION
    GENMAX --> GENERATION
    GENSAMPLE --> GENERATION
    GENTOPP --> GENERATION
    GENTEMP --> GENERATION
    GENPAD --> GENERATION
    GENERATION --> OUTPUTS
    
    OUTPUTS --> SLICE
    SLICE --> RESPONSE
    RESPONSE --> TOKDECODE
    SKIPSPEC --> TOKDECODE
    TOKDECODE --> RESULT
```

**Function Signature:**
```python
def infer(model, tokenizer, system_prompt, user_input):
    # Returns: str ("finished", "wait", or "unfinished")
```

**Sources:** [inference.py:57-89]()

### Chat Template Message Structure

The `infer()` function constructs a message list following the standard chat template format:

```python
inf_messages = [
    {"role": "system", "content": system_prompt},  # Optional context
    {"role": "user", "content": user_input}        # Utterance to classify
]
```

**Message Roles:**
- **system role**: Optional context prompt that frames the classification task (can be `None`)
- **user role**: The utterance text to be classified into finished/wait/unfinished states

The `tokenizer.apply_chat_template()` method at [inference.py:76-80]() formats this message structure into token IDs:
- `add_generation_prompt=True`: Appends generation prompt tokens after user message
- `return_tensors="pt"`: Returns PyTorch tensor format for model input

**Sources:** [inference.py:70-80]()

### Single-Token Classification Output

The model generates exactly one token as output:

- **Extraction**: `outputs[0][input_ids.shape[-1]:]` extracts the single generated token
- **Decoding**: `tokenizer.decode(response, skip_special_tokens=True)` converts to string
- **Output values**: `"finished"`, `"wait"`, or `"unfinished"`
- **Deterministic behavior**: Low temperature (0.1) and top_p (0.1) ensure consistent predictions

**Sources:** [inference.py:87-89](), [inference.py:82-83]()

## Performance Characteristics

### Computational Requirements

| Resource | Requirement | Configuration |
|----------|-------------|---------------|
| **GPU Memory** | ~14-16 GB | `torch.bfloat16` precision |
| **CUDA Device** | Required | `model.cuda()` GPU acceleration |
| **CPU Memory** | 8+ GB | Model loading and tokenization |
| **Storage** | ~13 GB | Model weights storage |

**Sources:** [inference.py:47](), [inference.py:52]()

### Classification Accuracy

Performance metrics on the TEN-Turn-Detection TestSet (771 total examples across three state files):

| Language | Finished State | Unfinished State | Wait State |
|----------|---------------|------------------|------------|
| **English** | 90.64% | 98.44% | 91% |
| **Chinese** | 98.90% | 92.74% | 92% |

**Performance Analysis:**
- **Unfinished state (English)**: Highest accuracy at 98.44%, indicating strong capability to detect incomplete utterances
- **Finished state (Chinese)**: Highest accuracy at 98.90%, demonstrating excellent complete thought recognition in Chinese
- **Wait state (Both languages)**: 91-92% accuracy, with TEN_Turn_Detection being the only evaluated model supporting this state
- **Overall consistency**: High performance (90%+) across all state-language combinations

Comparative evaluation shows TEN_Turn_Detection outperforms Model A and Model B across all metrics, with the unique advantage of supporting the wait state classification that competing models lack.

**Sources:** [README.md:115-135]()

## Model Distribution and Versioning

### HuggingFace Repository

The model is distributed through the HuggingFace Model Hub:

- **Repository**: `TEN-framework/TEN_Turn_Detection`
- **Model Type**: `AutoModelForCausalLM`
- **Tokenizer Type**: `AutoTokenizer`
- **License**: Apache 2.0 with certain conditions

### Download Methods

1. **Automatic Download**: First-time execution triggers automatic model download and caching
2. **Git LFS**: Manual cloning using `git clone` with Large File Storage
3. **Snapshot Download**: Programmatic download using `huggingface_hub.snapshot_download()`

**Sources:** [README.md:152-178](), [inference.py:96]()

### Model Caching

HuggingFace Transformers automatically caches downloaded models in the local filesystem, eliminating the need for repeated downloads across inference sessions.

**Sources:** [README.md:160]()

---

