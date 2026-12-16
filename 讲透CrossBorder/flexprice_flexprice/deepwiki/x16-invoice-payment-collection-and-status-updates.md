<!-- source: DeepWiki mcp.deepwiki.com · repo flexprice/flexprice · extra page Invoice Payment Collection and Status Updates · fetched 2026-11-17 -->

# Invoice Payment Collection and Status Updates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ent/invoice.go](ent/invoice.go)
- [ent/invoice/invoice.go](ent/invoice/invoice.go)
- [ent/invoice/where.go](ent/invoice/where.go)
- [ent/invoice_create.go](ent/invoice_create.go)
- [ent/invoice_update.go](ent/invoice_update.go)
- [ent/schema/invoice.go](ent/schema/invoice.go)
- [internal/api/dto/invoice.go](internal/api/dto/invoice.go)
- [internal/api/dto/payment.go](internal/api/dto/payment.go)
- [internal/api/v1/addon.go](internal/api/v1/addon.go)
- [internal/api/v1/creditgrant.go](internal/api/v1/creditgrant.go)
- [internal/api/v1/entitlement.go](internal/api/v1/entitlement.go)
- [internal/api/v1/invoice.go](internal/api/v1/invoice.go)
- [internal/api/v1/payment.go](internal/api/v1/payment.go)
- [internal/domain/invoice/model.go](internal/domain/invoice/model.go)
- [internal/domain/invoice/repository.go](internal/domain/invoice/repository.go)
- [internal/domain/payment/model.go](internal/domain/payment/model.go)
- [internal/ee/service/payment.go](internal/ee/service/payment.go)
- [internal/ee/service/payment_test.go](internal/ee/service/payment_test.go)
- [internal/integration/razorpay/payment_link_status_test.go](internal/integration/razorpay/payment_link_status_test.go)
- [internal/repository/ent/invoice.go](internal/repository/ent/invoice.go)
- [internal/repository/ent/payment.go](internal/repository/ent/payment.go)
- [internal/testutil/inmemory_invoice_store.go](internal/testutil/inmemory_invoice_store.go)
- [internal/types/integrations/moyasar.go](internal/types/integrations/moyasar.go)
- [internal/types/integrations/razorpay.go](internal/types/integrations/razorpay.go)
- [internal/types/integrations/razorpay_test.go](internal/types/integrations/razorpay_test.go)
- [internal/types/integrations/stripe.go](internal/types/integrations/stripe.go)
- [internal/types/invoice.go](internal/types/invoice.go)

</details>



This page documents the payment collection system for invoices, including collection methods (auto-charge vs manual), payment attempt workflows, internal state management via `UpdatePaymentStatus`, and reconciliation with external payment systems.

## Purpose and Scope

The invoice payment collection subsystem manages how finalized invoices are settled across different collection mechanisms (automatic charging vs. manual payment links), orchestrates payment creation and idempotency enforcement via `PaymentService` (`[internal/ee/service/payment.go:21-35]()`), updates invoice and payment states (`UpdatePaymentStatus`), tracks individual payment attempts (`PaymentAttempt`), and reconciles asynchronous gateway webhooks with internal records.

Sources: `[internal/ee/service/payment.go:21-35]()`

## Collection Methods

FlexPrice supports two primary invoice collection methods that determine how payments are initiated. These are typically configured at the subscription level and inherited by generated invoices.

| Collection Method | Enum Value | Behavior |
|------------------|------------|----------|
| **Charge Automatically** | `types.CollectionMethodChargeAutomatically` | System automatically charges the customer's saved payment method (e.g., Razorpay UPI Autopay) or available wallet credits upon invoice finalization. |
| **Send Invoice** | `types.CollectionMethodSendInvoice` | Invoice is sent to the customer for manual payment. The system generates a payment link or waits for a manual payment record. |

Sources: `[internal/types/subscription.go:34-45]()`

## Payment Service Architecture

The payment system is split between `PaymentService` (handling persistence and orchestration) and payment processor components (`[internal/ee/service/payment.go:21-35]()`).

### Payment Creation and Idempotency
When a payment is created via `CreatePayment`, the system generates a unique `IdempotencyKey` based on the destination (invoice/customer), amount, currency, and payment method. This prevents duplicate charges for the same invoice even if the client retries the request.

*   **Implementation:** The `paymentService` uses an `idempotency.Generator` to scope keys by `idempotency.ScopePayment` `[internal/ee/service/payment.go:168-176]()`.
*   **Validation:** The method validates destination eligibility (e.g., `PaymentDestinationTypeInvoice`) and checks if the invoice is in a state that allows payment `[internal/ee/service/payment.go:44-75]()`.
*   **Idempotency Logic:** If no key is provided, one is generated using `invoice_id`, `amount`, `currency`, `payment_method_type`, `payment_method_id`, and `payment_gateway` `[internal/ee/service/payment.go:168-176]()`.

### Payment Processing Workflow
The payment orchestration handles state transitions and gateway interactions:

1.  **Eligibility:** Only `PENDING` payments (or `INITIATED` for payment links) can be processed `[internal/ee/service/payment.go:93-106]()`.
2.  **Wallet Selection:** For credit-based payments, if a wallet is not specified, `selectWalletForPayment` identifies a valid `POSTPAID` wallet for the customer `[internal/ee/service/payment.go:109-147]()`.
3.  **Gateway Integration:** For external gateways like Moyasar, the system checks for existing synced invoices before creating payment links to avoid duplication `[internal/ee/service/payment.go:93-106]()`.

Sources: `[internal/ee/service/payment.go:38-181]()`, `[internal/repository/ent/payment.go:38-91]()`

## Code Entity Space Mapping

This diagram illustrates how the code entities interact during a payment lifecycle, bridging the gap between high-level actions and specific repository/service methods.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserPays["User pays invoice"]
        SystemCharges["System auto-charges"]
        WebhookRecv["Webhook received"]
    end

    subgraph "CodeEntitySpace"
        subgraph InvoiceService["internal/ee/service/invoice.go"]
            FinalizeInv["FinalizeInvoice"]
            UpdPayStat["UpdatePaymentStatus"]
        end
        
        subgraph PaymentService["internal/ee/service/payment.go"]
            CreatePay["CreatePayment"]
            ToPayment["dto.CreatePaymentRequest.ToPayment"]
        end

        subgraph PaymentRepo["internal/repository/ent/payment.go"]
            CreateRepo["paymentRepository.Create"]
        end

        subgraph GatewayAdapters["internal/types/integrations"]
            Razorpay["Razorpay.ToFlexpricePaymentStatus"]
        end
    end

    UserPays --> ToPayment
    ToPayment --> CreatePay
    CreatePay --> CreateRepo
    SystemCharges --> FinalizeInv
    WebhookRecv --> Razorpay
    Razorpay --> UpdPayStat
    UpdPayStat --> CreateRepo
```

Sources: `[internal/ee/service/payment.go:38-42]()`, `[internal/api/dto/payment.go:76-80]()`, `[internal/repository/ent/payment.go:38-40]()`, `[internal/types/integrations/razorpay.go:19-20]()`

## Status Updates and Reconciliation

### UpdatePaymentStatus Operation
The reconciliation of payment results with the invoice state is handled via status updates through `InvoiceService.UpdatePaymentStatus`.

*   **Atomic Persistence:** Payment repositories provide compare-and-set or transactional mechanisms to prevent race conditions during status transitions `[internal/repository/ent/payment.go:38-126]()`.
*   **External Mapping:** Gateway-specific statuses (e.g., Razorpay `captured` or `failed`) are mapped to internal `types.PaymentStatus` values before updating the record `[internal/types/integrations/razorpay.go:19-32]()`.

### Payment Attempt Tracking
For complex collection flows, the system tracks individual attempts via `PaymentAttempt` entities.
*   **Repository:** The `paymentRepository` persists metadata about specific gateway transactions, including error messages and tracking IDs `[internal/repository/ent/payment.go:148-178]()`.
*   **Lifecycle:** Each attempt is linked to a parent `Payment` record, allowing the system to audit multiple tries for a single invoice.

Sources: `[internal/repository/ent/payment.go:148-178]()`

## Payment State Machine

### Payment Statuses (`types.PaymentStatus`)
| Status | Description |
|--------|-------------|
| `INITIATED` | Record created; gateway communication not yet finalized. |
| `PENDING` | Awaiting external confirmation (e.g., asynchronous bank transfer). |
| `PROCESSING` | Transaction is currently in flight. |
| `SUCCEEDED` | Terminal state; funds confirmed. |
| `FAILED` | Terminal state; transaction rejected. |

Sources: `[internal/types/payment.go:12-17]()`

### Invoice Status Transitions
The invoice status transitions are governed by the payment status:
1.  `DRAFT` → `FINALIZED`: Locking line items for collection `[internal/api/v1/invoice.go:139-167]()`.
2.  `FINALIZED` → `PAID`: Triggered when a linked `Payment` reaches `SUCCEEDED` via `UpdatePaymentStatus`.
3.  `FINALIZED` → `VOIDED`: Terminal state for cancelled or erroneous invoices.

Sources: `[internal/repository/ent/invoice.go:66-79]()`, `[internal/api/v1/invoice.go:139-167]()`

## Data Model Relationship

This diagram shows the relationships between Invoices, Payments, and their Attempts as defined in the domain models and repository logic.

```mermaid
classDiagram
    class Invoice {
        +string ID
        +types.InvoiceStatus InvoiceStatus
        +types.PaymentStatus PaymentStatus
        +Decimal AmountDue
        +Decimal AmountRemaining
        +bool IsManuallyEdited
    }
    class Payment {
        +string ID
        +string IdempotencyKey
        +types.PaymentStatus PaymentStatus
        +string DestinationID
        +string PaymentGateway
    }
    class PaymentAttempt {
        +string ID
        +string PaymentID
        +string PaymentStatus
        +string GatewayTrackingID
        +string ErrorMessage
    }

    Invoice "1" -- "0..*" Payment : destination_id
    Payment "1" -- "0..*" PaymentAttempt : attempts
```

Sources: `[internal/repository/ent/invoice.go:59-101]()`, `[internal/repository/ent/payment.go:148-178]()`

---

