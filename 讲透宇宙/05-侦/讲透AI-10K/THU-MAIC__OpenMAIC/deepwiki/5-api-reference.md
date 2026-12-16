<!-- source: DeepWiki mcp.deepwiki.com · repo THU-MAIC/OpenMAIC · page 5 API Reference · fetched 2026-11-19 -->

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

