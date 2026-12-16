<!-- source: DeepWiki mcp.deepwiki.com · repo MoonshotAI/Kimi-K2 · page 3 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This guide provides a quick start path for users to begin using Kimi K2, a 1T parameter mixture-of-experts (MoE) language model with 32B activated parameters. It covers both cloud API access and local deployment options to get you running with basic chat completion and tool calling capabilities.

For detailed technical architecture information, see [Model Architecture](#2). For comprehensive deployment configurations across different infrastructure setups, see [Deployment Guide](#4). For advanced tool calling patterns and implementation details, see [Tool Calling](#5).

## Access Methods Overview

Kimi K2 provides two primary access methods, each suited for different use cases and technical requirements:

### Decision Flow for Access Method

```mermaid
graph TD
    Start["Need to use Kimi K2?"]
    
    QuickStart["Quick prototyping<br/>or production app?"]
    Resources["Have GPU resources<br/>H200/H20 available?"]
    Control["Need fine-tuning<br/>or custom control?"]
    
    APIPath["Use Cloud API<br/>platform.moonshot.ai"]
    LocalPath["Local Deployment<br/>HuggingFace checkpoints"]
    
    Start --> QuickStart
    QuickStart -->|"Quick start"| APIPath
    QuickStart -->|"Production/Research"| Resources
    
    Resources -->|"No GPU resources"| APIPath
    Resources -->|"Have GPUs"| Control
    
    Control -->|"Need control"| LocalPath
    Control -->|"Just inference"| APIPath
    
    APIPath --> OpenAICompat["OpenAI Compatible API<br/>chat.completions.create"]
    APIPath --> AnthropicCompat["Anthropic Compatible API<br/>temperature * 0.6 mapping"]
    
    LocalPath --> vLLM["vLLM Engine<br/>TP ≤ 16, DP+EP 16+"]
    LocalPath --> SGLang["SGLang Engine<br/>Prefill-Decode split"]
    LocalPath --> KTransformers["KTransformers<br/>CPU/AMX optimization"]
    LocalPath --> TensorRT["TensorRT-LLM<br/>Multi-node MPI"]
```

Sources: [README.md:651-667]()

## Cloud API Quick Start

### API Access Setup

The fastest way to get started is through the cloud API at `platform.moonshot.ai`. The service provides OpenAI and Anthropic-compatible endpoints for immediate integration.

```mermaid
graph LR
    User["User Application"]
    
    subgraph "platform.moonshot.ai"
        APIGateway["API Gateway"]
        OpenAIEndpoint["/chat/completions<br/>OpenAI Compatible"]
        AnthropicEndpoint["/messages<br/>Anthropic Compatible<br/>temp * 0.6"]
    end
    
    subgraph "Kimi K2 Infrastructure"
        K2Instruct["kimi-k2-instruct<br/>Model Instance"]
        ToolParser["Tool Call Parser<br/>kimi_k2 format"]
        StreamHandler["Response Streaming<br/>chunk aggregation"]
    end
    
    User --> APIGateway
    APIGateway --> OpenAIEndpoint
    APIGateway --> AnthropicEndpoint
    
    OpenAIEndpoint --> K2Instruct
    AnthropicEndpoint --> K2Instruct
    
    K2Instruct --> ToolParser
    K2Instruct --> StreamHandler
```

Sources: [README.md:651-655]()

### Basic Chat Integration

For immediate testing, use the OpenAI-compatible endpoint with the recommended system prompt and temperature settings:

```python
# From README.md lines 676-690
def simple_chat(client: OpenAI, model_name: str):
    messages = [
        {"role": "system", "content": "You are Kimi, an AI assistant created by Moonshot AI."},
        {"role": "user", "content": [{"type": "text", "text": "Please give a brief self-introduction."}]},
    ]
    response = client.chat.completions.create(
        model=model_name,
        messages=messages,
        stream=False,
        temperature=0.6,  # Recommended temperature
        max_tokens=256
    )
```

The Anthropic-compatible API applies temperature mapping via `real_temperature = request_temperature * 0.6` for better compatibility with existing applications.

Sources: [README.md:676-695]()

## Local Deployment Quick Start

### Model Checkpoint Access

For local deployment, model checkpoints are available on HuggingFace in `block-fp8` format. The repository provides two model variants:

| Model Variant | HuggingFace Path | Use Case |
|---------------|------------------|----------|
| `Kimi-K2-Base` | `moonshotai/Kimi-K2-Base` | Research, fine-tuning, custom solutions |
| `Kimi-K2-Instruct` | `moonshotai/Kimi-K2-Instruct` | Production chat, tool calling |

### Inference Engine Selection

```mermaid
graph TD
    ModelCheckpoint["HuggingFace Checkpoints<br/>moonshotai/Kimi-K2-*<br/>block-fp8 format"]
    
    subgraph "Inference Engines"
        vLLM["vLLM<br/>Recommended for<br/>≤16 GPU setups"]
        SGLang["SGLang<br/>Prefill-decode<br/>disaggregation"]
        KTransformers["KTransformers<br/>CPU deployment<br/>AMX optimization"]
        TensorRT["TensorRT-LLM<br/>Multi-node<br/>MPI coordination"]
    end
    
    subgraph "Deployment Strategies"
        TP["Tensor Parallelism<br/>≤16 GPUs"]
        DPEP["Data + Expert<br/>Parallelism 16+"]
        PrefillDecode["4P + 12D nodes<br/>Prefill-decode split"]
        CPUDeploy["CPU Deployment<br/>GGUF format"]
    end
    
    ModelCheckpoint --> vLLM
    ModelCheckpoint --> SGLang
    ModelCheckpoint --> KTransformers
    ModelCheckpoint --> TensorRT
    
    vLLM --> TP
    vLLM --> DPEP
    SGLang --> PrefillDecode
    KTransformers --> CPUDeploy
    TensorRT --> DPEP
```

Sources: [README.md:657-666]()

### Basic Local Setup

For detailed engine-specific deployment instructions, the repository provides comprehensive guidance in `docs/deploy_guidance.md`. The basic flow involves:

1. **Download Model**: Access checkpoints from HuggingFace Hub
2. **Choose Engine**: Select based on your hardware and requirements
3. **Configure Parallelism**: Set up tensor/data/expert parallelism
4. **Start Service**: Launch inference server with API endpoints

Sources: [README.md:666]()

## Tool Calling Quick Start

### Tool Implementation Flow

Kimi K2 Instruct provides native tool calling capabilities through a structured request-response cycle:

```mermaid
graph TD
    UserQuery["User Query<br/>'What's weather in Beijing?'"]
    
    subgraph "Tool Definition"
        ToolSchema["Tool Schema<br/>function definition"]
        ToolMap["tool_map dictionary<br/>name -> callable"]
        ToolImpl["get_weather(city: str)<br/>Python function"]
    end
    
    subgraph "Kimi K2 Processing"
        K2Model["kimi-k2-instruct<br/>Model inference"]
        ToolParser["Tool Call Parser<br/>kimi_k2 format"]
        ResponseGen["Response Generator<br/>tool_calls array"]
    end
    
    subgraph "Tool Execution"
        ToolCall["tool_call.function.name<br/>tool_call.function.arguments"]
        ToolExec["tool_function(**arguments)<br/>Execute Python callable"]
        ToolResult["tool_result JSON<br/>Append to messages"]
    end
    
    UserQuery --> K2Model
    ToolSchema --> K2Model
    K2Model --> ToolParser
    ToolParser --> ResponseGen
    
    ResponseGen --> ToolCall
    ToolCall --> ToolMap
    ToolMap --> ToolImpl
    ToolImpl --> ToolExec
    ToolExec --> ToolResult
    ToolResult --> K2Model
```

Sources: [README.md:705-767]()

### Basic Tool Calling Example

The repository provides a complete end-to-end example in the README demonstrating the tool calling pipeline:

```python
# Tool implementation - from README.md lines 706-708
def get_weather(city: str) -> dict:
    return {"weather": "Sunny"}

# Tool schema - from README.md lines 711-727
tools = [{
    "type": "function",
    "function": {
        "name": "get_weather",
        "description": "Retrieve current weather information. Call this when the user asks about the weather.",
        "parameters": {
            "type": "object",
            "required": ["city"],
            "properties": {
                "city": {
                    "type": "string",
                    "description": "Name of the city"
                }
            }
        }
    }
}]

# Tool mapping - from README.md lines 729-732
tool_map = {
    "get_weather": get_weather
}
```

The complete implementation includes a `tool_call_with_client` function that handles the request-response loop, tool execution, and result integration back into the conversation flow.

Sources: [README.md:705-767]()

## Model Variants and Use Cases

### Kimi-K2-Base vs Kimi-K2-Instruct

| Aspect | Kimi-K2-Base | Kimi-K2-Instruct |
|--------|--------------|------------------|
| **Training Stage** | Foundation model | Post-trained model |
| **Primary Use** | Research, fine-tuning | Production chat, agentic workflows |
| **Tool Calling** | Requires fine-tuning | Native support |
| **Target Users** | Researchers, custom solutions | App developers, production systems |
| **Deployment** | Custom training pipelines | Drop-in inference |

Sources: [README.md:37-39]()

## Next Steps

Once you have basic access working, explore these areas for more advanced usage:

- **API Access**: For production API integration patterns, see [API Access](#3.1)
- **Local Setup**: For detailed local deployment configurations, see [Local Setup](#3.2)
- **Advanced Deployment**: For multi-node and production deployment strategies, see [Deployment Guide](#4)
- **Tool Calling**: For advanced tool calling patterns including streaming and manual parsing, see [Tool Calling](#5)

The `docs/tool_call_guidance.md` file provides comprehensive examples for streaming tool calls and manual parsing scenarios not covered in this quick start.

Sources: [README.md:771]()

---

