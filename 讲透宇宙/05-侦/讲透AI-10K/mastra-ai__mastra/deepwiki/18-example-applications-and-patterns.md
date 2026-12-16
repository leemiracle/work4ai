<!-- source: DeepWiki mcp.deepwiki.com · repo mastra-ai/mastra · page 18 Example Applications and Patterns · fetched 2026-11-19 -->

# Example Applications and Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e-tests/_local-registry-setup/pnpm-lock.yaml](e2e-tests/_local-registry-setup/pnpm-lock.yaml)
- [e2e-tests/_local-registry-setup/pnpm-workspace.yaml](e2e-tests/_local-registry-setup/pnpm-workspace.yaml)
- [e2e-tests/commonjs/commonjs.test.ts](e2e-tests/commonjs/commonjs.test.ts)
- [e2e-tests/commonjs/pnpm-lock.yaml](e2e-tests/commonjs/pnpm-lock.yaml)
- [e2e-tests/commonjs/template/package.json](e2e-tests/commonjs/template/package.json)
- [e2e-tests/create-mastra/pnpm-lock.yaml](e2e-tests/create-mastra/pnpm-lock.yaml)
- [e2e-tests/deployers/pnpm-lock.yaml](e2e-tests/deployers/pnpm-lock.yaml)
- [e2e-tests/experiment-worker/fixtures/native/package.json](e2e-tests/experiment-worker/fixtures/native/package.json)
- [e2e-tests/experiment-worker/fixtures/postgres/package.json](e2e-tests/experiment-worker/fixtures/postgres/package.json)
- [e2e-tests/experiment-worker/fixtures/resources/package.json](e2e-tests/experiment-worker/fixtures/resources/package.json)
- [e2e-tests/experiment-worker/fixtures/runtime/package.json](e2e-tests/experiment-worker/fixtures/runtime/package.json)
- [e2e-tests/experiment-worker/fixtures/yarn/package.json](e2e-tests/experiment-worker/fixtures/yarn/package.json)
- [e2e-tests/experiment-worker/pnpm-lock.yaml](e2e-tests/experiment-worker/pnpm-lock.yaml)
- [e2e-tests/experiment-worker/pnpm-workspace.yaml](e2e-tests/experiment-worker/pnpm-workspace.yaml)
- [e2e-tests/monorepo/pnpm-lock.yaml](e2e-tests/monorepo/pnpm-lock.yaml)
- [e2e-tests/monorepo/template/package.json](e2e-tests/monorepo/template/package.json)
- [e2e-tests/no-bundling/pnpm-lock.yaml](e2e-tests/no-bundling/pnpm-lock.yaml)
- [e2e-tests/no-bundling/template/package.json](e2e-tests/no-bundling/template/package.json)
- [e2e-tests/type-check/pnpm-lock.yaml](e2e-tests/type-check/pnpm-lock.yaml)
- [e2e-tests/workspace-tools/pnpm-lock.yaml](e2e-tests/workspace-tools/pnpm-lock.yaml)
- [e2e-tests/workspace-tools/pnpm-workspace.yaml](e2e-tests/workspace-tools/pnpm-workspace.yaml)
- [examples/agent/pnpm-workspace.yaml](examples/agent/pnpm-workspace.yaml)
- [examples/evals-with-memory/pnpm-workspace.yaml](examples/evals-with-memory/pnpm-workspace.yaml)
- [package.json](package.json)
- [packages/agent-builder/integration-tests/package.json](packages/agent-builder/integration-tests/package.json)
- [packages/agent-builder/integration-tests/pnpm-lock.yaml](packages/agent-builder/integration-tests/pnpm-lock.yaml)
- [packages/mcp/integration-tests/package.json](packages/mcp/integration-tests/package.json)
- [packages/mcp/integration-tests/pnpm-lock.yaml](packages/mcp/integration-tests/pnpm-lock.yaml)
- [packages/mcp/integration-tests/pnpm-workspace.yaml](packages/mcp/integration-tests/pnpm-workspace.yaml)
- [packages/memory/integration-tests/package.json](packages/memory/integration-tests/package.json)
- [packages/memory/integration-tests/pnpm-lock.yaml](packages/memory/integration-tests/pnpm-lock.yaml)
- [packages/memory/integration-tests/pnpm-workspace.yaml](packages/memory/integration-tests/pnpm-workspace.yaml)
- [packages/playground/e2e/kitchen-sink/package.json](packages/playground/e2e/kitchen-sink/package.json)
- [packages/playground/e2e/kitchen-sink/pnpm-lock.yaml](packages/playground/e2e/kitchen-sink/pnpm-lock.yaml)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [scripts/gh-issue-triage/package-lock.json](scripts/gh-issue-triage/package-lock.json)
- [scripts/gh-issue-triage/package.json](scripts/gh-issue-triage/package.json)
- [voice/azure/package.json](voice/azure/package.json)
- [voice/gladia/package.json](voice/gladia/package.json)
- [voice/murf/package.json](voice/murf/package.json)
- [voice/murf/src/index.ts](voice/murf/src/index.ts)
- [workflows/inngest/CHANGELOG.md](workflows/inngest/CHANGELOG.md)
- [workflows/inngest/package.json](workflows/inngest/package.json)

</details>



This document provides a high-level overview of the reference implementations and project templates available in the Mastra codebase. These examples demonstrate common architectural patterns, tool integrations, and system configurations for building AI-native applications leveraging Mastra’s core capabilities such as agents, workflows, tools, and memory.

The goal is to expose patterns that bridge abstract AI application goals with concrete code artifacts, providing both a conceptual map and practical starting points for building AI-powered solutions.

For detailed implementation guides, see the child pages:
- [Core Example Patterns](#18.1) — Detailed walkthroughs of foundational patterns including agents, evals, RAG, and scorers with practical examples.
- [Project Templates](#18.2) — Reference production-ready templates such as browsing agents, chat-with-PDF, deep search, GitHub review agent, Slack agent, and instructions on using and contributing new templates.

Sources: [package.json:41-43](), [pnpm-workspace.yaml:18-29]()

---

## High-Level Architecture of Examples

Mastra examples act as a bridge between natural language application requirements and corresponding code entities. This mapping illustrates how broad user intents and workflow needs translate into classes, workflows, agents, and storage components within the codebase—particularly within the `examples/agent` directory.

### Concept to Code Mapping

Title: "Concept to Code Mapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserIntent["\"I want a chef assistant\""]
        ProcessDef["\"Moderate user input\""]
        DataNeeds["\"Persist chat history\""]
        MCPNeeds["\"Connect to external apps\""]
        SandboxNeeds["\"Execute code in isolated environment\""]
    end

    subgraph "CodeEntitySpace"
        AgentClass["chefModelV2Agent<br/>(examples/agent/src/mastra/agents/model-v2-agent.ts)"]
        WorkflowClass["contentModerationWorkflow<br/>(examples/agent/src/mastra/workflows/content-moderation.ts)"]
        StorageClass["LibSQLStore<br/>(examples/agent/src/mastra/index.ts)"]
        MCPClientClass["MCPClient<br/>(examples/agent/src/mastra/index.ts)"]
        WorkspaceClass["Workspace<br/>(examples/agent/src/mastra/agents/model-v2-agent.ts)"]
        LocalFilesystemClass["LocalFilesystem<br/>(examples/agent/src/mastra/agents/model-v2-agent.ts)"]
    end

    UserIntent --> AgentClass
    ProcessDef --> WorkflowClass
    DataNeeds --> StorageClass
    MCPNeeds --> MCPClientClass
    SandboxNeeds --> WorkspaceClass
    WorkspaceClass --> LocalFilesystemClass
```
This diagram helps engineers quickly locate where to look in code for specific functionality or patterns referenced in natural language requirements.

Sources: [examples/agent/src/mastra/agents/model-v2-agent.ts:86-131](), [examples/agent/src/mastra/workflows/content-moderation.ts:186-192](), [examples/agent/src/mastra/index.ts:127-130](), [examples/agent/src/mastra/index.ts:63-71](), [examples/agent/src/mastra/agents/model-v2-agent.ts:30-34]()

---

## Core Example Patterns

The `examples/agent` directory contains reference implementations that demonstrate the foundational patterns of the Mastra framework. These include the creation and composition of agents, use of workflows as processors, integration with memory and storage, advanced moderation scenarios, and Model Context Protocol (MCP) usage.

For comprehensive technical walkthroughs and detailed implementations of these patterns, see [Core Example Patterns](#18.1).

Sources: [examples/agent/src/mastra/agents/model-v2-agent.ts:30-190](), [examples/agent/src/mastra/workflows/content-moderation.ts:46-192](), [examples/agent/src/mastra/index.ts:131-174]()

---

## Project Templates

Mastra provides a curated set of production-ready full-stack templates. These templates can be instantiated directly via the CLI using `create-mastra --template` and represent common use cases like browsing agents, multi-document chatbots, deep semantic search, GitHub code review automation, and Slack integration.

Title: "Example Project Development Flow"
```mermaid
graph TD
  subgraph "DeveloperWorkflow"
    InstallDeps["pnpm install --ignore-workspace<br/>(examples/agent/package.json)"]
    SetupEnv["cp .env.example .env<br/>(examples/agent/package.json)"]
    StartDevServer["pnpm mastra:dev<br/>(examples/agent/package.json)"]
    OpenStudio["pnpm mastra:studio<br/>(examples/agent/package.json)"]
  end

  subgraph "MastraCLI"
    MastraDev["mastra dev"]
    MastraStudio["mastra studio"]
  end

  InstallDeps --> SetupEnv
  SetupEnv --> StartDevServer
  StartDevServer --> MastraDev
  StartDevServer --> OpenStudio
  OpenStudio --> MastraStudio
```

For full details, usage instructions, and guidance on contributing new templates, see [Project Templates](#18.2).

Sources: [examples/agent/package.json:120-124](), [examples/agent/src/mastra/index.ts:180-183]()

---

## Summary Table of Example Implementations

| Example / Template      | Primary Feature                      | Key Code Entities                        |
|------------------------|------------------------------------|-----------------------------------------|
| `examples/agent`       | Multi-agent systems & Processors   | `moderationProcessor`, `networkAgent`  |
| `chefModelV2Agent`     | Advanced Memory & Tools            | `Memory`, `cookingTool`, `Workspace`   |
| `moderatedAssistantAgent` | Individual Processors              | `piiDetectionProcessor`, `toxicityCheckProcessor` |
| `agentWithAdvancedModeration` | Advanced Processor Workflows       | `advancedModerationWorkflow`           |
| `requestContextDemoAgent` | Dynamic Request Context Presets    | `request-context-presets.json`         |
| `computerUseAgent`     | Remote Desktop Control             | `Daytona`, `E2B Desktop`               |
| `durableSupervisorAgent` | Durable Agents                     | `createDurableAgent`                   |

Sources: [examples/agent/src/mastra/agents/model-v2-agent.ts:37-190](), [examples/agent/src/mastra/workflows/content-moderation.ts:46-65](), [examples/agent/src/mastra/agents/model-v2-agent.ts:198-207](), [examples/agent/src/mastra/index.ts:171-174]()

---

This page serves as the high-level gateway to the numerous example applications and design patterns within Mastra. For comprehensive technical walkthroughs, consult the linked child pages.

# Next Steps

- For detailed explanations and examples of core patterns including agents, workflows, and evaluators, see [Core Example Patterns](#18.1).
- To explore production-ready templates and instructions on creating new ones, see [Project Templates](#18.2).

---

