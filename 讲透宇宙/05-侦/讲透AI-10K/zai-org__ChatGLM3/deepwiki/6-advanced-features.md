<!-- source: DeepWiki mcp.deepwiki.com · repo zai-org/ChatGLM3 · page 6 Advanced Features · fetched 2026-11-19 -->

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

