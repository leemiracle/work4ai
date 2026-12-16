# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/locales/zh_CN/LC_MESSAGES/run_locally/mlx-lm.po](docs/locales/zh_CN/LC_MESSAGES/run_locally/mlx-lm.po)

</details>



This document provides a comprehensive introduction to the Qwen3 system, covering its model architecture, deployment options, core capabilities, and integration patterns. Qwen3 is a family of large language models that supports both traditional instruction-following and advanced reasoning through thinking modes, with extensive tooling for deployment across various platforms and hardware configurations.

For specific implementation details on running models locally, see [Local Execution with llama.cpp](#4.1) and [Local Execution with Ollama](#4.2). For production deployment scenarios, see [Deployment and Serving](#5). For function calling and agent workflows, see [Function Calling and Tool Use](#4.3).

## Model Architecture and Variants

Qwen3 consists of multiple model families with different architectural approaches and capabilities. The system supports both dense and Mixture-of-Experts (MoE) architectures across various parameter scales.

### Qwen3 Model Family Structure

```mermaid
graph TB
    subgraph "Qwen3-2507 Series"
        INSTRUCT_2507["Qwen3-Instruct-2507<br/>Non-thinking Mode"]
        THINKING_2507["Qwen3-Thinking-2507<br/>Reasoning Mode"]
    end
    
    subgraph "Model Sizes"
        SIZE_235B["235B-A22B<br/>MoE Architecture"]
        SIZE_30B["30B-A3B<br/>MoE Architecture"]  
        SIZE_4B["4B<br/>Dense Architecture"]
        SIZE_8B["8B<br/>Dense Architecture"]
    end
    
    subgraph "Core Components"
        TOKENIZER["AutoTokenizer<br/>apply_chat_template()"]
        MODEL["AutoModelForCausalLM<br/>generate()"]
        CHAT_TEMPLATE["Chat Template<br/>thinking/non-thinking"]
    end
    
    INSTRUCT_2507 --> SIZE_235B
    INSTRUCT_2507 --> SIZE_30B
    INSTRUCT_2507 --> SIZE_4B
    
    THINKING_2507 --> SIZE_235B
    THINKING_2507 --> SIZE_30B
    THINKING_2507 --> SIZE_4B
    
    SIZE_235B --> TOKENIZER
    SIZE_30B --> MODEL
    SIZE_4B --> CHAT_TEMPLATE
    
    SIZE_8B --> TOKENIZER
```

**Sources:** [README.md:28-43](), [README.md:92-133](), [README.md:136-191]()

The Qwen3-Instruct-2507 variants focus on general-purpose instruction following without thinking content generation, while Qwen3-Thinking-2507 variants include explicit reasoning through `` blocks for complex problem-solving scenarios.

## Core Capabilities

### Thinking Mode Architecture

```mermaid
flowchart TD
    INPUT["User Input"] --> CHAT_TEMPLATE["tokenizer.apply_chat_template()"]
    CHAT_TEMPLATE --> MODE_CHECK{"Model Type"}
    
    MODE_CHECK -->|Instruct-2507| DIRECT_GEN["Direct Generation<br/>max_new_tokens=16384"]
    MODE_CHECK -->|Thinking-2507| THINK_GEN["Thinking Generation<br/>max_new_tokens=32768"]
    
    THINK_GEN --> PARSE_THINK["Parse thinking content<br/>token_id 151668 (</think>)"]
    PARSE_THINK --> EXTRACT_CONTENT["Extract final response<br/>after </think> tag"]
    
    DIRECT_GEN --> OUTPUT["Final Response"]
    EXTRACT_CONTENT --> OUTPUT
    
    subgraph "Legacy Qwen3 (Hybrid Mode)"
        LEGACY_INPUT["User Input"] --> ENABLE_THINKING{"enable_thinking parameter"}
        ENABLE_THINKING -->|False| NO_THINK["Non-thinking Mode"]
        ENABLE_THINKING -->|True| THINK_MODE["Thinking Mode"]
    end
```

**Sources:** [README.md:172-191](), [README.md:195-204]()

### Function Calling and Tool Integration

The system supports comprehensive tool use capabilities through multiple integration patterns:

```mermaid
graph TB
    subgraph "Tool Use Protocols"
        HERMES_XML["Hermes-style<br/>XML Format"]
        OPENAI_TOOLS["OpenAI Tools<br/>JSON Schema"]
        MCP_CONFIG["MCP Configuration<br/>Tool Definitions"]
    end
    
    subgraph "Integration Frameworks"
        QWEN_AGENT["Qwen-Agent<br/>github.com/QwenLM/Qwen-Agent"]
        LANGCHAIN["LangChain<br/>RAG & Chains"]
        LLAMAINDEX["LlamaIndex<br/>Document Retrieval"]
    end
    
    subgraph "Deployment Backends"
        TRANSFORMERS_TOOLS["Direct Transformers<br/>Python Integration"]
        VLLM_TOOLS["vLLM Server<br/>--enable-auto-tool-choice"]
        SGLANG_TOOLS["SGLang Server<br/>--reasoning-parser"]
        LLAMACPP_TOOLS["llama.cpp<br/>--reasoning-format deepseek"]
        OLLAMA_TOOLS["Ollama<br/>Tool Use Support"]
    end
    
    HERMES_XML --> QWEN_AGENT
    OPENAI_TOOLS --> LANGCHAIN
    MCP_CONFIG --> LLAMAINDEX
    
    QWEN_AGENT --> TRANSFORMERS_TOOLS
    LANGCHAIN --> VLLM_TOOLS
    LLAMAINDEX --> SGLANG_TOOLS
    
    TRANSFORMERS_TOOLS --> LLAMACPP_TOOLS
    VLLM_TOOLS --> OLLAMA_TOOLS
```

**Sources:** [README.md:383-388](), [README.md:328-330](), [README.md:353-355]()

## Deployment Ecosystem

### Local Execution Options

```mermaid
graph TB
    subgraph "Direct Library Usage"
        TRANSFORMERS["transformers>=4.51.0<br/>AutoModelForCausalLM"]
        MODELSCOPE["ModelScope<br/>China Alternative"]
    end
    
    subgraph "Optimized Local Engines"
        LLAMACPP["llama.cpp>=b5401<br/>./llama-cli, ./llama-server"]
        OLLAMA["Ollama>=v0.9.0<br/>ollama serve, ollama run"]
        MLX["mlx-lm>=0.24.0<br/>Apple Silicon"]
        EXECUTORCH["ExecuTorch<br/>Mobile/Edge Devices"]
        MNN["Alibaba MNN<br/>Mobile Optimization"]
    end
    
    subgraph "Model Formats"
        GGUF["GGUF Format<br/>Quantized Models"]
        MLX_FORMAT["MLX Format<br/>Apple Silicon"]
        PYTORCH["PyTorch Format<br/>Standard Checkpoints"]
    end
    
    TRANSFORMERS --> PYTORCH
    LLAMACPP --> GGUF
    OLLAMA --> GGUF
    MLX --> MLX_FORMAT
    
    EXECUTORCH --> PYTORCH
    MNN --> PYTORCH
```

**Sources:** [README.md:215-238](), [README.md:239-274](), [README.md:287-297]()

### Production Serving Infrastructure

```mermaid
graph TB
    subgraph "High-Performance Serving"
        SGLANG["SGLang>=0.4.6.post1<br/>sglang.launch_server"]
        VLLM["vLLM>=0.9.0<br/>vllm serve"]
        TENSORRT["TensorRT-LLM>=0.20.0rc3<br/>trtllm-serve"]
    end
    
    subgraph "API Standards"
        OPENAI_API["OpenAI Compatible API<br/>/v1/chat/completions"]
        REASONING_API["Reasoning Extensions<br/>reasoning_content field"]
    end
    
    subgraph "Configuration Parameters"
        CONTEXT_LENGTH["--context-length 262144<br/>--max-model-len 262144"]
        REASONING_PARSER["--reasoning-parser deepseek-r1<br/>--reasoning-parser qwen3"]
        ENABLE_REASONING["--enable-reasoning<br/>--enable-auto-tool-choice"]
    end
    
    SGLANG --> OPENAI_API
    VLLM --> OPENAI_API
    TENSORRT --> OPENAI_API
    
    OPENAI_API --> REASONING_API
    
    CONTEXT_LENGTH --> SGLANG
    REASONING_PARSER --> VLLM
    ENABLE_REASONING --> TENSORRT
```

**Sources:** [README.md:306-364](), [README.md:312-330](), [README.md:332-355]()

## Integration and Application Framework

### Multi-Platform Deployment Architecture

```mermaid
flowchart LR
    subgraph "Cloud Deployment"
        SKYPILOT["SkyPilot<br/>Multi-cloud Orchestration"]
        DSTACK["dstack<br/>Auto-scaling"]
        ALIBABA_CLOUD["Alibaba Cloud<br/>Model Studio"]
    end
    
    subgraph "Specialized Hardware"
        GCU["GCU Support<br/>GraphCore Units"]
        ASCEND["Ascend NPUs<br/>MindIE Platform"]
        NVIDIA["NVIDIA GPUs<br/>TensorRT-LLM"]
        APPLE_SILICON["Apple Silicon<br/>MLX-LM"]
    end
    
    subgraph "Development Tools"
        BENCHMARKS["Speed Benchmarking<br/>Performance Testing"]
        EVALUATION["Evaluation Framework<br/>ARC-AGI & Others"]
        QUANTIZATION["Model Optimization<br/>GPTQ, AWQ, GGUF"]
    end
    
    SKYPILOT --> NVIDIA
    DSTACK --> ASCEND
    ALIBABA_CLOUD --> GCU
    
    APPLE_SILICON --> BENCHMARKS
    NVIDIA --> EVALUATION
    GCU --> QUANTIZATION
```

**Sources:** [README.md:299-304](), [README.md:365-368](), [README.md:83-84]()

### Training and Fine-tuning Ecosystem

The Qwen3 system integrates with multiple training frameworks for model customization and fine-tuning:

| Framework | Purpose | Key Features |
|-----------|---------|--------------|
| **Axolotl** | Fine-tuning | SFT, DPO, GRPO support |
| **LLaMA-Factory** | Training Pipeline | Comprehensive training suite |
| **Swift (MS-SWIFT)** | ModelScope Integration | China-optimized training |
| **UnSloth** | Efficient Training | Memory-optimized fine-tuning |

**Sources:** [README.md:390-393]()

## System Integration Points

The Qwen3 ecosystem provides multiple entry points for different use cases:

- **Direct Integration**: Through `transformers` library with `AutoModelForCausalLM` and `AutoTokenizer` classes
- **API Servers**: OpenAI-compatible endpoints via SGLang, vLLM, and TensorRT-LLM
- **Local Tools**: Command-line interfaces through llama.cpp and Ollama platforms  
- **Agent Frameworks**: Integration with Qwen-Agent, LangChain, and LlamaIndex for complex workflows
- **Mobile/Edge**: Deployment through ExecuTorch and MNN for resource-constrained environments

**Sources:** [README.md:87-191](), [README.md:215-297](), [README.md:306-378](), [README.md:381-393]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/locales/zh_CN/LC_MESSAGES/training/verl.po](docs/locales/zh_CN/LC_MESSAGES/training/verl.po)
- [docs/source/getting_started/quickstart.md](docs/source/getting_started/quickstart.md)

</details>



This document provides essential quick start guides and basic usage examples to help you begin using Qwen3 models. It covers the three main model variants, local usage with Transformers, API serving setup, and key concepts like thinking modes and function calling.

For more detailed demo applications and function calling examples, see [Demo Applications and Basic Usage](#2.1). For production deployment scenarios, see [Deployment and Serving](#5).

## Model Variants Overview

Qwen3 comes in three distinct variants, each optimized for different use cases:

### Qwen3 Model Architecture

```mermaid
graph TB
    subgraph "Qwen3 Model Family"
        QWEN3_BASE[Qwen3-8B<br/>Base Model] --> HYBRID[Qwen3 Hybrid Mode<br/>enable_thinking parameter]
        QWEN3_235B[Qwen3-235B-A22B] --> INSTRUCT_2507[Qwen3-235B-A22B-Instruct-2507<br/>Non-thinking Only]
        QWEN3_235B --> THINKING_2507[Qwen3-235B-A22B-Thinking-2507<br/>Thinking Only]
    end
    
    subgraph "Thinking Modes"
        NO_THINK[Non-thinking Mode<br/>Direct responses]
        THINK_MODE[Thinking Mode<br/>Reasoning with think blocks]
        ADAPTIVE[Adaptive Mode<br/>Switches based on complexity]
    end
    
    subgraph "Usage Patterns"
        DIRECT[AutoModelForCausalLM.from_pretrained]
        API_SERVE[vLLM/SGLang API Server]
        TRANSFORMERS[Transformers Pipeline]
    end
    
    INSTRUCT_2507 --> NO_THINK
    THINKING_2507 --> THINK_MODE
    HYBRID --> ADAPTIVE
    HYBRID --> NO_THINK
    HYBRID --> THINK_MODE
    
    NO_THINK --> DIRECT
    THINK_MODE --> DIRECT
    ADAPTIVE --> DIRECT
    
    NO_THINK --> API_SERVE
    THINK_MODE --> API_SERVE
    ADAPTIVE --> API_SERVE
```

**Sources:** [docs/source/getting_started/quickstart.md:17-228]()

| Model Variant | Thinking Support | Use Case | Key Features |
|---------------|-----------------|----------|-------------|
| Qwen3-Instruct-2507 | Non-thinking only | Fast inference, production APIs | No `` blocks, optimized responses |
| Qwen3-Thinking-2507 | Thinking only | Complex reasoning tasks | Always generates reasoning blocks |
| Qwen3 (Hybrid) | Both modes | Flexible applications | Switches between modes via `enable_thinking` |

## Quick Start with Transformers

### Installation Requirements

- `transformers>=4.51.0`
- Python 3.10 or higher
- PyTorch 2.6 or higher

### Basic Model Loading Pattern

```mermaid
flowchart LR
    START["User Input"] --> TOKENIZER["AutoTokenizer.from_pretrained()"]
    TOKENIZER --> TEMPLATE["apply_chat_template()"]
    TEMPLATE --> MODEL["AutoModelForCausalLM.from_pretrained()"]
    MODEL --> GENERATE["model.generate()"]
    GENERATE --> DECODE["tokenizer.decode()"]
    DECODE --> PARSE["Parse thinking content"]
    PARSE --> OUTPUT["Final response"]
    
    subgraph "Model Variants"
        INSTRUCT["Qwen3-Instruct-2507"]
        THINKING["Qwen3-Thinking-2507"] 
        HYBRID["Qwen3-8B"]
    end
    
    MODEL --> INSTRUCT
    MODEL --> THINKING
    MODEL --> HYBRID
```

**Sources:** [docs/source/getting_started/quickstart.md:27-62, 89-133, 151-198]()

### Thinking Content Parsing

All Qwen3 models that support thinking mode use a consistent token-based parsing approach:

```mermaid
graph TD
    TOKENS["Generated Token IDs"] --> SEARCH["Search for token 151668<br/>(closing </think> tag)"]
    SEARCH --> FOUND{Token Found?}
    FOUND -->|Yes| SPLIT["Split at </think> position"]
    FOUND -->|No| NO_THINK["No thinking content"]
    SPLIT --> THINK_PART["Thinking content<br/>(before </think>)"]
    SPLIT --> RESPONSE_PART["Response content<br/>(after </think>)"]
    THINK_PART --> DECODE_THINK["tokenizer.decode(thinking_ids)"]
    RESPONSE_PART --> DECODE_RESP["tokenizer.decode(response_ids)"]
```

**Sources:** [docs/source/getting_started/quickstart.md:121-133, 186-198]()

## API Serving Setup

### Server Configuration

Qwen3 models can be served via OpenAI-compatible APIs using either SGLang or vLLM:

```mermaid
graph TB
    subgraph "Serving Frameworks"
        SGLANG["SGLang Server<br/>sglang.launch_server"]
        VLLM["vLLM Server<br/>vllm serve"]
    end
    
    subgraph "Model-Specific Parameters"
        INSTRUCT_PARAMS["Qwen3-Instruct-2507<br/>No special reasoning params"]
        THINKING_PARAMS["Qwen3-Thinking-2507<br/>--reasoning-parser deepseek_r1"]
        HYBRID_PARAMS["Qwen3 Hybrid<br/>--reasoning-parser qwen3"]
    end
    
    subgraph "API Endpoints"
        CHAT_API["/v1/chat/completions<br/>OpenAI Compatible"]
    end
    
    SGLANG --> INSTRUCT_PARAMS
    SGLANG --> THINKING_PARAMS  
    SGLANG --> HYBRID_PARAMS
    VLLM --> INSTRUCT_PARAMS
    VLLM --> THINKING_PARAMS
    VLLM --> HYBRID_PARAMS
    
    INSTRUCT_PARAMS --> CHAT_API
    THINKING_PARAMS --> CHAT_API
    HYBRID_PARAMS --> CHAT_API
```

**Sources:** [docs/source/getting_started/quickstart.md:258-324]()

### API Parameter Configuration

| Parameter | Qwen3-Instruct-2507 | Qwen3-Thinking-2507 | Qwen3 Hybrid |
|-----------|-------------------|---------------------|-------------|
| `temperature` | 0.7 | 0.6 | 0.6 (thinking), 0.7 (non-thinking) |
| `top_p` | 0.8 | 0.95 | 0.95 (thinking), 0.8 (non-thinking) |
| `top_k` | 20 | 20 | 20 |
| `max_tokens` | 16384 | 32768 | 32768 (thinking), 8192 (non-thinking) |

**Sources:** [docs/source/getting_started/quickstart.md:350-566]()

## Key Concepts

### Thinking Budget Control

Qwen3 supports thinking budget control to limit reasoning token usage:

```mermaid
flowchart TD
    INPUT["User prompt"] --> FIRST_GEN["First generation<br/>(up to budget limit)"]
    FIRST_GEN --> CHECK_END{Generation<br/>ended?}
    CHECK_END -->|Yes| PARSE["Parse final output"]
    CHECK_END -->|No| CHECK_THINK{Thinking<br/>finished?}
    CHECK_THINK -->|Yes| SECOND_GEN["Continue generation"]
    CHECK_THINK -->|No| EARLY_STOP["Add early stopping prompt<br/>'limited time by user'"]
    EARLY_STOP --> SECOND_GEN
    SECOND_GEN --> PARSE
    PARSE --> OUTPUT["Final response"]
```

**Sources:** [docs/source/getting_started/quickstart.md:574-677]()

The thinking budget implementation uses token ID `151668` (the `</think>` closing tag) and `151645` (the `<|im_end|>` token) for parsing logic.

### Mode Switching Mechanisms

Qwen3 hybrid models support two switching approaches:

| Switch Type | Implementation | Code Location |
|-------------|----------------|---------------|
| Hard Switch | `enable_thinking=False` in `apply_chat_template()` | [docs/source/getting_started/quickstart.md:175, 211]() |
| Soft Switch | `/think` or `/no_think` in user messages | [docs/source/getting_started/quickstart.md:217-219]() |
| API Switch | `chat_template_kwargs: {"enable_thinking": false}` | [docs/source/getting_started/quickstart.md:529, 561]() |

## Model Hub Locations

Qwen3 models are available from multiple sources:

- **Hugging Face**: [Qwen3 collection](https://huggingface.co/collections/Qwen/qwen3-67dd247413f0e2e4f653967f)
- **ModelScope**: [Qwen3 collection](https://www.modelscope.cn/collections/Qwen3-9743180bdc6b48)

For ModelScope usage, simply replace the import statement: `from modelscope import AutoModelForCausalLM, AutoTokenizer`

**Sources:** [docs/source/getting_started/quickstart.md:6-7, 234-244]()

## Next Steps

After completing this quick start:

- Explore [Demo Applications and Basic Usage](#2.1) for concrete examples and function calling
- Review [Model Architecture and Core Concepts](#3) for deeper understanding of tokenization and chat templates  
- Check [Deployment and Serving](#5) for production deployment scenarios
- See [Framework Integration and Applications](#7) for building applications with Qwen3

**Sources:** [docs/source/getting_started/quickstart.md:678-682]()

---

# Page: Demo Applications and Basic Usage

# Demo Applications and Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README.md](docs/README.md)
- [docs/source/framework/function_call.md](docs/source/framework/function_call.md)
- [examples/demo/cli_demo.py](examples/demo/cli_demo.py)
- [examples/demo/web_demo.py](examples/demo/web_demo.py)

</details>



This document covers the demo applications and basic usage patterns provided in the Qwen3 repository for getting started with the models. It focuses on the interactive command-line and web-based demo applications that demonstrate core model capabilities and provide examples of how to integrate Qwen3 models into applications.

For comprehensive deployment options and production serving, see [Deployment and Serving](#4). For advanced usage patterns including function calling and thinking mode control, see [Inference and Usage](#3).

## Demo Applications Overview

The Qwen3 repository provides two main demo applications that showcase basic model interaction patterns and serve as starting points for development. These demos demonstrate conversation management, streaming generation, and thinking mode control.

```mermaid
graph TB
    subgraph "Demo Applications"
        CLI["cli_demo.py<br/>Command-Line Interface"]
        WEB["web_demo.py<br/>Web Interface"]
    end
    
    subgraph "Core Components"
        TOKENIZER["AutoTokenizer<br/>from_pretrained()"]
        MODEL["AutoModelForCausalLM<br/>from_pretrained()"]
        STREAMER["TextIteratorStreamer<br/>Streaming generation"]
    end
    
    subgraph "User Interfaces"
        TERMINAL["Terminal<br/>Interactive CLI"]
        GRADIO["Gradio WebUI<br/>Browser interface"]
    end
    
    subgraph "Model Interaction"
        CHAT["_chat_stream()<br/>Conversation handling"]
        TEMPLATE["apply_chat_template()<br/>Message formatting"]
        GENERATE["model.generate()<br/>Text generation"]
    end
    
    CLI --> TOKENIZER
    CLI --> MODEL
    CLI --> STREAMER
    CLI --> TERMINAL
    
    WEB --> TOKENIZER
    WEB --> MODEL
    WEB --> STREAMER
    WEB --> GRADIO
    
    TOKENIZER --> TEMPLATE
    MODEL --> GENERATE
    STREAMER --> CHAT
    
    CHAT --> TEMPLATE
    CHAT --> GENERATE
    
    style CLI fill:#f9f9f9,stroke:#333,stroke-width:2px
    style WEB fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Demo Applications Architecture**

Sources: [examples/demo/cli_demo.py:1-298](), [examples/demo/web_demo.py:1-207]()

## Command-Line Demo

The CLI demo provides an interactive terminal-based interface for conversing with Qwen3 models. It includes a comprehensive command system for controlling generation parameters and managing conversation state.

### Core Components

The CLI demo is built around several key functions that handle model loading, conversation management, and command processing:

```mermaid
graph TD
    subgraph "CLI Demo Flow"
        MAIN["main()<br/>Entry point"]
        SETUP["_setup_readline()<br/>Tab completion"]
        LOAD["_load_model_tokenizer()<br/>Model initialization"]
        INPUT["_get_input()<br/>User input handling"]
        CMD["Command Processing<br/>:help, :exit, :conf, etc."]
        CHAT["_chat_stream()<br/>Generation streaming"]
    end
    
    subgraph "Command System"
        HELP[":help / :h<br/>Show commands"]
        EXIT[":exit / :quit / :q<br/>Exit demo"]
        CLEAR[":clear / :cl<br/>Clear screen"]
        HISTORY[":history / :his<br/>Show conversation"]
        SEED[":seed<br/>Set random seed"]
        CONF[":conf<br/>Generation config"]
    end
    
    subgraph "Generation Control"
        GENCONFIG["generation_config<br/>Model parameters"]
        CONVERSATION["conversation[]<br/>Message history"]
        STREAMER["TextIteratorStreamer<br/>Real-time output"]
    end
    
    MAIN --> SETUP
    MAIN --> LOAD
    MAIN --> INPUT
    INPUT --> CMD
    INPUT --> CHAT
    
    CMD --> HELP
    CMD --> EXIT
    CMD --> CLEAR
    CMD --> HISTORY
    CMD --> SEED
    CMD --> CONF
    
    CHAT --> GENCONFIG
    CHAT --> CONVERSATION
    CHAT --> STREAMER
    
    CONF --> GENCONFIG
    HISTORY --> CONVERSATION
```

**CLI Demo Command Processing Flow**

The command system recognizes commands starting with `:` and processes them through a centralized handler [examples/demo/cli_demo.py:202-275](). Available commands include:

| Command | Function | Description |
|---------|----------|-------------|
| `:help`, `:h` | Display help | Show available commands and usage |
| `:exit`, `:quit`, `:q` | Exit demo | Terminate the application |
| `:clear`, `:cl` | Clear screen | Reset display and garbage collect |
| `:clear-history`, `:clh` | Clear history | Remove conversation history |
| `:history`, `:his` | Show history | Display conversation history |
| `:seed` | Manage seed | Show or set random seed |
| `:conf` | Configure generation | View or modify generation parameters |
| `:reset-conf` | Reset configuration | Restore default generation settings |

Sources: [examples/demo/cli_demo.py:29-57](), [examples/demo/cli_demo.py:202-275]()

### Model Loading and Configuration

The demo uses a standardized model loading pattern that supports both CPU and GPU inference:

```mermaid
graph LR
    subgraph "Model Loading Process"
        ARGS["args.checkpoint_path<br/>DEFAULT_CKPT_PATH"]
        TOKENIZER_LOAD["AutoTokenizer.from_pretrained()<br/>resume_download=True"]
        DEVICE["Device Selection<br/>cpu_only flag"]
        MODEL_LOAD["AutoModelForCausalLM.from_pretrained()<br/>torch_dtype='auto'"]
        CONFIG["generation_config<br/>max_new_tokens=2048"]
    end
    
    ARGS --> TOKENIZER_LOAD
    ARGS --> DEVICE
    DEVICE --> MODEL_LOAD
    MODEL_LOAD --> CONFIG
    
    TOKENIZER_LOAD --> MODEL_LOAD
```

**Model Loading Pipeline**

The `_load_model_tokenizer()` function [examples/demo/cli_demo.py:83-102]() handles model initialization with automatic device mapping and configures generation parameters suitable for chat applications.

Sources: [examples/demo/cli_demo.py:83-102](), [examples/demo/cli_demo.py:19]()

### Conversation Management

The chat functionality implements streaming generation with conversation history management:

```mermaid
graph TD
    subgraph "Conversation Processing"
        HISTORY["history[]<br/>Previous exchanges"]
        QUERY["Current query<br/>User input"]
        CONV["conversation[]<br/>Role-content pairs"]
        TEMPLATE["tokenizer.apply_chat_template()<br/>ChatML formatting"]
        TOKENIZE["tokenizer()<br/>return_tensors='pt'"]
        STREAM["TextIteratorStreamer<br/>Real-time output"]
        GENERATE["model.generate()<br/>Threading"]
    end
    
    HISTORY --> CONV
    QUERY --> CONV
    CONV --> TEMPLATE
    TEMPLATE --> TOKENIZE
    TOKENIZE --> GENERATE
    GENERATE --> STREAM
    
    STREAM --> HISTORY
```

**Chat Stream Processing**

The `_chat_stream()` function [examples/demo/cli_demo.py:143-167]() converts conversation history into the proper message format and manages streaming generation through a separate thread.

Sources: [examples/demo/cli_demo.py:143-167](), [examples/demo/cli_demo.py:276-294]()

## Web Demo

The web demo provides a browser-based interface using Gradio, offering a more user-friendly way to interact with Qwen3 models with visual conversation history and clickable controls.

### Interface Components

```mermaid
graph TB
    subgraph "Gradio Interface"
        BLOCKS["gr.Blocks()<br/>Main container"]
        CHATBOT["gr.Chatbot()<br/>Conversation display"]
        TEXTBOX["gr.Textbox()<br/>User input"]
        BUTTONS["Button Controls<br/>Submit, Clear, Regenerate"]
        STATE["gr.State()<br/>Conversation history"]
    end
    
    subgraph "Event Handlers"
        PREDICT["predict()<br/>Handle user messages"]
        REGEN["regenerate()<br/>Retry last response"]
        RESET["reset_state()<br/>Clear conversation"]
        RESET_INPUT["reset_user_input()<br/>Clear input field"]
    end
    
    subgraph "Backend Processing"
        CHAT_STREAM["_chat_stream()<br/>Same as CLI demo"]
        MODEL_TOKENIZER["_load_model_tokenizer()<br/>Same loading logic"]
        GC["_gc()<br/>Memory cleanup"]
    end
    
    BLOCKS --> CHATBOT
    BLOCKS --> TEXTBOX
    BLOCKS --> BUTTONS
    BLOCKS --> STATE
    
    BUTTONS --> PREDICT
    BUTTONS --> REGEN
    BUTTONS --> RESET
    TEXTBOX --> RESET_INPUT
    
    PREDICT --> CHAT_STREAM
    REGEN --> CHAT_STREAM
    RESET --> GC
    
    CHAT_STREAM --> MODEL_TOKENIZER
```

**Web Demo Component Architecture**

The web interface uses the same core model interaction logic as the CLI demo but wraps it in a Gradio interface for browser access [examples/demo/web_demo.py:144-194]().

Sources: [examples/demo/web_demo.py:110-194](), [examples/demo/web_demo.py:54-74]()

### Event Handling

The web demo implements three main user interactions:

| Action | Handler | Function |
|--------|---------|----------|
| Submit Message | `predict()` | Process user input and generate response |
| Regenerate | `regenerate()` | Retry the last model response |
| Clear History | `reset_state()` | Clear conversation and free memory |

The `predict()` function [examples/demo/web_demo.py:111-125]() manages the conversation flow by updating the chatbot interface in real-time as tokens are generated.

Sources: [examples/demo/web_demo.py:111-143]()

## Basic Usage Patterns

Both demo applications demonstrate fundamental patterns for working with Qwen3 models that can be adapted for custom applications.

### Model Initialization Pattern

```mermaid
graph LR
    subgraph "Standard Initialization"
        PATH["Model Path<br/>Local or HF/MS Hub"]
        TOKENIZER["AutoTokenizer<br/>from_pretrained()"]
        MODEL["AutoModelForCausalLM<br/>from_pretrained()"]
        EVAL["model.eval()<br/>Inference mode"]
        CONFIG["generation_config<br/>Parameter setup"]
    end
    
    PATH --> TOKENIZER
    PATH --> MODEL
    MODEL --> EVAL
    EVAL --> CONFIG
```

**Standard Model Loading Pattern**

Both demos use identical model loading logic with support for automatic device mapping and CPU-only execution through command-line flags.

Sources: [examples/demo/cli_demo.py:83-102](), [examples/demo/web_demo.py:54-74]()

### Message Template Application

The demos show how to properly format conversations using the chat template system:

1. Convert conversation history to role-content message format [examples/demo/cli_demo.py:144-148]()
2. Apply chat template with generation prompt [examples/demo/cli_demo.py:149-153]()
3. Tokenize the formatted text [examples/demo/cli_demo.py:154]()
4. Generate response with streaming [examples/demo/cli_demo.py:155-167]()

### Configuration Management

The CLI demo demonstrates dynamic generation parameter control through the `:conf` command system [examples/demo/cli_demo.py:243-271](), allowing runtime modification of parameters like temperature, top_p, and max_new_tokens.

Sources: [examples/demo/cli_demo.py:243-271](), [examples/demo/cli_demo.py:188-190]()

## Integration with Core Framework

The demo applications serve as reference implementations showing how to integrate Qwen3 models with the Hugging Face Transformers framework and demonstrate key concepts that apply to broader usage scenarios.

```mermaid
graph TB
    subgraph "Framework Integration"
        TRANSFORMERS["transformers library<br/>AutoModel classes"]
        TOKENIZER_CLASS["AutoTokenizer<br/>Chat template support"]
        MODEL_CLASS["AutoModelForCausalLM<br/>Generation interface"]
        STREAMER_CLASS["TextIteratorStreamer<br/>Real-time output"]
    end
    
    subgraph "Qwen3 Features"
        THINKING["Thinking Mode<br/>enable_thinking parameter"]
        CHAT_TEMPLATE["ChatML Template<br/>Conversation formatting"]
        GENERATION["Streaming Generation<br/>Threading support"]
    end
    
    subgraph "Demo Applications"
        CLI_IMPL["cli_demo.py<br/>Terminal interface"]
        WEB_IMPL["web_demo.py<br/>Web interface"]
    end
    
    TRANSFORMERS --> TOKENIZER_CLASS
    TRANSFORMERS --> MODEL_CLASS
    TRANSFORMERS --> STREAMER_CLASS
    
    TOKENIZER_CLASS --> CHAT_TEMPLATE
    MODEL_CLASS --> GENERATION
    CHAT_TEMPLATE --> THINKING
    
    CLI_IMPL --> TRANSFORMERS
    WEB_IMPL --> TRANSFORMERS
    CLI_IMPL --> QWEN3_FEATURES
    WEB_IMPL --> QWEN3_FEATURES
```

**Framework Integration Overview**

The demos establish patterns for thinking mode control, streaming generation, and conversation management that can be extended for production applications requiring more sophisticated features.

Sources: [examples/demo/cli_demo.py:1-298](), [examples/demo/web_demo.py:1-207](), [docs/source/getting_started/quickstart.md:8-91]()

---

# Page: Model Architecture and Core Concepts

# Model Architecture and Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/locales/zh_CN/LC_MESSAGES/getting_started/concepts.po](docs/locales/zh_CN/LC_MESSAGES/getting_started/concepts.po)
- [docs/source/deployment/dstack.rst](docs/source/deployment/dstack.rst)
- [docs/source/getting_started/concepts.md](docs/source/getting_started/concepts.md)
- [docs/source/index.rst](docs/source/index.rst)

</details>



This document covers the core architectural concepts and design principles underlying the Qwen3 model family, including tokenization, chat templates, thinking modes, and model variants. For practical usage examples and deployment options, see [Getting Started](#2). For specific inference implementation details, see [Inference and Usage](#4).

## Model Family Overview

Qwen3 represents a significant evolution in the Qwen language model series, introducing hybrid thinking capabilities, mixture-of-experts architectures, and enhanced multilingual support across 119 languages and dialects.

### Model Variants and Naming

Qwen3 follows a systematic naming convention: `Qwen3[-size][-type][-date]` where:

- **Size notation**: Dense models use total parameters (e.g., `4B`, `32B`), while MoE models specify total and activated parameters (e.g., `30B-A3B`, `235B-A22B`)
- **Type indicators**:
  - `-Instruct`: Instruction-following models with predefined chat templates
  - `-Thinking`: Chain-of-thought models for complex reasoning
  - `-Base`: Pre-trained models without chat templates
  - No suffix: Hybrid models supporting both thinking and non-thinking modes
- **Date suffix**: Release date in YYYYMM format (e.g., `-2507`)

```mermaid
graph TB
    subgraph "Qwen3 Model Family"
        BASE["Qwen3-Base Models<br/>Pre-training Foundation"]
        INSTRUCT["Qwen3-Instruct Models<br/>Conversation & Tasks"]
        THINKING["Qwen3-Thinking Models<br/>Complex Reasoning"]
        HYBRID["Qwen3 Hybrid Models<br/>Dynamic Mode Switching"]
    end
    
    subgraph "Dense Model Sizes"
        DENSE_0_6B["Qwen3-0.6B"]
        DENSE_1_7B["Qwen3-1.7B"]  
        DENSE_4B["Qwen3-4B"]
        DENSE_8B["Qwen3-8B"]
        DENSE_14B["Qwen3-14B"]
        DENSE_32B["Qwen3-32B"]
    end
    
    subgraph "MoE Model Sizes"
        MOE_30B["Qwen3-30B-A3B<br/>30B total, 3B active"]
        MOE_235B["Qwen3-235B-A22B<br/>235B total, 22B active"]
    end
    
    subgraph "2507 Enhanced Models"
        INSTRUCT_2507["Qwen3-Instruct-2507<br/>256K context, enhanced alignment"]
        THINKING_2507["Qwen3-Thinking-2507<br/>256K context, advanced reasoning"]
    end
    
    BASE --> INSTRUCT
    BASE --> THINKING
    BASE --> HYBRID
    
    INSTRUCT --> DENSE_4B
    THINKING --> DENSE_32B
    HYBRID --> MOE_30B
    HYBRID --> MOE_235B
    
    INSTRUCT --> INSTRUCT_2507
    THINKING --> THINKING_2507
```

Sources: [docs/source/getting_started/concepts.md:23-30](), [docs/source/index.rst:15-46]()

### Architecture Fundamentals

Qwen3 models are causal language models (decoder-only transformers) designed for autoregressive text generation. They predict the next token based solely on preceding context, making them suitable for text completion and generation tasks.

```mermaid
graph LR
    subgraph "Causal Language Model Architecture"
        INPUT["Input Token Sequence<br/>[t1, t2, ..., tn]"]
        TOKENIZER["Qwen Tokenizer<br/>151,646 vocab size"]
        EMBEDDINGS["Token Embeddings<br/>+ Positional Encoding"]
        TRANSFORMER["Transformer Blocks<br/>Multi-Head Attention + FFN"]
        OUTPUT_HEAD["Output Head<br/>Logits over vocabulary"]
        GENERATION["Next Token Prediction<br/>tn+1"]
    end
    
    INPUT --> TOKENIZER
    TOKENIZER --> EMBEDDINGS
    EMBEDDINGS --> TRANSFORMER
    TRANSFORMER --> OUTPUT_HEAD
    OUTPUT_HEAD --> GENERATION
```

Sources: [docs/source/getting_started/concepts.md:182-190]()

## Tokenization System

Qwen3 employs Byte-level Byte Pair Encoding (BBPE) with a vocabulary of 151,646 tokens, ensuring no out-of-vocabulary issues across all supported languages.

### Byte-level BPE Implementation

The tokenization process begins by treating UTF-8 bytes as base tokens, then iteratively merges the most frequent token pairs to create an efficient subword vocabulary.

| Language | Tokens per Character |
|----------|---------------------|
| English  | 1 token ≈ 3-4 characters |
| Chinese  | 1 token ≈ 1.5-1.8 characters |

```mermaid
flowchart TD
    subgraph "Tokenization Pipeline"
        TEXT["Raw Text Input<br/>'Hello world tokenization'"]
        UTF8["UTF-8 Byte Encoding<br/>[72, 101, 108, 108, 111, 32, ...]"]
        BPE_MERGE["BPE Merging Process<br/>Frequent pair identification"]
        TOKENS["Subword Tokens<br/>['Hello', ' world', ' token', 'ization']"]
        VOCAB_LOOKUP["Vocabulary Lookup<br/>151,646 total tokens"]
        TOKEN_IDS["Token IDs<br/>[15496, 1879, 4037, 2734]"]
    end
    
    TEXT --> UTF8
    UTF8 --> BPE_MERGE
    BPE_MERGE --> TOKENS
    TOKENS --> VOCAB_LOOKUP
    VOCAB_LOOKUP --> TOKEN_IDS
```

Sources: [docs/source/getting_started/concepts.md:45-52]()

### Control Token System

Qwen3 uses specific control tokens to manage conversation flow, tool calls, and thinking processes:

| Token | Purpose | Usage Context |
|-------|---------|---------------|
| `<\|endoftext\|>` | Document boundary | Pre-training sequence separation |
| `<\|im_start\|>` | Turn beginning | Chat template role markers |
| `<\|im_end\|>` | Turn ending | Chat template role markers |
| `<tool_call>`, `</tool_call>` | Tool invocation | Function calling workflow |
| `` | Reasoning blocks | Thinking mode operation |

Sources: [docs/source/getting_started/concepts.md:54-70]()

## Chat Template Architecture

Qwen3 implements the ChatML (Chat Markup Language) format for structured conversations, using control tokens to delineate different roles and content types.

### Basic Chat Format

```mermaid
graph TD
    subgraph "ChatML Template Structure"
        SYSTEM_START["<|im_start|>system"]
        SYSTEM_CONTENT["System message content<br/>'You are a helpful assistant'"]
        SYSTEM_END["<|im_end|>"]
        
        USER_START["<|im_start|>user"]
        USER_CONTENT["User query content"]
        USER_END["<|im_end|>"]
        
        ASSISTANT_START["<|im_start|>assistant"]
        ASSISTANT_CONTENT["Model response content"]
        ASSISTANT_END["<|im_end|>"]
    end
    
    SYSTEM_START --> SYSTEM_CONTENT
    SYSTEM_CONTENT --> SYSTEM_END
    SYSTEM_END --> USER_START
    USER_START --> USER_CONTENT
    USER_CONTENT --> USER_END
    USER_END --> ASSISTANT_START
    ASSISTANT_START --> ASSISTANT_CONTENT
    ASSISTANT_CONTENT --> ASSISTANT_END
```

The template structure follows this pattern:
```text
<|im_start|>{{role}}
{{content}}<|im_end|>
```

Sources: [docs/source/getting_started/concepts.md:74-111]()

### Function Calling Template

Qwen3 supports tool integration using Hermes-style function calling with XML-structured tool definitions and responses:

```mermaid
flowchart TD
    subgraph "Function Calling Flow"
        TOOLS_DEF["<tools><br/>JSON Schema definitions<br/></tools>"]
        TOOL_CALL_START["<tool_call>"]
        FUNCTION_JSON["{'name': 'function_name',<br/>'arguments': {...}}"]
        TOOL_CALL_END["</tool_call>"]
        
        TOOL_RESP_START["<tool_response>"]
        FUNCTION_RESULT["Execution result data"]
        TOOL_RESP_END["</tool_response>"]
    end
    
    TOOLS_DEF --> TOOL_CALL_START
    TOOL_CALL_START --> FUNCTION_JSON
    FUNCTION_JSON --> TOOL_CALL_END
    TOOL_CALL_END --> TOOL_RESP_START
    TOOL_RESP_START --> FUNCTION_RESULT
    FUNCTION_RESULT --> TOOL_RESP_END
```

Sources: [docs/source/getting_started/concepts.md:113-161]()

## Thinking Mode Architecture

Qwen3's thinking mode enables chain-of-thought reasoning by using structured `"]
        RESPONSE["Final answer content"]
        ASSISTANT_END["<|im_end|>"]
    end
    
    USER_INPUT --> THINK_START
    THINK_START --> REASONING
    REASONING --> THINK_END
    THINK_END --> RESPONSE
    RESPONSE --> ASSISTANT_END
```

### Context Length Specifications

| Model Series | Context Length | Assistant Output Limit |
|-------------|----------------|------------------------|
| Qwen3 (thinking) | 32,768 tokens | 38,912 tokens |
| Qwen3 (non-thinking) | 32,768 tokens | 16,384 tokens |
| Qwen3-2507 (thinking) | 262,144 tokens | 81,920 tokens |
| Qwen3-2507 (instruct) | 262,144 tokens | 16,384 tokens |

Sources: [docs/source/getting_started/concepts.md:162-179](), [docs/source/getting_started/concepts.md:194-208]()

### Hybrid Mode Operation

Qwen3 hybrid models can dynamically switch between thinking and non-thinking modes within a single conversation, enabling efficient resource utilization based on query complexity.

```mermaid
stateDiagram-v2
    [*] --> NonThinking
    NonThinking --> Thinking: Complex reasoning needed
    Thinking --> NonThinking: Simple response sufficient
    NonThinking --> NonThinking: Continue efficient chat
    Thinking --> Thinking: Multi-step reasoning required
    
    state NonThinking {
        [*] --> DirectResponse
        DirectResponse --> [*]
    }
    
    state Thinking {
        [*] --> ThinkBlock
        ThinkBlock --> ReasoningProcess
        ReasoningProcess --> FinalAnswer
        FinalAnswer --> [*]
    }
```

Sources: [docs/source/index.rst:42-43]()

## Model Context and Generation Limits

Qwen3 models operate within specific context and generation constraints that depend on training configurations and model variants.

### Pre-training Configuration

During pre-training, documents are packed into sequences with specific length limits. The packed sequence approach allows efficient training while maintaining document boundaries using `<|endoftext|>` tokens.

For Qwen3: Maximum packed sequence length is 32,768 tokens, extensible to 131,072 tokens for select models.
For Qwen3-2507: Maximum packed sequence length is 262,144 tokens, extensible to 1M tokens.

### Generation Capabilities

The actual generation length depends on the specific use case and training data characteristics. Post-trained models often demonstrate coherent generation beyond their training limits, particularly for structured tasks like coding.

Sources: [docs/source/getting_started/concepts.md:194-208]()

---

# Page: Inference and Usage

# Inference and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/locales/zh_CN/LC_MESSAGES/deployment/vllm.po](docs/locales/zh_CN/LC_MESSAGES/deployment/vllm.po)
- [docs/locales/zh_CN/LC_MESSAGES/inference/transformers.po](docs/locales/zh_CN/LC_MESSAGES/inference/transformers.po)
- [docs/source/deployment/sglang.md](docs/source/deployment/sglang.md)
- [docs/source/deployment/vllm.md](docs/source/deployment/vllm.md)
- [docs/source/inference/transformers.md](docs/source/inference/transformers.md)

</details>



This section provides comprehensive guidance on different inference methods and usage patterns for Qwen3 models. It covers direct model usage with Transformers, high-performance serving frameworks, local inference options, and advanced features like thinking mode control and function calling.

For deployment and production serving configurations, see [Deployment and Serving](#4). For model optimization techniques, see [Model Optimization](#5).

## Overview of Inference Methods

Qwen3 models support multiple inference approaches, each optimized for different use cases and deployment scenarios. The choice of inference method depends on factors such as performance requirements, hardware constraints, and integration needs.

### Inference Framework Ecosystem

```mermaid
graph TB
    subgraph "Direct Model Usage"
        HF["Hugging Face Transformers<br/>pipeline() interface<br/>AutoModelForCausalLM"]
        MS["ModelScope<br/>AutoModelForCausalLM<br/>AutoTokenizer"]
    end
    
    subgraph "High-Performance Serving"
        VLLM["vLLM<br/>OpenAI API Compatible<br/>PagedAttention"]
        SGL["SGLang<br/>SGL Kernel Optimization<br/>Reasoning Parser"]
        TGI["Text Generation Inference<br/>Hugging Face Official<br/>Speculative Decoding"]
    end
    
    subgraph "Local Inference"
        LLAMA["llama.cpp<br/>GGUF Format<br/>Quantization Support"]
        OLL["Ollama<br/>Model Management<br/>User-friendly CLI"]
        MLX["MLX-LM<br/>Apple Silicon<br/>Metal Acceleration"]
    end
    
    subgraph "Core Model Features"
        THINK["Thinking Mode Control<br/>enable_thinking parameter<br/>Chat Template Management"]
        FUNC["Function Calling<br/>Tool Integration<br/>qwen25 parser"]
        QUANT["Quantization Support<br/>FP8, AWQ, GGUF<br/>Memory Optimization"]
    end
    
    HF --> THINK
    HF --> FUNC
    HF --> QUANT
    MS --> THINK
    MS --> FUNC
    
    VLLM --> THINK
    VLLM --> FUNC
    VLLM --> QUANT
    SGL --> THINK
    SGL --> FUNC
    SGL --> QUANT
    TGI --> THINK
    TGI --> FUNC
    
    LLAMA --> QUANT
    OLL --> QUANT
    MLX --> QUANT
    
    style THINK fill:#f9f9f9
    style FUNC fill:#f9f9f9
    style QUANT fill:#f9f9f9
```

**Framework Selection Criteria:**

| Framework | Best For | Performance | Setup Complexity | Features |
|-----------|----------|-------------|------------------|----------|
| Transformers | Research, prototyping | Moderate | Low | Full model access, streaming |
| vLLM | Production serving | High | Moderate | OpenAI API, reasoning parser |
| SGLang | Complex workflows | High | Moderate | Advanced reasoning, tool calls |
| llama.cpp | Resource-constrained | Variable | Low | Quantization, cross-platform |
| Ollama | Local development | Moderate | Very Low | Model management, easy setup |

Sources: [docs/source/getting_started/quickstart.md:4-5](), [docs/source/deployment/vllm.md:3-5](), [docs/source/deployment/sglang.md:3](), [docs/source/inference/transformers.md:3-4]()

### Core Inference Pipeline

```mermaid
graph LR
    subgraph "Input Processing"
        PROMPT["User Prompt"]
        TEMPLATE["Chat Template<br/>apply_chat_template()"]
        TOKENS["Tokenized Input<br/>model_inputs"]
    end
    
    subgraph "Model Execution"
        GEN["model.generate()<br/>SamplingParams<br/>GenerationConfig"]
        THINK_PROC["Thinking Processing<br/>enable_thinking<br/>reasoning_content"]
    end
    
    subgraph "Output Processing"
        DECODE["Token Decoding<br/>tokenizer.decode()"]
        PARSE["Response Parsing<br/>thinking/content split<br/>tool_calls extraction"]
        RESP["Final Response"]
    end
    
    PROMPT --> TEMPLATE
    TEMPLATE --> TOKENS
    TOKENS --> GEN
    GEN --> THINK_PROC
    THINK_PROC --> DECODE
    DECODE --> PARSE
    PARSE --> RESP
    
    subgraph "Configuration"
        TEMP["temperature<br/>top_p, top_k<br/>max_tokens"]
        CHAT["chat_template_kwargs<br/>enable_thinking<br/>reasoning_parser"]
    end
    
    TEMP -.-> GEN
    CHAT -.-> TEMPLATE
```

Sources: [docs/source/getting_started/quickstart.md:45-50](), [docs/source/inference/transformers.md:66-71](), [docs/source/deployment/vllm.md:76-87]()

## Model Variants and Usage Patterns

Qwen3 provides different model variants optimized for specific use cases:

### Model Types and Capabilities

| Model Type | Thinking Mode | Use Case | Recommended Settings |
|------------|---------------|----------|---------------------|
| Qwen3-Instruct-2507 | Non-thinking only | Direct responses, efficiency | `temperature=0.7, top_p=0.8` |
| Qwen3-Thinking-2507 | Thinking only | Complex reasoning | `temperature=0.6, top_p=0.95` |
| Qwen3 (Hybrid) | Both modes | Flexible applications | Mode-specific settings |
| Qwen3-MoE | Both modes | Large-scale inference | Expert parallel support |

### Thinking Mode Control Mechanisms

```mermaid
graph TB
    subgraph "Hard Switch Control"
        HARD_ON["enable_thinking=True<br/>Forces thinking mode"]
        HARD_OFF["enable_thinking=False<br/>Disables thinking completely"]
        TEMPLATE_CTRL["Custom Chat Template<br/>qwen3_nonthinking.jinja"]
    end
    
    subgraph "Soft Switch Control"
        SOFT_THINK["/think command<br/>User instruction"]
        SOFT_NO["/no_think command<br/>User instruction"]
        CONTEXT["Conversation Context<br/>Follows latest instruction"]
    end
    
    subgraph "Implementation"
        APPLY_TEMPLATE["apply_chat_template()<br/>chat_template_kwargs"]
        GENERATION["model.generate()<br/>SamplingParams"]
        PARSING["Response Parsing<br/>reasoning_content extraction"]
    end
    
    HARD_ON --> APPLY_TEMPLATE
    HARD_OFF --> APPLY_TEMPLATE
    TEMPLATE_CTRL --> APPLY_TEMPLATE
    
    SOFT_THINK --> APPLY_TEMPLATE
    SOFT_NO --> APPLY_TEMPLATE
    CONTEXT --> APPLY_TEMPLATE
    
    APPLY_TEMPLATE --> GENERATION
    GENERATION --> PARSING
```

Sources: [docs/source/getting_started/quickstart.md:204-219](), [docs/source/deployment/vllm.md:103-105](), [docs/source/inference/transformers.md:77-98]()

## Framework-Specific Implementation Details

### Transformers Integration

The Transformers framework provides the most direct access to Qwen3 models through the `pipeline()` interface and direct model instantiation:

**Key Classes and Methods:**
- `AutoModelForCausalLM.from_pretrained()` - Model loading
- `AutoTokenizer.from_pretrained()` - Tokenizer initialization  
- `pipeline("text-generation")` - High-level interface
- `apply_chat_template()` - Message formatting with thinking control
- `TextStreamer` / `TextIteratorStreamer` - Streaming support

### High-Performance Serving Integration

Production serving frameworks implement OpenAI-compatible APIs with advanced features:

**vLLM Specific Features:**
- `vllm serve` command with tensor parallelism
- `--enable-reasoning --reasoning-parser qwen3` for thinking content
- `--enable-auto-tool-choice --tool-call-parser hermes` for function calls
- `chat_template_kwargs` for thinking control

**SGLang Specific Features:**
- `sglang.launch_server` with reasoning parser support
- `--reasoning-parser qwen3` for structured thinking output
- `--tool-call-parser qwen25` for function calling
- Advanced structured output support

Sources: [docs/source/inference/transformers.md:20-41](), [docs/source/deployment/vllm.md:24-37](), [docs/source/deployment/sglang.md:23-38]()

## Quantization and Optimization

Qwen3 supports multiple quantization approaches for memory and compute optimization:

### Available Quantization Methods

```mermaid
graph TB
    subgraph "Pre-quantized Models"
        FP8["FP8 Models<br/>Qwen/Qwen3-8B-FP8<br/>Block-wise quantization"]
        AWQ["AWQ Models<br/>Qwen/Qwen3-8B-AWQ<br/>Activation-aware quantization"]
    end
    
    subgraph "GGUF Quantization"
        CONVERT["convert-hf-to-gguf.py<br/>Model conversion"]
        QUANTIZE["llama-quantize<br/>Q4_K_M, Q8_0 presets"]
        IMATRIX["llama-imatrix<br/>Importance matrix calibration"]
    end
    
    subgraph "Runtime Support"
        GPU_CAPS["GPU Compute Capability<br/>>8.9 for FP8 w8a8<br/>Ampere for FP8 w8a16"]
        FRAMEWORKS["Framework Support<br/>vLLM, SGLang, Transformers<br/>llama.cpp, Ollama"]
    end
    
    FP8 --> FRAMEWORKS
    AWQ --> FRAMEWORKS
    CONVERT --> QUANTIZE
    QUANTIZE --> FRAMEWORKS
    IMATRIX --> QUANTIZE
    
    GPU_CAPS -.-> FP8
    GPU_CAPS -.-> FRAMEWORKS
```

**Quantization Performance Characteristics:**
- **FP8**: Best performance on modern GPUs (Ada Lovelace, Hopper), ~50% memory reduction
- **AWQ**: Good balance of quality and efficiency, broad GPU support
- **GGUF**: Maximum compatibility, extensive quantization options (Q4_K_M to Q8_0)

Sources: [docs/source/deployment/vllm.md:224-249](), [docs/source/quantization/llama.cpp.md:40-51](), [docs/source/inference/transformers.md:137-158]()

## Context Length and Memory Management

Qwen3 models support context lengths up to 32,768 tokens in pretraining, with extension capabilities:

### Context Extension Mechanisms

| Method | Max Length | Performance Impact | Framework Support |
|--------|------------|-------------------|------------------|
| Default | 32,768 tokens | Optimal | All frameworks |
| YaRN Scaling | 131,072+ tokens | Degraded on short text | vLLM, SGLang, Transformers |
| Custom Config | Variable | Depends on scaling factor | Framework-specific |

**Implementation Examples:**
- vLLM: `--rope-scaling '{"rope_type":"yarn","factor":4.0}'`
- SGLang: `--json-model-override-args '{"rope_scaling":{"rope_type":"yarn"}}'`
- Transformers: `rope_scaling` in model config or pipeline arguments

Sources: [docs/source/deployment/vllm.md:254-273](), [docs/source/deployment/sglang.md:225-244](), [docs/source/inference/transformers.md:170-218]()

## Next Steps

This overview covers the fundamental approaches to Qwen3 inference. For detailed implementation guidance:

- **Direct Usage**: See [Using Transformers Framework](#3.1) for pipeline interfaces and streaming
- **Local Deployment**: See [Local Inference Options](#3.2) for llama.cpp, Ollama, and specialized hardware
- **Function Calling**: See [Function Calling and Tool Use](#3.3) for tool integration patterns
- **Advanced Features**: See [Thinking Mode Control](#3.4) for reasoning capabilities and optimization

For production deployment considerations, refer to [Deployment and Serving](#4) which covers scaling, monitoring, and infrastructure requirements.

---

# Page: Local Execution with llama.cpp

# Local Inference Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/locales/zh_CN/LC_MESSAGES/deployment/sglang.po](docs/locales/zh_CN/LC_MESSAGES/deployment/sglang.po)
- [docs/locales/zh_CN/LC_MESSAGES/quantization/llama.cpp.po](docs/locales/zh_CN/LC_MESSAGES/quantization/llama.cpp.po)
- [docs/locales/zh_CN/LC_MESSAGES/run_locally/llama.cpp.po](docs/locales/zh_CN/LC_MESSAGES/run_locally/llama.cpp.po)
- [docs/source/quantization/llama.cpp.md](docs/source/quantization/llama.cpp.md)
- [docs/source/run_locally/llama.cpp.md](docs/source/run_locally/llama.cpp.md)

</details>



This document covers methods for running Qwen3 models locally on personal devices, including CPU-only and GPU-accelerated configurations. Local inference provides privacy, offline capability, and direct control over model execution without requiring cloud services.

For high-throughput production serving, see [Deployment and Serving](#4). For cloud deployment options, see [Cloud Deployment with SkyPilot](#4.2). For quantization techniques that enable local deployment, see [Quantization Techniques](#5.1).

## Overview of Local Inference Frameworks

Local inference for Qwen3 models is supported through multiple specialized frameworks, each optimized for different hardware configurations and use cases. These frameworks handle model loading, tokenization, and generation while providing various levels of optimization and hardware acceleration.

```mermaid
graph TB
    subgraph "Model Sources"
        HF["Hugging Face Hub<br/>Qwen/Qwen3-*"]
        MS["ModelScope Hub<br/>qwen/Qwen3-*"]
        LOCAL["Local GGUF Files<br/>*.gguf"]
    end
    
    subgraph "Local Inference Frameworks"
        LLAMA["llama.cpp<br/>llama-cli, llama-server"]
        OLLAMA["Ollama<br/>ollama run qwen3"]
        MLX["MLX-LM<br/>mlx_lm.generate"]
        LMSTUDIO["LM Studio<br/>GUI Application"]
        EXECUTORCH["ExecuTorch<br/>Mobile/Edge"]
        MNN["MNN Framework<br/>Mobile Deployment"]
        OPENVINO["OpenVINO<br/>Intel Hardware"]
    end
    
    subgraph "Hardware Targets"
        CPU["CPU Inference<br/>AVX/AVX2/AVX512"]
        GPU_NVIDIA["NVIDIA GPUs<br/>CUDA/cuDNN"]
        GPU_AMD["AMD GPUs<br/>ROCm/hipBLAS"]
        GPU_INTEL["Intel GPUs<br/>SYCL/oneAPI"]
        APPLE["Apple Silicon<br/>Metal/Accelerate"]
        MOBILE["Mobile Devices<br/>ARM/Android/iOS"]
    end
    
    HF --> LLAMA
    HF --> OLLAMA
    HF --> MLX
    HF --> OPENVINO
    
    MS --> LLAMA
    MS --> OLLAMA
    
    LOCAL --> LLAMA
    LOCAL --> OLLAMA
    LOCAL --> LMSTUDIO
    
    LLAMA --> CPU
    LLAMA --> GPU_NVIDIA
    LLAMA --> GPU_AMD
    LLAMA --> GPU_INTEL
    LLAMA --> APPLE
    
    OLLAMA --> CPU
    OLLAMA --> GPU_NVIDIA
    OLLAMA --> APPLE
    
    MLX --> APPLE
    OPENVINO --> CPU
    OPENVINO --> GPU_INTEL
    EXECUTORCH --> MOBILE
    MNN --> MOBILE
```

**Sources:** [README.md:217-291](), [docs/source/run_locally/llama.cpp.md:1-270]()

## Model Format Requirements

Local inference frameworks primarily use quantized model formats to balance performance and memory usage. The GGUF (GPT-Generated Unified Format) has become the standard for local deployment due to its efficiency and broad framework support.

| Framework | Supported Formats | Model Sources | Quantization Support |
|-----------|------------------|---------------|---------------------|
| llama.cpp | GGUF | HF Hub, Local files, Remote URLs | Q4_K_M, Q8_0, F16, etc. |
| Ollama | GGUF (internal) | Ollama registry, Custom Modelfile | Automatic optimization |
| MLX-LM | MLX format | HF Hub (MLX variants) | 4-bit, 8-bit quantization |
| LM Studio | GGUF | HF Hub, Local files | Q4_K_M, Q5_K_M, Q8_0 |
| OpenVINO | IR format | HF Hub (converted) | INT8, FP16 |

**Sources:** [docs/source/run_locally/llama.cpp.md:156-199](), [README.md:164-176]()

## Core Implementation: llama.cpp

llama.cpp serves as the foundational C++ implementation that many other local inference tools build upon. It provides direct model execution with extensive hardware support and optimization options.

### Architecture and Components

```mermaid
graph TB
    subgraph "llama.cpp Core Components"
        CONVERT["convert-hf-to-gguf.py<br/>Model Conversion"]
        CLI["llama-cli<br/>Command Line Interface"]
        SERVER["llama-server<br/>HTTP API Server"]
        LIB["libllama.so<br/>Core Library"]
    end
    
    subgraph "Model Processing Pipeline"
        GGUF["GGUF Model File<br/>qwen3-8b-q4_k_m.gguf"]
        TOKENIZER["Embedded Tokenizer<br/>qwen3.tiktoken"]
        TEMPLATE["Chat Template<br/>Jinja2 Format"]
        CONTEXT["Context Management<br/>Rotating Buffer"]
    end
    
    subgraph "Hardware Backends"
        CPU_BACKEND["CPU Backend<br/>AVX/AVX2/AVX512"]
        CUDA_BACKEND["CUDA Backend<br/>-ngl layers"]
        METAL_BACKEND["Metal Backend<br/>Apple Silicon"]
        VULKAN_BACKEND["Vulkan Backend<br/>Cross-platform GPU"]
    end
    
    CONVERT --> GGUF
    GGUF --> CLI
    GGUF --> SERVER
    CLI --> LIB
    SERVER --> LIB
    
    LIB --> TOKENIZER
    LIB --> TEMPLATE
    LIB --> CONTEXT
    
    LIB --> CPU_BACKEND
    LIB --> CUDA_BACKEND
    LIB --> METAL_BACKEND
    LIB --> VULKAN_BACKEND
```

**Sources:** [docs/source/run_locally/llama.cpp.md:34-96](), [docs/source/run_locally/llama.cpp.md:180-199]()

### Command-Line Interface

The `llama-cli` program provides direct model interaction with extensive configuration options for performance tuning and context management.

```mermaid
graph LR
    subgraph "llama-cli Command Structure"
        MODEL_INPUT["-hf Qwen/Qwen3-8B-GGUF:Q8_0<br/>-m local_model.gguf<br/>-mu remote_url"]
        HARDWARE_OPTS["-ngl 99<br/>-t 8<br/>-fa<br/>-sm row"]
        CONTEXT_OPTS["-c 40960<br/>-n 32768<br/>--no-context-shift"]
        SAMPLING_OPTS["--temp 0.6<br/>--top-k 20<br/>--top-p 0.95"]
        CHAT_OPTS["--jinja<br/>--color<br/>-sys system_prompt"]
    end
    
    MODEL_INPUT --> EXECUTION["llama-cli Process"]
    HARDWARE_OPTS --> EXECUTION
    CONTEXT_OPTS --> EXECUTION
    SAMPLING_OPTS --> EXECUTION
    CHAT_OPTS --> EXECUTION
    
    EXECUTION --> OUTPUT["Interactive Chat<br/>Token Streaming<br/>Context Management"]
```

**Sources:** [docs/source/run_locally/llama.cpp.md:212-246](), [README.md:224-226]()

## User-Friendly Solutions

### Ollama Integration

Ollama provides a simplified interface for local model management and execution, abstracting away the complexity of manual model setup while leveraging llama.cpp underneath.

```mermaid
graph TB
    subgraph "Ollama Service Architecture"
        DAEMON["ollama serve<br/>Background Service"]
        CLI_CMD["ollama run qwen3:8b<br/>Interactive Chat"]
        API["HTTP API<br/>localhost:11434/v1/"]
        REGISTRY["Ollama Registry<br/>Pre-configured Models"]
    end
    
    subgraph "Model Management"
        MODELFILE["Modelfile<br/>FROM qwen3-8b.gguf<br/>PARAMETER num_ctx 40960"]
        CREATE["ollama create<br/>Custom Model Build"]
        PULL["ollama pull<br/>Registry Download"]
    end
    
    subgraph "Runtime Integration"
        LLAMA_BACKEND["llama.cpp Backend<br/>Execution Engine"]
        CONTEXT_MGR["Context Manager<br/>num_ctx/num_predict"]
        PARAM_CTRL["Parameter Control<br/>/set parameter commands"]
    end
    
    DAEMON --> CLI_CMD
    DAEMON --> API
    REGISTRY --> PULL
    MODELFILE --> CREATE
    
    CLI_CMD --> LLAMA_BACKEND
    API --> LLAMA_BACKEND
    CREATE --> LLAMA_BACKEND
    
    LLAMA_BACKEND --> CONTEXT_MGR
    LLAMA_BACKEND --> PARAM_CTRL
```

**Sources:** [README.md:242-268](), [docs/locales/zh_CN/LC_MESSAGES/run_locally/ollama.po:19-103]()

### Apple Silicon Optimization: MLX-LM

MLX-LM provides native Apple Silicon optimization through the MLX framework, delivering superior performance on M1/M2/M3 chips compared to generic solutions.

```mermaid
graph LR
    subgraph "MLX-LM Architecture"
        MLX_MODELS["MLX Model Format<br/>Qwen3-*-MLX"]
        MLX_GENERATE["mlx_lm.generate<br/>Python Interface"]
        MLX_SERVER["mlx_lm.server<br/>HTTP API"]
    end
    
    subgraph "Apple Hardware Stack"
        METAL["Metal Compute<br/>GPU Acceleration"]
        ACCELERATE["Accelerate Framework<br/>CPU Optimization"]
        UNIFIED_MEM["Unified Memory<br/>Efficient Data Access"]
    end
    
    subgraph "Performance Features"
        QUANTIZATION["4-bit/8-bit Quantization<br/>Memory Efficiency"]
        BATCHING["Dynamic Batching<br/>Throughput Optimization"]
        STREAMING["Token Streaming<br/>Low Latency Response"]
    end
    
    MLX_MODELS --> MLX_GENERATE
    MLX_MODELS --> MLX_SERVER
    
    MLX_GENERATE --> METAL
    MLX_GENERATE --> ACCELERATE
    MLX_GENERATE --> UNIFIED_MEM
    
    METAL --> QUANTIZATION
    ACCELERATE --> BATCHING
    UNIFIED_MEM --> STREAMING
```

**Sources:** [README.md:281-285]()

## Specialized Deployment Options

### Mobile and Edge Deployment

For mobile and edge devices, specialized frameworks provide optimized inference with minimal resource requirements.

| Framework | Target Platform | Key Features | Model Support |
|-----------|----------------|--------------|---------------|
| ExecuTorch | iOS, Android, Linux | PyTorch native, quantization | Qwen3 export supported |
| MNN | Mobile devices | Cross-platform, high performance | Model conversion required |
| OpenVINO | Intel hardware | CPU/GPU optimization | IR format conversion |

**Sources:** [README.md:273-291]()

## Performance Characteristics

Local inference performance varies significantly based on hardware configuration, model size, and quantization level. The following factors critically impact performance:

### Hardware Impact Analysis

```mermaid
graph TB
    subgraph "Performance Factors"
        MODEL_SIZE["Model Size<br/>0.6B → 235B parameters"]
        QUANT_LEVEL["Quantization<br/>FP16 → INT4"]
        HARDWARE["Hardware<br/>CPU → GPU"]
        CONTEXT["Context Length<br/>1 → 129K tokens"]
    end
    
    subgraph "Memory Requirements"
        BF16_MEM["BF16: ~2GB per 1B params"]
        Q8_MEM["Q8_0: ~1GB per 1B params"]
        Q4_MEM["Q4_K_M: ~0.5GB per 1B params"]
    end
    
    subgraph "Throughput Ranges"
        CPU_PERF["CPU: 20-50 tokens/s"]
        GPU_PERF["GPU: 100-3000+ tokens/s"]
        MOBILE_PERF["Mobile: 5-20 tokens/s"]
    end
    
    MODEL_SIZE --> BF16_MEM
    QUANT_LEVEL --> Q8_MEM
    QUANT_LEVEL --> Q4_MEM
    
    HARDWARE --> CPU_PERF
    HARDWARE --> GPU_PERF
    HARDWARE --> MOBILE_PERF
```

**Sources:** [docs/source/getting_started/speed_benchmark.md:1-58](), [docs/source/getting_started/speed_benchmark.md:114-916]()

## Framework Selection Guidelines

Choose the appropriate local inference framework based on your specific requirements:

- **llama.cpp**: Maximum control, cross-platform compatibility, custom optimization
- **Ollama**: Ease of use, model management, API compatibility
- **MLX-LM**: Apple Silicon optimization, Python integration
- **LM Studio**: GUI interface, beginner-friendly, Windows/Mac support
- **Mobile frameworks**: Resource-constrained environments, offline operation

The choice depends on balancing performance requirements, ease of use, and target hardware constraints.

**Sources:** [README.md:217-291](), [docs/source/run_locally/llama.cpp.md:264-270]()

---

# Page: Local Execution with Ollama

# Local Execution with Ollama

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/locales/zh_CN/LC_MESSAGES/framework/Langchain.po](docs/locales/zh_CN/LC_MESSAGES/framework/Langchain.po)
- [docs/locales/zh_CN/LC_MESSAGES/run_locally/ollama.po](docs/locales/zh_CN/LC_MESSAGES/run_locally/ollama.po)

</details>



This document covers running Qwen3 models locally using Ollama, a platform that simplifies local LLM deployment. It focuses on installation, model execution, custom GGUF file integration, and tool use capabilities. For production serving scenarios, see [Deployment and Serving](#5). For llama.cpp-specific local execution, see [Local Execution with llama.cpp](#4.1).

## Ollama Integration Architecture

Ollama provides a streamlined interface for running Qwen3 models locally with minimal configuration. The following diagram shows how Ollama integrates with the Qwen3 model ecosystem:

```mermaid
flowchart TD
    User["User/Developer"] --> OllamaCmd["ollama CLI"]
    
    OllamaCmd --> PullModels["ollama pull qwen3:*"]
    OllamaCmd --> RunModels["ollama run qwen3:*"]
    OllamaCmd --> CreateCustom["ollama create custom-model"]
    
    PullModels --> HuggingFaceHub["Hugging Face Hub<br/>Pre-built Models"]
    
    RunModels --> OllamaServer["Ollama Server<br/>Local HTTP API"]
    CreateCustom --> Modelfile["Modelfile<br/>Configuration"]
    
    Modelfile --> CustomGGUF["Custom GGUF Files<br/>qwen3-*.gguf"]
    Modelfile --> ChatTemplate["Chat Template<br/>Qwen3 Format"]
    Modelfile --> SystemPrompt["System Prompt<br/>Tool Use Config"]
    
    OllamaServer --> QwenModel["Qwen3 Model Variants<br/>4B, 30B, 72B, etc."]
    OllamaServer --> ToolUse["Tool Use Engine<br/>Function Calling"]
    OllamaServer --> OpenAIAPI["OpenAI Compatible API<br/>/v1/chat/completions"]
    
    QwenModel --> ThinkingMode["Thinking Mode<br/>"]
    
    FunctionDetection --> ToolCall["Tool Call<br/>Structured output"]
    ThinkingBlock --> ToolCall
    
    ToolCall --> OllamaToolEngine["Ollama Tool Engine<br/>Function execution"]
    OllamaToolEngine --> ExternalFunction["External Function<br/>API call/computation"]
    
    ExternalFunction --> FunctionResult["Function Result<br/>Structured data"]
    FunctionResult --> QwenProcessor
    
    QwenProcessor --> FinalResponse["Final Response<br/>Natural language"]
    FinalResponse --> UserInterface["User Interface"]
    
    subgraph "Tool Definition"
        ToolSchema["JSON Schema<br/>Function signature"]
        ToolImplementation["Tool Implementation<br/>Actual function code"]
    end
    
    ToolSchema --> OllamaToolEngine
    ToolImplementation --> ExternalFunction
    
    style QwenProcessor fill:#fff3e0
    style OllamaToolEngine fill:#f1f8e9
    style ThinkingBlock fill:#e1f5fe
```

The integration leverages Qwen3's native function calling capabilities while providing Ollama's simplified deployment model for local development and testing scenarios.

Sources: [docs/locales/zh_CN/LC_MESSAGES/run_locally/ollama.po:95-101]()

## Local Development Workflow

### Development Integration Pattern

Ollama serves as a bridge between development environments and production deployment, offering a local testing platform that maintains compatibility with production serving APIs:

```mermaid
flowchart LR
    Developer["Developer"] --> OllamaDev["Ollama<br/>Development"]
    
    OllamaDev --> LocalTesting["Local Testing<br/>Function calls & chat"]
    OllamaDev --> ModelValidation["Model Validation<br/>Custom GGUF testing"]
    
    LocalTesting --> ProductionAPI["Production API<br/>vLLM/SGLang"]
    ModelValidation --> ProductionDeployment["Production Deployment<br/>Multi-cloud scaling"]
    
    subgraph "Local Environment"
        OllamaServer["ollama serve<br/>localhost:11434"]
        OpenAIClient["OpenAI Client<br/>Compatible requests"]
    end
    
    subgraph "Production Environment"
        vLLMServer["vLLM Server<br/>OpenAI API"]
        SGLangServer["SGLang Server<br/>Fast inference"]
    end
    
    OllamaDev --> OllamaServer
    OllamaServer --> OpenAIClient
    
    OpenAIClient -.-> vLLMServer
    OpenAIClient -.-> SGLangServer
    
    style OllamaDev fill:#e3f2fd
    style ProductionAPI fill:#fff3e0
```

This workflow enables seamless transition from local development using Ollama to production deployment using high-performance serving frameworks, maintaining API compatibility throughout the development lifecycle.

Sources: [docs/locales/zh_CN/LC_MESSAGES/run_locally/ollama.po:1-102]()

---

# Page: Function Calling and Tool Use

# Function Calling and Tool Use

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/locales/zh_CN/LC_MESSAGES/framework/function_call.po](docs/locales/zh_CN/LC_MESSAGES/framework/function_call.po)
- [docs/locales/zh_CN/LC_MESSAGES/getting_started/quickstart.po](docs/locales/zh_CN/LC_MESSAGES/getting_started/quickstart.po)
- [docs/locales/zh_CN/LC_MESSAGES/training/llama_factory.po](docs/locales/zh_CN/LC_MESSAGES/training/llama_factory.po)
- [docs/locales/zh_CN/LC_MESSAGES/training/ms_swift.po](docs/locales/zh_CN/LC_MESSAGES/training/ms_swift.po)

</details>



This document covers the implementation and usage of function calling capabilities in Qwen3 models, including tool integration patterns, thinking budget management, agent workflows, and the underlying template systems that enable structured interaction between language models and external functions.

For basic model usage and inference patterns, see page 2.1. For deployment serving options, see page 5. For training and fine-tuning, see page 7.1.

## Overview

Function calling in Qwen3 enables structured interaction between the language model and external tools through prompt engineering and specialized chat templates. The system implements the Hermes-style tool use format, integrates thinking budget management for reasoning models, and provides comprehensive framework support for agent-based applications.

### Function Calling System Architecture

```mermaid
graph TB
    subgraph "Natural Language Space"
        USER_QUERY["User Query"]
        THINKING_BUDGET["Thinking Budget<br/>Configuration"]
        FINAL_RESPONSE["Final Response"]
    end
    
    subgraph "Function Calling System"
        CHAT_TEMPLATE["apply_chat_template()<br/>enable_thinking"]
        TOOL_PARSER["--tool-call-parser hermes"]
        REASONING_PARSER["--reasoning-parser deepseek_r1"]
        FUNC_EXECUTOR["get_function_by_name()"]
    end
    
    subgraph "Code Entity Space"
        QWEN_AGENT_MODEL["qwen_agent.llm.get_chat_model"]
        VLLM_SERVE["vllm serve --enable-auto-tool-choice"]
        OPENAI_COMPLETIONS["client.chat.completions.create()"]
        JSON_SCHEMA["JSON Schema functions"]
        TRANSFORMERS_TOKENIZER["tokenizer.apply_chat_template"]
    end
    
    USER_QUERY --> CHAT_TEMPLATE
    THINKING_BUDGET --> CHAT_TEMPLATE
    CHAT_TEMPLATE --> TOOL_PARSER
    CHAT_TEMPLATE --> REASONING_PARSER
    TOOL_PARSER --> FUNC_EXECUTOR
    REASONING_PARSER --> FUNC_EXECUTOR
    FUNC_EXECUTOR --> QWEN_AGENT_MODEL
    FUNC_EXECUTOR --> VLLM_SERVE
    VLLM_SERVE --> OPENAI_COMPLETIONS
    QWEN_AGENT_MODEL --> JSON_SCHEMA
    CHAT_TEMPLATE --> TRANSFORMERS_TOKENIZER
    FUNC_EXECUTOR --> FINAL_RESPONSE
```

Sources: [docs/locales/zh_CN/LC_MESSAGES/framework/function_call.po:21-606](), [docs/locales/zh_CN/LC_MESSAGES/getting_started/quickstart.po:149-196]()

## Function Calling Architecture

The function calling system operates through a structured pipeline that transforms natural language queries into executable function calls and processes their results back into natural language responses.

### Core Components

| Component | Purpose | Implementation | Configuration |
|-----------|---------|----------------|---------------|
| **Chat Template** | Formats function definitions and calls | `tokenizer.apply_chat_template()` | `enable_thinking=True/False` |
| **Tool Parser** | Extracts structured calls from model output | `--tool-call-parser hermes` | `--reasoning-parser deepseek_r1` |
| **Function Registry** | Maps function names to executable code | `get_function_by_name()` | JSON Schema validation |
| **Thinking Budget** | Controls reasoning token allocation | `thinking_budget` parameter | Early-stopping prompt |
| **Result Processor** | Integrates function results into conversation | Message role assignment | `role: 'function'/'tool'` |

### Processing Pipeline

```mermaid
flowchart LR
    subgraph "Input Processing"
        TOOLS_DEF["tools: List[Tool]"]
        MESSAGES_LIST["messages: List[Message]"]
        TEMPLATE_APPLY["apply_chat_template<br/>chat_template_kwargs"]
        BUDGET_CONFIG["thinking_budget: int"]
    end
    
    subgraph "Model Execution"
        MODEL_GENERATE["model.generate()"]
        THINK_BLOCKS[""]
        TOOL_CALLS_STRUCT["function_call: name, arguments"]
        SOFT_SWITCH["/think or /no_think"]
    end
    
    subgraph "Function Execution"
        JSON_PARSE["json.loads(arguments)"]
        FUNC_REGISTRY["get_function_by_name(**args)"]
        RESULT_JSON["json.dumps(result)"]
        MESSAGE_APPEND["messages.append(result)"]
    end
    
    TOOLS_DEF --> TEMPLATE_APPLY
    MESSAGES_LIST --> TEMPLATE_APPLY
    BUDGET_CONFIG --> TEMPLATE_APPLY
    TEMPLATE_APPLY --> MODEL_GENERATE
    MODEL_GENERATE --> THINK_BLOCKS
    MODEL_GENERATE --> TOOL_CALLS_STRUCT
    SOFT_SWITCH --> MODEL_GENERATE
    TOOL_CALLS_STRUCT --> JSON_PARSE
    JSON_PARSE --> FUNC_REGISTRY
    FUNC_REGISTRY --> RESULT_JSON
    RESULT_JSON --> MESSAGE_APPEND
```

Sources: [docs/locales/zh_CN/LC_MESSAGES/framework/function_call.po:98-120](), [docs/locales/zh_CN/LC_MESSAGES/getting_started/quickstart.po:149-196]()

## Tool Definition Schema

Function definitions follow the OpenAI tools specification using JSON Schema format. Each tool contains metadata and parameter specifications that guide the model's function calling behavior.

### Tool Structure

```mermaid
graph TD
    subgraph "Tool Definition"
        TOOL["Tool Object"]
        TYPE["type: 'function'"]
        FUNCTION["function: Object"]
    end
    
    subgraph "Function Definition"
        NAME["name: string"]
        DESC["description: string"]
        PARAMS["parameters: JSON Schema"]
    end
    
    subgraph "Parameter Schema"
        PROP_TYPE["type: 'object'"]
        PROPERTIES["properties: Object"]
        REQUIRED["required: Array"]
        ENUM_VALS["enum: Array"]
    end
    
    TOOL --> TYPE
    TOOL --> FUNCTION
    FUNCTION --> NAME
    FUNCTION --> DESC
    FUNCTION --> PARAMS
    PARAMS --> PROP_TYPE
    PARAMS --> PROPERTIES
    PARAMS --> REQUIRED
    PARAMS --> ENUM_VALS
```

The preparation code demonstrates this structure with `get_current_temperature` and `get_temperature_date` functions, defining location and unit parameters with appropriate constraints.

Sources: [docs/source/framework/function_call.md:117-170](), [docs/source/framework/function_call.md:242-253]()

## Framework Implementations

### Qwen-Agent Integration

Qwen-Agent provides a canonical implementation of function calling for Qwen3 through the `qwen_agent.llm` module. It wraps OpenAI-compatible APIs and handles template processing transparently.

```mermaid
graph TB
    subgraph "Qwen-Agent Components"
        GET_CHAT_MODEL["get_chat_model()"]
        MODEL_CONFIG["model_server<br/>api_key<br/>generate_cfg"]
        CHAT_METHOD["llm.chat()"]
    end
    
    subgraph "Function Processing"
        FUNC_EXTRACT["functions = [tool['function']]"]
        FUNC_CALL_FIELD["function_call:<br/>name, arguments"]
        RESULT_MESSAGE["role: 'function'<br/>content: result"]
    end
    
    subgraph "API Integration"
        OPENAI_API["OpenAI-compatible API<br/>http://localhost:8000/v1"]
        TEMPLATE_KWARGS["chat_template_kwargs:<br/>enable_thinking"]
    end
    
    GET_CHAT_MODEL --> MODEL_CONFIG
    MODEL_CONFIG --> OPENAI_API
    CHAT_METHOD --> FUNC_EXTRACT
    FUNC_EXTRACT --> FUNC_CALL_FIELD
    FUNC_CALL_FIELD --> RESULT_MESSAGE
    MODEL_CONFIG --> TEMPLATE_KWARGS
```

Key implementation details from Qwen-Agent:
- Uses `functions` format extracted from `tools` via `tool['function']`
- Returns structured `function_call` objects with `name` and `arguments` fields
- Supports thinking mode control through `generate_cfg` parameter
- Processes results through `role: 'function'` messages
- Provides canonical implementation of Qwen3 function calling

Sources: [docs/locales/zh_CN/LC_MESSAGES/framework/function_call.po:194-435]()

### vLLM Integration

vLLM provides built-in function calling support through OpenAI-compatible APIs with automatic tool call parsing when the `--tool-call-parser` flag is specified.

```mermaid
graph TB
    subgraph "vLLM Server Configuration"
        SERVE_CMD["vllm serve Qwen/Qwen3-8B"]
        PARSER_FLAG["--tool-call-parser hermes"]
        REASONING_FLAG["--reasoning-parser deepseek_r1"]
        AUTO_TOOL["--enable-auto-tool-choice"]
    end
    
    subgraph "Client Integration"
        OPENAI_CLIENT["openai.OpenAI"]
        CHAT_COMPLETIONS["client.chat.completions.create()"]
        TOOL_CALLS_FIELD["tool_calls: List[ToolCall]"]
    end
    
    subgraph "Message Processing"
        TOOL_CALL_ID["tool_call_id"]
        TOOL_ROLE["role: 'tool'"]
        RESULT_CONTENT["content: json_result"]
    end
    
    SERVE_CMD --> PARSER_FLAG
    SERVE_CMD --> REASONING_FLAG
    SERVE_CMD --> AUTO_TOOL
    OPENAI_CLIENT --> CHAT_COMPLETIONS
    CHAT_COMPLETIONS --> TOOL_CALLS_FIELD
    TOOL_CALLS_FIELD --> TOOL_CALL_ID
    TOOL_CALL_ID --> TOOL_ROLE
    TOOL_ROLE --> RESULT_CONTENT
```

Key differences from Qwen-Agent:
- Uses standard OpenAI `tools` format directly
- Returns `tool_calls` array with `id` fields for correlation tracking
- Tool results use `role: 'tool'` with `tool_call_id` references
- Built-in parsing for supported formats via `--tool-call-parser hermes`
- Server-side parsing eliminates client-side template handling

Sources: [docs/locales/zh_CN/LC_MESSAGES/framework/function_call.po:438-593]()

## Function Execution Workflow

The complete function calling workflow involves multiple round-trips between the model and the application, with structured message passing at each stage.

### Multi-Turn Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant Framework as "Framework<br/>(Qwen-Agent/vLLM)"
    participant Model as "Qwen3 Model"
    participant Functions as "Function Registry"
    
    User->>Framework: Query + Tool Definitions
    Framework->>Model: Formatted Prompt with Tools
    
    alt Thinking Mode
        Model->>Framework: <br/>+ Function Calls
    else Non-Thinking Mode
        Model->>Framework: Function Calls
    end
    
    Framework->>Functions: Execute Functions
    Functions->>Framework: Function Results
    Framework->>Model: Messages + Function Results
    Model->>Framework: Final Response
    Framework->>User: Complete Answer
```

### Message State Evolution

The conversation state evolves through structured message additions at each stage:

| Stage | Message Type | Content | Purpose |
|-------|-------------|---------|---------|
| Initial | `user` | Natural language query | User intent |
| Function Call | `assistant` | `function_call` or `tool_calls` | Model's tool usage |
| Function Result | `function`/`tool` | JSON result | Tool execution output |
| Final Response | `assistant` | Natural language | Synthesized answer |

Sources: [docs/source/framework/function_call.md:360-417](), [docs/source/framework/function_call.md:484-587]()

## Template and Parser Configuration

Function calling behavior is controlled through chat template configuration and parser selection, which determines how tool calls are formatted and extracted from model output.

### Template Configuration

```mermaid
graph LR
    subgraph "Template Control"
        TOKENIZER_CONFIG["tokenizer_config.json<br/>chat_template"]
        HERMES_STYLE["Hermes-style tool use"]
        ENABLE_THINKING["enable_thinking parameter"]
    end
    
    subgraph "Parser Options"
        HERMES_PARSER["--tool-call-parser hermes"]
        DEEPSEEK_PARSER["--reasoning-parser deepseek_r1"]
        AUTO_CHOICE["--enable-auto-tool-choice"]
    end
    
    subgraph "Output Format"
        STRUCTURED_CALLS["Structured Function Calls"]
        REASONING_MODE["<think> blocks"]
        JSON_ARGS["JSON-formatted arguments"]
    end
    
    TOKENIZER_CONFIG --> HERMES_STYLE
    HERMES_STYLE --> HERMES_PARSER
    ENABLE_THINKING --> DEEPSEEK_PARSER
    HERMES_PARSER --> STRUCTURED_CALLS
    DEEPSEEK_PARSER --> REASONING_MODE
    STRUCTURED_CALLS --> JSON_ARGS
```

Important considerations:
- Hermes-style templates are recommended for optimal performance
- Reasoning models should avoid ReAct-style templates due to stopword conflicts
- Template customization may be needed for specific use cases

Sources: [docs/source/framework/function_call.md:452-457](), [docs/source/framework/function_call.md:597-606]()

## Best Practices and Limitations

Function calling relies on prompt engineering, which introduces both capabilities and constraints that must be considered in production deployments.

### Implementation Guidelines

- **Error Handling**: Always implement fallback parsing for malformed tool calls
- **Template Refinement**: Customize templates for specific use cases and constraints
- **Production Readiness**: Implement countermeasures for protocol violations
- **Fine-tuning**: Consider model fine-tuning with domain-specific function calling data

### Framework Selection Criteria

| Use Case | Recommended Framework | Rationale |
|----------|---------------------|-----------|
| Canonical Implementation | Qwen-Agent | Official function calling support |
| High-throughput Serving | vLLM | Built-in parsing and optimization |
| Custom Templates | Manual Implementation | Full control over prompt engineering |
| Agent Applications | Qwen-Agent | Integrated with agent framework |

Sources: [docs/source/framework/function_call.md:597-606]()

---

# Page: Deployment and Serving

# Deployment and Serving

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/locales/zh_CN/LC_MESSAGES/deployment/tgi.po](docs/locales/zh_CN/LC_MESSAGES/deployment/tgi.po)
- [docs/source/deployment/tgi.rst](docs/source/deployment/tgi.rst)
- [docs/source/framework/LlamaIndex.rst](docs/source/framework/LlamaIndex.rst)

</details>



This document covers production deployment and high-performance serving solutions for Qwen3 models. It focuses on containerized deployment, distributed inference, API serving, and optimization techniques for production environments.

For local development and experimentation with Qwen3 models, see [Local Execution with llama.cpp](#4.1) and [Local Execution with Ollama](#4.2). For multi-cloud deployment strategies, see [Multi-Cloud Deployment with SkyPilot](#5.1). For specialized hardware deployment, see [Specialized Hardware Deployment](#5.2).

## Deployment Architecture Overview

Qwen3 models support multiple deployment patterns, from single-node serving to distributed multi-GPU deployments. The architecture provides OpenAI-compatible APIs across different serving frameworks.

```mermaid
flowchart TB
    subgraph "Client Applications"
        CLIENT_OPENAI["OpenAI Python Client"]
        CLIENT_HTTP["HTTP/REST Clients"]
        CLIENT_CURL["cURL/CLI Tools"]
    end
    
    subgraph "API Layer"
        OPENAI_API["OpenAI Compatible API<br/>/v1/chat/completions"]
        STREAM_API["Streaming API<br/>/generate_stream"]
    end
    
    subgraph "Serving Frameworks"
        TGI_SERVER["TGI Docker Container<br/>ghcr.io/huggingface/text-generation-inference"]
        VLLM_SERVER["vLLM Server<br/>--enable-auto-tool-choice"]
        SGLANG_SERVER["SGLang Server<br/>--reasoning-parser"]
        TRANSFORMERS_SERVER["HF Transformers<br/>Direct Integration"]
    end
    
    subgraph "Model Loading"
        MODEL_LOADER["Model Loader"]
        QUANTIZED_MODELS["Quantized Models<br/>GPTQ/AWQ/EETQ"]
        ORIGINAL_MODELS["Original Models<br/>FP16/BF16"]
    end
    
    subgraph "Hardware Layer"
        SINGLE_GPU["Single GPU<br/>Local Deployment"]
        MULTI_GPU["Multi-GPU<br/>--num-shard flag"]
        DISTRIBUTED["Distributed<br/>Tensor Parallelism"]
    end
    
    CLIENT_OPENAI --> OPENAI_API
    CLIENT_HTTP --> OPENAI_API
    CLIENT_CURL --> STREAM_API
    
    OPENAI_API --> TGI_SERVER
    OPENAI_API --> VLLM_SERVER
    STREAM_API --> SGLANG_SERVER
    
    TGI_SERVER --> MODEL_LOADER
    VLLM_SERVER --> MODEL_LOADER
    SGLANG_SERVER --> MODEL_LOADER
    
    MODEL_LOADER --> QUANTIZED_MODELS
    MODEL_LOADER --> ORIGINAL_MODELS
    
    TGI_SERVER --> SINGLE_GPU
    TGI_SERVER --> MULTI_GPU
    VLLM_SERVER --> DISTRIBUTED
```

**Sources:** [docs/source/deployment/tgi.rst:1-190]()

## Text Generation Inference (TGI) Deployment

TGI provides production-ready serving for Qwen3 models through Docker containers. The `ghcr.io/huggingface/text-generation-inference:2.0` image supports tensor parallelism, token streaming, and speculative decoding.

### Basic TGI Deployment

The standard deployment pattern uses Docker with GPU access and shared memory configuration:

```bash
model=Qwen/Qwen3-7B-Instruct
volume=$PWD/data

docker run --gpus all --shm-size 1g -p 8080:80 -v $volume:/data \
    ghcr.io/huggingface/text-generation-inference:2.0 --model-id $model
```

### API Endpoints and Usage

TGI exposes both native and OpenAI-compatible endpoints:

| Endpoint | Purpose | Format |
|----------|---------|---------|
| `/generate_stream` | Native streaming API | TGI-specific JSON |
| `/v1/chat/completions` | OpenAI Chat Completions | OpenAI format |
| `/v1/completions` | OpenAI Completions | OpenAI format |

The OpenAI-compatible endpoint follows standard patterns:

```python
from openai import OpenAI

client = OpenAI(
    base_url="http://localhost:8080/v1/",
    api_key=""  # not used locally
)

chat_completion = client.chat.completions.create(
    model="",  # ignored by TGI
    messages=[
        {"role": "system", "content": "You are Qwen, created by Alibaba Cloud."},
        {"role": "user", "content": "Tell me about large language models."}
    ],
    stream=True,
    temperature=0.7,
    max_tokens=512
)
```

**Sources:** [docs/source/deployment/tgi.rst:42-103]()

## Quantization for Production Serving

TGI supports multiple quantization schemes to optimize memory usage and inference speed:

```mermaid
graph LR
    subgraph "Data-Dependent Quantization"
        GPTQ_MODEL["GPTQ Models<br/>--quantize gptq"]
        AWQ_MODEL["AWQ Models<br/>--quantize awq"]
        CALIBRATION_DATA["Calibration Dataset<br/>Required for training"]
    end
    
    subgraph "Data-Agnostic Quantization"
        EETQ_QUANT["EETQ Quantization<br/>--quantize eetq"]
        ORIGINAL_INPUT["Original Model<br/>No pre-quantization needed"]
    end
    
    subgraph "Model Collections"
        QWEN_GPTQ["Qwen/Qwen3-7B-Instruct-GPTQ-Int4"]
        QWEN_AWQ["Qwen/Qwen3-7B-Instruct-AWQ"]
        QWEN_ORIGINAL["Qwen/Qwen3-7B-Instruct"]
    end
    
    CALIBRATION_DATA --> GPTQ_MODEL
    CALIBRATION_DATA --> AWQ_MODEL
    ORIGINAL_INPUT --> EETQ_QUANT
    
    QWEN_GPTQ --> GPTQ_MODEL
    QWEN_AWQ --> AWQ_MODEL
    QWEN_ORIGINAL --> EETQ_QUANT
```

### GPTQ Deployment

Pre-quantized GPTQ models require the `--quantize gptq` flag:

```bash
model=Qwen/Qwen3-7B-Instruct-GPTQ-Int4
docker run --gpus all --shm-size 1g -p 8080:80 -v $volume:/data \
    ghcr.io/huggingface/text-generation-inference:2.0 \
    --model-id $model --quantize gptq
```

### EETQ Runtime Quantization

EETQ performs quantization at runtime without requiring pre-quantized models:

```bash
model=Qwen/Qwen3-7B-Instruct
docker run --gpus all --shm-size 1g -p 8080:80 -v $volume:/data \
    ghcr.io/huggingface/text-generation-inference:2.0 \
    --model-id $model --quantize eetq
```

**Sources:** [docs/source/deployment/tgi.rst:106-134]()

## Multi-GPU Deployment and Scaling

TGI supports tensor parallelism across multiple GPUs using the `--num-shard` parameter:

```mermaid
graph TB
    subgraph "Load Balancer Layer"
        LB["Load Balancer<br/>Request Distribution"]
    end
    
    subgraph "TGI Instance"
        COORDINATOR["Model Coordinator<br/>Tensor Parallel Coordinator"]
        
        subgraph "GPU Shards"
            SHARD0["GPU 0<br/>Model Shard 0"]
            SHARD1["GPU 1<br/>Model Shard 1"]
            SHARDN["GPU N<br/>Model Shard N"]
        end
        
        NCCL["NCCL Communication<br/>--shm-size 1g required"]
    end
    
    subgraph "Memory Configuration"
        BATCH_TOKENS["--max-batch-prefill-tokens<br/>Batch Processing Control"]
        TOTAL_TOKENS["--max-total-tokens<br/>Total Context Limit"]
        INPUT_TOKENS["--max-input-tokens<br/>Input Length Limit"]
    end
    
    LB --> COORDINATOR
    COORDINATOR --> SHARD0
    COORDINATOR --> SHARD1
    COORDINATOR --> SHARDN
    
    SHARD0 <--> NCCL
    SHARD1 <--> NCCL
    SHARDN <--> NCCL
    
    COORDINATOR --> BATCH_TOKENS
    COORDINATOR --> TOTAL_TOKENS
    COORDINATOR --> INPUT_TOKENS
```

### Multi-GPU Configuration

The `--num-shard` parameter distributes model layers across GPUs:

```bash
model=Qwen/Qwen3-32B-Instruct
docker run --gpus all --shm-size 1g -p 8080:80 -v $volume:/data \
    ghcr.io/huggingface/text-generation-inference:2.0 \
    --model-id $model --num-shard 4
```

### Memory Management

Large context windows require careful memory parameter tuning:

```bash
docker run --gpus all --shm-size 1g -p 8080:80 -v $volume:/data \
    ghcr.io/huggingface/text-generation-inference:2.0 \
    --model-id $model \
    --max-batch-prefill-tokens 4096 \
    --max-total-tokens 4096 \
    --max-input-tokens 2048
```

**Sources:** [docs/source/deployment/tgi.rst:138-190]()

## Performance Optimization Features

### Speculative Decoding

Speculative decoding reduces per-token latency by predicting future tokens:

```bash
docker run --gpus all --shm-size 1g -p 8080:80 -v $volume:/data \
    ghcr.io/huggingface/text-generation-inference:2.0 \
    --model-id $model --speculate 2
```

The `--speculate` parameter controls the number of tokens to speculate. Performance gains vary by task type, with optimal results for code generation and repetitive text.

### Hardware-Specific Optimizations

TGI supports multiple hardware backends:

| Hardware | Configuration | Use Case |
|----------|---------------|----------|
| NVIDIA GPUs | `--gpus all` | Standard deployment |
| AMD GPUs | ROCm support | AMD hardware |
| Intel Gaudi | `tgi-gaudi` image | Intel accelerators |
| AWS Inferentia | Inferentia support | AWS deployment |

**Sources:** [docs/source/deployment/tgi.rst:151-167]()

## Framework Integration Patterns

Different serving frameworks provide specialized capabilities:

```mermaid
graph TB
    subgraph "Framework Capabilities"
        TGI_FEATURES["TGI Framework<br/>- Docker deployment<br/>- Tensor parallelism<br/>- Speculative decoding<br/>- HF ecosystem"]
        
        VLLM_FEATURES["vLLM Framework<br/>- High throughput<br/>- PagedAttention<br/>- Tool calling<br/>- Continuous batching"]
        
        SGLANG_FEATURES["SGLang Framework<br/>- Structured generation<br/>- Reasoning modes<br/>- Grammar constraints<br/>- Fast inference"]
    end
    
    subgraph "API Standards"
        OPENAI_COMPAT["OpenAI API<br/>/v1/chat/completions<br/>/v1/completions"]
    end
    
    subgraph "Deployment Targets"
        PROD_DEPLOY["Production Deployment<br/>Containerized services"]
        DEV_DEPLOY["Development Deployment<br/>Local testing"]
        CLOUD_DEPLOY["Cloud Deployment<br/>Managed services"]
    end
    
    TGI_FEATURES --> OPENAI_COMPAT
    VLLM_FEATURES --> OPENAI_COMPAT
    SGLANG_FEATURES --> OPENAI_COMPAT
    
    OPENAI_COMPAT --> PROD_DEPLOY
    OPENAI_COMPAT --> DEV_DEPLOY
    OPENAI_COMPAT --> CLOUD_DEPLOY
```

### Framework Selection Criteria

| Use Case | Recommended Framework | Key Benefits |
|----------|----------------------|--------------|
| Production serving | TGI | Docker packaging, enterprise features |
| High-throughput batch | vLLM | PagedAttention, continuous batching |
| Structured generation | SGLang | Grammar constraints, reasoning modes |
| Quick development | HF Transformers | Direct library integration |

**Sources:** [docs/source/deployment/tgi.rst:1-25](), [docs/source/framework/LlamaIndex.rst:1-142]()

## Container and Service Management

### Docker Configuration Best Practices

Essential Docker parameters for production deployment:

| Parameter | Purpose | Recommendation |
|-----------|---------|----------------|
| `--gpus all` | GPU access | Required for GPU inference |
| `--shm-size 1g` | Shared memory | Required for NCCL performance |
| `-p 8080:80` | Port mapping | Standard HTTP port mapping |
| `-v $volume:/data` | Model caching | Persistent model storage |

### Health Checks and Monitoring

TGI provides health endpoints for container orchestration:

```bash
# Health check endpoint
curl http://localhost:8080/health

# Metrics endpoint (if enabled)
curl http://localhost:8080/metrics
```

### Environment Variable Configuration

Common environment variables for TGI deployment:

| Variable | Purpose | Example |
|----------|---------|---------|
| `CUDA_VISIBLE_DEVICES` | GPU selection | `0,1,2,3` |
| `NCCL_DEBUG` | NCCL debugging | `INFO` |
| `HF_TOKEN` | Hugging Face auth | `hf_xxxxx` |

**Sources:** [docs/source/deployment/tgi.rst:23-39](), [docs/source/deployment/tgi.rst:140-148]()

## Common Deployment Issues and Solutions

### Memory Management Issues

Long context support requires careful parameter tuning to avoid OOM errors:

```bash
# Conservative settings for large models
--max-batch-prefill-tokens 4096
--max-total-tokens 4096  
--max-input-tokens 2048

# Aggressive settings for smaller models
--max-batch-prefill-tokens 16384
--max-total-tokens 32768
--max-input-tokens 16384
```

### Multi-GPU Communication

NCCL requires shared memory configuration for optimal performance:

```bash
# Required for multi-GPU deployments
--shm-size 1g

# Alternative: use host IPC
--ipc=host
```

### Model Loading and Caching

Persistent volume mounting prevents repeated model downloads:

```bash
# Create persistent model cache
mkdir -p ./model_cache
volume=$PWD/model_cache

# Mount as data directory
-v $volume:/data
```

**Sources:** [docs/source/deployment/tgi.rst:181-190]()

---

# Page: Multi-Cloud Deployment with SkyPilot

# Multi-Cloud Deployment with SkyPilot

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/locales/zh_CN/LC_MESSAGES/deployment/skypilot.po](docs/locales/zh_CN/LC_MESSAGES/deployment/skypilot.po)
- [docs/source/deployment/skypilot.rst](docs/source/deployment/skypilot.rst)

</details>



This document covers deploying Qwen3 models across multiple cloud providers using SkyPilot, a framework for cost-optimized, high-availability LLM serving. SkyPilot automatically selects the cheapest available resources across clouds while maximizing GPU availability and providing managed execution.

For local deployment options, see [Local Execution with llama.cpp](#4.1) and [Local Execution with Ollama](#4.2). For specialized hardware deployment, see [Specialized Hardware Deployment](#5.2).

## SkyPilot Overview

SkyPilot is a framework designed for running LLMs, AI workloads, and batch jobs on any cloud infrastructure. It provides automatic cost optimization by selecting the cheapest available resources across multiple cloud providers and regions while maintaining high availability.

### Key Benefits

| Feature | Description |
|---------|-------------|
| **Multi-Cloud Availability** | Utilizes resource pools across multiple regions and cloud providers |
| **Cost Optimization** | Automatically selects cheapest resources with no managed solution markups |
| **Auto-Scaling** | Scales to multiple replicas across different locations and accelerators |
| **Data Privacy** | Everything stays in your cloud account (VMs and storage) |
| **Private Execution** | Completely private - no external access to chat history |

### SkyPilot Architecture

```mermaid
graph TB
    subgraph "User Interface"
        CLI["sky CLI Commands"]
        YAML["YAML Configuration Files"]
    end
    
    subgraph "SkyPilot Core"
        SCHEDULER["Cost-Aware Scheduler"]
        SERVE["SkyPilot Serve"]
        MONITOR["Health Monitor"]
    end
    
    subgraph "Multi-Cloud Resources"
        AWS["AWS EC2 Instances"]
        GCP["Google Cloud Compute"]
        AZURE["Azure Virtual Machines"]
        LAMBDA["Lambda Labs"]
        RUNPOD["RunPod"]
    end
    
    subgraph "Qwen3 Deployment"
        VLLM["vLLM Server"]
        ENDPOINT["OpenAI-Compatible API"]
        REPLICAS["Multiple Model Replicas"]
    end
    
    CLI --> SCHEDULER
    YAML --> SCHEDULER
    SCHEDULER --> AWS
    SCHEDULER --> GCP
    SCHEDULER --> AZURE
    SCHEDULER --> LAMBDA
    SCHEDULER --> RUNPOD
    
    SERVE --> MONITOR
    MONITOR --> REPLICAS
    
    AWS --> VLLM
    GCP --> VLLM
    AZURE --> VLLM
    
    VLLM --> ENDPOINT
    REPLICAS --> ENDPOINT
```

Sources: [docs/source/deployment/skypilot.rst:10-22]()

## Installation and Setup

### Installing SkyPilot

SkyPilot supports installation with various cloud provider integrations. The installation process varies depending on which cloud providers you have access to.

```bash
# Install SkyPilot with specific cloud providers
pip install "skypilot-nightly[aws,gcp]"

# Available cloud providers:
# aws, gcp, azure, oci, lambda, runpod, fluidstack, 
# paperspace, cudo, ibm, scp, vsphere, kubernetes
```

After installation, verify cloud access configuration:

```bash
sky check
```

### Docker Alternative

For containerized environments, use the official SkyPilot Docker image:

```bash
# NOTE: '--platform linux/amd64' needed for Apple Silicon Macs
docker run --platform linux/amd64 \
  -td --rm --name sky \
  -v "$HOME/.sky:/root/.sky:rw" \
  -v "$HOME/.aws:/root/.aws:rw" \
  -v "$HOME/.config/gcloud:/root/.config/gcloud:rw" \
  berkeleyskypilot/skypilot-nightly

docker exec -it sky /bin/bash
```

Sources: [docs/source/deployment/skypilot.rst:23-61]()

## Single Instance Deployment

### Basic Qwen3 Deployment

Deploy Qwen3 models on a single instance using SkyPilot's YAML configuration system. The deployment uses vLLM as the serving backend with an OpenAI-compatible API.

```mermaid
graph LR
    subgraph "Deployment Flow"
        YAML["serve-qwen3.yaml"]
        LAUNCH["sky launch command"]
        INSTANCE["Cloud Instance"]
        VLLM_SERVER["vLLM Server Process"]
        API_ENDPOINT["OpenAI API Endpoint"]
    end
    
    subgraph "API Interactions"
        COMPLETION["/v1/completions"]
        CHAT["/v1/chat/completions"]
        STATUS["sky status --ip"]
    end
    
    YAML --> LAUNCH
    LAUNCH --> INSTANCE
    INSTANCE --> VLLM_SERVER
    VLLM_SERVER --> API_ENDPOINT
    API_ENDPOINT --> COMPLETION
    API_ENDPOINT --> CHAT
    STATUS --> INSTANCE
```

### Launching a Qwen3 Service

```bash
# Launch Qwen3 service on cheapest available GPU
sky launch -c qwen3 serve-qwen3.yaml
```

### Making API Requests

Once deployed, interact with the Qwen3 model through standard OpenAI-compatible endpoints:

```bash
# Get instance IP
IP=$(sky status --ip qwen3)

# Text completion request
curl -L http://$IP:8000/v1/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "Qwen/Qwen3-7B-Instruct",
    "prompt": "My favorite food is",
    "max_tokens": 512
  }' | jq -r '.choices[0].text'

# Chat completion request
curl -L http://$IP:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "Qwen/Qwen3-7B-Instruct",
    "messages": [
      {
        "role": "system",
        "content": "You are Qwen, created by Alibaba Cloud. You are a helpful assistant."
      },
      {
        "role": "user",
        "content": "What is the best approach for multi-cloud deployment?"
      }
    ],
    "max_tokens": 512
  }' | jq -r '.choices[0].message.content'
```

Sources: [docs/source/deployment/skypilot.rst:62-110]()

## Multi-Replica Scaling with SkyPilot Serve

### SkyPilot Serve Architecture

SkyPilot Serve provides automatic scaling, load balancing, and health monitoring for Qwen3 deployments across multiple cloud instances.

```mermaid
graph TB
    subgraph "SkyPilot Serve Control Plane"
        SERVE_UP["sky serve up command"]
        LOAD_BALANCER["Built-in Load Balancer"]
        HEALTH_MONITOR["Health Monitor"]
        AUTOSCALER["Auto Scaler"]
    end
    
    subgraph "Multi-Cloud Replicas"
        REPLICA1["Replica 1<br/>Azure A100-80GB"]
        REPLICA2["Replica 2<br/>GCP L4"]
        REPLICA3["Replica 3<br/>AWS H100"]
    end
    
    subgraph "Client Access"
        CLIENT["Client Requests"]
        ENDPOINT["Single Endpoint"]
        ROUTING["Request Routing"]
    end
    
    SERVE_UP --> LOAD_BALANCER
    LOAD_BALANCER --> REPLICA1
    LOAD_BALANCER --> REPLICA2
    LOAD_BALANCER --> REPLICA3
    
    HEALTH_MONITOR --> REPLICA1
    HEALTH_MONITOR --> REPLICA2
    HEALTH_MONITOR --> REPLICA3
    
    AUTOSCALER --> REPLICA1
    AUTOSCALER --> REPLICA2
    AUTOSCALER --> REPLICA3
    
    CLIENT --> ENDPOINT
    ENDPOINT --> ROUTING
    ROUTING --> LOAD_BALANCER
```

### Launching Multi-Replica Service

```bash
# Start multi-replica Qwen3 service
sky serve up -n qwen3 ./serve-qwen3.yaml
```

This command:
- Starts multiple replicas on the cheapest available locations
- Automatically manages replica health and restarts
- Provides autoscaling based on request load
- Returns a single endpoint for all requests

### Monitoring Service Status

```bash
# Check service status
sky serve status qwen3
```

Example output showing multi-cloud deployment:

```
Services
NAME    VERSION  UPTIME  STATUS   REPLICAS  ENDPOINT            
qwen3   1        -       READY    3/3       3.85.107.228:30002  

Service Replicas
SERVICE_NAME  ID  VERSION  IP  LAUNCHED    RESOURCES                   STATUS REGION  
qwen3         1   1        -   5 mins ago  1x Azure({'A100-80GB': 4}) READY  eastus  
qwen3         2   1        -   5 mins ago  1x GCP({'L4': 8})          READY  us-east4-a 
qwen3         3   1        -   4 mins ago  1x AWS({'H100': 2})        READY  us-west-2
```

### Accessing Multi-Replica Service

```bash
# Get service endpoint
ENDPOINT=$(sky serve status --endpoint qwen3)

# Send request to load-balanced endpoint
curl -L http://$ENDPOINT/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "Qwen/Qwen3-7B-Instruct",
    "messages": [
      {
        "role": "system",
        "content": "You are a helpful coding assistant."
      },
      {
        "role": "user",
        "content": "Show me Python code for implementing a binary search algorithm."
      }
    ],
    "max_tokens": 512
  }' | jq -r '.choices[0].message.content'
```

Sources: [docs/source/deployment/skypilot.rst:111-180]()

## GUI Access with FastChat

### FastChat Integration Architecture

```mermaid
graph LR
    subgraph "GUI Components"
        FASTCHAT["FastChat GUI Server"]
        GRADIO["Gradio Web Interface"]
        WEB_UI["Chat Web UI"]
    end
    
    subgraph "SkyPilot Backend"
        ENDPOINT_VAR["ENDPOINT Environment Variable"]
        SERVE_STATUS["sky serve status --endpoint"]
        QWEN3_SERVICE["Qwen3 Service Replicas"]
    end
    
    subgraph "User Access"
        BROWSER["Web Browser"]
        GRADIO_LINK["Gradio Public Link"]
    end
    
    SERVE_STATUS --> ENDPOINT_VAR
    ENDPOINT_VAR --> FASTCHAT
    FASTCHAT --> QWEN3_SERVICE
    FASTCHAT --> GRADIO
    GRADIO --> GRADIO_LINK
    BROWSER --> GRADIO_LINK
```

### Launching Chat GUI

```bash
# Start FastChat GUI connected to Qwen3 service
sky launch -c qwen3-gui ./gui.yaml --env ENDPOINT=$(sky serve status --endpoint qwen3)
```

The GUI provides:
- Web-based chat interface
- Real-time interaction with Qwen3 models
- Configurable temperature and top_p parameters
- Public Gradio link for remote access

Example Gradio output:
```
| INFO | stdout | Running on public URL: https://6141e84201ce0bb4ed.gradio.live
```

Sources: [docs/source/deployment/skypilot.rst:181-203]()

## Cost Optimization and Monitoring

### Cost-Aware Resource Selection

| Cloud Provider | GPU Type | Cost/Hour | Availability |
|---------------|----------|-----------|--------------|
| Lambda Labs | H100 | $1.99 | High |
| RunPod | A100-80GB | $1.89 | Medium |
| AWS | A100 | $4.10 | High |
| GCP | L4 | $0.60 | High |
| Azure | A100-80GB | $3.67 | Medium |

SkyPilot automatically selects the most cost-effective option based on:
- Real-time pricing across providers
- GPU availability and performance requirements
- Regional proximity to users
- Historical reliability metrics

### Monitoring Commands

```bash
# Check all running services
sky serve status

# Monitor specific service health
sky serve logs qwen3

# View detailed resource usage
sky status --all

# Terminate services to stop costs
sky serve down qwen3
sky down qwen3
```

### Auto-Scaling Configuration

SkyPilot Serve automatically handles:
- **Scale Up**: Adds replicas when request queue length exceeds threshold
- **Scale Down**: Removes idle replicas after cooldown period
- **Health Checks**: Replaces unhealthy instances automatically
- **Cost Optimization**: Continuously selects cheapest available resources

Sources: [docs/source/deployment/skypilot.rst:152-156]()

## Summary

SkyPilot provides a robust framework for deploying Qwen3 models across multiple cloud providers with automatic cost optimization and high availability. The key benefits include:

- **Multi-Cloud Flexibility**: Deploy across AWS, GCP, Azure, and specialized GPU providers
- **Cost Optimization**: Automatic selection of cheapest available resources
- **High Availability**: Multi-replica deployments with automatic failover
- **Standard APIs**: OpenAI-compatible endpoints for easy integration
- **Auto-Scaling**: Dynamic replica management based on load

For advanced deployment configurations and performance tuning, see [Advanced Configuration and Optimization](#6.2). For framework integration patterns, see [Framework Integration and Applications](#7).

Sources: [docs/source/deployment/skypilot.rst:204-210]()

---

# Page: Specialized Hardware Deployment

# Specialized Hardware Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/gcu-support/README.md](examples/gcu-support/README.md)
- [examples/gcu-support/gcu_demo.py](examples/gcu-support/gcu_demo.py)

</details>



This document covers deployment of Qwen3 models on specialized hardware accelerators, focusing on Graphics Compute Unit (GCU) devices and other non-standard compute platforms. For standard cloud deployment across multiple providers, see [Multi-Cloud Deployment with SkyPilot](#5.1). For general performance optimization techniques, see [Advanced Configuration and Optimization](#6.2).

## GCU Hardware Support

The Qwen3 system provides native support for Graphics Compute Unit (GCU) accelerators through the `torch_gcu` backend. GCU devices offer specialized compute capabilities optimized for large language model inference workloads.

### GCU Deployment Architecture

```mermaid
flowchart TD
    subgraph "Host Environment"
        DRIVER["TopsRider Driver<br/>TopsRider_i3x_<version>"]
        DOCKER["Docker Container<br/>qic_ubuntu_2004_gcc9:1.4.4"]
    end
    
    subgraph "GCU Runtime Stack"
        TORCH_GCU["torch_gcu<br/>Backend Library"]
        TOPS_SDK["TOPS SDK<br/>Hardware Abstraction"]
        TRANSFER["transfer_to_gcu<br/>Memory Transfer"]
    end
    
    subgraph "Qwen3 Integration"
        TRANSFORMERS["AutoModelForCausalLM<br/>model.to('gcu')"]
        VLLM_GCU["vLLM GCU<br/>--device gcu"]
        GCU_DEMO["gcu_demo.py<br/>Example Implementation"]
    end
    
    subgraph "GCU Hardware"
        GCU_DEVICE["GCU Device<br/>ENFLAME_VISIBLE_DEVICES"]
        MEMORY["GCU Memory<br/>Model Storage"]
    end
    
    DRIVER --> DOCKER
    DOCKER --> TORCH_GCU
    TORCH_GCU --> TOPS_SDK
    TORCH_GCU --> TRANSFER
    
    TRANSFORMERS --> TORCH_GCU
    VLLM_GCU --> TORCH_GCU
    GCU_DEMO --> TRANSFORMERS
    
    TOPS_SDK --> GCU_DEVICE
    TRANSFER --> MEMORY
    
    DOCKER -.-> |"Resource Isolation"| GCU_DEVICE
```

**Sources:** [examples/gcu-support/README.md:1-78](), [examples/gcu-support/gcu_demo.py:1-40]()

## Environment Configuration

### Driver and Container Setup

The GCU deployment requires specific driver installation and containerized environment setup:

| Component | Purpose | Configuration |
|-----------|---------|--------------|
| `TopsRider_i3x_<version>_deb_amd64.run` | Hardware driver | System-level installation |
| Docker container | Isolated runtime | `artifact.enflame.cn/enflame_docker_images/ubuntu/qic_ubuntu_2004_gcc9:1.4.4` |
| `ENFLAME_VISIBLE_DEVICES` | Resource isolation | Environment variable for GCU selection |
| `torch-gcu-2` | PyTorch backend | SDK component installation |
| `tops-sdk` | Hardware SDK | Low-level device access |

The container initialization includes resource isolation and privilege escalation:

```bash
docker run -itd -e ENFLAME_VISIBLE_DEVICES=2 --name qwen-infer \
  -v <project_path>:/work -v /root/:/root/ --privileged --network host \
  artifact.enflame.cn/enflame_docker_images/ubuntu/qic_ubuntu_2004_gcc9:1.4.4 bash
```

**Sources:** [examples/gcu-support/README.md:13-36]()

### Dependency Installation

The GCU runtime requires specific Python library versions:

| Library | Version | Purpose |
|---------|---------|---------|
| `transformers` | 4.40.2 | Model loading and inference |
| `accelerate` | Latest | Memory management and device placement |
| `torch_gcu` | SDK bundled | GCU backend for PyTorch |

**Sources:** [examples/gcu-support/README.md:33-36]()

## GCU Inference Implementation

### PyTorch Native Inference

The GCU integration follows the standard PyTorch device pattern with minimal code modifications:

```mermaid
sequenceDiagram
    participant APP as "Application Code"
    participant TORCH_GCU as "torch_gcu"
    participant MODEL as "AutoModelForCausalLM"
    participant GCU as "GCU Device"
    
    APP->>TORCH_GCU: import torch_gcu
    APP->>TORCH_GCU: from torch_gcu import transfer_to_gcu
    APP->>MODEL: AutoModelForCausalLM.from_pretrained()
    APP->>MODEL: device_map="auto"
    MODEL->>TORCH_GCU: .to("gcu")
    TORCH_GCU->>GCU: transfer_to_gcu()
    APP->>MODEL: model.generate(**inputs)
    MODEL->>GCU: inference execution
    GCU-->>MODEL: generated_ids
    MODEL-->>APP: response tokens
```

The core implementation pattern requires two key imports and device specification:

- Import `torch_gcu` backend library [examples/gcu-support/gcu_demo.py:2]()
- Import `transfer_to_gcu` for memory management [examples/gcu-support/gcu_demo.py:3]()
- Set device to `"gcu"` instead of `"cuda"` [examples/gcu-support/gcu_demo.py:10]()

**Sources:** [examples/gcu-support/gcu_demo.py:1-10](), [examples/gcu-support/README.md:54-69]()

### Model Loading and Inference Pattern

The GCU inference follows standard Transformers patterns with device-specific modifications:

```python
model = AutoModelForCausalLM.from_pretrained(
    model_name,
    torch_dtype="auto",
    device_map="auto"
)
```

Input tensor transfer to GCU device:
```python
model_inputs = tokenizer([text], return_tensors="pt").to(device)
```

**Sources:** [examples/gcu-support/gcu_demo.py:12-29]()

### vLLM GCU Integration

The vLLM serving framework provides native GCU support through device specification:

```bash
python -m vllm.entrypoints.openai.api_server \
  --served-model-name Qwen2.5-7B-Instruct \
  --model Qwen/Qwen2.5-7B-Instruct \
  --device gcu
```

This enables OpenAI-compatible API endpoints with GCU acceleration for high-throughput serving scenarios.

**Sources:** [examples/gcu-support/README.md:71-77]()

## Resource Management

### Device Isolation and Multi-GCU Setup

GCU resource management uses environment variable-based device selection:

| Configuration | Device Selection | Use Case |
|---------------|------------------|----------|
| `ENFLAME_VISIBLE_DEVICES=2` | Single GCU (device 2) | Development/testing |
| `ENFLAME_VISIBLE_DEVICES=0,1,2,3` | Multi-GCU | Production scaling |

The Docker container provides hardware isolation while maintaining necessary privileges for device access.

**Sources:** [examples/gcu-support/README.md:18-19]()

### Memory and Compute Optimization

GCU deployment leverages PyTorch's automatic device placement through `device_map="auto"`, which handles:

- Model sharding across available GCU memory
- Automatic tensor placement optimization
- Memory-efficient loading for large models

The `transfer_to_gcu` function manages explicit memory transfers when automatic placement requires manual control.

**Sources:** [examples/gcu-support/gcu_demo.py:15](), [examples/gcu-support/README.md:62]()

## Integration Patterns

### Error Handling and Fallback

The GCU integration includes graceful fallback handling for environments without GCU support:

```python
try:
    import torch_gcu
    from torch_gcu import transfer_to_gcu
except Exception as e:
    print(e)
    # Fallback to CPU/CUDA execution
```

This pattern ensures code portability across different hardware configurations.

**Sources:** [examples/gcu-support/gcu_demo.py:1-5]()

### Framework Compatibility

The GCU support maintains compatibility with standard Qwen3 usage patterns:

- Standard `AutoTokenizer` and `AutoModelForCausalLM` interfaces
- Consistent chat template application
- Compatible generation parameters and output processing

**Sources:** [examples/gcu-support/gcu_demo.py:17-39]()

---

# Page: Model Optimization and Performance

# Model Optimization and Performance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/framework/Langchain.rst](docs/source/framework/Langchain.rst)
- [docs/source/quantization/awq.md](docs/source/quantization/awq.md)
- [docs/source/quantization/gptq.md](docs/source/quantization/gptq.md)
- [docs/source/run_locally/mlx-lm.md](docs/source/run_locally/mlx-lm.md)
- [docs/source/run_locally/ollama.md](docs/source/run_locally/ollama.md)

</details>



This document covers techniques for optimizing Qwen3 models to improve inference performance, reduce memory consumption, and enable deployment on resource-constrained environments. The focus is on quantization methods, memory management strategies, and hardware-specific optimizations.

For deployment-specific performance tuning, see [Deployment and Serving](#5). For comprehensive performance evaluation methodologies, see [Performance Benchmarking](#6.1). For advanced deployment configurations, see [Advanced Configuration and Optimization](#6.2).

## Optimization Overview

Model optimization for Qwen3 involves several key strategies to balance performance, memory usage, and model quality. The primary optimization techniques include weight quantization, memory mapping optimizations, and hardware-specific acceleration.

```mermaid
graph TB
    subgraph "Quantization Methods"
        AWQ["AWQ<br/>Activation-aware Weight Quantization"]
        GPTQ["GPTQ<br/>GPT-like model quantization"]
        MLX_QUANT["MLX Quantization<br/>Apple Silicon optimization"]
        GGUF["GGUF Format<br/>llama.cpp compatible"]
    end
    
    subgraph "Model Loading Strategies"
        TORCH_DTYPE["torch_dtype='auto'<br/>Automatic precision selection"]
        DEVICE_MAP["device_map='auto'<br/>Multi-GPU distribution"]
        SAFETENSORS["SafeTensors<br/>Memory-efficient loading"]
    end
    
    subgraph "Deployment Targets"
        TRANSFORMERS["transformers library"]
        VLLM["vLLM server"]
        LLAMACPP["llama.cpp"]
        OLLAMA["Ollama platform"]
    end
    
    AWQ --> TRANSFORMERS
    AWQ --> VLLM
    GPTQ --> TRANSFORMERS
    GPTQ --> VLLM
    MLX_QUANT --> MLX["MLX framework"]
    GGUF --> LLAMACPP
    GGUF --> OLLAMA
    
    TORCH_DTYPE --> TRANSFORMERS
    DEVICE_MAP --> TRANSFORMERS
    SAFETENSORS --> TRANSFORMERS
```

Sources: [docs/source/quantization/awq.md:1-178](), [docs/source/quantization/gptq.md:1-300](), [docs/source/run_locally/mlx-lm.md:1-65](), [docs/source/framework/Langchain.rst:36-40]()

## AWQ Quantization

AWQ (Activation-aware Weight Quantization) provides hardware-friendly 4-bit weight quantization that achieves significant performance improvements while maintaining model quality.

### Performance Characteristics

AWQ quantization delivers:
- 3x speedup compared to FP16
- 3x reduction in memory requirements
- Hardware-optimized kernels for efficient inference

### Basic Usage with Transformers

```python
from transformers import AutoModelForCausalLM, AutoTokenizer

model_name = "Qwen/Qwen2.5-7B-Instruct-AWQ"

model = AutoModelForCausalLM.from_pretrained(
    model_name, 
    device_map="auto",
)
```

### Integration with vLLM

AWQ models integrate seamlessly with vLLM for high-throughput serving:

```bash
vllm serve Qwen/Qwen2.5-7B-Instruct-AWQ
```

The vLLM integration automatically detects AWQ quantization and applies optimized kernels. For optimal performance, use `vllm>=0.6.1`.

### Custom Model Quantization

The `AutoAWQForCausalLM` class provides quantization capabilities for custom models:

```python
from awq import AutoAWQForCausalLM
from transformers import AutoTokenizer

# Quantization configuration
quant_config = { 
    "zero_point": True, 
    "q_group_size": 128, 
    "w_bit": 4, 
    "version": "GEMM" 
}

model = AutoAWQForCausalLM.from_pretrained(model_path, device_map="auto", safetensors=True)
model.quantize(tokenizer, quant_config=quant_config, calib_data=calibration_data)
model.save_quantized(quant_path, safetensors=True, shard_size="4GB")
```

Sources: [docs/source/quantization/awq.md:7-178]()

## GPTQ Quantization

GPTQ provides one-shot weight quantization using approximate second-order information, supporting both Int4 and Int8 precision levels with flexible configuration options.

### Quantization Variants

| Variant | Precision | Use Case |
|---------|-----------|-----------|
| GPTQ-Int4 | 4-bit | Maximum compression |
| GPTQ-Int8 | 8-bit | Balanced quality/size |

### Advanced Configuration

The `BaseQuantizeConfig` class provides detailed quantization control:

```python
from auto_gptq import AutoGPTQForCausalLM, BaseQuantizeConfig

quantize_config = BaseQuantizeConfig(
    bits=8,  # 4 or 8
    group_size=128,
    damp_percent=0.01,
    desc_act=False,  # False for faster inference
    static_groups=False,
    sym=True,
    true_sequential=True,
    model_name_or_path=None,
    model_file_base_name="model"
)
```

### Multi-GPU Loading Strategy

For large models, GPTQ supports multi-GPU deployment through `max_memory` configuration:

```python
model = AutoGPTQForCausalLM.from_pretrained(
    model_path,
    quantize_config,
    max_memory={i: "20GB" for i in range(4)}
)
```

### Known Performance Issues

```mermaid
graph TD
    subgraph "Performance Issues"
        STOP_ISSUE["Qwen2.5-72B-Instruct-GPTQ-Int4<br/>Generation stopping issues"]
        MULTI_GPU["Qwen2.5-32B-Instruct-GPTQ-Int4<br/>Multi-GPU deployment issues"]
    end
    
    subgraph "Workarounds"
        FP16["Use FP16 original model"]
        AWQ_ALT["Use AWQ variants"]
        LLAMACPP_ALT["Use llama.cpp models"]
        SINGLE_GPU["Single GPU deployment"]
        INT8_ALT["Use GPTQ-Int8 variants"]
    end
    
    STOP_ISSUE --> FP16
    STOP_ISSUE --> AWQ_ALT
    STOP_ISSUE --> LLAMACPP_ALT
    
    MULTI_GPU --> AWQ_ALT
    MULTI_GPU --> INT8_ALT
    MULTI_GPU --> SINGLE_GPU
```

Sources: [docs/source/quantization/gptq.md:222-242]()

## Hardware-Specific Optimizations

### Apple Silicon with MLX

MLX provides optimized inference for Apple Silicon with built-in quantization support:

```python
from mlx_lm import load, generate

model, tokenizer = load(
    'Qwen/Qwen2.5-7B-Instruct-MLX', 
    tokenizer_config={"eos_token": "<|im_end|>"}
)
```

### MLX Model Conversion

The `mlx_lm.convert` command enables quantization during conversion:

```bash
mlx_lm.convert --hf-path Qwen/Qwen2.5-7B-Instruct --mlx-path mlx/Qwen2.5-7B-Instruct/ -q
```

The `-q` flag enables quantization for reduced model size and improved inference speed on Apple Silicon.

Sources: [docs/source/run_locally/mlx-lm.md:1-65]()

## Memory Management Strategies

### Automatic Device Mapping

The `device_map="auto"` parameter enables automatic distribution across available GPUs:

```python
model = AutoModelForCausalLM.from_pretrained(
    model_name,
    torch_dtype="auto",
    device_map="auto"
)
```

### Precision Selection

Automatic precision selection optimizes memory usage while maintaining performance:

```mermaid
graph LR
    subgraph "Memory Optimization Parameters"
        AUTO_DTYPE["torch_dtype='auto'<br/>Automatic precision"]
        AUTO_DEVICE["device_map='auto'<br/>Multi-GPU distribution"]
        SAFETENSORS["safetensors=True<br/>Efficient loading"]
    end
    
    subgraph "Model Loading"
        HF_LOAD["AutoModelForCausalLM.from_pretrained()"]
        AWQ_LOAD["AutoAWQForCausalLM.from_pretrained()"]
        GPTQ_LOAD["AutoGPTQForCausalLM.from_pretrained()"]
    end
    
    AUTO_DTYPE --> HF_LOAD
    AUTO_DEVICE --> HF_LOAD
    AUTO_DTYPE --> AWQ_LOAD
    AUTO_DEVICE --> AWQ_LOAD
    AUTO_DTYPE --> GPTQ_LOAD
    SAFETENSORS --> AWQ_LOAD
```

Sources: [docs/source/framework/Langchain.rst:36-40](), [docs/source/quantization/awq.md:138](), [docs/source/quantization/gptq.md:158]()

## GGUF Format Optimization

GGUF format provides optimized storage and loading for llama.cpp-compatible deployments, particularly effective for local inference scenarios.

### Ollama Integration

Ollama supports GGUF files through `Modelfile` configuration:

```text
FROM qwen2.5-7b-instruct-q5_0.gguf

PARAMETER temperature 0.7
PARAMETER top_p 0.8
PARAMETER repeat_penalty 1.05
PARAMETER top_k 20
```

### Performance Parameters

Key parameters for optimization in GGUF deployments:

| Parameter | Purpose | Typical Value |
|-----------|---------|---------------|
| `temperature` | Creativity control | 0.7 |
| `top_p` | Nucleus sampling | 0.8 |
| `repeat_penalty` | Repetition control | 1.05 |
| `top_k` | Token selection | 20 |

Sources: [docs/source/run_locally/ollama.md:36-99]()

---

# Page: Performance Benchmarking

# Performance Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/speed-benchmark/README.md](examples/speed-benchmark/README.md)
- [examples/speed-benchmark/README_zh.md](examples/speed-benchmark/README_zh.md)
- [examples/speed-benchmark/requirements-perf-transformers.txt](examples/speed-benchmark/requirements-perf-transformers.txt)
- [examples/speed-benchmark/requirements-perf-vllm.txt](examples/speed-benchmark/requirements-perf-vllm.txt)
- [examples/speed-benchmark/speed_benchmark_transformers.py](examples/speed-benchmark/speed_benchmark_transformers.py)
- [examples/speed-benchmark/speed_benchmark_vllm.py](examples/speed-benchmark/speed_benchmark_vllm.py)

</details>



This document covers the tools and methodologies for benchmarking Qwen3 model performance across different inference engines, configurations, and hardware setups. The benchmarking system provides standardized testing procedures to measure inference speed, throughput, and resource utilization. For deployment optimization techniques, see [Advanced Configuration and Optimization](#6.2). For production deployment setups, see [Multi-Cloud Deployment with SkyPilot](#5.1).

## Overview

The Qwen3 performance benchmarking system supports two primary inference engines and provides both automated tooling and direct scripting approaches for comprehensive performance evaluation.

### Benchmarking Architecture

```mermaid
graph TB
    subgraph "Benchmarking Tools"
        EVALSCOPE["EvalScope Speed Benchmark Tool"]
        DIRECT_SCRIPTS["Direct Python Scripts"]
    end
    
    subgraph "Inference Engines"
        TRANSFORMERS["HuggingFace Transformers"]
        VLLM["vLLM Engine"]
    end
    
    subgraph "Model Sources"
        HF_HUB["HuggingFace Hub"]
        MS_HUB["ModelScope Hub"]
        LOCAL["Local Model Path"]
    end
    
    subgraph "Core Classes"
        SBT["SpeedBenchmarkTransformers"]
        SBV["SpeedBenchmarkVllm"]
    end
    
    subgraph "Output Formats"
        CSV["CSV Results"]
        JSON["JSON Reports"]
    end
    
    EVALSCOPE --> TRANSFORMERS
    EVALSCOPE --> VLLM
    DIRECT_SCRIPTS --> SBT
    DIRECT_SCRIPTS --> SBV
    
    SBT --> TRANSFORMERS
    SBV --> VLLM
    
    TRANSFORMERS --> HF_HUB
    TRANSFORMERS --> MS_HUB
    TRANSFORMERS --> LOCAL
    VLLM --> HF_HUB
    VLLM --> MS_HUB
    VLLM --> LOCAL
    
    SBT --> CSV
    SBV --> CSV
    EVALSCOPE --> JSON
```

Sources: [examples/speed-benchmark/README.md:1-160](), [examples/speed-benchmark/speed_benchmark_transformers.py:19-171](), [examples/speed-benchmark/speed_benchmark_vllm.py:32-259]()

### Test Configuration Matrix

| Parameter | Values | Description |
|-----------|--------|-------------|
| `context_length` | 1, 6144, 14336, 30720, 63488, 129024 | Input sequence length in tokens |
| `generate_length` | 2048 (default) | Output generation length |
| `attn_implementation` | `flash_attention_2`, `eager`, `sdpa` | Attention mechanism |
| `gpu_memory_utilization` | 0.9 (default) | GPU memory usage ratio |
| `max_model_len` | 32768 (default) | Maximum model context window |

Sources: [examples/speed-benchmark/README.md:86-96](), [examples/speed-benchmark/speed_benchmark_transformers.py:119-131]()

## Environment Setup

### HuggingFace Transformers Environment

The transformers-based benchmarking requires specific versions for optimal performance:

```bash
conda create -n qwen_perf_transformers python=3.10
conda activate qwen_perf_transformers

pip install torch==2.3.1
pip install git+https://github.com/AutoGPTQ/AutoGPTQ.git@v0.7.1
pip install git+https://github.com/Dao-AILab/flash-attention.git@v2.5.8
```

Sources: [examples/speed-benchmark/README.md:14-24](), [examples/speed-benchmark/requirements-perf-transformers.txt:1-11]()

### vLLM Environment

For vLLM-based benchmarking:

```bash
conda create -n qwen_perf_vllm python=3.10
conda activate qwen_perf_vllm
pip install -r requirements-perf-vllm.txt
```

Sources: [examples/speed-benchmark/README.md:32-40](), [examples/speed-benchmark/requirements-perf-vllm.txt:1-5]()

## EvalScope Speed Benchmark Tool

The EvalScope tool provides automated model downloading and standardized testing procedures.

### Installation and Basic Usage

```bash
pip install 'evalscope[perf]' -U

# HuggingFace Transformers benchmarking
CUDA_VISIBLE_DEVICES=0 evalscope perf \
 --parallel 1 \
 --model Qwen/Qwen2.5-0.5B-Instruct \
 --attn-implementation flash_attention_2 \
 --max-tokens 2048 \
 --min-tokens 2048 \
 --api local \
 --dataset speed_benchmark

# vLLM benchmarking  
CUDA_VISIBLE_DEVICES=0 evalscope perf \
 --parallel 1 \
 --model Qwen/Qwen2.5-0.5B-Instruct \
 --max-tokens 2048 \
 --min-tokens 2048 \
 --api local_vllm \
 --dataset speed_benchmark
```

### EvalScope Parameter Configuration

```mermaid
graph LR
    subgraph "Core Parameters"
        PARALLEL["--parallel 1"]
        MODEL["--model model_id"]
        API["--api local|local_vllm"]
        DATASET["--dataset speed_benchmark"]
    end
    
    subgraph "Performance Settings"
        ATTN["--attn-implementation"]
        MAX_TOKENS["--max-tokens 2048"]
        MIN_TOKENS["--min-tokens 2048"]
    end
    
    subgraph "Timeout Settings"
        CONNECT_TO["--connect-timeout 6000"]
        READ_TO["--read-timeout 6000"]
    end
    
    subgraph "Output Control"
        LOG_FREQ["--log-every-n-query"]
        RESULTS["outputs/{model_name}/{timestamp}/"]
    end
    
    PARALLEL --> API
    MODEL --> API
    API --> RESULTS
    DATASET --> RESULTS
```

Sources: [examples/speed-benchmark/README.md:54-100]()

## Direct Script-based Benchmarking

### SpeedBenchmarkTransformers Class

The `SpeedBenchmarkTransformers` class provides direct control over transformers-based inference benchmarking:

```bash
python speed_benchmark_transformers.py \
  --model_id_or_path Qwen/Qwen2.5-0.5B-Instruct \
  --context_length 1 \
  --gpus 0 \
  --use_modelscope \
  --outputs_dir outputs/transformers
```

#### Key Methods and Configuration

The class implements several critical methods for benchmarking workflow:

- `__init__()` method at [examples/speed-benchmark/speed_benchmark_transformers.py:30-58]() initializes the model and tokenizer
- `run()` method at [examples/speed-benchmark/speed_benchmark_transformers.py:59-122]() executes the benchmark and collects metrics
- `save_result()` static method at [examples/speed-benchmark/speed_benchmark_transformers.py:124-132]() outputs results in CSV format

Sources: [examples/speed-benchmark/speed_benchmark_transformers.py:19-171]()

### SpeedBenchmarkVllm Class  

The `SpeedBenchmarkVllm` class handles vLLM-specific benchmarking with advanced configuration options:

```bash
python speed_benchmark_vllm.py \
  --model_id_or_path Qwen/Qwen2.5-0.5B-Instruct \
  --context_length 1 \
  --max_model_len 32768 \
  --gpus 0 \
  --gpu_memory_utilization 0.9 \
  --outputs_dir outputs/vllm
```

#### vLLM-Specific Configuration

```mermaid
graph TB
    subgraph "SpeedBenchmarkVllm Class Structure"
        INIT["__init__(experiment_config, sampling_params)"]
        CREATE_QUERY["create_query(length, limited_size)"]
        RUN_INFER["run_infer(query)"]
        RUN["run()"]
        COLLECT_STATS["collect_statistics()"]
    end
    
    subgraph "Configuration Objects"
        EXP_CONFIG["experiment_config dict"]
        SAMPLING["SamplingParams"]
        LLM_KWARGS["llm_kwargs dict"]
    end
    
    subgraph "Key Parameters"
        TP_SIZE["tensor_parallel_size"]
        GPU_MEM["gpu_memory_utilization"]
        MAX_LEN["max_model_len"]
        ENFORCE_EAGER["enforce_eager"]
    end
    
    INIT --> EXP_CONFIG
    INIT --> SAMPLING
    EXP_CONFIG --> LLM_KWARGS
    LLM_KWARGS --> TP_SIZE
    LLM_KWARGS --> GPU_MEM
    LLM_KWARGS --> MAX_LEN
    LLM_KWARGS --> ENFORCE_EAGER
    
    CREATE_QUERY --> RUN_INFER
    RUN_INFER --> COLLECT_STATS
    RUN --> CREATE_QUERY
```

Sources: [examples/speed-benchmark/speed_benchmark_vllm.py:32-259]()

### Query Generation Strategy

Both benchmarking classes implement sophisticated input generation methods:

- For short contexts (< 96 tokens): Simple repetition using `DUMMY_INPUT = '熵'` at [examples/speed-benchmark/speed_benchmark_vllm.py:34]()
- For longer contexts: Chat template application with system and user content at [examples/speed-benchmark/speed_benchmark_vllm.py:79-89]()

The `create_query()` method at [examples/speed-benchmark/speed_benchmark_vllm.py:73-89]() ensures accurate token count matching.

Sources: [examples/speed-benchmark/speed_benchmark_vllm.py:73-89](), [examples/speed-benchmark/speed_benchmark_transformers.py:67-69]()

## Results and Output Format

### Transformers Benchmark Output

The transformers benchmarking produces detailed metrics including:

```json
{
    "model_id_or_path": "Qwen/Qwen2.5-0.5B-Instruct",
    "batch_size": 1,
    "context_length_per_experiment": 1,
    "generate_length_per_experiment": 2048,
    "use_flash_attn": true,
    "tokens_per_second": 125.67,
    "max_gpu_memory_cost_gb": 2.43
}
```

### vLLM Benchmark Output

vLLM benchmarking provides throughput-focused metrics via the `collect_statistics()` method at [examples/speed-benchmark/speed_benchmark_vllm.py:153-169]():

```json
{
    "Model ID": "Qwen/Qwen2.5-0.5B-Instruct",
    "Input Length": 1,
    "Output Length": 2048,
    "TP Size": 1,
    "Average Time (s)": 16.34,
    "Average Throughput (tokens/s)": 125.31
}
```

### File Organization

Results are organized with timestamp-based naming:

```
outputs/
├── transformers/
│   └── Qwen__Qwen2.5-0.5B-Instruct_context_length-1_mmddhhmmss.csv
└── vllm/
    └── Qwen__Qwen2.5-0.5B-Instruct_context_length-1_mmddhhmmss.csv
```

Sources: [examples/speed-benchmark/speed_benchmark_transformers.py:94-120](), [examples/speed-benchmark/speed_benchmark_vllm.py:153-184]()

## Best Practices

### Testing Methodology

1. **Multiple Test Runs**: Conduct at least 3 test runs and compute averages for reliable results
2. **GPU Isolation**: Ensure GPU is idle before testing to avoid interference from other processes  
3. **Warmup Cycles**: The vLLM benchmarker includes warmup iterations via the `warmup` configuration parameter

### Environment Variables

Critical environment variables for optimal performance:

```bash
export VLLM_WORKER_MULTIPROC_METHOD=spawn
export VLLM_ALLOW_LONG_MAX_MODEL_LEN=1
export CUDA_VISIBLE_DEVICES=0,1,2,3  # Specify GPU allocation
```

Sources: [examples/speed-benchmark/speed_benchmark_vllm.py:28-29](), [examples/speed-benchmark/README.md:157-160]()

### Model Hub Configuration

Support for both HuggingFace and ModelScope hubs through conditional imports:

- HuggingFace: Default hub, can specify `HF_ENDPOINT` for mirrors
- ModelScope: Set `--use_modelscope` flag, automatically sets `VLLM_USE_MODELSCOPE=True`

The hub selection is implemented at [examples/speed-benchmark/speed_benchmark_vllm.py:48-54]() and [examples/speed-benchmark/speed_benchmark_transformers.py:44-48]().

Sources: [examples/speed-benchmark/speed_benchmark_vllm.py:48-54](), [examples/speed-benchmark/speed_benchmark_transformers.py:44-48]()

---

# Page: Advanced Configuration and Optimization

# Advanced Configuration and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/locales/zh_CN/LC_MESSAGES/framework/LlamaIndex.po](docs/locales/zh_CN/LC_MESSAGES/framework/LlamaIndex.po)
- [docs/locales/zh_CN/LC_MESSAGES/index.po](docs/locales/zh_CN/LC_MESSAGES/index.po)
- [docs/locales/zh_CN/LC_MESSAGES/quantization/awq.po](docs/locales/zh_CN/LC_MESSAGES/quantization/awq.po)
- [docs/locales/zh_CN/LC_MESSAGES/quantization/gptq.po](docs/locales/zh_CN/LC_MESSAGES/quantization/gptq.po)

</details>



This document covers advanced configuration options and optimization strategies for Qwen3 models across various deployment scenarios. Topics include quantization techniques, deployment configuration, performance tuning, memory optimization, and multi-GPU setup strategies.

## Configuration Architecture Overview

Qwen3 optimization spans multiple layers from model-level quantization to deployment-specific configuration. The optimization strategy depends on the target deployment scenario and performance requirements.

```mermaid
graph TB
    subgraph "Model Optimization Layer"
        QUANTIZATION["Quantization<br/>AWQ, GPTQ, GGUF"]
        THINKING_CONFIG["Thinking Mode Config<br/>thinking_budget, mode_switching"]
        CHAT_TEMPLATE["Chat Template<br/>tokenizer configuration"]
    end
    
    subgraph "Deployment Configuration Layer"
        VLLM_CONFIG["vLLM Configuration<br/>--tensor-parallel-size<br/>--max-model-len"]
        SGLANG_CONFIG["SGLang Configuration<br/>--tp-size<br/>--reasoning-parser"]
        TRANSFORMERS_CONFIG["Transformers Configuration<br/>device_map, torch_dtype"]
        LLAMACPP_CONFIG["llama.cpp Configuration<br/>-ngl, -c, -b"]
    end
    
    subgraph "System Optimization Layer"
        CUDA_CONFIG["CUDA Configuration<br/>CUDA_LAUNCH_BLOCKING<br/>memory management"]
        MULTI_GPU["Multi-GPU Setup<br/>tensor parallel, pipeline parallel"]
        MEMORY_OPT["Memory Optimization<br/>max_memory, offloading"]
    end
    
    QUANTIZATION --> VLLM_CONFIG
    QUANTIZATION --> SGLANG_CONFIG
    QUANTIZATION --> TRANSFORMERS_CONFIG
    QUANTIZATION --> LLAMACPP_CONFIG
    
    THINKING_CONFIG --> VLLM_CONFIG
    THINKING_CONFIG --> SGLANG_CONFIG
    
    VLLM_CONFIG --> MULTI_GPU
    SGLANG_CONFIG --> MULTI_GPU
    TRANSFORMERS_CONFIG --> MEMORY_OPT
    
    MULTI_GPU --> CUDA_CONFIG
    MEMORY_OPT --> CUDA_CONFIG
```

**Sources:** [docs/locales/zh_CN/LC_MESSAGES/quantization/gptq.po:36-57](), [docs/locales/zh_CN/LC_MESSAGES/quantization/awq.po:56-61]()

## Quantization Techniques

## FP8 Quantization

FP8 quantization uses 8-bit floating point representation, providing high precision while reducing memory usage compared to FP16/BF16 models. This technique maintains most of the original model quality with moderate compression.

### Hardware Requirements

FP8 computation requires NVIDIA GPUs with compute capability > 8.9, specifically:
- Ada Lovelace architecture GPUs
- Hopper architecture GPUs  
- Later GPU generations

### Usage with Transformers

Pre-quantized FP8 models are available and can be used directly:

```python
from transformers import pipeline

model_name_or_path = "Qwen/Qwen3-8B-FP8"

generator = pipeline(
    "text-generation", 
    model_name_or_path, 
    torch_dtype="auto", 
    device_map="auto",
)
```

### Known Issues

Multi-GPU deployment with Transformers 4.51.0 has known issues. Workarounds include:
- Setting `CUDA_LAUNCH_BLOCKING=1` environment variable
- Modifying the local transformers installation

**Sources:** [docs/source/inference/transformers.md:154-165](), [docs/source/deployment/sglang.md:212-221]()

## AWQ Quantization

Activation-aware Weight Quantization (AWQ) is a hardware-friendly approach for 4-bit weight-only quantization that uses activation statistics to protect important weights during quantization.

```mermaid
graph LR
    subgraph "AWQ Process"
        CALIB["Calibration Dataset"]
        ACTIVATE["Activation Analysis"]
        SCALE["Weight Scaling"]
        QUANT["4-bit Quantization"]
    end
    
    subgraph "AutoAWQ Library"
        AUTOAWQ["AutoAWQForCausalLM"]
        CONFIG["BaseQuantizeConfig"]
    end
    
    subgraph "Deployment"
        HF_TRANSFORMERS["transformers"]
        VLLM_DEPLOY["vLLM"]
        SGLANG_DEPLOY["SGLang"]
    end
    
    CALIB --> ACTIVATE
    ACTIVATE --> SCALE
    SCALE --> QUANT
    
    AUTOAWQ --> QUANT
    CONFIG --> QUANT
    
    QUANT --> HF_TRANSFORMERS
    QUANT --> VLLM_DEPLOY  
    QUANT --> SGLANG_DEPLOY
```

### Using Pre-quantized AWQ Models

```python
from transformers import AutoModelForCausalLM, AutoTokenizer

model_name = "Qwen/Qwen3-8B-AWQ"

model = AutoModelForCausalLM.from_pretrained(
    model_name, 
    device_map="auto",
)
tokenizer = AutoTokenizer.from_pretrained(model_name)
```

### Custom AWQ Quantization

To quantize your own model using `AutoAWQ`:

```python
from awq import AutoAWQForCausalLM
from transformers import AutoTokenizer

# Configuration
quant_config = { 
    "zero_point": True, 
    "q_group_size": 128, 
    "w_bit": 4, 
    "version": "GEMM" 
}

# Load model and tokenizer
tokenizer = AutoTokenizer.from_pretrained(model_path)
model = AutoAWQForCausalLM.from_pretrained(model_path, device_map="auto", safetensors=True)

# Quantize
model.quantize(tokenizer, quant_config=quant_config, calib_data=data)
model.save_quantized(quant_path, safetensors=True, shard_size="4GB")
```

**Sources:** [docs/source/quantization/awq.md:7-177](), [docs/source/inference/transformers.md:143-152]()

## GPTQ Quantization

GPTQ (Generative Pre-trained Transformer Quantization) uses one-shot weight quantization based on approximate second-order information. It supports both Int4 and Int8 quantization variants.

### Using Pre-quantized GPTQ Models

Both Int4 and Int8 GPTQ variants are available:

```python
from transformers import AutoModelForCausalLM, AutoTokenizer

model_name = "Qwen/Qwen3-8B-GPTQ-Int4"
# model_name = "Qwen/Qwen3-8B-GPTQ-Int8"  # Alternative

model = AutoModelForCausalLM.from_pretrained(
    model_name, 
    device_map="auto"
)
```

### Custom GPTQ Quantization

Using `AutoGPTQ` for custom quantization:

```python
from auto_gptq import AutoGPTQForCausalLM, BaseQuantizeConfig

quantize_config = BaseQuantizeConfig(
    bits=4,  # or 8
    group_size=128,
    damp_percent=0.01,
    desc_act=False,
    static_groups=False,
    sym=True,
    true_sequential=True,
    model_file_base_name="model"
)

model = AutoGPTQForCausalLM.from_pretrained(model_path, quantize_config)
model.quantize(calibration_data, cache_examples_on_gpu=False)
model.save_quantized(quant_path, use_safetensors=True)
```

### Known Issues

| Model | Framework | Issue | Workaround |
|-------|-----------|-------|------------|
| `Qwen3-72B-GPTQ-Int4` | vLLM, AutoGPTQ | Cannot stop generation properly | Use original FP16 model or AWQ variants |
| `Qwen3-32B-GPTQ-Int4` | vLLM (multi-GPU) | Garbled text output | Use single GPU or AWQ/GPTQ-Int8 variants |

### Troubleshooting Quantization

**CUDA Extension Issues**
When using `transformers` with `auto_gptq`, you may encounter `CUDA extension not installed` warnings and slow inference. This indicates `auto_gptq` cannot find compatible fused CUDA kernels and falls back to basic implementation. Install `auto_gptq` from source or use pre-built wheels compatible with your CUDA version.

**Tensor Parallel Compatibility**
For self-quantized models, intermediate layer sizes must be divisible by tensor parallel size. Qwen3-72B has intermediate_size=29568, which when divided by typical group_size=128 results in 231 - not divisible by common tensor parallel sizes (2, 4, 8). Workaround: pad weights with zeros to make intermediate_size divisible by 1024.

**Sources:** [docs/locales/zh_CN/LC_MESSAGES/quantization/gptq.po:201-228]()

## Deployment Configuration Optimization

### vLLM Configuration

vLLM provides extensive configuration options for production deployment:

```mermaid
graph LR
    subgraph "vLLM Core Config"
        MODEL_CONFIG["Model Config<br/>--model<br/>--tokenizer<br/>--trust-remote-code"]
        PARALLEL_CONFIG["Parallel Config<br/>--tensor-parallel-size<br/>--pipeline-parallel-size"]
        ENGINE_CONFIG["Engine Config<br/>--max-model-len<br/>--block-size<br/>--gpu-memory-utilization"]
    end
    
    subgraph "Quantization Support"
        GPTQ_MARLIN["GPTQ Marlin<br/>automatic kernel selection"]
        AWQ_KERNEL["AWQ Kernel<br/>--quantization awq"]
        FP8_KERNEL["FP8 Kernel<br/>--quantization fp8"]
    end
    
    subgraph "Function Calling"
        TOOL_CHOICE["Tool Choice<br/>--enable-auto-tool-choice"]
        CHAT_TEMPLATE["Chat Template<br/>--chat-template"]
    end
    
    MODEL_CONFIG --> GPTQ_MARLIN
    MODEL_CONFIG --> AWQ_KERNEL
    MODEL_CONFIG --> FP8_KERNEL
    
    PARALLEL_CONFIG --> ENGINE_CONFIG
    ENGINE_CONFIG --> TOOL_CHOICE
    TOOL_CHOICE --> CHAT_TEMPLATE
```

**Key vLLM Parameters:**

| Parameter | Description | Recommended Values |
|-----------|-------------|-------------------|
| `--tensor-parallel-size` | Number of GPUs for tensor parallelism | 1, 2, 4, 8 (divisible) |
| `--max-model-len` | Maximum sequence length | 8192, 16384, 32768 |
| `--gpu-memory-utilization` | GPU memory usage fraction | 0.85-0.95 |
| `--block-size` | Memory block size for attention | 16, 32 |
| `--enable-auto-tool-choice` | Automatic tool selection for function calling | Enable for agent workflows |

### SGLang Configuration  

SGLang optimizes for reasoning and structured generation:

```mermaid
graph TB
    subgraph "SGLang Runtime Config"
        TP_SIZE["--tp-size<br/>Tensor Parallel Size"]
        REASONING["--reasoning-parser<br/>Thinking Mode Support"]
        MEM_FRACTION["--mem-fraction-static<br/>Memory Management"]
    end
    
    subgraph "Model Loading"
        MODEL_PATH["--model-path<br/>Model Directory"]
        TOKENIZER_PATH["--tokenizer-path<br/>Tokenizer Override"]
        LOAD_FORMAT["--load-format<br/>auto, safetensors"]
    end
    
    subgraph "API Configuration"
        HOST_PORT["--host --port<br/>Service Binding"]
        CHAT_TEMPLATE["--chat-template<br/>Template Override"]
        API_KEY["--api-key<br/>Authentication"]
    end
    
    TP_SIZE --> MODEL_PATH
    REASONING --> MODEL_PATH
    MEM_FRACTION --> MODEL_PATH
    
    MODEL_PATH --> HOST_PORT
    TOKENIZER_PATH --> CHAT_TEMPLATE
    LOAD_FORMAT --> API_KEY
```

**SGLang Optimization Parameters:**

| Parameter | Purpose | Typical Values |
|-----------|---------|----------------|
| `--tp-size` | Multi-GPU tensor parallelism | 1, 2, 4, 8 |
| `--reasoning-parser` | Enable thinking mode parsing | Required for Qwen3-Thinking |
| `--mem-fraction-static` | Static memory allocation | 0.85-0.90 |
| `--chunked-prefill-size` | Prefill chunk size | 2048, 4096 |

**Sources:** [docs/locales/zh_CN/LC_MESSAGES/quantization/gptq.po:52-57](), [docs/locales/zh_CN/LC_MESSAGES/quantization/awq.po:56-61]()

## Memory Optimization Strategies

### Transformers Memory Management

```python
# Device map configuration for multi-GPU
device_map = {
    "model.embed_tokens": 0,
    "model.layers.0": 0,
    "model.layers.1": 0,
    # ... layer distribution
    "model.layers.30": 1,
    "model.layers.31": 1,
    "model.norm": 1,
    "lm_head": 1
}

# Max memory per device
max_memory = {0: "20GB", 1: "20GB", "cpu": "30GB"}

model = AutoModelForCausalLM.from_pretrained(
    model_name,
    device_map=device_map,
    max_memory=max_memory,
    torch_dtype=torch.bfloat16,
    low_cpu_mem_usage=True
)
```

### Memory Configuration Patterns

| Scenario | Configuration | Memory Distribution |
|----------|---------------|-------------------|
| **Single GPU** | `device_map="auto"` | Automatic layer placement |
| **Multi-GPU Balanced** | `max_memory={0: "20GB", 1: "20GB"}` | Even distribution |
| **CPU Offloading** | `max_memory={0: "16GB", "cpu": "32GB"}` | Overflow to CPU |
| **Sequential Loading** | `low_cpu_mem_usage=True` | Minimize CPU memory peaks |

**Sources:** [docs/locales/zh_CN/LC_MESSAGES/quantization/gptq.po:84-85]()

## Multi-GPU Configuration

### Tensor Parallel Setup

Tensor parallelism distributes model weights across GPUs. Configuration must satisfy divisibility constraints:

```mermaid
graph TB
    subgraph "Divisibility Requirements"
        ATTENTION_HEADS["num_attention_heads<br/>divisible by tp_size"]
        HIDDEN_SIZE["hidden_size<br/>divisible by tp_size"]
        INTERMEDIATE["intermediate_size<br/>divisible by tp_size"]
    end
    
    subgraph "Common TP Sizes"
        TP1["tp_size=1<br/>Single GPU"]
        TP2["tp_size=2<br/>2 GPUs"]
        TP4["tp_size=4<br/>4 GPUs"]
        TP8["tp_size=8<br/>8 GPUs"]
    end
    
    subgraph "Model Constraints"
        QWEN3_4B["Qwen3-4B<br/>32 heads, 3584 hidden"]
        QWEN3_8B["Qwen3-8B<br/>28 heads, 3584 hidden"]
        QWEN3_32B["Qwen3-32B<br/>64 heads, 5120 hidden"]
    end
    
    ATTENTION_HEADS --> TP1
    ATTENTION_HEADS --> TP2
    ATTENTION_HEADS --> TP4
    
    QWEN3_4B --> TP1
    QWEN3_4B --> TP2
    QWEN3_4B --> TP4
    
    QWEN3_32B --> TP8
```

### GPU Memory Optimization

| Model Size | Recommended Memory | TP Configuration | Notes |
|------------|-------------------|------------------|--------|
| **Qwen3-4B** | 8GB+ | tp=1,2,4 | Fits single GPU |
| **Qwen3-8B** | 16GB+ | tp=1,2,4 | Optimal at tp=2 |
| **Qwen3-32B** | 64GB+ | tp=4,8 | Requires multi-GPU |
| **Qwen3-235B-A22B** | 128GB+ | tp=8,16 | High-end deployment |

**Sources:** [docs/locales/zh_CN/LC_MESSAGES/quantization/gptq.po:214-220]()

## Performance Optimization

### Framework-Specific Optimizations

```mermaid
graph TB
    subgraph "vLLM Optimizations"
        CONTINUOUS_BATCHING["Continuous Batching<br/>PagedAttention"]
        KERNEL_FUSION["Kernel Fusion<br/>GPTQ Marlin, AWQ"]
        SPECULATIVE["Speculative Decoding<br/>Draft model acceleration"]
    end
    
    subgraph "SGLang Optimizations" 
        RADIX_ATTENTION["RadixAttention<br/>Prefix caching"]
        COMPRESSED_FSM["Compressed FSM<br/>Structured generation"]
        THINKING_OPT["Thinking Optimization<br/>Budget management"]
    end
    
    subgraph "Transformers Optimizations"
        FLASH_ATTENTION["Flash Attention 2<br/>Memory efficient attention"]
        TORCH_COMPILE["torch.compile<br/>Graph optimization"]
        BETTERTRANSFORMER["BetterTransformer<br/>Optimized layers"]
    end
    
    CONTINUOUS_BATCHING --> KERNEL_FUSION
    KERNEL_FUSION --> SPECULATIVE
    
    RADIX_ATTENTION --> COMPRESSED_FSM  
    COMPRESSED_FSM --> THINKING_OPT
    
    FLASH_ATTENTION --> TORCH_COMPILE
    TORCH_COMPILE --> BETTERTRANSFORMER
```

### CUDA Environment Configuration

Critical CUDA environment variables for optimization:

| Variable | Purpose | Recommended Value |
|----------|---------|-------------------|
| `CUDA_LAUNCH_BLOCKING` | Synchronous kernel execution | `1` for debugging |
| `CUDA_VISIBLE_DEVICES` | GPU device selection | `0,1,2,3` |
| `NCCL_P2P_DISABLE` | Disable peer-to-peer | `1` if connectivity issues |
| `PYTORCH_CUDA_ALLOC_CONF` | Memory allocator config | `max_split_size_mb:128` |

**Sources:** [docs/locales/zh_CN/LC_MESSAGES/quantization/awq.po:36-37]()

## Training and Fine-tuning Optimization

### MS-SWIFT Configuration

MS-SWIFT (`ModelScope-SWIFT`) provides comprehensive training optimization:

```mermaid
graph LR
    subgraph "Training Configuration"
        LORA_CONFIG["LoRA Configuration<br/>rank, alpha, dropout"]
        QLORA_CONFIG["QLoRA Configuration<br/>4bit + LoRA"]
        FULL_FINETUNE["Full Fine-tuning<br/>all parameters"]
    end
    
    subgraph "Memory Optimizations"
        GRADIENT_CHECKPOINTING["Gradient Checkpointing<br/>trade compute for memory"]
        DEEPSPEED["DeepSpeed ZeRO<br/>parameter sharding"]
        OFFLOAD_CONFIG["CPU Offloading<br/>optimizer states"]
    end
    
    subgraph "Data Optimizations"
        PACKED_DATASET["Packed Dataset<br/>sequence concatenation"]
        LAZY_TOKENIZATION["Lazy Tokenization<br/>on-demand processing"]
        STREAMING_DATASET["Streaming Dataset<br/>large data handling"]
    end
    
    LORA_CONFIG --> GRADIENT_CHECKPOINTING
    QLORA_CONFIG --> DEEPSPEED
    FULL_FINETUNE --> OFFLOAD_CONFIG
    
    GRADIENT_CHECKPOINTING --> PACKED_DATASET
    DEEPSPEED --> LAZY_TOKENIZATION
    OFFLOAD_CONFIG --> STREAMING_DATASET
```

### Thinking-Aware Training

For Qwen3 models with thinking capabilities, specialized training configurations optimize thinking behavior:

| Configuration | Purpose | Implementation |
|---------------|---------|----------------|
| **Thinking Budget** | Control reasoning depth | `thinking_budget_max=32768` |
| **Mode Switching** | Train dual-mode behavior | `enable_thinking_switch=True` |
| **Token Masking** | Hide thinking tokens from loss | `mask_thinking_tokens=True` |
| **Gradient Accumulation** | Handle long sequences | `gradient_accumulation_steps=8` |

**Sources:** [docs/locales/zh_CN/LC_MESSAGES/index.po:40-42]()

## Optimization Selection Guide

### Performance vs Resource Trade-offs

| Optimization Type | Memory Reduction | Speed Improvement | Quality Impact | Setup Complexity |
|-------------------|------------------|-------------------|----------------|------------------|
| **AWQ Quantization** | 75% | 3x | Low | Medium |
| **GPTQ Quantization** | 50-75% | 2x | Low-Medium | Medium |
| **Tensor Parallelism** | N/A | Linear scaling | None | High |
| **CPU Offloading** | 50-80% | -20% | None | Low |
| **Flash Attention** | 40% | 1.5x | None | Low |

### Deployment Scenario Recommendations

| Scenario | Recommended Configuration | Key Optimizations |
|----------|---------------------------|-------------------|
| **Production API** | vLLM + AWQ + TP=4 | High throughput, stable latency |
| **Research/Development** | Transformers + device_map | Flexibility, debugging |
| **Edge Deployment** | llama.cpp + GGUF Q4_K_M | Minimal resources |
| **Agent Workflows** | SGLang + thinking parser | Function calling, reasoning |
| **Training** | MS-SWIFT + DeepSpeed ZeRO | Memory efficiency, scalability |

**Sources:** [docs/locales/zh_CN/LC_MESSAGES/quantization/awq.po:36-37](), [docs/locales/zh_CN/LC_MESSAGES/quantization/gptq.po:52-53]()

## GGUF Quantization with llama.cpp

GGUF (GPT-Generated Unified Format) quantization through `llama.cpp` provides flexible weight quantization with support for mixed quantization types and calibration datasets.

```mermaid
graph TB
    subgraph "GGUF Workflow"
        HF_MODEL["Hugging Face Model"]
        CONVERT["convert-hf-to-gguf.py"]
        GGUF_FP16["Model.gguf (FP16/BF16)"]
        
        subgraph "Quantization Options"
            SIMPLE["Direct Quantization<br/>llama-quantize"]
            AWQ_SCALE["AWQ Scale Enhanced"]
            IMATRIX["Importance Matrix<br/>llama-imatrix"]
        end
        
        QUANTIZED["Quantized GGUF<br/>Q4_K_M, Q5_K_M, Q8_0"]
    end
    
    subgraph "Quantization Presets"
        Q8_0["Q8_0: 8-bit quantization"]
        Q5_K_M["Q5_K_M: 5-bit K-quantization"]
        Q4_K_M["Q4_K_M: 4-bit K-quantization"]
    end
    
    HF_MODEL --> CONVERT
    CONVERT --> GGUF_FP16
    GGUF_FP16 --> SIMPLE
    GGUF_FP16 --> AWQ_SCALE
    GGUF_FP16 --> IMATRIX
    
    SIMPLE --> QUANTIZED
    AWQ_SCALE --> QUANTIZED
    IMATRIX --> QUANTIZED
    
    QUANTIZED --> Q8_0
    QUANTIZED --> Q5_K_M
    QUANTIZED --> Q4_K_M
```

### Basic GGUF Quantization

1. **Convert model to GGUF format:**
```bash
python convert-hf-to-gguf.py Qwen/Qwen3-8B --outfile Qwen3-8B-F16.gguf
```

2. **Quantize using preset:**
```bash
./llama-quantize Qwen3-8B-F16.gguf Qwen3-8B-Q8_0.gguf Q8_0
```

### Enhanced Quantization with Importance Matrix

For better quality, use calibration data to compute importance matrix:

```bash
# Compute importance matrix
./llama-imatrix -m Qwen3-8B-F16.gguf -f calibration-text.txt --chunk 512 -o Qwen3-8B-imatrix.dat -ngl 80

# Quantize with importance matrix
./llama-quantize --imatrix Qwen3-8B-imatrix.dat \
    Qwen3-8B-F16.gguf Qwen3-8B-Q4_K_M.gguf Q4_K_M
```

### Quantization Presets

| Preset | Description | Typical Use Case |
|--------|-------------|------------------|
| `Q8_0` | 8-bit quantization | High quality, moderate compression |
| `Q5_K_M` | 5-bit K-quantization, medium | Balanced quality/size |
| `Q4_K_M` | 4-bit K-quantization, medium | Aggressive compression |

**Sources:** [docs/source/quantization/llama.cpp.md:19-153]()

## Quantization Method Comparison

| Method | Bits | Memory Reduction | Quality Loss | Hardware Requirements | Best For |
|--------|------|------------------|--------------|---------------------|----------|
| **FP8** | 8 | ~2x | Minimal | Modern NVIDIA GPUs | High-quality inference |
| **AWQ** | 4 | ~4x | Low | Standard GPUs | Balanced performance |
| **GPTQ** | 4/8 | 2-4x | Low-Medium | Standard GPUs | Production deployment |
| **GGUF** | Variable | 2-8x | Variable | CPU/GPU | Local inference |

### Selection Guidelines

- **Choose FP8** for maximum quality with modern NVIDIA hardware
- **Choose AWQ** for balanced quality and performance across frameworks
- **Choose GPTQ** for production deployment with established tooling
- **Choose GGUF** for local inference and CPU deployment

**Sources:** [docs/source/inference/transformers.md:137-153](), [docs/source/quantization/awq.md:11-12](), [docs/source/quantization/gptq.md:7-8](), [docs/source/quantization/llama.cpp.md:6-11]()

---

# Page: Framework Integration and Applications

# Framework Integration and Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/framework/qwen_agent.rst](docs/source/framework/qwen_agent.rst)

</details>



This document covers the integration of Qwen3 models with popular AI and machine learning frameworks, and provides guidance for building applications on top of Qwen3. It focuses on agent frameworks, serving integrations, and application development patterns.

For detailed function calling and tool usage patterns, see [Function Calling and Tool Use](#4.3). For production deployment and serving configurations, see [Deployment and Serving](#5). For training and fine-tuning frameworks, see [Training and Fine-tuning](#7.1).

## Agent Framework Integration

Qwen3 models integrate with several agent frameworks that leverage their instruction-following, tool usage, and reasoning capabilities.

### Qwen-Agent Framework

The `qwen-agent` framework provides a comprehensive solution for building LLM applications with built-in tool calling templates and parsers.

#### Installation and Setup

The framework supports modular installation with optional components:

```bash
pip install -U "qwen-agent[gui,rag,code_interpreter,mcp]"
```

The optional requirements include GUI support via Gradio, RAG capabilities, code interpretation, and MCP (Model Context Protocol) server integration.

#### Assistant Class Configuration

The core `Assistant` class from [docs/source/framework/qwen_agent.rst:42-104]() provides flexible backend configuration:

```python
from qwen_agent.agents import Assistant

# vLLM/SGLang backend configuration
llm_cfg = {
    'model': 'Qwen/Qwen3-32B',
    'model_server': 'http://localhost:8000/v1',
    'api_key': 'EMPTY',
    'generate_cfg': {
        'extra_body': {
            'chat_template_kwargs': {'enable_thinking': False}
        },
        'thought_in_content': True,
    },
}

# DashScope backend configuration
llm_cfg = {
    'model': 'qwen3-235b-a22b',
    'model_type': 'qwen_dashscope',
    'generate_cfg': {
        'enable_thinking': False,
    },
}
```

The framework supports multiple backend types including custom OpenAI-compatible endpoints, DashScope services, and direct model access.

#### Framework Integration Architecture

```mermaid
graph TB
    subgraph "Agent Frameworks"
        Assistant["qwen_agent.agents.Assistant"]
        LangChainAgent["LangChain Agent"]
        LlamaIndexAgent["LlamaIndex Agent"]
    end
    
    subgraph "Backend Services"
        vLLMServer["vLLM Server<br/>localhost:8000/v1"]
        SGLangServer["SGLang Server<br/>--reasoning-parser"]
        DashScope["DashScope API<br/>qwen3-235b-a22b"]
        TransformersLocal["Direct Transformers"]
    end
    
    subgraph "Tool Integration"
        MCPServers["MCP Servers<br/>mcpServers config"]
        BuiltinTools["Built-in Tools<br/>code_interpreter"]
        CustomTools["Custom Tools<br/>function definitions"]
    end
    
    subgraph "Configuration Parameters"
        LLMConfig["llm_cfg<br/>model, model_server, api_key"]
        GenerateConfig["generate_cfg<br/>enable_thinking, thought_in_content"]
        FunctionList["function_list<br/>tool specifications"]
    end
    
    Assistant --> vLLMServer
    Assistant --> SGLangServer
    Assistant --> DashScope
    
    LLMConfig --> Assistant
    GenerateConfig --> Assistant
    FunctionList --> Assistant
    
    Assistant --> MCPServers
    Assistant --> BuiltinTools
    Assistant --> CustomTools
    
    MCPServers --> TimeServer["mcp-server-time<br/>--local-timezone"]
    MCPServers --> FetchServer["mcp-server-fetch"]
```

Sources: [docs/source/framework/qwen_agent.rst:40-104]()

### Tool Integration Patterns

#### MCP Server Configuration

The framework supports Model Context Protocol servers for external tool integration:

```python
tools = [
    {'mcpServers': {
        'time': {
            'command': 'uvx',
            'args': ['mcp-server-time', '--local-timezone=Asia/Shanghai']
        },
        "fetch": {
            "command": "uvx",
            "args": ["mcp-server-fetch"]
        }
    }},
    'code_interpreter',  # Built-in tools
]
```

#### Thinking Mode Integration

The framework provides configuration options for Qwen3's thinking capabilities:

- `enable_thinking`: Controls whether thinking mode is activated
- `thought_in_content`: Determines parsing strategy for thinking blocks
- `chat_template_kwargs`: Backend-specific thinking configuration

Sources: [docs/source/framework/qwen_agent.rst:51-61]()

## Serving Framework Integration

### API Compatibility Layer

Qwen3 integrates with multiple serving frameworks through standardized API interfaces:

```mermaid
graph LR
    subgraph "Client Applications"
        QwenAgent["Qwen-Agent"]
        LangChain["LangChain"]
        CustomApp["Custom Applications"]
    end
    
    subgraph "API Standards"
        OpenAIAPI["OpenAI Compatible API<br/>/v1/chat/completions"]
        DashScopeAPI["DashScope API<br/>qwen_dashscope"]
    end
    
    subgraph "Serving Backends"
        vLLMBackend["vLLM Server<br/>--enable-auto-tool-choice"]
        SGLangBackend["SGLang Server<br/>--reasoning-parser"]
        TGIBackend["Text Generation Inference"]
        TransformersBackend["HuggingFace Transformers"]
    end
    
    QwenAgent --> OpenAIAPI
    LangChain --> OpenAIAPI
    CustomApp --> DashScopeAPI
    
    OpenAIAPI --> vLLMBackend
    OpenAIAPI --> SGLangBackend
    OpenAIAPI --> TGIBackend
    DashScopeAPI --> TransformersBackend
```

Sources: [docs/source/framework/qwen_agent.rst:46-85]()

### Backend-Specific Configurations

#### vLLM Integration

vLLM serving supports tool calling and thinking mode configuration:

- `model_server`: OpenAI-compatible endpoint
- `extra_body.chat_template_kwargs`: Template configuration
- Tool choice enabling via `--enable-auto-tool-choice`

#### SGLang Integration

SGLang provides optimized serving with reasoning support:

- Reasoning parser integration
- Thinking mode separation
- High-throughput batch processing

#### DashScope Integration

DashScope offers managed model serving:

- Native `qwen_dashscope` model type
- Direct thinking mode control
- OpenAI-compatible mode available

Sources: [docs/source/framework/qwen_agent.rst:46-85]()

## Framework Integration Patterns

### Application Development Workflow

```mermaid
flowchart TD
    ModelSelection["Model Selection<br/>Qwen3 variant choice"]
    
    BackendChoice["Backend Configuration"]
    BackendChoice --> LocalServing["Local Serving<br/>vLLM, SGLang, Transformers"]
    BackendChoice --> ManagedService["Managed Service<br/>DashScope, API providers"]
    
    FrameworkIntegration["Framework Integration"]
    FrameworkIntegration --> AgentFramework["Agent Framework<br/>Qwen-Agent, LangChain"]
    FrameworkIntegration --> DirectIntegration["Direct Integration<br/>Custom applications"]
    
    ToolConfiguration["Tool Configuration"]
    ToolConfiguration --> MCPTools["MCP Servers<br/>External tool integration"]
    ToolConfiguration --> BuiltinTools["Built-in Tools<br/>Code interpreter, RAG"]
    ToolConfiguration --> CustomTools["Custom Tools<br/>Function definitions"]
    
    ApplicationLogic["Application Logic<br/>Business-specific implementation"]
    
    ModelSelection --> BackendChoice
    BackendChoice --> FrameworkIntegration
    FrameworkIntegration --> ToolConfiguration
    ToolConfiguration --> ApplicationLogic
```

Sources: [docs/source/framework/qwen_agent.rst:28-113]()

### Integration Best Practices

#### Configuration Management

Framework integrations should use structured configuration objects:

- `llm_cfg` dictionary for backend settings
- `generate_cfg` for inference parameters
- `function_list` for tool specifications
- Environment variable management for API keys

#### Error Handling and Fallbacks

Robust applications implement:

- Backend availability checking
- Graceful degradation for tool failures
- Thinking mode compatibility detection
- API rate limit handling

#### Performance Optimization

Integration patterns for optimal performance:

- Backend selection based on use case
- Tool calling overhead consideration
- Batch processing for multiple requests
- Caching strategies for repeated operations

Sources: [docs/source/framework/qwen_agent.rst:40-113]()

## Future Framework Support

The Qwen3 ecosystem continues expanding framework support through:

- Standardized API interfaces
- Plugin architectures for tool integration
- Community-driven framework adaptors
- Enhanced MCP server ecosystem

Framework developers can integrate Qwen3 by implementing the standard OpenAI-compatible API or using the DashScope SDK for managed services.

Sources: [docs/source/framework/qwen_agent.rst:1-114]()

---

# Page: Training and Fine-tuning

# Training and Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/locales/zh_CN/LC_MESSAGES/framework/qwen_agent.po](docs/locales/zh_CN/LC_MESSAGES/framework/qwen_agent.po)
- [docs/locales/zh_CN/LC_MESSAGES/getting_started/speed_benchmark.po](docs/locales/zh_CN/LC_MESSAGES/getting_started/speed_benchmark.po)
- [docs/source/assets/qwen3_nonthinking.jinja](docs/source/assets/qwen3_nonthinking.jinja)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/getting_started/speed_benchmark.md](docs/source/getting_started/speed_benchmark.md)

</details>



This page covers training and fine-tuning approaches for Qwen3 models, including thinking-aware training for reasoning modes, quantization-aware training, and integration with popular fine-tuning frameworks. For deployment and serving of trained models, see [Deployment and Serving](#5). For model optimization techniques, see [Model Optimization and Performance](#6).

## Overview

Qwen3 supports several training paradigms that leverage its unique capabilities:

- **Thinking-aware training**: Training models to use explicit reasoning through `"]
        TOOL_CALLS["<tool_call> functions </tool_call>"]
        TOOL_RESPONSES["<tool_response> results </tool_response>"]
    end
    
    INPUT --> TEMPLATE
    TEMPLATE --> REASONING
    TEMPLATE --> CONTENT
    REASONING --> OUTPUT
    CONTENT --> OUTPUT
    
    USER --> TEMPLATE
    ASSISTANT --> TEMPLATE
    SYSTEM --> TEMPLATE
    TOOL --> TEMPLATE
    
    THINK_BLOCKS --> REASONING
    TOOL_CALLS --> CONTENT
    TOOL_RESPONSES --> CONTENT
```

Key template logic for thinking mode:

- **Reasoning extraction**: Lines [docs/source/assets/qwen3_nonthinking.jinja:38-41]() extract reasoning content from `</think>` blocks
- **Content separation**: Lines [docs/source/assets/qwen3_nonthinking.jinja:39-40]() separate reasoning from response content
- **Generation prompts**: Line [docs/source/assets/qwen3_nonthinking.jinja:85]() adds thinking blocks for training

**Sources:** [docs/source/assets/qwen3_nonthinking.jinja:34-51](), [docs/source/assets/qwen3_nonthinking.jinja:84-86]()

## Function Calling Training

Training Qwen3 for function calling involves specific data formats and template handling.

### Tool Call Format

The template supports structured tool calling with JSON schemas:

```mermaid
graph TB
    subgraph "Tool Definition Phase"
        TOOLS["tools parameter"]
        SCHEMA["JSON Schema<br/>function signatures"]
        XML_TAGS["<tools> XML wrapper"]
    end
    
    subgraph "Tool Execution Phase"
        TOOL_CALL["<tool_call> blocks"]
        FUNC_NAME["function name"]
        ARGS["arguments JSON"]
        RESPONSE["<tool_response> results"]
    end
    
    subgraph "Training Data Flow"
        SYSTEM_MSG["System message<br/>with tool definitions"]
        USER_MSG["User query"]
        ASSISTANT_MSG["Assistant with tool calls"]
        TOOL_MSG["Tool responses"]
    end
    
    TOOLS --> SCHEMA
    SCHEMA --> XML_TAGS
    XML_TAGS --> SYSTEM_MSG
    
    TOOL_CALL --> FUNC_NAME
    TOOL_CALL --> ARGS
    FUNC_NAME --> ASSISTANT_MSG
    ARGS --> ASSISTANT_MSG
    
    RESPONSE --> TOOL_MSG
    
    SYSTEM_MSG --> USER_MSG
    USER_MSG --> ASSISTANT_MSG
    ASSISTANT_MSG --> TOOL_MSG
```

Tool definition template structure:
- **Tool schemas**: Lines [docs/source/assets/qwen3_nonthinking.jinja:6-11]() define available functions
- **Call formatting**: Lines [docs/source/assets/qwen3_nonthinking.jinja:52-70]() format function calls
- **Response handling**: Lines [docs/source/assets/qwen3_nonthinking.jinja:72-82]() process tool responses

**Sources:** [docs/source/assets/qwen3_nonthinking.jinja:1-11](), [docs/source/assets/qwen3_nonthinking.jinja:52-82]()

## Quantization-Aware Training

Based on the performance benchmarks, Qwen3 supports multiple quantization schemes that require specialized training approaches.

### Supported Quantization Methods

| Method | Precision | Framework Support | Performance Notes |
|--------|-----------|-------------------|-------------------|
| **FP8** | 8-bit float | SGLang, Transformers | Optimal in SGLang |
| **GPTQ-INT4** | 4-bit integer | GPTQModel, SGLang | Memory efficient |
| **GPTQ-INT8** | 8-bit integer | GPTQModel, SGLang | Balanced precision |
| **AWQ-INT4** | 4-bit activation-aware | AutoAWQ, SGLang | High throughput |

### Training Configuration Matrix

```mermaid
graph TB
    subgraph "Model Sizes"
        SMALL["Small Models<br/>0.6B - 4B"]
        MEDIUM["Medium Models<br/>8B - 14B"]
        LARGE["Large Models<br/>32B - 235B"]
    end
    
    subgraph "Quantization Training"
        FP8["FP8 Training<br/>Flash Attention 2.7.4"]
        GPTQ["GPTQ Training<br/>GPTQModel 2.2.0"]
        AWQ["AWQ Training<br/>AutoAWQ 0.2.9"]
    end
    
    subgraph "Hardware Requirements"
        H20["NVIDIA H20 96GB"]
        MULTI_GPU["Multi-GPU Setup<br/>TP=2,4,8"]
        MEMORY["Memory Optimization"]
    end
    
    SMALL --> FP8
    SMALL --> AWQ
    MEDIUM --> GPTQ
    MEDIUM --> AWQ
    LARGE --> MULTI_GPU
    
    FP8 --> H20
    GPTQ --> H20
    AWQ --> H20
    MULTI_GPU --> MEMORY
```

Performance characteristics from benchmarking data:

- **FP8**: Best performance in SGLang, requires optimization in Transformers
- **GPTQ-INT4**: Memory efficient but slower in SGLang
- **AWQ-INT4**: Balanced performance across frameworks
- **Multi-GPU**: Required for 235B model variants

**Sources:** [docs/source/getting_started/speed_benchmark.md:54-56](), [docs/source/getting_started/speed_benchmark.md:12-21]()

## Training Environment Setup

### Software Dependencies

Based on the benchmark configurations, training environments require:

| Component | Version | Purpose |
|-----------|---------|---------|
| **PyTorch** | 2.6.0 / 2.6.0+cu124 | Base framework |
| **Transformers** | 4.51.3 | Model implementation |
| **Flash Attention** | 2.7.4 | Memory optimization |
| **GPTQModel** | 2.2.0+cu128torch2.6 | GPTQ quantization |
| **AutoAWQ** | 0.2.9 | AWQ quantization |
| **AutoAWQ_kernels** | 0.0.9 | AWQ acceleration |

### Hardware Specifications

Training configurations scale across different hardware setups:

```mermaid
graph LR
    subgraph "Single GPU Training"
        SMALL_MODELS["0.6B - 8B Models"]
        H20_SINGLE["NVIDIA H20 96GB"]
        MEMORY_SINGLE["< 20GB VRAM"]
    end
    
    subgraph "Multi-GPU Training"
        LARGE_MODELS["14B - 235B Models"]
        H20_MULTI["Multiple H20 GPUs"]
        TP_CONFIG["Tensor Parallelism<br/>TP=2,4,8"]
    end
    
    subgraph "Training Optimizations"
        BATCH_SIZE["Batch Size = 1"]
        MIXED_PRECISION["Mixed Precision"]
        GRADIENT_CHECKPOINTING["Gradient Checkpointing"]
    end
    
    SMALL_MODELS --> H20_SINGLE
    H20_SINGLE --> MEMORY_SINGLE
    
    LARGE_MODELS --> H20_MULTI
    H20_MULTI --> TP_CONFIG
    
    MEMORY_SINGLE --> BATCH_SIZE
    TP_CONFIG --> MIXED_PRECISION
    MIXED_PRECISION --> GRADIENT_CHECKPOINTING
```

**Sources:** [docs/source/getting_started/speed_benchmark.md:10-32](), [docs/source/getting_started/speed_benchmark.md:42-43]()

## Framework-Specific Training

### MS-SWIFT Integration

MS-SWIFT provides comprehensive training capabilities for Qwen3 models with support for:

- Parameter-efficient fine-tuning (LoRA, QLoRA)
- Full parameter fine-tuning
- Multi-modal training support
- Quantization-aware training

### LLaMA-Factory Integration

LLaMA-Factory offers streamlined fine-tuning with:

- Web UI for training configuration
- Template-based data formatting
- Evaluation during training
- Export to various formats

### Direct Transformers Training

Using HuggingFace Transformers directly provides:

- Maximum flexibility and control
- Custom training loop implementation
- Advanced optimization techniques
- Research-oriented experimentation

**Sources:** Based on system overview diagrams and ecosystem integration patterns

## Training Data Preparation

### Chat Format Processing

The training pipeline must handle Qwen3's specific chat format requirements:

1. **Message role handling**: System, user, assistant, and tool messages
2. **Thinking content extraction**: Separating reasoning from responses
3. **Tool call formatting**: Structured function call representation
4. **Multi-turn conversation support**: Maintaining context across turns

### Template Variables

Key template variables for training data formatting:

- `tools`: Available function definitions
- `messages`: Conversation history
- `add_generation_prompt`: Training vs inference mode
- `reasoning_content`: Extracted thinking content
- `tool_calls`: Function call specifications

**Sources:** [docs/source/assets/qwen3_nonthinking.jinja:1-86]()

This training and fine-tuning guide provides the foundation for working with Qwen3's unique capabilities including thinking modes and function calling. The specific implementations will depend on your chosen framework and training objectives.

---

# Page: Evaluation and Testing

# Evaluation and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [eval/README.md](eval/README.md)
- [eval/configs/ARCAGI-Qwen3-235B-A22B-Instruct-2507.yaml](eval/configs/ARCAGI-Qwen3-235B-A22B-Instruct-2507.yaml)
- [eval/data/arc_agi_1.jsonl](eval/data/arc_agi_1.jsonl)

</details>



This document covers the evaluation framework for benchmarking Qwen3 model performance on standardized tasks. The system provides automated inference, scoring, and result analysis capabilities for cognitive reasoning benchmarks like ARC-AGI.

For model deployment serving options, see [4.1](#4.1). For training and fine-tuning evaluation, see [6.3](#6.3).

## Evaluation Framework Architecture

The evaluation system consists of three main components: inference generation, result evaluation, and performance analysis. The framework supports both single-threaded and multi-threaded processing with configurable serving backends.

```mermaid
graph TD
    CONFIG["eval/configs/*.yaml<br/>Configuration Files"] --> INFER["infer_multithread.py<br/>Inference Engine"]
    DATA["eval/data/*.jsonl<br/>Benchmark Data"] --> INFER
    
    INFER --> VLLM_API["utils_vllm.py<br/>vLLM API Client"]
    INFER --> OUTPUT["eval/output/*.jsonl<br/>Model Responses"]
    
    OUTPUT --> EVAL_ENGINE["eval/eval.py<br/>Evaluation Engine"]
    CONFIG --> EVAL_ENGINE
    
    EVAL_ENGINE --> ARC_SCORER["arc_agi_1.py<br/>ARC-AGI Scorer"]
    EVAL_ENGINE --> DETAILS["*_details.jsonl<br/>Detailed Results"]
    EVAL_ENGINE --> RESULTS["eval_res/*_result.txt<br/>Final Scores"]
    
    VLLM_SERVER["vLLM/SGLang Server<br/>Model Serving"] --> VLLM_API
```

**Evaluation Framework Flow**

Sources: [eval/README.md:16-98](), [eval/eval/eval.py:20-87](), [eval/generate_api_answers/infer_multithread.py:67-185]()

## Supported Benchmarks

The framework currently supports ARC-AGI 1 evaluation with extensible architecture for additional benchmarks. Each benchmark implements specific parsing and scoring logic.

| Benchmark | Dataset | Model | Reproduced Score | Config |
|-----------|---------|-------|------------------|--------|
| ARC-AGI 1 | Pass@1 | Qwen3-235B-A22B-Instruct-2507 | 40.75 | `ARCAGI-Qwen3-235B-A22B-Instruct-2507.yaml` |

The `ALL_TASKS` registry in [eval/eval/eval.py:7-10]() maps task names to their corresponding scoring functions:

```python
ALL_TASKS = {}
from arc_agi_1 import compute_scores_arc_agi_1
ALL_TASKS['arc_agi_1'] = compute_scores_arc_agi_1
```

Sources: [eval/README.md:5-13](), [eval/eval/eval.py:7-10]()

## Inference Pipeline

The inference pipeline uses multi-threaded processing to generate model responses efficiently. The system supports resume functionality for interrupted runs and configurable concurrency levels.

```mermaid
graph LR
    YAML_CONFIG["*.yaml Config"] --> INFER_SCRIPT["infer_multithread.py"]
    JSONL_DATA["*.jsonl Input Data"] --> INFER_SCRIPT
    
    INFER_SCRIPT --> THREAD_POOL["ThreadPoolExecutor<br/>max_workers=128"]
    THREAD_POOL --> PROCESS_ITEM["process_item()<br/>Individual Tasks"]
    
    PROCESS_ITEM --> GET_CONTENT["utils_vllm.get_content()<br/>API Calls"]
    GET_CONTENT --> OPENAI_CLIENT["OpenAI Compatible<br/>vLLM/SGLang Server"]
    
    PROCESS_ITEM --> FILE_LOCK["Threading.Lock<br/>Output Synchronization"]
    FILE_LOCK --> OUTPUT_JSONL["Output *.jsonl<br/>Incremental Results"]
```

**Multi-threaded Inference Architecture**

The `process_item` function in [eval/generate_api_answers/infer_multithread.py:31-64]() handles individual inference requests with proper synchronization:

```python
def process_item(item, output_file, base_url, model_name, temperature, top_p, max_tokens, top_k, presence_penalty):
    result = copy.deepcopy(item)
    response = get_content(item["prompt"], base_url, model_name, temperature, top_p, max_tokens, top_k, presence_penalty)
    
    if "gen" not in result:
        result["gen"] = []
    result["gen"].append(response)
    
    with file_lock:
        with open(output_file, "a", encoding="utf-8") as g:
            g.write(json.dumps(result, ensure_ascii=False) + "\n")
```

Sources: [eval/generate_api_answers/infer_multithread.py:31-64](), [eval/generate_api_answers/infer_multithread.py:153-182]()

## Model Serving Integration

The evaluation framework integrates with multiple serving backends through a unified API interface. The `utils_vllm.py` module provides OpenAI-compatible client functionality.

```mermaid
graph TD
    EVAL_CONFIG["Evaluation Config<br/>base_url: http://127.0.0.1:8030/v1<br/>model_name: Qwen/Qwen3-235B-A22B-Instruct-2507"] --> GET_CONTENT["get_content()<br/>utils_vllm.py:20-89"]
    
    GET_CONTENT --> OPENAI_CLIENT["OpenAI Client<br/>IS_OPENAI_V1 Compatible"]
    OPENAI_CLIENT --> VLLM_SERVER["vLLM Server<br/>--port 8030<br/>--tensor-parallel-size 8"]
    OPENAI_CLIENT --> SGLANG_SERVER["SGLang Router<br/>--port 30000<br/>--dp-size 4"]
    
    GET_CONTENT --> ERROR_HANDLING["Exception Handling<br/>APIError, RateLimitError<br/>ClientError"]
    ERROR_HANDLING --> RETRY_LOGIC["Backoff Strategy<br/>time.sleep(random.randint(25, 35))"]
```

**Serving Backend Integration**

The `get_content` function handles API communication with comprehensive error handling:

```python
def get_content(query, base_url, model_name, temperature, top_p, max_tokens, top_k, presence_penalty):
    # OpenAI v1 compatibility check and client setup
    if IS_OPENAI_V1:
        client = openai.OpenAI(api_key=API_KEY, base_url=base_url, timeout=httpx.Timeout(API_REQUEST_TIMEOUT))
    
    # Exception handling for various API errors
    try:
        completion = call_func(**call_args)
        result = completion.choices[0].message.content
    except (APIConnectionError, RateLimitError) as e:
        time.sleep(random.randint(25, 35))
        raise ClientError(err_msg) from e
```

Sources: [eval/generate_api_answers/utils_vllm.py:20-89](), [eval/README.md:32-66]()

## Evaluation and Scoring

The scoring system implements task-specific evaluation logic with detailed result tracking. The ARC-AGI evaluator uses exact match scoring with JSON parsing for structured outputs.

```mermaid
graph TD
    MODEL_OUTPUT["Model Generation<br/>Raw Text Response"] --> PARSE_OUTPUT["parse_model_output()<br/>arc_agi_1.py:6-27"]
    
    PARSE_OUTPUT --> JSON_PARSE["json.loads()<br/>Direct JSON"]
    PARSE_OUTPUT --> REGEX_EXTRACT["re.findall()<br/>```json``` blocks"]
    PARSE_OUTPUT --> ARRAY_MATCH["Array Pattern<br/>[[...]] structures"]
    
    JSON_PARSE --> SOLUTION_SCORE["solution_score()<br/>arc_agi_1.py:30-33"]
    REGEX_EXTRACT --> SOLUTION_SCORE
    ARRAY_MATCH --> SOLUTION_SCORE
    
    SOLUTION_SCORE --> EXACT_MATCH["1.0 if predicted == ground_truth<br/>else 0.0"]
    EXACT_MATCH --> TASK_SCORES["taskid2score<br/>defaultdict(list)"]
    TASK_SCORES --> FINAL_ACCURACY["np.mean() per task<br/>Average across 400 tasks"]
```

**ARC-AGI Scoring Pipeline**

The `parse_model_output` function in [eval/eval/arc_agi_1.py:6-27]() handles various output formats:

```python
def parse_model_output(output):
    try:
        return json.loads(output)
    except json.JSONDecodeError:
        json_match = re.findall(r"```(?:json|python)\s*(.*?)\s*```", output, re.DOTALL)
        if json_match:
            try:
                return json.loads(json_match[-1])
            except json.JSONDecodeError:
                return None
```

The `compute_scores_arc_agi_1` function processes all evaluation results:

```python
def compute_scores_arc_agi_1(jobs, cache_path):
    taskid2score = defaultdict(list)
    for job in jobs:
        parsed_pred = parse_model_output(job["gen"][0])
        solu_score = solution_score(parsed_pred, job.get("answer")) if parsed_pred else 0.0
        job.update({"acc": solu_score})
        taskid2score[job["task_id"]].append(solu_score)
    
    return sum(np.mean(x) for x in taskid2score.values()) / len(taskid2score)
```

Sources: [eval/eval/arc_agi_1.py:6-53](), [eval/eval/arc_agi_1.py:30-33](), [eval/eval/arc_agi_1.py:36-53]()

## Configuration System

The evaluation framework uses YAML-based configuration for reproducible experiments. Configuration files specify model parameters, serving endpoints, and evaluation settings.

**Configuration Structure:**

```yaml
# Data paths
input_file: "data/arc_agi_1.jsonl"
output_file: "output/ARCAGI-Qwen3-235B-A22B-Instruct-2507.jsonl"

# Sampling parameters
n_samples: 1
max_workers: 128

# vLLM server settings  
base_url: 'http://127.0.0.1:8030/v1'
model_name: 'Qwen/Qwen3-235B-A22B-Instruct-2507'

# Generation parameters
top_p: 0.8
temperature: 0.7
top_k: 20
max_tokens: 32768
presence_penalty: 1.5

# Evaluation paths
eval_input_path: output/ARCAGI-Qwen3-235B-A22B-Instruct-2507.jsonl
details_path: output/ARCAGI-Qwen3-235B-A22B-Instruct-2507_details.jsonl
task_name: arc_agi_1
```

The configuration loading in [eval/generate_api_answers/infer_multithread.py:76-89]() and [eval/eval/eval.py:29-42]() includes comprehensive error handling for missing parameters and invalid YAML syntax.

Sources: [eval/configs/ARCAGI-Qwen3-235B-A22B-Instruct-2507.yaml:1-27](), [eval/generate_api_answers/infer_multithread.py:76-113]()

## Performance Optimization

The framework implements several optimization strategies for large-scale evaluation:

### Multi-threaded Processing
- Configurable `max_workers` parameter (default: 128 threads)
- Thread-safe file I/O with `file_lock` synchronization
- Resume capability through `count_completed_samples` function

### Serving Backend Optimization  
- SGLang router recommended for faster evaluation with data parallelism
- Configurable `dp_size` for distributed processing
- Automatic retry logic with exponential backoff

### Memory Management
- Streaming JSONL processing to avoid loading entire datasets
- Incremental result writing for fault tolerance
- `copy.deepcopy` for thread-safe data handling

The `count_completed_samples` function in [eval/generate_api_answers/infer_multithread.py:16-28]() enables resuming interrupted evaluations:

```python
def count_completed_samples(output_file):
    prompt_counts = collections.defaultdict(int)
    if os.path.exists(output_file) and os.path.getsize(output_file) > 0:
        with open(output_file, "r", encoding="utf-8") as f:
            for line in f:
                try:
                    item = json.loads(line)
                    gen_count = len(item.get("gen", []))
                    prompt_counts[item["prompt"]] += gen_count
                except json.JSONDecodeError:
                    continue
    return prompt_counts
```

Sources: [eval/generate_api_answers/infer_multithread.py:16-28](), [eval/generate_api_answers/infer_multithread.py:132-149](), [eval/README.md:52-66]()

---

# Page: Evaluation Implementation Details

# Evaluation Implementation Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval/eval/arc_agi_1.py](eval/eval/arc_agi_1.py)
- [eval/eval/eval.py](eval/eval/eval.py)
- [eval/eval_res/ARCAGI-Qwen3-235B-A22B-Instruct-2507_eval_result.txt](eval/eval_res/ARCAGI-Qwen3-235B-A22B-Instruct-2507_eval_result.txt)
- [eval/generate_api_answers/infer_multithread.py](eval/generate_api_answers/infer_multithread.py)
- [eval/generate_api_answers/utils_vllm.py](eval/generate_api_answers/utils_vllm.py)
- [eval/output/ARCAGI-Qwen3-235B-A22B-Instruct-2507.jsonl](eval/output/ARCAGI-Qwen3-235B-A22B-Instruct-2507.jsonl)
- [eval/output/ARCAGI-Qwen3-235B-A22B-Instruct-2507_details.jsonl](eval/output/ARCAGI-Qwen3-235B-A22B-Instruct-2507_details.jsonl)

</details>



This document describes the technical implementation of the evaluation system used to assess Qwen3 model performance on various tasks. The system provides a complete pipeline for generating model responses via API calls and computing accuracy metrics against ground truth answers.

For information about evaluation benchmarks and results, see [Evaluation and Testing](#8). For training methodologies, see [Training and Fine-tuning](#7.1).

## System Architecture

The evaluation system consists of two main phases: response generation and scoring. The generation phase uses multithreaded API calls to obtain model responses, while the scoring phase computes accuracy metrics by comparing responses against ground truth answers.

### Evaluation Pipeline Overview

```mermaid
flowchart TD
    A["Input JSONL"] --> B["infer_multithread.py"]
    B --> C["utils_vllm.get_content()"]
    C --> D["OpenAI Compatible API"]
    D --> E["Model Response"]
    E --> F["Output JSONL"]
    F --> G["eval.py"]
    G --> H["arc_agi_1.compute_scores_arc_agi_1()"]
    H --> I["parse_model_output()"]
    I --> J["solution_score()"]
    J --> K["Details JSONL + Accuracy"]
```

Sources: [eval/generate_api_answers/infer_multithread.py:1-186](), [eval/eval/eval.py:1-88](), [eval/eval/arc_agi_1.py:1-61]()

### Core Components

```mermaid
graph TB
    A["infer_multithread.py"] --> B["process_item()"]
    A --> C["count_completed_samples()"]
    B --> D["utils_vllm.get_content()"]
    
    E["eval.py"] --> F["get_after_think()"]
    E --> G["ALL_TASKS"]
    G --> H["compute_scores_arc_agi_1()"]
    
    H --> I["parse_model_output()"]
    H --> J["solution_score()"]
    H --> K["save_cache()"]
    
    D --> L["OpenAI Client"]
    L --> M["API Request/Response"]
```

Sources: [eval/generate_api_answers/infer_multithread.py:31-64](), [eval/eval/eval.py:7-11](), [eval/eval/arc_agi_1.py:6-61]()

## Response Generation System

The response generation system handles concurrent API calls to obtain model responses for evaluation tasks.

### Multithreaded Inference

The `infer_multithread.py` script orchestrates parallel API calls using `ThreadPoolExecutor` to maximize throughput. It tracks completed samples to support resumable execution.

Key functions:
- `process_item()`: Processes individual evaluation items by calling the model API
- `count_completed_samples()`: Counts previously completed samples for resumable execution
- Configuration loaded from YAML files with parameters like `max_workers`, `base_url`, `model_name`

```mermaid
sequenceDiagram
    participant M as "infer_multithread.py"
    participant T as "ThreadPoolExecutor"
    participant U as "utils_vllm.get_content()"
    participant A as "OpenAI API"
    
    M->>M: "Load YAML config"
    M->>M: "count_completed_samples()"
    M->>T: "Submit process_item() tasks"
    T->>U: "Call for each item"
    U->>A: "HTTP request with prompt"
    A->>U: "Model response"
    U->>T: "Return response"
    T->>M: "Write to output JSONL"
```

Sources: [eval/generate_api_answers/infer_multithread.py:67-185](), [eval/generate_api_answers/infer_multithread.py:31-64](), [eval/generate_api_answers/infer_multithread.py:16-28]()

### API Communication

The `utils_vllm.py` module provides OpenAI-compatible API communication with error handling and retry logic.

The `get_content()` function supports both OpenAI v1.0+ and legacy versions, handling:
- Authentication via `OPENAI_API_KEY` environment variable
- Timeout configuration via `OPENAI_API_REQUEST_TIMEOUT`
- Error handling for rate limits, connection errors, and context length exceeded

```mermaid
flowchart TD
    A["get_content()"] --> B{"OpenAI v1.0+?"}
    B -->|Yes| C["openai.OpenAI()"]
    B -->|No| D["openai.ChatCompletion.create()"]
    
    C --> E["client.chat.completions.create()"]
    D --> E
    
    E --> F{"Success?"}
    F -->|Yes| G["Return response content"]
    F -->|No| H["Handle Error"]
    
    H --> I{"Max context?"}
    I -->|Yes| J["Return max length exceeded"]
    I -->|No| K["Raise ClientError with retry"]
```

Sources: [eval/generate_api_answers/utils_vllm.py:20-89](), [eval/generate_api_answers/utils_vllm.py:8-14](), [eval/generate_api_answers/utils_vllm.py:70-88]()

## Evaluation and Scoring System

The evaluation system processes generated responses and computes accuracy metrics using task-specific evaluation logic.

### Evaluation Orchestration

The `eval.py` script serves as the main entry point for evaluation, loading YAML configuration and delegating to task-specific evaluators.

Key components:
- `ALL_TASKS` dictionary maps task names to evaluation functions
- `get_after_think()` extracts content after thinking blocks for models that use reasoning modes
- Configuration validation ensures required parameters are present

```mermaid
flowchart TD
    A["eval.py main()"] --> B["Load YAML config"]
    B --> C["Validate config params"]
    C --> D["Load generated responses"]
    D --> E["get_after_think()"]
    E --> F["ALL_TASKS[task_name]()"]
    F --> G["Task-specific evaluator"]
    G --> H["Compute accuracy"]
    H --> I["Print results"]
```

Sources: [eval/eval/eval.py:20-87](), [eval/eval/eval.py:12-18](), [eval/eval/eval.py:7-11]()

### ARC-AGI Evaluation

The `arc_agi_1.py` module implements evaluation logic specific to ARC-AGI reasoning tasks.

#### Response Parsing

The `parse_model_output()` function handles multiple response formats:
- Direct JSON parsing
- JSON extraction from code blocks (```json``` or ```python```)
- Array pattern matching using regex for malformed responses

```mermaid
flowchart TD
    A["parse_model_output()"] --> B{"Direct JSON parse?"}
    B -->|Success| C["Return parsed JSON"]
    B -->|Fail| D["Search for ```json``` blocks"]
    D --> E{"JSON block found?"}
    E -->|Yes| F["Parse JSON from block"]
    E -->|No| G["Regex search for arrays"]
    G --> H{"Array pattern found?"}
    H -->|Yes| I["Parse last array match"]
    H -->|No| J["Return None"]
    
    F --> K{"Parse successful?"}
    I --> K
    K -->|Yes| C
    K -->|No| J
```

Sources: [eval/eval/arc_agi_1.py:6-28](), [eval/eval/arc_agi_1.py:10-14](), [eval/eval/arc_agi_1.py:18-27]()

#### Scoring Logic

The `solution_score()` function implements exact match scoring between predicted and ground truth responses. The `compute_scores_arc_agi_1()` function aggregates scores across all tasks.

Key features:
- Exact match scoring (1.0 for perfect match, 0.0 otherwise)
- Per-task score aggregation with mean calculation
- Validation that ARC-AGI dataset contains exactly 400 tasks
- Results caching to detailed JSONL file

```mermaid
flowchart TD
    A["compute_scores_arc_agi_1()"] --> B["For each job"]
    B --> C["parse_model_output()"]
    C --> D["solution_score()"]
    D --> E{"Exact match?"}
    E -->|Yes| F["Score = 1.0"]
    E -->|No| G["Score = 0.0"]
    
    F --> H["Update job with accuracy"]
    G --> H
    H --> I["Add to taskid2score"]
    I --> J["save_cache()"]
    J --> K["Validate 400 tasks"]
    K --> L["Return mean accuracy"]
```

Sources: [eval/eval/arc_agi_1.py:36-54](), [eval/eval/arc_agi_1.py:30-34](), [eval/eval/arc_agi_1.py:56-61]()

## Configuration and Data Flow

### Configuration Management

Both generation and evaluation scripts use YAML configuration files to manage parameters:

**Generation Configuration:**
- `input_file`: Path to evaluation prompts JSONL
- `output_file`: Path for generated responses  
- `n_samples`: Number of samples per prompt
- `max_workers`: Thread pool size
- `base_url`, `model_name`: API endpoint configuration
- Sampling parameters: `temperature`, `top_p`, `top_k`, `max_tokens`

**Evaluation Configuration:**
- `eval_input_path`: Path to generated responses JSONL
- `details_path`: Path for detailed results output
- `task_name`: Evaluation task identifier

### Data Formats

The system processes data in JSONL format with specific schemas:

**Input Format (Evaluation Prompts):**
```json
{
  "prompt": "Here are the example input and output pairs...",
  "answer": [[2, 0, 0, 3], [0, 0, 0, 0], ...],
  "task_id": "66e6c45b"
}
```

**Generated Response Format:**
```json
{
  "prompt": "...",
  "answer": [...],
  "task_id": "66e6c45b",
  "gen": ["Let's analyze the pattern...```json\n[[2, 0, 0, 3], ...]```"]
}
```

**Detailed Results Format:**
```json
{
  "prompt": "...",
  "answer": [...],
  "task_id": "66e6c45b", 
  "gen": ["..."],
  "acc": 1.0
}
```

Sources: [eval/output/ARCAGI-Qwen3-235B-A22B-Instruct-2507.jsonl:1-7](), [eval/output/ARCAGI-Qwen3-235B-A22B-Instruct-2507_details.jsonl:1-7]()

## Error Handling and Resilience

### API Error Handling

The system implements comprehensive error handling for API communication:
- `ClientError` exceptions for retriable errors with exponential backoff
- Context length handling returns special error indicators
- Rate limit and connection error retry with random delays

### Resumable Execution

The generation system supports resumable execution by tracking completed samples:
- `count_completed_samples()` analyzes existing output files
- Only processes remaining samples on restart
- Thread-safe file writing with locks

### Response Parsing Robustness

The evaluation system handles malformed model responses through multiple parsing strategies:
- Progressive fallback from direct JSON to pattern extraction
- Graceful handling of parsing failures with zero scores
- Detailed error logging for debugging

Sources: [eval/generate_api_answers/utils_vllm.py:16-17](), [eval/generate_api_answers/utils_vllm.py:76-88](), [eval/generate_api_answers/infer_multithread.py:16-28](), [eval/eval/arc_agi_1.py:6-28]()

---

# Page: Development and Contribution

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)

</details>



This document provides guidelines and workflows for developers contributing to the Qwen3 ecosystem. It covers issue reporting procedures, contribution workflows, community engagement protocols, and development environment setup. This documentation supports both code contributions and community participation in the open-source Qwen3 project.

For information about the documentation build system and automated workflows, see [Documentation System and Workflows](#9.1). For details about automated community management systems, see [Community Management and Automation](#9.2).

## Issue Reporting and Community Support

The Qwen3 project uses a structured issue reporting system to efficiently triage and resolve problems. The project channels different types of contributions through specific pathways to ensure appropriate handling.

### Issue Classification System

```mermaid
flowchart TD
    USER["Developer/User"] --> ISSUE_CHOICE{"Issue Type"}
    
    ISSUE_CHOICE -->|"Bug Report"| BUG_TEMPLATE["bug_report.yml<br/>Structured Template"]
    ISSUE_CHOICE -->|"Feature Request"| FEATURE_POLL["GitHub Discussions<br/>Feature Polls"]
    ISSUE_CHOICE -->|"Question"| QA_DISCUSSION["GitHub Discussions<br/>Q&A Category"]
    ISSUE_CHOICE -->|"General Discussion"| GENERAL_DISCUSSION["GitHub Discussions<br/>General Category"]
    
    BUG_TEMPLATE --> BUG_FIELDS["Required Fields:<br/>- Description<br/>- Reproduction Steps<br/>- Environment Info<br/>- Logs"]
    
    FEATURE_POLL --> COMMUNITY_VOTE["Community Voting<br/>Interest Assessment"]
    QA_DISCUSSION --> QUICK_HELP["Quick Response<br/>Community Support"]
    GENERAL_DISCUSSION --> OPEN_FORUM["Open Discussion<br/>Ideas & Feedback"]
    
    BUG_FIELDS --> VALIDATION["Template Validation<br/>Required Fields Check"]
    VALIDATION --> TRIAGE["Issue Triage<br/>Priority Assignment"]
```

**Issue Template Configuration**

The project uses `blank_issues_enabled: false` in [.github/ISSUE_TEMPLATE/config.yml:1]() to ensure all issues follow structured templates. This configuration redirects users to appropriate channels:

| Issue Type | Destination | Purpose |
|-----------|-------------|---------|
| Feature Request | GitHub Discussions Polls | Community interest assessment |
| Questions | GitHub Discussions Q&A | Quick support and clarification |
| General Discussion | GitHub Discussions General | Open-ended community topics |
| Bug Reports | Structured Issue Template | Formal problem reporting |

Sources: [.github/ISSUE_TEMPLATE/config.yml:1-11]()

### Bug Report Requirements

The bug report template enforces specific requirements to ensure reproducible and actionable issue reports:

**Required Information Structure**
- **Description**: Clear problem statement [.github/ISSUE_TEMPLATE/bug_report.yml:36-42]()
- **Reproduction**: Minimal reproducible code or Qwen Chat share links [.github/ISSUE_TEMPLATE/bug_report.yml:44-50]()
- **Environment Information**: Software versions, OS, GPU details [.github/ISSUE_TEMPLATE/bug_report.yml:62-68]()
- **Known Issue Check**: Verification against existing documentation [.github/ISSUE_TEMPLATE/bug_report.yml:70-75]()

**Title Guidelines**: Include model ID (e.g., `Qwen3-8B`, `Qwen3-30B-A3B-Instruct-2507-FP8`) and framework (`transformers`, `vllm`, `sglang`) in titles [.github/ISSUE_TEMPLATE/bug_report.yml:16-18]().

**Scope Limitations**: This repository covers only open-weight Qwen language models. Issues for `Qwen-Coder`, `Qwen-VL`, `Qwen-Omni`, or Qwen API services should be directed to appropriate channels [.github/ISSUE_TEMPLATE/bug_report.yml:32-34]().

Sources: [.github/ISSUE_TEMPLATE/bug_report.yml:1-76]()

## Development Workflow and Contribution Process

The Qwen3 project follows standard open-source development practices with automated workflows and community review processes.

### Contribution Workflow

```mermaid
flowchart LR
    FORK["Fork Repository"] --> CLONE["Clone Locally"]
    CLONE --> BRANCH["Create Feature Branch"]
    BRANCH --> DEVELOP["Development Work"]
    
    DEVELOP --> CODE_CHANGES["Code Changes"]
    DEVELOP --> DOC_CHANGES["Documentation Updates"]
    DEVELOP --> TEST_CHANGES["Test Additions"]
    
    CODE_CHANGES --> COMMIT["Commit Changes"]
    DOC_CHANGES --> COMMIT
    TEST_CHANGES --> COMMIT
    
    COMMIT --> PUSH["Push to Fork"]
    PUSH --> PR["Create Pull Request"]
    
    PR --> CI_CHECKS["Automated CI Checks<br/>GitHub Actions"]
    CI_CHECKS --> REVIEW["Community Review"]
    REVIEW --> MERGE["Merge to Main"]
    
    subgraph "CI Pipeline"
        LINT["Code Linting"]
        BUILD["Documentation Build"]
        TESTS["Unit Tests"]
        BENCHMARKS["Performance Tests"]
    end
    
    CI_CHECKS --> LINT
    CI_CHECKS --> BUILD
    CI_CHECKS --> TESTS
    CI_CHECKS --> BENCHMARKS
```

**Development Environment Setup**

1. **Repository Structure**: The main repository at `https://github.com/QwenLM/Qwen3` contains core model implementations, deployment configurations, and documentation source files.

2. **Local Development**: Set up local development environment with required dependencies for model inference, documentation building, and testing frameworks.

3. **Testing Requirements**: Contributions should include appropriate tests in the evaluation framework and benchmarking suite where applicable.

Sources: Based on standard GitHub workflow patterns referenced in the repository structure

### Code Contribution Guidelines

**Model Implementation Contributions**
- Follow existing architecture patterns in model definitions
- Include appropriate quantization support where applicable
- Maintain compatibility with deployment frameworks (`vllm`, `sglang`, `transformers`)

**Documentation Contributions**
- Use Sphinx/MyST format for technical documentation
- Include both English and Chinese localization support
- Follow existing template patterns for consistency

**Configuration Contributions**
- Maintain YAML configuration consistency across deployment scenarios
- Include validation for configuration parameters
- Document configuration options thoroughly

Sources: Inferred from repository structure and documentation patterns

## Community Engagement and Support Channels

The Qwen3 project maintains multiple channels for community engagement, each serving specific purposes in the development ecosystem.

### Communication Channels

| Channel | Purpose | Response Time | Best For |
|---------|---------|---------------|----------|
| GitHub Issues | Bug reports, formal problems | 1-3 business days | Reproducible bugs, technical issues |
| GitHub Discussions | Feature requests, Q&A | Community-driven | Ideas, questions, voting |
| Pull Requests | Code contributions | Review cycle varies | Direct contributions |
| Documentation | Self-service help | Immediate | Getting started, API reference |

**Community Guidelines**
- **Language**: English is required for all formal communications [.github/ISSUE_TEMPLATE/bug_report.yml:13-14]()
- **Scope**: Focus on open-weight Qwen language models only
- **Quality**: Provide reproducible examples and clear descriptions
- **Search First**: Check existing issues and documentation before posting

### Issue Lifecycle Management

```mermaid
stateDiagram-v2
    [*] --> REPORTED: "User Reports Issue"
    REPORTED --> VALIDATED: "Template Validation"
    VALIDATED --> TRIAGED: "Priority Assignment"
    
    TRIAGED --> IN_PROGRESS: "Developer Assignment"
    TRIAGED --> NEEDS_INFO: "Insufficient Information"
    TRIAGED --> DUPLICATE: "Already Reported"
    TRIAGED --> WONTFIX: "Out of Scope"
    
    NEEDS_INFO --> VALIDATED: "Additional Info Provided"
    NEEDS_INFO --> CLOSED: "No Response"
    
    IN_PROGRESS --> TESTING: "Fix Implementation"
    TESTING --> RESOLVED: "Verification Complete"
    
    DUPLICATE --> CLOSED: "Reference Main Issue"
    WONTFIX --> CLOSED: "Explanation Provided"
    RESOLVED --> CLOSED: "User Confirmation"
    
    CLOSED --> [*]
```

**Automated Workflows**: The project uses GitHub Actions for automated issue management, including label assignment, stale issue cleanup, and response tracking.

Sources: [.github/ISSUE_TEMPLATE/bug_report.yml:70-75](), workflow patterns from repository automation

## Development Environment and Tools

The Qwen3 development ecosystem includes comprehensive tooling for model development, testing, and deployment validation.

### Required Development Dependencies

**Core Dependencies**
- Python 3.8+ with PyTorch ecosystem
- Transformers library for model integration
- Quantization libraries (GPTQ, AWQ) for optimization testing
- Deployment frameworks (vLLM, SGLang) for serving validation

**Documentation Tools**
- Sphinx documentation system with Furo theme
- MyST parser for Markdown support
- Internationalization tools for Chinese localization
- GitHub Pages deployment pipeline

**Testing and Benchmarking**
- Performance benchmarking suite for speed testing
- Evaluation framework for model quality assessment
- Multi-hardware testing (CUDA, GCU, Apple Silicon)
- Integration testing across deployment platforms

### Development Best Practices

**Code Quality Standards**
- Follow Python PEP 8 style guidelines
- Include type hints for public APIs
- Maintain backward compatibility for model interfaces
- Document configuration parameters thoroughly

**Testing Requirements**
- Unit tests for core functionality
- Integration tests for deployment scenarios
- Performance regression testing
- Cross-platform compatibility validation

**Documentation Standards**
- Include code examples in all feature documentation
- Maintain both English and Chinese versions
- Update changelog for user-facing changes
- Cross-reference related deployment options

Sources: Inferred from repository structure, documentation system requirements, and development tool configurations

---

# Page: Documentation System and Workflows

# Documentation System and Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/requirements-docs.txt](docs/requirements-docs.txt)
- [docs/source/_static/css/custom.css](docs/source/_static/css/custom.css)
- [docs/source/_static/design-tabs.js](docs/source/_static/design-tabs.js)

</details>



## Purpose and Scope

This document explains the technical infrastructure behind the Qwen3 documentation system, including the Sphinx-based build pipeline, theme customizations, interactive JavaScript components, and automated workflows. It covers the documentation build process, styling system, and the tools that generate and maintain the project's documentation website.

For information about community management and automated repository workflows, see [Community Management and Automation](#9.2).

## Documentation Architecture Overview

The Qwen3 documentation system is built on Sphinx with modern extensions and custom styling components.

```mermaid
graph TB
    subgraph "Documentation Sources"
        RST["RST Files<br/>(docs/source/)"]
        MD["Markdown Files<br/>(MyST Parser)"]
        CONF["conf.py<br/>(Sphinx Config)"]
    end
    
    subgraph "Build Pipeline"
        SPHINX["sphinx<8,>4.5.0<br/>(Core Engine)"]
        MYSTPARSER["myst-parser==4.0.0<br/>(Markdown Support)"]
        EXTENSIONS["Sphinx Extensions<br/>(copybutton, design)"]
    end
    
    subgraph "Theme System"
        FURO["furo<br/>(Base Theme)"]
        CUSTOMCSS["custom.css<br/>(Style Override)"]
        DESIGNTABS["design-tabs.js<br/>(Interactive Features)"]
    end
    
    subgraph "Output Artifacts"
        HTML["Static HTML<br/>(_build/html/)"]
        ASSETS["Static Assets<br/>(_static/)"]
        SEARCHINDEX["Search Index<br/>(searchindex.js)"]
    end
    
    RST --> SPHINX
    MD --> MYSTPARSER
    MYSTPARSER --> SPHINX
    CONF --> SPHINX
    
    FURO --> SPHINX
    CUSTOMCSS --> SPHINX
    EXTENSIONS --> SPHINX
    
    SPHINX --> HTML
    DESIGNTABS --> ASSETS
    CUSTOMCSS --> ASSETS
    SPHINX --> SEARCHINDEX
```

**Sources:** [docs/requirements-docs.txt:1-6]()

## Build System Components

The documentation build system relies on several key Python packages defined in the requirements file:

| Component | Version Constraint | Purpose |
|-----------|-------------------|---------|
| `furo` | Latest | Modern Sphinx theme providing clean UI |
| `myst-parser` | `==4.0.0` | Enables Markdown support in Sphinx |
| `sphinx` | `<8,>4.5.0` | Core documentation engine |
| `sphinx-copybutton` | Latest | Adds copy buttons to code blocks |
| `sphinx-design` | `>=0.6.0` | Provides UI components like tabs and cards |

The build process transforms source files through Sphinx's extension system, applying themes and generating static HTML output with embedded JavaScript functionality.

**Sources:** [docs/requirements-docs.txt:1-6]()

## Theme and Styling System

The documentation uses the Furo theme enhanced with custom CSS styling and JavaScript components for improved user experience.

```mermaid
graph LR
    subgraph "Base Theme"
        FURO_THEME["furo<br/>(PyPI Package)"]
        FURO_VARS["CSS Variables<br/>(--color-*)"]
    end
    
    subgraph "Custom Styling"
        CUSTOM_CSS["custom.css"]
        TYPOGRAPHY["Typography Rules<br/>(h1-h6, font-size)"]
        TERMINAL_STYLE["Terminal Styling<br/>(.terminal class)"]
        DROPDOWN_STYLE["Dropdown Styling<br/>(.sd-dropdown)"]
    end
    
    subgraph "Interactive Components"
        DESIGN_TABS_JS["design-tabs.js"]
        TAB_SYNC["Tab Synchronization<br/>(data-sync-id)"]
        SESSION_STORAGE["sessionStorage<br/>(sphinx-design-tab-id-)"]
        URL_PARAMS["URL Parameters<br/>(tab selection)"]
    end
    
    FURO_THEME --> CUSTOM_CSS
    FURO_VARS --> TERMINAL_STYLE
    CUSTOM_CSS --> TYPOGRAPHY
    CUSTOM_CSS --> DROPDOWN_STYLE
    
    DESIGN_TABS_JS --> TAB_SYNC
    TAB_SYNC --> SESSION_STORAGE
    TAB_SYNC --> URL_PARAMS
```

### Typography System

The custom CSS defines a hierarchical typography system with consistent spacing:

- **H1**: `1.75rem` font-size, `2.5rem` line-height
- **H2**: `1.5rem` font-size, `2rem` line-height  
- **H3**: `1.25rem` font-size, `1.75rem` line-height
- **H4**: `1.125rem` font-size, `1.5rem` line-height

All headings have standardized margins of `1.875rem` top and `1rem` bottom for visual consistency.

### Terminal Styling

Terminal output is styled with a black background and specialized color coding:
- **System output**: `greenyellow` color via `.system` class
- **User input**: `yellowgreen` color via `.user` class
- **Base terminal**: `12px` font-size with word-break handling

**Sources:** [docs/source/_static/css/custom.css:1-87]()

## Interactive Features

The documentation includes JavaScript-enhanced interactive components, primarily focused on synchronized tab selection across pages.

### Tab Synchronization System

The `design-tabs.js` implements a sophisticated tab synchronization mechanism:

```mermaid
graph TD
    subgraph "Tab Elements"
        TAB_LABELS[".sd-tab-label<br/>(HTML Elements)"]
        SYNC_ATTRS["data-sync-id<br/>data-sync-group<br/>(HTML Attributes)"]
    end
    
    subgraph "JavaScript Functions"
        CREATE_KEY["create_key()<br/>(Generate Sync Keys)"]
        READY["ready()<br/>(Initialize Listeners)"]
        ON_CLICK["onSDLabelClick()<br/>(Handle Tab Selection)"]
    end
    
    subgraph "Storage Layer"
        SESSION_STORAGE["sessionStorage<br/>(Persistence)"]
        STORAGE_PREFIX["storageKeyPrefix<br/>('sphinx-design-tab-id-')"]
        URL_SEARCH["URLSearchParams<br/>(URL-based Selection)"]
    end
    
    subgraph "Global State"
        SD_ELEMENTS["sd_id_to_elements<br/>(Element Map)"]
    end
    
    TAB_LABELS --> CREATE_KEY
    SYNC_ATTRS --> CREATE_KEY
    CREATE_KEY --> READY
    READY --> ON_CLICK
    
    ON_CLICK --> SESSION_STORAGE
    SESSION_STORAGE --> STORAGE_PREFIX
    URL_SEARCH --> SESSION_STORAGE
    
    READY --> SD_ELEMENTS
    ON_CLICK --> SD_ELEMENTS
```

### Key Functions

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `create_key()` | Generates sync keys from element attributes | Returns `[group, id, key]` tuple from `data-sync-*` attributes |
| `ready()` | Initializes tab system on DOM load | Finds all `.sd-tab-label` elements and sets up event listeners |
| `onSDLabelClick()` | Handles tab selection events | Synchronizes all tabs with same sync ID and updates storage |

The system supports URL parameters for initial tab selection and maintains state across page navigation using `sessionStorage`.

**Sources:** [docs/source/_static/design-tabs.js:1-108]()

## File Organization Structure

The documentation system follows a standard Sphinx directory layout:

```
docs/
├── requirements-docs.txt          # Build dependencies
├── source/                        # Source documentation files
│   ├── _static/                   # Static assets
│   │   ├── css/
│   │   │   └── custom.css         # Theme customizations
│   │   └── design-tabs.js         # Interactive JavaScript
│   └── conf.py                    # Sphinx configuration
└── _build/                        # Generated output (gitignored)
    └── html/                      # Static HTML files
```

This structure separates source content from build artifacts and organizes static assets for theme customization and interactive features.

**Sources:** [docs/requirements-docs.txt:1-6](), [docs/source/_static/css/custom.css:1-87](), [docs/source/_static/design-tabs.js:1-108]()

---

# Page: Community Management and Automation

# Community Management and Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/inactive.yml](.github/workflows/inactive.yml)

</details>



This document describes the automated systems implemented in the Qwen3 repository for managing community contributions, issue lifecycles, and repository maintenance. These systems help maintain repository health by automatically handling inactive content and streamlining community interaction workflows.

For information about the documentation build system and development workflows, see [Documentation System and Workflows](#9.1). For guidance on contributing to the project, see [Development and Contribution](#9).

## Purpose and Scope

The community management automation system consists of GitHub Actions workflows that automatically handle routine repository maintenance tasks. The primary focus is on managing the lifecycle of issues and pull requests to prevent repository clutter while maintaining an open and welcoming environment for contributors.

The automation system handles:
- Automatic detection and marking of inactive issues
- Closing of stale issues after appropriate notice
- Locking of resolved threads to prevent unnecessary reopening
- Selective exemption of important content types from automation

## Automation Architecture

The community management system operates through scheduled GitHub Actions workflows that run automated maintenance tasks on a regular basis.

```mermaid
flowchart TD
    SCHEDULE["Daily Cron Schedule<br/>0 8 * * *"] --> WORKFLOW["inactive.yml Workflow"]
    
    WORKFLOW --> STALE_ACTION["actions/stale@v9"]
    WORKFLOW --> LOCK_ACTION["dessant/lock-threads@v5"]
    
    STALE_ACTION --> DETECT["Detect Inactive Issues<br/>30 days threshold"]
    STALE_ACTION --> MARK["Mark as 'inactive'<br/>Add stale label"]
    STALE_ACTION --> CLOSE["Close After 7 Days<br/>Total 37 days"]
    
    LOCK_ACTION --> LOCK_ISSUES["Lock Closed Issues<br/>30 days post-close"]
    LOCK_ACTION --> LOCK_PRS["Lock Closed PRs<br/>30 days post-close"]
    
    DETECT --> EXEMPT_CHECK{"Exempt Labels?<br/>enhancement, discussion"}
    EXEMPT_CHECK -->|Yes| SKIP["Skip Automation"]
    EXEMPT_CHECK -->|No| MARK
    
    MARK --> NOTIFY["Post Stale Message"]
    CLOSE --> AUTO_COMMENT["Post Closure Message"]
    LOCK_ISSUES --> LOCK_COMMENT_ISSUE["Post Lock Message<br/>for Issues"]
    LOCK_PRS --> LOCK_COMMENT_PR["Post Lock Message<br/>for PRs"]
```

**Sources:** [.github/workflows/inactive.yml:1-41]()

## Issue Lifecycle Management

The automated issue lifecycle management system uses the `actions/stale@v9` GitHub Action to identify and process inactive issues according to defined timelines and rules.

### Stale Issue Detection

The system monitors issue activity and applies the following timeline:

| Phase | Duration | Action |
|-------|----------|--------|
| Active | 0-30 days | No automation |
| Stale | 30-37 days | Marked with `inactive` label |
| Closed | 37+ days | Automatically closed |

The stale detection process operates with these parameters:
- **Detection Threshold**: Issues inactive for 30 days (`days-before-issue-stale: 30`)
- **Grace Period**: 7 additional days before closure (`days-before-issue-close: 7`)
- **Batch Processing**: Processes up to 128 items per run (`operations-per-run: 128`)

### Exemption Rules

Certain issue types are exempt from automatic stale marking:
- Issues labeled `enhancement`
- Issues labeled `discussion`

These exemptions ensure that long-term planning discussions and feature requests are not automatically closed due to reduced activity.

### Automated Messaging

When an issue is marked as stale, the system posts this message:

```
This issue has been automatically marked as inactive 
due to lack of recent activity. 
Should you believe it remains unresolved and warrants attention, 
kindly leave a comment on this thread.
```

**Sources:** [.github/workflows/inactive.yml:14-27]()

## Thread Locking System

The thread locking automation uses the `dessant/lock-threads@v5` action to lock closed issues and pull requests after a cooling-off period, preventing unnecessary reopening of resolved discussions.

```mermaid
flowchart LR
    CLOSED_ISSUE["Closed Issue"] --> WAIT_ISSUE["Wait 30 Days<br/>issue-inactive-days"]
    CLOSED_PR["Closed Pull Request"] --> WAIT_PR["Wait 30 Days<br/>pr-inactive-days"]
    
    WAIT_ISSUE --> LOCK_ISSUE["Lock Thread"]
    WAIT_PR --> LOCK_PR["Lock Thread"]
    
    LOCK_ISSUE --> COMMENT_ISSUE["Post Lock Message<br/>for Issues"]
    LOCK_PR --> COMMENT_PR["Post Lock Message<br/>for PRs"]
    
    COMMENT_ISSUE --> REDIRECT_ISSUE["'Please open a new issue<br/>for related bugs'"]
    COMMENT_PR --> REDIRECT_PR["'Please open a new issue<br/>for related bugs'"]
```

### Locking Timeline

Both issues and pull requests follow the same locking timeline:
- **Lock Delay**: 30 days after closure
- **Automatic Comments**: Guidance messages posted upon locking

### Lock Messages

**For Issues:**
```
This issue has been automatically locked since there
has not been any recent activity after it was closed.
Please open a new issue for related bugs.
```

**For Pull Requests:**
```
This pull request has been automatically locked since there
has not been any recent activity after it was closed.
Please open a new issue for related bugs.
```

**Sources:** [.github/workflows/inactive.yml:28-40]()

## Workflow Configuration

The automation system is configured through the `inactive.yml` GitHub Actions workflow file with specific permissions and scheduling parameters.

### Permissions

The workflow requires these GitHub API permissions:
- `actions: write` - Modify workflow runs
- `issues: write` - Update issue status and comments
- `pull-requests: write` - Update PR status and comments

### Scheduling

The automation runs daily at 8:00 AM UTC using the cron expression `0 8 * * *`. This timing ensures:
- Regular maintenance without overwhelming the repository
- Processing during low-activity hours for most global contributors
- Consistent daily cleanup cycles

### Pull Request Handling

Pull requests receive different treatment than issues:
- **Stale Marking**: Disabled (`days-before-pr-stale: -1`)
- **Auto-Closure**: Disabled (`days-before-pr-close: -1`)
- **Locking Only**: PRs are only subject to thread locking after closure

This differentiated handling recognizes that pull requests typically have different lifecycle patterns than issues and may require manual review for closure decisions.

**Sources:** [.github/workflows/inactive.yml:2-27]()

## Integration Points

The community management automation integrates with several GitHub features:

| Integration | Purpose | Implementation |
|-------------|---------|----------------|
| GitHub Labels | Issue categorization and exemption | `stale-issue-label`, `exempt-issue-labels` |
| GitHub Issues API | Issue state management | `actions/stale@v9` |
| GitHub Comments API | User communication | Automated messaging system |
| GitHub Permissions | Secure API access | Repository token authentication |

The system uses the repository's `GITHUB_TOKEN` for authentication, ensuring secure access to GitHub APIs while maintaining the principle of least privilege.

**Sources:** [.github/workflows/inactive.yml:8-11,27,40]()