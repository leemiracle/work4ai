<!-- source: DeepWiki mcp.deepwiki.com · repo AnthonyDavidAdams/substack-api-reference · page 3 API Architecture · fetched 2026-11-16 -->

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

