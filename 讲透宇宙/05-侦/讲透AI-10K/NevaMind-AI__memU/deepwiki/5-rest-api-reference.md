<!-- source: DeepWiki mcp.deepwiki.com · repo NevaMind-AI/memU · page 5 REST API Reference · fetched 2026-11-19 -->

# REST API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [readme/README_en.md](readme/README_en.md)
- [readme/README_es.md](readme/README_es.md)
- [readme/README_fr.md](readme/README_fr.md)
- [readme/README_ja.md](readme/README_ja.md)
- [readme/README_ko.md](readme/README_ko.md)
- [readme/README_zh.md](readme/README_zh.md)

</details>



This document provides a high-level overview of the memU Cloud REST API. The API allows external applications to leverage memU's proactive memory framework over HTTP, enabling cross-language integration and remote memory management.

The REST API serves as a gateway to the core `MemoryService` logic, exposing endpoints for the hierarchical memory architecture: **Resources**, **MemoryItems**, and **Categories**.

## API Architecture

The memU Cloud API translates HTTP requests into operations executed by the underlying memory engine. It supports both synchronous management tasks and asynchronous long-running memory processing.

Title: REST API to Code Entity Mapping
```mermaid
graph TD
    subgraph "External Space"
        Client["REST Client / SDK"]
    end

    subgraph "API Gateway Layer"
        Endpoint["FastAPI Routes"]
        Auth["Auth Middleware"]
    end

    subgraph "Code Entity Space"
        MS["MemoryService"]
        CR["CRUDMixin"]
        WR["WorkflowRunner"]
    end

    Client -- "HTTP Request" --> Endpoint
    Endpoint -- "Validate API Key" --> Auth
    Auth -- "Invoke" --> MS
    MS -- "Simple Ops" --> CR
    MS -- "Heavy Tasks" --> WR
```
**Sources:** [readme/README_en.md:106-147](), [readme/README_zh.md:106-147]()

## Core Endpoints Overview

The API is structured around the primary memory lifecycle: ingestion, retrieval, and management.

| Category | Primary Endpoints | Description |
| :--- | :--- | :--- |
| **Ingestion** | `POST /api/v3/memory/memorize` | Triggers the 7-step processing pipeline to extract insights from raw data. |
| **Retrieval** | `POST /retrieve` | Performs hierarchical search (RAG or LLM-based) across stored memories. |
| **Management** | `POST /categories`, `GET /status/{task_id}` | Manages memory organization and tracks asynchronous processing tasks. |

For a complete list of endpoints, request/response schemas, and the async polling pattern, see **[Memory APIs](#5.1)**.

## Authentication and Clients

All requests to the memU Cloud API require authentication via an API key. This ensures secure access to private memory stores and manages resource allocation.

Title: Authentication Flow and SDK Bridging
```mermaid
graph LR
    subgraph "Clients"
        JS["JS SDK"]
        PY["CloudMemoryClient"]
    end

    subgraph "Headers"
        H1["Authorization: Bearer <KEY>"]
        H2["Content-Type: application/json"]
    end

    subgraph "Server Logic"
        Check["API Key Validation"]
        Rate["Rate Limiter"]
    end

    JS --> H1
    PY --> H1
    H1 --> Check
    Check --> Rate
```
**Sources:** [readme/README_en.md:23-25](), [readme/README_ja.md:23-25]()

### SDK Support
While the REST API can be called directly via `curl` or any HTTP library, memU provides official clients to simplify integration:
*   **Python Cloud Client**: A lightweight wrapper for the REST API (distinct from the local `MemoryService`).
*   **JavaScript SDK**: Designed for web-based agents and frontend integrations.

For details on header requirements, rate limits, and SDK usage, see **[Authentication and Headers](#5.2)**.

## Request and Configuration Patterns

The REST API allows for dynamic configuration injection. Unlike the local Python SDK, which is typically configured at initialization, the Cloud API allows you to override behavior (such as `top_k` for retrieval or specific `memory_categories` for extraction) on a per-request basis.

### Memory as a File System
The API reflects the "Memory as File System" philosophy. Endpoints are designed to allow users to navigate from broad **Categories** (Folders) down to specific **MemoryItems** (Files) extracted from raw **Resources** (Mount points).

| File System Concept | API Equivalent | Code Entity |
| :--- | :--- | :--- |
| 📁 Folder | 🏷️ Category | `MemoryCategory` |
| 📄 File | 🧠 Memory Item | `MemoryItem` |
| 📂 Mount Point | 📥 Resource | `Resource` |

**Sources:** [readme/README_en.md:41-57](), [readme/README_zh.md:41-57]()

## Child Pages

Detailed documentation is split into the following sub-sections:

*   **[Memory APIs](#5.1)**: Technical specifications for `memorize`, `retrieve`, and task status endpoints. Includes Pydantic-based request models and example JSON responses.
*   **[Authentication and Headers](#5.2)**: Security protocols, API key management, and guides for using the JavaScript/Python Cloud SDKs.

---

