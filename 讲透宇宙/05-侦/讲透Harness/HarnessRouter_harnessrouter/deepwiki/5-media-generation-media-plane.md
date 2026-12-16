<!-- source: DeepWiki mcp.deepwiki.com · repo HarnessRouter/harnessrouter · page 5 Media Generation (Media Plane) · fetched 2026-11-13 -->

# Media Generation (Media Plane)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gateway/media_catalog.json](gateway/media_catalog.json)
- [gateway/media_plane.py](gateway/media_plane.py)
- [gateway/tests/fs_workspace.py](gateway/tests/fs_workspace.py)
- [gateway/tests/test_database_mcp.py](gateway/tests/test_database_mcp.py)
- [gateway/tests/test_media_attack.py](gateway/tests/test_media_attack.py)
- [gateway/tests/test_media_mcp.py](gateway/tests/test_media_mcp.py)

</details>



The **Media Generation subsystem**, known as the **Media Plane**, is a multi-modal media generation infrastructure embedded in HarnessRouter. Its primary role is to support creation of diverse media types—including video clips, images, speech synthesis, and music—from high-level agent requests framed as capabilities rather than fixed model identifiers.

This design enables dynamic **provider routing**, automatic **capability-to-candidate resolution**, and robust management of long-running media generation jobs, all while tightly controlling access to secret credentials and guarding against security risks. The Media Plane also exposes a specialized **Model Context Protocol (MCP) server interface** through which agent sessions request, poll, and assemble media assets via a canvas/timeline system.

This page provides a high-level introduction to the Media Plane’s major components and their relationships. Detailed design and implementation specifics are explained in linked child pages.

---

## High-Level Architecture and Workflow

At a conceptual level, the Media Plane translates an abstract **capability request** (e.g. `"text_to_video"`, `"text_to_speech"`) into a concrete invocation on a selected **candidate** (a particular provider/model endpoint), ensuring the request parameters fit and the candidate is healthy. This abstraction shields the agent and runner from the complexity of multiple providers, endpoint shapes, and the volatility of each candidate’s operational status.

```mermaid
graph TD
  subgraph "Natural Language Space"
    AgentPrompt[("Agent/User Capability Request")]
    AgentPrompt -->|MCP Tool Call| MCP_Server["MCP Server (route: /v1/mcp/media)"]
  end

  subgraph "Media Plane (Code Entity Space)"
    MCP_Server -->|submit_capability(capability, params)| MediaPlaneCore["media_plane.py Core Engine"]
    MediaPlaneCore -->|Load & Query| MediaCatalog["media_catalog.json (Providers & Capabilities)"]
    MediaPlaneCore -->|Filter & Select| CandidateSelection["Candidate Selection Logic"]
    CandidateSelection --> BuildSubmit["build_submit() — Request Adapters"]
  end

  subgraph "External Services"
    BuildSubmit -->|Authenticated HTTP Request| ProviderAPI["External Media Providers (TokenRouter/Vercel/ElevenLabs, etc.)"]
  end

  MediaCatalog -->|Provider Credentials| ProviderAPI
  CandidateSelection -->|Excludes Quarantined| MediaPlaneCore
```

- **Natural Language Space:** Agents request media via MCP tools by naming high-level capabilities.
- **Media Plane Core (code):** Handles catalog loading, candidate filtering/quarantine, parameter whitelisting, request formatting, and submission.
- **External Providers:** Diverse media generation APIs are called with authenticated, validated requests.
  
**Sources:** [gateway/media_plane.py:1-54](), [gateway/media_catalog.json:1-45](), [gateway/tests/test_media_mcp.py:1-100]()  

---

## Core Components Overview

### 1. Media Plane Core (`media_plane.py`)

This Python module implements the core logic of the Media Plane. Key responsibilities include:

- **Capability to Candidate Resolution:** Given a capability (like `text_to_video`), the engine walks the ordered candidate list defined in the catalog, selecting the first candidate that is available, parameter-compatible, and not quarantined from recent failures [gateway/media_plane.py:14-19, 107-110]().

- **Candidate Filtering:** Candidates are verified for parameter support and checked against quarantine periods to prevent repeating costly failures. Failed candidates with billable empty results are temporarily removed [gateway/media_plane.py:93-100]().

- **Request and Response Adapters:** Each candidate corresponds to a distinct provider shape/endpoint, e.g., `video-generation`, `elevenlabs-speech`, or `gemini`. The module builds requests restricted to allowed tunables (parameters) and normalizes responses. Some endpoints return raw media bytes instead of JSON, requiring special classification [gateway/media_plane.py:20-45]().

- **Credential Handling & Security:** Provider keys are resolved internally from the gateway’s integrations document at request time and **never leak outside this process**. The runner and browser never see these keys, enforcing a strict data custody boundary [gateway/media_plane.py:9-12](), [gateway/tests/test_media_mcp.py:1-110](), [gateway/tests/test_media_attack.py:1-22]().

- **Asynchronous Job Handling:** The engine supports synchronous and asynchronous media endpoints with managed timeouts (`SUBMIT_TIMEOUT_S`, `POLL_TIMEOUT_S`, `JOB_MAX_S`) and tracks job state through polling [gateway/media_plane.py:111-118]().

- **Budget Enforcement:** Cumulative USD spend per session is tracked and capped (`SESSION_BUDGET_USD`) to avoid runaway costs [gateway/media_plane.py:119-120]().

- **Media Verification:** To prevent charging for invalid media, ffmpeg checks ensure generated audio/video/images have a valid duration before delivery [gateway/tests/test_media_mcp.py:106-130]().

For implementation details, error classes, and the full request-response lifecycle, see the child page: [Media Plane Core](#5.1).

---

### 2. Media Catalog and Provider Registry (`media_catalog.json`)

This JSON configuration file enumerates all **media capabilities**, **candidates**, and **providers** known to the system. It lives outside compiled code, allowing catalog updates independent of product versions.

Key features:

- **Provider Definitions:** Map provider IDs (e.g., `tokenrouter`, `elevenlabs`, `vercel`) to base URLs and authentication details (header names and token prefixes). For example, ElevenLabs uses the nonstandard header `xi-api-key` [gateway/media_catalog.json:19-43]().

- **Capabilities:** Define media generation types like `text_to_video`, `text_to_image`, and `text_to_speech`. Each capability lists an ordered array of **candidates** (models/endpoints).

- **Candidates:** Enumerate model identifiers, parameter lists (`params`), accepted inputs and outputs, fixed or supported resolutions and durations, and flags like `accepts_input_image`. Each candidate includes measured latency, cost in USD, and verification status from live tests [gateway/media_catalog.json:45-150]().

- **Quota and Verification:** Tracks quota info (`quota_measured`), measured spend, and verification metadata for operational transparency.

The catalog drives candidate selection logic and is the authoritative source for request shaping and cost control.

See details and example entries in: [Media Catalog and Provider Registry](#5.2).

---

### 3. Media MCP Server and Canvas

Agents interact with the Media Plane primarily through a dedicated MCP server, exposed by the gateway under the route `/v1/mcp/media`:

- **MCP Server Interface:** The media MCP server implements a suite of callable tools, including `generate_video`, `generate_image`, `generate_speech`, `generate_music`, and `check_jobs`. These accept parameters defining media requests and return job information or results [gateway/tests/test_media_mcp.py:77-90]().

- **Job Lifecycle Management:** Since many media requests are asynchronous and can outlive a single agent turn, the MCP server manages job creation, polling job status, retries, failure quarantine, and media file assembly.

- **Canvas and Timeline:** The MCP server supports a **canvas/storyboard system** that enables assembling and editing a media timeline, stitching multiple clips, images, and audio segments into a composite film that can be exported [gateway/media_plane.py:117-118]().

- **Credential Security Enforcement:** The MCP interface enforces strict credential isolation, ensuring provider API keys never appear in responses or logs accessible to agents, avoiding leakage [gateway/tests/test_media_mcp.py:1-120]().

- **Integration with Agent Sessions:** The MCP server is registered via kit manifests and launched for sessions as an ordinary MCP server, accessible as a media toolset within agent workflows.

For a deep exploration of the MCP server, canvas system, timeline assembly, and job polling, see: [Media MCP Server and Canvas](#5.3).

---

## Media Generation Request Lifecycle

To illustrate the end-to-end flow from agent request to final media artifact:

```mermaid
sequenceDiagram
    participant Agent as "Agent (Runner)"
    participant MCP as "Media MCP Server (mcp.media)"
    participant Plane as "Media Plane Core (media_plane.py)"
    participant Prov as "External Media Provider API"

    Agent->>MCP: generate_video(prompt="a cat", duration=5)
    MCP->>Plane: submit_capability("text_to_video", {"prompt": "a cat", "duration": 5})
    Plane->>MediaCatalog: load capabilities and candidates
    Plane->>Plane: filter_candidates(exclude quarantined, check params)
    Plane->>Candidate: select best candidate e.g., vercel/seedance-2.5
    Plane->>Plane: build_submit(request adapted to candidate)
    Plane->>Prov: POST /v4/ai/video-model/start with auth header
    Prov-->>Plane: 202 Accepted with job_id
    Plane-->>MCP: return MediaJob(id=job_id, status="queued")
    
    Note over Agent,MCP: Job runs asynchronously

    Agent->>MCP: check_jobs([job_id])
    MCP->>Plane: poll_job(job_id)
    Plane->>Prov: GET /v4/ai/video-model/status?id=job_id
    Prov-->>Plane: 200 OK with completed status & result_url
    Plane->>Plane: download & verify media file
    Plane-->>MCP: job_complete(media_path)
    MCP-->>Agent: "Video ready at URL"
```

This lifecycle supports multiple provider shapes, enforces budget and security limits, and integrates with the persistent canvas/timeline framework.

**Sources:** [gateway/media_plane.py:111-118](), [gateway/tests/test_media_mcp.py:1-100](), [gateway/media_catalog.json:48-71]()

---

## Summary and Navigation

The Media Plane subsystem encapsulates complex handling of multi-modal media generation by routing capability requests to verified candidates, ensuring secure and cost-controlled access to heterogeneous third-party providers. It exposes a robust MCP interface for agent orchestration and supports assembly of complex media timelines.

For readers seeking detailed technical knowledge, deep dives into these three major topics are provided as linked child pages:

| Child Page | Description |
|-|-|
| [Media Plane Core](#5.1) | In-depth analysis of `media_plane.py` core logic including candidate selection, request shaping, quarantine, security, and ffmpeg-based verification. |
| [Media Catalog and Provider Registry](#5.2) | Explains the provider & capability JSON catalog, candidate definitions, quota and cost tracking, and how to extend or disable models. |
| [Media MCP Server and Canvas](#5.3) | Details the gateway’s media MCP server interface, tools available, the canvas/storyboard model, timeline assembly, and job lifecycle/polling steps. |

These pages provide the internal design and API specifics necessary for advanced development and integration.

---

**Sources:**

- [gateway/media_plane.py:1-121]()
- [gateway/media_catalog.json:1-150]()
- [gateway/tests/test_media_mcp.py:1-120]()
- [gateway/tests/test_media_attack.py:1-22]()

---

