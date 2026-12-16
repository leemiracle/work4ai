<!-- source: DeepWiki mcp.deepwiki.com · repo NirDiamant/GenAI_Agents · page 2 Agent Frameworks · fetched 2026-11-13 -->

# Agent Frameworks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [all_agents_tutorials/research_team_autogen.ipynb](all_agents_tutorials/research_team_autogen.ipynb)
- [images/subscribe-button.svg](images/subscribe-button.svg)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This page provides an overview of the four core frameworks used throughout the repository: **LangGraph**, **PydanticAI**, **AutoGen**, and **Model Context Protocol (MCP)**. It explains the purpose of each framework, when to use them, and how they differ from one another. For detailed implementation guides for each framework, see their respective pages: [LangGraph Workflow System](#2.1), [PydanticAI Architecture](#2.2), [AutoGen Multi-Agent Framework](#2.3), and [Model Context Protocol](#2.4).

## Framework Overview

The repository employs four distinct frameworks, each optimized for different agent architectures and complexity levels:

### LangGraph
A workflow orchestration framework built on top of LangChain that models agent behavior as stateful directed graphs. Uses `StateGraph` objects with typed state dictionaries to manage multi-step processes with conditional routing between nodes.

**Primary Use Case**: Complex stateful workflows requiring multiple processing steps, conditional logic, and iterative refinement (e.g., car buyer agent, contract analysis, project management).

### PydanticAI
A type-safe agent framework that leverages Pydantic for structured outputs and dependency injection. Uses the `Agent` class with `RunContext` for tool execution and validation.

**Primary Use Case**: Simple conversational agents and data analysis tasks requiring strong type safety and minimal complexity (e.g., Q&A agents, basic data analysis).

### AutoGen
A multi-agent collaboration framework that enables autonomous agent conversations through group chat patterns. Uses `AssistantAgent`, `UserProxyAgent`, and `GroupChatManager` for coordinating specialized agents.

**Primary Use Case**: Collaborative multi-agent systems where specialized agents need to communicate and coordinate (e.g., research teams, software development teams).

### Model Context Protocol (MCP)
An open protocol that standardizes how AI models connect to external data sources and tools. Uses server-client architecture with `FastMCP` for server implementation and standardized tool registration.

**Primary Use Case**: Providing standardized context and tool access to agents across different implementations, enabling interoperability (e.g., journalism assistant, contract analysis).

**Sources**: [README.md:1-203](), [README.md:180-203]()

## Framework Comparison Matrix

The following table summarizes when to use each framework based on key characteristics:

| **Characteristic** | **LangGraph** | **PydanticAI** | **AutoGen** | **MCP** |
|-------------------|---------------|----------------|-------------|---------|
| **Complexity Level** | High | Low | Medium-High | N/A (Protocol) |
| **State Management** | Explicit (`TypedDict`) | Implicit (`RunContext`) | Shared context | Server-managed |
| **Execution Pattern** | Sequential nodes + routing | Direct tool calls | Turn-based chat | Request-response |
| **Best For** | Multi-step workflows | Simple agents | Agent collaboration | Context provision |
| **Type Safety** | Optional (Pydantic models) | Strong (Pydantic native) | Configuration-based | Schema-defined |
| **Typical Agent Count** | 1 (with multiple nodes) | 1 | 3-10 | N/A |
| **Learning Curve** | Steep | Gentle | Moderate | Moderate |
| **Code Examples** | Car buyer, ClauseAI | Simple conversational | Research team | MCP tutorial |

**Sources**: [README.md:100-147]()

## Framework Architecture Relationships

```mermaid
graph TB
    subgraph "Framework Layer"
        LangChain["LangChain<br/>Base Orchestration"]
        LangGraph["LangGraph<br/>StateGraph workflow"]
        PydanticAI["PydanticAI<br/>Agent class"]
        AutoGen["AutoGen<br/>GroupChat pattern"]
        MCP["MCP<br/>FastMCP server"]
    end
    
    subgraph "Implementation Layer"
        SimpleAgents["Simple Agents<br/>simple_conversational_agent.ipynb<br/>simple_data_analysis_agent_notebook.ipynb"]
        ComplexWorkflows["Complex Workflows<br/>car_buyer_agent_langgraph.ipynb<br/>ClauseAI.ipynb<br/>project_manager_assistant_agent.ipynb"]
        MultiAgent["Multi-Agent Systems<br/>research_team_autogen.ipynb<br/>database_discovery_fleet.ipynb"]
        ProtocolBased["Protocol-Based<br/>mcp-tutorial.ipynb<br/>journalism_focused_ai_assistant_langgraph.ipynb"]
    end
    
    subgraph "LLM Provider Layer"
        OpenAI["OpenAI<br/>GPT-4o, GPT-4o-mini"]
        Azure["Azure OpenAI<br/>Enterprise API"]
    end
    
    LangChain --> LangGraph
    LangChain --> SimpleAgents
    LangGraph --> ComplexWorkflows
    PydanticAI --> SimpleAgents
    AutoGen --> MultiAgent
    MCP --> ProtocolBased
    
    SimpleAgents --> OpenAI
    ComplexWorkflows --> OpenAI
    ComplexWorkflows --> Azure
    MultiAgent --> OpenAI
    MultiAgent --> Azure
    ProtocolBased --> OpenAI
```

**Framework Inheritance and Dependencies**

This diagram illustrates how frameworks relate to each other and to concrete implementations. LangGraph extends LangChain's capabilities, while PydanticAI and AutoGen are independent frameworks. MCP operates as a protocol layer that can be used with any framework.

**Sources**: [README.md:152-179](), [requirements.txt:34-42]()

## Code Entity Mapping: Frameworks to Classes

```mermaid
graph LR
    subgraph "LangGraph Code Entities"
        StateGraph["StateGraph"]
        TypedDict["TypedDict<br/>state objects"]
        add_node["add_node()"]
        add_edge["add_edge()"]
        add_conditional_edges["add_conditional_edges()"]
        compile["compile()"]
    end
    
    subgraph "PydanticAI Code Entities"
        Agent["Agent<br/>from pydantic_ai"]
        RunContext["RunContext"]
        tool_decorator["@agent.tool<br/>decorator"]
        run_sync["run_sync()"]
    end
    
    subgraph "AutoGen Code Entities"
        AssistantAgent["AssistantAgent"]
        UserProxyAgent["UserProxyAgent"]
        GroupChat["GroupChat"]
        GroupChatManager["GroupChatManager"]
        allowed_transitions["allowed_or_disallowed_<br/>speaker_transitions"]
    end
    
    subgraph "MCP Code Entities"
        FastMCP["FastMCP<br/>server class"]
        tool_mcp["@mcp.tool()<br/>decorator"]
        MCPClient["MCP Client"]
        get_available_tools["get_available_tools()"]
    end
    
    StateGraph --> add_node
    StateGraph --> add_edge
    StateGraph --> add_conditional_edges
    StateGraph --> compile
    TypedDict --> StateGraph
    
    Agent --> tool_decorator
    Agent --> run_sync
    RunContext --> tool_decorator
    
    GroupChat --> AssistantAgent
    GroupChat --> UserProxyAgent
    GroupChat --> allowed_transitions
    GroupChatManager --> GroupChat
    
    FastMCP --> tool_mcp
    MCPClient --> get_available_tools
```

**Key Code Entities by Framework**

This diagram maps high-level framework concepts to specific classes, decorators, and methods used in the codebase. These are the primary touchpoints developers interact with when building agents.

**Sources**: [README.md:183-189](), [research_team_autogen.ipynb:88-255]()

## Implementation File Patterns

```mermaid
graph TB
    subgraph "LangGraph Pattern Files"
        lg1["car_buyer_agent_langgraph.ipynb<br/>Uses: StateGraph, add_node, compile"]
        lg2["ClauseAI.ipynb<br/>Uses: StateGraph, TypedDict state"]
        lg3["project_manager_assistant_agent.ipynb<br/>Uses: StateGraph, conditional_edges"]
    end
    
    subgraph "PydanticAI Pattern Files"
        pa1["simple_conversational_agent-pydanticai.ipynb<br/>Uses: Agent, RunContext"]
        pa2["simple_data_analysis_agent_notebook-pydanticai.ipynb<br/>Uses: Agent.tool decorator"]
    end
    
    subgraph "AutoGen Pattern Files"
        ag1["research_team_autogen.ipynb<br/>Uses: GroupChat, AssistantAgent"]
        ag2["Uses: allowed_speaker_transitions<br/>GroupChatManager"]
    end
    
    subgraph "MCP Pattern Files"
        mcp1["mcp-tutorial.ipynb<br/>Uses: FastMCP, tool decorator"]
        mcp2["journalism_focused_ai_assistant_langgraph.ipynb<br/>Uses: MCP + LangGraph integration"]
    end
    
    lg1 --> LangGraphFramework["LangGraph Framework<br/>from langgraph.graph import StateGraph"]
    lg2 --> LangGraphFramework
    lg3 --> LangGraphFramework
    
    pa1 --> PydanticAIFramework["PydanticAI Framework<br/>from pydantic_ai import Agent"]
    pa2 --> PydanticAIFramework
    
    ag1 --> AutoGenFramework["AutoGen Framework<br/>from autogen.agentchat import GroupChat"]
    ag2 --> AutoGenFramework
    
    mcp1 --> MCPFramework["MCP Framework<br/>from mcp import FastMCP"]
    mcp2 --> MCPFramework
```

**File-to-Framework Mappings**

This diagram bridges specific notebook implementations to their underlying framework imports and patterns, helping developers locate reference implementations for each framework.

**Sources**: [README.md:152-179](), [research_team_autogen.ipynb:88-89]()

## Decision Guide: Choosing the Right Framework

### Use LangGraph When:
- Your agent needs **multiple sequential processing steps** (e.g., research → analyze → generate → review)
- You require **conditional routing** between steps based on intermediate results
- The workflow benefits from **explicit state management** with typed dictionaries
- You need **iterative refinement** loops (e.g., self-reflection, quality improvement)
- Example implementations: [all_agents_tutorials/car_buyer_agent_langgraph.ipynb](), [all_agents_tutorials/ClauseAI.ipynb]()

### Use PydanticAI When:
- Your agent is **simple and conversational** with direct Q&A patterns
- You need **strong type safety** with Pydantic validation
- The task is straightforward: input → processing → output (no complex branching)
- You want **minimal boilerplate** and fast development
- Example implementations: [all_agents_tutorials/simple_conversational_agent-pydanticai.ipynb](), [all_agents_tutorials/simple_data_analysis_agent_notebook-pydanticai.ipynb]()

### Use AutoGen When:
- You need **multiple specialized agents** to collaborate on a task
- The problem benefits from **role-based division of labor** (planner, developer, executor, QA)
- Agents should **communicate autonomously** through structured conversations
- You want **built-in speaker management** with allowed transitions
- Example implementations: [all_agents_tutorials/research_team_autogen.ipynb]()

### Use MCP When:
- You need **standardized tool and context provision** across multiple agents
- Your agent requires **external data sources** with consistent access patterns
- You want **interoperability** between different agent implementations
- You're building **reusable context servers** for multiple use cases
- Example implementations: [all_agents_tutorials/mcp-tutorial.ipynb]()

**Sources**: [README.md:100-147](), [README.md:183-203]()

## Framework Configuration Patterns

### LangGraph Configuration
```python
# Import pattern from codebase
from langgraph.graph import StateGraph
from typing import TypedDict

# State definition
class AgentState(TypedDict):
    input: str
    result: str
    
# Graph construction
workflow = StateGraph(AgentState)
workflow.add_node("process", process_node)
workflow.add_edge("process", END)
graph = workflow.compile()
```

### PydanticAI Configuration
```python
# Import pattern from codebase
from pydantic_ai import Agent, RunContext

# Agent instantiation
agent = Agent('openai:gpt-4o-mini')

@agent.tool
def example_tool(ctx: RunContext[str], query: str) -> str:
    return "result"
```

### AutoGen Configuration
```python
# Import pattern from codebase
from autogen.agentchat import AssistantAgent, GroupChat, GroupChatManager

# Agent configuration with LLM config
config = {
    "config_list": [{"model": "gpt-4o", "api_key": "..."}],
    "temperature": 0
}

planner = AssistantAgent(name="Planner", llm_config=config)
manager = GroupChatManager(groupchat=GroupChat(...))
```

### MCP Configuration
```python
# Import pattern from codebase
from mcp import FastMCP

# Server instantiation
mcp = FastMCP("server_name")

@mcp.tool()
def example_tool(param: str) -> str:
    return "result"
```

**Sources**: [README.md:183-189](), [research_team_autogen.ipynb:88-255]()

## Integration Dependencies

The following table shows required packages for each framework:

| **Framework** | **Core Package** | **Version** | **Additional Dependencies** |
|--------------|------------------|-------------|----------------------------|
| LangGraph | `langgraph` | 0.2.18 | `langchain-core`, `langchain-openai` |
| LangChain | `langchain` | 0.2.16 | `langchain-community`, `langchain-text-splitters` |
| PydanticAI | `pydantic` | 2.8.2 | `pydantic_core`, `openai` |
| AutoGen | `autogen` | 0.3.0 | `openai`, standalone |
| MCP | `mcp` | N/A | Framework agnostic |

All frameworks in this repository integrate with OpenAI's models through either direct API calls or the `openai` package (version 1.43.0).

**Sources**: [requirements.txt:34-88]()

## Common Integration Patterns

### LangGraph + MCP
LangGraph workflows can integrate MCP servers as external tools within graph nodes, combining stateful orchestration with standardized context provision. Example: journalism assistant uses MCP for fact-checking within a LangGraph workflow.

### LangChain + LangGraph
LangGraph extends LangChain, so LangChain tools and components (chains, retrievers, embeddings) can be used within LangGraph nodes. This enables RAG patterns and tool calling within stateful workflows.

### AutoGen + External Tools
AutoGen agents can be configured with custom functions and tools through their `code_execution_config`, enabling integration with external APIs and services while maintaining group chat coordination.

### Multi-Framework Architecture
Some complex agents combine frameworks: e.g., a LangGraph workflow might delegate subtasks to PydanticAI agents for type-safe processing, or use AutoGen for collaborative portions of a larger workflow.

**Sources**: [README.md:193-203](), [README.md:291-300]()

## Summary

This repository demonstrates four distinct approaches to agent development, each optimized for different patterns:

- **LangGraph** for complex stateful workflows with explicit control flow
- **PydanticAI** for simple, type-safe agents with minimal overhead  
- **AutoGen** for multi-agent collaboration with structured communication
- **MCP** for standardized context and tool provision across implementations

The choice of framework fundamentally shapes agent architecture, development complexity, and maintainability. For detailed implementation guides, refer to the framework-specific pages: [LangGraph](#2.1), [PydanticAI](#2.2), [AutoGen](#2.3), and [MCP](#2.4).

**Sources**: [README.md:1-203]()

---

