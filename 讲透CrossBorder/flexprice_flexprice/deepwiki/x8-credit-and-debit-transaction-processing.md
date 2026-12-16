<!-- source: DeepWiki mcp.deepwiki.com · repo flexprice/flexprice · extra page Credit and Debit Transaction Processing · fetched 2026-11-17 -->

# Credit and Debit Transaction Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ent/schema/wallettransaction.go](ent/schema/wallettransaction.go)
- [ent/wallettransaction.go](ent/wallettransaction.go)
- [ent/wallettransaction/wallettransaction.go](ent/wallettransaction/wallettransaction.go)
- [ent/wallettransaction/where.go](ent/wallettransaction/where.go)
- [ent/wallettransaction_create.go](ent/wallettransaction_create.go)
- [ent/wallettransaction_update.go](ent/wallettransaction_update.go)
- [internal/api/dto/checkout_session.go](internal/api/dto/checkout_session.go)
- [internal/api/v1/checkout_session.go](internal/api/v1/checkout_session.go)
- [internal/domain/wallet/transaction.go](internal/domain/wallet/transaction.go)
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
- [internal/testutil/inmemory_checkout_session_store.go](internal/testutil/inmemory_checkout_session_store.go)
- [internal/types/checkout.go](internal/types/checkout.go)
- [internal/types/checkout_configuration.go](internal/types/checkout_configuration.go)
- [internal/types/checkout_configuration_test.go](internal/types/checkout_configuration_test.go)
- [internal/types/triggering_actor.go](internal/types/triggering_actor.go)

</details>



## Purpose and Scope

This document details the technical implementation of credit and debit transaction processing within the FlexPrice wallet system (`WalletService`). It covers wallet transaction types, the core `processWalletOperation` execution pipeline, priority-based credit consumption (FIFO with priority), transaction idempotency mechanisms, and the bonus credit top-up feature governed by slab-based configurations (`bonus_credits_topup_config`).

For general wallet management, see **3.1 Wallet Operations and Management**. For automated credit issuance, see **3.2 Credit Grant System**.

Sources: `[internal/ee/service/wallet.go:1-130]()`, `[internal/domain/wallet/transaction.go:1-47]()`

---

## Transaction Types and Structure

### Transaction Types
FlexPrice defines two primary transaction types in the `types.TransactionType` enum:

| Type | Direction | Code Entity | Purpose |
| :--- | :--- | :--- | :--- |
| `CREDIT` | Positive | `types.TransactionTypeCredit` | Increases wallet balance. Used for top-ups, grants, and refunds. |
| `DEBIT` | Negative | `types.TransactionTypeDebit` | Decreases wallet balance. Used for payments and expirations. |

Sources: `[internal/domain/wallet/transaction.go:18-19]()`, `[internal/types/wallet.go:152-153]()`

### Transaction Reasons
The `TransactionReason` categorizes why a transaction occurred, influencing processing logic and reporting structures.

| Reason | Type | Code Entity |
| :--- | :--- | :--- |
| **Free Credit Grant** | CREDIT | `types.TransactionReasonFreeCredit` |
| **Invoice Payment** | DEBIT | `types.TransactionReasonInvoicePayment` |
| **Purchased Credit** | CREDIT | `types.TransactionReasonPurchasedCreditInvoiced` |
| **Credit Expired** | DEBIT | `types.TransactionReasonCreditExpired` |
| **Bonus Credit** | CREDIT | `types.TransactionReasonPurchasedCreditBonus` |
| **Credit Adjustment** | DEBIT | `types.TransactionReasonCreditAdjustment` |

Sources: `[internal/domain/wallet/transaction.go:30]()`, `[internal/types/wallet.go:57-72]()`

---

## Technical Architecture

The following diagram maps the flow from high-level service calls in `WalletService` down to domain logic and repository persistence.

### Transaction Processing Flow
```mermaid
graph TD
    subgraph "Service Layer [internal/ee/service/wallet.go]"
        A["DebitWallet / CreditWallet"] --> B["processWalletOperation"]
        B --> C["GetTransactionByIdempotencyKey"]
        C --> D["WithTx DB Transaction"]
    end

    subgraph "Logic Layer [internal/domain/wallet]"
        D --> E{"Operation Type"}
        E -->|"CREDIT"| F["ApplyConversionRate"]
        F --> G["ComputeCreditsAvailable"]
        G --> H["CreateTransaction"]
        
        E -->|"DEBIT"| I["FindEligibleCredits"]
        I --> J["ConsumeCredits"]
        J --> K["CreateTransaction"]
        
        H --> L["UpdateWalletBalance"]
        K --> L
    end

    subgraph "Repository Layer [internal/repository/ent/wallet.go]"
        L --> M["Update wallets table"]
        H --> N["Insert wallet_transactions table"]
        K --> N
        I --> O["Select wallet_transactions with Priority"]
    end
```
Sources: `[internal/ee/service/wallet.go:66-78]()`, `[internal/domain/wallet/transaction.go:60-83]()`, `[internal/repository/ent/wallet.go:351-385]()`

---

## The Wallet Operation Lifecycle

The `WalletOperation` structure governs all balance adjustments handled by `WalletService`.

### 1. Validation and Idempotency
Before executing changes, the service:
1. Calls `Validate()` on the `WalletOperation` structure to ensure amounts are non-negative, transaction types are valid, and expiry timestamps are correctly formed. `[internal/domain/wallet/operation.go:57-150]()`
2. Checks for an existing `IdempotencyKey`. The `wallet_transactions` table enforces a unique index on `(tenant_id, environment_id, idempotency_key)` to prevent duplicate execution. `[internal/domain/wallet/transaction.go:44]()`, `[ent/schema/wallettransaction.go:173-178]()`

### 2. Credit Logic
For `CREDIT` operations:
*   **Conversion Rates**: The system applies conversion rates to determine the currency-based `Amount` from `CreditAmount` via `ApplyConversionRate`. `[internal/domain/wallet/transaction.go:60-63]()`
*   **Availability**: `ComputeCreditsAvailable` calculates usable credits. If the wallet balance was negative prior to the credit, only the portion bringing the balance above zero is marked available. `[internal/domain/wallet/transaction.go:66-83]()`
*   **Bonus Credits**: When triggered via bonus settings (`bonus_credits_topup_config`), the system creates an associated secondary transaction with reason `PURCHASED_CREDIT_BONUS`, linking it via `parent_transaction_id` to the primary purchase transaction. `[internal/domain/wallet/transaction.go:34-36]()`, `[internal/types/settings.go:34]()`
*   **Purchased Credit Top-Up**: For `PURCHASED_CREDIT_INVOICED` transactions, the `TopUpWallet` method in `WalletService` can initiate a checkout session if `CheckoutParams` are provided. This creates a pending transaction that is later completed or failed based on payment status. `[internal/ee/service/wallet.go:39]()`, `[internal/ee/service/wallet.go:106-111]()`, `[internal/api/dto/checkout_session.go:86-91]()`

### 3. Debit Logic
For `DEBIT` operations:
*   **Consumption**: Credits are consumed based on priority and expiration rules. A debit record is written with `credits_available` set to zero. `[internal/domain/wallet/transaction.go:73-75]()`
*   **Manual Debits**: Operators trigger manual balance adjustments via `ManualBalanceDebit`, which wraps the internal debit workflow. `[internal/ee/service/wallet.go:73-74]()`
*   **Time Reference**: If an `InvoiceID` is linked to the operation, the system uses the invoice period end as the reference time for eligibility checks rather than `time.Now()`. `[internal/domain/wallet/operation.go:29-33]()`

Sources: `[internal/ee/service/wallet.go:39-111]()`, `[internal/domain/wallet/transaction.go:34-83]()`, `[internal/domain/wallet/operation.go:29-150]()`, `[internal/types/settings.go:34]()`, `[internal/api/dto/checkout_session.go:86-91]()`

---

## Priority-Based Credit Consumption

FlexPrice uses a multi-factor sorting mechanism to determine which credit transactions are debited first.

### Consumption Algorithm (FIFO with Priority)
Credits are selected using the optimized database index `idx_tenant_wallet_type_credits_available_expiry_date` based on:
1.  **Priority (ASC)**: Lower numerical values indicate higher priority (e.g., priority `1` is consumed before `10`). `NULL` priorities are treated as lowest priority. `[internal/domain/wallet/transaction.go:31]()`, `[ent/schema/wallettransaction.go:170-172]()`
2.  **Expiry Date (ASC)**: Credits expiring sooner are consumed first to prevent expiration losses. `[ent/schema/wallettransaction.go:170-172]()`
3.  **Status**: Only rows where `credits_available > 0` and `type = 'credit'` are evaluated. `[ent/schema/wallettransaction.go:170-172]()`

### Code Entity Mapping: Credit Consumption
```mermaid
sequenceDiagram
    participant S as "WalletService"
    participant R as "wallet.Repository"
    participant DB as "Postgres wallet_transactions"

    S->>R: "FindEligibleCredits(walletID, amount)"
    Note over R: "Query filter: credits_available > 0 AND type = 'credit'"
    R->>DB: "SELECT * ORDER BY priority ASC NULLS LAST, expiry_date ASC"
    DB-->>R: "[]*ent.WalletTransaction"
    R-->>S: "[]*wallet.Transaction"
    S->>R: "ConsumeCredits(credits, amount)"
    R->>DB: "UPDATE wallet_transactions SET credits_available = ..."
```
Sources: `[internal/domain/wallet/transaction.go:29]()`, `[internal/repository/ent/wallet.go:242-300]()`, `[ent/schema/wallettransaction.go:170-172]()`

---

## Transaction Idempotency

Idempotency guarantees that retried API requests do not cause double-crediting or duplicate debits.

### Implementation Details
*   **Unique Index**: The schema enforces uniqueness via `idx_tenant_environment_idempotency_key` conditioned on non-null, non-empty idempotency keys. `[ent/schema/wallettransaction.go:173-178]()`
*   **Repository Check**: The repository performs lookups via `GetTransactionByIdempotencyKey` before creating new mutation records. `[internal/repository/ent/wallet.go:318-349]()`
*   **Operation Propagation**: The `WalletOperation` struct carries the `IdempotencyKey` from controller endpoints down to storage handlers. `[internal/domain/wallet/operation.go:39]()`

Sources: `[ent/schema/wallettransaction.go:173-178]()`, `[internal/repository/ent/wallet.go:318-349]()`, `[internal/domain/wallet/operation.go:39]()`

---

## Bonus Credit Top-up Feature

The system supports automated bonus credit issuance through configurable slab settings.

### Implementation Logic
*   **Linkage**: Bonus transactions populate `parent_transaction_id` referencing the primary purchase transaction ID. `[internal/domain/wallet/transaction.go:34-36]()`
*   **Transaction Reason**: Bonus grants are explicitly typed with `PURCHASED_CREDIT_BONUS`. `[internal/types/wallet.go:71]()`
*   **Slab Configuration**: The system reads `SettingKeyBonusCreditsTopupConfig` to calculate sliding-scale bonus amounts based on purchased volumes. `[internal/types/settings.go:34]()`
*   **Lifecycle**: Pending transactions are finalized upon payment success via `CompletePurchasedCreditTransactionWithRetry` or marked failed via `FailPurchasedCreditTransaction`. `[internal/ee/service/wallet.go:106-111]()`

Sources: `[internal/types/settings.go:34]()`, `[internal/domain/wallet/transaction.go:34-36]()`, `[internal/ee/service/wallet.go:106-111]()`, `[internal/types/wallet.go:71]()`

---

## Data Models and Conversions

The system separates fiat currency amounts from credit amounts to support multi-currency wallets with dynamic conversion rates.

| Field | Description | Type |
| :--- | :--- | :--- |
| `Amount` | Transaction value in the wallet's fiat currency | `decimal.Decimal` |
| `CreditAmount` | Transaction value expressed in credits | `decimal.Decimal` |
| `ConversionRate` | Exchange rate applied (`1 credit = X currency`) | `decimal.Decimal` |
| `CreditsAvailable` | Remaining usable credits for a `CREDIT` transaction | `decimal.Decimal` |
| `ParentTransactionID` | Link reference for bonus credits or related operations | `string` |

Sources: `[internal/domain/wallet/transaction.go:14-47]()`, `[internal/api/dto/wallet.go:33-48]()`

---

