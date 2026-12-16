<!-- source: DeepWiki mcp.deepwiki.com · repo google/adk-python · page 2 Getting Started · fetched 2026-11-13 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/adk-agent-builder/references/getting-started.md](.agents/skills/adk-agent-builder/references/getting-started.md)

</details>



This page serves as a parent overview for setting up the Agent Development Kit (ADK), installing dependencies, creating your first agent or graph workflow, and understanding core concepts. As a parent page, it provides a high-level summary and links to detailed child pages.

## Purpose and Scope

The Getting Started section guides users through initial setup, dependency selection, agent scaffolding, environment configuration, and local execution of ADK applications.

For full installation instructions, optional dependency extras, and Python version constraints, see [Installation](#2.1). For a walkthrough of creating and running your first agent, see [Quick Start Guide](#2.2). For foundational definitions of `Agent`, `Runner`, toolsets, sessions, memory, events, and workflows, see [Core Concepts](#2.3).

Sources: [.agents/skills/adk-agent-builder/references/getting-started.md:1-25]()

## Installation Overview

ADK requires Python 3.10 or newer [.agents/skills/adk-agent-builder/references/getting-started.md:23-24](). Environment setup can be performed using virtual environments (`venv`) and package managers like `uv` or `pip` [.agents/skills/adk-agent-builder/references/getting-started.md:17-23](). Configuration requires setting appropriate API keys or enterprise authentication flags (such as `GOOGLE_GENAI_USE_ENTERPRISE` and `GOOGLE_API_KEY`) within a `.env` file located beside `agent.py` [.agents/skills/adk-agent-builder/references/getting-started.md:28-55]().

For detailed installation commands, version constraints, and optional feature flags, see [Installation](#2.1).

Sources: [.agents/skills/adk-agent-builder/references/getting-started.md:15-55]()

## Quick Start Overview

ADK supports scaffolding agent directory conventions (`agent.py`, `.env`, `__init__.py`) and executing them via CLI tools like `adk run`, `adk web`, or `adk api_server` [.agents/skills/adk-agent-builder/references/getting-started.md:8-14, 57-74](). Agents are defined programmatically using `LlmAgent` (aliased as `Agent`) or transitioned to graph-based `Workflow` definitions [.agents/skills/adk-agent-builder/references/getting-started.md:75-103, 148-162](). Programmatic execution utilizes runtimes like `InMemoryRunner` [.agents/skills/adk-agent-builder/references/getting-started.md:121-128]().

### Diagram: CLI Commands to Code Entities
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["CLI and Configuration Space"]
    CLI_Create["adk create agent_name"]
    CLI_Run["adk run agent_dir"]
    CLI_Web["adk web agent_dir"]
    CLI_Api["adk api_server agent_dir"]
    end

    subgraph CodeEntitySpace ["Python Code Entity Space"]
    AgentLoader["BaseAgentLoader"]
    RunnerClass["InMemoryRunner"]
    FastApiApp["get_fast_api_app"]
    AgentDef["LlmAgent"]
    end

    CLI_Create --> AgentLoader
    CLI_Run --> RunnerClass
    CLI_Web --> FastApiApp
    CLI_Api --> FastApiApp
    AgentLoader --> AgentDef
```
Sources: [.agents/skills/adk-agent-builder/references/getting-started.md:8-14, 121-128]()

For step-by-step instructions on creating, testing, and running your first agent, see [Quick Start Guide](#2.2).

Sources: [.agents/skills/adk-agent-builder/references/getting-started.md:1-162]()

## Core Concepts Overview

ADK architectures are built around a set of decoupled subsystems that handle agent identity (`LlmAgent`), execution control (`InMemoryRunner`), state management, tool binding, and graph workflow orchestration (`Workflow`) [.agents/skills/adk-agent-builder/references/getting-started.md:75-162]().

### Diagram: Agent Structure to Code Entities
```mermaid
graph TD
  subgraph NaturalLanguageSpace ["Agent Directory Structure"]
    DirAgent["agent.py"]
    DirEnv[".env"]
    DirInit["__init__.py"]
  end

  subgraph CodeEntitySpace ["Code Entity Space"]
    Loader["BaseAgentLoader"]
    AgentDef["LlmAgent"]
    WfDef["Workflow"]
    ExecEngine["InMemoryRunner"]
  end

  DirAgent --> Loader
  Loader --> AgentDef
  Loader --> WfDef
  AgentDef --> ExecEngine
  WfDef --> ExecEngine
```
Sources: [.agents/skills/adk-agent-builder/references/getting-started.md:57-103, 148-162]()

For a comprehensive explanation of fundamental concepts including `Agent`, `Runner`, tools, sessions, memory, events, and workflows, see [Core Concepts](#2.3).

Sources: [.agents/skills/adk-agent-builder/references/getting-started.md:1-162]()

---

## Child Pages

- [Installation](#2.1) — Step-by-step instructions for package installation via `pip`, optional dependency extras, and Python version constraints files.
- [Quick Start Guide](#2.2) — Walkthrough of scaffolding and running agents using `adk create` and `adk run`.
- [Core Concepts](#2.3) — Fundamental overview of `Agent`, `Runner`, tools, sessions, memory, events, and workflows.

---

