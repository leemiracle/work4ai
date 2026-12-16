<!-- source: DeepWiki mcp.deepwiki.com · repo onecli/onecli · page 12 Channels (Slack Integration) · fetched 2026-11-16 -->

# Channels (Slack Integration)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/sandbox-supervisor/src/harness/jcode.tools.test.ts](apps/sandbox-supervisor/src/harness/jcode.tools.test.ts)
- [apps/sandbox-supervisor/src/harness/jcode.ts](apps/sandbox-supervisor/src/harness/jcode.ts)
- [apps/web/src/app/(dashboard)/org/[orgId]/(admin)/channels/_components/slack-integration-card.test.tsx](apps/web/src/app/(dashboard)/org/[orgId]/(admin)/channels/_components/slack-integration-card.test.tsx)
- [apps/web/src/app/(dashboard)/org/[orgId]/(admin)/channels/_components/slack-integration-card.tsx](apps/web/src/app/(dashboard)/org/[orgId]/(admin)/channels/_components/slack-integration-card.tsx)
- [apps/web/src/app/(dashboard)/w/[workspaceId]/agents/[agentId]/channels/_components/channels-section.test.tsx](apps/web/src/app/(dashboard)/w/[workspaceId]/agents/[agentId]/channels/_components/channels-section.test.tsx)
- [docs/channels-slack.md](docs/channels-slack.md)
- [packages/api/src/services/channels/channel-ingestion-service.ts](packages/api/src/services/channels/channel-ingestion-service.ts)
- [packages/api/src/services/channels/channel-integration-service.ts](packages/api/src/services/channels/channel-integration-service.ts)
- [packages/api/src/services/channels/channels.pg.test.ts](packages/api/src/services/channels/channels.pg.test.ts)
- [packages/api/src/services/channels/providers/slack/dispatch.ts](packages/api/src/services/channels/providers/slack/dispatch.ts)
- [packages/api/src/services/channels/providers/slack/provider.ts](packages/api/src/services/channels/providers/slack/provider.ts)
- [packages/api/src/services/channels/providers/slack/reach-card.ts](packages/api/src/services/channels/providers/slack/reach-card.ts)
- [packages/api/src/services/channels/reach-facet-contract.test.ts](packages/api/src/services/channels/reach-facet-contract.test.ts)
- [packages/api/src/services/channels/turn-receipt-service.ts](packages/api/src/services/channels/turn-receipt-service.ts)
- [packages/api/src/services/channels/types.ts](packages/api/src/services/channels/types.ts)

</details>



The **Channels** subsystem provides a provider-neutral messaging channel abstraction that allows OneCLI agents to connect and interact with users on external chat platforms, with Slack as the initial implemented provider. The goal is to let agents be reached from chat platforms in a consistent and secure way, while allowing seamless appliance of policies, presence tracking, and integrations.

This page offers a high-level overview of the Channels architecture, its core concepts, and how it integrates Slack messaging surfaces. For detailed implementation information and operational guidance, see the linked child pages.

---

## Overview and Scope

OneCLI’s Channels form a critical messaging surface that exposes agent conversations through chat platforms such as Slack. Key points:

- Channels are provider-agnostic abstractions over message & invite ingress/egress, presence, and interaction.
- Slack is the first supported platform; more (e.g. Teams, WhatsApp) can be added by extending the provider registry.
- The Channels control plane manages integrations, ingestion doors, idempotency, security fences, and turn receipts.
- The Channel Adapter process handles real-time Slack Socket Mode transport with no database state, mirrors messages between Slack and the Control Plane, posts approval cards, and manages targets.
- Per-agent Slack app presences support attaching multiple bots for agent-specific identity and manage reach grants for spaces and external users.
- The Channels UI in the dashboard surfaces presence cards, reach cards, and org integration cards for configuration and monitoring.

This parent page introduces key concepts and links down to the detailed child pages:

- **Channels Control Plane (#12.1)** — Integrations, credential rotation, ingress doors, idempotency, security fences, and turn receipts.
- **Channel Adapter Daemon (#12.2)** — The stateless adapter daemon implementing Slack Socket Mode transport, mirroring logic, agent-target mapping, and approval card posting.
- **Agent Presence & Reach Grants (#12.3)** — Management of per-agent Slack presences, reach grants for spaces & users, and the dashboard UI components.

---

## Core Concepts

### Provider-Neutral Channel Registry

Channels define a union of supported messaging providers. The API and generic services rely on unions and contracts in the codebase that ensure a type-safe and provider-generic shape for channel-related entities such as:

- **ChannelProviderId:** String unions of known providers (currently "slack") [packages/api/src/services/channels/types.ts:5-50]()
- **ChannelTransport:** How inbound events reach the system, e.g. via webhooks ("events") or long-lived websocket clients ("socket").
- **Presence and App Modes:** Differentiate agent-flavor Slack apps from legacy plain bots, with immutable app flavors.
- **Turn Receipts:** Tracking and attaching "seen" marks and session-based indicators on agent turns.

These abstractions ensure new providers can be added while sharing shared infrastructure and client-side API shapes.

---

### Messaging Path: Natural Language ↔ OneCLI Code Entities

The core flow involves converting user messages on Slack into OneCLI turns and routing agent answers back with thread and session context preserved.

```mermaid
graph TD
  subgraph "Slack Chat Platform"
    slackUser["Slack User"]
    slackBot["Slack Bot User"]
  end
  subgraph "apps/channel-adapter"
    slackClient["slack/client.ts"]
    slackReceiver["slack/receiver.ts"]
    mirror["mirror.ts"]
    cpClient["control-plane.ts"]
  end
  subgraph "Control Plane / Sandbox"
    apiRoutes["/v1/agents/:id/work"]
    sandboxSupervisor["Sandbox Supervisor"]
  end
  
  slackUser -->|Events / Socket Events| slackReceiver
  slackReceiver -->|AdapterWorkItem| cpClient
  cpClient -->|HTTP POST| apiRoutes
  apiRoutes --> sandboxSupervisor
  sandboxSupervisor -->|Turn Result| apiRoutes
  apiRoutes -->|Poll| cpClient
  cpClient --> mirror
  mirror -->|postMessage / postBlocks| slackClient
  slackClient --> slackBot
  slackBot --> slackUser
```

This flow is implemented by the Channel Adapter's database-less process listening on Slack events (via Socket Mode or Events API) and posting messages back through Slack APIs, while relaying events and approvals via the Control Plane's API and using model abstractions for turns, conversations, and attachments.

Sources:  
- `apps/channel-adapter/src/mirror.ts` [1-50]()  
- `apps/channel-adapter/src/slack/mirror-posts.ts` [8-142]()  
- `apps/channel-adapter/src/slack/client.ts` [1-20]()  

---

### Channels Control Plane (#12.1)

The Channels control plane implements the business logic and persistent state for channel integrations:

- Manages Slack Org Integrations and credentials with rotate-on-use logic to avoid stale tokens.
- Idempotency in ingestion doors by storing event IDs and preventing duplicate processing for events retried by Slack.
- Security fences to enforce org membership and agent-level access to messages.
- Processing of inbound messages (DMs, group messages, invites) and mapping external users to OneCLI users via linked identities.
- Per-turn receipts to signal "seen" status through emoji reactions or thread work-status.

This area is where authorized ingress of external chat events gets validated, turned into OneCLI turns, and connected to agent conversations.

For details, see [Channels Control Plane](#12.1).

Sources:  
- `packages/api/src/services/channels/channel-ingestion-service.ts` [1-183]()  
- `packages/api/src/services/channels/types.ts` [1-176]()  
- `packages/api/src/services/channels/channels.pg.test.ts` [1-176]()  

---

### Channel Adapter Daemon (#12.2)

The Channel Adapter is a process running independently from the API server:

- Implements Slack Socket Mode transport for real-time event streaming without exposing public endpoints.
- Maintains no database state; all persistent state lives in the Control Plane.
- Polls the Control Plane for work items such as mirrored posts or approval card actions.
- Manages "Mirror Posts" that relay messages between Slack and the OneCLI conversation plane, guaranteeing at-most-once delivery using CAS cursors.
- Renders Slack Block Kit-based approval cards to grant human-in-the-loop decisions on privileged actions.
- Supports posting connection cards and other interactive components.

This daemon acts as a real-time bridge between Slack's event stream and the OneCLI API.

For details, see [Channel Adapter Daemon](#12.2).

Sources:  
- `apps/channel-adapter/src/mirror.ts` [15-118]()  
- `apps/channel-adapter/src/slack/mirror-posts.ts` [1-165]()  

---

### Agent Presence & Reach Grants (#12.3)

Channels track per-agent presences on Slack, enabling flexible, fine-grained reach policies and multi-app management:

- Each Slack bot user attached to an agent creates an **AgentChannel presence**, holding transport mode, credentials, and app mode.
- **Reach Grants:** Sponsors or owners control which external users or spaces can reach an agent, through owner-DM approval cards.
- The `reach-card.ts` defines Slack Block Kit cards for granting or denying agent access to external users or group threads.
- Presence statuses track readiness and health (`pending_setup`, `active`, `disabled`, `needs_attention`).
- The dashboard surfaces presence lists, attachment flows, and integration health through UI components.

This model improves security and configurability of agent accessibility to Slack users.

For details, see [Agent Presence & Reach Grants](#12.3).

Sources:  
- `packages/api/src/services/channels/providers/slack/reach-card.ts` [1-185]()  
- `apps/web/src/app/(dashboard)/w/[workspaceId]/agents/[agentId]/channels/_components/channels-section.test.tsx` [1-199]()  

---

## Slack Integration Highlights

- **Credential Management and Rotation:** Slack refresh tokens are stored and rotated with safeguards against dead or stale tokens. Paste errors are actively detected and advised upon [packages/api/src/services/channels/providers/slack/provider.ts:150-179]().
- **Inbound Event Dispatch:** The Slack provider decodes and interprets inbound events uniformly for both webhooks and socket modes, applying fences and ensuring bots don't reply to themselves [packages/api/src/services/channels/providers/slack/dispatch.ts:30-122]().
- **Approval and Reach Cards:** Rendered as Slack Block Kit messages with contextual buttons enabling interactive approvals; guarded to neutralize user input for security [packages/api/src/services/channels/providers/slack/reach-card.ts:30-185]().

---

## Summary Diagram: Channel Flow and Key Code Entities

```mermaid
graph LR
  subgraph Slack Platform
    SlackUser["User"]
    SlackBot["Bot User"]
  end

  subgraph Channel Adapter (db-less)
    SlackReceiver["slack/receiver.ts"]
    CPClient["control-plane.ts"]
    Mirror["mirror.ts"]
    SlackClient["slack/client.ts"]
    ApprovalCards["Approval Cards (slack/mirror-posts.ts)"]
  end

  subgraph Control Plane API (packages/api)
    ChannelIntegrationService["channel-integration-service.ts"]
    ChannelIngestionService["channel-ingestion-service.ts"]
    TurnReceiptService["turn-receipt-service.ts"]
    SlackProvider["providers/slack/provider.ts"]
    SlackDispatch["providers/slack/dispatch.ts"]
    ReachCard["providers/slack/reach-card.ts"]
  end

  SlackUser -->|Events| SlackReceiver
  SlackReceiver --> CPClient
  CPClient -->|POST /v1/agents/:id/work| ChannelIngestionService
  ChannelIngestionService --> TurnReceiptService
  ChannelIngestionService --> SlackProvider
  SlackProvider --> SlackDispatch
  SlackDispatch --> ChannelIngestionService
  CPClient --> Mirror
  Mirror --> SlackClient
  SlackClient --> SlackBot
  ApprovalCards --> SlackClient
  ReachCard --> ChannelIntegrationService
  ReachCard --> TurnReceiptService
```

---

## Conclusion

The Channels subsystem enables real-time, secure, and provider-neutral messaging so that AI agents are accessible over Slack and other platforms in the future. The split between the Control Plane managing persistence and security, and the lightweight stateless Channel Adapter handling real-time event transport and interactive messaging, ensures scalability and flexibility. The detailed mechanics of credential rotation, fences, reach grants, and UI cards are covered fully in the child pages.

---

## See Also

- [Channels Control Plane](#12.1) — Detailed integration lifecycle, credentials, ingress doors, idempotency, and turn receipts.
- [Channel Adapter Daemon](#12.2) — Socket Mode transport, mirroring system, approval cards, and real-time message delivery.
- [Agent Presence & Reach Grants](#12.3) — Slack app presence management, reach grants, and dashboard UI components.

---

Sources:  
- `packages/api/src/services/channels/channels.pg.test.ts` [1-176]()  
- `packages/api/src/services/channels/types.ts` [1-176]()  
- `packages/api/src/services/channels/channel-ingestion-service.ts` [1-183]()  
- `packages/api/src/services/channels/providers/slack/provider.ts` [1-179]()  
- `packages/api/src/services/channels/providers/slack/dispatch.ts` [1-174]()  
- `packages/api/src/services/channels/turn-receipt-service.ts` [1-150]()  
- `packages/api/src/services/channels/providers/slack/reach-card.ts` [1-185]()  
- `apps/channel-adapter/src/mirror.ts` [1-118]()  
- `apps/channel-adapter/src/slack/mirror-posts.ts` [8-142]()  
- `apps/channel-adapter/src/slack/mirror-posts.ts` [128-142]()  
- `apps/web/src/app/(dashboard)/w/[workspaceId]/agents/[agentId]/channels/_components/channels-section.test.tsx` [1-199]()

---

