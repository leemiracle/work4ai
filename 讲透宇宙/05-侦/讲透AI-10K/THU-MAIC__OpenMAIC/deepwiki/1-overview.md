<!-- source: DeepWiki mcp.deepwiki.com · repo THU-MAIC/OpenMAIC · page 1 Overview · fetched 2026-11-19 -->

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

