# Page: Overview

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

# Page: Project Purpose & Scope

# Project Purpose & Scope

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ENDPOINTS.md](ENDPOINTS.md)
- [README.md](README.md)

</details>



The Substack Unofficial API Reference is a technical map of the undocumented internal JSON API used by the Substack web application. This project serves as a canonical endpoint reference for developers building third-party clients, automation scripts, or AI agents that interact with Substack's ecosystem [README.md:1-12]().

## Motivation & Goals

Substack does not provide a public-facing API for developers. Instead, the official web application communicates with a private API located at `https://substack.com/api/v1/*` and various publication-specific subdomains [README.md:18-19](). 

This project was initiated to:
1.  **Centralize Knowledge**: Converge fragmented community efforts (e.g., Python and TypeScript clients) into a single, verified source of truth [README.md:20-27]().
2.  **Enable Automation**: Provide the necessary schemas and authentication patterns to perform CRUD operations on drafts, posts, and publication settings programmatically [README.md:84-103]().
3.  **Support AI Agents**: Offer a machine-readable manifest (`SKILL.md`) that allows LLM-based agents to drive the API with safety guardrails [README.md:56]().

### API Interaction Flow
The following diagram illustrates how a client interacts with the two distinct host environments using the session-based authentication discovered during reverse engineering.

**Substack API Request Lifecycle**
```mermaid
graph TD
    subgraph "Client Space"
        A["Client Script/Agent"]
    end

    subgraph "Authentication"
        B["connect.sid & substack.sid"]
    end

    subgraph "Substack API Infrastructure"
        C["Global Host: substack.com"]
        D["Pub Host: {subdomain}.substack.com"]
    end

    A -->|"1. Identify Identity"| C
    C -.->|"GET /api/v1/user/profile/self"| B
    B -->|"Returns publicationUserId"| A
    
    A -->|"2. Content Operations"| D
    D -.->|"POST /api/v1/drafts"| B
    B -->|"Returns draft_id"| A
```
Sources: [ENDPOINTS.md:9-13](), [ENDPOINTS.md:19-21](), [ENDPOINTS.md:164-165]()

## Architectural Scope: The Two-Host Model

The API architecture is split across two primary host families. Every request must be routed to the correct host or the server will return a `404 Not Found` or `403 Forbidden` [ENDPOINTS.md:9-11]().

| Host Type | Pattern | Primary Responsibilities |
| :--- | :--- | :--- |
| **Global Host** | `substack.com` | Account settings, user profile, global reader feed, authentication, and blocked users [ENDPOINTS.md:10](), [ENDPOINTS.md:17-100](). |
| **Publication Host** | `{subdomain}.substack.com` | Drafts, post publishing, subscriber management, analytics, and publication-specific settings [ENDPOINTS.md:11](), [ENDPOINTS.md:151-210](). |

Sources: [ENDPOINTS.md:9-11](), [README.md:78-79]()

## Verification Status Taxonomy

To maintain high data integrity, every endpoint in the reference is classified based on its verification status. This allows developers to distinguish between production-ready endpoints and those that are experimental or dead [ENDPOINTS.md:3-7]().

| Status | Symbol | Definition |
| :--- | :--- | :--- |
| **Verified** | ✅ | Personally tested with `curl` in 2026; response structure and required fields are documented [ENDPOINTS.md:4](). |
| **Reported** | 🟡 | Documented in other community clients but not yet independently re-tested in this repo [ENDPOINTS.md:5](). |
| **Inferred** | ❓ | Pattern-guessed based on similar routes; no successful call has been observed yet [ENDPOINTS.md:6](). |
| **Gated** | 🔒 | Endpoint exists but is protected by additional browser-level checks (e.g., Referer headers or fingerprinting) [README.md:122](). |
| **Dead** | ❌ | Tested and confirmed to return `404`; documented to prevent future redundant testing [ENDPOINTS.md:7](). |

Sources: [ENDPOINTS.md:3-7](), [README.md:116-123]()

## Technical Coverage

The project covers 129 verified endpoints spanning the entire Substack feature set [README.md:3]().

### Data Entities & Code Mapping
The following diagram maps the logical API domains to the specific endpoints and data shapes defined in the documentation.

**Logical Domain to Endpoint Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        User["User Identity"]
        Content["Post Content"]
        Stats["Analytics"]
        Media["Media Assets"]
    end

    subgraph "Code Entity Space (API)"
        E1["GET /api/v1/user/profile/self"]
        E2["POST /api/v1/drafts"]
        E3["GET /api/v1/post_management/detail/{id}"]
        E4["POST /api/v1/image"]
    end

    subgraph "Data Schemas"
        S1["SubstackProfile"]
        S2["SubstackDraft"]
        S3["PostStats"]
    end

    User --> E1
    E1 --> S1
    
    Content --> E2
    E2 --> S2
    
    Stats --> E3
    E3 --> S3
    
    Media --> E4
```
Sources: [ENDPOINTS.md:19-44](), [ENDPOINTS.md:164-183](), [README.md:82-103]()

### Functional Areas
*   **Content Lifecycle**: Full CRUD for drafts, including the irreversible `PUT /api/v1/drafts/{id}/publish` action [ENDPOINTS.md:193-204]().
*   **Media Pipeline**: Handling of synchronous image uploads and complex asynchronous S3 multipart uploads for audio/video [README.md:101-103]().
*   **Community Engagement**: Management of Notes, Substack Chat threads, and reader reactions [README.md:98-100]().
*   **Analytics**: Access to the `PostStats` object containing 31 engagement fields and publication-wide growth events [README.md:88-89]().

Sources: [ENDPOINTS.md:151-220](), [README.md:82-103]()

---

# Page: Repository Structure & Files

# Repository Structure & Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [openapi.yaml](openapi.yaml)

</details>



This page details the organization of the Substack Unofficial API Reference repository. The project is structured to serve as both a human-readable documentation site and a machine-readable source of truth for generating API clients and AI agent skills [README.md:10-10]().

The repository follows a flat structure for core documentation, with specialized directories for implementation examples and automation manifests [README.md:51-58]().

## Core Documentation Files

The primary documentation is contained within three Markdown files and one YAML specification.

| File | Role | Key Technical Detail |
| :--- | :--- | :--- |
| `ENDPOINTS.md` | Human-readable catalog | Lists 129 verified endpoints with body shapes and sample responses [README.md:3-6](). |
| `openapi.yaml` | Machine-readable spec | OpenAPI 3.1 definition covering 125 operations and 51 schemas [openapi.yaml:1-5](). |
| `AUTH.md` | Security & Session guide | Documents the `connect.sid` and `substack.sid` cookie-based authentication [README.md:55-55](). |
| `SKILL.md` | AI Agent Manifest | Claude-optimized SDK manifest for driving the API via LLMs [README.md:56-56](). |

### File Relationship & Data Flow
The following diagram illustrates how these files relate to the live Substack infrastructure and how they are used to generate downstream assets.

**System Entity Mapping: Documentation to Infrastructure**
```mermaid
graph TD
    subgraph "Substack Infrastructure"
        AccountHost["substack.com"]
        PubHost["{subdomain}.substack.com"]
    end

    subgraph "Repository Source of Truth"
        OAS["openapi.yaml"]
        EP["ENDPOINTS.md"]
        AUTH["AUTH.md"]
    end

    subgraph "Implementation Layer"
        CURL["examples/curl/"]
        TS["examples/typescript/client.ts"]
        SKILL["SKILL.md"]
    end

    AccountHost -- "Reverse Engineered" --> OAS
    PubHost -- "Reverse Engineered" --> OAS
    OAS -- "Defines Schema" --> EP
    AUTH -- "Auth Strategy" --> CURL
    AUTH -- "Auth Strategy" --> TS
    OAS -- "Generates" --> TS
    SKILL -- "References" --> OAS
```
**Sources:** [README.md:16-18](), [README.md:51-58](), [openapi.yaml:13-21]()

---

## Technical File Details

### openapi.yaml
This is the central architectural document. It models Substack's two-host architecture using the `servers` array with a `subdomain` variable [openapi.yaml:43-52](). It defines the core data models used across the API, such as `UserProfileSelf` [openapi.yaml:150-168]() and `Publication` [openapi.yaml:195-224]().

### SKILL.md
A specialized manifest that translates the technical API definitions into a format digestible by AI agents (specifically Claude). It encapsulates the safety patterns required for destructive actions, such as the "draft-and-confirm" flow for publishing posts [README.md:56-56]().

### examples/ Directory
This directory contains functional implementations of the API reference.

*   **`examples/curl/`**: Contains shell scripts for common tasks:
    *   `01-validate-cookie.sh`: Verifies session validity [README.md:38-39]().
    *   `02-create-draft.sh`: Demonstrates `POST /drafts` payload structure [README.md:42-46]().
    *   `03-publish-draft.sh`: Demonstrates the transition from draft to published post.
*   **`examples/typescript/`**: Contains a minimal, typed client. It includes a `Substack` class that manages headers and request logic (`req<T>`), and maps API responses to TypeScript interfaces [README.md:58-58]().

---

## Mapping Code Entities to API Logic

The repository uses specific naming conventions to link documentation to the actual JSON structures returned by Substack.

**Logic Mapping: Code Symbols to API Domains**
```mermaid
graph LR
    subgraph "Code Entity Space"
        subdomain["subdomain variable"]
        connect_sid["connect.sid cookie"]
        PublicationUser["PublicationUser Schema"]
        DraftsAPI["POST /api/v1/drafts"]
    end

    subgraph "Natural Language Space"
        subdomain -- "Points to" --> PubSpecific["Publication-scoped endpoints"]
        connect_sid -- "Authenticates" --> Session["User Session"]
        PublicationUser -- "Identifies" --> Author["Draft Byline / Author ID"]
        DraftsAPI -- "Initiates" --> Lifecycle["Content Creation Pipeline"]
    end
```
**Sources:** [openapi.yaml:48-51](), [openapi.yaml:112-116](), [openapi.yaml:169-182](), [README.md:42-46]()

## File Consultation Guide

| Task | Primary File | Secondary File |
| :--- | :--- | :--- |
| **Exploring available fields** | `ENDPOINTS.md` | `openapi.yaml` (schemas) |
| **Generating a new SDK** | `openapi.yaml` | `README.md` (generator commands) |
| **Debugging Auth errors** | `AUTH.md` | `examples/curl/01-validate-cookie.sh` |
| **Implementing a write-flow** | `examples/typescript/` | `ENDPOINTS.md` (body shapes) |
| **Building an AI Tool** | `SKILL.md` | `openapi.yaml` |

**Sources:** [README.md:51-58](), [README.md:60-76](), [openapi.yaml:13-31]()

---

# Page: Capture Methodology

# Capture Methodology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The Substack Unofficial API Reference was compiled through a multi-stage reverse-engineering process. Because Substack's internal API is undocumented and serves a complex Single Page Application (SPA), no single capture method was sufficient to map the entire surface area. The project utilized 14 progressive "Capture Rounds" to verify 129 endpoints [README.md:3-7]().

## Overview of Capture Rounds

The methodology evolved from passive observation to active "empirical-error" probing to ensure that not only the endpoints, but also the required field constraints and hidden parameters, were documented.

### The Three-Tier Methodology Stack

| Technique | Primary Purpose | Key Advantage |
| :--- | :--- | :--- |
| **Passive curl Probing** | Read-side discovery | Rapidly maps GET endpoints and public data structures. |
| **Playwright Headless Capture** | Automated SPA traversal | Captures high-volume background requests (analytics, heartbeats). |
| **Monkey-patched Extension** | Write-side capture | Captures POST/PUT bodies that only trigger on specific UI interactions. |

Sources: [README.md:130-136]()

---

## 1. Passive curl Probing & Empirical-Error Discovery

The initial discovery phase focused on the "Read Side" of the API. By utilizing a valid `connect.sid` cookie, the API was probed for standard REST patterns [README.md:84-92]().

### Empirical-Error Field Discovery
To map the "Write Side" (POST/PUT/DELETE) without full documentation, the project employed **Empirical-Error Field Discovery**. This involves sending intentionally malformed or empty JSON payloads to known endpoints to trigger Substack's server-side validation messages.

*   **Mechanism:** Sending `{}` to a POST endpoint often returns a `400 Bad Request` with a JSON body listing missing required keys.
*   **Result:** This technique was used to discover critical fields like `trigger_at` for scheduled posts and the specific requirements for `draft_bylines` [README.md:132-133]().

### Data Flow: Passive Probing
```mermaid
graph TD
    subgraph "Local Environment"
        [Terminal] -- "curl -H 'Cookie: ...'" --> [Request_Buffer]
    end

    subgraph "Substack Infrastructure"
        [Request_Buffer] -- "GET /api/v1/user/profile/self" --> [Global_Host]
        [Request_Buffer] -- "GET /api/v1/posts" --> [Subdomain_Host]
        [Global_Host] -- "JSON Response" --> [Local_Environment]
        [Subdomain_Host] -- "JSON Response" --> [Local_Environment]
    end

    [Local_Environment] -- "Manual Analysis" --> [ENDPOINTS.md]
```
Sources: [README.md:132-133](), [README.md:33-47]()

---

## 2. Playwright Headless Capture

To capture endpoints triggered by complex UI state transitions (e.g., navigating the dashboard or loading deep analytics), a Playwright-based headless browser was used.

### Implementation
1.  **Session Injection:** A valid session cookie is injected into the Playwright browser context.
2.  **Automated Traversal:** Scripts navigate to `https://{subdomain}.substack.com/publish` and other administrative routes.
3.  **Network Interception:** The script listens to the `request` and `response` events, filtering for URLs containing `/api/v1/`.

This method was essential for documenting the **Analytics & Subscriber Stats** surface, which involves high-frequency calls to `post_management/detail` and `publish-dashboard/summary` [README.md:88-89]().

Sources: [README.md:134-135]()

---

## 3. Chrome Extension Monkey-Patching

The most difficult data to capture were the "Write Side" payloads for actions that are destructive or irreversible (e.g., publishing a post or deleting a recommendation). Because standard DevTools logs can be cleared during React-driven page reloads, a custom Chrome extension approach was used.

### Technique: Patching window.fetch and XHR
The capture tool monkey-patches `window.fetch` and `XMLHttpRequest.send` to intercept request bodies before they are sent to the network.

*   **Persistence:** Captured data is written to `localStorage` or a persistent background script log. This ensures that if the UI performs a `window.location.reload()` after a successful `PUT` request, the request body is not lost.
*   **Cycle:** An "Add-then-Revert" cycle was used—performing an action (like adding a recommendation) to capture the `PUT` body, followed immediately by a `DELETE` to restore the account state [README.md:134-135]().

### Logic: Extension Interception
```mermaid
sequenceDiagram
    participant UI as "Substack UI (React)"
    participant WP as "Monkey-patched window.fetch"
    participant LS as "localStorage Log"
    participant API as "Substack API"

    UI->>WP: fetch('/api/v1/drafts', {method: 'POST', body: ...})
    Note over WP: Extract JSON Body
    WP->>LS: Append(timestamp, method, url, body)
    WP->>API: Forward Original Request
    API-->>WP: 200 OK
    WP-->>UI: Return Response
    Note over UI: Page Reloads / State Resets
    Note right of LS: Data remains for extraction
```
Sources: [README.md:134-135]()

---

## Summary of Capture Rounds

The project reached a "Verified" status across 129 endpoints through 14 rounds of these combined techniques [README.md:3-7]().

| Round Range | Focus | Technique Used |
| :--- | :--- | :--- |
| **Rounds 1-4** | Core Read API | Passive curl probing. |
| **Rounds 5-8** | Drafts & Posts | Playwright + Manual DevTools capture. |
| **Rounds 9-12** | Settings & Recommendations | Extension-based monkey-patching. |
| **Rounds 13-14** | Media & Multi-part | S3 upload sequence tracing. |

Sources: [README.md:130-136]()

---

# Page: Authentication

# Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AUTH.md](AUTH.md)

</details>



Substack does not provide a formal API key program or OAuth2 flows for third-party integrations. Instead, the API relies entirely on **session-cookie authentication**, leveraging the same identifiers used by the web application to maintain user state [AUTH.md:3-5]().

## System Overview

Authentication is achieved by passing browser-generated session cookies in the `Cookie` header of every request. Because Substack uses a standard Express-based session management system, these cookies are long-lived and grant full administrative access to the associated account [AUTH.md:11-12, 85-90]().

### Authentication Flow
The following diagram illustrates how a client (browser or script) transitions from a standard login to an authenticated API state.

**Auth State Transition**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User logs in via Web UI"]
        Script["Server-side Script / SDK"]
    end

    subgraph "Code Entity Space"
        Browser["Browser Storage"]
        Cookie1["connect.sid"]
        Cookie2["substack.sid"]
        Request["fetch() / requests.get()"]
        UA["User-Agent Header"]
    end

    User --> Browser
    Browser -- "Extract via DevTools" --> Script
    Script -- "Injects into" --> Request
    Cookie1 -.-> Request
    Cookie2 -.-> Request
    UA -- "Mozilla/5.0" --> Request
    Request -- "HTTPS with Cookie Header" --> SubstackAPI["Substack API"]
```
Sources: [AUTH.md:3-22](), [AUTH.md:102-120]()

## Key Authentication Components

### Session Cookies
Substack utilizes two primary cookie identifiers. While `connect.sid` is the modern standard for Express-signed cookies, older accounts or specific legacy endpoints may still reference `substack.sid` [AUTH.md:9-12]().

For more details on cookie formats, the `s%3A` prefix, and security flags, see **[Session Cookies: connect.sid & substack.sid](#2.1)**.

### Extraction Methods
Since cookies are marked as `HttpOnly`, they cannot be accessed via standard client-side JavaScript (`document.cookie`). Developers must use manual or elevated-permission methods to retrieve them [AUTH.md:24-26]().

| Method | Tooling | Effort |
| :--- | :--- | :--- |
| **Browser Extension** | `chrome.cookies` API | Low (Automated) |
| **DevTools** | Application Tab | Medium (Manual) |
| **Network Inspection** | Request Headers | Medium (Manual) |

For step-by-step guides on these methods, see **[Extracting the Cookie](#2.2)**.

### Implementation & Constraints
When using these cookies in server-side environments (Node.js, Python), specific headers like `User-Agent` must be spoofed to avoid 403 Forbidden errors triggered by Substack’s Web Application Firewall (WAF) [AUTH.md:107, 118]().

**Client-Side Entity Mapping**
```mermaid
graph LR
    subgraph "Client Entities"
        SDK["examples/typescript/client.ts"]
        Curl["examples/curl/01-validate-cookie.sh"]
    end

    subgraph "Auth Requirements"
        Header["'Cookie' Header"]
        Value["'connect.sid=s%3A...'"]
        Spoof["'User-Agent': 'Mozilla/5.0'"]
    end

    SDK --> Header
    Curl --> Header
    Header --> Value
    SDK --> Spoof
    Curl --> Spoof
```
Sources: [AUTH.md:102-120](), [examples/typescript/client.ts:1-10](), [examples/curl/01-validate-cookie.sh:1-5]()

For implementation examples and a diagnostic table for common status codes (like the `400 {tvOnly}` error), see **[Sending Cookies from Server-Side Code](#2.3)**.

## Security and Rate Limits

*   **Scope:** A single session cookie grants the ability to create/delete drafts, modify publication settings, and access subscriber lists [AUTH.md:85-90]().
*   **Persistence:** Cookies typically remain valid for **months** and persist through Multi-Factor Authentication (MFA) challenges [AUTH.md:30-31]().
*   **Rate Limiting:** While not officially documented, the API supports sustained traffic at **<1 request per second**. Exceeding this threshold results in `429 Too Many Requests` [AUTH.md:79-81]().

Sources: [AUTH.md:30-33](), [AUTH.md:79-81](), [AUTH.md:85-92]()

---

# Page: Session Cookies: connect.sid & substack.sid

# Session Cookies: connect.sid & substack.sid

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AUTH.md](AUTH.md)
- [SKILL.md](SKILL.md)

</details>



This page provides a technical deep dive into the authentication mechanism used by the Substack internal API. Substack does not utilize OAuth or API keys; instead, it relies on session cookies identical to those used by the web application [AUTH.md:3-5]().

## Core Identifiers

Substack utilizes two primary cookie identifiers for session management. While modern accounts primarily use `connect.sid`, legacy accounts or specific legacy server routes may still reference `substack.sid` [AUTH.md:9-12]().

| Cookie Name | Format | Description |
| :--- | :--- | :--- |
| `connect.sid` | Express Signed Cookie | The current standard session identifier. Prefixed with `s%3A` (URL-encoded `s:`) [AUTH.md:11, 20-21](). |
| `substack.sid` | Legacy Session | Found on older accounts; still accepted by some backend services for backward compatibility [AUTH.md:12](). |

### The Express Signed-Cookie Format
The `connect.sid` follows the standard format for signed cookies in the Express.js framework. When viewed in a browser or intercepted in a request, the value is URL-encoded.
*   **Encoded Prefix:** `s%3A` [AUTH.md:20]().
*   **Decoded Prefix:** `s:` [AUTH.md:21]().

**Technical Requirement:** When utilizing these cookies in API requests, the value must be sent **verbatim** as extracted from the browser. Manual decoding of the `s%3A` prefix will cause authentication failure [AUTH.md:21-22]().

## Lifetime and Persistence

Substack session cookies are designed for long-term persistence to support a seamless user experience across browser sessions.

*   **Duration:** Cookies typically remain valid for **months** unless an explicit sign-out action is performed [AUTH.md:30]().
*   **MFA Persistence:** Multi-Factor Authentication (MFA) does not invalidate or shorten the cookie lifetime; the session persists through the MFA challenge [AUTH.md:31]().
*   **Invalidation:** Sessions are invalidated immediately upon signing out [AUTH.md:32]().
*   **Rotation:** Automatic rotation is rare but may occur if Substack's security systems detect suspicious activity [AUTH.md:33]().

### Security Flags
The cookies are marked as `HttpOnly` [AUTH.md:24](). This prevents client-side JavaScript (e.g., `document.cookie`) from accessing the value, mitigating Cross-Site Scripting (XSS) risks. Accessing these values for API automation requires elevated permissions, such as those found in browser DevTools or extensions with the `cookies` permission [AUTH.md:25-26]().

## Canonical Request Header Shape

To successfully authenticate against Substack's global host (`substack.com`) or publication-specific subdomains (`{subdomain}.substack.com`), requests must include a `Cookie` header and a non-generic `User-Agent`.

### Request Header Structure
```http
GET /api/v1/user/profile/self HTTP/1.1
Host: substack.com
Cookie: connect.sid=s%3A<value>; substack.sid=s%3A<value>
User-Agent: Mozilla/5.0
```

**Note on User-Agent:** Substack's Web Application Firewall (WAF) frequently returns `403 Forbidden` responses to default library User-Agents (e.g., Node.js `fetch` or Python `requests` defaults). Using a standard browser string like `Mozilla/5.0` is required to bypass these gates [AUTH.md:107, 118](), [SKILL.md:41]().

### Authentication Data Flow

The following diagram illustrates how the session cookie is utilized to transition from an unauthenticated state to a validated API session.

**Cookie-Based Authentication Flow**
```mermaid
sequenceDiagram
    participant B as Browser/Client
    participant S as Substack Global Host
    participant P as Pub Subdomain Host

    Note over B: User logs in via Web UI
    S-->>B: Set-Cookie: connect.sid=s%3A... (HttpOnly)
    
    Note over B: API Request (Account Discovery)
    B->>S: GET /api/v1/user/profile/self
    Note right of B: Header: Cookie: connect.sid=...
    S-->>B: 200 OK { publicationUsers: [...] }
    
    Note over B: API Request (Pub Action)
    B->>P: POST /api/v1/drafts
    Note right of B: Header: Cookie: connect.sid=...
    P-->>B: 201 Created
```
Sources: [AUTH.md:102-110](), [SKILL.md:45-51](), [SKILL.md:58-68]().

## Security Implications & Scope

The session cookie grants **full account access** equivalent to the logged-in user [AUTH.md:85](). There is no concept of "scoped" tokens or "read-only" session identifiers in the current internal API.

### Access Capabilities
Possession of a valid `connect.sid` allows an agent to:
*   Perform full CRUD operations on drafts and published posts [AUTH.md:87]().
*   Access the complete subscriber list and PII (email addresses) [AUTH.md:88]().
*   Modify publication settings, including legal and financial configurations [AUTH.md:89]().
*   Manage multiple publications if the user is an admin/editor on more than one [AUTH.md:90]().

### Safety Constraints for Implementers
Because the cookie is a high-value secret, the following constraints are recommended:
1.  **Secrets Management:** Never commit cookies to version control or log them in plain text [AUTH.md:94, 97]().
2.  **Rate Limiting:** Maintain a request rate of **<1 req/sec** to avoid `429 Too Many Requests` [AUTH.md:79-80]().
3.  **Draft-and-Confirm:** When automating content, create a draft first and require a separate manual or explicit step to trigger the `/publish` endpoint, as email sends are irreversible [SKILL.md:107-115]().

## Diagnosing Authentication Failures

The API provides specific feedback when authentication or authorization fails.

| Status | Code Entity Interpretation | Resolution |
| :--- | :--- | :--- |
| `200 OK` | `is_authenticated: true` | Session is valid [AUTH.md:126](). |
| `401 Unauthorized` | `SessionExpired` / `MissingCookie` | Cookie is expired, revoked, or missing from the header [AUTH.md:127](). |
| `403 Forbidden` | `InsufficientPermissions` / `WAF_Block` | Cookie is valid but lacks admin rights for the specific pub, OR the User-Agent is blocked [AUTH.md:127, 160](). |
| `400 {tvOnly}` | `MissingQueryParam` | Cookie is valid, but the specific endpoint (e.g., `/subscriptions`) requires `?tvOnly=false` [AUTH.md:129](), [SKILL.md:146-148](). |

### Entity Mapping: Auth Implementation

This diagram maps the natural language concepts of authentication to the specific code entities and response patterns found in the Substack API.

**Authentication Entity Mapping**
```mermaid
graph TD
    subgraph "Request Entities"
        C["connect.sid"] -- "maps to" --> H["Cookie Header"]
        UA["Mozilla/5.0"] -- "maps to" --> UH["User-Agent Header"]
    end

    subgraph "Logic & Validation"
        H --> V["/api/v1/user/profile/self"]
        V --> S200["Status 200: Valid Session"]
        V --> S401["Status 401: Expired/Missing"]
    end

    subgraph "Error Objects"
        S400["Status 400"] -- "contains" --> TV["{ tvOnly: true }"]
        S403["Status 403"] -- "implies" --> RB["WAF Block or Permission Denied"]
    end

    style S200 stroke-dasharray: 5 5
```
Sources: [AUTH.md:102-110](), [AUTH.md:124-130](), [SKILL.md:34-42](), [SKILL.md:155-162]().

---

# Page: Extracting the Cookie

# Extracting the Cookie

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AUTH.md](AUTH.md)
- [examples/curl/01-validate-cookie.sh](examples/curl/01-validate-cookie.sh)

</details>



This page provides technical instructions for retrieving the session identifiers required to authenticate with the Substack API. Because Substack does not offer an official OAuth or API key program, all programmatic access relies on extracting the `connect.sid` (or `substack.sid`) cookie from a valid browser session [AUTH.md:3-5]().

## Overview of Authentication Tokens

Substack uses Express-style signed session cookies. These cookies are marked as `HttpOnly`, preventing access via standard client-side JavaScript (`document.cookie`) [AUTH.md:24-26]().

| Cookie Name | Description | Status |
| :--- | :--- | :--- |
| `connect.sid` | Current Express-signed session cookie. | Primary [AUTH.md:11]() |
| `substack.sid` | Legacy session identifier still accepted by some servers. | Legacy [AUTH.md:12]() |

**Note on Format:** The cookie value is typically URL-encoded, starting with the `s%3A` prefix (representing `s:` in the signed-cookie format). Users should extract and send the value verbatim as it appears in the browser [AUTH.md:20-22]().

**Sources:** [AUTH.md:1-27]()

---

## Extraction Methods

### Method A: Browser Extension (Automated)

The most efficient way to extract the cookie programmatically is via a Chrome Extension using the `chrome.cookies` API. This bypasses `HttpOnly` restrictions.

#### Manifest v3 Requirements
To build or use an extractor, the following permissions must be defined in the extension's `manifest.json` [AUTH.md:54-60]():

```json
{
  "permissions": ["cookies", "clipboardWrite"],
  "host_permissions": ["https://*.substack.com/*"]
}
```

#### Implementation Flow
A reference implementation (e.g., `substack-cookie-grabber`) utilizes the `chrome.cookies.get` method to target the specific session key [AUTH.md:43-52]().

**Cookie Extraction Logic**
```mermaid
graph TD
    A["User clicks Extension Popup"] --> B["chrome.cookies.get()"]
    B --> C{"Match found?"}
    C -- "Yes" --> D["Extract .value property"]
    D --> E["navigator.clipboard.writeText()"]
    C -- "No" --> F["Error: Not Logged In"]
    
    subgraph "Code Entities"
    B
    D
    E
    end
```
**Sources:** [AUTH.md:37-60]()

---

### Method B: DevTools Application Tab (Manual)

This method is preferred for manual testing or one-off script configuration.

1.  Navigate to `https://substack.com` and ensure you are signed in [AUTH.md:64]().
2.  Open **Developer Tools** (F12) and select the **Application** tab [AUTH.md:64]().
3.  In the sidebar, expand **Cookies** and select `https://substack.com` [AUTH.md:65]().
4.  Locate `connect.sid` in the list and copy the string in the **Value** column [AUTH.md:66-67]().

**Sources:** [AUTH.md:62-68]()

---

### Method C: Network Request Inspection

If the Application tab is unavailable, the cookie can be intercepted from the headers of any outgoing XHR or Fetch request.

1.  Open **Developer Tools** -> **Network** tab [AUTH.md:73]().
2.  Filter for `XHR` or `Fetch` and select any request made to `substack.com` [AUTH.md:73]().
3.  Under **Request Headers**, locate the `Cookie` header [AUTH.md:74]().
4.  Copy the segment following `connect.sid=` [AUTH.md:75]().

**Sources:** [AUTH.md:69-76]()

---

## Technical Validation

Once extracted, the cookie should be validated by calling the global identity endpoint. This confirms the cookie is active and identifies which publications the user has permission to manage.

**Validation Data Flow**
```mermaid
sequenceDiagram
    participant U as User/Script
    participant S as Substack API
    Note over U: Set COOKIE env var
    U->>S: GET /api/v1/user/profile/self
    Note right of U: Header: Cookie: connect.sid=...
    Note right of U: Header: User-Agent: Mozilla/5.0
    S-->>U: 200 OK (JSON Profile)
    Note over U: Parse .publicationUsers[]
```

The script `examples/curl/01-validate-cookie.sh` demonstrates this process by extracting the user's `handle`, `name`, and associated `publications` (including `subdomain` and `role`) [examples/curl/01-validate-cookie.sh:8-19]().

**Sources:** [examples/curl/01-validate-cookie.sh:1-20](), [AUTH.md:100-110]()

---

## Security & Persistence

*   **Lifetime:** Cookies remain valid for **months** and persist across MFA challenges [AUTH.md:30-31]().
*   **Scope:** The cookie grants **full account access**, including the ability to delete drafts, read subscriber lists, and change publication settings [AUTH.md:85-90]().
*   **Rotation:** Signing out of the web interface immediately invalidates the cookie [AUTH.md:32]().
*   **Storage:** Never commit cookies to version control; use a secrets manager for automated systems [AUTH.md:94-98]().

**Sources:** [AUTH.md:28-34](), [AUTH.md:83-99]()

---

# Page: Sending Cookies from Server-Side Code

# Sending Cookies from Server-Side Code

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AUTH.md](AUTH.md)
- [SKILL.md](SKILL.md)

</details>



This section details the implementation requirements for authenticating server-side requests to the Substack internal API. Because Substack does not provide a public OAuth or API key program, all programmatic access relies on injecting session cookies into the request headers of your chosen HTTP client [AUTH.md:3-5]().

## Implementation Overview

To successfully authenticate a server-side call, the request must include the session identifiers and a spoofed `User-Agent`. Substack's Web Application Firewall (WAF) actively blocks default library identifiers (such as those from Node.js `fetch` or Python `requests`) with `403 Forbidden` responses [AUTH.md:107-108]().

### Data Flow: Server-Side Authentication

The following diagram illustrates how the session cookie is moved from the persistent storage (Secrets Manager) into the outgoing request context.

**Authentication Request Flow**
```mermaid
graph TD
    subgraph "Your Server Environment"
        A["Secrets Manager"] -- "Retrieve Cookie" --> B["HTTP Client (Fetch/Requests)"]
        C["User-Agent: Mozilla/5.0"] -- "Inject Header" --> B
        D["connect.sid=s%3A..."] -- "Inject Cookie Header" --> B
    end

    subgraph "Substack Infrastructure"
        B -- "HTTPS Request" --> E["Substack WAF"]
        E -- "Validate User-Agent" --> F["Session Middleware"]
        F -- "Verify connect.sid" --> G["API Endpoint"]
    end

    G -- "JSON Response" --> B
```
**Sources:** [AUTH.md:100-120](), [SKILL.md:34-42]()

---

## Language Examples

### Node.js (Fetch API)
When using Node.js, ensure you manually set the `Cookie` header. Do not rely on automatic cookie jars unless using a specialized library like `tough-cookie`.

```typescript
// Example: Validating a cookie and fetching user profile
const cookie = process.env.SUBSTACK_COOKIE; // connect.sid value

const res = await fetch('https://substack.com/api/v1/user/profile/self', {
  headers: {
    'Cookie': `connect.sid=${cookie}; substack.sid=${cookie}`,
    'User-Agent': 'Mozilla/5.0',  // Required to avoid 403s
  }
});
```
**Sources:** [AUTH.md:102-110]()

### Python (Requests)
The `requests` library allows passing cookies as a dictionary or via the `headers` argument.

```python
import requests

cookie_val = "s%3A..." # Verbatim value from browser

r = requests.get(
  'https://substack.com/api/v1/user/profile/self',
  cookies={'connect.sid': cookie_val, 'substack.sid': cookie_val},
  headers={'User-Agent': 'Mozilla/5.0'},
)
```
**Sources:** [AUTH.md:112-120]()

---

## Technical Requirements & Constraints

### 1. User-Agent Requirement
Substack requires a browser-like `User-Agent` string. Using `Mozilla/5.0` is the minimum viable string to bypass the WAF [AUTH.md:107-108](), [SKILL.md:41]().

### 2. Rate Limiting
There is no official rate limit documentation, but empirical testing suggests a threshold of **<1 request per second** for sustained operations [AUTH.md:79-80](). 
- **Bursts:** Briefly higher rates are permitted.
- **Backoff:** On receiving a `429 Too Many Requests`, implement a minimum 5-second backoff before retrying [SKILL.md:162]().

### 3. Cookie Persistence
- **Format:** Cookies use the Express-style signed format (prefixed with `s%3A`). They must be sent **verbatim** as found in the browser; do not URL-decode them [AUTH.md:20-22]().
- **Lifetime:** Cookies remain valid for months and persist through MFA challenges [AUTH.md:30-31]().

---

## Diagnostic Table: Authentication Failures

When implementing server-side logic, use the following table to map HTTP status codes to specific authentication or state issues.

| Status Code | Substack Meaning | Action / Likely Cause |
| :--- | :--- | :--- |
| `200 OK` | **Success** | Cookie is valid and authorized [AUTH.md:126](). |
| `401 Unauthorized` | **Expired/Invalid** | Cookie has been revoked or expired; re-extract from browser [AUTH.md:127](). |
| `403 Forbidden` | **Context Mismatch** | Cookie is valid, but the user lacks permission for this specific publication or endpoint [SKILL.md:160](). |
| `404 Not Found` | **Host Error** | Usually occurs when calling a publication-specific endpoint on the global `substack.com` host [SKILL.md:150-151](). |
| `400 {tvOnly}` | **Missing Param** | Cookie is valid, but the endpoint (e.g., `/subscriptions`) requires `?tvOnly=false` [AUTH.md:129](), [SKILL.md:146-148](). |
| `429 Too Many Requests`| **Rate Limited** | Exceeded <1 req/sec; implement 5s backoff [SKILL.md:162](). |

**Sources:** [AUTH.md:124-130](), [SKILL.md:155-162]()

---

## Code Entity Mapping

This diagram maps the logical authentication requirements to the specific code structures used in the provided examples and the AI Agent skill.

**Entity Association Diagram**
```mermaid
classDiagram
    class SubstackRequest {
        +String "Cookie: connect.sid=..."
        +String "User-Agent: Mozilla/5.0"
        +validate()
    }

    class AuthDiagnostics {
        +handle401_Expired()
        +handle403_Permission()
        +handle400_tvOnlyTrap()
    }

    class ServerSideImplementation {
        +Node_fetch_pattern
        +Python_requests_pattern
    }

    SubstackRequest <|-- ServerSideImplementation : "implements"
    ServerSideImplementation ..> AuthDiagnostics : "triggers"
    
    note for SubstackRequest "Defined in AUTH.md:100-120 and SKILL.md:34-42"
    note for AuthDiagnostics "Logic mapped in AUTH.md:124-130"
```
**Sources:** [AUTH.md:100-130](), [SKILL.md:34-42](), [SKILL.md:155-162]()

---

# Page: API Architecture

# API Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ENDPOINTS.md](ENDPOINTS.md)
- [openapi.yaml](openapi.yaml)

</details>



The Substack API is a reverse-engineered internal JSON API characterized by a distributed host model and a document-driven content system. It is primarily divided between global account management and specific publication-level operations.

### System Architecture Overview

Substack operates using a "Two-Host" model where identity and discovery live on the root domain, while content creation and management are isolated to publication subdomains. All rich-text content—including drafts, posts, and notes—is structured using the ProseMirror document model.

#### High-Level System Map
The following diagram bridges the natural language domains to the specific host entities and primary data models used in the codebase.

**Substack API Entity Mapping**
```mermaid
graph TD
    subgraph "Global Space (substack.com)"
        A["Account/Identity"] -- "GET /user/profile/self" --> B["UserProfileSelf"]
        C["Discovery/Feed"] -- "GET /reader/posts" --> D["ReaderFeed"]
    end

    subgraph "Publication Space ({subdomain}.substack.com)"
        E["Content Management"] -- "POST /drafts" --> F["SubstackDraft"]
        G["Analytics"] -- "GET /post_management/detail/{id}" --> H["PostStats"]
    end

    subgraph "Data Models (Code Entities)"
        F --> I["ProseMirror JSON (draft_body)"]
        B --> J["PublicationUser (role/id)"]
    end

    B -. "provides publicationUserId" .-> F
```
Sources: [ENDPOINTS.md:9-11](), [openapi.yaml:15-21](), [openapi.yaml:150-168]()

---

### [Two-Host Architecture](#3.1)
The API is split across two distinct host families. The **Account Host** (`substack.com`) handles global state like your user profile, blocked users, and the consolidated reader feed. The **Publication Host** (`{subdomain}.substack.com`) handles everything specific to a newsletter, including drafts, subscriber lists, and stats.

For details, see [Two-Host Architecture](#3.1).

Sources: [openapi.yaml:43-52](), [ENDPOINTS.md:9-11]()

---

### [Account & User Endpoints](#3.2)
Identity management is centered around `GET /api/v1/user/profile/self`. This endpoint is the "discovery" hub, returning the `publicationUserId` required for bylines and a list of all publications where the user has an administrative role.

For details, see [Account & User Endpoints](#3.2).

Sources: [ENDPOINTS.md:19-49](), [openapi.yaml:150-168]()

---

### [Publication Management Endpoints](#3.3)
Publication-scoped endpoints manage the settings and configuration of a specific newsletter. This includes metadata like `hero_text`, publication-level toggles, and managing sections or tags. These endpoints typically require an `admin` or `owner` role.

For details, see [Publication Management Endpoints](#3.3).

Sources: [openapi.yaml:195-215](), [ENDPOINTS.md:255-270]()

---

### [Content Lifecycle: Drafts & Posts](#3.4)
The content pipeline follows a strict state machine: `Draft (POST)` -> `Prepublish (GET)` -> `Publish (PUT)`. A critical requirement for draft creation is the `draft_bylines` array, which must contain the `publicationUserId`. Content is stored in `draft_body` as a stringified ProseMirror JSON object.

**Draft-to-Post State Machine**
```mermaid
stateDiagram-v2
    [*] --> Draft_Created : "POST /api/v1/drafts"
    Draft_Created --> Draft_Updated : "PUT /api/v1/drafts/{id}"
    Draft_Updated --> Preflight_Check : "GET /api/v1/drafts/{id}/prepublish"
    Preflight_Check --> Published_Live : "PUT /api/v1/drafts/{id}/publish (send: true)"
    Preflight_Check --> Scheduled : "POST /api/v1/drafts/{id}/scheduled_release"
    Scheduled --> Published_Live : "Trigger At Time"
```
Sources: [ENDPOINTS.md:164-213](), [ENDPOINTS.md:214-225]()

For details, see [Content Lifecycle: Drafts & Posts](#3.4).

---

### [Community & Engagement Endpoints](#3.5)
Engagement is handled via Notes, Chat, and Comments. Unlike Posts, which are long-form, these entities often use client-generated UUIDs for optimistic UI updates. Reactions are stored as literal emoji characters (e.g., "❤️") rather than ID-based enums.

For details, see [Community & Engagement Endpoints](#3.5).

Sources: [ENDPOINTS.md:408-430](), [ENDPOINTS.md:542-560]()

---

### [Analytics & Subscriber Stats](#3.6)
Substack provides a rich analytics surface. The `PostStats` schema includes 31 distinct fields covering everything from `open_rate` to `free_signups`. Publication-level health is monitored via the `summary-v2` endpoint, which provides ARR (Annual Recurring Revenue) and subscriber growth snapshots.

For details, see [Analytics & Subscriber Stats](#3.6).

Sources: [ENDPOINTS.md:330-350](), [ENDPOINTS.md:370-385]()

---

# Page: Two-Host Architecture

# Two-Host Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ENDPOINTS.md](ENDPOINTS.md)
- [SKILL.md](SKILL.md)
- [openapi.yaml](openapi.yaml)

</details>



This page explains the split between the global account host (`substack.com`) and per-publication subdomain hosts (`{subdomain}.substack.com`). It details which operations belong to each host, the security mechanisms guarding them, and the implementation details for navigating this "Two-Host" environment.

## Overview

Substack's internal API is distributed across two distinct host families. While authentication is shared via session cookies, the routing of requests is strictly enforced based on the scope of the data being accessed.

1.  **Account Host (`substack.com`):** Used for global, cross-publication, and identity-related data.
2.  **Publication Host (`{subdomain}.substack.com`):** Used for data specific to a single publication, including drafts, subscriber lists, and analytics.

### System Mapping: Code to Host

The following diagram bridges the natural language concepts of "Account" vs "Publication" to the specific code entities and API paths used in the repository.

**Diagram: Host-to-Entity Mapping**
```mermaid
graph TD
    subgraph "Account Host (substack.com)"
        A["UserProfileSelf"] --> PathA["GET /api/v1/user/profile/self"]
        B["Settings"] --> PathB["GET /api/v1/settings"]
        C["ReaderFeed"] --> PathC["GET /api/v1/reader/posts"]
    end

    subgraph "Publication Host ({subdomain}.substack.com)"
        D["SubstackDraft"] --> PathD["POST /api/v1/drafts"]
        E["PostStats"] --> PathE["GET /api/v1/post_management/detail/{id}"]
        F["Subscribers"] --> PathF["POST /api/v1/subscriber-stats"]
    end

    Auth["cookieAuth (connect.sid)"] -.-> A
    Auth -.-> D

    style A stroke-width:2px
    style D stroke-width:2px
```
Sources: [openapi.yaml:13-25](), [openapi.yaml:43-52](), [ENDPOINTS.md:9-11]()

---

## The Global Account Host

The `substack.com` host serves as the entry point for session validation and discovery. Requests to this host are generally for data that the user "carries with them" regardless of which publication they are currently viewing.

### Key Operations
| Entity | Endpoint | Purpose |
| :--- | :--- | :--- |
| `UserProfileSelf` | `GET /api/v1/user/profile/self` | Identity validation and `publicationUserId` discovery. |
| `Subscriptions` | `GET /api/v1/subscriptions` | Lists all publications the user follows. |
| `Auth` | `POST /api/v1/login` | Legacy authentication path. |
| `Realtime` | `GET /api/v1/realtime/token` | Fetches JWT for Zync websocket services. |

**Important:** The `publicationUserId` found in the `UserProfileSelf` response is a critical identifier required as a `draft_byline` when creating content on a publication host.

Sources: [ENDPOINTS.md:19-49](), [ENDPOINTS.md:106-110](), [openapi.yaml:150-168]()

---

## The Publication Subdomain Host

The `{subdomain}.substack.com` host is where the majority of "writer" actions occur. These endpoints are gated by roles (Admin, Editor, Owner) associated with that specific subdomain.

### Key Operations
| Entity | Endpoint | Purpose |
| :--- | :--- | :--- |
| `SubstackDraft` | `POST /api/v1/drafts` | Creating new content (requires `draft_bylines`). |
| `Publication` | `GET /api/v1/publication` | Returns settings/metadata for the specific pub. |
| `Stats` | `GET /api/v1/publish-dashboard/summary` | ARR and subscriber growth snapshots. |

### The "Two-Host Trick"
Some endpoints are technically available on both hosts but behave differently. For example, `GET /api/v1/publication` returns a `403 Forbidden` if called on the global `substack.com` host, but returns a `200 OK` with full metadata when called on the specific `{subdomain}.substack.com` host.

**Diagram: Request Flow for Draft Creation**
```mermaid
sequenceDiagram
    participant Client as "TypeScript Client (client.ts)"
    participant Global as "substack.com"
    participant Pub as "{subdomain}.substack.com"

    Note over Client, Global: Step 1: Discovery
    Client->>Global: GET /api/v1/user/profile/self
    Global-->>Client: returns publicationUsers[] (id, subdomain)

    Note over Client, Pub: Step 2: Content Creation
    Client->>Pub: POST /api/v1/drafts
    Note right of Client: Body includes publicationUserId from Step 1
    Pub-->>Client: 201 Created (draft_id)
```
Sources: [openapi.yaml:23-25](), [ENDPOINTS.md:151-182](), [SKILL.md:45-68]()

---

## Security and Gating

### 403 Referer/Origin Gate
Substack's WAF (Web Application Firewall) and internal routing logic often enforce strict `Referer` or `Origin` checks for browser-fingerprinted endpoints. 

1.  **User-Agent Requirement:** Standard library User-Agents (like `node-fetch` or `python-requests`) are frequently blocked with a `403 Forbidden`. Requests must use a browser-like string such as `Mozilla/5.0`.
2.  **Host Mismatch:** Attempting to access publication-specific data (like `/api/v1/drafts`) on the global host results in a `404 Not Found`, even if the cookie is valid.

### The `tvOnly` Trap
The `GET /api/v1/subscriptions` endpoint requires a specific query parameter `tvOnly=false`. If omitted, the server returns a `400 Bad Request`. This is a unique architectural quirk where the server enforces specific client-side UI flags at the API level.

Sources: [SKILL.md:34-41](), [SKILL.md:146-149](), [ENDPOINTS.md:54-58]()

---

## Implementation in Code

The `Substack` class in the TypeScript example demonstrates how to handle this architecture by dynamically switching the base URL based on the operation.

### Host Selection Logic
The client maintains a `subdomain` property. When a request is made, the `req<T>` method (or the calling wrapper) constructs the URL:
- If the operation is `me()`, it targets `https://substack.com`.
- If the operation is `listDrafts()`, it targets `https://${this.subdomain}.substack.com`.

```typescript
// Conceptual implementation based on examples/typescript/client.ts
async me(): Promise<SubstackProfile> {
  return this.req<SubstackProfile>('GET', 'https://substack.com/api/v1/user/profile/self');
}

async createDraft(params: CreateDraftParams): Promise<SubstackDraft> {
  return this.req<SubstackDraft>(
    'POST', 
    `https://${this.subdomain}.substack.com/api/v1/drafts`, 
    params
  );
}
```

Sources: [examples/typescript/client.ts:40-70](), [openapi.yaml:43-52]()

---

# Page: Account & User Endpoints

# Account & User Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ENDPOINTS.md](ENDPOINTS.md)
- [openapi.yaml](openapi.yaml)

</details>



This page documents the global account-level endpoints hosted on `substack.com`. These endpoints manage user identity, global settings, authentication, and cross-publication discovery. While publication-specific actions (like writing drafts) occur on subdomains, the endpoints listed here serve as the primary gateway for session validation and finding the IDs required to interact with those subdomains.

## Identity & Discovery Flow

The most critical operation in the Account surface is identifying the authenticated user and discovering which publications they have permission to manage. This is primarily handled by the `GET /user/profile/self` endpoint.

### Identity Resolution Sequence
The following diagram illustrates how a client uses global endpoints to resolve the `publicationUserId` and `subdomain` necessary for subsequent publication-scoped requests.

**Identity Discovery Logic**
```mermaid
sequenceDiagram
    participant Client
    participant GlobalHost as "substack.com"
    participant PubHost as "{subdomain}.substack.com"

    Note over Client: Initial state: Has connect.sid cookie
    Client->>GlobalHost: GET /api/v1/user/profile/self
    GlobalHost-->>Client: returns UserProfileSelf (id, publicationUsers[])
    
    Note over Client: Logic: Iterate publicationUsers[]<br/>to find target publication
    
    Client->>PubHost: GET /api/v1/drafts (using publicationUserId from profile)
```
Sources: [ENDPOINTS.md:19-49](), [openapi.yaml:150-182]()

## Core User Endpoints

### User Profile and Publication Roles
`GET /api/v1/user/profile/self` is the canonical endpoint for session validation [ENDPOINTS.md:19-21](). It returns a `UserProfileSelf` object containing:
*   **User ID**: The global numeric identifier for the account [openapi.yaml:153-155]().
*   **PublicationUsers**: An array of roles the user holds across different newsletters. Each entry contains a `publicationUserId`, which is mandatory for creating drafts on that specific publication [ENDPOINTS.md:46-49](), [openapi.yaml:172-174]().

### Account Settings & Blocks
*   **Settings**: `GET /api/v1/settings` retrieves account-level notification preferences and defaults [ENDPOINTS.md:50-52]().
*   **Blocks**: `GET /api/v1/blocks/ids` returns a flat array of user IDs that the current user has blocked [ENDPOINTS.md:85-88]().
*   **Generic User Settings**: `PUT /api/v1/user-setting` allows setting arbitrary key-value pairs for the user profile, such as the `newest_seen_chat_item_published_at` marker used to clear notification badges [ENDPOINTS.md:126-144]().

### Activity & Realtime
*   **Unread Activity**: `GET /api/v1/activity/unread` returns the count of unread notifications. It includes a `max` boolean; if true, the UI should display "99+" [ENDPOINTS.md:89-94]().
*   **Realtime Tokens**: `GET /api/v1/realtime/token` returns a JWT with an audience of `zync`. This token is used to authenticate WebSocket connections for live features like Notes and Chat [ENDPOINTS.md:95-101]().

Sources: [ENDPOINTS.md:50-101](), [ENDPOINTS.md:126-144](), [openapi.yaml:150-182]()

## Authentication Endpoints

Substack supports both legacy password-based login and modern passwordless (magic link) flows. Both operate on the `substack.com` host.

| Endpoint | Method | Body | Description |
| :--- | :--- | :--- | :--- |
| `/api/v1/login` | POST | `{email, password}` | Legacy authentication. Returns 400 if fields are missing [ENDPOINTS.md:106-110](). |
| `/api/v1/email-login` | POST | `{email}` | Initiates magic-link flow. Sends an email to the user [ENDPOINTS.md:111-116](). |

**Note**: The actual verification of a magic link happens via a server-side route (`/sign-in?token=...`) rather than an API endpoint, which sets the `connect.sid` cookie [ENDPOINTS.md:117-121]().

Sources: [ENDPOINTS.md:104-121]()

## Reader & Discovery Endpoints

These endpoints provide access to the Substack ecosystem beyond the user's own publications.

*   **Subscriptions**: `GET /api/v1/subscriptions?tvOnly=false`. This endpoint requires the `tvOnly` query parameter; failing to provide it results in a 400 error [ENDPOINTS.md:54-58](). It returns publications the user follows, not ones they own [ENDPOINTS.md:56-57]().
*   **Global Feed**: `GET /api/v1/reader/posts` retrieves the paginated inbox/feed of posts from publications the user is subscribed to [ENDPOINTS.md:69-73]().
*   **Categories**: `GET /api/v1/categories` returns the global list of publication categories (e.g., Tech, Culture). This is one of the few endpoints that does not require authentication [ENDPOINTS.md:74-78]().

Sources: [ENDPOINTS.md:54-78]()

## Data Mapping: API to Code Entities

The following diagram maps the JSON response fields from the Account endpoints to the schema definitions used in the OpenAPI specification and TypeScript client.

**Entity Mapping Diagram**
```mermaid
classDiagram
    class UserProfileResponse {
        +Int id
        +String handle
        +List publicationUsers
    }

    class PublicationUserEntity {
        +Int id : "publicationUserId"
        +Object publication
        +String role : "admin|editor|owner"
    }

    class PublicationSummaryEntity {
        +Int id
        +String subdomain
        +String name
    }

    UserProfileResponse "1" --* "many" PublicationUserEntity : contains
    PublicationUserEntity "1" --* "1" PublicationSummaryEntity : references
    
    note for PublicationUserEntity "Found in openapi.yaml as PublicationUser"
    note for UserProfileResponse "Found in openapi.yaml as UserProfileSelf"
```

Sources: [openapi.yaml:150-194](), [ENDPOINTS.md:23-44]()

---

# Page: Publication Management Endpoints

# Publication Management Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ENDPOINTS.md](ENDPOINTS.md)
- [openapi.yaml](openapi.yaml)

</details>



Publication management endpoints allow for the programmatic control of a Substack publication's identity, settings, structure, and audience. Unlike account-wide endpoints, these are strictly publication-scoped and must be directed to the specific publication's host (e.g., `https://{subdomain}.substack.com`) [ENDPOINTS.md:9-11](). These endpoints require an authenticated session cookie with `admin` or `owner` privileges [ENDPOINTS.md:153-154]().

## Publication Configuration & Identity

The core of publication management involves the `GET` and `PUT` operations on the `/publication` resource. These operations handle high-level metadata such as the publication's name, hero text, and language settings.

### GET /api/v1/publication
This endpoint returns the full configuration of the publication. Note that this endpoint is gated by the "Two-Host" architecture: it frequently returns a `403 Forbidden` if called on the global `substack.com` host, but returns `200 OK` when called on the `{subdomain}` host [openapi.yaml:23-25]().

### PUT /api/v1/publication
Used to update primary publication metadata. The request body accepts a `PublicationUpdate` schema [openapi.yaml:225-226]().

| Field | Type | Description |
| :--- | :--- | :--- |
| `name` | string | The display name of the publication. |
| `hero_text` | string | The short description shown on the homepage. |
| `language` | string | ISO 639-1 code (e.g., `en`, `es`) [openapi.yaml:213-215](). |
| `welcome_email_content` | string | A **stringified** JSON ProseMirror document [openapi.yaml:216-221](). |

### PUT /api/v1/publication_settings
This endpoint is used for granular boolean toggles and feature flags. Unlike the general publication update, this is often used for "settings page" checkboxes.

**Example Verified Settings:**
* `community_comments_enabled`: Controls if readers can comment [ENDPOINTS.md:323-324]().
* `hide_subscriber_count`: Toggles visibility of the total sub count [ENDPOINTS.md:323-324]().

**Sources:** [ENDPOINTS.md:9-11](), [ENDPOINTS.md:323-324](), [openapi.yaml:23-25](), [openapi.yaml:213-226]().

---

## Subscriber and Audience Management

Management of the subscriber base includes manual additions, removals, and status checks for Stripe integrations and pledge tiers.

### Subscriber CRUD Operations
*   **Add Subscriber:** `POST /api/v1/subscribers` requires an `email` and an optional `send_welcome_email` boolean [ENDPOINTS.md:280-281]().
*   **Remove Subscriber:** `DELETE /api/v1/subscribers/{id}` or `POST /api/v1/unsubscribe` [ENDPOINTS.md:283-284]().
*   **Subscriber Stats:** `POST /api/v1/subscriber-stats` provides filtered CRM-style views of the audience [ENDPOINTS.md:345-346]().

### Financial & Pledge Tiers
Substack handles monetization through Stripe. The following endpoints manage the transition from free to paid:
*   **Stripe Status:** `GET /api/v1/stripe/status` returns the connection state of the publication's Stripe account [ENDPOINTS.md:326-327]().
*   **Pledge Tiers:** `GET /api/v1/pledge-tiers` retrieves the available support levels configured for the publication [ENDPOINTS.md:330-331]().

### Publication Data Flow: Audience Management
This diagram illustrates the relationship between the publication host and the subscriber entities.

"Audience Management Data Flow"
```mermaid
graph TD
    subgraph "Publication Host Space"
        PubHost["{subdomain}.substack.com"]
    end

    subgraph "Code Entity Space"
        POST_Sub["POST /api/v1/subscribers"]
        GET_Stats["POST /api/v1/subscriber-stats"]
        Stripe["GET /api/v1/stripe/status"]
    end

    subgraph "External/Logic Space"
        CRM["Subscriber CRM Logic"]
        Payment["Stripe Connect State"]
    end

    PubHost --> POST_Sub
    PubHost --> GET_Stats
    PubHost --> Stripe
    
    POST_Sub --> CRM
    GET_Stats --> CRM
    Stripe --> Payment
```

**Sources:** [ENDPOINTS.md:280-284](), [ENDPOINTS.md:326-331](), [ENDPOINTS.md:345-346]().

---

## Sections, Tags, and Recommendations

Publications can be organized using sections and tags, and grow via the "Recommendations" engine.

### Sections and Tags
Sections allow a publication to have multiple distinct newsletters under one subdomain.
*   **Sections:** `GET /api/v1/sections` returns the list of sub-publications [ENDPOINTS.md:300-301]().
*   **Tags:** `GET /api/v1/tags` retrieves discovery tags used for categorization [ENDPOINTS.md:303-304]().

### Recommendations
Substack's growth is driven by publications recommending each other.
*   **List Recommendations:** `GET /api/v1/recommendations` [ENDPOINTS.md:307-308]().
*   **Add Recommendation:** `POST /api/v1/recommendations` with a `recommendee_publication_id` [ENDPOINTS.md:310-311]().
*   **Suggested:** `GET /api/v1/recommendations/suggested` returns AI-driven suggestions of pubs to recommend [ENDPOINTS.md:315-316]().

**Sources:** [ENDPOINTS.md:300-316]().

---

## Collaboration: Co-Author Invites

Managing a publication often involves multiple contributors. The API supports inviting other users to collaborate.

### POST /api/v1/publication_invites
Used to invite a user by email to join the publication staff.
*   **Body:** `{ email, role }` where role is typically `editor` or `admin` [ENDPOINTS.md:334-335]().
*   **List Invites:** `GET /api/v1/publication_invites` shows pending invitations [ENDPOINTS.md:337-338]().

---

## Mapping Publication Entities to Code

The following diagram maps the logical publication management actions to the specific API routes and schema definitions found in the codebase.

"Publication Entity Mapping"
```mermaid
graph LR
    subgraph "Natural Language Action"
        UpdateMeta["Update Bio/Language"]
        ToggleSettings["Toggle Comments"]
        InviteStaff["Invite Co-Author"]
        ManageRecs["Recommend a Publication"]
    end

    subgraph "Code Entity (Route/Schema)"
        PUT_Pub["PUT /api/v1/publication"]
        PUT_Settings["PUT /api/v1/publication_settings"]
        POST_Invite["POST /api/v1/publication_invites"]
        POST_Rec["POST /api/v1/recommendations"]
        PubSchema["Schema: PublicationUpdate"]
    end

    UpdateMeta --> PUT_Pub
    PUT_Pub -.-> PubSchema
    ToggleSettings --> PUT_Settings
    InviteStaff --> POST_Invite
    ManageRecs --> POST_Rec
```

**Sources:** [ENDPOINTS.md:307-338](), [openapi.yaml:225-230]().

---

# Page: Content Lifecycle: Drafts & Posts

# Content Lifecycle: Drafts & Posts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ENDPOINTS.md](ENDPOINTS.md)
- [SKILL.md](SKILL.md)
- [openapi.yaml](openapi.yaml)

</details>



This page documents the full lifecycle of content within a Substack publication, from initial draft creation to final publication or scheduled release. It covers the specific requirements for byline attribution, the pre-flight check system, and the irreversible transition from a draft to a live post.

## Overview of the Pipeline

The content lifecycle is managed exclusively on the **Publication Host** (`{subdomain}.substack.com`) [ENDPOINTS.md:11-11](). While user identity is global, the authority to create and modify content is scoped to specific publications where the user holds an `admin` or `editor` role [ENDPOINTS.md:153-154]().

### Content States and Transitions

| State | Transition Action | Endpoint | Result |
| :--- | :--- | :--- | :--- |
| **New** | Create | `POST /api/v1/drafts` | Draft object with ID |
| **Draft** | Update | `PUT /api/v1/drafts/{id}` | Modified content/metadata |
| **Draft** | Pre-flight | `GET /api/v1/drafts/{id}/prepublish` | Errors/Suggestions |
| **Draft** | Publish | `PUT /api/v1/drafts/{id}/publish` | Live post (Email sent) |
| **Draft** | Schedule | `POST /api/v1/drafts/{id}/scheduled_release` | Post queued for future |
| **Any** | Delete | `DELETE /api/v1/drafts/{id}` | Content removed |

**Sources:** [ENDPOINTS.md:151-220](), [SKILL.md:43-104]()

---

## Technical Data Flow: Draft to Post

The following diagram illustrates the relationship between the global account identity and the publication-specific content management actions.

### Entity Relationship & Lifecycle Flow
```mermaid
graph TD
    subgraph "Global Host (substack.com)"
        A["GET /user/profile/self"] -->|"Provides"| B["publicationUserId"]
        A -->|"Provides"| C["subdomain"]
    end

    subgraph "Publication Host ({subdomain}.substack.com)"
        D["POST /api/v1/drafts"] -->|"Requires"| B
        D -->|"Creates"| E["Draft Object (id)"]
        
        E --> F["PUT /api/v1/drafts/{id}"]
        F -->|"Updates"| E
        
        E --> G["GET /api/v1/drafts/{id}/prepublish"]
        G -->|"Validates"| H{"Ready?"}
        
        H -->|"Yes"| I["PUT /api/v1/drafts/{id}/publish"]
        H -->|"Yes"| J["POST /api/v1/drafts/{id}/scheduled_release"]
        
        I -->|"Irreversible"| K["Live Post (Email Sent)"]
        J -->|"Queued"| L["Scheduled Post"]
    end
```
**Sources:** [ENDPOINTS.md:19-49](), [ENDPOINTS.md:164-220](), [SKILL.md:24-30]()

---

## Core Operations

### 1. Creating a Draft
Creating a draft requires a specific `draft_bylines` array. This is a common point of failure for integrations; the API will reject requests missing the `publicationUserId` even if the session cookie is valid [ENDPOINTS.md:178-180]().

*   **Endpoint:** `POST /api/v1/drafts`
*   **Key Fields:**
    *   `draft_body`: Stringified HTML or ProseMirror JSON [ENDPOINTS.md:171]().
    *   `draft_bylines`: An array containing objects with `id` (User ID) and `publicationUserId` [ENDPOINTS.md:173-175]().

### 2. The Pre-flight Check
Before publishing, the web client calls the `prepublish` endpoint. Unlike most "check" actions, this is a `GET` request [ENDPOINTS.md:212-212]().

*   **Endpoint:** `GET /api/v1/drafts/{id}/prepublish`
*   **Purpose:** Validates that the post has a title, sufficient content, and (if scheduled) a valid future date [ENDPOINTS.md:207-209]().

### 3. Publishing and Scheduling
Publishing is a destructive action if the `send` flag is set to `true`, as it triggers an immediate, irreversible email blast to the publication's subscribers [ENDPOINTS.md:202-203]().

*   **Immediate Publish:** `PUT /api/v1/drafts/{id}/publish` with `{"send": true}`.
*   **Scheduled Release:** `POST /api/v1/drafts/{id}/scheduled_release` using the `trigger_at` ISO timestamp [ENDPOINTS.md:214-220]().

**Sources:** [ENDPOINTS.md:164-220](), [SKILL.md:85-96]()

---

## Code Entity Mapping

The following diagram bridges the natural language concepts of the content lifecycle to the specific code identifiers found in the API reference and example clients.

### Logic to Code Entity Map
```mermaid
graph LR
    subgraph "Logic Space"
        Direction["Draft Pipeline"]
        Identity["User Identity"]
        Safety["Safety Check"]
    end

    subgraph "Code Entity Space"
        Direction --- D_POST["POST /api/v1/drafts"]
        Direction --- D_PUT["PUT /api/v1/drafts/{id}"]
        
        Identity --- I_ID["publicationUserId"]
        Identity --- I_PROF["UserProfileSelf schema"]
        
        Safety --- S_PRE["GET /api/v1/drafts/{id}/prepublish"]
        Safety --- S_SEND["send: boolean"]
    end

    D_POST -->|"Returns"| DraftObj["SubstackDraft Schema"]
    I_PROF -->|"Contains"| I_ID
    S_PRE -->|"Returns"| Suggest["suggestions: array"]
```
**Sources:** [openapi.yaml:150-182](), [openapi.yaml:655-710](), [ENDPOINTS.md:19-49](), [ENDPOINTS.md:205-212]()

---

## Post Management & Analytics

Once a draft is published, it transitions from the `drafts` endpoints to the `post_management` surface. 

### Post Statistics
Detailed performance data for a published post is retrieved via `GET /api/v1/post_management/detail/{post_id}`. This returns a `PostStats` object containing 31 distinct fields, including [ENDPOINTS.md:231-235]():
*   `views`: Total view count.
*   `open_rate`: Email engagement metric.
*   `free_signups`: Conversion data.
*   `n_comments` / `n_likes`: Engagement metrics.

### Dashboard Summary
The publication-wide status is managed via `GET /api/v1/publish-dashboard/summary-v2`, which provides a windowed snapshot of growth and revenue (ARR) [openapi.yaml:1130-1150]().

**Sources:** [ENDPOINTS.md:231-235](), [openapi.yaml:81-82](), [openapi.yaml:1130-1150]()

---

# Page: Community & Engagement Endpoints

# Community & Engagement Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ENDPOINTS.md](ENDPOINTS.md)
- [openapi.yaml](openapi.yaml)

</details>



The Community & Engagement surface area covers the interactive layer of Substack, including Notes, Chat, comments, and the reader's personalized content feeds. These endpoints manage the social graph and real-time interactions between writers and readers.

## Notes & Social Feed

Substack Notes are managed via a "comment feed" architecture. Creating a Note is functionally equivalent to posting a top-level comment to a specific feed entity. The content must be provided as a stringified ProseMirror JSON object.

### Note Creation and Retrieval
Notes are posted to `POST /api/v1/comment/feed` [ENDPOINTS.md:278-278](). The body requires a `bodyJson` field containing the ProseMirror document structure [ENDPOINTS.md:281-285]().

| Endpoint | Method | Host | Description |
| :--- | :--- | :--- | :--- |
| `/api/v1/comment/feed` | `POST` | `substack.com` | Create a new Note [ENDPOINTS.md:278-280](). |
| `/api/v1/comment/feed` | `GET` | `substack.com` | List Notes in the user's feed [ENDPOINTS.md:274-276](). |
| `/api/v1/posts/profile/{user_id}` | `GET` | `substack.com` | Get a specific user's Notes feed [ENDPOINTS.md:295-297](). |

### Post Reactions
Reactions (likes) on Substack are handled by sending the literal emoji character to the reaction endpoint.

*   **Action:** `POST /api/v1/posts/{post_id}/reaction` [ENDPOINTS.md:310-310]().
*   **Payload:** `{ "reaction": "❤️" }` [ENDPOINTS.md:313-313]().
*   **Removal:** `DELETE /api/v1/posts/{post_id}/reaction` [ENDPOINTS.md:317-317]().

**Sources:** [ENDPOINTS.md:274-317](), [openapi.yaml:69-74]()

---

## Substack Chat

Chat operates within the context of a publication. Threads are created under a publication ID and utilize client-generated UUIDs to prevent duplication during retries.

### Chat Thread Management
To start a chat, a `POST` request is sent to the publication's community posts endpoint.

```mermaid
graph TD
  subgraph "Chat Implementation"
    Client["Client App"] -- "POST /api/v1/community/publications/{id}/posts" --> Server["Substack Server"]
    Server -- "200 OK (Thread Object)" --> Client
  end

  subgraph "Entity Mapping"
    ThreadID["Thread ID (UUID)"] <--> Code_UUID["client_generated_uuid"]
    PubID["Publication ID"] <--> Code_PubID["publication_id"]
  end
```

*   **Create Thread:** `POST /api/v1/community/publications/{id}/posts` [ENDPOINTS.md:364-364]().
*   **Required Fields:** `body`, `client_generated_uuid`, and `visibility` [ENDPOINTS.md:367-371]().
*   **Delete Thread:** `DELETE /api/v1/community/posts/{post_id}` [ENDPOINTS.md:377-377]().

**Sources:** [ENDPOINTS.md:364-383](), [openapi.yaml:85-86]()

---

## Reader Inbox & Feed

The Reader API provides the primary interface for users to consume content from their subscriptions.

### Feed Consumption Data Flow
The system distinguishes between the "Top" inbox (curated/important) and the general "Feed" (chronological).

```mermaid
graph LR
  Reader["Reader Client"] -- "GET /api/v1/inbox/top" --> Inbox["Inbox View"]
  Reader -- "GET /api/v1/reader/feed" --> Feed["Chronological Feed"]
  
  Inbox -- "POST /api/v1/reader/feed/{key}/seen" --> Tracker["Seen/Read State"]
  Feed -- "POST /api/v1/reader/feed/{key}/seen" --> Tracker
```

### Key Endpoints
*   **`GET /api/v1/inbox/top`**: Returns the "Top" tab of the user's inbox [ENDPOINTS.md:414-416]().
*   **`GET /api/v1/reader/feed`**: Returns the standard reader feed [ENDPOINTS.md:69-72]().
*   **`POST /api/v1/reader/feed/{entity_key}/seen`**: Marks a specific post or note as read in the feed [ENDPOINTS.md:418-420](). The `entity_key` is typically the post or note identifier.

**Sources:** [ENDPOINTS.md:69-72](), [ENDPOINTS.md:414-420](), [openapi.yaml:97-98]()

---

## Comments & Moderation

Comments are nested entities attached to posts. Unlike Notes, they are strictly bound to a `post_id`.

### Comment Operations
*   **List Comments:** `GET /api/v1/posts/{post_id}/comments` [ENDPOINTS.md:323-325]().
*   **Submit Comment:** `POST /api/v1/posts/{post_id}/comments` [ENDPOINTS.md:330-332]().
*   **Body Format:** Requires `body_json` (ProseMirror string) and `is_guest` (boolean) [ENDPOINTS.md:334-337]().

### Moderation
Writers can hide comments or restrict their visibility.
*   **Hide Comment:** `PUT /api/v1/comments/{comment_id}/hide` [ENDPOINTS.md:353-353]().
*   **Delete Comment:** `DELETE /api/v1/comments/{comment_id}` [ENDPOINTS.md:343-343]().

**Sources:** [ENDPOINTS.md:323-359](), [openapi.yaml:71-72]()

---

## Real-time Sync (Zync)

Engagement features like Chat and Notes rely on a WebSocket-based real-time service called **Zync**.

To connect, the client must first fetch a short-lived JWT from the `realtime/token` endpoint [ENDPOINTS.md:95-97](). This token includes a permissions array and an audience (`aud: zync`) [ENDPOINTS.md:97-99]().

*   **Endpoint:** `GET /api/v1/realtime/token` [ENDPOINTS.md:95-95]().
*   **Refresh Rate:** The official web app refreshes this token approximately every 60 seconds [ENDPOINTS.md:100-100]().

**Sources:** [ENDPOINTS.md:95-101]()

---

# Page: Analytics & Subscriber Stats

# Analytics & Subscriber Stats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ENDPOINTS.md](ENDPOINTS.md)
- [openapi.yaml](openapi.yaml)

</details>



This section documents the analytics and subscriber management surface of the Substack API. These endpoints provide high-level publication performance metrics (ARR, open rates), granular per-post engagement statistics, and powerful CRM-like filtering for subscriber lists.

## Overview of Analytics Data Flow

Analytics data is partitioned between publication-wide summaries and deep-dive post metrics. Publication summaries are typically used for dashboard rendering, while post-level stats provide a 31-field breakdown of reach and conversion.

### Code-to-System Mapping: Analytics Entities

The following diagram maps the logical analytics concepts to the specific API routes and schema entities defined in the codebase.

**Analytics Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Publication Health"]
        B["Post Performance"]
        C["Subscriber CRM"]
        D["Growth Tracking"]
    end

    subgraph "Code Entity Space"
        direction LR
        R1["GET /publish-dashboard/summary-v2"]
        R2["GET /post_management/detail/{post_id}"]
        R3["POST /subscriber-stats"]
        R4["GET /growth/sources"]
        
        S1["PostStats Schema"]
        S2["PublishDashboardSummaryV2 Schema"]
    end

    A --> R1
    R1 --> S2
    B --> R2
    R2 --> S1
    C --> R3
    D --> R4
```
Sources: [openapi.yaml:81-84](), [openapi.yaml:612-632](), [openapi.yaml:654-688]()

## Publication-Level Metrics

Substack provides two primary endpoints for dashboard-level summaries. The `summary-v2` endpoint is the modern standard, providing windowed snapshots of growth.

### Publish Dashboard Summary
*   **Endpoint:** `GET /api/v1/publish-dashboard/summary-v2`
*   **Host:** `{subdomain}.substack.com`
*   **Purpose:** Retrieves high-level KPIs including Annual Recurring Revenue (ARR), total subscribers, and open rates [ENDPOINTS.md:434-436]().

| Field | Description |
| :--- | :--- |
| `arr` | Total Annual Recurring Revenue in cents [openapi.yaml:1228-1230]() |
| `totalSubscribers` | Aggregate count of all subscriber types [openapi.yaml:1231-1233]() |
| `openRate` | Percentage of emails opened (0.0 - 1.0) [openapi.yaml:1234-1236]() |
| `windowedStats` | Time-series data for the dashboard chart [openapi.yaml:1237-1239]() |

Sources: [ENDPOINTS.md:434-440](), [openapi.yaml:1220-1245]()

## Per-Post Analytics (PostStats)

The `post_management/detail/{post_id}` endpoint returns a comprehensive `PostStats` object containing 31 distinct fields [openapi.yaml:68](). This is the primary source for auditing post performance.

### Post Detail Stats
*   **Endpoint:** `GET /api/v1/post_management/detail/{post_id}`
*   **Host:** `{subdomain}.substack.com`
*   **Key Fields:**
    *   **Reach:** `num_views`, `unique_opens`, `total_opens` [openapi.yaml:1133-1145]().
    *   **Engagement:** `num_comments`, `num_reactions`, `num_shares` [openapi.yaml:1146-1155]().
    *   **Conversion:** `free_signups`, `paid_signups` [openapi.yaml:1162-1168]().
    *   **Email Hygiene:** `bounces`, `unsubscribes` [openapi.yaml:1156-1161]().

Sources: [ENDPOINTS.md:422-432](), [openapi.yaml:1120-1180]()

## Subscriber CRM & Filtering

The `POST /subscriber-stats` endpoint functions as a query engine for the publication's subscriber base. Unlike a simple list, it supports complex filtering, sorting, and pagination [openapi.yaml:612-615]().

### Subscriber Stats Query
*   **Endpoint:** `POST /api/v1/subscriber-stats`
*   **Host:** `{subdomain}.substack.com`
*   **Request Body Pattern:**
    ```json
    {
      "filters": {
        "search": "string",
        "emails": ["user@example.com"],
        "subscription_type": "paid"
      },
      "sort": "created_at",
      "order": "desc",
      "offset": 0,
      "limit": 50
    }
    ```
    [openapi.yaml:617-632]()

### Subscriber Attribution & Growth
Substack tracks the origin of subscribers through network attribution and growth events.

1.  **Network Attribution:** `GET /api/v1/growth/sources` provides a timeseries of where subscribers originated (e.g., Substack App, Recommendations, Direct) [ENDPOINTS.md:442-444]().
2.  **Growth Events:** `POST /api/v1/growth/events` is a telemetry endpoint used to log client-side interactions that lead to growth [openapi.yaml:103-104]().

Sources: [ENDPOINTS.md:442-446](), [openapi.yaml:634-652]()

## Implementation Logic: Stats Retrieval

The following sequence diagram illustrates how a client typically orchestrates these endpoints to build a comprehensive analytics view.

**Analytics Retrieval Sequence**
```mermaid
sequenceDiagram
    participant C as Client
    participant S as Substack API
    
    Note over C,S: Discovery Phase
    C->>S: GET /api/v1/user/profile/self
    S-->>C: Returns publicationUsers (id, subdomain)
    
    Note over C,S: Analytics Phase
    C->>S: GET {subdomain}/api/v1/publish-dashboard/summary-v2
    S-->>C: Returns ARR, OpenRate, windowedStats
    
    C->>S: GET {subdomain}/api/v1/post_management/detail/{post_id}
    S-->>C: Returns 31-field PostStats (views, signups, etc.)
    
    Note over C,S: CRM Phase
    C->>S: POST {subdomain}/api/v1/subscriber-stats
    S-->>C: Returns filtered list of SubstackSubscriber objects
```
Sources: [ENDPOINTS.md:19-21](), [ENDPOINTS.md:422-440](), [openapi.yaml:612-632]()

## Key Data Models

### PostStats Schema
The `PostStats` schema is the most dense analytics object in the API. It is used to populate the "Stats" tab for any individual post.

| Category | Key Code Identifiers |
| :--- | :--- |
| **Delivery** | `email_sent_count`, `unique_opens`, `total_opens`, `open_rate` |
| **Engagement** | `num_reactions`, `num_comments`, `num_shares` |
| **Growth** | `free_signups`, `paid_signups`, `guest_signups` |
| **Retention** | `unsubscribes`, `bounces` |

Sources: [openapi.yaml:1120-1185]()

### Subscriber Record
The `SubstackSubscriber` object returned by `subscriber-stats` includes the user's subscription state and lifetime value.

| Field | Description |
| :--- | :--- |
| `subscription_type` | `free`, `paid`, or `gift` |
| `total_payments_count` | Number of successful Stripe transactions |
| `source` | Attribution string (e.g., `api`, `recommendation`) |

Sources: [openapi.yaml:1187-1218]()

---

# Page: Media Upload Pipeline

# Media Upload Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ENDPOINTS.md](ENDPOINTS.md)
- [openapi.yaml](openapi.yaml)

</details>



The Substack media upload pipeline is divided into two distinct architectural patterns based on the media type and file size. While images are handled via a simple synchronous JSON exchange, audio and video assets utilize an asynchronous multi-stage S3 multipart upload process to ensure reliability for large files. Both pipelines eventually store assets in Amazon S3 buckets managed by Substack.

### System Architecture Overview

Substack utilizes dedicated S3 buckets for different media types. Images are typically stored on `substack-post-media.s3.amazonaws.com`, while video and audio assets are routed through `substack-video.s3-accelerate.amazonaws.com` to leverage S3 Transfer Acceleration [ENDPOINTS.md:278-285]().

#### Media Pipeline Mapping
The following diagram maps the high-level ingestion patterns to their respective API routes and backend storage entities.

**Diagram: Media Ingestion Logic**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Image Upload"]
        B["Audio/Video Upload"]
    end

    subgraph "Code Entity Space (API & Storage)"
        direction LR
        POST_IMG["POST /api/v1/image"]
        POST_AUD_INIT["POST /api/v1/audio/upload"]
        POST_AUD_TRANS["POST /api/v1/audio/upload/{id}/transcode"]
        S3_IMG["substack-post-media.s3.amazonaws.com"]
        S3_VID["substack-video.s3-accelerate.amazonaws.com"]
    end

    A --> POST_IMG
    POST_IMG --> S3_IMG
    
    B --> POST_AUD_INIT
    POST_AUD_INIT --> S3_VID
    S3_VID --> POST_AUD_TRANS
```
Sources: [ENDPOINTS.md:278-285](), [openapi.yaml:87-88]()

---

### Image Upload (Synchronous)

The image pipeline is designed for immediate feedback. Clients send a base64-encoded Data URI directly to the Substack API. The server processes the image, uploads it to S3, and returns the final URL along with critical metadata (width, height, and byte size) [ENDPOINTS.md:278-293]().

**Key Requirements:**
*   **Format:** The request body must be a JSON object containing a `data_uri` [ENDPOINTS.md:283-285]().
*   **Metadata:** The response includes `imageWidth`, `imageHeight`, and `bytes`. These fields are mandatory for constructing valid `image2` nodes in the [ProseMirror Document Schema](#5) [ENDPOINTS.md:288-293]().

For details on implementation and ProseMirror embedding, see [Image Upload](#4.1).

Sources: [ENDPOINTS.md:278-293]()

---

### Audio & Video Upload (Asynchronous Multipart)

Audio and video files follow a four-stage lifecycle to handle large payloads that would exceed standard timeout limits. This pipeline is used for both Podcast episodes and Video posts [ENDPOINTS.md:295-316]().

**Pipeline Stages:**
1.  **Initialization:** `POST /api/v1/audio/upload` to request a `media_upload_id` and a set of presigned S3 URLs [ENDPOINTS.md:297-299]().
2.  **S3 Transfer:** Direct `PUT` requests from the client to the presigned URLs provided by Substack [ENDPOINTS.md:301-303]().
3.  **Transcode Trigger:** `POST /api/v1/audio/upload/{id}/transcode` to notify Substack that the upload is complete and processing should begin [ENDPOINTS.md:305-307]().
4.  **Polling:** `GET /api/v1/audio/upload/{id}` to monitor the `status` until it reaches `processed` [ENDPOINTS.md:310-312]().

**Diagram: Async Multipart Sequence**
```mermaid
sequenceDiagram
    participant C as "Client"
    participant S as "Substack API"
    participant S3 as "S3-Accelerate"

    C->>S: "POST /api/v1/audio/upload"
    S-->>C: "media_upload_id + Presigned URLs"
    C->>S3: "PUT (Multipart Chunks)"
    C->>S: "POST /api/v1/audio/upload/{id}/transcode"
    loop "Polling"
        C->>S: "GET /api/v1/audio/upload/{id}"
        S-->>C: "status: processing | processed"
    end
```
Sources: [ENDPOINTS.md:295-316]()

For details on handling ETags and polling intervals, see [Audio & Video Upload (S3 Multipart)](#4.2).

---

### Media Endpoint Summary

| Endpoint | Method | Host | Description |
| :--- | :--- | :--- | :--- |
| `/api/v1/image` | `POST` | `{subdomain}` | Synchronous image upload via base64. |
| `/api/v1/audio/upload` | `POST` | `{subdomain}` | Initialize multipart upload session. |
| `/api/v1/audio/upload/{id}/transcode` | `POST` | `{subdomain}` | Finalize upload and start backend processing. |
| `/api/v1/audio/upload/{id}` | `GET` | `{subdomain}` | Poll for transcode/upload status. |

Sources: [ENDPOINTS.md:278-316](), [openapi.yaml:46-51]()

---

# Page: Image Upload

# Image Upload

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ENDPOINTS.md](ENDPOINTS.md)
- [openapi.yaml](openapi.yaml)

</details>



The image upload pipeline in Substack is a synchronous, single-request operation that transforms raw image data into a hosted S3 asset. Unlike the asynchronous multipart pipeline used for audio and video, images are transmitted as base64-encoded strings within a JSON body and return immediate metadata including dimensions and a permanent URL [ENDPOINTS.md:520-530]().

## Synchronous Upload Flow

The endpoint `POST /api/v1/image` is hosted on the publication-specific subdomain [ENDPOINTS.md:521-522](). It accepts a data URI and returns an object containing the S3 URL and physical properties of the image. These properties (width, height, and byte size) are mandatory for subsequent use in the ProseMirror document model [ENDPOINTS.md:535-545]().

### Request Structure
The request body must contain a `data` field holding a base64-encoded Data URI [ENDPOINTS.md:524-526]().

| Field | Type | Description |
| :--- | :--- | :--- |
| `data` | String | A Data URI (e.g., `data:image/png;base64,iVBOR...`) |

### Response Structure
The server responds with the storage location on Substack's CDN and the image's metadata [ENDPOINTS.md:535-542]().

| Field | Type | Description |
| :--- | :--- | :--- |
| `url` | String | The public URL on `substack-post-media.s3.amazonaws.com` |
| `imageWidth` | Integer | The width of the image in pixels |
| `imageHeight` | Integer | The height of the image in pixels |
| `bytes` | Integer | The file size in bytes |

**Sources:** [ENDPOINTS.md:520-545](), [openapi.yaml:1044-1070]()

## Image Processing Logic

The following diagram illustrates the transition from a local file to a valid `image2` node within a Substack draft.

### Natural Language to Code Entity Mapping: Image Pipeline
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Local Image File"]
        B["Upload Request"]
        C["S3 Storage"]
        D["Draft Content"]
    end

    subgraph "Code Entity Space"
        A -->|"Base64 Encode"| E["POST /api/v1/image"]
        E --> F["substack-post-media.s3.amazonaws.com"]
        F --> G["image2 ProseMirror Node"]
        G --> H["PUT /api/v1/drafts/{id}"]
    end

    E["POST /api/v1/image"] -.->|"returns"| I["imageWidth, imageHeight, bytes"]
    I -.->|"required attributes"| G
```
**Sources:** [ENDPOINTS.md:520-545](), [ENDPOINTS.md:184-187](), [openapi.yaml:1044-1070]()

## Integration with ProseMirror

A successful upload is only the first step. To display the image in a post, the returned metadata must be embedded into an `image2` node. Substack's server-side renderer is strict; if the `imageWidth`, `imageHeight`, or `bytes` fields are missing or incorrect, the image may fail to render or be stripped from the document [ENDPOINTS.md:543-545]().

### The image2 Node Schema
The `image2` node is typically nested inside a `captionedImage` node. The following attributes from the `/api/v1/image` response must be mapped:

| API Response Field | ProseMirror Attribute | Role |
| :--- | :--- | :--- |
| `url` | `src` | The source URL for the `<img>` tag |
| `imageWidth` | `width` | Used for aspect ratio and layout shifting prevention |
| `imageHeight` | `height` | Used for aspect ratio and layout shifting prevention |
| `bytes` | `bytes` | Metadata used for internal storage tracking |

### Data Flow: Upload to Draft
```mermaid
sequenceDiagram
    participant Client
    participant API as "{subdomain}.substack.com"
    participant S3 as "substack-post-media S3"

    Note over Client: Convert Image to Base64
    Client->>API: POST /api/v1/image { data: "data:image/png;base64..." }
    API->>S3: Upload Buffer
    S3-->>API: 200 OK (URL)
    API-->>Client: { url, imageWidth, imageHeight, bytes }
    
    Note over Client: Construct image2 JSON Node
    Client->>API: PUT /api/v1/drafts/{id} { draft_body: "..." }
```
**Sources:** [ENDPOINTS.md:184-187](), [ENDPOINTS.md:520-545](), [openapi.yaml:1044-1070]()

## Implementation Details

### Host Constraints
The image upload endpoint is strictly publication-scoped. While some account-level endpoints work on the global `substack.com` host, image uploads must be directed to the specific `{subdomain}.substack.com` where the draft resides [ENDPOINTS.md:11-13]().

### Error Handling
Common failure modes for this endpoint include:
*   **413 Payload Too Large**: Occurs when the base64 string exceeds Substack's ingestion limits (typically ~25MB).
*   **400 Bad Request**: Occurs if the `data` string is not a valid Data URI or the image format is unsupported [openapi.yaml:141-148]().
*   **403 Forbidden**: Occurs if the `connect.sid` cookie is missing or does not have admin/editor permissions for the subdomain [ENDPOINTS.md:153-154]().

**Sources:** [ENDPOINTS.md:11-13](), [ENDPOINTS.md:153-154](), [ENDPOINTS.md:520-545](), [openapi.yaml:1044-1070]()

---

# Page: Audio & Video Upload (S3 Multipart)

# Audio & Video Upload (S3 Multipart)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ENDPOINTS.md](ENDPOINTS.md)
- [openapi.yaml](openapi.yaml)

</details>



This page documents the asynchronous pipeline used by Substack for high-volume media ingestion, specifically for audio files (podcasts) and video content. Unlike the synchronous image upload path, this pipeline utilizes S3 multipart uploads and a server-side transcoding step to handle large files reliably. [ENDPOINTS.md:286-289]()

## Pipeline Overview

The upload process consists of four distinct stages. The client first negotiates upload permissions with the Substack API, performs a direct binary transfer to Amazon S3, signals the completion to trigger transcoding, and finally polls for the processed media status. [ENDPOINTS.md:291-295]()

### Data Flow & Code Entities

The following diagram illustrates the transition from the "Natural Language" requirements to the specific "Code Entities" and API endpoints involved in the flow.

**Diagram: Audio/Video Upload Logic Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["1. Request Upload Permission"]
        B["2. Transfer Binary Data"]
        C["3. Finalize & Transcode"]
        D["4. Check Readiness"]
    end

    subgraph "Code Entity Space (API Endpoints)"
        A --> INIT["POST /api/v1/audio/upload"]
        B --> S3["S3 PUT {presigned_url}"]
        C --> TRANS["POST /api/v1/audio/upload/{id}/transcode"]
        D --> POLL["GET /api/v1/audio/upload/{id}"]
    end

    subgraph "S3 Storage"
        S3 -.-> BUCKET["substack-video.s3-accelerate.amazonaws.com"]
    end
```
**Sources:** [ENDPOINTS.md:297-340](), [openapi.yaml:87-88]()

---

## Stage 1: Initialization

To begin, the client calls the initialization endpoint. The client must provide the file metadata (name, size, and content type). [ENDPOINTS.md:297-300]()

*   **Endpoint:** `POST /api/v1/audio/upload`
*   **Host:** `{subdomain}.substack.com`
*   **Payload:**
    ```json
    {
      "file_name": "episode_01.mp3",
      "file_size": 52428800,
      "content_type": "audio/mpeg"
    }
    ```

The response provides a `media_upload_id` (used in subsequent steps) and a set of `presigned_urls` for S3. For smaller files, a single URL is typically provided. [ENDPOINTS.md:302-315]()

**Sources:** [ENDPOINTS.md:297-315](), [openapi.yaml:816-840]()

---

## Stage 2: S3 Direct Upload

The client bypasses Substack's application servers and uploads the binary data directly to Substack's S3 acceleration endpoint. [ENDPOINTS.md:317-319]()

*   **Host:** `substack-video.s3-accelerate.amazonaws.com`
*   **Method:** `PUT` (using the URL provided in Stage 1)
*   **Headers:** Must include the `Content-Type` matching the initialization request.

Upon a successful `200 OK` from S3, the client must capture the `ETag` header from the S3 response. This tag is required for the transcoding step. [ENDPOINTS.md:321-323]()

**Sources:** [ENDPOINTS.md:317-323]()

---

## Stage 3: Transcode Trigger

Once the file is on S3, the client notifies Substack to begin processing (transcoding for different bitrates, generating waveforms, etc.). [ENDPOINTS.md:325-327]()

*   **Endpoint:** `POST /api/v1/audio/upload/{media_upload_id}/transcode`
*   **Payload:**
    ```json
    {
      "parts": [
        { "PartNumber": 1, "ETag": "\"s3-etag-value\"" }
      ]
    }
    ```
The `parts` array corresponds to the multipart chunks uploaded to S3. [ENDPOINTS.md:330-335]()

**Sources:** [ENDPOINTS.md:325-335](), [openapi.yaml:842-865]()

---

## Stage 4: Status Polling

Because transcoding is asynchronous, the client must poll the status endpoint until the media is marked as `processed`. [ENDPOINTS.md:337-338]()

*   **Endpoint:** `GET /api/v1/audio/upload/{media_upload_id}`
*   **Returns:** A media object containing the final `url`, `duration`, and `status`.

**Diagram: Entity State Transitions**
```mermaid
stateDiagram-v2
    [*] --> "POST /audio/upload" : "Init"
    "POST /audio/upload" --> "S3_UPLOAD_PENDING"
    "S3_UPLOAD_PENDING" --> "POST /transcode" : "Upload Finished (ETag captured)"
    "POST /transcode" --> "TRANSCODING"
    state "TRANSCODING" {
        direction LR
        "GET /audio/upload/{id}" --> "Status: processing"
    }
    "TRANSCODING" --> "READY" : "Status: processed"
    "READY" --> [*] : "URL available for Post"
```
**Sources:** [ENDPOINTS.md:337-343](), [openapi.yaml:867-888]()

## Implementation Details

### Host Requirements
While many account-level actions occur on `substack.com`, the media upload pipeline is strictly **publication-scoped**. Requests must be sent to the specific `{subdomain}.substack.com` host associated with the publication where the audio/video will be used. [openapi.yaml:19-21]()

### Integration with Drafts
Once the media status is `processed`, the resulting `url` and `id` are used to construct the `audioFile` or `videoFile` nodes within the ProseMirror `draft_body`. [ENDPOINTS.md:171-172]() (See Section 5.1 for document schema details).

**Sources:** [ENDPOINTS.md:11-13](), [openapi.yaml:46-51]()

---

# Page: ProseMirror Document Schema

# ProseMirror Document Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ENDPOINTS.md](ENDPOINTS.md)
- [openapi.yaml](openapi.yaml)

</details>



Substack uses a customized [ProseMirror](https://prosemirror.net/) (specifically via the [TipTap](https://tiptap.dev/) wrapper) document model for all rich text content across the platform. This schema is the standard format for post bodies, welcome emails, and notes. 

In the API, these documents are typically transmitted as **stringified JSON objects**. For example, the `draft_body` in a `POST /api/v1/drafts` request is not a JSON object, but a JSON-encoded string representing the ProseMirror document structure [ENDPOINTS.md:171-171](), [openapi.yaml:218-221]().

### Document Relationship Overview

The ProseMirror schema acts as the bridge between the raw content created in the editor and the structured data stored in the database.

**Natural Language to Code Entity Mapping**

| Concept | Code Entity / Field | Context |
| :--- | :--- | :--- |
| **Draft Body** | `draft_body` | `POST /api/v1/drafts` [ENDPOINTS.md:171-171]() |
| **Published Body** | `body_json` | `GET /api/v1/posts/{id}` |
| **Welcome Email** | `welcome_email_content` | `GET /api/v1/publication` [openapi.yaml:216-221]() |
| **Note Content** | `bodyJson` | `POST /api/v1/comment/feed` |

**System Flow Diagram**

This diagram illustrates how a document moves from the "Natural Language Space" (Editor) through the "Code Entity Space" (API/S3) and back.

```mermaid
graph TD
    subgraph "Natural Language Space (Editor)"
        A["User Input (Rich Text)"]
    end

    subgraph "Code Entity Space (API & Storage)"
        B["ProseMirror JSON Object"]
        C["Stringified JSON String"]
        D["draft_body (POST /api/v1/drafts)"]
        E["image2 Node Attributes"]
        F["S3 Media Bucket"]
    end

    A --> B
    B -- "JSON.stringify()" --> C
    C --> D
    E -- "width/height/bytes" --> F
    F -- "URL" --> E
```
Sources: [ENDPOINTS.md:164-177](), [openapi.yaml:216-221]()

### Document Structure & Node Types

The root of every document is a `doc` type node containing an array of block-level content. Substack supports standard nodes like `paragraph` and `heading`, as well as platform-specific nodes like `subscribeWidget` and `captionedImage`.

For a detailed breakdown of available nodes, their marks (like `strong` or `link`), and the specific stringification requirements for API submission, see **[Document Structure & Node Types](#5.1)**.

### Schema Constraints & Validation

The Substack backend employs a strict parser that validates the document structure. Non-conforming nodes or missing required attributes can lead to the server stripping content or rejecting the request. 

Key constraints include:
*   **Image Nesting:** `image2` nodes must be wrapped inside a `captionedImage` node.
*   **Required Attributes:** Media nodes like `image2` require 14 specific attributes, including `width`, `height`, and `bytes`, which are obtained during the [Media Upload Pipeline](4.-Media-Upload-Pipeline).
*   **Leaf Nodes:** Certain nodes like `horizontal_rule` and `subscribeWidget` are self-closing and cannot contain children.

For details on attribute requirements and how to avoid common validation errors, see **[Schema Constraints & Common Pitfalls](#5.2)**.

### Data Flow Architecture

The following diagram maps how ProseMirror nodes interact with Substack's media and publication entities.

```mermaid
graph LR
    subgraph "Document Root"
        DOC["type: 'doc'"]
    end

    subgraph "Node Types"
        P["paragraph"]
        CI["captionedImage"]
        I2["image2"]
        SW["subscribeWidget"]
    end

    subgraph "External References"
        S3["S3 Storage (bytes/width/height)"]
        PUB["Publication (subdomain)"]
    end

    DOC --> P
    DOC --> CI
    DOC --> SW
    CI --> I2
    I2 -. "Requires metadata from" .-> S3
    SW -. "Links to" .-> PUB
```
Sources: [ENDPOINTS.md:171-171](), [openapi.yaml:218-221]()

---

# Page: Document Structure & Node Types

# Document Structure & Node Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ENDPOINTS.md](ENDPOINTS.md)
- [openapi.yaml](openapi.yaml)

</details>



This page details the rich text document model used by Substack for content across drafts, posts, and automated emails. Substack utilizes a modified **ProseMirror** (often via TipTap) schema to represent structured content as a hierarchical JSON tree.

## Document Root & Serialization

The top-level structure for any content field (such as `draft_body` in `POST /api/v1/drafts` or `welcome_email_content` in `PUT /api/v1/publication`) is a "doc" node.

**Important Implementation Detail:** Substack's API expects the `draft_body` and similar fields to be a **stringified JSON object**, not a raw JSON object [ENDPOINTS.md:171-171](), [openapi.yaml:218-221](). When sending a request, the entire ProseMirror tree must be passed through `JSON.stringify()` before being assigned to the body property.

### High-Level Content Flow
The following diagram illustrates how content moves from the Natural Language space into the structured Code Entity space required by the API.

**Content Transformation Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Writer's Text & Images"]
    end

    subgraph "Code Entity Space"
        B["ProseMirror JSON Object"]
        C["Stringified JSON"]
        D["API Request Body"]
    end

    A -->|"Structured via TipTap Editor"| B
    B -->|"JSON.stringify()"| C
    C -->|"Assigned to 'draft_body'"| D
    D -->|"POST /api/v1/drafts"| E["Subdomain Host"]
```
**Sources:** [ENDPOINTS.md:164-176](), [openapi.yaml:46-51](), [openapi.yaml:216-221]()

---

## Core Node Types

Substack's schema consists of block-level nodes (which contain other nodes) and leaf nodes (which represent specific widgets).

### Block Nodes

| Node Type | Description | Attributes / Requirements |
| :--- | :--- | :--- |
| `doc` | The root container. | Must contain a `content` array. |
| `paragraph` | Standard text block. | Often contains `text` nodes with `marks`. |
| `heading` | Section titles. | Requires `level` attribute (1-6). |
| `bulletList` | Unordered list. | Contains `listItem` nodes. |
| `orderedList` | Numbered list. | Contains `listItem` nodes. |
| `blockquote` | Quoted text. | Wraps other block nodes. |

### Media & Specialized Nodes

| Node Type | Description | Key Attributes |
| :--- | :--- | :--- |
| `image2` | Modern image node. | `src`, `width`, `height`, `bytes`, `alt`. |
| `captionedImage` | Wrapper for images. | Must contain an `image2` and an optional `caption`. |
| `subscribeWidget` | The "Subscribe" button. | Leaf node; no children. |
| `horizontal_rule` | Visual divider line. | Leaf node. |
| `audio2` | Podcast/Audio player. | `file_url`, `title`, `duration`. |

**Sources:** [ENDPOINTS.md:171-171](), [openapi.yaml:218-221](), [SKILL.md:46-50]()

---

## Marks (Inline Formatting)

Marks are applied to `text` nodes within paragraphs or headings to provide styling.

*   **`strong`**: Bold text.
*   **`em`**: Italicized text.
*   **`link`**: Hyperlinks. Requires an `href` attribute.
*   **`code`**: Inline monospace text.
*   **`strikethrough`**: Crossed-out text.

---

## Technical Data Flow: Node Nesting

The relationship between nodes is strict. For example, an `image2` node is almost always nested inside a `captionedImage` node to support Substack's layout engine.

**Node Hierarchy Diagram**
```mermaid
graph TD
    DOC["node: 'doc'"] --> CONTENT["content: []"]
    CONTENT --> P["node: 'paragraph'"]
    CONTENT --> CI["node: 'captionedImage'"]
    CONTENT --> SW["node: 'subscribeWidget'"]

    P --> P_CONTENT["content: []"]
    P_CONTENT --> T1["node: 'text', text: 'Hello '"]
    P_CONTENT --> T2["node: 'text', text: 'World', marks: ['strong']"]

    CI --> CI_CONTENT["content: []"]
    CI_CONTENT --> IMG["node: 'image2'"]
    CI_CONTENT --> CAP["node: 'caption'"]

    IMG --> ATTR["attrs: {src, width, height, bytes}"]
```
**Sources:** [ENDPOINTS.md:171-171](), [openapi.yaml:216-221](), [SKILL.md:46-50]()

---

## Example: Minimal Valid `draft_body`

When calling `POST /api/v1/drafts` [ENDPOINTS.md:164-164](), the `draft_body` field should look like this (before stringification):

```json
{
  "type": "doc",
  "content": [
    {
      "type": "heading",
      "attrs": { "level": 1 },
      "content": [{ "type": "text", "text": "My API Draft" }]
    },
    {
      "type": "paragraph",
      "content": [
        { "type": "text", "text": "This is " },
        { "type": "text", "marks": [{ "type": "strong" }], "text": "bold" },
        { "type": "text", "text": " text." }
      ]
    },
    {
      "type": "subscribeWidget"
    }
  ]
}
```

**Note:** If the server-side parser encounters a node type it does not recognize or a nesting structure that violates the schema, it will typically strip that node entirely rather than returning a 400 error.

**Sources:** [ENDPOINTS.md:164-183](), [openapi.yaml:218-221](), [SKILL.md:46-50]()

---

# Page: Schema Constraints & Common Pitfalls

# Schema Constraints & Common Pitfalls

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ENDPOINTS.md](ENDPOINTS.md)

</details>



This page documents the strict structural requirements of the Substack document model. Substack utilizes a customized ProseMirror/TipTap schema for all rich-text fields, including `draft_body` in drafts and `body_json` in community notes. Failure to adhere to these nesting rules or missing mandatory attributes will result in the server-side parser silently stripping nodes or the web renderer failing to display content correctly.

## Document Model Hierarchy

The Substack schema is a tree-based structure where the root `doc` contains a flat or nested array of `content` nodes. Most "block" level nodes (like widgets or images) have specific wrapping requirements.

### Strict Nesting: The captionedImage Wrapper
A common pitfall when programmatically generating drafts is inserting an `image2` node directly into the `doc.content` array. Substack's parser requires that all `image2` nodes be wrapped inside a `captionedImage` node, even if no caption is provided.

- **`captionedImage`**: Acts as the structural container. It must contain exactly two children: an `image2` node and a `caption` node (which is a paragraph-like container).
- **`image2`**: The actual image data node.
- **`caption`**: A required child of `captionedImage`. If empty, it must still exist as a node with an empty `content` array.

### Leaf Nodes
Leaf nodes are atomic blocks that do not contain child text or other nodes. These are used for structural elements and widgets.
- **`horizontal_rule`**: A simple thematic break.
- **`subscribeWidget`**: The "Subscribe" button/input block.

### Data Flow: Parser Stripping Logic
The Substack backend employs a "whitelist" parser. When a `PUT` or `POST` request is made to `/api/v1/drafts`, the server validates the `draft_body` JSON against its internal schema.
1. **Unknown Nodes**: Any node type not in the official schema is deleted.
2. **Invalid Nesting**: An `image2` found outside a `captionedImage` is stripped.
3. **Missing Attributes**: Nodes missing "critical" attributes (like `width` or `height` for images) are often dropped to prevent layout shift in the reader.

### Node Relationship Diagram
The following diagram illustrates the mandatory hierarchy for complex nodes.

**Document Schema Entity Map**
```mermaid
graph TD
    subgraph "Document Root"
        DOC["doc (Node)"]
    end

    subgraph "Block Level"
        P["paragraph (Node)"]
        HR["horizontal_rule (Leaf)"]
        SW["subscribeWidget (Leaf)"]
        CI["captionedImage (Container)"]
    end

    subgraph "Media Entities"
        IMG["image2 (Node)"]
        CAP["caption (Node)"]
    end

    DOC --> P
    DOC --> HR
    DOC --> SW
    DOC --> CI
    
    CI --> IMG
    CI --> CAP
    
    P -- "contains" --> TEXT["text (Node)"]
    CAP -- "contains" --> TEXT
```
Sources: [ENDPOINTS.md:164-183](), [openapi.yaml:612-645]()

---

## Image2: The 14-Attribute Requirement

The `image2` node is the most complex entity in the schema. Unlike standard HTML `<img>` tags, Substack requires a verbose set of metadata to handle its multi-device CDN delivery and responsive blurring (LQIP - Low Quality Image Placeholder).

### Critical Attributes
While the schema defines many fields, the following are critical for the server to accept the node:
- **`src`**: The S3 URL (typically `https://substack-post-media.s3.amazonaws.com/...`).
- **`width` / `height`**: Absolute pixel dimensions of the original upload.
- **`bytes`**: File size in bytes.
- **`imageWidth` / `imageHeight`**: Redundant but required dimension markers.

### Implementation Details
When using the `POST /api/v1/image` endpoint, the server returns a JSON object containing these exact fields. You must map the response fields directly into the `image2` attributes.

| Attribute | Type | Description |
| :--- | :--- | :--- |
| `src` | String | The canonical URL of the image. |
| `fullscreen` | Boolean | Whether the image can be expanded. |
| `imageWidth` | Number | Pixel width (required for layout). |
| `imageHeight` | Number | Pixel height (required for layout). |
| `bytes` | Number | Original file size. |
| `alt` | String | Alt text for accessibility. |
| `title` | String | Internal title. |

**Image Upload to Schema Flow**
```mermaid
sequenceDiagram
    participant Client
    participant API as "POST /api/v1/image"
    participant PM as "ProseMirror Schema"

    Client->>API: Send Base64 Image Data
    API-->>Client: Return { url, width, height, bytes }
    Note over Client, PM: Construct image2 node
    Client->>PM: Map url -> src
    Client->>PM: Map width -> imageWidth
    Client->>PM: Map height -> imageHeight
    Note over PM: Wrap in captionedImage
    PM-->>Client: Valid draft_body JSON
```
Sources: [openapi.yaml:612-645](), [examples/typescript/client.ts:50-85]()

---

## Common Pitfalls & Server Rejections

### 1. The `draft_body` Stringification Trap
The `/api/v1/drafts` endpoint expects `draft_body` to be a **stringified JSON object**, not a raw JSON object, when sent in the request body. Sending a raw JSON object will result in a `400 Bad Request` or a server-side parsing error.

### 2. The `draft_bylines` Requirement
Even if the publication has only one author, the `draft_bylines` array is mandatory.
- It must contain an object with both `id` (your global User ID) and `publicationUserId` (your ID specific to that publication).
- Missing this field results in a `400` error with a `missing field` message.

### 3. Missing `tvOnly` Query Parameter
When calling `GET /api/v1/subscriptions`, the API will return a `400` error unless the query parameter `?tvOnly=false` (or `true`) is explicitly appended. This is a common point of failure for generic HTTP clients.

### 4. HTML vs. JSON in `draft_body`
Substack supports both raw HTML strings and ProseMirror JSON objects in the `draft_body` field. However:
- **HTML**: The server converts this to ProseMirror JSON internally. Complex CSS or unsupported tags (like `<iframe>` or `<script>`) are stripped immediately.
- **JSON**: Provides more control but is fragile. If the JSON structure violates the schema (e.g., a `text` node inside a `doc` without a `paragraph` wrapper), the entire draft may fail to save.

### Summary Table: Validation Errors
| Error Code | Likely Cause | Resolution |
| :--- | :--- | :--- |
| `400` | Missing `draft_bylines` | Fetch `publicationUserId` from `/api/v1/user/profile/self`. |
| `400` | Missing `tvOnly` | Append `?tvOnly=false` to subscription requests. |
| `200` (Empty) | Invalid Schema | Check if `image2` is wrapped in `captionedImage`. |
| `403` | Host Mismatch | Ensure you are hitting `{subdomain}.substack.com` for drafts. |

Sources: [ENDPOINTS.md:54-58](), [ENDPOINTS.md:164-183](), [examples/typescript/client.ts:110-135]()

---

# Page: OpenAPI Specification

# OpenAPI Specification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openapi.yaml](openapi.yaml)

</details>



The `openapi.yaml` file serves as the machine-readable source of truth for the Substack Unofficial API Reference. It provides a formal definition of the internal JSON API used by the Substack web application, covering **125 operations** and **51 schemas** across **26 functional tags** [openapi.yaml:1-105]().

This specification is generated from 14 rounds of network traffic capture and is intended to facilitate the creation of typed clients and automated API explorations [openapi.yaml:7-11]().

## Machine-Readable Architecture

The specification bridges the gap between the natural language descriptions found in the documentation and the concrete code entities required for implementation.

### From Concepts to Code Entities
The following diagram maps high-level Substack concepts to the specific OpenAPI schemas and host variables defined in the specification.

**Concept to Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Profile"]
        Pub["Publication Settings"]
        Draft["Content Draft"]
        Analytics["Post Stats"]
    end

    subgraph "Code Entity Space (openapi.yaml)"
        S_Profile["[components/schemas/UserProfileSelf]"]
        S_Pub["[components/schemas/Publication]"]
        S_Draft["[components/schemas/Draft]"]
        S_Stats["[components/schemas/PostStats]"]
        
        V_Subdomain["[variables/subdomain]"]
        V_Host["[servers/url]"]
    end

    User --> S_Profile
    Pub --> S_Pub
    Draft --> S_Draft
    Analytics --> S_Stats

    S_Pub -.-> V_Subdomain
    V_Subdomain -.-> V_Host
```
Sources: [openapi.yaml:43-52](), [openapi.yaml:150-224]()

## Two-Host Server Model

A critical feature of the Substack API is its split-host architecture. The OpenAPI spec models this using the `servers` array with a template variable for publication-specific requests [openapi.yaml:43-52]().

| Host Type | URL Pattern | Responsibility |
| :--- | :--- | :--- |
| **Account Host** | `https://substack.com` | Global identity, profile, inbox, and discovery [openapi.yaml:44-45](). |
| **Publication Host** | `https://{subdomain}.substack.com` | Writing, drafting, subscribers, and analytics [openapi.yaml:46-51](). |

For implementation details on how the `subdomain` variable is handled in generated code, see **[Generating Typed Clients from openapi.yaml](#6.2)**.

## Key Schemas and Design

The specification defines 51 schemas that represent the core data models of the Substack ecosystem. These schemas handle complex requirements, such as the `publicationUserId` (distinct from the global `userId`) which is mandatory for byline references when creating content [openapi.yaml:169-174]().

**API Schema Relationships**
```mermaid
graph LR
    subgraph "Identity"
        UPS["UserProfileSelf"]
        PU["PublicationUser"]
    end

    subgraph "Content"
        D["Draft"]
        P["Publication"]
    end

    UPS -- "contains many" --> PU
    PU -- "references" --> P
    D -- "requires byline from" --> PU
```
Sources: [openapi.yaml:150-182]()

For a deep dive into specific schemas like `PostStats` (31 fields) or the stringified JSON requirements for `welcome_email_content`, see **[Spec Design & Key Schemas](#6.1)** [openapi.yaml:216-221]().

## Security Definition

The API uses session-based authentication. The OpenAPI spec defines this as a `cookieAuth` security scheme targeting the `connect.sid` cookie [openapi.yaml:108-117]().

*   **Type:** `apiKey`
*   **In:** `cookie`
*   **Name:** `connect.sid`
*   **Description:** Supports both `connect.sid` and `substack.sid`. Values are typically URL-encoded with an `s%3A` prefix [openapi.yaml:112-116]().

## Child Pages

*   **[Spec Design & Key Schemas](#6.1)**: Detailed breakdown of the major schemas (SubstackProfile, SubstackPublication, PostStats) and the modeling of the two-host architecture.
*   **[Generating Typed Clients from openapi.yaml](#6.2)**: Practical guide to using `openapi-generator-cli` and `openapi-typescript` to produce SDKs in TypeScript, Python, and Go.

Sources: [openapi.yaml:1-118]()

---

# Page: Spec Design & Key Schemas

# Spec Design & Key Schemas

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/typescript/client.ts](examples/typescript/client.ts)
- [openapi.yaml](openapi.yaml)

</details>



This section documents the OpenAPI 3.1.0 specification design used to model Substack's internal API. It details the two-host architecture implementation and the core data schemas that represent users, publications, and content.

## Two-Host Architecture Modeling

Substack utilizes a split-host architecture where endpoints are partitioned between a global account domain and specific publication subdomains [openapi.yaml:13-21](). This is modeled in the specification using the `servers` array and a `subdomain` variable [openapi.yaml:43-52]().

### Host Partitioning
*   **Account Host (`substack.com`):** Used for identity, global settings, feed discovery, and cross-publication interactions [openapi.yaml:44-45]().
*   **Publication Host (`{subdomain}.substack.com`):** Used for publication-specific operations like draft management, subscriber lists, and analytics [openapi.yaml:46-47]().

### Implementation in Spec
The specification defines a variable for the publication host to allow dynamic targeting of different newsletters:

| Variable | Default | Description |
| :--- | :--- | :--- |
| `subdomain` | `yourpublication` | The unique Substack identifier for the target publication [openapi.yaml:49-51]() |

**Architecture Flow Diagram**
This diagram bridges the natural language concept of "Substack Hosts" to the code entities defined in the `servers` array.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Identity"]
        B["Publication Management"]
    end

    subgraph "Code Entity Space (openapi.yaml)"
        S1["server: substack.com"]
        S2["server: {subdomain}.substack.com"]
        V1["variable: subdomain"]
    end

    A --> S1
    B --> S2
    S2 -.-> V1
    
    style S1 stroke-dasharray: 5 5
    style S2 stroke-dasharray: 5 5
```
Sources: [openapi.yaml:43-52]()

---

## Key Schemas & Data Entities

The API reference defines several complex schemas that govern how data is structured during transit.

### User & Identity Schemas
The identity system is hierarchical: a global `SubstackProfile` contains multiple `PublicationUser` objects, which in turn link to specific publications.

*   **SubstackProfile (`UserProfileSelf`):** The root identity object. It includes the numeric user `id`, `handle`, and an array of `publicationUsers` [openapi.yaml:150-168]().
*   **SubstackPublicationUser (`PublicationUser`):** Represents the relationship between a user and a specific publication. It includes the `publicationUserId` (required for draft bylines) and the user's `role` (e.g., `owner`, `admin`) [openapi.yaml:169-182]().

### Publication Schemas
*   **SubstackPublication (`Publication`):** Contains the full configuration for a newsletter, including `hero_text`, `language` (ISO 639-1), and the `welcome_email_content` [openapi.yaml:195-217]().
*   **welcome_email_content:** This field is notable for requiring a stringified ProseMirror document rather than a standard JSON object [openapi.yaml:218-221]().

### Content & Analytics Schemas
*   **SubstackDraft (`Draft`):** The primary object for content creation. It includes fields for `draft_title`, `draft_subtitle`, and the `draft_body` (ProseMirror format) [openapi.yaml:236-255]().
*   **PostStats:** A comprehensive 31-field schema used for analytics. It tracks engagement metrics including `open_rate`, `clicks`, `shares`, and `subscriptions_derived` [openapi.yaml:81-82]().
*   **PublishDashboardSummaryV2:** Provides windowed snapshots of publication health, including ARR (Annual Recurring Revenue) and growth trends [openapi.yaml:82]().
*   **communityPost:** Models Substack Chat threads, utilizing client-generated UUIDs for message identification [openapi.yaml:85-86]().

**Entity Relationship Diagram**
This diagram maps the code-level interfaces (from `client.ts`) and schemas (from `openapi.yaml`) to their functional roles.

```mermaid
erDiagram
    "SubstackProfile" ||--o{ "SubstackPublicationUser" : "contains"
    "SubstackPublicationUser" ||--|| "PublicationSummary" : "references"
    "PublicationSummary" ||--o{ "SubstackDraft" : "owns"
    "SubstackDraft" ||--o{ "PostStats" : "generates"

    "SubstackProfile" {
        int id
        string handle
    }
    "SubstackPublicationUser" {
        int id
        string role
    }
    "SubstackDraft" {
        int id
        string draft_title
        string draft_body
    }
    "PostStats" {
        int open_rate
        int clicks
    }
```
Sources: [openapi.yaml:150-255](), [examples/typescript/client.ts:16-43]()

---

## Data Flow: Draft to Publication

The lifecycle of a post involves transitioning data through multiple schemas and hosts.

1.  **Discovery:** The client calls `GET /api/v1/user/profile/self` on the account host to retrieve the `SubstackProfile` and identify the `publicationUserId` for bylines [examples/typescript/client.ts:74-76]().
2.  **Creation:** A `POST /api/v1/drafts` request is sent to the publication-specific host (`{subdomain}.substack.com`). This creates a `SubstackDraft` [examples/typescript/client.ts:84-97]().
3.  **Persistence:** The draft is updated via `PUT /api/v1/drafts/{id}` using the same schema [examples/typescript/client.ts:99-113]().
4.  **Finalization:** The draft is converted to a published post via `PUT /api/v1/drafts/{id}/publish`. This action accepts a `send` boolean which determines if an email is dispatched to subscribers [examples/typescript/client.ts:129-141]().

**Implementation Detail: Client Schema Mapping**
The TypeScript client explicitly maps these OpenAPI schemas to internal interfaces to ensure type safety during the request lifecycle.

| TypeScript Interface | OpenAPI Schema Reference | Role |
| :--- | :--- | :--- |
| `SubstackProfile` | `#/components/schemas/UserProfileSelf` | Global identity [examples/typescript/client.ts:29-36]() |
| `SubstackPublicationUser` | `#/components/schemas/PublicationUser` | Role/Pub mapping [examples/typescript/client.ts:23-27]() |
| `SubstackDraft` | `#/components/schemas/Draft` | Content container [examples/typescript/client.ts:38-43]() |

Sources: [openapi.yaml:150-255](), [examples/typescript/client.ts:16-43](), [examples/typescript/client.ts:74-141]()

---

# Page: Generating Typed Clients from openapi.yaml

# Generating Typed Clients from openapi.yaml

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [openapi.yaml](openapi.yaml)

</details>



The `openapi.yaml` file serves as the machine-readable source of truth for the Substack API, documenting 125 operations and 51 schemas [openapi.yaml:5-10](). Because Substack's API is an undocumented internal interface, using a typed client generated from this specification ensures that request bodies (like the complex stringified JSON in `draft_body`) and response structures (like the 31-field `PostStats`) are handled correctly by your application's type system.

## Host Configuration and Subdomain Variable

The Substack API architecture is split across two host families. The OpenAPI spec models this using the `servers` array with a template variable for publication-specific requests [openapi.yaml:43-52]().

| Host Type | URL Template | Purpose |
| :--- | :--- | :--- |
| **Account Host** | `https://substack.com` | Global actions: Profile, Inbox, Settings, Search [openapi.yaml:44-45]() |
| **Publication Host** | `https://{subdomain}.substack.com` | Publication actions: Drafts, Posts, Subscribers, Stats [openapi.yaml:46-47]() |

### Data Flow: Server Selection

The following diagram illustrates how a generated client resolves the correct endpoint based on the operation's scope.

**Client Host Resolution Logic**
```mermaid
graph TD
    subgraph "Client Logic Space"
        A["Client Initialization"] --> B{"Operation Type?"}
        B -- "Account Scope" --> C["Set Base URL: substack.com"]
        B -- "Publication Scope" --> D["Set Base URL: {subdomain}.substack.com"]
        D --> E["Replace {subdomain} with User Value"]
    end

    subgraph "Code Entity Space (openapi.yaml)"
        C --> F["server[0]: Account Host"]
        E --> G["server[1]: Publication Host"]
        F --> H["/api/v1/user/profile/self"]
        G --> I["/api/v1/drafts"]
    end
```
Sources: [openapi.yaml:43-52](), [README.md:15-25]()

## Generation Commands

You can generate SDKs using the `openapi-generator-cli` or specialized tools like `openapi-typescript`.

### TypeScript (Type-only)
For projects that only need the TypeScript interfaces to use with a native `fetch` or `axios` wrapper, use `openapi-typescript`.
```bash
npx openapi-typescript openapi.yaml -o substack-types.ts
```
Sources: [README.md:64-66]()

### TypeScript (Full SDK with Axios)
To generate a full client class with method-per-endpoint mapping:
```bash
npx @openapitools/openapi-generator-cli generate \
  -i openapi.yaml \
  -g typescript-axios \
  -o ./sdk-ts
```
Sources: [README.md:68-69]()

### Python and Go
For backend integrations in other languages:
```bash
# Python
npx @openapitools/openapi-generator-cli generate -i openapi.yaml -g python -o ./sdk-py

# Go
npx @openapitools/openapi-generator-cli generate -i openapi.yaml -g go -o ./sdk-go
```
Sources: [README.md:71-75]()

## Implementation Details

### Security Schema
The generated clients will include a `cookieAuth` security scheme. This corresponds to the `connect.sid` cookie [openapi.yaml:108-116](). When using the generated SDK, you must manually inject the cookie into the client's configuration, as Substack does not support standard Bearer tokens.

### Key Data Structures
The following table maps critical API concepts to their OpenAPI schema definitions, which will appear as Classes/Interfaces in your generated code.

| Concept | OpenAPI Schema | Key Field |
| :--- | :--- | :--- |
| **User Identity** | `UserProfileSelf` | `publicationUsers` (array of managed pubs) [openapi.yaml:150-168]() |
| **Draft Content** | `Draft` | `draft_body` (Stringified ProseMirror) [openapi.yaml:218-221]() |
| **Publication** | `Publication` | `subdomain` (Required for Host Resolution) [openapi.yaml:195-201]() |
| **Post Analytics** | `PostStats` | 31 engagement fields [README.md:88-89]() |

### Handling Stringified JSON
A common pitfall in Substack API integration is the `draft_body` and `welcome_email_content` fields. Although they represent complex ProseMirror documents, the API expects them as **stringified JSON**, not nested objects [openapi.yaml:216-221]().

**ProseMirror Serialization Flow**
```mermaid
sequenceDiagram
    participant App as "Your Application"
    participant SDK as "Generated SDK"
    participant API as "Substack API"

    Note over App: Construct ProseMirror Object
    App->>App: JSON.stringify(bodyObj)
    Note right of App: Result is a String
    App->>SDK: createDraft({ draft_body: bodyStr })
    SDK->>API: POST /api/v1/drafts
    API-->>SDK: 200 OK (SubstackDraft)
    SDK-->>App: Return Object
```
Sources: [openapi.yaml:216-221](), [README.md:42-46]()

## Troubleshooting Generated Clients

1.  **403 Forbidden**: Ensure your `User-Agent` is set to a modern browser string (e.g., `Mozilla/5.0...`). Substack's WAF often blocks default library agents like `axios/1.x` or `Go-http-client/1.1` [README.md:122-123]().
2.  **Wrong Host**: If a request to `/api/v1/drafts` fails, verify that the `subdomain` variable was correctly applied to the base URL. Draft operations will fail if sent to `substack.com` [openapi.yaml:19-25]().
3.  **Validation Errors**: If the API returns a `FieldErrors` object, check the `param` and `msg` fields. Substack uses these to indicate missing required fields like `draft_bylines` [openapi.yaml:130-148]().

Sources: [openapi.yaml:13-25](), [openapi.yaml:130-148](), [README.md:122-123]()

---

# Page: Code Examples & Client Libraries

# Code Examples & Client Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/curl/01-validate-cookie.sh](examples/curl/01-validate-cookie.sh)
- [examples/curl/02-create-draft.sh](examples/curl/02-create-draft.sh)
- [examples/curl/03-publish-draft.sh](examples/curl/03-publish-draft.sh)
- [examples/typescript/client.ts](examples/typescript/client.ts)

</details>



This page provides an overview of the practical implementation examples included in the repository. These examples demonstrate how to interact with the Substack API using both raw shell scripts and a structured TypeScript client. The examples cover the core content lifecycle: authentication validation, draft creation, and publishing.

### Implementation Overview

The repository provides two primary ways to explore the API:
1.  **Shell Scripts**: Minimal `curl` scripts located in `examples/curl/` for quick testing and automation.
2.  **TypeScript Client**: A typed, class-based wrapper in `examples/typescript/` suitable for integration into Node.js applications.

The following diagram illustrates how these code entities map to the natural language concepts of the Substack API lifecycle.

**API Implementation Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Auth["Authentication"]
        Drafting["Content Drafting"]
        Publishing["Publishing & Delivery"]
    end

    subgraph "Code Entity Space"
        ValidateScript["01-validate-cookie.sh"]
        CreateScript["02-create-draft.sh"]
        PublishScript["03-publish-draft.sh"]
        
        TSClient["class Substack"]
        MeMethod["Substack.me()"]
        CreateMethod["Substack.createDraft()"]
        PublishMethod["Substack.publishDraft()"]
    end

    Auth --> ValidateScript
    Auth --> MeMethod
    Drafting --> CreateScript
    Drafting --> CreateMethod
    Publishing --> PublishScript
    Publishing --> PublishMethod

    TSClient -.-> MeMethod
    TSClient -.-> CreateMethod
    TSClient -.-> PublishMethod
```
Sources: [examples/curl/01-validate-cookie.sh:1-20](), [examples/curl/02-create-draft.sh:1-22](), [examples/curl/03-publish-draft.sh:1-22](), [examples/typescript/client.ts:45-142]()

---

## curl Example Scripts

The `examples/curl/` directory contains three drop-in shell scripts designed for immediate use. These scripts require the `COOKIE` environment variable (the `connect.sid` value) and utilize `jq` for parsing JSON responses.

*   **`01-validate-cookie.sh`**: Validates your session and extracts a list of publications where you have administrative or editorial roles [examples/curl/01-validate-cookie.sh:8-19]().
*   **`02-create-draft.sh`**: Demonstrates a `POST` request to the publication-specific subdomain to initialize a new newsletter draft [examples/curl/02-create-draft.sh:10-21]().
*   **`03-publish-draft.sh`**: Executes a `PUT` request to the publish endpoint. This script includes a safety interlock prompt because the action is irreversible once the `send: true` flag is passed [examples/curl/03-publish-draft.sh:11-21]().

For detailed usage and environment variable configuration, see [curl Example Scripts](#7.1).

**Sources:**
- [examples/curl/01-validate-cookie.sh:1-20]()
- [examples/curl/02-create-draft.sh:1-22]()
- [examples/curl/03-publish-draft.sh:1-22]()

---

## TypeScript Client

The `examples/typescript/client.ts` file provides a `Substack` class that encapsulates the logic for interacting with both global and publication-specific hosts. It is designed for Node 18+ environments using the built-in `fetch` API [examples/typescript/client.ts:1-14]().

### Core Logic
The client handles the complexities of the Substack "two-host" architecture by allowing the `host` to be specified per request in the internal `req<T>()` method [examples/typescript/client.ts:59-71](). It automatically injects the required `User-Agent` and `Cookie` headers into every call [examples/typescript/client.ts:50-57]().

### Key Methods
| Method | Description | Endpoint Path |
| :--- | :--- | :--- |
| `me()` | Fetches user profile and publications | `/api/v1/user/profile/self` |
| `listDrafts()` | Lists drafts for a specific subdomain | `/api/v1/drafts` |
| `createDraft()` | Creates a new newsletter draft | `/api/v1/drafts` |
| `updateDraft()` | Updates existing draft content | `/api/v1/drafts/{id}` |
| `deleteDraft()` | Removes a draft (idempotent) | `/api/v1/drafts/{id}` |
| `publishDraft()` | Finalizes and optionally emails a draft | `/api/v1/drafts/{id}/publish` |

For a deep dive into the interfaces and error handling logic, see [TypeScript Client (examples/typescript/client.ts)](#7.2).

**Data Flow: Client Request to API Host**
```mermaid
sequenceDiagram
    participant App as "Consumer Code"
    participant Client as "class Substack"
    participant API as "Substack API Host"

    App->>Client: createDraft(subdomain, opts)
    Client->>Client: headers()
    Note over Client: Injects connect.sid & User-Agent
    Client->>API: POST {subdomain}.substack.com/api/v1/drafts
    API-->>Client: 200 OK (SubstackDraft)
    Client-->>App: SubstackDraft object
```
Sources: [examples/typescript/client.ts:50-57](), [examples/typescript/client.ts:59-71](), [examples/typescript/client.ts:84-97]()

**Sources:**
- [examples/typescript/client.ts:16-43]() (Interfaces)
- [examples/typescript/client.ts:45-142]() (Class Definition)

---

# Page: curl Example Scripts

# curl Example Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/curl/01-validate-cookie.sh](examples/curl/01-validate-cookie.sh)
- [examples/curl/02-create-draft.sh](examples/curl/02-create-draft.sh)
- [examples/curl/03-publish-draft.sh](examples/curl/03-publish-draft.sh)

</details>



The `examples/curl/` directory contains three standalone shell scripts designed to demonstrate the core lifecycle of Substack content management: authentication validation, draft creation, and publication. These scripts serve as a reference implementation for raw HTTP interactions with the Substack API using standard Unix tools like `curl` and `jq`.

## Script Overview and Environment Variables

The scripts utilize environment variables for configuration to avoid hardcoding sensitive credentials or publication-specific identifiers. Each script employs a shell parameter expansion check to ensure required variables are present before execution [examples/curl/01-validate-cookie.sh:6-6](), [examples/curl/02-create-draft.sh:7-8](), [examples/curl/03-publish-draft.sh:7-9]().

| Variable | Description | Used In |
| :--- | :--- | :--- |
| `COOKIE` | The `connect.sid` value (usually prefixed with `s%3A`). | All Scripts |
| `SUBDOMAIN` | The unique slug for your publication (e.g., `myblog`). | 02, 03 |
| `DRAFT_ID` | The numeric ID of the draft to be published. | 03 |

### Global Request Requirements
Across all examples, two headers are mandatory for successful API interaction:
1.  **Cookie**: Both `connect.sid` and `substack.sid` are populated with the same session token to satisfy Substack's authentication middleware [examples/curl/01-validate-cookie.sh:9-9]().
2.  **User-Agent**: Set to `Mozilla/5.0` to bypass basic WAF (Web Application Firewall) filtering that blocks default curl identifiers [examples/curl/01-validate-cookie.sh:10-10]().

---

## 01-validate-cookie.sh: Identity Verification

This script targets the global `substack.com` host to verify the validity of the provided session cookie and extract the user's publication context.

### Implementation Details
The script performs a `GET` request to `/api/v1/user/profile/self` [examples/curl/01-validate-cookie.sh:11-11](). The response is piped into `jq` to transform the complex user object into a simplified summary of the user's handle, name, and associated publications [examples/curl/01-validate-cookie.sh:12-19]().

### Data Flow: Identity Discovery
The following diagram illustrates how the identity response is filtered to find the `subdomain` needed for subsequent scripts.

**Identity Extraction Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Identity"]
        Pubs["List of Newsletters"]
    end

    subgraph "Code Entity Space"
        Endpoint["GET /api/v1/user/profile/self"]
        JqFilter["jq .publicationUsers[]"]
        SubdomainField["subdomain"]
    end

    Endpoint -->|Returns JSON| JqFilter
    JqFilter -->|Extracts| User
    JqFilter -->|Extracts| SubdomainField
    SubdomainField -.->|Used as| Pubs
```
**Sources:** [examples/curl/01-validate-cookie.sh:8-19]()

---

## 02-create-draft.sh: Content Ingestion

This script demonstrates the "Two-Host Architecture" by targeting the publication-specific subdomain host (`{subdomain}.substack.com`) rather than the global host [examples/curl/02-create-draft.sh:20-20]().

### Implementation Details
The script sends a `POST` request to `/api/v1/drafts` with a JSON payload [examples/curl/02-create-draft.sh:10-20](). 
*   **draft_body**: In this simplified example, raw HTML is provided. Note that while the API accepts some HTML, complex formatting typically requires the ProseMirror JSON format [examples/curl/02-create-draft.sh:17-17]().
*   **type**: Explicitly set to `newsletter` [examples/curl/02-create-draft.sh:18-18]().

Upon success, the script returns the `id`, `slug`, and `draft_title`, which are necessary for the publishing step [examples/curl/02-create-draft.sh:21-21]().

**Sources:** [examples/curl/02-create-draft.sh:10-21]()

---

## 03-publish-draft.sh: Safety Interlock and Finalization

Publishing is a destructive and irreversible action (it triggers emails to subscribers). This script implements a manual safety interlock.

### Safety Interlock Mechanism
Before executing the `PUT` request, the script prints a warning and uses the `read` command to pause execution, requiring the user to press `Enter` to confirm [examples/curl/03-publish-draft.sh:11-13]().

### Publishing Logic
The script performs a `PUT` request to `/api/v1/drafts/{id}/publish` [examples/curl/03-publish-draft.sh:15-20]().
*   **send**: Set to `true` to trigger the actual email delivery [examples/curl/03-publish-draft.sh:19-19]().
*   **share_automatically**: Set to `false` to prevent automatic social media cross-posting [examples/curl/03-publish-draft.sh:19-19]().

### Data Flow: Draft to Post
The transition from a draft entity to a live post entity is captured in the response mapping.

**Draft Finalization Flow**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Draft["Draft Content"]
        LivePost["Live Post / Email"]
    end

    subgraph "Code Entity Space"
        DRAFT_ID["DRAFT_ID Variable"]
        PublishEndpoint["PUT /api/v1/drafts/{id}/publish"]
        PostResponse["jq { slug, post_date }"]
    end

    Draft --> DRAFT_ID
    DRAFT_ID --> PublishEndpoint
    PublishEndpoint --> PostResponse
    PostResponse --> LivePost
```
**Sources:** [examples/curl/03-publish-draft.sh:9-21]()

---

## Summary of Operations

| Script | Method | Host | Endpoint | Result |
| :--- | :--- | :--- | :--- | :--- |
| `01-validate-cookie.sh` | `GET` | `substack.com` | `/api/v1/user/profile/self` | Returns user handle and subdomains. |
| `02-create-draft.sh` | `POST` | `{subdomain}.substack.com` | `/api/v1/drafts` | Creates a draft; returns `id`. |
| `03-publish-draft.sh` | `PUT` | `{subdomain}.substack.com` | `/api/v1/drafts/{id}/publish` | Emails subscribers and goes live. |

**Sources:** [examples/curl/01-validate-cookie.sh:1-19](), [examples/curl/02-create-draft.sh:1-21](), [examples/curl/03-publish-draft.sh:1-21]()

---

# Page: TypeScript Client (examples/typescript/client.ts)

# TypeScript Client (examples/typescript/client.ts)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/typescript/client.ts](examples/typescript/client.ts)

</details>



The `Substack` class provides a minimal, typed wrapper around the Substack internal API. It is designed for Node.js 18+ environments using the built-in `fetch` API [examples/typescript/client.ts:1-4](). It handles the two-host architecture requirements, cookie-based authentication, and provides a generic request handler with standard error handling.

## The Substack Class

The `Substack` class is the primary entry point for programmatic interaction with the API.

### Constructor and Authentication
The constructor requires a valid session cookie string [examples/typescript/client.ts:46-48](). This cookie is used to populate both `connect.sid` and `substack.sid` in the request headers [examples/typescript/client.ts:52]().

### Request Orchestration
All public methods route through the private `req<T>()` method. This method centralizes logic for:
*   **Host Management**: Constructing URLs for either the global `substack.com` host or publication-specific subdomains [examples/typescript/client.ts:60]().
*   **Header Injection**: Automatically attaching the `User-Agent` (set to `Mozilla/5.0` to avoid WAF blocks), `Accept`, and `Content-Type` headers [examples/typescript/client.ts:50-57]().
*   **Error Handling**: Throwing detailed errors that include the HTTP method, path, status code, and the first 300 characters of the response body [examples/typescript/client.ts:65-68]().
*   **Response Parsing**: Handling `204 No Content` responses by returning `undefined` and parsing JSON for all other successful responses [examples/typescript/client.ts:69-70]().

### Data Flow: Request Execution
The following diagram illustrates how a method call (e.g., `listDrafts`) flows through the internal `req` and `headers` logic.

**Client Request Pipeline**
```mermaid
graph TD
    subgraph "Public API"
        A["listDrafts(subdomain, limit)"]
    end

    subgraph "Internal Logic [req<T>]"
        B["Construct URL: https://{subdomain}.substack.com/api/v1/drafts"]
        C["Call headers()"]
        D["fetch(url, init)"]
    end

    subgraph "Response Handling"
        E{"res.ok?"}
        F["res.status === 204?"]
        G["res.json()"]
        H["Throw Error with body snippet"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    E -- "No" --> H
    E -- "Yes" --> F
    F -- "Yes" --> I["return undefined"]
    F -- "No" --> G
```
Sources: [examples/typescript/client.ts:50-81]()

## Public Methods

The client implements the core content lifecycle, from identity discovery to publishing.

| Method | Endpoint | Purpose |
| :--- | :--- | :--- |
| `me()` | `GET /api/v1/user/profile/self` | Fetches the authenticated user's profile and their list of publications [examples/typescript/client.ts:74-76](). |
| `listDrafts()` | `GET /api/v1/drafts` | Retrieves drafts for a specific publication subdomain [examples/typescript/client.ts:79-81](). |
| `createDraft()` | `POST /api/v1/drafts` | Creates a new draft with `newsletter` type [examples/typescript/client.ts:84-97](). |
| `updateDraft()` | `PUT /api/v1/drafts/{id}` | Updates existing draft content while preserving the slug [examples/typescript/client.ts:100-113](). |
| `deleteDraft()` | `DELETE /api/v1/drafts/{id}` | Removes a draft. Includes idempotent handling for 404 errors [examples/typescript/client.ts:116-123](). |
| `publishDraft()`| `PUT /api/v1/drafts/{id}/publish` | Transitions a draft to a post. Can trigger email distribution [examples/typescript/client.ts:129-141](). |

### Idempotent Deletion
The `deleteDraft` method implements a safety check: if the server returns a `404 Not Found`, the method catches the error and returns successfully, assuming the draft is already deleted [examples/typescript/client.ts:120]().

### Publishing Safety
The `publishDraft` method accepts a `send` boolean in its options. Setting `send: true` (the default) triggers an irreversible email blast to subscribers [examples/typescript/client.ts:126-133]().

Sources: [examples/typescript/client.ts:73-142]()

## Data Models (Interfaces)

The client exports several TypeScript interfaces that map to Substack's internal JSON structures.

**Entity Mapping**
```mermaid
classDiagram
    class SubstackProfile {
        +number id
        +string name
        +string handle
        +SubstackPublicationUser[] publicationUsers
    }
    class SubstackPublicationUser {
        +SubstackPublication publication
        +string role
        +boolean is_primary
    }
    class SubstackPublication {
        +number id
        +string name
        +string subdomain
    }
    class SubstackDraft {
        +number id
        +string draft_title
        +string draft_subtitle
        +string slug
    }

    SubstackProfile "1" --* "many" SubstackPublicationUser : contains
    SubstackPublicationUser "1" --* "1" SubstackPublication : references
```

### Key Interfaces
*   **SubstackProfile**: Represents the global user account and acts as the entry point for finding publication subdomains via `publicationUsers` [examples/typescript/client.ts:29-36]().
*   **SubstackPublicationUser**: Links a user to a specific publication and defines their permissions via the `role` field (e.g., 'admin', 'editor') [examples/typescript/client.ts:23-27]().
*   **SubstackDraft**: Contains the metadata for a draft, including the `slug` used in the final URL [examples/typescript/client.ts:38-43]().

Sources: [examples/typescript/client.ts:16-43]()

---

# Page: AI Agent Skill (SKILL.md)

# AI Agent Skill (SKILL.md)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)

</details>



The `SKILL.md` file serves as a manifest and instruction set for Large Language Model (LLM) agents (such as Claude or GPT-4) to interact with the Substack API. Because Substack lacks a formal OAuth program, this skill defines the patterns required to use session-cookie authentication and the two-host architecture effectively while maintaining user safety.

## Purpose and Scope

The AI Agent Skill bridges the gap between natural language requests (e.g., "Post this to my Substack") and the technical requirements of the unofficial API. It provides a standardized set of trigger phrases, state requirements, and safety protocols to ensure agents do not perform irreversible actions—like emailing thousands of subscribers—without explicit intent.

For a detailed breakdown of the manifest structure, see [Skill Manifest Structure](#8.1).
For details on the safety protocols and error handling, see [Agent Safety Patterns](#8.2).

## Natural Language to API Mapping

The following diagram illustrates how an agent translates a user's natural language intent into specific code entities and API operations defined in the repository.

**Agent Intent Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
    A["'Post to Substack'"] --> B["'Create a draft'"]
    A --> C["'Publish issue'"]
    end

    subgraph "Agent Skill Logic (SKILL.md)"
    B --> D["Validate Cookie"]
    D --> E["Discover Subdomain"]
    E --> F["POST /api/v1/drafts"]
    C --> G["Draft-and-Confirm Flow"]
    G --> H["PUT /api/v1/drafts/{id}/publish"]
    end

    subgraph "Code Entity Space"
    F --> I["examples/typescript/client.ts: createDraft()"]
    H --> J["examples/typescript/client.ts: publishDraft()"]
    D --> K["GET /api/v1/user/profile/self"]
    end
```
Sources: [SKILL.md:12-21](), [SKILL.md:43-96](), [examples/typescript/client.ts:60-105]()

## Core Requirements

To operate, an agent requires two specific pieces of state which must be retrieved from the user or discovered via the API:
1.  **Session Cookie**: The `connect.sid` (or `substack.sid`) value [SKILL.md:26-27]().
2.  **Publication Subdomain**: The unique identifier for the specific publication (e.g., `yournewsletter`) [SKILL.md:28-29]().

Agents are instructed to use a `User-Agent` of `Mozilla/5.0` to avoid 403 Forbidden errors triggered by Substack's WAF against default library headers [SKILL.md:38-41]().

## Operation Lifecycle

The skill defines five core operations that cover the majority of agent use cases.

| Operation | Method | Endpoint | Purpose |
| :--- | :--- | :--- | :--- |
| **Validate** | `GET` | `substack.com/api/v1/user/profile/self` | Verify cookie and list publications [SKILL.md:45-55](). |
| **Create** | `POST` | `{subdomain}.substack.com/api/v1/drafts` | Initialize a new draft issue [SKILL.md:56-72](). |
| **Update** | `PUT` | `{subdomain}.substack.com/api/v1/drafts/{id}` | Modify content of an existing draft [SKILL.md:73-84](). |
| **Publish** | `PUT` | `{subdomain}.substack.com/api/v1/drafts/{id}/publish` | **Irreversible:** Send email to subscribers [SKILL.md:85-96](). |
| **Delete** | `DELETE` | `{subdomain}.substack.com/api/v1/drafts/{id}` | Remove a draft [SKILL.md:97-103](). |

## System Constraints and Safety

The skill enforces strict "Hard Rules" to protect user data and publication integrity:
*   **Secret Handling**: Cookies must never be logged or echoed back to the user [SKILL.md:137-138]().
*   **Draft-and-Confirm**: Agents must create a draft and provide a preview URL (`https://{sub}.substack.com/publish/post/{id}`) before requesting final confirmation to publish [SKILL.md:107-115]().
*   **Rate Limiting**: Sustained requests must stay below 1 request per second [SKILL.md:143-144]().
*   **The tvOnly Trap**: Specific endpoints (like `/api/v1/subscriptions`) require the `?tvOnly=false` query parameter to avoid a 400 Bad Request [SKILL.md:146-148]().

**Agent Safety and State Flow**
```mermaid
flowchart TD
    Start["User Request"] --> Auth["Check connect.sid"]
    Auth --> Discovery["GET /api/v1/user/profile/self"]
    Discovery --> Draft["POST /api/v1/drafts"]
    Draft --> UI["Display Draft URL to User"]
    UI --> Confirm{User Confirms?}
    Confirm -- "Yes" --> Publish["PUT /api/v1/drafts/{id}/publish"]
    Confirm -- "No" --> End["End Session"]
    
    subgraph "Error Handling Logic"
    E401["401 Unauthorized"] --> ReAuth["Prompt for New Cookie"]
    E429["429 Rate Limit"] --> Wait["Back off 5s"]
    E400["400 tvOnly Trap"] --> Fix["Append ?tvOnly=false"]
    end
```
Sources: [SKILL.md:105-134](), [SKILL.md:146-163]()

## Sub-pages

### 8.1 [Skill Manifest Structure](#8.1)
Detailed documentation of the YAML front-matter, trigger phrases, and the canonical request shape used by LLMs to parse and execute the skill.

### 8.2 [Agent Safety Patterns](#8.2)
Deep dive into the safety constraints, including the draft-and-confirm flow, update-or-create fallback logic, and the error mapping table for status codes 401, 403, and 429.

---

# Page: Skill Manifest Structure

# Skill Manifest Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)

</details>



The Skill Manifest, defined in `SKILL.md`, serves as the machine-readable and human-instructional bridge that allows LLM agents (like Claude) to interface with the Substack unofficial API. It translates raw HTTP endpoints into high-level "skills" by defining triggers, state requirements, and safety-critical execution patterns.

## Manifest Metadata & Triggers

The manifest uses YAML front-matter to define the skill's identity and purpose for LLM orchestration frameworks. This metadata allows an agent to determine when the Substack API toolset should be "activated" based on user intent.

| Field | Value / Purpose |
| :--- | :--- |
| `name` | `substack-api` [SKILL.md:2-2]() |
| `description` | Defines the skill as a way to read posts, create drafts, and manage publications via cookie-auth. [SKILL.md:3-3]() |
| `Trigger Phrases` | Natural language prompts such as "post to Substack", "import subscribers", or "read my posts". [SKILL.md:14-21]() |

**Sources:**
- [SKILL.md:1-21]()

## State Requirements & Discovery

Before an agent can execute any command, it must satisfy two mandatory state requirements. The manifest instructs the agent to proactively seek these if they are missing from the context.

1.  **Session Cookie:** The `connect.sid` (or `substack.sid`) value. This is the sole authentication mechanism. [SKILL.md:26-27]()
2.  **Publication Subdomain:** The specific identifier for the publication (e.g., `yournewsletter`). [SKILL.md:28-29]()

### Discovery Flow
If the subdomain is unknown, the manifest directs the agent to use the global identity endpoint to discover available publications.

**Natural Language to Code Entity Mapping: Identity Discovery**

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Who am I?'"]
        B["'Which publications do I own?'"]
    end

    subgraph "Code Entity Space (substack.com)"
        C["GET /api/v1/user/profile/self"]
        D["JSON Response: publicationUsers[]"]
        E["Field: is_primary"]
        F["Field: role (admin/editor)"]
    end

    A --> C
    B --> C
    C --> D
    D --> E
    D --> F
```

**Sources:**
- [SKILL.md:24-32]()
- [SKILL.md:47-55]()
- [SKILL.md:127-134]()

## Canonical Request Shape

To bypass Substack's WAF (Web Application Firewall), the manifest enforces a specific header structure for every request made by the agent.

*   **Cookie Header:** Must contain the `connect.sid` or `substack.sid`. [SKILL.md:37-37]()
*   **User-Agent Header:** Must be set to `Mozilla/5.0`. Using default library strings (like `node-fetch` or `python-requests`) results in a `403 Forbidden` error. [SKILL.md:38-41]()

**Sources:**
- [SKILL.md:34-41]()

## Core Operations

The manifest narrows the 129+ available endpoints down to five core operations that agents use for 90% of workflows.

| Operation | Method | Endpoint Pattern | Key Logic |
| :--- | :--- | :--- | :--- |
| **Validate** | `GET` | `substack.com/api/v1/user/profile/self` | Confirms cookie validity and retrieves pub list. [SKILL.md:47-49]() |
| **Create Draft** | `POST` | `{subdomain}.substack.com/api/v1/drafts` | Accepts `draft_body` as HTML; returns `id`. [SKILL.md:58-68]() |
| **Update Draft** | `PUT` | `{subdomain}.substack.com/api/v1/drafts/{id}` | Replaces content while preserving the slug. [SKILL.md:75-80]() |
| **Publish** | `PUT` | `{subdomain}.substack.com/api/v1/drafts/{id}/publish` | Destructive/Irreversible action. [SKILL.md:87-95]() |
| **Delete** | `DELETE`| `{subdomain}.substack.com/api/v1/drafts/{id}` | Idempotent removal of drafts. [SKILL.md:99-103]() |

**Sources:**
- [SKILL.md:43-104]()

## Data Flow: Content Lifecycle

The following diagram bridges the agent's intent to the specific code entities and host routing required for the content lifecycle.

**Natural Language to Code Entity Mapping: Content Lifecycle**

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["'Write a new post about...'"]
        NL2["'Fix the typo in that draft'"]
        NL3["'Send it to my subscribers'"]
    end

    subgraph "Code Entity Space ({subdomain}.substack.com)"
        CE1["POST /api/v1/drafts"]
        CE2["PUT /api/v1/drafts/{id}"]
        CE3["PUT /api/v1/drafts/{id}/publish"]
        
        subgraph "Required Body Fields"
            F1["draft_body (HTML)"]
            F2["draft_title"]
            F3["send: true"]
        end
    end

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
    CE1 --> F1
    CE1 --> F2
    CE3 --> F3
```

**Sources:**
- [SKILL.md:58-95]()
- [SKILL.md:150-151]()

## Safety & Execution Rules

The manifest defines "Hard Rules" to ensure the agent operates within the security and rate-limiting constraints of the Substack platform.

*   **The 400/tvOnly Trap:** Specific endpoints (like subscriptions) require the `?tvOnly=false` query parameter, or the server returns a 400 error. [SKILL.md:146-148]()
*   **Host Consistency:** Operations related to drafts must use the publication's subdomain. Using the global `substack.com` host for these will return a 404. [SKILL.md:150-151]()
*   **Rate Limiting:** Agents must maintain a cadence of `< 1 request/second` and implement a 5-second backoff upon receiving a `429 Too Many Requests` status. [SKILL.md:143-144](), [SKILL.md:162-162]()
*   **Secret Handling:** The `connect.sid` must never be logged or echoed back to the user. [SKILL.md:137-138]()

**Sources:**
- [SKILL.md:135-163]()

---

# Page: Agent Safety Patterns

# Agent Safety Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)

</details>



The Substack API is an unofficial, reverse-engineered interface. Because it lacks official API keys and granular OAuth scopes, AI agents driving this API must adhere to strict safety patterns to protect user data and prevent accidental, irreversible actions (like emailing thousands of subscribers). This page documents the specific safety constraints and implementation patterns required for any agentic integration.

## Draft-and-Confirm Flow

The most critical safety pattern is the **Draft-and-Confirm** flow. AI agents are prohibited from moving directly from a user request to a live email broadcast. Instead, the process is split into two distinct stages: a reversible "Stage 1" (Drafting) and an irreversible "Stage 2" (Publishing).

### Implementation Logic

1.  **Draft Creation**: The agent calls `POST /api/v1/drafts` to create a new entry [SKILL.md:58-68]().
2.  **User Verification**: The agent provides the user with a direct link to the Substack dashboard for that specific draft (`https://{subdomain}.substack.com/publish/post/{id}`) [SKILL.md:111-111]().
3.  **Explicit Consent**: The agent must wait for an explicit "send it" or "publish now" command in a subsequent turn before proceeding [SKILL.md:112-113]().
4.  **Final Execution**: Only after confirmation does the agent call the publish endpoint [SKILL.md:87-95]().

### Data Flow: Draft-and-Confirm

The following diagram illustrates the transition from the Natural Language Space to the Code Entity Space during a publishing lifecycle.

**Publishing Safety Interlock**
```mermaid
sequenceDiagram
    participant U as User (Natural Language)
    participant A as AI Agent (Logic)
    participant S as Substack API (Code Entities)

    U->>A: "Write a post about AI safety"
    A->>S: POST /api/v1/drafts [SKILL.md:58]
    S-->>A: returns {id: "123", slug: "ai-safety"}
    A->>U: "Draft created. Review here: substack.com/publish/post/123. Ready to send?"
    
    Note over U,A: Agent waits for explicit confirmation
    
    U->>A: "Yes, send it now"
    A->>S: PUT /api/v1/drafts/123/publish {send: true} [SKILL.md:88]
    S-->>A: 200 OK (Email Sent)
    A->>U: "Post published and emailed to subscribers."
```
**Sources:** [SKILL.md:58-68](), [SKILL.md:87-95](), [SKILL.md:107-115]()

---

## Secret Handling & Cookie Security

Since the API uses session cookies (`connect.sid` or `substack.sid`) which provide full account access, agents must treat these values as high-security secrets [SKILL.md:26-27]().

### Hard Rules for Secret Handling
*   **No Logging**: Agents must never log the cookie value to standard output or logging services [SKILL.md:137-138]().
*   **No Echoing**: The agent must never repeat the cookie value back to the user in the chat interface [SKILL.md:137-138]().
*   **Error Masking**: If an API call fails, the agent must strip the `Cookie` header or any sensitive identifiers from the error message displayed to the user [SKILL.md:138-138]().
*   **Storage**: Cookies should never be stored in plaintext configuration files; a dedicated secrets manager is required [SKILL.md:176-176]().

**Sources:** [SKILL.md:137-138](), [SKILL.md:176-176]()

---

## Update-or-Create Fallback Pattern

To ensure idempotency and prevent the creation of duplicate drafts when a user asks to "update" content, agents follow the **Update-or-Create** pattern. This pattern uses the HTTP `404 Not Found` response as a signal to transition from an update attempt to a creation event.

### Logical Flow
1.  The agent first attempts a `PUT` request to an existing draft ID [SKILL.md:76-80]().
2.  If the server returns `404` (indicating the draft was deleted or the ID is invalid), the agent catches the error and falls back to a `POST` request to create a fresh draft [SKILL.md:120-125]().

**Entity Mapping: Idempotent Draft Management**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["'Update my newsletter draft'"]
    end

    subgraph "Code Entity Space"
        Check{{"Has existing_draft_id?"}}
        PutOp["PUT /api/v1/drafts/{id}"]
        PostOp["POST /api/v1/drafts"]
        Error404["404 Not Found"]
    end

    Input --> Check
    Check -- "Yes" --> PutOp
    Check -- "No" --> PostOp
    PutOp -- "Error" --> Error404
    Error404 --> PostOp
    PostOp --> Success["Draft Synchronized"]
    PutOp -- "Success" --> Success
```
**Sources:** [SKILL.md:76-83](), [SKILL.md:120-125]()

---

## Rate Limiting and Backoff

Substack's WAF (Web Application Firewall) is sensitive to high-frequency requests. Agents must implement a self-imposed rate limit and a specific backoff strategy for `429 Too Many Requests` errors.

### Constraints
| Constraint | Value | Rationale |
| :--- | :--- | :--- |
| **Sustained Rate** | < 1 req/sec | Avoids triggering automated IP blocks [SKILL.md:143-143](). |
| **Bulk Delay** | 1000ms sleep | Required between iterative calls (e.g., deleting multiple drafts) [SKILL.md:144-144](). |
| **429 Strategy** | 5s Backoff | If a 429 is encountered, wait 5 seconds and retry exactly once [SKILL.md:162-162](). |
| **Failure Threshold** | 2 Consecutive 429s | If the retry also fails, the agent must cease operations and notify the user [SKILL.md:162-162](). |

**Sources:** [SKILL.md:143-144](), [SKILL.md:162-162]()

---

## Destructive Action Handling

Actions that result in data loss or permanent communication are treated with elevated caution.

### Irreversible: Publishing
`PUT /api/v1/drafts/{id}/publish` with `send: true` is considered a "destructive" action because sent emails cannot be recalled [SKILL.md:140-141](). Agents must never trigger this based on inference; it requires a direct affirmative from the user [SKILL.md:115-115]().

### Reversible: Deletion
`DELETE /api/v1/drafts/{id}` is technically destructive but carries lower risk than publishing. Agents should implement idempotent deletion: if a `DELETE` returns a `404`, the agent should treat it as a success (204) because the desired end-state (the draft no longer existing) has been achieved [SKILL.md:103-103]().

**Sources:** [SKILL.md:88-95](), [SKILL.md:103-103](), [SKILL.md:140-141]()

---

# Page: Contributing & Project Info

# Contributing & Project Info

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This section outlines the standards for expanding the Substack Unofficial API Reference, the methodology used to capture its 129 verified endpoints, and the legal/community context of the project. As an unofficial community effort, this repository relies on empirical observation and collective contributions to maintain accuracy as Substack's internal API evolves.

## Contributing New Endpoints

Contributions are the primary way this reference stays current. When adding a new endpoint, contributors must follow a specific schema to ensure the data is actionable for both human developers and AI agents.

The project uses a verification taxonomy to track the reliability of each entry:
*   ✅ **Verified**: Personally tested against the live API [README.md:118-118]().
*   🟡 **Reported**: Documented by third parties but not yet re-tested in this repo [README.md:119-119]().
*   ❓ **Inferred**: Pattern-matched from existing endpoints; no successful call observed yet [README.md:120-120]().
*   ❌ **Dead**: Confirmed 404/Removed [README.md:121-121]().

For a detailed step-by-step on capturing write-side body shapes and the PR format, see [Contributing New Endpoints](#9.1).

### Capture Methodology
The repository was built using a multi-layered capture stack to overcome the limitations of passive observation:
1.  **Passive Probing**: Using `curl` and empirical-error field discovery (sending invalid payloads to trigger descriptive error messages) [README.md:132-132]().
2.  **Headless Automation**: Using Playwright to drive Chromium through the admin SPA [README.md:133-133]().
3.  **Monkey-patching**: Using a Chrome extension to intercept `window.fetch` and `XMLHttpRequest` to capture write-side bodies that occur during React-driven page reloads [README.md:134-134]().

### Workflow: From Discovery to Specification

The following diagram illustrates how a raw network request discovered in a browser is transformed into a structured entity within this codebase.

**Endpoint Ingestion Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space (Observation)"
        A["Browser DevTools / Network Tab"] -- "Copy as cURL" --> B["Manual Verification"]
        B -- "Identify Required Fields" --> C["Draft Documentation"]
    end

    subgraph "Code Entity Space (Repository)"
        C -- "Add to" --> D["ENDPOINTS.md"]
        D -- "Formalize Schema" --> E["openapi.yaml"]
        E -- "Update Skill" --> F["SKILL.md"]
        E -- "Generate Types" --> G["examples/typescript/client.ts"]
    end

    style A stroke-dasharray: 5 5
    style B stroke-dasharray: 5 5
```
Sources: [README.md:51-59](), [README.md:130-135]()

## License & Project Info

The Substack API Reference is an open-source project maintained by Anthony David Adams and the EarthPilot.ai Lab.

*   **License**: MIT License [LICENSE:1-22]().
*   **Copyright**: © 2026 Anthony David Adams [LICENSE:3-3]().
*   **Status**: Unofficial. Not supported or endorsed by Substack [README.md:12-12]().

### Community Ecosystem
This project serves as the "canonical endpoint reference" intended to support and unify various community-driven clients [README.md:27-27]().

| Project | Language | Focus |
| :--- | :--- | :--- |
| **NHagar/substack_api** | Python | Read-focused access |
| **ma2za/python-substack** | Python | Full CRUD operations |
| **jakub-k-slys/substack-api** | TypeScript | Archived reference |
| **JPres-Projects/Substack-API** | Python | Draft and Publish workflows |

For more details on licensing and links to these projects, see [License & Related Projects](#9.2).

### Project Structure Overview

The repository is organized to serve both documentation and integration needs.

**Repository Architecture**
```mermaid
graph LR
    subgraph "Documentation Root"
        R["README.md"] --> E["ENDPOINTS.md"]
        R --> A["AUTH.md"]
    end

    subgraph "Machine-Readable Specs"
        O["openapi.yaml"] --> S["SKILL.md (AI Agent SDK)"]
    end

    subgraph "Implementation Examples"
        EX["examples/"] --> C["curl/ (Shell Scripts)"]
        EX --> T["typescript/ (Typed Client)"]
    end

    E -. "Informs" .-> O
    T -. "Consumes" .-> O
```
Sources: [README.md:51-59](), [README.md:128-135]()

Sources: [README.md:1-27](), [LICENSE:1-22]()

---

# Page: Contributing New Endpoints

# Contributing New Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page serves as the technical guide for expanding the Substack Unofficial API Reference. Because this API is undocumented and internal to Substack, we rely on a community-driven capture methodology to maintain the [ENDPOINTS.md]() and [openapi.yaml]() files.

## Contribution Workflow

The repository follows a strict verification taxonomy to ensure data quality. When contributing a new endpoint, you must categorize it according to its testing status [README.md:114-123]().

### Verification Status Taxonomy
| Status | Symbol | Description |
| :--- | :---: | :--- |
| **Verified** | ✅ | Personally tested against the live API with a successful response. |
| **Reported** | 🟡 | Documented by another client or blog post, but not independently re-tested in this repo. |
| **Inferred** | ❓ | Pattern-matched from related endpoints (e.g., guessing a `DELETE` exists for a known `POST`). |
| **Gated** | 🔒 | Returns 403 from plain `curl` due to WAF/Referer checks, but works in-browser. |
| **Dead** | ❌ | Confirmed 404/removed by Substack; documented to prevent future re-discovery. |

Sources: [README.md:114-124]()

---

## The DevTools Capture Playbook

Most write-side endpoints (POST/PUT/DELETE) are discovered by "driving" the Substack web interface while monitoring network traffic.

### 1. Capturing the Request
1. Open Chrome DevTools to the **Network** tab.
2. Filter by `Fetch/XHR`.
3. Perform the action in the Substack dashboard (e.g., toggle a setting, save a draft).
4. Right-click the relevant request and select **Copy > Copy as cURL**.

### 2. Stripping to Minimum Headers
Substack's web app sends dozens of headers (e.g., `x-xsrf-token`, `sec-ch-ua`). For the API reference, we strip these down to the functional minimum required for a successful `curl` call:
*   `Cookie`: Must contain `connect.sid` and `substack.sid` [README.md:38-39]().
*   `Content-Type`: Usually `application/json`.
*   `User-Agent`: Must mimic a real browser (e.g., `Mozilla/5.0...`) to avoid 403 blocks [README.md:12-13]().

### 3. Identifying the Host
Determine if the endpoint belongs to the global account host or a publication-specific subdomain [README.md:18-18]().
*   **Global:** `https://substack.com/api/v1/...`
*   **Publication:** `https://{subdomain}.substack.com/api/v1/...`

Sources: [README.md:18-18](), [README.md:38-39](), [README.md:128-135]()

---

## Empirical-Error Field Discovery

When a captured request body is complex, or when an endpoint is "Inferred" (❓), we use **Empirical-Error Discovery** to map the schema. Substack's backend often returns descriptive error messages when required fields are missing or malformed.

### Discovery Logic Flow

Title: Empirical-Error Discovery Process
```mermaid
graph TD
    "START"["Start Discovery"] --> "SEND_EMPTY"["POST empty JSON {} to Endpoint"]
    "SEND_EMPTY" --> "RCV_400"["Receive 400 Bad Request"]
    "RCV_400" --> "CHECK_MSG"{"Does error message name a field?"}
    "CHECK_MSG" -- "Yes" --> "ADD_FIELD"["Add field to JSON with dummy value"]
    "ADD_FIELD" --> "SEND_EMPTY"
    "CHECK_MSG" -- "No" --> "TRY_TYPES"{"Is field type rejected?"}
    "TRY_TYPES" -- "Yes (e.g. expected ISO8601)" --> "LOG_TYPE"["Document field type in ENDPOINTS.md"]
    "LOG_TYPE" --> "SUCCESS"["✅ Verified Endpoint Schema"]
    "TRY_TYPES" -- "No" --> "MANUAL"["Manual Capture via Playwright/Extension"]
```

Sources: [README.md:132-133]()

---

## Data Flow: From Capture to Specification

New endpoints must be added to both the human-readable [ENDPOINTS.md]() and the machine-readable [openapi.yaml]().

Title: Contribution Entity Mapping
```mermaid
graph LR
    subgraph "Capture Space"
        "CURL"["curl command"]
        "DEVTOOLS"["Chrome Network Tab"]
    end

    subgraph "Code Entity Space"
        "ENDPOINTS_MD"["ENDPOINTS.md"]
        "OPENAPI_YAML"["openapi.yaml"]
        "TS_CLIENT"["examples/typescript/client.ts"]
    end

    "DEVTOOLS" -- "Extract JSON Body" --> "ENDPOINTS_MD"
    "CURL" -- "Verify Status Code" --> "ENDPOINTS_MD"
    "ENDPOINTS_MD" -- "Define Schema/Operation" --> "OPENAPI_YAML"
    "OPENAPI_YAML" -- "Implement Method" --> "TS_CLIENT"
```

### Required Fields for PRs
Every new endpoint entry in a Pull Request must include:
1.  **Method & Path**: e.g., `POST /api/v1/drafts`.
2.  **Host Type**: Global or Subdomain.
3.  **Verification Status**: (✅, 🟡, ❓, 🔒, or ❌).
4.  **Request Body**: A sample JSON object (for POST/PUT).
5.  **Response Shape**: A sample JSON response, ideally piped through `jq`.
6.  **Notes**: Any specific quirks (e.g., "Requires Referer header" or "Triggered via Zync").

Sources: [README.md:53-58](), [README.md:114-124]()

---

## Implementation Checklist

When implementing the new endpoint in the [examples/typescript/client.ts]() file, ensure the following:

1.  **Generic Request Handler**: Use the `req<T>()` method which handles authentication headers and JSON parsing [README.md:58-58]().
2.  **Type Safety**: Define a TypeScript interface for the response and add it to the `openapi.yaml` components/schemas section [README.md:54-54]().
3.  **Subdomain Handling**: If the endpoint is publication-specific, the method must utilize the `subdomain` variable configured in the client constructor [README.md:78-79]().

Sources: [README.md:54-58](), [README.md:78-79]()

---

# Page: License & Related Projects

# License & Related Projects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This page provides details regarding the legal licensing of the Substack Unofficial API Reference repository and a directory of related community projects that implement clients for the Substack internal API.

## License

The Substack API Reference is licensed under the **MIT License** [LICENSE:1-1]() and is copyrighted by **Anthony David Adams** (2026) [LICENSE:3-3](). This project is a product of the **EarthPilot.ai Lab**.

### MIT License Summary

The license permits the following:
*   **Commercial Use**: You may use the reference and its artifacts (like `openapi.yaml`) for commercial purposes.
*   **Modification**: You may modify the documentation, schemas, and example code.
*   **Distribution**: You may distribute the software and documentation.
*   **Private Use**: You may use the materials for private internal projects.

The only requirement is that the copyright notice and permission notice must be included in all copies or substantial portions of the Software [LICENSE:12-13]().

### Warranty Disclaimer
The software and documentation are provided "as is", without warranty of any kind [LICENSE:15-16](). As this project documents an undocumented internal API, the authors are not liable for any changes Substack makes to their infrastructure that may break implementations based on this reference [README.md:12-12]().

**Sources:**
* [LICENSE:1-21]()
* [README.md:1-12]()

---

## Related Community Projects

While this repository serves as a **canonical endpoint reference** [README.md:27-27](), several community-driven libraries provide language-specific implementations. These projects were instrumental in the early stages of mapping the Substack API surface.

### Client Library Ecosystem

| Project | Language | Primary Focus | Status |
| :--- | :--- | :--- | :--- |
| `NHagar/substack_api` | Python | Read-focused (Posts, Stats) | Active |
| `ma2za/python-substack` | Python | Full CRUD (Drafts, Pubs, Users) | Active |
| `jakub-k-slys/substack-api` | TypeScript | General API access | Archived |
| `JPres-Projects/Substack-API` | Python | Content Lifecycle (Draft + Publish) | Active |

### Mapping Community Efforts to Code Entities

The following diagram illustrates how different community projects map to the functional domains documented in this reference.

**Community Project Functional Mapping**

```mermaid
graph TD
    subgraph "Natural Language Space"
        R["Read Operations"]
        W["Write Operations"]
        C["Content Lifecycle"]
    end

    subgraph "Code Entity Space (Community Projects)"
        NH["NHagar/substack_api"]
        MZ["ma2za/python-substack"]
        JP["JPres-Projects/Substack-API"]
        JS["jakub-k-slys/substack-api"]
    end

    NH -->|Focus| R
    MZ -->|Focus| R
    MZ -->|Focus| W
    JP -->|Focus| C
    JS -->|Focus| R
    
    style JS stroke-dasharray: 5 5
```

**Sources:**
* [README.md:20-25]()

---

## Project Context & Relationship

This repository aims to bridge the gap between these disparate implementations by providing a single machine-readable source of truth in the form of an OpenAPI 3.1 specification [README.md:8-8]().

### Architecture Reference Flow

The following diagram shows how the reference materials in this repository relate to the community projects and the ultimate target: the Substack Internal API.

**Reference Implementation Data Flow**

```mermaid
graph LR
    subgraph "This Repository"
        O["openapi.yaml"]
        E["ENDPOINTS.md"]
        S["SKILL.md"]
    end

    subgraph "Community Clients"
        PC["Python Clients"]
        TC["TypeScript Clients"]
    end

    subgraph "Substack Infrastructure"
        GA["substack.com/api/v1"]
        PA["{subdomain}.substack.com/api/v1"]
    end

    O -.->|SDK Generation| PC
    O -.->|SDK Generation| TC
    E -->|Manual Implementation| PC
    E -->|Manual Implementation| TC
    S -->|AI Orchestration| GA
    S -->|AI Orchestration| PA
    PC -->|HTTPS Requests| GA
    PC -->|HTTPS Requests| PA
    TC -->|HTTPS Requests| GA
    TC -->|HTTPS Requests| PA
```

### Usage for Client Maintainers
Maintainers of the projects listed above are encouraged to use the `openapi.yaml` file to:
1.  **Validate** existing function signatures against verified parameter names [README.md:53-54]().
2.  **Expand** coverage to include write-side operations like `PUT /publication_settings` or `POST /audio/upload` [README.md:94-103]().
3.  **Implement** typed interfaces for complex objects like `PostStats` (31 fields) or `SubstackDraft` [README.md:88-88]().

**Sources:**
* [README.md:27-28]()
* [README.md:53-60]()
* [README.md:78-78]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AUTH.md](AUTH.md)
- [ENDPOINTS.md](ENDPOINTS.md)
- [README.md](README.md)
- [SKILL.md](SKILL.md)
- [examples/typescript/client.ts](examples/typescript/client.ts)
- [openapi.yaml](openapi.yaml)

</details>



This page provides definitions for codebase-specific terms, domain concepts, and technical jargon used throughout the Substack Unofficial API Reference. It serves as a technical onboarding guide for engineers interacting with Substack's internal JSON API.

## Core Concepts

### Two-Host Architecture
Substack's API is split across two distinct host families. Requests must be routed to the correct host based on the data scope.
*   **Account Host (`substack.com`)**: Handles global user state, identity, and cross-publication discovery [ENDPOINTS.md:9-10]().
*   **Publication Host (`{subdomain}.substack.com`)**: Handles content creation, publication settings, and subscriber management specific to a newsletter [ENDPOINTS.md:11]().

### Verification Taxonomy
The project uses a specific status set to denote the reliability of endpoint documentation [ENDPOINTS.md:3-7]():
*   ✅ **Verified**: Tested against the live API in 2026.
*   🟡 **Reported**: Documented by third parties but not personally re-tested.
*   ❓ **Inferred**: Pattern-guessed; no successful call observed.
*   🔒 **Gated**: Returns 403 via standard tools (curl) but works in-browser.
*   ❌ **Dead**: Confirmed 404 to prevent future wasted effort.

### ProseMirror Document Model
Substack uses the ProseMirror (often implemented via TipTap) schema for all rich-text fields like `draft_body` and `welcome_email_content`. This is represented as a stringified JSON object rather than raw HTML in many internal structures [openapi.yaml:219-221]().

**Sources:** [ENDPOINTS.md:1-13](), [openapi.yaml:13-26]()

---

## Technical Terms & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **`connect.sid`** | The primary Express-style signed session cookie used for authentication. | [AUTH.md:11-12]() |
| **`publicationUserId`** | A unique identifier for a user's relationship to a specific publication; required for `draft_bylines`. | [ENDPOINTS.md:47-49]() |
| **`tvOnly` Trap** | A mandatory query parameter (`?tvOnly=false`) required by certain subscription endpoints to avoid a 400 error. | [ENDPOINTS.md:58-59]() |
| **`draft_bylines`** | A required array in the draft creation payload that attributes the post to a specific user. | [ENDPOINTS.md:173-178]() |
| **Zync JWT** | A short-lived JSON Web Token (`aud: zync`) used to authenticate websocket connections for realtime features. | [ENDPOINTS.md:95-100]() |
| **`s%3A` Prefix** | The URL-encoded signature prefix found in Substack's session cookies. | [AUTH.md:20-22]() |

**Sources:** [AUTH.md:11-22](), [ENDPOINTS.md:47-100](), [SKILL.md:146-149]()

---

## Data Flow & System Mapping

The following diagrams bridge the gap between natural language concepts and the specific entities found in the codebase.

### Identity and Publication Discovery
This diagram illustrates how an engineer uses the global `substack.com` host to discover the necessary IDs for publication-scoped actions.

```mermaid
graph TD
  subgraph "Global Host: substack.com"
    A["User Cookie"] --> B["GET /api/v1/user/profile/self"]
    B --> C["UserProfileSelf Object"]
  end

  subgraph "Code Entities (openapi.yaml)"
    C --> D["PublicationUser"]
    D --> E["id (publicationUserId)"]
    D --> F["publication.subdomain"]
  end

  subgraph "Publication Host: {subdomain}.substack.com"
    E --> G["POST /api/v1/drafts"]
    F --> G
    G --> H["draft_bylines: [{ publicationUserId }]"]
  end

  style B stroke-width:2px
  style G stroke-width:2px
```
**Sources:** [ENDPOINTS.md:19-49](), [openapi.yaml:150-182](), [examples/typescript/client.ts:73-76]()

### The Draft-to-Publish Lifecycle
This diagram maps the transition of content from a draft state to a live, emailed post, highlighting the "Irreversible" nature of the publish call.

```mermaid
graph LR
  subgraph "Draft Phase"
    direction TB
    A["POST /api/v1/drafts"] -->|"Returns draft_id"| B["PUT /api/v1/drafts/{id}"]
    B --> C["GET /api/v1/drafts/{id}/prepublish"]
  end

  subgraph "Action Space"
    C -->|"Ready"| D{User Decision}
    D -->|"Confirm Send"| E["PUT /api/v1/drafts/{id}/publish"]
    D -->|"Schedule"| F["POST /api/v1/drafts/{id}/scheduled_release"]
  end

  subgraph "Code Entities (client.ts)"
    E --> G["publishDraft(id, {send: true})"]
    F --> H["trigger_at field"]
  end

  style E stroke-dasharray: 5 5
```
**Sources:** [ENDPOINTS.md:164-219](), [SKILL.md:107-115](), [examples/typescript/client.ts:129-141]()

---

## Implementation Details

### Request Headers
To avoid 403 Forbidden errors from Substack's WAF, all requests must include a browser-like `User-Agent`.
*   **Mandatory UA**: `Mozilla/5.0` [AUTH.md:107-108]().
*   **Cookie String**: The `Cookie` header should ideally contain both `connect.sid` and `substack.sid` [AUTH.md:14-18]().

### TypeScript Client Structure
The `Substack` class in `examples/typescript/client.ts` encapsulates the logic for host switching and header injection.
*   **`headers()`**: Internal helper to merge cookies and User-Agent [examples/typescript/client.ts:50-57]().
*   **`req<T>()`**: Generic wrapper around `fetch` that handles JSON parsing and 204 No Content responses [examples/typescript/client.ts:59-71]().
*   **`deleteDraft()`**: Implements idempotent behavior by catching 404 errors and treating them as success [examples/typescript/client.ts:116-123]().

### AI Agent Integration (SKILL.md)
The `SKILL.md` file defines the "Skill Manifest" for LLMs.
*   **Draft-and-Confirm Pattern**: A safety constraint requiring agents to create a draft and provide a URL for human review before calling the irreversible publish endpoint [SKILL.md:107-115]().
*   **Update-or-Create Fallback**: A logic pattern where an agent attempts a `PUT` to an existing ID and falls back to a `POST` if a 404 is received [SKILL.md:117-125]().

**Sources:** [AUTH.md:100-120](), [SKILL.md:1-178](), [examples/typescript/client.ts:1-143]()