<!-- source: DeepWiki mcp.deepwiki.com · repo flexprice/flexprice · extra page Wallet Payment Processing · fetched 2026-11-17 -->

# Wallet Payment Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/api/dto/checkout_session.go](internal/api/dto/checkout_session.go)
- [internal/api/dto/invoice_modification.go](internal/api/dto/invoice_modification.go)
- [internal/api/v1/checkout_session.go](internal/api/v1/checkout_session.go)
- [internal/api/v1/invoice_modification.go](internal/api/v1/invoice_modification.go)
- [internal/ee/service/checkout_session.go](internal/ee/service/checkout_session.go)
- [internal/ee/service/checkout_session_actions.go](internal/ee/service/checkout_session_actions.go)
- [internal/ee/service/checkout_session_poll.go](internal/ee/service/checkout_session_poll.go)
- [internal/ee/service/checkout_session_poll_test.go](internal/ee/service/checkout_session_poll_test.go)
- [internal/ee/service/credit_adjustment.go](internal/ee/service/credit_adjustment.go)
- [internal/ee/service/credit_adjustment_test.go](internal/ee/service/credit_adjustment_test.go)
- [internal/ee/service/credit_expiry_invoice_race_test.go](internal/ee/service/credit_expiry_invoice_race_test.go)
- [internal/ee/service/customer_portal_checkout.go](internal/ee/service/customer_portal_checkout.go)
- [internal/ee/service/customer_portal_wallet.go](internal/ee/service/customer_portal_wallet.go)
- [internal/ee/service/customer_portal_wallet_test.go](internal/ee/service/customer_portal_wallet_test.go)
- [internal/ee/service/invoice.go](internal/ee/service/invoice.go)
- [internal/ee/service/invoice_apply_taxes_draft_test.go](internal/ee/service/invoice_apply_taxes_draft_test.go)
- [internal/ee/service/invoice_checkout.go](internal/ee/service/invoice_checkout.go)
- [internal/ee/service/invoice_checkout_test.go](internal/ee/service/invoice_checkout_test.go)
- [internal/ee/service/invoice_line_item_edit.go](internal/ee/service/invoice_line_item_edit.go)
- [internal/ee/service/invoice_modification_test.go](internal/ee/service/invoice_modification_test.go)
- [internal/ee/service/invoice_test.go](internal/ee/service/invoice_test.go)
- [internal/ee/service/wallet.go](internal/ee/service/wallet.go)
- [internal/ee/service/wallet_test.go](internal/ee/service/wallet_test.go)
- [internal/integration/razorpay/checkout_adapter.go](internal/integration/razorpay/checkout_adapter.go)
- [internal/integration/razorpay/mandate.go](internal/integration/razorpay/mandate.go)
- [internal/integration/razorpay/mandate_test.go](internal/integration/razorpay/mandate_test.go)
- [internal/interfaces/checkout_provider.go](internal/interfaces/checkout_provider.go)
- [internal/testutil/inmemory_checkout_session_store.go](internal/testutil/inmemory_checkout_session_store.go)
- [internal/types/checkout.go](internal/types/checkout.go)
- [internal/types/checkout_configuration.go](internal/types/checkout_configuration.go)
- [internal/types/checkout_configuration_test.go](internal/types/checkout_configuration_test.go)
- [internal/types/triggering_actor.go](internal/types/triggering_actor.go)

</details>



## Purpose and Scope

This page documents the technical implementation of wallet-based invoice settlement and payment-gated credit acquisition in FlexPrice. The system manages two primary credit flows: **prepaid credit applications** (applied during invoice finalization to usage-based items) and **postpaid wallet payments** (used to settle the remaining invoice balance via the credits payment method). These operations are orchestrated by `WalletService` [internal/ee/service/wallet.go:24-25]() and integrated into the billing lifecycle via `InvoiceService` [internal/ee/service/invoice.go:36-37]() and `CheckoutSessionService` [internal/ee/service/checkout_session.go:18-20]().

Sources: [internal/ee/service/wallet.go:24-125](), [internal/ee/service/invoice.go:36-125](), [internal/ee/service/checkout_session.go:18-20]()

---

## Wallet Selection and Strategies

FlexPrice categorizes wallets into two types, which determines their participation in the payment lifecycle:

| Wallet Type | Code Entity | Purpose | Billing Integration |
| :--- | :--- | :--- | :--- |
| **PREPAID** | `types.WalletTypePrePaid` | Credits that reduce invoice amounts *before* tax/finalization. | Credit Adjustment [internal/ee/service/credit_adjustment.go:14-18]() |
| **POSTPAID** | `types.WalletTypePostPaid` | A payment method used to settle the final amount due. | Invoice Payment [internal/ee/service/invoice.go:45-45]() |

### Balance Selection Strategy
When an invoice is paid using credits, `InvoiceService` must select a wallet if one isn't explicitly provided. The `ProcessDraftInvoice` method [internal/ee/service/invoice.go:45-45]() handles this. The `PayInvoiceParams` [internal/types/checkout_configuration.go:16-17]() within a `CheckoutConfiguration` [internal/types/checkout_configuration.go:11-17]() can specify a `WalletID` for direct payment.

If a `PaymentMethodID` is provided, the system validates that the wallet is `types.WalletTypePostPaid`. Using a `PRE_PAID` wallet for the final payment method results in a validation error. The selected `wallet_id` and `wallet_type` (e.g., `POST_PAID`) are injected into the payment metadata for auditability.

Sources: [internal/ee/service/invoice.go:45-45](), [internal/types/checkout_configuration.go:11-17](), [internal/types/checkout_configuration.go:53-58]()

---

## Wallet Payment Service Architecture

The `WalletService` interface provides the core primitives for executing payments and maintaining the ledger.

### Core Payment Primitives
- `DebitWallet(ctx, req)`: Processes a debit operation. It consumes credits based on priority (FIFO + Priority level) [internal/ee/service/wallet.go:70-71]().
- `GetWalletBalanceV2(ctx, id)`: Calculates real-time balance with a wallet balance compute timeout to prevent blocking API responses [internal/ee/service/wallet.go:51]() [internal/ee/service/wallet.go:135]().
- `TopUpWalletForProratedCharge`: A specialized method for subscription proration, using a stable `idempotencyKey` (e.g., `lineItemID + effectiveDate`) to prevent duplicate credits during retryable subscription changes [internal/ee/service/wallet.go:101-104]().

Title: Wallet Service Interaction and Code Entities
```mermaid
sequenceDiagram
    participant IS as "InvoiceService"
    participant WS as "WalletService"
    participant PR as "PaymentRepository"
    participant DB as "PostgreSQL"

    IS->>IS: "ProcessDraftInvoice()"
    IS->>WS: "DebitWallet(WalletOperation)"
    WS->>DB: "Create DEBIT Transaction"
    Note right of DB: "Sort by Priority ASC, Expiry ASC"
    DB-->>WS: "Success"
    IS->>PR: "Create(Payment)"
    PR->>DB: "Save Payment Record"
```

Sources: [internal/ee/service/wallet.go:24-105](), [internal/ee/service/invoice.go:45-45]()

---

## Payment-Gated Wallet Top-Up (Pay-First)

FlexPrice supports a "pay-first" flow for purchasing credits. Unlike the default "pay-later" path where credits are pending until manual reconciliation, the pay-first flow gates the credit application behind a successful checkout session.

### Implementation Logic
When a `TopUpWallet` request includes a `Checkout` object and the `TransactionReason` is `PURCHASED_CREDIT_INVOICED`:

1.  **Concurrent Guard**: The system prevents multiple pending top-ups for the same wallet to maintain balance integrity.
2.  **Draft Creation**: A `DRAFT` invoice is created for the credit amount. The wallet transaction is created with `types.TransactionStatusPending`.
3.  **Checkout Action**: A `CheckoutSession` is initialized with action `types.CheckoutActionWalletTopup` [internal/types/checkout.go:64-66]().
4.  **Fulfillment**: Credits are only applied to the credit balance once the `CheckoutSession` reaches `COMPLETED` status via webhook reconciliation and `CompletePurchasedCreditTransactionWithRetry` is invoked [internal/ee/service/wallet.go:106-107]().

### Configuration Scenarios
| Request Configuration | Behavior |
| :--- | :--- |
| **No Checkout (Default)** | Credits applied immediately if `AutoCompletePurchasedCreditTransaction` is true, otherwise pending. |
| **Checkout + Invoiced** | **Pay-First**: Balance unchanged until payment succeeds. Forces `Pending` status regardless of auto-complete settings [internal/ee/service/wallet_test.go:290-295](). |
| **Checkout + Other Reason** | Rejected. Checkout is only supported for `PURCHASED_CREDIT_INVOICED`. |

Title: Pay-First Top-Up Sequence and Code Entities
```mermaid
sequenceDiagram
    participant API as "WalletAPIHandler"
    participant WS as "WalletService"
    participant CS as "CheckoutSessionService"
    participant DB as "PostgreSQLClient"

    API->>WS: "TopUpWallet(req.Checkout)"
    WS->>DB: "Create Pending WalletTransaction"
    WS->>DB: "Create Draft Invoice"
    WS->>CS: "CreateSession(action=wallet_topup)"
    CS-->>API: "Return Checkout URL"
    Note over API: "Wait for Gateway Webhook"
    API->>WS: "CompletePurchasedCreditTransactionWithRetry(txID)"
    WS->>DB: "Update Tx Status to SUCCEEDED"
    WS->>DB: "Update Wallet CreditBalance"
```

Sources: [internal/ee/service/wallet.go:38-112](), [internal/types/checkout.go:64-66](), [internal/ee/service/wallet_test.go:290-295]()

---

## Technical Data Flow

### Transaction Lifecycle
Wallet payments transition through the following states in the ledger:
1.  **INITIATED/PENDING**: Recorded when a payment-gated top-up starts or an invoice is finalized with a pay-later credit purchase [internal/ee/service/checkout_session.go:133-134]().
2.  **SUCCEEDED**: Set when `CompletePurchasedCreditTransactionWithRetry` is called after payment confirmation [internal/ee/service/wallet.go:106-107]().
3.  **FAILED/CANCELLED**: Set if the checkout session expires or the payment fails at the gateway.

### Gateway Status Mapping
For payment-gated top-ups, FlexPrice maps external gateway statuses to internal `PaymentStatus` to drive fulfillment:
-   **Stripe**: `succeeded` -> `PaymentStatusSucceeded`.
-   **Razorpay**: `captured` (payment) or `paid` (link) -> `PaymentStatusSucceeded` [internal/integration/razorpay/mandate.go:28-30]().
-   **Moyasar**: `paid` -> `PaymentStatusSucceeded`.

Sources: [internal/ee/service/checkout_session.go:133-134](), [internal/ee/service/wallet.go:106-107](), [internal/integration/razorpay/mandate.go:28-30]()

---

## Summary of Operations

| Operation | Implementation | Key Constraint |
| :--- | :--- | :--- |
| **Direct Debit** | `DebitWallet` | Requires `POST_PAID` for invoice settlement. |
| **Proration Credit** | `TopUpWalletForProratedCharge` | Uses stable idempotency key to prevent double credits [internal/ee/service/wallet.go:101-104](). |
| **Pay-First Top-Up** | `TopUpWallet` with checkout | Gates credits until `CheckoutSession` completion [internal/types/checkout.go:64-66](). |
| **Manual Adjustment** | `ManualBalanceDebit` | Bypasses billing logic for administrative balance corrections [internal/ee/service/wallet.go:73-74](). |

Sources: [internal/ee/service/wallet.go:60-112](), [internal/types/checkout.go:64-66]()

---

