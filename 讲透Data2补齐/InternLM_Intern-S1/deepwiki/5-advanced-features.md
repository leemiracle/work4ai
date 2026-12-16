<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/Intern-S1 · page 5 Advanced Features · fetched 2026-11-22 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh-CN.md](README_zh-CN.md)

</details>



This document covers the advanced capabilities of Intern-S1 models beyond basic text, image, and video generation. The features described here extend the model's functionality to interact with external systems and control internal reasoning processes.

For basic model usage and deployment setup, see [Getting Started](#3) and [Deployment Options](#4). For specific implementation details of these features, see [Tool Calling](#5.1) and [Thinking Mode](#5.2).

## Overview

Intern-S1 models provide two primary advanced features that enhance their capabilities beyond standard language model functionality:

| Feature | Purpose | Implementation |
|---------|---------|----------------|
| Tool Calling | Enable interaction with external APIs and functions | OpenAI-compatible function calling protocol |
| Thinking Mode | Control internal reasoning process visibility | Parameter-based toggle in generation pipeline |

Both features are accessible through OpenAI-compatible API endpoints when using supported deployment frameworks.

Sources: [README.md:290-511](), [README_zh-CN.md:289-510]()

## Tool Calling Architecture

Tool calling enables Intern-S1 models to extend their capabilities by invoking external functions and APIs. The system follows the OpenAI function calling specification, making it compatible with existing toolchains.

```mermaid
graph TB
    subgraph "Client Application"
        USER["User Request"]
        TOOLS["Tool Definitions"]
        FUNCS["Function Implementations"]
    end
    
    subgraph "API Layer"
        OPENAI["OpenAI Compatible API"]
        MSGS["Message History"]
    end
    
    subgraph "Model Processing"
        INTERN["Intern-S1 Model"]
        PARSER["Tool Call Parser"]
        GEN["Response Generation"]
    end
    
    subgraph "Deployment Framework"
        LMDEPLOY["lmdeploy --tool-call-parser intern-s1"]
        VLLM["vllm"]
        SGLANG["sglang"]
    end
    
    USER --> OPENAI
    TOOLS --> OPENAI
    OPENAI --> MSGS
    MSGS --> INTERN
    INTERN --> PARSER
    PARSER --> GEN
    GEN --> OPENAI
    OPENAI --> FUNCS
    FUNCS --> MSGS
    
    LMDEPLOY --> INTERN
    VLLM --> INTERN
    SGLANG --> INTERN
```

The tool calling workflow processes function definitions through the `tools` parameter in API requests, generates structured function calls, and handles execution results through the conversation context.

Sources: [README.md:292-451](), [README_zh-CN.md:293-450]()

## Thinking Mode Control

Thinking mode provides visibility into the model's internal reasoning process. When enabled, the model generates explicit reasoning steps before producing the final response.

```mermaid
graph LR
    subgraph "Input Processing"
        MSGS["messages"]
        TEMPLATE["apply_chat_template"]
        THINKING["enable_thinking parameter"]
    end
    
    subgraph "Generation Pipeline"
        PROMPT["Formatted Prompt"]
        REASON["Reasoning Process"]
        RESPONSE["Final Response"]
    end
    
    subgraph "Control Mechanisms"
        TOKENIZER["tokenizer.apply_chat_template"]
        API["API extra_body"]
        KWARGS["chat_template_kwargs"]
    end
    
    MSGS --> TEMPLATE
    THINKING --> TEMPLATE
    TEMPLATE --> PROMPT
    PROMPT --> REASON
    REASON --> RESPONSE
    
    TOKENIZER --> THINKING
    API --> THINKING
    KWARGS --> THINKING
```

The thinking mode can be controlled at multiple levels in the processing pipeline, from direct tokenizer usage to API-level parameters.

Sources: [README.md:453-511](), [README_zh-CN.md:452-510]()

## Deployment Integration

Advanced features integrate with the deployment infrastructure through framework-specific configurations:

| Framework | Tool Calling Support | Thinking Mode Control | Configuration |
|-----------|---------------------|----------------------|---------------|
| lmdeploy | Native parser support | `extra_body.enable_thinking` | `--tool-call-parser intern-s1` |
| vllm | Standard API support | `chat_template_kwargs` | `--trust-remote-code` |
| sglang | Standard API support | `chat_template_kwargs` | `--grammar-backend none` |
| ollama | Standard API support | Standard API support | Default configuration |

```mermaid
graph TB
    subgraph "Framework Configuration"
        LMD_CMD["lmdeploy serve api_server<br/>--reasoning-parser intern-s1<br/>--tool-call-parser intern-s1"]
        VLLM_CMD["vllm serve<br/>--trust-remote-code"]
        SGL_CMD["sglang.launch_server<br/>--grammar-backend none"]
    end
    
    subgraph "API Interface"
        CHAT_API["chat/completions endpoint"]
        TOOLS_PARAM["tools parameter"]
        EXTRA_BODY["extra_body parameters"]
    end
    
    subgraph "Model Features"
        TOOL_EXEC["Tool Execution"]
        THINK_CTRL["Thinking Control"]
        RESP_GEN["Response Generation"]
    end
    
    LMD_CMD --> CHAT_API
    VLLM_CMD --> CHAT_API
    SGL_CMD --> CHAT_API
    
    CHAT_API --> TOOLS_PARAM
    CHAT_API --> EXTRA_BODY
    
    TOOLS_PARAM --> TOOL_EXEC
    EXTRA_BODY --> THINK_CTRL
    TOOL_EXEC --> RESP_GEN
    THINK_CTRL --> RESP_GEN
```

Sources: [README.md:256-288](), [README_zh-CN.md:255-287]()

## API Parameters

The advanced features are controlled through specific parameters in the OpenAI-compatible API:

### Tool Calling Parameters
- `tools`: Array of function definitions following OpenAI schema
- `tool_calls`: Generated function call requests in model responses
- `role: "tool"`: Message role for function execution results

### Thinking Mode Parameters
- `extra_body.enable_thinking`: Boolean control for lmdeploy (default: `true`)
- `extra_body.chat_template_kwargs.enable_thinking`: Boolean control for vllm/sglang
- `tokenizer.apply_chat_template(..., enable_thinking=False)`: Direct tokenizer control

Sources: [README.md:419-427](), [README.md:466-511](), [README_zh-CN.md:418-426](), [README_zh-CN.md:465-510]()

---

