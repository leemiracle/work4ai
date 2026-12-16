<!-- source: DeepWiki mcp.deepwiki.com · repo chatchat-space/Langchain-Chatchat · page 4 Agent and Tool System · fetched 2026-11-13 -->

# Agent and Tool System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/contributing/agent.md](docs/contributing/agent.md)
- [libs/chatchat-server/chatchat/pydantic_settings_file.py](libs/chatchat-server/chatchat/pydantic_settings_file.py)
- [libs/chatchat-server/chatchat/server/agents_registry/__init__.py](libs/chatchat-server/chatchat/server/agents_registry/__init__.py)
- [libs/chatchat-server/chatchat/server/agents_registry/agents_registry.py](libs/chatchat-server/chatchat/server/agents_registry/agents_registry.py)
- [libs/chatchat-server/chatchat/server/knowledge_base/kb_service/es_kb_service.py](libs/chatchat-server/chatchat/server/knowledge_base/kb_service/es_kb_service.py)
- [libs/chatchat-server/chatchat/settings.py](libs/chatchat-server/chatchat/settings.py)
- [libs/chatchat-server/langchain_chatchat/agent_toolkits/mcp_kit/client.py](libs/chatchat-server/langchain_chatchat/agent_toolkits/mcp_kit/client.py)
- [libs/chatchat-server/langchain_chatchat/agent_toolkits/mcp_kit/tools.py](libs/chatchat-server/langchain_chatchat/agent_toolkits/mcp_kit/tools.py)
- [libs/chatchat-server/langchain_chatchat/agents/output_parsers/platform_knowledge_output_parsers.py](libs/chatchat-server/langchain_chatchat/agents/output_parsers/platform_knowledge_output_parsers.py)
- [libs/chatchat-server/langchain_chatchat/agents/output_parsers/platform_tools.py](libs/chatchat-server/langchain_chatchat/agents/output_parsers/platform_tools.py)
- [libs/chatchat-server/langchain_chatchat/agents/platform_tools/base.py](libs/chatchat-server/langchain_chatchat/agents/platform_tools/base.py)
- [libs/chatchat-server/langchain_chatchat/agents/react/create_prompt_template.py](libs/chatchat-server/langchain_chatchat/agents/react/create_prompt_template.py)
- [libs/chatchat-server/langchain_chatchat/agents/structured_chat/platform_knowledge_bind.py](libs/chatchat-server/langchain_chatchat/agents/structured_chat/platform_knowledge_bind.py)
- [libs/chatchat-server/tests/data/knowledge_base/test_kb_for_migrate/content/readme.md](libs/chatchat-server/tests/data/knowledge_base/test_kb_for_migrate/content/readme.md)
- [libs/chatchat-server/tests/integration_tests/mcp_platform_tools/test_mcp_platform_tools.py](libs/chatchat-server/tests/integration_tests/mcp_platform_tools/test_mcp_platform_tools.py)

</details>



The Agent and Tool System in Langchain-Chatchat provides a comprehensive framework for enabling Large Language Models (LLMs) to interact with external tools, execute complex multi-step reasoning, and integrate with external systems through the Model Context Protocol (MCP). This system orchestrates the interaction between agents, tools, and execution engines to support both built-in tools and dynamically loaded external capabilities.

The system consists of four major subsections documented on separate pages:
- [Agent Types and Registry](#4.1) - Different agent implementations and the registry factory
- [Tool Framework](#4.2) - Built-in tools and the @regist_tool decorator system
- [Agent Execution Engine](#4.3) - PlatformToolsRunnable and the execution loop
- [MCP Integration](#4.4) - External tool servers via Model Context Protocol

**System Architecture Overview**

```mermaid
graph TB
    UserQuery[User Query] --> PTR[PlatformToolsRunnable]
    
    PTR --> Registry[agents_registry]
    Registry --> AgentTypes[Agent Types]
    
    subgraph AgentTypes[Agent Type Selection]
        PKM[platform-knowledge-mode]
        PA[platform-agent]
        GLM3[glm3]
        Qwen[qwen]
        TC[tool-calling]
    end
    
    PTR --> Executor[PlatformToolsAgentExecutor]
    
    subgraph ToolEcosystem[Tool Ecosystem]
        BuiltIn[Built-in Tools<br/>@regist_tool]
        MCPTools[MCP Tools<br/>MultiServerMCPClient]
    end
    
    Executor --> BuiltIn
    Executor --> MCPTools
    
    Executor --> OutputParser[Output Parsers]
    
    subgraph Parsers[Output Parser Types]
        PKParser[PlatformKnowledgeOutputParserCustom]
        GLM3Parser[StructuredGLM3ChatOutputParser]
        QwenParser[QwenChatAgentOutputParserCustom]
    end
    
    OutputParser --> Parsers
    Parsers --> Action[AgentAction/<br/>MCPToolAction]
    Action --> ToolExec[Tool Execution]
    ToolExec --> Response[Response]
```

Sources: [libs/chatchat-server/langchain_chatchat/agents/platform_tools/base.py:114-258](), [libs/chatchat-server/chatchat/server/agents_registry/agents_registry.py:46-226](), [libs/chatchat-server/langchain_chatchat/agents/output_parsers/platform_tools.py:60-108]()

## 4.1 Agent Types and Registry

The agent registry system provides a factory function `agents_registry()` that creates model-specific agent executors based on the `agent_type` parameter. Each agent type is optimized for specific LLM capabilities and output formats.

**Agent Registry Factory Pattern**

```mermaid
graph TB
    Input[agents_registry<br/>agent_type parameter] --> Router{agent_type}
    
    Router -->|"glm3"| GLM3[create_structured_glm3_chat_agent]
    Router -->|"qwen"| Qwen[create_qwen_chat_agent]
    Router -->|"platform-agent"| PA[create_platform_tools_agent]
    Router -->|"platform-knowledge-mode"| PKM[create_platform_knowledge_agent]
    Router -->|"structured-chat-agent"| SCA[create_chat_agent]
    Router -->|"openai-functions"| OAF[create_openai_tools_agent]
    Router -->|"tool-calling"| TC[create_tool_calling_agent]
    Router -->|"default"| Default[Single chat agent]
    
    GLM3 --> Executor1[PlatformToolsAgentExecutor]
    Qwen --> Executor2[PlatformToolsAgentExecutor]
    PA --> Executor3[PlatformToolsAgentExecutor]
    PKM --> Executor4[PlatformToolsAgentExecutor<br/>with MCP tools]
    SCA --> Executor5[PlatformToolsAgentExecutor]
    OAF --> Executor6[AgentExecutor]
    TC --> Executor7[AgentExecutor]
    Default --> Executor8[AgentExecutor]
```

Sources: [libs/chatchat-server/chatchat/server/agents_registry/agents_registry.py:46-226]()

### Agent Type Specifications

Each agent type has specific characteristics and use cases:

| Agent Type | Agent Creator Function | Output Parser | LLM Streaming | MCP Support | Use Case |
|------------|----------------------|---------------|---------------|-------------|----------|
| `platform-knowledge-mode` | `create_platform_knowledge_agent` | `PlatformKnowledgeOutputParserCustom` | Yes | Yes | Advanced agent with XML-based tool calling and MCP integration |
| `platform-agent` | `create_platform_tools_agent` | Native function calling | Yes | No | Standard function-calling capable models (GPT-4, Claude, etc.) |
| `glm3` | `create_structured_glm3_chat_agent` | `StructuredGLM3ChatOutputParser` | Yes | No | Optimized for GLM-3/GLM-4 models |
| `qwen` | `create_qwen_chat_agent` | `QwenChatAgentOutputParserCustom` | No | No | Optimized for Qwen-2/Qwen-1.5 models |
| `structured-chat-agent` | `create_chat_agent` | `StructuredChatOutputParserLC` | Yes | No | General structured chat agent |
| `tool-calling` | `create_tool_calling_agent` | Native | Yes | No | Native tool calling support |
| `openai-functions` | `create_openai_tools_agent` | Native | Yes | No | OpenAI function calling format |
| `default` | `create_chat_agent` | N/A | Yes | No | Simple chat without tools |

Sources: [libs/chatchat-server/chatchat/server/agents_registry/agents_registry.py:58-218](), [libs/chatchat-server/langchain_chatchat/agents/output_parsers/platform_tools.py:71-104]()

### Platform-Knowledge-Mode Agent

The `platform-knowledge-mode` agent is the most advanced agent type, specifically designed to support MCP tool integration with XML-based output format:

**Key Characteristics:**
- Uses XML tags for tool invocation: `<use_mcp_tool>`, `<use_mcp_resource>`, `<thinking>`
- Supports MCP servers for external tool integration
- Custom output parser handles XML parsing and creates `MCPToolAction` objects
- Detailed system prompt with critical parameter rules and output structure requirements

The system prompt template for this agent is defined in `prompt_settings.yaml` under `action_model.platform-knowledge-mode.SYSTEM_PROMPT` [chatchat/settings.py:736-906]().

**XML Output Format Example:**
```xml
<thinking>Analyzing the user's request...</thinking>
<use_mcp_tool>
<server_name>weather-server</server_name>
<tool_name>get_forecast</tool_name>
<arguments>
{
  "city": "San Francisco",
  "days": 5
}
</arguments>
</use_mcp_tool>
```

Sources: [libs/chatchat-server/chatchat/server/agents_registry/agents_registry.py:199-218](), [libs/chatchat-server/langchain_chatchat/agents/output_parsers/platform_knowledge_output_parsers.py:47-121](), [chatchat/settings.py:736-906]()

### GLM3 and Qwen Agents

The `glm3` and `qwen` agent types are optimized for specific Chinese LLM families:

**GLM3 Agent:**
- Specialized for ChatGLM-3 and GLM-4 models
- Custom output parser handles GLM's specific function calling format
- Optimized prompt template from `prompt_settings.yaml` [chatchat/settings.py:679-683]()

**Qwen Agent:**
- Designed for Qwen-2 and Qwen-1.5 models
- Streaming disabled by default (`llm.streaming = False`) due to compatibility
- Custom output parser for Qwen's structured output format
- ReAct-style prompt template [chatchat/settings.py:685-703]()

Sources: [libs/chatchat-server/chatchat/server/agents_registry/agents_registry.py:58-93](), [libs/chatchat-server/langchain_chatchat/agents/output_parsers/platform_tools.py:14-15]()

### Prompt Templates and Customization

Agent prompts are customizable via `prompt_settings.yaml`. Each agent type can have custom system prompts and human message templates:

```yaml
action_model:
  glm3:
    SYSTEM_PROMPT: "..."
    HUMAN_MESSAGE: "..."
  qwen:
    SYSTEM_PROMPT: "..."
    HUMAN_MESSAGE: "..."
  platform-knowledge-mode:
    SYSTEM_PROMPT: "..."
    HUMAN_MESSAGE: "..."
```

Prompt templates are retrieved using `get_prompt_template_dict()` and converted to `ChatPromptTemplate` objects using specific creator functions like `create_prompt_glm3_template()`, `create_prompt_platform_knowledge_mode_template()`, etc.

Sources: [chatchat/settings.py:665-727](), [libs/chatchat-server/langchain_chatchat/agents/react/create_prompt_template.py:10-197]()

## 4.2 Tool Framework

The Tool Framework provides a registry system for both built-in tools and dynamically loaded MCP tools. Tools are registered using the `@regist_tool` decorator and converted to `AdapterAllTool` instances that implement LangChain's `BaseTool` interface.

**Tool Registration and Conversion Flow**

```mermaid
graph LR
    Define["Tool Definition<br/>@regist_tool"] --> Registry[TOOL_STRUCT_TYPE_TO_TOOL_CLASS]
    Registry --> Adapter[AdapterAllTool]
    
    User[User selects tools] --> ToolDict["Tool Dict<br/>{type: tool_name}"]
    ToolDict --> Parser[paser_all_tools]
    Parser --> Adapter
    
    Adapter --> Executor[PlatformToolsAgentExecutor]
    
    MCP[MCP Servers] --> MCPClient[MultiServerMCPClient]
    MCPClient --> MCPTools[MCPStructuredTool]
    MCPTools --> Executor
```

Sources: [libs/chatchat-server/langchain_chatchat/agents/platform_tools/base.py:159-174](), [libs/chatchat-server/langchain_chatchat/agent_toolkits/all_tools/registry.py]()

### Built-in Tools

Chatchat includes numerous pre-built tools configured in `tool_settings.yaml`:

| Tool Name | Configuration Key | Description | Requires API Key |
|-----------|------------------|-------------|------------------|
| `search_local_knowledgebase` | `search_local_knowledgebase` | Vector search in knowledge base | No |
| `search_internet` | `search_internet` | Web search (DuckDuckGo, Bing, Metaphor, Searx) | Depends on engine |
| `text2sql` | `text2sql` | Natural language to SQL query | No |
| `text2images` | `text2images` | Image generation | No |
| `calculate` | `calculate` | Math expression evaluation using numexpr | No |
| `weather_check` | `weather_check` | Weather query (Seniverse API) | Yes |
| `amap` | `amap` | Amap POI search and weather | Yes |
| `arxiv` | `arxiv` | ARXIV paper search | No |
| `wolfram` | `wolfram` | WolframAlpha computation | Yes |
| `search_youtube` | `search_youtube` | YouTube video search | No |
| `text2promql` | `text2promql` | Natural language to Prometheus query | No |
| `url_reader` | `url_reader` | URL content reading via Jina AI | No |

Sources: [chatchat/settings.py:473-615](), [docs/contributing/agent.md:14-31]()

### Tool Registration Pattern

Tools are registered using the `@regist_tool` decorator which associates metadata with the tool function:

```python
from chatchat.server.agent_toolkits.tools_registry import regist_tool, BaseToolOutput
from chatchat.server.pydantic_v1 import Field

@regist_tool(title="Math Calculator")
def calculate(text: str = Field(description="A math expression")) -> BaseToolOutput:
    """
    Useful to answer questions about simple calculations.
    Translate user question to a math expression that can be evaluated by numexpr.
    """
    import numexpr
    try:
        ret = str(numexpr.evaluate(text))
    except Exception as e:
        ret = f"wrong: {e}"
    return BaseToolOutput(ret)
```

**Key Components:**
- `@regist_tool(title="...")` - Registers tool in `TOOL_STRUCT_TYPE_TO_TOOL_CLASS`
- Parameter annotations with `Field(description="...")` - Help LLM understand parameters
- Docstring - Provides tool description for LLM
- `BaseToolOutput` - Standardized return type for tool results

Sources: [docs/contributing/agent.md:38-60]()

### Tool Configuration

Tools are enabled/disabled and configured via `tool_settings.yaml`:

```yaml
search_local_knowledgebase:
  use: true
  top_k: 3
  score_threshold: 2.0
  conclude_prompt:
    with_result: "..."
    without_result: "..."

search_internet:
  use: true
  search_engine_name: "duckduckgo"
  search_engine_config:
    bing:
      bing_search_url: "..."
      bing_key: ""
    duckduckgo: {}
  top_k: 5
  verbose: "Origin"
  conclude_prompt: "..."
```

Tool configuration includes:
- `use` - Enable/disable the tool
- Tool-specific parameters (API keys, endpoints, thresholds)
- `conclude_prompt` - Templates for processing tool output

Sources: [chatchat/settings.py:473-615]()

### Adapter Pattern for Tools

Built-in tools implement the `AdapterAllTool` pattern which converts tool dictionaries to LangChain-compatible tools:

1. Tool dictionary format: `{"type": "search_internet", "search_internet": {...config...}}`
2. `paser_all_tools()` converts to `AdapterAllTool` instance [libs/chatchat-server/langchain_chatchat/agents/platform_tools/base.py:159-174]()
3. Tool callbacks are injected for streaming and monitoring
4. Tool is registered with the agent executor

The tool execution flow:
```
User Query → Agent determines tool needed → Tool parameters parsed → 
AdapterAllTool.invoke() → Tool implementation → BaseToolOutput → 
Agent processes result
```

Sources: [libs/chatchat-server/langchain_chatchat/agents/platform_tools/base.py:159-174](), [libs/chatchat-server/langchain_chatchat/agent_toolkits/all_tools/tool.py]()

### Creating Custom Tools

To add a custom tool:

1. **Create tool function:**
```python
@regist_tool(title="Custom Tool")
def my_custom_tool(
    param1: str = Field(description="Description of param1"),
    param2: int = Field(default=10, description="Description of param2")
) -> BaseToolOutput:
    """
    Detailed description of what the tool does.
    Be specific about when to use this tool.
    """
    # Implementation
    result = perform_operation(param1, param2)
    return BaseToolOutput(result)
```

2. **Add configuration to `tool_settings.yaml`:**
```yaml
my_custom_tool:
  use: true
  custom_param: "value"
```

3. **Tool will be automatically discovered** when the tool type is included in the user's tool selection.

Sources: [docs/contributing/agent.md:35-78]()

## 4.3 Agent Execution Engine

The execution engine is built around `PlatformToolsRunnable` and `PlatformToolsAgentExecutor`, which orchestrate the interaction between the LLM, tools, and user queries.

**Execution Architecture**

```mermaid
graph TB
    ChatInput[Chat Input] --> PTR[PlatformToolsRunnable.invoke]
    
    PTR --> CreateTask[Create asyncio task<br/>with wrap_done]
    CreateTask --> Executor[agent_executor.ainvoke]
    
    subgraph ExecutionLoop[Agent Execution Loop]
        Executor --> LLM[LLM generates response]
        LLM --> Parser[Output Parser]
        Parser --> ActionCheck{Action Type?}
        
        ActionCheck -->|AgentAction| ToolCall[Execute Tool]
        ActionCheck -->|MCPToolAction| MCPCall[Execute MCP Tool]
        ActionCheck -->|AgentFinish| Finish[Final Answer]
        
        ToolCall --> Observation[Tool Observation]
        MCPCall --> Observation
        Observation --> FormatScratch[format_to_platform_tool_messages]
        FormatScratch --> LLM
    end
    
    PTR --> Callback[AgentExecutorAsyncIteratorCallbackHandler]
    Callback --> Stream{Event Type}
    
    Stream -->|llm_start/llm_new_token/llm_end| LLMStatus[PlatformToolsLLMStatus]
    Stream -->|agent_action| ActionStatus[PlatformToolsAction]
    Stream -->|tool_start| ToolStart[PlatformToolsActionToolStart]
    Stream -->|tool_end| ToolEnd[PlatformToolsActionToolEnd]
    Stream -->|agent_finish| FinishStatus[PlatformToolsFinish]
```

Sources: [libs/chatchat-server/langchain_chatchat/agents/platform_tools/base.py:114-379]()

### PlatformToolsRunnable

`PlatformToolsRunnable` is a `RunnableSerializable` that wraps the agent executor and provides streaming output through an async iterator:

**Key Components:**
- `agent_executor: AgentExecutor` - The underlying agent executor (usually `PlatformToolsAgentExecutor`)
- `agent_type: str` - Identifies which agent type is being used
- `callback: AgentExecutorAsyncIteratorCallbackHandler` - Callback for streaming events
- `intermediate_steps: List[Tuple[AgentAction, BaseToolOutput]]` - Stores action/observation pairs
- `history: List[Union[List, Tuple, Dict]]` - Conversation history
- `mcp_connections: dict` - MCP server connection configurations

Sources: [libs/chatchat-server/langchain_chatchat/agents/platform_tools/base.py:114-136]()

### Creating Agent Executors

The static method `PlatformToolsRunnable.create_agent_executor()` handles the full initialization:

**Initialization Steps:**

1. **Validate LLM**: Ensures LLM is `ChatPlatformAI` instance
2. **Setup callbacks**: Creates `AgentExecutorAsyncIteratorCallbackHandler` and combines with LLM callbacks
3. **Convert tools to platform format**: Uses `_get_assistants_tool()` to convert tools
4. **Separate built-in and custom tools**: 
   - Built-in tools (e.g., `{"type": "search_internet"}`) are parsed via `paser_all_tools()`
   - Custom LangChain tools are passed through directly
5. **Initialize MCP client**: Creates `MultiServerMCPClient` and loads MCP tools
6. **Create agent via registry**: Calls `agents_registry()` with all parameters
7. **Return PlatformToolsRunnable**: Wraps the executor with streaming capabilities

Sources: [libs/chatchat-server/langchain_chatchat/agents/platform_tools/base.py:175-258]()

### Execution Loop

The `invoke()` method implements the execution loop with streaming:

**Execution Flow:**

```mermaid
sequenceDiagram
    participant User
    participant PTR as PlatformToolsRunnable
    participant Executor as AgentExecutor
    participant Callback as CallbackHandler
    participant LLM
    participant Tool
    
    User->>PTR: invoke(chat_input)
    PTR->>PTR: Convert history to messages
    PTR->>Executor: ainvoke({input, chat_history, intermediate_steps})
    
    loop Agent Loop
        Executor->>LLM: Generate with tools
        LLM->>Callback: on_llm_start
        Callback-->>PTR: Yield PlatformToolsLLMStatus
        
        LLM->>Callback: on_llm_new_token
        Callback-->>PTR: Yield PlatformToolsLLMStatus
        
        LLM->>Executor: Return message with tool_calls
        Executor->>Callback: on_agent_action
        Callback-->>PTR: Yield PlatformToolsAction
        
        Executor->>Tool: Execute tool
        Tool->>Callback: on_tool_start
        Callback-->>PTR: Yield PlatformToolsActionToolStart
        
        Tool->>Callback: on_tool_end
        Callback-->>PTR: Yield PlatformToolsActionToolEnd
        
        alt Need more tools
            Executor->>LLM: Continue with observation
        else Final answer
            Executor->>Callback: on_agent_finish
            Callback-->>PTR: Yield PlatformToolsFinish
        end
    end
    
    PTR->>PTR: Update history and intermediate_steps
    PTR-->>User: Stream complete
```

Sources: [libs/chatchat-server/langchain_chatchat/agents/platform_tools/base.py:259-379]()

### PlatformToolsAgentExecutor

`PlatformToolsAgentExecutor` extends LangChain's `AgentExecutor` with additional capabilities:

**Enhanced Features:**
- Support for MCP tools alongside regular tools
- Custom intermediate step handling
- Integration with `AgentExecutorAsyncIteratorCallbackHandler` for streaming
- Stores both regular tools and MCP tools separately

**Key Methods:**
- `_call()` / `_acall()` - Execute the agent with tools
- `_take_next_step()` / `_atake_next_step()` - Execute single iteration of agent loop
- `_return()` / `_areturn()` - Format final output

The executor maintains `intermediate_steps` which stores the sequence of `(AgentAction, Observation)` tuples throughout execution, allowing the agent to reason over previous tool uses.

Sources: [libs/chatchat-server/langchain_chatchat/agents/all_tools_agent.py]()

### Output Event Types

The streaming system emits typed events throughout execution:

| Event Class | AgentStatus | Triggered By | Contains |
|-------------|-------------|--------------|----------|
| `PlatformToolsLLMStatus` | `llm_start` | LLM begins generation | `run_id`, `text=""` |
| `PlatformToolsLLMStatus` | `llm_new_token` | Token streamed | `run_id`, `text="token"` |
| `PlatformToolsLLMStatus` | `llm_end` | LLM completes | `run_id`, `text="full response"` |
| `PlatformToolsAction` | `agent_action` | Agent decides action | `run_id`, `tool`, `tool_input`, `log` |
| `PlatformToolsActionToolStart` | `tool_start` | Tool begins execution | `run_id`, `tool`, `tool_input` |
| `PlatformToolsActionToolEnd` | `tool_end` | Tool completes | `run_id`, `tool`, `tool_output` |
| `PlatformToolsFinish` | `agent_finish` | Final answer ready | `run_id`, `output`, `log` |
| `PlatformToolsApprove` | `tool_require_approval` | Tool needs approval | `run_id`, `tool`, `tool_input` |

These events are emitted by `AgentExecutorAsyncIteratorCallbackHandler` and yielded to the client via `PlatformToolsRunnable.invoke()`.

Sources: [libs/chatchat-server/langchain_chatchat/agents/platform_tools/base.py:283-368](), [libs/chatchat-server/langchain_chatchat/agents/platform_tools/schema.py]()

### Scratchpad Formatting

The `format_to_platform_tool_messages()` function converts `intermediate_steps` to message format for the LLM:

```
intermediate_steps = [
  (AgentAction(tool="search", tool_input="query"), "result1"),
  (AgentAction(tool="calculate", tool_input="2+2"), "4"),
]
```

This is formatted into messages that the LLM can understand, maintaining context across multiple tool invocations.

Sources: [libs/chatchat-server/langchain_chatchat/agents/format_scratchpad/all_tools.py]()

## 5. Extending the System

### 5.1 Adding Custom Tools

To add custom tools to the framework:

1. Create a new Python file in the tools registry directory
2. Define your tool function with appropriate parameter annotations
3. Use the `@regist_tool` decorator to register your tool
4. Ensure your tool returns a `BaseToolOutput` object with the result

Custom tools should include descriptive docstrings and parameter descriptions to help the model understand their purpose and usage.

Sources: [docs/contributing/agent.md:35-60]()

### 5.2 Custom Agent Prompts

For models that don't work well with the default Langchain prompts, you can customize the system prompts in the configuration file:

```yaml
# In prompt_settings.yaml
AGENT_PROMPT_TEMPLATES:
  glm3: >
    You can answer using the tools. Respond to the human as helpfully and
    accurately as possible...
```

This allows for optimization of prompts for specific model families to improve tool usage.

Sources: [docs/contributing/agent.md:112-131]()

## 6. Common Challenges and Solutions

### 6.1 Improving Tool Usage

To improve the likelihood of a model using tools when appropriate:

1. Use descriptive tool names and detailed descriptions
2. Include examples of when each tool should be used
3. In user prompts, explicitly indicate when tools should be used

For example, to encourage search tool usage:

```
Use the search_internet tool when:
- User asks to search for something online
- User wants to know recent news
- User clearly needs factual information you don't have
```

Sources: [docs/contributing/agent.md:83-108]()

### 6.2 Custom Agent Implementation for Non-standard Models

Some models may not produce output compatible with Langchain's default structured agent parsing. In these cases:

1. Create a custom agent implementation similar to the GLM3 and Qwen implementations
2. Customize the output parsing to handle the model's specific format
3. Register the custom agent implementation in the agent registry

This approach ensures that models with unique function calling formats can still be effectively used with the framework.

Sources: [docs/contributing/agent.md:130-132]()

## Summary

The Agent and Tool Framework provides a flexible, extensible system for enabling LLMs to interact with external tools. By accommodating different model families and providing easy tool registration, it allows Langchain-Chatchat to support complex, multi-step reasoning and information retrieval beyond what is possible with text generation alone. The framework is designed to be easily extended with new tools and agent implementations to support emerging models and use cases.

---

