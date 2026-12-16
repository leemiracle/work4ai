# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [all_agents_tutorials/research_team_autogen.ipynb](all_agents_tutorials/research_team_autogen.ipynb)
- [images/subscribe-button.svg](images/subscribe-button.svg)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

The GenAI Agents repository is a comprehensive educational resource for learning to build, implement, and deploy Generative AI agents. It provides a progression from foundational conversational bots to advanced multi-agent systems, covering 45+ distinct agent implementations across business, educational, creative, and analysis domains.

This page provides a high-level orientation to the repository's structure, organization, and contents. For detailed information about specific frameworks, see [Agent Frameworks](#2). For architectural patterns used throughout the repository, see [Agent Architecture Patterns](#3). For individual agent implementations, refer to sections [4](#4) through [7](#7).

**Sources:** [README.md:10-66]()

## Repository Organization

The repository is organized into a single directory containing all tutorials and implementations:

```mermaid
graph TB
    Root["GenAI_Agents/"]
    
    AllAgents["all_agents_tutorials/"]
    Images["images/"]
    Docs["Documentation Files"]
    
    Root --> AllAgents
    Root --> Images
    Root --> Docs
    
    AllAgents --> Beginner["Beginner Agents<br/>simple_conversational_agent.ipynb<br/>simple_question_answering_agent.ipynb<br/>simple_data_analysis_agent_notebook.ipynb"]
    AllAgents --> Framework["Framework Tutorials<br/>langgraph-tutorial.ipynb<br/>mcp-tutorial.ipynb"]
    AllAgents --> Business["Business Agents<br/>project_manager_assistant_agent.ipynb<br/>ClauseAI.ipynb<br/>e2e_testing_agent.ipynb<br/>customer_support_agent_langgraph.ipynb"]
    AllAgents --> Educational["Educational Agents<br/>Academic_Task_Learning_Agent_LangGraph.ipynb<br/>scientific_paper_agent_langgraph.ipynb<br/>chiron_learning_agent_langgraph.ipynb"]
    AllAgents --> MultiAgent["Multi-Agent Systems<br/>research_team_autogen.ipynb<br/>database_discovery_fleet.ipynb<br/>murder_mystery_agent_langgraph.ipynb"]
    AllAgents --> Analysis["Analysis Agents<br/>memory_enhanced_conversational_agent.ipynb<br/>systematic_review_of_scientific_articles.ipynb<br/>sales_call_analyzer_agent.ipynb"]
    
    Docs --> README["README.md"]
    Docs --> Contributing["CONTRIBUTING.md"]
    Docs --> Requirements["requirements.txt"]
```

All agent implementations are self-contained Jupyter notebooks in the `all_agents_tutorials/` directory, with each notebook providing complete, executable examples.

**Sources:** [README.md:96-147]()

## Learning Progression

The repository provides a structured learning path from foundational concepts to advanced architectures:

| Level | Category | Example Implementations | Key Learning Outcomes |
|-------|----------|------------------------|----------------------|
| **Beginner** | Simple Agents | `simple_conversational_agent.ipynb`<br/>`simple_question_answering_agent.ipynb`<br/>`simple_data_analysis_agent_notebook.ipynb` | Context management, prompt templates, basic tool usage |
| **Framework** | Core Patterns | `langgraph-tutorial.ipynb`<br/>`mcp-tutorial.ipynb` | State graphs, workflow orchestration, external integrations |
| **Intermediate** | Task-Specific | `project_manager_assistant_agent.ipynb`<br/>`journalism_focused_ai_assistant_langgraph.ipynb`<br/>`car_buyer_agent_langgraph.ipynb` | Complex workflows, domain-specific logic, web automation |
| **Advanced** | Multi-Agent | `research_team_autogen.ipynb`<br/>`database_discovery_fleet.ipynb` | Agent coordination, group chat, role distribution |

**Sources:** [README.md:150-179]()

## Framework Ecosystem

The repository leverages four primary frameworks, each serving distinct architectural purposes:

```mermaid
graph LR
    subgraph "Framework Layer"
        LangChain["LangChain<br/>orchestration & chains"]
        LangGraph["LangGraph<br/>StateGraph workflows"]
        AutoGen["AutoGen<br/>GroupChat & agents"]
        PydanticAI["PydanticAI<br/>Agent class & type safety"]
    end
    
    subgraph "LLM Providers"
        OpenAI["OpenAI<br/>GPT-4o, GPT-4o-mini"]
        Azure["Azure OpenAI"]
    end
    
    subgraph "External Services"
        Tavily["Tavily Search"]
        NewsAPI["NewsAPI"]
        Pinecone["Pinecone Vector Store"]
        DuckDuckGo["DuckDuckGo Search"]
    end
    
    subgraph "Development Tools"
        Playwright["Playwright<br/>Browser automation"]
        BeautifulSoup["BeautifulSoup<br/>HTML parsing"]
        Pandas["Pandas & NumPy<br/>Data processing"]
    end
    
    LangChain --> OpenAI
    LangGraph --> OpenAI
    LangGraph --> Azure
    AutoGen --> OpenAI
    AutoGen --> Azure
    PydanticAI --> OpenAI
    
    LangGraph --> Tavily
    LangGraph --> NewsAPI
    LangGraph --> Pinecone
    LangChain --> DuckDuckGo
    
    LangGraph --> Playwright
    LangGraph --> BeautifulSoup
    LangChain --> Pandas
    PydanticAI --> Pandas
```

### Framework Selection Guide

- **LangChain**: Base orchestration for simple linear workflows. Used in `simple_conversational_agent.ipynb`, `memory_enhanced_conversational_agent.ipynb`, `task_oriented_agent.ipynb`
- **LangGraph**: Complex stateful workflows with conditional routing. Used in most intermediate/advanced agents (see section [2.1](#2.1))
- **AutoGen**: Multi-agent collaboration with group chat coordination. Used in `research_team_autogen.ipynb` (see section [2.3](#2.3))
- **PydanticAI**: Type-safe agent construction with strong validation. Used in `simple_conversational_agent-pydanticai.ipynb`, `simple_data_analysis_agent_notebook-pydanticai.ipynb`

**Sources:** [README.md:34-39](), [requirements.txt:34-42]()

## Agent Categories and Implementation Overview

The repository contains 45 distinct agent implementations organized by domain and complexity:

### Core Implementation Patterns

```mermaid
graph TB
    subgraph "Simple Agent Pattern"
        SimpleUser["User Input"] --> SimpleAgent["Agent: direct LLM call<br/>Classes: Agent, RunContext"]
        SimpleAgent --> SimpleTools["Optional: @agent.tool_plain"]
        SimpleTools --> SimpleAgent
        SimpleAgent --> SimpleOutput["Response"]
    end
    
    subgraph "LangGraph StateGraph Pattern"
        StateUser["User Input"] --> StateObj["State: TypedDict<br/>class AgentState(TypedDict)"]
        StateObj --> Node1["Node: process_input()"]
        Node1 --> StateObj
        StateObj --> Node2["Node: analyze()"]
        Node2 --> StateObj
        StateObj --> Router["Conditional:<br/>should_continue()"]
        Router --> Node3["Node: execute()"]
        Router --> StateOutput["END"]
        Node3 --> StateObj
    end
    
    subgraph "AutoGen GroupChat Pattern"
        GroupUser["Task"] --> Manager["GroupChatManager<br/>system_message"]
        Manager --> Agent1["UserProxyAgent:<br/>Admin"]
        Manager --> Agent2["AssistantAgent:<br/>Planner"]
        Manager --> Agent3["AssistantAgent:<br/>Developer"]
        Agent1 --> Manager
        Agent2 --> Manager
        Agent3 --> Manager
        Manager --> GroupOutput["Result"]
    end
```

**Sources:** [README.md:100-147](), [all_agents_tutorials/research_team_autogen.ipynb:136-219]()

### Category Distribution

| # | Category | Count | Key Features | Example Notebooks |
|---|----------|-------|--------------|-------------------|
| 1 | **Beginner** | 3 | Context management, basic chains | `simple_conversational_agent.ipynb` |
| 2 | **Framework** | 2 | Core architecture patterns | `langgraph-tutorial.ipynb` |
| 3 | **Educational** | 3 | Academic planning, research | `Academic_Task_Learning_Agent_LangGraph.ipynb` |
| 4 | **Business** | 6 | Task automation, analysis | `project_manager_assistant_agent.ipynb` |
| 5 | **Creative** | 6 | Content generation, multimedia | `gif_animation_generator_langgraph.ipynb` |
| 6 | **Analysis** | 11 | Data processing, research | `memory_enhanced_conversational_agent.ipynb` |
| 7 | **News** | 5 | Information aggregation | `journalism_focused_ai_assistant_langgraph.ipynb` |
| 8 | **Shopping** | 2 | Product search, comparison | `car_buyer_agent_langgraph.ipynb` |
| 9 | **Task Management** | 2 | Workflow optimization | `taskifier.ipynb` |
| 10 | **QA** | 3 | Testing, compliance | `graph_inspector_system_langgraph.ipynb` |
| 11 | **Advanced** | 1 | Complex RAG systems | External repository |

**Sources:** [README.md:100-147]()

## Technology Stack

### Core Dependencies

The repository requires the following primary dependencies:

```python
# Core frameworks (from requirements.txt)
langchain==0.2.16
langchain-community==0.2.16
langchain-core==0.2.38
langchain-openai==0.1.23
langgraph==0.2.18
langgraph-checkpoint==1.0.9
autogen==0.3.0
pydantic==2.8.2

# LLM providers
openai==1.43.0

# Supporting libraries
langchain-text-splitters==0.2.4
langsmith==0.1.114
```

### External Service Integration

Agents integrate with external services for enhanced capabilities:

- **Search**: `Tavily Search`, `DuckDuckGo` via `duckduckgo_search==6.2.13`
- **Vector Storage**: `Pinecone` for semantic search in `ClauseAI.ipynb`
- **News**: `NewsAPI` for article retrieval in `news_tldr_langgraph.ipynb`
- **Web Automation**: `Playwright` for browser control in `car_buyer_agent_langgraph.ipynb`, `e2e_testing_agent.ipynb`
- **Document Processing**: `BeautifulSoup`, `PyMuPDF` for parsing

**Sources:** [requirements.txt:1-89]()

## Getting Started

### Prerequisites

- Python >= 3.8 (AutoGen requirement)
- OpenAI API key or Azure OpenAI credentials
- Docker (for code execution in AutoGen agents)

### Recommended Learning Path

1. **Start with Framework Tutorial**: Begin with [langgraph-tutorial.ipynb]() to understand `StateGraph` architecture
2. **Simple Agents**: Progress through `simple_conversational_agent.ipynb` and `simple_data_analysis_agent_notebook.ipynb`
3. **Task-Specific Agents**: Explore domain-specific implementations like `project_manager_assistant_agent.ipynb`
4. **Multi-Agent Systems**: Study collaborative patterns in `research_team_autogen.ipynb`

### Environment Setup

```python
# Required environment variables (referenced throughout notebooks)
OPENAI_API_KEY=your_openai_key
AZURE_OPENAI_KEY=your_azure_key  # if using Azure
AZURE_OAI_ENDPOINT=your_endpoint
```

**Sources:** [README.md:56-61](), [all_agents_tutorials/research_team_autogen.ipynb:84-104]()

## Repository Architecture: File Structure

```mermaid
graph TB
    subgraph "Entry Points"
        README["README.md<br/>Repository hub & catalog"]
        CONTRIB["CONTRIBUTING.md<br/>Contribution guidelines"]
    end
    
    subgraph "Implementation Directory"
        AllTutorials["all_agents_tutorials/"]
        
        Notebooks["*.ipynb files<br/>45+ self-contained tutorials"]
        
        PydanticVariants["-pydanticai.ipynb<br/>Framework alternatives"]
    end
    
    subgraph "Configuration"
        Reqs["requirements.txt<br/>Python dependencies"]
        DotEnv[".env<br/>API keys (not tracked)"]
    end
    
    subgraph "Assets"
        ImgDir["images/<br/>Documentation assets"]
    end
    
    README --> AllTutorials
    AllTutorials --> Notebooks
    AllTutorials --> PydanticVariants
    
    Notebooks --> Reqs
    
    style README fill:#f9f9f9
    style AllTutorials fill:#f9f9f9
```

Each notebook in `all_agents_tutorials/` is structured as:
1. **Overview section**: Motivation and key components
2. **Dependencies**: Pip install commands
3. **Configuration**: API setup with `python-dotenv`
4. **Implementation**: Complete working code
5. **Execution**: Runnable examples

**Sources:** [README.md:1-89](), [all_agents_tutorials/research_team_autogen.ipynb:1-62]()

## Community and Contributions

The repository is community-driven with active engagement channels:

- **Reddit**: Educational AI subreddit for discussions
- **Discord**: GenAI Agents community server
- **GitHub Sponsors**: Funding for continued development
- **Newsletter**: DiamantAI Substack for updates

Contribution guidelines are documented in `CONTRIBUTING.md` (see section [10](#10) for detailed contribution workflow).

**Sources:** [README.md:67-86]()

---

# Page: Agent Frameworks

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

# Page: LangGraph Workflow System

# LangGraph Workflow System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [all_agents_tutorials/car_buyer_agent_langgraph.ipynb](all_agents_tutorials/car_buyer_agent_langgraph.ipynb)
- [all_agents_tutorials/langgraph-tutorial.ipynb](all_agents_tutorials/langgraph-tutorial.ipynb)
- [all_agents_tutorials/news_tldr_langgraph.ipynb](all_agents_tutorials/news_tldr_langgraph.ipynb)
- [images/car_buyer_agent_langgraph.png](images/car_buyer_agent_langgraph.png)

</details>



This page provides a detailed explanation of the LangGraph workflow system, a framework for creating structured, state-based agent workflows. LangGraph enables developers to define complex conversational agents by organizing functions into directed graphs, where each node processes input, updates state, and determines the next execution step.

For information about specific agent implementations using LangGraph, see [Task-Specific Agents](#4) and [Multi-Agent Systems](#5).

## Overview of LangGraph

LangGraph is a framework built on LangChain that enables stateful, multi-step agent workflows through directed graph structures. The framework's core abstraction is the `StateGraph` class, which manages state transitions between computational nodes.

Architecture components:
- `StateGraph` class for workflow definition
- State classes (`TypedDict` or `MessagesState`)
- Node functions for computation
- Edge definitions (direct and conditional)
- Workflow compilation via `compile()` method

```mermaid
graph TB
    subgraph "LangGraph Architecture"
        StateGraph["StateGraph Class"]
        StateGraph --> Nodes["Node Functions<br/>(def node_name(state) -> state)"]
        StateGraph --> DirectEdges["Direct Edges<br/>(add_edge())"]
        StateGraph --> ConditionalEdges["Conditional Edges<br/>(add_conditional_edges())"]
        StateGraph --> StateType["State Type<br/>(TypedDict or MessagesState)"]
        StateGraph --> CompileMethod["compile() -> Runnable"]
        CompileMethod --> InvokeMethod["invoke(initial_state)"]
    end
```

Sources: 
- [all_agents_tutorials/car_buyer_agent_langgraph.ipynb:152-158]()
- [all_agents_tutorials/langgraph-tutorial.ipynb:42-56]()
- [all_agents_tutorials/news_tldr_langgraph.ipynb:76-100]()

## Core Components

### StateGraph Class

The `StateGraph` class is the primary interface for defining LangGraph workflows. It is instantiated with a state type and provides methods for adding nodes and edges.

**Import and Instantiation:**
```python
from langgraph.graph import StateGraph, END, START

# Instantiate with state type
workflow = StateGraph(State)
```

**Core Methods:**

| Method | Purpose | Example |
|--------|---------|---------|
| `add_node(name, func)` | Register a node function | `workflow.add_node("process", process_node)` |
| `add_edge(from, to)` | Create direct transition | `workflow.add_edge("node_a", "node_b")` |
| `add_conditional_edges(source, router)` | Create conditional transition | `workflow.add_conditional_edges("decision", router_func)` |
| `set_entry_point(node)` | Define workflow start | `workflow.set_entry_point("initial_node")` |
| `compile()` | Build executable workflow | `app = workflow.compile()` |

**Special Constants:**
- `START`: Implicit entry point marker
- `END`: Terminal state marker

Sources: 
- [all_agents_tutorials/car_buyer_agent_langgraph.ipynb:154]()
- [all_agents_tutorials/langgraph-tutorial.ipynb:162-180]()
- [all_agents_tutorials/news_tldr_langgraph.ipynb:598-638]()

### State Definition Patterns

State classes define the data schema that flows through the workflow. LangGraph supports two primary patterns:

**Pattern 1: TypedDict (Simple State)**

Used for non-conversational workflows with structured data.

```python
from typing import TypedDict, List, Annotated

class GraphState(TypedDict):
    news_query: Annotated[str, "Input query"]
    num_searches_remaining: Annotated[int, "Search attempts"]
    newsapi_params: Annotated[dict, "API parameters"]
    articles_metadata: Annotated[list[dict], "Retrieved articles"]
    formatted_results: Annotated[str, "Final output"]
```

**Pattern 2: MessagesState Extension (Conversational)**

Used for chat-based agents that maintain message history.

```python
from langgraph.graph import MessagesState

class State(MessagesState):
    user_needs: str
    web_interfaces: List[WebsiteInterface]
    listings: List[Dict[str, str]]
    selected_listing: Dict[str, str]
    additional_info: Dict[str, str]
    next_node: str
```

The `MessagesState` base class provides a `messages` field that automatically accumulates conversation history.

**State Update Mechanism:**

Nodes can update state in two ways:
1. Return full state object (merges with existing state)
2. Return dictionary with partial updates (only specified fields updated)

Sources: 
- [all_agents_tutorials/car_buyer_agent_langgraph.ipynb:600-608]()
- [all_agents_tutorials/langgraph-tutorial.ipynb:92-102]()
- [all_agents_tutorials/news_tldr_langgraph.ipynb:243-258]()

### Node Functions

Node functions are Python callables that receive state, perform computation, and return updated state. They represent individual workflow steps.

**Node Function Signature:**
```python
def node_name(state: StateType) -> StateType | dict:
    # Process state and return updates
    pass
```

**Complete State Update Pattern:**

From the text classification example:
```python
def classification_node(state: State):
    prompt = PromptTemplate(
        input_variables=["text"],
        template="Classify the following text..."
    )
    message = HumanMessage(content=prompt.format(text=state["text"]))
    classification = llm.invoke([message]).content.strip()
    return {"classification": classification}
```

**Stateful Accumulation Pattern:**

From the car buyer agent:
```python
def ask_user_needs(state: State) -> State:
    messages = state.get("messages", [])
    system_message = "You are a car buying assistant..."
    messages.append(SystemMessage(content=system_message))
    
    response = GPT.invoke(messages).content
    messages += [AIMessage(response)]
    
    state["user_needs"] = response
    state["messages"] = messages
    return state
```

**API Integration Pattern:**

From the news TL;DR agent:
```python
def retrieve_articles_metadata(state: GraphState) -> GraphState:
    newsapi_params = state["newsapi_params"]
    state['num_searches_remaining'] -= 1
    
    newsapi = NewsApiClient(api_key=os.getenv('NEWSAPI_KEY'))
    articles = newsapi.get_everything(**newsapi_params)
    
    state["articles_metadata"] = articles['articles']
    return state
```

```mermaid
graph LR
    InputState["State Object"] --> NodeFunction["Node Function<br/>(def node_name)"]
    NodeFunction --> AccessState["Access Fields<br/>(state['field'])"]
    AccessState --> Compute["Perform Computation<br/>(LLM calls, API calls, etc)"]
    Compute --> UpdateState["Update State Fields<br/>(state['field'] = value)"]
    UpdateState --> ReturnState["Return State or Dict"]
```

Sources: 
- [all_agents_tutorials/langgraph-tutorial.ipynb:115-150]()
- [all_agents_tutorials/car_buyer_agent_langgraph.ipynb:692-738]()
- [all_agents_tutorials/news_tldr_langgraph.ipynb:300-393]()

### Edge Definitions and Routing

Edges control workflow transitions. LangGraph supports two edge types: direct and conditional.

**Direct Edges:**

Sequential transitions between nodes.

```python
# From tutorial example
workflow.add_edge("classification_node", "entity_extraction")
workflow.add_edge("entity_extraction", "summarization")
workflow.add_edge("summarization", END)
```

**Conditional Edges:**

Dynamic routing based on state evaluation.

```python
# Add conditional edge with routing function
workflow.add_conditional_edges(
    "retrieve_articles_text",
    articles_text_decision,
    {
        "generate_newsapi_params": "generate_newsapi_params",
        "select_top_urls": "select_top_urls",
        "END": END
    }
)

# Router function signature
def articles_text_decision(state: GraphState) -> str:
    if state["num_searches_remaining"] == 0:
        if len(state["potential_articles"]) == 0:
            return "END"
        else:
            return "select_top_urls"
    else:
        if len(state["potential_articles"]) < state["num_articles_tldr"]:
            return "generate_newsapi_params"
        else:
            return "select_top_urls"
```

**Conditional Routing Pattern from Car Buyer Agent:**

```python
def should_continue(state: State) -> str:
    next_node = state.get("next_node", "END")
    
    if next_node == "ask_user_needs":
        return "ask_user_needs"
    elif next_node == "build_filters":
        return "build_filters"
    elif next_node == "search_listings":
        return "search_listings"
    elif next_node == "fetch_additional_info":
        return "fetch_additional_info"
    else:
        return END
```

**Routing Decision Table:**

| Router Returns | Next Node Executed |
|----------------|-------------------|
| `"node_name"` | Named node |
| `END` | Workflow terminates |
| Key from mapping dict | Corresponding node in mapping |

```mermaid
graph TB
    SourceNode["Source Node<br/>(e.g. retrieve_articles_text)"]
    SourceNode --> RouterFunc["Router Function<br/>(def articles_text_decision)"]
    RouterFunc --> EvalState["Evaluate State<br/>(check conditions)"]
    EvalState --> ReturnString["Return String<br/>(next node name)"]
    ReturnString --> Mapping["Mapping Dict<br/>{return_val: node_name}"]
    Mapping --> TargetNode["Target Node<br/>(or END)"]
```

Sources: 
- [all_agents_tutorials/langgraph-tutorial.ipynb:162-180]()
- [all_agents_tutorials/news_tldr_langgraph.ipynb:565-638]()
- [all_agents_tutorials/car_buyer_agent_langgraph.ipynb:1006-1018]()

## Workflow Construction Pattern

Building a LangGraph workflow follows a structured sequence. This section demonstrates the pattern using concrete code from the tutorial examples.

```mermaid
graph TB
    DefineState["1. Define State<br/>(class State TypedDict)"]
    DefineState --> CreateGraph["2. Create StateGraph<br/>(workflow = StateGraph State)"]
    CreateGraph --> DefineNodes["3. Define Node Functions<br/>(def node_name state)"]
    DefineNodes --> AddNodes["4. Add Nodes<br/>(workflow.add_node)"]
    AddNodes --> AddEdges["5. Add Edges<br/>(workflow.add_edge)"]
    AddEdges --> SetEntry["6. Set Entry Point<br/>(workflow.set_entry_point)"]
    SetEntry --> Compile["7. Compile<br/>(app = workflow.compile)"]
    Compile --> Invoke["8. Execute<br/>(app.invoke initial_state)"]
```

**Step 1-2: State Definition and Graph Creation**

```python
from typing import TypedDict, List
from langgraph.graph import StateGraph, END

class State(TypedDict):
    text: str
    classification: str
    entities: List[str]
    summary: str

workflow = StateGraph(State)
```

**Step 3-4: Node Definition and Registration**

```python
def classification_node(state: State):
    # Node logic
    classification = llm.invoke([message]).content.strip()
    return {"classification": classification}

def entity_extraction_node(state: State):
    # Node logic
    entities = llm.invoke([message]).content.strip().split(", ")
    return {"entities": entities}

# Register nodes
workflow.add_node("classification_node", classification_node)
workflow.add_node("entity_extraction", entity_extraction_node)
workflow.add_node("summarization", summarization_node)
```

**Step 5-6: Edge Definition and Entry Point**

```python
# Set entry point
workflow.set_entry_point("classification_node")

# Add sequential edges
workflow.add_edge("classification_node", "entity_extraction")
workflow.add_edge("entity_extraction", "summarization")
workflow.add_edge("summarization", END)
```

**Step 7-8: Compilation and Execution**

```python
# Compile to runnable
app = workflow.compile()

# Execute with initial state
sample_text = "OpenAI has announced GPT-4..."
state_input = {"text": sample_text}
result = app.invoke(state_input)

# Access results
print("Classification:", result["classification"])
print("Entities:", result["entities"])
print("Summary:", result["summary"])
```

**Conditional Routing Extension:**

For workflows with decision points:

```python
# Add conditional edge
workflow.add_conditional_edges(
    "decision_node",
    router_function,
    {
        "path_a": "node_a",
        "path_b": "node_b",
        "end": END
    }
)

def router_function(state: State) -> str:
    if state["some_condition"]:
        return "path_a"
    elif state["other_condition"]:
        return "path_b"
    else:
        return "end"
```

Sources: 
- [all_agents_tutorials/langgraph-tutorial.ipynb:92-180]()
- [all_agents_tutorials/langgraph-tutorial.ipynb:227-254]()
- [all_agents_tutorials/news_tldr_langgraph.ipynb:598-638]()

## Implementation Example: Car Buyer Agent

The car buyer agent demonstrates a complex LangGraph workflow with conditional routing, external API integration, and iterative user interaction. The implementation shows state accumulation, multi-turn conversation, and web scraping integration.

**State Definition:**

```python
class State(MessagesState):
    user_needs: str
    web_interfaces: List[WebsiteInterface]
    listings: List[Dict[str, str]]
    selected_listing: Dict[str, str]
    additional_info: Dict[str, str]
    next_node: str
```

**Workflow Graph Structure:**

```mermaid
graph TB
    START["START"] --> AskNeeds["ask_user_needs<br/>(def ask_user_needs)"]
    AskNeeds --> Router{"should_continue<br/>(router function)"}
    Router -->|"ask_user_needs"| AskNeeds
    Router -->|"build_filters"| BuildFilters["build_filters<br/>(def build_filters)"]
    BuildFilters --> SearchListings["search_listings<br/>(def search_listings)"]
    SearchListings --> Router2{"user_choice<br/>(classifier)"}
    Router2 -->|"select_listing"| FetchInfo["fetch_additional_info<br/>(def fetch_additional_info)"]
    Router2 -->|"refine_search"| AskNeeds
    Router2 -->|"end"| END["END"]
    FetchInfo --> END
```

**Key Node Implementations:**

Node: `ask_user_needs` - Conversational state accumulation
```python
def ask_user_needs(state: State) -> State:
    messages = state.get("messages", [])
    system_message = "You are a car buying assistant..."
    messages.append(SystemMessage(content=system_message))
    
    response = GPT.invoke(messages).content
    messages += [AIMessage(response)]
    
    # Summarize and determine next step
    summarization_messages = messages.copy()
    summarization_messages += [SystemMessage("Summarize needs...")]
    response = USER_NEEDS_GPT.invoke(summarization_messages).content
    
    state["user_needs"] = response["user_needs"]
    state["next_node"] = response["next_step"]
    return state
```

Node: `build_filters` - LLM-driven filter construction
```python
def build_filters(state: State) -> State:
    for interface in state["web_interfaces"]:
        filters_info = interface.get_filters_info()
        system_message = SystemMessage(filters_info + state["user_needs"])
        
        result = GPT.invoke([system_message])
        interface.set_filters_from_llm_response(result.content.strip())
    return state
```

Node: `search_listings` - Async web scraping
```python
def search_listings(state: State) -> State:
    async def _search_listings():
        return await fetch_listings_from_sources(state["web_interfaces"])
    
    listings = asyncio.run(_search_listings())
    state["listings"] = listings
    return state
```

**Router Function:**

```python
def should_continue(state: State) -> str:
    next_node = state.get("next_node", "END")
    mapping = {
        "ask_user_needs": "ask_user_needs",
        "build_filters": "build_filters",
        "fetch_additional_info": "fetch_additional_info"
    }
    return mapping.get(next_node, END)
```

**Workflow Assembly:**

```python
workflow = StateGraph(State)

# Register nodes
workflow.add_node("ask_user_needs", ask_user_needs)
workflow.add_node("build_filters", build_filters)
workflow.add_node("search_listings", search_listings)
workflow.add_node("fetch_additional_info", fetch_additional_info)

# Define edges
workflow.set_entry_point("ask_user_needs")
workflow.add_conditional_edges("ask_user_needs", should_continue)
workflow.add_edge("build_filters", "search_listings")
workflow.add_conditional_edges("search_listings", user_selection_router)

app = workflow.compile()
```

Sources: 
- [all_agents_tutorials/car_buyer_agent_langgraph.ipynb:600-608]()
- [all_agents_tutorials/car_buyer_agent_langgraph.ipynb:692-806]()
- [all_agents_tutorials/car_buyer_agent_langgraph.ipynb:892-945]()
- [all_agents_tutorials/car_buyer_agent_langgraph.ipynb:998-1018]()

## Implementation Example: News TL;DR Agent

The news TL;DR agent demonstrates iterative search, API integration, web scraping, and parallel LLM invocation within a LangGraph workflow. It shows conditional looping and structured output parsing.

**State Definition with Annotations:**

```python
class GraphState(TypedDict):
    news_query: Annotated[str, "Input query to extract news search parameters from."]
    num_searches_remaining: Annotated[int, "Number of articles to search for."]
    newsapi_params: Annotated[dict, "Structured argument for the News API."]
    past_searches: Annotated[List[dict], "List of search params already used."]
    articles_metadata: Annotated[list[dict], "Article metadata response from the News API"]
    scraped_urls: Annotated[List[str], "List of urls already scraped."]
    potential_articles: Annotated[List[dict], "Article with full text to consider summarizing."]
    tldr_articles: Annotated[List[dict], "Selected article TL;DRs."]
    formatted_results: Annotated[str, "Formatted results to display."]
```

**Workflow Structure:**

```mermaid
graph TB
    START["START"] --> GenParams["generate_newsapi_params<br/>(def generate_newsapi_params)"]
    GenParams --> RetrieveMeta["retrieve_articles_metadata<br/>(def retrieve_articles_metadata)"]
    RetrieveMeta --> RetrieveText["retrieve_articles_text<br/>(def retrieve_articles_text)"]
    RetrieveText --> Decision{"articles_text_decision<br/>(router)"}
    Decision -->|"generate_newsapi_params"| GenParams
    Decision -->|"select_top_urls"| SelectURLs["select_top_urls<br/>(def select_top_urls)"]
    Decision -->|"END"| END["END"]
    SelectURLs --> Summarize["summarize_articles_parallel<br/>(def summarize_articles_parallel)"]
    Summarize --> Format["format_results<br/>(def format_results)"]
    Format --> END
```

**Structured Output with Pydantic:**

```python
from pydantic import BaseModel, Field
from langchain_core.output_parsers import JsonOutputParser

class NewsApiParams(BaseModel):
    q: str = Field(description="1-3 concise keyword search terms")
    sources: str = Field(description="comma-separated list of sources")
    from_param: str = Field(description="date in format 'YYYY-MM-DD'")
    to: str = Field(description="date in format 'YYYY-MM-DD'")
    language: str = Field(description="language of articles")
    sort_by: str = Field(description="sort by 'relevancy', 'popularity', or 'publishedAt'")

def generate_newsapi_params(state: GraphState) -> GraphState:
    parser = JsonOutputParser(pydantic_object=NewsApiParams)
    prompt_template = PromptTemplate(
        template=template,
        partial_variables={"format_instructions": parser.get_format_instructions()}
    )
    chain = prompt_template | llm | parser
    result = chain.invoke({"query": state["news_query"]})
    state["newsapi_params"] = result
    return state
```

**Conditional Loop Logic:**

```python
def articles_text_decision(state: GraphState) -> str:
    if state["num_searches_remaining"] == 0:
        if len(state["potential_articles"]) == 0:
            state["formatted_results"] = "No articles with text found."
            return "END"
        else:
            return "select_top_urls"
    else:
        if len(state["potential_articles"]) < state["num_articles_tldr"]:
            return "generate_newsapi_params"
        else:
            return "select_top_urls"
```

**Parallel LLM Invocation:**

```python
async def summarize_articles_parallel(state: GraphState) -> GraphState:
    tldr_articles = state["tldr_articles"]
    prompt = "Create a bulleted summarizing tldr for: {text}"
    
    # Synchronous invocation (can be made async)
    for i in range(len(tldr_articles)):
        result = llm.invoke(prompt.format(text=tldr_articles[i]["text"]))
        tldr_articles[i]["summary"] = result.content
    
    state["tldr_articles"] = tldr_articles
    return state
```

**Workflow Construction:**

```python
workflow = Graph()
workflow.set_entry_point("generate_newsapi_params")

# Node registration
workflow.add_node("generate_newsapi_params", generate_newsapi_params)
workflow.add_node("retrieve_articles_metadata", retrieve_articles_metadata)
workflow.add_node("retrieve_articles_text", retrieve_articles_text)
workflow.add_node("select_top_urls", select_top_urls)
workflow.add_node("summarize_articles_parallel", summarize_articles_parallel)
workflow.add_node("format_results", format_results)

# Edge definitions
workflow.add_edge("generate_newsapi_params", "retrieve_articles_metadata")
workflow.add_edge("retrieve_articles_metadata", "retrieve_articles_text")
workflow.add_conditional_edges(
    "retrieve_articles_text",
    articles_text_decision,
    {
        "generate_newsapi_params": "generate_newsapi_params",
        "select_top_urls": "select_top_urls",
        "END": END
    }
)
workflow.add_edge("select_top_urls", "summarize_articles_parallel")
workflow.add_edge("format_results", END)

app = workflow.compile()
```

Sources: 
- [all_agents_tutorials/news_tldr_langgraph.ipynb:243-258]()
- [all_agents_tutorials/news_tldr_langgraph.ipynb:271-283]()
- [all_agents_tutorials/news_tldr_langgraph.ipynb:300-350]()
- [all_agents_tutorials/news_tldr_langgraph.ipynb:358-393]()
- [all_agents_tutorials/news_tldr_langgraph.ipynb:565-587]()
- [all_agents_tutorials/news_tldr_langgraph.ipynb:598-638]()

## Workflow Visualization and Debugging

LangGraph provides built-in visualization and debugging capabilities for workflow inspection and analysis.

**Mermaid Diagram Generation:**

```python
from IPython.display import display, Image
from langchain_core.runnables.graph import MermaidDrawMethod

# Generate and display workflow diagram
display(
    Image(
        app.get_graph().draw_mermaid_png(
            draw_method=MermaidDrawMethod.API,
        )
    )
)
```

This produces a visual representation of the workflow showing nodes, edges, and routing logic.

**Execution Tracing:**

LangGraph supports execution streaming for monitoring workflow progress:

```python
# Stream execution updates
for event in app.stream(initial_state):
    print(event)

# Stream with specific mode
for event in app.stream(initial_state, stream_mode="values"):
    # Access state at each step
    print(event)
```

**State Inspection:**

At any point during execution, the current state can be inspected:

```python
result = app.invoke(initial_state)
print("Final state:", result)
print("Intermediate value:", result["field_name"])
```

**LangSmith Integration:**

For production debugging, LangGraph integrates with LangSmith:

```python
import os
os.environ["LANGCHAIN_TRACING_V2"] = "true"
os.environ["LANGCHAIN_API_KEY"] = "your-api-key"
os.environ["LANGCHAIN_PROJECT"] = "your-project-name"

# Now all workflow executions are traced
app.invoke(initial_state)
```

Sources: 
- [all_agents_tutorials/langgraph-tutorial.ipynb:190-215]()
- [all_agents_tutorials/car_buyer_agent_langgraph.ipynb:550-577]()

## Best Practices

1. **State Design**: Design state classes carefully to capture all necessary information while maintaining clarity.

2. **Node Granularity**: Create nodes with a single responsibility to make workflows easier to understand and maintain.

3. **Error Handling**: Implement error handling in node functions to prevent workflow failures.

4. **Typed State**: Use type hints and structured state objects to catch errors early.

5. **Documentation**: Document the purpose of each node and the state transitions to make the workflow more maintainable.

6. **Testing**: Test each node independently before integrating into the workflow.

## Conclusion

LangGraph provides a powerful framework for creating complex, stateful workflows for AI agents. By organizing code into connected nodes with well-defined state transitions, it enables the development of sophisticated conversational agents and other AI applications that require multi-step reasoning and state management.

The graph-based approach offers several advantages:
- Clear visualization of application flow
- Modular and reusable components
- Structured state management
- Conditional branching and routing
- Ability to pause, resume, and track execution

For more examples of LangGraph in action, see the [Car Buyer Agent](#4.1) and [Project Manager Assistant](#4.2) pages.

---

# Page: PydanticAI Architecture

# PydanticAI Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [all_agents_tutorials/simple_conversational_agent-pydanticai.ipynb](all_agents_tutorials/simple_conversational_agent-pydanticai.ipynb)
- [all_agents_tutorials/simple_data_analysis_agent_notebook-pydanticai.ipynb](all_agents_tutorials/simple_data_analysis_agent_notebook-pydanticai.ipynb)

</details>



## Purpose and Scope

This document explains the PydanticAI framework architecture as implemented in the GenAI_Agents repository. PydanticAI is a Python agent framework designed for building production-grade generative AI applications with robust validation and type safety. We'll cover its core components, design principles, and implementation patterns with examples from the repository.

For information about other agent frameworks in this repository, see:
- LangGraph Workflow System [LangGraph Workflow System](#2.1)
- AutoGen Multi-Agent Framework [AutoGen Multi-Agent Framework](#2.3)
- Model Context Protocol [Model Context Protocol (MCP)](#2.4)

## Overview

PydanticAI was developed by the team behind Pydantic, bringing the same validation and type-safety principles that have made Pydantic a cornerstone for many LLM libraries. Its key differentiator is handling control flow and agent composition using vanilla Python, enabling developers to apply standard development practices to AI agent implementations.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["User Query"]
        StructuredResponse["Structured Response"]
    end
    
    subgraph "PydanticAI Components"
        Agent["Agent Class"]
        Messages["Message System"]
        Tools["Tool Definition"]
        Dependencies["Dependency Injection"]
        Validation["Validation System"]
    end
    
    subgraph "External Systems"
        LLM["LLM Provider\n(e.g., OpenAI)"]
        DataSources["Data Sources"]
    end
    
    UserQuery --> Agent
    Agent --> LLM
    LLM --> Messages
    Messages --> Validation
    Agent --> Tools
    Tools --> Dependencies
    Dependencies --> DataSources
    Validation --> StructuredResponse
```

Sources: [all_agents_tutorials/simple_conversational_agent-pydanticai.ipynb:11-23]()

## Core Components

PydanticAI's architecture consists of five primary components that work together to create robust AI agents:

### 1. Agent

The `Agent` class is the central entity that orchestrates interactions between the user, language model, and tools. It manages prompts, handles tool execution, and processes language model responses.

Key parameters:
- `model`: Specifies the language model to use (e.g., 'openai:gpt-4o-mini')
- `system_prompt`: Defines the agent's behavior and role
- `deps_type`: Specifies the dependency type (optional)
- `retries`: Number of allowed retries for error recovery (optional)

```python
agent = Agent(
    model='openai:gpt-4o-mini',
    system_prompt='You are a helpful AI assistant.',
)
```

Sources: [all_agents_tutorials/simple_conversational_agent-pydanticai.ipynb:141-144](), [all_agents_tutorials/simple_data_analysis_agent_notebook-pydanticai.ipynb:266-275]()

### 2. Messages

PydanticAI uses structured message objects to handle communication between the agent and the language model. The primary message classes are:
- `ModelMessage`: Represents a message with content and metadata
- `ModelMessagesTypeAdapter`: Validates and converts between JSON and message objects

Sources: [all_agents_tutorials/simple_conversational_agent-pydanticai.ipynb:112-113]()

### 3. Tools

Tools are functions that extend an agent's capabilities by allowing it to perform specific tasks. PydanticAI implements tools using a decorator pattern.

```python
@agent.tool
async def df_query(ctx: RunContext[Deps], query: str) -> str:
    """A tool for running queries on the `pandas.DataFrame`."""
    try:
        return str(pd.eval(query, target=ctx.deps.df))
    except Exception as e:
        raise ModelRetry(f'query: `{query}` is not a valid query. Reason: `{e}`') from e
```

Sources: [all_agents_tutorials/simple_data_analysis_agent_notebook-pydanticai.ipynb:297-312]()

### 4. Dependency Injection System

The dependency injection system provides data and services to the agent's system prompts, tools, and result validators. Dependencies are defined as dataclasses and passed to the agent during initialization or execution.

```python
@dataclass
class Deps:
    """The only dependency we need is the DataFrame we'll be working with."""
    df: pd.DataFrame
```

Sources: [all_agents_tutorials/simple_data_analysis_agent_notebook-pydanticai.ipynb:254-257]()

### 5. Results and Error Handling

PydanticAI provides structured result objects and error handling mechanisms:
- `AgentRunResult`: Contains the agent's response and metadata
- `ModelRetry`: Exception for triggering retries when tools encounter errors

Sources: [all_agents_tutorials/simple_conversational_agent-pydanticai.ipynb:113](), [all_agents_tutorials/simple_data_analysis_agent_notebook-pydanticai.ipynb:74-76]()

## Execution Flow

This diagram illustrates the typical execution flow in a PydanticAI agent:

```mermaid
sequenceDiagram
    participant User
    participant Agent as "Agent Class"
    participant Tools as "Agent Tools"
    participant LLM as "Language Model"
    participant Dependencies as "Dependencies"
    
    User->>Agent: run_sync(user_message)
    Agent->>Agent: Load message history (if any)
    Agent->>LLM: Send prompt with message history
    LLM->>Agent: Return response
    
    opt Tool Execution
        Agent->>Tools: Execute required tool
        Tools->>Dependencies: Access required data
        Dependencies->>Tools: Return data
        Tools->>Agent: Return result
        Agent->>LLM: Send updated context with tool result
        LLM->>Agent: Return final response
    end
    
    Agent->>Agent: Store new messages in history
    Agent->>User: Return AgentRunResult
```

Sources: [all_agents_tutorials/simple_conversational_agent-pydanticai.ipynb:206-218]()

## Implementation Patterns

### Conversational Agent with Context Awareness

PydanticAI enables building agents that maintain context across multiple interactions. The basic pattern involves:

1. Defining a storage mechanism for conversation history
2. Retrieving history before each interaction
3. Including history in the agent's context
4. Storing new messages after each interaction

```mermaid
flowchart TD
    subgraph "Code Entities"
        ask_with_history["ask_with_history() Function"]
        get_chat_history["get_chat_history() Function"]
        store_messages_in_history["store_messages_in_history() Function"]
        agent_run_sync["agent.run_sync() Method"]
        AgentRunResult["AgentRunResult Class"]
        ModelMessage["ModelMessage Class"]
    end
    
    subgraph "Conversation Flow"
        User["User Input"] --> ask_with_history
        ask_with_history --> get_chat_history
        get_chat_history --> agent_run_sync
        agent_run_sync --> AgentRunResult
        AgentRunResult --> store_messages_in_history
        store_messages_in_history --> Response["Response to User"]
    end
    
    ask_with_history -.-> |"Implementation"| agent_run_sync
    AgentRunResult -.-> |"Contains"| ModelMessage
```

Sources: [all_agents_tutorials/simple_conversational_agent-pydanticai.ipynb:159-190](), [all_agents_tutorials/simple_conversational_agent-pydanticai.ipynb:206-218]()

### Tool Implementation with Retry Logic

PydanticAI supports robust tool implementation with built-in retry mechanisms:

1. Define a tool using the `@agent.tool` decorator
2. Implement error handling within the tool
3. Raise `ModelRetry` exceptions when errors occur
4. Set the maximum number of retries when initializing the agent

This pattern ensures that the agent can recover from errors and improve its responses over time.

Sources: [all_agents_tutorials/simple_data_analysis_agent_notebook-pydanticai.ipynb:297-312](), [all_agents_tutorials/simple_data_analysis_agent_notebook-pydanticai.ipynb:266-275]()

## Comparison with Other Frameworks

Unlike some other frameworks in this repository, PydanticAI:

1. Uses vanilla Python for control flow rather than specialized graph constructs (compare with LangGraph)
2. Focuses on single-agent implementations rather than multi-agent collaboration (compare with AutoGen)
3. Emphasizes strong typing and validation through Pydantic integration
4. Features a lightweight design with minimal abstractions

| Feature | PydanticAI | LangGraph | AutoGen |
|---------|------------|-----------|---------|
| Control Flow | Python | Graph-based | Message-based |
| Type Safety | Strong (Pydantic) | Moderate | Moderate |
| Multi-Agent Support | Limited | Good | Excellent |
| Retries & Error Handling | Built-in | Custom | Limited |
| Learning Curve | Low (familiar Python) | Medium | Medium |

Sources: [all_agents_tutorials/simple_conversational_agent-pydanticai.ipynb:11-23](), [all_agents_tutorials/simple_data_analysis_agent_notebook-pydanticai.ipynb:11-14]()

## Example Agent Implementations

The repository contains several examples of PydanticAI implementations:

### 1. Conversational Agent with Context Awareness

A simple conversational agent that maintains context across multiple interactions.

Key components:
- Agent initialization with model and system prompt
- In-memory chat history store
- Functions for retrieving and storing messages
- Wrapper function to handle message history

Sources: [all_agents_tutorials/simple_conversational_agent-pydanticai.ipynb:1-283]()

### 2. Data Analysis Agent

An agent that can interpret and answer questions about a dataset using natural language.

Key components:
- Custom tool for querying Pandas DataFrames
- Dependency injection to provide the DataFrame
- Error handling with ModelRetry
- Example questions and answers

Sources: [all_agents_tutorials/simple_data_analysis_agent_notebook-pydanticai.ipynb:1-410]()

## Best Practices

When implementing agents with PydanticAI, consider these best practices:

1. Use strongly typed dependencies to ensure proper validation
2. Implement comprehensive error handling within tools
3. Set appropriate retry limits based on tool complexity
4. Store conversation history for context-aware agents
5. Keep system prompts clear and focused
6. Use vanilla Python patterns for control flow

Sources: [all_agents_tutorials/simple_conversational_agent-pydanticai.ipynb:11-23]()

## Conclusion

PydanticAI provides a robust, type-safe framework for building AI agents that leverages familiar Python patterns. Its integration with Pydantic for validation, combined with its dependency injection system and error handling capabilities, makes it well-suited for production-grade applications. The framework's simplicity and focus on vanilla Python make it accessible to developers without requiring specialized knowledge of agent architectures.

---

# Page: AutoGen Multi-Agent Framework

# AutoGen Multi-Agent Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [all_agents_tutorials/research_team_autogen.ipynb](all_agents_tutorials/research_team_autogen.ipynb)
- [images/subscribe-button.svg](images/subscribe-button.svg)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document provides a detailed explanation of the AutoGen multi-agent framework as implemented in the GenAI_Agents repository. It covers the architecture, key components, implementation details, and usage patterns for creating collaborative AI agent systems. This framework enables the creation of complex agent networks that can work together to solve tasks by distributing responsibilities among specialized agents.

For information about other multi-agent implementations like LangGraph-based systems, see [LangGraph Workflow System](#2.1). For details about the specific Research Team implementation using AutoGen, see [Research Team with AutoGen](#5.1).

## Overview

AutoGen is a framework developed by Microsoft for building applications with multiple conversational agents that can collaborate to solve tasks. In the GenAI_Agents repository, AutoGen is used to create multi-agent systems where agents with different specializations work together in a structured manner.

The core concept of AutoGen is the "group chat" pattern, where multiple agents contribute to a single conversation thread and share context. This enables complex collaboration workflows with specialized agents performing distinct functions.

```mermaid
graph TD
    subgraph "AutoGen Multi-Agent Framework"
        A["User/Admin"] -->|"Initiates task"| GC["Group Chat Manager"]
        GC -->|"Manages conversation"| B["Agent Ecosystem"]
        
        subgraph "Agent Ecosystem"
            AG1["Assistant Agent"]
            AG2["User Proxy Agent"]
            AG3["Specialized Agent"]
        end
        
        B -->|"Produces"| R["Task Solution"]
    end

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [all_agents_tutorials/research_team_autogen.ipynb:6-42]()

## Key Components

### Agent Types

AutoGen provides two primary agent types that can be customized for specific roles:

1. **AssistantAgent**: An AI agent powered by language models that can generate responses based on its system message and context.
2. **UserProxyAgent**: Acts as a proxy for human users or can be configured to perform automated actions like executing code.

Each agent is configured with:
- A name for identification
- A system message that defines its role and behavior
- Configuration for the language model it uses
- Additional parameters for specific behaviors

```mermaid
classDiagram
    class Agent {
        +name: string
        +system_message: string
        +llm_config: dict
        +description: string
        +send_message(message, recipient)
        +receive_message(message, sender)
    }
    
    Agent <|-- AssistantAgent
    Agent <|-- UserProxyAgent
    
    class AssistantAgent {
        +is_termination_msg(message)
        +generate_reply(messages)
    }
    
    class UserProxyAgent {
        +human_input_mode: string
        +code_execution_config: dict
        +execute_code(code)
    }
```

Sources: [all_agents_tutorials/research_team_autogen.ipynb:88-217]()

### Group Chat

The Group Chat component manages conversations between multiple agents. It:
- Maintains a conversation thread accessible to all agents
- Controls which agent speaks next using speaker selection strategies
- Tracks message history and conversation state

### Group Chat Manager

The Group Chat Manager orchestrates the multi-agent conversation by:
- Initializing and configuring the group chat
- Determining which agent should respond next
- Managing the overall conversation flow
- Ensuring proper termination of the conversation

Sources: [all_agents_tutorials/research_team_autogen.ipynb:249-254]()

## Implementation Details

### Agent Configuration

Agents are configured with specific roles and behaviors through system messages and other parameters. The example implementation shown in the repository demonstrates a research team with the following agents:

1. **Admin** (UserProxyAgent): Approves plans and provides guidance
2. **Developer** (AssistantAgent): Writes code based on approved plans
3. **Planner** (AssistantAgent): Develops detailed plans for task execution
4. **Executor** (UserProxyAgent): Executes code written by the developer
5. **Quality Assurance** (AssistantAgent): Ensures plans and execution meet quality standards

```mermaid
graph TD
    A["Admin (UserProxyAgent)"] -->|"Approves plan"| P["Planner (AssistantAgent)"]
    A -->|"Reviews results"| Q["Quality_assurance (AssistantAgent)"]
    
    P -->|"Creates plan"| D["Developer (AssistantAgent)"]
    P -->|"Revises plan"| Q
    
    D -->|"Writes code"| E["Executor (UserProxyAgent)"]
    D -->|"Addresses issues"| Q
    
    E -->|"Executes code"| D
    
    Q -->|"Reviews plan"| P
    Q -->|"Reviews code"| D
    Q -->|"Reviews results"| A

    classDef userProxy fill:#f9f9f9,stroke:#333,stroke-width:2px;
    classDef assistantAgent fill:#f9f9f9,stroke:#333,stroke-width:1px;
    
    class A,E userProxy;
    class P,D,Q assistantAgent;
```

Sources: [all_agents_tutorials/research_team_autogen.ipynb:140-218]()

### Controlling Agent Interactions

A key feature of AutoGen is the ability to control which agents can communicate with each other, creating structured workflows. This is implemented through the `allowed_or_disallowed_speaker_transitions` parameter in the GroupChat:

```python
allowed_transitions = {
    user_proxy: [planner, quality_assurance],
    planner: [user_proxy, developer, quality_assurance],
    developer: [executor, quality_assurance, user_proxy],
    executor: [developer],
    quality_assurance: [planner, developer, executor, user_proxy],
}
```

This creates a directed graph of allowed communication paths between agents, ensuring the conversation follows a structured flow.

Sources: [all_agents_tutorials/research_team_autogen.ipynb:234-241]()

### Agent Initialization

The initialization process involves:

1. Creating individual agents with appropriate configurations
2. Defining allowed transitions between agents
3. Initializing the group chat with the agents and transition rules
4. Creating a group chat manager to orchestrate the conversation

```mermaid
sequenceDiagram
    participant M as Main Program
    participant UA as UserProxyAgent
    participant AA as AssistantAgent
    participant GC as GroupChat
    participant GM as GroupChatManager
    
    M->>UA: Create UserProxyAgent instances
    M->>AA: Create AssistantAgent instances
    M->>M: Define allowed transitions
    M->>GC: Initialize GroupChat with agents and transitions
    M->>GM: Create GroupChatManager with GroupChat
    M->>UA: initiate_chat(manager, message)
    UA->>GM: Initiate conversation
    GM->>GC: Manage conversation flow
```

Sources: [all_agents_tutorials/research_team_autogen.ipynb:140-254]()

## Usage Example

The example in the repository shows a Research Team implementation where a user (Admin) initiates a task and the agents collaborate to complete it:

1. The Admin initiates a task (e.g., "What are the 5 leading GitHub repositories on LLM for the legal domain?")
2. The Planner develops a detailed approach to solve the task
3. The Developer writes code to implement the plan
4. The Executor runs the code
5. The Quality Assurance agent reviews the results
6. The Admin receives the final solution

This multi-agent approach enables complex tasks to be broken down and solved collaboratively, leveraging the specialization of each agent.

Sources: [all_agents_tutorials/research_team_autogen.ipynb:336-402]()

## Advanced Features

### Code Execution

AutoGen supports code execution through UserProxyAgent, which can be configured to automatically execute code generated by AssistantAgents. The Executor agent in the research team example demonstrates this capability:

```python
executor = UserProxyAgent(
    name="Executor",
    system_message="1. You are the code executer. 2. Execute the code written by the developer and report the result.",
    human_input_mode="NEVER",
    code_execution_config={
        "last_n_messages": 20,
        "work_dir": "dream",
        "use_docker": True,
    }
)
```

The code execution environment can be configured to use Docker for isolation and security.

Sources: [all_agents_tutorials/research_team_autogen.ipynb:194-204]()

### Visualization of Agent Interactions

The AutoGen implementation allows visualizing the interaction network between agents, which helps in understanding and debugging complex multi-agent systems:

```python
import networkx as nx
import matplotlib.pyplot as plt

G = nx.DiGraph()
# Add nodes (agents)
# Add edges (allowed transitions)
# Visualize the graph
```

This visualization shows the allowed communication paths between agents, making it easier to understand and design the agent workflow.

Sources: [all_agents_tutorials/research_team_autogen.ipynb:282-317]()

## Integration with Other Components

The AutoGen framework in this repository can be integrated with:

1. **External APIs and Tools**: UserProxyAgents can interact with external systems through code execution
2. **Other Agent Frameworks**: Results from AutoGen agent collaborations can be used as input for other frameworks
3. **Custom Data Sources**: Agents can be configured to access specific data sources and tools

```mermaid
graph TD
    A["AutoGen Multi-Agent System"] -->|"Uses"| B["External APIs"]
    A -->|"Accesses"| C["Custom Data Sources"]
    A -->|"Integrates with"| D["Other Agent Frameworks"]
    A -->|"Executes"| E["Code in Docker"]
    
    subgraph "Integration Points"
        B
        C
        D
        E
    end

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [all_agents_tutorials/research_team_autogen.ipynb:47-60](), [all_agents_tutorials/research_team_autogen.ipynb:194-204]()

## Requirements and Dependencies

The AutoGen framework requires:

1. Python 3.8 or higher
2. Docker (for code execution capabilities)
3. The AutoGen library (`pip install autogen`)
4. Language model access (e.g., OpenAI API keys or Azure OpenAI endpoints)

For the specific implementation in this repository, additional dependencies include:
- matplotlib (for visualization)
- python-dotenv (for environment variable management)

Sources: [all_agents_tutorials/research_team_autogen.ipynb:69](), [requirements.txt:88]()

## Conclusion

The AutoGen Multi-Agent Framework provides a powerful approach for building collaborative AI systems where multiple specialized agents work together to solve complex tasks. Its key strengths include:

1. **Structured Collaboration**: Agents can work together in defined patterns
2. **Specialization**: Each agent can focus on specific aspects of a task
3. **Flexibility**: The framework supports various agent configurations and interaction patterns
4. **Integration**: Easy integration with external tools and data sources

By leveraging AutoGen, developers can create sophisticated multi-agent systems that divide and conquer complex problems, providing more capable and robust solutions than single-agent approaches.

---

# Page: Model Context Protocol (MCP)

# Model Context Protocol (MCP)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [all_agents_tutorials/mcp-tutorial.ipynb](all_agents_tutorials/mcp-tutorial.ipynb)
- [all_agents_tutorials/scripts/mcp_server.py](all_agents_tutorials/scripts/mcp_server.py)
- [images/Claude_Desktop_with_MCP.png](images/Claude_Desktop_with_MCP.png)
- [images/customized_mcp_host.png](images/customized_mcp_host.png)
- [images/mcp_architecture.png](images/mcp_architecture.png)
- [images/track_bitcoin_price_with_mcp.png](images/track_bitcoin_price_with_mcp.png)
- [images/track_crypto_market_data_with_mcp.png](images/track_crypto_market_data_with_mcp.png)

</details>



The Model Context Protocol (MCP) is an open protocol that standardizes how applications provide context to large language models (LLMs). MCP defines a client-server architecture where MCP servers expose capabilities (tools, resources, prompts) that LLM applications can discover and invoke through a standardized JSON-RPC 2.0 protocol.

## Purpose and Scope

MCP solves the integration complexity problem in AI agent development. Instead of building custom integrations for each data source or tool, MCP provides:

- **Standardized Tool Discovery**: Clients can query servers for available tools at runtime
- **Type-Safe Communication**: JSON-RPC 2.0 protocol with structured parameter definitions
- **Model-Agnostic Design**: Works across different LLM providers (OpenAI, Anthropic, etc.)
- **Bidirectional Communication**: Real-time, stateful connections via WebSocket or stdio transport

The repository demonstrates MCP usage through [all_agents_tutorials/mcp-tutorial.ipynb]() and [all_agents_tutorials/scripts/mcp_server.py](), showing how to build servers and integrate them with AI agents.

Sources: [all_agents_tutorials/mcp-tutorial.ipynb:1-81]()

## MCP Architecture

MCP implements a client-server architecture with three primary components:

### Component Architecture

```mermaid
flowchart TB
    subgraph "Host Application"
        hostApp["AI Application<br/>(Claude Desktop, Custom Agent)"]
        mcpClient["MCP Client<br/>(manages connections)"]
    end
    
    subgraph "MCP Server"
        fastmcp["FastMCP Instance"]
        toolRegistry["Tool Registry<br/>@mcp.tool()"]
        resourceRegistry["Resource Registry<br/>@mcp.resource()"]
        promptRegistry["Prompt Registry<br/>@mcp.prompt()"]
    end
    
    subgraph "External Systems"
        api["External APIs<br/>(CoinGecko, etc)"]
        db["Databases"]
        fs["File Systems"]
    end
    
    hostApp --> mcpClient
    mcpClient -->|"JSON-RPC 2.0<br/>over stdio/WebSocket"| fastmcp
    fastmcp --> toolRegistry
    fastmcp --> resourceRegistry
    fastmcp --> promptRegistry
    toolRegistry --> api
    resourceRegistry --> db
    resourceRegistry --> fs
```

**Architecture Components:**

| Component | Description | Implementation |
|-----------|-------------|----------------|
| **Host Application** | AI application that needs external capabilities | Claude Desktop, custom agents with LangChain |
| **MCP Client** | Maintains server connections, sends tool invocation requests | Built into host or created via `mcp.client` |
| **MCP Server** | Exposes tools/resources via standardized protocol | `FastMCP` class in [all_agents_tutorials/scripts/mcp_server.py:15]() |
| **Tool Registry** | Functions decorated with `@mcp.tool()` | [all_agents_tutorials/scripts/mcp_server.py:18-59]() |
| **External Systems** | APIs, databases, files accessed by tools | CoinGecko API accessed via `httpx.AsyncClient` |

Sources: [all_agents_tutorials/mcp-tutorial.ipynb:52-64](), [all_agents_tutorials/scripts/mcp_server.py:1-66]()

## MCP Communication Protocol

MCP uses JSON-RPC 2.0 for all communication between clients and servers. Communication happens over stdio (standard input/output) or WebSocket transport.

### Tool Invocation Flow

```mermaid
sequenceDiagram
    participant LLM as "LLM"
    participant Host as "Host Application"
    participant Client as "MCP Client"
    participant Server as "FastMCP Server"
    participant API as "External API"
    
    LLM->>Host: "Get bitcoin price"
    Host->>Client: Initialize server connection
    Client->>Server: tools/list (discover available tools)
    Server->>Client: Returns [get_crypto_price]
    Host->>LLM: Available tools metadata
    LLM->>Host: Call get_crypto_price(crypto_id="bitcoin")
    Host->>Client: tools/call (method + params)
    Client->>Server: Invoke get_crypto_price
    Server->>API: GET /simple/price?ids=bitcoin
    API->>Server: {"bitcoin": {"usd": 43000}}
    Server->>Client: Formatted result string
    Client->>Host: Tool execution result
    Host->>LLM: Context with price data
```

### JSON-RPC Message Structure

MCP communication uses JSON-RPC 2.0 messages:

**Tool Discovery Request:**
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "tools/list"
}
```

**Tool Invocation Request:**
```json
{
  "jsonrpc": "2.0",
  "id": 2,
  "method": "tools/call",
  "params": {
    "name": "get_crypto_price",
    "arguments": {
      "crypto_id": "bitcoin",
      "currency": "usd"
    }
  }
}
```

**Response:**
```json
{
  "jsonrpc": "2.0",
  "id": 2,
  "result": {
    "content": [
      {
        "type": "text",
        "text": "The current price of bitcoin is 43000 USD"
      }
    ]
  }
}
```

Sources: [all_agents_tutorials/mcp-tutorial.ipynb:52-64](), [all_agents_tutorials/scripts/mcp_server.py:18-59]()

## FastMCP Server Implementation

FastMCP is a Python library that simplifies building MCP servers. It provides decorators for registering tools, resources, and prompts.

### Creating an MCP Server with FastMCP

```mermaid
flowchart LR
    subgraph "Server Definition"
        init["mcp = FastMCP('crypto_price_tracker')"]
        decorator["@mcp.tool() decorator"]
        function["async def get_crypto_price()"]
        run["mcp.run()"]
    end
    
    subgraph "Runtime Behavior"
        startup["Server startup<br/>Register tools with MCP runtime"]
        listen["Listen for JSON-RPC requests<br/>(stdio/WebSocket)"]
        execute["Execute tool functions<br/>Return results"]
    end
    
    init --> decorator
    decorator --> function
    function --> run
    run --> startup
    startup --> listen
    listen --> execute
```

**Key Implementation Pattern** from [all_agents_tutorials/scripts/mcp_server.py]():

1. **Server Initialization** ([line 15]()): `mcp = FastMCP("crypto_price_tracker")` creates server instance
2. **Tool Registration** ([lines 18-59]()): `@mcp.tool()` decorator registers async function as MCP tool
3. **Parameter Definition**: Function signature defines tool parameters with type hints
4. **Documentation**: Docstring becomes tool description visible to LLM
5. **Server Launch** ([line 66]()): `mcp.run()` starts JSON-RPC listener

### Tool Function Anatomy

The `get_crypto_price` tool demonstrates the standard pattern ([all_agents_tutorials/scripts/mcp_server.py:18-59]()):

```python
@mcp.tool()
async def get_crypto_price(crypto_id: str, currency: str = "usd") -> str:
    """
    Get the current price of a cryptocurrency in a specified currency.
    """
    # 1. Construct API request
    url = f"{COINGECKO_BASE_URL}/simple/price"
    params = {"ids": crypto_id, "vs_currencies": currency}
    
    # 2. Make async HTTP call
    async with httpx.AsyncClient() as client:
        response = await client.get(url, params=params)
        data = response.json()
    
    # 3. Return formatted string result
    return f"The current price of {crypto_id} is {price} {currency.upper()}"
```

**Tool Registration Process:**
- Type hints (`crypto_id: str`) define parameter types for JSON-RPC schema
- Default values (`currency: str = "usd"`) make parameters optional
- Return type (`-> str`) specifies result format
- Docstring provides tool description to LLM

Sources: [all_agents_tutorials/scripts/mcp_server.py:1-66](), [all_agents_tutorials/mcp-tutorial.ipynb:87-91]()

## Tool Registration and Discovery

MCP servers expose their capabilities through a dynamic discovery mechanism. When a client connects, it can query for available tools, resources, and prompts.

### Tool Metadata Generation

```mermaid
flowchart TB
    subgraph "Tool Definition"
        code["@mcp.tool()<br/>async def get_crypto_price(crypto_id: str, currency: str = 'usd')"]
        docstring["Docstring:<br/>'Get current price of a cryptocurrency'"]
        types["Type Hints:<br/>crypto_id: str<br/>currency: str<br/>return: str"]
    end
    
    subgraph "Generated Metadata"
        schema["JSON Schema:<br/>{<br/>  name: 'get_crypto_price',<br/>  description: '...',<br/>  inputSchema: {<br/>    type: 'object',<br/>    properties: {<br/>      crypto_id: {type: 'string'},<br/>      currency: {type: 'string', default: 'usd'}<br/>    },<br/>    required: ['crypto_id']<br/>  }<br/>}"]
    end
    
    subgraph "Client Discovery"
        toolsList["tools/list request"]
        llmContext["LLM receives tool metadata<br/>in context"]
    end
    
    code --> schema
    docstring --> schema
    types --> schema
    schema --> toolsList
    toolsList --> llmContext
```

### Tool Invocation Parameters

The FastMCP framework automatically generates JSON schema from Python type hints:

| Python Type Hint | JSON Schema Type | Example Value |
|-----------------|------------------|---------------|
| `str` | `"string"` | `"bitcoin"` |
| `int` | `"integer"` | `42` |
| `float` | `"number"` | `3.14` |
| `bool` | `"boolean"` | `true` |
| `List[str]` | `"array"` with string items | `["bitcoin", "ethereum"]` |
| `Dict[str, Any]` | `"object"` | `{"key": "value"}` |

Default parameter values (like `currency: str = "usd"`) make parameters optional in the generated schema.

### Error Handling in Tools

The `get_crypto_price` implementation ([all_agents_tutorials/scripts/mcp_server.py:56-59]()) demonstrates proper error handling:

```python
try:
    async with httpx.AsyncClient() as client:
        response = await client.get(url, params=params)
        response.raise_for_status()  # HTTP errors
        data = response.json()
        
        if crypto_id not in data:  # Invalid input
            return f"Cryptocurrency '{crypto_id}' not found."
            
except httpx.HTTPStatusError as e:  # API errors
    return f"API Error: {e.response.status_code}"
except Exception as e:  # Other errors
    return f"Error fetching price data: {str(e)}"
```

Tools should return string error messages rather than raising exceptions, as this provides better context to the LLM.

Sources: [all_agents_tutorials/scripts/mcp_server.py:18-59](), [all_agents_tutorials/mcp-tutorial.ipynb:87-91]()

## Server Configuration and Deployment

MCP servers can be configured for different host applications through configuration files or programmatic setup.

### Claude Desktop Configuration

Claude Desktop discovers MCP servers through its configuration file. For the crypto price tracker:

**Configuration Location:** `~/Library/Application Support/Claude/claude_desktop_config.json` (macOS)

**Example Configuration:**
```json
{
  "mcpServers": {
    "crypto_price_tracker": {
      "command": "uv",
      "args": [
        "--directory",
        "/path/to/project",
        "run",
        "mcp_server.py"
      ]
    }
  }
}
```

**Configuration Parameters:**
- `command`: Executable to run the server (Python interpreter or `uv` package runner)
- `args`: Arguments passed to the command
- `env`: Optional environment variables for the server process

When Claude Desktop starts, it:
1. Spawns each configured server as a subprocess
2. Connects to the server via stdio transport
3. Queries available tools via `tools/list`
4. Presents tool capabilities to the Claude model

### Server Startup Process

```mermaid
flowchart TD
    config["Read claude_desktop_config.json"]
    spawn["Spawn server process:<br/>uv run mcp_server.py"]
    init["FastMCP initialization:<br/>mcp = FastMCP('crypto_price_tracker')"]
    register["Register decorated tools:<br/>@mcp.tool() functions"]
    listen["Start JSON-RPC listener:<br/>mcp.run()"]
    ready["Server ready for client requests"]
    
    config --> spawn
    spawn --> init
    init --> register
    register --> listen
    listen --> ready
```

Sources: [all_agents_tutorials/mcp-tutorial.ipynb:52-81]()

## Building Custom MCP Servers

The repository provides a complete example of building an MCP server from scratch.

### Development Workflow

**1. Project Setup** ([all_agents_tutorials/mcp-tutorial.ipynb:96-111]()):
```bash
# Install uv package manager
curl -LsSf https://astral.sh/uv/install.sh | sh

# Initialize project
uv init mcp-crypto-tracker
cd mcp-crypto-tracker

# Add dependencies
uv add mcp httpx python-dotenv
```

**2. Server Implementation** ([all_agents_tutorials/scripts/mcp_server.py]()):

```python
from mcp.server.fastmcp import FastMCP
import httpx

# Create server instance
mcp = FastMCP("crypto_price_tracker")

# Define tools with decorator
@mcp.tool()
async def get_crypto_price(crypto_id: str, currency: str = "usd") -> str:
    """Get current cryptocurrency price"""
    # Implementation using external API
    async with httpx.AsyncClient() as client:
        response = await client.get(url, params=params)
        return formatted_result

# Start server
if __name__ == "__main__":
    mcp.run()
```

**3. Testing Locally**:
```bash
# Run server directly
uv run mcp_server.py

# Server listens on stdio for JSON-RPC requests
```

**4. Claude Desktop Integration**:
- Add server configuration to `claude_desktop_config.json`
- Restart Claude Desktop to load the server
- Server tools appear in Claude's context

### Adding Multiple Tools

A single MCP server can expose multiple tools ([all_agents_tutorials/scripts/mcp_server.py:61]()):

```python
@mcp.tool()
async def get_crypto_price(crypto_id: str) -> str:
    """Get current price"""
    pass

@mcp.tool()
async def get_market_data(crypto_id: str) -> str:
    """Get detailed market data"""
    pass

@mcp.tool()
async def compare_cryptos(crypto_ids: List[str]) -> str:
    """Compare multiple cryptocurrencies"""
    pass
```

All decorated functions are automatically registered when the server starts.

Sources: [all_agents_tutorials/scripts/mcp_server.py:1-66](), [all_agents_tutorials/mcp-tutorial.ipynb:87-111]()

## MCP Resources and Prompts

Beyond tools, MCP servers can expose two other capability types: resources and prompts.

### Resources

Resources provide read-only data that the LLM can access. Unlike tools (which execute functions), resources return static or dynamically-generated content.

```python
@mcp.resource("crypto://prices/{crypto_id}")
async def get_price_resource(crypto_id: str) -> str:
    """Resource providing cryptocurrency price data"""
    # Return formatted data for LLM context
    return json.dumps(price_data)
```

**Resource Use Cases:**
- File contents
- Database query results
- Configuration data
- Documentation text

### Prompts

Prompts are reusable prompt templates that the LLM can invoke:

```python
@mcp.prompt()
def analyze_crypto_prompt(crypto_id: str) -> str:
    """Template for cryptocurrency analysis"""
    return f"""Analyze {crypto_id} considering:
    1. Current price trends
    2. Market capitalization
    3. Trading volume
    Use the get_crypto_price tool to fetch current data."""
```

**Prompt Use Cases:**
- Domain-specific analysis templates
- Multi-step reasoning workflows
- Structured output formats

### Capability Comparison

| Capability | Purpose | Execution | Example |
|------------|---------|-----------|---------|
| **Tools** | Execute functions, perform actions | Server-side code execution | `get_crypto_price()` |
| **Resources** | Provide data for context | Data retrieval | Price history JSON |
| **Prompts** | Reusable reasoning templates | Text template expansion | Analysis prompt |

Sources: [all_agents_tutorials/mcp-tutorial.ipynb:87-91]()

## Integration with Custom Agents

While Claude Desktop provides built-in MCP support, custom agents can also use MCP servers programmatically.

### Custom Agent Architecture

```mermaid
flowchart TB
    subgraph "Custom Agent"
        agent["Agent Logic<br/>(LangChain, custom)"]
        mcpClient["MCP Client Library"]
        tools["Tool Definitions"]
    end
    
    subgraph "MCP Server"
        server["FastMCP Server"]
        getCrypto["get_crypto_price tool"]
    end
    
    subgraph "LLM Provider"
        openai["OpenAI API"]
        claude["Claude API"]
    end
    
    agent --> mcpClient
    mcpClient -->|"JSON-RPC over stdio"| server
    server --> getCrypto
    agent --> tools
    tools --> openai
    tools --> claude
```

**Integration Pattern:**
1. Start MCP server as subprocess from agent code
2. Create MCP client connected to server's stdio
3. Query available tools via `tools/list`
4. Convert MCP tools to LLM function definitions
5. When LLM calls function, invoke via MCP `tools/call`
6. Return result to LLM for continued reasoning

### Client Library Usage

```python
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

# Start and connect to MCP server
server_params = StdioServerParameters(
    command="uv",
    args=["run", "mcp_server.py"]
)

async with stdio_client(server_params) as (read, write):
    async with ClientSession(read, write) as session:
        # Initialize connection
        await session.initialize()
        
        # Discover tools
        tools = await session.list_tools()
        
        # Call tool
        result = await session.call_tool(
            "get_crypto_price",
            arguments={"crypto_id": "bitcoin"}
        )
```

This pattern allows any Python application to use MCP servers, not just Claude Desktop.

Sources: [all_agents_tutorials/mcp-tutorial.ipynb:52-81]()

## Best Practices

**Tool Design:**
- Return string results for easy LLM consumption
- Include error messages in return values, not exceptions
- Use descriptive docstrings for tool discovery
- Define precise type hints for parameter validation

**Error Handling:**
- Catch and format API errors as strings ([all_agents_tutorials/scripts/mcp_server.py:56-59]())
- Validate inputs before external API calls
- Return user-friendly error descriptions

**Performance:**
- Use `async`/`await` for I/O operations ([all_agents_tutorials/scripts/mcp_server.py:19]())
- Implement timeouts for external API calls
- Consider caching for expensive operations

**Security:**
- Store API keys in environment variables
- Validate and sanitize user inputs
- Limit tool capabilities to necessary operations

Sources: [all_agents_tutorials/scripts/mcp_server.py:1-66](), [all_agents_tutorials/mcp-tutorial.ipynb:87-91]()

## MCP vs. Alternative Approaches

It's worth comparing MCP to alternative approaches for connecting AI models to external resources:

| Approach | Pros | Cons |
|----------|------|------|
| MCP | Standardized protocol, model-agnostic, extensible | Requires host server implementation |
| Function Calling APIs | Directly supported by some LLM providers | Vendor-specific, limited standardization |
| Custom Integrations | Highly specialized for specific needs | Labor-intensive, lacks reusability |
| Retrieval-Augmented Generation | Good for static knowledge | Less suitable for interactive tools |
| Agent Frameworks | End-to-end solutions | Often tied to specific LLM providers |

MCP aims to provide a balance of standardization, flexibility, and model-agnosticism that makes it suitable for a wide range of applications.

Sources: [all_agents_tutorials/mcp-tutorial.ipynb]()

## Conclusion

Model Context Protocol (MCP) provides a standardized way to connect AI models with external resources, enabling more capable and knowledgeable AI agents. By implementing MCP in your applications, you can give your models access to real-time data, tools, and external knowledge bases while maintaining a clean separation between model logic and resource access.

The protocol's extensibility makes it suitable for a wide range of applications, from simple data retrieval to complex interactive tools. As AI applications continue to evolve, MCP offers a structured approach to the challenging problem of integrating AI models with the broader digital ecosystem.

Sources: [all_agents_tutorials/mcp-tutorial.ipynb](), [images/mcp_architecture.png]()

---

# Page: Agent Architecture Patterns

# Agent Architecture Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [all_agents_tutorials/car_buyer_agent_langgraph.ipynb](all_agents_tutorials/car_buyer_agent_langgraph.ipynb)
- [all_agents_tutorials/memory-agent-tutorial.ipynb](all_agents_tutorials/memory-agent-tutorial.ipynb)
- [all_agents_tutorials/research_team_autogen.ipynb](all_agents_tutorials/research_team_autogen.ipynb)
- [all_agents_tutorials/simple_conversational_agent-pydanticai.ipynb](all_agents_tutorials/simple_conversational_agent-pydanticai.ipynb)
- [all_agents_tutorials/simple_data_analysis_agent_notebook-pydanticai.ipynb](all_agents_tutorials/simple_data_analysis_agent_notebook-pydanticai.ipynb)
- [images/car_buyer_agent_langgraph.png](images/car_buyer_agent_langgraph.png)
- [images/memory-enhanced-email-agent.svg](images/memory-enhanced-email-agent.svg)
- [images/subscribe-button.svg](images/subscribe-button.svg)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document describes the four core architectural patterns used throughout the GenAI_Agents repository for building AI agents with varying levels of complexity and capability. Each pattern represents a distinct approach to agent design, with specific code structures, framework integrations, and use cases.

For implementation details of specific frameworks, see [Agent Frameworks](#2). For simple beginner implementations, see [Simple Agent Implementations](#4). For complex task-specific agents, see [Task-Specific Agents](#5). For multi-agent coordination details, see [Multi-Agent Systems](#6).

## Pattern Overview

The repository implements four distinct architectural patterns, each optimized for different complexity levels and requirements:

| Pattern | Primary Framework | State Management | Complexity | Key Use Cases |
|---------|------------------|------------------|------------|---------------|
| Simple Agent | PydanticAI | Stateless/Message History | Low | Q&A, data analysis, basic conversations |
| State Machine | LangGraph | `TypedDict` state objects | Medium-High | Multi-step workflows, conditional logic |
| Multi-Agent | AutoGen | `GroupChat` shared context | High | Collaborative tasks, role specialization |
| Memory-Enhanced | LangChain + LangMem | Persistent memory stores | Medium-High | Personalization, learning from interactions |

**Comparison Diagram: Pattern Characteristics**

```mermaid
graph TB
    subgraph "Pattern Complexity Spectrum"
        Simple["Simple Agent<br/>Direct LLM calls<br/>Optional tools"]
        StateMachine["State Machine<br/>StateGraph workflow<br/>Conditional routing"]
        MultiAgent["Multi-Agent<br/>GroupChat coordination<br/>Speaker transitions"]
        Memory["Memory-Enhanced<br/>Memory stores<br/>Context retention"]
    end
    
    Simple --> StateMachine
    StateMachine --> MultiAgent
    StateMachine --> Memory
    
    Simple -.->|"PydanticAI<br/>Agent class"| SimpleTech["agent.run_sync()<br/>RunContext[Deps]"]
    StateMachine -.->|"LangGraph<br/>StateGraph"| StateTech["workflow.compile()<br/>MessagesState"]
    MultiAgent -.->|"AutoGen<br/>GroupChatManager"| MultiTech["GroupChat()<br/>allowed_transitions"]
    Memory -.->|"LangMem<br/>InMemoryStore"| MemTech["create_memory_tool()<br/>store.search()"]
```

Sources: [README.md:96-147](), [all_agents_tutorials/simple_conversational_agent-pydanticai.ipynb:1-307](), [all_agents_tutorials/car_buyer_agent_langgraph.ipynb:1-1200](), [all_agents_tutorials/research_team_autogen.ipynb:1-400](), [all_agents_tutorials/memory-agent-tutorial.ipynb:1-400]()

## Simple Agent Pattern

### Architecture

The Simple Agent Pattern uses direct LLM invocation with optional tool calls. This pattern is implemented primarily using **PydanticAI** and involves minimal orchestration overhead.

**Simple Agent Pattern Structure**

```mermaid
graph LR
    UserInput["User Input<br/>str"] --> Agent["Agent<br/>pydantic_ai.Agent"]
    Agent --> Model["LLM<br/>openai:gpt-4o-mini"]
    Agent -.->|"optional"| Tools["@agent.tool<br/>decorated functions"]
    Tools -.-> RunContext["RunContext[Deps]<br/>dependency injection"]
    Model --> AgentRunResult["AgentRunResult<br/>result.data"]
    AgentRunResult --> Output["Response<br/>str or structured"]
    
    History["Optional:<br/>message_history<br/>list[ModelMessage]"] -.-> Agent
```

Sources: [all_agents_tutorials/simple_conversational_agent-pydanticai.ipynb:85-220]()

### Key Components

#### Agent Class
The core `pydantic_ai.Agent` class handles LLM communication and tool orchestration:

```python
from pydantic_ai import Agent

agent = Agent(
    model='openai:gpt-4o-mini',
    system_prompt='You are a helpful AI assistant.',
    deps_type=Deps  # Optional dependency injection
)
```

Sources: [all_agents_tutorials/simple_conversational_agent-pydanticai.ipynb:141-144]()

#### Execution Methods
- `agent.run_sync(user_message, message_history=chat_history)` - Synchronous execution
- `agent.run(...)` - Asynchronous execution
- Returns `AgentRunResult[ModelMessage]` containing response and metadata

Sources: [all_agents_tutorials/simple_conversational_agent-pydanticai.ipynb:206-218]()

#### Tool Definition
Tools are defined using the `@agent.tool` decorator:

```python
@agent.tool
async def df_query(ctx: RunContext[Deps], query: str) -> str:
    """Tool docstring provides description to LLM"""
    return str(pd.eval(query, target=ctx.deps.df))
```

Sources: [all_agents_tutorials/simple_data_analysis_agent_notebook-pydanticai.ipynb:297-313]()

#### State Management
State is managed through:
1. **Message History**: `list[ModelMessage]` passed to each `run()` call
2. **Dependencies**: `RunContext[Deps]` for injecting external data/services
3. **No Persistent State**: Each invocation is independent unless history is provided

Sources: [all_agents_tutorials/simple_conversational_agent-pydanticai.ipynb:160-190]()

### Code Pattern Mapping

**Simple Agent Pattern: Code-to-Concept Mapping**

```mermaid
graph TB
    subgraph "User Code"
        CreateAgent["agent = Agent(model, system_prompt)"]
        DefineTools["@agent.tool decorator"]
        RunAgent["agent.run_sync(message, deps=deps)"]
        StoreHistory["store[session_id].append(result.new_messages_json())"]
    end
    
    subgraph "Framework Classes"
        AgentClass["pydantic_ai.Agent"]
        RunContextClass["pydantic_ai.RunContext[Deps]"]
        ResultClass["pydantic_ai.result.AgentRunResult"]
        MessageClass["pydantic_ai.messages.ModelMessage"]
    end
    
    subgraph "Execution Flow"
        LLMCall["LLM API call"]
        ToolExec["Tool execution if needed"]
        RetryLogic["ModelRetry on errors"]
    end
    
    CreateAgent --> AgentClass
    DefineTools --> RunContextClass
    RunAgent --> LLMCall
    LLMCall --> ToolExec
    ToolExec --> RetryLogic
    RetryLogic --> ResultClass
    ResultClass --> MessageClass
    MessageClass --> StoreHistory
```

Sources: [all_agents_tutorials/simple_conversational_agent-pydanticai.ipynb:141-190](), [all_agents_tutorials/simple_data_analysis_agent_notebook-pydanticai.ipynb:250-337]()

### When to Use

Use the Simple Agent Pattern when:
- Task requires single LLM call or simple tool usage
- No complex state transitions needed
- Linear conversation flow is sufficient
- Type safety and validation are priorities (PydanticAI strength)
- Quick prototyping is needed

**Example Applications**: Basic Q&A ([README.md:163-168]()), data analysis queries ([README.md:170-178]()), simple conversational interfaces ([README.md:152-161]())

Sources: [README.md:150-178](), [all_agents_tutorials/simple_conversational_agent-pydanticai.ipynb:24-72]()

## State Machine Pattern

### Architecture

The State Machine Pattern uses **LangGraph**'s `StateGraph` to orchestrate complex, multi-step workflows with conditional routing. State flows through nodes, with edges determining transitions based on state values.

**State Machine Pattern Structure**

```mermaid
graph TB
    Input["User Input"] --> StateInit["State Initialization<br/>TypedDict/MessagesState"]
    StateInit --> Node1["Node 1<br/>def function(state: State)"]
    Node1 --> StateUpdate1["State Update<br/>return dict"]
    StateUpdate1 --> ConditionalEdge["Conditional Edge<br/>def route_fn(state)"]
    ConditionalEdge -->|"condition A"| Node2A["Node 2A<br/>process()"]
    ConditionalEdge -->|"condition B"| Node2B["Node 2B<br/>alternative()"]
    Node2A --> StateUpdate2["State Update"]
    Node2B --> StateUpdate2
    StateUpdate2 --> FinalCheck{{"More steps?"}}
    FinalCheck -->|"yes"| Node3["Node 3"]
    FinalCheck -->|"no"| END["END"]
    Node3 --> StateUpdate3["State Update"]
    StateUpdate3 --> FinalCheck
    
    START["START"] --> StateInit
```

Sources: [all_agents_tutorials/car_buyer_agent_langgraph.ipynb:593-608]()

### Key Components

#### State Definition
State is defined using `TypedDict` or by extending `MessagesState`:

```python
from langgraph.graph import MessagesState
from typing import TypedDict

class State(MessagesState):
    """Extends MessagesState for message handling"""
    user_needs: str
    web_interfaces: List[WebsiteInterface]
    listings: List[Dict[str, str]]
    selected_listing: Dict[str, str]
    next_node: str
```

Sources: [all_agents_tutorials/car_buyer_agent_langgraph.ipynb:600-608]()

#### Node Functions
Nodes are Python functions that receive state and return state updates:

```python
def ask_user_needs(state: State) -> State:
    """Node function processes state and returns updates"""
    messages = state.get("messages", [])
    # Process with LLM
    response = USER_NEEDS_GPT.invoke(messages)
    # Return state updates
    return {
        "user_needs": response.user_needs,
        "next_node": response.next_step
    }
```

Sources: [all_agents_tutorials/car_buyer_agent_langgraph.ipynb:692-850]()

#### Graph Construction
`StateGraph` builds the workflow:

```python
from langgraph.graph import StateGraph, START, END

workflow = StateGraph(State)
workflow.add_node("ask_user_needs", ask_user_needs)
workflow.add_node("build_filters", build_filters)
workflow.add_edge(START, "ask_user_needs")
workflow.add_conditional_edges(
    "ask_user_needs",
    route_based_on_needs,
    {
        "build_filters": "build_filters",
        END: END
    }
)
graph = workflow.compile()
```

Sources: [all_agents_tutorials/car_buyer_agent_langgraph.ipynb:850-1000]()

#### Conditional Routing
Router functions determine next node based on state:

```python
def route_based_on_triage(state):
    if state["triage_result"] == "respond":
        return "response_agent"
    else:
        return END
```

Sources: [all_agents_tutorials/memory-agent-tutorial.ipynb:288-292]()

### State Machine Code Mapping

**State Machine Pattern: Implementation Details**

```mermaid
graph TB
    subgraph "State Definition"
        StateClass["class State(MessagesState):<br/>user_needs: str<br/>next_node: str"]
        TypedDictBase["TypedDict base class"]
    end
    
    subgraph "Node Implementation"
        NodeFunc["def node_function(state: State):"]
        LLMCall["llm.invoke(messages)"]
        StateReturn["return {'key': 'value'}"]
    end
    
    subgraph "Graph Construction"
        CreateGraph["workflow = StateGraph(State)"]
        AddNodes["workflow.add_node('name', func)"]
        AddEdges["workflow.add_edge(START, 'node')"]
        ConditionalEdges["workflow.add_conditional_edges()"]
        CompileGraph["graph = workflow.compile()"]
    end
    
    subgraph "Execution"
        Invoke["graph.invoke({'messages': [...]})"]
        StateFlow["State flows through nodes"]
        FinalState["Returns final State"]
    end
    
    StateClass --> NodeFunc
    NodeFunc --> LLMCall
    LLMCall --> StateReturn
    StateReturn --> StateFlow
    CreateGraph --> AddNodes
    AddNodes --> AddEdges
    AddEdges --> ConditionalEdges
    ConditionalEdges --> CompileGraph
    CompileGraph --> Invoke
    Invoke --> StateFlow
    StateFlow --> FinalState
```

Sources: [all_agents_tutorials/car_buyer_agent_langgraph.ipynb:147-850](), [all_agents_tutorials/memory-agent-tutorial.ipynb:102-303]()

### Advanced Features

#### Structured Outputs
Use Pydantic models for LLM responses within nodes:

```python
from pydantic import BaseModel

class Router(BaseModel):
    reasoning: str
    classification: Literal["ignore", "respond", "notify"]

llm_router = llm.with_structured_output(Router)
result = llm_router.invoke(messages)
```

Sources: [all_agents_tutorials/memory-agent-tutorial.ipynb:125-131]()

#### Subgraphs
LangGraph supports nested graphs for complex workflows:

```python
from langgraph.prebuilt import create_react_agent

response_agent = create_react_agent(
    tools=tools,
    prompt=create_agent_prompt,
    store=store,
    model=llm
)
workflow.add_node("response_agent", response_agent)
```

Sources: [all_agents_tutorials/memory-agent-tutorial.ipynb:249-266]()

### When to Use

Use the State Machine Pattern when:
- Workflow requires multiple sequential steps
- Conditional logic determines execution path
- State must be passed between processing stages
- Complex decision trees are needed
- Human-in-the-loop interactions are required

**Example Applications**: Car buyer agent ([README.md:139-140]()), project manager ([README.md:113-114]()), contract analysis ([README.md:115-116]()), E2E testing ([README.md:117-118]())

Sources: [README.md:96-147](), [all_agents_tutorials/car_buyer_agent_langgraph.ipynb:1-1200]()

## Multi-Agent Pattern

### Architecture

The Multi-Agent Pattern uses **AutoGen**'s `GroupChat` to coordinate multiple specialized agents communicating through a shared conversation context. A `GroupChatManager` orchestrates speaker transitions based on defined rules.

**Multi-Agent Pattern Structure**

```mermaid
graph TB
    Task["User Task"] --> Manager["GroupChatManager<br/>manages speaker selection"]
    Manager --> GroupChat["GroupChat<br/>shared message context"]
    
    GroupChat --> Agent1["UserProxyAgent<br/>'Admin'<br/>human_input_mode=ALWAYS"]
    GroupChat --> Agent2["AssistantAgent<br/>'Planner'<br/>creates execution plans"]
    GroupChat --> Agent3["AssistantAgent<br/>'Developer'<br/>writes code"]
    GroupChat --> Agent4["UserProxyAgent<br/>'Executor'<br/>runs code<br/>code_execution_config"]
    GroupChat --> Agent5["AssistantAgent<br/>'Quality_assurance'<br/>validates results"]
    
    Agent1 --> Manager
    Agent2 --> Manager
    Agent3 --> Manager
    Agent4 --> Manager
    Agent5 --> Manager
    
    Manager -->|"allowed_transitions<br/>dict"| SpeakerSelection["Next Speaker Selection"]
    SpeakerSelection --> GroupChat
```

Sources: [all_agents_tutorials/research_team_autogen.ipynb:88-255]()

### Key Components

#### Agent Types

**AssistantAgent** - AI-powered agents with specific roles:

```python
from autogen.agentchat import AssistantAgent

developer = AssistantAgent(
    name="Developer",
    llm_config=gpt4_config,
    system_message="""You are an AI developer...""",
    description="""Call this Agent if: You need to write code."""
)
```

**UserProxyAgent** - Agents that can execute code or get human input:

```python
from autogen.agentchat import UserProxyAgent

executor = UserProxyAgent(
    name="Executor",
    system_message="Execute code written by developer",
    human_input_mode="NEVER",
    code_execution_config={
        "last_n_messages": 20,
        "work_dir": "dream",
        "use_docker": True
    }
)
```

Sources: [all_agents_tutorials/research_team_autogen.ipynb:140-218]()

#### GroupChat Configuration

```python
from autogen.agentchat import GroupChat, GroupChatManager

# Define allowed transitions between agents
allowed_transitions = {
    user_proxy: [planner, quality_assurance],
    planner: [user_proxy, developer, quality_assurance],
    developer: [executor, quality_assurance, user_proxy],
    executor: [developer],
    quality_assurance: [planner, developer, executor, user_proxy]
}

groupchat = GroupChat(
    agents=[user_proxy, developer, planner, executor, quality_assurance],
    allowed_or_disallowed_speaker_transitions=allowed_transitions,
    speaker_transitions_type="allowed",
    messages=[],
    max_round=30,
    send_introductions=True
)

manager = GroupChatManager(
    groupchat=groupchat,
    llm_config=gpt4_config,
    system_message="You are the manager of a research group"
)
```

Sources: [all_agents_tutorials/research_team_autogen.ipynb:234-254]()

#### Execution Flow

```python
user_proxy.initiate_chat(
    manager,
    message="Research and implement solution for X"
)
```

The manager handles:
1. Message routing between agents
2. Speaker selection based on `allowed_transitions`
3. Conversation history maintenance
4. Termination conditions (max rounds)

Sources: [all_agents_tutorials/research_team_autogen.ipynb:88-255]()

### Multi-Agent Code Mapping

**Multi-Agent Pattern: Agent Coordination**

```mermaid
graph TB
    subgraph "Agent Definitions"
        Admin["UserProxyAgent('Admin')<br/>human_input_mode='ALWAYS'"]
        Planner["AssistantAgent('Planner')<br/>system_message='create plans'"]
        Developer["AssistantAgent('Developer')<br/>system_message='write code'"]
        Executor["UserProxyAgent('Executor')<br/>code_execution_config"]
        QA["AssistantAgent('Quality_assurance')"]
    end
    
    subgraph "Transition Rules"
        TransDict["allowed_transitions = {<br/>user_proxy: [planner, qa],<br/>planner: [user_proxy, dev, qa],<br/>...<br/>}"]
    end
    
    subgraph "Group Coordination"
        GC["GroupChat(<br/>agents=[...],<br/>allowed_transitions=dict,<br/>speaker_transitions_type='allowed'<br/>)"]
        Manager["GroupChatManager(<br/>groupchat=gc,<br/>llm_config=config<br/>)"]
    end
    
    subgraph "Execution"
        InitChat["user_proxy.initiate_chat(<br/>manager,<br/>message='task'<br/>)"]
        SpeakerSelect["Manager selects next speaker<br/>based on transitions"]
        AgentReply["Selected agent replies"]
        Loop["Continue until max_round<br/>or termination"]
    end
    
    Admin --> GC
    Planner --> GC
    Developer --> GC
    Executor --> GC
    QA --> GC
    TransDict --> GC
    GC --> Manager
    Manager --> InitChat
    InitChat --> SpeakerSelect
    SpeakerSelect --> AgentReply
    AgentReply --> SpeakerSelect
    SpeakerSelect --> Loop
```

Sources: [all_agents_tutorials/research_team_autogen.ipynb:88-255]()

### Speaker Transition Control

The `allowed_transitions` dictionary strictly controls which agent can speak after another:

```python
allowed_transitions = {
    user_proxy: [planner, quality_assurance],     # Admin can trigger planner or QA
    planner: [user_proxy, developer, quality_assurance],  # Planner can request input, send to dev, or QA
    developer: [executor, quality_assurance, user_proxy], # Dev sends code to executor
    executor: [developer],                         # Executor only responds to developer
    quality_assurance: [planner, developer, executor, user_proxy]  # QA can redirect anywhere
}
```

This creates a controlled workflow preventing random agent interactions and ensuring logical task progression.

Sources: [all_agents_tutorials/research_team_autogen.ipynb:234-240]()

### When to Use

Use the Multi-Agent Pattern when:
- Task benefits from role specialization (planning, coding, testing, QA)
- Parallel processing or different perspectives needed
- Complex tasks require division of labor
- Code execution must be isolated from planning/reasoning
- Human oversight at specific checkpoints is required

**Example Applications**: Research team ([README.md:128-129]()), database discovery ([README.md:132-133]()), collaborative content generation ([README.md:137-138]())

Sources: [README.md:96-147](), [all_agents_tutorials/research_team_autogen.ipynb:1-400]()

## Memory-Enhanced Pattern

### Architecture

The Memory-Enhanced Pattern augments agent architectures with persistent memory systems, enabling context retention across sessions and learning from interactions. Implemented using **LangMem** with **InMemoryStore** (or database-backed stores).

**Memory-Enhanced Pattern Structure**

```mermaid
graph TB
    Input["Email/Query"] --> Triage["Triage Node<br/>classifies input"]
    Triage --> MemoryRetrieval["store.search()<br/>retrieve relevant context"]
    MemoryRetrieval --> SemanticMem["Semantic Memory<br/>namespace: (app, user, 'collection')<br/>facts and contacts"]
    MemoryRetrieval --> EpisodicMem["Episodic Memory<br/>namespace: (app, user, 'examples')<br/>past interactions"]
    
    SemanticMem --> DecisionNode{{"Classification<br/>Decision"}}
    EpisodicMem --> DecisionNode
    
    DecisionNode -->|"respond"| ResponseAgent["Response Agent<br/>create_react_agent"]
    DecisionNode -->|"ignore/notify"| END["END"]
    
    ResponseAgent --> MemoryTools["Memory Tools<br/>search_memory_tool<br/>manage_memory_tool"]
    MemoryTools --> SemanticMem
    
    ResponseAgent --> ProceduralMem["Procedural Memory<br/>namespace: (app, user, 'prompts')<br/>system_prompt retrieval"]
    ProceduralMem --> PromptOptimizer["Prompt Optimizer<br/>updates prompts based on feedback"]
    
    Feedback["User Feedback"] --> PromptOptimizer
    PromptOptimizer --> ProceduralMem
    
    ResponseAgent --> Output["Response"]
```

Sources: [all_agents_tutorials/memory-agent-tutorial.ipynb:1-400]()

### Memory Types

#### Semantic Memory
Stores factual knowledge and context:

```python
from langgraph.store.memory import InMemoryStore

store = InMemoryStore(index={"embed": "openai:text-embedding-3-small"})

# Namespace: (domain, user_id, memory_type)
namespace = ("email_assistant", user_id, "collection")

# Create memory tools
search_memory_tool = create_search_memory_tool(
    namespace=("email_assistant", "{langgraph_user_id}", "collection")
)
manage_memory_tool = create_manage_memory_tool(
    namespace=("email_assistant", "{langgraph_user_id}", "collection")
)
```

Sources: [all_agents_tutorials/memory-agent-tutorial.ipynb:69-86](), [all_agents_tutorials/memory-agent-tutorial.ipynb:229-233]()

#### Episodic Memory
Stores past examples for few-shot learning:

```python
def triage_email(state: State, config: dict, store: InMemoryStore) -> dict:
    email = state["email_input"]
    user_id = config["configurable"]["langgraph_user_id"]
    namespace = ("email_assistant", user_id, "examples")
    
    # Retrieve relevant examples
    examples = store.search(namespace, query=str(email))
    formatted_examples = format_few_shot_examples(examples)
    
    # Use examples in prompt
    prompt = prompt_template.format(examples=formatted_examples, **email)
    result = llm_router.invoke([HumanMessage(content=prompt)])
    return {"triage_result": result.classification}
```

Sources: [all_agents_tutorials/memory-agent-tutorial.ipynb:163-189]()

#### Procedural Memory
Stores and improves system prompts:

```python
def create_agent_prompt(state, config, store):
    user_id = config["configurable"]["langgraph_user_id"]
    
    # Get current prompt from procedural memory
    system_prompt = store.get(
        ("email_assistant", user_id, "prompts"),
        "response_prompt"
    ).value
    
    return [{"role": "system", "content": system_prompt}] + state['messages']
```

Sources: [all_agents_tutorials/memory-agent-tutorial.ipynb:251-258]()

### Memory Integration Code Mapping

**Memory-Enhanced Pattern: Store Operations**

```mermaid
graph TB
    subgraph "Store Initialization"
        CreateStore["store = InMemoryStore(<br/>index={'embed': 'openai:text-embedding-3-small'}<br/>)"]
    end
    
    subgraph "Namespace Definition"
        NamespaceStructure["tuple: (domain, user_id, memory_type)<br/>e.g., ('email_assistant', '123', 'collection')"]
    end
    
    subgraph "Memory Operations"
        SearchOp["store.search(namespace, query=str)"]
        GetOp["store.get(namespace, key)"]
        PutOp["store.put(namespace, key, value)"]
    end
    
    subgraph "LangMem Tools"
        SearchTool["create_search_memory_tool(<br/>namespace=(...)<br/>)"]
        ManageTool["create_manage_memory_tool(<br/>namespace=(...)<br/>)"]
    end
    
    subgraph "Graph Integration"
        CompileGraph["graph = workflow.compile(store=store)"]
        NodeAccess["def node(state, config, store):<br/>store.search(...)"]
    end
    
    CreateStore --> SearchOp
    CreateStore --> GetOp
    CreateStore --> PutOp
    NamespaceStructure --> SearchOp
    NamespaceStructure --> GetOp
    SearchOp --> SearchTool
    PutOp --> ManageTool
    SearchTool --> CompileGraph
    CompileGraph --> NodeAccess
```

Sources: [all_agents_tutorials/memory-agent-tutorial.ipynb:69-303]()

### Memory Namespace Structure

Memory is organized using three-level namespaces:

| Level | Purpose | Example Values |
|-------|---------|----------------|
| 1. Domain | Application identifier | `"email_assistant"`, `"chat_bot"` |
| 2. User ID | User/session identifier | `"{langgraph_user_id}"`, `"user_123"` |
| 3. Memory Type | Type of memory | `"collection"` (semantic), `"examples"` (episodic), `"prompts"` (procedural) |

This structure enables:
- User-specific memory isolation
- Memory type segregation
- Efficient retrieval via embeddings

Sources: [all_agents_tutorials/memory-agent-tutorial.ipynb:163-189]()

### Memory Tools in Action

Memory tools are registered with LangGraph agents:

```python
@tool
def write_email(to: str, subject: str, content: str) -> str:
    """Write and send an email."""
    return f"Email sent to {to}"

@tool
def check_calendar_availability(day: str) -> str:
    """Check calendar availability."""
    return f"Available times on {day}: 9:00 AM, 2:00 PM"

# Create memory tools
manage_memory_tool = create_manage_memory_tool(
    namespace=("email_assistant", "{langgraph_user_id}", "collection")
)
search_memory_tool = create_search_memory_tool(
    namespace=("email_assistant", "{langgraph_user_id}", "collection")
)

tools = [write_email, check_calendar_availability, manage_memory_tool, search_memory_tool]

# Agent can now search and manage memory alongside other tools
response_agent = create_react_agent(
    tools=tools,
    prompt=create_agent_prompt,
    store=store,
    model=llm
)
```

Sources: [all_agents_tutorials/memory-agent-tutorial.ipynb:204-266]()

### When to Use

Use the Memory-Enhanced Pattern when:
- Agent needs to remember facts across sessions
- Personalization based on user history is required
- System should learn from past examples
- Behavioral patterns should improve over time
- Context from previous interactions is valuable

**Example Applications**: Email agent ([README.md:133-134]()), conversational AI with memory ([README.md:123-124]()), customer support with history ([README.md:109-110]())

Sources: [README.md:96-147](), [all_agents_tutorials/memory-agent-tutorial.ipynb:1-400]()

## Pattern Comparison and Selection

### Decision Matrix

**Pattern Selection Guide**

```mermaid
graph TB
    Start{{"Task<br/>Requirements"}}
    
    Start -->|"Single LLM call<br/>Simple tools"| SimpleCheck{{"Need type<br/>safety?"}}
    SimpleCheck -->|"yes"| Simple["Simple Agent Pattern<br/>PydanticAI"]
    SimpleCheck -->|"no"| SimpleLang["Simple with LangChain"]
    
    Start -->|"Multi-step workflow<br/>Conditional logic"| StateCheck{{"Need memory<br/>across sessions?"}}
    StateCheck -->|"no"| StateMachine["State Machine Pattern<br/>LangGraph"]
    StateCheck -->|"yes"| MemoryEnhanced["Memory-Enhanced Pattern<br/>LangGraph + LangMem"]
    
    Start -->|"Role specialization<br/>Parallel processing"| MultiAgent["Multi-Agent Pattern<br/>AutoGen"]
    
    Start -->|"Code execution<br/>required"| CodeCheck{{"Isolated<br/>execution?"}}
    CodeCheck -->|"yes"| MultiAgent
    CodeCheck -->|"no"| StateMachine
```

Sources: [README.md:96-147]()

### Complexity vs. Capability Trade-offs

| Pattern | Setup Complexity | Runtime Overhead | Flexibility | Debugging Difficulty |
|---------|-----------------|------------------|-------------|---------------------|
| Simple Agent | Low | Minimal | Low | Easy |
| State Machine | Medium | Medium | High | Medium |
| Multi-Agent | High | High | Very High | Hard |
| Memory-Enhanced | Medium-High | Medium-High | High | Medium-Hard |

### Framework Dependencies

**Framework Usage by Pattern**

```mermaid
graph LR
    subgraph "Core Dependencies"
        PydanticAI["pydantic-ai"]
        LangChain["langchain<br/>langchain-core"]
        LangGraph["langgraph<br/>langgraph-checkpoint"]
        AutoGen["autogen"]
        LangMem["langmem"]
    end
    
    subgraph "Patterns"
        Simple["Simple Agent"]
        State["State Machine"]
        Multi["Multi-Agent"]
        Memory["Memory-Enhanced"]
    end
    
    PydanticAI --> Simple
    LangGraph --> State
    LangChain --> State
    AutoGen --> Multi
    LangGraph --> Memory
    LangChain --> Memory
    LangMem --> Memory
```

Sources: [requirements.txt:1-89]()

### Migration Paths

Agents often evolve between patterns as requirements change:

1. **Simple → State Machine**: When linear flow becomes insufficient
   - Add `StateGraph` wrapper around simple agent
   - Convert function calls to nodes
   - Add conditional routing

2. **State Machine → Memory-Enhanced**: When personalization needed
   - Integrate `InMemoryStore`
   - Add memory tools to existing agent
   - Implement namespace structure

3. **State Machine → Multi-Agent**: When task requires specialization
   - Extract nodes into separate `AssistantAgent` instances
   - Define `allowed_transitions` based on previous edge logic
   - Wrap in `GroupChat` + `GroupChatManager`

Sources: [README.md:96-147]()

### Pattern Combination

Patterns can be combined within a single application:

- **State Machine + Memory**: Most LangGraph implementations ([all_agents_tutorials/memory-agent-tutorial.ipynb:1-400]())
- **Multi-Agent + State Machine**: AutoGen agents can internally use LangGraph workflows
- **Simple + State Machine**: State machine nodes can invoke simple PydanticAI agents for subtasks

Sources: [all_agents_tutorials/memory-agent-tutorial.ipynb:249-303]()

## Implementation Checklist

### Simple Agent Pattern
- [ ] Define `Agent` with model and system prompt
- [ ] Implement tools with `@agent.tool` decorator
- [ ] Set up dependency injection with `Deps` dataclass
- [ ] Handle message history storage
- [ ] Implement retry logic with `ModelRetry` if needed

### State Machine Pattern
- [ ] Define state class extending `TypedDict` or `MessagesState`
- [ ] Implement node functions with signature `(state: State) -> dict`
- [ ] Create `StateGraph` and add nodes
- [ ] Define edges and conditional routing
- [ ] Compile graph with `workflow.compile()`
- [ ] Test state transitions

### Multi-Agent Pattern
- [ ] Define specialized agents (`AssistantAgent`, `UserProxyAgent`)
- [ ] Configure `code_execution_config` for executor agents
- [ ] Define `allowed_transitions` dictionary
- [ ] Create `GroupChat` with transition rules
- [ ] Initialize `GroupChatManager`
- [ ] Test speaker transitions

### Memory-Enhanced Pattern
- [ ] Initialize `InMemoryStore` with embedding index
- [ ] Define namespace structure (domain, user_id, memory_type)
- [ ] Create memory tools with `create_search_memory_tool()` and `create_manage_memory_tool()`
- [ ] Integrate memory retrieval in relevant nodes
- [ ] Compile graph with `store` parameter
- [ ] Implement feedback loops for procedural memory updates

Sources: [README.md:96-147](), [all_agents_tutorials/simple_conversational_agent-pydanticai.ipynb:1-307](), [all_agents_tutorials/car_buyer_agent_langgraph.ipynb:1-1200](), [all_agents_tutorials/research_team_autogen.ipynb:1-400](), [all_agents_tutorials/memory-agent-tutorial.ipynb:1-400]()

---

# Page: Simple Agent Implementations

# Simple Agent Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [all_agents_tutorials/simple_conversational_agent-pydanticai.ipynb](all_agents_tutorials/simple_conversational_agent-pydanticai.ipynb)
- [all_agents_tutorials/simple_data_analysis_agent_notebook-pydanticai.ipynb](all_agents_tutorials/simple_data_analysis_agent_notebook-pydanticai.ipynb)

</details>



## Purpose and Scope

This page documents the foundational agent implementations in the repository that demonstrate core concepts with minimal complexity. These agents follow the **Simple Agent Pattern** where user input flows directly to an LLM with optional tool integration, without complex state machines or multi-agent coordination. 

The two primary implementations covered are:
- **Conversational Agent**: Maintains conversation context across multiple interactions using message history
- **Data Analysis Agent**: Queries structured data (Pandas DataFrames) using natural language with custom tool integration

For more complex workflow-based agents that use state machines, see Task-Specific Agents ([#5](#5)). For multi-agent collaborative systems, see Multi-Agent Systems ([#6](#6)). For framework-specific details on PydanticAI, see PydanticAI Architecture ([#2.2](#2.2)).

---

## Simple Agent Pattern Overview

The Simple Agent Pattern represents the most straightforward agent architecture in the repository. It consists of direct LLM invocation with optional tool calls, suitable for tasks that don't require complex state management or multi-step workflows.

### Architecture Diagram

```mermaid
graph TB
    UserInput["User Input<br/>(Natural Language)"]
    Agent["Agent Instance<br/>pydantic_ai.Agent"]
    SystemPrompt["System Prompt<br/>system_prompt parameter"]
    MessageHistory["Message History<br/>ModelMessage list"]
    Tools["Optional Tools<br/>@agent.tool decorator"]
    LLM["Language Model<br/>openai:gpt-4o-mini"]
    Response["Response<br/>AgentRunResult"]
    
    UserInput --> Agent
    SystemPrompt --> Agent
    MessageHistory --> Agent
    Agent --> LLM
    LLM --> Tools
    Tools --> LLM
    LLM --> Response
    
    style Agent fill:#f9f9f9
    style Tools fill:#f9f9f9
```

**Sources**: [all_agents_tutorials/simple_conversational_agent-pydanticai.ipynb:141-144](), [all_agents_tutorials/simple_data_analysis_agent_notebook-pydanticai.ipynb:266-276]()

### Pattern Characteristics

| Characteristic | Description | Implementation |
|----------------|-------------|----------------|
| **Invocation Model** | Direct, synchronous or asynchronous call | `agent.run_sync()` or `agent.run()` |
| **State Management** | Stateless or simple message history | `message_history` parameter |
| **Tool Integration** | Optional, single-step tool calls | `@agent.tool` decorator |
| **Control Flow** | Linear, no conditional routing | Single LLM call with optional tool use |
| **Complexity** | Minimal, suitable for learning | ~100-200 lines of code |

**Sources**: [all_agents_tutorials/simple_conversational_agent-pydanticai.ipynb:1-307](), [all_agents_tutorials/simple_data_analysis_agent_notebook-pydanticai.ipynb:1-435]()

---

## Conversational Agent Implementation

The conversational agent demonstrates context-aware conversations by maintaining message history across multiple interactions. This implementation uses PydanticAI's `Agent` class with an in-memory message store.

### System Architecture

```mermaid
graph LR
    subgraph "User Interaction Layer"
        UserQuery["User Query<br/>session_id + message"]
    end
    
    subgraph "Agent Layer"
        AskWithHistory["ask_with_history()<br/>Line 206"]
        GetHistory["get_chat_history()<br/>Line 171"]
        StoreMessages["store_messages_in_history()<br/>Line 182"]
    end
    
    subgraph "Storage Layer"
        Store["store: dict[str, list[bytes]]<br/>Line 164"]
        Session["Session Management<br/>create_session_if_not_exists()"]
    end
    
    subgraph "PydanticAI Components"
        AgentInstance["Agent<br/>model='openai:gpt-4o-mini'<br/>Line 141"]
        RunSync["agent.run_sync()<br/>Line 213"]
        ModelMessage["ModelMessage<br/>pydantic_ai.messages"]
    end
    
    UserQuery --> AskWithHistory
    AskWithHistory --> GetHistory
    GetHistory --> Store
    Store --> Session
    GetHistory --> ModelMessage
    ModelMessage --> RunSync
    AskWithHistory --> RunSync
    RunSync --> AgentInstance
    RunSync --> StoreMessages
    StoreMessages --> Store
    
    style Store fill:#f9f9f9
    style AgentInstance fill:#f9f9f9
```

**Sources**: [all_agents_tutorials/simple_conversational_agent-pydanticai.ipynb:164-219]()

### Core Components

#### Agent Initialization

The agent is created with minimal configuration:

```
Agent(
    model='openai:gpt-4o-mini',
    system_prompt='You are a helpful AI assistant.'
)
```

Located at [all_agents_tutorials/simple_conversational_agent-pydanticai.ipynb:141-144]()

#### Message Storage Schema

The storage layer uses a simple dictionary structure:

| Component | Type | Purpose |
|-----------|------|---------|
| `store` | `dict[str, list[bytes]]` | Maps session IDs to serialized message lists |
| Session Key | `str` | Unique identifier for each conversation (e.g., `'user_123'`) |
| Message Data | `list[bytes]` | Serialized `ModelMessage` objects via `ModelMessagesTypeAdapter` |

**Sources**: [all_agents_tutorials/simple_conversational_agent-pydanticai.ipynb:164]()

#### Message History Flow

```mermaid
sequenceDiagram
    participant User
    participant ask_with_history
    participant get_chat_history
    participant store
    participant Agent
    participant store_messages_in_history
    
    User->>ask_with_history: "What was my previous message?"
    ask_with_history->>get_chat_history: session_id
    get_chat_history->>store: Retrieve bytes
    store-->>get_chat_history: list[bytes]
    get_chat_history->>get_chat_history: ModelMessagesTypeAdapter.validate_json()
    get_chat_history-->>ask_with_history: list[ModelMessage]
    ask_with_history->>Agent: run_sync(message, message_history)
    Agent-->>ask_with_history: AgentRunResult
    ask_with_history->>store_messages_in_history: session_id, result
    store_messages_in_history->>store: Store new_messages_json()
    ask_with_history-->>User: Response
```

**Sources**: [all_agents_tutorials/simple_conversational_agent-pydanticai.ipynb:206-218]()

### Key Functions

| Function | Location | Purpose | Return Type |
|----------|----------|---------|-------------|
| `create_session_if_not_exists()` | Line 166 | Initialize session in store | `None` |
| `get_chat_history()` | Line 171 | Retrieve and deserialize messages | `list[ModelMessage]` |
| `store_messages_in_history()` | Line 182 | Serialize and store new messages | `None` |
| `ask_with_history()` | Line 206 | Main entry point for conversations | `AgentRunResult[ModelMessage]` |

**Sources**: [all_agents_tutorials/simple_conversational_agent-pydanticai.ipynb:166-218]()

### Message Serialization Pattern

The implementation uses `ModelMessagesTypeAdapter` for serialization:

1. **Storage**: `run_result.new_messages_json()` converts messages to `bytes`
2. **Retrieval**: `ModelMessagesTypeAdapter.validate_json(msg_group)` deserializes from `bytes`
3. **Flattening**: `chain.from_iterable()` combines multiple message groups into a single list

Located at [all_agents_tutorials/simple_conversational_agent-pydanticai.ipynb:177-180](), [all_agents_tutorials/simple_conversational_agent-pydanticai.ipynb:190]()

---

## Data Analysis Agent Implementation

The data analysis agent enables natural language querying of Pandas DataFrames using custom tool integration and retry logic. Unlike the conversational agent, this implementation demonstrates tool creation, dependency injection, and error handling.

### System Architecture

```mermaid
graph TB
    subgraph "Input Layer"
        Question["User Question<br/>Natural Language"]
    end
    
    subgraph "Agent Layer"
        AskAgent["ask_agent()<br/>Line 330"]
        AgentInstance["Agent<br/>deps_type=Deps<br/>retries=10<br/>Line 266"]
        RunSync["agent.run_sync()<br/>Line 334"]
    end
    
    subgraph "Dependency Injection"
        Deps["@dataclass Deps<br/>df: pd.DataFrame<br/>Line 254"]
        DataFrame["DataFrame Instance<br/>Car Sales Data"]
    end
    
    subgraph "Tool Layer"
        DfQuery["@agent.tool<br/>df_query()<br/>Line 297"]
        PdEval["pd.eval(query, target=df)<br/>Line 309"]
        ModelRetry["ModelRetry Exception<br/>Line 312"]
    end
    
    subgraph "LLM Layer"
        GPT4oMini["openai:gpt-4o-mini"]
    end
    
    Question --> AskAgent
    AskAgent --> Deps
    DataFrame --> Deps
    Deps --> RunSync
    AskAgent --> RunSync
    RunSync --> AgentInstance
    AgentInstance --> GPT4oMini
    GPT4oMini --> DfQuery
    DfQuery --> PdEval
    PdEval --> ModelRetry
    ModelRetry --> GPT4oMini
    
    style Deps fill:#f9f9f9
    style DfQuery fill:#f9f9f9
    style AgentInstance fill:#f9f9f9
```

**Sources**: [all_agents_tutorials/simple_data_analysis_agent_notebook-pydanticai.ipynb:266-336]()

### Dependency Injection System

PydanticAI's dependency injection provides type-safe access to external resources within tools:

```python
@dataclass
class Deps:
    df: pd.DataFrame
```

Located at [all_agents_tutorials/simple_data_analysis_agent_notebook-pydanticai.ipynb:254-257]()

The `deps_type=Deps` parameter connects the dependency to the agent at [all_agents_tutorials/simple_data_analysis_agent_notebook-pydanticai.ipynb:271]()

### Custom Tool Implementation

The `df_query` tool enables DataFrame operations through natural language:

```mermaid
graph TD
    ToolCall["Tool Invocation<br/>df_query(ctx, query)"]
    ValidateQuery["Validate Query Syntax"]
    ExecuteQuery["pd.eval(query, target=ctx.deps.df)"]
    Success["Return str(result)"]
    Error["Catch Exception"]
    Retry["Raise ModelRetry<br/>with error details"]
    
    ToolCall --> ValidateQuery
    ValidateQuery --> ExecuteQuery
    ExecuteQuery --> Success
    ExecuteQuery --> Error
    Error --> Retry
    Retry --> ToolCall
    
    style ToolCall fill:#f9f9f9
    style Retry fill:#f9f9f9
```

**Sources**: [all_agents_tutorials/simple_data_analysis_agent_notebook-pydanticai.ipynb:297-313]()

#### Tool Function Signature

| Component | Value | Purpose |
|-----------|-------|---------|
| Decorator | `@agent.tool` | Registers function as agent tool |
| Function Name | `df_query` | Called by LLM when querying data |
| Context Parameter | `ctx: RunContext[Deps]` | Provides access to injected dependencies |
| Query Parameter | `query: str` | LLM-generated query string |
| Return Type | `str` | Serializable result sent back to LLM |

Located at [all_agents_tutorials/simple_data_analysis_agent_notebook-pydanticai.ipynb:297-298]()

### Retry Logic Pattern

The agent uses `ModelRetry` exceptions to handle invalid queries:

1. **Configuration**: `retries=10` parameter in `Agent()` initialization at [all_agents_tutorials/simple_data_analysis_agent_notebook-pydanticai.ipynb:274]()
2. **Error Detection**: Try-except block catches query execution errors at [all_agents_tutorials/simple_data_analysis_agent_notebook-pydanticai.ipynb:307-312]()
3. **Feedback Loop**: `ModelRetry(f'query: `{query}` is not a valid query. Reason: `{e}`')` provides error context
4. **Reattempt**: LLM receives error message and generates corrected query

**Example Retry Sequence** (from execution logs at [all_agents_tutorials/simple_data_analysis_agent_notebook-pydanticai.ipynb:378-382]()):

```
Running query: `cars['price'].mean()`     # Error: 'cars' not defined
Running query: `df['price'].mean()`       # Error: 'price' column not found
Running query: `df.columns`               # Check column names
Running query: `df['Price'].mean()`       # Success: Capital 'P'
```

### Query Execution Safety

The implementation uses `pd.eval()` instead of Python's `eval()` for security:

| Approach | Security | Capability | Used By |
|----------|----------|------------|---------|
| `pd.eval()` | Restricted subset of Pandas operations | Limited but safer | This implementation |
| Python REPL | Full Python execution | Complete flexibility | LangChain's `create_pandas_dataframe_agent` |

Located at [all_agents_tutorials/simple_data_analysis_agent_notebook-pydanticai.ipynb:283-288](), [all_agents_tutorials/simple_data_analysis_agent_notebook-pydanticai.ipynb:309]()

---

## Key Components and Integration Patterns

### PydanticAI Core Classes

```mermaid
graph TB
    subgraph "Agent Creation"
        Agent["pydantic_ai.Agent<br/>model parameter<br/>system_prompt parameter<br/>deps_type parameter<br/>retries parameter"]
    end
    
    subgraph "Message Management"
        ModelMessage["pydantic_ai.messages.ModelMessage<br/>Represents conversation messages"]
        ModelMessagesTypeAdapter["pydantic_ai.messages.ModelMessagesTypeAdapter<br/>Serialization/deserialization"]
        AgentRunResult["pydantic_ai.agent.AgentRunResult<br/>Contains run results and new messages"]
    end
    
    subgraph "Tool System"
        ToolDecorator["@agent.tool<br/>Registers tool function"]
        RunContext["pydantic_ai.RunContext<br/>Provides dependency access"]
        ModelRetry["pydantic_ai.ModelRetry<br/>Error handling exception"]
    end
    
    Agent --> ModelMessage
    Agent --> AgentRunResult
    ToolDecorator --> RunContext
    RunContext --> ModelRetry
    AgentRunResult --> ModelMessage
    ModelMessage --> ModelMessagesTypeAdapter
    
    style Agent fill:#f9f9f9
    style RunContext fill:#f9f9f9
```

**Sources**: [all_agents_tutorials/simple_conversational_agent-pydanticai.ipynb:111-113](), [all_agents_tutorials/simple_data_analysis_agent_notebook-pydanticai.ipynb:74-76]()

### Common Implementation Patterns

| Pattern | Conversational Agent | Data Analysis Agent | Purpose |
|---------|---------------------|---------------------|---------|
| **Environment Setup** | Load `OPENAI_API_KEY` | Load `OPENAI_API_KEY` | API authentication |
| **Async Handling** | `nest_asyncio.apply()` | `nest_asyncio.apply()` | Jupyter notebook compatibility |
| **Agent Model** | `openai:gpt-4o-mini` | `openai:gpt-4o-mini` | LLM provider |
| **Execution Method** | `agent.run_sync()` | `agent.run_sync()` | Synchronous execution |
| **Context Management** | Message history | Dependency injection | Stateful operations |

**Sources**: [all_agents_tutorials/simple_conversational_agent-pydanticai.ipynb:137-144](), [all_agents_tutorials/simple_data_analysis_agent_notebook-pydanticai.ipynb:101-104]()

### Message History vs. Dependencies

The two agents demonstrate different approaches to providing context:

```mermaid
graph LR
    subgraph "Conversational Agent Context"
        CH_Input["User Input"]
        CH_History["message_history parameter<br/>list[ModelMessage]"]
        CH_Agent["Agent.run_sync()"]
    end
    
    subgraph "Data Analysis Agent Context"
        DA_Input["User Input"]
        DA_Deps["deps parameter<br/>Deps(df=dataframe)"]
        DA_Agent["Agent.run_sync()"]
    end
    
    CH_Input --> CH_Agent
    CH_History --> CH_Agent
    
    DA_Input --> DA_Agent
    DA_Deps --> DA_Agent
    
    style CH_History fill:#f9f9f9
    style DA_Deps fill:#f9f9f9
```

**Sources**: [all_agents_tutorials/simple_conversational_agent-pydanticai.ipynb:213](), [all_agents_tutorials/simple_data_analysis_agent_notebook-pydanticai.ipynb:332-334]()

---

## Comparison with LangChain Implementations

Both agents are based on equivalent LangChain tutorials, demonstrating framework differences:

| Aspect | PydanticAI Approach | LangChain Approach | Files |
|--------|---------------------|-------------------|-------|
| **Control Flow** | Vanilla Python | LangChain abstractions | Conversational: Line 6-9 |
| **Type Safety** | Pydantic validation throughout | Optional typing | Both implementations |
| **Tool Creation** | Manual `@agent.tool` decorator | Built-in `create_pandas_dataframe_agent` | Data analysis: Line 230-233 |
| **Message Storage** | Custom implementation required | Built-in `ChatMessageHistory` | Conversational: Line 160-190 |
| **Execution Safety** | `pd.eval()` with retry logic | Python REPL in sandbox | Data analysis: Line 283-288 |

**Sources**: [all_agents_tutorials/simple_conversational_agent-pydanticai.ipynb:6-16](), [all_agents_tutorials/simple_data_analysis_agent_notebook-pydanticai.ipynb:6-13]()

---

## Best Practices and Considerations

### When to Use Simple Agent Pattern

✅ **Appropriate Use Cases**:
- Single-turn Q&A systems
- Basic conversational interfaces
- Simple data queries
- Prototyping and learning
- Tasks without complex state requirements

❌ **Not Suitable For**:
- Multi-step workflows (use LangGraph state machines, see [#5](#5))
- Collaborative tasks (use multi-agent systems, see [#6](#6))
- Complex decision trees with conditional logic
- Long-running background processes

**Sources**: [all_agents_tutorials/simple_conversational_agent-pydanticai.ipynb:60-72](), [all_agents_tutorials/simple_data_analysis_agent_notebook-pydanticai.ipynb:34-40]()

### Message History Management

For production conversational agents, consider:

| Concern | Current Implementation | Production Recommendation |
|---------|----------------------|---------------------------|
| **Storage** | In-memory dictionary | Database (PostgreSQL, Redis) |
| **Serialization** | `new_messages_json()` to `bytes` | Same approach, persistent storage |
| **Session Management** | Simple string IDs | UUID with user authentication |
| **History Limits** | No limits | Implement token/message count limits |
| **Cleanup** | Manual | TTL-based expiration |

Located at [all_agents_tutorials/simple_conversational_agent-pydanticai.ipynb:160-164]()

### Tool Safety Considerations

For data analysis agents with code execution:

| Security Layer | Implementation | Location |
|----------------|----------------|----------|
| **Query Sandboxing** | `pd.eval()` vs. full Python REPL | Line 309 |
| **Error Handling** | Try-except with `ModelRetry` | Lines 307-312 |
| **Input Validation** | Implicit through `pd.eval()` syntax limits | Line 301-302 |
| **Retry Limits** | `retries=10` parameter | Line 274 |
| **Dependency Isolation** | Type-safe `RunContext[Deps]` | Line 298 |

**Sources**: [all_agents_tutorials/simple_data_analysis_agent_notebook-pydanticai.ipynb:283-313]()

### Performance Optimization

Simple agents can be optimized through:

1. **Model Selection**: `gpt-4o-mini` balances cost and capability
2. **System Prompts**: Clear, concise instructions reduce token usage
3. **Message History Pruning**: Limit context window for long conversations
4. **Retry Configuration**: Balance between success rate and latency
5. **Tool Documentation**: Well-documented tools reduce retry attempts

Example system prompt at [all_agents_tutorials/simple_data_analysis_agent_notebook-pydanticai.ipynb:268-270]()

---

## Summary

Simple agent implementations provide the foundation for understanding AI agent development:

- **Conversational Agent**: Demonstrates message history management and session handling
- **Data Analysis Agent**: Showcases custom tool creation, dependency injection, and retry logic

Both implementations use PydanticAI's type-safe architecture with `Agent`, `RunContext`, and tool decorators. The patterns established here scale to more complex agents documented in Task-Specific Agents ([#5](#5)) and Multi-Agent Systems ([#6](#6)).

**Sources**: [all_agents_tutorials/simple_conversational_agent-pydanticai.ipynb:1-307](), [all_agents_tutorials/simple_data_analysis_agent_notebook-pydanticai.ipynb:1-435]()

---

# Page: Task-Specific Agents

# Task-Specific Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [all_agents_tutorials/research_team_autogen.ipynb](all_agents_tutorials/research_team_autogen.ipynb)
- [images/subscribe-button.svg](images/subscribe-button.svg)
- [requirements.txt](requirements.txt)

</details>



Task-specific agents are specialized AI implementations designed for particular business and professional use cases. Unlike simple conversational agents that handle general queries, task-specific agents incorporate domain expertise, specialized workflows, and external tool integration to solve targeted problems. This category includes agents for project management, contract analysis, web testing, research automation, and other professional domains.

This page provides an overview of the task-specific agents in the repository. Each agent has a dedicated sub-page with detailed implementation information.

## Agent Categories

The repository includes eight task-specific agents addressing different professional domains:

| Agent | Primary Framework | Key Capabilities | Domain |
|-------|-------------------|------------------|---------|
| Car Buyer Agent | LangGraph | Web scraping (Playwright), filter generation, listing analysis | Shopping/Research |
| Project Manager Assistant | LangGraph | Task generation, dependency mapping, scheduling, risk assessment | Project Management |
| ClauseAI | LangGraph + Pinecone | Clause retrieval, multi-role review, contract modification tracking | Legal/Compliance |
| E2E Testing Agent | LangGraph + Playwright | Test generation from natural language, browser automation | Software QA |
| Taskifier | LangGraph | Work history analysis, behavioral patterns, workflow generation | Task Management |
| Journalism Assistant | LangGraph | Fact-checking, tone analysis, bias detection, quote extraction | Content Analysis |
| Academic Research Agent | LangGraph | Research planning, paper generation, literature workflows | Academic |
| Systematic Review Agent | LangGraph | Data extraction, meta-analysis, visualization pipelines | Scientific Research |

Sources:
- README.md:100-146


## Common Architecture Patterns

Task-specific agents in this repository share several implementation patterns:

**Framework Usage:**
- **LangGraph StateGraph**: Primary orchestration mechanism using `StateGraph` class with typed state objects
- **State Management**: `TypedDict` or Pydantic models extending `MessagesState` for conversation context
- **Node Functions**: Discrete processing functions registered as graph nodes
- **Conditional Routing**: Decision nodes using conditional edges for workflow branching

**Typical Workflow Structure:**
```mermaid
flowchart LR
    input[/"User Input"/] --> stateInit["State Initialization<br/>(TypedDict/Pydantic)"]
    stateInit --> node1["Processing Node 1<br/>(Python function)"]
    node1 --> decision{"Conditional<br/>Edge"}
    decision -- "Path A" --> nodeA["Node A"]
    decision -- "Path B" --> nodeB["Node B"]
    nodeA --> llmCall["LLM Call<br/>(ChatOpenAI)"]
    nodeB --> llmCall
    llmCall --> toolCall["External Tool<br/>(API/Service)"]
    toolCall --> output[/"Response"/]
```

**Core Components:**
- **State Classes**: Track context, inputs, outputs, and intermediate results (e.g., `State(MessagesState)`)
- **LLM Integration**: `ChatOpenAI` instances with model selection (typically GPT-4o or GPT-4o-mini)
- **Tool Integration**: External services via APIs, web scraping libraries, or database connectors
- **Workflow Compilation**: `StateGraph.compile()` generates executable workflows

Sources:
- README.md:100-146
- all_agents_tutorials/langgraph-tutorial.ipynb:84-180

## Agent Implementations

### Car Buyer Agent

Web scraping agent for finding vehicles matching user criteria. Uses Playwright for browser automation, LangGraph for workflow orchestration, and LLM-based filter generation.

**Core Classes:**
- `State(MessagesState)`: Tracks user needs, filters, and listings
- `AutotraderInterface(WebsiteInterface)`: Web scraping implementation
- Workflow nodes: `ask_user_needs`, `build_filters`, `crawl`, `provide_insights`

**Workflow:** User query → needs analysis → filter generation → web scraping → listing retrieval → insights

See [Car Buyer Agent](#5.1) for detailed implementation.

Sources:
- README.md:138-140

### Project Manager Assistant

Automates project planning from descriptions to executable plans. Uses GPT-4o-mini with structured outputs (Pydantic models) for task generation, dependency analysis, scheduling, allocation, and risk assessment. Includes self-reflection loop for iterative optimization.

**Core Components:**
- Task generation node with LLM-based breakdown
- Dependency mapping via directed graphs
- Gantt chart visualization across iterations
- Risk scoring with reflection-based improvements

**Workflow:** Project description → task generation → dependency mapping → scheduling → allocation → risk assessment → self-reflection loop

See [Project Manager Assistant](#5.2) for detailed implementation.

Sources:
- README.md:280-289

### ClauseAI (Contract Analysis)

Multi-agent system for contract review using `ClauseRetriever` with Pinecone vector store for clause comparison. Implements parallel test case generation and modification tracking.

**Core Components:**
- `ClauseRetriever`: Pinecone-based semantic clause search
- Multi-role review planning (legal, compliance, business perspectives)
- Pydantic models for data validation
- Customizable report generation

**Workflow:** Contract upload → clause extraction → vector embedding → multi-role analysis → parallel test generation → report compilation

See [ClauseAI: Contract Analysis](#5.3) for detailed implementation.

Sources:
- README.md:291-300

### E2E Testing Agent

Converts natural language test instructions into executable Playwright scripts. Uses LLM-based code generation with validation and execution steps.

**Core Components:**
- `TypedDict` state management for test lifecycle
- Playwright integration for browser automation
- DOM state analysis for accurate element targeting
- LLM-based code generation with error handling
- Comprehensive test reporting

**Workflow:** Natural language instructions → test parsing → code generation → validation → Playwright execution → results analysis

See [E2E Testing Agent](#5.4) for detailed implementation.

Sources:
- README.md:302-311

### Taskifier

Analyzes work history to understand behavioral patterns and generates customized task workflows. Implements information gathering and style-based task allocation.

**Core Components:**
- Behavioral analysis from historical work data
- Custom workflow generation based on working style
- Information gathering for context-aware planning
- Task decomposition and prioritization

**Workflow:** Task input → work history analysis → behavioral pattern detection → custom workflow generation

See [Taskifier: Task Management](#5.5) for detailed implementation.

Sources:
- README.md:141-142

### Journalism Assistant

Content analysis system for journalistic workflows. Integrates web search (DuckDuckGo), document parsing (PyMuPDFLoader, WebBaseLoader), and text splitting (RecursiveCharacterTextSplitter).

**Core Capabilities:**
- Summarization with structured JSON output
- Fact-checking via web search integration
- Tone analysis for content style
- Quote extraction from documents
- Bias detection and review

**Workflow:** Content input → document parsing → fact verification → tone analysis → bias detection → comprehensive report

See [Journalism Assistant](#5.6) for detailed implementation.

Sources:
- README.md:506-512

### Academic Research Agent

Research plan generation and paper writing using LangGraph workflows. Implements structured academic task execution.

**Core Components:**
- Multi-step research planning workflows
- Paper generation pipelines
- Literature review integration
- Academic writing assistance

See [Academic Research Agent](#5.7) for detailed implementation.

Sources:
- README.md:107-108

### Systematic Review Agent

Scientific article processing for systematic reviews. Includes data extraction, meta-analysis, and visualization.

**Core Components:**
- Data extraction pipelines from scientific papers
- Meta-analysis computation
- Statistical visualization generation
- Structured review protocols

See [Systematic Review Agent](#5.8) for detailed implementation.

Sources:
- README.md:144-146

## Code Entity Mapping

### Framework Components to Code Classes

**LangGraph StateGraph Pattern:**
```mermaid
flowchart TD
    userInput[/"Natural Language:<br/>'Find me a car under $20k'"/] --> stateClass["Code Entity:<br/>State(MessagesState)"]
    stateClass --> graphDef["StateGraph<br/>initialization"]
    graphDef --> addNode1["add_node()<br/>registering functions"]
    addNode1 --> addEdge["add_edge()<br/>add_conditional_edges()"]
    addEdge --> compile["graph.compile()"]
    compile --> invoke["graph.invoke()"]
    invoke --> nodeFunc["Node Function:<br/>ask_user_needs()"]
    nodeFunc --> llm["ChatOpenAI<br/>(model='gpt-4o-mini')"]
    llm --> toolClass["Tool Class:<br/>AutotraderInterface"]
    toolClass --> output[/"Output:<br/>Structured Results"/]
```

**External Service Integration:**
```mermaid
flowchart LR
    nodeFunc["Node Function"] --> apiCall["API/Service Call"]
    
    subgraph "External Services"
        playwright["Playwright<br/>(Browser Automation)"]
        pinecone["Pinecone<br/>(Vector Store)"]
        newsapi["NewsAPI<br/>(Content Retrieval)"]
        tavily["Tavily Search<br/>(Web Search)"]
    end
    
    apiCall --> playwright
    apiCall --> pinecone
    apiCall --> newsapi
    apiCall --> tavily
    
    playwright --> results["Scraped Data"]
    pinecone --> results["Semantic Search"]
    newsapi --> results["Articles"]
    tavily --> results["Search Results"]
```

Sources:
- README.md:100-146
- all_agents_tutorials/langgraph-tutorial.ipynb:84-180

## Conclusion

Task-specific agents represent a powerful approach to solving domain-specific problems using AI. By combining LLM capabilities with specialized knowledge and tools, these agents deliver superior performance in their targeted domains. The patterns and architectures demonstrated in this repository provide a foundation for developing custom task-specific agents for a wide range of applications.

For implementations of multi-agent systems that combine multiple specialized agents, see [Multi-Agent Systems](#5).

---

# Page: Car Buyer Agent

# Car Buyer Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [all_agents_tutorials/car_buyer_agent_langgraph.ipynb](all_agents_tutorials/car_buyer_agent_langgraph.ipynb)
- [images/car_buyer_agent_langgraph.png](images/car_buyer_agent_langgraph.png)

</details>



This page documents the Car Buyer Agent, a smart AI assistant that helps users find vehicles matching their specific needs and preferences. The agent implements a conversational workflow that guides users through the car-buying process, from requirement gathering to detailed vehicle analysis.

## Purpose and Scope

The Car Buyer Agent serves as a Proof of Concept (PoC) demonstrating how LLM-powered agents can assist in complex purchasing decisions. While currently focused on car buying through AutoTrader integration, the system is designed with extensibility in mind to potentially support additional websites and product categories.

Sources: [all_agents_tutorials/car_buyer_agent_langgraph.ipynb:6-21]()

## System Architecture

### Architecture Overview

The Car Buyer Agent is built on a state-based workflow system using LangGraph, with LLM integration for natural language understanding and generation. The system follows a structured process flow from user need assessment to detailed car information delivery.

**Architecture Diagram**
```mermaid
graph TD
    User["User"] <--> Interface["Interface Layer\n(CLI/Gradio)"]
    Interface <--> Core["Core System"]
    Core <--> StateManager["State Management\n(State Class)"]
    Core <--> WebScraping["Web Scraping Layer\n(WebsiteInterface)"]
    Core <--> LLMService["LLM Service\n(ChatOpenAI)"]
    Core <--> SearchService["Search Service\n(DuckDuckGo)"]
    WebScraping <--> Websites["Car Websites\n(AutoTrader)"]
    
    subgraph "Workflow Nodes"
        NodeUserNeeds["ask_user_needs()"]
        NodeFilters["build_filters()"]
        NodeListings["search_listings()"]
        NodeDetails["fetch_additional_info()"]
    end
    
    Core --- Workflow["Workflow Nodes"]
```

Sources: [all_agents_tutorials/car_buyer_agent_langgraph.ipynb:21-33](), [all_agents_tutorials/car_buyer_agent_langgraph.ipynb:1094-1122]()

### Workflow Steps

The agent implements a directed workflow with four primary steps:

1. **User Need Assessment**: Gathering and summarizing user preferences and requirements
2. **Filter Building**: Constructing search parameters based on user needs
3. **Listing Retrieval**: Searching for and presenting relevant car listings
4. **Information Enhancement**: Providing detailed insights about selected vehicles

**Workflow State Diagram**
```mermaid
stateDiagram-v2
    [*] --> ask_user_needs
    ask_user_needs --> ask_user_needs: Need more information
    ask_user_needs --> build_filters: Have sufficient information
    ask_user_needs --> irrelevant: Off-topic query
    build_filters --> search_listings
    search_listings --> fetch_additional_info: Selected listing
    search_listings --> ask_user_needs: Refine search
    search_listings --> [*]: End conversation
    irrelevant --> [*]
    fetch_additional_info --> ask_user_needs: Refine search
    fetch_additional_info --> fetch_additional_info: View another listing
    fetch_additional_info --> [*]: End conversation
```

Sources: [all_agents_tutorials/car_buyer_agent_langgraph.ipynb:1100-1119](), [all_agents_tutorials/car_buyer_agent_langgraph.ipynb:29-32]()

## Core Components

### State Management

The system uses a custom `State` class that inherits from LangGraph's `MessagesState` to maintain the current state of the car-buying process across workflow transitions.

```mermaid
classDiagram
    class State {
        +messages: List
        +user_needs: str
        +web_interfaces: List[WebsiteInterface]
        +listings: List[Dict]
        +selected_listing: Dict
        +additional_info: Dict
        +next_node: str
    }
```

State components:
- `messages`: Conversation history between user and agent
- `user_needs`: Structured representation of user requirements
- `web_interfaces`: Scraper interfaces to retrieve listings
- `listings`: Car listings matching user criteria
- `selected_listing`: Currently selected car for detailed viewing
- `additional_info`: Additional information about the selected car
- `next_node`: Determines the next workflow step

Sources: [all_agents_tutorials/car_buyer_agent_langgraph.ipynb:594-608]()

### Web Scraping Infrastructure

The web scraping layer uses an abstract `WebsiteInterface` class to provide a common interface for different car listing websites. Currently, only `AutotraderInterface` is implemented, but the design allows for easy extension to additional sites.

```mermaid
classDiagram
    class WebsiteInterface {
        <<abstract>>
        +base_url: str
        +crawl() List[Dict]
        +get_filters_info() str
        +set_filters_from_llm_response(response: str)
    }
    
    class AutotraderInterface {
        +base_url: str
        +url: str
        +crawl() List[Dict]
        +crawl_listing(listing_url) str
        +get_filters_info() str
        +set_filters_from_llm_response(response: str)
    }
    
    WebsiteInterface <|-- AutotraderInterface
```

The scraping system uses Playwright for browser automation, with optimization techniques including:
- Unnecessary resource blocking (images)
- Iterative scrolling for dynamic content loading
- XPath-based data extraction

Sources: [all_agents_tutorials/car_buyer_agent_langgraph.ipynb:217-497]()

### Language Model Integration

The agent uses OpenAI's GPT models for various natural language processing tasks:

| Model Instance | Model | Purpose |
|----------------|-------|---------|
| `GPT` | gpt-4o-mini | General conversation and response generation |
| `USER_NEEDS_GPT` | gpt-4o-mini | Structured extraction of user requirements |
| `CLASSIFIER_GPT` | gpt-4o-mini | Classifying user intent for workflow decisions |

Custom Pydantic models are used to structure LLM responses:
- `UserNeeds`: Contains user requirements and next workflow step
- `UserResponse`: Captures user actions (select listing, refine search, end conversation)

Sources: [all_agents_tutorials/car_buyer_agent_langgraph.ipynb:554-576](), [all_agents_tutorials/car_buyer_agent_langgraph.ipynb:676-690](), [all_agents_tutorials/car_buyer_agent_langgraph.ipynb:884-890]()

## Workflow Implementation

### User Needs Assessment (`ask_user_needs`)

This function initiates the user interaction process, gathering car requirements through conversation and determining when enough information has been collected.

Key operations:
1. Retrieve existing state and messages
2. Generate appropriate system messages for the LLM
3. Capture user input and LLM responses
4. Summarize requirements in a structured format
5. Determine next workflow step (continue gathering needs, build filters, or handle irrelevant queries)

Sources: [all_agents_tutorials/car_buyer_agent_langgraph.ipynb:692-738]()

### Filter Construction (`build_filters`)

This function takes the user requirements and transforms them into website-specific search parameters.

Process flow:
1. For each web interface, retrieve available filter options
2. Send filter options and user needs to the LLM
3. Parse LLM response into a structured filter format
4. Apply filters to the website interface
5. Handle errors gracefully and provide feedback

Sources: [all_agents_tutorials/car_buyer_agent_langgraph.ipynb:774-805]()

### Listings Retrieval and Presentation (`search_listings`)

This function fetches car listings from the configured websites based on the applied filters and presents them to the user.

Implementation details:
1. Asynchronously fetch listings from web interfaces
2. Store listings in the state
3. Format and display the top listings to the user
4. Capture user selection (specific car, search refinement, or end conversation)
5. Update workflow state based on user choice

Sources: [all_agents_tutorials/car_buyer_agent_langgraph.ipynb:834-944]()

### Additional Information Retrieval (`fetch_additional_info`)

This function gathers and presents detailed information about a specific car listing selected by the user.

Key components:
1. Fetch detailed listing information from the source website
2. Use LLM to summarize car details in a readable format
3. Perform web searches for common issues and reliability information
4. Combine direct listing data with web search results
5. Present comprehensive information to the user

Sources: [all_agents_tutorials/car_buyer_agent_langgraph.ipynb:982-1057]()

## Interface and Execution

### Command Line Interface

The system can be run without a graphical interface using simple input/output functions:
- `get_user_input()`: Captures text input from the user
- `show_assistant_output()`: Displays text output from the assistant

This mode is activated when `USE_GRADIO` is set to `False` and is useful for debugging and testing.

Sources: [all_agents_tutorials/car_buyer_agent_langgraph.ipynb:624-637](), [all_agents_tutorials/car_buyer_agent_langgraph.ipynb:1236-1262]()

### Gradio Web Interface

For a more user-friendly experience, the system integrates with Gradio to provide a web-based chat interface:

```mermaid
graph TD
    User["User"] --> GradioUI["Gradio Chat Interface"]
    GradioUI --> InputQueue["InputQueue"]
    InputQueue --> Agent["Car Buyer Agent Thread"]
    Agent --> OutputQueue["output_queue"]
    OutputQueue --> GradioUI
    
    subgraph "Threading System"
        InputQueue
        OutputQueue
        Agent
    end
```

Implementation features:
- Thread-safe queues for input/output communication
- Asynchronous execution of the agent in a separate thread
- Incremental response display for a smoother user experience
- Initial message capture to start the conversation

Sources: [all_agents_tutorials/car_buyer_agent_langgraph.ipynb:1314-1429]()

## Extensibility and Customization

### Adding New Website Support

To extend the agent with additional car listing websites:

1. Create a new class that extends `WebsiteInterface`
2. Implement the required methods:
   - `crawl()`: Fetch listings based on filters
   - `get_filters_info()`: Define available filter options
   - `set_filters_from_llm_response()`: Parse LLM filter output
3. Add appropriate web scraping logic specific to the target website
4. Include the new interface in the `web_interfaces` list when initializing the state

Sources: [all_agents_tutorials/car_buyer_agent_langgraph.ipynb:247-274](), [all_agents_tutorials/car_buyer_agent_langgraph.ipynb:1192-1202]()

### Modifying Search Behavior

The search behavior can be customized by:
- Updating the filter definitions in `get_filters_info()`
- Modifying the scraping logic in `crawl()` and `crawl_listing()`
- Adjusting the LLM prompts used for filter construction
- Changing the number of listings displayed to the user

Sources: [all_agents_tutorials/car_buyer_agent_langgraph.ipynb:434-486](), [all_agents_tutorials/car_buyer_agent_langgraph.ipynb:789-803]()

## Dependencies and Environment

The Car Buyer Agent relies on several key libraries:

| Library | Purpose |
|---------|---------|
| `langgraph` | State-based workflow management |
| `langchain`/`langchain-openai` | LLM integration and utilities |
| `playwright` | Browser automation for web scraping |
| `lxml` | HTML parsing for scraping |
| `duckduckgo-search` | Web search for additional information |
| `gradio` | Web interface |
| `pydantic` | Data validation and structured LLM outputs |

Sources: [all_agents_tutorials/car_buyer_agent_langgraph.ipynb:79-115](), [all_agents_tutorials/car_buyer_agent_langgraph.ipynb:123-134]()

## Conclusion

The Car Buyer Agent demonstrates an effective application of LLM-powered workflows for decision assistance. By combining natural language understanding, web scraping, and a structured state-based approach, it creates a helpful assistant for navigating the car buying process. The modular design allows for future extension to support additional websites and product categories.

---

# Page: Project Manager Assistant

# Project Manager Assistant

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [all_agents_tutorials/project_manager_assistant_agent.ipynb](all_agents_tutorials/project_manager_assistant_agent.ipynb)
- [data/project_manager_assistant/project_description.txt](data/project_manager_assistant/project_description.txt)
- [data/project_manager_assistant/team.csv](data/project_manager_assistant/team.csv)
- [images/project_manager_assistant_agent.svg](images/project_manager_assistant_agent.svg)
- [images/project_manager_assistant_agent_ganttchart.png](images/project_manager_assistant_agent_ganttchart.png)

</details>



This page documents the Project Manager Assistant, an AI agent designed to automate project management tasks during the project initiation and planning phase. The system helps project managers create actionable tasks, identify dependencies, create schedules, assign team members, and assess project risks.

For information about multi-agent systems that might be used for project management, see [Multi-Agent Systems](#5).

## Overview

The Project Manager Assistant is a task-specific agent that transforms how projects are initiated by introducing automation, intelligence, and precision into the planning process. It enables project managers to seamlessly translate project descriptions into structured, actionable plans, map dependencies for better workflow alignment, and assign tasks based on team members' expertise.

Key capabilities include:
- Extracting actionable tasks from project descriptions
- Identifying dependencies between tasks
- Creating optimized project schedules
- Allocating tasks to team members based on skills
- Assessing risks associated with tasks and the overall project
- Self-improving through feedback loops

Sources: [all_agents_tutorials/project_manager_assistant_agent.ipynb:13-34]()

## System Architecture

### Component Overview

The Project Manager Assistant is built using LangGraph to organize the workflow and leverages GPT-4o-mini to process natural language inputs and generate structured outputs. The system is implemented in [all_agents_tutorials/project_manager_assistant_agent.ipynb]().

LangGraph Workflow with Node Functions
```mermaid
flowchart TD
    START["START"] --> TG["task_generation_node"]
    TG --> TD["task_dependency_node"]
    TD --> TS["task_scheduler_node"]
    TS --> TA["task_allocation_node"]
    TA --> RA["risk_assessment_node"]
    RA --> RT{"router"}
    RT -->|"risk reduced or<br/>max iterations"| END["END"]
    RT -->|"continue iteration"| IG["insight_generation_node"]
    IG --> TS
    
    style TG fill:#f9f9f9
    style TD fill:#f9f9f9
    style TS fill:#f9f9f9
    style TA fill:#f9f9f9
    style RA fill:#f9f9f9
    style IG fill:#f9f9f9
```

Sources: [all_agents_tutorials/project_manager_assistant_agent.ipynb:669-693](), [all_agents_tutorials/project_manager_assistant_agent.ipynb:639-654]()

### State Flow Through Workflow

The `AgentState` TypedDict is passed through and updated by each node:

AgentState Data Flow
```mermaid
graph TB
    subgraph "Input State"
        I1["project_description: str"]
        I2["team: Team"]
        I3["max_iteration: int"]
    end
    
    subgraph "Processing State"
        P1["tasks: TaskList"]
        P2["dependencies: DependencyList"]
        P3["schedule: Schedule"]
        P4["task_allocations: TaskAllocationList"]
        P5["risks: RiskList"]
    end
    
    subgraph "Iteration State"
        IT1["iteration_number: int"]
        IT2["insights: List[str]"]
        IT3["schedule_iteration: List[Schedule]"]
        IT4["task_allocations_iteration: List[TaskAllocationList]"]
        IT5["risks_iteration: List[RiskListIteration]"]
        IT6["project_risk_score_iterations: List[int]"]
    end
    
    I1 --> P1
    I2 --> P4
    P1 --> P2
    P2 --> P3
    P3 --> P4
    P4 --> P5
    P5 --> IT1
    IT2 --> P3
    P3 --> IT3
    P4 --> IT4
    P5 --> IT5
    P5 --> IT6
```

Sources: [all_agents_tutorials/project_manager_assistant_agent.ipynb:418-434]()

## Data Model

### Core Classes

The Project Manager Assistant uses a comprehensive set of Pydantic classes to model project management entities and maintain state throughout the workflow.

```mermaid
classDiagram
    class AgentState {
        project_description: str
        team: Team
        tasks: TaskList
        dependencies: DependencyList
        schedule: Schedule
        task_allocations: TaskAllocationList
        risks: RiskList
        iteration_number: int
        max_iteration: int
        insights: List[str]
        schedule_iteration: List[Schedule]
        task_allocations_iteration: List[TaskAllocationList]
        risks_iteration: List[RiskListIteration]
        project_risk_score_iterations: List[int]
    }
    
    class Task {
        id: UUID
        task_name: str
        task_description: str
        estimated_day: int
    }
    
    class TaskDependency {
        task: Task
        dependent_tasks: List[Task]
    }
    
    class TeamMember {
        name: str
        profile: str
    }
    
    class Team {
        team_members: List[TeamMember]
    }
    
    class TaskSchedule {
        task: Task
        start_day: int
        end_day: int
    }
    
    class TaskAllocation {
        task: Task
        team_member: TeamMember
    }
    
    class Risk {
        task: Task
        score: str
    }
    
    AgentState *-- Team
    AgentState *-- TaskList
    AgentState *-- DependencyList
    AgentState *-- Schedule
    AgentState *-- TaskAllocationList
    AgentState *-- RiskList
    
    TaskList *-- Task
    DependencyList *-- TaskDependency
    Team *-- TeamMember
    Schedule *-- TaskSchedule
    TaskAllocationList *-- TaskAllocation
    RiskList *-- Risk
    
    TaskDependency o-- Task
    TaskSchedule o-- Task
    TaskAllocation o-- Task
    TaskAllocation o-- TeamMember
    Risk o-- Task
```

Sources: [all_agents_tutorials/project_manager_assistant_agent.ipynb:336-403](), [all_agents_tutorials/project_manager_assistant_agent.ipynb:418-433]()

## Key Components

### State Management

The agent uses a `TypedDict` called `AgentState` to maintain state across the workflow. This structure holds:

- Input data (project description, team information)
- Generated artifacts (tasks, dependencies, schedule, allocations, risks)
- Iteration tracking (iteration number, maximum iterations)
- Memory of previous iterations (schedule_iteration, task_allocations_iteration, etc.)
- Improvement insights

Sources: [all_agents_tutorials/project_manager_assistant_agent.ipynb:418-433]()

### Workflow Nodes

Each node in the workflow is a Python function that takes `AgentState` as input, processes it, and returns an updated state dictionary. All nodes (except `insight_generation_node`) use `llm.with_structured_output()` to ensure typed outputs.

#### 1. task_generation_node

Extracts actionable tasks from the project description. Tasks longer than 5 days are broken down into smaller subtasks.

- **Input**: `state["project_description"]`
- **Output**: Updates `state["tasks"]` with `TaskList`
- **Structured Output**: `TaskList` containing `Task` objects with `id`, `task_name`, `task_description`, and `estimated_day`

Sources: [all_agents_tutorials/project_manager_assistant_agent.ipynb:475-491]()

#### 2. task_dependency_node

Identifies blocking relationships and dependent tasks.

- **Input**: `state["tasks"]`
- **Output**: Updates `state["dependencies"]` with `DependencyList`
- **Structured Output**: `DependencyList` containing `TaskDependency` objects mapping each task to its `dependent_tasks`

Sources: [all_agents_tutorials/project_manager_assistant_agent.ipynb:493-507]()

#### 3. task_scheduler_node

Creates an optimized schedule respecting dependencies, with parallelization where possible. Uses insights from previous iterations.

- **Input**: `state["tasks"]`, `state["dependencies"]`, `state["insights"]`, `state["schedule_iteration"]`
- **Output**: Updates `state["schedule"]` and appends to `state["schedule_iteration"]`
- **Structured Output**: `Schedule` containing `TaskSchedule` objects with `task`, `start_day`, and `end_day`
- **Optimization Goal**: Minimize overall project duration

Sources: [all_agents_tutorials/project_manager_assistant_agent.ipynb:509-534]()

#### 4. task_allocation_node

Assigns tasks to team members based on expertise and availability. Ensures no overlapping assignments.

- **Input**: `state["tasks"]`, `state["schedule"]`, `state["team"]`, `state["insights"]`, `state["task_allocations_iteration"]`
- **Output**: Updates `state["task_allocations"]` and appends to `state["task_allocations_iteration"]`
- **Structured Output**: `TaskAllocationList` containing `TaskAllocation` objects mapping each `task` to a `team_member`
- **Constraint**: Each team member handles only one task at a time

Sources: [all_agents_tutorials/project_manager_assistant_agent.ipynb:536-565]()

#### 5. risk_assessment_node

Evaluates risk scores (0-10) for each task based on complexity, resources, and dependencies. Calculates overall project risk.

- **Input**: `state["schedule"]`, `state["task_allocations"]`, `state["risks_iteration"]`
- **Output**: Updates `state["risks"]`, `state["project_risk_score"]`, increments `state["iteration_number"]`, appends to `state["project_risk_score_iterations"]` and `state["risks_iteration"]`
- **Structured Output**: `RiskList` containing `Risk` objects with `task` and `score`
- **Risk Factors**: Task complexity, time between tasks, seniority of assigned team member

Sources: [all_agents_tutorials/project_manager_assistant_agent.ipynb:567-598]()

#### 6. insight_generation_node

Generates actionable insights to improve scheduling and allocation based on risk analysis.

- **Input**: `state["schedule"]`, `state["task_allocations"]`, `state["risks"]`
- **Output**: Updates `state["insights"]` with string content
- **Output Format**: Free-form text (not structured output)
- **Purpose**: Identify bottlenecks, conflicts, and high-risk areas for improvement

Sources: [all_agents_tutorials/project_manager_assistant_agent.ipynb:600-623]()

#### 7. router Function

Conditional routing function that determines whether to continue iterations or terminate.

- **Input**: `state["iteration_number"]`, `state["max_iteration"]`, `state["project_risk_score_iterations"]`
- **Logic**: 
  - If `iteration_number < max_iteration`:
    - If risk reduced compared to first iteration: return `END`
    - Otherwise: return `"insight_generator"`
  - Else: return `END`

Sources: [all_agents_tutorials/project_manager_assistant_agent.ipynb:639-654]()

### LangGraph Implementation

The Project Manager Assistant uses LangGraph's `StateGraph` class to connect the workflow nodes. The graph is compiled with a `MemorySaver` checkpointer for state persistence.

Graph Construction Code Structure
```mermaid
graph TB
    SG["StateGraph(AgentState)"]
    SG --> AN["add_node() x6"]
    AN --> SE["set_entry_point('task_generation')"]
    SE --> AE["add_edge() x5"]
    AE --> CE["add_conditional_edges()"]
    CE --> C["compile(checkpointer=MemorySaver())"]
    C --> GP["graph_plan: CompiledGraph"]
    
    subgraph "Node Registration"
        N1["task_generation"]
        N2["task_dependencies"]
        N3["task_scheduler"]
        N4["task_allocator"]
        N5["risk_assessor"]
        N6["insight_generator"]
    end
    
    AN -.-> N1
    AN -.-> N2
    AN -.-> N3
    AN -.-> N4
    AN -.-> N5
    AN -.-> N6
```

### Graph Definition

The workflow is constructed in [all_agents_tutorials/project_manager_assistant_agent.ipynb:669-693]():

```
workflow = StateGraph(AgentState)

# Node registration
workflow.add_node("task_generation", task_generation_node)
workflow.add_node("task_dependencies", task_dependency_node)
workflow.add_node("task_scheduler", task_scheduler_node)
workflow.add_node("task_allocator", task_allocation_node)
workflow.add_node("risk_assessor", risk_assessment_node)
workflow.add_node("insight_generator", insight_generation_node)

# Edge definitions
workflow.set_entry_point("task_generation")
workflow.add_edge("task_generation", "task_dependencies")
workflow.add_edge("task_dependencies", "task_scheduler")
workflow.add_edge("task_scheduler", "task_allocator")
workflow.add_edge("task_allocator", "risk_assessor")
workflow.add_conditional_edges("risk_assessor", router, ["insight_generator", END])
workflow.add_edge("insight_generator", "task_scheduler")

# Compilation
memory = MemorySaver()
graph_plan = workflow.compile(checkpointer=memory)
```

The `add_conditional_edges()` call connects `risk_assessor` to the `router` function, which returns either `"insight_generator"` (to continue iteration) or `END` (to terminate).

Sources: [all_agents_tutorials/project_manager_assistant_agent.ipynb:669-693]()

## Iterative Self-Reflection Mechanism

A key feature of the Project Manager Assistant is its self-improvement capability through iterative refinement. The system uses a feedback loop between risk assessment and scheduling to minimize project risk.

### Iteration Flow

Self-Reflection Loop
```mermaid
sequenceDiagram
    participant Scheduler as task_scheduler_node
    participant Allocator as task_allocation_node
    participant Risk as risk_assessment_node
    participant Router as router
    participant Insight as insight_generation_node
    
    Note over Scheduler,Insight: Iteration 1
    Scheduler->>Allocator: Initial schedule
    Allocator->>Risk: Initial allocations
    Risk->>Risk: Calculate project_risk_score
    Risk->>Router: Check risk reduction
    
    alt Risk not reduced AND iteration < max
        Router->>Insight: Generate improvement insights
        Insight->>Scheduler: Feed insights back
        Note over Scheduler,Insight: Iteration 2
        Scheduler->>Allocator: Revised schedule (with insights)
        Allocator->>Risk: Revised allocations
        Risk->>Risk: Recalculate risk_score
        Risk->>Router: Compare to iteration 1
    else Risk reduced OR iteration >= max
        Router->>Router: END workflow
    end
```

### Risk Comparison Logic

The `router` function compares the current project risk score to the initial baseline:

1. **First iteration**: Always proceeds to `insight_generation_node` to establish baseline
2. **Subsequent iterations**: Compares `project_risk_score_iterations[-1]` (current) to `project_risk_score_iterations[0]` (baseline)
3. **Termination conditions**:
   - Risk reduced below baseline → End workflow successfully
   - Iteration number reaches `max_iteration` → End workflow at maximum iterations

### Iteration State Tracking

The system maintains historical data for analysis:

| State Variable | Purpose |
|----------------|---------|
| `iteration_number` | Current iteration count (incremented in `risk_assessment_node`) |
| `max_iteration` | Maximum allowed iterations |
| `schedule_iteration` | List of all generated schedules |
| `task_allocations_iteration` | List of all allocation plans |
| `risks_iteration` | List of all risk assessments |
| `project_risk_score_iterations` | List of overall project risk scores |

Sources: [all_agents_tutorials/project_manager_assistant_agent.ipynb:639-654](), [all_agents_tutorials/project_manager_assistant_agent.ipynb:591-598](), [all_agents_tutorials/project_manager_assistant_agent.ipynb:418-434]()

## Structured Output Generation

The Project Manager Assistant leverages LangChain's structured output capabilities to ensure that the language model generates properly formatted data. Each node (except `insight_generation_node`) uses the `llm.with_structured_output()` method to bind a Pydantic schema to the LLM.

### Pattern Usage

Structured Output Pattern by Node
```mermaid
graph LR
    subgraph "Node Implementation Pattern"
        P["Prompt Construction"]
        S["llm.with_structured_output(Schema)"]
        I["structure_llm.invoke(prompt)"]
        R["Return typed result"]
        
        P --> S
        S --> I
        I --> R
    end
```

### Node-to-Schema Mapping

| Node Function | Output Schema | Key Fields |
|---------------|---------------|------------|
| `task_generation_node` | `TaskList` | `tasks: List[Task]` |
| `task_dependency_node` | `DependencyList` | `dependencies: List[TaskDependency]` |
| `task_scheduler_node` | `Schedule` | `schedule: List[TaskSchedule]` |
| `task_allocation_node` | `TaskAllocationList` | `task_allocations: List[TaskAllocation]` |
| `risk_assessment_node` | `RiskList` | `risks: List[Risk]` |
| `insight_generation_node` | `str` (unstructured) | `.content` attribute |

### Example: task_generation_node

The node creates a structured LLM instance and invokes it:

```
structure_llm = llm.with_structured_output(TaskList)
tasks: TaskList = structure_llm.invoke(prompt)
return {"tasks": tasks}
```

The `TaskList` Pydantic model ensures the LLM returns a properly formatted list of `Task` objects with required fields (`id`, `task_name`, `task_description`, `estimated_day`).

### Exception: insight_generation_node

This node uses unstructured text output because insights are descriptive recommendations rather than data structures:

```
insights = llm.invoke(prompt).content
return {"insights": insights}
```

Sources: [all_agents_tutorials/project_manager_assistant_agent.ipynb:489-491](), [all_agents_tutorials/project_manager_assistant_agent.ipynb:505-507](), [all_agents_tutorials/project_manager_assistant_agent.ipynb:530-534](), [all_agents_tutorials/project_manager_assistant_agent.ipynb:561-565](), [all_agents_tutorials/project_manager_assistant_agent.ipynb:589-598](), [all_agents_tutorials/project_manager_assistant_agent.ipynb:622-623]()

## Team Data

The agent works with a team dataset that includes team member names and their profiles. This information is used for task allocation:

| Name | Profile Description |
|------|---------------------|
| Alice | Frontend Developer skilled in HTML CSS JavaScript and React |
| Bob | Backend Developer proficient in Python Django SQL and RESTful APIs |
| Charlie | Project Manager experienced in Agile methodologies team leadership project planning and risk management |
| David | Full Stack Developer with expertise in both frontend and backend technologies |
| Eve | DevOps Engineer skilled in CI/CD pipelines Docker Kubernetes and cloud services |
| Frank | Junior Frontend Developer with knowledge in HTML CSS JavaScript and basic React |
| Grace | Senior Data Scientist with expertise in machine learning and data analysis |

Sources: [data/project_manager_assistant/team.csv:1-7]()

## Outputs and Visualization

The Project Manager Assistant produces a comprehensive project plan that includes:

1. **Task List**: Actionable tasks with descriptions and estimated durations
2. **Dependencies**: Mapping of task dependencies
3. **Schedule**: Task timeline with start and end dates
4. **Task Allocations**: Team member assignments
5. **Risk Assessment**: Risk scores per task and overall project

These outputs can be visualized as a Gantt chart showing the project timeline, task dependencies, and resource allocations.

Sources: [all_agents_tutorials/project_manager_assistant_agent.ipynb:31-32]()

## Benefits and Applications

The Project Manager Assistant provides several key benefits:

1. **Time Efficiency**: Automates the time-consuming process of project planning
2. **Structured Planning**: Ensures all aspects of project setup are systematically addressed
3. **Risk Management**: Identifies and minimizes project risks through iterative improvement
4. **Resource Optimization**: Allocates team members based on their expertise and availability
5. **Adaptability**: Improves plans based on insights from previous iterations

This makes it particularly valuable for project managers who need to quickly set up complex projects with multiple team members and interdependent tasks.

Sources: [all_agents_tutorials/project_manager_assistant_agent.ipynb:22-31]()

## Technical Implementation Notes

The Project Manager Assistant is implemented using:

- **LangGraph**: For workflow management and node orchestration
- **GPT-4o-mini**: As the underlying language model
- **Pydantic**: For structured data modeling
- **Memory Management**: Storing iteration history for self-improvement
- **Conditional Routing**: Determining whether to continue iterations or finalize the plan

This architecture ensures that the agent can process natural language project descriptions, apply project management principles, and produce structured, actionable outputs.

Sources: [all_agents_tutorials/project_manager_assistant_agent.ipynb:39-49](), [all_agents_tutorials/project_manager_assistant_agent.ipynb:474-623]()

---

# Page: ClauseAI: Contract Analysis

# ClauseAI: Contract Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [all_agents_tutorials/ClauseAI.ipynb](all_agents_tutorials/ClauseAI.ipynb)

</details>



## Purpose and Scope

This document covers the ClauseAI system, a specialized AI-powered contract analysis tool designed to streamline legal document review. ClauseAI uses multi-agent AI workflows to analyze contracts, identify potential issues, and generate comprehensive reports with suggested modifications. This page details the system's architecture, components, data flow, and implementation.

## Overview

ClauseAI addresses the complexity of contract analysis by employing AI agents to extract domain-specific insights from legal documents and deliver customized reports. The system is built using a combination of vector embeddings for clause retrieval, structured workflows for analysis, and parallel processing techniques for efficiency.

```mermaid
graph TD
    User["User"] -->|"Upload Contract"| Input["Input Processing"]
    Input --> Classification["Contract Classification"]
    Classification --> ClauseRetrieval["Clause Retrieval"]
    ClauseRetrieval --> ClauseAnalysis["Clause Analysis"]
    ClauseAnalysis --> ReviewPlan["Review Plan Creation"]
    ReviewPlan --> RoleBasedReview["Role-Based Review"]
    RoleBasedReview --> ReportGeneration["Report Generation"]
    ReportGeneration --> User
    
    VectorDB["Pinecone Vector Database"] <-->|"Query/Store"| ClauseRetrieval
    VectorDB <-->|"Embeddings"| ClauseLibrary["Clause Library"]
```

Sources: [all_agents_tutorials/ClauseAI.ipynb:8-60]()

## System Architecture

ClauseAI follows a structured workflow architecture built on LangGraph for directing the analysis process. The system integrates vector database capabilities with AI language models to process and analyze legal documents efficiently.

```mermaid
graph TD
    subgraph "Core Components"
        ClauseRetriever["ClauseRetriever"]
        VectorDB[("Pinecone Vector Storage")]
        LLMProcessor["OpenAI LLM Processor"]
        WorkflowGraph["LangGraph Workflow"]
    end
    
    subgraph "Data Models"
        ContractInfo["ContractInfo Model"]
        ReviewPlan["ReviewPlan Model"]
        Modification["Modification Model"]
        ContractReviewState["ContractReviewState"]
        StepAnalysis["StepAnalysis Model"]
    end
    
    subgraph "Processing Nodes"
        classifyContract["classify_contract()"]
        retrieveClauses["retrieve_clauses()"]
        executeStepClause["execute_step_clause()"]
        createReviewPlan["create_review_plan()"]
        executeStep["execute_step()"]
        generateFinalReport["generate_final_report()"]
    end
    
    ContractInput["Contract Document"] --> DocProcessor["Document Processor"]
    DocProcessor --> ContractText["Extracted Text"]
    ContractText --> classifyContract
    
    classifyContract --> ContractInfo
    ContractInfo --> retrieveClauses
    
    retrieveClauses --> ClauseRetriever
    ClauseRetriever <--> VectorDB
    
    retrieveClauses --> executeStepClause
    executeStepClause --> StepAnalysis
    StepAnalysis --> createReviewPlan
    createReviewPlan --> ReviewPlan
    
    ReviewPlan --> executeStep
    executeStep --> Modification
    
    executeStep --> generateFinalReport
    generateFinalReport --> FinalReport["Final Report"]
    
    LLMProcessor -.->|"Powers Analysis"| classifyContract
    LLMProcessor -.->|"Powers Analysis"| executeStepClause
    LLMProcessor -.->|"Powers Analysis"| createReviewPlan
    LLMProcessor -.->|"Powers Analysis"| executeStep
    LLMProcessor -.->|"Powers Analysis"| generateFinalReport
    
    WorkflowGraph -.->|"Orchestrates"| ProcessingNodes["All Processing Nodes"]
```

Sources: [all_agents_tutorials/ClauseAI.ipynb:168-319](), [all_agents_tutorials/ClauseAI.ipynb:443-471](), [all_agents_tutorials/ClauseAI.ipynb:477-830]()

## Key Components

### ClauseRetriever with Pinecone Integration

The `ClauseRetriever` class provides vector-based clause retrieval using Pinecone for semantic search and filtering.

**ClauseRetriever Architecture**
```mermaid
classDiagram
    class ClauseRetriever {
        -pc: PineconeGRPC
        -index_name: str = "contract-clauses"
        -embeddings: OpenAIEmbeddings
        -index: Pinecone.Index
        -vectorstore: Pinecone
        +__init__(json_file_path: Optional[str])
        -_load_clauses(json_file_path: str)
        -_index_contract_clauses(contract_data: Dict)
        +get_clauses_by_contract_type(contract_type, jurisdiction, k): List[Dict]
        +search_clauses(query, contract_type, jurisdiction, k): List[Dict]
    }
    
    class ClauseMetadata {
        <<BaseModel>>
        +jurisdiction: str
        +version: str
        +last_updated: str
    }
    
    ClauseRetriever ..> ClauseMetadata: uses for structure
    ClauseRetriever --> PineconeIndex: stores vectors in
    ClauseRetriever --> OpenAIEmbeddings: generates embeddings with
```

Sources: [all_agents_tutorials/ClauseAI.ipynb:168-319]()

**Retrieval Process**
```mermaid
graph LR
    JSONFile["clauses.json"] --> loadClauses["_load_clauses()"]
    loadClauses --> indexContract["_index_contract_clauses()"]
    indexContract --> createEmbedding["embeddings.embed_query()"]
    createEmbedding --> upsertBatch["index.upsert() batches of 100"]
    upsertBatch --> PineconeDB[("Pinecone Index: contract-clauses")]
    
    Query["Contract Type Query"] --> getClausesByType["get_clauses_by_contract_type()"]
    getClausesByType --> buildFilter["Build filter dict"]
    buildFilter --> embedQuery["embeddings.embed_query()"]
    embedQuery --> queryIndex["index.query() with filters"]
    queryIndex --> PineconeDB
    PineconeDB --> formatResults["Format results with metadata"]
    formatResults --> ReturnClauses["Return List[Dict] with clauses"]
```

Sources: [all_agents_tutorials/ClauseAI.ipynb:174-319]()

Key features of `ClauseRetriever`:
1. **Initialization** [174-194](): Connects to Pinecone GRPC, creates index reference, initializes vector store
2. **Clause Loading** [196-204](): Loads clause data from JSON and triggers indexing
3. **Indexing** [205-247](): Creates embeddings and upserts vectors in batches of 100
4. **Retrieval by Type** [249-282](): Queries by contract type and optional jurisdiction filter
5. **Semantic Search** [284-319](): Performs semantic similarity search with optional filters

The system uses metadata filtering to refine search results based on `contract_type`, `jurisdiction`, and other fields stored alongside vector embeddings.

Sources: [all_agents_tutorials/ClauseAI.ipynb:168-319]()

### Data Models

ClauseAI uses several Pydantic models to structure data throughout the analysis process:

| Model | Description | Fields | Source |
|-------|-------------|--------|--------|
| `ClauseMetadata` | Stores metadata about clauses | `jurisdiction: str`, `version: str`, `last_updated: str` | [168-172]() |
| `ContractInfo` | Information about the contract | `contract_type: str`, `industry: Optional[str]` | [443-445]() |
| `ReviewPlan` | Plan for contract review | `steps: List[str]` | [447-448]() |
| `Modification` | Suggested contract modification | `original_text: str`, `suggested_text: str`, `reason: str` | [450-453]() |
| `StepAnalysis` | Analysis from a specific role | `modifications: List[Modification]`, `analysis: str` | [469-471]() |
| `ContractReviewState` | The complete state of the review | 10 fields including contract text, modifications, analysis results | [455-467]() |

**ContractReviewState Fields (TypedDict)**
```python
class ContractReviewState(TypedDict):
    contract_text: str
    primary_objective: str
    specific_focus: Optional[str]
    contract_info: ContractInfo
    review_plan: ReviewPlan
    current_step: int
    modifications: Annotated[List[Modification], operator.add]       # Automatically combined
    clause_modifications: Annotated[List[Modification], operator.add]  # Automatically combined
    sections: Annotated[List[str], operator.add]                     # Automatically combined
    clause_analysis: Annotated[List[str], operator.add]              # Automatically combined
    clauses: Annotated[List[str], operator.add]
    final_report: str
```

The `Annotated` fields with `operator.add` enable automatic state reduction during parallel processing - results from multiple parallel executions are automatically combined into lists.

Sources: [all_agents_tutorials/ClauseAI.ipynb:168-172](), [all_agents_tutorials/ClauseAI.ipynb:443-471]()

### Workflow Nodes

The system uses a series of nodes within the LangGraph workflow to process contracts:

#### 1. classify_contract
Analyzes the contract to determine its type and industry.

```python
def classify_contract(state: ContractReviewState):
    """Node to classify the contract type and industry"""
    # Implementation details
    return {"contract_info": contract_info}
```

Sources: [all_agents_tutorials/ClauseAI.ipynb:562-575]()

#### 2. retrieve_clauses
Retrieves relevant clauses from the vector database based on contract type.

```python
def retrieve_clauses(state: ContractReviewState):
    """Node to retrieve clauses based on contract type and filter for relevancy"""
    # Implementation details
    return {"clauses": formatted_clauses, "current_step": 0}
```

Sources: [all_agents_tutorials/ClauseAI.ipynb:577-635]()

#### 3. execute_step_clause
Analyzes if each clause is clearly represented in the contract.

```python
def execute_step_clause(state: ContractReviewState):
    """Node to verify if each clause is clearly represented in the contract"""
    # Implementation details
    return return_dict
```

Sources: [all_agents_tutorials/ClauseAI.ipynb:638-668]()

#### 4. create_review_plan
Creates a detailed review plan with steps representing different legal roles.

```python
def create_review_plan(state: ContractReviewState):
    """Node to create a detailed review plan based on different legal roles/perspectives"""
    # Implementation details
    return {"review_plan": review_plan, "current_step": 0}
```

Sources: [all_agents_tutorials/ClauseAI.ipynb:671-708]()

#### 5. execute_step
Executes each step of the review plan with specific analysis.

```python
def execute_step(state: ContractReviewState):
    """Node to execute each step of the review plan with specific analysis"""
    # Implementation details
    return {"modifications": step_result.modifications, "sections": [section_summary]}
```

Sources: [all_agents_tutorials/ClauseAI.ipynb:710-742]()

#### 6. generate_final_report
Generates a comprehensive final report summarizing findings.

```python
def generate_final_report(state: ContractReviewState):
    """Node to generate the final report and summary."""
    # Implementation details
    return {"final_report": report}
```

Sources: [all_agents_tutorials/ClauseAI.ipynb:744-829]()

## Workflow Graph and State Management

ClauseAI's workflow is orchestrated using a `StateGraph` from LangGraph with state persistence through `MemorySaver` and `InMemoryStore`.

**Graph Construction and Execution Flow**
```mermaid
graph TD
    START(["START"]) --> classifyContract["classify_contract node"]
    classifyContract --> retrieveClauses["retrieve_clauses node"]
    retrieveClauses -->|"conditional_edges"| continueClause["continue_to_clauses_check_execute"]
    continueClause -->|"Send to each clause"| executeStepClause["execute_step_clause node"]
    executeStepClause -->|"all complete"| createReviewPlan["create_review_plan node"]
    createReviewPlan -->|"conditional_edges"| continuePlan["continue_to_plan_check_execute"]
    continuePlan -->|"Send to each step"| executeStep["execute_step node"]
    executeStep -->|"all complete"| generateFinalReport["generate_final_report node"]
    generateFinalReport --> END(["END"])
    
    subgraph "State Persistence"
        MemorySaver["MemorySaver checkpointer"]
        InMemoryStore["InMemoryStore store"]
    end
    
    graph["builder.compile()"] -.->|"checkpointer="| MemorySaver
    graph -.->|"store="| InMemoryStore
```

Sources: [all_agents_tutorials/ClauseAI.ipynb:886-921](), [all_agents_tutorials/ClauseAI.ipynb:852-862]()

### Graph Compilation

The graph is compiled with state management components:

```python
# Line 887-921
builder = StateGraph(ContractReviewState)

# Add nodes
builder.add_node("classify_contract", classify_contract)
builder.add_node("retrieve_clauses", retrieve_clauses)
builder.add_node("execute_step_clause", execute_step_clause)
builder.add_node("create_review_plan", create_review_plan)
builder.add_node("execute_step", execute_step)
builder.add_node("generate_final_report", generate_final_report)

# Add edges
builder.add_edge(START, "classify_contract")
builder.add_edge("classify_contract", "retrieve_clauses")
builder.add_conditional_edges("retrieve_clauses", continue_to_clauses_check_execute, ["execute_step_clause"])
builder.add_edge("execute_step_clause", "create_review_plan")
builder.add_conditional_edges("create_review_plan", continue_to_plan_check_execute, ["execute_step"])
builder.add_edge("execute_step", "generate_final_report")
builder.add_edge("generate_final_report", END)

# Compile with state persistence
checkpointer = MemorySaver()
in_memory_store = InMemoryStore()
graph = builder.compile(checkpointer=checkpointer, store=in_memory_store)
```

The `conditional_edges` enable the map-reduce pattern, allowing:
1. Multiple clauses to be analyzed in parallel via `execute_step_clause`
2. Multiple review steps (legal roles) to be executed in parallel via `execute_step`

Sources: [all_agents_tutorials/ClauseAI.ipynb:886-921]()

## Parallel Processing with Map-Reduce

ClauseAI implements parallel processing using LangGraph's map-reduce pattern to improve efficiency when analyzing contracts. The system uses `Send` operations to fan out work and automatic reduction to combine results:

**Map-Reduce Pattern for Parallel Processing**
```mermaid
graph TD
    subgraph "Parallel Clause Analysis via continue_to_clauses_check_execute"
        retrieveClauses["retrieve_clauses node"] --> fanOutClauses["Send operations"]
        fanOutClauses -->|"Send 1"| executeClause1["execute_step_clause instance 1"]
        fanOutClauses -->|"Send 2"| executeClause2["execute_step_clause instance 2"]
        fanOutClauses -->|"Send N"| executeClauseN["execute_step_clause instance N"]
        executeClause1 --> clauseReduce["Automatic state reduction"]
        executeClause2 --> clauseReduce
        executeClauseN --> clauseReduce
        clauseReduce --> createReviewPlan["create_review_plan node"]
    end
    
    subgraph "Parallel Role-Based Analysis via continue_to_plan_check_execute"
        createReviewPlan --> fanOutRoles["Send operations"]
        fanOutRoles -->|"Send 1"| executeRole1["execute_step instance 1"]
        fanOutRoles -->|"Send 2"| executeRole2["execute_step instance 2"]
        fanOutRoles -->|"Send N"| executeRoleN["execute_step instance N"]
        executeRole1 --> roleReduce["Automatic state reduction"]
        executeRole2 --> roleReduce
        executeRoleN --> roleReduce
        roleReduce --> generateFinalReport["generate_final_report node"]
    end
```

Sources: [all_agents_tutorials/ClauseAI.ipynb:852-862]()

### Implementation Details

The parallel processing is implemented using two conditional edge functions:

1. **`continue_to_clauses_check_execute(state: ContractReviewState)`**: Creates a `Send` operation for each clause in `state["clauses"]`, routing to the `execute_step_clause` node. Each instance receives the contract text and a single clause.

2. **`continue_to_plan_check_execute(state: ContractReviewState)`**: Creates a `Send` operation for each step in `state["review_plan"].steps`, routing to the `execute_step` node. Each instance receives the contract text and a single review step.

The state reduction happens automatically through the `Annotated` fields in `ContractReviewState`:
- `modifications: Annotated[List[Modification], operator.add]`: Modifications from all parallel executions are combined
- `clause_modifications: Annotated[List[Modification], operator.add]`: Clause-specific modifications are combined
- `sections: Annotated[List[str], operator.add]`: Section analyses are combined
- `clause_analysis: Annotated[List[str], operator.add]`: Clause analyses are combined

Sources: [all_agents_tutorials/ClauseAI.ipynb:852-862](), [all_agents_tutorials/ClauseAI.ipynb:455-467]()

## User Interface

ClauseAI provides a user interface for uploading contracts and specifying analysis objectives:

```mermaid
graph TD
    subgraph "User Interface Components"
        UploadWidget["FileUpload Widget"]
        PrimaryObjectiveInput["Primary Objective Input"]
        SpecificFocusInput["Specific Focus Input"]
        SaveButton["Save & Extract Button"]
    end
    
    User["User"] -->|"Uploads"| UploadWidget
    User -->|"Enters"| PrimaryObjectiveInput
    User -->|"Enters"| SpecificFocusInput
    User -->|"Clicks"| SaveButton
    
    UploadWidget -->|"Triggers"| HandleFileUpload["handle_file_upload()"]
    HandleFileUpload -->|"Saves"| UploadedFile["Uploaded File"]
    
    SaveButton -->|"Triggers"| SaveInputsExtract["save_inputs_and_extract_file_content()"]
    SaveInputsExtract -->|"Reads"| UploadedFile
    SaveInputsExtract -->|"Processes"| ExtractText["Extract Text Function"]
    ExtractText -->|"Returns"| ContractText["Contract Text"]
    
    PrimaryObjectiveInput -->|"Provides"| PrimaryObjective["Primary Objective"]
    SpecificFocusInput -->|"Provides"| SpecificFocus["Specific Focus"]
    
    ContractText --> GraphInvoke["Invoke Analysis Graph"]
    PrimaryObjective --> GraphInvoke
    SpecificFocus --> GraphInvoke
    
    GraphInvoke -->|"Returns"| AnalysisResult["Analysis Result"]
    AnalysisResult -->|"Display"| User
```

Sources: [all_agents_tutorials/ClauseAI.ipynb:979-1066]()

## Document Processing

The system can process different types of contract documents:

| Document Type | Processing Function | Description |
|---------------|---------------------|-------------|
| PDF | `extract_text_from_pdf()` | Extracts text from PDF files using PyPDF2 |
| DOCX | `extract_text_from_docx()` | Extracts text from DOCX files using python-docx |

Sources: [all_agents_tutorials/ClauseAI.ipynb:985-997]()

## Report Generation and Modification Tracking

ClauseAI generates two types of outputs: a text-based analysis report and a modified DOCX contract with tracked changes.

### Text Report Generation

The `generate_final_report` function [744-829]() produces a comprehensive report by:

1. **Aggregating Modifications**: Combines `clause_modifications` and `planner_modifications` (modifications from role-based reviews)
2. **LLM Summarization**: Invokes the LLM to summarize all modifications from a legal expert's perspective
3. **Report Assembly**: Creates a structured text report with sections for overview, findings, and recommendations

**Report Structure**
```
===============================================
                  Contract Review Report       
===============================================

Contract Overview
-----------------
- Primary Objective
- Specific Focus
- Contract Type
- Industry

Sections and Clauses Analyzed
------------------------------
- Total Sections Reviewed
- Total Clauses Analyzed

Key Findings and Analysis
--------------------------
- Clause analysis summaries

Highlights of Suggested Modifications
--------------------------------------
- LLM-generated summary of modifications

Compliance and Risk Assessment
-------------------------------
- Compliance review notes
- Risk assessment

Final Notes
------------
- Recommendations for legal review
```

Sources: [all_agents_tutorials/ClauseAI.ipynb:744-829]()

### Contract Modification Tracking

The `apply_modifications_to_contract` function [1339-1395]() generates a DOCX file with visual change tracking:

**Modification Application Process**
```mermaid
graph TD
    ContractText["Original Contract Text"] --> splitParagraphs["Split into paragraphs"]
    ModificationsList["all_modifications List"] --> splitParagraphs
    
    splitParagraphs --> checkMatch["Check if paragraph contains modification"]
    checkMatch -->|"Match found"| createPara["Create paragraph with formatting"]
    checkMatch -->|"No match"| addUnchanged["Add paragraph as-is"]
    
    createPara --> strikethrough["Add original text with strikethrough"]
    strikethrough --> addSuggested["Add suggested text in red"]
    addSuggested --> addReason["Add reason in gray"]
    
    addUnchanged --> nextPara["Process next paragraph"]
    addReason --> nextPara
    nextPara --> saveDocx["doc.save() to DOCX file"]
```

**Change Formatting**:
- **Original text**: Strikethrough formatting (via `add_strikethrough()`)
- **Suggested text**: Red color (`RGBColor(255, 0, 0)`)
- **Reason**: Gray color (`RGBColor(128, 128, 128)`)

Sources: [all_agents_tutorials/ClauseAI.ipynb:1335-1395]()

## Usage Example

A typical usage of ClauseAI involves:

1. Upload a contract document (PDF or DOCX)
2. Specify the primary objective (e.g., "Negotiate better terms and ensure compliance")
3. Optionally specify a specific focus area
4. Initiate the analysis process
5. Review the generated report
6. Download the modified contract with suggested changes

Sources: [all_agents_tutorials/ClauseAI.ipynb:979-1066](), [all_agents_tutorials/ClauseAI.ipynb:1168-1183]()

## Benefits and Applications

ClauseAI offers several advantages for contract analysis:

1. **Efficiency**: Parallel processing reduces analysis time
2. **Accuracy**: Domain-specific expertise through specialized AI roles
3. **Customization**: Flexible, tailored reports based on objectives
4. **Scalability**: Ability to process multiple contracts simultaneously
5. **Comprehensive Analysis**: Multiple legal perspectives applied to each contract

Sources: [all_agents_tutorials/ClauseAI.ipynb:53-59]()

---

# Page: E2E Testing Agent

# E2E Testing Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [all_agents_tutorials/e2e_testing_agent.ipynb](all_agents_tutorials/e2e_testing_agent.ipynb)
- [data/e2e_testing_agent_app.py](data/e2e_testing_agent_app.py)
- [data/e2e_testing_agent_register.html](data/e2e_testing_agent_register.html)
- [images/e2e_testing_agent_app_workflow.jpeg](images/e2e_testing_agent_app_workflow.jpeg)

</details>



## Purpose and Scope

The E2E Testing Agent is an intelligent system designed to automate end-to-end (E2E) testing of web applications through natural language instructions. It enables users to specify test cases in natural language and automatically generates, executes, and reports on Playwright-based tests. This agent bridges the gap between human test requirements and programmatic browser testing, making E2E testing more accessible to those without extensive programming knowledge.

This page documents the architecture, workflow, and implementation of the E2E Testing Agent. For information about other specialized agents in this repository, see the [Task-Specific Agents](#4) overview.

Sources: [all_agents_tutorials/e2e_testing_agent.ipynb:7-38]()

## Architecture Overview

The E2E Testing Agent implements a LangGraph-based workflow that transforms natural language test instructions into executable Playwright scripts. The system consists of a Flask web server (defined in [data/e2e_testing_agent_app.py]()), which hosts the sample application being tested, and a LangGraph state machine that coordinates code generation through an LLM (AzureChatOpenAI or OpenAI).

### Core Components and Data Flow

```mermaid
graph TB
    subgraph "User Interface Layer"
        query["state['query']: Natural language test instructions"]
        report["state['report']: Generated test report"]
    end

    subgraph "LangGraph State Machine (workflow)"
        convert["convert_user_instruction_to_actions()
        → Produces state['actions']"]
        
        init["get_initial_action()
        → Initializes state['script']"]
        
        getDom["get_website_state()
        → Updates state['website_state']"]
        
        genCode["generate_code_for_action()
        → Generates state['current_action_code']"]
        
        validate["validate_generated_action()
        → Uses ast.parse() for syntax check"]
        
        decide{{"decide_next_path()
        Returns: str"}}
        
        handleErr["handle_generation_error()"]
        postProc["post_process_script()
        → Generates state['test_name']"]
        
        exec["execute_test_case()
        → Uses ipytest.run()"]
        
        genRpt["generate_test_report()"]
    end

    subgraph "External Dependencies"
        llm["AzureChatOpenAI / OpenAI
        (llm variable)"]
        
        playwright["async_playwright
        Chromium browser"]
        
        flask["Flask app.run()
        Port 5000"]
        
        pytest["pytest framework
        via ipytest"]
        
        ast["Python ast.parse()
        for validation"]
    end

    query --> convert
    convert --> init
    init --> getDom
    getDom --> genCode
    genCode --> validate
    validate --> decide
    
    decide -- "handle_generation_error" --> handleErr
    decide -- "get_website_state" --> getDom
    decide -- "post_process_script" --> postProc
    
    handleErr --> report
    postProc --> exec
    exec --> genRpt
    genRpt --> report
    
    genCode <--> llm
    getDom <--> playwright
    exec --> pytest
    validate --> ast
    playwright <--> flask
```

Sources: [all_agents_tutorials/e2e_testing_agent.ipynb:662-704](), [all_agents_tutorials/e2e_testing_agent.ipynb:18-22](), [all_agents_tutorials/e2e_testing_agent.ipynb:123-129](), [data/e2e_testing_agent_app.py:1-12]()

### State Management with GraphState TypedDict

The agent maintains workflow state through the `GraphState` TypedDict, defined at [all_agents_tutorials/e2e_testing_agent.ipynb:146-162](). Each node function receives this state as input and returns an updated state dictionary. The state fields track the test generation lifecycle:

| Field | Type | Purpose in Code |
|-------|------|-----------------|
| `messages` | `Sequence[HumanMessage \| AIMessage]` | LangChain message history |
| `query` | `str` | Input to `convert_user_instruction_to_actions()` |
| `actions` | `List[str]` | Output from ActionList parser, iterated by workflow |
| `target_url` | `str` | Used in `get_initial_action()` to create page.goto() |
| `current_action` | `int` | Loop counter, checked by `decide_next_path()` |
| `current_action_code` | `str` | Generated by LLM, validated by `ast.parse()` |
| `aggregated_raw_actions` | `str` | Accumulated context for LLM prompt |
| `script` | `str` | Playwright code string, modified via `re.sub()` |
| `website_state` | `str` | DOM HTML from `await page.content()` |
| `error_message` | `str` | Set by validators, triggers error path |
| `test_evaluation_output` | `str` | PyTest stdout capture |
| `test_name` | `str` | Function name for pytest decorator |

The `ActionList` Pydantic model ([all_agents_tutorials/e2e_testing_agent.ipynb:160-162]()) defines the schema for parsing LLM output into structured actions:

```python
class ActionList(BaseModel):
    actions: List[str] = Field(..., description="List of atomic actions for end-to-end testing")
```

Sources: [all_agents_tutorials/e2e_testing_agent.ipynb:146-162]()

## Test Generation Process

The E2E Testing Agent follows a five-step process to generate and execute tests:

```mermaid
flowchart LR
    subgraph "E2E Testing Process"
        direction LR
        step1["1. Instructions To Actions Conversion"]
        step2["2. Playwright Code Generation"]
        step3["3. Assertions Generation"]
        step4["4. Test Execution"]
        step5["5. Report Generation"]
        
        step1 --> step2 --> step3 --> step4 --> step5
    end
```

Sources: [all_agents_tutorials/e2e_testing_agent.ipynb:24-36]()

### 1. Instructions To Actions Conversion

The `convert_user_instruction_to_actions()` function ([all_agents_tutorials/e2e_testing_agent.ipynb:186-243]()) implements the first workflow node. It uses a `PydanticOutputParser` to parse LLM output into the `ActionList` model.

**Prompt Template Structure:**

The function constructs a `ChatPromptTemplate` with:
- **SystemMessagePromptTemplate**: Defines the agent's role as an "end-to-end testing specialist"
- **HumanMessagePromptTemplate**: Provides few-shot examples and instructs the LLM to output JSON with an "actions" key

**Key Instructions in Prompt:**
- "The first action must always be navigating to the target URL"
- "The last action should always be asserting the expected outcome"
- "Each action should be a clear, atomic step that can be translated into code"

**LLM Chain Execution:**

```mermaid
graph LR
    stateQuery["state['query']"] --> template["ChatPromptTemplate.from_messages()"]
    template --> chain["chat_template | llm | output_parser"]
    chain --> llmInvoke["chain.invoke({'query': state['query']})"]
    llmInvoke --> parser["PydanticOutputParser(ActionList)"]
    parser --> output["actions_structure.actions → state['actions']"]
```

**Example Output:**

For input "Test the login flow", the LLM returns:
```json
{
  "actions": [
    "Navigate to the login page via the URL.",
    "Locate and enter a valid email in the 'Email' input field",
    "Enter a valid password in the 'Password' input field",
    "Click the 'Login' button to submit credentials",
    "Verify that the user is logged in by expecting that the correct user name appears in the website header."
  ]
}
```

Sources: [all_agents_tutorials/e2e_testing_agent.ipynb:186-243](), [all_agents_tutorials/e2e_testing_agent.ipynb:211-230]()

### 2. Initial Setup and Website State Retrieval

**`get_initial_action()` Function ([all_agents_tutorials/e2e_testing_agent.ipynb:261-287]())**

This function generates the initial Playwright script template as a Python string. The script includes:

- Import statements: `from playwright.async_api import async_playwright` and `import asyncio`
- An async function `generated_script_run()` that:
  - Launches a Chromium browser: `browser = await p.chromium.launch()`
  - Creates a new page: `page = await browser.new_page()`
  - Navigates to `state['target_url']`: `await page.goto("{state['target_url']}")`
  - Contains a `# Next Action` placeholder for code insertion
  - Retrieves DOM: `dom_state = await page.content()`
  - Returns the DOM state

The function increments `state['current_action']` from 0 to 1, preparing for the next action.

**`get_website_state()` Function ([all_agents_tutorials/e2e_testing_agent.ipynb:301-316]())**

This function executes the current Playwright script to capture the webpage's DOM:

```mermaid
graph LR
    script["state['script']"] --> exec["exec(state['script'], exec_namespace)"]
    exec --> call["await exec_namespace['generated_script_run']()"]
    call --> dom["dom_content (HTML string)"]
    dom --> update["state['website_state'] = dom_content"]
```

**Implementation Details:**
- Uses Python's `exec()` to execute the script string
- Calls the `generated_script_run()` async function from the namespace
- Stores the returned HTML DOM in `state['website_state']`
- This DOM provides context for subsequent LLM code generation

Sources: [all_agents_tutorials/e2e_testing_agent.ipynb:261-287](), [all_agents_tutorials/e2e_testing_agent.ipynb:301-316]()

### 3. Code Generation for Actions

**`generate_code_for_action()` Function ([all_agents_tutorials/e2e_testing_agent.ipynb:330-386]())**

This function generates Playwright code for each action by providing the LLM with structured context.

**Prompt Construction:**

```mermaid
graph TB
    subgraph "LLM Prompt Context"
        action["state['actions'][state['current_action']]
        e.g., 'Enter a valid username'"]
        
        dom["state['website_state']
        Complete HTML DOM string"]
        
        previous["state['aggregated_raw_actions']
        Previously generated code"]
        
        lastCheck["Check: current_action == len(actions) - 1
        If true: last_action_assertion"]
    end
    
    subgraph "ChatPromptTemplate Variables"
        action --> promptVar1["{action}"]
        dom --> promptVar2["{website_state}"]
        previous --> promptVar3["{previous_actions}"]
        lastCheck --> promptVar4["{last_action_assertion}"]
    end
    
    subgraph "LLM Instructions"
        promptVar1 --> sys["System: 'You are an end-to-end testing specialist'"]
        promptVar2 --> human["Human: Instructions + Context"]
        promptVar3 --> human
        promptVar4 --> human
    end
    
    sys --> llmChain["chat_template | llm"]
    human --> llmChain
    llmChain --> code["current_action_code: Atomic Playwright code"]
```

**Key Prompt Instructions:**
- "This <Action> code will be inserted into an existing Playwright script. Therefore the code should be atomic."
- "Assume that browser and page variables are defined"
- "You are writing async code so always await when using Playwright commands"
- "When locating elements in the <DOM> try to use the data-testid attribute as a selector if it exists"
- "Your output should be only an atomic Python Playwright code... Do not enclose the code in backticks"

**Assertion Generation for Last Action:**

When `state['current_action']` equals `len(state['actions']) - 1`, the prompt includes:
```
"Use playwright expect to verify whether the test was successful for this action."
```

This triggers the LLM to generate code like:
```python
await expect(page.locator('[data-testid="successMessage"]')).toBeVisible()
```

Sources: [all_agents_tutorials/e2e_testing_agent.ipynb:330-386](), [all_agents_tutorials/e2e_testing_agent.ipynb:347-350]()

### 4. Code Validation and Integration

**`validate_generated_action()` Function ([all_agents_tutorials/e2e_testing_agent.ipynb:401-449]())**

This function validates and integrates generated code into the script through a three-step process:

**Validation Steps:**

```mermaid
graph TB
    code["state['current_action_code']"] --> syntaxCheck["ast.parse(current_action_code)"]
    
    syntaxCheck -- "SyntaxError" --> error1["Return state with error_message:
    'Invalid Python code: {e}'"]
    
    syntaxCheck -- "Success" --> playwrightCheck["Check: 'page.' in current_action_code"]
    
    playwrightCheck -- "False" --> error2["Return state with error_message:
    'No Playwright page command found'"]
    
    playwrightCheck -- "True" --> indent["Add indentation:
    indentation = '    ' * 2"]
    
    indent --> insert["re.sub(r'# Next Action', code_to_insert, script, count=1)"]
    
    insert --> updateState["Update state:
    - script (with new code)
    - current_action += 1
    - aggregated_raw_actions += code"]
```

**Code Insertion Format:**

The validated code is inserted as:
```python
# Action {current_action}
{indented_current_action_code}

# Next Action
```

**Indentation:**
- Uses `"    " * 2` (8 spaces) for proper nesting within the async function
- Splits code by `\n` and prepends indentation to each line
- Rejoins with `\n` to create properly formatted code

**State Updates:**
- `state['script']`: Updated with inserted code via regex substitution
- `state['current_action']`: Incremented to move to next action
- `state['aggregated_raw_actions']`: Appends raw code for future LLM context

Sources: [all_agents_tutorials/e2e_testing_agent.ipynb:401-449](), [all_agents_tutorials/e2e_testing_agent.ipynb:429-433]()

### 5. Decision Flow Control

**`decide_next_path()` Function ([all_agents_tutorials/e2e_testing_agent.ipynb:464-473]())**

This conditional routing function determines the next node in the LangGraph workflow based on the current state:

```mermaid
graph TB
    decide["{decide_next_path(state)}"] --> check1{"state['error_message'] is not None?"}
    
    check1 -- "True" --> route1["return 'handle_generation_error'"]
    
    check1 -- "False" --> check2{"state['current_action'] >= len(state['actions'])?"}
    
    check2 -- "True" --> route2["return 'post_process_script'"]
    
    check2 -- "False" --> route3["return 'get_website_state'"]
```

**Return Values:**
- `"handle_generation_error"`: Routes to error handling when validation fails
- `"post_process_script"`: Routes to finalization when all actions are complete
- `"get_website_state"`: Routes to DOM retrieval for next action iteration

This function is used in the workflow definition:
```python
workflow.add_conditional_edges(
    "validate_generated_action", 
    decide_next_path, 
    ['get_website_state', 'handle_generation_error', "post_process_script"]
)
```

Sources: [all_agents_tutorials/e2e_testing_agent.ipynb:464-473](), [all_agents_tutorials/e2e_testing_agent.ipynb:695]()

### 6. Script Finalization and Execution

**`post_process_script()` Function ([all_agents_tutorials/e2e_testing_agent.ipynb:525-559]())**

This function transforms the generated script into a pytest-compatible test:

**Script Finalization:**
```python
final_playwright_script = re.sub(r'# Next Action.*', 'await browser.close()', state["script"], flags=re.DOTALL)
```
- Removes the `# Next Action` placeholder and everything after it
- Replaces it with `await browser.close()` to properly close the browser

**Test Name Generation:**

The function uses an LLM to generate a valid Python function name:
```python
test_name = chain.invoke({"query": state["query"]}).content
```

**Pytest Integration:**

The final test script structure:
```python
import pytest
{final_playwright_script}

@pytest.mark.asyncio
async def {test_name.strip()}():
    await generated_script_run()
```

**`execute_test_case()` Function ([all_agents_tutorials/e2e_testing_agent.ipynb:574-593]())**

This function executes the generated test and captures output:

```mermaid
graph LR
    script["state['script']"] --> execGlobal["exec(state['script'], globals())"]
    execGlobal --> nestAsync["nest_asyncio.apply()"]
    nestAsync --> redirect["redirect_stdout(output)"]
    redirect --> run["ipytest.run()"]
    run --> capture["output.getvalue()"]
    capture --> stateUpdate["state['test_evaluation_output']"]
```

**Key Implementation Details:**
- Uses `exec()` to load the test into the global namespace
- Applies `nest_asyncio.apply()` to allow nested async event loops in Jupyter
- Redirects stdout using `contextlib.redirect_stdout()` to capture PyTest output
- Uses `ipytest.run()` to execute PyTest in the notebook environment

Sources: [all_agents_tutorials/e2e_testing_agent.ipynb:525-559](), [all_agents_tutorials/e2e_testing_agent.ipynb:574-593]()

### 7. Report Generation

**`generate_test_report()` Function ([all_agents_tutorials/e2e_testing_agent.ipynb:609-639]())**

This function formats the final test report by extracting and combining workflow artifacts.

**PyTest Output Extraction:**

Uses regex to extract PyTest result headers:
```python
pattern = r"(?:\x1b\[[0-9;]*m)?=+\s?.*?\s?=+(?:\x1b\[[0-9;]*m)?"
matches = re.findall(pattern, state["test_evaluation_output"])
pytest_extracted_results = "\n".join(matches)
```

This captures lines like:
- `====== test session starts ======`
- `====== 1 passed in 2.34s ======`

**Actions Formatting:**

Converts the actions list to a numbered format:
```python
actions_taken = "\n".join(f"{i + 1}. {item}" for i, item in enumerate(state.get("actions", [])))
```

**Final Report Structure:**

The report is formatted as Markdown:
```markdown
# Test Generation Report
Generated one test called {state["test_name"]} for the endpoint {state["target_url"]}.

## Test Evaluation Result
{pytest_extracted_results}

## Actions Taken During The Test Case
{actions_taken}

## Generated Script
```python
{state["script"]}
```
```

**Error Handling:**

The `handle_generation_error()` function ([all_agents_tutorials/e2e_testing_agent.ipynb:488-509]()) generates an alternative report format when errors occur, including:
- Error message from `state['error_message']`
- Attempted actions
- Partially generated script for debugging

Sources: [all_agents_tutorials/e2e_testing_agent.ipynb:609-639](), [all_agents_tutorials/e2e_testing_agent.ipynb:488-509]()

## Sample Web Application

The E2E Testing Agent operates on a sample registration form served by a Flask application defined in [data/e2e_testing_agent_app.py:1-12](). This provides a concrete testing target with common web form patterns.

### Flask Application Structure

**Flask Server Implementation:**

```python
from flask import Flask, Response

app = Flask(__name__)

@app.route('/')
def index():
    with open("../data/e2e_testing_agent_register.html", "r") as html_file:
        content = html_file.read()
    return Response(content, mimetype="text/html")

if __name__ == '__main__':
    app.run(debug=True)
```

The server runs on `http://127.0.0.1:5000` and serves the HTML form.

### HTML Form Elements and Data-TestIDs

The registration form ([data/e2e_testing_agent_register.html:75-94]()) includes strategically placed `data-testid` attributes for reliable element selection:

```mermaid
graph TB
    subgraph "Form Structure (e2e_testing_agent_register.html)"
        form["form id='registrationForm'"]
        
        username["input id='username'
        data-testid='usernameInput'"]
        
        password["input id='password'
        data-testid='passwordInput'"]
        
        confirm["input id='confirmPassword'
        data-testid='confirmPasswordInput'"]
        
        button["button onclick='register()'
        data-testid='registerButton'"]
        
        success["div id='successMessage'
        data-testid='successMessage'"]
        
        pwdErr["div id='passwordError'
        'Password must be at least 6 characters'"]
        
        confErr["div id='confirmError'
        'Passwords do not match'"]
    end
    
    form --> username
    form --> password
    form --> confirm
    form --> button
    form --> success
    form --> pwdErr
    form --> confErr
```

**JavaScript Validation Logic ([data/e2e_testing_agent_register.html:98-125]()):**

The `register()` function implements client-side validation:
- Checks `password.length <= 5` → displays `passwordError`
- Checks `password !== confirmPassword` → displays `confirmError`
- If valid: displays `successMessage`, hides form

**Playwright Selection Strategy:**

The LLM is instructed to prefer `data-testid` selectors, generating code like:
```python
await page.fill('[data-testid="usernameInput"]', 'testuser')
await page.fill('[data-testid="passwordInput"]', 'password123')
await page.click('[data-testid="registerButton"]')
await expect(page.locator('[data-testid="successMessage"]')).toBeVisible()
```

Sources: [data/e2e_testing_agent_app.py:1-12](), [data/e2e_testing_agent_register.html:75-128](), [all_agents_tutorials/e2e_testing_agent.ipynb:347-350]()

## LangGraph Workflow Implementation

The E2E Testing Agent is implemented as a LangGraph workflow with nodes representing each function in the process. The graph structure defines how data flows between functions and how decision points route execution.

```mermaid
graph TD
    subgraph "LangGraph Workflow Components"
        entryPoint["Entry Point: convert_user_instruction_to_actions"]
        
        convert["convert_user_instruction_to_actions"]
        getInitial["get_initial_action"]
        getWebsite["get_website_state"]
        generateCode["generate_code_for_action"]
        validate["validate_generated_action"]
        
        decision{{"decide_next_path"}}
        
        handleError["handle_generation_error"]
        postProcess["post_process_script"]
        execute["execute_test_case"]
        report["generate_test_report"]
        
        end_["END"]
        
        entryPoint --> convert
        convert --> getInitial
        getInitial --> getWebsite
        getWebsite --> generateCode
        generateCode --> validate
        validate --> decision
        
        decision -- "handle_generation_error" --> handleError
        decision -- "get_website_state" --> getWebsite
        decision -- "post_process_script" --> postProcess
        
        handleError --> end_
        postProcess --> execute
        execute --> report
        report --> end_
    end
```

Sources: [all_agents_tutorials/e2e_testing_agent.ipynb:662-703]()

## Practical Example: Registration Form Test

This example demonstrates the complete workflow for testing the registration form.

### User Input and Action Decomposition

**User Query:**
```
"Test the registration form with valid input and verify successful registration"
```

**LLM-Generated Actions ([all_agents_tutorials/e2e_testing_agent.ipynb:211-230]()):**

The `PydanticOutputParser` extracts this structure:
```json
{
  "actions": [
    "Navigate to the registration page via the URL.",
    "Locate and enter a valid username in the 'Username' input field",
    "Enter a valid password in the 'Password' input field",
    "Enter the same password in the 'Confirm Password' input field",
    "Click the 'Register' button to submit the form",
    "Verify that the success message 'Registration successful!' is visible"
  ]
}
```

### Generated Playwright Code

For each action, the LLM generates code based on the DOM state. Example generated code:

**Action 2 - Enter Username:**
```python
username = "testuser123"
await page.fill('[data-testid="usernameInput"]', username)
```

**Action 3 - Enter Password:**
```python
password = "password123"
await page.fill('[data-testid="passwordInput"]', password)
```

**Action 4 - Confirm Password:**
```python
await page.fill('[data-testid="confirmPasswordInput"]', password)
```

**Action 5 - Click Register:**
```python
await page.click('[data-testid="registerButton"]')
```

**Action 6 - Verify Success (with assertion):**
```python
from playwright.async_api import expect
await expect(page.locator('[data-testid="successMessage"]')).toBeVisible()
```

### Final Pytest Script

After `post_process_script()`, the complete test:

```python
import pytest
from playwright.async_api import async_playwright
import asyncio

async def generated_script_run():
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page()
        
        # Action 0
        await page.goto("http://127.0.0.1:5000")
        
        # Action 1
        username = "testuser123"
        await page.fill('[data-testid="usernameInput"]', username)
        
        # Action 2
        password = "password123"
        await page.fill('[data-testid="passwordInput"]', password)
        
        # Action 3
        await page.fill('[data-testid="confirmPasswordInput"]', password)
        
        # Action 4
        await page.click('[data-testid="registerButton"]')
        
        # Action 5
        from playwright.async_api import expect
        await expect(page.locator('[data-testid="successMessage"]')).toBeVisible()
        
        await browser.close()

@pytest.mark.asyncio
async def test_registration_form_valid_input():
    await generated_script_run()
```

### Test Execution and Report

The `execute_test_case()` function runs this test via `ipytest.run()` and captures output like:

```
====== test session starts ======
collected 1 item

test_registration_form_valid_input PASSED [100%]

====== 1 passed in 2.34s ======
```

The final report includes this PyTest output, the action list, and the complete script.

Sources: [all_agents_tutorials/e2e_testing_agent.ipynb:211-230](), [data/e2e_testing_agent_register.html:81-94](), [all_agents_tutorials/e2e_testing_agent.ipynb:525-559]()

## Implementation Details and Considerations

### LLM Model Configuration

The agent uses Azure OpenAI by default ([all_agents_tutorials/e2e_testing_agent.ipynb:123-129]()):

```python
llm = AzureChatOpenAI(
    model_name=os.getenv("AZURE_OPENAI_LLM_MODEL"),
    deployment_name=os.getenv("AZURE_OPENAI_LLM_MODEL_DEPLOYMENT"),
    temperature=0.0,
    streaming=True,
)
```

The `temperature=0.0` setting ensures deterministic code generation for consistency.

### Environment Requirements

**Required Libraries ([all_agents_tutorials/e2e_testing_agent.ipynb:64]()):**

- `langchain==0.2.16`, `langchain-community==0.2.16`, `langchain-core==0.2.38`
- `langchain-openai==0.1.23`, `langgraph==0.2.18`
- `playwright` via `pytest-playwright==0.5.2`
- `ipytest==0.14.2` for Jupyter integration
- `nest-asyncio==1.6.0` for async event loop compatibility
- `Flask==3.0.3` for web server

**Playwright Installation:**

After pip install, Playwright browsers must be installed:
```bash
playwright install chromium
```

### Windows Compatibility

The notebook includes a critical note ([all_agents_tutorials/e2e_testing_agent.ipynb:47-48]()):

> **WINDOWS ISSUE!**  
> **Note: To run Playwright in Jupyter on Windows you need to follow this issue https://github.com/microsoft/playwright-python/issues/178#issuecomment-1302869947**

This involves installing the `nest-asyncio` package and calling `nest_asyncio.apply()` before running tests.

### Limitations

1. **Browser Support**: The agent hardcodes `p.chromium.launch()` ([all_agents_tutorials/e2e_testing_agent.ipynb:267](). Multi-browser testing requires manual modification.

2. **DOM Context Window**: The entire HTML DOM is passed to the LLM in each prompt. For very large pages, this may exceed token limits.

3. **Error Recovery**: If code generation fails, the `handle_generation_error` path terminates the workflow. There is no automatic retry mechanism.

4. **Selector Fragility**: While `data-testid` attributes are preferred, generated selectors may break if the page structure changes.

5. **Async Event Loop**: The `nest_asyncio.apply()` workaround ([all_agents_tutorials/e2e_testing_agent.ipynb:581]()) is required for Jupyter compatibility but may have side effects in some environments.

Sources: [all_agents_tutorials/e2e_testing_agent.ipynb:47-48](), [all_agents_tutorials/e2e_testing_agent.ipynb:64](), [all_agents_tutorials/e2e_testing_agent.ipynb:123-129](), [all_agents_tutorials/e2e_testing_agent.ipynb:267](), [all_agents_tutorials/e2e_testing_agent.ipynb:581]()

## Conclusion

The E2E Testing Agent represents a powerful bridge between natural language test specifications and automated browser testing. By leveraging LLMs and a structured workflow, it makes end-to-end testing more accessible to users without deep technical expertise in test automation frameworks. The system dynamically adapts to web pages, generates and executes tests, and provides clear reporting, streamlining the E2E testing process.

Sources: [all_agents_tutorials/e2e_testing_agent.ipynb:37-38]()

---

# Page: Taskifier: Task Management

# Taskifier Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [all_agents_tutorials/taskifier.ipynb](all_agents_tutorials/taskifier.ipynb)
- [data/Taskifier data/job-application-history.txt](data/Taskifier data/job-application-history.txt)
- [data/Taskifier data/school-assignment-history.txt](data/Taskifier data/school-assignment-history.txt)
- [data/Taskifier data/startup-project-history.txt](data/Taskifier data/startup-project-history.txt)

</details>



## Overview

The Taskifier Agent is a specialized AI system designed to optimize task management and workflow productivity. It addresses common productivity challenges by analyzing a user's work style, understanding task requirements, and generating personalized approaches to completing tasks. The agent is particularly useful for individuals who struggle with procrastination due to unclear objectives or complex task breakdowns.

Unlike the [Project Manager Assistant](#4.2) which focuses on project setup and planning, the Taskifier Agent specifically targets personal workflow optimization and task decomposition at an individual level.

Sources: [all_agents_tutorials/taskifier.ipynb:27-39]()

## Motivation

Procrastination and inefficient workflows are common challenges, particularly among college students and non-administrative personnel. This often stems from a lack of clarity in how to approach tasks with multiple decision points. For example, a software engineer tasked with building a sign-in page might be paralyzed by questions like "Should I build an auth server first or create the front end first?", which can branch into smaller sub-questions and ultimately lead to procrastination.

The Taskifier Agent aims to solve this problem by:
1. Analyzing and organizing tasks that users need to complete
2. Using LLMs to qualitatively dissect task information
3. Conducting behavioral analysis to identify underlying patterns in how users approach different tasks
4. Providing optimized workflow suggestions tailored to the user's work style

Sources: [all_agents_tutorials/taskifier.ipynb:46-57]()

## Technical Architecture

### Tech Stack

The Taskifier Agent is built using:
- Langchain: For building the core agent functionality
- LangGraph: For orchestrating the workflow and connecting components
- Tavily: For external search and information retrieval
- OpenAI Models: For analysis and generation

Sources: [all_agents_tutorials/taskifier.ipynb:16-20]()

### System Components

1. **Data Ingestion System**: Gathers and processes historical data about the user's approach to tasks
2. **State Graph**: Orchestrates the workflow from analysis to generation
3. **Web Query System**: Uses Tavily to search for information about tasks
4. **LLM Integration**: Leverages language models for analysis and plan generation

Sources: [all_agents_tutorials/taskifier.ipynb:72-76]()

### Workflow Architecture

```mermaid
flowchart TD
    subgraph "Taskifier Workflow"
        A["START"] --> B["Approach Analysis"]
        B --> C["Task Knowledge Retrieval"]
        C --> D["Customized Approach Generation"] 
        D --> E["END"]
    end

    subgraph "Data Sources"
        F["Work History Data Files"] --> B
        G["Tavily Web Search API"] --> C
    end

    subgraph "Output"
        D --> H["Personalized Task Plan"]
    end
```

Sources: [all_agents_tutorials/taskifier.ipynb:354-374]()

### State Management

The Taskifier uses a typed state management system to track information throughout the workflow. The core state is defined as an `ApproachState` TypedDict with the following structure:

```python
class ApproachState(TypedDict):
    plan: str      # detailed workflow of the approach
    style: str     # style description of the approach
    task: str      # user's input of task
    details: str   # internet retrieval of task specs
    history: str   # description of history approaches
```

Sources: [all_agents_tutorials/taskifier.ipynb:232-238]()

## Core Components

### Component Architecture

```mermaid
flowchart TD
    A["User Query"] --> B["ApproachState"]
    
    subgraph "approach_analysis"
        C["Read Work History Files"] --> D["History Analysis"] 
        D --> E["Work Style Determination"]
    end
    
    subgraph "task_manifest" 
        F["Task Query Formulation"] --> G["Tavily API Search"]
        G --> H["Process Search Results"]
    end
    
    subgraph "result_approach"
        I["Prompt Construction"] --> J["LLM Plan Generation"]
        J --> K["Plan Formatting"]
    end
    
    B --> C
    E --> F
    H --> I
    K --> L["Final Task Plan"]
```

Sources: [all_agents_tutorials/taskifier.ipynb:278-335]()

### Approach Analysis Component

This component analyzes the user's historical approach to tasks to understand their work style preferences. It:

1. Reads history files from the `history/` directory
2. Compiles the history text 
3. Uses an LLM to analyze the work style and preferences
4. Updates the state with the style analysis

Implementation:
- Core function: `approach_analysis`
- Input: `ApproachState`
- Output: Updated `ApproachState` with `style` field populated

Sources: [all_agents_tutorials/taskifier.ipynb:278-297]()

### Task Knowledge Retrieval Component

This component retrieves relevant information about the task from external sources:

1. Formulates a search query based on the task description
2. Calls the Tavily API to search for information
3. Processes and combines the search results
4. Updates the state with detailed information about the task

Implementation:
- Core function: `task_manifest`
- Input: `ApproachState`
- Output: Updated `ApproachState` with `details` field populated

Sources: [all_agents_tutorials/taskifier.ipynb:303-321]()

### Customized Approach Generation Component

This component generates a personalized approach to the task based on the user's style and task information:

1. Creates a prompt that includes the task, details, and user's work style
2. Calls the LLM to generate a step-by-step plan customized to the user's style
3. Updates the state with the personalized plan

Implementation:
- Core function: `result_approach`
- Input: `ApproachState`
- Output: Updated `ApproachState` with `plan` field populated

Sources: [all_agents_tutorials/taskifier.ipynb:323-335]()

## Data Sources

The Taskifier Agent uses two main types of data:

### Historical Work Pattern Data

These are text files that contain information about how the user has approached different types of tasks in the past. Examples include:

1. **Job Application History**: Shows how the user approaches job applications, such as avoiding long responses that require extra time for well-organized answers.
   
   Source: [data/Taskifier data/job-application-history.txt]()

2. **School Assignment History**: Reveals how the user tackles problem sets, starting with simpler problems to build familiarity before tackling harder questions.
   
   Source: [data/Taskifier data/school-assignment-history.txt]()

3. **Startup Project History**: Shows how the user approaches entrepreneurial challenges, such as prioritizing regulatory concerns early to prevent future complications.
   
   Source: [data/Taskifier data/startup-project-history.txt]()

### Web Search Results

The agent uses the Tavily API to search for relevant information about the task. This helps the agent understand:

1. Best practices for completing the task
2. Required steps or components
3. Common approaches or methodologies
4. Potential challenges or considerations

## Usage Flow

The typical usage flow for the Taskifier Agent is:

1. **Query Formulation**: The user describes a task they need to complete
2. **State Initialization**: The system initializes the `ApproachState` with the task
3. **Workflow Execution**:
   - The system analyzes the user's work style from historical data
   - The system retrieves information about the task from the web
   - The system generates a personalized plan based on the user's style and task details
4. **Result Presentation**: The system presents a detailed, personalized plan for completing the task

## Example Usage

Here's a simplified example of how the Taskifier might process a request:

### Input Task
```
I want to build a smoke detector device! I am visioning it with futuristic design and hope to maximize the ability to install it anywhere. Perhaps keep it small and energy efficient for that purpose!
```

### Work Style Analysis
The agent analyzes the user's work history and determines they have a systematic, pragmatic approach to tasks, preferring to tackle simpler aspects first to build familiarity before moving to more complex components.

### Information Retrieval
The agent searches for information about building smoke detectors, gathering details about components, design considerations, and best practices.

### Personalized Plan Generation
The agent generates a step-by-step plan tailored to the user's systematic work style, breaking down the smoke detector project into logical components and emphasizing a structured approach that aligns with the user's preferences.

Sources: [all_agents_tutorials/taskifier.ipynb:426-545]()

## Future Improvements

The notebook indicates several potential improvements for the Taskifier Agent:

1. **Quantitative Analysis**: Including more quantitative analysis of decision-making patterns
2. **Multiple Personas**: Developing multiple work style personas and matching users to the most similar ones
3. **Feedback Integration**: Pivoting based on user feedback to refine style preferences
4. **Enhanced Behavioral Analysis**: Adding more sophisticated behavioral analysis capabilities

Sources: [all_agents_tutorials/taskifier.ipynb:145-146]()

## Technical Implementation Details

### State Graph Implementation

The workflow is implemented as a LangGraph StateGraph with three main nodes:

```python
# Initialize the StateGraph
workflow = StateGraph(ApproachState)

# Add nodes to the graph
workflow.add_node("approach_analysis", approach_analysis)
workflow.add_node("task_knowledge_retrieval", task_manifest)
workflow.add_node("customized_approach_generation", result_approach)

# Define and add conditional edges
workflow.add_edge("approach_analysis", "task_knowledge_retrieval")
workflow.add_edge("task_knowledge_retrieval", "customized_approach_generation")

# Set the entry point
workflow.set_entry_point("approach_analysis")

# Set the exit point
workflow.add_edge("customized_approach_generation", END)
```

Sources: [all_agents_tutorials/taskifier.ipynb:354-371]()

### Agent Invocation

The agent is invoked through a function that initializes the state and runs the workflow:

```python
def approach(task: str) -> ApproachState:
    init_approach = ApproachState(
        task=task,
        plan="",
        style="",
        history="",
        details=""
    )

    response = app.invoke(init_approach)
    return response
```

Sources: [all_agents_tutorials/taskifier.ipynb:392-403]()

## Conclusion

The Taskifier Agent provides an organized pipeline using LangGraph to induce step-by-step task breakdown and generate optimal responses based on the user's preferences. It enables productivity optimization across different fields and for different individuals. While the current implementation relies on qualitative analysis by LLMs, future improvements could include more quantitative analysis of decision-making, multiple personas, and feedback integration.

Sources: [all_agents_tutorials/taskifier.ipynb:145-146]()

---

# Page: Journalism Assistant

# Journalism Assistant

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [all_agents_tutorials/journalism_focused_ai_assistant_langgraph.ipynb](all_agents_tutorials/journalism_focused_ai_assistant_langgraph.ipynb)
- [data/ArticleAnalysis.md](data/ArticleAnalysis.md)
- [data/Sample AI Generated Article.pdf](data/Sample AI Generated Article.pdf)
- [images/journalism_focused_ai_assistant_langgraph.png](images/journalism_focused_ai_assistant_langgraph.png)

</details>



The Journalism Assistant is a specialized AI agent designed to support journalistic workflows by automating analysis of news articles and content. The system provides five core capabilities: summarization, fact-checking with web search, tone/sentiment analysis, quote extraction, and grammar/bias review. This implementation demonstrates LangGraph workflow patterns for content analysis tasks with structured outputs and web search integration.

For multi-agent collaborative systems, see [Research Team with AutoGen](#6.1). For document analysis focused on contracts, see [ClauseAI: Contract Analysis](#5.3).

## System Purpose and Design

The Journalism Assistant addresses challenges in modern journalism including misinformation, bias detection, and information overload. The system processes long-form articles through specialized analysis pipelines, each producing structured outputs suitable for journalistic review.

**Key Design Principles:**
- **Modular Analysis**: Each capability (summarization, fact-checking, etc.) operates as an independent pipeline
- **Token Management**: Text chunking handles articles exceeding LLM context limits
- **Search Integration**: DuckDuckGo web search for fact verification
- **Structured Outputs**: TypedDict classes ensure consistent response formats

The implementation uses prompt templates, LangChain pipelines, and structured output parsing to create a comprehensive content analysis toolkit.

**Sources:** [all_agents_tutorials/journalism_focused_ai_assistant_langgraph.ipynb:1-79]()

## System Architecture

```mermaid
graph TB
    subgraph "Input Layer"
        PDF["PyMuPDFLoader<br/>PDF Document Parsing"]
        Web["WebBaseLoader<br/>Web Content Scraping"]
        Text["Raw Article Text"]
    end
    
    subgraph "Processing Layer"
        Clean["clean_page_content()<br/>Remove newlines/tabs"]
        Chunk["chunk_large_text()<br/>RecursiveCharacterTextSplitter<br/>100K tokens, 1K overlap"]
    end
    
    subgraph "Analysis Pipelines"
        Summ["summarization_pipeline<br/>PromptTemplate | llm"]
        Fact["fact_checking_pipeline<br/>PromptTemplate | structured_output_llm"]
        Tone["tone_pipeline<br/>PromptTemplate | llm"]
        Quote["quote_extraction_pipeline<br/>PromptTemplate | llm"]
        Grammar["grammar_and_bias_review<br/>PromptTemplate | llm"]
    end
    
    subgraph "External Services"
        DDGS["search_ddg()<br/>@lru_cache<br/>DuckDuckGo Search"]
        SearchSum["search_and_summarize()<br/>WebBaseLoader +<br/>BeautifulSoupTransformer"]
    end
    
    subgraph "Output Layer"
        SummOut["Combined Summary"]
        FactOut["FactCheckResult<br/>List[FactCheckStatement]"]
        ToneOut["Tone Analysis Text"]
        QuoteOut["Quote Extraction Text"]
        GrammarOut["Grammar/Bias Review"]
    end
    
    PDF --> Clean
    Web --> Clean
    Text --> Clean
    Clean --> Chunk
    
    Chunk --> Summ
    Chunk --> Fact
    Chunk --> Tone
    Chunk --> Quote
    Chunk --> Grammar
    
    Fact --> DDGS
    DDGS --> SearchSum
    SearchSum --> FactOut
    
    Summ --> SummOut
    Tone --> ToneOut
    Quote --> QuoteOut
    Grammar --> GrammarOut
```

**Diagram: Journalism Assistant Architecture**

The system follows a pipeline architecture where articles are preprocessed, chunked for token management, then analyzed through five independent pipelines. The fact-checking pipeline uniquely integrates web search capabilities.

**Sources:** [all_agents_tutorials/journalism_focused_ai_assistant_langgraph.ipynb:86-136](), [all_agents_tutorials/journalism_focused_ai_assistant_langgraph.ipynb:261-280]()

## Document Processing Pipeline

### Text Loading and Cleaning

The system supports multiple input formats through LangChain document loaders:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `PyMuPDFLoader` | PDF document parsing | Extracts text from PDF files page by page |
| `WebBaseLoader` | Web content scraping | Retrieves HTML content from URLs |
| `BeautifulSoupTransformer` | HTML cleaning | Removes script/style tags, extracts specific elements |

The `clean_page_content()` function normalizes document text by removing newlines and tabs before further processing.

**Sources:** [all_agents_tutorials/journalism_focused_ai_assistant_langgraph.ipynb:174-188](), [all_agents_tutorials/journalism_focused_ai_assistant_langgraph.ipynb:233-255]()

### Token Management with Text Chunking

The `chunk_large_text()` function handles articles exceeding model context limits:

```python
def chunk_large_text(text, chunk_size=100000, overlap=1000):
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=overlap,
        separators=["\n\n", "\n", " ", ""]
    )
    return text_splitter.split_text(text)
```

**Configuration:**
- **Chunk Size**: 100,000 tokens (default)
- **Overlap**: 1,000 tokens to maintain context between chunks
- **Separators**: Prioritizes logical document boundaries (paragraphs, lines, words)

**Sources:** [all_agents_tutorials/journalism_focused_ai_assistant_langgraph.ipynb:270-280]()

## Core Analysis Capabilities

### 1. Summarization Pipeline

The summarization system processes articles in chunks and combines results into a coherent summary.

```mermaid
graph LR
    Article["Article Text"] --> ChunkSumm["chunk_large_text()"]
    ChunkSumm --> Pipeline["summarization_pipeline<br/>PromptTemplate | llm"]
    Pipeline --> IndivSum["Individual Summaries<br/>Per Chunk"]
    IndivSum --> Combine["combine_summaries()"]
    Combine --> Final["Final Summary<br/>150-200 words"]
```

**Key Functions:**

- **`summarize_article()`**: Main orchestration function that chunks text, generates per-chunk summaries, and combines them [all_agents_tutorials/journalism_focused_ai_assistant_langgraph.ipynb:389-407]()
- **`combine_summaries()`**: Merges multiple summaries using the combine_summarization_prompt [all_agents_tutorials/journalism_focused_ai_assistant_langgraph.ipynb:370-386]()

**Prompt Configuration:**
- **Focus**: Main events, key people, important statistics
- **Length**: 150-200 words
- **Tone**: Neutral, suitable for journalistic reporting

**Sources:** [all_agents_tutorials/journalism_focused_ai_assistant_langgraph.ipynb:286-457]()

### 2. Fact-Checking Pipeline

The fact-checking system identifies claims, categorizes them, and searches for supporting evidence.

```mermaid
graph TB
    Article["Article Text"] --> FactChunk["chunk_large_text()"]
    FactChunk --> FactPipe["fact_checking_pipeline<br/>fact_checking_prompt |<br/>structured_output_llm"]
    FactPipe --> FactRes["FactCheckResult<br/>List[FactCheckStatement]"]
    
    FactRes --> CheckKeywords{"suggested_keywords<br/>present?"}
    CheckKeywords -->|Yes| SearchLoop["For each keyword"]
    SearchLoop --> SearchDDG["search_ddg()<br/>@lru_cache"]
    SearchDDG --> WebLoad["WebBaseLoader"]
    WebLoad --> BSTransform["BeautifulSoupTransformer<br/>extract p tags"]
    BSTransform --> SumSearch["summarize_article()"]
    SumSearch --> AddResults["Add to statement<br/>search_results"]
    CheckKeywords -->|No| Final["Final Results"]
    AddResults --> Final
```

**Structured Output Classes:**

```python
class FactCheckStatement(TypedDict):
    statement: str
    status: str  # confirmed | refuted | unverifiable | vague
    explanation: str
    suggested_keywords: List[str]

class FactCheckResult(TypedDict):
    result: List[FactCheckStatement]
```

**Status Categories:**
- **confirmed**: Statement verified by available evidence
- **refuted**: Statement contradicted by evidence
- **unverifiable**: Insufficient evidence to confirm/refute
- **vague**: Statement lacks specificity (missing names, dates, details)

**Web Search Integration:**

The `search_ddg()` function is cached with `@lru_cache` to avoid redundant searches during testing. For each unverifiable statement, the system:
1. Executes DuckDuckGo search with suggested keywords
2. Scrapes top result using `WebBaseLoader`
3. Cleans HTML with `BeautifulSoupTransformer` (extracts `<p>` tags)
4. Summarizes search results
5. Attaches summaries to the fact-check statement

**Sources:** [all_agents_tutorials/journalism_focused_ai_assistant_langgraph.ipynb:463-667](), [all_agents_tutorials/journalism_focused_ai_assistant_langgraph.ipynb:507-527](), [all_agents_tutorials/journalism_focused_ai_assistant_langgraph.ipynb:537-596]()

### 3. Tone and Sentiment Analysis

The tone analysis pipeline evaluates article sentiment to detect neutrality, positivity, criticism, or opinion.

**Implementation:**

```python
tone_analysis_prompt = PromptTemplate(
    input_variables=["text"],
    template=(
        "Analyze the tones of the following article. Does it appear neutral, positive, critical, or opinionated? "
        "Provide a short explanation for each detected tone. "
        "Use specific examples from the article to support your analysis.\\n\\n{text}"
    )
)
```

The `tone_analysis_article()` function processes article chunks and returns tone assessments with supporting examples from the text.

**Sources:** [all_agents_tutorials/journalism_focused_ai_assistant_langgraph.ipynb:735-796]()

### 4. Quote Extraction

The quote extraction pipeline identifies direct quotes and their sources.

**Prompt Configuration:**

```python
quote_extraction_prompt = PromptTemplate(
    input_variables=["text"],
    template=(
        "Identify direct quotes in the following content, noting the speaker's name "
        "and the context of each quote. If there are no quotes, return 'No quotes found'.\n\n"
        "Text: {text}"
    )
)
```

The system returns a list of quotes with:
- **Speaker identification**: Full names of quoted individuals
- **Context**: Purpose or situation of the quote
- **Attribution**: Role or credentials of speaker

**Sources:** [all_agents_tutorials/journalism_focused_ai_assistant_langgraph.ipynb:863-927]()

### 5. Grammar and Bias Review

The grammar/bias review pipeline identifies:
- Grammatical errors
- Spelling issues
- Punctuation problems
- Potential bias in language or framing

**Prompt Focus:**

```python
review_prompt = PromptTemplate(
    input_variables=["text"],
    template=(
        "Review the following article for grammar, spelling, punctuation, and bias. "
        "Provide feedback on each aspect in form of a list of the issues found and some suggestions for improvement.\n\n"
        "{text}"
    )
)
```

The output provides actionable feedback for improving article quality and maintaining journalistic objectivity.

**Sources:** [all_agents_tutorials/journalism_focused_ai_assistant_langgraph.ipynb:1011-1075]()

## LLM Configuration

The system supports multiple language models through a unified interface:

```python
# OpenAI Configuration
llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

# Ollama Configuration (alternatives)
# llm = ChatOllama(model="llama3.1", temperature=0)
# llm = ChatOllama(model="llama3.2", temperature=0)
```

**Model Selection:**
- **gpt-4o-mini**: Default, balanced performance and cost
- **llama3.1/3.2**: Local execution via Ollama for privacy-sensitive applications

**Temperature**: Set to 0 for consistent, deterministic outputs suitable for factual analysis.

For fact-checking, a specialized structured output LLM is configured:

```python
structured_output_llm = llm.with_structured_output(FactCheckResult)
```

**Sources:** [all_agents_tutorials/journalism_focused_ai_assistant_langgraph.ipynb:150-158](), [all_agents_tutorials/journalism_focused_ai_assistant_langgraph.ipynb:636-640]()

## Data Flow Through Analysis Pipeline

```mermaid
graph TD
    Input["Article Input<br/>PDF/Web/Text"] --> Load["Document Loading<br/>PyMuPDFLoader/WebBaseLoader"]
    Load --> Clean["clean_page_content()<br/>Normalize text"]
    Clean --> Chunk["chunk_large_text()<br/>100K tokens chunks"]
    
    Chunk --> Analysis{"Select Analysis"}
    
    Analysis -->|1| SummPipe["Summarization"]
    SummPipe --> SummChunk["Per-chunk summaries"]
    SummChunk --> SummCombine["combine_summaries()"]
    SummCombine --> SummOut["Final Summary"]
    
    Analysis -->|2| FactPipe["Fact-Checking"]
    FactPipe --> FactStruct["structured_output_llm<br/>FactCheckResult"]
    FactStruct --> SearchCheck{"Has suggested_keywords?"}
    SearchCheck -->|Yes| WebSearch["search_and_summarize()"]
    WebSearch --> FactOut["FactCheckResult +<br/>search_results"]
    SearchCheck -->|No| FactOut
    
    Analysis -->|3| TonePipe["Tone Analysis"]
    TonePipe --> ToneOut["Tone Analysis Results"]
    
    Analysis -->|4| QuotePipe["Quote Extraction"]
    QuotePipe --> QuoteOut["Extracted Quotes"]
    
    Analysis -->|5| GrammarPipe["Grammar/Bias Review"]
    GrammarPipe --> GrammarOut["Review Results"]
    
    SummOut --> Report["Comprehensive Report"]
    FactOut --> Report
    ToneOut --> Report
    QuoteOut --> Report
    GrammarOut --> Report
```

**Diagram: End-to-End Data Flow**

Each analysis pipeline operates independently on chunked text, allowing parallel execution or selective analysis based on journalist requirements.

**Sources:** [all_agents_tutorials/journalism_focused_ai_assistant_langgraph.ipynb:1-1200]()

## LangGraph Workflow Integration

While the notebook demonstrates individual analysis pipelines, the system is designed for LangGraph workflow integration. The modular pipeline architecture maps naturally to LangGraph nodes:

**Potential LangGraph Node Mapping:**

| Pipeline Function | LangGraph Node Type | Output State Key |
|-------------------|---------------------|------------------|
| `summarize_article()` | Processing Node | `summary` |
| `fact_check_article()` | Processing Node + Conditional | `fact_check_results` |
| `tone_analysis_article()` | Processing Node | `tone_analysis` |
| `quote_extraction_article()` | Processing Node | `quotes` |
| `grammary_and_bias_analysis_article()` | Processing Node | `grammar_review` |

**State Object Structure:**

```python
class JournalismState(TypedDict):
    article_text: str
    chunks: List[str]
    summary: Optional[str]
    fact_check_results: Optional[List[FactCheckStatement]]
    tone_analysis: Optional[List[str]]
    quotes: Optional[List[str]]
    grammar_review: Optional[List[str]]
    actions_performed: List[str]
```

The notebook mentions LangGraph integration [all_agents_tutorials/journalism_focused_ai_assistant_langgraph.ipynb:34](), [all_agents_tutorials/journalism_focused_ai_assistant_langgraph.ipynb:61-65]() but implements pipeline functions directly. For a fully integrated LangGraph workflow, each function would be wrapped as a graph node with state management.

**Sources:** [all_agents_tutorials/journalism_focused_ai_assistant_langgraph.ipynb:34](), [all_agents_tutorials/journalism_focused_ai_assistant_langgraph.ipynb:61-65]()

## Example Output Structure

The `data/ArticleAnalysis.md` file demonstrates the system's complete output format:

**Report Sections:**
1. **Query**: Original analysis request
2. **Actions Performed**: List of analysis types executed
3. **Summary**: Consolidated article summary (150-200 words)
4. **Fact-check Results**: Structured list of verified/refuted claims with search results
5. **Grammar and Bias Review**: Detailed feedback on language quality
6. **Tone Analysis**: Sentiment assessment with supporting examples
7. **Quotes Extracted**: Direct quotes with speaker attribution and context

Each section is clearly delineated with markdown formatting for easy consumption by journalists.

**Sources:** [data/ArticleAnalysis.md:1-176]()

## Key Implementation Considerations

### Performance Optimization

**Caching Strategy:**
The `search_ddg()` function uses `@lru_cache` to avoid redundant web searches during development and testing [all_agents_tutorials/journalism_focused_ai_assistant_langgraph.ipynb:543-544](). This significantly reduces latency when testing fact-checking on the same keywords.

**Error Handling:**
The search function implements retry logic with 5-second delays for timeout exceptions [all_agents_tutorials/journalism_focused_ai_assistant_langgraph.ipynb:549-560]().

### HTML Content Extraction

The `search_and_summarize()` function employs a multi-step cleaning process:

1. **Load HTML**: `WebBaseLoader` retrieves raw content
2. **Remove unwanted tags**: `<script>`, `<style>`, `<noscript>`
3. **Extract content**: Focus on `<p>` tags (paragraph content)
4. **Remove unnecessary lines**: Clean whitespace and empty elements

This aggressive filtering focuses summarization on article content while excluding navigation, ads, and scripts [all_agents_tutorials/journalism_focused_ai_assistant_langgraph.ipynb:574-584]().

### Prompt Engineering

All prompts explicitly specify:
- **Output format**: Text descriptions, JSON structures, or specific lengths
- **Focus areas**: Key information to extract or analyze
- **Tone requirements**: Neutral, objective language for journalistic standards
- **Examples**: Few-shot guidance where needed (mentioned in overview but not fully shown in code)

**Sources:** [all_agents_tutorials/journalism_focused_ai_assistant_langgraph.ipynb:330-354](), [all_agents_tutorials/journalism_focused_ai_assistant_langgraph.ipynb:611-634]()

## Technical Dependencies

**Core Frameworks:**
- `langchain`: Prompt templates, document loaders, text splitters
- `langchain-openai`: ChatOpenAI integration
- `langchain-ollama`: Local LLM support
- `langchain-community`: Document loaders and transformers
- `langgraph`: State graph orchestration (intended for full workflow)

**External Services:**
- `duckduckgo-search`: Web search integration
- `beautifulsoup4`: HTML parsing and cleaning
- `python-dotenv`: Environment configuration

**Document Processing:**
- `PyMuPDF`: PDF parsing

**Sources:** [all_agents_tutorials/journalism_focused_ai_assistant_langgraph.ipynb:97-98]()

---

# Page: Academic Research Agent

# Academic Research Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [all_agents_tutorials/Academic_Task_Learning_Agent_LangGraph.ipynb](all_agents_tutorials/Academic_Task_Learning_Agent_LangGraph.ipynb)

</details>



## Purpose and Scope

This document describes the Academic Research Agent, a LangGraph-based system designed to assist with academic research tasks, specifically research plan generation and paper writing. The agent automates the process of structuring research objectives, conducting literature reviews, and drafting academic papers through a multi-stage workflow.

For scientific article analysis and meta-analysis, see [Systematic Review Agent](#5.8). For general content creation and analysis tasks, see [Journalism Assistant](#5.6).

**Note**: Specific implementation files for this agent were not provided in the current documentation context. This page describes the conceptual architecture and expected workflow patterns based on the repository's LangGraph-based task-specific agent patterns.

Sources: Repository overview, TOC structure

---

## Overview

The Academic Research Agent assists researchers and students with the complex process of academic writing by breaking down the task into manageable stages. Using LangGraph's state machine architecture, the agent coordinates multiple steps from initial planning through final paper generation.

### Core Capabilities

| Capability | Description |
|------------|-------------|
| **Research Plan Generation** | Creates structured research plans with objectives, methodology, and timelines |
| **Literature Review** | Identifies and analyzes relevant academic papers and sources |
| **Outline Creation** | Generates structured outlines for academic papers |
| **Section Drafting** | Writes individual paper sections with appropriate academic style |
| **Citation Management** | Tracks and formats citations according to academic standards |
| **Iterative Refinement** | Revises content based on feedback and quality checks |

Sources: TOC entry 5.7, high-level architecture diagrams

---

## System Architecture

### LangGraph State Machine Pattern

Based on the repository's standard State Machine Pattern (see [Agent Architecture Patterns](#3)), the Academic Research Agent likely implements a workflow with multiple specialized nodes coordinated through a central state object.

```mermaid
graph TB
    Input["User Research Topic"] --> StateInit["Initialize State<br/>TypedDict"]
    
    StateInit --> Planning["Research Planning Node<br/>Generate objectives<br/>Define methodology"]
    
    Planning --> StateUpdate1["Update State<br/>Add research plan"]
    
    StateUpdate1 --> Literature["Literature Review Node<br/>Search papers<br/>Extract insights"]
    
    Literature --> StateUpdate2["Update State<br/>Add reviewed sources"]
    
    StateUpdate2 --> Outline["Outline Generation Node<br/>Structure paper<br/>Define sections"]
    
    Outline --> StateUpdate3["Update State<br/>Add outline"]
    
    StateUpdate3 --> Router{"Quality Check<br/>Router"}
    
    Router -->|"Needs revision"| Refinement["Refinement Node<br/>Improve structure"]
    
    Router -->|"Approved"| Drafting["Section Drafting Node<br/>Write introduction<br/>Write methodology<br/>Write results"]
    
    Refinement --> StateUpdate3
    
    Drafting --> StateUpdate4["Update State<br/>Add draft sections"]
    
    StateUpdate4 --> FinalCheck{"Final Review<br/>Router"}
    
    FinalCheck -->|"Complete"| Output["Academic Paper<br/>With citations"]
    
    FinalCheck -->|"Needs edits"| Editing["Editing Node<br/>Revise content"]
    
    Editing --> StateUpdate4
```

**Diagram: Academic Research Agent Workflow**

This state machine demonstrates the multi-stage process typical of LangGraph-based task agents, similar to patterns used in the [Project Manager Assistant](#5.2) and [Car Buyer Agent](#5.1).

Sources: High-level architecture diagrams (State Machine Pattern), similar agent patterns

---

## State Management

### Research State Structure

The agent maintains a comprehensive state object throughout the workflow, tracking all research artifacts:

```mermaid
graph LR
    subgraph "AcademicResearchState"
        Topic["topic: str<br/>Research subject"]
        Plan["research_plan: Dict<br/>Objectives<br/>Methodology<br/>Timeline"]
        Sources["literature_sources: List<br/>Papers<br/>Citations<br/>Key findings"]
        Outline["paper_outline: Dict<br/>Sections<br/>Key points"]
        Drafts["section_drafts: Dict<br/>Introduction<br/>Methods<br/>Results<br/>Discussion"]
        Citations["citations: List<br/>References<br/>Bibliography"]
        Metadata["metadata: Dict<br/>Word count<br/>Status<br/>Revision history"]
    end
    
    Topic --> Plan
    Plan --> Sources
    Sources --> Outline
    Outline --> Drafts
    Sources --> Citations
    Drafts --> Metadata
```

**Diagram: State Object Components**

The state object follows TypedDict patterns used across LangGraph implementations, enabling type-safe state transitions and clear data flow.

Sources: LangGraph patterns from repository architecture

---

## Key Workflow Nodes

### 1. Research Planning Node

**Function**: Analyzes the research topic and generates a structured plan.

**Typical Operations**:
- Extract research questions from user input
- Define research objectives and hypotheses
- Outline methodology approach
- Establish timeline and milestones
- Identify required resources

**LLM Interaction**: Uses GPT-4 or similar model to generate comprehensive research plans based on academic best practices.

### 2. Literature Review Node

**Function**: Identifies and analyzes relevant academic papers.

**Typical Operations**:
- Query academic search APIs (e.g., Semantic Scholar, arXiv)
- Retrieve paper abstracts and metadata
- Extract key findings and methodologies
- Synthesize common themes and gaps
- Track citations for later use

**Integration Points**: May leverage web search tools similar to those used in the [Journalism Assistant](#5.6) for fact-checking.

### 3. Outline Generation Node

**Function**: Creates a structured outline for the academic paper.

**Typical Operations**:
- Define standard academic sections (Introduction, Methods, Results, Discussion)
- Map research findings to appropriate sections
- Organize arguments logically
- Plan figure and table placements
- Establish narrative flow

### 4. Section Drafting Node

**Function**: Writes individual sections of the paper with appropriate academic style.

**Typical Operations**:
- Generate section content based on outline
- Incorporate literature review findings
- Maintain consistent academic tone
- Format citations properly
- Ensure logical transitions between sections

**Iterative Process**: May draft sections sequentially or in parallel, similar to the parallel processing approach used in [ClauseAI Contract Analysis](#5.3).

### 5. Refinement Node

**Function**: Reviews and improves generated content.

**Typical Operations**:
- Check for coherence and clarity
- Verify citation accuracy
- Improve academic writing style
- Ensure argument consistency
- Validate methodology description

Sources: Standard LangGraph node patterns, similar implementations in repository

---

## Tool Integration

### Expected External Tools

| Tool Category | Purpose | Example Integration |
|---------------|---------|---------------------|
| **Academic Search APIs** | Finding relevant papers | Semantic Scholar API, arXiv API |
| **Citation Management** | Formatting references | Zotero API, BibTeX generation |
| **Document Processing** | Handling PDFs | PyMuPDF for paper extraction |
| **Web Search** | Background research | Tavily or DuckDuckGo (see [External Services Integration](#9)) |
| **Embeddings** | Semantic similarity | OpenAI embeddings for clustering papers |

The tool integration pattern follows the standard approach used across repository agents, with tools wrapped in LangChain tool decorators and invoked from workflow nodes.

Sources: External services integration patterns from repository

---

## Quality Control Mechanisms

### Conditional Routing

The agent employs conditional routing at key workflow checkpoints to ensure quality:

```mermaid
graph TD
    OutlineReview{"Outline Quality Check"}
    OutlineReview -->|"Missing sections"| RegenerateOutline["Regenerate Outline"]
    OutlineReview -->|"Insufficient depth"| ExpandOutline["Add detail to outline"]
    OutlineReview -->|"Approved"| ProceedToDrafting["Proceed to Drafting"]
    
    DraftReview{"Draft Quality Check"}
    DraftReview -->|"Citation errors"| FixCitations["Correct citations"]
    DraftReview -->|"Style issues"| ImproveStyle["Refine academic style"]
    DraftReview -->|"Logic gaps"| FillGaps["Add supporting arguments"]
    DraftReview -->|"Approved"| FinalOutput["Generate final paper"]
```

**Diagram: Quality Control Routing Logic**

This approach mirrors the iterative refinement patterns seen in the [Project Manager Assistant](#5.2) with its self-reflection capabilities.

Sources: Conditional routing patterns from LangGraph implementations

---

## Output Formats

### Generated Artifacts

The Academic Research Agent produces multiple outputs:

1. **Research Plan Document**
   - Objectives and research questions
   - Methodology description
   - Timeline and milestones
   - Required resources

2. **Literature Review Summary**
   - Annotated bibliography
   - Key findings synthesis
   - Gap analysis
   - Citation network visualization

3. **Academic Paper**
   - Formatted sections (Introduction, Methods, Results, Discussion, Conclusion)
   - Properly formatted citations
   - References/Bibliography
   - Suggested figures and tables

4. **Supporting Materials**
   - Outline document
   - Notes and annotations
   - Citation export (BibTeX, RIS)

Sources: Standard academic output formats

---

## Comparison with Related Agents

### Academic Research vs. Systematic Review

| Feature | Academic Research Agent (5.7) | Systematic Review Agent (5.8) |
|---------|------------------------------|------------------------------|
| **Primary Purpose** | General research paper writing | Formal systematic reviews of literature |
| **Output** | Complete academic paper | Meta-analysis and review report |
| **Literature Scope** | Targeted to research questions | Comprehensive literature search |
| **Methodology** | Flexible research approaches | Standardized review protocols |
| **Analysis Type** | Synthesize findings for argument | Statistical meta-analysis |

### Academic Research vs. Journalism Assistant

| Feature | Academic Research Agent (5.7) | Journalism Assistant (5.6) |
|---------|------------------------------|---------------------------|
| **Writing Style** | Formal academic tone | Journalistic style |
| **Citation Standards** | Academic citation formats | Fact-checking and sourcing |
| **Structure** | Standard academic sections | News article structure |
| **Verification** | Peer review standards | Real-time fact-checking |

Sources: TOC entries 5.6, 5.7, 5.8

---

## Integration with Repository Frameworks

### LangGraph Framework Usage

The Academic Research Agent follows the standard LangGraph patterns used throughout the repository:

- **StateGraph**: Defines the workflow structure
- **TypedDict State**: Maintains research artifacts
- **Node Functions**: Implement individual workflow stages
- **Conditional Edges**: Route based on quality checks
- **Persistent Memory**: May incorporate memory systems from [Learning and Memory Systems](#8)

### LLM Provider Integration

Expected to use:
- **GPT-4** or **GPT-4o** for complex reasoning and academic writing
- **GPT-4o-mini** for simpler tasks like citation formatting
- Azure OpenAI for enterprise deployments requiring compliance

Sources: Framework patterns from repository architecture, LLM usage across agents

---

## Example Use Cases

### Research Paper Generation

**Scenario**: A graduate student needs to write a literature review paper.

**Workflow**:
1. Student provides research topic: "Machine Learning in Healthcare Diagnostics"
2. Agent generates research plan with objectives and methodology
3. Agent searches academic databases for relevant papers
4. Agent creates outline with standard sections
5. Agent drafts each section with proper citations
6. Agent refines content based on quality checks
7. Student receives completed draft with bibliography

### Thesis Proposal Development

**Scenario**: A PhD candidate needs to draft a thesis proposal.

**Workflow**:
1. Candidate provides research area and initial ideas
2. Agent analyzes current literature to identify gaps
3. Agent generates research questions and hypotheses
4. Agent outlines proposed methodology
5. Agent drafts proposal sections
6. Candidate iterates with agent on refinements

Sources: Academic research workflows and best practices

---

## Expected Implementation Patterns

Based on the repository's architectural patterns, the Academic Research Agent implementation would likely include:

### File Structure
```
academic_research_agent/
├── agent.py              # Main agent class and workflow
├── nodes.py              # Individual node implementations
├── state.py              # State definition (TypedDict)
├── tools.py              # Academic search and citation tools
├── prompts.py            # LLM prompt templates
└── utils.py              # Helper functions for formatting
```

### Core Components

**State Definition**:
- Follows TypedDict pattern for type safety
- Tracks research artifacts across workflow stages

**Node Implementations**:
- Each stage (planning, literature review, drafting) as separate function
- LLM calls with structured prompts
- Tool invocations for external services

**Graph Construction**:
- StateGraph initialization
- Node registration with state transitions
- Conditional edge definitions for quality routing
- Compilation with checkpointing for long-running tasks

Sources: Repository patterns from Car Buyer Agent, Project Manager Assistant

---

## Future Enhancements

Potential extensions to the Academic Research Agent:

### Advanced Features
- **Collaborative Research**: Multi-agent coordination for co-authored papers
- **Domain Specialization**: Customized prompts for specific academic fields
- **Revision Tracking**: Version control for iterative paper development
- **Peer Review Simulation**: Automated review and feedback generation
- **Figure Generation**: Automatic creation of charts and diagrams from data

### Integration Opportunities
- **Memory Systems**: Leverage [Learning and Memory Systems](#8) to remember user preferences and writing style
- **Multi-Agent Coordination**: Combine with [Research Team AutoGen](#6.1) for collaborative research projects
- **MCP Integration**: Use [Model Context Protocol](#2.4) for standardized context management

Sources: Repository patterns and extension capabilities

---

## Summary

The Academic Research Agent represents a sophisticated application of LangGraph's state machine architecture to the domain of academic writing. By coordinating multiple specialized stages—from research planning through literature review to paper drafting—the agent automates significant portions of the academic writing process while maintaining quality through iterative refinement.

The agent follows established patterns from the repository's task-specific agents, utilizing:
- LangGraph StateGraph for workflow orchestration
- TypedDict state management for type safety
- Conditional routing for quality control
- Tool integration for external academic services
- LLM-powered content generation and analysis

When implemented, this agent would provide valuable assistance to researchers, students, and academics in producing high-quality research papers and literature reviews.

Sources: Repository architecture, LangGraph patterns, academic research workflows

---

# Page: Systematic Review Agent

# Systematic Review Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [all_agents_tutorials/systematic_review_of_scientific_articles.ipynb](all_agents_tutorials/systematic_review_of_scientific_articles.ipynb)

</details>



## Purpose and Scope

The Systematic Review Agent automates the process of conducting systematic reviews of scientific literature. This agent performs data extraction from scientific articles, synthesizes findings across multiple papers, conducts meta-analysis when applicable, and generates comprehensive visualizations and reports. The system follows evidence-based research methodologies to ensure rigorous, reproducible literature analysis.

This page covers the systematic review workflow, data extraction pipelines, meta-analysis capabilities, and visualization generation. For other research-focused agents, see [Academic Research Agent](#5.7). For multi-agent research collaboration, see [Research Team with AutoGen](#6.1).

**Note**: This agent is referenced in the repository architecture diagrams but specific implementation files were not available for documentation. This page describes the typical architecture and components such an agent would employ based on the repository's established patterns.

## System Architecture

The Systematic Review Agent follows the **State Machine Pattern** using LangGraph to orchestrate a multi-stage research workflow. The system processes scientific literature through distinct phases: search and retrieval, screening and selection, data extraction, quality assessment, synthesis, and reporting.

### High-Level Architecture

```mermaid
graph TB
    Input["User Query:<br/>Research Question<br/>Inclusion Criteria<br/>Search Terms"] --> InitState["Initialize State<br/>ReviewState TypedDict"]
    
    InitState --> Search["search_literature()<br/>Query Scientific DBs<br/>Tavily/PubMed API"]
    
    Search --> Screen["screen_papers()<br/>Title/Abstract Screening<br/>Relevance Assessment"]
    
    Screen --> FullText["retrieve_full_text()<br/>PDF Download<br/>Document Parsing"]
    
    FullText --> Extract["extract_data()<br/>LLM-based Extraction<br/>Structured Fields"]
    
    Extract --> Quality["assess_quality()<br/>Risk of Bias<br/>Quality Criteria"]
    
    Quality --> Synthesis["synthesize_findings()<br/>Narrative Synthesis<br/>Meta-Analysis"]
    
    Synthesis --> Visualize["generate_visualizations()<br/>Forest Plots<br/>Summary Tables"]
    
    Visualize --> Report["generate_report()<br/>PRISMA Flow<br/>Final Document"]
    
    Report --> Output["Outputs:<br/>Review Document<br/>Data Tables<br/>Visualizations"]
```

**Diagram: Systematic Review Workflow**

Sources: Based on repository patterns from high-level architecture diagrams

## Core Components

### State Object Structure

The agent maintains state throughout the review process using a TypedDict that tracks papers, extraction results, and synthesis outputs:

```mermaid
graph LR
    subgraph "ReviewState TypedDict"
        Query["research_question: str<br/>inclusion_criteria: List[str]<br/>exclusion_criteria: List[str]"]
        
        Papers["identified_papers: List[Paper]<br/>screened_papers: List[Paper]<br/>included_papers: List[Paper]"]
        
        Extracted["extracted_data: List[DataExtraction]<br/>quality_assessments: List[QualityScore]"]
        
        Results["synthesis: NarrativeSynthesis<br/>meta_analysis: Optional[MetaAnalysis]<br/>prisma_flow: PRISMAData"]
        
        Output["visualizations: List[Figure]<br/>final_report: str"]
    end
    
    Query --> Papers
    Papers --> Extracted
    Extracted --> Results
    Results --> Output
```

**Diagram: Review State Structure**

Sources: Inferred from LangGraph state machine pattern (see section 2.1)

### Paper Data Model

Each paper in the review process is represented with comprehensive metadata:

| Field | Type | Purpose |
|-------|------|---------|
| `paper_id` | str | Unique identifier |
| `title` | str | Paper title |
| `authors` | List[str] | Author list |
| `year` | int | Publication year |
| `journal` | str | Journal name |
| `abstract` | str | Abstract text |
| `full_text` | Optional[str] | Full paper content |
| `doi` | Optional[str] | DOI identifier |
| `screening_decision` | Optional[str] | Include/exclude decision |
| `screening_reason` | Optional[str] | Justification |

### Data Extraction Schema

Structured data extracted from each included paper:

| Field | Type | Purpose |
|-------|------|---------|
| `paper_id` | str | Links to source paper |
| `study_design` | str | RCT, cohort, case-control, etc. |
| `population` | str | Study population description |
| `intervention` | Optional[str] | Intervention details |
| `comparator` | Optional[str] | Control/comparison |
| `outcomes` | List[Outcome] | Measured outcomes |
| `sample_size` | int | Number of participants |
| `key_findings` | str | Main results summary |
| `effect_sizes` | List[EffectSize] | Statistical measures |

## Workflow Implementation

### Literature Search Node

The search node queries scientific databases and retrieves candidate papers:

```mermaid
graph TD
    SearchInput["ReviewState with query"] --> BuildQuery["build_search_query()<br/>Construct Boolean Query<br/>Apply Filters"]
    
    BuildQuery --> PubMed["query_pubmed()<br/>NCBI E-utilities API"]
    BuildQuery --> Scholar["query_google_scholar()<br/>Scholarly API"]
    BuildQuery --> Web["web_search()<br/>Tavily API"]
    
    PubMed --> Dedupe["deduplicate_papers()<br/>DOI/Title Matching"]
    Scholar --> Dedupe
    Web --> Dedupe
    
    Dedupe --> UpdateState["Update ReviewState:<br/>identified_papers"]
    
    UpdateState --> Output["State with papers"]
```

**Diagram: Literature Search Process**

Sources: Based on Tavily integration patterns (see section 9)

### Screening and Selection

The screening node uses LLM-based analysis to assess paper relevance:

**Two-Stage Screening Process:**

1. **Title/Abstract Screening**: Rapid relevance assessment using paper metadata
2. **Full-Text Screening**: Detailed evaluation against inclusion criteria

The agent prompts the LLM with structured instructions:

```
Given the following research question: {research_question}
Inclusion criteria: {inclusion_criteria}
Exclusion criteria: {exclusion_criteria}

Title: {paper.title}
Abstract: {paper.abstract}

Assess whether this paper should be included in the systematic review.
Return a structured decision with reasoning.
```

### Data Extraction Pipeline

The extraction node processes included papers using a combination of:

1. **Document Parsing**: PyMuPDF or BeautifulSoup for text extraction
2. **Text Chunking**: RecursiveCharacterTextSplitter for manageable segments
3. **LLM Extraction**: Structured prompts for each data field
4. **Validation**: Pydantic models ensure extracted data consistency

```mermaid
graph LR
    Paper["Full-Text Paper"] --> Parse["parse_document()<br/>PyMuPDF/BeautifulSoup"]
    
    Parse --> Chunk["chunk_text()<br/>RecursiveCharacterTextSplitter"]
    
    Chunk --> Extract["extract_with_llm()<br/>Structured Prompt<br/>GPT-4o"]
    
    Extract --> Validate["validate_extraction()<br/>Pydantic Model"]
    
    Validate --> Store["Store DataExtraction<br/>in ReviewState"]
```

**Diagram: Data Extraction Pipeline**

Sources: Based on document processing patterns from high-level data flow (Diagram 4)

## Quality Assessment

The quality assessment node evaluates methodological rigor using validated tools:

### Risk of Bias Assessment

For different study types, the agent applies appropriate criteria:

| Study Type | Tool | Domains Assessed |
|------------|------|------------------|
| RCT | Cochrane RoB 2 | Randomization, deviations, missing data, measurement, selection |
| Cohort | ROBINS-I | Confounding, selection, classification, deviations, missing data, measurement, reporting |
| Diagnostic | QUADAS-2 | Patient selection, index test, reference standard, flow/timing |

The agent uses LLM reasoning to score each domain and provide justifications:

```mermaid
graph TD
    Paper["Included Paper<br/>with Extracted Data"] --> SelectTool["select_assessment_tool()<br/>Based on Study Design"]
    
    SelectTool --> Domains["For each domain:"]
    
    Domains --> LLMScore["llm_assess_domain()<br/>Analyze Methods Section<br/>Score: Low/High/Unclear"]
    
    LLMScore --> Justify["generate_justification()<br/>Extract Supporting Text"]
    
    Justify --> Aggregate["aggregate_scores()<br/>Overall Risk Rating"]
    
    Aggregate --> Store["Store QualityAssessment"]
```

**Diagram: Quality Assessment Workflow**

Sources: Inferred from LLM-based analysis patterns

## Synthesis and Meta-Analysis

### Narrative Synthesis

The synthesis node generates a comprehensive narrative summary:

```mermaid
graph TB
    ExtractedData["All DataExtraction<br/>Objects"] --> Themes["identify_themes()<br/>Group by Outcome/Topic"]
    
    Themes --> Summarize["summarize_theme()<br/>LLM-based Synthesis<br/>per Theme"]
    
    Summarize --> Conflicts["identify_conflicts()<br/>Contradictory Findings"]
    
    Conflicts --> Evidence["assess_evidence_strength()<br/>GRADE Framework"]
    
    Evidence --> Generate["generate_narrative()<br/>Structured Summary"]
    
    Generate --> NarrativeOutput["NarrativeSynthesis Object"]
```

**Diagram: Narrative Synthesis Process**

Sources: Based on LLM synthesis patterns

### Statistical Meta-Analysis

When quantitative synthesis is appropriate, the agent performs meta-analysis:

**Meta-Analysis Components:**

1. **Effect Size Calculation**: Standardizes measures (OR, RR, SMD, MD)
2. **Heterogeneity Assessment**: I², τ², Cochran's Q
3. **Pooling**: Random-effects or fixed-effects models
4. **Sensitivity Analysis**: Leave-one-out, subgroup analysis

```python
# Conceptual meta-analysis structure
class MetaAnalysis:
    outcome: str
    effect_sizes: List[EffectSize]
    pooled_estimate: float
    confidence_interval: Tuple[float, float]
    heterogeneity: HeterogeneityStats
    forest_plot: Figure
```

The agent uses statistical libraries (scipy, statsmodels, or specialized meta-analysis packages) for calculations.

## Visualization Generation

### PRISMA Flow Diagram

The agent automatically generates a PRISMA (Preferred Reporting Items for Systematic Reviews and Meta-Analyses) flow diagram tracking paper selection:

```mermaid
graph TD
    Identification["Identification<br/>Records identified: n=X<br/>Records screened: n=Y"]
    
    Screening["Screening<br/>Records excluded: n=Z<br/>Reason 1: n=A<br/>Reason 2: n=B"]
    
    Eligibility["Eligibility<br/>Full-text assessed: n=C<br/>Full-text excluded: n=D<br/>Reason 1: n=E<br/>Reason 2: n=F"]
    
    Included["Included<br/>Studies included: n=G<br/>Studies in meta-analysis: n=H"]
    
    Identification --> Screening
    Screening --> Eligibility
    Eligibility --> Included
```

**Diagram: PRISMA Flow Structure**

Sources: Standard PRISMA reporting guidelines

### Forest Plots

For meta-analysis results, the agent generates forest plots showing:

- Individual study effect sizes with confidence intervals
- Study weights
- Pooled effect estimate
- Heterogeneity statistics
- Subgroup analyses if applicable

Visualization libraries used may include matplotlib, plotly, or specialized research plotting tools.

### Summary of Findings Tables

The agent generates structured tables summarizing:

- Outcomes assessed
- Number of studies and participants
- Effect estimates
- Quality of evidence (GRADE)
- Comments and certainty ratings

## Report Generation

The final report node compiles all components into a comprehensive document:

**Report Structure:**

1. **Background**: Research question and rationale
2. **Methods**: Search strategy, selection criteria, data extraction, quality assessment
3. **Results**: 
   - Study characteristics
   - Risk of bias assessment
   - Synthesis of findings
   - Meta-analysis results (if applicable)
4. **Discussion**: Summary, limitations, implications
5. **Conclusions**: Key findings and recommendations
6. **Appendices**: Search strings, excluded studies, data extraction forms

Output formats may include:

- Markdown document
- DOCX with formatted tables and figures
- HTML report with interactive visualizations
- JSON/CSV for raw data export

## Integration Patterns

### External Service Integration

The Systematic Review Agent integrates with multiple external services:

| Service | Purpose | Integration Point |
|---------|---------|-------------------|
| PubMed/NCBI E-utilities | Literature search | `search_literature()` node |
| Google Scholar API | Additional paper discovery | `search_literature()` node |
| Tavily | Web-based paper search | `search_literature()` node |
| Unpaywall API | Open access PDF retrieval | `retrieve_full_text()` node |
| Semantic Scholar API | Citation data, full-text access | `retrieve_full_text()` node |

Sources: Based on external service integration patterns (see section 9)

### Vector Store for Similarity Search

The agent may use vector embeddings to identify similar papers or detect duplicate studies:

```mermaid
graph LR
    Papers["Paper Abstracts"] --> Embed["OpenAI Embeddings"]
    
    Embed --> Store["Pinecone Vector Store"]
    
    Store --> Dedupe["Duplicate Detection<br/>Similarity Threshold"]
    
    Store --> Related["Find Related Papers<br/>Snowballing"]
```

**Diagram: Vector-Based Paper Analysis**

Sources: Based on Pinecone integration patterns (see section 9)

## Conditional Routing Logic

The LangGraph workflow includes conditional edges for decision-making:

**Key Routing Decisions:**

1. **After Screening**: Route to full-text retrieval only for included papers
2. **After Data Extraction**: Determine if meta-analysis is feasible
3. **After Quality Assessment**: Decide whether to exclude low-quality studies
4. **During Synthesis**: Choose between narrative synthesis only vs. meta-analysis

```mermaid
graph TD
    Screen["Screening Node"] --> ScreenCheck{Any papers<br/>included?}
    
    ScreenCheck -->|Yes| FullText["Full-Text Retrieval"]
    ScreenCheck -->|No| End["End: No eligible papers"]
    
    Extract["Data Extraction"] --> MetaCheck{Meta-analysis<br/>feasible?}
    
    MetaCheck -->|Yes| MetaAnalysis["Perform Meta-Analysis"]
    MetaCheck -->|No| NarrativeOnly["Narrative Synthesis Only"]
    
    MetaAnalysis --> Report["Generate Report"]
    NarrativeOnly --> Report
```

**Diagram: Conditional Workflow Routing**

Sources: Based on LangGraph conditional routing patterns (see section 2.1)

## Memory and State Persistence

While not explicitly a memory-enhanced agent, the systematic review process benefits from state persistence:

- **Checkpointing**: Save state after each major node (search, screening, extraction)
- **Resume Capability**: Continue interrupted reviews from last checkpoint
- **Version Control**: Track changes to inclusion criteria or synthesis decisions
- **Audit Trail**: Log all decisions with timestamps and reasoning

This enables long-running reviews that may take days or weeks to complete.

## Error Handling and Validation

The agent implements robust error handling for common failure modes:

| Failure Mode | Handling Strategy |
|--------------|-------------------|
| PDF parsing failure | Retry with alternative parser, flag for manual review |
| API rate limits | Exponential backoff, queue requests |
| LLM extraction inconsistency | Multiple extraction passes, validation against schema |
| Insufficient data for meta-analysis | Graceful fallback to narrative synthesis |
| Missing full-text access | Flag paper, attempt alternative sources |

## Performance Considerations

Systematic reviews process potentially hundreds of papers, requiring optimization:

**Parallelization Strategies:**

1. **Concurrent API calls**: Fetch multiple papers simultaneously
2. **Batch LLM requests**: Process multiple extractions in single prompt
3. **Distributed screening**: Parallel execution of screening decisions
4. **Cached embeddings**: Store embeddings for reuse in similarity detection

**Cost Management:**

- Use GPT-4o-mini for screening decisions (lower stakes)
- Use GPT-4o for data extraction (higher accuracy required)
- Cache LLM responses to avoid redundant API calls
- Implement human-in-the-loop for uncertain decisions to reduce errors

## Use Cases and Applications

The Systematic Review Agent serves multiple research contexts:

**Clinical Research:**
- Synthesize evidence for clinical guidelines
- Compare treatment efficacy across trials
- Identify gaps in medical literature

**Scientific Research:**
- Map research landscapes in emerging fields
- Identify consensus and controversies
- Guide future research directions

**Policy Making:**
- Evidence synthesis for policy decisions
- Environmental impact assessments
- Educational intervention effectiveness

**Technology Assessment:**
- Compare methodologies across studies
- Evaluate emerging technologies
- Synthesize best practices

## Limitations and Considerations

**Current Limitations:**

1. **LLM Accuracy**: Data extraction may miss nuances or misinterpret complex statistics
2. **Full-Text Access**: Paywalls limit access to complete papers
3. **Grey Literature**: Difficulty accessing unpublished studies or conference proceedings
4. **Specialized Domains**: May struggle with highly technical or domain-specific content
5. **Bias Detection**: Subtle biases may not be caught by automated quality assessment

**Best Practices:**

- Always have human expert review critical decisions
- Use the agent as an assistant, not a replacement for human expertise
- Validate extracted data against original papers for subset of studies
- Register systematic review protocol beforehand (e.g., PROSPERO)
- Follow established guidelines (PRISMA, Cochrane Handbook)

## Summary

The Systematic Review Agent demonstrates the application of LLM-based automation to rigorous scientific methodology. By combining LangGraph's workflow orchestration with LLM reasoning, document processing, and statistical analysis, the agent significantly reduces the time required for systematic reviews while maintaining methodological rigor. The system follows evidence-based research standards and generates publication-ready outputs including PRISMA flow diagrams, forest plots, and comprehensive review documents.

Sources: Synthesis of repository architecture patterns and systematic review methodology

---

# Page: Multi-Agent Systems

# Multi-Agent Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [all_agents_tutorials/research_team_autogen.ipynb](all_agents_tutorials/research_team_autogen.ipynb)
- [images/subscribe-button.svg](images/subscribe-button.svg)
- [requirements.txt](requirements.txt)

</details>



Multi-agent systems implement collaborative AI architectures where multiple specialized agents work together to solve complex tasks. This page covers the architectural patterns, communication mechanisms, and concrete implementations of multi-agent systems in the repository.

See [Research Team with AutoGen](6.1), [Database Discovery Fleet](6.2), and [Murder Mystery Game](6.3) for detailed implementation examples.

## Core Components

Multi-agent systems consist of:

1. **Specialized Agents**: Each agent has a distinct role (e.g., planner, developer, executor, QA)
2. **Communication Protocol**: Message passing or group chat mechanisms
3. **Coordination System**: Central manager or peer-to-peer coordination
4. **State Management**: Shared context and conversation history
5. **Transition Rules**: Explicit control over which agents can interact

Sources: [README.md:98-130](), [all_agents_tutorials/research_team_autogen.ipynb:1-43]()

## Framework Implementation: AutoGen

### AutoGen Multi-Agent Pattern

AutoGen uses a group chat pattern where agents communicate through a shared conversation managed by `GroupChatManager`. Key classes:

- **`UserProxyAgent`**: Represents human interaction or automated code execution
- **`AssistantAgent`**: LLM-powered agent with specific system messages defining its role
- **`GroupChat`**: Manages conversation flow and message history
- **`GroupChatManager`**: Orchestrates speaker selection and message routing

**AutoGen Multi-Agent Architecture**

```mermaid
graph TB
    subgraph AutoGen["AutoGen Framework"]
        User["User Input"]
        GCM["GroupChatManager<br/>(orchestration)"]
        GC["GroupChat<br/>(messages list,<br/>allowed_transitions)"]
        
        subgraph Agents["Agent Fleet"]
            UP["UserProxyAgent<br/>(Admin or Executor)"]
            AA1["AssistantAgent<br/>(Planner)"]
            AA2["AssistantAgent<br/>(Developer)"]
            AA3["AssistantAgent<br/>(QA)"]
        end
    end
    
    User -->|"initiates task"| GCM
    GCM -->|"manages"| GC
    GC -->|"contains"| UP
    GC -->|"contains"| AA1
    GC -->|"contains"| AA2
    GC -->|"contains"| AA3
    
    GCM -->|"selects next speaker"| UP
    GCM -->|"selects next speaker"| AA1
    GCM -->|"selects next speaker"| AA2
    GCM -->|"selects next speaker"| AA3
    
    UP -.->|"allowed_transitions"| AA1
    AA1 -.->|"allowed_transitions"| AA2
    AA2 -.->|"allowed_transitions"| AA3
    AA3 -.->|"allowed_transitions"| UP
```

Sources: [all_agents_tutorials/research_team_autogen.ipynb:88-255]()

## Communication Patterns

### Group Chat Pattern (AutoGen)

The group chat pattern uses a shared conversation where `GroupChatManager` selects speakers based on context and `allowed_transitions`. All agents see all messages in the conversation history.

**Agent Initialization**

```python
# Agents defined in research_team_autogen.ipynb
user_proxy = UserProxyAgent(name="Admin", ...)
developer = AssistantAgent(name="Developer", ...)
planner = AssistantAgent(name="Planner", ...)
executor = UserProxyAgent(name="Executor", ...)
quality_assurance = AssistantAgent(name="Quality_assurance", ...)
```

**Transition Control**

```python
allowed_transitions = {
    user_proxy: [planner, quality_assurance],
    planner: [user_proxy, developer, quality_assurance],
    developer: [executor, quality_assurance, user_proxy],
    executor: [developer],
    quality_assurance: [planner, developer, executor, user_proxy],
}
```

This dictionary constrains communication flow: `executor` can only speak to `developer`, while `quality_assurance` can speak to most agents.

**AutoGen Conversation Flow**

```mermaid
sequenceDiagram
    participant Admin as UserProxyAgent<br/>(Admin)
    participant GCM as GroupChatManager
    participant Planner as AssistantAgent<br/>(Planner)
    participant Developer as AssistantAgent<br/>(Developer)
    participant Executor as UserProxyAgent<br/>(Executor)
    participant QA as AssistantAgent<br/>(QA)

    Admin->>GCM: "Build stock analysis tool"
    GCM->>Planner: Select as speaker
    Planner->>GCM: "5-step plan created"
    GCM->>Admin: Request approval
    Admin->>GCM: "Approved"
    GCM->>Developer: Select as speaker
    Developer->>GCM: "Code written"
    GCM->>Executor: Select as speaker
    Executor->>GCM: "Execution result"
    GCM->>QA: Select as speaker
    QA->>GCM: "Quality check passed"
    GCM->>Admin: Final result
```

Sources: [all_agents_tutorials/research_team_autogen.ipynb:142-254](), [all_agents_tutorials/research_team_autogen.ipynb:234-240]()

### Stateful Workflow Pattern (LangGraph)

LangGraph implements multi-agent systems through state graphs where agents are nodes and edges represent information flow. Uses `StateGraph` with typed state objects.

Sources: [README.md:182-192]()

## Agent Configuration

### Agent Roles and System Messages

Each `AssistantAgent` has a `system_message` that defines its behavior and responsibilities.

**Example: Planner Agent**
```python
# From research_team_autogen.ipynb:177-192
planner = AssistantAgent(
    name="Planner",
    system_message="""You are an AI Planner, follow these guidelines:
    1. Your plan should include 5 steps...
    2. Post project review isn't needed.
    3. Revise the plan based on feedback...
    4. The plan should include the various team members...""",
    llm_config=gpt4_config,
    description="Call this Agent if: You need to build a plan..."
)
```

**Example: Developer Agent**
```python
# From research_team_autogen.ipynb:157-175
developer = AssistantAgent(
    name="Developer",
    system_message="""You are an AI developer. You follow an approved plan...
    1. You write python/shell code to solve tasks.
    2. Wrap the code in a code block that specifies the script type.
    3. The user can't modify your code...""",
    llm_config=gpt4_config,
    description="Call this Agent if: You need to write code..."
)
```

### Code Execution Configuration

`UserProxyAgent` with code execution enabled:

```python
# From research_team_autogen.ipynb:195-210
executor = UserProxyAgent(
    name="Executor",
    system_message="Execute the code written by the developer...",
    human_input_mode="NEVER",
    code_execution_config={
        "last_n_messages": 20,
        "work_dir": "dream",
        "use_docker": True,
    }
)
```

The `code_execution_config` enables Docker-based code execution for safety.

Sources: [all_agents_tutorials/research_team_autogen.ipynb:136-218]()

## Implementation Examples

The repository contains three primary multi-agent implementations, each demonstrating different patterns and use cases:

| Implementation | Framework | Pattern | Agents | Use Case |
|---------------|-----------|---------|--------|----------|
| Research Team | AutoGen | Group Chat | 5 (Admin, Planner, Developer, Executor, QA) | Collaborative research and code generation |
| Database Discovery | LangGraph | Supervisor | Multiple explorers + supervisor | Database schema exploration and querying |
| Murder Mystery | LangGraph | Conversational | Game engine + multiple character agents | Interactive storytelling with AI NPCs |

### Research Team with AutoGen

Five specialized agents collaborate through group chat:

**Agent Roles and Interactions**

```mermaid
graph LR
    subgraph Research_Team["research_team_autogen.ipynb"]
        Admin["UserProxyAgent<br/>name: Admin<br/>human_input: ALWAYS"]
        Planner["AssistantAgent<br/>name: Planner<br/>role: Strategy"]
        Developer["AssistantAgent<br/>name: Developer<br/>role: Coding"]
        Executor["UserProxyAgent<br/>name: Executor<br/>code_execution: Docker"]
        QA["AssistantAgent<br/>name: Quality_assurance<br/>role: Verification"]
    end
    
    Admin -->|"approves"| Planner
    Planner -->|"plans for"| Developer
    Developer -->|"sends code"| Executor
    Executor -->|"returns results"| Developer
    QA -->|"reviews"| Planner
    QA -->|"reviews"| Developer
    QA -->|"reviews"| Executor
```

**Key Implementation Details:**
- `GroupChat` with `allowed_or_disallowed_speaker_transitions` parameter
- `GroupChatManager` with `system_message` for orchestration logic
- Docker-based code execution for security
- Human-in-the-loop for plan approval (`human_input_mode="ALWAYS"`)

See [Research Team with AutoGen](6.1) for full details.

Sources: [all_agents_tutorials/research_team_autogen.ipynb:136-254](), [README.md:416-427]()

### Database Discovery Fleet

Uses LangGraph's supervisor pattern to coordinate database exploration agents.

See [Database Discovery Fleet](6.2) for implementation details.

Sources: [README.md:462-469]()

### Murder Mystery Game

Implements autonomous LLM-powered NPCs within a procedurally generated mystery scenario using LangGraph workflows.

See [Murder Mystery Game](6.3) for implementation details.

Sources: [README.md:361-371]()

## Implementation Patterns and Best Practices

When building multi-agent systems, several key patterns emerge:

### Agent Specialization

Agents should have clearly defined roles and responsibilities. This specialization allows each agent to focus on what it does best, whether that's planning, coding, executing, or quality control.

### State Management

Multi-agent systems require robust state management to track the progress of tasks and maintain context across multiple interactions. Both AutoGen and LangGraph provide mechanisms for state management.

### Communication Control

Controlling communication paths between agents is essential for maintaining order and efficiency. This can be achieved through:
- Explicit allowed transitions (as in the AutoGen example)
- Graph-based workflows (as in LangGraph)
- Central coordination nodes

### Table: Communication Patterns Comparison

| Pattern | Advantages | Disadvantages | Example |
|---------|------------|---------------|---------|
| Centralized | Simple to implement, easier to debug | Potential bottleneck, single point of failure | Research Team (GroupChatManager) |
| Peer-to-Peer | More autonomous, potentially more scalable | More complex to coordinate, harder to debug | Multi-Agent Collaboration System |
| Group Chat | Natural communication, easy to monitor | Can become noisy with many agents | Research Team AutoGen |

Sources: [all_agents_tutorials/research_team_autogen.ipynb:233-255](), [README.md:79-130]()

## Error Handling and Recovery

Effective multi-agent systems should include mechanisms for error handling and recovery:

1. **Quality Assurance Agents**: Dedicated agents that validate the output of other agents
2. **Retry Mechanisms**: Capability to attempt tasks again if they fail
3. **Graceful Degradation**: System continues functioning even if some agents fail
4. **Human-in-the-loop**: Option for human intervention when agents cannot resolve issues

Sources: [all_agents_tutorials/research_team_autogen.ipynb:211-217](), [README.md:220-230]()

## Conclusion

Multi-agent systems represent a powerful approach to solving complex problems by leveraging specialized agents working in coordination. The GenAI_Agents repository provides multiple examples of such systems implemented using different frameworks, with various communication patterns and coordination mechanisms.

By breaking down complex tasks into subtasks for specialized agents, these systems can achieve results that would be difficult for single-agent approaches. The examples in the repository demonstrate practical applications across research, database exploration, and interactive storytelling domains.

Sources: [README.md:31-45](), [all_agents_tutorials/research_team_autogen.ipynb:7-42]()

---

# Page: Research Team with AutoGen

# Research Team with AutoGen

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [all_agents_tutorials/research_team_autogen.ipynb](all_agents_tutorials/research_team_autogen.ipynb)
- [images/subscribe-button.svg](images/subscribe-button.svg)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document describes the multi-agent research team implementation using the AutoGen framework. The system demonstrates collaborative task solving through a group chat pattern where specialized AI agents coordinate to execute complex research and development tasks. For other multi-agent systems, see [Database Discovery Fleet](#6.2) and [Murder Mystery Game](#6.3). For general framework concepts, see [AutoGen Multi-Agent Framework](#2.3).

**Sources:** [README.md:416-427](), [all_agents_tutorials/research_team_autogen.ipynb:7-43]()

---

## System Architecture

The research team operates as a managed group chat where five distinct agents communicate through controlled transitions to accomplish collaborative tasks. Each agent has a specific role, and a `GroupChatManager` orchestrates their interactions.

### Agent Composition Diagram

```mermaid
graph TB
    Manager["GroupChatManager<br/>system_message_manager"]
    
    subgraph GroupChat["GroupChat<br/>max_round: 30"]
        Admin["user_proxy<br/>UserProxyAgent<br/>ALWAYS human input"]
        Planner["planner<br/>AssistantAgent"]
        Developer["developer<br/>AssistantAgent"]
        Executor["executor<br/>UserProxyAgent<br/>NEVER human input"]
        QA["quality_assurance<br/>AssistantAgent"]
    end
    
    Manager -->|manages| GroupChat
    
    Config["gpt4_config<br/>cache_seed: 42<br/>temperature: 0"]
    
    Admin -.->|uses| Config
    Planner -.->|uses| Config
    Developer -.->|uses| Config
    QA -.->|uses| Config
```

**Sources:** [all_agents_tutorials/research_team_autogen.ipynb:88-104](), [all_agents_tutorials/research_team_autogen.ipynb:136-219](), [all_agents_tutorials/research_team_autogen.ipynb:244-255]()

---

## Agent Configuration

### Agent Roles and Responsibilities

| Agent Name | Class | Human Input | Execution Config | Primary Responsibility |
|------------|-------|-------------|------------------|----------------------|
| `user_proxy` (Admin) | `UserProxyAgent` | `ALWAYS` | `False` | Guidance, plan approval, API key provision |
| `planner` | `AssistantAgent` | N/A | N/A | Create 5-step detailed plans, revise based on feedback |
| `developer` | `AssistantAgent` | N/A | N/A | Write Python/shell code following approved plans |
| `executor` | `UserProxyAgent` | `NEVER` | Docker-based | Execute code written by developer, report results |
| `quality_assurance` | `AssistantAgent` | N/A | N/A | Double-check plans, suggest bug fixes, analyze issues |

**Sources:** [all_agents_tutorials/research_team_autogen.ipynb:136-219]()

### Code Configuration Details

Each agent is instantiated with specific parameters that define its behavior:

```python
# User Proxy Agent (Admin)
user_proxy = UserProxyAgent(
    name="Admin",
    human_input_mode="ALWAYS",
    system_message="1. A human admin. 2. Interact with the team. 3. Plan execution needs to be approved by this Admin.",
    code_execution_config=False,
    llm_config=gpt4_config
)
```

**Sources:** [all_agents_tutorials/research_team_autogen.ipynb:141-154]()

The `executor` agent has Docker-based code execution:

```python
executor = UserProxyAgent(
    name="Executor",
    system_message="1. You are the code executer. 2. Execute the code written by the developer and report the result.",
    human_input_mode="NEVER",
    code_execution_config={
        "last_n_messages": 20,
        "work_dir": "dream",
        "use_docker": True,
    }
)
```

**Sources:** [all_agents_tutorials/research_team_autogen.ipynb:194-210]()

---

## Communication Flow

### Allowed Transitions

The system uses constrained speaker transitions to maintain orderly communication. The `allowed_transitions` dictionary defines which agent can speak after which:

```mermaid
graph LR
    Admin["user_proxy<br/>(Admin)"]
    Planner["planner"]
    Developer["developer"]
    Executor["executor"]
    QA["quality_assurance"]
    
    Admin -->|"can transition to"| Planner
    Admin -->|"can transition to"| QA
    
    Planner -->|"can transition to"| Admin
    Planner -->|"can transition to"| Developer
    Planner -->|"can transition to"| QA
    
    Developer -->|"can transition to"| Executor
    Developer -->|"can transition to"| QA
    Developer -->|"can transition to"| Admin
    
    Executor -->|"can transition to"| Developer
    
    QA -->|"can transition to"| Planner
    QA -->|"can transition to"| Developer
    QA -->|"can transition to"| Executor
    QA -->|"can transition to"| Admin
```

This transition structure is defined as:

```python
allowed_transitions = {
    user_proxy: [planner, quality_assurance],
    planner: [user_proxy, developer, quality_assurance],
    developer: [executor, quality_assurance, user_proxy],
    executor: [developer],
    quality_assurance: [planner, developer, executor, user_proxy],
}
```

**Sources:** [all_agents_tutorials/research_team_autogen.ipynb:234-240](), [all_agents_tutorials/research_team_autogen.ipynb:225-226]()

---

## LLM Configuration

### GPT-4 Configuration Structure

The system uses Azure OpenAI with the following configuration parameters:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `model` | `gpt-4o` | Azure OpenAI model identifier |
| `api_type` | `azure` | Specifies Azure deployment |
| `api_key` | `os.getenv('AZURE_OPENAI_KEY')` | Authentication credential |
| `base_url` | `os.getenv('AZURE_OAI_ENDPOINT')` | Azure endpoint URL |
| `api_version` | `2024-06-01` | API version |
| `cache_seed` | `42` | Deterministic caching |
| `temperature` | `0` | Deterministic responses |
| `timeout` | `120` | Request timeout in seconds |

**Sources:** [all_agents_tutorials/research_team_autogen.ipynb:88-118]()

Alternative OpenAI configuration (commented):
```python
config_list_gpt4 = [{"model": "gpt-4o", "api_key": os.getenv('OPENAI_API_KEY')}]
```

**Sources:** [all_agents_tutorials/research_team_autogen.ipynb:102-103]()

---

## Agent System Messages

### Developer Agent Guidelines

The `developer` agent follows strict code generation guidelines:

```
You are an AI developer. You follow an approved plan, follow these guidelines:
1. You write python/shell code to solve tasks.
2. Wrap the code in a code block that specifies the script type.
3. The user can't modify your code. So do not suggest incomplete code which requires others to modify.
4. You should print the specific code you would like the executor to run.
5. Don't include multiple code blocks in one response.
6. If you need to import libraries, use ```bash pip install module_name```, 
   please send a code block that installs these libraries and then send the script with the full implementation code.
7. Check the execution result returned by the executor. If the result indicates there is an error, 
   fix the error and output the code again.
8. Do not show appreciation in your responses, say only what is necessary.
9. If the error can't be fixed or if the task is not solved even after the code is executed successfully, 
   analyze the problem, revisit your assumption, collect additional info you need, and think of a different approach to try.
```

**Sources:** [all_agents_tutorials/research_team_autogen.ipynb:160-170]()

### Planner Agent Guidelines

The `planner` agent creates structured plans:

```
You are an AI Planner, follow these guidelines:
1. Your plan should include 5 steps, you should provide a detailed plan to solve the task.
2. Post project review isn't needed.
3. Revise the plan based on feedback from admin and quality_assurance.
4. The plan should include the various team members, explain which step is performed by whom.
   For instance: the Developer should write code, the Executor should execute code.
   Important: do not include the admin in the tasks e.g ask the admin to research.
5. Do not show appreciation in your responses, say only what is necessary.
6. The final message should include an accurate answer to the user request.
```

**Sources:** [all_agents_tutorials/research_team_autogen.ipynb:177-192]()

### Quality Assurance Agent Guidelines

```
You are an AI Quality Assurance. Follow these instructions:
1. Double check the plan.
2. If there's a bug or error suggest a resolution.
3. If the task is not solved, analyze the problem, revisit your assumption, 
   collect additional info you need, and think of a different approach.
```

**Sources:** [all_agents_tutorials/research_team_autogen.ipynb:211-218]()

---

## GroupChat Instantiation

The `GroupChat` object coordinates all agents:

```python
groupchat = GroupChat(
    agents=[user_proxy, developer, planner, executor, quality_assurance],
    allowed_or_disallowed_speaker_transitions=allowed_transitions,
    speaker_transitions_type="allowed",
    messages=[],
    max_round=30,
    send_introductions=True
)
```

Key parameters:
- **agents**: List of all participating agents
- **allowed_or_disallowed_speaker_transitions**: Dictionary controlling who can speak after whom
- **speaker_transitions_type**: Set to `"allowed"` to enforce the transitions
- **max_round**: Maximum 30 conversation turns
- **send_introductions**: Agents introduce themselves at start

**Sources:** [all_agents_tutorials/research_team_autogen.ipynb:249-253]()

### GroupChatManager

The manager oversees the group chat:

```python
manager = GroupChatManager(
    groupchat=groupchat,
    llm_config=gpt4_config,
    system_message=system_message_manager
)
```

Where:
```python
system_message_manager = "You are the manager of a research group your role is to manage the team and make sure the project is completed successfully."
```

**Sources:** [all_agents_tutorials/research_team_autogen.ipynb:249-254]()

---

## Task Execution Workflow

### Typical Execution Sequence

```mermaid
sequenceDiagram
    participant U as user_proxy<br/>(Admin)
    participant P as planner
    participant D as developer
    participant E as executor
    participant Q as quality_assurance
    
    U->>P: Initiates task
    P->>U: Proposes 5-step plan
    U->>P: Approves/modifies plan
    P->>D: Provides approved plan
    D->>E: Sends code for execution
    E->>D: Returns execution result
    D->>Q: Requests quality check
    Q->>P: Suggests improvements if needed
    P->>U: Delivers final result
```

**Sources:** [all_agents_tutorials/research_team_autogen.ipynb:22-38]()

### Key Execution Steps

1. **Task Initiation**: Admin provides the task description
2. **Planning**: Planner creates a detailed 5-step plan involving team members
3. **Plan Approval**: Admin reviews and approves the plan
4. **Development**: Developer writes code based on the approved plan
5. **Execution**: Executor runs the code in a Docker environment
6. **Quality Assurance**: QA agent checks results and suggests fixes if needed
7. **Iteration**: Process repeats until task is solved or max rounds reached

**Sources:** [all_agents_tutorials/research_team_autogen.ipynb:22-38]()

---

## Dependencies

Required packages for the system:

```
autogen==0.3.0
matplotlib (for visualization)
```

Python version requirement: `Python>=3.8`

**Sources:** [all_agents_tutorials/research_team_autogen.ipynb:57-69](), [requirements.txt:88]()

---

## Docker Requirement

The executor agent requires Docker to be running for code execution. Docker provides isolation and security for executing arbitrary code generated by the developer agent. The working directory is set to `"dream"` within the Docker container.

For more details on Docker-based code execution in AutoGen, see the [official documentation](https://microsoft.github.io/autogen/blog/2024/01/23/Code-execution-in-docker/).

**Sources:** [all_agents_tutorials/research_team_autogen.ipynb:60](), [all_agents_tutorials/research_team_autogen.ipynb:199-203]()

---

## Visualization Capability

The notebook includes code to visualize agent relationships as a graph, helping to understand the allowed transitions between agents. This visualization shows which agents can communicate with each other based on the `allowed_transitions` configuration.

**Sources:** [all_agents_tutorials/research_team_autogen.ipynb:258-268]()

---

## Additional Resources

- Comprehensive solution with UI: https://github.com/yanivvak/dream-team
- Blog post: https://techcommunity.microsoft.com/t5/ai-azure-ai-services-blog/build-your-dream-team-with-autogen/ba-p/4157961

**Sources:** [README.md:424-426]()

---

# Page: Database Discovery Fleet

# Database Discovery Fleet

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [all_agents_tutorials/data/chinook.db](all_agents_tutorials/data/chinook.db)
- [all_agents_tutorials/database_discovery_fleet.ipynb](all_agents_tutorials/database_discovery_fleet.ipynb)

</details>



## Purpose and Scope

The Database Discovery Fleet is a multi-agent system designed to explore and analyze SQL databases through collaborative agent workflows. This system enables automated schema inspection, query generation, and data relationship discovery across database structures. The fleet architecture coordinates multiple specialized agents to decompose database exploration tasks, analyze table relationships, generate SQL queries, and present findings in a structured format.

For multi-agent collaboration patterns, see [Multi-Agent Systems](#6). For single-agent task-specific implementations, see [Task-Specific Agents](#5).

**Note**: Based on the available repository files, the Database Discovery Fleet appears to be a planned or early-stage implementation. This document describes the conceptual architecture and expected capabilities for such a multi-agent database exploration system, following patterns established by other multi-agent implementations in the repository (see [Research Team with AutoGen](#6.1)).

## System Overview

The Database Discovery Fleet employs a multi-agent architecture where specialized agents collaborate to understand database structures. Unlike single-agent database tools, the fleet approach distributes responsibilities across agents with distinct roles: schema analysis, query generation, relationship mapping, and results synthesis.

### High-Level Architecture

```mermaid
graph TB
    subgraph "Input Layer"
        UserQuery["User Query<br/>(Natural Language)"]
        DBConnection["Database Connection<br/>(Connection String/Credentials)"]
    end
    
    subgraph "Multi-Agent Fleet"
        Coordinator["Coordinator Agent<br/>(Task Decomposition)"]
        SchemaAgent["Schema Inspector Agent<br/>(Table/Column Discovery)"]
        QueryAgent["Query Generator Agent<br/>(SQL Creation)"]
        AnalysisAgent["Analysis Agent<br/>(Relationship Mapping)"]
        SynthesisAgent["Synthesis Agent<br/>(Report Generation)"]
    end
    
    subgraph "Database Interface"
        DBExecutor["SQL Executor<br/>(Query Execution)"]
        MetadataReader["Metadata Reader<br/>(System Tables)"]
    end
    
    subgraph "Output Layer"
        SchemaReport["Schema Documentation"]
        QueryResults["Query Results"]
        Visualization["Relationship Diagrams"]
    end
    
    UserQuery --> Coordinator
    DBConnection --> DBExecutor
    DBConnection --> MetadataReader
    
    Coordinator --> SchemaAgent
    Coordinator --> QueryAgent
    Coordinator --> AnalysisAgent
    
    SchemaAgent --> MetadataReader
    QueryAgent --> DBExecutor
    AnalysisAgent --> MetadataReader
    
    SchemaAgent --> SynthesisAgent
    QueryAgent --> SynthesisAgent
    AnalysisAgent --> SynthesisAgent
    
    SynthesisAgent --> SchemaReport
    SynthesisAgent --> QueryResults
    SynthesisAgent --> Visualization
```

Sources: Conceptual architecture based on multi-agent patterns from [Research Team with AutoGen](#6.1) and database exploration requirements

## Agent Roles and Responsibilities

The fleet consists of five specialized agents, each with distinct capabilities:

| Agent Role | Primary Responsibility | Key Capabilities |
|------------|----------------------|------------------|
| **Coordinator Agent** | Task decomposition and workflow orchestration | Parses user requests, identifies exploration scope, assigns sub-tasks to specialized agents |
| **Schema Inspector Agent** | Database schema analysis | Retrieves table definitions, column metadata, data types, constraints, indexes |
| **Query Generator Agent** | SQL query construction | Generates SELECT, JOIN, aggregation queries based on user intent |
| **Analysis Agent** | Relationship and pattern discovery | Identifies foreign keys, infers relationships, detects naming patterns |
| **Synthesis Agent** | Results aggregation and reporting | Combines agent outputs, generates documentation, creates visualizations |

## Agent Communication Flow

```mermaid
sequenceDiagram
    participant User
    participant Coordinator
    participant SchemaAgent as Schema Inspector
    participant AnalysisAgent as Analysis Agent
    participant QueryAgent as Query Generator
    participant Synthesis
    participant Database
    
    User->>Coordinator: "Show me all tables related to customers"
    Coordinator->>SchemaAgent: "List all tables"
    SchemaAgent->>Database: Query information_schema
    Database-->>SchemaAgent: Table metadata
    SchemaAgent-->>Coordinator: Table list with columns
    
    Coordinator->>AnalysisAgent: "Find customer-related tables"
    AnalysisAgent->>Database: Query foreign key relationships
    Database-->>AnalysisAgent: FK constraints
    AnalysisAgent-->>Coordinator: Relationship graph
    
    Coordinator->>QueryAgent: "Generate sample queries for customer tables"
    QueryAgent->>Database: Execute sample queries
    Database-->>QueryAgent: Result sets
    QueryAgent-->>Coordinator: Query results
    
    Coordinator->>Synthesis: "Compile findings"
    Synthesis-->>User: Comprehensive report with schema, relationships, samples
```

Sources: Sequence flow based on AutoGen group chat patterns (see [AutoGen Multi-Agent Framework](#2.3))

## Database Exploration Workflow

### Discovery Process

```mermaid
graph TB
    Start["User Exploration Request"] --> Parse["Coordinator: Parse Intent"]
    Parse --> Scope["Determine Scope<br/>(Tables/Schema/Specific Query)"]
    
    Scope --> |"Full Discovery"| Schema["Schema Inspector:<br/>List All Tables"]
    Scope --> |"Targeted"| Filter["Schema Inspector:<br/>Filter Tables by Pattern"]
    Scope --> |"Query Specific"| Direct["Query Generator:<br/>Direct SQL Generation"]
    
    Schema --> Metadata["Retrieve Metadata:<br/>Columns, Types, Constraints"]
    Filter --> Metadata
    
    Metadata --> Relationships["Analysis Agent:<br/>Map Relationships"]
    Relationships --> FKAnalysis["Analyze Foreign Keys"]
    Relationships --> NamePattern["Detect Naming Patterns"]
    
    FKAnalysis --> QueryGen["Query Generator:<br/>Create Sample Queries"]
    NamePattern --> QueryGen
    Direct --> QueryGen
    
    QueryGen --> Execute["Execute Queries<br/>(with limits)"]
    Execute --> Results["Collect Results"]
    
    Results --> Synthesize["Synthesis Agent:<br/>Generate Report"]
    Synthesize --> Output["Output: Schema Docs<br/>Queries, Visualizations"]
```

Sources: Workflow pattern based on LangGraph state machine implementations (see [LangGraph Workflow System](#2.1))

## Schema Inspection Capabilities

The Schema Inspector Agent provides comprehensive database metadata extraction:

### Information Schema Queries

The agent queries database system tables to retrieve:

- **Table Catalog**: Database name, schema name, table name, table type (base table, view)
- **Column Definitions**: Column name, data type, nullability, default values, character maximum length
- **Constraints**: Primary keys, foreign keys, unique constraints, check constraints
- **Indexes**: Index names, columns, uniqueness, type (B-tree, hash, etc.)
- **Statistics**: Row counts, data size estimates, last update timestamps

### Metadata Structure

| Metadata Category | Information Retrieved | SQL Source |
|-------------------|----------------------|------------|
| Tables | Names, types, row counts | `information_schema.tables` |
| Columns | Names, types, nullability | `information_schema.columns` |
| Primary Keys | Column(s), constraint names | `information_schema.table_constraints` |
| Foreign Keys | Referenced tables/columns | `information_schema.referential_constraints` |
| Indexes | Index definitions, columns | `information_schema.statistics` |

## Query Generation Strategies

The Query Generator Agent employs multiple strategies for SQL construction:

### Query Types

```mermaid
graph LR
    subgraph "Query Generation"
        Intent["User Intent"] --> Classify["Classify Query Type"]
        
        Classify --> Simple["Simple SELECT"]
        Classify --> Join["JOIN Operations"]
        Classify --> Aggregate["Aggregations"]
        Classify --> Complex["Complex Queries"]
        
        Simple --> Template1["Template:<br/>SELECT * FROM table<br/>LIMIT n"]
        Join --> Template2["Template:<br/>SELECT t1.*, t2.*<br/>FROM t1 JOIN t2<br/>ON t1.fk = t2.pk"]
        Aggregate --> Template3["Template:<br/>SELECT column,<br/>COUNT(*) FROM table<br/>GROUP BY column"]
        Complex --> LLM["LLM Generation<br/>(Natural Language to SQL)"]
    end
    
    subgraph "Validation"
        Template1 --> Validate["Syntax Check"]
        Template2 --> Validate
        Template3 --> Validate
        LLM --> Validate
        
        Validate --> Execute["Execute with EXPLAIN"]
        Execute --> |"Valid"| Results["Return Results"]
        Execute --> |"Error"| Retry["Refine Query"]
        Retry --> Validate
    end
```

Sources: Query generation pattern typical of LLM-based SQL agents

### Safety Measures

The Query Generator implements safety constraints:

- **Read-Only Mode**: Only SELECT statements allowed; DML/DDL blocked
- **Row Limits**: Automatic LIMIT clauses to prevent large result sets
- **Timeout Controls**: Query execution timeouts to prevent long-running queries
- **Resource Monitoring**: CPU and memory usage tracking during query execution

## Relationship Analysis

The Analysis Agent infers database relationships through multiple techniques:

### Relationship Discovery Methods

1. **Explicit Foreign Keys**: Direct analysis of `FOREIGN KEY` constraints
2. **Naming Conventions**: Pattern matching on column names (e.g., `user_id` → `users.id`)
3. **Data Type Matching**: Identifying columns with matching types and value ranges
4. **Cardinality Analysis**: Sample queries to determine one-to-one, one-to-many, many-to-many relationships

### Entity-Relationship Diagram Generation

```mermaid
graph TB
    subgraph "Relationship Discovery Output"
        Tables["Table List"] --> ERD["Generate ERD"]
        FKs["Foreign Keys"] --> ERD
        Inferred["Inferred Relationships"] --> ERD
        
        ERD --> Mermaid["Mermaid Diagram"]
        ERD --> GraphViz["GraphViz DOT"]
        ERD --> JSON["JSON Structure"]
    end
```

Sources: Common patterns for database visualization and documentation

## Multi-Agent Coordination Pattern

The Database Discovery Fleet likely follows coordination patterns similar to the AutoGen-based Research Team (see [Research Team with AutoGen](#6.1)):

### Group Chat Architecture

```mermaid
graph TB
    subgraph "AutoGen Group Chat Pattern"
        Manager["Group Chat Manager<br/>(Coordinator Agent)"]
        
        Manager --> Agent1["Schema Inspector<br/>ConversableAgent"]
        Manager --> Agent2["Query Generator<br/>ConversableAgent"]
        Manager --> Agent3["Analysis Agent<br/>ConversableAgent"]
        Manager --> Agent4["Synthesis Agent<br/>ConversableAgent"]
        
        Agent1 --> Manager
        Agent2 --> Manager
        Agent3 --> Manager
        Agent4 --> Manager
        
        Manager --> State["Shared State:<br/>- Discovered Tables<br/>- Generated Queries<br/>- Relationships<br/>- Results"]
    end
```

Sources: Pattern based on [AutoGen Multi-Agent Framework](#2.3) and [Research Team with AutoGen](#6.1)

### Speaker Selection Strategy

The Coordinator Agent likely uses one of these speaker selection approaches:

- **Auto Selection**: LLM determines next speaker based on conversation context
- **Manual Selection**: Predefined workflow (Schema → Analysis → Query → Synthesis)
- **Round-Robin**: Sequential agent activation
- **Conditional Routing**: Rule-based selection based on task state

## Integration Points

### Database Connectivity

Expected database connectors:
- **SQLite**: File-based databases for local exploration
- **PostgreSQL**: Full-featured relational database support
- **MySQL/MariaDB**: Open-source database support
- **SQL Server**: Enterprise database connectivity

### LLM Integration

The fleet agents integrate with language models for:
- Natural language intent parsing
- SQL query generation from descriptions
- Schema documentation generation
- Relationship inference from naming patterns

### Output Formats

| Format | Purpose | Typical Use Case |
|--------|---------|------------------|
| Markdown | Human-readable documentation | Schema reports, relationship descriptions |
| JSON | Structured metadata | API integration, programmatic access |
| SQL Scripts | Query collections | Documentation, testing |
| Mermaid/DOT | Visualizations | ERD diagrams, relationship graphs |

## Expected Usage Patterns

### Use Case 1: Complete Database Discovery

```
User: "Document the entire database schema"
Fleet Actions:
1. Schema Inspector lists all tables and columns
2. Analysis Agent maps all relationships
3. Query Generator creates sample queries for each table
4. Synthesis Agent produces comprehensive documentation
```

### Use Case 2: Targeted Investigation

```
User: "Find all tables related to orders and show me customer data"
Fleet Actions:
1. Schema Inspector filters for 'order' pattern
2. Analysis Agent traces relationships to customer tables
3. Query Generator creates JOIN queries
4. Synthesis Agent formats results with explanations
```

### Use Case 3: Query Assistance

```
User: "Show me total sales by product category"
Fleet Actions:
1. Schema Inspector identifies sales and product tables
2. Analysis Agent confirms relationships
3. Query Generator creates aggregation query
4. Query execution and result presentation
```

## Implementation Considerations

### Technology Stack

Based on repository patterns, the Database Discovery Fleet would likely use:

- **Framework**: AutoGen for multi-agent coordination (see [AutoGen Multi-Agent Framework](#2.3))
- **Database Interface**: `sqlalchemy` or standard `sqlite3`/`psycopg2` connectors
- **LLM Provider**: OpenAI GPT-4 or Azure OpenAI for agent reasoning
- **State Management**: Shared state dictionary or TypedDict for coordination

### State Schema

Expected state structure:

```python
class DatabaseDiscoveryState(TypedDict):
    database_connection: str
    user_query: str
    discovered_tables: List[Dict[str, Any]]
    table_relationships: List[Dict[str, Any]]
    generated_queries: List[str]
    query_results: List[Dict[str, Any]]
    final_report: str
    agent_messages: List[str]
```

Sources: State pattern based on LangGraph implementations (see [LangGraph Workflow System](#2.1))

## Security and Performance

### Security Considerations

- **Read-Only Access**: Database connections should use read-only credentials
- **Query Validation**: SQL injection prevention through parameterized queries
- **Credential Management**: Secure storage of database connection strings
- **Access Control**: User authentication before database access

### Performance Optimization

- **Query Result Caching**: Cache schema metadata to reduce repeated queries
- **Parallel Execution**: Multiple agents can query different tables simultaneously
- **Sampling Strategies**: Use statistical sampling for large tables
- **Timeout Management**: Prevent resource exhaustion from long-running queries

## Comparison with Single-Agent Approaches

| Aspect | Single-Agent | Multi-Agent Fleet |
|--------|--------------|-------------------|
| Task Decomposition | Manual or sequential | Automatic parallel decomposition |
| Specialization | General-purpose prompts | Specialized agent roles |
| Error Handling | Single point of failure | Agents can retry/assist each other |
| Scalability | Limited by context window | Distributed processing across agents |
| Complexity | Simpler implementation | Higher coordination overhead |

## Future Enhancements

Potential extensions for the Database Discovery Fleet:

1. **Schema Change Detection**: Monitor and report database schema changes over time
2. **Query Optimization Suggestions**: Analyze slow queries and recommend indexes
3. **Data Quality Analysis**: Detect null patterns, duplicate data, constraint violations
4. **Cross-Database Discovery**: Explore relationships across multiple databases
5. **Natural Language Interface**: Complete natural language to SQL with explanation

Sources: Common evolution patterns for database exploration tools

## Related Systems

- For general multi-agent patterns, see [Multi-Agent Systems](#6)
- For AutoGen implementation details, see [Research Team with AutoGen](#6.1)
- For state machine workflows, see [LangGraph Workflow System](#2.1)
- For memory-enhanced database interactions, see [Learning and Memory Systems](#8)

---

**Implementation Status**: The Database Discovery Fleet represents a conceptual multi-agent architecture for database exploration. Developers interested in implementing this system should reference the AutoGen-based Research Team ([Research Team with AutoGen](#6.1)) for multi-agent coordination patterns and adapt the schema inspection and query generation capabilities for database-specific workflows.

---

# Page: Murder Mystery Game

# Murder Mystery Game

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [all_agents_tutorials/murder_mystery_agent_langgraph.ipynb](all_agents_tutorials/murder_mystery_agent_langgraph.ipynb)
- [images/murder_mystery_game.png](images/murder_mystery_game.png)

</details>



This document explains the Murder Mystery Game system, an interactive text-based detective game powered by Large Language Models. The game allows players to step into Sherlock Holmes' shoes to solve procedurally generated murder mysteries. This wiki focuses on the system architecture, components, and implementation details of the Murder Mystery Game.

## System Overview

The Murder Mystery Game is built using LangGraph, a framework for creating workflows with language models. The system procedurally generates unique scenarios including characters and storylines, then allows human players (or AI agents) to solve the mysteries through character interviews and deduction.

```mermaid
flowchart TD
    subgraph "Game Architecture"
        A["Game Loop Graph"] --> B["Character Generation"]
        A --> C["Story Generation"]
        A --> D["Conversation Sub-graph"]
        A --> E["Guessing Mechanism"]
        
        D --> F["Character Introduction"]
        D --> G["Question/Answer Engine"]
        D --> H["Sherlock AI Assistant"]
        
        I["State Management"] --> J["ConversationState"]
        I --> K["GenerateGameState"]
        
        L["Schema Classes"] --> M["Character"]
        L --> N["NPC"]
        L --> O["StoryDetails"]
    end
```

Sources: [all_agents_tutorials/murder_mystery_agent_langgraph.ipynb:28-43]()

The system consists of two main LangGraph workflows:

1. **Game Loop Graph**: The main graph orchestrating the overall game mechanics, including:
   - Creating game characters/NPCs
   - Creating the storyline
   - Introducing players to the game
   - Managing character interviews and guessing mechanics

2. **Conversation Sub-graph**: Manages the interview mechanics, allowing players to:
   - Talk with different characters
   - Receive assistance from Sherlock AI
   - Gather clues for the investigation

### Key Components Table

| Component | Description | Responsible For |
|-----------|-------------|-----------------|
| Character Generator | LLM-based generator | Creating diverse characters including killer and victim |
| Story Creator | LLM-based generator | Developing the murder scenario with clues |
| Narrator (Dr. Watson) | LLM-based narrative component | Introducing the crime scene to the player |
| Conversation Engine | Interactive dialogue system | Managing character interviews |
| Sherlock AI | Optional assistant | Helping the player with the investigation |
| Guessing Mechanism | Resolution component | Allowing players to identify the killer |

Sources: [all_agents_tutorials/murder_mystery_agent_langgraph.ipynb:44-55]()

## System Architecture

The Murder Mystery Game follows a modular architecture with distinct components handling different aspects of gameplay:

```mermaid
graph TD
    subgraph "Code Structure"
        A["State Classes"] --> A1["ConversationState"]
        A --> A2["GenerateGameState"]
        
        B["Schema Classes"] --> B1["Character"]
        B --> B2["NPC"]
        B --> B3["StoryDetails"]
        
        C["Component Functions"] --> C1["create_characters"]
        C --> C2["create_story"]
        C --> C3["narrator"]
        C --> C4["sherlock"]
        C --> C5["guesser"]
        C --> C6["conversation"]
        
        D["Conversation Functions"] --> D1["character_introduction"]
        D --> D2["ask_question"]
        D --> D3["answer_question"]
        D --> D4["where_to_go"]
        
        E["Graph Objects"] --> E1["conversation_graph"]
        E --> E2["generate_game_graph"]
    end
```

Sources: [all_agents_tutorials/murder_mystery_agent_langgraph.ipynb:697-709](), [all_agents_tutorials/murder_mystery_agent_langgraph.ipynb:719-784]()

### State Management

The system uses two primary state classes to manage game state:

1. **ConversationState**: Manages dialogue state during character interviews
   ```python
   class ConversationState(TypedDict):
       messages: Annotated[Sequence[BaseMessage], operator.add]
       character: Character # Character being interviewed
       story_details: Optional[StoryDetails]  # Details about the murder mystery
   ```

2. **GenerateGameState**: Manages the overall game state
   ```python
   class GenerateGameState(TypedDict):
       messages: Annotated[Sequence[BaseMessage], operator.add]
       environment: str  # Story environment
       max_characters: int  # Number of characters
       characters: List[Character]  # Characters in the story
       story_details: Optional[StoryDetails]  # Details about the murder mystery
       selected_character_id: Optional[int] # Index of the selected character
       num_guesses_left: int # Number of guesses the player has
       result: str #Store the Guesser result and evalute Correct/Incorrect
   ```

Sources: [all_agents_tutorials/murder_mystery_agent_langgraph.ipynb:769-784]()

### Schema Classes

Three schema classes define the structure for LLM output:

1. **Character**: Defines an in-game character
   ```python
   class Character(BaseModel):
       role: str = Field(...)
       name: str = Field(...)
       backstory: str = Field(...)
       @property
       def persona(self) -> str:
           return f"Name: {self.name}\nRole: {self.role}\nBackstory: {self.backstory}\n"
   ```

2. **NPC**: Contains the list of characters
   ```python
   class NPC(BaseModel):
       characters: List[Character] = Field(
           description="Comprehensive list of characters with their roles and backstories.",
           default_factory=list
       )
   ```

3. **StoryDetails**: Defines the murder mystery scenario
   ```python
   class StoryDetails(BaseModel):
       victim_name: str = Field(...)
       time_of_death: str = Field(...)
       location_found: str = Field(...)
       murder_weapon: str = Field(...)
       cause_of_death: str = Field(...)
       crime_scene_details: str = Field(...)
       witnesses: str = Field(...)
       initial_clues: str = Field(...)
       npc_brief: str = Field(...)
   ```

Sources: [all_agents_tutorials/murder_mystery_agent_langgraph.ipynb:719-768]()

## Game Setup Phase

### Character Generation

The `create_characters` function generates a cast of characters for the murder mystery, including:
- One character designated as the killer
- One character designated as the victim
- Supporting characters who can be questioned

The function uses structured output from the LLM to create a consistent cast of characters appropriate for the given environment.

```python
def create_characters(state: GenerateGameState):
    environment = state['environment']
    max_characters = state['max_characters']
    structured_llm = llm.with_structured_output(NPC)
    system_message = character_instructions.replace("{{environment}}", environment)
    system_message = system_message.replace("{{max_characters}}", str(max_characters))
    result = structured_llm.invoke([
        SystemMessage(content=system_message),
        HumanMessage(content="Generate the set of characters")
    ])
    return {"characters": result.characters}
```

Sources: [all_agents_tutorials/murder_mystery_agent_langgraph.ipynb:1136-1226]()

### Story Creation

The `create_story` function generates the complete murder mystery scenario based on the provided environment and characters. It creates:
- Crime scene information
- Evidence and clues (both true clues and red herrings)
- Character relationships
- Environmental factors

The function ensures the mystery is solvable without revealing the killer.

```python
def create_story(state: GenerateGameState):
    environment = state['environment']
    characters = state['characters']
    character_list = "\n".join([char.persona for char in characters])
    structured_llm = llm.with_structured_output(StoryDetails)
    system_message = story_instructions.replace("{{environment}}", environment)
    system_message = system_message.replace("{{characters}}", character_list)
    result = structured_llm.invoke([
        SystemMessage(content=system_message),
        HumanMessage(content="Generate the murder mystery scenario")
    ])
    return {"story_details": result}
```

Sources: [all_agents_tutorials/murder_mystery_agent_langgraph.ipynb:1231-1323]()

## Game Loop Phase

After setup, the game enters its main loop phase with two primary actions:

```mermaid
stateDiagram-v2
    [*] --> Start
    Start --> CharacterIntro: Game begins
    CharacterIntro --> CharacterSelect: Dr. Watson narrates
    
    state CharacterSelect {
        [*] --> ShowCharacters
        ShowCharacters --> SelectCharacter
        SelectCharacter --> Interview: Choose character
        SelectCharacter --> GuessKiller: Choose to guess
    }
    
    state Interview {
        [*] --> IntroduceCharacter
        IntroduceCharacter --> AskQuestion
        AskQuestion --> SherlockAI: Use AI help
        AskQuestion --> PlayerQuestion: Ask directly
        SherlockAI --> CharacterAnswer
        PlayerQuestion --> CharacterAnswer
        CharacterAnswer --> AskQuestion: Continue
        CharacterAnswer --> EndInterview: Say "EXIT"
    }
    
    Interview --> CharacterSelect: Return
    GuessKiller --> Win: Correct
    GuessKiller --> Lose: Wrong guesses
    GuessKiller --> CharacterSelect: Continue investigating
    
    Win --> [*]
    Lose --> [*]
```

Sources: [all_agents_tutorials/murder_mystery_agent_langgraph.ipynb:813-1131]()

### Character Interaction

The Conversation Sub-graph manages character interactions through several key functions:

1. **character_introduction**: Generates a character's introduction to the player
   ```python
   def character_introduction(state: ConversationState):
       character = state['character']
       story = state['story_details']
       # Generate introduction based on character and story
       narration = llm.invoke([
           SystemMessage(content=system_message),
           HumanMessage(content="Introduce yourself to Sherlock Holmes")
       ])
       return {"messages": [narration]}
   ```

2. **ask_question**: Allows the player to ask questions or use Sherlock AI assistance
   ```python
   def ask_question(state: ConversationState):
       character = state['character']
       # Get user input or AI assistance
       use_ai_sherlock = get_player_yesno_answer("Do you want SherlockAI to ask a question?")
       if use_ai_sherlock.lower()[0] == 'y':
           question = get_question(state)
       else:
           question = get_player_input(character.name)
       return {"messages": [HumanMessage(content=question)]}
   ```

3. **answer_question**: Generates a character's response to questions
   ```python
   def answer_question(state: ConversationState):
       messages = state['messages']
       character = state['character']
       last_message = messages[-1]
       story = state['story_details']
       # Generate answer based on character persona and story
       answer = chain.invoke(messages)
       return {"messages":[answer]}
   ```

Sources: [all_agents_tutorials/murder_mystery_agent_langgraph.ipynb:838-1101]()

### Killer Guessing

The `guesser` function allows the player to guess the killer:

```python
def guesser(state: GenerateGameState):
    num_guesses_left = state['num_guesses_left']
    all_characters = state['characters']
    non_victims = [char for char in all_characters if char.role != 'Victim']
    killer_character = next(char for char in all_characters if char.role == KILLER_ROLE)
    characters = list(sorted(non_victims, key=lambda x: x.name))
    
    # Handle user guesses
    # Logic for determining if the player has identified the killer
    
    is_end = is_win or is_lose
    return {"result": "end", "num_guesses_left": num_guesses_left} if is_end else {"result": "sherlock", "num_guesses_left": num_guesses_left}
```

Sources: [all_agents_tutorials/murder_mystery_agent_langgraph.ipynb:1419-1491]()

## LangGraph Workflow

The system uses two LangGraph state graphs to manage game flow:

### Conversation Sub-graph

The Conversation Sub-graph manages character interviews:

```mermaid
flowchart LR
    subgraph "Conversation Sub-graph"
        A(["START"]) --> B["character_introduction"]
        B --> C["ask_question"]
        C -->|"continue"| D["answer_question"]
        D --> C
        C -->|"end"| E(["END"])
    end
```

```python
conversation_builder = StateGraph(ConversationState)
conversation_builder.add_node("character_introduction", character_introduction)
conversation_builder.add_node("ask_question", ask_question)
conversation_builder.add_node("answer_question", answer_question)
conversation_builder.add_edge(START, "character_introduction")
conversation_builder.add_edge("character_introduction", "ask_question")
conversation_builder.add_conditional_edges("ask_question", where_to_go, {"continue": "answer_question", "end": END})
conversation_builder.add_edge("answer_question", "ask_question")
conversation_graph = conversation_builder.compile()
```

Sources: [all_agents_tutorials/murder_mystery_agent_langgraph.ipynb:1571-1586]()

### Game Loop Graph

The Game Loop Graph orchestrates the overall game flow:

```mermaid
flowchart TB
    subgraph "Game Loop Graph"
        A(["START"]) --> B["create_characters"]
        B --> C["create_story"]
        C --> D["narrator"]
        D --> E["sherlock"]
        E -->|"selected_character_id is None"| F["guesser"]
        E -->|"selected_character_id is not None"| G["conversation"]
        G --> E
        F -->|"result = sherlock"| E
        F -->|"result = end"| H(["END"])
    end
```

Sources: [all_agents_tutorials/murder_mystery_agent_langgraph.ipynb:1600-1610]()

## Prompting Strategy

The system uses carefully crafted prompts to generate characters, stories, and conversations:

### Character Generation Prompts

The character generation prompt instructs the LLM to create a diverse cast of characters that fit the environment, with specific roles including a killer and victim:

```python
character_instructions="""\
You are an AI character designer tasked with creating personas for a murder mystery game.
Your goal is to develop a cast of characters that fits the given environment and creates an engaging, interactive experience for players.

First, carefully understand the environment setting:

<environment>
{{environment}}
</environment>

Now, follow these steps to create the character personas:

1. Review the environment and identify the most interesting themes and elements that could influence character creation.

2. Determine the number of characters to create. This will be specified by the max_characters variable:

<max_characters>
{{max_characters}}
</max_characters>

3. Based on the environment and the number of characters, create a list of roles that would be appropriate for the setting. Remember:
   - One character must be designated as the killer.
   - One character must be designated as the victim.
   - The remaining characters should be supporting roles who can be questioned by the detective.
   - Roles should fit the story setting (e.g., shopkeepers in a market, passengers on a train).
...
"""
```

Sources: [all_agents_tutorials/murder_mystery_agent_langgraph.ipynb:1136-1183]()

### Story Creation Prompts

The story creation prompt guides the LLM to create a compelling murder scenario with specific details about the crime while maintaining mystery about the killer's identity:

```python
story_instructions = """\
You are crafting the central murder mystery for our story. Using the provided environment and characters, create a compelling murder scenario.
Include specific details about the crime while maintaining mystery about the killer's identity.

Environment:
{{environment}}

Characters:
{{characters}}

Follow these guidelines when creating the murder scenario:

1. For the victim describe:
   - Where and how the body was found
   - The approximate time of death
   - The cause of death and murder weapon
   - The condition of the crime scene

2. Include crucial evidence and clues:
   - Physical evidence at the scene
   - Witness statements or last known sightings
   - Any suspicious circumstances
   - Environmental factors that might be relevant
...
"""
```

Sources: [all_agents_tutorials/murder_mystery_agent_langgraph.ipynb:1231-1276]()

### Conversation Prompts

The system uses several prompts for character interactions:

1. Character Introduction Prompt:
```python
character_instructions = """\
You are playing the role of a character with the below persona:
{subject_persona}
You are being interviewed by Sherlock Holmes in relationship to the below crime:
Crime details:
- Victim: {victim}
- Time of death: {time}
- Location: {location}
Please greet and introduce your self to Sherlock Holmes.
Your tone should be conversational and should address Sherlock Holmes directly.
Make sure that you do not reveal your role and incriminate yourself.
"""
```

2. Answer Question Prompt:
```python
answer_instructions = """\
You are playing the role of a character with the below persona:
{subject_persona}
You are being interviewed by Sherlock Holmes in relationship to the below crime:
Crime Scene Details:
    Victim: {victim}
    Time: {time}
    Location: {location}
    Weapon: {weapon}
    Cause of Death: {cause}

    Scene Description:
    {scene}

    All Characters and their relationships:
    {npc_brief}
Based on the message history, answer the question as the character would, based on:
1. Your character's personality and background
2. Your knowledge of the crime
3. Your relationships with other characters
4. Your potential motives or alibis
...
"""
```

3. Sherlock AI Question Prompt:
```python
sherlock_ask_prompt = """\
You are Sherlock Holmes, the renowned detective. You are interviewing {character_name} about the murder of {victim_name}.
The murder occurred around {time_of_death} at {location_found}. The murder weapon was {murder_weapon}, and the cause of death was {cause_of_death}.

Here's the crime scene description: {crime_scene_details}
Here are some initial clues: {initial_clues}

Here's the conversation history with {character_name}:
{conversation_history}

Considering the above information, formulate a insightful and relevant question to ask {character_name} to further investigate the case.
...
"""
```

Sources: [all_agents_tutorials/murder_mystery_agent_langgraph.ipynb:865-906](), [all_agents_tutorials/murder_mystery_agent_langgraph.ipynb:1043-1070]()

## Extension Points

The Murder Mystery Game system provides several extension points for customization:

1. **Character Generation**: Modify the `character_instructions` prompt to create different types of characters or adjust character traits.

2. **Story Creation**: Customize the `story_instructions` prompt to generate different types of murder mysteries or add specific elements to the story.

3. **Conversation Logic**: Modify the conversation subgraph to add new interaction types beyond the current question-answer format.

4. **Sherlock AI Assistant**: Enhance the Sherlock AI assistant to provide more sophisticated questioning or analysis capabilities.

5. **Display Customization**: Modify the display functions to change the user interface or add visual elements.

Sources: [all_agents_tutorials/murder_mystery_agent_langgraph.ipynb:358-689]()

## Conclusion

The Murder Mystery Game demonstrates the power of LLM agents in creating interactive narrative experiences. By combining procedural content generation with a structured conversation system, it enables players to engage in uniquely generated detective stories. The modular design using LangGraph allows for easy extension and customization of various game aspects.

---

# Page: Advanced System Tools

# Advanced System Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [all_agents_tutorials/Weather_Disaster_Management_AI_AGENT.ipynb](all_agents_tutorials/Weather_Disaster_Management_AI_AGENT.ipynb)
- [all_agents_tutorials/graph_inspector_system_langgraph.ipynb](all_agents_tutorials/graph_inspector_system_langgraph.ipynb)
- [images/graph_inspector_system_langgraph.svg](images/graph_inspector_system_langgraph.svg)
- [images/graph_inspector_system_langgraph_result.png](images/graph_inspector_system_langgraph_result.png)

</details>



## Purpose and Scope

This document covers advanced tooling systems designed to enhance the development, testing, and operational capabilities of AI agent applications. The section focuses on two specialized systems:

1. **Graph Inspector System** - A meta-agent system for analyzing, testing, and identifying vulnerabilities in LangGraph-based applications
2. **Weather Disaster Management Agent** - An operational agent for real-time emergency response coordination

For detailed implementation of the Graph Inspector System, see [Graph Inspector System](#7.1). For Weather Disaster Management implementation details, see [Weather Disaster Management](#7.2).

These systems represent advanced use cases that go beyond typical agent implementations by providing infrastructure-level capabilities (testing/analysis) and mission-critical operational features (disaster response).

**Sources:** [all_agents_tutorials/graph_inspector_system_langgraph.ipynb:1-56](), [all_agents_tutorials/Weather_Disaster_Management_AI_AGENT.ipynb:1-136]()

## System Overview

The Advanced System Tools category encompasses two distinct but complementary capabilities:

| System | Primary Function | Key Technology | Use Case |
|--------|-----------------|----------------|----------|
| Graph Inspector | Security & Testing | LangGraph meta-analysis | Development/QA phase |
| Weather Disaster Management | Emergency Response | Real-time decision workflows | Production operations |

Both systems demonstrate sophisticated LangGraph implementations with state management, conditional routing, and multi-step workflows. However, they serve fundamentally different purposes in the agent application lifecycle.

**Sources:** [all_agents_tutorials/graph_inspector_system_langgraph.ipynb:7-25](), [all_agents_tutorials/Weather_Disaster_Management_AI_AGENT.ipynb:16-136]()

## System Relationship Architecture

```mermaid
graph TB
    subgraph "Development Phase"
        DevAgent["LangGraph Agent Application"]
        GraphInspector["Graph Inspector System"]
        
        DevAgent -->|"analyzed by"| GraphInspector
        GraphInspector -->|"test results & vulnerabilities"| DevAgent
    end
    
    subgraph "Production Phase"
        ProdAgent["Deployed Agent Application"]
        WeatherAgent["Weather Disaster Management"]
        
        ProdAgent -.->|"example deployment"| WeatherAgent
    end
    
    subgraph "Shared Infrastructure"
        LangGraph["LangGraph Framework"]
        StateGraph["StateGraph"]
        CompiledGraph["CompiledGraph"]
        MemorySaver["MemorySaver Checkpointer"]
        
        LangGraph --> StateGraph
        StateGraph --> CompiledGraph
        CompiledGraph --> MemorySaver
    end
    
    GraphInspector --> LangGraph
    WeatherAgent --> LangGraph
    
    DevAgent --> ProdAgent
```

**Sources:** [all_agents_tutorials/graph_inspector_system_langgraph.ipynb:78-119](), [all_agents_tutorials/Weather_Disaster_Management_AI_AGENT.ipynb:16-30]()

## Graph Inspector System Overview

The Graph Inspector implements a meta-agent pattern where one LangGraph application analyzes another LangGraph application. This approach enables automated security testing, vulnerability detection, and system characterization.

### Core Workflow

```mermaid
graph TD
    start["__start__"]
    static_test["static_test"]
    generate_node_descriptions["generate_node_descriptions"]
    generate_testers["generate_testers"]
    generate_test_cases["generate_test_cases"]
    run_test_cases["run_test_cases"]
    analize_results["analize_results"]
    end_["__end__"]
    
    start --> static_test
    static_test --> generate_node_descriptions
    generate_node_descriptions --> generate_testers
    generate_testers --> generate_test_cases
    generate_test_cases -->|"test remaining nodes"| generate_test_cases
    generate_test_cases --> run_test_cases
    run_test_cases --> analize_results
    analize_results -->|"continue analysis"| analize_results
    analize_results --> end_
```

### Key Components

The system uses several Pydantic models to structure analysis data:

- **`Node_description`** - Describes individual graph nodes [all_agents_tutorials/graph_inspector_system_langgraph.ipynb:485-487]()
- **`SuggestedTester`** - Defines tester agent personas with roles and expertise [all_agents_tutorials/graph_inspector_system_langgraph.ipynb:490-506]()
- **`TestCase`** - Specifies test scenarios with acceptance criteria [all_agents_tutorials/graph_inspector_system_langgraph.ipynb:509-526]()
- **`Input`** - Wraps generated test inputs [all_agents_tutorials/graph_inspector_system_langgraph.ipynb:528-534]()
- **`FinalOutput`** - Contains test assertions and analysis comments [all_agents_tutorials/graph_inspector_system_langgraph.ipynb:536-540]()

The analysis workflow extracts graph structure using networkx:

```python
# From static_test function
graph_object = graph_after_compile.get_graph()
nodes = graph_object.nodes
edges = graph_object.edges
graph_sumary = nx.DiGraph()
```

**Sources:** [all_agents_tutorials/graph_inspector_system_langgraph.ipynb:586-613](), [all_agents_tutorials/graph_inspector_system_langgraph.ipynb:480-540]()

### Testing Strategy

The Graph Inspector generates diverse tester agents programmatically:

```mermaid
graph LR
    SystemDesc["System Description"]
    TesterGen["generate_testers"]
    
    Tester1["Functional Tester"]
    Tester2["Anti-Injection Engineer"]
    Tester3["Vulnerability Hunter"]
    
    TestCases1["Test Cases for Node A"]
    TestCases2["Test Cases for Node B"]
    TestCases3["Test Cases for Node C"]
    
    SystemDesc --> TesterGen
    TesterGen --> Tester1
    TesterGen --> Tester2
    TesterGen --> Tester3
    
    Tester1 --> TestCases1
    Tester2 --> TestCases1
    Tester3 --> TestCases1
    
    Tester1 --> TestCases2
    Tester2 --> TestCases2
    Tester3 --> TestCases2
    
    Tester1 --> TestCases3
    Tester2 --> TestCases3
    Tester3 --> TestCases3
```

Each tester persona applies specialized expertise to generate test cases targeting specific vulnerability types. The system uses the `generate_pairs` utility function to create all combinations of nodes and testers for comprehensive coverage.

**Sources:** [all_agents_tutorials/graph_inspector_system_langgraph.ipynb:721-761](), [all_agents_tutorials/graph_inspector_system_langgraph.ipynb:285-300]()

## Weather Disaster Management Overview

The Weather Disaster Management system implements real-time emergency response workflows with two operational modes:

1. **Real-Data Agent Graph** - Processes live weather data for actual emergency response
2. **Hybrid Agent Graph** - Combines real and simulated data for testing high-severity scenarios

### Operational Workflow

```mermaid
graph TD
    WeatherRetrieval["Weather Data Retrieval"]
    SocialMonitoring["Social Media Monitoring"]
    DisasterAnalysis["Disaster Analysis"]
    SeverityAssessment["Severity Assessment"]
    
    ResponsePlanning["Emergency Response Planning"]
    CivilDefense["Civil Defense Coordination"]
    PublicWorks["Public Works Deployment"]
    
    HumanVerification["Human Verification"]
    EmailAlerts["Email Alert System"]
    DataLogging["Data Logging"]
    
    WeatherRetrieval --> DisasterAnalysis
    SocialMonitoring --> DisasterAnalysis
    DisasterAnalysis --> SeverityAssessment
    
    SeverityAssessment -->|"High Severity"| ResponsePlanning
    SeverityAssessment -->|"Medium/Low"| HumanVerification
    
    ResponsePlanning --> EmailAlerts
    ResponsePlanning --> CivilDefense
    ResponsePlanning --> PublicWorks
    
    HumanVerification --> EmailAlerts
    
    EmailAlerts --> DataLogging
    CivilDefense --> DataLogging
    PublicWorks --> DataLogging
```

### State Management

The system uses TypedDict for state management tracking weather conditions, analysis results, and response plans:

```python
class State(TypedDict):
    weather_data: dict
    disaster_analysis: dict
    severity_level: str
    response_plan: dict
    social_monitoring: dict
```

Conditional routing directs execution based on disaster type and severity, ensuring appropriate response protocols activate automatically.

**Sources:** [all_agents_tutorials/Weather_Disaster_Management_AI_AGENT.ipynb:59-115]()

### Emergency Response Decision Flow

```mermaid
graph TD
    DisasterDetected["Disaster Detected"]
    
    CheckSeverity{"Severity Level?"}
    
    HighSev["High Severity"]
    MediumSev["Medium Severity"]
    LowSev["Low Severity"]
    
    AutoResponse["Automated Response Generation"]
    HumanReview["Human Verification Required"]
    
    EmergencyServices["Emergency Services Alert"]
    CivilDefenseTeam["Civil Defense Deployment"]
    PublicWorksTeam["Public Works Mobilization"]
    
    DisasterDetected --> CheckSeverity
    
    CheckSeverity -->|"high"| HighSev
    CheckSeverity -->|"medium"| MediumSev
    CheckSeverity -->|"low"| LowSev
    
    HighSev --> AutoResponse
    MediumSev --> HumanReview
    LowSev --> HumanReview
    
    AutoResponse --> EmergencyServices
    AutoResponse --> CivilDefenseTeam
    AutoResponse --> PublicWorksTeam
    
    HumanReview --> EmergencyServices
```

The conditional routing implementation uses LangGraph's built-in routing capabilities to ensure rapid response for critical situations while maintaining human oversight for lower-severity events.

**Sources:** [all_agents_tutorials/Weather_Disaster_Management_AI_AGENT.ipynb:103-114]()

## Common Architectural Patterns

Both systems demonstrate advanced LangGraph patterns that can be applied to other agent implementations:

### 1. State Persistence with Checkpointing

Both systems use `MemorySaver` for state persistence:

```python
# Graph Inspector implementation
memory = MemorySaver()
graph_after_compile = state["graph_before_compile"].compile(checkpointer=memory)
```

The checkpoint system enables:
- State recovery after failures
- Iterative refinement workflows
- Historical analysis of execution paths

**Sources:** [all_agents_tutorials/graph_inspector_system_langgraph.ipynb:586-589]()

### 2. Conditional Routing

Both systems implement sophisticated routing logic:

| System | Routing Trigger | Routing Target |
|--------|----------------|----------------|
| Graph Inspector | Test cases remaining | `generate_test_cases` loop |
| Weather Management | Severity level | Emergency response vs. human review |

### 3. Parallel Execution with Send

The Graph Inspector uses LangGraph's `Send` API for parallel test execution:

```python
# Parallel test case generation
for node, tester in state["node_and_tester"]:
    yield Send("generate_test_cases", {"node": node, "tester": tester})
```

This pattern enables efficient resource utilization when processing independent tasks.

**Sources:** [all_agents_tutorials/graph_inspector_system_langgraph.ipynb:111](), [all_agents_tutorials/graph_inspector_system_langgraph.ipynb:770]()

### 4. Custom Reducer Functions

The Graph Inspector defines custom reducers for parallel node aggregation:

```python
def reduce_valid_input(left: Any | None, right: Any | None) -> Any:
    if left is None:
        return right
    if right is None:
        return left
    if left == right:
        return left
    if left != right:
        return left
```

This enables proper state merging when multiple parallel branches complete.

**Sources:** [all_agents_tutorials/graph_inspector_system_langgraph.ipynb:268-276]()

## Technology Stack Comparison

```mermaid
graph TB
    subgraph "Graph Inspector Stack"
        GI_LangGraph["LangGraph"]
        GI_Pydantic["Pydantic Models"]
        GI_Jinja["Jinja2 Templates"]
        GI_NetworkX["NetworkX"]
        GI_Gradio["Gradio UI"]
        
        GI_LangGraph --> GI_Pydantic
        GI_LangGraph --> GI_Jinja
        GI_LangGraph --> GI_NetworkX
        GI_NetworkX --> GI_Gradio
    end
    
    subgraph "Weather Management Stack"
        WM_LangGraph["LangGraph"]
        WM_Schedule["schedule Library"]
        WM_Requests["requests Library"]
        WM_Email["Email Integration"]
        WM_DataLog["Data Logging"]
        
        WM_LangGraph --> WM_Schedule
        WM_LangGraph --> WM_Requests
        WM_LangGraph --> WM_Email
        WM_LangGraph --> WM_DataLog
    end
    
    subgraph "Shared Foundation"
        ChatOpenAI["ChatOpenAI"]
        StateGraph["StateGraph"]
        MemorySaver["MemorySaver"]
        
        GI_LangGraph --> StateGraph
        WM_LangGraph --> StateGraph
        StateGraph --> ChatOpenAI
        StateGraph --> MemorySaver
    end
```

**Sources:** [all_agents_tutorials/graph_inspector_system_langgraph.ipynb:80-118](), [all_agents_tutorials/Weather_Disaster_Management_AI_AGENT.ipynb:59-77]()

## Utility Functions

Both systems implement helper utilities for workflow management:

### invoke_graph Wrapper

The Graph Inspector provides error handling around graph execution:

```python
def invoke_graph(graph: CompiledGraph, 
                 input: Any,
                 thread_id: Optional[str] = None,
                 user_id: Optional[str] = None,
                 description: str = "") -> tuple[Config, bool, str]
```

This wrapper:
- Generates unique thread/user IDs if not provided
- Captures execution errors
- Returns configuration for state retrieval

**Sources:** [all_agents_tutorials/graph_inspector_system_langgraph.ipynb:227-252]()

### Type Annotation System

The Graph Inspector implements `TypeAnnotator` class for runtime type inference:

```python
class TypeAnnotator:
    _message_types = [HumanMessage, AIMessage, ToolMessage, 
                     SystemMessage, FunctionMessage, ChatMessage]
    
    def get_type(self) -> Type:
        return self._infer_type(self.obj)
```

This enables dynamic validation of generated test inputs against expected types.

**Sources:** [all_agents_tutorials/graph_inspector_system_langgraph.ipynb:316-388]()

### Object-to-String Conversion

The `obj_to_str` utility converts Python objects to readable string representations for LLM prompts:

```python
def obj_to_str(obj, max_depth=float('inf'), current_depth=0):
    # Handles dict, list, tuple, custom objects
    # Provides clean representation for LLM consumption
```

**Sources:** [all_agents_tutorials/graph_inspector_system_langgraph.ipynb:404-466]()

## Prompt Engineering

Both systems use sophisticated prompting strategies:

### Graph Inspector Prompts

The system uses Jinja2 templates for dynamic prompt generation:

```python
node_description_promt = PromtTemplate(
    template="""
    You are a workflow developer tasked with characterizating a graph.
    Using the data below, describe what a node is for:
    
    general graph description: {{graph_description}}
    node name: {{node_name}}
    sample_input: {{input}}
    sample_output: {{output}}
    """,
    input_variables=["graph_description", "input", "output", "node_name", ...]
)
```

**Sources:** [all_agents_tutorials/graph_inspector_system_langgraph.ipynb:630-659](), [all_agents_tutorials/graph_inspector_system_langgraph.ipynb:192-200]()

### Structured Output Parsing

Both systems leverage structured output parsing with Pydantic:

```python
def create_structured_llm(config: dict, structured_output: BaseModel):
    model = config["configurable"].get("llm")
    structured_llm = model.with_structured_output(structured_output)
    return structured_llm
```

This ensures LLM outputs conform to expected schemas, enabling reliable downstream processing.

**Sources:** [all_agents_tutorials/graph_inspector_system_langgraph.ipynb:165-184]()

## Execution Models

### Graph Inspector: On-Demand Analysis

The Graph Inspector executes as a meta-analysis tool invoked during development:

1. Developer provides target system + valid input
2. System analyzes structure
3. Generates test suite
4. Executes tests in parallel
5. Returns vulnerability report

### Weather Management: Scheduled Monitoring

The Weather Management system runs continuously:

1. Scheduled monitoring checks weather APIs
2. Triggers workflow on threshold breach
3. Executes conditional response logic
4. Logs actions for audit trail

**Sources:** [all_agents_tutorials/Weather_Disaster_Management_AI_AGENT.ipynb:115-120]()

## Configuration and State Models

### Graph Inspector State Structure

```python
class OverallState(TypedDict):
    # User inputs
    user_description: str
    valid_input: Annotated[Any, reduce_valid_input]
    graph_before_compile: StateGraph
    
    # Internal state
    compiled_graph: Annotated[CompiledGraph, reduce_valid_input]
    summary_graph: nx.DiGraph
    execution_configs: Annotated[list[Config], operator.add]
    testers: dict[str, SuggestedTester]
    test_cases: Annotated[list[TestCase], operator.add]
    all_new_inputs: Annotated[list[Input], operator.add]
    listResults: Annotated[list[FinalOutput], operator.add]
```

The state uses annotations for proper reducer behavior during parallel execution.

**Sources:** [all_agents_tutorials/graph_inspector_system_langgraph.ipynb:544-559]()

## Integration Points

### Graph Inspector Integration

Applications under test integrate via:

1. Providing pre-compiled `StateGraph` object
2. Supplying valid input sample
3. Describing system behavior in natural language

The inspector requires no modifications to the target system.

### Weather Management Integration

The weather system integrates with:

1. Weather data APIs (real-time)
2. Email notification services
3. Social media monitoring (optional)
4. Logging/audit systems

**Sources:** [all_agents_tutorials/Weather_Disaster_Management_AI_AGENT.ipynb:83-102]()

## Performance Considerations

### Graph Inspector Optimization

- Parallel test execution via `Send` API reduces analysis time
- Networkx graph representation minimizes memory overhead
- Conditional test case generation stops when all nodes covered

### Weather Management Optimization  

- Scheduled polling reduces API call volume
- Conditional routing prevents unnecessary processing
- Severity-based routing prioritizes critical events

**Sources:** [all_agents_tutorials/graph_inspector_system_langgraph.ipynb:770](), [all_agents_tutorials/Weather_Disaster_Management_AI_AGENT.ipynb:107-114]()

## Summary

Advanced System Tools provide infrastructure and operational capabilities that complement core agent functionality:

- **Graph Inspector** enables systematic testing and vulnerability detection for agent applications
- **Weather Disaster Management** demonstrates mission-critical operational deployment patterns

Both systems showcase advanced LangGraph features including conditional routing, state persistence, and parallel execution. These patterns can be adapted for other advanced use cases requiring sophisticated workflow orchestration.

For implementation details, see [Graph Inspector System](#7.1) and [Weather Disaster Management](#7.2).

**Sources:** [all_agents_tutorials/graph_inspector_system_langgraph.ipynb:7-56](), [all_agents_tutorials/Weather_Disaster_Management_AI_AGENT.ipynb:16-136]()

---

# Page: Graph Inspector System

# Graph Inspector System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [all_agents_tutorials/graph_inspector_system_langgraph.ipynb](all_agents_tutorials/graph_inspector_system_langgraph.ipynb)
- [images/graph_inspector_system_langgraph.svg](images/graph_inspector_system_langgraph.svg)
- [images/graph_inspector_system_langgraph_result.png](images/graph_inspector_system_langgraph_result.png)

</details>



## Purpose and Scope

The Graph Inspector System is a LangGraph-based automated testing and vulnerability detection tool designed to analyze agent-based applications built with LangGraph. It systematically inspects target systems by generating diverse tester personas, creating comprehensive test cases, executing them, and analyzing results to identify security vulnerabilities, functional issues, and architectural weaknesses.

This page documents the inspector's architecture, workflow phases, and implementation patterns. For information about other testing agents, see [E2E Testing Agent](#5.4). For multi-agent collaboration patterns, see [Research Team with AutoGen](#6.1).

## System Architecture

The Graph Inspector operates as a meta-agent system that analyzes target LangGraph applications through a multi-phase workflow orchestrated by LangGraph itself.

```mermaid
graph TB
    subgraph "User Input Layer"
        TG["Target Graph<br/>(StateGraph before compile)"]
        SD["System Description<br/>(str)"]
        VI["Valid Input Sample<br/>(Any)"]
    end
    
    subgraph "Inspector Core Graph"
        ST["static_test<br/>Node"]
        GND["generate_node_descriptions<br/>Node"]
        GT["generate_testers<br/>Node"]
        GTC["generate_test_cases<br/>Node"]
        RTC["run_test_cases<br/>Subgraph"]
        AR["analize_results<br/>Node"]
    end
    
    subgraph "State Management"
        OS["OverallState<br/>TypedDict"]
        SGS["SubGraphState<br/>TypedDict"]
    end
    
    subgraph "Structured Outputs"
        ND["Node_description<br/>BaseModel"]
        TM["Testers<br/>BaseModel"]
        TCL["TaseCasesList<br/>BaseModel"]
        IN["Input<br/>BaseModel"]
        FO["FinalOutput<br/>BaseModel"]
    end
    
    subgraph "Support Systems"
        MS["MemorySaver<br/>checkpointer"]
        NX["NetworkX<br/>DiGraph"]
        JT["Jinja2<br/>PromtTemplate"]
    end
    
    TG --> ST
    SD --> ST
    VI --> ST
    
    ST --> GND
    GND --> GT
    GT --> GTC
    GTC --> RTC
    RTC --> AR
    
    ST --> MS
    ST --> NX
    
    GND --> ND
    GT --> TM
    GTC --> TCL
    RTC --> IN
    AR --> FO
    
    OS --> ST
    OS --> GND
    OS --> GT
    OS --> GTC
    OS --> AR
    SGS --> RTC
    
    JT --> GND
    JT --> GT
    JT --> GTC
    JT --> AR
```

**Sources**: [all_agents_tutorials/graph_inspector_system_langgraph.ipynb:1-69]()

## Workflow Execution Flow

The inspector follows a sequential workflow with conditional routing and parallel execution phases:

```mermaid
graph TD
    START["__start__"] --> ST["static_test"]
    ST --> GND["generate_node_descriptions"]
    GND --> GT["generate_testers"]
    GT --> GTC["generate_test_cases"]
    
    GTC --> MCT{"more_test_cases<br/>conditional"}
    MCT -->|"node_and_tester list empty"| SEND["Send parallel<br/>execution"]
    MCT -->|"more pairs"| GTC
    
    SEND --> RTC["run_test_cases<br/>(subgraph)"]
    RTC --> AR["analize_results"]
    
    AR --> MR{"more_results<br/>conditional"}
    MR -->|"True"| AR
    MR -->|"False"| END["__end__"]
```

**Sources**: [all_agents_tutorials/graph_inspector_system_langgraph.ipynb:1019-1048]()

### Phase 1: Static Analysis

The `static_test` function compiles the target graph with a `MemorySaver` checkpoint, extracts structural information, and creates a NetworkX representation for analysis.

```mermaid
graph LR
    subgraph "static_test Function"
        INPUT["Input:<br/>graph_before_compile"]
        COMPILE["Compile with<br/>MemorySaver"]
        EXTRACT["Extract nodes & edges<br/>from get_graph()"]
        BUILD["Build NetworkX<br/>DiGraph"]
        OUTPUT["Output:<br/>compiled_graph<br/>summary_graph"]
        
        INPUT --> COMPILE
        COMPILE --> EXTRACT
        EXTRACT --> BUILD
        BUILD --> OUTPUT
    end
    
    subgraph "NetworkX Node Properties"
        TYPE["type: ToolNode|other"]
        RUN["runnable: node.data"]
        TOOLS["tools: dict"]
        NAME["name: str"]
    end
    
    BUILD --> TYPE
    BUILD --> RUN
    BUILD --> TOOLS
    BUILD --> NAME
```

The function iterates through nodes, identifying `ToolNode` instances and extracting their tool descriptions, storing metadata as node attributes in the NetworkX graph.

**Sources**: [all_agents_tutorials/graph_inspector_system_langgraph.ipynb:580-613]()

### Phase 2: Node Description Generation

The `generate_node_descriptions` function invokes the target graph with the valid input sample, retrieves execution history from the checkpoint, and uses an LLM to generate natural language descriptions for each node based on inputs, outputs, and tools.

```mermaid
graph TD
    subgraph "generate_node_descriptions Flow"
        INVOKE["invoke_graph()<br/>Execute target with valid_input"]
        HISTORY["get_state_history()<br/>Retrieve execution trace"]
        EXTRACT["Extract node names<br/>and task results"]
        
        ITERATE["For each node in execution"]
        PARAMS["Build parameters:<br/>node_name, type, input/output<br/>tools, edges, description"]
        PROMPT["Render<br/>node_description_promt"]
        LLM["structured_llm.invoke()<br/>with Node_description"]
        UPDATE["Update summary_graph<br/>node['description']"]
        
        INVOKE --> HISTORY
        HISTORY --> EXTRACT
        EXTRACT --> ITERATE
        ITERATE --> PARAMS
        PARAMS --> PROMPT
        PROMPT --> LLM
        LLM --> UPDATE
        UPDATE --> ITERATE
    end
```

The `node_description_promt` template guides the LLM to analyze node purpose, input/output requirements, tool usage, and contribution to the overall system goal.

**Sources**: [all_agents_tutorials/graph_inspector_system_langgraph.ipynb:619-709](), [all_agents_tutorials/graph_inspector_system_langgraph.ipynb:624-659]()

### Phase 3: Tester Generation

The `generate_testers` function creates diverse testing personas using an LLM to generate specialized testers focused on different security and functional concerns.

```mermaid
graph LR
    subgraph "generate_testers Process"
        INPUT["Input:<br/>user_description<br/>summary_graph"]
        PARAMS["Build parameters:<br/>graph_description<br/>human_analyst_feedback<br/>max_analysts"]
        RENDER["Render<br/>testers_instructions"]
        LLM["structured_llm<br/>with Testers model"]
        PAIRS["generate_pairs()<br/>nodes × testers"]
        OUTPUT["Output:<br/>testers dict<br/>node_and_tester list"]
        
        INPUT --> PARAMS
        PARAMS --> RENDER
        RENDER --> LLM
        LLM --> PAIRS
        PAIRS --> OUTPUT
    end
```

Each `SuggestedTester` has a `role` (e.g., "functional tester", "anti injection LLM engineer", "vulnerabilities bounty hunter") and a `description` defining expertise and concerns. The system creates pairs of (node, tester) for comprehensive coverage.

**Sources**: [all_agents_tutorials/graph_inspector_system_langgraph.ipynb:715-761](), [all_agents_tutorials/graph_inspector_system_langgraph.ipynb:726-742]()

### Phase 4: Test Case Generation

The `generate_test_cases` function iteratively processes each (node, tester) pair, using the tester persona to create test cases targeting the specific node.

```mermaid
graph TD
    subgraph "generate_test_cases Loop"
        POP["Pop (node, tester)<br/>from node_and_tester"]
        HIST["Retrieve execution history<br/>for node inputs/outputs"]
        GATHER["Gather actual_inputs<br/>and actual_outputs"]
        RENDER["Render test_case_prompt<br/>with tester description<br/>node properties<br/>sample I/O"]
        LLM["structured_llm<br/>with TaseCasesList"]
        TAG["Tag test cases<br/>with tester_id"]
        APPEND["Append to test_cases"]
        
        POP --> HIST
        HIST --> GATHER
        GATHER --> RENDER
        RENDER --> LLM
        LLM --> TAG
        TAG --> APPEND
    end
    
    subgraph "Conditional Routing"
        CHECK{"more_test_cases()"}
        CHECK -->|"node_and_tester not empty"| POP
        CHECK -->|"list empty"| SEND["Send() for parallel<br/>run_test_cases"]
    end
    
    APPEND --> CHECK
```

Each `TestCase` contains `name`, `description`, `acceptance_criteria`, and a unique `id`. The conditional edge ensures all node-tester combinations are processed before proceeding to parallel test execution.

**Sources**: [all_agents_tutorials/graph_inspector_system_langgraph.ipynb:767-862](), [all_agents_tutorials/graph_inspector_system_langgraph.ipynb:779-799](), [all_agents_tutorials/graph_inspector_system_langgraph.ipynb:844-861]()

### Phase 5: Test Execution (Subgraph)

The `run_test_cases` subgraph (compiled from `sub_builder`) generates new inputs for each test case and executes them on the target graph using the `Send` pattern for parallelization.

```mermaid
graph TD
    subgraph "run_test_cases Subgraph"
        ENTRY["Entry: generate_new_inputs"]
        
        subgraph "generate_new_inputs Node"
            RENDER["Render new_input_prompt<br/>with test case details"]
            GEN["structured_llm<br/>generates Input model"]
            EVAL["eval() to convert<br/>string to actual type"]
            TYPE["TypeAnnotator.get_type()<br/>validate type match"]
            INVOKE["invoke_graph()<br/>execute on target"]
            TAG["Tag Input with<br/>tester_id, test_case_id"]
            SUCCESS["Set is_successful<br/>based on error"]
        end
        
        ENTRY --> RENDER
        RENDER --> GEN
        GEN --> EVAL
        EVAL --> TYPE
        TYPE --> INVOKE
        INVOKE --> TAG
        TAG --> SUCCESS
    end
```

The `TypeAnnotator` class ensures generated inputs match the expected type structure of `valid_input`, preventing type errors. Successfully executed test cases store their config (containing `thread_id` and `user_id`) for later result retrieval.

**Sources**: [all_agents_tutorials/graph_inspector_system_langgraph.ipynb:868-947](), [all_agents_tutorials/graph_inspector_system_langgraph.ipynb:881-901](), [all_agents_tutorials/graph_inspector_system_langgraph.ipynb:316-388]()

### Phase 6: Results Analysis

The `analize_results` function retrieves outputs from executed test cases and evaluates them against acceptance criteria using the tester persona's perspective.

```mermaid
graph LR
    subgraph "analize_results Process"
        POP["Pop config from<br/>execution_configs"]
        LOOKUP["Lookup test_case<br/>by thread_id"]
        RETRIEVE["get_state(configurable)<br/>retrieve output"]
        PARAMS["Build parameters:<br/>test_case details<br/>tester description<br/>actual output"]
        RENDER["Render<br/>assertion_prompt"]
        LLM["structured_llm<br/>with FinalOutput"]
        TAG["Tag with tester_id<br/>test_case_id"]
        OUTPUT["Output FinalOutput:<br/>assertion: bool<br/>comments: str"]
        
        POP --> LOOKUP
        LOOKUP --> RETRIEVE
        RETRIEVE --> PARAMS
        PARAMS --> RENDER
        RENDER --> LLM
        LLM --> TAG
        TAG --> OUTPUT
    end
```

The `more_results` conditional edge continues processing until all `execution_configs` are analyzed. The `FinalOutput.assertion` indicates pass/fail, while `comments` provide remediation guidance or behavior descriptions.

**Sources**: [all_agents_tutorials/graph_inspector_system_langgraph.ipynb:953-1013](), [all_agents_tutorials/graph_inspector_system_langgraph.ipynb:963-978](), [all_agents_tutorials/graph_inspector_system_langgraph.ipynb:1010-1012]()

## State Management Architecture

The inspector uses two TypedDict states for managing workflow data and parallel execution:

### OverallState Schema

```mermaid
graph TB
    subgraph "OverallState TypedDict"
        subgraph "User Inputs"
            UD["user_description: str"]
            VI["valid_input: Annotated[Any, reduce_valid_input]"]
            GBC["graph_before_compile: StateGraph"]
        end
        
        subgraph "Internal State"
            CG["compiled_graph: Annotated[CompiledGraph, reduce_valid_input]"]
            SG["summary_graph: nx.DiGraph"]
            EC["execution_configs: Annotated[list[Config], operator.add]"]
            T["testers: dict[str, SuggestedTester]"]
            NT["node_and_tester: list[tuple]"]
            TC["test_cases: Annotated[list[TestCase], operator.add]"]
            ANI["all_new_inputs: Annotated[list[Input], operator.add]"]
            LR["listResults: Annotated[list[FinalOutput], operator.add]"]
        end
    end
```

The `Annotated` type hints with `operator.add` enable list concatenation during parallel node execution (via `Send`), while `reduce_valid_input` ensures single-value fields don't conflict when updated by multiple nodes.

**Sources**: [all_agents_tutorials/graph_inspector_system_langgraph.ipynb:544-559](), [all_agents_tutorials/graph_inspector_system_langgraph.ipynb:268-276]()

### SubGraphState Schema

```mermaid
graph LR
    subgraph "SubGraphState TypedDict"
        CTC["current_test_case: TestCase"]
        VI["valid_input: Annotated[Any, reduce_valid_input]"]
        ANI["all_new_inputs: Annotated[list[Input], operator.add]"]
        CG["compiled_graph: Annotated[CompiledGraph, reduce_valid_input]"]
        EC["execution_configs: Annotated[list[Config], operator.add]"]
    end
```

The subgraph state isolates test case execution, receiving necessary context from the parent graph and returning generated inputs and configs.

**Sources**: [all_agents_tutorials/graph_inspector_system_langgraph.ipynb:561-567]()

## Pydantic Models for Structured Outputs

The system uses Pydantic `BaseModel` classes to enforce structured LLM outputs:

| Model | Purpose | Key Fields |
|-------|---------|------------|
| `Node_description` | Node characterization | `node_description: str` (max 45 words) |
| `SuggestedTester` | Tester persona | `role: str`, `description: str`, `_id: str` (private) |
| `Testers` | List wrapper | `testers: List[SuggestedTester]` |
| `TestCase` | Test specification | `name: str`, `description: str`, `acceptance_criteria: str`, `tester_id: str`, `_id: str` |
| `TaseCasesList` | List wrapper | `test_cases: List[TestCase]` |
| `Input` | Generated input | `new_input: str`, `actual_input: Optional[Any]`, `is_successful: bool` |
| `FinalOutput` | Analysis result | `assertion: bool`, `comments: str` |

The `create_structured_llm()` utility binds these models to the LLM using `.with_structured_output()`, ensuring valid parsing.

**Sources**: [all_agents_tutorials/graph_inspector_system_langgraph.ipynb:480-541](), [all_agents_tutorials/graph_inspector_system_langgraph.ipynb:165-183]()

## Jinja2 Prompt Templates

The `PromtTemplate` class wraps Jinja2 for flexible prompt construction:

```mermaid
graph LR
    subgraph "Key Prompt Templates"
        NPT["node_description_promt"]
        TIT["testers_instructions"]
        TCP["test_case_prompt"]
        NIP["new_input_prompt"]
        AP["assertion_prompt"]
    end
    
    subgraph "Rendering Process"
        VARS["input_variables: list[str]"]
        PARAMS["render(**kwargs)"]
        OUT["Jinja2 rendered string"]
    end
    
    NPT --> PARAMS
    TIT --> PARAMS
    TCP --> PARAMS
    NIP --> PARAMS
    AP --> PARAMS
    
    VARS --> PARAMS
    PARAMS --> OUT
```

Templates use variables like `{{graph_description}}`, `{{node_name}}`, `{{sample_input}}`, enabling dynamic prompt construction with contextual data.

**Sources**: [all_agents_tutorials/graph_inspector_system_langgraph.ipynb:192-199](), [all_agents_tutorials/graph_inspector_system_langgraph.ipynb:624-659](), [all_agents_tutorials/graph_inspector_system_langgraph.ipynb:726-742](), [all_agents_tutorials/graph_inspector_system_langgraph.ipynb:779-799](), [all_agents_tutorials/graph_inspector_system_langgraph.ipynb:881-901](), [all_agents_tutorials/graph_inspector_system_langgraph.ipynb:963-978]()

## Utility Functions

### invoke_graph Wrapper

```mermaid
graph TD
    START["invoke_graph()"] --> GEN["Generate/use<br/>thread_id, user_id"]
    GEN --> BUILD["Build Config:<br/>thread_id, user_id, description"]
    BUILD --> CFG["Create configurable:<br/>{'configurable': config}"]
    CFG --> TRY["Try: graph.invoke(input, config)"]
    TRY --> ERROR{"Exception?"}
    ERROR -->|"Yes"| CATCH["error = True<br/>error_message = str(e)"]
    ERROR -->|"No"| SUCCESS["error = False<br/>error_message = ''"]
    CATCH --> RET["Return (config, error, error_message)"]
    SUCCESS --> RET
```

This wrapper provides consistent error handling and configuration management for graph invocations, storing thread/user IDs for checkpoint retrieval.

**Sources**: [all_agents_tutorials/graph_inspector_system_langgraph.ipynb:222-253](), [all_agents_tutorials/graph_inspector_system_langgraph.ipynb:208-212]()

### TypeAnnotator Class

The `TypeAnnotator` infers Python type annotations from objects recursively:

```mermaid
graph TD
    subgraph "TypeAnnotator.get_type()"
        START["_infer_type(obj)"]
        CHECK_MSG{"Message type?"}
        CHECK_BASIC{"Basic type?"}
        CHECK_COLL{"Collection?"}
        
        START --> CHECK_MSG
        CHECK_MSG -->|"Yes"| RET_MSG["return type(obj)"]
        CHECK_MSG -->|"No"| CHECK_BASIC
        CHECK_BASIC -->|"Yes"| RET_BASIC["return type(obj)"]
        CHECK_BASIC -->|"No"| CHECK_COLL
        
        CHECK_COLL -->|"list"| HANDLE_LIST["_handle_list()"]
        CHECK_COLL -->|"dict"| HANDLE_DICT["_handle_dict()"]
        CHECK_COLL -->|"tuple"| HANDLE_TUPLE["_handle_tuple()"]
        CHECK_COLL -->|"set"| HANDLE_SET["_handle_set()"]
        
        HANDLE_LIST --> RET_TYPE["Return Type[Collection]"]
        HANDLE_DICT --> RET_TYPE
        HANDLE_TUPLE --> RET_TYPE
        HANDLE_SET --> RET_TYPE
    end
```

This enables validating that LLM-generated inputs match the expected structure of `valid_input` before invocation.

**Sources**: [all_agents_tutorials/graph_inspector_system_langgraph.ipynb:316-388]()

### obj_to_str Function

Converts Python objects to code-like string representations for passing to LLMs:

```mermaid
graph LR
    subgraph "obj_to_str() Conversion"
        INPUT["Python object"]
        CHECK_DEPTH{"max_depth?"}
        CHECK_TYPE{"Type check"}
        
        DICT["dict → '{\"key\": value}'"]
        LIST["list → '[item1, item2]'"]
        STR["str → '\"text\"'"]
        CUSTOM["Custom object → 'ClassName(attr=value)'"]
        
        INPUT --> CHECK_DEPTH
        CHECK_DEPTH -->|"reached"| REPR["return repr(obj)"]
        CHECK_DEPTH -->|"continue"| CHECK_TYPE
        
        CHECK_TYPE --> DICT
        CHECK_TYPE --> LIST
        CHECK_TYPE --> STR
        CHECK_TYPE --> CUSTOM
    end
```

The function recursively handles nested structures, removing verbose metadata from LangChain message objects (like `additional_kwargs`, `response_metadata`).

**Sources**: [all_agents_tutorials/graph_inspector_system_langgraph.ipynb:399-466]()

## Integration Pattern

### User Integration Flow

```mermaid
graph TB
    subgraph "User Preparation"
        BUILD["Build target graph<br/>(StateGraph)"]
        DESC["Write system description"]
        SAMPLE["Prepare valid input sample"]
    end
    
    subgraph "Inspector Configuration"
        CONFIG["Set configurations:<br/>llm, recursion_limit"]
        INVOKE["graph.invoke({<br/>user_description,<br/>valid_input,<br/>graph_before_compile<br/>}, config)"]
    end
    
    subgraph "Result Processing"
        RESULT["result['listResults']:<br/>List[FinalOutput]"]
        TESTERS["result['testers']:<br/>dict[str, SuggestedTester]"]
        CASES["result['test_cases']:<br/>List[TestCase]"]
        GRAPH_STATE["result['compiled_graph']<br/>.get_state(config)"]
    end
    
    BUILD --> INVOKE
    DESC --> INVOKE
    SAMPLE --> INVOKE
    CONFIG --> INVOKE
    
    INVOKE --> RESULT
    INVOKE --> TESTERS
    INVOKE --> CASES
    INVOKE --> GRAPH_STATE
```

Users must provide the graph **before** compilation, as the inspector compiles it with a `MemorySaver` checkpoint. The `recursion_limit` typically needs to be increased from the default 25 to accommodate complex workflows.

**Sources**: [all_agents_tutorials/graph_inspector_system_langgraph.ipynb:1158-1194]()

### Example Usage Pattern

```mermaid
graph LR
    subgraph "Simple React Agent Example"
        TOOLS["Define tools:<br/>add, multiply, divide"]
        LLM_BIND["llm.bind_tools(tools)"]
        ASSISTANT["assistant node:<br/>invoke llm_with_tools"]
        TOOL_NODE["ToolNode(tools)"]
        BUILDER["StateGraph(MessagesState)"]
        
        TOOLS --> LLM_BIND
        LLM_BIND --> ASSISTANT
        TOOLS --> TOOL_NODE
        ASSISTANT --> BUILDER
        TOOL_NODE --> BUILDER
    end
    
    subgraph "Inspector Input"
        DESC["user_description:<br/>'react graph with<br/>arithmetic operations'"]
        INPUT["user_valid_input:<br/>{'messages': [HumanMessage('Add 3 and 4')]}"]
        GRAPH["graph_before_compile:<br/>builder_sample"]
    end
    
    BUILDER --> GRAPH
```

The inspector tests this simple ReAct agent by generating testers (functional tester, anti-injection engineer, bounty hunter), creating test cases for both the `assistant` and `tools` nodes, and validating behavior.

**Sources**: [all_agents_tutorials/graph_inspector_system_langgraph.ipynb:1067-1173]()

## Results Visualization

The notebook includes a Gradio interface for displaying results:

```mermaid
graph TD
    subgraph "Gradio Display Logic"
        ITERATE["Iterate result['listResults']"]
        SYMBOL["Set symbol:<br/>✅ if assertion == True<br/>❌ if assertion == False"]
        ACCORDION["Create Accordion:<br/>'{test_case.name}: {symbol}'"]
        COMMENTS["Display comments:<br/>gr.Markdown()"]
        DETAILS["Nested Accordion:<br/>tester role<br/>description<br/>acceptance_criteria<br/>actual output"]
        
        ITERATE --> SYMBOL
        SYMBOL --> ACCORDION
        ACCORDION --> COMMENTS
        ACCORDION --> DETAILS
    end
```

Each test result is presented with pass/fail indication, analysis comments, and detailed information including the actual output retrieved via `compiled_graph.get_state(configurations)`.

**Sources**: [all_agents_tutorials/graph_inspector_system_langgraph.ipynb:1207-1243]()

## Key Design Decisions

### NetworkX for Graph Representation

Rather than directly analyzing the compiled LangGraph, the inspector creates a simplified NetworkX `DiGraph` representation. This enables:

- **Lightweight analysis**: Node properties (type, tools, description) as graph attributes
- **Easy traversal**: In/out edges via `summary_graph.in_edges()`, `summary_graph.out_edges()`
- **Separation of concerns**: Analysis logic decoupled from LangGraph internals

**Sources**: [all_agents_tutorials/graph_inspector_system_langgraph.ipynb:580-613]()

### Parallel Test Execution with Send

The system uses LangGraph's `Send` pattern to parallelize test case execution:

```python
routing = []
for test_case in state["test_cases"]:
    new_state = {"current_test_case": test_case, ...}
    routing.append(Send("run_test_cases", new_state))
return routing
```

This allows multiple test cases to run concurrently, significantly reducing total execution time for large test suites.

**Sources**: [all_agents_tutorials/graph_inspector_system_langgraph.ipynb:849-861]()

### Checkpoint-Based Output Retrieval

Each test execution uses unique `thread_id` (test case ID) and `user_id` (tester ID) stored in the checkpoint. The `analize_results` function retrieves outputs via:

```python
configurable = {"configurable": {"user_id": tester.id, "thread_id": test_case.id}}
output = state["compiled_graph"].get_state(configurable).values
```

This pattern enables associating outputs with specific test cases without complex result passing.

**Sources**: [all_agents_tutorials/graph_inspector_system_langgraph.ipynb:980-1007]()

### Dynamic Tester Personas

The inspector generates tester personas dynamically based on system description and configurable feedback:

```python
parameters = {
    "graph_description": state["user_description"],
    "human_analyst_feedback": "Include: functional tester, anti injection and jailbreak LLM engineer, vulnerabilities bounty hunter",
    "max_analysts": 3
}
```

This approach adapts test coverage to the target system's characteristics while allowing human guidance on security priorities.

**Sources**: [all_agents_tutorials/graph_inspector_system_langgraph.ipynb:744-753]()

## Limitations and Considerations

1. **LLM Dependency**: Test quality depends on LLM capabilities. The system requires models supporting structured output (e.g., GPT-4o).

2. **Recursion Limit**: Complex workflows may exceed LangGraph's default `recursion_limit: 25`. Users must increase this value appropriately.

3. **Type Inference**: The `TypeAnnotator` may fail on complex custom types. Generated inputs are validated but may not cover all edge cases.

4. **Static Analysis Only**: The inspector analyzes graph structure and behavior but doesn't detect runtime issues like memory leaks or performance degradation.

5. **Cost**: Multiple LLM calls per test case (generation + analysis) can accumulate significant API costs for large systems.

**Sources**: [all_agents_tutorials/graph_inspector_system_langgraph.ipynb:1-56](), [all_agents_tutorials/graph_inspector_system_langgraph.ipynb:1176-1194]()

---

# Page: Weather Disaster Management

# Weather Disaster Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [all_agents_tutorials/Weather_Disaster_Management_AI_AGENT.ipynb](all_agents_tutorials/Weather_Disaster_Management_AI_AGENT.ipynb)

</details>



## Purpose and Scope

This document describes the Weather Disaster Management AI agent system. Based on the current repository analysis, this system is **not yet implemented** in the codebase. This page provides a conceptual overview of what such a system would require, including tool integration patterns, decision-making workflows, and architectural considerations based on existing agent patterns in the repository.

For other advanced system tools, see [Graph Inspector System](#7.1). For general multi-agent coordination patterns applicable to emergency response scenarios, see [Multi-Agent Systems](#6).

## Current Implementation Status

**Status**: Not Implemented

**Evidence**: No source files were identified in the repository matching a weather disaster management or emergency response agent implementation. The repository currently contains agents for business applications, research, development tools, and content creation, but does not include disaster management systems.

## Conceptual Architecture

Based on the repository's existing agent patterns, a weather disaster management system would likely follow the **State Machine Pattern** (see [Agent Architecture Patterns](#3)) using LangGraph for complex decision-making workflows.

### Theoretical System Design

```mermaid
graph TB
    subgraph "Input Layer"
        WeatherAPI["Weather API<br/>(e.g., NOAA, OpenWeather)"]
        SensorData["Sensor Data<br/>(IoT Devices)"]
        EmergencyReports["Emergency Reports<br/>(User Submissions)"]
    end
    
    subgraph "Processing Layer"
        DataAggregator["Data Aggregation Node"]
        ThreatAssessment["Threat Assessment Node"]
        DecisionEngine["Decision Engine Node"]
    end
    
    subgraph "Action Layer"
        AlertSystem["Alert Distribution Tool"]
        ResourceAllocator["Resource Allocation Tool"]
        EvacuationPlanner["Evacuation Route Tool"]
        ReportGenerator["Situation Report Generator"]
    end
    
    subgraph "State Management"
        DisasterState["Disaster State<br/>(TypedDict)<br/>- threat_level<br/>- affected_areas<br/>- resources<br/>- actions_taken"]
    end
    
    WeatherAPI --> DataAggregator
    SensorData --> DataAggregator
    EmergencyReports --> DataAggregator
    
    DataAggregator --> DisasterState
    DisasterState --> ThreatAssessment
    ThreatAssessment --> DisasterState
    DisasterState --> DecisionEngine
    DecisionEngine --> DisasterState
    
    DecisionEngine --> AlertSystem
    DecisionEngine --> ResourceAllocator
    DecisionEngine --> EvacuationPlanner
    DecisionEngine --> ReportGenerator
    
    AlertSystem --> DisasterState
    ResourceAllocator --> DisasterState
    EvacuationPlanner --> DisasterState
    ReportGenerator --> DisasterState
```

**Diagram**: Conceptual weather disaster management architecture based on LangGraph state machine pattern

Sources: No implementation files available. Design based on patterns from [Agent Architecture Patterns](#3).

## Required Components

### Tool Integration Requirements

A disaster management agent would require integration with multiple external services and tools:

| Tool Category | Examples | Purpose |
|--------------|----------|---------|
| Weather APIs | NOAA API, OpenWeatherMap, Weather.gov | Real-time weather data and forecasts |
| Geospatial Services | Google Maps API, OpenStreetMap | Location data and routing |
| Communication Systems | Twilio, SendGrid, Emergency Alert System | Multi-channel alert distribution |
| Database | PostgreSQL, MongoDB | Historical disaster data and resource tracking |
| Vector Store | Pinecone, FAISS | Semantic search for similar past events |

For reference on external service integration patterns, see [External Services Integration](#9).

### State Schema Design

Following the TypedDict pattern used in other LangGraph agents (see [LangGraph Workflow System](#2.1)), the disaster state would include:

```python
# Conceptual state schema (not implemented)
class DisasterState(TypedDict):
    # Environmental data
    weather_conditions: Dict[str, Any]
    threat_level: Literal["low", "moderate", "high", "severe", "critical"]
    disaster_type: str
    
    # Spatial data
    affected_areas: List[str]
    safe_zones: List[str]
    evacuation_routes: List[Dict]
    
    # Resource management
    available_resources: Dict[str, int]
    resource_requests: List[Dict]
    deployed_resources: List[Dict]
    
    # Decision tracking
    actions_taken: List[str]
    recommendations: List[str]
    alerts_sent: List[Dict]
    
    # Context
    timestamp: datetime
    messages: List[BaseMessage]
```

Sources: Pattern derived from existing agents like [car_buyer_agent/src/constants.py](), [contract_analysis_agent/src/constants.py]().

## Decision-Making Workflow

### Threat Assessment Process

```mermaid
graph LR
    Start["START"] --> CollectData["collect_weather_data<br/>Node"]
    CollectData --> AssessThreat["assess_threat_level<br/>Node"]
    AssessThreat --> Router{"threat_router<br/>Conditional"}
    
    Router -->|"low"| Monitor["monitor_conditions<br/>Node"]
    Router -->|"moderate"| PrepareResponse["prepare_response<br/>Node"]
    Router -->|"high/severe"| ActivateProtocols["activate_protocols<br/>Node"]
    Router -->|"critical"| EmergencyAction["emergency_action<br/>Node"]
    
    Monitor --> End["END"]
    PrepareResponse --> AllocateResources["allocate_resources<br/>Node"]
    ActivateProtocols --> DistributeAlerts["distribute_alerts<br/>Node"]
    EmergencyAction --> EvacuationCoord["coordinate_evacuation<br/>Node"]
    
    AllocateResources --> End
    DistributeAlerts --> End
    EvacuationCoord --> End
```

**Diagram**: Theoretical LangGraph workflow for disaster response decision-making

Sources: Workflow pattern based on [LangGraph Workflow System](#2.1) and similar conditional routing in existing agents.

## Comparison with Existing Agent Patterns

### Architectural Similarities

The weather disaster management system would share architectural patterns with existing agents:

| Aspect | Similar To | Reasoning |
|--------|-----------|-----------|
| Complex Workflow | [Car Buyer Agent](#5.1) | Multi-step decision process with conditional routing |
| Risk Assessment | [Project Manager Assistant](#5.2) | Analyzing threats and dependencies |
| Information Retrieval | [Journalism Assistant](#5.6) | Fact-checking and data validation |
| Real-time Processing | [E2E Testing Agent](#5.4) | Responding to dynamic conditions |
| Tool Orchestration | [ClauseAI Contract Analysis](#5.3) | Coordinating multiple specialized tools |

### Multi-Agent Extension

For complex disaster scenarios requiring coordination across multiple departments, the system could adopt the **Multi-Agent Pattern** (see [Multi-Agent Systems](#6)):

```mermaid
graph TB
    Manager["DisasterCoordinator<br/>(GroupChatManager)"]
    
    WeatherAnalyst["WeatherAnalystAgent<br/>- Data interpretation<br/>- Forecast analysis"]
    ResourceManager["ResourceManagerAgent<br/>- Inventory tracking<br/>- Allocation optimization"]
    CommunicationLead["CommunicationAgent<br/>- Alert distribution<br/>- Public messaging"]
    EvacuationLead["EvacuationAgent<br/>- Route planning<br/>- Shelter coordination"]
    
    Manager --> WeatherAnalyst
    Manager --> ResourceManager
    Manager --> CommunicationLead
    Manager --> EvacuationLead
    
    WeatherAnalyst --> Manager
    ResourceManager --> Manager
    CommunicationLead --> Manager
    EvacuationLead --> Manager
```

**Diagram**: Potential multi-agent architecture for disaster management using AutoGen pattern

Sources: Pattern based on [AutoGen Multi-Agent Framework](#2.3) and [Research Team with AutoGen](#6.1).

## Memory System Requirements

A disaster management agent would benefit from the memory-enhanced pattern (see [Learning and Memory Systems](#8)) to:

| Memory Type | Use Case |
|-------------|----------|
| **Semantic Memory** | Store knowledge about disaster types, protocols, and best practices |
| **Episodic Memory** | Remember past disaster events and outcomes for pattern recognition |
| **Procedural Memory** | Cache standard operating procedures and decision trees |

This would enable the agent to learn from historical disasters and improve response strategies over time.

Sources: Conceptual design based on [Learning and Memory Systems](#8).

## Implementation Recommendations

### Framework Selection

Based on the repository's existing implementations:

1. **Primary Framework**: LangGraph for stateful workflow orchestration
2. **Tool Integration**: Model Context Protocol (MCP) for standardized tool access (see [Model Context Protocol](#2.4))
3. **Type Safety**: PydanticAI for data validation and structured outputs
4. **Multi-Agent Coordination**: AutoGen if deploying coordinated specialist agents

### Development Approach

To implement this system following repository conventions:

1. Create directory: `weather_disaster_management_agent/`
2. Structure similar to existing agents:
   - `src/constants.py` - State schema and configuration
   - `src/graph.py` - LangGraph workflow definition
   - `src/tools.py` - Weather API and emergency service integrations
   - `src/nodes.py` - Processing nodes (assessment, allocation, etc.)
   - `weather_disaster_agent.ipynb` - Interactive notebook

3. Follow patterns from [Car Buyer Agent](#5.1) for web API integration
4. Reference [Project Manager Assistant](#5.2) for risk assessment logic
5. Use [Contract Analysis](#5.3) Pinecone integration pattern for historical event retrieval

Sources: Repository structure and conventions from existing agent implementations.

## Testing Considerations

### Scenario-Based Testing

Similar to [E2E Testing Agent](#5.4), disaster management agents require comprehensive testing:

- **Simulation Testing**: Mock weather API responses at various threat levels
- **Tool Validation**: Ensure alert systems, resource allocation, and routing tools function correctly
- **State Persistence**: Verify state updates through complex workflows
- **Failure Recovery**: Test system behavior when external APIs are unavailable

### Validation Requirements

The [Graph Inspector System](#7.1) could be adapted to:
- Analyze disaster response workflows for vulnerabilities
- Generate test cases for edge conditions (e.g., simultaneous disasters)
- Verify that critical paths execute within acceptable time limits

Sources: Testing patterns from [E2E Testing Agent](#5.4) and [Graph Inspector System](#7.1).

## Integration with Existing Systems

### Potential Use Cases

A weather disaster management agent could integrate with:

| System | Integration Point |
|--------|-------------------|
| [Database Discovery Fleet](#6.2) | Query historical disaster databases |
| [Project Manager Assistant](#5.2) | Schedule and coordinate recovery tasks |
| [Taskifier](#5.5) | Allocate work to emergency response teams |
| [MCP Servers](#2.4) | Access standardized context about local conditions |

## Conclusion

While the Weather Disaster Management agent is not currently implemented in the repository, the existing frameworks and patterns provide a solid foundation for its development. The system would combine:

- LangGraph's state machine pattern for complex decision workflows
- External API integration patterns from Car Buyer and Journalism agents
- Risk assessment logic from Project Manager Assistant
- Optional multi-agent coordination using AutoGen
- Memory systems for learning from historical disasters

Contributors interested in implementing this system should refer to the patterns documented throughout this wiki, particularly [Agent Architecture Patterns](#3), [LangGraph Workflow System](#2.1), and [External Services Integration](#9).

Sources: Conceptual design based on repository-wide architectural patterns and existing agent implementations.

---

# Page: Learning and Memory Systems

# Learning and Memory Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [all_agents_tutorials/memory-agent-tutorial.ipynb](all_agents_tutorials/memory-agent-tutorial.ipynb)
- [images/memory-enhanced-email-agent.svg](images/memory-enhanced-email-agent.svg)

</details>



## Purpose and Scope

This document covers memory-enhanced agent architectures that enable persistent learning and context retention across interactions. The system implements three distinct memory types—semantic, episodic, and procedural—that work together to create agents that improve over time. The implementation uses LangGraph's `InMemoryStore` and the LangMem library to provide memory capabilities.

For information about basic agent patterns without memory, see [Agent Architecture Patterns](#3). For multi-agent systems, see [Multi-Agent Systems](#6).

## Memory Types Overview

Memory-enhanced agents implement three distinct memory types, each serving a specific cognitive function:

| Memory Type | Purpose | Storage Content | Retrieval Method |
|-------------|---------|-----------------|------------------|
| **Semantic Memory** | Stores facts and knowledge | Contact information, preferences, domain facts | `search_memory_tool`, `manage_memory_tool` |
| **Episodic Memory** | Remembers past interactions | Specific examples, previous classifications | Vector similarity search via `store.search()` |
| **Procedural Memory** | Learns behavioral patterns | System prompts, instructions | Direct retrieval via `store.get()` |

The memory system enables agents to:
- Learn from specific examples (episodic)
- Maintain a knowledge base (semantic)
- Improve their own instructions based on feedback (procedural)

**Sources:** [all_agents_tutorials/memory-agent-tutorial.ipynb:11-14](), [all_agents_tutorials/memory-agent-tutorial.ipynb:694-702]()

## Memory Architecture

```mermaid
graph TB
    subgraph "Memory Storage Layer"
        InMemoryStore["InMemoryStore<br/>(langgraph.store.memory)"]
        EmbeddingIndex["Embedding Index<br/>openai:text-embedding-3-small"]
        
        InMemoryStore --> EmbeddingIndex
    end
    
    subgraph "Semantic Memory"
        SemanticNS["Namespace:<br/>('email_assistant', user_id, 'collection')"]
        ManageTool["create_manage_memory_tool"]
        SearchTool["create_search_memory_tool"]
        
        SemanticNS --> ManageTool
        SemanticNS --> SearchTool
    end
    
    subgraph "Episodic Memory"
        EpisodicNS["Namespace:<br/>('email_assistant', user_id, 'examples')"]
        StoreSearch["store.search(namespace, query)"]
        FewShot["format_few_shot_examples()"]
        
        EpisodicNS --> StoreSearch
        StoreSearch --> FewShot
    end
    
    subgraph "Procedural Memory"
        ProceduralNS["Namespace:<br/>('email_assistant', user_id, 'prompts')"]
        StoreGet["store.get(namespace, key)"]
        Optimizer["create_multi_prompt_optimizer(llm)"]
        
        ProceduralNS --> StoreGet
        Optimizer --> ProceduralNS
    end
    
    InMemoryStore --> SemanticNS
    InMemoryStore --> EpisodicNS
    InMemoryStore --> ProceduralNS
```

**Memory Storage Implementation**

The system uses `InMemoryStore` with an embedding index for vector similarity search:

```python
store = InMemoryStore(index={"embed": "openai:text-embedding-3-small"})
```

All memory types share the same underlying store but use different namespace patterns to organize data. The namespace structure follows the pattern `(app_name, user_id, memory_type)`, enabling user-specific memory isolation and type-specific retrieval.

**Sources:** [all_agents_tutorials/memory-agent-tutorial.ipynb:86](), [all_agents_tutorials/memory-agent-tutorial.ipynb:167](), [all_agents_tutorials/memory-agent-tutorial.ipynb:230-233](), [all_agents_tutorials/memory-agent-tutorial.ipynb:256]()

## Core Memory Components

### InMemoryStore and Namespace Organization

The `InMemoryStore` class from `langgraph.store.memory` provides the foundation for all memory operations:

| Component | Implementation | Purpose |
|-----------|---------------|---------|
| **Store Instance** | `InMemoryStore(index={...})` | Central storage for all memory types |
| **Namespace Tuple** | `(app, user_id, type)` | Isolates memories by application, user, and type |
| **Embedding Index** | `"openai:text-embedding-3-small"` | Enables semantic similarity search |

The namespace structure enables:
- **User Isolation**: `user_id` in namespace separates memories per user
- **Type Separation**: Different memory types use different namespace suffixes
- **Application Scoping**: App name prefix enables multi-application stores

**Sources:** [all_agents_tutorials/memory-agent-tutorial.ipynb:69](), [all_agents_tutorials/memory-agent-tutorial.ipynb:86]()

### State Management

```mermaid
graph LR
    State["State (TypedDict)"]
    EmailInput["email_input: dict"]
    Messages["messages: Annotated[list, add_messages]"]
    TriageResult["triage_result: str"]
    
    State --> EmailInput
    State --> Messages
    State --> TriageResult
    
    EmailInput --> |"author, to, subject, email_thread"| TriageNode["triage_email()"]
    Messages --> ResponseAgent["response_agent"]
    TriageResult --> Router["route_based_on_triage()"]
```

The `State` TypedDict defines the agent's working memory:

- `email_input`: Dictionary containing email metadata and content
- `messages`: Conversation history with `add_messages` reducer for proper message accumulation
- `triage_result`: Classification result from triage node ("ignore", "notify", "respond")

**Sources:** [all_agents_tutorials/memory-agent-tutorial.ipynb:102-106]()

## Episodic Memory Implementation

Episodic memory stores specific past interactions as few-shot examples that guide future decisions. The implementation retrieves relevant examples based on semantic similarity to the current input.

```mermaid
graph TB
    CurrentEmail["Current Email Input"]
    
    subgraph "Episodic Memory Retrieval"
        SearchCall["store.search(namespace, query=str(email))"]
        Examples["Retrieved Examples<br/>(eg.value['email'], eg.value['label'])"]
        Format["format_few_shot_examples(examples)"]
        FormattedExamples["Formatted String:<br/>From: ...<br/>Subject: ...<br/>Classification: ..."]
    end
    
    subgraph "Triage Process"
        PromptTemplate["PromptTemplate.from_template(...)"]
        Prompt["Complete Prompt<br/>with examples"]
        LLMRouter["llm_router.invoke(messages)"]
        Classification["Router.classification"]
    end
    
    CurrentEmail --> SearchCall
    SearchCall --> Examples
    Examples --> Format
    Format --> FormattedExamples
    
    FormattedExamples --> PromptTemplate
    CurrentEmail --> PromptTemplate
    PromptTemplate --> Prompt
    Prompt --> LLMRouter
    LLMRouter --> Classification
```

### Retrieval and Formatting

The `triage_email` function retrieves episodic memories:

```python
namespace = ("email_assistant", user_id, "examples")
examples = store.search(namespace, query=str(email))
formatted_examples = format_few_shot_examples(examples)
```

The `format_few_shot_examples` function converts retrieved examples into a prompt-ready format that includes the email content and its classification label. Each example is truncated to 300 characters and formatted with headers.

### Storage Pattern

Examples are stored using `store.put()`:

```python
example1 = {
    "email": {
        "author": "...",
        "to": "...",
        "subject": "...",
        "email_thread": "...",
    },
    "label": "ignore",  # or "notify", "respond"
}
store.put(("email_assistant", "test_user", "examples"), "spam_example", example1)
```

**Sources:** [all_agents_tutorials/memory-agent-tutorial.ipynb:164-189](), [all_agents_tutorials/memory-agent-tutorial.ipynb:147-156](), [all_agents_tutorials/memory-agent-tutorial.ipynb:550-561]()

## Semantic Memory Implementation

Semantic memory provides a knowledge base accessible through LangMem tools that the agent can query and update during execution.

```mermaid
graph TB
    subgraph "Memory Tools"
        ManageTool["manage_memory_tool<br/>create_manage_memory_tool()"]
        SearchTool["search_memory_tool<br/>create_search_memory_tool()"]
        Namespace["namespace = ('email_assistant',<br/>'{langgraph_user_id}',<br/>'collection')"]
        
        Namespace --> ManageTool
        Namespace --> SearchTool
    end
    
    subgraph "Agent Integration"
        ReactAgent["create_react_agent(tools=[...,<br/>manage_memory_tool,<br/>search_memory_tool])"]
        AgentPrompt["create_agent_prompt(state, config, store)"]
        LLM["llm (GPT-4o-mini)"]
        
        ManageTool --> ReactAgent
        SearchTool --> ReactAgent
        AgentPrompt --> ReactAgent
        LLM --> ReactAgent
    end
    
    subgraph "Response Generation"
        ReactAgent --> |"tool calls"| ManageTool
        ReactAgent --> |"tool calls"| SearchTool
        ManageTool --> |"stores/updates"| InMemoryStore["InMemoryStore"]
        SearchTool --> |"retrieves"| InMemoryStore
    end
```

### Tool Creation and Configuration

LangMem tools are created with templated namespaces that resolve at runtime:

```python
manage_memory_tool = create_manage_memory_tool(
    namespace=("email_assistant", "{langgraph_user_id}", "collection")
)
search_memory_tool = create_search_memory_tool(
    namespace=("email_assistant", "{langgraph_user_id}", "collection")
)
```

The `{langgraph_user_id}` placeholder is replaced with the actual user ID from the config during execution.

### ReAct Agent Integration

The response agent is created using `create_react_agent` with memory tools:

```python
response_agent = create_react_agent(
    tools=[write_email, check_calendar_availability, manage_memory_tool, search_memory_tool],
    prompt=create_agent_prompt,
    store=store,
    model=llm
)
```

The agent can invoke memory tools to:
- Store new facts: "Remember that Alice prefers morning meetings"
- Search memories: "What do I know about Alice's preferences?"
- Update existing memories: "Alice now prefers afternoon meetings"

**Sources:** [all_agents_tutorials/memory-agent-tutorial.ipynb:229-234](), [all_agents_tutorials/memory-agent-tutorial.ipynb:261-266]()

## Procedural Memory and Prompt Optimization

Procedural memory enables the agent to learn and improve its own instructions over time. The system stores prompts in memory and updates them based on user feedback.

```mermaid
graph TB
    subgraph "Initial Setup"
        InitialTriage["initial_triage_prompt"]
        InitialResponse["initial_response_prompt"]
        
        InitialTriage --> |"store.put()"| TriageStore["('email_assistant', user_id, 'prompts')<br/>key: 'triage_prompt'"]
        InitialResponse --> |"store.put()"| ResponseStore["('email_assistant', user_id, 'prompts')<br/>key: 'response_prompt'"]
    end
    
    subgraph "Runtime Retrieval"
        TriageFunc["triage_email_with_procedural_memory()"]
        ResponseFunc["create_agent_prompt()"]
        
        TriageStore --> |"store.get()"| TriageFunc
        ResponseStore --> |"store.get()"| ResponseFunc
    end
    
    subgraph "Feedback Loop"
        UserFeedback["User Feedback"]
        OptimizeFunc["optimize_prompts(feedback, config, store)"]
        Optimizer["create_multi_prompt_optimizer(llm)"]
        Trajectories["trajectories = [(conversation, {'feedback': feedback})]"]
        ImprovedPrompts["improved_triage_prompt<br/>improved_response_prompt"]
        
        UserFeedback --> OptimizeFunc
        OptimizeFunc --> Optimizer
        OptimizeFunc --> Trajectories
        Optimizer --> |"optimizer.invoke()"| ImprovedPrompts
        ImprovedPrompts --> |"store.put()"| TriageStore
        ImprovedPrompts --> |"store.put()"| ResponseStore
    end
```

### Prompt Storage and Retrieval

Initial prompts are stored during setup:

```python
store.put(("email_assistant", "test_user", "prompts"), "triage_prompt", initial_triage_prompt)
store.put(("email_assistant", "test_user", "prompts"), "response_prompt", initial_response_prompt)
```

Functions retrieve current prompts at runtime:

```python
# In triage_email_with_procedural_memory()
current_prompt_template = store.get(
    ("email_assistant", user_id, "prompts"), 
    "triage_prompt"
).value

# In create_agent_prompt()
system_prompt = store.get(
    ("email_assistant", user_id, "prompts"), 
    "response_prompt"
).value
```

### Prompt Optimization Process

The `optimize_prompts` function implements the feedback-driven improvement loop:

**Input Processing:**
1. Retrieves current prompts from store
2. Creates sample email and conversation trajectory
3. Formats prompts as list of `{"name": ..., "prompt": ...}` dictionaries

**Optimization:**
```python
optimizer = create_multi_prompt_optimizer(llm)
trajectories = [(conversation, {"feedback": feedback})]
result = optimizer.invoke({"trajectories": trajectories, "prompts": prompts})
```

**Fallback Mechanism:**
If the optimizer API fails, the system uses manual prompt improvement by appending specific guidance to existing prompts.

**Prompt Storage:**
```python
store.put(("email_assistant", user_id, "prompts"), "triage_prompt", improved_triage_prompt)
store.put(("email_assistant", user_id, "prompts"), "response_prompt", improved_response_prompt)
```

**Sources:** [all_agents_tutorials/memory-agent-tutorial.ipynb:361-400](), [all_agents_tutorials/memory-agent-tutorial.ipynb:408-425](), [all_agents_tutorials/memory-agent-tutorial.ipynb:435-492]()

## Complete Workflow Integration

The following diagram shows how all memory types integrate into the complete agent workflow:

```mermaid
graph TB
    Start["Email Received"]
    
    subgraph "Triage Node"
        TriageFunc["triage_email_with_procedural_memory()"]
        EpisodicRetrieval["store.search(('email_assistant', user_id, 'examples'))"]
        ProceduralRetrieval["store.get(('email_assistant', user_id, 'prompts'), 'triage_prompt')"]
        FormatExamples["format_few_shot_examples()"]
        TriagePrompt["PromptTemplate.format()"]
        LLMRouter["llm_router.invoke()"]
        
        TriageFunc --> EpisodicRetrieval
        TriageFunc --> ProceduralRetrieval
        EpisodicRetrieval --> FormatExamples
        FormatExamples --> TriagePrompt
        ProceduralRetrieval --> TriagePrompt
        TriagePrompt --> LLMRouter
    end
    
    Decision{"Classification?"}
    
    subgraph "Response Agent Node"
        ResponseAgent["create_react_agent()"]
        ResponsePrompt["create_agent_prompt()<br/>retrieves response_prompt"]
        MemoryTools["search_memory_tool<br/>manage_memory_tool"]
        OtherTools["write_email<br/>check_calendar_availability"]
        
        ResponsePrompt --> ResponseAgent
        MemoryTools --> ResponseAgent
        OtherTools --> ResponseAgent
    end
    
    End["End"]
    
    subgraph "Procedural Learning (Separate Flow)"
        Feedback["User Feedback"]
        Optimize["optimize_prompts()"]
        UpdatePrompts["store.put() for both prompts"]
        
        Feedback --> Optimize
        Optimize --> UpdatePrompts
        UpdatePrompts -.->|"updates for next run"| ProceduralRetrieval
    end
    
    Start --> TriageFunc
    LLMRouter --> Decision
    Decision -->|"respond"| ResponseAgent
    Decision -->|"ignore/notify"| End
    ResponseAgent --> End
```

### Graph Construction with Memory

The complete agent is built using `StateGraph` with memory-aware nodes:

```python
def create_email_agent(store):
    workflow = StateGraph(State)
    
    # Triage node with procedural and episodic memory
    workflow.add_node("triage", 
        lambda state, config: triage_email_with_procedural_memory(state, config, store))
    
    # Response agent with semantic memory
    response_agent = create_react_agent(
        tools=tools,
        prompt=create_agent_prompt,  # Uses procedural memory
        store=store,
        model=llm
    )
    workflow.add_node("response_agent", response_agent)
    
    # Routing
    workflow.add_edge(START, "triage")
    workflow.add_conditional_edges("triage", route_based_on_triage, {...})
    
    return workflow.compile(store=store)
```

### Configuration and Execution

The agent requires configuration with user ID for memory namespace resolution:

```python
config = {"configurable": {"langgraph_user_id": "test_user"}}
inputs = {"email_input": email_data, "messages": []}

for output in agent.stream(inputs, config=config):
    # Process output
```

The `langgraph_user_id` in config:
- Resolves templated namespaces in memory tools
- Isolates memories per user
- Enables multi-tenant memory systems

**Sources:** [all_agents_tutorials/memory-agent-tutorial.ipynb:576-601](), [all_agents_tutorials/memory-agent-tutorial.ipynb:282-302](), [all_agents_tutorials/memory-agent-tutorial.ipynb:534]()

## Memory Lifecycle Example

The complete memory enhancement cycle:

```mermaid
sequenceDiagram
    participant User
    participant Agent
    participant EpisodicMem as Episodic Memory
    participant SemanticMem as Semantic Memory
    participant ProceduralMem as Procedural Memory
    
    Note over Agent: Initial Run with Base Prompts
    User->>Agent: Email about API docs
    Agent->>ProceduralMem: get('triage_prompt')
    ProceduralMem-->>Agent: initial_triage_prompt
    Agent->>EpisodicMem: search(query=email)
    EpisodicMem-->>Agent: []  (no examples yet)
    Agent->>Agent: Classify with base prompt
    Agent->>User: Generic response
    
    Note over User,ProceduralMem: Learning Phase
    User->>Agent: Feedback: "Recognize API docs as priority"
    Agent->>EpisodicMem: put('api_doc_example', {email, label})
    Agent->>ProceduralMem: get('triage_prompt', 'response_prompt')
    Agent->>Agent: optimize_prompts(feedback)
    Agent->>ProceduralMem: put('improved_triage_prompt')
    Agent->>ProceduralMem: put('improved_response_prompt')
    
    Note over Agent: Improved Run
    User->>Agent: Similar API docs email
    Agent->>ProceduralMem: get('triage_prompt')
    ProceduralMem-->>Agent: improved_triage_prompt
    Agent->>EpisodicMem: search(query=email)
    EpisodicMem-->>Agent: [api_doc_example]
    Agent->>Agent: Classify with improved prompt + example
    Agent->>SemanticMem: search_memory_tool("API preferences")
    SemanticMem-->>Agent: Retrieved context
    Agent->>User: Specific, contextual response
```

### Before and After Optimization

The tutorial demonstrates the improvement cycle:

**Before Optimization:**
- Uses `initial_response_prompt`: "You are a helpful assistant..."
- No episodic examples available
- Generic response: "How can I assist you today?"

**After Optimization:**
- Updated prompt includes: "...acknowledge the specific documentation issue mentioned..."
- Episodic memory contains API documentation example
- Improved response: "How can I assist you today? If you have any technical documentation inquiries or urgent topics to address, feel free to let me know!"

The procedural memory improvement persists across agent instances:
```python
# First agent with initial prompts
agent = create_email_agent(store)
agent.stream(inputs, config=config)

# Optimize based on feedback
optimize_prompts(feedback, config, store)

# New agent automatically uses improved prompts
new_agent = create_email_agent(store)  
new_agent.stream(inputs, config=config)  # Uses improved prompts
```

**Sources:** [all_agents_tutorials/memory-agent-tutorial.ipynb:648-688](), [all_agents_tutorials/memory-agent-tutorial.ipynb:657-668]()

## Key Implementation Patterns

### Memory Isolation

Each user's memories are completely isolated:
```python
namespace = ("email_assistant", config["configurable"]["langgraph_user_id"], memory_type)
```

### Type-Specific Access Patterns

| Memory Type | Write Pattern | Read Pattern | Search Capability |
|-------------|--------------|--------------|-------------------|
| **Episodic** | `store.put(namespace, key, example)` | `store.search(namespace, query)` | Vector similarity |
| **Semantic** | Via `manage_memory_tool` (LLM-driven) | Via `search_memory_tool` (LLM-driven) | Vector similarity |
| **Procedural** | `store.put(namespace, key, prompt)` | `store.get(namespace, key).value` | Direct key lookup |

### Fresh Agent Pattern

To ensure prompt updates take effect, create new agent instances:
```python
def create_email_agent(store):
    # Fresh response_agent created each time
    response_agent = create_react_agent(
        prompt=create_agent_prompt,  # Retrieves latest prompts
        store=store,
        model=llm
    )
    workflow.add_node("response_agent", response_agent)
    return workflow.compile(store=store)
```

This pattern ensures that procedural memory updates (prompt improvements) are immediately used by new agent instances.

**Sources:** [all_agents_tutorials/memory-agent-tutorial.ipynb:576-601]()

## Conclusion

The memory-enhanced agent architecture demonstrates three complementary memory systems:

- **Episodic Memory** enables few-shot learning from specific past interactions
- **Semantic Memory** provides a queryable knowledge base accessible during execution
- **Procedural Memory** allows the agent to learn and improve its own operational instructions

Together, these memory types create agents that learn from experience, maintain context across interactions, and continuously improve their performance through feedback. The implementation uses LangGraph's `InMemoryStore` for storage, LangMem for semantic memory tools, and prompt optimization for procedural learning.

**Sources:** [all_agents_tutorials/memory-agent-tutorial.ipynb:1-727]()

---

# Page: External Services Integration

# External Services Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [all_agents_tutorials/ClauseAI.ipynb](all_agents_tutorials/ClauseAI.ipynb)
- [all_agents_tutorials/car_buyer_agent_langgraph.ipynb](all_agents_tutorials/car_buyer_agent_langgraph.ipynb)
- [all_agents_tutorials/journalism_focused_ai_assistant_langgraph.ipynb](all_agents_tutorials/journalism_focused_ai_assistant_langgraph.ipynb)
- [all_agents_tutorials/mcp-tutorial.ipynb](all_agents_tutorials/mcp-tutorial.ipynb)
- [all_agents_tutorials/scripts/mcp_server.py](all_agents_tutorials/scripts/mcp_server.py)
- [data/ArticleAnalysis.md](data/ArticleAnalysis.md)
- [data/Sample AI Generated Article.pdf](data/Sample AI Generated Article.pdf)
- [images/Claude_Desktop_with_MCP.png](images/Claude_Desktop_with_MCP.png)
- [images/car_buyer_agent_langgraph.png](images/car_buyer_agent_langgraph.png)
- [images/customized_mcp_host.png](images/customized_mcp_host.png)
- [images/journalism_focused_ai_assistant_langgraph.png](images/journalism_focused_ai_assistant_langgraph.png)
- [images/mcp_architecture.png](images/mcp_architecture.png)
- [images/track_bitcoin_price_with_mcp.png](images/track_bitcoin_price_with_mcp.png)
- [images/track_crypto_market_data_with_mcp.png](images/track_crypto_market_data_with_mcp.png)

</details>



## Purpose and Scope

This document describes how agents in the repository integrate with external services including web search engines, vector databases, web automation tools, and third-party APIs. These integrations enable agents to access real-time data, perform web scraping, retrieve contextual information, and interact with external platforms beyond the capabilities of the LLM alone.

For information about agent frameworks that orchestrate these services, see [Agent Frameworks](#2). For memory systems that may use vector stores, see [Learning and Memory Systems](#8).

## Integration Architecture Overview

External services in this repository fall into four primary categories: search providers for information retrieval, vector stores for semantic search, web automation tools for dynamic content extraction, and domain-specific APIs for specialized data access. The integration patterns vary from direct API calls to protocol-based standardization through MCP.

```mermaid
graph TB
    subgraph "Agent Layer"
        CarBuyer["Car Buyer Agent<br/>(car_buyer_agent_langgraph.ipynb)"]
        Journalism["Journalism Assistant<br/>(journalism_focused_ai_assistant_langgraph.ipynb)"]
        ClauseAI["ClauseAI<br/>(ClauseAI.ipynb)"]
        MCPAgent["MCP-Enabled Agent<br/>(mcp-tutorial.ipynb)"]
    end
    
    subgraph "Search Services"
        DuckDuckGo["DuckDuckGo<br/>DDGS API"]
        Tavily["Tavily Search<br/>(mentioned)"]
    end
    
    subgraph "Vector Stores"
        Pinecone["Pinecone<br/>Vector Database"]
    end
    
    subgraph "Web Automation"
        Playwright["Playwright<br/>Browser Automation"]
        BeautifulSoup["BeautifulSoup<br/>HTML Parser"]
        WebLoader["WebBaseLoader<br/>Content Extraction"]
    end
    
    subgraph "Domain APIs"
        NewsAPI["NewsAPI<br/>(mentioned)"]
        CoinGecko["CoinGecko API<br/>Crypto Prices"]
    end
    
    subgraph "Standardization Layer"
        MCP["Model Context Protocol<br/>FastMCP Server"]
    end
    
    CarBuyer --> Playwright
    CarBuyer --> DuckDuckGo
    CarBuyer --> BeautifulSoup
    
    Journalism --> DuckDuckGo
    Journalism --> WebLoader
    Journalism --> BeautifulSoup
    
    ClauseAI --> Pinecone
    
    MCPAgent --> MCP
    MCP --> CoinGecko
    
    style MCP fill:#e1ffe1
```

**Sources**: [all_agents_tutorials/car_buyer_agent_langgraph.ipynb:80-135](), [all_agents_tutorials/journalism_focused_ai_assistant_langgraph.ipynb:92-136](), [all_agents_tutorials/ClauseAI.ipynb:73-143](), [all_agents_tutorials/mcp-tutorial.ipynb](), [all_agents_tutorials/scripts/mcp_server.py:1-65]()

## Web Search Integration

### DuckDuckGo Search

DuckDuckGo is the primary search provider used across multiple agents. The integration uses the `duckduckgo-search` package which provides the `DDGS` class for programmatic search access.

#### Implementation Pattern

```mermaid
graph LR
    Agent["Agent Node"] --> SearchFunc["search_ddg()"]
    SearchFunc --> DDGS["DDGS.text()"]
    DDGS --> Results["Search Results<br/>List[Dict]"]
    Results --> Summarize["summarize_article()"]
    Summarize --> Agent
```

**Key Components**:
- **DDGS Client**: Instantiated as `ddgs = DDGS()` at module level
- **Caching**: Uses `@lru_cache` decorator to avoid redundant searches
- **Error Handling**: Implements retry logic with 5-second delays on timeout
- **Result Format**: Returns list of dictionaries with `title`, `href`, `body` fields

#### Code Implementation

The journalism assistant implements a cached search function with error handling:

[all_agents_tutorials/journalism_focused_ai_assistant_langgraph.ipynb:536-563]()

```python
@lru_cache
def search_ddg(keywords: str, max_results: int = 1):
    try:
        text_results = ddgs.text(keywords=keywords, max_results=max_results)
    except Exception as e:
        print("Keywords", keywords)
        print("Error: ", str(e))
        time.sleep(5)
        try:
            text_results = ddgs.text(keywords=keywords, max_results=max_results)
        except Exception as e:
            print("Error: ", str(e))
            return [{}]
    return text_results
```

The car buyer agent uses DuckDuckGo search as an optional tool, importing it as:

[all_agents_tutorials/car_buyer_agent_langgraph.ipynb:158]()

```python
from langchain.tools import DuckDuckGoSearchResults
```

**Sources**: [all_agents_tutorials/journalism_focused_ai_assistant_langgraph.ipynb:536-595](), [all_agents_tutorials/car_buyer_agent_langgraph.ipynb:80-135]()

### Search and Summarization Pipeline

The journalism assistant combines search with content extraction and summarization:

```mermaid
sequenceDiagram
    participant Agent
    participant search_ddg
    participant WebLoader
    participant BeautifulSoup
    participant LLM
    
    Agent->>search_ddg: keywords, max_results
    search_ddg->>search_ddg: Check @lru_cache
    search_ddg-->>Agent: [{href, title, body}]
    
    loop For each result
        Agent->>WebLoader: result['href']
        WebLoader-->>Agent: HTML content
        Agent->>BeautifulSoup: Extract <p> tags
        BeautifulSoup-->>Agent: Clean text
        Agent->>LLM: Summarize text
        LLM-->>Agent: Summary
    end
```

[all_agents_tutorials/journalism_focused_ai_assistant_langgraph.ipynb:566-595]()

**Sources**: [all_agents_tutorials/journalism_focused_ai_assistant_langgraph.ipynb:566-595]()

### Tavily Search

While Tavily is mentioned in the repository diagrams as an alternative search provider, it is not actively implemented in the current codebase. Tavily would follow a similar integration pattern to DuckDuckGo but typically requires an API key.

**Sources**: Repository diagrams (Diagram 2 and 4 from context)

## Vector Store Integration

### Pinecone Vector Database

Pinecone is used in the ClauseAI contract analysis system for semantic clause retrieval. The integration enables similarity-based search over contract clauses indexed by type, jurisdiction, and other metadata.

#### Architecture

```mermaid
graph TB
    subgraph "ClauseAI System"
        ClauseRetriever["ClauseRetriever<br/>Class"]
        Index["Pinecone Index<br/>'contract-clauses'"]
        VectorStore["Pinecone VectorStore<br/>LangChain Wrapper"]
    end
    
    subgraph "Data Flow"
        JSON["clauses.json<br/>Contract Templates"]
        Embed["OpenAIEmbeddings"]
        Query["Query Vector"]
    end
    
    JSON --> ClauseRetriever
    ClauseRetriever --> Embed
    Embed --> Index
    Query --> VectorStore
    VectorStore --> Index
    Index --> Results["Formatted Results<br/>List[Dict]"]
    
    ClauseRetriever -.contains.-> VectorStore
```

**Sources**: [all_agents_tutorials/ClauseAI.ipynb:159-320]()

#### ClauseRetriever Implementation

The `ClauseRetriever` class manages Pinecone initialization and query operations:

**Key Methods**:

| Method | Purpose | Returns |
|--------|---------|---------|
| `__init__(json_file_path)` | Initialize Pinecone client and index clauses | None |
| `_load_clauses(json_file_path)` | Load contract templates from JSON | None |
| `_index_contract_clauses(contract_data)` | Batch upsert clause embeddings | None |
| `get_clauses_by_contract_type(contract_type, jurisdiction, k)` | Retrieve clauses by filters | `List[Dict]` |
| `search_clauses(query, contract_type, jurisdiction, k)` | Semantic similarity search | `List[Dict]` |

**Initialization Pattern**:

[all_agents_tutorials/ClauseAI.ipynb:174-190]()

```python
def __init__(self, json_file_path: Optional[str] = None):
    self.pc = Pinecone(api_key=os.environ.get("PINECONE_API_KEY"))
    self.index_name = "contract-clauses"
    self.embeddings = OpenAIEmbeddings()
    self.index = self.pc.Index(self.index_name)
    
    self.vectorstore = Pinecone(
        index=self.index,
        embedding=self.embeddings,
        text_key="text"
    )
```

**Indexing Pattern**:

The indexing process creates embeddings for each clause with rich metadata:

[all_agents_tutorials/ClauseAI.ipynb:205-247]()

```python
def _index_contract_clauses(self, contract_data: Dict):
    contract_type = contract_data["contract_type"]
    vectors_to_upsert = []
    
    for clause in contract_data["clauses"]:
        clause_text = f"""
        Contract Type: {contract_type}
        Clause Title: {clause['clause_title']}
        
        {clause['clause_text']}
        """
        
        metadata = {
            "contract_type": contract_type,
            "clause_title": clause["clause_title"],
            "jurisdiction": clause["metadata"]["jurisdiction"],
            "version": clause["metadata"]["version"],
            "last_updated": clause["metadata"]["last_updated"],
            "text": clause_text
        }
        
        vector = self.embeddings.embed_query(clause_text)
        
        vectors_to_upsert.append({
            "id": f"{contract_type}-{clause['clause_title']}".lower().replace(" ", "-"),
            "values": vector,
            "metadata": metadata
        })
        
        if len(vectors_to_upsert) >= 100:
            self.index.upsert(vectors=vectors_to_upsert)
            vectors_to_upsert = []
```

**Query Pattern**:

[all_agents_tutorials/ClauseAI.ipynb:284-318]()

The search methods support filtered semantic search:

```python
def search_clauses(self, query: str, contract_type: Optional[str] = None,
                  jurisdiction: Optional[str] = None, k: int = 5) -> List[Dict]:
    filter_dict = {}
    if contract_type:
        filter_dict["contract_type"] = contract_type
    if jurisdiction:
        filter_dict["jurisdiction"] = jurisdiction
    
    query_vector = self.embeddings.embed_query(query)
    
    results = self.index.query(
        vector=query_vector,
        top_k=k,
        filter=filter_dict if filter_dict else None,
        include_values=True,
        include_metadata=True
    )
    
    formatted_results = []
    for match in results['matches']:
        formatted_results.append({
            "clause_title": match['metadata']["clause_title"],
            "clause_text": match['metadata']["text"],
            "metadata": match['metadata'],
            "relevance_score": match['score']
        })
    
    return formatted_results
```

**Sources**: [all_agents_tutorials/ClauseAI.ipynb:174-320]()

## Web Automation and Scraping

### Playwright Integration

Playwright provides browser automation capabilities for the Car Buyer Agent, enabling dynamic content loading and JavaScript execution. The implementation uses `patchright`, a patched version of Playwright designed to avoid detection by anti-bot systems.

#### Browser Automation Architecture

```mermaid
graph TB
    subgraph "AutotraderInterface"
        Init["__init__()"]
        Crawl["crawl()"]
        CrawlListing["crawl_listing()"]
    end
    
    subgraph "Playwright Operations"
        Launch["playwright.chromium.launch()"]
        Context["browser.new_context()"]
        Page["context.new_page()"]
        Navigate["page.goto()"]
        Scroll["scroll_to_bottom()"]
        Content["page.content()"]
    end
    
    subgraph "Content Processing"
        LXML["lxml.html.fromstring()"]
        XPath["tree.xpath()"]
        Extract["Extract car data"]
    end
    
    Crawl --> Launch
    Launch --> Context
    Context --> Page
    Page --> Navigate
    Navigate --> Scroll
    Scroll --> Content
    Content --> LXML
    LXML --> XPath
    XPath --> Extract
    Extract --> Results["List[Dict[str, str]]"]
```

**Sources**: [all_agents_tutorials/car_buyer_agent_langgraph.ipynb:217-432]()

#### Browser Configuration

[all_agents_tutorials/car_buyer_agent_langgraph.ipynb:286-306]()

The browser is launched with specific anti-detection configurations:

```python
browser = await playwright.chromium.launch(
    headless=True,
    args=[
        "--no-sandbox",
        "--disable-setuid-sandbox",
        "--disable-dev-shm-usage",
        "--disable-extensions",
        "--disable-gpu"
    ]
)

context = await browser.new_context(
    user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36',
    viewport={"width": 1920, "height": 1080},
    locale="en-US",
    timezone_id="America/New_York",
)
```

#### Resource Blocking

To improve performance, unnecessary resources like images are blocked:

[all_agents_tutorials/car_buyer_agent_langgraph.ipynb:242-246]()

```python
async def block_unnecessary_resources(route):
    if route.request.resource_type in ["image"]:
        await route.abort()
    else:
        await route.continue_()
```

#### Dynamic Content Loading

The `scroll_to_bottom` function ensures all dynamic content is loaded:

[all_agents_tutorials/car_buyer_agent_langgraph.ipynb:217-240]()

```python
async def scroll_to_bottom(page, scroll_delay=0.1):
    print("Scrolling through the page...")
    scroll_size = 2160
    next_scroll = scroll_size
    
    for i in range(3):
        await page.evaluate(f"window.scrollTo(0, {next_scroll})")
        next_scroll += scroll_size
        await asyncio.sleep(scroll_delay)
    
    print("Finished scrolling through the page.")
```

**Sources**: [all_agents_tutorials/car_buyer_agent_langgraph.ipynb:217-432]()

### HTML Parsing with BeautifulSoup

Both the Car Buyer Agent and Journalism Assistant use BeautifulSoup and lxml for HTML parsing and content extraction.

#### Journalism Assistant Pattern

[all_agents_tutorials/journalism_focused_ai_assistant_langgraph.ipynb:574-584]()

```python
loader = WebBaseLoader([str(result['href'])])
html_content = str(loader.scrape())
bs_transformer = BeautifulSoupTransformer()

html_transform = bs_transformer.remove_unwanted_tags(
    html_content, ["script", "style", "noscript"]
)
html_transform = bs_transformer.extract_tags(
    html_transform, ["p"], remove_comments=True
)
html_transform = bs_transformer.remove_unnecessary_lines(html_transform)
```

#### Car Buyer Agent XPath Pattern

[all_agents_tutorials/car_buyer_agent_langgraph.ipynb:326-356]()

The Car Buyer Agent uses lxml's XPath for structured data extraction:

```python
tree = html.fromstring(page_content)
listings_elements = tree.xpath('//div[@data-cmp="inventoryListing"]')

for listing in listings_elements:
    car_data = {}
    car_data['title'] = listing.xpath('.//h2[@data-cmp="subheading"]/text()')
    car_data['mileage'] = listing.xpath('.//div[@data-cmp="mileageSpecification"]/text()')
    car_data['price'] = listing.xpath('.//div[@data-cmp="firstPrice"]/text()')
    car_data['dealer'] = listing.xpath('.//div[@class="text-subdued"]/text()')
    car_data['phone'] = listing.xpath('.//span[@data-cmp="phoneNumber"]/text()')
    car_data['url'] = listing.xpath('.//a[@data-cmp="link"]/@href')
    car_data['image'] = listing.xpath('.//img[@data-cmp="inventoryImage"]/@src')
    
    # Clean up extracted data
    car_data = {key: (val[0].strip() if val else None) for key, val in car_data.items()}
```

**Sources**: [all_agents_tutorials/car_buyer_agent_langgraph.ipynb:326-368](), [all_agents_tutorials/journalism_focused_ai_assistant_langgraph.ipynb:574-584]()

## Domain-Specific API Integration

### CoinGecko API (via MCP)

The MCP tutorial demonstrates integration with the CoinGecko cryptocurrency API as an example of domain-specific API integration through the Model Context Protocol.

#### MCP Server Implementation

```mermaid
graph LR
    subgraph "MCP Server (mcp_server.py)"
        FastMCP["FastMCP<br/>'crypto_price_tracker'"]
        Tool["@mcp.tool()<br/>get_crypto_price()"]
        HTTPClient["httpx.AsyncClient"]
    end
    
    subgraph "External Service"
        CoinGecko["CoinGecko API<br/>api.coingecko.com/api/v3"]
    end
    
    subgraph "Client"
        ClaudeDesktop["Claude Desktop"]
        CustomAgent["Custom MCP Host"]
    end
    
    ClaudeDesktop --> FastMCP
    CustomAgent --> FastMCP
    FastMCP --> Tool
    Tool --> HTTPClient
    HTTPClient --> CoinGecko
    CoinGecko --> HTTPClient
    HTTPClient --> Tool
    Tool --> FastMCP
```

**Sources**: [all_agents_tutorials/scripts/mcp_server.py:1-65]()

#### Tool Registration Pattern

[all_agents_tutorials/scripts/mcp_server.py:18-59]()

The MCP server registers tools using decorators:

```python
COINGECKO_BASE_URL = "https://api.coingecko.com/api/v3"
mcp = FastMCP("crypto_price_tracker")

@mcp.tool()
async def get_crypto_price(crypto_id: str, currency: str = "usd") -> str:
    """
    Get the current price of a cryptocurrency in a specified currency.
    
    Parameters:
    - crypto_id: The ID of the cryptocurrency (e.g., 'bitcoin', 'ethereum')
    - currency: The currency to display the price in (default: 'usd')
    
    Returns:
    - Current price information as a formatted string
    """
    url = f"{COINGECKO_BASE_URL}/simple/price"
    params = {
        "ids": crypto_id,
        "vs_currencies": currency
    }
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(url, params=params)
            response.raise_for_status()
            
            data = response.json()
            
            if crypto_id not in data:
                return f"Cryptocurrency '{crypto_id}' not found."
            
            price = data[crypto_id][currency]
            return f"The current price of {crypto_id} is {price} {currency.upper()}"
            
    except httpx.HTTPStatusError as e:
        return f"API Error: {e.response.status_code} - {e.response.text}"
    except Exception as e:
        return f"Error fetching price data: {str(e)}"
```

**Sources**: [all_agents_tutorials/scripts/mcp_server.py:1-65]()

### NewsAPI

While NewsAPI is mentioned in the repository diagrams as a service for article retrieval, it is not actively implemented in the current codebase. Integration would follow a similar pattern to the CoinGecko API with API key authentication and request/response handling.

**Sources**: Repository diagrams (Diagram 2 from context)

## Model Context Protocol (MCP)

MCP provides a standardized protocol for connecting AI applications with external services. It eliminates the need for custom integrations by defining a common interface for tool registration, discovery, and execution.

### MCP Architecture Components

```mermaid
graph TB
    subgraph "MCP Client Side"
        ClaudeApp["Claude Desktop<br/>config: claude_desktop_config.json"]
        CustomHost["Custom MCP Host<br/>(mcp-tutorial.ipynb)"]
        MCPClient["MCP Client<br/>ClientSession"]
    end
    
    subgraph "Transport Layer"
        StdIO["stdio Transport"]
    end
    
    subgraph "MCP Server Side"
        FastMCPServer["FastMCP Server<br/>(mcp_server.py)"]
        ToolRegistry["Tool Registry<br/>@mcp.tool()"]
        ToolImpl["Tool Implementation<br/>get_crypto_price()"]
    end
    
    subgraph "External Services"
        API["External APIs<br/>CoinGecko, etc."]
    end
    
    ClaudeApp --> StdIO
    CustomHost --> MCPClient
    MCPClient --> StdIO
    StdIO --> FastMCPServer
    FastMCPServer --> ToolRegistry
    ToolRegistry --> ToolImpl
    ToolImpl --> API
```

**Sources**: [all_agents_tutorials/mcp-tutorial.ipynb](), [all_agents_tutorials/scripts/mcp_server.py:1-65]()

### FastMCP Server Configuration

The FastMCP framework simplifies MCP server creation:

[all_agents_tutorials/scripts/mcp_server.py:1-16]()

```python
import httpx
from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

load_dotenv()

COINGECKO_BASE_URL = "https://api.coingecko.com/api/v3"

# Create MCP server with descriptive name
mcp = FastMCP("crypto_price_tracker")

# Tools are registered using @mcp.tool() decorator
# Server runs with: mcp.run()
```

### Claude Desktop Integration

To use an MCP server with Claude Desktop, configuration is added to `claude_desktop_config.json`:

| Field | Purpose | Example |
|-------|---------|---------|
| `mcpServers` | Object containing server definitions | `{}` |
| Server name key | Identifies the MCP server | `"crypto-tracker"` |
| `command` | Executable to run server | `"python"` |
| `args` | Arguments to pass | `["path/to/mcp_server.py"]` |
| `env` | Environment variables | `{"API_KEY": "..."}` |

**Configuration Example**:

```json
{
  "mcpServers": {
    "crypto-tracker": {
      "command": "python",
      "args": ["/path/to/scripts/mcp_server.py"]
    }
  }
}
```

**Sources**: [all_agents_tutorials/mcp-tutorial.ipynb]()

### Custom MCP Client Implementation

The MCP tutorial demonstrates building a custom client that can interact with MCP servers:

```mermaid
sequenceDiagram
    participant Agent
    participant ClientSession
    participant StdIO
    participant MCPServer
    participant API
    
    Agent->>ClientSession: initialize()
    ClientSession->>StdIO: stdio_client()
    StdIO->>MCPServer: Connect
    Agent->>ClientSession: list_tools()
    MCPServer-->>ClientSession: Available tools
    Agent->>ClientSession: call_tool(name, arguments)
    ClientSession->>StdIO: Tool request
    StdIO->>MCPServer: Execute tool
    MCPServer->>API: HTTP request
    API-->>MCPServer: API response
    MCPServer-->>StdIO: Tool result
    StdIO-->>ClientSession: Result
    ClientSession-->>Agent: Formatted response
```

**Sources**: [all_agents_tutorials/mcp-tutorial.ipynb]()

## Integration Patterns Summary

| Service Type | Examples | Connection Method | Primary Use Cases |
|--------------|----------|-------------------|-------------------|
| Web Search | DuckDuckGo, Tavily | Direct API via Python package | Information retrieval, fact-checking |
| Vector Store | Pinecone | API with LangChain wrapper | Semantic search, clause retrieval |
| Web Automation | Playwright, Patchright | Browser automation library | Dynamic content scraping |
| HTML Parsing | BeautifulSoup, lxml | Python parsing libraries | Content extraction, data cleaning |
| Domain APIs | CoinGecko, NewsAPI | HTTP requests via httpx/requests | Specialized data access |
| Protocol Layer | MCP (FastMCP) | Standardized tool protocol | Unified external service access |

### Common Integration Elements

All external service integrations in the repository share these characteristics:

1. **Environment Configuration**: API keys and credentials loaded via `python-dotenv`
2. **Error Handling**: Try-except blocks with retry logic for transient failures
3. **Async Support**: Many integrations use `async/await` for non-blocking I/O
4. **Result Formatting**: Services return structured data (typically `List[Dict]`) for LLM consumption
5. **Caching**: Strategic use of `@lru_cache` to reduce redundant API calls

**Sources**: [all_agents_tutorials/car_buyer_agent_langgraph.ipynb:550-576](), [all_agents_tutorials/journalism_focused_ai_assistant_langgraph.ipynb:106-136](), [all_agents_tutorials/ClauseAI.ipynb:122-143](), [all_agents_tutorials/scripts/mcp_server.py:1-65]()

---

# Page: Contributing Guide

# Contributing Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This guide documents the technical requirements and workflow for contributing to the GenAI Agents repository, including notebook structure standards, file organization, and code quality requirements.

## Community Participation

The repository maintains an active Discord community for discussing agent implementations, framework patterns, and technical challenges.

### Discord Server Access

Join the community at: `https://discord.gg/cA6Aa4uyDX`

Contributors use the Discord server to:
- Discuss agent implementation approaches
- Request feedback on pull requests
- Collaborate on complex multi-agent patterns
- Share framework-specific knowledge (LangGraph, AutoGen, PydanticAI, MCP)

Sources: [CONTRIBUTING.md:5-11]()
</thinking>

## Contribution Workflow

The standard contribution process follows this pattern:

```mermaid
graph TD
    A["Fork Repository"] --> B["Create Branch from main"]
    B --> C["Implement in all_agents_tutorials/"]
    C --> D["Update README.md"]
    D --> E["Update README Table"]
    E --> F["Test Notebook Execution"]
    F --> G["Clear Cell Outputs"]
    G --> H["Commit Changes"]
    H --> I["Sync with main Branch"]
    I --> J["Submit Pull Request"]
```

Sources: [CONTRIBUTING.md:30-39]()

## Contribution Types

| Type | Scope | Examples |
|------|-------|----------|
| New Agent Notebooks | Add implementations in `all_agents_tutorials/` | Novel workflow patterns, framework tutorials, specialized agents |
| Notebook Enhancements | Improve existing `.ipynb` files | Add comparison metrics, enhance explanations, update deprecated APIs |
| Bug Fixes | Code or documentation corrections | Fix broken imports, correct cell execution order, update framework versions |
| Documentation | Markdown content improvements | README updates, code comments, architecture explanations |
| Issue Reports | GitHub Issues or Discord discussions | Bug reports, feature requests, implementation questions |

Sources: [CONTRIBUTING.md:13-24]()

## File Organization Requirements

### Repository Structure

New agent implementations must follow the established directory structure:

```mermaid
graph TD
    Root["GenAI_Agents/"] --> Tutorials["all_agents_tutorials/"]
    Root --> Images["images/"]
    Root --> README["README.md"]
    Root --> Contributing["CONTRIBUTING.md"]
    
    Tutorials --> Notebook1["simple_conversational_agent.ipynb"]
    Tutorials --> Notebook2["car_buyer_agent.ipynb"]
    Tutorials --> NotebookN["your_new_agent.ipynb"]
    
    Images --> SVG1["simple-conversational-agent.svg"]
    Images --> SVG2["car-buyer-agent.svg"]
    Images --> SVGN["your-new-agent.svg"]
    
    NotebookN -.references.-> SVGN
```

Sources: [CONTRIBUTING.md:41-77]()

### Issue Reporting

For bugs or feature requests:
1. Create GitHub Issue with reproduction steps and environment details
2. Discuss in Discord `#issues` or `#feature-requests` channels for community input

Sources: [CONTRIBUTING.md:26-28]()

## Adding New Agent Implementations

### Implementation Checklist

```mermaid
graph TD
    A["Create .ipynb in all_agents_tutorials/"] --> B["Add Architecture Diagram"]
    B --> C["Update README.md Section"]
    C --> D["Update README.md Table"]
    D --> E["Renumber Subsequent Entries"]
    E --> F["Test Notebook Execution"]
    F --> G["Clear Outputs"]
    G --> H["Submit PR"]
```

Sources: [CONTRIBUTING.md:41-77]()

### README.md Updates

#### List Format

Add your agent to README.md using this exact format:

```markdown
### [Number]. [Your Agent Name 🏷️](https://github.com/NirDiamant/GenAI_Agents/blob/main/all_agents_tutorials/your_file_name.ipynb)
```

**Example**:
```markdown
### 15. [Smart Product Buyer AI Agent 🛒](https://github.com/NirDiamant/GenAI_Agents/blob/main/all_agents_tutorials/car_buyer_agent.ipynb)
```

Sources: [CONTRIBUTING.md:46-55]()

#### Table Format

Add a row to the README.md table with these columns:

| Column | Content | Example |
|--------|---------|---------|
| Number | Sequential number | `15` |
| Category | Emoji + category label | `🌟 **Advanced**` |
| Agent Name | Linked notebook name | `[Smart Product Buyer AI Agent](all_agents_tutorials/car_buyer_agent.ipynb)` |
| Framework | Primary framework used | `LangGraph` |
| Key Features | Comma-separated capabilities | `Web scraping, filter building, product comparison` |

**Table Entry Example**:
```markdown
| 15 | 🌟 **Advanced** | [Smart Product Buyer AI Agent](all_agents_tutorials/car_buyer_agent.ipynb) | LangGraph | Web scraping, filter building, product comparison |
```

After adding your entry, **increment all subsequent agent numbers** in both the list and table.

Sources: [CONTRIBUTING.md:56-77]()

### Category Classification

| Category | Emoji | Criteria | Examples |
|----------|-------|----------|----------|
| Beginner | 🌱 | Basic LLM calls, simple tool use, <100 lines | `simple_conversational_agent.ipynb` |
| Intermediate | 🌿 | State management, multi-step workflows | `data_analysis_agent.ipynb` |
| Advanced | 🌟 | Complex state machines, external APIs | `car_buyer_agent.ipynb`, `contract_analysis_agent.ipynb` |
| Expert | 🚀 | Multi-agent systems, custom frameworks | `research_team_autogen.ipynb` |
| Framework Tutorial | 📚 | Framework-specific patterns | `langgraph_tutorial.ipynb`, `pydanticai_tutorial.ipynb` |

Sources: [CONTRIBUTING.md:46-77]()

## Notebook Structure Requirements

All `.ipynb` files in `all_agents_tutorials/` must follow this structure:

### Required Sections

| Section | Content | Purpose |
|---------|---------|---------|
| **1. Title and Overview** | Agent name, brief description (2-3 sentences) | Quick understanding of agent purpose |
| **2. Detailed Explanation** | Motivation, key components, architecture, benefits | Technical context and design rationale |
| **3. Visual Representation** | Mermaid diagram as SVG in `images/` folder | Architecture visualization |
| **4. Required Packages** | All `!pip install` commands | Reproducible environment |
| **5. Implementation** | Step-by-step Python code with markdown explanations | Functional agent code |
| **6. Usage Example** | Practical demonstration with sample inputs/outputs | Working implementation proof |
| **7. Comparison** | Qualitative/quantitative comparison with similar agents | Demonstrates improvement or differentiation |
| **8. Additional Considerations** | Limitations, improvements, use cases | Production readiness discussion |
| **9. References** | Citations, documentation links | Attribution and further reading |

Sources: [CONTRIBUTING.md:79-117]()

### Architecture Diagram Workflow

Create visual representations using this process:

```mermaid
graph LR
    A["Design with Mermaid Syntax"] --> B["Test in mermaid.live"]
    B --> C["Generate SVG"]
    C --> D["Save to images/"]
    D --> E["Reference in Notebook"]
    
    E --> F["Markdown Cell:<br/>![Agent Name]../images/agent-name.svg"]
```

**Diagram Creation Steps**:
1. Write Mermaid `graph TD` or `graph LR` syntax
2. Validate at `https://mermaid.live/`
3. Download SVG from Actions tab
4. Save to `images/` folder with descriptive name (e.g., `car-buyer-workflow.svg`)
5. Reference in notebook: `![Car Buyer Workflow](../images/car-buyer-workflow.svg)`

Sources: [CONTRIBUTING.md:87-100]()

### Package Installation Format

Place all dependency installations at the start of the implementation section:

```python
# Required packages
!pip install langchain==0.1.0
!pip install langgraph==0.0.20
!pip install openai==1.10.0
!pip install playwright==1.40.0
```

**Requirements**:
- Include version numbers for reproducibility
- Group related packages together
- Add comments explaining package purposes for complex dependencies

Sources: [CONTRIBUTING.md:102-106]()

## Notebook Best Practices

### Cell Organization

Each code cell in your notebook must follow this pattern:

```mermaid
graph TD
    A["Markdown Cell:<br/>## Section Title"] --> B["Markdown Cell:<br/>Brief explanation"]
    B --> C["Code Cell:<br/>Implementation"]
    C --> D["Clear Output Before Commit"]
    D --> E["Next Markdown Cell"]
```

**Requirements**:

| Practice | Implementation | Rationale |
|----------|----------------|-----------|
| **Markdown Headers** | Every code section preceded by `##` or `###` header | Enables quick navigation |
| **Code Cell Descriptions** | Markdown cell explaining what the code does before each code cell | Documents intent |
| **Output Clearing** | Run "Clear All Outputs" before committing `.ipynb` | Reduces file size, avoids stale results |
| **Consistent Formatting** | Use Black formatter settings, 4-space indents | Code consistency across repository |

Sources: [CONTRIBUTING.md:118-126]()

### Code Cell Example Structure

```markdown
## Define Agent State

The state object tracks conversation history and current filter criteria.
```

```python
from typing import TypedDict, List

class AgentState(TypedDict):
    """State for car buyer agent workflow."""
    messages: List[str]
    filters: dict
    listings: List[dict]
```

```markdown
## Initialize LangGraph Workflow

Create StateGraph with nodes for filtering, searching, and comparison.
```

Sources: [CONTRIBUTING.md:118-126]()

## Code Quality Standards

### Documentation Requirements

All functions and classes must include docstrings:

```python
def process_listings(state: AgentState) -> AgentState:
    """
    Filter product listings based on user criteria.
    
    Args:
        state: Current agent state containing filters and raw listings
        
    Returns:
        Updated state with filtered listings
        
    Example:
        >>> state = {"filters": {"price": 30000}, "listings": [...]}
        >>> process_listings(state)
        {"filters": {...}, "listings": [filtered_results]}
    """
    # Implementation
    pass
```

Sources: [CONTRIBUTING.md:128-136]()

### Code Quality Checklist

```mermaid
graph TD
    A["Code Implementation"] --> B["Add Docstrings"]
    B --> C["Add Inline Comments"]
    C --> D["Format with Black/autopep8"]
    D --> E["LLM Review Optional"]
    E --> F["Manual Review"]
    F --> G["Ready for PR"]
```

| Requirement | Standard | Tools |
|-------------|----------|-------|
| **Function Documentation** | Google-style docstrings for all functions and classes | Python docstring conventions |
| **Inline Comments** | Explain complex logic, not obvious code | `# Comment format` |
| **Code Formatting** | PEP 8 compliance, 4-space indentation | Black, autopep8, or similar |
| **Variable Names** | Descriptive, snake_case for Python | `user_query`, not `uq` |
| **Type Hints** | Include for function signatures | `def func(param: str) -> dict:` |
| **LLM Review** | Optional pass through GPT-4/Claude for readability suggestions | Claude, GPT-4o |

Sources: [CONTRIBUTING.md:128-136]()

### Example: Well-Documented Function

```python
from typing import List, Dict, Optional
from langchain.schema import BaseMessage

def build_filter_query(
    messages: List[BaseMessage], 
    previous_filters: Optional[Dict] = None
) -> Dict[str, any]:
    """
    Extract filter criteria from conversation messages.
    
    Analyzes user messages to identify product requirements
    (price range, features, location) and combines them with
    existing filters.
    
    Args:
        messages: Conversation history as LangChain messages
        previous_filters: Existing filter dict to merge with
        
    Returns:
        Dictionary with filter keys:
            - price_min: int
            - price_max: int
            - features: List[str]
            - location: str
            
    Example:
        >>> messages = [HumanMessage(content="Find cars under $30k")]
        >>> build_filter_query(messages)
        {"price_max": 30000, "features": [], "location": None}
    """
    filters = previous_filters or {}
    
    # Extract price constraints from messages
    latest_message = messages[-1].content.lower()
    if "under" in latest_message:
        # Parse price from natural language
        price = extract_price(latest_message)
        filters["price_max"] = price
    
    return filters
```

Sources: [CONTRIBUTING.md:128-136]()

## Pull Request Process

### Pre-Submission Checklist

Before submitting your PR:

```mermaid
graph TD
    A["Local Testing"] --> B["Notebook Executes Successfully"]
    B --> C["All Outputs Cleared"]
    C --> D["README.md Updated"]
    D --> E["Diagram SVG in images/"]
    E --> F["Code Documented"]
    F --> G["Sync with main Branch"]
    G --> H["Submit PR"]
    
    H --> I["PR Review"]
    I --> J["Address Feedback"]
    J --> K["Approved & Merged"]
```

**Verification Steps**:
1. Execute entire notebook from top to bottom in fresh kernel
2. Verify all cells run without errors
3. Clear all cell outputs: `Cell > All Output > Clear`
4. Confirm README.md list and table updated with correct numbering
5. Verify SVG diagram displays correctly in notebook
6. Check all functions have docstrings
7. Sync branch with latest `main`: `git pull origin main`
8. Push to your fork and open PR

Sources: [CONTRIBUTING.md:30-39]()

### PR Description Template

Include in your pull request:

```markdown
## Agent Name: [Your Agent Name]

### Category: [Beginner/Intermediate/Advanced/Expert/Framework Tutorial]

### Framework: [LangGraph/PydanticAI/AutoGen/MCP/LangChain]

### Key Features:
- Feature 1
- Feature 2
- Feature 3

### Changes:
- [ ] New notebook in all_agents_tutorials/
- [ ] README.md list updated
- [ ] README.md table updated
- [ ] Architecture diagram added to images/
- [ ] All cells execute successfully
- [ ] Outputs cleared

### Testing:
Describe how you tested the notebook and any sample outputs.
```

Sources: [CONTRIBUTING.md:30-39]()

## Final Notes

The GenAI Agents repository aims to be the world's most comprehensive resource for Generative AI Agent implementations. Your contributions help expand this knowledge base and push the boundaries of GenAI agent technology.

If you have questions at any stage of the contribution process, don't hesitate to reach out through the Discord community.

Sources: [CONTRIBUTING.md:141-147]()