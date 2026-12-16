<!-- source: DeepWiki mcp.deepwiki.com · repo openclaw/openclaw · page 4 Messaging Channels · fetched 2026-11-17 -->

# Messaging Channels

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
- [config/test-lines-allocations/publish-owned-workspace-path.txt](config/test-lines-allocations/publish-owned-workspace-path.txt)
- [docs/concepts/user-model.md](docs/concepts/user-model.md)
- [docs/plugins/manage-plugins.md](docs/plugins/manage-plugins.md)
- [extensions/discord/src/monitor/message-handler.context-history.test.ts](extensions/discord/src/monitor/message-handler.context-history.test.ts)
- [extensions/discord/src/monitor/message-handler.preflight.test-helpers.ts](extensions/discord/src/monitor/message-handler.preflight.test-helpers.ts)
- [extensions/discord/src/monitor/message-handler.process.test-harness.ts](extensions/discord/src/monitor/message-handler.process.test-harness.ts)
- [extensions/discord/src/monitor/message-handler.process.test-helpers.ts](extensions/discord/src/monitor/message-handler.process.test-helpers.ts)
- [extensions/discord/src/monitor/message-handler.routing-preflight.test.ts](extensions/discord/src/monitor/message-handler.routing-preflight.test.ts)
- [extensions/qa-lab/src/live-transports/matrix/substrate/client.ts](extensions/qa-lab/src/live-transports/matrix/substrate/client.ts)
- [extensions/qa-lab/src/live-transports/matrix/substrate/harness.runtime-internals.ts](extensions/qa-lab/src/live-transports/matrix/substrate/harness.runtime-internals.ts)
- [extensions/qa-lab/src/live-transports/matrix/substrate/recording-proxy.ts](extensions/qa-lab/src/live-transports/matrix/substrate/recording-proxy.ts)
- [extensions/qa-lab/src/providers/mock-openai/mock-openai-owner-completion.ts](extensions/qa-lab/src/providers/mock-openai/mock-openai-owner-completion.ts)
- [extensions/synology-chat/src/webhook-handler.ts](extensions/synology-chat/src/webhook-handler.ts)
- [qa/scenarios/runtime/exec-completion-owner-authority.yaml](qa/scenarios/runtime/exec-completion-owner-authority.yaml)
- [scripts/build-control-ui-projection-fixture.mts](scripts/build-control-ui-projection-fixture.mts)
- [scripts/generate-static-validators.mts](scripts/generate-static-validators.mts)
- [scripts/lib/node-diagnostic-report.mts](scripts/lib/node-diagnostic-report.mts)
- [scripts/perf/github-base-refresh-measure.ts](scripts/perf/github-base-refresh-measure.ts)
- [src/agents/bash-tools.exec-background-followup.test.ts](src/agents/bash-tools.exec-background-followup.test.ts)
- [src/agents/bash-tools.exec-notify.ts](src/agents/bash-tools.exec-notify.ts)
- [src/agents/command/shared-types.ts](src/agents/command/shared-types.ts)
- [src/agents/embedded-agent-runner/run/params.ts](src/agents/embedded-agent-runner/run/params.ts)
- [src/agents/embedded-agent-subscribe.e2e-harness.ts](src/agents/embedded-agent-subscribe.e2e-harness.ts)
- [src/agents/openclaw-tools.gateway.ts](src/agents/openclaw-tools.gateway.ts)
- [src/agents/provider-transport-fetch.test-harness.ts](src/agents/provider-transport-fetch.test-harness.ts)
- [src/agents/subagents/registry/subagent-control-session.ts](src/agents/subagents/registry/subagent-control-session.ts)
- [src/agents/tools/github-publish-tool.handoff.test.ts](src/agents/tools/github-publish-tool.handoff.test.ts)
- [src/agents/tools/plugins-reload-handoff.test.ts](src/agents/tools/plugins-reload-handoff.test.ts)
- [src/agents/tools/plugins-tool.ts](src/agents/tools/plugins-tool.ts)
- [src/agents/tools/session-tool-handoff.ts](src/agents/tools/session-tool-handoff.ts)
- [src/auto-reply/reply/agent-runner-subagent.ts](src/auto-reply/reply/agent-runner-subagent.ts)
- [src/auto-reply/reply/session-event-config-readmission.test.ts](src/auto-reply/reply/session-event-config-readmission.test.ts)
- [src/auto-reply/reply/session-event-context.test.ts](src/auto-reply/reply/session-event-context.test.ts)
- [src/auto-reply/reply/session-event-context.ts](src/auto-reply/reply/session-event-context.ts)
- [src/auto-reply/reply/session-event-contract.ts](src/auto-reply/reply/session-event-contract.ts)
- [src/auto-reply/reply/session-event-handoff.test.ts](src/auto-reply/reply/session-event-handoff.test.ts)
- [src/auto-reply/reply/session-event-handoff.ts](src/auto-reply/reply/session-event-handoff.ts)
- [src/auto-reply/reply/session-event-permissions.test.ts](src/auto-reply/reply/session-event-permissions.test.ts)
- [src/auto-reply/reply/session-event-target.ts](src/auto-reply/reply/session-event-target.ts)
- [src/auto-reply/reply/session-event.test-support.ts](src/auto-reply/reply/session-event.test-support.ts)
- [src/cli/cli-process-child.test-helpers.test.ts](src/cli/cli-process-child.test-helpers.test.ts)
- [src/cli/cli-process-child.test-helpers.ts](src/cli/cli-process-child.test-helpers.ts)
- [src/gateway/agent-turn/agent-run-execution-phase.owner.test.ts](src/gateway/agent-turn/agent-run-execution-phase.owner.test.ts)
- [src/gateway/agent-turn/agent-run-execution-phase.ts](src/gateway/agent-turn/agent-run-execution-phase.ts)
- [src/gateway/github-publication-session-access.test.ts](src/gateway/github-publication-session-access.test.ts)
- [src/gateway/server-methods/presence-location-validator.generated.d.ts](src/gateway/server-methods/presence-location-validator.generated.d.ts)
- [src/gateway/server-methods/sessions-github.ts](src/gateway/server-methods/sessions-github.ts)
- [src/gateway/server-methods/sessions-messaging.ts](src/gateway/server-methods/sessions-messaging.ts)
- [src/gateway/server-methods/sessions.send-followup-status.test.ts](src/gateway/server-methods/sessions.send-followup-status.test.ts)
- [src/gateway/server-methods/sessions.send-yield-resume.test.ts](src/gateway/server-methods/sessions.send-yield-resume.test.ts)
- [src/gateway/server-methods/subagent-followup.test-helpers.ts](src/gateway/server-methods/subagent-followup.test-helpers.ts)
- [src/gateway/session-lifecycle-state.test-support.ts](src/gateway/session-lifecycle-state.test-support.ts)
- [src/gateway/session-subagent-reactivation.ts](src/gateway/session-subagent-reactivation.ts)
- [src/gateway/worker-environments/local-workspace-inventory.test.ts](src/gateway/worker-environments/local-workspace-inventory.test.ts)
- [src/gateway/worker-environments/local-workspace-inventory.ts](src/gateway/worker-environments/local-workspace-inventory.ts)
- [test/plugins/session-share-filters.integration.test.ts](test/plugins/session-share-filters.integration.test.ts)
- [test/plugins/session-share.test-support.ts](test/plugins/session-share.test-support.ts)
- [test/scripts/check-deadcode-exports.test.ts](test/scripts/check-deadcode-exports.test.ts)
- [ui/src/components/link-reader-hovercard-prefetch.test.ts](ui/src/components/link-reader-hovercard-prefetch.test.ts)
- [ui/src/components/link-reader-metadata.ts](ui/src/components/link-reader-metadata.ts)
- [ui/src/components/link-reader-mutations.test.ts](ui/src/components/link-reader-mutations.test.ts)
- [ui/src/components/link-reader-mutations.ts](ui/src/components/link-reader-mutations.ts)
- [ui/src/e2e/chat-flow.automation-prompts.e2e.test.ts](ui/src/e2e/chat-flow.automation-prompts.e2e.test.ts)
- [ui/src/pages/chat/system-notice-kinds.ts](ui/src/pages/chat/system-notice-kinds.ts)
- [ui/src/test-helpers/control-ui-projection-fixture-contract.ts](ui/src/test-helpers/control-ui-projection-fixture-contract.ts)
- [ui/src/test-helpers/control-ui-projection-fixture.tsx](ui/src/test-helpers/control-ui-projection-fixture.tsx)
- [ui/src/test-helpers/control-ui-projection-resource-probe.ts](ui/src/test-helpers/control-ui-projection-resource-probe.ts)

</details>



OpenClaw's messaging channel integrations bridge external communication platforms—such as Telegram, Discord, Slack, Signal, WhatsApp, and Feishu—to the central Gateway and Agent Runtime. These integrations normalize diverse platform events into a unified format, enforce access control, and manage the complexities of real-time streaming, durable delivery, and message deduplication.

For information about the Agent Runtime that processes these messages, see [Agent Runtime](#3). For the Gateway protocol that coordinates state, see [Gateway](#2). For platform-specific native client applications, see [Native Clients & Nodes](#6).

---

## Channel Architecture

The channel system is built on a **provider monitor and worker pattern**. The architecture ensures that ingress (incoming messages) is handled durably, utilizing queues such as `ChannelIngressQueue` [src/channels/message/ingress-queue.ts:24-24]() to store events before processing.

A central `createChannelIngressDrain` [src/channels/message/ingress-drain.ts:108-114]() manages the lifecycle of claimed events, providing lane-based serialization, retry logic via `resolveIngressRetryDelayMs` [src/channels/message/ingress-retry-policy.ts:32-32](), and dead-letter disposition. Channel plugins implement the `ChannelPlugin` interface to handle account configuration, message grammar, and outbound communication.

### Provider Monitor & Normalization Diagram

This diagram bridges platform services in Natural Language Space to ingress monitoring and queue management code entities in Code Entity Space.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Telegram["TelegramBotAPI"]
        Discord["DiscordGateway"]
        Slack["SlackEventsAPI"]
        Feishu["FeishuLarkAPI"]
    end

    subgraph "CodeEntitySpace"
        TG_SPOOL["openTelegramIngressQueue<br/>(extensions/telegram/src/telegram-ingress-spool.ts)"]
        DI_MON["createDiscordIngressMonitor<br/>(extensions/discord/src/monitor/ingress.ts)"]
        SL_MON["createSlackMessageHandler<br/>(extensions/slack/src/monitor/message-handler.ts)"]
        FS_MON["feishuPlugin<br/>(extensions/feishu/src/channel.ts)"]
    end

    subgraph "CoreOrchestration"
        DRAIN["createChannelIngressDrain<br/>(src/channels/message/ingress-drain.ts)"]
        QUEUE["ChannelIngressQueue<br/>(src/channels/message/ingress-queue.ts)"]
    end

    Telegram --> TG_SPOOL
    Discord --> DI_MON
    Slack --> SL_MON
    Feishu --> FS_MON
    TG_SPOOL --> QUEUE
    DI_MON --> QUEUE
    SL_MON --> QUEUE
    FS_MON --> QUEUE
    QUEUE --> DRAIN
```
Sources: [src/channels/message/ingress-drain.ts:108-114](), [extensions/telegram/src/telegram-ingress-spool.ts:28-28](), [extensions/discord/src/monitor/ingress.ts:20-20](), [extensions/slack/src/monitor/message-handler.ts:86-94](), [extensions/feishu/src/channel.ts:5-5]()

For details on session reply route switching, provider monitors, and group message policies, see [Channel Architecture](#4.1).

---

## Platform Integrations

OpenClaw provides first-class support for several major messaging platforms, each encapsulated in its own extension using the `plugin-sdk`.

- **Telegram:** Supports both long-polling via `TelegramPollingSession` [extensions/telegram/src/polling-session.ts:122-122]() and webhooks via `startTelegramWebhook` [extensions/telegram/src/webhook.ts:263-263](). It handles complex media and poll types [src/infra/outbound/message-action-runner.ts:34-34]().
- **Discord:** Implements a durable message handler using `createDiscordMessageRunQueue` [extensions/discord/src/monitor/message-handler.queue.test.ts:33-33]() and action dispatchers supporting local vs. gateway execution modes [extensions/discord/src/channel-actions.ts:20-34]().
- **Slack:** Uses a debouncer [extensions/slack/src/monitor/message-handler.ts:136-136]() to group rapid-fire messages and supports Socket Mode for firewalled environments.
- **Feishu/Lark:** Integrates via `feishuPlugin` [extensions/feishu/src/channel.ts:5-5](), supporting bot DMs, group chats, streaming card replies, and document tools.
- **Outbound Execution:** The `runMessageAction` [src/infra/outbound/message-action-runner.ts:213-213]() function acts as a stable facade for routing outbound actions (send, react, broadcast) to the correct plugin.

Refer to [Platform Integrations](#4.2) for configuration details and platform-specific capabilities.

Sources: [extensions/telegram/src/polling-session.ts:122-122](), [extensions/telegram/src/webhook.ts:263-263](), [src/infra/outbound/message-action-runner.ts:213-213](), [extensions/slack/src/monitor/message-handler.ts:136-145](), [extensions/feishu/src/channel.ts:5-5](), [extensions/discord/src/channel-actions.ts:20-34]()

---

## Policy & Access Control

Access control ensures that agents only respond to authorized users and in permitted contexts. Outbound actions are filtered and authorized through gateway checks and action dispatchers.

- **DM & Group Policies:** Managed at the gateway level to restrict interaction based on user identity or mention status. For example, Feishu's `dmPolicy` and `groupPolicy` control who can DM the bot and how it responds in groups.
- **Action Dispatch & Read Authorities:** The message action dispatcher `dispatchChannelMessageAction` [src/channels/plugins/message-action-dispatch.ts:18-18]() enforces explicit read and write policies for actions like `isFencedProviderReadAction` [src/channels/plugins/message-action-dispatch.ts:171-173]() and `isScheduledMessageWriteAction` [src/channels/plugins/message-action-dispatch.ts:184-187]().
- **Secret Scoping:** Channel-specific secrets are scoped to prevent unauthorized access by agents via `getScopedChannelsCommandSecretTargets` [src/agents/tools/message-tool.test.ts:78-149]() and `resolveCommandSecretRefsViaGateway` [src/agents/tools/message-tool.test.ts:74-77]().

For detailed documentation on mention requirements and allowlist logic, see [Policy & Access Control](#4.3).

Sources: [src/channels/plugins/message-action-dispatch.ts:18-18](), [src/channels/plugins/message-action-dispatch.ts:171-187](), [src/agents/tools/message-tool.test.ts:74-149]()

---

## Message Flow & Delivery

The delivery pipeline manages the transition from agent output to platform-specific messages, handling deduplication and durable retries.

### Message Delivery & Dispatch Diagram

This diagram bridges Gateway requests to concrete plugin actions and reply dispatchers in Code Entity Space.

```mermaid
sequenceDiagram
    participant GW as "GatewaySend<br/>(src/gateway/server-methods/send.ts)"
    participant Runner as "runMessageAction<br/>(src/infra/outbound/message-action-runner.ts)"
    participant Dispatch as "dispatchChannelMessageAction<br/>(src/channels/plugins/message-action-dispatch.ts)"
    participant Plugin as "ChannelPlugin<br/>(extensions/feishu/src/channel.ts)"
    participant Outbound as "feishuOutbound<br/>(extensions/feishu/src/outbound.ts)"
    participant Dispatcher as "createFeishuReplyDispatcher<br/>(extensions/feishu/src/reply-dispatcher.ts)"

    GW->>Runner: "runMessageAction(params)"
    Runner->>Runner: "prepareMessageRoute()"
    Runner->>Dispatch: "dispatchChannelMessageAction()"
    Dispatch->>Plugin: "handleAction()"
    Plugin->>Outbound: "sendText/sendMedia"
    Outbound->>Dispatcher: "createFeishuReplyDispatcher"
    Dispatcher-->>Outbound: "FeishuReplyDeliveryResult"
    Outbound-->>Plugin: "OutboundDeliveryResult"
    Plugin-->>Dispatch: "MessageActionResult"
    Dispatch-->>Runner: "Result"
    Runner-->>GW: "MessageSendResult"
```
Sources: [src/gateway/server-methods/send.ts:203-203](), [src/infra/outbound/message-action-runner.ts:213-213](), [src/channels/plugins/message-action-dispatch.ts:32-32](), [extensions/feishu/src/channel.ts:5-5](), [extensions/feishu/src/outbound.ts:27-27](), [extensions/feishu/src/reply-dispatcher.ts:155-178]()

### Key Delivery Mechanics

- **Deduplication:** The Gateway uses `resolveIdempotentGatewayRequest` [src/gateway/server-methods/send.ts:85-88]() and `DEDUPE_MAX` [src/gateway/server-methods/send.ts:80-80]() to prevent duplicate deliveries during network instability.
- **Durable Ingress:** Inbound messages are watermarked using offset persistence to ensure no updates are missed during restarts [extensions/telegram/src/polling-session.ts:99-99]().
- **Reply Dispatch:** The `createFeishuReplyDispatcher` [extensions/feishu/src/reply-dispatcher.ts:155-178]() handles streaming updates, media attachments, and chunk limits via `resolveTextChunkLimit` [src/auto-reply/chunk.ts:56-78]().
- **Retry Policy:** Ingress failures are classified as retryable or non-retryable via `resolveIngressFailureDisposition` [src/channels/message/ingress-retry-policy.ts:60-60]().

For details on the message processing pipeline and update watermarking, see [Message Flow & Delivery](#4.4).

Sources: [src/gateway/server-methods/send.ts:80-88](), [src/channels/message/ingress-retry-policy.ts:60-60](), [extensions/telegram/src/polling-session.ts:99-99](), [extensions/feishu/src/reply-dispatcher.ts:155-178](), [src/auto-reply/chunk.ts:56-78]()

---

