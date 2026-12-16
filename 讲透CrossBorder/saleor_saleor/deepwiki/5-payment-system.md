<!-- source: DeepWiki mcp.deepwiki.com · repo saleor/saleor · page 5 Payment System · fetched 2026-11-17 -->

# Payment System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [saleor/core/payments.py](saleor/core/payments.py)
- [saleor/graphql/meta/permissions.py](saleor/graphql/meta/permissions.py)
- [saleor/graphql/meta/resolvers.py](saleor/graphql/meta/resolvers.py)
- [saleor/graphql/meta/tests/test_meta_queries.py](saleor/graphql/meta/tests/test_meta_queries.py)
- [saleor/graphql/meta/types.py](saleor/graphql/meta/types.py)
- [saleor/graphql/payment/resolvers.py](saleor/graphql/payment/resolvers.py)
- [saleor/graphql/payment/schema.py](saleor/graphql/payment/schema.py)
- [saleor/graphql/payment/tests/queries/test_transaction.py](saleor/graphql/payment/tests/queries/test_transaction.py)
- [saleor/graphql/payment/types.py](saleor/graphql/payment/types.py)
- [saleor/payment/__init__.py](saleor/payment/__init__.py)
- [saleor/payment/gateway.py](saleor/payment/gateway.py)
- [saleor/payment/gateways/dummy/plugin.py](saleor/payment/gateways/dummy/plugin.py)
- [saleor/payment/gateways/stripe/consts.py](saleor/payment/gateways/stripe/consts.py)
- [saleor/payment/gateways/stripe/plugin.py](saleor/payment/gateways/stripe/plugin.py)
- [saleor/payment/gateways/stripe/stripe_api.py](saleor/payment/gateways/stripe/stripe_api.py)
- [saleor/payment/gateways/stripe/tests/conftest.py](saleor/payment/gateways/stripe/tests/conftest.py)
- [saleor/payment/gateways/stripe/tests/test_plugin.py](saleor/payment/gateways/stripe/tests/test_plugin.py)
- [saleor/payment/gateways/stripe/tests/test_plugin_deprecated.py](saleor/payment/gateways/stripe/tests/test_plugin_deprecated.py)
- [saleor/payment/gateways/stripe/tests/test_stripe_api.py](saleor/payment/gateways/stripe/tests/test_stripe_api.py)
- [saleor/payment/gateways/stripe/tests/test_webhooks.py](saleor/payment/gateways/stripe/tests/test_webhooks.py)
- [saleor/payment/gateways/stripe/webhooks.py](saleor/payment/gateways/stripe/webhooks.py)
- [saleor/payment/interface.py](saleor/payment/interface.py)
- [saleor/payment/models.py](saleor/payment/models.py)
- [saleor/payment/tests/test_gateway.py](saleor/payment/tests/test_gateway.py)
- [saleor/payment/tests/test_payment.py](saleor/payment/tests/test_payment.py)
- [saleor/payment/utils.py](saleor/payment/utils.py)

</details>



This document covers Saleor's comprehensive payment processing system, which handles payment authorization, capture, refunds, and integrations with multiple payment gateways through a plugin-based architecture. The system supports both traditional payment flows and modern transaction-based processing with webhook support.

For detailed implementation of payment processing logic, including the differences between legacy `Payment` and modern `TransactionItem` models, see **[Payment Core](#5.1)**. For specific payment gateway integrations like Stripe and the dummy gateway, see **[Payment Gateways](#5.2)**.

## Architecture Overview

Saleor's payment system is built around a plugin-based architecture that allows for multiple payment gateway integrations while maintaining a consistent interface for payment operations.

### Payment System Architecture

```mermaid
graph TB
    subgraph "GraphQL API Layer"
        PaymentAPI["Payment API (saleor/graphql/payment/schema.py)"]
        CheckoutAPI["Checkout API"]
        TransactionAPI["Transaction API"]
    end
    
    subgraph "Payment Core"
        Gateway["payment/gateway.py"]
        PaymentInterface["payment/interface.py"]
        Models["TransactionItem & Payment Models (saleor/payment/models.py)"]
    end
    
    subgraph "Plugin System"
        PluginsManager["PluginsManager (saleor/plugins/manager.py)"]
        BasePlugin["BasePlugin"]
    end
    
    subgraph "Payment Gateways"
        StripePlugin["StripeGatewayPlugin (saleor/payment/gateways/stripe/plugin.py)"]
        DummyPlugin["DummyGatewayPlugin"]
    end
    
    subgraph "External Services"
        StripeAPI["Stripe API"]
        Webhooks["Stripe Webhooks (saleor/payment/gateways/stripe/webhooks.py)"]
    end
    
    PaymentAPI --> Gateway
    CheckoutAPI --> Gateway
    TransactionAPI --> Gateway
    
    Gateway --> PaymentInterface
    Gateway --> Models
    
    PaymentInterface --> PluginsManager
    PluginsManager --> BasePlugin
    
    BasePlugin --> StripePlugin
    BasePlugin --> DummyPlugin
    
    StripePlugin --> StripeAPI
    StripeAPI --> Webhooks
    Webhooks --> StripePlugin
```

Sources: [saleor/payment/gateway.py:1-45](), [saleor/payment/models.py:31-186](), [saleor/payment/interface.py:1-160](), [saleor/graphql/payment/schema.py:59-128]()

## Payment Processing Flow

The payment system supports multiple transaction types and processing patterns, from simple direct charges to complex authorize-capture flows with webhook confirmations. Saleor distinguishes between the legacy `Payment` flow and the modern `TransactionItem` flow.

### Transaction Management and Recalculation

The system includes utilities to maintain the financial integrity of checkouts and orders. Functions like `recalculate_transaction_amounts` ensure that authorized, charged, and refunded values are accurately reflected on the `TransactionItem` [saleor/payment/utils.py:89-90]().

```mermaid
graph TD
    [TransactionEventReport] --> [recalculate_transaction_amounts]
    [recalculate_transaction_amounts] --> [TransactionItem]
    [TransactionItem] -- "updates" --> [Order/Checkout]
```

Sources: [saleor/payment/utils.py:101-162](), [saleor/payment/transaction_item_calculations.py:1-50]()

## Key Components

### Payment Interface

The `interface.py` file defines the standard data structures and contracts that all payment plugins must implement. It uses dataclasses to ensure type safety across the plugin boundary.

| Dataclass | Purpose | Definition |
|-----------|---------|------------|
| `TransactionItem` | The modern model representing a single financial interaction | [saleor/payment/models.py:31-186]() |
| `PaymentData` | Information required to process a legacy payment | [saleor/payment/interface.py:255-275]() |
| `TransactionData` | Result of a transaction operation | [saleor/payment/interface.py:160-167]() |
| `TransactionSessionData` | Data for initializing a payment session | [saleor/payment/interface.py:183-190]() |

### Core Gateway Functions

The gateway module provides the main entry points for payment operations, utilizing decorators to handle common logic:

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `request_charge_action` | Requests a charge for a specific `TransactionItem` | [saleor/payment/gateway.py:94-128]() |
| `request_refund_action` | Requests a refund for a specific `TransactionItem` | [saleor/payment/gateway.py:130-167]() |
| `request_cancelation_action` | Requests a cancellation/void for a `TransactionItem` | [saleor/payment/gateway.py:169-204]() |
| `payment_postprocess` | Standardized cleanup after a payment operation | [saleor/payment/gateway.py:65-71]() |

Sources: [saleor/payment/gateway.py:55-91](), [saleor/payment/interface.py:112-158]()

## Modern Transaction System

Saleor has moved towards a more flexible `TransactionItem` architecture. Unlike the legacy `Payment` model, `TransactionItem` is designed to handle multiple asynchronous events and complex flows like partial captures and multiple refunds per order.

### Transaction Request System

Modern payment processing uses a transaction request pattern for operations requiring external approval via Apps or Plugins:

```mermaid
graph LR
    subgraph "Request Initiation"
        Mutation["TransactionRequestAction (saleor/graphql/payment/schema.py)"]
        RequestFunc["request_charge_action (saleor/payment/gateway.py)"]
    end
    
    subgraph "Plugin/Webhook Handling"
        Manager["PluginsManager.transaction_charge_requested"]
        Webhook["TRANSACTION_CHARGE_REQUESTED Webhook"]
    end
    
    subgraph "Completion"
        ExternalApp["External Payment App"]
        Report["TransactionEventReport mutation"]
        Recalc["recalculate_transaction_amounts"]
    end
    
    Mutation --> RequestFunc
    RequestFunc --> Manager
    Manager --> Webhook
    Webhook --> ExternalApp
    ExternalApp --> Report
    Report --> Recalc
```

Sources: [saleor/payment/gateway.py:94-119](), [saleor/graphql/payment/schema.py:181-185](), [saleor/payment/utils.py:89-90]()

## Gateway Integration Architecture

### Plugin Registration and Configuration

Payment gateways are implemented as plugins. For example, the `StripeGatewayPlugin` defines its own `CONFIG_STRUCTURE` and `DEFAULT_CONFIGURATION` to handle API keys and webhook secrets [saleor/payment/gateways/stripe/plugin.py:60-107]().

### Webhook Processing

Webhooks are critical for modern gateways to report asynchronous status changes. The Stripe implementation validates signatures using `construct_stripe_event` before dispatching to specific handlers like `handle_successful_payment_intent` [saleor/payment/gateways/stripe/webhooks.py:51-105]().

Sources: [saleor/payment/gateways/stripe/plugin.py:131-142](), [saleor/payment/gateways/stripe/webhooks.py:83-91]()

## Error Handling and Security

### Payment Error Management

- `PaymentError`: General exception for payment-related issues [saleor/payment/__init__.py:4-11]().
- `TransactionItemIdempotencyUniqueError`: Specifically for handling duplicate transaction requests [saleor/payment/__init__.py:18-19]().
- `raise_payment_error`: A decorator that checks `is_success` on gateway responses and raises `PaymentError` if false [saleor/payment/gateway.py:55-62]().

### Security and Permissions

- `PaymentPermissions.HANDLE_PAYMENTS`: Required for most transaction-related mutations [saleor/graphql/payment/schema.py:102-103]().
- `OrderPermissions.MANAGE_ORDERS`: Required to view full payment details and history [saleor/graphql/payment/types.py:173-187]().
- `payment_owned_by_user`: Utility to ensure a user only accesses their own payment data [saleor/payment/utils.py:30-30]().

Sources: [saleor/payment/__init__.py:37-50](), [saleor/graphql/payment/resolvers.py:47-73](), [saleor/graphql/meta/permissions.py:13-26]()

---

