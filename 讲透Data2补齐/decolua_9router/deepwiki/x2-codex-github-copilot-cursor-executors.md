<!-- source: DeepWiki mcp.deepwiki.com · repo decolua/9router · extra page Codex, GitHub Copilot & Cursor Executors · fetched 2026-11-22 -->

# Codex, GitHub Copilot & Cursor Executors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/9router.png](images/9router.png)
- [open-sse/AGENTS.md](open-sse/AGENTS.md)
- [open-sse/executors/codex.js](open-sse/executors/codex.js)
- [open-sse/executors/cursor.js](open-sse/executors/cursor.js)
- [open-sse/executors/github.js](open-sse/executors/github.js)
- [open-sse/providers/registry/cursor.js](open-sse/providers/registry/cursor.js)
- [open-sse/providers/registry/github.js](open-sse/providers/registry/github.js)
- [open-sse/providers/registry/opencode-zen.js](open-sse/providers/registry/opencode-zen.js)
- [open-sse/rtk/index.js](open-sse/rtk/index.js)
- [open-sse/services/cursorModels.js](open-sse/services/cursorModels.js)
- [open-sse/services/usage/cursor.js](open-sse/services/usage/cursor.js)
- [open-sse/translator/concerns/message.js](open-sse/translator/concerns/message.js)
- [open-sse/translator/formats.js](open-sse/translator/formats.js)
- [open-sse/translator/request/claude-to-openai.js](open-sse/translator/request/claude-to-openai.js)
- [open-sse/translator/request/gemini-to-openai.js](open-sse/translator/request/gemini-to-openai.js)
- [open-sse/translator/request/openai-responses.js](open-sse/translator/request/openai-responses.js)
- [open-sse/translator/request/openai-to-cursor.js](open-sse/translator/request/openai-to-cursor.js)
- [open-sse/utils/codexToolSchema.js](open-sse/utils/codexToolSchema.js)
- [open-sse/utils/cursorChecksum.js](open-sse/utils/cursorChecksum.js)
- [open-sse/utils/cursorProtobuf.js](open-sse/utils/cursorProtobuf.js)
- [open-sse/utils/requestLogger.js](open-sse/utils/requestLogger.js)
- [tests/translator/bugs-codexCli-responses.test.js](tests/translator/bugs-codexCli-responses.test.js)
- [tests/unit/codex-tool-normalization.test.js](tests/unit/codex-tool-normalization.test.js)
- [tests/unit/cursor-agent-exec-request.test.js](tests/unit/cursor-agent-exec-request.test.js)
- [tests/unit/cursor-agent-proto.test.js](tests/unit/cursor-agent-proto.test.js)
- [tests/unit/cursor-auto-model.test.js](tests/unit/cursor-auto-model.test.js)
- [tests/unit/cursor-usage.test.js](tests/unit/cursor-usage.test.js)
- [tests/unit/dashscope-claude-cache.test.js](tests/unit/dashscope-claude-cache.test.js)
- [tests/unit/gemini-request-tool-results.test.js](tests/unit/gemini-request-tool-results.test.js)
- [tests/unit/github-claude-5-5-thinking.test.js](tests/unit/github-claude-5-5-thinking.test.js)
- [tests/unit/github-model-catalog.test.js](tests/unit/github-model-catalog.test.js)
- [tests/unit/github-responses-routing.test.js](tests/unit/github-responses-routing.test.js)
- [tests/unit/opencode-zen-models.test.js](tests/unit/opencode-zen-models.test.js)
- [tests/unit/rtk-cursor-pretranslate.test.js](tests/unit/rtk-cursor-pretranslate.test.js)
- [tests/unit/rtkKiro.test.js](tests/unit/rtkKiro.test.js)

</details>



## Purpose and scope

This section documents three specialized executor paths: Codex’s Responses API request normalization, GitHub Copilot’s model-dependent endpoint routing, and Cursor’s protobuf-based AgentService request path. It focuses on the implementation details visible in the executor modules and related translators, provider metadata, and tests. [open-sse/executors/codex.js:1-139]()

Sources: [open-sse/executors/codex.js:1-139]()

## Codex (Responses API) Executor

The Codex executor module contains Responses API-specific request helpers, including system-role conversion, stored-item reference removal, tool normalization, and cache-session resolution. Its imports also connect the path to the Responses input normalizer, image handling, model configuration, thinking-level configuration, credential refresh, session management, and tool-schema sanitization. [open-sse/executors/codex.js:1-16]()

### Request normalization

The module’s helpers address several Responses API request constraints:

1. `convertSystemToDeveloperRole` changes `role: "system"` to `role: "developer"` for ordinary message items in `body.input`. [open-sse/executors/codex.js:53-61]()
2. `stripStoredItemReferences` removes string inputs matching the server-generated ID prefixes `rs_`, `fc_`, `resp_`, and `msg_`; it also removes `item_reference` entries and matching object IDs, with an optional exception for a developer `msg_` prefix. [open-sse/executors/codex.js:33-75]()
3. `normalizeCodexTools` filters invalid tool entries and converts function-tool shapes into flat Responses-style function objects. It retains `custom` tools and a set of hosted tool types, handles namespace tools, and removes `tool_choice` when it names an unknown function. [open-sse/executors/codex.js:36-44]()[open-sse/executors/codex.js:77-132]()
4. Function parameter schemas are passed through `stripCodexUnsupportedPatterns`; the helper’s caller records removed patterns and logs when it has stripped any. [open-sse/executors/codex.js:81-123]()
5. `RESPONSES_API_ALLOWLIST` enumerates accepted top-level fields, including `model`, `input`, `instructions`, `tools`, `tool_choice`, `reasoning`, and `text`. The supplied excerpt defines the allowlist but does not show the code that applies it. [open-sse/executors/codex.js:46-51]()

The module also defines SSE-body error-pattern groups: some indicate a retry on the same account, while capacity patterns indicate account fallback. The shown excerpt defines these patterns but does not include the retry-handling call sites. [open-sse/executors/codex.js:17-27]()

Sources: [open-sse/executors/codex.js:17-27]()[open-sse/executors/codex.js:33-132]()

### Responses input translation

The `openaiResponsesToOpenAIRequest` translator converts a Responses-shaped request (`input` and optional `instructions`) into Chat Completions-shaped `messages`. It adds `instructions` as a system message, normalizes the input items, and processes message, function-call, function-output, additional-tool, and reasoning items. Message content maps Responses `input_text` and `output_text` blocks to OpenAI text blocks and `input_image` blocks to `image_url` blocks. [open-sse/translator/request/openai-responses.js:19-42]()[open-sse/translator/request/openai-responses.js:64-103]()

Function and custom-tool calls are accumulated into assistant `tool_calls`; tool outputs become tool-role messages. Reasoning text and encrypted continuity content are buffered and attached to the next assistant message or tool-call message. [open-sse/translator/request/openai-responses.js:44-62]()[open-sse/translator/request/openai-responses.js:104-162]()

Sources: [open-sse/translator/request/openai-responses.js:19-62]()[open-sse/translator/request/openai-responses.js:64-162]()

### Diagram: Codex request concerns mapped to code entities

```mermaid
flowchart TD
    A["Codex Responses request"] --> B["body.input"]
    B --> C["convertSystemToDeveloperRole"]
    C --> D["stripStoredItemReferences"]
    D --> E["normalizeCodexTools"]
    E --> F["stripCodexUnsupportedPatterns"]
    F --> G["RESPONSES_API_ALLOWLIST"]
    G --> H["Codex Responses payload"]
```

Sources: [open-sse/executors/codex.js:33-51]()[open-sse/executors/codex.js:53-132]()

### Verification coverage

The Codex tool-normalization tests instantiate `CodexExecutor` and call `transformRequest`. They check that strict flags and structured `text.format` schemas survive, that hosted and namespace tools are retained, and that unsupported Unicode-property patterns are stripped without mutating the caller’s schema. [tests/unit/codex-tool-normalization.test.js:3-20]()[tests/unit/codex-tool-normalization.test.js:22-173]()

Sources: [tests/unit/codex-tool-normalization.test.js:3-20]()[tests/unit/codex-tool-normalization.test.js:22-173]()

## GitHub Copilot Executor

`GithubExecutor` extends `BaseExecutor`, initializes with the `github` provider configuration, and maintains a `knownCodexModels` set used by its endpoint selection logic. [open-sse/executors/github.js:16-20]()

The GitHub provider registry declares `/chat/completions`, `/responses`, and `/v1/messages` transport URLs. It is categorized as OAuth and includes provider-level headers and a static model list; the registry comments explain that Claude routing is determined at request time rather than by a static target-format field. [open-sse/providers/registry/github.js:1-42]()[open-sse/providers/registry/github.js:61-77]()

### Routing logic

`GithubExecutor.execute` selects a route from the requested model:

- Claude-named models match `isClaudeModel` and are dispatched to `executeWithMessagesEndpoint`, the Anthropic-native `/v1/messages` route. [open-sse/executors/github.js:22-30]()[open-sse/executors/github.js:123-133]()
- Models in `knownCodexModels` use `executeWithResponsesEndpoint` only when `supportsResponsesEndpoint` permits it. That check excludes model names containing `gemini` or `claude`. [open-sse/executors/github.js:113-121]()[open-sse/executors/github.js:135-140]()
- Other requests are sanitized for the Chat Completions endpoint and passed to `super.execute`. The sanitizer preserves text and image URL parts, serializes other content parts as text, and sets content to `null` if no usable parts remain. [open-sse/executors/github.js:56-91]()[open-sse/executors/github.js:142-150]()

The executor builds Copilot request headers using the Copilot token or access token and supplies editor, integration, API-version, request-ID, and streaming-accept headers. [open-sse/executors/github.js:36-54]()

Sources: [open-sse/executors/github.js:22-54]()[open-sse/executors/github.js:56-91]()[open-sse/executors/github.js:113-150]()

### Request parameter handling

`transformRequest` changes `max_tokens` to `max_completion_tokens` for model names matching the executor’s newer-model pattern, removes `reasoning_effort: "none"`, and invokes `stripUnsupportedParams("github", model, transformed)`. [open-sse/executors/github.js:93-111]()

For Claude requests, the shared Claude-to-OpenAI translator maps Claude messages and tool schemas into OpenAI-compatible messages and function tools. It also maps reasoning-effort inputs and repairs missing tool responses by inserting a tool message with `[No response received]`. [open-sse/translator/request/claude-to-openai.js:13-112]()[open-sse/translator/request/claude-to-openai.js:115-149]()

Sources: [open-sse/executors/github.js:93-111]()[open-sse/translator/request/claude-to-openai.js:13-112]()[open-sse/translator/request/claude-to-openai.js:115-149]()

### Diagram: Copilot model names and executor routes

```mermaid
flowchart TD
    A["GitHub Copilot model"] --> B["GithubExecutor.execute"]
    B --> C{"isClaudeModel"}
    C -->|"yes"| D["executeWithMessagesEndpoint"]
    C -->|"no"| E{"knownCodexModels and supportsResponsesEndpoint"}
    E -->|"yes"| F["executeWithResponsesEndpoint"]
    E -->|"no"| G["sanitizeMessagesForChatCompletions"]
    G --> H["BaseExecutor.execute"]
    D --> I["registry/github.js messagesUrl"]
    F --> J["registry/github.js responsesUrl"]
    H --> K["registry/github.js baseUrl"]
```

Sources: [open-sse/executors/github.js:28-33]()[open-sse/executors/github.js:123-150]()[open-sse/providers/registry/github.js:18-21]()

### Provider model metadata and tests

The static GitHub registry includes GPT, Claude, Gemini, and other chat-model entries, as well as embedding entries. Its comments state that the live Copilot catalog remains authoritative and that Claude route selection is based on the model name at request time. [open-sse/providers/registry/github.js:44-88]()

The model-catalog tests verify fallback model validity, the default model, separation of embedding models, and the absence of a static target format for Claude entries. [tests/unit/github-model-catalog.test.js:10-50]()

Sources: [open-sse/providers/registry/github.js:44-88]()[tests/unit/github-model-catalog.test.js:10-50]()

## Cursor Executor

The Cursor executor module imports protobuf and ConnectRPC helpers from `cursorProtobuf.js`, checksum-based header construction from `cursorChecksum.js`, model-resolution helpers, usage estimation, SSE utilities, and proxy-aware fetching. It also defines the AgentService RPC path `/agent.v1.AgentService/Run` and protobuf field wire-type helpers. [open-sse/executors/cursor.js:1-23]()[open-sse/executors/cursor.js:42-66]()

The module detects cloud environments and conditionally imports Node’s `http2` module outside those environments. [open-sse/executors/cursor.js:25-40]()

### AgentService request construction

`isAgentCapableRequest` accepts nonempty message arrays whose content is text-only or absent; image-containing parts are not accepted by this AgentService path. [open-sse/executors/cursor.js:81-90]()

`buildAgentRunFrame` builds an AgentService request from messages, model, tools, and optional reasoning effort. It folds system-role text into the current user message, encodes earlier messages as conversation history, attaches a UUID and selected-context/mode fields to the user message, maps reasoning effort values, encodes MCP tools, and includes both model details and requested-model fields in the run request. [open-sse/executors/cursor.js:114-176]()

Assistant tool calls and tool results in historical messages are serialized as text markers by `encodeHistoryMessage`. [open-sse/executors/cursor.js:92-112]()

Sources: [open-sse/executors/cursor.js:25-66]()[open-sse/executors/cursor.js:81-112]()[open-sse/executors/cursor.js:114-176]()

### Protobuf and checksum components

The executor imports `generateCursorBody`, `encodeField`, `wrapConnectRPCFrame`, `decodeMessage`, and `parseConnectRPCFrame` for protobuf and ConnectRPC processing. It imports `buildCursorHeaders` for Cursor request headers. The supplied excerpt shows these dependencies and the AgentService frame-building helpers, but does not show the implementations of those imported utilities or the executor’s complete transport and response-processing methods. [open-sse/executors/cursor.js:4-15]()

Sources: [open-sse/executors/cursor.js:4-15]()

### Diagram: Cursor AgentService data path

```mermaid
flowchart TD
    A["OpenAI-style messages"] --> B["isAgentCapableRequest"]
    B --> C["buildAgentRunFrame"]
    C --> D["encodeHistoryMessage"]
    C --> E["encodeMcpTools"]
    C --> F["RequestedModel and ModelDetails"]
    D --> G["runRequest protobuf"]
    E --> G
    F --> G
    G --> H["AgentService Run"]
    H --> I["Cursor ConnectRPC response frames"]
```

Sources: [open-sse/executors/cursor.js:81-112]()[open-sse/executors/cursor.js:114-176]()

### AgentService behavior tests

The Cursor AgentService tests exercise `CursorExecutor.executeAgent` with stubbed stream frames. They verify reasoning-effort encoding, error handling for empty turns, handling of request-context execution requests, and that client tools are not echoed in the request-context acknowledgment. [tests/unit/cursor-agent-exec-request.test.js:33-73]()[tests/unit/cursor-agent-exec-request.test.js:75-150]()

The tests also check that an unsupported execution request is not rendered as assistant content and that the surrounding text deltas remain in the response. [tests/unit/cursor-agent-exec-request.test.js:152-165]()

Sources: [tests/unit/cursor-agent-exec-request.test.js:33-73]()[tests/unit/cursor-agent-exec-request.test.js:75-165]()

---

