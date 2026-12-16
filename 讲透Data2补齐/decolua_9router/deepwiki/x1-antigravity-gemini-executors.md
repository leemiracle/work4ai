<!-- source: DeepWiki mcp.deepwiki.com · repo decolua/9router · extra page Antigravity & Gemini Executors · fetched 2026-11-22 -->

# Antigravity & Gemini Executors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [open-sse/executors/antigravity.js](open-sse/executors/antigravity.js)
- [open-sse/handlers/ttsProviders/gemini.js](open-sse/handlers/ttsProviders/gemini.js)
- [open-sse/providers/registry/antigravity.js](open-sse/providers/registry/antigravity.js)
- [open-sse/providers/registry/gemini.js](open-sse/providers/registry/gemini.js)
- [open-sse/providers/shared.js](open-sse/providers/shared.js)
- [open-sse/services/usage/antigravity-weekly.js](open-sse/services/usage/antigravity-weekly.js)
- [open-sse/services/usage/google.js](open-sse/services/usage/google.js)
- [open-sse/translator/formats/gemini.js](open-sse/translator/formats/gemini.js)
- [open-sse/translator/index.js](open-sse/translator/index.js)
- [open-sse/translator/request/antigravity-to-openai.js](open-sse/translator/request/antigravity-to-openai.js)
- [open-sse/translator/request/openai-to-gemini.js](open-sse/translator/request/openai-to-gemini.js)
- [open-sse/translator/response/gemini-to-openai.js](open-sse/translator/response/gemini-to-openai.js)
- [src/mitm/antigravityIdeVersion.js](src/mitm/antigravityIdeVersion.js)
- [src/sse/services/antigravityQuota.js](src/sse/services/antigravityQuota.js)
- [tests/translator/bugs-antigravity.test.js](tests/translator/bugs-antigravity.test.js)
- [tests/unit/antigravity-ide-version.test.js](tests/unit/antigravity-ide-version.test.js)
- [tests/unit/antigravity-mitm.test.js](tests/unit/antigravity-mitm.test.js)
- [tests/unit/antigravity-quota-gemini-3.6.test.js](tests/unit/antigravity-quota-gemini-3.6.test.js)
- [tests/unit/antigravity-quota-gemini-3.7.test.js](tests/unit/antigravity-quota-gemini-3.7.test.js)
- [tests/unit/antigravity-quota-gemini-3.8.test.js](tests/unit/antigravity-quota-gemini-3.8.test.js)
- [tests/unit/antigravity-quota-routing.test.js](tests/unit/antigravity-quota-routing.test.js)
- [tests/unit/antigravity-retry-hook.test.js](tests/unit/antigravity-retry-hook.test.js)
- [tests/unit/antigravity-usage-headers.test.js](tests/unit/antigravity-usage-headers.test.js)
- [tests/unit/antigravity-weekly-dashboard.test.js](tests/unit/antigravity-weekly-dashboard.test.js)
- [tests/unit/antigravity-weekly-quota.test.js](tests/unit/antigravity-weekly-quota.test.js)
- [tests/unit/gemini-4-argon.test.js](tests/unit/gemini-4-argon.test.js)
- [tests/unit/gemini-contents-normalization.test.js](tests/unit/gemini-contents-normalization.test.js)
- [tests/unit/gemini-schema-array-items-predicate.test.js](tests/unit/gemini-schema-array-items-predicate.test.js)
- [tests/unit/gemini-tts.test.js](tests/unit/gemini-tts.test.js)
- [tests/unit/gemini-unknown-schema-fields.test.js](tests/unit/gemini-unknown-schema-fields.test.js)
- [tests/unit/multimodal-drop-lock.test.js](tests/unit/multimodal-drop-lock.test.js)

</details>



This page details the implementation of `AntigravityExecutor`, the Gemini format translation pipeline, quota routing mechanisms, and retry hooks within the 9Router system. It covers request transformations, IDE header spoofing, tool call ID uniquification, and transient error recovery.

Sources: [open-sse/executors/antigravity.js:1-175](), [open-sse/providers/registry/antigravity.js:1-108]()

## Antigravity Executor Implementation

The `AntigravityExecutor` is a specialized subclass of `BaseExecutor` designed to communicate with Google's Antigravity API endpoints (`https://daily-cloudcode-pa.googleapis.com`) using official IDE client metadata and credentials [open-sse/executors/antigravity.js:113-116](), [open-sse/providers/registry/antigravity.js:22]().

```mermaid
graph TD
    ClientReq[""ClientRequest""] -->|"POST /v1/chat/completions"| RouterEngine[""RouterEngine""];
    RouterEngine -->|"execute()"| AntigravityExecutor[""AntigravityExecutor (open-sse/executors/antigravity.js:113)""];
    AntigravityExecutor -->|"transformRequest()"| OpenaiToGemini[""openaiToGeminiBase (open-sse/translator/request/openai-to-gemini.js:76)""];
    AntigravityExecutor -->|"buildUrl()"| ApiEndpoint[""Antigravity /v1internal API""];
    ApiEndpoint -->|"Response Stream"| GeminiToOpenAI[""geminiToOpenAIResponse (open-sse/translator/response/gemini-to-openai.js:41)""];
    GeminiToOpenAI -->|"OpenAI Chunks"| ClientReq;
```
**Title: Antigravity Executor Natural Language to Code Entity Flow**
Sources: [open-sse/executors/antigravity.js:113-116](), [open-sse/translator/request/openai-to-gemini.js:76](), [open-sse/translator/response/gemini-to-openai.js:41]()

### Key Methods & Request Transformation

The `transformRequest` method prepares and normalizes payloads for the Antigravity backend [open-sse/executors/antigravity.js:172]() through several steps:
1. **Project ID Generation**: Resolves or generates a `projectId` from credentials [open-sse/executors/antigravity.js:173]().
2. **Image Model Detection**: Identifies image generation models using `isImageModel` and applies aspect ratios via `parseImageConfig` [open-sse/executors/antigravity.js:66-90]().
3. **IDE Request ID Construction**: Generates an `ideRequestId` via `buildIdeRequestId` matching the pattern `agent/<conversationId>/<timestamp>/<trajectoryId>/<step>` [open-sse/executors/antigravity.js:100-111]().
4. **Blacklisted Field Removal**: Strips Gemini-incompatible fields (`output_config`, `thinking`, `reasoning_effort`, `enable_thinking`) via `stripBlacklisted` [open-sse/executors/antigravity.js:43-56]().
5. **Tool Name Sanitization**: Cleans function names using `sanitizeFunctionName` to meet Gemini's character constraints (`[a-zA-Z_][a-zA-Z0-9_.:\-]{0,63}`) [open-sse/executors/antigravity.js:13-18]().

The `buildUrl` method conditionally selects `streamGenerateContent?alt=sse` or `generateContent` based on streaming flags and model types [open-sse/executors/antigravity.js:153-160](). The `buildHeaders` method injects Bearer tokens and the official IDE user agent [open-sse/executors/antigravity.js:164-170](), [open-sse/providers/shared.js:101]().

Sources: [open-sse/executors/antigravity.js:1-175](), [open-sse/providers/shared.js:96-102]()

## Gemini Request & Response Translation Pipeline

Translating requests and responses between OpenAI and Gemini formats relies on dedicated transformer modules.

```mermaid
graph TD
    ReqBody[""OpenAIRequest""] --> TranslateFn[""openaiToGeminiBase (open-sse/translator/request/openai-to-gemini.js:76)""];
    TranslateFn --> Uniquifier[""createToolCallIdUniquifier (open-sse/translator/request/openai-to-gemini.js:57)""];
    Uniquifier --> GeminiPayload[""GeminiContentsAndConfig""];
    
    GeminiChunk[""GeminiSSEChunk""] --> ParserFn[""geminiToOpenAIResponse (open-sse/translator/response/gemini-to-openai.js:41)""];
    ParserFn --> Signatures[""storeGeminiThoughtSignature (open-sse/services/thoughtSignatureStore.js:9)""];
    ParserFn --> EmitCall[""emitFunctionCall (open-sse/translator/response/gemini-to-openai.js:17)""];
    Signatures --> OpenAIChunks[""OpenAIStreamDeltas""];
    EmitCall --> OpenAIChunks;
```
**Title: Gemini Translation Pipeline Code Entities**
Sources: [open-sse/translator/request/openai-to-gemini.js:57-76](), [open-sse/translator/response/gemini-to-openai.js:9-41]()

### Request Translation (`openaiToGeminiBase`)

The `openaiToGeminiBase` function maps OpenAI chat completion structures into Gemini-compatible payloads [open-sse/translator/request/openai-to-gemini.js:76](). Key behaviors include:
* Extracting sampling parameters (`temperature`, `top_p`, `top_k`) when permitted by model capabilities [open-sse/translator/request/openai-to-gemini.js:85-95]().
* Converting system messages into `systemInstruction` objects and user/assistant turns into Gemini `contents` parts [open-sse/translator/request/openai-to-gemini.js:140-190]().
* Employing `createToolCallIdUniquifier` to ensure function call IDs remain unique across long agent sessions, avoiding upstream `400 INVALID_ARGUMENT` errors [open-sse/translator/request/openai-to-gemini.js:57-74]().

Sources: [open-sse/translator/request/openai-to-gemini.js:1-179]()

### Response Translation (`geminiToOpenAIResponse`)

The `geminiToOpenAIResponse` function processes inbound Gemini or Antigravity streaming chunks and translates them to OpenAI chat completion deltas [open-sse/translator/response/gemini-to-openai.js:41]().
* Manages thought signatures through `storeGeminiThoughtSignature` to preserve model reasoning states for tool execution turns [open-sse/translator/response/gemini-to-openai.js:9-26]().
* Converts Gemini `functionCall` structures into OpenAI `tool_calls` via `emitFunctionCall` [open-sse/translator/response/gemini-to-openai.js:17-38]().

Sources: [open-sse/translator/response/gemini-to-openai.js:1-156]()

## Retry Hooks & Quota Error Handling

The `AntigravityExecutor` implements `parseError` to inspect failed API responses and extract precise quota reset timings [open-sse/executors/antigravity.js:119]().

1. **Quota Reset Parsing**: Inspects HTTP `429` and `409` error bodies, extracting `quotaResetTimeStamp` or `retryDelay` from error details to establish precise backoff windows [open-sse/executors/antigravity.js:120-147]().
2. **Transient Error Patterns**: Matches error bodies against `ANTIGRAVITY_TRANSIENT_ERROR_PATTERNS` (detecting high traffic warnings, agent execution termination errors, capacity issues, or timeouts) [open-sse/executors/antigravity.js:25-33]().
3. **Transient Status Codes**: Evaluates server error statuses (`ANTIGRAVITY_TRANSIENT_STATUSES`) including `500`, `502`, `503`, and `504` to trigger automatic retries [open-sse/executors/antigravity.js:35-40]().

Sources: [open-sse/executors/antigravity.js:20-56](), [open-sse/executors/antigravity.js:119-151]()

---

