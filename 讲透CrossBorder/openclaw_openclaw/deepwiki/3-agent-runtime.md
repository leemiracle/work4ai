<!-- source: DeepWiki mcp.deepwiki.com · repo openclaw/openclaw · page 3 Agent Runtime · fetched 2026-11-17 -->

# Agent Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/test-lines-allocations/agent-tool-completion-promise.txt](config/test-lines-allocations/agent-tool-completion-promise.txt)
- [config/test-lines-allocations/attachment-file-link-recovery.txt](config/test-lines-allocations/attachment-file-link-recovery.txt)
- [config/test-lines-allocations/expanded-table-close-control.txt](config/test-lines-allocations/expanded-table-close-control.txt)
- [docs/agent-runtime-architecture.md](docs/agent-runtime-architecture.md)
- [docs/concepts/agent-loop.md](docs/concepts/agent-loop.md)
- [docs/providers/openai/authentication.md](docs/providers/openai/authentication.md)
- [extensions/codex/src/app-server/event-projector.native-failures.test.ts](extensions/codex/src/app-server/event-projector.native-failures.test.ts)
- [extensions/codex/src/app-server/event-projector.output-fidelity.test.ts](extensions/codex/src/app-server/event-projector.output-fidelity.test.ts)
- [extensions/codex/src/test-support/event-projection.bench.ts](extensions/codex/src/test-support/event-projection.bench.ts)
- [extensions/telegram/src/bot-handlers.types.ts](extensions/telegram/src/bot-handlers.types.ts)
- [packages/agent-core/src/agent-loop.async-tools.test.ts](packages/agent-core/src/agent-loop.async-tools.test.ts)
- [packages/agent-core/src/agent-loop.streaming.test.ts](packages/agent-core/src/agent-loop.streaming.test.ts)
- [packages/agent-core/src/agent-loop.test-support.ts](packages/agent-core/src/agent-loop.test-support.ts)
- [packages/agent-core/src/agent-loop.test.ts](packages/agent-core/src/agent-loop.test.ts)
- [packages/agent-core/src/agent-stream-response.ts](packages/agent-core/src/agent-stream-response.ts)
- [packages/gateway-protocol/src/schema/logs-chat.test.ts](packages/gateway-protocol/src/schema/logs-chat.test.ts)
- [packages/gateway-protocol/src/schema/logs-chat.ts](packages/gateway-protocol/src/schema/logs-chat.ts)
- [scripts/perf/agent-stream-update-measure.ts](scripts/perf/agent-stream-update-measure.ts)
- [scripts/perf/assistant-thinking-measure.ts](scripts/perf/assistant-thinking-measure.ts)
- [scripts/perf/embedded-subscribe-events-measure.ts](scripts/perf/embedded-subscribe-events-measure.ts)
- [scripts/perf/terminal-assistant-snapshot-measure.ts](scripts/perf/terminal-assistant-snapshot-measure.ts)
- [src/agents/embedded-agent-error-observation.test.ts](src/agents/embedded-agent-error-observation.test.ts)
- [src/agents/embedded-agent-error-observation.ts](src/agents/embedded-agent-error-observation.ts)
- [src/agents/embedded-agent-runner/run.incomplete-turn.classification.test.ts](src/agents/embedded-agent-runner/run.incomplete-turn.classification.test.ts)
- [src/agents/embedded-agent-runner/run/attempt-finalize.media.test.ts](src/agents/embedded-agent-runner/run/attempt-finalize.media.test.ts)
- [src/agents/embedded-agent-runner/run/attempt-terminal-evidence.ts](src/agents/embedded-agent-runner/run/attempt-terminal-evidence.ts)
- [src/agents/embedded-agent-runner/run/incomplete-turn-classification.ts](src/agents/embedded-agent-runner/run/incomplete-turn-classification.ts)
- [src/agents/embedded-agent-runner/run/incomplete-turn-recovery.test.ts](src/agents/embedded-agent-runner/run/incomplete-turn-recovery.test.ts)
- [src/agents/embedded-agent-runner/run/incomplete-turn-recovery.ts](src/agents/embedded-agent-runner/run/incomplete-turn-recovery.ts)
- [src/agents/embedded-agent-runner/run/incomplete-turn-resolution.ts](src/agents/embedded-agent-runner/run/incomplete-turn-resolution.ts)
- [src/agents/embedded-agent-runner/run/llm-idle-timeout.responses-loopback.test.ts](src/agents/embedded-agent-runner/run/llm-idle-timeout.responses-loopback.test.ts)
- [src/agents/embedded-agent-runner/run/settled-tool-evidence.test.ts](src/agents/embedded-agent-runner/run/settled-tool-evidence.test.ts)
- [src/agents/embedded-agent-runner/run/settled-turn-finalization.qwen.test.ts](src/agents/embedded-agent-runner/run/settled-turn-finalization.qwen.test.ts)
- [src/agents/embedded-agent-runner/run/settled-turn-finalization.stale-error.test.ts](src/agents/embedded-agent-runner/run/settled-turn-finalization.stale-error.test.ts)
- [src/agents/embedded-agent-runner/run/stream-wrapper.test.ts](src/agents/embedded-agent-runner/run/stream-wrapper.test.ts)
- [src/agents/embedded-agent-runner/run/stream-wrapper.ts](src/agents/embedded-agent-runner/run/stream-wrapper.ts)
- [src/agents/embedded-agent-runner/run/terminal-resolution.settled-request.test.ts](src/agents/embedded-agent-runner/run/terminal-resolution.settled-request.test.ts)
- [src/agents/embedded-agent-runner/run/terminal-resolution.test.ts](src/agents/embedded-agent-runner/run/terminal-resolution.test.ts)
- [src/agents/embedded-agent-runner/run/terminal-resolution.tool-error.test.ts](src/agents/embedded-agent-runner/run/terminal-resolution.tool-error.test.ts)
- [src/agents/embedded-agent-runner/run/terminal-resolution.ts](src/agents/embedded-agent-runner/run/terminal-resolution.ts)
- [src/agents/embedded-agent-subscribe.assistant-snapshot.test.ts](src/agents/embedded-agent-subscribe.assistant-snapshot.test.ts)
- [src/agents/embedded-agent-subscribe.assistant-snapshot.ts](src/agents/embedded-agent-subscribe.assistant-snapshot.ts)
- [src/agents/embedded-agent-subscribe.handlers.lifecycle.ts](src/agents/embedded-agent-subscribe.handlers.lifecycle.ts)
- [src/agents/embedded-agent-subscribe.handlers.messages.lifecycle.ts](src/agents/embedded-agent-subscribe.handlers.messages.lifecycle.ts)
- [src/agents/embedded-agent-subscribe.handlers.ts](src/agents/embedded-agent-subscribe.handlers.ts)
- [src/agents/embedded-agent-subscribe.handlers.types.ts](src/agents/embedded-agent-subscribe.handlers.types.ts)
- [src/agents/embedded-agent-subscribe.model-state.test.ts](src/agents/embedded-agent-subscribe.model-state.test.ts)
- [src/agents/embedded-agent-subscribe.model-state.ts](src/agents/embedded-agent-subscribe.model-state.ts)
- [src/agents/embedded-agent-subscribe.partial-reply-lifecycle.test.ts](src/agents/embedded-agent-subscribe.partial-reply-lifecycle.test.ts)
- [src/agents/sessions/agent-session-base.ts](src/agents/sessions/agent-session-base.ts)
- [src/agents/sessions/agent-session-loop-correctness.test.ts](src/agents/sessions/agent-session-loop-correctness.test.ts)
- [src/auto-reply/reply/agent-runner-fallback-settlement.ts](src/auto-reply/reply/agent-runner-fallback-settlement.ts)
- [src/cli/skills-cli.verify.process.test.ts](src/cli/skills-cli.verify.process.test.ts)
- [src/gateway/server-chat.native-provider-error.test.ts](src/gateway/server-chat.native-provider-error.test.ts)
- [src/gateway/server-methods/chat.abort-session-fence.rpc.test.ts](src/gateway/server-methods/chat.abort-session-fence.rpc.test.ts)
- [src/gateway/worker-environments/environment-recipe.test.ts](src/gateway/worker-environments/environment-recipe.test.ts)
- [src/gateway/worker-environments/node-workspace-transfer-pack.test.ts](src/gateway/worker-environments/node-workspace-transfer-pack.test.ts)
- [src/tui/tui-pty-harness.e2e.test.ts](src/tui/tui-pty-harness.e2e.test.ts)
- [src/tui/tui-session-identity-pty.e2e.test.ts](src/tui/tui-session-identity-pty.e2e.test.ts)
- [test/e2e/qa-lab/runtime/agent-session-dedup-reconnect.e2e.test.ts](test/e2e/qa-lab/runtime/agent-session-dedup-reconnect.e2e.test.ts)
- [test/e2e/qa-lab/runtime/agent-session-scope-continuity.e2e.test.ts](test/e2e/qa-lab/runtime/agent-session-scope-continuity.e2e.test.ts)
- [test/e2e/qa-lab/runtime/agent-session-streaming.e2e.test.ts](test/e2e/qa-lab/runtime/agent-session-streaming.e2e.test.ts)
- [test/e2e/qa-lab/runtime/agent-terminal-delivery.e2e.test.ts](test/e2e/qa-lab/runtime/agent-terminal-delivery.e2e.test.ts)
- [test/e2e/qa-lab/runtime/cloud-worker-midturn-loss.e2e.test.ts](test/e2e/qa-lab/runtime/cloud-worker-midturn-loss.e2e.test.ts)
- [test/e2e/qa-lab/runtime/codex-auth-product-proof.e2e.test.ts](test/e2e/qa-lab/runtime/codex-auth-product-proof.e2e.test.ts)
- [test/e2e/qa-lab/runtime/gateway-heartbeat-session-routing.e2e.test.ts](test/e2e/qa-lab/runtime/gateway-heartbeat-session-routing.e2e.test.ts)
- [ui/src/components/markdown-audio-transcript.test.ts](ui/src/components/markdown-audio-transcript.test.ts)
- [ui/src/components/markdown-file-links.ts](ui/src/components/markdown-file-links.ts)
- [ui/src/components/markdown-hex-colors.test.ts](ui/src/components/markdown-hex-colors.test.ts)
- [ui/src/components/markdown-links.test.ts](ui/src/components/markdown-links.test.ts)
- [ui/src/components/markdown-parser.ts](ui/src/components/markdown-parser.ts)
- [ui/src/e2e/background-presentation.e2e.test.ts](ui/src/e2e/background-presentation.e2e.test.ts)
- [ui/src/e2e/chat-audio-transcript.e2e.test.ts](ui/src/e2e/chat-audio-transcript.e2e.test.ts)
- [ui/src/e2e/chat-markdown-table-interactions.e2e.test.ts](ui/src/e2e/chat-markdown-table-interactions.e2e.test.ts)
- [ui/src/e2e/chat-text-selection.e2e.test.ts](ui/src/e2e/chat-text-selection.e2e.test.ts)
- [ui/src/e2e/chat-transcript-disclosure-anchor.e2e.test.ts](ui/src/e2e/chat-transcript-disclosure-anchor.e2e.test.ts)
- [ui/src/e2e/external-session-catalogs.e2e.test.ts](ui/src/e2e/external-session-catalogs.e2e.test.ts)
- [ui/src/e2e/login-gate-e2e.test-support.ts](ui/src/e2e/login-gate-e2e.test-support.ts)
- [ui/src/e2e/native-plugin-navigation.e2e.test.ts](ui/src/e2e/native-plugin-navigation.e2e.test.ts)
- [ui/src/e2e/native-plugin-ui.test-support.ts](ui/src/e2e/native-plugin-ui.test-support.ts)
- [ui/src/e2e/new-session-page.cloud-startup.e2e.test.ts](ui/src/e2e/new-session-page.cloud-startup.e2e.test.ts)
- [ui/src/e2e/session-dashboard-active-panel.e2e.test.ts](ui/src/e2e/session-dashboard-active-panel.e2e.test.ts)
- [ui/src/e2e/session-dashboard.test-support.ts](ui/src/e2e/session-dashboard.test-support.ts)
- [ui/src/pages/chat/chat-gateway.test.ts](ui/src/pages/chat/chat-gateway.test.ts)
- [ui/src/pages/plugin/route.tsx](ui/src/pages/plugin/route.tsx)
- [ui/src/styles/chat/text.css](ui/src/styles/chat/text.css)
- [ui/src/test-helpers/chat-layout-menu.ts](ui/src/test-helpers/chat-layout-menu.ts)

</details>



The Agent Runtime is OpenClaw's execution engine for AI agent interactions, powered by Pi Agent Core. It orchestrates model inference, tool execution, context management, and session state across multiple providers (OpenAI, Anthropic, Google, local models, etc.) [src/agents/system-prompt.ts:1-5](). 

The runtime translates natural language intents into structured code execution and model interactions, managing state transitions between user inputs and agent responses [docs/concepts/agent-loop.md:9-12]().

## Architecture Overview

The Agent Runtime consists of several interconnected subsystems bridging high-level agent logic with model providers and local tools. It utilizes an orchestration layer managing the lifecycle of an "attempt," which includes environment bootstrapping, tool preparation, and the model interaction loop [src/agents/simple-completion-runtime.ts:1-6]().

### System Architecture Diagram
The following diagram illustrates how high-level runtime concepts map to internal code structures, emphasizing the role of prepared runtimes in stabilizing execution environments.

```mermaid
graph TB
    subgraph "Entry_Points"
        runEmbeddedAgent["runEmbeddedAgent"]
        runEmbeddedAttempt["runEmbeddedAttempt"]
    end

    subgraph "Environment_Preparation"
        preparedRuntime["PreparedModelRuntime"]
        owner["PreparedModelRuntimeOwner"]
        build["startSerializedSnapshotBuild"]
    end

    subgraph "Execution_Layer"
        executionPhase["runEmbeddedAttemptExecutionPhase"]
        truncation["truncateToolResultMessage"]
    end

    subgraph "Context_and_Tools"
        contextGuard["markTranscriptPromptText"]
        bundleTools["prepareEmbeddedAttemptBundleTools"]
    end

    runEmbeddedAgent --> runEmbeddedAttempt
    runEmbeddedAttempt --> preparedRuntime
    preparedRuntime --> owner
    owner --> build
    runEmbeddedAttempt --> executionPhase
    executionPhase --> truncation
    executionPhase --> contextGuard
    runEmbeddedAttempt --> bundleTools
```
Sources: [src/agents/simple-completion-runtime.ts:1-6]()

### Data Flow: Natural Language to Code Entity
This diagram bridges natural language requests to the specific code entities handling them within the Agent Runtime.

```mermaid
graph LR
    UserRequest[""User Message""] -- "1. Orchestration" --> Orchestrator["runEmbeddedAgent"]
    Orchestrator -- "2. Auth/Model Discovery" --> Snapshot["loadPreparedModelRuntimeSnapshot"]
    Snapshot -- "3. Build" --> Worker["createPreparedModelCatalogWorker"]
    Orchestrator -- "4. Attempt" --> Attempt["runEmbeddedAttempt"]
    Attempt -- "5. Context Budget" --> Guard["truncateToolResultToChars"]
    Attempt -- "6. Persistence" --> Rewrite["rewriteTranscriptEntriesInSessionManager"]
```
Sources: [src/agents/simple-completion-runtime.ts:1-6](), [docs/concepts/agent-loop.md:13-25]()

---

## Sub-Topics and Child Pages

- **3.1 Execution Pipeline** — Deep dive into the embedded agent runner lifecycle: attempt preparation, streaming, tool-call repair/normalization, retry loops, failover, terminal resolution, incomplete-turn and context-overflow recovery [src/auto-reply/reply/agent-runner-failure-reply.ts:70-119](). For details, see [Execution Pipeline](#3.1).
  Sources: [src/auto-reply/reply/agent-runner-failure-reply.ts:70-119](), [docs/concepts/agent-loop.md:76-85]()

- **3.2 System Prompt & Context** — Explain system prompt construction via `buildAgentSystemPrompt`, prompt modes, prompt caching, bootstrap files (`SOUL.md`, `AGENTS.md`), context engine, and dynamic context injection [src/agents/system-prompt.ts:1-5](). For details, see [System Prompt & Context](#3.2).
  Sources: [src/agents/system-prompt.ts:1-5]()

- **3.3 Model Providers & Authentication** — Document model provider configuration, prepared model runtime/catalog, auth resolution hierarchy, implicit provider discovery, OAuth plugins, and local model services [src/agents/simple-completion-runtime.ts:56-58](). For details, see [Model Providers & Authentication](#3.3).
  Sources: [src/agents/simple-completion-runtime.ts:56-58](), [src/agents/model-selection-shared.ts:1-4]()

- **3.4 Tools System** — Overview of the tool system: tool creation, policy pipeline, schema normalization, tool search, execution, browser automation, web search/fetch via `net-policy`, and media tools [src/agents/openclaw-tools.ts:108-123](). For details, see [Tools System](#3.4).
  Sources: [src/agents/openclaw-tools.ts:108-123]()

- **3.5 Commands & Auto-Reply** — Explain the command registry, command detection, auto-reply pipeline, queueing/admission, and directive processing (such as inline formatting or mode switching) [src/agents/command/attempt-execution.ts:94-136](). For details, see [Commands & Auto-Reply](#3.5).
  Sources: [src/agents/command/attempt-execution.ts:94-136]()

- **3.6 Context Compaction** — Document session compaction lifecycle, safeguard mode, memory flush triggers, hooks, prompt caching, model-context projection, and post-compaction memory sync. For details, see [Context Compaction](#3.6).
  Sources: [src/agents/embedded-agent-runner/extra-params.ts:116-118]()

- **3.7 Automation & Cron** — Document the cron scheduler (`src/cron`): job types, scheduling syntax, isolated-agent runs, delivery modes, webhook posting, trigger scripts, run history/receipts, heartbeat integration, and the cron tool/CLI. For details, see [Automation & Cron](#3.7).
  Sources: [src/agents/system-prompt.ts:78-79]()

- **3.8 ACP & Sub-Agents** — Document the Agent Control Protocol control plane (`src/acp`, `packages/acp-core`), sessions spawn tool, sub-agent registry and lifecycle, announce delivery, yield/handoff, completion admission, orphan recovery, persistent bindings, and managed worktrees [src/agents/tools/sessions-spawn-tool.ts:1-10](). For details, see [ACP & Sub-Agents](#3.8).
  Sources: [src/agents/tools/sessions-spawn-tool.ts:1-10]()

- **3.9 Codex & CLI Backends** — Document the Codex app-server harness (JSON-RPC threads, run attempts, session catalog, transports, process containment, dynamic tools, native subagent monitor), agentsapi harness, CLI backends, and harness selection [docs/gateway/cli-backends.md:1-18](). For details, see [Codex & CLI Backends](#3.9).
  Sources: [docs/gateway/cli-backends.md:1-18]()

- **3.10 System Agent & Setup Assistant** — Document the `src/system-agent` subsystem: built-in assistant chat engine, operations parsing/execution, operator approvals, setup-inference provider detection and credential activation, hosted setup, rescue channel/policy, config write validation and redaction, probes, plugin install specs, TUI backend, and onboarding flows [src/gateway/server-methods/update.test.ts:1-10](). For details, see [System Agent & Setup Assistant](#3.10).
  Sources: [src/gateway/server-methods/update.test.ts:1-10]()

- **3.11 Voice, Talk & Realtime Audio** — Document the realtime voice subsystem (`src/talk` session runtime and talk-session controller, agent consult/talkback runtimes, audio codec/energy utilities, `src/gateway/talk` surfaces, transcription, TTS providers, meeting-bot capture, client UI and macOS relay, swabble wake-word daemon, and macos-mlx-tts Swift packages). For details, see [Voice, Talk & Realtime Audio](#3.11).
  Sources: [src/agents/system-prompt.ts:1-5]()

- **3.12 Decisions Engine** — Document the `src/decisions` subsystem: decision runtime and provider host, capability negotiation, OpenAI/SystemOne codecs, input/result validation (v1 and v2 types), registry adoption and provider reload, host billing and outcomes, the decision tool and attempt decision prefilter in the embedded agent runner, and plugin-sdk decisions surfaces. For details, see [Decisions Engine](#3.12).
  Sources: [src/agents/simple-completion-runtime.ts:1-6]()

---

