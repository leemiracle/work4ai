<!-- source: DeepWiki mcp.deepwiki.com · repo openclaw/openclaw · extra page Command System · fetched 2026-11-19 -->

# Command System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/knip-dynamic-consumers.mjs](config/knip-dynamic-consumers.mjs)
- [config/knip-vite-consumers.mjs](config/knip-vite-consumers.mjs)
- [config/knip.all-exports.config.ts](config/knip.all-exports.config.ts)
- [config/knip.config.ts](config/knip.config.ts)
- [config/knip.scripts-exports.config.ts](config/knip.scripts-exports.config.ts)
- [config/test-lines-allocations/ci-node-child-diagnostic-selection.txt](config/test-lines-allocations/ci-node-child-diagnostic-selection.txt)
- [config/test-lines-allocations/ci-node-lineage-dynamic-consumers.txt](config/test-lines-allocations/ci-node-lineage-dynamic-consumers.txt)
- [docs/cli/path.md](docs/cli/path.md)
- [extensions/azure-speech/tts.test.ts](extensions/azure-speech/tts.test.ts)
- [extensions/browser/src/browser-node-proxy.test.ts](extensions/browser/src/browser-node-proxy.test.ts)
- [extensions/browser/src/browser/chrome.graphics.ts](extensions/browser/src/browser/chrome.graphics.ts)
- [extensions/browser/src/browser/client-fetch.ts](extensions/browser/src/browser/client-fetch.ts)
- [extensions/browser/src/browser/routes/basic.ts](extensions/browser/src/browser/routes/basic.ts)
- [extensions/cerebras/onboard.test.ts](extensions/cerebras/onboard.test.ts)
- [extensions/codex/src/conversation-binding-node.test.ts](extensions/codex/src/conversation-binding-node.test.ts)
- [extensions/codex/src/plugin-marketplace-discovery.test.ts](extensions/codex/src/plugin-marketplace-discovery.test.ts)
- [extensions/discord/src/components.builders.ts](extensions/discord/src/components.builders.ts)
- [extensions/discord/src/monitor/message-handler.context-history.test.ts](extensions/discord/src/monitor/message-handler.context-history.test.ts)
- [extensions/discord/src/monitor/message-handler.preflight.test-helpers.ts](extensions/discord/src/monitor/message-handler.preflight.test-helpers.ts)
- [extensions/discord/src/monitor/message-handler.process.test-harness.ts](extensions/discord/src/monitor/message-handler.process.test-harness.ts)
- [extensions/discord/src/monitor/message-handler.process.test-helpers.ts](extensions/discord/src/monitor/message-handler.process.test-helpers.ts)
- [extensions/discord/src/monitor/message-handler.routing-preflight.test.ts](extensions/discord/src/monitor/message-handler.routing-preflight.test.ts)
- [extensions/facetime/src/preflight.ts](extensions/facetime/src/preflight.ts)
- [extensions/facetime/src/setup.ts](extensions/facetime/src/setup.ts)
- [extensions/feishu/src/doctor-contract.ts](extensions/feishu/src/doctor-contract.ts)
- [extensions/feishu/src/monitor.cleanup.test-helpers.ts](extensions/feishu/src/monitor.cleanup.test-helpers.ts)
- [extensions/feishu/src/monitor.state.ts](extensions/feishu/src/monitor.state.ts)
- [extensions/groq/index.test.ts](extensions/groq/index.test.ts)
- [extensions/imessage/src/monitor/dm-history.ts](extensions/imessage/src/monitor/dm-history.ts)
- [extensions/levanto/sage-validation.ts](extensions/levanto/sage-validation.ts)
- [extensions/line/src/doctor.ts](extensions/line/src/doctor.ts)
- [extensions/llm-task/index.ts](extensions/llm-task/index.ts)
- [extensions/llm-task/src/llm-task-tool.test.ts](extensions/llm-task/src/llm-task-tool.test.ts)
- [extensions/llm-task/src/llm-task-tool.ts](extensions/llm-task/src/llm-task-tool.ts)
- [extensions/minimax/onboard.test.ts](extensions/minimax/onboard.test.ts)
- [extensions/minimax/onboard.ts](extensions/minimax/onboard.ts)
- [extensions/oc-path/README.md](extensions/oc-path/README.md)
- [extensions/oc-path/src/cli-input-limits.test.ts](extensions/oc-path/src/cli-input-limits.test.ts)
- [extensions/oc-path/src/cli.test.ts](extensions/oc-path/src/cli.test.ts)
- [extensions/oc-path/src/cli.ts](extensions/oc-path/src/cli.ts)
- [extensions/oc-path/src/oc-path/ast.ts](extensions/oc-path/src/oc-path/ast.ts)
- [extensions/oc-path/src/oc-path/edit.ts](extensions/oc-path/src/oc-path/edit.ts)
- [extensions/oc-path/src/oc-path/find.ts](extensions/oc-path/src/oc-path/find.ts)
- [extensions/oc-path/src/oc-path/jsonc/parse.ts](extensions/oc-path/src/oc-path/jsonc/parse.ts)
- [extensions/oc-path/src/oc-path/jsonc/resolve-value.ts](extensions/oc-path/src/oc-path/jsonc/resolve-value.ts)
- [extensions/oc-path/src/oc-path/jsonc/resolve.ts](extensions/oc-path/src/oc-path/jsonc/resolve.ts)
- [extensions/oc-path/src/oc-path/jsonl/parse.ts](extensions/oc-path/src/oc-path/jsonl/parse.ts)
- [extensions/oc-path/src/oc-path/jsonl/resolve.ts](extensions/oc-path/src/oc-path/jsonl/resolve.ts)
- [extensions/oc-path/src/oc-path/oc-path.ts](extensions/oc-path/src/oc-path/oc-path.ts)
- [extensions/oc-path/src/oc-path/resolve.ts](extensions/oc-path/src/oc-path/resolve.ts)
- [extensions/oc-path/src/oc-path/sentinel.ts](extensions/oc-path/src/oc-path/sentinel.ts)
- [extensions/oc-path/src/oc-path/tests/find.test.ts](extensions/oc-path/src/oc-path/tests/find.test.ts)
- [extensions/oc-path/src/oc-path/tests/jsonc/parse.test.ts](extensions/oc-path/src/oc-path/tests/jsonc/parse.test.ts)
- [extensions/oc-path/src/oc-path/tests/jsonl/edit.test.ts](extensions/oc-path/src/oc-path/tests/jsonl/edit.test.ts)
- [extensions/oc-path/src/oc-path/tests/jsonl/emit.test.ts](extensions/oc-path/src/oc-path/tests/jsonl/emit.test.ts)
- [extensions/oc-path/src/oc-path/tests/scenarios/security-and-limits.test.ts](extensions/oc-path/src/oc-path/tests/scenarios/security-and-limits.test.ts)
- [extensions/oc-path/src/oc-path/tests/sentinel.test.ts](extensions/oc-path/src/oc-path/tests/sentinel.test.ts)
- [extensions/oc-path/src/oc-path/tests/universal.test.ts](extensions/oc-path/src/oc-path/tests/universal.test.ts)
- [extensions/oc-path/src/oc-path/tests/yaml/yaml-kind.test.ts](extensions/oc-path/src/oc-path/tests/yaml/yaml-kind.test.ts)
- [extensions/oc-path/src/oc-path/universal.ts](extensions/oc-path/src/oc-path/universal.ts)
- [extensions/oc-path/src/oc-path/yaml/edit.ts](extensions/oc-path/src/oc-path/yaml/edit.ts)
- [extensions/oc-path/src/oc-path/yaml/resolve.ts](extensions/oc-path/src/oc-path/yaml/resolve.ts)
- [extensions/onnx/src/decisions.test.ts](extensions/onnx/src/decisions.test.ts)
- [extensions/qa-lab/src/live-transports/matrix/substrate/client.ts](extensions/qa-lab/src/live-transports/matrix/substrate/client.ts)
- [extensions/qa-lab/src/live-transports/matrix/substrate/events.test.ts](extensions/qa-lab/src/live-transports/matrix/substrate/events.test.ts)
- [extensions/qa-lab/src/live-transports/matrix/substrate/harness.runtime-internals.ts](extensions/qa-lab/src/live-transports/matrix/substrate/harness.runtime-internals.ts)
- [extensions/qa-lab/src/live-transports/matrix/substrate/recording-proxy.ts](extensions/qa-lab/src/live-transports/matrix/substrate/recording-proxy.ts)
- [extensions/qa-lab/src/live-transports/slack/slack-live.capture.test.ts](extensions/qa-lab/src/live-transports/slack/slack-live.capture.test.ts)
- [extensions/radius/index.test.ts](extensions/radius/index.test.ts)
- [extensions/synology-chat/src/webhook-handler.ts](extensions/synology-chat/src/webhook-handler.ts)
- [extensions/tlon/src/setup-surface.ts](extensions/tlon/src/setup-surface.ts)
- [extensions/voice-call/src/providers/twilio/api.test.ts](extensions/voice-call/src/providers/twilio/api.test.ts)
- [extensions/xai/index.ts](extensions/xai/index.ts)
- [scripts/build-control-ui-projection-fixture.mts](scripts/build-control-ui-projection-fixture.mts)
- [scripts/generate-static-validators.mts](scripts/generate-static-validators.mts)
- [scripts/lib/node-diagnostic-report.mts](scripts/lib/node-diagnostic-report.mts)
- [scripts/perf/github-base-refresh-measure.ts](scripts/perf/github-base-refresh-measure.ts)
- [src/agents/command/shared-types.ts](src/agents/command/shared-types.ts)
- [src/agents/embedded-agent-runner/run/params.ts](src/agents/embedded-agent-runner/run/params.ts)
- [src/agents/embedded-agent-subscribe.e2e-harness.ts](src/agents/embedded-agent-subscribe.e2e-harness.ts)
- [src/agents/provider-transport-fetch.test-harness.ts](src/agents/provider-transport-fetch.test-harness.ts)
- [src/agents/subagents/registry/subagent-control-session.ts](src/agents/subagents/registry/subagent-control-session.ts)
- [src/agents/tools/tts-tool.test.ts](src/agents/tools/tts-tool.test.ts)
- [src/cli/cli-process-child.test-helpers.test.ts](src/cli/cli-process-child.test-helpers.test.ts)
- [src/cli/cli-process-child.test-helpers.ts](src/cli/cli-process-child.test-helpers.ts)
- [src/gateway/server-methods/presence-location-validator.generated.d.ts](src/gateway/server-methods/presence-location-validator.generated.d.ts)
- [src/gateway/session-lifecycle-state.test-support.ts](src/gateway/session-lifecycle-state.test-support.ts)
- [src/gateway/worker-environments/local-workspace-inventory.test.ts](src/gateway/worker-environments/local-workspace-inventory.test.ts)
- [src/gateway/worker-environments/local-workspace-inventory.ts](src/gateway/worker-environments/local-workspace-inventory.ts)
- [test/plugins/session-share-filters.integration.test.ts](test/plugins/session-share-filters.integration.test.ts)
- [test/plugins/session-share.test-support.ts](test/plugins/session-share.test-support.ts)
- [test/scripts/check-deadcode-exports.test.ts](test/scripts/check-deadcode-exports.test.ts)
- [ui/src/app-navigation-groups.test.ts](ui/src/app-navigation-groups.test.ts)
- [ui/src/components/link-reader-hovercard-prefetch.test.ts](ui/src/components/link-reader-hovercard-prefetch.test.ts)
- [ui/src/components/link-reader-metadata.ts](ui/src/components/link-reader-metadata.ts)
- [ui/src/components/link-reader-mutations.test.ts](ui/src/components/link-reader-mutations.test.ts)
- [ui/src/components/link-reader-mutations.ts](ui/src/components/link-reader-mutations.ts)
- [ui/src/test-helpers/control-ui-projection-fixture-contract.ts](ui/src/test-helpers/control-ui-projection-fixture-contract.ts)
- [ui/src/test-helpers/control-ui-projection-fixture.tsx](ui/src/test-helpers/control-ui-projection-fixture.tsx)
- [ui/src/test-helpers/control-ui-projection-resource-probe.ts](ui/src/test-helpers/control-ui-projection-resource-probe.ts)

</details>



The purpose of this page is to document OpenClaw's command system, covering command definitions, text aliases, native platform commands, argument parsing, and the menu system for choices. The command system provides a unified interface for structured control of agents, sessions, and system configurations, bridging natural language chat interfaces with structured code execution.

---

## Overview

OpenClaw's command system is designed to be multi-platform and extensible. It allows users to bypass the LLM execution pipeline for direct system manipulation while providing rich UI elements like choice menus and autocomplete on supported platforms.

- **Unified Registry**: Centralized definitions for all system and plugin commands, managed via a declarative catalog [src/cli/command-catalog.ts:77-77]().
- **Multi-Runtime Orchestration**: Commands trigger execution across Embedded (Pi Agent), CLI (e.g., `claude-cli`), or ACP (Agent Control Protocol) runtimes [src/agents/command/attempt-execution.ts:2-37]().
- **Failover & Recovery**: Robust handling of provider failures through a structured failover error system that classifies errors into actionable categories like rate limits or context overflows [src/agents/command/attempt-execution.ts:37-37]().
- **Status & Directives**: Support for inline directives (e.g., `/think`, `/verbose`) that modify model behavior mid-conversation [src/agents/agent-command.ts:4-4]().
- **Admission Control**: A session-based admission system ensures that only one command executes per session at a time, preventing state corruption [src/agents/agent-command.ts:28-28]().

Sources: [src/cli/command-catalog.ts:77-77](), [src/agents/command/attempt-execution.ts:2-37](), [src/agents/agent-command.ts:4-28]()

---

## Command Architecture and Detection

The system distinguishes between **Core Commands** (built-in system controls), **Plugin Commands** (extended via the plugin SDK), and **Inline Directives** (flags that modify model behavior).

### Command Detection and Execution Path

The command system identifies commands by checking if a message starts with a `/` or by parsing structured request objects. The execution pipeline manages the lifecycle of an agent turn, including session binding, model selection, and delivery.

Diagram: Command Turn Execution Lifecycle (Natural Language Space to Code Entity Space)
```mermaid
graph TD
    UserMsg["User Message or Slash Command"] --> agentCommandInternal["src/agents/agent-command.ts:77-77"]
    agentCommandInternal --> prepareAgentCommandExecution["src/agents/command/prepare.ts:51-51"]
    prepareAgentCommandExecution --> Session["prepareEmbeddedSessionState"]
    Session --> Runtime{"Backend Type?"}
    Runtime -- "CLI" --> runCliAgent["src/agents/command/attempt-execution.ts:69-69"]
    Runtime -- "Embedded" --> runEmbeddedAgentAttempt["src/agents/agent-command.ts:54-54"]
    Runtime -- "ACP" --> runAcpAgentCommand["src/agents/agent-command.ts:44-44"]
    runCliAgent --> persistSessionEntry["src/agents/command/attempt-execution.shared.ts:46-46"]
    runEmbeddedAgentAttempt --> persistSessionEntry
    persistSessionEntry --> end["finalizeEmbeddedAgentCommand"]

    subgraph "Natural Language Space"
    UserMsg
    end

    subgraph "Code Entity Space"
    agentCommandInternal
    prepareAgentCommandExecution
    runCliAgent
    runEmbeddedAgentAttempt
    runAcpAgentCommand
    persistSessionEntry
    end
```
Sources: [src/agents/agent-command.ts:44-77](), [src/agents/command/attempt-execution.ts:69-69](), [src/agents/command/attempt-execution.shared.ts:46-46]()

---

## Text Aliases & Native Platform Commands

Commands can be dispatched via Gateway RPC (`chat.send`), direct CLI execution, or messaging channels using text aliases and platform-native slash command registrations.

- **Text Commands (`commands.text`)**: Enables parsing `/...` in chat messages [docs/tools/slash-commands.md:70-73](). On surfaces without native commands (WhatsApp, WebChat, Signal, iMessage), text commands function even when set to `false` [docs/tools/slash-commands.md:90-94]().
- **Native Platform Commands (`commands.native`)**: Automatically registers native slash commands on supported channels like Discord and Telegram when configured to `"auto"` [docs/tools/slash-commands.md:96-101]().
- **Host Bash Aliases (`commands.bash`)**: Enables `! <cmd>` to run host shell commands via the `/bash <cmd>` alias, governed by `tools.elevated` allowlists [docs/tools/slash-commands.md:109-112]().

Sources: [docs/tools/slash-commands.md:70-112]()

---

## Argument Parsing and Options

The `AgentCommandOpts` type defines the structured input for the command system [src/agents/command/types.ts:62-63]().

| Option | Description |
| :--- | :--- |
| `message` | The core prompt or command text. |
| `agentId` | Overrides the default agent for the session. |
| `model` / `provider` | Per-run overrides for the LLM backend. |
| `thinking` | Sets the `/think` level for the turn. |
| `deliver` | Boolean flag to trigger outbound message delivery. |
| `sessionEffects` | Can be `"visible"` or `"internal"` to suppress UI updates [src/agents/agent-command.ts:87-87](). |

Sources: [src/agents/command/types.ts:62-63](), [src/agents/agent-command.ts:87-87]()

---

## Menu System and Choices

For interactive configuration and multi-step actions (such as skill management, plugin inspection, and onboarding flows), OpenClaw uses a terminal prompt and choice menu system backed by `@clack/prompts` [packages/terminal-core/src/table.test.ts:4-4]() and interactive CLI formatters [src/cli/skills-cli.format.ts:114-183]().

- **Choice Rendering**: Options and table inventories are rendered dynamically with column alignments, widths, borders (`unicode`, `ascii`, `none`), and ANSI sequence sanitation [packages/terminal-core/src/table.ts:17-23]().
- **Interactive Validation**: Menus enforce capability consent and installation policy warnings before committing state changes [docs/cli/skills.md:131-139]().

Diagram: Interactive Choice Flow (Natural Language Space to Code Entity Space)
```mermaid
graph TD
    UserSelect["User selects option from menu or prompt"] --> promptHandler["@clack/prompts selection handler"]
    promptHandler --> renderTable["packages/terminal-core/src/table.ts:17-23"]
    renderTable --> validateConsent["validateInteractiveConsent"]
    validateConsent --> commitState["commitConfigurationState"]

    subgraph "Natural Language Space"
    UserSelect
    end

    subgraph "Code Entity Space"
    promptHandler
    renderTable
    validateConsent
    commitState
    end
```
Sources: [packages/terminal-core/src/table.ts:17-23](), [packages/terminal-core/src/table.test.ts:4-4](), [src/cli/skills-cli.format.ts:114-183](), [docs/cli/skills.md:131-139]()

---

## Status and Directives

The command system provides visibility into the agent's current state and allows for mid-conversation behavioral adjustments.

### Inline Directives
Directives are tags embedded in messages or passed as options that modify the behavior of the next agent turn:
- **Thinking Level**: `/think` level adjustments (e.g., `off`, `minimal`, `low`, `medium`, `high`) [src/agents/agent-command.ts:132-133]().
- **Verbosity**: `/verbose` levels for detailed output [src/agents/agent-command.ts:134-134]().
- **Internal Effects**: `sessionEffects: "internal"` allows runs without updating visible status, useful for background tasks or automated supervision [src/agents/agent-command.ts:87-87]().
- **Reset Commands**: The `/reset` command triggers session state cleanup and optionally preserves model selections [src/auto-reply/reply/session-reset-command.ts:1-10]().

Sources: [src/agents/agent-command.ts:87-134](), [src/auto-reply/reply/session-reset-command.ts:1-10]()

---

## Implementation Reference

### Key Functions and Classes

| Entity | Description | Location |
| :--- | :--- | :--- |
| `agentCommandInternal` | Orchestrates a single agent turn with retry logic and fallback handling. | [src/agents/agent-command.ts:77-77]() |
| `runAgentAttempt` | Core orchestration for a single execution attempt across runtimes (Embedded, CLI, ACP). | [src/agents/command/attempt-execution.ts:42-43]() |
| `prepareAgentCommandExecution` | Resolves session state, config, and models before a run begins. | [src/agents/command/prepare.ts:51-51]() |
| `runCliAgent` | Executes a turn using a CLI-backed provider (e.g., Claude CLI). | [src/agents/command/attempt-execution.ts:69-69]() |
| `runAcpAgentCommand` | Dispatches a command to a sub-agent via the Agent Control Protocol. | [src/agents/agent-command.ts:44-44]() |
| `renderTable` | Core terminal table rendering function for choice lists and plugin/skill inspection. | [packages/terminal-core/src/table.ts:17-23]() |
| `cliCommandCatalog` | Declarative registry of all CLI command paths and their execution policies. | [src/cli/command-catalog.ts:77-236]() |
| `createMessageTool` | Creates a message tool instance for an agent, handling message actions and secret resolution. | [src/agents/tools/message-tool-execution.ts:136-137]() |
| `runMessageAction` | Dispatches a message action to the appropriate channel plugin for execution. | [src/infra/outbound/message-action-runner.js:27-27]() |
| `dispatchChannelMessageAction` | Channel message action dispatcher, running plugin-owned message actions with sender trust checks. | [src/channels/plugins/message-action-dispatch.ts:18-18]() |
| `isScheduledMessageWriteAction` | Determines if a given action is a scheduled message write action, used for host admission. | [src/channels/plugins/message-action-dispatch.ts:183-186]() |
| `normalizeCronJobCreate` | Normalizes cron job configuration during creation, applying defaults and validating fields. | [src/cron/normalize.ts:48-50]() |
| `normalizeCronJobPatch` | Normalizes cron job configuration during updates. | [src/cron/normalize.ts:50-50]() |
| `claimCronRunReceiptInDatabase` | Claims a cron run receipt in the database, ensuring only one process owns a run. | [src/cron/store/run-receipt-store.ts:50-50]() |
| `assertCronRunReceiptCurrent` | Asserts that a cron run receipt is current and not owned by another process. | [src/cron/store/run-receipt-store.ts:48-50]() |
| `mintMessageActionTurnCapability` | Mints a capability token for a message action turn, used for authorization. | [src/gateway/message-action-turn-capability.js:16-17]() |
| `revokeMessageActionTurnCapability` | Revokes a message action turn capability. | [src/gateway/message-action-turn-capability.js:17-17]() |
| `getScopedChannelsCommandSecretTargets` | Retrieves secret targets for scoped channels, used for command secret resolution. | [src/cli/command-secret-targets.js:13-13]() |
| `resolveCommandSecretRefsViaGateway` | Resolves command secret references via the Gateway. | [src/cli/command-secret-gateway.js:12-12]() |

Sources: [src/agents/agent-command.ts:44-77](), [src/agents/command/attempt-execution.ts:42-69](), [src/agents/command/prepare.ts:51-51](), [packages/terminal-core/src/table.ts:17-23](), [src/cli/command-catalog.ts:77-236](), [src/agents/tools/message-tool-execution.ts:136-137](), [src/infra/outbound/message-action-runner.js:27-27](), [src/channels/plugins/message-action-dispatch.ts:18-18](), [src/channels/plugins/message-action-dispatch.ts:183-186](), [src/cron/normalize.ts:48-50](), [src/cron/store/run-receipt-store.ts:48-50](), [src/gateway/message-action-turn-capability.js:16-17](), [src/cli/command-secret-targets.js:13-13](), [src/cli/command-secret-gateway.js:12-12]()

---

