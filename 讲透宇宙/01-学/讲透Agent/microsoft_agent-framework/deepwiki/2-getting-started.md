<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/agent-framework · page 2 Getting Started · fetched 2026-11-13 -->

# Getting Started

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
- [dotnet/README.md](dotnet/README.md)
- [dotnet/samples/README.md](dotnet/samples/README.md)
- [dotnet/samples/community-projects.md](dotnet/samples/community-projects.md)
- [go/README.md](go/README.md)
- [python/packages/azure-cosmos-memory/AGENTS.md](python/packages/azure-cosmos-memory/AGENTS.md)
- [python/samples/01-get-started/01_hello_agent.py](python/samples/01-get-started/01_hello_agent.py)
- [python/samples/01-get-started/02_add_tools.py](python/samples/01-get-started/02_add_tools.py)
- [python/samples/01-get-started/03_multi_turn.py](python/samples/01-get-started/03_multi_turn.py)
- [python/samples/01-get-started/04_memory.py](python/samples/01-get-started/04_memory.py)
- [python/samples/01-get-started/05a_functional_workflow_basics.py](python/samples/01-get-started/05a_functional_workflow_basics.py)
- [python/samples/01-get-started/05b_functional_workflow_with_agents.py](python/samples/01-get-started/05b_functional_workflow_with_agents.py)
- [python/samples/01-get-started/05c_first_graph_workflow.py](python/samples/01-get-started/05c_first_graph_workflow.py)
- [python/samples/01-get-started/06_agent_harness.py](python/samples/01-get-started/06_agent_harness.py)
- [python/samples/01-get-started/README.md](python/samples/01-get-started/README.md)
- [python/samples/README.md](python/samples/README.md)
- [python/samples/community-projects.md](python/samples/community-projects.md)
- [skills/agent-framework-builder-python/SKILL.md](skills/agent-framework-builder-python/SKILL.md)
- [skills/agent-framework-builder-python/references/agent-builder.md](skills/agent-framework-builder-python/references/agent-builder.md)
- [skills/agent-framework-builder-python/references/declarative.md](skills/agent-framework-builder-python/references/declarative.md)
- [skills/agent-framework-builder-python/references/evaluation.md](skills/agent-framework-builder-python/references/evaluation.md)

</details>



This page provides quick entry points for developers starting with the Microsoft Agent Framework (MAF) across .NET and Python implementations [README.md:12-14](). It outlines installation prerequisites, high-level framework architecture, and points to language-specific guides for creating your first agent.

For detailed step-by-step instructions, see the child pages:
- **[.NET Quick Start](#2.1)** — Step-by-step guide to creating your first .NET agent, package installation, and running conversations [dotnet/README.md:1-25]().
- **[Python Quick Start](#2.2)** — Step-by-step guide to creating your first Python agent, package installation with `uv` or `pip`, and running conversations [python/samples/01-get-started/README.md:1-33]().

---

## Installation and Prerequisites

Building agents with the framework requires configuring your environment for your chosen LLM provider (such as Azure OpenAI, OpenAI, or Microsoft Foundry) [README.md:14](). Both Python and .NET provide modular package structures so you can install only the dependencies you need [python/README.md:5-38](), [README.md:80-97]().

For Python, standard installations can be managed via `pip` or `uv` workspace environments, installing core packages or specific provider integrations [python/samples/README.md:48-55](). For .NET, core capabilities are distributed via NuGet packages such as `Microsoft.Agents.AI` alongside Azure identity and project packages [README.md:89-97]().

Sources: [README.md:12-97](), [python/samples/README.md:48-55]()

---

## Framework Architecture Overview

To understand how high-level agent behaviors map to concrete software components, the framework bridges natural language interactions with executable code entities [README.md:12-14]().

### Natural Language Space to Code Entity Space

The following diagram illustrates how user prompts and instructions map to framework code entities:

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Prompt["SystemInstructions"]
        NL_User["UserQuery"]
        NL_Tool["ToolCapabilities"]
    end

    subgraph "Code Entity Space"
        AgentEntity["Agent / AIAgent"]
        ClientEntity["BaseChatClient / IChatClient"]
        ToolEntity["@tool / AIFunction"]
        SessionEntity["AgentSession"]
    end

    NL_Prompt -.-> AgentEntity
    NL_User -.-> SessionEntity
    NL_Tool -.-> ToolEntity
    AgentEntity --> ClientEntity
    AgentEntity --> SessionEntity
    ClientEntity -.-> ToolEntity
```

Sources: [README.md:14](), [python/samples/01-get-started/04_memory.py:51-60]()

### Chat Client Provider Abstraction

To support provider flexibility without code rewrites, the framework abstracts model interactions behind client protocols:

```mermaid
graph LR
    subgraph "Natural Language Space"
        ModelInput["ModelPrompt"]
    end

    subgraph "Code Entity Space"
        CoreClient["BaseChatClient / IChatClient"]
        Foundry["FoundryChatClient"]
        OpenAI["OpenAIChatClient"]
        AzureOpenAI["AzureOpenAIChatClient"]
    end

    ModelInput --> CoreClient
    CoreClient --> Foundry
    CoreClient --> OpenAI
    CoreClient --> AzureOpenAI
```

Sources: [README.md:14](), [python/samples/01-get-started/04_memory.py:51-60]()

---

## Language-Specific Quick Starts

To dive directly into code examples, package setup, and running your first conversations, proceed to the respective language guides:

- **[.NET Quick Start](#2.1)**: Review package installation via NuGet, setting up `OpenAIClient`, and creating an agent via `AsAIAgent()` [dotnet/README.md:3-25]().
- **[Python Quick Start](#2.2)**: Review package installation using `pip`/`uv`, configuring `FoundryChatClient` or `OpenAIChatClient`, and executing asynchronous agent runs [python/samples/01-get-started/README.md:8-32](), [python/samples/01-get-started/04_memory.py:51-60]().

Sources: [dotnet/README.md:3-25](), [python/samples/01-get-started/README.md:8-32]()

---

