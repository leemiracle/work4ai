<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/agent-framework · page 7 Implementation Architecture · fetched 2026-11-13 -->

# Implementation Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dotnet/nuget/nuget-package.props](dotnet/nuget/nuget-package.props)
- [dotnet/src/Microsoft.Agents.AI.Abstractions/Microsoft.Agents.AI.Abstractions.csproj](dotnet/src/Microsoft.Agents.AI.Abstractions/Microsoft.Agents.AI.Abstractions.csproj)
- [dotnet/src/Microsoft.Agents.AI.OpenAI/Microsoft.Agents.AI.OpenAI.csproj](dotnet/src/Microsoft.Agents.AI.OpenAI/Microsoft.Agents.AI.OpenAI.csproj)
- [dotnet/src/Microsoft.Agents.AI.Workflows.Declarative/Microsoft.Agents.AI.Workflows.Declarative.csproj](dotnet/src/Microsoft.Agents.AI.Workflows.Declarative/Microsoft.Agents.AI.Workflows.Declarative.csproj)
- [dotnet/src/Microsoft.Agents.AI.Workflows.Generators/Microsoft.Agents.AI.Workflows.Generators.csproj](dotnet/src/Microsoft.Agents.AI.Workflows.Generators/Microsoft.Agents.AI.Workflows.Generators.csproj)
- [dotnet/src/Microsoft.Agents.AI.Workflows/Microsoft.Agents.AI.Workflows.csproj](dotnet/src/Microsoft.Agents.AI.Workflows/Microsoft.Agents.AI.Workflows.csproj)
- [dotnet/src/Microsoft.Agents.AI/Microsoft.Agents.AI.csproj](dotnet/src/Microsoft.Agents.AI/Microsoft.Agents.AI.csproj)
- [dotnet/tests/Microsoft.Agents.AI.UnitTests/Microsoft.Agents.AI.UnitTests.csproj](dotnet/tests/Microsoft.Agents.AI.UnitTests/Microsoft.Agents.AI.UnitTests.csproj)
- [python/CHANGELOG.md](python/CHANGELOG.md)
- [python/packages/a2a/pyproject.toml](python/packages/a2a/pyproject.toml)
- [python/packages/ag-ui/pyproject.toml](python/packages/ag-ui/pyproject.toml)
- [python/packages/anthropic/pyproject.toml](python/packages/anthropic/pyproject.toml)
- [python/packages/copilotstudio/pyproject.toml](python/packages/copilotstudio/pyproject.toml)
- [python/packages/core/pyproject.toml](python/packages/core/pyproject.toml)
- [python/packages/devui/pyproject.toml](python/packages/devui/pyproject.toml)
- [python/packages/lab/pyproject.toml](python/packages/lab/pyproject.toml)
- [python/packages/mem0/pyproject.toml](python/packages/mem0/pyproject.toml)
- [python/packages/purview/pyproject.toml](python/packages/purview/pyproject.toml)
- [python/packages/redis/pyproject.toml](python/packages/redis/pyproject.toml)
- [python/pyproject.toml](python/pyproject.toml)
- [python/uv.lock](python/uv.lock)

</details>



This page provides a high-level overview of the implementation architecture for both the .NET and Python ecosystems of the Microsoft Agent Framework. It serves as a parent reference page detailing package organization, build systems, multi-targeting strategies, and core component mapping.

For detailed framework concepts, see [Core Concepts](#3). For platform-specific implementations and design decisions, see [.NET Implementation](#7.1) and [Python Implementation](#7.2). For deployment strategies, see [Deployment and Hosting](#6).

Sources: [dotnet/nuget/nuget-package.props:1-40](), [python/pyproject.toml:1-27](), [python/packages/core/pyproject.toml:1-33]()

## Overview

The Microsoft Agent Framework maintains parallel implementations in .NET and Python, each adhering to language-specific idioms while ensuring architectural parity. Both ecosystems follow a layered structure separating core abstractions, concrete client implementations, provider integrations, and modular extension packages requiring Python 3.11 or later [python/pyproject.toml:1-27](), [python/CHANGELOG.md:16-18]().

Sources: [python/pyproject.toml:1-27](), [python/CHANGELOG.md:16-18]()

## Package Organization Architecture

### .NET Package Structure

The .NET framework is distributed as a set of modular NuGet packages coordinated via centralized package versioning in `Directory.Packages.props`. The core abstractions are anchored by `Microsoft.Agents.AI.Abstractions`, while runtime agent behavior is implemented in `Microsoft.Agents.AI` through `ChatClientAgent` [dotnet/nuget/nuget-package.props:1-40](), [dotnet/src/Microsoft.Agents.AI/Microsoft.Agents.AI.csproj:1-25](), [dotnet/src/Microsoft.Agents.AI.Abstractions/Microsoft.Agents.AI.Abstractions.csproj:1-25]().

| Package | Role / Purpose | Primary Dependency |
| :--- | :--- | :--- |
| `Microsoft.Agents.AI.Abstractions` | Defines interfaces (`IAgent`, `AgentSession`) and contracts | `Microsoft.Extensions.AI` |
| `Microsoft.Agents.AI` | Core agent logic, state management, and middleware execution | `Microsoft.Agents.AI.Abstractions` |
| `Microsoft.Agents.AI.OpenAI` | OpenAI and Azure OpenAI chat completion and response providers | `Microsoft.Agents.AI` |
| `Microsoft.Agents.AI.Workflows` | Graph-based orchestration, runners, and execution executors | `Microsoft.Agents.AI` |
| `Microsoft.Agents.AI.Foundry` | Azure AI Foundry project and agent service integration | `Microsoft.Agents.AI` |

Sources: [dotnet/nuget/nuget-package.props:1-40](), [dotnet/src/Microsoft.Agents.AI/Microsoft.Agents.AI.csproj:1-25]()

### Python Package Structure

The Python implementation is organized as a `uv`-managed monorepo under `python/` with specialized packages grouped in `python/packages/`. The root `agent-framework` package acts as a meta-package that aggregates core functionality and optional integrations via the `all` dependency extra [python/pyproject.toml:1-27](), [python/packages/core/pyproject.toml:35-68](), [python/uv.lock:24-70]().

Title: Python Workspace Entity Mapping
```mermaid
graph TB
    subgraph "WorkspaceRoot[python/pyproject.toml]"
        A["agent-framework"]
        B["agent-framework-core"]
    end
    
    subgraph "ProviderPackages[python/packages/]"
        C["agent-framework-openai"]
        D["agent-framework-anthropic"]
        E["agent-framework-bedrock"]
        F["agent-framework-ollama"]
    end
    
    subgraph "ExtensionPackages"
        G["agent-framework-orchestrations"]
        H["agent-framework-devui"]
        I["agent-framework-a2a"]
        J["agent-framework-ag-ui"]
    end
    
    A -->|"dependsOn"| B
    B -->|"optionalExtraAll"| C
    B -->|"optionalExtraAll"| G
    B -->|"optionalExtraAll"| J
    G -->|"dependsOn"| B
    I -->|"dependsOn"| B
```

Sources: [python/pyproject.toml:1-123](), [python/packages/core/pyproject.toml:1-71](), [python/uv.lock:24-70]()

## Build and Release Systems

### .NET Build System

The .NET build pipeline uses MSBuild with centralized package management (`Directory.Packages.props`) to enforce consistent dependency versions and enable transitive pinning. Package validation rules and audit mechanisms are integrated to monitor supply chain security and API surface changes [dotnet/nuget/nuget-package.props:1-93]().

Sources: [dotnet/nuget/nuget-package.props:1-93]()

### Python Build System

Python workspace management is handled via `uv`, with task orchestration standardized across workspace members using `poethepoet` tasks defined in `shared_tasks.toml`. Strict type checking is enforced using `pyright` and `mypy` targeting Python `>=3.11` [python/pyproject.toml:29-53](), [python/packages/core/pyproject.toml:133-148](), [python/packages/lab/pyproject.toml:143-168]().

Sources: [python/pyproject.toml:29-53](), [python/packages/core/pyproject.toml:133-148](), [python/packages/lab/pyproject.toml:143-168]()

## Core Component Mappings

The following diagrams bridge natural language system concepts to their exact implementations in code across both .NET and Python.

Title: Natural Language to Code Entity Space Mapping - Agents and Sessions
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL_Agent["Agent Abstraction"]
        NL_Session["Session State"]
    end

    subgraph "CodeEntitySpace"
        CE_DotNetAgent["ChatClientAgent.cs"]
        CE_PythonCore["agent_framework.core"]
    end

    NL_Agent -.-> CE_DotNetAgent
    NL_Session -.-> CE_PythonCore
```

Sources: [python/pyproject.toml:1-7](), [dotnet/src/Microsoft.Agents.AI/Microsoft.Agents.AI.csproj:1-25]()

Title: Natural Language to Code Entity Space Mapping - Workflows and UI
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL_Workflow["Workflow Orchestration"]
        NL_UI["AG-UI Protocol Integration"]
    end

    subgraph "CodeEntitySpace"
        CE_DotNetWorkflows["Microsoft.Agents.AI.Workflows.csproj"]
        CE_PythonAgUi["agent_framework_ag_ui"]
    end

    NL_Workflow -.-> CE_DotNetWorkflows
    NL_UI -.-> CE_PythonAgUi
```

Sources: [python/packages/ag-ui/pyproject.toml:1-32](), [python/CHANGELOG.md:16-24]()

## Implementation Detail Links

For deep dives into specific architectural domains, refer to the child pages:

- **.NET Implementation**: See [.NET Implementation](#7.1) for details on `ChatClientAgent`, middleware execution pipelines, and MSBuild configurations [dotnet/src/Microsoft.Agents.AI/Microsoft.Agents.AI.csproj:1-25]().
- **Python Implementation**: See [Python Implementation](#7.2) for workspace dependency resolution, `BaseChatClient`, and workflow runner architectures [python/packages/core/pyproject.toml:1-33]().
- **Cross-Language Design Patterns**: See [Cross-Language Design Patterns](#7.3) for common patterns including middleware, context providers, and tool systems [python/CHANGELOG.md:10-34]().
- **HarnessAgent Pattern**: See [HarnessAgent Pattern](#7.4) for pre-configured agent setups covering file access, tool approval, and background loops [python/CHANGELOG.md:10-34]().
- **Agent Skills System**: See [Agent Skills System](#7.5) for modular capability extensions via `SkillsProvider` and MCP integration [python/packages/core/pyproject.toml:35-68]().
- **AG-UI Protocol Integration**: See [AG-UI Protocol Integration](#7.6) for connecting agents to frontend UIs using FastAPI and SSE adapters [python/packages/ag-ui/pyproject.toml:1-32]().

Sources: [dotnet/src/Microsoft.Agents.AI/Microsoft.Agents.AI.csproj:1-25](), [python/packages/core/pyproject.toml:1-68](), [python/packages/ag-ui/pyproject.toml:1-32](), [python/CHANGELOG.md:10-34]()

## Experimental Features (AF Labs)

The `agent-framework-lab` package houses experimental research modules, evaluation benchmarks (GAIA, TAU2), and reinforcement learning integrations via `agentlightning` [python/packages/lab/pyproject.toml:1-57]().

Sources: [python/packages/lab/pyproject.toml:1-57]()

---

