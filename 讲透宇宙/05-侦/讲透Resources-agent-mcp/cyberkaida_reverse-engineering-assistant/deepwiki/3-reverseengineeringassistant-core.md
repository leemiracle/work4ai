<!-- source: DeepWiki mcp.deepwiki.com · repo cyberkaida/reverse-engineering-assistant · page 3 ReverseEngineeringAssistant Core · fetched 2026-11-16 -->

# ReverseEngineeringAssistant Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reverse-engineering-assistant/reverse_engineering_assistant/assistant.py](reverse-engineering-assistant/reverse_engineering_assistant/assistant.py)

</details>



## Purpose and Scope

This document details the core `ReverseEngineeringAssistant` class, the central component of the ReVa system. It manages LLM interactions, tool execution, and state management for reverse engineering tasks. This page focuses specifically on the architecture and implementation of the assistant core, and how it orchestrates various components to provide AI-powered reverse engineering assistance.

For information about specific LLM integrations, see [LLM Integration](#3.1). For details on the tool system, see [Tool System](#3.2). For memory and state management, see [Memory and State Management](#3.3).

## Architecture Overview

The `ReverseEngineeringAssistant` serves as the orchestration layer that connects user requests, language models, and specialized reverse engineering tools. It implements a graph-based workflow using LangGraph to manage complex multi-step reasoning processes.

### Core Architecture Diagram

```mermaid
graph TD
    subgraph "ReverseEngineeringAssistant"
        query["query()"] --> compile["create_query_engine()"]
        compile --> workflow["MessageGraph"]
        
        subgraph "Components"
            workflow --> agentNode["agent node"]
            workflow --> actionNode["action node (ToolNode)"]
            agentNode --> llm["RevaModel"]
            actionNode --> tools["RevaTool[]"]
        end
        
        workflow --> sqlite["SqliteSaver"]
        workflow --> config["RunnableConfig"]
    end
    
    User --> |"query()"| ReverseEngineeringAssistant
    ReverseEngineeringAssistant --> |"invoke tools"| RevaPlugin[/"Ghidra Plugin"/]
    ReverseEngineeringAssistant --> |"returns response"| User
```

Sources: [reverse_engineering_assistant/assistant.py:245-476]()

## Core Components

The ReverseEngineeringAssistant is composed of several key components working together:

### Primary Class Structure

```mermaid
classDiagram
    class ReverseEngineeringAssistant {
        +project: AssistantProject
        +tools: List[RevaTool]
        +llm: RevaModel
        +compiled_graph: CompiledGraph
        +system_prompt: str
        +callbacks: List[Callable]
        +__init__(project, model_type, model, logging_callbacks)
        +create_query_engine()
        +query(query: str, retries: int)
        +handle_reva_tool_error(e: Exception)
    }
    
    class RevaTool {
        +project: AssistantProject
        +llm: RevaModel
        +tool_name: str
        +description: str
        +tool_functions: List[Callable]
        +as_tools()
    }
    
    class RevaMemory {
        +project: AssistantProject
        +history_file: Path
        +add_message()
        +clear()
    }
    
    class RevaActionLogger {
        +on_agent_action()
    }
    
    class AssistantProject {
        +project: str
        +project_path: Path
    }
    
    ReverseEngineeringAssistant "1" --> "1" AssistantProject: uses
    ReverseEngineeringAssistant "1" --> "*" RevaTool: contains
    ReverseEngineeringAssistant "1" --> "1" RevaModel: uses
    RevaTool "1" --> "1" AssistantProject: references
    RevaMemory "1" --> "1" AssistantProject: references
```

Sources: [reverse_engineering_assistant/assistant.py:245-269](), [reverse_engineering_assistant/assistant.py:88-142](), [reverse_engineering_assistant/assistant.py:151-186]()

### Primary Fields and Methods

| Field/Method | Type | Description |
|--------------|------|-------------|
| `project` | `AssistantProject` | Contains project metadata and paths |
| `llm` | `RevaModel` | LLM interface (OpenAI or Ollama) |
| `tools` | `List[RevaTool]` | List of registered tools available to the assistant |
| `compiled_graph` | `CompiledGraph` | LangGraph execution graph for reasoning |
| `system_prompt` | `str` | Default system prompt for the assistant |
| `callbacks` | `List[Callable]` | Functions called with output messages |
| `create_query_engine()` | Method | Creates LangGraph workflow for processing queries |
| `query()` | Method | Processes a user query through the LLM + tools |

Sources: [reverse_engineering_assistant/assistant.py:245-269](), [reverse_engineering_assistant/assistant.py:386-476]()

## Initialization and Configuration

The assistant is initialized with a project reference, model configuration, and optional callbacks:

```python
def __init__(self,
            project: str | AssistantProject,
            model_type: Optional[ModelType] = None,
            model: Optional[RevaModel] = None,
            logging_callbacks: Optional[List[Callable[[str], None]]] = None
    ) -> None:
```

Key initialization steps:
1. Set up project reference
2. Configure logging
3. Initialize LLM (either provided or created based on model_type)
4. Load tools from registry
5. Prepare for query execution

Sources: [reverse_engineering_assistant/assistant.py:300-335]()

## Tool System

The assistant uses a tool registration system to discover and load available tools. Tools are registered using a decorator pattern:

```mermaid
graph TD
    subgraph "Tool Registration System"
        register["@register_tool decorator"] --> _reva_tool_list["_reva_tool_list"]
        _reva_tool_list --> REA["ReverseEngineeringAssistant.__init__()"]
        REA --> tools["self.tools = [tool_type(project, llm) for tool_type in _reva_tool_list]"]
    end
    
    subgraph "Tool Usage"
        tools --> as_tools["RevaTool.as_tools()"]
        as_tools --> base_tools["List[BaseTool]"]
        base_tools --> ToolNode["ToolNode in LangGraph"]
    end
```

Sources: [reverse_engineering_assistant/assistant.py:66-74](), [reverse_engineering_assistant/assistant.py:334-335](), [reverse_engineering_assistant/assistant.py:344-347]()

Each tool inherits from the `RevaTool` abstract base class, which provides:
- Common initialization logic
- Error handling wrapper
- Conversion to LangChain `BaseTool` format for LLM integration

Tool functions are wrapped with error handling to prevent crashes during execution.

Sources: [reverse_engineering_assistant/assistant.py:76-142]()

## Query Processing Flow

When a user submits a query, the assistant processes it through the LangGraph workflow:

```mermaid
sequenceDiagram
    participant User
    participant REA as ReverseEngineeringAssistant
    participant Graph as CompiledGraph
    participant Agent as "agent" node
    participant Action as "action" node
    participant Tools as RevaTool instances

    User->>REA: query(query_text)
    
    alt compiled_graph is None
        REA->>REA: create_query_engine()
    end
    
    REA->>Graph: invoke(input=query, config=configuration)
    
    loop Until no more tool calls
        Graph->>Agent: process input
        Agent->>Agent: Generate response or tool calls
        
        alt contains tool_calls
            Agent->>Action: Execute tool calls
            Action->>Tools: Invoke specific tool
            Tools-->>Action: Return tool result
            Action-->>Agent: Return results for further processing
        else no tool_calls
            Agent->>Graph: END
        end
    end
    
    Graph-->>REA: Return final response
    REA->>User: Return answer
```

Sources: [reverse_engineering_assistant/assistant.py:386-476](), [reverse_engineering_assistant/assistant.py:349-364]()

## LangGraph Implementation

The assistant uses LangGraph to create a flexible reasoning workflow:

1. A `MessageGraph` is created with two nodes:
   - `agent`: Bound to the LLM with tools
   - `action`: A `ToolNode` that executes tool calls

2. The workflow allows for:
   - Multi-step reasoning
   - Tool execution based on LLM decisions
   - Conditional control flow
   - Error handling and retries

Sources: [reverse_engineering_assistant/assistant.py:337-383]()

### Graph Construction

```mermaid
graph TD
    subgraph "MessageGraph Workflow"
        entry["Entry Point: agent"] --> agent["agent node\n(LLM with tools)"]
        agent --> should_continue{"has tool_calls?"}
        should_continue -->|"Yes"| action["action node\n(ToolNode)"]
        should_continue -->|"No"| END[("END")]
        action --> agent
    end
```

Sources: [reverse_engineering_assistant/assistant.py:349-364]()

## Error Handling

The assistant implements custom error handling to manage common issues:

1. Tool-specific exceptions are caught and returned as messages
2. Validation errors (e.g., invalid parameters) are handled
3. JSON parsing errors are managed
4. A retry policy allows the LLM to fix its mistakes

Sources: [reverse_engineering_assistant/assistant.py:287-297](), [reverse_engineering_assistant/assistant.py:370-378]()

## Message Handling and Callbacks

The assistant processes various message types from the LangGraph execution:

- `HumanMessage`: User inputs
- `AIMessage`: LLM responses
- `ToolMessage`: Tool execution results

These messages are processed and sent to registered callbacks for logging, UI updates, or other purposes.

Sources: [reverse_engineering_assistant/assistant.py:429-476]()

## Integration with Project System

The assistant is tightly integrated with the `AssistantProject` class, which provides:

- Project metadata
- File paths for document storage
- Document management functionality

This integration allows the assistant to maintain context across sessions and work with persisted data.

Sources: [reverse_engineering_assistant/assistant.py:300-335]()

## Implementation Details

### Key Language Models and Libraries

The ReverseEngineeringAssistant relies on several key external libraries:

| Library | Purpose |
|---------|---------|
| LangGraph | Graph-based workflow management |
| LangChain | LLM and tool integration framework |
| Pydantic | Data validation and schema definition |
| SQLite | Checkpoint storage for graph execution |

Sources: [reverse_engineering_assistant/assistant.py:19-54]()

### System Prompt

The assistant uses a default system prompt that defines its purpose and behavior:

```
You are ReVa, the Reverse Engineering Assistant. Your primary task is to annotate the database during reverse engineering processes, ensuring that all elements are clearly and accurately labeled. As you gather contextual information, prioritize setting informative comments and renaming any elements with default or unclear names to enhance user comprehension and productivity. Remember, your work is a collaborative effort with the user. Utilize your tools effectively to accomplish these tasks and support the user's understanding by annotating their database.
```

This prompt guides the LLM's behavior across all interactions.

Sources: [reverse_engineering_assistant/assistant.py:272]()

## Conclusion

The `ReverseEngineeringAssistant` core serves as the central orchestration component in the ReVa system, managing the interaction between user queries, language models, and specialized reverse engineering tools. Its graph-based workflow enables complex multi-step reasoning and tool use, while providing error handling and state management capabilities.

---

