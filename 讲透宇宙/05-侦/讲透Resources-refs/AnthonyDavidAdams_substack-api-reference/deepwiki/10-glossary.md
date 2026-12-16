<!-- source: DeepWiki mcp.deepwiki.com · repo AnthonyDavidAdams/substack-api-reference · page 10 Glossary · fetched 2026-11-16 -->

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