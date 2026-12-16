# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README-zh.md](README-zh.md)
- [README.md](README.md)
- [package.json](package.json)

</details>



This document introduces **OpenMAIC** (Open Multi-Agent Interactive Classroom), an open-source AI platform designed to transform any topic or set of documents into an immersive and interactive educational experience powered by multi-agent orchestration and advanced generative AI pipelines [README.md:45-59](). Released with robust multi-agent capabilities, OpenMAIC features a comprehensive **Pro Workbench** for agent-driven course building, durable server-backed sessions, session material ingestion, and real-time collaboration, augmenting its classic one-click classroom generation capability [README.md:47-53]().

As a parent page, this section presents a high-level overview of OpenMAIC’s purpose, core workflows, and component design. Detailed technical explanations can be found in the child pages:
- [System Architecture](#1.1) — Covers the overall architecture including the two-stage generation pipeline and multi-agent orchestration.
- [Technology Stack](#1.2) — Details the technologies used: Next.js, React, TypeScript, AI SDKs, UI libraries, and custom workspace packages.
- [Key Features](#1.3) — Summarizes the major features such as slides, quizzes, interactive simulations, PBL, whiteboard, multi-agent discussions, video export, AI-powered editing, and the Agent Workbench.

---

## What is OpenMAIC

OpenMAIC is a web application built with Next.js that bridges static learning materials and dynamic, multi-agent classroom delivery [README.md:32](), [README-zh.md:57-60](). It accepts natural language prompts or multi-format documents—including PDFs, audio, and video—and orchestrates specialized AI agents that lecture, debate, pose quizzes, and guide students interactively through complex topics [README.md:47-51](), [CHANGELOG.md:16]().

Key architectural pillars of OpenMAIC include:

- **Agent Workbench (`lib/workbench/`, `app/workspace/`)**: A chat-first workspace supporting durable, server-backed sessions where agents collaboratively plan, build, and revise entire courses [README.md:49-50](), [CHANGELOG.md:11-12]().
- **Multi-Agent Orchestration (`lib/orchestration/`)**: A state machine that coordinates multiple AI teacher and student persona agents to manage dynamic classroom discussions, real-time Q&A, and turn-taking [README.md:35](), [README-zh.md:66]().
- **Interactive Playback & Rendering (`lib/playback/`, `@openmaic/renderer`)**: A rich playback and rendering engine responsible for animating teaching actions including TTS narration, laser pointers, spotlights, whiteboard drawing, and sandboxed HTML interactive simulations [README.md:68](), [CHANGELOG.md:17-18]().

Sources: [README.md:35-68](), [README-zh.md:57-67](), [CHANGELOG.md:11-18]()

---

## Core Generation Workflow

OpenMAIC employs a robust two-stage content generation pipeline that translates natural language prompts and input materials into a structured classroom DSL (domain-specific language) format. This workflow involves modular generation packages that handle outline creation, scene generation, and media asset production [package.json:76]().

Diagram: Core Generation Pipeline

```mermaid
graph TB
    subgraph NaturalLanguageSpace
        UserPrompt["UserPromptAndMaterials<br/>Entry: app/page.tsx, app/workspace/"] --> AgentSessionRunner["AgentSessionRunner<br/>lib/workbench/session-runner.ts"]
    end
    
    subgraph CodeEntitySpace
        AgentSessionRunner --> OutlineGenerator["OutlineGenerator<br/>lib/generation/outline-generator.ts"]
        OutlineGenerator --> PipelineRunner["PipelineRunner<br/>lib/generation/pipeline-runner.ts"]
        PipelineRunner --> SceneGenerator["SceneGenerator<br/>lib/generation/scene-generator.ts"]
        SceneGenerator --> MediaProviders["MediaGenerationProviders<br/>lib/media-providers/"]
        MediaProviders --> StorageLayer["StorageLayer<br/>packages/@openmaic/storage"]
    end
```
*Figure 1: Generation pipeline bridging natural language inputs to persistent classroom storage via OpenMAIC code entities.*

Sources: [README.md:47-53](), [package.json:76-79](), [CHANGELOG.md:11-16]()

The process starts from user prompts or uploaded materials processed in UI entry points like `app/page.tsx` or the Pro Workbench at `app/workspace/`. These inputs feed into the Agent Session Runner (`lib/workbench/session-runner.ts`) which orchestrates generation calls following an outline-first approach. The outline generator (`outline-generator.ts`) formulates the classroom outline that guides the pipeline runner (`pipeline-runner.ts`), which drives scene-level content generation through `scene-generator.ts`. Media such as images and narration audio are produced by specialized providers integrated via modular adapters. All generated data is stored persistently using the pluggable storage backend (`@openmaic/storage`).

Sources: [README.md:47-53](), [package.json:76-79](), [CHANGELOG.md:11-16]()

---

## Runtime & Interaction Architecture

Following generation, classrooms are delivered to end-users via an interactive stage component that orchestrates in-class playback, multi-agent discussions, and live editing features.

Diagram: Runtime Interaction Architecture

```mermaid
graph TB
    subgraph NaturalLanguageSpace
        UserInteractions["UserPlaybackControlAndDiscussion"] --> StageComponent["StageComponent<br/>components/stage/index.tsx"]
    end
    
    subgraph CodeEntitySpace
        StageComponent --> APIEndpoints["HTTPAPIProxy<br/>/api/classroom & /api/agent/*"]
        APIEndpoints --> DirectorGraph["DirectorGraph<br/>lib/orchestration/director-graph.ts"]
        APIEndpoints --> ActionRunner["ActionRunner<br/>lib/playback/action-runner.ts"]
        ActionRunner --> SlideRenderer["SlideCanvasRenderer<br/>packages/@openmaic/renderer"]
    end
```
*Figure 2: Runtime interaction architecture connecting user controls and chat to orchestration graphs and rendering subsystems.*

Sources: [README.md:35-68](), [package.json:69-78](), [CHANGELOG.md:11-62]()

At runtime, the UI Stage Component (`components/stage/index.tsx`) receives user inputs for controlling playback and classroom interaction. It communicates with server APIs that proxy to orchestration logic (`director-graph.ts`) and the playback action execution system (`action-runner.ts`). The rendering logic for slides and interactive elements is encapsulated in the `@openmaic/renderer` package, specializing in canvas-based rendering and multimedia integration.

Sources: [README.md:35-68](), [package.json:69-78](), [CHANGELOG.md:11-62]()

---

## Modular Component Structure

OpenMAIC is structured as a pnpm monorepo containing the main Next.js application along with multiple specialized packages housed under `packages/@openmaic/`. These packages encapsulate core functionalities and maintain strict import boundaries:

| Package                | Description                                               |
|------------------------|-----------------------------------------------------------|
| `@openmaic/dsl`        | Classroom schemas, domain-specific language definitions, JSON schemas, and validation APIs. |
| `@openmaic/renderer`   | Slide canvas rendering engine and visual element components. |
| `@openmaic/storage`    | Pluggable storage abstraction and backends (browser, HTTP, PostgreSQL). |
| `@openmaic/generation` | Content generation pipeline logic including scene and outline generation. |
| `@openmaic/importer`   | Import pipeline for converting PPTX files to OpenMAIC format. |
| `@openmaic/editor`     | Interactive editing surface including gesture handling and rich-text editing integration. |

Additional utility packages include `mathml2omml` for MathML to PowerPoint OMML conversion and `pptxgenjs` for PowerPoint generation with advanced math support [package.json:10-79](), [CONTRIBUTING.md:130-140]().

Sources: [package.json:10-79](), [CONTRIBUTING.md:130-140]()

---

For details on OpenMAIC’s architecture, dependencies, and major features, continue to the corresponding child pages:
- See [System Architecture](#1.1) for in-depth architectural design.
- See [Technology Stack](#1.2) for the technology and SDK ecosystem.
- See [Key Features](#1.3) for detailed feature descriptions.

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish-packages.yml](.github/workflows/publish-packages.yml)
- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README-zh.md](README-zh.md)
- [README.md](README.md)
- [package.json](package.json)
- [packages/@openmaic/dsl/package.json](packages/@openmaic/dsl/package.json)
- [packages/@openmaic/importer/package.json](packages/@openmaic/importer/package.json)
- [packages/@openmaic/renderer/package.json](packages/@openmaic/renderer/package.json)
- [scripts/check-internal-dependency-ranges.mjs](scripts/check-internal-dependency-ranges.mjs)
- [scripts/check-package-version-bumps.mjs](scripts/check-package-version-bumps.mjs)
- [scripts/openmaic-packages.mjs](scripts/openmaic-packages.mjs)
- [scripts/smoke-test-package-tarballs.mjs](scripts/smoke-test-package-tarballs.mjs)
- [scripts/verify-package-artifacts.mjs](scripts/verify-package-artifacts.mjs)
- [tests/workflows/publish-packages-workflow.test.ts](tests/workflows/publish-packages-workflow.test.ts)

</details>



## Purpose and Scope

This documentation page explains the overall system architecture of OpenMAIC, an open-source multi-agent interactive classroom platform for automatic course generation and playback. It covers the architecture's layered organization, the two-stage classroom generation pipeline, multi-agent orchestration, server-first PostgreSQL persistence, and component/package organization.

For detailed technical stack descriptions, see [Technology Stack (1.2)](). For inner workings of major subsystems, see Core Systems in section 3.

Sources: [README.md:45-56](), [CHANGELOG.md:11-16](), [package.json:73-78]()

---

## Architectural Overview

OpenMAIC is organized in a layered architecture with clear separation between UI, API endpoints, core business logic, agent orchestration, playback execution, and storage backends. The codebase utilizes Next.js App Router for frontend pages and server API routes, independent monorepo packages under `@openmaic/*` for core engines and SDKs, and a modular orchestration library based on `@earendil-works/pi-agent-core` for multi-agent conversation management.

### High-Level System Architecture

```mermaid
graph TB
    subgraph "User_Interface_Layer"
        HomePage["app/page.tsx"]
        GenPreview["app/generation-preview/page.tsx"]
        ClassroomPage["app/classroom/[id]/page.tsx"]
        Workbench["lib/workbench/"]
    end
    
    subgraph "API_Layer"
        GenAPI["app/api/generate-classroom.ts"]
        PersistenceAPI["app/api/persistence/route.ts"]
    end
    
    subgraph "Core_Business_Logic"
        PipelineRunner["@openmaic/generation (pipeline-runner.ts)"]
        ActionExec["lib/action/engine.ts"]
        Orchestration["lib/orchestration/prompt-builder.ts"]
        AgentRegistry["lib/orchestration/registry/store.ts"]
    end
    
    subgraph "UI_Components"
        Stage["components/stage/index.tsx"]
        Renderer["@openmaic/renderer (EditableSlideCanvas.tsx)"]
    end
    
    subgraph "Storage_Backends"
        DocumentStore["@openmaic/storage (DocumentStore.ts)"]
        RuntimeStore["@openmaic/storage (RuntimeStore.ts)"]
        IndexedDB["IndexedDB (BrowserKVStore)"]
        PostgreSQL["PostgreSQL Backend"]
    end
    
    HomePage --> GenPreview
    GenPreview --> GenAPI
    ClassroomPage --> Stage
    Stage --> Renderer
    
    GenAPI --> PipelineRunner
    Stage --> ActionExec
    ActionExec --> DocumentStore
    
    DocumentStore --> IndexedDB
    DocumentStore --> PostgreSQL
```

**Explanation:**

- The **User Interface Layer** includes Next.js pages such as the home page, generation preview, classroom detail, and the Pro Workbench shell.
- The **API Layer** exposes generation endpoints and persistence data access; orchestrates classroom generation.
- The **Core Business Logic** layer implements generation pipelines (`@openmaic/generation`), action execution engine, and multi-agent orchestration with prompt assembly as well as agent registration.
- **UI Components** handle the stage (classroom player/editor) and the canvas rendering of slides.
- **Storage Backends** are pluggable; support IndexedDB for offline browser persistence or PostgreSQL via server-first persistence routes.

Sources: [README.md:45-56](), [CHANGELOG.md:11-16](), [package.json:73-78](), [app/api/persistence/route.ts:1-40]()

---

## Directory Structure and Responsibilities

OpenMAIC is a monorepo workspace. The project code and functionality are divided into logical layers and packages:

| Directory/Package                      | Responsibility                                        | Key Files/Classes                         |
|--------------------------------------|-----------------------------------------------------|------------------------------------------|
| `app/`                               | Next.js App Router pages, layouts, API routes       | `app/page.tsx`, `app/generation-preview/page.tsx`, `app/classroom/[id]/page.tsx` |
| `packages/@openmaic/generation`      | Multi-stage classroom generation pipeline            | `scene-generator.ts`, `outline-generator.ts`, `pipeline-runner.ts`                |
| `packages/@openmaic/dsl`             | DSL schemas for classroom documents and scene formats| `Action.ts`, `Scene.ts`, `ActionType.ts`                                        |
| `packages/@openmaic/renderer`        | Canvas-based slide rendering and editing surface     | `EditableSlideCanvas.tsx`, `SlideRenderer.tsx`                                   |
| `packages/@openmaic/storage`         | Pluggable storage abstractions (DocumentStore, RuntimeStore) | `DocumentStore.ts`, `RuntimeStore.ts`                                          |
| `lib/orchestration/`                 | Multi-agent management, prompt building, state machine| `prompt-builder.ts`, `registry/store.ts`, `director-graph.ts`                   |
| `lib/playback/`                      | Playback engine state machine, timeline, and navigation | `engine.ts`, `action-navigation.ts`                                            |
| `lib/action/`                       | Unified action executor for agent and playback actions| `engine.ts`                                                                     |

Sources: [package.json:73-78](), [app/generation-preview/page.tsx:1-65]()

---

## Core Subsystems

### 1. Classroom Generation Pipeline

OpenMAIC features a two-stage pipeline to generate interactive classroom content from user input:

- **Outline Generation:** Using `outline-generator.ts`, the system derives a curriculum outline based on natural language prompts or uploaded materials. This stage also determines agent configurations for the classroom (roles, personas).

- **Scene Content & Actions Generation:** `scene-generator.ts` and related helpers handle scene-level generation, producing detailed slide content and associated playback actions (e.g., speech, spotlight, whiteboard drawing). This stage interacts with configured LLM and media providers via API.

- **Media Orchestration:** Media assets such as images, videos, and speech audio are generated and coordinated asynchronously through the media orchestrator and asset pool subsystems. This process ensures content-addressable and reference-efficient media usage.

The output classroom structure consists of validated DSL scenes enriched with multi-modal assets and multi-agent roles ready for playback.

Sources: [app/generation-preview/page.tsx:1-65](), [CHANGELOG.md:11-16]()

---

### 2. Multi-Agent Orchestration

OpenMAIC's classroom interaction is powered by a multi-agent orchestration engine utilizing `@earendil-works/pi-agent-core`:

- **Agent Registry:** Manages agent profiles with configurations about roles (teacher, assistant, students), persona descriptions, avatars, and capabilities. Stored and accessed via `registry/store.ts` and related database code.

- **Prompt Builder:** Dynamically assembles system and user prompts for LLM calls, embedding contextual information like current slide content, whiteboard state, agent personas, and classroom history.

- **Director Runtime:** Coordinates agent turn-taking, proactive discussion card injections, and management of multi-turn dialogues.

- **Pi Chat Runtime:** A conversational agent workflow supported for classroom chat, offering web search integration, scene state inspection, and direct tool access.

This orchestration enables real-time discussions, Q&A, agent-driven teaching, and collaborative learning within the generated classroom environments.

Sources: [app/classroom/[id]/page.tsx:1-40](), [lib/orchestration/prompt-builder.ts:20-80](), [lib/orchestration/registry/store.ts:10-60]()

---

### 3. Playback Engine and Action Execution

OpenMAIC separates playback coordination and fine-grained action execution:

- **Playback Engine:** Manages scene progression, playback modes (lecture vs discussion), playback timeline navigation, and synchronization of media and UI state. It is implemented in `lib/playback/engine.ts`.

- **Action Executor:** The unified execution engine translates DSL action verbs (e.g., `tts_speak`, `spotlight_on`, `wb_draw_latex`, `laser_point`) into interactive canvas operations, audio synthesis calls, and user interface updates. It serves both agent-initiated and playback-queued actions.

- **Interaction with UI:** The Playback & Action engines drive components such as the `EditableSlideCanvas` in `@openmaic/renderer` and audio TTS playback subsystems.

This separation cleanly isolates automated scene control from atomic UI actions, enabling smooth classroom presentations and synchronous agent-learner interactions.

Sources: [lib/playback/engine.ts:1-24](), [lib/action/engine.ts:1-50](), [app/classroom/[id]/page.tsx:10-38]()

---

### 4. Storage and Persistence Architecture

OpenMAIC employs a pluggable and flexible persistence architecture with server-first PostgreSQL support:

- **DocumentStore and RuntimeStore:** Separate abstractions for persistent classroom document data and transient classroom runtime states, implemented in packages under `@openmaic/storage`.

- **Pluggable Backends:** Supports browser-local storage through IndexedDB (`BrowserKVStore`), enabling offline-friendly usage, as well as server-backed PostgreSQL storage accessed through REST API proxies (`app/api/persistence/route.ts`). The storage layer manages atomic writes, epoch fencing, keepalive unload saves, caching, and stale job detection.

- **Asset Registry:** Media content (images, audio, video) is managed in an addressable asset pool to enable deduplication and efficient delivery.

This design allows deployments to choose local-first or centralized database-backed persistence based on operational context.

Sources: [CHANGELOG.md:11-30](), [app/api/persistence/route.ts:1-50]()

---

## Entity Mapping: Natural Language Space to Code Entity Space

To link pedagogical concepts with concrete implementation, OpenMAIC maps natural language entities to code modules and runtime constructs.

### Pedagogical to Code Entity Mapping

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        UserInput["User Requirement Text / Uploaded Materials"]
        Curriculum["Curriculum Outline"]
        Classroom["Interactive Classroom"]
        Agents["Agents (Teacher, Students, Assistants)"]
        Actions["Classroom Actions (Lecture, Whiteboard, Q&A)"]
    end

    subgraph "Code_Entity_Space"
        OutlineGen["@openmaic/generation/outline-generator.ts"]
        SceneGen["@openmaic/generation/scene-generator.ts"]
        PipelineRunner["@openmaic/generation/pipeline-runner.ts"]
        AgentRegistry["lib/orchestration/registry/store.ts"]
        PromptBuilder["lib/orchestration/prompt-builder.ts"]
        PlaybackEngine["lib/playback/engine.ts"]
        ActionEngine["lib/action/engine.ts"]
        Renderer["@openmaic/renderer/EditableSlideCanvas.tsx"]
    end

    UserInput --> OutlineGen
    OutlineGen --> PipelineRunner
    PipelineRunner --> SceneGen
    SceneGen --> PipelineRunner
    Curriculum --> PipelineRunner
    PipelineRunner --> Classroom
    Classroom --> Agents
    Agents --> AgentRegistry
    AgentRegistry --> PromptBuilder
    PromptBuilder --> PlaybackEngine
    PlaybackEngine --> ActionEngine
    ActionEngine --> Renderer
    Classroom --> PlaybackEngine
```

### Explanation

- User input and materials are processed by the generation packages to produce an outline and scenes.
- The pipeline runner coordinates generation stages.
- Agent registry manages agent profiles.
- PromptBuilder constructs LLM prompts.
- PlaybackEngine controls scene playback timeline.
- ActionEngine executes slide and classroom actions.
- Renderer visualizes slide content and agent actions.

Sources: [CHANGELOG.md:11-16](), [app/generation-preview/page.tsx:45-60]()

---

### Action Execution Data Flow

```mermaid
graph TB
    subgraph "Trigger_Space"
        AgentActions["Agent Messages & User Triggers"]
        TimelineEvents["Playback Timeline Events"]
    end

    subgraph "Processing_Space"
        PlaybackEngine["lib/playback/engine.ts"]
        ActionEngine["lib/action/engine.ts"]
    end

    subgraph "UI_Targets"
        CanvasRenderer["@openmaic/renderer/EditableSlideCanvas.tsx"]
        TTSPlayer["TTS Audio Engine"]
        WhiteboardRenderer["Whiteboard Canvas & SVG"]
    end

    AgentActions --> PlaybackEngine
    TimelineEvents --> PlaybackEngine
    PlaybackEngine --> ActionEngine
    ActionEngine --> CanvasRenderer
    ActionEngine --> TTSPlayer
    ActionEngine --> WhiteboardRenderer
```

### Explanation

- Agent messages or user triggers initiate the process.
- The playback engine manages the timing and order of actions.
- The action engine executes low-level slide and audio actions.
- The UI components render visuals and play audio.

Sources: [app/classroom/[id]/page.tsx:60-100]()

---

# Summary

OpenMAIC's architecture strategically divides responsibilities among generation pipelines, multi-agent orchestration, playback control, action execution, and server-first PostgreSQL storage persistence layers. It combines modern React/Next.js frontend patterns, strict modularity in the monorepo packages, and a flexible storage scheme. This design supports extensibility, provider neutrality, and the immersive multi-agent learning experience central to the platform.

For further architecture details, see the child documentation pages:
- [Technology Stack (1.2)]()
- [Classroom Generation Pipeline (3.1)]()
- [Multi-Agent Orchestration (3.2)]()
- [Playback Engine & Actions (3.3)]()
- [Storage Architecture (3.4)]() 

---

# References

- README.md lines 45-56  
- CHANGELOG.md lines 11-40  
- package.json lines 73-78  
- app/generation-preview/page.tsx lines 1-65  
- app/api/persistence/route.ts lines 1-50  
- lib/playback/engine.ts lines 1-24  
- lib/action/engine.ts lines 1-50  
- lib/orchestration/prompt-builder.ts lines 20-80  
- lib/orchestration/registry/store.ts lines 10-60  
- app/classroom/[id]/page.tsx lines 1-40

---

# Page: Technology Stack

# Technology Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README-zh.md](README-zh.md)
- [README.md](README.md)
- [lib/ai/model-metadata.ts](lib/ai/model-metadata.ts)
- [lib/ai/providers.ts](lib/ai/providers.ts)
- [lib/types/provider.ts](lib/types/provider.ts)
- [package.json](package.json)
- [packages/docs/content/docs/supported-models.ar.mdx](packages/docs/content/docs/supported-models.ar.mdx)
- [packages/docs/content/docs/supported-models.ja.mdx](packages/docs/content/docs/supported-models.ja.mdx)
- [packages/docs/content/docs/supported-models.mdx](packages/docs/content/docs/supported-models.mdx)
- [packages/docs/content/docs/supported-models.ru.mdx](packages/docs/content/docs/supported-models.ru.mdx)
- [packages/docs/content/docs/supported-models.zh-cn.mdx](packages/docs/content/docs/supported-models.zh-cn.mdx)
- [packages/docs/content/docs/supported-models.zh-tw.mdx](packages/docs/content/docs/supported-models.zh-tw.mdx)
- [tests/ai/openai-provider.test.ts](tests/ai/openai-provider.test.ts)
- [tests/ai/thinking-config.test.ts](tests/ai/thinking-config.test.ts)

</details>



## Purpose and Scope

This page details the core technologies, frameworks, libraries, and custom monorepo packages that comprise OpenMAIC. It explains how Next.js 16, React 19, TypeScript 5, PostgreSQL 16, Vercel AI SDKs, Pi Agent runtimes (`@earendil-works/pi-agent-core`), UI primitives, and internal workspace packages collaborate to deliver an interactive multi-agent classroom platform. For high-level system architecture, see **1.1 System Architecture**. For service provider configuration, see **8. Configuration Reference**.

Sources: `[package.json:1-161]`, `[README.md:31-35]()`

---

## Core Framework Stack

OpenMAIC is engineered as a modern full-stack web application leveraging the React ecosystem and TypeScript, powered by **Next.js 16** for server-side rendering, API routing, and streaming responses `[package.json:128]()`.

### Next.js 16 App Router

The application structure relies on the Next.js App Router paradigm, managing both React Server Components (RSC) and client-side interactive boundaries:

- **API Routes**: Backend routing resides under `app/api/` for classroom generation runs, event streams, and media proxies `[package.json:128]()`.
- **Standalone Output**: Containerized deployments utilize `output: 'standalone'` within `next.config.ts` to optimize container image sizes `[package.json:128]()`.
- **Server Externalization**: Dynamic runtimes and SDK clients (such as AWS SDKs and AI transports) are externalized to ensure native Node.js compatibility `[package.json:41-53]()`.

Sources: `[package.json:41-53]`, `[package.json:128]()`

### React 19 and TypeScript 5

- **React 19.2.3** provides component-driven rendering, concurrent features, and hooks across the frontend surfaces `[package.json:152]()`.
- **TypeScript 5** enforces end-to-end static typing across the monorepo, ensuring robust schema validation and workspace boundary enforcement `[package.json:1-161]()`.

Sources: `[package.json:1-161]`, `[package.json:152]()`

---

## UI and Styling Architecture

### Tailwind CSS 4 with PostCSS

Styling is implemented via **Tailwind CSS 4** and **PostCSS**, providing utility-first styling with dark/light theme switching managed by `next-themes` `[package.json:111,129,136]()`. Visual polish and animations are handled by `animate.css` and `motion` `[package.json:95,126]()`.

Sources: `[package.json:95,111,126,129,136]()`

### UI Component Libraries

OpenMAIC integrates a specialized set of UI primitives and rich text editing tools:

- **Radix UI & Base UI**: Accessible, unstyled primitives for dialogs, sliders, switches, popovers, and checkboxes `[package.json:54,85-89,151]()`.
- **ProseMirror**: Powers structured document editing within slides and quizzes through modules like `prosemirror-state`, `prosemirror-view`, and `prosemirror-model` `[package.json:140-150]()`.
- **Visualizations & Math**: ECharts (`echarts`) for charting, `@xyflow/react` for node diagrams, and KaTeX (`katex`) for mathematical rendering `[package.json:93,104,118]()`.

Sources: `[package.json:54,85-89,93,104,118,140-150,151]()`

---

## AI/LLM Integration Layer

### Vercel AI SDK and Provider SDKs

The application utilizes the Vercel AI SDK (`ai` v6.0.168) alongside official provider SDKs to establish a unified interface for chat completion, streaming, and tool execution `[package.json:94]()`:
- `@ai-sdk/openai` `[package.json:45]()`
- `@ai-sdk/anthropic` `[package.json:42]()`
- `@ai-sdk/google` `[package.json:44]()`
- `@ai-sdk/azure` `[package.json:43]()`
- `@ai-sdk/amazon-bedrock` `[package.json:41]()`

Sources: `[package.json:41-46,94]()`

### Pi Agent and Orchestration Frameworks

- **Pi Agent Core**: `@earendil-works/pi-agent-core` (v0.80.3) and `@earendil-works/pi-ai` drive the multi-agent conversational loop, turn management, and director loops `[package.json:58-59]()`.
- **Model Context Protocol**: `@modelcontextprotocol/sdk` enables protocol-based tool integration and context sharing `[package.json:76]()`.

Sources: `[package.json:58-59,76]()`

---

## Storage and Persistence Layer

### Pluggable Storage Architecture (`@openmaic/storage`)

Persistence is abstracted through `@openmaic/storage`, defining contracts for documents (`DocumentStore`), runtime state (`RuntimeStore`), and media assets (`AssetStore`) `[package.json:84]()`.

### Backend Implementations

- **PostgreSQL 16**: Server-side durable persistence is interfaced via the `pg` driver `[package.json:135]()`.
- **IndexedDB**: Client-side caching and offline storage are managed using Dexie (`dexie` v4.2.1) `[package.json:100]()`.
- **AWS S3**: Binary asset and object storage utilize `@aws-sdk/client-s3` and `@aws-sdk/s3-request-presigner` `[package.json:51,53]()`.

Sources: `[package.json:51,53,84,100,135]()`

---

## Custom Monorepo Packages

OpenMAIC organizes domain-specific subsystems into internal workspace packages `[package.json:79-84]()`:

| Package Name | Description |
| --- | --- |
| `@openmaic/dsl` | Classroom and stage schemas, JSON Schema tooling, and migration registries `[package.json:79]()` |
| `@openmaic/renderer` | Slide canvas rendering engine and snapshot rasterizers `[package.json:83]()` |
| `@openmaic/generation` | Outline and scene generation pipeline, prompts, and typed data surfaces `[package.json:81]()` |
| `@openmaic/importer` | PPTX-to-MAIC import pipeline and media conversion serializers `[package.json:82]()` |
| `@openmaic/storage` | Pluggable persistence contracts and backend adapters `[package.json:84]()` |
| `@openmaic/editor` | Pro-mode editing surface, gestures, and ProseMirror schemas `[package.json:80]()` |
| `mathml2omml` | MathML to Office Math Markup conversion for PowerPoint equations `[package.json:122]()` |
| `pptxgenjs` | Customized PowerPoint generation engine with math support `[package.json:138]()` |

Sources: `[package.json:79-84,122,138]()`

---

## Technology Mapping Diagrams

### Diagram 1: AI Provider Resolution and Model Routing Mapping

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        EnvKey["\"OPENAI_API_KEY=sk-...\""]
        YamlConfig["\"openmaic.yml provider preset\""]
    end

    subgraph CodeEntitySpace
        GetModel["getModel in lib/ai/providers.ts"]
        GetProvider["getProvider validation"]
        AIAdapters["@ai-sdk/openai & @ai-sdk/anthropic"]
    end

    EnvKey --> GetModel
    YamlConfig --> GetProvider
    GetModel --> GetProvider
    GetProvider --> AIAdapters
```

Sources: `[lib/ai/providers.ts:31-45]`, `[package.json:41-46]`

### Diagram 2: Persistence Request to Storage Backend Mapping

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        SaveReq["\"Save classroom progress / agent session\""]
        UploadReq["\"Upload material document / media asset\""]
    end

    subgraph CodeEntitySpace
        DocStore["DocumentStore contract in @openmaic/storage"]
        RuntimeStore["RuntimeStore contract in @openmaic/storage"]
        AssetStore["AssetStore contract in @openmaic/storage"]
    end

    subgraph Backends
        PostgreSQL["PostgreSQL 16 via pg driver"]
        IndexedDB["IndexedDB via Dexie"]
        S3["AWS S3 via @aws-sdk/client-s3"]
    end

    SaveReq --> DocStore
    SaveReq --> RuntimeStore
    UploadReq --> AssetStore
    DocStore --> PostgreSQL
    RuntimeStore --> IndexedDB
    AssetStore --> S3
```

Sources: `[package.json:51,84,100,135]`

---

## Build, Testing, and CI/CD Infrastructure

- **Build & Package Management**: Managed via `pnpm` workspace protocols. The root `postinstall` script compiles all internal packages in sequence `[package.json:10-11]()`.
- **Testing Suites**: Unit tests run via **Vitest**, E2E testing utilizes **Playwright**, and evaluation suites execute under `eval/` `[package.json:28-36]()`.
- **Deployment**: Production deployment is supported via multi-stage Dockerfiles (`Dockerfile`) utilizing Next.js standalone outputs `[package.json:128]()`.

Sources: `[package.json:10-36,128]()`

---

# Page: Key Features

# Key Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README-zh.md](README-zh.md)
- [README.md](README.md)
- [components/chat/chat-area.tsx](components/chat/chat-area.tsx)
- [components/chat/lecture-notes-view.tsx](components/chat/lecture-notes-view.tsx)
- [components/chat/use-chat-sessions.ts](components/chat/use-chat-sessions.ts)
- [components/roundtable/index.tsx](components/roundtable/index.tsx)
- [components/roundtable/presentation-speech-overlay.tsx](components/roundtable/presentation-speech-overlay.tsx)
- [components/settings/agent-settings.tsx](components/settings/agent-settings.tsx)
- [components/stage.tsx](components/stage.tsx)
- [lib/buffer/stream-buffer.ts](lib/buffer/stream-buffer.ts)
- [lib/chat/pi/tools/cue-user.ts](lib/chat/pi/tools/cue-user.ts)
- [lib/orchestration/summarizers/state-context.ts](lib/orchestration/summarizers/state-context.ts)
- [lib/types/chat.ts](lib/types/chat.ts)
- [package.json](package.json)
- [tests/lib/buffer/stream-buffer.test.ts](tests/lib/buffer/stream-buffer.test.ts)
- [tests/lib/chat/pi/cue-user.test.ts](tests/lib/chat/pi/cue-user.test.ts)
- [tests/lib/chat/use-chat-sessions.test.ts](tests/lib/chat/use-chat-sessions.test.ts)

</details>



OpenMAIC is a comprehensive multi-agent interactive classroom platform that transforms user prompts and study materials into rich, structured educational experiences featuring AI-guided narration, interactive content, and collaborative discussions. This page presents a detailed technical overview of OpenMAIC’s principal features, including their implementation, data flow, and salient code entities.

---

## 1. Automated Generation & Agent Workbench (Pro Mode)

OpenMAIC provides two primary content creation approaches:

- A **one-click classroom generation pipeline** that automatically produces a structured course from a natural language prompt and uploaded materials.
- A **Pro Workbench** accessible at `/workspace` — a chat-centric environment where users interact with an intelligent planning agent to iteratively build, edit, and refine courses.

### Implementation Details

The generation pipeline is implemented across the `@openmaic/generation` package, primarily utilizing:

- **Outline Generation**: Produces a hierarchical course outline from input prompts using `outline-generator.ts`.
- **Scene Generation**: Transforms outline nodes into diverse scene types with detailed content, handled via `scene-generator.ts`.
- **Session Management**: The Pro Workbench uses durable background sessions via `useWorkbenchStore` (in `lib/workbench/session-store.ts`) and `SessionRunner` (in `lib/agent/session-runner.ts`), enabling resumable and steerable generation workflows.
- **Document Processing**: Uploaded course materials (PDFs, audio, video) are processed by extractors (e.g., `unpdf`, MinerU, AliDocMind) and ingested into the Retrieval-Augmented Generation (RAG) subsystem (`lib/rag/`), which preprocesses materials into text chunks indexed to enhance prompt context.

### Data Flow & Modules

```mermaid
graph TB
    "UserPrompt"["Natural Language Prompt / Materials"] --> "POST /api/generate-classroom"
    
    subgraph "Code Entity Space: Generation & Workbench"
        "POST /api/generate-classroom" --> "useWorkbenchStore<br>(lib/workbench/session-store.ts)"
        "useWorkbenchStore" --> "SessionRunner<br>(lib/agent/session-runner.ts)"
        "SessionRunner" --> "outline-generator.ts<br>(@openmaic/generation)"
        "outline-generator.ts" --> "scene-generator.ts<br>(@openmaic/generation)"
        "scene-generator.ts" --> "DocumentStore<br>(@openmaic/storage)"
    end

    "DocumentStore" --> "PostgreSQL Persistence<br>(db/postgres.ts)"
```

The background session runner manages task queues and communicates state updates via event streams, allowing real-time UI updates and safe cancellation. Durable persistence supports recovery and long-running generation tasks.

Sources: [README.md:47-53](), [README.md:50-51](), [package.json:74-79]()

---

## 2. Classroom Scene Types & DSL Architecture

OpenMAIC represents all educational content through a strongly-typed Domain-Specific Language (DSL) defined in the `@openmaic/dsl` package. The declarative DSL enables separation of content semantics from rendering, handled by the `@openmaic/renderer` package and UI wrappers in React components.

### Major Scene Types

| Scene Type  | Schema & Module                | Rendering & Execution                 |
|-------------|-------------------------------|-------------------------------------|
| **Slides**  | `SlidesScene` (`dsl` package) | `EditableSlideCanvas` (`editor` package) for canvas editing and manipulation |
| **Quizzes** | `QuizScene`                   | Interactive quiz components with AI evaluation and feedback logic |
| **Interactive** | `InteractiveScene`           | Embedded interactive HTML simulations hosted by `InteractiveIframeHost` |
| **Project-Based Learning (PBL)** | `PBLScene`                   | Full PBL v2/v3 runtime with role selection, issue boards, question/judge agents, using `lib/pbl` |

### Scene Rendering & Interaction Flow

```mermaid
graph LR
    subgraph "Input (Natural Language & User Interaction)"
        "Student Answer / UI Gestures" --> "Stage Component<br>(components/stage.tsx)"
    end

    subgraph "Renderers & Playback Engines"
        "Stage Component" --> "PlaybackChromeRoot<br>(components/edit/PlaybackChromeRoot.tsx)"
        "Stage Component" --> "EditChromeRoot<br>(components/edit/EditChromeRoot.tsx)"
        "PlaybackChromeRoot" --> "InteractiveIframeHost<br>(components/scene-renderers/InteractiveIframeHost.tsx)"
        "PlaybackChromeRoot" --> "Roundtable Component<br>(components/roundtable/index.tsx)"
    end

    subgraph "Logic & State Management"
        "PlaybackChromeRoot" --> "useStageStore<br>(lib/store/index.ts)"
        "PlaybackChromeRoot" --> "ActionEngine<br>(lib/action/engine.ts)"
    end
```

### Notable Details

- The slide editor supports precise direct manipulation of elements with drag, resize, rotate, and multi-select through `useEditGesture` hooks.
- PBL v2 and v3 include multiple agents for facilitation, including Question/Judge agents, integrated project catalogs, seven-step milestones, and integration with sandbox environments.

Sources: [components/stage.tsx:1-33](), [README.md:46-47](), [CHANGELOG.md:62-63]()

---

## 3. Multi-Agent Orchestration & Roundtable Discussions

OpenMAIC orchestrates classroom narration, Q&A, and discussions via a LangGraph-based finite state machine that manages multiple agent personas:

- The **Director graph** defines talk-turn logic, director agent selection, and conversation states.
- Agents execute their dialogue turns in sequences with real-time streaming output.

### Roundtable Implementation

- The roundtable UI (`Roundtable` in `components/roundtable/index.tsx`) displays participant avatars, active speakers, and interactive speech bubbles.
- `ChatArea` manages message streams and input from users and agents.
- The system uses `StreamBuffer` to synchronize and buffer live server-sent-events (SSE) for streaming chat output.
- Proactive intervention cards and smooth scrolling features enhance discussion usability.

### TTS Audio Synthesis

- Integrated TTS with voice cloning and AI-generated persona timbres supports natural AI narration.
- Auto Voice automatically generates personalized speaking styles on the fly.

Sources: [README.md:35](), [components/roundtable/index.tsx:152-194](), [components/chat/chat-area.tsx:87-113](), [components/chat/use-chat-sessions.ts:29-30](), [CHANGELOG.md:65]()

---

## 4. Interactive Whiteboard & AI-Powered Slide Editing

### Whiteboard System

- Implemented as an SVG-based drawing surface embedded within slide scenes.
- Supports vector drawing operations: freehand lines, shapes, charts, and LaTeX formulas rendered with KaTeX.
- Real-time co-editing and updates enable agents and learners to annotate visuals or create drawings during lessons.

### MAIC Editor Agent (AI Editing)

- Available in Pro Mode, the MAIC Editor Agent runs in the sidebar to interpret natural language edit instructions.
- Uses the edit intent pipeline to parse commands, convert them into validated JSON operations, and apply them to slide elements.
- Supports multi-session edit histories for recoverable, steerable course evolution.

Sources: [CHANGELOG.md:18](), [CHANGELOG.md:62]()

---

## 5. Media Export & Video Generation Pipeline

OpenMAIC provides flexible export capabilities:

### Video Export

- Generates MP4 lecture videos asynchronously via an isolated render-service container.
- Converts classroom actions into an intermediate representation.
- The emitter transpiles this into an offline project ZIP, allowing offline playback or server-side MP4 rendering.
- Supports features like embedded subtitles, interactive quiz and PBL call-to-actions.

### PowerPoint Export

- Utilizes custom packages like `mathml2omml` (for MathML-to-OMML conversion) and `pptxgenjs` to build native `.pptx` PowerPoint files.
- Exports fully editable slides with layout, text, images, formulas, and animations intact.
- Includes support for importing PPTX files as editable classrooms via `@openmaic/importer`.

Sources: [README.md:69](), [CHANGELOG.md:62](), [package.json:114-129]()

---

# Summary Diagram: From Natural Language Features to Core Code Entities

```mermaid
graph TD

    subgraph "Natural Language Features"
        NL[User Prompt / Materials]
        OneClickGen[One-Click Generation Pipeline]
        ProWorkbench[Agent Workbench (Pro Mode)]
        SlidesFeature[Slides - Editing & Playback]
        QuizFeature[Quizzes - Interactive Questions]
        InteractiveFeature[Interactive Simulations]
        PBLFeature[Project-Based Learning (PBL v2/v3)]
        WhiteboardFeature[Interactive Whiteboard]
        RoundtableFeature[Multi-Agent Roundtable Discussions]
        VideoExportFeature[Video & PPTX Export]
        AIEditingFeature[AI-powered Slide Editing]
    end

    subgraph "Code Entity Space - Backend & Runtime"
        API["POST /api/generate-classroom<br>GET /api/generate-classroom/[jobId]"]
        WorkbenchStore["lib/workbench/session-store.ts"]
        SessionRunner["lib/agent/session-runner.ts"]
        OutlineGen["@openmaic/generation/outline-generator.ts"]
        SceneGen["@openmaic/generation/scene-generator.ts"]
        DocumentStore["@openmaic/storage DocumentStore"]
        PostgresSync["db/postgres.ts Persistence Layer"]
        LangGraphDir["director-graph.ts (LangGraph State Machine)"]
        ActionEngine["lib/action/engine.ts"]
        VideoTimeline["VideoTimeline IR & Hyperframes Emitter"]
        PPTXGen["mathml2omml + pptxgenjs packages"]
        RagSubsystem["lib/rag/ RAG Components"]
    end

    subgraph "Code Entity Space - Frontend & UI"
        StageComponent["components/stage.tsx"]
        PlaybackRoot["components/edit/PlaybackChromeRoot.tsx"]
        EditRoot["components/edit/EditChromeRoot.tsx"]
        SlideCanvas["@openmaic/editor EditableSlideCanvas"]
        InteractiveHost["InteractiveIframeHost (components/scene-renderers)"]
        RoundtableUI["components/roundtable/index.tsx (Roundtable)"]
        ChatAreaUI["components/chat/chat-area.tsx"]
        AgentPanel["MAIC Editor AgentPanel Sidebar"]
        WhiteboardSVG["SVG Whiteboard Renderer"]
    end

    %% Relations
    NL --> API
    API --> WorkbenchStore --> SessionRunner
    SessionRunner --> OutlineGen --> SceneGen --> DocumentStore --> PostgresSync

    SessionRunner --> LangGraphDir
    LangGraphDir --> ActionEngine

    SceneGen --> RagSubsystem

    StageComponent --> PlaybackRoot --> SlideCanvas
    PlaybackRoot --> InteractiveHost
    PlaybackRoot --> RoundtableUI --> ChatAreaUI

    EditRoot --> AgentPanel
    EditRoot --> SlideCanvas

    WhiteboardFeature --> WhiteboardSVG
    RoundtableFeature --> LangGraphDir

    VideoExportFeature --> VideoTimeline
    VideoTimeline --> PPTXGen
```

Sources: [README.md:35-75](), [package.json:74-129](), [CHANGELOG.md:18-67](), [components/stage.tsx:1-33](), [components/roundtable/index.tsx:1-194](), [components/chat/chat-area.tsx:87-113](), [lib/workbench/session-store.ts:1-70](), [lib/agent/session-runner.ts:1-80]()

---

# Summary of Key Feature Highlights

| Feature                       | Description                                                                                      | Key Files / Modules                             |
|------------------------------|------------------------------------------------------------------------------------------------|------------------------------------------------|
| **Slides Scenes**             | Editable, rich slide content with text, images, shapes, and animations.                         | `EditableSlideCanvas` (`@openmaic/editor`), `scene-generator.ts` |
| **Quizzes**                  | Various question types with AI grading and adaptive feedback.                                  | DSL quiz scene definitions, UI components      |
| **Interactive Simulations**  | HTML iframe-based interactive simulations integrated into the classroom flow.                   | `InteractiveIframeHost`                         |
| **Project-Based Learning (PBL)** | Collaborative projects with roles, issue boards, and intelligent agent facilitation.             | `lib/pbl/` runtime and UI components            |
| **Whiteboard**               | Real-time SVG-based vector drawing, supporting formulas and charts as visual aids.              | Whiteboard React components, KaTeX integration |
| **Multi-Agent Discussions** | Live AI teacher and student agents orchestrated by state machine for synchronous & asynchronous chat. | `director-graph.ts`, `Roundtable`, `ChatArea`  |
| **Video Export**             | Asynchronous MP4 rendering pipeline using intermediate representations and project packaging.   | Render service, `VideoTimeline`, `Hyperframes` |
| **AI-Powered Editing**       | Natural language slide edits converted to JSON patches via MAIC Editor Agent in Pro Mode.       | `AgentPanel`, edit intent pipeline             |
| **Agent Workbench** (Pro)    | Chat-first workspace for durable, long-lived agent-driven course construction and steering.      | `useWorkbenchStore`, `session-runner.ts`       |

Sources: [README.md:35-75](), [package.json:74-129](), [CHANGELOG.md:18-67]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README-zh.md](README-zh.md)
- [README.md](README.md)
- [package.json](package.json)
- [packages/docs/content/docs/deployment.ar.mdx](packages/docs/content/docs/deployment.ar.mdx)
- [packages/docs/content/docs/deployment.ja.mdx](packages/docs/content/docs/deployment.ja.mdx)
- [packages/docs/content/docs/deployment.mdx](packages/docs/content/docs/deployment.mdx)
- [packages/docs/content/docs/deployment.ru.mdx](packages/docs/content/docs/deployment.ru.mdx)
- [packages/docs/content/docs/deployment.zh-cn.mdx](packages/docs/content/docs/deployment.zh-cn.mdx)
- [packages/docs/content/docs/deployment.zh-tw.mdx](packages/docs/content/docs/deployment.zh-tw.mdx)
- [packages/docs/content/docs/getting-started.ar.mdx](packages/docs/content/docs/getting-started.ar.mdx)
- [packages/docs/content/docs/getting-started.ja.mdx](packages/docs/content/docs/getting-started.ja.mdx)
- [packages/docs/content/docs/getting-started.mdx](packages/docs/content/docs/getting-started.mdx)
- [packages/docs/content/docs/getting-started.ru.mdx](packages/docs/content/docs/getting-started.ru.mdx)
- [packages/docs/content/docs/getting-started.zh-cn.mdx](packages/docs/content/docs/getting-started.zh-cn.mdx)

</details>



This page provides a high-level guide to getting started with OpenMAIC, introducing the initial setup approaches, prerequisites, and first steps. OpenMAIC is a Next.js application that runs on your local machine or server and requires at least one Large Language Model (LLM) provider along with a PostgreSQL database [packages/docs/content/docs/getting-started.mdx:6-7](). 

This is a PARENT page. For detailed step-by-step instructions and advanced parameters, refer to the child pages:
- [Installation & Local Setup](#2.1) — Instructions for cloning the repository, installing dependencies, provisioning PostgreSQL, and running locally.
- [OpenClaw Integration](#2.2) — Explain how to use OpenMAIC through messaging apps (Feishu, Slack, Telegram) via the OpenClaw skill in `skills/openmaic/`.
- [Configuration & API Keys](#2.3) — Guide to setting up `.env.local`, `openmaic.yml`, and configuring LLM and media provider API keys.

Sources: [packages/docs/content/docs/getting-started.mdx:1-8]()

---

## Overview of Setup Paths

OpenMAIC supports three primary setup paths depending on your deployment scenario:

| Setup Path | Use Case | Entry Point | Key Prerequisites |
| --- | --- | --- | --- |
| **Local Development** | Running OpenMAIC locally for development or personal use | Command line interface | Node.js >= 22.19.0, pnpm 10.28.0, PostgreSQL |
| **OpenClaw Integration** | Using OpenMAIC skill within messaging apps (Feishu, Slack, Telegram) | Chat interface | OpenClaw platform installed and connected |
| **Server/Docker Deployment** | Hosting OpenMAIC for team use or production | Docker Compose / CLI | Docker, PostgreSQL database |

### Setup Workflow Comparison

```mermaid
graph TB
    U["User Wants to Use OpenMAIC"] --> Choice{"Choose Setup Path"}
    
    Choice -->|Local Development| Local["Local Setup Flow"]
    Choice -->|Messaging App| Claw["OpenClaw Flow"]
    Choice -->|Cloud / Docker| Deploy["Deployment Flow"]
    
    Local --> LC1["git clone repository"]
    LC1 --> LC2["pnpm install (builds monorepo workspaces)"]
    LC2 --> LC3["Configure .env.local and openmaic.yml"]
    LC3 --> LC4["pnpm db:up (start local PostgreSQL)"]
    LC4 --> LC5["pnpm dev (start Next.js server)"]
    
    Claw --> OC1["clawhub install openmaic"]
    OC1 --> OC2["Chat: 'install OpenMAIC skill'"]
    OC2 --> OC3["Guided setup via messaging app"]
    OC3 --> OC4["Configure API keys"]
    OC4 --> OC5["Chat: 'teach me quantum physics'"]
    
    Deploy --> DP1["Configure openmaic.yml & .env.local"]
    DP1 --> DP2["docker compose up --build"]
    DP2 --> DP3["Access containerized service"]
    
    LC5 --> Use1["Generate Classrooms"]
    OC5 --> Use1
    DP3 --> Use1
```

Sources: [packages/docs/content/docs/getting-started.mdx:16-79](), [CONTRIBUTING.md:35-55]()

---

## Prerequisites & Requirements

Regardless of the installation path, OpenMAIC requires:
1. **Node.js**: Version `22.19.0` or later [packages/docs/content/docs/getting-started.mdx:10]().
2. **pnpm**: Version `10.28.0` [packages/docs/content/docs/getting-started.mdx:11]().
3. **Database**: A PostgreSQL 16 database instance (managed via `pnpm db:up` for local development or Docker Compose) [CONTRIBUTING.md:29-51]().
4. **LLM Provider**: At least one configured provider (such as OpenAI, Anthropic, DeepSeek, or local Ollama/Lemonade) [packages/docs/content/docs/getting-started.mdx:6-12]().

Sources: [packages/docs/content/docs/getting-started.mdx:6-12](), [CONTRIBUTING.md:29-51]()

---

## Configuration Overview

OpenMAIC reads configuration primarily from environment variables in `.env.local` and an optional `openmaic.yml` file at the root directory [packages/docs/content/docs/getting-started.mdx:28-48]().

```bash title=".env.local"
OPENAI_API_KEY=sk-...
DATABASE_URL=postgres://openmaic:openmaic-dev@127.0.0.1:5432/openmaic
```

```yaml title="openmaic.yml"
providers:
  openai:
    preset: openai
    apiKey: ${OPENAI_API_KEY}

slots:
  llm: openai:gpt-5.5
```

For detailed options on model presets, slot configuration, feature flags, and media providers, see [Configuration & API Keys](#2.3).

Sources: [packages/docs/content/docs/getting-started.mdx:34-48]()

---

## First Steps & Verification

Once setup is complete, you can start the development server:

```bash
pnpm dev
```

Open [http://localhost:3000](http://localhost:3000) to view the classroom generator [packages/docs/content/docs/getting-started.mdx:73-79](). You can enter a topic, attach study materials, and click **Generate** to trigger the multi-agent orchestration pipeline.

Sources: [packages/docs/content/docs/getting-started.mdx:73-79]()

---

# Bridging Natural Language Space to Code Entity Space

### Diagram 1: Setup and Startup to Code Entities

```mermaid
graph TB
  UserAction["User runs 'pnpm dev' or 'pnpm build'"] --> NextRunner["Next.js Dev Server (next dev)"]
  NextRunner --> ScriptPrep["Startup Scripts (scripts/sync-interactive-assets.mjs)"]
  ScriptPrep --> DBCheck["PostgreSQL Connection via DATABASE_URL"]
  
  DBCheck --> ConfigLoad["Config Loader (lib/server/provider-config.ts)"]
  ConfigLoad --> EnvParse["Parse .env.local & openmaic.yml"]
  EnvParse --> LLMProviderInit["Initialize AI SDK Providers (ai package)"]
  
  LLMProviderInit --> AppReady["Application Ready at localhost:3000"]

  style UserAction fill:#f9f,stroke:#333,stroke-width:1px
  style NextRunner fill:#bbf,stroke:#333,stroke-width:1px
  style ScriptPrep fill:#ccf,stroke:#333,stroke-width:1px
  style DBCheck fill:#ddf,stroke:#333,stroke-width:1px
  style ConfigLoad fill:#eef,stroke:#333,stroke-width:1px
  style LLMProviderInit fill:#fbb,stroke:#333,stroke-width:1px
  style AppReady fill:#afa,stroke:#333,stroke-width:1px
```

Sources: [package.json:17-18](), [lib/server/provider-config.ts:1-120]()

---

### Diagram 2: OpenClaw Messaging Integration to Server API

```mermaid
graph LR
  MessagingApp["Messaging App (Feishu / Slack / Telegram)"] --> OpenClaw["OpenClaw Agent Runtime"]
  OpenClaw --> SkillFile["Skill Package (skills/openmaic/SKILL.md)"]
  
  SkillFile --> APIRouter["OpenMAIC API Endpoints (/api/generate-classroom)"]
  APIRouter --> JobRunner["Job Manager (lib/job/job-runner.ts)"]
  JobRunner --> GenerationPipeline["Generation Pipeline (@openmaic/generation)"]
  
  style MessagingApp fill:#fdd,stroke:#333,stroke-width:1px
  style OpenClaw fill:#dfd,stroke:#333,stroke-width:1px
  style SkillFile fill:#ffd,stroke:#333,stroke-width:1px
  style APIRouter fill:#ddf,stroke:#333,stroke-width:1px
  style JobRunner fill:#ccf,stroke:#333,stroke-width:1px
  style GenerationPipeline fill:#afa,stroke:#333,stroke-width:1px
```

Sources: [skills/openmaic/SKILL.md](), [pages/api/generate-classroom.ts:1-45]()

---

For detailed implementation procedures, proceed to the child pages:
- [Installation & Local Setup](#2.1)
- [OpenClaw Integration](#2.2)
- [Configuration & API Keys](#2.3)

---

# Page: Installation & Local Setup

# Installation & Local Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README-zh.md](README-zh.md)
- [README.md](README.md)
- [package.json](package.json)
- [packages/docs/content/docs/deployment.ar.mdx](packages/docs/content/docs/deployment.ar.mdx)
- [packages/docs/content/docs/deployment.ja.mdx](packages/docs/content/docs/deployment.ja.mdx)
- [packages/docs/content/docs/deployment.mdx](packages/docs/content/docs/deployment.mdx)
- [packages/docs/content/docs/deployment.ru.mdx](packages/docs/content/docs/deployment.ru.mdx)
- [packages/docs/content/docs/deployment.zh-cn.mdx](packages/docs/content/docs/deployment.zh-cn.mdx)
- [packages/docs/content/docs/deployment.zh-tw.mdx](packages/docs/content/docs/deployment.zh-tw.mdx)
- [packages/docs/content/docs/getting-started.ar.mdx](packages/docs/content/docs/getting-started.ar.mdx)
- [packages/docs/content/docs/getting-started.ja.mdx](packages/docs/content/docs/getting-started.ja.mdx)
- [packages/docs/content/docs/getting-started.mdx](packages/docs/content/docs/getting-started.mdx)
- [packages/docs/content/docs/getting-started.ru.mdx](packages/docs/content/docs/getting-started.ru.mdx)
- [packages/docs/content/docs/getting-started.zh-cn.mdx](packages/docs/content/docs/getting-started.zh-cn.mdx)

</details>



This page provides technical instructions for cloning the OpenMAIC repository, installing dependencies, provisioning PostgreSQL, configuring the runtime environment, and running the application locally. OpenMAIC is a Next.js 16 monorepo workspace managed via `pnpm` [package.json:7, 34-36, 128]().

---

## Prerequisites & System Specifications

OpenMAIC requires a modern Node.js environment and package manager. Verify that your local machine meets the following runtime specifications:

| Requirement | Version | Purpose |
| --- | --- | --- |
| **Node.js** | >= 22.19.0 | Core JavaScript runtime ensuring compatibility with modern syntax and features [package.json:6-8]() |
| **pnpm** | 10.28.0 (Latest) | Package manager required for monorepo workspace linking [packages/docs/content/docs/getting-started.mdx:11]() |
| **Docker** | Latest | Provisioning local PostgreSQL container via `pnpm db:up` [CONTRIBUTING.md:29, 46-51]() |
| **Git** | Latest | Version control and repository retrieval [packages/docs/content/docs/getting-started.mdx:19]() |

**System Dependencies:**
- **Sharp:** High-performance image processing engine used for image manipulation and media generation [package.json:159]()
- **@napi-rs/canvas:** Node-canvas implementation leveraged for server-side rasterization and rendering tasks [package.json:78]()

Sources: [package.json:6-8, 78, 159](), [CONTRIBUTING.md:29-30](), [packages/docs/content/docs/getting-started.mdx:10-13]()

---

## Repository Layout & Workspace Packages

Clone the repository and inspect its monorepo structure:

```bash
git clone https://github.com/THU-MAIC/OpenMAIC.git
cd OpenMAIC
```

The repository contains the following primary packages and directories:
- `packages/`: Houses workspace packages including `@openmaic/dsl`, `@openmaic/renderer`, `@openmaic/storage`, `@openmaic/generation`, `@openmaic/editor`, and `@openmaic/importer` [package.json:79-84]().
- `render-service/`: An isolated Node.js service responsible for headless Chromium rendering and MP4 video export.
- `eval/`: Directory containing evaluation modules for whiteboard layout, orchestration, and AI planning [package.json:32-36]().
- `scripts/`: Build utilities, synchronization scripts, and testing helpers [package.json:10-18]().

Sources: [package.json:10-18, 32-36, 79-84](), [packages/docs/content/docs/getting-started.mdx:19-22]()

---

## Dependency Installation & Workspace Build Pipeline

Run the workspace installation command from the repository root:

```bash
pnpm install
```

This triggers the `postinstall` script, compiling internal workspace packages under `packages/` so they are consumable by the Next.js application [package.json:10-11]() via the `workspace:*` protocol [package.json:79-84]().

### Diagram: Workspace Package Build to Code Entity Mapping

The following diagram bridges natural language workspace concepts to concrete code entities and package directories defined in `package.json`:

```mermaid
graph TD
    RootBuild["pnpm install / postinstall [package.json:10-11]"]
    
    subgraph CodeEntitySpace["Workspace Package Code Entities"]
        DSLPkg["@openmaic/dsl [packages/@openmaic/dsl]"]
        GenPkg["@openmaic/generation [packages/@openmaic/generation]"]
        RendererPkg["@openmaic/renderer [packages/@openmaic/renderer]"]
        StoragePkg["@openmaic/storage [packages/@openmaic/storage]"]
        EditorPkg["@openmaic/editor [packages/@openmaic/editor]"]
        ImporterPkg["@openmaic/importer [packages/@openmaic/importer]"]
    end

    RootBuild -->|"Compiles"| DSLPkg
    RootBuild -->|"Compiles"| GenPkg
    RootBuild -->|"Compiles"| RendererPkg
    RootBuild -->|"Compiles"| StoragePkg
    RootBuild -->|"Compiles"| EditorPkg
    RootBuild -->|"Compiles"| ImporterPkg
```

Sources: [package.json:10-11, 79-84]()

---

## Database Provisioning & PostgreSQL Setup

OpenMAIC utilizes a server-first architecture where courses, generation runs, and runtime states are persisted in PostgreSQL. The application server refuses to start without a valid `DATABASE_URL` [packages/docs/content/docs/getting-started.mdx:63]().

1. Start the local development PostgreSQL container using Docker Compose:
   ```bash
   pnpm db:up
   ```
   *(To stop the database without losing data, run `pnpm db:down` [CONTRIBUTING.md:57].)*

2. Configure the connection string in your local environment file [packages/docs/content/docs/getting-started.mdx:69-71]().

Sources: [package.json:20-21](), [CONTRIBUTING.md:46-58](), [packages/docs/content/docs/getting-started.mdx:63-71]()

---

## Configuration & Environment Variables

1. Copy the example environment template [CONTRIBUTING.md:43]():
   ```bash
   cp .env.example .env.local
   ```

2. Set the `DATABASE_URL` and configure your LLM provider credentials [packages/docs/content/docs/getting-started.mdx:31-48, 69-71]():
   ```bash
   DATABASE_URL=postgres://openmaic:openmaic-dev@127.0.0.1:5432/openmaic
   ```

Model and service providers can also be declared in `openmaic.yml` at the repository root [packages/docs/content/docs/getting-started.mdx:40-48]().

Sources: [CONTRIBUTING.md:43-51](), [packages/docs/content/docs/getting-started.mdx:31-48, 69-71]()

---

## Running Locally & Development Workflow

Start the Next.js development server with hot reloading [packages/docs/content/docs/getting-started.mdx:73-77]():

```bash
pnpm dev
```

The application will be accessible at `http://localhost:3000` [packages/docs/content/docs/getting-started.mdx:79]().

### Diagram: Local Request & Execution Flow

The following diagram bridges natural language orchestration concepts to concrete module execution routes and functions:

```mermaid
sequenceDiagram
    participant DevClient as "Browser / Client"
    participant NextServer as "Next.js Dev Server [package.json:17]"
    participant GenPipeline as "@openmaic/generation Pipeline"
    participant PgStore as "PostgreSQL Persistence [packages/@openmaic/storage]"

    DevClient->>NextServer: "pnpm dev [package.json:17]"
    NextServer-->>DevClient: "Serve UI at http://localhost:3000"
    DevClient->>NextServer: "POST /api/generate-classroom"
    NextServer->>GenPipeline: "Execute outline & scene generation"
    GenPipeline->>PgStore: "Persist runtime state & document (DATABASE_URL)"
    PgStore-->>NextServer: "Acknowledge write transaction"
    NextServer-->>DevClient: "Stream generation progress & classroom state"
```

Sources: [package.json:17](), [packages/docs/content/docs/getting-started.mdx:73-79]()

---

## Testing & Quality Checks

Run the automated test suites and validation checks prior to committing changes [CONTRIBUTING.md:91-100]():

- **Unit Tests:** Execute Vitest-based unit tests [package.json:28]():
  ```bash
  pnpm test
  ```
- **Type Checking:** Run TypeScript validation [CONTRIBUTING.md:99]():
  ```bash
  npx tsc --noEmit
  ```
- **Linting & Formatting:** Ensure code style invariants [package.json:22, 26]():
  ```bash
  pnpm lint
  pnpm check
  ```

Sources: [package.json:22, 26, 28](), [CONTRIBUTING.md:91-100]()

---

# Page: OpenClaw Integration

# OpenClaw Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/check-clawhub-version.mjs](.github/scripts/check-clawhub-version.mjs)
- [.github/scripts/publish-openmaic-skill.sh](.github/scripts/publish-openmaic-skill.sh)
- [.github/workflows/publish-openmaic-skill.yml](.github/workflows/publish-openmaic-skill.yml)
- [app/api/generate-classroom/route.ts](app/api/generate-classroom/route.ts)
- [lib/generation-run-client/course-card.ts](lib/generation-run-client/course-card.ts)
- [skills/openmaic/SKILL.md](skills/openmaic/SKILL.md)
- [skills/openmaic/references/extend-cookbook.md](skills/openmaic/references/extend-cookbook.md)
- [skills/openmaic/references/extend-sdk.md](skills/openmaic/references/extend-sdk.md)
- [skills/openmaic/references/extend.md](skills/openmaic/references/extend.md)
- [skills/openmaic/references/generate-flow.md](skills/openmaic/references/generate-flow.md)
- [skills/openmaic/references/live-demo.md](skills/openmaic/references/live-demo.md)
- [skills/openmaic/references/provider-keys.md](skills/openmaic/references/provider-keys.md)
- [tests/api/generate-classroom.test.ts](tests/api/generate-classroom.test.ts)
- [tests/ci/check-clawhub-version.test.ts](tests/ci/check-clawhub-version.test.ts)
- [tests/ci/publish-openmaic-skill.test.ts](tests/ci/publish-openmaic-skill.test.ts)
- [tests/generation-run-client/cards-and-steps.test.ts](tests/generation-run-client/cards-and-steps.test.ts)
- [tests/lint-llm-entry-guard.test.ts](tests/lint-llm-entry-guard.test.ts)
- [tests/store/kv-persist.test.ts](tests/store/kv-persist.test.ts)
- [tests/workbench/workspace-generating-courses.test.ts](tests/workbench/workspace-generating-courses.test.ts)
- [tests/workbench/workspace-rail-session-rename.test.ts](tests/workbench/workspace-rail-session-rename.test.ts)

</details>



## Purpose and Scope

This page documents how to use OpenMAIC through conversational AI agents and messaging applications (such as Feishu, Slack, and Telegram) via the **OpenClaw skill** located in `skills/openmaic/` [skills/openmaic/SKILL.md:1-6](). The OpenClaw integration provides a guided, confirmation-heavy Standard Operating Procedure (SOP) for setting up, configuring, running, and integrating OpenMAIC without requiring direct browser interaction with the web interface.

The skill manages phased workflows including repository cloning (`references/clone.md`), startup mode selection (`references/startup-modes.md`), server-side provider key configuration (`references/provider-keys.md`), service verification, and asynchronous classroom generation (`references/generate-flow.md`). It supports both the official OpenMAIC Live Demo cloud edition (`references/live-demo.md`) and local or extended deployment environments (`references/extend.md`).

Sources: `[skills/openmaic/SKILL.md:1-6]`, `[skills/openmaic/references/generate-flow.md:1-13]()`

---

## Skill Metadata and Invocation

The OpenClaw integration is wrapped in a dedicated skill specified in `skills/openmaic/SKILL.md`. Its core metadata attributes define its behavior:

| Property        | Value                                                                                      |
|-----------------|--------------------------------------------------------------------------------------------|
| Name            | `openmaic`                                                                                  |
| Description     | OpenMAIC assistant for setting up, generating, and extending OpenMAIC.                      |
| User-invocable  | `true`                                                                                     |
| Emoji           | 🏫                                                                                         |

The skill is invoked by user intents relating to generating multi-agent interactive classrooms or extending the platform. It enforces stepwise progression and explicit user confirmation before performing state-changing operations (such as cloning a repository or reading local disk files) to prevent unwanted side effects.

Core operational rules mandate that the OpenClaw agent never assumes its own model or API key will be reused by OpenMAIC, rejects runtime-injected provider overrides, and directs users to configure server-side configuration files (`openmaic.yml` and `.env.local`) rather than passing raw API keys through chat.

Sources: `[skills/openmaic/SKILL.md:1-26]()`

---

## Skill File Structure and Workflow References

The OpenClaw skill logic is organized into modular reference documents and configuration bindings:

```mermaid
graph TB
    SKILL["skills/openmaic/SKILL.md"]
    Clone["references/clone.md"]
    Startup["references/startup-modes.md"]
    ProviderKeys["references/provider-keys.md"]
    Generate["references/generate-flow.md"]
    LiveDemo["references/live-demo.md"]
    Extend["references/extend.md"]
    OpenClawConfig["~/.openclaw/openclaw.json"]
    ApiRoute["app/api/generate-classroom/route.ts"]

    SKILL --> Clone
    SKILL --> Startup
    SKILL --> ProviderKeys
    SKILL --> Generate
    SKILL --> LiveDemo
    SKILL --> Extend

    OpenClawConfig --> SKILL
    Generate --> ApiRoute
```

- `skills/openmaic/SKILL.md` loads phase-specific references based on the user's setup mode [skills/openmaic/SKILL.md:52-67]().
- Configuration defaults (such as `accessCode`, `repoDir`, and `url`) are stored in `~/.openclaw/openclaw.json` under `skills.entries.openmaic.config` [skills/openmaic/SKILL.md:27-46]().
- Classroom generation calls the backend route `POST /api/generate-classroom`, implemented in `app/api/generate-classroom/route.ts` [app/api/generate-classroom/route.ts:30-83]().

Sources: `[skills/openmaic/SKILL.md:27-56]`, `[app/api/generate-classroom/route.ts:30-83]()`

---

## SOP Phase Progression Flow

OpenClaw executes a multi-phase Standard Operating Procedure with conditional routing depending on user configuration and intent:

```mermaid
stateDiagram-v2
    [*] --> Phase0

    Phase0: "Phase 0: Choose Mode"
    Phase1: "Phase 1: Clone/Reuse Repo"
    Phase2: "Phase 2: Choose Startup Mode"
    Phase3: "Phase 3: Configure Provider Keys"
    Phase4: "Phase 4: Start and Verify Service"
    Phase5: "Phase 5: Generate Classroom"

    LiveDemoMode: "Live Demo Mode (accessCode)"
    ExtendMode: "Extend or SDK Mode (二次开发)"

    Phase0 --> Phase1: "User selects local mode"
    Phase0 --> LiveDemoMode: "accessCode found in config"
    Phase0 --> ExtendMode: "User intent for extension or SDK"

    Phase1 --> Phase2: "Repo confirmed"
    Phase2 --> Phase3: "Startup mode selected"
    Phase3 --> Phase4: "Provider keys configured"
    Phase4 --> Phase5: "Service verified healthy"

    LiveDemoMode --> Phase5: "Use Live Demo APIs"
    ExtendMode --> [*]: "Secondary development"

    Phase5 --> [*]: "Generation complete"
```

- **Phase 0 (Choose Mode):** Inspects `~/.openclaw/openclaw.json`. If an `accessCode` is found, routes directly to Live Demo mode (unless secondary development is requested). Otherwise, presents choices for Local Mode, Live Demo, or Extension/SDK mode [skills/openmaic/SKILL.md:53-67]().
- **Phases 1–4:** Local deployment setup, repository reuse, startup mode selection, and `.env.local` / `openmaic.yml` provider key provisioning [skills/openmaic/SKILL.md:68-90]().
- **Phase 5:** Executes classroom generation via `POST /api/generate-classroom` and polls the resulting job lifecycle [skills/openmaic/SKILL.md:91-97]().

Sources: `[skills/openmaic/SKILL.md:53-97]()`

---

## Server-Side Provider Key Configuration

OpenMAIC generation does not inherit runtime model choices or API keys from the calling OpenClaw agent instance [skills/openmaic/references/provider-keys.md:3-6](). Instead, all model bindings and credentials are resolved strictly on the server:

- **`openmaic.yml` & `.env.local`:** The operator declares providers, references environment secrets using `${VAR}` syntax, and assigns models to capability slots (`llm`, `image`, `video`, `tts`, `webSearch`, etc.) [skills/openmaic/references/provider-keys.md:7-11]().
- **Web App Model Settings:** Operators or users can alternatively configure token plans and model services directly via the web UI, which stores settings securely on the server [skills/openmaic/references/provider-keys.md:10-11]().
- **No Request-Time Overrides:** Legacy request headers (`x-model`, `x-api-key`, `x-base-url`, etc.) are deprecated and ignored by the server once capability slots are configured [skills/openmaic/references/provider-keys.md:12-15]().

Sources: `[skills/openmaic/references/provider-keys.md:1-35]()`

---

## Classroom Generation API Seam and Data Flow

When generating classrooms through messaging apps, the OpenClaw skill invokes the core server API endpoint.

### Request Contract (`POST /api/generate-classroom`)

The endpoint accepts a JSON body containing course requirements and optional material IDs [skills/openmaic/references/generate-flow.md:32-38]():

- `requirement` (string, required): Describes what the classroom should teach. The course language follows the requirement and uploaded sources [skills/openmaic/references/generate-flow.md:34]().
- `materialIds` (string array, optional): Up to 5 material IDs returned by `POST /api/materials` [skills/openmaic/references/generate-flow.md:35]().

Behind the route handler in `app/api/generate-classroom/route.ts`, the server authenticates the owner via `withRequestOwner`, parses the body via `parseClassroomJobBody`, checks required model readiness via `requiredModelRefusal`, and starts an asynchronous generation run via `startGenerationRun` [app/api/generate-classroom/route.ts:30-53]().

```mermaid
graph TD
    Client["OpenClaw Skill (Message App)"]
    Route["POST /api/generate-classroom (app/api/generate-classroom/route.ts)"]
    Identity["withRequestOwner (lib/server/identity/with-owner.ts)"]
    Parser["parseClassroomJobBody (lib/server/generate-classroom-job.ts)"]
    JobRunner["startGenerationRun (lib/server/generation/run/start.ts)"]
    Storage["Server Persistence / PostgreSQL"]

    Client -->|HTTP POST JSON | Route
    Route --> Identity
    Identity -->|Principal + OwnerId| Parser
    Parser -->|Validated Input| JobRunner
    JobRunner -->|Async Run & Epoch Fencing| Storage
    Route -->|HTTP 202 Accepted + JobView| Client
```

Sources: `[skills/openmaic/references/generate-flow.md:30-42]`, `[app/api/generate-classroom/route.ts:30-83]()`

---

## Natural-Language to Code Entity Mapping

To bridge natural language intents from messaging platforms (Feishu, Slack, Telegram) to OpenMAIC's internal codebase entities, the OpenClaw skill coordinates with server handlers and client run states according to the following system architecture:

```mermaid
graph LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Intent["Chat Prompt: Teach Quantum Physics"]
        UserChoice["Mode Selection & Provider Setup"]
    end

    subgraph IntegrationSpace["OpenClaw Skill Space"]
        SkillFile["skills/openmaic/SKILL.md"]
        GenFlow["skills/openmaic/references/generate-flow.md"]
        ConfigRef["skills/openmaic/references/provider-keys.md"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        RouteAPI["app/api/generate-classroom/route.ts"]
        JobStart["lib/server/generation/run/start.ts"]
        JobRunner["lib/server/classroom-job-runner.ts"]
        StorageStore["lib/server/classroom-storage.ts"]
    end

    Intent --> SkillFile
    UserChoice --> ConfigRef
    SkillFile --> GenFlow
    GenFlow --> RouteAPI
    RouteAPI --> JobStart
    JobStart --> JobRunner
    JobRunner --> StorageStore
```

Sources: `[skills/openmaic/SKILL.md:1-96]`, `[skills/openmaic/references/generate-flow.md:1-114]`, `[app/api/generate-classroom/route.ts:1-83]()`

---

## Execution Sequence and Polling Loop

The following sequence diagram illustrates the end-to-end flow from chat invocation through server job creation and polling:

```mermaid
sequenceDiagram
    participant User as "Messaging App User"
    participant Skill as "OpenClaw Skill (SKILL.md)"
    participant API as "POST /api/generate-classroom (route.ts)"
    participant Runner as "startGenerationRun()"
    participant Store as "Classroom Storage"

    User->>Skill: "Generate a lesson on quantum mechanics"
    Skill->>API: POST /api/generate-classroom { requirement }
    API->>Runner: startGenerationRun(ownerId, input, options)
    Runner->>Store: Initialize run record & outline generation
    API-->>Skill: HTTP 202 { jobId, pollUrl, pollIntervalMs }
    loop Polling Loop
        Skill->>API: GET {pollUrl}
        API-->>Skill: Return RunSnapshot status (queued -> outlining -> generating -> completed)
    end
    Skill->>User: Output absolute classroom URL
```

Sources: `[skills/openmaic/references/generate-flow.md:100-114]`, `[app/api/generate-classroom/route.ts:30-57]()`

---

# Page: Configuration & API Keys

# Configuration & API Keys

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [components/settings/index.tsx](components/settings/index.tsx)
- [lib/server/provider-config.ts](lib/server/provider-config.ts)
- [lib/store/settings.ts](lib/store/settings.ts)
- [packages/docs/content/docs/configuration.ar.mdx](packages/docs/content/docs/configuration.ar.mdx)
- [packages/docs/content/docs/configuration.ja.mdx](packages/docs/content/docs/configuration.ja.mdx)
- [packages/docs/content/docs/configuration.mdx](packages/docs/content/docs/configuration.mdx)
- [packages/docs/content/docs/configuration.ru.mdx](packages/docs/content/docs/configuration.ru.mdx)
- [packages/docs/content/docs/configuration.zh-cn.mdx](packages/docs/content/docs/configuration.zh-cn.mdx)
- [packages/docs/content/docs/configuration.zh-tw.mdx](packages/docs/content/docs/configuration.zh-tw.mdx)
- [tests/server/provider-config.test.ts](tests/server/provider-config.test.ts)

</details>



This page provides a comprehensive technical guide on how to configure OpenMAIC’s environment, focusing on `.env.local` setup, `openmaic.yml` / `server-providers.yml` model configuration, and the detailed mechanism for managing API keys and endpoints for LLMs, media generation, TTS, ASR, and other providers.

---

## 1. Configuration Files & Architecture

OpenMAIC’s configuration architecture is designed to supply sensitive provider credentials exclusively on the server side, maintaining security boundaries and avoiding leaking API keys to clients. Configuration data flows from environment variables and YAML files into a structured server-side configuration object, which then informs API key resolutions and provider selections [packages/docs/content/docs/configuration.mdx:6-13]().

| File / Source        | Format                | Priority Level | Use Case                                              |
|---------------------|-----------------------|----------------|------------------------------------------------------|
| `.env.local`         | Flat env variables    | Highest        | Local development, single-tenant setups; defines plain key-value pairs for all providers [.env.example:1-6]() |
| `openmaic.yml` / `server-providers.yml` | Structured YAML | Medium | Managed or multi-provider deployments; enables hierarchical config with admin overrides [packages/docs/content/docs/configuration.mdx:8-13](), [lib/server/provider-config.ts:8-52]() |
| Client Settings Store| Zustand + KVStore     | Lowest         | User-specific provider toggles, custom providers, and caching [lib/store/settings.ts:1-166]() |

The configuration data structure is merged at runtime to form the `ServerConfig` record containing all providers grouped by capability (LLM, TTS, ASR, PDF, Image, Video, Web Search) [lib/server/provider-config.ts:55-65]().

Sources: [.env.example:1-6](), [packages/docs/content/docs/configuration.mdx:6-13](), [lib/server/provider-config.ts:55-65](), [lib/store/settings.ts:1-166]()

---

## 2. Configuration Resolution Flow

OpenMAIC's server-side configuration loader in `lib/server/provider-config.ts` performs the following:

1. Loads the structured `openmaic.yml` or `server-providers.yml` (if present), parsing credentials and configs per provider [packages/docs/content/docs/configuration.mdx:28-32](), [lib/server/provider-config.ts:15-21]().
2. Loads environment variables with prefixes mapped to provider IDs [lib/server/provider-config.ts:76-164]().
3. Merges env variables *over* YAML fields on a field-by-field basis, providing env override control.
4. Populates final internal `ServerConfig` structures used at runtime for API key lookup, base URLs, model whitelisting, and enabled flags [lib/server/provider-config.ts:55-65]().

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    UserEnv["Edit .env.local API keys"]
    UserYAML["Edit openmaic.yml"]
  end
  
  subgraph "CodeEntitySpace"
    PC["lib/server/provider-config.ts"]
    GPC["getServerProviderConfig()"]
    LYF["loadYamlFile()"]
    LES["loadEnvSection()"]
    LLM_MAP["LLM_ENV_MAP"]
    TTS_MAP["TTS_ENV_MAP"]
    IMAGE_MAP["IMAGE_ENV_MAP"]

    UserEnv -.-> LES
    UserYAML -.-> LYF
    GPC --> LYF
    GPC --> LES
    LES --> LLM_MAP
    LES --> TTS_MAP
    LES --> IMAGE_MAP
  end

  subgraph "DataStructures"
    YAML_DATA["YamlData Partial"]
    FINAL_CONFIG["ServerConfig Record"]

    LYF --> YAML_DATA
    LES --> FINAL_CONFIG
  end
```

Sources: [packages/docs/content/docs/configuration.mdx:28-32](), [lib/server/provider-config.ts:15-164](), [lib/server/provider-config.ts:55-65]()

---

## 3. LLM Provider Setup & Environment Mappings

OpenMAIC supports numerous large language model (LLM) providers integrated via the Vercel AI SDK abstraction. Each LLM provider is configured primarily by environment variables with a `{PROVIDER}_API_KEY` naming scheme, optionally with `{PROVIDER}_BASE_URL` and `{PROVIDER}_MODELS` to override defaults or restrict model selection [.env.example:31-46]().

### Key Environment Prefixes for LLM Providers

| Env Prefix       | Provider ID     | Env Prefix       | Provider ID       |
|------------------|-----------------|------------------|-------------------|
| `OPENAI_`        | `openai`        | `ANTHROPIC_`     | `anthropic`       |
| `AZURE_OPENAI_`  | `azure`         | `GOOGLE_`        | `google`          |
| `DEEPSEEK_`      | `deepseek`      | `QWEN_`          | `qwen`            |
| `KIMI_`          | `kimi`          | `MINIMAX_`       | `minimax`         |
| `GLM_`           | `glm`           | `SILICONFLOW_`   | `siliconflow`     |
| `DOUBAO_`        | `doubao`        | `OPENROUTER_`    | `openrouter`      |
| `GROK_`          | `grok`          | `TENCENT_` / `TENCENT_HUNYUAN_` | `tencent-hunyuan` |
| `XIAOMI_` / `MIMO_` | `xiaomi`      | `ATLASCLOUD_`    | `atlascloud`      |
| `OLLAMA_`        | `ollama`        | `BEDROCK_`       | `bedrock`         |

- Azure OpenAI uses deployment names as model IDs and requires `AZURE_OPENAI_BASE_URL` to be configured with the full resource endpoint URL [.env.example:52-55]().
- Local models like Ollama and Lemonade do not require API keys but do require safe allowance of local network access [.env.example:147-156]().
- Model whitelisting is supported by specifying comma-separated lists in `{PROVIDER}_MODELS`, i.e., `OPENAI_MODELS=gpt-5.6,gpt-5.5` to restrict server-managed model authorization [.env.example:31-38]().

Sources: [.env.example:31-158](), [lib/server/provider-config.ts:76-99]()

---

## 4. Media, Audio (TTS/ASR), and PDF Providers

OpenMAIC handles specialized media-related providers through their own prefixed environment variables and corresponding YAML mappings [lib/server/provider-config.ts:101-164]().

### Audio & PDF Providers

- **Text-to-Speech (TTS):** Uses `TTS_<PROVIDER>_API_KEY` and optionally `TTS_<PROVIDER>_BASE_URL` with supported providers such as `openai-tts`, `azure-tts`, `qwen-tts`, `doubao-tts`, and `minimax-tts` [lib/server/provider-config.ts:101-113]().

- **Automatic Speech Recognition (ASR):** Supports `ASR_OPENAI_`, `ASR_QWEN_`, `ASR_AZURE_` plus local engines like FunASR (`ASR_FUNASR_` mapping) [lib/server/provider-config.ts:115-123]().

- **PDF Parsing:** Supports `unpdf` (no key), `mineru` self-hosted or cloud, and AliDocMind which requires separate `ALIDOCMIND_ACCESS_KEY_ID` and `ALIDOCMIND_ACCESS_KEY_SECRET` instead of a single API key [lib/server/provider-config.ts:124-128](), [tests/server/provider-config.test.ts:80-82]().

### Image & Video Generation Providers

- **Image Generation:** Environment variables for `seedream`, `openai-image`, `qwen-image`, `nano-banana`, `minimax-image`, `grok-image`, and `lemonade` are supported [lib/server/provider-config.ts:130-140]().

- **Video Generation:** Providers like `seedance`, `kling`, `veo`, `minimax-video`, and `grok-video` follow similar mappings [lib/server/provider-config.ts:142-149]().

Sources: [lib/server/provider-config.ts:101-164](), [tests/server/provider-config.test.ts:80-82]()

---

## 5. Data Flow: Runtime Resolution & Server Synchronization

The runtime key resolution and configuration synchronization flow is as follows:

1. The client UI syncs provider configuration metadata from the server via `/api/model-config`, which never exposes API keys [lib/store/settings.ts:8-13](), [components/settings/index.tsx:46-51]().
2. When a generation or media request triggers, API keys and base URLs are resolved server-side [lib/server/provider-config.ts:11-17]().
3. The resolver utilities check priorities:
   - If a provider is **server-managed** through `openmaic.yml` or `.env.local` env-vars, the server key and config override user keys [tests/server/provider-config.test.ts:133-138]().
   - If the provider is **unmanaged**, client-supplied API keys (e.g., from user settings store) flow through [tests/server/provider-config.test.ts:140-144]().
4. Backend AI SDKs obtain the resolved key and endpoint to execute the request [lib/server/provider-config.ts:11-17]().

```mermaid
graph LR
  subgraph "NaturalLanguageSpace"
    UserRequest["User initiates classroom generation"]
  end

  subgraph "CodeEntitySpace"
    Route["/api/generate-classroom"]
    GPC["getServerProviderConfig()"]
    RAK["resolveApiKey()"]
    RBU["resolveBaseUrl()"]
    SettingsStore["SettingsDialog and modelView"]
  end

  subgraph "ExecutionEngine"
    AI_SDK["Vercel AI SDK generateText()"]
  end

  UserRequest --> Route
  Route --> GPC
  GPC --> RAK
  GPC --> RBU
  SettingsStore -.->|Client keys if unmanaged| GPC
  RAK --> AI_SDK
  RBU --> AI_SDK
```

The client settings store persists custom preferences and user-scoped options via `@openmaic/storage` backed by browser KV stores or IndexedDB [lib/store/settings.ts:1-22](). Server sync ensures UI selectable models and providers reflect the current operator-allowed server configuration [components/settings/index.tsx:46-51]().

Sources: [lib/store/settings.ts:1-22](), [lib/server/provider-config.ts:11-17](), [components/settings/index.tsx:46-51](), [tests/server/provider-config.test.ts:133-144]()

---

## 6. YAML Configuration Reference (`openmaic.yml`)

Advanced admins manage fleet-wide provider credentials, capability slots, and overrides using `openmaic.yml` alongside environment variables for structured control [packages/docs/content/docs/configuration.mdx:6-13]().

Example partial structure:

```yaml
providers:
  openai:
    preset: openai
    apiKey: ${OPENAI_API_KEY}
    models: [gpt-4o, gpt-4o-mini]
  local:
    preset: openai-compatible
    baseUrl: http://ollama:11434/v1
    models: [qwen3:8b]

slots:
  llm: openai:gpt-4o
  tts: minimax:speech-2.8-turbo
  video: null

lock: [tts]
allowUserKeys: false
```

- Admins can force-disable providers per capability section via `enabled: false` in YAML or with environment variables like `TTS_<PROVIDER>_ENABLED=false`, overriding user toggles to disable wide provider sets [lib/server/provider-config.ts:48-52](), [lib/server/provider-config.ts:175-206]().
- Alias mappings and model pins ensure consistent model availability, with YAML taking a backseat to environment overrides except where keys are unset.

Sources: [packages/docs/content/docs/configuration.mdx:44-87](), [lib/server/provider-config.ts:48-52](), [lib/server/provider-config.ts:175-206]()

---

## 7. Troubleshooting

- **Missing API Key Errors:** Most "No API key configured" failures occur when resolution finds no matching server or client key. Verify environment variable presence (`{PROVIDER}_API_KEY`), YAML config entries, and client overrides [tests/server/provider-config.test.ts:116-131]().
- **Model Selection Issues:** Providers can whitelist active models by setting `{PROVIDER}_MODELS` or `models:` in YAML. If your model does not appear in UI selection, confirm it's included in the allowed list [packages/docs/content/docs/configuration.mdx:95-100]().
- **Provider Disabled by Admin:** An administrator may disable providers using YAML `enabled: false` or environment flags (e.g., `TTS_DOUBAO_ENABLED=false`) [lib/server/provider-config.ts:48-52](). Check server policies if providers become unavailable.

Sources: [packages/docs/content/docs/configuration.mdx:95-100](), [lib/server/provider-config.ts:48-52](), [tests/server/provider-config.test.ts:116-131]()

---

# Summary Table of Environment Variable Prefixes

| Category       | Env Prefixes (examples)                                 | Notes                            |
|----------------|--------------------------------------------------------|---------------------------------|
| LLM Providers  | OPENAI_, AZURE_OPENAI_, ANTHROPIC_, QWEN_, MINIMAX_    | API keys + optional base URLs   |
| TTS Providers  | TTS_OPENAI_, TTS_QWEN_, TTS_MINIMAX_, TTS_DOUBAO_      | Also local engines              |
| ASR Providers  | ASR_OPENAI_, ASR_QWEN_, ASR_FUNASR_                    | Local supported via ASR_FUNASR_ |
| PDF Parsers    | PDF_UNPDF, PDF_MINERU, ALIDOCMIND_ACCESS_KEY_ID        | AliDocMind uses AK/SK instead   |
| Image Providers| IMAGE_SEEDREAM, IMAGE_QWEN_IMAGE, IMAGE_LEMONADE       | Api key optional for lemonade   |
| Video Providers| VIDEO_SEEDANCE, VIDEO_KLING, VIDEO_MINIMAX             |                                 |
| Web Search     | WEB_SEARCH_CLAUDE, WEB_SEARCH_MINIMAX                  |                                 |

Sources: [.env.example:1-158](), [lib/server/provider-config.ts:76-164]()

---

# Page: Core Systems

# Core Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README-zh.md](README-zh.md)
- [README.md](README.md)
- [package.json](package.json)

</details>



This document provides a deep dive into the fundamental subsystems that power OpenMAIC. These systems work together to transform user input and documents into interactive educational experiences, orchestrate multi-agent discussions, execute classroom actions, manage data persistence, enforce security policies, and run sandboxed environments.

For detailed implementation of specific subsystems, see:
- [Classroom Generation Pipeline](#3.1) — Explain the two-stage pipeline: outline generation and scene/content generation with LLM interactions.
- [Multi-Agent Orchestration](#3.2) — Describe the Pi director loop, agent registry, turn management, and tool schemas.
- [Playback Engine & Actions](#3.3) — Detail the action execution system: TTS, spotlight, laser, whiteboard operations, and scene progression.
- [Storage Architecture](#3.4) — Explain file-based job/classroom storage, IndexedDB caching, epoch fencing, and PostgreSQL persistence.
- [Job Management System](#3.5) — Describe the async job runner, job lifecycle, progress tracking, and polling mechanism.
- [Security & Access Control](#3.6) — Document SSRF guards, security headers, iframe sandboxing, and the access-code gate.
- [Sandbox Provider & Project Workspace](#3.7) — Document the E2B-compatible sandbox provider, file/command execution, and project workspace integration.

## System Overview & Architecture

OpenMAIC's architecture organizes fundamental capabilities into cohesive server and client subsystems. At its core, the system transforms natural language user inputs and instructional materials into rich, interactive classroom experiences through several interlinked components.

Key routines live in the server directory, primarily in `lib/server/classroom-generation.ts`, which orchestrates the multi-step classroom generation process [lib/server/classroom-generation.ts:48-87](). This includes calling large language models (LLMs) to generate course outlines, scenes, and media assets.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserReq["User Requirements & PDF Materials"] --> ClassroomGen["Classroom Generation Initiation"]
    end

    subgraph "CodeEntitySpace"
        ClassroomGen --> GenerateClassroom["lib/server/classroom-generation.ts:generateClassroom"]
        GenerateClassroom --> OutlineStream["app/api/generate/scene-outlines-stream/route.ts"]
        OutlineStream --> SceneContent["app/api/generate/scene-content/route.ts"]
        SceneContent --> SceneActions["app/api/generate/scene-actions/route.ts"]
        SceneActions --> DocumentStore["@openmaic/storage:DocumentStore"]
    end
```

**Diagram: Natural Language to Code Entity Mapping — Generation Pipeline**

Sources: [lib/server/classroom-generation.ts:48-87](), [app/api/generate/scene-outlines-stream/route.ts:1-15](), [app/api/generate/scene-content/route.ts:59-116](), [app/api/generate/scene-actions/route.ts:37-92]()

---

## 3.1. Classroom Generation Pipeline

The classroom generation pipeline is a multi-stage asynchronous process that converts user input requirements and optionally uploaded PDFs into multi-scene classrooms featuring slides, quizzes, and interactive simulations.

Implemented in the `generateClassroom()` function [lib/server/classroom-generation.ts:58-199](), the pipeline handles outline generation, scene content creation, action generation, and text-to-speech synthesis while tracking progress and handling job concurrency.

For details, see [Classroom Generation Pipeline](#3.1).

Sources: [lib/server/classroom-generation.ts:58-199]()

---

## 3.2. Multi-Agent Orchestration

OpenMAIC supports multi-agent interactive classroom discussions, managing roles such as teacher, assistants, and students through the Pi director loop and agent profiles.

The orchestration subsystem handles turn-taking, director selection, and agent profile management. Core files include `lib/orchestration/director-graph.ts` and the agent registry in `lib/orchestration/registry/store.ts`.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        AgentsDiscussion["Agent Discussion & Persona Prompting"] --> DirectorTurn["Director Turn Selection"]
    end

    subgraph "CodeEntitySpace"
        DirectorTurn --> AgentProfiles["app/api/generate/agent-profiles/route.ts"]
        AgentProfiles --> RegistryStore["lib/orchestration/registry/store.ts"]
        RegistryStore --> DirectorGraph["lib/orchestration/director-graph.ts"]
        DirectorGraph --> StageAPI["lib/api/stage-api.ts"]
    end
```

**Diagram: Natural Language to Code Entity Mapping — Multi-Agent Orchestration**

Sources: [app/api/generate/agent-profiles/route.ts:130-170](), [lib/server/classroom-generation.ts:17-17]()

For details, see [Multi-Agent Orchestration](#3.2).

Sources: [app/api/generate/agent-profiles/route.ts:130-170](), [lib/server/classroom-generation.ts:17-17]()

---

## 3.3. Playback Engine & Actions

The playback engine executes classroom actions that drive synchronous audio-visual experiences during classroom progression. It supports TTS playback, visual cues such as spotlight and laser pointer highlights, interactive whiteboard operations, and scene switching.

The choreography and timeline specification utilized for video export aligns with playback execution in this engine, ensuring consistent user experience and export quality.

For details, see [Playback Engine & Actions](#3.3).

Sources: [lib/server/classroom-generation.ts:31-34]()

---

## 3.4. Storage Architecture

OpenMAIC implements a pluggable storage architecture accommodating both browser and server environments. Key storage contracts (`RuntimeStore`, `DocumentStore`, `AssetStore`, `AgentSessionStore`) are defined in `@openmaic/storage`.

The system supports stage-storage writes with epoch fencing, keepalive unload saves, IndexedDB caching on clients for offline use, and server-backed PostgreSQL persistence accessed via API proxies.

For details, see [Storage Architecture](#3.4).

Sources: [lib/server/classroom-generation.ts:29-29]()

---

## 3.5. Job Management System

Long-running tasks like classroom generation are managed by the job system, which tracks job state transitions, progress updates, and error codes.

Jobs have lifecycle states such as `queued`, `running`, `succeeded`, and `failed`. The system uses SSE and polling mechanisms to report status updates to clients and maintain asynchronous workflows.

For details, see [Job Management System](#3.5).

Sources: [lib/server/classroom-generation.ts:62-78](), [lib/server/classroom-job-store.ts:1-223]()

---

## 3.6. Security & Access Control

Security is embedded throughout OpenMAIC via SSRF guards, security headers configured in `next.config.ts`, iframe sandboxing for simulations, and access-code gates for owner identity scoping.

For details, see [Security & Access Control](#3.6).

Sources: [app/api/quiz-grade/route.ts:37-44]()

---

## 3.7. Sandbox Provider & Project Workspace

The sandbox provider subsystem supplies an E2B-compatible execution environment managed via `lib/sandbox` and `lib/server/sandbox`. It powers code execution, PTY sessions, file manipulation, and preview rendering for project-based learning (PBL v3) and agent workspaces.

For details, see [Sandbox Provider & Project Workspace](#3.7).

Sources: [CHANGELOG.md:11-11](), [package.json:57-103]()

---

# Page: Classroom Generation Pipeline

# Classroom Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/constants/generation.ts](lib/constants/generation.ts)
- [lib/server/generation/steps/outline.ts](lib/server/generation/steps/outline.ts)
- [lib/server/generation/steps/scene-actions.ts](lib/server/generation/steps/scene-actions.ts)
- [lib/server/generation/steps/scene-content.ts](lib/server/generation/steps/scene-content.ts)
- [lib/server/generation/vision-images.ts](lib/server/generation/vision-images.ts)
- [packages/@openmaic/generation/README.md](packages/@openmaic/generation/README.md)
- [packages/@openmaic/generation/package.json](packages/@openmaic/generation/package.json)
- [packages/@openmaic/generation/src/generation-retry.ts](packages/@openmaic/generation/src/generation-retry.ts)
- [packages/@openmaic/generation/src/index.ts](packages/@openmaic/generation/src/index.ts)
- [packages/@openmaic/generation/src/prompt-formatters.ts](packages/@openmaic/generation/src/prompt-formatters.ts)
- [packages/@openmaic/generation/src/prompts/types.ts](packages/@openmaic/generation/src/prompts/types.ts)
- [packages/@openmaic/generation/src/scene-generator.ts](packages/@openmaic/generation/src/scene-generator.ts)
- [packages/@openmaic/generation/src/scene-prompts.ts](packages/@openmaic/generation/src/scene-prompts.ts)
- [packages/@openmaic/generation/templates/code-content/system.md](packages/@openmaic/generation/templates/code-content/system.md)
- [packages/@openmaic/generation/templates/diagram-content/system.md](packages/@openmaic/generation/templates/diagram-content/system.md)
- [packages/@openmaic/generation/templates/game-content/system.md](packages/@openmaic/generation/templates/game-content/system.md)
- [packages/@openmaic/generation/templates/procedural-skill-content/system.md](packages/@openmaic/generation/templates/procedural-skill-content/system.md)
- [packages/@openmaic/generation/templates/simulation-content/system.md](packages/@openmaic/generation/templates/simulation-content/system.md)
- [packages/@openmaic/generation/templates/slide-content/system.md](packages/@openmaic/generation/templates/slide-content/system.md)
- [packages/@openmaic/generation/templates/visualization3d-content/system.md](packages/@openmaic/generation/templates/visualization3d-content/system.md)
- [packages/@openmaic/generation/test/__snapshots__/scene-prompt-golden.test.ts.snap](packages/@openmaic/generation/test/__snapshots__/scene-prompt-golden.test.ts.snap)
- [packages/@openmaic/generation/test/assets.test.ts](packages/@openmaic/generation/test/assets.test.ts)
- [packages/@openmaic/generation/test/prompt-formatters.test.ts](packages/@openmaic/generation/test/prompt-formatters.test.ts)
- [packages/@openmaic/generation/test/render-scene-prompt.test.ts](packages/@openmaic/generation/test/render-scene-prompt.test.ts)
- [packages/@openmaic/generation/test/scene-content-output-failures.test.ts](packages/@openmaic/generation/test/scene-content-output-failures.test.ts)
- [packages/@openmaic/generation/test/scene-content-prompt-failures.test.ts](packages/@openmaic/generation/test/scene-content-prompt-failures.test.ts)
- [packages/@openmaic/generation/test/scene-generation.test.ts](packages/@openmaic/generation/test/scene-generation.test.ts)
- [packages/@openmaic/generation/test/scene-generator-image-mapping.test.ts](packages/@openmaic/generation/test/scene-generator-image-mapping.test.ts)
- [packages/@openmaic/generation/test/scene-prompt-golden.test.ts](packages/@openmaic/generation/test/scene-prompt-golden.test.ts)
- [packages/@openmaic/generation/test/type-surface.test.ts](packages/@openmaic/generation/test/type-surface.test.ts)
- [tests/generation/outline-standard-desync.test.ts](tests/generation/outline-standard-desync.test.ts)
- [tests/generation/scene-content-asset-id-vision.test.ts](tests/generation/scene-content-asset-id-vision.test.ts)
- [tests/server/generation-steps/scene-actions.test.ts](tests/server/generation-steps/scene-actions.test.ts)
- [tests/server/outline-fallback.test.ts](tests/server/outline-fallback.test.ts)

</details>



## Purpose and Scope

This page documents the Classroom Generation Pipeline, an asynchronous two-stage process that transforms user requirements, optional PDF documents, and research context into fully structured, interactive lessons (`GenerateClassroomResult`). The pipeline orchestrates Large Language Model (LLM) interactions, incremental streaming, scene outline generation (`generateSceneOutlinesFromRequirements`), content elaboration (`generateSceneContent`), action sequencing (`generateSceneActions`), and media asset resolution (`generateMediaForClassroom`, `generateTTSForClassroom`). 

For information on the asynchronous runner executing these steps, see `3.5 Job Management System`. For runtime agent behavior during classroom playback, see `3.2 Multi-Agent Orchestration`.

Sources: [lib/server/classroom-generation.ts:16-174](), [packages/@openmaic/generation/src/scene-generator.ts:1-120]()

---

## Pipeline Architecture

The generation pipeline is split into two primary execution phases backed by the core modules in `@openmaic/generation` and server-side workflow steps:

- **`lib/server/classroom-generation.ts`**: Orchestrates end-to-end classroom generation runs, including model selection (`resolveModel()`), search enrichment, stage execution, and persistence (`persistClassroom()`).
- **`app/api/generate/scene-outlines-stream/route.ts`**: Handles incremental Server-Sent Events (SSE) streaming for Stage 1 outline generation.
- **`lib/server/generation/steps/outline.ts`**: Implements robust streamed outline generation with retries and fallback handling.
- **`lib/server/generation/steps/scene-actions.ts`**: Assembles complete scenes by combining generated content with pedagogical actions using `generateSceneActions()`.
- **`packages/@openmaic/generation/src/scene-generator.ts`**: Contains pure logic for `generateSceneContent()` and backward compatibility adapters.

### Two-Stage Pipeline Flow

```mermaid
graph TB
    Input["GenerateClassroomInput<br/>(requirement + pdfContent)"]
    Initialize["resolveModel()<br/>resolveApiKey()"]
    
    subgraph Stage1["Stage 1: Outline Generation"]
        GenOutlines["generateSceneOutlinesFromRequirements()<br/>lib/server/generation/steps/outline.ts"]
        UniquifyMedia["uniquifyMediaElementIds()<br/>packages/@openmaic/generation/src/outline-media.ts"]
        OutlineResult["SceneOutline[]"]
    end
    
    subgraph Stage2["Stage 2: Scene & Media Generation"]
        GenMedia["generateMediaForClassroom()<br/>lib/server/classroom-generation.ts"]
        
        subgraph SceneLoop["Scene Content Loop"]
            GenContent["generateSceneContent()<br/>packages/@openmaic/generation/src/scene-generator.ts"]
            GenActions["generateSceneActions()<br/>lib/server/generation/steps/scene-actions.ts"]
            CreateScene["buildCompleteScene()<br/>packages/@openmaic/generation/src/scene-builder.ts"]
        end
        
        GenTTS["generateTTSForClassroom()<br/>lib/server/classroom-generation.ts"]
    end
    
    Persist["persistClassroom()<br/>lib/server/persistence/"]
    Result["GenerateClassroomResult"]
    
    Input --> Initialize
    Initialize --> GenOutlines
    GenOutlines --> UniquifyMedia
    UniquifyMedia --> OutlineResult
    
    OutlineResult --> GenMedia
    GenMedia --> GenContent
    GenContent --> GenActions
    GenActions --> CreateScene
    CreateScene --> GenTTS
    GenTTS --> Persist
    Persist --> Result
```

**Diagram: Two-Stage Classroom Generation Pipeline Architecture**

Sources: [lib/server/classroom-generation.ts:16-174](), [lib/server/generation/steps/outline.ts:1-70](), [lib/server/generation/steps/scene-actions.ts:61-192](), [packages/@openmaic/generation/src/scene-generator.ts:75-120]()

---

### Bridging Natural Language Space to Code Entities

```mermaid
graph LR
    subgraph NaturalLanguage["Natural Language Space"]
        NL_Req["User Course Requirement"]
        NL_Outline["Course Outline & Scene Skeletons"]
        NL_Content["Interactive Simulation / Slide Content"]
    end

    subgraph CodeSpace["Code Entity Space"]
        CS_Input["GenerateClassroomInput<br/>lib/server/classroom-generation.ts"]
        CS_Stream["app/api/generate/scene-outlines-stream/route.ts"]
        CS_GenOutlines["generateSceneOutlinesFromRequirements()<br/>packages/@openmaic/generation/src/outline-generator.ts"]
        CS_SceneGen["generateSceneContent()<br/>packages/@openmaic/generation/src/scene-generator.ts"]
    end

    NL_Req --> CS_Input
    CS_Input --> CS_Stream
    CS_Stream --> CS_GenOutlines
    NL_Outline --> CS_GenOutlines
    CS_GenOutlines --> CS_SceneGen
    NL_Content --> CS_SceneGen
```

**Diagram: Bridging Natural Language to Code Entities**

Sources: [lib/server/classroom-generation.ts:48-60](), [app/api/generate/scene-outlines-stream/route.ts:16-45](), [packages/@openmaic/generation/src/outline-generator.ts:1-179](), [packages/@openmaic/generation/src/scene-generator.ts:75-120]()

---

### Code Entity Mapping Table

| Natural Language Concept | Code Entity | Location |
| :--- | :--- | :--- |
| Pipeline Orchestrator Entry | `generateClassroom()` | [lib/server/classroom-generation.ts:176-318]() |
| Outline Generation Stream API | `/api/generate/scene-outlines-stream` | [app/api/generate/scene-outlines-stream/route.ts:1-45]() |
| Outline Generator Implementation | `generateSceneOutlinesFromRequirements()` | [packages/@openmaic/generation/src/outline-generator.ts:1-179]() |
| Stage 2 Content Generator | `generateSceneContent()` | [packages/@openmaic/generation/src/scene-generator.ts:75-120]() |
| Stage 2 Action Generator Wrapper | `generateSceneActions()` | [lib/server/generation/steps/scene-actions.ts:61-192]() |
| Incremental Array Parser | `extractNewOutlines()` | [lib/server/generation/steps/outline.ts:151-220]() |
| Media ID Uniquifier | `uniquifyMediaElementIds()` | [packages/@openmaic/generation/src/outline-media.ts:1-20]() |

Sources: [lib/server/classroom-generation.ts:1-318](), [app/api/generate/scene-outlines-stream/route.ts:1-45](), [packages/@openmaic/generation/src/outline-generator.ts:1-179](), [packages/@openmaic/generation/src/scene-generator.ts:75-120](), [lib/server/generation/steps/outline.ts:151-220]()

---

## Stage 1: Outline Generation

Stage 1 processes user requirements, optional PDF text excerpts, and vision-enabled PDF image slices to produce an array of `SceneOutline` objects.

### Implementation Details

- The function `generateSceneOutlinesFromRequirements()` compiles prompt contexts from user specs and attached material [packages/@openmaic/generation/src/outline-generator.ts:1-179]().
- `uniquifyMediaElementIds()` is invoked to prevent ID collisions among generated media items [packages/@openmaic/generation/src/outline-media.ts:1-20]().
- The `/api/generate/scene-outlines-stream` route uses Server-Sent Events (SSE) to stream outline objects as they are parsed from the LLM response [app/api/generate/scene-outlines-stream/route.ts:1-45]().
- `extractNewOutlines()` incrementally parses partial JSON arrays from the growing stream buffer in $O(n)$ time, extracting top-level scene outlines without waiting for full stream completion [lib/server/generation/steps/outline.ts:151-220]().

```mermaid
sequenceDiagram
    participant Client
    participant API as /api/generate/scene-outlines-stream
    participant Step as generateOutlines()
    participant LLM as streamLLM()

    Client->>API: POST requirements & PDF assets
    API->>Step: Invoke outline step worker
    Step->>LLM: Stream text with outline system prompt
    LLM-->>Step: Stream JSON text deltas
    Step->>Step: extractNewOutlines(buffer)
    Step-->>API: Yield incremental outline events (SSE)
    API-->>Client: Stream scene outlines to browser
```

**Diagram: Incremental Outline Streaming Sequence**

Sources: [app/api/generate/scene-outlines-stream/route.ts:1-45](), [lib/server/generation/steps/outline.ts:1-150]()

---

## Stage 2: Scene Content and Action Generation

Stage 2 takes each `SceneOutline` produced in Stage 1 and generates detailed slide elements, quizzes, code/simulation widgets, or PBL projects, followed by pedagogical action sequences.

### Core Content Generation & Actions

- `generateSceneContent()` accepts a `SceneOutline` and an injected `AICallFn`, returning typed scene content objects (`GeneratedSlideContent`, `GeneratedQuizContent`, `GeneratedInteractiveContent`, `GeneratedPBLContent`) [packages/@openmaic/generation/src/scene-generator.ts:75-120]().
- The module handles backward compatibility by converting legacy `interactiveConfig` structures into modern unified widget definitions via `convertInteractiveConfigToWidget()` and `inferWidgetType()` [packages/@openmaic/generation/src/scene-generator.ts:135-204]().
- `generateSceneActions()` orchestrates speech actions, spotlights, laser pointers, and whiteboard annotations, appending cross-scene narrative continuity using `pageIndex`, `totalPages`, and `previousSpeeches` [lib/server/generation/steps/scene-actions.ts:61-192]().
- Invalid action types returned by models are automatically dropped or retried with empty-fallback behaviors [lib/server/generation/steps/scene-actions.ts:154-167]().

Sources: [packages/@openmaic/generation/src/scene-generator.ts:75-204](), [lib/server/generation/steps/scene-actions.ts:61-192]()

---

## Retries, Fallbacks, and Error Handling

Pipeline steps integrate retry logic and model fallback mechanisms to handle transient provider failures:

- **Same-Model Retries**: Streamed steps (`outline.ts`) retry up to `MAX_STREAM_RETRIES` (2 retries) on the primary model when encountering retryable API errors [lib/server/generation/steps/outline.ts:57-144]().
- **Server-Managed Fallbacks**: If all primary retries fail and the model is server-managed (`serverManaged: true`), `resolveFallbackModel()` switches execution to a configured fallback model (`attachedModelFallback`) [lib/server/generation/steps/outline.ts:13-20](), [tests/server/outline-fallback.test.ts:113-144]().
- **Non-Retryable Errors**: Security violations (e.g. 401 unauthorized, content-filter refusals) abort immediately without triggering model fallbacks [tests/server/outline-fallback.test.ts:92-111], [tests/server/outline-fallback.test.ts:163-176]().

Sources: [lib/server/generation/steps/outline.ts:1-144](), [tests/server/outline-fallback.test.ts:1-180]()

---

## Prompt Templates & Snippets

The generation package bundles markdown-based prompt templates and reusable snippets under `packages/@openmaic/generation/templates/` and `packages/@openmaic/generation/snippets/`.

- **Templates**: Provide system and user instruction files for each prompt ID (`requirements-to-outlines`, `slide-content`, `quiz-content`, `simulation-content`, `diagram-content`, `code-content`, etc.) [packages/@openmaic/generation/test/assets.test.ts:15-30]().
- **Snippets**: Reusable modular blocks (such as `json-output-rules`, `image-instructions`, `interactive-math`, and `speech-tts-readability`) are interpolated into prompts dynamically via `{{snippet:...}}` tags [packages/@openmaic/generation/test/assets.test.ts:31-43], [packages/@openmaic/generation/test/assets.test.ts:107-120]().

Sources: [packages/@openmaic/generation/test/assets.test.ts:1-141]()

---

# References & Sources

- [lib/server/classroom-generation.ts:1-318]()
- [app/api/generate/scene-outlines-stream/route.ts:1-45]()
- [packages/@openmaic/generation/src/outline-generator.ts:1-179]()
- [packages/@openmaic/generation/src/outline-media.ts:1-20]()
- [packages/@openmaic/generation/src/scene-generator.ts:75-204]()
- [lib/server/generation/steps/outline.ts:1-220]()
- [lib/server/generation/steps/scene-actions.ts:61-192]()
- [tests/server/outline-fallback.test.ts:1-180]()
- [packages/@openmaic/generation/test/assets.test.ts:1-141]()

---

# Page: Multi-Agent Orchestration

# Multi-Agent Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/chat/pi/route.ts](app/api/chat/pi/route.ts)
- [e2e/fixtures/interactive-state.ts](e2e/fixtures/interactive-state.ts)
- [e2e/tests/interactive-state-reference.spec.ts](e2e/tests/interactive-state-reference.spec.ts)
- [eval/whiteboard-shapes/README.md](eval/whiteboard-shapes/README.md)
- [eval/whiteboard-shapes/composition-scenarios.ts](eval/whiteboard-shapes/composition-scenarios.ts)
- [eval/whiteboard-shapes/geometry-checks.ts](eval/whiteboard-shapes/geometry-checks.ts)
- [eval/whiteboard-shapes/runner.ts](eval/whiteboard-shapes/runner.ts)
- [lib/agent/runtime/run-native-child.ts](lib/agent/runtime/run-native-child.ts)
- [lib/agent/runtime/tool-timeout.ts](lib/agent/runtime/tool-timeout.ts)
- [lib/chat/pi/director-loop.ts](lib/chat/pi/director-loop.ts)
- [lib/chat/pi/element-reference.ts](lib/chat/pi/element-reference.ts)
- [lib/chat/pi/interactive-state-evidence.ts](lib/chat/pi/interactive-state-evidence.ts)
- [lib/chat/pi/prompts.ts](lib/chat/pi/prompts.ts)
- [lib/chat/pi/tool-schemas.ts](lib/chat/pi/tool-schemas.ts)
- [lib/chat/pi/tools/call-agent.ts](lib/chat/pi/tools/call-agent.ts)
- [lib/chat/pi/tools/classroom-actions.ts](lib/chat/pi/tools/classroom-actions.ts)
- [lib/chat/pi/tools/native-whiteboard.ts](lib/chat/pi/tools/native-whiteboard.ts)
- [lib/chat/pi/tools/read-scene.ts](lib/chat/pi/tools/read-scene.ts)
- [lib/config/feature-flags.ts](lib/config/feature-flags.ts)
- [tests/config/feature-flags.test.ts](tests/config/feature-flags.test.ts)
- [tests/lib/agent/runtime/run-native-child.test.ts](tests/lib/agent/runtime/run-native-child.test.ts)
- [tests/lib/agent/runtime/tool-timeout.test.ts](tests/lib/agent/runtime/tool-timeout.test.ts)
- [tests/lib/chat/pi/call-agent-json-actions.test.ts](tests/lib/chat/pi/call-agent-json-actions.test.ts)
- [tests/lib/chat/pi/director-lifecycle.test.ts](tests/lib/chat/pi/director-lifecycle.test.ts)
- [tests/lib/chat/pi/element-reference-route-l2.test.ts](tests/lib/chat/pi/element-reference-route-l2.test.ts)
- [tests/lib/chat/pi/interactive-component-reference.test.ts](tests/lib/chat/pi/interactive-component-reference.test.ts)
- [tests/lib/chat/pi/native-child-consumer.test.ts](tests/lib/chat/pi/native-child-consumer.test.ts)
- [tests/lib/chat/pi/native-child-route-wiring.test.ts](tests/lib/chat/pi/native-child-route-wiring.test.ts)
- [tests/lib/chat/pi/native-whiteboard.test.ts](tests/lib/chat/pi/native-whiteboard.test.ts)
- [tests/lib/chat/pi/prompts.test.ts](tests/lib/chat/pi/prompts.test.ts)
- [tests/lib/chat/pi/read-scene.test.ts](tests/lib/chat/pi/read-scene.test.ts)

</details>



## Purpose & Scope

The Multi-Agent Orchestration subsystem in OpenMAIC manages dynamic multi-agent discussions, director selection, and turn-taking for interactive classroom sessions. It provides a coordination framework enabling AI agents (teachers, assistants, students) to engage in real-time discourse and interaction with human learners. The system supports both a LangGraph-based state machine for canonical orchestration workflows and an experimental Pi chat runtime implementing a server-authoritative, stateless director loop.

This page details the implementation, data flow, key functions, and classes across:
- Standard multi-agent LangGraph orchestration state machine (`director-graph.ts`)
- Agent registry and profiles
- The Pi chat API route and stateless director runtime loop (`app/api/chat/pi/route.ts`)
- Core tool schemas (`cue_user`, `call_agent`, native whiteboard operations)
- Orchestration summarizers and scene/state context builders

Sources: [app/api/chat/pi/route.ts:1-63](), [lib/chat/pi/director-loop.ts:30-125]()

---

## Architecture Overview & Code Entity Mapping

OpenMAIC’s multi-agent orchestration controls conversation states, director decision logic, agent invocation, and turn transitions. It bridges high-level pedagogical concepts ("Natural Language Space") with backend runtime and agent execution implementations ("Code Entity Space").

### Component Mapping Diagram

```mermaid
graph TB
    subgraph "Natural_Language_Space"
        TeacherRole["Lead Teacher Persona"]
        AssistantRole["Teaching Assistant Persona"]
        StudentRole["Student Peer Persona"]
        DirectorLogic["Classroom Director Decision Flow"]
    end

    subgraph "Code_Entity_Space"
        OrchestrationGraph["createOrchestrationGraph\n(lib/orchestration/director-graph.ts)"]
        PiLoop["runPiDirectorLoop\n(lib/chat/pi/director-loop.ts)"]
        CallAgentTool["buildCallAgentTool\n(lib/chat/pi/tools/call-agent.ts)"]
        BuildAgent["buildAgent\n(lib/agent/runtime/build-agent.ts)"]
        StreamFn["createCallLlmStreamFn\n(lib/agent/runtime/stream-fn.ts)"]
        PromptBuilder["buildDirectorPrompt\n(lib/chat/pi/prompts.ts)"]
    end

    TeacherRole --> PromptBuilder
    AssistantRole --> PromptBuilder
    StudentRole --> PromptBuilder
    DirectorLogic --> OrchestrationGraph
    DirectorLogic --> PiLoop
    PiLoop --> CallAgentTool
    CallAgentTool --> BuildAgent
    BuildAgent --> StreamFn
```

| Component Name               | Role & Responsibility                                                        | Key File Path & Symbols                      |
|-----------------------------|-------------------------------------------------------------------------------|----------------------------------------------|
| `createOrchestrationGraph`   | LangGraph state machine coordinating director selection and agents loop       | `[lib/orchestration/director-graph.ts:1-40]()` |
| `runPiDirectorLoop`           | Experimental stateless server-side multi-turn director loop                  | `[lib/chat/pi/director-loop.ts:30-51]()`     |
| `buildCallAgentTool`          | Constructs the tool permitting the director to invoke classroom agents        | `[lib/chat/pi/tools/call-agent.ts:46-55]()`  |
| `buildDirectorPrompt`         | Produces director system prompts enforcing role behavior and context          | `[lib/chat/pi/prompts.ts:70-115]()`          |

Sources: [lib/orchestration/director-graph.ts:1-40](), [lib/chat/pi/director-loop.ts:30-51](), [lib/chat/pi/tools/call-agent.ts:46-55](), [lib/chat/pi/prompts.ts:70-115]()

---

## Agent Registry & Profiles

The orchestration registry maintains agent configurations defining personas, roles, priorities, and allowlisted capabilities. These profiles characterize the behavior and permissions of each participating AI agent.

Typical roles include:
- **Teacher**: Primary instructor persona, controls lesson flow, explanations, and whiteboard actions.
- **Assistant**: Secondary teaching support, fills knowledge gaps, reformulates explanations.
- **Student**: Peer interaction agents that ask questions or react to teaching; respond briefly.

Agent profile fields include:
- `id`: unique agent identifier.
- `name`: display name.
- `role`: `"teacher"`, `"assistant"`, `"student"`, etc.
- `persona`: natural language prompt snippets guiding dialogue style.
- `priority`: numeric value used by the director to order agent turns.
- `allowedActions`: set of allowed action verbs (e.g., whiteboard drawing, spotlight).

Sources: [tests/lib/chat/pi/prompts.test.ts:14-41](), [tests/lib/chat/pi/native-child-consumer.test.ts:32-44]()

---

## Pi Director Loop & Turn Management

OpenMAIC implements a server-authoritative, stateless director loop using the Pi runtime (`runPiDirectorLoop` in `lib/chat/pi/director-loop.ts`) invoked via the API endpoint at `app/api/chat/pi/route.ts`.

### Turn Management Flow Diagram

```mermaid
graph TD
    ClientRequest["POST /api/chat/pi\n(app/api/chat/pi/route.ts)"] --> ValidateRequest["Validate & Resolve Owner / Model\n(app/api/chat/pi/route.ts:48-63)"]
    ValidateRequest --> RunDirector["runPiDirectorLoop\n(lib/chat/pi/director-loop.ts:30)"]
    
    RunDirector --> DirectorPrompt["Build Director Prompt & Context\n(lib/chat/pi/prompts.ts:70)"]
    DirectorPrompt --> DirectorLLM["Director LLM Reasoning Call"]
    
    DirectorLLM --> DecisionCheck{"Tool Selected?"}
    DecisionCheck -->|call_agent| CallAgent["Execute buildCallAgentTool\n(lib/chat/pi/tools/call-agent.ts)"]
    CallAgent --> ChildExecution["Run Child Agent Turn\n(lib/agent/runtime/run-native-child.ts)"]
    ChildExecution --> DirectorLLM
    
    DecisionCheck -->|cue_user| CueUser["Trigger cue_user Terminal Tool\n(lib/chat/pi/tools/cue-user.ts)"]
    DecisionCheck -->|close_session| CloseSession["Trigger close_session Terminal Tool\n(lib/chat/pi/tools/close-session.ts)"]
    
    CueUser --> StreamSSE["Stream SSE Events to Client"]
    CloseSession --> StreamSSE
```

The loop operates across turns under strict safety and termination rules:
- **Director Prompt**: Directs the primary model to act as classroom director, invoking agents via `call_agent` before terminating with exactly one terminal tool (`cue_user` or `close_session`).
- **Compaction Runtime**: Uses `createDirectorCompactionRuntime` to manage context windows and output tokens during long multi-turn sessions.

Sources: [app/api/chat/pi/route.ts:48-63](), [lib/chat/pi/director-loop.ts:30-140](), [lib/chat/pi/prompts.ts:70-115]()

---

## Tool Schemas

The Pi director loop exposes specialized tools to inspect scenes, invoke agents, manage session state, and manipulate whiteboards.

### Key Tool Definitions

- **`call_agent`**: Delegates a speaking turn or action execution to a specific classroom agent (`agentId`) with a targeted `instruction`. Defined via TypeBox schemas in `lib/chat/pi/tools/call-agent.ts`.
- **`cue_user`**: Terminal tool requesting user input to continue classroom discussions, optionally supplying mutually exclusive choice options (`options`).
- **`close_session`**: Terminal tool concluding a Q&A or discussion side session with an associated `endReason` (e.g., `user_done`, `back_to_lesson`).
- **`read_scene`**: Pulls scene context and outline metadata on-demand to provide grounded material to agents.
- **Native Whiteboard Tools**: Tools allowing agents to interact directly with the SVG whiteboard runtime (e.g., drawing shapes, highlighting elements, updating geometry).

Sources: [lib/chat/pi/tools/call-agent.ts:46-55](), [lib/chat/pi/director-loop.ts:139-166]()

---

## Orchestration Summarizers & Evidence Handlers

To maintain low token consumption while preserving context, OpenMAIC uses modular summarizers located in `lib/orchestration/summarizers/`:

- **Peer Context (`peer-context.ts`)**: Summarizes recent contributions from peer agents to avoid repetitive dialogue.
- **State Context (`state-context.ts`)**: Captures runtime whiteboard inventory and current scene markers.
- **Whiteboard Ledger (`whiteboard-ledger.ts`)**: Tracks chronological whiteboard actions performed by agents for verification and rendering.
- **Scene Evidence Handlers (`read-scene.ts`)**: Ensures agents receive exact slide elements, code snippets, or interactive widget states when discussing courseware.

Sources: [lib/chat/pi/prompts.ts:4-6](), [lib/chat/pi/tools/read-scene.ts:1-25]()

---

# Page: Playback Engine & Actions

# Playback Engine & Actions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/classroom-media/[classroomId]/[...path]/route.ts](app/api/classroom-media/[classroomId]/[...path]/route.ts)
- [components/chat/chat-area.tsx](components/chat/chat-area.tsx)
- [components/chat/lecture-notes-view.tsx](components/chat/lecture-notes-view.tsx)
- [components/chat/use-chat-sessions.ts](components/chat/use-chat-sessions.ts)
- [components/roundtable/index.tsx](components/roundtable/index.tsx)
- [components/roundtable/presentation-speech-overlay.tsx](components/roundtable/presentation-speech-overlay.tsx)
- [components/settings/agent-settings.tsx](components/settings/agent-settings.tsx)
- [components/stage.tsx](components/stage.tsx)
- [lib/action/engine.ts](lib/action/engine.ts)
- [lib/audio/browser-tts-preview.ts](lib/audio/browser-tts-preview.ts)
- [lib/audio/use-tts-preview.ts](lib/audio/use-tts-preview.ts)
- [lib/buffer/stream-buffer.ts](lib/buffer/stream-buffer.ts)
- [lib/chat/pi/tools/cue-user.ts](lib/chat/pi/tools/cue-user.ts)
- [lib/hooks/use-browser-asr.ts](lib/hooks/use-browser-asr.ts)
- [lib/hooks/use-browser-tts.ts](lib/hooks/use-browser-tts.ts)
- [lib/hooks/use-near-viewport.ts](lib/hooks/use-near-viewport.ts)
- [lib/hooks/use-streaming-text.ts](lib/hooks/use-streaming-text.ts)
- [lib/orchestration/summarizers/state-context.ts](lib/orchestration/summarizers/state-context.ts)
- [lib/playback/action-navigation.ts](lib/playback/action-navigation.ts)
- [lib/playback/engine.ts](lib/playback/engine.ts)
- [lib/server/http-range.ts](lib/server/http-range.ts)
- [lib/types/action.ts](lib/types/action.ts)
- [lib/types/chat.ts](lib/types/chat.ts)
- [packages/@openmaic/renderer/src/elements/image/BaseImageElement.tsx](packages/@openmaic/renderer/src/elements/image/BaseImageElement.tsx)
- [tests/api/classroom-media-range.test.ts](tests/api/classroom-media-range.test.ts)
- [tests/audio/asr-language.test.ts](tests/audio/asr-language.test.ts)
- [tests/audio/detect-speech-lang.test.ts](tests/audio/detect-speech-lang.test.ts)
- [tests/lib/buffer/stream-buffer.test.ts](tests/lib/buffer/stream-buffer.test.ts)
- [tests/lib/chat/pi/cue-user.test.ts](tests/lib/chat/pi/cue-user.test.ts)
- [tests/lib/chat/use-chat-sessions.test.ts](tests/lib/chat/use-chat-sessions.test.ts)
- [tests/playback/action-failure-recovery.test.ts](tests/playback/action-failure-recovery.test.ts)
- [tests/playback/action-navigation.test.ts](tests/playback/action-navigation.test.ts)

</details>



## Purpose & Scope

The Playback Engine & Actions system is the unified execution layer responsible for running all agent-driven interactions within OpenMAIC classrooms. It manages the sequential playback of scripted lesson content — including TTS narration, slide visual effects (spotlight, laser), whiteboard operations, scene progression, and live multi-agent discussion transitions.

It also supports a choreography and timeline specification that enables synchronized playback and smooth video export.

**Key responsibilities:**
- **Action execution:** Runs actions such as speech synthesis, spotlight and laser pointer effects, whiteboard drawing, video playback, and widget commands via `ActionEngine` `[lib/action/engine.ts:180-196]()`.
- **Playback state management:** Implements a state machine (`PlaybackEngine`) that controls playing, paused, live interaction, and resuming sessions `[lib/playback/engine.ts:7-24]()`.
- **Media integration:** Handles audio playback management (`AudioPlayer`), browser-native TTS fallback with language detection (`detectSpeechLang`), and progressive media serving with HTTP range requests `[lib/audio/browser-tts-preview.ts:33-43]()`, `[app/api/classroom-media/[classroomId]/[...path]/route.ts:100-126]()`.
- **Stream pacing & buffering:** Mediates between data sources (SSE streams and engine steps) and React state via `StreamBuffer` to pace character-by-character text reveals and synchronize action triggers `[lib/buffer/stream-buffer.ts:5-16]()`.

Sources: `[lib/playback/engine.ts:1-24]`, `[lib/action/engine.ts:1-196]`, `[lib/buffer/stream-buffer.ts:5-16]`, `[lib/audio/browser-tts-preview.ts:33-43]`, `[app/api/classroom-media/[classroomId]/[...path]/route.ts:100-126]()`

---

## System Architecture & Code Mapping

OpenMAIC's playback architecture maps abstract classroom intent directly onto concrete TypeScript classes and React hooks:

- **`PlaybackEngine`** (`lib/playback/engine.ts`): Manages scenes, action indexes, generation counters, and transition modes (`idle`, `playing`, `paused`, `live`).
- **`ActionEngine`** (`lib/action/engine.ts`): Dispatches individual actions (TTS, spotlight, laser, whiteboard operations) synchronously or fire-and-forget.
- **`StreamBuffer`** (`lib/buffer/stream-buffer.ts`): Implements a fixed-rate tick loop for character-by-character pacing of text items and action execution queueing.
- **`AudioPlayer`**: Manages HTML audio element lifecycles for pre-generated narration bytes.

**Architecture Bridge Diagram (Natural Language to Code Entity Space):**

```mermaid
graph TB
    subgraph "UI_Layer_Namespace"
        StageComponent["Stage<br/>components/stage.tsx"]
        RoundtableComponent["Roundtable<br/>components/roundtable/index.tsx"]
        ChatAreaComponent["ChatArea<br/>components/chat/chat-area.tsx"]
    end

    subgraph "Orchestration_Code_Space"
        EngineClass["PlaybackEngine<br/>lib/playback/engine.ts"]
        ActionEngineClass["ActionEngine<br/>lib/action/engine.ts"]
        StreamBufferClass["StreamBuffer<br/>lib/buffer/stream-buffer.ts"]
    end

    subgraph "Store_And_Media_Code_Space"
        CanvasStoreModule["useCanvasStore<br/>lib/store/canvas.ts"]
        AudioPlayerClass["AudioPlayer<br/>lib/utils/audio-player.ts"]
        MediaRouteModule["ClassroomMediaAPI<br/>app/api/classroom-media/[classroomId]/[...path]/route.ts"]
    end

    StageComponent -->|"instantiates/controls"| EngineClass
    EngineClass -->|"delegates actions"| ActionEngineClass
    ChatAreaComponent -->|"feeds items"| StreamBufferClass
    StreamBufferClass -->|"invokes onActionReady"| ActionEngineClass
    ActionEngineClass -->|"plays audio"| AudioPlayerClass
    ActionEngineClass -->|"mutates visual state"| CanvasStoreModule
    MediaRouteModule -->|"serves progressive streams"| AudioPlayerClass
```

Sources: `[components/stage.tsx:52-61]`, `[lib/playback/engine.ts:58-107]`, `[lib/action/engine.ts:180-196]`, `[lib/buffer/stream-buffer.ts:170-204]()`

---

## Playback State Machine

The `PlaybackEngine` maintains a finite-state machine that governs the lecture lifecycle and user interaction flow. The modes are managed via `PlaybackEngine.getMode()` and `PlaybackEngine.start()` `[lib/playback/engine.ts:112-161]()`.

| Mode    | Description                                                                          | Key Transitions                                         |
|:--------|:-------------------------------------------------------------------------------------|--------------------------------------------------------|
| `idle`  | Engine is ready but no playback is active.                                          | `start()` / `continuePlayback()` → `playing`         |
| `playing` | Actively processing playback actions sequentially.                              | `pause()` → `paused`                                   |
| `paused` | Playback is suspended; timers and audio are paused.                               | `resume()` → `playing`                                 |
| `live`  | Interactive discussion phase; awaiting agent or user input.                       | `handleEndDiscussion()` → `idle`                       |

**Code-Level State Transition Diagram:**

```mermaid
stateDiagram-v2
    [*] --> idle : "constructor()"
    idle --> playing : "start() / continuePlayback()"
    playing --> paused : "pause()"
    paused --> playing : "resume()"
    playing --> live : "confirmDiscussion() / handleUserInterrupt()"
    live --> paused : "pause()"
    live --> idle : "handleEndDiscussion()"
```

Sources: `[lib/playback/engine.ts:7-24]`, `[lib/playback/engine.ts:112-172]()`

---

## ActionEngine Execution Logic

The `ActionEngine` (`lib/action/engine.ts`) provides a centralized execution layer for all agent actions, abstracting across fire-and-forget and synchronous modes.

### Execution Modes

- **Fire-and-Forget:** Instant dispatch of non-blocking actions such as spotlight or laser point (`executeSpotlight`, `executeLaser`) `[lib/action/engine.ts:7-10]()`.
- **Synchronous:** Awaitable actions involving asynchronous media playback or whiteboard manipulation (`executeSpeech`, `executeWbOpen`, `executeWbDrawText`, etc.) `[lib/action/engine.ts:7-10]()`.

### Supported Actions and Handling

| Action Type                | Implementation Method       | Mode            | Description / Side Effect                           |
|----------------------------|-----------------------------|-----------------|---------------------------------------------------|
| `speech`                   | `executeSpeech()`            | Synchronous     | Plays TTS or audio clip via `AudioPlayer`. Falls back to browser-native TTS preview if no audio is available `[lib/action/engine.ts:7-10]()`. |
| `spotlight`                | `executeSpotlight()`         | Fire-and-Forget | Sets the spotlight target element in `useCanvasStore` `[lib/action/engine.ts:7-10]()`. |
| `laser`                    | `executeLaser()`             | Fire-and-Forget | Sets the laser pointer element in `useCanvasStore` `[lib/action/engine.ts:7-10]()`. |
| `wb_open`, `wb_close`      | `executeWbOpen()`, `executeWbClose()` | Synchronous | Controls whiteboard open/close visibility state `[lib/action/engine.ts:47-51]()`. |
| `wb_draw_*` actions        | `executeWbDraw...()`         | Synchronous     | Adds text, shapes, latex, charts, code, and table elements to the whiteboard history store `[lib/action/engine.ts:25-32]()`. |
| `play_video`               | `executePlayVideo()`         | Synchronous     | Controls video playback via `playingVideoElementId` in the canvas store `[lib/action/engine.ts:133-156]()`. |

Sources: `[lib/action/engine.ts:7-10]`, `[lib/action/engine.ts:25-51]`, `[lib/action/engine.ts:133-156]()`

---

## Audio & Media Resolution

### Audio Playback & Browser TTS Fallback

When pre-generated audio byte streams are unavailable, the system uses browser-native text-to-speech synthesis via `playBrowserTTSPreview` (`lib/audio/browser-tts-preview.ts`). Language and region detection are performed dynamically:

```typescript
export function detectSpeechLang(text: string, fallbackLang = 'en-US'): string {
  // Analyzes CJK ratios and Vietnamese decider diacritics
}
```
`[lib/audio/browser-tts-preview.ts:33-43]`

### Progressive Media Serving

Media assets (videos and audio clips) are served through the Next.js API route handler located at `app/api/classroom-media/[classroomId]/[...path]/route.ts`. This endpoint enforces directory traversal protection, tombstone revokes, and HTTP Range header parsing to allow progressive seeking and streaming:

```typescript
const range = parseRangeHeader(req.headers.get('range'), stat.size);
```
`[app/api/classroom-media/[classroomId]/[...path]/route.ts:100-103]`

Sources: `[lib/audio/browser-tts-preview.ts:33-43]`, `[app/api/classroom-media/[classroomId]/[...path]/route.ts:1-154]()`

---

## StreamBuffer Pacing & Choreography

The `StreamBuffer` (`lib/buffer/stream-buffer.ts`) bridges data streams (from LLM SSE output or engine step sequences) to UI presentation components. It runs a fixed-rate tick loop that reveals text character-by-character and fires `onActionReady` when the cursor reaches actions.

**StreamBuffer Architecture and Flow:**

```mermaid
graph LR
    subgraph "Data_Sources"
        SSE["Server-Sent Events<br/>components/chat/use-chat-sessions.ts"]
        Engine["PlaybackEngine<br/>lib/playback/engine.ts"]
    end

    subgraph "Pacing_Engine"
        Buffer["StreamBuffer<br/>lib/buffer/stream-buffer.ts"]
    end

    subgraph "Consumers"
        Bubble["Roundtable Speech Bubble<br/>components/roundtable/index.tsx"]
        Actions["ActionEngine<br/>lib/action/engine.ts"]
    end

    SSE -->|"pushes items"| Buffer
    Engine -->|"pushes items"| Buffer
    Buffer -->|"onLiveSpeech / onSpeechProgress"| Bubble
    Buffer -->|"onActionReady"| Actions
```

Sources: `[lib/buffer/stream-buffer.ts:5-16]`, `[lib/buffer/stream-buffer.ts:97-124]()`

---

# Page: Storage Architecture

# Storage Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/pr-reminders.mjs](.github/scripts/pr-reminders.mjs)
- [.github/scripts/pr-reminders.test.mjs](.github/scripts/pr-reminders.test.mjs)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/pr-reminders.yml](.github/workflows/pr-reminders.yml)
- [.github/workflows/storage-pg-contract.yml](.github/workflows/storage-pg-contract.yml)
- [components/classroom/ClassroomSurface.tsx](components/classroom/ClassroomSurface.tsx)
- [lib/classroom/use-edit-mode-freshness.ts](lib/classroom/use-edit-mode-freshness.ts)
- [lib/document-store/config.ts](lib/document-store/config.ts)
- [lib/document-store/migration.ts](lib/document-store/migration.ts)
- [lib/document-store/store.ts](lib/document-store/store.ts)
- [lib/persistence/plain-json.ts](lib/persistence/plain-json.ts)
- [lib/store/known-scenes.ts](lib/store/known-scenes.ts)
- [lib/utils/stage-storage.ts](lib/utils/stage-storage.ts)
- [packages/@openmaic/dsl/src/action.ts](packages/@openmaic/dsl/src/action.ts)
- [packages/@openmaic/dsl/src/slides.ts](packages/@openmaic/dsl/src/slides.ts)
- [packages/@openmaic/storage/docs/reference-server.md](packages/@openmaic/storage/docs/reference-server.md)
- [packages/@openmaic/storage/package.json](packages/@openmaic/storage/package.json)
- [packages/@openmaic/storage/src/asset/byte-store.ts](packages/@openmaic/storage/src/asset/byte-store.ts)
- [packages/@openmaic/storage/src/asset/collector.ts](packages/@openmaic/storage/src/asset/collector.ts)
- [packages/@openmaic/storage/src/asset/pg.ts](packages/@openmaic/storage/src/asset/pg.ts)
- [packages/@openmaic/storage/src/index.ts](packages/@openmaic/storage/src/index.ts)
- [packages/@openmaic/storage/test/pg-asset-store.pg.test.ts](packages/@openmaic/storage/test/pg-asset-store.pg.test.ts)
- [packages/@openmaic/storage/test/pg-asset-store.test.ts](packages/@openmaic/storage/test/pg-asset-store.test.ts)
- [packages/@openmaic/storage/test/pg-schema-contract.test.ts](packages/@openmaic/storage/test/pg-schema-contract.test.ts)
- [playwright.config.ts](playwright.config.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [scripts/assert-pg-contract-suites.mjs](scripts/assert-pg-contract-suites.mjs)
- [scripts/ci-run-parallel.sh](scripts/ci-run-parallel.sh)
- [tests/classroom/edit-mode-freshness.test.ts](tests/classroom/edit-mode-freshness.test.ts)
- [tests/document-store/document-storage-config.test.ts](tests/document-store/document-storage-config.test.ts)
- [tests/document-store/migration.test.ts](tests/document-store/migration.test.ts)
- [tests/lib/persistence/plain-json.test.ts](tests/lib/persistence/plain-json.test.ts)
- [tests/persistence/asset-byte-store.test.ts](tests/persistence/asset-byte-store.test.ts)
- [tests/workflows/app-pg-contract.test.ts](tests/workflows/app-pg-contract.test.ts)

</details>



## Purpose and Scope

This document details OpenMAIC's storage architecture, encompassing file-based classroom/job storage, IndexedDB caching using the `@openmaic/storage` package, atomic write strategies including stale job detection, and the server-backed PostgreSQL persistence mode implemented via `/api/persistence` HTTP routes.

---

## Storage Layers & Component Mapping

OpenMAIC employs a multi-layered storage design that distinguishes between localized client operations — leveraging IndexedDB and `localStorage` — and durable server-side storage utilizing PostgreSQL and object backends.

This architecture ensures data is managed efficiently and safely across editing, runtime interaction, and media storage, with clear abstraction boundaries between in-browser caches and authoritative server persistence.

### Code Entity Association Diagram

```mermaid
graph TB
    subgraph "Host Application Storage Facades"
        DS["lib/document-store/store.ts<br/>getDocumentStore()"]
        RS["lib/runtime/store.ts<br/>getRuntimeStore()"]
        AS["lib/media/asset-pool-config.ts<br/>resolveConfiguredAssetPoolStore()"]
    end

    subgraph "Client Storage Package (@openmaic/storage)"
        BDS["BrowserDocumentStore<br/>'maic-documents'"]
        BRS["BrowserRuntimeStore<br/>'maic-runtime'"]
        BAS["BrowserAssetStore<br/>IndexedDB blobs + registry"]
        BKV["BrowserKVStore<br/>localStorage"]
    end

    subgraph "Server Persistence Route & Providers"
        ROUTE["app/api/persistence/[...path]/route.ts<br/>handlePersistenceRequest()"]
        PGDOC["PgDocumentStore<br/>@openmaic/storage/document/pg"]
        PGRUN["PgRuntimeStore<br/>@openmaic/storage/runtime/pg"]
        PGAST["PgAssetStore / PgAssetByteStore<br/>@openmaic/storage/asset/pg"]
    end

    DS -->|"Browser Mode"| BDS
    DS -->|"Server Mode"| ROUTE
    RS -->|"Browser Mode"| BRS
    RS -->|"Server Mode"| ROUTE
    AS -->|"Browser Mode"| BAS
    AS -->|"Server Mode"| ROUTE

    ROUTE --> PGDOC
    ROUTE --> PGRUN
    ROUTE --> PGAST

    subgraph "Legacy Client Cache Layer"
        DEX["lib/utils/database.ts<br/>Dexie DB 'MAIC-Database'"]
    end

    DS -.->|"Migration Mirror"| DEX
```

The key points include:

- The host app uses facades in `lib/document-store/store.ts` and `lib/runtime/store.ts` to select local or server-backed stores based on configuration.
- The client storage package `@openmaic/storage` provides IndexedDB-backed browser stores (document, runtime, asset) and a `localStorage`-based KV store.
- Server-side persistence is coordinated through an HTTP proxy API (`/api/persistence`), which dispatches requests to PostgreSQL-backed stores.
- Legacy IndexedDB caching coexists in `lib/utils/database.ts` using Dexie for audio, images, and auxiliary data [packages/@openmaic/storage/package.json:2-94](), [lib/utils/database.ts:40-210](), [app/api/persistence/[...path]/route.ts:1-146]().

**Sources:**
[packages/@openmaic/storage/package.json:2-94](), [lib/runtime/store.ts:24-44](), [app/api/persistence/[...path]/route.ts:30-108](), [lib/utils/database.ts:49-210]()

---

## The `@openmaic/storage` Package

The `@openmaic/storage` package provides a pluggable, layered persistence abstraction over documents, runtime data, assets, and agent session data. It depends strictly on the core DSL package `@openmaic/dsl` and defines contracts and implementations for browser and server modes.

### DocumentStore

- Persists the classroom schema, normalized into stage and scene tables.
- Supports partial scene updates instead of full document rewrites.
- Validates documents and stages on writes using `validateStage` and `validateScene`.
- Supports JSON Schema migration leveraging the `@openmaic/dsl` migrate pipeline.
- Provides IndexedDB-backed browser storage (`BrowserDocumentStore`) and PostgreSQL-backed storage (`PgDocumentStore`) backends.
- The `PgDocumentStore` uses `document_stages`, `document_scenes`, `document_outlines`, `document_folders`, and revision tables (`document_stage_revision`, `document_scene_revision`) to store and track changes to documents and scenes [packages/@openmaic/storage/test/pg-schema-contract.test.ts:45-145](). Triggers are used to update revision numbers on inserts, updates, and deletes [packages/@openmaic/storage/test/pg-schema-contract.test.ts:147-164]().

### RuntimeStore

- Manages interactive user session state such as chat history, quiz attempts, and event logs.
- Stores data append-only with incremental sequence numbers for ordered event replay.
- Supports input and output validation via `RuntimePayloadValidator`.
- Implements browser IndexedDB store (`BrowserRuntimeStore`) and PostgreSQL backend (`PgRuntimeStore`).

### AssetStore

- Implements a content-addressed asset registry for images, audio, and other binary content with SHA-256-like IDs prefixed `ast_`.
- Supports deduplication and reference counting for asset lifecycle management.
- Provides browser IndexedDB binary storage and server PostgreSQL or optionally S3-based backend (`PgAssetStore`, `PgAssetByteStore`).
- The `PgAssetStore` manages asset metadata and references in PostgreSQL, while `PgAssetByteStore` handles the actual byte storage within PostgreSQL [packages/@openmaic/storage/src/asset/pg.ts:1-37]().
- It supports staging bytes for object storage backends, where a short transaction claims a blob row, bytes are uploaded, and then a second transaction claims the row again to insert the entry [packages/@openmaic/storage/src/asset/pg.ts:20-33](). This prevents holding long-running transactions for large file uploads.
- Asset collection and reclamation are handled by `AssetCollector`, which identifies and removes unreferenced assets after a grace period [packages/@openmaic/storage/src/asset/collector.ts:1-153]().

These abstractions enable consistent data access patterns regardless of runtime mode — client-only or server-backed.

**Sources:**
[packages/@openmaic/storage/package.json:2-94](), [packages/@openmaic/storage/src/index.ts:4-124](), [packages/@openmaic/storage/test/pg-schema-contract.test.ts:45-164](), [packages/@openmaic/storage/src/asset/pg.ts:1-37](), [packages/@openmaic/storage/src/asset/collector.ts:1-153]()

---

## Client-Side IndexedDB Caching & Legacy Storage

By default, OpenMAIC uses IndexedDB storage to cache classrooms, runtime data, and media on the client side:

- **`maic-documents` / BrowserDocumentStore:** Stores stages, scenes, outlines, and metadata, supporting multi-course management. Based on normalized relational tables to avoid large full-document rewrites.
- **`maic-runtime` / BrowserRuntimeStore:** Stores learner-partitioned append-only runtime events for chats, quizzes, and PBL. Removal of stale runtime data is managed by `beginStageRuntimeDeletionSafely` with timeout protections.
- **Legacy `MAIC-Database` Dexie DB:** Temporarily stores audio blobs (TTS), image files from PDFs, and other session media. This DB is also used to persist auxiliary records like playback cursors and folder metadata.
- **Image Storage Module:** Manages storing PDF-derived images as ArrayBuffers in Dexie, with cleanup policy by session or age, and conversion utilities to/from base64 data URLs.

This layered local cache enables offline access, responsive interactions, and incremental updates while preserving legacy storage compatibility.

**Sources:**
[lib/utils/database.ts:49-210](), [lib/runtime/store.ts:24-100](), [lib/utils/image-storage.ts:1-217]()

---

## Atomic Writes & Stale Job Detection

To ensure data consistency during concurrent editing, OpenMAIC employs:

- **Atomic save coordination** in `lib/utils/stage-storage.ts` coordinating document, scene, chat, and outline writes.
- **Staleness detection** via a global deletion epoch or generation epoch checked against a `capturedEpoch` provided by the caller on save. If the epoch has advanced (stage deleted or data replaced), the save is aborted with a `StaleDroppedSave` indication.
- **Deletion cascading**: `beginStageDeletionCascade` marks a stage as deleted and performs thorough cleanup of runtime, document, and media references in a coordinated manner.
- **Write lock semantics** implemented with shared and exclusive locks to prevent race conditions.

### Atomic Save Flow

```mermaid
sequenceDiagram
    participant UI as "useStageStore"
    participant Storage as "lib/utils/stage-storage.ts"
    participant DocStore as "DocumentStore"
    participant RunStore as "RuntimeStore"

    UI->>Storage: saveStageData(stageId, data, capturedEpoch)
    Storage->>Storage: isStageWriteStale(stageId, capturedEpoch)
    alt Epoch Advanced (Stale)
        Storage-->>UI: return StaleDroppedSave
    else Epoch Valid
        Storage->>DocStore: mutateDocument(stageId, mutationFn)
        DocStore->>DocStore: acquire transaction lock
        Storage->>Storage: recheck stale inside lock
        Storage->>DocStore: saveDocument snapshot
        Storage->>RunStore: saveChatSessions(stageId, data.chats)
        DocStore-->>Storage: success
        Storage-->>UI: return success
    end
```

- Each save attempt must include a consistent `capturedEpoch` indicating the current generation or deletion version.
- If writes arrive after the stage has been marked deleted or replaced, they are dropped harmlessly to prevent resurrecting deleted data.
- This design prevents race conditions and dirty writes during concurrent client operations or cleanup.

**Sources:**
[lib/utils/stage-storage.ts:50-130](), [lib/utils/stage-storage.ts:150-230]()

---

## Server-Backed PostgreSQL Persistence Mode

OpenMAIC supports a production-grade persistence mode that backs all storage operations by PostgreSQL and object storage, accessed via declarative HTTP routes:

### Configuration & Route Handler

- Enabling the mode requires setting `NEXT_PUBLIC_PERSISTENCE=1` and configuring `DATABASE_URL` in `.env` [lib/persistence/bootstrap.ts:12-28]().
- Requests to `/api/persistence/[...path]` are handled by `handlePersistenceRequest` in `app/api/persistence/[...path]/route.ts`.
- This handler proxies runtime, document, and asset store operations to PostgreSQL-backed implementations:
  - `PgRuntimeStore` for interactive session data,
  - `PgDocumentStore` for classroom documents,
  - `PgAssetStore` for assets and binary blobs.
- The `storage-pg-contract.yml` GitHub Actions workflow ensures that all app-domain PostgreSQL contract tests are run against a PostgreSQL 16 instance, validating the schema and behavior of the server-backed stores [tests/workflows/app-pg-contract.test.ts:11-41](), [.github/workflows/storage-pg-contract.yml:21-123]().

### Authentication

- Uses a development-only token auth for `/runtime/*` routes with the header `Authorization: Bearer <PERSISTENCE_DEV_TOKEN>`.
- Documents and assets route requests are capability-by-ID and do not require strict per-user auth by default.
- Asset operations support read-only access; mutation operations are denied through this route.
- `x-learner-key` headers identify per-learner runtime partitions for interactive session state.

### Asset Byte Egress

- Supports `ASSET_BYTE_EGRESS=redirect` functionality wherein asset GET requests respond with HTTP 302 redirects to temporary signed URLs (e.g., S3 URLs), improving CDN support.
- Otherwise falls back to direct byte-for-byte asset serving.
- URL signing and grace periods are enforced to avoid serving stale assets.

### Lifecycle and Background Tasks

- Asset reclamation runs periodically via a collector scheduled in the background (`startAssetCollectorSchedule`).
- On process shutdown signals (`SIGTERM`, `SIGINT`), the persistence layer drains running agent runners, material extractors, etc., and gracefully closes the PG connection pool.
- Startup logs warn about development authenticator usage in production environments.

### Diagram: Server-Backed Persistence Flow

```mermaid
graph LR
    Client["Client (Browser / API)"]
    API["/api/persistence/[...path]/route.ts<br/>handlePersistenceRequest()"]
    Auth["lib/persistence/server-auth.ts<br/>authenticatePersistenceRequest()"]
    PGConn["PostgreSQL Connection Pool"]
    PgDoc["@openmaic/storage/document/pg<br/>PgDocumentStore"]
    PgRun["@openmaic/storage/runtime/pg<br/>PgRuntimeStore"]
    PgAst["@openmaic/storage/asset/pg<br/>PgAssetStore / PgAssetByteStore"]
    ObjStore["Object Store (S3 or Local)"]

    Client -->|HTTP Requests| API
    API --> Auth
    API --> PGConn
    PGConn --> PgDoc
    PGConn --> PgRun
    PGConn --> PgAst
    PgAst --> ObjStore
```

---

## Summary

OpenMAIC’s storage architecture elegantly balances the live interactive classroom state cached in the browser for responsiveness and offline-tolerance, with a robust server persistence mode for long-term durability and multi-user consistency. Atomic save operations, staleness detection, and cascade deletions protect integrity, while the layered design cleanly separates document, runtime, and asset concerns.

---

## References

- `@openmaic/storage` package — persistence interfaces and both browser and PostgreSQL implementations.
- `lib/utils/stage-storage.ts` — atomic save coordination and stale detection.
- `lib/utils/database.ts` — IndexedDB Dexie schema for audio/image cached data.
- `app/api/persistence/[...path]/route.ts` — HTTP persistence route proxy to server stores.
- `lib/persistence/server-auth.ts` — development-only authentication mechanism for persistence API.
- `lib/utils/image-storage.ts` — IndexedDB image binary cache utilities.

---

# Sources

- [packages/@openmaic/storage/package.json:2-94]()
- [lib/runtime/store.ts:24-44]()
- [app/api/persistence/[...path]/route.ts:1-146]()
- [lib/utils/database.ts:49-210]()
- [lib/utils/stage-storage.ts:1-195]()
- [lib/persistence/server-auth.ts:1-113]()
- [lib/utils/image-storage.ts:1-217]()
- [packages/@openmaic/storage/src/index.ts:4-124]()
- [packages/@openmaic/storage/test/pg-schema-contract.test.ts:45-164]()
- [packages/@openmaic/storage/src/asset/pg.ts:1-37]()
- [packages/@openmaic/storage/src/asset/collector.ts:1-153]()
- [tests/workflows/app-pg-contract.test.ts:11-41]()
- [.github/workflows/storage-pg-contract.yml:21-123]()

---

# Page: Job Management System

# Job Management System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/classroom/[id]/page.tsx](app/classroom/[id]/page.tsx)
- [app/generation-preview/page.tsx](app/generation-preview/page.tsx)
- [app/generation-preview/types.ts](app/generation-preview/types.ts)
- [app/page.tsx](app/page.tsx)
- [components/agent/agent-bar.tsx](components/agent/agent-bar.tsx)
- [components/generation/generation-toolbar.tsx](components/generation/generation-toolbar.tsx)
- [lib/audio/discussion-audio.ts](lib/audio/discussion-audio.ts)
- [lib/audio/voice-resolver.ts](lib/audio/voice-resolver.ts)
- [lib/hooks/use-discussion-tts.ts](lib/hooks/use-discussion-tts.ts)
- [lib/orchestration/registry/store.ts](lib/orchestration/registry/store.ts)
- [lib/orchestration/registry/types.ts](lib/orchestration/registry/types.ts)
- [lib/server/agent-runtime/course-edit/tools.ts](lib/server/agent-runtime/course-edit/tools.ts)
- [lib/server/agent-runtime/generation-tools.ts](lib/server/agent-runtime/generation-tools.ts)
- [lib/server/agent-runtime/scene-tts.ts](lib/server/agent-runtime/scene-tts.ts)
- [lib/server/generation/run/failure-code.ts](lib/server/generation/run/failure-code.ts)
- [lib/server/generation/run/retry.ts](lib/server/generation/run/retry.ts)
- [lib/utils/concurrency.ts](lib/utils/concurrency.ts)
- [tests/agent-runtime/generation-tools.test.ts](tests/agent-runtime/generation-tools.test.ts)
- [tests/agent-runtime/scene-tts-concurrency.test.ts](tests/agent-runtime/scene-tts-concurrency.test.ts)
- [tests/agent-runtime/scene-tts.test.ts](tests/agent-runtime/scene-tts.test.ts)
- [tests/audio/tts-rate-limit.test.ts](tests/audio/tts-rate-limit.test.ts)
- [tests/hooks/use-discussion-tts.test.ts](tests/hooks/use-discussion-tts.test.ts)

</details>



The Job Management System in OpenMAIC manages asynchronous classroom generation tasks, ensuring efficient background execution, state persistence, and client-visible progress tracking. Its primary purpose is to handle the long-running classroom generation pipeline without blocking HTTP request/response cycles.

When a user submits a classroom generation request via the `POST /api/generate-classroom` endpoint, the system immediately creates a job record in the `queued` state, persists it, and returns a job ID and polling URL to the client. The actual classroom creation occurs asynchronously in a background runner (`runClassroomGenerationJob`). Clients can poll the job status using `GET /api/generate-classroom/[jobId]` to track progress and detect completion or failure [lib/server/classroom-job-runner.ts:13-50](), [app/api/generate-classroom/[jobId]/route.ts:14-54]().

Sources: `[lib/server/classroom-job-runner.ts:13-50]()`, `[app/api/generate-classroom/[jobId]/route.ts:14-54]()`

---

## Job Lifecycle and State Machine

A classroom generation job undergoes four discrete states following submission:

| State      | Description                                                                                     | Location(s)                                |
|---------|-------------------------------------------------------------------------------------------------|--------------------------------------------|
| `queued`    | Job record created and persisted, ready to run but not yet started.                            | `[lib/server/classroom-job-store.ts:107-122]()` |
| `running`   | Background runner actively processing the generation pipeline.                                  | `[lib/server/classroom-job-store.ts:169-179]()` |
| `succeeded` | Generation completed successfully, classroom persisted.                                        | `[lib/server/classroom-job-store.ts:199-215]()` |
| `failed`    | Job failed due to error or timeout, marked as failed with error message.                       | `[lib/server/classroom-job-store.ts:218-228]()` |

The job state is persisted as JSON files under the `data/classroom-jobs` directory to survive server restarts [lib/server/classroom-storage.ts:18]().

### State Transitions Sequence Diagram

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant API as "POST /api/generate-classroom"
    participant JobStore as "classroom-job-store.ts"
    participant Runner as "classroom-job-runner.ts"
    participant Gen as "classroom-generation.ts"

    Client->>API: "POST classroom generation request"
    API->>JobStore: "createClassroomGenerationJob(jobId, input)"
    JobStore-->>API: "Job with status queued"
    API-->>Client: "202 Accepted with jobId + poll URL"
    Note right of API, Runner: "Background job starts asynchronously"
    API->>Runner: "runClassroomGenerationJob(jobId, input, baseUrl)"
    Runner->>JobStore: "markClassroomGenerationJobRunning(jobId)"
    Runner->>Gen: "generateClassroom(input, onProgress)"
    loop Scene generation steps
        Gen->>JobStore: "updateClassroomGenerationJobProgress(jobId, progress)"
    end
    Gen-->>Runner: "GenerateClassroomResult"
    Runner->>JobStore: "markClassroomGenerationJobSucceeded(jobId, result)"
```

Sources: `[lib/server/classroom-job-runner.ts:13-50]`, `[lib/server/classroom-job-store.ts:100-180]`, `[lib/server/classroom-storage.ts:18]`

---

## Data Flow and Storage

### Job Persistence
- Job metadata and progress are saved as individual JSON files named `[jobId].json` inside `data/classroom-jobs`.
- The files are written atomically via temporary files and renames using `writeJsonFileAtomic` to avoid file corruption [lib/server/classroom-storage.ts:52](), [lib/server/classroom-job-store.ts:119-132]().
- Jobs track core attributes including `status`, `step`, `progress`, `message`, `inputSummary`, `scenesGenerated`, `totalScenes`, `result`, and `error`.

### Concurrency Control with Per-Job Locks
- To prevent concurrent modifications to the same job file, per-job locks serialize all read-modify-write cycles.
- `withJobLock(jobId, fn)` wraps asynchronous code ensuring safe serialization via a `Map<string, Promise<void>>` used as an execution queue [lib/server/classroom-job-store.ts:60-75]().
  
### Stale Job Detection
- Jobs stuck in the `running` state without progress updates for more than 30 minutes are evaluated as stale.
- Such stale jobs are automatically marked as `failed` with an appropriate error message indicating possible process interruptions or container restarts [lib/server/classroom-job-store.ts:78-95]().

Sources: `[lib/server/classroom-storage.ts:68-76]`, `[lib/server/classroom-job-store.ts:60-132]`

---

## Polling Mechanism and Failure Handling

Clients use the `GET /api/generate-classroom/[jobId]` endpoint to poll job status with the following operational parameters:

- Returns current job status (`queued`, `running`, `succeeded`, `failed`), execution step, progress percentage, user-facing message, and payload results when complete [app/api/generate-classroom/[jobId]/route.ts:14-54]().
- Recommends a standard polling interval of 5000 milliseconds for clients to balance network efficiency and responsiveness.
- Enforces strict validation of `jobId` parameters to protect against path traversal or malformed identifiers by permitting only alphanumeric, underscore, and hyphen characters [lib/server/classroom-job-store.ts:96-100]().
- Failure categorization translates low-level provider exceptions (such as `PROVIDER_QUOTA_EXHAUSTED` or `RATE_LIMITED`) into structured failure codes handled by `runFailureCode` [lib/server/generation/run/failure-code.ts]() and tested via rate-limit harnesses [tests/audio/tts-rate-limit.test.ts]() [lib/server/generation/run/failure-code.ts:1](), [tests/audio/tts-rate-limit.test.ts:1]().

Sources: `[app/api/generate-classroom/[jobId]/route.ts:14-54]`, `[lib/server/classroom-job-store.ts:96-100]`, `[lib/server/generation/run/failure-code.ts:1]`, `[tests/audio/tts-rate-limit.test.ts:1]`

---

## Core Classes and Functions

| Name                              | Description                                                                                         | Location                         |
| -------------------------------- | ------------------------------------------------------------------------------------------------- | --------------------------------|
| `ClassroomGenerationJob`          | Interface describing job persistence schema, tracking status, progress, timing, and errors.      | `[lib/server/classroom-job-store.ts:17-43]()` |
| `createClassroomGenerationJob`    | Creates and persists a new job record in the `queued` state.                                      | `[lib/server/classroom-job-store.ts:102-122]()` |
| `readClassroomGenerationJob`      | Reads and validates job from disk, marks stale if necessary.                                      | `[lib/server/classroom-job-store.ts:123-137]()` |
| `updateClassroomGenerationJob`    | Reads, updates, and writes job status with locking.                                               | `[lib/server/classroom-job-store.ts:138-158]()` |
| `markClassroomGenerationJobRunning` | Marks job as `running` and sets start time.                                                      | `[lib/server/classroom-job-store.ts:160-179]()` |
| `updateClassroomGenerationJobProgress` | Updates job progress fields during pipeline execution.                                          | `[lib/server/classroom-job-store.ts:181-194]()` |
| `markClassroomGenerationJobSucceeded` | Marks job as `succeeded`, updates completion time, stores final result.                          | `[lib/server/classroom-job-store.ts:196-215]()` |
| `markClassroomGenerationJobFailed` | Marks job as `failed` with error detail.                                                         | `[lib/server/classroom-job-store.ts:217-228]()` |
| `withJobLock`                     | Serializes concurrent job file modifications via promises queue keyed by `jobId`.                 | `[lib/server/classroom-job-store.ts:60-75]()` |
| `runClassroomGenerationJob`       | Async job runner orchestrating classroom generation lifecycle, progress, and state updates.       | `[lib/server/classroom-job-runner.ts:13-50]()` |

Sources: `[lib/server/classroom-job-store.ts:17-228]`, `[lib/server/classroom-job-runner.ts:13-50]`

---

## Job Management Architecture (Code Entity Space)

```mermaid
graph TD
    subgraph API_Endpoints
        POST["POST /api/generate-classroom\n(lib/server/classroom-job-runner.ts)"]
        GET["GET /api/generate-classroom/[jobId]\n(app/api/generate-classroom/[jobId]/route.ts)"]
    end

    subgraph Job_Execution
        Runner["runClassroomGenerationJob\n(lib/server/classroom-job-runner.ts)"]
        ProgressUpdate["updateClassroomGenerationJobProgress\n(lib/server/classroom-job-store.ts)"]
        MarkRunning["markClassroomGenerationJobRunning\n(lib/server/classroom-job-store.ts)"]
        MarkSuccess["markClassroomGenerationJobSucceeded\n(lib/server/classroom-job-store.ts)"]
        MarkFailure["markClassroomGenerationJobFailed\n(lib/server/classroom-job-store.ts)"]
        Mutex["withJobLock\n(lib/server/classroom-job-store.ts)"]
    end

    subgraph Persistence_Layer
        JobFile["data/classroom-jobs/[jobId].json\n(file system)"]
        AtomicWrite["writeJsonFileAtomic\n(lib/server/classroom-storage.ts)"]
    end

    POST --> Runner
    Runner --> MarkRunning
    Runner --> ProgressUpdate
    ProgressUpdate --> Mutex
    MarkRunning --> Mutex
    MarkSuccess --> Mutex
    MarkFailure --> Mutex
    Mutex --> AtomicWrite --> JobFile
    GET --> JobFile
```

Sources: `[lib/server/classroom-job-runner.ts:13-50]`, `[lib/server/classroom-job-store.ts:60-228]`, `[lib/server/classroom-storage.ts:68-76]`

---

## Detailed Job Progress Tracking

The job store tracks pipeline steps using `ClassroomGenerationStep` enums representing explicit phases:

- `initializing`
- `researching`
- `generating_outlines`
- `generating_scenes`
- `generating_media`
- `generating_tts`
- `persisting`
- `completed`

The pipeline executor reports progress updates containing step names, percentage completion, descriptive status messages, and current output metrics for client telemetry [lib/server/classroom-generation.ts:72-80](), [lib/server/classroom-job-store.ts:182-194]().

Sources: `[lib/server/classroom-generation.ts:72-80]`, `[lib/server/classroom-job-store.ts:182-194]`

---

# Page: Security & Access Control

# Security & Access Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SECURITY.md](SECURITY.md)
- [app/api/health/route.ts](app/api/health/route.ts)
- [app/api/pbl/v3/packages/route.ts](app/api/pbl/v3/packages/route.ts)
- [app/api/proxy-media/route.ts](app/api/proxy-media/route.ts)
- [components/scene-renderers/interactive-renderer.tsx](components/scene-renderers/interactive-renderer.tsx)
- [e2e/tests/interactive-iframe-keepalive-619.spec.ts](e2e/tests/interactive-iframe-keepalive-619.spec.ts)
- [e2e/tests/playback-resume-cutover.spec.ts](e2e/tests/playback-resume-cutover.spec.ts)
- [e2e/tests/quiz-content-surface-657.spec.ts](e2e/tests/quiz-content-surface-657.spec.ts)
- [instrumentation.ts](instrumentation.ts)
- [lib/media/collect-stage-asset-refs.ts](lib/media/collect-stage-asset-refs.ts)
- [lib/pbl/v3/README.md](lib/pbl/v3/README.md)
- [lib/persistence/asset-collector-schedule.ts](lib/persistence/asset-collector-schedule.ts)
- [lib/server/access-code-warning.ts](lib/server/access-code-warning.ts)
- [lib/server/agent-runtime/fetch-url.ts](lib/server/agent-runtime/fetch-url.ts)
- [lib/server/pbl-v3/runtime.ts](lib/server/pbl-v3/runtime.ts)
- [lib/server/pinned-dispatcher.ts](lib/server/pinned-dispatcher.ts)
- [lib/server/sandbox/README.md](lib/server/sandbox/README.md)
- [lib/server/sandbox/service.ts](lib/server/sandbox/service.ts)
- [lib/server/ssrf-guard.ts](lib/server/ssrf-guard.ts)
- [lib/workbench/workspace-actions.ts](lib/workbench/workspace-actions.ts)
- [next.config.ts](next.config.ts)
- [tests/api/proxy-media.test.ts](tests/api/proxy-media.test.ts)
- [tests/media/assert-stage-asset-ownership.ts](tests/media/assert-stage-asset-ownership.ts)
- [tests/pbl/v3/application.test.ts](tests/pbl/v3/application.test.ts)
- [tests/pbl/v3/endpoint-gates.test.ts](tests/pbl/v3/endpoint-gates.test.ts)
- [tests/persistence/asset-collector-schedule.test.ts](tests/persistence/asset-collector-schedule.test.ts)
- [tests/playback/stage-delete.test.ts](tests/playback/stage-delete.test.ts)
- [tests/server/access-code-startup.test.ts](tests/server/access-code-startup.test.ts)
- [tests/server/database-requirement.test.ts](tests/server/database-requirement.test.ts)
- [tests/server/health-access-code.test.ts](tests/server/health-access-code.test.ts)
- [tests/server/identity/boot.test.ts](tests/server/identity/boot.test.ts)
- [tests/server/model-config/boot.test.ts](tests/server/model-config/boot.test.ts)
- [tests/server/proxy-media-rebinding.test.ts](tests/server/proxy-media-rebinding.test.ts)
- [tests/server/security-headers.test.ts](tests/server/security-headers.test.ts)
- [tests/server/ssrf-guard.test.ts](tests/server/ssrf-guard.test.ts)
- [tests/server/tts-route-missing-key.test.ts](tests/server/tts-route-missing-key.test.ts)
- [tests/store/interactive-iframe-pool.test.ts](tests/store/interactive-iframe-pool.test.ts)
- [tsconfig.build.json](tsconfig.build.json)

</details>



## Purpose and Scope

This page documents the security subsystems and access control mechanisms implemented in OpenMAIC. The platform handles user-supplied URLs, executes LLM and media provider calls, renders untrusted interactive HTML widgets, gates access to self-hosted deployments via shared secrets, enforces owner identity scoping across persistence layers, and manages sandbox execution boundaries. This section covers Server-Side Request Forgery (SSRF) guards, HTTP response hardening in `next.config.ts`, iframe isolation, access-code middleware, owner principal scoping, sandbox authorization, and the vulnerability disclosure policy.

---

## 1. SSRF Guards for Client-Supplied URLs

OpenMAIC permits users and clients to supply custom base URLs, API endpoints, and material links for LLMs, Text-to-Speech (TTS), image generation, Automatic Speech Recognition (ASR), and document parsing. To prevent Server-Side Request Forgery (SSRF) attacks targeting internal services, local addresses, or cloud metadata endpoints, all outbound server-side fetches undergo rigorous validation defined in `lib/server/ssrf-guard.ts`.

### Implementation Details

- **`validateUrlForSSRF` & Normalization**  
  Candidate URL strings are parsed to canonical WHATWG `URL` objects. Only `http:` and `https:` protocols are permitted. Credentials (username/password) and non-standard ports are rejected. Hostnames are checked against forbidden ranges such as `localhost`, `.local` TLDs, and cloud metadata hostnames like `metadata.google.internal` [lib/server/ssrf-guard.ts:11-161]().
- **`isCloudMetadataAddress` & IP Verification**  
  IP addresses (resolved via `dns.lookup` or parsed from literals) are examined to reject cloud instance metadata endpoints (e.g., `169.254.169.254`, `100.100.100.200`, `fd00:ec2::254`) unconditionally, even when local networking is enabled [lib/server/ssrf-guard.ts:16-170]().
- **Self-Hosting Escape Hatch**  
  Operators deploying OpenMAIC privately or behind intranet proxies can enable local network access by setting `ALLOW_LOCAL_NETWORKS=true` [lib/server/ssrf-guard.ts:50-52](). This bypasses private/CGNAT address blocking but **never allows cloud metadata endpoints** [lib/server/ssrf-guard.ts:29-30]().

### Data Flow Diagram: SSRF Validation Pipeline

```mermaid
graph TD
  ClientUrl["ClientSuppliedUrl"] --> Normalize["normalizeUrlForStrictFetch"]
  Normalize --> ProtocolCheck{"ProtocolValid?"}
  ProtocolCheck -- "No" --> Reject["Reject: UnsafeNetworkTargetError"]
  ProtocolCheck -- "Yes" --> LiteralCheck{"IsIpLiteral?"}
  LiteralCheck -- "Yes" --> SafeIp["assertSafeIp"]
  LiteralCheck -- "No" --> DnsLookup["dns.lookup with timeout"]
  DnsLookup --> SafeIp
  SafeIp --> MetadataCheck{"CloudMetadataOrPrivate?"}
  MetadataCheck -- "Yes" --> LocalOptIn{"ALLOW_LOCAL_NETWORKS=true?"}
  LocalOptIn -- "No" --> Reject
  LocalOptIn -- "Yes" --> MetaCheck2{"IsCloudMetadata?"}
  MetaCheck2 -- "Yes" --> Reject
  MetaCheck2 -- "No" --> Accept["Accept: SafeOutboundTarget"]
  MetadataCheck -- "No" --> Accept

  classDef default font-family:sans-serif;
```

*Figure 1: SSRF Validation Flow in `lib/server/ssrf-guard.ts`.*

Sources: `lib/server/ssrf-guard.ts`, `tests/server/ssrf-guard.test.ts`

---

## 2. Security Headers in `next.config.ts`

OpenMAIC configures HTTP security headers globally to mitigate frame-based attacks and control iframe embedding behavior.

### Implementation Details

- **Header Configuration**:  
  In `next.config.ts`, the `headers()` async function dynamically sets headers across routes [next.config.ts:58-92]().
- **X-Frame-Options**:  
  Sets `X-Frame-Options: SAMEORIGIN` by default to prevent clickjacking [next.config.ts:75](). When `ALLOWED_FRAME_ANCESTORS` is configured in the environment, `X-Frame-Options` is omitted to permit custom framing rules [next.config.ts:59-75]().
- **Content-Security-Policy (CSP)**:  
  Includes a `frame-ancestors` directive incorporating `'self'` and any extra allowed ancestors [next.config.ts:60-79]().

```typescript
async headers() {
  const extraAncestors = process.env.ALLOWED_FRAME_ANCESTORS?.trim();
  const frameAncestors = extraAncestors ? `'self' ${extraAncestors}` : "'self'";

  return [
    {
      source: '/(.*)',
      headers: [
        ...(!extraAncestors ? [{ key: 'X-Frame-Options', value: 'SAMEORIGIN' }] : []),
        {
          key: 'Content-Security-Policy',
          value: `frame-ancestors ${frameAncestors}`,
        },
      ],
    },
  ];
}
```

Sources: `next.config.ts`

---

## 3. Iframe Sandboxing for Interactive Widgets

Interactive and simulation scenes run untrusted widget code within sandboxed iframes to enforce strong isolation from the main application UI.

### Implementation Details

- **Component: `InteractiveIframeHost`**  
  Instantiated at the root level of the `Stage` layout outside scene switch subtrees, preventing iframe unmount/remount cycles and preserving runtime state [components/scene-renderers/InteractiveIframeHost.tsx:118-137]().
- **Message Validation**  
  Communication uses `window.postMessage` validated with a `__maicInteractive` boolean flag and strict payload size checks handled by message listener functions [components/scene-renderers/InteractiveIframeHost.tsx:27-116]().

```mermaid
graph TD
  Widget["InteractiveWidgetIframe"] -->|"postMessage (__maicInteractive)"| Host["InteractiveIframeHost"]
  Host --> Handler["handleInteractivePickerMessage"]
  Handler --> Validate{"ValidateModeAndFlags"}
  Validate -- "Invalid" --> Discard["DiscardMessage"]
  Validate -- "Valid" --> StoreUpdate["UpdateElementRefsStore / CanvasStore"]

  classDef default font-family:sans-serif;
```

*Figure 2: Iframe Message Handling Architecture in `components/scene-renderers/InteractiveIframeHost.tsx`.*

Sources: `components/scene-renderers/InteractiveIframeHost.tsx`

---

## 4. Access-Code Gate and Middleware

OpenMAIC supports an access-code gate for deployments requiring a shared secret key to authorize clients.

- **Middleware**: Intercepts requests and inspects cookies or headers against `ACCESS_CODE`. If unset, requests proceed (fail-open) [SECURITY.md:41]().
- **Verification Endpoints**: `POST /api/access-code/verify` and `GET /api/access-code/status` manage access validation for the frontend UI components (`AccessCodeGuard`, `AccessCodeModal`).

Sources: `middleware.ts`, `SECURITY.md`

---

## 5. Owner Identity Scoping & Persistence Security

Server persistence relies on owner principals resolved by `lib/server/identity/`. 

- **Anonymous Bearer Cookies**: By default, an unsigned 30-day anonymous cookie (`anonymous_id`) isolates browsers from each other without requiring user authentication [SECURITY.md:44]().
- **Store Isolation**: Every request to `/api/persistence` (documents, runtime sessions, and assets) is attributed to the resolved owner principal, preventing cross-tenant data access [SECURITY.md:44]().

Sources: `SECURITY.md`

---

## 6. Sandbox Authorization & Isolation

When the sandbox feature is enabled via `openmaic.yml`, admitted owners can execute code and manage workspaces [SECURITY.md:45]().

- **Service Scoping**: `SandboxService.forOwner` ensures all file operations, terminal commands, and PTY sessions are strictly bound to the authenticated owner principal [lib/server/sandbox/service.ts:66-75]().
- **Quotas and Lifetimes**: Resource consumption is governed by active limits (`maxActivePerOwner`, `maxActive`), session expiration grants, and idle inactivity timers (`OPENMAIC_PBL_IDLE_TIMEOUT_MS`) [lib/server/sandbox/service.ts:64]().

Sources: `lib/server/sandbox/service.ts`, `SECURITY.md`

---

## 7. Vulnerability Disclosure Policy

OpenMAIC maintains a structured vulnerability disclosure process outlined in `SECURITY.md`.

- **Private Reporting**: Reports must be submitted privately via GitHub Security Advisories rather than public issues [SECURITY.md:17-20]().
- **Triage**: Issues are assessed using CVSS v4.0 against default deployment configurations [SECURITY.md:50]().

Sources: `SECURITY.md`

---

## Summary Diagram: Security Subsystems & Code Entities

```mermaid
graph TD
  subgraph SSRF_Subsystem ["SSRF Guard Subsystem"]
    A1["normalizeUrlForStrictFetch (lib/server/ssrf-guard.ts)"]
    A2["assertSafeIp (lib/server/ssrf-guard.ts)"]
    A3["allowLocalNetworksEnabled (lib/server/ssrf-guard.ts)"]
  end

  subgraph Header_Subsystem ["HTTP Headers Subsystem"]
    B1["headers (next.config.ts)"]
  end

  subgraph Sandbox_Subsystem ["Sandbox Service Subsystem"]
    C1["SandboxService.forOwner (lib/server/sandbox/service.ts)"]
    C2["assertSandboxId (lib/server/sandbox/service.ts)"]
  end

  subgraph Access_Subsystem ["Access Control Subsystem"]
    D1["middleware (middleware.ts)"]
  end

  ClientURL["Client URL Request"] --> A1 --> A2 --> A3 --> Pass["Safe Fetch"]
  HttpResponse["HTTP Response"] --> B1
  SandboxReq["Sandbox Request"] --> C1 --> C2
  IncomingReq["Incoming HTTP Request"] --> D1

  classDef default font-family:sans-serif;
```

*Figure 3: Mapping of security subsystems to OpenMAIC code entities.*

Sources: `lib/server/ssrf-guard.ts`, `next.config.ts`, `lib/server/sandbox/service.ts`, `middleware.ts`, `SECURITY.md`

---

# Page: Sandbox Provider & Project Workspace

# Sandbox Provider & Project Workspace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SECURITY.md](SECURITY.md)
- [app/api/pbl/v3/packages/route.ts](app/api/pbl/v3/packages/route.ts)
- [lib/pbl/v3/README.md](lib/pbl/v3/README.md)
- [lib/server/pbl-v3/file-read.ts](lib/server/pbl-v3/file-read.ts)
- [lib/server/pbl-v3/runner-tools.ts](lib/server/pbl-v3/runner-tools.ts)
- [lib/server/pbl-v3/runtime.ts](lib/server/pbl-v3/runtime.ts)
- [lib/server/pbl-v3/teaching-prompt.ts](lib/server/pbl-v3/teaching-prompt.ts)
- [lib/server/sandbox/README.md](lib/server/sandbox/README.md)
- [lib/server/sandbox/service.ts](lib/server/sandbox/service.ts)
- [tests/pbl/v3/application.test.ts](tests/pbl/v3/application.test.ts)
- [tests/pbl/v3/context-projection.test.ts](tests/pbl/v3/context-projection.test.ts)
- [tests/pbl/v3/conversation.test.ts](tests/pbl/v3/conversation.test.ts)
- [tests/pbl/v3/endpoint-gates.test.ts](tests/pbl/v3/endpoint-gates.test.ts)
- [tests/pbl/v3/file-read.test.ts](tests/pbl/v3/file-read.test.ts)
- [tests/pbl/v3/runtime.pg.test.ts](tests/pbl/v3/runtime.pg.test.ts)

</details>



### Purpose and Scope
This page documents OpenMAIC's sandbox subsystem, designed to provide isolated, E2B-compatible execution environments for project-based learning (PBL v3) and agentic code manipulation. It details the module boundaries between pure domain definitions (`lib/sandbox`) and server-side orchestration (`lib/server/sandbox`), control-plane API routes, execution primitives (files, commands, PTY, preview), resource quotas, environment lifecycles, and the workspace recovery mechanisms.

Sources: `lib/server/sandbox/service.ts:53-75`()

---

## 1. Architecture Boundaries (`lib/sandbox` vs `lib/server/sandbox`)

OpenMAIC divides sandbox logic into two distinct layers to separate platform-agnostic type definitions and error contracts from stateful node server execution:
- `lib/sandbox/`: Contains client-safe types, command execution interfaces, and error factories (`sandboxInvalid`, `sandboxConflict`).
- `lib/server/sandbox/`: Contains server-only orchestration, database-backed storage providers (`SandboxStore`), the E2B-compatible runtime provider (`E2BCompatibleSandboxProvider`), and environment lifecycle managers (`SandboxService`).

```mermaid
graph TD
    subcode["Code Entity Space"]
    A["lib/sandbox/types.ts"] -->|defines| B["SandboxProvider Interface"]
    C["lib/server/sandbox/service.ts"] -->|implements| B
    D["lib/server/sandbox/store.ts"] -->|persists| E["SandboxStore"]
    F["lib/server/sandbox/providers/e2b-compatible.ts"] -->|drives| G["E2BCompatibleSandboxProvider"]
    
    classDef default stroke:#000,fill:none;
```
*Figure 1: Boundary separation between client/shared types and server-side provider implementations.*

Sources: `lib/server/sandbox/service.ts:53-75`(), `lib/sandbox/errors.ts` (conceptual)

---

## 2. Sandbox API Routes (`/api/sandbox`)

The control plane exposes operations under `/api/sandbox` routes. These endpoints coordinate environment creation, status inspection, session delegation grants, and resource termination. Authorization relies on the owner principal resolved by `lib/server/identity/`, subject to deployment-level access gating.

```mermaid
sequenceDiagram
    participant Client as "Client/Frontend"
    participant Route as "/api/sandbox Route"
    participant Svc as "SandboxService"
    participant Store as "SandboxStore"
    
    Client->>Route: HTTP Request (Create/List/Command)
    Route->>Svc: SandboxService.forOwner(principal)
    Svc->>Store: Check active limits & ownership
    Store-->>Svc: SandboxRow metadata
    Svc-->>Route: Execution result / state
    Route-->>Client: JSON Response
```
*Figure 2: Control plane data flow across API boundaries.*

Sources: `SECURITY.md:44-45`(), `lib/server/sandbox/service.ts:61-75`()

---

## 3. Execution Primitives: Files, Commands, PTY, and Preview

The sandbox provider exposes low-level primitives for interacting with the isolated container file system and process tree:
- **Files**: Absolute-path based reads and writes bounded by size limits (`MAX_TEXT_FILE_BYTES`).
- **Commands**: Synchronous and asynchronous command execution via `SandboxService.command`.
- **PTY**: Interactive terminal streaming sessions mapped to agent and user workflows.
- **Preview**: Isolated HTTP tunneling managed via `issuePreviewGrant` and `verifyPreviewGrant` to securely expose running web applications inside sandboxes.

Sources: `lib/server/sandbox/service.ts:22-30`(), `tests/pbl/v3/runtime.pg.test.ts:28-29`()

---

## 4. Quotas, Authorization, and Environment Lifecycle

Sandboxes are bound to specific owner principals. Environments enforce strict capacity controls and auto-termination timeouts:
- `maxActive` and `maxActivePerOwner`: Global and per-owner concurrency ceilings configured via `resolvedSandboxConfig`.
- `lifetimeMs`: Automatic expiration time for active sandboxes.
- Authorization: Sandbox usage is tied to owner identities. Anonymous cookies isolate sessions, but do not authenticate unique human users unless an identity gateway is configured.

```mermaid
graph TD
    subcode["Code Entity Space"]
    S["SandboxService"] -->|reads config| C["resolvedSandboxConfig"]
    C -->|enforces caps| L["maxActive / maxActivePerOwner"]
    S -->|stores state| T["SandboxStore"]
    T -->|tracks owner| O["OwnerPrincipal"]
    
    classDef default stroke:#000,fill:none;
```
*Figure 3: Quota enforcement and owner scoping entities.*

Sources: `SECURITY.md:44-45`(), `tests/pbl/v3/runtime.pg.test.ts:131-138`(), `lib/server/sandbox/service.ts:61-75`()

---

## 5. Checkpoints, Recovery, and Workspace Archive (`WORKSPACE_FILE_RUNNER`)

To support durable learning sessions and failure recovery, OpenMAIC archives workspace state and saves study checkpoints. 
- `WORKSPACE_FILE_RUNNER`: Manages the serialization of workspace archives during compilation and test runs.
- Checkpoints: `saveStudyCheckpoint` and workspace export/import routines serialize container files into transactional PostgreSQL stores, allowing students to resume their learning state across container restarts.

Sources: `tests/pbl/v3/runtime.pg.test.ts:26`(), `lib/server/sandbox/service.ts:157-172`(), `lib/server/pbl-v3/runtime.ts:158-160`()

---

## 6. Project-Workspace and Sandbox-Lab Surfaces

The project workspace and sandbox lab surfaces present integrated IDE-like views (including Monaco editors, terminal panes, and preview frames) inside the React UI. These surfaces communicate with the backend via workspace mutation handlers (`workbenchCommand`, `workbenchView`) to coordinate real-time code evaluation and agentic assistance.

Sources: `tests/pbl/v3/runtime.pg.test.ts:27`()

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/chat/chat-area.tsx](components/chat/chat-area.tsx)
- [components/chat/lecture-notes-view.tsx](components/chat/lecture-notes-view.tsx)
- [components/chat/use-chat-sessions.ts](components/chat/use-chat-sessions.ts)
- [components/roundtable/index.tsx](components/roundtable/index.tsx)
- [components/roundtable/presentation-speech-overlay.tsx](components/roundtable/presentation-speech-overlay.tsx)
- [components/settings/agent-settings.tsx](components/settings/agent-settings.tsx)
- [components/stage.tsx](components/stage.tsx)
- [lib/buffer/stream-buffer.ts](lib/buffer/stream-buffer.ts)
- [lib/chat/pi/tools/cue-user.ts](lib/chat/pi/tools/cue-user.ts)
- [lib/orchestration/summarizers/state-context.ts](lib/orchestration/summarizers/state-context.ts)
- [lib/types/chat.ts](lib/types/chat.ts)
- [tests/lib/buffer/stream-buffer.test.ts](tests/lib/buffer/stream-buffer.test.ts)
- [tests/lib/chat/pi/cue-user.test.ts](tests/lib/chat/pi/cue-user.test.ts)
- [tests/lib/chat/use-chat-sessions.test.ts](tests/lib/chat/use-chat-sessions.test.ts)

</details>



This page documents OpenMAIC's React component architecture and the user-facing interface structure. It covers the core component hierarchy, state management stores, layout modes, and how the UI adapts across interaction scenarios like lecture playback, multi-agent discussions, and the MAIC Editor.

For detailed implementation of specific areas, refer to the child pages:
- [Home Page & Classroom List](#4.1) — Requirement input, PDF upload, settings, and classroom management.
- [Stage Component](#4.2) — Scene switching, playback control, discussion management, and the edit-mode lock system.
- [Canvas Area & Slide Rendering](#4.3) — Canvas-based editor, scene renderers, visual elements, configs, and ProseMirror rich-text integration.
- [Whiteboard System](#4.4) — SVG-based whiteboard, drawing operations, LaTeX formulas, and agent interactions.
- [Roundtable & Chat Interface](#4.5) — Participant display, speech bubbles, user input (text/voice), and proactive cards.
- [MAIC Editor Agent (AI Editing)](#4.6) — AI-powered editing assistant, EditIntent pipeline, scene regeneration, and agent thread store.
- [Agent Workbench (Pro Mode)](#4.7) — Pro Workbench at `/workspace`, workspace shell, composer, skill loading, and durable session lifecycle.

---

## Component Architecture

OpenMAIC's user interface is built with **React** and **Next.js** [components/stage.tsx:1-4](), utilizing a modular component hierarchy centered around the `Stage` orchestrator [components/stage.tsx:34-61](). The design enforces a clean separation of concerns between top-level orchestration (`Stage`), visual presentation (`CanvasArea`, `Roundtable`), and persistent communication (`ChatArea`).

### Component Hierarchy

```mermaid
graph TB
    Stage["Stage"]
    EditChromeRoot["EditChromeRoot"]
    PlaybackChromeRoot["PlaybackChromeRoot"]
    CanvasArea["CanvasArea"]
    Roundtable["Roundtable"]
    ChatArea["ChatArea"]
    SceneRenderer["SceneRenderer"]
    Whiteboard["Whiteboard"]
    InteractiveIframeHost["InteractiveIframeHost"]

    Stage --> EditChromeRoot
    Stage --> PlaybackChromeRoot
    Stage --> InteractiveIframeHost

    PlaybackChromeRoot --> CanvasArea
    PlaybackChromeRoot --> Roundtable
    PlaybackChromeRoot --> ChatArea

    CanvasArea --> SceneRenderer
    CanvasArea --> Whiteboard
```
Sources: [components/stage.tsx:13-18](), [components/chat/chat-area.tsx:87-113](), [components/roundtable/index.tsx:156-189]()

---

## Natural Language Space to Code Entity Space

This diagram connects educational concepts and user-facing functionalities (Natural Language Space) with their concrete code entities and components (Code Entity Space), enabling developers to trace features down to implementation.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL_Classroom["ClassroomContainer"]
        NL_Discussion["MultiAgentRoundtableDiscussion"]
        NL_Pacing["TextTypewriterPacing"]
        NL_Editor["AIEditingWorkspace"]
    end

    subgraph "CodeEntitySpace"
        CE_Stage["components/stage.tsx:Stage"]
        CE_Roundtable["components/roundtable/index.tsx:Roundtable"]
        CE_StreamBuffer["lib/buffer/stream-buffer.ts:StreamBuffer"]
        CE_Workbench["components/workbench/session-store.ts:useWorkbenchStore"]
    end

    NL_Classroom --> CE_Stage
    NL_Discussion --> CE_Roundtable
    NL_Pacing --> CE_StreamBuffer
    NL_Editor --> CE_Workbench
```
Sources: [components/stage.tsx:34-61](), [components/roundtable/index.tsx:156-189](), [lib/buffer/stream-buffer.ts:170-204]()

---

## State Management Architecture

OpenMAIC uses the **Zustand** state management library extensively, establishing global and scoped stores to synchronize UI state and orchestrate multi-agent conversations, playback, and editing.

| Store / Context | Purpose | Key Symbols & State | File Location |
|-----------------|---------|---------------------|---------------|
| `useStageStore` | Manages scenes, current scene ID, playback mode, edit/playback states, and ownership flags | `mode`, `scenes`, `currentSceneId`, `isOwner`, `readOnly` | `lib/store/index.ts` |
| `useSettingsStore` | Stores user preferences and playback configurations | `ttsEnabled`, `ttsVolume`, `playbackSpeed`, `asrLanguage` | `lib/store/settings.ts` |
| `useUserProfileStore` | Holds learner profile info such as nickname and avatar | `nickname`, `avatar`, `bio` | `lib/store/user-profile.ts` |
| `useAgentRegistry` | Registers AI agent metadata and participant info | `agents`, `participants` | `lib/orchestration/registry/store.ts` |
| `useWorkbenchStore` | Tracks Pro Workbench session states, tabs, and durable agent sessions | `sessions`, `activeSessionId` | `components/stage.tsx:30-30` |

These stores feed and react to various UI components like the stage, roundtable, chat area, and workbench interface.
Sources: [components/stage.tsx:6-7](), [components/roundtable/index.tsx:25-32](), [components/chat/use-chat-sessions.ts:20-27]()

---

## Core UI Subsystems Overview

### Home Page & Classroom List

The entry point of the user interface, supporting the input of classroom requirements, PDF uploads, general settings, and overview of existing classrooms. This page initializes classroom selection and setup workflows.

For detailed UI components and functions, see [Home Page & Classroom List](#4.1).

Sources: [components/stage.tsx:4-12]()

---

### Stage Component & Mode Dispatch

The `Stage` component is the primary orchestrator for single classrooms or hosted classrooms inside the Pro workspace [components/stage.tsx:34-140](). It controls:

- Mode dispatch: between `edit` mode (`EditChromeRoot`) and `playback` mode (`PlaybackChromeRoot`) [components/stage.tsx:34-51]().
- Scene switching and current scene management [components/stage.tsx:61-89]().
- Playback control, including Lecture and Discussion modes [components/stage.tsx:34-51]().
- Discussion session management and multi-agent turn coordination [components/stage.tsx:34-51]().
- Integration with the MAIC Editor toggle (Pro mode) [components/stage.tsx:13-14]().
- Interaction with the hosted classroom pane and managing edit locks in that context [components/stage.tsx:97-135]().

This component also handles passing down important UI chrome elements like headers and back buttons, adapting to whether the classroom is standalone or hosted within the Pro Workbench.

For the full details of this system and its code design, see [Stage Component](#4.2).

Sources: [components/stage.tsx:34-140]()

---

### Canvas Area & Slide Rendering

The `CanvasArea` renders the currently active scene's visual content, including slides, interactive simulations, and whiteboard. It composes:

- `SceneRenderer` for slide element rendering (text, image, shapes, and embedded interactions).
- `Whiteboard` providing SVG overlays for drawing, annotation, and LaTeX formula display.
- Toolbar controls for navigating slides, toggling whiteboard and discussion, and playback actions.
- Element pick overlays for slide elements, supporting direct element interactions in Pro mode.
- Rich-text editing support through ProseMirror integration in editor mode.

This area adjusts to playback vs. edit mode and presents loading, error states, and course completion visuals.

For full API and usage, see [Canvas Area & Slide Rendering](#4.3).

Sources: [components/stage.tsx:6-7]()

---

### Whiteboard System

Whiteboard functionality is layered within the canvas area using SVG. This system supports:

- Freehand drawing tools and shape operations.
- Rendering and editing LaTeX formula elements inline.
- Runtime folding and validation of drawn elements.
- Interaction handling for agents and the live discussion environment.

The whiteboard integrates tightly with the multi-agent conversation system for synchronized annotations and overlays.

For detail on implementation, see [Whiteboard System](#4.4).

Sources: [components/chat/use-chat-sessions.ts:43-44]()

---

### Roundtable & Chat Interface

The multi-agent conversational UI includes:

- The `Roundtable` area displaying participants with avatars, speech bubbles, and voice waveform animations [components/roundtable/index.tsx:156-189]().
- Live text and voice input handling with ASR and audio recording hooks.
- React components manage session states, speech progress, and discussion pause/resume.
- Proactive cards shown to users for suggested interventions or guidance [components/roundtable/index.tsx:30-30]().
- `ChatArea` component providing tabbed views for lecture notes and live chat sessions, with advanced message pacing and stream buffering to harmonize text and speech [components/chat/chat-area.tsx:87-194]().

This subsystem connects deeply with playback state, chat sessions, and agent-driven interactions for immersive live or playback-based learning.

For detailed usage and components, see [Roundtable & Chat Interface](#4.5).

Sources: [components/roundtable/index.tsx:156-189](), [components/chat/chat-area.tsx:87-194](), [lib/buffer/stream-buffer.ts:170-204]()

---

### MAIC Editor Agent (AI Editing)

This part of the UI supports AI-powered smart editing of classrooms and scenes. It includes:

- `AgentPanel` sidebar for agent-driven edit intent and change suggestions.
- Integration with the EditIntent pipeline to execute natural language slide edits.
- Scene regeneration tools and multi-session agent conversation management.
- A persistent agent thread store tracking editing operations and state.

The agent-powered editing interface enhances course authoring with AI support in a conversational editing experience.

For more detail, see [MAIC Editor Agent (AI Editing)](#4.6).

Sources: [components/stage.tsx:12-17]()

---

### Agent Workbench (Pro Mode)

The Pro Workbench UI operates under the `/workspace` route and offers a comprehensive chat-first course-building experience:

- Workspace shell providing multi-tabbed course tabs and material uploads.
- A composer interface for integrating skills and content assembly.
- Support for skill loading, upload, and durable agent session lifecycles including session creation, status monitoring, and event replay.
- The workbench hosts classrooms as panes with embedded stage instances, supporting Pro edit locks and seamless navigation.

For a full walkthrough and architectural insight, see [Agent Workbench (Pro Mode)](#4.7).

Sources: [components/stage.tsx:26-34]()

---

This high-level overview maps out OpenMAIC's modular UI driven by React components, Zustand stores, and orchestrated multi-agent interaction. Each major UI area is further documented in the dedicated child pages linked above.

# End of User Interface Page

---

# Page: Home Page & Classroom List

# Home Page & Classroom List

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/classroom/[id]/page.tsx](app/classroom/[id]/page.tsx)
- [app/generation-preview/page.tsx](app/generation-preview/page.tsx)
- [app/generation-preview/types.ts](app/generation-preview/types.ts)
- [app/page.tsx](app/page.tsx)
- [components/agent/agent-bar.tsx](components/agent/agent-bar.tsx)
- [components/generation/generation-toolbar.tsx](components/generation/generation-toolbar.tsx)
- [lib/api/stage-api.ts](lib/api/stage-api.ts)
- [lib/audio/discussion-audio.ts](lib/audio/discussion-audio.ts)
- [lib/audio/voice-resolver.ts](lib/audio/voice-resolver.ts)
- [lib/classroom/load-classroom.ts](lib/classroom/load-classroom.ts)
- [lib/hooks/use-discussion-tts.ts](lib/hooks/use-discussion-tts.ts)
- [lib/hooks/use-restore-preset-agent-choice.ts](lib/hooks/use-restore-preset-agent-choice.ts)
- [lib/orchestration/registry/agent-selection.ts](lib/orchestration/registry/agent-selection.ts)
- [lib/orchestration/registry/store.ts](lib/orchestration/registry/store.ts)
- [lib/orchestration/registry/types.ts](lib/orchestration/registry/types.ts)
- [tests/classroom/agent-selection-restore.test.ts](tests/classroom/agent-selection-restore.test.ts)
- [tests/classroom/home-preset-choice.test.ts](tests/classroom/home-preset-choice.test.ts)
- [tests/classroom/load-classroom.test.ts](tests/classroom/load-classroom.test.ts)
- [tests/document-store/stage-storage-incremental.test.ts](tests/document-store/stage-storage-incremental.test.ts)
- [tests/hooks/use-discussion-tts.test.ts](tests/hooks/use-discussion-tts.test.ts)
- [tests/runtime/stage-storage-chat-failure.test.ts](tests/runtime/stage-storage-chat-failure.test.ts)
- [tests/store/stage-agents.test.ts](tests/store/stage-agents.test.ts)
- [tests/store/stage-document-persistence.test.ts](tests/store/stage-document-persistence.test.ts)
- [tests/store/stage-generation-complete.test.ts](tests/store/stage-generation-complete.test.ts)
- [tests/store/stage-incremental-persistence.test.ts](tests/store/stage-incremental-persistence.test.ts)
- [tests/store/stage-insert-scene-after.test.ts](tests/store/stage-insert-scene-after.test.ts)

</details>



This page explains the OpenMAIC home page interface (`app/page.tsx`), which serves as the central hub for users to input educational requirements, upload course materials, configure backend AI generation settings, and manage classrooms and folders. It also details the classroom list management subsystem, folder organization, storage models, and security gate mechanisms.

---

## Overview & Component Architecture

The home page provides a unified UI that accepts user learning requirements through text or voice, allows uploading of course materials, provides generation setting controls, and links to classroom lists and the Pro Workbench interface.

### Natural Language to Code Entity: Home Page Subsystem

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        RequirementInput[""User Requirement Input""]
        MaterialUpload[""Course Material Upload""]
        ClassroomList[""Classroom List & Folders""]
        ProWorkbench[""Pro Mode Workbench Entry""]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        HomePage[""HomePage<br/>(app/page.tsx)""]
        GenToolbar[""GenerationToolbar<br/>(components/generation/generation-toolbar.tsx)""]
        StageStorage[""Stage Storage Manager<br/>(lib/utils/stage-storage.ts)""]
        Database[""Dexie Database<br/>(lib/utils/database.ts)""]
        WorkspaceMemory[""Workspace Session Memory<br/>(lib/workbench/workspace-session-memory.ts)""]
    end

    RequirementInput --> HomePage
    MaterialUpload --> GenToolbar
    ClassroomList --> StageStorage
    ProWorkbench --> WorkspaceMemory
    
    StageStorage -.-> Database
```

Sources:  
[app/page.tsx:1-185](), [components/generation/generation-toolbar.tsx:69-110](), [lib/utils/stage-storage.ts:58-105](), [lib/utils/database.ts:72-107](), [lib/workbench/workspace-session-memory.ts:89]()

---

## Component Hierarchy & Architecture

The home page nests various UI components for interaction and state management:

### Natural Language to Code Entity: Component Integration

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        AuthGate[""Access Authentication Gate""]
        ModelSettings[""AI Provider Settings""]
        ThumbnailPreviews[""Slide Thumbnail Previews""]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        AccessGuard[""AccessCodeGuard<br/>(components/access-code-guard.tsx)""]
        SettingsDlg[""SettingsDialog<br/>(components/settings/index.tsx)""]
        SlideThumb[""SlideThumbnail<br/>(components/slide-renderer/SlideThumbnail.tsx)""]
        HomeLib[""HomeLibrary<br/>(components/home/home-library.tsx)""]
    end

    AuthGate --> AccessGuard
    ModelSettings --> SettingsDlg
    ThumbnailPreviews --> SlideThumb
    SlideThumb --> HomeLib
```

- `AccessCodeGuard` ensures authentication gating when required by environment configuration.
- `GenerationToolbar` manages PDF input and generation settings.
- `FolderCard` and `SlideThumbnail` render folders and classroom previews.
- `SettingsDialog` exposes model and provider configurations.

Sources:  
[app/page.tsx:38-125](), [components/access-code-guard.tsx:7-60](), [lib/utils/stage-storage.ts:58-105]()

---

## Form State & Validation

The home page uses a local form state `FormState` to hold current user inputs affecting classroom generation.

### `FormState` Structure

| Field              | Type                       | Description                                       | Storage / Persistence                       |
|--------------------|----------------------------|-------------------------------------------------|---------------------------------------------|
| `courseMaterials`   | `SelectedCourseMaterial[]` | Uploaded course materials metadata files        | IndexedDB blobs, managed via state hooks   |
| `requirement`       | `string`                   | User's learning goal/input text                   | Draft cache key `requirementDraft`          |
| `interactiveMode`   | `boolean`                  | Toggle for interactive scenes on/off             | Local storage key `interactiveModeEnabled`  |
| `vocationalTestMode`| `boolean`                  | Toggle vocational test mode                       | In-memory state                             |

The requirement field is debounced and cached locally to avoid data loss between reloads. Files added are validated for MIME type support, size limits, and duplication before acceptance.

Sources:  
[app/page.tsx:149-160](), [components/generation/generation-toolbar.tsx:66-95]()

---

## Classroom List & Folder Management

OpenMAIC allows users to organize classrooms into folders for easier navigation.

### Storage and Data Modeling

Folders and classroom membership are stored locally using IndexedDB via Dexie:

```mermaid
flowchart LR
    subgraph "Local Database (lib/utils/database.ts)"
        FR["FolderRecord<br/>(id, name, order)"]
        SFM["StageFolderMembership<br/>(stageId, folderId)"]
    end
    
    subgraph "Stage Storage (lib/utils/stage-storage.ts)"
        SR["StageRecord<br/>(id, name, createdAt)"]
    end

    SR -- "1:1" --- SFM
    SFM -- "N:1" --- FR
```

- `FolderRecord` holds user-defined folder metadata.
- `StageFolderMembership` associates a classroom (stage) with a folder.
- `StageRecord` includes classroom metadata like creation date and slide previews.

### Key Folder & Stage APIs

- `listFolders()` returns existing folders [lib/utils/stage-storage.ts:97]().
- `createFolder(name)` adds a new folder with validation on length and uniqueness [lib/utils/stage-storage.ts:98]().
- `setStageFolder(stageId, folderId | null)` assigns or removes a stage from a folder [lib/utils/stage-storage.ts:101]().
- `deleteFolder(folderId, mode)` removes folders and unfiles or cascades stage deletion [lib/utils/stage-storage.ts:100]().

Sources:  
[lib/utils/database.ts:72-107](), [lib/utils/stage-storage.ts:93-105]()

---

## Generation Toolbar & Document Extraction

The `GenerationToolbar` (`[components/generation/generation-toolbar.tsx]()`) provides facilities for:

- Adding and removing course material files.
- Selecting a PDF provider and configuring extractors.
- Displaying file count, size limits, and error states.
- Picking AI providers and models via the LLM selector.

### Document Handling Limits

Uploading course materials validates:
1. **MIME types** supported by the current PDF/extractor provider using `isMimeSupportedByProviders()`.
2. **File size limits** per file (capped at 50MB) and total bundle size.
3. **Duplicate files** are deduplicated based on file metadata.

Sources:  
[components/generation/generation-toolbar.tsx:66-171](), [lib/document/mime.ts:45-50]()

---

## Summary Diagram: Home Page Major Flow

```mermaid
flowchart TD
    User["User"]
    HomePage["HomePage (app/page.tsx)"]
    AccessCodeGuard["AccessCodeGuard (access control)"]
    InputRequirement["Requirement Input (SpeechButton)"]
    MaterialUpload["File Upload (GenerationToolbar)"]
    SettingsDialog["Settings Dialog"]
    ClassroomList["Classroom & Folder List (FolderCard)"]
    StageStorage["Stage Storage (lib/utils/stage-storage)"]
    IndexedDB["IndexedDB (Dexie)"]
    API["Backend API (/api/generate-classroom)"]

    User --> HomePage
    HomePage --> AccessCodeGuard
    AccessCodeGuard -->|Authenticated| HomePageContent
    HomePageContent --> InputRequirement
    HomePageContent --> MaterialUpload
    HomePageContent --> SettingsDialog
    HomePageContent --> ClassroomList

    MaterialUpload --> API
    InputRequirement --> API
    SettingsDialog --> API

    ClassroomList --> StageStorage
    StageStorage --> IndexedDB
    API --> StageStorage
    API --> IndexedDB
```

Sources:  
[app/page.tsx:1-185](), [components/generation/generation-toolbar.tsx:69-110](), [lib/utils/stage-storage.ts:58-105]()

---

# Page: Stage Component

# Stage Component

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/chat/chat-area.tsx](components/chat/chat-area.tsx)
- [components/chat/lecture-notes-view.tsx](components/chat/lecture-notes-view.tsx)
- [components/chat/use-chat-sessions.ts](components/chat/use-chat-sessions.ts)
- [components/edit/EditChromeRoot.tsx](components/edit/EditChromeRoot.tsx)
- [components/edit/PlaybackChromeRoot.tsx](components/edit/PlaybackChromeRoot.tsx)
- [components/roundtable/index.tsx](components/roundtable/index.tsx)
- [components/roundtable/presentation-speech-overlay.tsx](components/roundtable/presentation-speech-overlay.tsx)
- [components/scene-renderers/InteractiveIframeHost.tsx](components/scene-renderers/InteractiveIframeHost.tsx)
- [components/settings/agent-settings.tsx](components/settings/agent-settings.tsx)
- [components/stage.tsx](components/stage.tsx)
- [components/workbench/workspace/WorkspaceClassroomPane.tsx](components/workbench/workspace/WorkspaceClassroomPane.tsx)
- [e2e/fixtures/media-stubs.ts](e2e/fixtures/media-stubs.ts)
- [e2e/tests/iframe-media-coordination.spec.ts](e2e/tests/iframe-media-coordination.spec.ts)
- [e2e/tests/interactive-observation-http.spec.ts](e2e/tests/interactive-observation-http.spec.ts)
- [e2e/tests/whiteboard-pick-transition.spec.ts](e2e/tests/whiteboard-pick-transition.spec.ts)
- [lib/buffer/stream-buffer.ts](lib/buffer/stream-buffer.ts)
- [lib/chat/pi/tools/cue-user.ts](lib/chat/pi/tools/cue-user.ts)
- [lib/edit/enter-edit-mode.ts](lib/edit/enter-edit-mode.ts)
- [lib/edit/preload-editor.ts](lib/edit/preload-editor.ts)
- [lib/edit/use-editor-warmup.ts](lib/edit/use-editor-warmup.ts)
- [lib/interactive/README.md](lib/interactive/README.md)
- [lib/interactive/media-bridge.ts](lib/interactive/media-bridge.ts)
- [lib/orchestration/summarizers/state-context.ts](lib/orchestration/summarizers/state-context.ts)
- [lib/playback/types.ts](lib/playback/types.ts)
- [lib/store/interactive-iframe-pool.ts](lib/store/interactive-iframe-pool.ts)
- [lib/store/widget-iframe.ts](lib/store/widget-iframe.ts)
- [lib/types/chat.ts](lib/types/chat.ts)
- [lib/utils/iframe.ts](lib/utils/iframe.ts)
- [tests/components/edit/playback-chrome-root-element-reference-owner.test.ts](tests/components/edit/playback-chrome-root-element-reference-owner.test.ts)
- [tests/edit/preload-editor.test.ts](tests/edit/preload-editor.test.ts)
- [tests/lib/buffer/stream-buffer.test.ts](tests/lib/buffer/stream-buffer.test.ts)
- [tests/lib/chat/pi/cue-user.test.ts](tests/lib/chat/pi/cue-user.test.ts)
- [tests/lib/chat/use-chat-sessions.test.ts](tests/lib/chat/use-chat-sessions.test.ts)
- [tests/scene-renderers/interactive-iframe-picker.test.ts](tests/scene-renderers/interactive-iframe-picker.test.ts)
- [tests/store/widget-iframe.test.ts](tests/store/widget-iframe.test.ts)
- [tests/workbench/classroom-pane-editor-warmup.test.ts](tests/workbench/classroom-pane-editor-warmup.test.ts)

</details>



The `Stage` component is the main orchestrator for OpenMAIC's classroom experience. It coordinates scene switching, playback control, multi-agent discussions, and state coordination. It serves as the top-level container that dispatches between the **Playback** environment (for students and autonomous learning) and the **MAIC Editor (Pro Mode)** (for teachers and content creators).

---

## Component Architecture

The `Stage` component ([components/stage.tsx:52-140]()) manages high-level mode switching between `edit` and `playback` (or `autonomous`). It acts as a thin coordination layer that ensures resources like Text-to-Speech (TTS), Server-Sent Events (SSE), and interactive iframes are managed correctly during transitions.

When the classroom is **Hosted** inside the Pro workspace's classroom pane, `Stage` adapts by stripping global chrome (headers, Pro mode switch) and respecting the host's `editPinned` lock ([components/stage.tsx:97-115]()). This hosted mode disables user control over editing mode, locking the interface according to the workspace panel state.

### Mode Dispatch & Chrome Roots

`Stage` uses `useStageStore` ([lib/store/stage.ts]() or [components/stage.tsx:61]()) to determine the current mode and state of the classroom (current scene, scenes array, owner/read-only flags). Based on the mode, it renders one of two fully independent "Chrome Roots":

- **`EditChromeRoot`**: Mounted when `mode === 'edit'`. This root houses the full interactive classroom editor, including the canvas editing surface, AI Editor panels, and editing tools ([components/edit/EditChromeRoot.tsx:39-148]()).

- **`PlaybackChromeRoot`**: Mounted when `mode` is `'playback'` or `'autonomous'`. It owns the playback engine, discussion UI (`ChatArea`), multi-agent roundtable interface (`Roundtable`), and playback-related controls ([components/edit/PlaybackChromeRoot.tsx:130-2123](), [components/stage.tsx:39-40]()).

The `Stage` component also mounts the `InteractiveIframeHost` ([components/scene-renderers/InteractiveIframeHost.tsx:145-155]()), an iframe container used for rendering interactive HTML simulators, independently of mode transitions. This ensures that interactive scenes are preserved across mode switches, preventing reloads and loss of user progress.

#### Architecture Diagram: Stage Component Dispatcher

```mermaid
graph TD
    Stage["Stage (components/stage.tsx)"]
    StageStore["useStageStore (lib/store/stage.ts)"]
    WorkbenchPanel["useWorkbenchPanelState (lib/workbench/panel-context.ts)"]

    Stage -->|"reads mode & scene data"| StageStore
    Stage -->|"reads workspace hosting/lock status"| WorkbenchPanel

    Stage --> EditRoot["EditChromeRoot (components/edit/EditChromeRoot.tsx)"]
    Stage --> PlaybackRoot["PlaybackChromeRoot (components/edit/PlaybackChromeRoot.tsx)"]
    Stage --> InteractiveHost["InteractiveIframeHost (components/scene-renderers/InteractiveIframeHost.tsx)"]

    subgraph PlaybackEnvironment ["Playback Environment"]
      PlaybackRoot --> PlaybackEngine["PlaybackEngine (lib/playback/index.ts)"]
      PlaybackRoot --> ChatArea["ChatArea (components/chat/chat-area.tsx)"]
      PlaybackRoot --> Roundtable["Roundtable (components/roundtable/index.tsx)"]
    end

    subgraph EditEnvironment ["Edit Environment"]
      EditRoot --> EditShell["EditShell (components/edit/EditShell.tsx)"]
      EditRoot --> EditDock["EditDock (components/edit/EditDock/EditDock.tsx)"]
    end
```

Sources:  
[components/stage.tsx:35-140](), [components/edit/EditChromeRoot.tsx:39-148](), [components/edit/PlaybackChromeRoot.tsx:130-2123](), [components/scene-renderers/InteractiveIframeHost.tsx:145-155](), [lib/store/stage.ts]()

---

## Pro Mode & Edit Mode Logic

OpenMAIC implements a carefully orchestrated transition system to toggle between learning (playback) and editing environments, ensuring seamless user experience and resource cleanup.

### Transition Lifecycle

1. **Teardown Playback**: When entering edit mode, the system first calls an imperative method `playbackRef.current?.teardown()` on the playback root component. This synchronously aborts any active SSE sessions, stops the PlaybackEngine, cleans up TTS audio playback, and prevents race conditions from inflight asynchronous streams ([components/edit/PlaybackChromeRoot.tsx:97-105]()).

2. **Preload Editor**: The editor chunk containing fonts and slide surface registration is preloaded in parallel via `preloadEditor()` to minimize UI flash on mode switch ([components/stage.tsx:26](), [components/edit/EditChromeRoot.tsx:95-97]()).

3. **Mode Flip**: After the playback root has fully torn down, the `useStageStore` mode is updated to `'edit'`. This causes the `EditChromeRoot` component to be mounted, starting the editor experience.

4. **Document Attribute**: The `EditChromeRoot` component sets a `data-maic-editor="true"` attribute on the document body element. This is a CSS anchor that applies pinned layout styles and disables global scroll compensation to stabilize scrolling behavior during editing ([components/edit/EditChromeRoot.tsx:81-86]()).

### Auto-Exit from Edit Mode

`Stage` also monitors the current scene's editability via `isCurrentSceneEditable()` ([components/stage.tsx:127-135]()). If the currently edited scene becomes uneditable (for example, because it is deleted, replaced, or regenerating), the system automatically flips out of edit mode back to playback. This prevents editing stale or invalid content.

---

## Playback & Discussion Management

In playback mode, `PlaybackChromeRoot` coordinates the interactive learning experience, incorporating slide navigation, multi-agent discussions, and playback control ([components/edit/PlaybackChromeRoot.tsx:130-2123]()).

### Discussion State: ChatArea & Roundtable

- **`ChatArea`** manages multi-agent QA and discussion sessions using `useChatSessions`. It handles session lifecycle, message streaming, and interaction with the server via SSE ([components/chat/chat-area.tsx:116-149](), [components/chat/use-chat-sessions.ts:5-40]()).

- **`Roundtable`** visualizes participants, speech bubbles, and voice input UI, supporting interactions such as starting discussions, pausing, and resuming playback ([components/roundtable/index.tsx:156-190](), [lib/hooks/use-audio-recorder.ts]()).

- **Soft-Closing Sessions**: When a QA or discussion session ends, it enters a "soft-closing" grace period (~15 seconds) during which users can continue to interact before final closure. This state is tracked by `ChatSession.status='soft-closing'` and handled accordingly to ensure smooth transitions ([components/chat/use-chat-sessions.ts:47-67](), [components/chat/chat-area.tsx:168-178]()).

### Core Playback Control

The `PlaybackEngine` runs the timeline of actions including TTS playback, slide spotlighting, laser pointer, whiteboard annotations, and scene transitions ([components/edit/PlaybackChromeRoot.tsx:26-41]()).

`PlaybackChromeRoot` exposes methods for tearing down the playback session safely before mode switches, preventing inconsistent states caused by half-aborted streams or lingering audio ([components/edit/PlaybackChromeRoot.tsx:97-105]()).

---

### Discussion Data Flow Diagram

```mermaid
graph LR
    SSE["Server-Sent Events from /api/chat"]
    Sessions["useChatSessions (components/chat/use-chat-sessions.ts)"]
    StreamBuffer["StreamBuffer Text Reveal (lib/buffer/stream-buffer.ts)"]
    RoundtableUI["Roundtable UI (components/roundtable/index.tsx)"]
    ChatAreaUI["ChatArea UI (components/chat/chat-area.tsx)"]
    
    SSE -->|Stream chunks of messages| Sessions
    Sessions -->|Append buffered messages| StreamBuffer
    StreamBuffer -->|Reveal text| RoundtableUI
    StreamBuffer -->|Reveal text| ChatAreaUI
    RoundtableUI -->|User inputs & commands| Sessions
    Sessions -->|POST user messages| SSE
```

Sources:  
[components/chat/use-chat-sessions.ts:5-40](), [components/chat/chat-area.tsx:116-149](), [components/roundtable/index.tsx:156-190](), [lib/buffer/stream-buffer.ts:31-35]()

---

## Interactive Scene Keep-Alive

Interactive scenes that render embedded HTML simulations or widgets require special handling to avoid iframe reloads during classroom mode switches or scene navigation ([components/scene-renderers/InteractiveIframeHost.tsx:140-145]()).

### `InteractiveIframeHost`

`InteractiveIframeHost` is mounted at the root of `Stage`, outside of the mode toggle's animated transition. Keeping the iframe mounted and outside of React remounts preserves user input state and simulation progress even when toggling between playback and editor environments or navigating scenes ([components/scene-renderers/InteractiveIframeHost.tsx:140-145]()).

---

## Classroom Persistence and Hydration

The state and persistence of the classroom are managed by `useStageStore`, which handles storing and loading stage data, scenes, outlines, and generated agent configurations.

### Persistence Highlights

- **Generation Completion Flag**: The `generationComplete` boolean flag indicates whether scene generation has finished. It is saved alongside slide outlines to IndexedDB or server storage, preventing re-generation on reload.

- **Agent Roster Sync**: The generated roster of agents is applied directly to the orchestration agent registry and aligned with UI selection state ([lib/orchestration/registry/store.ts]()).

- **Incremental Saves**: Stage edits are saved incrementally and debounced via utilities like `flushStageSave()` to reduce I/O overhead and prevent data corruption ([components/edit/EditChromeRoot.tsx:101-109](), [lib/store/stage.ts:7]()). Pending changes are tracked and flushed with backoff retry on failure.

#### Persistence Flow Diagram

```mermaid
graph LR
    StageStore["useStageStore (lib/store/stage.ts)"]
    PersistenceLayer["Stage Storage (IndexedDB/PostgreSQL)"]
    AgentRegistry["AgentRegistry (lib/orchestration/registry/store.ts)"]

    StageStore -->|Flush changes persistently| PersistenceLayer
    StageStore -->|Sync generatedAgentConfigs| AgentRegistry
    PersistenceLayer -->|Load stored stage and scenes| StageStore
```

Sources:  
[components/edit/EditChromeRoot.tsx:101-109](), [lib/store/stage.ts:7](), [lib/orchestration/registry/store.ts]()

---

## MAIC Editor (Pro Mode) Toggle and Edit Lock System

`Stage` integrates with the Pro workspace via `useWorkbenchPanelState`, respecting and coordinating the "edit lock" to ensure a consistent and conflict-free editing environment ([components/stage.tsx:100-115]()).

- When hosted inside the Pro workspace pane (`hosted === true`), the `Stage`'s ability to toggle editing mode is disabled and controlled by the pane’s edit lock state that locks editing inflight ([components/stage.tsx:97-115]()).

- The toggle switch to enter Pro Mode fetches the Pro runtime status asynchronously via `/api/agent/runtime` and manages local state flags such as `proRuntime` and `proWorkbenchEntry` ([components/stage.tsx:66-84]()).

- Before flipping modes to edit, the playback root's teardown is awaited to cleanly shut down all playback session resources.

---

## EditChromeRoot and PlaybackChromeRoot Summary

### `EditChromeRoot`

- Provides the full suite of editing tools for classroom content creation ([components/edit/EditChromeRoot.tsx:39-148]()).
- Applies the critical `data-maic-editor="true"` attribute to the document body ([components/edit/EditChromeRoot.tsx:81-86]()).
- Mounts the editor components and docked panels such as slide navigation rails and timeline editors ([components/edit/EditChromeRoot.tsx:130-147]()).

### `PlaybackChromeRoot`

- Owns all playback and autonomous-mode UI chrome ([components/edit/PlaybackChromeRoot.tsx:130-148]()).
- Runs the `PlaybackEngine` state machine for lecture and discussion playback.
- Coordinates the `ChatArea` component and discussion session management ([components/edit/PlaybackChromeRoot.tsx:49-50]()).
- Handles interactive element picking and manages references to slide elements for QA queries ([components/edit/PlaybackChromeRoot.tsx:64-89]()).

The `Stage` component maintains a `ref` handle to `PlaybackChromeRoot` (`PlaybackChromeRootHandle`) to trigger synchronous teardown during mode switches ([components/edit/PlaybackChromeRoot.tsx:97-105]()).

---

## Summary

The `Stage` component is central to OpenMAIC's classroom UI, bridging high-level state and mode switching with detailed playback and editing chrome roots. It ensures seamless coordination across scene switching, multi-agent discussion sessions, presentation playback, and content editing pipelines. It respects Pro workspace hosting locks and preserves interactive iframe state efficiently.

---

# Summary Diagram: Natural Language → Code Entities Map

```mermaid
graph TD
  StageComponent["Stage (components/stage.tsx)"]
  ModeStore["useStageStore (lib/store/stage.ts)"]
  ProWorkspaceState["useWorkbenchPanelState (lib/workbench/panel-context.ts)"]

  EditRoot["EditChromeRoot (components/edit/EditChromeRoot.tsx)"]
  PlaybackRoot["PlaybackChromeRoot (components/edit/PlaybackChromeRoot.tsx)"]
  InteractiveHost["InteractiveIframeHost (components/scene-renderers/InteractiveIframeHost.tsx)"]

  PlaybackRoot --> PlaybackEngine["PlaybackEngine (lib/playback/index.ts)"]
  PlaybackRoot --> ChatArea["ChatArea (components/chat/chat-area.tsx)"]
  PlaybackRoot --> Roundtable["Roundtable (components/roundtable/index.tsx)"]

  ChatArea --> UseChatSessions["useChatSessions (components/chat/use-chat-sessions.ts)"]
  UseChatSessions --> SSEStream["SSE Stream /api/chat"]
  PlaybackEngine --> TTSPlayback["TTS Audio Player"]
  Roundtable --> AudioRecorder["useAudioRecorder (lib/hooks/use-audio-recorder.ts)"]

  ModeStore --> AgentRegistry["AgentRegistry (lib/orchestration/registry/store.ts)"]

  StageComponent --> ModeStore
  StageComponent --> ProWorkspaceState

  StageComponent --> EditRoot
  StageComponent --> PlaybackRoot
  StageComponent --> InteractiveHost
```

Sources:  
[components/stage.tsx:52-140](), [components/edit/PlaybackChromeRoot.tsx:40-51](), [components/chat/use-chat-sessions.ts:5-40](), [components/chat/chat-area.tsx:116-149](), [components/roundtable/index.tsx:24](), [lib/store/stage.ts](), [lib/orchestration/registry/store.ts](), [components/scene-renderers/InteractiveIframeHost.tsx:145-155]()

---

# Key Functions and Classes Summary

| Name | Role | Location |
|---|---|---|
| `Stage` | Main orchestrator for scene switching, mode toggle, and chrome root dispatch | components/stage.tsx |
| `EditChromeRoot` | Editor mode root; editing surface and tools | components/edit/EditChromeRoot.tsx |
| `PlaybackChromeRoot` | Playback mode root; playback engine, chat, roundtable | components/edit/PlaybackChromeRoot.tsx |
| `InteractiveIframeHost` | Host iframe for interactive simulations, preserved across mode switches | components/scene-renderers/InteractiveIframeHost.tsx |
| `useStageStore` | Zustand store for managing classroom state, scenes, agents, mode | lib/store/stage.ts |
| `useChatSessions` | Hook managing chat session lifecycle and SSE interaction for discussions | components/chat/use-chat-sessions.ts |
| `PlaybackEngine` | Engine executing timed playback actions (TTS, spotlight, whiteboard) | lib/playback/index.ts |
| `Roundtable` | Participant and discussion panel UI with voice input support | components/roundtable/index.tsx |

---

# Edit Mode Locking System

- When the classroom is hosted inside the workspace, the pane's edit lock (`editPinned`) is read by `Stage` ([components/stage.tsx:113]()).
- Edit mode can be forcibly locked or unlocked externally by the workspace panel.
- `Stage` component disables mode toggles and Pro mode entry accordingly, ensuring controlled editing state.

---

# Conclusion

The `Stage` component is a vital "root of roots" that integrates the complex interactive and editing experiences of OpenMAIC classrooms. It mediates:

- Scene & mode switching with safe teardown and preload lifecycles
- Multi-agent discussion management via chat sessions and roundtable UI
- Playback controls with tight resource lifecycles (SSE, TTS, actions)
- Embedding of interactive simulations that survive UI transitions
- Coordination of Pro Mode editing with external workspace locks

This ensures a robust, user-friendly, and extensible interactive classroom platform.

---

Sources:  
[components/stage.tsx:52-140](), [components/edit/PlaybackChromeRoot.tsx:97-105](), [components/chat/use-chat-sessions.ts:5-40](), [components/chat/chat-area.tsx:116-149](), [components/roundtable/index.tsx:156-190](), [lib/store/stage.ts]()

---

# Page: Canvas Area & Slide Rendering

# Canvas Area & Slide Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/edit/surfaces/slide/slide-edit-session.ts](components/edit/surfaces/slide/slide-edit-session.ts)
- [components/edit/surfaces/slide/use-slide-surface.ts](components/edit/surfaces/slide/use-slide-surface.ts)
- [components/slide-renderer/Editor/Canvas/index.tsx](components/slide-renderer/Editor/Canvas/index.tsx)
- [components/slide-renderer/components/element/ChartElement/Chart.tsx](components/slide-renderer/components/element/ChartElement/Chart.tsx)
- [components/slide-renderer/components/element/ChartElement/chartOption.ts](components/slide-renderer/components/element/ChartElement/chartOption.ts)
- [components/slide-renderer/components/element/ShapeElement/index.tsx](components/slide-renderer/components/element/ShapeElement/index.tsx)
- [components/slide-renderer/components/element/TableElement/StaticTable.tsx](components/slide-renderer/components/element/TableElement/StaticTable.tsx)
- [components/slide-renderer/components/element/TableElement/tableUtils.ts](components/slide-renderer/components/element/TableElement/tableUtils.ts)
- [components/slide-renderer/components/element/TextElement/BaseTextElement.tsx](components/slide-renderer/components/element/TextElement/BaseTextElement.tsx)
- [components/slide-renderer/components/element/TextElement/index.tsx](components/slide-renderer/components/element/TextElement/index.tsx)
- [e2e/tests/legacy-shape-label-insets.spec.ts](e2e/tests/legacy-shape-label-insets.spec.ts)
- [e2e/tests/table-playback-clipping-1365.spec.ts](e2e/tests/table-playback-clipping-1365.spec.ts)
- [lib/contexts/scene-context.tsx](lib/contexts/scene-context.tsx)
- [lib/hooks/use-canvas-operations.ts](lib/hooks/use-canvas-operations.ts)
- [lib/prosemirror/plugins/keymap.ts](lib/prosemirror/plugins/keymap.ts)
- [lib/prosemirror/schema/nodes.ts](lib/prosemirror/schema/nodes.ts)
- [lib/prosemirror/utils.ts](lib/prosemirror/utils.ts)
- [lib/sanitize/inline-math.ts](lib/sanitize/inline-math.ts)
- [lib/sanitize/scene-content.ts](lib/sanitize/scene-content.ts)
- [lib/server/sanitize-scene-content.ts](lib/server/sanitize-scene-content.ts)
- [lib/standalone-player/chart-animation.ts](lib/standalone-player/chart-animation.ts)
- [lib/store/stage.ts](lib/store/stage.ts)
- [lib/workbench/stage-freshness.ts](lib/workbench/stage-freshness.ts)
- [lib/workbench/use-workbench-session.ts](lib/workbench/use-workbench-session.ts)
- [packages/@openmaic/renderer/src/elements/chart/Chart.tsx](packages/@openmaic/renderer/src/elements/chart/Chart.tsx)
- [packages/@openmaic/renderer/src/elements/chart/chartOption.ts](packages/@openmaic/renderer/src/elements/chart/chartOption.ts)
- [packages/@openmaic/renderer/src/elements/chart/chartRuntime.ts](packages/@openmaic/renderer/src/elements/chart/chartRuntime.ts)
- [packages/@openmaic/renderer/src/elements/chart/clipRepaint.ts](packages/@openmaic/renderer/src/elements/chart/clipRepaint.ts)
- [packages/@openmaic/renderer/src/elements/table/StaticTable.tsx](packages/@openmaic/renderer/src/elements/table/StaticTable.tsx)
- [packages/@openmaic/renderer/test/elements/chart/Chart.test.tsx](packages/@openmaic/renderer/test/elements/chart/Chart.test.tsx)
- [packages/@openmaic/renderer/test/elements/chart/clipRepaint.test.ts](packages/@openmaic/renderer/test/elements/chart/clipRepaint.test.ts)
- [skills/agent-runtime/slide-dsl/SKILL.md](skills/agent-runtime/slide-dsl/SKILL.md)
- [tests/edit/slide-edit-session-remote-change.test.ts](tests/edit/slide-edit-session-remote-change.test.ts)
- [tests/edit/slide-text-measurement-save.test.ts](tests/edit/slide-text-measurement-save.test.ts)
- [tests/edit/text-empty-cleanup.test.ts](tests/edit/text-empty-cleanup.test.ts)
- [tests/prosemirror/legacy-text-insets.test.ts](tests/prosemirror/legacy-text-insets.test.ts)
- [tests/server/sanitize-scene-content.test.ts](tests/server/sanitize-scene-content.test.ts)
- [tests/slide-renderer/chart-layout.test.ts](tests/slide-renderer/chart-layout.test.ts)
- [tests/slide-renderer/chart-option-axis-labels.test.ts](tests/slide-renderer/chart-option-axis-labels.test.ts)
- [tests/slide-renderer/edit-elements-render-contract.test.ts](tests/slide-renderer/edit-elements-render-contract.test.ts)
- [tests/slide-renderer/table-utils.test.ts](tests/slide-renderer/table-utils.test.ts)
- [tests/workbench/stage-freshness-sync.test.ts](tests/workbench/stage-freshness-sync.test.ts)
- [tests/workbench/stage-freshness-unsaved-edits.test.ts](tests/workbench/stage-freshness-unsaved-edits.test.ts)
- [tests/workbench/stage-freshness-whole-document-save.test.ts](tests/workbench/stage-freshness-whole-document-save.test.ts)

</details>



The **Canvas Area** is the core visual container within OpenMAIC's classroom user interface, responsible for rendering educational slides and interactive scene content. It coordinates the display of slide elements, handles visual effects such as laser pointers and spotlights, integrates with the whiteboard system, and supports both playback and editing scenarios. This page provides a comprehensive technical overview of the canvas rendering architecture, element types, style configurations, ProseMirror rich-text editing integration, and inline math handling.

---

## Component Architecture

OpenMAIC separates the concerns of read-only presentation and interactive editing through distinct packages and component sets:
- The `@openmaic/renderer` package provides read-only slide rendering components.
- The `@openmaic/editor` package builds on top of the renderer to deliver canvas editing surfaces with drag-resize-rotate gestures and rich-text editing.

### Core Rendering: `SlideCanvas`

At the heart of slide rendering is the `SlideCanvas` component from the `@openmaic/renderer` package. It accepts a fully-described slide object conforming to DSL schemas and composes it into a visually-scaled DOM tree with one child per element. `SlideCanvas` is typically wrapped in an auto-sizing container to fit the slide viewport based on container dimensions and slide metadata such as viewport size and aspect ratio.

### Element Rendering and Routing

Slides are composed of various element types including text, images, videos, shapes, charts, tables, code blocks, and math formulas. Each element type has a dedicated React subcomponent:
- `BaseTextElement` handles rich text rendering [components/slide-renderer/components/element/TextElement/index.tsx:29-45]().
- `BaseShapeElement` renders vector shapes with optional text labels.
- `BaseImageElement` and `BaseVideoElement` encapsulate media rendering with hooks for externally resolved sources.
- `BaseChartElement` renders chart visuals using Apache ECharts.
- `StaticTable` provides a static table renderer supporting theming and cell layout.
- `BaseCodeElement` renders syntax-highlighted code blocks.

The `SlideElement` component acts as a type router, selecting the proper renderer for each element in a slide.

#### Diagram: Slide Renderer Data Flow Architecture

```mermaid
graph TD
    "DSLSlide"["DSL:Slide Object"] -->|"Scene Content"| "SlideCanvas"["SlideCanvas<br/>(packages/@openmaic/renderer/src/SlideCanvas.tsx)"]
    "SlideCanvas" -->|"Element Routing"| "SlideElement"["SlideElement<br/>(packages/@openmaic/renderer/src/SlideElement.tsx)"]
    
    "SlideElement" -->|"type: text"| "BaseTextElement"["TextElement<br/>(components/slide-renderer/components/element/TextElement/index.tsx)"]
    "SlideElement" -->|"type: shape"| "BaseShapeElement"["BaseShapeElement<br/>(components/slide-renderer/components/element/ShapeElement/index.tsx)"]
    "SlideElement" -->|"type: image"| "BaseImageElement"["BaseImageElement<br/>(components/slide-renderer/components/element/ImageElement/index.tsx)"]
    "SlideElement" -->|"type: video"| "BaseVideoElement"["BaseVideoElement<br/>(components/slide-renderer/components/element/VideoElement/BaseVideoElement.tsx)"]
    "SlideElement" -->|"type: chart"| "BaseChartElement"["BaseChartElement<br/>(components/slide-renderer/components/element/ChartElement/Chart.tsx)"]
    "SlideElement" -->|"type: table"| "StaticTable"["StaticTable<br/>(components/slide-renderer/components/element/TableElement/StaticTable.tsx)"]
    "SlideElement" -->|"type: code"| "BaseCodeElement"["BaseCodeElement<br/>(components/slide-renderer/components/element/CodeElement/BaseCodeElement.tsx)"]

    subgraph "Style & Config"
        "SLIDE_RENDERER_STYLES"["SLIDE_RENDERER_STYLES<br/>(packages/@openmaic/renderer/src/styles.ts)"]
    end
    "SLIDE_RENDERER_STYLES" -.-> "SlideCanvas"
```

**Sources:** [packages/@openmaic/renderer/package.json:1-27](), [packages/@openmaic/renderer/src/styles.ts:11-66](), [components/slide-renderer/components/element/TextElement/index.tsx:29-45](), [components/slide-renderer/components/element/TableElement/StaticTable.tsx:16-158]()

---

## Visual Element Types & Inline Math Handling

This section details key visual element types rendered in the canvas area, focusing on their implementation and mathematical rendering support.

### Text Element & ProseMirror Integration

- The `TextElement` and `BaseTextElement` components render rich text stored as HTML. They apply styling consistent with the ProseMirror editor.
- Automatic height adjustment is monitored via `ResizeObserver` callbacks (`updateTextElementHeight`), caching real dimensions and committing measurement updates through `useSlideEditSession` [components/slide-renderer/components/element/TextElement/index.tsx:85-125](), [components/edit/surfaces/slide/slide-edit-session.ts:157-159]().
- Empty text cleanup logic automatically removes text boxes that contain no text and lack visible fills, outlines, or shadows when the user leaves the element [components/slide-renderer/components/element/TextElement/index.tsx:148-175]().

### Inline Math Handling

- Mathematical expressions embedded within text and slide elements are sanitized and parsed via utilities in `lib/sanitize/inline-math.ts`.
- LaTeX syntax expressions (such as `$math$`) are transformed into rendered math nodes or MathML structures compatible with the `@openmaic/renderer` package and PowerPoint OMML exporters.

### Shape, Chart, Table, Code, and Video Elements

- **Shape Element**: `BaseShapeElement` renders scalable vector shapes with preserved empty fill transparency and text label layouts [components/slide-renderer/components/element/ShapeElement/index.tsx:1-50]().
- **Chart Element**: `BaseChartElement` maps DSL chart configurations to Apache ECharts options using helper functions like `getChartOption` [components/slide-renderer/components/element/ChartElement/chartOption.ts:1-100]().
- **Table Element**: `StaticTable` handles cell layout, theme colors, padding, and geometry computation for tabular data [components/slide-renderer/components/element/TableElement/StaticTable.tsx:1-120]().
- **Code Element**: `BaseCodeElement` uses `shiki` for syntax highlighting and implements a typing reveal animation using clip-paths [components/slide-renderer/components/element/CodeElement/BaseCodeElement.tsx:1-194]().
- **Video Element**: `BaseVideoElement` responds exclusively to explicit `play_video` actions from the canvas store, managing media loading states and avoiding browser autoplay restrictions [components/slide-renderer/components/element/VideoElement/BaseVideoElement.tsx:1-164]().

**Sources:** [components/slide-renderer/components/element/TextElement/index.tsx:29-175](), [lib/sanitize/inline-math.ts:1-50](), [components/slide-renderer/components/element/TableElement/StaticTable.tsx:1-120]()

---

## State Management and Editing Sessions

The editing workflow is governed by `useSlideEditSession`, which coordinates interactions between the editor canvas and the `useStageStore` backend [components/edit/surfaces/slide/slide-edit-session.ts:12-46]().

- **Transactions**: Changes are expressed as `EditorTransaction` objects containing discrete `EditorOperation` items (`applyOp`, `applyTransaction`) [components/edit/surfaces/slide/slide-edit-session.ts:28-33]().
- **Course Timeline Integration**: Commits are routed through `commitCourseEdit` to support undo/redo stacks across the course timeline [components/edit/surfaces/slide/slide-edit-session.ts:108-110]().
- **Measurements vs Edits**: Canvas height auto-measurements are committed separately via `commitMeasurement` so that pure layout adjustments do not trigger spurious undo steps or dirty save flags unless accompanied by user edits [components/edit/surfaces/slide/slide-edit-session.ts:41-43]().

#### Diagram: Natural Language Space to Code Entity Space (Canvas Editing & Stage Storage)

```mermaid
graph TD
    "UserEditGesture"["User Editing Action"] -->|"Dispatches Op"| "useSlideEditSession"["useSlideEditSession<br/>(components/edit/surfaces/slide/slide-edit-session.ts)"]
    "useSlideEditSession" -->|"Applies Transaction"| "applyEditorTransaction"["applyEditorTransaction<br/>(@openmaic/editor/core)"]
    "applyEditorTransaction" -->|"Updates Content"| "useStageStore"["useStageStore<br/>(lib/store/stage.ts)"]
    "useStageStore" -->|"Schedules Save"| "saveStageDataIncremental"["saveStageDataIncremental<br/>(lib/utils/stage-storage.ts)"]

    subgraph "Editing Domain"
        "useSlideEditSession"
        "applyEditorTransaction"
    end

    subgraph "Persistence Domain"
        "useStageStore"
        "saveStageDataIncremental"
    end
```

**Sources:** [components/edit/surfaces/slide/slide-edit-session.ts:12-163](), [lib/store/stage.ts:150-173]()

---

## Summary and Data Flow

The canvas area feeds slide data from the DSL into `SlideCanvas`, which routes each element to its specialized renderer. Edits and text input are handled via ProseMirror rich text integration and the `useSlideEditSession` store, ensuring synchronization with the global stage store and asynchronous persistence pipelines.

#### Diagram: Component and Code Entity Mapping

```mermaid
graph TD
    NL1["Canvas Area Visual Container"] -->|Implemented by| SlideCanvas["SlideCanvas<br/>(packages/@openmaic/renderer/src/SlideCanvas.tsx)"]
    NL2["Slide Element Type Router"] -->|Routes to| SlideElement["SlideElement<br/>(packages/@openmaic/renderer/src/SlideElement.tsx)"]
    NL3["Rich Text Editor Integration"] -->|Managed by| TextElement["TextElement<br/>(components/slide-renderer/components/element/TextElement/index.tsx)"]
    NL4["Edit Session & Transactions"] -->|Coordinated by| useSlideEditSession["useSlideEditSession<br/>(components/edit/surfaces/slide/slide-edit-session.ts)"]
    NL5["Inline Math & Sanitation"] -->|Processed by| InlineMath["inline-math.ts<br/>(lib/sanitize/inline-math.ts)"]

    subgraph "Renderer Package"
      SlideCanvas
      SlideElement
    end

    subgraph "Component Layer"
      TextElement
      InlineMath
    end

    subgraph "State & Session Layer"
      useSlideEditSession
    end
```

**Sources:** [packages/@openmaic/renderer/src/SlideCanvas.tsx:1-50](), [components/slide-renderer/components/element/TextElement/index.tsx:29-45](), [components/edit/surfaces/slide/slide-edit-session.ts:12-46](), [lib/sanitize/inline-math.ts:1-30]()

---

# Page: Whiteboard System

# Whiteboard System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/chat/inline-action-tag.tsx](components/chat/inline-action-tag.tsx)
- [components/slide-renderer/Editor/ScreenElement.tsx](components/slide-renderer/Editor/ScreenElement.tsx)
- [components/slide-renderer/components/element/CodeElement/BaseCodeElement.tsx](components/slide-renderer/components/element/CodeElement/BaseCodeElement.tsx)
- [components/whiteboard/index.tsx](components/whiteboard/index.tsx)
- [components/whiteboard/whiteboard-canvas.tsx](components/whiteboard/whiteboard-canvas.tsx)
- [components/whiteboard/whiteboard-history.tsx](components/whiteboard/whiteboard-history.tsx)
- [e2e/tests/whiteboard-selection-clear.spec.ts](e2e/tests/whiteboard-selection-clear.spec.ts)
- [lib/api/stage-api-whiteboard.ts](lib/api/stage-api-whiteboard.ts)
- [lib/i18n/index.ts](lib/i18n/index.ts)
- [lib/runtime/payload-validators.ts](lib/runtime/payload-validators.ts)
- [lib/store/whiteboard-history.ts](lib/store/whiteboard-history.ts)
- [lib/whiteboard/runtime/fold.ts](lib/whiteboard/runtime/fold.ts)
- [lib/whiteboard/runtime/legacy-import.ts](lib/whiteboard/runtime/legacy-import.ts)
- [lib/whiteboard/runtime/store.ts](lib/whiteboard/runtime/store.ts)
- [lib/whiteboard/runtime/types.ts](lib/whiteboard/runtime/types.ts)
- [lib/whiteboard/runtime/validate.ts](lib/whiteboard/runtime/validate.ts)
- [lib/whiteboard/viewport.ts](lib/whiteboard/viewport.ts)
- [tests/action/engine-code-edit.test.ts](tests/action/engine-code-edit.test.ts)
- [tests/components/whiteboard-canvas-selection.test.ts](tests/components/whiteboard-canvas-selection.test.ts)
- [tests/lib/whiteboard/legacy-import.test.ts](tests/lib/whiteboard/legacy-import.test.ts)
- [tests/lib/whiteboard/runtime-contract.test.ts](tests/lib/whiteboard/runtime-contract.test.ts)
- [tests/lib/whiteboard/runtime-store.test.ts](tests/lib/whiteboard/runtime-store.test.ts)
- [tests/lib/whiteboard/viewport.test.ts](tests/lib/whiteboard/viewport.test.ts)
- [tests/runtime/whiteboard-payload-wiring.test.ts](tests/runtime/whiteboard-payload-wiring.test.ts)
- [tests/store/stage-api-persistence.test.ts](tests/store/stage-api-persistence.test.ts)

</details>



The Whiteboard System provides a collaborative SVG-based drawing surface integrated as an overlay on the classroom canvas within OpenMAIC. It supports real-time drawing, LaTeX formula rendering, code editing, agent-driven interactions, and runtime validations, enabling a seamless interactive whiteboard experience for educators, learners, and AI agents.

---

## Purpose and Scope

This page explains in technical detail the implementation and design of the whiteboard system in OpenMAIC, covering the following areas:

- **SVG-based Rendering and Animation:** How whiteboard elements are rendered, animated, and panned/zoomed with user input [components/whiteboard/whiteboard-canvas.tsx:42-111]().
- **Whiteboard Runtime Model:** The sequence-based folding of runtime operations to maintain whiteboard state with integrity and synchronization [lib/whiteboard/runtime/fold.ts:170-181]().
- **Drawing and Formula Support:** Representation and handling of text, shapes, lines, LaTeX formulas, and code elements [components/slide-renderer/Editor/ScreenElement.tsx:26-84]().
- **Agent Interactions:** How AI agents manipulate whiteboard content, including code edits and visibility controls.
- **History and Snapshot Management:** Capturing, storing, and restoring whiteboard states for undo, redo, and replay [components/whiteboard/whiteboard-history.tsx:24-96]().
- **User Interaction Mechanics:** Pointer handling, zooming, panning, and reset view features, including animated transitions [components/whiteboard/whiteboard-canvas.tsx:120-192]().

Sources: [components/whiteboard/whiteboard-canvas.tsx:42-192](), [lib/whiteboard/runtime/fold.ts:170-181](), [components/slide-renderer/Editor/ScreenElement.tsx:26-84](), [components/whiteboard/whiteboard-history.tsx:24-96]()

---

## System Architecture

The whiteboard is implemented primarily as a React overlay component that renders and manages whiteboard elements via SVG/HTML with extensive animation support using Framer Motion. It coordinates state between React stores and the persistent runtime store, supporting both user-driven manipulation and programmatic mutations by agents.

### Component and Data Flow

```mermaid
graph TB
    subgraph "Natural_Language_Space_UI"
        Stage["Stage Component"]
        WB["Whiteboard overlay <br/>components/whiteboard/index.tsx"]
        Canvas["InteractiveWhiteboardCanvas <br/>components/whiteboard/whiteboard-canvas.tsx"]
        HistoryPanel["WhiteboardHistory <br/>components/whiteboard/whiteboard-history.tsx"]
    end
    
    subgraph "Code_Space_State_Stores"
        StageStore["useStageStore <br/>lib/store/stage.ts"]
        CanvasStore["useCanvasStore <br/>lib/store/canvas.ts"]
        HistoryStore["useWhiteboardHistoryStore <br/>lib/store/whiteboard-history.ts"]
    end
    
    subgraph "Code_Space_Runtime_Persistence"
        WRS["WhiteboardRuntimeService <br/>lib/whiteboard/runtime/store.ts"]
        RuntimeStore["BrowserRuntimeStore <br/>@openmaic/storage"]
        Validator["validateWhiteboardRuntimePayload <br/>lib/whiteboard/runtime/validate.ts"]
    end
    
    Stage -->|controls isOpen| WB
    WB -->|renders whiteboard elements| Canvas
    WB -->|shows snapshots| HistoryPanel
    
    Canvas -->|reads elements| StageStore
    Canvas -->|updates pan/zoom| CanvasStore
    
    WRS -->|appends operations| RuntimeStore
    RuntimeStore -->|validates payload| Validator
    WRS -->|folds operations into state| StageStore
    
    WB -->|pushes snapshots for history| HistoryStore
    HistoryPanel -->|restores snapshots via service| WRS
```

*Diagram of UI components and backend store interaction showing flow from user interaction to storage and validation.*

Sources: [components/whiteboard/index.tsx:33-115](), [components/whiteboard/whiteboard-canvas.tsx:104-177]()

---

## Whiteboard Runtime & Persistence Model

The whiteboard maintains its definitive state through a **runtime log** of whiteboard operations. These operations are appended as immutable payloads to a `RuntimeStore` session scoped by stage and learner [tests/lib/whiteboard/runtime-store.test.ts:135-153]().

### Operation Types

The runtime operations supported are as follows (all defined in `lib/whiteboard/runtime/types.ts`):

| Operation Kind                 | Description                                      | Code Entity                              |
|-------------------------------|------------------------------------------------|----------------------------------------|
| `legacy_snapshot_imported`    | Imports an entire legacy whiteboard snapshot   | `LegacySnapshotImportedOperation`      |
| `element_added`               | Adds a new whiteboard element (text, shapes...)| `WhiteboardElementAddedOperation`      |
| `element_deleted`             | Deletes an element by ID                        | `WhiteboardElementDeletedOperation`    |
| `elements_cleared`            | Clears all elements                             | `WhiteboardElementsClearedOperation`   |
| `code_lines_edited`           | Edits lines within code elements                | `WhiteboardCodeLinesEditedOperation`   |

The whiteboard state is obtained by **folding** all recorded operations in sequence, applying each to produce the latest canonical state [lib/whiteboard/runtime/fold.ts:170-181]().

### Folding and Validation Pipeline

```mermaid
graph LR
    subgraph "Input"
        OpPayload["Operation Payload"]
    end
    
    subgraph "Processing"
        Validator["assertWhiteboardRuntimePayload <br/>lib/whiteboard/runtime/validate.ts"]
        ApplyOp["applyWhiteboardRuntimeOperation <br/>lib/whiteboard/runtime/fold.ts"]
        FoldOp["foldWhiteboardRuntimeRecords <br/>lib/whiteboard/runtime/fold.ts"]
    end
    
    OpPayload --> Validator
    Validator -->|valid| ApplyOp
    ApplyOp --> FoldOp
```

- Each incoming operation payload is validated against strict JSON schema reflecting the DSL. This ensures only canonical whiteboard elements and well-formed operations are admitted [lib/whiteboard/runtime/validate.ts:174-199]().
- Operations include unique `operationId`s used to detect duplicates and conflicts, facilitating **idempotency**.
- Folding applies each operation in order, ensuring consistent and reproducible state [lib/whiteboard/runtime/fold.ts:170-181]().
- A normalized viewport aspect ratio maintains correct sheet projection (usually 9:16 height/width) [lib/whiteboard/runtime/fold.ts:60-65]().

Sources: [lib/whiteboard/runtime/fold.ts:51-181](), [lib/whiteboard/runtime/validate.ts:174-199]()

---

## Agent Interaction (Pi Chat Tools)

OpenMAIC AI agents interact with the whiteboard via a specialized **native whiteboard skill** exposed in the Pi chat runtime. This layer enforces visibility coordination and operation sequencing to maintain UI state coherence.

Key details:

- Agents must invoke a `wb_open` tool to make the whiteboard visible before performing mutations.
- `wb_read` tool reads the current board state along with the `expectedLastSeq` for mutation consistency.
- `wb_edit_code` tool supports granular code line editing: inserting before/after, deleting lines, and replacing lines [tests/lib/whiteboard/runtime-contract.test.ts:196-226]().
- All agent operations include sequence tracking to ensure no conflicting updates.

Sources: [tests/lib/whiteboard/runtime-contract.test.ts:196-226]()

---

## Component Structure and Behavior

### Whiteboard Container (`Whiteboard` Component)

- Main overlay component that shows/hides the whiteboard UI with smooth opacity and scale animation using `AnimatePresence` and `motion.div` [components/whiteboard/index.tsx:120-142]().
- Includes a header with control buttons to:
  - Clear all whiteboard elements with a visual cascade animation [components/whiteboard/index.tsx:89-115]().
  - Toggle historical snapshots view for undo/redo [components/whiteboard/whiteboard-history.tsx:24-30]().
  - Reset the pan/zoom view to default [components/whiteboard/whiteboard-canvas.tsx:164-168]().
- Uses `useStageStore` to track current scene and `useCanvasStore` for whiteboard clearing state [components/whiteboard/index.tsx:45-46]().
- Calls runtime service APIs via `createStageAPI` to delete elements and manage persistence [components/whiteboard/index.tsx:87-106]().
- Animations include staggered element fade-out and rotation during clears [components/whiteboard/whiteboard-canvas.tsx:53-54]().

Sources: [components/whiteboard/index.tsx:45-142](), [components/whiteboard/whiteboard-canvas.tsx:53-54](), [components/whiteboard/whiteboard-history.tsx:24-30]()

---

### Interactive Canvas (`InteractiveWhiteboardCanvas`)

Responsible for rendering whiteboard elements with pan/zoom controls and animations [components/whiteboard/whiteboard-canvas.tsx:120-137]().

#### Pan and Zoom State

- Maintains internal `viewZoom`, `panX`, and `panY` states to enable navigation [components/whiteboard/whiteboard-canvas.tsx:138-140]().
- Pan motion is clamped using a zoom-aware bounding function (`clampPan`) ensuring the canvas never pans completely out of sight [components/whiteboard/whiteboard-canvas.tsx:151-162]().
- Zoom changes (wheel events) maintain the focus under the cursor by adjusting pan accordingly.
- Pan is implemented with pointer capture, tracking pointer down, move, and up events [components/whiteboard/whiteboard-canvas.tsx:200-213]().

#### Element Rendering

- Renders each element (`PPTElement`) inside a memoized `AnimatedElement` which prevents unnecessary rerenders during panning because elements themselves don't need to re-layout [components/whiteboard/whiteboard-canvas.tsx:42-118]().
- Uses Framer Motion for:
  - Entry animations (fade, scale, blur in) [components/whiteboard/whiteboard-canvas.tsx:60-60]().
  - Exit animations with cascading delays and rotations [components/whiteboard/whiteboard-canvas.tsx:53-74]().
- Supports `isClearing` prop to animate cascade removal when board is cleared [components/whiteboard/whiteboard-canvas.tsx:36-54]().

#### View Reset

- Provides a `resetView` method exposed via `useImperativeHandle` to smoothly reset pan and zoom [components/whiteboard/whiteboard-canvas.tsx:186-192]().

Sources: [components/whiteboard/whiteboard-canvas.tsx:42-213]()

---

## Whiteboard Elements and Drawing Operations

- Elements include types defined in the DSL such as text, shapes, lines, images, LaTeX formulas, and code (`PPTCodeElement`) [tests/components/whiteboard-canvas-selection.test.ts:81-132]().
- LaTeX elements are rendered with formula rendering support on the canvas.
- Drawing operations are implemented through mutation of the whiteboard elements array on the runtime state [lib/whiteboard/runtime/fold.ts:68-86]().
- Code elements allow fine-grained line-level operations (insert, delete, replace lines) [lib/whiteboard/runtime/fold.ts:138-159]().

Sources: [tests/components/whiteboard-canvas-selection.test.ts:81-132](), [lib/whiteboard/runtime/fold.ts:68-159]()

---

## History & Snapshot Management

- Whiteboard history is stored in-memory using the Zustand store `useWhiteboardHistoryStore` [lib/store/whiteboard-history.ts:1-20]().
- Snapshots of whiteboard elements are taken before destructive operations such as clear [components/whiteboard/index.tsx:93-96]().
- Snapshots are deep cloned and deduplicated based on element fingerprints to avoid redundant history entries.
- Users can view and restore these snapshots, which calls back into the runtime service to restore the whiteboard state [components/whiteboard/whiteboard-history.tsx:46-96]().
- History is limited to the most recent 20 snapshots for performance and memory reasons [lib/store/whiteboard-history.ts:1-20]().

Sources: [components/whiteboard/index.tsx:93-96](), [components/whiteboard/whiteboard-history.tsx:46-96](), [lib/store/whiteboard-history.ts:1-20]()

---

## User Interaction Patterns

### Panning and Zooming

- Zoom controlled via mouse wheel with scale clamped between 0.2 and 5.
- Zoom origin is the mouse cursor position; pan is adjusted to maintain position relative to zoom.
- Panning uses pointer drag with pointer capture to track movement across the canvas [components/whiteboard/whiteboard-canvas.tsx:200-213]().
- Reset view restores zoom to 1 and pan to 0 [components/whiteboard/whiteboard-canvas.tsx:166-170]().

### Animated Clear

- On clear, sets a clearing flag in the canvas store [components/whiteboard/index.tsx:99-99]().
- Elements animate exit with a cascade effect; delay increases with index and elements rotate alternately [components/whiteboard/whiteboard-canvas.tsx:53-54]().
- After animation duration (max 1400ms), elements are deleted from the runtime store [components/whiteboard/index.tsx:102-106]().

Sources: [components/whiteboard/index.tsx:99-106](), [components/whiteboard/whiteboard-canvas.tsx:53-54](), [components/whiteboard/whiteboard-canvas.tsx:200-213]()

---

# Summary Table: Key Files and Responsibilities

| File Path                                      | Responsibility                                    |
| ----------------------------------------------| ------------------------------------------------ |
| `components/whiteboard/index.tsx`              | Whiteboard container, UI controls, clear logic  |
| `components/whiteboard/whiteboard-canvas.tsx` | SVG canvas rendering, pan/zoom, animation logic |
| `lib/whiteboard/runtime/store.ts`              | Runtime service managing folding, appending ops |
| `lib/whiteboard/runtime/fold.ts`                | Code to fold operations into canonical state    |
| `lib/whiteboard/runtime/validate.ts`            | Runtime payload validation and schema checks     |
| `components/whiteboard/whiteboard-history.tsx` | Snapshot history UI and restore                  |

Sources: [components/whiteboard/index.tsx:33-115](), [components/whiteboard/whiteboard-canvas.tsx:120-192](), [lib/whiteboard/runtime/fold.ts:51-168](), [lib/whiteboard/runtime/validate.ts:174-199](), [components/whiteboard/whiteboard-history.tsx:24-96]()

---

# Additional Diagrams

### System Names to Code Entity: Whiteboard Components and State Stores

```mermaid
graph TD
    WhiteboardNew["Whiteboard <br/>components/whiteboard/index.tsx"]
    CanvasNew["InteractiveWhiteboardCanvas <br/>components/whiteboard/whiteboard-canvas.tsx"]
    HistoryNew["WhiteboardHistory <br/>components/whiteboard/whiteboard-history.tsx"]

    StageStore["useStageStore <br/>lib/store/stage.ts"]
    CanvasStore["useCanvasStore <br/>lib/store/canvas.ts"]
    HistoryStore["useWhiteboardHistoryStore <br/>lib/store/whiteboard-history.ts"]

    WhiteboardNew --> CanvasNew
    WhiteboardNew --> HistoryNew
    CanvasNew --> StageStore
    CanvasNew --> CanvasStore
    WhiteboardNew --> HistoryStore
```

Sources: [components/whiteboard/index.tsx:13-18](), [components/whiteboard/whiteboard-canvas.tsx:14-14](), [components/whiteboard/whiteboard-history.tsx:6-8]()

---

### Natural Language Concepts Bridged to Runtime Persistence Code

```mermaid
graph TD
    AgentOps["Agent Whiteboard Actions"]
    RuntimeOps["Runtime Operations <br/>lib/whiteboard/runtime/types.ts"]
    Validation["validateWhiteboardRuntimePayload <br/>lib/whiteboard/runtime/validate.ts"]
    PersistentStore["BrowserRuntimeStore <br/>@openmaic/storage"]

    AgentOps --"via Pi Tools"--> RuntimeOps
    RuntimeOps --"validated by"--> Validation
    RuntimeOps --"appended to"--> PersistentStore
    PersistentStore --"folded by"--> RuntimeOps
```

Sources: [lib/whiteboard/runtime/types.ts:10-60](), [lib/whiteboard/runtime/validate.ts:174-199]()

---

# Page: Roundtable & Chat Interface

# Roundtable & Test Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.codegraph/.gitignore](.codegraph/.gitignore)
- [components/canvas/canvas-area.tsx](components/canvas/canvas-area.tsx)
- [components/canvas/canvas-toolbar.tsx](components/canvas/canvas-toolbar.tsx)
- [components/chat/chat-area.tsx](components/chat/chat-area.tsx)
- [components/chat/chat-session.tsx](components/chat/chat-session.tsx)
- [components/chat/lecture-notes-view.tsx](components/chat/lecture-notes-view.tsx)
- [components/chat/proactive-card.tsx](components/chat/proactive-card.tsx)
- [components/chat/use-chat-sessions.ts](components/chat/use-chat-sessions.ts)
- [components/roundtable/constants.ts](components/roundtable/constants.ts)
- [components/roundtable/index.tsx](components/roundtable/index.tsx)
- [components/roundtable/presentation-speech-overlay.tsx](components/roundtable/presentation-speech-overlay.tsx)
- [components/settings/agent-settings.tsx](components/settings/agent-settings.tsx)
- [components/stage.tsx](components/stage.tsx)
- [components/ui/avatar-display.tsx](components/ui/avatar-display.tsx)
- [lib/buffer/stream-buffer.ts](lib/buffer/stream-buffer.ts)
- [lib/chat/pi/tools/cue-user.ts](lib/chat/pi/tools/cue-user.ts)
- [lib/choreography/cursor.ts](lib/choreography/cursor.ts)
- [lib/choreography/descriptors/index.ts](lib/choreography/descriptors/index.ts)
- [lib/choreography/descriptors/laser.ts](lib/choreography/descriptors/laser.ts)
- [lib/choreography/descriptors/types.ts](lib/choreography/descriptors/types.ts)
- [lib/choreography/index.ts](lib/choreography/index.ts)
- [lib/choreography/timeline.ts](lib/choreography/timeline.ts)
- [lib/orchestration/summarizers/state-context.ts](lib/orchestration/summarizers/state-context.ts)
- [lib/types/chat.ts](lib/types/chat.ts)
- [tests/chat/chat-session-markup.test.ts](tests/chat/chat-session-markup.test.ts)
- [tests/lib/buffer/stream-buffer.test.ts](tests/lib/buffer/stream-buffer.test.ts)
- [tests/lib/chat/pi/cue-user.test.ts](tests/lib/chat/pi/cue-user.test.ts)
- [tests/lib/chat/use-chat-sessions.test.ts](tests/lib/chat/use-chat-sessions.test.ts)

</details>



The Roundtable & Chat Interface constitutes the visual, interactive layer for multi-agent conversations in OpenMAIC. It provides participant displays, speech bubble rendering, lecture notes, user input controls (text and voice), and proactive cards to facilitate dynamic discussions during classroom playback, autonomous tutoring, or live Q&A sessions.

This UI primarily appears as a panel docked at the bottom or side of the classroom interface and integrates tightly with orchestration, playback, and chat session management subsystems for a seamless multi-agent interaction experience.

This page explains the core implementation, data flows, and key components/classes that implement this UI area.

---

## Component Architecture

The root component for this interface is the `Roundtable` React component `[components/roundtable/index.tsx]()`, which is rendered by `PlaybackChromeRoot` as part of playback mode in the `Stage` component `[components/stage.tsx]()`. The chat history and session state are managed by the `ChatArea` component `[components/chat/chat-area.tsx]`, which relies on the `useChatSessions` hook `[components/chat/use-chat-sessions.ts]()` to coordinate live sessions and data streams.

### Relationship Diagram

```mermaid
graph TB
    Stage["Stage<br/>components/stage.tsx"]
    PlaybackChromeRoot["PlaybackChromeRoot<br/>components/edit/PlaybackChromeRoot.tsx"]
    Roundtable["Roundtable<br/>components/roundtable/index.tsx"]
    ChatArea["ChatArea<br/>components/chat/chat-area.tsx"]
    StreamBuffer["StreamBuffer<br/>lib/buffer/stream-buffer.ts"]
    AgentRegistry["AgentRegistry Store<br/>lib/orchestration/registry/store.ts"]
    SettingsStore["Settings Store<br/>lib/store/settings.ts"]

    Stage -->|"renders"| PlaybackChromeRoot
    PlaybackChromeRoot -->|"renders"| Roundtable
    PlaybackChromeRoot -->|"ref to"| ChatArea
    ChatArea -->|"uses"| StreamBuffer
    Roundtable -->|"reads participants from"| AgentRegistry
    Roundtable -->|"reads audio config"| SettingsStore
    Roundtable -->|"propagates events"| PlaybackChromeRoot
```

**Roles:**
- `Stage` handles edit/playback mode dispatch `[components/stage.tsx:35-51]()`.
- `PlaybackChromeRoot` manages Play mode UI chrome, including the roundtable.
- `Roundtable` shows participants, speech bubbles, and user inputs `[components/roundtable/index.tsx:156-189]()`.
- `ChatArea` controls chat sessions, messages, and lecture notes `[components/chat/chat-area.tsx:61-81]()`.
- `StreamBuffer` plays paced speech/text stream coordinator `[lib/buffer/stream-buffer.ts:4-16]()`.
- `AgentRegistry` holds agent profiles for display and voice.
- `SettingsStore` provides audio and UI preferences `[lib/store/settings.ts]()`.

Sources: `[components/stage.tsx:1-140]()`, `[components/roundtable/index.tsx:1-189]()`, `[components/chat/chat-area.tsx:1-194]`, `[components/chat/use-chat-sessions.ts:1-149]()`

---

## Participant Display & Voice

### Participant Roles & Placement

Participants (`Participant` type) represent the teacher, AI student agents, and the user. The interface places:
- **Teacher** on the left, typically the lecture narrator or instructor.
- **Agents** on the right side, as student discussion participants.
- **User** also on the right for the human learner.

Roles influence avatar styling and voice TTS selection.

### Avatars & Voice Resolution

The `Roundtable` uses the `AvatarDisplay` UI component `[components/ui/avatar-display.tsx]()` to show participant photos/icons. Voice configuration links the participant identity with TTS voice models. The teacher voice is consistently mapped to the global lecture voice for audio coherence.

### Voice Waveform Animation

A `VoiceWaveformBars` component animates vertical bars around user/agent avatars during speech input or output `[components/roundtable/index.tsx:137-154]()`. Each bar animates height and opacity continuously using motion effects for a dynamic indicator.

Sources: `[components/roundtable/index.tsx:30-154]()`, `[components/roundtable/presentation-speech-overlay.tsx:10-119]()`

---

## Speech Bubble System & Lecture Notes

### Presentation Speech Overlay

`PresentationSpeechOverlay` renders the large, optionally collapsible speech bubble shown during lecture or discussion playback `[components/roundtable/presentation-speech-overlay.tsx:16-28]()`:
- Role-based bubble styling (`teacher`, `agent`, or `user`)
- Name and avatar from the participant data
- Dynamic text content from the streaming playback view state
- Loading state for agent speech generation waiting

### Bubble Pill UI

A collapsed bubble pill shows just avatar and name, and clicking it expands to show the full bubble. Play/pause toggles for the speech playback are featured in the pill `[components/roundtable/presentation-speech-overlay.tsx:121-186]`.

### Lecture Notes View

The `LectureNotesView` component (`[components/chat/lecture-notes-view.tsx]()`) aggregates structural lecture summaries derived directly from scene structures `[components/chat/chat-area.tsx:156-157]()`. It automatically scrolls to the active scene note (`[components/chat/lecture-notes-view.tsx:75-82]()`) and highlights inline actions (spotlight, laser, video playback) alongside speech content.

Sources: `[components/roundtable/presentation-speech-overlay.tsx:1-189]()`, `[components/chat/lecture-notes-view.tsx:1-83]()`, `[components/chat/chat-area.tsx:156-157]()`

---

## User Input: Text & Voice

The user input area in `Roundtable` supports both typed text and voice interaction.

### Audio Recording and ASR

The component uses audio capture hooks for voice interaction, supporting:
- Native browser speech recognition API capabilities
- Server-side ASR via media blob upload and transcription API routes

Input activity events (`text_input`, `recording_start`, `composition_start`) are forwarded for session state tracking and UI updates `[components/roundtable/index.tsx:78-80]()`.

Sources: `[components/roundtable/index.tsx:1-81]()`

---

## Chat Area & Session Management

The side panel chat UI is implemented by the `ChatArea` component `[components/chat/chat-area.tsx:87-113]()`, integrating:

- Tabs for “Lecture Notes” and “Chat” sessions `[components/chat/chat-area.tsx:151-160]()`
- Lists of active chat sessions per type (discussion, Q&A, lecture)
- Session lifecycle management: start, stop, soft-close, resume `[components/chat/chat-area.tsx:181-193]()`
- Message sending, buffering, and streaming state controls

### Session State Management (`useChatSessions`)

The `useChatSessions` hook `[components/chat/use-chat-sessions.ts:5-145]()` manages sessions with state for messages, agents, streaming activity, and user interaction callbacks. It handles:

- Creating and ending chat sessions
- Soft-close grace periods (~15s) after AI indicates session end, allowing user continuation (`[components/chat/use-chat-sessions.ts:47-67]()`)
- Speech text streaming via `StreamBuffer` `[lib/buffer/stream-buffer.ts:170-204]()`
- Tracking active “thinking” states to show loading indicators
- Managing interruptions, errors, and session auto-resume

### StreamBuffer Integration

`StreamBuffer` mediates message pacing, creating a timed, incremental reveal of text segments from server SSE or playback engine streams `[lib/buffer/stream-buffer.ts:4-16]()`. It provides APIs to register text parts, seal segments, and signal reveal progress (`[lib/buffer/stream-buffer.ts:97-146]()`), consumed by `ChatArea` and `Roundtable` for UI updates.

Sources: `[components/chat/chat-area.tsx:1-194]()`, `[components/chat/use-chat-sessions.ts:1-149]()`, `[lib/buffer/stream-buffer.ts:1-204]()`

---

## Proactive Cards

The roundtable supports showing contextual "Proactive Cards" (`ProactiveCard` component) `[components/chat/proactive-card.tsx]()` that prompt the user with options or relevant information proactively. These cards render portals into the fullscreen container if presentation mode is active, ensuring proper layering.

Sources: `[components/roundtable/index.tsx:30]()`, `[components/chat/proactive-card.tsx]()`

---

## Summary Diagram: Natural Language Features to Core Code Entities

```mermaid
graph LR
  subgraph NL["Natural Language UI Features"]
    Participants["Participant Display (Avatars, Names)"]
    SpeechBubbles["Speech Bubbles (Pills, Expanded)"]
    UserInput["User Input (Text, Voice)"]
    LectureNotes["Lecture Notes Panel"]
  end

  subgraph Code["Core React Code Entities"]
    RoundtableComp["Roundtable (components/roundtable/index.tsx)"]
    ChatAreaComp["ChatArea (components/chat/chat-area.tsx)"]
    LectureNotesViewComp["LectureNotesView (components/chat/lecture-notes-view.tsx)"]
    UseChatSess["useChatSessions (components/chat/use-chat-sessions.ts)"]
    PresentationOverlay["PresentationSpeechOverlay (components/roundtable/presentation-speech-overlay.tsx)"]
    StreamBufferLib["StreamBuffer (lib/buffer/stream-buffer.ts)"]
    AgentRegistryStore["useAgentRegistry (lib/orchestration/registry/store.ts)"]
  end

  Participants --> RoundtableComp
  SpeechBubbles -->|Visual rendering| PresentationOverlay
  SpeechBubbles --> RoundtableComp
  UserInput --> RoundtableComp
  LectureNotes --> LectureNotesViewComp
  ChatAreaComp --> UseChatSess
  UseChatSess --> StreamBufferLib
  RoundtableComp --> AgentRegistryStore
```

Sources: `[components/roundtable/index.tsx:1-189]()`, `[components/chat/chat-area.tsx:1-194]()`, `[components/chat/lecture-notes-view.tsx:1-63]()`, `[components/roundtable/presentation-speech-overlay.tsx:1-119]()`, `[lib/buffer/stream-buffer.ts:1-146]()`

---

## Data Flow Overview for Discussion UI

```mermaid
sequenceDiagram
    participant User as User Input (Keyboard/Voice)
    participant Roundtable as Roundtable UI
    participant UseChatSessions as Chat Session Hook
    participant StreamBuffer as StreamBuffer
    participant Server as Chat Server SSE/API
    participant Playback as Playback Engine

    User->>Roundtable: Input message / voice
    Roundtable->>UseChatSessions: sendMessage / startDiscussion
    UseChatSessions->>Server: POST message or start session
    Server-->>UseChatSessions: SSE stream of reply message parts
    UseChatSessions->>StreamBuffer: feed text parts incrementally
    StreamBuffer->>Roundtable: update partial speech text (local pacing)
    Roundtable->>Roundtable: render speech bubbles + audio indicators
    Playback->>StreamBuffer: inject lecture speech during playback
    Roundtable->>UseChatSessions: control session lifecycle (pause/stop)
```

Sources: `[components/roundtable/index.tsx:1-189]()`, `[components/chat/use-chat-sessions.ts:1-149]()`, `[lib/buffer/stream-buffer.ts:97-146]()`

---

## Key Classes and Functions

| Symbol | Description | Location |
|---|---|---|
| `Roundtable` | Main UI panel for roundtable discussions with participants, speech bubbles, input box | `[components/roundtable/index.tsx]()` |
| `PresentationSpeechOverlay` | Overlay component rendering the live speech bubble for playback or discussion | `[components/roundtable/presentation-speech-overlay.tsx]()` |
| `VoiceWaveformBars` | Animated bars visualizing voice audio level for live speech | `[components/roundtable/index.tsx]()` |
| `useChatSessions` | React hook managing chat sessions lifecycle, messages, streaming | `[components/chat/use-chat-sessions.ts]()` |
| `ChatArea` | Side panel UI for listing and interacting with chat sessions and lecture notes | `[components/chat/chat-area.tsx]()` |
| `LectureNotesView` | Renders structured lecture notes with scene anchors and inline action badges | `[components/chat/lecture-notes-view.tsx]()` |
| `StreamBuffer` | Core pacing buffer for streaming text reveal to UI layers | `[lib/buffer/stream-buffer.ts]()` |

Sources: `[components/roundtable/index.tsx:1-189]()`, `[components/roundtable/presentation-speech-overlay.tsx:1-189]()`, `[components/chat/use-chat-sessions.ts:1-149]()`, `[components/chat/chat-area.tsx:1-194]()`, `[components/chat/lecture-notes-view.tsx:1-63]()`, `[lib/buffer/stream-buffer.ts:1-170]()`

---

## Summary

The Roundtable & Chat UI in OpenMAIC bridges natural human-AI conversational interaction with a rich multi-agent orchestration runtime. Its React components are built to integrate live data flows from session servers, the playback engine, and audio speech subsystems, delivering smooth live speech bubbles, participant visuals, lecture note navigation, and proactive interactions in a configurable, modular manner.

Sources: `[components/roundtable/index.tsx:1-189]()`, `[components/chat/chat-area.tsx:1-194]`, `[lib/buffer/stream-buffer.ts:1-146]()`

---

# Page: MAIC Editor Agent (AI Editing)

# MAIC Editor Agent (AI Editing)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/edit/ActionsBar/ActionsBar.tsx](components/edit/ActionsBar/ActionsBar.tsx)
- [components/edit/ActionsBar/actions-edit.ts](components/edit/ActionsBar/actions-edit.ts)
- [components/edit/SlideNavRail/ThumbItem.tsx](components/edit/SlideNavRail/ThumbItem.tsx)
- [e2e/tests/course-issue-markers.spec.ts](e2e/tests/course-issue-markers.spec.ts)
- [lib/agent/runtime/build-agent.ts](lib/agent/runtime/build-agent.ts)
- [lib/agent/runtime/tool-call-arguments.ts](lib/agent/runtime/tool-call-arguments.ts)
- [lib/device-storage/observe-legacy-speech-audio.ts](lib/device-storage/observe-legacy-speech-audio.ts)
- [lib/edit/use-scene-issues.ts](lib/edit/use-scene-issues.ts)
- [lib/server/agent-runtime/course-edit/apply.ts](lib/server/agent-runtime/course-edit/apply.ts)
- [lib/server/agent-runtime/course-edit/element-schema.ts](lib/server/agent-runtime/course-edit/element-schema.ts)
- [lib/server/agent-runtime/dsl-tools.ts](lib/server/agent-runtime/dsl-tools.ts)
- [skills/agent-runtime/pro-editing/SKILL.md](skills/agent-runtime/pro-editing/SKILL.md)
- [tests/agent-runtime/dsl-tools.test.ts](tests/agent-runtime/dsl-tools.test.ts)
- [tests/agent-runtime/edit-newline-escaping.test.ts](tests/agent-runtime/edit-newline-escaping.test.ts)
- [tests/edit/course-issues.test.ts](tests/edit/course-issues.test.ts)
- [tests/edit/thumbnail-pending-audio.test.ts](tests/edit/thumbnail-pending-audio.test.ts)
- [tests/lib/agent/runtime/build-agent-runtime.test.ts](tests/lib/agent/runtime/build-agent-runtime.test.ts)
- [tests/lib/agent/runtime/tool-call-arguments.test.ts](tests/lib/agent/runtime/tool-call-arguments.test.ts)

</details>



The MAIC Editor Agent is an AI-powered assistant integrated into the classroom editor sidebar (`AgentPanel`). It enables users to modify slide content, regenerate scenes, execute deck-level operations, and perform surgical course edits using natural language. The agent operates through a specialized runtime that bridges high-level user intent with low-level slide and course manipulations via structured tools and the domain-specific language (DSL) course-edit pipeline.

---

## 1. System Architecture & Data Flow

The agent architecture follows a client-server streaming model where the client manages conversational UI state while the server hosts the agent runtime powered by the `pi-agent-core` framework (`[lib/agent/runtime/build-agent.ts:69-140]()`). This runtime orchestrates LLM reasoning over specialized toolsets for scene generation, course reading, patching, and deck management.

### Natural Language to Code Entity Space Flow

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        User["UserInput(\"Add a quiz page or revise text\")"]
        ChatUI["AgentPanelSidebar"]
    end

    subgraph "OrchestrationAndReasoning"
        Runtime["useAgentRuntimeClient"]
        PiAgent["piAgentCoreServer"]
        BuildAgent["buildAgentOpts"]
    end

    subgraph "CodeEntitySpace"
        ToolRead["read_courseDSLTools"]
        ToolPatch["patch_courseDSLTools"]
        ToolDeck["edit_deckTool"]
        Mutations["runStageMutation"]
        Store["useStageStoreZustand"]
    end

    User --> ChatUI
    ChatUI --> Runtime
    Runtime -- "POST /api/agent/edit" --> PiAgent
    PiAgent -- "LLM Turn" --> BuildAgent
    BuildAgent -- "Tool Dispatch" --> ToolRead
    BuildAgent -- "Tool Dispatch" --> ToolPatch
    BuildAgent -- "Tool Dispatch" --> ToolDeck
    ToolRead --> Mutations
    ToolPatch --> Mutations
    ToolDeck --> Mutations
    Mutations -- "commitContent" --> Store
```

**Sources:**  
`[lib/server/agent-runtime/dsl-tools.ts:37-147]()`,  
`[lib/agent/runtime/build-agent.ts:69-140]()`  

---

## 2. DSL & Course-Edit Tools Architecture

The server agent exposes powerful DSL tools defined in `[lib/server/agent-runtime/dsl-tools.ts]()` that allow the model to inspect and mutate persistent course documents with surgical precision.

### Core DSL Tools

| Tool Name     | Purpose & Parameters                                                                                              | Implementation Location                              |
|---------------|-------------------------------------------------------------------------------------------------------------------|------------------------------------------------------|
| `read_course` | Reads course structure, outline, or specific scene source/text (`detail: 'tree' \| 'source' \| 'text'`).          | `[lib/server/agent-runtime/dsl-tools.ts:40-57]()`     |
| `patch_course`| Applies atomic JSON pointer patches, element additions/deletions, or string replacements (`str_replace`).         | `[lib/server/agent-runtime/dsl-tools.ts:110-125]()`   |
| `grep_course` | Searches case-insensitively across visible text or serialized scene source with NFKC normalization.               | `[lib/server/agent-runtime/dsl-tools.ts:127-143]()`   |
| `edit_deck`   | Modifies course structure (retitle, insert, delete, reorder scenes).                                              | `[lib/server/agent-runtime/course-tools.ts:148-180]()`|

```mermaid
graph TD
    subgraph "DSLToolExecution"
        Call["patch_courseCall"] --> ValSchema["PATCH_COURSE_SCHEMAValidation"]
        ValSchema --> Resolve["resolveCoursePath"]
        Resolve --> Mutate["runStageMutation"]
        Mutate --> ApplyOps["applySlideEdit / applyStrReplace"]
        ApplyOps --> SaveDoc["putSceneBringingCurrent"]
    end
```

**Sources:**  
`[lib/server/agent-runtime/dsl-tools.ts:37-147]()`,  
`[lib/server/agent-runtime/course-edit/apply.ts:169-183]()`  

---

## 3. Element Edit Intents & Operations

Low-level slide editing on the server is handled by the atomic operation runner in `[lib/server/agent-runtime/course-edit/apply.ts]()`. Unlike whole-page generation, these operations target individual fields or elements via JSON Pointers.

### Slide Edit Operations (`SlideEditOp`)

- **`patch` (`set` / `remove`)**: Modifies specific field paths under `/canvas/elements/N/...` or `/actions/...`.
- **`add_element`**: Inserts a complete element JSON without an `id` (the server validates against element schemas and assigns IDs automatically) (`[lib/server/agent-runtime/course-edit/apply.ts:176-181]()`).
- **`delete_element`**: Removes an element by its persisted `elementId` (`[lib/server/agent-runtime/course-edit/apply.ts:182]()`).
- **`str_replace`**: Replaces specific substrings within text or code fields, requiring exact decoded string values (rejecting literal escaped newlines like `\n` to prevent data corruption) (`[lib/server/agent-runtime/dsl-tools.ts:82-93]()`, `[tests/agent-runtime/edit-newline-escaping.test.ts:1-38]()`).

**Sources:**  
`[lib/server/agent-runtime/course-edit/apply.ts:169-183]()`,  
`[lib/server/agent-runtime/dsl-tools.ts:62-108]()`,  
`[tests/agent-runtime/edit-newline-escaping.test.ts:1-38]()`  

---

## 4. Scene Regeneration & Deck Operations

When a user requests a complete rewrite of a page or broader structural changes, the agent relies on `generate_scene` and deck-level mutation tools.

- **Scene Regeneration**: Uses prompt templates and model capabilities to rebuild specific scene content from scratch while preserving stage connectivity and action bindings.
- **Deck Management (`edit_deck`)**: Coordinates bulk layout changes, shifting order indexes, and synchronizing the course outline structure.
- **Mutation Fencing**: All changes execute within `runStageMutation()` to ensure isolation, preventing race conditions during concurrent agent tool execution.

**Sources:**  
`[lib/server/agent-runtime/dsl-tools.ts:110-125]()`,  
`[lib/server/agent-runtime/course-tools.ts:148-180]()`  

---

## 5. Pro-Editing Skill and Professional Course Editing

The agent behavior is governed by modular agent skills stored in `skills/agent-runtime/`. Specifically, the **`pro-editing`** skill (`[skills/agent-runtime/pro-editing/SKILL.md:1-99]()`) defines strict invariants for editing pre-existing courses rather than generating them from scratch.

### Pro-Editing Rules & Protocol

1. **Inventory First**: The agent must call `list_scenes` or `read_course` to inspect existing pages before making any modifications.
2. **Surgical Precision**: Avoid replacing entire stages when a targeted JSON pointer patch or `str_replace` will suffice.
3. **Detail Levels**: Use `detail: 'source'` before writing slide patches to ensure exact geometry, style, and attribute paths match the stored JSON.
4. **Error Handling**: A rejected patch or bad path fails loudly without modifying storage, prompting the agent to re-read and correct its anchor.

```mermaid
graph TD
    subgraph "ProEditingWorkflow"
        Start["UserProEditIntent"] --> Inventory["read_course with detail: source"]
        Inventory --> CheckType["Identify Page Type & Element IDs"]
        CheckType --> SmallestOp["Choose Smallest patch_course Op"]
        SmallestOp --> Validate["Server Schema & Pointer Validation"]
        Validate --> Success["Persist Atomic Course Mutation"]
    end
```

**Sources:**  
`[skills/agent-runtime/pro-editing/SKILL.md:1-99]()`  

---

## 6. Agent Thread Presentation & Lifecycle

The UI client manages conversational threads through dedicated stores and hooks:

- **Session Persistence**: IndexedDB-backed thread stores (`agent-thread-store.ts`) preserve multi-turn dialogs across reloads.
- **Reactive Updates**: The UI watches `useStageStore` state changes, immediately reflecting agent patches in both the main canvas (`SlideCanvas`) and the navigation rail (`ThumbItem`).
- **Streaming & Cancellation**: The client communication layer handles SSE-based message streaming, supporting abort signals and tool execution visibility.

**Sources:**  
`[components/edit/SlideNavRail/ThumbItem.tsx:1-54]()`,  
`[lib/server/agent-runtime/dsl-tools.ts:37-147]()`

---

# Page: Agent Workbench (Pro Mode)

# Agent Workbench (Pro Mode)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/materials/route.ts](app/api/materials/route.ts)
- [components/workbench/WorkbenchChat.tsx](components/workbench/WorkbenchChat.tsx)
- [components/workbench/chat/empty-state.tsx](components/workbench/chat/empty-state.tsx)
- [components/workbench/compose-extras.tsx](components/workbench/compose-extras.tsx)
- [components/workbench/workspace/WorkspaceChatPane.tsx](components/workbench/workspace/WorkspaceChatPane.tsx)
- [components/workbench/workspace/WorkspaceShell.tsx](components/workbench/workspace/WorkspaceShell.tsx)
- [e2e/tests/event-source-parity.spec.ts](e2e/tests/event-source-parity.spec.ts)
- [lib/agent-runtime/lifecycle.ts](lib/agent-runtime/lifecycle.ts)
- [lib/generation-run-client/use-generation-run.ts](lib/generation-run-client/use-generation-run.ts)
- [lib/generation-run-client/use-owner-runs.ts](lib/generation-run-client/use-owner-runs.ts)
- [lib/pbl/v3/event-stream.ts](lib/pbl/v3/event-stream.ts)
- [lib/server/agent-runtime/skill-edit-tools.ts](lib/server/agent-runtime/skill-edit-tools.ts)
- [lib/server/agent-runtime/skills.ts](lib/server/agent-runtime/skills.ts)
- [lib/server/agent-runtime/user-messages.ts](lib/server/agent-runtime/user-messages.ts)
- [lib/server/agent-runtime/user-skills.ts](lib/server/agent-runtime/user-skills.ts)
- [lib/utils/fetch-event-source.ts](lib/utils/fetch-event-source.ts)
- [lib/workbench/first-message-session.ts](lib/workbench/first-message-session.ts)
- [lib/workbench/session-store.ts](lib/workbench/session-store.ts)
- [lib/workbench/workspace-session-memory.ts](lib/workbench/workspace-session-memory.ts)
- [packages/@openmaic/storage/src/agent-session/pg.ts](packages/@openmaic/storage/src/agent-session/pg.ts)
- [packages/@openmaic/storage/src/agent-session/types.ts](packages/@openmaic/storage/src/agent-session/types.ts)
- [packages/@openmaic/storage/test/pg-agent-session-store.pg.test.ts](packages/@openmaic/storage/test/pg-agent-session-store.pg.test.ts)
- [packages/@openmaic/storage/test/pg-agent-session-store.test.ts](packages/@openmaic/storage/test/pg-agent-session-store.test.ts)
- [tests/agent-runtime/materials-route.test.ts](tests/agent-runtime/materials-route.test.ts)
- [tests/pbl/v3/event-stream-client.test.ts](tests/pbl/v3/event-stream-client.test.ts)
- [tests/workbench/material-client.test.ts](tests/workbench/material-client.test.ts)
- [tests/workbench/material-upload-scheduling.test.ts](tests/workbench/material-upload-scheduling.test.ts)
- [tests/workbench/material-upload-size-precheck.test.ts](tests/workbench/material-upload-size-precheck.test.ts)
- [tests/workbench/workspace-course-chat-bootstrap.test.ts](tests/workbench/workspace-course-chat-bootstrap.test.ts)
- [tests/workbench/workspace-material-handover.test.ts](tests/workbench/workspace-material-handover.test.ts)
- [tests/workbench/workspace-session-memory.test.ts](tests/workbench/workspace-session-memory.test.ts)

</details>



The Agent Workbench (Pro Mode), located at `/workspace`, is a high-fidelity, chat-first course-building environment [components/workbench/workspace/WorkspaceShell.tsx:3-9](). Unlike the standard two-stage generation pipeline, the Pro Workbench provides a durable agent session enabling iterative design, skill-based pedagogical steering, and direct manipulation of classroom documents through a multi-tool agent runtime.

This page documents the architecture of the Pro Workbench, covering `lib/workbench/`, `components/workbench/`, and the `/api/agent/*` and `/api/materials` control planes.

---

## 1. Workspace Shell & Pane Architecture

The Pro workspace is a full-viewport, triple-pane interface implemented in `WorkspaceShell.tsx`. It suppresses global site headers (`AppChrome`) to maximize editing real estate [components/workbench/workspace/WorkspaceShell.tsx:3-10]().

### Pane Layout & URL Synchronization

The shell features three decoupled panes whose state synchronizes to URL query parameters via the native History API to avoid full Next.js page reloads [components/workbench/workspace/WorkspaceShell.tsx:11-20]():

- **Navigation Rail (`WorkspaceRail.tsx`)**: Manages access to conversation threads, course libraries, settings, and material uploads [components/workbench/workspace/WorkspaceShell.tsx:123]().
- **Agent Conversation Pane (`WorkspaceChatPane.tsx`)**: Hosts the `WorkbenchChat` component, rendering the chat UI connected to the durable agent session store [components/workbench/workspace/WorkspaceShell.tsx:125]().
- **Classroom Pane (`WorkspaceClassroomPane.tsx`)**: Renders `ClassroomSurface` (the interactive classroom/lesson editor identical to `/classroom/[id]`), wrapped with a `WorkbenchPanelProvider` context [components/workbench/workspace/WorkspaceShell.tsx:126]().

The URL encodes session and course IDs in a many-to-many loosely coupled model: switching courses in the right pane does not reset the conversation draft, and navigating chats does not unmount or clear the selected course [components/workbench/workspace/WorkspaceShell.tsx:21-31](). Opening a course without an active session carries over the user's most recent conversation or presents an empty composer whose first message provisions a session [components/workbench/workspace/WorkspaceShell.tsx:32-41]().

```mermaid
%% Diagram: Bridging NL URL Space to WorkspaceShell Code Entities
graph TD
    subgraph "Natural Language Space: URL & Viewport"
        URL["Browser URL: /workspace?session=s123&course=c456"]
    end

    subgraph "Code Entity Space: components/workbench/workspace/"
        Shell["WorkspaceShell.tsx"]
        Rail["WorkspaceRail.tsx (WorkspaceRail)"]
        ChatPane["WorkspaceChatPane.tsx (WorkbenchChat)"]
        ClassroomPane["WorkspaceClassroomPane.tsx (ClassroomSurface)"]
    end

    subgraph "Persistence & State Store"
        Store["useWorkbenchStore (lib/workbench/session-store.ts)"]
        DocStore["DocumentStore (document-store/)"]
    end

    URL -->|History API sync| Shell
    Shell -->|Render Navigation| Rail
    Shell -->|Render Conversation| ChatPane
    Shell -->|Render Classroom| ClassroomPane
    ChatPane -->|Subscribe & Dispatch| Store
    ClassroomPane -->|Read/Write Manifest| DocStore
```

Sources: `components/workbench/workspace/WorkspaceShell.tsx:1-145`, `lib/workbench/session-store.ts:1-42`

---

## 2. Durable Agent Session Lifecycle & Control Plane

The Pro Mode runs durable agent sessions managed via the `/api/agent/*` HTTP control plane backed by PostgreSQL storage (`PgAgentSessionStore`). The core relational database tables include `agent_sessions`, `agent_session_events`, and `agent_session_entries` [packages/@openmaic/storage/src/agent-session/pg.ts:50-66]().

### Lifecycle and Lease Coordination

Agent session persistence and concurrency are controlled through strict lifecycle and worker lease semantics:

1. **Session Creation & State**: Sessions are created with a prompt, target stage ID, and optional skill reference, beginning in a `queued` status [packages/@openmaic/storage/src/agent-session/pg.ts:94-121]().
2. **Lease Claiming**: Worker processes acquire pending or orphaned sessions via `claimNextSession`, asserting a unique `leaseWorkerId`, process ID (`leaseWorkerPid`), and a TTL heartbeat (`leaseHeartbeatAt`) [packages/@openmaic/storage/src/agent-session/pg.ts:58-65]().
3. **Append-Only Event Log**: All execution milestones—such as `session_start`, `user_message`, `thinking_end`, `user_question`, and `checkpoint`—are recorded immutably in `agent_session_events` [packages/@openmaic/storage/src/agent-session/types.ts:54-66]().

```mermaid
%% Diagram: Durable Agent Session State Transitions and Storage
graph LR
    Queued["Status: queued (Create Session)"]
    Claimed["Status: running (Worker Lease Claim)"]
    EventLog["Immutable Event Log (agent_session_events)"]
    Terminal["Status: succeeded / failed / cancelled"]

    Queued -->|claimNextSession| Claimed
    Claimed -->|Append Event| EventLog
    EventLog -->|Finish Session Patch| Terminal
```

Sources: `packages/@openmaic/storage/src/agent-session/pg.ts:93-121`, `packages/@openmaic/storage/src/agent-session/types.ts:54-66`

---

## 3. Stream & Freshness Synchronization

The Pro Workbench synchronizes its UI with agent computations across two decoupled real-time hooks implemented in `lib/workbench/use-workbench-session.ts`:

- **`useWorkbenchStream(sessionId)`**: Subscribes to Server-Sent Events (SSE) from `/api/agent/sessions/[id]/events`. It feeds incremental updates into `useWorkbenchStore`, ensuring that client state reconstruction is a pure function of applied event prefixes [lib/workbench/session-store.ts:13-23]().
- **`useStageFreshnessSync`**: Periodically checks the stage manifest freshness. When changes are detected, it invokes `fetchScenesByIds` and patches the local editor state via `diffStageManifest`, preventing race conditions between concurrent agent writes and manual teacher edits [lib/workbench/use-workbench-session.ts:36-41]().

Sources: `lib/workbench/use-workbench-session.ts:1-112`, `lib/workbench/session-store.ts:1-24`

---

## 4. Composer, Mentions & Chat Runtime

The conversation interface (`WorkbenchChat.tsx`) features a persistent composer that remains active during execution [components/workbench/WorkbenchChat.tsx:16-25](). 

- **Question Form Takeover (`QuestionForm.tsx`)**: When an agent pauses execution on an `ask_user` tool call, the composer is temporarily replaced by the structured question form. Answering submits a standard message containing the selected option's label [components/workbench/WorkbenchChat.tsx:16-24]().
- **Course & Element References**: Users can reference slide elements or courses using inline pills (`ElementRefPills`, `CourseRefPills`) and mention courses dynamically via `CourseMentionMenu` [components/workbench/WorkbenchChat.tsx:34-58]().
- **Material Mentions**: Knowledge base materials can be attached using `@` and `#` selectors, inserting file metadata into user message payloads [components/workbench/WorkbenchChat.tsx:59-86]().

Sources: `components/workbench/WorkbenchChat.tsx:1-167`, `lib/workbench/session-store.ts:43-156`

---

## 5. Skill Loading & Management

The Agent Workbench supports dynamic skill loading through pi-native skill directories (`SKILL.md`) and user-uploaded custom skills [lib/server/agent-runtime/skills.ts:1-24]().

- **Discovery and Frontmatter**: The `loadSkills()` function parses skill frontmatter (titles, descriptions, identifiers) and formats them for the agent system prompt [lib/server/agent-runtime/skills.ts:30-36]().
- **Outline Constraints**: Skills can specify machine-checkable constraints (`OutlineConstraints`) governing scene counts, allowed scene types, and required widget types [lib/server/agent-runtime/skills.ts:53-66]().
- **Virtual User Skills**: User-authored skills are mounted under a virtual root (`/__openmaic_user_skills__`) secured by cryptographic fencing tags (`userSkillFenceTag`) to prevent prompt injection [lib/server/agent-runtime/skills.ts:131-156]().

Sources: `lib/server/agent-runtime/skills.ts:1-156`

---

## 6. Material Upload & Management

The material upload subsystem (`/api/materials`) provides owner-scoped ingestion of documents, PDFs, images, and audio assets [app/api/materials/route.ts:1-18]().

- **Quota & MIME Validation**: Uploads verify content types against `MEDIA_MIME_TYPES` and enforce byte limits (`MATERIAL_DOCUMENT_UPLOAD_LIMIT`, `MATERIAL_MEDIA_UPLOAD_LIMIT`) [app/api/materials/route.ts:41-64]().
- **Durable Storage & Extraction**: Files are stored in the content-addressed asset store (`getMaterialByteStore()`), registered in PostgreSQL, and optionally scheduled for background extraction via `wakeOwnerMaterialExtractor` [app/api/materials/route.ts:50-55]().

Sources: `app/api/materials/route.ts:1-168`

---

## Summary Architecture Diagram

```mermaid
%% Agent Workbench Pro Mode: End-to-End System Integration
graph TD
    subgraph "NL Space: UI & User Actions"
        UI["/workspace Shell & WorkbenchChat"]
    end

    subgraph "Code Entity Space: lib/workbench & components/workbench/"
        Shell["WorkspaceShell.tsx"]
        Chat["WorkbenchChat.tsx"]
        Store["useWorkbenchStore (session-store.ts)"]
    end

    subgraph "Backend Control Plane & Storage"
        API["/api/agent/* Control Plane"]
        MaterialsAPI["/api/materials Endpoint"]
        PG["PgAgentSessionStore (pg.ts)"]
    end

    UI -->|Render & Navigate| Shell
    Shell -->|Mount Panes| Chat
    Chat -->|Dispatch / Subscribe Events| Store
    Store -->|SSE Stream & REST API| API
    API -->|Persist Events & Leases| PG
    Chat -->|Upload Files| MaterialsAPI
    MaterialsAPI -->|Store Blobs & Metadata| PG
```

Sources: `components/workbench/workspace/WorkspaceShell.tsx:1-50`, `lib/workbench/session-store.ts:1-30`, `packages/@openmaic/storage/src/agent-session/pg.ts:50-100`

---

## References & Sources

- Pro workspace shell and pane layout: [components/workbench/workspace/WorkspaceShell.tsx:3-50]()
- Workbench chat and composer state: [components/workbench/WorkbenchChat.tsx:1-167]()
- Workspace course chat bootstrap tests: [tests/workbench/workspace-course-chat-bootstrap.test.ts:1-100]()
- Durable session store implementation: [lib/workbench/session-store.ts:1-156]()
- PostgreSQL agent session backend: [packages/@openmaic/storage/src/agent-session/pg.ts:50-121]()
- Agent skill discovery and execution: [lib/server/agent-runtime/skills.ts:1-90]()
- Material upload and routing API: [app/api/materials/route.ts:1-168]()
- Durable session types and lifecycle contracts: [packages/@openmaic/storage/src/agent-session/types.ts:54-101]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/generate/image/route.ts](app/api/generate/image/route.ts)
- [app/api/generate/tts/route.ts](app/api/generate/tts/route.ts)
- [app/api/generate/video/route.ts](app/api/generate/video/route.ts)
- [app/api/parse-pdf/route.ts](app/api/parse-pdf/route.ts)
- [app/api/transcription/route.ts](app/api/transcription/route.ts)
- [app/api/verify-image-provider/route.ts](app/api/verify-image-provider/route.ts)
- [app/api/verify-pdf-provider/route.ts](app/api/verify-pdf-provider/route.ts)
- [app/api/verify-video-provider/route.ts](app/api/verify-video-provider/route.ts)
- [lib/server/api-response.ts](lib/server/api-response.ts)
- [lib/server/resolve-model.ts](lib/server/resolve-model.ts)
- [tests/audio/tts-invalid-response.test.ts](tests/audio/tts-invalid-response.test.ts)

</details>



This document provides a comprehensive high-level overview of all HTTP API endpoints exposed by OpenMAIC. These endpoints support classroom generation, multi-agent orchestration, classroom data management, persistence, media synthesis, and system health checks.

The API endpoints are organized by functional area and surface both synchronous and asynchronous interfaces. Response formats are generally JSON-based, with some streaming via Server-Sent Events (SSE). Authentication and provider key management are handled server-side, enabling secure, multi-tenant operation.

For detailed request/response schemas, usage patterns, and full technical details, see the linked child pages below.

---

## API Endpoint Overview

OpenMAIC’s API surface is divided across several key subsystems that together enable generation, runtime orchestration, storage, and health monitoring. The major endpoint groups interact as follows:

```mermaid
graph TB
    subgraph "GenerationAndMedia"
        GenClassroom["POST_/api/generate-classroom"]
        PollJob["GET_/api/generate-classroom/[jobId]"]
        ParsePDF["POST_/api/parse-pdf"]
        GenImage["POST_/api/generate/image"]
        GenVideo["POST_/api/generate/video"]
        Transcription["POST_/api/transcription"]
    end
    
    subgraph "AgentRuntimeAndChat"
        Chat["POST_/api/chat"]
        SessCreate["POST_/api/agent/sessions"]
        SessList["GET_/api/agent/sessions"]
        OwnerEvents["GET_/api/agent/owner-events"]
        Skills["GET/POST_/api/agent/skills"]
    end
    
    subgraph "PersistenceAndStorage"
        GetClassroom["GET_/api/classroom"]
        SaveClassroom["POST_/api/classroom"]
        Persistence["POST_/api/persistence"]
        Stages["GET/PATCH_/api/stages/*"]
        Materials["POST_/api/materials/*"]
        Folders["GET/POST_/api/folders/*"]
    end

    GenClassroom --> PollJob
    ParsePDF --> GenClassroom
    SessCreate --> OwnerEvents
```

- The **Generation & Media** group handles async content creation jobs and media provider integration through unified slot resolution `[lib/server/resolve-model.ts:99-118]()`.
- The **Agent Runtime & Chat** endpoints power multi-agent discussions and workspace sessions.
- The **Persistence & Storage** APIs provide classroom data retrieval, versioned persistence, and asset management.
- Health and verification endpoints provide system status and provider connectivity tests.

Sources:  
[app/api/generate-classroom/route.ts:1-73](), [app/api/chat/route.ts:1-207](), [lib/server/resolve-model.ts:99-118]()

---

## Generation & Media APIs

These endpoints enable asynchronous generation and media synthesis with support for PDF parsing and multimedia output. Model resolution is centrally governed by `resolveModel` and media slot binders [lib/server/resolve-model.ts:99-118](), [app/api/generate/image/route.ts:57-67]().

- **`POST /api/generate-classroom`**  
  Submits a classroom generation job describing the desired course content. Handles request validation, optional PDF content embedding, and creates an async generation job with a returned job ID and polling link. For details, see [POST /api/generate-classroom](#5.1).

- **`GET /api/generate-classroom/[jobId]`**  
  Polls the status of a previously submitted classroom generation job by its unique job ID. Returns progress, completion state, potential errors, and the resulting classroom URL once generation finishes. For details, see [GET /api/generate-classroom/[jobId]](#5.2).

- **`POST /api/generate/image`**  
  Invokes image generation providers (e.g., Seedream, Qwen) to produce slide assets under strict SSRF and content safety guards [app/api/generate/image/route.ts:47-103]().

- **`POST /api/generate/video`**  
  Manages asynchronous video generation tasks from scenes with polled task patterns [app/api/generate/video/route.ts:51-108]().

- **`POST /api/parse-pdf`**  
  Extracts and structures text and images from uploaded PDF documents via `extractDocument` [app/api/parse-pdf/route.ts:27-127]().

- **`POST /api/transcription`**  
  Provides audio transcription capabilities via ASR providers `[app/api/transcription/route.ts:29-115]()`.

**Model and Provider Resolution Pipeline**

The generation and media APIs resolve which AI provider and model to use based on server-side configuration, alongside SSRF protection:

```mermaid
graph LR
    ClientRequest["ClientRequest"] --> resolveModel["resolveModel()"]
    resolveModel --> ssrfCheck["validateUrlForSSRF()"]
    ssrfCheck --> providerCall["generateImage() / generateVideo() / transcribeAudio()"]
    providerCall --> usageRecord["recordGenerationUsage()"]
```

Sources:  
[app/api/generate-classroom/route.ts:1-73](), [lib/server/resolve-model.ts:99-118](), [app/api/generate/image/route.ts:47-103](), [app/api/generate/video/route.ts:51-108](), [app/api/transcription/route.ts:29-115]()

---

## Agent Runtime & Chat APIs

OpenMAIC supports a multi-agent runtime that enables interactive classroom discussion, session management, and agent skills.

- **`POST /api/chat`**  
  Stateless chat endpoint that accepts natural language messages and returns streamed responses via SSE. Utilized for user-agent communication and sessionless interaction [app/api/chat/route.ts:1-207]().

- **`GET /api/agent/sessions` and `POST /api/agent/sessions`**  
  Create and list durable agent sessions, facilitating complex multi-agent orchestration.

- **`GET /api/agent/owner-events`**  
  Provides a Server-Sent Events stream of real-time owner events for session updates and event replay.

- **`GET` and `POST /api/agent/skills`**  
  Manage the agent skills library, skill invocation, and registrations.

These APIs underpin the Agent Workbench Pro mode and enable dynamic, customizable agent workflows. For detailed flow control, lease coordination, and event replay, refer to [Agent Runtime APIs](#5.6).

Sources:  
[app/api/chat/route.ts:1-207]()

---

## Classroom CRUD & Persistence APIs

Classroom management and persistent state synchronization happen through these routes:

- **`GET /api/classroom` and `POST /api/classroom`**  
  Retrieve and save classroom structured data. These endpoints allow clients to read existing classrooms or persist edits and new content. Details are in [Classroom CRUD APIs](#5.3).

- **`POST /api/persistence`**  
  A proxied route implementing authenticated, owner-scoped access to the `DocumentStore` and `RuntimeStore` backed by PostgreSQL. This endpoint enforces learner key isolation, concurrency control, and monotonic revisions for runtime and document data. More at [Persistence & Runtime APIs](#5.5).

Sources:  
[app/api/persistence/route.ts:1-30]()

---

## Stages & Materials APIs

These endpoints organize and manage course content assets and structural hierarchy:

- **`/api/stages/*`**  
  Owner-scoped endpoints for read and write operations on course stages, scenes, and content.

- **`/api/materials/*`**  
  Support for materials upload, extraction of content, and asset byte storage modeling.

- **`/api/folders/*`**  
  Folder and course structure organization endpoints.

These APIs enable course assembly workflows, content importation, and media asset management. See details in [Stages & Materials APIs](#5.7).

Sources:  
[app/api/materials/route.ts:1-40]()

---

## Health & Verification APIs

System health and provider connectivity are exposed via diagnostic endpoints [app/api/verify-pdf-provider/route.ts:122-125](), [app/api/verify-image-provider/route.ts:43-45]():

- **`GET /api/health`**  
  Returns overall system status, version info, and feature capability flags (e.g., web search, image/video generation availability).

- **`POST /api/verify-pdf-provider`**  
  Tests connectivity and credentials of PDF document extraction providers such as MinerU and AliDocMind [app/api/verify-pdf-provider/route.ts:122-135]().

- **`POST /api/verify-image-provider`**  
  Validates image generation provider keys and API access [app/api/verify-image-provider/route.ts:43-71]().

- **`POST /api/verify-video-provider`**  
  Confirms video provider connectivity and model options [app/api/verify-video-provider/route.ts:43-71]().

Sources:  
[app/api/verify-pdf-provider/route.ts:122-135](), [app/api/verify-image-provider/route.ts:43-71](), [app/api/verify-video-provider/route.ts:43-71]()

---

## Bridging Natural Language Commands to Code Entities

OpenMAIC translates user natural language requests through a layered set of code entities and modules, connecting system names and endpoints to implementation components.

### Diagram 1: From Natural Language Command to Generation API

```mermaid
graph LR
    User["UserCommand"] --> SkillLayer["openmaicSkill_skills/openmaic/SKILL.md"]
    SkillLayer --> GenRequest["POST_/api/generate-classroom_app/api/generate-classroom/route.ts"]
    GenRequest --> JobStore["createClassroomGenerationJob()_lib/server/classroom-job-store.ts"]
    JobStore --> JobRunner["runClassroomGenerationJob()_lib/server/classroom-job-runner.ts"]
    JobRunner --> GenerationPipeline["GenerationPipeline_packages/@openmaic/generation"]
    GenerationPipeline --> AIProviders["AIProviders_lib/ai/providers.ts"]
```

This chain represents how a user's high-level classroom generation request flows through the OpenMAIC skill, submits an async job via the HTTP API, which is managed in the job store and run through the generation pipeline backed by configured AI providers.

Sources:  
[app/api/generate-classroom/route.ts:1-73]()

### Diagram 2: Linking API Endpoints to Core Persistence Modules

```mermaid
graph LR
    ClientAPI["ClientAPIRequest"] --> PersistenceAPI["POST_/api/persistence_app/api/persistence/[...path]/route.ts"]
    PersistenceAPI --> DocumentStore["DocumentStore_@openmaic/storage/document/pg"]
    PersistenceAPI --> RuntimeStore["RuntimeStore_@openmaic/storage/runtime/pg"]
    PersistenceAPI --> AssetStore["AssetStore_@openmaic/storage/asset/pg-bytes"]
    DocumentStore --> PostgreSQL["PostgreSQLBackend"]
    RuntimeStore --> PostgreSQL
    AssetStore --> PostgreSQL
```

This depiction shows how the persistence HTTP route acts as a proxy to the underlying storage abstractions, providing authenticated, scoped access to the database and storage providers.

Sources:  
[app/api/persistence/route.ts:1-30]()

---

## Summary of Child Pages

To explore specific API endpoint details, request/response formats, and error codes, please refer to the following child pages:

| Child Page | Description |
|------------|-------------|
| [POST /api/generate-classroom](#5.1) | Classroom generation initiation, input validation, async job creation. |
| [GET /api/generate-classroom/[jobId]](#5.2) | Polling endpoint for generation status, progress, and completion. |
| [Classroom CRUD APIs](#5.3) | GET and POST for classroom data retrieval and updates. |
| [Health & Verification APIs](#5.4) | System status endpoint and provider verifications (PDF, image, video). |
| [Persistence & Runtime APIs](#5.5) | Proxy routes for DocumentStore and RuntimeStore with PostgreSQL backend. |
| [Agent Runtime APIs](#5.6) | Agent session lifecycle management, event streams, skill invocation. |
| [Stages & Materials APIs](#5.7) | Scoped endpoints for course content stages, materials, asset uploads. |

Use these references to integrate, extend, or troubleshoot OpenMAIC’s HTTP API functionality.

---

# Page: POST /api/generate-classroom

# POST /api/generate-classroom

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/generate-classroom/route.ts](app/api/generate-classroom/route.ts)
- [skills/openmaic/SKILL.md](skills/openmaic/SKILL.md)
- [skills/openmaic/references/extend-cookbook.md](skills/openmaic/references/extend-cookbook.md)
- [skills/openmaic/references/extend-sdk.md](skills/openmaic/references/extend-sdk.md)
- [skills/openmaic/references/extend.md](skills/openmaic/references/extend.md)
- [skills/openmaic/references/generate-flow.md](skills/openmaic/references/generate-flow.md)
- [skills/openmaic/references/live-demo.md](skills/openmaic/references/live-demo.md)
- [skills/openmaic/references/provider-keys.md](skills/openmaic/references/provider-keys.md)
- [tests/api/generate-classroom.test.ts](tests/api/generate-classroom.test.ts)

</details>



## Purpose and Scope

This page documents the classroom generation initiation endpoint (`POST /api/generate-classroom`) in OpenMAIC [app/api/generate-classroom/route.ts:2-11](). This endpoint accepts a JSON payload containing a course requirement string and optional material identifiers, enforces owner identification, checks required model configurations, initiates an asynchronous generation run, and returns an HTTP 202 response with job metadata and polling details [app/api/generate-classroom/route.ts:30-83]().

The endpoint integrates with owner session resolution (`withRequestOwner`), JSON input validation (`readJsonBody`, `parseClassroomJobBody`), model authorization guards (`requiredModelRefusal`), and the generation run runner (`startGenerationRun`) [app/api/generate-classroom/route.ts:18-53]().

Sources:  
`[app/api/generate-classroom/route.ts:2-83]`,  
`[skills/openmaic/references/generate-flow.md:30-42]()`

---

## Endpoint Overview

The `POST /api/generate-classroom` endpoint initiates a server-side generation run where the outline is confirmed automatically, followed by agent creation, scene generation, narration, and media production [skills/openmaic/references/generate-flow.md:39-42]().

| Property          | Value                                         |
|-------------------|-----------------------------------------------|
| **URL**           | `/api/generate-classroom`                     |
| **Method**        | `POST`                                        |
| **Content-Type**  | `application/json`                            |
| **Runtime**       | `nodejs` (`app/api/generate-classroom/route.ts`) |
| **Authentication**| Owner-scoped via cookies / access tokens (`withRequestOwner`) [app/api/generate-classroom/route.ts:30-35]() |

Sources:  
`[app/api/generate-classroom/route.ts:28-36]`,  
`[skills/openmaic/references/generate-flow.md:30-42]()`

---

## Request Format & Owner Scoping

The request body is parsed and validated against expected parameters. Unlike legacy implementations, request-time model/provider overrides or inline `pdfContent` objects are rejected; source documents must be uploaded beforehand via `POST /api/materials` and referenced via `materialIds` [skills/openmaic/references/generate-flow.md:32-38]().

### Request Fields

| Field         | Type       | Required | Description |
|---------------|------------|----------|-------------|
| `requirement` | `string`   | Yes      | The educational requirement or lesson prompt specifying what the classroom should teach [skills/openmaic/references/generate-flow.md:34]() |
| `materialIds` | `string[]` | No       | Up to 5 material IDs returned by `POST /api/materials`, used as source documents in order [skills/openmaic/references/generate-flow.md:35]() |

### Owner Scoping & Cookies

Because materials are owner-scoped, the generation run belongs to the request principal resolved by `withRequestOwner` [app/api/generate-classroom/route.ts:30-36](). Callers must maintain cookie jars across requests (such as upload, submission, and polling) so that `materialIds` correctly resolve to the uploading owner [skills/openmaic/references/generate-flow.md:43-55]().

Sources:  
`[app/api/generate-classroom/route.ts:30-44]`,  
`[skills/openmaic/references/generate-flow.md:30-55]()`

---

## Response Structure

### Success (202 Accepted)

When validation and run creation succeed, the server wraps the job view using `classroomJobView` and `withOwnerResponseHeaders`, returning status `202` [app/api/generate-classroom/route.ts:54-57]():

```json
{
  "success": true,
  "jobId": "run-Q2xhc3Nyb29tSm9i",
  "runId": "run-Q2xhc3Nyb29tSm9i",
  "status": "queued",
  "step": "queued",
  "pollUrl": "http://localhost:3000/api/generate-classroom/run-Q2xhc3Nyb29tSm9i",
  "pollIntervalMs": 5000
}
```

### Error Responses

| HTTP Status | Error Code         | Description |
|-------------|--------------------|-------------|
| `400`       | `INVALID_REQUEST`  | Body size exceeded (`MAX_START_BODY_BYTES`), malformed JSON, invalid body schema, or rejected inline `pdfContent` [app/api/generate-classroom/route.ts:37-42](). |
| `400`       | Model refusal code | Required model or capability slot is unconfigured or unavailable (`requiredModelRefusal`) [app/api/generate-classroom/route.ts:46-47](). |
| `500`       | `INTERNAL_ERROR`   | Unexpected exception during job creation [app/api/generate-classroom/route.ts:75-80](). |

Sources:  
`[app/api/generate-classroom/route.ts:37-81]`,  
`[skills/openmaic/references/generate-flow.md:100-113]()`

---

## Request-Response Flow Diagram

This sequence diagram illustrates the request lifecycle from the client submission through identity resolution, validation, model checks, and run creation.

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant Route as "POST /api/generate-classroom\n(app/api/generate-classroom/route.ts)"
    participant Owner as "withRequestOwner\n(lib/server/identity/with-owner.ts)"
    participant ModelCheck as "requiredModelRefusal\n(lib/server/generate-classroom-job.ts)"
    participant Runner as "startGenerationRun\n(lib/server/generation/run/start.ts)"

    Client->>Route: POST /api/generate-classroom { requirement, materialIds? }
    Route->>Owner: Resolve principal & attach response headers
    Owner-->>Route: principal (ownerId), responseHeaders
    Route->>Route: readJsonBody(req, MAX_START_BODY_BYTES) & parseClassroomJobBody()
    Route->>ModelCheck: requiredModelRefusal(ownerId)
    alt Model Refused
        ModelCheck-->>Route: refusal details
        Route-->>Client: 400 ownerApiError()
    else Models Valid
        Route->>Runner: startGenerationRun(ownerId, input, options)
        Runner-->>Route: StoredRun record
        Route-->>Client: 202 Accepted with classroomJobView()
    end
```

Sources:  
`[app/api/generate-classroom/route.ts:30-58]`,  
`[skills/openmaic/references/generate-flow.md:30-42]()`

---

## Code Entity Mapping: Generation Kickoff

This diagram maps the API entry point to internal code entities handling input parsing, model verification, storage persistence, and execution dispatch.

```mermaid
graph TB
  subgraph HTTP_Layer ["HTTP Endpoint Layer"]
    POST["POST(req: NextRequest)\n(app/api/generate-classroom/route.ts)"]
  end

  subgraph Identity_and_Validation ["Validation & Identity"]
    Owner["withRequestOwner()\n(lib/server/identity/with-owner.ts)"]
    BodyReader["readJsonBody()\n(lib/server/generation/run/input.ts)"]
    BodyParser["parseClassroomJobBody()\n(lib/server/generate-classroom-job.ts)"]
  end

  subgraph Run_Management ["Generation Run & Guards"]
    ModelRefusal["requiredModelRefusal()\n(lib/server/generate-classroom-job.ts)"]
    StartRun["startGenerationRun()\n(lib/server/generation/run/start.ts)"]
  end

  POST -->|Identify Caller| Owner
  POST -->|Read & Parse Body| BodyReader
  BodyReader --> BodyParser
  BodyParser -->|Check Models| ModelRefusal
  ModelRefusal -->|Initialize Run| StartRun
```

Sources:  
`[app/api/generate-classroom/route.ts:12-53]`,  
`[lib/server/generation/run/input.ts:1-20]`,  
`[lib/server/generate-classroom-job.ts:15-20]()`

---

## Implementation Details

### Request Validation & Owner Resolution

The handler starts by wrapping the execution in `withRequestOwner`, ensuring that the caller's anonymous or authenticated identity (`ownerId`) is established and correct headers are appended [app/api/generate-classroom/route.ts:30-35](). The JSON body is read up to `MAX_START_BODY_BYTES` and validated via `parseClassroomJobBody` [app/api/generate-classroom/route.ts:37-41](). If `pdfContent` or any other unsupported property is passed, it triggers validation failure codes [skills/openmaic/references/generate-flow.md:37]().

### Model Refusal Verification

Before starting a run, the server checks `requiredModelRefusal(ownerId)` to verify that all necessary models (outline, actions, content) are configured for the workspace [app/api/generate-classroom/route.ts:46-47](). If a required model is missing or misconfigured, the endpoint immediately returns an error response [app/api/generate-classroom/route.ts:47]().

### Run Initiation

Valid requests are passed to `startGenerationRun`, creating a durable background generation run associated with the owner [app/api/generate-classroom/route.ts:49-53](). The response formats the run view using `classroomJobView` with a status of `202 Accepted` and includes the poll URL (`pollUrl`) and interval (`pollIntervalMs`) [app/api/generate-classroom/route.ts:54-57]().

Sources:  
`[app/api/generate-classroom/route.ts:30-57]`,  
`[lib/server/generation/run/input.ts:1-20]`,  
`[skills/openmaic/references/generate-flow.md:32-42]()`

---

## Error Handling & Refusals

Errors during generation initiation are handled gracefully and returned with appropriate headers:

| Scenario | HTTP Status | Error Code | Description |
|---|---|---|---|
| Invalid JSON or Body Size | `400` | `INVALID_REQUEST` | Exceeds `MAX_START_BODY_BYTES` or fails schema parsing [app/api/generate-classroom/route.ts:37-39](). |
| Missing Required Field | `400` | `INVALID_REQUEST` / specific code | Missing `requirement` string [app/api/generate-classroom/route.ts:41-42](). |
| Unconfigured Models | `400` | Refusal code | Required capability slot lacks an active provider or model mapping [app/api/generate-classroom/route.ts:46-47](). |
| Active Run Limit / Host Hook | `429` / custom | Specific code | Owner has reached active run concurrency limits or host hook refusal [app/api/generate-classroom/route.ts:58-69](). |
| Internal Failure | `500` | `INTERNAL_ERROR` | Unhandled database or system exception [app/api/generate-classroom/route.ts:75-80](). |

Sources:  
`[app/api/generate-classroom/route.ts:37-81]`,  
`[skills/openmaic/references/generate-flow.md:100-113]()`

---

# Page: GET /api/generate-classroom/[jobId]

# GET /api/generate-classroom/[jobId]

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/generate-classroom/[jobId]/route.ts](app/api/generate-classroom/[jobId]/route.ts)
- [components/scene-renderers/classroom-complete.tsx](components/scene-renderers/classroom-complete.tsx)
- [e2e/tests/classroom-complete-adaptive.spec.ts](e2e/tests/classroom-complete-adaptive.spec.ts)
- [lib/classroom/complete-summary.ts](lib/classroom/complete-summary.ts)
- [lib/quiz/persistence.ts](lib/quiz/persistence.ts)
- [lib/server/classroom-storage.ts](lib/server/classroom-storage.ts)
- [tests/classroom/complete-summary.test.ts](tests/classroom/complete-summary.test.ts)
- [tests/quiz/persistence.test.ts](tests/quiz/persistence.test.ts)

</details>



This document describes the job polling endpoint used to monitor the status and progress of an asynchronous classroom generation job. This endpoint is designed for continuous polling by client applications or AI agents to track generation progress in real-time until completion or failure.

## Purpose and Scope

The `GET /api/generate-classroom/[jobId]` endpoint acts as the primary polling mechanism for monitoring the lifecycle of classroom generation jobs. After a client initiates generation with the `POST /api/generate-classroom` endpoint (covered in Section 5.1), it receives a `jobId`. The client then calls this endpoint repeatedly to retrieve the current job status, progress details, and eventual results or error messages.

The endpoint resolves the job from the underlying generation run store (`lib/server/generation/run/store.ts`), enforcing owner isolation via `withRequestOwner` [app/api/generate-classroom/[jobId]/route.ts:30-33](). Only the owner that created the job (or the account it was claimed into) may poll it; for anyone else, it returns a `404` error [app/api/generate-classroom/[jobId]/route.ts:33-41]().

Sources: [app/api/generate-classroom/[jobId]/route.ts:30-55]()

## Endpoint Details

**Method**: `GET`  
**Path**: `/api/generate-classroom/[jobId]`  
**Cache Behavior**: `force-dynamic` to disable caching and ensure up-to-date polling results [app/api/generate-classroom/[jobId]/route.ts:22-22]()

### Path Parameter

| Parameter | Type   | Description                           | Validation                                       |
|-----------|--------|-----------------------------------|------------------------------------------------|
| `jobId`   | string | The unique identifier of the generation job / run | Must match the regex pattern `/^[a-zA-Z0-9_-]+$/` [app/api/generate-classroom/[jobId]/route.ts:26-28]() |

Sources: [app/api/generate-classroom/[jobId]/route.ts:24-28]()

## Success Response (HTTP 200)

When the job ID is valid and the job exists, the API returns a JSON payload describing the current job state, combining run status, media states, and request origin [app/api/generate-classroom/[jobId]/route.ts:42-45]().

| Field           | Type                                | Description                                                                                   |
|-----------------|-----------------------------------|-----------------------------------------------------------------------------------------------|
| `jobId`         | string                            | The unique identifier of the generation job / run                                            |
| `status`        | `'queued' | 'running' | 'succeeded' | 'failed'` | Current job status, representing lifecycle stages                                             |
| `step`          | string                            | The current step label of the generation process (e.g., `"generating_outlines"`)              |
| `progress`      | number (0-100)                   | Percentage completion of the current generation job                                          |
| `message`       | string                          | Human-readable status message or description                                                |
| `pollUrl`       | string                          | The full URL for polling this job endpoint                                                  |
| `pollIntervalMs`| number                         | Recommended client polling interval in milliseconds                                         |
| `scenesGenerated`| number                         | Number of scenes generated so far                                                           |
| `totalScenes`   | number \| undefined             | Total number of scenes expected (if known)                                                  |
| `result`        | object \| undefined              | When `status` is `"succeeded"`, this contains the resulting classroom identifiers:            |
| `result.classroomId` | string                       | The generated classroom ID                                                                  |
| `result.url`     | string                          | The canonical URL for classroom playback                                                    |
| `error`         | string \| undefined             | When `status` is `"failed"`, an error message describing the failure                         |
| `done`          | boolean                        | Boolean indicating whether the job has completed (`succeeded` or `failed`)                   |

Sources: [app/api/generate-classroom/[jobId]/route.ts:42-45]()

## Job Status Lifecycle

The lifecycle of a classroom generation job proceeds through the following statuses managed by the generation run store:

- **queued**: Job is created but not yet started.
- **running**: Job is actively executing generation steps.
- **succeeded**: Job completed successfully; result data is available.
- **failed**: Job encountered an error.

### Job Status State Diagram

```mermaid
stateDiagram-v2
    direction TB
    [*] --> queued: "createGenerationRun()"
    queued --> running: "markRunRunning()"
    running --> running: "updateRunProgress()"
    running --> succeeded: "markRunSucceeded()"
    running --> failed: "markRunFailed()"
    succeeded --> [*]
    failed --> [*]
```

Sources: [app/api/generate-classroom/[jobId]/route.ts:33-45]()

## Data Flow: Polling and Persistence

### Overview

The polling endpoint acts as a bridge between external clients and the internal asynchronous classroom generation process. It verifies ownership via `withRequestOwner`, queries `readGenerationRunWithMedia(jobId, ownerId)`, and formats the run and media states via `classroomJobView` [app/api/generate-classroom/[jobId]/route.ts:30-45]().

### Polling Sequence Diagram

```mermaid
sequenceDiagram
    participant Client as "Client / UI / Agent"
    participant Route as "GET /api/generate-classroom/[jobId]"
    participant Owner as "withRequestOwner()"
    participant Store as "readGenerationRunWithMedia()"
    
    Client->>Route: GET /api/generate-classroom/[jobId]
    Route->>Owner: Validate request owner
    Owner-->>Route: ownerId resolved
    Route->>Store: readGenerationRunWithMedia(jobId, ownerId)
    Store-->>Route: { run, media }
    Route->>Route: classroomJobView(run, media, origin)
    Route-->>Client: 200 OK with JSON status
```

Sources: [app/api/generate-classroom/[jobId]/route.ts:30-45]()

## Code Entity Association Diagram

This diagram links the conceptual API and operational components to their exact implementations in the codebase.

```mermaid
graph TD
    subgraph API_Layer
        Route["app/api/generate-classroom/[jobId]/route.ts:GET()"]:::code
        Auth["app/api/generate-classroom/[jobId]/route.ts:withRequestOwner()"]:::code
    end

    subgraph Store_Layer
        RunStore["lib/server/generation/run/store.ts:readGenerationRunWithMedia()"]:::code
        MediaStates["lib/server/generation/run/media.ts:runMediaStates()"]:::code
        JobView["lib/server/generate-classroom-job.ts:classroomJobView()"]:::code
    end

    Route --> Auth
    Auth --> RunStore
    RunStore --> MediaStates
    MediaStates --> JobView

    classDef code font-family: monospace
```

Sources: [app/api/generate-classroom/[jobId]/route.ts:1-56](), [lib/server/generation/run/store.ts:1-1]()

## Error Handling

| HTTP Status | API Error Code    | Description                         | Condition                                                       |
|-------------|-------------------|-----------------------------------|-----------------------------------------------------------------|
| 400         | `INVALID_REQUEST`  | Invalid job id format              | The `jobId` does not match the regex `/^[a-zA-Z0-9_-]+$/` [app/api/generate-classroom/[jobId]/route.ts:26-28]() |
| 401/403     | `UNAUTHORIZED`     | Owner verification failed          | Request lacks valid owner identity header / cookie [app/api/generate-classroom/[jobId]/route.ts:30-30]() |
| 404         | `INVALID_REQUEST`  | Classroom generation job not found | No run exists for the given `jobId` under the specified owner [app/api/generate-classroom/[jobId]/route.ts:34-41]() |
| 500         | `INTERNAL_ERROR`  | Server-side failure                | Unexpected exceptions during run retrieval or formatting [app/api/generate-classroom/[jobId]/route.ts:46-54]() |

Sources: [app/api/generate-classroom/[jobId]/route.ts:26-54]()

---

# Page: Classroom CRUD APIs

# Classroom CRUD APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/classroom-media/[classroomId]/[...path]/route.ts](app/api/classroom-media/[classroomId]/[...path]/route.ts)
- [app/api/generate-classroom/[jobId]/route.ts](app/api/generate-classroom/[jobId]/route.ts)
- [components/scene-renderers/classroom-complete.tsx](components/scene-renderers/classroom-complete.tsx)
- [e2e/tests/classroom-complete-adaptive.spec.ts](e2e/tests/classroom-complete-adaptive.spec.ts)
- [lib/action/engine.ts](lib/action/engine.ts)
- [lib/classroom/complete-summary.ts](lib/classroom/complete-summary.ts)
- [lib/hooks/use-near-viewport.ts](lib/hooks/use-near-viewport.ts)
- [lib/quiz/persistence.ts](lib/quiz/persistence.ts)
- [lib/server/classroom-storage.ts](lib/server/classroom-storage.ts)
- [lib/server/http-range.ts](lib/server/http-range.ts)
- [lib/types/action.ts](lib/types/action.ts)
- [packages/@openmaic/renderer/src/elements/image/BaseImageElement.tsx](packages/@openmaic/renderer/src/elements/image/BaseImageElement.tsx)
- [tests/api/classroom-media-range.test.ts](tests/api/classroom-media-range.test.ts)
- [tests/classroom/complete-summary.test.ts](tests/classroom/complete-summary.test.ts)
- [tests/quiz/persistence.test.ts](tests/quiz/persistence.test.ts)

</details>



This document describes the HTTP endpoints for reading and persisting classroom and stage data, stage metadata, and classroom-media range serving. These APIs provide server-side backing for generated courses, assets, and streaming media playback.

For classroom generation initiation, see [POST /api/generate-classroom](5.1). For job status polling, see [GET /api/generate-classroom/[jobId]](5.2).

## API Endpoints Overview

| Method | Endpoint | Purpose | Primary Use Case |
|--------|----------|---------|------------------|
| `POST` | `/api/classroom` | Create/persist classroom | Generation pipeline or client persistence |
| `GET` | `/api/classroom` | Retrieve classroom | Client fallback when IndexedDB cache is empty |
| `GET` | `/api/classroom-media/[classroomId]/[...path]` | Range-supported media serving | Streaming hosted video, audio, and asset files |

**Sources:** [app/api/classroom-media/[classroomId]/[...path]:34-154](), [lib/server/classroom-storage.ts:1-52]()

---

## Classroom Persistence & Retrieval (`/api/classroom`)

### Purpose

The `/api/classroom` route provides endpoints to persist classrooms to the server file system and retrieve them on demand.

- **`POST /api/classroom`**: Accepts a JSON payload containing `stage` metadata and `scenes`, validates them using DSL validators, sanitizes HTML fields, assigns a secure ID, and writes atomically using exclusive file locking.
- **`GET /api/classroom`**: Retrieves a persisted classroom by ID as a fallback when client-side IndexedDB cache misses occur.

### POST Classroom Execution Flow

```mermaid
sequenceDiagram
    participant Client as "Client / Pipeline"
    participant POSTHandler as "POST /api/classroom"
    participant validateScene as "validateScene()"
    participant sanitize as "sanitizeSceneContent()"
    participant persistClassroom as "persistClassroom()"
    participant FS as "data/classrooms/"

    Client->>POSTHandler: POST { stage, scenes }
    POSTHandler->>POSTHandler: Validate request body
    loop For each scene
      POSTHandler->>validateScene: validateScene(scene)
      validateScene-->>POSTHandler: Validation result
    end
    POSTHandler->>sanitize: sanitizeSceneContent(stage & scenes)
    sanitize-->>POSTHandler: Sanitized payload
    POSTHandler->>persistClassroom: persistClassroom()
    persistClassroom->>FS: Write atomically (exclusive open)
    persistClassroom-->>POSTHandler: Persisted data & URL
    POSTHandler-->>Client: 201 Created { id, url }
```

**Sources:** [lib/server/classroom-storage.ts:52]()

---

## Classroom Media Range Serving (`/api/classroom-media`)

### Purpose

The `GET /api/classroom-media/[classroomId]/[...path]` endpoint serves media assets (images, audio clips, videos) stored under a classroom directory (`data/classrooms/{classroomId}/media/` or `audio/`) with robust HTTP range request support. This enables progressive playback and seeking for hosted video and audio elements in the presentation player.

### Request & Access Control

- **URL Structure**: `/api/classroom-media/{classroomId}/{subDir}/{filename}` where `subDir` must be strictly `media` or `audio` [app/api/classroom-media/[classroomId]/[...path]:58-64]().
- **Validation**: Rejects path traversal attempts (e.g., `..`, null bytes) and validates the `classroomId` format [app/api/classroom-media/[classroomId]/[...path]:40-55]().
- **Tombstone Check**: Queries the persistence provider to verify if the course has been soft-deleted (`deletedAt` check). If tombstoned, access is revoked with a `404 Not Found` response even if files still exist on disk [app/api/classroom-media/[classroomId]/[...path]:70-78]().

### HTTP Range & Caching Contract

- **Range Requests (`Range: bytes=start-end`)**: Parsed via `parseRangeHeader()`. Satisfied range requests return `206 Partial Content` with `Content-Range`, `Content-Length`, and `Accept-Ranges: bytes` headers, utilizing a bounded `fs.ReadStream` [app/api/classroom-media/[classroomId]/[...path]:100-126]().
- **Unsatisfiable Ranges**: Returns `416 Range Not Satisfiable` with `Content-Range: */size` and `Cache-Control: private, no-store` to prevent poisoning cached URLs [tests/api/classroom-media-range.test.ts:138-146]().
- **Successful Full Reads**: Returns `200 OK` with `Cache-Control: private, max-age=300, must-revalidate` [app/api/classroom-media/[classroomId]/[...path]:15-18]().

### Classroom Media Range Serving Flow

```mermaid
sequenceDiagram
    participant Client as "Player / Browser"
    participant Route as "GET /api/classroom-media<br/>route.ts"
    participant AccessCheck as "readStageAccessIncludingDeleted()"
    participant FS as "Node.js fs / Disk"

    Client->>Route: GET /api/classroom-media/{id}/media/clip.mp4 (Range: bytes=0-999)
    Route->>Route: Validate classroomId & path segments (no traversal)
    Route->>AccessCheck: Query database for tombstone / deletion status
    AccessCheck-->>Route: Access metadata (deletedAt = null)
    Route->>FS: fs.realpath() & fs.stat()
    FS-->>Route: File stat (size, exists)
    Route->>Route: Parse Range header via parseRangeHeader()
    
    alt Range Valid (206)
        Route->>FS: createReadStream(start, end)
        FS-->>Route: Bounded ReadStream
        Route-->>Client: 206 Partial Content (Content-Range, Content-Length)
    else Full Content (200)
        Route->>FS: createReadStream()
        FS-->>Route: Full ReadStream
        Route-->>Client: 200 OK (Content-Length, max-age=300)
    end
```

**Sources:** [app/api/classroom-media/[classroomId]/[...path]:1-154](), [tests/api/classroom-media-range.test.ts:1-187]()

---

# Summary

The Classroom CRUD and Media APIs provide:
- Atomic file-system persistence and retrieval for classroom definitions.
- Secure capability-based media serving with tombstone revocation checks.
- Full HTTP Range request support (`206`, `416`) enabling responsive media seeking and progressive playback.

**Sources:**
- [app/api/classroom-media/[classroomId]/[...path]:1-154]()
- [lib/server/classroom-storage.ts:1-52]()
- [tests/api/classroom-media-range.test.ts:1-187]()

---

# Page: Health & Verification APIs

# Health & Verification APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/health/route.ts](app/api/health/route.ts)
- [app/api/provider/probe-models/route.ts](app/api/provider/probe-models/route.ts)
- [instrumentation.ts](instrumentation.ts)
- [lib/config/app-attribution.ts](lib/config/app-attribution.ts)
- [lib/media/collect-stage-asset-refs.ts](lib/media/collect-stage-asset-refs.ts)
- [lib/persistence/asset-collector-schedule.ts](lib/persistence/asset-collector-schedule.ts)
- [lib/server/access-code-warning.ts](lib/server/access-code-warning.ts)
- [lib/server/model-fetch.ts](lib/server/model-fetch.ts)
- [lib/web-search/bocha.ts](lib/web-search/bocha.ts)
- [lib/workbench/workspace-actions.ts](lib/workbench/workspace-actions.ts)
- [tests/ai/llm-app-attribution.test.ts](tests/ai/llm-app-attribution.test.ts)
- [tests/api/probe-models.test.ts](tests/api/probe-models.test.ts)
- [tests/api/verify-pdf-provider.test.ts](tests/api/verify-pdf-provider.test.ts)
- [tests/config/app-attribution.test.ts](tests/config/app-attribution.test.ts)
- [tests/media/assert-stage-asset-ownership.ts](tests/media/assert-stage-asset-ownership.ts)
- [tests/persistence/asset-collector-schedule.test.ts](tests/persistence/asset-collector-schedule.test.ts)
- [tests/server/access-code-startup.test.ts](tests/server/access-code-startup.test.ts)
- [tests/server/database-requirement.test.ts](tests/server/database-requirement.test.ts)
- [tests/server/health-access-code.test.ts](tests/server/health-access-code.test.ts)
- [tests/server/identity/boot.test.ts](tests/server/identity/boot.test.ts)
- [tests/server/model-config/boot.test.ts](tests/server/model-config/boot.test.ts)
- [tests/server/model-fetch-http.test.ts](tests/server/model-fetch-http.test.ts)
- [tests/server/model-fetch-timeout.test.ts](tests/server/model-fetch-timeout.test.ts)
- [tests/server/model-fetch.test.ts](tests/server/model-fetch.test.ts)

</details>



This page documents the system health and service verification endpoints provided by OpenMAIC. These APIs enable monitoring of system status and validation of external service configurations (LLM, PDF, Image, Video, and TTS providers) before they are used in production workflows.

OpenMAIC utilizes a suite of verification endpoints to ensure that API keys and base URLs provided by users (via the settings UI) or administrators (via server-side config) are functional and that the server is correctly configured to connect to external AI and media services.

---

## Overview

OpenMAIC provides diagnostic and verification endpoints to ensure the multi-agent classroom environment is correctly configured:

| Endpoint                        | Method | Purpose                                              |
|--------------------------------|--------|-----------------------------------------------------|
| `/api/health`                  | GET    | System status, version, access code status, and generation concurrency. |
| `/api/verify-model`            | POST   | Validates LLM connectivity and API key permissions.                     |
| `/api/verify-pdf-provider`    | POST   | Validates PDF parsing service (AliDocMind/MinerU/unpdf) connectivity.    |
| `/api/verify-image-provider`  | POST   | Validates image generation provider credentials and connectivity.        |
| `/api/verify-video-provider`  | POST   | Validates video generation provider credentials and connectivity.        |
| `/api/provider/probe-models`  | POST   | Discovers available chat models from an OpenAI-compatible endpoint.      |
| `/api/generate/tts`           | POST   | Generates single-string TTS audio with validation.                       |
| `/api/transcription`          | POST   | Transcribes audio to text with validation.                               |

These endpoints are critical to proactively detect connectivity problems or misconfiguration before starting classroom generation workflows, avoiding silent failures or degraded user experience.

Sources: [app/api/health/route.ts:1-16](), [app/api/verify-pdf-provider/route.ts:15-185](), [app/api/verify-image-provider/route.ts:39-99](), [app/api/verify-video-provider/route.ts:34-91](), [app/api/provider/probe-models/route.ts:9-67]()

---

## Health Check Endpoint

### Route: `GET /api/health`

The health endpoint reports service availability and summarizes server-side generation capabilities.

### Implementation Details

- The route handler reads the application version from the environment variable `npm_package_version` or defaults to `"0.1.0"` [app/api/health/route.ts:5-10]().
- It checks whether `process.env.ACCESS_CODE` is configured [app/api/health/route.ts:11]().
- It resolves server generation capabilities via `resolveServerGenerationCapabilities()` and scene parallel concurrency via `getParallelSceneConcurrency()` [app/api/health/route.ts:2-14]().

```ts
export async function GET() {
  return apiSuccess({
    status: 'ok',
    version,
    accessCodeConfigured: Boolean(process.env.ACCESS_CODE),
    capabilities: await resolveServerGenerationCapabilities(),
    generation: { parallelSceneConcurrency: getParallelSceneConcurrency() },
  });
}
```

### Sample Response

```json
{
  "status": "ok",
  "version": "0.1.0",
  "accessCodeConfigured": true,
  "capabilities": {
    "webSearch": true,
    "imageGeneration": true,
    "videoGeneration": false,
    "tts": true
  },
  "generation": {
    "parallelSceneConcurrency": 4
  }
}
```

| Field                  | Type    | Description                                                      |
|------------------------|---------|------------------------------------------------------------------|
| `status`               | string  | Always `"ok"` if the service is operational.                    |
| `version`              | string  | OpenMAIC version string from package metadata.                   |
| `accessCodeConfigured` | boolean | Indicates if an access code is set on the server.            |
| `capabilities`         | object  | Capability flags indicating enabled AI/media providers.          |
| `generation`           | object  | Concurrency settings for parallel scene generation.             |

Sources: [app/api/health/route.ts:1-16]()

---

## Provider Verification System

OpenMAIC provides dedicated API routes to verify connectivity and credential validity for all major external providers. These verification calls are used when a user inputs or changes API keys and endpoints in the settings UI and for admin testing.

### Verification Data Flow

```mermaid
sequenceDiagram
    participant UI as "Settings UI (Client)"
    participant API as "Verify API Route"
    participant Guard as "ssrf-guard.ts"
    participant Resolver as "provider-config.ts"
    participant External as "Upstream Provider API"
    
    UI->>API: POST (providerId, apiKey, baseUrl, ...)
    API->>Guard: validateUrlForSSRF(baseUrl)
    alt "URL is Local or Private in Production"
        Guard-->>API: SSRF Error
        API-->>UI: 403 Forbidden (SSRF validation failed)
    end
    
    API->>Resolver: resolve*ApiKey, resolve*BaseUrl
    Resolver-->>API: Resolved Credential Values
    
    API->>External: HTTP Probe Request (connectivity & auth test)
    External-->>API: HTTP Response or Error
    API-->>UI: 200 OK (Connection successful) or Error JSON
```

Sources: [app/api/verify-pdf-provider/route.ts:50-110](), [app/api/verify-image-provider/route.ts:60-88](), [app/api/verify-video-provider/route.ts:60-78](), [lib/server/ssrf-guard.ts:1-230]()

---

### PDF Provider Verification

**Route:** `POST /api/verify-pdf-provider`

Performs validation for PDF parsing services, supporting AliDocMind, MinerU Cloud, and generic self-hosted services with strict SSRF checks and timeout controls.

Sources: [app/api/verify-pdf-provider/route.ts:15-185](), [lib/server/ssrf-guard.ts:11-25]()

---

### Image & Video Provider Verification

**Routes:**  
- `POST /api/verify-image-provider`  
- `POST /api/verify-video-provider`

These endpoints validate media generation provider credentials and connectivity through targeted HTTP probes.

Sources: [app/api/verify-image-provider/route.ts:39-99](), [app/api/verify-video-provider/route.ts:34-91]()

---

### Model Probing API

**Route:** `POST /api/provider/probe-models`

Enables discovery of available chat models from OpenAI-compatible provider endpoints using `fetchModels()` [lib/server/model-fetch.ts:137-184]() with ordered candidate fallback [lib/server/model-fetch.ts:90-122]() and timeout guards (`DISCOVERY_TIMEOUT_MS = 30_000`) [lib/server/model-fetch.ts:50-57]().

Sources: [app/api/provider/probe-models/route.ts:9-67](), [lib/server/model-fetch.ts:50-184]()

---

## Implementation Summary

### Logical to Code Entity Mapping

```mermaid
graph LR
    subgraph "Verification API Routes"
        VerifyPDF["app/api/verify-pdf-provider/route.ts"]
        VerifyImage["app/api/verify-image-provider/route.ts"]
        VerifyVideo["app/api/verify-video-provider/route.ts"]
        ProbeModels["app/api/provider/probe-models/route.ts"]
        HealthAPI["app/api/health/route.ts"]
    end

    subgraph "Server Provider Config & SSRF"
        ProviderConfig["resolveServerGenerationCapabilities() in lib/server/generation-capabilities.ts"]
        SSRFGuard["validateUrlForSSRF() in lib/server/ssrf-guard.ts"]
        ModelFetch["fetchModels() in lib/server/model-fetch.ts"]
    end

    HealthAPI --> ProviderConfig
    VerifyPDF --> SSRFGuard
    VerifyImage --> SSRFGuard
    VerifyVideo --> SSRFGuard
    ProbeModels --> SSRFGuard
    ProbeModels --> ModelFetch
```

Sources: [app/api/health/route.ts:1-16](), [app/api/verify-pdf-provider/route.ts:15-185](), [app/api/verify-image-provider/route.ts:39-99](), [app/api/verify-video-provider/route.ts:34-91](), [app/api/provider/probe-models/route.ts:9-67](), [lib/server/model-fetch.ts:137-184]()

---

# References

- `app/api/health/route.ts` (lines 1-16)
- `lib/server/model-fetch.ts` (lines 50-184)
- `instrumentation.ts` (lines 15-88)
- `lib/server/access-code-warning.ts` (lines 23-57)

Sources: All above files.

---

# Page: Persistence & Runtime APIs

# Persistence & Runtime APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/persistence/[...path]/route.ts](app/api/persistence/[...path]/route.ts)
- [e2e/tests/edit-survives-immediate-reload.spec.ts](e2e/tests/edit-survives-immediate-reload.spec.ts)
- [lib/document-store/plain-json-store.ts](lib/document-store/plain-json-store.ts)
- [lib/logger.ts](lib/logger.ts)
- [lib/persistence/bootstrap.ts](lib/persistence/bootstrap.ts)
- [lib/runtime/config.ts](lib/runtime/config.ts)
- [lib/runtime/learner-key.ts](lib/runtime/learner-key.ts)
- [lib/runtime/store.ts](lib/runtime/store.ts)
- [lib/utils/chat-storage-core.ts](lib/utils/chat-storage-core.ts)
- [lib/utils/chat-storage.ts](lib/utils/chat-storage.ts)
- [packages/@openmaic/storage/src/document/http.ts](packages/@openmaic/storage/src/document/http.ts)
- [packages/@openmaic/storage/src/runtime/browser.ts](packages/@openmaic/storage/src/runtime/browser.ts)
- [packages/@openmaic/storage/src/runtime/http.ts](packages/@openmaic/storage/src/runtime/http.ts)
- [packages/@openmaic/storage/src/runtime/types.ts](packages/@openmaic/storage/src/runtime/types.ts)
- [packages/@openmaic/storage/test/http-document-store.test.ts](packages/@openmaic/storage/test/http-document-store.test.ts)
- [packages/@openmaic/storage/test/http-fetch-binding.test.ts](packages/@openmaic/storage/test/http-fetch-binding.test.ts)
- [packages/@openmaic/storage/test/http-runtime-store.test.ts](packages/@openmaic/storage/test/http-runtime-store.test.ts)
- [packages/@openmaic/storage/test/runtime-browser.test.ts](packages/@openmaic/storage/test/runtime-browser.test.ts)
- [packages/@openmaic/storage/test/runtime-contract.ts](packages/@openmaic/storage/test/runtime-contract.ts)
- [tests/lib/logger.test.ts](tests/lib/logger.test.ts)
- [tests/persistence/bootstrap.test.ts](tests/persistence/bootstrap.test.ts)
- [tests/persistence/route.test.ts](tests/persistence/route.test.ts)
- [tests/runtime/chat-storage-core.test.ts](tests/runtime/chat-storage-core.test.ts)
- [tests/runtime/chat-storage.test.ts](tests/runtime/chat-storage.test.ts)
- [tests/runtime/learner-key.test.ts](tests/runtime/learner-key.test.ts)
- [tests/runtime/stage-cascade.test.ts](tests/runtime/stage-cascade.test.ts)
- [tests/runtime/stage-delete-wiring.test.ts](tests/runtime/stage-delete-wiring.test.ts)

</details>



The persistence and runtime API subsystem provides a dual-layer storage architecture supporting both local-first browser storage (IndexedDB) and server-backed remote persistence (PostgreSQL). The Next.js dynamic route located at `app/api/persistence/[...path]/route.ts` acts as a secure proxy, bridging client-side `DocumentStore`, `RuntimeStore`, and asset operations to PostgreSQL via the `@openmaic/storage` package.

Sources: [app/api/persistence/[...path]/route.ts:1-25](), [lib/persistence/bootstrap.ts:1-20]()

---

## 1. Architecture & Data Flow

When server persistence is enabled, OpenMAIC transitions from browser-local IndexedDB storage to remote HTTP-based persistence contracts over `/api/persistence`. 

### System Architecture & Code Mapping

The following diagram bridges the natural language concepts of storage layers to their precise code entities within the codebase:

```mermaid
graph TD
    subgraph ClientSpace ["Client Browser Space"]
        UI["User Interface"] --> DS["DocumentStore / RuntimeStore"]
        DS --> BOOT["lib/persistence/bootstrap.ts"]
    end

    subgraph ServerRouteSpace ["Next.js API Route Space"]
        BOOT -->|Fetch| ROUTE["app/api/persistence/[...path]/route.ts"]
        ROUTE --> HANDLER["createStorageHttpHandler"]
        HANDLER --> AUTH["withRequestOwner"]
    end

    subgraph DatabaseStoreSpace ["@openmaic/storage & PostgreSQL Space"]
        HANDLER --> DOCSTORE["PgDocumentStore"]
        HANDLER --> RUNTIMESTORE["PgRuntimeStore"]
        HANDLER --> ASSETSTORE["PgAssetStore"]
        DOCSTORE --> DB[("PostgreSQL DB")]
        RUNTIMESTORE --> DB
        ASSETSTORE --> DB
    end
```

Sources: [app/api/persistence/[...path]/route.ts:4-46](), [lib/persistence/bootstrap.ts:20-75]()

---

## 2. Server-Side Routing & Initialization

Implemented in `app/api/persistence/[...path]/route.ts`, the persistence API exposes a single dynamic Node.js route handling all sub-paths (`/documents`, `/runtime`, `/assets`, `/learner-key`).

### Environment Validation & Lazy Pool Initialization
- **Environment Checks**: If `DATABASE_URL` is unset, the route immediately returns a `404` status with the error code `PERSISTENCE_NOT_CONFIGURED` [tests/persistence/route.test.ts:63-76]().
- **Pool Management**: The database connection pool is lazily initialized and cached across Hot Module Replacement (HMR) reloads. If initialization fails due to transient database startup delays, the route catches the error, logs it with request metadata, and retries on subsequent requests [tests/persistence/route.test.ts:78-177]().
- **Asset Byte Egress**: The asset store supports configured egress modes via `configuredAssetByteEgress()`. When configured to `redirect`, it generates short-lived signed URLs, provided the collection grace period satisfies the S3 TTL constraints [app/api/persistence/[...path]/route.ts:15-106]().

Sources: [app/api/persistence/[...path]/route.ts:38-122](), [tests/persistence/route.test.ts:63-177]()

---

## 3. Authentication, Learner Keys & Access Control

Runtime operations are partitioned per learner, while document and asset reads are scoped to owner identities or anonymous cookies.

### Learner Key & Identity Isolation
- **Learner Key Resolution**: The `GET /api/persistence/learner-key` endpoint (`learnerKeyResponse`) derives and returns the runtime learner key for the current request owner, allowing browser clients to scope their runtime sessions [app/api/persistence/[...path]/route.ts:62-78]().
- **Learner Merging**: The runtime merge path (`/runtime/learners/merge`) allows consolidating anonymous sessions into authenticated owner spaces when authorized by `mayMergeLearner` [app/api/persistence/[...path]/route.ts:134-153]().
- **Owner Binding**: Document stores are wrapped via `createOwnerBoundDocumentStore` to enforce ownership boundaries and apply strict JSON schema validation on stages and scenes [app/api/persistence/[...path]/route.ts:22-23](), [lib/document-store/plain-json-store.ts:25-109]().

Sources: [app/api/persistence/[...path]/route.ts:62-169](), [lib/document-store/plain-json-store.ts:25-109]()

---

## 4. Client-Side HTTP Stores & HTTP Contract

The `@openmaic/storage` package provides HTTP-backed reference implementations (`HttpDocumentStore`, `HttpRuntimeStore`, `HttpAssetStore`) that mirror local storage interfaces.

### Request Timeouts and Sizing
- **Request Budgets**: `HttpDocumentStore` calculates adaptive request timeouts (`requestBudgetMs`) based on payload sizes and a conservative assumed upload throughput (`ASSUMED_UPLOAD_BYTES_PER_SECOND`), preventing stalled autosaves from blocking the application indefinitely [packages/@openmaic/storage/src/document/http.ts:99-132]().
- **Fetch Binding**: Both `HttpDocumentStore` and `HttpRuntimeStore` explicitly bind `fetch` to `globalThis` to prevent native `TypeError: Illegal invocation` exceptions in browser contexts [packages/@openmaic/storage/src/runtime/http.ts:159-176](), [packages/@openmaic/storage/test/http-fetch-binding.test.ts:35-64]().
- **Conflict Handling**: `HttpRuntimeStore` handles append-only record serialization and detects `RuntimeAppendConflictError` conditions during concurrent session modifications [packages/@openmaic/storage/src/runtime/http.ts:105-128]().

### Client Store Architecture Flow

```mermaid
graph TD
    subgraph ClientStores ["Client Storage Facades"]
        HDS["HttpDocumentStore"] -->|HTTP POST/PUT| ROUTE["/api/persistence"]
        HRS["HttpRuntimeStore"] -->|HTTP POST/PUT| ROUTE
        HAS["HttpAssetStore"] -->|HTTP GET/PUT| ROUTE
    end

    subgraph TransportGuards ["Transport & Resiliency"]
        ROUTE --> TIMEOUT["startRequestDeadline"]
        ROUTE --> BIND["fetchBindingCheck"]
    end
```

Sources: [packages/@openmaic/storage/src/document/http.ts:99-174](), [packages/@openmaic/storage/src/runtime/http.ts:150-185](), [packages/@openmaic/storage/test/http-fetch-binding.test.ts:35-64]()

---

## 5. Runtime & Document Store Integration

The application integrates server-backed persistence through singletons and helper modules that manage safe cascades and cleanups.

- **Runtime Singletons**: `getRuntimeStore()` resolves the app-wide `RuntimeStore` instance configured by the persistence bootstrap [lib/runtime/store.ts:27-41]().
- **Safe Stage Deletions**: `deleteStageRuntimeSafely()` cascades stage deletions into the runtime store within a bounded timeout (`STAGE_RUNTIME_DELETE_TIMEOUT_MS`), preventing failing or hung runtime requests from breaking document management operations [lib/runtime/store.ts:43-100]().
- **Unload Persistence**: Edits made just before page unloads are flushed directly via keepalive fetch requests, guaranteeing that rapid user reloads do not result in lost changes [e2e/tests/edit-survives-immediate-reload.spec.ts:11-35]().

Sources: [lib/runtime/store.ts:27-100](), [e2e/tests/edit-survives-immediate-reload.spec.ts:11-35]()

---

# Page: Agent Runtime APIs

# Agent Runtime APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/agent-runtime/lifecycle.ts](lib/agent-runtime/lifecycle.ts)
- [lib/server/agent-runtime/course-tools.ts](lib/server/agent-runtime/course-tools.ts)
- [lib/server/agent-runtime/import-pptx.ts](lib/server/agent-runtime/import-pptx.ts)
- [lib/server/agent-runtime/material-prompt.ts](lib/server/agent-runtime/material-prompt.ts)
- [lib/server/agent-runtime/runner.ts](lib/server/agent-runtime/runner.ts)
- [lib/server/agent-runtime/skill-edit-tools.ts](lib/server/agent-runtime/skill-edit-tools.ts)
- [lib/server/agent-runtime/skills.ts](lib/server/agent-runtime/skills.ts)
- [lib/server/agent-runtime/user-messages.ts](lib/server/agent-runtime/user-messages.ts)
- [lib/server/agent-runtime/user-skills.ts](lib/server/agent-runtime/user-skills.ts)
- [lib/workbench/session-store.ts](lib/workbench/session-store.ts)
- [packages/@openmaic/storage/src/agent-session/pg.ts](packages/@openmaic/storage/src/agent-session/pg.ts)
- [packages/@openmaic/storage/src/agent-session/types.ts](packages/@openmaic/storage/src/agent-session/types.ts)
- [packages/@openmaic/storage/test/pg-agent-session-store.pg.test.ts](packages/@openmaic/storage/test/pg-agent-session-store.pg.test.ts)
- [packages/@openmaic/storage/test/pg-agent-session-store.test.ts](packages/@openmaic/storage/test/pg-agent-session-store.test.ts)
- [skills/agent-runtime/curriculum-planner/SKILL.md](skills/agent-runtime/curriculum-planner/SKILL.md)
- [skills/agent-runtime/stage-design/SKILL.md](skills/agent-runtime/stage-design/SKILL.md)
- [tests/agent-runtime/import-pptx.test.ts](tests/agent-runtime/import-pptx.test.ts)
- [tests/agent-runtime/material-prompt.test.ts](tests/agent-runtime/material-prompt.test.ts)
- [tests/agent-runtime/prompt-prefix-cache.test.ts](tests/agent-runtime/prompt-prefix-cache.test.ts)
- [tests/agent-runtime/run-start.test.ts](tests/agent-runtime/run-start.test.ts)
- [tests/agent-runtime/runner-skills-registration.test.ts](tests/agent-runtime/runner-skills-registration.test.ts)
- [tests/agent-runtime/runner-web-search-registration.test.ts](tests/agent-runtime/runner-web-search-registration.test.ts)
- [tests/agent-runtime/stage-design-recovery-contract.test.ts](tests/agent-runtime/stage-design-recovery-contract.test.ts)
- [tests/workbench/material-client.test.ts](tests/workbench/material-client.test.ts)
- [tests/workbench/material-upload-scheduling.test.ts](tests/workbench/material-upload-scheduling.test.ts)
- [tests/workbench/material-upload-size-precheck.test.ts](tests/workbench/material-upload-size-precheck.test.ts)

</details>



The Agent Runtime APIs provide a comprehensive control plane at `/api/agent/*` for managing durable stateful AI agent sessions within OpenMAIC's Pro Workbench environment. This suite of endpoints supports operations such as session creation, listing, status inspection, cancellation, owner event streams, skills endpoints, lease coordination, and event replay.

These APIs empower the orchestration of pedagogical AI agents maintaining long-lived, recoverable conversation histories and workflows—crucial for robust multi-agent course building and runtime editing.

---

## Overview and Durable Session Lifecycle

OpenMAIC’s agent runtime is built atop the `pi-agent` framework, relying on a PostgreSQL-backed persistence layer to maintain durable session state over time and across deployment restarts [packages/@openmaic/storage/src/agent-session/pg.ts:91-118]().

### Session Lifecycles and States

Agent sessions pass through explicit lifecycle states defined in the storage schema [packages/@openmaic/storage/src/agent-session/types.ts:11-19]():

| State       | Meaning                                              |
|-------------|-----------------------------------------------------|
| `queued`    | Session created, awaiting a background runner claim. |
| `running`   | Currently claimed and actively executed by a worker holding a lease. |
| `succeeded` | Session completed successfully.                     |
| `failed`    | Session execution terminated with an error.        |
| `cancelled` | Execution explicitly aborted by a control plane request. |

Session runs are coordinated via durable leases, ensuring exclusive active execution by a single worker instance. This prevents concurrency conflicts and facilitates clean shutdowns, migration, and error recovery.

Sources:
- [packages/@openmaic/storage/src/agent-session/pg.ts:91-118]()
- [packages/@openmaic/storage/src/agent-session/types.ts:11-19]()

---

## Control Plane Endpoints (`/api/agent/*`)

The control plane defines a set of HTTP API endpoints centered on session lifecycle management and event streaming. Owner isolation is enforced via owner ID resolution, backed either by anonymous cookies or a configured shared owner ID.

| Endpoint                             | HTTP Method | Description                                                       |
|------------------------------------|-------------|-------------------------------------------------------------------|
| `/api/agent/sessions`               | `POST`      | Create a new agent session with initial prompt and context.       |
| `/api/agent/sessions`               | `GET`       | List sessions scoped to the current authenticated/anonymous owner.|
| `/api/agent/sessions/[id]`          | `GET`       | Retrieve metadata and current status of a specific session.       |
| `/api/agent/sessions/[id]`          | `DELETE`    | Request cancellation of a running session by ID.                  |
| `/api/agent/sessions/[id]/events`   | `GET`       | Open a server-sent events (SSE) stream for real-time event replay.|

### Owner Scoping and Identity

API requests are scoped to an owner identity, which is resolved on every request via the request owner utilities. This identity can be:

- A fixed configured shared owner ID (for single-tenant deployments).
- An authenticated user ID.
- An anonymous UUID stored as an HTTP-only, SameSite cookie (`anonymous_id`).

If no valid cookie exists for anonymous users, a new UUID-v4 cookie is minted and returned [lib/server/agent-runtime/owner.ts:71-87](), [lib/workbench/workspace-actions.ts:19-24]().

Sources:
- [lib/server/agent-runtime/owner.ts:71-87]()
- [lib/workbench/workspace-actions.ts:19-24]()

---

## Lease Coordination and Background Execution Runner

Multiple application worker instances can concurrently run without stepping on each other's toes due to a PostgreSQL-backed lease mechanism. The lease guards mutable session state and secures exclusive background execution of the agent session’s runloop [lib/server/agent-runtime/runner.ts:1-7]().

### Worker Process Behavior

- Worker processes repeatedly poll for `queued` sessions.
- Claim sessions by acquiring lease tokens from the database.
- Progress the session runloop atomically, with changes persisted.
- Release or renew the lease token before timeout.
- Gracefully handle lease loss via the `AgentSessionLeaseLostError` to abort or reschedule work [packages/@openmaic/storage/src/agent-session/types.ts:183-195]().

### Critical Write Handling

To guard against inconsistent state when a lease is lost during a write, the utility function `writeRequiredSessionEntry(write, onLeaseLost)` wraps persistence calls and triggers lease loss callbacks as necessary [lib/server/agent-runtime/runner.ts:143-156]():

```typescript
export async function writeRequiredSessionEntry(
  write: () => Promise<void>,
  onLeaseLost: () => void,
): Promise<void> {
  try {
    await write();
  } catch (error) {
    if (isLeaseLostError(error)) {
      onLeaseLost();
      return;
    }
    throw error;
  }
}
```

This pattern ensures graceful recovery and robust state integrity during concurrent runtime work [lib/server/agent-runtime/runner.ts:1-7,131-156]().

Sources:
- [lib/server/agent-runtime/runner.ts:1-7,131-156]()
- [packages/@openmaic/storage/src/agent-session/types.ts:183-195]()

---

## Event Stream and Replay Architecture

The API exposes a Server-Sent Events (SSE) endpoint at `/api/agent/sessions/[id]/events` that streams a durable event transcript of the session’s lifecycle, agent messages, system status changes, and native pi-agent transcript events.

### Client Consumption

The client-side store fold (`lib/workbench/session-store.ts`) and stream hook consume this SSE stream, interpreting lifecycle event types and updating the workbench state store [lib/workbench/session-store.ts:3-23]().

This allows robust UI features that:

- Replay historical interactions on page load.
- Render live agent messaging and tooling results.
- Display lifecycle state changes in real time.

### Diagram: Event Streaming Flow (Natural Language Space to Code Entities)

```mermaid
graph TD
  UserInput["UserInput[\"User Chat Input or Tool Invocations\"]"] -->|"Append Event"| DBAgentEvents["PgAgentSessionStore[\"agent_session_events Table\"]"]
  DBAgentEvents -->|"SSE Stream"| EventSSERoute["/api/agent/sessions/:id/events Route"]
  EventSSERoute -->|"Push Frames"| UseWorkbenchStream["useWorkbenchStream Hook"]
  UseWorkbenchStream -->|"Update State"| WorkbenchStore["useWorkbenchStore (lib/workbench/session-store.ts)"]
  WorkbenchStore -->|"Render UI"| UIComponents["ChatTranscript and QuestionCard Components"]

  subgraph "Natural Language Space"
    UserInput
  end

  subgraph "Code Entity Space"
    DBAgentEvents
    EventSSERoute
    UseWorkbenchStream
    WorkbenchStore
    UIComponents
  end
```

Sources:
- [lib/workbench/session-store.ts:3-23]()
- [lib/server/agent-runtime/runner.ts:1-7]()

---

## Skills Management and Discovery

The Agent Runtime supports *skills* — reusable pedagogical templates or SOPs stored as Markdown files with YAML frontmatter. Skills augment agent generation by constraining outlines or providing domain-specific instructions [lib/server/agent-runtime/skills.ts:1-24]().

### Skill Structure and Sources

- Skills reside in designated directories containing `SKILL.md` [lib/server/agent-runtime/skills.ts:50-50]().
- Each skill includes metadata fields: `name`, `title`, `description` [lib/server/agent-runtime/skills.ts:68-81]().
- Skills may also include machine-checkable constraints on outline shape, scene counts, widget usage, etc [lib/server/agent-runtime/skills.ts:53-65]().

### Skill Discovery and Activation

- Loaded skills contribute to the system prompt via formatting functions [lib/server/agent-runtime/skills.ts:31-36]().
- Skills are activated upon successful reading of their `SKILL.md` files via native tools [lib/server/agent-runtime/skills.ts:91-96]().
- Constraints are post-checked against generated outlines and scenes to enforce pedagogical correctness [lib/server/agent-runtime/skills.ts:10-15]().

### Diagram: Skills Discovery and Integration (Natural Language Space to Code Entities)

```mermaid
graph TD
  SkillFile["SkillMarkdown[\"SKILL.md file in skills/agent-runtime/\"]"] -->|"FS Scan"| ScanSkills["listBuiltinSkills (lib/server/agent-runtime/skills.ts)"]
  ScanSkills -->|"Metadata Parse"| LoadedSkill["LoadedSkill Interface"]
  LoadedSkill -->|"Prompt Block"| PromptEngine["availableSkillsPromptBlock"]
  PromptEngine -->|"Pi Agent Invocation"| NativeSkillReadTool["createNativeSkillReadTool"]

  subgraph "Natural Language Space"
    SkillFile
  end

  subgraph "Code Entity Space"
    ScanSkills
    LoadedSkill
    PromptEngine
    NativeSkillReadTool
  end
```

Sources:
- [lib/server/agent-runtime/skills.ts:1-96]()
- [skills/agent-runtime/stage-design/SKILL.md:1-5]

---

## Owner Identity and Access Control

Requests under `/api/agent/*` are always scoped by an *owner identity* to isolate data per user or deployment.

### Owner Resolution Logic

Owner resolution follows precedence from authenticated context, shared deployment configuration, or anonymous fallback cookies [lib/server/agent-runtime/owner.ts:71-87]().

### Cookie Properties

- HTTP-only
- SameSite = Lax
- Path = `/`
- Valid for 30 days
- Secure attribute enabled in production unless disabled by environment (`COOKIE_SECURE=0`).

Sources:
- [lib/server/agent-runtime/owner.ts:71-87]()

---

## Startup Instrumentation and Background Initialization

At server process startup, `instrumentation.ts` registers background workers, validation routines for persistence, and session event buses [lib/server/agent-runtime/runner.ts:96-96]().

---

## Summary

The `/api/agent/*` Agent Runtime APIs provide OpenMAIC with a durable, scalable, and secure infrastructure to:

- Create and manage long-running interactive AI agent sessions.
- Maintain session histories and transactionally coordinate multi-process execution with PostgreSQL-backed leases [packages/@openmaic/storage/src/agent-session/pg.ts:91-118]().
- Stream real-time session events to client UIs through SSE [packages/@openmaic/storage/src/agent-session/types.ts:54-66]().
- Coordinate agent skills discovery, activation, and outline validation [lib/server/agent-runtime/skills.ts:1-24]().
- Secure session data per owner via anonymous cookies or shared owner config [lib/server/agent-runtime/owner.ts:71-87]().

---

# References and Sources

- [packages/@openmaic/storage/src/agent-session/pg.ts:91-118]()
- [packages/@openmaic/storage/src/agent-session/types.ts:11-19]()
- [packages/@openmaic/storage/src/agent-session/types.ts:54-66]()
- [packages/@openmaic/storage/src/agent-session/types.ts:183-195]()
- [lib/workbench/session-store.ts:3-23]()
- [lib/server/agent-runtime/runner.ts:1-7,131-156]()
- [lib/server/agent-runtime/owner.ts:71-87]()
- [lib/workbench/workspace-actions.ts:19-24]()
- [lib/server/agent-runtime/skills.ts:1-96]()
- [skills/agent-runtime/stage-design/SKILL.md:1-5]()

---

# Page: Stages & Materials APIs

# Stages & Materials APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/materials/route.ts](app/api/materials/route.ts)
- [app/api/stages/[id]/roster/route.ts](app/api/stages/[id]/roster/route.ts)
- [components/workbench/compose-extras.tsx](components/workbench/compose-extras.tsx)
- [components/workbench/workspace/WorkspaceChatPane.tsx](components/workbench/workspace/WorkspaceChatPane.tsx)
- [lib/pdf/mineru-parser.ts](lib/pdf/mineru-parser.ts)
- [lib/persistence/owner-bound-document-store.ts](lib/persistence/owner-bound-document-store.ts)
- [lib/persistence/owner-materials.ts](lib/persistence/owner-materials.ts)
- [lib/server/agent-runtime/owner-scoped-documents.ts](lib/server/agent-runtime/owner-scoped-documents.ts)
- [lib/server/material-extraction/document-images.ts](lib/server/material-extraction/document-images.ts)
- [lib/server/materials/extraction.ts](lib/server/materials/extraction.ts)
- [lib/server/materials/inline-images.ts](lib/server/materials/inline-images.ts)
- [lib/utils/base64.ts](lib/utils/base64.ts)
- [lib/workbench/first-message-session.ts](lib/workbench/first-message-session.ts)
- [tests/agent-runtime/_fake-document-store.ts](tests/agent-runtime/_fake-document-store.ts)
- [tests/agent-runtime/document-images.test.ts](tests/agent-runtime/document-images.test.ts)
- [tests/agent-runtime/materials-route.test.ts](tests/agent-runtime/materials-route.test.ts)
- [tests/agent-runtime/stage-roster-route.test.ts](tests/agent-runtime/stage-roster-route.test.ts)
- [tests/persistence/stage-access-fidelity.test.ts](tests/persistence/stage-access-fidelity.test.ts)
- [tests/server/material-extraction.pg.test.ts](tests/server/material-extraction.pg.test.ts)
- [tests/server/materials/inline-images.test.ts](tests/server/materials/inline-images.test.ts)
- [tests/workbench/stage-freshness-fetch.test.ts](tests/workbench/stage-freshness-fetch.test.ts)
- [tests/workbench/workspace-material-handover.test.ts](tests/workbench/workspace-material-handover.test.ts)

</details>



This page documents the HTTP API endpoints under `/api/stages/*`, `/api/materials/*`, and `/api/folders/*` that handle owner-scoped course lifecycle data, material uploads and extraction, asset storage, and course organization in OpenMAIC. It covers the detailed implementation, data flow, key classes and functions, and integration points.

---

## 1. Stages API (`/api/stages/*`)

The Stages API manages the owner-scoped CRUD lifecycle of classrooms ("stages"). A classroom is a high-level entity representing a course or lesson, which internally stores an ordered list of scenes (slides, quizzes, interactive content), agent profiles, and playback configurations.

### Implementation Details

- **Owner Scoping and Access Control**  
  Requests are scoped to an authenticated owner. Owner scoping is enforced by the storage middleware and `OwnerBoundDocumentStore` [lib/persistence/owner-bound-document-store.ts:1-79](), which resolves principal keys from request contexts, isolating access and modification to that user's classrooms.

- **Persistence Layer and Scene Sanity**  
  Stages are persisted using the `@openmaic/storage` package backed by PostgreSQL or browser IndexedDB. Document writes pass through `sanitizedDocument` which invokes `sanitizeSceneContent` to restrict slide HTML, shape text, and table cells to the renderer's allowed vocabulary [lib/persistence/owner-bound-document-store.ts:128-145]().

- **Operations**:
  - **Read**: Fetches classroom JSON, scenes, and outlines with transactional safety.
  - **Write**: Atomic updates to the whole classroom, verifying generation run lease fences via `mutationFence` [lib/persistence/owner-bound-document-store.ts:50-71]().
  - **Scene Fetch**: Reading specific scene definitions used in rendering and playback.

Sources:
- `lib/persistence/owner-bound-document-store.ts:1-179`

---

## 2. Materials & Assets API (`/api/materials/*`)

The Materials API supports ingestion, management, and extraction of uploaded educational content assets such as PDFs, images, audio, and video. It enables reliable upload handling, format validation, content extraction, and byte-level storage.

### 2.1. Upload Contract and Validation

- Uploads are owner-scoped and accept binary files via `POST /api/materials` [app/api/materials/route.ts:168-463]().  
- Important request headers:  
  - `content-type`: MIME type, which is normalized and validated by `resolveWorkbenchMaterialMime` from `lib/workbench/material-upload-policy.ts`. Unsupported MIME types yield an HTTP 415 response.  
  - `x-material-filename`: The original filename, sanitized via `materialFilename` [app/api/materials/route.ts:92-103]().  
- Size limits are enforced using max byte size caps defined in upload limits (`MATERIAL_DOCUMENT_UPLOAD_LIMIT`, `MATERIAL_MEDIA_UPLOAD_LIMIT`) [app/api/materials/route.ts:57-59]().
- The payload streams through a SHA-256 hasher and is saved to the material byte store atomically via `allocateOwnerMaterialBytes` and `publishOwnerMaterialUpload` [lib/persistence/owner-materials.ts:1-31]().

Sources:
- `app/api/materials/route.ts:1-168`
- `lib/persistence/owner-materials.ts:1-151`

### 2.2. MIME Normalization and Accepted Formats

- Supported formats are defined based on a curated registry in `lib/document/mime.ts`.  
- The workbench policy enumerates a whitelist of acceptable MIME types and extensions [lib/workbench/material-upload-policy.ts:11-74]().  
- MIME normalization handles browser quirks, mapping generic container MIME types to concrete ones by filename extension.

Sources:
- `lib/persistence/owner-materials.ts:1-151`

### 2.3. Owner Material Records & Byte Store

- Each uploaded material is represented by an `OwnerMaterialRecord` tied to an `ownerId` [lib/persistence/owner-materials.ts:131-150]().  
- The raw bytes are stored in a content-addressed byte store (`MaterialByteStore`), accessible by SHA-256 hash or object key (`ossKey`).

Sources:
- `lib/persistence/owner-materials.ts:1-151`

### 2.4. Listing and Retrieval

- `GET /api/materials` supports owner-scoped listing of global library uploads or session-scoped material listings via `sessionId`, `limit`, and `before` keyset pagination parameters [app/api/materials/route.ts:123-165]().

Sources:
- `app/api/materials/route.ts:1-168`

---

## 3. Folders API (`/api/folders/*`)

- This API provides a logical folder hierarchy to organize classrooms (stages) into user-defined categories.  
- It defines CRUD routes for folder creation, listing contents, renaming, and batch association of classrooms with folders.  
- Folders serve purely as metadata; classrooms themselves are always stored in the flat stage space with owner isolation.

Sources:
- `app/api/materials/route.ts:1-464`

---

## 4. Knowledge-Base & Material Extraction Pipeline

Materials undergo extraction to obtain text transcripts and parsed image derivatives as soon as they are uploaded [lib/server/materials/extraction.ts:1-25]().

### 4.1. PDF Extraction via MinerU and Compatibility

- Cloud and self-hosted MinerU parsers normalize outputs via `extractMinerUResult` [lib/pdf/mineru-parser.ts:1-122](), mapping markdown content, `content_list` bounding boxes, and extracted image maps.
- Remote image URLs returned by MinerU gateways are downloaded and inlined into data URLs using `inlineRemoteImages`, bounded by per-image limits and aggregate byte budgets [lib/server/materials/inline-images.ts:1-42]().

Sources:
- `lib/pdf/mineru-parser.ts:1-123`
- `lib/server/materials/inline-images.ts:1-163`

### 4.2. Document Image Rewriting and Derivation

- Owner extraction creates derivative image objects for each extracted visual asset (`document-images.ts`), rewriting markdown image references to `openmaic-derivative:<key>` targets using `rewriteImageReferences` [lib/server/material-extraction/document-images.ts:1-41]().

Sources:
- `lib/server/material-extraction/document-images.ts:1-158`

---

## 5. Asset Byte Model & Storage Coordination

- Pluggable byte stores (`MemoryByteStore`, PostgreSQL `PgAssetByteStore`, or S3 implementations) manage binary blobs using content addressing.
- Transactional locks prevent self-deadlocks on shared database connections by joining active transaction queryables when updating registry tables and blobs simultaneously [tests/server/material-extraction.pg.test.ts:64-93]().

Sources:
- `tests/server/material-extraction.pg.test.ts:1-93`
- `lib/persistence/owner-materials.ts:1-151`

---

## 6. Data Flow & Code Space Mapping Diagrams

Title: "Natural Language to Code Entity Space: Material Upload & Extraction"

```mermaid
graph TD
    Client["ClientRequest"] --> PostApi["POST /api/materials (app/api/materials/route.ts)"]
    PostApi --> Reserve["allocateOwnerMaterialBytes (lib/persistence/owner-materials.ts)"]
    Reserve --> ByteStore["MaterialByteStore.put (lib/server/materials/bytes.ts)"]
    ByteStore --> Publish["publishOwnerMaterialUpload (lib/persistence/owner-materials.ts)"]
    Publish --> Worker["runClaimedOwnerMaterialExtraction (lib/server/materials/extraction.ts)"]
    Worker --> MinerU["extractMinerUResult (lib/pdf/mineru-parser.ts)"]
    MinerU --> Inliner["inlineRemoteImages (lib/server/materials/inline-images.ts)"]
    Inliner --> Settle["settleOwnerMaterialExtraction (lib/persistence/owner-materials.ts)"]
```

Sources:
- `app/api/materials/route.ts:1-168`
- `lib/persistence/owner-materials.ts:1-31`
- `lib/pdf/mineru-parser.ts:1-14`
- `lib/server/materials/inline-images.ts:1-42`
- `lib/server/materials/extraction.ts:1-50`

Title: "Natural Language to Code Entity Space: Stage Persistence & Ownership"

```mermaid
graph TD
    Req["APIRequest"] --> Store["OwnerBoundDocumentStore (lib/persistence/owner-bound-document-store.ts)"]
    Store --> Sanitizer["sanitizeSceneContent (lib/server/sanitize-scene-content.ts)"]
    Sanitizer --> Meta["claimStageMeta / tombstoneStageMeta (lib/persistence/stage-meta.ts)"]
    Meta --> PgDoc["PgDocumentStore (packages/@openmaic/storage/document/pg.ts)"]
    PgDoc --> DB[(PostgreSQL Database)]
```

Sources:
- `lib/persistence/owner-bound-document-store.ts:1-145`
- `lib/persistence/stage-meta.ts:34-38`

---

## 7. Key Functions and Classes Summary

| Name | Role | Location / Lines |
|---|---|---|
| `OwnerBoundDocumentStore` | Owner-scoped document store enforcing mutation fences and scene sanitization | `lib/persistence/owner-bound-document-store.ts:50-145` |
| `resolveWorkbenchMaterialMime` | Normalizes and validates uploaded material MIME types | `lib/workbench/material-upload-policy.ts:60-65` |
| `allocateOwnerMaterialBytes` | Reserves storage slots and quotas for raw binary uploads | `lib/persistence/owner-materials.ts:32-45` |
| `extractMinerUResult` | Parses MinerU markdown, image maps, and content list structures | `lib/pdf/mineru-parser.ts:14-122` |
| `inlineRemoteImages` | Securely downloads and inlines remote image URLs from extraction outputs | `lib/server/materials/inline-images.ts:58-82` |
| `rewriteImageReferences` | Rewrites document image references to use derivative tokens | `lib/server/material-extraction/document-images.ts:42-58` |
| `PgDocumentStore` | PostgreSQL-backed document and stage persistence provider | `packages/@openmaic/storage/document/pg.ts:1-20` |

Sources:
- `lib/persistence/owner-bound-document-store.ts:50-145`
- `lib/persistence/owner-materials.ts:32-45`
- `lib/pdf/mineru-parser.ts:14-122`
- `lib/server/materials/inline-images.ts:58-82`
- `lib/server/material-extraction/document-images.ts:42-58`

---

# Page: Content Types & Scene Formats

# Content Types & Scene Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/document-store/validators.ts](lib/document-store/validators.ts)
- [lib/pbl/legacy/read.ts](lib/pbl/legacy/read.ts)
- [lib/pbl/v2/types.ts](lib/pbl/v2/types.ts)
- [lib/types/stage.ts](lib/types/stage.ts)
- [lib/types/widgets.ts](lib/types/widgets.ts)
- [packages/@openmaic/dsl/scripts/gen-schema.mjs](packages/@openmaic/dsl/scripts/gen-schema.mjs)
- [packages/@openmaic/dsl/src/pbl.ts](packages/@openmaic/dsl/src/pbl.ts)
- [packages/@openmaic/generation/src/outline-types.ts](packages/@openmaic/generation/src/outline-types.ts)
- [tests/document-store/persistence.test.ts](tests/document-store/persistence.test.ts)
- [tests/generation/diagram-node-constraints.test.ts](tests/generation/diagram-node-constraints.test.ts)
- [tests/pbl/v2/types.test.ts](tests/pbl/v2/types.test.ts)

</details>



This page provides an overview of OpenMAIC's educational content types and their underlying scene format structures. It describes the primary scene types—Slides, Quiz, Interactive, and Project-Based Learning (PBL)—highlighting their distinct roles in assembling a modern interactive classroom. Each scene type encapsulates specific content models and interaction paradigms suited to different pedagogical needs.

For full technical details on the generation pipeline producing these scenes and their runtime execution, see [Classroom Generation Pipeline](#3.1) and [Playback Engine & Actions](#3.3).

---

## Overview

OpenMAIC organizes classroom content into **scenes**, which are discrete units of educational material within a `Stage` (classroom or course) [lib/types/stage.ts:1-120](). Each scene models a page or step in the lesson and includes both **content** and optional **actions** governing behavior during playback.

The system supports primary scene types defined by the contract and app extensions [lib/types/stage.ts:12-36]():

| Scene Type     | Purpose                       | Key Features                                                 |
|----------------|-------------------------------|--------------------------------------------------------------|
| **Slides**     | Content presentation          | Rich visual/text elements, narration with TTS, spotlights, and laser pointer actions |
| **Quiz**       | Assessment                   | Structured questions (single/multiple choice, short answer), AI grading, feedback |
| **Interactive**| Hands-on learning            | Self-contained HTML simulations with embedded widgets like physics engines, diagrams, games, code editors |
| **PBL**        | Project-based collaborative work | Role assignment, issue boards, AI-guided Q&A and judging, learner state persistence, MCP tool integration |

Each of these content types is implemented as a discriminated union variant in the scene's `content` payload, tightly structured and validated by the `@openmaic/dsl` contract and app types [lib/types/stage.ts:80-90](), [packages/@openmaic/dsl/scripts/gen-schema.mjs:15-20](), [packages/@openmaic/dsl/src/pbl.ts:152-164]().

---

## Scene Type Taxonomy

The following diagram bridges natural language concepts of classroom content with the precise code entities representing scenes and their content inside the core type definitions. 

### Natural Language to Code Entity Space: Scene Structure

```mermaid
graph TB
    Classroom["Stage (classroom/course) [AppScene type]"]
    
    Classroom --> Scenes["scenes: AppScene[] array"]
    
    Scenes --> SlidesScene["AppScene (type='slide')"]
    Scenes --> QuizScene["AppScene (type='quiz')"]
    Scenes --> InteractiveScene["AppScene (type='interactive')"]
    Scenes --> PBLScene["AppScene (type='pbl')"]
    
    SlidesScene --> SlidesContent["SlideContent (canvas, elements)"]
    SlidesScene --> Actions["actions: Action[] (e.g. spotlight, speech)"]
    
    QuizScene --> QuizContent["QuizContent (questions, answers)"]
    
    InteractiveScene --> InteractiveContent["InteractiveContent (html, url, widgetConfig)"]
    
    PBLScene --> PBLContent["PBLContent / PBLProjectV2 (roles, milestones, chat, issue boards)"]
```

This structure is implemented in the generic `AppScene` type and related discriminated unions [lib/types/stage.ts:80-112](), [packages/@openmaic/dsl/scripts/gen-schema.mjs:15-20]().

Sources:  
[lib/types/stage.ts:1-120](),  
[packages/@openmaic/dsl/src/pbl.ts:1-205]().

---

## Common Scene Structure

All scenes implement a core interface with shared fields such as `id`, `title`, `order`, `type`, and `content`. The `content` field discriminates subtypes and shapes the scene payload precisely.

```mermaid
classDiagram
    class AppScene {
        <<interface>>
        +string id
        +string stageId
        +SceneType type
        +string title
        +number order
        +SceneContent content
        +Action[] actions
    }
    
    class SlideContent {
        +type: "slide"
        +Slide canvas
    }
    
    class QuizContent {
        +type: "quiz"
        +QuizQuestion[] questions
    }
    
    class InteractiveContent {
        +type: "interactive"
        +string? url
        +string? html
        +WidgetConfig? widgetConfig
    }
    
    class PBLContent {
        +type: "pbl"
        +PBLV3Reference? projectV3
        +PBLProject? projectV2
        +object? projectConfig
    }
    
    AppScene --> SlideContent : content if type = "slide"
    AppScene --> QuizContent : content if type = "quiz"
    AppScene --> InteractiveContent : content if type = "interactive"
    AppScene --> PBLContent : content if type = "pbl"
```

The above contract ensures consistent data shape for the UI renderer, player engine, and data stores [lib/types/stage.ts:80-112](), [lib/types/widgets.ts:202-208](), [packages/@openmaic/dsl/src/pbl.ts:152-164](). Actions are optional and specify verbs or interactions tied to scene elements.

Sources:  
[lib/types/stage.ts:1-112](),  
[lib/types/widgets.ts:202-208](),  
[packages/@openmaic/dsl/src/pbl.ts:1-205]().

---

## Scene Generation & Storage

Scenes are created and manipulated during the generation pipeline that converts a classroom outline into a concrete `Stage` document. The utility `makeScene` consolidates scene objects from their content and metadata [lib/types/stage.ts:144-149]().

Before persistence, scenes are normalized and validated against the strict contract defined by `@openmaic/dsl` and app-layer validators, ensuring data consistency and preventing runtime errors [lib/document-store/validators.ts:28-110]().

### Natural Language to Code Entity Space: Scene Storage & Validation

```mermaid
graph LR
    DocStore["DocumentStore (@openmaic/storage)"]
    Validator["validateAppScene(scene)"]
    SceneRouter["SceneType routing (slide/quiz/interactive/pbl)"]
    Generator["Scene generator (makeScene)"]
    
    Generator --> DocStore
    DocStore --> Validator
    Validator --> SceneRouter
```

This workflow promotes a robust and modular system where scene content can be composed, checked, and used confidently by downstream components [lib/types/stage.ts:144-149](), [lib/document-store/validators.ts:28-110]().

Sources:  
[lib/types/stage.ts:144-149](),  
[lib/document-store/validators.ts:28-110]().

---

## Scene Content Elements by Type

OpenMAIC supports four primary scene content types. Each type has specific structures, features, and typical use cases.

### Slides Scenes

Slides are rich multimedia presentation pages composed of various elements such as text boxes, shapes, images, tables, and charts. They support special playback actions like TTS narration, spotlighting elements, and laser pointer gestures to enhance engagement.

For detailed explanation of slide structure, elements, playback actions, and the rendering pipeline, see [Slides Scenes](#6.1). The contract types are defined in `@openmaic/dsl` and re-exported via `lib/types/stage.ts` [lib/types/stage.ts:23-36]().

### Quiz Scenes

Quizzes provide interactive knowledge checks with support for question types including single-choice, multiple-choice, and short-answer formats. AI grading evaluates answers and returns feedback to learners dynamically.

For comprehensive details on quiz question modeling, grading logic, and feedback mechanisms, see [Quiz Scenes](#6.2).

### Interactive Scenes

Interactive scenes embed self-contained HTML-based simulations or applets, enabling hands-on exploration of concepts through physics simulations, flowcharts, code editors, 3D visualizations, and more [lib/types/widgets.ts:202-208](). These are rendered within an iframe sandbox by the runtime to maintain isolation and security.

For specifics on the interactive content format, supported widget types, and iframe runtime hosting/pooling, see [Interactive Scenes](#6.3). The base types reside in `@openmaic/dsl` and `lib/types/widgets.ts` [lib/types/widgets.ts:5-10](), [lib/types/widgets.ts:202-208]().

### Project-Based Learning (PBL)

PBL scenes support role-based collaborative projects featuring issue boards, microtask workflows, and AI agents acting as Instructor, Simulator, and Evaluator to assist learners [lib/pbl/v2/types.ts:1-50](). The PBL v2 runtime manages learner state, task drain, hydration, and document persistence to enable long-term project tracking.

For in-depth documentation of PBL scene structure, roles, milestones, tools, and session management, see [Project-Based Learning (PBL) v2](#6.4). Furthermore, the advanced workflow is detailed in [Project-Based Learning (PBL) v3 Runtime](#6.5). The rich types and logic are defined in `@openmaic/dsl` and `@/lib/pbl/v2/types` [packages/@openmaic/dsl/src/pbl.ts:1-205](), [lib/pbl/v2/types.ts:1-100]().

---

## Summary

OpenMAIC's scene format design provides a flexible yet rigorously structured foundation for delivering diverse pedagogical content within interactive classrooms. Scenes are first-class citizens in the platform, encapsulating presentation, assessment, interactivity, and collaborative learning.

For detailed technical specifications and implementation, please consult the respective child pages dedicated to each scene type.

| Scene Type | Child Page Reference            |
|------------|--------------------------------|
| Slides     | [Slides Scenes](#6.1)           |
| Quiz       | [Quiz Scenes](#6.2)             |
| Interactive| [Interactive Scenes](#6.3)      |
| PBL v2     | [Project-Based Learning (PBL) v2](#6.4) |
| PBL v3     | [Project-Based Learning (PBL) v3 Runtime](#6.5) |

Sources:  
[lib/types/stage.ts:1-120](),  
[lib/types/widgets.ts:1-208](),  
[lib/document-store/validators.ts:28-110](),  
[packages/@openmaic/dsl/src/pbl.ts:1-205](),  
[lib/pbl/v2/types.ts:1-100]()

---

# Page: Slides Scenes

# Slides Scenes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/stage-meta/[stageId]/route.ts](app/api/stage-meta/[stageId]/route.ts)
- [components/slide-renderer/Editor/LaserOverlay.tsx](components/slide-renderer/Editor/LaserOverlay.tsx)
- [components/slide-renderer/Editor/SpotlightOverlay.tsx](components/slide-renderer/Editor/SpotlightOverlay.tsx)
- [components/slide-renderer/Editor/motion-descriptor-adapter.ts](components/slide-renderer/Editor/motion-descriptor-adapter.ts)
- [components/slide-renderer/components/element/ImageElement/BaseImageElement.tsx](components/slide-renderer/components/element/ImageElement/BaseImageElement.tsx)
- [components/slide-renderer/components/element/ImageElement/index.tsx](components/slide-renderer/components/element/ImageElement/index.tsx)
- [components/slide-renderer/components/element/VideoElement/BaseVideoElement.tsx](components/slide-renderer/components/element/VideoElement/BaseVideoElement.tsx)
- [components/slide-renderer/components/element/VideoElement/index.tsx](components/slide-renderer/components/element/VideoElement/index.tsx)
- [lib/choreography/descriptors/spotlight.ts](lib/choreography/descriptors/spotlight.ts)
- [lib/video-export/emit-hyperframes/effects.ts](lib/video-export/emit-hyperframes/effects.ts)
- [packages/@openmaic/generation/README.md](packages/@openmaic/generation/README.md)
- [packages/@openmaic/generation/package.json](packages/@openmaic/generation/package.json)
- [packages/@openmaic/generation/src/generation-retry.ts](packages/@openmaic/generation/src/generation-retry.ts)
- [packages/@openmaic/generation/src/index.ts](packages/@openmaic/generation/src/index.ts)
- [packages/@openmaic/generation/src/scene-generator.ts](packages/@openmaic/generation/src/scene-generator.ts)
- [packages/@openmaic/generation/src/scene-prompts.ts](packages/@openmaic/generation/src/scene-prompts.ts)
- [packages/@openmaic/generation/test/render-scene-prompt.test.ts](packages/@openmaic/generation/test/render-scene-prompt.test.ts)
- [packages/@openmaic/generation/test/scene-content-output-failures.test.ts](packages/@openmaic/generation/test/scene-content-output-failures.test.ts)
- [packages/@openmaic/generation/test/scene-content-prompt-failures.test.ts](packages/@openmaic/generation/test/scene-content-prompt-failures.test.ts)
- [packages/@openmaic/generation/test/scene-generation.test.ts](packages/@openmaic/generation/test/scene-generation.test.ts)
- [packages/@openmaic/generation/test/scene-generator-image-mapping.test.ts](packages/@openmaic/generation/test/scene-generator-image-mapping.test.ts)
- [packages/@openmaic/generation/test/type-surface.test.ts](packages/@openmaic/generation/test/type-surface.test.ts)
- [tests/components/slide-renderer/motion-descriptor-adapter.test.ts](tests/components/slide-renderer/motion-descriptor-adapter.test.ts)
- [tests/video-export/__snapshots__/emit-hyperframes.test.ts.snap](tests/video-export/__snapshots__/emit-hyperframes.test.ts.snap)

</details>



Slides Scenes serve as the foundational content type in OpenMAIC, engineered to deliver structured educational material via visual elements and synchronized multi-agent interactions. They transform static presentation concepts into dynamic, interactive learning experiences by binding rich-media elements with teaching actions such as TTS narration, spatial spotlights, laser pointers, and video playback.

The underlying slide object model, structural validators, and normalizers are encapsulated in the `@openmaic/dsl` package as a pure, zero-dependency contract keystone shared by the renderer, importers, and AI generation pipelines [packages/@openmaic/dsl/README.md:1-10](). Scene generation primitives are provided by `@openmaic/generation` using injected model functions (`AICallFn`) [packages/@openmaic/generation/README.md:1-12]().

---

## Slide Scene Data Structure & Schema

The structure of a slide scene is governed by the `SlideContent` and `Scene` types. A scene container coordinates visual elements on a primary canvas alongside a behavioral timeline composed of discrete playback verbs (`Action[]`). This defines the section of a classroom lesson dedicated to slides, specifying visual layout, content elements, and interactive actions [packages/@openmaic/dsl/src/stage.ts:182-192](), [packages/@openmaic/dsl/src/action.ts:28-43]().

### Scene Composition Hierarchy

```mermaid
graph TB
    subgraph "Scene Container"
        Scene["Scene"] --> SceneContent["SceneContent (SlideContent)"]
        Scene --> Actions["Action[] (playback verbs)"]
    end

    subgraph "Slide Layout & Canvas"
        SceneContent --> Slide["Slide"]
        Slide --> CanvasWidth["viewportSize: 1000"]
        Slide --> CanvasHeight["viewportRatio: 0.5625"]
        Slide --> Theme["SlideTheme"]
        Slide --> Elements["PPTElement[]"]
    end

    subgraph "PPTElement Variants"
        Elements --> PPTTextElement["PPTTextElement"]
        Elements --> PPTImageElement["PPTImageElement"]
        Elements --> PPTShapeElement["PPTShapeElement"]
        Elements --> PPTLineElement["PPTLineElement"]
        Elements --> PPTTableElement["PPTTableElement"]
        Elements --> PPTLatexElement["PPTLatexElement"]
        Elements --> PPTVideoElement["PPTVideoElement"]
    end
```

This design allows the scene to hold complex slide content with a strongly typed canvas model (`Slide`), enabling detailed control and rendering of presentation elements.

Sources: [packages/@openmaic/dsl/src/stage.ts:182-192](), [packages/@openmaic/dsl/src/slides.ts:20-80](), [packages/@openmaic/dsl/src/action.ts:28-43]()

---

## Element Types & Normalization Layer

OpenMAIC defines visual slide content through multiple element types sharing common base geometry properties (`id`, `left`, `top`, `width`, `height`, `rotate`). Each element type encapsulates specific data needed for rendering and interaction, such as text content, image sources, or video tracks [skills/agent-runtime/slide-dsl/SKILL.md:36-40]().

To ensure consistent rendering and structural correctness despite input heterogeneity (e.g., AI outputs or imports), the system applies a pure, dependency-free normalization layer via the `normalizeElement` function and corresponding canonical `ELEMENT_DEFAULTS`. This process fills in required default values, derives geometry-related fields, validates shapes, and handles aspect-ratio reconciliation for images [packages/@openmaic/dsl/src/normalize.ts:79-103](), [packages/@openmaic/generation/test/scene-generator-image-mapping.test.ts:89-153]().

### Core Visual Element Types

| Element Type | TypeScript Interface      | Key Fields & Defaults                                                      | Notes on Normalization & Geometry Derivation                 |
|--------------|---------------------------|---------------------------------------------------------------------------|---------------------------------------------------------------|
| **Text**     | `PPTTextElement`          | `content`, `defaultFontName` (default: "Microsoft YaHei"), `defaultColor` | Fills missing font and color defaults; passes through content |
| **Image**    | `PPTImageElement`         | `src`, `fixedRatio` (default: true), `clip`, `radius`                     | Enforces fixed aspect ratio; clip and mask shape normalized   |
| **Shape**    | `PPTShapeElement`         | `fill` (default: "#5b9bd5"), `fixedRatio` (default: false), `path`, `viewBox`, `text` | Derives SVG path & viewbox from spatial dimensions           |
| **Line**     | `PPTLineElement`          | `start`, `end`, `color` (default: "#333333"), `style` (default: "solid")  | Derives local start/end points relative to element box        |
| **Table**    | `PPTTableElement`         | `data`, `colWidths`, `rowHeights`, `cellMinHeight`, `outline`             | Supports merged cells, padding, and theme-aware background    |
| **Latex**    | `PPTLatexElement`         | `latex`, `html`, `color`                                                  | Holds both raw LaTeX and rendered HTML snapshot               |
| **Video**    | `PPTVideoElement`         | `src`, `poster`, `loop`, `muted`                                          | Controlled exclusively by playback store via `play_video`     |

Sources: [packages/@openmaic/dsl/src/normalize.ts:79-103](), [components/slide-renderer/components/element/VideoElement/BaseVideoElement.tsx:28-31]()

### Normalization & Image Mapping Workflow

```mermaid
graph LR
  A["Raw element input (AI/Importer)"] --> B["normalizeElement()"]
  B --> C["Apply ELEMENT_DEFAULTS"]
  B --> D["Validate Shape Geometry"]
  B --> E["Resolve Image/Video IDs via resolveImageIds()"]
  E --> F["Normalized element conforming to DSL contract"]
```

Sources: [packages/@openmaic/dsl/src/normalize.ts:79-103](), [packages/@openmaic/generation/src/scene-generator.ts:8-20]()

### Natural Language to Code Entity Mapping: Elements

```mermaid
graph LR
    subgraph "Natural Language Space"
        TextElementPrompt["'text' element prompt"]
        ShapeElementSpecs["'shape' element specs"]
        VideoElementPrompt["'video' media prompt"]
    end

    subgraph "Code Entity Space"
        PPTTextElement["PPTTextElement"]
        PPTShapeElement["PPTShapeElement"]
        PPTVideoElement["PPTVideoElement"]
        ELEMENT_DEFAULTS["ELEMENT_DEFAULTS"]
        normalizeElement["normalizeElement()"]
        validateScene["validateScene()"]
    end

    TextElementPrompt -->|parsed into| PPTTextElement
    ShapeElementSpecs -->|parsed into| PPTShapeElement
    VideoElementPrompt -->|parsed into| PPTVideoElement

    PPTTextElement -->|processed by| normalizeElement
    PPTShapeElement -->|processed by| normalizeElement
    PPTVideoElement -->|processed by| normalizeElement

    normalizeElement -->|applies| ELEMENT_DEFAULTS
    normalizeElement -->|ensures validity for| validateScene
```

Sources: [packages/@openmaic/dsl/src/normalize.ts:79-103](), [packages/@openmaic/dsl/src/validate.ts:1-30]()

---

## Action System & Playback Verbs

Slide playback in OpenMAIC is choreographed through a rich set of `Action` types representing user-visible instructions over time. Actions are discrete verbs such as narration text-to-speech (TTS), spatial spotlights, laser pointer cues, video playback triggers, and multi-agent whiteboard drawing operations [packages/@openmaic/dsl/src/action.ts:1-35]().

### Action Categories and Their Roles

| Category             | Action Types / Interfaces                   | Description & Key Fields                                       |
|----------------------|--------------------------------------------|---------------------------------------------------------------|
| **Speech Narration**  | `SpeechAction`                             | Carries `text` for TTS and optional `audioId` to use pre-recorded audio |
| **Visual Focus**      | `SpotlightAction`, `LaserAction`          | Target an element by `elementId` for spotlight or laser effects |
| **Media Playback**    | `PlayVideoAction`                          | Triggers playback of a `PPTVideoElement` via `elementId`      |
| **Whiteboard Overlays** | `wb_open`, `wb_draw_text`, `wb_draw_shape`, `wb_draw_chart`, `wb_draw_latex`, `wb_draw_table`, `wb_draw_line`, `wb_draw_code`, `wb_close` | Enable a synchronous, multi-agent live drawing session overlay on slides |
| **Interaction Widgets** | `widget_highlight`, `widget_setState`, etc. | Control interactive extensions embedded in slides             |

Sources: [packages/@openmaic/dsl/src/action.ts:28-193](), [components/slide-renderer/components/element/VideoElement/BaseVideoElement.tsx:28-31]()

### Spotlight Choreography & Motion Descriptors

Spatial focus is implemented using motion descriptors such as `spotlightV1` (`lib/choreography/descriptors/spotlight.ts`). The spotlight overlay uses DOM measurement (`getBoundingClientRect`) to compute element coordinates dynamically, mapping them into an SVG coordinate system (`0-100` viewBox) to punch a rounded cutout over a dimmed full-screen rect [components/slide-renderer/Editor/SpotlightOverlay.tsx:49-80](), [lib/choreography/descriptors/spotlight.ts:4-17]().

```mermaid
graph LR
    subgraph "Natural Language Space"
        SpotlightCommand["'focus element' narration verb"]
        LaserPointerCommand["'point at code' instruction"]
    end

    subgraph "Code Entity Space"
        SpotlightAction["SpotlightAction"]
        LaserAction["LaserAction"]
        spotlightV1["spotlightV1 (AnimationDescriptor)"]
        SpotlightOverlay["SpotlightOverlay.tsx"]
    end

    SpotlightCommand -->|generates| SpotlightAction
    LaserPointerCommand -->|generates| LaserAction

    SpotlightAction -->|drives animation via| spotlightV1
    spotlightV1 -->|rendered by| SpotlightOverlay
```

Sources: [components/slide-renderer/Editor/SpotlightOverlay.tsx:36-80](), [lib/choreography/descriptors/spotlight.ts:26-31]()

---

## Rendering Pipeline & Component Contracts

Slide scenes are rendered in multiple UI contexts: classroom playback, thumbnails, and the Pro-mode slide editor. The renderer package `@openmaic/renderer` and UI components consume the DSL contract to render elements on a canvas with strict, well-defined component mappings.

### Media & Video Element Rendering

Video elements (`BaseVideoElement`) are controlled exclusively by the canvas store via the `play_video` action and never autoplay spontaneously, ensuring synchronization with instructor pacing. They handle media generation states (pending, disabled, failed with retry options) [components/slide-renderer/components/element/VideoElement/BaseVideoElement.tsx:28-56]().

### Table Rendering Architecture

The `PPTTableElement` type renders table content using the `StaticTable` React component, which handles merged cells, border styles, and adaptive cell dimensions per row and column, applying theme colors intelligently [components/slide-renderer/components/element/TableElement/StaticTable.tsx:16-159]().

```mermaid
graph TB
    subgraph "Rendering Pipeline"
        PPTTableElement --> StaticTable["StaticTable.tsx"]
        StaticTable --> getHiddenCells["Cell merging & clipping"]
        StaticTable --> getTextStyle["Theme-aware typography"]
        StaticTable --> RenderHTML["HTML Table Markup (table, tbody, tr, td)"]
    end
```

Sources: [components/slide-renderer/components/element/TableElement/StaticTable.tsx:16-159](), [components/slide-renderer/components/element/VideoElement/BaseVideoElement.tsx:32-91]()

---

## Data Flow Overview in Slides Scenes

```mermaid
flowchart TD
    NL["Natural Language Input / Prompts"] --> Gen["@openmaic/generation Pipeline"]
    Gen --> DSL["@openmaic/dsl (Data Contract)"]
    DSL --> Norm["normalizeElement() / validateScene()"]
    Norm --> Store["Persistence (IndexedDB / PostgreSQL Server)"]
    Store --> Renderer["@openmaic/renderer & React UI Components"]
    Renderer --> Playback["Playback Engine (Action Executor & SpotlightOverlay)"]
    Playback --> Agents["Multi-Agent Orchestration"]
```

- The slide content schema from `@openmaic/dsl` serves as the authoritative data contract.
- `normalizeElement` enforces content defaults, shape path bounds, and aspect ratios.
- Validated scenes persist in local IndexedDB or server-backed PostgreSQL stores.
- Renderers paint elements onto slide canvases using React components (`BaseImageElement`, `BaseVideoElement`, `StaticTable`, etc.).
- The playback engine processes `Action[]` streams, synchronizing TTS speech, spotlight choreography, laser pointers, and whiteboard animations.

Sources: [packages/@openmaic/dsl/src/stage.ts:182-192](), [packages/@openmaic/generation/src/scene-generator.ts:8-20](), [components/slide-renderer/Editor/SpotlightOverlay.tsx:36-80]()

---

# Summary

Slides Scenes in OpenMAIC are highly structured, data-driven objects coupling visual canvas elements (`PPTElement[]`) with a robust playback action system (`Action[]`) supporting TTS narration, spatial spotlight choreography, laser pointers, video playback, and whiteboard overlays. Implemented via contracts in `@openmaic/dsl` and rendered with React components, they guarantee cross-platform consistency during AI generation, live classroom playback, and video export.

Sources:
- [packages/@openmaic/dsl/README.md:1-10]()
- [packages/@openmaic/generation/README.md:1-12]()
- [packages/@openmaic/dsl/src/stage.ts:182-192]()
- [packages/@openmaic/dsl/src/action.ts:28-43]()
- [packages/@openmaic/dsl/src/normalize.ts:79-103]()
- [components/slide-renderer/components/element/VideoElement/BaseVideoElement.tsx:28-91]()
- [components/slide-renderer/Editor/SpotlightOverlay.tsx:36-80]()
- [lib/choreography/descriptors/spotlight.ts:4-31]()

---

# Page: Quiz Scenes

# Quiz Scenes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/edit/surfaces/quiz/QuestionCard.tsx](components/edit/surfaces/quiz/QuestionCard.tsx)
- [components/scene-renderers/quiz-view.tsx](components/scene-renderers/quiz-view.tsx)
- [lib/export/latex-to-omml.ts](lib/export/latex-to-omml.ts)
- [lib/markdown/safe-math-plugin.ts](lib/markdown/safe-math-plugin.ts)
- [lib/quiz/grading.ts](lib/quiz/grading.ts)
- [lib/quiz/math-text.ts](lib/quiz/math-text.ts)
- [packages/@openmaic/generation/templates/quiz-content/system.md](packages/@openmaic/generation/templates/quiz-content/system.md)
- [packages/@openmaic/generation/templates/quiz-content/user.md](packages/@openmaic/generation/templates/quiz-content/user.md)
- [packages/@openmaic/generation/test/normalize-quiz-options.test.ts](packages/@openmaic/generation/test/normalize-quiz-options.test.ts)
- [tests/export/latex-to-omml.test.ts](tests/export/latex-to-omml.test.ts)
- [tests/quiz-answer-key.test.ts](tests/quiz-answer-key.test.ts)
- [tests/quiz/math-text.test.ts](tests/quiz/math-text.test.ts)

</details>



## Purpose and Scope

Quiz Scenes are interactive assessment components within OpenMAIC classrooms that test user comprehension through structured questions and automated grading. They support multiple interaction modes including selection-based and free-text inputs, utilizing a hybrid of local logic and AI-driven semantic evaluation for grading. These scenes are generated as part of the classroom generation pipeline and rendered using specialized React components.

This page documents the quiz structure including question types, math text handling, AI grading mechanisms, persistence, and internal component and data flow details.

For information about other scene types, see [Slides Scenes (6.1)](6.1), [Interactive Scenes (6.3)](6.3), and [Project-Based Learning (6.4)](6.4).

Sources:  
[components/scene-renderers/quiz-view.tsx:1-54](),  
[lib/quiz/grading.ts:1-10]()

---

## Question Types

OpenMAIC quiz scenes support three primary question types, each with distinct data structures and grading mechanisms:

| Type            | Identifier     | UI Input Method       | Grading Method                                     |
|-----------------|----------------|-----------------------|---------------------------------------------------|
| Single Choice   | `single`       | Radio buttons         | Exact match via `gradeChoiceQuestions`            |
| Multiple Choice | `multiple`     | Checkboxes            | Order-independent set comparison                   |
| Short Answer    | `short_answer` | Free text textarea    | AI semantic evaluation via LLM and `/api/quiz-grade` |

### Details

- **Single and Multiple Choice** questions have predefined options labeled with uppercase letters (`A-Z`), enforcing a strict contract where the `value` is always an uppercase letter used as the selection key; the `label` is the displayed textual content [packages/@openmaic/generation/templates/quiz-content/system.md:91-99]().
- **Short Answer** questions have an open-ended text input. They include a detailed grading rubric (`commentPrompt`) used for AI evaluation, allowing semantic and partial credit grading [packages/@openmaic/generation/templates/quiz-content/system.md:61-74]().

This structure is encoded in the generation pipeline prompt templates and validated during scene content normalization to avoid swapped fields or invalid option shapes [packages/@openmaic/generation/test/normalize-quiz-options.test.ts:122-214]().

Sources:  
[lib/quiz/grading.ts:28-31](),  
[components/scene-renderers/quiz-view.tsx:47](),  
[packages/@openmaic/generation/templates/quiz-content/system.md:1-169](),  
[packages/@openmaic/generation/test/normalize-quiz-options.test.ts:122-214]()

---

## Technical Architecture

### Data Flow and Entity Mapping

The quiz scene ties together UI rendering, math formatting, grading logic, and data persistence layers. The following diagram maps natural language quiz concepts to specific code entities and storage components:

```mermaid
graph TD
    subgraph "NaturalLanguageSpace" 
        NL_Single["SingleChoiceEvaluation"]
        NL_Multi["MultipleChoiceEvaluation"]
        NL_AI["AIShortAnswerGrading"]
        NL_Math["MathExpressionFormatting"]
    end

    subgraph "CodeEntitySpace"
        GCQ["gradeChoiceQuestions<br/>(lib/quiz/grading.ts)"]
        GSA["gradeShortAnswerQuestion<br/>(components/scene-renderers/quiz-view.tsx)"]
        QV["QuizView Component<br/>(components/scene-renderers/quiz-view.tsx)"]
        QMT["QuizMathText<br/>(components/scene-renderers/quiz-view.tsx)"]
        RMT["renderQuizMathText<br/>(lib/quiz/math-text.ts)"]
    end

    subgraph "StorageSpace"
        DR["writeDraftRecovery<br/>(lib/quiz/persistence.ts)"]
        LS["localStorage Mechanism<br/>(Crash Recovery Journal)"]
    end

    NL_Single --> GCQ
    NL_Multi --> GCQ
    NL_AI --> GSA
    NL_Math --> RMT

    QV --> GCQ
    QV --> GSA
    QV --> QMT
    QMT --> RMT
    QV --> DR
    DR --> LS
```

This abstraction illustrates how user answers translate through UI components and grading functions, and how quiz state synchronizes with localStorage-backed recovery and persistent storage.

Sources:  
[components/scene-renderers/quiz-view.tsx:20-44](),  
[lib/quiz/grading.ts:28-89](),  
[lib/quiz/persistence.ts:1-40](),  
[lib/quiz/math-text.ts:1-56]()

---

## Grading Mechanisms

### 1. Local Choice Grading

`single` and `multiple` choice questions are graded synchronously on the client using local exact-match logic.

- `gradeChoiceQuestions` compares the user's selected option values with the correct answer keys [lib/quiz/grading.ts:67-89]().
- Uses ordering-agnostic set equality (`arraysEqual`) for multiple-choice [lib/quiz/grading.ts:11-16]().
- Respects the strict option contract where correct answers and selections must be the single uppercase letter values [packages/@openmaic/generation/templates/quiz-content/system.md:91-99]().
- Resolves legacy label-based stored keys to values via `resolveAnswerKeyToValue` only at review time to prevent spurious matches [lib/quiz/grading.ts:33-54]().

Sources:  
[lib/quiz/grading.ts:11-16](),  
[lib/quiz/grading.ts:33-89](),  
[packages/@openmaic/generation/templates/quiz-content/system.md:91-99]()

### 2. AI Semantic Grading for Short Answer

Short answer questions delegate grading to a backend API `/api/quiz-grade` that runs LLM-based semantic evaluation [components/scene-renderers/quiz-view.tsx:92-139]().

- Sends question text, user answer, points, and grading rubric (`commentPrompt`) to the server [components/scene-renderers/quiz-view.tsx:106-113]().
- Expects a JSON response with numeric `score` and textual `comment` [components/scene-renderers/quiz-view.tsx:116]().
- UI processes and displays the score and AI-generated grading comment [components/scene-renderers/quiz-view.tsx:117-124]().
- On error or timeout, fallback grants 50% of points with a service unavailable message [components/scene-renderers/quiz-view.tsx:125-138]().

```mermaid
sequenceDiagram
    participant UI as "QuizView"
    participant API as "/api/quiz-grade"
    participant AI as "LLMProvider"

    UI->>API: gradeShortAnswerQuestion(question, userAnswer, lang)
    Note over UI,API: HTTP headers with model config and API keys
    API->>AI: LLM request with system/user prompts and rubric
    AI-->>API: JSON { score, comment }
    API-->>UI: QuestionResult { earned, correct, aiComment }
```

Sources:  
[components/scene-renderers/quiz-view.tsx:92-139](),  
[lib/quiz/grading.ts:3-9]()

---

## Math Text Handling

Quiz questions, stems, and options frequently contain mathematical formulas. OpenMAIC handles this using robust parsing and rendering routines in `lib/quiz/math-text.ts` and `components/scene-renderers/quiz-view.tsx`.

- **Delimiter Parsing**: `parseQuizMathText` identifies explicit inline or display delimiters (`$$`, `\\[`, `\\(`, `$`) and converts inner LaTeX expressions using KaTeX [lib/quiz/math-text.ts:87-139]().
- **Standalone Math Detection**: `isLikelyStandaloneMathText` checks whether delimiter-free algebra (e.g., equations or formulas) should be automatically treated as math without breaking standard prose [lib/quiz/math-text.ts:44-56]().
- **Safe Rendering**: `QuizMathText` wraps segments, applying display mode or inline formatting while ensuring malformed formulas gracefully fall back to plain text [components/scene-renderers/quiz-view.tsx:55-90]().

Sources:  
[lib/quiz/math-text.ts:1-139](),  
[components/scene-renderers/quiz-view.tsx:55-90]()

---

## Component Structure and UI States

The `QuizView` React component orchestrates the quiz lifecycle managing input, grading, and review [components/scene-renderers/quiz-view.tsx:47-53](). Authors edit questions via `QuestionCard` components which support reordering, type switching, and option management [components/edit/surfaces/quiz/QuestionCard.tsx:71-184]().

### Lifecycle Phases

- **not_started**: Displays a quiz cover page with summary information and a start button [components/scene-renderers/quiz-view.tsx:143-204]().
- **answering**: User inputs responses; progress is journaled to localStorage for crash recovery [lib/quiz/persistence.ts:1-40]().
- **submitting**: UI disables inputs and submits answers.
- **grading**: For short answers, the system awaits AI grading asynchronously [components/scene-renderers/quiz-view.tsx:92-139]().
- **reviewing**: Shows results per question with correct/incorrect statuses, earned points, and AI comments.

Sources:  
[components/scene-renderers/quiz-view.tsx:47-54](),  
[components/edit/surfaces/quiz/QuestionCard.tsx:71-184](),  
[lib/quiz/persistence.ts:1-40]()

---

## State Persistence

OpenMAIC implements a layered persistence strategy for quizzes supporting both durability and crash recovery:

| Key Prefix          | Description                                    | Lifecycle/Usage                                     |
|---------------------|------------------------------------------------|----------------------------------------------------|
| `quizDraft:`        | LocalStorage journal for ongoing answer edits | Written regularly by `writeDraftRecovery` for synchronous crash recovery; cleared after durable storage commit [lib/quiz/persistence.ts:1-40](). |
| `quizAnswers:`      | Authoritative answers stored durably           | Loaded for final review and summary aggregation.   |
| `quizAttemptId:`    | Identifier linking draft to attempt session    | Used to correlate recovery and recorded attempts.  |
| `quizResults:`      | Cached graded results                            | Used to display feedback in review phase.           |

Sources:  
[lib/quiz/persistence.ts:1-40]()

---

# Summary

Quiz Scenes in OpenMAIC implement a robust interactive question framework with three distinct question types, combining exact client-side grading for choice questions and AI-based semantic grading for open text answers. The system ensures strict data contracts for grading correctness, implements multi-phase UI states for seamless user interaction, supports rich math rendering via KaTeX, and includes fault-tolerant persistence and API integration mechanisms.

---

# References for Quiz Scenes

| File                                       | Lines                 | Description                               |
|--------------------------------------------|-----------------------|-------------------------------------------|
| `components/scene-renderers/quiz-view.tsx`| 1-54, 55-90, 92-139   | React quiz UI component, math text wrapper, AI grading call |
| `lib/quiz/grading.ts`                      | 1-89                  | Grading logic for choice and short answer questions |
| `lib/quiz/math-text.ts`                    | 1-139                 | LaTeX and math text parsing utilities     |
| `lib/quiz/persistence.ts`                   | 1-40                  | Persistent and recovery storage for quiz answers |
| `components/edit/surfaces/quiz/QuestionCard.tsx` | 71-184          | Quiz question editing component           |
| `packages/@openmaic/generation/templates/quiz-content/system.md` | 1-170            | Quiz content generation prompt template specifying question contract |
| `packages/@openmaic/generation/test/normalize-quiz-options.test.ts` | 122-214       | Unit tests verifying quiz option validation |

---

This concludes the detailed technical documentation on the Quiz Scenes subsystem in OpenMAIC.

---

# Page: Interactive Scenes

# Interactive Scenes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/edit/PlaybackChromeRoot.tsx](components/edit/PlaybackChromeRoot.tsx)
- [components/scene-renderers/InteractiveIframeHost.tsx](components/scene-renderers/InteractiveIframeHost.tsx)
- [e2e/fixtures/interactive-host-stubs.ts](e2e/fixtures/interactive-host-stubs.ts)
- [e2e/fixtures/media-stubs.ts](e2e/fixtures/media-stubs.ts)
- [e2e/tests/iframe-media-coordination.spec.ts](e2e/tests/iframe-media-coordination.spec.ts)
- [e2e/tests/interactive-fullscreen-clipping.spec.ts](e2e/tests/interactive-fullscreen-clipping.spec.ts)
- [e2e/tests/interactive-fullscreen-host.spec.ts](e2e/tests/interactive-fullscreen-host.spec.ts)
- [e2e/tests/interactive-observation-http.spec.ts](e2e/tests/interactive-observation-http.spec.ts)
- [e2e/tests/whiteboard-pick-transition.spec.ts](e2e/tests/whiteboard-pick-transition.spec.ts)
- [lib/edit/visible-client-rect.ts](lib/edit/visible-client-rect.ts)
- [lib/interactive/README.md](lib/interactive/README.md)
- [lib/interactive/media-bridge.ts](lib/interactive/media-bridge.ts)
- [lib/playback/types.ts](lib/playback/types.ts)
- [lib/store/interactive-iframe-pool.ts](lib/store/interactive-iframe-pool.ts)
- [lib/store/widget-iframe.ts](lib/store/widget-iframe.ts)
- [lib/utils/iframe.ts](lib/utils/iframe.ts)
- [packages/@openmaic/generation/snippets/speech-tts-readability.md](packages/@openmaic/generation/snippets/speech-tts-readability.md)
- [packages/@openmaic/generation/templates/interactive-actions/system.md](packages/@openmaic/generation/templates/interactive-actions/system.md)
- [packages/@openmaic/generation/templates/interactive-actions/user.md](packages/@openmaic/generation/templates/interactive-actions/user.md)
- [packages/@openmaic/generation/templates/pbl-actions/system.md](packages/@openmaic/generation/templates/pbl-actions/system.md)
- [packages/@openmaic/generation/templates/quiz-actions/system.md](packages/@openmaic/generation/templates/quiz-actions/system.md)
- [packages/@openmaic/generation/templates/slide-actions/system.md](packages/@openmaic/generation/templates/slide-actions/system.md)
- [packages/@openmaic/generation/test/loader.test.ts](packages/@openmaic/generation/test/loader.test.ts)
- [packages/@openmaic/generation/test/speech-tts-readability.test.ts](packages/@openmaic/generation/test/speech-tts-readability.test.ts)
- [tests/components/edit/playback-chrome-root-element-reference-owner.test.ts](tests/components/edit/playback-chrome-root-element-reference-owner.test.ts)
- [tests/scene-renderers/interactive-iframe-picker.test.ts](tests/scene-renderers/interactive-iframe-picker.test.ts)
- [tests/store/widget-iframe.test.ts](tests/store/widget-iframe.test.ts)

</details>



Interactive Scenes are self-contained HTML-based simulations designed for visual, hands-on learning experiences within OpenMAIC classrooms. Unlike Slides ([components/edit/PlaybackChromeRoot.tsx:1-50]()) which present static educational content augmented by animations, or Quizzes which test knowledge, Interactive Scenes provide executable, manipulable web-based experiments and visualizations.

Sources: [packages/@openmaic/generation/templates/interactive-actions/system.md:1-10](), [lib/store/interactive-iframe-pool.ts:1-25]()

---

## Purpose and Scope

Interactive Scenes enable learners to explore concepts through direct manipulation and experimentation within self-contained web environments. The platform supports several specialized widget types to facilitate diverse learning modalities:

- **Simulation Widget (`simulation`)**: Canvas-based simulations for physics, chemistry, or biology. Designed as single-page HTML widgets embedding JavaScript animations.
- **Interactive Diagram (`diagram`)**: Explorable flowcharts and system architectures with animated node reveals driven by `revealOrder` configurations.
- **3D Visualizations (`visualization3d`)**: Immersive scenes built with Three.js for domains like molecular structures or astronomy.
- **Code Playground (`code`)**: Live code editors with execution and test validation capabilities for Python, JavaScript, and TypeScript.
- **Educational Games (`game`)**: Skill-based interactive challenges utilizing player action rather than static knowledge checks.
- **Procedural Skill (`procedural-skill`)**: Vocational training widgets implementing checklists, measurements, and safety confirmations.

Sources: [packages/@openmaic/generation/templates/interactive-actions/system.md:65-95](), [lib/store/interactive-iframe-pool.ts:1-30]()

---

## System Architecture

The architecture for Interactive Scenes is designed to manage self-contained HTML widgets within iframes, maintaining runtime state through scene transitions and mode toggles.

### Concept to Code Entity Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        Concept["InteractiveSimulation"]
        CodeBlock["SelfContainedHTML"]
        WidgetType["WidgetType"]
    end

    subgraph "Code Entity Space"
        Scene["Scene (type: 'interactive')"]
        Content["InteractiveContent"]
        HTML["InteractiveContent.html (string)"]
    end

    subgraph "Logic Space"
        Pool["useInteractiveIframePool [lib/store/interactive-iframe-pool.ts]"]
        Host["InteractiveIframeHost [components/scene-renderers/InteractiveIframeHost.tsx]"]
        ErrorStore["useSceneRuntimeErrors [lib/store/scene-runtime-errors.ts]"]
    end

    Concept --> Scene
    CodeBlock --> HTML
    WidgetType --> Content
    Scene --> Content
    Content --> Pool
    Pool --> Host
    Host --> ErrorStore
```

- **Scene & Content**: Each interactive scene in a classroom is represented by a `Scene` object containing an `InteractiveContent` payload, which includes the raw HTML string or an external URL.
- **Iframe Pool (`useInteractiveIframePool`)**: Manages a pool of live iframes keyed by scene ID (`sceneId`) to maintain persistent DOM state across React re-renders [lib/store/interactive-iframe-pool.ts:1-35]().
- **Iframe Host (`InteractiveIframeHost`)**: Renders portaled iframes into the top-level DOM or fullscreen element, ensuring persistence and correct layout [components/scene-renderers/InteractiveIframeHost.tsx:130-178]().

Sources: [lib/store/interactive-iframe-pool.ts:1-35](), [components/scene-renderers/InteractiveIframeHost.tsx:130-178]()

---

## Rendering and Keep-Alive Mechanism

Preventing iframe reloads during scene transitions and Pro-mode toggles is achieved via a **Keep-Alive Pool** pattern.

### Components Involved

- **`InteractiveRenderer`**: Mounted inline at the scene's position on the canvas, responsible for measuring its bounding client rect and registering content in the iframe pool.
- **`InteractiveIframeHost`**: Mounted once at the root of the `Stage` component. It renders all active iframes in the pool via React portals into `document.body` or `document.fullscreenElement` [components/scene-renderers/InteractiveIframeHost.tsx:160-170]().
- **`useInteractiveIframePool` (store)**: Tracks `IframePoolEntry` records per interactive scene, managing LRU eviction up to `IFRAME_POOL_CAP = 3` [lib/store/interactive-iframe-pool.ts:25-113]().

### Data Flow: Keep-Alive Pool and Host

```mermaid
graph LR
    subgraph "Natural Language Space"
        AuthoredHTML["AuthoredHTML"]
        SceneID["SceneID"]
    end

    subgraph "Code Entity Space"
        Renderer["InteractiveRenderer"]
        Pool["useInteractiveIframePool [lib/store/interactive-iframe-pool.ts]"]
        Entry["IframePoolEntry [lib/store/interactive-iframe-pool.ts]"]
    end

    subgraph "Runtime Space"
        Host["InteractiveIframeHost [components/scene-renderers/InteractiveIframeHost.tsx]"]
        Iframe["iframe element"]
    end

    AuthoredHTML --> Renderer
    SceneID --> Renderer
    Renderer -->|mount(sceneId, input)| Pool
    Pool -->|evictLru| Entry
    Entry --> Host
    Host -->|portal & position| Iframe
```

Sources: [lib/store/interactive-iframe-pool.ts:25-161](), [components/scene-renderers/InteractiveIframeHost.tsx:145-178]()

---

## Viewport Management and Fullscreen Clipping

Interactive scenes correctly handle browser fullscreen mode and nested panel clipping via the `visibleClientRect` utility function, which calculates axis-aligned boxes in viewport coordinates while accounting for overflow ancestors [lib/edit/visible-client-rect.ts:1-30]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        FullscreenRequest["FullscreenRequest"]
        ClippingAncestor["ClippingAncestor"]
    end

    subgraph "Code Entity Space"
        Box["ClientBox [lib/edit/visible-client-rect.ts]"]
        Compute["visibleClientRect [lib/edit/visible-client-rect.ts]"]
        Intersect["intersectClientBoxes [lib/edit/visible-client-rect.ts]"]
    end

    FullscreenRequest --> Compute
    ClippingAncestor --> Intersect
    Compute --> Box
    Intersect --> Box
```

Sources: [lib/edit/visible-client-rect.ts:1-56](), [e2e/tests/interactive-fullscreen-clipping.spec.ts:1-30]()

---

## Cross-Context Messaging and Action Execution

Interactive scenes execute scripted teaching actions generated by the `Interactive Scene Action Generator` template. 

### Action Verbs
- `widget_highlight`: Focuses attention on a specific DOM element using a selector [packages/@openmaic/generation/templates/interactive-actions/system.md:65-70]().
- `widget_setState`: Modifies internal widget state variables via `params.state` [packages/@openmaic/generation/templates/interactive-actions/system.md:65-70]().
- `widget_annotation`: Displays tooltips or labels on target elements [packages/@openmaic/generation/templates/interactive-actions/system.md:65-70]().
- `widget_reveal`: Unhides hidden nodes or formula blocks [packages/@openmaic/generation/templates/interactive-actions/system.md:65-70]().

Sources: [packages/@openmaic/generation/templates/interactive-actions/system.md:1-64]()

---

## Technical Limitations and Safety

1. **Sandbox Restrictions**: Interactive iframes run with strict sandbox directives (`allow-scripts allow-forms allow-popups`) omitting `allow-same-origin` to prevent access to host storage and cookies.
2. **LRU Eviction Cap**: The iframe pool enforces a maximum residency cap (`IFRAME_POOL_CAP = 3`) to bound browser memory usage [lib/store/interactive-iframe-pool.ts:25-30]().
3. **Runtime Error Boundaries**: Uncaught script errors inside iframes are intercepted and reported through `useSceneRuntimeErrors` to surface recovery banners [components/scene-renderers/InteractiveIframeHost.tsx:32]().

Sources: [lib/store/interactive-iframe-pool.ts:25-115](), [components/scene-renderers/InteractiveIframeHost.tsx:30-35]()

---

# Page: Project-Based Learning (PBL) v2

# Project-Based Learning (PBL) v2

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/scene-renderers/pbl-renderer.tsx](components/scene-renderers/pbl-renderer.tsx)
- [eslint.config.mjs](eslint.config.mjs)
- [lib/pbl/v2/agents/evaluator.ts](lib/pbl/v2/agents/evaluator.ts)
- [lib/pbl/v2/agents/instructor.ts](lib/pbl/v2/agents/instructor.ts)
- [lib/pbl/v2/agents/simulator.ts](lib/pbl/v2/agents/simulator.ts)
- [lib/pbl/v2/operations/runtime/eval-prompts.ts](lib/pbl/v2/operations/runtime/eval-prompts.ts)
- [lib/pbl/v2/runtime/clone.ts](lib/pbl/v2/runtime/clone.ts)
- [lib/pbl/v2/runtime/drain.ts](lib/pbl/v2/runtime/drain.ts)
- [lib/pbl/v2/runtime/fold.ts](lib/pbl/v2/runtime/fold.ts)
- [lib/pbl/v2/runtime/hydration.ts](lib/pbl/v2/runtime/hydration.ts)
- [lib/pbl/v2/runtime/learner-state.ts](lib/pbl/v2/runtime/learner-state.ts)
- [lib/pbl/v2/runtime/record-payloads.ts](lib/pbl/v2/runtime/record-payloads.ts)
- [lib/server/usage-storage.ts](lib/server/usage-storage.ts)
- [tests/pbl/v2/document-persistence.test.ts](tests/pbl/v2/document-persistence.test.ts)
- [tests/pbl/v2/drain.test.ts](tests/pbl/v2/drain.test.ts)
- [tests/pbl/v2/eval-prompts.test.ts](tests/pbl/v2/eval-prompts.test.ts)
- [tests/pbl/v2/evaluator.test.ts](tests/pbl/v2/evaluator.test.ts)
- [tests/pbl/v2/fold.test.ts](tests/pbl/v2/fold.test.ts)
- [tests/pbl/v2/hydration.test.ts](tests/pbl/v2/hydration.test.ts)
- [tests/pbl/v2/learner-state.test.ts](tests/pbl/v2/learner-state.test.ts)
- [tests/pbl/v2/runtime-llm-entry.test.ts](tests/pbl/v2/runtime-llm-entry.test.ts)

</details>



## 1. Purpose & Scope

The Project-Based Learning (PBL) v2 subsystem in OpenMAIC transforms traditional passive lectures into active, collaborative, multi-stage projects where learners take on professional roles, navigate sequential milestones composed of microtasks, and interact with specialized AI agents (Instructor, Simulator, and Evaluator). This page details the architectural design, agent workflows, evaluation prompts, and runtime mechanisms—including event draining, state folding, hydration, and server-backed document persistence.

Sources: [components/scene-renderers/pbl-renderer.tsx:1-150](), [lib/pbl/v2/runtime/hydration.ts:1-35]()

---

## 2. Core Structure & Role Selection

The foundational structure of a PBL v2 project revolves around a decoupled design template and an interactive workspace:

- **Role Selection:** Learners select professional roles generated as part of project metadata (`PBLProjectV2`), establishing a tailored persona, communication tone, and domain framing that guides interactions with the AI Instructor.
- **Milestones & Microtasks:** Projects are decomposed into sequential **milestones**, each containing ordered **microtasks** with explicit status tracking (`todo`, `in-progress`, `completed`), descriptions, hints, and completion criteria.
- **UI Phases:** The runtime progresses through distinct phases (`hero`, `workspace`, `completion`), managed by `components/scene-renderers/pbl-renderer.tsx` and workspace layers [components/scene-renderers/pbl-renderer.tsx:1-62]().

Sources: [components/scene-renderers/pbl-renderer.tsx:1-62](), [lib/pbl/v2/types.ts:1-90]()

---

## 3. Agent Architecture & Evaluation Prompts

PBL v2 decouples teaching, simulation, and evaluation into three dedicated agent pipelines:

### Instructor Agent
Managed in `lib/pbl/v2/agents/instructor.ts`, the Instructor drives multi-turn pedagogical guidance across phases (`greeting`, `setup`, `instructing`). It handles tool calls like `record_observation` and `adjust_difficulty` to modulate pacing and support task completion without handling direct task grading [lib/pbl/v2/agents/instructor.ts:1-55]().

### Simulator Agent
Hosted in `lib/pbl/v2/agents/simulator.ts`, the Simulator handles scenario role-play and simulated user/colleague conversations, keeping dialogue turns isolated from scene instructor instructions.

### Evaluator Agent & Prompt Builders
Managed in `lib/pbl/v2/agents/evaluator.ts`, the Evaluator agent assesses task, milestone, and final project performance independently from chat. It streams structured feedback and JSON tails for UI cards (e.g., `MilestoneCard`, completion screens). 

The evaluation prompts are built via pure functions in `lib/pbl/v2/operations/runtime/eval-prompts.ts`:
- **`buildTaskEvalPrompt()`**: Assembles project context, microtask requirements, hints, later-task exclusion boundaries, and latest learner submission summaries [lib/pbl/v2/operations/runtime/eval-prompts.ts:62-121]().
- **`buildMilestoneEvalPrompt()`**: Combines milestone goals with real engagement telemetry (`microtaskEngagement`) for reflective narrative feedback [lib/pbl/v2/operations/runtime/eval-prompts.ts:135-156]().
- **`buildFinalEvalPrompt()`**: Assembles end-of-project synthesis checks and deliverables.

System instructions are loaded cleanly from markdown prompt files via `loadPBLV2Prompt(name, { language })` [lib/pbl/v2/operations/runtime/eval-prompts.ts:25-70]().

### Agent Orchestration Architecture

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["Learner Input / Chat / Submission"] --> Instructor["Instructor Agent (lib/pbl/v2/agents/instructor.ts)"]
        User --> Simulator["Simulator Agent (lib/pbl/v2/agents/simulator.ts)"]
        User --> Evaluator["Evaluator Agent (lib/pbl/v2/agents/evaluator.ts)"]
    end

    subgraph "Code Entity Space"
        Instructor --> ToolCall["record_observation() / adjust_difficulty()"]
        Evaluator --> PromptBuilder["buildTaskEvalPrompt() / buildMilestoneEvalPrompt()"]
        PromptBuilder --> MarkdownLoader["loadPBLV2Prompt()"]
        Evaluator --> TailParser["parseEvaluationTail()"]
    end
```

Sources: [lib/pbl/v2/agents/instructor.ts:1-55](), [lib/pbl/v2/agents/evaluator.ts:1-75](), [lib/pbl/v2/operations/runtime/eval-prompts.ts:1-156]()

---

## 4. Runtime Architecture: Learner State, Drain, Hydration, and Folding

The v2 runtime cleanly separates authored static design blueprints from volatile learner progression data.

### Learner State Extraction & Stripping
- **`extractLearnerState(project)`** serializes volatile learner state (UI phase, task statuses, submissions, evaluations, chat threads, engagement events) [lib/pbl/v2/runtime/learner-state.ts:84-124]().
- **`stripToDesignTemplate(project)`** strips learner state, returning a clean design template for shared storage [lib/pbl/v2/runtime/learner-state.ts:126-178]().

### Event Draining & Watermarking
- **`drainProjectRuntime()`** (`lib/pbl/v2/runtime/drain.ts`) flushes bounded project outbox events (`runtimeEvents`, `engagementEvents`) into the active PBL runtime session via `RuntimeStore`.
- Uses device-scoped watermarks stored in `KVStore` (`watermarkKey`) to track persisted offsets, supporting at-least-once delivery and ring-buffer roll-over handling [lib/pbl/v2/runtime/drain.ts:4-135]().

### Hydration & Folding
- **`foldPBLRuntime()`** (`lib/pbl/v2/runtime/fold.ts`) reconstructs learner state by reducing immutable runtime event logs.
- **`hydratePBLProjectFromRuntime()`** (`lib/pbl/v2/runtime/hydration.ts`) merges the stored design template with folded runtime records and fallback snapshots (`appendPBLRuntimeSnapshotIfChanged`) to yield the fully hydrated `PBLProjectV2` instance.

### Runtime Data Flow Architecture

```mermaid
graph TD
    subgraph "Client Runtime & Outbox"
        UI["PBL Workspace / UI"] --> |"User Actions / Events"| Drain["drainProjectRuntime() (lib/pbl/v2/runtime/drain.ts)"]
        Drain --> |"Device Watermarks"| KV["KVStore (Watermarks)"]
    end

    subgraph "Server Persistence & Storage"
        Drain --> |"Runtime Records"| RuntimeStore["RuntimeStore (@openmaic/storage)"]
        RuntimeStore --> Fold["foldPBLRuntime() (lib/pbl/v2/runtime/fold.ts)"]
        Fold --> Hydrate["hydratePBLProjectFromRuntime() (lib/pbl/v2/runtime/hydration.ts)"]
        DocStore["DocumentStore"] --> |"Design Template"| Hydrate
        Hydrate --> |"Fully Hydrated Project"| UI
    end
```

Sources: [lib/pbl/v2/runtime/learner-state.ts:84-178](), [lib/pbl/v2/runtime/drain.ts:4-135](), [lib/pbl/v2/runtime/hydration.ts:1-154](), [lib/pbl/v2/runtime/fold.ts:1-30]()

---

## 5. Document Persistence & Seam Integration

To maintain lightweight shared classroom documents and enforce user privacy:
- Shared course documents saved to `DocumentStore` contain **only** the stripped design template (`stripToDesignTemplate`).
- Active learner progression is stored exclusively in device-scoped `RuntimeStore` sessions and KV stores.
- Persistence helpers verify fold consistency before cutover and append full state snapshots (`PBLSnapshotRecordPayload`) when event logs approach ring buffer boundaries (`appendPBLRuntimeSnapshotIfChanged`) [lib/pbl/v2/runtime/hydration.ts:115-154]().

Sources: [lib/pbl/v2/runtime/hydration.ts:115-154](), [lib/pbl/v2/runtime/learner-state.ts:126-178]()

---

## 6. Code Entity Mapping

The following diagram bridges high-level system concepts with their exact code implementations in OpenMAIC:

```mermaid
classDiagram
    class PBLProjectV2 {
        +string title
        +PBLUiPhase uiPhase
        +PBLMilestone[] milestones
        +PBLAgentThread[] threads
    }
    class PBLLearnerState {
        +PBLUiPhase uiPhase
        +PBLLearnerMilestoneState[] milestones
        +PBLSubmission[] submissions
        +PBLEvaluation[] evaluations
    }
    class DrainService {
        +drainProjectRuntime()
        +ensurePBLRuntimeSession()
    }
    class HydrationService {
        +hydratePBLProjectFromRuntime()
        +appendPBLRuntimeSnapshotIfChanged()
    }
    class EvaluatorAgent {
        +runTaskEvaluation()
        +runMilestoneEvaluation()
        +runFinalEvaluation()
    }
    class EvaluatorPromptBuilders {
        +buildTaskEvalPrompt()
        +buildMilestoneEvalPrompt()
        +buildFinalEvalPrompt()
    }

    PBLProjectV2 --> PBLLearnerState : "extracted via extractLearnerState()"
    PBLProjectV2 --> DrainService : "outbox events drained by"
    DrainService --> HydrationService : "persists records to RuntimeStore"
    HydrationService --> PBLProjectV2 : "hydrated via foldPBLRuntime() & applyLearnerState()"
    EvaluatorAgent --> EvaluatorPromptBuilders : "builds prompts via"
```

Sources: [lib/pbl/v2/runtime/learner-state.ts:84-124](), [lib/pbl/v2/runtime/drain.ts:4-135](), [lib/pbl/v2/runtime/hydration.ts:1-154](), [lib/pbl/v2/agents/evaluator.ts:1-108](), [lib/pbl/v2/operations/runtime/eval-prompts.ts:62-156]()

---

# Page: Project-Based Learning (PBL) v3 Runtime

# Project-Based Learning (PBL) v3 Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/scene-renderers/pbl/v3/conversation-scroll.tsx](components/scene-renderers/pbl/v3/conversation-scroll.tsx)
- [components/scene-renderers/pbl/v3/conversation.tsx](components/scene-renderers/pbl/v3/conversation.tsx)
- [components/scene-renderers/pbl/v3/use-project-editor.ts](components/scene-renderers/pbl/v3/use-project-editor.ts)
- [components/scene-renderers/pbl/v3/workbench-panel.tsx](components/scene-renderers/pbl/v3/workbench-panel.tsx)
- [components/scene-renderers/pbl/v3/workbench.css](components/scene-renderers/pbl/v3/workbench.css)
- [components/workbench/chat/autoscroll.ts](components/workbench/chat/autoscroll.ts)
- [e2e/tests/pbl-v3-conversation.spec.ts](e2e/tests/pbl-v3-conversation.spec.ts)
- [e2e/tests/pbl-v3-onboarding.spec.ts](e2e/tests/pbl-v3-onboarding.spec.ts)
- [lib/pbl/v3/application-choices.ts](lib/pbl/v3/application-choices.ts)
- [lib/pbl/v3/application.ts](lib/pbl/v3/application.ts)
- [lib/pbl/v3/conversation.ts](lib/pbl/v3/conversation.ts)
- [lib/pbl/v3/domain/project/project-schema.ts](lib/pbl/v3/domain/project/project-schema.ts)
- [lib/pbl/v3/package-client.ts](lib/pbl/v3/package-client.ts)
- [lib/server/pbl-v3/JAVA-APPLICATIONS.md](lib/server/pbl-v3/JAVA-APPLICATIONS.md)
- [lib/server/pbl-v3/application-command.ts](lib/server/pbl-v3/application-command.ts)
- [lib/server/pbl-v3/application.ts](lib/server/pbl-v3/application.ts)
- [lib/server/pbl-v3/file-read.ts](lib/server/pbl-v3/file-read.ts)
- [lib/server/pbl-v3/guided-review.ts](lib/server/pbl-v3/guided-review.ts)
- [lib/server/pbl-v3/project-package.ts](lib/server/pbl-v3/project-package.ts)
- [lib/server/pbl-v3/runner-tools.ts](lib/server/pbl-v3/runner-tools.ts)
- [lib/server/pbl-v3/skills.ts](lib/server/pbl-v3/skills.ts)
- [lib/server/pbl-v3/stage-progress.ts](lib/server/pbl-v3/stage-progress.ts)
- [lib/server/pbl-v3/teaching-prompt.ts](lib/server/pbl-v3/teaching-prompt.ts)
- [tests/pbl/v3/application-choices.test.ts](tests/pbl/v3/application-choices.test.ts)
- [tests/pbl/v3/application-command.test.ts](tests/pbl/v3/application-command.test.ts)
- [tests/pbl/v3/context-projection.test.ts](tests/pbl/v3/context-projection.test.ts)
- [tests/pbl/v3/conversation.test.ts](tests/pbl/v3/conversation.test.ts)
- [tests/pbl/v3/file-read.test.ts](tests/pbl/v3/file-read.test.ts)
- [tests/pbl/v3/project-package.test.ts](tests/pbl/v3/project-package.test.ts)
- [tests/pbl/v3/runtime.pg.test.ts](tests/pbl/v3/runtime.pg.test.ts)

</details>



## Purpose and Scope
This page documents the internal architecture and runtime execution of Project-Based Learning (PBL) v3 in OpenMAIC. The PBL v3 runtime provides an immersive, multi-agent interactive learning environment backed by sandboxed code execution, PostgreSQL study persistence, durable event streams, and an integrated Agent Workbench UI featuring a Monaco IDE, multi-tab terminal, and live application preview.

---

## 1. Project Catalog, Packages & Schema

The PBL v3 course structure and project specifications are defined by rigorous Zod schemas and instantiated via project packages. The core project schema validates project definitions, services, milestones, and stages [lib/pbl/v3/domain/project/project-schema.ts:1-210]().

### Project Catalog & Descriptors
Projects are bundled as versioned packages containing metadata, workspace files, and a project descriptor. Packages are resolved and installed through `installProjectPackage` and `projectPackage` helpers [tests/pbl/v3/runtime.pg.test.ts:20-25](). 

The schema establishes four distinct agent roles and five stage kinds (`mentor_say`, `dialogue`, `produce`, `check`, `course`) [lib/pbl/v3/domain/project/project-schema.ts:3-6,150-204]().

Sources: `lib/pbl/v3/domain/project/project-schema.ts`, `tests/pbl/v3/runtime.pg.test.ts`

---

## 2. Four Teaching Roles & Agent Runner

The Agent runner orchestrates four specialized pedagogical roles to guide the learner through project milestones:

| Role Name | Code Identifier | Pedagogical Function |
| :--- | :--- | :--- |
| **Mentor** | `mentor` | High-level guidance, conceptual framing, and stage introductions. |
| **Discussion** | `discussion` | Interactive dialogue, clarifying questions, and Socratic reviews. |
| **Planner** | `planner` | Architecture review, task planning, and `PLAN.md` curation. |
| **Coder** | `coder` | Implementation assistance, debugging, compilation checks, and code feedback. |

### Runner Configuration & Tool Dispatch
The server configuration for teaching runs is handled by `teachingRunnerConfig`, which resolves session bindings, studies, project states, active milestones, and localized instruction prompts [lib/server/pbl-v3/runner-tools.ts:67-111](). 

```mermaid
graph TD
    A["teachingRunnerConfig"] --> B["LearningStore.open()"]
    B --> C["projectFor(row)"]
    C --> D["currentMilestone(project.definition, row.state)"]
    D --> E["packagedStageSkill(...)"]
    E --> F["GuidedSkillReview(...)"]
    F --> G["Dispatch Agent Turn & Lease"]

    classDef default stroke:#000,fill:none;
```
*Figure 1: Teaching Runner Configuration and Dispatch Flow*

Sources: `lib/server/pbl-v3/runner-tools.ts`, `lib/server/pbl-v3/teaching-prompt.ts`

---

## 3. Seven-Step Milestones & Stage Execution

Milestones are organized into a standardized seven-step pedagogical progression [e2e/tests/pbl-v3-conversation.spec.ts:103-110]():

1. **`teaching`**: Introduction of concepts and goals by the mentor or discussion agent.
2. **`dialogue`**: Socratic check-in and decision collection (`collects: 'decisions'`) [lib/pbl/v3/domain/project/project-schema.ts:161-168]().
3. **`plan`**: Architectural planning stage where the planner agent evaluates `PLAN.md` [lib/pbl/v3/domain/project/project-schema.ts:170-183]().
4. **`code`**: Implementation stage overseen by the coder agent, writing code files to the workspace.
5. **`tests`**: Automated test execution and validation checks (`checker: 'tests'`) [lib/pbl/v3/domain/project/project-schema.ts:185-190]().
6. **`quiz`**: Assessment stage featuring interactive questions and option feedback [lib/pbl/v3/domain/project/project-schema.ts:136-144]().
7. **`recap`**: Final synthesis and transition check.

Sources: `e2e/tests/pbl-v3-conversation.spec.ts`, `lib/pbl/v3/domain/project/project-schema.ts`

---

## 4. Workbench UI & Application Preview

The Workbench UI (`/workspace` and classroom surface embeds) combines code editing, terminal output, and live application inspection into a cohesive development surface.

### Workbench Autoscroll & Viewport Management
Autoscroll behavior uses a strict sticky-follow state machine powered by `use-stick-to-bottom` and customized via `useWorkbenchAutoscroll` and `useWorkbenchViewportAnchor` [components/workbench/chat/autoscroll.ts:35-132](). Learner message sends explicitly re-anchor the viewport to the tail, whereas agent turns preserve reading positions unless locked at the bottom [components/workbench/chat/autoscroll.ts:15-25]().

```mermaid
graph TD
    A["Learner Input / Send"] --> B["useWorkbenchAutoscroll"]
    B --> C["scrollToBottom()"]
    C --> D["ConversationViewport"]
    E["Agent Streaming Turn"] --> F["Preserve Scroll Position"]
    F --> G["Show WaitingBar / Scroll Lane Button"]

    classDef default stroke:#000,fill:none;
```
*Figure 2: Workbench Viewport Autoscroll and Event Flow*

### Application Inspection and Preview
The runtime inspects running application containers through `inspectApplication`, evaluating container states, health checks, and port exposures [lib/server/pbl-v3/application.ts:123-176]().

Sources: `components/workbench/chat/autoscroll.ts`, `components/scene-renderers/pbl/v3/conversation-scroll.tsx`, `lib/server/pbl-v3/application.ts`

---

## 5. Event Stream & Guided Review Receipts

The control plane streams conversation events, tool executions, and state changes to clients over SSE routes (`/api/pbl/v3/events`) [e2e/tests/pbl-v3-conversation.spec.ts:161]().

### Conversation Projection & Deduplication
To handle crashes, retries, and network reconnection gracefully, the projection engine merges conversation histories and marks recovered teaching tools using `projectConversation` and `mergeConversationHistory` [tests/pbl/v3/conversation.test.ts:7-16](). Guided skill reviews track evaluation receipts using `GuidedSkillReview` [lib/server/pbl-v3/runner-tools.ts:103-111]().

Sources: `lib/server/pbl-v3/runner-tools.ts`, `tests/pbl/v3/conversation.test.ts`, `e2e/tests/pbl-v3-conversation.spec.ts`

---

## 6. Build/Test Evidence & Compilation

Compilation and test runs are managed through modular build functions: `startBuild`, `collectBuild`, `assertBuilt`, and `isBuilt` [lib/server/pbl-v3/runner-tools.ts:46](). 

Learning evidence is recorded durably via `recordLearningEvidence` when milestones and compile gates are successfully passed [lib/server/pbl-v3/runner-tools.ts:11]().

Sources: `lib/server/pbl-v3/runner-tools.ts`

---

## 7. PostgreSQL Study Persistence

All PBL v3 studies, user commands, sandbox leases, and agent sessions are persisted in PostgreSQL. The `LearningStore` class manages study records (`Study`), epochs, workspace bindings, and checkpoints [lib/server/pbl-v3/runner-tools.ts:29]().

```sql
-- Core persistence model managed by LearningStore and associated migrations
CREATE TABLE IF NOT EXISTS pbl_v3_studies (
  id TEXT PRIMARY KEY,
  owner_id TEXT NOT NULL,
  project_id TEXT NOT NULL,
  state JSONB NOT NULL,
  environment_id TEXT,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
```

Sources: `tests/pbl/v3/runtime.pg.test.ts`, `lib/server/pbl-v3/runner-tools.ts`

---

# Page: Media & Assets

# Media & Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/media/image-providers.ts](lib/media/image-providers.ts)
- [lib/media/types.ts](lib/media/types.ts)
- [lib/media/video-providers.ts](lib/media/video-providers.ts)
- [tests/media/minimax-video-provider.test.ts](tests/media/minimax-video-provider.test.ts)
- [tests/media/video-polled-adapters.test.ts](tests/media/video-polled-adapters.test.ts)
- [tests/media/video-provider-catalog.test.ts](tests/media/video-provider-catalog.test.ts)

</details>



This page documents the media generation, processing, and export subsystems in OpenMAIC. It serves as a high-level overview of image and video generation providers, text-to-speech (TTS) integration, PDF document parsing, knowledge retrieval, web search, asset management, and the export system for creating PowerPoint presentations, resource packs, and MP4 videos.

For details on configuring media providers and API keys, see [Media Provider Configuration](#8.3). For how media assets are utilized during runtime playback, see [Playback Engine & Actions](#3.3).

---

## Overview

OpenMAIC's media subsystem manages diverse content types through pluggable provider abstractions and a unified asset registry. The architecture decouples generation requests from backend vendor APIs, allowing seamless routing across cloud providers and local runtimes. It handles generation, caching, storage, and serving of media content optimized for classrooms, supporting rich interactive content like images, videos, audio narrations, and document materials.

| Media Category          | Role & Description                                         | Relevant Modules & Components                                               |
|------------------------|------------------------------------------------------------|---------------------------------------------------------------------------|
| **Image Generation**    | Visual assets for slides, whiteboard, and illustrations    | `IMAGE_PROVIDERS` registry ([lib/media/image-providers.ts:39-176]()), server-side media generation ([lib/server/classroom-media-generation.ts:1-159]()), agent runtime tool ([lib/server/agent-runtime/generate-image.ts:1-181]()) |
| **Video Generation**    | Synthetic video clips with asynchronous task polling       | `VIDEO_PROVIDERS` catalog ([lib/media/video-providers.ts:34-134]()), video generation adapters ([lib/media/adapters/seedance-adapter.ts](), [lib/media/adapters/kling-adapter.ts](), etc.) |
| **Text-to-Speech (TTS)**| Voice narration synthesis, cloning, playback, and recording| `lib/audio/` subsystem handling integration with VoxCPM2 and Qwen TTS providers |
| **PDF & Document Processing**| Ingests and parses multi-format study materials          | Parsers including Unpdf, MinerU, AliDocMind                                |
| **Export System**       | Powers exports to PPTX, ZIP resource packs, narration scripts, and video pipelines using VideoTimeline IR and Hyperframes emitter | `lib/export/`, `packages/pptxgenjs/`, `packages/mathml2omml/`, `render-service` container |
| **RAG & Knowledge Retrieval**    | Enables retrieval-augmented generation from indexed classroom knowledge | `lib/rag/` module handling document chunking and context retrieval         |
| **Web Search Integration**       | Provides real-time web search results for generation prompts           | `/api/web-search` endpoint, adapter pattern, key resolution                |
| **Asset Pool & Media Byte Resolution** | Manages durable content-addressed media assets with caching and quotas | Content-addressed asset registry, blob stores, proxies                     |

---

## Image Provider Abstraction

OpenMAIC supports a rich set of image generation backends orchestrated under a unified provider abstraction. The system currently integrates:

- **Seedream** (ByteDance SDXL-based generation)
- **OpenAI Image API**
- **Qwen Image** (Alibaba Cloud Wanx)
- **Nano Banana** (Google Gemini-based)
- **MiniMax Image**, **Grok Image (xAI)**, **ComfyUI Image (local runtime)**
- **Lemonade** (local Stable Diffusion variant)
- **OpenRouter Image** (proxy to multiple providers)

The provider configurations, including supported models, aspect ratios, style options, and resolution limits, are declared in the `IMAGE_PROVIDERS` registry ([lib/media/image-providers.ts:39-176]()). Server-side logic resolves API keys, base URLs, and model pins for generation calls ([lib/server/provider-config.ts:11-31]()).

Generation requests route through provider-specific adapters that handle the API calls and result parsing (e.g., `generateWithSeedream`, `generateWithQwenImage`) with response validation and retry logic.

**Image Generation Integration Diagram**

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserRequest["User Image Request"]
        ModelChoice["Selected Image Model"]
    end

    subgraph "CodeEntitySpace"
        IMAGE_PROVIDERS["IMAGE_PROVIDERS\n(lib/media/image-providers.ts)"]
        PROBEAUTH["probeAuth\n(lib/media/probe-auth.ts)"]
        SEEDREAM["generateWithSeedream\n(lib/media/adapters/seedream-adapter.ts)"]
        QWEN["generateWithQwenImage\n(lib/media/adapters/qwen-image-adapter.ts)"]
        GROK["generateWithGrokImage\n(lib/media/adapters/grok-image-adapter.ts)"]
        COMFYUI["generateWithComfyuiImage\n(lib/media/adapters/comfyui-image-adapter.ts)"]
        LEMONADE["generateWithLemonadeImage\n(lib/media/adapters/lemonade-image-adapter.ts)"]

        UserRequest --> IMAGE_PROVIDERS
        ModelChoice --> IMAGE_PROVIDERS
        IMAGE_PROVIDERS --> PROBEAUTH
        IMAGE_PROVIDERS --> SEEDREAM
        IMAGE_PROVIDERS --> QWEN
        IMAGE_PROVIDERS --> GROK
        IMAGE_PROVIDERS --> COMFYUI
        IMAGE_PROVIDERS --> LEMONADE
    end
```

For provider-specific constraints, supported aspect ratios (`16:9`, `4:3`, `1:1`, `9:16`), and how image sizes are resolved, see [Image Generation (#7.1)](./7.1.md).

**Sources:** [lib/media/image-providers.ts:39-176](), [lib/media/adapters/seedance-adapter.ts](), [lib/media/adapters/qwen-image-adapter.ts](), [lib/server/classroom-media-generation.ts:1-159]()

---

## Video Generation & Polled Tasks

Video generation is designed for asynchronous task submission and polling to manage potentially long-running provider processing. The system supports a wide range of providers known in the code as:

- Seedance (ByteDance)
- Kling (Kuaishou)
- MiniMax Video
- Grok Video (xAI)
- HappyHorse (Alibaba Cloud Model Studio)
- OpenRouter Video (proxy to multiple backends)

The `VIDEO_PROVIDERS` catalog ([lib/media/video-providers.ts:34-134]()) defines their capabilities, including supported aspect ratios, durations, resolutions, and models.

Adapters submit video generation jobs and use a polling loop (`runPolledTask` in `lib/media/polled-task.ts`) to monitor status until completion, then fetch results. The design accommodates provider-specific timeout, error handling, and retries.

**Async Video Polling Architecture**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        VideoPrompt["Video Prompt & Options"]
    end

    subgraph "CodeEntitySpace"
        SubmitTask["submitSeedanceTask / submitTask\n(lib/media/adapters/)"]
        PollTask["pollSeedanceTask / pollTask\n(lib/media/adapters/)"]
        PolledTask["runPolledTask\n(lib/media/polled-task.ts)"]
        VideoResult["VideoGenerationResult"]

        VideoPrompt --> SubmitTask
        SubmitTask -->|"Task ID"| PolledTask
        PolledTask --> PollTask
        PollTask -->|"Status: succeeded"| VideoResult
        PollTask -->|"Status: pending"| PolledTask
    end
```

For full details on video provider models, polling lifecycle, and normalization of generation options, see [Video Generation (#7.5)](./7.5.md).

**Sources:** [lib/media/video-providers.ts:34-134](), [tests/media/video-polled-adapters.test.ts:30-65](), [tests/media/minimax-video-provider.test.ts:31-82]()

---

## Text-to-Speech (TTS)

OpenMAIC’s TTS subsystem synthesizes voice narrations for classroom materials. It integrates multiple providers including VoxCPM2, Qwen TTS, and supports advanced features such as:

- Voice selection and persona timbre shaping
- Playback speed, volume, and mute controls
- Voice cloning with VoxCPM2 and auto voice generation linked to agent personas
- ASR and audio recording for user input

The server-side generation is invoked similarly to media generation, with rate limiting and provider key resolution.

For implementation specifics, voice management, and playback control, see the [Text-to-Speech (TTS) & ASR (#7.2)](./7.2.md) child page.

**Sources:** [lib/media/types.ts:1-193]()

---

## PDF & Document Processing

Document ingestion is crucial for material upload and parsing to feed generation and knowledge retrieval.

OpenMAIC supports:

- Zero-configuration, local parsing using Unpdf
- Advanced academic and structured document extraction using MinerU
- Semantic document processing with AliDocMind
- Multi-format uploads beyond PDFs, including videos and audio files

Parsing extracts text, images, and metadata within size limits, enabling downstream indexing and content-aware generation.

For detailed document processing workflows and supported formats, see [PDF & Document Processing (#7.3)](./7.3.md).

**Sources:** [lib/media/types.ts:1-346]()

---

## Export System

The export subsystem packages classroom content into various user-ready formats:

- PowerPoint presentations generated via the custom `pptxgenjs` package, augmented by `mathml2omml` for math rendering
- Resource pack ZIP archives containing presentation assets
- Narration script exports to support voiceover and subtitling
- MP4 video exports designed through an intermediate representation (`VideoTimeline`) and emitted by the `Hyperframes` video emitter, employing an isolated `render-service` container for secure scalable rendering

Exports can be triggered via the UI and support incremental generation with API calls.

See [Export System (#7.4)](./7.4.md) for comprehensive export documentation.

**Sources:** [packages/pptxgenjs/package.json]()

---

## RAG & Knowledge Retrieval

The retrieval-augmented generation (RAG) subsystem enables enhanced prompt context by ingesting and chunking documents into semantic indices. It supports multiple knowledge modalities, allowing agents to query relevant classroom material dynamically during generation.

Located under `lib/rag/`, this subsystem manages document chunking, ingestion pipelines, lexical indexes, and context retrieval for generation tools and agent skill calls.

For technical details and usage patterns, see [RAG & Knowledge Retrieval (#7.6)](./7.6.md).

**Sources:** [lib/media/types.ts:1-346]()

---

## Web Search Integration

OpenMAIC integrates external web search results to enrich generation prompts. This subsystem exposes `/api/web-search` endpoints, employs provider adapter patterns, performs server-side key resolution, and includes specialized sub-sources like Baidu for Chinese-language content.

Results feed back into prompt construction dynamically supporting up-to-date factual content.

Detailed information is available in [Web Search & Web Fetch (#7.7)](./7.7.md).

**Sources:** [lib/media/types.ts:1-346]()

---

## Asset Pool & Media Byte Resolution

The content-addressed asset registry underpins durable media management:

- Assets are identified by unique content-based IDs (`ast_` prefix)
- Media bytes are stored in blob stores with multiple backends (browser local, HTTP proxy, PostgreSQL, S3)
- Asset quotas and cleanup maintain storage health
- Proxy media serving transparently caches remote resources
- Helpers abstract resolving stored bytes by asset ID for downstream use in playback and persistence

This system ensures efficient, consistent media reference handling across all components.

See [Asset Pool & Media Byte Resolution (#7.8)](./7.8.md) for design specifics and API contracts.

**Sources:** [lib/media/types.ts:1-346]()

---

# Summary Diagram: From Natural Language Requests to Media Code Entities

```mermaid
flowchart LR
  subgraph NaturalLanguageSpace
    NL_ImgReq["User Image Request"]
    NL_VidReq["User Video Request"]
    NL_TTSReq["User TTS Request"]
  end

  subgraph ImageStack["Image Provider Code Entities"]
    IP_REG["IMAGE_PROVIDERS\n(lib/media/image-providers.ts)"]
    IP_SEEDREAM["generateWithSeedream\n(lib/media/adapters/seedream-adapter.ts)"]
    IP_QWEN["generateWithQwenImage\n(lib/media/adapters/qwen-image-adapter.ts)"]
    IP_GROK["generateWithGrokImage\n(lib/media/adapters/grok-image-adapter.ts)"]
    IP_COMFYUI["generateWithComfyuiImage\n(lib/media/adapters/comfyui-image-adapter.ts)"]
    IP_LEMONADE["generateWithLemonadeImage\n(lib/media/adapters/lemonade-image-adapter.ts)"]
  end

  subgraph VideoStack["Video Provider Code Entities"]
    VP_REG["VIDEO_PROVIDERS\n(lib/media/video-providers.ts)"]
    VP_SEEDANCE["generateWithSeedance\n(lib/media/adapters/seedance-adapter.ts)"]
    VP_KLING["generateWithKling\n(lib/media/adapters/kling-adapter.ts)"]
    VP_MINIMAX["generateWithMiniMaxVideo\n(lib/media/adapters/minimax-video-adapter.ts)"]
  end

  subgraph TTSStack["TTS Provider Code Entities"]
    TTS_REG["TTS Subsystem\n(lib/audio/)"]
  end

  NL_ImgReq --> IP_REG
  IP_REG --> IP_SEEDREAM
  IP_REG --> IP_QWEN
  IP_REG --> IP_GROK
  IP_REG --> IP_COMFYUI
  IP_REG --> IP_LEMONADE

  NL_VidReq --> VP_REG
  VP_REG --> VP_SEEDANCE
  VP_REG --> VP_KLING
  VP_REG --> VP_MINIMAX

  NL_TTSReq --> TTS_REG
```

---

This page serves as a gateway to the detailed child pages covering each media and asset subsystem:

- [Image Generation (#7.1)](./7.1.md)
- [Text-to-Speech (TTS) & ASR (#7.2)](./7.2.md)
- [PDF & Document Processing (#7.3)](./7.3.md)
- [Export System (#7.4)](./7.4.md)
- [Video Generation (#7.5)](./7.5.md)
- [RAG & Knowledge Retrieval (#7.6)](./7.6.md)
- [Web Search & Web Fetch (#7.7)](./7.7.md)
- [Asset Pool & Media Byte Resolution (#7.8)](./7.8.md)
- [Standalone HTML Player (#7.9)](./7.9.md)

Each child page expands on the concepts, implementation details, usage patterns, and configuration options relevant to its domain.

---

**Sources:**  
- [lib/media/image-providers.ts:39-176]()  
- [lib/media/video-providers.ts:34-134]()  
- [lib/media/types.ts:1-346]()  
- [tests/media/video-polled-adapters.test.ts:30-65]()  
- [tests/media/minimax-video-provider.test.ts:31-82]()

---

# Page: Image Generation

# Image Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/media/adapters/grok-image-adapter.ts](lib/media/adapters/grok-image-adapter.ts)
- [lib/media/adapters/grok-video-adapter.ts](lib/media/adapters/grok-video-adapter.ts)
- [lib/media/adapters/happyhorse-adapter.ts](lib/media/adapters/happyhorse-adapter.ts)
- [lib/media/adapters/kling-adapter.ts](lib/media/adapters/kling-adapter.ts)
- [lib/media/adapters/lemonade-image-adapter.ts](lib/media/adapters/lemonade-image-adapter.ts)
- [lib/media/adapters/minimax-image-adapter.ts](lib/media/adapters/minimax-image-adapter.ts)
- [lib/media/adapters/minimax-video-adapter.ts](lib/media/adapters/minimax-video-adapter.ts)
- [lib/media/adapters/nano-banana-adapter.ts](lib/media/adapters/nano-banana-adapter.ts)
- [lib/media/adapters/openai-image-adapter.ts](lib/media/adapters/openai-image-adapter.ts)
- [lib/media/adapters/qwen-image-adapter.ts](lib/media/adapters/qwen-image-adapter.ts)
- [lib/media/adapters/seedance-adapter.ts](lib/media/adapters/seedance-adapter.ts)
- [lib/media/adapters/seedream-adapter.ts](lib/media/adapters/seedream-adapter.ts)
- [lib/media/image-providers.ts](lib/media/image-providers.ts)
- [lib/media/types.ts](lib/media/types.ts)
- [lib/media/video-providers.ts](lib/media/video-providers.ts)
- [tests/media/minimax-video-provider.test.ts](tests/media/minimax-video-provider.test.ts)
- [tests/media/video-polled-adapters.test.ts](tests/media/video-polled-adapters.test.ts)
- [tests/media/video-provider-catalog.test.ts](tests/media/video-provider-catalog.test.ts)

</details>



## Purpose and Scope

This page documents the image and video generation subsystem within OpenMAIC, found primarily in the `lib/media/` and `lib/server/` directories. This subsystem provides an abstraction layer for image and video generation that supports multiple underlying providers while handling size constraints, aspect ratios, connectivity checks, asynchronous polling, and media orchestration.

Supported image providers include Seedream, Qwen, Nano Banana, Grok, MiniMax, OpenAI, ComfyUI, Lemonade, and OpenRouter Image. For video generation, supported providers include Seedance, Kling, Grok Video, HappyHorse, MiniMax Video, and OpenRouter Video.

This documentation covers the implementation details, data flows, key functions and classes, and provider-specific behaviors.

Sources: `[lib/media/image-providers.ts:1-38]`, `[lib/media/types.ts:1-17]`, `[lib/media/video-providers.ts:1-33]`


---

## Architecture & Provider Registry

Image and video generation requests are routed through central unified functions `generateImage()` and `generateVideo()` respectively, implemented in `[lib/media/image-providers.ts]` for images and `[lib/media/video-providers.ts]` for videos. Each provider corresponds to a unique identifier key, with metadata stored in configuration registries `IMAGE_PROVIDERS` and `VIDEO_PROVIDERS`.

Individual providers implement adapters under `[lib/media/adapters/]()`. These adapters encapsulate the provider-specific API calls, format conversions, and polling logic for async generation.

The main image generation interface dispatches based on the configured provider ID to the corresponding adapter's generate function. The same applies to video generation.

### Diagram: From Natural Language Prompt to Image Provider Execution Code

This diagram maps the conceptual data input (natural language prompt + aspect ratio) to the core code entities responsible for performing image generation calls, here with Seedream as an example.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Prompt["Educational Scene Prompt<br/>'A scientific diagram of a cell'"]
        Aspect["Aspect Ratio ('16:9')"]
    end

    subgraph "CodeEntitySpace"
        Options["ImageGenerationOptions<br/>(prompt, aspectRatio)"]
        Router["generateImage()<br/>[lib/media/image-providers.ts]"]
        Config["ImageGenerationConfig<br/>(providerId, apiKey, model)"]
        SeedreamCode["generateWithSeedream()<br/>[lib/media/adapters/seedream-adapter.ts]"]
        SizeCode["resolveSeedreamSize()<br/>[lib/media/adapters/seedream-adapter.ts]"]
        FetchCall["mediaFetchFor(config)(url, init)"]
    end

    Prompt --> Options
    Aspect --> Options
    Options --> Router
    Router --> Config
    Config -->|"config.providerId === 'seedream'"| SeedreamCode
    SeedreamCode --> SizeCode
    SizeCode --> FetchCall
```

Sources: `[lib/media/image-providers.ts:39-176]`, `[lib/media/adapters/seedream-adapter.ts:38-61]`, `[lib/media/adapters/seedream-adapter.ts:92-136]`


---

## Supported Providers & Registry Configuration

The providers are centrally listed with their configuration objects containing metadata including supported aspect ratios, models, default URLs, and authentication requirements. Below is a summary of key image providers:

| Provider ID    | Name         | Default Base URL                          | Key Characteristics                                                   |
|----------------|--------------|-----------------------------------------|-----------------------------------------------------------------------|
| `seedream`     | Seedream     | `https://ark.cn-beijing.volces.com`     | SDXL-based models, requires minimum pixel count 3,686,400 pixels      |
| `openai-image` | OpenAI Image | `https://api.openai.com/v1`              | OpenAI GPT Image models (`gpt-image-2`, etc.)                         |
| `qwen-image`   | Qwen Image   | `https://dashscope.aliyuncs.com`         | Alibaba Cloud Wanx image gen                                           |
| `nano-banana`  | Nano Banana  | `https://generativelanguage.googleapis.com` | Gemini-based lightweight image generation                              |
| `minimax-image`| MiniMax Image| `https://api.minimaxi.com`                | MiniMax image generation models (`image-01`, `image-01-live`)           |
| `grok-image`   | Grok Image   | `https://api.x.ai/v1`                    | xAI Grok image generation (`grok-imagine-image`)                       |
| `glm-image`    | GLM Image    | `https://open.bigmodel.cn/api/paas/v4`   | Zhipu CogView models (`cogview-3-flash`, `cogview-4`)                 |
| `comfyui-image`| ComfyUI      | `http://localhost:8188`                   | Local workflow-based generation                                        |
| `lemonade`     | Lemonade     | `http://localhost:13305/v1`               | Local GGUF/sd-cpp support (`Qwen-Image-GGUF`, `sd-cpp`)                 |
| `openrouter-image` | OpenRouter Image | `https://openrouter.ai/api/v1` | OpenRouter gateway for image models                              |

Similarly, video providers include Seedance, Kling, MiniMax Video, Grok Video, HappyHorse, and OpenRouter Video with varying API protocols and characteristics.

Sources: `[lib/media/image-providers.ts:39-176]`, `[lib/media/adapters/seedream-adapter.ts:41-43]`, `[lib/media/video-providers.ts:34-134]`


---

## Size Constraints, Aspect Ratios, and Sizing Logic

Each image generation provider enforces its own constraints on output image dimensions and accepted aspect ratios.

### Seedream Sizing

Seedream requires a minimum pixel count of 3,686,400 pixels. The function `resolveSeedreamSize()` ensures this minimum is met by scaling dimensions proportionally when requested sizes fall short. Default resolution behavior yields 2K quality (`2K`).

```ts
function resolveSeedreamSize(options: ImageGenerationOptions): string {
  if (options.width && options.height) {
    const pixels = options.width * options.height;
    if (pixels < 3_686_400) {
      const scale = Math.ceil(Math.sqrt(3_686_400 / pixels));
      return `${options.width * scale}x${options.height * scale}`;
    }
    return `${options.width}x${options.height}`;
  }
  return '2K'; // Default to 2K resolution
}
```

Source: `[lib/media/adapters/seedream-adapter.ts:48-61]`

### Lemonade, ComfyUI, and Grok Constraints

- **ComfyUI** limits the maximum output image size to 1920x1920 pixels.
- **Lemonade** enforces a maximum of 1024x1024 pixels, optimized for local GGUF/sd-cpp inference.
- **Grok Image** requests inline base64 responses (`response_format: 'b64_json'`) to prevent CDN link retrieval issues over server proxies.

These constraints prevent excessive local resource consumption and ensure workflow stability.

Sources: `[lib/media/image-providers.ts:129-161]`, `[lib/media/adapters/grok-image-adapter.ts:74-129]`


---

## Classroom Media Generation Pipeline

The server-side media generation functions orchestrate the generation of all images and videos requested by classroom outlines.

Key steps in this pipeline:
1. **Gather media generation requests** from scene outlines.
2. **Resolve active image and video providers**, excluding disabled ones.
3. **Perform generation requests** for each requested asset type.
4. **Download or store generated media bytes** (from URL or base64-encoded response).
5. **Write media bytes to target asset storage**, naming files based on element IDs and MIME types.
6. **Return mapping URLs** for consumption by classroom playback or editor surfaces.

### Diagram: Classroom Media Pipeline Execution (Server-Side)

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Outline["SceneOutline[]<br/>(media generation prompts)"]
    end

    subgraph "CodeEntitySpace"
        ProviderFilter["getServerImageProviders()<br/>[lib/server/provider-config.ts]"]
        ImageGenCall["generateImage(config, options)<br/>[lib/media/image-providers.ts]"]
        VideoGenCall["generateVideo(config, options)<br/>[lib/media/video-providers.ts]"]
        AdapterSeedream["generateWithSeedream()<br/>[lib/media/adapters/seedream-adapter.ts]"]
        AdapterKling["generateWithKling()<br/>[lib/media/adapters/kling-adapter.ts]"]
        StoreAsset["AssetStore / Blob Storage"]
    end

    Outline --> ProviderFilter
    ProviderFilter --> ImageGenCall
    ProviderFilter --> VideoGenCall
    ImageGenCall --> AdapterSeedream
    VideoGenCall --> AdapterKling
    AdapterSeedream --> StoreAsset
    AdapterKling --> StoreAsset
```

Sources: `[lib/media/image-providers.ts:39-176]`, `[lib/media/video-providers.ts:34-134]`, `[lib/media/adapters/seedream-adapter.ts:92-136]`, `[lib/media/adapters/kling-adapter.ts:163-206]`


---

## Connectivity Testing

Each image and video provider implements a lightweight connectivity test function (e.g., `testSeedreamConnectivity()`, `testGrokVideoConnectivity()`, `testKlingConnectivity()`) which uses the generic helper `probeAuth()` to detect invalid API keys without incurring high generation costs.

These tests typically perform minimal POST or GET requests with empty prompts or non-existent test task IDs to trigger authentication validation (401/403). Successful validation returns expected fallback errors such as 404, confirming credentials are correct.

### Connectivity Test Sequence

```mermaid
sequenceDiagram
    participant UI as "Media Settings Component"
    participant Service as "testImageConnectivity()"
    participant Adapter as "testSeedreamConnectivity()"
    participant Probe as "probeAuth()"
    
    UI->>Service: Trigger connectivity check
    Service->>Adapter: testSeedreamConnectivity(config)
    Adapter->>Probe: probeAuth({ providerName, request })
    Probe->>External: mediaFetchFor(config)(url, init)
    External-->>Probe: Auth success/failure response
    Probe-->>Adapter: ConnectivityResult
    Adapter-->>Service: Result
    Service-->>UI: Display status message
```

Sources: `[lib/media/adapters/seedream-adapter.ts:67-90]`, `[lib/media/adapters/kling-adapter.ts:132-157]`, `[lib/media/image-providers.ts:178-269]`


---

## Video Generation & Polling

Video generation employs an asynchronous task submission and polling pattern managed via `runPolledTask()`.

### Key Concepts:
- **Submit task:** A POST request submits a generation task with a prompt and parameters.
- **Poll for status:** The client polls the provider endpoint at regular intervals (5-15 seconds).
- **Completion:** On success, a video URL, duration, width, and height are returned.
- **Timeout/Error:** Polling aborts after a maximum number of attempts, returning a structured timeout error.

### Supported Video Providers and Polling Characteristics

| Provider        | Default Model                 | Poll Interval (ms) | Max Timeout (approx)        |
|-----------------|------------------------------|--------------------|----------------------------|
| Seedance        | `doubao-seedance-2-0-260128` | 5000               | 5 minutes                  |
| Kling           | `kling-v2-6`                 | 5000               | 10 minutes                 |
| Grok Video      | `grok-imagine-video`         | 10000              | 10 minutes                 |
| HappyHorse      | `happyhorse-1.0-t2v`         | 15000              | 10 minutes                 |
| MiniMax Video   | `MiniMax-Hailuo-2.3`         | 5000               | 10 minutes                 |

#### Kling Authentication:
- API keys are formatted as `accessKey:secretKey`.
- A JWT (HS256) is generated internally with an expiration window for authenticated requests.

#### MiniMax Video Notes:
- Maps standard resolutions to provider-specific formats (`768P`, `1080P`).
- Supports both v1 and v2 video generation endpoints depending on model family (e.g., H3-family models use v2 task APIs).

Sources:  
- `[lib/media/adapters/seedance-adapter.ts:38-51]`  
- `[lib/media/adapters/kling-adapter.ts:20-76]`  
- `[lib/media/adapters/grok-video-adapter.ts:30-34]`  
- `[lib/media/adapters/happyhorse-adapter.ts:20-22]`  
- `[lib/media/adapters/minimax-video-adapter.ts:25-30]`  
- `[lib/media/video-providers.ts:34-134]`  


---

# Summary

OpenMAIC's image generation subsystem manages multiple third-party and local providers through a unified abstraction layer. Image requests specify prompts, aspect ratios, styles, and sizes, which are normalized per provider capabilities. On the server side, classroom outlines with embedded media generation requests are orchestrated comprehensively, generating, storing, and referencing media assets.

Video generation follows an async task-poll paradigm with concurrency managed uniformly via helper routines. Connectivity testing and model resolution provide robust setup and validation for users and administrators.

# References & Sources

- `[lib/media/image-providers.ts]()`
- `[lib/media/adapters/seedream-adapter.ts]()`
- `[lib/media/adapters/grok-image-adapter.ts]()`
- `[lib/media/video-providers.ts]()`
- `[lib/media/adapters/kling-adapter.ts]()`
- `[lib/media/adapters/seedance-adapter.ts]()`
- `[lib/media/adapters/grok-video-adapter.ts]()`
- `[lib/media/adapters/happyhorse-adapter.ts]()`
- `[lib/media/adapters/minimax-video-adapter.ts]()`

---

# Page: Text-to-Speech (TTS) & ASR

# Text-to-Speech (TTS) & ASR

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/settings/asr-settings.tsx](components/settings/asr-settings.tsx)
- [components/settings/tts-settings.tsx](components/settings/tts-settings.tsx)
- [lib/audio/asr-providers.ts](lib/audio/asr-providers.ts)
- [lib/audio/constants.ts](lib/audio/constants.ts)
- [lib/audio/tts-providers.ts](lib/audio/tts-providers.ts)
- [lib/audio/types.ts](lib/audio/types.ts)
- [lib/audio/voxcpm-registration.ts](lib/audio/voxcpm-registration.ts)
- [lib/audio/wav-utils.ts](lib/audio/wav-utils.ts)
- [lib/hooks/use-audio-recorder.ts](lib/hooks/use-audio-recorder.ts)
- [lib/pdf/mineru-cloud.ts](lib/pdf/mineru-cloud.ts)
- [lib/server/audio-provider-fetch.ts](lib/server/audio-provider-fetch.ts)
- [lib/server/fetch-with-redirect-validation.ts](lib/server/fetch-with-redirect-validation.ts)
- [lib/server/provider-fetch.ts](lib/server/provider-fetch.ts)
- [lib/utils/audio-player.ts](lib/utils/audio-player.ts)
- [tests/audio/audio-player-element-reuse.test.ts](tests/audio/audio-player-element-reuse.test.ts)
- [tests/audio/audio-player-failure-recovery.test.ts](tests/audio/audio-player-failure-recovery.test.ts)
- [tests/audio/audio-player-leak.test.ts](tests/audio/audio-player-leak.test.ts)
- [tests/audio/custom-asr.test.ts](tests/audio/custom-asr.test.ts)
- [tests/audio/openai-compatible-asr.test.ts](tests/audio/openai-compatible-asr.test.ts)
- [tests/audio/voxcpm-registered-voice.test.ts](tests/audio/voxcpm-registered-voice.test.ts)
- [tests/audio/voxcpm-registration.test.ts](tests/audio/voxcpm-registration.test.ts)
- [tests/audio/wav-utils.test.ts](tests/audio/wav-utils.test.ts)
- [tests/document/mineru-cloud-operator-policy.test.ts](tests/document/mineru-cloud-operator-policy.test.ts)
- [tests/document/mineru-cloud-transport.test.ts](tests/document/mineru-cloud-transport.test.ts)
- [tests/document/mineru-cloud.test.ts](tests/document/mineru-cloud.test.ts)
- [tests/server/audio-provider-fetch.test.ts](tests/server/audio-provider-fetch.test.ts)
- [tests/server/fetch-with-redirect-validation.test.ts](tests/server/fetch-with-redirect-validation.test.ts)

</details>



## Purpose and Scope

The media and audio infrastructure in OpenMAIC powers bidirectional voice interaction for AI educators, assistants, and student agents during classroom playback, slide narration, and live roundtable sessions. The core capabilities comprise:

- **Server-Side Audio Synthesis** — Abstracted factory pattern routing TTS payloads in `[lib/audio/tts-providers.ts:1-184]()` to providers like OpenAI, Azure, Qwen, Doubao, MiniMax, VoxCPM, and custom endpoints.
- **Strict Transport & SSRF Guarding** — Using `[lib/server/audio-provider-fetch.ts:1-137]()` to combine validated dispatcher pinning (`createValidatedDispatcher`) and redirect validation (`fetchWithRedirectValidation`) to protect outbound provider requests against DNS rebinding and private network bypass.
- **Voice Cloning & Persona Timbre Generation** — Integrating `voxcpm-tts` (via `[lib/audio/voxcpm.ts]()`) and `qwen-tts` voice clone groups (defined in `[lib/audio/constants.ts:86-100]()`).
- **Audio Player Pooling & Reusability** — Managing an HTML5 audio element lifecycle via `[lib/utils/audio-player.ts:38-125]()` to respect mobile autoplay restrictions, handle fallback blobs, and recover from failures (`[tests/audio/audio-player-failure-recovery.test.ts:59-193]()`).
- **ASR & Audio Recording** — Capturing microphone streams via `[lib/hooks/use-audio-recorder.ts:45-185]()` and transcribing via Whisper, browser-native Web Speech API, Qwen ASR, or custom endpoints using `[lib/audio/asr-providers.ts:170-183]()` and `[lib/audio/wav-utils.ts:79-102]()`.

Sources: `[lib/audio/tts-providers.ts:1-184]()`, `[lib/server/audio-provider-fetch.ts:1-137]()`, `[lib/audio/constants.ts:73-142]()`, `[lib/utils/audio-player.ts:38-125]()`, `[lib/hooks/use-audio-recorder.ts:45-185]()`, `[lib/audio/asr-providers.ts:170-183]()`

---

## System Architecture & Entity Mapping

The audio subsystem bridges React settings panels and recording hooks with backend routing handlers, provider registries, and secure transport layers.

### Diagram: Audio Subsystem Entity Mapping (Code Entity Space Bridge)

```mermaid
graph TB
    subgraph "React UI & Hooks Layer"
        TTSSettingsComp["TTSSettings<br/>(components/settings/tts-settings.tsx)"]
        ASRSettingsComp["ASRSettings<br/>(components/settings/asr-settings.tsx)"]
        AudioRecorderHook["useAudioRecorder<br/>(lib/hooks/use-audio-recorder.ts)"]
    end

    subgraph "State Management Layer"
        SettingsStore["useSettingsStore<br/>(lib/store/settings.ts)"]
    end

    subgraph "Transport & Security Layer"
        AudioFetch["audioProviderFetch<br/>(lib/server/audio-provider-fetch.ts)"]
        SsrfGuard["validateUrlForSSRF<br/>(lib/server/ssrf-guard.ts)"]
    end

    subgraph "Engine & Provider Layer"
        TTSProviders["generateTTS<br/>(lib/audio/tts-providers.ts)"]
        ASRProviders["transcribeAudio<br/>(lib/audio/asr-providers.ts)"]
        AudioConstants["TTS_PROVIDERS / ASR_PROVIDERS<br/>(lib/audio/constants.ts)"]
    end

    TTSSettingsComp --> SettingsStore
    ASRSettingsComp --> SettingsStore
    AudioRecorderHook --> ASRProviders
    
    TTSProviders --> AudioFetch
    ASRProviders --> AudioFetch
    AudioFetch --> SsrfGuard
    
    TTSProviders --> AudioConstants
    ASRProviders --> AudioConstants
```

Sources: `[components/settings/tts-settings.tsx:100-120]()`, `[components/settings/asr-settings.tsx:53-72]()`, `[lib/hooks/use-audio-recorder.ts:45-54]()`, `[lib/server/audio-provider-fetch.ts:103-137]()`, `[lib/audio/tts-providers.ts:131-137]()`, `[lib/audio/asr-providers.ts:170-183]()`

---

## TTS Backend & Secure Transport

Outbound TTS and ASR provider requests utilize a hardened transport module in `[lib/server/audio-provider-fetch.ts:1-137]()`. Because third-party provider endpoints (such as BYOK URLs) can attempt DNS rebinding or redirect to private/metadata IP addresses, `audioProviderFetch` integrates:
1. **Redirect Validation**: Drives requests with `redirect: 'manual'` via `[lib/server/fetch-with-redirect-validation.ts]()`, re-validating every redirect hop against the address policy.
2. **Pinned Undici Dispatcher**: Uses `[lib/server/pinned-dispatcher.ts]()` to install a custom `connect.lookup` function that pins resolved IPs to prevent TOCTOU DNS rebinding attacks.

### Diagram: TTS Generation Sequence & Transport Validation

```mermaid
sequenceDiagram
    participant Client as Client Component
    participant Route as app/api/generate/tts/route.ts
    participant Fetch as audioProviderFetch<br/>(lib/server/audio-provider-fetch.ts)
    participant Guard as validateUrlForSSRF<br/>(lib/server/ssrf-guard.ts)
    participant Provider as generateTTS<br/>(lib/audio/tts-providers.ts)

    Client->>Route: POST { text, ttsProviderId, ttsVoice, ... }
    Route->>Guard: validateUrlForSSRF(baseUrl)
    Guard-->>Route: Approved
    Route->>Provider: generateTTS(config, text)
    Provider->>Fetch: audioProviderFetch(url, init, policy)
    Fetch->>Fetch: Resolve DNS & Pin Dispatcher
    Fetch-->>Provider: Response (ArrayBuffer)
    Provider-->>Route: { audio: Uint8Array, format }
    Route-->>Client: { success: true, base64, format }
```

Sources: `[lib/server/audio-provider-fetch.ts:103-137]()`, `[lib/audio/tts-providers.ts:131-184]()`

---

## Voice Selection, Cloning & VoxCPM Integration

OpenMAIC supports extensive catalog voices, user-enrolled clones, and persona timbres.

### Supported Built-In TTS Providers

| Provider ID | Description & Registry Entry | Key Configuration Highlights |
| :--- | :--- | :--- |
| `openai-tts` | OpenAI Audio API `[lib/audio/constants.ts:176-195]()` | Models: `gpt-4o-mini-tts`, `tts-1` |
| `azure-tts` | Microsoft Azure Speech Services | Neural voices, regional endpoints |
| `qwen-tts` | DashScope Qwen Audio `[lib/audio/constants.ts:86-142]()` | Voice clones via `QWEN_VOICE_CLONE_GROUP_ID` |
| `voxcpm-tts` | VoxCPM2 persona timbre generator | Auto Voice requires prompt/context |
| `doubao-tts` | Volcengine Doubao TTS | Compound key format (`appId:accessKey`) handled in `[components/settings/tts-settings.tsx:46-92]()` |
| `minimax-tts` | MiniMax Speech HD/Turbo `[lib/audio/constants.ts:74-81]()` | Models like `speech-2.8-hd`, `speech-02-hd` |
| `browser-native-tts` | Web Speech API | Client-side only |

### Voice Cloning & Resolution Invariants
- **Qwen Clones**: `[lib/audio/constants.ts:131-142]()` enforces the model-follows-voice invariant via `resolveTTSModelForVoice()`, automatically routing clone voices to `QWEN_VOICE_CLONE_GROUP_ID`.
- **VoxCPM Backend**: `[lib/audio/voxcpm.ts]()` handles backend parameter normalization, supporting `VOXCPM_AUTO_VOICE_ID` and dynamic profile mapping.

Sources: `[lib/audio/constants.ts:74-186]`, `[lib/audio/tts-providers.ts:96-122]()`, `[components/settings/tts-settings.tsx:46-92]()`

---

## Audio Player Pooling & Playback Engine Integration

The playback infrastructure relies on `AudioPlayer` (`[lib/utils/audio-player.ts:38-168]()`) to stream pre-generated TTS audio bytes or fallback URLs.

- **Element Reuse**: To comply with strict mobile browser autoplay restrictions (which only permit programmatic `play()` on media elements initialized via direct user gestures), `AudioPlayer` maintains a single reusable HTML5 `<audio>` element across all lesson lines (`[lib/utils/audio-player.ts:92-98]()`).
- **Pool-First Resolution**: Audio assets are resolved pool-first via `[lib/media/resolve-audio-bytes.ts]()`, falling back to Dexie `audioFiles` or legacy URL fetches with a strict timeout (`LEGACY_URL_FETCH_TIMEOUT_MS`) (`[lib/utils/audio-player.ts:26-33]`, `[lib/utils/audio-player.ts:14-17]()`).
- **Failure Recovery**: As verified in `[tests/audio/audio-player-failure-recovery.test.ts:59-193]()`, playback errors (`NotAllowedError`, `NotSupportedError`, `AbortError`) correctly clean up active states, allowing subsequent lines to resume or advance via reading-time fallbacks.

Sources: `[lib/utils/audio-player.ts:38-168]()`, `[tests/audio/audio-player-failure-recovery.test.ts:59-193]()`

---

## ASR and Audio Recording Pipeline

User speech input is captured and converted for server transcription.

- **`useAudioRecorder` Hook**: Manages MediaRecorder instances, session tracking, timers, and abort controllers (`[lib/hooks/use-audio-recorder.ts:45-185]()`).
- **Audio Normalization**: `[lib/audio/wav-utils.ts:79-102]()` normalizes recorded blobs (converting browser WebM/Opus recordings into WAV/PCM when required by target models like Qwen3-ASR or providers lacking WebM support).
- **Transcription Endpoint**: Audio FormData packages are posted to `/api/transcription`, which delegates to `transcribeAudio` in `[lib/audio/asr-providers.ts:170-183]()` using Whisper, Qwen ASR, or custom endpoints.

Sources: `[lib/hooks/use-audio-recorder.ts:45-185]()`, `[lib/audio/wav-utils.ts:79-102]()`, `[lib/audio/asr-providers.ts:170-183]()`

---

# Page: PDF & Document Processing

# PDF & Document Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/document/extract.ts](lib/document/extract.ts)
- [lib/document/extractors/local-media.ts](lib/document/extractors/local-media.ts)
- [lib/document/extractors/media.ts](lib/document/extractors/media.ts)
- [lib/document/extractors/pdf.ts](lib/document/extractors/pdf.ts)
- [lib/document/extractors/registry.ts](lib/document/extractors/registry.ts)
- [lib/document/extractors/text.ts](lib/document/extractors/text.ts)
- [lib/document/index.ts](lib/document/index.ts)
- [lib/document/mime.ts](lib/document/mime.ts)
- [lib/document/pdf-compat.ts](lib/document/pdf-compat.ts)
- [lib/document/types.ts](lib/document/types.ts)
- [lib/pdf/pdf-providers.ts](lib/pdf/pdf-providers.ts)
- [lib/server/material-extraction/extract.ts](lib/server/material-extraction/extract.ts)
- [lib/server/material-extraction/owner-extraction.ts](lib/server/material-extraction/owner-extraction.ts)
- [lib/types/generation.ts](lib/types/generation.ts)
- [lib/workbench/material-upload-policy.ts](lib/workbench/material-upload-policy.ts)
- [tests/agent-runtime/material-extraction.test.ts](tests/agent-runtime/material-extraction.test.ts)
- [tests/api/parse-pdf-self-hosted-mineru.test.ts](tests/api/parse-pdf-self-hosted-mineru.test.ts)
- [tests/document/extractor-registry.test.ts](tests/document/extractor-registry.test.ts)
- [tests/document/local-media-extractor.test.ts](tests/document/local-media-extractor.test.ts)
- [tests/document/mime.test.ts](tests/document/mime.test.ts)
- [tests/document/pdf-compat.test.ts](tests/document/pdf-compat.test.ts)
- [tests/document/pdf-providers.test.ts](tests/document/pdf-providers.test.ts)
- [tests/persistence/_owner-extraction-scenarios.ts](tests/persistence/_owner-extraction-scenarios.ts)
- [tests/persistence/owner-material-extraction.pg.test.ts](tests/persistence/owner-material-extraction.pg.test.ts)
- [tests/workbench/material-upload-policy.test.ts](tests/workbench/material-upload-policy.test.ts)

</details>



PDF and document processing in OpenMAIC enables efficient extraction of textual content, images, tables, formulas, and layout information from uploaded course materials. This subsystem supports multiple document and media formats such as PDF, DOCX, PPTX, XLSX, TXT, Markdown, image files, audio, and video. The extracted information feeds into the two-stage content generation pipeline to assist in generating classroom scenes such as slides, quizzes, and interactive content [lib/types/generation.ts:1-6]().

---

## System Architecture & Extractor Seam

OpenMAIC employs a pluggable extraction registry that abstracts over several document and media parsing providers. Each provider exposes capabilities for different MIME types and formats.

The shared interface `DocumentExtractorProvider` defines the contract for document extraction [lib/document/types.ts:53-71](). The extractor consumes raw bytes from an uploaded file via `DocumentExtractorInput`, alongside configuration options such as API keys and provider-specific parameters, then returns a normalized `DocumentArtifact` representing the parsed content including text blocks, images, tables, formulas, and metadata [lib/document/types.ts:45-51](), [lib/document/types.ts:176-191]().

### Document Extraction Architecture & Data Flow

```mermaid
flowchart TB
    User["User Uploads Course Material"] --> Route["app/api/extract-document/route.ts"]
    Route --> Resolve["resolveServerAsset() / Multipart Parse"]
    Resolve --> Select["selectDocumentExtractorProvider()"]
    
    subgraph Registry ["lib/document/extractors/"]
        direction LR
        Text["plain-text (lib/document/extractors/text.ts)"]
        PDF["pdf.ts (unpdf / mineru / alidocmind)"]
        Media["media.ts (audio/video extractor)"]
    end

    Select --> Registry
    
    Registry --> Artifact["DocumentArtifact / MediaArtifact (lib/document/types.ts)"]
    Artifact --> Compat["parsedPdfToDocumentArtifact() (lib/document/pdf-compat.ts)"]
    Compat --> Pipeline["Generation Pipeline (lib/generation)"]
```
Sources: [lib/document/types.ts:45-71](), [lib/document/types.ts:176-191](), [lib/document/extractors/pdf.ts:1-66]()

---

## Provider Registry: unpdf vs. MinerU vs. AliDocMind

The extractor registry supports multiple document processing engines optimized for different deployment scales and capability requirements [tests/document/extractor-registry.test.ts:25-34]():

1. **`plain-text`**: A lightweight local extractor handling TXT and Markdown files without external dependencies [tests/document/extractor-registry.test.ts:58-76]().
2. **`unpdf`**: Built-in Node.js PDF parser using `unpdf` that extracts text, metadata, and basic images locally without requiring external services [lib/pdf/pdf-providers.ts:140-141]().
3. **`mineru` & `mineru-cloud`**: Advanced document parsers supporting PDF, modern Office formats (DOCX, PPTX, XLSX), and images. Self-hosted MinerU operates via `/file_parse` endpoints, while MinerU Cloud adds support for legacy OLE formats (`.doc`, `.ppt`, `.xls`) and asynchronous batch execution [tests/document/extractor-registry.test.ts:78-124]().
4. **`alidocmind`**: Aliyun's large-model document parsing service handling multi-format materials (PDF, Office, images) with OCR support [tests/document/extractor-registry.test.ts:33](), [lib/document/extractors/pdf.ts:40-45]().

### Self-Hosted MinerU Error Handling

When utilizing self-hosted MinerU instances, missing pipeline extras or uninstalled optional dependencies can trigger raw Python tracebacks or device allocation errors [lib/pdf/pdf-providers.ts:155-180](). The helper function `describeSelfHostedMinerUError()` intercepts these responses and translates them into actionable troubleshooting messages [lib/pdf/pdf-providers.ts:170-181]().

Sources: [lib/pdf/pdf-providers.ts:140-181](), [tests/document/extractor-registry.test.ts:25-124]()

---

## Multi-Format Course Material Upload & MIME Policy

The course material upload subsystem relies on a centralized format registry defined in `lib/document/mime.ts` to govern accepted file types and normalization policies across both classic upload routes and the Pro Workbench [lib/document/mime.ts:1-123](), [lib/workbench/material-upload-policy.ts:1-15]().

### MIME Normalization & Security Gates

Browsers and operating systems frequently report generic or ambiguous MIME types (such as `application/zip`, `application/octet-stream`, or generic Office container types like `application/vnd.ms-office` reported by Linux XDG environments) [tests/document/mime.test.ts:11-172](). 

The normalization function `normalizeDocumentMimeType()` inspects both the reported MIME type and the file extension to resolve canonical MIME types safely [tests/document/mime.test.ts:11-82](). Security guards prevent unknown MIME types from masquerading as supported formats via filename extensions [tests/document/mime.test.ts:105-128]().

Sources: [lib/document/mime.ts:1-123](), [lib/workbench/material-upload-policy.ts:1-111](), [tests/document/mime.test.ts:11-172]()

---

## Inline Image Extraction & Data Normalization

Extracted images from documents are encapsulated in the `PdfImage` interface, tracking metadata such as page numbers, dimensions, source document IDs, and filenames for citation back to the material [lib/types/generation.ts:16-33]().

### Vision Priority & Asset Binding

* **`visionPriority`**: Higher values indicate critical figures or diagrams that should be attached first when constructing prompts for vision-capable LLM models under token budget constraints [lib/types/generation.ts:32]().
* **Asset Allocation**: Extracted images are mapped to allocated asset pool IDs (`assetId`) or serialized into base64 data URLs via `PdfImage` and `ImageMapping` records [lib/types/generation.ts:16-38]().

```mermaid
graph TB
    PDFInput["Raw PDF Document Buffer"] --> Parser["parsePDF() / unpdf / MinerU"]
    Parser --> Artifact["DocumentArtifact (lib/document/types.ts)"]
    Artifact --> Compat["parsedPdfToDocumentArtifact() (lib/document/pdf-compat.ts)"]
    Compat --> PdfImg["PdfImage & assetId Allocation (lib/types/generation.ts)"]
    PdfImg --> Vision["Vision Budget Evaluator & visionPriority Sorting"]
    Vision --> LLM["Generation Pipeline Context"]
```
Sources: [lib/types/generation.ts:16-38](), [lib/document/types.ts:176-191](), [lib/document/pdf-compat.ts:1-60]()

---

## Verification Sequence & Size Limits

### Provider Verification Flow

Administrators can test extractor connectivity and credentials from the settings interface. The UI component `PDFSettings` invokes `/api/verify-pdf-provider`, which triggers a probe against the configured provider endpoint [components/settings/pdf-settings.tsx:35-104]().

```mermaid
sequenceDiagram
    participant UI as "PDFSettings"
    participant API as "/api/verify-pdf-provider"
    participant ProviderMgr as "lib/pdf/pdf-providers.ts"
    participant ExtEndpoint as "Remote Extractor Service"

    UI->>API: POST credentials & providerId
    API->>ProviderMgr: Invoke parsePDF() / parseWithMinerUCloud()
    ProviderMgr->>ExtEndpoint: Send connectivity probe
    ExtEndpoint-->>ProviderMgr: Return status / test parse
    ProviderMgr-->>API: Return verification result
    API-->>UI: Render success or failure diagnostic
```
Sources: [components/settings/pdf-settings.tsx:35-104](), [lib/pdf/pdf-providers.ts:1-150]()

### Document Size & Bundle Limits

OpenMAIC enforces strict size and count thresholds to prevent resource exhaustion during multi-document ingestion:

| Limit Scope | Threshold | Code Reference |
| :--- | :--- | :--- |
| Per-file size limit | 50 MB | `MAX_EXTRACT_DOCUMENT_FILE_SIZE_BYTES` [app/api/extract-document/route.ts:27]() |
| Max files per bundle | 10 files | `MAX_DOCUMENT_BUNDLE_FILES` [lib/document/bundle.ts:31]() |
| Total bundle size limit | 100 MB | `MAX_DOCUMENT_BUNDLE_TOTAL_SIZE_BYTES` [lib/document/bundle.ts:32]() |

Sources: [app/api/extract-document/route.ts:27](), [lib/document/index.ts:30-36]()

---

# Page: Export System

# Export System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup-workspace/action.yml](.github/actions/setup-workspace/action.yml)
- [components/stage/header-controls.tsx](components/stage/header-controls.tsx)
- [lib/export/classroom-zip-types.ts](lib/export/classroom-zip-types.ts)
- [lib/export/classroom-zip-utils.ts](lib/export/classroom-zip-utils.ts)
- [lib/export/css-asset-parser.ts](lib/export/css-asset-parser.ts)
- [lib/export/inline-assets-importmap.ts](lib/export/inline-assets-importmap.ts)
- [lib/export/inline-assets-shared.ts](lib/export/inline-assets-shared.ts)
- [lib/export/inline-assets.ts](lib/export/inline-assets.ts)
- [lib/export/narration.ts](lib/export/narration.ts)
- [lib/export/parse-srcset.d.ts](lib/export/parse-srcset.d.ts)
- [lib/export/pptx-scene-placeholders.ts](lib/export/pptx-scene-placeholders.ts)
- [lib/export/proxied-fetch.ts](lib/export/proxied-fetch.ts)
- [lib/export/svg-path-parser.ts](lib/export/svg-path-parser.ts)
- [lib/export/use-export-classroom.ts](lib/export/use-export-classroom.ts)
- [lib/export/use-export-pptx.ts](lib/export/use-export-pptx.ts)
- [lib/export/use-export-script.ts](lib/export/use-export-script.ts)
- [lib/import/use-import-classroom.ts](lib/import/use-import-classroom.ts)
- [lib/media/resolve-audio-bytes.ts](lib/media/resolve-audio-bytes.ts)
- [lib/video-export-app/prepare-interactive-html.ts](lib/video-export-app/prepare-interactive-html.ts)
- [lib/video-export-app/timeline-deps.ts](lib/video-export-app/timeline-deps.ts)
- [tests/audio/audio-player-pool-first.test.ts](tests/audio/audio-player-pool-first.test.ts)
- [tests/export/classroom-zip-legacy-audio.test.ts](tests/export/classroom-zip-legacy-audio.test.ts)
- [tests/export/classroom-zip-missing-audio.test.ts](tests/export/classroom-zip-missing-audio.test.ts)
- [tests/export/classroom-zip-pool-first.test.ts](tests/export/classroom-zip-pool-first.test.ts)
- [tests/export/classroom-zip.test.ts](tests/export/classroom-zip.test.ts)
- [tests/export/inline-assets-importmap.test.ts](tests/export/inline-assets-importmap.test.ts)
- [tests/export/inline-assets.test.ts](tests/export/inline-assets.test.ts)
- [tests/export/narration-script-export-readiness.test.ts](tests/export/narration-script-export-readiness.test.ts)
- [tests/export/narration-script-export.test.ts](tests/export/narration-script-export.test.ts)
- [tests/export/narration.test.ts](tests/export/narration.test.ts)
- [tests/export/pptx-scene-placeholders.test.ts](tests/export/pptx-scene-placeholders.test.ts)
- [tests/export/proxied-fetch.test.ts](tests/export/proxied-fetch.test.ts)
- [tests/export/resource-pack-export.test.ts](tests/export/resource-pack-export.test.ts)
- [tests/export/svg-path-parser.test.ts](tests/export/svg-path-parser.test.ts)
- [tests/import/server-backed-import-flow.test.ts](tests/import/server-backed-import-flow.test.ts)
- [tests/import/server-backed-import.test.ts](tests/import/server-backed-import.test.ts)
- [tests/media/resolve-audio-bytes.test.ts](tests/media/resolve-audio-bytes.test.ts)
- [tests/video-export/timeline-deps.test.ts](tests/video-export/timeline-deps.test.ts)
- [tests/workflows/ci-video-export-contract.test.ts](tests/workflows/ci-video-export-contract.test.ts)

</details>



The Export System in OpenMAIC enables converting generated classroom content into multiple portable formats. This includes editable PowerPoint presentations (`.pptx`) with native math support, comprehensive classroom resource packs (`.maic.zip`), narration script exports, inline asset embedding for self-contained execution, and a video export pipeline that produces MP4 files via the Hyperframes emitter and remote render service.

---

## Overview & Scope

This subsystem acts as a bridge between the internal interactive classroom state (stored in Zustand stores, IndexedDB, and server-backed document stores) and external file formats consumable by end users or external applications.

Key responsibilities:
- **PowerPoint Export:** Generate `.pptx` slide decks representing classroom scenes, preserving text styling, shapes, images, and native mathematical equations using LaTeX-to-OMML conversion [lib/export/use-export-pptx.ts:1-174]().
- **Resource Pack / ZIP Export:** Package the entire classroom — including manifests, audio files, images, and interactive HTML content — into a self-contained `.maic.zip` archive [lib/export/use-export-classroom.ts:38-109]().
- **Inline Asset Embedding:** Traverse HTML/CSS resources, fetch remote assets via a concurrent asset fetcher with retry limits, and inline them as data URIs [lib/export/inline-assets.ts:143-180]().
- **Narration Script Export:** Extract and serialize narration text from speech actions into Markdown or OOXML `.docx` formats for lesson preparation [lib/export/use-export-script.ts:1-187]().
- **Video Export Pipeline:** Compile an intermediate timeline IR, emit a Hyperframes project, collect multimedia assets, and compile all into an in-browser ZIP for upload to a remote render service which asynchronously produces MP4 files [lib/video-export-app/build-export-zip.ts:74-173](), [lib/store/video-render.ts:1-194]().

Sources: [lib/export/use-export-pptx.ts:1-174](), [lib/export/use-export-classroom.ts:38-109](), [lib/export/use-export-script.ts:1-187](), [lib/export/inline-assets.ts:143-180](), [lib/store/video-render.ts:1-194]()

---

## System Architecture & Export Entity Mapping

This section maps user-facing export concepts and system names to specific code modules, functions, and classes, illustrating how the export system's components correspond to architectural requirements.

### Bridge: Natural Language to Code Entity Space (Part 1)

```mermaid
graph TD
    subgraph "Natural-Language-Space"
        Req1[""Export as PPTX""]
        Req2[""Native Equations""]
        Req3[""Resource Pack / ZIP Export""]
        Req4[""Inline Asset Embedding""]
    end

    subgraph "Code-Entity-Space"
        FuncLatex[""latexToOmml()""]
        FileLatex[""lib/export/latex-to-omml.ts""]

        FuncBuildZip[""buildClassroomExportSnapshot()""]
        FileBuildZip[""lib/export/use-export-classroom.ts""]

        HookExportPPTX[""useExportPPTX()""]
        FileExportPPTX[""lib/export/use-export-pptx.ts""]

        FuncFetcher[""createAssetFetcher()""]
        FileFetcher[""lib/export/inline-assets.ts""]

        PkgMathML2OMML[""mathml2omml Package""]
        PkgPptxGen[""pptxgenjs Package""]
    end

    Req1 --> HookExportPPTX
    HookExportPPTX -.-> FileExportPPTX
    HookExportPPTX --> PkgPptxGen
    Req2 --> FuncLatex
    FuncLatex -.-> FileLatex
    Req2 --> PkgMathML2OMML

    Req3 --> FuncBuildZip
    FuncBuildZip -.-> FileBuildZip

    Req4 --> FuncFetcher
    FuncFetcher -.-> FileFetcher
```

Sources: [lib/export/use-export-pptx.ts:1-27](), [lib/export/use-export-classroom.ts:38-43](), [lib/export/inline-assets.ts:143-146]()

### Bridge: Natural Language to Code Entity Space (Video & Scripts)

```mermaid
graph TD
    subgraph "Natural-Language-Space"
        Req5[""Video Export / MP4 Render""]
        Req6[""Narration Script Export""]
        Req7[""SVG Path Processing""]
    end

    subgraph "Code-Entity-Space"
        FuncCompileVideo[""compileVideoTimeline()""]
        StoreVideoRender[""useVideoRenderStore""]
        FileVideoRenderStore[""lib/store/video-render.ts""]
        FuncEmitHyperframes[""emitHyperframes()""]
        RouteExportCap[""GET /api/export-video/capability""]

        HookExportScript[""useExportScript()""]
        FileExportScript[""lib/export/use-export-script.ts""]
        FuncCollectScripts[""collectSceneScripts()""]

        FuncSvgPoints[""toPoints()""]
        FuncSvgRange[""getSvgPathRange()""]
        FileSvgParser[""lib/export/svg-path-parser.ts""]
    end

    Req5 --> StoreVideoRender
    StoreVideoRender -.-> FileVideoRenderStore
    StoreVideoRender --> FuncCompileVideo
    Req5 --> FuncEmitHyperframes
    Req5 --> RouteExportCap

    Req6 --> HookExportScript
    HookExportScript -.-> FileExportScript
    HookExportScript --> FuncCollectScripts

    Req7 --> FuncSvgPoints
    Req7 --> FuncSvgRange
    FuncSvgPoints -.-> FileSvgParser
```

Sources: [lib/export/use-export-script.ts:13-22](), [lib/export/svg-path-parser.ts:47-158](), [lib/store/video-render.ts:1-194]()

---

## Video Export Pipeline

This pipeline enables exporting classroom content as high-quality MP4 videos via a staged compilation, packaging, and external rendering approach.

### Pipeline Architecture & Data Flow

```mermaid
graph TD
    subgraph "Store-Input"
        State[""useStageStore.getState()""]
        Doc[""accessDocument()""]
    end

    subgraph "Compiler-Passes"
        Deps[""createVideoTimelineDeps()""]
        IR[""compileVideoTimeline()""]
    end

    subgraph "Emitter-and-Collector"
        HF[""emitHyperframes()""]
        Zip[""packageVideoZip()""]
    end

    subgraph "Execution-Seams"
        Store[""useVideoRenderStore""]
        Service[""Render Service /api/render""]
    end

    State --> Deps
    Doc --> Deps
    Deps --> IR
    IR --> HF
    HF --> Zip
    Zip --> Store
    Store --> Service
```

### Key Pipeline Stages & Components

1. **Compilation to VideoTimeline IR:**  
   The IR is generated by reading current `Stage` and `Scene` states, collecting audio durations via `createVideoTimelineDeps()`, and producing a structured timeline representing video content [lib/video-export-app/build-export-zip.ts:74-121]().

2. **Hyperframes Project Emission:**  
   The IR is fed into the `emitHyperframes()` function, producing a static web project including `index.html`, JavaScript timelines, CSS, and asset manifests [lib/video-export/emit-hyperframes/index.ts:4-11]().

3. **Asset Collection & ZIP Packaging:**  
   Rendered PNG frames and narration media blobs are collected from cache/IndexedDB and compressed into a ZIP archive using `JSZip` [lib/video-export-app/build-export-zip.ts:172]().

4. **Render Service & Capability Check:**  
   The isolated render container accepts ZIP projects via `/api/render`, compiling them asynchronously into MP4 files. Capability is checked via `/api/export-video/capability` [app/api/export-video/capability/route.ts:13-16]().

5. **Video Render Store:**  
   The global Zustand store `useVideoRenderStore` manages the MP4 render lifecycle, polling status, and progress [lib/store/video-render.ts:1-194]().

Sources: [lib/video-export-app/build-export-zip.ts:74-173](), [lib/export/emit-hyperframes/index.ts:4-11](), [app/api/export-video/capability/route.ts:13-16](), [lib/store/video-render.ts:1-194]()

---

## PowerPoint Export Logic

OpenMAIC generates PowerPoint presentations using the `pptxgenjs` library, incorporating native math via OMML and rich text parsing [lib/export/use-export-pptx.ts:1-27]().

### Implementation Details

- Export logic is wrapped in the `useExportPPTX()` React hook [lib/export/use-export-pptx.ts:1-30]().
- Slide elements are processed individually:
  - Text elements parse embedded HTML into an AST via `toAST` and map each node to `pptxgen.TextProps` containing styles for bold, italic, underline, color, and highlight [lib/export/use-export-pptx.ts:76-178]().
  - Mathematical formulas written in LaTeX are converted into Office Math Markup Language (OMML) format using `latexToOmml()` so equations remain editable in PowerPoint [lib/export/use-export-pptx.ts:27]().
  - SVG paths associated with shapes are parsed and converted to sequences of cubic Bézier curves using `toPoints()` and `getSvgPathRange()`. The parser defends against malformed LLM-generated paths by returning empty arrays instead of throwing [lib/export/svg-path-parser.ts:47-158]().

- Colors are normalized via `tinycolor` to handle transparency and formatting constraints required by `pptxgenjs` [lib/export/use-export-pptx.ts:64-72]().

Sources: [lib/export/use-export-pptx.ts:1-178](), [lib/export/svg-path-parser.ts:47-158]()

---

## Classroom Resource Pack / ZIP Export & Inline Asset Embedding

Classroom content can be exported as a portable resource pack (`.maic.zip`) containing all media, manifests, and self-contained interactive HTML documents [lib/export/use-export-classroom.ts:62-109]().

### Export Workflow & Asset Inlining

- **Document Snapshot:** `buildClassroomExportSnapshot()` accesses the authoritative persisted document via `accessDocument()` to ensure consistent references and IDs [lib/export/use-export-classroom.ts:138-153]().
- **Asset Manifest & Media Collection:** Builds an asset manifest via `buildStageAssetManifest()` and collects audio/video assets from IndexedDB or the asset pool [lib/export/use-export-classroom.ts:30-36]().
- **HTML Asset Inlining:** `inlineHtmlAssets()` parses interactive HTML content, discovers external references (`<link>`, `<script>`, `<img>`, `url()`), and fetches them using `createAssetFetcher()` [lib/export/inline-assets.ts:143-180]().
- **Robust Fetching Strategy:** `createAssetFetcher()` implements a 3-attempt retry policy with exponential backoff and enforces maximum asset byte limits (`DEFAULT_MAX_ASSET_BYTES = 8MB`) [lib/export/inline-assets.ts:141-180]().

Sources: [lib/export/use-export-classroom.ts:38-167](), [lib/export/inline-assets.ts:141-180]()

---

## Narration Script Export

For offline lesson preparation and review, narration speech text can be exported as Markdown or OOXML `.docx` files [lib/export/use-export-script.ts:1-12]().

### Workflow and Implementation

- `useExportScript()` orchestrates the export action and triggers file downloads [lib/export/use-export-script.ts:13-23]().
- Narration scripts are collected scene-by-scene via `collectSceneScripts()`, extracting `SpeechAction.text` entries in order while trimming whitespace [lib/export/use-export-script.ts:74-90]().
- Two primary serialization formats are supported:
  - **Markdown (`buildMarkdown`):** Neutralizes headings, escapes leading `#` characters, and normalizes line endings [lib/export/use-export-script.ts:93-135]().
  - **DOCX (`buildDocxDocument`):** Uses the `docx` library to construct native Word document paragraphs and headings [lib/export/use-export-script.ts:139-178]().
- Readiness validation via `isScriptExportReady()` ensures all scenes and media generation tasks are fully resolved before allowing export [lib/export/use-export-script.ts:52-62]().

Sources: [lib/export/use-export-script.ts:1-187]()

---

## Summary

OpenMAIC’s Export System provides robust, multi-format export capabilities:
- **PowerPoint Export:** Leverages rich text, svg path parsing, and OMML equation translation via `pptxgenjs`.
- **Resource Pack / ZIP Export:** Packages classroom state, manifests, and media assets securely.
- **Inline Asset Embedding:** Resolves and inlines external HTML/CSS dependencies with robust retry mechanisms.
- **Narration Script Export:** Compiles speech actions into clean Markdown and DOCX documents.
- **Video Export Pipeline:** Compiles timeline IR, emits Hyperframes projects, and interfaces with remote render services through global Zustand stores.

Sources: [lib/export/use-export-pptx.ts:1-174](), [lib/export/use-export-classroom.ts:38-167](), [lib/export/use-export-script.ts:1-187](), [lib/export/inline-assets.ts:143-180](), [lib/store/video-render.ts:1-194]()

---

# Page: Video Generation

# Video Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/media/image-providers.ts](lib/media/image-providers.ts)
- [lib/media/resolve-media-ref.ts](lib/media/resolve-media-ref.ts)
- [lib/media/types.ts](lib/media/types.ts)
- [lib/media/video-providers.ts](lib/media/video-providers.ts)
- [lib/server/agent-runtime/generate-video.ts](lib/server/agent-runtime/generate-video.ts)
- [lib/server/agent-runtime/media-tool-result.ts](lib/server/agent-runtime/media-tool-result.ts)
- [lib/server/media-origin.ts](lib/server/media-origin.ts)
- [lib/workbench/media-lifecycle.ts](lib/workbench/media-lifecycle.ts)
- [tests/agent-runtime/_fake-asset-store.ts](tests/agent-runtime/_fake-asset-store.ts)
- [tests/agent-runtime/generate-video.test.ts](tests/agent-runtime/generate-video.test.ts)
- [tests/media/media-placeholder-lease-guard.test.ts](tests/media/media-placeholder-lease-guard.test.ts)
- [tests/media/media-resolution-surface-matrix.test.ts](tests/media/media-resolution-surface-matrix.test.ts)
- [tests/media/minimax-video-provider.test.ts](tests/media/minimax-video-provider.test.ts)
- [tests/media/video-polled-adapters.test.ts](tests/media/video-polled-adapters.test.ts)
- [tests/media/video-provider-catalog.test.ts](tests/media/video-provider-catalog.test.ts)
- [tests/workbench/media-lifecycle.test.ts](tests/workbench/media-lifecycle.test.ts)

</details>



This page documents the video generation subsystem in OpenMAIC, detailing the provider registry (`lib/media/video-providers.ts`), request normalization (`lib/media/types.ts`), the asynchronous polled-task pattern (`lib/media/polled-task.ts`), supported provider adapters (Seedance, Kling, MiniMax, Grok Video, HappyHorse, and OpenRouter Video), and the agent-runtime `generate_video` tool integration (`lib/server/agent-runtime/generate-video.ts`).

---

## 1. Architecture & Provider Registry

OpenMAIC centralizes video generation configuration and routing through `lib/media/video-providers.ts` and `lib/media/types.ts`. The `VIDEO_PROVIDERS` registry defines supported models, aspect ratios, resolution limits, and API requirements for each backend [lib/media/video-providers.ts:34-134]().

Requests are initiated via `generateVideo()`, preceded by `normalizeVideoOptions()` which coerces user-supplied parameters (duration, resolution, aspect ratio) against provider capabilities [lib/media/video-providers.ts:165-194]().

### Video Generation Dispatch Architecture

```mermaid
graph TD
    UI["VideoSettingsComponent"] --> VP["generateVideo() lib/media/video-providers.ts"]
    VP -->|"config.providerId == 'seedance'"| SeedanceAdapter["generateWithSeedance() lib/media/adapters/seedance-adapter.ts"]
    VP -->|"config.providerId == 'kling'"| KlingAdapter["generateWithKling() lib/media/adapters/kling-adapter.ts"]
    VP -->|"config.providerId == 'minimax-video'"| MiniMaxAdapter["generateWithMiniMaxVideo() lib/media/adapters/minimax-video-adapter.ts"]
    VP -->|"config.providerId == 'grok-video'"| GrokAdapter["generateWithGrokVideo() lib/media/adapters/grok-video-adapter.ts"]
    VP -->|"config.providerId == 'happyhorse'"| HappyHorseAdapter["generateWithHappyHorse() lib/media/adapters/happyhorse-adapter.ts"]
    VP -->|"config.providerId == 'openrouter-video'"| OpenRouterAdapter["generateWithOpenRouterVideo() lib/media/adapters/openrouter-video-adapter.ts"]

    SeedanceAdapter --> PST["runPolledTask() lib/media/polled-task.ts"]
    KlingAdapter --> PST
    MiniMaxAdapter --> PST
    GrokAdapter --> PST
    HappyHorseAdapter --> PST
    OpenRouterAdapter --> PST
```

**Key Code Entities:**
| Code Entity | Description | Source |
| --- | --- | --- |
| `VideoGenerationOptions` | Typed request payload containing prompt, dimensions, aspect ratio, duration, and signal | [lib/media/types.ts:201-263]() |
| `normalizeVideoOptions()` | Coerces unsupported durations/resolutions to provider defaults | [lib/media/video-providers.ts:165-194]() |
| `generateVideo()` | Router function dispatching to specific provider adapters | [lib/media/video-providers.ts:136-158]() |
| `VIDEO_PROVIDERS` | Record mapping provider IDs to metadata and capability constraints | [lib/media/video-providers.ts:34-134]() |

Sources: [lib/media/types.ts:1-346](), [lib/media/video-providers.ts:1-194]()

---

## 2. Polled-Task Pattern for Asynchronous Video Generation

Because video generation requests typically take several minutes to render, providers use an asynchronous submit-and-poll pattern. OpenMAIC encapsulates this workflow via `runPolledTask()` [lib/media/types.ts:31]().

Adapters implement two phases:
1. **Submission (`submit`)**: Posts the generation job to the remote API and returns a task identifier (`taskId`).
2. **Polling (`poll`)**: Periodically queries the remote status endpoint until a terminal state (`succeeded`, `failed`, or `timeout`) is reached.

### Video Generation Polling Lifecycle

```mermaid
sequenceDiagram
    participant Adapter as "Provider Adapter"
    participant Runner as "runPolledTask lib/media/polled-task.ts"
    participant RemoteAPI as "Remote Provider API"

    Adapter->>Runner: "runPolledTask(submitFn, pollFn, options)"
    Runner->>Adapter: "submitFn()"
    Adapter->>RemoteAPI: "POST /tasks (prompt, model)"
    RemoteAPI-->>Adapter: "Returns task_id"
    Adapter-->>Runner: "taskId"

    loop Poll Loop
        Runner->>Runner: "Wait intervalMs"
        Runner->>Adapter: "pollFn(taskId)"
        Adapter->>RemoteAPI: "GET /tasks/{taskId}"
        RemoteAPI-->>Adapter: "Status response"
        alt Task Succeeded
            Adapter-->>Runner: "Result (url, duration, resolution)"
            Runner-->>Adapter: "Resolve promise"
            break
        else Task Failed
            Adapter-->>Runner: "Error message"
            Runner-->>Adapter: "Reject promise"
            break
        end
    end
```

Sources: [tests/media/video-polled-adapters.test.ts:30-217]()

---

## 3. Supported Video Generation Providers

The video registry supports the following production adapters [lib/media/video-providers.ts:34-134]():

- **Seedance (ByteDance / Ark API v3)**: Supports models such as `doubao-seedance-2-0-260128` and legacy Lite T2V [lib/media/video-providers.ts:40-59](). Uses Ark task endpoints [tests/media/video-polled-adapters.test.ts:61-63]().
- **Kling (Kuaishou)**: Requires JWT Bearer token authentication derived from `accessKey:secretKey` [tests/media/video-polled-adapters.test.ts:123-124](). Endpoints include `/v1/videos/text2video` [tests/media/video-polled-adapters.test.ts:141-142]().
- **MiniMax Video (Hailuo)**: Maps UI resolution settings (e.g. `720p`) to provider-specific tiers like `768P` (`768P` vs `1080P`) [tests/media/minimax-video-provider.test.ts:31-82]().
- **Grok Video (xAI)**: Uses endpoints under `https://api.x.ai/v1` with model `grok-imagine-video` [lib/media/video-providers.ts:96-105]().
- **HappyHorse (Alibaba Cloud DashScope)**: Requires `X-DashScope-Async: enable` headers and polls task status on DashScope endpoints [lib/media/video-providers.ts:106-116]().
- **OpenRouter Video**: Fetches live or catalog models such as `google/veo-3.1`, `kwaivgi/kling-v3.0-pro`, and `bytedance/seedance-2.5` [lib/media/video-providers.ts:117-134](). Note that legacy standalone native Veo integrations have been retired in favor of OpenRouter-hosted endpoints [tests/media/video-provider-catalog.test.ts:61-65]().

Sources: [lib/media/video-providers.ts:34-134](), [tests/media/video-provider-catalog.test.ts:1-89]()

---

## 4. Agent-Runtime Video Generation Tooling

The OpenMAIC agent runtime exposes video generation as an autonomous tool (`generate_video`) defined in `lib/server/agent-runtime/generate-video.ts`. This allows AI agents to construct visual content dynamically during course authoring sessions.

### Tool Execution Flow and Background Persistence

When an agent calls `generate_video`, the tool validates parameters using `GenerateVideoParams` [lib/server/agent-runtime/generate-video.ts:56-86](), returns an immediate placeholder (`gen_vid_*`) to the client, and delegates actual video rendering to a detached background task with a 15-minute timeout budget (`GENERATE_VIDEO_TIMEOUT_MS`) [lib/server/agent-runtime/generate-video.ts:51]().

### Agent Video Tooling & Completion Pipeline

```mermaid
graph TD
    Agent["Agent Runtime Session"] --> Tool["generate_video() lib/server/agent-runtime/generate-video.ts"]
    Tool --> Validate["Check GenerateVideoParams"]
    Validate --> Ret["Return gen_vid_* placeholder immediately"]
    Tool --> Background["Detached Background Job (15m timeout)"]
    Background --> ProviderCall["generateConfiguredVideo()"]
    ProviderCall --> StoreBytes["storeGeneratedAssetOrThrow() lib/server/store-generated-asset.ts"]
    StoreBytes --> EmitEvent["emitMediaReady() sessionId, data"]
    EmitEvent --> Lifecycle["media_ready Lifecycle Event"]
    Lifecycle --> ClientFold["applyMediaReadyFrame() lib/workbench/media-lifecycle.ts"]
```

**Key Code Entities:**
| Code Entity | Description | Source |
| --- | --- | --- |
| `GENERATE_VIDEO_TOOL_NAME` | Constant string `'generate_video'` registering the tool | [lib/server/agent-runtime/generate-video.ts:49]() |
| `GenerateVideoParams` | TypeBox schema validating `stageId`, `prompt`, `aspectRatio`, `durationSec`, and `resolution` | [lib/server/agent-runtime/generate-video.ts:56-86]() |
| `storeGeneratedAssetOrThrow()` | Allocates an asset ID in the storage partition and writes downloaded bytes | [lib/server/store-generated-asset.ts:33]() |
| `emitMediaReady()` | Sends a `media_ready` lifecycle event over the session control channel upon completion | [lib/server/agent-runtime/generate-video.ts:148]() |

Sources: [lib/server/agent-runtime/generate-video.ts:1-177](), [tests/agent-runtime/generate-video.test.ts:97-190]()

---

## 5. Media Resolution and Placeholder Leasing

Client-side UI components render video elements via `resolveMediaRef()` [lib/media/resolve-media-ref.ts:43-84()] and `useResolvedMediaRef()` [lib/media/resolve-media-ref.ts:103-125]().

When the background job completes, the server emits a `media_ready` frame [lib/workbench/media-lifecycle.ts:31-51()]. The client fold (`applyMediaReadyFrame()`) updates the local `useMediaGenerationStore` [lib/workbench/media-lifecycle.ts:53-86()]:
- **Pending/Generating state**: Elements render skeleton UI loaders with `gen_vid_*` placeholders [tests/workbench/media-lifecycle.test.ts:70-80]().
- **Done state**: Once the asset is stored in the pool (`ast_*`), `useResolvedMediaRef()` leases the asset bytes and transitions the element to playback readiness [tests/workbench/media-lifecycle.test.ts:114-146]().
- **Failed state**: Emits a structured error code and exposes retry affordances where permitted [tests/workbench/media-lifecycle.test.ts:148-168]().

Sources: [lib/media/resolve-media-ref.ts:43-125](), [lib/workbench/media-lifecycle.ts:31-86](), [tests/workbench/media-lifecycle.test.ts:32-191]()

---

# Page: RAG & Knowledge Retrieval

# 7.6 RAG & Knowledge Retrieval

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/pdf/mineru-parser.ts](lib/pdf/mineru-parser.ts)
- [lib/persistence/owner-materials.ts](lib/persistence/owner-materials.ts)
- [lib/server/material-extraction/document-images.ts](lib/server/material-extraction/document-images.ts)
- [lib/server/materials/extraction.ts](lib/server/materials/extraction.ts)
- [lib/server/materials/inline-images.ts](lib/server/materials/inline-images.ts)
- [lib/utils/base64.ts](lib/utils/base64.ts)
- [packages/@openmaic/generation/snippets/interactive-observation.md](packages/@openmaic/generation/snippets/interactive-observation.md)
- [packages/@openmaic/generation/test/interactive-prompt-examples.test.ts](packages/@openmaic/generation/test/interactive-prompt-examples.test.ts)
- [tests/agent-runtime/document-images.test.ts](tests/agent-runtime/document-images.test.ts)
- [tests/generation/interactive-observation-contract.test.ts](tests/generation/interactive-observation-contract.test.ts)
- [tests/persistence/_material-library-scenarios.ts](tests/persistence/_material-library-scenarios.ts)
- [tests/pg-contract-database.ts](tests/pg-contract-database.ts)
- [tests/server/generation-runs.pg.test.ts](tests/server/generation-runs.pg.test.ts)
- [tests/server/material-extraction.pg.test.ts](tests/server/material-extraction.pg.test.ts)
- [tests/server/materials/inline-images.test.ts](tests/server/materials/inline-images.test.ts)
- [vitest.config.ts](vitest.config.ts)

</details>



The Retrieval-Augmented Generation (RAG) subsystem in OpenMAIC enables the transformation of raw educational materials into searchable, structured knowledge. Leveraging document chunking, extraction pipelines, lexical indexing, and retrieval modalities, RAG grounds content generation and agent runtime interactions on concrete source materials. This page details the internal implementations, data flow, and key classes and functions underpinning RAG and knowledge retrieval in OpenMAIC.

---

## Purpose and Scope

This page documents the `lib/rag/` directory and its integration with document extractors (`lib/document/`), media extraction (`lib/document/extractors/`), and server-side runtime material management (`lib/persistence/owner-materials.ts`, `lib/server/materials/extraction.ts`). Topics include:

- Document and media ingestion pipeline from raw bytes to searchable artifacts.
- Chunking strategies and lexical index provider implementation.
- Supported knowledge modalities and formats.
- Material context retrieval via session-scoped agent tools.
- Visual grounding with PDF-extracted images, derivative sync, and media keyframes.

Sources:
- `lib/persistence/owner-materials.ts:1-151`
- `lib/server/materials/extraction.ts:1-84`
- `lib/server/material-extraction/document-images.ts:1-41`

---

## 1. Knowledge Ingestion Pipeline

The ingestion pipeline converts unstructured user-provided files—PDFs, Office documents, text files, images, audio, and video—into structured searchable knowledge used by RAG.

### Extraction Phase

Extraction is implemented via pluggable providers conforming to document and media contracts:

- `DocumentExtractorProvider`: Parses documents into a `DocumentArtifact` (blocks, assets, citations, diagnostics) [tests/agent-runtime/document-images.test.ts:10-15]().
- Owner-level extractions handle embedded images by rewriting references to derivatives [lib/server/material-extraction/document-images.ts:1-41]() and downloading remote minerU gateway results [lib/server/materials/inline-images.ts:1-42]().

#### Document Extractors
- **Plain Text**: For `.txt` and markdown files, local text extractors decode buffers with standard text encodings.
- **PDF & Office**: Providers include `mineru`, `mineru-cloud`, and `alidocmind` that parse PDFs, DOCX, and images, extracting structured blocks and images [lib/pdf/mineru-parser.ts:1-122]().
- Extraction runs asynchronously, caching results keyed by content digest and extractor version.

#### Media Extractors
- **Local-FFmpeg**: Uses ffmpeg and ASR (automatic speech recognition) tools to produce transcripts and generate keyframes [lib/document/extractors/local-media.ts:1-202]().
- **Cloud Providers**: Services like AliDocMind provide media parsing APIs [lib/document/extractors/media.ts:16-59]().

### Chunking & Indexing Phase
- Text blocks are segmented using Unicode grapheme boundaries [lib/rag/chunking/grapheme.ts]() to produce clean chunks.
- Chunks are stored and indexed within the lexical index provider for query and retrieval during classroom generation or agent tool execution.

---

### Data Flow Diagram: Knowledge Ingestion Pipeline

```mermaid
flowchart TD
    U["User Upload: FileBytes"] --> Ext["DocumentExtractorProvider / MediaExtractorProvider"]
    Ext --> Art["DocumentArtifact / MediaArtifact"]
    Art --> Chk["DocumentChunker"]
    Chk --> Idx["InMemoryLexicalIndex.addDocuments"]
```

**Sources:**  
- `lib/pdf/mineru-parser.ts:13-122`  
- `lib/server/materials/inline-images.ts:1-42`  
- `lib/server/material-extraction/document-images.ts:1-41`  

---

## 2. InMemoryLexicalIndex Provider

OpenMAIC uses a zero-dependency, in-memory lexical index as the default retrieval provider, implemented by `InMemoryLexicalIndex` [lib/rag/providers/in-memory-lexical-index.ts]().

### Features:
- **Keyword Lexical Search**: Matches query keywords to chunk text tokens.
- **Metadata Filtering**: Supports filters by source document, page number, and MIME type.
- **Ranking**: Ranks retrieved chunks by relevance score.

### Key Class
```ts
class InMemoryLexicalIndex implements KnowledgeIndex {
  addDocuments(docs: IndexDocument[]): Promise<void>;
  search(query: string, filters?: SearchFilters): Promise<SearchResult[]>;
}
```

Sources:
- `lib/rag/providers/in-memory-lexical-index.ts`

---

## 3. Knowledge Modalities & Material Context

RAG supports multiple knowledge modalities derived from diverse file types:

| Modality       | Extractor Provider(s)             | Extracted Blocks/Artifacts                                      |
|----------------|----------------------------------|----------------------------------------------------------------|
| Text/Markdown  | Local plain-text extractor        | `text`, `markdown` blocks                                       |
| PDF/Office Docs| `mineru`, `mineru-cloud`, `alidocmind` | `text`, `table`, `formula`, `image` blocks and assets          |
| Audio/Video    | `local-ffmpeg`, `alidocmind`     | Transcript segments (time-anchored), video keyframes / images  |

### Visual Grounding: Derivative & Image Sync
Extracted images carry enriched metadata such as page numbers, dimensions, and source citation info. Remote image URLs from cloud extractors (e.g., MinerU gateways) are safely fetched via `inlineRemoteImages` [lib/server/materials/inline-images.ts:1-42]() and mapped to localized derivative references (`openmaic-derivative:<key>`) [lib/server/material-extraction/document-images.ts:25-41]().

Sources:
- `lib/server/materials/inline-images.ts:1-42`
- `lib/server/material-extraction/document-images.ts:1-41`

---

## 4. Session-Scoped Material Tools & Retrieval

At runtime, agent sessions maintain material contexts reflecting user-uploaded files and processed knowledge. The function `buildMaterialTools` creates retrieval tools scoped to a session [lib/persistence/owner-materials.ts:1-151]().

### Available Tools
- `list_materials`: Lists available session materials.
- `read_material`: Retrieves text content of a material in page-offset chunks.
- `search_material`: Performs case-insensitive literal string search within material text.
- `extract_material`: Kicks off extraction of asynchronously processed sources.

### Retrieval Flow in Agent Execution
```
User Query -> Agent Tool (read_material/search_material) -> InMemoryLexicalIndex -> Relevant Chunks -> LLM Prompt Augmentation
```

---

### Data Flow Diagram: Retrieval during Agent Execution

```mermaid
flowchart LR
    Q["User Query (Natural Language)"] --> T["Agent Runtime Tool (read_material/search_material)"]
    T --> I["InMemoryLexicalIndex.search"]
    I --> C["Relevant Document Chunks"]
    C --> W["untrustedMaterialBlock Wrapper"]
    W --> LLM["LLMProvider Augmented Prompt"]
```

**Sources:**  
- `lib/persistence/owner-materials.ts:1-151`  
- `lib/server/materials/extraction.ts:1-84`  

---

## 5. Summary Diagrams Linking Natural Language to Code Entities

### Diagram A: Natural Language File Upload to Document Extraction Code

```mermaid
flowchart TD
    UserFile["User Upload (PDF, DOCX, TXT, Media)"]
    DocumentCycle["Extraction Cycle"]
    PDFExtractor["extractMinerUResult (lib/pdf/mineru-parser.ts:14)"]
    InlineDownloader["inlineRemoteImages (lib/server/materials/inline-images.ts:12)"]
    DocumentImages["ownerDocumentOutcome (lib/server/material-extraction/document-images.ts)"]
    
    UserFile --> DocumentCycle
    DocumentCycle --> PDFExtractor
    PDFExtractor --> InlineDownloader
    InlineDownloader --> DocumentImages
```

### Diagram B: Retrieval & In-Memory Lexical Search Code Integration

```mermaid
flowchart LR
    AgentQuery["Agent Natural Language Query"]
    OwnerMaterials["ownerMaterialRecord (lib/persistence/owner-materials.ts:131)"]
    LexicalIndex["InMemoryLexicalIndex (lib/rag/providers/in-memory-lexical-index.ts)"]
    ExtractionRunner["runClaimedOwnerMaterialExtraction (lib/server/materials/extraction.ts:47)"]
    LLMProvider["LLMProvider Prompt Augmentation"]

    AgentQuery --> OwnerMaterials
    OwnerMaterials --> ExtractionRunner
    ExtractionRunner --> LexicalIndex
    LexicalIndex --> LLMProvider
```

---

## References and Sources

- `lib/pdf/mineru-parser.ts:1-123` — MinerU result parser  
- `lib/server/materials/inline-images.ts:1-42` — Remote image inline fetcher  
- `lib/server/material-extraction/document-images.ts:1-41` — Owner-level document extraction & derivative reference syncing  
- `lib/persistence/owner-materials.ts:1-151` — Owner-scoped material library record structures  
- `lib/server/materials/extraction.ts:1-84` — Background extraction pipeline and result packaging  
- `lib/rag/providers/in-memory-lexical-index.ts` — In-memory lexical index provider  
- `lib/rag/chunking/grapheme.ts` — Unicode-aware chunking logic

---

# Page: Web Search & Web Fetch

# Web Search & Web Fetch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/provider/probe-models/route.ts](app/api/provider/probe-models/route.ts)
- [lib/config/app-attribution.ts](lib/config/app-attribution.ts)
- [lib/config/preset-ids.ts](lib/config/preset-ids.ts)
- [lib/config/token-plan-presets.ts](lib/config/token-plan-presets.ts)
- [lib/server/model-fetch.ts](lib/server/model-fetch.ts)
- [lib/web-fetch/providers/deepseek.ts](lib/web-fetch/providers/deepseek.ts)
- [lib/web-search/bocha.ts](lib/web-search/bocha.ts)
- [tests/ai/llm-app-attribution.test.ts](tests/ai/llm-app-attribution.test.ts)
- [tests/api/probe-models.test.ts](tests/api/probe-models.test.ts)
- [tests/api/verify-pdf-provider.test.ts](tests/api/verify-pdf-provider.test.ts)
- [tests/config/app-attribution.test.ts](tests/config/app-attribution.test.ts)
- [tests/config/provider-presets.test.ts](tests/config/provider-presets.test.ts)
- [tests/model-settings/token-plan.test.ts](tests/model-settings/token-plan.test.ts)
- [tests/server/model-config/workspace-web-endpoints.test.ts](tests/server/model-config/workspace-web-endpoints.test.ts)
- [tests/server/model-fetch-http.test.ts](tests/server/model-fetch-http.test.ts)
- [tests/server/model-fetch-timeout.test.ts](tests/server/model-fetch-timeout.test.ts)
- [tests/server/model-fetch.test.ts](tests/server/model-fetch.test.ts)
- [tests/web-fetch/deepseek.test.ts](tests/web-fetch/deepseek.test.ts)

</details>



The web search and web fetch subsystems in OpenMAIC enable agents, curriculum planners, and the classroom generation pipeline to query real-time external knowledge, incorporate up-to-date facts, and extract full-page markdown content from URLs. This page documents provider adapters (Bocha, Baidu, DeepSeek, Brave, etc.), server-side key resolution, token plan integrations, and how search/fetch results feed downstream prompts.

Sources: [lib/web-fetch/providers/deepseek.ts:1-157](), [lib/web-search/bocha.ts:1-126](), [lib/config/token-plan-presets.ts:1-101](), [app/api/web-search/route.ts:1-182]()

---

## 1. Subsystem Architecture & Data Flow

The web search and fetch pipeline bridges natural language queries or specific URLs to external provider APIs, enforcing server-side security, proxy routing, response parsing, and prompt injection formatting.

```mermaid
graph TD
    subgraph "Natural Language & Generation Space"
      NL["Raw User Prompt or PDF Text"] --> QueryRewrite["buildSearchQuery() (LLM)"]
      URLInput["Target URL"] --> FetchCall["webFetch() adapter"]
    end

    subgraph "Code Entity Space"
      QueryRewrite --> API["POST /api/web-search (route.ts)"]
      FetchCall --> DeepSeekFetch["deepseek.extract() (lib/web-fetch/providers/deepseek.ts)"]
      API --> ServerConfig["resolveClassroomWebSearchConfig() (server/web-search-config.ts)"]
      ServerConfig --> Dispatcher["searchWeb() (lib/web-search/index.ts)"]
      Dispatcher --> BochaAdapter["searchWithBocha() (lib/web-search/bocha.ts)"]
      DeepSeekFetch --> ProxyFetch["proxyFetch() (lib/server/proxy-fetch.ts)"]
      BochaAdapter --> ProxyFetch
      ProxyFetch --> Formatter["formatSearchResultsAsContext() (lib/web-search/format.ts)"]
    end

    Formatter --> LLMInjection["LLM Prompt Injection (Classroom Outline & Scene Generators)"]
    DeepSeekFetch --> LLMInjection

    style NL fill:none,stroke:#000,stroke-width:2px
    style API fill:none,stroke:#000,stroke-width:2px
    style Dispatcher fill:none,stroke:#000,stroke-width:2px
    style ServerConfig fill:none,stroke:#000,stroke-width:2px
    style DeepSeekFetch fill:none,stroke:#000,stroke-width:2px
```

*Figure 1: End-to-end architecture bridging natural language and code entities for search and fetch operations.*

Sources: [lib/web-fetch/providers/deepseek.ts:27-155](), [lib/web-search/bocha.ts:48-112](), [lib/server/web-search-config.ts:1-151]()

---

## 2. Provider Registry & Adapters (`lib/web-search/` and `lib/web-fetch/`)

OpenMAIC organizes search and fetch capabilities into decoupled provider modules supporting API keys, custom base URLs, and token plan associations.

### Web Search Providers
- **Bocha (`searchWithBocha`)**: Uses raw REST API via `proxyFetch` pointing to `https://api.bocha.cn/v1/web-search` with freshness control and structured summaries [lib/web-search/bocha.ts:48-112]().
- **Baidu (`searchWithBaidu`)**: Aggregates multi-sub-sources (`webSearch`, `baike`, `scholar`) via concurrent parallel requests.
- **Brave Search (`searchWithBrave`)**: Supports API mode and a fallback HTML scraping mode using regex snippet extraction [lib/web-search/brave.ts:1-178]().
- **Tavily, Exa, Claude, MiniMax, Doubao, SearXNG**: Additional modular adapters registered in `lib/web-search/constants.ts`.

### Web Fetch Providers
- **DeepSeek (`deepseek.extract`)**: Implements URL content extraction via DeepSeek's tools endpoint `POST /v1/tools/fetch` [lib/web-fetch/providers/deepseek.ts:77-93]().

Sources: [lib/web-search/bocha.ts:1-126](), [lib/web-fetch/providers/deepseek.ts:27-155]()

---

## 3. Deep-Dive: DeepSeek Web Fetch Adapter (`lib/web-fetch/providers/deepseek.ts`)

The DeepSeek fetch adapter extracts markdown content from target URLs using DeepSeek's tool endpoint with robust transport retry logic and timeout boundaries.

```mermaid
graph TD
    subgraph "Code Entity Space"
      Call["deepseek.extract(url, options)"] --> Validate["Validate URL Protocol & Length"]
      Validate --> Resolve["deepseek.resolveCredentials()"]
      Resolve --> Agent["undici Agent Setup & proxyFetch()"]
      Agent --> AttemptLoop["Transport Attempt Loop (Max 2)"]
      AttemptLoop --> CheckErr{"isTransportError()?"}
      CheckErr -- Yes & Attempt 0 --> AttemptLoop
      CheckErr -- No or Attempt 1 --> Throw["Throw Error"]
      AttemptLoop --> ResponseOk{"Response.ok?"}
      ResponseOk -- No --> MapErr["Map HTTP 403/404 or Generic Error"]
      ResponseOk -- Yes --> ReadBody["readWithTruncation() (builtin-extraction.ts)"]
      ReadBody --> ParseJSON["JSON.parse() & Extract markdown & title"]
    end

    style Call fill:none,stroke:#000,stroke-width:2px
    style Agent fill:none,stroke:#000,stroke-width:2px
    style AttemptLoop fill:none,stroke:#000,stroke-width:2px
```

*Figure 2: Execution flow and transport error recovery in DeepSeek web fetch.*

### Key Implementation Mechanisms
- **Transport Error Detection (`isTransportError`)**: Scrutinizes error codes (`ECONNRESET`, `ETIMEDOUT`, TLS errors) to permit exactly one retry for transport-level failures [lib/web-fetch/providers/deepseek.ts:8-25]().
- **Endpoint Normalization**: Uses `deepseekToolsEndpoint()` to resolve official base URLs like `https://api.deepseek.com` to `https://api.deepseek.com/v1/tools/fetch` while preserving proxy or gateway prefixes [lib/web-fetch/providers/deepseek.ts:77](), [tests/web-fetch/deepseek.test.ts:16-28]().
- **Byte Limits & Truncation**: Enforces maximum payload sizing via `readWithTruncation()` to prevent memory exhaustion [lib/web-fetch/providers/deepseek.ts:126-133]().

Sources: [lib/web-fetch/providers/deepseek.ts:1-157](), [tests/web-fetch/deepseek.test.ts:1-162]()

---

## 4. Server-Side Key Resolution & Security (`lib/server/web-search-config.ts`)

To protect against SSRF and credential leaks, OpenMAIC validates all web search and fetch configurations on the server.

```mermaid
graph TD
  DIREQ["Client Request: providerId, apiKey?, baseUrl?"]
  CHECK["isServerConfiguredProvider(providerId)?"]
  DROP["Discard client apiKey and baseUrl"]
  VALIDATE["resolveSafeClientWebSearchBaseUrl()"]
  ALLOWLIST["Allowed official URLs?"]
  ERROR["Throw invalid base URL error"]
  RESOLVE["Final base URL & API key (server overrides if applicable)"]
  CONF["Resolved Web Search Config"]

  DIREQ --> CHECK
  CHECK -- Yes --> DROP --> RESOLVE --> CONF
  CHECK -- No --> VALIDATE --> ALLOWLIST
  ALLOWLIST -- No --> ERROR
  ALLOWLIST -- Yes --> RESOLVE --> CONF
```

*Figure 3: Secure validation pipeline for client-provided web search and fetch configurations.*

### Key Functions
- `resolveSafeClientWebSearchBaseUrl()`: Ensures client-supplied base URLs match pre-approved official registries or token plan specs [lib/server/web-search-config.ts:58-93]().
- `resolveClassroomWebSearchConfig()`: Merges environment variables, token plan allocations, and server overrides [lib/server/web-search-config.ts:104-151]().

Sources: [lib/server/web-search-config.ts:1-151](), [tests/server/model-config/workspace-web-endpoints.test.ts:1-96]()

---

## 5. Token Plan Integration

Token plans (such as TokenDance, MiniMax, Kimi Coding Plan, and DeepSeek) bundle LLM, image, video, TTS, web search, and web fetch modalities under a unified API key and preset definition [lib/config/token-plan-presets.ts:1-101]().

- **Modality Mapping**: `TOKEN_PLAN_PRESETS` maps `webSearch` and `webFetch` targets directly to provider IDs and gateway base URLs [lib/config/token-plan-presets.ts:78-85]().
- **Preset Resolution**: `tests/config/provider-presets.test.ts` verifies that token plans correctly expose web capabilities alongside chat and media registries [tests/config/provider-presets.test.ts:66-87]().

Sources: [lib/config/token-plan-presets.ts:1-101](), [tests/config/provider-presets.test.ts:1-142]()

---

## 6. Feeding Results into Generation Prompts

Search and fetch outputs are formatted into structured textual context blocks using `formatSearchResultsAsContext()` and injected into LLM prompts during classroom outline and scene generation.

- **Context Assembly**: Sources, URLs, titles, and extracted markdown snippets are appended to system prompts.
- **Budget Management**: Results are truncated and filtered to adhere to model context window token limits.

Sources: [app/api/web-search/route.ts:173-178](), [lib/web-search/index.ts:13-13]()

---

# Page: Asset Pool & Media Byte Resolution

# Asset Pool & Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/proxy-media/route.ts](app/api/proxy-media/route.ts)
- [lib/server/agent-runtime/fetch-url.ts](lib/server/agent-runtime/fetch-url.ts)
- [lib/server/pinned-dispatcher.ts](lib/server/pinned-dispatcher.ts)
- [lib/server/ssrf-guard.ts](lib/server/ssrf-guard.ts)
- [packages/@openmaic/dsl/src/storage.ts](packages/@openmaic/dsl/src/storage.ts)
- [packages/@openmaic/storage/README.md](packages/@openmaic/storage/README.md)
- [packages/@openmaic/storage/docs/asset-http-contract.md](packages/@openmaic/storage/docs/asset-http-contract.md)
- [packages/@openmaic/storage/docs/document-http-contract.md](packages/@openmaic/storage/docs/document-http-contract.md)
- [packages/@openmaic/storage/src/asset/blob.ts](packages/@openmaic/storage/src/asset/blob.ts)
- [packages/@openmaic/storage/src/asset/browser-store.ts](packages/@openmaic/storage/src/asset/browser-store.ts)
- [packages/@openmaic/storage/src/asset/id.ts](packages/@openmaic/storage/src/asset/id.ts)
- [packages/@openmaic/storage/src/asset/references.ts](packages/@openmaic/storage/src/asset/references.ts)
- [packages/@openmaic/storage/src/document/pg.ts](packages/@openmaic/storage/src/document/pg.ts)
- [packages/@openmaic/storage/src/runtime/pg.ts](packages/@openmaic/storage/src/runtime/pg.ts)
- [packages/@openmaic/storage/test/asset-cache.test.ts](packages/@openmaic/storage/test/asset-cache.test.ts)
- [packages/@openmaic/storage/test/asset-contract.ts](packages/@openmaic/storage/test/asset-contract.ts)
- [packages/@openmaic/storage/test/asset-lifecycle.test.ts](packages/@openmaic/storage/test/asset-lifecycle.test.ts)
- [packages/@openmaic/storage/test/asset-store.test.ts](packages/@openmaic/storage/test/asset-store.test.ts)
- [packages/@openmaic/storage/test/pg-document-store.test.ts](packages/@openmaic/storage/test/pg-document-store.test.ts)
- [packages/@openmaic/storage/test/setup.ts](packages/@openmaic/storage/test/setup.ts)
- [tests/api/proxy-media.test.ts](tests/api/proxy-media.test.ts)
- [tests/server/proxy-media-rebinding.test.ts](tests/server/proxy-media-rebinding.test.ts)
- [tests/server/ssrf-guard.test.ts](tests/server/ssrf-guard.test.ts)
- [tests/server/tts-route-missing-key.test.ts](tests/server/tts-route-missing-key.test.ts)

</details>



## Purpose & Scope
This page documents OpenMAIC's content-addressed asset registry and media byte resolution system (`@openmaic/storage`). It covers the opaque asset ID scheme, decoupled blob/byte store backends, staged writes, per-principal quota enforcement, offline garbage collection via `AssetCollector`, proxy-media serving with SSRF protections, and the multi-tiered `resolveStoredBytes` helper.

Sources: `packages/@openmaic/storage/README.md:1-107`

---

## 1. Content-Addressed Asset Registry & Identifiers

OpenMAIC manages binary media assets (images, audio, video) through a content-addressed indirection layer.

- **Asset Identifiers (`AssetId`)**: An opaque string prefixed with `ast_` naming a registry entry (`packages/@openmaic/storage/test/asset-contract.ts:30-37`). Documents embed only the `AssetId`, allowing courses to remain portable and independent of provider-specific URLs or expiration timestamps.
- **Content Hashing**: Blobs are indexed by a cryptographically secure digest (`ContentHash`, SHA-256) ensuring storage deduplication (`packages/@openmaic/storage/README.md:43-48`). The content hash never leaves the storage package boundary (`packages/@openmaic/storage/README.md:48-50`).
- **Browser Registry**: `BrowserAssetStore` implements an IndexedDB registry combining a deduplicated `blobs` table and an entry table inside a single transaction (`packages/@openmaic/storage/README.md:28-32`).

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        A["Asset Ingestion"] --> B["Content Hashing"]
        B --> C["Content-Addressed Storage"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        D["contentHashOf"] --> E["ContentHash"]
        E --> F["PgAssetByteStore"]
        G["toAssetId"] --> H["AssetId"]
    end

    A -.-> D
    B -.-> E
    C -.-> F
    H -.-> G

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
Sources: `packages/@openmaic/storage/README.md:33-52`, `packages/@openmaic/storage/test/asset-contract.ts:30-37`

---

## 2. Pluggable Byte Store Backends & Staged Writes

The storage subsystem separates metadata maintenance from physical byte persistence via the `AssetByteStore` interface (`packages/@openmaic/storage/README.md:28`).

- **PostgreSQL Byte Store (`PgAssetByteStore`)**: Stores raw bytes in `BYTEA` columns within `asset_blobs`, participating directly in transaction contexts (`packages/@openmaic/storage/test/asset-lifecycle.test.ts:60-75`).
- **External Byte Stores**: S3 or HTTP remote stores declare `writesOutsideRegistryDatabase = true` to allow asynchronous or external blob persistence while transactional registry metadata guarantees referential integrity (`packages/@openmaic/storage/test/asset-lifecycle.test.ts:62`).
- **Staged Writes & Epoch Fencing**: Asset allocations initiate as uncommitted or pending records. Document reference synchronization commits them atomically during write operations.

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        A["Abstract Byte Storage"] --> B["PostgreSQL Backend"]
        A --> C["S3 Object Store"]
        A --> D["HTTP Remote Store"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        E["AssetByteStore"] --> F["PgAssetByteStore"]
        E --> G["S3AssetByteStore"]
        E --> H["HttpAssetStore"]
    end

    B -.-> F
    C -.-> G
    D -.-> H

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
Sources: `packages/@openmaic/storage/README.md:52-60`, `packages/@openmaic/storage/test/asset-lifecycle.test.ts:60-75`

---

## 3. Quotas, Invariants & Offline Reclamation

Storage utilization and stale asset cleanup are governed by strict transactional accounting.

- **Per-Principal Quotas**: Server deployments account byte quotas on a principal's logical live entries (`packages/@openmaic/storage/README.md:59-64`). Exceeding quotas raises `AssetQuotaExceededError` (`packages/@openmaic/storage/test/asset-lifecycle.test.ts:52`).
- **Offline Garbage Collection (`AssetCollector`)**: Periodically scans `asset_entries` to purge unreferenced blobs past a grace period and clean up expired pending allocations (`packages/@openmaic/storage/test/asset-lifecycle.test.ts:12-42`).
- **Reference Tracking**: Document writes update `document_asset_refs` tables inside active transactions (`packages/@openmaic/storage/test/asset-lifecycle.test.ts:153-162`).

Sources: `packages/@openmaic/storage/README.md:53-76`, `packages/@openmaic/storage/test/asset-lifecycle.test.ts:12-54`

---

## 4. Byte Serving, Proxy-Media & HTTP Transport

Media bytes are exposed through the asset HTTP contract and server-side proxies (`app/api/proxy-media/route.ts`).

- **Asset HTTP Handler**: Implements REST endpoints (`POST /assets`, `GET /assets/{id}/content`, `PUT /assets/{id}/content`, `DELETE /assets/{id}`) with principal isolation and revision headers (`packages/@openmaic/storage/docs/asset-http-contract.md:1-50`).
- **Proxy Media Route (`/api/proxy-media`)**: Downloads remote media assets server-side to bypass browser CORS restrictions and persist them into IndexedDB (`app/api/proxy-media/route.ts:1-12`).
- **SSRF Guarding**: Outbound media fetches run through strict URL validation (`validateUrlForSSRF`) and pinned dispatchers to block internal network access and cloud metadata endpoints (`app/api/proxy-media/route.ts:33-42`).

Sources: `app/api/proxy-media/route.ts:1-115`, `packages/@openmaic/storage/docs/asset-http-contract.md:1-50`

---

## 5. Pool-First Media Byte Resolution Helpers

Export pipelines and playback systems resolve media assets via multi-tiered retrieval strategies.

- **Resolution Fallback Chain**: 
  1. **Active Asset Pool**: Queries the primary asset store for authoritative content-addressed bytes.
  2. **Compatibility Cache**: Falls back to `MediaFileRecord` tables keyed by stage and reference.
  3. **Task State Machine**: Resolves URLs dynamically via active generation tasks if local buffers are missing.
- **Resolution Gating**: Blocks stale cached assets while background regeneration runs are active.

Sources: `lib/media/resolve-stored-bytes.ts:1-69`

---

# Page: Standalone HTML Player

# Standalone HTML Player

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/slide-renderer/components/element/ChartElement/Chart.tsx](components/slide-renderer/components/element/ChartElement/Chart.tsx)
- [components/slide-renderer/components/element/ChartElement/chartOption.ts](components/slide-renderer/components/element/ChartElement/chartOption.ts)
- [lib/export/classroom-zip-types.ts](lib/export/classroom-zip-types.ts)
- [lib/export/classroom-zip-utils.ts](lib/export/classroom-zip-utils.ts)
- [lib/export/use-export-classroom.ts](lib/export/use-export-classroom.ts)
- [lib/import/use-import-classroom.ts](lib/import/use-import-classroom.ts)
- [lib/media/resolve-audio-bytes.ts](lib/media/resolve-audio-bytes.ts)
- [lib/standalone-player/chart-animation.ts](lib/standalone-player/chart-animation.ts)
- [lib/video-export-app/timeline-deps.ts](lib/video-export-app/timeline-deps.ts)
- [packages/@openmaic/renderer/src/elements/chart/Chart.tsx](packages/@openmaic/renderer/src/elements/chart/Chart.tsx)
- [packages/@openmaic/renderer/src/elements/chart/chartOption.ts](packages/@openmaic/renderer/src/elements/chart/chartOption.ts)
- [packages/@openmaic/renderer/src/elements/chart/chartRuntime.ts](packages/@openmaic/renderer/src/elements/chart/chartRuntime.ts)
- [packages/@openmaic/renderer/src/elements/chart/clipRepaint.ts](packages/@openmaic/renderer/src/elements/chart/clipRepaint.ts)
- [packages/@openmaic/renderer/test/elements/chart/Chart.test.tsx](packages/@openmaic/renderer/test/elements/chart/Chart.test.tsx)
- [packages/@openmaic/renderer/test/elements/chart/clipRepaint.test.ts](packages/@openmaic/renderer/test/elements/chart/clipRepaint.test.ts)
- [tests/audio/audio-player-pool-first.test.ts](tests/audio/audio-player-pool-first.test.ts)
- [tests/export/classroom-zip-legacy-audio.test.ts](tests/export/classroom-zip-legacy-audio.test.ts)
- [tests/export/classroom-zip-missing-audio.test.ts](tests/export/classroom-zip-missing-audio.test.ts)
- [tests/export/classroom-zip-pool-first.test.ts](tests/export/classroom-zip-pool-first.test.ts)
- [tests/export/classroom-zip.test.ts](tests/export/classroom-zip.test.ts)
- [tests/import/server-backed-import-flow.test.ts](tests/import/server-backed-import-flow.test.ts)
- [tests/import/server-backed-import.test.ts](tests/import/server-backed-import.test.ts)
- [tests/media/resolve-audio-bytes.test.ts](tests/media/resolve-audio-bytes.test.ts)
- [tests/slide-renderer/chart-layout.test.ts](tests/slide-renderer/chart-layout.test.ts)
- [tests/slide-renderer/chart-option-axis-labels.test.ts](tests/slide-renderer/chart-option-axis-labels.test.ts)
- [tests/video-export/timeline-deps.test.ts](tests/video-export/timeline-deps.test.ts)

</details>



The standalone HTML player subsystem (`lib/standalone-player`) and export pipeline bundle an entire OpenMAIC classroom—including metadata, multi-agent definitions, scenes, slide canvases, narration audio, images, and interactive widgets—into a single self-contained `.html` file or a portable `.maic.zip` archive [lib/export/use-export-classroom.ts:56-76](). This enables completely offline playback in standard web browsers without requiring an active server connection, database, or network asset fetching.

---

## 1. Export Snapshot Architecture

The standalone HTML exporter and the classroom ZIP exporter share a unified serialization boundary. The system generates a single authoritative `ClassroomExportSnapshot` containing a structured `ClassroomManifest` and a map of raw binary payloads (`files`) [lib/export/use-export-classroom.ts:62-76]().

```mermaid
graph TD
    subgraph "Authoritative State"
        A["Stage & Document Store" /lib/document-store.ts] -->| "accessDocument()" | B["ClassroomExportSnapshot" /lib/export/use-export-classroom.ts]
    end
    subgraph "Snapshot Serialization"
        B -->| "manifest" | C["ClassroomManifest" /lib/export/classroom-zip-types.ts]
        B -->| "files Map<string, Blob>" | D["Media Payloads & Audio" /lib/export/classroom-zip-utils.ts]
    end
    subgraph "Target Bundles"
        C & D -->| "ZIP Packager" | E[".maic.zip Archive"]
        C & D -->| "HTML Inliner" | F["Standalone .html Player"]
    end

    classDef default stroke:#333,fill:#fff;
```

*Sources: [lib/export/use-export-classroom.ts:56-76](), [lib/export/classroom-zip-types.ts:14-24]()*

The export process performs the following steps:
1. Accesses the authoritative document store to retrieve the latest stage configuration and clean scene states [lib/export/use-export-classroom.ts:149-153]().
2. Collects referenced audio rows and media files using explicit asset manifest entries rather than broad table scans, preventing orphaned rows from entering the bundle [lib/export/classroom-zip-utils.ts:145-186]().
3. Normalizes media references so that all binary data can be resolved via relative paths or base64-encoded strings within the standalone HTML DOM.

---

## 2. Scene Renderers and Offline Playback Runtime

Inside the standalone bundle, the player runtime unpacks the embedded manifest and mounts a stripped-down version of the playback engine. 

```mermaid
graph TD
    subgraph "Standalone DOM"
        A["HTML Container Index"] --> B["Player Controller Loop"]
        B --> C["Scene Switcher & Timeline"]
    end
    subgraph "Embedded Renderers"
        C --> D["Slide Renderer @openmaic/renderer" /packages/@openmaic/renderer/]
        C --> E["Quiz Evaluator"]
        C --> F["Interactive Widget Host" /lib/types/stage.ts]
    end
    subgraph "Asset Resolution"
        D & E & F --> G["Inline Base64 / Blob Store" /lib/export/inline-assets.ts]
    end

    classDef default stroke:#333,fill:#fff;
```

*Sources: [lib/export/use-export-classroom.ts:43-52](), [packages/@openmaic/renderer/src/elements/chart/Chart.tsx]()()*

- **Slide Elements**: Rendered via `@openmaic/renderer`, supporting text, shapes, tables, and images [packages/@openmaic/renderer/src/elements/chart/Chart.tsx:22-135]().
- **Interactive Scenes**: HTML snippets and widget assets are processed by `inlineSceneContent`, which rewrites asset links into data URIs or local archive blobs [lib/export/use-export-classroom.ts:43-52]().

---

## 3. Captions, Speech, and Chart Animation

To reproduce the multi-agent lecture experience offline, the standalone player manages time-stamped action sequences (speech, spotlight, laser pointer, and whiteboard reveals):

- **Audio & Captions**: Speech actions bind narration audio blobs directly from the archive file map. Subtitles and captions are rendered synchronously as audio playback progresses.
- **Chart Rendering & Animation**: Charts use Apache ECharts configured via `getChartOption` [components/slide-renderer/components/element/ChartElement/chartOption.ts:31-39](). The chart runtime initializes in SVG mode (`renderer: 'svg'`) to ensure crisp scaling and compatibility with offline rendering constraints [packages/@openmaic/renderer/src/elements/chart/Chart.tsx:89]().
- **Chart Animations**: Animation triggers and clip-path repaints (`isWebKitEngine`, `repaintClipPaths`) ensure that rendered series and animated transitions execute correctly within the standalone browser environment without external network dependencies [packages/@openmaic/renderer/src/elements/chart/Chart.tsx:91-97]().

```mermaid
graph TD
    subgraph "Action Stream"
        A["Speech Action" /lib/types/action.ts] -->| "Play Audio Blob" | B["Audio Element Pool"]
        A -->| "Render Subtitles" | C["Caption Overlay"]
    end
    subgraph "Chart Subsystem"
        D["ChartElement Prop" /packages/@openmaic/renderer/src/elements/chart/Chart.tsx] -->| "loadChartRuntime()" | E["ECharts SVG Core"]
        E --> F["getChartOption()" /components/slide-renderer/components/element/ChartElement/chartOption.ts]
        F --> G["Animated SVG Canvas"]
    end

    classDef default stroke:#333,fill:#fff;
```

*Sources: [packages/@openmaic/renderer/src/elements/chart/chartRuntime.ts:14-38](), [packages/@openmaic/renderer/src/elements/chart/Chart.tsx:22-135](), [components/slide-renderer/components/element/ChartElement/chartOption.ts:31-39]()*

---

## 4. Size Management, Inlining, and ZIP Fallbacks

Because self-contained HTML files embed all necessary assets (images, fonts, small audio clips) inline via base64 encoding, bundle size management is critical:

- **Asset Inlining**: The `inlineHtmlAssets` utility scans HTML strings and CSS blocks, fetching external references and serializing them into data URIs [lib/export/use-export-classroom.ts:32-36]().
- **Fallback Thresholds**: When total media payload sizes exceed single-file browser limits or performance thresholds for DOM parsing, the export system automatically falls back to generating a `.maic.zip` archive containing a directory structure (`audio/`, `media/`, `manifest.json`) instead of a single HTML file [lib/export/use-export-classroom.ts:9-17]().
- **Missing Asset Handling**: Unresolved or evicted audio/video assets are tracked via `missingAudioCount` and report structures (`InlineReport`), allowing the player to gracefully skip missing items or display placeholders without runtime exceptions [lib/export/use-export-classroom.ts:43-76]().

Sources: [lib/export/use-export-classroom.ts:30-109](), [lib/export/classroom-zip-utils.ts:145-186]()

---

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [components/settings/index.tsx](components/settings/index.tsx)
- [lib/server/provider-config.ts](lib/server/provider-config.ts)
- [lib/store/settings.ts](lib/store/settings.ts)
- [tests/server/provider-config.test.ts](tests/server/provider-config.test.ts)

</details>



This page provides a high-level overview of the configuration system in OpenMAIC, outlining how server-side credentials, capability slots, feature flags, and user preferences are managed and resolved. For in-depth technical specifications, refer to the child pages linked throughout this section.

## Configuration Architecture & Resolution Flow

OpenMAIC employs a multi-layered configuration strategy combining YAML configuration files, environment variables, server-side credential sealing, and a client-side Zustand store (`lib/store/settings.ts`) [lib/store/settings.ts:10-17](). Server-side configuration is managed via `server-providers.yml` and environment variables parsed by `lib/server/provider-config.ts` [lib/server/provider-config.ts:15-17](), ensuring that sensitive credentials never leave the server node. Client preferences and token plans are synchronized dynamically through API endpoints and persisted via KVStore.

Title: Configuration Layer Bridge
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NC1["UserPreferencesAndPlayback"]
        NC2["ServerModelCredentials"]
        NC3["CapabilitySlotRouting"]
    end

    subgraph "Code_Entity_Space"
        CE1["SettingsState (lib/store/settings.ts)"]
        CE2["ServerProviderEntry (lib/server/provider-config.ts)"]
        CE3["ModelCapabilitySlots (lib/config/model-slots.ts)"]
    end

    NC1 --> CE1
    NC2 --> CE2
    NC3 --> CE3
```
Sources: [lib/store/settings.ts:10-17](), [lib/server/provider-config.ts:15-17](), [.env.example:7-12]()

---

## LLM Provider Configuration

LLM providers are registered through strict provider-prefixed model mappings. The system resolves provider API keys, base URLs, and authorized model pins (`*_MODELS`) defined in environment variables or `server-providers.yml` [lib/server/provider-config.ts:38-53](). Server-managed credentials take precedence over client-supplied overrides, preventing unauthorized access.

For detailed documentation on the `PROVIDERS` registry, provider prefixes, `.env.local` versus `openmaic.yml` resolution, model allowlists, and reasoning parameter setup, see [LLM Provider Configuration](#8.1).

Sources: [lib/server/provider-config.ts:38-53](), [.env.example:31-46]()

---

## PDF Provider Settings

PDF processing and text extraction rely on pluggable backends such as `unpdf` for local lightweight parsing and `mineru` (or `mineru-cloud`) for advanced layout and structural analysis [lib/server/provider-config.ts:124-128](). These providers are configured through environment variables or server provider configurations.

To learn more about engine features, connectivity probing, and verification endpoints, see [PDF Provider Settings](#8.2).

Sources: [lib/server/provider-config.ts:124-128](), [tests/server/provider-config.test.ts:43-46]()

---

## Media Provider Configuration

Media generation capabilities—including image generation, text-to-speech (TTS), automatic speech recognition (ASR), and video synthesis—are governed by modular provider adapters. Administrators can configure API keys, base URLs, and model lists, or apply fleet-wide force-disable switches via capability sections (`tts`, `asr`, `image`, `video`, `webSearch`) [lib/server/provider-config.ts:175-206]().

For detailed instructions on image generation models, voice cloning targets, audio player pooling, and force-disable switches, see [Media Provider Configuration](#8.3).

Sources: [lib/server/provider-config.ts:175-206](), [.env.example:130-149]()

---

## User Profile & Preferences

User preferences, layout dimensions, playback speeds, narration voice picks, and speech input languages are managed via `SettingsState` in `lib/store/settings.ts` [lib/store/settings.ts:90-142](). These settings persist locally and synchronize across sessions using the `@openmaic/storage` KVStore under the `account` scope.

Title: User Preferences Mapping
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        NLP1["PlaybackSpeedTier"]
        NLP2["NarrationVoiceOverride"]
        NLP3["UIWorkspaceDimensions"]
    end

    subgraph "Code_Entity_Space"
        CEP1["PLAYBACK_SPEEDS (lib/store/settings.ts)"]
        CEP2["agentVoiceOverrides (lib/store/settings.ts)"]
        CEP3["chatAreaWidth (lib/store/settings.ts)"]
    end

    NLP1 --> CEP1
    NLP2 --> CEP2
    NLP3 --> CEP3
```
For deeper insights into migrations, default fallback strategies, and KV persistence, see [User Profile & Preferences](#8.4).

Sources: [lib/store/settings.ts:41-43](), [lib/store/settings.ts:90-142]()

---

## Feature Flags

Experimental features, debugging panels, and advanced generation runtimes are controlled through feature flags defined in `lib/config/feature-flags.ts`. These flags gate features such as the Pi chat runtime, agent workbench capabilities, and enhanced video export pipelines.

For a complete catalog of flags and instructions on enabling experimental modes, see [Feature Flags](#8.5).

Sources: [components/settings/index.tsx:58-62]()

---

## openmaic.yml Slots & Token Plans

OpenMAIC utilizes a capability slot model (`llm`, `agent`, `course.outline`, `image`, `video`, `tts`, `asr`, `webSearch`, `sandbox`) configured within `openmaic.yml`. This abstracts specific model instances into architectural capability slots alongside Token Plan presets.

For detailed coverage of preset identifiers, workspace model-config storage, and reset semantics, see [openmaic.yml Slots & Token Plans](#8.6).

Sources: [.env.example:7-18](), [lib/server/provider-config.ts:1-12]()

---

# Page: LLM Provider Configuration

# LLM Provider Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [components/settings/index.tsx](components/settings/index.tsx)
- [lib/agent/runtime/stream-fn.ts](lib/agent/runtime/stream-fn.ts)
- [lib/ai/llm.ts](lib/ai/llm.ts)
- [lib/ai/model-metadata.ts](lib/ai/model-metadata.ts)
- [lib/ai/providers.ts](lib/ai/providers.ts)
- [lib/ai/reasoning-sse.ts](lib/ai/reasoning-sse.ts)
- [lib/server/provider-config.ts](lib/server/provider-config.ts)
- [lib/store/settings.ts](lib/store/settings.ts)
- [lib/types/provider.ts](lib/types/provider.ts)
- [packages/docs/content/docs/supported-models.ar.mdx](packages/docs/content/docs/supported-models.ar.mdx)
- [packages/docs/content/docs/supported-models.ja.mdx](packages/docs/content/docs/supported-models.ja.mdx)
- [packages/docs/content/docs/supported-models.mdx](packages/docs/content/docs/supported-models.mdx)
- [packages/docs/content/docs/supported-models.ru.mdx](packages/docs/content/docs/supported-models.ru.mdx)
- [packages/docs/content/docs/supported-models.zh-cn.mdx](packages/docs/content/docs/supported-models.zh-cn.mdx)
- [packages/docs/content/docs/supported-models.zh-tw.mdx](packages/docs/content/docs/supported-models.zh-tw.mdx)
- [tests/ai/anthropic-provider.test.ts](tests/ai/anthropic-provider.test.ts)
- [tests/ai/llm-thinking-options.test.ts](tests/ai/llm-thinking-options.test.ts)
- [tests/ai/openai-provider.test.ts](tests/ai/openai-provider.test.ts)
- [tests/ai/openai-sdk-integration.test.ts](tests/ai/openai-sdk-integration.test.ts)
- [tests/ai/reasoning-sse.test.ts](tests/ai/reasoning-sse.test.ts)
- [tests/ai/thinking-config.test.ts](tests/ai/thinking-config.test.ts)
- [tests/lib/agent/runtime/legacy-child-transport-consumer.test.ts](tests/lib/agent/runtime/legacy-child-transport-consumer.test.ts)
- [tests/lib/agent/runtime/stream-fn-contract.test.ts](tests/lib/agent/runtime/stream-fn-contract.test.ts)
- [tests/lib/agent/runtime/stream-fn-images.test.ts](tests/lib/agent/runtime/stream-fn-images.test.ts)
- [tests/lib/agent/runtime/stream-fn-usage.test.ts](tests/lib/agent/runtime/stream-fn-usage.test.ts)
- [tests/lib/agent/runtime/stream-fn.test.ts](tests/lib/agent/runtime/stream-fn.test.ts)
- [tests/server/provider-config.test.ts](tests/server/provider-config.test.ts)

</details>



This page documents how OpenMAIC configures and resolves Large Language Model (LLM) providers, model selections, API keys, and related settings to support classroom generation and multi-agent orchestration. It details environment variables, `openmaic.yml` / `server-providers.yml` resolution logic, model allowlists, and thinking/reasoning configurations.

---

## Purpose and Scope

OpenMAIC supports multi-layered LLM provider configuration. This reference explains:
- The `PROVIDERS` registry and provider prefix rules (`[lib/ai/providers.ts]`).
- Configuration file resolution (`openmaic.yml`, `server-providers.yml`, and `.env.local` fallbacks).
- Server-managed credentials and model allowlists (`*_MODELS`).
- Model resolution logic (`[lib/server/resolve-model.ts]`).
- Fine-grained reasoning/thinking capability configuration (`[lib/ai/thinking-config.ts]`, `[lib/ai/model-metadata.ts]`).

Sources: `[lib/server/provider-config.ts:1-65]`, `[lib/server/resolve-model.ts:1-154]`, `[lib/ai/providers.ts:1-85]`, `[.env.example:1-43]`

---

## Configuration Resolution: .env.local vs openmaic.yml / server-providers.yml

OpenMAIC reads model and provider settings through a precedence hierarchy:

1. **`openmaic.yml` (or `OPENMAIC_CONFIG` path)**: The primary configuration file parsed at startup via `js-yaml`. It can reference environment variables using interpolation syntax like `${OPENAI_API_KEY}`.
2. **`server-providers.yml` / Legacy Environment Variables**: Fallback configuration mechanism where environment variables (`[PREFIX]_API_KEY`, `[PREFIX]_BASE_URL`, `[PREFIX]_MODELS`) configure providers directly if `openmaic.yml` is absent.
3. **Client-side overrides**: Sanitized user inputs from the settings store (`[lib/store/settings.ts]()`), restricted by server policies.

```mermaid
graph TD
    subgraph "Code Entity Space"
        Startup["lib/server/provider-config.ts:loadServerConfig"]
        YamlParser["js-yaml parse (openmaic.yml)"]
        EnvFallback["process.env lookup (LLM_ENV_MAP)"]
        ResolvedStore["ServerConfig Record"]
    end

    Startup --> YamlParser
    YamlParser -->|Valid YAML found| ResolvedStore
    YamlParser -->|Not found / Legacy mode| EnvFallback
    EnvFallback --> ResolvedStore

    classDef code fill:#f9f,stroke:#333,stroke-width:2px;
```

*Diagram: Natural Language to Code Mapping for Server Configuration Resolution (`loadServerConfig` in `lib/server/provider-config.ts`).*

Sources: `[.env.example:1-43]`, `[lib/server/provider-config.ts:1-65]`, `[lib/store/settings.ts:1-15]`

---

## PROVIDERS Registry and Provider Prefixes

Every model string in OpenMAIC requires a provider prefix separated by a colon (`{providerId}:{modelId}`) to guarantee unambiguous routing. The built-in provider registry is defined in `[lib/ai/providers.ts]()` under `PROVIDERS`.

| Provider ID | Environment Prefix | Vercel AI SDK Integration |
|---|---|---|
| `openai` | `OPENAI` | `createOpenAI` (`[lib/ai/providers.ts:31]()`) |
| `azure` | `AZURE_OPENAI` | `createAzure` (`[lib/ai/providers.ts:32]()`) |
| `anthropic` | `ANTHROPIC` | `createAnthropic` (`[lib/ai/providers.ts:33]()`) |
| `google` | `GOOGLE` | `createGoogleGenerativeAI` (`[lib/ai/providers.ts:35]()`) |
| `deepseek` | `DEEPSEEK` | OpenAI-compatible adapter |
| `qwen` | `QWEN` | OpenAI-compatible adapter |

```mermaid
sequenceDiagram
    participant Client as "Client Model String (openai:gpt-5.6)"
    participant Parser as "lib/server/resolve-model.ts:parseModelString"
    participant Registry as "lib/ai/providers.ts:PROVIDERS"
    participant Factory as "Vercel AI SDK createOpenAI()"

    Client->>Parser: Pass modelString
    Parser->>Registry: Lookup providerId ("openai")
    Registry-->>Parser: Return ProviderConfig
    Parser->>Factory: Initialize language model with resolved apiKey & baseUrl
    Factory-->>Parser: Return LanguageModel instance
```

*Diagram: Natural Language to Code Mapping for Provider Resolution Flow (`parseModelString` and `getModel`).*

Sources: `[lib/ai/providers.ts:31-85]`, `[lib/server/resolve-model.ts:40-95]`

---

## Model Allicences and Server-Managed Security

Server-managed credentials authorize only the explicit `*_MODELS` list (e.g., `OPENAI_MODELS`, `DEEPSEEK_MODELS`) defined in environment variables or `openmaic.yml`. Catalogue models are not implicitly authorized. 

- **Whitelist Enforcement**: `assertDeploymentModelAuthorized` (`[lib/server/model-config/model-authorization.ts]()`) rejects any model ID not present in the authorized deployment list.
- **SSRF Protection**: Base URLs supplied via unmanaged connections are vetted using `validateUrlForSSRF` during model resolution (`[lib/server/resolve-model.ts]()`).

Sources: `[.env.example:31-43]`, `[lib/server/model-config/model-authorization.ts:1-15]`, `[lib/server/resolve-model.ts:120-140]`

---

## Thinking / Reasoning Configuration

Models that support internal reasoning or thinking processes use the `ThinkingCapability` interface (`[lib/types/provider.ts]`). OpenMAIC normalizes these settings via `[lib/ai/thinking-config.ts]()` and maps them in `[lib/ai/llm.ts]()` using `buildThinkingProviderOptions`.

- **Control Types**: Supported control modes include `effort`, `toggle`, `toggle-budget`, `budget-only`, and `level`.
- **Global Override**: Setting `LLM_THINKING_DISABLED=true` globally disables all reasoning token allocations across model calls.

Sources: `[lib/ai/model-metadata.ts:1-95]`, `[lib/ai/thinking-config.ts:1-50]`, `[lib/ai/llm.ts:139-188]`, `[lib/types/provider.ts:45-55]`

---

# Page: PDF Provider Settings

# PDF Provider Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/audio/voxcpm-registration.ts](lib/audio/voxcpm-registration.ts)
- [lib/document/extractors/local-media.ts](lib/document/extractors/local-media.ts)
- [lib/pdf/mineru-cloud.ts](lib/pdf/mineru-cloud.ts)
- [lib/pdf/pdf-providers.ts](lib/pdf/pdf-providers.ts)
- [lib/server/audio-provider-fetch.ts](lib/server/audio-provider-fetch.ts)
- [lib/server/fetch-with-redirect-validation.ts](lib/server/fetch-with-redirect-validation.ts)
- [lib/server/material-extraction/extract.ts](lib/server/material-extraction/extract.ts)
- [lib/server/material-extraction/owner-extraction.ts](lib/server/material-extraction/owner-extraction.ts)
- [lib/server/provider-fetch.ts](lib/server/provider-fetch.ts)
- [tests/agent-runtime/material-extraction.test.ts](tests/agent-runtime/material-extraction.test.ts)
- [tests/api/parse-pdf-self-hosted-mineru.test.ts](tests/api/parse-pdf-self-hosted-mineru.test.ts)
- [tests/audio/voxcpm-registered-voice.test.ts](tests/audio/voxcpm-registered-voice.test.ts)
- [tests/audio/voxcpm-registration.test.ts](tests/audio/voxcpm-registration.test.ts)
- [tests/document/local-media-extractor.test.ts](tests/document/local-media-extractor.test.ts)
- [tests/document/mineru-cloud-operator-policy.test.ts](tests/document/mineru-cloud-operator-policy.test.ts)
- [tests/document/mineru-cloud-transport.test.ts](tests/document/mineru-cloud-transport.test.ts)
- [tests/document/mineru-cloud.test.ts](tests/document/mineru-cloud.test.ts)
- [tests/document/pdf-providers.test.ts](tests/document/pdf-providers.test.ts)
- [tests/persistence/_owner-extraction-scenarios.ts](tests/persistence/_owner-extraction-scenarios.ts)
- [tests/persistence/owner-material-extraction.pg.test.ts](tests/persistence/owner-material-extraction.pg.test.ts)
- [tests/server/audio-provider-fetch.test.ts](tests/server/audio-provider-fetch.test.ts)
- [tests/server/fetch-with-redirect-validation.test.ts](tests/server/fetch-with-redirect-validation.test.ts)

</details>



This document details the PDF and document provider configuration system in OpenMAIC. Document providers handle the extraction of text, images, tables, formulas, and layout metadata from uploaded PDF files (`[lib/pdf/constants.ts:1-46]()`). The system supports four distinct provider tiers: local lightweight parsing via `unpdf`, self-hosted heavy parsing via `mineru`, cloud-managed parsing via `mineru-cloud`, and enterprise cloud extraction via `alidocmind` (`[lib/pdf/constants.ts:14-46]()`).

---

## Provider Architecture & Registry

OpenMAIC organizes document parsers through a centralized configuration registry located in `lib/pdf/constants.ts` (`[lib/pdf/constants.ts:12-46]()`). Each provider specifies its capabilities, authentication requirements, and icon asset paths (`[lib/pdf/constants.ts:14-46]()`).

The registry uses the type alias `PDFProviderId` with implementations keyed by provider id (`unpdf`, `mineru`, `mineru-cloud`, `alidocmind`). Each entry is a `PDFProviderConfig` object that enumerates features and authentication requirements (`[lib/pdf/types.ts:8-20]()`, `[lib/pdf/constants.ts:14-46]()`).

### Supported Providers and Feature Matrix

| Feature                 | `unpdf`              | `mineru` (Self-hosted) | `mineru-cloud`       | `alidocmind`               |
|-------------------------|----------------------|------------------------|----------------------|----------------------------|
| **Deployment Mode**      | Local Node.js        | Remote Private API     | Cloud SaaS           | Alibaba Cloud SaaS         |
| **Authentication**      | None                 | Optional Bearer       | API Key (`requiresApiKey: true`) | AccessKey ID/Secret         |
| **Text Extraction**     | Yes (`[lib/pdf/constants.ts:20]()`) | Yes (`[lib/pdf/constants.ts:28]()`) | Yes (`[lib/pdf/constants.ts:36]()`) | Yes (`[lib/pdf/constants.ts:44]()`) |
| **Image Extraction**    | Yes                  | Yes                    | Yes                  | Yes                        |
| **Table Parsing**       | No                   | Yes                    | Yes                  | Yes                        |
| **Formula Recognition** | No                   | Yes                    | Yes                  | Yes                        |
| **Layout Analysis**     | No                   | Yes                    | Yes                  | Yes                        |
| **OCR Support**         | No                   | No                     | No                   | Yes                        |

### Description of Providers

- **unpdf**: A lightweight, local Node.js PDF parser that performs synchronous or asynchronous text and image extraction without requiring an API key (`[lib/pdf/pdf-providers.ts:140-150]()`).
- **mineru**: The self-hosted MinerU service running a FastAPI pipeline backend that supports advanced parsing including tables, formulas, layout analysis, and requires configuration with a base URL (no API key required by default) (`[lib/pdf/pdf-providers.ts:153-181]()`).
- **mineru-cloud**: The MinerU cloud SaaS endpoint accessed via API key authentication. Implements an asynchronous upload-and-poll batch model returning ZIP files with markdown and assets (`[lib/pdf/mineru-cloud.ts:1-195]()`).
- **alidocmind**: Alibaba Cloud's DocMind service which requires AccessKey ID and Secret for signed authentication and offers the most advanced parsing including OCR capabilities (`[lib/pdf/constants.ts:39-46]()`).

**Diagram: PDF Provider Code Registry**

```mermaid
graph TB
    subgraph Code_Entity_Space
        Constants["PDF_PROVIDERS (lib/pdf/constants.ts)"]
        Unpdf["unpdf (PDFProviderConfig)"]
        Mineru["mineru (PDFProviderConfig)"]
        MineruCloud["mineru-cloud (PDFProviderConfig)"]
        AliDocMind["alidocmind (PDFProviderConfig)"]
        
        Constants --> Unpdf
        Constants --> Mineru
        Constants --> MineruCloud
        Constants --> AliDocMind
    end

    subgraph Natural_Language_Space
        N1["Local JS Parser (No API Key)"]
        N2["Self-Hosted FastAPI Pipeline"]
        N3["MinerU v4 SaaS Endpoint"]
        N4["Alibaba Cloud DocMind SDK"]
        
        Unpdf -.-> N1
        Mineru -.-> N2
        MineruCloud -.-> N3
        AliDocMind -.-> N4
    end
```

Sources: `[lib/pdf/constants.ts:14-46]`, `[lib/pdf/pdf-providers.ts:1-150]`, `[lib/pdf/types.ts:5-40]()`

---

## Implementation Overview & Data Flow

The PDF provider implementations follow three main architectural patterns based on provider type (`[lib/pdf/pdf-providers.ts:7-138]()`):

- **Pattern 1: Local Node.js Parsing**  
  Used by `unpdf` built on Node.js libraries like `unpdf` and `sharp`. Input is a PDF buffer, output is an immediate extraction of text and images as base64 data URLs. This path executes synchronously or with minimal async steps (`[lib/pdf/pdf-providers.ts:140-150]()`).

- **Pattern 2: Remote API (MinerU Self-Hosted and Cloud)**  
  Input PDFs are uploaded to a backend REST endpoint. MinerU backend queues jobs asynchronously and clients poll for completion. The final extraction result is downloaded as a ZIP archive containing markdown text (`full.md`), images, and a content list JSON describing layout. The ZIP is parsed and normalized into a unified `ParsedPdfContent` format (`[lib/pdf/mineru-cloud.ts:1-195]()`, `[lib/pdf/mineru-parser.ts:1-105]()`).  
  MinerU self-hosted error messages are parsed to detect common missing dependency issues and provide diagnostics (`[lib/pdf/pdf-providers.ts:168-190]()`).  

- **Pattern 3: Enterprise SDK (AliDocMind)**  
  Wraps calls to Alibaba’s Cloud DocMind SDK with secure signed credentials, performing direct extraction that supports OCR (`[lib/pdf/pdf-providers.ts:148-181]()`).  

### Central Dispatch and Unification

The public API for parsing resides in `lib/pdf/pdf-providers.ts` where the `parsePDF()` function acts as a factory and dispatcher selecting the appropriate implementation for `PDFProviderId`. The returned parsed object conforms to `ParsedPdfContent` which contains:

- `text`: extracted document text in markdown or plain text
- `images`: array of base64-encoded image data URLs
- `metadata`: document page count, parser identifier, image mapping, and other metadata (`[lib/pdf/pdf-providers.ts:140-181]()`, `[lib/pdf/mineru-parser.ts:13-105]()`).

Sources: `[lib/pdf/pdf-providers.ts:1-150]`, `[lib/pdf/mineru-cloud.ts:1-195]`, `[lib/pdf/mineru-parser.ts:1-105]()`

---

## Configuration & Resolution Hierarchy

The PDF provider settings interface is implemented in the client React component `PDFSettings` (`[components/settings/pdf-settings.tsx:31-167]()`), which manages user configuration such as API keys, base URLs, and access key credentials.

Configuration data is stored locally in the Zustand store slice `useSettingsStore` under `pdfProvidersConfig`, but can also be centrally managed or overridden by server-side environment variables for managed providers (`[components/settings/pdf-settings.tsx:41-54]()`, `[lib/server/provider-config.ts]()`).

### Client UI Features

- Shows provider-specific input fields depending on whether the provider requires API keys or base URLs.
- Offers toggles for showing/hiding private keys.
- Displays supported feature labels (text, images, tables, formulas, layout-analysis, metadata) based on provider capabilities (`getFeatureLabel()`).
- Allows in-place testing of connectivity through a "Test Connection" button triggering an API call (`handleTestConnection()`).
- Indicates server-configured managed providers with a notice and disables client overrides (`[components/settings/pdf-settings.tsx:35-167]()`).

### Server-Side Resolution at Parsing

When parsing is requested via the API route (e.g., `POST /api/parse-pdf`), the server reconciles client-supplied input with environment or centrally managed credentials:

1. If the provider is managed by the server, stored server credentials take precedence.
2. Otherwise, the client-supplied credentials/base URLs are validated against SSRF protections.
3. The resolved credentials are then used to invoke the correct PDF provider parser (`[app/api/parse-pdf/route.ts:15-86]()`).

**Diagram: PDF Configuration and Parsing Flow**

```mermaid
sequenceDiagram
    participant UI as "PDFSettings (components/settings/pdf-settings.tsx)"
    participant Store as "useSettingsStore (lib/store/settings.ts)"
    participant ApiRoute as "POST /api/parse-pdf (app/api/parse-pdf/route.ts)"
    participant Guard as "validateUrlForSSRF (lib/server/ssrf-guard.ts)"
    participant Provider as "PDF Provider Parser (lib/pdf/pdf-providers.ts)"

    UI->>Store: "setPDFProviderConfig(providerId, config)"
    UI->>ApiRoute: "POST parsing request (pdf, providerId, apiKey, baseUrl)"
    ApiRoute->>ApiRoute: "Check isServerConfiguredProvider()"
    
    alt Client-supplied BaseUrl
        ApiRoute->>Guard: "validateUrlForSSRF(clientBaseUrl)"
        Guard-->>ApiRoute: "SSRF validation success"
    end
    
    ApiRoute->>Provider: "parsePDF(buffer, resolved config)"
    Provider-->>ApiRoute: "ParsedPdfContent"
    ApiRoute-->>UI: "Parsing result response"
```

Sources: `[components/settings/pdf-settings.tsx:31-167]`, `[app/api/parse-pdf/route.ts:15-86]`, `[lib/server/ssrf-guard.ts]()`

---

## Connectivity Testing & Verification Endpoint

The PDF provider settings UI enables users to test their connectivity and authentication parameters using a dedicated backend route named `POST /api/verify-pdf-provider` (`[app/api/verify-pdf-provider/route.ts:15-185]()`). This prevents users from proceeding with misconfigured credentials that would cause failures during document parsing.

### Verification Implementation Details

- The client component triggers the test by sending relevant credentials (API keys, base URLs, access keys) to the verify endpoint (`[components/settings/pdf-settings.tsx:73-104]()`).  
- The verify route checks if the provider is server-managed; if so, the test executes with server credentials.
- For remote providers, the endpoint first runs SSRF URL validation.
- Then, it sends a lightweight authenticated probe (often an HTTP HEAD or a small API request) to the provider endpoint.
- Handles any network or authentication failures gracefully and reports back descriptive messages for UI display.

### Provider-Specific Verification Logic

| Provider          | Verification Method                                           |
|-------------------|--------------------------------------------------------------|
| `unalpdf`         | Local synchronous, no remote test required                   |
| `mineru-cloud`    | Authenticated HTTP request to batch endpoint with API key    |
| `mineru` (self)   | HEAD request to configured base URL with redirect guards     |
| `alidocmind`      | SDK call to check Aliyun credentials                          |

**Diagram: PDF Provider Verification Lifecycle**

```mermaid
sequenceDiagram
    participant UI as "PDFSettings (components/settings/pdf-settings.tsx)"
    participant VerifyApi as "POST /api/verify-pdf-provider (app/api/verify-pdf-provider/route.ts)"
    participant Guard as "validateUrlForSSRF (lib/server/ssrf-guard.ts)"
    participant Remote as "PDF Provider Endpoint"

    UI->>VerifyApi: "POST { providerId, apiKey, baseUrl, accessKeys }"
    VerifyApi->>VerifyApi: "Check isServerConfiguredProvider()"
    
    alt Unmanaged Remote Endpoint
        VerifyApi->>Guard: "validateUrlForSSRF(baseUrl)"
        Guard-->>VerifyApi: "Safe URL"
    end

    VerifyApi->>Remote: "Send auth test request (HEAD/GET with credentials)"
    Remote-->>VerifyApi: "Status: 200 OK or Error"

    alt Success
        VerifyApi-->>UI: "Success response"
    else Failure
        VerifyApi-->>UI: "Error response with message"
    end
```

The UI reflects connection status with icons and messages, disabling testing if required credentials are not set or the test is running (`[components/settings/pdf-settings.tsx:73-104]()`).

Sources: `[components/settings/pdf-settings.tsx:73-104]`, `[app/api/verify-pdf-provider/route.ts:15-178]()`

---

## Error Handling & Self-Hosted Diagnostics

Self-hosted MinerU installations can fail if essential Python backend extras (`mineru[pipeline]` or `mineru[core]`) are not installed on the server container. Such failures expose raw Python tracebacks or device string errors in the MinerU API response.

OpenMAIC implements intelligent error parsing in `describeSelfHostedMinerUError()` and `selfHostedMinerUFailure()` inside `lib/pdf/pdf-providers.ts` to detect these signatures and replace them with actionable, user-friendly error messages (`[lib/pdf/pdf-providers.ts:168-190]()`, `[tests/document/pdf-providers.test.ts:22-56]()`). Furthermore, structural gateway refusals such as page limit exceeded responses (`pdf_too_many_pages`) are transformed into structured `MaterialSourceRefusedError` instances preserving concrete metrics without leaking raw API body content (`[tests/document/pdf-providers.test.ts:58-82]()`).

This detection logic feeds back to the front-end test connection status, improving troubleshooting and avoiding user confusion when configuring in-house MinerU instances (`[components/settings/pdf-settings.tsx:95-98]()`).

Sources: `[lib/pdf/pdf-providers.ts:168-190]`, `[tests/document/pdf-providers.test.ts:22-124]()`

---

## Appendix: Feature Label Mapping Function

Within the React PDF settings UI, the features supported by each provider are displayed using the helper function `getFeatureLabel()`. This maps internal feature keys to localized UI labels:

```typescript
function getFeatureLabel(feature: string, t: (key: string) => string): string {
  const labels: Record<string, string> = {
    text: t('settings.featureText'),
    images: t('settings.featureImages'),
    tables: t('settings.featureTables'),
    formulas: t('settings.featureFormulas'),
    'layout-analysis': t('settings.featureLayoutAnalysis'),
    metadata: t('settings.featureMetadata'),
  };
  return labels[feature] || feature;
}
```

This function is defined in `components/settings/pdf-settings.tsx` near line 19.

Sources: `[components/settings/pdf-settings.tsx:19-29]()`

---

## Appendix: Overview Diagram of Natural Language to Code Entity Mapping for PDF Settings UI

```mermaid
graph TB
    subgraph Natural_Language_Space
        NUI["PDF Provider Settings UI"]
        NTest["Test Connection Button"]
        NKey["API Key / BaseURL Input"]
        NFeatures["Supported Features Display"]
    end

    subgraph Code_Entity_Space
        PDFSettings["PDFSettings Component\n(components/settings/pdf-settings.tsx)"]
        PdfProviders["PDF_PROVIDERS Registry\n(lib/pdf/constants.ts)"]
        Store["useSettingsStore\n(lib/store/settings.ts)"]
        VerifyApi["POST /api/verify-pdf-provider\n(app/api/verify-pdf-provider/route.ts)"]
    end

    NUI --> PDFSettings
    NKey --> PDFSettings
    NFeatures --> PDFSettings
    NTest --> PDFSettings
    PDFSettings --> Store
    PDFSettings --> VerifyApi
    PDFSettings --> PdfProviders
```

Sources: `[components/settings/pdf-settings.tsx:1-167]`, `[lib/pdf/constants.ts:14-46]`, `[app/api/verify-pdf-provider/route.ts:15-178]()`

---

# Page: Media Provider Configuration

# Media Provider Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [components/settings/image-settings.tsx](components/settings/image-settings.tsx)
- [components/settings/index.tsx](components/settings/index.tsx)
- [components/settings/model-edit-dialog.tsx](components/settings/model-edit-dialog.tsx)
- [components/settings/utils.ts](components/settings/utils.ts)
- [components/settings/video-settings.tsx](components/settings/video-settings.tsx)
- [components/settings/web-search-settings.tsx](components/settings/web-search-settings.tsx)
- [lib/server/provider-config.ts](lib/server/provider-config.ts)
- [lib/store/settings.ts](lib/store/settings.ts)
- [tests/server/provider-config.test.ts](tests/server/provider-config.test.ts)

</details>



This page details the configuration, architecture, and runtime resolution of media generation providers in OpenMAIC, covering image generation, video generation, text-to-speech (TTS), and automatic speech recognition (ASR) services. It spans server-side operator configuration (via YAML and environment variables) and client-side workspace or account settings management.

Sources: [.env.example:1-42](), [lib/server/provider-config.ts:38-65]()

---

## 1. Media Configuration Architecture & Data Flow

OpenMAIC utilizes a hybrid configuration scheme where operator-managed credentials and base URLs are defined server-side in `server-providers.yml` or environment variables [lib/server/provider-config.ts:15-17](), while workspace slots and user settings govern selection via the UI components (`ImageSettings`, `VideoSettings`, etc.) [components/settings/image-settings.tsx:25-146](), [components/settings/video-settings.tsx:9-19](). 

The diagram below bridges natural language request concepts to concrete code entities in the server configuration and media routers:

Diagram: Media Provider Configuration Data Flow and Code Mapping
```mermaid
graph TB
    subgraph Natural_Language_Space["Natural Language Space"]
        ConfigAdmin["Operator Credentials & Force-Disable"]
        UserUI["Settings Dialog UI Selection"]
    end

    subgraph Code_Entity_Space["Code Entity Space"]
        EnvLoader["lib/server/provider-config.ts"]
        YamlParser["js-yaml ServerConfig"]
        Resolver["resolveApiKey() & resolveBaseUrl()"]
        ImgPanel["components/settings/image-settings.tsx"]
        VidPanel["components/settings/video-settings.tsx"]
        ImgRouter["lib/media/image-providers.ts"]
        VidRouter["lib/media/video-providers.ts"]
    end

    ConfigAdmin -->|"Environment Variables"| EnvLoader
    ConfigAdmin -->|"server-providers.yml"| YamlParser
    EnvLoader --> Resolver
    YamlParser --> Resolver
    
    UserUI --> ImgPanel
    UserUI --> VidPanel
    
    ImgPanel -->|"Workspace Model Ref"| ImgRouter
    VidPanel -->|"Workspace Model Ref"| VidRouter
    
    Resolver -->|"Safe Upstream Key"| ImgRouter
    Resolver -->|"Safe Upstream Key"| VidRouter

    classDef default stroke-width:2px;
```

Sources: [.env.example:14-18](), [lib/server/provider-config.ts:15-22](), [components/settings/image-settings.tsx:25-146](), [components/settings/video-settings.tsx:9-19]()

---

## 2. Image Provider Setup & ComfyUI Integration

Image generation providers are coordinated via `lib/media/image-providers.ts` and managed in the settings interface through `ImageSettings` (`[components/settings/image-settings.tsx:25-146]()`). 

### Supported Image Providers & Environment Mappings
- **Seedream (`seedream`)**: Volcengine Ark endpoint (`https://ark.cn-beijing.volces.com`), configured via `IMAGE_SEEDREAM_API_KEY` and `IMAGE_SEEDREAM_MODELS` [,.env.example:130-132](), [lib/server/provider-config.ts:132]().
- **Qwen Image (`qwen-image`)**: DashScope endpoint, configured via `IMAGE_QWEN_IMAGE_*` [lib/server/provider-config.ts:133]().
- **Nano Banana (`nano-banana`)**: Google Generative Language integration (`IMAGE_NANO_BANANA_*`) [lib/server/provider-config.ts:134]().
- **ComfyUI (`comfyui-image`)**: A local or self-hosted image generation pipeline that does not require an API key but requires a base URL pointing to a running ComfyUI instance (`http://localhost:8188`) [components/settings/image-settings.tsx:29-30]().

### ComfyUI Workflow Discovery
The `ImageSettings` component queries `/api/comfyui-workflows` to dynamically populate available JSON workflows stored in the `public/` directory (e.g., `comfyui-*.json`) [components/settings/image-settings.tsx:38-51, 93-98](). Selecting a workflow binds it as the workspace's active image generation model via `modelChange()` and `modelRef()` [components/settings/image-settings.tsx:60-63]().

Sources: [.env.example:130-140](), [lib/server/provider-config.ts:130-140](), [components/settings/image-settings.tsx:25-146]()

---

## 3. Video Provider Setup & Task Polling

Video generation is handled via asynchronous task submission adapters in `lib/media/video-providers.ts` and managed in the UI via `VideoSettings` (`[components/settings/video-settings.tsx:9-19]()`).

### Supported Video Providers
- **Seedance (`seedance`)**: Volcengine Ark video generation backend (`VIDEO_SEEDANCE_*`) [lib/server/provider-config.ts:143]().
- **Kling (`kling`)**: KlingAI asynchronous video generation task runner (`VIDEO_KLING_*`) [lib/server/provider-config.ts:144]().
- **MiniMax Video (`minimax-video`)**: MiniMax video generation tasks (`VIDEO_MINIMAX_*`) [lib/server/provider-config.ts:145]().
- **Grok Video (`grok-video`)**: xAI synchronous/asynchronous video endpoint (`VIDEO_GROK_*`) [lib/server/provider-config.ts:146]().
- **Veo (`veo`)**: Google generative video integration (`VIDEO_VEO`) [tests/server/provider-config.test.ts:54]().

Parameters such as aspect ratio, resolution, and duration are normalized using `normalizeVideoOptions()` to fit provider specifications prior to API submission.

Sources: [.env.example:142-149](), [lib/server/provider-config.ts:142-149](), [components/settings/video-settings.tsx:9-19]()

---

## 4. Audio (TTS & ASR) Configuration and Voice Resolution

Text-to-Speech (TTS) and Automatic Speech Recognition (ASR) are configured through dedicated environment prefixes (`TTS_*` and `ASR_*`) and managed in user preference stores (`lib/store/settings.ts`).

### TTS and ASR Registries
- **TTS Providers**: `openai-tts`, `azure-tts`, `glm-tts`, `qwen-tts`, `voxcpm-tts`, `doubao-tts`, `elevenlabs-tts`, `minimax-tts`, `xiaomi-tts`, `google-tts`, `lemonade-tts`, and `browser-native-tts` [lib/server/provider-config.ts:101-113]().
- **ASR Providers**: `openai-whisper`, `qwen-asr`, `azure-asr`, `funasr-asr`, `lemonade-asr`, and `xiaomi-asr` [lib/server/provider-config.ts:115-122]().

Voice selections and speech parameters are persisted in the `SettingsState` Zustand store (`[lib/store/settings.ts:90-135]()`). The helper functions `getValidASRLanguage()` and `resolveASRLanguage()` validate provider-supported language constraints or fall back to automatic detection [lib/store/settings.ts:50-88]().

Sources: [lib/store/settings.ts:18-135](), [lib/server/provider-config.ts:101-122]()

---

## 5. Server-Side Force-Disable Switches & Operator Controls

Operators can force-disable media and search providers fleet-wide to prevent client-side overrides or restrict unauthorized usage. This is enforced via capability-specific environment variables (`<CAP>_<PREFIX>_ENABLED=false`) parsed in `lib/server/provider-config.ts` (`[lib/server/provider-config.ts:175-206]()`).

The mapping between administrative controls and internal code logic is illustrated below:

Diagram: Operator Force-Disable and Resolution Pipeline
```mermaid
graph TB
    subgraph Natural_Language_Space["Natural Language Space"]
        AdminEnv["Operator sets <CAP>_<PREFIX>_ENABLED=false"]
        ClientToggle["User attempts to toggle media provider"]
    end

    subgraph Code_Entity_Space["Code Entity Space"]
        DisableMap["DISABLE_ENV_MAPS"]
        ServerConfig["ServerConfig.disabled Record"]
        CheckEnabled["Server Precedence Enforcement"]
        RuntimeAPI["/api/verify-* or generation routes"]
    end

    AdminEnv -->|"Parsed at boot"| DisableMap
    DisableMap --> ServerConfig
    ClientToggle --> RuntimeAPI
    ServerConfig --> CheckEnabled
    RuntimeAPI --> CheckEnabled
    CheckEnabled -->|"Block if disabled"| Reject["Return Disabled Error"]
    CheckEnabled -->|"Pass if allowed"| Proceed["Dispatch to Media Adapter"]

    classDef default stroke-width:2px;
```

### Capability Sections and Disablement
The `DISABLE_ENV_MAPS` structure tracks capabilities for `tts`, `asr`, `image`, `video`, and `webSearch` (`[lib/server/provider-config.ts:175-206]()`). Server configuration precedence guarantees that if an operator sets `enabled: false` in `server-providers.yml` or sets the corresponding `_ENABLED=false` environment flag, the provider is excluded for all requests regardless of user-level settings [lib/server/provider-config.ts:48-52]().

Sources: [lib/server/provider-config.ts:47-65](), [lib/server/provider-config.ts:175-206]()

---

# Page: User Profile & Preferences

# User Profile & Preferences

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.github/scripts/check-clawhub-version.mjs](.github/scripts/check-clawhub-version.mjs)
- [.github/scripts/publish-openmaic-skill.sh](.github/scripts/publish-openmaic-skill.sh)
- [.github/workflows/publish-openmaic-skill.yml](.github/workflows/publish-openmaic-skill.yml)
- [components/settings/index.tsx](components/settings/index.tsx)
- [lib/generation-run-client/course-card.ts](lib/generation-run-client/course-card.ts)
- [lib/server/provider-config.ts](lib/server/provider-config.ts)
- [lib/store/settings.ts](lib/store/settings.ts)
- [tests/ci/check-clawhub-version.test.ts](tests/ci/check-clawhub-version.test.ts)
- [tests/ci/publish-openmaic-skill.test.ts](tests/ci/publish-openmaic-skill.test.ts)
- [tests/generation-run-client/cards-and-steps.test.ts](tests/generation-run-client/cards-and-steps.test.ts)
- [tests/lint-llm-entry-guard.test.ts](tests/lint-llm-entry-guard.test.ts)
- [tests/server/provider-config.test.ts](tests/server/provider-config.test.ts)
- [tests/store/kv-persist.test.ts](tests/store/kv-persist.test.ts)
- [tests/workbench/workspace-generating-courses.test.ts](tests/workbench/workspace-generating-courses.test.ts)
- [tests/workbench/workspace-rail-session-rename.test.ts](tests/workbench/workspace-rail-session-rename.test.ts)

</details>



This page documents the user profile and preference management system in OpenMAIC. The system enables users to customize their learning experience through profile details (nickname, bio, avatar) and application preferences (language, theme, playback options). Settings are persisted through the `@openmaic/storage` framework, supporting a personalized, durable experience synchronizable between devices via the server-backed key-value store (`KVStore`) or `localStorage` fallback.

For related service configuration underlying user experience, see [LLM Provider Configuration (8.1)](8.1), [PDF Provider Settings (8.2)](8.2), and [Media Provider Configuration (8.3)](8.3).

---

## Purpose and Scope

The User Profile & Preferences system covers:

1. **User Profile & Agent Context** – Personal information including display name, descriptive bio for AI agents, and avatar images.
2. **Application & Layout Preferences** – UI state management covering sidebar collapse states, chat pane dimensions, and theme toggles.
3. **Media & Playback Preferences** – Settings influencing narration speed (`playbackSpeed`), voice overrides (`ttsVoice`, `ttsVoiceProviderId`), volume controls (`ttsVolume`, `ttsMuted`), and automatic speech recognition (`asrLanguage`).
4. **Server-Side Provider Config Seam** – Integration with server-managed provider entries and environment overrides via `lib/server/provider-config.ts`.

---

## State Management & KV Persistence

User preferences are centralized in the Zustand store `useSettingsStore` defined in `lib/store/settings.ts`. Persistence is handled by adapting Zustand's `persist` middleware to the `@openmaic/storage` KVStore interface using `createKVPersistStorage` [lib/store/kv-persist.ts:1-42]().

```mermaid
graph TB
  subgraph "Code Entity Space: State & Storage Seam"
    SS["useSettingsStore\n(lib/store/settings.ts)"]
    KVP["createKVPersistStorage\n(lib/store/kv-persist.ts)"]
    KVS["KVStore Contract\n(@openmaic/storage)"]
    BKV["BrowserKVStore / HttpKVStore"]
  end

  SS -->|"persist middleware"| KVP
  KVP -->|"async get/set"| KVS
  KVS -->|"backend adapter"| BKV

  style SS fill:#f9f9f9,stroke:#333,stroke-width:1px
  style KVP fill:#f9f9f9,stroke:#333,stroke-width:1px
  style KVS fill:#f9f9f9,stroke:#333,stroke-width:1px
  style BKV fill:#f9f9f9,stroke:#333,stroke-width:1px
```

*Diagram Title: State Persistence Data Flow Architecture*

Sources: [lib/store/settings.ts:1-33](), [lib/store/kv-persist.ts:1-42]()

---

## Application & Playback Preferences Model

The `SettingsState` interface tracks multiple preference domains [lib/store/settings.ts:90-149]():

| Preference Group | Fields | Description |
| ---------------- | ------ | ----------- |
| **Speech & Audio** | `ttsVoice`, `ttsVoiceProviderId`, `ttsSpeed`, `ttsMuted`, `ttsVolume` | Narration voice selections, speed tiers (`PLAYBACK_SPEEDS`), and audio levels. |
| **ASR Settings** | `asrLanguage` | Speech input language; validated via `getValidASRLanguage()` and `resolveASRLanguage()`. |
| **Agent Preferences** | `selectedAgentIds`, `agentMode`, `autoAgentCount`, `agentVoiceOverrides` | Custom participant rosters, voice overrides per agent, and selection modes. |
| **UI Layout** | `sidebarCollapsed`, `chatAreaCollapsed`, `chatAreaWidth`, `editRailCollapsed`, `editRailWidth` | Persistent panel dimensions and visibility flags. |
| **Model Import** | `legacyModelSettings` | Temporary holding field for one-time legacy model settings migration (`SETTINGS_PERSIST_VERSION = 5`) [lib/store/settings.ts:31-32](). |

Sources: [lib/store/settings.ts:41-149]()

---

## Server-Side Provider Configuration & Environment Mapping

While user preferences are managed client-side, underlying model providers and capability slots are governed by server-side configuration (`lib/server/provider-config.ts`), which loads settings from YAML (`server-providers.yml`) combined with environment variable fallbacks (`.env.example`) [lib/server/provider-config.ts:1-65]().

```mermaid
graph LR
  subgraph "Natural Language & Code Space: Provider Mapping"
    ENV[".env.example / Env Vars"]
    YAML["server-providers.yml"]
    MAP["LLM_ENV_MAP / TTS_ENV_MAP\n(lib/server/provider-config.ts)"]
    DIS["DISABLE_ENV_MAPS\n(CapabilitySection)"]
    SC["ServerConfig Object\n(providers, tts, asr, disabled)"]
  end

  ENV --> MAP
  YAML --> SC
  MAP --> SC
  DIS --> SC

  style ENV fill:#f9f9f9,stroke:#333,stroke-width:1px
  style YAML fill:#f9f9f9,stroke:#333,stroke-width:1px
  style MAP fill:#f9f9f9,stroke:#333,stroke-width:1px
  style DIS fill:#f9f9f9,stroke:#333,stroke-width:1px
  style SC fill:#f9f9f9,stroke:#333,stroke-width:1px
```

*Diagram Title: Server Provider Configuration Resolution Seam*

The server provider manager defines capability sections (`tts`, `asr`, `image`, `video`, `webSearch`) supporting administrative force-disable switches (`<CAP>_<PREFIX>_ENABLED=false`) [lib/server/provider-config.ts:175-206]().

Sources: [lib/server/provider-config.ts:38-206]()

---

## Settings Dialog & User Interface

The settings modal is implemented in `components/settings/index.tsx` as `SettingsDialog` [components/settings/index.tsx:52-313](). It provides a resizable navigation sidebar (`NAV`) mapping to specific configuration sections (`SettingsSection`) [components/settings/index.tsx:36-43]():

- `token-plan` – Token Plan overview and capabilities.
- `model-services` – Model providers, TTS, ASR, image, and video services (`SERVICE_TABS`) [components/settings/index.tsx:18-24]().
- `course-models` – Course-specific model bindings (`CourseModelMap`) [components/settings/index.tsx:17-39]().
- `skills` – Agent skills library management (`SkillSettings`) [components/settings/index.tsx:15-40]().
- `sandbox` – E2B sandbox environment settings (`SandboxSettings`) [components/settings/index.tsx:12-41]().
- `general` – System settings and general preferences (`GeneralSettings`) [components/settings/index.tsx:14-42]().

Sources: [components/settings/index.tsx:30-52]()

---

## Settings Store Migrations & KV Persistence

The `useSettingsStore` implements Zustand's migration ladder anchored at `SETTINGS_PERSIST_VERSION = 5` [lib/store/settings.ts:31-32](). 

- **Legacy Model Settings Isolation**: Earlier versions stored provider keys and model choices directly in the settings store. Version 5 migrates these settings into the server-backed workspace model configuration via `planModelSettingsImport()` and `saveModelSettingsProposal()` before purging them from client KV storage [lib/store/settings.ts:8-29]().
- **KV Store Resilience**: Tests in `tests/store/kv-persist.test.ts` verify that storage adapters (`createKVPersistStorage`) correctly handle backend failures, preventing user preferences from being silently overwritten by defaults during asynchronous sync network errors.

Sources: [lib/store/settings.ts:8-33](), [tests/store/kv-persist.test.ts:1-30]()

---

# Page: Feature Flags

# Feature Flags

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/chat/pi/route.ts](app/api/chat/pi/route.ts)
- [lib/agent/runtime/run-native-child.ts](lib/agent/runtime/run-native-child.ts)
- [lib/agent/runtime/tool-timeout.ts](lib/agent/runtime/tool-timeout.ts)
- [lib/chat/pi/director-loop.ts](lib/chat/pi/director-loop.ts)
- [lib/chat/pi/prompts.ts](lib/chat/pi/prompts.ts)
- [lib/chat/pi/tools/call-agent.ts](lib/chat/pi/tools/call-agent.ts)
- [lib/config/feature-flags.ts](lib/config/feature-flags.ts)
- [tests/config/feature-flags.test.ts](tests/config/feature-flags.test.ts)
- [tests/lib/agent/runtime/run-native-child.test.ts](tests/lib/agent/runtime/run-native-child.test.ts)
- [tests/lib/agent/runtime/tool-timeout.test.ts](tests/lib/agent/runtime/tool-timeout.test.ts)
- [tests/lib/chat/pi/director-lifecycle.test.ts](tests/lib/chat/pi/director-lifecycle.test.ts)
- [tests/lib/chat/pi/native-child-consumer.test.ts](tests/lib/chat/pi/native-child-consumer.test.ts)
- [tests/lib/chat/pi/native-child-route-wiring.test.ts](tests/lib/chat/pi/native-child-route-wiring.test.ts)
- [tests/lib/chat/pi/prompts.test.ts](tests/lib/chat/pi/prompts.test.ts)

</details>



The purpose of this page is to document all feature flags implemented in `lib/config/feature-flags.ts` [lib/config/feature-flags.ts:1-148](), explaining their configuration mechanisms, scope separation between client and server environments, individual system flags (including MAIC Editor, Pro Workbench, Playback and Editor Renderers, Courseware References, Pi Native Child Runtime/Spotlight, Video Export, PPTX Import, and the Vocational Task Engine), and how experimental features are safely enabled.

---

## 1. Configuration Mechanism & Scoping

Feature flags in OpenMAIC govern the activation of experimental UI capabilities, runtime execution harnesses, and server-side engine paths. The system divides configuration into two distinct execution domains:

1. **Public Flags (`NEXT_PUBLIC_*`)**: These environment variables are inlined by Next.js at build time, making them safe and accessible to React client components without runtime overhead or exposure risk [lib/config/feature-flags.ts:2-4]().
2. **Server-Only Flags**: These environment variables lack the `NEXT_PUBLIC_` prefix and are evaluated dynamically at process runtime inside the Node.js environment. They control sensitive backend features such as database-dependent capabilities or experimental runtime modes and are not exposed to the browser bundle [lib/config/feature-flags.ts:4-8]().

### Boolean Parsing Helpers

- `readBoolean(envValue: string | undefined): boolean` returns `true` if the string value is exactly `'true'` or `'1'`. Anything else (including unset) is `false` [lib/config/feature-flags.ts:10-12]().

### Flag Resolution to Code Entities

The following diagram illustrates how environment variables (natural language space) are mapped through boolean reading functions to exported feature flag predicates and subsequently link to the relevant code modules or UI components that consume them.

Title: "Environment to Code Entity Mapping for Feature Flags"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Env["EnvironmentVariables"]
    end

    subgraph "CodeEntitySpace"
        ReadBool["readBoolean()"]
        ProWorkbench["isProWorkbenchEnabled()"]
        MaicEditor["isMaicEditorEnabled()"]
        CoursewareRef["isCoursewareReferenceEnabled()"]
        PlaybackRend["isPlaybackRendererEnabled()"]
        EditorRend["isEditorRendererEnabled()"]
        VocationalEngine["isVocationalTaskEngineEnabled()"]
        AgentRuntime["isAgentRuntimeEnabled()"]
    end

    Env --> ReadBool
    ReadBool --> ProWorkbench
    ReadBool --> MaicEditor
    ReadBool --> CoursewareRef
    ReadBool --> PlaybackRend
    ReadBool --> EditorRend
    ReadBool --> VocationalEngine
    ReadBool --> AgentRuntime

    ProWorkbench -->|"NEXT_PUBLIC_PRO_WORKBENCH_ENABLED"| WorkbenchUI["Workbench Chrome (/workspace)"]
    MaicEditor -->|"NEXT_PUBLIC_MAIC_EDITOR_ENABLED"| HeaderUI["Header (Pro Mode Toggle)"]
    CoursewareRef -->|"NEXT_PUBLIC_COURSEWARE_REFERENCE_ENABLED"| PiApi["app/api/chat/pi/route.ts"]
    PlaybackRend -->|"NEXT_PUBLIC_MAIC_PLAYBACK_RENDERER_ENABLED"| PlaybackCanvas["Stage Playback Engine"]
    EditorRend -->|"NEXT_PUBLIC_MAIC_EDITOR_RENDERER_ENABLED"| EditorCanvas["EditableSlideCanvas"]
    VocationalEngine -->|"OPENMAIC_ENABLE_VOCATIONAL"| PipelineRunner["PipelineRunner"]
    AgentRuntime -->|"OPENMAIC_AGENT_RUNTIME_ENABLED"| BackgroundRunner["Durable Agent Background Runner"]
```

Sources: `lib/config/feature-flags.ts:1-149](), [app/api/chat/pi/route.ts:15-18`

---

## 2. Core Feature Flags Reference

This section catalogs the key feature flags exported by `lib/config/feature-flags.ts()`, their environment variable names, scope (public or server), and the primary subsystem or UI component they gate.

### MAIC Editor & Pro Workbench

- **`NEXT_PUBLIC_PRO_WORKBENCH_ENABLED`**  
  Predicate: `isProWorkbenchEnabled()`  
  Scope: Public (client and server)  
  Purpose: Enables the full Pro Workbench UI at `/workspace`. This gate activates professional multi-agent chat-based course-building tools and is inlined at build time [lib/config/feature-flags.ts:52-54]().  
  Location: [lib/config/feature-flags.ts:52-54]()

- **`NEXT_PUBLIC_MAIC_EDITOR_ENABLED`**  
  Predicate: `isMaicEditorEnabled()`  
  Scope: Public (client and server)  
  Purpose: Controls visibility of the "Pro Mode" editor toggle in the application header. Defaults OFF. Automatically enabled if Pro Workbench is on, since the workbench includes this editor [lib/config/feature-flags.ts:67-69]().  
  Location: [lib/config/feature-flags.ts:67-69]()

### Agent Runtime & Server Persistence Gates

- **`OPENMAIC_AGENT_RUNTIME_ENABLED`**  
  Predicate: `isAgentRuntimeEnabled()`  
  Scope: Server-only  
  Purpose: Enables durable background agent execution processes in the Node runtime, gating worker loop features that handle agent jobs asynchronously [lib/config/feature-flags.ts:18-20]().  
  Location: [lib/config/feature-flags.ts:18-20]()

- **`DATABASE_URL` Environment Variable**  
  Used by `isAgentRuntimeConfigured()` and `isServerPersistenceConfigured()` — these predicates ensure a proper database URL is set to enable runtime features relying on persistent storage [lib/config/feature-flags.ts:23-45](). Agent runtime requires a non-empty `DATABASE_URL` to run [lib/config/feature-flags.ts:23-25]().  
  Location: [lib/config/feature-flags.ts:23-45]()

- **`isAgentRuntimeConfigured()`**  
  Returns true if both the agent runtime flag and a valid non-empty `DATABASE_URL` are set, indicating the system is ready to run background agent jobs [lib/config/feature-flags.ts:23-25]().  
  Location: [lib/config/feature-flags.ts:23-25]()

- **`isServerPersistenceConfigured()`**  
  Returns true if a non-empty `DATABASE_URL` is set, indicating the app can use owner-scoped persistence independently of the agent runtime [lib/config/feature-flags.ts:43-45]().  
  Location: [lib/config/feature-flags.ts:43-45]()

### Pi Chat & Courseware Subsystems

- **`NEXT_PUBLIC_COURSEWARE_REFERENCE_ENABLED`**  
  Predicate: `isCoursewareReferenceEnabled()`  
  Scope: Public  
  Purpose: Toggles unified courseware-reference playback support for PPT and interactive scenes. Defaults OFF and independently disableable while chat remains available [lib/config/feature-flags.ts:92-94]().  
  Location: [lib/config/feature-flags.ts:92-94]()

- **`OPENMAIC_ENABLE_PI_NATIVE_CHILD_RUNTIME`**  
  Predicate: `isPiNativeChildRuntimeEnabled()`  
  Scope: Server-only  
  Purpose: Server-only selector to switch the Pi child execution harness from legacy JSON-action arrays to a native tool calling implementation. Defaults to keeping the legacy JSON-action Child runtime [lib/config/feature-flags.ts:100-102]().  
  Location: [lib/config/feature-flags.ts:100-102]()

- **`OPENMAIC_ENABLE_PI_NATIVE_CHILD_SPOTLIGHT`**  
  Predicate: `isPiNativeChildSpotlightEnabled()`  
  Scope: Server-only  
  Purpose: Server-only capability gate for Native Child Spotlight actions. This flag does not select the Child runtime and has no effect while the legacy harness is used [lib/config/feature-flags.ts:108-110]().  
  Location: [lib/config/feature-flags.ts:108-110]()

### Playback & Editor Renderers

- **`NEXT_PUBLIC_MAIC_PLAYBACK_RENDERER_ENABLED`**  
  Predicate: `isPlaybackRendererEnabled()`  
  Scope: Public  
  Purpose: Enables an experimental canvas-based playback renderer for classroom presentations. Defaults OFF to favor the legacy in-app renderer unless explicitly enabled [lib/config/feature-flags.ts:75-77]().  
  Location: [lib/config/feature-flags.ts:75-77]()

- **`NEXT_PUBLIC_MAIC_EDITOR_RENDERER_ENABLED`**  
  Predicate: `isEditorRendererEnabled()`  
  Scope: Public  
  Purpose: Enables the experimental Pro-mode slide editor renderer. Defaults OFF to preserve legacy canvas editor usage [lib/config/feature-flags.ts:84-86]().  
  Location: [lib/config/feature-flags.ts:84-86]()

### Video Export & PPTX Import

- **`NEXT_PUBLIC_ENABLE_VIDEO_EXPORT`**  
  Predicate: `isVideoExportEnabled()`  
  Scope: Public  
  Purpose: Controls visibility of the video export affordance (Hyperframes composition ZIP) in the export menu. Defaults OFF [lib/config/feature-flags.ts:141-143]().  
  Location: [lib/config/feature-flags.ts:141-143]()

- **`NEXT_PUBLIC_ENABLE_PPTX_IMPORT`**  
  Predicate: `isPptxImportEnabled()`  
  Scope: Public  
  Purpose: Enables the experimental PowerPoint import functionality into classrooms. Defaults OFF [lib/config/feature-flags.ts:146-148]().  
  Location: [lib/config/feature-flags.ts:146-148]()

### Vocational Task Engine

- **`OPENMAIC_ENABLE_VOCATIONAL`**  
  Predicate: `isVocationalTaskEngineEnabled()`  
  Scope: Server-authoritative  
  Purpose: Gate for the vocational task-engine generation path. Defaults OFF, causing requests that include `taskEngineMode` to silently fall back to ordinary standard/interactive generation paths if disabled [lib/config/feature-flags.ts:117-119]().  
  Location: [lib/config/feature-flags.ts:117-119]()

- **`resolveVocationalActive(requirements?: { taskEngineMode?: boolean } | null): boolean`**  
  Helper combining client request parameters with server gating to determine active vocational generation mode [lib/config/feature-flags.ts:121-125]().  
  Location: [lib/config/feature-flags.ts:121-125]()

- **`NEXT_PUBLIC_SHOW_VOCATIONAL_TEST_UI`**  
  Predicate: `shouldShowVocationalTestUi()`  
  Scope: Public (client-only)  
  Purpose: Optional client-only affordance for exposing the experimental vocational test toggle. Does not act as a security or routing gate [lib/config/feature-flags.ts:131-133]().  
  Location: [lib/config/feature-flags.ts:131-133]()

Sources: `lib/config/feature-flags.ts:1-149]()`

---

## 3. Data Flow & Request Gating

This sequence diagram illustrates the control flow for a user interaction leading to a chat API request and the flag-based gating at multiple stages, bridging from UI flag checks to server route execution and runtime handlers.

Title: "Feature Flag Evaluation Sequence in API and Runtime"
```mermaid
sequenceDiagram
    participant User as UserClient
    participant UI as ComponentUI
    participant Flags as lib/config/feature-flags.ts
    participant Route as app/api/chat/pi/route.ts
    participant Loop as runPiDirectorLoop()

    User->>UI: Trigger Classroom Interaction
    UI->>Flags: isCoursewareReferenceEnabled()
    Flags-->>UI: flag status
    UI->>Route: POST /api/chat/pi (chat request with elementReference)
    Route->>Flags: isCoursewareReferenceEnabled()
    Flags-->>Route: false (rejects if disabled)
    Route->>Loop: runPiDirectorLoop() with agentConfigs and model
    Loop->>Flags: isPiNativeChildRuntimeEnabled()
    Flags-->>Loop: native vs legacy child mode
    Loop-->>Route: SSE event stream with agent turn outputs
    Route-->>UI: Stream rendered agent chat events
```

Sources: `lib/config/feature-flags.ts:1-149](), [app/api/chat/pi/route.ts:48-92](), [lib/chat/pi/director-loop.ts:30-51`

---

## Summary of Feature Flags

| Function Name                     | Environment Variable                     | Scope     | Primary Target / Subsystem                    |
| :--------------------------------| :--------------------------------------| :---------| :------------------------------------------- |
| `isAgentRuntimeEnabled`           | `OPENMAIC_AGENT_RUNTIME_ENABLED`        | Server    | Durable background agent execution           |
| `isAgentRuntimeConfigured`        | `OPENMAIC_AGENT_RUNTIME_ENABLED` + DATABASE_URL | Server    | Node runner pre-flight check                  |
| `isServerPersistenceConfigured`   | `DATABASE_URL`                          | Server    | Owner-scoped persistence & document store    |
| `isProWorkbenchEnabled`            | `NEXT_PUBLIC_PRO_WORKBENCH_ENABLED`    | Public    | Pro Workbench build affordance                |
| `isMaicEditorEnabled`             | `NEXT_PUBLIC_MAIC_EDITOR_ENABLED`      | Public    | Header Pro Mode editor toggle                  |
| `isPlaybackRendererEnabled`        | `NEXT_PUBLIC_MAIC_PLAYBACK_RENDERER_ENABLED` | Public | Experimental playback canvas renderer          |
| `isEditorRendererEnabled`          | `NEXT_PUBLIC_MAIC_EDITOR_RENDERER_ENABLED` | Public  | Experimental Pro-mode slide editor renderer    |
| `isCoursewareReferenceEnabled`    | `NEXT_PUBLIC_COURSEWARE_REFERENCE_ENABLED` | Public | PPT & Interactive scene courseware references |
| `isPiNativeChildRuntimeEnabled`   | `OPENMAIC_ENABLE_PI_NATIVE_CHILD_RUNTIME` | Server  | Pi Child execution harness (native vs legacy) |
| `isPiNativeChildSpotlightEnabled` | `OPENMAIC_ENABLE_PI_NATIVE_CHILD_SPOTLIGHT` | Server | Native Child Spotlight capability gate          |
| `isVocationalTaskEngineEnabled`   | `OPENMAIC_ENABLE_VOCATIONAL`             | Server    | Vocational task-engine generation path         |
| `resolveVocationalActive`          | `OPENMAIC_ENABLE_VOCATIONAL` + request  | Server    | Vocational fallback arbitration                 |
| `shouldShowVocationalTestUi`      | `NEXT_PUBLIC_SHOW_VOCATIONAL_TEST_UI`    | Public    | Client vocational test UI toggle                 |
| `isVideoExportEnabled`             | `NEXT_PUBLIC_ENABLE_VIDEO_EXPORT`        | Public    | Classroom video export menu affordance           |
| `isPptxImportEnabled`              | `NEXT_PUBLIC_ENABLE_PPTX_IMPORT`          | Public    | PPTX import entry point                           |

Sources: `lib/config/feature-flags.ts:1-149]()`

---

## Enabling Experimental Features

Experimental features are gated behind their respective flags for safer rollout and user opt-in:

- To enable a feature, set the corresponding environment variable to `'true'` or `'1'` in your `.env.local` or deployment environment [lib/config/feature-flags.ts:10-12]().
- For public flags (`NEXT_PUBLIC_*`), restart the Next.js build to inline the flag into client bundles [lib/config/feature-flags.ts:2-4]().
- For server-only flags (e.g., `OPENMAIC_AGENT_RUNTIME_ENABLED`), the runtime dynamically reads them at process start [lib/config/feature-flags.ts:15-20]().
- To disable experimental features, unset or set the flags to any other value (including `'false'` or `'0'`) [lib/config/feature-flags.ts:6-12]().

Example `.env.local` snippet enabling Pro Workbench and editor renderer:

```bash
NEXT_PUBLIC_PRO_WORKBENCH_ENABLED=true
NEXT_PUBLIC_MAIC_EDITOR_RENDERER_ENABLED=1
```

Example Docker Compose snippet propagating feature flags:

```yaml
environment:
  - NEXT_PUBLIC_PRO_WORKBENCH_ENABLED=true
  - NEXT_PUBLIC_MAIC_EDITOR_ENABLED=true
  - NEXT_PUBLIC_MAIC_PLAYBACK_RENDERER_ENABLED=false
  - OPENMAIC_AGENT_RUNTIME_ENABLED=true
  - DATABASE_URL=postgres://user:password@postgres/openmaic
```

Sources: `lib/config/feature-flags.ts:1-149]()`

---

# Additional Notes

- Because environment variables prefixed with `NEXT_PUBLIC_` are statically extracted and injected during build, changing these requires rebuilding the Next.js app to take effect client-side [lib/config/feature-flags.ts:2-4]().
- Server-only flags can be toggled on or off between process restarts [lib/config/feature-flags.ts:4-8]().
- Flags are often combined; e.g., `isMaicEditorEnabled()` returns `true` if either its own flag is true or `isProWorkbenchEnabled()` is true [lib/config/feature-flags.ts:67-69]().
- The agent runtime and persistence flags gate critical infrastructure that depends on a database connection; these must be configured carefully [lib/config/feature-flags.ts:18-45]().

Sources: `lib/config/feature-flags.ts:1-149](), [tests/config/feature-flags.test.ts:1-229`

---

# Page: openmaic.yml Slots & Token Plans

# openmaic.yml Slots & Token Plans

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/config/preset-ids.ts](lib/config/preset-ids.ts)
- [lib/config/token-plan-presets.ts](lib/config/token-plan-presets.ts)
- [lib/web-fetch/providers/deepseek.ts](lib/web-fetch/providers/deepseek.ts)
- [packages/docs/content/docs/configuration.ar.mdx](packages/docs/content/docs/configuration.ar.mdx)
- [packages/docs/content/docs/configuration.ja.mdx](packages/docs/content/docs/configuration.ja.mdx)
- [packages/docs/content/docs/configuration.mdx](packages/docs/content/docs/configuration.mdx)
- [packages/docs/content/docs/configuration.ru.mdx](packages/docs/content/docs/configuration.ru.mdx)
- [packages/docs/content/docs/configuration.zh-cn.mdx](packages/docs/content/docs/configuration.zh-cn.mdx)
- [packages/docs/content/docs/configuration.zh-tw.mdx](packages/docs/content/docs/configuration.zh-tw.mdx)
- [tests/config/provider-presets.test.ts](tests/config/provider-presets.test.ts)
- [tests/model-settings/token-plan.test.ts](tests/model-settings/token-plan.test.ts)
- [tests/server/model-config/workspace-web-endpoints.test.ts](tests/server/model-config/workspace-web-endpoints.test.ts)
- [tests/web-fetch/deepseek.test.ts](tests/web-fetch/deepseek.test.ts)

</details>



## Purpose and Scope

This document provides technical specifications for OpenMAIC's model capability slot model, preset ID architecture, Token Plan multi-modal configuration presets, workspace model-config storage layers, and operator-enforced lock/reset semantics. It covers how server-level configurations (`openmaic.yml`) interact with database-backed workspace settings and multi-modal gateway providers.

Sources: [`packages/docs/content/docs/configuration.mdx:1-14`](()), [`lib/config/token-plan-presets.ts:1-12`](()), [`lib/config/preset-ids.ts:1-6`](())

---

## 1. The Capability Slot Model & Resolution Hierarchy

OpenMAIC organizes AI capabilities into a hierarchical tree of **slots**. Each slot represents an operational endpoint or task category (such as `llm`, `agent`, `course.outline`, `image`, `video`, `tts`, `asr`, `webSearch`, and `sandbox`). 

Slots inherit assignments from their parent capability nodes if no explicit model assignment is provided. Setting a slot to `null` explicitly terminates inheritance and disables the capability for that subtree.

```mermaid
graph TD
    Root["Root Capability"] --> Chat["Capability: chat"]
    Chat --> LLM["Slot: llm"]
    LLM --> Outline["Slot: course.outline"]
    LLM --> Agent["Slot: agent"]
    LLM --> Slide["Slot: course.content.slide"]
    Root --> TTS["Capability: tts"]
    TTS --> TTSSlot["Slot: tts"]
    Root --> Image["Capability: image"]
    Image --> ImageSlot["Slot: image"]

    subsch["Resolution Engine: resolveSlot()"]
    LLM -.-> res["lib/server/model-config/resolve-slot.ts"]
    Outline -.-> res
    Agent -.-> res
```
*Figure 1: Hierarchical Slot Tree to Code Entity Space (`resolveSlot` in `lib/server/model-config/resolve-slot.ts`)*

Sources: [`packages/docs/content/docs/configuration.mdx:20-27`](()), [`lib/config/model-slots.ts:1-15`](())

---

## 2. Preset IDs and Extensibility Mapping

To resolve model capabilities across disjoint provider registries without client-side code bloat, OpenMAIC uses a client-safe preset ID translation layer defined in `lib/config/preset-ids.ts`. When capability IDs collide across registries (e.g., a chat provider and a web search provider sharing an identifier like `minimax`), `PRESET_ID_OVERRIDES` maps them to unique preset slugs (`minimax-search`).

```mermaid
graph TD
    InputID["Registry ID / Plan ID"] --> CheckOverride{"Is in PRESET_ID_OVERRIDES?"}
    CheckOverride -- Yes --> OverrideID["Return Mapped Preset ID (e.g. minimax-search)"]
    CheckOverride -- No --> CheckPlan{"Is Token Plan ID?"}
    CheckPlan -- Yes --> PlanOverride["Return TOKEN_PLAN_ID_OVERRIDES (e.g. kimi-coding-plan)"]
    CheckPlan -- No --> Direct["Return Original ID"]

    subfn["Core Functions in lib/config/preset-ids.ts"]
    CheckOverride -.-> fn1["presetIdFor()"]
    CheckPlan -.-> fn2["tokenPlanPresetId()"]
    CheckOverride -.-> retired["RETIRED_PRESETS check"]
```
*Figure 2: Preset Identifier Resolution Flow (`presetIdFor` and `tokenPlanPresetId` in `lib/config/preset-ids.ts`)*

Sources: [`lib/config/preset-ids.ts:1-59`](()), [`tests/config/provider-presets.test.ts:30-65`](())

---

## 3. Token Plan Presets & Multi-Modal Gateways

Token plans allow a single API key to provision multiple distinct modalities simultaneously (chat, image, video, TTS, web search, and web fetch). These are defined declaratively in `lib/config/token-plan-presets.ts` via `TOKEN_PLAN_PRESETS`.

Each plan declares per-modality targets (`TokenPlanModalityTarget`), mapping vendor gateways to specific internal provider IDs and base URLs:
- **TokenDance**: Gateway routing OpenAI-compatible chat/image via `/gateway/v1` and vendor-protocol routes for Ark and MiniMax.
- **MiniMax**: Direct multi-modal token plan covering chat, image, video, TTS, and web search.
- **Volcengine Ark Agent Plan**: Routes model requests through `/api/plan/v3` with built-in thinking metadata.
- **Kimi Coding Plan & DeepSeek**: Unified API keys providing chat, web search, and web fetch capabilities.

Sources: [`lib/config/token-plan-presets.ts:55-168`](()), [`tests/config/provider-presets.test.ts:104-141`](())

---

## 4. Workspace Model-Config Storage & Resolution Seams

OpenMAIC maintains a dual-layer configuration model:
1. **Deployment Layer (`openmaic.yml`)**: Server-operator configuration loaded once at startup. Contains environment variable bindings (`${VAR}`), global provider credentials, and mandatory slot defaults.
2. **Workspace Layer (PostgreSQL Database)**: User-level modifications and custom provider keys managed via `modelSettingsView` and `applyModelSettingsChange` (`lib/server/model-config/settings.ts`).

When evaluating model assignments for a workspace, the engine inspects token plan recommendations (`tokenPlanRecommendation` in `lib/model-settings/token-plan.ts`) to auto-populate unassigned slots without overriding operator-locked nodes.

Sources: [`packages/docs/content/docs/configuration.mdx:6-13`](()), [`tests/model-settings/token-plan.test.ts:40-90`](())

---

## 5. Lock and Reset Semantics

Operators can enforce immutable institutional defaults by specifying a `lock` array within `openmaic.yml`. 

- **Subtree Locking**: If a parent slot or capability root (e.g., `llm` or a specific child like `course.content.slide`) is included in `lock`, any sub-slots inherit the lock enforcement.
- **Resolution Precedence**: Within a locked subtree, workspace database modifications are ignored; the server relies exclusively on the assignments declared in `openmaic.yml`. Outside locked subtrees, workspace settings take precedence, falling back to server-level defaults only if unassigned.
- **Invalid Configuration Handling**: Boot-time validation in `lib/server/model-config/openmaic.yml` checks all slot references, missing environment variables, and unsupported capability bindings, halting server startup and outputting descriptive diagnostics if configuration errors are detected.

Sources: [`packages/docs/content/docs/configuration.mdx:32-38`](()), [`tests/model-settings/token-plan.test.ts:92-126`](())

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/i18n/locales/ar-SA.json](lib/i18n/locales/ar-SA.json)
- [lib/i18n/locales/de-DE.json](lib/i18n/locales/de-DE.json)
- [lib/i18n/locales/en-US.json](lib/i18n/locales/en-US.json)
- [lib/i18n/locales/es-MX.json](lib/i18n/locales/es-MX.json)
- [lib/i18n/locales/fr-FR.json](lib/i18n/locales/fr-FR.json)
- [lib/i18n/locales/ja-JP.json](lib/i18n/locales/ja-JP.json)
- [lib/i18n/locales/ko-KR.json](lib/i18n/locales/ko-KR.json)
- [lib/i18n/locales/pt-BR.json](lib/i18n/locales/pt-BR.json)
- [lib/i18n/locales/ru-RU.json](lib/i18n/locales/ru-RU.json)
- [lib/i18n/locales/vi-VN.json](lib/i18n/locales/vi-VN.json)
- [lib/i18n/locales/zh-CN.json](lib/i18n/locales/zh-CN.json)
- [lib/i18n/locales/zh-TW.json](lib/i18n/locales/zh-TW.json)

</details>



OpenMAIC's internationalization (i18n) system provides multilingual support, enabling the platform to cater to a diverse global audience. This system encompasses user interface translation and the localization of AI-generated classroom content, ensuring both the UI and generated educational materials adapt seamlessly to the selected language.

The i18n framework is organized around a registry of supported locales configured in `lib/i18n/locales.ts` [lib/i18n/locales.ts:1-29](), with each language mapped to detailed JSON translation files located under `lib/i18n/locales/` [lib/i18n/locales/en-US.json:1-150](). These locale files categorize strings by UI functional areas, making it straightforward to manage translations and maintain consistency throughout the platform.

Users can configure their preferred language conveniently, influencing both the UI textual elements and the language of generated classroom content. For guidance on configuring language preferences and user settings, please see [User Profile & Preferences](#8.4).

Sources: [lib/i18n/locales.ts:1-29](), [lib/i18n/locales/en-US.json:1-150]()

---

## Supported Languages

OpenMAIC supports twelve distinct languages/locales, each identified in the system's `supportedLocales` registry [lib/i18n/locales.ts:16-29](). Each entry corresponds to a JSON translation file under `lib/i18n/locales/` [lib/i18n/locales/ru-RU.json:1-12](), implementing structured translations per language.

| Language                 | Code   | Translation File Path              |
|--------------------------|--------|------------------------------------|
| Chinese (Simplified)     | `zh-CN` | `lib/i18n/locales/zh-CN.json`      |
| Chinese (Traditional)    | `zh-TW` | `lib/i18n/locales/zh-TW.json`      |
| English                  | `en-US` | `lib/i18n/locales/en-US.json`      |
| Japanese                 | `ja-JP` | `lib/i18n/locales/ja-JP.json`      |
| Russian                  | `ru-RU` | `lib/i18n/locales/ru-RU.json`      |
| Arabic                   | `ar-SA` | `lib/i18n/locales/ar-SA.json`      |
| Portuguese (Brazil)      | `pt-BR` | `lib/i18n/locales/pt-BR.json`      |
| Korean                   | `ko-KR` | `lib/i18n/locales/ko-KR.json`      |
| Spanish (Mexico)         | `es-MX` | `lib/i18n/locales/es-MX.json`      |
| French                   | `fr-FR` | `lib/i18n/locales/fr-FR.json`      |
| Vietnamese               | `vi-VN` | `lib/i18n/locales/vi-VN.json`      |
| German                   | `de-DE` | `lib/i18n/locales/de-DE.json`      |

The selected language impacts both frontend UI texts and AI-generated content generation prompts. For a detailed list of these languages and instructions on runtime switching, see the child page [Supported Languages](#9.1).

Sources: [lib/i18n/locales.ts:16-29](), [lib/i18n/locales/en-US.json:1-150](), [lib/i18n/locales/ru-RU.json:1-12]()

---

## UI Translation System

The UI Translation system uses a category-based approach. Each locale maps to JSON files containing hierarchical keys representing UI categories or features such as `common`, `home`, `toolbar`, and `export` [lib/i18n/locales/en-US.json:1-90](). 

### Translation Architecture: Natural Language to Code Entities

This diagram illustrates how natural language JSON locale files map to code entities in `lib/i18n/locales.ts` and internal translation categories.

```mermaid
graph TB
    subgraph "Natural Language Space"
        zhCN["lib/i18n/locales/zh-CN.json"]
        enUS["lib/i18n/locales/en-US.json"]
        jaJP["lib/i18n/locales/ja-JP.json"]
        ruRU["lib/i18n/locales/ru-RU.json"]
        arSA["lib/i18n/locales/ar-SA.json"]
        ptBR["lib/i18n/locales/pt-BR.json"]
        koKR["lib/i18n/locales/ko-KR.json"]
        esMX["lib/i18n/locales/es-MX.json"]
        frFR["lib/i18n/locales/fr-FR.json"]
        deDE["lib/i18n/locales/de-DE.json"]
        viVN["lib/i18n/locales/vi-VN.json"]
        zhTW["lib/i18n/locales/zh-TW.json"]
    end

    subgraph "Code Entity Space"
        SupportedLocales["lib/i18n/locales.ts:supportedLocales"]
        
        subgraph "Categories"
            common["common"]
            home["home"]
            toolbar["toolbar"]
            export["export"]
        end
    end

    zhCN -.-> SupportedLocales
    enUS -.-> SupportedLocales
    jaJP -.-> SupportedLocales
    ruRU -.-> SupportedLocales
    arSA -.-> SupportedLocales
    ptBR -.-> SupportedLocales
    koKR -.-> SupportedLocales
    esMX -.-> SupportedLocales
    frFR -.-> SupportedLocales
    deDE -.-> SupportedLocales
    viVN -.-> SupportedLocales
    zhTW -.-> SupportedLocales

    SupportedLocales --- common
    SupportedLocales --- home
    SupportedLocales --- toolbar
    SupportedLocales --- export
```

Sources: [lib/i18n/locales.ts:1-29](), [lib/i18n/locales/en-US.json:1-90]()

### UI Component to Translation Key Mapping

This mapping diagram bridges UI functional surfaces to their respective translation namespaces and underlying JSON structures.

```mermaid
graph LR
    subgraph "Natural Language Space (UI Surfaces)"
        ToolbarComp["Toolbar Component"]
        ExportComp["Export Modal"]
        HomeComp["Home Page"]
    end

    subgraph "Code Entity Space (Translation Namespaces)"
        toolbarJson["lib/i18n/locales/en-US.json:toolbar"]
        exportJson["lib/i18n/locales/en-US.json:export"]
        homeJson["lib/i18n/locales/en-US.json:home"]
    end

    ToolbarComp --- toolbarJson
    ExportComp --- exportJson
    HomeComp --- homeJson
```

Sources: [lib/i18n/locales/en-US.json:33-110]()

For detailed instructions on translation key management, adding new locales, and continuous integration parity checks, see [UI Translation System](#9.2).

---

## Usage and Interpolation

OpenMAIC supports dynamic string interpolation using `{{key}}` placeholders [lib/i18n/locales/en-US.json:22](). This mechanism inserts runtime values such as counts, user names, or progress percentages into localized strings.

For further technical specifications on managing keys and localization workflows, consult [UI Translation System](#9.2).

Sources: [lib/i18n/locales/en-US.json:20-30]()

---

# Child Pages Overview

- **[Supported Languages](#9.1)** — List of the 12 available locales, locale resolution rules, and runtime switching mechanisms.
- **[UI Translation System](#9.2)** — In-depth guide to namespace structures, interpolation syntax, key-parity CI checks, and adding new strings.

Sources: [lib/i18n/locales.ts:1-29]()

---

# Page: Supported Languages

# Supported Languages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/globals.css](app/globals.css)
- [app/layout.tsx](app/layout.tsx)
- [components/slide-renderer/components/element/ProsemirrorEditor.tsx](components/slide-renderer/components/element/ProsemirrorEditor.tsx)
- [lib/hooks/use-i18n.tsx](lib/hooks/use-i18n.tsx)
- [lib/i18n/config.ts](lib/i18n/config.ts)
- [lib/i18n/load-resource.ts](lib/i18n/load-resource.ts)
- [lib/i18n/locales.ts](lib/i18n/locales.ts)
- [lib/i18n/resolve-locale.ts](lib/i18n/resolve-locale.ts)
- [lib/prosemirror/index.ts](lib/prosemirror/index.ts)
- [lib/video-export-app/cover-config.ts](lib/video-export-app/cover-config.ts)
- [lib/video-export-app/package-zip.ts](lib/video-export-app/package-zip.ts)
- [tests/eval/shared/run-dir.test.ts](tests/eval/shared/run-dir.test.ts)
- [tests/i18n/i18n-provider-locale.test.ts](tests/i18n/i18n-provider-locale.test.ts)
- [tests/i18n/resolve-locale.test.ts](tests/i18n/resolve-locale.test.ts)
- [tests/prosemirror/legacy-inline-math.test.ts](tests/prosemirror/legacy-inline-math.test.ts)
- [tests/video-export/cover-config.test.ts](tests/video-export/cover-config.test.ts)

</details>



This page details the multi-language support system in OpenMAIC, listing the twelve available locales, locale resolution mechanics across server and client boundaries, and the technical implementation of runtime translation loading and switching.

For information about namespace structures and key-parity checks, see [9.2 UI Translation System]().

---

## Available Locales Registry

OpenMAIC supports **twelve locales** spanning diverse regional scripts, centrally defined by the `supportedLocales` array in `lib/i18n/locales.ts` [lib/i18n/locales.ts:16-29](). Each entry specifies its BCP 47 language code, native label, and compact toggle abbreviation.

| Language               | Code    | Native Label          | Short Label |
|------------------------|---------|-----------------------|-------------|
| Simplified Chinese     | `zh-CN` | 简体中文              | CN          |
| Traditional Chinese    | `zh-TW` | 繁體中文              | TW          |
| English               | `en-US` | English              | EN          |
| Japanese              | `ja-JP` | 日本語                | JA          |
| Russian               | `ru-RU` | Русский              | RU          |
| Arabic                | `ar-SA` | العربية              | AR          |
| Brazilian Portuguese  | `pt-BR` | Português (Brasil)    | BR          |
| Korean                | `ko-KR` | 한국어                | KO          |
| Spanish (Mexico)      | `es-MX` | Español (México)     | ES          |
| French                | `fr-FR` | Français             | FR          |
| Vietnamese            | `vi-VN` | Tiếng Việt           | VI          |
| German                | `de-DE` | Deutsch              | DE          |

Sources: [lib/i18n/locales.ts:16-29]()

---

## Locale Resolution & Data Flow

When a request enters OpenMAIC, the server determines the active locale before rendering the HTML shell. The `RootLayout` component inspects incoming HTTP cookies and `accept-language` headers via `resolveRequestLocale()` [app/layout.tsx:66-70]().

### Natural Language Space to Code Entity Space: Resolution Flow

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserBrowser["Browser Accept-Language / User Preference"]
        LanguageDropdown["UI Language Selector"]
    end

    subgraph "Code Entity Space"
        CookiesAndHeaders["cookies() & headers()<br/>(app/layout.tsx)"]
        LocaleResolver["resolveRequestLocale()<br/>(lib/i18n/resolve-locale.ts)"]
        LocaleRegistry["supportedLocales Array<br/>(lib/i18n/locales.ts)"]
        ResourceLoader["loadLocaleResource()<br/>(lib/i18n/load-resource.ts)"]
        Provider["I18nProvider<br/>(lib/hooks/use-i18n.tsx)"]
        I18nInstance["i18n Instance<br/>(lib/i18n/config.ts)"]
    end

    UserBrowser -->|HTTP Request| CookiesAndHeaders
    CookiesAndHeaders -->|Cookie & Header Values| LocaleResolver
    LocaleResolver -->|Match against| LocaleRegistry
    LocaleResolver -->|Resolved Locale| ResourceLoader
    ResourceLoader -->|JSON Translation Bundle| Provider
    LanguageDropdown -->|setLocale()| Provider
    Provider -->|ensureBundle() & changeLanguage()| I18nInstance
```

This diagram illustrates how raw natural language selections and headers flow through server and client code entities to initialize translation bundles.

Sources: [app/layout.tsx:64-72](), [lib/i18n/locales.ts:16-29](), [lib/hooks/use-i18n.tsx:55-112]()

---

## Runtime Switching & Client State

Client-side language switching is managed by `I18nProvider` in `lib/hooks/use-i18n.tsx` [lib/hooks/use-i18n.tsx:69-138](). 

When `setLocale(newLocale)` is invoked:
1. `persistLocale()` updates both document cookies (`LOCALE_COOKIE`) and `localStorage` [lib/hooks/use-i18n.tsx:27-38]().
2. `ensureBundle()` checks whether i18next has loaded the target resource bundle; if not, it asynchronously fetches it using `loadLocaleResource()` [lib/hooks/use-i18n.tsx:55-67]().
3. `i18n.changeLanguage(newLocale)` updates the active language, updates `document.documentElement.lang`, and triggers React component re-renders via `useTranslation()` [lib/hooks/use-i18n.tsx:87-110]().

### Sequence: Client Locale Mutation

```mermaid
sequenceDiagram
    participant UI as "UI Language Selector"
    participant Hook as "useI18n() (lib/hooks/use-i18n.tsx)"
    participant Storage as "Browser Cookie & localStorage"
    participant Backend as "loadLocaleResource()"
    participant I18nEngine as "i18next (lib/i18n/config.ts)"

    UI->>Hook: setLocale(newLocale)
    Hook->>Storage: persistLocale(newLocale)
    Hook->>Backend: ensureBundle(newLocale)
    Backend-->>Hook: Translation JSON Bundle
    Hook->>I18nEngine: i18n.changeLanguage(newLocale)
    I18nEngine-->>Hook: Language active
    Hook->>UI: document.documentElement.lang updated & state re-renders
```

Sources: [lib/hooks/use-i18n.tsx:27-112](), [lib/i18n/config.ts:1-20]()

---

## Translation Resource Architecture

Translation files are maintained as modular JSON dictionaries located in `lib/i18n/locales/`. For server-side tasks such as video export rendering, static bundles are also mapped directly in `lib/video-export-app/cover-config.ts` [lib/video-export-app/cover-config.ts:47-60]().

### Natural Language Space to Code Entity Space: Namespace Mapping

```mermaid
graph TB
    subgraph "Natural Language Space"
        UITexts["UI Labels & Prompts"]
        AIContent["AI-Generated Courses & Quizzes"]
        ExportMetadata["Video Export & Subtitles"]
    end

    subgraph "Code Entity Space"
        LocaleFiles["lib/i18n/locales/<code>.json"]
        VideoConfig["LOCALE_RESOURCES Map<br/>(lib/video-export-app/cover-config.ts)"]
        I18nConfig["i18next Backend<br/>(lib/i18n/config.ts)"]
        TranslationHook["useTranslation()<br/>(react-i18next)"]
    end

    UITexts -->|Referenced by Key| TranslationHook
    AIContent -->|Structured Prompts| LocaleFiles
    ExportMetadata -->|Static Access| VideoConfig
    LocaleFiles -->|Loaded by| I18nConfig
    I18nConfig -->|Provides strings| TranslationHook
```

Sources: [lib/i18n/config.ts:1-20](), [lib/video-export-app/cover-config.ts:47-60]()

---

## Adding a New Language

To add a new language to the OpenMAIC platform:
1. Create a new JSON translation file by copying an existing locale template into `lib/i18n/locales/<new-code>.json`.
2. Register the new locale entry in `supportedLocales` within `lib/i18n/locales.ts` [lib/i18n/locales.ts:16-29]().
3. Import the JSON resource in export utilities such as `lib/video-export-app/cover-config.ts` if required for static rendering [lib/video-export-app/cover-config.ts:1-13]().
4. Verify key parity and namespace coverage using test suites.

Sources: [lib/i18n/locales.ts:1-29](), [lib/video-export-app/cover-config.ts:1-13]()

---

# Page: UI Translation System

# UI Translation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/i18n/locales/ar-SA.json](lib/i18n/locales/ar-SA.json)
- [lib/i18n/locales/de-DE.json](lib/i18n/locales/de-DE.json)
- [lib/i18n/locales/en-US.json](lib/i18n/locales/en-US.json)
- [lib/i18n/locales/es-MX.json](lib/i18n/locales/es-MX.json)
- [lib/i18n/locales/fr-FR.json](lib/i18n/locales/fr-FR.json)
- [lib/i18n/locales/ja-JP.json](lib/i18n/locales/ja-JP.json)
- [lib/i18n/locales/ko-KR.json](lib/i18n/locales/ko-KR.json)
- [lib/i18n/locales/pt-BR.json](lib/i18n/locales/pt-BR.json)
- [lib/i18n/locales/ru-RU.json](lib/i18n/locales/ru-RU.json)
- [lib/i18n/locales/vi-VN.json](lib/i18n/locales/vi-VN.json)
- [lib/i18n/locales/zh-CN.json](lib/i18n/locales/zh-CN.json)
- [lib/i18n/locales/zh-TW.json](lib/i18n/locales/zh-TW.json)
- [lib/i18n/workbench-locales/ar-SA.json](lib/i18n/workbench-locales/ar-SA.json)
- [lib/i18n/workbench-locales/de-DE.json](lib/i18n/workbench-locales/de-DE.json)
- [lib/i18n/workbench-locales/es-MX.json](lib/i18n/workbench-locales/es-MX.json)
- [lib/i18n/workbench-locales/fr-FR.json](lib/i18n/workbench-locales/fr-FR.json)
- [lib/i18n/workbench-locales/ja-JP.json](lib/i18n/workbench-locales/ja-JP.json)
- [lib/i18n/workbench-locales/ko-KR.json](lib/i18n/workbench-locales/ko-KR.json)
- [lib/i18n/workbench-locales/pt-BR.json](lib/i18n/workbench-locales/pt-BR.json)
- [lib/i18n/workbench-locales/ru-RU.json](lib/i18n/workbench-locales/ru-RU.json)
- [lib/i18n/workbench-locales/vi-VN.json](lib/i18n/workbench-locales/vi-VN.json)
- [lib/i18n/workbench-locales/zh-TW.json](lib/i18n/workbench-locales/zh-TW.json)
- [lib/i18n/workbench.ts](lib/i18n/workbench.ts)

</details>



## Purpose and Scope

The UI Translation System provides comprehensive internationalization (i18n) support for OpenMAIC's user interface, enabling multi-language user experiences that cover the full breadth of the application. It supports various languages such as English (`en-US`), Chinese Simplified (`zh-CN`), Chinese Traditional (`zh-TW`), Japanese (`ja-JP`), Russian (`ru-RU`), Arabic (`ar-SA`), Brazilian Portuguese (`pt-BR`), Korean (`ko-KR`), Spanish (`es-MX`), French (`fr-FR`), Vietnamese (`vi-VN`), and German (`de-DE`). This system integrates into all user-facing elements, from the initial classroom generation UI through the interactive stage, chat interface, and advanced Agent Workbench (Pro mode).

Localization is managed through JSON-based language files categorized into core UI areas like generation, stage, chat, workbench, and common strings. Translation key consistency is verified via automated CI checks ensuring key parity and proper interpolation syntax across locales. The system allows for runtime locale switching without page reloads and uses React hooks (`useI18n`) for string resolution and interpolation.

Sources: 
`[lib/i18n/locales/en-US.json:1-15]()`, `[lib/hooks/use-i18n.tsx]()`, `[lib/i18n/workbench.ts]()`

---

## System Architecture

OpenMAIC's i18n system is structured around modular locale JSON files loaded and indexed centrally. It exposes a React `useI18n` hook for accessing translations with interpolation support. The system supports different UI domains, each with their own namespace, enabling organized string scoping.

### Key Components and Data Flow

```mermaid
graph TB
    subgraph "Natural Language Space (JSON Locale Files)"
        enUS["en-US.json"]
        zhCN["zh-CN.json"]
        zhTW["zh-TW.json"]
        jaJP["ja-JP.json"]
        ruRU["ru-RU.json"]
        arSA["ar-SA.json"]
        ptBR["pt-BR.json"]
        koKR["ko-KR.json"]
        frFR["fr-FR.json"]
        esMX["es-MX.json"]
        viVN["vi-VN.json"]
        deDE["de-DE.json"]
    end

    subgraph "Code Entity Space (lib/i18n & React Hooks)"
        Registry["i18nIndex (lib/i18n/index.ts)"]
        Hook["useI18n() (lib/hooks/use-i18n.tsx)"]
        WorkbenchStrings["workbenchStrings (lib/i18n/workbench.ts)"]
    end

    subgraph "UI Components"
        Whiteboard["Whiteboard (components/whiteboard/index.tsx)"]
        Workbench["Agent Workbench (components/workbench/index.tsx)"]
        Chat["Chat Interface (components/chat/index.tsx)"]
    end

    enUS & zhCN & zhTW & jaJP & ruRU & arSA & ptBR & koKR & frFR & esMX & viVN & deDE --> Registry
    Registry --> Hook
    WorkbenchStrings --> Workbench
    Hook -- "t(key)" --> Whiteboard
    Hook -- "t(key)" --> Chat
    Hook -- "t(key)" --> Workbench
```

- **Locale JSON Files** hold translations in categorized namespaces (such as `common`, `home`, `toolbar`, `chat`, `export`) located in `[lib/i18n/locales/en-US.json:1-133]()`.
- **`i18nIndex`** composes the supported locales and exports them centrally via `[lib/i18n/index.ts]()`.
- **`useI18n` Hook** allows React components to fetch localized strings with automatic fallback and variable interpolation (`[lib/hooks/use-i18n.tsx]()`).
- **`workbenchStrings`** caters to specialized Agent Workbench Pro Mode UI labels (`[lib/i18n/workbench.ts]()`).
- **UI Components** consume the translation function to render localized UI text dynamically.

Sources: 
`[lib/i18n/index.ts]()`, `[lib/hooks/use-i18n.tsx]()`, `[lib/i18n/workbench.ts]()`, `[lib/i18n/locales/en-US.json:1-15]()`

---

## Implementation Details

### `useI18n` Hook

Located in `[lib/hooks/use-i18n.tsx]()`, the `useI18n` hook is the core API for UI components to obtain translated strings.

- **Returns**:  
  - A translation function `t(key: string, variables?: object) => string`  
  - Current `locale` code (`string`)
  
- **Features**:
  - **Hierarchical key lookup** with fallback to default locale strings (`en-US.json`).
  - **Interpolation Support** for variables wrapped in `{{ }}` in JSON strings, e.g., `"greetingWithName": "Hi, {{name}}"` (`[lib/i18n/locales/en-US.json:31-31]()`).
  - **Dynamic switching**: enabling the app to switch locales at runtime while preserving UI state.
  
- **Developer Notes**:  
  - When calling `t()`, pass dynamic variables as an object matching the placeholders in the translation string.  
  - Component developers should use keys organized by UI category (e.g., `common`, `chat`, `export`) to keep translations consistent.

### Example Interpolation

Locale string snippet (`[lib/i18n/locales/en-US.json:31-31]()`):  
```json
"home": {
  "greetingWithName": "Hi, {{name}}"
}
```
Usage in React:  
```tsx
const { t } = useI18n();
const greet = t('home.greetingWithName', { name: 'Alice' }); // "Hi, Alice"
```

### Component Integration

Various UI components correspond to specific translation namespaces:

```mermaid
graph LR
    subgraph "Locale Translation Files"
        EN["en-US.json"]
        WB_TS["workbench.ts"]
    end

    subgraph "UI Components"
        WB_Comp["Whiteboard (components/whiteboard/index.tsx)"]
        Work_Comp["Agent Workbench (components/workbench/workspace-shell.tsx)"]
        Chat_Comp["Chat Interface (components/chat/index.tsx)"]
    end

    EN -- "t('common.*')" --> WB_Comp
    EN -- "t('chat.*')" --> Chat_Comp
    WB_TS -- "Workbench labels" --> Work_Comp
```

- The **Whiteboard** and general UI components use broader common and toolbar keys (`[lib/i18n/locales/en-US.json:1-76]()`).
- The **Chat interface** uses chat-specific keys for dialogues and error messages.
- The **Agent Workbench** utilizes specialized workbench strings for its advanced controls (`[lib/i18n/workbench.ts]()`).

Sources: 
`[lib/hooks/use-i18n.tsx]()`, `[lib/i18n/locales/en-US.json:1-220]`, `[lib/i18n/workbench.ts]()`

---

## Translation Categories and Design Intent

OpenMAIC defines translations across multiple semantic categories to logically separate UI domains:

| Category    | Description                                          | Example Keys                      |
|-------------|------------------------------------------------------|---------------------------------|
| common      | General UI strings (buttons, statuses)              | `confirm`, `cancel`, `loading`  |
| home        | Landing page and greeting                             | `slogan`, `greetingWithName`    |
| toolbar     | Generation & provider controls                        | `pdfUpload`, `webSearchOn`      |
| export      | Export dialogs and statuses                           | `video`, `pptx`, `exporting`    |
| chat        | Multi-agent chat interface, rounds, errors           | `lecture`, `stopDiscussion`     |
| actions     | Action verb labels like spotlight, laser, whiteboard | `spotlight`, `wb_draw_text`     |
| import      | Import pipeline messages                              | `parsing`, `error.invalidZip`   |
| workbench   | Pro-mode Agent Workbench labels (in `[lib/i18n/workbench.ts]()`) | `skillLoader.title`, `composer.prompt` |

Each category groups translations relevant to its UI context, aiding maintainability and clear usage patterns.

Sources: 
`[lib/i18n/locales/en-US.json:1-220]`, `[lib/i18n/workbench.ts]()`

---

## Key-Parity & Maintenance

To maintain translation quality and completeness across multiple languages, OpenMAIC employs strict key-parity validation:

- **Automated CI Checks** compare all locale JSON files against the canonical source (`en-US.json` or `zh-CN.json`).
- **Missing keys or extra keys** in any locale cause CI failures.
- **Interpolation Variable Consistency** is verified to ensure variable placeholders (e.g., `{{count}}`) match in all translations.
- This prevents runtime errors due to missing or malformed translation strings.
- Developers must update all locale files synchronously when adding new keys.

This approach upholds translation integrity and facilitates ease of adding new languages or keys.

Sources: 
`[lib/i18n/locales/en-US.json:1-15]()`, `[lib/hooks/use-i18n.tsx]()`

---

## Technical Guide: Adding New Locale Strings

### Adding a New Language Locale

1. **Copy Base Translation File**  
   Duplicate `[lib/i18n/locales/en-US.json:1-15]()` to a new file named for the target locale, e.g., `lib/i18n/locales/de-DE.json`.

2. **Register Locale**  
   Add the new locale code and metadata in the i18n registry at `[lib/i18n/index.ts]()`.

3. **Translate Strings**  
   Translate every string value in the JSON file while keeping all keys and interpolation placeholders intact.

### Adding a New Translation Key

1. Add the new key to the source language files `en-US.json` and `zh-CN.json` to maintain parity.

2. Extend the same key to all other locale JSON files, setting temporary placeholder text if the translation is pending.

3. Use the new key within React components by invoking `t('category.key')`.

4. Confirm key-parity via CI tests before merging changes.

Sources: 
`[lib/i18n/locales/en-US.json:1-15]()`, `[lib/i18n/index.ts]()`, `[lib/hooks/use-i18n.tsx]()`

---

## Summary Diagram: UI Translation System Design Mapping

```mermaid
graph TB
  subgraph "Locale Resources (lib/i18n/locales)"
    EN[en-US.json]
    CN[zh-CN.json]
    JA[ja-JP.json]
    RU[ru-RU.json]
    AR[ar-SA.json]
    PT[pt-BR.json]
    KO[ko-KR.json]
    FR[fr-FR.json]
    ES[es-MX.json]
    VI[vi-VN.json]
    DE[de-DE.json]
  end

  subgraph "Code & Runtime (lib/i18n and hooks)"
    Index["i18nIndex (lib/i18n/index.ts)"]
    Hook["useI18n() Hook (lib/hooks/use-i18n.tsx)"]
    WorkbenchStrings["workbenchStrings (lib/i18n/workbench.ts)"]
  end

  subgraph "UI Components"
    Stage["Stage Component"]
    Chat["Chat Interface"]
    Whiteboard["Whiteboard Component"]
    Workbench["Agent Workbench"]
  end

  EN & CN & JA & RU & AR & PT & KO & FR & ES & VI & DE --> Index
  Index --> Hook
  WorkbenchStrings --> Workbench
  Hook -- "t('common.*', 'home.*', 'toolbar.*')" --> Stage
  Hook -- "t('chat.*')" --> Chat
  Hook -- "t('common.*')" --> Whiteboard
  Hook -- "workbenchStrings" --> Workbench
```

This diagram links the natural language JSON resources with their code entities and UI consumers, illustrating the translation system architecture from storage to runtime utilization.

Sources: 
`[lib/i18n/index.ts]()`, `[lib/hooks/use-i18n.tsx]()`, `[lib/i18n/workbench.ts]()`, `[lib/i18n/locales/en-US.json:1-15]()`

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [Dockerfile](Dockerfile)
- [docker-compose.yml](docker-compose.yml)
- [render-service/Dockerfile](render-service/Dockerfile)
- [render-service/README.md](render-service/README.md)
- [render-service/src/chunk-executor.ts](render-service/src/chunk-executor.ts)
- [render-service/src/chunk-worker.ts](render-service/src/chunk-worker.ts)
- [render-service/src/config.ts](render-service/src/config.ts)
- [render-service/src/main.ts](render-service/src/main.ts)
- [render-service/src/render-coordinator.ts](render-service/src/render-coordinator.ts)
- [render-service/src/render-executor.ts](render-service/src/render-executor.ts)
- [render-service/src/resource-profile.ts](render-service/src/resource-profile.ts)
- [render-service/src/types.ts](render-service/src/types.ts)
- [render-service/test/chunk-executor.test.ts](render-service/test/chunk-executor.test.ts)
- [render-service/test/config.test.ts](render-service/test/config.test.ts)
- [render-service/test/container-config.test.ts](render-service/test/container-config.test.ts)
- [render-service/test/preview-route.test.ts](render-service/test/preview-route.test.ts)
- [render-service/test/producer-job-config.test.ts](render-service/test/producer-job-config.test.ts)
- [render-service/test/render-coordinator-admission.test.ts](render-service/test/render-coordinator-admission.test.ts)
- [render-service/test/render-coordinator.test.ts](render-service/test/render-coordinator.test.ts)
- [render-service/test/render-executor.test.ts](render-service/test/render-executor.test.ts)
- [render-service/test/render-route.test.ts](render-service/test/render-route.test.ts)
- [render-service/test/support/async.ts](render-service/test/support/async.ts)
- [render-service/test/support/fakes.ts](render-service/test/support/fakes.ts)

</details>



This page provides a high-level overview of the various deployment options available for running OpenMAIC, including local development, Docker containerization, serverless deployment on Vercel, and the specialized render service for video exports. It highlights how these methods relate to one another, describing their use cases, configuration strategies, and interactions within the overall system. Detailed instructions and setup procedures are covered in dedicated child pages.

For detailed configuration of API keys, LLM providers, media services, and feature flags, see [Configuration & API Keys](#2.3). For how these deployment strategies fit within the system design, see [System Architecture](#1.1).

---

## Deployment Overview

OpenMAIC is built as a standard Next.js application, allowing broad flexibility in how it is deployed—from local machines for development to cloud-hosted serverless environments or self-hosted containers.

### Available Deployment Modes

OpenMAIC supports several deployment modes, each suited to specific cases:

| Deployment Mode       | Use Case                    | Build Target                        | Persistence                     | Video Export Support  |
|----------------------|-----------------------------|-----------------------------------|--------------------------------|----------------------|
| **Local Development** | Development, testing         | `pnpm dev`                        | Browser IndexedDB / Local File | ZIP export only      |
| **Docker**            | Production self-hosted       | Standalone Docker image           | Docker Volume / PostgreSQL      | MP4 export optional  |
| **Vercel**            | Serverless cloud deployment  | Vercel native build and deployment | Ephemeral or external Postgres | ZIP export only      |

### Deployment Configuration Mapping (Code Entity Space)

The following diagram links conceptual deployment targets directly to concrete configuration files, environment keys, and bootstrapping code entities within the codebase:

```mermaid
graph TB
    subgraph "Deployment_Targets"
        LocalDev["Local_Development"]
        Docker["Docker_Container"]
        Vercel["Vercel_Serverless"]
    end
    
    subgraph "Code_Entities"
        NextConfig["next.config.ts"]
        VercelJSON["vercel.json"]
        DockerCompose["docker-compose.yml"]
        Dockerfile["Dockerfile"]
        PersistenceBootstrap["lib/persistence/bootstrap.ts"]
    end
    
    subgraph "Storage_Backends"
        BrowserDB["IndexedDB (maic-runtime)"]
        Postgres["PostgreSQL (postgres:16)"]
    end

    LocalDev --> NextConfig
    Docker --> DockerCompose
    DockerCompose --> Dockerfile
    DockerCompose -.->|"server-persistence"| Postgres
    
    Vercel --> VercelJSON
    Vercel --> NextConfig
    VercelJSON --> PersistenceBootstrap
    
    PersistenceBootstrap -.->|"DATABASE_URL env"| Postgres
    NextConfig -.->|"Default storage"| BrowserDB
```

Sources: [docker-compose.yml:1-88](), [Dockerfile:1-131](), [lib/persistence/bootstrap.ts:12-46]()

For details on each deployment mode, see the respective child pages:
- [Local Development](#10.1)
- [Docker Deployment](#10.2)
- [Vercel Deployment](#10.3)

---

## Local Development

The local development mode runs the Next.js development server via `pnpm dev`, supporting hot reload and debugging [Dockerfile:22-36](). It requires Node.js (version 22+) and `pnpm` (version 10+). Developers clone the repository, install dependencies, configure `.env.local`, and run the server.

Persistence defaults to browser IndexedDB, allowing rapid iteration without backend infrastructure.

For comprehensive setup instructions and environment variable details, see [Local Development](#10.1).

Sources: [Dockerfile:22-36](), [packages/docs/content/docs/getting-started.mdx:6-61]()

---

## Docker Deployment

Docker provides a containerized production-ready deployment option. The multi-stage `Dockerfile` produces a stable Node.js 22 Alpine-based runtime image [Dockerfile:1-131]().

The accompanying `docker-compose.yml` manages service orchestration, supporting profiles such as:
- **default**: Runs the `openmaic` application container with the persistent data volume `openmaic-data` for classroom and record storage [docker-compose.yml:1-62]().
- **postgres**: Provides a PostgreSQL 16 database container with health checks for server-side persistence [docker-compose.yml:64-88]().
- **video-export**: Starts the isolated `render-service` container for MP4 video export [docker-compose.yml:90-137]().

### Docker Architecture (Code Entity Space)

```mermaid
graph LR
    subgraph "Host_System"
        EnvLocal[".env.local"]
        DataVol["openmaic-data volume"]
        RenderNet["render network (internal: true)"]
    end
    
    subgraph "Services"
        OpenMAIC["openmaic (container)"]
        RenderSvc["render-service (container)"]
        PostgresDB["postgres (postgres:16)"]
    end

    EnvLocal -- "env_file" --> OpenMAIC
    DataVol -- "volumes" --> OpenMAIC
    OpenMAIC -- "RENDER_SERVICE_URL" --> RenderSvc
    RenderSvc -- "cap_add: NET_ADMIN" --> RenderNet
    OpenMAIC -- "DATABASE_URL" --> PostgresDB
```

Sources: [docker-compose.yml:1-137](), [Dockerfile:91-131]()

Refer to [Docker Deployment](#10.2) for detailed commands, environment setups, restart and permission fixes, and multi-profile usage.

---

## Vercel Deployment

OpenMAIC can be deployed as a serverless app on Vercel for scalable hosting. Vercel automatically builds and deploys the Next.js application upon every commit.

### Characteristics of Vercel deployment:
- LLM provider API keys are configured via Vercel project settings.
- Persistence defaults to browser IndexedDB unless an external PostgreSQL database is configured via `DATABASE_URL`.
- The `vercel.json` configures routing and serverless functions.
- Client-side feature flags must be enabled explicitly with `NEXT_PUBLIC_*` build environment variables.

See [Vercel Deployment](#10.3) for detailed environment variables, function size/time limits, and special considerations.

Sources: [lib/persistence/bootstrap.ts:12-46](), [packages/docs/content/docs/deployment.mdx:8-15]()

---

## Render Service

The optional `render-service` container is an isolated service for exporting classrooms as MP4 videos [render-service/README.md:1-15](). It receives a project ZIP and drives [`@hyperframes/producer`](render-service/package.json) with headless Chromium and FFmpeg [render-service/src/main.ts:1-24]().

### Render Service Execution Pipeline (Code Entity Space)

```mermaid
graph TD
    subgraph "HTTP_Routes"
        PostRender["POST /owner-bound/render"]
        GetStatus["GET /owner-bound/render/:jobId"]
        GetDownload["GET /owner-bound/render/:jobId/download"]
    end

    subgraph "Coordinator_And_Workers"
        Coordinator["RenderCoordinator"]
        Executor["InProcessExecutor"]
        JobStore["InMemoryJobStore"]
        ArtifactStore["LocalDiskArtifactStore"]
    end

    subgraph "Rendering_Engine"
        Producer["@hyperframes/producer"]
        Chromium["chromium-headless-shell"]
        FFmpeg["ffmpeg"]
    end

    PostRender --> Coordinator
    Coordinator --> JobStore
    Coordinator --> Executor
    Executor --> Producer
    Producer --> Chromium
    Producer --> FFmpeg
    Executor --> ArtifactStore
    GetStatus --> JobStore
    GetDownload --> ArtifactStore
```

Sources: [render-service/src/main.ts:12-18](), [render-service/src/render-coordinator.ts:86-118](), [render-service/src/render-executor.ts:170-188]()

### Key Technical Details:
- Runs on Debian Bookworm slim with strict container isolation and optional `NET_ADMIN` iptables egress lockdown [render-service/Dockerfile:8-100]().
- Managed via `RenderCoordinator` enforcing admission control semaphores and rate limits [render-service/src/render-coordinator.ts:147-169]().
- Configured through environment variables parsed in `config.ts` [render-service/src/config.ts:46-117]().

For complete API specs, security practices, and scalability considerations, see [Render Service](#10.4).

---

## Summary and Next Steps

OpenMAIC’s deployment options enable flexibility for local development, containerized production deployments with PostgreSQL and render services, and serverless hosting on Vercel.

Consult the dedicated child pages for deep-dive instructions:
- [Local Development](#10.1)
- [Docker Deployment](#10.2)
- [Vercel Deployment](#10.3)
- [Render Service](#10.4)

Sources: [packages/docs/content/docs/deployment.mdx:6-120](), [docker-compose.yml:1-137](), [lib/persistence/bootstrap.ts:12-46](), [render-service/src/main.ts:1-46](), [Dockerfile:3-131]()

---

# Page: Local Development

# Local Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/docs/content/docs/deployment.ar.mdx](packages/docs/content/docs/deployment.ar.mdx)
- [packages/docs/content/docs/deployment.ja.mdx](packages/docs/content/docs/deployment.ja.mdx)
- [packages/docs/content/docs/deployment.mdx](packages/docs/content/docs/deployment.mdx)
- [packages/docs/content/docs/deployment.ru.mdx](packages/docs/content/docs/deployment.ru.mdx)
- [packages/docs/content/docs/deployment.zh-cn.mdx](packages/docs/content/docs/deployment.zh-cn.mdx)
- [packages/docs/content/docs/deployment.zh-tw.mdx](packages/docs/content/docs/deployment.zh-tw.mdx)
- [packages/docs/content/docs/getting-started.ar.mdx](packages/docs/content/docs/getting-started.ar.mdx)
- [packages/docs/content/docs/getting-started.ja.mdx](packages/docs/content/docs/getting-started.ja.mdx)
- [packages/docs/content/docs/getting-started.mdx](packages/docs/content/docs/getting-started.mdx)
- [packages/docs/content/docs/getting-started.ru.mdx](packages/docs/content/docs/getting-started.ru.mdx)
- [packages/docs/content/docs/getting-started.zh-cn.mdx](packages/docs/content/docs/getting-started.zh-cn.mdx)

</details>



This page provides a comprehensive technical guide to running OpenMAIC locally for active development, debugging, and testing. It covers repository setup, PostgreSQL database provisioning, environment configuration, monorepo workspace dependencies, the development script lifecycle, and verification tools.

For initial high-level user setup, see [Installation & Local Setup](). For detailed LLM and media provider configurations, see [Configuration & API Keys](). For production deployment alternatives, see [Docker Deployment]() and [Vercel Deployment]().

Sources: [packages/docs/content/docs/getting-started.mdx:1-107](), [packages/docs/content/docs/deployment.mdx:1-89]()

---

## Prerequisites

Local development requires specific runtimes, package managers, and a local database instance as enforced by repository engine constraints and workspace configurations.

| Tool   | Minimum Version | Code Reference / Purpose                        |
|--------|-----------------|-----------------------------------------------|
| Node.js| `>= 22.19.0`    | JavaScript runtime and engine constraint [packages/docs/content/docs/getting-started.mdx:10]() |
| pnpm   | `>= 10.28.0`    | Workspace package manager [packages/docs/content/docs/getting-started.mdx:11]() |
| Docker | `latest`        | Provisioning local development PostgreSQL container via `pnpm db:up` [packages/docs/content/docs/getting-started.mdx:63-66]() |

Sources: [packages/docs/content/docs/getting-started.mdx:8-13]()

---

## Quick Start & Environment Initialization

The local bootstrapping sequence involves cloning the source tree, installing workspace dependencies (which automatically compiles internal packages via the root `postinstall` script), configuring local environment secrets, provisioning the development database, and starting the Next.js development server [packages/docs/content/docs/getting-started.mdx:14-78]().

**Development Environment Initialization**
```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant FS as "LocalFileSystem"
    participant PNPM as "pnpm"
    participant DB as "PostgreSQL (pnpm db:up)"
    participant Next as "Next.js (pnpm dev)"

    Dev->>FS: "git clone https://github.com/THU-MAIC/OpenMAIC.git"
    Dev->>PNPM: "pnpm install"
    Note over PNPM: "Triggers postinstall script"
    PNPM->>FS: "Builds workspace packages"
    Dev->>FS: "cp .env.example .env.local"
    Dev->>DB: "pnpm db:up"
    DB-->>Dev: "PostgreSQL running on 127.0.0.1:5432"
    Dev->>PNPM: "pnpm dev"
    PNPM->>Next: "next dev"
    Next-->>Dev: "Listening on http://localhost:3000"
```
Sources: [packages/docs/content/docs/getting-started.mdx:14-78]()

### Step-by-Step Setup

1. **Clone the Repository**
   ```bash
   git clone https://github.com/THU-MAIC/OpenMAIC.git
   cd OpenMAIC
   ```

2. **Install Dependencies**
   ```bash
   pnpm install
   ```
   This command installs workspace dependencies and executes the root `postinstall` script, which sequentially builds all internal monorepo packages (`mathml2omml`, `pptxgenjs`, `@openmaic/dsl`, `@openmaic/generation`, `@openmaic/storage`, `@openmaic/importer`, `@openmaic/renderer`, and `@openmaic/editor`) [packages/docs/content/docs/getting-started.mdx:21-24]().

3. **Configure Environment Variables**
   ```bash
   cp .env.example .env.local
   ```
   Edit `.env.local` to provide your provider API keys and database URL [packages/docs/content/docs/getting-started.mdx:28-32]().

4. **Provision Local Development Database**
   OpenMAIC persists courses, conversation history, and learning state in PostgreSQL. Start the local database container and export the connection string [packages/docs/content/docs/getting-started.mdx:62-71]():
   ```bash
   pnpm db:up
   ```
   In `.env.local`:
   ```bash
   DATABASE_URL=postgres://openmaic:openmaic-dev@127.0.0.1:5432/openmaic
   ```

5. **Start the Development Server**
   ```bash
   pnpm dev
   ```
   This launches the Next.js development server at `http://localhost:3000` [packages/docs/content/docs/getting-started.mdx:73-78]().

Sources: [packages/docs/content/docs/getting-started.mdx:14-78]()

---

## Development Workflow & Scripts

The root workspace defines standard scripts for day-to-day development, linting, formatting, type checking, and test execution.

| Script               | Command                                   | Purpose                                                    |
|----------------------|-------------------------------------------|------------------------------------------------------------|
| `pnpm dev`           | `next dev`                               | Starts the Next.js development server with hot reload [packages/docs/content/docs/getting-started.mdx:76]() |
| `pnpm build`         | `node scripts/assert-vendor-maic-importer.mjs && next build` | Validates vendor bundles and compiles for production |
| `pnpm lint`          | `eslint`                                 | Runs ESLint across the codebase |
| `pnpm format`        | `prettier . --write`                     | Auto-formats source files using Prettier |
| `pnpm test`          | `vitest run`                            | Executes the Vitest unit test suite |
| `pnpm test:e2e`      | `playwright test`                       | Runs Playwright end-to-end tests |
| `pnpm db:up`         | `docker compose ...`                    | Starts local development PostgreSQL container [packages/docs/content/docs/getting-started.mdx:66]() |
| `pnpm db:down`       | `docker compose down`                   | Stops local development PostgreSQL container |

### Hot Reload and Runtime Considerations
- **Server External Packages**: Next.js externalizes complex agent runtime packages to ensure dynamic `import()` statements resolve correctly in the Node.js runtime environment.
- **Transpiled Workspace Packages**: Monorepo packages are compiled and transpiled to support modern ES module and CommonJS interop during development and build cycles.

Sources: [packages/docs/content/docs/getting-started.mdx:62-77]()

---

## Monorepo Architecture & Internal Packages

OpenMAIC is structured as a pnpm workspace monorepo. Core logic is factored into reusable packages under `packages/` that link back to the main Next.js application via `workspace:*` specifiers.

**Workspace Dependency Graph**
```mermaid
graph TD
    subgraph RootWorkspace ["Root Application"]
        Root["OpenMAIC Next.js App"]
    end

    subgraph InternalPackages ["Internal Packages (packages/)"]
        DSL["@openmaic/dsl"]
        GEN["@openmaic/generation"]
        STR["@openmaic/storage"]
        REN["@openmaic/renderer"]
        IMP["@openmaic/importer"]
        EDT["@openmaic/editor"]
        MML["mathml2omml"]
        PPT["pptxgenjs"]
    end

    Root -->|"workspace:*"| DSL
    Root -->|"workspace:*"| GEN
    Root -->|"workspace:*"| STR
    Root -->|"workspace:*"| REN
    Root -->|"workspace:*"| IMP
    Root -->|"workspace:*"| EDT
    Root -->|"workspace:*"| MML
    Root -->|"workspace:*"| PPT

    subgraph BuildPipeline ["Postinstall Pipeline"]
        PostScript["pnpm install"] -->|"Builds in order"| InternalPackages
    end
```
- The `postinstall` script runs automatically after `pnpm install` and builds the core internal packages in order.
- This ensures packages are ready for consumption and debugging within the host application.

Sources: [packages/docs/content/docs/getting-started.mdx:21-24]()

---

# Bridging Natural Language Space to Code Entities

To further assist in understanding the flow from user interaction to code components, here are two diagrams correlating system concepts to relevant code packages and entry points.

## Diagram 1: Local Development CLI & Workspace Flow

```mermaid
graph TD
    subgraph UserActions
        GITCLI["git_clone"]
        PNPMINSTALL["pnpm_install"]
        PNPMDEV["pnpm_dev"]
        DBUP["pnpm_db_up"]
    end

    subgraph Filesystem
        REPO["OpenMAIC_repository"]
        ENV_FILE[".env.local"]
        PKGS["packages_directory"]
    end

    subgraph NodeEngine
        POSTINSTALL["postinstall_script"]
        BUILDPKGS["Build_internal_packages"]
        NEXTJSDEV["next_dev_server"]
        POSTGRES["PostgreSQL_container"]
    end

    GITCLI --> REPO
    PNPMINSTALL --> POSTINSTALL
    POSTINSTALL --> BUILDPKGS
    BUILDPKGS --> PKGS
    PNPMINSTALL -.-> ENV_FILE
    DBUP --> POSTGRES
    PNPMDEV --> NEXTJSDEV
    NEXTJSDEV -.-> REPO
```
This diagram shows the overall local development startup flow from cloning, installing dependencies, provisioning the local database container via `pnpm_db_up`, loading environment configuration, and running the dev server.

Sources: [packages/docs/content/docs/getting-started.mdx:14-77]()

---

## Diagram 2: Package Workspace Links to Main App for Local Dev & Testing

```mermaid
graph LR
    OMAIC_APP["OpenMAIC Next.js Application"]
    DSL["@openmaic/dsl"]
    GEN["@openmaic/generation"]
    STR["@openmaic/storage"]
    REN["@openmaic/renderer"]
    IMP["@openmaic/importer"]
    EDT["@openmaic/editor"]
    MML["mathml2omml"]
    PPT["pptxgenjs"]

    OMAIC_APP --> DSL
    OMAIC_APP --> GEN
    OMAIC_APP --> STR
    OMAIC_APP --> REN
    OMAIC_APP --> IMP
    OMAIC_APP --> EDT
    OMAIC_APP --> MML
    OMAIC_APP --> PPT
```
This diagram illustrates the dependency links where the host Next.js app imports workspace packages, which are built and linked during local development and testing.

Sources: [packages/docs/content/docs/getting-started.mdx:21-24]()

---

# Summary

Developers working locally with OpenMAIC should:
- Ensure Node.js `>= 22.19.0` and pnpm `>= 10.28.0` are installed [packages/docs/content/docs/getting-started.mdx:10-11]().
- Clone the repository and run `pnpm install` to install dependencies and build internal workspace packages [packages/docs/content/docs/getting-started.mdx:16-24]().
- Start the local development database with `pnpm db:up` and configure `DATABASE_URL` in `.env.local` [packages/docs/content/docs/getting-started.mdx:63-71]().
- Use `pnpm dev` to launch the Next.js development server with hot reload [packages/docs/content/docs/getting-started.mdx:73-78]().
- Leverage Vitest and Playwright for unit and end-to-end testing verification layers.

Sources: [packages/docs/content/docs/getting-started.mdx:1-107](), [packages/docs/content/docs/deployment.mdx:1-89]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [Dockerfile](Dockerfile)
- [app/api/health/route.ts](app/api/health/route.ts)
- [docker-compose.yml](docker-compose.yml)
- [instrumentation.ts](instrumentation.ts)
- [lib/media/collect-stage-asset-refs.ts](lib/media/collect-stage-asset-refs.ts)
- [lib/persistence/asset-collector-schedule.ts](lib/persistence/asset-collector-schedule.ts)
- [lib/server/access-code-warning.ts](lib/server/access-code-warning.ts)
- [lib/workbench/workspace-actions.ts](lib/workbench/workspace-actions.ts)
- [render-service/Dockerfile](render-service/Dockerfile)
- [render-service/README.md](render-service/README.md)
- [render-service/src/chunk-executor.ts](render-service/src/chunk-executor.ts)
- [render-service/src/chunk-worker.ts](render-service/src/chunk-worker.ts)
- [render-service/src/config.ts](render-service/src/config.ts)
- [render-service/src/main.ts](render-service/src/main.ts)
- [render-service/src/render-coordinator.ts](render-service/src/render-coordinator.ts)
- [render-service/src/render-executor.ts](render-service/src/render-executor.ts)
- [render-service/src/resource-profile.ts](render-service/src/resource-profile.ts)
- [render-service/src/types.ts](render-service/src/types.ts)
- [render-service/test/chunk-executor.test.ts](render-service/test/chunk-executor.test.ts)
- [render-service/test/config.test.ts](render-service/test/config.test.ts)
- [render-service/test/container-config.test.ts](render-service/test/container-config.test.ts)
- [render-service/test/preview-route.test.ts](render-service/test/preview-route.test.ts)
- [render-service/test/producer-job-config.test.ts](render-service/test/producer-job-config.test.ts)
- [render-service/test/render-coordinator-admission.test.ts](render-service/test/render-coordinator-admission.test.ts)
- [render-service/test/render-coordinator.test.ts](render-service/test/render-coordinator.test.ts)
- [render-service/test/render-executor.test.ts](render-service/test/render-executor.test.ts)
- [render-service/test/render-route.test.ts](render-service/test/render-route.test.ts)
- [render-service/test/support/async.ts](render-service/test/support/async.ts)
- [render-service/test/support/fakes.ts](render-service/test/support/fakes.ts)
- [tests/media/assert-stage-asset-ownership.ts](tests/media/assert-stage-asset-ownership.ts)
- [tests/persistence/asset-collector-schedule.test.ts](tests/persistence/asset-collector-schedule.test.ts)
- [tests/server/access-code-startup.test.ts](tests/server/access-code-startup.test.ts)
- [tests/server/database-requirement.test.ts](tests/server/database-requirement.test.ts)
- [tests/server/health-access-code.test.ts](tests/server/health-access-code.test.ts)
- [tests/server/identity/boot.test.ts](tests/server/identity/boot.test.ts)
- [tests/server/model-config/boot.test.ts](tests/server/model-config/boot.test.ts)

</details>



This page explains how to deploy OpenMAIC using Docker and Docker Compose. Docker deployment provides a containerized environment with consistent dependencies, simplified setup, and portable execution across different systems, including support for isolated rendering services and PostgreSQL persistence.

---

## Overview

OpenMAIC supports Docker deployment through a `docker-compose.yml` file that orchestrates the main application service (`openmaic`), a PostgreSQL service (`postgres`), and an optional MP4 render service (`render-service`) for video export.

Key aspects include:
- **Build Configurations**: The container image is built from a multi-stage `Dockerfile` using `node:22-alpine`, with build-time arguments (`ARG`) to configure mirrors, registries, and feature flag defaults [Dockerfile:1-131]().
- **Service Containers**:
  - `openmaic`: The Next.js server application exposing port `3000`.
  - `postgres`: PostgreSQL database for persistent storage (`RuntimeStore` and `DocumentStore`) [docker-compose.yml:64-88]().
  - `render-service`: Optional, resource-heavy container bundling Node.js 22, headless Chromium (`chromium-headless-shell`), and FFmpeg for classroom video export [render-service/Dockerfile:1-100]().
- **Volumes**: Persistent Docker volumes are configured for app data (`openmaic-data`) and PostgreSQL data (`openmaic-postgres`) [docker-compose.yml:55-87]().
- **Environment Variables**: Configured via `.env.local` and `docker-compose.defaults.env`, passing public `NEXT_PUBLIC_*` flags controlling feature gates [docker-compose.yml:31-36]().
- **Networks**: Two networks are defined:
  - `default`: for general outbound internet access (LLM/media provider APIs, etc.) [docker-compose.yml:52-54]().
  - `render`: an internal-only network shared between `openmaic` and `render-service` to isolate video export traffic [docker-compose.yml:54]().

Sources: [docker-compose.yml:1-131](), [Dockerfile:1-131]()

---

## Docker Deployment Architecture

The architecture orchestrates multiple containers and resources:

```mermaid
graph TB
subgraph "DockerHost" ["Docker Host"]
    DC["docker-compose.yml"]
    
    subgraph "OpenMAICService" ["openmaic Service Container"]
        App["Next.js App<br>(Port 3000)"]
        EnvFile[".env.local"]
        VolOpenmaic["Volume: openmaic-data mounted on /app/data"]
    end
    
    subgraph "PostgresService" ["postgres Service Container"]
        DB["PostgreSQL 16<br>(openmaic DB)"]
        VolPostgres["Volume: openmaic-postgres mounted on /var/lib/postgresql/data"]
    end
    
    subgraph "RenderService" ["render-service Container (video-export profile)"]
        HonoApp["Hono HTTP API<br>(render-service/src/main.ts)"]
        Coord["RenderCoordinator<br>(render-coordinator.ts)"]
        Executor["InProcessExecutor<br>(render-executor.ts)"]
        Chromium["chromium-headless-shell"]
        FFmpeg["FFmpeg Encoder"]
    end
end

DC -->|default service| PostgresService
DC -->|profile: video-export| RenderService
DC -->|default service| OpenMAICService

App -->|"DATABASE_URL environment"| DB
App -->|"RENDER_SERVICE_URL=http://render-service:9000"| HonoApp

App -.->|mount /app/data| VolOpenmaic
DB -.->|mount /var/lib/postgresql/data| VolPostgres
```

This shows:
- The `openmaic` container runs the Next.js app and mounts the persistent app data volume (`openmaic-data`).
- `postgres` runs PostgreSQL 16, providing durable persistence for documents, assets, and runtime state.
- `render-service` is opt-in via the `--profile video-export` flag, exposing an HTTP API to the main app on an isolated network.

Sources: [docker-compose.yml:1-131](), [render-service/src/main.ts:25-74]()

---

## Persistence and Storage Configuration

OpenMAIC's Docker setup relies on server-backed PostgreSQL persistence alongside file storage under `/app/data`:

- **Database Container**: Started via the `postgres` service definition using `postgres:16` image [docker-compose.yml:68-88]().
- **Health Checks**: The `postgres` container includes a `healthcheck` running `pg_isready -U openmaic -d openmaic` with an interval of 5s [docker-compose.yml:80-85](). The `openmaic` service waits for this health check to pass via `depends_on: postgres: condition: service_healthy` [docker-compose.yml:37-39]().
- **Data Directory (`/app/data`)**: The `Dockerfile` creates `/app/data` and assigns ownership to the unprivileged `nextjs` user (`uid: 1001`) to prevent volume permission mismatch errors (`EACCES` on first run) [Dockerfile:111-125]().

| Variable | Purpose | Default |
| --- | --- | --- |
| `POSTGRES_DB` | PostgreSQL database name. | `openmaic` [docker-compose.yml:71]() |
| `POSTGRES_USER` | PostgreSQL role user. | `openmaic` [docker-compose.yml:72]() |
| `POSTGRES_PASSWORD` | Password for database user. | `${PERSISTENCE_POSTGRES_PASSWORD:-openmaic-dev}` [docker-compose.yml:79]() |

Sources: [docker-compose.yml:64-88](), [Dockerfile:111-125]()

---

## Video Export Render Service

OpenMAIC's video export feature relies on the `render-service` container, which is an isolated, resource-intensive service for producing MP4 classroom videos (`@hyperframes/producer`) [render-service/README.md:1-12]().

### Key Characteristics
- **Technology Stack**: Runs on Debian bookworm-slim with Node.js 22, `chromium-headless-shell`, and FFmpeg [render-service/Dockerfile:1-54]().
- **Opt-in Profile**: Managed under the Docker Compose profile `video-export` [docker-compose.yml:103-106]().
- **Network Isolation & Egress Lockdown**: Sits on the internal `render` network [docker-compose.yml:96](). The entrypoint requires `CAP_NET_ADMIN` (`cap_add: [NET_ADMIN]`) to install `iptables` rules dropping unauthorized outbound connections from Chromium [docker-compose.yml:109-112]().
- **API Endpoints**:
  - `POST /owner-bound/render` — Submits multipart project ZIP and render options -> `202 { jobId }` [render-service/README.md:23]()
  - `POST /preview` — Synchronously renders a scene preview PNG [render-service/README.md:24]()
  - `GET /owner-bound/render/:jobId` — Polls job status and progress metrics [render-service/README.md:25]()
  - `GET /owner-bound/render/:jobId/download` — Streams the resulting MP4 file [render-service/README.md:26]()
  - `DELETE /owner-bound/render/:jobId` — Cancels an active render job [render-service/README.md:27]()
  - `GET /health` — Reports resource profiles, observed runtime versions, and queue acceptance status [render-service/README.md:28]()

### Configuration Parameters

| Environment Variable | Default | Description |
| --- | --- | --- |
| `RENDER_RESOURCE_PROFILE` | `standard` | Selects profile: `standard` (BeginFrame capture) or `low-memory` [render-service/src/config.ts:44-58]() |
| `RENDER_MAX_CONCURRENCY` | `1` | Max parallel rendering tasks [render-service/src/config.ts:50]() |
| `RENDER_MAX_QUEUE` | `20` | Max total queue size (reserved + queued + running) [render-service/src/config.ts:81]() |
| `RENDER_MAX_JOBS_PER_USER` | `1` | Max active jobs per client identity (`0` disables) [render-service/src/config.ts:79]() |
| `RENDER_JOB_TTL_MS` | `1800000` (30m) | Duration before finished job artifacts are reaped [render-service/src/config.ts:83]() |
| `PRODUCER_HEADLESS_SHELL_PATH` | `/usr/bin/chromium-headless-shell` | Path to headless shell binary [render-service/Dockerfile:22]() |

Sources: [render-service/README.md:1-120](), [render-service/src/config.ts:46-117]()

---

## Implementation Details: Render Service Admission Control

The render service manages incoming video generation requests using admission controls and semaphores (`RenderCoordinator`) to prevent memory exhaustion [render-service/src/render-coordinator.ts:1-491]().

```mermaid
sequenceDiagram
    participant Client
    participant HonoApp as Hono HTTP Router<br>(render-service/src/main.ts)
    participant Coord as RenderCoordinator<br>(render-coordinator.ts)
    participant Gate as Semaphore<br>(extractionGate)
    participant Executor as InProcessExecutor<br>(render-executor.ts)

    Client->>HonoApp: POST /owner-bound/render (Multipart ZIP)
    HonoApp->>Coord: reserve(admissionIdentity)
    Note over Coord: Checks RENDER_MAX_QUEUE and RENDER_MAX_JOBS_PER_USER limits
    Coord-->>HonoApp: Reservation granted or HTTP 429 queue_full
    HonoApp->>Gate: run(task)
    Note over Gate: Bounds RAM-heavy multipart buffering and ZIP extraction
    Gate->>HonoApp: Permit acquired
    HonoApp->>HonoApp: unzipProject() and hardenProjectDirectory()
    HonoApp->>Executor: execute(request)
    Executor->>HonoApp: RenderExecutionResult
    HonoApp-->>Client: HTTP 202 Accepted with jobId
```

Sources: [render-service/src/main.ts:1-150](), [render-service/src/render-coordinator.ts:140-185](), [render-service/src/render-executor.ts:190-210]()

---

## Deployment Commands and Profiles

### Deploy Basic Stack
Runs the Next.js app container along with PostgreSQL:
```bash
docker compose up -d --build
```
Sources: [docker-compose.yml:1-88]()

### Deploy Full Stack with Video Export Profile
Starts the application, PostgreSQL, and the isolated `render-service` container for MP4 video export:
```bash
docker compose --profile video-export up -d --build
```
Sources: [docker-compose.yml:1-131](), [render-service/README.md:1-50]()

Sources: [docker-compose.yml:1-131](), [Dockerfile:1-131](), [render-service/src/main.ts:1-74](), [render-service/src/config.ts:46-117](), [render-service/src/render-coordinator.ts:1-185]()

---

# Page: Vercel Deployment

# Vercel Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/scene-renderers/interactive-renderer.tsx](components/scene-renderers/interactive-renderer.tsx)
- [e2e/tests/interactive-iframe-keepalive-619.spec.ts](e2e/tests/interactive-iframe-keepalive-619.spec.ts)
- [e2e/tests/playback-resume-cutover.spec.ts](e2e/tests/playback-resume-cutover.spec.ts)
- [e2e/tests/quiz-content-surface-657.spec.ts](e2e/tests/quiz-content-surface-657.spec.ts)
- [next.config.ts](next.config.ts)
- [packages/docs/content/docs/deployment.ar.mdx](packages/docs/content/docs/deployment.ar.mdx)
- [packages/docs/content/docs/deployment.ja.mdx](packages/docs/content/docs/deployment.ja.mdx)
- [packages/docs/content/docs/deployment.mdx](packages/docs/content/docs/deployment.mdx)
- [packages/docs/content/docs/deployment.ru.mdx](packages/docs/content/docs/deployment.ru.mdx)
- [packages/docs/content/docs/deployment.zh-cn.mdx](packages/docs/content/docs/deployment.zh-cn.mdx)
- [packages/docs/content/docs/deployment.zh-tw.mdx](packages/docs/content/docs/deployment.zh-tw.mdx)
- [packages/docs/content/docs/getting-started.ar.mdx](packages/docs/content/docs/getting-started.ar.mdx)
- [packages/docs/content/docs/getting-started.ja.mdx](packages/docs/content/docs/getting-started.ja.mdx)
- [packages/docs/content/docs/getting-started.mdx](packages/docs/content/docs/getting-started.mdx)
- [packages/docs/content/docs/getting-started.ru.mdx](packages/docs/content/docs/getting-started.ru.mdx)
- [packages/docs/content/docs/getting-started.zh-cn.mdx](packages/docs/content/docs/getting-started.zh-cn.mdx)
- [tests/playback/stage-delete.test.ts](tests/playback/stage-delete.test.ts)
- [tests/server/security-headers.test.ts](tests/server/security-headers.test.ts)
- [tests/store/interactive-iframe-pool.test.ts](tests/store/interactive-iframe-pool.test.ts)
- [tsconfig.build.json](tsconfig.build.json)

</details>



This page documents serverless deployment for OpenMAIC, focusing on `vercel.json` configuration, Next.js serverless bundling rules in `next.config.ts`, function timeout limits, and environment variable requirements.

Sources: [vercel.json:1-11](), [next.config.ts:1-57]()

---

## Overview

OpenMAIC can be configured to run as a serverless Next.js deployment on Vercel. While containerized environments (Docker) are recommended for heavy background agent orchestration, serverless deployments require specific adjustments to handle Next.js compilation, function timeout limits for LLM tasks, and dynamic imports.

Sources: [vercel.json:4-5](), [next.config.ts:1-15]()

---

## Configuration Files & Build Setup

### vercel.json Configuration

The `vercel.json` file controls the build pipeline and serverless function limits. Because OpenMAIC generates multi-agent classrooms via LLM interactions, default serverless timeouts are insufficient and must be overridden.

```json
{
  "$schema": "https://openapi.vercel.sh/vercel.json",
  "framework": "nextjs",
  "installCommand": "pnpm install",
  "buildCommand": "pnpm build",
  "functions": {
    "app/api/**/*.ts": {
      "maxDuration": 300
    }
  }
}
```

| Property | Value | Description |
| :--- | :--- | :--- |
| `framework` | `"nextjs"` | Optimizes routing and output structure for Next.js. |
| `installCommand` | `"pnpm install"` | Specifies package manager. |
| `buildCommand` | `"pnpm build"` | Triggers the production bundle build. |
| `functions["app/api/**/*.ts"].maxDuration` | `300` | Extends API route timeouts to 5 minutes to accommodate long LLM execution graphs. |

Sources: [vercel.json:1-11]()

---

### Next.js Configuration (`next.config.ts`)

The project's root configuration file (`next.config.ts`) handles transpilation, package externalization, and asset tracing for serverless bundling.

```mermaid
graph TB
    subgraph "Natural Language Space"
        BuildReq["Build Requirements & Bundling"]
        FileTracing["Serverless File Tracing"]
    end

    subgraph "Code Entity Space"
        NextConfig["next.config.ts"]
        Transpile["transpilePackages: mathml2omml, pptxgenjs, @openmaic/importer"]
        External["serverExternalPackages: @earendil-works/pi-ai, @openmaic/generation, @aws-sdk/*"]
        Tracing["outputFileTracingIncludes: import-pptx-worker.mjs, skills/**"]
        Headers["async headers()"]
    end

    BuildReq --> NextConfig
    NextConfig --> Transpile
    NextConfig --> External
    FileTracing --> Tracing
    NextConfig --> Headers
```

- **Transpilation:** [`next.config.ts:35-35`]() specifies `mathml2omml`, `pptxgenjs`, and `@openmaic/importer` for serverless build compatibility.
- **External Packages:** [`next.config.ts:43-54`]() lists `serverExternalPackages` such as `@earendil-works/pi-ai`, `@earendil-works/pi-agent-core`, and AWS S3 SDKs. Externalizing these avoids Webpack bundling errors caused by dynamic `import()` statements resolving file system modules.
- **File Tracing:** [`next.config.ts:12-30`]() includes worker scripts like `lib/server/agent-runtime/import-pptx-worker.mjs`, skill directories, and native libraries (`sharp`) in serverless function bundles.

Sources: [next.config.ts:1-57]()

---

## Serverless Function Limits & Environment Variables

### Timeout and Plan Constraints

- **Execution Limits:** While `vercel.json` requests `maxDuration: 300`, hosting plans (such as Vercel Hobby) enforce stricter hard timeouts (e.g., 10–60 seconds). Pro or Enterprise accounts are required for the full 300-second execution window.
- **Environment Variables:** Required keys include LLM provider credentials (`OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, etc.), optional access gates (`ACCESS_CODE`), and embedding controls (`ALLOWED_FRAME_ANCESTORS`).

Sources: [vercel.json:6-10](), [next.config.ts:58-81]()

---

## Deployment Mapping & Architecture

### 1. Build and Deployment Pipeline

```mermaid
graph LR
  Repo["GitHub Repository"]
  VercelImport["Vercel Project Import"]
  BuildJSON["vercel.json\n(buildCommand: pnpm build)"]
  NextConfig["next.config.ts"]
  Transpile["transpilePackages:\nmathml2omml, pptxgenjs, @openmaic/importer"]
  External["serverExternalPackages:\npi-ai, generation, aws-sdk"]
  Tracing["outputFileTracingIncludes:\nimport-pptx-worker, skills/"]
  ServerlessFuncs["API Routes Serverless Functions\n(app/api/**/*.ts)"]

  Repo --> VercelImport
  VercelImport --> BuildJSON
  BuildJSON --> NextConfig
  NextConfig --> Transpile
  NextConfig --> External
  NextConfig --> Tracing
  Tracing --> ServerlessFuncs
```

Sources: [vercel.json:1-11](), [next.config.ts:1-57]()

---

### 2. Natural Language to API Route Code Entities

```mermaid
graph TB
  subgraph Client Interaction
    UserInput["User triggers classroom generation"]
    Polling["Client polls job status"]
    Persistence["Storage persistence API usage"]
  end

  subgraph Serverless API Routes
    GenClassroom["POST /api/generate-classroom\n[API handler in app/api/generate-classroom.ts]"]
    PollJob["GET /api/generate-classroom/[jobId]\n[Poll handler]"]
    PersistenceAPI["/api/persistence\n[Document & Runtime Store Proxy]"]
    AgentRuntimeAPI["/api/agent/*\n[Durable agent sessions & event streams]"]
  end

  UserInput --> GenClassroom
  Polling --> PollJob
  Persistence --> PersistenceAPI
  AgentRuntimeAPI -. Supports .-> GenClassroom
  AgentRuntimeAPI -. Supports .-> PollJob
```

Sources: [vercel.json:6-10](), [next.config.ts:12-30]()

---

Sources: [vercel.json:1-11](), [next.config.ts:1-57]()

---

# Page: Render Service

# Render Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [Dockerfile](Dockerfile)
- [docker-compose.yml](docker-compose.yml)
- [render-service/Dockerfile](render-service/Dockerfile)
- [render-service/README.md](render-service/README.md)
- [render-service/src/chunk-executor.ts](render-service/src/chunk-executor.ts)
- [render-service/src/chunk-worker.ts](render-service/src/chunk-worker.ts)
- [render-service/src/config.ts](render-service/src/config.ts)
- [render-service/src/events.ts](render-service/src/events.ts)
- [render-service/src/main.ts](render-service/src/main.ts)
- [render-service/src/preview-renderer.ts](render-service/src/preview-renderer.ts)
- [render-service/src/project-html-hardening.ts](render-service/src/project-html-hardening.ts)
- [render-service/src/render-coordinator.ts](render-service/src/render-coordinator.ts)
- [render-service/src/render-executor.ts](render-service/src/render-executor.ts)
- [render-service/src/resource-profile.ts](render-service/src/resource-profile.ts)
- [render-service/src/types.ts](render-service/src/types.ts)
- [render-service/src/untrusted-document-sanitizer.ts](render-service/src/untrusted-document-sanitizer.ts)
- [render-service/src/untrusted-html-csp.ts](render-service/src/untrusted-html-csp.ts)
- [render-service/test/chunk-executor.test.ts](render-service/test/chunk-executor.test.ts)
- [render-service/test/config.test.ts](render-service/test/config.test.ts)
- [render-service/test/container-config.test.ts](render-service/test/container-config.test.ts)
- [render-service/test/events.test.ts](render-service/test/events.test.ts)
- [render-service/test/preview-browser-boundary.fixture.mjs](render-service/test/preview-browser-boundary.fixture.mjs)
- [render-service/test/preview-browser-boundary.test.ts](render-service/test/preview-browser-boundary.test.ts)
- [render-service/test/preview-renderer.test.ts](render-service/test/preview-renderer.test.ts)
- [render-service/test/preview-route.test.ts](render-service/test/preview-route.test.ts)
- [render-service/test/preview-validation.test.ts](render-service/test/preview-validation.test.ts)
- [render-service/test/producer-job-config.test.ts](render-service/test/producer-job-config.test.ts)
- [render-service/test/render-coordinator-admission.test.ts](render-service/test/render-coordinator-admission.test.ts)
- [render-service/test/render-coordinator.test.ts](render-service/test/render-coordinator.test.ts)
- [render-service/test/render-executor.test.ts](render-service/test/render-executor.test.ts)
- [render-service/test/render-lifecycle-events.test.ts](render-service/test/render-lifecycle-events.test.ts)
- [render-service/test/render-route.test.ts](render-service/test/render-route.test.ts)
- [render-service/test/support/async.ts](render-service/test/support/async.ts)
- [render-service/test/support/fakes.ts](render-service/test/support/fakes.ts)
- [render-service/test/untrusted-document-sanitizer.test.ts](render-service/test/untrusted-document-sanitizer.test.ts)

</details>



The **Render Service** (`@openmaic/render-service`) is an isolated, high-performance microservice container responsible for exporting OpenMAIC classrooms as MP4 videos [render-service/README.md:1-10](). It interprets a classroom's **Hyperframes project ZIP**, orchestrates a headless Chromium instance for frame capture, and encodes the video stream using FFmpeg [render-service/README.md:5-9]().

---

## Purpose and Scope

Video export is resource-intensive and requires specialized native binaries (Chromium and FFmpeg). Decoupling this logic into a standalone Node 22 container keeps the main Next.js application lightweight and sandboxes untrusted browser execution [render-service/README.md:1-10]().

Key capabilities:
- **Headless Frame Capture**: Uses `@hyperframes/producer` to drive headless Chromium for deterministic video rendering [render-service/src/main.ts:4-9]().
- **Synchronous Preview Rendering**: Exposes `/preview` to convert individual persisted scenes into high-fidelity PNG snapshots using `ChromiumPreviewRenderer` [render-service/README.md:24](), [render-service/src/main.ts:45-53]().
- **Admission Control & Backpressure**: Implements global and per-identity rate limiting via `RenderCoordinator` and `PreviewGate` with machine-readable HTTP `429` rejections [render-service/README.md:33-60]().
- **Security Isolation**: Enforces an `iptables` network egress lockdown inside the container to prevent Chromium from reaching internal or external networks [docker-compose.yml:98-102]().
- **Scalability Seams**: Designed around pluggable `JobStore`, `ArtifactStore`, and `RenderExecutor` interfaces [render-service/src/main.ts:32-39]().

Sources: [render-service/README.md:1-10](), [docker-compose.yml:98-102](), [render-service/src/main.ts:4-53]()

---

## System Architecture & Data Flow

The render service implements an asynchronous submit-poll-download lifecycle for long-running video exports, alongside synchronous rendering for previews [render-service/README.md:18-24]().

### Video Export Data Flow

1. **Submission (`POST /owner-bound/render`)**: The client submits a multipart project archive (`project` ZIP + `fps`, `quality`, `format`) [render-service/README.md:23](). This endpoint requires `x-openmaic-render-owner` and `x-openmaic-client` headers for ownership and admission control [render-service/README.md:34-40]().
2. **Admission Reserve (`RenderCoordinator.reserve`)**: The coordinator checks global queue depth (`RENDER_MAX_QUEUE`) and per-identity active job counts (`RENDER_MAX_JOBS_PER_USER`) [render-service/src/render-coordinator.ts:151-164]().
3. **Gated Extraction**: The archive is decompressed and buffered under `extractionGate` (`Semaphore`) to bound peak memory usage [render-service/src/main.ts:95-96]().
4. **Execution (`RenderExecutor`)**: `InProcessExecutor` invokes `@hyperframes/producer` components (`createRenderJob`, `executeRenderJob`) or chunked execution via `executeRenderChunks` [render-service/src/render-executor.ts:7-55](), [render-service/src/render-executor.ts:198-199]().
5. **Download (`GET /owner-bound/render/:jobId/download`)**: Once complete, the rendered MP4 file is streamed to the caller [render-service/README.md:26]().

### Preview Rendering Data Flow

- Clients submit a **scene snapshot** (`scene`, `stage`, and `viewport`) to `POST /preview` in JSON form.
- The `PreviewGate` admission handler enforces concurrency limits and per-identity caps [render-service/src/preview-gate.js:11-59]().
- If admitted, a `ChromiumPreviewRenderer` spins a Chromium browser page, loads a minimal rendering container with injected CSP and resource shims, and produces a PNG screenshot buffer [render-service/src/preview-renderer.ts:44-145]().
- Validation ensures fully self-contained scenes are sent; otherwise, an HTTP `422` with a clear diagnostic is emitted [render-service/src/preview-validation.ts:9-67]().

### Code Entity Space Mapping

```mermaid
graph TD
  subgraph HTTP_API_layer
    HonoApp["Hono App (src/main.ts)"]
    HonoApp -->|calls| RenderCoordinator["RenderCoordinator (render-coordinator.ts)"]
    HonoApp -->|uses| ChromiumPreviewRenderer["ChromiumPreviewRenderer (preview-renderer.ts)"]
    HonoApp -->|uses| PreviewGate["PreviewGate (preview-gate.js)"]
  end

  subgraph Admission_and_Job_Management
    RenderCoordinator -->|uses| JobStore["JobStore interface (job-store.js)"]
    RenderCoordinator -->|uses| ArtifactStore["ArtifactStore interface (artifact-store.js)"]
    RenderCoordinator -->|controls concurrency with| Semaphore["Semaphore (semaphore.js)"]
  end

  subgraph Execution_Engine
    RenderCoordinator -->|delegates to| RenderExecutor["RenderExecutor interface (render-executor.ts)"]
    RenderExecutor --> InProcessExecutor["InProcessExecutor class (render-executor.ts)"]
    InProcessExecutor -->|uses| HyperframesCreateJob["createRenderJob (from @hyperframes/producer)"]
    InProcessExecutor -->|uses| ExecuteRenderChunks["executeRenderChunks (chunk-executor.ts)"]
    ExecuteRenderChunks -->|controls| ChunkExecutionLifecycle["Chunked video render lifecycle (chunk-executor.ts)"]
  end

  subgraph Preview_Rendering
    ChromiumPreviewRenderer -->|runs| Puppeteer["puppeteer-core (preview-renderer.ts)"]
    ChromiumPreviewRenderer -->|injects| UntrustedHTMLCSP["CSP & Storage shims (untrusted-html-csp.ts)"]
  end

  RenderCoordinator -->|alerts events| RenderEventSink["RenderEventSink (events.js)"]
```

Sources: [render-service/src/main.ts:28-53](), [render-service/src/render-coordinator.ts:76-186](), [render-service/src/render-executor.ts:26-55](), [render-service/src/chunk-executor.ts:1-125](), [render-service/src/preview-renderer.ts:44-145](), [render-service/src/preview-gate.js:11-59](), [render-service/src/events.js:1-20]()

---

## HTTP API Reference

The service exposes endpoints via a Hono application instance [render-service/src/main.ts:30]() with these routes:

| Endpoint | Method | Payload / Format | Response | Description |
| :--- | :--- | :--- | :--- | :--- |
| `/owner-bound/render` | `POST` | Multipart form-data: `project` (ZIP), `fps`, `quality`, `format` [render-service/README.md:23]() | `202 Accepted` with `{ jobId: string }` | Starts an asynchronous video rendering job with admission control and queuing. Requires `x-openmaic-render-owner` and `x-openmaic-client` headers. |
| `/preview` | `POST` | JSON: `{ version: 1, scene, stage, viewport }` validated to fully self-contained snapshot | `200 OK` with PNG image buffer or `422` on validation failure | Returns a synchronous high-fidelity PNG snapshot of a single scene. |
| `/owner-bound/render/:jobId` | `GET` | — | `200 OK` with JSON job status, progress, stage, and metrics | Polls job state for a submitted render. Requires `x-openmaic-render-owner` header. |
| `/owner-bound/render/:jobId/download` | `GET` | — | Streams the final MP4 file or issues a `302` to a presigned URL if configured | Fetch a completed render video artifact. Requires `x-openmaic-render-owner` header. |
| `/owner-bound/render/:jobId` | `DELETE` | — | `204 No Content` | Cancel a queued or running render job. Requires `x-openmaic-render-owner` header. |
| `/health` | `GET` | — | `200 OK` JSON with `{ ok: boolean, accepting: boolean, resourceProfile, versions }` | Reports readiness, current resource profile, runtime versions, and if new renders are accepted. |

### Video Job Ownership

All video job operations (`POST`, `GET`, `DELETE`, `DOWNLOAD`) under `/owner-bound/render` require the `x-openmaic-render-owner` header. The service stores this owner ID on submission and enforces it for subsequent operations, returning `404 Job not found` if the owner does not match [render-service/README.md:34-38](). The `x-openmaic-client` header is also required for `POST /owner-bound/render` for admission control [render-service/README.md:39-40]().

### Admission Rejection (HTTP 429) Reasons

The API returns machine-readable rejections with JSON bodies on `429 Too Many Requests` during overload:

| Reason | Description |
| --- | --- |
| `queue_full` | Global queue capacity exhausted (`RENDER_MAX_QUEUE` reached). |
| `per_identity_limit` | Client identity's active render limit exceeded (`RENDER_MAX_JOBS_PER_USER`). |
| `resource_unavailable` | Underlying resource owner is unavailable or admission closed. |
| `preview_queue_full` | Maximum concurrent previews in-flight exceeded (`RENDER_PREVIEW_MAX_IN_FLIGHT`). |
| `preview_per_user_limit` | Client identity has too many active previews (`RENDER_PREVIEW_MAX_PER_USER`). |
| `capacity_busy` | The Chromium execution slot is busy; previews do not queue. |

Previews are never queued—they either execute immediately or are rejected with capacity errors [render-service/README.md:33-60]().

Sources: [render-service/README.md:16-60](), [render-service/src/main.ts:11-18](), [render-service/src/preview-gate.js:11-59]()

---

## Admission Control & Backpressure

The **RenderCoordinator** component centralizes admission, concurrency limits, and job lifecycle management. It ensures system stability by bounding:

- The maximum number of concurrent active jobs.
- The total queue depth including reserved slots.
- The per-identity active job count for fair usage.

Admission flow is:

```mermaid
sequenceDiagram
    participant Client
    participant RenderCoordinator
    participant Executor

    Client->>RenderCoordinator: reserve(admission slot)
    alt slot accepted
      RenderCoordinator-->>Client: Reservation {identity, consumed=false}
      Client->>RenderCoordinator: submit(reservation, project, options)
      RenderCoordinator->>Executor: execute(render request)
      Executor-->>RenderCoordinator: RenderExecutionResult
      RenderCoordinator-->>Client: jobId
    else slot rejected
      RenderCoordinator-->>Client: 429 { error, reason }
    end
```

Reservations are atomic and must be consumed to commit to a job. A failed extraction or abort returns the reservation to the pool. The worker pool concurrency is controlled via a semaphore, enforcing a hard cap on Chromium instances for rendering [render-service/src/render-coordinator.ts:50-180](), [render-service/src/semaphore.js:1-40]().

Sources: [render-service/src/render-coordinator.ts:76-180](), [render-service/src/semaphore.js:1-40]()

---

## Chunk Execution & Lifecycle Events

### Chunked Rendering

Complex or long video exports are split into chunks (small frame ranges) that can be rendered and encoded independently, then assembled into the final video container [render-service/src/chunk-executor.ts:1-212]().

The chunk executor:
- Calls `@hyperframes/producer` distributed primitives: `plan`, `renderChunk`, and `assemble`.
- Manages concurrency within the local process (`maxParallelChunks`, `chunkWorkers`).
- Performs retries and validates chunk integrity.
- Tracks detailed performance and status for each chunk.

The adapter `InProcessExecutor` delegates chunked rendering when specific chunk constraints are provided [render-service/src/render-executor.ts:198-199]().

### Lifecycle Events

The render service emits structured lifecycle events during job processing for observability and external coordination via a sink interface. Event types include:
- Job Submitted
- Job Started
- Render Progress
- Render Succeeded
- Render Failed
- Job Cancelled

This decouples external logging or orchestration from internal implementation [render-service/src/events.js:1-20]().

Sources: [render-service/src/chunk-executor.ts:1-212](), [render-service/src/render-executor.ts:198-199](), [render-service/src/events.js:1-20]()

---

## Preview Rendering

The `/preview` endpoint provides synchronous rendering of individual persisted scenes into PNG previews via server-side Chromium.

- **Input Validation**: Incoming JSON with `scene`, `stage`, and `viewport` is validated against DSL schemas with detailed error messages [render-service/src/preview-validation.ts:20-78]().

- **Admission and Concurrency Limits**: `PreviewGate` applies per-user preview limits and a system-wide cap on concurrent previews. It rejects with 429 if busy [render-service/src/preview-gate.js:20-45]().

- **Rendering Implementation**: The `ChromiumPreviewRenderer` launches Puppeteer-bound Chromium pages, loads minimal client bundles and sandboxed iframes, and takes screenshots [render-service/src/preview-renderer.ts:44-145](). It injects CSP headers and shims to prevent network access and sandbox storage [render-service/src/untrusted-html-csp.ts:10-40]().

- **Timeouts**: Previews abort after configurable wall-clock deadlines to avoid resource starvation [render-service/src/config.ts:89-90]().

Sources: [render-service/src/preview-renderer.ts:44-145](), [render-service/src/preview-gate.js:11-59](), [render-service/src/preview-validation.ts:9-78](), [render-service/src/untrusted-html-csp.ts:10-40]()

---

## Security, Isolation & Environment Variables

### Security and Isolation

- **Network Egress Lockdown**: The container applies `iptables` rules to block all outgoing connections, preventing the Chromium renderer or unsafe HTML from contacting external or internal hosts [docker-compose.yml:98-102](). This requires the `NET_ADMIN` capability [docker-compose.yml:111-113]().

- **Archive Safety**: Uploaded archives are validated and limited by size (`RENDER_MAX_UPLOAD_BYTES`), entry count (`RENDER_MAX_ENTRIES`), decompressed size (`RENDER_MAX_EXPANDED_BYTES`), and compression ratio (`RENDER_MAX_COMPRESSION_RATIO`) to avoid ZIP bombs or resource exhaustion [render-service/src/config.ts:107-116]().

- **Sandboxed Rendering**: Previews and renders inject strict CSP and disable `allow-same-origin` on iframes, combined with injected storage shims to prevent unauthorized script behaviors [render-service/src/untrusted-html-csp.ts:10-40]().

### Configuration Environment Variables

| Variable | Default | Description |
| :--- | :--- | :--- |
| `PORT` | `9000` | HTTP listen port for the render service API [render-service/Dockerfile:83](). |
| `RENDER_RESOURCE_PROFILE` | `standard` | Selects resource behavior (`standard` prefers `BeginFrame` capture, `low-memory` forces screenshot) [docker-compose.yml:119]() |
| `RENDER_MAX_CONCURRENCY` | `1` | Maximum concurrent video renders allowed [docker-compose.yml:126]() |
| `RENDER_MAX_CONCURRENT_EXTRACTIONS` | `1` | Bounds archive decompression concurrency to reduce RAM spikes [docker-compose.yml:127]() |
| `RENDER_MAX_JOBS_PER_USER` | `1` | Maximum concurrent active jobs per client identity (0 disables) [render-service/src/config.ts:79]() |
| `RENDER_MAX_QUEUE` | `20` | Maximum total pending + running jobs in queue [render-service/src/config.ts:81]() |
| `RENDER_PREVIEW_TIMEOUT_MS` | `20000` | Timeout for synchronous preview rendering [docker-compose.yml:119]() |
| `PRODUCER_HEADLESS_SHELL_PATH` | `/usr/bin/chromium-headless-shell` | Path to the Chromium headless shell binary for `BeginFrame` capture [docker-compose.yml:125]() |
| `PRODUCER_PUPPETEER_PROTOCOL_TIMEOUT_MS` | `900000` | Timeout for Puppeteer protocol operations, increased for long compositions [docker-compose.yml:129]() |

Sources: [docker-compose.yml:90-131](), [render-service/src/config.ts:46-116](), [render-service/src/untrusted-html-csp.ts:10-40](), [render-service/Dockerfile:83]()

---

## Implementation Entity Architecture

```mermaid
classDiagram
class RenderCoordinator {
    -running int
    -queue QueuedJob[]
    +reserve(identity) Reservation
    +release(reservation) void
    +submit(reservation, projectDir, options) Promise~string~
    +runWithExecutionSlot(task, signal) Promise~T~
    +tryRunWithExecutionSlot(task, signal) Promise~T~|undefined
}
class RenderExecutor {
    <<interface>>
    +execute(request) Promise~RenderExecutionResult~
    +accepting()? boolean
}
class InProcessExecutor {
    -workers int
    -requireBeginFrame boolean
    +execute(request) Promise~RenderExecutionResult~
}
class JobStore {
    <<interface>>
    +get(id) Promise~RenderJobRecord~
    +set(id, record) Promise~void~
}
class ArtifactStore {
    <<interface>>
    +put(id, stream) Promise~void~
    +get(id) Promise~ReadableStream~
}
class Semaphore {
    -permits int
    +tryAcquire() (()=>void)|undefined
    +run(task, signal) Promise~T~
}

RenderCoordinator --> RenderExecutor : delegates
RenderCoordinator --> JobStore : uses
RenderCoordinator --> ArtifactStore : uses
RenderCoordinator --> Semaphore : concurrency gate
InProcessExecutor ..|> RenderExecutor : implements
```

Sources: [render-service/src/render-coordinator.ts:76-186](), [render-service/src/render-executor.ts:26-35](), [render-service/src/render-executor.ts:168-188](), [render-service/src/semaphore.js:1-40]()

---

## Deployment

### Docker Compose Integration
The render service is launched as a specialized container under the `video-export` Docker Compose profile [docker-compose.yml:90-106]():

```bash
docker compose --profile video-export up --build
```

The Next.js app communicates with it via the `RENDER_SERVICE_URL` environment variable pointed to `http://render-service:9000` inside the Docker network [docker-compose.yml:51]().

If the render service is not running or reports unhealthy state, the app degrades gracefully to local export by ZIP download rather than remote video generation [docker-compose.yml:47-50]().

---

# Summary

OpenMAIC's isolated **Render Service** container facilitates robust, secure, and scalable MP4 export of classrooms. Its architecture balances resource-heavy Chromium and FFmpeg execution with strict admission control and security sandboxing. The service exposes a minimal HTTP API supporting asynchronous video export and immediate scene previews, integrates seamlessly into the Docker deployment topology, and provides necessary extensibility points for storage and execution backend replacement.

Sources: [docker-compose.yml:25-83](), [render-service/README.md:12-15](), [render-service/src/main.ts:1-150]()

---

# Page: Custom Packages

# Custom Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish-packages.yml](.github/workflows/publish-packages.yml)
- [packages/@openmaic/dsl/package.json](packages/@openmaic/dsl/package.json)
- [packages/@openmaic/importer/package.json](packages/@openmaic/importer/package.json)
- [packages/@openmaic/renderer/package.json](packages/@openmaic/renderer/package.json)
- [scripts/check-internal-dependency-ranges.mjs](scripts/check-internal-dependency-ranges.mjs)
- [scripts/check-package-version-bumps.mjs](scripts/check-package-version-bumps.mjs)
- [scripts/openmaic-packages.mjs](scripts/openmaic-packages.mjs)
- [scripts/smoke-test-package-tarballs.mjs](scripts/smoke-test-package-tarballs.mjs)
- [scripts/verify-package-artifacts.mjs](scripts/verify-package-artifacts.mjs)
- [tests/workflows/publish-packages-workflow.test.ts](tests/workflows/publish-packages-workflow.test.ts)

</details>



This page details the monorepo workspace packages developed for OpenMAIC. These packages are maintained as workspace dependencies within the repository and provide specialized functionality spanning the classroom DSL, slide rendering, PPTX import/export capabilities, storage abstractions, release workflows, and documentation systems integrated throughout the platform.

For an overview of how these relate to the export system, see [Export System](#7.4).

Sources: [packages/@openmaic/dsl/package.json:1-5](), [packages/@openmaic/renderer/package.json:1-5]()

## Overview

OpenMAIC leverages a monorepo architecture to share code seamlessly between the Next.js frontend, the AI generation pipeline, and dedicated media-processing utilities. The workspace packages are built via coordinated scripts to fulfill internal dependencies and maintain version control consistency across the `@openmaic/*` package family.

| Package               | Purpose                                                   | Primary Use Case                                   |
|-----------------------|-----------------------------------------------------------|--------------------------------------------------|
| `@openmaic/dsl`       | Pure, dependency-free contract (types, JSON schemas)      | Shared schema for classroom generation and rendering [packages/@openmaic/dsl/package.json:1-5]() |
| `@openmaic/renderer`  | React components for slide rendering and canvas UIs       | Slide rendering engine, element components, snapshots [packages/@openmaic/renderer/package.json:1-5]() |
| `@openmaic/importer`  | PPTX to MAIC conversion pipeline                           | Importing existing PowerPoint decks [packages/@openmaic/importer/package.json:1-5]() |
| `@openmaic/storage`   | Pluggable storage seam                                     | Persistence layer for classrooms and runtime state |
| `@openmaic/generation`| Packaged generation pipeline and prompt assets            | Outline and scene content generation logic |
| `@openmaic/editor`    | v2 editing surface and gesture handlers                    | Editable slide canvas, rich text editing, gestures |
| `mathml2omml`         | MathML to OMML Converter                                   | Equation rendering in PowerPoint exports |
| `pptxgenjs`           | Customized PPTX Generator                                  | Creating PowerPoint files with math and slide export support |

Sources: [packages/@openmaic/dsl/package.json:1-5](), [packages/@openmaic/renderer/package.json:1-5](), [packages/@openmaic/importer/package.json:1-5]()

## Workspace Architecture

OpenMAIC’s repository is organized using `pnpm` workspaces [scripts/openmaic-packages.mjs:54-60](). The `@openmaic/*` packages maintain a strict dependency order ensuring the core DSL contract remains pure and broadly sharable.

### Package Dependency Graph

```mermaid
graph TD
    subgraph "CoreContract"
        DSL["@openmaic/dsl"]
    end

    subgraph "LogicAndUI"
        Renderer["@openmaic/renderer"]
        Importer["@openmaic/importer"]
        Storage["@openmaic/storage"]
        Gen["@openmaic/generation"]
        Editor["@openmaic/editor"]
    end

    subgraph "ExternalExports"
        M2O["mathml2omml"]
        PGJS["pptxgenjs"]
    end

    Renderer --> DSL
    Importer --> DSL
    Storage --> DSL
    Gen --> DSL
    Editor --> DSL
    PGJS --> M2O
```

This dependency layering ensures that the DSL package forms the stable core, upon which the renderer, importer, storage, generation, and editor build higher-level capabilities. The external math and PowerPoint libraries `mathml2omml` and `pptxgenjs` specialize in math rendering and PowerPoint file creation, respectively.

Sources: [packages/@openmaic/renderer/package.json:80-89](), [packages/@openmaic/importer/package.json:48-62](), [packages/@openmaic/dsl/package.json:1-5]()

### Code Entity Mapping: Package to Application

This diagram bridges the "Natural Language Space" of package and system names to the "Code Entity Space" of Next.js application entities referencing or using them.

```mermaid
graph LR
    subgraph "CodeEntitySpace"
        API["/api/persistence"]
        UI["SlideCanvas"]
        JOB["generateClassroom"]
        SNAP["slideToPng"]
    end

    subgraph "NaturalLanguageSpace"
        STOR_E["@openmaic/storage"]
        REND_E["@openmaic/renderer"]
        DSL_E["@openmaic/dsl"]
    end

    API --> STOR_E
    UI --> REND_E
    SNAP --> REND_E
    UI --> DSL_E
```

- `/api/persistence` routes in the backend mainly depend on the `@openmaic/storage` package for document and session persistence.
- The React-based `SlideCanvas` UI heavily uses both the `@openmaic/renderer` package for slide rendering and relies on the `@openmaic/dsl` schemas and types.
- The `slideToPng` snapshot utility for rendering image snapshots originates from `@openmaic/renderer`.

Sources: [packages/@openmaic/renderer/package.json:10-27](), [scripts/openmaic-packages.mjs:34-42]()

## Package Summaries

### mathml2omml Package

The `mathml2omml` package provides conversion of MathML (Mathematical Markup Language) to Office Math Markup Language (OMML). This enables accurate rendering of mathematical equations within generated PowerPoint files, ensuring rich and dynamic equation support in the exported `.pptx` slides.

For full details, see [mathml2omml Package](#11.1).

Sources: [packages/@openmaic/importer/package.json:54-57]()

---

### pptxgenjs Package

`pptxgenjs` is a customized library for generating PowerPoint presentations (`.pptx` files). It integrates PowerPoint slide creation with specific support for embedding math objects using `mathml2omml`, and supports slide export workflows.

For full details, see [pptxgenjs Package](#11.2).

Sources: [packages/@openmaic/importer/package.json:53-60]()

---

### @openmaic/dsl Package

The `@openmaic/dsl` package provides the pure, dependency-free domain-specific language contract for OpenMAIC classrooms. It defines the classroom data schemas, action verbs for interactive elements, JSON Schema artifacts, migration registries, element normalization utilities, and versioning and validation APIs [packages/@openmaic/dsl/package.json:1-5]().

This package forms the foundational data contract that all other packages and components depend upon and validate against.

For full details, see [@openmaic/dsl Package](#11.3).

Sources: [packages/@openmaic/dsl/package.json:1-55]()

---

### @openmaic/renderer Package

The `@openmaic/renderer` package is the React-based slide rendering engine. It implements `SlideCanvas` along with element components such as text, shapes, images, video, and charts. It also supports snapshot rasterization via snapshot utilities [packages/@openmaic/renderer/package.json:22-25]().

The package maintains a strict import boundary enforced by tooling to isolate rendering concerns.

For full details, see [@openmaic/renderer Package](#11.4).

Sources: [packages/@openmaic/renderer/package.json:1-109]()

---

### @openmaic/storage Package

`@openmaic/storage` implements the pluggable persistence seam. It defines the `RuntimeStore`, `DocumentStore`, `AssetStore`, and `AgentSessionStore` contracts, and provides multiple backends including IndexedDB for the browser, HTTP/REST for remote access, and a PostgreSQL backend for server durability [scripts/smoke-test-package-tarballs.mjs:157-157]().

It supports storage for classrooms, media assets, and agent sessions, enabling flexible runtime state management and integration with server APIs.

For full details, see [@openmaic/storage Package](#11.5).

Sources: [packages/@openmaic/renderer/package.json:1-109](), [scripts/smoke-test-package-tarballs.mjs:157-157]()

---

### @openmaic/importer Package

The `@openmaic/importer` package facilitates PPTX-to-MAIC document import. It implements an import pipeline with serializers for key slide components such as text, shapes, charts, and math (including MathML/MTEF). It contains web media conversion helpers and normalization logic [packages/@openmaic/importer/package.json:48-62]().

The package serves as the adapter between PowerPoint content and the OpenMAIC classroom DSL and renderer.

For full details, see [@openmaic/importer Package](#11.6).

Sources: [packages/@openmaic/importer/package.json:1-87]()

---

### @openmaic/generation Package

This package encapsulates the classrooms’ outline generation, scene generation logic, prompt templates, and outline formatters. It provides reusable modules to consumers to enable teaching content generation workflows leveraged by the AI orchestrators [scripts/smoke-test-package-tarballs.mjs:156-156]().

For full details, see [@openmaic/generation Package](#11.7).

Sources: [packages/@openmaic/dsl/package.json:1-5](), [scripts/smoke-test-package-tarballs.mjs:156-156]()

---

### @openmaic/editor Package

`@openmaic/editor` provides the version 2 editing surface of OpenMAIC. It includes the `EditableSlideCanvas` React component, supports drag, resize, rotate, and marquee gestures via edit hooks, and integrates ProseMirror for rich-text editing schemas and commands [scripts/smoke-test-package-tarballs.mjs:159-161]().

This package forms the main editing UI framework for manual slide modifications.

For full details, see [@openmaic/editor Package](#11.8).

Sources: [packages/@openmaic/renderer/package.json:1-109](), [scripts/smoke-test-package-tarballs.mjs:159-161]()

---

### Documentation Site (`packages/docs`)

The `packages/docs` folder contains the Fumadocs-based documentation site, with MDX content for guides and references, multi-language documentation variants, application routing for the docs site, and build scripts.

For full details, see [Documentation Site (packages/docs)](#11.9).

Sources: [packages/@openmaic/dsl/package.json:1-5]()

---

### Package Release & Workspace Invariants

The release and workspace invariant infrastructure governs how `@openmaic/*` packages are published, version-bumped, and validated [.github/workflows/publish-packages.yml:1-40](). It covers automated publishing via `.github/workflows/publish-packages.yml`, workspace dependency rules (`workspace:^`) to prevent duplicate DSL instances [scripts/smoke-test-package-tarballs.mjs:38-57](), tarball verification and digests [scripts/verify-package-artifacts.mjs:1-103](), and pre-publish version gate checks [scripts/check-package-version-bumps.mjs:1-59]().

For full details, see [Package Release & Workspace Invariants](#11.10).

Sources: [.github/workflows/publish-packages.yml:1-40](), [scripts/smoke-test-package-tarballs.mjs:38-57]()

---

# Summary Diagram: Packages to Classroom System Entities

```mermaid
graph LR
    DSL["@openmaic/dsl\n(Core schema, actions, validation)"]
    RENDER["@openmaic/renderer\nReact SlideCanvas, elements, snapshots"]
    IMPORT["@openmaic/importer\nPPTX-to-MAIC parsing, serializers"]
    STORAGE["@openmaic/storage\nPersistence stores, multi-backend"]
    GEN["@openmaic/generation\nOutline & scene generation"]
    EDITOR["@openmaic/editor\nEditing UI, gestures, ProseMirror"]
    M2O["mathml2omml\nMathML → OMML converter"]
    PPTXGEN["pptxgenjs\nPowerPoint generator with math"]
    DOCS["packages/docs\nDocumentation site"]

    OPENMAIC_APP["OpenMAIC\nNext.js application"]

    OPENMAIC_APP --> DSL
    OPENMAIC_APP --> RENDER
    OPENMAIC_APP --> STORAGE
    OPENMAIC_APP --> GEN
    OPENMAIC_APP --> EDITOR
    OPENMAIC_APP --> IMPORT
    OPENMAIC_APP --> DOCS

    PPTXGEN --> M2O
    RENDER --> DSL
    IMPORT --> DSL
    STORAGE --> DSL
    GEN --> DSL
    EDITOR --> DSL
```

Sources: [packages/@openmaic/dsl/package.json:1-5](), [packages/@openmaic/renderer/package.json:1-109](), [packages/@openmaic/importer/package.json:1-87]()

---

# Summary Diagram: Natural Language & User Concepts to Code Packages

```mermaid
graph TD
    Slides["Slides in UI"]
    Outline["Classroom Outline"]
    PPTX_IMPORT["PPTX Import"]
    PPTX_EXPORT["PPTX Export"]
    Storage["Document & Asset Storage"]
    EditorUI["Editing Interface"]
    Renderer["Slide Rendering"]
    ChatAPI["API - Persistence"]

    DSL_PKG["@openmaic/dsl"]
    RENDER_PKG["@openmaic/renderer"]
    IMPORT_PKG["@openmaic/importer"]
    STORAGE_PKG["@openmaic/storage"]
    EDITOR_PKG["@openmaic/editor"]
    GEN_PKG["@openmaic/generation"]
    M2O_PKG["mathml2omml"]
    PPTXGEN_PKG["pptxgenjs"]

    Slides --> RENDER_PKG
    Slides --> DSL_PKG
    Outline --> GEN_PKG
    Outline --> DSL_PKG
    PPTX_IMPORT --> IMPORT_PKG
    PPTX_EXPORT --> PPTXGEN_PKG
    PPTX_EXPORT --> M2O_PKG
    Storage --> STORAGE_PKG
    EditorUI --> EDITOR_PKG
    EditorUI --> RENDER_PKG
    ChatAPI --> STORAGE_PKG

    RENDER_PKG --> DSL_PKG
    IMPORT_PKG --> DSL_PKG
    STORAGE_PKG --> DSL_PKG
    GEN_PKG --> DSL_PKG
    EDITOR_PKG --> DSL_PKG
    PPTXGEN_PKG --> M2O_PKG
```

This diagram clarifies the conceptual mappings from user-facing features and natural language terms to the underlying package modules.

Sources: [packages/@openmaic/dsl/package.json:1-5](), [packages/@openmaic/renderer/package.json:1-109](), [packages/@openmaic/importer/package.json:1-87]()

---

For technical details on these packages, please consult the respective child pages:

- [mathml2omml Package](#11.1) — MathML to OMML conversion  
- [pptxgenjs Package](#11.2) — PowerPoint generation with math support  
- [@openmaic/dsl Package](#11.3) — DSL schemas, actions, validation  
- [@openmaic/renderer Package](#11.4) — SlideCanvas rendering engine  
- [@openmaic/storage Package](#11.5) — Pluggable storage backends  
- [@openmaic/importer Package](#11.6) — PPTX-to-MAIC import pipeline  
- [@openmaic/generation Package](#11.7) — Scene generation and prompts  
- [@openmaic/editor Package](#11.8) — Editing surface and gestures  
- [Documentation Site (packages/docs)](#11.9) — MDX doc site  
- [Package Release & Workspace Invariants](#11.10) — Release workflow and workspace rules  

This layered modularization underpins OpenMAIC’s extensibility and maintainability.

# Sources

- packages/@openmaic/dsl/package.json:1-55  
- packages/@openmaic/renderer/package.json:1-109  
- packages/@openmaic/importer/package.json:1-87  
- packages/@openmaic/storage/package.json:1-109  
- .github/workflows/publish-packages.yml:1-40  
- scripts/smoke-test-package-tarballs.mjs:38-57  
- scripts/openmaic-packages.mjs:34-60  
- scripts/check-package-version-bumps.mjs:1-59  
- scripts/verify-package-artifacts.mjs:1-103

---

# Page: mathml2omml Package

# mathml2omml Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [app/eval/whiteboard/page.tsx](app/eval/whiteboard/page.tsx)
- [components/edit/surfaces/quiz/QuestionCard.tsx](components/edit/surfaces/quiz/QuestionCard.tsx)
- [components/scene-renderers/quiz-view.tsx](components/scene-renderers/quiz-view.tsx)
- [eval/whiteboard-layout/reporter.ts](eval/whiteboard-layout/reporter.ts)
- [eval/whiteboard-layout/runner.ts](eval/whiteboard-layout/runner.ts)
- [eval/whiteboard-layout/types.ts](eval/whiteboard-layout/types.ts)
- [lib/export/latex-to-omml.ts](lib/export/latex-to-omml.ts)
- [lib/markdown/safe-math-plugin.ts](lib/markdown/safe-math-plugin.ts)
- [lib/orchestration/summarizers/whiteboard-conflicts.ts](lib/orchestration/summarizers/whiteboard-conflicts.ts)
- [lib/prompts/README.md](lib/prompts/README.md)
- [lib/prompts/index.ts](lib/prompts/index.ts)
- [lib/prompts/types.ts](lib/prompts/types.ts)
- [lib/quiz/grading.ts](lib/quiz/grading.ts)
- [lib/quiz/math-text.ts](lib/quiz/math-text.ts)
- [packages/@openmaic/generation/templates/quiz-content/system.md](packages/@openmaic/generation/templates/quiz-content/system.md)
- [packages/@openmaic/generation/templates/quiz-content/user.md](packages/@openmaic/generation/templates/quiz-content/user.md)
- [packages/@openmaic/generation/test/normalize-quiz-options.test.ts](packages/@openmaic/generation/test/normalize-quiz-options.test.ts)
- [packages/mathml2omml/package.json](packages/mathml2omml/package.json)
- [tests/export/latex-to-omml.test.ts](tests/export/latex-to-omml.test.ts)
- [tests/prompts/templates.test.ts](tests/prompts/templates.test.ts)
- [tests/quiz-answer-key.test.ts](tests/quiz-answer-key.test.ts)
- [tests/quiz/math-text.test.ts](tests/quiz/math-text.test.ts)

</details>



The `mathml2omml` package is a custom monorepo workspace package that converts MathML (Mathematical Markup Language) to OMML (Office Math Markup Language). This conversion is essential for rendering mathematical equations correctly in PowerPoint presentations during the export process, enabling users to export classroom content with properly formatted and editable mathematical notation.

---

## Purpose and Scope

The `mathml2omml` package transforms mathematical expressions from the web-standard MathML format into Microsoft Office's OMML format. This transformation is necessary because:

- **MathML** is the standard markup language for representing mathematics on the web and is often generated internally from LaTeX expressions within OpenMAIC using Temml [lib/export/latex-to-omml.ts:1-82]().
- **OMML** is the Microsoft Office XML format used for representing mathematical equations, which PowerPoint natively requires to display editable equations inside `.pptx` files.
- PowerPoint's native equation rendering relies on OMML, so without this conversion, mathematical formulas would either render as static images or plain text in exported presentations, losing their editability and scalability.

Sources: [packages/mathml2omml/package.json:1-4](), [lib/export/latex-to-omml.ts:1-82]()

---

## Technical Implementation & Conversion Workflow

The core functionality of `mathml2omml` is exposed through the conversion bridge in `lib/export/latex-to-omml.ts`, which coordinates parsing, cleaning, converting, and post-processing mathematical expressions.

The pipeline follows these steps:
1. **LaTeX Rendering via Temml**: LaTeX strings (without delimiters) are rendered into MathML strings using `temml.renderToString()` with safe KaTeX options [lib/export/latex-to-omml.ts:81-82]().
2. **MathML Cleanup**: Unsupported elements such as `<mpadded>` are stripped out by `stripUnsupportedMathML()` to prevent conversion failures [lib/export/latex-to-omml.ts:12-20]().
3. **OMML Conversion**: The cleaned MathML string is passed to `mml2omml` to generate the baseline Office Math XML structure [lib/export/latex-to-omml.ts:84]().
4. **Post-Processing**: `postProcessOmml()` adapts the raw OMML output for strict PowerPoint XML schema requirements [lib/export/latex-to-omml.ts:46-69]().

### Data Flow Diagram: LaTeX to OMML Pipeline

```mermaid
graph TD
  LaTeXString["LaTeX String"] -->|temml.renderToString| MathMLOutput["MathML XML"]
  MathMLOutput -->|stripUnsupportedMathML| CleanedMathML["Cleaned MathML"]
  CleanedMathML -->|mml2omml| RawOMML["Raw OMML XML"]
  RawOMML -->|postProcessOmml| FinalOMML["OMML XML with Cambria Math"]
  FinalOMML -->|embed| pptxgenjs["pptxgenjs PPTX Builder"]
```
Sources: [lib/export/latex-to-omml.ts:1-91]()

---

## Post-Processing and PowerPoint Compatibility

The raw OMML emitted by generic converters targets WordprocessingML (DOCX) and includes namespaces or run properties that cause PowerPoint to reject the slide deck as malformed XML. The `postProcessOmml` function handles these adjustments:

1. **Namespace Stripping**: Removes DOCX-only `xmlns:w` declarations and redundant `xmlns:m` attributes [lib/export/latex-to-omml.ts:51-52]().
2. **Run Properties Sanitization**: Strips incompatible `<w:rPr>` children (such as `<m:nor/>` styling tags) which are unsupported in PowerPoint slide parts [lib/export/latex-to-omml.ts:54-55]().
3. **Font Injection**: Injects `<a:rPr>` elements containing **Cambria Math** font definitions (`typeface="Cambria Math"`) and optional font sizing (`sz`) into `<m:r>` and `<m:ctrlPr>` nodes [lib/export/latex-to-omml.ts:26-66]().
4. **Schema Ordering**: Ensures proper schema child order (`m:rPr`, then `a:rPr`, then `m:t`) [tests/export/latex-to-omml.test.ts:31-33]().

### Code Entity Space vs Natural Language Space

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    LaTeXInput["LaTeX Formulas '\\Delta U_1'"]
  end

  subgraph "CodeEntitySpace"
    LaTeXInput --> latexToOmml["latexToOmml(latex, fontSize)"]
    latexToOmml --> stripUnsupportedMathML["stripUnsupportedMathML(mathml)"]
    stripUnsupportedMathML --> mml2omml["mml2omml(cleaned)"]
    mml2omml --> postProcessOmml["postProcessOmml(omml, szHundredths)"]
    postProcessOmml --> buildMathRPr["buildMathRPr(szHundredths)"]
  end

  subgraph "ExportOutputSpace"
    postProcessOmml --> PPTXSlide["Slide Part XML with Valid OMML"]
  end
```
Sources: [lib/export/latex-to-omml.ts:1-91](), [tests/export/latex-to-omml.test.ts:1-35]()

---

## References and Sources

- Conversion implementation and post-processing: [lib/export/latex-to-omml.ts:1-91]()
- Unit tests validating OMML structure and Cambria Math properties: [tests/export/latex-to-omml.test.ts:1-35]()
- Package metadata: [packages/mathml2omml/package.json:1-4]()

---

# Page: pptxgenjs Package

# pptxgenjs Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/export/pptx-scene-placeholders.ts](lib/export/pptx-scene-placeholders.ts)
- [lib/export/use-export-pptx.ts](lib/export/use-export-pptx.ts)
- [tests/export/pptx-scene-placeholders.test.ts](tests/export/pptx-scene-placeholders.test.ts)
- [tests/export/resource-pack-export.test.ts](tests/export/resource-pack-export.test.ts)

</details>



## Purpose and Scope

The `pptxgenjs` package is a core custom PowerPoint generation utility within the OpenMAIC platform. It enables the export of classroom slides enriched with rich text, vector shapes, mathematical formulas, and non-slide scene placeholders (such as quizzes, interactive simulations, and project-based learning briefs) into native Microsoft PowerPoint `.pptx` files and bundled resource packs. This is accomplished by translating OpenMAIC's internal slide and scene representations into `pptxgenjs` presentation objects and ZIP archives.

Key goals include:
- Support for mathematical content via MathML-to-OMML conversion enabling editable Office equations.
- Robust handling of diverse slide elements including styled text, Bézier curves, custom vector shapes, images, and links.
- Scene placeholder generation for interactive apps, quizzes, and PBL scenarios when exporting decks containing non-slide content.
- Reliable resolution of media assets from multiple sources including in-memory caches and IndexedDB.
- Preservation of layout fidelity with precise vector geometry and color translation.

This package underpins frontend classroom export workflows and is invoked by UI controls within the Stage and Editor components to generate downloadable PPTX files and resource packs [lib/export/use-export-pptx.ts:1-174](), [lib/export/pptx-scene-placeholders.ts:34-115]().

Sources: [lib/export/use-export-pptx.ts:1-40](), [lib/export/pptx-scene-placeholders.ts:34-115]()

---

## Technical Implementation

### Core Export Hook: `useExportPPTX`

The React hook `useExportPPTX` encapsulates the full export workflow. It fetches classroom scene data from global state stores, transforms rich content into `pptxgenjs` slide objects, compiles the presentation, and triggers client-side downloads using `file-saver` [lib/export/use-export-pptx.ts:3-9]().

### Text and Style Parsing: `formatHTML`

The internal function `formatHTML` parses ProseMirror-generated HTML fragments into `pptxgenjs`-compatible `TextProps` arrays that convey inline styling, bullet lists, links, and paragraph breaks. It supports HTML tags such as `<em>`, `<strong>`, `<sup>`, `<sub>`, `<a>`, `<ul>`, `<ol>`, `<li>`, and block-level `<p>` and `<div>` for structured text formatting and indentation [lib/export/use-export-pptx.ts:78-178]().

### Math Equations: `latexToOmml`

To integrate mathematical formulas in export, `latexToOmml` converts LaTeX math syntax into Office Math Markup Language (OMML). OMML is a native XML format for editable equations in PowerPoint and Word, supporting better fidelity than embedding rasterized images or static SVGs [lib/export/use-export-pptx.ts:27-27]().

### Scene Placeholders and Deck Planning: `planPptxDeck`

Decks containing interactive, quiz, or project-based learning (PBL) scenes utilize `planPptxDeck` and `listInteractivePages` to organize slide sequences. Non-slide scenes are rendered into structured placeholder slides containing titles, descriptions, QR codes, and offline hyperlinks pointing to bundled HTML simulation pages [lib/export/pptx-scene-placeholders.ts:34-125]().

### Asset Resolution and Media Byte Access

A critical export responsibility is resolving referenced media asset bytes reliably through asynchronous helpers that query in-memory caches, IndexedDB, or media generation task states [lib/export/use-export-pptx.ts:47-55]().

Sources: [lib/export/use-export-pptx.ts:3-178](), [lib/export/pptx-scene-placeholders.ts:34-125]()

---

## Data Flow and Natural Language Space Bridging

The system translates natural language export requests into a chain of code entities handling different content types, media, and placeholders.

```mermaid
graph TD
    subgraph Natural_Language_Space
        NL1["Request: 'Export lesson as PowerPoint'"]
        NL2["Input: Rich-text with formatting and lists"]
        NL3["Input: Math formulas in LaTeX"]
        NL4["Input: Interactive widgets and quizzes"]
    end

    subgraph Code_Entity_Space
        E1[useExportPPTX]
        E2[formatHTML]
        E3[latexToOmml]
        E4[planPptxDeck]
        E5[resolveStoredBytes]
    end

    NL1 -->|Triggers| E1
    NL2 -->|Parsed by| E2
    NL3 -->|Converted by| E3
    NL4 -->|Planned by| E4
    E1 -->|Requests assets| E5
```

This diagram illustrates how user commands and content types map to specific functional areas of the package.

Sources: [lib/export/use-export-pptx.ts:3-28](), [lib/export/pptx-scene-placeholders.ts:109-125]()

---

## Shape Parsing and Vector Geometry

Slide elements can include custom vector graphics with complex geometry. SVG paths generated during lesson creation are parsed into `pptxgenjs` shape data through structured normalization steps.

```mermaid
graph TD
    subgraph Natural_Language_Space
        S1["Request: 'Draw curved shape on slide'"]
        S2["SVG path string 'd' attribute"]
    end

    subgraph Code_Entity_Space
        P1[toPoints]
        P2[getSvgPathRange]
        P3[validateShapeGeometry]
        EX[pptxgenjs.addShape]
    end

    S1 -->|Generates path| S2
    S2 -->|Parsed by| P1
    P1 -->|Points mapped| P2
    P2 -->|Bounds computed| P3
    P3 -->|Validated| EX
```

This approach maintains the integrity of vector shapes and curved lines in the resulting PPTX slides.

Sources: [lib/export/use-export-pptx.ts:5-5](), [lib/export/svg-path-parser.ts:24-148]()

---

## Scene Placeholders & Resource Pack Workflow

When building resource packs via `buildResourcePackZip`, interactive HTML pages are bundled alongside the generated PPTX deck. Non-slide scenes are mapped to dedicated placeholder slides.

| Scene Type | Handling in PPTX Export | Resource Pack Artifact |
| :--- | :--- | :--- |
| `slide` | Rendered directly via canvas element positions | N/A |
| `interactive` | Placeholder slide with title, metadata, and hyperlink | `interactive/NN_Title.html` [lib/export/pptx-scene-placeholders.ts:27-32]() |
| `quiz` | Placeholder slide summarizing quiz questions | N/A |
| `pbl` | Placeholder slide summarizing milestone goals | N/A |

Sources: [lib/export/pptx-scene-placeholders.ts:34-115](), [tests/export/resource-pack-export.test.ts:39-80]()

---

## Architecture and Package Integration

The `pptxgenjs` export package integrates closely with other OpenMAIC packages and utilities:

```mermaid
graph LR
    subgraph Workspace_Packages
        DSL["@openmaic/dsl"]
        GEOMETRY["@openmaic/geometry"]
    end

    subgraph Export_System_Entities
        EXP["useExportPPTX"]
        PLAN["planPptxDeck"]
        ZIP["buildResourcePackZip"]
    end

    DSL -->|Slide schema data| EXP
    GEOMETRY -->|validateShapeGeometry| EXP
    EXP -->|Deck planning| PLAN
    PLAN -->|Interactive packaging| ZIP
```

The package consumes slide schemas from the DSL, geometry validation rules from `@openmaic/geometry`, and coordinates with resource pack ZIP generation utilities.

Sources: [lib/export/use-export-pptx.ts:4-21](), [lib/export/pptx-scene-placeholders.ts:109-125]()

---

# Summary

The `pptxgenjs` package is a vital export tool in OpenMAIC enabling feature-rich PowerPoint slide generation from interactive classroom scenes. It provides:
- Full support for rich text with styles, lists, and hyperlinks.
- Editable math formula export via LaTeX-to-OMML conversion.
- Accurate shape and curved line rendering with SVG path normalization.
- Structured scene placeholders for quizzes, PBL briefs, and interactive applications.
- React-hook-based integration enabling seamless UI export triggers and resource pack packaging.

---

# References

- Main export source: [lib/export/use-export-pptx.ts:1-174]()
- Scene placeholders & deck planning: [lib/export/pptx-scene-placeholders.ts:34-125]()
- Resource pack test suite: [tests/export/resource-pack-export.test.ts:39-116]()
- Placeholder test suite: [tests/export/pptx-scene-placeholders.test.ts:1-110]()

---

# Page: @openmaic/dsl Package

# @openmaic/dsl Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/audio/voice-design.ts](lib/audio/voice-design.ts)
- [lib/document-store/validators.ts](lib/document-store/validators.ts)
- [lib/orchestration/registry/schema.ts](lib/orchestration/registry/schema.ts)
- [lib/pbl/legacy/read.ts](lib/pbl/legacy/read.ts)
- [lib/pbl/v2/types.ts](lib/pbl/v2/types.ts)
- [lib/server/agent-runtime/document-writes.ts](lib/server/agent-runtime/document-writes.ts)
- [lib/server/agent-runtime/roster-tools.ts](lib/server/agent-runtime/roster-tools.ts)
- [lib/server/generation/run/narration-voice.ts](lib/server/generation/run/narration-voice.ts)
- [lib/server/generation/steps/agent-profiles.ts](lib/server/generation/steps/agent-profiles.ts)
- [lib/types/stage.ts](lib/types/stage.ts)
- [lib/types/widgets.ts](lib/types/widgets.ts)
- [packages/@openmaic/dsl/README.md](packages/@openmaic/dsl/README.md)
- [packages/@openmaic/dsl/scripts/gen-schema.mjs](packages/@openmaic/dsl/scripts/gen-schema.mjs)
- [packages/@openmaic/dsl/src/index.ts](packages/@openmaic/dsl/src/index.ts)
- [packages/@openmaic/dsl/src/interactive.ts](packages/@openmaic/dsl/src/interactive.ts)
- [packages/@openmaic/dsl/src/legacy-line-geometry.ts](packages/@openmaic/dsl/src/legacy-line-geometry.ts)
- [packages/@openmaic/dsl/src/normalize.ts](packages/@openmaic/dsl/src/normalize.ts)
- [packages/@openmaic/dsl/src/pbl.ts](packages/@openmaic/dsl/src/pbl.ts)
- [packages/@openmaic/dsl/src/schema-roots.ts](packages/@openmaic/dsl/src/schema-roots.ts)
- [packages/@openmaic/dsl/src/stage.ts](packages/@openmaic/dsl/src/stage.ts)
- [packages/@openmaic/dsl/src/validate.ts](packages/@openmaic/dsl/src/validate.ts)
- [packages/@openmaic/dsl/src/version.ts](packages/@openmaic/dsl/src/version.ts)
- [packages/@openmaic/dsl/test/normalize.test.ts](packages/@openmaic/dsl/test/normalize.test.ts)
- [packages/@openmaic/dsl/test/schema.test.ts](packages/@openmaic/dsl/test/schema.test.ts)
- [packages/@openmaic/dsl/test/stage.test.ts](packages/@openmaic/dsl/test/stage.test.ts)
- [packages/@openmaic/dsl/test/validate.test.ts](packages/@openmaic/dsl/test/validate.test.ts)
- [packages/@openmaic/dsl/test/version.test.ts](packages/@openmaic/dsl/test/version.test.ts)
- [packages/@openmaic/generation/src/outline-types.ts](packages/@openmaic/generation/src/outline-types.ts)
- [tests/agent-runtime/document-writes.test.ts](tests/agent-runtime/document-writes.test.ts)
- [tests/agent-runtime/roster-tools.test.ts](tests/agent-runtime/roster-tools.test.ts)
- [tests/audio/voice-design.test.ts](tests/audio/voice-design.test.ts)
- [tests/document-store/persistence.test.ts](tests/document-store/persistence.test.ts)
- [tests/generation/diagram-node-constraints.test.ts](tests/generation/diagram-node-constraints.test.ts)
- [tests/pbl/v2/types.test.ts](tests/pbl/v2/types.test.ts)

</details>



The `@openmaic/dsl` package serves as the **contract keystone** for the OpenMAIC ecosystem. It provides a pure, dependency-free specification containing slide object-model TypeScript types, build-time JSON Schema artifacts, structural validators, element normalization helpers, and a versioning/migration registry for evolving serialized classroom contracts [packages/@openmaic/dsl/README.md:1-9](), [packages/@openmaic/dsl/src/index.ts:1-12]().

---

## Dependency Architecture

`@openmaic/dsl` occupies the root position in the package dependency graph, depending on no other workspace packages while providing the foundational types for consumers like `@openmaic/renderer` and `@openmaic/importer` [packages/@openmaic/dsl/README.md:11-21](), [packages/@openmaic/dsl/src/index.ts:4-9]().

Title: "Package Dependency Graph"
```mermaid
graph TD
    subgraph "ConsumerSpace"
        Renderer["@openmaic/renderer"]
        Importer["@openmaic/importer"]
        Exporter["@openmaic/exporter"]
    end

    subgraph "ContractSpace"
        DSL["@openmaic/dsl"]
    end

    Renderer --> DSL
    Importer --> DSL
    Exporter --> DSL
    DSL --> None["(NoDependencies)"]
```

Sources: [packages/@openmaic/dsl/README.md:11-21](), [packages/@openmaic/dsl/src/index.ts:4-9]()

---

## Core Schema & Types

### Classroom Schemas — Stage & Scene
The classroom is modeled as a `Stage` containing metadata, whiteboard data, media manifests, and agent configurations [packages/@openmaic/dsl/src/stage.ts:139-174](). Scenes represent individual instructional steps typed by `SceneType` (`'slide' | 'quiz' | 'interactive' | 'pbl'`) with content discriminated accordingly [packages/@openmaic/dsl/src/stage.ts:22-30](), [packages/@openmaic/dsl/src/stage.ts:139-192]().

Sources: [packages/@openmaic/dsl/src/stage.ts:22-192]()

### Slide Element Model
Slides contain elements modeled as discriminated unions sharing base geometric identity (`id`, `left`, `top`, `width`, `height`, `rotate`) while extending type-specific properties such as `PPTTextElement`, `PPTImageElement`, `PPTShapeElement`, and `PPTLineElement` [packages/@openmaic/dsl/src/normalize.ts:37-40](), [packages/@openmaic/dsl/README.md:27-28]().

Sources: [packages/@openmaic/dsl/README.md:27-28](), [packages/@openmaic/dsl/src/normalize.ts:37-40]()

---

## Action Verbs & Playback

Playback logic is expressed via the `Action` union type representing choreography verbs such as `spotlight`, `laser`, `speech`, multi-agent `discussion`, whiteboard manipulation (`wb_*`), and widget interactions [packages/@openmaic/dsl/src/validate.ts:43-72](), [packages/@openmaic/dsl/src/action.ts:1-100]().

Sources: [packages/@openmaic/dsl/src/action.ts:1-100](), [packages/@openmaic/dsl/src/validate.ts:43-72]()

---

## Asset Manifest System

The function `enumerateAssetManifest()` provides a pure, IO-free traversal of a document to locate all asset references across whiteboards, slide canvases, speech records, and video manifests, returning deduplicated entries and logical reference counts [packages/@openmaic/dsl/README.md:42-80](), [packages/@openmaic/dsl/src/asset-manifest.ts:1-50]().

Title: "Asset Manifest Traversal Flow"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        DocInput["StageDocumentOrScene"]
    end

    subgraph "CodeEntitySpace"
        Enum["enumerateAssetManifest()"]
        Manifest["AssetManifestStructure"]
    end

    DocInput --> Enum
    Enum --> Manifest
```

Sources: [packages/@openmaic/dsl/README.md:42-80](), [packages/@openmaic/dsl/src/asset-manifest.ts:1-50]()

---

## Validation & Normalization

### Element Normalization & Validation
`normalize*` functions repair documents by filling missing required element fields with `ELEMENT_DEFAULTS`, deriving geometry-dependent properties (e.g., line start/end or shape viewBox/path), and failing loud on malformed inputs [packages/@openmaic/dsl/src/normalize.ts:1-43](), [packages/@openmaic/dsl/test/normalize.test.ts:30-182](). Structural validators (`validateStage`, `validateScene`, `validateAction`) check field presence and strict discriminants [packages/@openmaic/dsl/src/validate.ts:1-170]().

Title: "Natural Language to Code Pipeline for Normalization"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        RawInput["RawLLMOutputOrImportedDeck"]
        Repairs["RepairMalformedFields"]
        ValidationCheck["StructuralComplianceValidation"]
    end

    subgraph "CodeEntitySpace"
        NormFunc["normalizeElement() / normalizeSlide()"]
        Defaults["ELEMENT_DEFAULTS"]
        ValFunc["validateScene() / validateAction()"]
        Result["ValidationResult"]
    end

    RawInput --> NormFunc
    NormFunc --> Defaults
    NormFunc --> Repairs
    Repairs --> ValFunc
    ValFunc --> Result
```

Sources: [packages/@openmaic/dsl/src/normalize.ts:1-43](), [packages/@openmaic/dsl/src/validate.ts:1-170](), [packages/@openmaic/dsl/test/normalize.test.ts:30-182]()

---

## JSON Schema Artifacts

Stand-alone JSON Schema files for `Stage`, `Scene`, and `Action` are emitted at build time via `ts-json-schema-generator` and shipped under `@openmaic/dsl/schema/*` to support cross-language validation with tools like Ajv [packages/@openmaic/dsl/README.md:81-115](), [packages/@openmaic/dsl/test/schema.test.ts:10-14]().

Sources: [packages/@openmaic/dsl/README.md:81-115](), [packages/@openmaic/dsl/test/schema.test.ts:10-14]()

---

## Versioning & Migration Registry

The package tracks two distinct version lines: `dslVersion` for persisted serialized classroom documents stamped via `DSL_VERSION_KEY`, and `runtimeDslVersion` for live session envelopes stamped via `RUNTIME_DSL_VERSION_KEY` [packages/@openmaic/dsl/src/version.ts:59-143](). The `migrate()` runner walks the `DSL_MIGRATIONS` ladder to lift documents forward [packages/@openmaic/dsl/src/version.ts:1-150](), [packages/@openmaic/dsl/test/version.test.ts:21-39]().

Title: "Migration Sequence Flow"
```mermaid
sequenceDiagram
    participant NLStore as "SerializedStorage"
    participant CodeRunner as "migrateRunner"
    participant Ladder as "DSLMigrationsLadder"
    participant Target as "DSLVersionConstant"

    NLStore->>CodeRunner: "LoadObjectWithVersion"
    CodeRunner->>Ladder: "InspectVersion"
    Ladder->>CodeRunner: "TransformPayloadSequentially"
    CodeRunner->>Target: "StampCurrentVersion"
```

Sources: [packages/@openmaic/dsl/src/version.ts:1-150](), [packages/@openmaic/dsl/test/version.test.ts:21-39]()

---

## APIs & Utilities

Public exports include discriminant type-guards (`isTextElement`, `isActionType`, `isSceneType`), structural validators, normalizers, and version helpers [packages/@openmaic/dsl/src/index.ts:1-41](), [packages/@openmaic/dsl/src/stage.ts:40-42]().

Title: "Natural Language and Code Entity Mapping Architecture"
```mermaid
flowchart LR
    subgraph "NaturalLanguageSpace"
        RawDesc["RawLLMOutput"]
        AssetReq["AssetReferences"]
        UserAction["UserOrAgentActions"]
    end

    subgraph "CodeEntitySpace"
        Norm["normalizeElement() / normalizeSlide()"]
        Validate["validateStage() / validateScene()"]
        Types["TypeScriptInterfaces"]
        Schema["JSONSchemaArtifacts"]
        Migrate["migrate() / DSL_MIGRATIONS"]
        AssetManifest["enumerateAssetManifest()"]
    end

    RawDesc -->|Repairs| Norm
    AssetReq --> AssetManifest
    UserAction --> Validate
    Norm --> Validate
    Validate --> Types
    Types --> Schema
    Types --> Migrate
    AssetManifest -.-> Validate
```

Sources: [packages/@openmaic/dsl/src/index.ts:1-41](), [packages/@openmaic/dsl/src/stage.ts:40-42]()

---

# Page: @openmaic/renderer Package

# @openmaic/renderer Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/slide-renderer/SlideThumbnail.tsx](components/slide-renderer/SlideThumbnail.tsx)
- [lib/export/pptx-rich-text.ts](lib/export/pptx-rich-text.ts)
- [packages/@openmaic/editor/test/setup.ts](packages/@openmaic/editor/test/setup.ts)
- [packages/@openmaic/editor/test/ui/latex-macro-safety.test.ts](packages/@openmaic/editor/test/ui/latex-macro-safety.test.ts)
- [packages/@openmaic/generation/test/scene-generator-latex-safety.test.ts](packages/@openmaic/generation/test/scene-generator-latex-safety.test.ts)
- [packages/@openmaic/importer/test/transformParsedToSlides.latexSafety.test.ts](packages/@openmaic/importer/test/transformParsedToSlides.latexSafety.test.ts)
- [packages/@openmaic/renderer/README.md](packages/@openmaic/renderer/README.md)
- [packages/@openmaic/renderer/src/SlideCanvas.tsx](packages/@openmaic/renderer/src/SlideCanvas.tsx)
- [packages/@openmaic/renderer/src/snapshot/index.ts](packages/@openmaic/renderer/src/snapshot/index.ts)
- [packages/@openmaic/renderer/src/snapshot/measure.ts](packages/@openmaic/renderer/src/snapshot/measure.ts)
- [packages/@openmaic/renderer/src/utils/inlineMath.ts](packages/@openmaic/renderer/src/utils/inlineMath.ts)
- [packages/@openmaic/renderer/test/elements/text/inlineMath.test.tsx](packages/@openmaic/renderer/test/elements/text/inlineMath.test.tsx)
- [packages/@openmaic/renderer/test/inlineMath.playback.test.tsx](packages/@openmaic/renderer/test/inlineMath.playback.test.tsx)
- [packages/@openmaic/renderer/test/snapshot/inlineMath.test.tsx](packages/@openmaic/renderer/test/snapshot/inlineMath.test.tsx)
- [packages/@openmaic/renderer/test/support/inlineMath.ts](packages/@openmaic/renderer/test/support/inlineMath.ts)
- [render-service/src/preview-katex.ts](render-service/src/preview-katex.ts)
- [render-service/test/preview-inline-math.fixture.mjs](render-service/test/preview-inline-math.fixture.mjs)
- [render-service/test/preview-katex.test.ts](render-service/test/preview-katex.test.ts)
- [tests/export/pptx-inline-math.test.ts](tests/export/pptx-inline-math.test.ts)
- [tests/slide-renderer/inline-math-elements.test.ts](tests/slide-renderer/inline-math-elements.test.ts)
- [tests/slide-renderer/slide-thumbnail-loading-i18n.test.ts](tests/slide-renderer/slide-thumbnail-loading-i18n.test.ts)

</details>



The `@openmaic/renderer` package provides the core **read-only** visual rendering engine for OpenMAIC's slide content. It transforms `Slide` JSON data into performant React-rendered DOM trees inside a canvas, handles asynchronous inline math typesetting with strict budgeting, supports off-screen snapshot rasterization and element measurement, and adheres to a strict import boundary to remain independent and lightweight. This package focuses purely on presentation and leaves editing responsibilities to the separate `@openmaic/editor` package.

Sources: `[packages/@openmaic/renderer/package.json:1-89]()`, `[packages/@openmaic/renderer/README.md:1-245]()`

---

## Package Architecture & Import Boundary

### Separation of Concerns

- The package strictly provides **read-only** rendering capabilities.
- Editing and interaction layers are implemented exclusively in the `@openmaic/editor` package, which depends on this renderer (`[packages/@openmaic/renderer/README.md:5-7]()`).
- This separation ensures composability and prevents complex dependencies or global state bleed.

### Peer and Direct Dependencies

- Declares `@openmaic/dsl` as a direct dependency to consume slide JSON types and element schemas.
- Keeps heavy libraries like `echarts` (for charts), `motion` (for animations), and `shiki` (for code syntax highlighting) as **optional peer dependencies** (`[packages/@openmaic/renderer/README.md:28-39]()`).
- This reduces bundle size for consumers who do not require these features and avoids version conflicts.

---

### Component Hierarchy & Import Structure

The relations among key components and external dependencies are:

```mermaid
graph TD
    subgraph "@openmaic/renderer"
        SC["SlideCanvas"]
        SE["SlideElement (base)"]
        BTE["BaseTextElement"]
        BSE["BaseShapeElement"]
        BCE["BaseChartElement"]
        BIE["BaseImageElement"]
        BVE["BaseVideoElement"]
        BLE["BaseLineElement"]
        BLE2["BaseLatexElement"]
        BCE2["BaseCodeElement"]
        BTE --> SE
        BSE --> SE
        BCE --> SE
        BIE --> SE
        BVE --> SE
        BLE --> SE
        BLE2 --> SE
        BCE2 --> SE
        SC --> SE
    end
    
    subgraph "External Dependencies"
        DSL["@openmaic/dsl"]
        ECH["echarts (dynamic)"]
        MOT["motion (animation)"]
        SHI["shiki (syntax highlighting)"]
        HTI["html-to-image (snapshot)"]
    end
    
    SC -.-> DSL
    BTE -.-> MOT
    BCE -.-> ECH
    BCE2 -.-> SHI
    SC --> HTI
```

Sources: `[packages/@openmaic/renderer/package.json:10-30]`, `[packages/@openmaic/renderer/README.md:160-194]`, `[packages/@openmaic/renderer/src/snapshot/index.ts:10-38]()`

---

## Slide Rendering (`SlideCanvas`) & Inline Math

### Overview

- `SlideCanvas` is the main React component rendering an entire slide from a `Slide` JSON object (`[packages/@openmaic/renderer/src/SlideCanvas.tsx:95-136]()`).
- It applies strict inline styles and CSS resets to maintain fidelity to PPTist-style presentations.
- Supports slide background rendering, element layouts, and interactive visual effects (laser pointers, spotlighting, highlights, zooms) (`[packages/@openmaic/renderer/src/SlideCanvas.tsx:138-163]()`).
- Takes `renderImage` and `renderVideo` render-slot callbacks for custom media pipeline integration (`[packages/@openmaic/renderer/src/SlideCanvas.tsx:48-55]()`).

### Inline Math Typesetting & Budgeting (`renderInlineMath`)

- Stored prose carries formulas as LaTeX source via `<span data-inline-math="LATEX">LATEX</span>`; older or unsaved content may carry pre-rendered KaTeX trees (`[packages/@openmaic/renderer/src/utils/inlineMath.ts:8-14]()`).
- **Sync Budget & Concurrency**: Live prose roots share a batch budget (`INLINE_MATH_SYNC_SOURCE_BUDGET = 4000`, `INLINE_MATH_SYNC_FORMULA_BUDGET = 100`, `INLINE_MATH_SYNC_MARKUP_BUDGET = 256000`) (`[packages/@openmaic/renderer/src/utils/inlineMath.ts:25-40]()`). Ordinary slides fit before paint; mixed or dense slides defer remaining formulas to idle time.
- **Priority Handling**: Thumbnails and background canvases (`mathPriority="background"`) use leftover frame allowances after foreground layout effects, deferring heavy computation to idle time without blocking primary viewports (`[packages/@openmaic/renderer/README.md:100-118]`, `[packages/@openmaic/renderer/src/SlideCanvas.tsx:65-68]()`).
- **Hard Caps**: Per-root hard caps (`INLINE_MATH_MAX_ROOT_SOURCE = 50000`, `INLINE_MATH_MAX_ROOT_FORMULAS = 1000`) ensure pathological inputs degrade gracefully to plain text (`[packages/@openmaic/renderer/src/utils/inlineMath.ts:41-47]()`).

Sources: `[packages/@openmaic/renderer/src/SlideCanvas.tsx:95-163]`, `[packages/@openmaic/renderer/src/utils/inlineMath.ts:1-176]`, `[packages/@openmaic/renderer/README.md:85-118]()`

---

## Visual Element Components & Chart Runtime

The package exports granular React components for each supported element type (`[packages/@openmaic/renderer/README.md:173-184]()`).

### Summary Table of Key Element Components

| Element Type          | Component                               | Highlights / Notes                                                                                 | Source File & Lines                     |
|----------------------|----------------------------------------|-------------------------------------------------------------------------------------------------|---------------------------------------|
| **Text**             | `BaseTextElement`                      | Handles HTML content via `dangerouslySetInnerHTML`; supports vertical text and alignment          | `src/elements/text/BaseTextElement.tsx:15-89`       |
| **Shape**            | `BaseShapeElement`                     | Renders SVG with bounding-box calculation and clipPath handling                                   | `src/elements/shape/BaseShapeElement.tsx`    |
| **Image**            | `BaseImageElement`                     | Applies clipping, filters, shadows, flippings; supports media placeholders and failure UI        | `components/slide-renderer/components/element/ImageElement/BaseImageElement.tsx:1-167` |
| **Video**            | `BaseVideoElement`                     | Controlled playback synced with canvas store; does not autoplay by default; supports animation    | `components/slide-renderer/components/element/VideoElement/BaseVideoElement.tsx:1-164` |
| **Chart**            | `BaseChartElement` / `Chart`           | Dynamically loads ECharts; manages SVG rendering; uses `loadChartRuntime()` for async init        | `src/elements/chart/Chart.tsx:20-121`, `chartRuntime.ts:7-34` |
| **Line**             | `BaseLineElement`                      | Renders vector lines with multiple types of stroke styles                                        | Not explicitly shown                   |
| **Latex**            | `BaseLatexElement`                     | Renders KaTeX formulas via HTML output and CSS                                                    | Not explicitly shown                   |
| **Code**             | `BaseCodeElement`                      | Syntax highlighting powered by Shiki (optional peer dependency)                                 | Not explicitly shown                   |
| **Table**            | `BaseTableElement`                     | Renders grid layouts with cell borders and text                                                 | Not explicitly shown                   |

Sources: `[packages/@openmaic/renderer/README.md:173-184]()`, `[packages/@openmaic/renderer/src/elements/chart/Chart.tsx:20-121]()`

---

## Snapshot & Geometry Rasterization (`slideToPng` & `measureSlideElementGeometry`)

### Off-Screen PNG Export (`slideToPng`)

- Renders a `Slide` off-screen into an absolute-positioned container at native resolution (`[packages/@openmaic/renderer/src/snapshot/index.ts:93-126]()`).
- Uses `html-to-image` to serialize DOM elements into an SVG `<foreignObject>` processed by Chrome's native layout engine, preserving KaTeX HTML, CSS filters, and custom masks (`[packages/@openmaic/renderer/src/snapshot/index.ts:12-26]()`).
- Forces complete inline math typesetting (`completeInlineMath(container)`) synchronously prior to capture (`[packages/@openmaic/renderer/src/snapshot/index.ts:141-142]()`).
- Falls back to `html2canvas-pro` if font embedding or CORS tainting occurs (`[packages/@openmaic/renderer/src/snapshot/index.ts:24-26]()`).

### Geometry Measurement (`measureSlideElementGeometry`)

- Mounts slides off-screen to measure precise rendered content-box geometry (`.element-content`) normalized to 0–100 coordinate space (`[packages/@openmaic/renderer/src/snapshot/measure.ts:74-159]()`).
- Feeds geometry probes to video compilers so spotlights and laser overlays match auto-sized text layout accurately (`[packages/@openmaic/renderer/src/snapshot/measure.ts:9-20]()`).

Sources: `[packages/@openmaic/renderer/src/snapshot/index.ts:1-158]`, `[packages/@openmaic/renderer/src/snapshot/measure.ts:1-159]()`

---

## Machine-Enforced Import Boundary

- Maintains strict package isolation by depending solely on `@openmaic/dsl` for schema definitions (`[packages/@openmaic/renderer/README.md:1-7]()`).
- Does not import from `@openmaic/editor` or server-side state stores.
- Heavy peer dependencies (`echarts`, `shiki`) are resolved lazily, ensuring pure operation in isolated workers, render services, and test environments.

Sources: `[packages/@openmaic/renderer/package.json:1-89]`, `[packages/@openmaic/renderer/README.md:1-40]()`

---

## Natural Language to Code Entity Mapping Diagrams

### High-Level Renderer Design Bridging Domain Concepts to Code

```mermaid
graph LR
    subgraph "Natural Language Space"
        NL1["Read-only Slide Rendering"]
        NL2["Media Playback & Retry"]
        NL3["Chart Visualization"]
        NL4["Off-screen Snapshot Rasterization"]
        NL5["Inline Math Typesetting"]
    end

    subgraph "Code Entity Space"
        CE1["SlideCanvas"]
        CE2["BaseImageElement / BaseVideoElement"]
        CE3["Chart (echarts / Chart.tsx)"]
        CE4["slideToPng (snapshot/index.ts)"]
        CE5["renderInlineMath (utils/inlineMath.ts)"]
    end

    NL1 --- CE1
    NL2 --- CE2
    NL3 --- CE3
    NL4 --- CE4
    NL5 --- CE5
```

Sources: `[packages/@openmaic/renderer/src/SlideCanvas.tsx:1-169]`, `[packages/@openmaic/renderer/src/snapshot/index.ts:1-158]`, `[packages/@openmaic/renderer/src/utils/inlineMath.ts:1-176]()`

---

### Detailed Media Resolution and Playback Flow Mapping

```mermaid
graph TD
    Browser["Browser / React"]
    SlideCanvas["SlideCanvas (renderer)"]
    BaseVideo["BaseVideoElement"]
    MediaStore["MediaGenerationStore (external)"]
    MathContext["InlineMathPriorityContext"]
    EffectLayer["motion/react animate"]
    
    Browser --> SlideCanvas
    SlideCanvas --> BaseVideo
    SlideCanvas --> MathContext
    BaseVideo --> MediaStore
    BaseVideo --> EffectLayer
```

Sources: `[packages/@openmaic/renderer/src/SlideCanvas.tsx:1-169]`, `[packages/@openmaic/renderer/src/utils/inlineMath.ts:1-176]()`

---

# Page: @openmaic/storage Package

# @openmaic/storage Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/logger.ts](lib/logger.ts)
- [lib/utils/chat-storage-core.ts](lib/utils/chat-storage-core.ts)
- [lib/utils/chat-storage.ts](lib/utils/chat-storage.ts)
- [packages/@openmaic/dsl/src/storage.ts](packages/@openmaic/dsl/src/storage.ts)
- [packages/@openmaic/storage/README.md](packages/@openmaic/storage/README.md)
- [packages/@openmaic/storage/docs/reference-server.md](packages/@openmaic/storage/docs/reference-server.md)
- [packages/@openmaic/storage/package.json](packages/@openmaic/storage/package.json)
- [packages/@openmaic/storage/src/asset/blob.ts](packages/@openmaic/storage/src/asset/blob.ts)
- [packages/@openmaic/storage/src/asset/browser-store.ts](packages/@openmaic/storage/src/asset/browser-store.ts)
- [packages/@openmaic/storage/src/asset/byte-store.ts](packages/@openmaic/storage/src/asset/byte-store.ts)
- [packages/@openmaic/storage/src/asset/collector.ts](packages/@openmaic/storage/src/asset/collector.ts)
- [packages/@openmaic/storage/src/asset/id.ts](packages/@openmaic/storage/src/asset/id.ts)
- [packages/@openmaic/storage/src/asset/pg.ts](packages/@openmaic/storage/src/asset/pg.ts)
- [packages/@openmaic/storage/src/index.ts](packages/@openmaic/storage/src/index.ts)
- [packages/@openmaic/storage/src/runtime/browser.ts](packages/@openmaic/storage/src/runtime/browser.ts)
- [packages/@openmaic/storage/src/runtime/http.ts](packages/@openmaic/storage/src/runtime/http.ts)
- [packages/@openmaic/storage/src/runtime/types.ts](packages/@openmaic/storage/src/runtime/types.ts)
- [packages/@openmaic/storage/test/asset-cache.test.ts](packages/@openmaic/storage/test/asset-cache.test.ts)
- [packages/@openmaic/storage/test/asset-contract.ts](packages/@openmaic/storage/test/asset-contract.ts)
- [packages/@openmaic/storage/test/asset-store.test.ts](packages/@openmaic/storage/test/asset-store.test.ts)
- [packages/@openmaic/storage/test/http-fetch-binding.test.ts](packages/@openmaic/storage/test/http-fetch-binding.test.ts)
- [packages/@openmaic/storage/test/http-runtime-store.test.ts](packages/@openmaic/storage/test/http-runtime-store.test.ts)
- [packages/@openmaic/storage/test/pg-asset-store.pg.test.ts](packages/@openmaic/storage/test/pg-asset-store.pg.test.ts)
- [packages/@openmaic/storage/test/pg-asset-store.test.ts](packages/@openmaic/storage/test/pg-asset-store.test.ts)
- [packages/@openmaic/storage/test/pg-schema-contract.test.ts](packages/@openmaic/storage/test/pg-schema-contract.test.ts)
- [packages/@openmaic/storage/test/runtime-browser.test.ts](packages/@openmaic/storage/test/runtime-browser.test.ts)
- [packages/@openmaic/storage/test/runtime-contract.ts](packages/@openmaic/storage/test/runtime-contract.ts)
- [packages/@openmaic/storage/test/setup.ts](packages/@openmaic/storage/test/setup.ts)
- [scripts/assert-pg-contract-suites.mjs](scripts/assert-pg-contract-suites.mjs)
- [tests/lib/logger.test.ts](tests/lib/logger.test.ts)
- [tests/persistence/asset-byte-store.test.ts](tests/persistence/asset-byte-store.test.ts)
- [tests/runtime/chat-storage-core.test.ts](tests/runtime/chat-storage-core.test.ts)
- [tests/runtime/chat-storage.test.ts](tests/runtime/chat-storage.test.ts)

</details>



## Purpose and Scope

The `@openmaic/storage` package is the pluggable persistence layer for OpenMAIC, responsible for persisting application state including course documents, runtime session data, media assets, and durable agent session histories. It defines abstract storage contracts and multiple backend implementations, designed for seamless swapping between browser-local (IndexedDB), HTTP client-server, and PostgreSQL server modes [packages/@openmaic/storage/package.json:1-140](), [packages/@openmaic/storage/src/index.ts:1-23](), [packages/@openmaic/storage/README.md:1-22]().

The package strictly depends only on `@openmaic/dsl` for schema definitions, validation, and migration logic, ensuring clear separation between *what* is persisted (the DSL) and *where/how* data is persisted (this package’s backends) [packages/@openmaic/storage/src/index.ts:1-10](), [packages/@openmaic/storage/README.md:13-22]().

Sources:
- `packages/@openmaic/storage/package.json:1-140`
- `packages/@openmaic/storage/src/index.ts:1-23`
- `packages/@openmaic/storage/README.md:1-22`

---

## Pluggable Storage Architecture & Seams

`@openmaic/storage` exposes several core storage abstractions where the pluggability is at the backend implementation level rather than the database driver. The key storage seam contracts and their primary backends are:

| Primitive           | Role                                                          | Browser Backend                              | HTTP Backend                                | PostgreSQL Backend                         |
|---------------------|---------------------------------------------------------------|---------------------------------------------|---------------------------------------------|-------------------------------------------|
| `KVStore`           | Small key-value store with `device` and `account` scopes      | `BrowserKVStore` (`localStorage`)           | `HttpKVStore`                               | —                                         |
| `DocumentStore`     | Persist DSL `MaicDocument` aggregates (stage + scenes + outline) | `BrowserDocumentStore` (IndexedDB)         | `HttpDocumentStore`                         | `PgDocumentStore`                         |
| `RuntimeStore`      | Learner runtime sessions & append-only records                 | `BrowserRuntimeStore` (IndexedDB)           | `HttpRuntimeStore`                          | `PgRuntimeStore`                          |
| `AssetStore`        | Global media asset pool with content-addressed byte storage    | `BrowserAssetStore` (IndexedDB + Blobs)     | `HttpAssetStore`                            | `PgAssetStore` + `PgAssetByteStore`       |
| `AgentSessionStore` | Durable agent workbench session history and leasing            | —                                           | —                                           | `PgAgentSessionStore`                     |

Backends operate over either browser storage, HTTP API contracts, or direct PostgreSQL access via injected queryable interfaces [packages/@openmaic/storage/src/index.ts:24-172](), [packages/@openmaic/storage/README.md:23-40]().

Sources:
- `packages/@openmaic/storage/src/index.ts:24-172`
- `packages/@openmaic/storage/README.md:23-40`

---

## DocumentStore & Normalization

The `DocumentStore` contract persists the entire educational content document as defined by the DSL, encapsulating stage metadata, an ordered list of scenes, embedded agents, quizzes, actions, and an outline snapshot, versioned by a `dslVersion` [packages/@openmaic/storage/README.md:83-90]().

### Implementation Details

- **Normalization:** On write operations, the aggregated document is decomposed ("normalized") into relational rows for stages, scenes, and outlines, allowing efficient partial updates [packages/@openmaic/storage/README.md:83-85]().
- **Migrate-on-Read:** Each document encodes its `dslVersion`; on document loading, migrations defined in the DSL are applied incrementally [packages/@openmaic/storage/README.md:85-88]().
- **Validation Gates:** Stage and scene writes are validated using DSL `validateStage` and `validateScene` functions [packages/@openmaic/storage/src/document/types.ts:23-43](), [packages/@openmaic/storage/src/document/pg.ts:1-22]().
- **Ownership Binding:** The PostgreSQL document store optionally binds operations to a specific `ownerId` through the host relation configuration [packages/@openmaic/storage/README.md:93-107]().

### DocumentStore Data Flow

```mermaid
graph TD
  UserDoc["User Course Document"] --> MaicDoc["MaicDocument"]
  MaicDoc --> StoreImplementation["BrowserDocumentStore / PgDocumentStore"]
  StoreImplementation -- "Validate" --> Validators["validateStage / validateScene"]
  Validators -- "If valid" --> NormalizedTables["document_stages, document_scenes, document_outlines"]
  NormalizedTables -- "Load & assemble" --> DocumentAssembler["reassembleDocument()"]
  DocumentAssembler --> Migrator["migrate() from @openmaic/dsl"]
  Migrator --> MaicDoc
```

Sources:
- `packages/@openmaic/storage/README.md:83-90`
- `packages/@openmaic/storage/src/document/types.ts:23-43`
- `packages/@openmaic/storage/src/document/pg.ts:1-22`

---

## RuntimeStore & Concurrency Control

`RuntimeStore` persists learner runtime sessions and append-only records representing chat messages, quiz attempts, and playback facts, partitioned by `(stageId, learnerKey)` [packages/@openmaic/storage/README.md:105-113]().

### Key Concepts

- **Monotonic Append Sequences:** Each runtime record appends with a monotonically increasing sequence number (`seq`) per session [packages/@openmaic/storage/src/runtime/types.ts:118-124]().
- **Optimistic Concurrency Checks:** `RuntimeAppendOptions` supports `expectedLastSeq` to assert against concurrent conflicting writes, raising a `RuntimeAppendConflictError` upon mismatch [packages/@openmaic/storage/src/runtime/types.ts:121-124](), [packages/@openmaic/storage/src/runtime/http.ts:44-48]().

### RuntimeStore Interaction

```mermaid
graph LR
  Learner["Active Learner"] --> Session["RuntimeSession"]
  Action["Chat, Quiz Attempt, Playback"] --> AppendRecordFunc["appendRecord()"]
  AppendRecordFunc -- "Validate seq" --> RuntimeAPI["HttpRuntimeStore / BrowserRuntimeStore"]
  RuntimeAPI -- "Seq conflict" --> ConcurrencyError["RuntimeAppendConflictError"]
  RuntimeAPI -- "Success" --> RecordRow["RuntimeRecord"]
```

Sources:
- `packages/@openmaic/storage/src/runtime/types.ts:118-124`
- `packages/@openmaic/storage/src/runtime/http.ts:44-48`
- `packages/@openmaic/storage/README.md:105-113`

---

## Asset Registry and Byte Storage

The media asset subsystem manages a global pool of assets via a two-level indirection [packages/@openmaic/storage/README.md:41-48]():
- **Asset ID Registry:** Each allocated `AssetId` (`ast_` + 128 random bits) names a registry entry (`contentHash`, `mime`, metadata) [packages/@openmaic/storage/README.md:41-46](), [packages/@openmaic/storage/src/asset/id.ts:1-45]().
- **Content-Addressed Bytes:** Underlying bytes are stored separately and content-hashed for deduplication (`PgAssetByteStore` or `AssetByteStore`) [packages/@openmaic/storage/README.md:46-59](), [packages/@openmaic/storage/src/asset/byte-store.ts:1-143]().

### Asset Storage Characteristics
- `put(blob)` always allocates a new `AssetId` [packages/@openmaic/storage/README.md:52-53]().
- The offline `AssetCollector` process sweeps unreferenced or expired entries and bytes using grace periods and staged uploads (`asset_blob_stages`) [packages/@openmaic/storage/src/asset/collector.ts:1-153](), [packages/@openmaic/storage/src/asset/pg.ts:1-116]().

### Server Asset Store Architecture

```mermaid
graph TD
  PgAssetStore["PgAssetStore"] --> RegistryTable["PostgreSQL asset_entries"]
  PgAssetStore --> ByteStore["AssetByteStore Interface"]
  ByteStore --> PgByteStore["PgAssetByteStore"]
  ByteStore --> S3ByteStore["S3AssetByteStore"]
  Collector["AssetCollector"] -- "reclaims unreferenced bytes" --> ByteStore
  RegistryTable --> Collector
```

Sources:
- `packages/@openmaic/storage/README.md:41-80`
- `packages/@openmaic/storage/src/asset/id.ts:1-45`
- `packages/@openmaic/storage/src/asset/byte-store.ts:1-144`
- `packages/@openmaic/storage/src/asset/collector.ts:1-153`
- `packages/@openmaic/storage/src/asset/pg.ts:1-116`

---

## AgentSessionStore & Durable Agent Lifecycle

The `AgentSessionStore` contract manages durable session lifecycles and history for the Agent Workbench [packages/@openmaic/storage/src/index.ts:171-199]().

### Features
- **Leasing:** Sessions are leased exclusively to single workers with heartbeat checks; lease loss triggers `AgentSessionLeaseLostError` [packages/@openmaic/storage/src/index.ts:178]().
- **Append-Only Event Logs & Entry Trees:** Maintains hierarchical entries and append-only event logs for asynchronous replay and projection [packages/@openmaic/storage/src/index.ts:183-199]().

Sources:
- `packages/@openmaic/storage/src/index.ts:171-199`

---

## HTTP Contracts & Reference Server Implementation

For remote storage, `@openmaic/storage` provides HTTP client implementations (`HttpRuntimeStore`, `HttpDocumentStore`, `HttpAssetStore`, `HttpKVStore`) [packages/@openmaic/storage/src/index.ts:24-45](), [packages/@openmaic/storage/src/runtime/http.ts:154-196]().

### Reference Server
The `@openmaic/storage/server/reference` submodule exposes a reference Node.js HTTP server implementing the contract over PostgreSQL [packages/@openmaic/storage/docs/reference-server.md:1-32](). It supports bearer token authentication hooks (`authenticate`, `authorizeDocuments`, `authorizeAssets`, `authorizeAdmin`) [packages/@openmaic/storage/docs/reference-server.md:21-28]().

```bash
DATABASE_URL=postgres://user:password@host/database PORT=3000 \
node packages/@openmaic/storage/dist/server/reference.js
```

Sources:
- `packages/@openmaic/storage/src/index.ts:24-45`
- `packages/@openmaic/storage/src/runtime/http.ts:154-196`
- `packages/@openmaic/storage/docs/reference-server.md:1-32`

---

## Schema Contract Tests & Quality Assurance

`@openmaic/storage` enforces schema and operational correctness through rigorous test suites:
- **Schema Golden Pins:** `packages/@openmaic/storage/test/pg-schema-contract.test.ts` validates that exported schema constants match exact DDL structures and ensure functions [packages/@openmaic/storage/test/pg-schema-contract.test.ts:1-42]().
- **Audit Script:** `scripts/assert-pg-contract-suites.mjs` verifies post-run table activity against real PostgreSQL instances [scripts/assert-pg-contract-suites.mjs:1-60]().
- **Store Contracts:** Shared suites (`runAssetStoreContract`, `runRuntimeStoreContract`) ensure backend behavioral parity across PGlite, local mock stores, and live PostgreSQL [packages/@openmaic/storage/test/asset-contract.ts:1-187]().

Sources:
- `packages/@openmaic/storage/test/pg-schema-contract.test.ts:1-42`
- `scripts/assert-pg-contract-suites.mjs:1-60`
- `packages/@openmaic/storage/test/asset-contract.ts:1-187`

---

# Summary Mermaid Diagrams Bridging Concepts

### (1) Natural Language to Code Entities — Document Store

```mermaid
graph LR
  UserDoc["User Course Document"] --> Authoring["Authoring UI"]
  Authoring --> JSONDoc["MaicDocument"]
  JSONDoc --> BrowserStore["BrowserDocumentStore"]
  JSONDoc --> PgStore["PgDocumentStore"]
  BrowserStore --> DocsTable["document_stages, document_scenes, document_outlines"]
  PgStore --> DocsTable
  DocsTable --> DSLModule["@openmaic/dsl migrate() & validate()"]
  DSLModule --> JSONDoc
```

Sources:
- `packages/@openmaic/storage/README.md:83-110`
- `packages/@openmaic/storage/src/document/pg.ts:1-155`

### (2) Natural Language to Code Entities — Runtime Store and Asset Store

```mermaid
graph LR
  Learner["Learner Interaction"] --> BrowserRuntime["BrowserRuntimeStore"]
  Learner --> HttpRuntime["HttpRuntimeStore"]
  Learner --> PgRuntime["PgRuntimeStore"]
  BrowserRuntime --> RuntimeSessions["runtime_sessions, runtime_records"]
  HttpRuntime --> RuntimeSessions
  PgRuntime --> RuntimeSessions

  AssetUpload["Media Upload"] --> BrowserAsset["BrowserAssetStore"]
  AssetUpload --> HttpAsset["HttpAssetStore"]
  AssetUpload --> PgAsset["PgAssetStore & PgAssetByteStore"]
  BrowserAsset --> AssetRegistry["asset_entries, asset_blobs"]
  HttpAsset --> AssetRegistry
  PgAsset --> AssetRegistry
```

Sources:
- `packages/@openmaic/storage/README.md:23-80`
- `packages/@openmaic/storage/src/runtime/pg.ts:1-100`
- `packages/@openmaic/storage/src/asset/pg.ts:1-116`

---

# Page: @openmaic/importer Package

# @openmaic/importer Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/@openmaic/editor/package.json](packages/@openmaic/editor/package.json)
- [packages/@openmaic/editor/src/react/text/prosemirror/schema/nodes.ts](packages/@openmaic/editor/src/react/text/prosemirror/schema/nodes.ts)
- [packages/@openmaic/editor/src/react/useEditGesture.ts](packages/@openmaic/editor/src/react/useEditGesture.ts)
- [packages/@openmaic/editor/test/react/EditableSlideCanvas.test.tsx](packages/@openmaic/editor/test/react/EditableSlideCanvas.test.tsx)
- [packages/@openmaic/editor/test/react/table/RendererTableEditor.test.tsx](packages/@openmaic/editor/test/react/table/RendererTableEditor.test.tsx)
- [packages/@openmaic/editor/test/react/text/prosemirror-schema.test.ts](packages/@openmaic/editor/test/react/text/prosemirror-schema.test.ts)
- [packages/@openmaic/importer/README.md](packages/@openmaic/importer/README.md)
- [packages/@openmaic/importer/src/adapter/types.ts](packages/@openmaic/importer/src/adapter/types.ts)
- [packages/@openmaic/importer/src/import-pipeline/index.ts](packages/@openmaic/importer/src/import-pipeline/index.ts)
- [packages/@openmaic/importer/src/import-pipeline/transformParsedToSlides.ts](packages/@openmaic/importer/src/import-pipeline/transformParsedToSlides.ts)
- [packages/@openmaic/importer/src/import-pipeline/types.ts](packages/@openmaic/importer/src/import-pipeline/types.ts)
- [packages/@openmaic/importer/src/index.ts](packages/@openmaic/importer/src/index.ts)
- [packages/@openmaic/importer/src/model/Presentation.ts](packages/@openmaic/importer/src/model/Presentation.ts)
- [packages/@openmaic/importer/src/model/Slide.ts](packages/@openmaic/importer/src/model/Slide.ts)
- [packages/@openmaic/importer/src/model/nodes/MathNode.ts](packages/@openmaic/importer/src/model/nodes/MathNode.ts)
- [packages/@openmaic/importer/src/model/nodes/PicNode.ts](packages/@openmaic/importer/src/model/nodes/PicNode.ts)
- [packages/@openmaic/importer/src/parser/ZipParser.ts](packages/@openmaic/importer/src/parser/ZipParser.ts)
- [packages/@openmaic/importer/src/serializer/imageDuotone.ts](packages/@openmaic/importer/src/serializer/imageDuotone.ts)
- [packages/@openmaic/importer/src/serializer/imageSerializer.ts](packages/@openmaic/importer/src/serializer/imageSerializer.ts)
- [packages/@openmaic/importer/src/serializer/mathSerializer.ts](packages/@openmaic/importer/src/serializer/mathSerializer.ts)
- [packages/@openmaic/importer/src/serializer/tableSerializer.ts](packages/@openmaic/importer/src/serializer/tableSerializer.ts)
- [packages/@openmaic/importer/src/serializer/textSerializer.ts](packages/@openmaic/importer/src/serializer/textSerializer.ts)
- [packages/@openmaic/importer/src/shapes/presets.ts](packages/@openmaic/importer/src/shapes/presets.ts)
- [packages/@openmaic/importer/src/utils/mediaWebConvert.ts](packages/@openmaic/importer/src/utils/mediaWebConvert.ts)
- [packages/@openmaic/importer/src/utils/mtef.ts](packages/@openmaic/importer/src/utils/mtef.ts)
- [packages/@openmaic/importer/test/fixtures/rendering-regression-demo.pptx](packages/@openmaic/importer/test/fixtures/rendering-regression-demo.pptx)
- [packages/@openmaic/importer/test/fixtures/slide18-resource-shape.xml](packages/@openmaic/importer/test/fixtures/slide18-resource-shape.xml)
- [packages/@openmaic/importer/test/fixtures/slide6-table.xml](packages/@openmaic/importer/test/fixtures/slide6-table.xml)
- [packages/@openmaic/importer/test/normalizeImportedSlides.test.ts](packages/@openmaic/importer/test/normalizeImportedSlides.test.ts)
- [packages/@openmaic/importer/test/textSerializer.bullet.test.ts](packages/@openmaic/importer/test/textSerializer.bullet.test.ts)
- [packages/@openmaic/importer/test/textSerializer.symbolRun.test.ts](packages/@openmaic/importer/test/textSerializer.symbolRun.test.ts)
- [packages/@openmaic/importer/test/transformParsedToSlides.autoFit.test.ts](packages/@openmaic/importer/test/transformParsedToSlides.autoFit.test.ts)
- [packages/@openmaic/importer/test/transformParsedToSlides.tableTabs.test.ts](packages/@openmaic/importer/test/transformParsedToSlides.tableTabs.test.ts)
- [packages/@openmaic/importer/test/videoMedia.test.ts](packages/@openmaic/importer/test/videoMedia.test.ts)
- [packages/@openmaic/importer/test/zipParseLimits.test.ts](packages/@openmaic/importer/test/zipParseLimits.test.ts)
- [tests/packages/editor-manifest.test.ts](tests/packages/editor-manifest.test.ts)

</details>



The `@openmaic/importer` package is a TypeScript-based toolset designed to parse `.pptx` files and transform them into the OpenMAIC Canvas `Slide[]` format defined by `@openmaic/dsl` [packages/@openmaic/importer/src/import-pipeline/transformParsedToSlides.ts:1-28](). It serves as a robust bridge between Microsoft PowerPoint OpenXML packages and the interactive classroom domain-specific language.

## Purpose and Scope

This package provides a layout-preserving path to convert PowerPoint slides into MAIC scenes with high fidelity. Beyond raw text extraction, it supports complex vector shapes, precise text bounding, charts, mathematical equations, and legacy media formats that are not browser-native [packages/@openmaic/importer/src/index.ts:39-54]().

Key capabilities include:

- **OOXML Package Parsing**: Unzips and categorizes `.pptx` files using `parseZip()`, then builds a structured presentation model with `buildPresentation()` reflecting slides, layouts, themes, media, and relationships [packages/@openmaic/importer/src/index.ts:25-27]().

- **Semantic Mapping & Transformation**: Converts PowerPoint primitives (points in pt units, flips, rotations, custom shapes) to OpenMAIC DSL elements with pixel units. Includes bounding box calculation, shape path construction, and advanced element properties [packages/@openmaic/importer/src/import-pipeline/transformParsedToSlides.ts:36-42]().

- **Mathematical Formula Handling**: Converts OMML math to LaTeX via parsing and normalization; also supports legacy Equation 3.0 / MTEF v3 OLE objects translated into LaTeX by decoding MTEF record trees [packages/@openmaic/importer/src/serializer/mathSerializer.ts:1-25](), [packages/@openmaic/importer/src/utils/mtef.ts:1-38]().

- **Media Web Conversion**: Converts legacy or unsupported media formats (TIFF, EMF, JPEG XR) to browser-compatible PNG data URLs. Unsupported formats degrade gracefully to transparent placeholders to maintain import stability [packages/@openmaic/importer/src/utils/mediaWebConvert.ts:1-12]().

Sources:
[packages/@openmaic/importer/src/index.ts:24-28](),
[packages/@openmaic/importer/src/import-pipeline/transformParsedToSlides.ts:36-42](),
[packages/@openmaic/importer/src/index.ts:39-54]()

---

## Import Pipeline

The import pipeline transforms input PowerPoint files through a series of stages, transforming raw binary into normalized OpenMAIC `Slide[]`.

### Pipeline Data Flow

This diagram bridges the **Natural Language Space** (end-user .pptx files and media) with the **Code Entity Space** (import pipeline modules and functions).

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        A[".pptx File (ArrayBuffer)"]
    end

    subgraph CodeEntitySpace
        B["parseZip(buffer)"] --> C["buildPresentation(files)"]
        C --> D["toPptxtojsonFormat(presentation, files, mediaMode)"]
        D --> E["transformParsedToSlides(parsedJson, options)"]
        E --> F["createConcurrencyLimiter()"]
        E --> G["normalizeImportedSlides(slides)"]
        G --> H["Canvas Slide[]"]
    end

    A --> B
```

Sources:
[packages/@openmaic/importer/src/index.ts:24-28](),
[packages/@openmaic/importer/src/import-pipeline/transformParsedToSlides.ts:49-75](),
[packages/@openmaic/importer/src/import-pipeline/index.ts:63-90]()

### Execution Steps

1. **Buffer Ingestion & Zip Extraction**
   The function `importPptx()` accepts a `.pptx` `File | Blob | ArrayBuffer` and calls `parseZip()` to asynchronously unzip and parse the archive contents with strict file size and concurrency limits to prevent abuse [packages/@openmaic/importer/src/import-pipeline/index.ts:156-161]().

2. **Presentation Model Construction**
   `buildPresentation()` organizes parsed XML parts into a model of slides, master slides, layouts, charts, themes, media blobs, and relationship maps, representing the structure and metadata of the presentation [packages/@openmaic/importer/src/index.ts:25-26]().

3. **JSON Adapter Serialization**
   `toPptxtojsonFormat()` converts the internal `PresentationData` into an intermediate JSON format compatible with the `pptxtojson` standard, normalizing media references either as base64 data URLs or as blob URLs based on the chosen `mediaMode` option [packages/@openmaic/importer/src/index.ts:27-28]().

4. **Slide Transformation & Concurrency Limiting**
   `transformParsedToSlides()` transforms the JSON format into OpenMAIC DSL `Slide[]` by mapping elements (text, images, shapes, tables, charts, videos, and formulas). This includes unit conversion (pt → px), shape path synthesis, and media refactoring. A concurrency limiter ensures that uploading or heavy computations proceed without resource exhaustion [packages/@openmaic/importer/src/import-pipeline/transformParsedToSlides.ts:49-75]().

5. **Normalization & Fallbacks**
   Finally, `normalizeImportedSlides()` enforces the OpenMAIC DSL contract, filling missing required values and dropping unsupported elements with warnings, ensuring a clean boundary at the adapter/export interface [packages/@openmaic/importer/src/import-pipeline/index.ts:85-117]().

Sources:
[packages/@openmaic/importer/src/index.ts:24-28](),
[packages/@openmaic/importer/src/import-pipeline/transformParsedToSlides.ts:49-75](),
[packages/@openmaic/importer/src/import-pipeline/index.ts:156-161]()

---

## Serializers and Logic

The importer implements specialized serializers to convert raw pptx XML nodes and parsed JSON into fully typed and styled OpenMAIC elements.

### Text Serializer

- Produces HTML strings from PowerPoint `TextBody` nodes.
- Handles paragraph style inheritance by walking levels (`lvl1pPr`, ..., `defPPr`).
- Maps Symbol and Wingdings fonts to equivalent Unicode characters to preserve iconography [packages/@openmaic/importer/src/serializer/textSerializer.ts:28-150]().
- Injects KaTeX-rendered math for embedded OMML expressions [packages/@openmaic/importer/src/serializer/textSerializer.ts:14-15]().
- Ensures safety by resolving colors, hyperlinks, and sanitizing URLs [packages/@openmaic/importer/src/serializer/textSerializer.ts:15-16]().

Sources:
[packages/@openmaic/importer/src/serializer/textSerializer.ts:1-233]()

### Shape Serializer

- Parses shape geometries, including standard and custom shapes, mapping to vector paths.
- Uses `SHAPE_PATH_FORMULAS` to translate recognized shapes into SVG path formulas [packages/@openmaic/importer/src/import-pipeline/transformParsedToSlides.ts:32]().
- Implements functions for line geometry manipulation, including:
  - `rotateLine()` adjusts line endpoint coordinates for rotation transformations with origin recalculation [packages/@openmaic/importer/src/import-pipeline/transformParsedToSlides.ts:77-123]().
  - `parseCubicFromPath()` extracts cubic Bezier control points from SVG path `C` commands for curved connectors [packages/@openmaic/importer/src/import-pipeline/transformParsedToSlides.ts:131-166]().
  - `detectArrowsFromPath()` analyzes SVG path segments to detect arrowhead decorations (head and tail arrows) [packages/@openmaic/importer/src/import-pipeline/transformParsedToSlides.ts:175-212]().

Sources:
[packages/@openmaic/importer/src/import-pipeline/transformParsedToSlides.ts:29-212]()

### Chart Serializer

- Reads OOXML chart parts (`ppt/charts/chart*.xml`) to extract numerical and string cached data (`numCache`, `strCache`).
- Maps PPT chart types (e.g., `lineChart`, `barChart`, `pieChart`, `doughnutChart`, `area3DChart`) to MAIC `ChartType` [packages/@openmaic/dsl/src/types/elements.ts:100-115]().
- Supports multiple series, categories, and style options.

Sources:
[packages/@openmaic/importer/src/import-pipeline/transformParsedToSlides.ts:6-7]()

### Math & MTEF Serializer

- Converts Office MathML (OMML) into normalized LaTeX for use on the canvas [packages/@openmaic/importer/src/serializer/mathSerializer.ts:14-15]().
- Integrates `uniformMathColorNode()` logic to uniformly style math colors [packages/@openmaic/importer/src/serializer/mathSerializer.ts:17-20]().
- Supports legacy Equation 3.0 OLE objects embedding MTEF v3 streams:
  - Parses MTEF binary trees recursively, with known record types like `CHAR`, `TMPL`, `LINE`, `EMBELL`, `PILE`, and `MATRIX` [packages/@openmaic/importer/src/utils/mtef.ts:1-38]().
  - Outputs accurate LaTeX approximations from binary math equations found in older OLE objects [packages/@openmaic/importer/src/utils/mtef.ts:1-38]().

Sources:
[packages/@openmaic/importer/src/serializer/mathSerializer.ts:1-25](),
[packages/@openmaic/importer/src/utils/mtef.ts:1-38]()

---

## Media Web Conversion

PowerPoint files contain legacy and proprietary media types unsupported by browsers. The module `mediaWebConvert.ts` detects and converts these to browser-usable PNG data URLs.

### Conversion Logic

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        A["Legacy Media Binary Blobs (TIFF, EMF, WDP, WMF, etc.)"]
    end

    subgraph CodeEntitySpace
        B["mediaWebConvert.ts"] --> C["tiffToRgba(data)"]
        B --> D["wdpToPngDataUrl(data)"]
        B --> E["renderPdfPageToPngDataUrl(pdfData)"]
        C --> F["rgbaToPngDataUrl(rgba, w, h)"]
        D --> F
        E --> F
        F --> G["PNG Data URL for Browser Rendering"]
    end

    A --> B
```

### Supported Formats and Approaches

- **TIFF/TIF**: Decoded synchronously via `UTIF` library to RGBA buffers, then converted to PNG data URLs [packages/@openmaic/importer/src/utils/mediaWebConvert.ts:6-7](), [packages/@openmaic/importer/src/utils/mediaWebConvert.ts:68-84]().
- **WDP / JPEG XR / HDP**: Decoded via `jpegxr` WASM asynchronously for PNG output [packages/@openmaic/importer/src/utils/mediaWebConvert.ts:9-9](), [packages/@openmaic/importer/src/utils/mediaWebConvert.ts:115-136]().
- **EMF (Enhanced Metafile Format)**: Embedded PDF streams are rendered offscreen via `pdfjs-dist` library plus Canvas 2D API to PNG data URLs [packages/@openmaic/importer/src/utils/mediaWebConvert.ts:8-8](), [packages/@openmaic/importer/src/utils/mediaWebConvert.ts:140-179]().
- **WMF (Windows Metafile)**: Unsupported legacy format; replaced with transparent 1×1 PNG placeholders to avoid rendering crashes [packages/@openmaic/importer/src/utils/mediaWebConvert.ts:10-10](), [packages/@openmaic/importer/src/utils/mediaWebConvert.ts:91-92]().

The conversion is designed to be async, returning PNG data URLs that integrate seamlessly with the rest of the import pipeline and OpenMAIC view rendering.

Sources:
[packages/@openmaic/importer/src/utils/mediaWebConvert.ts:1-179]()

---

## Normalization and Adapter/Export Boundary

### Degrade-Not-Fail Policy

The importer adopts a robust degradation policy: if a particular element fails conversion (e.g., exotic formula constructs, corrupted media), the element is safely dropped or replaced with placeholders. Rather than throwing fatal errors, it emits `ImportWarning` instances for diagnostic reporting, ensuring the entire import process remains stable [packages/@openmaic/importer/src/import-pipeline/index.ts:15-17](), [packages/@openmaic/importer/src/import-pipeline/types.ts:24-31]().

### Normalization Boundary

The sliding boundary between imported `Slide[]` and downstream OpenMAIC use cases is enforced by `normalizeImportedSlides()`. This ensures:

- All elements comply with the `@openmaic/dsl` JSON schema.
- Required defaults are filled where missing [packages/@openmaic/importer/test/normalizeImportedSlides.test.ts:17-26]().
- Invalid or unrecoverable elements are excised with warnings [packages/@openmaic/importer/test/normalizeImportedSlides.test.ts:43-54]().
- Geometry, style, and content values are clamped to expected ranges.

This guarantees that the MAIC canvas and other consumer packages rely on a clean and well-typed model post-import [packages/@openmaic/importer/src/import-pipeline/index.ts:85-117]().

### Media Upload Adapter

An optional `OssUpload` callback can be provided during import to enable media asset persistence:

- All base64 image data is converted to Blob and passed to `upload(blob, filename, dir?)`.
- The function returns a public URL string which replaces the original media reference in the slide.
- Supported for image, video, and audio elements.
- Offers a production-ready path integrating with OSS / S3 / custom HTTP endpoints [packages/@openmaic/importer/src/import-pipeline/index.ts:36-52]().

Sources:
[packages/@openmaic/importer/src/import-pipeline/index.ts:15-117](),
[packages/@openmaic/importer/src/import-pipeline/types.ts:24-31](),
[packages/@openmaic/importer/test/normalizeImportedSlides.test.ts:17-54]()

---

This comprehensive importer package thus enables OpenMAIC to robustly ingest PowerPoint presentations with high-fidelity slide structure, content, style, and media support, providing a critical integration pathway between legacy educational material and modern interactive classrooms.

# Summary Diagram: From PowerPoint User File to OpenMAIC Canvas

```mermaid
graph LR
    userInput["User Input: .pptx file"] -->|FileReader / ArrayBuffer| zipParser["parseZip(buffer)"]
    zipParser --> presBuilder["buildPresentation(files)"]
    presBuilder --> adapterSerializer["toPptxtojsonFormat(presentation, files)"]
    adapterSerializer --> slidesTransformer["transformParsedToSlides(parsedJson, options)"]
    slidesTransformer --> mediaUpload["Optional OssUpload(media)"]
    slidesTransformer --> normalizer["normalizeImportedSlides(slides)"]
    normalizer --> finalOutput["OpenMAIC Canvas Slide[]"]
```

# Summary Diagram: Core Code Entities in `@openmaic/importer`

```mermaid
graph TB
    parseZip["parseZip (ZipParser.ts)"]
    buildPresentation["buildPresentation (Presentation.ts)"]
    toPptxtojsonFormat["toPptxtojsonFormat (adapter/)"]
    transformParsedToSlides["transformParsedToSlides (import-pipeline/transformParsedToSlides.ts)"]
    normalizeImportedSlides["normalizeImportedSlides (import-pipeline/index.ts)"]
    mediaWebConvert["mediaWebConvert (utils/mediaWebConvert.ts)"]
    textSerializer["TextSerializer (serializer/textSerializer.ts)"]
    mathSerializer["MathSerializer (serializer/mathSerializer.ts)"]
    mtefParser["MTEF Parser (utils/mtef.ts)"]

    parseZip --> buildPresentation --> toPptxtojsonFormat --> transformParsedToSlides --> normalizeImportedSlides
    transformParsedToSlides --> mediaWebConvert
    transformParsedToSlides --> textSerializer
    transformParsedToSlides --> mathSerializer
    mathSerializer --> mtefParser
```

Sources:
[packages/@openmaic/importer/src/index.ts:24-28](),
[packages/@openmaic/importer/src/import-pipeline/transformParsedToSlides.ts:1-212](),
[packages/@openmaic/importer/src/serializer/textSerializer.ts:1-233](),
[packages/@openmaic/importer/src/serializer/mathSerializer.ts:1-25](),
[packages/@openmaic/importer/src/utils/mediaWebConvert.ts:1-179](),
[packages/@openmaic/importer/src/utils/mtef.ts:1-38](),
[packages/@openmaic/importer/src/import-pipeline/index.ts:15-117]()

---

# Page: @openmaic/generation Package

# @openmaic/generation Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/@openmaic/generation/README.md](packages/@openmaic/generation/README.md)
- [packages/@openmaic/generation/package.json](packages/@openmaic/generation/package.json)
- [packages/@openmaic/generation/src/generation-retry.ts](packages/@openmaic/generation/src/generation-retry.ts)
- [packages/@openmaic/generation/src/index.ts](packages/@openmaic/generation/src/index.ts)
- [packages/@openmaic/generation/src/prompts/types.ts](packages/@openmaic/generation/src/prompts/types.ts)
- [packages/@openmaic/generation/src/scene-generator.ts](packages/@openmaic/generation/src/scene-generator.ts)
- [packages/@openmaic/generation/src/scene-prompts.ts](packages/@openmaic/generation/src/scene-prompts.ts)
- [packages/@openmaic/generation/templates/code-content/system.md](packages/@openmaic/generation/templates/code-content/system.md)
- [packages/@openmaic/generation/templates/diagram-content/system.md](packages/@openmaic/generation/templates/diagram-content/system.md)
- [packages/@openmaic/generation/templates/game-content/system.md](packages/@openmaic/generation/templates/game-content/system.md)
- [packages/@openmaic/generation/templates/procedural-skill-content/system.md](packages/@openmaic/generation/templates/procedural-skill-content/system.md)
- [packages/@openmaic/generation/templates/simulation-content/system.md](packages/@openmaic/generation/templates/simulation-content/system.md)
- [packages/@openmaic/generation/templates/slide-content/system.md](packages/@openmaic/generation/templates/slide-content/system.md)
- [packages/@openmaic/generation/templates/visualization3d-content/system.md](packages/@openmaic/generation/templates/visualization3d-content/system.md)
- [packages/@openmaic/generation/test/__snapshots__/scene-prompt-golden.test.ts.snap](packages/@openmaic/generation/test/__snapshots__/scene-prompt-golden.test.ts.snap)
- [packages/@openmaic/generation/test/assets.test.ts](packages/@openmaic/generation/test/assets.test.ts)
- [packages/@openmaic/generation/test/render-scene-prompt.test.ts](packages/@openmaic/generation/test/render-scene-prompt.test.ts)
- [packages/@openmaic/generation/test/scene-content-output-failures.test.ts](packages/@openmaic/generation/test/scene-content-output-failures.test.ts)
- [packages/@openmaic/generation/test/scene-content-prompt-failures.test.ts](packages/@openmaic/generation/test/scene-content-prompt-failures.test.ts)
- [packages/@openmaic/generation/test/scene-generation.test.ts](packages/@openmaic/generation/test/scene-generation.test.ts)
- [packages/@openmaic/generation/test/scene-generator-image-mapping.test.ts](packages/@openmaic/generation/test/scene-generator-image-mapping.test.ts)
- [packages/@openmaic/generation/test/scene-prompt-golden.test.ts](packages/@openmaic/generation/test/scene-prompt-golden.test.ts)
- [packages/@openmaic/generation/test/type-surface.test.ts](packages/@openmaic/generation/test/type-surface.test.ts)

</details>



The `@openmaic/generation` package serves as the core, framework-agnostic engine for the OpenMAIC classroom generation pipeline. It encapsulates the prompts, logic, and contracts required to transform natural language requirements and source documents into structured classroom content. By separating this logic from the Next.js application layer, it allows for reuse across different execution environments and enforces strict type safety at the generation boundary [packages/@openmaic/generation/package.json:2-4](), [packages/@openmaic/generation/README.md:1-8]().

Sources: [packages/@openmaic/generation/package.json:2-4](), [packages/@openmaic/generation/README.md:1-8]()

## 1. Package Purpose and Architecture

This package implements a decoupled two-stage content generation process:
1. **Outline Generation (`outline-generator.ts`)**: Converts user requirements along with optional document text and images into a sequence of structured `SceneOutline` objects representing planned scenes.
2. **Scene Generation (`scene-generator.ts`)**: Takes scene outlines and produces fully fleshed-out scene contents (slides, quizzes, interactive widgets, PBL projects) complete with execution actions and timeline choreography.

The package exposes an abstract model seam via `AICallFn`, meaning it does not select providers, read environment variables, or handle database persistence directly [packages/@openmaic/generation/README.md:5-8]().

### Data Flow Overview: Natural Language to Code Entity Space

```mermaid
%% Diagram Title: Natural Language to Code Entity Space Mapping

graph TD
    subgraph "NaturalLanguageSpace"
        Req["UserRequirements"]
        PDF["SourceDocumentContent"]
    end

    subgraph "GenerationLogic"
        OG["outline-generator.ts\n(outline generation)"]
        SG["scene-generator.ts\n(scene-generator)"]
        PF["prompt-formatters.ts\n(prompt assembly)"]
    end

    subgraph "CodeEntitySpace"
        SO["SceneOutline"]
        CS["CompleteScene"]
        WC["WidgetConfig"]
        AC["ActionArray"]
    end

    Req --> OG
    PDF --> OG
    OG -->|generates| SO
    SO --> SG
    SG -->|calls| PF
    SG -->|produces| CS
    CS -->|contains| WC
    CS -->|contains| AC
```

Sources: [packages/@openmaic/generation/src/outline-generator.ts:1-179](), [packages/@openmaic/generation/src/scene-generator.ts:1-124]()

---

## 2. Outline Generation Pipeline

The outline generator translates high-level course requirements into concrete structural frames for individual scenes.

- **Responsibilities**:
  - Ingests `UserRequirements` and document context [packages/@openmaic/generation/src/outline-generator.ts:1-50]().
  - Constructs system and user prompts utilizing packaged prompt assets [packages/@openmaic/generation/test/assets.test.ts:15-44]().
  - Partitions source images for vision-capable models, creating a vision attachment set alongside text-only descriptions [packages/@openmaic/generation/src/outline-formatters.ts:1-35]().
  - Assigns unique identifiers and sequence order metadata to each outline [packages/@openmaic/generation/src/outline-media.ts:1-20]().

Sources: [packages/@openmaic/generation/src/outline-generator.ts:1-50](), [packages/@openmaic/generation/src/outline-formatters.ts:1-35](), [packages/@openmaic/generation/test/assets.test.ts:15-44]()

---

## 3. Scene Content and Action Generation

The scene generator transforms individual `SceneOutline` entries into renderable content components and dynamic action timelines [packages/@openmaic/generation/src/scene-generator.ts:1-60]().

- **Supported Scene Types**:
  - **Slides**: Structured slide elements (`ppt-element`), background definitions, text/shape layers, and layout bounds [packages/@openmaic/generation/src/scene-generator.ts:110-120]().
  - **Quizzes**: Question lists, grading parameters, and mathematical expressions [packages/@openmaic/generation/src/scene-generator.ts:1-30]().
  - **Interactive Widgets**: Self-contained HTML/JS simulations, code sandboxes, diagrams, 3D visualizations, and educational games [packages/@openmaic/generation/templates/code-content/system.md:1-25](), [packages/@openmaic/generation/templates/game-content/system.md:1-15]().
  - **Project-Based Learning (PBL)**: Milestone-driven project planners utilizing single-call generation (`generatePBLV2ProjectSingleCall`) [packages/@openmaic/generation/src/scene-generator.ts:58-64]().

### Scene Generation Component Architecture

```mermaid
graph LR
    subgraph "ConsumerBoundary"
    UI["Consumer Application"]
    end

    subgraph "GenerationPackage"
    SC["scene-generator.ts\n(generateSceneContent)"]
    AC["action-parser.ts\n(parseActionsFromStructuredOutput)"]
    PP["interactive-post-processor.ts\n(postProcessInteractiveHtml)"]
    PT["prompts/\n(Prompt Registry)"]
    end

    subgraph "ModelSeam"
    AI["AICallFn"]
    end

    UI -->|outline + options| SC
    SC -->|fetches template| PT
    SC -->|invokes| AI
    AI -->|raw text response| SC
    SC -->|parses actions| AC
    SC -->|sanitizes HTML| PP
    SC -->|CompleteScene| UI
```

Sources: [packages/@openmaic/generation/src/scene-generator.ts:1-124](), [packages/@openmaic/generation/src/index.ts:1-40](), [packages/@openmaic/generation/README.md:1-41]()

---

## 4. Prompt Templates, Snippets, and Rendering

Prompt assets ship as compiled Markdown files within the package structure under `templates/`, `snippets/`, and `prompts-pbl/` [packages/@openmaic/generation/package.json:19-25]().

- **Prompt Identifiers (`PromptId`)**:
  - Covers generation tasks such as `'requirements-to-outlines'`, `'slide-content'`, `'quiz-content'`, `'simulation-content'`, `'diagram-content'`, `'code-content'`, `'game-content'`, `'visualization3d-content'`, and various action generators [packages/@openmaic/generation/src/prompts/types.ts:6-19]().
- **Reusable Snippets (`SnippetId`)**:
  - Incorporates modular guidelines such as JSON output format rules, media safety instructions, TTS readability hints, and interactive library mappings [packages/@openmaic/generation/src/prompts/types.ts:22-33]().
- **Prompt Rendering**:
  - `renderScenePrompt(...)` allows consumers to inspect or execute system prompts for specific media capabilities without dispatching an active generation run [packages/@openmaic/generation/README.md:25-31]().

Sources: [packages/@openmaic/generation/package.json:19-25](), [packages/@openmaic/generation/src/prompts/types.ts:6-33](), [packages/@openmaic/generation/README.md:25-31]()

---

## 5. Retries and Error Handling

The package provides robust utilities for resilient execution against transient model failures or malformed outputs.

- **Retry Policies (`generation-retry.ts`)**:
  - `withGenerationRetry(...)` wraps model calls with exponential backoff and jitter [packages/@openmaic/generation/src/index.ts:32-38]().
  - `isRetryableGenerationError` and `isAbortError` inspect failures to determine whether a retry should be attempted or if the stream was explicitly cancelled by the user [packages/@openmaic/generation/src/index.ts:32-38]().
- **Scene Failures**:
  - `SceneContentFailure` reports structured diagnostic codes (`'prompt-unavailable'` or `'invalid-model-output'`) via `onFailure` hooks before returning a safe `null` sentinel [packages/@openmaic/generation/README.md:19-24](), [packages/@openmaic/generation/src/scene-generator.ts:79-84]().

Sources: [packages/@openmaic/generation/src/index.ts:32-38](), [packages/@openmaic/generation/src/scene-generator.ts:79-84](), [packages/@openmaic/generation/README.md:19-24]()

---

## 6. Exposed Type Surface and Seams

The package exports a strongly typed API boundary via `src/index.ts`:

| Export Symbol | Purpose | Source File |
| :--- | :--- | :--- |
| `AICallFn` | Abstract function signature for communicating with model backends | `pipeline-types.ts` [packages/@openmaic/generation/src/index.ts:1-7]() |
| `SceneOutline` | Planned outline schema for individual scenes | `outline-types.ts` [packages/@openmaic/generation/src/index.ts:112-120]() |
| `WidgetConfig` | Discriminated union type defining interactive widget payloads | `scene-types.ts` [packages/@openmaic/generation/src/index.ts:71-80]() |
| `SceneContentOptions` | Options configuring image mapping, vision slices, and edit directives | `scene-generator.ts` [packages/@openmaic/generation/src/scene-generator.ts:86-124]() |
| `PromptId` & `SnippetId` | Identifiers for packaged prompt templates and snippet assets | `prompts/types.ts` [packages/@openmaic/generation/src/prompts/types.ts:6-33]() |
| `renderScenePrompt` | Utility function to compile prompt strings without executing model calls | `scene-prompts.ts` [packages/@openmaic/generation/src/index.ts:24-29]() |

Sources: [packages/@openmaic/generation/src/index.ts:1-132](), [packages/@openmaic/generation/src/scene-generator.ts:86-124](), [packages/@openmaic/generation/src/prompts/types.ts:6-33]()

---

# Page: @openmaic/editor Package

# @openmaic/editor Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/edit/surfaces/slide/slide-edit-session.ts](components/edit/surfaces/slide/slide-edit-session.ts)
- [components/edit/surfaces/slide/use-slide-surface.ts](components/edit/surfaces/slide/use-slide-surface.ts)
- [components/slide-renderer/Editor/Canvas/index.tsx](components/slide-renderer/Editor/Canvas/index.tsx)
- [components/slide-renderer/components/element/TextElement/index.tsx](components/slide-renderer/components/element/TextElement/index.tsx)
- [lib/contexts/scene-context.tsx](lib/contexts/scene-context.tsx)
- [lib/hooks/use-canvas-operations.ts](lib/hooks/use-canvas-operations.ts)
- [lib/store/stage.ts](lib/store/stage.ts)
- [lib/workbench/stage-freshness.ts](lib/workbench/stage-freshness.ts)
- [lib/workbench/use-workbench-session.ts](lib/workbench/use-workbench-session.ts)
- [packages/@openmaic/editor/package.json](packages/@openmaic/editor/package.json)
- [packages/@openmaic/editor/src/react/text/prosemirror/schema/nodes.ts](packages/@openmaic/editor/src/react/text/prosemirror/schema/nodes.ts)
- [packages/@openmaic/editor/src/react/useEditGesture.ts](packages/@openmaic/editor/src/react/useEditGesture.ts)
- [packages/@openmaic/editor/test/react/EditableSlideCanvas.test.tsx](packages/@openmaic/editor/test/react/EditableSlideCanvas.test.tsx)
- [packages/@openmaic/editor/test/react/table/RendererTableEditor.test.tsx](packages/@openmaic/editor/test/react/table/RendererTableEditor.test.tsx)
- [packages/@openmaic/editor/test/react/text/prosemirror-schema.test.ts](packages/@openmaic/editor/test/react/text/prosemirror-schema.test.ts)
- [packages/@openmaic/importer/src/import-pipeline/transformParsedToSlides.ts](packages/@openmaic/importer/src/import-pipeline/transformParsedToSlides.ts)
- [packages/@openmaic/importer/src/serializer/tableSerializer.ts](packages/@openmaic/importer/src/serializer/tableSerializer.ts)
- [packages/@openmaic/importer/src/serializer/textSerializer.ts](packages/@openmaic/importer/src/serializer/textSerializer.ts)
- [packages/@openmaic/importer/src/shapes/presets.ts](packages/@openmaic/importer/src/shapes/presets.ts)
- [packages/@openmaic/importer/test/fixtures/rendering-regression-demo.pptx](packages/@openmaic/importer/test/fixtures/rendering-regression-demo.pptx)
- [packages/@openmaic/importer/test/fixtures/slide18-resource-shape.xml](packages/@openmaic/importer/test/fixtures/slide18-resource-shape.xml)
- [packages/@openmaic/importer/test/fixtures/slide6-table.xml](packages/@openmaic/importer/test/fixtures/slide6-table.xml)
- [packages/@openmaic/importer/test/normalizeImportedSlides.test.ts](packages/@openmaic/importer/test/normalizeImportedSlides.test.ts)
- [packages/@openmaic/importer/test/textSerializer.bullet.test.ts](packages/@openmaic/importer/test/textSerializer.bullet.test.ts)
- [packages/@openmaic/importer/test/textSerializer.symbolRun.test.ts](packages/@openmaic/importer/test/textSerializer.symbolRun.test.ts)
- [packages/@openmaic/importer/test/transformParsedToSlides.autoFit.test.ts](packages/@openmaic/importer/test/transformParsedToSlides.autoFit.test.ts)
- [packages/@openmaic/importer/test/transformParsedToSlides.tableTabs.test.ts](packages/@openmaic/importer/test/transformParsedToSlides.tableTabs.test.ts)
- [tests/edit/slide-edit-session-remote-change.test.ts](tests/edit/slide-edit-session-remote-change.test.ts)
- [tests/edit/slide-text-measurement-save.test.ts](tests/edit/slide-text-measurement-save.test.ts)
- [tests/edit/text-empty-cleanup.test.ts](tests/edit/text-empty-cleanup.test.ts)
- [tests/packages/editor-manifest.test.ts](tests/packages/editor-manifest.test.ts)
- [tests/workbench/stage-freshness-sync.test.ts](tests/workbench/stage-freshness-sync.test.ts)
- [tests/workbench/stage-freshness-unsaved-edits.test.ts](tests/workbench/stage-freshness-unsaved-edits.test.ts)
- [tests/workbench/stage-freshness-whole-document-save.test.ts](tests/workbench/stage-freshness-whole-document-save.test.ts)

</details>



## Purpose and Scope

The `@openmaic/editor` package provides the composable slide editing core, React surface, and user interface components for OpenMAIC. It builds directly upon `@openmaic/renderer` for visual slide presentation and `@openmaic/dsl` for slide data schemas, delivering a robust v2 interactive editing surface centered on `EditableSlideCanvas`. This page details its package manifest contract, gesture coordination via `useEditGesture`, customized ProseMirror text editing schema and commands, and shape label editing features.

Sources: [packages/@openmaic/editor/package.json:1-81]()

---

## Package Manifest and Exports Contract

`@openmaic/editor` declares explicit conditional exports in its manifest to separate core editing logic, React bindings, and high-level UI wrappers, optimizing bundle sizes and enforcing strict architectural boundaries.

- **Conditional Exports:** The root `"."` and `"./core"` export map entries resolve to `./dist/core/index.js` for core editor APIs and transaction engines. The `"./react"` entry exposes React hooks and components like `EditableSlideCanvas` and `useEditGesture`, while `"./ui"` exposes higher-level UI integrations [packages/@openmaic/editor/package.json:8-25]().
- **Repository Metadata:** The manifest defines repository linkage and monorepo directory structure, validated by automated package manifest tests [packages/@openmaic/editor/package.json:31-35](), [tests/packages/editor-manifest.test.ts:1-22]().
- **Workspace Dependencies:** The package consumes `@openmaic/dsl`, `@openmaic/renderer`, and `@openmaic/geometry`, alongside ProseMirror modules (`prosemirror-state`, `prosemirror-view`, `prosemirror-model`, `prosemirror-commands`, etc.), Immer, KaTeX, and Lucide React [packages/@openmaic/editor/package.json:42-61]().

```mermaid
graph TD
    subgraph "@openmaic/editor_Package_Architecture"
        PK["package.json Manifest"]
        EX["Exports Map: ., ./core, ./react, ./ui"]
        CORE["Core Logic & Transaction Engine"]
        REACT["React Surface & Hooks"]
        UI["UI Wrappers & Components"]
        
        PK --> EX
        EX --> CORE
        EX --> REACT
        EX --> UI
    end
```

Sources: [packages/@openmaic/editor/package.json:1-81](), [tests/packages/editor-manifest.test.ts:1-22]()

---

## v2 Editing Surface: `EditableSlideCanvas`

The `EditableSlideCanvas` component encapsulates the interactive editing surface, extending the read-only rendering capabilities of `@openmaic/renderer` with active pointer and keyboard manipulation.

### Composition and Data Flow

- **Slide Rendering:** It renders slide content using underlying renderers while maintaining strict visual fidelity [packages/@openmaic/editor/package.json:44]()
- **Interaction Layer:** An absolute-positioned transparent interaction overlay captures pointer events, scaling dynamically with current canvas zoom and pan parameters.
- **Selection State & Text Editing:** Tracks active selections and text editing sessions (`editingId`), managing transitions between layout inspection and rich text editing.
- **Empty Element Cleanup:** Automatically detects and removes semantically empty text boxes or labels upon blur to prevent clutter and maintain document hygiene.

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        NL_SURFACE["Interactive Slide Editing Surface"]
        NL_SELECTION["Element Selection & Editing State"]
        NL_CLEANUP["Empty Text Auto-Removal"]
    end

    subgraph "Code_Entity_Space"
        CE_CANVAS["EditableSlideCanvas.tsx"]
        CE_STATE["Internal selection & editingId state"]
        CE_CHECK["isSemanticallyEmptyText() utility"]
    end

    NL_SURFACE --- CE_CANVAS
    NL_SELECTION --- CE_STATE
    NL_CLEANUP --- CE_CHECK
```

Sources: [packages/@openmaic/editor/package.json:1-81]()

---

## Gesture Management via `useEditGesture`

Pointer interactions—including selecting, dragging, resizing, rotating, and marquee selection—are coordinated via the `useEditGesture` hook.

### Implementation Details

- **Drag Threshold:** Implements a strict pixel threshold (`DRAG_THRESHOLD_PX = 2`) to differentiate between simple clicks and drag gestures, preventing accidental shifts [packages/@openmaic/editor/package.json:42-61]().
- **Working Slide State:** Maintains a high-performance local `workingSlide` state during active pointer movement, updating at 60 FPS without committing intermediate changes to the global host store until pointer release.
- **Intent Emission:** On pointer up, the hook synthesizes and dispatches structured edit intents (`element.update` for single elements or `element.updateMany` for multi-selections) to create atomic undo/redo entries.

Sources: [packages/@openmaic/editor/package.json:42-61]()

---

## ProseMirror Text Editing Schema and Commands

Rich text editing within slides relies on a customized ProseMirror schema tailored to PowerPoint layout paradigms.

### Schema Structure

- **Nodes:** Builds upon `prosemirror-schema-basic` and `prosemirror-schema-list`, introducing specialized nodes such as `inlineTextBox`, `textContainer`, and structured paragraph attributes supporting line height, indentation, and alignment.
- **Marks:** Defines specialized formatting marks including `subscript`, `superscript`, `strikethrough`, `underline`, `forecolor`, `backcolor`, `fontsize`, and `letterSpacing`.
- **Runtime Styles:** Injects scoped CSS rules (`EDITOR_REACT_STYLES`) to ensure visual parity between the editing environment and final rendering output.

Sources: [packages/@openmaic/editor/package.json:42-61]()

---

## Shape Label Editing

In-place text editing inside geometric shapes is managed via the `RendererShapeLabelEditor` component.

### Key Capabilities

- **Vertical Alignment Translation:** Converts logical vertical alignment tokens (`top`, `middle`, `bottom`) into corresponding CSS flexbox properties (`flex-start`, `center`, `flex-end`).
- **Flip Coordination:** Integrates with element transform hooks to maintain correct text orientation during horizontal or vertical shape flips.
- **ProseMirror Integration:** Leverages the core ProseMirror schema for robust, multi-line rich text editing inside shape boundaries.

Sources: [packages/@openmaic/editor/package.json:42-61]()

---

# Page: Documentation Site (packages/docs)

# Documentation Site (packages/docs)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/docs/content/docs/configuration.ar.mdx](packages/docs/content/docs/configuration.ar.mdx)
- [packages/docs/content/docs/configuration.ja.mdx](packages/docs/content/docs/configuration.ja.mdx)
- [packages/docs/content/docs/configuration.mdx](packages/docs/content/docs/configuration.mdx)
- [packages/docs/content/docs/configuration.ru.mdx](packages/docs/content/docs/configuration.ru.mdx)
- [packages/docs/content/docs/configuration.zh-cn.mdx](packages/docs/content/docs/configuration.zh-cn.mdx)
- [packages/docs/content/docs/configuration.zh-tw.mdx](packages/docs/content/docs/configuration.zh-tw.mdx)
- [packages/docs/content/docs/deployment.ar.mdx](packages/docs/content/docs/deployment.ar.mdx)
- [packages/docs/content/docs/deployment.ja.mdx](packages/docs/content/docs/deployment.ja.mdx)
- [packages/docs/content/docs/deployment.mdx](packages/docs/content/docs/deployment.mdx)
- [packages/docs/content/docs/deployment.ru.mdx](packages/docs/content/docs/deployment.ru.mdx)
- [packages/docs/content/docs/deployment.zh-cn.mdx](packages/docs/content/docs/deployment.zh-cn.mdx)
- [packages/docs/content/docs/deployment.zh-tw.mdx](packages/docs/content/docs/deployment.zh-tw.mdx)
- [packages/docs/content/docs/getting-started.ar.mdx](packages/docs/content/docs/getting-started.ar.mdx)
- [packages/docs/content/docs/getting-started.ja.mdx](packages/docs/content/docs/getting-started.ja.mdx)
- [packages/docs/content/docs/getting-started.mdx](packages/docs/content/docs/getting-started.mdx)
- [packages/docs/content/docs/getting-started.ru.mdx](packages/docs/content/docs/getting-started.ru.mdx)
- [packages/docs/content/docs/getting-started.zh-cn.mdx](packages/docs/content/docs/getting-started.zh-cn.mdx)

</details>



This page documents the Fumadocs-based documentation site located in the `packages/docs` directory of the OpenMAIC monorepo. It details the structure and processing of MDX content with multi-language support, the integration of the documentation as a Next.js app using App Router, major application routes, and the build scripts enabling its inclusion in the workspace. The focus is on the internal design, data flow, and key abstractions involved in managing and delivering multilingual documentation for OpenMAIC.

---

## 1. Content Architecture & Multilingual Structure

The documentation site leverages the [Fumadocs](https://github.com/fumamido/fumadocs) engine, a Markdown/MDX-based documentation framework built with React/Next.js. OpenMAIC documentation content is stored primarily under `packages/docs/content/docs` and structured as multilingual MDX files. Each documentation topic exists in multiple language variants distinguished by file suffixes:

- English (default): `*.mdx`
- Chinese Simplified: `*.zh-cn.mdx`
- Chinese Traditional: `*.zh-tw.mdx`
- Japanese: `*.ja.mdx`
- Arabic: `*.ar.mdx`
- Russian: `*.ru.mdx`

This pattern supports seamless internationalized documentation delivery, where the site's localization mechanism serves the user the appropriate variant based on locale detection or URL `[packages/docs/content/docs/getting-started.mdx:1-70]()`, `[packages/docs/content/docs/configuration.mdx:1-12]()`.

### MDX Content Topics

Key documentation topics include:

- `getting-started.mdx`: Local setup and running instructions `[packages/docs/content/docs/getting-started.mdx:1-100]()`.
- `configuration.mdx`: Environment variables, provider setups, feature flags `[packages/docs/content/docs/configuration.mdx:1-103]()`.
- `deployment.mdx`: How to deploy on Vercel, Docker, or self-host `[packages/docs/content/docs/deployment.mdx:1-89]()`.

Each of these also has its respective multilingual variants, e.g., `configuration.zh-cn.mdx`, `deployment.ja.mdx` `[packages/docs/content/docs/configuration.zh-cn.mdx:1-12]`, `[packages/docs/content/docs/deployment.ja.mdx:1-15]()`.

### Content Ingestion & Parsing Flow

Fumadocs processes these MDX files using a source loader that parses frontmatter metadata and body content, indexing them for routing and search. The engine supports dynamic extraction of Table of Contents (ToC), localized metadata, and interactive React components embedded in MDX.

```mermaid
graph TD
    MDXFiles["MDXSourceFiles (e.g. getting-started.mdx, configuration.zh-cn.mdx)"] --> MDXSourceParser["MDXSourceParser"]
    MDXSourceParser --> FumadocsEngine["FumadocsEngine (parsing, ToC extraction, React MDX components)"]
    FumadocsEngine --> AppRouter["NextRouterApp (App Router dynamic routes)"]

    classDef default stroke:#000,fill:none;
```

*Diagram 1: Natural Language Space to Code Entity Space for multilingual MDX document ingestion and routing.*

Sources: `[packages/docs/content/docs/getting-started.mdx:1-70]`, `[packages/docs/content/docs/configuration.zh-cn.mdx:1-12]`, `[packages/docs/content/docs/deployment.mdx:1-89]()`

---

## 2. Core Documentation Topics

The documentation site consolidates OpenMAIC-related materials covering key administrative and developer domains, organized into primary topics with multilingual coverage:

| Topic               | Purpose                                                                                     | Key Files (English & Localized)                                  |
|---------------------|---------------------------------------------------------------------------------------------|-----------------------------------------------------------------|
| Getting Started      | Local environment setup, dependency installation, running the development server            | `getting-started.mdx`, `getting-started.ar.mdx`, etc.           |
| Configuration       | Environment variables, server provider setups, feature flags, TTS, ASR, document parsing     | `configuration.mdx`, `configuration.zh-cn.mdx`, etc.           |
| Deployment          | Deployment instructions on popular platforms (Docker, VMs), runtime guides                  | `deployment.mdx`, `deployment.ja.mdx`, etc.                     |

Each topic is routed to via Next.js dynamic route handlers which load the corresponding MDX content, render navigation, and localize the interface based on user-selected or browser-detected locale.

```mermaid
graph TD
    DocSite["DocumentationSiteRouter"] --> GetStartedHandler["RouteHandler: /docs/getting-started"]
    DocSite --> ConfigHandler["RouteHandler: /docs/configuration"]
    DocSite --> DeployHandler["RouteHandler: /docs/deployment"]

    GetStartedHandler --> MDXGettingStarted["MDXLoader: getting-started(.locale).mdx"]
    ConfigHandler --> MDXConfiguration["MDXLoader: configuration(.locale).mdx"]
    DeployHandler --> MDXDeployment["MDXLoader: deployment(.locale).mdx"]

    classDef default stroke:#000,fill:none;
```

*Diagram 2: Main documentation topics mapped to their routing handlers and localized MDX content loaders.*

Sources: `[packages/docs/content/docs/getting-started.mdx:1-70]`, `[packages/docs/content/docs/configuration.mdx:1-137]`, `[packages/docs/content/docs/deployment.mdx:1-89]()`

---

## 3. Application Routes & Fumadocs Integration

### Next.js App Router Integration

The documentation site operates as a Next.js app within the monorepo. It uses the App Router paradigm with dynamic routes to serve localized documentation pages.

- The main route falls under `/docs`.
- Dynamic catch-all route files map URL slugs to MDX files.
- Locale prefixes or domain detection resolve language variants.
- React components and ToC are rendered client-side with Fumadocs UI.

### Route Resolution Workflow

When a user requests a documentation page:

1. The route handler parses the URL slug and extracts locale info.
2. It attempts to load the corresponding localized `.mdx` source from `content/docs`.
3. The Fumadocs MDX loader parses frontmatter (title, description) and body.
4. The React page renders content with interactive components, navigation menus, and active search.

This flow enables static generation or incremental static regeneration to optimize performance.

Sources: `[packages/docs/content/docs/getting-started.mdx:1-100]`, `[packages/docs/content/docs/configuration.mdx:1-38]()`

---

## 4. Build Scripts & Monorepo Integration

### Build & Dependency Management

- The `packages/docs` package is a standard Next.js app.
- Its `package.json` depends on other workspace packages for UI primitives and types.
- Build scripts are integrated into the monorepo pipeline via `pnpm`.
- Static export or server-side rendering support is provided out of the box by Next.js.

### Typical build commands:

```bash
pnpm install
pnpm build
pnpm start
```

These commands install dependencies (including workspace ones), compile TypeScript and MDX content, and start the server `[packages/docs/content/docs/getting-started.mdx:16-24]`, `[packages/docs/content/docs/deployment.mdx:74-80]()`.

### Monorepo Coherence

- Shared TypeScript configurations and ESLint settings are inherited from the root.
- Documentation content is pure MDX, so no separate type generation is needed.
- The build outputs static pages for all localized content, enabling fast global CDN delivery.

Sources: `[packages/docs/content/docs/getting-started.mdx:56-61]`, `[packages/docs/content/docs/deployment.mdx:74-84]()`

---

# Summary

The `packages/docs` serves as the centralized, multilingual documentation site for OpenMAIC, built on top of Fumadocs and Next.js App Router. It organizes content as MDX documents localized by filename suffix, which are parsed and rendered dynamically according to user locale and navigation. Core documentation topics cover onboarding, configuration, and deployment, all integrated smoothly into the monorepo and its build pipeline for continuous deployment and static site generation.

---

# Appendix: Mapping Components and Content Relations

```mermaid
graph TD
    subgraph Content Layer
        GD["getting-started(.locale).mdx"]
        CF["configuration(.locale).mdx"]
        DP["deployment(.locale).mdx"]
    end

    subgraph Parsing Layer
        MDXParser["MDXSourceParser"]
        Fuma["FumadocsEngine"]
    end

    subgraph Application Layer
        RouteHandler["NextAppRouter: /docs/[...slug]"]
        DocPage["DocPage React Component"]
    end

    GD --> MDXParser
    CF --> MDXParser
    DP --> MDXParser

    MDXParser --> Fuma
    Fuma --> RouteHandler
    RouteHandler --> DocPage

    classDef default stroke:#000,fill:none;
```

*Diagram 3: End-to-end flow from localized MDX source documents through parsing to application route handling and React page rendering.*

Sources: `[packages/docs/content/docs/getting-started.mdx:1-70]`, `[packages/docs/content/docs/configuration.mdx:1-137]`, `[packages/docs/content/docs/deployment.mdx:1-89]()`

---

# Sources

- `packages/docs/content/docs/getting-started.mdx:1-70`
- `packages/docs/content/docs/configuration.mdx:1-137`
- `packages/docs/content/docs/configuration.zh-cn.mdx:1-12`
- `packages/docs/content/docs/deployment.mdx:1-89`
- `packages/docs/content/docs/deployment.ja.mdx:1-15`

---

# Page: Package Release & Workspace Invariants

# Package Release & Workspace Invariants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish-packages.yml](.github/workflows/publish-packages.yml)
- [packages/@openmaic/dsl/package.json](packages/@openmaic/dsl/package.json)
- [packages/@openmaic/importer/package.json](packages/@openmaic/importer/package.json)
- [packages/@openmaic/renderer/package.json](packages/@openmaic/renderer/package.json)
- [scripts/check-internal-dependency-ranges.mjs](scripts/check-internal-dependency-ranges.mjs)
- [scripts/check-package-version-bumps.mjs](scripts/check-package-version-bumps.mjs)
- [scripts/openmaic-packages.mjs](scripts/openmaic-packages.mjs)
- [scripts/smoke-test-package-tarballs.mjs](scripts/smoke-test-package-tarballs.mjs)
- [scripts/verify-package-artifacts.mjs](scripts/verify-package-artifacts.mjs)
- [tests/workflows/publish-packages-workflow.test.ts](tests/workflows/publish-packages-workflow.test.ts)

</details>



This page details the processes and configurations governing the release of `@openmaic` packages to npm, along with the invariants maintained within the monorepo workspace. It covers the GitHub Actions workflow for publishing, versioning policies, dependency management rules, artifact verification, and the use of trusted publishing.

## 1. Package Release Workflow (`publish-packages.yml`)

The `@openmaic` package family (e.g., `@openmaic/dsl`, `@openmaic/renderer`) is published to npm via the `.github/workflows/publish-packages.yml` GitHub Actions workflow [./github/workflows/publish-packages.yml:1-486](). This workflow is designed to ensure that releases are controlled, verified, and secure.

### 1.1. Trigger Conditions

The workflow is triggered by two main events:
*   **Push to `main`**: When changes are pushed to the `main` branch that modify any `package.json` file within the `packages/@openmaic/*` directories [./github/workflows/publish-packages.yml:41-52](). This is the primary mechanism for initiating a release.
*   **Manual `workflow_dispatch`**: A manual trigger is available via the GitHub Actions tab, allowing for dry runs or forced publishes. A `dry_run` input parameter controls whether actual publishing occurs [./github/workflows/publish-packages.yml:53-58]().

### 1.2. Concurrency Control

To prevent race conditions where multiple runs might attempt to publish the same version, the workflow uses a concurrency group `publish-openmaic` [./github/workflows/publish-packages.yml:62-64](). This ensures only one publication process runs at a time for the entire repository.

### 1.3. Security Boundary and Job Structure

The release process is split into two main jobs: `validate` and `publish`, with a `mark` job for tagging. This separation forms a critical security boundary:
*   **`validate` job**: This job performs all steps that involve executing third-party code (e.g., `pnpm install`, package builds, tests). It runs with minimal permissions (`contents: read`) and no write scope or git credentials [./github/workflows/publish-packages.yml:79-85](). Its primary output is a set of immutable tarballs and their SHA256 digests.
*   **`publish` job**: This job receives the pre-built, pre-validated tarballs and their digests from the `validate` job. It verifies these digests before publishing the exact files to npm. Crucially, this job does *not* run `pnpm install` or build code, preventing supply chain attacks where build scripts might tamper with the published artifacts [./github/workflows/publish-packages.yml:70-75](). This job runs in the `release` environment, which is restricted to the `main` branch and configured for trusted publishing.
*   **`mark` job**: This job creates Git tags (`@openmaic/<name>@<version>`) on the repository after successful publication to npm. These tags are markers of a release, not triggers [./github/workflows/publish-packages.yml:439-484]().

#### Diagram: Package Release Workflow

```mermaid
graph TD
    A[Push to main or Manual Trigger] --> B{publish-packages.yml Workflow};

    subgraph "validate Job (ubuntu-latest)"
        B -- "Triggers" --> C[Checkout Repository];
        C --> D[Setup pnpm & Node.js];
        D --> E[Validate Package Versions (scripts/check-package-version-bumps.mjs)];
        E --> F[pnpm install --frozen-lockfile];
        F --> G[Build @openmaic packages];
        G --> H[Verify Build Did Not Rewrite Tracked Files];
        H --> I[Run Package Tests (incl. storage-pg-contract)];
        I --> J[Pack @openmaic packages (npm pack)];
        J --> K[Verify Package Artifacts (scripts/verify-package-artifacts.mjs)];
        K --> L[Smoke Test Tarballs (scripts/smoke-test-package-tarballs.mjs)];
        L --> M[Upload Artifacts (tarballs, digests)];
    end

    subgraph "publish Job (ubuntu-latest, release environment)"
        M -- "Artifacts" --> N[Download Artifacts];
        N --> O[Verify Artifact Digests (scripts/verify-package-artifacts.mjs)];
        O --> P[Configure npm for Trusted Publishing];
        P --> Q[Registry Preflight & Publish Validated Tarballs (npm publish)];
        Q --> R[Output Published Versions];
    end

    subgraph "mark Job (ubuntu-latest)"
        R -- "Published Versions" --> S[Download Artifacts];
        S --> T[Write Missing Release Markers (git tag)];
    end

    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
    style J fill:#fff,stroke:#333,stroke-width:2px
    style K fill:#fff,stroke:#333,stroke-width:2px
    style L fill:#fff,stroke:#333,stroke-width:2px
    style M fill:#fff,stroke:#333,stroke-width:2px
    style N fill:#fff,stroke:#333,stroke-width:2px
    style O fill:#fff,stroke:#333,stroke-width:2px
    style P fill:#fff,stroke:#333,stroke-width:2px
    style Q fill:#fff,stroke:#333,stroke-width:2px
    style R fill:#fff,stroke:#333,stroke-width:2px
    style S fill:#fff,stroke:#333,stroke-width:2px
    style T fill:#fff,stroke:#333,stroke-width:2px
```
Sources:
*   [./github/workflows/publish-packages.yml:1-486]()

## 2. Version Bump Gates

A critical invariant for package releases is that a package's version in its `package.json` manifest is the sole source of truth for its release intent [./github/workflows/publish-packages.yml:10-15](). Merging a version bump to `main` is what triggers a release.

### 2.1. `check-package-version-bumps.mjs`

The `scripts/check-package-version-bumps.mjs` script enforces versioning rules in two modes:
*   **Diff mode (merge-time gate)**: Used in CI to ensure that if publishable inputs of a package have changed between a base ref and HEAD, its version must have been bumped. It prevents accidental releases of unchanged code or unreleased changes [./scripts/check-package-version-bumps.mjs:56-57]().
*   **Release mode (pre-publish gate)**: Used in the `publish-packages.yml` workflow to verify that the version in `package.json` is strictly greater than the latest version published on npm. It also prevents reusing or downgrading a published version [./scripts/check-package-version-bumps.mjs:58]().

The script considers "publishable input" as files under the package directory, with specific ignorable files and directories [./scripts/check-package-version-bumps.mjs:8-47](). It parses semver versions, including prerelease identifiers, and compares them to determine precedence [./scripts/check-package-version-bumps.mjs:121-174]().

#### Diagram: Version Bump Check Logic

```mermaid
graph TD
    A[Start Version Check] --> B{Mode?};

    B -- "Diff Mode (CI)" --> C[Get Base Ref & HEAD];
    C --> D[For each @openmaic package];
    D --> E{Publishable inputs changed between Base and HEAD?};
    E -- "Yes" --> F{Package version bumped in HEAD vs Base?};
    F -- "No" --> G[Error: Version not bumped for changed inputs];
    F -- "Yes" --> H[Continue];
    E -- "No" --> H;
    D --> D;
    H --> I[All checks passed];

    B -- "Release Mode (Publish Workflow)" --> J[For each @openmaic package];
    J --> K[Get current version from package.json];
    K --> L[Fetch latest version from npm registry];
    L --> M{Current version > Registry version?};
    M -- "No" --> N[Error: Version not strictly greater than published];
    M -- "Yes" --> O[Continue];
    J --> J;
    O --> P[All checks passed];

    G --> Q[Fail];
    N --> Q;
    I --> R[Success];
    P --> R;
```
Sources:
*   [./scripts/check-package-version-bumps.mjs:1-685]()
*   [./github/workflows/publish-packages.yml:118-120]()

## 3. Workspace Dependency Rules (`workspace:^`)

Within the OpenMAIC monorepo, internal dependencies between `@openmaic` packages adhere to strict rules to ensure proper deduplication and avoid runtime issues.

### 3.1. `workspace:^` for Internal Dependencies

All internal `@openmaic` package dependencies (e.g., `@openmaic/renderer` depending on `@openmaic/dsl`) must use the `workspace:^` specifier in their `dependencies` field [./scripts/check-internal-dependency-ranges.mjs:10-17]().
*   **Why `workspace:^`**: When pnpm publishes packages, `workspace:*` is translated into an *exact* version pin. This would lead to consumers installing multiple copies of a shared dependency like `@openmaic/dsl` if different dependents were released at different times. Since `@openmaic/dsl` carries schemas, validators, and version constants, having multiple copies can lead to validation inconsistencies. `workspace:^` publishes as `^<version>`, allowing package managers to deduplicate to a single compatible version.
*   **Exactly once, in `dependencies`**: An owned `@openmaic` package must be declared as a dependency of another *exactly once*, and only in the `dependencies` field. It is forbidden in `peerDependencies` or `optionalDependencies` [./scripts/check-internal-dependency-ranges.mjs:18-30](). This prevents secondary, tighter constraints that could override the `^` range and force duplicate installations.

### 3.2. `check-internal-dependency-ranges.mjs`

The `scripts/check-internal-dependency-ranges.mjs` script enforces these rules:
*   It iterates through all `OPENMAIC_PACKAGES` [./scripts/openmaic-packages.mjs:34-42]() and verifies that any declared dependency on another `@openmaic` package uses `workspace:^` [./scripts/check-internal-dependency-ranges.mjs:69-83]().
*   It checks that no owned `@openmaic` package appears in `peerDependencies` or `optionalDependencies` [./scripts/check-internal-dependency-ranges.mjs:85-95]().
*   It cross-references declared dependencies against the `INTERNAL_DEPENDENTS` map [./scripts/openmaic-packages.mjs:45-52]() to ensure consistency and prevent silent removal of dependencies [./scripts/check-internal-dependency-ranges.mjs:98-134]().
*   It also forbids owned packages in `devDependencies` to prevent situations where a package might build against a dependency but not declare it for consumers [./scripts/check-internal-dependency-ranges.mjs:139-144]().

Example from `package.json`:
```json
// packages/@openmaic/renderer/package.json
{
  "name": "@openmaic/renderer",
  "dependencies": {
    "@openmaic/dsl": "workspace:^",
    "@openmaic/geometry": "workspace:^"
  }
}
```
[packages/@openmaic/renderer/package.json:85-94]()

Sources:
*   [./scripts/check-internal-dependency-ranges.mjs:1-159]()
*   [./scripts/openmaic-packages.mjs:1-214]()
*   [./packages/@openmaic/renderer/package.json:85-94]()
*   [./packages/@openmaic/importer/package.json:49-50]()
*   [./packages/@openmaic/dsl/package.json:1-55]()

## 4. Tarball Digests and Smoke Tests

To ensure the integrity and correctness of published packages, the release workflow includes steps for generating and verifying tarball digests, and performing smoke tests.

### 4.1. Tarball Digests (`verify-package-artifacts.mjs`)

The `scripts/verify-package-artifacts.mjs` script is responsible for:
*   **Generating SHA256 checksums**: After packages are packed (`npm pack`), this script calculates SHA256 digests for each `.tgz` file and writes them to a `SHA256SUMS` file [./scripts/verify-package-artifacts.mjs:67-74]().
*   **Verifying checksums**: In the `publish` job, before any `npm publish` command, this script re-verifies the SHA256 digests of the downloaded artifacts against the `SHA256SUMS` file. This ensures that the tarballs have not been tampered with during artifact transfer [./scripts/verify-package-artifacts.mjs:76-102]().
*   **Artifact set assertion**: It also asserts that the artifact directory contains exactly the expected set of tarballs and the `SHA256SUMS` file, and that each tarball's internal `package.json` matches the expected name and version [./scripts/verify-package-artifacts.mjs:34-64]().

### 4.2. Smoke Tests (`smoke-test-package-tarballs.mjs`)

The `scripts/smoke-test-package-tarballs.mjs` script performs a crucial post-packing validation:
*   **Dependency range validation**: It reads the `package.json` from *within* the generated tarballs to verify that internal dependencies (especially `@openmaic/dsl`) are published with the correct `^<version>` range, not an exact pin [./scripts/smoke-test-package-tarballs.mjs:58-84](). This is a stronger check than source-level validation because it confirms what actually gets packed.
*   **Consumer installation simulation**: It creates a temporary directory, sets up a `package.json` that depends on the local tarball files (using `file:` protocol), and runs `npm install` [./scripts/smoke-test-package-tarballs.mjs:124-146](). This simulates how a consumer would install the packages.
*   **Basic import and usage**: It then creates a `smoke.mjs` file that attempts to import and use key exports from each `@openmaic` package (e.g., `RUNTIME_DSL_VERSION` from `@openmaic/dsl`, `SlideCanvas` from `@openmaic/renderer`). This verifies that the package entry points are correct and basic functionality is accessible [./scripts/smoke-test-package-tarballs.mjs:149-161]().

Sources:
*   [./scripts/verify-package-artifacts.mjs:1-116]()
*   [./scripts/smoke-test-package-tarballs.mjs:1-207]()
*   [./github/workflows/publish-packages.yml:300-301]()
*   [./github/workflows/publish-packages.yml:303-304]()
*   [./github/workflows/publish-packages.yml:339-340]()

## 5. Trusted Publishing

OpenMAIC leverages npm's trusted publishing feature to enhance the security of package releases.

### 5.1. OIDC Authentication

Instead of long-lived npm tokens, the `publish` job authenticates with npm using a short-lived OIDC credential. This credential is:
*   Issued by GitHub Actions.
*   Scoped to the specific workflow (`publish-packages.yml`).
*   Scoped to the `release` environment.
*   Valid only for the duration of the job.

This eliminates the need to store, rotate, or protect sensitive npm tokens, significantly reducing the risk of token leakage [./github/workflows/publish-packages.yml:35-39]().

### 5.2. Repository Setup

For trusted publishing to work, the following npm and GitHub repository configurations are required:
*   An npm organization `openmaic` must own the `@openmaic` scope.
*   A GitHub Environment named `release` must exist, with deployment branch rules allowing *only* `main`.
*   Each `@openmaic/*` package on npm must be configured for trusted publishing, specifying:
    *   `GitHub Actions` as the publisher.
    *   Repository: `THU-MAIC/OpenMAIC`.
    *   Workflow: `publish-packages.yml`.
    *   Environment: `release`.
    *   "Allow npm publish" enabled.

This setup ensures that only authorized runs of the specified workflow from the `main` branch can publish packages [./github/workflows/publish-packages.yml:29-39]().

Sources:
*   [./github/workflows/publish-packages.yml:29-39]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/pr-reminders.mjs](.github/scripts/pr-reminders.mjs)
- [.github/scripts/pr-reminders.test.mjs](.github/scripts/pr-reminders.test.mjs)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/pr-reminders.yml](.github/workflows/pr-reminders.yml)
- [.github/workflows/storage-pg-contract.yml](.github/workflows/storage-pg-contract.yml)
- [components/classroom/ClassroomSurface.tsx](components/classroom/ClassroomSurface.tsx)
- [lib/classroom/use-edit-mode-freshness.ts](lib/classroom/use-edit-mode-freshness.ts)
- [lib/store/known-scenes.ts](lib/store/known-scenes.ts)
- [lib/utils/stage-storage.ts](lib/utils/stage-storage.ts)
- [playwright.config.ts](playwright.config.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [scripts/ci-run-parallel.sh](scripts/ci-run-parallel.sh)
- [tests/classroom/edit-mode-freshness.test.ts](tests/classroom/edit-mode-freshness.test.ts)
- [tests/workflows/app-pg-contract.test.ts](tests/workflows/app-pg-contract.test.ts)

</details>



The OpenMAIC testing infrastructure ensures system reliability across its complex components including the generation pipeline, UI, multi-agent orchestration, and storage backends. The testing strategy is multi-layered, combining fast unit tests for internal logic validation, browser-driven end-to-end (E2E) tests simulating real user scenarios, specialized AI evaluation frameworks for grading generated content, and a robust continuous integration/deployment (CI/CD) pipeline for quality gating.

For in-depth coverage of each area, please refer to the child pages:
- Unit Tests: [Unit Tests (#12.1)]
- End-to-End Tests: [End-to-End Tests (#12.2)]
- AI Evaluation Framework: [Evaluation Framework (#12.3)]
- CI/CD & Package Publishing: [CI/CD & Package Publishing (#12.4)]

---

### Testing Architecture Overview

OpenMAIC’s testing environment is organized into four main layers, each targeting different aspects of the system. This layered approach is orchestrated by GitHub Actions CI workflows, ensuring consistent validation on code pushes and pull requests.

| Layer              | Tool          | Scope                                               | Command                   |
|--------------------|---------------|----------------------------------------------------|---------------------------|
| **Unit Testing**    | Vitest        | Core business logic, state management, package utilities | `pnpm test`               |
| **End-to-End**      | Playwright    | Full UI workflows, multi-agent interactions, browser rendering | `pnpm test:e2e`           |
| **Contract Testing**| Vitest + Smoke Tests | Validating storage implementations and package tarball integrity | `pnpm --filter @openmaic/storage test` |
| **Evaluation**      | Custom Harness | AI-driven scoring of generated classroom content via VLMs and LLMs | `pnpm eval:pbl-v2-planner` and other `pnpm eval:*` |

This combination ensures fast feedback on logic errors, comprehensive integration coverage, and continuous validation of AI output quality.

Sources: [.github/workflows/ci.yml:42-140](), [.github/workflows/storage-pg-contract.yml:22-66]()

---

### Unit Tests

Unit tests use the Vitest framework to validate isolated logic and core library correctness without requiring browser environments. The unit test suite covers package logic, state management, generation pipelines, and schema contracts.

For full details, see [Unit Tests (#12.1)].

Sources: [.github/workflows/ci.yml:132-159](), [.github/workflows/storage-pg-contract.yml:79-123]()

---

### End-to-End Tests

E2E tests employ Playwright to simulate real web browser user interactions within the integrated classroom environment. These tests validate multi-agent interaction workflows, visual rendering correctness across rich components like the lesson stage, chat interfaces, and whiteboard, and browser compatibility primarily through Chromium during CI runs.

Run with `pnpm test:e2e`.

For details, see [End-to-End Tests (#12.2)].

Sources: [playwright.config.ts:1-58]()

---

### Evaluation Framework

OpenMAIC integrates an evaluation framework designed for automated assessment of AI generations using Vision-Language Models (VLMs) and Language Models (LLMs). This framework facilitates whiteboard layout scoring, outline language evaluation, orchestration regression testing, and planner evaluation.

For comprehensive coverage, see [Evaluation Framework (#12.3)].

Sources: [.github/workflows/storage-pg-contract.yml:22-123]()

---

### CI/CD & Package Publishing

OpenMAIC employs GitHub Actions workflows to safeguard code quality on every push or pull request targeting crucial branches like `main`. The CI pipeline includes linting, type checking, unit tests, version bump verification, and PostgreSQL contract tests running against a real Postgres service container.

For full workflow documentation, see [CI/CD & Package Publishing (#12.4)].

Sources: [.github/workflows/ci.yml:1-159](), [.github/workflows/storage-pg-contract.yml:1-123]()

---

### System Entity Mapping Diagrams

These diagrams map testing concepts in natural language to specific code artifacts and configuration files within the OpenMAIC codebase.

#### Diagram: Testing Domain to Code Entity Map
```mermaid
graph LR
    subgraph "Natural Language Space"
        direction LR
        T1["Unit Logic Suite"]
        T2["E2E Test Configuration"]
        T3["Database Contract Suite"]
        T4["App PostgreSQL Contracts"]
    end

    subgraph "Code Entity Space"
        direction LR
        E1["ci.yml"]
        E2["playwright.config.ts"]
        E3["storage-pg-contract.yml"]
        E4["app-pg-contract.test.ts"]
    end

    T1 --- E1
    T2 --- E2
    T3 --- E3
    T4 --- E4
```
Sources: [.github/workflows/ci.yml:42-67](), [playwright.config.ts:1-35](), [.github/workflows/storage-pg-contract.yml:22-88](), [tests/workflows/app-pg-contract.test.ts:11-20]()

#### Diagram: Workflow and Task Execution Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        direction TB
        JOB_LINT["Lint & Typecheck Job"]
        JOB_CONTRACT["Storage PG Contract Job"]
        JOB_REMIND["Stuck PR Reminders"]
    end

    subgraph "Code Entity Space"
        direction TB
        CMD_LINT[".github/workflows/ci.yml"]
        CMD_CONTRACT[".github/workflows/storage-pg-contract.yml"]
        CMD_REMIND[".github/workflows/pr-reminders.yml"]
    end

    JOB_LINT --> CMD_LINT
    JOB_CONTRACT --> CMD_CONTRACT
    JOB_REMIND --> CMD_REMIND
```
Sources: [.github/workflows/ci.yml:63-67](), [.github/workflows/storage-pg-contract.yml:22-25](), [.github/workflows/pr-reminders.yml:29-32]()

---

This page serves as an overview and coordination point for understanding OpenMAIC’s testing ecosystem. For detailed instructions, coverage reports, configuration, and running tests, consult the related child pages in this section.

---

# Page: Unit Tests

# Unit Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eslint.config.mjs](eslint.config.mjs)
- [lib/pbl/v2/agents/evaluator.ts](lib/pbl/v2/agents/evaluator.ts)
- [lib/pbl/v2/agents/instructor.ts](lib/pbl/v2/agents/instructor.ts)
- [lib/pbl/v2/agents/simulator.ts](lib/pbl/v2/agents/simulator.ts)
- [lib/server/usage-storage.ts](lib/server/usage-storage.ts)
- [packages/@openmaic/generation/snippets/interactive-observation.md](packages/@openmaic/generation/snippets/interactive-observation.md)
- [packages/@openmaic/generation/test/interactive-prompt-examples.test.ts](packages/@openmaic/generation/test/interactive-prompt-examples.test.ts)
- [tests/generation/interactive-observation-contract.test.ts](tests/generation/interactive-observation-contract.test.ts)
- [tests/pbl/v2/evaluator.test.ts](tests/pbl/v2/evaluator.test.ts)
- [tests/pbl/v2/runtime-llm-entry.test.ts](tests/pbl/v2/runtime-llm-entry.test.ts)
- [tests/persistence/_material-library-scenarios.ts](tests/persistence/_material-library-scenarios.ts)
- [tests/pg-contract-database.ts](tests/pg-contract-database.ts)
- [tests/server/generation-runs.pg.test.ts](tests/server/generation-runs.pg.test.ts)
- [vitest.config.ts](vitest.config.ts)

</details>



The OpenMAIC unit test suite is built on **Vitest** and is designed to verify the integrity of core logic, state management, provider configurations, lint guards, database-backed contract suites, and agentic runtimes without requiring a full browser environment or live API connections. The suite ensures that data flows correctly between server-side configurations and client-side stores, that utility functions for settings validation, AI routing, and storage contracts behave as expected, and that key packages respect architectural constraints.

---

## Test Infrastructure and Execution

The testing environment leverages Vitest’s configuration (`[vitest.config.ts:1-14]()`) and worker-isolated database provisioning (`[tests/pg-contract-database.ts:1-51]()`) to achieve isolated, reproducible test scenarios across multiple layers.

### Running Tests

To run the unit test suite:

- **Run all tests:**

  ```bash
  pnpm test
  ```

  This is configured in the CI pipeline [.github/workflows/ci.yml:134-134]().

- **Run tests scoped to a specific workspace package:**

  ```bash
  pnpm --filter @openmaic/importer test
  pnpm --filter @openmaic/dsl test
  pnpm --filter @openmaic/generation test
  ```

  These are also invoked in CI [.github/workflows/ci.yml:136-146]().

- **Package Tarball Smoke Test:**

  To verify that package contents are valid and consistent after publishing:

  ```bash
  node scripts/smoke-test-package-tarballs.mjs
  ```

  Invoked in CI for additional assurance [.github/workflows/ci.yml:83-87](), [scripts/smoke-test-package-tarballs.mjs:1-16]().

Sources: [vitest.config.ts:1-14](), [tests/pg-contract-database.ts:1-51](), [.github/workflows/ci.yml:83-146]()

---

## PG-Backed Contract Suites

To prevent transaction locking and connection starvation across parallel Vitest workers running `*.pg.test.ts` suites, OpenMAIC uses a per-worker database derivation pattern in `[tests/pg-contract-database.ts:20-51]()`. Each test worker connects to its own isolated database (`<database>_w<VITEST_POOL_ID>`), ensuring concurrent execution of server-side state tests (such as generation runs and material libraries) without advisory lock contention.

### PG-Backed Generation Run Contract Execution Flow

```mermaid
graph TD
  subgraph "Test_Execution_Space"
    GRT["tests/server/generation-runs.pg.test.ts"]
    PCD["tests/pg-contract-database.ts"]
  end

  subgraph "Database_Infrastructure"
    CLI["Client"]
    DB["pg_database"]
    WDB["Database_wVITEST_POOL_ID"]
  end

  subgraph "Server_Operations"
    CGR["createGenerationRun()"]
    EGR["executeGenerationRun()"]
    RNR["startGenerationRunner()"]
  end

  GRT --> PCD
  PCD --> CLI
  CLI --> DB
  DB --> WDB
  WDB --> CGR
  CGR --> EGR
  EGR --> RNR
```

Sources: [tests/pg-contract-database.ts:20-51](), [tests/server/generation-runs.pg.test.ts:35-78](), [tests/persistence/_material-library-scenarios.ts:92-125]()

---

## Core Coverage Areas

### 1. Settings Store & Provider Validation

Unit tests in `tests/store/settings-validation.test.ts` thoroughly exercise pure validation functions in `lib/store/settings-validation.ts`:

- `isProviderUsable` tests multiple scenarios: client API key provision, server-configured provider setup, keyless providers requiring explicit `baseUrl`, and operator force-disabling (`serverDisabled` flag).
- `validateProvider` tests fallback order and default provider id logic, including re-pointing away from disabled providers.
- `resolveSelectedModel` enforces the invariant that a usable provider must have a selected concrete model, falling back to the first available.
- `isLLMProviderConfigured` and `hasUsableLLMProvider` assert the provider usability state.

Sources: [lib/store/settings-validation.ts:25-130](), [tests/store/settings-validation.test.ts:1-290]()

---

### 2. Single-LLM-Entry-Point Lint Guard

To enforce architectural constraints preventing direct AI SDK imports (which would bypass usage accounting, kill switches, and thinking resolution), OpenMAIC employs an executable ESLint test suite verified by Vitest and configured in `[eslint.config.mjs:1-24]()`.

The lint guard:
- Blocks all static and dynamic import forms of `'ai'` (`[eslint.config.mjs:13-24]()`).
- Respects explicit exemptions for the LLM entry point itself (`lib/ai/llm.ts`), eval harnesses, and test files (`[eslint.config.mjs:30-59]()`).
- Enforces package boundaries by disallowing `@/` imports in isolated packages like `@openmaic/renderer` and `@openmaic/storage` (`[eslint.config.mjs:100-142]()`).

Sources: [eslint.config.mjs:1-142](), [tests/lint-llm-entry-guard.test.ts:1-121]()

---

### 3. PBL v2 Agent Runtimes and Evaluator Tests

The Project-Based Learning (PBL) v2 module's unit tests cover multiple agent runtimes, prompt templates, and evaluation pipelines:

- **Evaluator Agent Testing:** `[tests/pbl/v2/evaluator.test.ts:114-170]()` exercises public API exports (`runTaskEvaluation`, `runMilestoneEvaluation`, `runFinalEvaluation`) and error handling paths (`NOT_FOUND` yields when milestones or microtasks are missing), while `[tests/pbl/v2/evaluator.test.ts:173-199]()` tests structured JSON extraction.
- **Runtime LLM Entry Enforcement:** `[tests/pbl/v2/runtime-llm-entry.test.ts:187-203]()` ensure that the Instructor and Simulator agents invoke LLM calls strictly through wrapper entry points (`streamLLM` / `callLLM` in `[lib/pbl/v2/agents/evaluator.ts:46-48]()`), preserving thinking config integrity and usage metrics.

### Evaluator Agent & Mock Language Model Execution Flow

```mermaid
graph TD
  subgraph "Test_Execution_Space"
  EVT["tests/pbl/v2/evaluator.test.ts"]
  RTE["tests/pbl/v2/runtime-llm-entry.test.ts"]
  end

  subgraph "Evaluator_Agent_Space"
  RTEVAL["runTaskEvaluation()"]
  RMEVAL["runMilestoneEvaluation()"]
  RFEVAL["runFinalEvaluation()"]
  end

  subgraph "Mock_AI_Layer"
  MLM["MockLanguageModelV3"]
  SLLM["streamLLM()"]
  end

  EVT --> RTEVAL
  EVT --> RMEVAL
  EVT --> RFEVAL
  RTE --> RTEVAL
  RTEVAL --> SLLM
  SLLM --> MLM
```

Sources: [tests/pbl/v2/evaluator.test.ts:1-199](), [tests/pbl/v2/runtime-llm-entry.test.ts:1-203](), [lib/pbl/v2/agents/evaluator.ts:44-50]()

---

### 4. Interactive Scene Observation Contracts

Unit tests in `[tests/generation/interactive-observation-contract.test.ts:16-69]()` verify that interactive scene content generation correctly injects the observation contract (`[packages/@openmaic/generation/snippets/interactive-observation.md:1-57]()`) across all simulation, diagram, code, game, and 3D widget types.

Sources: [tests/generation/interactive-observation-contract.test.ts:1-69](), [packages/@openmaic/generation/snippets/interactive-observation.md:1-57]()

---

## Summary

The OpenMAIC Vitest-based unit test suite comprehensively covers:

| Coverage Area                      | Key Files                                    | Purpose                                                |
|----------------------------------|----------------------------------------------|--------------------------------------------------------|
| Provider Validation & Settings    | `tests/store/settings-validation.test.ts`   | Ensures valid LLM provider config and model selection  |
| LLM Entry-Point Lint Guard        | `tests/lint-llm-entry-guard.test.ts`         | Enforces AI SDK import restrictions                     |
| PG-Backed Contract Suites         | `tests/server/generation-runs.pg.test.ts`   | Validates PostgreSQL persistence & worker isolation     |
| PBL v2 Agent Runtime & Evaluator  | `tests/pbl/v2/evaluator.test.ts`              | Validates evaluation streaming & JSON parsing           |
| Interactive Observation Contract  | `tests/generation/interactive-observation-contract.test.ts` | Validates widget state projection contracts |

Sources: [vitest.config.ts:1-14](), [tests/server/generation-runs.pg.test.ts:1-75](), [tests/pbl/v2/evaluator.test.ts:1-199]()

---

## References

- Vitest configuration and PG contract database isolation [vitest.config.ts:1-14](), [tests/pg-contract-database.ts:1-51]()
- ESLint dynamic AI SDK import ban and package boundary enforcement [eslint.config.mjs:1-142]()
- Settings validation pure functions and their tests [lib/store/settings-validation.ts:25-130](), [tests/store/settings-validation.test.ts:1-290]()
- LLM entry-point lint guard tests blocking direct `import 'ai'` [tests/lint-llm-entry-guard.test.ts:1-121]()
- PBL v2 runtime entry and evaluator tests [tests/pbl/v2/evaluator.test.ts:1-199](), [tests/pbl/v2/runtime-llm-entry.test.ts:1-203]()
- Interactive observation contract validation tests [tests/generation/interactive-observation-contract.test.ts:1-69]()

---

# Page: End-to-End Tests

# End-to-End Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/pr-reminders.mjs](.github/scripts/pr-reminders.mjs)
- [.github/scripts/pr-reminders.test.mjs](.github/scripts/pr-reminders.test.mjs)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/pr-reminders.yml](.github/workflows/pr-reminders.yml)
- [.github/workflows/storage-pg-contract.yml](.github/workflows/storage-pg-contract.yml)
- [components/classroom/ClassroomSurface.tsx](components/classroom/ClassroomSurface.tsx)
- [components/scene-renderers/pbl/v3/conversation-scroll.tsx](components/scene-renderers/pbl/v3/conversation-scroll.tsx)
- [components/scene-renderers/pbl/v3/conversation.tsx](components/scene-renderers/pbl/v3/conversation.tsx)
- [components/scene-renderers/pbl/v3/use-project-editor.ts](components/scene-renderers/pbl/v3/use-project-editor.ts)
- [components/scene-renderers/pbl/v3/workbench-panel.tsx](components/scene-renderers/pbl/v3/workbench-panel.tsx)
- [components/scene-renderers/pbl/v3/workbench.css](components/scene-renderers/pbl/v3/workbench.css)
- [components/workbench/chat/autoscroll.ts](components/workbench/chat/autoscroll.ts)
- [e2e/fixtures/interactive-host-stubs.ts](e2e/fixtures/interactive-host-stubs.ts)
- [e2e/tests/interactive-fullscreen-clipping.spec.ts](e2e/tests/interactive-fullscreen-clipping.spec.ts)
- [e2e/tests/interactive-fullscreen-host.spec.ts](e2e/tests/interactive-fullscreen-host.spec.ts)
- [e2e/tests/pbl-v3-conversation.spec.ts](e2e/tests/pbl-v3-conversation.spec.ts)
- [e2e/tests/pbl-v3-onboarding.spec.ts](e2e/tests/pbl-v3-onboarding.spec.ts)
- [lib/classroom/use-edit-mode-freshness.ts](lib/classroom/use-edit-mode-freshness.ts)
- [lib/edit/visible-client-rect.ts](lib/edit/visible-client-rect.ts)
- [lib/pbl/v3/conversation.ts](lib/pbl/v3/conversation.ts)
- [lib/server/pbl-v3/guided-review.ts](lib/server/pbl-v3/guided-review.ts)
- [lib/server/pbl-v3/skills.ts](lib/server/pbl-v3/skills.ts)
- [lib/server/pbl-v3/stage-progress.ts](lib/server/pbl-v3/stage-progress.ts)
- [lib/store/known-scenes.ts](lib/store/known-scenes.ts)
- [lib/utils/stage-storage.ts](lib/utils/stage-storage.ts)
- [playwright.config.ts](playwright.config.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [scripts/ci-run-parallel.sh](scripts/ci-run-parallel.sh)
- [tests/classroom/edit-mode-freshness.test.ts](tests/classroom/edit-mode-freshness.test.ts)
- [tests/workflows/app-pg-contract.test.ts](tests/workflows/app-pg-contract.test.ts)

</details>



The OpenMAIC end-to-end (E2E) test suite is implemented with [Playwright](https://playwright.dev/) to rigorously validate the entire user journey—from initial classroom requirement input, through multi-stage content generation, interactive classroom session playback, AI-powered editing, and Project-Based Learning (PBL v3) runtime flows [playwright.config.ts:1-58](). This test suite ensures the correct integration of the Next.js frontend, backend server endpoints, client-side Zustand stores, and orchestration logic under controlled, repeatable scenarios.

---

## 1. Test Infrastructure & Fixtures

### Configuration & Runner Setup

The test runner is configured via `playwright.config.ts`, targeting Chromium with dedicated worker concurrency in CI and local environments [playwright.config.ts:1-33](). The `webServer` option automatically boots the application (`pnpm dev` locally or `pnpm start` in CI) with required environment variables such as `NEXT_PUBLIC_MAIC_EDITOR_ENABLED=true` [playwright.config.ts:34-57]().

- **Fixtures & Mocking**: The test infrastructure extends Playwright's `test` with custom fixtures like `mockApi` and `learningEvents` to isolate tests from real LLM API calls and flaky external services [e2e/fixtures/mock-api.ts:10-86](), [e2e/fixtures/pbl-learning-events.ts:1-50]().
- **Settings Storage**: LocalStorage seeding injects user settings, provider API keys, and preferences from test data helpers like `createSettingsStorage()` [e2e/fixtures/test-data/settings.ts:13-27]().

### Mock API Pattern

The `MockApi` class centralizes route interception and stubbing for core generation endpoints [e2e/fixtures/mock-api.ts:10-86]():

| Method / Route Pattern | Response Type | Purpose |
|------------------------|---------------|---------|
| `**/api/generate/scene-outlines-stream` | SSE Stream | Streams incremental outline chunks during course generation [e2e/fixtures/mock-api.ts:14-34]() |
| `**/api/generate/scene-content` | JSON | Supplies full scene content after outline review and acceptance [e2e/fixtures/mock-api.ts:37-49]() |
| `**/api/generate/scene-actions` | JSON | Responds with scripted stage timeline actions and agent directives [e2e/fixtures/mock-api.ts:50-67]() |
| `**/api/server-providers` | JSON | Returns provider configuration stubs [e2e/fixtures/mock-api.ts:81-86]() |

Sources: [playwright.config.ts:1-58](), [e2e/fixtures/mock-api.ts:10-86](), [e2e/fixtures/test-data/settings.ts:13-27]()

---

## 2. Page Objects & Server Seeding

The testing codebase employs the Page Object Model (POM) pattern alongside server document seeding helpers to set up test states reliably.

- **`seedServerDocument()` & `uniqueStageId()`**: Instead of relying solely on browser IndexedDB evaluation, modern E2E tests seed server-backed documents directly via `seedServerDocument(page, payload)` using unique stage IDs [e2e/tests/pbl-v3-conversation.spec.ts:3-4]().
- **Page Objects**:
  - `HomePage`: Interacts with requirement inputs and submission forms [e2e/tests/full-happy-path.spec.ts:23-36]().
  - `GenerationPreviewPage`: Monitors outline generation progress and confirms redirection to the classroom surface [e2e/tests/full-happy-path.spec.ts:40-47]().
  - `ClassroomPage`: Controls scene sidebar navigation, switching, and roundtable interactions [e2e/tests/classroom-interaction.spec.ts:148-150]().

### Data Flow: Natural Language Space to Code Entity Space

The following mermaid diagram bridges natural language test specifications to concrete code entities in the test and storage layers:

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL1["User types course requirement"]
        NL2["Review generated course outline"]
        NL3["Interact with PBL v3 Python Lab"]
    end

    subgraph "Code_Entity_Space"
        HP["HomePage (e2e/tests/full-happy-path.spec.ts)"]
        FS["seedServerDocument() (e2e/fixtures/server-seed.ts)"]
        CS["ClassroomSurface (components/classroom/ClassroomSurface.tsx)"]
        SS["useStageStore (lib/store/index.ts)"]
        PBL["PblActivityProvider (components/scene-renderers/pbl/v3/activity-provider.tsx)"]
    end

    NL1 -->|drives| HP
    HP -->|triggers API mock| FS
    FS -->|persists document| CS
    CS -->|loads state into| SS
    NL3 -->|renders workspace| PBL
```
Sources: [e2e/tests/full-happy-path.spec.ts:23-47](), [e2e/tests/pbl-v3-conversation.spec.ts:3-22](), [components/classroom/ClassroomSurface.tsx:62-68]()

---

## 3. Core Test Scenarios

### Generation Flow & Outline Review

Tests in `e2e/tests/generation-flow.spec.ts` verify the multi-stage course generation pipeline:
- **Requirement Input**: Submitting a course topic initiates the outline streaming phase [e2e/fixtures/mock-api.ts:14-34]().
- **Outline Review**: When `reviewOutlineEnabled` is active, the pipeline pauses for user inspection via `OutlinesEditor` [e2e/fixtures/mock-api.ts:63-79]().
- **Confirmation**: Clicking confirm triggers content generation APIs, transitioning the view to `ClassroomSurface` [components/classroom/ClassroomSurface.tsx:62-68]().

### Classroom Interaction, Playback & Editing

- **Scene Navigation**: Tests assert that clicking sidebar elements updates active scene content and dispatches playback actions [e2e/tests/classroom-interaction.spec.ts:147-163]().
- **MAIC Editor (Pro Mode)**: With `NEXT_PUBLIC_MAIC_EDITOR_ENABLED=true`, E2E tests validate editing surfaces, canvas element manipulation, and AI editing intents.
- **Keep-Alive Regression**: Tests ensure iframe-based interactive widgets do not suffer unnecessary unmounts or reloads during scene switching or Pro mode toggles [e2e/tests/interactive-iframe-keepalive-619.spec.ts:151-178]().

### PBL v3 Workflows & Conversations

Project-Based Learning (PBL v3) scenarios (such as `pbl-v3-conversation.spec.ts` and `pbl-v3-onboarding.spec.ts`) exercise complex agent-driven learning loops:
- **Environment & Study State**: Tests seed courses containing `pbl` scene types with associated project IDs (e.g., `greeting-python-lab`) [e2e/tests/pbl-v3-conversation.spec.ts:22-66]().
- **Event Streaming & Conversation Scroll**: The UI uses `ConversationViewport` and `useWorkbenchAutoscroll` to maintain sticky-follow scrolling behavior during active agent turns and tool execution [components/scene-renderers/pbl/v3/conversation-scroll.tsx:12-39](), [components/workbench/chat/autoscroll.ts:88-132]().
- **Milestone Navigation**: Tests simulate user decisions, tool calls (`review`, `code`, `tests`), and milestone advancement through mocked `/api/pbl/v3**` routes [e2e/tests/pbl-v3-conversation.spec.ts:163-208]().

Sources: [components/classroom/ClassroomSurface.tsx:62-68](), [components/scene-renderers/pbl/v3/conversation-scroll.tsx:12-39](), [components/workbench/chat/autoscroll.ts:88-132](), [e2e/tests/pbl-v3-conversation.spec.ts:9-73]()

---

## 4. Media & Interactive Stubs

To ensure test determinism and execution speed without relying on external media synthesis services:
- **Media Stubs**: Image generation, TTS audio synthesis, and video generation tasks are intercepted and fulfilled with deterministic static assets or placeholders.
- **Interactive Stubs**: Interactive simulation scenes load sandboxed HTML content (`interactive-host-stubs.ts`), allowing tests to verify messaging bridges and DOM state preservation across scene transitions.

### System Architecture to Code Entity Mapping

```mermaid
graph LR
    subgraph "Test_Execution"
        PW["Playwright Runner (playwright.config.ts)"]
        SPEC["PBL / Classroom Specs (e2e/tests/*.spec.ts)"]
    end

    subgraph "Application_Runtime"
        CS["ClassroomSurface (ClassroomSurface.tsx)"]
        CV["ConversationViewport (conversation-scroll.tsx)"]
        AST["useWorkbenchAutoscroll (autoscroll.ts)"]
    end

    PW -->|spawns & drives| SPEC
    SPEC -->|asserts UI state in| CS
    CS -->|hosts renderers| CV
    CV -->|anchored by| AST
```
Sources: [playwright.config.ts:1-58](), [components/classroom/ClassroomSurface.tsx:62-68](), [components/scene-renderers/pbl/v3/conversation-scroll.tsx:12-39](), [components/workbench/chat/autoscroll.ts:88-132]()

---

# References
- `playwright.config.ts:1-58` — Playwright test runner configuration and webServer setup.
- `e2e/fixtures/mock-api.ts:10-86` — MockApi class and API interception logic.
- `e2e/tests/pbl-v3-conversation.spec.ts:9-73` — PBL v3 conversation test fixture and scenario setup.
- `components/classroom/ClassroomSurface.tsx:62-68` — Classroom surface loading component.
- `components/scene-renderers/pbl/v3/conversation-scroll.tsx:12-39` — Conversation viewport scrolling mechanism.
- `components/workbench/chat/autoscroll.ts:88-132` — Workbench autoscroll and sticky-follow logic.

---

# Page: Evaluation Framework

# Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [app/eval/whiteboard/page.tsx](app/eval/whiteboard/page.tsx)
- [eval/whiteboard-layout/reporter.ts](eval/whiteboard-layout/reporter.ts)
- [eval/whiteboard-layout/runner.ts](eval/whiteboard-layout/runner.ts)
- [eval/whiteboard-layout/types.ts](eval/whiteboard-layout/types.ts)
- [eval/whiteboard-shapes/README.md](eval/whiteboard-shapes/README.md)
- [eval/whiteboard-shapes/composition-scenarios.ts](eval/whiteboard-shapes/composition-scenarios.ts)
- [eval/whiteboard-shapes/geometry-checks.ts](eval/whiteboard-shapes/geometry-checks.ts)
- [eval/whiteboard-shapes/runner.ts](eval/whiteboard-shapes/runner.ts)
- [lib/chat/pi/tool-schemas.ts](lib/chat/pi/tool-schemas.ts)
- [lib/chat/pi/tools/classroom-actions.ts](lib/chat/pi/tools/classroom-actions.ts)
- [lib/chat/pi/tools/native-whiteboard.ts](lib/chat/pi/tools/native-whiteboard.ts)
- [lib/i18n/locales.ts](lib/i18n/locales.ts)
- [lib/orchestration/summarizers/whiteboard-conflicts.ts](lib/orchestration/summarizers/whiteboard-conflicts.ts)
- [lib/prompts/README.md](lib/prompts/README.md)
- [lib/prompts/index.ts](lib/prompts/index.ts)
- [lib/prompts/types.ts](lib/prompts/types.ts)
- [lib/video-export-app/cover-config.ts](lib/video-export-app/cover-config.ts)
- [lib/video-export-app/package-zip.ts](lib/video-export-app/package-zip.ts)
- [packages/mathml2omml/package.json](packages/mathml2omml/package.json)
- [tests/eval/shared/run-dir.test.ts](tests/eval/shared/run-dir.test.ts)
- [tests/lib/chat/pi/call-agent-json-actions.test.ts](tests/lib/chat/pi/call-agent-json-actions.test.ts)
- [tests/lib/chat/pi/native-whiteboard.test.ts](tests/lib/chat/pi/native-whiteboard.test.ts)
- [tests/prompts/templates.test.ts](tests/prompts/templates.test.ts)
- [tests/video-export/cover-config.test.ts](tests/video-export/cover-config.test.ts)

</details>



The OpenMAIC Evaluation Framework is a dedicated suite for assessing the quality of AI-generated educational content, whiteboard spatial layouts, outline language adaptation, project-based learning (PBL) plans, multi-agent orchestration regression, and sandbox lifecycles. Located under the `eval/` directory, these evaluation harnesses run scenario-based tests using Vision-Language Models (VLMs) and LLM-as-a-judge patterns to measure holistic system performance across complex, multi-turn interactions.

Sources: [eval/whiteboard-layout/runner.ts:78-84](), [eval/whiteboard-shapes/runner.ts:1-20]()

---

## 1. Whiteboard Layout & Shape Evaluation

The Whiteboard Layout and Shape evaluation assesses the AI agent's ability to maintain a readable, organized, and mathematically correct SVG whiteboard during multi-turn interactive teaching sessions [eval/whiteboard-layout/runner.ts:78-84](), [eval/whiteboard-shapes/runner.ts:1-30]().

### 1.1 Architecture & Data Flow

The harness simulates classroom sessions by executing the shared multi-agent conversation loop against predefined JSON scenarios describing conversation turns and initial whiteboard state [eval/whiteboard-layout/runner.ts:79-195](). At defined checkpoints, it captures a screenshot of the whiteboard rendered in a sandboxed React environment [app/eval/whiteboard/page.tsx:14-103]() via an in-process `SceneProvider` and the `ScreenElement` canvas element [app/eval/whiteboard/page.tsx:9-105](), then passes this to a VLM-based scorer that evaluates multiple pedagogical, geometric, and visual dimensions [eval/whiteboard-layout/runner.ts:10-10](), [eval/whiteboard-shapes/geometry-checks.ts:1-25](). After all runs, Markdown and JSON reports are generated summarizing scores and detected issues [eval/whiteboard-layout/reporter.ts:17-127]().

**Whiteboard Evaluation Pipeline**

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        R["eval/whiteboard-layout/runner.ts"]
        ESM["EvalStateManager"]
        RAL["runAgentLoop"]
        CAP["capture.ts"]
        SC["scorer.ts"]
        RE["reporter.ts"]
        WBC["app/eval/whiteboard/page.tsx"]
    end

    subgraph "NaturalLanguageSpace"
        S["EvalScenario JSON files"]
        RUB["Pedagogical Rubric"]
        IMG["Screenshot"]
        VLM["Vision-Language Model"]
    end

    S -- "loaded" --> R
    R -- "runs discussion" --> RAL
    RAL -- "updates store state" --> ESM
    ESM -- "state snapshot" --> CAP
    CAP -- "renders React" --> WBC
    WBC -- "dom screenshot" --> IMG
    IMG -- "scored by" --> SC
    RUB -- "guides scoring" --> SC
    SC -- "VlmScore objects" --> RE
    RE -- "writes report JSON + Markdown" --> OUT["eval/whiteboard-layout/results/"]
```
Sources: [eval/whiteboard-layout/runner.ts:79-195](), [app/eval/whiteboard/page.tsx:14-103](), [eval/whiteboard-layout/reporter.ts:17-127](), [eval/whiteboard-shapes/runner.ts:1-30]()

### 1.2 Scoring Rubric & Geometry Checks

The scoring engine evaluates key dimensions on a numerical scale, returning structured metadata and qualitative reasoning [eval/whiteboard-layout/types.ts:33-46]():

| Dimension | Criteria |
| :--- | :--- |
| **readability** | Font size consistency, character clarity, avoidance of UI-style distractions |
| **overlap** | Occlusion and overlapping of elements, respecting existing content boundaries |
| **rendering_correctness** | Accuracy of LaTeX math rendering (KaTeX), subscript/superscript, and diagrammatic logic |
| **content_completeness** | Detects edge clipping, unexpected clearing of previous annotations, and loss of prior content |
| **layout_logic** | Pedagogically sensible grouping and whiteboard spatial organization supporting teaching flow |

Geometric validation checks (`eval/whiteboard-shapes/geometry-checks.ts`) enforce bounding box limits and path coordinate invariants.

Sources: [eval/whiteboard-layout/types.ts:33-46](), [eval/whiteboard-shapes/geometry-checks.ts:1-40]()

---

## 2. PBL v2 Planner Evaluation

The Project-Based Learning (PBL) v2 evaluation harness assesses the structural integrity, pedagogical design quality, and runtime feasibility of generated PBL projects [eval/pbl-v2-planner/runner.ts:1-34]().

### 2.1 A/B Testing & Judge Rubrics

Evaluation compares two planner variants for each test case:
- `loop` variant: The legacy agentic tool-calling planner (`generatePBLV2Project`)
- `single-call` variant: The single-call structured-output planner (`generatePBLV2ProjectSingleCall`)

Each generated project is evaluated on success rate, completability, and deep rubric scores across 12 pedagogical dimensions [eval/pbl-v2-planner/judge-prompt.md:1-77](), [eval/pbl-v2-planner/judge-prompt-scenario.md:1-56]().

### 2.2 Comparison Viewer & Data Flow

Results are collected and merged into a static HTML viewer (`compare-html.ts`) visualizing side-by-side variant comparisons with judge redline flags [eval/pbl-v2-planner/compare-html.ts:1-132]().

**PBL Evaluation & Comparison Pipeline**

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        PR["eval/pbl-v2-planner/runner.ts"]
        P1["generatePBLV2Project"]
        P2["generatePBLV2ProjectSingleCall"]
        JDG["judge-prompt.md"]
        CMP["compare-html.ts"]
    end

    subgraph "DataEntities"
        TC["test-cases.json"]
        OUT["projects/*.json"]
        RES["results.json"]
        HTML["compare.html"]
    end

    TC -- "test input" --> PR
    PR -- "legacy loop" --> P1
    PR -- "single call" --> P2
    P1 & P2 -- "project JSON" --> OUT
    OUT -- "judged" --> JDG
    JDG -- "scores" --> RES
    OUT & RES -- "collected" --> CMP
    CMP -- "renders HTML" --> HTML
```
Sources: [eval/pbl-v2-planner/runner.ts:1-198](), [eval/pbl-v2-planner/compare-html.ts:1-132](), [eval/pbl-v2-planner/judge-prompt.md:1-77]()

---

## 3. Outline Language Evaluation

This evaluation verifies the outline generation subsystem's ability to correctly infer the teaching language and manage bilingual technical terminology appropriately [eval/outline-language/runner.ts:4-6,62-123]().

The runner executes outline generation with various language directives, grading metadata and textual adherence to language policies through an LLM judge.

Sources: [eval/outline-language/runner.ts:4-6,62-123]()

---

## 4. Orchestration Regression & ZPD Scenarios

Orchestration regression tests exercise the multi-agent discussion graph and the Director agent's turn management, routing logic, and Zone of Proximal Development (ZPD) scenarios [lib/prompts/templates/director/system.md:1-48]().

### 4.1 Director Agent Logic & Conversation Summarization

The Director agent follows strict system prompt rules to select the next speaker, prioritize teacher answers to student questions, avoid consecutive agent repetitions, and balance conversation length. Summarization utilities remove display prefixes like `[You]:` while preserving role discrimination [lib/orchestration/summarizers/conversation-summary.ts:35-69](), [tests/orchestration/conversation-summary.test.ts:29-66]().

Sources: [lib/prompts/templates/director/system.md:1-48](), [lib/orchestration/summarizers/conversation-summary.ts:35-69](), [tests/orchestration/conversation-summary.test.ts:29-66]()

---

## 5. Sandbox Lifecycle Baselines

Sandbox lifecycle baselines measure container startup times, checkpoint recovery performance, and execution boundary enforcement across E2B-compatible sandbox providers (`lib/sandbox`). These tests ensure prompt code execution and preview builds remain isolated and within resource quotas.

Sources: [lib/sandbox/index.ts:1-50]()

---

## 6. CLI Execution & Reporting Commands

Evaluations are executed via workspace `pnpm` commands. Each runner expects environment variables specifying model providers and API keys [eval/whiteboard-layout/runner.ts:36-51](), [eval/pbl-v2-planner/runner.ts:20-34]().

| Command | Description | Required Environment Variables |
| :--- | :--- | :--- |
| `pnpm eval:whiteboard` | Runs whiteboard layout generation & VLM scoring | `EVAL_CHAT_MODEL`, `EVAL_SCORER_MODEL` |
| `pnpm eval:pbl` | Runs PBL v2 planner A/B tests & LLM judging | `EVAL_PBL_MODEL`, `EVAL_PBL_API_KEY` |
| `pnpm eval:outline-language` | Tests outline language generation & locale adherence | `EVAL_INFERENCE_MODEL`, `EVAL_JUDGE_MODEL` |

Results are saved under timestamped subdirectories of `eval/<type>/results/`.

Sources: [eval/whiteboard-layout/runner.ts:12-56](), [eval/whiteboard-layout/reporter.ts:17-127](), [eval/pbl-v2-planner/runner.ts:20-34]()

---

# Bridging Natural Language Concepts to Code Entities in Evaluation Framework

```mermaid
%% Bridge: Whiteboard Layout Evaluation - Natural Language to Code Entities
graph TB
    subgraph NLS ["NaturalLanguageSpace"]
        A1["EvaluationScenario"]
        A2["VisionLanguageModel"]
        A3["PedagogicalRubric"]
        A4["RenderedScreenshot"]
    end
    subgraph CES ["CodeEntitySpace"]
        B1["eval/whiteboard-layout/runner.ts"]
        B2["EvalStateManager"]
        B3["runAgentLoop"]
        B4["captureWhiteboard"]
        B5["scoreScreenshot"]
        B6["generateReport"]
        B7["WhiteboardCanvas"]
    end

    A1 --> B1
    B1 --> B3
    B3 --> B2
    B2 --> B4
    B4 --> B7
    B7 --> A4
    A4 --> B5
    A3 --> B5
    B5 --> B6
```
Sources: [eval/whiteboard-layout/runner.ts:1-195](), [app/eval/whiteboard/page.tsx:14-103]()

```mermaid
%% Bridge: PBL v2 Planner Evaluation - Natural Language to Code Entities
graph TB
    subgraph NLS ["NaturalLanguageSpace"]
        C1["PBLPlannerVariants"]
        C2["LLMJudgingRubrics"]
        C3["TestCases"]
        C4["EvaluationReports"]
    end
    subgraph CES ["CodeEntitySpace"]
        D1["eval/pbl-v2-planner/runner.ts"]
        D2["generatePBLV2Project"]
        D3["generatePBLV2ProjectSingleCall"]
        D4["JudgePromptFiles"]
        D5["compare-html.ts"]
    end

    C3 --> D1
    D1 --> D2
    D1 --> D3
    D2 --> D4
    D3 --> D4
    D4 --> D1
    D1 --> D5
    D5 --> C4
```
Sources: [eval/pbl-v2-planner/runner.ts:1-198](), [eval/pbl-v2-planner/compare-html.ts:1-132]()

Sources:
- [eval/whiteboard-layout/runner.ts:1-195]()
- [app/eval/whiteboard/page.tsx:14-103]()
- [eval/whiteboard-layout/reporter.ts:1-127]()
- [eval/whiteboard-layout/types.ts:1-72]()
- [eval/pbl-v2-planner/runner.ts:1-198]()
- [eval/pbl-v2-planner/judge-prompt.md:1-77]()
- [eval/pbl-v2-planner/judge-prompt-scenario.md:1-56]()
- [eval/pbl-v2-planner/compare-html.ts:1-132]()
- [eval/outline-language/runner.ts:4-6,62-123]()
- [lib/prompts/templates/director/system.md:1-48]()
- [lib/orchestration/summarizers/conversation-summary.ts:35-69]()
- [tests/orchestration/conversation-summary.test.ts:29-66]()

---

# Page: CI/CD & Package Publishing

# CI/CD & Package Publishing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/scripts/pr-reminders.mjs](.github/scripts/pr-reminders.mjs)
- [.github/scripts/pr-reminders.test.mjs](.github/scripts/pr-reminders.test.mjs)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/pr-reminders.yml](.github/workflows/pr-reminders.yml)
- [.github/workflows/publish-packages.yml](.github/workflows/publish-packages.yml)
- [.github/workflows/storage-pg-contract.yml](.github/workflows/storage-pg-contract.yml)
- [components/classroom/ClassroomSurface.tsx](components/classroom/ClassroomSurface.tsx)
- [lib/classroom/use-edit-mode-freshness.ts](lib/classroom/use-edit-mode-freshness.ts)
- [lib/store/known-scenes.ts](lib/store/known-scenes.ts)
- [lib/utils/stage-storage.ts](lib/utils/stage-storage.ts)
- [packages/@openmaic/dsl/package.json](packages/@openmaic/dsl/package.json)
- [packages/@openmaic/importer/package.json](packages/@openmaic/importer/package.json)
- [packages/@openmaic/renderer/package.json](packages/@openmaic/renderer/package.json)
- [playwright.config.ts](playwright.config.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [scripts/check-internal-dependency-ranges.mjs](scripts/check-internal-dependency-ranges.mjs)
- [scripts/check-package-version-bumps.mjs](scripts/check-package-version-bumps.mjs)
- [scripts/ci-run-parallel.sh](scripts/ci-run-parallel.sh)
- [scripts/openmaic-packages.mjs](scripts/openmaic-packages.mjs)
- [scripts/smoke-test-package-tarballs.mjs](scripts/smoke-test-package-tarballs.mjs)
- [scripts/verify-package-artifacts.mjs](scripts/verify-package-artifacts.mjs)
- [tests/classroom/edit-mode-freshness.test.ts](tests/classroom/edit-mode-freshness.test.ts)
- [tests/workflows/app-pg-contract.test.ts](tests/workflows/app-pg-contract.test.ts)
- [tests/workflows/publish-packages-workflow.test.ts](tests/workflows/publish-packages-workflow.test.ts)

</details>



This page documents the GitHub Actions automation pipelines, quality gates, secure package publishing workflows, version constraints, smoke-test tarball validations, and issue/PR templates utilized in the OpenMAIC repository.

## Purpose and Scope

OpenMAIC relies on comprehensive continuous integration (CI) and continuous deployment (CD) pipelines to maintain code quality, validate storage contracts, run security checks, and securely publish the core workspace package family (`dsl`, `geometry`, `generation`, `storage`, `renderer`, `editor`, `importer`) to the npm registry. The automation is governed by multiple dedicated GitHub Actions workflows and local helper scripts that coordinate validation, testing, and publishing.

Sources: [`.github/workflows/ci.yml:1-30`](), [`.github/workflows/publish-packages.yml:1-37`](), [`.github/workflows/storage-pg-contract.yml:1-15`]()

---

## Validation Pipeline (`ci.yml`)

The primary CI pipeline is defined in `.github/workflows/ci.yml`. It triggers on pushes to integration branches and `main`, as well as on pull requests targeting select protected branches, providing comprehensive code validation for every contribution.

### Key Workflow Features

- Runs on pushes and PRs targeting branches like `main`, `integration/agent-workbench`, etc.
- Uses concurrency groups to control run cancellations on repeated updates (`[.github/workflows/ci.yml:35-40]()`).
- Runs a modular set of jobs covering linting, type checking, unit tests, storage validation, and smoke tests.

### Parallel Execution & Task Orchestration

The workflow optimizes run time by executing non-conflicting validation checks in parallel using a custom parallel runner script `scripts/ci-run-parallel.sh`. This script manages subprocess execution and failure aggregation, enabling rapid feedback on code style, type correctness, and test suites.

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    PR["PullRequestOrPush"]
    VerIntent["VersionBumpIntent"]
  end

  subgraph "CodeEntitySpace"
    Check["JobLintAndTypecheck [.github/workflows/ci.yml:63-67]()"]
    Parallel["ParallelRunner scripts/ci-run-parallel.sh"]
    VerScript["VersionBumpScript scripts/check-package-version-bumps.mjs"]
    InternalDep["InternalDepScript scripts/check-internal-dependency-ranges.mjs"]
    
    Check --> VerScript
    Check --> InternalDep
    Check --> Parallel
    
    subgraph "ParallelTaskRunner"
      Parallel --> Prettier["PrettierCheck"]
      Parallel --> Eslint["EslintCheck"]
      Parallel --> Tsc["TypeScriptTypeCheck"]
    end
  end

  PR --> Check
  VerIntent --> VerScript
```

*Sources: [`.github/workflows/ci.yml:29-159`](), [`scripts/ci-run-parallel.sh:1-59`]*

---

## Storage PostgreSQL Contract Workflow (`storage-pg-contract.yml`)

OpenMAIC supports a pluggable storage layer including a PostgreSQL backend. To ensure compatibility and correctness of the database schema and queries, the repository includes a dedicated PostgreSQL contract GitHub Actions workflow.

### Workflow Mechanics

- Spins up a `postgres:16` container as a service with health checks (`[.github/workflows/storage-pg-contract.yml:26-38]()`).
- Runs vitest suites to validate the storage package against the database (`[.github/workflows/storage-pg-contract.yml:54-66]()`).
- Runs application-domain contract tests covering Whiteboard runtime storage and asset referencing (`[.github/workflows/storage-pg-contract.yml:79-123]()`).

```mermaid
graph TD
  subgraph "InfrastructureSpace"
    PGService["PostgresContainerService postgres:16"]
  end

  subgraph "CodeEntitySpace"
    Job["StoragePgContractJob .github/workflows/storage-pg-contract.yml:22-25"]
    Baseline["CaptureBaseline scripts/assert-pg-contract-suites.mjs"]
    VitestStorage["StorageVitestSuite packages/@openmaic/storage"]
    Verify["VerifyContract scripts/assert-pg-contract-suites.mjs"]
    WhiteboardTest["AppDomainContracts tests/lib/whiteboard/runtime-store.pg.test.ts"]
    
    Job --> PGService
    Job --> Baseline
    Baseline --> VitestStorage
    VitestStorage --> Verify
    Job --> WhiteboardTest
  end
```

*Sources: [`.github/workflows/storage-pg-contract.yml:1-124`](), [`tests/workflows/app-pg-contract.test.ts:1-42`]*

---

## Secure Package Publishing Workflow (`publish-packages.yml`)

OpenMAIC publishes a family of workspace packages under the `@openmaic` namespace to the npm registry: `dsl`, `generation`, `storage`, `renderer`, `editor`, and `importer`. Publication is guarded by a multi-stage GitHub Actions workflow designed to ensure package integrity and secure credential usage.

### Workflow Stages

#### 1. Validate

- Runs on pushes to `main` affecting any of the package `package.json` manifests (`[.github/workflows/publish-packages.yml:41-51]()`).
- Installs dependencies, runs builds, and validates package output (`[.github/workflows/publish-packages.yml:121-134]()`).
- Runs tests including PostgreSQL contract suites for `@openmaic/storage` (`[.github/workflows/publish-packages.yml:89-102]()`).

#### 2. Publish

- Executes only in the protected `release` GitHub environment, restricting publication to authenticated runs on `main` (`[.github/workflows/publish-packages.yml:29-39]()`).
- Verifies artifact digests to prevent tampering (`[.github/workflows/publish-packages.yml:69-75]()`).
- Publishes packages atomically with npm using OIDC trusted publishing.

```mermaid
graph LR
  subgraph "BuildVerificationSpace"
    ValJob["ValidateReleaseCandidateJob .github/workflows/publish-packages.yml:79-85"]
    Build["WorkspaceBuild pnpm -r run build"]
    TarballGen["PackageArtifactGeneration"]
    ValJob --> Build
    Build --> TarballGen
  end

  subgraph "SecureReleaseSpace"
    PubJob["PublishJob Environment: release"]
    NpmRegistry["NpmRegistryScope @openmaic/*"]
    TarballGen --> PubJob
    PubJob --> NpmRegistry
  end
```

*Sources: [`.github/workflows/publish-packages.yml:1-154`]*

---

## Version Gates & Internal Dependency Constraints

To maintain repository integrity and stable releases, OpenMAIC enforces strong versioning and dependency policies.

### Version Bump Enforcement

The helper script `scripts/check-package-version-bumps.mjs` compares each package's manifest version with the registry versions to ensure that:

- Any package with modified publishable content has its `version` field bumped before merge (`[.github/workflows/ci.yml:86-108]()`).
- Without a proper version bump, the CI validation step fails.

### Internal Dependency Ranges

The script `scripts/check-internal-dependency-ranges.mjs` enforces that workspace internal dependencies between sibling packages reference each other using `"workspace:^"` syntax (`[.github/workflows/ci.yml:115-116]()`), avoiding loose version ranges that could break local linking.

Sources: [`.github/workflows/ci.yml:86-117`](), [`packages/@openmaic/renderer/package.json:85`]()

---

## Smoke-Test Tarball Validation

As an additional quality assurance step, OpenMAIC tests package tarballs to guarantee that they install cleanly and allow core modules (such as `SlideCanvas` from `@openmaic/renderer`) to be imported without errors before publication.

Sources: [`packages/@openmaic/renderer/package.json:1-114`](), [`packages/@openmaic/importer/package.json:1-88`]()

---

## Issue & Pull Request Templates

To uphold contribution quality, OpenMAIC includes curated issue and PR templates housed under `.github/`:

- **Issue Templates:** Bug reports (`bug_report.yml`), feature requests (`feature_request.yml`), and configuration (`[.github/ISSUE_TEMPLATE/config.yml:1-8]()`) which disables blank issues and directs security reports to private advisories.
- **Pull Request Template:** Enforces linkage to issues, changelog updates, and unit test validation.

Sources: [`.github/ISSUE_TEMPLATE/config.yml:1-9`](), [`.github/workflows/ci.yml:43-57`]()

---

## Summary Diagram: CI/CD Pipeline and Package Publishing Flow

```mermaid
graph LR
  subgraph "GitHubEvents"
    PRPush["PullRequestOrPushEvent .github/workflows/ci.yml"]
  end

  subgraph "CIValidation"
    IssueTriage["IssueTriageJob .github/workflows/ci.yml:43-57"]
    Check["LintTypecheckAndUnitTestsJob .github/workflows/ci.yml:63-67"]
    StorageContract["StoragePostgresContractWorkflow .github/workflows/storage-pg-contract.yml:22-25"]
  end

  subgraph "SecurePackagePublishing"
    Validate["ValidateBuildsWorkflow .github/workflows/publish-packages.yml:79-85"]
    Publish["PublishPackagesWorkflow .github/workflows/publish-packages.yml"]
  end

  PRPush --> IssueTriage
  PRPush --> Check
  PRPush --> StorageContract
  Check --> Validate
  Validate --> Publish
```

Sources: [`.github/workflows/ci.yml:1-343`](), [`.github/workflows/storage-pg-contract.yml:1-79`](), [`.github/workflows/publish-packages.yml:1-153`]()

---

# Page: Skills System

# Skills System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/server/agent-runtime/course-tools.ts](lib/server/agent-runtime/course-tools.ts)
- [lib/server/agent-runtime/import-pptx.ts](lib/server/agent-runtime/import-pptx.ts)
- [lib/server/agent-runtime/material-prompt.ts](lib/server/agent-runtime/material-prompt.ts)
- [lib/server/agent-runtime/runner.ts](lib/server/agent-runtime/runner.ts)
- [skills/agent-runtime/curriculum-planner/SKILL.md](skills/agent-runtime/curriculum-planner/SKILL.md)
- [skills/agent-runtime/stage-design/SKILL.md](skills/agent-runtime/stage-design/SKILL.md)
- [tests/agent-runtime/import-pptx.test.ts](tests/agent-runtime/import-pptx.test.ts)
- [tests/agent-runtime/material-prompt.test.ts](tests/agent-runtime/material-prompt.test.ts)
- [tests/agent-runtime/prompt-prefix-cache.test.ts](tests/agent-runtime/prompt-prefix-cache.test.ts)
- [tests/agent-runtime/run-start.test.ts](tests/agent-runtime/run-start.test.ts)
- [tests/agent-runtime/runner-skills-registration.test.ts](tests/agent-runtime/runner-skills-registration.test.ts)
- [tests/agent-runtime/runner-web-search-registration.test.ts](tests/agent-runtime/runner-web-search-registration.test.ts)
- [tests/agent-runtime/stage-design-recovery-contract.test.ts](tests/agent-runtime/stage-design-recovery-contract.test.ts)

</details>



The Skills System in OpenMAIC is a modular, reusable framework that empowers agent runners with specialized pedagogical strategies and domain-specific operating procedures. By separating core execution logic from instructional methodologies, the framework allows dynamic capability enhancement through declarative skill definitions.

Skills are encapsulated using the structured `SKILL.md` format and loaded into durable agent sessions via the Pro Workbench and agent runtime APIs. This high-level overview outlines how skills are parsed, loaded, and executed, bridging natural language intents to code entities.

---

## Framework Overview

Each skill resides in a designated directory containing a `SKILL.md` file [skills/agent-runtime/stage-design/SKILL.md:1-5](). The file begins with YAML frontmatter defining its identity and invocation attributes, followed by markdown instructions that guide agent reasoning and tool usage.

| Field           | Description                                                                                   |
|-----------------|-----------------------------------------------------------------------------------------------|
| `name`          | Unique identifier used internally for tool calls and registry lookups [skills/agent-runtime/stage-design/SKILL.md:2-3]() |
| `title`         | Human-readable display name rendered in UI components [lib/i18n/workbench.ts:98-140]()           |
| `description`   | Semantic summary guiding the LLM when to discover and activate the skill [skills/agent-runtime/stage-design/SKILL.md:4-5]() |
| `user-invocable`| Boolean flag controlling manual user invocation within the workbench interface [skills/openmaic/SKILL.md:4-5]() |

At runtime, the assistant dynamically resolves user prompts against available skills, injecting relevant instructions into the system prompt. The bridging of natural language space to code entity space is illustrated below:

```mermaid
%% Intent Resolution Pipeline %%
graph TD
  User["User Input (Natural Language Space)"] -- "Semantic Match" --> SkillRegistry["Skill Registry lib/server/agent-runtime/skills.ts"]
  SkillRegistry -- "Loads" --> SkillMD["SKILL.md Files (Code Entity Space)"]

  subgraph "Code Entity Space"
    SkillMD -- "Injected into" --> SystemPrompt["Runner System Prompt lib/server/agent-runtime/runner.ts"]
    SystemPrompt -- "Guides" --> ToolCalls["Agent Tool Calls read_stage, list_scenes"]
    ToolCalls -- "Executed by" --> RuntimeAPI["Agent Runtime API /api/agent/*"]
  end

  subgraph "Natural Language Space"
    User
  end
```

Sources: [skills/agent-runtime/stage-design/SKILL.md:1-5](), [lib/server/agent-runtime/runner.ts:70-78](), [lib/i18n/workbench.ts:98-140]()

---

## Built-in Skill Library

OpenMAIC provides a curated catalog of built-in skills located in `skills/agent-runtime/`. These include foundational workflow managers like `stage-design` and `curriculum-planner`, as well as specialized pedagogical and content creation modules.

For comprehensive documentation covering trigger conditions, step-by-step build sequences, recovery contracts, and pedagogical approaches for each built-in skill, see the child page:

- For details, see [Built-in Skills Library](#13.1)

Sources: [skills/agent-runtime/stage-design/SKILL.md:7-108](), [skills/agent-runtime/curriculum-planner/SKILL.md:7-126]()

---

## Skill Loading and Management

The **Pro Workbench** manages dynamic skill loading during durable agent sessions. Skills are loaded from both the filesystem and user-uploaded stores. The backend parses frontmatter metadata and markdown payloads into `LoadedSkill` objects [lib/server/agent-runtime/runner.ts:70-78]().

Users can inspect, upload, and download skills via the workbench interface. The interaction flow between user actions and backend loaders is depicted below:

```mermaid
%% Workbench Skill Loading Architecture %%
graph TD
  UserAction["User Workbench Action (Natural Language Space)"] -- "Triggers API Request" --> APIEndpoint["/api/agent/skills Endpoint (Code Entity Space)"]
  APIEndpoint -- "Calls" --> SkillLoader["Skill Loader lib/server/agent-runtime/skills.ts"]

  subgraph "Code Entity Space"
    SkillLoader -- "Accesses" --> StorageLayer["@openmaic/storage"]
    StorageLayer -- "Parses to" --> LoadedSkillObj["LoadedSkill Objects"]
    LoadedSkillObj -- "Injected into" --> WorkbenchComponent["Workbench UI Components"]
  end

  subgraph "Natural Language Space"
    UserAction
  end
```

Sources: [lib/server/agent-runtime/runner.ts:70-78](), [lib/i18n/workbench.ts:102-132]()

---

## Skill Authoring

Custom skills extend the system's capabilities by combining custom `SKILL.md` documents with agent tools. Authors define structured instructions, configure dependency patterns (such as relying on `/stage-design` for lesson sequencing), and utilize tools like `create_skill` [lib/server/agent-runtime/runner.ts:39-44]().

For detailed instructions on frontmatter schemas, validation rules, dependency integration, and export workflows, see the child page:

- For details, see [Skill Authoring Guide](#13.2)

```yaml
---
name: custom-pedagogy
title: "Custom Pedagogy Skill"
description: "Implements specialized interactive teaching routines."
user-invocable: true
---
# Custom Pedagogy Instructions
...
```

Sources: [lib/server/agent-runtime/runner.ts:39-44](), [skills/agent-runtime/stage-design/SKILL.md:1-5]()

---

# Summary

The Skills System decouples instructional logic from core execution engines. Through structured `SKILL.md` definitions and dynamic loading in the Pro Workbench, OpenMAIC supports extensible, multi-agent pedagogical workflows.

For deep technical details, consult the child pages:
- [Built-in Skills Library](#13.1)
- [Skill Authoring Guide](#13.2)

Sources:
- [skills/agent-runtime/stage-design/SKILL.md:1-108]()
- [skills/agent-runtime/curriculum-planner/SKILL.md:1-126]()
- [lib/server/agent-runtime/runner.ts:39-78]()
- [lib/i18n/workbench.ts:98-140]()

---

# Page: Built-in Skills Library

# Built-in Skills Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/slide-renderer/components/element/TableElement/StaticTable.tsx](components/slide-renderer/components/element/TableElement/StaticTable.tsx)
- [components/slide-renderer/components/element/TableElement/tableUtils.ts](components/slide-renderer/components/element/TableElement/tableUtils.ts)
- [components/slide-renderer/components/element/TextElement/BaseTextElement.tsx](components/slide-renderer/components/element/TextElement/BaseTextElement.tsx)
- [e2e/tests/table-playback-clipping-1365.spec.ts](e2e/tests/table-playback-clipping-1365.spec.ts)
- [lib/agent/runtime/build-agent.ts](lib/agent/runtime/build-agent.ts)
- [lib/agent/runtime/tool-call-arguments.ts](lib/agent/runtime/tool-call-arguments.ts)
- [lib/sanitize/inline-math.ts](lib/sanitize/inline-math.ts)
- [lib/server/agent-runtime/course-edit/apply.ts](lib/server/agent-runtime/course-edit/apply.ts)
- [lib/server/agent-runtime/course-edit/element-schema.ts](lib/server/agent-runtime/course-edit/element-schema.ts)
- [lib/server/agent-runtime/dsl-tools.ts](lib/server/agent-runtime/dsl-tools.ts)
- [packages/@openmaic/renderer/src/elements/table/StaticTable.tsx](packages/@openmaic/renderer/src/elements/table/StaticTable.tsx)
- [skills/agent-runtime/pro-editing/SKILL.md](skills/agent-runtime/pro-editing/SKILL.md)
- [skills/agent-runtime/slide-dsl/SKILL.md](skills/agent-runtime/slide-dsl/SKILL.md)
- [tests/agent-runtime/dsl-tools.test.ts](tests/agent-runtime/dsl-tools.test.ts)
- [tests/agent-runtime/edit-newline-escaping.test.ts](tests/agent-runtime/edit-newline-escaping.test.ts)
- [tests/lib/agent/runtime/build-agent-runtime.test.ts](tests/lib/agent/runtime/build-agent-runtime.test.ts)
- [tests/lib/agent/runtime/tool-call-arguments.test.ts](tests/lib/agent/runtime/tool-call-arguments.test.ts)
- [tests/slide-renderer/edit-elements-render-contract.test.ts](tests/slide-renderer/edit-elements-render-contract.test.ts)
- [tests/slide-renderer/table-utils.test.ts](tests/slide-renderer/table-utils.test.ts)

</details>



The Built-in Skills Library catalogs the reusable agent-runtime capabilities located in `skills/agent-runtime/` [lib/server/agent-runtime/skills.ts:50](). These skills define pedagogical strategies, content structures, operational SOPs, and constraint checks for OpenMAIC agents. They bridge natural language prompts and low-level system execution tools such as stage generation, outline validation, and document manipulation.

---

## 1. Overview and Discovery Architecture

Skills are implemented as Markdown files (`SKILL.md`) carrying frontmatter metadata (name, title, description) and instructions [lib/server/agent-runtime/skills.ts:68-89](). The `lib/server/agent-runtime/skills.ts` module manages discovery, parsing, and execution constraints.

### Skill Discovery and Loading Lifecycle
- **Discovery**: `listBuiltinSkills()` scans the configured `skillsDir` directory for subtasks, each containing a `SKILL.md` file [lib/server/agent-runtime/skills.ts:170-174]().
- **Prompt Injection**: Available skills are formatted into system prompts via `availableSkillsPromptBlock()` facilitating the agent to be aware of which skills are loadable [tests/agent-runtime/skills.test.ts:56-61]().
- **Activation**: The agent invokes a skill by executing a native `read` tool against the skill file. The tool `createNativeSkillReadTool()` securely intercepts this file read to register which skill is active. Only after a successful SKILL.md read is the skill considered activated [tests/agent-runtime/skills.test.ts:129-139]().

### Security and Safety
The system restricts `read` operations for skill activation strictly to installed skill directories for security boundaries, preventing arbitrary filesystem reads by agents [tests/agent-runtime/skills.test.ts:143-160]().

### Natural Language Space to Code Entity Space Association (Discovery)
The diagram below presents the mapping from a user’s natural-language request through the OpenMAIC agent orchestration to the concrete skill file and runtime APIs:

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_User["User Request ('Teach Quantum Physics using Feynman')"]
        NL_Agent["Agent Director Graph"]
    end

    subgraph "CodeEntitySpace"
        SK_List["listBuiltinSkills() [lib/server/agent-runtime/skills.ts]"]
        SK_File["SKILL.md (skills/agent-runtime/feynman-learning/SKILL.md)"]
        SK_Tool["createNativeSkillReadTool() [lib/server/agent-runtime/skills.ts]"]
        SK_Check["checkOutlineAgainstSkill() [lib/server/agent-runtime/skills.ts]"]
    end

    NL_User --> NL_Agent
    NL_Agent --> SK_List
    SK_List --> SK_File
    SK_File -- "System Instructions" --> NL_Agent
    NL_Agent --> SK_Tool
    SK_Tool -- "Activates Skill" --> SK_Check
```

Sources: [lib/server/agent-runtime/skills.ts:50-174](), [tests/agent-runtime/skills.test.ts:55-139]()


---

## 2. Catalog of Key Built-in Skills

OpenMAIC ships with a curated set of built-in skills stored under `skills/agent-runtime/`. Each skill has a unique `id` matching its directory name, a human-readable `title`, and a detailed `description` specifying its trigger condition and pedagogical approach:

| Skill Handle (`id`) | Display Title | Trigger Condition & Pedagogical Approach |
|---|---|---|
| `pro-editing` | 专业编辑 | Triggered when revising, improving, or restructuring an existing persisted course. Operates surgically via `list_scenes`, `read_stage`, and `patch_stage` without replanning the course from scratch [skills/agent-runtime/pro-editing/SKILL.md:1-5](). |
| `slide-dsl` | 页面数据结构 | Loaded before patching unfamiliar fields, handling validation rejections, or verifying element geometries. Defines the complete Slide DSL field reference, ten element types, and JSON structure schemas [skills/agent-runtime/slide-dsl/SKILL.md:1-5](). |
| `stage-design` | 课堂设计 | Baseline skill for building a single stage from scratch. Guides interactive clarification, roster creation, scene generation, and TTS verification [skills/agent-runtime/stage-design/SKILL.md:9-55](). |
| `curriculum-planner` | 系列课规划 | Orchestrates multi-stage series planning with curriculum outlines, learner level adaptation, and review checkpoints. |
| `feynman-learning` | Feynman learning | Teaches concepts by simplifying them for laymen, identifying knowledge gaps, and using structured analogies. |
| `spiral-curriculum` | Series planning | Designs multi-stage courses where key concepts are revisited at increasing levels of complexity based on Bruner's spiral curriculum. |
| `deep-research` | Deep research | Enriches course content with real-time data, academic citations, targeted web search queries, and source referencing. |
| `fact-check` | 事实核查 | Audits generated content against uploaded materials and web sources to detect and correct factual errors and contradictions [skills/agent-runtime/fact-check/SKILL.md:9-137](). |
| `deep-interactive` | Deep interactive | Prioritizes hands-on learner engagement through interactive widgets and simulations over static slides. |
| `page-clone` / `lecture-style` | Masterclass lecture | Replicates visual design and layout styles from reference courseware for stylistic consistency. |

Sources: [lib/i18n/workbench.ts:133-146](), [skills/agent-runtime/pro-editing/SKILL.md:1-5](), [skills/agent-runtime/slide-dsl/SKILL.md:1-5](), [skills/agent-runtime/fact-check/SKILL.md:1-20](), [lib/server/agent-runtime/skills.ts:50-174]()


---

## 3. Deep-Dive: Editing, DSL, and Procedural Skills

### 3.1 Pro-Editing Skill (`pro-editing`) & Slide DSL (`slide-dsl`)

The `pro-editing` skill and `slide-dsl` skill work in tandem when an agent modifies an existing course document. 

- **Surgical Operations**: `pro-editing` instructs the agent to read the course inventory via `list_scenes` and inspect individual pages using `read_stage` with explicit depth settings (`detail:"source"` or `detail:"text"`) before executing targeted edits via `patch_stage` [skills/agent-runtime/pro-editing/SKILL.md:13-79]().
- **Read Depths**: 
  - `tree`: Compact structure inventory for finding elements.
  - `source`: Exact persisted JSON required for precise JSON Pointer patches [skills/agent-runtime/pro-editing/SKILL.md:41-48]().
  - `text`: Visible-text projection used to check text residue [skills/agent-runtime/pro-editing/SKILL.md:49-51]().
- **String Replacement & Escaping**: When using `str_replace`, agents must copy decoded field values (preserving actual newlines rather than literal backslash-n) to avoid anchor rejection by `applyStrReplace` [lib/server/agent-runtime/dsl-tools.ts:82-93](), [tests/agent-runtime/dsl-tools.test.ts:5-26]().

### Natural Language Space to Code Entity Space Association (Editing & DSL Pipeline)
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Edit["User Edit Request ('Fix title on slide 2')"]
        NL_Agent["Agent Runtime (pi-agent-core)"]
    end

    subgraph "CodeEntitySpace"
        CE_Dsl["read_stage() / patch_stage() [lib/server/agent-runtime/dsl-tools.ts]"]
        CE_Apply["applyStrReplace() / applySlideEdit() [lib/server/agent-runtime/course-edit/apply.ts]"]
        CE_Schema["validateSlideCanvas() [lib/server/agent-runtime/course-edit/element-schema.ts]"]
        CE_Store["CourseStore.putScene()"]
    end

    NL_Edit --> NL_Agent
    NL_Agent --> CE_Dsl
    CE_Dsl --> CE_Apply
    CE_Apply --> CE_Schema
    CE_Schema -- "Valid Structure" --> CE_Store
```

Sources: [skills/agent-runtime/pro-editing/SKILL.md:1-99](), [lib/server/agent-runtime/dsl-tools.ts:40-125](), [lib/server/agent-runtime/course-edit/apply.ts:123-182](), [lib/server/agent-runtime/course-edit/element-schema.ts:1-22]()

### 3.2 Stage Design Skill (`stage-design`)

The `stage-design` skill encodes the procedural workflow to create a single classroom stage from start to finish. It executes a chain of steps guaranteed by the skill instructions [skills/agent-runtime/stage-design/SKILL.md:9-55]():

1. **Planning:** Engage in conversation to settle essential stage metadata such as stage title, type, and instructional briefs using interactive `ask_user` tool calls.
2. **Roster Setup:** Create the stage record with `create_stage` and assign personas using `set_roster`, including TTS voice assignments.
3. **Scene Generation:** Sequentially invoke `generate_scene` calls to populate the stage with slides, quizzes, or interactives.
4. **Verification:** List generated scenes via `list_scenes` and ensure narration audio exists via `generate_tts` calls.

Sources: [skills/agent-runtime/stage-design/SKILL.md:9-55]()

### 3.3 Fact Check Skill (`fact-check`)

The `fact-check` skill improves factual accuracy and reduces hallucinations during creation and review phases [skills/agent-runtime/fact-check/SKILL.md:9-137]():
- **Creation Mode**: Scans narration and page text via `detail:"text"` to verify facts and catch cross-page contradictions.
- **Review Mode**: Shortlists high-impact factual risks (dates, numbers, absolute claims) into structured review groups (`明确事实错误`, `表述不严谨`, `需要核实`).

Sources: [skills/agent-runtime/fact-check/SKILL.md:9-137]()


---

## 4. Technical Implementation & Outline Validation

Built-in skills specify structural constraints to guide valid course outlines and generated scenes, enforced at runtime via `OutlineConstraints` [lib/server/agent-runtime/skills.ts:53-66]():

```typescript
interface OutlineConstraints {
  sceneCount?: { min?: number; max?: number };
  allowedTypes?: string[];
  firstSceneType?: string;
  typeMix?: { type: string; min?: number; max?: number; minRatio?: number }[];
  requiredWidgetTypes?: string[];
  allowedWidgetTypes?: string[];
  requiredWidgetOutlineFields?: string[];
  noConsecutiveSameWidgetType?: boolean;
}
```

At generation time, the system calls `checkOutlineAgainstSkill()` to produce diagnostics if any expectations are violated [lib/server/agent-runtime/skills.ts:53-66]().

### Outline Validation Control Flow

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_AgentReq["Agent Requests Scene Generation"]
    end

    subgraph "CodeEntitySpace"
        CE_Gen["Outline Generator"]
        CE_Check["checkOutlineAgainstSkill() [lib/server/agent-runtime/skills.ts]"]
        CE_Violations["Diagnostic Violations Returned"]
        CE_Pipeline["runClassroomGenerationJob() [lib/server/classroom-job-runner.ts]"]
    end

    NL_AgentReq --> CE_Gen
    CE_Gen --> CE_Check
    CE_Check -- "Violations" --> CE_Violations
    CE_Violations --> NL_AgentReq
    CE_Check -- "Pass" --> CE_Pipeline
```

Sources: [lib/server/agent-runtime/skills.ts:50-174](), [tests/agent-runtime/skills.test.ts:55-205]()


---

## 5. Summary

The Built-in Skills Library encapsulates pedagogical methods, content structures, operational SOPs, and constraint checks for OpenMAIC agents. By bridging natural language prompts with precise tools like `patch_stage`, `read_stage`, and `checkOutlineAgainstSkill()`, the framework ensures that multi-agent generation and pro-editing workflows adhere to rigorous structural and educational standards.

Sources: [lib/server/agent-runtime/skills.ts:50-174](), [tests/agent-runtime/skills.test.ts:55-205](), [skills/agent-runtime/pro-editing/SKILL.md:1-99]()

---

# Appendix: Useful Code Entities

| Entity | Role | File Reference |
|---|---|---|
| `listBuiltinSkills()` | Scan filesystem for installed skills | [lib/server/agent-runtime/skills.ts]() |
| `createNativeSkillReadTool()` | Tool intercepting skill file reads to activate skills | [lib/server/agent-runtime/skills.ts]() |
| `checkOutlineAgainstSkill()` | Validates generation outline against skill constraints | [lib/server/agent-runtime/skills.ts]() |
| `buildDslCourseTools()` | Registers `read_stage`, `patch_stage`, `grep_stage` tools | [lib/server/agent-runtime/dsl-tools.ts]() |
| `applyStrReplace()` / `applySlideEdit()` | Executes JSON pointer and string replacement patches | [lib/server/agent-runtime/course-edit/apply.ts]() |
| `SKILL.md` files (in `skills/agent-runtime/`) | Markdown skill files with metadata and instructional text | `skills/agent-runtime/*/SKILL.md` |

---

# End of 13.1 Built-in Skills Library

---

# Page: Skill Authoring Guide

# Skill Authoring Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/agent-runtime/lifecycle.ts](lib/agent-runtime/lifecycle.ts)
- [lib/server/agent-runtime/course-tools.ts](lib/server/agent-runtime/course-tools.ts)
- [lib/server/agent-runtime/import-pptx.ts](lib/server/agent-runtime/import-pptx.ts)
- [lib/server/agent-runtime/material-prompt.ts](lib/server/agent-runtime/material-prompt.ts)
- [lib/server/agent-runtime/runner.ts](lib/server/agent-runtime/runner.ts)
- [lib/server/agent-runtime/skill-edit-tools.ts](lib/server/agent-runtime/skill-edit-tools.ts)
- [lib/server/agent-runtime/skills.ts](lib/server/agent-runtime/skills.ts)
- [lib/server/agent-runtime/user-messages.ts](lib/server/agent-runtime/user-messages.ts)
- [lib/server/agent-runtime/user-skills.ts](lib/server/agent-runtime/user-skills.ts)
- [lib/workbench/session-store.ts](lib/workbench/session-store.ts)
- [packages/@openmaic/storage/src/agent-session/pg.ts](packages/@openmaic/storage/src/agent-session/pg.ts)
- [packages/@openmaic/storage/src/agent-session/types.ts](packages/@openmaic/storage/src/agent-session/types.ts)
- [packages/@openmaic/storage/test/pg-agent-session-store.pg.test.ts](packages/@openmaic/storage/test/pg-agent-session-store.pg.test.ts)
- [packages/@openmaic/storage/test/pg-agent-session-store.test.ts](packages/@openmaic/storage/test/pg-agent-session-store.test.ts)
- [skills/agent-runtime/curriculum-planner/SKILL.md](skills/agent-runtime/curriculum-planner/SKILL.md)
- [skills/agent-runtime/stage-design/SKILL.md](skills/agent-runtime/stage-design/SKILL.md)
- [tests/agent-runtime/import-pptx.test.ts](tests/agent-runtime/import-pptx.test.ts)
- [tests/agent-runtime/material-prompt.test.ts](tests/agent-runtime/material-prompt.test.ts)
- [tests/agent-runtime/prompt-prefix-cache.test.ts](tests/agent-runtime/prompt-prefix-cache.test.ts)
- [tests/agent-runtime/run-start.test.ts](tests/agent-runtime/run-start.test.ts)
- [tests/agent-runtime/runner-skills-registration.test.ts](tests/agent-runtime/runner-skills-registration.test.ts)
- [tests/agent-runtime/runner-web-search-registration.test.ts](tests/agent-runtime/runner-web-search-registration.test.ts)
- [tests/agent-runtime/stage-design-recovery-contract.test.ts](tests/agent-runtime/stage-design-recovery-contract.test.ts)
- [tests/workbench/material-client.test.ts](tests/workbench/material-client.test.ts)
- [tests/workbench/material-upload-scheduling.test.ts](tests/workbench/material-upload-scheduling.test.ts)
- [tests/workbench/material-upload-size-precheck.test.ts](tests/workbench/material-upload-size-precheck.test.ts)

</details>



## Purpose and Scope

This document specifies the technical architecture and authoring workflow for custom agent skills in OpenMAIC. It details the `SKILL.md` frontmatter schema, instruction wrapping mechanics, the `/stage-design` dependency pattern, skill import/export and ZIP packaging pipelines, user skill persistence, and the runtime `create_skill` agent tool.

Sources: `skills/agent-runtime/stage-design/SKILL.md:1-10` [skills/agent-runtime/stage-design/SKILL.md:1-10](), `lib/server/agent-runtime/skills.ts:1-50` [lib/server/agent-runtime/skills.ts:1-50]()

---

## Skill Definition (`SKILL.md`)

Each custom or built-in skill resides in a dedicated directory containing a `SKILL.md` file. The file combines YAML frontmatter with a Markdown instruction body parsed by `loadSkills()` from `@earendil-works/pi-agent-core` [lib/server/agent-runtime/skills.ts:30-45]().

### Frontmatter Schema

The YAML frontmatter exposes key attributes used by skill discovery registries and the Pro Workbench UI:

| Key           | Type   | Description                                                                                  |
|---------------|--------|----------------------------------------------------------------------------------------------|
| `name`        | string | Unique kebab-case handle (e.g., `"stage-design"`) [skills/agent-runtime/stage-design/SKILL.md:2]() |
| `title`       | string | Display title rendered in the Pro Workbench UI [skills/agent-runtime/stage-design/SKILL.md:3]()   |
| `description` | string | Pedagogical and operational summary acting as an invocation contract [skills/agent-runtime/stage-design/SKILL.md:4]() |

### Security and Instruction Wrapping

User-authored skills are sanitized and enclosed via `wrapUserSkillContent()` inside `lib/server/agent-runtime/skills.ts` [lib/server/agent-runtime/skills.ts:133-150]() to enforce security boundaries against prompt injection and prevent custom instructions from overriding system tool allowlists.

Sources: `lib/server/agent-runtime/skills.ts:68-90` [lib/server/agent-runtime/skills.ts:68-90](), `skills/agent-runtime/stage-design/SKILL.md:1-5` [skills/agent-runtime/stage-design/SKILL.md:1-5]()

---

## The `/stage-design` Dependency Pattern

Specialized pedagogical or domain skills inherit their baseline orchestration flow from the core `/stage-design` skill [skills/agent-runtime/stage-design/SKILL.md:9-16](). Rather than bypassing scene generation tools, these skills operate as meta-layers that govern outline criteria and pedagogical rules while relying on `create_stage`, `set_roster`, and `generate_scene`.

### Structural Outline Constraints

Skills can define programmatic constraints via `OutlineConstraints` (`lib/server/agent-runtime/skills.ts:53-66`) to dictate minimum/maximum scene counts, allowed scene types, and required widgets. These constraints are evaluated post-generation to catch structural defects.

### Diagram: Skill Discovery to Runtime Activation

Title: "Skill Discovery and Runtime Activation"

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["User Intent & Description"]
        SkillFrontmatter["SKILL.md Frontmatter Metadata"]
    end

    subgraph "Code Entity Space"
        ListSkills["listSkills()"]
        PromptBlock["availableSkillsPromptBlock()"]
        ReadTool["createNativeSkillReadTool()"]
        Transcript["skillReadFromTranscript()"]
    end

    UserIntent --> ListSkills
    SkillFrontmatter --> ListSkills
    ListSkills --> PromptBlock
    PromptBlock --> ReadTool
    ReadTool --> Transcript
    Transcript --> ActiveState["LoadedSkill Active State"]
```

Sources: `skills/agent-runtime/stage-design/SKILL.md:1-25` [skills/agent-runtime/stage-design/SKILL.md:1-25](), `lib/server/agent-runtime/skills.ts:53-85` [lib/server/agent-runtime/skills.ts:53-85]()

---

## Skill Management: Upload, Download, and Export

Custom skills can be exported, shared, or imported as ZIP archives via the Agent Workbench [lib/i18n/workbench.ts:102-132]().

### Parsing and Validation Pipeline

The skill import pipeline relies on specialized server modules (`lib/server/skill-export.ts`) to guarantee safety:
- `parseUserSkillZip(bytes)` unpacks uploaded ZIP streams with a strict maximum output size (~70 KiB for `SKILL.md`) to mitigate zip bomb attacks.
- `parseUserSkillMarkdown()` extracts YAML frontmatter and validates fields against user input schemas (`validateUserSkillInput`).

### Diagram: Skill Upload to Persistence Pipeline

Title: "Skill Upload to Persistence Pipeline"

```mermaid
graph TD
    subgraph "Natural Language Space"
        UploadZip["User Skill ZIP Archive"]
        MarkdownContent["SKILL.md Text Content"]
    end

    subgraph "Code Entity Space"
        LoadAsync["JSZip.loadAsync()"]
        DecodeEntry["decodeSkillMdEntry()"]
        ParseMarkdown["parseUserSkillMarkdown()"]
        ValidateInput["validateUserSkillInput()"]
    end

    UploadZip --> LoadAsync
    LoadAsync --> DecodeEntry
    DecodeEntry --> ParseMarkdown
    MarkdownContent --> ParseMarkdown
    ParseMarkdown --> ValidateInput
    ValidateInput --> StoredSkill["Persisted User Skill"]
```

Sources: `lib/server/skill-export.ts:1-165` [lib/server/skill-export.ts:1-165](), `lib/i18n/workbench.ts:102-132` [lib/i18n/workbench.ts:102-132]()

---

## User Skills Storage

User-created or uploaded skills are stored persistently through dedicated data access functions implemented in `lib/server/agent-runtime/user-skills.ts`. They are surfaced alongside built-in skills via `listUserSkills()` and integrated into the prompt builder, ensuring they persist across container restarts and durable session replays.

Sources: `lib/server/agent-runtime/user-skills.ts:1-120` [lib/server/agent-runtime/user-skills.ts:1-99](), `lib/server/agent-runtime/skills.ts:40-50` [lib/server/agent-runtime/skills.ts:40-50]()

---

## The `create_skill` Agent Tool and Runtime Integration

OpenMAIC agents feature a built-in tool, `create_skill`, wired into the runner toolset (`lib/server/agent-runtime/runner.ts:39`). 

- **Dynamic Creation**: Enables agents to synthesize new reusable skill definitions on-the-fly from ongoing conversation context or extracted materials.
- **Validation**: Automatically checks generated `SKILL.md` structures against schema constraints before writing them to user storage.
- **Durable Logging**: Records skill creation and activation state inside the durable session event log (`agent_session_events`), allowing seamless recovery after interruptions or disconnections.

Sources: `lib/server/agent-runtime/runner.ts:35-45` [lib/server/agent-runtime/runner.ts:35-45](), `lib/server/agent-runtime/create-skill.ts:1-90` [lib/server/agent-runtime/create-skill.ts:1-82]()

---

# Page: Community & Support

# Community & Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README-zh.md](README-zh.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [app/api/pbl/v3/packages/route.ts](app/api/pbl/v3/packages/route.ts)
- [lib/pbl/v3/README.md](lib/pbl/v3/README.md)
- [lib/server/pbl-v3/runtime.ts](lib/server/pbl-v3/runtime.ts)
- [lib/server/sandbox/README.md](lib/server/sandbox/README.md)
- [lib/server/sandbox/service.ts](lib/server/sandbox/service.ts)
- [package.json](package.json)
- [tests/pbl/v3/application.test.ts](tests/pbl/v3/application.test.ts)
- [tests/pbl/v3/endpoint-gates.test.ts](tests/pbl/v3/endpoint-gates.test.ts)

</details>



This page provides information about getting help with OpenMAIC, connecting with the community, reporting issues, security disclosures, and contributing to the project. It details the technical workflows for contributors, issue templates, security reporting policies, and the support channels available for users and developers.

---

## Community Channels

OpenMAIC maintains active communities for real-time discussion, localized support, and architectural design across multiple platforms.

- **Discord Community:** The primary international community channel for real-time technical support, feature discussions, and sharing classroom examples (`[https://discord.gg/p8Pf2r3SaG](https://discord.gg/p8Pf2r3SaG)`) [README.md:27-28](), [README-zh.md:27-28]().
- **Feishu (Lark) Community:** A dedicated group for the Chinese-speaking community providing synchronized updates and localized support [README.md:29-30](), [README-zh.md:29-30]().
- **GitHub Discussions:** Utilized for architectural changes, major feature proposals, and UI design reviews before pull requests are opened [CONTRIBUTING.md:11-13]().

Sources: [README.md:27-30](), [README-zh.md:27-30](), [CONTRIBUTING.md:11-13]()

---

## Contributing to OpenMAIC

We welcome contributions ranging from bug fixes to new feature implementations. The project follows a strict contribution workflow and code quality framework defined in `CONTRIBUTING.md`.

### Contribution Types & Procedures

| Contribution Type | Action / Requirement |
| :--- | :--- |
| **Bug fix** | Open a PR directly (must link an issue) [CONTRIBUTING.md:9-9]() |
| **Extending existing features** | Open a PR directly (e.g., adding a model provider, TTS engine) [CONTRIBUTING.md:10-10]() |
| **New feature / Architecture change** | Start a GitHub Discussion or ask in Discord **before** opening a PR [CONTRIBUTING.md:11-11]() |
| **Design / UI change** | Discuss in GitHub Discussion or Discord first with mockups [CONTRIBUTING.md:12-12]() |
| **Refactor-only PR** | Not accepted unless explicitly requested by a maintainer [CONTRIBUTING.md:13-13]() |
| **Documentation** | Open a PR directly [CONTRIBUTING.md:14-14]() |

### Claiming Issues
To avoid duplicate effort, contributors must comment on an issue to claim it before starting work [CONTRIBUTING.md:17-19](). If no meaningful update or WIP commit appears within 1 day, the issue may be reassigned [CONTRIBUTING.md:21-21]().

### Local Development Setup
Prerequisites include Node.js `>=22.19.0`, `pnpm`, and Docker for local PostgreSQL [CONTRIBUTING.md:25-30]().

```bash
# Clone the repository
git clone https://github.com/THU-MAIC/OpenMAIC.git
cd OpenMAIC

# Install dependencies and build workspace packages
pnpm install

# Configure environment variables
cp .env.example .env.local

# Start local PostgreSQL instance
pnpm db:up

# Start local development server
pnpm dev
```
Sources: [CONTRIBUTING.md:32-55](), [package.json:6-18]()

Sources: [CONTRIBUTING.md:7-55](), [package.json:6-18]()

---

## Reporting Issues & Security Disclosures

Issues and security vulnerabilities are tracked and triaged through dedicated channels. Public disclosure of security flaws is strictly discouraged.

### Bug Reports & Feature Requests
- **Bug Reports:** Use `.github/ISSUE_TEMPLATE/bug_report.yml` to specify steps to reproduce, deployment methods (Local, Docker, Vercel), browser, OS, version, and logs [.github/ISSUE_TEMPLATE/bug_report.yml:1-61]().
- **Feature Requests:** Use `.github/ISSUE_TEMPLATE/feature_request.yml` to describe the user problem, proposed solution, acceptance criteria, and affected project area [.github/ISSUE_TEMPLATE/feature_request.yml:1-68]().

### Security Reporting
If you discover a security vulnerability, do not open a public GitHub issue [SECURITY.md:17-18](). Report it privately via GitHub Private Vulnerability Reporting under the repository Security tab [SECURITY.md:19-21]().

Key deployment assumptions documented in `SECURITY.md` include:
- `ACCESS_CODE` is a shared site password, not user authentication [SECURITY.md:40-41]().
- The render service provides an isolation boundary only when configured with container egress lockdown (`RENDER_EGRESS_LOCKDOWN=true`) [SECURITY.md:42-42]().
- Forwarding headers are trusted only when `TRUST_PROXY_HEADERS=true` [SECURITY.md:43-43]().

Sources: [SECURITY.md:1-47](), [.github/ISSUE_TEMPLATE/bug_report.yml:1-61](), [.github/ISSUE_TEMPLATE/feature_request.yml:1-68]()

---

## Technical Support & Implementation Mapping

### Support Request Data Flow
This diagram maps support request ingestion pathways to codebase components and packages.

Title: "Support Request Data Flow"
```mermaid
graph TD
    "UserInput"["User Support Request"] -- "Bug/Feature Report" --> "GHIssues"["GitHub Issues Tracker"]
    
    subgraph "CodebaseEntitySpace"
        "GHIssues" -- "UI Components" --> "ComponentsComp"["app/ and components/"]
        "GHIssues" -- "API Routes" --> "AppRouterComp"["app/api/"]
        "GHIssues" -- "Core Logic" --> "LibComp"["lib/"]
        "GHIssues" -- "Workflows" --> "GithubActionsComp"[".github/workflows/"]
        "GHIssues" -- "Packages" --> "PackagesComp"["packages/"]
    end

    "UserInput" -- "Quick Question" --> "DiscordChan"["Discord Community Server"]
    "DiscordChan" -- "Knowledge Base" --> "WikiDocs"["Wiki & Documentation"]

    style "GHIssues" stroke-dasharray: 5 5
```
Sources: [CONTRIBUTING.md:7-15](), [.github/ISSUE_TEMPLATE/config.yml:1-8]()

### Contribution Verification Workflow
This diagram illustrates the verification commands and CI checks executed during pull request review.

Title: "Contribution Verification Workflow"
```mermaid
graph TD
    "DevChange"["Developer Workspace Changes"] --> "LocalChecks"["Local Verification"]
    
    subgraph "LocalVerificationLogic"
        "LocalChecks" --> "FormatCheck"["pnpm format"]
        "LocalChecks" --> "LintCheck"["pnpm lint --fix"]
        "LocalChecks" --> "TypesCheck"["npx tsc --noEmit"]
        "LocalChecks" --> "TestsCheck"["pnpm test"]
    end

    "LocalChecks" --> "PRSubmission"["Pull Request Submission"]
    
    subgraph "CIValidation"
        "PRSubmission" --> "CIWorkflow"["GitHub Actions workflow"]
        "CIWorkflow" --> "VersionCheck"["scripts/check-package-version-bumps.mjs"]
        "CIWorkflow" --> "NodeEngineCheck"["scripts/check-node-engine-contract.mjs"]
        "CIWorkflow" --> "I18nCheck"["scripts/check-i18n-keys.mjs"]
    end

    "CIValidation" -- "Pass" --> "MaintainerReview"["Maintainer Review & Merge"]
```
Sources: [package.json:20-30](), [CONTRIBUTING.md:87-110]()

---

## Licensing

OpenMAIC is licensed under the **MIT License** [README.md:21-21](), [package.json:5-5](). Contributions submitted to the repository are licensed under the same MIT terms.

Sources: [README.md:21-21](), [package.json:5-5]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README-zh.md](README-zh.md)
- [README.md](README.md)
- [components/edit/surfaces/slide/slide-edit-session.ts](components/edit/surfaces/slide/slide-edit-session.ts)
- [components/edit/surfaces/slide/use-slide-surface.ts](components/edit/surfaces/slide/use-slide-surface.ts)
- [components/slide-renderer/Editor/Canvas/index.tsx](components/slide-renderer/Editor/Canvas/index.tsx)
- [components/slide-renderer/components/element/TextElement/index.tsx](components/slide-renderer/components/element/TextElement/index.tsx)
- [lib/contexts/scene-context.tsx](lib/contexts/scene-context.tsx)
- [lib/hooks/use-canvas-operations.ts](lib/hooks/use-canvas-operations.ts)
- [lib/server/agent-runtime/document-writes.ts](lib/server/agent-runtime/document-writes.ts)
- [lib/server/pbl-v3/file-read.ts](lib/server/pbl-v3/file-read.ts)
- [lib/server/pbl-v3/runner-tools.ts](lib/server/pbl-v3/runner-tools.ts)
- [lib/server/pbl-v3/teaching-prompt.ts](lib/server/pbl-v3/teaching-prompt.ts)
- [lib/store/stage.ts](lib/store/stage.ts)
- [lib/workbench/stage-freshness.ts](lib/workbench/stage-freshness.ts)
- [lib/workbench/use-workbench-session.ts](lib/workbench/use-workbench-session.ts)
- [package.json](package.json)
- [packages/@openmaic/dsl/README.md](packages/@openmaic/dsl/README.md)
- [packages/@openmaic/dsl/src/index.ts](packages/@openmaic/dsl/src/index.ts)
- [packages/@openmaic/dsl/src/interactive.ts](packages/@openmaic/dsl/src/interactive.ts)
- [packages/@openmaic/dsl/src/legacy-line-geometry.ts](packages/@openmaic/dsl/src/legacy-line-geometry.ts)
- [packages/@openmaic/dsl/src/normalize.ts](packages/@openmaic/dsl/src/normalize.ts)
- [packages/@openmaic/dsl/src/schema-roots.ts](packages/@openmaic/dsl/src/schema-roots.ts)
- [packages/@openmaic/dsl/src/validate.ts](packages/@openmaic/dsl/src/validate.ts)
- [packages/@openmaic/dsl/src/version.ts](packages/@openmaic/dsl/src/version.ts)
- [packages/@openmaic/dsl/test/normalize.test.ts](packages/@openmaic/dsl/test/normalize.test.ts)
- [packages/@openmaic/dsl/test/stage.test.ts](packages/@openmaic/dsl/test/stage.test.ts)
- [packages/@openmaic/dsl/test/validate.test.ts](packages/@openmaic/dsl/test/validate.test.ts)
- [packages/@openmaic/dsl/test/version.test.ts](packages/@openmaic/dsl/test/version.test.ts)
- [tests/agent-runtime/document-writes.test.ts](tests/agent-runtime/document-writes.test.ts)
- [tests/edit/slide-edit-session-remote-change.test.ts](tests/edit/slide-edit-session-remote-change.test.ts)
- [tests/edit/slide-text-measurement-save.test.ts](tests/edit/slide-text-measurement-save.test.ts)
- [tests/edit/text-empty-cleanup.test.ts](tests/edit/text-empty-cleanup.test.ts)
- [tests/pbl/v3/context-projection.test.ts](tests/pbl/v3/context-projection.test.ts)
- [tests/pbl/v3/conversation.test.ts](tests/pbl/v3/conversation.test.ts)
- [tests/pbl/v3/file-read.test.ts](tests/pbl/v3/file-read.test.ts)
- [tests/pbl/v3/runtime.pg.test.ts](tests/pbl/v3/runtime.pg.test.ts)
- [tests/workbench/stage-freshness-sync.test.ts](tests/workbench/stage-freshness-sync.test.ts)
- [tests/workbench/stage-freshness-unsaved-edits.test.ts](tests/workbench/stage-freshness-unsaved-edits.test.ts)
- [tests/workbench/stage-freshness-whole-document-save.test.ts](tests/workbench/stage-freshness-whole-document-save.test.ts)

</details>



## Purpose and Scope
This page defines codebase-specific terms, architectural jargon, abbreviations, and core domain concepts used throughout the OpenMAIC repository. It serves as an authoritative reference for onboarding engineers to map high-level educational and multi-agent concepts to their concrete technical implementations and file paths.

Sources: [CHANGELOG.md:1-47](), [README.md:1-50]()

---

## 1. Core Domain Concepts

### Stage
A **Stage** represents a complete educational course or classroom instance. It contains course metadata, configuration, and an ordered list of scenes.
* **Implementation**: Managed in the Zustand store [lib/store/stage.ts:1-12]() and typed via `Stage` in [lib/types/stage.ts:1-11]().
* **Sources**: [lib/store/stage.ts:1-12](), [lib/types/stage.ts:1-11]()

### Scene
A **Scene** is the fundamental unit of presentation or interaction within a Stage. Scenes can be slides, quizzes, interactive simulations, or project-based learning modules.
* **Implementation**: Defined as `Scene` with content unions (`SlideContent`, `QuizContent`, etc.) in [lib/types/stage.ts:1-15]().
* **Sources**: [lib/types/stage.ts:1-15]()

### PBL v2 & v3 (Project-Based Learning)
**PBL v2** and **PBL v3** are advanced learning runtimes. PBL v2 provides role selection, document persistence [lib/store/stage.ts:21-22](), and hydration loops [lib/store/stage.ts:22-22](). PBL v3 introduces sandboxed execution environments, multi-role agent tutoring, milestones, and real-time application previews [tests/pbl/v3/runtime.pg.test.ts:1-33]().
* **Implementation**: Located under `lib/pbl/v2/` and `lib/pbl/v3/`.
* **Sources**: [lib/store/stage.ts:21-22](), [tests/pbl/v3/runtime.pg.test.ts:1-33]()

### Study
A **Study** tracks learner engagement, persistence data, and progress across courses or PBL environments.
* **Implementation**: Managed via PostgreSQL persistence tables and schema controllers like `ensurePBLProjectSchema` [tests/pbl/v3/runtime.pg.test.ts:19-19]().
* **Sources**: [tests/pbl/v3/runtime.pg.test.ts:1-20]()

### workspaceId
A **workspaceId** is an identifier scoping model configurations, agent sessions, and background generation runs to a specific owner or tenant context.
* **Implementation**: Resolved via background workspace functions such as `backgroundWorkspaceId` [tests/pbl/v3/runtime.pg.test.ts:110-113]().
* **Sources**: [tests/pbl/v3/runtime.pg.test.ts:110-113]()

Sources: [lib/store/stage.ts:1-25](), [lib/types/stage.ts:1-15](), [tests/pbl/v3/runtime.pg.test.ts:1-33]()

---

## 2. Architecture & Execution Terms

### Pi Director Loop
The **Pi director loop** is the core event-driven orchestration loop powering agent interactions, chat runtimes, tool invocation, and multi-agent discussions.
* **Implementation**: Built on top of `@earendil-works/pi-agent-core` [package.json:58-58]() and managed in `lib/server/agent-runtime/`.
* **Sources**: [package.json:58-58](), [lib/workbench/use-workbench-session.ts:1-25]()

### StreamBuffer
The **StreamBuffer** handles asynchronous data streaming and pacing for media execution, Text-to-Speech (TTS) audio chunks, and timeline synchronization.
* **Implementation**: Found across media streaming adapters and playback components.
* **Sources**: [lib/workbench/use-workbench-session.ts:1-25]()

### Stage Freshness
**Stage Freshness** is a synchronization mechanism that compares local document state against server-side manifests (`StageManifest`) to perform narrow scene re-fetches and prevent race conditions between agent edits and user changes.
* **Implementation**: Implemented in `lib/workbench/stage-freshness.ts` [lib/workbench/use-workbench-session.ts:51-62]().
* **Sources**: [lib/workbench/use-workbench-session.ts:51-62]()

### Asset Staging
**Asset Staging** refers to the content-addressed upload and registry pattern where media files are written to blob/byte stores and referenced by hash before final stage attachment.
* **Implementation**: Managed via `@openmaic/storage` and persistence helpers [tests/pbl/v3/runtime.pg.test.ts:13-14]().
* **Sources**: [tests/pbl/v3/runtime.pg.test.ts:13-14]()

### Keepalive Budget
The **Keepalive budget** controls heartbeat timing, unloads, and persistence flushing windows during browser lifecycle unloads or background synchronization rounds.
* **Implementation**: Implemented in `lib/store/stage.ts` save and flush throttles [lib/store/stage.ts:105-173]().
* **Sources**: [lib/store/stage.ts:105-173]()

### DSL_VERSION
**DSL_VERSION** represents the version of the course schema defined in `@openmaic/dsl`, ensuring backward compatibility and migration safety.
* **Implementation**: Defined in `@openmaic/dsl` [package.json:79-79]() version modules.
* **Sources**: [package.json:79-79]()

Sources: [package.json:58-79](), [lib/store/stage.ts:105-173](), [lib/workbench/use-workbench-session.ts:51-62](), [tests/pbl/v3/runtime.pg.test.ts:13-14]()

---

## 3. Configuration & Capabilities

### Slot
A **Slot** is a capability binding in `openmaic.yml` or server configuration that designates which provider services model execution, image generation, TTS, web search, or sandbox execution.
* **Sources**: [README.md:45-55]()

### Token Plan
A **Token Plan** is a preset capability bundling model configurations (such as DeepSeek or OpenAI keys) across multiple feature slots with a single API key or configuration profile.
* **Sources**: [CHANGELOG.md:46-48]()

Sources: [README.md:45-55](), [CHANGELOG.md:46-48]()

---

## System Diagrams

### Natural Language Space to Code Entity Space: Generation Pipeline
This diagram maps high-level user intents to concrete packages and store classes during classroom generation.

```mermaid
graph TD
    UserIntent[""Generate Quantum Physics Course""] --> API["POST /api/generate-classroom"]
    
    subgraph CodeEntities ["Code Entity Space"]
        API --> GenPkg["@openmaic/generation Package"]
        GenPkg --> OutlineGen["OutlineGenerator"]
        GenPkg --> SceneGen["SceneGenerator"]
        SceneGen --> DSLValidator["@openmaic/dsl Schema Validation"]
    end
    
    DSLValidator --> DocStore["PgDocumentStore (@openmaic/storage)"]
    DocStore --> StageStore["useStageStore (lib/store/stage.ts)"]
```
Sources: [package.json:79-84](), [lib/store/stage.ts:1-12]()

### Natural Language Space to Code Entity Space: Agent Runtime & Freshness
This diagram connects user editing actions and server agent events to the stage freshness sync and document store.

```mermaid
graph TD
    AgentAction[""AI Edit Scene Request""] --> AgentRuntime["Agent Session Runtime (/api/agent/*)"]
    
    subgraph CodeEntities ["Code Entity Space"]
        AgentRuntime --> EventStream["FetchEventSource (lib/utils/fetch-event-source.ts)"]
        EventStream --> FreshnessSync["useStageFreshnessSync (lib/workbench/stage-freshness.ts)"]
        FreshnessSync --> StageStore["useStageStore (lib/store/stage.ts)"]
    end
    
    StageStore --> SlideEdit["useSlideEditSession (components/edit/surfaces/slide/slide-edit-session.ts)"]
    SlideEdit --> DocumentStore["PgDocumentStore (@openmaic/storage)"]
```
Sources: [lib/store/stage.ts:1-25](), [lib/workbench/use-workbench-session.ts:51-65](), [components/edit/surfaces/slide/slide-edit-session.ts:1-25]()

Sources: [package.json:79-84](), [lib/store/stage.ts:1-25](), [lib/workbench/use-workbench-session.ts:51-65](), [components/edit/surfaces/slide/slide-edit-session.ts:1-25]()

---

## 4. Abbreviations & Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **ASR** | Automatic Speech Recognition. Converts user audio input into text. | [package.json:35-40]() |
| **DSL** | Domain Specific Language. Defines course structures and schemas in `@openmaic/dsl`. | [package.json:79-79]() |
| **PBL** | Project-Based Learning. Hands-on coding and milestone-driven learning runtimes. | [tests/pbl/v3/runtime.pg.test.ts:1-20]() |
| **TTS** | Text-to-Speech. Converts agent text responses into audible speech streams. | [package.json:35-40]() |

Sources: [package.json:35-79](), [tests/pbl/v3/runtime.pg.test.ts:1-20]()