<!-- source: DeepWiki mcp.deepwiki.com · repo cheaper-inference/OmniRoute · page 2 Request Pipeline & Routing Engine · fetched 2026-11-19 -->

# Request Pipeline & Routing Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.d/fixes/19262-oauth-session-spread-priority.md](changelog.d/fixes/19262-oauth-session-spread-priority.md)
- [config/quality/complexity-baseline.json](config/quality/complexity-baseline.json)
- [config/quality/eslint-suppressions.json](config/quality/eslint-suppressions.json)
- [config/quality/file-size-baseline.json](config/quality/file-size-baseline.json)
- [config/quality/quality-baseline.json](config/quality/quality-baseline.json)
- [open-sse/handlers/chatCore.ts](open-sse/handlers/chatCore.ts)
- [open-sse/services/accountFallback.ts](open-sse/services/accountFallback.ts)
- [open-sse/services/combo.ts](open-sse/services/combo.ts)
- [open-sse/services/combo/attemptLoopTypes.ts](open-sse/services/combo/attemptLoopTypes.ts)
- [open-sse/services/combo/comboAttemptLoop.ts](open-sse/services/combo/comboAttemptLoop.ts)
- [open-sse/services/combo/comboCompatFallback.ts](open-sse/services/combo/comboCompatFallback.ts)
- [open-sse/services/combo/comboPredicates.ts](open-sse/services/combo/comboPredicates.ts)
- [open-sse/services/combo/dispatchPrelude.ts](open-sse/services/combo/dispatchPrelude.ts)
- [open-sse/services/combo/executeTargetAttempt.ts](open-sse/services/combo/executeTargetAttempt.ts)
- [open-sse/services/combo/executeTargetClassify.ts](open-sse/services/combo/executeTargetClassify.ts)
- [open-sse/services/combo/executeTargetGates.ts](open-sse/services/combo/executeTargetGates.ts)
- [open-sse/services/combo/roundRobinCombo.ts](open-sse/services/combo/roundRobinCombo.ts)
- [open-sse/services/combo/runtimeUnits.ts](open-sse/services/combo/runtimeUnits.ts)
- [open-sse/services/combo/types.ts](open-sse/services/combo/types.ts)
- [open-sse/utils/streamErrorFormat.ts](open-sse/utils/streamErrorFormat.ts)
- [src/sse/handlers/chat.ts](src/sse/handlers/chat.ts)
- [src/sse/handlers/chatHelpers.ts](src/sse/handlers/chatHelpers.ts)
- [src/sse/services/auth.ts](src/sse/services/auth.ts)
- [stryker.conf.json](stryker.conf.json)
- [tests/unit/account-fallback-service.test.ts](tests/unit/account-fallback-service.test.ts)
- [tests/unit/chat-helpers.test.ts](tests/unit/chat-helpers.test.ts)
- [tests/unit/claude-stream-error-type-5185.test.ts](tests/unit/claude-stream-error-type-5185.test.ts)
- [tests/unit/combo-loop-safety-timer-cleanup.test.ts](tests/unit/combo-loop-safety-timer-cleanup.test.ts)
- [tests/unit/combo-pinned-connection-binding.test.ts](tests/unit/combo-pinned-connection-binding.test.ts)
- [tests/unit/combo-roundrobin-compat-fallback-6238.test.ts](tests/unit/combo-roundrobin-compat-fallback-6238.test.ts)
- [tests/unit/combo-transient-persisted-precedence.test.ts](tests/unit/combo-transient-persisted-precedence.test.ts)
- [tests/unit/combo/execute-target-attempt.test.ts](tests/unit/combo/execute-target-attempt.test.ts)
- [tests/unit/combo/execute-target-gates.test.ts](tests/unit/combo/execute-target-gates.test.ts)
- [tests/unit/combo/round-robin-combo.test.ts](tests/unit/combo/round-robin-combo.test.ts)
- [tests/unit/model-connid-prefix-normalization-6772.test.ts](tests/unit/model-connid-prefix-normalization-6772.test.ts)
- [tests/unit/oauth-session-spread-priority.test.ts](tests/unit/oauth-session-spread-priority.test.ts)
- [tests/unit/repro-combo-persisted-cooldown-preskip.test.ts](tests/unit/repro-combo-persisted-cooldown-preskip.test.ts)
- [tests/unit/sse-auth.test.ts](tests/unit/sse-auth.test.ts)
- [tests/unit/stream-invalid-request-status.test.ts](tests/unit/stream-invalid-request-status.test.ts)

</details>



## Purpose and scope

This page summarizes how a chat request moves through OmniRoute’s HTTP handlers, chat execution path, routing and resilience layers, and response handling. It is a parent-page overview; implementation details are covered in the linked child pages. The chat handler imports `handleChatCore`, combo routing, and resilience-related services, while `chatCore.ts` imports translation and streaming components. [src/sse/handlers/chatHelpers.ts:27-29]()[src/sse/handlers/chat.ts:56-62]()[open-sse/handlers/chatCore.ts:50-53]()[open-sse/handlers/chatCore.ts:112-114]()

Sources: [src/sse/handlers/chatHelpers.ts](), [src/sse/handlers/chat.ts](), [open-sse/handlers/chatCore.ts]()

## API Entrypoints (v1 Endpoints)

OmniRoute’s API surface includes OpenAI-, Anthropic-, and Gemini-compatible endpoints for chat and other request types. The chat handler is reached through the application’s API routing layer; the prior page identifies `src/app/api/v1/chat/completions/route.ts` as the chat-completions route. [src/app/api/v1/chat/completions/route.ts:113-114]()

For details, see [API Entrypoints (v1 Endpoints)](#2.1).

Sources: [src/app/api/v1/chat/completions/route.ts]()

## Chat Core Execution

The chat handler imports `handleChatCore` for core request processing. `chatCore.ts` brings together request setup, translation, streaming, non-streaming response handling, request logging, and other helpers; this page treats those as pipeline stages rather than detailing their individual gates. [src/sse/handlers/chatHelpers.ts:27-29]()[open-sse/handlers/chatCore.ts:12-13]()[open-sse/handlers/chatCore.ts:50-53]()[open-sse/handlers/chatCore.ts:112-114]()[open-sse/handlers/chatCore.ts:123-139]()

For details, see [Chat Core Execution](#2.2).

Sources: [src/sse/handlers/chatHelpers.ts](), [open-sse/handlers/chatCore.ts]()

## Combos & Auto-Routing

The chat handler imports `handleComboChat` from `open-sse/services/combo.ts`. That service supports multiple routing strategies and connects target resolution, auto-routing, and attempt execution; individual strategy and retry behavior are outside this overview. [src/sse/handlers/chat.ts:56-59]()[open-sse/services/combo.ts:1-5]()[open-sse/services/combo.ts:143-169]()

For details, see [Combos & Auto-Routing](#2.3).

Sources: [src/sse/handlers/chat.ts](), [open-sse/services/combo.ts]()

## Resilience: Breakers, Cooldowns & Quotas

Resilience mechanisms interact with routing and provider availability: the combo service imports circuit-breaker and quota-preflight components, while `accountFallback.ts` imports breaker management, resilience settings, and 429 classification. Together, these modules provide the surrounding infrastructure for handling failures and availability signals during routing. [open-sse/services/combo.ts:36-40]()[open-sse/services/accountFallback.ts:34-53]()

For details, see [Resilience: Breakers, Cooldowns & Quotas](#2.4).

Sources: [open-sse/services/combo.ts](), [open-sse/services/accountFallback.ts]()

## Streaming & SSE Pipeline

The chat core imports `runStreamingResponse` and `runStreamingTail` as streaming-related components, alongside a stream controller and stream-failure finalization utilities. Streaming is one response path; non-streaming response handling is imported separately. [open-sse/handlers/chatCore.ts:50-53]()[open-sse/handlers/chatCore.ts:119-120]()[open-sse/handlers/chatCore.ts:138-139]()

For details, see [Streaming & SSE Pipeline](#2.5).

Sources: [open-sse/handlers/chatCore.ts]()

## Protocol Translators

The chat core imports `translateRequest` and format definitions from the translator layer. The translator sits between request handling and provider execution; protocol-specific conversions and compatibility behavior are covered in the child page. [open-sse/handlers/chatCore.ts:112-116]()

For details, see [Protocol Translators](#2.6).

Sources: [open-sse/handlers/chatCore.ts]()

## Request Pipeline Flow

The diagram connects the user-visible request journey to the handler and service names in the codebase. The chat handler imports `handleChatCore` and `handleComboChat`; the chat core imports translation and streaming helpers. [src/sse/handlers/chatHelpers.ts:27-29]()[src/sse/handlers/chat.ts:56-59]()[open-sse/handlers/chatCore.ts:50-53]()[open-sse/handlers/chatCore.ts:112-114]()

**Diagram: High-Level Request Flow**

```mermaid
graph TD
    Client["Client chat request"] --> API["v1 API route"]
    API --> ChatHandler["src/sse/handlers/chat.ts"]
    ChatHandler --> ChatCore["open-sse/handlers/chatCore.ts"]
    ChatCore --> Translation["translateRequest"]
    ChatHandler --> Combo["open-sse/services/combo.ts"]
    Combo --> Resilience["open-sse/services/accountFallback.ts"]
    Combo --> Upstream["Provider executor and upstream"]
    Upstream --> ChatCore
    ChatCore --> Streaming["runStreamingResponse"]
    ChatCore --> NonStreaming["runNonStreamingResponse"]
    Streaming --> ClientResponse["Client response"]
    NonStreaming --> ClientResponse
```

Sources: [src/sse/handlers/chatHelpers.ts](), [src/sse/handlers/chat.ts](), [open-sse/handlers/chatCore.ts](), [open-sse/services/combo.ts](), [open-sse/services/accountFallback.ts]()

## Core Components and Their Interactions

This diagram maps pipeline concepts to code entities. The handler imports combo routing and turn-execution context; the chat core imports request setup, translation, provider-request execution, and response handlers. [src/sse/handlers/chat.ts:56-66]()[open-sse/handlers/chatCore.ts:12-13]()[open-sse/handlers/chatCore.ts:112-114]()[open-sse/handlers/chatCore.ts:137-139]()

**Diagram: Pipeline Concepts Mapped to Code Entities**

```mermaid
graph LR
    Request["HTTP chat request"] --> Entry["src/sse/handlers/chat.ts"]
    Entry --> Core["handleChatCore"]
    Core --> Setup["resolveChatCoreRequestSetup"]
    Core --> Translate["translateRequest"]
    Entry --> Routing["handleComboChat"]
    Routing --> Candidates["scoreAutoTargets"]
    Routing --> Attempts["dispatchWithCooldownRetry"]
    Attempts --> Attempt["executeTargetAttempt"]
    Attempt --> Fallback["open-sse/services/accountFallback.ts"]
    Attempt --> Execute["executeProviderRequestLeaf"]
    Execute --> Provider["Provider executor"]
    Provider --> Stream["runStreamingResponse"]
    Provider --> Parse["runNonStreamingResponse"]
    Stream --> Response["HTTP response"]
    Parse --> Response
```

Sources: [src/sse/handlers/chat.ts](), [open-sse/handlers/chatCore.ts](), [open-sse/services/combo.ts](), [open-sse/services/combo/executeTargetAttempt.ts](), [open-sse/services/accountFallback.ts]()

---

