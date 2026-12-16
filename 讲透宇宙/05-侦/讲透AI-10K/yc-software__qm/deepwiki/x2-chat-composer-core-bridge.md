<!-- source: DeepWiki mcp.deepwiki.com · repo yc-software/qm · extra page Chat, Composer & Core Bridge · fetched 2026-11-19 -->

# Chat, Composer & Core Bridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/web-ui/src/chat.ts](plugins/web-ui/src/chat.ts)
- [plugins/web-ui/src/composer.ts](plugins/web-ui/src/composer.ts)
- [plugins/web-ui/src/core-bridge.ts](plugins/web-ui/src/core-bridge.ts)
- [plugins/web-ui/src/shared-session.ts](plugins/web-ui/src/shared-session.ts)
- [plugins/web-ui/src/shell.css](plugins/web-ui/src/shell.css)
- [plugins/web-ui/src/transcript-viewport.ts](plugins/web-ui/src/transcript-viewport.ts)
- [plugins/web-ui/test/approval-continuation-source.test.ts](plugins/web-ui/test/approval-continuation-source.test.ts)
- [plugins/web-ui/test/approval-handoff.test.ts](plugins/web-ui/test/approval-handoff.test.ts)
- [plugins/web-ui/test/approval-refusal-feedback.test.ts](plugins/web-ui/test/approval-refusal-feedback.test.ts)
- [plugins/web-ui/test/chat-settled-row-cache.test.ts](plugins/web-ui/test/chat-settled-row-cache.test.ts)
- [plugins/web-ui/test/composer-fast-mode.test.ts](plugins/web-ui/test/composer-fast-mode.test.ts)
- [plugins/web-ui/test/core-bridge-retry.test.ts](plugins/web-ui/test/core-bridge-retry.test.ts)
- [plugins/web-ui/test/pinned-prompt-collapse.test.ts](plugins/web-ui/test/pinned-prompt-collapse.test.ts)
- [plugins/web-ui/test/responsive-source.test.ts](plugins/web-ui/test/responsive-source.test.ts)
- [plugins/web-ui/test/send-retry-source.test.ts](plugins/web-ui/test/send-retry-source.test.ts)
- [plugins/web-ui/test/steer-recovery-source.test.ts](plugins/web-ui/test/steer-recovery-source.test.ts)
- [plugins/web-ui/test/thinking-placement.test.ts](plugins/web-ui/test/thinking-placement.test.ts)
- [plugins/web-ui/test/transcript-viewport.test.ts](plugins/web-ui/test/transcript-viewport.test.ts)
- [plugins/web-ui/test/turn-idempotency-route.test.ts](plugins/web-ui/test/turn-idempotency-route.test.ts)
- [plugins/web-ui/test/user-message-cap.test.ts](plugins/web-ui/test/user-message-cap.test.ts)

</details>



## Purpose and Scope

This section documents the architecture and implementation of the Web UI plugin's interactive messaging layer within QM (`plugins/web-ui/`). It covers the creation and lifecycle of the chat and composer surfaces (`createChatSurface` and `createComposerSurface`), the transcript viewport scroll management engine, streaming markdown rendering and sanitization, local and remote file attachments, approval handoffs, turn retries, and the HTTP API abstraction layer (`core-bridge.ts`).

Sources: [plugins/web-ui/src/chat.ts:1-217](), [plugins/web-ui/src/composer.ts:1-120](), [plugins/web-ui/src/core-bridge.ts:1-190](), [plugins/web-ui/src/transcript-viewport.ts:1-186]()

---

## 1. Chat & Composer Surfaces (`createChatSurface` & `createComposerSurface`)

The conversation pane delegates its interactive responsibilities to two main factory functions: `createChatSurface` (which coordinates transcript state, active run slots, and message rendering) and `createComposerSurface` (which handles user input drafts, file attachments, model/effort selector dropdowns, and turn submission).

```mermaid
graph TD
    subgraph "Natural Language Space: User Input"
        A["User types prompt & attaches files"]
    end
    subgraph "Code Entity Space: Surface Factories"
        B["createComposerSurface()" --> C["uploadAttachments()" in core-bridge.ts]
        B --> D["userSendMessage() / queueTurn()"]
        E["createChatSurface()" --> F["createTranscriptViewport()" in transcript-viewport.ts]
        E --> G["makeCoreStreamFn() / makeRunResumeStreamFn()"]
    end
    A --> B
    D --> G
    Sources: [plugins/web-ui/src/chat.ts:196-217](), [plugins/web-ui/src/composer.ts:1-65](), [plugins/web-ui/src/core-bridge.ts:79-102]()
```

`createChatSurface` initializes local state variables (`chatState`) tracking the active `Agent` instance, `threadRef`, `sessionId`, `scopeId`, live work blocks, and pending sends. It coordinates with `createRunSlot()` to monitor ongoing agent execution ticks.

Sources: [plugins/web-ui/src/chat.ts:196-217](), [plugins/web-ui/src/core-bridge.ts:46-55]()

---

## 2. Transcript Viewport & Pinned Prompt Management

Transcript scroll behavior, bottom-following, and prompt collapsing are governed by `createTranscriptViewport()`. Unlike naive auto-scrolling approaches, it suppresses smooth scrolling during high-frequency token streams and tracks the bounding boxes of pinned strips and prompt bubbles.

```mermaid
graph TD
    subgraph "Natural Language Space: Viewport Actions"
        A["User scrolls or app streams tokens"]
    end
    subgraph "Code Entity Space: Transcript Viewport"
        B["createTranscriptViewport()" --> C["onScroll()" checking atBottom]
        B --> D["syncSticky()" calculating top & clamp]
        B --> E["follow()" via requestAnimationFrame]
    end
    A --> B
    C --> E
    Sources: [plugins/web-ui/src/transcript-viewport.ts:1-186]()
```

Key behaviors of `createTranscriptViewport()`:
* **Bottom-Following**: When `atBottom` is true (`scroller.scrollHeight - scroller.clientHeight - scroller.scrollTop <= 1`), `follow()` locks scroll position to the bottom on every animation frame. Upward scroll or wheel events cancel follow mode (`cancelFollow()`).
* **Pinned Prompt Expansion**: Collapsed prompt bubbles enforce a max-height clamp (`--pin-clamp`, derived from viewport height), displaying a `.pin-toggle` button when text overflows.

Sources: [plugins/web-ui/src/transcript-viewport.ts:14-95](), [plugins/web-ui/test/transcript-viewport.test.ts:1-210]()

---

## 3. Streaming Markdown & Sanitization

The Web UI processes inbound text and partial markdown chunks using dedicated streaming splitters (`splitStreamingMarkdown`) and markdown processors (`message-markdown.ts`). 

* **Sanitization**: Before rendering into the DOM, markdown outputs pass through `installMarkdownSanitizer()` to prevent XSS and malformed tag injections.
* **Dollar Escaping**: LaTeX-style math or raw dollar signs are normalized via `escapeLoneDollars` to prevent markdown rendering glitches.

Sources: [plugins/web-ui/src/chat.ts:99-103](), [plugins/web-ui/src/markdown-sanitize.ts:1-50]()

---

## 4. Attachments & Asset Handling

Users can attach documents and images via file pickers or drag-and-drop. The core bridge handles validation, size restrictions, and blob uploads before messages are dispatched to the server.

| Function / Type | File Path | Role |
| :--- | :--- | :--- |
| `uploadAttachments()` | `plugins/web-ui/src/core-bridge.ts:79-102` | Iterates through attachments, verifies size constraints (`MAX_ATTACHMENT_BYTES`), and converts them via `toCoreAttachment`. |
| `CoreAttachment` | `plugins/web-ui/src/core-bridge.ts:44-49` | Interface describing uploaded file metadata (`name`, `mimetype`, `sizeBytes`, `blobId`). |
| `fileContentUrl()` | `plugins/web-ui/src/core-bridge.ts:19-22` | Generates secure relative URLs for downloading or rendering delivered files (`/api/files/.../content`). |

Sources: [plugins/web-ui/src/core-bridge.ts:19-102]()

---

## 5. Approval Handoff, Runs & Retries

When an agent tool invocation requires user confirmation, the core returns a pending approval state. The Web UI renders approval cards that allow the user to approve or deny the action.

```mermaid
graph TD
    subgraph "Natural Language Space: Approval & Steer"
        A["Agent pauses for tool approval"]
    end
    subgraph "Code Entity Space: Approval Handoff"
        B["attachPendingApprovals()" --> C["resolveApproval()" calling /api/approvals/...]]
        C --> D["queueTurn() / userSendMessage()"]
        D --> E["activeRunForThread() & createRunSlot()"]
    end
    A --> B
    C --> D
    Sources: [plugins/web-ui/src/chat.ts:46-69](), [plugins/web-ui/src/core-bridge.ts:110-150]()
```

* **Approval Handoff**: `resolveApproval` submits decision payloads (`ApprovalDecision`) back to the core. Once resolved, the run slot unlocks, allowing steering messages or queued turns (`queueTurn`) to resume execution.
* **Retries & Idempotency**: Failed sends or disconnected SSE streams utilize exponential backoff and mint unique send keys (`mintSendKey()`) to guarantee turn idempotency at the API route layer.

Sources: [plugins/web-ui/src/core-bridge.ts:24-40](), [plugins/web-ui/test/approval-handoff.test.ts:23-146]()

---

## 6. Core-Bridge API Client Architecture

`plugins/web-ui/src/core-bridge.ts` acts as the exclusive typed HTTP and SSE client for the Web UI plugin. It abstracts all endpoints exposed by the Fastify core server (`/api/...`).

* **Base URL Resolution**: Computes relative prefix paths via `withBase()`.
* **Authentication Interceptors**: Catches unauthorized responses and triggers sign-in flows (`SIGNIN_REQUIRED_EVENT`, `signinRedirect`).
* **Session & Transcript Fetching**: Exposes `fetchTranscript()`, `openSession()`, and stream creators (`makeCoreStreamFn()`, `makeRunResumeStreamFn()`).

Sources: [plugins/web-ui/src/core-bridge.ts:1-40](), [plugins/web-ui/src/core-bridge.ts:180-190]()

---

