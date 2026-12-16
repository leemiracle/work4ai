<!-- source: DeepWiki mcp.deepwiki.com · repo nearai/ironclaw · page 13 Channel Implementation Details · fetched 2026-11-16 -->

# Channel Implementation Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/contracts/ironclaw_extension_contracts/src/channel_adapter.rs](crates/contracts/ironclaw_extension_contracts/src/channel_adapter.rs)
- [crates/contracts/ironclaw_extension_contracts/src/external.rs](crates/contracts/ironclaw_extension_contracts/src/external.rs)
- [crates/extensions/ironclaw_extension_host/src/ingress/router.rs](crates/extensions/ironclaw_extension_host/src/ingress/router.rs)
- [crates/extensions/ironclaw_extension_host/tests/ingress_router_contract.rs](crates/extensions/ironclaw_extension_host/tests/ingress_router_contract.rs)
- [crates/extensions/packages/telegram/src/channel.rs](crates/extensions/packages/telegram/src/channel.rs)
- [crates/extensions/packages/telegram/src/payload.rs](crates/extensions/packages/telegram/src/payload.rs)
- [crates/extensions/packages/telegram/src/tests/channel_fetch.rs](crates/extensions/packages/telegram/src/tests/channel_fetch.rs)
- [crates/extensions/packages/telegram/src/tests/payload_normalized.rs](crates/extensions/packages/telegram/src/tests/payload_normalized.rs)

</details>



## Purpose and Scope

This page documents the high-level architecture and implementation patterns for specific channel integrations in IronClaw. Channels act as protocol translators that convert external messaging traffic—such as Telegram webhooks, Slack events, HTTP APIs, or browser-based WebChat traffic—into normalized inbound messages for the core agent loop. 

Because this is a parent page, it provides a high-level overview of each channel family. Detailed explorations of specific implementations are delegated to child pages:
- For Telegram extensions, webhook/polling modes, payload normalization, and authorization, see [Telegram Channel Deep Dive](#13.1).
- For Slack manifests, OAuth relays, Discord/WhatsApp registries, and end-to-end tests, see [Slack and Other Channels](#13.2).
- For Web Gateway internals, `webui_v2` routing, SSE broadcasting, and rate limiting, see [Web Gateway Server Details](#13.3).

Sources: `crates/contracts/ironclaw_extension_contracts/src/channel_adapter.rs:1-18](), `crates/extensions/ironclaw_extension_host/src/ingress/router.rs:1-9`()

---

## 1. Generic Channel Contracts and Ingress Routing

The channel subsystem separates protocol translation from core host security, verification, and admission policies. Extension packages implement protocol-specific traits (`ChannelIngress`, `ChannelDelivery`, and reply sinks), while the host-side `ExtensionIngressRouter` manages transport termination, rate limiting, and durable deduplication.

### Channel Surface Architecture

```mermaid
classDiagram
    title "Channel Surface and Ingress Architecture"
    class ChannelSurfaces {
        +Option~Arc~ChannelIngress~~ ingress
        +Option~Arc~ChannelDelivery~~ delivery
        +Option~ReplySink~ reply
    }
    class ChannelIngress {
        <<trait>>
        +receive(VerifiedInbound request, RestrictedEgress egress) Result~InboundOutcome, ChannelError~
    }
    class ChannelDelivery {
        <<trait>>
        +deliver(OutboundEnvelope envelope, RestrictedEgress egress) Result~DeliveryReport, ChannelError~
        +supports_private_delivery() bool
    }
    class ExtensionIngressRouter {
        +route_inbound(IngressRequest request) Result~Response, IngressPortError~
    }
    class InboundSink {
        <<trait>>
        +admit(InboundAdmission admission) Result~InboundAdmissionAck, InboundSinkError~
    }

    ChannelSurfaces --> ChannelIngress : "contains"
    ChannelSurfaces --> ChannelDelivery : "contains"
    ExtensionIngressRouter --> ChannelIngress : "calls verified"
    ExtensionIngressRouter --> InboundSink : "commits admission"
```

Sources: `crates/contracts/ironclaw_extension_contracts/src/channel_adapter.rs:57-113](), `crates/extensions/ironclaw_extension_host/src/ingress/router.rs:59-119`()

---

## 2. Telegram Channel Integration

The Telegram package (`telegram`) provides a robust extension implementation adhering to the generic channel contracts. It normalizes Bot API webhook updates, processes media attachments via restricted egress, and enforces group trigger policies (`GroupTriggerPolicy`).

### Telegram Processing Flow

```mermaid
graph TD
    title "Telegram Ingress and Payload Normalization"
    subgraph "NaturalLanguageSpace"
        TWebhook["Telegram Webhook Update"] --> NUpdate["normalize_telegram_update()"]
    end
    subgraph "CodeEntitySpace"
        NUpdate --> TAdapter["TelegramChannelAdapter::receive()"]
        TAdapter --> Egress["ScriptedEgress / RestrictedEgress"]
        Egress --> CompleteMsg["complete_message()"]
        CompleteMsg --> Outcome["InboundOutcome::Messages"]
    end
```

For comprehensive details on Telegram webhook versus polling modes, authorization, linked logins, and delivery hot activation, see [Telegram Channel Deep Dive](#13.1).

Sources: `crates/extensions/packages/telegram/src/channel.rs:113-147](), `crates/extensions/packages/telegram/src/payload.rs:84-121`()

---

## 3. Slack, Discord, WhatsApp, and Feishu Channels

Additional messaging platforms are supported via extension packages and registry descriptors. These crates handle vendor-specific payloads, OAuth relay handshakes, and event distribution.

### Multi-Channel Registration Model

```mermaid
graph LR
    title "Messaging Platform Extension Registry"
    subgraph "CodeEntitySpace"
        Registry["DeploymentChannelRegistry"] --> SlackPkg["Slack Extension Package"]
        Registry --> DiscordPkg["Discord Registry Entry"]
        Registry --> WhatsAppPkg["WhatsApp Registry Entry"]
        Registry --> FeishuPkg["Feishu Registry Entry"]
    end
```

For details on Slack payload translation, OAuth relay mechanics, and channel host end-to-end tests, see [Slack and Other Channels](#13.2).

Sources: `crates/extensions/ironclaw_extension_host/src/deployment_channels.rs:1-50` (implied by registry architecture), `crates/extensions/packages/telegram/src/channel.rs:1-21`()

---

## 4. Web Gateway Server and HTTP Channels

The Web Gateway server (`ironclaw_webui`) manages the browser-based user interface, offering real-time Server-Sent Events (SSE) broadcasting, rate limiting, static asset serving, and inspector endpoints.

### Web Gateway Event Architecture

```mermaid
graph TD
    title "Web Gateway Event and SSE Routing"
    subgraph "CodeEntitySpace"
        BrowserClient["Browser Client SPA"] --> WebRouter["webui_v2 Router / Handlers"]
        WebRouter --> SSEStream["SSE EventStreamManager"]
        WebRouter --> TurnCoord["TurnCoordinator / ProcessJournalStore"]
        SSEStream --> Broadcast["Live UI Updates"]
    end
```

For details on the `webui_v2` router, rate limiting layers, static asset distribution, and inspector endpoints, see [Web Gateway Server Details](#13.3).

Sources: `crates/extensions/ironclaw_extension_host/src/ingress/router.rs:143-173](), `crates/extensions/ironclaw_extension_host/tests/ingress_router_contract.rs:1-40`()

---

