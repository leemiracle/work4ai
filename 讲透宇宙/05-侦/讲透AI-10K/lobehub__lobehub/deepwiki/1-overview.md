<!-- source: DeepWiki mcp.deepwiki.com · repo lobehub/lobehub · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/scripts/check/advisories.ts](.agents/scripts/check/advisories.ts)
- [.agents/scripts/check/base.ts](.agents/scripts/check/base.ts)
- [.agents/scripts/check/check.test.ts](.agents/scripts/check/check.test.ts)
- [.agents/scripts/check/cli.ts](.agents/scripts/check/cli.ts)
- [.agents/scripts/check/delegate.test.ts](.agents/scripts/check/delegate.test.ts)
- [.agents/scripts/check/delegate.ts](.agents/scripts/check/delegate.ts)
- [.agents/scripts/check/fileSize.ts](.agents/scripts/check/fileSize.ts)
- [.agents/scripts/check/index.ts](.agents/scripts/check/index.ts)
- [.agents/scripts/check/report.ts](.agents/scripts/check/report.ts)
- [.agents/scripts/check/routing.ts](.agents/scripts/check/routing.ts)
- [.agents/scripts/check/size-gate.ts](.agents/scripts/check/size-gate.ts)
- [.agents/scripts/check/sizeGate.ts](.agents/scripts/check/sizeGate.ts)
- [.agents/scripts/check/types.ts](.agents/scripts/check/types.ts)
- [.agents/skills/deep-review/references/dimensions/code-style.md](.agents/skills/deep-review/references/dimensions/code-style.md)
- [.agents/skills/desktop/SKILL.md](.agents/skills/desktop/SKILL.md)
- [.agents/skills/i18n/SKILL.md](.agents/skills/i18n/SKILL.md)
- [.agents/skills/react/SKILL.md](.agents/skills/react/SKILL.md)
- [.agents/skills/source-layout/SKILL.md](.agents/skills/source-layout/SKILL.md)
- [.agents/skills/split-large-file/SKILL.md](.agents/skills/split-large-file/SKILL.md)
- [.agents/skills/testing/references/desktop-controller-test.md](.agents/skills/testing/references/desktop-controller-test.md)
- [.agents/skills/ux/references/design-values.md](.agents/skills/ux/references/design-values.md)
- [.agents/skills/zustand/SKILL.md](.agents/skills/zustand/SKILL.md)
- [.bunfig.toml](.bunfig.toml)
- [.github/workflows/sync.yml](.github/workflows/sync.yml)
- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [changelog/CHANGELOG.v0.md](changelog/CHANGELOG.v0.md)
- [changelog/CHANGELOG.v1.md](changelog/CHANGELOG.v1.md)
- [changelog/v0.json](changelog/v0.json)
- [changelog/v1.json](changelog/v1.json)
- [changelog/v2.json](changelog/v2.json)
- [codecov.yml](codecov.yml)
- [docs/changelog/2025-03-02-new-models.zh-CN.mdx](docs/changelog/2025-03-02-new-models.zh-CN.mdx)
- [docs/changelog/2025-06-08-claude-4.zh-CN.mdx](docs/changelog/2025-06-08-claude-4.zh-CN.mdx)
- [docs/changelog/2025-07-08-mcp-market.zh-CN.mdx](docs/changelog/2025-07-08-mcp-market.zh-CN.mdx)
- [docs/changelog/2025-09-08-gemini.zh-CN.mdx](docs/changelog/2025-09-08-gemini.zh-CN.mdx)
- [docs/changelog/2025-10-08-python.zh-CN.mdx](docs/changelog/2025-10-08-python.zh-CN.mdx)
- [docs/changelog/2025-12-20-mcp.zh-CN.mdx](docs/changelog/2025-12-20-mcp.zh-CN.mdx)
- [docs/changelog/schema.json](docs/changelog/schema.json)
- [next.config.ts](next.config.ts)
- [package.json](package.json)
- [packages/model-runtime/src/core/contextBuilders/openai.emptyTextParts.test.ts](packages/model-runtime/src/core/contextBuilders/openai.emptyTextParts.test.ts)
- [renovate.json](renovate.json)
- [scripts/changelogWorkflow/const.ts](scripts/changelogWorkflow/const.ts)
- [src/features/ShareModal/ShareImage/style.ts](src/features/ShareModal/ShareImage/style.ts)
- [src/libs/i18n/serverTranslation.test.ts](src/libs/i18n/serverTranslation.test.ts)
- [src/libs/i18n/serverTranslation.ts](src/libs/i18n/serverTranslation.ts)
- [src/libs/next/config/define-config.test.ts](src/libs/next/config/define-config.test.ts)
- [src/libs/next/config/define-config.ts](src/libs/next/config/define-config.ts)
- [vercel.json](vercel.json)

</details>



LobeHub is an open-source, high-performance AI Agent framework designed to organize agents into a structured, 7x24 operating AI team `[package.json:4-15]()`. It moves beyond isolated, task-driven chat interfaces by treating **Agents as the unit of work**, providing infrastructure for multi-model intelligence, extensible tool use via the Model Context Protocol (MCP), and persistent personal memory `[README.md:107-114]`.

### Purpose and Scope

The purpose of this documentation is to introduce the architectural foundation, core feature sets, deployment topologies, and high-level subsystem maps of the LobeHub repository. As a parent overview page, this document keeps details high-level and defers specific granular breakdowns to dedicated child pages.

Sources: `[package.json:4-15]`, `[README.md:107-114]`

### Core Feature Set

The framework provides a rich suite of enterprise-grade AI capabilities:

- **Multi-Model Support:** Unified adapter access to various LLM providers (OpenAI, Anthropic, Google Gemini, DeepSeek) and modalities including vision and reasoning `[README.md:135-140]`.
- **Extensible Tooling:** Integration with over 10,000 skills through a modular plugin architecture and complete support for the **Model Context Protocol (MCP)** `[README.md:138-142]`.
- **Personal Memory:** A transparent "white-box" memory extraction and storage system that allows agents to learn from user interaction contexts `[README.zh-CN.md:175-179]`.
- **Multi-Agent Collaboration:** Support for **Agent Groups**, automated background schedules via `agentCronJobs`, and project-based structuring `[README.zh-CN.md:152-160]`, `[changelog/v2.json:150-153]()`.
- **Knowledge Base (RAG):** Advanced file parsing, hierarchical chunking, vector embeddings, and search pipelines `[changelog/v2.json:165-168]()`, `[changelog/v1.json:61-64]()`.
- **TTS/STT:** Native integration for speech synthesis and voice recognition services `[package.json:14-15]()`.
- **Agent Tasks & Verification:** A structured task lifecycle system backed by automated delivery checks and verification rubrics `[changelog/v2.json:150-153]()`, `[changelog/v2.json:18-21]()`.

Sources: `[package.json:4-15]`, `[README.md:135-142]`, `[README.zh-CN.md:152-179]`, `[changelog/v1.json:61-64]`, `[changelog/v2.json:18-21, 150-153, 165-168]`

### Deployment Models

LobeHub supports multiple deployment topologies for diverse infrastructure requirements:

| Model | Description | Key Code Configuration / References |
| :--- | :--- | :--- |
| **Cloud / Serverless** | Optimized for Vercel, Zeabur, and Sealos via Next.js serverless outputs. | `[vercel.json:1-63]()`, `[next.config.ts:1-25]()` |
| **Docker** | Standalone containerized deployment for self-hosting with PostgreSQL and Redis. | `[package.json:50]()`, `[package.json:81-83]()` |
| **Desktop** | Cross-platform Electron app (Windows, macOS, Linux) for local-first operations and MCP stdio support. | `[package.json:70-75]()`, `[AGENTS.md:32]()` |
| **PWA** | Progressive Web App entry points for mobile and desktop browser runtimes. | `[package.json:30-34]()`, `[package.json:55-60]()` |

Sources: `[package.json:30-34, 50, 55-60, 70-75, 81-83]`, `[vercel.json:1-63]`, `[next.config.ts:1-26]`, `[AGENTS.md:32]`

### High-Level Subsystems Map

Title: High-Level Subsystems Architecture

```mermaid
graph TD
  subgraph UserInterface
    UI_Library["@lobehub/ui"] --> BaseUI["@lobehub/ui/base-ui"]
    Web_Entry["src/spa/entry.web.tsx"] --> ChatService["src/services/chat.ts"]
    Desktop_Shell["apps/desktop"] --> BrowserManager["BrowserManager"]
    CLI_Tool["apps/cli"] --> LHCommand["lh"]
  end

  subgraph Core_Orchestration
    ChatService --> AgentRuntime["packages/agent-runtime"]
    AgentRuntime --> GeneralChatAgent["GeneralChatAgent"]
    ToolsEngine["packages/lobe-tools"] --> ToolCall["ToolsEngine"]
    TaskSystem["packages/database"] --> TaskService["TaskService"]
  end

  subgraph Intelligence_Layer
    ModelBank["packages/model-bank"] --> AIChatModelCard["AIChatModelCard"]
    ModelRuntime["packages/model-runtime"] --> LobeRuntimeAI["LobeRuntimeAI"]
    UserMemory["packages/memory-user-memory"] --> MemoryExtractionExecutor["MemoryExtractionExecutor"]
    KnowledgeBase["packages/rag"] --> DocumentService["DocumentService"]
  end

  subgraph Persistence_Layer
    Database["packages/database"] --> DrizzleORM["Drizzle ORM"]
    Storage["S3/RustFS"] --> FileModel["FileModel"]
  end

  Web_Entry --> ChatService
  ChatService --> AgentRuntime
  AgentRuntime --> ModelRuntime
  AgentRuntime --> ToolsEngine
  ModelRuntime --> ModelBank
  ChatService --> UserMemory
  ChatService --> Database
  AgentRuntime --> KnowledgeBase
  KnowledgeBase --> Database
  TaskSystem --> AgentRuntime
```
Sources: `[package.json:35-43]`, `[AGENTS.md:27-32]`, `[src/libs/next/config/define-config.ts:1-50]`

### Navigation Guide

LobeHub is organized as a pnpm monorepo workspace `[package.json:35-42]()`. For granular technical details, navigate to the child pages:

- **Monorepo Package Structure:** For details on workspace layouts, package responsibilities under `packages/*` and `apps/*`, see [Monorepo Package Structure](#1.1).
- **Key Product Concepts and Mental Model:** For details on mapping high-level concepts (Agents, Topics, Threads, MCP plugins, Memory) to database schemas and Zustand stores, see [Key Product Concepts and Mental Model](#1.2).

Sources: `[package.json:35-42]`

### System Relationships: Natural Language to Code Entity

Title: Natural Language to Code Entity Mapping

```mermaid
graph LR
  subgraph Code_Entities
    direction LR
    DB_Schema["packages/database (Drizzle ORM)"]
    Agent_Exec["packages/agent-runtime (AgentRuntime)"]
    LLM_Dispatch["packages/model-runtime (LobeRuntimeAI)"]
    Frontend_State["src/store (Zustand)"]
    MCP_Tools["packages/lobe-tools (ToolsEngine)"]
    Gateway["packages/device-gateway-client"]
    CLI_App["apps/cli (lh)"]
    Desktop_App["apps/desktop (Electron)"]
  end

  subgraph Product_Concepts
    Concept_Agent["Agent Workspace"]
    Concept_Chat["Chat and Topics"]
    Concept_Model["LLM Provider"]
    Concept_Plugin["MCP Plugin / Tool"]
    Concept_Device["Remote Device Gateway"]
    Concept_Task["Agent Task & Verify"]
  end

  Concept_Agent -.-> DB_Schema
  Concept_Agent -.-> Agent_Exec
  Concept_Chat -.-> DB_Schema
  Concept_Chat -.-> Frontend_State
  Concept_Model -.-> LLM_Dispatch
  Concept_Plugin -.-> MCP_Tools
  Concept_Device -.-> Gateway
  Concept_Device -.-> CLI_App
  Concept_Device -.-> Desktop_App
  Concept_Task -.-> DB_Schema
  Concept_Task -.-> Agent_Exec
```
Sources: `[package.json:35-43]`, `[AGENTS.md:27-32]`, `[src/libs/next/config/define-config.ts:1-50]`

---

