<!-- source: DeepWiki mcp.deepwiki.com · repo zai-org/ChatGLM-6B · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_en.md](README_en.md)
- [UPDATE.md](UPDATE.md)
- [resources/english-q4-new.png](resources/english-q4-new.png)
- [resources/english-q4-old.png](resources/english-q4-old.png)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the ChatGLM-6B system, an open-source bilingual conversational language model with 6.2 billion parameters. ChatGLM-6B enables natural language conversations in both Chinese and English through multiple deployment interfaces and supports efficient customization through parameter-efficient fine-tuning.

The system encompasses model loading and deployment, user interfaces, fine-tuning capabilities, and integration with the broader ChatGLM ecosystem. For detailed information about specific fine-tuning procedures, see [P-Tuning v2 Fine-tuning](#4). For community projects and third-party integrations, see [Ecosystem and Community](#5).

## Core Model Architecture

ChatGLM-6B is built on the General Language Model (GLM) architecture and offers multiple model variants optimized for different use cases and hardware constraints.

### Model Variants and Quantization Levels

```mermaid
graph TB
    subgraph "Base Models"
        BASE["THUDM/chatglm-6b<br/>6.2B parameters<br/>FP16: 13GB VRAM"]
        CHATGLM2["THUDM/chatglm2-6b<br/>Enhanced performance<br/>32K context length"]
        VISUAL["THUDM/visualglm-6b<br/>Multimodal capabilities<br/>Image understanding"]
    end
    
    subgraph "Quantized Variants"
        INT8["THUDM/chatglm-6b-int8<br/>8-bit quantization<br/>8GB VRAM"]
        INT4["THUDM/chatglm-6b-int4<br/>4-bit quantization<br/>6GB VRAM"]
    end
    
    subgraph "Specialized Models"
        CODEGEEX["CodeGeeX2<br/>Code generation<br/>600B code tokens"]
        WEBGLM["WebGLM<br/>Web-enhanced QA<br/>Accurate citations"]
    end
    
    BASE --> INT8
    BASE --> INT4
    CHATGLM2 --> CODEGEEX
    BASE --> VISUAL
    BASE --> WEBGLM
```

**Sources:** [README.md:34-70](), [README_en.md:36-68](), [UPDATE.md:2-6]()

## System Components and Code Architecture

The ChatGLM-6B system consists of core model components, multiple user interfaces, and deployment utilities that work together to provide flexible access to the conversational AI capabilities.

```mermaid
graph TD
    subgraph "Model Loading Core"
        TOKENIZER["AutoTokenizer.from_pretrained()"]
        MODEL_LOAD["AutoModel.from_pretrained()"]
        QUANTIZE["model.quantize()"]
        EVAL_MODE["model.eval()"]
    end
    
    subgraph "Conversation Interface"
        CHAT["model.chat()"]
        STREAM_CHAT["model.stream_chat()"]
        HISTORY["history=[]"]
    end
    
    subgraph "Interface Implementations"
        CLI_DEMO["cli_demo.py<br/>Interactive terminal"]
        WEB_GRADIO["web_demo.py<br/>Gradio interface"]
        WEB_STREAMLIT["web_demo2.py<br/>Streamlit interface"]
        API_SERVICE["api.py<br/>FastAPI endpoint"]
        VISION_CLI["cli_demo_vision.py<br/>VisualGLM interface"]
        VISION_WEB["web_demo_vision.py<br/>Multimodal web"]
    end
    
    subgraph "Deployment Utilities"
        MULTI_GPU["utils.load_model_on_gpus()"]
        DEVICE_MAP["device_map parameter"]
        NUM_GPUS["num_gpus parameter"]
    end
    
    TOKENIZER --> CHAT
    MODEL_LOAD --> QUANTIZE
    QUANTIZE --> EVAL_MODE
    EVAL_MODE --> CHAT
    EVAL_MODE --> STREAM_CHAT
    
    CHAT --> CLI_DEMO
    STREAM_CHAT --> WEB_GRADIO
    STREAM_CHAT --> WEB_STREAMLIT
    CHAT --> API_SERVICE
    
    MULTI_GPU --> MODEL_LOAD
    DEVICE_MAP --> MULTI_GPU
    NUM_GPUS --> MULTI_GPU
    
    HISTORY --> CHAT
    HISTORY --> STREAM_CHAT
```

**Sources:** [README.md:139-161](), [cli_demo.py](), [web_demo.py](), [api.py](), [utils.py:290-296]()

## Interface and Deployment Options

ChatGLM-6B provides multiple interfaces to accommodate different user preferences and integration requirements, from interactive terminals to web applications and programmatic APIs.

### Hardware Requirements and Deployment Strategies

| **Quantization Level** | **GPU Memory** | **CPU Memory** | **Use Case** |
|------------------------|----------------|----------------|--------------|
| FP16 (no quantization) | 13 GB | 32 GB | Maximum performance |
| INT8 | 8 GB | - | Balanced performance/memory |
| INT4 | 6 GB | 5.2 GB | Resource-constrained deployment |

```mermaid
graph LR
    subgraph "Input Methods"
        TEXT_INPUT["Text prompts"]
        IMAGE_INPUT["Images (VisualGLM)"]
        PARAMS["Generation parameters<br/>max_length, top_p, temperature"]
    end
    
    subgraph "Interface Entry Points"
        CLI["python cli_demo.py"]
        WEB_GRAD["python web_demo.py"]
        WEB_STREAM["python web_demo2.py"]
        API_SERV["python api.py"]
        VISION_CLI["python cli_demo_vision.py"]
        VISION_WEB["python web_demo_vision.py"]
    end
    
    subgraph "Deployment Backends"
        SINGLE_GPU[".half().cuda()"]
        MULTI_GPU["load_model_on_gpus()"]
        CPU_DEPLOY[".float()"]
        MPS_BACKEND[".to('mps')"]
    end
    
    TEXT_INPUT --> CLI
    TEXT_INPUT --> WEB_GRAD
    TEXT_INPUT --> API_SERV
    IMAGE_INPUT --> VISION_CLI
    IMAGE_INPUT --> VISION_WEB
    PARAMS --> WEB_GRAD
    PARAMS --> API_SERV
    
    CLI --> SINGLE_GPU
    WEB_GRAD --> SINGLE_GPU
    API_SERV --> MULTI_GPU
    CLI --> CPU_DEPLOY
    WEB_GRAD --> MPS_BACKEND
```

**Sources:** [README.md:185-298](), [README_en.md:177-297](), [cli_demo.py:212-218](), [web_demo.py:198-204](), [api.py:221-239]()

## Core Conversation Flow

The conversation system implements a stateful dialogue mechanism that maintains conversation history and supports both synchronous and streaming response generation.

```mermaid
sequenceDiagram
    participant User as "User Input"
    participant Interface as "Interface Layer<br/>(CLI/Web/API)"
    participant Tokenizer as "AutoTokenizer"
    participant Model as "ChatGLM Model"
    participant History as "Conversation History"
    
    User->>Interface: Input message + parameters
    Interface->>Tokenizer: Tokenize input
    Interface->>Model: model.chat(tokenizer, prompt, history)
    Model->>Model: Generate response
    Model->>History: Update conversation state
    Model->>Interface: Return (response, updated_history)
    Interface->>User: Display/return response
    
    Note over Model: Alternative: model.stream_chat() for real-time output
```

**Sources:** [README.md:141-161](), [cli_demo.py](), [web_demo.py](), [api.py]()

## Fine-tuning and Customization

ChatGLM-6B supports parameter-efficient fine-tuning through P-Tuning v2, enabling customization for specific domains and use cases with minimal computational requirements.

### P-Tuning v2 Architecture

```mermaid
graph TB
    subgraph "Fine-tuning System"
        PTUNING_DIR["ptuning/ directory"]
        MAIN_TRAIN["ptuning/main.py"]
        TRAINER["trainer.py"]
        ARGUMENTS["arguments.py"]
        TRAIN_SCRIPT["train.sh"]
        DS_SCRIPT["ds_train_finetune.sh"]
    end
    
    subgraph "Training Configuration"
        TRAIN_ARGS["TrainingArguments"]
        MODEL_ARGS["ModelArguments"]
        DATA_ARGS["DataArguments"]
        DEEPSPEED_CONFIG["deepspeed.json"]
    end
    
    subgraph "Training Process"
        PREFIX_ENCODER["PrefixEncoder weights"]
        SEQ2SEQ_TRAINER["Seq2SeqTrainer"]
        CHECKPOINTS["checkpoint-{step}/"]
        PYTORCH_MODEL["pytorch_model.bin"]
    end
    
    MAIN_TRAIN --> TRAINER
    ARGUMENTS --> TRAIN_ARGS
    ARGUMENTS --> MODEL_ARGS
    ARGUMENTS --> DATA_ARGS
    TRAIN_SCRIPT --> MAIN_TRAIN
    DS_SCRIPT --> DEEPSPEED_CONFIG
    
    TRAINER --> SEQ2SEQ_TRAINER
    SEQ2SEQ_TRAINER --> PREFIX_ENCODER
    PREFIX_ENCODER --> CHECKPOINTS
    CHECKPOINTS --> PYTORCH_MODEL
```

**Sources:** [README.md:298-299](), [ptuning/README.md](), [ptuning/main.py](), [ptuning/trainer.py](), [ptuning/arguments.py]()

## Ecosystem Integration

ChatGLM-6B integrates with a broader ecosystem of tools, frameworks, and community projects that extend its capabilities and provide specialized implementations.

```mermaid
graph TD
    subgraph "Core ChatGLM-6B"
        CORE["ChatGLM-6B Base"]
        UTILS["utils.py utilities"]
        DEMOS["Demo implementations"]
    end
    
    subgraph "Acceleration Projects"
        LYRA["lyraChatGLM<br/>9000+ tokens/s"]
        MNN["ChatGLM-MNN<br/>C++ implementation"]
        JITTOR["JittorLLMs<br/>3GB VRAM support"]
    end
    
    subgraph "Application Frameworks"
        LANGCHAIN["langchain-ChatGLM<br/>Knowledge base QA"]
        WENDA["闻达 (Wenda)<br/>ChatPDF functionality"]
        ACADEMIC["chatgpt_academic<br/>Academic toolbox"]
    end
    
    subgraph "Community Resources"
        PROJECT_MD["PROJECT.md<br/>Third-party projects"]
        WECHAT_MD["resources/WECHAT.md<br/>Community channels"]
        BADCASE["improve/ directory<br/>Model feedback"]
    end
    
    CORE --> LYRA
    CORE --> MNN
    CORE --> JITTOR
    CORE --> LANGCHAIN
    CORE --> WENDA
    CORE --> ACADEMIC
    
    PROJECT_MD --> LYRA
    PROJECT_MD --> LANGCHAIN
    WECHAT_MD --> CORE
    BADCASE --> CORE
```

**Sources:** [README.md:100-121](), [README_en.md:97-117](), [PROJECT.md](), [resources/WECHAT.md](), [improve/]()

---

