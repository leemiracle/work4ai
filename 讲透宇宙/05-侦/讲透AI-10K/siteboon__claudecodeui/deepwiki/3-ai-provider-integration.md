<!-- source: DeepWiki mcp.deepwiki.com · repo siteboon/claudecodeui · page 3 AI Provider Integration · fetched 2026-11-19 -->

# AI Provider Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/modules/providers/index.ts](server/modules/providers/index.ts)
- [server/modules/providers/list/claude/claude-side-question.provider.ts](server/modules/providers/list/claude/claude-side-question.provider.ts)
- [server/modules/providers/list/codex/codex-app-server.client.ts](server/modules/providers/list/codex/codex-app-server.client.ts)
- [server/modules/providers/list/opencode/opencode-runtime.provider.ts](server/modules/providers/list/opencode/opencode-runtime.provider.ts)
- [server/modules/providers/provider.routes.ts](server/modules/providers/provider.routes.ts)
- [server/modules/providers/services/claude-cli-liveness.service.ts](server/modules/providers/services/claude-cli-liveness.service.ts)
- [server/modules/providers/services/sessions.service.ts](server/modules/providers/services/sessions.service.ts)
- [server/modules/providers/tests/codex-side-question.test.ts](server/modules/providers/tests/codex-side-question.test.ts)
- [server/modules/providers/tests/fixtures/fake-opencode-serve.ts](server/modules/providers/tests/fixtures/fake-opencode-serve.ts)
- [server/modules/providers/tests/opencode-side-question.test.ts](server/modules/providers/tests/opencode-side-question.test.ts)
- [server/modules/providers/tests/sessions.service.test.ts](server/modules/providers/tests/sessions.service.test.ts)
- [server/shared/utils.ts](server/shared/utils.ts)

</details>



## Purpose and Scope

The provider subsystem under `server/modules/providers` connects provider-specific runtimes and session data to CloudCLI’s shared application services. It exposes services for runtime operations, sessions, models, capabilities, authentication, MCP, skills, side questions, and session synchronization; provider-specific implementations are resolved through `providerRegistry`. [server/modules/providers/index.ts:1-29]()[server/modules/providers/services/sessions.service.ts:141-154]()

This page summarizes how those pieces fit together and where the provider HTTP routes sit. Provider implementation details belong in the child pages: [Claude Provider](#3.1), [Codex, Cursor and OpenCode Providers](#3.2), [Models, Capabilities and Permission Modes](#3.3), and [MCP, Skills and Commands](#3.4). [server/modules/providers/index.ts:1-29]()[server/modules/providers/provider.routes.ts:1-13]()

Sources: [server/modules/providers/index.ts:1-29](), [server/modules/providers/provider.routes.ts:1-13](), [server/modules/providers/services/sessions.service.ts:141-154]()

---

## Provider Subsystem at a Glance

Provider implementations expose capabilities through facets rather than requiring callers to know each provider’s implementation files. The public providers module re-exports services for runtime, models, MCP, skills, capabilities, sessions, and synchronization, while also exposing the side-question service and lifecycle helpers. [server/modules/providers/index.ts:1-29]()

`providerRegistry` is the resolution point used by `sessionsService`: it supplies provider IDs and concrete provider implementations, including runtime operations such as listing background work. This keeps session operations decoupled from provider implementation details. [server/modules/providers/services/sessions.service.ts:141-154]()[server/modules/providers/services/sessions.service.ts:163-186]()

Sources: [server/modules/providers/index.ts:1-29](), [server/modules/providers/services/sessions.service.ts:141-154](), [server/modules/providers/services/sessions.service.ts:163-186]()

### Natural Language to Code Entity Map

This diagram connects common provider tasks to the service and registry entities that implement or route them.

**Diagram: Provider Tasks and Backend Entities**

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        Ask["Run an agent turn"]
        History["Load conversation history"]
        Catalog["Choose a model"]
        Configure["Configure MCP or skills"]
        AskAside["Ask a side question"]
    end

    subgraph "Code Entity Space"
        Runtime["providerRuntimeService"]
        Registry["providerRegistry"]
        Sessions["sessionsService"]
        Models["providerModelsService"]
        Mcp["providerMcpService"]
        Skills["providerSkillsService"]
        Side["sideQuestionsService"]
        Sync["sessionSynchronizerService"]
    end

    Ask --> Runtime
    Ask --> Registry
    History --> Sessions
    Sessions --> Registry
    Catalog --> Models
    Configure --> Mcp
    Configure --> Skills
    AskAside --> Side
    Registry --> Sync
```

Sources: [server/modules/providers/index.ts:1-29](), [server/modules/providers/services/sessions.service.ts:141-154]()

### Provider Resolution and Session Flow

A session request can use an application-facing session ID while provider operations rely on provider-native IDs. `sessionsService` documents this distinction and resolves provider implementations through `providerRegistry`; its running-session reporting combines chat-run registry state with provider runtime background work. [server/modules/providers/services/sessions.service.ts:77-94]()[server/modules/providers/services/sessions.service.ts:141-154]()[server/modules/providers/services/sessions.service.ts:163-186]()

**Diagram: Session Work and Provider Resolution**

```mermaid
flowchart TD
    Request["Session operation"]
    Service["sessionsService"]
    Registry["providerRegistry"]
    Provider["Provider implementation"]
    Runtime["provider.runtime"]
    Runs["chatRunRegistry"]
    Status["Running-session status"]

    Request --> Service
    Service --> Registry
    Registry --> Provider
    Provider --> Runtime
    Runtime --> Service
    Runs --> Service
    Service --> Status
```

Sources: [server/modules/providers/services/sessions.service.ts:77-94](), [server/modules/providers/services/sessions.service.ts:141-154](), [server/modules/providers/services/sessions.service.ts:163-186]()

---

## Facets and Shared Services

The subsystem separates concerns into services that can be used across provider implementations. The exported services cover runtime operations, provider models and capabilities, authentication, MCP configuration, skills, sessions, side questions, and session synchronization. The provider routes import several of these services directly to serve HTTP requests. [server/modules/providers/index.ts:1-29]()[server/modules/providers/provider.routes.ts:3-13]()

| Concern | Code entity | Role |
|---|---|---|
| Runtime | `providerRuntimeService` | Shared entry point for provider runtime operations. [server/modules/providers/index.ts:4-6]() |
| Sessions | `sessionsService` | Resolves provider IDs and backs provider session operations. [server/modules/providers/index.ts:10-12]()[server/modules/providers/services/sessions.service.ts:141-154]() |
| Models | `providerModelsService` | Exposes provider model operations. [server/modules/providers/index.ts:7-8]() |
| Authentication | `providerAuthService` | Imported by the provider routes for provider authentication operations. [server/modules/providers/provider.routes.ts:3-5]() |
| Capabilities | `providerCapabilitiesService` | Exposes provider capability operations. [server/modules/providers/index.ts:3-6]() |
| MCP | `providerMcpService` | Exposes provider MCP operations. [server/modules/providers/index.ts:2-4]() |
| Skills | `providerSkillsService` | Exposes provider skills operations. [server/modules/providers/index.ts:1-3]() |
| Side questions | `sideQuestionsService` | Shared service used by WebSocket handling and provider routes. [server/modules/providers/index.ts:21-29]() |
| Synchronization | `sessionSynchronizerService` | Exposes provider session synchronization. [server/modules/providers/index.ts:1-2]() |

The separation is visible in session status handling: `sessionsService` starts with `chatRunRegistry` entries, then checks each registered provider’s `runtime.listBackgroundWork()` for work that continues after a turn. This lets session status represent both active runs and outstanding provider background tasks. [server/modules/providers/services/sessions.service.ts:163-186]()

Sources: [server/modules/providers/index.ts:1-29](), [server/modules/providers/provider.routes.ts:3-13](), [server/modules/providers/services/sessions.service.ts:163-186]()

---

## Dispatcher and HTTP Routes

`provider.routes.ts` defines an Express router and imports the services used by its provider endpoints, including authentication, capabilities, CLI operations, MCP, models, token usage, skills, side questions, and sessions. It also validates provider and session path parameters and parses MCP scope and transport values before they are used. [server/modules/providers/provider.routes.ts:1-13]()[server/modules/providers/provider.routes.ts:26-69]()[server/modules/providers/provider.routes.ts:133-170]()

The module’s dispatcher role is separate from its HTTP routes: `providerRegistry` resolves provider implementations for services such as `sessionsService`, while `provider.routes.ts` presents selected provider capabilities over HTTP. This parent page treats those as the two main entry paths into the subsystem. [server/modules/providers/services/sessions.service.ts:141-154]()[server/modules/providers/provider.routes.ts:1-13]()

Sources: [server/modules/providers/provider.routes.ts:1-13](), [server/modules/providers/provider.routes.ts:26-69](), [server/modules/providers/provider.routes.ts:133-170](), [server/modules/providers/services/sessions.service.ts:141-154]()

---

## Provider Implementations and Child Pages

Provider-specific runtimes and session formats differ, but the shared provider services provide a consistent place for callers to request operations and retrieve session data. For example, the OpenCode runtime uses the OpenCode SDK and manages a server for each turn, while the Codex app-server client provides JSON-RPC operations that the Codex SDK does not expose. [server/modules/providers/list/opencode/opencode-runtime.provider.ts:5-26]()[server/modules/providers/list/codex/codex-app-server.client.ts:13-27]()

The child pages cover these differences in detail:

| Child page | Focus |
|---|---|
| [Claude Provider](#3.1) | Claude runtime, session history, authentication, skills, models, and synchronization. |
| [Codex, Cursor and OpenCode Providers](#3.2) | Provider-specific runtime and session integrations. |
| [Models, Capabilities and Permission Modes](#3.3) | Model catalogs, capabilities, reasoning effort, and permission or thinking modes. |
| [MCP, Skills and Commands](#3.4) | Provider MCP and skills integrations, plus command-related behavior. |

The OpenCode runtime also handles provider-originated permission and question requests during turns; Codex app-server messages can include requests for input or MCP elicitation. These are examples of why provider-specific behavior is documented in the child pages rather than expanded here. [server/modules/providers/list/opencode/opencode-runtime.provider.ts:13-19]()[server/modules/providers/list/codex/codex-app-server.client.ts:142-157]()

Sources: [server/modules/providers/list/opencode/opencode-runtime.provider.ts:5-26](), [server/modules/providers/list/opencode/opencode-runtime.provider.ts:13-19](), [server/modules/providers/list/codex/codex-app-server.client.ts:13-27](), [server/modules/providers/list/codex/codex-app-server.client.ts:142-157]()

---

