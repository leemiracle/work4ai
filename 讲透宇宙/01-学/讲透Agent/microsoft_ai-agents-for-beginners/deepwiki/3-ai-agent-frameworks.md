<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/ai-agents-for-beginners · page 3 AI Agent Frameworks · fetched 2026-11-13 -->

# AI Agent Frameworks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.github/prompts/git-cherrypicking.prompt.md](.github/prompts/git-cherrypicking.prompt.md)
- [00-course-setup/AzureSearch.cs](00-course-setup/AzureSearch.cs)
- [00-course-setup/AzureSearch.md](00-course-setup/AzureSearch.md)
- [00-course-setup/README.md](00-course-setup/README.md)
- [01-intro-to-ai-agents/README.md](01-intro-to-ai-agents/README.md)
- [01-intro-to-ai-agents/code_samples/01-dotnet-agent-framework.cs](01-intro-to-ai-agents/code_samples/01-dotnet-agent-framework.cs)
- [01-intro-to-ai-agents/code_samples/01-dotnet-agent-framework.md](01-intro-to-ai-agents/code_samples/01-dotnet-agent-framework.md)
- [02-explore-agentic-frameworks/README.md](02-explore-agentic-frameworks/README.md)
- [02-explore-agentic-frameworks/code_samples/02-dotnet-agent-framework.cs](02-explore-agentic-frameworks/code_samples/02-dotnet-agent-framework.cs)
- [02-explore-agentic-frameworks/code_samples/02-dotnet-agent-framework.md](02-explore-agentic-frameworks/code_samples/02-dotnet-agent-framework.md)
- [02-explore-agentic-frameworks/code_samples/02-python-agent-framework.ipynb](02-explore-agentic-frameworks/code_samples/02-python-agent-framework.ipynb)
- [02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb](02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb)
- [03-agentic-design-patterns/README.md](03-agentic-design-patterns/README.md)
- [03-agentic-design-patterns/code_samples/03-dotnet-agent-framework.cs](03-agentic-design-patterns/code_samples/03-dotnet-agent-framework.cs)
- [03-agentic-design-patterns/code_samples/03-dotnet-agent-framework.md](03-agentic-design-patterns/code_samples/03-dotnet-agent-framework.md)
- [04-tool-use/README.md](04-tool-use/README.md)
- [04-tool-use/code_samples/04-dotnet-agent-framework.cs](04-tool-use/code_samples/04-dotnet-agent-framework.cs)
- [04-tool-use/code_samples/04-dotnet-agent-framework.md](04-tool-use/code_samples/04-dotnet-agent-framework.md)
- [05-agentic-rag/README.md](05-agentic-rag/README.md)
- [06-building-trustworthy-agents/README.md](06-building-trustworthy-agents/README.md)
- [06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb](06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb)
- [07-planning-design/README.md](07-planning-design/README.md)
- [08-multi-agent/README.md](08-multi-agent/README.md)
- [09-metacognition/README.md](09-metacognition/README.md)
- [10-ai-agents-production/README.md](10-ai-agents-production/README.md)
- [README.md](README.md)
- [global.json](global.json)
- [requirements.txt](requirements.txt)
- [translations/en/02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb](translations/en/02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb)
- [translations/en/06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb](translations/en/06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb)
- [translations/es/02-explore-agentic-frameworks/code_samples/02-python-agent-framework.ipynb](translations/es/02-explore-agentic-frameworks/code_samples/02-python-agent-framework.ipynb)
- [translations/es/02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb](translations/es/02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb)
- [translations/es/06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb](translations/es/06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb)
- [translations/fr/02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb](translations/fr/02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb)
- [translations/fr/06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb](translations/fr/06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb)

</details>



This page provides a high-level comparison of the four major AI agent frameworks covered in the course. These frameworks provide the abstractions and tools necessary to simplify the creation, deployment, and management of complex AI systems [02-explore-agentic-frameworks/README.md:7-9]().

## Framework Overview

The course focuses on four primary frameworks, each optimized for different developer needs and architectural requirements. These range from research-focused multi-agent systems to enterprise-grade cloud services [02-explore-agentic-frameworks/README.md:17-19]().

### Framework Capabilities Comparison

```mermaid
graph TB
    subgraph "AI Agent Frameworks"
        direction TB
        AutoGen["AutoGen Framework"]
        SK["Semantic Kernel"]
        AAAS["Azure AI Agent Service"]
        MAF["Microsoft Agent Framework"]
    end

    subgraph "Core Capabilities"
        direction TB
        MultiAgent["Multi-agent systems"]
        Tools["Tool integration"]
        Memory["Context management"]
        LLM["LLM orchestration"]
        Security["Enterprise security"]
        Workflows["Workflow orchestration"]
    end

    AutoGen --> MultiAgent
    AutoGen --> Tools
    SK --> Tools
    SK --> Memory
    SK --> LLM
    AAAS --> Security
    AAAS --> Tools
    AAAS --> LLM
    MAF --> Workflows
    MAF --> MultiAgent
    MAF --> Tools

    subgraph "Primary Use Cases"
        direction TB
        Research["Research & Experimentation"]
        Enterprise["Production SDK"]
        Cloud["Managed Service"]
        DotNet[".NET-focused Development"]
    end

    AutoGen --> Research
    SK --> Enterprise
    AAAS --> Cloud
    MAF --> DotNet
```
Sources: [02-explore-agentic-frameworks/README.md:30-49](), [README.md:68-76]()

---

## [AutoGen Framework](#3.1)
AutoGen is an open-source framework from Microsoft Research designed for building event-driven, distributed multi-agent applications. It excels in scenarios requiring complex collaboration between multiple specialized agents [02-explore-agentic-frameworks/README.md:280-285]().

- **Architecture**: Based on the Actor Model of concurrent computation where agents communicate via asynchronous message passing [02-explore-agentic-frameworks/README.md:300-303]().
- **Key Entities**: `AssistantAgent` for task execution and `UserProxyAgent` for human-in-the-loop interaction.
- **Best For**: Research, code generation, and democratic multi-agent group chats.

For details, see [AutoGen Framework](#3.1).

---

## [Semantic Kernel Framework](#3.2)
Semantic Kernel is an enterprise-ready AI orchestration SDK that integrates LLMs with conventional programming languages. It uses a "Kernel" to manage plugins, memory, and AI connectors [02-explore-agentic-frameworks/README.md:397-402]().

- **Architecture**: Centered around the `Kernel` object which acts as the central hub for services and plugins.
- **Key Entities**: `ChatCompletionAgent` for agentic behavior and the `@kernel_function` decorator for defining tool logic [02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb:47-50]().
- **Best For**: Integrating AI into existing enterprise applications and modular plugin development.

For details, see [Semantic Kernel Framework](#3.2).

---

## [Azure AI Agent Service](#3.3)
Azure AI Agent Service is a managed cloud platform (part of Azure AI Foundry) designed for building, deploying, and scaling high-quality AI agents [02-explore-agentic-frameworks/README.md:554-560]().

- **Architecture**: A managed service that handles state, security, and tool execution (like Code Interpreter or Bing Search) on the server side.
- **Key Entities**: `AzureAIProjectAgentProvider` for authentication and agent management [02-explore-agentic-frameworks/README.md:67-76]().
- **Best For**: Enterprise-grade security, managed infrastructure, and rapid deployment within the Azure ecosystem.

For details, see [Azure AI Agent Service](#3.3).

---

## [Microsoft Agent Framework](#3.4)
The Microsoft Agent Framework (MAF) is a .NET-focused framework (with Python support) designed for building production-ready agents that require strict workflow orchestration [README.md:74-75]().

- **Architecture**: Focuses on `WorkflowBuilder` patterns (sequential, concurrent, or conditional) and stateful execution [07-planning-design/README.md:110-120]().
- **Key Entities**: `AgentExecutor` for running tasks and a middleware system for intercepting agent actions.
- **Best For**: Complex, multi-step business processes and .NET enterprise environments.

For details, see [Microsoft Agent Framework](#3.4).

---

## Framework Selection Guide

### Bridging Natural Language to Code
The following diagram maps high-level agent requirements to the specific code entities used across frameworks to implement them.

```mermaid
graph LR
    subgraph "Natural Language Requirement"
        R1["'I need multiple agents talking'"]
        R2["'I need to call a specific function'"]
        R3["'I need a managed cloud thread'"]
        R4["'I need a structured workflow'"]
    end

    subgraph "Code Entity Space"
        E1["AutoGen: GroupChatManager"]
        E2["SK: @kernel_function"]
        E3["Azure: project_client.agents.create_thread()"]
        E4["MAF: WorkflowBuilder()"]
    end

    R1 --> E1
    R2 --> E2
    R3 --> E3
    R4 --> E4
```
Sources: [02-explore-agentic-frameworks/README.md:679-685](), [07-planning-design/README.md:84-108](), [02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb:96-97]()

### Comparison Table

| Feature | AutoGen | Semantic Kernel | Azure AI Agent Service | Microsoft Agent Framework |
| :--- | :--- | :--- | :--- | :--- |
| **Primary Language** | Python | C# / Python | Language Agnostic (REST/SDK) | .NET / Python |
| **Tool Calling** | `FunctionTool` | `@kernel_function` | `ToolSet` / Managed Tools | `@executor` / `ai_function` |
| **State Management** | Local/Distributed | `ChatHistory` | Managed `Thread` | `WorkflowContext` |
| **Deployment** | Self-hosted | Self-hosted | Azure Managed | Self-hosted / Azure |

Sources: [02-explore-agentic-frameworks/README.md:703-733](), [07-planning-design/README.md:152-160](), [00-course-setup/README.md:87-93]()

### Decision Tree for Selection

```mermaid
graph TD
    A["Start Project"] --> B{"Managed or Self-Hosted?"}
    B -- "Managed" --> C["Azure AI Agent Service"]
    B -- "Self-Hosted" --> D{"Primary Language?"}
    D -- ".NET" --> E["Microsoft Agent Framework"]
    D -- "Python" --> F{"Multi-Agent Focus?"}
    F -- "High (Actor Model)" --> G["AutoGen"]
    F -- "General Orchestration" --> H["Semantic Kernel"]
```
Sources: [02-explore-agentic-frameworks/README.md:708-725](), [README.md:68-77]()

---

