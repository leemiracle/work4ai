<!-- source: DeepWiki mcp.deepwiki.com · repo flexprice/flexprice · page 6 Payment Processing and Gateway Integrations · fetched 2026-11-17 -->

# Payment Processing and Gateway Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/api/dto/connection.go](internal/api/dto/connection.go)
- [internal/api/dto/payment.go](internal/api/dto/payment.go)
- [internal/api/v1/addon.go](internal/api/v1/addon.go)
- [internal/api/v1/creditgrant.go](internal/api/v1/creditgrant.go)
- [internal/api/v1/entitlement.go](internal/api/v1/entitlement.go)
- [internal/api/v1/payment.go](internal/api/v1/payment.go)
- [internal/api/v1/webhook.go](internal/api/v1/webhook.go)
- [internal/domain/connection/model.go](internal/domain/connection/model.go)
- [internal/domain/entityintegrationmapping/model.go](internal/domain/entityintegrationmapping/model.go)
- [internal/domain/payment/model.go](internal/domain/payment/model.go)
- [internal/ee/service/connection.go](internal/ee/service/connection.go)
- [internal/ee/service/payment.go](internal/ee/service/payment.go)
- [internal/ee/service/payment_test.go](internal/ee/service/payment_test.go)
- [internal/integration/awsmarketplace/client.go](internal/integration/awsmarketplace/client.go)
- [internal/integration/factory.go](internal/integration/factory.go)
- [internal/integration/razorpay/payment_link_status_test.go](internal/integration/razorpay/payment_link_status_test.go)
- [internal/repository/ent/connection.go](internal/repository/ent/connection.go)
- [internal/repository/ent/payment.go](internal/repository/ent/payment.go)
- [internal/types/connection.go](internal/types/connection.go)
- [internal/types/entityintegrationmapping.go](internal/types/entityintegrationmapping.go)
- [internal/types/integrations/moyasar.go](internal/types/integrations/moyasar.go)
- [internal/types/integrations/razorpay.go](internal/types/integrations/razorpay.go)
- [internal/types/integrations/razorpay_test.go](internal/types/integrations/razorpay_test.go)
- [internal/types/integrations/stripe.go](internal/types/integrations/stripe.go)
- [internal/types/payment_gateway.go](internal/types/payment_gateway.go)
- [internal/types/secret.go](internal/types/secret.go)
- [internal/utils/redact.go](internal/utils/redact.go)
- [internal/utils/redact_test.go](internal/utils/redact_test.go)

</details>



## Purpose and Scope

Payment Processing encompasses the creation, execution, and tracking of payments across multiple payment gateways and methods within FlexPrice. This includes processing credit payments from wallet balances, generating payment links for external gateways, charging saved payment methods, and handling webhook events from payment providers to keep the system in sync.

The system is designed with a strong separation between payment record management and the actual execution of payment logic, supporting a variety of providers including Stripe, Razorpay, Nomod, Moyasar, Paddle, Whop, and Chargebee [internal/types/payment_gateway.go:10-17]().

As a parent page, this section provides a high-level overview of the payment processing subsystem. For detailed technical specifications, refer to the child pages:
- [Payment Service Architecture](#6.1)
- [Payment Gateway Integrations](#6.2)
- [Webhook Processing and Verification](#6.3)
- [Payment Methods and Setup Intents](#6.4)
- [Payment State Machine and Processing Flow](#6.5)
- [Checkout Session System](#6.6)

Sources: [internal/types/payment_gateway.go:10-17]()

## Payment Service Architecture

FlexPrice separates payment operations into two distinct services with clear responsibilities. The `PaymentService` (interface defined in `interfaces.PaymentService` [internal/ee/service/payment.go:22]()) handles CRUD operations and payment orchestration. It manages the lifecycle of payment records in the database, including tracking attempts and validating invoice eligibility [internal/ee/service/payment.go:38-75](). It uses an `idempotency.Generator` [internal/ee/service/payment.go:26]() to prevent duplicate transactions by generating keys based on amount, currency, and destination [internal/ee/service/payment.go:167-176]().

The `PaymentProcessorService` executes the actual payment processing logic by coordinating with payment gateways via the integration factory, managing status transitions, and handling failures. The `PaymentLifecycle` helper in `internal/integration/payments/` provides a standardized flow ensuring internal payment records are created *before* gateway calls and threading internal IDs through gateway metadata [internal/integration/factory.go:80]().

For deep technical details, see [Payment Service Architecture](#6.1).

Sources: [internal/ee/service/payment.go:22-176](), [internal/integration/factory.go:80]()

## Payment Gateway Integrations

FlexPrice uses the Integration Factory pattern to abstract payment gateway implementations. The `Factory` [internal/integration/factory.go:56]() manages different payment and storage providers by retrieving credentials from the `Connection` entity [internal/domain/connection/model.go:10-19](), decrypting them via `EncryptionService` [internal/integration/factory.go:74](), and initializing provider-specific clients like `StripeIntegration` [internal/integration/factory.go:137]() or `RazorpayIntegration` [internal/integration/factory.go:191]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Gateway Integration"]
        B["Secure Credentials"]
    end

    subgraph "Code Entity Space"
        C["integration.Factory" internal/integration/factory.go:59]
        D["connection.Connection" internal/domain/connection/model.go:10]
        E["types.SecretProvider" internal/types/connection.go:13]
        F["security.EncryptionService" internal/ee/service/connection.go:33]
        G["stripe.NewClient" internal/integration/factory.go:139]
    end

    A --> C
    B --> F
    C -- "retrieves" --> D
    D -- "provider type" --> E
    C -- "uses" --> F
    C -- "creates" --> G
    G -- "uses decrypted" --> I["types.StripeConnectionMetadata" internal/types/connection.go:56]
```
*Figure: Integration Factory bridging configuration and provider clients.*

Supported providers include Stripe, Razorpay, Nomod, Moyasar, Paddle, Whop, and Chargebee [internal/types/payment_gateway.go:10-17](). For details on integration patterns and specific provider adapters, see [Payment Gateway Integrations](#6.2).

Sources: [internal/integration/factory.go:56-191](), [internal/domain/connection/model.go:10-19](), [internal/ee/service/connection.go:33](), [internal/types/payment_gateway.go:10-17](), [internal/types/connection.go:56]()

## Webhook Processing and Verification

Gateways send asynchronous notifications to FlexPrice to update payment and invoice statuses. The `WebhookHandler` [internal/api/v1/webhook.go:35]() in the API layer routes incoming requests to provider-specific logic. The flow validates provider signatures (such as `Stripe-Signature` [internal/api/v1/webhook.go:180]()), maps gateway events like `invoice_payment.paid` [internal/types/payment_gateway.go:59]() to internal actions, and reconciles IDs via `EntityIntegrationMappingService` [internal/api/v1/webhook.go:46]().

Outbound webhooks are managed via Svix [internal/api/v1/webhook.go:38](), allowing tenants to access their delivery dashboard (`GetDashboardURL` [internal/api/v1/webhook.go:89-131]()) and retry failed events (`RetryOutboundWebhook` [internal/api/v1/webhook.go:134-155]()). For details, see [Webhook Processing and Verification](#6.3).

Sources: [internal/api/v1/webhook.go:35-180](), [internal/types/payment_gateway.go:59]()

## Payment Methods and Setup Intents

FlexPrice supports multiple payment methods with specific routing rules during processing. `CREDITS` consumes wallet balances (selecting a valid `POST_PAID` wallet automatically if none is provided [internal/ee/service/payment.go:109-147]()), `PAYMENT_LINK` defers payment to a gateway-hosted page [internal/ee/service/payment.go:150-157](), and direct methods like `CARD`, `ACH`, or `UPI` charge saved payment instruments or mandates [internal/api/dto/payment.go:20-21]().

Customer payment methods and Setup Intents for future payments are managed through gateway integrations. For details, see [Payment Methods and Setup Intents](#6.4).

Sources: [internal/ee/service/payment.go:109-157](), [internal/api/dto/payment.go:20-21]()

## Payment State Machine and Processing Flow

Payments follow a strict lifecycle governed by status transitions managed across database repositories and state validators.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Start["Payment Initiated"]
        Success["Payment Successful"]
        Fail["Payment Failed"]
    end

    subgraph "Code Entity Space"
        S1["types.PaymentStatusInitiated"]
        S2["types.PaymentStatusPending"]
        S3["types.PaymentStatusSucceeded"]
        S4["types.PaymentStatusFailed"]
        P1["paymentRepository.Create" internal/repository/ent/payment.go:38]
    end

    Start --> S1
    S1 -- "Gateway Call" --> S2
    S2 -- "Webhook/Success" --> S3
    S2 -- "Webhook/Error" --> S4
    Success --> S3
    Fail --> S4
    P1 -- "Persists record" --> S1
```
*Figure: Payment lifecycle state transitions.*

Integrations map gateway statuses into internal states, tracking timestamps such as `succeeded_at`, `failed_at`, and `refunded_at` [internal/repository/ent/payment.go:79-81](). For details on routing logic and state transitions, see [Payment State Machine and Processing Flow](#6.5).

Sources: [internal/repository/ent/payment.go:38-81]()

## Checkout Session System

The Checkout Session system manages hosted payment flows where multiple domain entities (such as subscriptions or wallets) are created or modified in a single transaction. The `CheckoutSessionService` handles checkout actions including `create_subscription`, `modify_subscription`, `wallet_topup`, and `addon_attach` [internal/api/v1/webhook.go:47](). 

Successful webhook signals fulfill checkout sessions, while cleanup routines handle failed or expired sessions to ensure database consistency [internal/api/v1/webhook.go:81](). For details, see [Checkout Session System](#6.6).

Sources: [internal/api/v1/webhook.go:47-81]()

---

