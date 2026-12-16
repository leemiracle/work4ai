<!-- source: DeepWiki mcp.deepwiki.com · repo truefoundry/trueforge · page 4 TypeScript SDK (`trueforge-sdk`) · fetched 2026-11-13 -->

# TypeScript SDK (`trueforge-sdk`)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/fern/openapi/openapi.json](.github/fern/openapi/openapi.json)
- [docs/openapi.json](docs/openapi.json)
- [packages/trueforge-core/CHANGELOG.md](packages/trueforge-core/CHANGELOG.md)
- [packages/trueforge-core/package.json](packages/trueforge-core/package.json)
- [packages/trueforge-sdk/CHANGELOG.md](packages/trueforge-sdk/CHANGELOG.md)
- [packages/trueforge-sdk/package.json](packages/trueforge-sdk/package.json)
- [packages/trueforge-sdk/reference.md](packages/trueforge-sdk/reference.md)
- [packages/trueforge-sdk/src/BaseClient.ts](packages/trueforge-sdk/src/BaseClient.ts)
- [packages/trueforge-sdk/src/version.ts](packages/trueforge-sdk/src/version.ts)
- [packages/trueforge-ui/CHANGELOG.md](packages/trueforge-ui/CHANGELOG.md)
- [packages/trueforge-ui/package.json](packages/trueforge-ui/package.json)
- [packages/trueforge/CHANGELOG.md](packages/trueforge/CHANGELOG.md)
- [packages/trueforge/package.json](packages/trueforge/package.json)

</details>



The `trueforge-sdk` package (`@truefoundry/trueforge-sdk`) provides a type-safe, auto-generated TypeScript client for interacting with the TrueForge server. It serves as the primary client interface for both the frontend applications and external integrations to manage agents, sessions, turns, and real-time streaming execution. The package exports multiple subpath entry points supporting both CommonJS and ES Modules [packages/trueforge-sdk/package.json:1-159]().

As a parent page, this section provides a high-level overview of the SDK architecture, client structure, wire tests, and synchronization pipeline. For deep technical details, refer to the child pages:
- [SDK Client API Reference](#4.1)
- [SDK Generation Pipeline (Fern)](#4.2)

---

## SDK Architecture & Client Structure

The SDK is organized around a central client configuration defined by `BaseClientOptions` and normalized via `normalizeClientOptionsWithAuth` [packages/trueforge-sdk/src/BaseClient.ts:13-107](). It exposes modular resource namespaces mirroring the server's API route groups [packages/trueforge-sdk/package.json:9-134](). These namespaces include `agents`, `sessions`, `auth`, `server`, `mcpServers`, `models`, `schedules`, `skills`, `catalogs`, and `internal` [packages/trueforge-sdk/package.json:47-156](). Each namespace encapsulates client methods that return strongly typed responses backed by auto-generated Zod and TypeScript type definitions.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Sess["Session Management"]
        NL_Int["Internal Namespace"]
        NL_Agnt["Agent Configuration"]
    end

    subgraph "Code Entity Space"
        Client["TrueForgeClient"]
        Internal["internal"]
        Sessions["sessions"]
        Agents["agents"]

        Client --> Internal
        Client --> Sessions
        Client --> Agents
    end

    NL_Sess --> Sessions
    NL_Int --> Internal
    NL_Agnt --> Agents
```
**Sources:** [packages/trueforge-sdk/package.json:9-156](), [packages/trueforge-sdk/src/BaseClient.ts:13-107]()

---

## SSE Streaming & Wire Testing

The SDK supports real-time Server-Sent Events (SSE) streaming for agent turns, tool calls, and execution progress. To guarantee robustness against API contracts, the SDK includes automated wire tests utilizing mock server utilities that validate request serialization, query parameter formatting, status code handling, and error mapping (such as `BadRequestError`, `ForbiddenError`, and `NotFoundError`) across all resource clients [packages/trueforge-sdk/src/BaseClient.ts:34-49]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Test["API Wire Verification"]
        NL_Auth["Authentication Headers"]
    end

    subgraph "Code Entity Space"
        BaseClient["BaseClientOptions"]
        NormalizeAuth["normalizeClientOptionsWithAuth"]
        BearerAuth["BearerAuthProvider"]

        BaseClient --> NormalizeAuth
        NormalizeAuth --> BearerAuth
    end

    NL_Test --> BaseClient
    NL_Auth --> BearerAuth
```
**Sources:** [packages/trueforge-sdk/src/BaseClient.ts:3-116]()

---

## Synchronization Pipeline & Versioning

The `trueforge-sdk` package is strictly derived from the server's OpenAPI specifications (`openapi.json`) using Fern. Because the SDK is entirely auto-generated, manual edits to files under the source directories are strictly prohibited. Updates to the server routes or core Zod schemas require regenerating the OpenAPI spec and running the SDK generation pipeline to maintain schema alignment. The current package version is tracked via `SDK_VERSION` [packages/trueforge-sdk/src/version.ts:1-1]().

For details on the automation scripts and CI triggers, see [SDK Generation Pipeline (Fern)](#4.2).

**Sources:** [.github/fern/openapi/openapi.json:1-10](), [packages/trueforge-sdk/src/version.ts:1-1]()

---

## Child Pages

*   **[SDK Client API Reference](#4.1)** — Detailed documentation of the client class, all resource namespaces, streaming helpers, and event types.
*   **[SDK Generation Pipeline (Fern)](#4.2)** — Explanation of the OpenAPI-first workflow, generation scripts, Fern configuration, and CI automation.

---

