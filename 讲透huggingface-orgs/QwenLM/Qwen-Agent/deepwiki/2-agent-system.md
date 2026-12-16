<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-Agent · page 2 Agent System · fetched 2026-11-18 -->

# Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qwen_agent/agents/assistant.py](qwen_agent/agents/assistant.py)
- [qwen_agent/agents/fncall_agent.py](qwen_agent/agents/fncall_agent.py)
- [qwen_agent/agents/react_chat.py](qwen_agent/agents/react_chat.py)

</details>



The Agent System is the core of the Qwen-Agent framework, providing the fundamental abstractions and implementations for LLM-powered agents that can reason, use tools, and interact with users. This page documents the overall agent architecture, execution patterns, and how agents integrate with LLMs and tools.

For detailed information about specific components:
- LLM integration and model selection: see [LLM Integration](#3)
- Tool system and registry: see [Tool System](#4)
- Message schemas and data models: see [Message & Data System](#5)

## Agent Architecture Overview

The agent system is built on a class hierarchy with clear separation of concerns. All agents inherit from the abstract `Agent` base class, which defines the core interface and common functionality.

```mermaid
classDiagram
    class Agent {
        <<abstract>>
        +function_map: Dict
        +llm: BaseChatModel
        +system_message: str
        +name: str
        +description: str
        +run(messages) Iterator~Message~
        +run_nonstream(messages) List~Message~
        -_run(messages)* Iterator~Message~
        -_call_llm(messages, functions) Iterator~Message~
        -_call_tool(tool_name, tool_args) str
        -_init_tool(tool) void
        -_detect_tool(message) Tuple
    }
    
    class BasicAgent {
        -_run(messages) Iterator~Message~
    }
    
    class FnCallAgent {
        +mem: Memory
        -_run(messages) Iterator~Message~
        -_call_tool(tool_name, tool_args) str
    }
    
    class Assistant {
        -_run(messages, knowledge) Iterator~Message~
        -_prepend_knowledge_prompt(messages) List~Message~
    }
    
    class ReActChat {
        +extra_generate_cfg: dict
        -_run(messages) Iterator~Message~
        -_prepend_react_prompt(messages) List~Message~
        -_detect_tool(text) Tuple
    }
    
    class MultiAgentHub {
        +agents: List~Agent~
        -_run(messages) Iterator~Message~
        -_select_agent(messages) Agent
    }
    
    Agent <|-- BasicAgent
    Agent <|-- FnCallAgent
    FnCallAgent <|-- Assistant
    FnCallAgent <|-- ReActChat
    Agent <|-- MultiAgentHub
    
    Agent --> BaseChatModel : uses
    Agent --> TOOL_REGISTRY : accesses
    FnCallAgent --> Memory : owns
    MultiAgentHub --> Agent : orchestrates
```

**Sources:** [qwen_agent/agent.py:31-270](), [qwen_agent/agents/fncall_agent.py:27-121](), [qwen_agent/agents/assistant.py:81-150](), [qwen_agent/agents/react_chat.py:50-152]()

### Agent Class Hierarchy

| Agent Class | Purpose | Key Features | Use Case |
|-------------|---------|--------------|----------|
| `Agent` | Abstract base class | Core interface, LLM/tool integration | Base for all agents |
| `BasicAgent` | Minimal agent | Direct LLM pass-through | Simple chat without tools |
| `FnCallAgent` | Function-calling agent | Iterative tool execution loop, Memory integration | Tool-augmented workflows |
| `Assistant` | RAG-enabled agent | Knowledge retrieval, file processing | Document Q&A, knowledge-grounded responses |
| `ReActChat` | ReAct pattern agent | Text-based tool detection, structured prompting | Explicit reasoning chains |
| `MultiAgentHub` | Multi-agent orchestrator | Agent selection, group chat | Complex multi-step workflows |

**Sources:** [qwen_agent/agent.py:31-270](), [qwen_agent/agents/fncall_agent.py:27-121](), [qwen_agent/agents/assistant.py:81-150](), [qwen_agent/agents/react_chat.py:50-152]()

## Core Execution Pattern

All agents follow a two-level execution pattern: the public `run()` method handles type conversions and system message injection, while the abstract `_run()` method implements agent-specific logic.

```mermaid
sequenceDiagram
    participant User
    participant Agent_run as "Agent.run()"
    participant Agent_run_internal as "Agent._run()"
    participant LLM as "BaseChatModel"
    participant Tool as "BaseTool"
    
    User->>Agent_run: "run(messages, **kwargs)"
    activate Agent_run
    
    Note over Agent_run: "Convert dict → Message objects"
    Note over Agent_run: "Detect language (en/zh)"
    
    Agent_run->>Agent_run: "Insert system_message at index 0"
    
    Agent_run->>Agent_run_internal: "_run(messages, lang, **kwargs)"
    activate Agent_run_internal
    
    loop "Agent-specific workflow"
        Agent_run_internal->>LLM: "_call_llm(messages, functions)"
        activate LLM
        LLM-->>Agent_run_internal: "Stream Message chunks"
        deactivate LLM
        
        Agent_run_internal->>User: "yield partial response"
        
        opt "If tool call detected"
            Agent_run_internal->>Agent_run_internal: "_detect_tool(message)"
            Agent_run_internal->>Tool: "_call_tool(name, args)"
            activate Tool
            Tool-->>Agent_run_internal: "tool_result"
            deactivate Tool
            
            Note over Agent_run_internal: "Append FUNCTION message"
            Agent_run_internal->>User: "yield updated response"
        end
    end
    
    Agent_run_internal-->>Agent_run: "Final response"
    deactivate Agent_run_internal
    
    Note over Agent_run: "Convert Message → dict if needed"
    Agent_run-->>User: "Iterator of responses"
    deactivate Agent_run
```

**Sources:** [qwen_agent/agent.py:78-132](), [qwen_agent/agent.py:134-148]()

### The `run()` Method

The `run()` method ([qwen_agent/agent.py:78-132]()) provides a standardized entry point with several key responsibilities:

1. **Type Conversion**: Accepts both `dict` and `Message` objects, converting everything to `Message` internally
2. **Language Detection**: Automatically detects if messages contain Chinese using `has_chinese_messages()`
3. **System Message Injection**: Prepends or merges `system_message` into the first message if role is `SYSTEM`
4. **Response Streaming**: Yields partial responses as they become available
5. **Agent Name Assignment**: Sets the agent's name on outgoing messages if not already set

```python
# Example usage pattern
agent = FnCallAgent(llm={'model': 'qwen-turbo'}, function_list=['code_interpreter'])

# Can accept dict or Message objects
messages = [{'role': 'user', 'content': 'Calculate 123 * 456'}]

# Streaming responses
for response in agent.run(messages):
    print(response[-1]['content'])  # Print each chunk

# Or non-streaming
final_response = agent.run_nonstream(messages)
```

**Sources:** [qwen_agent/agent.py:71-76](), [qwen_agent/agent.py:78-132]()

### The `_run()` Method

The abstract `_run()` method ([qwen_agent/agent.py:134-148]()) must be implemented by each agent subclass to define its specific workflow. It receives normalized `Message` objects and must yield responses incrementally.

**Method Signature:**
```python
def _run(self, messages: List[Message], lang: str = 'en', **kwargs) -> Iterator[List[Message]]
```

Each agent type implements different workflows:

| Agent | `_run()` Implementation | Key Behavior |
|-------|------------------------|--------------|
| `BasicAgent` | Direct LLM call | No tools, single LLM interaction |
| `FnCallAgent` | Iterative loop with tool calls | Bounded by `MAX_LLM_CALL_PER_RUN` |
| `Assistant` | Knowledge retrieval + tool loop | Prepends RAG results before LLM |
| `ReActChat` | Text-based ReAct loop | Custom tool detection from text |

**Sources:** [qwen_agent/agent.py:134-148](), [qwen_agent/agent.py:265-269](), [qwen_agent/agents/fncall_agent.py:73-108](), [qwen_agent/agents/assistant.py:100-114](), [qwen_agent/agents/react_chat.py:73-108]()

## Agent-LLM-Tool Integration

Agents act as orchestrators between LLMs and tools, managing the flow of information and execution control.

```mermaid
graph TB
    subgraph "Agent Layer"
        Agent["Agent Instance"]
        function_map["function_map: Dict[str, BaseTool]"]
        llm_ref["llm: BaseChatModel"]
        system_message["system_message: str"]
    end
    
    subgraph "LLM Integration"
        call_llm["_call_llm(messages, functions)"]
        BaseChatModel["BaseChatModel.chat()"]
        preprocess["_preprocess_messages()"]
        postprocess["_postprocess_messages()"]
    end
    
    subgraph "Tool Integration"
        detect_tool["_detect_tool(message)"]
        call_tool["_call_tool(tool_name, args)"]
        init_tool["_init_tool(tool)"]
        TOOL_REGISTRY["TOOL_REGISTRY (global)"]
        BaseTool["BaseTool.call()"]
    end
    
    subgraph "Execution Flow"
        run["run()"]
        _run["_run() (abstract)"]
        response_stream["yield List[Message]"]
    end
    
    run --> _run
    _run --> call_llm
    _run --> detect_tool
    _run --> call_tool
    
    call_llm --> BaseChatModel
    BaseChatModel --> preprocess
    BaseChatModel --> postprocess
    
    detect_tool --> call_tool
    call_tool --> function_map
    function_map --> BaseTool
    
    init_tool --> TOOL_REGISTRY
    init_tool --> function_map
    
    Agent --> function_map
    Agent --> llm_ref
    Agent --> system_message
    
    llm_ref --> call_llm
    system_message --> run
    
    _run --> response_stream
```

**Sources:** [qwen_agent/agent.py:150-176](), [qwen_agent/agent.py:178-211](), [qwen_agent/agent.py:212-238](), [qwen_agent/agent.py:239-259]()

### LLM Interaction via `_call_llm()`

The `_call_llm()` method ([qwen_agent/agent.py:150-176]()) provides a standardized interface for agents to interact with LLMs:

**Key Features:**
- **Function Injection**: Automatically passes tool definitions to the LLM
- **Streaming Support**: Always streams responses for consistency across agent types
- **Configuration Merging**: Combines agent-level and call-level `extra_generate_cfg` settings
- **Preprocessing/Postprocessing**: Handled by the `BaseChatModel` implementation

```python
# Internal usage pattern
output_stream = self._call_llm(
    messages=messages,
    functions=[func.function for func in self.function_map.values()],
    extra_generate_cfg={'lang': lang, 'seed': seed}
)

for output in output_stream:
    yield output  # Stream responses to caller
```

**Sources:** [qwen_agent/agent.py:150-176]()

### Tool Management and Execution

Agents maintain a `function_map` dictionary ([qwen_agent/agent.py:62]()) that maps tool names to `BaseTool` instances. Tools are initialized during agent construction and can be specified in multiple formats.

#### Tool Initialization via `_init_tool()`

The `_init_tool()` method ([qwen_agent/agent.py:212-238]()) supports three tool specification formats:

1. **String Name**: `'code_interpreter'` → looked up in `TOOL_REGISTRY`
2. **Dict Configuration**: `{'name': 'code_interpreter', 'timeout': 10}` → custom parameters
3. **BaseTool Instance**: `CodeInterpreter(timeout=10)` → direct instantiation
4. **MCP Configuration**: `{'mcpServers': {...}}` → external tool servers

```python
# Example initialization patterns
agent = FnCallAgent(
    function_list=[
        'code_interpreter',  # String name
        {'name': 'doc_parser', 'max_pages': 100},  # Dict config
        CustomTool(),  # Direct instance
        {'mcpServers': {'weather': {...}}}  # MCP server
    ]
)
```

**Sources:** [qwen_agent/agent.py:212-238](), [qwen_agent/agent.py:62-65]()

#### Tool Execution via `_call_tool()`

The `_call_tool()` method ([qwen_agent/agent.py:178-211]()) handles tool invocation with error handling:

**Error Handling:**
- `ToolServiceError` and `DocParserError` are re-raised for retry logic
- Other exceptions are caught, logged, and returned as error messages
- Stack traces are included in error messages for debugging

**Return Types:**
- `str`: Simple text result
- `List[ContentItem]`: Multimodal results (text, images, files)
- `dict`: Automatically JSON-serialized with proper formatting

**Sources:** [qwen_agent/agent.py:178-211]()

### Tool Detection via `_detect_tool()`

The base `_detect_tool()` method ([qwen_agent/agent.py:239-259]()) parses structured function calls from LLM responses:

**Return Tuple:**
```python
(has_tool_call: bool, func_name: str, func_args: str, text: str)
```

- Extracts `function_call` from `Message.function_call` attribute
- Returns function name and arguments as strings
- Separates tool invocation from text content

**Note:** `ReActChat` overrides this method to parse text-based ReAct format instead of structured function calls ([qwen_agent/agents/react_chat.py:134-151]()).

**Sources:** [qwen_agent/agent.py:239-259](), [qwen_agent/agents/react_chat.py:134-151]()

## Agent Types Overview

The framework provides four specialized agent implementations, each optimized for different use cases.

### BasicAgent

The simplest agent that directly passes messages to the LLM without tool support.

**Implementation:** [qwen_agent/agent.py:263-269]()

**Use Case:** Pure conversational AI without tool augmentation

**Example:**
```python
basic_agent = BasicAgent(llm={'model': 'qwen-turbo'})
response = basic_agent.run_nonstream([{'role': 'user', 'content': 'Hello!'}])
```

**Sources:** [qwen_agent/agent.py:263-269]()

### FnCallAgent

A function-calling agent with an iterative tool execution loop. The core agent for tool-augmented workflows.

**Key Features:**
- Iterative loop bounded by `MAX_LLM_CALL_PER_RUN` (default: 8)
- Automatic file extraction and passing to tools
- Memory integration via `Memory` agent for file management
- Supports parallel tool calls in single response

**Execution Loop:**
1. Call LLM with function definitions
2. Detect tool calls in response
3. Execute tools and append `FUNCTION` messages
4. Repeat until no tool calls or iteration limit

**Detailed documentation:** See [Function-Calling Agents](#2.2)

**Sources:** [qwen_agent/agents/fncall_agent.py:27-121](), [qwen_agent/settings.py]() (for `MAX_LLM_CALL_PER_RUN`)

### Assistant

RAG-enabled agent that extends `FnCallAgent` with knowledge retrieval capabilities. Uses the `Memory` agent to retrieve relevant information from files before each LLM call.

**Key Features:**
- Knowledge retrieval from uploaded files
- Automatic knowledge formatting and injection into system prompt
- Configurable RAG parameters via `rag_cfg`
- Supports external knowledge strings

**Knowledge Injection:**
- Retrieved knowledge formatted as source + content snippets
- Prepended to system message using language-specific templates
- Formatted as markdown with collapsible sections

**Detailed documentation:** See [Assistant & RAG System](#2.3)

**Sources:** [qwen_agent/agents/assistant.py:81-150]()

### ReActChat

Agent using the ReAct (Reasoning + Acting) prompting pattern with text-based tool detection.

**Key Features:**
- Text-based tool invocation format (Action/Action Input/Observation)
- Custom `_detect_tool()` implementation parsing text structure
- Stop sequences to prevent LLM from generating observations
- Explicit reasoning chains visible in output

**ReAct Format:**
```
Thought: [reasoning about what to do]
Action: [tool name]
Action Input: [tool arguments]
Observation: [tool result]
```

**Detailed documentation:** See [ReActChat Agent](#2.4)

**Sources:** [qwen_agent/agents/react_chat.py:50-152]()

### MultiAgentHub

Orchestrates multiple agents in group chat scenarios with agent selection mechanisms.

**Detailed documentation:** See [Multi-Agent Coordination](#2.5)

## Initialization and Configuration

Agents are initialized with several common parameters that control their behavior.

### Common Initialization Parameters

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `function_list` | `List[Union[str, Dict, BaseTool]]` | Tools available to the agent | `None` |
| `llm` | `Union[Dict, BaseChatModel]` | LLM configuration or instance | Required |
| `system_message` | `str` | System prompt prepended to messages | `DEFAULT_SYSTEM_MESSAGE` |
| `name` | `str` | Agent name (used in multi-agent) | `None` |
| `description` | `str` | Agent description (for agent selection) | `None` |
| `files` | `List[str]` | Initial files for RAG (FnCallAgent+) | `None` |

**Sources:** [qwen_agent/agent.py:38-54](), [qwen_agent/agents/fncall_agent.py:30-71]()

### LLM Configuration

The `llm` parameter accepts either a dict configuration or a `BaseChatModel` instance:

**Dict Configuration:**
```python
llm = {
    'model': 'qwen-turbo',  # Model name
    'api_key': 'your-api-key',  # Optional if env var set
    'model_server': 'https://api.example.com',  # Optional
    'model_type': 'qwen_dashscope',  # Optional, auto-detected
    'generate_cfg': {  # Optional generation parameters
        'max_tokens': 2000,
        'temperature': 0.7
    }
}

agent = FnCallAgent(llm=llm, function_list=['code_interpreter'])
```

**Direct Instance:**
```python
from qwen_agent.llm import get_chat_model

llm_instance = get_chat_model({'model': 'qwen-turbo'})
agent = FnCallAgent(llm=llm_instance, function_list=['code_interpreter'])
```

For detailed LLM configuration options, see [LLM Integration](#3) and [Configuration Guide](#7.3).

**Sources:** [qwen_agent/agent.py:38-59](), [qwen_agent/llm/__init__.py]()

### Memory Integration in FnCallAgent

`FnCallAgent` and its subclasses automatically create a `Memory` agent ([qwen_agent/agents/fncall_agent.py:56-71]()) for file management:

**Special Case Handling:**
- For QwQ, QvQ, and Qwen3 models: Uses `qwen-turbo` for memory operations
- Reason: These models may have different characteristics for document processing
- For DashScope QwQ/QvQ/Qwen3: Explicit configuration with `max_input_tokens: 30000`
- For other models: Reuses the agent's LLM instance

**Memory Responsibilities:**
- File parsing and indexing
- Knowledge retrieval for RAG
- File URL management
- Caching of processed documents

**Sources:** [qwen_agent/agents/fncall_agent.py:56-71]()

## Message Processing Pipeline

The agent system processes messages through multiple stages, from raw input to final response.

```mermaid
flowchart TD
    Input["User Input:<br/>List[Union[Dict, Message]]"]
    
    TypeConv["run() Type Conversion"]
    LangDetect["Language Detection"]
    SysMsg["System Message Injection"]
    
    RunImpl["_run() Implementation"]
    
    LLMCall["_call_llm()"]
    LLMPrep["LLM: _preprocess_messages()"]
    LLMExec["LLM: generate response"]
    LLMPost["LLM: _postprocess_messages()"]
    
    ToolDetect["_detect_tool()"]
    ToolExec{"Tool call<br/>detected?"}
    CallTool["_call_tool()"]
    AppendFn["Append FUNCTION message"]
    
    YieldResp["yield partial response"]
    CheckLoop{"num_llm_calls_available<br/>> 0?"}
    
    FinalResp["Final Response:<br/>List[Message]"]
    ReturnConv["Convert to dict if needed"]
    Output["Iterator[List[Message/Dict]]"]
    
    Input --> TypeConv
    TypeConv --> LangDetect
    LangDetect --> SysMsg
    SysMsg --> RunImpl
    
    RunImpl --> LLMCall
    LLMCall --> LLMPrep
    LLMPrep --> LLMExec
    LLMExec --> LLMPost
    LLMPost --> YieldResp
    
    YieldResp --> ToolDetect
    ToolDetect --> ToolExec
    
    ToolExec -->|Yes| CallTool
    CallTool --> AppendFn
    AppendFn --> YieldResp
    AppendFn --> CheckLoop
    
    ToolExec -->|No| FinalResp
    CheckLoop -->|Yes| LLMCall
    CheckLoop -->|No| FinalResp
    
    FinalResp --> ReturnConv
    ReturnConv --> Output
```

**Sources:** [qwen_agent/agent.py:78-132](), [qwen_agent/agent.py:134-148](), [qwen_agent/agents/fncall_agent.py:73-108]()

### Message Normalization

The `run()` method normalizes all incoming messages to `Message` objects:

**Handled Cases:**
1. Empty message list → sets return type to `'message'`
2. All dicts → returns dicts (preserves input format)
3. Mix of dicts and `Message` → converts all to `Message`, returns `Message`
4. All `Message` → returns `Message`

**Type Preservation Logic:**
```python
_return_message_type = 'dict'  # Default to dict output

if not messages:
    _return_message_type = 'message'
    
for msg in messages:
    if isinstance(msg, dict):
        new_messages.append(Message(**msg))
    else:
        new_messages.append(msg)
        _return_message_type = 'message'  # Fallback to Message if any Message input
```

**Sources:** [qwen_agent/agent.py:91-102]()

### System Message Handling

System messages are handled specially to ensure agent instructions are always present:

**Case 1: No System Message**
```python
# Insert system_message at index 0
if not new_messages or new_messages[0][ROLE] != SYSTEM:
    new_messages.insert(0, Message(role=SYSTEM, content=self.system_message))
```

**Case 2: Existing System Message**
```python
# Merge with existing system message
if new_messages[0][ROLE] == SYSTEM:
    if isinstance(new_messages[0][CONTENT], str):
        new_messages[0][CONTENT] = self.system_message + '\n\n' + new_messages[0][CONTENT]
    else:  # List of ContentItems
        new_messages[0][CONTENT] = [
            ContentItem(text=self.system_message + '\n\n')
        ] + new_messages[0][CONTENT]
```

**Sources:** [qwen_agent/agent.py:110-122]()

### Iteration Control

`FnCallAgent` and its subclasses use `MAX_LLM_CALL_PER_RUN` to prevent infinite loops:

**Default Value:** 8 iterations ([qwen_agent/settings.py]())

**Mechanism:**
```python
num_llm_calls_available = MAX_LLM_CALL_PER_RUN

while True and num_llm_calls_available > 0:
    num_llm_calls_available -= 1
    
    # Call LLM and tools
    # ...
    
    if not used_any_tool:
        break  # Exit if no tool calls
```

**Purpose:**
- Prevents infinite tool-calling loops
- Ensures bounded execution time
- Allows multiple reasoning-action cycles

**Sources:** [qwen_agent/agents/fncall_agent.py:75-108](), [qwen_agent/settings.py]()

## File Handling in Agents

Agents that support file-based operations extract files from messages and pass them to tools.

### File Extraction

`FnCallAgent._call_tool()` checks if a tool requires file access and extracts files from messages:

```python
if self.function_map[tool_name].file_access:
    # Extract files from all messages in the conversation
    files = extract_files_from_messages(kwargs['messages'], include_images=True)
    
    # Add system files from Memory agent
    files += self.mem.system_files
    
    # Pass files to tool
    return super()._call_tool(tool_name, tool_args, files=files, **kwargs)
```

**File Sources:**
1. **Message Content**: Files attached to user messages
2. **System Files**: Files managed by the `Memory` agent (`self.mem.system_files`)
3. **Images**: Optionally included with `include_images=True`

**Tools with File Access:**
- `CodeInterpreter`: Accesses uploaded files for code execution
- `DocParser`: Parses document files
- `Retrieval`: Performs RAG on document corpus
- Custom tools inheriting from `BaseToolWithFileAccess`

**Sources:** [qwen_agent/agents/fncall_agent.py:110-120](), [qwen_agent/utils/utils.py]() (for `extract_files_from_messages`)

---

This document provides an overview of the agent system architecture. For detailed information about specific agent types and their workflows, refer to the sub-pages:
- [Agent Base Classes](#2.1) - Deep dive into `Agent` and `BasicAgent`
- [Function-Calling Agents](#2.2) - `FnCallAgent` iteration loop and tool execution
- [Assistant & RAG System](#2.3) - Knowledge retrieval and RAG workflows
- [ReActChat Agent](#2.4) - ReAct prompting and text-based tool detection
- [Multi-Agent Coordination](#2.5) - `MultiAgentHub` and agent orchestration

---

