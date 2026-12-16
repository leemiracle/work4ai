<!-- source: DeepWiki mcp.deepwiki.com · repo decolua/9router · extra page Other Specialized Executors · fetched 2026-11-22 -->

# Other Specialized Executors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [open-sse/config/grokCli.js](open-sse/config/grokCli.js)
- [open-sse/executors/codebuddy-cn.js](open-sse/executors/codebuddy-cn.js)
- [open-sse/executors/codebuddy-intl.js](open-sse/executors/codebuddy-intl.js)
- [open-sse/executors/commandcode.js](open-sse/executors/commandcode.js)
- [open-sse/executors/deepseek-web.js](open-sse/executors/deepseek-web.js)
- [open-sse/executors/devin-cli.js](open-sse/executors/devin-cli.js)
- [open-sse/executors/grok-cli.js](open-sse/executors/grok-cli.js)
- [open-sse/executors/grok-web.js](open-sse/executors/grok-web.js)
- [open-sse/executors/kimchi.js](open-sse/executors/kimchi.js)
- [open-sse/executors/opencode-go.js](open-sse/executors/opencode-go.js)
- [open-sse/executors/opencode-zen.js](open-sse/executors/opencode-zen.js)
- [open-sse/executors/opencode.js](open-sse/executors/opencode.js)
- [open-sse/executors/perplexity-web.js](open-sse/executors/perplexity-web.js)
- [open-sse/executors/qoder.js](open-sse/executors/qoder.js)
- [open-sse/executors/vertex.js](open-sse/executors/vertex.js)
- [open-sse/executors/zed.js](open-sse/executors/zed.js)
- [open-sse/handlers/responsesHandler.js](open-sse/handlers/responsesHandler.js)
- [open-sse/providers/models/helpers.js](open-sse/providers/models/helpers.js)
- [open-sse/providers/registry/cline.js](open-sse/providers/registry/cline.js)
- [open-sse/providers/registry/clinepass.js](open-sse/providers/registry/clinepass.js)
- [open-sse/providers/registry/codebuddy-cn.js](open-sse/providers/registry/codebuddy-cn.js)
- [open-sse/providers/registry/codebuddy-intl.js](open-sse/providers/registry/codebuddy-intl.js)
- [open-sse/providers/registry/commandcode.js](open-sse/providers/registry/commandcode.js)
- [open-sse/providers/registry/devin-cli.js](open-sse/providers/registry/devin-cli.js)
- [open-sse/providers/registry/grok-cli.js](open-sse/providers/registry/grok-cli.js)
- [open-sse/providers/registry/kimchi.js](open-sse/providers/registry/kimchi.js)
- [open-sse/providers/registry/opencode-go.js](open-sse/providers/registry/opencode-go.js)
- [open-sse/providers/registry/opencode.js](open-sse/providers/registry/opencode.js)
- [open-sse/providers/registry/poolside.js](open-sse/providers/registry/poolside.js)
- [open-sse/providers/registry/qoder.js](open-sse/providers/registry/qoder.js)
- [open-sse/providers/registry/vertex.js](open-sse/providers/registry/vertex.js)
- [open-sse/providers/registry/xai.js](open-sse/providers/registry/xai.js)
- [open-sse/providers/registry/zed.js](open-sse/providers/registry/zed.js)
- [open-sse/services/clinepassModels.js](open-sse/services/clinepassModels.js)
- [open-sse/services/grokCliModels.js](open-sse/services/grokCliModels.js)
- [open-sse/services/kimchiModels.js](open-sse/services/kimchiModels.js)
- [open-sse/services/usage/clinepass.js](open-sse/services/usage/clinepass.js)
- [open-sse/services/usage/codebuddy-cn.js](open-sse/services/usage/codebuddy-cn.js)
- [open-sse/services/usage/commandcode.js](open-sse/services/usage/commandcode.js)
- [open-sse/services/usage/grok-cli.js](open-sse/services/usage/grok-cli.js)
- [open-sse/services/usage/grokCliQuotaFrame.js](open-sse/services/usage/grokCliQuotaFrame.js)
- [open-sse/services/usage/opencode-go.js](open-sse/services/usage/opencode-go.js)
- [open-sse/shared/clineEnvelope.js](open-sse/shared/clineEnvelope.js)
- [open-sse/shared/commandCodeHeaders.js](open-sse/shared/commandCodeHeaders.js)
- [open-sse/shared/qoder/constants.js](open-sse/shared/qoder/constants.js)
- [open-sse/shared/qoder/cosy.js](open-sse/shared/qoder/cosy.js)
- [open-sse/shared/qoder/queue.js](open-sse/shared/qoder/queue.js)
- [open-sse/shared/zedAuth.js](open-sse/shared/zedAuth.js)
- [open-sse/translator/concerns/usage.js](open-sse/translator/concerns/usage.js)
- [open-sse/translator/request/openai-to-commandcode.js](open-sse/translator/request/openai-to-commandcode.js)
- [open-sse/utils/opencodeFingerprint.js](open-sse/utils/opencodeFingerprint.js)
- [open-sse/utils/sseConstants.js](open-sse/utils/sseConstants.js)
- [open-sse/utils/zstdCompat.js](open-sse/utils/zstdCompat.js)
- [public/providers/kimchi.png](public/providers/kimchi.png)
- [public/providers/kimchi.svg](public/providers/kimchi.svg)
- [public/providers/poolside.png](public/providers/poolside.png)
- [src/app/api/cli-tools/devin-settings/route.js](src/app/api/cli-tools/devin-settings/route.js)
- [src/app/api/keys/[id]/route.js](src/app/api/keys/[id]/route.js)
- [src/app/api/oauth/commandcode/auto-import/route.js](src/app/api/oauth/commandcode/auto-import/route.js)
- [src/lib/oauth/providers/grok-cli.js](src/lib/oauth/providers/grok-cli.js)
- [src/lib/oauth/providers/zed.js](src/lib/oauth/providers/zed.js)
- [src/lib/oauth/services/kimchi.js](src/lib/oauth/services/kimchi.js)
- [src/lib/oauth/utils/server.js](src/lib/oauth/utils/server.js)
- [src/lib/qoder/constants.js](src/lib/qoder/constants.js)
- [tests/translator/bugs-claudeCode-context.test.js](tests/translator/bugs-claudeCode-context.test.js)
- [tests/translator/bugs-gemini-cursor-commandcode.test.js](tests/translator/bugs-gemini-cursor-commandcode.test.js)
- [tests/unit/cline-free-tier-models.test.js](tests/unit/cline-free-tier-models.test.js)
- [tests/unit/clinepass-usage.test.js](tests/unit/clinepass-usage.test.js)
- [tests/unit/codebuddy-block-backoff.test.js](tests/unit/codebuddy-block-backoff.test.js)
- [tests/unit/codebuddy-channel-headers.test.js](tests/unit/codebuddy-channel-headers.test.js)
- [tests/unit/codebuddy-intl-system-prompt.test.js](tests/unit/codebuddy-intl-system-prompt.test.js)
- [tests/unit/codebuddy-parse-error.test.js](tests/unit/codebuddy-parse-error.test.js)
- [tests/unit/codebuddy-reasoning-optin.test.js](tests/unit/codebuddy-reasoning-optin.test.js)
- [tests/unit/commandcode-executor.test.js](tests/unit/commandcode-executor.test.js)
- [tests/unit/commandcode-headers.test.js](tests/unit/commandcode-headers.test.js)
- [tests/unit/commandcode-to-openai.test.js](tests/unit/commandcode-to-openai.test.js)
- [tests/unit/commandcode-usage.test.js](tests/unit/commandcode-usage.test.js)
- [tests/unit/devin-cli-executor.test.js](tests/unit/devin-cli-executor.test.js)
- [tests/unit/executor-const-guard.test.js](tests/unit/executor-const-guard.test.js)
- [tests/unit/grok-4.7-context-window.test.js](tests/unit/grok-4.7-context-window.test.js)
- [tests/unit/grok-cli-executor.test.js](tests/unit/grok-cli-executor.test.js)
- [tests/unit/grok-cli-models.test.js](tests/unit/grok-cli-models.test.js)
- [tests/unit/grok-cli-quota-frame.test.js](tests/unit/grok-cli-quota-frame.test.js)
- [tests/unit/grok-cli-usage.test.js](tests/unit/grok-cli-usage.test.js)
- [tests/unit/kimchi-strip-reasoning.test.js](tests/unit/kimchi-strip-reasoning.test.js)
- [tests/unit/kimchi.test.js](tests/unit/kimchi.test.js)
- [tests/unit/openai-responses-multiturn.test.js](tests/unit/openai-responses-multiturn.test.js)
- [tests/unit/openai-to-commandcode.test.js](tests/unit/openai-to-commandcode.test.js)
- [tests/unit/opencode-fingerprint.test.js](tests/unit/opencode-fingerprint.test.js)
- [tests/unit/opencode-free-tool-choice.test.js](tests/unit/opencode-free-tool-choice.test.js)
- [tests/unit/opencode-go-models.test.js](tests/unit/opencode-go-models.test.js)
- [tests/unit/opencode-go-muse-spark-responses.test.js](tests/unit/opencode-go-muse-spark-responses.test.js)
- [tests/unit/opencode-go-session.test.js](tests/unit/opencode-go-session.test.js)
- [tests/unit/opencode-go-transport-routing.test.js](tests/unit/opencode-go-transport-routing.test.js)
- [tests/unit/opencode-go-usage.test.js](tests/unit/opencode-go-usage.test.js)
- [tests/unit/opencode-muse-spark-thinking.test.js](tests/unit/opencode-muse-spark-thinking.test.js)
- [tests/unit/opencode-session.test.js](tests/unit/opencode-session.test.js)
- [tests/unit/opencode-tls-client.test.js](tests/unit/opencode-tls-client.test.js)
- [tests/unit/opencode-zen-free-tier.test.js](tests/unit/opencode-zen-free-tier.test.js)
- [tests/unit/qoder-billing.test.js](tests/unit/qoder-billing.test.js)
- [tests/unit/qoder-context-tier.test.js](tests/unit/qoder-context-tier.test.js)
- [tests/unit/qoder-queue-stream.test.js](tests/unit/qoder-queue-stream.test.js)
- [tests/unit/qoder-queue.test.js](tests/unit/qoder-queue.test.js)
- [tests/unit/qoder.test.js](tests/unit/qoder.test.js)
- [tests/unit/vertex-location.test.js](tests/unit/vertex-location.test.js)

</details>



This page details various specialized executors within the 9Router system, focusing on their unique implementations, data flows, and key functionalities. These executors handle specific AI providers or tools, often requiring custom request/response transformations, authentication mechanisms, or session management.

## Qoder Executor (`QoderExecutor`)

The `QoderExecutor` [open-sse/executors/qoder.js:27-27]() is designed to interact with Qoder's COSY-signed inference endpoint at `api3.qoder.sh` [open-sse/executors/qoder.js:7-7](). It translates OpenAI-format chat requests into Qoder's specific request shape and unwraps Qoder's `{statusCodeValue, body}` SSE envelope back into plain OpenAI SSE.

### Implementation Details

The Qoder executor handles several complexities:
*   **COSY Authentication**: Qoder uses a proprietary COSY (RSA + AES + MD5 + ~17 Cosy-\* headers) authentication scheme [open-sse/executors/qoder.js:41-41](). The `buildCosyHeaders` function [open-sse/shared/qoder/cosy.js:1-1]() is responsible for generating these headers.
*   **Request Shape**: Qoder expects a non-trivial request body, including `chat_context` with mirrored `modelConfig`, a `business` block with stable IDs, and `system` text hoisted out of the messages array [open-sse/executors/qoder.js:13-14](). The `normalizeMessages` function [open-sse/executors/qoder.js:59-77]() handles this transformation.
*   **Model Configuration**: Per-model `model_config` is fetched live from `/algo/api/v2/model/list` and cached [open-sse/executors/qoder.js:38-38](). A missing entry is a hard error [open-sse/executors/qoder.js:19-20](). The `getQoderModelConfig` function manages this.
*   **Model Identifiers**: The executor strips the `qoder/` prefix from model identifiers [open-sse/executors/qoder.js:16-17]().
*   **Context Tiers**: Qoder supports context tiers. The executor can auto-escalate the context tier based on estimated prompt size using `resolveQoderContextTier` and `applyQoderContextTier` [open-sse/executors/qoder.js:52-52]().
*   **Attachments**: The `rewriteQoderMessageAttachments` function handles image uploads, uploading images to `/api/v2/image/upload` and sending the OSS URL [open-sse/executors/qoder.js:51-51]().

Diagram: Qoder Request and Response Data Flow Mapping (Natural Language to Code Entities)
```mermaid
graph TD
    ClientReq["OpenAIRequest"] --> QExec["QoderExecutor.execute()"];
    QExec --> PrepCred["prepareRequestCredentials()"];
    PrepCred --> ResCred["resolveQoderCredentials()"];
    ResCred --> GetCfg["getQoderModelConfig()"];
    GetCfg --> NormMsg["normalizeMessages()"];
    NormMsg --> RewriteAtt["rewriteQoderMessageAttachments()"];
    RewriteAtt --> CosyH["buildCosyHeaders()"];
    CosyH --> Fetcher["proxyAwareFetch()"];
    Fetcher --> Upstream["api3.qoder.sh/algo/api/v2/service/pro/sse/agent_chat_generation"];
    Upstream --> Coalescer["createQoderSseCoalescer()"];
    Coalescer --> PlainSSE["PlainOpenAISSE"];
```
Sources: [open-sse/executors/qoder.js:27-53](), [open-sse/shared/qoder/cosy.js:1-1](), [open-sse/services/qoderModels.js:38-38]()

## OpenCode / OpenCode-Go Executors

The `OpenCodeExecutor` [open-sse/executors/opencode.js:1-167]() and `OpenCodeGoExecutor` [open-sse/executors/opencode-go.js:113-186]() handle requests for the OpenCode and OpenCode Go platforms.

### OpenCode Executor

The `OpenCodeExecutor` manages session IDs using `stableSessionId` and `generateSessionId` [open-sse/executors/opencode.js:64-167](), maintaining long-lived canonical sessions per downstream identity to avoid triggering `429 FreeUsageLimitError` on rapid session churning [open-sse/executors/opencode.js:128-132](). It also enforces the OpenCode free-tier client fingerprint via `applyFingerprintTools` [open-sse/utils/opencodeFingerprint.js:1-56]().

### OpenCode-Go Executor

The `OpenCodeGoExecutor` [open-sse/executors/opencode-go.js:113-186]() supports multiple endpoints (`/v1/chat/completions`, `/v1/messages`, `/v1/responses`) depending on the model and `sourceFormat` [open-sse/providers/registry/opencode-go.js:28-38](). The `buildUrl` method dynamically selects the URL (such as `https://opencode.ai/zen/go/v1/responses` for Muse Spark models) [open-sse/executors/opencode-go.js:118-122]().

Diagram: OpenCodeGo Code Entity Routing Map
```mermaid
graph TD
    ClientReq["ClientRequest"] --> GoExec["OpenCodeGoExecutor.execute()"];
    GoExec --> GoPrep["OpenCodeGoExecutor.prepareRequestCredentials()"];
    GoPrep --> ResSess["resolveSessionId()"];
    ResSess --> GoUrl["OpenCodeGoExecutor.buildUrl()"];
    GoUrl -- isResponsesModel --> RespEp["https://opencode.ai/zen/go/v1/responses"];
    GoUrl -- default --> ChatEp["https://opencode.ai/zen/go/v1/chat/completions"];
    RespEp --> GoTrans["OpenCodeGoExecutor.transformRequest()"];
    ChatEp --> GoTrans;
    GoTrans --> NormResp["normalizeResponsesInput()"];
    NormResp --> GoHeaders["OpenCodeGoExecutor.buildHeaders()"];
    GoHeaders --> SessHead["x-opencode-session"];
    SessHead --> Fetcher["proxyAwareFetch()"];
```
Sources: [open-sse/executors/opencode.js:1-167](), [open-sse/executors/opencode-go.js:113-186](), [open-sse/providers/registry/opencode-go.js:28-38]()

## CommandCode Executor (`CommandCodeExecutor`)

The `CommandCodeExecutor` [open-sse/executors/commandcode.js:19-73]() interacts with `https://api.commandcode.ai/alpha/generate` [open-sse/executors/commandcode.js:8-8]().

### Implementation Details
*   **Authentication & Session**: Uses Bearer tokens and supplies an `x-session-id` header [open-sse/executors/commandcode.js:29-34]().
*   **NDJSON Streaming**: Upstream returns AI SDK v5 NDJSON without `data:` prefixes [open-sse/executors/commandcode.js:13-17](). The `inspectAndWrapCommandCodeResponse` function [open-sse/executors/commandcode.js:135-194]() and `commandCodeToOpenAIResponse` translator convert raw line chunks into OpenAI `chat.completion.chunk` SSE payloads.

Sources: [open-sse/executors/commandcode.js:19-73]()

## Kimchi Executor (`KimchiExecutor`)

The `KimchiExecutor` handles requests for the Kimchi platform.
*   **Authentication**: Supports both OAuth and API Key authentication [open-sse/providers/registry/kimchi.js:17-18]().
*   **Model Catalog**: Fetches live model metadata from `https://llm.kimchi.dev/v1/models/metadata`.

Sources: [open-sse/executors/kimchi.js:1-1]()

## Devin CLI Executor (`DevinCLIExecutor`)

The `DevinCLIExecutor` routes requests to local or remote Devin CLI instances at `http://127.0.0.1:3000/v1/chat/completions` [open-sse/providers/registry/devin-cli.js:20-20](). It injects headers and resolves persistent session IDs using `resolveSessionId`.

Sources: [open-sse/executors/devin-cli.js:1-1]()

## Grok CLI/Web Executors

Grok models are accessed via dedicated executors or multi-endpoint providers like OpenCode-Go [open-sse/providers/registry/opencode-go.js:76-86]() and through Grok CLI usage tracking services [open-sse/services/usage/grok-cli.js:1-1]().

Sources: [open-sse/providers/registry/opencode-go.js:76-86](), [open-sse/services/usage/grok-cli.js:1-1]()

## Xiaomi MiMo / MiMo-Free Executors

MiMo models (`mimo-v2.5`, `mimo-v2.6-pro`) are supported either natively via `mimo-free` executors or through OpenCode Go catalog mappings [open-sse/providers/registry/opencode-go.js:57-62]().

Sources: [open-sse/providers/registry/opencode-go.js:57-62]()

## Zed Executor (`ZedExecutor`)

The `ZedExecutor` handles integration with the Zed editor's AI endpoint (`https://api.zed.dev/v1/chat/completions`) [open-sse/providers/registry/zed.js:1-30](). It attaches Zed-specific headers and manages session persistence.

Sources: [open-sse/providers/registry/zed.js:1-30]()

## CodeBuddy Executors (`CodeBuddyIntlExecutor`, `CodeBuddyCNExecutor`)

CodeBuddy provides regional executors: `CodeBuddyIntlExecutor` and `CodeBuddyCNExecutor` [open-sse/executors/codebuddy-cn.js:1-89]().
*   **Reasoning Opt-in**: Supports client-controlled reasoning toggles.
*   **Session Management**: Resolves conversation identifiers via `resolveSessionId`.

Sources: [open-sse/executors/codebuddy-cn.js:1-89]()

## Vertex Executor (`VertexExecutor`)

The `VertexExecutor` manages requests to Google Cloud Vertex AI for both native Gemini models and partner models via global OpenAI-compatible endpoints [open-sse/executors/vertex.js:61-64]().
*   **Authentication**: Supports Service Account (SA) JSON and Application Default Credentials (ADC) [open-sse/executors/vertex.js:58-60]() to mint JWT assertions or refresh tokens.
*   **Project ID Resolution**: Dynamically discovers GCP `project_id` via probe error messages [open-sse/executors/vertex.js:32-49]().

Sources: [open-sse/executors/vertex.js:32-64]()

---

