<!-- source: DeepWiki mcp.deepwiki.com · repo imartinez/privateGPT · page 2 HTTP API Layer · fetched 2026-11-24 -->

# HTTP API Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/release_please/.release-please-config.json](.github/release_please/.release-please-config.json)
- [.github/release_please/.release-please-manifest.json](.github/release_please/.release-please-manifest.json)
- [CHANGELOG.md](CHANGELOG.md)
- [fern/fern.config.json](fern/fern.config.json)
- [fern/generators.yml](fern/generators.yml)
- [fern/openapi/openapi.json](fern/openapi/openapi.json)
- [private_gpt/server/chat/chat_router.py](private_gpt/server/chat/chat_router.py)
- [private_gpt/server/chat_async/chat_async_router.py](private_gpt/server/chat_async/chat_async_router.py)
- [private_gpt/server/content/content_router.py](private_gpt/server/content/content_router.py)
- [private_gpt/server/skills/skill_models.py](private_gpt/server/skills/skill_models.py)
- [private_gpt/server/skills/skill_router.py](private_gpt/server/skills/skill_router.py)
- [private_gpt/server/tools/tool_router.py](private_gpt/server/tools/tool_router.py)
- [settings-test.yaml](settings-test.yaml)
- [version.txt](version.txt)

</details>



The HTTP API Layer serves as the primary RESTful boundary for PrivateGPT. Built on FastAPI, it exposes a Claude-compatible `/v1` surface designed to handle multi-turn conversations, asynchronous job management, artifact ingestion and retrieval, tool execution, and skill orchestration. All endpoints enforce authentication policies and conform to strict OpenAPI specifications.

```mermaid
graph TD
    Client["ClientApplication"] -->|"/v1/* HTTP Request"| FastApiApp["FastAPIAppInstance"]
    FastApiApp -->|Routing| ChatRouter["chat_router"]
    FastApiApp -->|Routing| ContentRouter["content_router"]
    FastApiApp -->|Routing| SkillRouter["skill_router"]
    
    ChatRouter -->|"/v1/messages"| ChatService["ChatService"]
    ContentRouter -->|"/v1/artifacts"| ContentService["ContentService"]
    SkillRouter -->|"/v1/skills"| SkillService["SkillService"]

    sub5["Natural Language Space to Code Entity Space"]
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Sources: [private_gpt/server/chat/chat_router.py:22-27](), [private_gpt/server/content/content_router.py:103-108](), [private_gpt/server/skills/skill_router.py:27-32]()*

---

## 2.1 Messages & Chat Endpoints

The core conversational interface is anchored around `/v1/messages`, token counting utilities, and request validation routes. Incoming payloads are mapped into internal `ChatBody` and `ChatRequest` structures, supporting optional tool usage, thinking tokens, citations, and Server-Sent Events (SSE) streaming responses.

For detailed request validation, mapper logic, and streaming mechanics, see [Messages & Chat Endpoints](#2.1).

```mermaid
graph TD
    IncomingReq["PostMessagesRequest"] -->|Validated By| ChatRouter["chat_router"]
    ChatRouter -->|Maps Payload| Mapper["ChatRequestMapper"]
    Mapper -->|Invokes| Svc["ChatService"]
    Svc -->|Returns Stream/Response| StreamingResp["StreamingResponse / Message"]

    sub5["Natural Language Space to Code Entity Space"]
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Sources: [private_gpt/server/chat/chat_router.py:30-32](), [private_gpt/server/chat/chat_router.py:16-18]()*, [fern/openapi/openapi.json:9-17]()

---

## 2.2 Async Messages & Job Lifecycle

For long-running conversational flows or background task delegation, the API provides asynchronous endpoints under `/v1/messages/async`. These allow clients to start, stream, check status, cancel, or delete background chat jobs managed by the `ChatAsyncFacadeService` and underlying worker handoffs.

For full lifecycle semantics and task execution details, see [Async Messages & Job Lifecycle](#2.2).

*Sources: [private_gpt/server/chat/chat_router.py:19](), [fern/openapi/openapi.json:9-10]()

---

## 2.3 Artifacts, Files & Embeddings Endpoints

Artifact and file management utilities reside under the `/v1/artifacts` router, managed by `ContentService`. These endpoints facilitate document ingestion, tree-structured content node retrieval (`ContentTree`), listing, deletion, vector embedding operations (`/v1/embeddings`), and health checks.

For node filtering rules, payload limits, and ingestion specifications, see [Artifacts, Files & Embeddings Endpoints](#2.3).

```mermaid
graph TD
    Client["APIClient"] -->|"/v1/artifacts/*"| ContentRouter["content_router"]
    ContentRouter -->|Delegates to| ContentService["ContentService"]
    ContentService -->|Queries Nodes| NodeStore["NodeStore / VectorStore"]

    sub5["Natural Language Space to Code Entity Space"]
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Sources: [private_gpt/server/content/content_router.py:20-23](), [private_gpt/server/content/content_router.py:103-108]()*, [fern/openapi/openapi.json:8-10]()

---

## 2.4 Tools, Primitives & Skills Endpoints

Extensibility is exposed through dedicated routers covering dynamic tool invocations (`/v1/tools/*`), search primitives (`/v1/primitives/search`), and skill management (`/v1/skills/*`). The `SkillService` handles multipart form parsing, file hydration (`SkillFileInput`), and cursor-paginated retrieval of skills.

For detailed schemas and execution pipelines, see [Tools, Primitives & Skills Endpoints](#2.4).

```mermaid
graph TD
    Client["Client"] -->|"/v1/skills"| SkillRouter["skill_router"]
    SkillRouter -->|Parses Form & Uploads| SkillFiles["skills_files"]
    SkillFiles -->|StoredFile Payload| SkillSvc["SkillService"]
    SkillSvc -->|Persists Skill| SkillEntity["SkillEntity"]

    sub5["Natural Language Space to Code Entity Space"]
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Sources: [private_gpt/server/skills/skill_router.py:27-32](), [private_gpt/server/skills/skill_router.py:121-133](), [private_gpt/server/skills/skill_models.py:31-37]()*

---

## 2.5 Authentication & API Schema Compatibility

Security and interoperability are enforced via FastAPI dependencies such as `authenticated`, which handles Bearer or Basic authentication tokens as well as forwarded principal headers. Additionally, automated OpenAPI schema generation (`openapi.json`) and drift tests ensure continuous compatibility with Anthropic client specifications.

For configuration flags, security bypasses, and schema drift whitelists, see [Authentication & API Schema Compatibility](#2.5).

*Sources: [private_gpt/server/chat/chat_router.py:20-27](), [fern/openapi/openapi.json:1-7]()*, [settings-test.yaml:1-7]()

---

