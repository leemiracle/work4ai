<!-- source: DeepWiki mcp.deepwiki.com · repo AnthonyDavidAdams/substack-api-reference · page 7 Code Examples & Client Libraries · fetched 2026-11-16 -->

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

