<!-- source: DeepWiki mcp.deepwiki.com · repo AnthonyDavidAdams/substack-api-reference · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ENDPOINTS.md](ENDPOINTS.md)
- [README.md](README.md)

</details>



The **Substack Unofficial API Reference** is a comprehensive technical map of Substack’s internal, undocumented JSON API. It provides a detailed inventory of the endpoints used by the Substack web application to perform actions ranging from simple profile retrieval to complex multi-stage media uploads and post publishing.

The repository serves as a canonical reference for developers building custom clients, automation scripts, or AI agents that interact with Substack. It covers 129 verified endpoints captured through 14 rounds of empirical testing and reverse-engineering [README.md:3-10]().

## System Architecture & Hosts

Substack utilizes a two-host architecture for its API. Requests are routed differently depending on whether they affect global account state or specific publication content [ENDPOINTS.md:9-11]().

1.  **Global Host (`substack.com`)**: Handles account-wide data, authentication, global reader feeds, and discovery [ENDPOINTS.md:10]().
2.  **Publication Host (`{subdomain}.substack.com`)**: Handles publication-specific operations including drafts, posts, subscriber management, and analytics [ENDPOINTS.md:11]().

### Host to Code Entity Mapping
The following diagram illustrates how logical system domains map to specific hostnames and the primary code entities defined in the OpenAPI specification.

**Diagram: System Domain to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Global Domain (substack.com)"
        A["Account & Profile"] -->|"/api/v1/user/profile/self"| B["SubstackProfile"]
        C["Authentication"] -->|"/api/v1/login"| D["Session Cookies"]
        E["Reader Feed"] -->|"/api/v1/reader/posts"| F["Global Feed"]
    end

    subgraph "Publication Domain ({subdomain}.substack.com)"
        G["Content Lifecycle"] -->|"/api/v1/drafts"| H["SubstackDraft"]
        I["Analytics"] -->|"/api/v1/post_management/detail"| J["PostStats"]
        K["Community"] -->|"/api/v1/comment/feed"| L["communityPost"]
    end

    B --- B_ID["[openapi.yaml: SubstackProfile]"]
    H --- H_ID["[openapi.yaml: SubstackDraft]"]
    J --- J_ID["[openapi.yaml: PostStats]"]
    L --- L_ID["[openapi.yaml: communityPost]"]
```
Sources: [ENDPOINTS.md:9-11](), [openapi.yaml:1-50]()

## Core Documentation Sections

The reference is divided into several specialized areas to facilitate different integration needs. For a deep dive into specific topics, refer to the child pages listed below.

### [Project Purpose & Scope](#1.1)
This section details the motivation for the project and the taxonomy used to classify endpoint reliability. It explains the "Verification Status" system:
*   ✅ **Verified**: Tested and structure confirmed.
*   🟡 **Reported**: Documented elsewhere but not re-tested.
*   ❓ **Inferred**: Pattern-guessed.
*   🔒 **Gated**: Requires specific browser headers or "Two-Host Trick".
*   ❌ **Dead**: Confirmed 404.

Sources: [ENDPOINTS.md:3-7](), [README.md:116-122]()

### [Repository Structure & Files](#1.2)
A guide to the physical organization of the repository. Key files include:
*   `ENDPOINTS.md`: The human-readable catalog of all routes [ENDPOINTS.md:1-100]().
*   `openapi.yaml`: The machine-readable OpenAPI 3.1 specification [README.md:54]().
*   `AUTH.md`: Documentation on session-cookie extraction and usage [README.md:55]().
*   `SKILL.md`: An AI-ready manifest for LLM agents [README.md:56]().

Sources: [README.md:51-59]()

### [Capture Methodology](#1.3)
Details the 14-round capture process used to generate this reference. It describes the transition from passive observation to active "empirical-error field discovery"—a technique of sending intentionally malformed requests to the API to force error messages that reveal required schema fields [README.md:128-136]().

Sources: [README.md:128-140]()

## Integration Summary

The repository provides multiple paths for technical integration, from raw `curl` commands to fully typed SDKs.

| Method | Description | Primary File |
| :--- | :--- | :--- |
| **Manual / Shell** | Direct HTTP calls using `curl` with session cookies. | `examples/curl/` |
| **Typed SDK** | Generating clients for TS, Python, or Go via OpenAPI. | `openapi.yaml` |
| **TypeScript** | A pre-built minimal client class with standard CRUD methods. | `examples/typescript/client.ts` |
| **AI Agents** | Using the Skill manifest to allow LLMs to drive the API. | `SKILL.md` |

### API Interaction Flow
This diagram bridges the natural language intent of "Publishing a Post" to the specific code entities and endpoints required.

**Diagram: Intent to Code Entity Flow**
```mermaid
sequenceDiagram
    participant U as User Intent
    participant C as "TypeScript Client [examples/typescript/client.ts]"
    participant A as "Substack API"

    U->>C: "Create a new draft"
    C->>A: "POST /api/v1/drafts"
    Note over A: "Uses SubstackDraft Schema"
    A-->>C: "Returns { id: draft_id }"
    
    U->>C: "Publish the draft"
    C->>A: "PUT /api/v1/drafts/{id}/publish"
    Note over A: "Body: { send: true }"
    A-->>C: "200 OK (Post Published)"
```
Sources: [ENDPOINTS.md:164-204](), [examples/typescript/client.ts:1-100]()

For more information on authentication and specific domain implementations, please navigate to the respective child pages.

---

