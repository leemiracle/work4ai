<!-- source: DeepWiki mcp.deepwiki.com · repo juspay/hyperswitch · extra page Stripe Compatibility Layer · fetched 2026-11-17 -->

# Stripe Compatibility Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/api_models/src/health_check.rs](crates/api_models/src/health_check.rs)
- [crates/drainer/src/health_check.rs](crates/drainer/src/health_check.rs)
- [crates/hyperswitch_domain_models/src/errors/api_error_response.rs](crates/hyperswitch_domain_models/src/errors/api_error_response.rs)
- [crates/router/src/compatibility/stripe.rs](crates/router/src/compatibility/stripe.rs)
- [crates/router/src/compatibility/stripe/app.rs](crates/router/src/compatibility/stripe/app.rs)
- [crates/router/src/compatibility/stripe/customers.rs](crates/router/src/compatibility/stripe/customers.rs)
- [crates/router/src/compatibility/stripe/customers/types.rs](crates/router/src/compatibility/stripe/customers/types.rs)
- [crates/router/src/compatibility/stripe/errors.rs](crates/router/src/compatibility/stripe/errors.rs)
- [crates/router/src/compatibility/stripe/payment_intents.rs](crates/router/src/compatibility/stripe/payment_intents.rs)
- [crates/router/src/compatibility/stripe/payment_intents/types.rs](crates/router/src/compatibility/stripe/payment_intents/types.rs)
- [crates/router/src/compatibility/stripe/refunds.rs](crates/router/src/compatibility/stripe/refunds.rs)
- [crates/router/src/compatibility/stripe/refunds/types.rs](crates/router/src/compatibility/stripe/refunds/types.rs)
- [crates/router/src/compatibility/stripe/setup_intents.rs](crates/router/src/compatibility/stripe/setup_intents.rs)
- [crates/router/src/compatibility/stripe/setup_intents/types.rs](crates/router/src/compatibility/stripe/setup_intents/types.rs)
- [crates/router/src/compatibility/wrap.rs](crates/router/src/compatibility/wrap.rs)
- [crates/router/src/core/errors/customers_error_response.rs](crates/router/src/core/errors/customers_error_response.rs)
- [crates/router/src/core/errors/transformers.rs](crates/router/src/core/errors/transformers.rs)
- [crates/router/src/core/errors/utils.rs](crates/router/src/core/errors/utils.rs)
- [crates/router/src/core/health_check.rs](crates/router/src/core/health_check.rs)
- [crates/router/src/routes/health.rs](crates/router/src/routes/health.rs)
- [crates/storage_impl/src/errors.rs](crates/storage_impl/src/errors.rs)

</details>



The Stripe Compatibility Layer in HyperSwitch provides an API interface that mimics the Stripe API, allowing developers to integrate with HyperSwitch using familiar Stripe API requests and responses. This layer translates incoming Stripe-formatted requests into HyperSwitch's internal data models and then converts HyperSwitch's responses back into Stripe-compatible formats. This significantly reduces the effort required for merchants already integrated with Stripe to switch to HyperSwitch seamlessly.

This page details the implementation of the Stripe compatibility layer, focusing on the modules in `crates/router/src/compatibility/stripe` and the error translation approach, including the critical `wrap` helper function.

---

## Architecture Overview

The Stripe compatibility layer is implemented within the `crates/router/src/compatibility/stripe` module. It consists of several sub-modules, each focusing on a specific Stripe API resource (e.g., `payment_intents`, `setup_intents`, `customers`, `refunds`, `webhooks`). The generic helper function `compatibility_api_wrap` in the `wrap` module orchestrates consistent processing and error handling across all resource handlers.

### High-Level Request Flow

```mermaid
graph TD
    A["Stripe-formatted Request"]
    B["Actix Web Route Handler (e.g. payment_intents_create)"]
    C["Deserialize Stripe Payload to Stripe Request Type"]
    D["Convert Stripe Request Type to HyperSwitch Internal Request"]
    E["Invoke HyperSwitch Core Logic via compatibility_api_wrap"]
    F["Receive HyperSwitch Core Response"]
    G["Convert Internal Response to Stripe Response Type"]
    H["Serialize Stripe Response Payload"]
    I["Send Stripe-formatted HTTP Response"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
```

This flow is consistent across major Stripe resource handlers like Payment Intents, Setup Intents, Customers, and Refunds, supporting a uniform compatibility interface.

### Mapping Between Stripe API Resources and HyperSwitch Code Entities

```mermaid
flowchart LR
    subgraph "Stripe API Resources"
        PI["PaymentIntents API"]
        SI["SetupIntents API"]
Cust["Customers API"]
Ref["Refunds API"]
WH["Webhooks API"]
    end

    subgraph "Compatibility Layer Modules"
        PI_Mod["compatibility/stripe/payment_intents.rs"]
        SI_Mod["compatibility/stripe/setup_intents.rs"]
Cust_Mod["compatibility/stripe/customers.rs"]
Ref_Mod["compatibility/stripe/refunds.rs"]
Wrap_Mod["compatibility/wrap.rs"]
    end

    subgraph "Core HyperSwitch Modules"
        Core_Payments["core/payments.rs"]
        Core_Refunds["core/refunds.rs"]
        Core_Customers["core/customers.rs"]
        Api_Locking["core/api_locking.rs"]
    end

    PI --> PI_Mod
    SI --> SI_Mod
Cust --> Cust_Mod
Ref --> Ref_Mod
WH --> Wrap_Mod

    PI_Mod --> Wrap_Mod
    SI_Mod --> Wrap_Mod
Cust_Mod --> Wrap_Mod
Ref_Mod --> Wrap_Mod

    PI_Mod --> Core_Payments
    SI_Mod --> Core_Payments
Ref_Mod --> Core_Refunds
Cust_Mod --> Core_Customers

    Wrap_Mod --> Api_Locking
```

This diagram illustrates the layering:
- Stripe API resources map to dedicated compatibility handler modules.
- Each compatibility module converts types and invokes the shared `compatibility_api_wrap`.
- That wrapper handles authentication, locking, logging, and error translation.
- Ultimately, these invoke the core HyperSwitch business logic in `core/payments`, `core/customers`, etc.

Sources:
- [crates/router/src/compatibility/stripe/payment_intents.rs:23-105]()
- [crates/router/src/compatibility/stripe/setup_intents.rs:25-90]()
- [crates/router/src/compatibility/stripe/customers.rs:20-68]()
- [crates/router/src/compatibility/stripe/refunds.rs:16-62]()
- [crates/router/src/compatibility/wrap.rs:19-170]()
- [crates/router/src/compatibility/wrap.rs:26]()

---

## Payment Intents

The `payment_intents` module supports Stripe's Payment Intents API, managing creation, retrieval, confirmation, capture, and cancellation of payment intents.

### Flow and Implementation Highlights

- **Deserialization**: Incoming HTTP form data (`web::Bytes`) is parsed into `types::StripePaymentIntentRequest` using the `serde_qs` config for query string style deserialization. Errors are converted into `StripeErrorCode` for consistent Stripe error responses [crates/router/src/compatibility/stripe/payment_intents.rs:31-37]().

- **Request Conversion**: `StripePaymentIntentRequest` implements `TryFrom` to convert into the internal HyperSwitch `payment_types::PaymentsRequest`, which the core payment engine expects [crates/router/src/compatibility/stripe/payment_intents.rs:50-53]().

- **Payment ID Handling**: Payment ID is generated if missing to ensure idempotency and traceability in the core system [crates/router/src/compatibility/stripe/payment_intents.rs:55-57]().

- **Core Invocation via Wrapper**: The request is passed to `compatibility_api_wrap` with authentication and locking. Inside, it calls `payments::payments_core` with the `Authorize` operation and `Flow::PaymentsCreate` to process the payment intent [crates/router/src/compatibility/stripe/payment_intents.rs:76-82]().

- **Response Handling**: The internal HyperSwitch `PaymentsResponse` is converted into the Stripe-compatible response `types::StripePaymentIntentResponse` via `TryFrom` traits inside the wrapper before JSON serialization [crates/router/src/compatibility/wrap.rs:69-89]().

- **Synchronous Retrieval Support**: The module supports forced sync retrieval (`PSync`) to get updated payment intent state directly from the connector [crates/router/src/compatibility/stripe/payment_intents.rs:115-125]().

Sources:
- [crates/router/src/compatibility/stripe/payment_intents.rs:23-105]()
- [crates/router/src/compatibility/stripe/payment_intents.rs:109-186]()
- [crates/router/src/compatibility/stripe/payment_intents.rs:31-37]()
- [crates/router/src/compatibility/stripe/payment_intents.rs:50-53]()
- [crates/router/src/compatibility/stripe/payment_intents.rs:55-57]()
- [crates/router/src/compatibility/stripe/payment_intents.rs:76-82]()
- [crates/router/src/compatibility/wrap.rs:69-89]()
- [crates/router/src/compatibility/stripe/payment_intents.rs:115-125]()

---

## Setup Intents

The `setup_intents` module provides compatibility with Stripe's Setup Intent API, used for saving payment methods for future payments.

### Flow and Implementation Highlights

- **Deserialization and Conversion**: Requests are deserialized into `types::StripeSetupIntentRequest` then converted into `payment_types::PaymentsRequest` via the `TryFrom` trait [crates/router/src/compatibility/stripe/setup_intents.rs:31-43]().

- **Core Payment Call**: The compatibility wrapper calls `payments::payments_core` with operation `SetupMandate` and flow `PaymentsCreate` to create a setup intent [crates/router/src/compatibility/stripe/setup_intents.rs:63-75]().

- **Retrieve and Update Support**: Supports retrieval with forced sync (`PaymentsRetrieveForceSync`) and updates for setup intents, wrapping the core payment system similarly [crates/router/src/compatibility/stripe/setup_intents.rs:95-172](), [crates/router/src/compatibility/stripe/setup_intents.rs:175-246]().

- **Response Translation**: Internal core responses convert to `types::StripeSetupIntentResponse` before being serialized and returned to clients [crates/router/src/compatibility/wrap.rs:69-89]().

Sources:
- [crates/router/src/compatibility/stripe/setup_intents.rs:25-90]()
- [crates/router/src/compatibility/stripe/setup_intents.rs:95-172]()
- [crates/router/src/compatibility/stripe/setup_intents.rs:31-37]()
- [crates/router/src/compatibility/stripe/setup_intents.rs:39-43]()
- [crates/router/src/compatibility/stripe/setup_intents.rs:63-75]()
- [crates/router/src/compatibility/stripe/setup_intents.rs:175-246]()
- [crates/router/src/compatibility/wrap.rs:69-89]()

---

## Customers

The `customers` module maps the Stripe Customers API operations such as create, retrieve, update, and delete.

### Flow and Implementation Highlights

- **Deserialization and Conversion**: Incoming requests like `CreateCustomerRequest` and `CustomerUpdateRequest` are parsed and converted to HyperSwitch's internal `customer_types::CustomerRequest` structures [crates/router/src/compatibility/stripe/customers.rs:27-34, 121-130]().

- **Core CRUD Operations**: The compatibility layer calls core customer handling functions: `customers::create_customer`, `customers::retrieve_customer`, `customers::update_customer`, and `customers::delete_customer` [crates/router/src/compatibility/stripe/customers.rs:53-59, 96-101, 152-157, 194-199]().

- **Authentication and Locking**: Employs `ApiKeyAuth` for authentication with `LockAction::NotApplicable` since these operations typically do not require locking [crates/router/src/compatibility/stripe/customers.rs:65]().

- **Response Transformation**: Converts internal responses (`api::CustomerResponse`) into Stripe-compatible response objects like `types::CreateCustomerResponse` before sending back [crates/router/src/compatibility/wrap.rs:69-89]().

Sources:
- [crates/router/src/compatibility/stripe/customers.rs:20-68]()
- [crates/router/src/compatibility/stripe/customers.rs:71-110]()
- [crates/router/src/compatibility/stripe/customers.rs:113-166]()
- [crates/router/src/compatibility/stripe/customers.rs:169-208]()
- [crates/router/src/compatibility/stripe/customers/types.rs:125-174]()
- [crates/router/src/compatibility/stripe/customers.rs:27-32]()
- [crates/router/src/compatibility/stripe/customers.rs:121-126]()
- [crates/router/src/compatibility/stripe/customers.rs:34]()
- [crates/router/src/compatibility/stripe/customers.rs:129]()
- [crates/router/src/compatibility/stripe/customers.rs:53-59]()
- [crates/router/src/compatibility/stripe/customers.rs:96-101]()
- [crates/router/src/compatibility/stripe/customers.rs:152-157]()
- [crates/router/src/compatibility/stripe/customers.rs:194-199]()
- [crates/router/src/compatibility/stripe/customers.rs:65]()
- [crates/router/src/compatibility/wrap.rs:69-89]()

---

## Refunds

The `refunds` module supports Stripe-style refund creation, retrieval, and updates.

### Flow and Implementation Highlights

- **Refund Creation**: Incoming Stripe refunds (`types::StripeCreateRefundRequest`) are deserialized and converted into internal `refund_types::RefundRequest`. The core refund creation logic `refunds::refund_create_core` is called via the compatibility wrapper [crates/router/src/compatibility/stripe/refunds.rs:22-34,53]().

- **Refund Retrieval**: Supports retrieval with optional forced sync, selecting flow variants (`RefundsRetrieve` or `RefundsRetrieveForceSync`). Uses internal refund retrieval core function [crates/router/src/compatibility/stripe/refunds.rs:78-81,105]().

- **Refund Updates**: Metadata updates on refunds are handled by deserializing into `refund_types::RefundUpdateRequest` and calling `refunds::refund_update_core` [crates/router/src/compatibility/stripe/refunds.rs:169-171,189]().

- **Response Wrapping**: The compatibility wrapper converts internal refund results to `types::StripeRefundResponse` and serializes them to JSON for HTTP delivery [crates/router/src/compatibility/wrap.rs:69-89]().

Sources:
- [crates/router/src/compatibility/stripe/refunds.rs:16-62]()
- [crates/router/src/compatibility/stripe/refunds.rs:64-115]()
- [crates/router/src/compatibility/stripe/refunds.rs:117-161]()
- [crates/router/src/compatibility/stripe/refunds.rs:163-198]()
- [crates/router/src/compatibility/stripe/refunds/types.rs]()
- [crates/router/src/compatibility/stripe/refunds.rs:22-34]()
- [crates/router/src/compatibility/stripe/refunds.rs:53]()
- [crates/router/src/compatibility/wrap.rs:69-89]()
- [crates/router/src/compatibility/stripe/refunds.rs:78-81]()
- [crates/router/src/compatibility/stripe/refunds.rs:105]()
- [crates/router/src/compatibility/stripe/refunds.rs:169-171]()
- [crates/router/src/compatibility/stripe/refunds.rs:189]()

---

## Webhooks

Webhook handling is routed through the compatibility module with generic support for incoming Stripe webhook events.

- The `compatibility_api_wrap` detects incoming webhook event types and facilitates their processing.
- Webhook endpoints are registered under `/webhooks` scope in `app.rs`.
- The system handles signature verification, event deserialization, and forwarding to internal event-processing logic.
- Aside from the webhook-specific code invoking `wrap`, no further detail is provided in the snippets.

Sources:
- [crates/router/src/compatibility/wrap.rs:59-62]()
- [crates/router/src/compatibility/stripe/app.rs:104-118]()

---

## Error Translation

Robust error translation ensures adherence to Stripe API conventions for error reporting while reusing HyperSwitch's internal error handling.

### Design Summary

- Internal errors such as storage-layer errors (`StorageError`), API errors (`ApiErrorResponse`), and Connector errors are wrapped and mapped into a common Stripe-compatible error enum, `StripeErrorCode`.
- The `ErrorSwitch` trait implementations enable chaining error translations from internal error types to generic `ApiErrorResponse` and finally to `StripeErrorCode`.
- This enables returning well-formed and semantically consistent Stripe error responses including HTTP status codes and structured JSON error bodies.
- Common error types like "Not Found", "Invalid Request", "Authentication Failed" are mapped to Stripe-specific error codes for compatibility.

### Error Translation Workflow

```mermaid
graph TD
    A["Internal HyperSwitch Error (e.g. StorageError, ConnectorError)"]
    B["ErrorSwitch Trait Transforms"]
    C["Generic ApiErrorResponse (standardized API error)"]
    D["StripeErrorCode Enum (Stripe-compatible error)"]
    E["HTTP Response with Stripe-style Error Payload"]

    A --> B
    B --> C
    C --> D
    D --> E
```

Important implementation files include `compatibility/stripe/errors.rs` and supporting error transformers in the core.

The `StripeErrorCode` enum [crates/router/src/compatibility/stripe/errors.rs:6-142]() defines specific Stripe-compatible error codes and messages. For example, `StripeErrorCode::Unauthorized` maps to `StripeErrorType::InvalidRequestError` with code "IR_01" and message "Invalid API Key provided" [crates/router/src/compatibility/stripe/errors.rs:15-19](). Similarly, `StripeErrorCode::RefundNotFound` maps to `StripeErrorType::InvalidRequestError` with code "resource_missing" [crates/router/src/compatibility/stripe/errors.rs:87-88]().

The `StorageErrorExt` trait [crates/router/src/core/errors/utils.rs:6-12]() provides methods to convert `StorageError` into appropriate API error responses. For instance, `to_not_found_response` [crates/router/src/core/errors/utils.rs:18-23]() handles `StorageError::ValueNotFound` by changing the error context to a `CustomersErrorResponse::CustomerNotFound` or `ApiErrorResponse::CustomerNotFound`.

The `ConnectorErrorExt` trait [crates/router/src/core/errors/utils.rs:85-113]() handles errors originating from connectors, mapping them to `ApiErrorResponse` variants like `RefundFailed` [crates/router/src/core/errors/utils.rs:116-132]() or `PaymentAuthorizationFailed`.

The `ErrorSwitch` trait [crates/router/src/core/errors/transformers.rs:6-64]() is crucial for converting between different internal error types and the `ApiErrorResponse` or `CustomersErrorResponse`. This allows for a flexible and extensible error handling mechanism that can be adapted to various external API specifications.

Sources:
- [crates/router/src/compatibility/stripe/errors.rs:6-142]()
- [crates/router/src/core/errors/utils.rs:13-161]()
- [crates/router/src/core/errors/transformers.rs:6-64]()
- [crates/hyperswitch_domain_models/src/errors/api_error_response.rs:29]()
- [crates/router/src/compatibility/stripe/errors.rs:88]()
- [crates/router/src/compatibility/stripe/errors.rs:15-19]()
- [crates/router/src/compatibility/stripe/errors.rs:87-88]()
- [crates/router/src/core/errors/utils.rs:6-12]()
- [crates/router/src/core/errors/utils.rs:18-23]()
- [crates/router/src/core/errors/utils.rs:85-113]()
- [crates/router/src/core/errors/utils.rs:116-132]()
- [crates/router/src/core/errors/transformers.rs:6-64]()

---

## The `wrap` Helper Function

The `compatibility_api_wrap` function, defined in `crates/router/src/compatibility/wrap.rs`, is central to the Stripe compatibility implementation. It encapsulates common patterns for endpoint handling.

### Responsibilities and Workflow

- **Authentication**: Applies the provided authentication helper trait to verify and extract session data.
- **Request Logging**: Logs method, URL path, and inbound payload on request start.
- **Core Logic Invocation**: Calls the passed closure containing business logic with authenticated session and request data.
- **Error Handling**: Applies `ErrorSwitch` to convert internal errors to Stripe-compatible error codes.
- **Response Transformation**: Attempts to convert internal core response types into Stripe-compatible outputs via `TryFrom`.
- **Response Serialization**: Serializes the Stripe-compatible response to JSON for Actix HTTP responses.
- **Support for Multiple Response Types**: Supports JSON, plaintext, file data, various HTML forms, redirects, and generic link forms.
- **Locking Integration**: Integrates API locking with `api_locking::LockAction` to prevent race conditions if applicable.

### Internal Steps in `compatibility_api_wrap`

```mermaid
sequenceDiagram
    participant Req as HTTP Request
    participant Wrap as compatibility_api_wrap
    participant Auth as AuthenticateAndFetch
    participant Core as Core Business Logic
    participant Logger as Logger
    participant Converter as TryFrom (Response Translation)

    Req->>Wrap: Receives HTTP request and payload
    Wrap->>Logger: Log request metadata and payload
    Wrap->>Auth: Authenticate and get session state
    Auth-->>Wrap: Return session state or auth error
    Wrap->>Core: Execute core logic closure with session and request
    Core-->>Wrap: Return internal API response or error
    Wrap->>Logger: Log response or error
    alt Success Response
        Wrap->>Converter: Convert internal response to Stripe response
        Converter-->>Wrap: Stripe-formatted response or conversion error
        Wrap->>Req: Send JSON response with Stripe payload
    else Error Response
        Wrap->>Converter: Convert error to Stripe error response
        Wrap->>Req: Send Stripe error HTTP response
    end
```

This abstraction minimizes repetitive code across resource modules, ensuring consistent error handling, logging, authentication, and response serialization.

Sources:
- [crates/router/src/compatibility/wrap.rs:19-170]()
- [crates/router/src/compatibility/wrap.rs:26]()
- [crates/router/src/compatibility/wrap.rs:44-45]()
- [crates/router/src/compatibility/wrap.rs:29]()
- [crates/router/src/compatibility/wrap.rs:31]()
- [crates/router/src/compatibility/wrap.rs:69-90]()
- [crates/router/src/compatibility/wrap.rs:113]()
- [crates/router/src/compatibility/wrap.rs:115]()
- [crates/router/src/compatibility/wrap.rs:130-140]()
- [crates/router/src/compatibility/wrap.rs:118-128]()
- [crates/router/src/compatibility/wrap.rs:143-154]()

---

This completes the detailed technical documentation of the Stripe Compatibility Layer in HyperSwitch. The design ensures clear separation of concerns, enabling reuse of HyperSwitch core payment logic while providing a Stripe-compatible API interface with comprehensive error handling, type conversion, and lifecycle management for key Stripe API resources.

---

