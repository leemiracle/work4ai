<!-- source: DeepWiki mcp.deepwiki.com · repo saleor/saleor · page 2 GraphQL API · fetched 2026-11-17 -->

# GraphQL API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [saleor/core/auth_backend.py](saleor/core/auth_backend.py)
- [saleor/core/jwt.py](saleor/core/jwt.py)
- [saleor/core/jwt_manager.py](saleor/core/jwt_manager.py)
- [saleor/core/middleware.py](saleor/core/middleware.py)
- [saleor/core/tests/test_auth_backend_default_header.py](saleor/core/tests/test_auth_backend_default_header.py)
- [saleor/core/tests/test_auth_backend_saleor_header.py](saleor/core/tests/test_auth_backend_saleor_header.py)
- [saleor/core/tests/test_jwt.py](saleor/core/tests/test_jwt.py)
- [saleor/core/tests/test_jwt_manager.py](saleor/core/tests/test_jwt_manager.py)
- [saleor/core/tests/test_middleware.py](saleor/core/tests/test_middleware.py)
- [saleor/graphql/account/mutations/base.py](saleor/graphql/account/mutations/base.py)
- [saleor/graphql/api.py](saleor/graphql/api.py)
- [saleor/graphql/core/enums.py](saleor/graphql/core/enums.py)
- [saleor/graphql/core/mutations.py](saleor/graphql/core/mutations.py)
- [saleor/graphql/core/types/__init__.py](saleor/graphql/core/types/__init__.py)
- [saleor/graphql/core/types/common.py](saleor/graphql/core/types/common.py)
- [saleor/graphql/core/utils/error_codes.py](saleor/graphql/core/utils/error_codes.py)
- [saleor/graphql/decorators.py](saleor/graphql/decorators.py)
- [saleor/graphql/middleware.py](saleor/graphql/middleware.py)
- [saleor/graphql/plugins/dataloaders.py](saleor/graphql/plugins/dataloaders.py)
- [saleor/graphql/product/mutations/attributes.py](saleor/graphql/product/mutations/attributes.py)
- [saleor/graphql/shop/mutations/__init__.py](saleor/graphql/shop/mutations/__init__.py)
- [saleor/graphql/shop/schema.py](saleor/graphql/shop/schema.py)
- [saleor/graphql/tests/test_context.py](saleor/graphql/tests/test_context.py)
- [saleor/graphql/views.py](saleor/graphql/views.py)
- [saleor/settings.py](saleor/settings.py)
- [saleor/site/error_codes.py](saleor/site/error_codes.py)
- [saleor/tests/settings.py](saleor/tests/settings.py)
- [saleor/warehouse/error_codes.py](saleor/warehouse/error_codes.py)
- [templates/graphql/playground.html](templates/graphql/playground.html)

</details>



Saleor is a GraphQL-native e-commerce platform. Its API is the primary interface for all client applications, including the Saleor Dashboard and storefronts. The API provides a unified, type-safe interface for managing products, orders, customers, and all other e-commerce operations.

For information about specific business domains like checkout processing, see [Checkout and Order Processing](#4). For details about data models, see [Data Models](#3).

## Architecture Overview

The API is built using `graphene` and a custom `GraphQLView` [saleor/graphql/views.py:85-128]() that handles incoming requests. The schema is composed by merging queries and mutations from various domain-specific modules into a single `Query` and `Mutation` class [saleor/graphql/api.py:92-145]().

```mermaid
graph TD
    Client["Client Applications"]
    View["GraphQLView"]
    Schema["GraphQL Schema"]
    
    subgraph "Schema Composition (api.py)"
        Mutation["class Mutation"]
        Query["class Query"]
        Subscription["class Subscription"]
    end
    
    subgraph "Domain Modules"
        Product["ProductQueries/Mutations"]
        Order["OrderQueries/Mutations"]
        Checkout["CheckoutQueries/Mutations"]
        Account["AccountQueries/Mutations"]
    end
    
    Client -->|"POST /graphql/"| View
    View --> Schema
    Schema --> Mutation
    Schema --> Query
    Mutation --> Product
    Mutation --> Order
    Mutation --> Checkout
    Mutation --> Account
    Query --> Product
    Query --> Order
```

**Sources:** [saleor/graphql/api.py:92-145](), [saleor/graphql/views.py:85-128]()

## Request Processing Pipeline

The `GraphQLView` orchestrates the request lifecycle, including parsing, authentication, validation, and execution.

1.  **Parsing:** The view parses the request body, supporting both single queries and batching [saleor/graphql/views.py:172-218]().
2.  **Authentication:** The request context is populated with the user or app using JWT or header-based authentication [saleor/graphql/context.py:100-150]().
3.  **Validation:** Queries are validated against the schema and checked for complexity using query cost validation [saleor/graphql/views.py:353-382]().
4.  **Execution:** The query is executed, and field-level usage is recorded for monitoring [saleor/graphql/api.py:59-90]().

**Sources:** [saleor/graphql/views.py:172-218](), [saleor/graphql/api.py:59-90](), [saleor/graphql/views.py:353-382]()

## Authentication and Authorization

Saleor uses a multi-layered authentication system. Requesters can be `User` (customers/staff) or `App` instances [saleor/core/middleware.py:13]().

### Authentication Methods
*   **JWT Tokens:** Used for user authentication. Tokens are signed using a `JWTManager` [saleor/core/jwt.py:69-72]().
*   **Bearer Tokens:** Used for App-to-App or Dashboard-to-API communication.
*   **Refresh Tokens:** Managed via HTTP-only cookies for security [saleor/core/middleware.py:18-41]().

### Permissions
Authorization is enforced using decorators like `permission_required` and metadata in mutation classes [saleor/graphql/core/mutations.py:195-203](). Mutations define required permissions in their `Meta` class, which are automatically validated before execution [saleor/graphql/core/mutations.py:143-160]().

**Sources:** [saleor/core/jwt.py:69-72](), [saleor/core/middleware.py:18-41](), [saleor/graphql/core/mutations.py:143-160]()

## Error Handling Pattern

Saleor uses a structured error handling pattern. Instead of relying solely on top-level GraphQL errors, mutations return a list of domain-specific error objects.

```mermaid
graph TD
    Mutation["Mutation Execution"]
    ValError["ValidationError (Django)"]
    Conv["validation_error_to_error_type"]
    Response["Mutation Response"]
    
    Mutation -->|"Raises"| ValError
    ValError --> Conv
    Conv -->|"Populates"| Response
    
    subgraph "Error Object (common.py)"
        Field["field: String"]
        Message["message: String"]
        Code["code: Enum"]
    end
    
    Response --> Error
```

Common error types include `AccountError`, `ProductError`, and `OrderError`, all inheriting from a base `Error` type [saleor/graphql/core/types/common.py:156-220]().

**Sources:** [saleor/graphql/core/mutations.py:87-118](), [saleor/graphql/core/types/common.py:156-220]()

## Core Infrastructure Details

For deep technical details on the underlying GraphQL mechanics, see the child pages:

*   [GraphQL Infrastructure](#2.6) — Detailed look at query cost validation, `WhereInput` filtering logic, pagination, and the `Dataloader` pattern used for performance.
*   [Product and Attribute API](#2.1) — Catalog management including complex attribute systems and media handling.
*   [Order API](#2.2) — The state machine and lifecycle management for orders and fulfillments.
*   [Checkout API](#2.3) — The high-performance checkout flow and cart management.
*   [Account API](#2.4) — Authentication, staff management, and OpenID Connect (OIDC) integration.
*   [Payment API](#2.5) — The `TransactionItem` architecture and payment gateway abstraction.
*   [Discount and Promotion API](#2.7) — Rule-based promotions and catalogue predicates.
*   [Shipping, Tax, and Translation API](#2.8) — Logistics, tax calculation plugins, and multi-language support.

**Sources:** [saleor/graphql/api.py:21-53](), [saleor/graphql/core/types/common.py:9-27]()

---

