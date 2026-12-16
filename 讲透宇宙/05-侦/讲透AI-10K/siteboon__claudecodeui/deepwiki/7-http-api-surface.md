<!-- source: DeepWiki mcp.deepwiki.com · repo siteboon/claudecodeui · page 7 HTTP API Surface · fetched 2026-11-19 -->

# HTTP API Surface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/modules/browser-use/browser-use.routes.ts](server/modules/browser-use/browser-use.routes.ts)
- [server/modules/providers/provider.routes.ts](server/modules/providers/provider.routes.ts)
- [server/modules/providers/services/claude-cli-liveness.service.ts](server/modules/providers/services/claude-cli-liveness.service.ts)
- [server/modules/providers/services/sessions.service.ts](server/modules/providers/services/sessions.service.ts)
- [server/modules/providers/tests/sessions.service.test.ts](server/modules/providers/tests/sessions.service.test.ts)
- [src/modules/browser-use/BrowserUsePanel.tsx](src/modules/browser-use/BrowserUsePanel.tsx)
- [src/shared/api.ts](src/shared/api.ts)
- [src/shared/authToken.ts](src/shared/authToken.ts)
- [src/shared/tests/authenticatedFetch.test.ts](src/shared/tests/authenticatedFetch.test.ts)

</details>



## Purpose and scope

This page maps the HTTP API at a high level: backend route modules expose REST operations, while `src/shared/api.ts` provides shared request and response helpers for frontend callers. It also links to the child pages that cover endpoint families and the external API contract in detail. [src/shared/api.ts:15-19]()

Sources: [src/shared/api.ts:15-19]()

## API surface at a glance

The API surface spans project and session operations, provider configuration and session search, and specialized route families such as Browser Use. The provider router imports services for authentication, models, MCP, skills, sessions, and conversation search; the sessions service connects provider-backed session operations with the provider registry and session storage. [server/modules/providers/provider.routes.ts:3-13]()[server/modules/providers/services/sessions.service.ts:5-18]()

**Diagram: REST areas mapped to route and service entities**

```mermaid
flowchart LR
  Client["Frontend caller"]
  Client --> Api["src/shared/api.ts"]

  Api --> ProjectRoutes["projects.routes"]
  Api --> ProviderRoutes["provider.routes.ts"]
  Api --> BrowserRoutes["browser-use.routes.ts"]

  ProviderRoutes --> SessionsService["sessionsService"]
  SessionsService --> ProviderRegistry["providerRegistry"]
  SessionsService --> SessionsDb["sessionsDb"]

  BrowserRoutes --> BrowserService["browserUseService"]
```

Sources: [src/shared/api.ts:15-19]()[server/modules/providers/provider.routes.ts:3-13]()[server/modules/providers/services/sessions.service.ts:5-18]()[server/modules/browser-use/browser-use.routes.ts:1-6]()

The endpoint families are documented in child pages rather than enumerated here. Use [Projects, Sessions and Provider Routes](#7.1) for the main application routes, [External Agent API](#7.2) for `POST /api/agent` and its public contract, and [Frontend API Client](#7.3) for the typed client and request conventions.

Sources: [server/modules/providers/provider.routes.ts:26-26]()[src/shared/api.ts:15-19]()

## Route modules and service boundaries

Route handlers form the HTTP-facing layer; domain services supply operations behind those routes. For example, `provider.routes.ts` imports provider and session services, while `browser-use.routes.ts` delegates status, settings, installation, and session operations to `browserUseService`. [server/modules/providers/provider.routes.ts:3-13]()[server/modules/providers/provider.routes.ts:26-26]()[server/modules/browser-use/browser-use.routes.ts:4-6]()

**Diagram: Route handlers connected to service entities**

```mermaid
flowchart TB
  ProviderRoutes["provider.routes.ts"]
  ProviderServices["providerAuthService"]
  ModelsService["providerModelsService"]
  McpService["providerMcpService"]
  SkillsService["providerSkillsService"]
  SearchService["sessionConversationsSearchService"]
  SessionsService["sessionsService"]

  ProviderRoutes --> ProviderServices
  ProviderRoutes --> ModelsService
  ProviderRoutes --> McpService
  ProviderRoutes --> SkillsService
  ProviderRoutes --> SearchService
  ProviderRoutes --> SessionsService

  BrowserRoutes["browser-use.routes.ts"] --> BrowserService["browserUseService"]
```

Sources: [server/modules/providers/provider.routes.ts:3-13]()[server/modules/providers/provider.routes.ts:26-26]()[server/modules/browser-use/browser-use.routes.ts:1-6]()

For route-level details—including projects, sessions, provider operations, search, uploads, commands, TaskMaster, and voice—see [Projects, Sessions and Provider Routes](#7.1).

Sources: [server/modules/providers/provider.routes.ts:3-13]()

## Request and response conventions

The frontend’s `authenticatedFetch` centralizes request setup, including JSON content type handling, bearer-token attachment where applicable, cache behavior, and processing refreshed-token or authentication-error headers. `readApiJson` handles failed responses by raising `ApiRequestError`; `readApiErrorMessage` extracts a readable message without throwing. [src/shared/api.ts:15-59]()[src/shared/api.ts:81-102]()[src/shared/api.ts:104-153]()

The shared helpers do not force every caller to unwrap responses the same way: callers can inspect a bare `Response`, or use the JSON and error helpers according to their needs. See [Frontend API Client](#7.3) for the client’s URL builders, typed endpoint map, and calling patterns. [src/shared/api.ts:81-89]()

Sources: [src/shared/api.ts:15-59]()[src/shared/api.ts:81-102]()[src/shared/api.ts:104-153]()

## Child pages

- [Projects, Sessions and Provider Routes](#7.1) — Project and session operations, provider routes, and related endpoint groups.
- [External Agent API](#7.2) — `POST /api/agent`, authentication and execution modes, and the `api-docs.html` contract.
- [Frontend API Client](#7.3) — `src/shared/api.ts`, authentication-token handling, error extraction, and request conventions.

Sources: [server/modules/providers/provider.routes.ts:3-13]()[server/modules/providers/services/sessions.service.ts:5-18]()[src/shared/api.ts:15-19]()

---

