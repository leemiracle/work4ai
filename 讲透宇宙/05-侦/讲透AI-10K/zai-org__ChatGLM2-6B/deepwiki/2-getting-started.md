<!-- source: DeepWiki mcp.deepwiki.com · repo zai-org/ChatGLM2-6B · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This page guides you through the initial setup of ChatGLM2-6B, from installing dependencies to running your first inference. You will learn how to load the model and tokenizer, execute basic conversations, and understand the core interfaces for interacting with the model.

**Scope**: This page covers environment setup, model loading, and basic inference. For web demos, CLI, and API deployments, see [Deployment Options](#3). For customizing the model through training, see [Fine-Tuning](#4). For detailed dependency management and troubleshooting, see [Installation & Dependencies](#2.1). For advanced usage patterns and conversation management, see [Basic Usage & Model Loading](#2.2).

---

## Installation to Inference Workflow

The following diagram illustrates the complete workflow from initial repository setup to running your first inference with ChatGLM2-6B:

```mermaid
graph TB
    Start[("User starts<br/>Getting Started")]
    
    subgraph Setup["Environment Setup"]
        Clone["git clone<br/>ChatGLM2-6B repo"]
        InstallDeps["pip install -r<br/>requirements.txt"]
        Clone --> InstallDeps
    end
    
    subgraph ModelSource["Model Source Selection"]
        HFHub["Hugging Face Hub<br/>THUDM/chatglm2-6b"]
        LocalPath["Local Path<br/>./chatglm2-6b/"]
        QuantModel["Quantized Models<br/>chatglm2-6b-int4/int8"]
    end
    
    subgraph Loading["Model Loading (Python)"]
        ImportLibs["from transformers import<br/>AutoTokenizer, AutoModel"]
        LoadToken["tokenizer = AutoTokenizer<br/>.from_pretrained()"]
        LoadModel["model = AutoModel<br/>.from_pretrained()"]
        SetDevice["model.to('cuda')<br/>or .cuda() or .float()"]
        SetEval["model.eval()"]
        
        ImportLibs --> LoadToken
        LoadToken --> LoadModel
        LoadModel --> SetDevice
        SetDevice --> SetEval
    end
    
    subgraph Inference["Inference Execution"]
        PrepareInput["prompt = 'your question'<br/>history = []"]
        CallChat["response, history =<br/>model.chat(tokenizer, prompt, history)"]
        ProcessOutput["print(response)"]
        
        PrepareInput --> CallChat
        CallChat --> ProcessOutput
    end
    
    Start --> Setup
    Setup --> ModelSource
    ModelSource --> Loading
    Loading --> Inference
    
    HFHub -.->|trust_remote_code=True| LoadToken
    LocalPath -.->|trust_remote_code=True| LoadToken
    QuantModel -.->|trust_remote_code=True| LoadToken
    
    Inference --> NextSteps["Continue to:<br/>Web Demos (3.1)<br/>CLI (3.2)<br/>APIs (3.3)"]
    
    style Loading fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Inference fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources**: [README.md:175-212]()

---

## Quick Start: Minimal Working Example

This section provides the absolute minimum steps to get ChatGLM2-6B running. The following workflow shows the essential code entities and their execution order:

```mermaid
sequenceDiagram
    participant User
    participant Shell as Shell/Terminal
    participant Python as Python Interpreter
    participant Transformers as transformers library
    participant Model as ChatGLM2-6B Model
    
    User->>Shell: git clone + cd ChatGLM2-6B
    User->>Shell: pip install -r requirements.txt
    
    User->>Python: Start Python session
    Python->>Transformers: from transformers import AutoTokenizer, AutoModel
    
    User->>Python: AutoTokenizer.from_pretrained("THUDM/chatglm2-6b")
    Transformers->>Transformers: Download tokenizer_config.json, tokenization_chatglm.py
    Transformers-->>Python: tokenizer object
    
    User->>Python: AutoModel.from_pretrained("THUDM/chatglm2-6b", device='cuda')
    Transformers->>Transformers: Download modeling_chatglm.py, pytorch_model.bin
    Transformers->>Model: Initialize ChatGLMForConditionalGeneration
    Model-->>Python: model object (on GPU)
    
    User->>Python: model.eval()
    Python-->>User: model in evaluation mode
    
    User->>Python: model.chat(tokenizer, "你好", history=[])
    Python->>Model: Encode input with tokenizer
    Model->>Model: Forward pass through layers
    Model->>Model: Generate tokens autoregressively
    Model-->>Python: (response_text, updated_history)
    Python-->>User: Display response
```

**Sources**: [README.md:188-212]()

### Step 1: Clone Repository and Install Dependencies

```bash
git clone https://github.com/THUDM/ChatGLM2-6B
cd ChatGLM2-6B
pip install -r requirements.txt
```

The `requirements.txt` file specifies critical version constraints:
- `transformers==4.30.2` (exact version for compatibility)
- `torch>=2.0` (minimum 2.0 for optimal performance with `scaled_dot_product_attention`)
- `cpm_kernels` (custom CUDA kernels for efficiency)
- `accelerate` (for multi-GPU support)

**Sources**: [README.md:175-186](), [requirements.txt:1-10]()

### Step 2: Load Model and Tokenizer

```python
from transformers import AutoTokenizer, AutoModel

# Load from Hugging Face Hub
tokenizer = AutoTokenizer.from_pretrained("THUDM/chatglm2-6b", trust_remote_code=True)
model = AutoModel.from_pretrained("THUDM/chatglm2-6b", trust_remote_code=True, device='cuda')
model = model.eval()
```

**Key Parameters**:
- `trust_remote_code=True`: Required to load custom model implementation files (`modeling_chatglm.py`, `tokenization_chatglm.py`)
- `device='cuda'`: Loads model directly to GPU (requires ~13GB VRAM for FP16)
- `.eval()`: Sets model to evaluation mode (disables dropout, batch normalization updates)

**Sources**: [README.md:192-196]()

### Step 3: Run First Inference

```python
# Single-turn conversation
response, history = model.chat(tokenizer, "你好", history=[])
print(response)
# Output: 你好👋!我是人工智能助手 ChatGLM2-6B,很高兴见到你,欢迎问我任何问题。

# Multi-turn conversation with history
response, history = model.chat(tokenizer, "晚上睡不着应该怎么办", history=history)
print(response)
# Output: (detailed sleep advice in Chinese)
```

**Interface Specification**:
- **Input**: `model.chat(tokenizer, prompt: str, history: List[Tuple[str, str]])`
- **Output**: `(response: str, updated_history: List[Tuple[str, str]])`
- **History Format**: `[(user_msg_1, bot_response_1), (user_msg_2, bot_response_2), ...]`

**Sources**: [README.md:197-212]()

---

## Model Loading Variants

ChatGLM2-6B supports multiple loading configurations to accommodate different hardware and network constraints. The following table summarizes the options:

| Loading Method | Model Path | Device Argument | Memory Requirement | Use Case |
|----------------|------------|-----------------|-------------------|----------|
| **HF Hub (FP16)** | `"THUDM/chatglm2-6b"` | `device='cuda'` | 13.1 GB VRAM | Standard GPU deployment |
| **HF Hub (INT4)** | `"THUDM/chatglm2-6b-int4"` | `.cuda()` | 5.5 GB VRAM | Consumer GPUs (RTX 3050+) |
| **Local (FP16)** | `"./chatglm2-6b"` | `device='cuda'` | 13.1 GB VRAM | Offline environments |
| **CPU (FP32)** | `"THUDM/chatglm2-6b"` | `.float()` | 32 GB RAM | No GPU available |
| **CPU (INT4)** | `"THUDM/chatglm2-6b-int4"` | `.float()` | 16 GB RAM | Limited CPU memory |
| **Mac (MPS)** | `"./chatglm2-6b"` | `.to('mps')` | 13 GB Memory | Apple Silicon/AMD GPU |
| **Multi-GPU** | `"THUDM/chatglm2-6b"` | Custom `device_map` | Distributed across GPUs | Model exceeds single GPU |

**Sources**: [README.md:307-348]()

### Loading from Local Path

For environments with restricted internet access or slow download speeds:

```python
# Option 1: Clone full repository with Git LFS
# In terminal:
# git clone https://huggingface.co/THUDM/chatglm2-6b

# Option 2: Clone without model weights, download separately
# In terminal:
# GIT_LFS_SKIP_SMUDGE=1 git clone https://huggingface.co/THUDM/chatglm2-6b
# Download weights from https://cloud.tsinghua.edu.cn/d/674208019e314311ab5c/

# In Python:
tokenizer = AutoTokenizer.from_pretrained("./chatglm2-6b", trust_remote_code=True)
model = AutoModel.from_pretrained("./chatglm2-6b", trust_remote_code=True, device='cuda')
```

**Version Pinning**: To ensure compatibility with fixed model implementation:
```python
model = AutoModel.from_pretrained(
    "THUDM/chatglm2-6b", 
    trust_remote_code=True, 
    revision="v1.0",  # Pin to specific version
    device='cuda'
)
```

**Sources**: [README.md:214-231]()

### Quantized Model Loading

Quantization reduces memory requirements with minimal quality degradation (~1.5% on MMLU/C-Eval for INT4):

```python
# INT4 quantization (recommended for consumer GPUs)
model = AutoModel.from_pretrained("THUDM/chatglm2-6b-int4", trust_remote_code=True).cuda()

# INT8 quantization (balanced option)
model = AutoModel.from_pretrained("THUDM/chatglm2-6b-int8", trust_remote_code=True).cuda()
```

**Performance Comparison**:

| Quantization | VRAM (Encoding 2048) | VRAM (Generating 8192) | MMLU Accuracy | C-Eval Accuracy |
|--------------|----------------------|------------------------|---------------|-----------------|
| FP16/BF16    | 13.1 GB              | 12.8 GB                | 45.47         | 53.57           |
| INT8         | 8.2 GB               | 8.1 GB                 | ~44.5         | ~52.0           |
| INT4         | 5.5 GB               | 5.1 GB                 | 43.13         | 50.30           |

**Sources**: [README.md:135-148](), [README.md:307-314]()

### CPU Deployment

For systems without GPU acceleration:

```python
# Full precision (requires 32GB RAM)
model = AutoModel.from_pretrained("THUDM/chatglm2-6b", trust_remote_code=True).float()

# Quantized (requires 16GB RAM, needs gcc + openmp)
model = AutoModel.from_pretrained("THUDM/chatglm2-6b-int4", trust_remote_code=True).float()
```

**CPU Quantization Requirements**:
- Linux: `gcc` (typically pre-installed, version 11.3.0+ tested)
- Windows: Install [TDM-GCC](https://jmeubank.github.io/tdm-gcc/) with `openmp` option (version 10.3.0+ tested)
- macOS: See [macOS OpenMP Issues](#7.1) for manual installation

**Sources**: [README.md:315-325]()

### Mac Deployment (MPS Backend)

For Apple Silicon (M1/M2) or AMD GPUs on macOS:

```bash
# Install PyTorch Nightly with MPS support
# Version should be 2.x.x.dev2023xxxx (not stable 2.x.x)
# Follow: https://developer.apple.com/metal/pytorch
```

```python
# Must load from local path (remote loading not supported on macOS)
model = AutoModel.from_pretrained("./chatglm2-6b", trust_remote_code=True).to('mps')
```

**Limitations**:
- Remote model loading not supported; must clone locally first
- INT4 quantization requires CPU (CUDA kernels incompatible with macOS)
- For CPU INT4 on Mac, install OpenMP separately (see [macOS OpenMP Issues](#7.1))

**Sources**: [README.md:327-340]()

### Multi-GPU Deployment

For models exceeding single GPU capacity, use the `load_model_on_gpus` utility:

```python
from utils import load_model_on_gpus

# Distribute across 2 GPUs with even split
model = load_model_on_gpus("THUDM/chatglm2-6b", num_gpus=2)

# Custom distribution with device_map
device_map = {
    'transformer.embedding': 0,
    'transformer.encoder.layers.0-15': 0,
    'transformer.encoder.layers.16-27': 1,
    'transformer.encoder.final_layernorm': 1,
    'transformer.output_layer': 1
}
model = load_model_on_gpus("THUDM/chatglm2-6b", num_gpus=2, device_map=device_map)
```

This leverages the `accelerate` library for automatic model sharding across devices.

**Sources**: [README.md:342-348]()

---

## Model Interface Reference

The following diagram maps user-facing methods to internal model components:

```mermaid
graph TB
    subgraph UserAPI["User-Facing API"]
        Chat["model.chat(tokenizer, prompt, history)<br/>Returns: (response, new_history)"]
        StreamChat["model.stream_chat(tokenizer, prompt, history)<br/>Yields: (response, new_history)"]
        Generate["model.generate(**kwargs)<br/>Low-level generation"]
    end
    
    subgraph Preprocessing["Input Preprocessing"]
        BuildPrompt["_build_chat_prompt(tokenizer, history, query)<br/>Constructs conversation template"]
        Tokenize["tokenizer.encode(prompt)<br/>Returns: input_ids"]
        ToCUDA["input_ids.to(device)"]
    end
    
    subgraph ModelCore["ChatGLMForConditionalGeneration"]
        Transformer["transformer: ChatGLMModel<br/>28 transformer layers"]
        OutputLayer["transformer.output_layer<br/>Linear projection to vocab"]
        Config["config: ChatGLMConfig<br/>hidden_size=4096, num_layers=28"]
    end
    
    subgraph Generation["Generation Strategy"]
        Sampling["Sampling parameters:<br/>top_p, temperature, max_length"]
        KVCache["past_key_values<br/>Cached attention keys/values"]
        Decode["tokenizer.decode(output_ids)<br/>Convert tokens to text"]
    end
    
    Chat --> BuildPrompt
    StreamChat --> BuildPrompt
    BuildPrompt --> Tokenize
    Tokenize --> ToCUDA
    ToCUDA --> Transformer
    
    Transformer --> OutputLayer
    OutputLayer --> Sampling
    Sampling --> KVCache
    KVCache --> Decode
    
    Decode --> Chat
    Decode --> StreamChat
    
    Generate -.->|"Advanced users"| Transformer
```

**Sources**: [README.md:192-212]()

### Core Methods

**`model.chat(tokenizer, query, history=[], max_length=8192, num_beams=1, do_sample=True, top_p=0.8, temperature=0.8, logits_processor=None, **kwargs)`**

Synchronous conversation method that returns the complete response.

- **Parameters**:
  - `tokenizer`: The `AutoTokenizer` instance
  - `query` (str): User's current message
  - `history` (List[Tuple[str, str]]): Previous conversation turns
  - `max_length` (int): Maximum total sequence length (default 8192)
  - `do_sample` (bool): Enable sampling (vs. greedy decoding)
  - `top_p` (float): Nucleus sampling threshold
  - `temperature` (float): Sampling temperature (higher = more random)

- **Returns**: `(response: str, history: List[Tuple[str, str]])`

**`model.stream_chat(tokenizer, query, history=[], **kwargs)`**

Streaming variant that yields partial responses as generation progresses.

- **Yields**: `(partial_response: str, history: List[Tuple[str, str]])`
- **Use Case**: Real-time display in web UIs (Gradio, Streamlit) and CLI

**Sources**: [README.md:197-212]()

### Conversation History Management

The history list maintains multi-turn context:

```python
history = []  # Initialize empty for new conversation

# Turn 1
response, history = model.chat(tokenizer, "什么是人工智能?", history)
# history = [("什么是人工智能?", "人工智能是...")]

# Turn 2
response, history = model.chat(tokenizer, "它有哪些应用?", history)
# history = [
#     ("什么是人工智能?", "人工智能是..."),
#     ("它有哪些应用?", "应用包括...")
# ]

# Clear history to start fresh
history = []
```

**KV Cache Reuse**: ChatGLM2-6B uses Causal Mask to reuse `past_key_values` from previous turns, avoiding recomputation of earlier dialogue. This optimization enables INT4 models on 6GB GPUs to handle 8192+ token dialogues (vs. 1119 tokens for ChatGLM-6B).

**Sources**: [README.md:133-134]()

---

## Next Steps

This page covered the fundamentals of getting ChatGLM2-6B running. For more detailed information:

- **[Installation & Dependencies](#2.1)**: Comprehensive dependency management, version troubleshooting, and platform-specific setup
- **[Basic Usage & Model Loading](#2.2)**: Advanced usage patterns, streaming responses, parameter tuning, and error handling
- **[Deployment Options](#3)**: Web demos, CLI, API servers, and production configurations
- **[Hardware Deployment Configurations](#3.4)**: Detailed guides for GPU, CPU, Mac, and community accelerators
- **[Fine-Tuning](#4)**: Customize the model with P-Tuning v2 or full fine-tuning

For immediate experimentation, try the pre-built demos:
```bash
# Web UI (Gradio)
python web_demo.py

# Web UI (Streamlit)
streamlit run web_demo2.py

# Command Line
python cli_demo.py
```

**Sources**: [README.md:233-259]()

---

