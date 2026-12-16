<!-- source: DeepWiki mcp.deepwiki.com · repo Shubhamsaboo/awesome-llm-apps · page 12 Implementation Patterns · fetched 2026-11-19 -->

# Implementation Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/README.md](advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/README.md)
- [advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/requirements.txt](advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/requirements.txt)
- [advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/research_planner_executor_agent.py](advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/research_planner_executor_agent.py)
- [mcp_ai_agents/ai_travel_planner_mcp_agent_team/README.md](mcp_ai_agents/ai_travel_planner_mcp_agent_team/README.md)
- [mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py](mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py)
- [mcp_ai_agents/ai_travel_planner_mcp_agent_team/requirements.txt](mcp_ai_agents/ai_travel_planner_mcp_agent_team/requirements.txt)
- [mcp_ai_agents/github_mcp_agent/README.md](mcp_ai_agents/github_mcp_agent/README.md)
- [mcp_ai_agents/github_mcp_agent/github_agent.py](mcp_ai_agents/github_mcp_agent/github_agent.py)
- [mcp_ai_agents/github_mcp_agent/requirements.txt](mcp_ai_agents/github_mcp_agent/requirements.txt)

</details>



## Purpose and Scope

This page documents common implementation patterns, architectural decisions, and best practices observed across the awesome-llm-apps repository. It provides a technical overview of how different frameworks, tools, and APIs are integrated to build LLM applications. For specific deep-dives, see:
- [Agno Framework Usage](#12.1) for agent orchestration patterns.
- [LangChain and LangGraph Integration](#12.2) for RAG chains and workflows.
- [MCP Protocol Integration](#12.3) for standardized tool integration.
- [Vector Database Patterns](#12.4) for retrieval infrastructure.
- [Streamlit UI Development](#12.5) for user interface patterns.
- [Google ADK Agent Patterns](#12.6) for production-grade agent lifecycles.

## Framework Ecosystem Overview

The repository demonstrates four primary architectural approaches: agent-based applications using Agno, RAG pipelines using LangChain/LangGraph, production agents using Google ADK, and standardized tool systems using MCP.

```mermaid
graph TB
    subgraph "Agent Applications (Agno)"
        AgnoAgent["Agent<br/>(agno.agent.Agent)"]
        AgnoTools["Tool Integration<br/>MCPTools/MultiMCPTools"]
        AgnoMemory["SqliteDb<br/>(agno.db.sqlite)"]
        AgnoModel["OpenAIChat/ChatModel<br/>(agno.models)"]
        
        AgnoAgent --> AgnoTools
        AgnoAgent --> AgnoMemory
        AgnoAgent --> AgnoModel
    end
    
    subgraph "RAG Applications (LangChain)"
        LCRetriever["Retriever<br/>(vectorstore.as_retriever)"]
        LCChain["Chain/RunnableSequence<br/>(langchain_core)"]
        LCPrompt["PromptTemplate<br/>(langchain_core.prompts)"]
        LGGraph["StateGraph<br/>(langgraph.graph)"]
        
        LCRetriever --> LCChain
        LCPrompt --> LCChain
        LGGraph --> LCRetriever
    end

    subgraph "Google ADK Ecosystem"
        ADKRunner["Runner<br/>(adk.Runner)"]
        ADKAgent["Agent<br/>(adk.LlmAgent/SequentialAgent)"]
        ADKNode["FunctionNode"]
        
        ADKRunner --> ADKAgent
        ADKAgent --> ADKNode
    end
    
    subgraph "UI Layer (Streamlit)"
        STSession["st.session_state"]
        STChat["st.chat_message/st.chat_input"]
        STSidebar["st.sidebar"]
        
        STSession --> STChat
    end
    
    AgnoAgent -.-> STChat
    LCChain -.-> STChat
    ADKRunner -.-> STChat
```

**Sources:** [mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py:87-125](), [rag_tutorials/corrective_rag/corrective_rag.py:406-428](), [advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/research_planner_executor_agent.py:44-49]()

## Configuration Management Patterns

Applications consistently use a combination of environment variables, session state, and sidebar configuration.

| Pattern | Used By | Configuration Storage | Example Implementation |
|---------|---------|----------------------|------------------------|
| **Environment Variables** | MCP Agents, Single Agents | `.env` files, `os.getenv()` | `OPENAI_API_KEY`, `GOOGLE_MAPS_API_KEY` |
| **Streamlit Session State** | RAG Apps, UI Apps | `st.session_state` dictionary | `st.session_state.plan_id`, `st.session_state.research_text` |
| **Sidebar Forms** | Interactive Apps | `st.sidebar` + `st.form` | API key inputs, model selection dropdowns |

### Session State Initialization Pattern

The standardized pattern for session state management:

```mermaid
graph LR
    InitFunc["init_session_state()"]
    CheckKey["Check if key<br/>in st.session_state"]
    SetDefaults["Set default values<br/>for all state keys"]
    
    InitFunc --> CheckKey
    CheckKey -->|Not found| SetDefaults
    CheckKey -->|Found| Skip["Skip initialization"]
```

**Implementation Examples:**

[advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/research_planner_executor_agent.py:24-25]() demonstrates initialization with multi-phase state:
```python
for k in ["plan_id", "plan_text", "tasks", "research_id", "research_text", "synthesis_text", "infographic"]:
    if k not in st.session_state: st.session_state[k] = [] if k == "tasks" else None
```

**Sources:** [advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/research_planner_executor_agent.py:24-25](), [mcp_ai_agents/github_mcp_agent/github_agent.py:15-26]()

## Agent Initialization Patterns

### Agno Agent Pattern

The standard pattern for creating Agno agents with tools and memory:

[mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py:87-125]() shows the complete agent initialization:
- `Agent(model=OpenAIChat(...), tools=[mcp_tools, GoogleSearchTools()])` for agent creation.
- `instructions` as a list of specific constraints [mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py:105-120]().
- `markdown=True` for formatted output.

### Gemini Interactions API Pattern

A stateful, multi-phase research pattern using Google's GenAI SDK:

```mermaid
graph TD
    Start["User Goal"]
    Phase1["[Phase 1] Gemini 3 Flash<br/>interactions.create(model=...)"]
    StorePlan["Store interaction.id<br/>as plan_id"]
    Phase2["[Phase 2] Deep Research Agent<br/>interactions.create(agent=...)"]
    ChainCtx["previous_interaction_id=plan_id"]
    Phase3["[Phase 3] Synthesis<br/>Gemini 3 Pro"]
    
    Start --> Phase1
    Phase1 --> StorePlan
    StorePlan --> Phase2
    Phase2 --> ChainCtx
    ChainCtx --> Phase3
```

**Implementation Details:**
- [advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/research_planner_executor_agent.py:47-48]() creates the initial plan.
- [advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/research_planner_executor_agent.py:60-62]() chains the research to the plan using `previous_interaction_id`.

**Sources:** [advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/research_planner_executor_agent.py:42-101]()

## MCP Integration Pattern

Model Context Protocol (MCP) integration follows a consistent async pattern for connecting tools to agents.

[mcp_ai_agents/github_mcp_agent/github_agent.py:74-89]() shows single server setup via Docker:
```python
server_params = StdioServerParameters(
    command="docker",
    args=["run", "-i", "--rm", "-e", "GITHUB_PERSONAL_ACCESS_TOKEN", "ghcr.io/github/github-mcp-server"],
    env={...}
)
async with MCPTools(server_params=server_params) as mcp_tools:
    agent = Agent(tools=[mcp_tools], ...)
```

[mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py:72-84]() demonstrates multi-server setup via NPX:
```python
mcp_tools = MultiMCPTools(
    ["npx -y @openbnb/mcp-server-airbnb", "npx @gongrzhe/server-travelplanner-mcp"],
    env={"GOOGLE_MAPS_API_KEY": google_maps_key},
    timeout_seconds=60
)
await mcp_tools.connect()
```

**Sources:** [mcp_ai_agents/github_mcp_agent/github_agent.py:74-104](), [mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py:72-84]()

## Data Processing and Export Patterns

### Calendar and Document Generation
Applications often provide structured exports like ICS files for calendar integration.

[mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py:15-62]() demonstrates parsing LLM text into `icalendar` components:
- Uses `re.finditer` to extract "Day X" patterns.
- Creates `Event` objects with `dtstart` and `dtend`.
- Returns `cal.to_ical()` bytes for download.

### Async Progress Tracking
For long-running tasks (like Deep Research), applications use polling loops.

[advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/research_planner_executor_agent.py:12-18]() implements a `wait_for_completion` helper:
- Polls `client.interactions.get(iid)`.
- Updates `st.progress()` based on elapsed time.
- Breaks loop when `interaction.status != "in_progress"`.

**Sources:** [mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py:15-62](), [advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/research_planner_executor_agent.py:12-18]()

## Common Dependency Patterns

Based on `requirements.txt` files:

| Application Type | Core Dependencies | Example |
|-----------------|-------------------|---------|
| **Agno Agents** | `agno`, `openai`, `mcp` | [mcp_ai_agents/github_mcp_agent/requirements.txt:1-4]() |
| **Google GenAI** | `google-genai`, `streamlit` | [advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/requirements.txt:1-2]() |
| **MCP Integration** | `mcp`, `agno` | [mcp_ai_agents/github_mcp_agent/requirements.txt:2-3]() |
| **Utilities** | `icalendar`, `google-search-results` | [mcp_ai_agents/ai_travel_planner_mcp_agent_team/requirements.txt:4-5]() |

**Sources:** [mcp_ai_agents/ai_travel_planner_mcp_agent_team/requirements.txt:1-5](), [mcp_ai_agents/github_mcp_agent/requirements.txt:1-4]()

---

