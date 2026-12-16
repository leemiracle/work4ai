<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/InternLM · page 3 Usage and Interfaces · fetched 2026-11-19 -->

# Usage and Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh-CN.md](README_zh-CN.md)
- [chat/README.md](chat/README.md)
- [chat/README_zh-CN.md](chat/README_zh-CN.md)
- [chat/chat_format.md](chat/chat_format.md)
- [chat/chat_format_zh-CN.md](chat/chat_format_zh-CN.md)
- [chat/web_demo.py](chat/web_demo.py)
- [model_cards/internlm2.5_7b.md](model_cards/internlm2.5_7b.md)
- [model_cards/internlm2_1.8b.md](model_cards/internlm2_1.8b.md)

</details>



This page describes the various ways to interact with and use InternLM models. It covers the different interfaces, usage modes, and integration methods available for working with the InternLM model family. For information about specific models and their capabilities, see [Models](#2).

## Overview of Usage Interfaces

InternLM models can be accessed through multiple interfaces, each designed for different use cases and deployment scenarios. The following diagram illustrates the primary interfaces and how they relate to the underlying models:

```mermaid
flowchart TD
    User([User])
    
    subgraph "Direct API Interfaces"
        HF["Hugging Face Transformers"]
        LD["LMDeploy"]
        VL["vLLM"]
        SG["SGLang"]
        OL["Ollama"]
    end
    
    subgraph "Application Interfaces"
        WD["Web Demo (Streamlit)"]
        AOE["OpenAOE Group Chat"]
        AS["Agent Systems"]
        PAL["PAL Inference"]
    end
    
    subgraph "Models"
        InternLM3["InternLM3 Models"]
        InternLM2_5["InternLM2.5 Models"]
        InternLM2["InternLM2 Models"]
    end
    
    User --> HF
    User --> LD
    User --> VL
    User --> SG
    User --> OL
    User --> WD
    User --> AOE
    User --> AS
    User --> PAL
    
    HF --> InternLM3
    HF --> InternLM2_5
    HF --> InternLM2
    
    LD --> InternLM3
    LD --> InternLM2_5
    LD --> InternLM2
    
    VL --> InternLM3
    VL --> InternLM2_5
    VL --> InternLM2
    
    SG --> InternLM3
    SG --> InternLM2_5
    SG --> InternLM2
    
    OL --> InternLM3
    OL --> InternLM2_5
    OL --> InternLM2
    
    WD --> HF
    AOE --> HF
    AS --> HF
    PAL --> HF
```

Sources: [README.md:22-29](), [README.md:179-256]()

## Usage Modes

InternLM models support two main interaction modes: Conversation Mode (standard chat) and Thinking Mode (deep reasoning). Each mode is optimized for different types of tasks.

```mermaid
flowchart TD
    User([User])
    
    subgraph "Model Interaction Modes"
        subgraph "Normal Response Mode"
            NR_Input["User Query"]
            NR_Process["Standard Processing"]
            NR_Output["Fluent Conversational Response"]
        end
        
        subgraph "Deep Thinking Mode"
            DT_Input["Complex Problem"]
            DT_Process["Deep Understanding<br/>Multi-angle Analysis<br/>Systematic Thinking<br/>Rigorous Proof<br/>Verification"]
            DT_Output["Detailed Chain-of-Thought Solution"]
        end
    end
    
    User --> NR_Input
    User --> DT_Input
    
    NR_Input --> NR_Process --> NR_Output --> User
    DT_Input --> DT_Process --> DT_Output --> User
```

Sources: [README.md:42-47](), [README.md:366-387]()

### Normal Response Mode

The normal response mode is designed for fluid user interactions and typical conversational exchanges. This is the default mode for chat models.

### Deep Thinking Mode

The deep thinking mode is specialized for complex reasoning tasks, particularly mathematical problems and step-by-step deduction. It follows a structured approach to problem-solving, including deep understanding, multi-angle analysis, systematic thinking, rigorous proof, and verification.

Sources: [README.md:367-420]()

## Interface Options

### Transformers Interface

The Hugging Face Transformers library is the primary interface for accessing InternLM models in Python applications.

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Tokenizer as "AutoTokenizer"
    participant Model as "AutoModelForCausalLM"
    participant GPU as "GPU Resources"
    
    User->>Tokenizer: Initialize (model_dir, trust_remote_code=True)
    User->>Model: Initialize (model_dir, trust_remote_code=True, torch_dtype=torch.float16)
    Note over Model,GPU: Optional: Load in 4-bit/8-bit to save memory
    User->>User: Prepare messages array with system prompt and user input
    User->>Tokenizer: apply_chat_template(messages, tokenize=True, add_generation_prompt=True)
    Tokenizer->>User: tokenized_chat
    User->>Model: generate(tokenized_chat, max_new_tokens=1024, temperature=1, etc.)
    Model->>User: generated_ids
    User->>Tokenizer: batch_decode(generated_ids)
    Tokenizer->>User: decoded response text
```

Example Usage:
```python
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM

model_dir = "internlm/internlm3-8b-instruct"
tokenizer = AutoTokenizer.from_pretrained(model_dir, trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained(model_dir, trust_remote_code=True, torch_dtype=torch.float16)
model = model.eval()

messages = [
    {"role": "system", "content": "You are an AI assistant whose name is InternLM (书生·浦语)."},
    {"role": "user", "content": "Please tell me five scenic spots in Shanghai"},
]
tokenized_chat = tokenizer.apply_chat_template(messages, tokenize=True, add_generation_prompt=True, return_tensors="pt")
generated_ids = model.generate(tokenized_chat, max_new_tokens=1024, temperature=1, repetition_penalty=1.005, top_k=40, top_p=0.8)
generated_ids = [output_ids[len(input_ids):] for input_ids, output_ids in zip(tokenized_chat, generated_ids)]
response = tokenizer.batch_decode(generated_ids)[0]
```

Sources: [README.md:183-216](), [chat/README.md:11-38]()

### Web Demo

InternLM provides a Streamlit-based web interface for interactive conversation with the models. This interface supports switching between normal response and deep thinking modes.

```mermaid
flowchart TD
    User([User])
    
    subgraph "Web Demo Components"
        Streamlit["Streamlit UI"]
        ModelCache["Cached Model (st.cache_resource)"]
        ModelConfig["Generation Config"]
        MessageHistory["Session State (st.session_state)"]
        RenderLogic["Response Rendering"]
    end
    
    subgraph "Core Functionality"
        LoadModel["load_model()"]
        GenerateInteractive["generate_interactive()"]
        CombineHistory["combine_history()"]
    end
    
    User -->|"Input query"| Streamlit
    User -->|"Switch mode"| ModelConfig
    User -->|"Adjust parameters"| ModelConfig
    
    Streamlit --> LoadModel
    LoadModel --> ModelCache
    
    Streamlit --> MessageHistory
    Streamlit --> CombineHistory
    CombineHistory --> GenerateInteractive
    MessageHistory --> CombineHistory
    ModelConfig --> GenerateInteractive
    ModelCache --> GenerateInteractive
    
    GenerateInteractive --> RenderLogic
    RenderLogic --> Streamlit
    Streamlit -->|"Display response"| User
```

To run the web demo:
```bash
pip install streamlit
pip install transformers>=4.48
streamlit run ./chat/web_demo.py
```

The web demo allows users to:
- Toggle between normal response and deep thinking modes
- Compare responses from both modes side by side
- Adjust generation parameters (max length, temperature, top-p)
- View chat history

Sources: [chat/web_demo.py:1-438](), [chat/README.md:72-84]()

### LMDeploy for Inference

LMDeploy is a toolkit for efficient deployment and serving of LLM models, optimized for production environments.

```mermaid
flowchart TD
    User([User])
    
    subgraph "LMDeploy Usage Patterns"
        BatchInference["Batch Inference"]
        APIServer["API Server (OpenAI Compatible)"]
    end
    
    subgraph "LMDeploy Components"
        Pipeline["Pipeline Constructor"]
        ChatTemplate["ChatTemplateConfig"]
        GenConfig["GenerationConfig"]
        APIHandler["API Handler"]
    end
    
    User -->|"Python code"| BatchInference
    User -->|"HTTP requests"| APIServer
    
    BatchInference --> Pipeline
    APIServer --> APIHandler
    ChatTemplate --> Pipeline
    GenConfig --> Pipeline
    
    Pipeline --> Model[(InternLM Model)]
    APIHandler --> Model
    
    Model --> BatchInference
    Model --> APIServer
    
    BatchInference -->|"Text response"| User
    APIServer -->|"JSON response"| User
```

#### Batch Inference Example:
```python
import lmdeploy
model_dir = "internlm/internlm3-8b-instruct"
pipe = lmdeploy.pipeline(model_dir)
response = pipe("Please tell me five scenic spots in Shanghai")
print(response)
```

#### API Server Example:
```bash
# Start server
lmdeploy serve api_server internlm/internlm3-8b-instruct --model-name internlm3-8b-instruct --server-port 23333

# Client request
curl http://localhost:23333/v1/chat/completions \
    -H "Content-Type: application/json" \
    -d '{
    "model": "internlm3-8b-instruct",
    "messages": [
    {"role": "user", "content": "Please tell me five scenic spots in Shanghai"}
    ]
    }'
```

Sources: [README.md:219-256]()

### Other Inference Engines

InternLM models can be served through various other inference engines, each with different characteristics:

#### SGLang

SGLang provides high-performance inference and an OpenAI-compatible API.

```python
# Start server
python3 -m sglang.launch_server --model internlm/internlm3-8b-instruct --trust-remote-code --chat-template internlm2-chat

# Client code
import openai
client = openai.Client(base_url="http://127.0.0.1:30000/v1", api_key="EMPTY")
response = client.chat.completions.create(
    model="default",
    messages=[
        {"role": "system", "content": "You are a helpful AI assistant"},
        {"role": "user", "content": "List 3 countries and their capitals."},
    ],
    temperature=0,
    max_tokens=64,
)
```

Sources: [README.md:257-289]()

#### Ollama

Ollama provides an easy way to run InternLM models locally.

```python
import ollama

system_prompt = """You are an AI assistant whose name is InternLM (书生·浦语)."""

messages = [
    {
        "role": "system",
        "content": system_prompt,
    },
    {
        "role": "user",
        "content": "Please tell me five scenic spots in Shanghai"
    },
]

stream = ollama.chat(
    model='internlm/internlm3-8b-instruct',
    messages=messages,
    stream=True,
)

for chunk in stream:
  print(chunk['message']['content'], end='', flush=True)
```

Sources: [README.md:291-332]()

#### vLLM

vLLM is optimized for high-throughput inference.

```python
from vllm import LLM, SamplingParams
llm = LLM(model="internlm/internlm3-8b-instruct")
sampling_params = SamplingParams(temperature=1, repetition_penalty=1.005, top_k=40, top_p=0.8)
system_prompt = """You are an AI assistant whose name is InternLM (书生·浦语)."""
prompts = [
    {
        "role": "system",
        "content": system_prompt,
    },
    {
        "role": "user",
        "content": "Please tell me five scenic spots in Shanghai"
    },
]
outputs = llm.chat(prompts, sampling_params=sampling_params, use_tqdm=False)
```

Sources: [README.md:334-365]()

## Interface Comparison

The following table compares the different interfaces for using InternLM models:

| Interface | Ease of Use | Performance | Flexibility | Best For |
|-----------|-------------|-------------|------------|----------|
| Transformers | Medium | Standard | High | Research, fine-tuning, customization |
| Web Demo | High | Standard | Low | Quick testing, demonstrations, interactive exploration |
| LMDeploy | Medium | High | Medium | Production deployment, efficiency-focused applications |
| SGLang | Medium | High | Medium | OpenAI API-compatible applications |
| Ollama | High | Medium | Low | Personal use, local deployment, simple integration |
| vLLM | Medium | Very High | Medium | High-volume inference, production serving |

Sources: [README.md:179-365]()

## Special Use Cases

### OpenAOE Group Chat

OpenAOE enables multi-LLM group chat experiences, allowing interaction with multiple models in a conversational setting.

```mermaid
flowchart TD
    User([User])
    
    subgraph "OpenAOE Framework"
        Controller["Group Chat Controller"]
        ModelSelector["Model Selector"]
        ConversationManager["Conversation Manager"]
    end
    
    subgraph "Model Participants"
        InternLM["InternLM Models"]
        OtherLLM1["Other LLM 1"]
        OtherLLM2["Other LLM 2"]
    end
    
    User -->|"Input prompt"| Controller
    Controller --> ModelSelector
    ModelSelector --> InternLM
    ModelSelector --> OtherLLM1
    ModelSelector --> OtherLLM2
    
    InternLM -->|"Response"| ConversationManager
    OtherLLM1 -->|"Response"| ConversationManager
    OtherLLM2 -->|"Response"| ConversationManager
    
    ConversationManager --> Controller
    Controller -->|"Group conversation"| User
```

Sources: [README.md:27]()

### Agent System for Mathematical Problems

InternLM supports specialized agent systems for solving complex mathematical problems.

```mermaid
flowchart TD
    User([User])
    
    subgraph "Agent System for MATH Problems"
        Problem["Problem Analysis"]
        Planning["Solution Planning"]
        StepByStep["Step-by-Step Execution"]
        Verification["Result Verification"]
    end
    
    User -->|"Math problem"| Problem
    Problem --> Planning
    Planning --> StepByStep
    StepByStep --> Verification
    Verification -->|"Verified solution"| User
```

Sources: [README.md:28]()

### PAL Inference

Program-Aided Language (PAL) inference enables the model to solve problems by generating executable code.

```mermaid
flowchart TD
    User([User])
    
    subgraph "PAL Inference System"
        Problem["Problem Understanding"]
        CodeGen["Code Generation"]
        Execution["Code Execution"]
        Interpretation["Result Interpretation"]
    end
    
    User -->|"Problem requiring computation"| Problem
    Problem --> CodeGen
    CodeGen --> Execution
    Execution --> Interpretation
    Interpretation -->|"Solution with reasoning"| User
```

Sources: [README.md:29]()

## Chat Format and Templates

InternLM uses a chat format similar to ChatML with special tokens to handle different roles and actions. The format supports system prompts, user inputs, assistant responses, and environment feedback.

```mermaid
flowchart TD
    subgraph "Chat Template Structure"
        SystemPrompt["System Prompt<br/>(Model Instructions)"]
        UserMessage["User Message<br/>(Input Query)"]
        AssistantResponse["Assistant Response<br/>(Model Output)"]
        
        subgraph "Special Tokens"
            ImStart["&lt;|im_start|&gt;<br/>(Start of Message)"]
            ImEnd["&lt;|im_end|&gt;<br/>(End of Message)"]
            ActionStart["&lt;|action_start|&gt;<br/>(Start of Tool Use)"]
            ActionEnd["&lt;|action_end|&gt;<br/>(End of Tool Use)"]
            Interpreter["&lt;|interpreter|&gt;<br/>(Code Interpreter)"]
            Plugin["&lt;|plugin|&gt;<br/>(External Tool)"]
        end
    end
    
    SystemPrompt --> UserMessage --> AssistantResponse
    
    ImStart -.-> SystemPrompt
    ImEnd -.-> SystemPrompt
    ImStart -.-> UserMessage
    ImEnd -.-> UserMessage
    ImStart -.-> AssistantResponse
    ImEnd -.-> AssistantResponse
    
    ActionStart -.-> AssistantResponse
    ActionEnd -.-> AssistantResponse
    Interpreter -.-> AssistantResponse
    Plugin -.-> AssistantResponse
```

The standard format for chat exchanges follows this pattern:

```
<|im_start|>system
You are an AI assistant whose name is InternLM (书生·浦语).
<|im_end|>
<|im_start|>user
Please tell me five scenic spots in Shanghai
<|im_end|>
<|im_start|>assistant
[Model generated response here]
<|im_end|>
```

Sources: [chat/chat_format.md:1-224](), [chat/chat_format_zh-CN.md:1-221]()

## Summary

InternLM models can be accessed through a variety of interfaces, each offering different trade-offs in terms of ease of use, performance, and flexibility. The choice of interface depends on the specific use case, deployment requirements, and level of customization needed.

For detailed information about specific interfaces, refer to the following pages:
- [Transformers Interface](#3.1)
- [Web Demo](#3.2)
- [LMDeploy for Inference](#3.3)
- [OpenAOE Group Chat](#3.4)
- [Agent System](#3.5)
- [PAL Inference](#3.6)

---

