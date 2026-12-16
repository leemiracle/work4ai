<!-- source: DeepWiki mcp.deepwiki.com · repo decolua/9router · page 9 API Reference · fetched 2026-11-22 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [open-sse/services/commandcodeModels.js](open-sse/services/commandcodeModels.js)
- [src/app/api/cli-tools/claude-settings/route.js](src/app/api/cli-tools/claude-settings/route.js)
- [src/app/api/cli-tools/cline-settings/route.js](src/app/api/cli-tools/cline-settings/route.js)
- [src/app/api/cli-tools/codex-settings/route.js](src/app/api/cli-tools/codex-settings/route.js)
- [src/app/api/cli-tools/droid-settings/route.js](src/app/api/cli-tools/droid-settings/route.js)
- [src/app/api/cli-tools/kilo-settings/route.js](src/app/api/cli-tools/kilo-settings/route.js)
- [src/app/api/cli-tools/openclaw-settings/route.js](src/app/api/cli-tools/openclaw-settings/route.js)
- [src/app/api/cli-tools/opencode-settings/route.js](src/app/api/cli-tools/opencode-settings/route.js)
- [src/app/api/v1/models/route.js](src/app/api/v1/models/route.js)
- [tests/unit/commandcode-live-models.test.js](tests/unit/commandcode-live-models.test.js)
- [tests/unit/opencode-settings-effort-variants.test.js](tests/unit/opencode-settings-effort-variants.test.js)
- [tests/unit/v1-models-thinking-levels.test.js](tests/unit/v1-models-thinking-levels.test.js)

</details>



This document provides a high-level overview of 9Router's REST API surface. The gateway exposes two primary API tiers: **Inference Endpoints** (`/v1/*`, `/v1beta/*`, `/codex/*`) offering drop-in compatibility for OpenAI, Anthropic, Gemini, and Codex clients [src/app/api/v1/models/route.js:1-46](), and **Management & Administration Endpoints** (`/api/*`) powering the web dashboard, CLI tool integrations, and administrative operations [src/app/api/cli-tools/opencode-settings/route.js:78-109]().

As a parent page, this section introduces the high-level routing architecture and categorizes the API groups. For comprehensive technical details, request schemas, and parameter references, consult the dedicated child pages below:
- **Chat Completions & Messages**: For `/v1/chat/completions`, `/v1/messages`, `/v1/responses`, `/codex/*`, and Gemini native streaming, see [Chat Completions & Messages Endpoints](#9.1).
- **Embeddings & Media**: For vectors, image generation, audio speech, transcriptions, video generation, and web search/fetch, see [Embeddings & Media Endpoints](#9.2).
- **Provider Management**: For connection CRUD, provider-nodes, validation, and batch tests, see [Provider Management API](#9.3).
- **Usage & Analytics**: For usage metrics, quota routes, real-time SSE streams, and charts, see [Usage & Analytics API](#9.4).
- **Settings, Auth & Database**: For global configuration, auth routes, tunnels, locale, and database export/import, see [Settings, Auth & Database API](#9.5).
- **Models & Pricing**: For model listing, aliases, custom models, catalog sync, and pricing config, see [Models & Pricing API](#9.6).
- **OAuth Integration**: For `/api/oauth` flows, provider-specific services, and auto-import routes, see [OAuth Endpoints](#9.7).

Sources: [src/app/api/v1/models/route.js:1-46](), [src/app/api/cli-tools/opencode-settings/route.js:78-109]()

## API Architecture & Request Flow

9Router acts as a protocol-aware HTTP proxy. Ingress requests hit Next.js API route handlers defined under `src/app/api/*`, where they are normalized, authenticated, resolved against model aliases or live catalogs (such as CommandCode and Kiro resolvers), and handed off to the core execution engine [src/app/api/v1/models/route.js:30-46]().

### Natural Language to Code Entity Mapping: Inference API

The following diagram maps external API intents (natural language space) to the concrete route handlers and live model discovery modules in the codebase.

Title: InferenceRoutingEntityMap
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        A["ChatCompletionsRequest"]
        B["GeminiStreamRequest"]
        C["ClaudeMessagesRequest"]
        D["ModelLookupRequest"]
    end

    subgraph "CodeEntitySpace"
        R1["src/app/api/v1/chat/completions/route.js"]
        R2["src/app/api/v1beta/[...path]/route.js"]
        R3["src/app/api/v1/messages/route.js"]
        R4["src/app/api/v1/models/route.js"]
        CMD["open-sse/services/commandcodeModels.js"]
    end

    A -->|"POST /v1/chat/completions"| R1
    B -->|"POST /v1beta/models/:streamGenerateContent"| R2
    C -->|"POST /v1/messages"| R3
    D -->|"GET /v1/models"| R4
    R4 -->|"resolveCommandCodeModels()"| CMD
```
Sources: [src/app/api/v1/models/route.js:30-46](), [open-sse/services/commandcodeModels.js:42-54]()

## Inference Endpoints Overview

Inference routes emulate standard provider APIs so developer tools and agent frameworks (such as OpenCode, Claude Code, Codex CLI, and Cline) can interact with 9Router without modification [src/app/api/cli-tools/opencode-settings/route.js:78-109]().

| Route Pattern | Target Protocol | Core Handler / Module | Description |
|---------------|-----------------|----------------------|-------------|
| `/v1/chat/completions` | OpenAI | `src/app/api/v1/chat/completions` | Primary chat completion and streaming endpoint. |
| `/v1/messages` | Anthropic | `src/app/api/v1/messages` | Claude Messages API compatibility layer. |
| `/v1beta/models/*` | Gemini | `src/app/api/v1beta/[...path]` | Native Gemini API endpoints, tool use, and streaming SSE. |
| `/v1/models` | OpenAI / Multi | `src/app/api/v1/models/route.js` | Dynamic model listing with live catalog resolution [src/app/api/v1/models/route.js:30-46](). |

For implementation details, see [Chat Completions & Messages Endpoints](#9.1) and [Embeddings & Media Endpoints](#9.2).

Sources: [src/app/api/v1/models/route.js:30-46](), [src/app/api/cli-tools/opencode-settings/route.js:78-109]()

## Management Endpoints Overview

Administrative APIs allow the web dashboard, CLI configuration cards, and programmatic scripts to control provider rotation, api keys, usage monitoring, and system configuration.

### Natural Language to Code Entity Mapping: Management API

The diagram below connects administrative dashboard and CLI configuration actions to their backing route handlers and file parsers.

Title: ManagementRoutingEntityMap
```mermaid
graph TB
    subgraph "ActionSpace"
        M1["ConfigureOpenCodeSettings"]
        M2["ConfigureClaudeSettings"]
        M3["ConfigureCodexSettings"]
        M4["ConfigureKiloSettings"]
    end

    subgraph "CodeEntitySpace"
        AR1["src/app/api/cli-tools/opencode-settings/route.js"]
        AR2["src/app/api/cli-tools/claude-settings/route.js"]
        AR3["src/app/api/cli-tools/codex-settings/route.js"]
        AR4["src/app/api/cli-tools/kilo-settings/route.js"]
    end

    M1 -->|"GET/POST /api/cli-tools/opencode-settings"| AR1
    M2 -->|"GET/POST/DELETE /api/cli-tools/claude-settings"| AR2
    M3 -->|"GET/POST/DELETE /api/cli-tools/codex-settings"| AR3
    M4 -->|"GET/POST/DELETE /api/cli-tools/kilo-settings"| AR4
```
Sources: [src/app/api/cli-tools/opencode-settings/route.js:78-109](), [src/app/api/cli-tools/claude-settings/route.js:90-121](), [src/app/api/cli-tools/codex-settings/route.js:83-107](), [src/app/api/cli-tools/kilo-settings/route.js:55-72]()

Management features are organized across the following functional domains:
- **Provider & Connection CRUD**: Manage credentials, priority ordering, and validation checks. For details, see [Provider Management API](#9.3).
- **CLI Tools Integration**: Automated configuration endpoints for development tools like OpenCode, Claude Code, Codex, and Kilo [src/app/api/cli-tools/opencode-settings/route.js:78-109](). For details, see [Settings, Auth & Database API](#9.5).
- **Usage & Observability**: Query aggregated metrics and raw request logs. For details, see [Usage & Analytics API](#9.4).
- **Settings & Database**: Configure system parameters and execute database migrations. For details, see [Settings, Auth & Database API](#9.5).
- **Models & Pricing**: Maintain custom model definitions, pricing overrides, and alias mappings. For details, see [Models & Pricing API](#9.6).
- **OAuth Workflows**: Handle token exchanges, auto-imports, and callback services. For details, see [OAuth Endpoints](#9.7).

Sources: [src/app/api/cli-tools/opencode-settings/route.js:78-109](), [src/app/api/cli-tools/claude-settings/route.js:90-121](), [src/app/api/cli-tools/codex-settings/route.js:83-107](), [src/app/api/cli-tools/kilo-settings/route.js:55-72]()

---

