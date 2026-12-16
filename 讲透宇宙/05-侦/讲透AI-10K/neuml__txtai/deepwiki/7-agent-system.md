<!-- source: DeepWiki mcp.deepwiki.com · repo neuml/txtai · page 7 Agent System · fetched 2026-11-19 -->

# Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/agent/configuration.md](docs/agent/configuration.md)
- [docs/agent/index.md](docs/agent/index.md)
- [docs/examples.md](docs/examples.md)
- [docs/pipeline/llm/llm.md](docs/pipeline/llm/llm.md)
- [docs/pipeline/llm/rag.md](docs/pipeline/llm/rag.md)
- [docs/usecases.md](docs/usecases.md)
- [examples/79_RAG_is_more_than_Vector_Search.ipynb](examples/79_RAG_is_more_than_Vector_Search.ipynb)
- [examples/84_Agent_Tools.ipynb](examples/84_Agent_Tools.ipynb)
- [src/python/txtai/agent/__init__.py](src/python/txtai/agent/__init__.py)
- [src/python/txtai/agent/base.py](src/python/txtai/agent/base.py)
- [src/python/txtai/agent/factory.py](src/python/txtai/agent/factory.py)
- [src/python/txtai/agent/tool/__init__.py](src/python/txtai/agent/tool/__init__.py)
- [src/python/txtai/agent/tool/embeddings.py](src/python/txtai/agent/tool/embeddings.py)
- [src/python/txtai/agent/tool/factory.py](src/python/txtai/agent/tool/factory.py)
- [src/python/txtai/agent/tool/function.py](src/python/txtai/agent/tool/function.py)
- [src/python/txtai/agent/tool/skill.py](src/python/txtai/agent/tool/skill.py)
- [test/python/testagent.py](test/python/testagent.py)

</details>



The Agent System provides an autonomous framework for solving complex, multi-faceted problems by iteratively selecting and executing tools to work towards a goal. Unlike deterministic workflows or single-step RAG pipelines, agents use large language models to analyze problems, formulate strategies, and dynamically decide which tools to use at each step until reaching a solution.

For information about deterministic task orchestration, see [Workflow System](#6). For single-step retrieval augmented generation, see [RAG Pipeline](#4.2).

## Overview

txtai agents are built on the [smolagents](https://github.com/huggingface/smolagents) framework and integrate seamlessly with txtai components. An agent consists of two primary elements: an LLM for reasoning and planning, and a set of tools the agent can invoke to gather information or perform actions.

```mermaid
graph TB
    User["User Request"]
    Agent["Agent<br/>txtai.agent.Agent"]
    LLM["LLM Backend<br/>Planning & Reasoning"]
    
    subgraph Tools["Tools"]
        EmbTool["EmbeddingsTool<br/>Vector search"]
        PipeTool["PipelineTool<br/>AI tasks"]
        WFTool["WorkflowTool<br/>Complex processes"]
        AgentTool["AgentTool<br/>Sub-agents"]
        BuiltIn["Built-in Tools<br/>websearch, python, webview"]
        Custom["Custom Functions<br/>User-defined callables"]
    end
    
    User --> Agent
    Agent --> LLM
    LLM --> Agent
    
    Agent --> EmbTool
    Agent --> PipeTool
    Agent --> WFTool
    Agent --> AgentTool
    Agent --> BuiltIn
    Agent --> Custom
    
    EmbTool --> Agent
    PipeTool --> Agent
    WFTool --> Agent
    AgentTool --> Agent
    BuiltIn --> Agent
    Custom --> Agent
    
    Agent --> Solution["Final Solution"]
```

**Agent Architecture Overview**

Sources: [docs/agent/index.md:1-13](), [README.md:47-47](), [src/python/txtai/agent/base.py:14-22]()

## Core Components

The agent system consists of several interconnected components that work together to provide autonomous problem-solving capabilities.

### Agent Class

The `Agent` class is the primary interface for creating and running agents. It accepts an LLM model and a list of tools, then orchestrates the iterative execution loop via a process runner created by the `ProcessFactory`.

```mermaid
graph LR
    Agent["Agent<br/>txtai.agent.base.Agent"]
    Init["__init__<br/>(model, tools, method)"]
    Call["__call__<br/>(text, session, reset)"]
    Factory["ProcessFactory<br/>txtai.agent.factory.ProcessFactory"]
    
    Agent --> Init
    Agent --> Call
    Init --> Factory
    
    Factory --> Process["process<br/>(smolagents.CodeAgent or ToolCallingAgent)"]
    
    Call --> Task["User task/question"]
    Call --> Result["Final answer"]
```

**Agent Class Structure**

Sources: [src/python/txtai/agent/base.py:14-65](), [docs/agent/configuration.md:1-40](), [src/python/txtai/agent/base.py:43-43]()

### Agent Execution Loop and Memory

Agents follow an iterative reasoning loop. At each iteration, the agent analyzes the state, decides on an action, and observes results. The `Agent` class maintains a rolling window of memory, which can be partitioned by `session` to enable multi-turn conversations.

```mermaid
graph TB
    Start["User Task"]
    Prompt["prompt()<br/>Injects session memory"]
    Run["process.run()<br/>Iterative Loop"]
    Select["Tool Selection<br/>Choose appropriate tool"]
    Execute["Tool Execution<br/>Invoke selected tool"]
    Decide{"Goal<br/>Achieved?"}
    Store["Memory Storage<br/>deque(maxlen=window)"]
    Solution["Return Final Answer"]
    
    Start --> Prompt
    Prompt --> Run
    Run --> Select
    Select --> Execute
    Execute --> Run
    Run --> Decide
    Decide -->|No| Run
    Decide -->|Yes| Store
    Store --> Solution
```

**Iterative Agent Execution Loop**

Sources: [src/python/txtai/agent/base.py:67-97](), [src/python/txtai/agent/base.py:99-122](), [docs/agent/configuration.md:121-130]()

### LLM Integration

The agent's reasoning capabilities are powered by an LLM instance. The `model` parameter accepts either a model path string or an LLM pipeline instance. The system supports multiple backends including Transformers, llama.cpp, LiteLLM, and OpenCode.

```python
# Using a model path
agent = Agent(
    model="Qwen/Qwen3-4B-Instruct-2507",
    tools=[...],
)

# Using a shared LLM instance
from txtai import LLM
llm = LLM("openai/gpt-oss-20b")
agent = Agent(model=llm, tools=[...])
```

Sources: [docs/agent/configuration.md:42-50](), [docs/pipeline/llm/llm.md:61-100]()

## Tool System

Tools are the mechanism agents use to interact with external systems. The `ToolFactory` handles the creation of these tools from various input formats.

### Tool Types

| Tool Category | Description | Code Entity |
|:---|:---|:---|
| **Embeddings** | Vector search across txtai indexes | `txtai.agent.tool.EmbeddingsTool` |
| **Function** | Custom Python callables or dicts | `txtai.agent.tool.FunctionTool` |
| **Skill** | Logic loaded from `skill.md` files | `txtai.agent.tool.SkillTool` |
| **Built-in** | OS and web utilities (bash, read, write) | `ToolFactory.DEFAULTS` |
| **MCP** | Model Context Protocol servers | `mcpadapt.smolagents_adapter` |

Sources: [src/python/txtai/agent/tool/factory.py:28-104](), [docs/agent/configuration.md:52-101](), [src/python/txtai/agent/tool/skill.py:10-13]()

### Embeddings Tools

Embeddings indexes have built-in support. Providing a configuration dictionary with `path` or `container` fields allows the agent to load and search vector databases autonomously.

```python
wikipedia = {
    "name": "wikipedia",
    "description": "Searches a Wikipedia database",
    "provider": "huggingface-hub",
    "container": "neuml/txtai-wikipedia"
}

agent = Agent(model="...", tools=[wikipedia])
```

Sources: [docs/agent/index.md:21-26](), [src/python/txtai/agent/tool/factory.py:77-80]()

### Skill and Instruction Files

Agents support specialized markdown formats for defining behavior and capabilities:
- **agents.md**: General instructions provided via the `instructions` parameter.
- **skill.md**: Reusable skills loaded as tools, containing frontmatter metadata and markdown logic.

Sources: [src/python/txtai/agent/base.py:124-142](), [src/python/txtai/agent/tool/skill.py:54-78](), [docs/agent/configuration.md:102-110]()

## Agent Teams

Agents can be used as tools for other agents, enabling hierarchical orchestration. This allows for specialized "worker" agents (e.g., a web searcher, a researcher) to be coordinated by a "manager" agent.

```python
# Coordinator agent using specialized agents as tools
agent = Agent(
    model=llm,
    tools=[{
        "name": "websearcher",
        "description": "I run web searches",
        "target": websearcher # Another Agent instance
    }, {
        "name": "researcher",
        "description": "I search arXiv",
        "target": researcher # Another Agent instance
    }]
)
```

Sources: [docs/agent/index.md:81-132](), [docs/usecases.md:39-43]()

## Detailed Architecture

For more in-depth technical details on the agent system, see the following child pages:

- [Agent Architecture](#7.1) — Detailed look at the `ProcessFactory`, the bridge between txtai and `smolagents`, execution loops, and session-based memory management.
- [Tools and Integration](#7.2) — Comprehensive guide to the tool ecosystem, including `EmbeddingsTool`, `SkillTool`, and the built-in OS toolkit.
- [Agent Teams and Collaboration](#7.3) — Patterns for multi-agent orchestration, agentic RAG, and hierarchical problem-solving.

Sources: [docs/agent/index.md:1-152](), [docs/agent/configuration.md:1-142]()

---

