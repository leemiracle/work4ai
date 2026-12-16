<!-- source: DeepWiki mcp.deepwiki.com · repo juspay/hyperswitch · page 8 Error Handling & Response Processing · fetched 2026-11-17 -->

# Error Handling & Response Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/api_models/src/health_check.rs](crates/api_models/src/health_check.rs)
- [crates/drainer/src/health_check.rs](crates/drainer/src/health_check.rs)
- [crates/hyperswitch_domain_models/src/errors/api_error_response.rs](crates/hyperswitch_domain_models/src/errors/api_error_response.rs)
- [crates/router/src/compatibility/stripe/errors.rs](crates/router/src/compatibility/stripe/errors.rs)
- [crates/router/src/core/errors/customers_error_response.rs](crates/router/src/core/errors/customers_error_response.rs)
- [crates/router/src/core/errors/transformers.rs](crates/router/src/core/errors/transformers.rs)
- [crates/router/src/core/errors/utils.rs](crates/router/src/core/errors/utils.rs)
- [crates/router/src/core/health_check.rs](crates/router/src/core/health_check.rs)
- [crates/router/src/routes/health.rs](crates/router/src/routes/health.rs)
- [crates/storage_impl/src/errors.rs](crates/storage_impl/src/errors.rs)

</details>



## Purpose and Scope

This document provides a high-level overview of HyperSwitch’s error handling mechanisms, status mapping strategies, and webhook response processing approaches. It explains how the system handles diverse error sources—from internal storage to external connectors—maps external statuses to internal status models, and processes incoming and outgoing webhook events consistently for reliable payment orchestration.

The content here serves as an entry point to understand the big picture of error and response consistency across HyperSwitch. Detailed technical and design information is available in child pages dedicated to specific topics:

- [Error System & Type Hierarchy](#8.1)
- [Status Mapping & Response Processing](#8.2)
- [Webhook Processing](#8.3)

---

## Error Type Hierarchy

HyperSwitch leverages a structured, multi-layered error type system to unify error handling across different domains. The core error categories include API errors, connector errors, storage/database errors, and customer-specific errors. This hierarchy abstracts underlying causes and enables consistent error propagation and handling.

```mermaid
graph TB
    subgraph "Error Type Categories"
        ErrorType["ErrorType enum<br/>(api_error_response.rs)"]

        ErrorType --> InvalidRequestError["InvalidRequestError<br/>Client-side input issues"]
        ErrorType --> ObjectNotFound["ObjectNotFound<br/>Missing resources"]
        ErrorType --> ProcessingError["ProcessingError<br/>Payment or operation failures"]
        ErrorType --> ConnectorError["ConnectorError<br/>External connector errors"]
        ErrorType --> ValidationError["ValidationError<br/>Data validation failures"]
        ErrorType --> DuplicateRequest["DuplicateRequest<br/>Idempotency duplicates"]
        ErrorType --> ServerNotAvailable["ServerNotAvailable<br/>Internal or service errors"]
    end

    subgraph "Primary Error Types"
        ApiErrorResponse["ApiErrorResponse<br/>(hyperswitch_domain_models)"]
        ConnectorErr["ConnectorError<br/>(storage_impl)"]
        StorageErr["StorageError<br/>(storage_impl)"]
        CustomersErr["CustomersErrorResponse<br/>(router/core/errors/customers_error_response.rs)"]
        StripeErrorCode["StripeErrorCode<br/>(router/compatibility/stripe/errors.rs)"]
    end
    
    ApiErrorResponse --> ErrorType
    ConnectorErr -.-> ApiErrorResponse
    StorageErr -.-> ApiErrorResponse
    CustomersErr -.-> ApiErrorResponse
    StripeErrorCode -.-> ApiErrorResponse
```

- `ApiErrorResponse` is the primary enum representing API-level errors encountered in payment flows and system operations [crates/hyperswitch_domain_models/src/errors/api_error_response.rs:28-30](). Each variant is associated with one of the `ErrorType` categories [crates/hyperswitch_domain_models/src/errors/api_error_response.rs:11-22]() and has an error code and message for external API clients.
- `ConnectorError` captures errors from external payment connectors or during integration processing [crates/storage_impl/src/errors.rs:130-177]().
- `StorageError` represents underlying database or cache errors [crates/storage_impl/src/errors.rs:10-50]().
- `CustomersErrorResponse` focuses on customer-facing error responses, especially around customer data concerns [crates/router/src/core/errors/customers_error_response.rs:3-25]().
- `StripeErrorCode` defines specific error codes and messages for the Stripe compatibility layer, mapping internal errors to Stripe's error format [crates/router/src/compatibility/stripe/errors.rs:8-143]().

These types are designed to be convertible between one another, enabling translation from low-level infrastructure or connector errors to API-friendly generic error responses.

Sources: [crates/hyperswitch_domain_models/src/errors/api_error_response.rs:11-22, 28-116](), [crates/storage_impl/src/errors.rs:10-50, 130-177](), [crates/router/src/core/errors/customers_error_response.rs:3-25](), [crates/router/src/compatibility/stripe/errors.rs:8-143]()

---

## Error Conversion System

To maintain consistent error semantics, HyperSwitch defines extension traits and conversion implementations that translate storage and connector errors into `ApiErrorResponse` or other appropriate API error enums. This unifies error responses sent to clients and handles common error scenarios gracefully.

```mermaid
graph LR
    subgraph "Conversion Traits"
        StorageErrorExt["StorageErrorExt trait<br/>(router/core/errors/utils.rs)"]
        ConnectorErrorExt["ConnectorErrorExt trait<br/>(router/core/errors/utils.rs)"]
        ErrorSwitch["ErrorSwitch trait<br/>(common_utils/errors.rs)"]
    end

    subgraph "Error Types"
        StorageError["StorageError<br/>(storage_impl)"]
        ConnectorError["ConnectorError<br/>(storage_impl)"]
        ApiErrorResponse["ApiErrorResponse<br/>(hyperswitch_domain_models)"]
        CustomersErrorResponse["CustomersErrorResponse<br/>(router/core/errors/customers_error_response.rs)"]
    end

    StorageError --> StorageErrorExt
    ConnectorError --> ConnectorErrorExt
    StorageErrorExt -- "to_not_found_response, to_duplicate_response" --> ApiErrorResponse
    ConnectorErrorExt -- "to_refund_failed_response, to_payment_failed_response" --> ApiErrorResponse
    StorageError -- "impl ErrorSwitch" --> CustomersErrorResponse
    ApiErrorResponse -- "impl From" --> CustomersErrorResponse
    CustomersErrorResponse -- "impl ErrorSwitch" --> ApiErrorResponse
```

- `StorageErrorExt` provides conversion methods like `to_not_found_response` and `to_duplicate_response` to convert database errors into meaningful API error responses [crates/router/src/core/errors/utils.rs:6-12]().
- `ConnectorErrorExt` includes methods translating connector-specific errors to API error variants such as `to_refund_failed_response` or `to_payment_failed_response` [crates/router/src/core/errors/utils.rs:85-113]().
- These conversions are deterministic and based on error context, enabling detailed error reporting and appropriate HTTP status code mappings.
- The system also defines conversion from API error response enums back to customer errors and vice versa for internal consistency using the `ErrorSwitch` trait [crates/router/src/core/errors/transformers.rs:6-54]() and `From` implementations [crates/router/src/core/errors/transformers.rs:88-100]().

This layered approach promotes separation of concerns, where core system logic deals with rich error variants while external clients consistently see standard API responses.

Sources: [crates/router/src/core/errors/utils.rs:6-113](), [crates/router/src/core/errors/transformers.rs:1-100](), [crates/storage_impl/src/errors.rs:6-99]()

---

## Status Mapping & Response Processing

Payment processing requires converting connector-level statuses and responses into unified internal status types—primarily `AttemptStatus`. This harmonization provides a consistent view over payment lifecycles despite diverse connector behaviors and response formats.

- The system defines a `PaymentResponseRouterData` trait implemented for various router data types. This trait specifies how connector responses map into internal states.
- Response processing components utilize status mapping logic to determine the final `AttemptStatus` such as `Charged`, `Failed`, `AuthenticationPending`, or `SubmissionPending`.
- This mapping is crucial both for synchronous API call responses and asynchronous updates received via webhooks.
- The status mappings also influence subsequent orchestration steps, retries, and webhook response generation.

For comprehensive details on how statuses are mapped and response processing works internally, refer to the child page [Status Mapping & Response Processing](#8.2).

---

## Webhook Processing & Response Tracking

Webhooks enable HyperSwitch to receive asynchronous updates from connectors about payment status changes, refunds, disputes, and other important events. Reliable webhook processing involves:

- Handling incoming HTTP requests and routing them through webhook verification and core processing pipelines.
- Source verification is vital, handled by traits and error types ensuring only legitimate webhook sources are accepted.
- Webhook responses are tracked and mapped into internal domain events.
- Outgoing webhook deliveries to merchant endpoints also have retry logic and dead-letter queuing if delivery fails.

```mermaid
graph TD
    HttpRequest["actix_web::HttpRequest"] --> Wrapper["incoming_webhooks_wrapper<br/>(router/src/core/webhooks/incoming.rs)"]
    Wrapper --> Core["incoming_webhooks_core<br/>(router/src/core/webhooks/incoming.rs)"]
    Core --> IncomingWebhookTrait["IncomingWebhook trait<br/>(hyperswitch_interfaces/src/webhooks.rs)"]
    IncomingWebhookTrait --> WebhookResponseTracker["WebhookResponseTracker<br/>(api_models/src/webhooks.rs)"]
    WebhookResponseTracker --> ApplicationResponse["ApplicationResponse::IncomingWebhookEvent"]
```

This structured approach ensures webhook handling is secure, reliable, and observable, integrating tightly with the payment attempt lifecycle and status mappings.

For a deep dive into webhook mechanics, security verification, event storage, and retry strategies, please see [Webhook Processing](#8.3).

Sources: [crates/router/src/core/webhooks/incoming.rs:70-183](), [crates/hyperswitch_interfaces/src/webhooks.rs:140-160](), [crates/api_models/src/webhooks.rs:10-139]()

---

## Health Checks

HyperSwitch includes robust health check mechanisms to monitor the status of its various components, including databases, Redis, the vault (locker), analytics, and external services like the Unified Connector Service (UCS). These checks are crucial for ensuring system reliability and identifying potential issues proactively.

The `deep_health_check` function [crates/router/src/routes/health.rs:24-42]() orchestrates these checks, calling specialized functions for each component. The `HealthCheckInterface` trait [crates/router/src/core/health_check.rs:17-46]() defines the contract for health checks across different services.

```mermaid
graph TD
    A[deep_health_check<br/>(router/src/routes/health.rs)] --> B{HealthCheckInterface<br/>(router/src/core/health_check.rs)}
    B --> C[health_check_db()]
    B --> D[health_check_redis()]
    B --> E[health_check_locker()]
    B --> F[health_check_outgoing()]
    B --> G[health_check_unified_connector_service()]
    B --> H[health_check_analytics() (if olap)]
    B --> I[health_check_opensearch() (if olap)]
    B --> J[health_check_grpc() (if dynamic_routing)]
    B --> K[health_check_decision_engine() (if dynamic_routing)]

    C --> L[Database Status]
    D --> M[Redis Status]
    E --> N[Locker Status]
    F --> O[Outgoing Request Status]
    G --> P[UCS Status]
    H --> Q[Analytics Status]
    I --> R[OpenSearch Status]
    J --> S[gRPC Services Status]
    K --> T[Decision Engine Status]

    L & M & N & O & P & Q & R & S & T --> U[RouterHealthCheckResponse<br/>(api_models/src/health_check.rs)]
```

Each health check function, such as `health_check_db` [crates/router/src/core/health_check.rs:51-54]() or `health_check_redis` [crates/router/src/core/health_check.rs:56-85](), attempts a basic operation (e.g., read/write for DB/Redis) and returns a `HealthState` [crates/api_models/src/health_check.rs:39-43](). These states are then aggregated into a `RouterHealthCheckResponse` [crates/api_models/src/health_check.rs:3-18]() which provides a comprehensive overview of the system's health. The `drainer` service also implements its own health checks for its specific components [crates/drainer/src/health_check.rs:111-114]().

Sources: [crates/router/src/routes/health.rs:24-185](), [crates/router/src/core/health_check.rs:17-182](), [crates/api_models/src/health_check.rs:3-18, 39-61](), [crates/drainer/src/health_check.rs:111-114]()

---

## Summary of Child Pages

| Child Page | Scope |
|------------|-------|
| **8.1. Error System & Type Hierarchy** | Covers detailed documentation of `ConnectorErrorType`, error prioritization rules, and system health check error handling. Explains how error types interrelate and affect API responses. |
| **8.2. Status Mapping & Response Processing** | Explains the mapping between connector statuses and internal `AttemptStatus`, details on the `PaymentResponseRouterData` trait implementations, and consistency in payment flow state determination. |
| **8.3. Webhook Processing** | Detailed guide on the full webhook lifecycle—handling incoming webhook events, source verification, outgoing webhook deliveries with retry logic, event persistence, and failure handling. |

---

# Sources

- [crates/hyperswitch_domain_models/src/errors/api_error_response.rs:11-116]()
- [crates/storage_impl/src/errors.rs:6-99, 130-177]()
- [crates/router/src/core/errors/utils.rs:6-113]()
- [crates/router/src/core/errors/transformers.rs:1-100]()
- [crates/router/src/core/errors/customers_error_response.rs:3-25]()
- [crates/router/src/core/webhooks/incoming.rs:70-183]()
- [crates/api_models/src/webhooks.rs:10-139]()
- [crates/hyperswitch_interfaces/src/webhooks.rs:140-160]()
- [crates/router/src/compatibility/stripe/errors.rs:8-143]()
- [crates/router/src/routes/health.rs:24-185]()
- [crates/router/src/core/health_check.rs:17-182]()
- [crates/api_models/src/health_check.rs:3-18, 39-61]()
- [crates/drainer/src/health_check.rs:111-114]()

---

