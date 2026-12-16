<!-- source: DeepWiki mcp.deepwiki.com · repo youpi-pg/YouPI-PG · page 7 Merchant Integration · fetched 2026-11-17 -->

# Merchant Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/checkout-portal/src/sdk/youpi-checkout.js](apps/checkout-portal/src/sdk/youpi-checkout.js)
- [apps/checkout-portal/src/sdk/youpi.js](apps/checkout-portal/src/sdk/youpi.js)
- [packages/merchant-sdk/src/__tests__/youpi-universal-integration.test.js](packages/merchant-sdk/src/__tests__/youpi-universal-integration.test.js)
- [packages/merchant-sdk/src/youpi-checkout.js](packages/merchant-sdk/src/youpi-checkout.js)
- [packages/merchant-sdk/src/youpi.js](packages/merchant-sdk/src/youpi.js)

</details>



## Purpose and Scope

The Merchant Integration module provides external stores and applications with the tools required to accept zero-fee UPI payments via YOUPI PG V2. This parent page outlines the high-level architecture of the merchant touchpoints—spanning client-side browser SDKs, server-to-server webhook verification, and flexible selling modes (online vs. offline counter and Cash on Delivery). 

For detailed technical specifications, payload schemas, and implementation recipes, refer to the child pages:
- [youpi.js Universal SDK](#7.1)
- [Webhook Contract and Verification](#7.2)
- [Selling Modes, COD and Counter Payments](#7.3)

---

## High-Level Integration Architecture

Merchants interact with YOUPI PG through three primary layers: the front-end drop-in script (`youpi.js`), backend REST API calls for session creation (`/api/v1/payments`), and asynchronous server notifications (`webhooks`). 

```mermaid
graph TD
    subgraph "Merchant Browser"
        A[MerchantSite] -->|Loads Script| B[YoupiCheckout]
        B -->|Injects Modal| C[IframeModal]
    end

    subgraph "YOUPI PG Backend"
        D[PaymentApiApp] -->|POST /api/v1/payments| E[Database]
    end

    subgraph "Merchant Backend"
        F[WebhookReceiver] -->|HMAC-SHA256 Signature| G[ServerVerifiedOrder]
    end

    C -->|postMessage| B
    D -->|Webhook Dispatch| F

    classDef default fill:none,stroke:#000,stroke-width:1px;
```

*Sources: `packages/merchant-sdk/src/youpi.js:1-188`, `packages/merchant-sdk/src/__tests__/youpi-universal-integration.test.js:1-44`*

---

## 7.1 youpi.js Universal SDK

The Universal SDK (`packages/merchant-sdk/src/youpi.js` and `apps/checkout-portal/src/sdk/youpi.js`) is a zero-dependency browser library distributed to merchants [packages/merchant-sdk/src/youpi.js:2-6](). It supports both declarative button bindings via `[data-youpi-pay]` attributes and programmatic invocation via `Youpi.pay(options)` [packages/merchant-sdk/src/youpi.js:5](). 

When invoked, the SDK injects a responsive iframe modal over the merchant's DOM with background blur and handles event communication via the browser `postMessage` protocol [packages/merchant-sdk/src/youpi.js:6-7](). It normalizes browser payment events (`youpi.payment_success`, `youpi.payment_failed`) while enforcing strict origin validation to prevent cross-frame tampering [packages/merchant-sdk/src/__tests__/youpi-universal-integration.test.js:77-123]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        H[YoupiCheckout] -->|Static Method| I[Youpi.pay]
        I -->|DOM Injection| J[iframeModal]
        J -->|Event Listener| K[_handleMessage]
        K -->|Security Check| L[_isSafeRedirect]
    end

    classDef default fill:none,stroke:#000,stroke-width:1px;
```

For details, see [youpi.js Universal SDK](#7.1).

*Sources: `packages/merchant-sdk/src/youpi.js:1-188`, `packages/merchant-sdk/src/__tests__/youpi-universal-integration.test.js:1-125`*

---

## 7.2 Webhook Contract and Verification

While client-side callbacks manage user interface states, authoritative payment confirmation relies entirely on server-to-server webhooks. The gateway dispatches cryptographically signed payloads to the merchant's registered endpoint URL.

Webhooks include special headers such as `X-Gateway-Signature` containing an HMAC-SHA256 hash computed using the merchant's secret key. Merchants must capture the raw request body before JSON parsing to validate the signature securely, ensuring protection against replay attacks and forged state transitions.

For details, see [Webhook Contract and Verification](#7.2).

*Sources: `packages/merchant-sdk/src/youpi.js:9-12`*

---

## 7.3 Selling Modes, COD and Counter Payments

YOUPI PG V2 supports diverse retail environments beyond standard online cart checkouts. Merchants can configure offline store counter modes where physical cash (`CASH_COUNTER`) or card reader (`CARD_COUNTER`) transactions are manually confirmed by cashiers via the admin panel. 

Additionally, Cash on Delivery (COD) workflows allow orders to be placed without immediate digital payment, tracking fulfillment status through the unified database repositories and state machines. White-label branding options allow merchants to customize theme colors, logos, and portal attributes directly through store settings.

For details, see [Selling Modes, COD and Counter Payments](#7.3).

*Sources: `packages/merchant-sdk/src/youpi.js:47-54`*

---

