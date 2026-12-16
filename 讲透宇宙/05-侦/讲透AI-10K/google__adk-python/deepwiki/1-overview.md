<!-- source: DeepWiki mcp.deepwiki.com · repo google/adk-python · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/adk-agent-builder/SKILL.md](.agents/skills/adk-agent-builder/SKILL.md)
- [.agents/skills/adk-agent-builder/references/import-paths.md](.agents/skills/adk-agent-builder/references/import-paths.md)
- [README.md](README.md)

</details>



This page provides a high-level introduction to the Agent Development Kit (ADK) Python repository, its architecture, and core concepts. ADK is designed to make AI agent development feel like software development, emphasizing flexibility, testability, and modularity.

**Purpose and Scope**: This overview introduces the ADK Python framework, its purpose as a code-first system for building AI agents, and its high-level architecture [README.md:32-37](). It covers core components, repository layout, system architecture, data flows, and highlights major features such as graph-based execution workflows, task delegation, multi-agent systems, and a rich tool ecosystem [README.md:38-66]().

Sources: [README.md:32-66]()

---

## What is ADK?

Agent Development Kit (ADK) is an open-source, code-first Python framework designed for building, evaluating, and deploying sophisticated AI agents. It applies software development principles to AI agent creation, enabling developers to construct agentic systems ranging from simple single-agent applications to complex, graph-structured multi-agent orchestrations. Although optimized for use with Gemini models, ADK is model-agnostic, deployment-agnostic, and compatible with other frameworks and models [README.md:32-36]().

**Design Philosophy**:

- **Code-first development:** All agent definitions, instructions, tools, and workflows are specified directly in Python code using core classes like `Agent`, `Runner`, and `Workflow` [.agents/skills/adk-agent-builder/references/import-paths.md:11-11](). This approach promotes standard software best practices such as versioning, unit testing, and IDE support [README.md:56-58]().
- **Modularity and composition:** Complex AI applications are composed of multiple specialized agents and workflows, enabling flexible orchestration and reuse [README.md:49-51]().
- **Deployment-agnostic:** The core agent logic is decoupled from deployment environments. ADK supports local runs via CLI, web UI, Cloud Run, and managed platforms like Vertex AI Agent Engine [README.md:64-65]().
- **Workflow-driven architecture:** ADK 2.0 introduces a graph-based deterministic execution engine for composing non-linear agent workflows with features such as routing, fan-out/fan-in, loops, retry policies, state management, human-in-the-loop (HITL) support, and nested workflows [README.md:40-43]().

Sources: [README.md:32-65](), [.agents/skills/adk-agent-builder/references/import-paths.md:11-11]()

---

## Repository Structure

The ADK Python repository is organized to clearly separate core functionality, tools, integrations, workflows, and tests.

Title: Repository Directory Layout
```mermaid
graph TB
    subgraph RepositoryRoot["Repository Root"]
        src["src/google/adk/"]
        tests["tests/"]
        agents_skills[".agents/skills/"]
    end
    
    subgraph srcGoogleAdk["src/google/adk Structure"]
        agents["agents/"]
        workflow["workflow/"]
        tools["tools/"]
        sessions["sessions/"]
        events["events/"]
        models["models/"]
    end
    
    src --> agents
    src --> workflow
    src --> tools
    src --> sessions
    src --> events
    src --> models
```

Sources: [.agents/skills/adk-agent-builder/SKILL.md:1-15](), [.agents/skills/adk-agent-builder/references/import-paths.md:1-146]()

| Directory/File | Purpose | Code/Doc Pointer |
|---|---|---|
| `src/google/adk/agents/` | Agent implementations including `LlmAgent`, `BaseAgent` | [.agents/skills/adk-agent-builder/references/import-paths.md:25-26]() |
| `src/google/adk/workflow/` | Graph-based workflow core (`Workflow`, Nodes, `Runner`) | [.agents/skills/adk-agent-builder/references/import-paths.md:11-14]() |
| `src/google/adk/tools/` | Tool framework and custom tools (`BaseTool`, `FunctionTool`) | [.agents/skills/adk-agent-builder/references/import-paths.md:88-89]() |
| `src/google/adk/models/` | Model provider abstractions (`BaseLlm`, `LiteLlm`) | [.agents/skills/adk-agent-builder/references/import-paths.md:129-130]() |

Sources: [.agents/skills/adk-agent-builder/references/import-paths.md:1-146]()

---

## System Architecture

This diagram bridges user-facing natural language concepts and architectural requirements to their concrete code entities within the ADK codebase.

Title: System Architecture and Component Relationships
```mermaid
graph TB
    subgraph DeveloperInterface["Developer Interface"]
        App["App"]
        WorkflowClass["Workflow"]
        AgentClass["Agent"]
    end
    
    subgraph OrchestrationCore["Orchestration Core"]
        RunnerClass["Runner"]
        BaseAgentClass["BaseAgent"]
        LlmAgentClass["LlmAgent"]
    end
    
    subgraph ExecutionContext["Execution Context"]
        EventModel["Event"]
        EventActionsModel["EventActions"]
    end
    
    subgraph ToolingAndExtensions["Tooling and Extensions"]
        BaseToolClass["BaseTool"]
        FunctionToolClass["FunctionTool"]
        McpToolsetClass["McpToolset"]
    end
    
    App --> RunnerClass
    WorkflowClass --> RunnerClass
    AgentClass --> LlmAgentClass
    
    RunnerClass --> BaseAgentClass
    BaseAgentClass --> LlmAgentClass
    
    RunnerClass --> EventModel
    EventModel --> EventActionsModel
    
    LlmAgentClass --> BaseToolClass
    BaseToolClass --> FunctionToolClass
    BaseToolClass --> McpToolsetClass
```

Sources: [.agents/skills/adk-agent-builder/references/import-paths.md:1-146](), [README.md:32-66]()

---

## Core Components

### Runner and Execution Engine

The `Runner` class (imported via `from google.adk import Runner`) is the orchestration engine managing agent execution lifecycles, LLM invocations, workflows, and tool calls [.agents/skills/adk-agent-builder/references/import-paths.md:11-11](). It coordinates asynchronous operations across sessions, state, and events.

### Agents and Workflows

- **Agent / LlmAgent**: Encapsulates an AI agent’s identity, instructions, and tool capabilities. `Agent` is provided as an alias for `LlmAgent` [.agents/skills/adk-agent-builder/references/import-paths.md:24-25]().
- **Workflow**: Represents the graph-based execution engine coordinating agents, functions, and tools with support for loops, retries, conditional routing, and human-in-the-loop interaction [README.md:40-43](), [.agents/skills/adk-agent-builder/references/import-paths.md:36-36]().

### Tools and Integrations

- **BaseTool and FunctionTool**: Extendable abstractions providing diverse capabilities, allowing custom Python functions to be exposed as tools to LLMs [.agents/skills/adk-agent-builder/references/import-paths.md:88-89]().
- **McpToolset**: Integrates the Model Context Protocol (MCP) into ADK agents for external context and resource sharing [.agents/skills/adk-agent-builder/references/import-paths.md:93-93]().

Sources: [.agents/skills/adk-agent-builder/references/import-paths.md:11-11](), [.agents/skills/adk-agent-builder/references/import-paths.md:24-25](), [.agents/skills/adk-agent-builder/references/import-paths.md:36-36](), [.agents/skills/adk-agent-builder/references/import-paths.md:88-89](), [.agents/skills/adk-agent-builder/references/import-paths.md:93-93](), [README.md:40-43]()

---

## Bridging Natural Language Space to Code Entity Space

The following diagrams illustrate mappings from user-facing natural language concepts to the underlying code constructs responsible for these features.

Title: Core Agent and Runner Code Mapping
```mermaid
graph TD
    NaturalLanguage["Natural Language Space"]
    CodeEntities["Code Entity Space"]
    
    NaturalLanguage -->|"Defines agent behavior"| AgentNL["Agent"]
    AgentNL -->|"Python class alias"| AgentAlias["Agent"]
    AgentNL -->|"Underlying LLM agent implementation"| LlmAgentClass["LlmAgent"]
    AgentNL -->|"Base agent abstraction"| BaseAgentClass["BaseAgent"]
    
    NaturalLanguage -->|"Run and orchestrate workflows"| RunnerNL["Runner"]
    RunnerNL -->|"Stateless orchestration engine"| RunnerClass["Runner"]
    
    NaturalLanguage -->|"Handle tool integrations"| ToolNL["Tools"]
    ToolNL -->|"Base tool interface"| BaseToolClass["BaseTool"]
    ToolNL -->|"Function tool wrapper"| FunctionToolClass["FunctionTool"]
```

Sources: [.agents/skills/adk-agent-builder/references/import-paths.md:11-14](), [.agents/skills/adk-agent-builder/references/import-paths.md:24-26](), [.agents/skills/adk-agent-builder/references/import-paths.md:88-89]()

Title: Workflow and Orchestration Code Mapping
```mermaid
graph TD
    HighLevel["High Level Features"]
    CodeImpl["Code Implementation"]
    
    HighLevel -->|"Graph-based workflow engine"| WorkflowHL["Workflow Engine"]
    HighLevel -->|"Session Management"| SessionHL["Session Management"]
    HighLevel -->|"Live Streaming"| LiveHL["Live Streaming"]
    
    WorkflowHL -->|"Implemented by class"| WorkflowClass["Workflow"]
    WorkflowHL -->|"Graph builder"| GraphClass["Graph"]
    WorkflowHL -->|"Workflow nodes"| FunctionNodeClass["FunctionNode"]
    
    SessionHL -->|"In-memory sessions"| InMemorySessionServiceClass["InMemorySessionService"]
    SessionHL -->|"Database sessions"| DatabaseSessionServiceClass["DatabaseSessionService"]
    
    LiveHL -->|"Streaming request queue"| LiveRequestQueueClass["LiveRequestQueue"]
```

Sources: [.agents/skills/adk-agent-builder/references/import-paths.md:36-40](), [.agents/skills/adk-agent-builder/references/import-paths.md:50-50](), [.agents/skills/adk-agent-builder/references/import-paths.md:108-110](), [.agents/skills/adk-agent-builder/references/import-paths.md:122-122]()

---

## Data Flow in ADK Agent Execution

The typical data flow shows how user input is processed through the Runner, agents, model invocation, tools, event system, and persistence layers:

Title: ADK Agent Execution Data Flow
```mermaid
flowchart TD
    UserInput["User Input"]
    RunnerExec["Runner.run_async()"]
    WorkflowExec["Workflow / Agent Execution"]
    LlmCall["BaseLlm / LiteLlm Invocations"]
    ToolCall["FunctionTool / McpToolset"]
    EventLog["Event / EventActions"]
    StatePersist["SessionService Persistence"]
    Output["Agent Output"]

    UserInput --> RunnerExec
    RunnerExec --> WorkflowExec
    WorkflowExec --> LlmCall
    WorkflowExec --> ToolCall
    LlmCall --> WorkflowExec
    ToolCall --> WorkflowExec
    WorkflowExec --> EventLog
    EventLog --> StatePersist
    WorkflowExec --> Output
```

- User inputs trigger asynchronous execution via `Runner` [.agents/skills/adk-agent-builder/references/import-paths.md:106-106]().
- The `Workflow` or `LlmAgent` processes the input, interacting with model providers through `BaseLlm` [.agents/skills/adk-agent-builder/references/import-paths.md:129-129]().
- Tools such as `FunctionTool` are invoked when requested by the model [.agents/skills/adk-agent-builder/references/import-paths.md:88-88]().
- Interactions and state changes are recorded as `Event` objects [.agents/skills/adk-agent-builder/references/import-paths.md:66-66]().
- Sessions are persisted using session services like `InMemorySessionService` or `DatabaseSessionService` [.agents/skills/adk-agent-builder/references/import-paths.md:108-109]().

Sources: [.agents/skills/adk-agent-builder/references/import-paths.md:66-66](), [.agents/skills/adk-agent-builder/references/import-paths.md:88-88](), [.agents/skills/adk-agent-builder/references/import-paths.md:106-110](), [.agents/skills/adk-agent-builder/references/import-paths.md:129-129]()

---

## Next Steps

- Explore [Getting Started](#) for installation and first-agent creation tutorials.
- Review [Core Concepts](#) for detailed understanding of Agents, Runner, Tools, and Sessions.
- Study [Workflow Engine](#) documentation to master graph-based orchestrations.
- Check out [LLM Integration](#) for model providers and configuration options.

Sources: [README.md:1-172](), [.agents/skills/adk-agent-builder/references/import-paths.md:1-146]()

---

