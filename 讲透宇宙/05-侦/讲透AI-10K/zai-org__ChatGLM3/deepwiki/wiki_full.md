# Page: ChatGLM3 Overview

# ChatGLM3 Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PROMPT.md](PROMPT.md)
- [README.md](README.md)
- [README_en.md](README_en.md)
- [openai_api_demo/api_server.py](openai_api_demo/api_server.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the ChatGLM3 conversational AI system, covering its core architecture, capabilities, and deployment patterns. ChatGLM3 is an open-source dialogue model that supports multi-turn conversations, tool integration, and code interpretation through a unified conversation format.

For detailed installation instructions, see [Installation and Quick Start](#1.1). For specific API implementation details, see [OpenAI-Compatible API Server](#3.1). For fine-tuning workflows, see [Fine-tuning Methods](#4.1).

## What is ChatGLM3

ChatGLM3 is a generation of pre-trained dialogue models jointly developed by Zhipu AI and Tsinghua University's KEG laboratory. The system centers around the ChatGLM3-6B model, a 6-billion parameter conversational language model that maintains the dialogue fluency and low deployment threshold of previous generations while introducing advanced capabilities for tool usage and complex task execution.

The core innovation of ChatGLM3 lies in its unified conversation format that prevents input injection attacks while enabling seamless integration of multiple interaction modes within a single model architecture.

Sources: [README.md:39-65](), [README_en.md:43-78]()

## Core Capabilities and Interaction Modes

ChatGLM3 supports three primary interaction modes through its structured conversation format:

| Mode | Description | Special Tokens | Key Features |
|------|-------------|----------------|--------------|
| **Chat** | Standard multi-turn dialogue | `<|user|>`, `<|assistant|>`, `<|system|>` | Natural conversation, instruction following |
| **Tool** | External function calling | `<|assistant|>`, `<|observation|>` | API integration, real-time data access |
| **Code Interpreter** | Python code execution | `<|assistant|>interpreter`, `<|observation|>` | Jupyter-style code execution, data analysis |

### Conversation Format Architecture

```mermaid
graph TB
    subgraph "Conversation Structure"
        SYSTEM["<|system|>\nSystem Instructions"]
        USER["<|user|>\nUser Input"]
        ASSISTANT["<|assistant|>\nModel Response"]
        OBSERVATION["<|observation|>\nExternal Results"]
    end
    
    subgraph "Special Token Processing"
        TOKENIZER["AutoTokenizer\nfrom_pretrained()"]
        SPECIAL_TOKENS["Special Token\nInjection Prevention"]
    end
    
    subgraph "Response Generation"
        CHAT_METHOD["model.chat()"]
        STREAM_METHOD["model.stream_chat()"]
        GENERATE_METHOD["model.generate()"]
    end
    
    SYSTEM --> USER
    USER --> ASSISTANT
    ASSISTANT --> OBSERVATION
    OBSERVATION --> USER
    
    TOKENIZER --> SPECIAL_TOKENS
    SPECIAL_TOKENS --> CHAT_METHOD
    SPECIAL_TOKENS --> STREAM_METHOD
    SPECIAL_TOKENS --> GENERATE_METHOD
```

Sources: [PROMPT.md:1-44](), [README.md:47-49]()

## Model Variants and Specifications

ChatGLM3 provides multiple model variants optimized for different sequence lengths and use cases:

| Model | Sequence Length | Primary Use Case | HuggingFace ID |
|-------|----------------|------------------|----------------|
| **ChatGLM3-6B** | 8K | Standard dialogue | `THUDM/chatglm3-6b` |
| **ChatGLM3-6B-Base** | 8K | Foundation model for fine-tuning | `THUDM/chatglm3-6b-base` |
| **ChatGLM3-6B-32K** | 32K | Long document processing | `THUDM/chatglm3-6b-32k` |
| **ChatGLM3-6B-128K** | 128K | Extended context understanding | `THUDM/chatglm3-6b-128k` |

### Model Loading Patterns

The system supports multiple model loading approaches through the `transformers` library:

```mermaid
graph LR
    subgraph "Model Loading Methods"
        AUTOMODEL["AutoModel.from_pretrained()"]
        AUTOPEFT["AutoPeftModelForCausalLM"]
        QUANTIZED["quantize(4).cuda()"]
        LOCAL["from_pretrained(local_path)"]
    end
    
    subgraph "Deployment Targets"
        GPU_FP16["GPU FP16\n~13GB VRAM"]
        GPU_QUANTIZED["GPU 4-bit\n~7GB VRAM"]
        CPU_FLOAT32["CPU Float32\n~32GB RAM"]
        MPS_BACKEND["MPS Backend\nApple Silicon"]
    end
    
    AUTOMODEL --> GPU_FP16
    QUANTIZED --> GPU_QUANTIZED
    LOCAL --> CPU_FLOAT32
    LOCAL --> MPS_BACKEND
```

Sources: [README.md:164-187](), [README.md:307-342]()

## System Architecture Overview

ChatGLM3's architecture consists of several interconnected subsystems that work together to provide comprehensive conversational AI capabilities:

### Core System Components

```mermaid
graph TB
    subgraph "Model Layer"
        GLM3_MODEL["ChatGLM3-6B\nAutoModel.from_pretrained()"]
        TOKENIZER_COMP["AutoTokenizer\nfrom_pretrained()"]
        BGE_MODEL["BGE Embedding Model\nSentenceTransformer()"]
    end
    
    subgraph "API Layer - api_server.py"
        FASTAPI_APP["FastAPI()\napp instance"]
        CHAT_ENDPOINT["/v1/chat/completions\ncreate_chat_completion()"]
        MODELS_ENDPOINT["/v1/models\nlist_models()"]
        EMBED_ENDPOINT["/v1/embeddings\nget_embeddings()"]
        HEALTH_ENDPOINT["/health\nhealth()"]
    end
    
    subgraph "Processing Functions - utils.py"
        PROCESS_RESPONSE["process_response()"]
        GENERATE_CHATGLM3["generate_chatglm3()"]
        GENERATE_STREAM["generate_stream_chatglm3()"]
    end
    
    subgraph "Demo Applications"
        WEB_GRADIO["web_demo_gradio.py\nGradio Interface"]
        WEB_STREAMLIT["web_demo_streamlit.py\nStreamlit Interface"]
        CLI_DEMO["cli_demo.py\nCommand Line Interface"]
        COMPOSITE_DEMO["composite_demo/\nMulti-mode Interface"]
    end
    
    GLM3_MODEL --> CHAT_ENDPOINT
    TOKENIZER_COMP --> CHAT_ENDPOINT
    BGE_MODEL --> EMBED_ENDPOINT
    
    CHAT_ENDPOINT --> PROCESS_RESPONSE
    CHAT_ENDPOINT --> GENERATE_CHATGLM3
    CHAT_ENDPOINT --> GENERATE_STREAM
    
    GLM3_MODEL --> WEB_GRADIO
    GLM3_MODEL --> WEB_STREAMLIT
    GLM3_MODEL --> CLI_DEMO
    GLM3_MODEL --> COMPOSITE_DEMO
```

Sources: [openai_api_demo/api_server.py:1-536](), [README.md:148-259]()

### Request Processing Pipeline

```mermaid
graph TB
    subgraph "Client Request Processing"
        HTTP_REQUEST["HTTP Request\nChatCompletionRequest"]
        REQUEST_VALIDATION["Request Validation\nmessages, model, parameters"]
        GEN_PARAMS["Generation Parameters\ntemperature, top_p, max_tokens"]
    end
    
    subgraph "Model Interaction"
        CHAT_METHOD["model.chat(tokenizer, query, history)"]
        STREAM_CHAT["model.stream_chat(tokenizer, query, history)"]
        TOOL_PROCESSING["Tool Call Processing\nprocess_response(use_tool=True)"]
    end
    
    subgraph "Response Generation"
        CHAT_RESPONSE["ChatCompletionResponse"]
        STREAM_RESPONSE["EventSourceResponse\nSSE Stream"]
        FUNCTION_CALL["FunctionCallResponse\nTool Integration"]
    end
    
    HTTP_REQUEST --> REQUEST_VALIDATION
    REQUEST_VALIDATION --> GEN_PARAMS
    GEN_PARAMS --> CHAT_METHOD
    GEN_PARAMS --> STREAM_CHAT
    
    CHAT_METHOD --> TOOL_PROCESSING
    STREAM_CHAT --> TOOL_PROCESSING
    
    TOOL_PROCESSING --> CHAT_RESPONSE
    TOOL_PROCESSING --> STREAM_RESPONSE
    TOOL_PROCESSING --> FUNCTION_CALL
```

Sources: [openai_api_demo/api_server.py:225-341](), [openai_api_demo/api_server.py:343-407]()

## Key Deployment Patterns

ChatGLM3 supports multiple deployment scenarios optimized for different resource constraints and performance requirements:

### Resource Requirements by Deployment Mode

| Deployment Mode | Memory/VRAM | Configuration | Performance |
|----------------|-------------|---------------|-------------|
| **GPU FP16** | ~13GB VRAM | `device='cuda'` | Optimal inference speed |
| **GPU 4-bit Quantized** | ~7GB VRAM | `.quantize(4).cuda()` | Good speed, reduced quality |
| **CPU Deployment** | ~32GB RAM | `.float()` | Slower inference |
| **Multi-GPU** | Distributed | `device_map="auto"` | Parallel processing |

### API Server Deployment

The OpenAI-compatible API server provides a standardized interface for integrating ChatGLM3 into existing applications:

- **Endpoint**: `/v1/chat/completions` supports both streaming and non-streaming responses
- **Models**: Accessible via `/v1/models` endpoint returning `chatglm3-6b` model card
- **Embeddings**: BGE model integration via `/v1/embeddings` endpoint
- **Health Check**: System status monitoring via `/health` endpoint

The server automatically handles conversation format conversion, tool call processing, and response streaming through the `EventSourceResponse` mechanism.

Sources: [openai_api_demo/api_server.py:69-536](), [README.md:250-302](), [README.md:304-385]()

---

# Page: Installation and Quick Start

# Installation and Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_en.md](README_en.md)
- [basic_demo/cli_batch_request_demo.py](basic_demo/cli_batch_request_demo.py)
- [basic_demo/web_demo_gradio.py](basic_demo/web_demo_gradio.py)
- [basic_demo/web_demo_streamlit.py](basic_demo/web_demo_streamlit.py)
- [openai_api_demo/api_server.py](openai_api_demo/api_server.py)

</details>



This guide covers the essential steps to install ChatGLM3 and run your first interaction with the model. It provides the fastest path from installation to a working ChatGLM3 setup, focusing on basic usage patterns and immediate verification that your installation is working.

For detailed hardware requirements and dependency management, see [System Requirements and Dependencies](#1.2). For comprehensive information about the various demo applications available, see [Demo Applications and User Interfaces](#5).

## Installation Process

The installation process involves cloning the repository and installing Python dependencies. ChatGLM3 supports multiple deployment scenarios but follows a consistent installation pattern.

```mermaid
flowchart TD
    A[Clone Repository] --> B[Install Dependencies]
    B --> C[Model Download/Loading]
    C --> D[Choose Interface]
    D --> E[Basic CLI Demo]
    D --> F[Web Interface]
    D --> G[API Server]
    D --> H[Direct Code Usage]
    
    E --> I[Verify Installation]
    F --> I
    G --> I
    H --> I
```

### Repository Setup

First, clone the ChatGLM3 repository and navigate to the project directory:

```bash
git clone https://github.com/THUDM/ChatGLM3
cd ChatGLM3
```

### Dependency Installation

Install the required Python packages using pip:

```bash
pip install -r requirements.txt
```

**Important**: For PyTorch installation, follow the [official PyTorch documentation](https://pytorch.org/get-started/locally/) to ensure the correct version for your hardware configuration.

Sources: [README.md:133-146]()

## Quick Start Options

ChatGLM3 provides multiple ways to interact with the model immediately after installation. Choose the option that best fits your needs for initial testing.

```mermaid
flowchart LR
    subgraph "Model Loading Patterns"
        AutoModel["AutoModel.from_pretrained()"]
        AutoTokenizer["AutoTokenizer.from_pretrained()"]
    end
    
    subgraph "Interaction Methods"
        DirectCode["model.chat()"]
        StreamChat["model.stream_chat()"]
        WebDemo["web_demo_gradio.py"]
        CLIDemo["cli_demo.py"]
        APIServer["api_server.py"]
    end
    
    AutoModel --> DirectCode
    AutoModel --> StreamChat
    AutoModel --> WebDemo
    AutoModel --> CLIDemo
    AutoModel --> APIServer
    
    AutoTokenizer --> DirectCode
    AutoTokenizer --> StreamChat
    AutoTokenizer --> WebDemo
    AutoTokenizer --> CLIDemo
    AutoTokenizer --> APIServer
```

### Direct Code Usage

The most basic way to interact with ChatGLM3 is through direct Python code. This approach loads the model and tokenizer, then uses the `chat()` method for interactions:

```python
from transformers import AutoTokenizer, AutoModel

tokenizer = AutoTokenizer.from_pretrained("THUDM/chatglm3-6b", trust_remote_code=True)
model = AutoModel.from_pretrained("THUDM/chatglm3-6b", trust_remote_code=True, device='cuda')
model = model.eval()

response, history = model.chat(tokenizer, "你好", history=[])
print(response)
```

The model automatically downloads from HuggingFace Hub on first use. For local model loading, see the local loading section below.

Sources: [README.md:163-187]()

### Command Line Demo

For interactive command-line usage, run the CLI demo:

```bash
python basic_demo/cli_demo.py
```

This launches an interactive chat session where you can:
- Enter queries and receive responses
- Type `clear` to reset conversation history  
- Type `stop` to exit the program

Sources: [README.md:230-241]()

### Web Interface Demos

#### Gradio Web Demo

Launch a web-based interface using Gradio:

```bash
python basic_demo/web_demo_gradio.py
```

This provides a user-friendly web interface with adjustable parameters like temperature, top_p, and maximum length.

#### Streamlit Web Demo  

For an alternative web interface, use Streamlit:

```bash
streamlit run basic_demo/web_demo_streamlit.py
```

The Streamlit version typically provides smoother performance in web browsers.

Sources: [README.md:213-228](), [basic_demo/web_demo_gradio.py:1-183](), [basic_demo/web_demo_streamlit.py:1-87]()

### API Server

To deploy ChatGLM3 as an OpenAI-compatible API server:

```bash
cd openai_api_demo
python api_server.py
```

This starts a FastAPI server on `http://127.0.0.1:8000` with endpoints compatible with OpenAI's API format. Test the server with:

```bash
curl -X POST "http://127.0.0.1:8000/v1/chat/completions" \
-H "Content-Type: application/json" \
-d '{"model": "chatglm3-6b", "messages": [{"role": "user", "content": "Hello"}]}'
```

Sources: [README.md:250-303](), [openai_api_demo/api_server.py:529-536]()

## Model Loading Patterns

ChatGLM3 supports different model loading approaches depending on your deployment needs and hardware constraints.

```mermaid
flowchart TD
    subgraph "Model Loading Options"
        HF["HuggingFace Hub<br/>THUDM/chatglm3-6b"]
        Local["Local Path<br/>./chatglm3-6b"]
        MS["ModelScope<br/>ZhipuAI/chatglm3-6b"]
    end
    
    subgraph "Loading Methods"
        Standard["AutoModel.from_pretrained()"]
        Quantized["model.quantize(4)"]
        CPU["model.float()"]
        MPS["model.to('mps')"]
        MultiGPU["device_map='auto'"]
    end
    
    HF --> Standard
    Local --> Standard
    MS --> Standard
    
    Standard --> Quantized
    Standard --> CPU
    Standard --> MPS
    Standard --> MultiGPU
    
    subgraph "Hardware Targets"
        GPU["CUDA GPU<br/>~13GB VRAM"]
        CPUM["CPU Only<br/>~32GB RAM"]
        MAC["Apple Silicon<br/>~13GB Memory"]
        MGPU["Multi-GPU<br/>Distributed"]
    end
    
    Standard --> GPU
    Quantized --> GPU
    CPU --> CPUM
    MPS --> MAC
    MultiGPU --> MGPU
```

### Loading from Local Path

To avoid repeated downloads, first download the model locally:

```bash
# Install Git LFS first
git clone https://huggingface.co/THUDM/chatglm3-6b
```

Then load from the local path:

```python
model = AutoModel.from_pretrained("./chatglm3-6b", trust_remote_code=True, device='cuda')
```

### Hardware-Specific Loading

For quantized loading (reduces VRAM usage):
```python
model = AutoModel.from_pretrained("THUDM/chatglm3-6b", trust_remote_code=True).quantize(4).cuda()
```

For CPU-only deployment:
```python
model = AutoModel.from_pretrained("THUDM/chatglm3-6b", trust_remote_code=True).float()
```

For Apple Silicon Macs:
```python
model = AutoModel.from_pretrained("./chatglm3-6b", trust_remote_code=True).to('mps')
```

Sources: [README.md:189-204](), [README.md:306-342]()

## Verification and Testing

After installation, verify your setup works correctly by testing basic functionality:

```mermaid
flowchart TD
    A["Installation Complete"] --> B["Choose Verification Method"]
    B --> C["Direct Code Test"]
    B --> D["CLI Demo Test"]
    B --> E["Web Demo Test"]
    B --> F["API Server Test"]
    
    C --> G["Check Response Quality"]
    D --> G
    E --> G
    F --> G
    
    G --> H["Installation Verified"]
    G --> I["Troubleshoot Issues"]
    
    I --> J["Check Hardware Requirements"]
    I --> K["Verify Dependencies"]
    I --> L["Check Model Loading"]
```

### Basic Functionality Test

Run this simple test to verify model loading and response generation:

```python
from transformers import AutoTokenizer, AutoModel

print("Loading tokenizer...")
tokenizer = AutoTokenizer.from_pretrained("THUDM/chatglm3-6b", trust_remote_code=True)

print("Loading model...")
model = AutoModel.from_pretrained("THUDM/chatglm3-6b", trust_remote_code=True, device='cuda')
model = model.eval()

print("Testing chat...")
response, history = model.chat(tokenizer, "Hello, please introduce yourself.", history=[])
print(f"Response: {response}")

print("Verification complete!")
```

Expected response should be a coherent introduction from ChatGLM3-6B.

### Common Installation Issues

| Issue | Symptom | Solution |
|-------|---------|----------|
| CUDA out of memory | RuntimeError during model loading | Use quantization: `.quantize(4)` |
| Slow download | HuggingFace download timeout | Use ModelScope or download locally |
| Import errors | Module not found errors | Reinstall requirements: `pip install -r requirements.txt` |
| PyTorch version | CUDA not available warning | Reinstall PyTorch following official guide |

Sources: [README.md:306-315](), [basic_demo/web_demo_gradio.py:72-73]()

## Next Steps

Once you have verified that ChatGLM3 is working correctly, you can explore more advanced features:

- **Fine-tuning**: Customize the model for your specific use case using the fine-tuning framework. See [Fine-tuning and Model Customization](#4)
- **Tool Integration**: Enable ChatGLM3 to call external functions and tools. See [Tool Integration and Function Calling](#6.1)  
- **Production Deployment**: Set up scalable deployment with Docker and hardware optimization. See [Deployment and Production](#7)
- **Advanced Demos**: Explore the comprehensive demo applications including tool usage and code interpretation. See [Demo Applications and User Interfaces](#5)

The basic installation provides access to all ChatGLM3 variants including `ChatGLM3-6B`, `ChatGLM3-6B-32K`, and `ChatGLM3-6B-128K` for different context length requirements.

Sources: [README.md:66-73]()

---

# Page: System Requirements and Dependencies

# System Requirements and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [finetune_demo/finetune_hf.py](finetune_demo/finetune_hf.py)
- [requirements.txt](requirements.txt)

</details>



This document details the hardware, software, and dependency requirements for running ChatGLM3 across different deployment scenarios including basic inference, API serving, fine-tuning, and specialized optimizations.

For installation instructions and quick start guides, see [Installation and Quick Start](#1.1). For deployment-specific configurations, see [Docker Deployment](#7.1) and [Hardware-Specific Deployment Strategies](#7.2).

## Hardware Requirements

ChatGLM3 supports multiple hardware configurations with varying performance characteristics:

### GPU Requirements

| Configuration | GPU Memory | Recommended GPU | Use Case |
|---------------|------------|-----------------|----------|
| Basic Inference | 8GB+ | RTX 3070, V100 | Single-user chat |
| API Server | 12GB+ | RTX 4090, A100 | Multi-user serving |
| Fine-tuning (LoRA) | 16GB+ | RTX A6000, A100 | Parameter-efficient training |
| Fine-tuning (Full) | 40GB+ | A100 80GB, H100 | Full model training |
| Multi-GPU Training | 2x 24GB+ | A100 40GB cluster | Large-scale fine-tuning |

### CPU-Only Deployment

CPU deployment is supported but significantly slower:
- **Memory**: 32GB+ RAM recommended
- **Cores**: 16+ CPU cores for reasonable performance
- **Use Case**: Development, testing, or resource-constrained environments

Sources: [finetune_demo/finetune_hf.py:378-382](), [finetune_demo/finetune_hf.py:504]()

## Python Environment Requirements

### Python Version
- **Required**: Python 3.8+
- **Recommended**: Python 3.10 or 3.11
- **Virtual Environment**: Strongly recommended using `conda` or `venv`

### Core System Dependencies

```mermaid
graph TB
    subgraph "Python Runtime"
        PYTHON["Python 3.8+"]
    end
    
    subgraph "Core ML Framework"
        TORCH["torch>=2.3.0"]
        TRANSFORMERS["transformers==4.40.0"]
        ACCELERATE["accelerate>=0.29.2"]
    end
    
    subgraph "ChatGLM3 Specific"
        CPM_KERNELS["cpm_kernels>=1.0.11"]
        SENTENCEPIECE["sentencepiece>=0.2.0"]
    end
    
    subgraph "Inference Acceleration"
        VLLM["vllm>=0.4.2"]
        SENTENCE_TRANSFORMERS["sentence_transformers>=2.7.0"]
    end
    
    PYTHON --> TORCH
    PYTHON --> TRANSFORMERS
    TORCH --> ACCELERATE
    TRANSFORMERS --> CPM_KERNELS
    TRANSFORMERS --> SENTENCEPIECE
    TORCH --> VLLM
    TRANSFORMERS --> SENTENCE_TRANSFORMERS
```

Sources: [requirements.txt:1-16]()

## Feature-Specific Dependencies

### Web Interface Dependencies

The ChatGLM3 system includes multiple web interface options, each with specific requirements:

```mermaid
graph LR
    subgraph "Web_Frameworks"
        GRADIO["gradio>=4.26.0"]
        STREAMLIT["streamlit>=1.33.0"]
        FASTAPI["fastapi>=0.110.0"]
        UVICORN["uvicorn>=0.29.0"]
    end
    
    subgraph "Web_Features"
        MARKDOWN["mdtex2html>=1.3.0"]
        LATEX["latex2mathml>=3.77.0"]
        SSE["sse-starlette>=2.1.0"]
        PYDANTIC["pydantic>=2.7.1"]
    end
    
    subgraph "Applications"
        COMPOSITE_DEMO["Composite Demo"]
        GRADIO_DEMO["Gradio Interface"]
        API_SERVER["OpenAI API Server"]
    end
    
    GRADIO --> GRADIO_DEMO
    STREAMLIT --> COMPOSITE_DEMO
    FASTAPI --> API_SERVER
    UVICORN --> API_SERVER
    MARKDOWN --> GRADIO_DEMO
    LATEX --> GRADIO_DEMO
    SSE --> API_SERVER
    PYDANTIC --> API_SERVER
```

Sources: [requirements.txt:7](), [requirements.txt:11-16](), [requirements.txt:18-24]()

### Fine-tuning Dependencies

Fine-tuning requires additional specialized libraries:

| Component | Package | Version | Purpose |
|-----------|---------|---------|---------|
| Parameter Efficient Training | `peft` | Latest | LoRA, P-Tuning v2 |
| Dataset Processing | `datasets` | Latest | HuggingFace datasets |
| Text Processing | `jieba` | Latest | Chinese tokenization |
| Evaluation Metrics | `rouge_chinese` | Latest | ROUGE scoring |
| YAML Configuration | `ruamel.yaml` | Latest | Config file parsing |
| CLI Interface | `typer` | Latest | Command-line interface |
| Math Operations | `numpy` | Latest | Numerical computations |
| BLEU Scoring | `nltk` | Latest | Translation metrics |

Sources: [finetune_demo/finetune_hf.py:3](), [finetune_demo/finetune_hf.py:10](), [finetune_demo/finetune_hf.py:13-21]()

### OpenAI API Compatibility

For OpenAI-compatible API server functionality:

```mermaid
graph TB
    subgraph "OpenAI_Compatibility"
        OPENAI_LIB["openai>=1.30.1"]
        TIKTOKEN["tiktoken>=0.6.0"]
        TIMM["timm>=0.9.16"]
    end
    
    subgraph "API_Infrastructure"
        FASTAPI_SERVER["FastAPI Server"]
        SSE_STREAMING["SSE Streaming"]
        PYDANTIC_MODELS["Pydantic Models"]
    end
    
    subgraph "Client_Applications"
        PYTHON_CLIENT["Python OpenAI Client"]
        HTTP_CLIENTS["HTTP/cURL Clients"]
        LANGCHAIN_INTEGRATION["LangChain Integration"]
    end
    
    OPENAI_LIB --> PYTHON_CLIENT
    TIKTOKEN --> FASTAPI_SERVER
    TIMM --> FASTAPI_SERVER
    
    FASTAPI_SERVER --> HTTP_CLIENTS
    SSE_STREAMING --> PYTHON_CLIENT
    PYDANTIC_MODELS --> LANGCHAIN_INTEGRATION
```

Sources: [requirements.txt:18-25]()

### LangChain Integration

For agent workflows and external tool integration:

- `langchain>=0.2.1` - Core LangChain framework
- `langchain_community>=0.2.0` - Community integrations
- `langchainhub>=0.1.15` - Pre-built prompts and chains
- `arxiv>=2.1.0` - Academic paper access

Sources: [requirements.txt:26-31]()

## System Requirements by Deployment Scenario

### Basic Inference Setup

**Minimum Requirements:**
- 8GB GPU memory or 16GB RAM (CPU)
- Python 3.8+
- Core dependencies: `torch`, `transformers`, `cpm_kernels`

**Installation Command:**
```bash
pip install torch transformers cpm_kernels sentencepiece
```

### API Server Deployment

**Requirements:**
- 12GB+ GPU memory
- Additional packages: `fastapi`, `uvicorn`, `sse-starlette`
- Optional: `openai` for client testing

**Key Components:**
- FastAPI server ([api_server.py]())
- Streaming support via Server-Sent Events
- OpenAI-compatible endpoints

### Fine-tuning Environment

**Requirements:**
- 16GB+ GPU memory (LoRA) or 40GB+ (full fine-tuning)
- Complete fine-tuning stack including `peft`, `datasets`, evaluation metrics

**Multi-GPU Support:**
- DeepSpeed integration for distributed training
- Configuration files: `ds_zero_2.json`, `ds_zero_3.json`

Sources: [finetune_demo/finetune_hf.py:1-40]()

### Production Deployment

**Additional Considerations:**
- Logging: `loguru~=0.7.2`
- Jupyter integration: `jupyter_client>=8.6.1`
- Container support: Docker with NVIDIA runtime
- Load balancing for multi-instance deployment

## Installation Verification

After installing dependencies, verify the installation:

### Core Functionality Test
```python
from transformers import AutoTokenizer, AutoModel
tokenizer = AutoTokenizer.from_pretrained("THUDM/chatglm3-6b", trust_remote_code=True)
model = AutoModel.from_pretrained("THUDM/chatglm3-6b", trust_remote_code=True)
```

### GPU Availability Check
```python
import torch
print(f"CUDA available: {torch.cuda.is_available()}")
print(f"GPU count: {torch.cuda.device_count()}")
```

### API Server Test
```bash
python api_server.py
curl http://localhost:8000/health
```

Sources: [requirements.txt:1-31](), [finetune_demo/finetune_hf.py:384-416]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_en.md](README_en.md)
- [basic_demo/cli_demo.py](basic_demo/cli_demo.py)
- [composite_demo/client.py](composite_demo/client.py)
- [openai_api_demo/api_server.py](openai_api_demo/api_server.py)

</details>



This document explains the fundamental architecture of ChatGLM3, focusing on the core model and tokenizer components that serve as the foundation for all other system functionality. It covers model loading patterns, tokenization mechanisms, and the primary interaction methods that enable chat, tool usage, and code interpretation capabilities.

For information about specific API implementations, see [API Server and Client Systems](#3). For details about fine-tuning workflows, see [Fine-tuning and Model Customization](#4). For user-facing applications, see [Demo Applications and User Interfaces](#5).

## Foundation Components

The ChatGLM3 architecture is built around two primary components that form the core of all system interactions: the language model and the tokenizer. These components are consistently initialized across all applications in the codebase.

```mermaid
graph TB
    subgraph "Model Variants"
        BASE["ChatGLM3-6B-Base<br/>Pre-trained foundation"]
        CHAT["ChatGLM3-6B<br/>Instruction-tuned"]
        LONG32["ChatGLM3-6B-32K<br/>Extended context"]
        LONG128["ChatGLM3-6B-128K<br/>Long context"]
    end
    
    subgraph "Loading Methods"
        STANDARD["AutoModel.from_pretrained()"]
        QUANTIZED["model.quantize(4)"]
        PEFT_LOAD["AutoPeftModelForCausalLM"]
        CPU_LOAD["model.float()"]
    end
    
    subgraph "Tokenizer System"
        TOKENIZER["AutoTokenizer.from_pretrained()"]
        BUILD_INPUT["tokenizer.build_chat_input()"]
        SPECIAL_TOKENS["Special tokens:<br/><|system|>, <|user|>, <|assistant|>"]
    end
    
    BASE --> STANDARD
    CHAT --> STANDARD
    LONG32 --> STANDARD
    LONG128 --> STANDARD
    
    STANDARD --> QUANTIZED
    STANDARD --> CPU_LOAD
    STANDARD --> PEFT_LOAD
    
    TOKENIZER --> BUILD_INPUT
    TOKENIZER --> SPECIAL_TOKENS
    
    BUILD_INPUT --> STANDARD
```

**Sources:** [basic_demo/cli_demo.py:8-9](), [openai_api_demo/api_server.py:531-532](), [composite_demo/client.py:128](), [README.md:66-73]()

## Model Loading Architecture

The model loading system supports multiple configurations and deployment scenarios through a consistent initialization pattern. All applications in the codebase follow the same fundamental approach while allowing for deployment-specific customizations.

### Standard Loading Pattern

```mermaid
graph LR
    ENV_VARS["Environment Variables<br/>MODEL_PATH<br/>TOKENIZER_PATH"] --> PATHS["Path Resolution"]
    PATHS --> TOKEN_INIT["AutoTokenizer.from_pretrained()"]
    PATHS --> MODEL_INIT["AutoModel.from_pretrained()"]
    
    TOKEN_INIT --> TRUST["trust_remote_code=True"]
    MODEL_INIT --> TRUST
    MODEL_INIT --> DEVICE["device_map='auto'"]
    MODEL_INIT --> EVAL["model.eval()"]
    
    EVAL --> READY["Ready for Inference"]
```

The core loading pattern is implemented identically across applications:

| Component | Configuration | Purpose |
|-----------|---------------|---------|
| `MODEL_PATH` | Environment variable or default `'THUDM/chatglm3-6b'` | Specifies model location |
| `TOKENIZER_PATH` | Environment variable or MODEL_PATH | Tokenizer location |
| `trust_remote_code=True` | Required parameter | Enables custom model code |
| `device_map="auto"` | Automatic device placement | Handles multi-GPU scenarios |
| `.eval()` | Evaluation mode | Disables training behaviors |

**Sources:** [basic_demo/cli_demo.py:5-9](), [openai_api_demo/api_server.py:54-55,531-532](), [composite_demo/client.py:18-21,151]()

### Specialized Loading Configurations

```mermaid
graph TB
    subgraph "Quantization Loading"
        QUANT_LOAD["AutoModel.from_pretrained()"]
        QUANT_LOAD --> QUANTIZE["model.quantize(4)"]
        QUANTIZE --> CUDA["model.cuda()"]
    end
    
    subgraph "P-Tuning Loading"
        PT_CHECK["PT_PATH checkpoint"]
        PT_CHECK --> CONFIG["AutoConfig with pre_seq_len"]
        CONFIG --> PT_MODEL["AutoModel with config"]
        PT_MODEL --> PREFIX_LOAD["Load prefix_encoder weights"]
    end
    
    subgraph "CPU Loading"
        CPU_MODEL["AutoModel.from_pretrained()"]
        CPU_MODEL --> FLOAT["model.float()"]
    end
    
    subgraph "Multi-GPU Loading"
        MULTI_MODEL["AutoModel.from_pretrained()"]
        MULTI_MODEL --> ACCELERATE["device_map='auto'"]
        ACCELERATE --> AUTO_SPLIT["Automatic model sharding"]
    end
```

**Sources:** [composite_demo/client.py:130-153](), [README.md:310-311,320-321,341-342]()

## Tokenizer System Architecture

The tokenizer system handles conversation formatting and special token management, providing the interface between natural language inputs and model tokens.

```mermaid
graph TB
    subgraph "Tokenizer Initialization"
        TOKEN_PATH["TOKENIZER_PATH"]
        TOKEN_PATH --> AUTO_TOK["AutoTokenizer.from_pretrained()"]
        AUTO_TOK --> TRUST_TOK["trust_remote_code=True"]
    end
    
    subgraph "Core Methods"
        BUILD_CHAT["build_chat_input()"]
        DECODE["decode()"]
        GET_CMD["get_command()"]
        EOS_ID["eos_token_id"]
    end
    
    subgraph "Special Tokens"
        SYSTEM["<|system|>"]
        USER["<|user|>"] 
        ASSISTANT["<|assistant|>"]
        OBSERVATION["<|observation|>"]
        TOOL_CALL["Tool call formatting"]
    end
    
    TRUST_TOK --> BUILD_CHAT
    TRUST_TOK --> DECODE
    TRUST_TOK --> GET_CMD
    TRUST_TOK --> EOS_ID
    
    BUILD_CHAT --> SYSTEM
    BUILD_CHAT --> USER
    BUILD_CHAT --> ASSISTANT
    GET_CMD --> USER
    GET_CMD --> OBSERVATION
```

### Conversation Input Processing

The `build_chat_input()` method transforms conversation history into model inputs:

```mermaid
graph LR
    QUERY["User Query"] --> BUILD["build_chat_input()"]
    HISTORY["Conversation History"] --> BUILD
    ROLE["Role Assignment"] --> BUILD
    
    BUILD --> INPUT_IDS["input_ids"]
    BUILD --> ATTENTION["attention_mask"]
    BUILD --> POSITION["position_ids"]
    
    INPUT_IDS --> DEVICE["to(device)"]
    ATTENTION --> DEVICE
    POSITION --> DEVICE
```

**Sources:** [composite_demo/client.py:84,86](), [composite_demo/client.py:70-71]()

## Core Interaction Patterns

ChatGLM3 provides four primary interaction methods that serve different use cases across the system architecture.

### Interaction Method Overview

```mermaid
graph TB
    subgraph "High-Level Methods"
        CHAT["model.chat()"]
        STREAM_CHAT["model.stream_chat()"]
    end
    
    subgraph "Low-Level Methods"
        GENERATE["model.generate()"]
        STREAM_GEN["model.stream_generate()"]
    end
    
    subgraph "Parameters"
        TEMP["temperature"]
        TOP_P["top_p"]
        MAX_TOKENS["max_new_tokens"]
        REP_PEN["repetition_penalty"]
    end
    
    CHAT --> GENERATE
    STREAM_CHAT --> STREAM_GEN
    
    TEMP --> CHAT
    TEMP --> STREAM_CHAT
    TOP_P --> CHAT
    TOP_P --> STREAM_CHAT
    MAX_TOKENS --> CHAT
    MAX_TOKENS --> STREAM_CHAT
    REP_PEN --> CHAT
    REP_PEN --> STREAM_CHAT
```

### Stream Chat Implementation

The streaming interface provides real-time token generation with conversation state management:

```mermaid
graph TB
    QUERY["User Query"] --> BUILD_INPUT["tokenizer.build_chat_input()"]
    HISTORY["History State"] --> BUILD_INPUT
    BUILD_INPUT --> INPUTS["Model Inputs"]
    
    INPUTS --> STREAM_GEN["model.stream_generate()"]
    PAST_KV["past_key_values"] --> STREAM_GEN
    
    STREAM_GEN --> DECODE_LOOP["Token Decode Loop"]
    DECODE_LOOP --> RESPONSE["Incremental Response"]
    DECODE_LOOP --> NEW_HISTORY["Updated History"]
    DECODE_LOOP --> NEW_KV["Updated past_key_values"]
    
    EOS_CHECK{"EOS Token?"} --> DECODE_LOOP
    EOS_CHECK -->|Yes| COMPLETE["Generation Complete"]
    EOS_CHECK -->|No| CONTINUE["Continue Generation"]
    CONTINUE --> DECODE_LOOP
```

**Sources:** [basic_demo/cli_demo.py:43-46](), [composite_demo/client.py:110-112,115-116]()

### Generation Parameter Control

| Parameter | Purpose | Default Range | Usage Context |
|-----------|---------|---------------|---------------|
| `temperature` | Controls randomness | 0.01-1.0 | All generation methods |
| `top_p` | Nucleus sampling threshold | 0.1-1.0 | All generation methods |
| `max_new_tokens` | Maximum tokens to generate | 256-8192 | Token limit control |
| `repetition_penalty` | Reduces repetition | 1.0-1.2 | Quality improvement |
| `do_sample` | Enable sampling | True/False | Deterministic vs random |

**Sources:** [composite_demo/client.py:72-81](), [basic_demo/cli_demo.py:43-44]()

## System Integration Architecture

The core model and tokenizer components are integrated consistently across all system applications, forming a shared foundation that enables different interaction modes.

### Application Integration Pattern

```mermaid
graph TB
    subgraph "Core Components"
        MODEL_CORE["AutoModel + AutoTokenizer"]
    end
    
    subgraph "Application Layer"
        CLI["CLI Demo<br/>cli_demo.py"]
        API["API Server<br/>api_server.py"]
        COMPOSITE["Composite Demo<br/>client.py"]
        WEB["Web Demos<br/>gradio/streamlit"]
    end
    
    subgraph "Interaction Methods"
        CHAT_METHOD["chat()"]
        STREAM_METHOD["stream_chat()"]
        GEN_METHOD["generate()"]
    end
    
    MODEL_CORE --> CLI
    MODEL_CORE --> API
    MODEL_CORE --> COMPOSITE
    MODEL_CORE --> WEB
    
    CLI --> STREAM_METHOD
    API --> CHAT_METHOD
    API --> STREAM_METHOD
    COMPOSITE --> STREAM_METHOD
    WEB --> CHAT_METHOD
    WEB --> STREAM_METHOD
```

### Initialization Consistency

All applications follow a consistent initialization pattern that ensures compatibility and shared behavior:

| Application | Model Loading | Tokenizer Loading | Device Placement |
|-------------|---------------|-------------------|------------------|
| `cli_demo.py` | `AutoModel.from_pretrained()` | `AutoTokenizer.from_pretrained()` | `device_map="auto"` |
| `api_server.py` | `AutoModel.from_pretrained()` | `AutoTokenizer.from_pretrained()` | `device_map="auto"` |
| `client.py` | `AutoModel.from_pretrained()` | `AutoTokenizer.from_pretrained()` | `device_map="auto"` |

This consistency enables:
- Uniform model behavior across applications
- Shared configuration management via environment variables
- Compatible conversation state handling
- Consistent special token processing

**Sources:** [basic_demo/cli_demo.py:8-9](), [openai_api_demo/api_server.py:531-532](), [composite_demo/client.py:128,151]()

---

# Page: Model and Tokenizer System

# Model and Tokenizer System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [basic_demo/cli_demo.py](basic_demo/cli_demo.py)
- [composite_demo/client.py](composite_demo/client.py)

</details>



This document covers the core model and tokenizer components that form the foundation of the ChatGLM3 system. It explains how the ChatGLM3-6B model is loaded, configured, and initialized, along with the tokenization system that handles text processing and conversation formatting. For information about the conversation format specification and role tokens, see [Conversation Format Specification](#2.2). For deployment-specific model configurations, see [Hardware-Specific Deployment Strategies](#7.2).

## Overview

The ChatGLM3 model and tokenizer system provides the core language processing capabilities through several key components:

- **AutoModel Loading**: Handles various model loading patterns including standard, P-Tuning v2, and quantized variants
- **AutoTokenizer Integration**: Manages text tokenization with ChatGLM3-specific methods and special tokens
- **Configuration Management**: Environment-based configuration for flexible deployment scenarios
- **Generation Interface**: Provides both streaming and non-streaming text generation capabilities

## Model Loading Architecture

The ChatGLM3 system supports multiple model loading patterns to accommodate different deployment scenarios and optimization requirements.

### Model Loading Patterns

```mermaid
graph TB
    subgraph "Environment Configuration"
        MODEL_PATH["MODEL_PATH<br/>Default: 'THUDM/chatglm3-6b'"]
        PT_PATH["PT_PATH<br/>P-Tuning checkpoint path"]
        PRE_SEQ_LEN["PRE_SEQ_LEN<br/>Default: 128"]
        TOKENIZER_PATH["TOKENIZER_PATH<br/>Default: MODEL_PATH"]
    end
    
    subgraph "Loading Decision Logic"
        PT_CHECK["PT_PATH exists?"]
        LOAD_STANDARD["Standard Loading"]
        LOAD_PT["P-Tuning v2 Loading"]
    end
    
    subgraph "Model Initialization"
        AUTO_CONFIG["AutoConfig.from_pretrained()"]
        AUTO_MODEL["AutoModel.from_pretrained()"]
        PREFIX_LOAD["Load prefix_encoder weights"]
        DEVICE_MAP["device_map='auto'"]
        EVAL_MODE[".eval()"]
    end
    
    subgraph "Optional Optimizations"
        QUANTIZE["Quantization<br/>.quantize(bits=4/8)"]
        CUDA_DEVICE[".cuda()"]
    end
    
    MODEL_PATH --> PT_CHECK
    PT_PATH --> PT_CHECK
    PRE_SEQ_LEN --> AUTO_CONFIG
    
    PT_CHECK -->|"Yes"| LOAD_PT
    PT_CHECK -->|"No"| LOAD_STANDARD
    
    LOAD_PT --> AUTO_CONFIG
    AUTO_CONFIG --> AUTO_MODEL
    AUTO_MODEL --> PREFIX_LOAD
    PREFIX_LOAD --> EVAL_MODE
    
    LOAD_STANDARD --> AUTO_MODEL
    AUTO_MODEL --> DEVICE_MAP
    DEVICE_MAP --> EVAL_MODE
    
    EVAL_MODE --> QUANTIZE
    QUANTIZE --> CUDA_DEVICE
```

Sources: [composite_demo/client.py:126-154](), [basic_demo/cli_demo.py:5-11]()

### Standard Model Loading

The standard loading pattern uses HuggingFace's `AutoModel` with automatic device mapping:

| Component | Implementation | Configuration |
|-----------|---------------|---------------|
| Model Class | `AutoModel.from_pretrained()` | `trust_remote_code=True` |
| Device Strategy | `device_map="auto"` | Automatic GPU/CPU allocation |
| Evaluation Mode | `.eval()` | Disables dropout and batch norm |
| Quantization | Optional `.quantize(bits=4)` | Requires CUDA device |

Sources: [composite_demo/client.py:151](), [basic_demo/cli_demo.py:9]()

### P-Tuning v2 Model Loading

For fine-tuned models using P-Tuning v2, the system loads additional prefix encoder weights:

```mermaid
graph LR
    subgraph "P-Tuning v2 Loading Process"
        CONFIG["AutoConfig<br/>pre_seq_len=PRE_SEQ_LEN"]
        MODEL_LOAD["AutoModel.from_pretrained()"]
        CHECKPOINT["torch.load(pytorch_model.bin)"]
        KEY_FILTER["Filter prefix_encoder keys"]
        STATE_LOAD["prefix_encoder.load_state_dict()"]
    end
    
    CONFIG --> MODEL_LOAD
    MODEL_LOAD --> CHECKPOINT
    CHECKPOINT --> KEY_FILTER
    KEY_FILTER --> STATE_LOAD
```

Sources: [composite_demo/client.py:130-149]()

## Tokenizer System

The tokenizer system handles text processing and provides ChatGLM3-specific functionality for conversation management and special token handling.

### Tokenizer Initialization and Configuration

```mermaid
graph TB
    subgraph "Tokenizer Loading"
        TOKENIZER_PATH_ENV["TOKENIZER_PATH<br/>Environment Variable"]
        AUTO_TOKENIZER["AutoTokenizer.from_pretrained()"]
        TRUST_CODE["trust_remote_code=True"]
    end
    
    subgraph "Special Methods"
        BUILD_CHAT["build_chat_input()"]
        GET_COMMAND["get_command()"]
        DECODE_METHOD["decode()"]
    end
    
    subgraph "Special Tokens"
        EOS_TOKEN["eos_token_id"]
        USER_CMD["<|user|>"]
        OBS_CMD["<|observation|>"]
    end
    
    TOKENIZER_PATH_ENV --> AUTO_TOKENIZER
    AUTO_TOKENIZER --> TRUST_CODE
    TRUST_CODE --> BUILD_CHAT
    TRUST_CODE --> GET_COMMAND
    TRUST_CODE --> DECODE_METHOD
    
    GET_COMMAND --> USER_CMD
    GET_COMMAND --> OBS_CMD
    AUTO_TOKENIZER --> EOS_TOKEN
```

Sources: [composite_demo/client.py:128](), [basic_demo/cli_demo.py:8](), [composite_demo/client.py:70-71]()

### Chat Input Building

The `build_chat_input()` method processes conversation history into model-ready input tensors:

| Parameter | Purpose | Usage |
|-----------|---------|-------|
| `query` | Current user input | Required string input |
| `history` | Previous conversation turns | List of role-content pairs |
| `role` | Current speaker role | Defaults to "user" |

The method handles:
- Conversation history formatting
- Role token insertion
- Input tensor preparation
- Device placement

Sources: [composite_demo/client.py:84-86]()

## Model Variants and Configurations

### Quantization Support

The system supports optional quantization for memory-efficient deployment:

```mermaid
graph LR
    subgraph "Quantization Options"
        INT4["4-bit Quantization<br/>.quantize(bits=4)"]
        INT8["8-bit Quantization<br/>.quantize(bits=8)"]
        CUDA_REQ["CUDA Required"]
        DEVICE_MAP_REMOVE["Remove device_map='auto'"]
    end
    
    subgraph "Trade-offs"
        MEMORY_SAVE["Memory Savings"]
        SPEED_IMPACT["Inference Speed"]
        ACCURACY_IMPACT["Model Accuracy"]
    end
    
    INT4 --> CUDA_REQ
    INT8 --> CUDA_REQ
    CUDA_REQ --> DEVICE_MAP_REMOVE
    
    INT4 --> MEMORY_SAVE
    INT4 --> SPEED_IMPACT
    INT4 --> ACCURACY_IMPACT
```

Sources: [composite_demo/client.py:141-142](), [composite_demo/client.py:152-153](), [basic_demo/cli_demo.py:10-11]()

### Environment-Based Configuration

The system uses environment variables for flexible configuration:

| Variable | Default | Purpose |
|----------|---------|---------|
| `MODEL_PATH` | `'THUDM/chatglm3-6b'` | HuggingFace model identifier |
| `TOKENIZER_PATH` | `MODEL_PATH` | Tokenizer path (can differ from model) |
| `PT_PATH` | `None` | P-Tuning v2 checkpoint directory |
| `PRE_SEQ_LEN` | `128` | Prefix sequence length for P-Tuning |

Sources: [composite_demo/client.py:18-21](), [basic_demo/cli_demo.py:5-6]()

## Integration with Generation System

### Stream Generation Interface

The model provides streaming generation capabilities through the `stream_chat()` method:

```mermaid
graph TB
    subgraph "Stream Generation Components"
        LOGITS_PROC["LogitsProcessorList"]
        INVALID_SCORE["InvalidScoreLogitsProcessor"]
        EOS_TOKENS["EOS Token IDs"]
        GEN_KWARGS["Generation Parameters"]
    end
    
    subgraph "Generation Flow"
        INPUT_BUILD["Build Chat Input"]
        POSITION_IDS["Update Position IDs"]
        ATTENTION_MASK["Build Attention Mask"]
        STREAM_GEN["stream_generate()"]
        TOKEN_DECODE["Token Decoding"]
    end
    
    subgraph "Parameters"
        MAX_TOKENS["max_new_tokens"]
        TOP_P["top_p"]
        TEMPERATURE["temperature"]
        REP_PENALTY["repetition_penalty"]
    end
    
    LOGITS_PROC --> INVALID_SCORE
    INVALID_SCORE --> GEN_KWARGS
    EOS_TOKENS --> GEN_KWARGS
    
    INPUT_BUILD --> POSITION_IDS
    POSITION_IDS --> ATTENTION_MASK
    ATTENTION_MASK --> STREAM_GEN
    STREAM_GEN --> TOKEN_DECODE
    
    MAX_TOKENS --> GEN_KWARGS
    TOP_P --> GEN_KWARGS
    TEMPERATURE --> GEN_KWARGS
    REP_PENALTY --> GEN_KWARGS
```

Sources: [composite_demo/client.py:40-123]()

### Key Generation Parameters

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `max_new_tokens` | `256` | Maximum tokens to generate |
| `top_p` | `0.8` | Nucleus sampling parameter |
| `temperature` | `0.8` | Sampling temperature |
| `repetition_penalty` | `1.0` | Repetition penalty factor |
| `do_sample` | `True` | Enable sampling vs greedy |

Sources: [composite_demo/client.py:72-81]()

## Client Implementation Patterns

### HFClient Architecture

The `HFClient` class provides the primary interface for model and tokenizer integration:

```mermaid
graph TB
    subgraph "HFClient Class"
        INIT["__init__()"]
        MODEL_ATTR["self.model"]
        TOKENIZER_ATTR["self.tokenizer"]
        GEN_STREAM["generate_stream()"]
    end
    
    subgraph "Initialization Dependencies"
        MODEL_PATH_PARAM["model_path"]
        TOKENIZER_PATH_PARAM["tokenizer_path"]
        PT_CHECKPOINT["pt_checkpoint"]
    end
    
    subgraph "Stream Interface"
        SYSTEM_PARAM["system: str | None"]
        TOOLS_PARAM["tools: list[dict] | None"]
        HISTORY_PARAM["history: list[Conversation]"]
        PARAMS["**parameters: Any"]
    end
    
    MODEL_PATH_PARAM --> INIT
    TOKENIZER_PATH_PARAM --> INIT
    PT_CHECKPOINT --> INIT
    
    INIT --> MODEL_ATTR
    INIT --> TOKENIZER_ATTR
    INIT --> GEN_STREAM
    
    SYSTEM_PARAM --> GEN_STREAM
    TOOLS_PARAM --> GEN_STREAM
    HISTORY_PARAM --> GEN_STREAM
    PARAMS --> GEN_STREAM
```

Sources: [composite_demo/client.py:125-199]()

The `HFClient` handles conversation format conversion and integrates with the broader ChatGLM3 ecosystem by providing a standardized interface for text generation across different demo applications and API servers.

Sources: [composite_demo/client.py:155-199]()

---

# Page: Conversation Format Specification

# Conversation Format Specification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PROMPT.md](PROMPT.md)
- [PROMPT_en.md](PROMPT_en.md)
- [composite_demo/README_en.md](composite_demo/README_en.md)

</details>



This document describes ChatGLM3's structured conversation format, which serves as the foundation for all interactions with the model across different modes including basic chat, tool calling, and code interpretation. The format is designed to prevent injection attacks while providing a unified interface for various AI capabilities.

For information about the actual model and tokenizer implementation details, see [Model and Tokenizer System](#2.1). For API-level usage of these conversation formats, see [OpenAI-Compatible API Server](#3.1).

## Purpose and Design Goals

ChatGLM3 employs a specialized conversation format to address two critical requirements:

1. **Security**: Prevent injection attacks from user input by using special tokens that cannot be encoded from text
2. **Unification**: Provide a consistent format across different interaction modes (Chat, Tool & Agent, Code Interpreter)

The format structures conversations as a sequence of role-based messages, where each role has specific constraints and capabilities within the conversation flow.

## Overall Conversation Structure

A ChatGLM3 conversation consists of multiple message exchanges, where each message contains a role header and content. The basic structure follows this pattern:

```mermaid
graph TD
    CONV["Conversation"] --> MSG1["Message 1"]
    CONV --> MSG2["Message 2"]
    CONV --> MSG3["Message N"]
    
    MSG1 --> HEADER1["Role Header<br/>&lt;|role|&gt;{metadata}"]
    MSG1 --> CONTENT1["Message Content<br/>(plain text)"]
    
    MSG2 --> HEADER2["Role Header<br/>&lt;|role|&gt;{metadata}"]
    MSG2 --> CONTENT2["Message Content<br/>(plain text)"]
    
    MSG3 --> HEADER3["Role Header<br/>&lt;|role|&gt;{metadata}"]
    MSG3 --> CONTENT3["Message Content<br/>(plain text)"]
```

**Conversation Structure Components**
Sources: [PROMPT.md:6-14](), [PROMPT_en.md:6-14]()

## Role Token Specification

The conversation format defines four distinct role tokens, each with specific usage rules and constraints:

| Role Token | Purpose | Usage Rules | Metadata Support |
|------------|---------|-------------|------------------|
| `<|system|>` | System instructions and configuration | Must appear only at conversation beginning | Plain text |
| `<|user|>` | User messages and queries | Cannot appear consecutively | None |
| `<|assistant|>` | AI assistant responses | Must follow `<|user|>` message | Optional (e.g., `interpreter`) |
| `<|observation|>` | External tool/code execution results | Must follow `<|assistant|>` message | None |

```mermaid
flowchart LR
    START[("Conversation Start")] --> SYSTEM["&lt;|system|&gt;<br/>System Message"]
    SYSTEM --> USER1["&lt;|user|&gt;<br/>User Message"]
    START --> USER1
    
    USER1 --> ASSISTANT1["&lt;|assistant|&gt;<br/>Assistant Response"]
    ASSISTANT1 --> OBS1["&lt;|observation|&gt;<br/>External Result"]
    ASSISTANT1 --> USER2["&lt;|user|&gt;<br/>Next User Message"]
    OBS1 --> ASSISTANT2["&lt;|assistant|&gt;<br/>Assistant Response"]
    USER2 --> ASSISTANT2
    
    ASSISTANT2 --> USER3["&lt;|user|&gt;<br/>..."]
    ASSISTANT2 --> OBS2["&lt;|observation|&gt;<br/>..."]
```

**Role Token Flow and Constraints**
Sources: [PROMPT.md:17-30](), [PROMPT_en.md:16-28]()

## Security Design

The conversation format implements security through a two-tier token system:

```mermaid
graph TD
    INPUT["User Input Text"] --> TOKENIZER["Tokenizer Processing"]
    
    subgraph "Role Header Processing"
        SPECIAL["Special Tokens<br/>&lt;|role|&gt;"]
        METADATA["Metadata<br/>(plain text)"]
    end
    
    subgraph "Security Layer"
        PREVENT["Injection Prevention<br/>Special tokens cannot be<br/>encoded from text"]
        VALIDATE["Role Validation<br/>Enforce conversation rules"]
    end
    
    TOKENIZER --> SPECIAL
    TOKENIZER --> METADATA
    SPECIAL --> PREVENT
    METADATA --> VALIDATE
    PREVENT --> SAFE["Safe Conversation<br/>Structure"]
    VALIDATE --> SAFE
```

**Security Architecture**
Sources: [PROMPT.md:22](), [PROMPT_en.md:21]()

The `<|role|>` portions use special tokens that cannot be generated through normal text encoding, preventing users from injecting fake role headers. The metadata sections use plain text for legitimate configuration needs.

## Conversation Scenarios

### Multi-turn Dialogue

The simplest conversation type involves only three roles: `<|system|>`, `<|user|>`, and `<|assistant|>`.

```mermaid
sequenceDiagram
    participant S as "&lt;|system|&gt;"
    participant U as "&lt;|user|&gt;"
    participant A as "&lt;|assistant|&gt;"
    
    S->>A: "You are ChatGLM3, a large language model..."
    U->>A: "Hello"
    A->>U: "Hello, I'm ChatGLM3. What can I assist you today?"
    U->>A: "Follow-up question"
    A->>U: "Response to follow-up"
```

**Basic Multi-turn Conversation Flow**
Sources: [PROMPT.md:35-44](), [PROMPT_en.md:34-43]()

### Tool Calling Workflow

Tool calling introduces a more complex pattern where the assistant can invoke external functions and receive results through `<|observation|>` messages.

```mermaid
sequenceDiagram
    participant S as "&lt;|system|&gt;"
    participant U as "&lt;|user|&gt;"
    participant A as "&lt;|assistant|&gt;"
    participant O as "&lt;|observation|&gt;"
    participant Tool as "External Tool"
    
    S->>A: "Tool definitions and instructions"
    U->>A: "Request requiring tool use"
    A->>A: "Initial response"
    A->>Tool: "Tool call with parameters"
    Note over A,Tool: get_current_weather
    Tool->>O: "Tool execution result"
    O->>A: '{"temperature": 22}'
    A->>U: "Final response with tool result"
```

**Tool Calling Conversation Pattern**
Sources: [PROMPT.md:46-79](), [PROMPT_en.md:45-78]()

The assistant may generate multiple consecutive messages: first a natural language response, then a tool call with metadata indicating the specific tool (e.g., `<|assistant|>get_current_weather`).

### Code Interpreter Mode

Code interpretation follows a similar pattern but uses the `interpreter` metadata to indicate code execution:

```mermaid
sequenceDiagram
    participant S as "&lt;|system|&gt;"
    participant U as "&lt;|user|&gt;"
    participant A as "&lt;|assistant|&gt;"
    participant O as "&lt;|observation|&gt;"
    participant Jupyter as "Jupyter Environment"
    
    S->>A: "Code interpreter system instructions"
    U->>A: "Task requiring code execution"
    A->>A: "Analysis and approach"
    A->>Jupyter: "Python code block"
    Note over A,Jupyter: &lt;|assistant|&gt;interpreter
    Jupyter->>O: "Execution result"
    O->>A: "Result data"
    A->>U: "Interpretation of results"
    A->>Jupyter: "Additional code if needed"
    Jupyter->>O: "More results"
    O->>A: "Additional data"
    A->>U: "Final conclusion"
```

**Code Interpreter Conversation Flow**
Sources: [PROMPT.md:81-201](), [PROMPT_en.md:80-201]()

## Implementation Integration

The conversation format integrates with various system components across the ChatGLM3 codebase:

```mermaid
graph TB
    subgraph "Format Usage in Codebase"
        COMPOSITE["composite_demo/main.py<br/>Streamlit Interface"]
        API["openai_api_demo/api_server.py<br/>OpenAI API Server"]
        CLI["basic_demo/cli_demo.py<br/>Command Line Interface"]
        FINETUNE["finetune_demo/finetune_hf.py<br/>Training Pipeline"]
    end
    
    subgraph "Core Processing"
        TOKENIZER["AutoTokenizer<br/>Special Token Handling"]
        MODEL["ChatGLM3-6B Model<br/>Conversation Processing"]
        TOOLS["tool_registry.py<br/>Tool Integration"]
    end
    
    subgraph "Format Components"
        SYSTEM_MSG["&lt;|system|&gt;<br/>System Instructions"]
        USER_MSG["&lt;|user|&gt;<br/>User Input"]
        ASSISTANT_MSG["&lt;|assistant|&gt;<br/>Model Response"]
        OBS_MSG["&lt;|observation|&gt;<br/>External Results"]
    end
    
    COMPOSITE --> TOKENIZER
    API --> TOKENIZER
    CLI --> TOKENIZER
    FINETUNE --> TOKENIZER
    
    TOKENIZER --> MODEL
    TOOLS --> ASSISTANT_MSG
    
    MODEL --> SYSTEM_MSG
    MODEL --> USER_MSG
    MODEL --> ASSISTANT_MSG
    MODEL --> OBS_MSG
```

**System Integration Points**
Sources: [composite_demo/README_en.md:39-44](), [PROMPT.md:1-30]()

The conversation format serves as the universal interface between user applications and the ChatGLM3 model, ensuring consistent behavior across different interaction modes while maintaining security and preventing injection attacks through its special token design.

---

# Page: API Server and Client Systems

# API Server and Client Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_en.md](README_en.md)
- [openai_api_demo/api_server.py](openai_api_demo/api_server.py)
- [openai_api_demo/openai_api_request.py](openai_api_demo/openai_api_request.py)
- [openai_api_demo/utils.py](openai_api_demo/utils.py)

</details>



This document covers the OpenAI-compatible API server implementation and various client interaction patterns for ChatGLM3. The API server provides HTTP endpoints that enable external applications to interact with ChatGLM3 models through standardized interfaces, while client systems demonstrate different ways to consume these APIs.

For information about the underlying model and tokenizer systems that power these APIs, see [Model and Tokenizer System](#2.1). For details about tool integration and function calling capabilities, see [Tool Integration and Function Calling](#6.1).

## System Architecture Overview

The API server and client systems form a layered architecture that enables standardized access to ChatGLM3 models through HTTP endpoints compatible with OpenAI's API format.

**API Server Architecture**
```mermaid
graph TB
    subgraph "FastAPI Application"
        APP["FastAPI app"]
        MIDDLEWARE["CORSMiddleware"]
        LIFESPAN["lifespan context manager"]
    end
    
    subgraph "API Endpoints"
        HEALTH["/health endpoint"]
        MODELS["/v1/models endpoint"]
        CHAT["/v1/chat/completions endpoint"]
        EMBED["/v1/embeddings endpoint"]
    end
    
    subgraph "Core Processing"
        CHAT_PROC["create_chat_completion"]
        STREAM_PRED["predict_stream"]
        PREDICT["predict"]
        PARSE_OUTPUT["parse_output_text"]
    end
    
    subgraph "Model Layer"
        GLM3_MODEL["AutoModel ChatGLM3-6B"]
        TOKENIZER["AutoTokenizer"]
        EMBED_MODEL["SentenceTransformer BGE"]
    end
    
    subgraph "Utility Functions"
        UTILS_PROC["process_response"]
        STREAM_GEN["generate_stream_chatglm3"]
        GEN_CHATGLM3["generate_chatglm3"]
        MSG_PROC["process_chatglm_messages"]
    end
    
    APP --> MIDDLEWARE
    APP --> LIFESPAN
    APP --> HEALTH
    APP --> MODELS
    APP --> CHAT
    APP --> EMBED
    
    CHAT --> CHAT_PROC
    CHAT_PROC --> STREAM_PRED
    CHAT_PROC --> PREDICT
    CHAT_PROC --> PARSE_OUTPUT
    
    STREAM_PRED --> STREAM_GEN
    PREDICT --> STREAM_GEN
    CHAT_PROC --> GEN_CHATGLM3
    
    STREAM_GEN --> GLM3_MODEL
    STREAM_GEN --> TOKENIZER
    GEN_CHATGLM3 --> GLM3_MODEL
    GEN_CHATGLM3 --> TOKENIZER
    
    EMBED --> EMBED_MODEL
    
    CHAT_PROC --> UTILS_PROC
    STREAM_GEN --> MSG_PROC
```

Sources: [openai_api_demo/api_server.py:1-536](), [openai_api_demo/utils.py:1-192]()

## FastAPI Server Implementation

The API server is implemented using FastAPI and provides OpenAI-compatible endpoints for chat completions, embeddings, and model information.

### Core Server Configuration

The server configuration includes environment-based model paths and FastAPI application setup:

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `MODEL_PATH` | ChatGLM3 model location | Environment variable or default `THUDM/chatglm3-6b` |
| `TOKENIZER_PATH` | Tokenizer location | Environment variable or inherits from `MODEL_PATH` |
| `EMBEDDING_PATH` | Embedding model location | Environment variable or default `BAAI/bge-m3` |
| `FastAPI app` | Web server framework | CORS enabled for cross-origin requests |
| `lifespan` | Resource management | GPU memory cleanup on shutdown |

**Model Loading and Lifecycle**
```mermaid
graph LR
    subgraph "Environment Variables"
        MODEL_PATH_ENV["MODEL_PATH"]
        TOKENIZER_PATH_ENV["TOKENIZER_PATH"] 
        EMBEDDING_PATH_ENV["EMBEDDING_PATH"]
    end
    
    subgraph "Model Initialization"
        LOAD_TOKENIZER["AutoTokenizer.from_pretrained"]
        LOAD_MODEL["AutoModel.from_pretrained"]
        LOAD_EMBED["SentenceTransformer"]
    end
    
    subgraph "Runtime Objects"
        TOKENIZER_OBJ["tokenizer object"]
        MODEL_OBJ["model object"]
        EMBED_OBJ["embedding_model object"]
    end
    
    subgraph "Lifecycle Management"
        LIFESPAN_MGR["lifespan async context manager"]
        CUDA_CLEANUP["torch.cuda.empty_cache"]
    end
    
    MODEL_PATH_ENV --> LOAD_TOKENIZER
    MODEL_PATH_ENV --> LOAD_MODEL
    EMBEDDING_PATH_ENV --> LOAD_EMBED
    
    LOAD_TOKENIZER --> TOKENIZER_OBJ
    LOAD_MODEL --> MODEL_OBJ
    LOAD_EMBED --> EMBED_OBJ
    
    LIFESPAN_MGR --> CUDA_CLEANUP
```

Sources: [openai_api_demo/api_server.py:54-66](), [openai_api_demo/api_server.py:529-536]()

### API Endpoints

The server exposes four main endpoints following OpenAI API conventions:

#### Health Check Endpoint
- **Route**: `GET /health`
- **Function**: `health()`
- **Purpose**: Service health monitoring
- **Response**: HTTP 200 status

#### Models Endpoint  
- **Route**: `GET /v1/models`
- **Function**: `list_models()`
- **Purpose**: List available models
- **Response**: `ModelList` containing `ModelCard` for `chatglm3-6b`

#### Chat Completions Endpoint
- **Route**: `POST /v1/chat/completions`
- **Function**: `create_chat_completion()`
- **Purpose**: Generate chat responses with optional streaming and tool calling
- **Request Model**: `ChatCompletionRequest`
- **Response Model**: `ChatCompletionResponse`

#### Embeddings Endpoint
- **Route**: `POST /v1/embeddings`
- **Function**: `get_embeddings()`
- **Purpose**: Generate text embeddings using BGE model
- **Request Model**: `EmbeddingRequest`
- **Response Model**: `EmbeddingResponse`

Sources: [openai_api_demo/api_server.py:172-222](), [openai_api_demo/api_server.py:225-341](), [openai_api_demo/api_server.py:178-212]()

### Request Processing Flow

**Chat Completion Processing Pipeline**
```mermaid
graph TD
    subgraph "Request Validation"
        REQ_IN["ChatCompletionRequest"]
        VALIDATE["Message validation"]
        GEN_PARAMS["Generate parameters dict"]
    end
    
    subgraph "Stream Decision"
        STREAM_CHECK{"request.stream?"}
        NON_STREAM["generate_chatglm3"]
        STREAM_FLOW["predict_stream"]
    end
    
    subgraph "Streaming Processing"
        STREAM_GEN["generate_stream_chatglm3"]
        FUNC_CHECK["contains_custom_function"]
        TOOL_PROC["Tool processing"]
        EVENT_RESPONSE["EventSourceResponse"]
    end
    
    subgraph "Non-Streaming Processing"
        PROCESS_RESP["process_response"]
        TOOL_PARSE["Tool call parsing"]
        CHAT_RESP["ChatCompletionResponse"]
    end
    
    subgraph "Utility Layer"
        MSG_PROCESSING["process_chatglm_messages"]
        TOKENIZE["tokenizer.build_chat_input"]
        MODEL_GEN["model.stream_generate"]
    end
    
    REQ_IN --> VALIDATE
    VALIDATE --> GEN_PARAMS
    GEN_PARAMS --> STREAM_CHECK
    
    STREAM_CHECK -->|true| STREAM_FLOW
    STREAM_CHECK -->|false| NON_STREAM
    
    STREAM_FLOW --> STREAM_GEN
    STREAM_GEN --> FUNC_CHECK
    FUNC_CHECK --> TOOL_PROC
    TOOL_PROC --> EVENT_RESPONSE
    
    NON_STREAM --> PROCESS_RESP
    PROCESS_RESP --> TOOL_PARSE
    TOOL_PARSE --> CHAT_RESP
    
    STREAM_GEN --> MSG_PROCESSING
    MSG_PROCESSING --> TOKENIZE
    TOKENIZE --> MODEL_GEN
```

Sources: [openai_api_demo/api_server.py:225-341](), [openai_api_demo/utils.py:45-120](), [openai_api_demo/utils.py:164-167]()

## Client Systems and Integration Patterns

The repository includes several client implementations and integration examples that demonstrate different ways to interact with the API server.

### OpenAI Client Integration

The primary client example uses the official OpenAI Python library, providing seamless integration with existing OpenAI-based applications.

**Client Configuration and Usage**
```mermaid
graph LR
    subgraph "Client Setup"
        BASE_URL["base_url = 'http://127.0.0.1:8000/v1/'"]
        CLIENT_INIT["OpenAI(api_key='EMPTY', base_url=base_url)"]
        CLIENT_OBJ["client object"]
    end
    
    subgraph "API Methods"
        CHAT_COMP["client.chat.completions.create"]
        EMBED_CREATE["client.embeddings.create"]
    end
    
    subgraph "Usage Patterns"
        SIMPLE_CHAT["simple_chat function"]
        FUNC_CHAT["function_chat function"]
        EMBEDDING["embedding function"]
    end
    
    subgraph "Response Handling"
        STREAM_RESP["Streaming response iteration"]
        SINGLE_RESP["Single response extraction"]
        EMBED_RESP["Embedding vector extraction"]
    end
    
    BASE_URL --> CLIENT_INIT
    CLIENT_INIT --> CLIENT_OBJ
    
    CLIENT_OBJ --> CHAT_COMP
    CLIENT_OBJ --> EMBED_CREATE
    
    CHAT_COMP --> SIMPLE_CHAT
    CHAT_COMP --> FUNC_CHAT
    EMBED_CREATE --> EMBEDDING
    
    SIMPLE_CHAT --> STREAM_RESP
    SIMPLE_CHAT --> SINGLE_RESP
    FUNC_CHAT --> SINGLE_RESP
    EMBEDDING --> EMBED_RESP
```

Sources: [openai_api_demo/openai_api_request.py:13-16](), [openai_api_demo/openai_api_request.py:55-84](), [openai_api_demo/openai_api_request.py:86-93]()

### Client Implementation Examples

The client implementations demonstrate three primary interaction patterns:

#### Simple Chat Pattern
- **Function**: `simple_chat(use_stream=True)`
- **Features**: Basic conversation with system prompts
- **Parameters**: Streaming support, temperature, max_tokens, top_p
- **Response**: Text content or streaming chunks

#### Function Calling Pattern  
- **Function**: `function_chat()`
- **Features**: Tool/function calling with structured schemas
- **Tools**: Weather lookup example with location and unit parameters
- **Response**: Function call results with structured parameters

#### Embedding Pattern
- **Function**: `embedding()`
- **Features**: Text embedding generation
- **Model**: Uses BGE embedding model
- **Response**: High-dimensional vector representations

Sources: [openai_api_demo/openai_api_request.py:19-53](), [openai_api_demo/openai_api_request.py:55-84](), [openai_api_demo/openai_api_request.py:86-93]()

## Streaming and Function Call Handling

The API server implements sophisticated streaming and function call handling to support real-time interactions and tool integration.

### Streaming Response Management

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `predict_stream()` | Stream compatibility for function calls | Detects function calls in first 7 characters |
| `predict()` | Standard streaming generator | Yields chat completion chunks |
| `EventSourceResponse` | SSE streaming transport | Server-sent events for real-time responses |
| `contains_custom_function()` | Function call detection | Simple pattern matching for 'get_' prefix |

### Tool Call Processing

The server supports OpenAI-compatible function calling through structured tool definitions and response parsing:

**Tool Call Processing Flow**
```mermaid
graph TD
    subgraph "Tool Definition"
        TOOLS_PARAM["tools parameter in request"]
        TOOL_SCHEMA["Tool schema with name, description, parameters"]
    end
    
    subgraph "Message Processing"
        SYSTEM_MSG["System message with tool descriptions"]
        USER_MSG["User message"]
        CHAT_INPUT["tokenizer.build_chat_input"]
    end
    
    subgraph "Generation and Detection"
        MODEL_GEN["model.stream_generate"]
        FUNC_DETECT["Function call detection"]
        PARSE_FUNC["process_response with use_tool=True"]
    end
    
    subgraph "Response Formatting"
        FUNC_CALL_RESP["FunctionCallResponse object"]
        TOOL_RESULT["Tool execution result"]
        FINAL_RESP["Final response with function call"]
    end
    
    TOOLS_PARAM --> TOOL_SCHEMA
    TOOL_SCHEMA --> SYSTEM_MSG
    SYSTEM_MSG --> CHAT_INPUT
    USER_MSG --> CHAT_INPUT
    
    CHAT_INPUT --> MODEL_GEN
    MODEL_GEN --> FUNC_DETECT
    FUNC_DETECT --> PARSE_FUNC
    
    PARSE_FUNC --> FUNC_CALL_RESP
    FUNC_CALL_RESP --> TOOL_RESULT
    TOOL_RESULT --> FINAL_RESP
```

Sources: [openai_api_demo/utils.py:122-161](), [openai_api_demo/api_server.py:255-291](), [openai_api_demo/utils.py:19-42]()

## Message Format and Protocol Handling

The API server handles message conversion between OpenAI format and ChatGLM3's native conversation format through utility functions.

### Message Processing Pipeline

The `process_chatglm_messages()` function transforms OpenAI-style messages into ChatGLM3-compatible format:

| Input Format | ChatGLM3 Format | Transformation |
|--------------|-----------------|----------------|
| `role: "system"` | `role: "system"` with tools | Adds tool descriptions when tools provided |
| `role: "function"` | `role: "observation"` | Function results become observations |
| `role: "assistant"` with function_call | `role: "assistant"` with metadata | Splits metadata and content |
| Standard user/assistant | Unchanged | Direct mapping |

### Token Management and Limits

The server implements careful token counting and limit management:

- **Input validation**: Checks against `model.config.seq_length`
- **Token counting**: Uses `tiktoken` for embeddings, native tokenizer for chat
- **Usage tracking**: Tracks prompt_tokens, completion_tokens, total_tokens
- **Memory management**: GPU cache cleanup after generation

Sources: [openai_api_demo/utils.py:122-161](), [openai_api_demo/api_server.py:186-212](), [openai_api_demo/utils.py:117-120]()

## Deployment and Configuration

The API server supports flexible deployment configurations through environment variables and runtime parameters.

### Environment Configuration

```bash
# Model paths
MODEL_PATH=THUDM/chatglm3-6b
TOKENIZER_PATH=${MODEL_PATH}  # Defaults to MODEL_PATH
EMBEDDING_PATH=BAAI/bge-m3

# Server configuration
HOST=0.0.0.0
PORT=8000
WORKERS=1
```

### Resource Requirements

| Component | GPU Memory | Purpose |
|-----------|------------|---------|
| ChatGLM3-6B FP16 | 12-13GB | Main language model |
| BGE Embedding Model | 2GB | Text embeddings |
| **Total Recommended** | **14-15GB** | Full API server |

### Startup and Lifecycle

The server initialization follows this sequence:
1. Load tokenizer via `AutoTokenizer.from_pretrained()`
2. Load model via `AutoModel.from_pretrained()` with `device_map="auto"`
3. Load embedding model via `SentenceTransformer()` with `device="cuda"`
4. Start FastAPI server via `uvicorn.run()`
5. Handle cleanup through `lifespan` context manager

Sources: [openai_api_demo/api_server.py:529-536](), [openai_api_demo/api_server.py:26-27](), [openai_api_demo/api_server.py:61-67]()

---

# Page: OpenAI-Compatible API Server

# OpenAI-Compatible API Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_en.md](README_en.md)
- [openai_api_demo/api_server.py](openai_api_demo/api_server.py)
- [openai_api_demo/openai_api_request.py](openai_api_demo/openai_api_request.py)
- [openai_api_demo/utils.py](openai_api_demo/utils.py)

</details>



This document covers the FastAPI-based server implementation that provides OpenAI-compatible REST API endpoints for ChatGLM3 models. The server enables seamless integration with existing OpenAI client libraries and applications while maintaining ChatGLM3's native capabilities including tool calling and streaming responses. For client-side integration patterns, see [Client Libraries and Usage Examples](#3.2).

## Architecture Overview

The API server is built using FastAPI and provides a translation layer between OpenAI's API specification and ChatGLM3's native interface. The server handles model loading, request processing, response formatting, and streaming capabilities.

```mermaid
graph TD
    subgraph "API Server Components"
        FASTAPI["FastAPI Application<br/>api_server.py"]
        LIFESPAN["lifespan()<br/>Resource Management"]
        CORS["CORSMiddleware<br/>Cross-Origin Support"]
    end
    
    subgraph "Model Layer"
        LLM["ChatGLM3 Model<br/>AutoModel.from_pretrained()"]
        TOKENIZER["AutoTokenizer<br/>TOKENIZER_PATH"]
        EMBEDDING["SentenceTransformer<br/>EMBEDDING_PATH"]
    end
    
    subgraph "API Endpoints"
        HEALTH["/health<br/>Health Check"]
        MODELS["/v1/models<br/>list_models()"]
        CHAT["/v1/chat/completions<br/>create_chat_completion()"]
        EMBED["/v1/embeddings<br/>get_embeddings()"]
    end
    
    subgraph "Processing Functions"
        PREDICT["predict()<br/>Streaming Handler"]
        PREDICT_STREAM["predict_stream()<br/>Function Call Detector"]
        PARSE_OUTPUT["parse_output_text()<br/>Direct Text Output"]
    end
    
    subgraph "Utility Layer"
        PROCESS_RESPONSE["process_response()<br/>Tool Call Parser"]
        GENERATE_STREAM["generate_stream_chatglm3()<br/>Token Generator"]
        PROCESS_MESSAGES["process_chatglm_messages()<br/>Message Formatter"]
    end
    
    FASTAPI --> LIFESPAN
    FASTAPI --> CORS
    FASTAPI --> HEALTH
    FASTAPI --> MODELS
    FASTAPI --> CHAT
    FASTAPI --> EMBED
    
    CHAT --> PREDICT
    CHAT --> PREDICT_STREAM
    CHAT --> PARSE_OUTPUT
    
    PREDICT --> PROCESS_RESPONSE
    PREDICT --> GENERATE_STREAM
    PREDICT_STREAM --> GENERATE_STREAM
    
    GENERATE_STREAM --> PROCESS_MESSAGES
    GENERATE_STREAM --> LLM
    GENERATE_STREAM --> TOKENIZER
    
    EMBED --> EMBEDDING
```

Sources: [openai_api_demo/api_server.py:1-536](), [openai_api_demo/utils.py:1-192]()

## Model Loading and Configuration

The server loads both language and embedding models during startup using environment variables for configuration.

| Environment Variable | Default Value | Purpose |
|---------------------|---------------|---------|
| `MODEL_PATH` | `THUDM/chatglm3-6b` | ChatGLM3 model path |
| `TOKENIZER_PATH` | `MODEL_PATH` value | Tokenizer path |
| `EMBEDDING_PATH` | `BAAI/bge-m3` | Embedding model path |

The models are loaded in the main execution block:

```mermaid
graph LR
    subgraph "Model Initialization"
        ENV_VARS["Environment Variables<br/>MODEL_PATH, TOKENIZER_PATH, EMBEDDING_PATH"]
        TOKENIZER_LOAD["AutoTokenizer.from_pretrained()<br/>trust_remote_code=True"]
        MODEL_LOAD["AutoModel.from_pretrained()<br/>device_map='auto', eval()"]
        EMBED_LOAD["SentenceTransformer()<br/>device='cuda'"]
    end
    
    ENV_VARS --> TOKENIZER_LOAD
    ENV_VARS --> MODEL_LOAD
    ENV_VARS --> EMBED_LOAD
    
    TOKENIZER_LOAD --> API_SERVER["uvicorn.run(app)"]
    MODEL_LOAD --> API_SERVER
    EMBED_LOAD --> API_SERVER
```

Sources: [openai_api_demo/api_server.py:54-58](), [openai_api_demo/api_server.py:530-536]()

## API Endpoints

### Health Check Endpoint

The `/health` endpoint provides a simple health check returning HTTP 200 status.

```python
@app.get("/health")
async def health() -> Response:
    return Response(status_code=200)
```

Sources: [openai_api_demo/api_server.py:172-175]()

### Models Endpoint

The `/v1/models` endpoint returns available model information compatible with OpenAI's format using the `ModelCard` and `ModelList` Pydantic models.

Sources: [openai_api_demo/api_server.py:80-92](), [openai_api_demo/api_server.py:215-222]()

### Chat Completions Endpoint

The primary endpoint `/v1/chat/completions` handles chat completion requests through the `create_chat_completion()` function. It supports both streaming and non-streaming responses.

```mermaid
flowchart TD
    REQUEST["ChatCompletionRequest<br/>messages, temperature, tools, stream"]
    VALIDATION["Request Validation<br/>len(messages) >= 1, last role != 'assistant'"]
    GEN_PARAMS["Generate Parameters<br/>temperature, top_p, max_tokens, tools"]
    
    STREAM_CHECK{"request.stream?"}
    
    STREAM_PATH["Streaming Path<br/>predict_stream()"]
    FUNCTION_CHECK["contains_custom_function()<br/>Check for tool calls"]
    STREAM_OUTPUT["EventSourceResponse<br/>Server-Sent Events"]
    
    NON_STREAM_PATH["Non-Streaming Path<br/>generate_chatglm3()"]
    PROCESS_TOOLS["Process Tool Calls<br/>process_response()"]
    FORMAT_RESPONSE["ChatCompletionResponse<br/>Standard JSON response"]
    
    REQUEST --> VALIDATION
    VALIDATION --> GEN_PARAMS
    GEN_PARAMS --> STREAM_CHECK
    
    STREAM_CHECK -->|Yes| STREAM_PATH
    STREAM_CHECK -->|No| NON_STREAM_PATH
    
    STREAM_PATH --> FUNCTION_CHECK
    FUNCTION_CHECK --> STREAM_OUTPUT
    
    NON_STREAM_PATH --> PROCESS_TOOLS
    PROCESS_TOOLS --> FORMAT_RESPONSE
```

Sources: [openai_api_demo/api_server.py:225-341]()

### Embeddings Endpoint

The `/v1/embeddings` endpoint processes text embedding requests using the loaded `SentenceTransformer` model.

Sources: [openai_api_demo/api_server.py:178-212]()

## Request and Response Models

The server uses Pydantic models for type safety and automatic API documentation:

| Model Class | Purpose | Key Fields |
|-------------|---------|------------|
| `ChatCompletionRequest` | Chat completion input | `model`, `messages`, `temperature`, `stream`, `tools` |
| `ChatCompletionResponse` | Chat completion output | `model`, `choices`, `usage`, `object` |
| `ChatMessage` | Individual messages | `role`, `content`, `function_call` |
| `EmbeddingRequest` | Embedding input | `input`, `model` |
| `EmbeddingResponse` | Embedding output | `data`, `model`, `usage` |

Sources: [openai_api_demo/api_server.py:100-170]()

## Streaming Implementation

The server implements streaming responses using Server-Sent Events (SSE) through `EventSourceResponse`. The streaming system has two main components:

### Stream Detection and Function Call Handling

The `predict_stream()` function implements intelligent streaming that can detect function calls early:

```mermaid
graph TD
    START["Start Streaming<br/>generate_stream_chatglm3()"]
    BUFFER["Output Buffer<br/>Accumulate tokens"]
    LENGTH_CHECK{"len(output) > 7?"}
    FUNCTION_CHECK["contains_custom_function()<br/>Check for 'get_' prefix"]
    
    IS_FUNCTION{"Function call detected?"}
    CONTINUE_BUFFER["Continue buffering<br/>Complete function call"]
    STREAM_OUTPUT["Stream tokens<br/>DeltaMessage chunks"]
    
    RETURN_COMPLETE["Return complete function<br/>For tool processing"]
    SEND_DONE["Send [DONE]<br/>Close stream"]
    
    START --> BUFFER
    BUFFER --> LENGTH_CHECK
    LENGTH_CHECK -->|Yes| FUNCTION_CHECK
    LENGTH_CHECK -->|No| BUFFER
    
    FUNCTION_CHECK --> IS_FUNCTION
    IS_FUNCTION -->|Yes| CONTINUE_BUFFER
    IS_FUNCTION -->|No| STREAM_OUTPUT
    
    CONTINUE_BUFFER --> RETURN_COMPLETE
    STREAM_OUTPUT --> SEND_DONE
```

Sources: [openai_api_demo/api_server.py:409-487](), [openai_api_demo/api_server.py:515-526]()

### Standard Streaming Response

The `predict()` function handles standard streaming for non-function-call responses using `ChatCompletionResponseStreamChoice` objects.

Sources: [openai_api_demo/api_server.py:343-407]()

## Tool Calling Support

The server supports OpenAI-compatible tool calling through several mechanisms:

### Tool Call Detection

Function calls are detected using the `contains_custom_function()` method, which looks for specific prefixes like `get_` in the response text.

### Tool Call Processing

The `process_response()` function from `utils.py` parses tool calls from ChatGLM3's native format:

- Extracts function name from metadata
- Parses function arguments using `eval()`
- Returns structured `FunctionCallResponse` object

Sources: [openai_api_demo/utils.py:19-42](), [openai_api_demo/api_server.py:256-291]()

### Message Format Conversion

The `process_chatglm_messages()` function converts OpenAI message format to ChatGLM3's native conversation format, handling:

- System messages with tool definitions
- Function call responses as observations
- Role mappings and metadata extraction

Sources: [openai_api_demo/utils.py:122-161]()

## Text Generation Pipeline

The core text generation uses utility functions that interface with ChatGLM3's native methods:

```mermaid
graph LR
    subgraph "Generation Pipeline"
        MESSAGES["OpenAI Messages<br/>ChatMessage[]"]
        CONVERT["process_chatglm_messages()<br/>Convert to ChatGLM3 format"]
        BUILD_INPUT["tokenizer.build_chat_input()<br/>Create model inputs"]
        STREAM_GEN["model.stream_generate()<br/>Generate tokens"]
        DECODE["tokenizer.decode()<br/>Convert to text"]
        STOP_CHECK["apply_stopping_strings()<br/>Check stop conditions"]
    end
    
    MESSAGES --> CONVERT
    CONVERT --> BUILD_INPUT
    BUILD_INPUT --> STREAM_GEN
    STREAM_GEN --> DECODE
    DECODE --> STOP_CHECK
```

Sources: [openai_api_demo/utils.py:46-120](), [openai_api_demo/utils.py:164-167]()

## Configuration and Deployment

The server is configured for production deployment with:

- CORS middleware for cross-origin requests
- Automatic GPU memory management via `lifespan()` context manager
- Single worker configuration to prevent model loading conflicts
- Default binding to `0.0.0.0:8000`

Key configuration parameters:

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `EventSourceResponse.DEFAULT_PING_INTERVAL` | 1000ms | SSE ping interval |
| `host` | `0.0.0.0` | Server bind address |
| `port` | 8000 | Server port |
| `workers` | 1 | Uvicorn worker count |

Sources: [openai_api_demo/api_server.py:50-77](), [openai_api_demo/api_server.py:536]()

---

# Page: Client Libraries and Usage Examples

# Client Libraries and Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [basic_demo/cli_demo.py](basic_demo/cli_demo.py)
- [composite_demo/client.py](composite_demo/client.py)
- [openai_api_demo/openai_api_request.py](openai_api_demo/openai_api_request.py)
- [openai_api_demo/utils.py](openai_api_demo/utils.py)

</details>



This page documents the various client libraries and usage patterns available for interacting with ChatGLM3 models. It covers both direct model access through Hugging Face transformers and API-based interactions through the OpenAI-compatible server interface.

For information about the API server implementation itself, see [OpenAI-Compatible API Server](#3.1). For integration with external frameworks, see [Integration Examples and Framework Support](#5.3).

## Client Architecture Overview

The ChatGLM3 ecosystem provides multiple client access patterns, each suited for different use cases and deployment scenarios.

**Client Architecture and Interaction Patterns**

```mermaid
graph TB
    subgraph "Client Interfaces"
        HFClient["HFClient<br/>composite_demo/client.py"]
        OpenAIClient["OpenAI Client<br/>openai_api_demo/"]
        DirectAccess["Direct Model Access<br/>basic_demo/cli_demo.py"]
    end
    
    subgraph "Core Model Layer"
        AutoModel["AutoModel.from_pretrained()"]
        AutoTokenizer["AutoTokenizer.from_pretrained()"]
        StreamGenerate["model.stream_generate()"]
        StreamChat["model.stream_chat()"]
    end
    
    subgraph "API Server Layer"
        APIServer["api_server.py<br/>FastAPI Server"]
        ChatCompletions["/v1/chat/completions"]
        Embeddings["/v1/embeddings"]
    end
    
    subgraph "Response Processing"
        ProcessResponse["process_response()"]
        StreamProcessor["generate_stream_chatglm3()"]
        LogitsProcessor["InvalidScoreLogitsProcessor"]
    end
    
    HFClient --> AutoModel
    HFClient --> AutoTokenizer
    HFClient --> StreamChat
    
    DirectAccess --> AutoModel
    DirectAccess --> AutoTokenizer
    DirectAccess --> StreamChat
    
    OpenAIClient --> APIServer
    APIServer --> ChatCompletions
    APIServer --> Embeddings
    
    StreamChat --> StreamGenerate
    StreamGenerate --> LogitsProcessor
    
    APIServer --> StreamProcessor
    StreamProcessor --> ProcessResponse
    StreamProcessor --> AutoModel
```

Sources: [composite_demo/client.py:125-198](), [openai_api_demo/openai_api_request.py:1-100](), [basic_demo/cli_demo.py:1-58](), [openai_api_demo/utils.py:45-120]()

## HFClient Implementation

The `HFClient` class provides a high-level interface for direct model interaction with streaming capabilities and tool support.

### HFClient Core Components

| Component | Location | Purpose |
|-----------|----------|---------|
| `HFClient` class | [composite_demo/client.py:125-198]() | Main client implementation with model loading and streaming |
| `Client` protocol | [composite_demo/client.py:30-37]() | Interface definition for client implementations |
| `get_client()` | [composite_demo/client.py:24-27]() | Streamlit-cached client factory function |
| `stream_chat()` | [composite_demo/client.py:40-123]() | Core streaming chat implementation |

### Model Loading and Configuration

The `HFClient` constructor handles multiple model loading scenarios:

```mermaid
graph LR
    subgraph "Environment Variables"
        MODEL_PATH["MODEL_PATH<br/>Default: THUDM/chatglm3-6b"]
        PT_PATH["PT_PATH<br/>P-Tuning checkpoint"]
        TOKENIZER_PATH["TOKENIZER_PATH<br/>Tokenizer location"]
        PRE_SEQ_LEN["PRE_SEQ_LEN<br/>Default: 128"]
    end
    
    subgraph "Loading Paths"
        StandardLoad["Standard Loading<br/>AutoModel.from_pretrained()"]
        PTLoad["P-Tuning Loading<br/>with prefix_encoder"]
        QuantizedLoad["Quantized Loading<br/>.quantize(bits=4)"]
    end
    
    subgraph "Model Components"
        LoadedModel["self.model<br/>ChatGLM3 instance"]
        LoadedTokenizer["self.tokenizer<br/>AutoTokenizer instance"]
    end
    
    MODEL_PATH --> StandardLoad
    PT_PATH --> PTLoad
    TOKENIZER_PATH --> LoadedTokenizer
    PRE_SEQ_LEN --> PTLoad
    
    StandardLoad --> LoadedModel
    PTLoad --> LoadedModel
    QuantizedLoad --> LoadedModel
```

Sources: [composite_demo/client.py:126-154](), [composite_demo/client.py:18-22]()

The client supports quantization through inline model modification:
- Add `.quantize(bits=4, device="cuda").cuda()` before `.eval()` 
- Remove `device_map="auto"` when using quantization
- CUDA required for int4 models

### Streaming Generation Interface

The `generate_stream()` method implements the `Client` protocol and handles conversation formatting:

**Conversation Processing Flow**

```mermaid
graph TD
    subgraph "Input Processing"
        SystemMsg["system: str | None"]
        Tools["tools: list[dict] | None"]
        History["history: list[Conversation]"]
        Parameters["**parameters: Any"]
    end
    
    subgraph "Formatting"
        ChatHistory["chat_history formation"]
        SystemRole["'system' role with TOOL_PROMPT"]
        ToolsAttach["tools attachment to system"]
        RoleConvert["role string conversion"]
    end
    
    subgraph "Generation"
        StreamChatCall["stream_chat() invocation"]
        TextStream["text accumulation"]
        TokenGeneration["TextGenerationStreamResponse"]
    end
    
    SystemMsg --> ChatHistory
    Tools --> SystemRole
    Tools --> ToolsAttach
    History --> RoleConvert
    Parameters --> StreamChatCall
    
    ChatHistory --> StreamChatCall
    SystemRole --> StreamChatCall
    ToolsAttach --> StreamChatCall
    RoleConvert --> StreamChatCall
    
    StreamChatCall --> TextStream
    TextStream --> TokenGeneration
```

Sources: [composite_demo/client.py:155-198](), [composite_demo/client.py:16]()

## OpenAI Client Usage Patterns

The OpenAI client examples demonstrate API-based interaction patterns compatible with the OpenAI SDK.

### Basic Client Setup

```python
from openai import OpenAI

base_url = "http://127.0.0.1:8000/v1/"
client = OpenAI(api_key="EMPTY", base_url=base_url)
```

### Usage Examples by Feature

| Feature | Function | Location | Description |
|---------|----------|----------|-------------|
| Basic Chat | `simple_chat()` | [openai_api_demo/openai_api_request.py:55-84]() | Simple conversation with streaming/non-streaming |
| Function Calling | `function_chat()` | [openai_api_demo/openai_api_request.py:19-53]() | Tool integration with weather API example |
| Text Embeddings | `embedding()` | [openai_api_demo/openai_api_request.py:86-93]() | BGE model embedding generation |

**API Interaction Patterns**

```mermaid
graph TB
    subgraph "OpenAI Client Methods"
        ChatCompletions["client.chat.completions.create()"]
        EmbeddingsCreate["client.embeddings.create()"]
    end
    
    subgraph "Request Parameters"
        Model["model: 'chatglm3-6b'"]
        Messages["messages: list[dict]"]
        Tools["tools: list[dict]"]
        Stream["stream: bool"]
        MaxTokens["max_tokens: int"]
        Temperature["temperature: float"]
    end
    
    subgraph "Response Handling"
        StreamResponse["chunk.choices[0].delta.content"]
        NonStreamResponse["response.choices[0].message.content"]
        EmbeddingResponse["response.data[0].embedding"]
    end
    
    ChatCompletions --> Model
    ChatCompletions --> Messages
    ChatCompletions --> Tools
    ChatCompletions --> Stream
    ChatCompletions --> MaxTokens
    ChatCompletions --> Temperature
    
    EmbeddingsCreate --> Model
    EmbeddingsCreate --> Messages
    
    Stream --> StreamResponse
    Stream --> NonStreamResponse
    EmbeddingsCreate --> EmbeddingResponse
```

Sources: [openai_api_demo/openai_api_request.py:42-47](), [openai_api_demo/openai_api_request.py:67-74](), [openai_api_demo/openai_api_request.py:87-90]()

### Function Calling Implementation

The function calling example demonstrates tool integration:

```python
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_current_weather",
            "description": "Get the current weather in a given location",
            "parameters": {
                "type": "object",
                "properties": {
                    "location": {
                        "type": "string",
                        "description": "The city and state, e.g. San Francisco, CA",
                    },
                    "unit": {"type": "string", "enum": ["celsius", "fahrenheit"]},
                },
                "required": ["location"],
            },
        },
    }
]
```

Sources: [openai_api_demo/openai_api_request.py:21-40]()

## Direct Model Access

The CLI demo shows direct model interaction without client abstraction layers.

### Basic Implementation Pattern

**Direct Model Access Flow**

```mermaid
graph LR
    subgraph "Initialization"
        ModelPath["MODEL_PATH environment"]
        TokenizerLoad["AutoTokenizer.from_pretrained()"]
        ModelLoad["AutoModel.from_pretrained()"]
    end
    
    subgraph "Interaction Loop"
        UserInput["user input query"]
        StreamChatMethod["model.stream_chat()"]
        HistoryManagement["history list management"]
        PastKeyValues["past_key_values caching"]
    end
    
    subgraph "Response Processing"
        StreamOutput["streaming response display"]
        HistoryUpdate["history.append()"]
        KeyValueReturn["return_past_key_values=True"]
    end
    
    ModelPath --> TokenizerLoad
    ModelPath --> ModelLoad
    
    UserInput --> StreamChatMethod
    HistoryManagement --> StreamChatMethod
    PastKeyValues --> StreamChatMethod
    
    StreamChatMethod --> StreamOutput
    StreamChatMethod --> HistoryUpdate
    StreamChatMethod --> KeyValueReturn
```

Sources: [basic_demo/cli_demo.py:5-9](), [basic_demo/cli_demo.py:28-54]()

### Key Features

| Feature | Implementation | Location |
|---------|----------------|----------|
| Model Loading | `AutoModel.from_pretrained()` with `device_map="auto"` | [basic_demo/cli_demo.py:9]() |
| Streaming Chat | `model.stream_chat()` with `return_past_key_values=True` | [basic_demo/cli_demo.py:43-46]() |
| History Management | List of tuples `[(query, response), ...]` | [basic_demo/cli_demo.py:29]() |
| Key-Value Caching | `past_key_values` parameter for efficiency | [basic_demo/cli_demo.py:29]() |

## Response Processing Utilities

The utilities module provides low-level response processing functions used by the API server.

### Core Processing Functions

| Function | Location | Purpose |
|----------|----------|---------|
| `generate_stream_chatglm3()` | [openai_api_demo/utils.py:45-120]() | Main streaming generation with parameter handling |
| `process_response()` | [openai_api_demo/utils.py:19-42]() | Parse model output for tool calls and metadata |
| `process_chatglm_messages()` | [openai_api_demo/utils.py:122-161]() | Convert OpenAI format to ChatGLM3 format |
| `apply_stopping_strings()` | [openai_api_demo/utils.py:170-191]() | Handle stop sequences and partial matches |

**Response Processing Pipeline**

```mermaid
graph TD
    subgraph "Input Processing"
        Messages["messages: list"]
        Tools["tools: list"]
        Parameters["generation parameters"]
    end
    
    subgraph "Message Formatting"
        ProcessChatGLM["process_chatglm_messages()"]
        SystemTools["system role with tools"]
        RoleMapping["role mapping: function -> observation"]
    end
    
    subgraph "Generation"
        BuildChatInput["tokenizer.build_chat_input()"]
        StreamGenerate["model.stream_generate()"]
        LogitsProcessing["InvalidScoreLogitsProcessor"]
    end
    
    subgraph "Output Processing"
        TokenDecode["tokenizer.decode()"]
        StopStrings["apply_stopping_strings()"]
        ResponseFormat["response formatting"]
    end
    
    Messages --> ProcessChatGLM
    Tools --> SystemTools
    Parameters --> StreamGenerate
    
    ProcessChatGLM --> BuildChatInput
    SystemTools --> BuildChatInput
    RoleMapping --> BuildChatInput
    
    BuildChatInput --> StreamGenerate
    LogitsProcessing --> StreamGenerate
    
    StreamGenerate --> TokenDecode
    TokenDecode --> StopStrings
    StopStrings --> ResponseFormat
```

Sources: [openai_api_demo/utils.py:46-81](), [openai_api_demo/utils.py:122-161](), [openai_api_demo/utils.py:170-191]()

### Logits Processing

The `InvalidScoreLogitsProcessor` handles numerical stability issues during generation:

```python
class InvalidScoreLogitsProcessor(LogitsProcessor):
    def __call__(self, input_ids: torch.LongTensor, scores: torch.FloatTensor) -> torch.FloatTensor:
        if torch.isnan(scores).any() or torch.isinf(scores).any():
            scores.zero_()
            scores[..., 5] = 5e4
        return scores
```

Sources: [openai_api_demo/utils.py:9-16]()

## Integration Patterns

### Environment Configuration

All client implementations support environment-based configuration:

| Variable | Default | Purpose |
|----------|---------|---------|
| `MODEL_PATH` | `'THUDM/chatglm3-6b'` | Model location or Hugging Face identifier |
| `TOKENIZER_PATH` | `MODEL_PATH` value | Tokenizer location (can differ from model) |
| `PT_PATH` | `None` | P-Tuning v2 checkpoint path |
| `PRE_SEQ_LEN` | `128` | Prefix sequence length for P-Tuning |

### Caching and Performance

The composite demo uses Streamlit's caching mechanism:
- `@st.cache_resource` decorator on `get_client()` function
- Ensures single model instance across Streamlit sessions
- Reduces memory usage and initialization time

### Streaming Response Handling

All client implementations support streaming responses with different interfaces:
- **HFClient**: Returns `TextGenerationStreamResponse` objects
- **OpenAI Client**: Returns streaming chunks with `delta.content`
- **Direct Access**: Returns incremental response strings

Sources: [composite_demo/client.py:24-27](), [composite_demo/client.py:190-198](), [openai_api_demo/openai_api_request.py:76-78](), [basic_demo/cli_demo.py:43-52]()

---

# Page: Fine-tuning and Model Customization

# Fine-tuning and Model Customization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finetune_demo/README.md](finetune_demo/README.md)
- [finetune_demo/README_en.md](finetune_demo/README_en.md)
- [finetune_demo/finetune_hf.py](finetune_demo/finetune_hf.py)
- [requirements.txt](requirements.txt)

</details>



This document covers the fine-tuning system for ChatGLM3-6B, providing comprehensive guidance on customizing the model for specific tasks and domains. The fine-tuning framework supports multiple methodologies including Supervised Fine-tuning (SFT), LoRA (Low-Rank Adaptation), and P-Tuning v2, enabling efficient model adaptation while preserving the base model's capabilities.

For information about the base model architecture and tokenization, see [Model and Tokenizer System](#2.1). For deployment of fine-tuned models, see [Hardware-Specific Deployment Strategies](#7.2).

## Fine-tuning Architecture Overview

The ChatGLM3 fine-tuning system is built around a modular architecture that separates data processing, configuration management, and training execution:

**Fine-tuning System Architecture**
```mermaid
graph TB
    subgraph "Data Layer"
        RawData["Raw Training Data<br/>(JSON/JSONL files)"]
        DataManager["DataManager<br/>finetune_hf.py:232"]
        ProcessedData["Processed Datasets<br/>(train/val/test splits)"]
    end
    
    subgraph "Configuration Layer"
        DataConfig["DataConfig<br/>finetune_hf.py:134"]
        FinetuningConfig["FinetuningConfig<br/>finetune_hf.py:158"]
        PeftConfig["PeftConfig<br/>(LoRA/P-Tuning configs)"]
        TrainingArgs["Seq2SeqTrainingArguments<br/>HuggingFace Transformers"]
    end
    
    subgraph "Processing Layer"
        ProcessBatch["process_batch()<br/>finetune_hf.py:275"]
        ProcessBatchEval["process_batch_eval()<br/>finetune_hf.py:329"]
        DataCollator["DataCollatorForSeq2Seq<br/>finetune_hf.py:42"]
    end
    
    subgraph "Training Layer"
        LoadModel["load_tokenizer_and_model()<br/>finetune_hf.py:384"]
        Seq2SeqTrainer["Seq2SeqTrainer<br/>finetune_hf.py:70"]
        ComputeMetrics["compute_metrics()<br/>finetune_hf.py:419"]
    end
    
    subgraph "Output Layer"
        FullModel["Full Fine-tuned Model<br/>(SFT output)"]
        AdapterModel["Adapter Weights<br/>(LoRA/P-Tuning output)"]
        Checkpoints["Training Checkpoints<br/>(resume capability)"]
    end
    
    RawData --> DataManager
    DataManager --> ProcessedData
    DataConfig --> FinetuningConfig
    PeftConfig --> FinetuningConfig
    TrainingArgs --> FinetuningConfig
    
    ProcessedData --> ProcessBatch
    ProcessedData --> ProcessBatchEval
    ProcessBatch --> DataCollator
    ProcessBatchEval --> DataCollator
    
    FinetuningConfig --> LoadModel
    LoadModel --> Seq2SeqTrainer
    DataCollator --> Seq2SeqTrainer
    ComputeMetrics --> Seq2SeqTrainer
    
    Seq2SeqTrainer --> FullModel
    Seq2SeqTrainer --> AdapterModel
    Seq2SeqTrainer --> Checkpoints
```

Sources: [finetune_demo/finetune_hf.py:1-576]()

## Supported Fine-tuning Methods

The system supports three primary fine-tuning approaches, each with distinct characteristics and resource requirements:

| Method | Description | Memory Usage | Parameters Updated | Use Case |
|--------|-------------|--------------|-------------------|----------|
| **SFT (Supervised Fine-tuning)** | Full parameter fine-tuning | ~48GB (4 GPUs) | All model parameters | Complete task adaptation |
| **LoRA (Low-Rank Adaptation)** | Low-rank matrix decomposition | ~14GB (1 GPU) | Adapter matrices only | Efficient task-specific adaptation |
| **P-Tuning v2** | Prefix tuning with virtual tokens | ~18GB (1 GPU) | Prefix encoder only | Prompt-based adaptation |

### Method Selection Logic

The fine-tuning method is determined by the `peft_config` parameter in [finetune_hf.py:384-416]():

```python
if peft_config is not None:
    if peft_config.peft_type.name == "PREFIX_TUNING":
        # P-Tuning v2 configuration
        config.pre_seq_len = peft_config.num_virtual_tokens
        model = AutoModelForCausalLM.from_pretrained(...)
    if peft_config.peft_type.name == "LORA":
        # LoRA configuration  
        model = get_peft_model(model, peft_config)
else:
    # Full SFT configuration
    model = AutoModelForCausalLM.from_pretrained(...)
```

Sources: [finetune_demo/finetune_hf.py:384-416](), [finetune_demo/README.md:19-29]()

## Data Processing Pipeline

The data processing system converts raw conversation data into tokenized training examples suitable for ChatGLM3's conversation format:

**Data Processing Flow**
```mermaid
graph LR
    subgraph "Input Formats"
        ConvOnly["Conversation Only<br/>{conversations: [...]}"]  
        ConvTools["Conversation + Tools<br/>{tools: [...], conversations: [...]}"]
    end
    
    subgraph "DataManager Pipeline"
        LoadDatasets["_load_datasets()<br/>finetune_hf.py:212"]
        GetDataset["get_dataset()<br/>finetune_hf.py:246"]
        ProcessFn["process_fn<br/>(process_batch/process_batch_eval)"]
    end
    
    subgraph "Processing Functions"
        ProcessBatch["process_batch()<br/>Training data processor"]
        ProcessBatchEval["process_batch_eval()<br/>Evaluation data processor"]
    end
    
    subgraph "Tokenization Steps"
        BuildMessage["tokenizer.build_single_message()<br/>finetune_hf.py:307"]
        ApplyMasks["Apply loss_masks<br/>finetune_hf.py:300-322"]
        CreateLabels["Create labels (-100 for masked)<br/>finetune_hf.py:317-322"]
    end
    
    subgraph "Output Format"
        InputIds["input_ids: tokenized input"]
        Labels["labels: masked targets"]
        OutputIds["output_ids: evaluation targets"]
    end
    
    ConvOnly --> LoadDatasets
    ConvTools --> LoadDatasets
    LoadDatasets --> GetDataset
    GetDataset --> ProcessFn
    
    ProcessFn --> ProcessBatch
    ProcessFn --> ProcessBatchEval
    
    ProcessBatch --> BuildMessage
    ProcessBatchEval --> BuildMessage
    BuildMessage --> ApplyMasks
    ApplyMasks --> CreateLabels
    
    CreateLabels --> InputIds
    CreateLabels --> Labels
    ProcessBatchEval --> OutputIds
```

### Conversation Format Processing

The system processes conversations using role-based tokenization in [finetune_hf.py:298-314]():

- **System/User roles**: `loss_mask_val = False` (no gradient computation)
- **Assistant role**: `loss_mask_val = True` (gradient computation enabled)
- **Tool role**: Currently raises `NotImplementedError` (planned feature)

The tokenization process adds special tokens including `[gMASK]`, `sop`, and role-specific markers to maintain ChatGLM3's conversation format specification.

Sources: [finetune_demo/finetune_hf.py:232-267](), [finetune_demo/finetune_hf.py:275-326](), [finetune_demo/README.md:31-133]()

## Configuration System

The configuration system uses YAML files to specify training parameters, data sources, and fine-tuning methods. The `FinetuningConfig` class centralizes all configuration management:

### Core Configuration Classes

| Class | Purpose | Key Attributes |
|-------|---------|----------------|
| `DataConfig` | Data source specification | `train_file`, `val_file`, `test_file`, `num_proc` |
| `FinetuningConfig` | Complete training configuration | `data_config`, `peft_config`, `training_args` |
| `Seq2SeqTrainingArguments` | HuggingFace training parameters | `output_dir`, `max_steps`, `per_device_train_batch_size` |

### Configuration Loading Process

Configuration loading follows this hierarchy in [finetune_hf.py:182-209]():

1. **YAML parsing**: `_get_yaml_parser().load(path)`
2. **Dictionary conversion**: `from_dict(**kwargs)`  
3. **Component instantiation**: Creates `DataConfig`, `PeftConfig`, and `TrainingArguments`
4. **Validation**: `__post_init__()` performs configuration validation

The system automatically handles evaluation configuration, disabling evaluation when `do_eval=False` or `val_file=None`.

Sources: [finetune_demo/finetune_hf.py:134-209](), [finetune_demo/README.md:148-187]()

## Training Process

The training process is orchestrated by the custom `Seq2SeqTrainer` class, which extends HuggingFace's trainer with ChatGLM3-specific functionality:

### Training Pipeline Execution

The main training loop in [finetune_hf.py:442-572]() follows this sequence:

1. **Model and tokenizer loading**: `load_tokenizer_and_model()`
2. **Dataset preparation**: `DataManager.get_dataset()` with processing functions
3. **Model preparation**: `_prepare_model_for_training()` ensures FP32 parameters
4. **Trainer initialization**: `Seq2SeqTrainer` with custom data collator
5. **Training execution**: `trainer.train()` with optional checkpoint resumption

### Checkpoint Management

The system supports flexible checkpoint resumption through the `auto_resume_from_checkpoint` parameter:

- **`"yes"`**: Automatically resumes from the latest checkpoint
- **Numeric value**: Resumes from specific checkpoint number
- **Empty/`"no"`**: Starts training from scratch

### Custom Training Components

The `Seq2SeqTrainer` class overrides key methods:

- **`prediction_step()`** [finetune_hf.py:71-88](): Handles generation during evaluation
- **`DataCollatorForSeq2Seq`** [finetune_hf.py:42-67](): Custom batching with output ID handling

Sources: [finetune_demo/finetune_hf.py:442-572](), [finetune_demo/finetune_hf.py:70-104](), [finetune_demo/README.md:188-216]()

## Model Loading and Inference Integration

Fine-tuned models can be loaded for inference using different approaches depending on the fine-tuning method used:

### Loading Strategy Selection

Model loading logic automatically detects the fine-tuning type:

- **PEFT models**: Detected by presence of `adapter_config.json`
- **Full fine-tuned models**: Standard model loading without adapters
- **Tokenizer resolution**: Adapters reference base model for tokenizer

### Integration with Inference Systems

Fine-tuned models integrate with the broader ChatGLM3 ecosystem:

- **API Server**: Compatible with [OpenAI-Compatible API Server](#3.1)
- **Demo Applications**: Can be used in [Web-based Demos](#5.1) and [Command Line Interfaces](#5.2)
- **Custom Applications**: Support for [Client Libraries and Usage Examples](#3.2)

The training system outputs models in formats compatible with the entire ChatGLM3 inference ecosystem, ensuring seamless deployment of customized models.

Sources: [finetune_demo/README.md:218-263](), [finetune_demo/README_en.md:237-297]()

---

# Page: Fine-tuning Methods (SFT, LoRA, P-Tuning v2)

# Fine-tuning Methods (SFT, LoRA, P-Tuning v2)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finetune_demo/README.md](finetune_demo/README.md)
- [finetune_demo/README_en.md](finetune_demo/README_en.md)
- [finetune_demo/configs/lora.yaml](finetune_demo/configs/lora.yaml)
- [finetune_demo/configs/ptuning_v2.yaml](finetune_demo/configs/ptuning_v2.yaml)
- [finetune_demo/configs/sft.yaml](finetune_demo/configs/sft.yaml)

</details>



This document explains the three fine-tuning approaches available in ChatGLM3: Supervised Fine-tuning (SFT), Low-Rank Adaptation (LoRA), and P-Tuning v2. These methods enable customization of the ChatGLM3-6B model for specific tasks with different computational requirements and parameter efficiency trade-offs.

For information about training configuration and parameters, see [Training Configuration and Parameters](#4.2). For step-by-step workflows and practical examples, see [Fine-tuning Workflows and Examples](#4.3).

## Fine-tuning Method Overview

The ChatGLM3 repository provides three distinct approaches to model customization, each with different computational requirements and use cases:

### Method Comparison

| Method | Memory Usage | GPUs Required | Parameters Updated | Use Case |
|--------|--------------|---------------|-------------------|----------|
| SFT | 48346MiB per GPU | 4 GPUs | All parameters | Full model customization |
| LoRA | 14082MiB | 1 GPU | Low-rank adapters | Parameter-efficient tuning |
| P-Tuning v2 | 18426MiB | 1 GPU | Prefix tokens | Prompt-based adaptation |

**Fine-tuning Architecture Overview**

```mermaid
graph TB
    subgraph "ChatGLM3-6B Base Model"
        MODEL[("ChatGLM3-6B<br/>Base Parameters")]
    end
    
    subgraph "Fine-tuning Methods"
        SFT["Supervised Fine-tuning<br/>finetune_hf.py + sft.yaml"]
        LORA["LoRA Adaptation<br/>finetune_hf.py + lora.yaml"]
        PTUNING["P-Tuning v2<br/>finetune_hf.py + ptuning_v2.yaml"]
    end
    
    subgraph "Training Infrastructure"
        DEEPSPEED["DeepSpeed<br/>ds_zero_2.json, ds_zero_3.json"]
        MULTI_GPU["Multi-GPU Training<br/>torchrun"]
        SINGLE_GPU["Single GPU Training<br/>python"]
    end
    
    subgraph "Output Models"
        FULL_MODEL["Full Model Checkpoint<br/>AutoModelForCausalLM"]
        ADAPTER_MODEL["Adapter Weights<br/>AutoPeftModelForCausalLM"]
    end
    
    MODEL --> SFT
    MODEL --> LORA  
    MODEL --> PTUNING
    
    SFT --> DEEPSPEED
    SFT --> MULTI_GPU
    LORA --> SINGLE_GPU
    PTUNING --> SINGLE_GPU
    
    SFT --> FULL_MODEL
    LORA --> ADAPTER_MODEL
    PTUNING --> ADAPTER_MODEL
```

Sources: [finetune_demo/README.md:15-30](), [finetune_demo/configs/sft.yaml](), [finetune_demo/configs/lora.yaml](), [finetune_demo/configs/ptuning_v2.yaml]()

## Supervised Fine-tuning (SFT)

SFT performs full parameter fine-tuning by updating all model weights during training. This method provides the most comprehensive model adaptation but requires significant computational resources.

### SFT Configuration

```yaml
# finetune_demo/configs/sft.yaml
training_args:
  learning_rate: 5e-5
  per_device_train_batch_size: 4
  max_steps: 3000
  deepspeed: ds_zero_3.json
```

### SFT Characteristics

- **Parameter Updates**: All 6 billion parameters are updated during training
- **Memory Requirements**: 48346MiB per GPU across 4 GPUs
- **Training Infrastructure**: Requires DeepSpeed ZeRO-3 for distributed training
- **Output**: Complete model checkpoint loadable with `AutoModelForCausalLM`

**SFT Training Pipeline**

```mermaid
graph LR
    subgraph "Data Processing"
        RAW["Raw Dataset<br/>train.json, dev.json"]
        PROC["DataManager<br/>conversation format"]
    end
    
    subgraph "SFT Training"
        SCRIPT["finetune_hf.py"]
        CONFIG["sft.yaml"]
        DEEPSPEED["ds_zero_3.json"]
    end
    
    subgraph "Distributed Training"
        GPU1["GPU 1<br/>48346MiB"]
        GPU2["GPU 2<br/>48346MiB"]  
        GPU3["GPU 3<br/>48346MiB"]
        GPU4["GPU 4<br/>48346MiB"]
    end
    
    subgraph "Output"
        CHECKPOINT["Full Model<br/>output/checkpoint-N"]
    end
    
    RAW --> PROC
    PROC --> SCRIPT
    CONFIG --> SCRIPT
    DEEPSPEED --> SCRIPT
    
    SCRIPT --> GPU1
    SCRIPT --> GPU2
    SCRIPT --> GPU3
    SCRIPT --> GPU4
    
    GPU1 --> CHECKPOINT
    GPU2 --> CHECKPOINT
    GPU3 --> CHECKPOINT
    GPU4 --> CHECKPOINT
```

Sources: [finetune_demo/configs/sft.yaml:8-38](), [finetune_demo/README.md:19]()

## Low-Rank Adaptation (LoRA)

LoRA fine-tuning adds trainable low-rank matrices to existing model layers while keeping the original parameters frozen. This approach significantly reduces memory requirements and training time.

### LoRA Configuration

The LoRA configuration uses specific parameters to control the adaptation:

```yaml
# finetune_demo/configs/lora.yaml
peft_config:
  peft_type: LORA
  task_type: CAUSAL_LM
  r: 8                    # LoRA rank
  lora_alpha: 32          # LoRA scaling factor
  lora_dropout: 0.1       # Dropout probability
```

### LoRA Implementation Details

- **Rank (r)**: Controls the dimension of low-rank matrices (default: 8)
- **Alpha**: Scaling factor for LoRA weights (default: 32)  
- **Dropout**: Regularization for LoRA layers (default: 0.1)
- **Memory Usage**: 14082MiB on single GPU
- **Target Modules**: Applied to attention and feed-forward layers

**LoRA Parameter Flow**

```mermaid
graph TB
    subgraph "Original Model Layers"
        FROZEN["Frozen Parameters<br/>W ∈ R^(d×k)"]
    end
    
    subgraph "LoRA Adaptation"
        LORA_A["LoRA Matrix A<br/>W_A ∈ R^(d×r)"]
        LORA_B["LoRA Matrix B<br/>W_B ∈ R^(r×k)"]
        SCALE["Scaling Factor<br/>α/r"]
    end
    
    subgraph "Training Process"
        INPUT["Input<br/>x"]
        ORIGINAL["W×x"]
        ADAPTER["(α/r)×W_B×W_A×x"]
        OUTPUT["Output<br/>y = W×x + (α/r)×W_B×W_A×x"]
    end
    
    FROZEN -.-> ORIGINAL
    LORA_A --> ADAPTER
    LORA_B --> ADAPTER
    SCALE --> ADAPTER
    
    INPUT --> ORIGINAL
    INPUT --> ADAPTER
    ORIGINAL --> OUTPUT
    ADAPTER --> OUTPUT
```

Sources: [finetune_demo/configs/lora.yaml:41-47](), [finetune_demo/README.md:21]()

## P-Tuning v2

P-Tuning v2 is a prefix-tuning method that adds trainable virtual tokens to the input sequence while keeping the model parameters frozen. This approach focuses on learning task-specific prompts.

### P-Tuning v2 Configuration

```yaml
# finetune_demo/configs/ptuning_v2.yaml
peft_config:
  peft_type: PREFIX_TUNING
  task_type: CAUSAL_LM
  num_virtual_tokens: 128   # Number of prefix tokens
```

### P-Tuning v2 Characteristics

- **Virtual Tokens**: 128 trainable prefix tokens prepended to input
- **Memory Usage**: 18426MiB on single GPU
- **Parameter Efficiency**: Only prefix embeddings are trainable
- **Task Adaptation**: Learns task-specific prompt representations

**P-Tuning v2 Architecture**

```mermaid
graph LR
    subgraph "Input Processing"
        VIRTUAL["Virtual Tokens<br/>128 trainable embeddings"]
        USER_INPUT["User Input<br/>tokenized sequence"]
    end
    
    subgraph "Model Processing"
        CONCAT["Concatenated Input<br/>[virtual_tokens] + [user_input]"]
        CHATGLM["ChatGLM3-6B<br/>frozen parameters"]
        ATTENTION["Multi-Head Attention<br/>with prefix context"]
    end
    
    subgraph "Training"
        LOSS["Loss Calculation<br/>only on response tokens"]
        BACKPROP["Gradient Update<br/>virtual tokens only"]
    end
    
    VIRTUAL --> CONCAT
    USER_INPUT --> CONCAT
    CONCAT --> CHATGLM
    CHATGLM --> ATTENTION
    ATTENTION --> LOSS
    LOSS --> BACKPROP
    BACKPROP --> VIRTUAL
```

Sources: [finetune_demo/configs/ptuning_v2.yaml:40-44](), [finetune_demo/README.md:20]()

## Configuration Management System

The fine-tuning system uses YAML configuration files to manage training parameters and method-specific settings. All configurations share common training parameters while specifying method-specific adaptations.

### Common Configuration Structure

```mermaid
graph TB
    subgraph "Configuration Components"
        DATA["data_config<br/>train_file, val_file, test_file"]
        LENGTH["Sequence Lengths<br/>max_input_length, max_output_length"]
        TRAINING["training_args<br/>Transformers TrainingArguments"]
        GENERATION["generation_config<br/>max_new_tokens"]
        PEFT["peft_config<br/>method-specific parameters"]
    end
    
    subgraph "Method-Specific Configs"
        SFT_YAML["sft.yaml<br/>DeepSpeed ZeRO-3"]
        LORA_YAML["lora.yaml<br/>LoRA parameters"]
        PTUNING_YAML["ptuning_v2.yaml<br/>PREFIX_TUNING"]
    end
    
    DATA --> SFT_YAML
    DATA --> LORA_YAML
    DATA --> PTUNING_YAML
    
    LENGTH --> SFT_YAML
    LENGTH --> LORA_YAML
    LENGTH --> PTUNING_YAML
    
    TRAINING --> SFT_YAML
    TRAINING --> LORA_YAML
    TRAINING --> PTUNING_YAML
    
    GENERATION --> SFT_YAML
    GENERATION --> LORA_YAML
    GENERATION --> PTUNING_YAML
    
    PEFT --> LORA_YAML
    PEFT --> PTUNING_YAML
```

### Key Configuration Parameters

| Parameter | SFT | LoRA | P-Tuning v2 | Purpose |
|-----------|-----|------|-------------|---------|
| `max_input_length` | 256 | 256 | 256 | Input sequence limit |
| `max_output_length` | 512 | 512 | 512 | Output sequence limit |
| `learning_rate` | 5e-5 | 5e-5 | 5e-5 | Training learning rate |
| `per_device_train_batch_size` | 4 | 4 | 4 | Batch size per device |
| `deepspeed` | ds_zero_3.json | Optional | Optional | Distributed training |
| `use_cpu` | N/A | false | false | CPU training mode |

Sources: [finetune_demo/configs/sft.yaml:1-38](), [finetune_demo/configs/lora.yaml:1-47](), [finetune_demo/configs/ptuning_v2.yaml:1-44]()

## Model Loading and Inference

The fine-tuned models use different loading mechanisms depending on the training method:

### Model Loading Strategy

```mermaid
graph TB
    subgraph "Model Detection"
        CHECK["Check adapter_config.json"]
        EXISTS{"adapter_config.json<br/>exists?"}
    end
    
    subgraph "Loading Methods"
        PEFT_LOAD["AutoPeftModelForCausalLM<br/>from_pretrained()"]
        STANDARD_LOAD["AutoModelForCausalLM<br/>from_pretrained()"]
    end
    
    subgraph "Model Types"
        ADAPTER["Adapter Model<br/>LoRA/P-Tuning v2"]
        FULL["Full Model<br/>SFT"]
    end
    
    CHECK --> EXISTS
    EXISTS -->|Yes| PEFT_LOAD
    EXISTS -->|No| STANDARD_LOAD
    
    PEFT_LOAD --> ADAPTER
    STANDARD_LOAD --> FULL
```

### Loading Implementation

The `load_model_and_tokenizer` function in [finetune_demo/inference_hf.py:240-258]() handles both adapter and full model loading:

```python
def load_model_and_tokenizer(
        model_dir: Union[str, Path], trust_remote_code: bool = True
) -> tuple[ModelType, TokenizerType]:
    model_dir = _resolve_path(model_dir)
    if (model_dir / 'adapter_config.json').exists():
        model = AutoPeftModelForCausalLM.from_pretrained(
            model_dir, trust_remote_code=trust_remote_code, device_map='auto'
        )
        tokenizer_dir = model.peft_config['default'].base_model_name_or_path
    else:
        model = AutoModelForCausalLM.from_pretrained(
            model_dir, trust_remote_code=trust_remote_code, device_map='auto'
        )
        tokenizer_dir = model_dir
    tokenizer = AutoTokenizer.from_pretrained(
        tokenizer_dir, trust_remote_code=trust_remote_code
    )
    return model, tokenizer
```

Sources: [finetune_demo/README.md:240-258](), [finetune_demo/README.md:244-248]()

## Training Execution

The fine-tuning process uses the `finetune_hf.py` script with different execution modes depending on hardware configuration:

### Execution Commands

**Single GPU Training** (LoRA/P-Tuning v2):
```bash
cd finetune_demo
python finetune_hf.py data/AdvertiseGen/ THUDM/chatglm3-6b configs/lora.yaml
```

**Multi-GPU Training** (SFT):
```bash
cd finetune_demo
OMP_NUM_THREADS=1 torchrun --standalone --nnodes=1 --nproc_per_node=8 \
  finetune_hf.py data/AdvertiseGen/ THUDM/chatglm3-6b configs/sft.yaml
```

**Resume from Checkpoint**:
```bash
cd finetune_demo
python finetune_hf.py data/AdvertiseGen/ THUDM/chatglm3-6b configs/lora.yaml yes
```

Sources: [finetune_demo/README.md:194-202](), [finetune_demo/README.md:211-215]()

---

# Page: Training Configuration and Parameters

# Training Configuration and Parameters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finetune_demo/configs/lora.yaml](finetune_demo/configs/lora.yaml)
- [finetune_demo/configs/ptuning_v2.yaml](finetune_demo/configs/ptuning_v2.yaml)
- [finetune_demo/configs/sft.yaml](finetune_demo/configs/sft.yaml)
- [finetune_demo/finetune_hf.py](finetune_demo/finetune_hf.py)
- [requirements.txt](requirements.txt)

</details>



This document covers the configuration system for fine-tuning ChatGLM3 models, including the structure of configuration files, parameter definitions, and how different training methods are configured. The configuration system supports three fine-tuning approaches: Supervised Fine-tuning (SFT), LoRA, and P-Tuning v2.

For information about the actual fine-tuning workflows and execution, see [Fine-tuning Workflows and Examples](#4.3). For details about the fine-tuning methods themselves, see [Fine-tuning Methods (SFT, LoRA, P-Tuning v2)](#4.1).

## Configuration System Architecture

The training configuration system is built around YAML files that define all aspects of the fine-tuning process. The system uses a hierarchical configuration structure that separates data, training, and method-specific parameters.

### Configuration System Overview

```mermaid
graph TB
    subgraph "Configuration Files"
        SFT_YAML["sft.yaml<br/>Full Fine-tuning Config"]
        LORA_YAML["lora.yaml<br/>LoRA Config"] 
        PTUNING_YAML["ptuning_v2.yaml<br/>P-Tuning v2 Config"]
    end
    
    subgraph "Configuration Classes"
        FINETUNE_CONFIG["FinetuningConfig<br/>Main Config Container"]
        DATA_CONFIG["DataConfig<br/>Dataset Parameters"]
        TRAINING_ARGS["Seq2SeqTrainingArguments<br/>Training Parameters"]
        PEFT_CONFIG["PeftConfig<br/>PEFT-specific Parameters"]
        GEN_CONFIG["GenerationConfig<br/>Generation Parameters"]
    end
    
    subgraph "Loading System"
        YAML_PARSER["_get_yaml_parser()<br/>YAML Loader"]
        FROM_FILE["FinetuningConfig.from_file()<br/>File Loader"]
        FROM_DICT["FinetuningConfig.from_dict()<br/>Dict Converter"]
    end
    
    subgraph "Training Pipeline"
        FINETUNE_HF["finetune_hf.py<br/>Main Training Script"]
        DATA_MANAGER["DataManager<br/>Dataset Handler"]
        TRAINER["Seq2SeqTrainer<br/>Training Loop"]
    end
    
    SFT_YAML --> YAML_PARSER
    LORA_YAML --> YAML_PARSER
    PTUNING_YAML --> YAML_PARSER
    
    YAML_PARSER --> FROM_FILE
    FROM_FILE --> FROM_DICT
    FROM_DICT --> FINETUNE_CONFIG
    
    FINETUNE_CONFIG --> DATA_CONFIG
    FINETUNE_CONFIG --> TRAINING_ARGS
    FINETUNE_CONFIG --> PEFT_CONFIG
    TRAINING_ARGS --> GEN_CONFIG
    
    FINETUNE_CONFIG --> FINETUNE_HF
    DATA_CONFIG --> DATA_MANAGER
    TRAINING_ARGS --> TRAINER
    PEFT_CONFIG --> TRAINER
```

Sources: [finetune_demo/finetune_hf.py:158-210](), [finetune_demo/configs/sft.yaml:1-38](), [finetune_demo/configs/lora.yaml:1-47](), [finetune_demo/configs/ptuning_v2.yaml:1-44]()

## Core Configuration Classes

The configuration system is built around several key classes that handle different aspects of the training setup.

### FinetuningConfig Class Structure

```mermaid
classDiagram
    class FinetuningConfig {
        +DataConfig data_config
        +int max_input_length
        +int max_output_length
        +Seq2SeqTrainingArguments training_args
        +Optional[PeftConfig] peft_config
        +from_dict(kwargs) FinetuningConfig
        +from_file(path) FinetuningConfig
        +__post_init__()
    }
    
    class DataConfig {
        +str train_file
        +Optional[str] val_file
        +Optional[str] test_file
        +Optional[int] num_proc
        +data_format str
        +data_files dict
    }
    
    class Seq2SeqTrainingArguments {
        +str output_dir
        +int max_steps
        +float learning_rate
        +int per_device_train_batch_size
        +int dataloader_num_workers
        +str save_strategy
        +int save_steps
        +str evaluation_strategy
        +int eval_steps
        +GenerationConfig generation_config
        +Optional[str] deepspeed
        +bool use_cpu
    }
    
    class PeftConfig {
        +str peft_type
        +str task_type
        +Union[int, dict] method_params
    }
    
    FinetuningConfig --> DataConfig
    FinetuningConfig --> Seq2SeqTrainingArguments
    FinetuningConfig --> PeftConfig
    Seq2SeqTrainingArguments --> GenerationConfig
```

Sources: [finetune_demo/finetune_hf.py:134-210]()

## Training Method Configuration Parameters

Each fine-tuning method has specific configuration requirements that are defined in the `peft_config` section of the YAML files.

### Method-Specific Parameter Mapping

| Parameter | SFT | LoRA | P-Tuning v2 | Description |
|-----------|-----|------|-------------|-------------|
| `peft_config` | Not used | Required | Required | PEFT method configuration |
| `peft_type` | N/A | `LORA` | `PREFIX_TUNING` | Type of parameter-efficient method |
| `task_type` | N/A | `CAUSAL_LM` | `CAUSAL_LM` | Task type for PEFT |
| `r` | N/A | `8` | N/A | LoRA rank parameter |
| `lora_alpha` | N/A | `32` | N/A | LoRA alpha scaling parameter |
| `lora_dropout` | N/A | `0.1` | N/A | LoRA dropout rate |
| `num_virtual_tokens` | N/A | N/A | `128` | Number of virtual tokens for P-Tuning |
| `deepspeed` | `ds_zero_3.json` | Optional | Optional | DeepSpeed configuration file |
| `use_cpu` | Auto-detected | `false` | `false` | CPU training mode |

Sources: [finetune_demo/configs/sft.yaml:37](), [finetune_demo/configs/lora.yaml:41-46](), [finetune_demo/configs/ptuning_v2.yaml:40-43]()

## Data Configuration Section

The `data_config` section defines dataset paths and processing parameters that are common across all training methods.

### Data Configuration Parameters

```yaml
data_config:
  train_file: train.json      # Training dataset file
  val_file: dev.json          # Validation dataset file  
  test_file: dev.json         # Test dataset file
  num_proc: 16               # Number of processes for data loading
```

### Supported Data Formats

The system supports the following data formats through the `DataManager` class:

- **JSON** (`.json`): Standard JSON format
- **JSONL** (`.jsonl`): JSON Lines format
- **CSV** (`.csv`): Comma-separated values

The data format is automatically detected from the file extension in [finetune_demo/finetune_hf.py:143-144]().

Sources: [finetune_demo/finetune_hf.py:134-156](), [finetune_demo/finetune_hf.py:212-229]()

## Training Arguments Configuration

The `training_args` section contains parameters that control the training process, based on the `Seq2SeqTrainingArguments` class from Transformers.

### Core Training Parameters

| Parameter | Default/Example | Description |
|-----------|-----------------|-------------|
| `output_dir` | `./output` | Directory for saving model checkpoints |
| `max_steps` | `3000` | Maximum number of training steps |
| `learning_rate` | `5e-5` | Learning rate for optimization |
| `per_device_train_batch_size` | `4` | Batch size per device for training |
| `per_device_eval_batch_size` | `16` | Batch size per device for evaluation |
| `dataloader_num_workers` | `16` | Number of workers for data loading |
| `remove_unused_columns` | `false` | Whether to remove unused dataset columns |

### Checkpoint and Logging Configuration

| Parameter | Default/Example | Description |
|-----------|-----------------|-------------|
| `save_strategy` | `steps` | When to save checkpoints (`steps` or `epoch`) |
| `save_steps` | `500` | Number of steps between checkpoint saves |
| `log_level` | `info` | Logging level |
| `logging_strategy` | `steps` | When to log (`steps` or `epoch`) |
| `logging_steps` | `10` | Number of steps between log outputs |

### Evaluation Configuration

| Parameter | Default/Example | Description |
|-----------|-----------------|-------------|
| `evaluation_strategy` | `steps` | When to evaluate (`steps`, `epoch`, or `no`) |
| `eval_steps` | `500` | Number of steps between evaluations |
| `predict_with_generate` | `true` | Use generation for evaluation predictions |

Sources: [finetune_demo/configs/sft.yaml:8-33](), [finetune_demo/configs/lora.yaml:8-40](), [finetune_demo/configs/ptuning_v2.yaml:8-39]()

## Generation Configuration

The `generation_config` section within `training_args` controls text generation during evaluation and inference.

### Generation Parameters

```yaml
generation_config:
  max_new_tokens: 512    # Maximum number of tokens to generate
```

The generation configuration is processed by the `GenerationConfig` class and includes additional parameters set automatically by the training script:

- `pad_token_id`: Set to tokenizer's pad token ID in [finetune_demo/finetune_hf.py:506-508]()
- `eos_token_id`: Set to multiple stop tokens in [finetune_demo/finetune_hf.py:509-513]()

Sources: [finetune_demo/configs/sft.yaml:34-36](), [finetune_demo/finetune_hf.py:506-513]()

## Configuration Loading Workflow

The configuration loading process involves parsing YAML files and converting them into appropriate Python objects.

### Configuration Loading Process

```mermaid
sequenceDiagram
    participant CLI as "Command Line"
    participant MAIN as "main()"
    participant FTCONFIG as "FinetuningConfig"
    participant PARSER as "_get_yaml_parser()"
    participant DICT_CONV as "from_dict()"
    participant POST_INIT as "__post_init__()"
    
    CLI->>MAIN: "config_file path"
    MAIN->>FTCONFIG: "FinetuningConfig.from_file(config_file)"
    FTCONFIG->>PARSER: "Load YAML content"
    PARSER-->>FTCONFIG: "Raw dict data"
    FTCONFIG->>DICT_CONV: "Convert dict to objects"
    
    Note over DICT_CONV: Convert training_args dict<br/>to Seq2SeqTrainingArguments
    Note over DICT_CONV: Convert data_config dict<br/>to DataConfig
    Note over DICT_CONV: Convert peft_config dict<br/>to PeftConfig (if present)
    
    DICT_CONV->>POST_INIT: "Validate and adjust settings"
    
    Note over POST_INIT: Disable evaluation if<br/>do_eval=False or val_file=None
    Note over POST_INIT: Set eval batch size if<br/>not specified
    
    POST_INIT-->>MAIN: "Complete FinetuningConfig object"
```

### Configuration Validation Logic

The `__post_init__` method in `FinetuningConfig` performs validation and adjustment of configuration parameters:

1. **Evaluation Settings**: Disables evaluation if `do_eval` is `False` or no validation file is provided [finetune_demo/finetune_hf.py:171-175]()
2. **Batch Size**: Sets evaluation batch size to training batch size if not specified [finetune_demo/finetune_hf.py:177-180]()

Sources: [finetune_demo/finetune_hf.py:170-181](), [finetune_demo/finetune_hf.py:205-209](), [finetune_demo/finetune_hf.py:126-131]()

## Sequence Length Configuration

Two critical parameters control input and output sequence lengths across all training methods:

```yaml
max_input_length: 256    # Maximum input sequence length
max_output_length: 512   # Maximum output sequence length  
```

These parameters are used in:
- Data preprocessing: [finetune_demo/finetune_hf.py:275-326]()
- Batch processing: [finetune_demo/finetune_hf.py:323-324]()
- Evaluation processing: [finetune_demo/finetune_hf.py:354-372]()

The total maximum sequence length is calculated as `max_input_length + max_output_length + 1` in the processing functions.

Sources: [finetune_demo/configs/sft.yaml:6-7](), [finetune_demo/finetune_hf.py:323-324]()

## DeepSpeed Integration

For distributed training and memory optimization, the configuration system supports DeepSpeed integration through the `deepspeed` parameter in `training_args`.

### DeepSpeed Configuration Files

The system references external DeepSpeed configuration files:
- `ds_zero_2.json`: ZeRO Stage 2 configuration
- `ds_zero_3.json`: ZeRO Stage 3 configuration (used in SFT)

The DeepSpeed configuration is specified as an absolute path in the YAML files and is used primarily for full fine-tuning (SFT) due to its memory requirements.

Sources: [finetune_demo/configs/sft.yaml:37](), [finetune_demo/configs/lora.yaml:38]()

---

# Page: Fine-tuning Workflows and Examples

# Fine-tuning Workflows and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finetune_demo/finetune_hf.py](finetune_demo/finetune_hf.py)
- [finetune_demo/inference_hf.py](finetune_demo/inference_hf.py)
- [finetune_demo/lora_finetune.ipynb](finetune_demo/lora_finetune.ipynb)
- [finetune_demo/requirements.txt](finetune_demo/requirements.txt)
- [requirements.txt](requirements.txt)
- [update_requirements.sh](update_requirements.sh)

</details>



This document provides practical step-by-step workflows for fine-tuning ChatGLM3 models, including command-line and Jupyter notebook examples. It focuses on the execution of fine-tuning tasks using the provided scripts and tools.

For information about the different fine-tuning methods (SFT, LoRA, P-Tuning v2), see [Fine-tuning Methods](#4.1). For details about configuration files and training parameters, see [Training Configuration and Parameters](#4.2).

## Fine-tuning Workflow Overview

```mermaid
graph TD
    subgraph "Data Preparation"
        RAW["Raw Dataset Files<br/>JSON/CSV format"] 
        CONVERT["convert_adgen()<br/>Data Conversion"]
        PROCESSED["Processed Dataset<br/>train.json, dev.json"]
    end
    
    subgraph "Configuration"
        CONFIG_FILE["Configuration YAML<br/>sft.yaml, lora.yaml, ptuning_v2.yaml"]
        FINETUNING_CONFIG["FinetuningConfig.from_file()<br/>Configuration Loading"]
    end
    
    subgraph "Training Pipeline"
        DATA_MANAGER["DataManager<br/>Dataset Management"]
        LOAD_MODEL["load_tokenizer_and_model()<br/>Model Loading"]
        PROCESS_BATCH["process_batch()<br/>Data Processing"]
        SEQ2SEQ_TRAINER["Seq2SeqTrainer<br/>Training Execution"]
    end
    
    subgraph "Output"
        CHECKPOINT["Model Checkpoint<br/>output/checkpoint-*"]
        ADAPTER_MODEL["Adapter Model<br/>adapter_config.json"]
    end
    
    subgraph "Inference"
        INFERENCE_SCRIPT["inference_hf.py<br/>Model Testing"]
        LOAD_PEFT["AutoPeftModelForCausalLM<br/>PEFT Model Loading"]
    end
    
    RAW --> CONVERT
    CONVERT --> PROCESSED
    CONFIG_FILE --> FINETUNING_CONFIG
    PROCESSED --> DATA_MANAGER
    FINETUNING_CONFIG --> LOAD_MODEL
    DATA_MANAGER --> PROCESS_BATCH
    LOAD_MODEL --> SEQ2SEQ_TRAINER
    PROCESS_BATCH --> SEQ2SEQ_TRAINER
    SEQ2SEQ_TRAINER --> CHECKPOINT
    SEQ2SEQ_TRAINER --> ADAPTER_MODEL
    CHECKPOINT --> INFERENCE_SCRIPT
    ADAPTER_MODEL --> LOAD_PEFT
    LOAD_PEFT --> INFERENCE_SCRIPT
```

Sources: [finetune_demo/finetune_hf.py:1-576](), [finetune_demo/lora_finetune.ipynb:1-1500](), [finetune_demo/inference_hf.py:1-57]()

## Data Preparation Workflow

The fine-tuning process begins with data preparation. The system expects datasets in a specific conversation format.

```mermaid
graph LR
    subgraph "Input Formats"
        RAW_JSON["Raw JSON Files<br/>{'content': '...', 'summary': '...'}"]
        RAW_CSV["Raw CSV Files<br/>content,summary columns"]
    end
    
    subgraph "Conversion Process"
        CONVERT_FUNC["convert_adgen()<br/>Format Converter"]
        CONVERSATION_FORMAT["Conversation Format<br/>{'conversations': [...]}"]
    end
    
    subgraph "Processing Pipeline"
        LOAD_DATASET["load_dataset()<br/>HuggingFace Datasets"]
        DATA_MANAGER_CLASS["DataManager.__init__()<br/>Dataset Management"]
        PROCESS_BATCH_FUNC["process_batch()<br/>Tokenization & Labeling"]
    end
    
    subgraph "Training Data"
        INPUT_IDS["input_ids<br/>Tokenized Input"]
        LABELS["labels<br/>Training Labels"]
        LOSS_MASKS["loss_masks<br/>Loss Computation Masks"]
    end
    
    RAW_JSON --> CONVERT_FUNC
    RAW_CSV --> CONVERT_FUNC
    CONVERT_FUNC --> CONVERSATION_FORMAT
    CONVERSATION_FORMAT --> LOAD_DATASET
    LOAD_DATASET --> DATA_MANAGER_CLASS
    DATA_MANAGER_CLASS --> PROCESS_BATCH_FUNC
    PROCESS_BATCH_FUNC --> INPUT_IDS
    PROCESS_BATCH_FUNC --> LABELS
    PROCESS_BATCH_FUNC --> LOSS_MASKS
```

Sources: [finetune_demo/lora_finetune.ipynb:76-116](), [finetune_demo/finetune_hf.py:212-267](), [finetune_demo/finetune_hf.py:275-327]()

### Data Format Requirements

The training data must follow ChatGLM3's conversation format:

```json
{
  "conversations": [
    {"role": "user", "content": "Input text"},
    {"role": "assistant", "content": "Expected output"}
  ]
}
```

The `process_batch()` function handles tokenization and creates appropriate loss masks, ensuring that only assistant responses contribute to the training loss [finetune_demo/finetune_hf.py:299-322]().

## Training Execution Methods

### Command Line Training

The primary training interface is through `finetune_hf.py` with the following workflow:

```mermaid
graph TD
    subgraph "Command Line Interface"
        TYPER_APP["typer.Typer<br/>CLI Application"]
        MAIN_FUNC["main()<br/>Entry Point"]
        ARGS["Command Arguments<br/>data_dir, model_dir, config_file"]
    end
    
    subgraph "Configuration Loading"
        CONFIG_LOAD["FinetuningConfig.from_file()<br/>YAML Config Parser"]
        DATA_CONFIG["DataConfig<br/>Dataset Configuration"]
        PEFT_CONFIG["PeftConfig<br/>PEFT Method Configuration"]
        TRAINING_ARGS["Seq2SeqTrainingArguments<br/>Training Parameters"]
    end
    
    subgraph "Model Preparation"
        LOAD_TOKENIZER["AutoTokenizer.from_pretrained()<br/>Tokenizer Loading"]
        LOAD_MODEL_FUNC["load_tokenizer_and_model()<br/>Model Loading"]
        PEFT_MODEL["get_peft_model()<br/>PEFT Model Wrapping"]
        PREPARE_TRAINING["_prepare_model_for_training()<br/>FP32 Conversion"]
    end
    
    subgraph "Training Loop"
        TRAINER_INIT["Seq2SeqTrainer()<br/>Trainer Initialization"]
        TRAIN_CALL["trainer.train()<br/>Training Execution"]
        CHECKPOINT_SAVE["Checkpoint Saving<br/>output/checkpoint-*"]
    end
    
    TYPER_APP --> MAIN_FUNC
    MAIN_FUNC --> ARGS
    ARGS --> CONFIG_LOAD
    CONFIG_LOAD --> DATA_CONFIG
    CONFIG_LOAD --> PEFT_CONFIG
    CONFIG_LOAD --> TRAINING_ARGS
    CONFIG_LOAD --> LOAD_TOKENIZER
    LOAD_TOKENIZER --> LOAD_MODEL_FUNC
    LOAD_MODEL_FUNC --> PEFT_MODEL
    PEFT_MODEL --> PREPARE_TRAINING
    PREPARE_TRAINING --> TRAINER_INIT
    TRAINER_INIT --> TRAIN_CALL
    TRAIN_CALL --> CHECKPOINT_SAVE
```

Sources: [finetune_demo/finetune_hf.py:442-576](), [finetune_demo/finetune_hf.py:384-417]()

### Training Execution Commands

| Training Method | Command Example |
|-----------------|-----------------|
| LoRA Fine-tuning | `python finetune_hf.py data/AdvertiseGen_fix /path/to/chatglm3-6b configs/lora.yaml` |
| Full Fine-tuning | `python finetune_hf.py data/AdvertiseGen_fix /path/to/chatglm3-6b configs/sft.yaml` |
| P-Tuning v2 | `python finetune_hf.py data/AdvertiseGen_fix /path/to/chatglm3-6b configs/ptuning_v2.yaml` |

### Multi-GPU Training

Multi-GPU training uses `torchrun` with DeepSpeed integration:

```bash
torchrun --standalone --nnodes=1 --nproc-per-node=2 finetune_hf.py \
    data/AdvertiseGen_fix \
    /path/to/chatglm3-6b \
    configs/lora.yaml
```

Sources: [finetune_demo/finetune_hf.py:521-533]()

## Jupyter Notebook Workflow

The LoRA fine-tuning notebook provides an interactive workflow:

```mermaid
graph TD
    subgraph "Environment Setup"
        PWD_CHECK["pwd<br/>Directory Verification"]
        REQ_INSTALL["Requirements Installation<br/>requirements.txt"]
    end
    
    subgraph "Data Preparation"
        DOWNLOAD["Dataset Download<br/>AdvertiseGen from Cloud"]
        DATA_CONVERT["convert_adgen()<br/>Format Conversion"]
        DATA_FIX["AdvertiseGen_fix<br/>Processed Dataset"]
    end
    
    subgraph "Training Execution"
        CLI_COMMAND["Command Line Call<br/>!python finetune_hf.py"]
        LORA_CONFIG["lora.yaml<br/>LoRA Configuration"]
        TRAINING_OUTPUT["Training Logs<br/>Loss and Metrics"]
    end
    
    subgraph "Model Output"
        CHECKPOINT_DIR["./output/checkpoint-*<br/>Training Checkpoints"]
        ADAPTER_FILES["Adapter Files<br/>adapter_config.json, adapter_model.bin"]
    end
    
    PWD_CHECK --> REQ_INSTALL
    REQ_INSTALL --> DOWNLOAD
    DOWNLOAD --> DATA_CONVERT
    DATA_CONVERT --> DATA_FIX
    DATA_FIX --> CLI_COMMAND
    CLI_COMMAND --> LORA_CONFIG
    LORA_CONFIG --> TRAINING_OUTPUT
    TRAINING_OUTPUT --> CHECKPOINT_DIR
    CHECKPOINT_DIR --> ADAPTER_FILES
```

Sources: [finetune_demo/lora_finetune.ipynb:36-59](), [finetune_demo/lora_finetune.ipynb:142-145]()

### Hardware Requirements for Notebook Example

| Resource | Requirement |
|----------|-------------|
| GPU Memory | 24GB+ (recommended 30-series or A10) |
| System RAM | 16GB |
| GPU Architecture | sm80+ (30-series or newer) |

Sources: [finetune_demo/lora_finetune.ipynb:9-13]()

## Inference Workflow

After training, the `inference_hf.py` script provides model testing capabilities:

```mermaid
graph LR
    subgraph "Model Detection"
        MODEL_DIR["Model Directory<br/>Path Input"]
        ADAPTER_CHECK["adapter_config.json<br/>Existence Check"]
    end
    
    subgraph "Model Loading"
        AUTOPEFT["AutoPeftModelForCausalLM<br/>PEFT Model Loading"]
        AUTOMODEL["AutoModelForCausalLM<br/>Standard Model Loading"]
        TOKENIZER_LOAD["AutoTokenizer.from_pretrained()<br/>Tokenizer Loading"]
    end
    
    subgraph "Inference"
        CHAT_METHOD["model.chat()<br/>Response Generation"]
        OUTPUT["Response Text<br/>Generated Output"]
    end
    
    MODEL_DIR --> ADAPTER_CHECK
    ADAPTER_CHECK -->|"exists"| AUTOPEFT
    ADAPTER_CHECK -->|"not exists"| AUTOMODEL
    AUTOPEFT --> TOKENIZER_LOAD
    AUTOMODEL --> TOKENIZER_LOAD
    TOKENIZER_LOAD --> CHAT_METHOD
    CHAT_METHOD --> OUTPUT
```

Sources: [finetune_demo/inference_hf.py:27-42](), [finetune_demo/inference_hf.py:45-52]()

### Inference Command Examples

```bash
# Test LoRA fine-tuned model
python inference_hf.py ./output/checkpoint-2000 --prompt "Generate an advertisement for a smartphone"

# Test full fine-tuned model
python inference_hf.py ./output/final_model --prompt "Write a product description"
```

## Resume Training Workflow

The training script supports resuming from checkpoints:

```mermaid
graph TD
    subgraph "Resume Options"
        AUTO_RESUME["auto_resume_from_checkpoint<br/>Parameter"]
        YES_OPTION["'YES'<br/>Latest Checkpoint"]
        NUMBER_OPTION["Checkpoint Number<br/>Specific Checkpoint"]
        NO_OPTION["''<br/>Fresh Training"]
    end
    
    subgraph "Checkpoint Detection"
        LIST_DIR["os.listdir()<br/>Directory Scanning"]
        FIND_LATEST["Latest Checkpoint<br/>checkpoint-* Pattern"]
        VALIDATE_NUM["Checkpoint Validation<br/>isdigit() Check"]
    end
    
    subgraph "Resume Execution"
        DO_RF_CHECKPOINT["do_rf_checkpoint()<br/>Resume Function"]
        ENABLE_GRAD["enable_input_require_grads()<br/>Gradient Setup"]
        TRAINER_RESUME["trainer.train(resume_from_checkpoint)<br/>Resume Training"]
    end
    
    AUTO_RESUME --> YES_OPTION
    AUTO_RESUME --> NUMBER_OPTION
    AUTO_RESUME --> NO_OPTION
    
    YES_OPTION --> LIST_DIR
    NUMBER_OPTION --> VALIDATE_NUM
    LIST_DIR --> FIND_LATEST
    VALIDATE_NUM --> DO_RF_CHECKPOINT
    FIND_LATEST --> DO_RF_CHECKPOINT
    DO_RF_CHECKPOINT --> ENABLE_GRAD
    ENABLE_GRAD --> TRAINER_RESUME
```

Sources: [finetune_demo/finetune_hf.py:535-568]()

## Training Monitoring and Evaluation

The training process includes built-in evaluation and monitoring:

| Metric | Description | Implementation |
|--------|-------------|----------------|
| Training Loss | Cross-entropy loss on training data | `Seq2SeqTrainer` automatic logging |
| ROUGE Scores | Text similarity metrics | `compute_metrics()` function |
| BLEU Score | Translation quality metric | `sentence_bleu()` from NLTK |
| Gradient Norm | Training stability indicator | Built-in trainer logging |

The evaluation runs automatically during training at specified intervals, using the `compute_metrics()` function which calculates ROUGE-1, ROUGE-2, ROUGE-L, and BLEU-4 scores [finetune_demo/finetune_hf.py:419-440]().

Sources: [finetune_demo/finetune_hf.py:419-440](), [finetune_demo/finetune_hf.py:521-533]()

---

# Page: Demo Applications and User Interfaces

# Demo Applications and User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [basic_demo/cli_batch_request_demo.py](basic_demo/cli_batch_request_demo.py)
- [basic_demo/web_demo_gradio.py](basic_demo/web_demo_gradio.py)
- [basic_demo/web_demo_streamlit.py](basic_demo/web_demo_streamlit.py)
- [composite_demo/demo_chat.py](composite_demo/demo_chat.py)
- [composite_demo/demo_ci.py](composite_demo/demo_ci.py)
- [composite_demo/demo_tool.py](composite_demo/demo_tool.py)
- [composite_demo/main.py](composite_demo/main.py)
- [composite_demo/requirements.txt](composite_demo/requirements.txt)

</details>



This document describes the demo applications and user interfaces provided in the ChatGLM3 repository. These applications showcase different interaction patterns with the ChatGLM3-6B model, including basic chat, tool integration, and code interpretation capabilities. The demos serve as both functional applications and reference implementations for integrating ChatGLM3 into custom applications.

For information about the underlying API server that powers some of these demos, see [OpenAI-Compatible API Server](#3.1). For details about fine-tuning models used in demos, see [Fine-tuning and Model Customization](#4).

## Demo Application Architecture

The ChatGLM3 repository provides several categories of demo applications, each designed to showcase different capabilities and interaction patterns:

```mermaid
graph TB
    subgraph "Model Layer"
        MODEL["ChatGLM3-6B Model<br/>AutoModel.from_pretrained()"]
        TOKENIZER["AutoTokenizer<br/>apply_chat_template()"]
    end
    
    subgraph "Web Demos"
        GRADIO["web_demo_gradio.py<br/>Gradio Interface"]
        STREAMLIT_SIMPLE["web_demo_streamlit.py<br/>Simple Streamlit"]
        COMPOSITE["composite_demo/main.py<br/>Multi-mode Streamlit"]
    end
    
    subgraph "CLI Demos"
        BATCH_CLI["cli_batch_request_demo.py<br/>Batch Processing"]
    end
    
    subgraph "Composite Demo Modes"
        CHAT_MODE["demo_chat.py<br/>Chat Mode"]
        TOOL_MODE["demo_tool.py<br/>Tool Calling"]
        CI_MODE["demo_ci.py<br/>Code Interpreter"]
    end
    
    subgraph "Supporting Components"
        CLIENT["client.py<br/>HFClient Interface"]
        CONVERSATION["conversation.py<br/>Conversation Management"]
        TOOL_REGISTRY["tool_registry.py<br/>Tool Functions"]
        CODE_KERNEL["CodeKernel<br/>Jupyter Integration"]
    end
    
    MODEL --> GRADIO
    MODEL --> STREAMLIT_SIMPLE
    MODEL --> BATCH_CLI
    TOKENIZER --> GRADIO
    TOKENIZER --> STREAMLIT_SIMPLE
    TOKENIZER --> BATCH_CLI
    
    COMPOSITE --> CHAT_MODE
    COMPOSITE --> TOOL_MODE
    COMPOSITE --> CI_MODE
    
    CLIENT --> CHAT_MODE
    CLIENT --> TOOL_MODE
    CLIENT --> CI_MODE
    
    CONVERSATION --> CHAT_MODE
    CONVERSATION --> TOOL_MODE
    CONVERSATION --> CI_MODE
    
    TOOL_REGISTRY --> TOOL_MODE
    CODE_KERNEL --> CI_MODE
```

Sources: [composite_demo/main.py:1-101](), [basic_demo/web_demo_gradio.py:1-184](), [basic_demo/web_demo_streamlit.py:1-87](), [basic_demo/cli_batch_request_demo.py:1-78]()

## Interaction Patterns and Model Loading

The demos implement different patterns for interacting with the ChatGLM3 model, each optimized for specific use cases:

```mermaid
graph LR
    subgraph "Model Loading Strategies"
        DIRECT_LOAD["load_model_and_tokenizer()<br/>basic_demo files"]
        CACHED_LOAD["@st.cache_resource<br/>get_model()"]
        CLIENT_LOAD["get_client()<br/>HFClient wrapper"]
    end
    
    subgraph "Interaction Methods"
        STREAM_CHAT["model.stream_chat()<br/>Streaming responses"]
        GENERATE_STREAM["client.generate_stream()<br/>Token-level streaming"]
        BATCH_GENERATE["model.generate()<br/>Batch processing"]
    end
    
    subgraph "Response Processing"
        PARSE_TEXT["parse_text()<br/>Markdown formatting"]
        POSTPROCESS["postprocess_text()<br/>Clean output"]
        CONVERSATION_MGR["Conversation class<br/>Role management"]
    end
    
    DIRECT_LOAD --> STREAM_CHAT
    CACHED_LOAD --> STREAM_CHAT
    CLIENT_LOAD --> GENERATE_STREAM
    
    DIRECT_LOAD --> BATCH_GENERATE
    
    STREAM_CHAT --> PARSE_TEXT
    GENERATE_STREAM --> POSTPROCESS
    BATCH_GENERATE --> CONVERSATION_MGR
    
    PARSE_TEXT --> CONVERSATION_MGR
    POSTPROCESS --> CONVERSATION_MGR
```

Sources: [basic_demo/web_demo_gradio.py:52-72](), [basic_demo/web_demo_streamlit.py:28-34](), [composite_demo/demo_chat.py:7](), [composite_demo/conversation.py]()

## Web-Based Demo Implementation

### Gradio Interface (`web_demo_gradio.py`)

The Gradio demo provides an interactive chat interface with real-time streaming responses:

| Component | Implementation | Purpose |
|-----------|---------------|---------|
| Model Loading | `load_model_and_tokenizer()` | Supports both base and PEFT models |
| Streaming | `TextIteratorStreamer` | Real-time token generation |
| Stopping Criteria | `StopOnTokens` class | Handles conversation boundaries |
| Text Processing | `parse_text()` | Converts markdown to HTML |

The demo implements a `predict()` function that manages the conversation flow:

```mermaid
graph TD
    USER_INPUT["User Input<br/>gr.Textbox"] --> HISTORY_UPDATE["History Update<br/>messages list"]
    HISTORY_UPDATE --> CHAT_TEMPLATE["Chat Template<br/>tokenizer.apply_chat_template()"]
    CHAT_TEMPLATE --> MODEL_GENERATE["Model Generation<br/>model.generate()"]
    MODEL_GENERATE --> STREAMER["TextIteratorStreamer<br/>Real-time output"]
    STREAMER --> GRADIO_UPDATE["Gradio Interface Update<br/>yield history"]
    
    subgraph "Parameters"
        MAX_LENGTH["max_length: 16384"]
        TOP_P["top_p: 0.8"]
        TEMPERATURE["temperature: 0.6"]
        SYSTEM_PROMPT["system_prompt"]
    end
    
    MAX_LENGTH --> MODEL_GENERATE
    TOP_P --> MODEL_GENERATE
    TEMPERATURE --> MODEL_GENERATE
    SYSTEM_PROMPT --> HISTORY_UPDATE
```

Sources: [basic_demo/web_demo_gradio.py:115-153](), [basic_demo/web_demo_gradio.py:84-113](), [basic_demo/web_demo_gradio.py:75-82]()

### Composite Demo Architecture

The composite demo (`composite_demo/main.py`) provides a unified interface for three interaction modes:

| Mode | File | Core Function | Special Features |
|------|------|---------------|------------------|
| Chat | `demo_chat.py` | Basic conversation | System prompt support |
| Tool | `demo_tool.py` | Function calling | Manual/automatic tool execution |
| Code Interpreter | `demo_ci.py` | Code execution | Jupyter kernel integration |

```mermaid
graph TB
    MAIN_APP["main.py<br/>Streamlit App"] --> MODE_SELECTOR["st.radio()<br/>Mode Selection"]
    
    MODE_SELECTOR --> CHAT_TAB["💬 Chat"]
    MODE_SELECTOR --> TOOL_TAB["🛠️ Tool"]
    MODE_SELECTOR --> CI_TAB["🧑‍💻 Code Interpreter"]
    
    CHAT_TAB --> DEMO_CHAT["demo_chat.main()<br/>Basic conversation"]
    TOOL_TAB --> DEMO_TOOL["demo_tool.main()<br/>Tool calling"]
    CI_TAB --> DEMO_CI["demo_ci.main()<br/>Code execution"]
    
    subgraph "Shared Parameters"
        TOP_P["top_p: 0.8"]
        TEMPERATURE["temperature: 0.95"]
        REPETITION_PENALTY["repetition_penalty: 1.1"]
        MAX_TOKENS["max_new_tokens: 256"]
    end
    
    subgraph "Session State"
        CHAT_HISTORY["st.session_state.chat_history"]
        TOOL_HISTORY["st.session_state.tool_history"]
        CI_HISTORY["st.session_state.ci_history"]
    end
    
    TOP_P --> DEMO_CHAT
    TOP_P --> DEMO_TOOL
    TOP_P --> DEMO_CI
    
    CHAT_HISTORY --> DEMO_CHAT
    TOOL_HISTORY --> DEMO_TOOL
    CI_HISTORY --> DEMO_CI
```

Sources: [composite_demo/main.py:70-101](), [composite_demo/main.py:26-28](), [composite_demo/main.py:31-43]()

## Tool Integration Demo

The tool demo (`demo_tool.py`) showcases ChatGLM3's function calling capabilities:

```mermaid
graph TB
    USER_QUERY["User Query"] --> TOOL_DETECTION["Model detects tool need<br/>&lt;|assistant|&gt; token"]
    TOOL_DETECTION --> TOOL_CALL_GEN["Generate tool call<br/>YAML format"]
    TOOL_CALL_GEN --> EXTRACT_CODE["extract_code()<br/>Parse tool arguments"]
    EXTRACT_CODE --> MANUAL_CHECK{"Manual Mode?"}
    
    MANUAL_CHECK -->|Yes| USER_INPUT["User provides result"]
    MANUAL_CHECK -->|No| DISPATCH_TOOL["dispatch_tool()<br/>Execute function"]
    
    DISPATCH_TOOL --> TOOL_RESULT["Tool execution result"]
    USER_INPUT --> TOOL_RESULT
    TOOL_RESULT --> OBSERVATION["&lt;|observation|&gt; token<br/>Result processing"]
    OBSERVATION --> CONTINUE_GENERATION["Continue model generation"]
    
    subgraph "Tool Registry"
        GET_TOOLS["get_tools()<br/>Available functions"]
        EXAMPLE_TOOL["get_current_weather<br/>Example tool definition"]
    end
    
    GET_TOOLS --> TOOL_DETECTION
    EXAMPLE_TOOL --> GET_TOOLS
```

Sources: [composite_demo/demo_tool.py:63-209](), [composite_demo/demo_tool.py:12-26](), [composite_demo/demo_tool.py:46-51]()

## Code Interpreter Integration

The code interpreter demo (`demo_ci.py`) integrates Jupyter kernel execution:

```mermaid
graph TB
    USER_REQUEST["User Code Request"] --> CI_DETECTION["Model generates code<br/>&lt;|assistant|&gt;interpreter"]
    CI_DETECTION --> CODE_EXTRACTION["extract_code()<br/>Parse code block"]
    CODE_EXTRACTION --> KERNEL_EXEC["CodeKernel.execute()<br/>Jupyter execution"]
    
    KERNEL_EXEC --> RESULT_TYPE{"Result Type"}
    RESULT_TYPE -->|text| TEXT_RESULT["Text output"]
    RESULT_TYPE -->|image| IMAGE_RESULT["b64_2_img()<br/>Image display"]
    RESULT_TYPE -->|error| ERROR_RESULT["clean_ansi_codes()<br/>Error formatting"]
    
    TEXT_RESULT --> OBSERVATION_TOKEN["&lt;|observation|&gt;<br/>Result injection"]
    IMAGE_RESULT --> OBSERVATION_TOKEN
    ERROR_RESULT --> OBSERVATION_TOKEN
    
    OBSERVATION_TOKEN --> CONTINUE_GEN["Continue generation"]
    
    subgraph "Jupyter Integration"
        KERNEL_MANAGER["jupyter_client.KernelManager<br/>Backend kernel"]
        BLOCKING_CLIENT["blocking_client()<br/>Code execution"]
        IPYKERNEL["IPYKERNEL='chatglm3-demo'<br/>Kernel name"]
    end
    
    KERNEL_MANAGER --> KERNEL_EXEC
    BLOCKING_CLIENT --> KERNEL_EXEC
    IPYKERNEL --> KERNEL_MANAGER
```

Sources: [composite_demo/demo_ci.py:224-345](), [composite_demo/demo_ci.py:24-154](), [composite_demo/demo_ci.py:156-199]()

## CLI Batch Processing

The batch CLI demo (`cli_batch_request_demo.py`) demonstrates efficient processing of multiple requests:

```mermaid
graph LR
    BATCH_QUERIES["List of queries<br/>batch_queries"] --> TOKENIZE["tokenizer()<br/>Batch tokenization"]
    TOKENIZE --> PADDING["padding='longest'<br/>Align sequences"]
    PADDING --> MODEL_GENERATE["model.generate()<br/>Batch generation"]
    
    MODEL_GENERATE --> DECODE_LOOP["Decode each output<br/>tokenizer.decode()"]
    DECODE_LOOP --> BATCH_RESPONSE["List of responses<br/>batched_response"]
    
    subgraph "Generation Parameters"
        MAX_LENGTH["max_length: 2048"]
        DO_SAMPLE["do_sample: True"]
        TOP_P_VAL["top_p: 0.8"]
        TEMPERATURE_VAL["temperature: 0.8"]
        EOS_TOKENS["eos_token_id<br/>[eos, &lt;|user|&gt;, &lt;|assistant|&gt;]"]
    end
    
    MAX_LENGTH --> MODEL_GENERATE
    DO_SAMPLE --> MODEL_GENERATE
    TOP_P_VAL --> MODEL_GENERATE
    TEMPERATURE_VAL --> MODEL_GENERATE
    EOS_TOKENS --> MODEL_GENERATE
```

Sources: [basic_demo/cli_batch_request_demo.py:11-59](), [basic_demo/cli_batch_request_demo.py:62-78]()

## Configuration and Dependencies

### Web Demo Dependencies

The composite demo requires specific dependencies for advanced features:

| Package | Purpose | Used In |
|---------|---------|---------|
| `huggingface_hub>=0.19.4` | Model downloading | All demos |
| `pillow>=10.1.0` | Image processing | Code interpreter |
| `pyyaml>=6.0.1` | Tool configuration | Tool demo |
| `ipykernel>=6.26.0` | Code execution | Code interpreter |
| `jupyter_client>=8.6.0` | Kernel management | Code interpreter |

### Model Configuration

Demo applications support flexible model loading through environment variables:

```mermaid
graph TD
    ENV_VARS["Environment Variables"] --> MODEL_PATH["MODEL_PATH<br/>Default: 'THUDM/chatglm3-6b'"]
    ENV_VARS --> TOKENIZER_PATH["TOKENIZER_PATH<br/>Default: MODEL_PATH"]
    ENV_VARS --> IPYKERNEL_VAR["IPYKERNEL<br/>Default: 'chatglm3-demo'"]
    
    MODEL_PATH --> ADAPTER_CHECK{"adapter_config.json<br/>exists?"}
    ADAPTER_CHECK -->|Yes| PEFT_LOAD["AutoPeftModelForCausalLM<br/>Load PEFT model"]
    ADAPTER_CHECK -->|No| STANDARD_LOAD["AutoModelForCausalLM<br/>Load base model"]
    
    PEFT_LOAD --> TOKENIZER_LOAD
    STANDARD_LOAD --> TOKENIZER_LOAD["AutoTokenizer.from_pretrained()"]
    
    IPYKERNEL_VAR --> KERNEL_MANAGER["KernelManager<br/>Code interpreter setup"]
```

Sources: [basic_demo/web_demo_gradio.py:43-45](), [basic_demo/web_demo_streamlit.py:18-19](), [composite_demo/demo_ci.py:17](), [basic_demo/web_demo_gradio.py:52-69]()

---

# Page: Web-based Demos

# Web-based Demos

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [basic_demo/cli_batch_request_demo.py](basic_demo/cli_batch_request_demo.py)
- [basic_demo/web_demo_gradio.py](basic_demo/web_demo_gradio.py)
- [basic_demo/web_demo_streamlit.py](basic_demo/web_demo_streamlit.py)
- [composite_demo/demo_chat.py](composite_demo/demo_chat.py)
- [composite_demo/demo_ci.py](composite_demo/demo_ci.py)
- [composite_demo/demo_tool.py](composite_demo/demo_tool.py)
- [composite_demo/main.py](composite_demo/main.py)
- [composite_demo/requirements.txt](composite_demo/requirements.txt)

</details>



This document covers the web-based demonstration interfaces that showcase ChatGLM3 capabilities through interactive browser applications. These demos provide user-friendly access to chat, tool integration, and code interpretation features. For command-line interfaces, see [CLI Tools](#5.2). For API integration examples, see [Integration Examples](#5.3).

## Overview

The ChatGLM3 repository includes multiple web-based demos built with different frameworks:

| Demo Type | Framework | File Path | Purpose |
|-----------|-----------|-----------|---------|
| Gradio Demo | Gradio | `basic_demo/web_demo_gradio.py` | Interactive chat interface with streaming |
| Composite Demo | Streamlit | `composite_demo/main.py` | Multi-mode interface (chat/tool/code) |
| Simple Streamlit | Streamlit | `basic_demo/web_demo_streamlit.py` | Basic chat demonstration |

## Gradio Web Demo

The Gradio demo provides a comprehensive chat interface with real-time streaming and parameter controls.

### Architecture

```mermaid
graph TB
    subgraph "gradio_demo[Gradio Demo Architecture]"
        load_model["load_model_and_tokenizer()"] --> model["ChatGLM3 Model"]
        load_model --> tokenizer["AutoTokenizer"]
        
        predict["predict()"] --> streamer["TextIteratorStreamer"]
        predict --> stop_criteria["StopOnTokens"]
        predict --> generate["model.generate()"]
        
        ui_components["UI Components"] --> chatbot["gr.Chatbot"]
        ui_components --> controls["Parameter Controls"]
        ui_components --> system_prompt["System Prompt"]
        
        parse_text["parse_text()"] --> html_format["HTML Formatting"]
        
        model --> predict
        tokenizer --> predict
        streamer --> ui_update["Real-time UI Updates"]
        parse_text --> ui_update
    end
```

**Sources:** [basic_demo/web_demo_gradio.py:1-183]()

### Key Components

#### Model Loading
The demo supports both standard and PEFT (Parameter Efficient Fine-Tuning) models:

```python
def load_model_and_tokenizer(model_dir, trust_remote_code=True):
    # Handles both regular and adapter models
    if (model_dir / 'adapter_config.json').exists():
        model = AutoPeftModelForCausalLM.from_pretrained(...)
    else:
        model = AutoModelForCausalLM.from_pretrained(...)
```

**Sources:** [basic_demo/web_demo_gradio.py:52-69]()

#### Streaming Generation
The `predict()` function implements streaming response generation with custom stopping criteria:

- Uses `TextIteratorStreamer` for real-time token delivery
- Implements `StopOnTokens` class for proper conversation termination
- Supports configurable generation parameters (temperature, top_p, max_length)

**Sources:** [basic_demo/web_demo_gradio.py:115-153](), [basic_demo/web_demo_gradio.py:75-81]()

#### Text Processing
The `parse_text()` function converts markdown to HTML for proper display formatting, handling code blocks and special characters.

**Sources:** [basic_demo/web_demo_gradio.py:84-113]()

## Composite Streamlit Demo

The composite demo provides a multi-mode interface supporting chat, tool integration, and code interpretation through a unified Streamlit application.

### Architecture Overview

```mermaid
graph TB
    subgraph "composite_demo[Composite Demo System]"
        main_py["main.py"] --> mode_selection["Mode Selection"]
        
        mode_selection --> chat_mode["Mode.CHAT"]
        mode_selection --> tool_mode["Mode.TOOL"] 
        mode_selection --> ci_mode["Mode.CI"]
        
        chat_mode --> demo_chat["demo_chat.main()"]
        tool_mode --> demo_tool["demo_tool.main()"]
        ci_mode --> demo_ci["demo_ci.main()"]
        
        shared_client["get_client()"] --> demo_chat
        shared_client --> demo_tool
        shared_client --> demo_ci
        
        conversation_sys["Conversation System"] --> demo_chat
        conversation_sys --> demo_tool
        conversation_sys --> demo_ci
        
        demo_tool --> tool_registry["Tool Registry"]
        demo_tool --> dispatch_tool["dispatch_tool()"]
        
        demo_ci --> code_kernel["CodeKernel"]
        demo_ci --> jupyter_client["jupyter_client"]
    end
```

**Sources:** [composite_demo/main.py:1-101]()

### Mode Implementation

#### Chat Mode (`demo_chat.py`)
Implements basic conversational interaction with system prompt support:

```python
def main(prompt_text, system_prompt, top_p, temperature, 
         repetition_penalty, max_new_tokens, retry=False):
    # Streams responses using client.generate_stream()
    # Handles conversation history and user interactions
```

**Sources:** [composite_demo/demo_chat.py:20-88]()

#### Tool Mode (`demo_tool.py`)
Enables function calling capabilities with manual and automatic tool execution:

- **Manual Mode**: Users define tools in YAML format and provide execution results
- **Automatic Mode**: Uses built-in tool registry with `dispatch_tool()` function
- Supports tool call parsing and result integration

**Sources:** [composite_demo/demo_tool.py:63-209]()

#### Code Interpreter Mode (`demo_ci.py`)
Provides Python code execution through Jupyter kernel integration:

```mermaid
graph LR
    subgraph "ci_architecture[Code Interpreter Architecture]"
        user_input["User Input"] --> llm_processing["LLM Processing"]
        llm_processing --> code_extraction["extract_code()"]
        code_extraction --> code_kernel["CodeKernel.execute()"]
        code_kernel --> jupyter_backend["Jupyter Backend"]
        jupyter_backend --> result_processing["Result Processing"]
        result_processing --> ui_display["UI Display"]
        
        code_kernel --> kernel_manager["KernelManager"]
        kernel_manager --> blocking_client["BlockingClient"]
    end
```

**Sources:** [composite_demo/demo_ci.py:24-345]()

### Shared Infrastructure

#### Client System
All modes use a unified client interface through `get_client()`:

```python
# Shared across all demo modes
client = get_client()

# Streaming generation pattern
for response in client.generate_stream(
    system=system_prompt,
    tools=tools,
    history=history,
    do_sample=True,
    max_new_tokens=max_new_tokens,
    temperature=temperature,
    top_p=top_p,
    stop_sequences=stop_sequences,
    repetition_penalty=repetition_penalty
):
```

**Sources:** [composite_demo/demo_chat.py:62-72](), [composite_demo/demo_tool.py:129-139](), [composite_demo/demo_ci.py:266-276]()

#### Conversation Management
The `Conversation` class and `Role` enum provide structured conversation handling:

- `Role.USER`, `Role.ASSISTANT`, `Role.TOOL`, `Role.OBSERVATION`, `Role.INTERPRETER`
- `append_conversation()` function for history management
- Text preprocessing and postprocessing utilities

**Sources:** [composite_demo/demo_chat.py:11-17](), [composite_demo/demo_tool.py:54-61](), [composite_demo/demo_ci.py:215-222]()

## Simple Streamlit Demo

A minimal Streamlit implementation for basic chat functionality without advanced features.

### Key Features

- Session state management for conversation history
- Sidebar parameter controls (max_length, top_p, temperature)
- Direct model interaction using `model.stream_chat()`
- Past key values caching for efficiency

**Sources:** [basic_demo/web_demo_streamlit.py:1-87]()

## Configuration and Parameters

### Common Parameters

| Parameter | Purpose | Default Range |
|-----------|---------|---------------|
| `top_p` | Nucleus sampling threshold | 0.0-1.0 |
| `temperature` | Sampling randomness | 0.0-1.5 |
| `max_new_tokens` | Maximum generation length | 5-32000 |
| `repetition_penalty` | Repetition avoidance | 0.0-2.0 |

### Environment Variables

- `MODEL_PATH`: Path to ChatGLM3 model (default: 'THUDM/chatglm3-6b')
- `TOKENIZER_PATH`: Path to tokenizer (default: same as MODEL_PATH)
- `IPYKERNEL`: Jupyter kernel name for code interpreter (default: 'chatglm3-demo')

**Sources:** [basic_demo/web_demo_gradio.py:43-45](), [basic_demo/web_demo_streamlit.py:18-19](), [composite_demo/demo_ci.py:17]()

## Deployment

### Dependencies

The composite demo requires additional packages specified in `requirements.txt`:

- `huggingface_hub>=0.19.4`
- `pillow>=10.1.0` 
- `pyyaml>=6.0.1`
- `ipykernel>=6.26.0`
- `jupyter_client>=8.6.0`

**Sources:** [composite_demo/requirements.txt:1-8]()

### Launch Commands

```bash
# Gradio Demo
python basic_demo/web_demo_gradio.py

# Simple Streamlit Demo  
streamlit run basic_demo/web_demo_streamlit.py

# Composite Demo
streamlit run composite_demo/main.py
```

**Sources:** [basic_demo/web_demo_gradio.py:183](), [basic_demo/web_demo_streamlit.py:6]()

---

# Page: Command Line Interfaces

# Command Line Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [basic_demo/cli_demo.py](basic_demo/cli_demo.py)
- [basic_demo/cli_demo_bad_word_ids.py](basic_demo/cli_demo_bad_word_ids.py)
- [composite_demo/client.py](composite_demo/client.py)

</details>



This section documents the command line interface tools provided by ChatGLM3 for terminal-based interaction and batch processing. These CLI tools provide direct access to the ChatGLM3 model capabilities without requiring web interfaces or API servers.

For web-based interactive demos, see [Web-based Demos](#5.1). For framework integration examples, see [Integration Examples and Framework Support](#5.3).

## Basic CLI Chat Interface

The primary CLI interface is implemented in `basic_demo/cli_demo.py`, which provides a simple terminal-based chat experience with the ChatGLM3 model.

### Core Components

The basic CLI demo consists of several key components that work together to provide conversational interaction:

```mermaid
graph TD
    subgraph "CLI Demo Architecture"
        INPUT["User Input Loop"]
        TOKENIZER["AutoTokenizer"]
        MODEL["AutoModel"]
        STREAM["stream_chat()"]
        HISTORY["Conversation History"]
        KV["past_key_values"]
    end
    
    subgraph "Model Loading"
        MODEL_PATH["MODEL_PATH env var"]
        TOKENIZER_PATH["TOKENIZER_PATH env var"]
        AUTO_LOAD["from_pretrained()"]
    end
    
    subgraph "Interaction Commands"
        CLEAR["clear command"]
        STOP["stop command"]
        QUERY["User query"]
    end
    
    INPUT --> QUERY
    INPUT --> CLEAR
    INPUT --> STOP
    
    MODEL_PATH --> AUTO_LOAD
    TOKENIZER_PATH --> AUTO_LOAD
    AUTO_LOAD --> TOKENIZER
    AUTO_LOAD --> MODEL
    
    QUERY --> STREAM
    TOKENIZER --> STREAM
    MODEL --> STREAM
    HISTORY --> STREAM
    KV --> STREAM
    
    STREAM --> HISTORY
    STREAM --> KV
    
    CLEAR --> HISTORY
    CLEAR --> KV
```

Sources: [basic_demo/cli_demo.py:1-58]()

### Model Initialization

The CLI demo initializes the model and tokenizer using environment variables for flexible configuration:

| Environment Variable | Default Value | Purpose |
|---------------------|---------------|---------|
| `MODEL_PATH` | `THUDM/chatglm3-6b` | Path to the ChatGLM3 model |
| `TOKENIZER_PATH` | Same as `MODEL_PATH` | Path to the tokenizer |

The initialization process loads the model with automatic device mapping and enables evaluation mode for inference [basic_demo/cli_demo.py:5-11]().

### Conversation Management

The CLI interface maintains conversation state through two key mechanisms:

- **Conversation History**: A list of query-response pairs stored as tuples [basic_demo/cli_demo.py:29]()
- **Key-Value Cache**: The `past_key_values` parameter that maintains model attention state for efficient continuation [basic_demo/cli_demo.py:29]()

### Interactive Commands

The CLI supports several built-in commands for conversation control:

```mermaid
graph LR
    subgraph "Command Processing"
        USER_INPUT["User Input"]
        COMMAND_CHECK["Command Detection"]
        STOP_CMD["stop"]
        CLEAR_CMD["clear"]
        QUERY_CMD["Regular Query"]
    end
    
    subgraph "Actions"
        EXIT["Program Exit"]
        RESET_HISTORY["Reset History & KV Cache"]
        CLEAR_SCREEN["Clear Terminal"]
        GENERATE_RESPONSE["Generate Model Response"]
    end
    
    USER_INPUT --> COMMAND_CHECK
    COMMAND_CHECK --> STOP_CMD
    COMMAND_CHECK --> CLEAR_CMD
    COMMAND_CHECK --> QUERY_CMD
    
    STOP_CMD --> EXIT
    CLEAR_CMD --> RESET_HISTORY
    CLEAR_CMD --> CLEAR_SCREEN
    QUERY_CMD --> GENERATE_RESPONSE
```

Sources: [basic_demo/cli_demo.py:32-53]()

## Advanced CLI Features

### Content Filtering Demo

The `cli_demo_bad_word_ids.py` demonstrates advanced content moderation capabilities through the `bad_words_ids` parameter:

```mermaid
graph TD
    subgraph "Content Filtering Pipeline"
        BAD_WORDS["bad_words list"]
        TOKENIZE["tokenizer.encode()"]
        BAD_WORD_IDS["bad_word_ids"]
        STREAM_CHAT["model.stream_chat()"]
        RESPONSE_CHECK["Response Validation"]
        OUTPUT["Filtered Output"]
    end
    
    subgraph "Error Handling"
        RUNTIME_ERROR["RuntimeError"]
        ERROR_MSG["Sensitive word error"]
    end
    
    BAD_WORDS --> TOKENIZE
    TOKENIZE --> BAD_WORD_IDS
    BAD_WORD_IDS --> STREAM_CHAT
    STREAM_CHAT --> RESPONSE_CHECK
    RESPONSE_CHECK --> OUTPUT
    
    STREAM_CHAT --> RUNTIME_ERROR
    RUNTIME_ERROR --> ERROR_MSG
    
    RESPONSE_CHECK --> ERROR_MSG
```

Sources: [basic_demo/cli_demo_bad_word_ids.py:33-83]()

The filtering mechanism operates at two levels:
- **Token-level filtering**: Using `bad_words_ids` parameter to prevent generation of specific token sequences [basic_demo/cli_demo_bad_word_ids.py:68]()
- **Response-level filtering**: Post-generation validation to catch any filtered content that bypassed token-level filtering [basic_demo/cli_demo_bad_word_ids.py:72-74]()

## CLI Client Components

### HFClient Integration

The `composite_demo/client.py` provides the `HFClient` class that can be utilized by CLI applications for advanced model interaction:

```mermaid
graph TD
    subgraph "HFClient Architecture"
        HFCLIENT["HFClient"]
        MODEL_LOADING["Model Loading"]
        PT_CHECKPOINT["P-Tuning Checkpoint"]
        GENERATE_STREAM["generate_stream()"]
        STREAM_CHAT_FUNC["stream_chat() function"]
    end
    
    subgraph "Configuration"
        MODEL_PATH_ENV["MODEL_PATH env var"]
        PT_PATH_ENV["PT_PATH env var"]
        PRE_SEQ_LEN_ENV["PRE_SEQ_LEN env var"]
        TOKENIZER_PATH_ENV["TOKENIZER_PATH env var"]
    end
    
    subgraph "Model Variants"
        BASE_MODEL["Base ChatGLM3 Model"]
        PTUNING_MODEL["P-Tuning Enhanced Model"]
        QUANTIZED_MODEL["Quantized Model (Optional)"]
    end
    
    MODEL_PATH_ENV --> HFCLIENT
    PT_PATH_ENV --> HFCLIENT
    PRE_SEQ_LEN_ENV --> HFCLIENT
    TOKENIZER_PATH_ENV --> HFCLIENT
    
    HFCLIENT --> MODEL_LOADING
    MODEL_LOADING --> BASE_MODEL
    MODEL_LOADING --> PTUNING_MODEL
    MODEL_LOADING --> QUANTIZED_MODEL
    
    PT_CHECKPOINT --> PTUNING_MODEL
    
    HFCLIENT --> GENERATE_STREAM
    GENERATE_STREAM --> STREAM_CHAT_FUNC
```

Sources: [composite_demo/client.py:125-154]()

### Streaming Response Handling

The CLI interfaces utilize streaming response generation for real-time interaction. The streaming mechanism provides several advantages:

| Feature | Implementation | Benefit |
|---------|----------------|---------|
| Real-time output | `stream_chat()` with incremental display | Immediate user feedback |
| Memory efficiency | Streaming tokens without full response buffering | Lower memory usage |
| Interruption support | `stop_stream` flag handling | User control over generation |

The streaming implementation uses the `InvalidScoreLogitsProcessor` to handle numerical instabilities in the generation process [composite_demo/client.py:54-59]().

## Usage Patterns

### Basic Chat Session

A typical CLI chat session follows this pattern:

1. **Initialization**: Model and tokenizer loading with environment-based configuration
2. **Interactive Loop**: Continuous user input processing with command detection
3. **Response Generation**: Streaming response with real-time display
4. **State Management**: Conversation history and attention cache maintenance

### Batch Processing Considerations

While the current CLI implementations focus on interactive chat, they can be adapted for batch processing by:

- Replacing the interactive input loop with file-based input
- Collecting responses without streaming display
- Implementing batch-optimized conversation management

### Integration with External Tools

The CLI interfaces can be extended to support tool integration using the patterns established in the `HFClient` class:

- **Tool Registry**: Integration with external function calling capabilities
- **System Prompts**: Dynamic system message configuration for different use cases
- **Parameter Tuning**: Runtime adjustment of generation parameters

Sources: [composite_demo/client.py:155-198]()

## Platform Compatibility

The CLI tools include cross-platform compatibility features:

| Platform | Command | Implementation |
|----------|---------|----------------|
| Windows | `cls` | Screen clearing via `os.system()` |
| Unix/Linux/macOS | `clear` | Screen clearing via `os.system()` |

The platform detection uses `platform.system()` to automatically select the appropriate command [basic_demo/cli_demo.py:13-14]().

---

# Page: Integration Examples and Framework Support

# Integration Examples and Framework Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Intel_device_demo/openvino_demo/README.md](Intel_device_demo/openvino_demo/README.md)
- [Intel_device_demo/openvino_demo/openvino_cli_demo.py](Intel_device_demo/openvino_demo/openvino_cli_demo.py)
- [langchain_demo/ChatGLM3.py](langchain_demo/ChatGLM3.py)
- [langchain_demo/main.py](langchain_demo/main.py)
- [openai_api_demo/langchain_openai_api.py](openai_api_demo/langchain_openai_api.py)
- [tools_using_demo/cli_demo_tool.py](tools_using_demo/cli_demo_tool.py)
- [tools_using_demo/tool_register.py](tools_using_demo/tool_register.py)

</details>



This document covers integration patterns and framework support for ChatGLM3, demonstrating how to integrate the model with popular AI frameworks and tools. The focus is on concrete implementation examples, adapter patterns, and framework-specific integration strategies.

For tool system implementation details, see [Tool Integration and Function Calling](#6.1). For deployment strategies, see [Deployment and Production](#7).

## LangChain Integration

ChatGLM3 provides comprehensive LangChain integration through custom adapter classes and agent frameworks. The integration supports both direct model access and OpenAI API compatibility.

### LangChain LLM Adapter

The `ChatGLM3` class in [langchain_demo/ChatGLM3.py:8-144]() implements a custom LangChain LLM that wraps the ChatGLM3 model:

```mermaid
graph TB
    subgraph "LangChain Framework"
        LLM["LLM Base Class"]
        AGENT["StructuredChatAgent"]
        EXECUTOR["AgentExecutor"]
        TOOLS["Tool Registry"]
    end
    
    subgraph "ChatGLM3 Adapter"
        CHATGLM3["ChatGLM3(LLM)"]
        LOAD["load_model()"]
        CALL["_call()"]
        TOOL_HIST["_tool_history()"]
        EXTRACT["_extract_tool()"]
    end
    
    subgraph "Model Layer"
        TOKENIZER["AutoTokenizer"]
        MODEL["AutoModel"]
        CHAT["model.chat()"]
    end
    
    LLM --> CHATGLM3
    AGENT --> EXECUTOR
    EXECUTOR --> CHATGLM3
    EXECUTOR --> TOOLS
    
    CHATGLM3 --> LOAD
    CHATGLM3 --> CALL
    CALL --> TOOL_HIST
    CALL --> EXTRACT
    
    LOAD --> TOKENIZER
    LOAD --> MODEL
    CALL --> CHAT
```

**LangChain Integration Architecture**

The adapter provides:
- **Model Loading**: [langchain_demo/ChatGLM3.py:25-35]() initializes tokenizer and model
- **LLM Interface**: [langchain_demo/ChatGLM3.py:127-143]() implements `_call()` method
- **Tool History Processing**: [langchain_demo/ChatGLM3.py:37-79]() parses LangChain tool prompts
- **Tool Extraction**: [langchain_demo/ChatGLM3.py:89-125]() formats tool calls for LangChain

**Sources:** langchain_demo/ChatGLM3.py

### Agent Workflows

The [langchain_demo/main.py:65-110]() demonstrates multiple agent patterns:

| Agent Type | Tools | Use Case | Example |
|------------|-------|----------|---------|
| Single Parameter | Calculator | Arithmetic operations | `34 * 34` |
| With History | Weather | Context-aware queries | Temperature comparisons |
| Multiple Parameters | DistanceConverter | Complex tool calls | Distance conversions |
| Built-in Tools | Arxiv | LangChain tool ecosystem | Paper searches |

```mermaid
graph LR
    subgraph "Agent Execution Flow"
        INPUT["User Input"]
        AGENT["create_structured_chat_agent()"]
        EXECUTOR["AgentExecutor"]
        TOOLS_REG["Tool Registry"]
        RESPONSE["Response"]
    end
    
    subgraph "Tool Examples"
        CALC["Calculator()"]
        WEATHER["Weather()"]
        DISTANCE["DistanceConverter()"]
        ARXIV["load_tools(['arxiv'])"]
    end
    
    INPUT --> AGENT
    AGENT --> EXECUTOR
    EXECUTOR --> TOOLS_REG
    TOOLS_REG --> CALC
    TOOLS_REG --> WEATHER
    TOOLS_REG --> DISTANCE
    TOOLS_REG --> ARXIV
    EXECUTOR --> RESPONSE
```

**Agent Workflow Components**

**Sources:** langchain_demo/main.py, langchain_demo/tools/

### OpenAI API Integration with LangChain

The [openai_api_demo/langchain_openai_api.py:12-45]() shows integration through the OpenAI-compatible API:

```mermaid
graph TB
    subgraph "LangChain Client"
        MESSAGES["SystemMessage/HumanMessage"]
        CHATGLM3_CLIENT["ChatGLM3(langchain_community)"]
        INVOKE["llm.invoke()"]
    end
    
    subgraph "API Layer"
        ENDPOINT["http://127.0.0.1:8000/v1/chat/completions"]
        API_SERVER["api_server.py"]
    end
    
    subgraph "Model Backend"
        GLM3_MODEL["ChatGLM3-6B Model"]
    end
    
    MESSAGES --> CHATGLM3_CLIENT
    CHATGLM3_CLIENT --> INVOKE
    INVOKE --> ENDPOINT
    ENDPOINT --> API_SERVER
    API_SERVER --> GLM3_MODEL
```

**OpenAI API LangChain Integration**

Key configuration parameters:
- **Endpoint URL**: [openai_api_demo/langchain_openai_api.py:17]() points to local API server
- **Message Handling**: [openai_api_demo/langchain_openai_api.py:29-41]() manages conversation state
- **Streaming Support**: Not available in this integration pattern

**Sources:** openai_api_demo/langchain_openai_api.py

## Intel OpenVINO Integration

ChatGLM3 supports Intel OpenVINO for hardware-optimized inference on Intel devices.

### OpenVINO Model Conversion

The OpenVINO integration provides model conversion and optimized inference:

```mermaid
graph TB
    subgraph "Conversion Pipeline"
        HF_MODEL["Hugging Face Model<br/>THUDM/chatglm3-6b"]
        CONVERT["convert.py"]
        OV_IR["OpenVINO IR Model"]
        QUANTIZE["quantize.py"]
        QUANTIZED["Quantized Model<br/>(int4/int8)"]
    end
    
    subgraph "Inference Pipeline"
        OV_MODEL["OVModelForCausalLM"]
        TOKENIZER["AutoTokenizer"]
        CLI_DEMO["openvino_cli_demo.py"]
        STREAMER["TextIteratorStreamer"]
    end
    
    HF_MODEL --> CONVERT
    CONVERT --> OV_IR
    OV_IR --> QUANTIZE
    QUANTIZE --> QUANTIZED
    
    OV_IR --> OV_MODEL
    QUANTIZED --> OV_MODEL
    TOKENIZER --> CLI_DEMO
    OV_MODEL --> CLI_DEMO
    CLI_DEMO --> STREAMER
```

**OpenVINO Integration Pipeline**

### OpenVINO CLI Implementation

The [Intel_device_demo/openvino_demo/openvino_cli_demo.py:55-156]() demonstrates optimized inference:

Key components:
- **Model Loading**: [Intel_device_demo/openvino_demo/openvino_cli_demo.py:88-94]() using `OVModelForCausalLM`
- **Streaming Generation**: [Intel_device_demo/openvino_demo/openvino_cli_demo.py:96-98]() with `TextIteratorStreamer`
- **History Management**: [Intel_device_demo/openvino_demo/openvino_cli_demo.py:102-118]() converts conversation format
- **Hardware Configuration**: [Intel_device_demo/openvino_demo/openvino_cli_demo.py:81-82]() optimizes for latency

**Sources:** Intel_device_demo/openvino_demo/openvino_cli_demo.py, Intel_device_demo/openvino_demo/README.md

## Framework Integration Patterns

### Tool Registration Framework

The tool registration system enables framework-agnostic tool integration:

```mermaid
graph TB
    subgraph "Tool Registration System"
        REGISTER["@register_tool decorator"]
        HOOKS["_TOOL_HOOKS dict"]
        DESCRIPTIONS["_TOOL_DESCRIPTIONS dict"]
        DISPATCH["dispatch_tool()"]
    end
    
    subgraph "Tool Definition"
        FUNC["Tool Function"]
        ANNOTATIONS["Type Annotations"]
        DOCSTRING["Function Docstring"]
        PARAMS["Tool Parameters"]
    end
    
    subgraph "Tool Execution"
        TOOL_NAME["tool_name: str"]
        TOOL_PARAMS["tool_params: dict"]
        RESULT["Tool Result"]
    end
    
    FUNC --> REGISTER
    ANNOTATIONS --> REGISTER
    DOCSTRING --> REGISTER
    REGISTER --> HOOKS
    REGISTER --> DESCRIPTIONS
    REGISTER --> PARAMS
    
    TOOL_NAME --> DISPATCH
    TOOL_PARAMS --> DISPATCH
    HOOKS --> DISPATCH
    DISPATCH --> RESULT
```

**Tool Registration Architecture**

### Custom Tool Implementation

Example tool implementation pattern from [tools_using_demo/tool_register.py:70-86]():

```python
@register_tool
def random_number_generator(
    seed: Annotated[int, 'The random seed used by the generator', True],
    range: Annotated[tuple[int, int], 'The range of the generated numbers', True],
) -> int:
    """Generates a random number x, s.t. range[0] <= x < range[1]"""
```

Key requirements:
- **Type Annotations**: [tools_using_demo/tool_register.py:24-25]() requires `typing.Annotated`
- **Parameter Metadata**: [tools_using_demo/tool_register.py:27]() includes description and required flag
- **Documentation**: [tools_using_demo/tool_register.py:17]() extracts function docstring

**Sources:** tools_using_demo/tool_register.py

### Model Integration Patterns

Common integration patterns across frameworks:

| Pattern | Implementation | Use Case | Example |
|---------|----------------|----------|---------|
| Direct Model Access | `AutoModel.from_pretrained()` | Custom applications | [tools_using_demo/cli_demo_tool.py:14]() |
| API Wrapper | FastAPI + OpenAI compatibility | Framework integration | [openai_api_demo/langchain_openai_api.py:17]() |
| Custom LLM Class | Framework-specific adapter | LangChain agents | [langchain_demo/ChatGLM3.py:8]() |
| Hardware Optimization | OpenVINO + Optimum Intel | Performance optimization | [Intel_device_demo/openvino_demo/openvino_cli_demo.py:88]() |

```mermaid
graph LR
    subgraph "Integration Strategies"
        DIRECT["Direct Integration"]
        API["API Integration"]
        ADAPTER["Adapter Pattern"]
        OPTIMIZED["Hardware Optimized"]
    end
    
    subgraph "Framework Examples"
        CUSTOM["Custom Applications"]
        LANGCHAIN["LangChain Agents"]
        OPENAI["OpenAI Compatible"]
        INTEL["Intel Hardware"]
    end
    
    DIRECT --> CUSTOM
    API --> OPENAI
    ADAPTER --> LANGCHAIN
    OPTIMIZED --> INTEL
```

**Framework Integration Strategies**

Each pattern provides different trade-offs between performance, compatibility, and ease of integration, allowing developers to choose the appropriate approach based on their specific requirements and constraints.

**Sources:** tools_using_demo/cli_demo_tool.py, openai_api_demo/langchain_openai_api.py, langchain_demo/ChatGLM3.py, Intel_device_demo/openvino_demo/openvino_cli_demo.py

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Intel_device_demo/openvino_demo/README.md](Intel_device_demo/openvino_demo/README.md)
- [Intel_device_demo/openvino_demo/openvino_cli_demo.py](Intel_device_demo/openvino_demo/openvino_cli_demo.py)
- [composite_demo/demo_chat.py](composite_demo/demo_chat.py)
- [composite_demo/demo_ci.py](composite_demo/demo_ci.py)
- [composite_demo/demo_tool.py](composite_demo/demo_tool.py)
- [composite_demo/main.py](composite_demo/main.py)
- [composite_demo/requirements.txt](composite_demo/requirements.txt)
- [openai_api_demo/langchain_openai_api.py](openai_api_demo/langchain_openai_api.py)
- [tools_using_demo/cli_demo_tool.py](tools_using_demo/cli_demo_tool.py)
- [tools_using_demo/tool_register.py](tools_using_demo/tool_register.py)

</details>



This document covers the advanced capabilities of ChatGLM3 beyond basic chat interactions, including tool integration, code interpretation, hardware optimization, and specialized interaction modes. These features enable ChatGLM3 to function as more than a conversational AI by providing external function calling, code execution, and performance optimization capabilities.

For basic chat functionality and API usage, see [Core Architecture](#2) and [API Server and Client Systems](#3). For deployment considerations, see [Deployment and Production](#7).

## Multi-Modal Interaction Architecture

ChatGLM3 supports three distinct interaction modes through a unified architecture, each enabling different advanced capabilities:

**Composite Demo Multi-Mode Architecture**
```mermaid
graph TB
    subgraph "Streamlit Interface"
        UI[composite_demo/main.py]
        CHAT_TAB["💬 Chat Tab"]
        TOOL_TAB["🛠️ Tool Tab"] 
        CI_TAB["🧑‍💻 Code Interpreter Tab"]
    end
    
    subgraph "Mode Handlers"
        CHAT_HANDLER[demo_chat.py]
        TOOL_HANDLER[demo_tool.py]
        CI_HANDLER[demo_ci.py]
    end
    
    subgraph "Core Systems"
        CLIENT[client.get_client]
        CONVERSATION[conversation.Conversation]
        TOOL_REGISTRY[tool_registry.dispatch_tool]
        CODE_KERNEL[CodeKernel]
    end
    
    subgraph "External Systems"
        JUPYTER[jupyter_client.KernelManager]
        TOOLS_API["External APIs & Functions"]
        MODEL["ChatGLM3-6B Model"]
    end
    
    UI --> CHAT_TAB
    UI --> TOOL_TAB
    UI --> CI_TAB
    
    CHAT_TAB --> CHAT_HANDLER
    TOOL_TAB --> TOOL_HANDLER
    CI_TAB --> CI_HANDLER
    
    CHAT_HANDLER --> CLIENT
    TOOL_HANDLER --> CLIENT
    CI_HANDLER --> CLIENT
    
    CHAT_HANDLER --> CONVERSATION
    TOOL_HANDLER --> CONVERSATION
    CI_HANDLER --> CONVERSATION
    
    TOOL_HANDLER --> TOOL_REGISTRY
    CI_HANDLER --> CODE_KERNEL
    
    TOOL_REGISTRY --> TOOLS_API
    CODE_KERNEL --> JUPYTER
    
    CLIENT --> MODEL
```

Sources: [composite_demo/main.py:26-28](), [composite_demo/main.py:70-98](), [composite_demo/demo_chat.py:1-88](), [composite_demo/demo_tool.py:1-209](), [composite_demo/demo_ci.py:1-345]()

## Tool Integration System

The tool integration system enables ChatGLM3 to call external functions during conversations. The system uses a registration pattern with automatic schema generation:

**Tool Registration and Execution Flow**
```mermaid
graph TB
    subgraph "Tool Definition"
        REGISTER["@register_tool decorator"]
        FUNC_DEF["Tool Function Definition"]
        TYPE_HINTS["Annotated Type Hints"]
    end
    
    subgraph "Tool Registry"
        TOOL_HOOKS["_TOOL_HOOKS dict"]
        TOOL_DESCRIPTIONS["_TOOL_DESCRIPTIONS dict"]
        GET_TOOLS["get_tools()"]
        DISPATCH["dispatch_tool()"]
    end
    
    subgraph "Model Interaction"
        SYSTEM_MSG["System Message with Tools"]
        MODEL_OUTPUT["Model Function Call"]
        EXTRACT_CODE["extract_code()"]
        EVAL_ARGS["eval() Tool Arguments"]
    end
    
    subgraph "Execution"
        TOOL_CALL["Tool Function Execution"]
        OBSERVATION["Observation Result"]
        CONTINUE["Continue Generation"]
    end
    
    REGISTER --> FUNC_DEF
    FUNC_DEF --> TYPE_HINTS
    TYPE_HINTS --> TOOL_HOOKS
    TYPE_HINTS --> TOOL_DESCRIPTIONS
    
    GET_TOOLS --> SYSTEM_MSG
    SYSTEM_MSG --> MODEL_OUTPUT
    MODEL_OUTPUT --> EXTRACT_CODE
    EXTRACT_CODE --> EVAL_ARGS
    EVAL_ARGS --> DISPATCH
    DISPATCH --> TOOL_CALL
    TOOL_CALL --> OBSERVATION
    OBSERVATION --> CONTINUE
```

Sources: [tools_using_demo/tool_register.py:15-51](), [tools_using_demo/tool_register.py:53-66](), [composite_demo/demo_tool.py:46-51](), [composite_demo/demo_tool.py:172-197]()

### Tool Registration Pattern

Tools are registered using the `@register_tool` decorator which automatically generates OpenAI-compatible function schemas:

| Component | Purpose | Code Reference |
|-----------|---------|----------------|
| `register_tool()` | Decorator for tool registration | [tools_using_demo/tool_register.py:15-51]() |
| `_TOOL_HOOKS` | Runtime function mapping | [tools_using_demo/tool_register.py:11]() |
| `_TOOL_DESCRIPTIONS` | Tool schema definitions | [tools_using_demo/tool_register.py:12]() |
| `dispatch_tool()` | Execute registered tools | [tools_using_demo/tool_register.py:53-61]() |

Example tools in the system include `random_number_generator` [tools_using_demo/tool_register.py:70-86]() and `get_weather` [tools_using_demo/tool_register.py:89-113]().

### Tool Execution Workflow

The tool execution follows a multi-step conversation pattern managed by special tokens:

1. **`<|assistant|>`** - Model begins tool call generation
2. **`<|observation|>`** - Triggers tool execution
3. **Result processing** - Tool output becomes conversation context
4. **Continue generation** - Model processes tool results

Sources: [composite_demo/demo_tool.py:143-197](), [tools_using_demo/cli_demo_tool.py:29-100]()

## Code Interpretation System

The code interpretation mode enables ChatGLM3 to execute Python code through a Jupyter kernel interface, providing capabilities similar to a code assistant:

**Code Interpretation Execution Pipeline**
```mermaid
graph TB
    subgraph "Code Generation"
        USER_INPUT["User Code Request"]
        MODEL_GEN["Model Code Generation"]
        EXTRACT["extract_code() from markdown"]
    end
    
    subgraph "Jupyter Integration"
        CODE_KERNEL["CodeKernel class"]
        KERNEL_MGR["jupyter_client.KernelManager"]
        BLOCKING_CLIENT["blocking_client()"]
        IPYKERNEL["IPYKERNEL environment"]
    end
    
    subgraph "Execution"
        EXECUTE["kernel.execute(code)"]
        SHELL_MSG["get_shell_msg()"]
        IOPUB_MSG["get_iopub_msg()"]
        RESULT_PROC["Result Processing"]
    end
    
    subgraph "Output Handling"
        TEXT_OUTPUT["Text Output"]
        IMAGE_OUTPUT["Image Output (base64)"]
        ERROR_OUTPUT["Error Traceback"]
        CLEAN_ANSI["clean_ansi_codes()"]
    end
    
    USER_INPUT --> MODEL_GEN
    MODEL_GEN --> EXTRACT
    EXTRACT --> CODE_KERNEL
    
    CODE_KERNEL --> KERNEL_MGR
    KERNEL_MGR --> BLOCKING_CLIENT
    BLOCKING_CLIENT --> IPYKERNEL
    
    CODE_KERNEL --> EXECUTE
    EXECUTE --> SHELL_MSG
    EXECUTE --> IOPUB_MSG
    SHELL_MSG --> RESULT_PROC
    IOPUB_MSG --> RESULT_PROC
    
    RESULT_PROC --> TEXT_OUTPUT
    RESULT_PROC --> IMAGE_OUTPUT
    RESULT_PROC --> ERROR_OUTPUT
    ERROR_OUTPUT --> CLEAN_ANSI
```

Sources: [composite_demo/demo_ci.py:24-155](), [composite_demo/demo_ci.py:166-199](), [composite_demo/demo_ci.py:208-211]()

### Jupyter Kernel Management

The `CodeKernel` class manages a persistent Jupyter kernel for code execution:

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `__init__()` | Initialize kernel manager | [composite_demo/demo_ci.py:25-69]() |
| `execute()` | Execute code synchronously | [composite_demo/demo_ci.py:71-89]() |
| `get_error_msg()` | Extract error information | [composite_demo/demo_ci.py:110-122]() |
| `shutdown()` | Clean kernel shutdown | [composite_demo/demo_ci.py:134-140]() |

The kernel supports multiple output types including text, images (via base64 encoding), and error tracebacks.

Sources: [composite_demo/demo_ci.py:24-155](), [composite_demo/demo_ci.py:156-163]()

## Hardware Optimization Features

ChatGLM3 includes optimization capabilities for Intel hardware through OpenVINO integration:

**OpenVINO Optimization Pipeline**
```mermaid
graph TB
    subgraph "Model Conversion"
        HF_MODEL["Hugging Face Model"]
        CONVERT_PY["convert.py script"]
        OV_IR["OpenVINO IR Model"]
    end
    
    subgraph "Quantization"
        QUANTIZE_PY["quantize.py script"]
        INT4_MODEL["INT4 Quantized Model"]
        INT8_MODEL["INT8 Quantized Model"]
    end
    
    subgraph "Runtime Optimization"
        OV_CONFIG["ov_config settings"]
        PERFORMANCE_HINT["PERFORMANCE_HINT: LATENCY"]
        NUM_STREAMS["NUM_STREAMS: 1"]
        CACHE_DIR["CACHE_DIR optimization"]
    end
    
    subgraph "Inference"
        OV_MODEL["OVModelForCausalLM"]
        OPTIMUM_INTEL["optimum.intel.openvino"]
        DEVICE_TARGET["CPU/GPU/Intel devices"]
    end
    
    HF_MODEL --> CONVERT_PY
    CONVERT_PY --> OV_IR
    OV_IR --> QUANTIZE_PY
    QUANTIZE_PY --> INT4_MODEL
    QUANTIZE_PY --> INT8_MODEL
    
    OV_CONFIG --> PERFORMANCE_HINT
    OV_CONFIG --> NUM_STREAMS
    OV_CONFIG --> CACHE_DIR
    
    INT4_MODEL --> OV_MODEL
    INT8_MODEL --> OV_MODEL
    OV_MODEL --> OPTIMUM_INTEL
    OPTIMUM_INTEL --> DEVICE_TARGET
```

Sources: [Intel_device_demo/openvino_demo/README.md:30-47](), [Intel_device_demo/openvino_demo/README.md:55-66](), [Intel_device_demo/openvino_demo/openvino_cli_demo.py:81-94]()

### OpenVINO Integration Features

| Feature | Purpose | Configuration |
|---------|---------|---------------|
| Model Conversion | HF to OpenVINO IR format | `convert.py --model_id --output` |
| Quantization | INT4/INT8 precision reduction | `quantize.py --precision int4` |
| Performance Tuning | Latency optimization | `PERFORMANCE_HINT: "LATENCY"` |
| Device Support | Intel CPU/GPU acceleration | `--device CPU/GPU` |

The OpenVINO integration provides significant performance improvements on Intel hardware while maintaining model quality.

Sources: [Intel_device_demo/openvino_demo/README.md:34-53](), [Intel_device_demo/openvino_demo/openvino_cli_demo.py:81-98]()

## LangChain Integration

ChatGLM3 provides LangChain compatibility through the `ChatGLM3` class, enabling integration with agent frameworks:

```python
# LangChain integration pattern
llm = ChatGLM3(
    endpoint_url="http://127.0.0.1:8000/v1/chat/completions",
    max_tokens=4096,
    prefix_messages=messages,
    top_p=0.9
)
```

This enables ChatGLM3 to participate in complex agent workflows and multi-step reasoning tasks through the LangChain ecosystem.

Sources: [openai_api_demo/langchain_openai_api.py:16-25](), [openai_api_demo/langchain_openai_api.py:28-41]()

## Specialized Interaction Patterns

### Conversation Role Management

The advanced features utilize a structured conversation format with specialized roles:

| Role | Token | Purpose |
|------|-------|---------|
| `Role.USER` | `<|user|>` | User input messages |
| `Role.ASSISTANT` | `<|assistant|>` | Model responses |
| `Role.TOOL` | Tool call content | Tool invocation requests |
| `Role.OBSERVATION` | `<|observation|>` | Tool execution results |
| `Role.INTERPRETER` | Code content | Code execution requests |

### Streaming Response Handling

All advanced features support streaming responses through the `client.generate_stream()` interface, enabling real-time interaction with tool calls and code execution.

Sources: [composite_demo/conversation.py](), [composite_demo/demo_tool.py:129-202](), [composite_demo/demo_ci.py:266-336]()

---

# Page: Tool Integration and Function Calling

# Tool Integration and Function Calling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Intel_device_demo/openvino_demo/README.md](Intel_device_demo/openvino_demo/README.md)
- [Intel_device_demo/openvino_demo/openvino_cli_demo.py](Intel_device_demo/openvino_demo/openvino_cli_demo.py)
- [langchain_demo/tools/Calculator.py](langchain_demo/tools/Calculator.py)
- [openai_api_demo/langchain_openai_api.py](openai_api_demo/langchain_openai_api.py)
- [tools_using_demo/cli_demo_tool.py](tools_using_demo/cli_demo_tool.py)
- [tools_using_demo/tool_register.py](tools_using_demo/tool_register.py)

</details>



This document covers ChatGLM3's tool integration and function calling capabilities, which enable the model to interact with external functions and services during conversations. The system provides both direct tool registration mechanisms and integration with frameworks like LangChain.

For general chat functionality without tools, see [Core Architecture](#2). For code interpretation capabilities, see [Code Interpretation and Execution](#6.2).

## Overview

ChatGLM3 supports function calling through two primary approaches:

1. **Direct Tool Registration** - Native tool registration system using decorators and type annotations
2. **Framework Integration** - Integration with external frameworks like LangChain for agent workflows

The tool system allows the model to:
- Register external functions as callable tools
- Parse tool calls from model responses
- Execute tools with proper parameter validation
- Return tool results back to the model for continued conversation

## Tool Registration System

### Tool Registration Architecture

```mermaid
graph TB
    subgraph "Tool Definition Layer"
        FUNC["Python Function"]
        DECORATOR["@register_tool decorator"]
        ANNOTATIONS["Type Annotations"]
    end
    
    subgraph "Registration System"
        REGISTER["register_tool()"]
        HOOKS["_TOOL_HOOKS dict"]
        DESCRIPTIONS["_TOOL_DESCRIPTIONS dict"]
    end
    
    subgraph "Runtime System"
        DISPATCH["dispatch_tool()"]
        GET_TOOLS["get_tools()"]
        EXECUTION["Tool Execution"]
    end
    
    FUNC --> DECORATOR
    ANNOTATIONS --> DECORATOR
    DECORATOR --> REGISTER
    REGISTER --> HOOKS
    REGISTER --> DESCRIPTIONS
    
    HOOKS --> DISPATCH
    DESCRIPTIONS --> GET_TOOLS
    DISPATCH --> EXECUTION
```

**Sources:** [tools_using_demo/tool_register.py:15-50](), [tools_using_demo/tool_register.py:53-61](), [tools_using_demo/tool_register.py:64-65]()

The tool registration system uses a decorator pattern to automatically register functions as tools. When a function is decorated with `@register_tool`, the system:

1. Extracts the function name and docstring as tool metadata
2. Parses type annotations to build parameter schemas
3. Stores the function reference in `_TOOL_HOOKS`
4. Stores the tool definition in `_TOOL_DESCRIPTIONS`

### Tool Definition Requirements

Tools must follow specific conventions for proper registration:

| Requirement | Description | Example |
|------------|-------------|---------|
| **Type Annotations** | All parameters must have `typing.Annotated` types | `seed: Annotated[int, 'Description', True]` |
| **Docstring** | Function must have descriptive docstring | `"""Generates a random number..."""` |
| **Parameter Metadata** | Each parameter needs description and required flag | `Annotated[type, 'description', required_bool]` |

**Sources:** [tools_using_demo/tool_register.py:17-49]()

### Example Tool Implementation

```python
@register_tool
def get_weather(
    city_name: Annotated[str, 'The name of the city to be queried', True],
) -> str:
    """
    Get the current weather for `city_name`
    """
    # Implementation details...
```

**Sources:** [tools_using_demo/tool_register.py:89-113]()

## Tool Execution Flow

### Tool Dispatch Architecture

```mermaid
graph LR
    subgraph "Model Response"
        TOOL_CALL["Tool Call Request"]
        TOOL_NAME["tool_name"]
        TOOL_PARAMS["tool_params dict"]
    end
    
    subgraph "Dispatch System"
        DISPATCHER["dispatch_tool()"]
        VALIDATION["Parameter Validation"]
        LOOKUP["_TOOL_HOOKS lookup"]
    end
    
    subgraph "Execution"
        FUNC_CALL["Function Call"]
        EXCEPTION["Exception Handling"]
        RESULT["String Result"]
    end
    
    TOOL_CALL --> TOOL_NAME
    TOOL_CALL --> TOOL_PARAMS
    TOOL_NAME --> DISPATCHER
    TOOL_PARAMS --> DISPATCHER
    
    DISPATCHER --> VALIDATION
    DISPATCHER --> LOOKUP
    LOOKUP --> FUNC_CALL
    FUNC_CALL --> EXCEPTION
    EXCEPTION --> RESULT
```

**Sources:** [tools_using_demo/tool_register.py:53-61]()

The `dispatch_tool()` function handles tool execution with built-in error handling. If a tool is not found or raises an exception, the system returns an error message rather than crashing.

## Integration Patterns

### CLI Tool Integration

The CLI demo shows direct integration with the model's chat interface:

```mermaid
graph TB
    subgraph "CLI Demo Structure"
        TOOLS_LIST["tools list definition"]
        SYSTEM_ITEM["system_item with tools"]
        MODEL_CHAT["model.chat()"]
    end
    
    subgraph "Tool Definitions"
        TRACK["track tool"]
        TTS["text-to-speech tool"]
        RESIZER["image_resizer tool"]
        FOODIMG["foodimg tool"]
    end
    
    subgraph "Execution Flow"
        USER_INPUT["User Input"]
        RESPONSE["Model Response"]
        ROLE_CHECK["Response Type Check"]
        OBSERVATION["Observation Role"]
    end
    
    TOOLS_LIST --> TRACK
    TOOLS_LIST --> TTS
    TOOLS_LIST --> RESIZER
    TOOLS_LIST --> FOODIMG
    
    TOOLS_LIST --> SYSTEM_ITEM
    SYSTEM_ITEM --> MODEL_CHAT
    
    USER_INPUT --> MODEL_CHAT
    MODEL_CHAT --> RESPONSE
    RESPONSE --> ROLE_CHECK
    ROLE_CHECK --> OBSERVATION
```

**Sources:** [tools_using_demo/cli_demo_tool.py:29-95](), [tools_using_demo/cli_demo_tool.py:96-100](), [tools_using_demo/cli_demo_tool.py:119-125]()

### LangChain Integration

#### LangChain Tool Architecture

```mermaid
graph TB
    subgraph "LangChain Framework"
        BASE_TOOL["BaseTool class"]
        TOOL_INPUT["BaseModel input schema"]
        CALCULATOR["Calculator tool"]
    end
    
    subgraph "ChatGLM3 Integration"
        LANGCHAIN_CLIENT["ChatGLM3 LangChain client"]
        API_ENDPOINT["http://127.0.0.1:8000/v1/chat/completions"]
        LLM_INVOKE["llm.invoke()"]
    end
    
    subgraph "Tool Implementation"
        VALIDATION["parameter_validation()"]
        RUN_METHOD["_run() method"]
        EVAL_CALC["eval() calculation"]
    end
    
    BASE_TOOL --> CALCULATOR
    TOOL_INPUT --> CALCULATOR
    CALCULATOR --> VALIDATION
    CALCULATOR --> RUN_METHOD
    RUN_METHOD --> EVAL_CALC
    
    LANGCHAIN_CLIENT --> API_ENDPOINT
    LANGCHAIN_CLIENT --> LLM_INVOKE
```

**Sources:** [langchain_demo/tools/Calculator.py:12-15](), [langchain_demo/tools/Calculator.py:34-54](), [openai_api_demo/langchain_openai_api.py:16-25]()

The LangChain integration provides a structured approach to tool definition using Pydantic models for parameter validation and the `BaseTool` abstract class for implementation.

### API Server Tool Support

The API server supports tool integration through the OpenAI-compatible endpoint:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| **ChatGLM3 Client** | LangChain integration | Uses `endpoint_url` for API calls |
| **Tool Registration** | Function definitions | Passed as `prefix_messages` or system context |
| **Response Handling** | Tool call parsing | Extracts tool calls from model responses |

**Sources:** [openai_api_demo/langchain_openai_api.py:17-24]()

## Built-in Tool Examples

### Weather Tool

The weather tool demonstrates external API integration:

```python
@register_tool
def get_weather(
    city_name: Annotated[str, 'The name of the city to be queried', True],
) -> str:
    """Get the current weather for `city_name`"""
    resp = requests.get(f"https://wttr.in/{city_name}?format=j1")
    # Process and return weather data
```

**Sources:** [tools_using_demo/tool_register.py:89-113]()

### Random Number Generator

The random number generator shows parameter validation and type checking:

```python
@register_tool
def random_number_generator(
    seed: Annotated[int, 'The random seed used by the generator', True],
    range: Annotated[tuple[int, int], 'The range of the generated numbers', True],
) -> int:
    """Generates a random number x, s.t. range[0] <= x < range[1]"""
    return random.Random(seed).randint(*range)
```

**Sources:** [tools_using_demo/tool_register.py:70-86]()

### Calculator Tool (LangChain)

The calculator demonstrates mathematical computation with security validation:

```python
class Calculator(BaseTool):
    name = "Calculator"
    description = "Useful for when you need to calculate math problems"
    
    def _run(self, calculation: str) -> str:
        # Replace operators and add math module prefixes
        calculation = calculation.replace("^", "**")
        if "sqrt" in calculation and "math" not in calculation:
            calculation = calculation.replace("sqrt", "math.sqrt")
        return eval(calculation)
```

**Sources:** [langchain_demo/tools/Calculator.py:12-54]()

## Error Handling and Security

### Tool Execution Safety

The tool system includes several safety mechanisms:

| Safety Feature | Implementation | Purpose |
|----------------|----------------|---------|
| **Exception Handling** | `try/except` in `dispatch_tool()` | Prevents tool errors from crashing the system |
| **Type Validation** | Parameter type checking in registration | Ensures correct parameter types |
| **Parameter Validation** | Custom validation in LangChain tools | Security filtering for dangerous inputs |

**Sources:** [tools_using_demo/tool_register.py:57-61](), [langchain_demo/tools/Calculator.py:20-33]()

### Error Response Format

When tools fail, the system returns descriptive error messages:

- **Tool Not Found**: `"Tool `{tool_name}` not found. Please use a provided tool."`
- **Execution Error**: Full traceback formatted as string
- **Type Error**: Raised during registration for invalid annotations

**Sources:** [tools_using_demo/tool_register.py:54-61]()

## Usage Patterns

### Direct Model Integration

For direct model usage with tools:

1. Define tools using `@register_tool` decorator
2. Get tool descriptions with `get_tools()`
3. Include tools in system message
4. Parse tool calls from model responses
5. Execute tools with `dispatch_tool()`

### API Integration

For API-based tool usage:

1. Start API server with tool support
2. Use LangChain `ChatGLM3` client
3. Define tools as LangChain `BaseTool` subclasses
4. Let LangChain handle tool orchestration

### Framework Integration

For custom framework integration:

1. Implement tool registry interface
2. Handle tool call parsing from model responses
3. Provide tool execution with error handling
4. Return results in expected format

**Sources:** [tools_using_demo/tool_register.py](), [tools_using_demo/cli_demo_tool.py](), [openai_api_demo/langchain_openai_api.py](), [langchain_demo/tools/Calculator.py]()

---

# Page: Code Interpretation and Execution

# Code Interpretation and Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PROMPT_en.md](PROMPT_en.md)
- [composite_demo/README_en.md](composite_demo/README_en.md)
- [composite_demo/demo_chat.py](composite_demo/demo_chat.py)
- [composite_demo/demo_ci.py](composite_demo/demo_ci.py)
- [composite_demo/demo_tool.py](composite_demo/demo_tool.py)
- [composite_demo/main.py](composite_demo/main.py)
- [composite_demo/requirements.txt](composite_demo/requirements.txt)

</details>



This document covers ChatGLM3's code interpretation and execution capabilities, which enable the model to write, execute, and analyze Python code in a Jupyter environment. The system allows ChatGLM3 to perform complex computational tasks, generate visualizations, and provide interactive programming assistance.

For information about tool integration and function calling, see [Tool Integration and Function Calling](#6.1). For web-based demo interfaces, see [Web-based Demos](#5.1).

## Purpose and Architecture

The code interpretation system enables ChatGLM3 to execute Python code through a Jupyter kernel integration. The model can write code, execute it in a sandboxed environment, analyze results, and iteratively improve code based on execution outcomes.

### System Architecture

```mermaid
graph TB
    subgraph "User Interface Layer"
        USER["User Input"]
        STREAMLIT["Streamlit Interface<br/>composite_demo/main.py"]
        CI_DEMO["Code Interpreter Demo<br/>demo_ci.main()"]
    end
    
    subgraph "ChatGLM3 Processing"
        CLIENT["HFClient<br/>client.py"]
        GLM3["ChatGLM3-6B Model"]
        STREAM["Stream Generation<br/>client.generate_stream()"]
    end
    
    subgraph "Code Execution Layer"
        KERNEL_MGR["CodeKernel<br/>demo_ci.CodeKernel"]
        JUPYTER_MGR["jupyter_client.KernelManager"]
        IPYKERNEL["IPython Kernel<br/>IPYKERNEL=chatglm3-demo"]
    end
    
    subgraph "Execution Environment"
        PYTHON_ENV["Python Environment<br/>/mnt/data/ file storage"]
        CODE_EXEC["Code Execution<br/>execute() function"]
        RESULT_PROC["Result Processing<br/>Text/Image output"]
    end
    
    USER --> STREAMLIT
    STREAMLIT --> CI_DEMO
    CI_DEMO --> CLIENT
    CLIENT --> GLM3
    GLM3 --> STREAM
    STREAM --> CI_DEMO
    CI_DEMO --> KERNEL_MGR
    KERNEL_MGR --> JUPYTER_MGR
    JUPYTER_MGR --> IPYKERNEL
    IPYKERNEL --> PYTHON_ENV
    PYTHON_ENV --> CODE_EXEC
    CODE_EXEC --> RESULT_PROC
    RESULT_PROC --> CI_DEMO
```

Sources: [composite_demo/main.py:90-98](), [composite_demo/demo_ci.py:24-155](), [composite_demo/demo_ci.py:202-205]()

## Code Execution Workflow

The code interpretation process follows a structured workflow involving conversation parsing, code extraction, execution, and result integration.

### Execution Flow Diagram

```mermaid
graph TD
    subgraph "Input Processing"
        USER_INPUT["User Query"]
        SYSTEM_PROMPT["System Prompt<br/>SYSTEM_PROMPT"]
        CONV_HISTORY["Conversation History<br/>st.session_state.chat_history"]
    end
    
    subgraph "Model Generation"
        GENERATE_STREAM["client.generate_stream()"]
        TOKEN_PROC["Token Processing<br/>Special token detection"]
        CODE_EXTRACT["extract_code()<br/>Regex pattern matching"]
    end
    
    subgraph "Code Execution"
        KERNEL_EXEC["kernel.execute()"]
        SHELL_MSG["Shell Message<br/>Execution status"]
        OUTPUT_MSG["Output Message<br/>Text/Image data"]
    end
    
    subgraph "Result Processing"
        TYPE_DETECT["Result Type Detection<br/>text/image/error"]
        IMAGE_CONV["b64_2_img()<br/>Base64 to PIL Image"]
        ANSI_CLEAN["clean_ansi_codes()<br/>Terminal formatting removal"]
        TRUNCATE["Truncation<br/>truncate_length limit"]
    end
    
    subgraph "Response Integration"
        CONV_APPEND["append_conversation()"]
        UI_UPDATE["Streamlit UI Update<br/>markdown_placeholder"]
        NEXT_ITER["Next Iteration<br/>Loop for multi-step tasks"]
    end
    
    USER_INPUT --> GENERATE_STREAM
    SYSTEM_PROMPT --> GENERATE_STREAM
    CONV_HISTORY --> GENERATE_STREAM
    
    GENERATE_STREAM --> TOKEN_PROC
    TOKEN_PROC --> CODE_EXTRACT
    CODE_EXTRACT --> KERNEL_EXEC
    
    KERNEL_EXEC --> SHELL_MSG
    KERNEL_EXEC --> OUTPUT_MSG
    SHELL_MSG --> TYPE_DETECT
    OUTPUT_MSG --> TYPE_DETECT
    
    TYPE_DETECT --> IMAGE_CONV
    TYPE_DETECT --> ANSI_CLEAN
    ANSI_CLEAN --> TRUNCATE
    IMAGE_CONV --> CONV_APPEND
    TRUNCATE --> CONV_APPEND
    
    CONV_APPEND --> UI_UPDATE
    UI_UPDATE --> NEXT_ITER
    NEXT_ITER --> GENERATE_STREAM
```

Sources: [composite_demo/demo_ci.py:224-342](), [composite_demo/demo_ci.py:166-199](), [composite_demo/demo_ci.py:208-211]()

## Jupyter Kernel Integration

The `CodeKernel` class provides a comprehensive wrapper around Jupyter's kernel management system, enabling persistent code execution across multiple interactions.

### Kernel Management Components

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `jupyter_client.KernelManager` | Backend kernel lifecycle management | `start_kernel()`, `shutdown_kernel()`, `restart_kernel()` |
| `jupyter_client.BlockingClient` | Synchronous code execution interface | `execute()`, `get_shell_msg()`, `get_iopub_msg()` |
| `CodeKernel.execute()` | Code execution with timeout handling | Returns shell message and output content |
| `CodeKernel.get_error_msg()` | Error message extraction and formatting | Processes traceback information |

### Kernel Configuration

```mermaid
graph LR
    subgraph "Kernel Configuration"
        ENV_VAR["IPYKERNEL Environment<br/>Default: 'chatglm3-demo'"]
        KERNEL_CONFIG["Kernel Configuration<br/>kernel_config_path"]
        INIT_FILE["Initialization File<br/>./startup.py"]
    end
    
    subgraph "Kernel Manager Setup"
        MANAGER["KernelManager<br/>kernel_name=IPYKERNEL"]
        CONNECTION["Connection File<br/>load_connection_file()"]
        STARTUP["Kernel Startup<br/>start_kernel(stdout=PIPE)"]
    end
    
    subgraph "Client Interface"
        BLOCKING_CLIENT["BlockingClient<br/>kernel_manager.blocking_client()"]
        CHANNELS["Communication Channels<br/>start_channels()"]
        READY["Kernel Ready<br/>Code execution enabled"]
    end
    
    ENV_VAR --> MANAGER
    KERNEL_CONFIG --> CONNECTION
    INIT_FILE --> MANAGER
    
    MANAGER --> CONNECTION
    CONNECTION --> STARTUP
    STARTUP --> BLOCKING_CLIENT
    BLOCKING_CLIENT --> CHANNELS
    CHANNELS --> READY
```

Sources: [composite_demo/demo_ci.py:24-70](), [composite_demo/demo_ci.py:202-205](), [composite_demo/README_en.md:19-23]()

## Conversation Format for Code Interpretation

The code interpretation mode uses a specific conversation format with specialized role tokens to structure the interaction between the model, code execution, and result observation.

### Role Token Structure

| Role Token | Purpose | Metadata | Usage Context |
|------------|---------|----------|---------------|
| `<\|system\|>` | System instructions for code interpretation | None | Initial setup, defines interpreter capabilities |
| `<\|user\|>` | User queries and requests | None | Task specification, questions |
| `<\|assistant\|>` | Model responses and code generation | `interpreter` when generating code | Text responses and code blocks |
| `<\|observation\|>` | Execution results and outputs | None | Code execution results, error messages |

### Code Interpretation Flow Example

```mermaid
sequenceDiagram
    participant U as "User"
    participant A as "Assistant"
    participant K as "Kernel"
    participant O as "Observation"
    
    U->>A: "Draw a heart shape"
    A->>A: "Generate explanation"
    A->>A: "Generate code with <|assistant|>interpreter"
    A->>K: "Execute Python code"
    K->>O: "Return execution result"
    O->>A: "Process result with <|observation|>"
    A->>U: "Display final response"
```

### Code Block Processing

The system processes code blocks through several stages:

1. **Code Extraction**: Uses regex pattern `r'```([^\n]*)\n(.*?)```'` to extract code from model output
2. **Token Filtering**: Removes role tokens (`<|observation|>`, `<|assistant|>interpreter`, etc.) from code before execution
3. **Execution**: Runs cleaned code in Jupyter kernel environment
4. **Result Processing**: Handles text output, images (base64), and error messages

Sources: [PROMPT_en.md:80-201](), [composite_demo/demo_ci.py:208-211](), [composite_demo/demo_ci.py:297-330]()

## Result Processing and Output Handling

The system handles multiple types of execution results and provides appropriate formatting for display in the Streamlit interface.

### Output Type Processing

```mermaid
graph TD
    subgraph "Execution Results"
        SHELL_MSG["Shell Message<br/>msg['metadata']['status']"]
        OUTPUT_MSG["Output Message<br/>IO pub message content"]
    end
    
    subgraph "Status Handling"
        SUCCESS["Status: 'ok'<br/>Successful execution"]
        ERROR["Status: 'error'<br/>Exception occurred"]
        TIMEOUT["Status: 'timeout'<br/>Execution timeout"]
    end
    
    subgraph "Output Type Detection"
        TEXT_OUTPUT["Text Output<br/>output['text']"]
        DATA_OUTPUT["Data Output<br/>output['data']"]
        TEXT_PLAIN["text/plain<br/>Plain text result"]
        IMAGE_PNG["image/png<br/>Base64 encoded image"]
    end
    
    subgraph "Result Formatting"
        B64_IMG["b64_2_img()<br/>PIL Image conversion"]
        ANSI_CLEAN["clean_ansi_codes()<br/>Terminal escape removal"]
        TRUNCATION["Text Truncation<br/>truncate_length limit"]
        CONVERSATION["Conversation Object<br/>Role.OBSERVATION"]
    end
    
    SHELL_MSG --> SUCCESS
    SHELL_MSG --> ERROR
    SHELL_MSG --> TIMEOUT
    
    OUTPUT_MSG --> TEXT_OUTPUT
    OUTPUT_MSG --> DATA_OUTPUT
    
    DATA_OUTPUT --> TEXT_PLAIN
    DATA_OUTPUT --> IMAGE_PNG
    
    TEXT_PLAIN --> ANSI_CLEAN
    IMAGE_PNG --> B64_IMG
    ERROR --> ANSI_CLEAN
    
    ANSI_CLEAN --> TRUNCATION
    B64_IMG --> CONVERSATION
    TRUNCATION --> CONVERSATION
```

Sources: [composite_demo/demo_ci.py:166-199](), [composite_demo/demo_ci.py:156-163](), [composite_demo/demo_ci.py:317-326]()

## Error Handling and Recovery

The code interpretation system implements comprehensive error handling to manage execution failures, timeouts, and malformed code.

### Error Processing Pipeline

| Error Type | Detection Method | Recovery Action |
|------------|-----------------|-----------------|
| **Execution Timeout** | `msg['metadata']['status'] == "timeout"` | Return 'Timed out' message, allow retry |
| **Python Exceptions** | `msg['metadata']['status'] == 'error'` | Extract traceback, clean ANSI codes, display to user |
| **Code Extraction Failure** | Exception in `extract_code()` or `eval()` | Display 'Failed to parse tool call' error |
| **Kernel Communication Error** | Exception in `kernel.execute()` | Log error, return None result |

### System Prompt Configuration

The code interpreter uses a specialized system prompt that defines the execution environment and capabilities:

```
You are an intelligent AI assistant, named ChatGLM3. You are connected to a computer, 
but please note that you cannot connect to the internet. When using Python to solve tasks, 
you can run the code and get the results. If there are errors in the running results, 
you need to improve the code as much as possible. You can process files uploaded by users 
to your computer, and the default storage path for files is /mnt/data/.
```

This prompt establishes the execution context, file system access patterns, and error recovery expectations for the code interpretation session.

Sources: [composite_demo/demo_ci.py:19](), [composite_demo/demo_ci.py:110-122](), [composite_demo/demo_ci.py:311-315]()

---

# Page: Hardware Optimization and Performance

# Hardware Optimization and Performance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Intel_device_demo/README.md](Intel_device_demo/README.md)
- [Intel_device_demo/ipex_llm_cpu_demo/api_server.py](Intel_device_demo/ipex_llm_cpu_demo/api_server.py)
- [Intel_device_demo/ipex_llm_cpu_demo/chatglm3_infer.py](Intel_device_demo/ipex_llm_cpu_demo/chatglm3_infer.py)
- [Intel_device_demo/ipex_llm_cpu_demo/chatglm3_web_demo.py](Intel_device_demo/ipex_llm_cpu_demo/chatglm3_web_demo.py)
- [Intel_device_demo/ipex_llm_cpu_demo/generate.py](Intel_device_demo/ipex_llm_cpu_demo/generate.py)
- [Intel_device_demo/ipex_llm_cpu_demo/openai_api_request.py](Intel_device_demo/ipex_llm_cpu_demo/openai_api_request.py)
- [Intel_device_demo/ipex_llm_cpu_demo/utils.py](Intel_device_demo/ipex_llm_cpu_demo/utils.py)
- [Intel_device_demo/openvino_demo/README.md](Intel_device_demo/openvino_demo/README.md)
- [Intel_device_demo/openvino_demo/openvino_cli_demo.py](Intel_device_demo/openvino_demo/openvino_cli_demo.py)
- [openai_api_demo/langchain_openai_api.py](openai_api_demo/langchain_openai_api.py)
- [tools_using_demo/cli_demo_tool.py](tools_using_demo/cli_demo_tool.py)
- [tools_using_demo/tool_register.py](tools_using_demo/tool_register.py)

</details>



This document covers hardware-specific optimizations and performance enhancements available in ChatGLM3, including Intel device acceleration, quantization techniques, and deployment strategies for different hardware configurations. For general deployment strategies across different environments, see [Docker Deployment](#7.1) and [Hardware-Specific Deployment Strategies](#7.2).

## Overview

ChatGLM3 supports multiple hardware optimization frameworks designed to improve inference performance and reduce memory usage across different hardware configurations. The primary optimization approaches include Intel-specific acceleration through OpenVINO and IPEX-LLM, quantization techniques, and hardware-aware model loading strategies.

## Intel Device Acceleration

### Supported Hardware

The Intel device optimization framework supports a broad range of Intel hardware configurations:

| Hardware Type | Description | Optimization Framework |
|---------------|-------------|----------------------|
| Intel CPUs | Personal and server/workstation CPUs | IPEX-LLM, OpenVINO |
| Intel Arc GPUs | Arc A770 and other discrete graphics | IPEX-LLM, OpenVINO |
| Intel Integrated Graphics | CPU integrated graphics | OpenVINO |
| Intel Neural Processing Units | XPU acceleration hardware | IPEX-LLM |

Sources: [Intel_device_demo/README.md:6-10]()

### OpenVINO Optimization Pipeline

#### Model Conversion and Quantization Flow

```mermaid
graph TD
    HF_MODEL["THUDM/chatglm3-6b<br/>HuggingFace Model"]
    CONVERT["convert.py<br/>HF to OpenVINO IR"]
    IR_MODEL["chatglm3-6b<br/>OpenVINO IR Model"]
    QUANTIZE["quantize.py<br/>INT4/INT8 Quantization"]
    QUANTIZED_MODEL["chatglm3-6b-int4<br/>Quantized IR Model"]
    INFERENCE["chat.py<br/>OVModelForCausalLM"]
    
    HF_MODEL --> CONVERT
    CONVERT --> IR_MODEL
    IR_MODEL --> QUANTIZE
    QUANTIZE --> QUANTIZED_MODEL
    IR_MODEL --> INFERENCE
    QUANTIZED_MODEL --> INFERENCE
```

Sources: [Intel_device_demo/openvino_demo/README.md:30-58]()

#### OpenVINO Implementation Architecture

```mermaid
graph TB
    subgraph "OpenVINO CLI Demo"
        CLI_PARSER["argparse.ArgumentParser<br/>--model_path, --device, --max_sequence_length"]
        OV_CONFIG["ov_config<br/>PERFORMANCE_HINT: LATENCY<br/>NUM_STREAMS: 1"]
        OV_MODEL["OVModelForCausalLM.from_pretrained<br/>optimum.intel.openvino"]
        TOKENIZER["AutoTokenizer.from_pretrained<br/>trust_remote_code=True"]
    end
    
    subgraph "Generation Pipeline"
        CONVERT_HISTORY["convert_history_to_token<br/>List[Tuple[str, str]]"]
        APPLY_CHAT_TEMPLATE["tokenizer.apply_chat_template<br/>messages format"]
        STREAM_GENERATE["ov_model.generate<br/>TextIteratorStreamer"]
        STOP_CRITERIA["StopOnTokens<br/>StoppingCriteria"]
    end
    
    CLI_PARSER --> OV_CONFIG
    OV_CONFIG --> OV_MODEL
    OV_MODEL --> STREAM_GENERATE
    TOKENIZER --> APPLY_CHAT_TEMPLATE
    CONVERT_HISTORY --> APPLY_CHAT_TEMPLATE
    APPLY_CHAT_TEMPLATE --> STREAM_GENERATE
    STOP_CRITERIA --> STREAM_GENERATE
```

Sources: [Intel_device_demo/openvino_demo/openvino_cli_demo.py:55-95](), [Intel_device_demo/openvino_demo/openvino_cli_demo.py:102-119]()

### IPEX-LLM CPU Optimization

#### IPEX-LLM Model Loading and Quantization

```mermaid
graph LR
    subgraph "Model Loading Options"
        AUTO_MODEL["AutoModel.from_pretrained<br/>ipex_llm.transformers"]
        LOAD_4BIT["load_in_4bit=True<br/>INT4 quantization"]
        MODEL_HUB["model_hub='modelscope'<br/>Alternative hub"]
        TRUST_CODE["trust_remote_code=True<br/>Custom model code"]
    end
    
    subgraph "Generation Configuration"
        INFERENCE_MODE["torch.inference_mode<br/>Optimized inference"]
        USE_CACHE["use_cache=True<br/>KV cache optimization"]
        GENERATE_KWARGS["max_new_tokens<br/>temperature, top_p"]
    end
    
    AUTO_MODEL --> LOAD_4BIT
    LOAD_4BIT --> TRUST_CODE
    TRUST_CODE --> MODEL_HUB
    INFERENCE_MODE --> USE_CACHE
    USE_CACHE --> GENERATE_KWARGS
```

Sources: [Intel_device_demo/ipex_llm_cpu_demo/generate.py:27-33](), [Intel_device_demo/ipex_llm_cpu_demo/generate.py:40-49]()

#### API Server Implementation with IPEX-LLM

The IPEX-LLM API server provides OpenAI-compatible endpoints with hardware optimization:

```mermaid
graph TB
    subgraph "FastAPI Server Configuration"
        FASTAPI_APP["FastAPI(lifespan=lifespan)<br/>CORS middleware"]
        LIFESPAN["@asynccontextmanager<br/>GPU memory cleanup"]
        MODEL_LOADING["AutoModel.from_pretrained<br/>load_in_4bit=True"]
        TOKENIZER_LOADING["AutoTokenizer.from_pretrained<br/>TOKENIZER_PATH"]
    end
    
    subgraph "API Endpoints"
        HEALTH_ENDPOINT["/health<br/>Health check"]
        MODELS_ENDPOINT["/v1/models<br/>ModelList response"]
        CHAT_ENDPOINT["/v1/chat/completions<br/>ChatCompletionRequest"]
        EMBEDDINGS_ENDPOINT["/v1/embeddings<br/>EmbeddingRequest"]
    end
    
    subgraph "Generation Pipeline"
        GENERATE_STREAM["generate_stream_chatglm3<br/>Streaming generation"]
        PROCESS_RESPONSE["process_response<br/>Tool call parsing"]
        INVALID_SCORE_PROCESSOR["InvalidScoreLogitsProcessor<br/>NaN/Inf handling"]
    end
    
    FASTAPI_APP --> LIFESPAN
    LIFESPAN --> MODEL_LOADING
    MODEL_LOADING --> TOKENIZER_LOADING
    
    CHAT_ENDPOINT --> GENERATE_STREAM
    GENERATE_STREAM --> PROCESS_RESPONSE
    GENERATE_STREAM --> INVALID_SCORE_PROCESSOR
```

Sources: [Intel_device_demo/ipex_llm_cpu_demo/api_server.py:59-75](), [Intel_device_demo/ipex_llm_cpu_demo/api_server.py:220-236](), [Intel_device_demo/ipex_llm_cpu_demo/utils.py:9-16]()

## Quantization Techniques

### Quantization Configuration Options

ChatGLM3 supports multiple quantization precision levels for memory optimization:

| Precision | Memory Reduction | Performance Impact | Supported Frameworks |
|-----------|------------------|-------------------|---------------------|
| FP16 | ~50% | Minimal | PyTorch, IPEX-LLM |
| INT8 | ~75% | Low | OpenVINO |
| INT4 | ~87.5% | Moderate | IPEX-LLM, OpenVINO |

### IPEX-LLM Quantization Implementation

The `load_in_4bit=True` parameter enables automatic INT4 quantization during model loading:

```python
# Example from generate.py:27-33
model = AutoModel.from_pretrained(
    model_path,
    load_in_4bit=True,
    trust_remote_code=True,
    model_hub='modelscope'
)
```

Sources: [Intel_device_demo/ipex_llm_cpu_demo/generate.py:27-33](), [Intel_device_demo/ipex_llm_cpu_demo/api_server.py:525-528]()

### OpenVINO Quantization Pipeline

OpenVINO quantization is performed as a separate step after model conversion:

```bash
# Conversion command from README
python3 convert.py --model_id THUDM/chatglm3-6b --output {your_path}/chatglm3-6b
python3 quantize.py --model_path {your_path}/chatglm3-6b --precision int4 --output {your_path}/chatglm3-6b-int4
```

Sources: [Intel_device_demo/openvino_demo/README.md:34-47]()

## Performance Configuration

### OpenVINO Performance Settings

```mermaid
graph LR
    subgraph "OpenVINO Configuration"
        PERF_HINT["PERFORMANCE_HINT: LATENCY<br/>Optimize for low latency"]
        NUM_STREAMS["NUM_STREAMS: 1<br/>Single inference stream"]
        CACHE_DIR["CACHE_DIR: ''<br/>Compilation cache"]
        DEVICE_CONFIG["device: CPU/GPU<br/>Target hardware"]
    end
    
    subgraph "Generation Parameters"
        MAX_TOKENS["max_new_tokens<br/>Output length limit"]
        TEMPERATURE["temperature: 0.1<br/>Sampling randomness"]
        TOP_P["top_p: 1.0<br/>Nucleus sampling"]
        TOP_K["top_k: 50<br/>Top-k sampling"]
        REP_PENALTY["repetition_penalty: 1.1<br/>Avoid repetition"]
    end
    
    PERF_HINT --> MAX_TOKENS
    NUM_STREAMS --> TEMPERATURE
    CACHE_DIR --> TOP_P
    DEVICE_CONFIG --> TOP_K
```

Sources: [Intel_device_demo/openvino_demo/openvino_cli_demo.py:81-82](), [Intel_device_demo/openvino_demo/openvino_cli_demo.py:135-144]()

### IPEX-LLM Performance Optimizations

#### Stream Generation Configuration

The IPEX-LLM implementation includes several performance optimizations:

```mermaid
graph TB
    subgraph "Memory Management"
        GC_COLLECT["gc.collect()<br/>Garbage collection"]
        CUDA_EMPTY["torch.cuda.empty_cache()<br/>GPU memory cleanup"]
        INFERENCE_MODE["torch.inference_mode<br/>Disable gradients"]
    end
    
    subgraph "Generation Optimizations"
        USE_CACHE_PARAM["use_cache=True<br/>Enable KV cache"]
        LOGITS_PROCESSOR["InvalidScoreLogitsProcessor<br/>NaN/Inf handling"]
        STOPPING_CRITERIA["apply_stopping_strings<br/>Early termination"]
    end
    
    subgraph "Streaming Pipeline"
        STREAM_GENERATOR["model.stream_generate<br/>Token-by-token output"]
        EOS_TOKENS["eos_token_id<br/>End-of-sequence detection"]
        RESPONSE_PROCESSING["process_response<br/>Tool call parsing"]
    end
    
    INFERENCE_MODE --> USE_CACHE_PARAM
    USE_CACHE_PARAM --> LOGITS_PROCESSOR
    LOGITS_PROCESSOR --> STREAM_GENERATOR
    STREAM_GENERATOR --> EOS_TOKENS
    EOS_TOKENS --> STOPPING_CRITERIA
    STOPPING_CRITERIA --> RESPONSE_PROCESSING
    RESPONSE_PROCESSING --> GC_COLLECT
    GC_COLLECT --> CUDA_EMPTY
```

Sources: [Intel_device_demo/ipex_llm_cpu_demo/utils.py:46-119](), [Intel_device_demo/ipex_llm_cpu_demo/utils.py:165-186]()

## Hardware-Specific Deployment Patterns

### Device Selection and Configuration

```mermaid
graph TD
    subgraph "Hardware Detection"
        CPU_DEVICE["CPU Device<br/>Intel Xeon/Core"]
        GPU_DEVICE["GPU Device<br/>Intel Arc"]
        AUTO_DEVICE["device='auto'<br/>Automatic selection"]
    end
    
    subgraph "Framework Selection"
        OPENVINO_PATH["OpenVINO Path<br/>IR model conversion"]
        IPEX_LLM_PATH["IPEX-LLM Path<br/>Direct quantization"]
        PYTORCH_PATH["PyTorch Path<br/>Standard loading"]
    end
    
    subgraph "Optimization Level"
        INT4_QUANT["INT4 Quantization<br/>Maximum compression"]
        INT8_QUANT["INT8 Quantization<br/>Balanced performance"]
        FP16_QUANT["FP16 Precision<br/>Minimal compression"]
    end
    
    CPU_DEVICE --> OPENVINO_PATH
    CPU_DEVICE --> IPEX_LLM_PATH
    GPU_DEVICE --> IPEX_LLM_PATH
    AUTO_DEVICE --> PYTORCH_PATH
    
    OPENVINO_PATH --> INT4_QUANT
    OPENVINO_PATH --> INT8_QUANT
    IPEX_LLM_PATH --> INT4_QUANT
    PYTORCH_PATH --> FP16_QUANT
```

Sources: [Intel_device_demo/README.md:6-15](), [Intel_device_demo/openvino_demo/openvino_cli_demo.py:72-77]()

### Model Loading Strategy Selection

The choice of optimization strategy depends on hardware capabilities and performance requirements:

```mermaid
graph LR
    subgraph "Decision Factors"
        MEMORY_CONSTRAINT["Memory Constraints<br/>Available RAM/VRAM"]
        LATENCY_REQUIREMENT["Latency Requirements<br/>Real-time vs Batch"]
        HARDWARE_TYPE["Hardware Type<br/>CPU/GPU/NPU"]
    end
    
    subgraph "Optimization Strategy"
        AGGRESSIVE_QUANT["Aggressive Quantization<br/>INT4 + Model compression"]
        BALANCED_QUANT["Balanced Quantization<br/>INT8 + Moderate compression"]
        MINIMAL_QUANT["Minimal Quantization<br/>FP16 + Cache optimization"]
    end
    
    MEMORY_CONSTRAINT --> AGGRESSIVE_QUANT
    LATENCY_REQUIREMENT --> BALANCED_QUANT
    HARDWARE_TYPE --> MINIMAL_QUANT
```

Sources: [Intel_device_demo/openvino_demo/README.md:43-53](), [Intel_device_demo/ipex_llm_cpu_demo/chatglm3_infer.py:11-14]()

---

# Page: Deployment and Production

# Deployment and Production

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DEPLOYMENT.md](DEPLOYMENT.md)
- [DEPLOYMENT_en.md](DEPLOYMENT_en.md)
- [openai_api_demo/.env](openai_api_demo/.env)
- [openai_api_demo/docker-compose.yml](openai_api_demo/docker-compose.yml)

</details>



This document covers production deployment strategies for ChatGLM3 systems, including containerized deployment, hardware-specific optimizations, and scaling considerations. The focus is on moving from development environments to production-ready configurations that can handle real-world workloads.

For Docker-specific deployment details, see [Docker Deployment](#7.1). For hardware optimization techniques during development, see [Hardware Optimization and Performance](#6.3).

## Production Deployment Architecture

ChatGLM3 supports multiple production deployment patterns, each optimized for different infrastructure requirements and performance constraints.

```mermaid
graph TB
    subgraph "Production Deployment Options"
        DOCKER["docker-compose.yml<br/>Containerized Deployment"]
        BARE_METAL["Direct Installation<br/>Bare Metal Deployment"]
        CLOUD["Cloud Deployment<br/>GPU/CPU Instances"]
    end
    
    subgraph "Hardware Configurations"
        SINGLE_GPU["Single GPU<br/>13GB VRAM Required"]
        MULTI_GPU["Multi-GPU<br/>load_model_on_gpus()"]
        CPU_ONLY["CPU Only<br/>32GB RAM Required"]
        QUANTIZED["Quantized Models<br/>model.quantize(4)"]
        MAC_MPS["Mac MPS<br/>.to('mps')"]
    end
    
    subgraph "Service Components"
        API_SERVER["api_server.py<br/>FastAPI Application"]
        MODEL_SERVICE["ChatGLM3-6B<br/>Language Model"]
        EMBEDDING_SERVICE["BGE-Large-ZH-v1.5<br/>Embedding Model"]
        NGINX["Load Balancer<br/>Optional Proxy"]
    end
    
    DOCKER --> SINGLE_GPU
    DOCKER --> MULTI_GPU
    DOCKER --> CPU_ONLY
    
    BARE_METAL --> SINGLE_GPU
    BARE_METAL --> MULTI_GPU
    BARE_METAL --> CPU_ONLY
    BARE_METAL --> QUANTIZED
    BARE_METAL --> MAC_MPS
    
    CLOUD --> SINGLE_GPU
    CLOUD --> MULTI_GPU
    CLOUD --> CPU_ONLY
    
    SINGLE_GPU --> API_SERVER
    MULTI_GPU --> API_SERVER
    CPU_ONLY --> API_SERVER
    QUANTIZED --> API_SERVER
    MAC_MPS --> API_SERVER
    
    API_SERVER --> MODEL_SERVICE
    API_SERVER --> EMBEDDING_SERVICE
    
    NGINX --> API_SERVER
```

Sources: [openai_api_demo/docker-compose.yml:1-44](), [DEPLOYMENT_en.md:1-42](), [DEPLOYMENT.md:1-39]()

## Docker Production Deployment

The Docker deployment provides a standardized, reproducible production environment with GPU acceleration support.

### Container Architecture

```mermaid
graph LR
    subgraph "Host System"
        HOST_MODELS["/host/models<br/>Model Storage"]
        HOST_CODE["/host/code<br/>Application Code"]
        NVIDIA_DRIVER["NVIDIA Driver<br/>GPU Access"]
    end
    
    subgraph "Docker Container: glm3_api"
        PYTHON_ENV["python:3.10.13-slim<br/>Base Environment"]
        WORK_DIR["/glm3<br/>Working Directory"]
        MODEL_MOUNT["/models/chatglm3-6b<br/>Model Mount"]
        EMBED_MOUNT["/models/bge-large-zh-v1.5<br/>Embedding Mount"]
        API_PROCESS["api_server.py<br/>Running Process"]
    end
    
    subgraph "Network Configuration"
        INTERNAL_PORT["8000<br/>Container Port"]
        EXTERNAL_PORT["8100<br/>Host Port"]
        BRIDGE_NET["v_glm3<br/>Bridge Network"]
    end
    
    HOST_MODELS --> MODEL_MOUNT
    HOST_MODELS --> EMBED_MOUNT
    HOST_CODE --> WORK_DIR
    NVIDIA_DRIVER --> PYTHON_ENV
    
    API_PROCESS --> INTERNAL_PORT
    INTERNAL_PORT --> EXTERNAL_PORT
    EXTERNAL_PORT --> BRIDGE_NET
```

Sources: [openai_api_demo/docker-compose.yml:4-41]()

### Environment Configuration

The Docker deployment uses environment variables for model path configuration:

| Variable | Purpose | Default Value |
|----------|---------|---------------|
| `MODEL_PATH` | ChatGLM3 model location | `/models/chatglm3-6b` |
| `EMBEDDING_PATH` | BGE embedding model location | `/models/bge-large-zh-v1.5` |
| `LOCAL_MODEL_PATH` | Host model directory | Configured in `.env` |
| `LOCAL_EMBEDDING_MODEL_PATH` | Host embedding directory | Configured in `.env` |

The container configuration includes:
- GPU device reservation with `nvidia` driver
- Automatic restart policy (`unless-stopped`)
- Python optimization flags (`PYTHONDONTWRITEBYTECODE`, `PYTHONUNBUFFERED`)
- Timezone configuration (`TZ=Asia/Shanghai`)

Sources: [openai_api_demo/docker-compose.yml:19-31](), [openai_api_demo/.env:1-2]()

## Hardware-Specific Deployment Strategies

### GPU Memory Optimization

For production environments with limited GPU memory, ChatGLM3 supports quantization to reduce memory requirements:

```python
# 4-bit quantization reduces memory from 13GB to ~7GB
model = AutoModel.from_pretrained("THUDM/chatglm3-6b", trust_remote_code=True).quantize(4).cuda()
```

### Multi-GPU Distribution

For high-throughput production deployments, models can be distributed across multiple GPUs:

```python
from utils import load_model_on_gpus
model = load_model_on_gpus("THUDM/chatglm3-6b", num_gpus=2)
```

### CPU-Only Production

CPU deployment requires approximately 32GB of RAM and provides slower inference suitable for low-volume production scenarios:

```python
model = AutoModel.from_pretrained("THUDM/chatglm3-6b", trust_remote_code=True).float()
```

Sources: [DEPLOYMENT_en.md:5-18](), [DEPLOYMENT_en.md:35-41]()

## Production Scaling Considerations

```mermaid
graph TB
    subgraph "Load Balancing Layer"
        LB["Load Balancer<br/>nginx/haproxy"]
        HEALTH_CHECK["/health Endpoint<br/>Health Monitoring"]
    end
    
    subgraph "API Server Instances"
        API1["api_server.py:8000<br/>Instance 1"]
        API2["api_server.py:8001<br/>Instance 2"]
        API3["api_server.py:8002<br/>Instance 3"]
    end
    
    subgraph "Model Serving Strategy"
        SHARED_MODEL["Shared Model Storage<br/>NFS/Distributed FS"]
        LOCAL_MODEL["Local Model Copies<br/>Per-Instance Storage"]
        MODEL_CACHE["Model Caching<br/>Redis/Memcached"]
    end
    
    subgraph "Resource Management"
        GPU_POOL["GPU Resource Pool<br/>CUDA_VISIBLE_DEVICES"]
        MEM_MONITOR["Memory Monitoring<br/>OOM Prevention"]
        QUEUE_MGMT["Request Queuing<br/>Async Processing"]
    end
    
    LB --> HEALTH_CHECK
    LB --> API1
    LB --> API2
    LB --> API3
    
    API1 --> SHARED_MODEL
    API2 --> SHARED_MODEL
    API3 --> SHARED_MODEL
    
    API1 --> GPU_POOL
    API2 --> GPU_POOL
    API3 --> GPU_POOL
    
    SHARED_MODEL --> MODEL_CACHE
    GPU_POOL --> MEM_MONITOR
    MEM_MONITOR --> QUEUE_MGMT
```

Sources: [openai_api_demo/docker-compose.yml:26-27]()

### Performance Optimization Strategies

| Strategy | Implementation | Use Case |
|----------|---------------|----------|
| Model Quantization | `model.quantize(4)` | Memory-constrained environments |
| Multi-GPU Distribution | `load_model_on_gpus(num_gpus=N)` | High-throughput requirements |
| Request Batching | API server batching logic | Improved GPU utilization |
| Model Caching | Shared model instances | Reduced memory footprint |
| Async Processing | FastAPI async endpoints | Better concurrency handling |

### Monitoring and Observability

Production deployments should implement comprehensive monitoring:

- **Health Checks**: The `/health` endpoint for load balancer integration
- **Resource Monitoring**: GPU memory, CPU usage, and request queue length
- **Performance Metrics**: Response times, throughput, and error rates
- **Model Performance**: Token generation speed and quality metrics

Sources: [DEPLOYMENT_en.md:1-42](), [DEPLOYMENT.md:1-39]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_en.md](README_en.md)
- [openai_api_demo/.env](openai_api_demo/.env)
- [openai_api_demo/api_server.py](openai_api_demo/api_server.py)
- [openai_api_demo/docker-compose.yml](openai_api_demo/docker-compose.yml)

</details>



This document provides a complete guide to deploying ChatGLM3 using Docker containers. It covers the containerized API server setup, configuration management, and production deployment strategies using Docker Compose.

For information about other deployment strategies including hardware-specific optimizations, see [Hardware-Specific Deployment Strategies](#7.2). For details about the API server implementation itself, see [OpenAI-Compatible API Server](#3.1).

## Overview

The Docker deployment provides a containerized ChatGLM3 API server that exposes OpenAI-compatible endpoints for chat completions and text embeddings. This deployment method isolates dependencies, simplifies distribution, and enables consistent deployment across different environments.

### Docker Service Architecture

```mermaid
graph TD
    subgraph "Host Environment"
        HOST_GPU["Host GPU<br/>NVIDIA CUDA"]
        LOCAL_MODELS["Local Model Storage<br/>${LOCAL_MODEL_PATH}<br/>${LOCAL_EMBEDDING_MODEL_PATH}"]
        HOST_PORT["Host Port 8100"]
    end
    
    subgraph "Docker Container: glm3_api"
        CONTAINER_PORT["Container Port 8000"]
        API_SERVER["api_server.py<br/>FastAPI Application"]
        
        subgraph "Model Loading"
            LLM_MODEL["ChatGLM3 Model<br/>/models/chatglm3-6b"]
            EMBED_MODEL["BGE Embedding Model<br/>/models/bge-large-zh-v1.5"]
        end
        
        subgraph "API Endpoints"
            HEALTH["/health"]
            MODELS["/v1/models"]
            CHAT["/v1/chat/completions"]
            EMBEDDINGS["/v1/embeddings"]
        end
    end
    
    subgraph "External Clients"
        HTTP_CLIENT["HTTP Clients<br/>cURL, Python, etc."]
    end
    
    HOST_GPU --> CONTAINER_PORT
    LOCAL_MODELS --> LLM_MODEL
    LOCAL_MODELS --> EMBED_MODEL
    HOST_PORT --> CONTAINER_PORT
    
    API_SERVER --> HEALTH
    API_SERVER --> MODELS
    API_SERVER --> CHAT
    API_SERVER --> EMBEDDINGS
    
    LLM_MODEL --> CHAT
    EMBED_MODEL --> EMBEDDINGS
    
    HTTP_CLIENT --> HOST_PORT
```

Sources: [openai_api_demo/docker-compose.yml:1-44](), [openai_api_demo/api_server.py:225-341]()

## Prerequisites and System Requirements

### Hardware Requirements
- NVIDIA GPU with CUDA support
- 16GB+ GPU memory (14-15GB for models: 12-13GB for ChatGLM3-6B FP16 + 2GB for embedding model)
- 32GB+ system RAM recommended

### Software Requirements
- Docker Engine with GPU support
- NVIDIA Container Toolkit
- Docker Compose

### Model Dependencies
The deployment requires pre-downloaded models stored locally:
- **ChatGLM3-6B Model**: HuggingFace format model files
- **BGE Embedding Model**: Sentence transformer model for embeddings

Sources: [openai_api_demo/api_server.py:26-27](), [openai_api_demo/docker-compose.yml:20-21]()

## Configuration

### Environment Variables

The deployment uses environment variables defined in `.env` file:

| Variable | Purpose | Default | Required |
|----------|---------|---------|----------|
| `LOCAL_MODEL_PATH` | Host path to ChatGLM3-6B model | None | Yes |
| `LOCAL_EMBEDDING_MODEL_PATH` | Host path to BGE embedding model | None | Yes |
| `MODEL_PATH` | Container path to LLM model | `/models/chatglm3-6b` | No |
| `EMBEDDING_PATH` | Container path to embedding model | `/models/bge-large-zh-v1.5` | No |

### Docker Compose Configuration

The `docker-compose.yml` defines the `glm3_api` service with the following key configurations:

```mermaid
graph LR
    subgraph "Service Configuration"
        BASE_IMAGE["python:3.10.13-slim"]
        WORKING_DIR["/glm3"]
        CONTAINER_NAME["glm3_api"]
    end
    
    subgraph "Resource Allocation"
        GPU_SUPPORT["NVIDIA GPU<br/>count: 1"]
        PORT_MAPPING["8100:8000"]
    end
    
    subgraph "Volume Mounts"
        CODE_MOUNT["./:/glm3"]
        MODEL_MOUNT["${LOCAL_MODEL_PATH}:/models/chatglm3-6b"]
        EMBED_MOUNT["${LOCAL_EMBEDDING_MODEL_PATH}:/models/bge-large-zh-v1.5"]
    end
    
    subgraph "Environment"
        TZ["Asia/Shanghai"]
        PYTHON_CONFIG["PYTHONDONTWRITEBYTECODE=1<br/>PYTHONUNBUFFERED=1"]
        DOCKER_FLAG["DOCKER=True"]
    end
    
    BASE_IMAGE --> WORKING_DIR
    WORKING_DIR --> CONTAINER_NAME
    GPU_SUPPORT --> PORT_MAPPING
    CODE_MOUNT --> MODEL_MOUNT
    MODEL_MOUNT --> EMBED_MOUNT
```

Sources: [openai_api_demo/docker-compose.yml:4-31](), [openai_api_demo/.env:1-2]()

## Deployment Process

### Step 1: Environment Setup

Create the `.env` file with your local model paths:
```bash
LOCAL_MODEL_PATH=/path/to/your/chatglm3-6b
LOCAL_EMBEDDING_MODEL_PATH=/path/to/your/bge-large-zh-v1.5
```

### Step 2: Container Startup

The deployment process follows this automated sequence:

```mermaid
sequenceDiagram
    participant DC as "docker-compose"
    participant Container as "glm3_api container"
    participant APT as "Package Manager"
    participant PIP as "Python Package Manager"
    participant API as "api_server.py"
    
    DC->>Container: Create container with GPU access
    Container->>APT: Update sources to mirrors.tencentyun.com
    APT->>Container: Install system dependencies
    Container->>PIP: Upgrade pip with SJTU mirror
    PIP->>Container: Install requirements.txt with Tsinghua mirror
    Container->>API: Launch python api_server.py
    API->>Container: Initialize models and start FastAPI
    Container->>DC: Service ready on port 8000
```

### Step 3: Service Initialization

The `api_server.py` initialization sequence:

1. **Model Loading**: `AutoTokenizer` and `AutoModel` from `TOKENIZER_PATH` and `MODEL_PATH`
2. **Embedding Model**: `SentenceTransformer` from `EMBEDDING_PATH`
3. **FastAPI Setup**: CORS middleware and endpoint registration
4. **Server Start**: Uvicorn server on `0.0.0.0:8000`

Sources: [openai_api_demo/docker-compose.yml:32-41](), [openai_api_demo/api_server.py:529-536]()

## API Service Architecture

### Endpoint Mapping

The containerized API exposes the following endpoints:

| Endpoint | Method | Handler Function | Purpose |
|----------|--------|------------------|---------|
| `/health` | GET | `health()` | Health check |
| `/v1/models` | GET | `list_models()` | Available models |
| `/v1/chat/completions` | POST | `create_chat_completion()` | Chat interface |
| `/v1/embeddings` | POST | `get_embeddings()` | Text embeddings |

### Request Processing Flow

```mermaid
graph TD
    CLIENT["External Client<br/>Port 8100"]
    
    subgraph "Container: glm3_api"
        FASTAPI["FastAPI App<br/>Port 8000"]
        
        subgraph "Model Services"
            GLM3_MODEL["model: AutoModel<br/>ChatGLM3-6B"]
            GLM3_TOKENIZER["tokenizer: AutoTokenizer"]
            EMBED_MODEL["embedding_model: SentenceTransformer<br/>BGE-Large-ZH-v1.5"]
        end
        
        subgraph "Processing Functions"
            CHAT_HANDLER["create_chat_completion()<br/>generate_chatglm3()"]
            EMBED_HANDLER["get_embeddings()<br/>embedding_model.encode()"]
            STREAM_HANDLER["predict_stream()<br/>generate_stream_chatglm3()"]
        end
    end
    
    CLIENT --> FASTAPI
    FASTAPI --> CHAT_HANDLER
    FASTAPI --> EMBED_HANDLER
    
    CHAT_HANDLER --> GLM3_MODEL
    CHAT_HANDLER --> GLM3_TOKENIZER
    CHAT_HANDLER --> STREAM_HANDLER
    
    EMBED_HANDLER --> EMBED_MODEL
    
    STREAM_HANDLER --> GLM3_MODEL
    STREAM_HANDLER --> GLM3_TOKENIZER
```

Sources: [openai_api_demo/api_server.py:172-212](), [openai_api_demo/api_server.py:225-341](), [openai_api_demo/api_server.py:343-407]()

## Network and Port Configuration

### Port Mapping Strategy

The service uses a host-to-container port mapping:
- **Host Port**: `8100` (external access)
- **Container Port**: `8000` (internal FastAPI server)
- **Network**: Custom bridge network `v_glm3`

### Access Patterns

External clients connect via:
```bash
# Health check
curl http://localhost:8100/health

# Chat completion
curl -X POST http://localhost:8100/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"model": "chatglm3-6b", "messages": [...]}'

# Embeddings
curl -X POST http://localhost:8100/v1/embeddings \
  -H "Content-Type: application/json" \
  -d '{"model": "chatglm3-6b", "input": "text to embed"}'
```

Sources: [openai_api_demo/docker-compose.yml:26-27](), [openai_api_demo/docker-compose.yml:42-44]()

## Resource Management and GPU Access

### GPU Configuration

The Docker Compose configuration reserves NVIDIA GPU resources:

```yaml
deploy:
  resources:
    reservations:
      devices:
        - driver: nvidia
          count: 1
          capabilities: [gpu]
```

### Memory Management

The container implements GPU memory cleanup through the FastAPI lifespan context:

```python
@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
        torch.cuda.ipc_collect()
```

Sources: [openai_api_demo/docker-compose.yml:12-18](), [openai_api_demo/api_server.py:61-67]()

## Monitoring and Troubleshooting

### Health Monitoring

The service provides a health endpoint for monitoring:
- **Endpoint**: `/health`
- **Response**: HTTP 200 status code
- **Purpose**: Container health checks and load balancer integration

### Log Management

Container logs include:
- Model loading progress
- Request/response debugging via `logger.debug()`
- Error handling for tool parsing failures
- GPU memory status

### Common Issues

1. **GPU Memory**: Insufficient GPU memory (requires 14-15GB)
2. **Model Paths**: Incorrect volume mount paths in `.env`
3. **Network Access**: Port conflicts or firewall restrictions on port 8100
4. **Dependencies**: Missing NVIDIA Container Toolkit

Sources: [openai_api_demo/api_server.py:172-175](), [openai_api_demo/api_server.py:242-243](), [openai_api_demo/api_server.py:260](), [openai_api_demo/api_server.py:311]()

---

# Page: Hardware-Specific Deployment Strategies

# Hardware-Specific Deployment Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DEPLOYMENT.md](DEPLOYMENT.md)
- [DEPLOYMENT_en.md](DEPLOYMENT_en.md)
- [Intel_device_demo/README.md](Intel_device_demo/README.md)
- [Intel_device_demo/ipex_llm_cpu_demo/api_server.py](Intel_device_demo/ipex_llm_cpu_demo/api_server.py)
- [Intel_device_demo/ipex_llm_cpu_demo/chatglm3_infer.py](Intel_device_demo/ipex_llm_cpu_demo/chatglm3_infer.py)
- [Intel_device_demo/ipex_llm_cpu_demo/chatglm3_web_demo.py](Intel_device_demo/ipex_llm_cpu_demo/chatglm3_web_demo.py)
- [Intel_device_demo/ipex_llm_cpu_demo/generate.py](Intel_device_demo/ipex_llm_cpu_demo/generate.py)
- [Intel_device_demo/ipex_llm_cpu_demo/openai_api_request.py](Intel_device_demo/ipex_llm_cpu_demo/openai_api_request.py)
- [Intel_device_demo/ipex_llm_cpu_demo/utils.py](Intel_device_demo/ipex_llm_cpu_demo/utils.py)

</details>



This document covers deployment strategies for ChatGLM3 across different hardware configurations, including GPU, CPU, Intel-specific optimizations, Apple Silicon, and multi-GPU setups. It details the specific code paths, model loading approaches, and configuration options for each hardware type.

For general Docker deployment strategies, see [Docker Deployment](#7.1). For performance optimization techniques, see [Hardware Optimization and Performance](#6.3).

## Overview

ChatGLM3 supports deployment across diverse hardware configurations through specialized loading mechanisms and optimization frameworks. The deployment strategy varies significantly based on the target hardware, with different code paths for GPU acceleration, CPU inference, Intel device optimization, and Apple Silicon support.

```mermaid
graph TB
    subgraph "Hardware Deployment Strategies"
        AUTOMODEL["AutoModel.from_pretrained()"]
        IPEX_MODEL["ipex_llm.transformers.AutoModel"]
        LOAD_MULTI["load_model_on_gpus()"]
    end
    
    subgraph "GPU Strategies"
        CUDA_GPU["CUDA GPU<br/>.cuda()"]
        QUANTIZED["Quantized GPU<br/>.quantize(4).cuda()"]
        MULTI_GPU["Multi-GPU<br/>num_gpus parameter"]
    end
    
    subgraph "CPU Strategies"  
        CPU_FLOAT["CPU Float<br/>.float()"]
        IPEX_CPU["Intel CPU<br/>load_in_4bit=True"]
    end
    
    subgraph "Specialized Hardware"
        MPS_MAC["Mac MPS<br/>.to('mps')"]
        INTEL_OPT["Intel Optimization<br/>OpenVINO, IPEX-LLM"]
    end
    
    AUTOMODEL --> CUDA_GPU
    AUTOMODEL --> QUANTIZED  
    AUTOMODEL --> CPU_FLOAT
    AUTOMODEL --> MPS_MAC
    
    IPEX_MODEL --> IPEX_CPU
    IPEX_MODEL --> INTEL_OPT
    
    LOAD_MULTI --> MULTI_GPU
```

Sources: [DEPLOYMENT.md:1-42](), [DEPLOYMENT_en.md:1-42](), [Intel_device_demo/README.md:1-17]()

## GPU Deployment Strategies

### Standard GPU Deployment

The default deployment approach uses FP16 precision and requires approximately 13GB of VRAM. The model loads using the standard `AutoModel.from_pretrained()` method with CUDA acceleration.

```python
# Standard GPU loading
model = AutoModel.from_pretrained("THUDM/chatglm3-6b", trust_remote_code=True).cuda()
```

### Quantized GPU Deployment

For GPU memory constraints, quantization reduces memory requirements while maintaining acceptable performance. ChatGLM3 supports 4-bit and 8-bit quantization through the `.quantize()` method.

```python
# 4-bit quantized GPU loading
model = AutoModel.from_pretrained("THUDM/chatglm3-6b", trust_remote_code=True).quantize(4).cuda()
```

The quantization process converts model weights to lower precision formats, significantly reducing memory footprint with minimal performance degradation.

Sources: [DEPLOYMENT.md:4-11](), [DEPLOYMENT_en.md:4-11]()

## CPU Deployment Strategies

### Standard CPU Deployment

CPU inference provides a fallback option for systems without GPU hardware. This approach requires substantial memory (approximately 32GB) due to the model's size and the overhead of CPU computation.

```python
# CPU-only deployment
model = AutoModel.from_pretrained("THUDM/chatglm3-6b", trust_remote_code=True).float()
```

The `.float()` method ensures the model uses appropriate precision for CPU computation, though inference speed will be significantly slower than GPU alternatives.

Sources: [DEPLOYMENT.md:13-18](), [DEPLOYMENT_en.md:13-19]()

## Intel Hardware Optimization

### IPEX-LLM Integration

Intel devices benefit from specialized optimization through IPEX-LLM (Intel Extension for PyTorch for Large Language Models), which provides optimized inference for Intel CPUs, Arc GPUs, and integrated graphics.

```mermaid
graph TB
    subgraph "Intel Device Support"
        INTEL_CPU["Intel CPU Series<br/>Personal & Server/Workstation"]
        INTEL_ARC["Intel Arc GPU<br/>A770 and others"]  
        INTEL_IGPU["Intel Integrated GPU<br/>CPU graphics"]
        INTEL_OTHER["Other Intel Devices<br/>OpenVINO compatible"]
    end
    
    subgraph "Optimization Frameworks"
        IPEX_LLM["IPEX-LLM<br/>ipex_llm.transformers.AutoModel"]
        OPENVINO["OpenVINO<br/>Intel inference acceleration"]
        PYTORCH_EXT["Intel PyTorch Extension<br/>Arc GPU development"]
    end
    
    subgraph "Implementation Files"
        API_SERVER["api_server.py<br/>Intel-optimized API"]
        WEB_DEMO["chatglm3_web_demo.py<br/>Streamlit interface"]
        GENERATE["generate.py<br/>CLI inference"]
        INFER["chatglm3_infer.py<br/>Basic inference"]
    end
    
    INTEL_CPU --> IPEX_LLM
    INTEL_ARC --> IPEX_LLM
    INTEL_IGPU --> IPEX_LLM
    INTEL_OTHER --> OPENVINO
    
    IPEX_LLM --> API_SERVER
    IPEX_LLM --> WEB_DEMO
    IPEX_LLM --> GENERATE
    IPEX_LLM --> INFER
```

### IPEX-LLM Model Loading

The Intel-optimized loading process uses `ipex_llm.transformers.AutoModel` with 4-bit quantization by default:

```python
from ipex_llm.transformers import AutoModel

# Intel-optimized loading with 4-bit quantization
model = AutoModel.from_pretrained(MODEL_PATH,
                                  load_in_4bit=True,
                                  trust_remote_code=True)
```

This approach is implemented across multiple Intel demo files, including the API server and web interfaces.

### Intel Device Categories

| Hardware Type | Optimization Framework | Memory Requirements | Performance Characteristics |
|---------------|----------------------|-------------------|---------------------------|
| Intel CPU Series | IPEX-LLM | Variable | CPU-optimized inference |
| Intel Arc GPU | IPEX-LLM, PyTorch Extension | Reduced via quantization | GPU acceleration |
| Intel Integrated GPU | IPEX-LLM | Shared system memory | Moderate acceleration |
| Intel Accelerators | OpenVINO | Hardware-dependent | Specialized inference |

Sources: [Intel_device_demo/README.md:5-15](), [Intel_device_demo/ipex_llm_cpu_demo/api_server.py:524-531](), [Intel_device_demo/ipex_llm_cpu_demo/chatglm3_web_demo.py:34-41]()

## Mac/Apple Silicon Deployment

### MPS Backend Configuration

Mac systems with Apple Silicon or AMD GPUs can utilize the Metal Performance Shaders (MPS) backend for GPU acceleration. This requires PyTorch-Nightly with the correct version format (2.x.x.dev2023xxxx).

```python
# Mac MPS deployment
model = AutoModel.from_pretrained("your local path", trust_remote_code=True).to('mps')
```

### Memory Considerations for Mac

Mac deployment requires careful memory management:

- **Half-precision model**: ~13GB memory requirement
- **Insufficient memory scenarios**: Virtual memory usage causes significant slowdown
- **Recommended configuration**: 16GB+ physical memory for optimal performance

The Mac deployment path only supports local model loading, requiring pre-downloaded model files rather than automatic downloading from model hubs.

Sources: [DEPLOYMENT.md:20-29](), [DEPLOYMENT_en.md:21-31]()

## Multi-GPU Deployment Strategies

### Model Parallelism Implementation

For scenarios where individual GPU memory is insufficient for the complete model, ChatGLM3 supports model parallelism across multiple GPUs using the `load_model_on_gpus` utility function.

```python
from utils import load_model_on_gpus

# Multi-GPU deployment with even distribution
model = load_model_on_gpus("THUDM/chatglm3-6b", num_gpus=2)
```

### Multi-GPU Configuration Options

```mermaid
graph TB
    subgraph "Multi-GPU Loading"
        UTILS_FUNC["utils.load_model_on_gpus()"]
        NUM_GPUS["num_gpus parameter"]
        DEVICE_MAP["device_map parameter"]
    end
    
    subgraph "Distribution Strategies"
        EVEN_SPLIT["Even Distribution<br/>Default behavior"]
        CUSTOM_MAP["Custom Distribution<br/>Manual device_map"]
    end
    
    subgraph "Requirements"
        ACCELERATE["accelerate library<br/>pip install accelerate"]
        MULTI_GPU_HW["Multiple GPU Hardware"]
    end
    
    UTILS_FUNC --> NUM_GPUS
    UTILS_FUNC --> DEVICE_MAP
    
    NUM_GPUS --> EVEN_SPLIT
    DEVICE_MAP --> CUSTOM_MAP
    
    ACCELERATE --> UTILS_FUNC
    MULTI_GPU_HW --> UTILS_FUNC
```

The multi-GPU deployment requires the `accelerate` library and supports both automatic even distribution and manual device mapping for custom memory allocation strategies.

Sources: [DEPLOYMENT.md:31-39](), [DEPLOYMENT_en.md:33-42]()

## Quantization Strategies

### Quantization Methods

ChatGLM3 supports multiple quantization approaches for memory optimization:

| Quantization Type | Memory Reduction | Performance Impact | Implementation |
|------------------|-----------------|-------------------|----------------|
| 4-bit Standard | ~75% reduction | Minimal quality loss | `.quantize(4)` |
| 4-bit IPEX-LLM | Optimized for Intel | Intel-optimized performance | `load_in_4bit=True` |
| 8-bit | ~50% reduction | Negligible quality loss | `.quantize(8)` |

### Hardware-Specific Quantization

Different hardware platforms utilize distinct quantization implementations:

- **CUDA GPUs**: Standard PyTorch quantization via `.quantize(4)`
- **Intel Hardware**: IPEX-LLM quantization via `load_in_4bit=True`
- **CPU**: Float precision typically used, quantization available

The choice of quantization method depends on the target hardware and available optimization frameworks.

Sources: [DEPLOYMENT.md:4-11](), [Intel_device_demo/ipex_llm_cpu_demo/generate.py:27-33](), [Intel_device_demo/ipex_llm_cpu_demo/api_server.py:526-528]()

## Hardware-Specific API Server Deployment

### Intel-Optimized API Server

The Intel device demo includes a specialized API server implementation that leverages IPEX-LLM optimizations:

```python
# Intel API server model initialization
tokenizer = AutoTokenizer.from_pretrained(TOKENIZER_PATH, trust_remote_code=True)
model = AutoModel.from_pretrained(MODEL_PATH,
                                  load_in_4bit=True,
                                  trust_remote_code=True)
```

This implementation in `Intel_device_demo/ipex_llm_cpu_demo/api_server.py` provides OpenAI-compatible endpoints with Intel hardware optimizations.

### Environment Configuration

Hardware-specific deployments utilize environment variables for configuration:

- `MODEL_PATH`: Model location (default: "THUDM/chatglm3-6b")
- `TOKENIZER_PATH`: Tokenizer location (defaults to MODEL_PATH)
- `EMBEDDING_PATH`: Embedding model path for Intel deployments

Sources: [Intel_device_demo/ipex_llm_cpu_demo/api_server.py:51-56](), [Intel_device_demo/ipex_llm_cpu_demo/api_server.py:524-531]()

---

# Page: Development and Contributing

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yaml](.github/ISSUE_TEMPLATE/bug_report.yaml)
- [.github/ISSUE_TEMPLATE/feature-request.yaml](.github/ISSUE_TEMPLATE/feature-request.yaml)
- [.github/PULL_REQUEST_TEMPLATE/pr_template.md](.github/PULL_REQUEST_TEMPLATE/pr_template.md)
- [.gitignore](.gitignore)

</details>



This document provides comprehensive guidance for developers who want to contribute to, extend, or understand the internal architecture of the ChatGLM3 project. It covers repository structure, contribution workflows, development setup, and the underlying code organization patterns used throughout the codebase.

For information about deploying ChatGLM3 in production environments, see [Deployment and Production](#7). For details about the internal system architecture and design patterns, see [System Architecture and Internal Design](#8.2).

## Repository Structure and Organization

The ChatGLM3 repository follows a modular structure that separates core functionality, demonstrations, fine-tuning capabilities, and deployment configurations. Understanding this organization is essential for effective contribution.

### Core Repository Layout

```mermaid
graph TB
    subgraph "Root Directory Structure"
        ROOT["/"]
        API["api/"]
        BASIC_DEMO["basic_demo/"]
        COMPOSITE_DEMO["composite_demo/"]
        FINETUNE_DEMO["finetune_demo/"]
        OPENAI_API_DEMO["openai_api_demo/"]
        TOOLS["tools/"]
        DOCKER["docker/"]
        GITHUB[".github/"]
    end
    
    subgraph "API Server Components"
        API_SERVER["api_server.py"]
        API_UTILS["utils.py"]
        API_CLIENT["client.py"]
    end
    
    subgraph "Demo Applications"
        CLI_DEMO["cli_demo.py"]
        WEB_DEMO["web_demo.py"]
        GRADIO_DEMO["web_demo_gradio.py"]
        STREAMLIT_DEMO["web_demo_streamlit.py"]
    end
    
    subgraph "Fine-tuning Infrastructure"
        FINETUNE_HF["finetune_hf.py"]
        CONFIGS["configs/"]
        INFERENCE_HF["inference_hf.py"]
        DATA_MANAGER["data_manager.py"]
    end
    
    subgraph "GitHub Workflows"
        PR_TEMPLATE["PULL_REQUEST_TEMPLATE/"]
        ISSUE_TEMPLATES["ISSUE_TEMPLATE/"]
        BUG_REPORT["bug_report.yaml"]
        FEATURE_REQUEST["feature-request.yaml"]
    end
    
    ROOT --> API
    ROOT --> BASIC_DEMO
    ROOT --> COMPOSITE_DEMO
    ROOT --> FINETUNE_DEMO
    ROOT --> OPENAI_API_DEMO
    ROOT --> TOOLS
    ROOT --> DOCKER
    ROOT --> GITHUB
    
    API --> API_SERVER
    API --> API_UTILS
    API --> API_CLIENT
    
    BASIC_DEMO --> CLI_DEMO
    BASIC_DEMO --> WEB_DEMO
    BASIC_DEMO --> GRADIO_DEMO
    BASIC_DEMO --> STREAMLIT_DEMO
    
    FINETUNE_DEMO --> FINETUNE_HF
    FINETUNE_DEMO --> CONFIGS
    FINETUNE_DEMO --> INFERENCE_HF
    FINETUNE_DEMO --> DATA_MANAGER
    
    GITHUB --> PR_TEMPLATE
    GITHUB --> ISSUE_TEMPLATES
    ISSUE_TEMPLATES --> BUG_REPORT
    ISSUE_TEMPLATES --> FEATURE_REQUEST
```

**Sources:** [.gitignore:1-11](), [.github/PULL_REQUEST_TEMPLATE/pr_template.md:1-34](), [.github/ISSUE_TEMPLATE/bug_report.yaml:1-77](), [.github/ISSUE_TEMPLATE/feature-request.yaml:1-34]()

### Development Environment Setup

The repository includes specific files and directories that are excluded from version control to maintain a clean development environment.

| Directory/Pattern | Purpose | Development Impact |
|------------------|---------|-------------------|
| `__pycache__` | Python bytecode cache | Automatically generated during execution |
| `finetune_demo/output` | Training outputs and checkpoints | Generated during fine-tuning processes |
| `finetune_demo/data` | Training datasets | Downloaded or generated data files |
| `finetune_demo/formatted_data` | Processed training data | Converted conversation format data |
| `ToolAlpaca/` | External tool dataset | Third-party data integration |
| `AdvertiseGen/` | Advertisement generation dataset | Domain-specific training data |

**Sources:** [.gitignore:1-11]()

## Contributing Workflow and Guidelines

The project implements a structured contribution process with specific templates and validation requirements to ensure code quality and project relevance.

### Pull Request Process

```mermaid
graph LR
    subgraph "Contribution Lifecycle"
        IDEA["Feature Idea or Bug Fix"]
        ISSUE["GitHub Issue Creation"]
        DISCUSSION["Community Discussion"]
        DEVELOPMENT["Code Development"]
        PR_CREATION["Pull Request Creation"]
        REVIEW["Code Review Process"]
        MERGE["Merge to Main Branch"]
    end
    
    subgraph "PR Template Requirements"
        GUIDELINES_CHECK["Read Contributor Guidelines"]
        ISSUE_LINK["Link to GitHub Issue"]
        DOCS_UPDATE["Update Documentation"]
        TESTS_WRITTEN["Write Required Tests"]
        SINGLE_ISSUE["Address Single Issue Only"]
    end
    
    subgraph "Quality Gates"
        RELEVANCE_CHECK["Project Relevance Check"]
        DUPLICATION_CHECK["Avoid Duplicate PRs"]
        IMPROVEMENT_DESC["Clear Improvement Description"]
        TYPE_SEPARATION["Separate Different Issue Types"]
    end
    
    IDEA --> ISSUE
    ISSUE --> DISCUSSION
    DISCUSSION --> DEVELOPMENT
    DEVELOPMENT --> PR_CREATION
    PR_CREATION --> GUIDELINES_CHECK
    PR_CREATION --> ISSUE_LINK
    PR_CREATION --> DOCS_UPDATE
    PR_CREATION --> TESTS_WRITTEN
    PR_CREATION --> SINGLE_ISSUE
    
    GUIDELINES_CHECK --> REVIEW
    ISSUE_LINK --> REVIEW
    DOCS_UPDATE --> REVIEW
    TESTS_WRITTEN --> REVIEW
    SINGLE_ISSUE --> REVIEW
    
    REVIEW --> RELEVANCE_CHECK
    REVIEW --> DUPLICATION_CHECK
    REVIEW --> IMPROVEMENT_DESC
    REVIEW --> TYPE_SEPARATION
    
    RELEVANCE_CHECK --> MERGE
    DUPLICATION_CHECK --> MERGE
    IMPROVEMENT_DESC --> MERGE
    TYPE_SEPARATION --> MERGE
```

**Sources:** [.github/PULL_REQUEST_TEMPLATE/pr_template.md:1-34]()

### Contribution Guidelines

The project enforces specific standards for pull requests to maintain code quality and project coherence:

#### Required Checklist Items
- Read the Contributor Guidelines Pull Request section
- Obtain discussion/approval via GitHub issue or forum with linked reference
- Update documentation to reflect changes
- Write comprehensive tests for new functionality
- Address only one issue per pull request

#### Prohibited Pull Request Types
1. **Vague Improvement Proposals** - PRs without clear improvement descriptions
2. **Multi-Issue Combinations** - Multiple unrelated issues in single PR
3. **Duplicate Submissions** - PRs highly similar to existing submissions

**Sources:** [.github/PULL_REQUEST_TEMPLATE/pr_template.md:14-26]()

## Issue Reporting and Feature Requests

The project provides structured templates for different types of contributions, ensuring comprehensive information collection for effective issue resolution.

### Bug Report Structure

```mermaid
graph TB
    subgraph "Bug Report Components"
        SYSTEM_INFO["System Information"]
        MAINTAINER_TAG["Maintainer Tagging"]
        ISSUE_TYPE["Issue Type Classification"]
        REPRODUCTION["Reproduction Steps"]
        EXPECTED_BEHAVIOR["Expected Behavior"]
    end
    
    subgraph "System Information Requirements"
        CUDA_VERSION["CUDA Version"]
        TRANSFORMERS_VERSION["Transformers Version"]
        PYTHON_VERSION["Python Version"]
        OS_INFO["Operating System"]
        HARDWARE_INFO["Hardware Information"]
    end
    
    subgraph "Demo-Specific Maintainers"
        FINETUNE_LEAD["@Btlmd - finetune_demo"]
        LANGCHAIN_LEAD["@yincf - langchain_demo"]
        COMPOSITE_LEAD["@abmfy - composite_demo"]
        GENERAL_MAINTAINER["General Maintainer Assignment"]
    end
    
    subgraph "Issue Classification"
        OFFICIAL_SCRIPTS["Official Example Scripts"]
        MODIFIED_SCRIPTS["Modified Scripts and Tasks"]
    end
    
    SYSTEM_INFO --> CUDA_VERSION
    SYSTEM_INFO --> TRANSFORMERS_VERSION
    SYSTEM_INFO --> PYTHON_VERSION
    SYSTEM_INFO --> OS_INFO
    SYSTEM_INFO --> HARDWARE_INFO
    
    MAINTAINER_TAG --> FINETUNE_LEAD
    MAINTAINER_TAG --> LANGCHAIN_LEAD
    MAINTAINER_TAG --> COMPOSITE_LEAD
    MAINTAINER_TAG --> GENERAL_MAINTAINER
    
    ISSUE_TYPE --> OFFICIAL_SCRIPTS
    ISSUE_TYPE --> MODIFIED_SCRIPTS
```

**Sources:** [.github/ISSUE_TEMPLATE/bug_report.yaml:1-77]()

### Feature Request Process

Feature requests require structured information to evaluate implementation feasibility and project alignment:

| Component | Requirements | Purpose |
|-----------|-------------|---------|
| **Feature Description** | Brief functional proposal with paper/code links | Technical feasibility assessment |
| **Motivation** | Clear justification with GitHub issue links | Project alignment verification |
| **Contribution Plan** | PR links or assistance offers | Implementation planning |

**Sources:** [.github/ISSUE_TEMPLATE/feature-request.yaml:1-34]()

## Development Environment Configuration

### File Organization Patterns

The repository follows consistent patterns for organizing development artifacts and maintaining clean separation between core functionality and generated content.

```mermaid
graph TD
    subgraph "Generated Content Management"
        OUTPUT_DIR["finetune_demo/output/"]
        DATA_DIR["finetune_demo/data/"]
        FORMATTED_DIR["finetune_demo/formatted_data/"]
        CACHE_DIR["__pycache__/"]
    end
    
    subgraph "External Dependencies"
        TOOL_ALPACA["ToolAlpaca/"]
        ADVERTISE_GEN["AdvertiseGen/"]
        COMPRESSED_FILES["*.gz"]
    end
    
    subgraph "Development Artifacts"
        IDE_CONFIG["*.idea"]
        OS_FILES[".DS_Store"]
        PYTHON_CACHE["Python Bytecode"]
    end
    
    subgraph "Version Control Exclusions"
        GITIGNORE[".gitignore"]
        EXCLUDED_PATTERNS["Exclusion Patterns"]
    end
    
    GITIGNORE --> EXCLUDED_PATTERNS
    EXCLUDED_PATTERNS --> OUTPUT_DIR
    EXCLUDED_PATTERNS --> DATA_DIR
    EXCLUDED_PATTERNS --> FORMATTED_DIR
    EXCLUDED_PATTERNS --> CACHE_DIR
    EXCLUDED_PATTERNS --> TOOL_ALPACA
    EXCLUDED_PATTERNS --> ADVERTISE_GEN
    EXCLUDED_PATTERNS --> COMPRESSED_FILES
    EXCLUDED_PATTERNS --> IDE_CONFIG
    EXCLUDED_PATTERNS --> OS_FILES
    EXCLUDED_PATTERNS --> PYTHON_CACHE
```

**Sources:** [.gitignore:1-11]()

### Code Organization Principles

The ChatGLM3 codebase follows specific organizational principles that developers should understand when contributing:

1. **Modular Demo Structure** - Each demo type (`basic_demo`, `composite_demo`, `finetune_demo`) maintains independent functionality
2. **API Separation** - Server and client components are clearly separated in the `api/` directory
3. **Configuration Management** - Training configurations are centralized in `configs/` directories
4. **Tool Integration** - External tools and utilities are organized in dedicated `tools/` directories

### Development Workflow Integration

For effective contribution, developers should follow these integration patterns:

1. **Local Development Setup** - Configure environment to respect `.gitignore` patterns
2. **Testing Protocol** - Ensure all demo components function independently
3. **Documentation Updates** - Maintain consistency with existing documentation patterns
4. **Code Quality Standards** - Follow established patterns for error handling and API design

The project maintainers provide specific guidance for different subsystem contributions, with designated experts for fine-tuning, LangChain integration, and composite demo functionality.

**Sources:** [.github/ISSUE_TEMPLATE/bug_report.yaml:28-35]()

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yaml](.github/ISSUE_TEMPLATE/bug_report.yaml)
- [.github/ISSUE_TEMPLATE/feature-request.yaml](.github/ISSUE_TEMPLATE/feature-request.yaml)
- [.github/PULL_REQUEST_TEMPLATE/pr_template.md](.github/PULL_REQUEST_TEMPLATE/pr_template.md)
- [MODEL_LICENSE](MODEL_LICENSE)
- [resources/WECHAT.md](resources/WECHAT.md)
- [resources/cli-demo.png](resources/cli-demo.png)
- [resources/web-demo.gif](resources/web-demo.gif)
- [resources/web-demo2.gif](resources/web-demo2.gif)
- [resources/web-demo2.png](resources/web-demo2.png)

</details>



This document provides comprehensive guidelines for contributing to the ChatGLM3 project. It covers the contribution workflow, development standards, and legal requirements that all contributors must follow. For information about system architecture and internal design, see [System Architecture and Internal Design](#8.2).

## Contribution Overview

The ChatGLM3 project welcomes contributions in multiple forms including bug reports, feature requests, code improvements, documentation updates, and community support. All contributions are managed through GitHub's issue and pull request systems with specific templates and review processes.

```mermaid
graph TD
    A["Contributor"] --> B{"Contribution Type"}
    B --> C["Bug Report"]
    B --> D["Feature Request"] 
    B --> E["Code Contribution"]
    B --> F["Documentation Update"]
    
    C --> G["bug_report.yaml Template"]
    D --> H["feature-request.yaml Template"]
    E --> I["Fork Repository"]
    F --> I
    
    G --> J["Issue Review"]
    H --> J
    I --> K["Development Work"]
    K --> L["Pull Request"]
    L --> M["pr_template.md Template"]
    M --> N["Code Review"]
    N --> O["Testing & CI"]
    O --> P{"Approved?"}
    P -->|Yes| Q["Merge"]
    P -->|No| R["Revisions Required"]
    R --> K
    
    J --> S["Maintainer Assignment"]
    S --> T["Issue Resolution"]
```

**Contribution Workflow**

Sources: [.github/PULL_REQUEST_TEMPLATE/pr_template.md:1-34](), [.github/ISSUE_TEMPLATE/bug_report.yaml:1-77](), [.github/ISSUE_TEMPLATE/feature-request.yaml:1-34]()

## Issue Reporting Guidelines

### Bug Reports

Bug reports must use the structured template in [.github/ISSUE_TEMPLATE/bug_report.yaml:1-77]() and include the following required information:

| Field | Required | Description |
|-------|----------|-------------|
| System Info | ✅ | CUDA version, Transformers version, Python version, OS, hardware details |
| Reproduction Steps | ✅ | Minimal code example, error messages, stack traces |
| Expected Behavior | ✅ | Clear description of expected outcome |
| Who Can Help | ❌ | Optional tagging of relevant maintainers |

#### Maintainer Assignments

The project has designated maintainers for specific subsystems:

```mermaid
graph LR
    A["Bug Reports"] --> B{"Subsystem"}
    B --> C["finetune_demo"]
    B --> D["langchain_demo"] 
    B --> E["composite_demo"]
    B --> F["Other Components"]
    
    C --> G["@Btlmd"]
    D --> H["@yincf"]
    E --> I["@abmfy"]
    F --> J["General Maintainers"]
```

**Bug Report Routing by Component**

Sources: [.github/ISSUE_TEMPLATE/bug_report.yaml:28-35]()

### Feature Requests

Feature requests must include:
- **Feature Description**: Brief summary with links to relevant papers/code
- **Motivation**: Rationale and relationship to existing issues
- **Contribution Plan**: PR links or other assistance offered

Sources: [.github/ISSUE_TEMPLATE/feature-request.yaml:5-34]()

## Pull Request Guidelines

### PR Requirements Checklist

All pull requests must satisfy the checklist in [.github/PULL_REQUEST_TEMPLATE/pr_template.md:29-34]():

```mermaid
graph TD
    A["Pull Request Submission"] --> B["Contributor Guidelines Review"]
    B --> C["GitHub Issue Discussion"]
    C --> D["Documentation Updates"]
    D --> E["Test Coverage"]
    E --> F["Single Issue Focus"]
    F --> G["PR Review Process"]
    
    G --> H{"All Checks Pass?"}
    H -->|No| I["Rejection/Closure"]
    H -->|Yes| J["Merge Approval"]
```

**PR Validation Workflow**

### Prohibited PR Types

PRs will be closed or rejected if they:
- Lack improvement descriptions [.github/PULL_REQUEST_TEMPLATE/pr_template.md:18-26]()
- Combine multiple unrelated issues in one PR
- Duplicate existing PRs without justification

### Code Quality Standards

Contributors must ensure:
- **Targeted Changes**: PRs should address specific, single issues
- **Documentation Updates**: All code changes require corresponding documentation updates
- **Test Coverage**: New functionality requires comprehensive test cases
- **Issue Linkage**: PRs must reference relevant GitHub issues or forum discussions

Sources: [.github/PULL_REQUEST_TEMPLATE/pr_template.md:4-12]()

## Development Setup and Workflow

### Repository Structure for Contributors

```mermaid
graph TD
    A["ChatGLM3 Repository"] --> B["Core Components"]
    A --> C["Demo Applications"]
    A --> D["Configuration Files"]
    A --> E["Development Tools"]
    
    B --> F["basic_demo/"]
    B --> G["finetune_demo/"]
    B --> H["composite_demo/"]
    
    C --> I["cli_demo.py"]
    C --> J["web_demo.py"]
    C --> K["api_server.py"]
    
    D --> L["configs/"]
    D --> M[".github/"]
    
    E --> N["requirements.txt"]
    E --> O["Dockerfile"]
    E --> P["docker-compose.yml"]
```

**Key Development Areas**

### Testing Requirements

Contributors must provide test coverage for:
- New features and functionality
- Bug fixes with regression tests  
- API compatibility changes
- Configuration modifications

### Documentation Standards

All code contributions require:
- **Inline Documentation**: Comprehensive docstrings for functions and classes
- **README Updates**: Changes to setup or usage instructions
- **API Documentation**: Updates to public interfaces
- **Example Code**: Working examples for new features

Sources: [.github/PULL_REQUEST_TEMPLATE/pr_template.md:32-33]()

## Legal and Licensing Requirements

### ChatGLM3-6B License Compliance

All contributors must comply with the ChatGLM3-6B License terms defined in [MODEL_LICENSE:1-69]():

| Usage Type | Requirements |
|------------|--------------|
| Academic Research | Free use permitted |
| Commercial Use | Registration required at [registration portal](https://open.bigmodel.cn/mla/form) |
| Military/Illegal | Prohibited |
| Derivative Works | Must include license notice |

### Restricted Activities

Contributors and users are prohibited from:
- Military or illegal purposes [MODEL_LICENSE:18]()
- Activities endangering national security [MODEL_LICENSE:20]()
- Infringement of intellectual property rights [MODEL_LICENSE:20]()
- Violations of applicable laws and regulations [MODEL_LICENSE:22]()

### License Distribution

All derivative works must include the copyright notice and license statement from [MODEL_LICENSE:14]() in substantial portions of the software.

Sources: [MODEL_LICENSE:1-69]()

## Communication and Community Standards

### Discussion Channels

- **GitHub Issues**: Technical discussions and bug reports
- **GitHub Discussions**: Feature planning and community questions
- **Pull Request Reviews**: Code-specific feedback and improvements

### Response Expectations

- **Bug Reports**: Maintainers review within 48-72 hours
- **Feature Requests**: Discussion period before implementation approval
- **Pull Requests**: Initial review within one week of submission

### Code of Conduct

Contributors should:
- Focus on single, well-defined improvements per PR
- Provide clear, technical descriptions of changes
- Respond constructively to review feedback
- Follow established project conventions and standards

Sources: [.github/PULL_REQUEST_TEMPLATE/pr_template.md:1-34](), [.github/ISSUE_TEMPLATE/bug_report.yaml:1-77](), [.github/ISSUE_TEMPLATE/feature-request.yaml:1-34]()

---

# Page: System Architecture and Internal Design

# System Architecture and Internal Design

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [basic_demo/cli_demo.py](basic_demo/cli_demo.py)
- [composite_demo/client.py](composite_demo/client.py)

</details>



This document provides a detailed examination of ChatGLM3's internal architecture, code organization patterns, and system design principles. It covers the structural relationships between components, data flow patterns, and extension mechanisms used throughout the codebase.

For deployment and production considerations, see [Deployment and Production](#7). For API usage patterns, see [API Server and Client Systems](#3). For model interaction basics, see [Core Architecture](#2).

## Repository Structure and Module Organization

The ChatGLM3 repository follows a modular architecture with clear separation of concerns across different functional domains.

### Primary Module Structure

```mermaid
graph TB
    subgraph "Repository Root"
        ROOT["/"]
    end
    
    subgraph "Demo Applications"
        BASIC_DEMO["basic_demo/"]
        COMPOSITE_DEMO["composite_demo/"]
        WEB_DEMO["web_demo/"]
        CLI_DEMO["cli_demo/"]
        OPENAI_DEMO["openai_api_demo/"]
        OPENVINO_DEMO["intel_device_demo/"]
    end
    
    subgraph "Core Systems"
        API_SERVER["openai_api_server/"]
        FINETUNE["finetune_demo/"]
        LANGCHAIN["langchain_demo/"]
        TOOLS["tools/"]
    end
    
    subgraph "Configuration"
        DOCKER["docker/"]
        CONFIGS["configs/"]
        REQUIREMENTS["requirements/"]
    end
    
    subgraph "Documentation"
        README["README.md"]
        ASSETS["assets/"]
    end
    
    ROOT --> BASIC_DEMO
    ROOT --> COMPOSITE_DEMO
    ROOT --> WEB_DEMO
    ROOT --> CLI_DEMO
    ROOT --> OPENAI_DEMO
    ROOT --> OPENVINO_DEMO
    ROOT --> API_SERVER
    ROOT --> FINETUNE
    ROOT --> LANGCHAIN
    ROOT --> TOOLS
    ROOT --> DOCKER
    ROOT --> CONFIGS
    ROOT --> REQUIREMENTS
    ROOT --> README
    ROOT --> ASSETS
```

Sources: [.gitignore:1-11]()

### Component Interaction Patterns

The repository demonstrates several key architectural patterns for model interaction and system integration:

```mermaid
graph LR
    subgraph "Model Loading Patterns"
        AutoModel["AutoModel.from_pretrained()"]
        AutoTokenizer["AutoTokenizer.from_pretrained()"]
        AutoConfig["AutoConfig.from_pretrained()"]
        PEFTModel["AutoPeftModelForCausalLM"]
    end
    
    subgraph "Interaction Methods"
        StreamChat["model.stream_chat()"]
        Chat["model.chat()"]
        Generate["model.generate()"]
        StreamGenerate["model.stream_generate()"]
    end
    
    subgraph "Client Abstractions"
        HFClient["HFClient"]
        ClientProtocol["Client Protocol"]
        APIClient["API Client"]
    end
    
    subgraph "Configuration Management"
        ModelPath["MODEL_PATH env var"]
        TokenizerPath["TOKENIZER_PATH env var"]
        PTPath["PT_PATH env var"]
        PreSeqLen["PRE_SEQ_LEN env var"]
    end
    
    AutoModel --> StreamChat
    AutoModel --> Chat
    AutoModel --> Generate
    AutoModel --> StreamGenerate
    AutoTokenizer --> StreamChat
    AutoTokenizer --> Chat
    
    StreamChat --> HFClient
    Chat --> HFClient
    HFClient --> ClientProtocol
    ClientProtocol --> APIClient
    
    ModelPath --> AutoModel
    TokenizerPath --> AutoTokenizer
    PTPath --> AutoConfig
    PreSeqLen --> AutoConfig
```

Sources: [composite_demo/client.py:125-154](), [basic_demo/cli_demo.py:5-11]()

## Core Model Interaction Architecture

The system implements a layered architecture for model interactions with consistent patterns across different usage scenarios.

### Model Initialization and Configuration

```mermaid
flowchart TD
    subgraph "Environment Configuration"
        MODEL_PATH["MODEL_PATH='THUDM/chatglm3-6b'"]
        TOKENIZER_PATH["TOKENIZER_PATH=MODEL_PATH"]
        PT_PATH["PT_PATH=None"]
        PRE_SEQ_LEN["PRE_SEQ_LEN=128"]
    end
    
    subgraph "Conditional Loading Logic"
        CheckPT["if pt_checkpoint exists"]
        LoadConfig["AutoConfig.from_pretrained()"]
        LoadPTModel["AutoModel with config"]
        LoadStdModel["AutoModel standard"]
        LoadPTState["torch.load() PT weights"]
        ApplyPTState["prefix_encoder.load_state_dict()"]
    end
    
    subgraph "Model Components"
        TokenizerInst["tokenizer instance"]
        ModelInst["model instance"]
        DeviceMap["device_map='auto'"]
        TrustCode["trust_remote_code=True"]
    end
    
    MODEL_PATH --> TokenizerInst
    TOKENIZER_PATH --> TokenizerInst
    MODEL_PATH --> CheckPT
    PT_PATH --> CheckPT
    PRE_SEQ_LEN --> LoadConfig
    
    CheckPT -->|exists| LoadConfig
    CheckPT -->|not exists| LoadStdModel
    LoadConfig --> LoadPTModel
    LoadPTModel --> LoadPTState
    LoadPTState --> ApplyPTState
    
    LoadStdModel --> ModelInst
    ApplyPTState --> ModelInst
    
    DeviceMap --> ModelInst
    TrustCode --> ModelInst
    TrustCode --> TokenizerInst
```

Sources: [composite_demo/client.py:18-21](), [composite_demo/client.py:126-154](), [basic_demo/cli_demo.py:5-11]()

### Streaming Generation Pipeline

The streaming generation system implements a sophisticated pipeline with logits processing and state management:

```mermaid
sequenceDiagram
    participant Client
    participant HFClient
    participant stream_chat
    participant Model
    participant Tokenizer
    
    Client->>HFClient: generate_stream(system, tools, history)
    HFClient->>HFClient: build chat_history from Conversation objects
    HFClient->>stream_chat: call with model, tokenizer, query
    
    stream_chat->>stream_chat: create InvalidScoreLogitsProcessor
    stream_chat->>stream_chat: setup LogitsProcessorList
    stream_chat->>Tokenizer: build_chat_input(query, history, role)
    stream_chat->>Model: stream_generate(**inputs, **gen_kwargs)
    
    loop for each token
        Model->>stream_chat: yield token outputs
        stream_chat->>Tokenizer: decode(outputs)
        stream_chat->>HFClient: yield response, new_history
        HFClient->>Client: yield TextGenerationStreamResponse
    end
```

Sources: [composite_demo/client.py:155-198](), [composite_demo/client.py:40-123]()

### Logits Processing and Safety

The system implements custom logits processing to handle edge cases and ensure stable generation:

```mermaid
graph TB
    subgraph "LogitsProcessor Pipeline"
        InputIds["input_ids: torch.LongTensor"]
        Scores["scores: torch.FloatTensor"]
        InvalidProcessor["InvalidScoreLogitsProcessor"]
        CheckNaN["torch.isnan(scores).any()"]
        CheckInf["torch.isinf(scores).any()"]
        ZeroScores["scores.zero_()"]
        SetFallback["scores[..., 5] = 5e4"]
        ReturnScores["return scores"]
    end
    
    subgraph "Generation Parameters"
        MaxTokens["max_new_tokens"]
        DoSample["do_sample"]
        TopP["top_p"]
        Temperature["temperature"]
        RepetitionPenalty["repetition_penalty"]
        LengthPenalty["length_penalty"]
        NumBeams["num_beams"]
    end
    
    subgraph "Stopping Conditions"
        EOSTokenId["tokenizer.eos_token_id"]
        UserToken["tokenizer.get_command('<|user|>')"]
        ObsToken["tokenizer.get_command('<|observation|>')"]
    end
    
    InputIds --> InvalidProcessor
    Scores --> InvalidProcessor
    InvalidProcessor --> CheckNaN
    InvalidProcessor --> CheckInf
    CheckNaN -->|true| ZeroScores
    CheckInf -->|true| ZeroScores
    ZeroScores --> SetFallback
    SetFallback --> ReturnScores
    CheckNaN -->|false| ReturnScores
    CheckInf -->|false| ReturnScores
    
    MaxTokens --> InvalidProcessor
    DoSample --> InvalidProcessor
    TopP --> InvalidProcessor
    Temperature --> InvalidProcessor
    RepetitionPenalty --> InvalidProcessor
    LengthPenalty --> InvalidProcessor
    NumBeams --> InvalidProcessor
    
    EOSTokenId --> InvalidProcessor
    UserToken --> InvalidProcessor
    ObsToken --> InvalidProcessor
```

Sources: [composite_demo/client.py:54-81]()

## Client-Server Architecture Patterns

The codebase implements multiple client patterns that provide different levels of abstraction for model interaction.

### Client Protocol and Implementation

```mermaid
classDiagram
    class Client {
        <<interface>>
        +generate_stream(system, tools, history, **parameters) Iterable[TextGenerationStreamResponse]
    }
    
    class HFClient {
        -model_path: str
        -tokenizer: AutoTokenizer
        -model: AutoModel
        +__init__(model_path, tokenizer_path, pt_checkpoint)
        +generate_stream(system, tools, history, **parameters)
    }
    
    class TextGenerationStreamResponse {
        +generated_text: str
        +token: Token
    }
    
    class Token {
        +id: int
        +logprob: float
        +text: str
        +special: bool
    }
    
    class Conversation {
        +role: str
        +content: str
    }
    
    Client <|-- HFClient
    HFClient --> TextGenerationStreamResponse
    TextGenerationStreamResponse --> Token
    HFClient --> Conversation
```

Sources: [composite_demo/client.py:30-38](), [composite_demo/client.py:125-198]()

### Caching and Resource Management

The system uses Streamlit's caching mechanism for efficient resource management:

```mermaid
graph TB
    subgraph "Resource Management"
        CacheDecorator["@st.cache_resource"]
        GetClient["get_client()"]
        ClientInstance["HFClient instance"]
        ModelLoading["AutoModel.from_pretrained()"]
        TokenizerLoading["AutoTokenizer.from_pretrained()"]
    end
    
    subgraph "Environment Variables"
        MODEL_PATH_ENV["MODEL_PATH env"]
        TOKENIZER_PATH_ENV["TOKENIZER_PATH env"]
        PT_PATH_ENV["PT_PATH env"]
        PRE_SEQ_LEN_ENV["PRE_SEQ_LEN env"]
    end
    
    subgraph "Device Management"
        DeviceMap["device_map='auto'"]
        CUDACheck["CUDA availability"]
        QuantizationOpt["quantization options"]
    end
    
    CacheDecorator --> GetClient
    GetClient --> ClientInstance
    ClientInstance --> ModelLoading
    ClientInstance --> TokenizerLoading
    
    MODEL_PATH_ENV --> ModelLoading
    TOKENIZER_PATH_ENV --> TokenizerLoading
    PT_PATH_ENV --> ModelLoading
    PRE_SEQ_LEN_ENV --> ModelLoading
    
    DeviceMap --> ModelLoading
    CUDACheck --> DeviceMap
    QuantizationOpt --> ModelLoading
```

Sources: [composite_demo/client.py:24-27](), [composite_demo/client.py:18-21]()

## Configuration and Environment Management

The system uses environment variables extensively for configuration management, providing flexibility while maintaining sensible defaults.

### Environment Variable Patterns

| Variable | Default Value | Purpose | Usage Pattern |
|----------|---------------|---------|---------------|
| `MODEL_PATH` | `'THUDM/chatglm3-6b'` | Model identifier/path | Used in `AutoModel.from_pretrained()` |
| `TOKENIZER_PATH` | `MODEL_PATH` | Tokenizer path | Used in `AutoTokenizer.from_pretrained()` |
| `PT_PATH` | `None` | P-Tuning v2 checkpoint path | Conditional loading logic |
| `PRE_SEQ_LEN` | `128` | Prefix sequence length | P-Tuning v2 configuration |

Sources: [composite_demo/client.py:18-21](), [basic_demo/cli_demo.py:5-6]()

### Model Loading Decision Tree

```mermaid
flowchart TD
    Start["Start Model Loading"]
    CheckPTPath["PT_PATH exists?"]
    CheckPTFile["os.path.exists(pt_checkpoint)?"]
    LoadConfig["Load AutoConfig with pre_seq_len"]
    LoadModelWithConfig["Load AutoModel with config"]
    LoadPTWeights["Load pytorch_model.bin"]
    ProcessPTWeights["Process prefix_encoder weights"]
    ApplyPTWeights["Apply to model.transformer.prefix_encoder"]
    LoadStandardModel["Load standard AutoModel"]
    EvaluationMode["Set model to .eval()"]
    
    Start --> CheckPTPath
    CheckPTPath -->|Yes| CheckPTFile
    CheckPTPath -->|No| LoadStandardModel
    CheckPTFile -->|Yes| LoadConfig
    CheckPTFile -->|No| LoadStandardModel
    LoadConfig --> LoadModelWithConfig
    LoadModelWithConfig --> LoadPTWeights
    LoadPTWeights --> ProcessPTWeights
    ProcessPTWeights --> ApplyPTWeights
    ApplyPTWeights --> EvaluationMode
    LoadStandardModel --> EvaluationMode
```

Sources: [composite_demo/client.py:130-154]()

## Extension and Integration Patterns

The codebase demonstrates several patterns for extending functionality and integrating with external systems.

### Tool Integration Architecture

The system supports dynamic tool integration through a structured conversation format:

```mermaid
graph TB
    subgraph "Tool Integration Flow"
        SystemPrompt["system prompt"]
        ToolPrompt["TOOL_PROMPT constant"]
        ToolsArray["tools: list[dict]"]
        ChatHistory["chat_history formation"]
        ConversationHistory["history: list[Conversation]"]
        RoleExtraction["role.removeprefix('<|').removesuffix('|>')"]
        ContentExtraction["conversation.content"]
    end
    
    subgraph "Message Processing"
        SystemMessage["{'role': 'system', 'content': system}"]
        ToolsField["{'tools': tools}"]
        UserMessage["{'role': 'user', 'content': query}"]
        AssistantMessage["{'role': 'assistant', 'content': response}"]
    end
    
    SystemPrompt --> SystemMessage
    ToolPrompt --> SystemMessage
    ToolsArray --> ToolsField
    ConversationHistory --> RoleExtraction
    ConversationHistory --> ContentExtraction
    RoleExtraction --> UserMessage
    RoleExtraction --> AssistantMessage
    ContentExtraction --> UserMessage
    ContentExtraction --> AssistantMessage
    
    SystemMessage --> ChatHistory
    ToolsField --> ChatHistory
    UserMessage --> ChatHistory
    AssistantMessage --> ChatHistory
```

Sources: [composite_demo/client.py:16](), [composite_demo/client.py:162-177]()

### Conversation Object Pattern

The system uses a structured approach to conversation management:

```mermaid
classDiagram
    class Conversation {
        +role: str
        +content: str
    }
    
    class ConversationProcessor {
        +process_role(conversation: Conversation): str
        +process_content(conversation: Conversation): str
        +build_chat_history(history: list[Conversation]): list[dict]
    }
    
    ConversationProcessor --> Conversation
    
    note for Conversation "Role format: '<|role|>'\nSupports user, assistant, system, observation"
    note for ConversationProcessor "Strips '<|' prefix and '|>' suffix from roles"
```

Sources: [composite_demo/client.py:170-177]()

This architecture provides a clean separation between the conversation data structure and the processing logic, enabling flexible integration with different chat formats and external systems.