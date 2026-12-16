<!-- source: DeepWiki mcp.deepwiki.com · repo PrefectHQ/fastmcp · page 9 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/agentic/flows/agentic_stack_controller.py](.github/agentic/flows/agentic_stack_controller.py)
- [.github/agentic/flows/agentic_stack_runtime.py](.github/agentic/flows/agentic_stack_runtime.py)
- [.github/agentic/flows/agentic_triage_plan.py](.github/agentic/flows/agentic_triage_plan.py)
- [.github/agentic/flows/agentic_triage_review.py](.github/agentic/flows/agentic_triage_review.py)
- [.github/agentic/tests/test_agentic_native_triage.py](.github/agentic/tests/test_agentic_native_triage.py)
- [.github/agentic/tests/test_agentic_triage_review.py](.github/agentic/tests/test_agentic_triage_review.py)
- [.github/agentic/workflows/stack-models.json](.github/agentic/workflows/stack-models.json)
- [docs/changelog.mdx](docs/changelog.mdx)
- [docs/getting-started/quickstart.mdx](docs/getting-started/quickstart.mdx)
- [docs/outbound-referrer.js](docs/outbound-referrer.js)
- [docs/servers/auth/oauth-proxy.mdx](docs/servers/auth/oauth-proxy.mdx)
- [docs/servers/skills.mdx](docs/servers/skills.mdx)
- [docs/updates.mdx](docs/updates.mdx)
- [docs/v2/changelog.mdx](docs/v2/changelog.mdx)
- [docs/v2/getting-started/installation.mdx](docs/v2/getting-started/installation.mdx)
- [docs/v2/getting-started/quickstart.mdx](docs/v2/getting-started/quickstart.mdx)
- [docs/v2/updates.mdx](docs/v2/updates.mdx)
- [docs/v3/changelog.mdx](docs/v3/changelog.mdx)
- [fastmcp_slim/fastmcp/skills/provider.py](fastmcp_slim/fastmcp/skills/provider.py)
- [fastmcp_slim/fastmcp/skills/skill.py](fastmcp_slim/fastmcp/skills/skill.py)
- [fastmcp_slim/fastmcp/utilities/openapi/director.py](fastmcp_slim/fastmcp/utilities/openapi/director.py)
- [fastmcp_slim/fastmcp/utilities/skills.py](fastmcp_slim/fastmcp/utilities/skills.py)
- [fastmcp_slim/pyproject.toml](fastmcp_slim/pyproject.toml)
- [tests/server/auth/test_oauth_proxy_storage.py](tests/server/auth/test_oauth_proxy_storage.py)
- [tests/server/providers/openapi/test_header_path_serialization.py](tests/server/providers/openapi/test_header_path_serialization.py)
- [tests/server/providers/openapi/test_query_key_collisions.py](tests/server/providers/openapi/test_query_key_collisions.py)
- [tests/skills/test_deprecated_paths.py](tests/skills/test_deprecated_paths.py)
- [tests/utilities/openapi/test_null_body.py](tests/utilities/openapi/test_null_body.py)
- [uv.lock](uv.lock)

</details>



This glossary defines technical terms, architectural patterns, codebase-specific jargon, and abbreviations required for onboarding engineers to bridge high-level Model Context Protocol (MCP) concepts with their exact implementations across the FastMCP codebase.

---

## Core MCP Concepts

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Tool** | An executable function exposed to an LLM, possessing a structured JSON Schema for argument validation and return content blocks. | [README.md:36-40]() |
| **Resource** | Static or dynamic text/binary data read by clients, uniquely addressed by URIs. | [docs/servers/resources.mdx:10-11]() |
| **Resource Template** | A parameterized URI pattern (RFC 6570) allowing dynamic resource resolution based on URI variables. | [docs/updates.mdx:46-47]() |
| **Prompt** | A predefined template generating structured message sequences for LLM interactions. | [docs/servers/prompts.mdx:10-11]() |
| **Transport** | The communication protocol layer connecting clients and servers (`stdio`, `http`, `sse`, `in-memory`). | [docs/getting-started/welcome.mdx:50-51]() |
| **Protocol Era** | Refers to protocol revisions: **Legacy** (handshake-based) and **Modern** (sessionless `2026-07-28` version). | [docs/changelog.mdx:130-133]() |

**Sources:** [README.md](), [docs/servers/resources.mdx](), [docs/servers/prompts.mdx](), [docs/getting-started/welcome.mdx](), [docs/changelog.mdx]()

---

## FastMCP Specific Architecture

### Components and Skills
FastMCP standardizes discoverable items under a unified hierarchy anchored by `FastMCPComponent`, alongside storage-neutral agent skills [fastmcp_slim/fastmcp/skills/skill.py:86-105]().

*   **FastMCPComponent**: Base class defining metadata properties (`name`, `version`, `tags`, `meta`) and a canonical `key` property [CLAUDE.md:68-68]().
*   **Skill**: Storage-neutral authoring class representing a `SKILL.md` file plus supporting files [fastmcp_slim/fastmcp/skills/skill.py:87-92]().
*   **MCPSkill**: The wire-model Pydantic representation used for protocol transport and client/server serialization [fastmcp_slim/fastmcp/skills/skill.py:120-123]().

### Providers and Aggregation
*   **LocalProvider**: Registers local components defined via decorators. [CLAUDE.md:63-66]()
*   **ProxyProvider**: Wraps a remote server client to expose backend components locally. [docs/servers/providers/proxy.mdx:10-11]()
*   **SkillCatalogProvider**: Serves static or dynamically generated `Skill` instances as resources and via the Skills extension [fastmcp_slim/fastmcp/skills/provider.py:81-91]().
*   **SkillsDirectoryProvider**: Scans local directories for `SKILL.md` files, validating and serving them [docs/servers/skills.mdx:73-85]().

### Component Discovery and Execution Mapping
The following diagram bridges natural language configuration concepts to their concrete classes and methods in the codebase.

Title: Component Discovery and Execution Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["LocalToolDecorator"]
        NL2["RemoteServerProxy"]
        NL3["SkillCatalogFolder"]
    end

    subgraph "CodeEntitySpace"
        CE1["FastMCP.tool()"] --> CE4["LocalProvider"]
        CE2["ProxyProvider"] --> CE5["ProxyClient"]
        CE3["SkillCatalogProvider"] --> CE6["SkillFileResource"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
```
**Sources:** [CLAUDE.md:63-66](), [docs/servers/providers/proxy.mdx:10-11](), [fastmcp_slim/fastmcp/skills/provider.py:44-60]()

---

## Agentic Triage Vocabulary

FastMCP incorporates an automated agentic triage framework (.github/agentic) for processing repository issues, executing validation flows, and publishing reviews.

*   **Batch**: A scheduled group of issues processed together within an expiration window [.github/agentic/flows/agentic_stack_controller.py:23-23]().
*   **Runtime**: Encapsulates workflow execution parameters, source hashes, and agent plans [.github/agentic/flows/agentic_stack_runtime.py:24-34]().
*   **Admission**: Represents an issue context submitted to native triage pipelines [.github/agentic/flows/agentic_stack_controller.py:168-182]().
*   **Adversarial Review**: An independent code review step executed on public-facing issues [.github/agentic/tests/test_agentic_triage_review.py:78-80]().
*   **Sol**: The designated high-tier model (`gpt-6.1-sol`) utilized for running adversarial triage reviews [.github/agentic/tests/test_agentic_triage_review.py:113-117]().

### Agentic Triage Stack Execution Mapping
The following diagram maps triage operations to their concrete controller functions and execution models.

Title: Agentic Triage Stack Execution Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["IssueBatchController"]
        NL2["IntakeAndReproduction"]
        NL3["AdversarialReviewStage"]
    end

    subgraph "CodeEntitySpace"
        CE1["run_batch()"] --> CE2["batch_owner()"]
        CE2 --> CE3["run_native_triage()"]
        CE3 --> CE4["apply_disposition()"]
    end

    NL1 --> CE1
    NL2 --> CE3
    NL3 --> CE4
```
**Sources:** [.github/agentic/flows/agentic_stack_controller.py:40-58](), [.github/agentic/tests/test_agentic_triage_review.py:21-31]()

---

## Technical Jargon

*   **Context Injection**: Automatic parameter inspection where FastMCP injects a `Context` instance into handler signatures via dependency injection [docs/servers/context.mdx:34-48]().
*   **Elicitation**: A pattern (`ctx.elicit()`) pausing server execution to prompt users for structured input across multi-round trips [docs/servers/context.mdx:143-152]().
*   **RequestDirector**: A utility class (`RequestDirector`) responsible for translating `HTTPRoute` models and arguments into `httpx2.Request` objects using `openapi-core` [fastmcp_slim/fastmcp/utilities/openapi/director.py:80-83]().
*   **Session State**: Ephemeral key-value storage scoped to an active connection using `UserSession` and `SessionId` [docs/servers/sessions.mdx:10-11]().
*   **DCR (Dynamic Client Registration)**: OAuth 2.0 extension enabling automated client registration with authorization servers [docs/servers/auth/oauth-proxy.mdx:12-14]().

**Sources:** [docs/servers/context.mdx:34-48](), [docs/servers/sessions.mdx:10-11](), [fastmcp_slim/fastmcp/utilities/openapi/director.py:80-83]()

---

## Internal Class Relationships

Title: FastMCP Architecture Delegation
```mermaid
classDiagram
    class FastMCP {
        +run()
        +tool()
        +resource()
        +http_app()
    }
    class Client {
        +call_tool()
        +read_resource()
        +initialize()
    }
    class Context {
        +info()
        +report_progress()
        +elicit()
        +set_state()
    }
    class ProxyProvider {
        +ClientFactoryT client_factory
        +get_tools()
    }

    FastMCP ..> Context : "injects_into_handlers"
    FastMCP o-- ProxyProvider : "uses_for_remote_tools"
    ProxyProvider o-- Client : "relays_to_backend"
```
**Sources:** [docs/servers/context.mdx:16-29](), [docs/clients/client.mdx:12-14](), [docs/servers/providers/proxy.mdx:57-62]()

---

## Abbreviations

| Abbreviation | Full Name | Description |
| :--- | :--- | :--- |
| **SSE** | Server-Sent Events | Transport mechanism for server-to-client push notifications in HTTP MCP deployments. [docs/servers/http.mdx:10-11]() |
| **TTL** | Time To Live | Expiration duration governing session states, caches, or token validity. [docs/servers/sessions.mdx:10-11]() |
| **JWKS** | JSON Web Key Set | Cryptographic key container verifying JWT signatures. [docs/changelog.mdx:43-43]() |
| **CIMD** | Client Information Metadata Document | Metadata specification used during OAuth registration flows. [docs/servers/auth/oauth-proxy.mdx:12-14]() |
| **ASGI** | Asynchronous Server Gateway Interface | Standard for asynchronous Python web applications used for HTTP deployments. [docs/servers/http.mdx:10-11]() |
| **SEP** | Standard Extension Proposal | Protocol extension proposal format (e.g., SEP-2663 for background tasks). [docs/servers/tasks.mdx:10-11]() |

**Sources:** [docs/servers/http.mdx](), [docs/servers/sessions.mdx](), [docs/changelog.mdx](), [docs/servers/auth/oauth-proxy.mdx](), [docs/servers/tasks.mdx]()