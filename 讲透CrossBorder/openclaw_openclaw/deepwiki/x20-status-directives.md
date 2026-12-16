<!-- source: DeepWiki mcp.deepwiki.com · repo openclaw/openclaw · extra page Status & Directives · fetched 2026-11-17 -->

# Status & Directives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/concepts/streaming.md](docs/concepts/streaming.md)
- [docs/plugins/sdk-channel-plugins/message-adapter.md](docs/plugins/sdk-channel-plugins/message-adapter.md)
- [extensions/discord/src/config-ui-hints.ts](extensions/discord/src/config-ui-hints.ts)
- [extensions/discord/src/draft-stream.ts](extensions/discord/src/draft-stream.ts)
- [extensions/discord/src/monitor/message-handler.draft-preview.rest.test.ts](extensions/discord/src/monitor/message-handler.draft-preview.rest.test.ts)
- [extensions/discord/src/monitor/message-handler.draft-preview.ts](extensions/discord/src/monitor/message-handler.draft-preview.ts)
- [extensions/discord/src/monitor/message-handler.process.draft-final.test.ts](extensions/discord/src/monitor/message-handler.process.draft-final.test.ts)
- [packages/markdown-core/src/code-spans.test.ts](packages/markdown-core/src/code-spans.test.ts)
- [packages/markdown-core/src/fences.test.ts](packages/markdown-core/src/fences.test.ts)
- [packages/markdown-core/src/fences.ts](packages/markdown-core/src/fences.ts)
- [packages/markdown-core/src/reasoning-tag-parser.ts](packages/markdown-core/src/reasoning-tag-parser.ts)
- [packages/markdown-core/src/reasoning-tag-syntax.ts](packages/markdown-core/src/reasoning-tag-syntax.ts)
- [packages/markdown-core/src/reasoning-tags.ts](packages/markdown-core/src/reasoning-tags.ts)
- [packages/tool-call-repair/src/payload.ts](packages/tool-call-repair/src/payload.ts)
- [packages/tool-call-repair/src/protection-fast-path.ts](packages/tool-call-repair/src/protection-fast-path.ts)
- [scripts/bench-duplicate-paragraphs.mts](scripts/bench-duplicate-paragraphs.mts)
- [scripts/bench-inbound-metadata-stream.mts](scripts/bench-inbound-metadata-stream.mts)
- [scripts/perf/text-projection-append-measure.ts](scripts/perf/text-projection-append-measure.ts)
- [src/agents/embedded-agent-block-chunker.tables.test.ts](src/agents/embedded-agent-block-chunker.tables.test.ts)
- [src/agents/embedded-agent-block-chunker.tables.ts](src/agents/embedded-agent-block-chunker.tables.ts)
- [src/agents/embedded-agent-block-chunker.test.ts](src/agents/embedded-agent-block-chunker.test.ts)
- [src/agents/embedded-agent-block-chunker.ts](src/agents/embedded-agent-block-chunker.ts)
- [src/agents/embedded-agent-helpers.sanitizeuserfacingtext.test.ts](src/agents/embedded-agent-helpers.sanitizeuserfacingtext.test.ts)
- [src/agents/embedded-agent-helpers/sanitize-user-facing-text.runtime-context-streaming.test.ts](src/agents/embedded-agent-helpers/sanitize-user-facing-text.runtime-context-streaming.test.ts)
- [src/agents/embedded-agent-helpers/sanitize-user-facing-text.ts](src/agents/embedded-agent-helpers/sanitize-user-facing-text.ts)
- [src/agents/embedded-agent-subscribe.directive-delivery.test.ts](src/agents/embedded-agent-subscribe.directive-delivery.test.ts)
- [src/agents/embedded-agent-subscribe.handlers.lifecycle.test.ts](src/agents/embedded-agent-subscribe.handlers.lifecycle.test.ts)
- [src/agents/embedded-agent-subscribe.handlers.messages.lifecycle.test.ts](src/agents/embedded-agent-subscribe.handlers.messages.lifecycle.test.ts)
- [src/agents/embedded-agent-subscribe.handlers.messages.stream.ts](src/agents/embedded-agent-subscribe.handlers.messages.stream.ts)
- [src/agents/embedded-agent-subscribe.handlers.messages.tool-markup.test.ts](src/agents/embedded-agent-subscribe.handlers.messages.tool-markup.test.ts)
- [src/agents/embedded-agent-subscribe.handlers.messages.update.ts](src/agents/embedded-agent-subscribe.handlers.messages.update.ts)
- [src/agents/embedded-agent-subscribe.preview-barrier.test.ts](src/agents/embedded-agent-subscribe.preview-barrier.test.ts)
- [src/agents/embedded-agent-subscribe.reply-delivery.ts](src/agents/embedded-agent-subscribe.reply-delivery.ts)
- [src/agents/embedded-agent-subscribe.reply-tags.test.ts](src/agents/embedded-agent-subscribe.reply-tags.test.ts)
- [src/agents/embedded-agent-subscribe.run-state.ts](src/agents/embedded-agent-subscribe.run-state.ts)
- [src/agents/embedded-agent-subscribe.runtime-context-streaming.test.ts](src/agents/embedded-agent-subscribe.runtime-context-streaming.test.ts)
- [src/agents/embedded-agent-subscribe.stream-rendering.ts](src/agents/embedded-agent-subscribe.stream-rendering.ts)
- [src/agents/embedded-agent-subscribe.subscribe-embedded-agent-session.final-answer-delivery.test.ts](src/agents/embedded-agent-subscribe.subscribe-embedded-agent-session.final-answer-delivery.test.ts)
- [src/agents/embedded-agent-subscribe.subscribe-embedded-agent-session.subscribeembeddedagentsession.test.ts](src/agents/embedded-agent-subscribe.subscribe-embedded-agent-session.subscribeembeddedagentsession.test.ts)
- [src/agents/embedded-agent-subscribe.subscribe-embedded-agent-session.text-end-reconciliation.test.ts](src/agents/embedded-agent-subscribe.subscribe-embedded-agent-session.text-end-reconciliation.test.ts)
- [src/agents/embedded-agent-subscribe.tools.extract.test.ts](src/agents/embedded-agent-subscribe.tools.extract.test.ts)
- [src/agents/embedded-agent-utils.marker-absence.test.ts](src/agents/embedded-agent-utils.marker-absence.test.ts)
- [src/agents/embedded-agent-utils.strip-model-special-tokens.test.ts](src/agents/embedded-agent-utils.strip-model-special-tokens.test.ts)
- [src/agents/embedded-agent-utils.test.ts](src/agents/embedded-agent-utils.test.ts)
- [src/agents/embedded-agent-utils.ts](src/agents/embedded-agent-utils.ts)
- [src/agents/session-tool-result-guard-wrapper.ts](src/agents/session-tool-result-guard-wrapper.ts)
- [src/agents/session-tool-result-guard.ts](src/agents/session-tool-result-guard.ts)
- [src/auto-reply/chunk.test.ts](src/auto-reply/chunk.test.ts)
- [src/auto-reply/reply-payload.ts](src/auto-reply/reply-payload.ts)
- [src/auto-reply/reply/acp-projector.ts](src/auto-reply/reply/acp-projector.ts)
- [src/auto-reply/reply/agent-runner-payloads.ts](src/auto-reply/reply/agent-runner-payloads.ts)
- [src/auto-reply/reply/agent-runner-presentation.test.ts](src/auto-reply/reply/agent-runner-presentation.test.ts)
- [src/auto-reply/reply/agent-runner-presentation.ts](src/auto-reply/reply/agent-runner-presentation.ts)
- [src/auto-reply/reply/block-reply-pipeline.test.ts](src/auto-reply/reply/block-reply-pipeline.test.ts)
- [src/auto-reply/reply/block-reply-pipeline.ts](src/auto-reply/reply/block-reply-pipeline.ts)
- [src/auto-reply/reply/reply-delivery.ts](src/auto-reply/reply/reply-delivery.ts)
- [src/auto-reply/reply/streaming-directives.ts](src/auto-reply/reply/streaming-directives.ts)
- [src/auto-reply/reply/strip-inbound-meta.ts](src/auto-reply/reply/strip-inbound-meta.ts)
- [src/gateway/server-methods/chat-assistant-content.ts](src/gateway/server-methods/chat-assistant-content.ts)
- [src/gateway/server-methods/chat-send-command-replies.ts](src/gateway/server-methods/chat-send-command-replies.ts)
- [src/gateway/server-methods/chat-send-reply-dispatch.test-support.ts](src/gateway/server-methods/chat-send-reply-dispatch.test-support.ts)
- [src/gateway/server-methods/chat-send-reply-dispatch.test.ts](src/gateway/server-methods/chat-send-reply-dispatch.test.ts)
- [src/gateway/server-methods/chat-send-reply-dispatch.ts](src/gateway/server-methods/chat-send-reply-dispatch.ts)
- [src/gateway/server-methods/chat-send-reply-finalization.ts](src/gateway/server-methods/chat-send-reply-finalization.ts)
- [src/shared/text/assistant-visible-text.glm-arg-key.test.ts](src/shared/text/assistant-visible-text.glm-arg-key.test.ts)
- [src/shared/text/assistant-visible-text.legacy-bracket.test.ts](src/shared/text/assistant-visible-text.legacy-bracket.test.ts)
- [src/shared/text/assistant-visible-text.streaming-work.test.ts](src/shared/text/assistant-visible-text.streaming-work.test.ts)
- [src/shared/text/assistant-visible-text.ts](src/shared/text/assistant-visible-text.ts)
- [src/shared/text/code-regions.ts](src/shared/text/code-regions.ts)
- [src/shared/text/final-tags.ts](src/shared/text/final-tags.ts)
- [src/shared/text/model-special-tokens.streaming.test.ts](src/shared/text/model-special-tokens.streaming.test.ts)
- [src/shared/text/model-special-tokens.ts](src/shared/text/model-special-tokens.ts)
- [src/shared/text/reasoning-tags.ts](src/shared/text/reasoning-tags.ts)
- [src/shared/text/streaming.test-support.ts](src/shared/text/streaming.test-support.ts)
- [src/shared/text/text-projection.test.ts](src/shared/text/text-projection.test.ts)
- [src/shared/text/text-projection.ts](src/shared/text/text-projection.ts)
- [src/shared/text/tool-call-xml.streaming-parity.test.ts](src/shared/text/tool-call-xml.streaming-parity.test.ts)
- [src/shared/text/tool-call-xml.streaming-work.test.ts](src/shared/text/tool-call-xml.streaming-work.test.ts)
- [src/shared/text/tool-call-xml.ts](src/shared/text/tool-call-xml.ts)
- [src/utils/directive-tags-stream.test.ts](src/utils/directive-tags-stream.test.ts)
- [src/utils/directive-tags-stream.ts](src/utils/directive-tags-stream.ts)
- [ui/src/lib/chat/message-normalizer.test.ts](ui/src/lib/chat/message-normalizer.test.ts)

</details>



## Purpose and Scope

This page documents the **status message system** and **inline directives** in OpenClaw. Status messages provide runtime information about the current session, model configuration, token usage, and related parameters. Inline directives such as `/think`, `/verbose`, `/reasoning`, `/fast`, and model selection commands allow users to modify agent behavior dynamically within a chat message [docs/tools/thinking.md:1-10](). This section covers the implementation of directive persistence, normalization, model routing selection, and the construction of status responses during the agent execution lifecycle.

Sources: [docs/tools/thinking.md:1-10]()

---

## Status Messages

Status messages present detailed runtime information for the current session. The system identifies the active runtime—such as the built-in Pi Agent Core or external harnesses—to tailor the status output. Status lines are contributed by plugins and the core agent runner to provide a comprehensive view of session state.

### Status Construction Pipeline

The construction of status information gathers data from the active `SessionEntry` [src/config/sessions/session-accessor.ts:18-19]() and configuration defaults. Key metadata includes versions, model configurations, and current queue/activation states. The construction logic relies on runtime facts such as the effective agent runtime and the current model identity resolved via `resolveSessionModelRef` [src/status/summary.runtime.ts:10-10]().

The `buildFlags` function [src/status/summary.ts:80-117]() extracts various status flags from a `SessionEntry`, such as `thinkingLevel`, `verboseLevel`, `fastMode`, `reasoningLevel`, `elevatedLevel`, `systemSent`, and `abortedLastRun`. These flags are used to construct a human-readable status summary [src/status/summary.ts:161-177]().

Title generation for tool calls utilizes utility models to provide human-readable status updates in the Control UI [src/gateway/server-methods/chat.directive-tags.test.ts:57-57](). The system uses `emitAgentEvent` to broadcast phase transitions and diagnostic events [src/gateway/server.chat.gateway-server-chat.test.ts:13-13]().

**Status Construction Flow**

```mermaid
graph TD
    A["User/System Request Status"] --> B["prepareSessionStatusDetails"]
    B --> C["loadExactSessionEntryReadOnly"]
    B --> D["resolveSessionModelRef"]
    B --> E["buildFlags"]
    C & D & E --> F["SessionStatus Object"]
    F --> G["Rendered Status Output"]

    subgraph "Key Functions & Data"
        C -- "SessionEntry" --> SessionAccessor["src/config/sessions/session-accessor.ts"]
        D -- "Model Provider Resolution" --> SummaryRuntime["src/status/summary.runtime.ts"]
        E -- "Status Flags" --> SummaryTs["src/status/summary.ts"]
    end
```

Sources: [src/status/summary.ts:161-177](), [src/status/summary.ts:80-117](), [src/status/summary.runtime.ts:10-10](), [src/config/sessions/session-accessor.ts:18-19](), [src/gateway/server-methods/chat.directive-tags.test.ts:57-57](), [src/gateway/server.chat.gateway-server-chat.test.ts:13-13]()

---

## Directives Overview

**Directives** are inline annotations or tags embedded within chat messages to control agent behavior or specify delivery logistics. They are parsed and processed during the message dispatch and normalization pipeline [src/gateway/server-methods/chat-send-agent-dispatch.ts:10-10](), [docs/tools/thinking.md:10-22]().

### Directive Persistence vs Ephemeral Use

The system distinguishes between directives that modify session state persistently and those that apply strictly to individual messages:

1. **Session Directives**: These directives modify the `SessionEntry` state and persist across turns. Examples include `/think`, `/verbose`, `/reasoning`, and model selection directives processed via `src/auto-reply/reply/commands-models.ts`, which are stored in session records under fields like `thinkingLevel`, `verboseLevel`, and `model` [src/status/summary.ts:85-101](). They are applied via `applyChatSendReplyContextFields` [src/gateway/server-methods/chat-send-reply-context.ts:39-39]().
2. **Message Directives**: These apply exclusively to the current message or turn, such as `/reset` [src/gateway/server-methods/chat-send-admission.ts:75-100](). They are processed during `handleChatSend` [src/gateway/server-methods/chat.directive-tags.test.ts:70-70]() and trigger immediate turn adjustments.

Sources: [src/gateway/server-methods/chat-send-agent-dispatch.ts:10-10](), [docs/tools/thinking.md:10-22](), [src/status/summary.ts:85-101](), [src/gateway/server-methods/chat-send-reply-context.ts:39-39](), [src/gateway/server-methods/chat-send-admission.ts:75-100](), [src/gateway/server-methods/chat.directive-tags.test.ts:70-70]()

### Directive Normalization & Resolution Order

Inline syntax supports formats such as `/t <level>`, `/think:<level>`, or `/thinking <level>` [docs/tools/thinking.md:10-11](). Supported levels include aliases like `off`, `minimal`, `low`, `medium`, `high`, `xhigh`, `adaptive`, `max`, and `ultra` [docs/tools/thinking.md:11-20]().

Model selection directives (such as `/model <ref>`) interact with `src/auto-reply/reply/commands-models.ts` to validate provider/model pairs against the active catalog before updating session state. The `resolveModelRefFromString` function [src/agents/model-selection.js:35]() is central to parsing and resolving model references, taking into account aliases and configured providers. The `buildModelAliasIndex` function [src/agents/model-selection-shared.ts:129]() creates an index of model aliases for efficient lookup.

The resolution order for directive parameters follows a strict hierarchy [docs/tools/thinking.md:43-48]:
1. Inline directive on the specific message (applies only to that turn).
2. Session override state (set via directive-only messages).
3. Per-agent default (`agents.entries.*.thinkingDefault` in configuration).
4. Global default (`agents.defaults.thinkingDefault` in configuration).

**Directive Types and Effects**

| Directive | Description | Implementation Source |
| :-------- | :---------- | :-------------------- |
| `/reset` | Triggers a session reset boundary | [src/gateway/server-methods/chat-send-admission.ts:75-100]() |
| `/think` | Adjusts the reasoning/thinking level | [src/status/summary.ts:85-87](), [docs/tools/thinking.md:10-12]() |
| `/verbose` | Controls verbosity of internal logs and outputs | [src/status/summary.ts:88-90]() |
| `/reasoning` | Controls the rendering level of model reasoning | [src/status/summary.ts:98-100]() |
| `/fast` | Controls fast execution mode for the session | [src/status/summary.ts:93-96]() |
| `/model` | Switches the active model or provider dynamically | [src/auto-reply/reply/commands-models.ts:1-50]() |

Sources: [docs/tools/thinking.md:10-20](), [src/auto-reply/reply/commands-models.ts:1-50](), [src/agents/model-selection.js:35](), [src/agents/model-selection-shared.ts:129](), [docs/tools/thinking.md:43-48]()

### Response Sanitization

Before a reply is delivered, the system ensures internal routing and directive tags are cleaned or handled appropriately. The `finalizeChatSendDispatchedReplies` function handles final payload delivery, including suppressing reasoning blocks or formatting tags if the target channel lacks support [src/gateway/server-methods/chat-send-reply-finalization.ts:10-10]().

Sources: [src/gateway/server-methods/chat-send-reply-finalization.ts:10-10]()

---

## Inbound Metadata and Context

Directives are accompanied by inbound metadata that informs the agent of its execution environment. This metadata is validated and normalized prior to prompt construction.

### Metadata Normalization

The `startChatDispatch` function assembles the execution context from finalized configuration records [src/gateway/server-methods/chat-send-agent-dispatch.ts:110-159](). This includes resolving `sessionKey` and `agentId`, which are then registered within the run lifecycle manager [src/gateway/server-methods/chat-send-agent-dispatch.ts:142-143](). The `applyChatSendReplyContextFields` utility applies directive-related fields to the active session entry [src/gateway/server-methods/chat-send-reply-context.ts:39-39]().

**Metadata Flow**

```mermaid
graph TD
    A["Inbound User Message"] --> B["handleChatSend"]
    B --> C["admitChatSend"]
    C --> D["startChatDispatch"]
    D --> E["applyChatSendReplyContextFields"]
    E --> F["SessionEntry Update"]

    subgraph "Code Entities"
        B -- "Handles chat.send RPC" --> ChatSendHandler["src/gateway/server-methods/chat-send-handler.ts"]
        C -- "Validates & admits request" --> ChatSendAdmission["src/gateway/server-methods/chat-send-admission.ts"]
        D -- "Initiates agent dispatch" --> ChatSendDispatch["src/gateway/server-methods/chat-send-agent-dispatch.ts"]
        E -- "Applies directives to session" --> ChatSendReplyContext["src/gateway/server-methods/chat-send-reply-context.ts"]
        F -- "Persisted session state" --> SessionAccessor["src/config/sessions/session-accessor.ts"]
    end
```

Sources: [src/gateway/server-methods/chat-send-agent-dispatch.ts:110-159](), [src/gateway/server-methods/chat-send-reply-context.ts:39-39](), [src/gateway/server-methods/chat.directive-tags.test.ts:70-70](), [src/gateway/server-methods/chat-send-admission.ts:75-100]()

---

## Diagrams Bridging Natural Language & Code Entities

### 1. Directive Processing Map

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserMsg["User message: '/think high do X'"]
    end

    subgraph "Code Entity Space"
        UserMsg --> HandleChatSend["handleChatSend"]
        HandleChatSend --> AdmitChatSend["admitChatSend"]
        AdmitChatSend --> StartChatDispatch["startChatDispatch"]
        StartChatDispatch --> ApplyReplyContext["applyChatSendReplyContextFields"]
        ApplyReplyContext --> SessionEntry["SessionEntry (persisted)"]
    end

    subgraph "Code Files"
        HandleChatSend -.-> FileA["src/gateway/server-methods/chat-send-handler.ts"]
        AdmitChatSend -.-> FileB["src/gateway/server-methods/chat-send-admission.ts"]
        StartChatDispatch -.-> FileC["src/gateway/server-methods/chat-send-agent-dispatch.ts"]
        ApplyReplyContext -.-> FileD["src/gateway/server-methods/chat-send-reply-context.ts"]
        SessionEntry -.-> FileE["src/config/sessions/session-accessor.ts"]
    end
```

Sources: [src/gateway/server-methods/chat-send-handler.ts:70-75](), [src/gateway/server-methods/chat-send-admission.ts:75-100](), [src/gateway/server-methods/chat-send-agent-dispatch.ts:110-159](), [src/gateway/server-methods/chat-send-reply-context.ts:39-39]()

### 2. Status & Runtime Resolution

```mermaid
graph TD
    subgraph "Natural Language Space"
        StatusReq["User requests status/phase updates"]
    end

    subgraph "Code Entity Space"
        StatusReq --> PrepareSessionStatusDetails["prepareSessionStatusDetails"]
        PrepareSessionStatusDetails --> LoadSessionEntry["loadExactSessionEntryReadOnly"]
        PrepareSessionStatusDetails --> ResolveSessionModelRef["resolveSessionModelRef"]
        PrepareSessionStatusDetails --> BuildFlags["buildFlags"]
        LoadSessionEntry & ResolveSessionModelRef & BuildFlags --> SessionStatus["SessionStatus Object"]
    end

    subgraph "Code Files"
        PrepareSessionStatusDetails -.-> FileA["src/status/summary.ts"]
        LoadSessionEntry -.-> FileB["src/config/sessions/session-accessor.ts"]
        ResolveSessionModelRef -.-> FileC["src/status/summary.runtime.ts"]
        BuildFlags -.-> FileA
    end
```

Sources: [src/status/summary.ts:161-177](), [src/config/sessions/session-accessor.ts:18-19](), [src/status/summary.runtime.ts:10-10](), [src/status/summary.ts:80-117]()

---

