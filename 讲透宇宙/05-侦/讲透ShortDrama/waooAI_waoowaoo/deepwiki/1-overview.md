<!-- source: DeepWiki mcp.deepwiki.com · repo waooAI/waoowaoo · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE
- README.md
- README_en.md
- README_zh.md
- docs/architecture/README.md
- docs/architecture/modules.json

</details>



**waoowaoo** is an AI-agent-driven creative production platform designed for images and videos. It provides an AI creative workspace where users can develop ideas with an Assistant, upload references, and organize and refine their work on a canvas [README.md:7](). The platform leverages a modern tech stack including Next.js 15/React 19, Prisma/MySQL, Temporal for durable execution, an isolated Codex creative runtime, and a multi-provider AI gateway.

This overview introduces the high-level architecture and key components of waoowaoo, outlining how different parts of the system interact to deliver its creative production capabilities. It also explains the architecture-contract documentation model found in `docs/architecture` and links to more detailed child pages for each major section.

### Core Purpose: AI-Agent-Driven Creative Production
The platform's primary value proposition is to facilitate creative workflows with AI assistance:
1.  **Assistant Collaboration**: Work with a right-hand Assistant to develop briefs and create assets within ongoing projects [README.md:22]().
2.  **Canvas Organization**: Upload reference material, organize files, and inspect generated images and videos on an interactive canvas [README.md:23]().
3.  **Model-Aware Generation**: Generate content with parameters like aspect ratios, durations, resolutions, and reference roles, tailored to the selected AI model [README.md:24]().
4.  **Iterative Refinement**: Refine existing results into new versions while preserving the original content [README.md:27]().

Sources: [README.md:7, 22-27]()

---

### Tech Stack

waoowaoo leverages a modern, type-safe stack designed for high concurrency and media processing:

| Layer | Technology |
| :--- | :--- |
| **Framework** | Next.js 16 + React 19 [README.md:80]() |
| **Database** | MySQL + Prisma ORM [README.md:81]() |
| **Durable Execution** | Temporal [README.md:82]() |
| **Transport & Cache** | Redis [README.md:83]() |
| **Media Storage** | Private MinIO (S3) [README.md:84]() |
| **Styling** | Tailwind CSS v4 [README.md:85]() |
| **Auth** | NextAuth.js [README.md:86]() |

Sources: [README.md:80-86]()

---

### High-Level Architecture

The waoowaoo platform is structured around several key components that work in concert to provide its functionality. The frontend, powered by Next.js, interacts with a backend that orchestrates AI tasks, manages data persistence, and handles durable execution.

**System Entity Mapping: Natural Language to Code Entities**
This diagram illustrates the primary components and their interactions, bridging the conceptual system roles to their corresponding code entities.

```mermaid
graph TD
    User["User (Browser)"] -- "Interacts via" --> NextjsApp["Next.js App (src/app)"]
    NextjsApp -- "API Calls" --> ApiRoutes["API Routes (src/app/api)"]
    ApiRoutes -- "Orchestrates Operations" --> OperationsLayer["Operations Layer (src/lib/operations)"]
    OperationsLayer -- "Dispatches Durable Tasks" --> TemporalWorkflow["Temporal Workflows (src/lib/temporal/workflows)"]
    TemporalWorkflow -- "Executes Activities" --> TemporalActivities["Temporal Activities (src/lib/temporal/activities)"]
    TemporalActivities -- "Interacts with" --> AiGateway["AI Provider Gateway (src/lib/ai-exec)"]
    TemporalActivities -- "Manages Data" --> PrismaORM["Prisma ORM (prisma)"]
    PrismaORM -- "Persists to" --> MySQL["MySQL Database"]
    AiGateway -- "Calls External" --> AiProviders["AI Providers (OpenRouter, Fal, etc.)"]
    TemporalActivities -- "Manages Creative Runtime" --> CodexRuntime["Codex Creative Runtime (src/lib/codex-runtime)"]
    CodexRuntime -- "Executes Agent Code" --> DockerContainer["Isolated Docker Container"]
    TemporalActivities -- "Stores Media" --> MinIO["MinIO (S3-compatible Storage)"]

    subgraph "Core Backend Services"
        OperationsLayer
        TemporalWorkflow
        TemporalActivities
        AiGateway
        CodexRuntime
        PrismaORM
    end
```
Sources: [src/app](), [src/app/api](), [src/lib/operations](), [src/lib/temporal/workflows](), [src/lib/temporal/activities](), [src/lib/ai-exec](), [prisma](), [src/lib/ai-providers](), [src/lib/codex-runtime](), [src/lib/storage]()

---

### AI Agent & Durable Execution Flow

This diagram details the flow from a user request through the AI agent and durable execution system, highlighting key code modules.

```mermaid
graph TD
    UserRequest["User Action (e.g., 'Generate Image')"] --> FrontendUI["Frontend UI (src/features/project-workspace)"]
    FrontendUI -- "Calls API: /api/projects/[projectId]/assistant" --> AssistantApi["Assistant API (src/app/api/projects/[projectId]/assistant)"]
    AssistantApi -- "Initiates Agent Turn" --> ProjectAgent["ProjectAgent (src/lib/project-agent)"]
    ProjectAgent -- "Executes Agent Logic" --> AssistantRuntime["AssistantRuntime (src/lib/assistant-runtime)"]
    AssistantRuntime -- "Invokes Creative Skills" --> CreativeSkills["Creative Skills (src/lib/creative-skills)"]
    CreativeSkills -- "Defines Operations" --> OperationsLayer["Operations Layer (src/lib/operations)"]
    OperationsLayer -- "Dispatches Durable Operation" --> DurableDispatch["durableDispatch (src/lib/operations/durable-dispatch.ts)"]
    DurableDispatch -- "Starts Temporal Workflow: taskWorkflow" --> TemporalTaskWorkflow["Temporal taskWorkflow (src/lib/temporal/workflows/task.ts)"]
    TemporalTaskWorkflow -- "Executes Activity: executeTaskActivity" --> TaskExecutionActivity["executeTaskActivity (src/lib/temporal/activities/task.ts)"]
    TaskExecutionActivity -- "Handles Task Type" --> TaskHandlers["Task Handlers (src/lib/task/execution/handlers)"]
    TaskHandlers -- "Interacts with AI Providers" --> AiProviderGateway["AI Provider Gateway (src/lib/ai-exec)"]
    AiProviderGateway -- "Calls External Models" --> ExternalAIModels["External AI Models"]
    TaskHandlers -- "Manages Workspace Resources" --> WorkspaceResource["WorkspaceResource (src/lib/workspace-resource)"]
    WorkspaceResource -- "Persists Data" --> PrismaDB["Prisma/MySQL"]
    TaskExecutionActivity -- "Updates Task Status" --> PrismaDB
    TemporalTaskWorkflow -- "Signals Completion" --> AssistantRuntime
    AssistantRuntime -- "Streams Events via SSE" --> FrontendUI
```
Sources: [src/features/project-workspace](), [src/app/api/projects/[projectId]/assistant](), [src/lib/project-agent](), [src/lib/assistant-runtime](), [src/lib/creative-skills](), [src/lib/operations](), [src/lib/operations/durable-dispatch.ts](), [src/lib/temporal/workflows/task.ts](), [src/lib/temporal/activities/task.ts](), [src/lib/task/execution/handlers](), [src/lib/ai-exec](), [src/lib/workspace-resource](), [prisma/schema.prisma](), [src/lib/sse]()

---

### Architecture-Contract Documentation Model

The `docs/architecture` directory contains a set of enforceable architecture contracts. These documents define the "why" and "invariants" of critical system components, focusing on constraints where violations could lead to financial loss, data corruption, or privilege escalation [docs/architecture/README.md:3-4]().

This model emphasizes:
*   **Immutability**: Contracts describe aspects that should not change regardless of implementation details [docs/architecture/README.md:3]().
*   **Enforceability**: Many contracts are backed by check scripts (e.g., `check:pricing-catalog`, `check:capability-catalog`) that can be run via `npm run architecture:impact` [docs/architecture/README.md:10-11, 59-61]().
*   **Authority Hierarchy**: Module documents define the "why," shared types/registries define the machine-executable "what," and runtime verification confirms user results [docs/architecture/README.md:38-42]().

For details on specific architectural modules and their contracts, refer to the `docs/architecture/modules.json` file, which maps module IDs to their documentation and relevant source paths [docs/architecture/modules.json:1-369]().

Sources: [docs/architecture/README.md:3-4, 10-11, 38-42, 59-61](), [docs/architecture/modules.json:1-369]()

---

### Licensing

The project is licensed under **Elastic License 2.0** [LICENSE:1](). This license permits personal use, internal business use, modification, and redistribution, subject to its terms. Providing third parties with hosted or managed access to a substantial set of the software’s features requires separate permission [README.md:108-111]().

Sources: [LICENSE:1](), [README.md:108-111]()

---

### Child Sections

For detailed technical documentation, please refer to the following sections:

*   **[Getting Started & Deployment](#1.1)**: Covers local setup, self-hosted deployment, environment variables, Docker configurations, Caddy HTTPS reverse proxy, Node version pinning, and Prisma schema management.
*   **[Project Structure & Key Conventions](#1.2)**: Details the directory layout, locale-aware routing, linting configurations, and the authority hierarchy described in `docs/architecture/README.md`.
*   **[Editions, Product Shell & Localization](#1.3)**: Explains the self-hosted vs. cloud (ee) editions, product shell components, NextAuth identity, top-level navigation, and internationalization catalogs.

---

