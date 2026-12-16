<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3 · page 7 Framework Integration and Applications · fetched 2026-11-18 -->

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

