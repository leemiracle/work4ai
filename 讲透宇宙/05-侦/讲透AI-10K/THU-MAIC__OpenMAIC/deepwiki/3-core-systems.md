<!-- source: DeepWiki mcp.deepwiki.com · repo THU-MAIC/OpenMAIC · page 3 Core Systems · fetched 2026-11-19 -->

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

