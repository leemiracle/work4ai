<!-- source: DeepWiki mcp.deepwiki.com · repo AnthonyDavidAdams/substack-api-reference · page 5 ProseMirror Document Schema · fetched 2026-11-16 -->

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

