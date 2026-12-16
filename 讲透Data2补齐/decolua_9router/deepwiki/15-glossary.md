<!-- source: DeepWiki mcp.deepwiki.com · repo decolua/9router · page 15 Glossary · fetched 2026-11-22 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/src/cli/menus/providers.js](cli/src/cli/menus/providers.js)
- [open-sse/config/providerModels.js](open-sse/config/providerModels.js)
- [open-sse/config/providers.js](open-sse/config/providers.js)
- [open-sse/executors/index.js](open-sse/executors/index.js)
- [open-sse/providers/capabilities.js](open-sse/providers/capabilities.js)
- [open-sse/providers/pricing.js](open-sse/providers/pricing.js)
- [open-sse/providers/registry/claude.js](open-sse/providers/registry/claude.js)
- [open-sse/providers/thinkingLevels.js](open-sse/providers/thinkingLevels.js)
- [open-sse/services/model.js](open-sse/services/model.js)
- [open-sse/translator/concerns/thinkingUnified.js](open-sse/translator/concerns/thinkingUnified.js)
- [src/app/(dashboard)/dashboard/cli-tools/components/MitmServerCard.js](src/app/(dashboard)/dashboard/cli-tools/components/MitmServerCard.js)
- [src/app/(dashboard)/dashboard/cli-tools/components/MitmToolCard.js](src/app/(dashboard)/dashboard/cli-tools/components/MitmToolCard.js)
- [src/app/(dashboard)/dashboard/mitm/MitmPageClient.js](src/app/(dashboard)/dashboard/mitm/MitmPageClient.js)
- [src/app/api/cli-tools/antigravity-mitm/route.js](src/app/api/cli-tools/antigravity-mitm/route.js)
- [src/app/api/providers/validate/route.js](src/app/api/providers/validate/route.js)
- [src/mitm/cert/install.js](src/mitm/cert/install.js)
- [src/mitm/config.js](src/mitm/config.js)
- [src/mitm/dns/dnsConfig.js](src/mitm/dns/dnsConfig.js)
- [src/mitm/manager.js](src/mitm/manager.js)
- [src/mitm/server.js](src/mitm/server.js)
- [src/shared/constants/cliTools.js](src/shared/constants/cliTools.js)
- [src/shared/constants/config.js](src/shared/constants/config.js)
- [src/shared/constants/providers.js](src/shared/constants/providers.js)
- [tests/translator/thinking-unified.test.js](tests/translator/thinking-unified.test.js)
- [tests/unit/capabilities.test.js](tests/unit/capabilities.test.js)
- [tests/unit/combo-caps-resolver.test.js](tests/unit/combo-caps-resolver.test.js)
- [tests/unit/commandcode-new-models.test.js](tests/unit/commandcode-new-models.test.js)
- [tests/unit/openai-compatible-gpt6-max-effort.test.js](tests/unit/openai-compatible-gpt6-max-effort.test.js)
- [tests/unit/opencode-free-deepseek-effort.test.js](tests/unit/opencode-free-deepseek-effort.test.js)
- [tests/unit/opencode-go-claude-haiku-55-thinking.test.js](tests/unit/opencode-go-claude-haiku-55-thinking.test.js)

</details>



This page defines codebase-specific terms, jargon, and architectural concepts used within the 9Router system.

## Core Entities

### Connection
A `Connection` represents a set of credentials (API Key, OAuth Token, or Session Account) linked to a specific AI Provider. It is the primary unit of authentication and quota management.
*   **Implementation:** Managed via database operations [src/lib/db/repos/nodesRepo.js]() and `src/lib/localDb.js`.
*   **Data Flow:** Connections provide the `accessToken` or `apiKey` used by executors [open-sse/handlers/chatCore.js:37-64]().

### Provider Node
A `Provider Node` is a specific API endpoint configuration. Standard providers have fixed nodes, but "Compatible" providers allow users to add custom base URLs.
*   **Resolution:** Resolved by the system to determine where to route the final HTTP request [src/app/api/providers/validate/route.js:106-126]().

### Proxy Pool
A collection of proxy server configurations that can be assigned to specific connections to bypass regional restrictions or IP-based rate limits.
*   **Usage:** Resolved per-connection using `resolveConnectionProxyConfig` before making outbound fetches [src/app/api/v1/models/route.js:21-22]().
*   **Dashboard:** Managed via the Proxy Pools dashboard page for per-connection egress routing.

### Model Alias
A user-defined string that maps to a specific `provider/model` pair. This allows CLI tools to use a stable name while 9Router routes it to a different backend.
*   **Implementation:** `OAUTH_ALIASES` and `PROVIDER_ID_TO_ALIAS` map internal IDs to these shorthand codes [open-sse/config/providerModels.js:122-145]().

### Combo
A virtual model representing an ordered fallback chain. If the first model in a combo fails (due to rate limits or errors), 9Router automatically tries the next one.
*   **Implementation:** Handled via `handleComboChat` which manages rotation and strategy [src/sse/handlers/chat.js:142-153]().
*   **Strategies:** Includes `fallback`, `round-robin`, `fusion`, and `smart` [src/app/(dashboard)/dashboard/combos/page.js:50-55]().

### Compatible Node
A user-defined provider entry for APIs that follow standard schemas (OpenAI/Anthropic) but reside at custom URLs (e.g., local Ollama or private vLLM).
*   **Detection:** Identified using `isOpenAICompatibleProvider` and `isAnthropicCompatibleProvider` helpers [src/shared/constants/providers.js:91-97]().

Sources: [src/lib/db/repos/nodesRepo.js](), [open-sse/handlers/chatCore.js:37-64](), [src/app/api/providers/validate/route.js:106-126](), [src/app/api/v1/models/route.js:21-22](), [open-sse/config/providerModels.js:122-145](), [src/sse/handlers/chat.js:142-153](), [src/app/(dashboard)/dashboard/combos/page.js:50-55](), [src/shared/constants/providers.js:91-97]()

---

## Routing & Fallback Strategies

### Round Robin
A selection strategy where 9Router cycles through all available `Connections` for a provider equally to distribute load.

### Sticky Round Robin
An optimization that attempts to use the same `Connection` for subsequent requests from the same client to maintain session consistency until a specific limit is reached.
*   **Implementation:** Configured via `comboStickyRoundRobinLimit` in settings [src/sse/handlers/chat.js:139-153]().

### Fill First
A strategy that prioritizes the first available `Connection` and only moves to the next one when the current one is rate-limited or errors out.

### Model Lock
A temporary exclusion of a `Connection` from the rotation after it returns a rate limit (429) or fatal error.
*   **Implementation:** Managed via account error marking functions in `src/sse/services/auth.js`.

Sources: [src/sse/handlers/chat.js:139-153]()

---

## Technical Architecture Components

### Executor
A module responsible for low-level HTTP communication with a specific provider's API.
*   **Selection:** Resolved via `getExecutor(provider)` [open-sse/handlers/chatCore.js:16-16]().

### Translator
A pipeline that converts requests and responses between different API formats.
*   **Implementation:** Found in `open-sse/translator/`.

### SSE (Server-Sent Events)
The protocol for streaming AI responses. 9Router intercepts SSE streams to perform real-time translation and usage tracking.

### Native Passthrough
A mode triggered when the client tool and provider share the same ecosystem, skipping translation to ensure 100% compatibility.
*   **Detection:** Handled by `isNativePassthrough` [open-sse/handlers/chatCore.js:22-22]().

### Passthrough Models
Models that do not require explicit mapping in 9Router because they are passed directly to an upstream router.
*   **Flag:** `passthroughModels: true` in provider registry entries [src/shared/constants/providers.js:33-33]().

### Source & Target Format
*   **Source Format:** The schema used by the client tool (e.g., `openai`, `claude`), detected via `detectFormat(body)` [open-sse/handlers/chatCore.js:77-77]().
*   **Target Format:** The schema required by the provider, resolved via `getModelTargetFormat` [open-sse/config/providerModels.js:57-68]().

### Thinking Levels
A mechanism to control the "reasoning effort" of a model, often expressed as levels (e.g., "low", "medium", "high") or a token budget.
*   **Configuration:** Defined in `open-sse/providers/thinkingLevels.js` and `open-sse/translator/concerns/thinkingUnified.js`.
*   **Capabilities:** Model capabilities (`thinkingFormat`, `thinkingCanDisable`, `thinkingRange`) determine supported thinking levels [open-sse/providers/capabilities.js:58-67]().
*   **Extraction:** `extractThinking` parses thinking intent from various request body formats [open-sse/handlers/chatCore.js:3-3]().

Sources: [open-sse/handlers/chatCore.js:3-22](), [src/shared/constants/providers.js:33-33](), [open-sse/config/providerModels.js:57-68](), [open-sse/providers/capabilities.js:58-67]()

---

## Code Entity Mapping

### System Flow: Provider Validation
This diagram maps the validation logic for different provider types to their specific code probes.

```mermaid
graph TD
    subgraph "API Ingress"
        V1["POST /api/providers/validate src/app/api/providers/validate/route.js"]
    end

    subgraph "Probe Logic"
        V2["probeWebProvider src/app/api/providers/validate/route.js"]
        V3["probeMediaProvider src/app/api/providers/validate/route.js"]
        V4["isOpenAICompatibleProvider src/shared/constants/providers.js"]
        V5["isCustomEmbeddingProvider src/shared/constants/providers.js"]
    end

    subgraph "Network Targets"
        N1["cfg.baseUrl Web/Media"]
        N2["/models OpenAI Compatible"]
        N3["/embeddings Custom Embedding"]
    end

    V1 --> V2
    V1 --> V3
    V1 --> V4
    V1 --> V5
    V2 --> N1
    V3 --> N1
    V4 --> N2
    V5 --> N2
    V5 --> N3
```
Sources: [src/app/api/providers/validate/route.js:19-89](), [src/shared/constants/providers.js:91-101]()

### Chat Ingress & Routing Pipeline
Mapping the flow of a chat request from ingress through authentication and model resolution.

```mermaid
graph TD
    subgraph "Client Request"
        A[("Client HTTP Request")]
    end

    subgraph "SSE Handler"
        B["handleChat src/sse/handlers/chat.js"]
        C{"body.model present?"}
        D{"API Key Required?"}
        E["getKeyAccessContext src/sse/services/auth.js"]
        F["enforceKeyAccess src/sse/services/auth.js"]
        G["handleBypassRequest src/sse/handlers/chat.js"]
        H["detectRequiredCapabilities src/sse/handlers/chat.js"]
        I{"Is Combo Model?"}
        J["getComboModels src/sse/handlers/chat.js"]
        K["handleComboChat src/sse/handlers/chat.js"]
        L["handleFusionChat src/sse/handlers/chat.js"]
        M["augmentModelsWithCapacityAdapter src/sse/handlers/chat.js"]
        N["handleSingleModelChat src/sse/handlers/chat.js"]
    end

    subgraph "Core Chat Logic"
        O["handleChatCore open-sse/handlers/chatCore.js"]
        P["detectFormat open-sse/translator/format.js"]
        Q["getModelTargetFormat open-sse/config/providerModels.js"]
        R["resolveTransport open-sse/providers/index.js"]
        S["getExecutor open-sse/executors/index.js"]
    end

    A --> B
    B --> C
    C -- No --> ErrorResponse["Error: Missing model"]
    C -- Yes --> D
    D -- Yes, Missing/Invalid --> ErrorResponse
    D -- No/Valid --> E
    E --> F
    F -- Denied --> ErrorResponse
    F -- Allowed --> G
    G -- Bypassed --> BypassResponse["Bypass Response"]
    G -- Not Bypassed --> H
    H --> I
    I -- Yes --> J
    J --> M
    M --> K
    M --> L
    I -- No --> M
    M --> N
    N --> O
    O --> P
    O --> Q
    O --> R
    O --> S
```
Sources: [src/sse/handlers/chat.js:37-153](), [open-sse/handlers/chatCore.js:64-110]()

### Thinking Level Resolution
This diagram illustrates how thinking levels are determined for a given model and provider.

```mermaid
graph TD
    subgraph "Input"
        A["Provider ID"]
        B["Model ID"]
    end

    subgraph "Resolution Process"
        C["getThinkingLevels open-sse/providers/thinkingLevels.js"]
        D["getCapabilitiesForModel open-sse/providers/capabilities.js"]
        E{"caps.reasoning == false?"}
        F{"Kiro model, no effort path?"}
        G["PATTERN_THINKING open-sse/providers/thinkingLevels.js"]
        H["FORMAT_LEVELS open-sse/providers/thinkingLevels.js"]
        I["L.base open-sse/providers/thinkingLevels.js"]
        J{"caps.thinkingCanDisable == false?"}
    end

    subgraph "Output"
        K["Valid Thinking Levels Array<string>"]
        L["null No Reasoning"]
    end

    A & B --> C
    C --> D
    D --> E
    E -- Yes --> L
    E -- No --> F
    F -- Yes --> L
    F -- No --> G
    G -- Match --> K_G[("Levels from PATTERN_THINKING")]
    G -- No Match --> H
    H -- Match --> K_H[("Levels from FORMAT_LEVELS")]
    H -- No Match --> I
    I --> K_I[("Levels from L.base")]

    K_G --> J
    K_H --> J
    K_I --> J
    J -- Yes --> K_Filtered["Filtered Levels no none"]
    J -- No --> K_Unfiltered["Unfiltered Levels"]
    K_Filtered --> K
    K_Unfiltered --> K
```
Sources: [open-sse/providers/capabilities.js:58-67](), [open-sse/providers/thinkingLevels.js:1-35]()

---

## RTK & Token Savers

### RTK (Request Token Knife)
A token-saving feature that optimizes chat histories to reduce token consumption.
*   **Implementation:** Includes message compression and tooling [open-sse/handlers/chatCore.js:25-28]().

### Caveman & Ponytail
Specific RTK injection strategies that apply targeted system prompt rules to force concise behavior.
*   **Injection:** Handled via `injectCaveman` and `injectPonytail` [open-sse/handlers/chatCore.js:25-26]().

### PXPIPE & Headroom
Advanced prompt compression and conversation state optimization subsystems.
*   **Implementation:** `compressWithPxpipe` and `compressWithHeadroom` [open-sse/handlers/chatCore.js:29-30]().

Sources: [open-sse/handlers/chatCore.js:25-30]()