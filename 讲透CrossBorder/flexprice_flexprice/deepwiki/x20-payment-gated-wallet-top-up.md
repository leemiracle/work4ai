<!-- source: DeepWiki mcp.deepwiki.com · repo flexprice/flexprice · extra page Payment-Gated Wallet Top-Up · fetched 2026-11-17 -->

# Payment-Gated Wallet Top-Up

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ent/checkoutsession.go](ent/checkoutsession.go)
- [ent/checkoutsession/checkoutsession.go](ent/checkoutsession/checkoutsession.go)
- [ent/checkoutsession/where.go](ent/checkoutsession/where.go)
- [ent/checkoutsession_create.go](ent/checkoutsession_create.go)
- [ent/checkoutsession_update.go](ent/checkoutsession_update.go)
- [ent/schema/checkoutsession.go](ent/schema/checkoutsession.go)
- [internal/api/dto/checkout_session.go](internal/api/dto/checkout_session.go)
- [internal/api/v1/checkout_session.go](internal/api/v1/checkout_session.go)
- [internal/domain/checkout/model.go](internal/domain/checkout/model.go)
- [internal/domain/checkout/repository.go](internal/domain/checkout/repository.go)
- [internal/ee/service/checkout_session.go](internal/ee/service/checkout_session.go)
- [internal/ee/service/checkout_session_actions.go](internal/ee/service/checkout_session_actions.go)
- [internal/ee/service/checkout_session_poll.go](internal/ee/service/checkout_session_poll.go)
- [internal/ee/service/checkout_session_poll_test.go](internal/ee/service/checkout_session_poll_test.go)
- [internal/ee/service/customer_portal_checkout.go](internal/ee/service/customer_portal_checkout.go)
- [internal/ee/service/customer_portal_wallet.go](internal/ee/service/customer_portal_wallet.go)
- [internal/ee/service/customer_portal_wallet_test.go](internal/ee/service/customer_portal_wallet_test.go)
- [internal/ee/service/wallet.go](internal/ee/service/wallet.go)
- [internal/ee/service/wallet_test.go](internal/ee/service/wallet_test.go)
- [internal/integration/razorpay/checkout_adapter.go](internal/integration/razorpay/checkout_adapter.go)
- [internal/integration/razorpay/mandate.go](internal/integration/razorpay/mandate.go)
- [internal/integration/razorpay/mandate_test.go](internal/integration/razorpay/mandate_test.go)
- [internal/interfaces/checkout_provider.go](internal/interfaces/checkout_provider.go)
- [internal/repository/ent/checkout_session.go](internal/repository/ent/checkout_session.go)
- [internal/testutil/inmemory_checkout_session_store.go](internal/testutil/inmemory_checkout_session_store.go)
- [internal/types/checkout.go](internal/types/checkout.go)
- [internal/types/checkout_configuration.go](internal/types/checkout_configuration.go)
- [internal/types/checkout_configuration_test.go](internal/types/checkout_configuration_test.go)
- [internal/types/triggering_actor.go](internal/types/triggering_actor.go)
- [migrations/versioned/postgres/20260911100000_checkout_session_invoice_idx.sql](migrations/versioned/postgres/20260911100000_checkout_session_invoice_idx.sql)

</details>



This page documents the pay-first wallet top-up flow in FlexPrice. This mechanism enables "pay-first" credit purchases where credit application is gated behind external payment confirmation via a `CheckoutSession` rather than immediate posting or pay-later invoicing.

## Purpose and Scope

The payment-gated wallet top-up architecture bridges real-time credit purchases with asynchronous payment gateway callbacks. It covers the `checkout` parameter extension on `POST /wallets/{id}/top-up`, the `PURCHASED_CREDIT_INVOICED` transaction reason, the `wallet_topup` checkout action (`CheckoutActionWalletTopup`), and the `ReconcilePaymentStatus` synchronization bridge that finalizes pending wallet transactions upon payment settlement.

Sources: [internal/ee/service/wallet.go:38-40](), [internal/types/checkout.go:59-67]()

---

## Flow Modes and Core Concepts

FlexPrice supports three distinct top-up strategies for customer wallets:
1. **Pay-Later (Default):** Generates an invoice and transaction immediately; credits are posted to the wallet or tracked against unpaid invoices [internal/ee/service/wallet.go:38-40]().
2. **Payment-Gated (Pay-First):** Creates a pending transaction and draft invoice, wrapping them in a `CheckoutSession` (`CheckoutActionWalletTopup`). Credits are held and only committed after successful gateway settlement [internal/ee/service/wallet.go:106-112](), [internal/types/checkout.go:59-67]().
3. **Auto-Complete:** Bypasses external checkout for trusted contexts, instantly crediting the balance.

Sources: [internal/ee/service/wallet.go:38-40](), [internal/types/checkout.go:59-67]()

---

## Code Entity Architecture

The following diagram bridges natural language concepts to the underlying code entities handling payment-gated wallet top-ups.

```mermaid
graph TD
    subgraph "Code Entity Space"
        API["POST /wallets/{id}/top-up"] --> WS["WalletService.TopUpWallet"]
        WS --> CSS["CheckoutSessionService.Create"]
        CSS --> ESA["checkoutSessionService.executeCheckoutAction"]
        ESA --> IF["CheckoutAdapter (Razorpay/Chargebee)"]
        IF --> PG["PaymentGateway"]
        PG --> WH["Webhook / Reconcile"]
        WH --> UPS["InvoiceService.UpdatePaymentStatus"]
        UPS --> CPCT["WalletService.CompletePurchasedCreditTransactionWithRetry"]
    end
```
Sources: [internal/ee/service/wallet.go:38-40](), [internal/ee/service/checkout_session.go:28-84](), [internal/ee/service/checkout_session_actions.go:17-58](), [internal/integration/razorpay/checkout_adapter.go]()

---

## Initialization and Configuration Data Structures

When a top-up request includes a `checkout` block, `WalletService.TopUpWallet` delegates the orchestration to create a `CheckoutSession`. The configuration stores target parameters in `WalletTopupParams`.

*   **File:** `internal/types/checkout_configuration.go`
*   **Struct:** `WalletTopupParams` [internal/types/checkout_configuration.go:38-44]()
    *   `WalletID`: Target wallet identifier for the top-up operation.

```go
type WalletTopupParams struct {
    WalletID string `json:"wallet_id,omitempty"`
}
```

Sources: [internal/types/checkout_configuration.go:38-44](), [internal/api/dto/checkout_session.go:45-67]()

---

## Execution and Gateway Fulfillment

The checkout session service processes the request via `executeCheckoutAction` and `callCheckoutProvider` to interact with payment gateway integrations (such as Razorpay or Chargebee).

```mermaid
sequenceDiagram
    participant Client
    participant WalletSvc as "WalletService"
    participant CheckoutSvc as "checkoutSessionService"
    participant Adapter as "CheckoutAdapter"
    participant Gateway as "PaymentGateway"

    Client->>WalletSvc: TopUpWallet(walletID, req with Checkout)
    Note over WalletSvc: Creates pending transaction & draft invoice
    WalletSvc->>CheckoutSvc: Create(Action: wallet_topup)
    CheckoutSvc->>CheckoutSvc: executeCheckoutAction()
    CheckoutSvc->>Adapter: resolveCheckoutProvider()
    Adapter->>Gateway: CreatePaymentLink / CreateAuthorizationLink
    Gateway-->>Adapter: ProviderSessionID & Redirect URL
    Adapter-->>CheckoutSvc: CheckoutProviderResponse
    CheckoutSvc->>CheckoutSvc: recordGatewayHandles() & EntityIntegrationMapping
    CheckoutSvc-->>Client: CheckoutSessionResponse (NextAction URL)
```
Sources: [internal/ee/service/checkout_session.go:28-84](), [internal/ee/service/checkout_session_actions.go:17-101](), [internal/integration/razorpay/mandate.go:102-172]()

---

## Reconciliation and Transaction Completion

Once a payment succeeds via webhook or read-triggered reconciliation (`GetAndReconcile`), the invoice status update triggers the completion logic in `WalletService`.

```mermaid
graph TD
    subgraph "Reconciliation and Bridging"
        G["Payment Gateway Webhook"] --> RS["checkoutSessionService.refreshSessionFromGateway"]
        RS --> IS["InvoiceService.UpdatePaymentStatus"]
        IS --> CPCT["WalletService.CompletePurchasedCreditTransactionWithRetry"]
        CPCT --> DB["WalletRepository.UpdateTransaction"]
        DB -- "Status: PENDING -> COMPLETED" --> CRED["Credits Posted to Wallet Balance"]
    end
```
Sources: [internal/ee/service/checkout_session.go:107-130](), [internal/ee/service/wallet.go:106-112]()

---

## Checkout Session Lifecycle States

Wallet top-up checkout sessions move through distinct states defined in `internal/types/checkout.go`:

1.  `initiated`: The session record, pending transaction, and draft invoice are initialized [internal/types/checkout.go:15]().
2.  `pending`: The provider has successfully generated the payment URL or link [internal/types/checkout.go:16]().
3.  `completed`: Payment is confirmed by the gateway; pending credits are committed to the wallet balance [internal/types/checkout.go:17]().
4.  `failed`: Payment settlement failed or the session was cancelled [internal/types/checkout.go:18]().
5.  `expired`: The session exceeded its `ExpiresAt` window (configured based on provider requirements, e.g., 15–30 minutes) [internal/types/checkout.go:19](), [internal/types/checkout.go:138-152]().

Sources: [internal/types/checkout.go:12-20](), [internal/types/checkout.go:138-152]()

---

## API Usage and Request Example

To initiate a payment-gated wallet top-up, submit a POST request to `/wallets/{id}/top-up` with the `checkout` configuration payload:

```json
{
  "credits_to_add": "100.00",
  "transaction_reason": "PURCHASED_CREDIT_INVOICED",
  "checkout": {
    "payment_provider": "razorpay",
    "payment_provider_config": {
      "collection_method": "charge_automatically"
    },
    "success_url": "https://example.com/success",
    "cancel_url": "https://example.com/cancel"
  }
}
```

The API response returns a `CheckoutSessionResponse` containing the `next_action` URL. The wallet balance will remain uncredited until the session reaches the `completed` state [internal/types/checkout.go:17]().

Sources: [internal/api/dto/checkout_session.go:45-67](), [internal/ee/service/wallet.go:38-40]()

---

