<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/qwenlm.github.io · page 5 Deployment and Integration · fetched 2026-11-18 -->

# Deployment and Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [content/about/index.md](content/about/index.md)
- [content/blog/qwen1.5/index.md](content/blog/qwen1.5/index.md)
- [content/blog/qwen1.5/index.zh.md](content/blog/qwen1.5/index.zh.md)
- [content/blog/qwen3-coder/cases/demo1.json](content/blog/qwen3-coder/cases/demo1.json)
- [content/blog/qwen3-coder/cases/demo2.json](content/blog/qwen3-coder/cases/demo2.json)
- [content/blog/qwen3-coder/cases/demo3.json](content/blog/qwen3-coder/cases/demo3.json)
- [content/blog/qwen3-coder/cases/demo4.json](content/blog/qwen3-coder/cases/demo4.json)
- [content/blog/qwen3-coder/cases/demo5.json](content/blog/qwen3-coder/cases/demo5.json)
- [content/blog/qwen3-coder/cases/demo6.json](content/blog/qwen3-coder/cases/demo6.json)
- [content/blog/qwen3-coder/cases/demo7.json](content/blog/qwen3-coder/cases/demo7.json)
- [content/blog/qwen3-coder/index.md](content/blog/qwen3-coder/index.md)
- [content/blog/qwen3-coder/index.zh.md](content/blog/qwen3-coder/index.zh.md)
- [content/resources/index.md](content/resources/index.md)
- [static/favicon.png](static/favicon.png)
- [static/favicon/android-chrome-192x192.png](static/favicon/android-chrome-192x192.png)
- [static/favicon/android-chrome-512x512.png](static/favicon/android-chrome-512x512.png)
- [static/favicon/apple-touch-icon.png](static/favicon/apple-touch-icon.png)
- [static/favicon/favicon-16x16.png](static/favicon/favicon-16x16.png)
- [static/favicon/favicon-32x32.png](static/favicon/favicon-32x32.png)
- [static/favicon/favicon.ico](static/favicon/favicon.ico)

</details>



This document covers the deployment infrastructure and integration pathways for the Qwen model family. It details the available distribution platforms, API access methods, deployment frameworks, and developer tools that enable integration of Qwen models into applications and workflows. 

For information about the core model architectures and training methodologies, see [Technical Architecture](#4). For details about specific model variants and their capabilities, see [Core Model Families](#2) and [Specialized Model Variants](#3).

## Platform Distribution

The Qwen model ecosystem provides multiple distribution channels to ensure broad accessibility across different developer communities and geographic regions.

### Distribution Architecture

```mermaid
graph TB
    subgraph "Source Repositories"
        GH["GitHub<br/>QwenLM Organization"]
        MS["ModelScope<br/>qwen Organization"] 
        HF["Hugging Face<br/>Qwen Organization"]
    end
    
    subgraph "Model Access Patterns"
        Direct["Direct Download<br/>git clone, wget"]
        Transform["transformers.AutoModelForCausalLM<br/>from_pretrained()"]
        MSScope["modelscope.AutoModelForCausalLM<br/>from_pretrained()"]
    end
    
    subgraph "Quantized Variants"
        GPTQ["GPTQ Models<br/>Int4/Int8"]
        AWQ["AWQ Models<br/>AutoAWQ Compatible"]
        GGUF["GGUF Models<br/>llama.cpp Compatible"]
    end
    
    GH --> Direct
    HF --> Transform
    MS --> MSScope
    
    HF --> GPTQ
    HF --> AWQ
    HF --> GGUF
    
    Transform --> LoadModel["model = AutoModelForCausalLM<br/>.from_pretrained()"]
    GPTQ --> LoadQuant["Quantized Loading<br/>device_map='auto'"]
    AWQ --> LoadQuant
```

The primary distribution platforms each serve specific developer communities:

- **GitHub** (`QwenLM` organization): Source code, documentation, and issue tracking
- **Hugging Face** (`Qwen` organization): Model weights with native `transformers` integration  
- **ModelScope** (`qwen` organization): Primary platform for users in mainland China

Since Qwen1.5, models integrate natively with Hugging Face `transformers>=4.37.0`, eliminating the need for `trust_remote_code=True` parameter.

**Sources:** [content/blog/qwen1.5/index.md:51-56](), [content/resources/index.md:18-22]()

### Model Loading Patterns

```mermaid
graph LR
    subgraph "Loading Methods"
        STD["Standard Loading<br/>transformers.AutoModelForCausalLM"]
        QUANT["Quantized Loading<br/>GPTQ/AWQ variants"]
        LOCAL["Local Loading<br/>GGUF with llama.cpp"]
    end
    
    subgraph "Configuration Options"
        DEVICE["device_map='auto'"]
        TORCH["torch_dtype=torch.float16"]
        TRUST["trust_remote_code=False<br/>(Qwen1.5+)"]
    end
    
    subgraph "Model Identifiers"
        Q25["Qwen/Qwen2.5-7B-Instruct"]
        Q15["Qwen/Qwen1.5-72B-Chat"]
        Q3C["qwen3-coder-plus"]
    end
    
    STD --> DEVICE
    STD --> TORCH
    STD --> TRUST
    QUANT --> DEVICE
    LOCAL --> GGUF["qwen1.5-7b-chat-q2_k.gguf"]
```

**Sources:** [content/blog/qwen1.5/index.md:658-666](), [content/resources/index.md:27-42]()

## API Access and Services

### Cloud API Architecture

```mermaid
graph TB
    subgraph "API Providers"
        DS["DashScope<br/>dashscope.aliyuncs.com"]
        DSINTL["DashScope International<br/>dashscope-intl.aliyuncs.com"]
        TOGETHER["Together AI<br/>api.together.ai"]
    end
    
    subgraph "API Protocols"
        OPENAI["OpenAI Compatible<br/>/v1/chat/completions"]
        NATIVE["Native SDK<br/>dashscope.Generation"]
        STREAM["Streaming Support<br/>Server-Sent Events"]
    end
    
    subgraph "Model Endpoints"
        Q3CODER["qwen3-coder-plus"]
        Q25MODELS["qwen2.5-* series"]
        Q15MODELS["qwen1.5-* series"]
    end
    
    DS --> OPENAI
    DSINTL --> OPENAI
    TOGETHER --> OPENAI
    
    DS --> NATIVE
    
    OPENAI --> Q3CODER
    OPENAI --> Q25MODELS
    NATIVE --> Q25MODELS
```

The primary API access methods include:

**DashScope (Alibaba Cloud):**
- Endpoint: `https://dashscope.aliyuncs.com/compatible-mode/v1`
- International: `https://dashscope-intl.aliyuncs.com/compatible-mode/v1`
- Authentication: API key via `DASHSCOPE_API_KEY`
- OpenAI-compatible chat completions endpoint

**Together AI:**
- Endpoint: `https://api.together.ai/`
- Global accessibility with OpenAI-compatible interface
- Supports Qwen1.5-72B-Chat and other variants

**Sources:** [content/blog/qwen1.5/index.md:53-56](), [content/blog/qwen3-coder/index.md:169-197]()

### Self-Hosted API Deployment

```mermaid
graph LR
    subgraph "Inference Frameworks"
        VLLM["vLLM<br/>>=0.3.0"]
        SGLANG["SGLang<br/>>=0.1.11"] 
        LLMCPP["llama.cpp<br/>GGUF Support"]
    end
    
    subgraph "API Servers"
        VLLMAPI["vllm.entrypoints.openai<br/>.api_server"]
        SGLAPI["sglang.launch_server"]
        LLAMAAPI["llama-server"]
    end
    
    subgraph "Client Interfaces"
        CURL["curl HTTP client"]
        OPENAISDK["OpenAI SDK"]
        REQUESTS["requests library"]
    end
    
    VLLM --> VLLMAPI
    SGLANG --> SGLAPI
    LLMCPP --> LLAMAAPI
    
    VLLMAPI --> CURL
    VLLMAPI --> OPENAISDK
    SGLAPI --> REQUESTS
```

**vLLM Deployment Example:**
```bash
python -m vllm.entrypoints.openai.api_server --model Qwen/Qwen1.5-7B-Chat
```

This creates an OpenAI-compatible server at `http://localhost:8000/v1/chat/completions`.

**Sources:** [content/blog/qwen1.5/index.md:707-723]()

## Local Deployment Solutions

### Lightweight Deployment Options

```mermaid
graph TB
    subgraph "Local Runtime Platforms"
        OLLAMA["Ollama<br/>ollama.ai"]
        LMSTUDIO["LM Studio<br/>lmstudio.ai"]
        LLAMAFILE["llamafile<br/>Mozilla Single Binary"]
    end
    
    subgraph "Model Formats"
        GGUFMODELS["GGUF Quantized<br/>q2_k, q4_0, q8_0"]
        SAFETENSORS["SafeTensors<br/>Hugging Face Native"]
    end
    
    subgraph "Usage Commands"
        OLLAMARUN["ollama run qwen"]
        LLAMACPP["./main -m model.gguf"]
        WEBUI["text-generation-webui"]
    end
    
    OLLAMA --> GGUFMODELS
    LMSTUDIO --> GGUFMODELS
    LLAMAFILE --> GGUFMODELS
    
    OLLAMA --> OLLAMARUN
    LLAMACPP --> GGUFMODELS
    WEBUI --> SAFETENSORS
```

**Ollama Integration:**
Models are available through simple commands:
```bash
ollama run qwen
```

**llama.cpp Integration:**
```bash
./main -m qwen1.5-7b-chat-q2_k.gguf -n 512 --color -i -cml -f prompts/chat-with-qwen.txt
```

**Sources:** [content/blog/qwen1.5/index.md:725-739]()

## Developer Tools and CLI Interfaces

### Qwen Code CLI Architecture

```mermaid
graph TB
    subgraph "Qwen Code Components"
        CLI["@qwen-code/qwen-code<br/>npm package"]
        PARSER["Enhanced Parser<br/>Qwen-specific"]
        TOOLS["Tool Support<br/>Function Calling"]
    end
    
    subgraph "Configuration"
        ENVFILE[".env Configuration"]
        APIKEY["OPENAI_API_KEY"]
        BASEURL["OPENAI_BASE_URL"] 
        MODEL["OPENAI_MODEL"]
    end
    
    subgraph "Backend Integration"
        DASHSCOPE["DashScope API<br/>qwen3-coder-plus"]
        OPENAICOMPAT["OpenAI Compatible<br/>Endpoint"]
    end
    
    CLI --> PARSER
    CLI --> TOOLS
    ENVFILE --> APIKEY
    ENVFILE --> BASEURL  
    ENVFILE --> MODEL
    
    CLI --> DASHSCOPE
    DASHSCOPE --> OPENAICOMPAT
```

**Installation and Configuration:**
```bash
npm i -g @qwen-code/qwen-code
export OPENAI_API_KEY="your_api_key_here"
export OPENAI_BASE_URL="https://dashscope.aliyuncs.com/compatible-mode/v1"
export OPENAI_MODEL="qwen3-coder-plus"
```

**Sources:** [content/blog/qwen3-coder/index.md:84-109]()

### IDE and Editor Integrations

```mermaid
graph LR
    subgraph "Editor Extensions"
        CLAUDECODE["Claude Code<br/>@anthropic-ai/claude-code"]
        CLINE["Cline<br/>VS Code Extension"]
        CUSTOM["Custom Extensions<br/>OpenAI SDK Compatible"]
    end
    
    subgraph "Routing Solutions"
        CCRROUTER["claude-code-router<br/>@musistudio/claude-code-router"]
        CCRCONFIG["claude-code-config<br/>@dashscope-js/claude-code-config"]
        PROXY["DashScope Proxy<br/>claude-code-proxy endpoint"]
    end
    
    subgraph "Configuration Files"
        ROUTERCONFIG["~/.claude-code-router/<br/>config.json"]
        PLUGINS["~/.claude-code-router/<br/>plugins/"]
        VSCODE["VS Code settings.json"]
    end
    
    CLAUDECODE --> CCRROUTER
    CLAUDECODE --> PROXY
    CLINE --> VSCODE
    
    CCRROUTER --> ROUTERCONFIG
    CCRROUTER --> PLUGINS
    CCRCONFIG --> ROUTERCONFIG
```

**Claude Code Integration:**
Two integration approaches are supported:

1. **Direct Proxy:** 
```bash
export ANTHROPIC_BASE_URL=https://dashscope.aliyuncs.com/api/v2/apps/claude-code-proxy
export ANTHROPIC_AUTH_TOKEN=your-dashscope-apikey
```

2. **Router Configuration:**
```bash
npm install -g @musistudio/claude-code-router @dashscope-js/claude-code-config
ccr-dashscope
ccr code
```

**Cline VS Code Configuration:**
- API Provider: "OpenAI Compatible"  
- Base URL: `https://dashscope.aliyuncs.com/compatible-mode/v1`
- Model: `qwen3-coder-plus`

**Sources:** [content/blog/qwen3-coder/index.md:111-156]()

## Training and Fine-tuning Integration

### Fine-tuning Framework Support

```mermaid
graph TB
    subgraph "Training Frameworks"
        LLAMAFACTORY["LLaMA-Factory<br/>hiyouga/LLaMA-Factory"]
        AXOLOTL["Axolotl<br/>OpenAccess-AI-Collective/axolotl"]
        HFTRAINER["Hugging Face Trainer<br/>transformers.Trainer"]
        PEFT["PEFT Integration<br/>Parameter Efficient Fine-tuning"]
    end
    
    subgraph "Training Types"
        SFT["Supervised Fine-tuning<br/>Instruction Following"]
        DPO["Direct Preference Optimization<br/>Human Alignment"] 
        PPO["Proximal Policy Optimization<br/>RLHF Pipeline"]
        LORA["LoRA Adaptation<br/>Low-Rank Adaptation"]
    end
    
    subgraph "Model Support"
        Q15SUPPORT["Qwen1.5 Native Support"]
        Q25SUPPORT["Qwen2.5 Integration"]
        AUTODETECT["Auto Model Detection"]
    end
    
    LLAMAFACTORY --> SFT
    LLAMAFACTORY --> DPO
    AXOLOTL --> SFT
    AXOLOTL --> PPO
    HFTRAINER --> LORA
    PEFT --> LORA
    
    LLAMAFACTORY --> Q15SUPPORT
    AXOLOTL --> Q15SUPPORT
    HFTRAINER --> AUTODETECT
```

The Qwen models integrate with established fine-tuning frameworks:

- **LLaMA-Factory:** Native Qwen1.5 support with GUI and CLI interfaces
- **Axolotl:** Configuration-driven training with YAML configs
- **Hugging Face Trainer:** Direct integration via `transformers` library
- **PEFT:** Parameter-efficient fine-tuning with LoRA and other methods

**Sources:** [content/blog/qwen1.5/index.md:741-742]()

## Application Integration Patterns

### RAG and Agent Frameworks

```mermaid
graph TB
    subgraph "Application Frameworks"
        LLAMAINDEX["LlamaIndex<br/>llamaindex.ai"]
        LANGCHAIN["LangChain<br/>langchain.com"]
        CREWAI["CrewAI<br/>crewai.io"]
    end
    
    subgraph "Integration Methods"
        OPENAIAPI["OpenAI-Compatible API<br/>Drop-in Replacement"]
        LOCALMODEL["Local Model Loading<br/>transformers Integration"]
        CUSTOMWRAPPER["Custom Wrapper<br/>Model-specific Logic"]
    end
    
    subgraph "Use Cases"
        RAG["Retrieval Augmented Generation<br/>Knowledge Integration"]
        AGENTS["Multi-Agent Systems<br/>Tool Integration"]
        CHAT["Conversational AI<br/>Memory Management"]
    end
    
    LLAMAINDEX --> OPENAIAPI
    LANGCHAIN --> OPENAIAPI
    CREWAI --> OPENAIAPI
    
    LLAMAINDEX --> LOCALMODEL
    LANGCHAIN --> LOCALMODEL
    
    OPENAIAPI --> RAG
    OPENAIAPI --> AGENTS
    LOCALMODEL --> CHAT
```

### Model Integration Code Patterns

The standard integration pattern uses the `transformers` library with chat templates:

```python
from transformers import AutoModelForCausalLM, AutoTokenizer

model = AutoModelForCausalLM.from_pretrained(
    "Qwen/Qwen2.5-7B-Instruct", 
    device_map="auto"
)
tokenizer = AutoTokenizer.from_pretrained("Qwen/Qwen2.5-7B-Instruct")

messages = [{"role": "user", "content": "Your prompt here"}]
text = tokenizer.apply_chat_template(
    messages, 
    tokenize=False, 
    add_generation_prompt=True
)
```

For quantized models, the loading pattern remains identical:
```python
model = AutoModelForCausalLM.from_pretrained(
    "Qwen/Qwen1.5-14B-Chat-AWQ",
    device_map="auto"  # No trust_remote_code needed for Qwen1.5+
)
```

**Sources:** [content/blog/qwen1.5/index.md:670-701](), [content/resources/index.md:27-42](), [content/blog/qwen1.5/index.md:743-744]()

---

