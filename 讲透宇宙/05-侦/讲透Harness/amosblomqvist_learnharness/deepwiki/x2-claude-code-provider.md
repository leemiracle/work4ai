<!-- source: DeepWiki mcp.deepwiki.com · repo amosblomqvist/learnharness · extra page Claude Code Provider · fetched 2026-11-13 -->

# Claude Code Provider

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/claude-code/route.ts](app/api/claude-code/route.ts)
- [components/model-catalog.ts](components/model-catalog.ts)
- [components/settings-signal.ts](components/settings-signal.ts)
- [components/settings/claude-code-status.tsx](components/settings/claude-code-status.tsx)
- [docs/claude-code.md](docs/claude-code.md)
- [docs/compaction-accounting.md](docs/compaction-accounting.md)
- [docs/custom-providers.md](docs/custom-providers.md)
- [src/agent/claude-code/binary.ts](src/agent/claude-code/binary.ts)
- [src/agent/claude-code/cli-events.ts](src/agent/claude-code/cli-events.ts)
- [src/agent/claude-code/constants.ts](src/agent/claude-code/constants.ts)
- [src/agent/claude-code/context-window.ts](src/agent/claude-code/context-window.ts)
- [src/agent/claude-code/live-processes.ts](src/agent/claude-code/live-processes.ts)
- [src/agent/claude-code/provider.ts](src/agent/claude-code/provider.ts)
- [src/agent/claude-code/reuse-context.ts](src/agent/claude-code/reuse-context.ts)
- [src/agent/claude-code/stream.ts](src/agent/claude-code/stream.ts)
- [src/agent/claude-code/tool-bridge.ts](src/agent/claude-code/tool-bridge.ts)
- [src/agent/claude-code/transcript.ts](src/agent/claude-code/transcript.ts)
- [src/core/contracts/claude-code.ts](src/core/contracts/claude-code.ts)
- [src/server/claude-code-config.ts](src/server/claude-code-config.ts)
- [src/server/claude-code.ts](src/server/claude-code.ts)
- [src/server/pricing.ts](src/server/pricing.ts)
- [tests/claude-code-binary.test.ts](tests/claude-code-binary.test.ts)
- [tests/claude-code-context-ui.test.tsx](tests/claude-code-context-ui.test.tsx)
- [tests/claude-code-context-window.test.ts](tests/claude-code-context-window.test.ts)
- [tests/claude-code-harness.test.ts](tests/claude-code-harness.test.ts)
- [tests/claude-code-provider.test.ts](tests/claude-code-provider.test.ts)
- [tests/claude-code-status-http.test.ts](tests/claude-code-status-http.test.ts)
- [tests/claude-code-status-ui.test.tsx](tests/claude-code-status-ui.test.tsx)
- [tests/claude-code-stream.test.ts](tests/claude-code-stream.test.ts)
- [tests/claude-code-tool-bridge.test.ts](tests/claude-code-tool-bridge.test.ts)
- [tests/claude-code-transcript.test.ts](tests/claude-code-transcript.test.ts)
- [tests/claude-code-usage.test.tsx](tests/claude-code-usage.test.tsx)
- [tests/claude-code-version-runner.test.ts](tests/claude-code-version-runner.test.ts)
- [tests/fixtures/claude-code/fake-claude.mjs](tests/fixtures/claude-code/fake-claude.mjs)
- [tests/pricing-native-parity.test.ts](tests/pricing-native-parity.test.ts)

</details>



## Purpose and Scope

This page documents the technical implementation of the **Claude Code Provider** (`src/agent/claude-code`) within LearnHarness. This subsystem allows LearnHarness to use an externally installed Claude Code CLI binary as a model execution backend, delegating model routing, authentication, and billing to the CLI while retaining full control over the agent loop, educational tools, questions, historical state, and background jobs.

Sources: [docs/claude-code.md:1-24]()

---

## Binary Discovery

The binary discovery module (`src/agent/claude-code/binary.ts`) locates the external `claude` executable across different host operating systems and path environments, specifically handling environments with minimal path variables like packaged desktop apps.

The lookup algorithm implemented in `resolveClaudeBinary` searches paths in a deterministic order:
1. Entries defined in the environment `PATH`.
2. Standard platform-specific known installation directories (`~/.local/bin`, `~/.claude/local`, npm global prefix paths, `/opt/homebrew/bin`, and `/usr/local/bin`).
3. On Windows (`getWindowsSearchSpec`), it enforces the selection of `claude.exe` and explicitly rejects `.cmd` stubs because Node's `spawn` requires a directly executable binary without an underlying shell wrapper.

```mermaid
graph TD
    A["getClaudeBinary"] --> B["resolveClaudeBinary"]
    B --> C{"platform === win32"}
    C -->|Yes| D["getWindowsSearchSpec: claude.exe & AppData/Roaming"]
    C -->|No| E["getPosixSearchSpec: claude & .npm-global/bin"]
    D --> F["Check PATH and knownDirs with isExecutableFile"]
    E --> F
    F --> G["Return absolute candidate path or null"]

    classDef default font-family:monospace;
```

*Diagram 1: Natural Language Space to Code Entity Space — Binary Discovery Subsystem*

Sources: [src/agent/claude-code/binary.ts:1-90](), [tests/claude-code-binary.test.ts:1-70]()

---

## CLI Event Stream Parsing

The CLI is launched with `--input-format stream-json` and `--output-format stream-json`, enabling bidirectional structured JSON streaming (`src/agent/claude-code/stream.ts`). The event stream parser (`src/agent/claude-code/cli-events.ts`) decodes stdout lines from the child process into typed `CliEvent` structures, including message starts, content block deltas, thinking blocks, tool input deltas, and usage statistics.

Incoming stream lines are parsed via `parseCliLine`, which classifies json objects by their `type` field (e.g., `stream_event`, `control_request`, `control_response`) and maps them into internal event representations consumed by the `ClaudeTurn` state machine.

Sources: [src/agent/claude-code/stream.ts:80-120](), [tests/claude-code-stream.test.ts:1-45]()

---

## Tool Bridge & Model Context Protocol (MCP)

To expose LearnHarness's declared tool suite to the Claude Code CLI without using unmonitored local execution, the provider sets up a token-protected loopback Model Context Protocol (MCP) server (`src/agent/claude-code/tool-bridge.ts`).

The bridge establishes a `StreamableHTTPClientTransport` server under `BRIDGE_SERVER_NAME` (`learnharness`). When the Claude CLI invokes a tool via MCP, the request is intercepted by `createToolBridge`, verified against active session capabilities and unique tool call identifiers (`claudecode/toolUseId`), and dispatched to the internal tool execution engine.

```mermaid
graph TD
    A["Claude CLI process"] -->|HTTP/MCP Request| B["StreamableHTTPClientTransport tool-bridge.ts"]
    B --> C["createToolBridge server"]
    C --> D["Verify Tool Authorization & ID"]
    D --> E["Execute Internal Harness Tool"]
    E --> F["Return Tool Result to CLI"]

    classDef default font-family:monospace;
```

*Diagram 2: Natural Language Space to Code Entity Space — MCP Tool Bridge*

Sources: [src/agent/claude-code/tool-bridge.ts:1-100](), [tests/claude-code-tool-bridge.test.ts:1-50]()

---

## Transcript & Session Reuse

The persistent LearnHarness transcript serves as the authoritative state representation rather than any CLI-saved session file (`src/agent/claude-code/transcript.ts`). 

- **Input Serialization**: `toClaudeInput` converts conversation histories and user prompts into the `stream-json` input format expected by `claude -p`.
- **Context Reuse**: `reuse-context.ts` (`conversationForReuse`, `configurationForReuse`) manages active child processes. A running CLI process may remain alive across turns while tools await results (such as an unanswered learner question), provided the owner, session ID, model, prompt, environment, and tool configuration match.

Sources: [src/agent/claude-code/transcript.ts:1-80](), [src/agent/claude-code/reuse-context.ts:1-27]()

---

## Live Processes & Idle Timeouts

Active child processes are tracked globally in `src/agent/claude-code/live-processes.ts` to coordinate resource clean-up and handle timeouts during held interactions.

- **Idle Timeout (`LIVE_PROCESS_IDLE_TIMEOUT_MS`)**: Set to 10 minutes (`10 * 60_000`), ensuring that unanswered question tools or stalled processes are automatically terminated and their associated timers cleaned up.
- **Process Management**: Functions `addLiveProcess`, `getLiveProcess`, and `removeLiveProcess` maintain the map of active `LiveProcess` instances, linking them to their corresponding owner symbols, session IDs, and active tool call identifiers.

Sources: [src/agent/claude-code/live-processes.ts:1-43]()

---

## Context Window Probing

Context windows and token limits are dynamically queried or estimated via `src/agent/claude-code/context-window.ts`. The `ContextWindowProbe` class interacts with the CLI control channel (`get_context_usage`) to retrieve effective session limits, gracefully falling back or returning unpriced metrics when metadata is absent due to CLI auto-compaction.

Sources: [src/agent/claude-code/context-window.ts:1-71](), [tests/claude-code-context-window.test.ts:1-40]()

---

## Maintainer Entry Points & Documentation

- **Core Module Path**: `src/agent/claude-code/`
- **Model Registration**: [`src/agent/models.ts`](../src/agent/models.ts)
- **Settings & Status API**: [`src/server/claude-code.ts`](../src/server/claude-code.ts), [`app/api/claude-code/route.ts`](../app/api/claude-code/route.ts)
- **User Guide**: [`docs/claude-code.md`](../docs/claude-code.md)

Sources: [docs/claude-code.md:57-61]()

---

