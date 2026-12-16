<!-- source: DeepWiki mcp.deepwiki.com · repo screenpipe/screenpipe · extra page Chat UI Internals · fetched 2026-11-19 -->

# Chat UI Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pr-assets/live-view-empty-state.png](.github/pr-assets/live-view-empty-state.png)
- [.github/pr-assets/live-view-freshness-warning.png](.github/pr-assets/live-view-freshness-warning.png)
- [apps/screenpipe-app-tauri/components/__tests__/global-chat-mentions.test.ts](apps/screenpipe-app-tauri/components/__tests__/global-chat-mentions.test.ts)
- [apps/screenpipe-app-tauri/components/__tests__/markdown-local-image.test.tsx](apps/screenpipe-app-tauri/components/__tests__/markdown-local-image.test.tsx)
- [apps/screenpipe-app-tauri/components/__tests__/markdown-local-media.test.tsx](apps/screenpipe-app-tauri/components/__tests__/markdown-local-media.test.tsx)
- [apps/screenpipe-app-tauri/components/__tests__/markdown-viewer-link.test.ts](apps/screenpipe-app-tauri/components/__tests__/markdown-viewer-link.test.ts)
- [apps/screenpipe-app-tauri/components/announcement-body.tsx](apps/screenpipe-app-tauri/components/announcement-body.tsx)
- [apps/screenpipe-app-tauri/components/chat/chat-inspector.test.tsx](apps/screenpipe-app-tauri/components/chat/chat-inspector.test.tsx)
- [apps/screenpipe-app-tauri/components/chat/chat-inspector.tsx](apps/screenpipe-app-tauri/components/chat/chat-inspector.tsx)
- [apps/screenpipe-app-tauri/components/chat/markdown-block.test.tsx](apps/screenpipe-app-tauri/components/chat/markdown-block.test.tsx)
- [apps/screenpipe-app-tauri/components/chat/markdown-block.tsx](apps/screenpipe-app-tauri/components/chat/markdown-block.tsx)
- [apps/screenpipe-app-tauri/components/chat/standalone/acp-config-selector.test.tsx](apps/screenpipe-app-tauri/components/chat/standalone/acp-config-selector.test.tsx)
- [apps/screenpipe-app-tauri/components/chat/standalone/acp-config-selector.tsx](apps/screenpipe-app-tauri/components/chat/standalone/acp-config-selector.tsx)
- [apps/screenpipe-app-tauri/components/chat/standalone/acp-permission-selector.test.tsx](apps/screenpipe-app-tauri/components/chat/standalone/acp-permission-selector.test.tsx)
- [apps/screenpipe-app-tauri/components/chat/standalone/acp-permission-selector.tsx](apps/screenpipe-app-tauri/components/chat/standalone/acp-permission-selector.tsx)
- [apps/screenpipe-app-tauri/components/chat/standalone/acp-sign-in-dialog.test.tsx](apps/screenpipe-app-tauri/components/chat/standalone/acp-sign-in-dialog.test.tsx)
- [apps/screenpipe-app-tauri/components/chat/standalone/chat-message-list.tsx](apps/screenpipe-app-tauri/components/chat/standalone/chat-message-list.tsx)
- [apps/screenpipe-app-tauri/components/chat/standalone/composer-controls-row.effort.test.tsx](apps/screenpipe-app-tauri/components/chat/standalone/composer-controls-row.effort.test.tsx)
- [apps/screenpipe-app-tauri/components/chat/standalone/composer-controls-row.test.tsx](apps/screenpipe-app-tauri/components/chat/standalone/composer-controls-row.test.tsx)
- [apps/screenpipe-app-tauri/components/chat/standalone/composer-controls-row.tsx](apps/screenpipe-app-tauri/components/chat/standalone/composer-controls-row.tsx)
- [apps/screenpipe-app-tauri/components/chat/standalone/composer-effort-slider.test.tsx](apps/screenpipe-app-tauri/components/chat/standalone/composer-effort-slider.test.tsx)
- [apps/screenpipe-app-tauri/components/chat/standalone/composer-effort-slider.tsx](apps/screenpipe-app-tauri/components/chat/standalone/composer-effort-slider.tsx)
- [apps/screenpipe-app-tauri/components/chat/standalone/composer-settings-popover.test.tsx](apps/screenpipe-app-tauri/components/chat/standalone/composer-settings-popover.test.tsx)
- [apps/screenpipe-app-tauri/components/chat/standalone/composer-settings-popover.tsx](apps/screenpipe-app-tauri/components/chat/standalone/composer-settings-popover.tsx)
- [apps/screenpipe-app-tauri/components/chat/standalone/hooks/pi-types.ts](apps/screenpipe-app-tauri/components/chat/standalone/hooks/pi-types.ts)
- [apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-chat-attachments.ts](apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-chat-attachments.ts)
- [apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-chat-mentions.ts](apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-chat-mentions.ts)
- [apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-chat-window-events.ts](apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-chat-window-events.ts)
- [apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-pi-message-queue-transport.ts](apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-pi-message-queue-transport.ts)
- [apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-pi-send-transport.ts](apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-pi-send-transport.ts)
- [apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-pi-steering-transport.ts](apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-pi-steering-transport.ts)
- [apps/screenpipe-app-tauri/components/chat/standalone/mention-dropdown.tsx](apps/screenpipe-app-tauri/components/chat/standalone/mention-dropdown.tsx)
- [apps/screenpipe-app-tauri/components/chat/standalone/message-content.answer-recovery.test.tsx](apps/screenpipe-app-tauri/components/chat/standalone/message-content.answer-recovery.test.tsx)
- [apps/screenpipe-app-tauri/components/chat/standalone/message-content.mcp-status.test.tsx](apps/screenpipe-app-tauri/components/chat/standalone/message-content.mcp-status.test.tsx)
- [apps/screenpipe-app-tauri/components/chat/standalone/message-content.streaming.test.tsx](apps/screenpipe-app-tauri/components/chat/standalone/message-content.streaming.test.tsx)
- [apps/screenpipe-app-tauri/components/chat/standalone/message-content.tsx](apps/screenpipe-app-tauri/components/chat/standalone/message-content.tsx)
- [apps/screenpipe-app-tauri/components/markdown.tsx](apps/screenpipe-app-tauri/components/markdown.tsx)
- [apps/screenpipe-app-tauri/components/markdown/image-alt-text.tsx](apps/screenpipe-app-tauri/components/markdown/image-alt-text.tsx)
- [apps/screenpipe-app-tauri/components/rewind/media.test.tsx](apps/screenpipe-app-tauri/components/rewind/media.test.tsx)
- [apps/screenpipe-app-tauri/components/rewind/media.tsx](apps/screenpipe-app-tauri/components/rewind/media.tsx)
- [apps/screenpipe-app-tauri/components/thinking-level-selector.chat-switch.test.tsx](apps/screenpipe-app-tauri/components/thinking-level-selector.chat-switch.test.tsx)
- [apps/screenpipe-app-tauri/components/thinking-level-selector.test.tsx](apps/screenpipe-app-tauri/components/thinking-level-selector.test.tsx)
- [apps/screenpipe-app-tauri/components/thinking-level-selector.tsx](apps/screenpipe-app-tauri/components/thinking-level-selector.tsx)
- [apps/screenpipe-app-tauri/e2e/fixtures/mock-acp-agent.ts](apps/screenpipe-app-tauri/e2e/fixtures/mock-acp-agent.ts)
- [apps/screenpipe-app-tauri/e2e/screenshots/chat-mcp-startup-auth-required.png](apps/screenpipe-app-tauri/e2e/screenshots/chat-mcp-startup-auth-required.png)
- [apps/screenpipe-app-tauri/e2e/screenshots/chat-mcp-startup-connected.png](apps/screenpipe-app-tauri/e2e/screenshots/chat-mcp-startup-connected.png)
- [apps/screenpipe-app-tauri/e2e/screenshots/chat-mcp-startup-connecting.png](apps/screenpipe-app-tauri/e2e/screenshots/chat-mcp-startup-connecting.png)
- [apps/screenpipe-app-tauri/e2e/screenshots/chat-mcp-startup-error.png](apps/screenpipe-app-tauri/e2e/screenshots/chat-mcp-startup-error.png)
- [apps/screenpipe-app-tauri/e2e/screenshots/chat-mcp-startup-hidden.png](apps/screenpipe-app-tauri/e2e/screenshots/chat-mcp-startup-hidden.png)
- [apps/screenpipe-app-tauri/e2e/screenshots/chat-mcp-startup-mixed.png](apps/screenpipe-app-tauri/e2e/screenshots/chat-mcp-startup-mixed.png)
- [apps/screenpipe-app-tauri/e2e/screenshots/chat-slash-skills.png](apps/screenpipe-app-tauri/e2e/screenshots/chat-slash-skills.png)
- [apps/screenpipe-app-tauri/e2e/specs/acp-backend.spec.ts](apps/screenpipe-app-tauri/e2e/specs/acp-backend.spec.ts)
- [apps/screenpipe-app-tauri/e2e/specs/chat-streaming-performance.spec.ts](apps/screenpipe-app-tauri/e2e/specs/chat-streaming-performance.spec.ts)
- [apps/screenpipe-app-tauri/e2e/specs/chat-tool-activity.spec.ts](apps/screenpipe-app-tauri/e2e/specs/chat-tool-activity.spec.ts)
- [apps/screenpipe-app-tauri/lib/__tests__/composer-commands.test.ts](apps/screenpipe-app-tauri/lib/__tests__/composer-commands.test.ts)
- [apps/screenpipe-app-tauri/lib/chat-utils.test.ts](apps/screenpipe-app-tauri/lib/chat-utils.test.ts)
- [apps/screenpipe-app-tauri/lib/chat-utils.ts](apps/screenpipe-app-tauri/lib/chat-utils.ts)
- [apps/screenpipe-app-tauri/lib/chat/__tests__/provider-errors.test.ts](apps/screenpipe-app-tauri/lib/chat/__tests__/provider-errors.test.ts)
- [apps/screenpipe-app-tauri/lib/chat/__tests__/tool-presentation.test.ts](apps/screenpipe-app-tauri/lib/chat/__tests__/tool-presentation.test.ts)
- [apps/screenpipe-app-tauri/lib/chat/acp-spawn-signature.ts](apps/screenpipe-app-tauri/lib/chat/acp-spawn-signature.ts)
- [apps/screenpipe-app-tauri/lib/chat/provider-errors.ts](apps/screenpipe-app-tauri/lib/chat/provider-errors.ts)
- [apps/screenpipe-app-tauri/lib/chat/tool-presentation.ts](apps/screenpipe-app-tauri/lib/chat/tool-presentation.ts)
- [apps/screenpipe-app-tauri/lib/composer-commands.ts](apps/screenpipe-app-tauri/lib/composer-commands.ts)
- [apps/screenpipe-app-tauri/lib/dev/browser-runtime.test.ts](apps/screenpipe-app-tauri/lib/dev/browser-runtime.test.ts)
- [apps/screenpipe-app-tauri/lib/dev/browser-runtime.ts](apps/screenpipe-app-tauri/lib/dev/browser-runtime.ts)
- [apps/screenpipe-app-tauri/lib/dev/browser-tauri-mock.ts](apps/screenpipe-app-tauri/lib/dev/browser-tauri-mock.ts)
- [apps/screenpipe-app-tauri/lib/hooks/__tests__/use-pi-models.test.tsx](apps/screenpipe-app-tauri/lib/hooks/__tests__/use-pi-models.test.tsx)
- [apps/screenpipe-app-tauri/lib/hooks/__tests__/use-pi-thinking-level.test.ts](apps/screenpipe-app-tauri/lib/hooks/__tests__/use-pi-thinking-level.test.ts)
- [apps/screenpipe-app-tauri/lib/hooks/use-chat-inspector.test.ts](apps/screenpipe-app-tauri/lib/hooks/use-chat-inspector.test.ts)
- [apps/screenpipe-app-tauri/lib/hooks/use-chat-inspector.ts](apps/screenpipe-app-tauri/lib/hooks/use-chat-inspector.ts)
- [apps/screenpipe-app-tauri/lib/hooks/use-pi-models.ts](apps/screenpipe-app-tauri/lib/hooks/use-pi-models.ts)
- [apps/screenpipe-app-tauri/lib/hooks/use-pi-thinking-level.ts](apps/screenpipe-app-tauri/lib/hooks/use-pi-thinking-level.ts)
- [apps/screenpipe-app-tauri/lib/live-views/__tests__/freshness.test.ts](apps/screenpipe-app-tauri/lib/live-views/__tests__/freshness.test.ts)
- [apps/screenpipe-app-tauri/lib/live-views/freshness.ts](apps/screenpipe-app-tauri/lib/live-views/freshness.ts)
- [apps/screenpipe-app-tauri/lib/stores/acp-session-config.test.ts](apps/screenpipe-app-tauri/lib/stores/acp-session-config.test.ts)
- [apps/screenpipe-app-tauri/lib/stores/acp-session-config.ts](apps/screenpipe-app-tauri/lib/stores/acp-session-config.ts)
- [apps/screenpipe-app-tauri/lib/utils/media-file-path.test.ts](apps/screenpipe-app-tauri/lib/utils/media-file-path.test.ts)
- [apps/screenpipe-app-tauri/lib/utils/media-file-path.ts](apps/screenpipe-app-tauri/lib/utils/media-file-path.ts)
- [apps/screenpipe-app-tauri/lib/utils/notification-toggle.test.ts](apps/screenpipe-app-tauri/lib/utils/notification-toggle.test.ts)
- [apps/screenpipe-app-tauri/lib/utils/notification-toggle.ts](apps/screenpipe-app-tauri/lib/utils/notification-toggle.ts)
- [apps/screenpipe-app-tauri/scripts/chat-stream-render-benchmark.tsx](apps/screenpipe-app-tauri/scripts/chat-stream-render-benchmark.tsx)
- [docs/evidence/cloud-connection-copy/before-after.png](docs/evidence/cloud-connection-copy/before-after.png)
- [docs/pr-assets/gemini-4-argon/README.md](docs/pr-assets/gemini-4-argon/README.md)
- [docs/pr-assets/gemini-4-argon/after.jpg](docs/pr-assets/gemini-4-argon/after.jpg)
- [docs/pr-assets/gemini-4-argon/before.jpg](docs/pr-assets/gemini-4-argon/before.jpg)
- [packages/ai-gateway/src/providers/gemini-argon.ts](packages/ai-gateway/src/providers/gemini-argon.ts)

</details>



## Purpose and scope

This page describes the standalone chat UI’s visible message-list and composer interfaces, the send-transport boundary, markdown and chart-related rendering components, mention-related utilities, tool presentation, and prompt-wrapper handling. The supplied code identifies the client-side prompt preparation and wrapper-cleanup surfaces; it does not include the implementation of the system-prompt builder, so that construction is not detailed here. [apps/screenpipe-app-tauri/components/chat/standalone/chat-message-list.tsx:77-120]()[apps/screenpipe-app-tauri/components/chat/standalone/composer-controls-row.tsx:34-48]()[apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-pi-send-transport.ts:19-33]()[apps/screenpipe-app-tauri/lib/chat-utils.ts:39-107]()

Sources: [apps/screenpipe-app-tauri/components/chat/standalone/chat-message-list.tsx:77-120](), [apps/screenpipe-app-tauri/components/chat/standalone/composer-controls-row.tsx:34-48](), [apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-pi-send-transport.ts:19-33](), [apps/screenpipe-app-tauri/lib/chat-utils.ts:39-107]()

## Chat Message List and Streaming Rendering

`ChatMessageList` is the message-list component. Its props include the `Message[]`, loading and streaming flags, active-agent and turn-liveness state, message-edit state, citation-plan and copy state, and callbacks for operations such as retrying, branching, opening previews, and sending a follow-up. This makes the list a rendering and interaction boundary: its caller supplies conversation state and handlers. [apps/screenpipe-app-tauri/components/chat/standalone/chat-message-list.tsx:77-120]()

The component receives `messages`, `isLoading`, and `isStreaming`, along with UI state such as `highlightedMessageId`, `editingMessageId`, and `openMessageMenuId`. The available excerpt establishes these inputs but does not show the component’s full message-rendering loop; avoid inferring finer rendering or update mechanics from the props alone. [apps/screenpipe-app-tauri/components/chat/standalone/chat-message-list.tsx:77-120]()[apps/screenpipe-app-tauri/components/chat/standalone/chat-message-list.tsx:122-165]()

`MessageContent` is imported by `ChatMessageList` as the content-rendering component. Its implementation imports `Message`, `ToolCall`, and `ContentBlock` types and includes rendering dependencies for markdown, charts, structured output, rich results, and tool presentation. [apps/screenpipe-app-tauri/components/chat/standalone/chat-message-list.tsx:10-20]()[apps/screenpipe-app-tauri/components/chat/standalone/message-content.tsx:10-66]()

The list’s interface supports editing, copying, retries, conversation branching, collapsed steer-work toggling, rich-result actions, connection actions, and selected-text actions. These are exposed through props; the excerpt does not establish the internal behavior of every callback. [apps/screenpipe-app-tauri/components/chat/standalone/chat-message-list.tsx:83-118]()

`resizeMessageEditTextarea` sets the textarea height from its scroll height, caps it at `MAX_MESSAGE_EDIT_HEIGHT_PX` (240 pixels), and enables vertical scrolling when content exceeds that limit. `formatMessageHoverTime` and `formatMessageFullTime` convert timestamps into localized time strings after validating the date. [apps/screenpipe-app-tauri/components/chat/standalone/chat-message-list.tsx:45-75]()

Sources: [apps/screenpipe-app-tauri/components/chat/standalone/chat-message-list.tsx:45-75](), [apps/screenpipe-app-tauri/components/chat/standalone/chat-message-list.tsx:77-120](), [apps/screenpipe-app-tauri/components/chat/standalone/chat-message-list.tsx:122-165](), [apps/screenpipe-app-tauri/components/chat/standalone/message-content.tsx:10-66]()

### Message rendering boundary

The diagram maps the names used by the UI to their code-level boundaries. It represents component relationships and declared inputs, not an inferred event-by-event streaming implementation. [apps/screenpipe-app-tauri/components/chat/standalone/chat-message-list.tsx:77-120]()[apps/screenpipe-app-tauri/components/chat/standalone/chat-message-list.tsx:122-165]()[apps/screenpipe-app-tauri/components/chat/standalone/message-content.tsx:10-66]()

**Diagram: Message-list component boundary**

```mermaid
flowchart TD
    caller["Chat UI caller"] -->|"messages and turn state"| list["ChatMessageList"]
    list -->|"message content"| content["MessageContent"]
    list -->|"user interaction callbacks"| actions["Edit, retry, branch, copy, and action handlers"]
    content -->|"Message, ToolCall, ContentBlock"| rendering["Markdown, charts, tool presentation, and structured output"]
```

Sources: [apps/screenpipe-app-tauri/components/chat/standalone/chat-message-list.tsx:77-120](), [apps/screenpipe-app-tauri/components/chat/standalone/chat-message-list.tsx:122-165](), [apps/screenpipe-app-tauri/components/chat/standalone/message-content.tsx:10-66]()

## Markdown and Chart Blocks

`MarkdownBlock` renders chat text using `ChatMarkdown` from `@screenpipe/workflows-ui/chat` and shared markdown helpers including `MemoizedReactMarkdown`. It configures GitHub-flavored markdown and a rehype pipeline that processes raw HTML, sanitizes it, and prefixes in-page links. [apps/screenpipe-app-tauri/components/chat/markdown-block.tsx:6-29]()[apps/screenpipe-app-tauri/components/chat/markdown-block.tsx:45-84]()

Before rendering, `MarkdownBlock` rewrites local markdown links for chat. For assistant content, it also passes text through `sanitizeToolCallXml`; user text does not take that assistant-only sanitization path. The component supports optional additional remark plugins, a custom URL transform, custom link rendering, image suppression, and special-code-block rendering. [apps/screenpipe-app-tauri/components/chat/markdown-block.tsx:93-122]()[apps/screenpipe-app-tauri/components/chat/markdown-block.tsx:124-149]()

The chat sanitizer extends the default schema with `u`, `mark`, and `small`, removes `picture` and `source`, strips styles, and uses a clobber prefix for IDs. The code comments explain that the sanitizer keeps formatting while dropping risky HTML elements and attributes; URL handling is delegated to the configured URL transform. [apps/screenpipe-app-tauri/components/chat/markdown-block.tsx:33-57]()

During streaming, the documented strategy is to parse and commit complete markdown blocks at blank-line or closed-fence boundaries while leaving the unfinished tail as plain text. The component’s comments state that completed blocks are independently memoized to avoid reparsing earlier blocks, and that completion forces the full render. [apps/screenpipe-app-tauri/components/chat/markdown-block.tsx:86-91]()

`MessageContent` imports `renderChartFence` and lazily loads `MermaidDiagram` through `MermaidDiagramBlock`, which displays a loading fallback while the diagram module is unavailable. The provided excerpt shows these integration points, but not the full special-code-block dispatch logic. [apps/screenpipe-app-tauri/components/chat/standalone/message-content.tsx:50-59]()[apps/screenpipe-app-tauri/components/chat/standalone/message-content.tsx:71-89]()

**Diagram: Markdown rendering pipeline**

```mermaid
flowchart TD
    text["MarkdownBlock text"] --> rewrite["rewriteLocalMarkdownLinksForChat"]
    rewrite --> assistantCheck{"Assistant content?"}
    assistantCheck -->|"yes"| xml["sanitizeToolCallXml"]
    assistantCheck -->|"no"| plugins["remarkGfm and optional plugins"]
    xml --> plugins
    plugins --> raw["rehypeRaw"]
    raw --> sanitize["rehypeSanitize with chatSanitizeSchema"]
    sanitize --> prefix["rehypePrefixInPageLinks"]
    prefix --> markdown["MemoizedReactMarkdown and configured components"]
    markdown --> url["chatUrlTransform or supplied urlTransform"]
    content["MessageContent"] --> mermaid["MermaidDiagramBlock"]
    mermaid --> lazy["Lazy MermaidDiagram"]
```

Sources: [apps/screenpipe-app-tauri/components/chat/markdown-block.tsx:33-57](), [apps/screenpipe-app-tauri/components/chat/markdown-block.tsx:68-84](), [apps/screenpipe-app-tauri/components/chat/markdown-block.tsx:124-149](), [apps/screenpipe-app-tauri/components/chat/standalone/message-content.tsx:50-59](), [apps/screenpipe-app-tauri/components/chat/standalone/message-content.tsx:71-89]()

## Mentions

`use-pi-send-transport.ts` imports `normalizeComposerMentionsForModel` from `lib/chat-utils`, establishing a mention-normalization dependency at the send-transport boundary. The supplied excerpt does not show the call site, so it does not establish when or how the normalization function is applied. [apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-pi-send-transport.ts:29-33]()

The chat utilities file also imports `BUILTIN_COMPOSER_COMMANDS` and exposes the `ComposerCommandId` type, identifying shared command-related composer utilities. The implementation of mention suggestions and the `useChatMentions` hook is not included in the supplied file excerpts, so its detailed suggestion behavior cannot be documented here. [apps/screenpipe-app-tauri/lib/chat-utils.ts:15-21]()

Sources: [apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-pi-send-transport.ts:29-33](), [apps/screenpipe-app-tauri/lib/chat-utils.ts:15-21]()

## Tool Presentation

`MessageContent` imports tool-presentation helpers from `lib/chat/tool-presentation.ts`, including `classifyCurl`, `summarizeToolResult`, `formatToolResult`, `presentToolActivity`, and `presentToolActivityStatus`. It also imports `renderChartFence`, structured-output renderers, and rich-result helpers, making it the UI integration point for several kinds of assistant output. [apps/screenpipe-app-tauri/components/chat/standalone/message-content.tsx:29-66]()

`effectiveCommand` returns the command string for a `bash` tool call. For other tool names, it asks `mcpScreenpipeCommand` to map the tool name and arguments to an equivalent Screenpipe command. `extractAppFromToolCall`, `extractConnectionIconFromToolCall`, and `extractWebTargetFromToolCall` then use `classifyCurl` on that effective command. [apps/screenpipe-app-tauri/components/chat/standalone/message-content.tsx:91-119]()

`bashToolDetailsPresentation` builds a display model from the effective command. For an external web request it includes the target domain and method; for a local Screenpipe URL it includes the endpoint, method, and selected query parameters. When a `/raw_sql` request has a JSON body containing a query, it may also add detected table names. [apps/screenpipe-app-tauri/components/chat/standalone/message-content.tsx:121-179]()

**Diagram: Tool-call presentation mapping**

```mermaid
flowchart TD
    call["ToolCall"] --> effective["effectiveCommand"]
    effective --> bash{"toolName is bash?"}
    bash -->|"yes"| command["args.command"]
    bash -->|"no"| mcp["mcpScreenpipeCommand"]
    command --> classify["classifyCurl"]
    mcp --> classify
    classify --> extract["App, connection icon, and web-target extraction"]
    effective --> details["bashToolDetailsPresentation"]
    details --> fields["Endpoint or domain, method, and selected parameters"]
    details --> result["summarizeToolResult"]
    extract --> presentation["MessageContent presentation"]
    fields --> presentation
    result --> presentation
```

Sources: [apps/screenpipe-app-tauri/components/chat/standalone/message-content.tsx:91-119](), [apps/screenpipe-app-tauri/components/chat/standalone/message-content.tsx:121-179](), [apps/screenpipe-app-tauri/components/chat/standalone/message-content.tsx:29-49]()

## System Prompt Construction

The supplied code excerpt does not include a system-prompt builder, so this section documents the client-side handling of injected prompt wrappers rather than claiming how the full system prompt is constructed.

`isInjectedTitleSourcePrompt` identifies content that should not be used as a conversation title source. It filters `<conversation_history>` prompts and bare `<role>` metadata, optionally followed by `<system>` metadata, while treating a role tag followed by user text as real content. `isConversationHistorySyncPrompt` is the narrower check for a conversation-history wrapper. [apps/screenpipe-app-tauri/lib/chat-utils.ts:23-65]()

`isConnectionsContextPrompt` detects a `<connections_context>` wrapper. `extractConnectionsContextUserText` returns the text after its closing tag, and `extractInjectedUserText` strips the connections-context wrapper before attempting to strip a conversation-history wrapper. [apps/screenpipe-app-tauri/lib/chat-utils.ts:75-107]()

The code also identifies stored titles beginning with `<conversation_history>`, `<connections_context>`, or `<screenpipe-system-context>` as injected titles. This is a display-time safety check described in the utility’s comments. [apps/screenpipe-app-tauri/lib/chat-utils.ts:109-121]()

**Diagram: Prompt-wrapper cleanup and title filtering**

```mermaid
flowchart TD
    echoed["Pi-echoed user text"] --> connections{"isConnectionsContextPrompt"}
    connections -->|"yes"| stripConnections["extractConnectionsContextUserText"]
    connections -->|"no"| historyInput["Original value"]
    stripConnections --> historyInput
    historyInput --> history{"isConversationHistorySyncPrompt"}
    history -->|"yes"| stripHistory["extractConversationHistorySyncUserText"]
    history -->|"no"| result["Text for display or title handling"]
    stripHistory --> result
    prompt["Candidate title-source prompt"] --> filter["isInjectedTitleSourcePrompt"]
    stored["Stored title"] --> storedFilter["isInjectedTitle"]
```

Sources: [apps/screenpipe-app-tauri/lib/chat-utils.ts:23-73](), [apps/screenpipe-app-tauri/lib/chat-utils.ts:75-121]()

## Standalone Chat Composer

The supplied files expose composer-related controls and send-transport logic, but do not include the `ComposerInputBox` implementation. `ComposerControlsRow` receives `canChat`, pending and streaming state, filter controls, model controls, coding-workspace controls, optional dictation props, and send-button state. It renders a compact controls row, including a filter/attachment menu that passes mention suggestion data and filter actions to `ComposerUtilityMenu`. [apps/screenpipe-app-tauri/components/chat/standalone/composer-controls-row.tsx:34-59]()[apps/screenpipe-app-tauri/components/chat/standalone/composer-controls-row.tsx:81-153]()

For ACP presets, `ComposerControlsRow` renders ACP permission controls and uses the active preset’s ACP agent identifier. The component’s comments distinguish ACP configuration from the thinking-level control used for non-ACP providers. [apps/screenpipe-app-tauri/components/chat/standalone/composer-controls-row.tsx:66-79]()[apps/screenpipe-app-tauri/components/chat/standalone/composer-controls-row.tsx:156-159]()

The `useChatPrefillListener` hook listens for the `chat-prefill` Tauri event. It normalizes incoming image data URLs and checks whether the event should be handled by the current window. For auto-send events with a prompt, it joins trimmed context and prompt into the message and uses `displayLabel` when available as the visible prompt. [apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-chat-window-events.ts:117-168]()[apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-chat-window-events.ts:170-183]()

The send-transport module imports message-preparation helpers for images, attached documents, conversation history, and externalized prepared messages. It also defines dispatch-recovery helpers: `isRecoverablePiPromptDispatchError` classifies selected process/dispatch failures, while `dispatchPiPromptWithRecovery` retries once after invoking a recovery callback when the first dispatch returns one of those errors. [apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-pi-send-transport.ts:19-33]()[apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-pi-send-transport.ts:74-105]()

`awaitPiStartInFlight` waits while the start-in-flight reference remains set. `prepareCodingWorkspaceForSend` optionally prepares a workspace; when preparation creates one, it waits for Pi startup, stops the current session, updates Pi information, and marks the session as unsynchronized before allowing the send to proceed. [apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-pi-send-transport.ts:107-123]()[apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-pi-send-transport.ts:125-174]()

**Diagram: Composer-to-send transport boundaries**

```mermaid
flowchart TD
    user["User composer input"] --> controls["ComposerControlsRow"]
    controls --> utility["ComposerUtilityMenu and filter or mention data"]
    event["Tauri chat-prefill event"] --> listener["useChatPrefillListener"]
    listener --> windowCheck["shouldHandleChatPrefillForWindow"]
    windowCheck --> message["Context, prompt, displayLabel, and normalized images"]
    message --> send["Send-message callback"]
    send --> workspace["prepareCodingWorkspaceForSend"]
    workspace --> dispatch["dispatchPiPromptWithRecovery"]
    dispatch --> recoverable["isRecoverablePiPromptDispatchError"]
    dispatch --> pi["Pi command transport"]
```

Sources: [apps/screenpipe-app-tauri/components/chat/standalone/composer-controls-row.tsx:34-59](), [apps/screenpipe-app-tauri/components/chat/standalone/composer-controls-row.tsx:119-153](), [apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-chat-window-events.ts:117-183](), [apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-pi-send-transport.ts:74-105](), [apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-pi-send-transport.ts:107-174]()

Sources: [apps/screenpipe-app-tauri/components/chat/standalone/composer-controls-row.tsx:34-59](), [apps/screenpipe-app-tauri/components/chat/standalone/composer-controls-row.tsx:66-79](), [apps/screenpipe-app-tauri/components/chat/standalone/composer-controls-row.tsx:81-159](), [apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-chat-window-events.ts:117-183](), [apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-pi-send-transport.ts:19-33](), [apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-pi-send-transport.ts:74-105](), [apps/screenpipe-app-tauri/components/chat/standalone/hooks/use-pi-send-transport.ts:107-174]()

---

