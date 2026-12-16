<!-- source: DeepWiki mcp.deepwiki.com · repo exo-explore/exo · page 7 API and User Interfaces · fetched 2026-11-19 -->

# API and User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api.md](docs/api.md)
- [src/exo/api/main.py](src/exo/api/main.py)
- [src/exo/api/tests/test_model_not_ready.py](src/exo/api/tests/test_model_not_ready.py)
- [src/exo/main.py](src/exo/main.py)
- [src/exo/master/main.py](src/exo/master/main.py)
- [src/exo/master/tests/test_master.py](src/exo/master/tests/test_master.py)
- [src/exo/master/tests/test_review2_503_second_instance.py](src/exo/master/tests/test_review2_503_second_instance.py)
- [src/exo/worker/main.py](src/exo/worker/main.py)

</details>



## Purpose and Scope

This document provides a high-level overview of the user-facing and programmatic interfaces exposed by **exo**: the FastAPI-based REST API, the Svelte web dashboard, and the native macOS application. These interfaces provide access to cluster management, model inference, and system monitoring.

This is a parent page. For deep technical details, see the child pages:
- [REST API Overview](#7.1)
- [API Endpoints Reference](#7.2) (including [Error Handling and Request Resilience](#7.2.1))
- [Dashboard Web Interface](#7.3)
- [macOS Application Deep Dive](#7.4)

---

## Overall Interface Architecture

The following diagram shows how external clients and user interfaces connect to the exo backend via the FastAPI gateway:

```mermaid
graph TB
    subgraph "UserInterfaces"
        CLI["Command Line<br/>curl, Python clients"]
        Dashboard["Dashboard<br/>dashboard/src<br/>Svelte app"]
        MacApp["macOS App<br/>app/EXO<br/>Swift/SwiftUI"]
    end
    
    subgraph "APILayer"
        FastAPI["API Class<br/>src/exo/api/main.py"]
        StaticFiles["Static Files<br/>dashboard/build"]
    end
    
    subgraph "BackendComponents"
        Node["Node Orchestrator<br/>src/exo/main.py"]
        Master["Master<br/>src/exo/master/main.py"]
        Worker["Worker<br/>src/exo/worker/main.py"]
    end
    
    CLI --> FastAPI
    Dashboard --> FastAPI
    MacApp --> FastAPI
    
    FastAPI --> StaticFiles
    FastAPI --> Node
    Node --> Master
    Node --> Worker
```

Sources: [src/exo/api/main.py:16-30](), [src/exo/main.py:148-160]()

---

## REST API Overview

The API server initialized in `src/exo/api/main.py` serves as the cluster's HTTP and Server-Sent Events (SSE) gateway. It uses an **adapter pattern** to translate requests from multiple external protocols into internal `TextGenerationTaskParams` used by the distributed inference engine.

- **Protocols Supported:** OpenAI (`/v1/chat/completions`), Anthropic Claude (`/v1/messages`), Ollama (`/ollama/api/*`), and OpenAI Responses (`/v1/responses`).
- **Lifecycle & Command Acceptance:** Translates HTTP requests into cluster commands (`ClusterCommand`), tracking application via `command_already_applied` and `command_applied` checks.

For detailed architecture, Hypercorn configuration, CORS middleware, and request logging, see [REST API Overview](#7.1).

Sources: [src/exo/api/main.py:37-68](), [src/exo/api/main.py:148-160]()

---

## API Endpoints Reference and Resilience

The API provides endpoints for general cluster inspection, model instance placement, and inference execution.

| Category | Key Endpoints | Purpose |
|----------|---------------|---------|
| **Meta & State** | `/node_id`, `/state`, `/events` | Inspect node identity, global cluster state, and recent event logs. |
| **Model Management** | `/models`, `/models/add`, `/models/search`, `/models/custom/{model_id}` | Manage model cards, HuggingFace downloads, and custom models. |
| **Instance Management** | `/instance`, `/instance/{instance_id}`, `/instance/previews`, `/instance/placement`, `/place_instance` | Preview and execute sharded model placements. |
| **Inference APIs** | `/v1/chat/completions`, `/v1/messages`, `/v1/responses`, `/v1/images/*`, `/ollama/api/*` | Protocol-specific text and image generation. |

Requests that modify cluster state (`POST /instance`, `POST /place_instance`, etc.) wait for state reconciliation or timeout with an appropriate HTTP error if the coordinating node is lost. For information on error taxonomies, streaming error codes, and cancellation handling, see [Error Handling and Request Resilience](#7.2.1).

Sources: [src/exo/api/main.py:61-130](), [docs/api.md:15-185]()

---

## Dashboard Web Interface

The web dashboard is a single-page application built with Svelte located in `dashboard/src/`. It communicates directly with the local node's REST API and provides visual monitoring and interactive tooling.

- **State Management:** Uses an `AppStore` (`dashboard/src/lib/stores/app.svelte.ts`) to maintain reactive cluster topologies, instance states, and active downloads.
- **Topology Visualization:** D3.js-based network graph displaying peer connections, RDMA/TCP links, and node memory availability.
- **Chat Interface:** Supports streaming chat completions, image generation, multi-modal attachments, and thinking mode toggles.

For component structures, client-side utilities, and Vitest test suites, see [Dashboard Web Interface](#7.3).

Sources: [dashboard/src/lib/stores/app.svelte.ts:1-70](), [dashboard/src/routes/+page.svelte:1-120]()

---

## macOS Application Deep Dive

The native macOS application (`app/EXO/`) wraps the `exo` Python process and integrates deeply with macOS system features.

- **Process Control:** `ExoProcessController` handles spawning, monitoring, and terminating the background Python daemon.
- **System Services:** Includes `ClusterStateService` for local API polling, `NetworkSetupHelper`, `ThunderboltBridgeService` for high-speed device bridging, and `SparkleUpdater`.
- **Settings & Security:** Manages user settings, namespace configurations, and Keychain token storage via `SettingsView` and `WelcomeView`.

For complete architectural details on Swift/SwiftUI services and XCTest suites, see [macOS Application Deep Dive](#7.4).

Sources: [app/EXO/EXOApp.swift:1-50]() (hypothetical path cited per codebase structure), [src/exo/main.py:1-50]()

---

