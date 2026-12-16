<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/agent-framework · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [.github/scripts/validate_agent_skill_links.py](.github/scripts/validate_agent_skill_links.py)
- [.github/skills/community-projects/SKILL.md](.github/skills/community-projects/SKILL.md)
- [.github/tests/test_validate_agent_skill_links.py](.github/tests/test_validate_agent_skill_links.py)
- [README.md](README.md)
- [docs/features/code_act/dotnet-implementation.md](docs/features/code_act/dotnet-implementation.md)
- [docs/features/code_act/python-implementation.md](docs/features/code_act/python-implementation.md)
- [dotnet/Directory.Packages.props](dotnet/Directory.Packages.props)
- [dotnet/README.md](dotnet/README.md)
- [dotnet/agent-framework-dotnet.slnx](dotnet/agent-framework-dotnet.slnx)
- [dotnet/eng/verify-samples/AgentsSamples.cs](dotnet/eng/verify-samples/AgentsSamples.cs)
- [dotnet/samples/02-agents/AgentWithMemory/AgentWithMemory_Step06_MemoryUsingAgentMemory/ProductCatalog.cs](dotnet/samples/02-agents/AgentWithMemory/AgentWithMemory_Step06_MemoryUsingAgentMemory/ProductCatalog.cs)
- [dotnet/samples/02-agents/AgentWithMemory/AgentWithMemory_Step06_MemoryUsingAgentMemory/Program.cs](dotnet/samples/02-agents/AgentWithMemory/AgentWithMemory_Step06_MemoryUsingAgentMemory/Program.cs)
- [dotnet/samples/02-agents/AgentWithMemory/AgentWithMemory_Step06_MemoryUsingAgentMemory/README.md](dotnet/samples/02-agents/AgentWithMemory/AgentWithMemory_Step06_MemoryUsingAgentMemory/README.md)
- [dotnet/samples/02-agents/AgentWithMemory/AgentWithMemory_Step07_FileMemoryProvider/AgentWithMemory_Step07_FileMemoryProvider.csproj](dotnet/samples/02-agents/AgentWithMemory/AgentWithMemory_Step07_FileMemoryProvider/AgentWithMemory_Step07_FileMemoryProvider.csproj)
- [dotnet/samples/02-agents/AgentWithMemory/AgentWithMemory_Step07_FileMemoryProvider/Program.cs](dotnet/samples/02-agents/AgentWithMemory/AgentWithMemory_Step07_FileMemoryProvider/Program.cs)
- [dotnet/samples/02-agents/AgentWithMemory/AgentWithMemory_Step07_FileMemoryProvider/README.md](dotnet/samples/02-agents/AgentWithMemory/AgentWithMemory_Step07_FileMemoryProvider/README.md)
- [dotnet/samples/02-agents/AgentWithMemory/AgentWithMemory_Step08_MemoryUsingCosmosNoSql/AgentWithMemory_Step08_MemoryUsingCosmosNoSql.csproj](dotnet/samples/02-agents/AgentWithMemory/AgentWithMemory_Step08_MemoryUsingCosmosNoSql/AgentWithMemory_Step08_MemoryUsingCosmosNoSql.csproj)
- [dotnet/samples/02-agents/AgentWithMemory/AgentWithMemory_Step08_MemoryUsingCosmosNoSql/Program.cs](dotnet/samples/02-agents/AgentWithMemory/AgentWithMemory_Step08_MemoryUsingCosmosNoSql/Program.cs)
- [dotnet/samples/02-agents/AgentWithMemory/AgentWithMemory_Step08_MemoryUsingCosmosNoSql/README.md](dotnet/samples/02-agents/AgentWithMemory/AgentWithMemory_Step08_MemoryUsingCosmosNoSql/README.md)
- [dotnet/samples/02-agents/AgentWithMemory/AgentWithMemory_Step09_MemoryUsingMem0Sharp/README.md](dotnet/samples/02-agents/AgentWithMemory/AgentWithMemory_Step09_MemoryUsingMem0Sharp/README.md)
- [dotnet/samples/02-agents/AgentWithMemory/README.md](dotnet/samples/02-agents/AgentWithMemory/README.md)
- [dotnet/samples/AGENTS.md](dotnet/samples/AGENTS.md)
- [dotnet/samples/README.md](dotnet/samples/README.md)
- [dotnet/samples/community-projects.md](dotnet/samples/community-projects.md)
- [go/README.md](go/README.md)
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
- [python/samples/community-projects.md](python/samples/community-projects.md)
- [python/uv.lock](python/uv.lock)
- [skills/agent-framework-builder-python/SKILL.md](skills/agent-framework-builder-python/SKILL.md)
- [skills/agent-framework-builder-python/references/agent-builder.md](skills/agent-framework-builder-python/references/agent-builder.md)
- [skills/agent-framework-builder-python/references/declarative.md](skills/agent-framework-builder-python/references/declarative.md)
- [skills/agent-framework-builder-python/references/evaluation.md](skills/agent-framework-builder-python/references/evaluation.md)

</details>



## Purpose and Scope

This document provides a high-level introduction to the Microsoft Agent Framework (MAF), a comprehensive multi-language framework for building, orchestrating, and deploying AI agents and multi-agent workflows. It covers the framework's architecture, core capabilities, repository organization, and supported platforms.

For step-by-step tutorials on creating your first agent, see Getting Started. For in-depth explanations of core concepts like agents, tools, and workflows, see Core Concepts. For implementation details and internal architecture, see Implementation Architecture.

Sources: [README.md:1-182](), [python/pyproject.toml:1-27](), [dotnet/python/pyproject.toml:6-7]()

## What is the Microsoft Agent Framework

The Microsoft Agent Framework is an open-source, multi-language (.NET and Python) framework designed to enable developers to build production-grade AI agents and orchestrate complex multi-agent workflows. It provides robust abstractions and components that enable integration with a wide variety of large language model (LLM) providers, workflow orchestration, extensibility through tools, observability, and deployment capabilities.

Key capabilities include:

- Support for AI agents compatible with diverse LLM providers such as OpenAI, Azure OpenAI, Azure AI Foundry, Anthropic, Claude, Ollama, AWS Bedrock, GitHub Copilot, Gemini, Mistral, and others.  
- Designing and executing orchestrations of multiple agents using workflow patterns including sequential, concurrent, handoff, group chat, and magentic workflows.  
- Graph-based functional workflows with features for streaming outputs, durable checkpointing, and human-in-the-loop approval or augmentation mechanisms.  
- Extensibility via tools that support function calling and Model Context Protocol (MCP) integrations, including hosted tools like code interpreters and web search.  
- Observability through native OpenTelemetry support with integration to Application Insights and Aspire dashboards.  
- Data governance with Microsoft Purview for policy enforcement and content auditing.  
- Flexible deployment options including containerized environments, ASP.NET Core, Azure Functions, and agent-to-agent communication (A2A) protocols.

The framework is designed to provide a consistent developer experience across .NET and Python by preserving conceptual parity while respecting language-specific idioms and ecosystems.

Sources: [README.md:12-60](), [python/packages/core/pyproject.toml:1-66](), [python/uv.lock:27-67]()

---

## Repository Structure

Repository Organization Diagram
```mermaid
graph TB
    Root["microsoft/agent-framework"]
    
    Python["python/ uv workspace monorepo"]
    PythonPackages["python/packages/ 25+ workspace members"]
    PythonCore["agent-framework-core Agent, Workflow, Message, FunctionTool, BaseChatClient"]
    PythonIntegrations["Integration packages a2a, anthropic, openai, foundry, bedrock, claude, declarative, etc."]
    PythonSamples["python/samples/ 01-05 progressive structure"]
    PythonLock["python/uv.lock Unified dependency resolution"]
    
    DotNet["dotnet/ MSBuild solution"]
    DotNetSrc["dotnet/src/ Source packages"]
    DotNetCore["Microsoft.Agents.AI ChatClientAgent, middleware"]
    DotNetAbs["Microsoft.Agents.AI.Abstractions AIAgent, IChatClient, AITool"]
    DotNetIntegrations["Provider packages OpenAI, Foundry, Workflows"]
    DotNetSamples["dotnet/samples/ 01-05 progressive structure"]
    DotNetPkgs["Directory.Packages.props Central versioning and metadata"]
    
    CI[".github/workflows/ PR, merge, release pipelines"]
    
    Root --> Python
    Root --> DotNet
    Root --> CI
    
    Python --> PythonPackages
    Python --> PythonLock
    PythonPackages --> PythonCore
    PythonPackages --> PythonIntegrations
    Python --> PythonSamples
    
    DotNet --> DotNetSrc
    DotNet --> DotNetPkgs
    DotNetSrc --> DotNetAbs
    DotNetSrc --> DotNetCore
    DotNetSrc --> DotNetIntegrations
    DotNet --> DotNetSamples
```

The repository is structured as a monorepo supporting two major language ecosystems and their tooling systems:

| Directory                     | Description                                                                                                    |
|------------------------------|---------------------------------------------------------------------------------------------------------------|
| `python/`                    | Python implementation managed via the `uv` monorepo workspace system with 25+ packages.                        |
| `python/pyproject.toml`      | Python workspace and package metadata, including dependency and linting configuration.                         |
| `python/uv.lock`             | Centralized lock file for consistent Python dependency resolution spanning supported Python versions (3.11+).  |
| `python/packages/core/`      | Core abstractions and implementations shared by all Python packages including Agents, Workflows, Messages, and Tools. |
| `python/packages/*/`         | Integration packages for various LLM providers, developer tools, data stores, and additional features.          |
| `python/samples/`            | Sample applications illustrating progressive usage from basics to advanced orchestration and hosting.           |
| `dotnet/`                   | .NET implementation managed with MSBuild and central package versioning.                                       |
| `dotnet/src/`               | Source code for .NET framework libraries including abstractions, core runtime, and provider integrations.       |
| `dotnet/samples/`           | Sample .NET applications mirroring Python samples for agent and workflow scenarios.                            |
| `.github/workflows/`         | CI/CD pipeline definitions, validating builds, releases, and repository automation workflows.                   |

Sources: [python/pyproject.toml:70-71](), [python/uv.lock:1-20](), [dotnet/Directory.Packages.props:1-78]()

---

## Python Package Ecosystem

Python Package Dependency Graph
```mermaid
graph TB
    Meta["agent-framework Meta-package: pip install agent-framework Depends on core[all]"]
    Core["agent-framework-core Agent, Workflow, Message, FunctionTool, BaseChatClient, MCPTool"]
    
    subgraph LLM["LLM Providers"]
        OpenAI["agent-framework-openai OpenAIChatClient"]
        Foundry["agent-framework-foundry FoundryChatClient"]
        Anthropic["agent-framework-anthropic AnthropicChatClient"]
        Gemini["agent-framework-gemini GeminiChatClient"]
        Ollama["agent-framework-ollama OllamaChatClient"]
        Bedrock["agent-framework-bedrock BedrockChatClient"]
        Mistral["agent-framework-mistral MistralChatClient"]
        CopilotStudio["agent-framework-copilotstudio CopilotStudioChatClient"]
    end
    
    subgraph Data["Data & Memory"]
        AzureSearch["agent-framework-azure-ai-search AzureAISearchProvider"]
        AzureCosmos["agent-framework-azure-cosmos CosmosCheckpointStorage"]
        Redis["agent-framework-redis RedisCheckpointStorage"]
        Mem0["agent-framework-mem0 Mem0Provider"]
    end
    
    subgraph Dev["Developer Tools"]
        DevUI["agent-framework-devui DevUI debug server"]
        AGUI["agent-framework-ag-ui AG-UI protocol"]
        Declarative["agent-framework-declarative YAML agent definitions"]
        Lab["agent-framework-lab GAIA/TAU2/RL experiments"]
    end
    
    Meta --> Core
    Core --> LLM
    Core --> Data
    Core --> Dev
    Core --> Orchestration["agent-framework-orchestrations Multi-agent builders"]
```

The Python implementation is modular and extensible, with `agent-framework-core` providing foundational abstractions such as agents, workflows, messages, tools, and chat clients. Provider-specific packages implement integrations with particular LLM services, while experimental features are organized under the `agent-framework-lab` package.

Sources: [python/pyproject.toml:25-27](), [python/packages/core/pyproject.toml:1-66](), [python/uv.lock:27-67]()

---

## .NET Package Architecture

.NET Package Dependency Graph
```mermaid
graph TB
    Abstractions["Microsoft.Agents.AI.Abstractions AIAgent, IChatClient, AITool"]
    
    Core["Microsoft.Agents.AI ChatClientAgent, middleware"]
    
    subgraph Providers["LLM Provider Packages"]
        OpenAINet["Microsoft.Agents.AI.OpenAI OpenAI integration"]
        FoundryNet["Microsoft.Agents.AI.Foundry Azure AI Foundry integration"]
    end
    
    subgraph Infrastructure["Hosting & Workflows"]
        WorkflowsNet["Microsoft.Agents.AI.Workflows AgentExecutor, WorkflowExecutor"]
        DeclarativeNet["Microsoft.Agents.AI.Workflows.Declarative YAML workflow support"]
    end
    
    Abstractions --> Core
    Core --> Providers
    Core --> Infrastructure
```

The .NET implementation is organized into layers ranging from foundational abstractions (`Microsoft.Agents.AI.Abstractions`) to core runtimes (`Microsoft.Agents.AI`), provider integrations, and workflow hosting solutions.

Sources: [dotnet/Directory.Packages.props:1-78](), [README.md:12-60]()

---

## Bridging Natural Language Space to Code Entity Space

Natural Language Concepts to Python Core Code Entities
```mermaid
graph LR
    NLAgent["Agent entity"]
    NLWorkflow["Workflow orchestration"]
    NLTooling["Tools (function calls, MCP)"]
    NLChatClient["Chat client (LLM integration)"]
    
    PyAgent["agent_framework.core.Agent"]
    PyWorkflow["agent_framework.core.Workflow"]
    PyTools["agent_framework.core.FunctionTool / MCPTool"]
    PyChatClient["agent_framework.core.BaseChatClient"]
    
    NLAgent --> PyAgent
    NLWorkflow --> PyWorkflow
    NLTooling --> PyTools
    NLChatClient --> PyChatClient
```

Sources: [python/packages/core/pyproject.toml:1-33]()

Natural Language Concepts to .NET Core Code Entities
```mermaid
graph LR
    NLAgent["Agent entity"]
    NLWorkflow["Workflow orchestration"]
    NLTooling["Tools (function calls, MCP)"]
    NLChatClient["Chat client (LLM integration)"]
    
    DotNetAgent["Microsoft.Agents.AI.AIAgent"]
    DotNetWorkflow["Microsoft.Agents.AI.Workflows.Workflow"]
    DotNetTools["Microsoft.Agents.AI.AITool"]
    DotNetChatClient["Microsoft.Agents.AI.IChatClient"]
    
    NLAgent --> DotNetAgent
    NLWorkflow --> DotNetWorkflow
    NLTooling --> DotNetTools
    NLChatClient --> DotNetChatClient
```

Sources: [dotnet/Directory.Packages.props:86-100]()

---

## Sub-Topics

For detailed information, consult these child pages:

- **[Architecture at a Glance](#1.1)** — High-level architectural overview showing the layered structure of both .NET and Python implementations, their core components, and how they interrelate.
- **[Multi-Language Design Philosophy](#1.2)** — Explain the design principles behind maintaining parallel .NET and Python implementations, how they maintain conceptual parity while respecting language idioms.

Sources: [README.md:1-182](), [python/packages/core/pyproject.toml:1-66]()

---

