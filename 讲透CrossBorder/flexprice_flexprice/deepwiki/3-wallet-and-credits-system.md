<!-- source: DeepWiki mcp.deepwiki.com · repo flexprice/flexprice · page 3 Wallet and Credits System · fetched 2026-11-17 -->

# Wallet and Credits System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/api/dto/checkout_session.go](internal/api/dto/checkout_session.go)
- [internal/api/dto/wallet.go](internal/api/dto/wallet.go)
- [internal/api/v1/checkout_session.go](internal/api/v1/checkout_session.go)
- [internal/api/v1/wallet.go](internal/api/v1/wallet.go)
- [internal/domain/wallet/operation.go](internal/domain/wallet/operation.go)
- [internal/domain/wallet/repository.go](internal/domain/wallet/repository.go)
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
- [internal/repository/ent/wallet.go](internal/repository/ent/wallet.go)
- [internal/testutil/inmemory_checkout_session_store.go](internal/testutil/inmemory_checkout_session_store.go)
- [internal/testutil/inmemory_wallet_store.go](internal/testutil/inmemory_wallet_store.go)
- [internal/types/checkout.go](internal/types/checkout.go)
- [internal/types/checkout_configuration.go](internal/types/checkout_configuration.go)
- [internal/types/checkout_configuration_test.go](internal/types/checkout_configuration_test.go)
- [internal/types/expand.go](internal/types/expand.go)
- [internal/types/triggering_actor.go](internal/types/triggering_actor.go)
- [internal/types/wallet.go](internal/types/wallet.go)

</details>



The Wallet and Credits System provides prepaid and postpaid wallet functionality for managing customer credits, automatic credit grants, and credit-based payment processing. This system enables customers to maintain credit balances that can be used to reduce invoice amounts (prepaid wallets) or pay invoices directly (postpaid wallets), with support for automatic credit grants tied to plans or subscriptions.

For information about invoice payment processing and payment gateways, see [Payment Processing and Gateway Integrations](#6). For information about billing and subscription management, see [Core Billing Domain](#2).

---

## System Overview

The Wallet and Credits System consists of three primary subsystems:

1.  **Wallet Management**: Handles customer wallets, credit/debit transactions, balance tracking, and wallet-based payments via `WalletService` [internal/ee/service/wallet.go:25-129]() and `walletRepository` [internal/repository/ent/wallet.go:24-37]().
2.  **Credit Grant System**: Automates credit distribution to customers based on plans or subscriptions with configured rules and expiration strategies.
3.  **Coupons and Discounts**: Manages the application of promotional codes and fixed/percentage discounts to invoices and line items.

### Natural Language to Code Mapping: Core Services

The following diagram maps high-level system components to their specific implementation classes and repository interfaces within the codebase.

```mermaid
graph TB
    subgraph "Wallet Management Space"
        WalletSvc["WalletService<br/>(internal/ee/service/wallet.go)"]
        WalletRepo["wallet.Repository<br/>(internal/domain/wallet/repository.go)"]
        WalletEnt["walletRepository<br/>(internal/repository/ent/wallet.go)"]
        WalletModel["wallet.Wallet<br/>(internal/domain/wallet/model.go)"]
    end
    
    subgraph "Credit Grant Space"
        GrantSvc["CreditGrantService<br/>(internal/service/creditgrant.go)"]
        GrantRepo["creditgrant.Repository<br/>(internal/domain/creditgrant/repository.go)"]
        GrantEnt["creditGrantRepository<br/>(internal/repository/ent/creditgrant.go)"]
        GrantModel["creditgrant.CreditGrant<br/>(internal/domain/creditgrant/model.go)"]
    end

    subgraph "Coupon Space"
        CouponSvc["CouponApplicationService<br/>(internal/service/coupon_application.go)"]
        CouponModel["coupon.Coupon<br/>(internal/domain/coupon/model.go)"]
    end
    
    subgraph "Triggers & Handlers"
        API["WalletHandler<br/>(internal/api/v1/wallet.go)"]
        CheckoutSvc["CheckoutSessionService<br/>(internal/ee/service/checkout_session.go)"]
    end
    
    API --> WalletSvc
    
    WalletSvc --> WalletRepo
    WalletRepo --> WalletEnt
    WalletEnt --> WalletModel
    
    GrantSvc --> GrantRepo
    GrantRepo --> GrantEnt
    GrantEnt --> GrantModel

    CouponSvc --> CouponModel
    CheckoutSvc --> WalletSvc
```

**Sources:** [internal/api/v1/wallet.go:17-28](), [internal/repository/ent/wallet.go:24-37](), [internal/ee/service/wallet.go:25-129]()

---

## Wallet Types and Architecture

FlexPrice supports two distinct wallet types with different payment workflows defined in `types.WalletType` [internal/types/wallet.go:20-33]():

| Wallet Type | Code Constant | Purpose | Usage Timing |
|-------------|---------------|---------|--------------|
| **PREPAID** | `WalletTypePrePaid` | Credit adjustments and invoice reduction | During invoice creation/finalization [internal/types/wallet.go:24-26]() |
| **POSTPAID** | `WalletTypePostPaid` | Direct invoice payment | During payment processing [internal/types/wallet.go:29-32]() |

### Wallet Data Flow and Entity Mapping

This diagram illustrates how API requests transform into domain entities and eventually persist in the database using the Ent ORM, including operation handling via `WalletOperation`.

```mermaid
graph LR
    subgraph "API Space"
        DTO["dto.CreateWalletRequest<br/>(internal/api/dto/wallet.go)"]
        Op["wallet.WalletOperation<br/>(internal/domain/wallet/operation.go)"]
        TopUpReq["dto.TopUpWalletRequest<br/>(internal/api/dto/wallet.go)"]
    end

    subgraph "Domain Space"
        Domain["wallet.Wallet<br/>(internal/domain/wallet/model.go)"]
        Tx["wallet.Transaction<br/>(internal/domain/wallet/transaction.go)"]
    end

    subgraph "Persistence Space (Ent)"
        EntWallet["ent.Wallet<br/>(internal/repository/ent/wallet.go)"]
        EntTx["ent.WalletTransaction<br/>(internal/repository/ent/wallet.go)"]
    end

    DTO -->|"ToWallet()"<br/>[internal/api/dto/wallet.go:123-182]()| Domain
    Domain -->|"CreateWallet()"<br/>[internal/repository/ent/wallet.go:39-102]()| EntWallet
    Op -->|"DebitWallet()"<br/>[internal/ee/service/wallet.go:70-71]()| EntTx
    TopUpReq -->|"TopUpWallet()"<br/>[internal/ee/service/wallet.go:39-40]()| EntTx
```

**Sources:** [internal/types/wallet.go:20-33](), [internal/api/dto/wallet.go:17-71](), [internal/api/dto/wallet.go:123-182](), [internal/repository/ent/wallet.go:39-102](), [internal/ee/service/wallet.go:39-40](), [internal/ee/service/wallet.go:70-71]()

---

## Wallet Operations and Management

For details, see [Wallet Operations and Management](#3.1).

Wallets are created through the API using `CreateWalletRequest` [internal/api/dto/wallet.go:17-71](), where the `ToWallet` method validates currencies and configures allowed price types [internal/api/dto/wallet.go:123-182](). All balance modifications occur via `WalletOperation` structs processed by `WalletService` [internal/ee/service/wallet.go:70-78]() supporting priority-based credit consumption and bonus credit top-ups.

Real-time balance computation incorporates pending usage and unpaid invoices, accessible via `GetWalletBalance` [internal/ee/service/wallet.go:48-48]() or through query expansions [internal/api/v1/wallet.go:104-116](). Automatic balance alerts, threshold checking, and Kafka-backed event publishing are coordinated via `WalletService` [internal/ee/service/wallet.go:94-118]().

**Sources:** [internal/api/dto/wallet.go:17-71](), [internal/ee/service/wallet.go:70-118](), [internal/api/dto/wallet.go:123-182](), [internal/ee/service/wallet.go:48-48](), [internal/api/v1/wallet.go:104-116]()

---

## Credit Grant System

For details, see [Credit Grant System](#3.2).

The credit grant subsystem automates credit issuance to customer wallets based on scheduled rules or subscription life-cycle phases. Grants follow an application lifecycle (`PENDING`, `APPLIED`, `FAILED`, `SKIPPED`, `CANCELLED`) managed by background workers and state handlers.

Credits support recurring periods and multiple expiration strategies (`NEVER`, `DURATION`, `BILLING_CYCLE`), with automated cleanup and expiration handling driven by `ExpireCredits` [internal/ee/service/wallet.go:79-80]().

**Sources:** [internal/ee/service/wallet.go:79-80]()

---

## Coupons and Discounts

For details, see [Coupons and Discounts](#3.3).

FlexPrice integrates coupon application into the invoice and subscription pipelines. Coupons support percentage-based and fixed-amount discounts applied either at the line item level or invoice level. 

The application service validates coupon eligibility, tracks redemption limits, and distributes invoice-level discounts across line items to preserve accurate tax and credit calculations.

**Sources:** [internal/types/wallet.go:60-72]()

---

