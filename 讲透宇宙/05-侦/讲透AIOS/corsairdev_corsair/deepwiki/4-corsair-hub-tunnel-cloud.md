<!-- source: DeepWiki mcp.deepwiki.com · repo corsairdev/corsair · page 4 Corsair Hub, Tunnel & Cloud · fetched 2026-11-16 -->

# Corsair Hub, Tunnel & Cloud

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/corsair/core/auth/auth-missing-message.ts](packages/corsair/core/auth/auth-missing-message.ts)
- [packages/corsair/hub.ts](packages/corsair/hub.ts)
- [packages/corsair/hub/config.ts](packages/corsair/hub/config.ts)
- [packages/corsair/hub/connect.ts](packages/corsair/hub/connect.ts)
- [packages/corsair/hub/contracts/environment.ts](packages/corsair/hub/contracts/environment.ts)
- [packages/corsair/hub/contracts/tunnel.ts](packages/corsair/hub/contracts/tunnel.ts)
- [packages/corsair/hub/delivery.ts](packages/corsair/hub/delivery.ts)
- [packages/corsair/hub/index.ts](packages/corsair/hub/index.ts)
- [packages/corsair/hub/permission.ts](packages/corsair/hub/permission.ts)
- [packages/corsair/hub/resolve-delivery-url.ts](packages/corsair/hub/resolve-delivery-url.ts)
- [packages/corsair/hub/signing/envelope.ts](packages/corsair/hub/signing/envelope.ts)
- [packages/corsair/hub/signing/index.ts](packages/corsair/hub/signing/index.ts)
- [packages/corsair/hub/types.ts](packages/corsair/hub/types.ts)
- [packages/corsair/tests/auth-missing-message.test.ts](packages/corsair/tests/auth-missing-message.test.ts)
- [packages/corsair/tests/execute.test.ts](packages/corsair/tests/execute.test.ts)
- [packages/corsair/tests/hub-environment.test.ts](packages/corsair/tests/hub-environment.test.ts)
- [packages/corsair/tests/post-hub-connect-session.test.ts](packages/corsair/tests/post-hub-connect-session.test.ts)
- [packages/corsair/tests/tunnel.test.ts](packages/corsair/tests/tunnel.test.ts)
- [packages/corsair/tunnel.ts](packages/corsair/tunnel.ts)
- [packages/corsair/tunnel/browser-delivery.ts](packages/corsair/tunnel/browser-delivery.ts)
- [packages/corsair/tunnel/index.ts](packages/corsair/tunnel/index.ts)
- [packages/corsair/workflows/execute.ts](packages/corsair/workflows/execute.ts)

</details>



## Purpose & Scope

This page provides a high-level overview of the hosted Corsair Hub plane, local tunneling subsystem, and cloud integration layers. Corsair Hub acts as the centralized control plane (`auth.corsair.dev`) handling multi-tenant projects, connection orchestration, webhooks, and billing/pricing contracts. 

The integration runtime interacts with Hub via distinct environment slugs (`ck_dev_`, `ck_prod_`, and `ck_cloud_`) [packages/corsair/hub/config.ts:95-110](), choosing between browser-based redirect transports and HMAC-signed server delivery envelopes [packages/corsair/hub/index.ts:5-13](). 

As a parent page, this document outlines the high-level architecture and links to detailed child pages for deeper inspection:
- **Hub Delivery & Signed Tunnel Envelopes** — For details, see [Hub Delivery & Signed Tunnel Envelopes](#4.1) [packages/corsair/hub/index.ts:98-106]()
- **Managed OAuth, Managed Pricing & Hub Contracts** — For details, see [Managed OAuth, Managed Pricing & Hub Contracts](#4.2) [packages/corsair/hub/index.ts:112-133]()
- **Local Tunnels & frpc Binaries** — For details, see [Local Tunnels & frpc Binaries](#4.3) [packages/corsair/hub.ts:126-134]()

```mermaid
graph TD
    subgraph "Natural Language Space: Hub Plane"
        A["Hosted Hub Control Plane"] --> B["Development Browser Delivery"]
        A --> C["Production Server Delivery"]
        A --> D["Local frpc Tunnel"]
    end
    subgraph "Code Entity Space: packages/corsair/hub"
        B --> E["handleHubDeliveryGet packages/corsair/hub/delivery.ts:79-82"]
        C --> F["handleHubDeliveryPost packages/corsair/hub/delivery.ts:101-101"]
        F --> G["verifySignedTunnelDelivery packages/corsair/hub/signing/envelope.ts:177-182"]
        D --> H["resolveFrpcBinary packages/corsair/hub/tunnel/frpc-binary.ts:133-134"]
    end
```
Sources: [packages/corsair/hub/index.ts:5-13](), [packages/corsair/hub/delivery.ts:79-102](), [packages/corsair/hub/signing/envelope.ts:177-182](), [packages/corsair/hub.ts:131-134]()

---

## 4.1 Hub Delivery & Signed Tunnel Envelopes

The Hub delivery layer arbitrates communication between the hosted Corsair Hub and self-hosted or embedded application runtimes. Depending on the project API key prefix (`ck_dev_`, `ck_prod_`, or `ck_cloud_`), the SDK infers the environment [packages/corsair/hub/config.ts:95-110]() and selects the appropriate transport:

- **Browser Delivery (`ck_dev_`)**: Uses short-lived query parameters (`?d=<token>`) verified via cryptographic signing to safely transport OAuth credentials and sync states back to localhost instances during development [packages/corsair/hub/index.ts:8-10](), [packages/corsair/hub/delivery.ts:84-119]().
- **Server Delivery (`ck_prod_`)**: Uses HTTP POST requests carrying HMAC-SHA256 signatures (`x-corsair-signature`), unix timestamps (`x-corsair-timestamp`), and unique nonces (`x-corsair-nonce`) to prevent replay attacks within a strict window (`SIGNED_TUNNEL_REPLAY_WINDOW_MS`) [packages/corsair/hub/signing/envelope.ts:22-33](), [packages/corsair/hub/signing/envelope.ts:198-204]().

Incoming requests are processed via `handleHubDeliveryRequest()` or framework-level adapters which route payloads through appropriate tunnel handlers [packages/corsair/hub/index.ts:98-106](), [packages/corsair/tunnel/index.ts:155-201]().

For deep technical specifications on signature verification, environment slugs, JTI replay prevention, and delivery URL resolution, see [Hub Delivery & Signed Tunnel Envelopes](#4.1).

Sources: [packages/corsair/hub/index.ts:5-13](), [packages/corsair/hub/config.ts:95-110](), [packages/corsair/hub/signing/envelope.ts:22-33](), [packages/corsair/hub/signing/envelope.ts:198-204](), [packages/corsair/tunnel/index.ts:155-201]()

---

## 4.2 Managed OAuth, Managed Pricing & Hub Contracts

Corsair Hub provides managed credential exchange, per-call accounting, and pricing synchronization. Through contracts defined in `connect-api` and `managed-pricing-api`, the SDK negotiates feature sets, reports connection status, and caches pricing API keys securely [packages/corsair/hub/index.ts:72-92](), [packages/corsair/hub/index.ts:124-133]().

The managed pricing subsystem (`managed-pricing-auth.ts`) handles API key resolution and usage tracking across tenant calls, integrating seamlessly with Hub billing tiers [packages/corsair/hub/index.ts:124-133](). Connection status reporting (`reportConnectionStatus`) ensures that Hub maintains an accurate, up-to-date registry of active integrations and missing authentication fields [packages/corsair/hub/index.ts:138-148]().

```mermaid
graph TD
    subgraph "Natural Language Space: Managed Auth & Pricing"
        I["Tenant API Request"] --> J["Managed Pricing Resolver"]
        J --> K["Hub Managed Pricing API"]
        K --> L["Per-call Accounting & Limits"]
    end
    subgraph "Code Entity Space: packages/corsair/hub"
        J --> M["getManagedPricingApiKey packages/corsair/hub/managed-pricing-auth.ts:126-127"]
        M --> N["createManagedPricingCredentialCache packages/corsair/hub/managed-pricing-auth.ts:124-124"]
        K --> O["parseManagedPricingCredentialsResponse packages/corsair/hub/contracts/managed-pricing-api.ts:92-92"]
        L --> P["reportConnectionStatus packages/corsair/hub/report-connection-status.ts:142-142"]
    end
```
Sources: [packages/corsair/hub/managed-pricing-auth.ts:124-133](), [packages/corsair/hub/contracts/managed-pricing-api.ts:92-92](), [packages/corsair/hub/report-connection-status.ts:138-148]()

For detailed specifications on managed OAuth flows, SDK version negotiation, setup introspection, and refund accounting, see [Managed OAuth, Managed Pricing & Hub Contracts](#4.2).

Sources: [packages/corsair/hub/index.ts:72-92](), [packages/corsair/hub/index.ts:124-133](), [packages/corsair/hub/managed-pricing-auth.ts:124-133](), [packages/corsair/hub/report-connection-status.ts:138-148]()

---

## 4.3 Local Tunnels & frpc Binaries

For local webhook development and testing with `ck_dev_` keys, Corsair automatically provisions and manages an embedded Fast Reverse Proxy client (`frpc`). The local tunneling engine resolves platform-specific `frpc-*` binaries, handles tunnel locks, and opens secure communication channels back to the developer's localhost [packages/corsair/hub.ts:130-134]().

Developers can interact with this subsystem via CLI commands (`corsair http` or `corsair tunnel`), enabling rapid iteration on third-party webhook integrations without manual ngrok or port-forwarding configuration.

For complete details on binary resolution, postinstall hooks, tunnel lifecycle management, and CLI commands, see [Local Tunnels & frpc Binaries](#4.3).

Sources: [packages/corsair/hub.ts:126-134]()

---

