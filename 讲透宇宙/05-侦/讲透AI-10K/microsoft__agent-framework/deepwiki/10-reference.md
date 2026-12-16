<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/agent-framework · page 10 Reference · fetched 2026-11-19 -->

# Reference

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
- [python/samples/community-projects.md](python/samples/community-projects.md)
- [skills/agent-framework-builder-python/SKILL.md](skills/agent-framework-builder-python/SKILL.md)
- [skills/agent-framework-builder-python/references/agent-builder.md](skills/agent-framework-builder-python/references/agent-builder.md)
- [skills/agent-framework-builder-python/references/declarative.md](skills/agent-framework-builder-python/references/declarative.md)
- [skills/agent-framework-builder-python/references/evaluation.md](skills/agent-framework-builder-python/references/evaluation.md)

</details>



This page provides high-level reference materials for the Microsoft Agent Framework, including responsible AI guidance, comprehensive sample application catalogs for both .NET and Python implementations, and additional resources. For detailed implementation architecture, see [Implementation Architecture](#7). For development and contribution guidelines, see [Development Guide](#9).

Sources: [README.md:1-15]()

## Responsible AI and Transparency

The Microsoft Agent Framework is built with responsible AI principles in mind, serving as a development framework for building AI-powered business applications, coordinating multi-agent collaboration, and automating workflows.

**Key Considerations**:
- **LLM Limitations**: The framework inherits common LLM limitations including data biases, lack of contextual understanding, and potential for content harms.
- **Mitigation**: Users are encouraged to maintain human oversight for critical decisions, implement content moderation, and use safety metaprompts.
- **Governance**: Integration with Microsoft Purview provides policy evaluation and content auditing capabilities.
- **Transparency**: Clear accountability mechanisms should be established to trace the decision-making process of collaborating agents.

For details, see [Responsible AI and Transparency](#10.1).

Sources: [README.md:12-15]()

## Sample Applications Overview

The framework provides extensive sample applications demonstrating core concepts, integration patterns, and deployment strategies across both language implementations [dotnet/samples/README.md:1-21](), [README.md:43-53](). Samples are organized by complexity and concept, ranging from basic setup to complex multi-agent workflows.

### Sample Organization Structure

```mermaid
graph TB
    subgraph "SampleApplications"
        direction TB
        DotNet["dotnet/samples/"]
        Python["python/samples/"]
    end
    
    subgraph DotNetSamples ["DotNetCategories"]
        DotNetGS["01-get-started/"]
        DotNetAgents["02-agents/"]
        DotNetWorkflows["03-workflows/"]
        DotNetHosting["04-hosting/"]
        DotNetE2E["05-end-to-end/"]
    end
    
    subgraph PythonSamples ["PythonCategories"]
        PyStart["01-get-started/"]
        PyAgents["02-agents/"]
        PyWorkflows["03-workflows/"]
        PyHosting["04-hosting/"]
        PyE2E["05-end-to-end/"]
    end
    
    DotNet --> DotNetGS
    Python --> PyStart
```

Sources: [dotnet/samples/README.md:1-21]()

### .NET Sample Catalog

The .NET samples utilize classes like `ChatClientAgent` and `AIAgent` subclasses for remote proxies. For details, see [Sample Applications](#10.2).

**Progressive Learning Paths**:

```mermaid
graph LR
    subgraph "BasicDotNetGetStarted"
        Step01["01_hello_agent"]
        Step02["02_add_tools"]
        Step03["03_multi_turn"]
        Step04["04_memory"]
        Step05["05_first_workflow"]
    end
    
    Step01 --> Step02 --> Step03 --> Step04 --> Step05
```

**Key Sample Highlights**:
- **01_hello_agent**: Basic agent creation and execution using client configurations [dotnet/samples/README.md:29-29]().
- **Memory Integration**: Advanced memory patterns including `AIContextProvider` for session-based memory [dotnet/samples/README.md:32-32]().
- **Provider Support**: Specific samples showing how to create an agent instance for a selection of providers [dotnet/samples/README.md:42-42]().
- **Telemetry**: Demo showcasing OpenTelemetry integration with Azure OpenAI and .NET Aspire dashboards [dotnet/samples/README.md:43-43]().

Sources: [dotnet/samples/README.md:25-52]()

### Python Sample Catalog

Python samples are organized with a progressive structure allowing developers to explore setup, tools, and multi-turn interactions. For details, see [Sample Applications](#10.2).

**Getting Started Progression**:

```mermaid
graph LR
    subgraph "PythonSetupAndGettingStarted"
        File01["FoundryChatClient"]
        File02["Agent"]
        File03["AgentSession"]
        File04["ContextProvider"]
        File05["WorkflowBuilder"]
    end
    
    File01 --> File02 --> File03 --> File04 --> File05
```

**Advanced Patterns**:
- **Tooling**: Comprehensive use of decorated functions via `@tool` for tool execution.
- **Multi-Turn Context**: Managing state across interactions using `AgentSession`.
- **Hosting & Orchestration**: Deployment patterns including functional and graph workflows.

Sources: [README.md:43-53]()

## Provider Sample Cross-Reference

The framework provides specific clients and samples for major AI providers:

| Provider | .NET Client / Sample | Python Client / Sample |
|----------|-----------------|-------------------|
| **OpenAI** | `OpenAIClient` / GetResponsesClient | `OpenAIChatClient` |
| **Azure OpenAI** | `AzureOpenAIClient` | `OpenAIChatClient` (Azure mode) |
| **Azure AI Foundry** | `FoundryChatClient` | `FoundryChatClient` |

Sources: [dotnet/README.md:18-22](), [README.md:46-47]()

## Additional Resources

### Documentation Links
- **MS Learn Documentation**: [learn.microsoft.com/agent-framework](https://learn.microsoft.com/agent-framework/) [README.md:6-6]()
- **Official Blog**: [devblogs.microsoft.com/agent-framework/](https://devblogs.microsoft.com/agent-framework/) [README.md:41-41]()

### Package Distribution
- **Python (PyPI)**: `agent-framework`, `agent-framework-core`, `agent-framework-foundry` [README.md:7-7]()
- **.NET (NuGet)**: `Microsoft.Agents.AI`, `Microsoft.Agents.AI.Foundry` [README.md:8-8](), [README.md:94-94]()

### Support Policy
Support is limited to GitHub Issues unless the issue arises from Azure AI services under a unified support agreement, in which case Microsoft support organizations handle it.

Sources: [README.md:5-9]()

---

