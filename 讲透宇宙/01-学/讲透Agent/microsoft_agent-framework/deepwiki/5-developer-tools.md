<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/agent-framework · page 5 Developer Tools · fetched 2026-11-13 -->

# Developer Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/packages/devui/agent_framework_devui/_conversations.py](python/packages/devui/agent_framework_devui/_conversations.py)
- [python/packages/devui/agent_framework_devui/_discovery.py](python/packages/devui/agent_framework_devui/_discovery.py)
- [python/packages/devui/agent_framework_devui/_executor.py](python/packages/devui/agent_framework_devui/_executor.py)
- [python/packages/devui/agent_framework_devui/_mapper.py](python/packages/devui/agent_framework_devui/_mapper.py)
- [python/packages/devui/agent_framework_devui/_server.py](python/packages/devui/agent_framework_devui/_server.py)
- [python/packages/devui/agent_framework_devui/_utils.py](python/packages/devui/agent_framework_devui/_utils.py)
- [python/packages/devui/agent_framework_devui/models/_openai_custom.py](python/packages/devui/agent_framework_devui/models/_openai_custom.py)
- [python/packages/devui/agent_framework_devui/ui/assets/index.css](python/packages/devui/agent_framework_devui/ui/assets/index.css)
- [python/packages/devui/agent_framework_devui/ui/assets/index.js](python/packages/devui/agent_framework_devui/ui/assets/index.js)
- [python/packages/devui/frontend/src/App.tsx](python/packages/devui/frontend/src/App.tsx)
- [python/packages/devui/frontend/src/components/features/agent/agent-view.tsx](python/packages/devui/frontend/src/components/features/agent/agent-view.tsx)
- [python/packages/devui/frontend/src/components/features/agent/message-renderers/OpenAIContentRenderer.tsx](python/packages/devui/frontend/src/components/features/agent/message-renderers/OpenAIContentRenderer.tsx)
- [python/packages/devui/frontend/src/components/features/workflow/execution-timeline.tsx](python/packages/devui/frontend/src/components/features/workflow/execution-timeline.tsx)
- [python/packages/devui/frontend/src/components/features/workflow/index.ts](python/packages/devui/frontend/src/components/features/workflow/index.ts)
- [python/packages/devui/frontend/src/components/features/workflow/schema-form-renderer.tsx](python/packages/devui/frontend/src/components/features/workflow/schema-form-renderer.tsx)
- [python/packages/devui/frontend/src/components/features/workflow/workflow-input-form.tsx](python/packages/devui/frontend/src/components/features/workflow/workflow-input-form.tsx)
- [python/packages/devui/frontend/src/components/features/workflow/workflow-view.tsx](python/packages/devui/frontend/src/components/features/workflow/workflow-view.tsx)
- [python/packages/devui/frontend/src/components/layout/settings-modal.tsx](python/packages/devui/frontend/src/components/layout/settings-modal.tsx)
- [python/packages/devui/frontend/src/services/api.ts](python/packages/devui/frontend/src/services/api.ts)
- [python/packages/devui/frontend/src/stores/devuiStore.ts](python/packages/devui/frontend/src/stores/devuiStore.ts)
- [python/packages/devui/frontend/src/types/index.ts](python/packages/devui/frontend/src/types/index.ts)
- [python/packages/devui/frontend/src/types/openai.ts](python/packages/devui/frontend/src/types/openai.ts)
- [python/packages/devui/frontend/src/utils/workflow-utils.ts](python/packages/devui/frontend/src/utils/workflow-utils.ts)
- [python/packages/devui/tests/devui/test_approval_validation.py](python/packages/devui/tests/devui/test_approval_validation.py)
- [python/packages/devui/tests/devui/test_conversations.py](python/packages/devui/tests/devui/test_conversations.py)
- [python/packages/devui/tests/devui/test_discovery.py](python/packages/devui/tests/devui/test_discovery.py)
- [python/packages/devui/tests/devui/test_mapper.py](python/packages/devui/tests/devui/test_mapper.py)
- [python/packages/devui/tests/devui/test_multimodal_workflow.py](python/packages/devui/tests/devui/test_multimodal_workflow.py)
- [python/packages/devui/tests/devui/test_schema_generation.py](python/packages/devui/tests/devui/test_schema_generation.py)
- [python/packages/devui/tests/devui/test_server.py](python/packages/devui/tests/devui/test_server.py)

</details>



The Microsoft Agent Framework provides comprehensive tooling to streamline agent and workflow development, testing, and debugging across both .NET and Python implementations. This page serves as a high-level overview of the available developer tools and how they integrate into the development lifecycle.

Sources: [python/packages/devui/agent_framework_devui/_server.py:68-117](), [python/packages/devui/agent_framework_devui/_executor.py:45-77]()

## Overview

The framework includes several developer-focused tooling categories designed to accelerate inner-loop iteration, maintain code quality, and simplify debugging:

| Tool Category | Purpose | Detailed Coverage |
|---------------|---------|-------------------|
| **DevUI** | Interactive web-based interface for testing and debugging agents and workflows | [DevUI Developer Interface](#5.1) |
| **VS Code Configuration** | Preconfigured settings, tasks, and devcontainers for Python and .NET | [VS Code Configuration](#5.2) |
| **Agent Skills Authoring Kits** | Skill packs (`SKILL.md`) and reference documentation for AI coding agents | [Agent Skills Authoring Kits](#5.3) |
| **Package Management** | Workspace and dependency management with `uv` (Python) and NuGet (.NET) | Section 7.1.1, Section 7.2.1 |
| **Task Automation** | Task orchestration for formatting, linting, and testing | Section 7.2.4 |

Sources: [python/packages/devui/agent_framework_devui/_server.py:68-117](), [python/packages/devui/agent_framework_devui/_executor.py:45-77]()

## Developer Tools Architecture

The following diagrams illustrate how abstract development concepts map to the concrete code entities implementing developer tooling within the codebase.

Title: "DevUI Bridge: Natural Language to Code Entity Space"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"["Natural Language Space (Developer Concepts)"]
        WebDebugger["Web Debugger (DevUI)"]
        AutoFormatting["Auto-Formatting (Ruff/dotnet-format)"]
        TypeSafety["Type Safety (Pyright/C# Dev Kit)"]
    end

    subgraph "CodeEntitySpace"["Code Entity Space (Implementation)"]
        subgraph "DevUI_Backend_Python"["DevUI Backend (Python)"]
            DevServer["_server.py: DevServer"]
            Executor["_executor.py: AgentFrameworkExecutor"]
            Discovery["_discovery.py: EntityDiscovery"]
            Mapper["_mapper.py: MessageMapper"]
        end

        subgraph "DevUI_Frontend_React"["DevUI Frontend (React)"]
            APIClient["api.ts: ApiClient"]
        end
    end

    WebDebugger <==> APIClient
    APIClient <==> DevServer
    
    DevServer --> Discovery
    DevServer --> Executor
    Executor --> Mapper
```

Sources: [python/packages/devui/agent_framework_devui/_server.py:68-117](), [python/packages/devui/agent_framework_devui/_executor.py:45-77](), [python/packages/devui/frontend/src/services/api.ts:132-170]()

Title: "Execution Flow: Agent Interface to Internal Logic"
```mermaid
graph LR
    subgraph "CodeEntitySpace"["Code Entity Space"]
        Discovery["_discovery.py: EntityDiscovery"]
        Executor["_executor.py: AgentFrameworkExecutor"]
        Mapper["_mapper.py: MessageMapper"]
        ConvStore["_conversations.py: ConversationStore"]
    end

    Discovery -- "discover_entities()" --> Executor
    Executor -- "execute_streaming()" --> Mapper
    Executor -- "manages" --> ConvStore
    Mapper -- "maps to" --> OpenAI_Format["OpenAI Compatibility Layer"]
```

Sources: [python/packages/devui/agent_framework_devui/_executor.py:45-77](), [python/packages/devui/agent_framework_devui/_discovery.py:36-64](), [python/packages/devui/agent_framework_devui/_mapper.py:184-187](), [python/packages/devui/agent_framework_devui/_conversations.py:64-70]()

## DevUI Developer Interface

DevUI is a web-based developer interface designed to facilitate local inspection, testing, and debugging of agents and workflows. It provides an OpenAI-compatible API backend (`DevServer`) paired with a React frontend that handles real-time streaming, conversation session tracking, and tool execution approval flows [python/packages/devui/agent_framework_devui/_server.py:68-117]().

The backend uses `EntityDiscovery` to locate and lazily load agent definitions from directories [python/packages/devui/agent_framework_devui/_discovery.py:36-64](), while `AgentFrameworkExecutor` manages run execution, instrumentation setup, and tool safety checks (`_pending_approvals`) [python/packages/devui/agent_framework_devui/_executor.py:45-77](). For enhanced security when bound to non-loopback hosts, authentication tokens are strictly enforced [python/packages/devui/agent_framework_devui/_server.py:108-110]().

For details, see [DevUI Developer Interface](#5.1).

Sources: [python/packages/devui/agent_framework_devui/_server.py:68-117](), [python/packages/devui/agent_framework_devui/_executor.py:45-77](), [python/packages/devui/agent_framework_devui/_discovery.py:36-64]()

## VS Code Configuration

The framework includes workspace-level configurations to standardize editor behavior across development environments. These configurations enable strict type checking, consistent code formatting, and streamlined integration with task runners.

Settings provide preconfigured support for tools such as Ruff and Pyright in Python, along with automated code analysis and spell-checking configurations to maintain high code quality standards across the monorepo [python/packages/devui/agent_framework_devui/_server.py:68-81]().

For details, see [VS Code Configuration](#5.2).

Sources: [python/packages/devui/agent_framework_devui/_server.py:68-81]()

## Agent Skills Authoring Kits

The Agent Skills Authoring Kits provide structured guidance, `SKILL.md` instruction packs, and reference docs designed to guide AI coding agents and human developers working within the repository. These include top-level kits like `agent-framework-builder-dotnet` and `agent-framework-builder-python` located under the `skills/` directory, as well as repository-wide and per-package `.github/skills` configurations.

For details, see [Agent Skills Authoring Kits](#5.3).

Sources: [python/packages/devui/agent_framework_devui/_discovery.py:36-64]()

---

