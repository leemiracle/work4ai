<!-- source: DeepWiki mcp.deepwiki.com · repo musistudio/claude-code-router · page 5 Provider Management · fetched 2026-11-19 -->

# Provider Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/config/config.ts](packages/core/src/config/config.ts)
- [packages/core/src/contracts/app.ts](packages/core/src/contracts/app.ts)
- [packages/core/src/providers/account-service.ts](packages/core/src/providers/account-service.ts)
- [packages/core/src/providers/presets/index.ts](packages/core/src/providers/presets/index.ts)
- [packages/core/src/providers/presets/infistar-ai/index.ts](packages/core/src/providers/presets/infistar-ai/index.ts)
- [packages/core/src/providers/presets/opencode-go/index.ts](packages/core/src/providers/presets/opencode-go/index.ts)
- [packages/core/test/unit/providers/opencode-go-usage.test.mjs](packages/core/test/unit/providers/opencode-go-usage.test.mjs)
- [packages/core/test/unit/providers/provider-account-service.test.mjs](packages/core/test/unit/providers/provider-account-service.test.mjs)
- [packages/core/test/unit/providers/provider-preset-utils.test.mjs](packages/core/test/unit/providers/provider-preset-utils.test.mjs)
- [packages/ui/src/pages/home/App.tsx](packages/ui/src/pages/home/App.tsx)
- [packages/ui/src/pages/home/components/providers.tsx](packages/ui/src/pages/home/components/providers.tsx)
- [packages/ui/src/pages/home/shared/i18n.tsx](packages/ui/src/pages/home/shared/i18n.tsx)
- [packages/ui/src/pages/home/shared/options.ts](packages/ui/src/pages/home/shared/options.ts)
- [packages/ui/src/pages/home/shared/providers.ts](packages/ui/src/pages/home/shared/providers.ts)
- [packages/ui/src/pages/home/shared/types.ts](packages/ui/src/pages/home/shared/types.ts)
- [packages/ui/test/integration/providers.test.ts](packages/ui/test/integration/providers.test.ts)

</details>



This document provides a high-level guide to managing LLM providers within Claude Code Router (CCR). The provider management system handles everything from credential storage and protocol translation to real-time account monitoring, local agent account detection, and one-click configuration imports via deep links.

The system is designed to abstract away the differences between various upstream LLM APIs (Anthropic, OpenAI, Gemini, OpenRouter, etc.), allowing the CCR gateway to present a unified interface to coding agents like Claude Code, Codex, and OpenCode.

## Provider Configuration Architecture

Providers are stored as `GatewayProviderConfig` objects within the application's configuration [packages/core/src/contracts/app.ts:160-187](). Each provider defines a base URL, authentication credentials, and a set of supported models. The UI handles these through an `AddProviderDraft` state during the creation process [packages/ui/src/pages/home/shared/types.ts:90-137]().

The following diagram bridges the user-facing "Add Provider" workflow in the renderer UI to the internal core entities that handle probing and SQLite persistence.

**Provider Setup Workflow**
```mermaid
graph TD
    subgraph "UI Layer (Renderer)"
        A["ProvidersView"] --> B["AddProviderDraft"]
        B --> C["Protocol Probing UI"]
    end

    subgraph "Logic Layer (Core & Main)"
        C -- "IPC: probeGatewayProvider" --> D["probeGatewayProvider()<br/>probe.ts"]
        D -- "HTTP Probe" --> E["Upstream LLM API"]
        D -- "Returns ProbeResult" --> B
    end

    subgraph "Persistence"
        B -- "IPC: saveAppConfig" --> F["SQLite (config.sqlite)<br/>config-repository.ts"]
    end
```
**Sources:** [packages/ui/src/pages/home/components/providers.tsx:31-40](), [packages/ui/src/pages/home/shared/types.ts:90-137](), [packages/core/src/contracts/app.ts:160-187]()

For details on the configuration schema, model catalogs, auto-refresh mechanisms, and the manual setup workflow, see [Provider Configuration](#5.1).

## Protocol Probing and Detection

CCR features an automated probing system that detects supported protocols and model lists from a given endpoint [packages/core/src/contracts/app.ts:184-187]().

*   **Supported Protocols**: CCR translates between `anthropic_messages`, `openai_chat_completions`, `openai_responses`, `gemini_generate_content`, and `gemini_interactions` [packages/core/src/contracts/app.ts:146-151]().
*   **Automatic Discovery**: The probing workflow fetches available models and detects provider structures from standard headers to populate configuration automatically [packages/core/src/contracts/app.ts:176-177]().
*   **URL Normalization**: The system handles base URL cleaning and automatically appends correct version paths for specific protocols [packages/core/src/providers/url.ts:4-47]().

**Sources:** [packages/core/src/contracts/app.ts:146-187](), [packages/core/src/providers/url.ts:4-47]()

## Built-in Provider Presets

To simplify setup, CCR includes a comprehensive collection of `ProviderPreset` definitions under the preset registry [packages/core/src/providers/presets/index.ts:43-75](). These presets contain pre-configured base URLs, default model lists, website links, and icon assets.

| Preset Category | Included Providers |
| :--- | :--- |
| **Global** | OpenAI, Anthropic, Gemini, OpenRouter, Mistral, DeepSeek |
| **Regional (CN)** | SiliconFlow, Moonshot (Kimi), Zhipu, Bailian, RunAPI, MiniMax, Qiniu AI |
| **Specialized & Sponsors** | Kimi Coding, Zhipu Coding, Z.ai Global, Code0, ClaudeAPI, Fenno, InfiStar, Unity2 |

**Sources:** [packages/core/src/providers/presets/index.ts:43-75](), [packages/ui/src/pages/home/shared/options.ts:46-70]()

For a full list of built-in presets and their default values, see [Built-in Provider Presets](#5.2).

## API Key and Credential Management

Security and authentication are managed through `ProviderCredentialConfig` objects and local API key authorization stores [packages/core/src/contracts/app.ts:170](). 
*   **Provider Credentials**: API keys and credential pools used by the gateway to authenticate with upstream LLMs.
*   **Client Access Keys**: CCR allows creating local `ApiKeyConfig` entries to control access to the CCR gateway itself. These keys can enforce expiration dates, token/image/request limits, and window limiters via the `api-key-authorizer` [packages/core/src/config/config.ts:23-24]().

For details on managing access keys, rate limits, and security models, see [API Key Management](#5.3).

## Provider Deep Link Import

CCR supports a `ccr://` deep link protocol for one-click configuration import [packages/ui/src/pages/home/shared/types.ts:12-14](). This allows providers or community members to share pre-configured setup links via web badges, documentation, or CDN import buttons.

**Deep Link Import Flow**
```mermaid
graph LR
    subgraph "External Trigger"
        DL["ccr://provider?payload=..."] -- "Protocol Handler" --> UI["App Window"]
    end

    subgraph "Parsing & Validation"
        UI --> PL["ProviderDeepLinkPayload"]
        PL -- "createProviderConfigFromDeepLink" --> CF["GatewayProviderConfig"]
    end

    subgraph "Registration"
        CF --> SF["AddProviderDialog / SaveConfig"]
    end
```
**Sources:** [packages/ui/src/pages/home/shared/providers.ts:18-20](), [packages/ui/src/pages/home/shared/types.ts:12-14]()

For the complete payload format, encoding rules, manifest links, dialog UI, and security validation, see [Provider Deep Link Import](#5.4).

## Account Monitoring and Meters

The monitoring system provides real-time status of provider accounts, tracking balance, subscriptions, and usage quotas [packages/core/src/providers/account-service.ts:122-149]().

*   **Connectors**: CCR uses `ProviderAccountConnectorConfig` to define how usage data is fetched, supporting standard endpoints, custom HTTP JSON path mappings, or webcontent scraping connectors [packages/core/src/providers/account-service.ts:173-183]().
*   **Meters**: Data is materialized into `ProviderAccountSnapshot` and `ProviderAccountMeter` structures, which feed the overview dashboard and system tray display [packages/core/src/providers/account-service.ts:46-57]().

For details on configuring usage tracking, custom JSON path expressions, and billing synchronization, see [Account Monitoring and Meters](#5.5).

## Local Agent Provider Import

CCR can automatically detect locally logged-in agent accounts (such as Claude Code, Codex, OpenCode, Grok, and Kimi) from standard filesystem configuration directories and import them as gateway providers [packages/core/src/providers/account-service.ts:4-17]().

*   **OAuth Refresh & Hooks**: Handles local authentication tokens, credential injection, and auth provider hooks to maintain seamless connectivity with underlying agent tooling [packages/core/src/providers/account-service.ts:95-103]().

For details on detecting local sessions and importing agent credentials into the gateway topology, see [Local Agent Provider Import](#5.6).

---

