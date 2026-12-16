<!-- source: DeepWiki mcp.deepwiki.com · repo spree/spree · page 2 API Layer · fetched 2026-11-17 -->

# API Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api-reference/admin.yaml](docs/api-reference/admin.yaml)
- [docs/api-reference/store-api/rate-limitting.mdx](docs/api-reference/store-api/rate-limitting.mdx)
- [docs/api-reference/store.yaml](docs/api-reference/store.yaml)
- [docs/developer/customization/permissions.mdx](docs/developer/customization/permissions.mdx)
- [packages/admin-sdk/src/admin-client.ts](packages/admin-sdk/src/admin-client.ts)
- [packages/admin-sdk/src/params.ts](packages/admin-sdk/src/params.ts)
- [packages/admin-sdk/src/types/generated/index.ts](packages/admin-sdk/src/types/generated/index.ts)
- [packages/admin-sdk/src/types/index.ts](packages/admin-sdk/src/types/index.ts)
- [packages/dashboard/src/locales/ar.json](packages/dashboard/src/locales/ar.json)
- [packages/dashboard/src/locales/de.json](packages/dashboard/src/locales/de.json)
- [packages/dashboard/src/locales/en.json](packages/dashboard/src/locales/en.json)
- [packages/dashboard/src/locales/es.json](packages/dashboard/src/locales/es.json)
- [packages/dashboard/src/locales/fr.json](packages/dashboard/src/locales/fr.json)
- [packages/dashboard/src/locales/pl.json](packages/dashboard/src/locales/pl.json)
- [packages/dashboard/src/locales/zh-CN.json](packages/dashboard/src/locales/zh-CN.json)
- [spree/api/app/controllers/concerns/spree/api/v3/api_key_authentication.rb](spree/api/app/controllers/concerns/spree/api/v3/api_key_authentication.rb)
- [spree/api/app/controllers/concerns/spree/api/v3/channel_resolution.rb](spree/api/app/controllers/concerns/spree/api/v3/channel_resolution.rb)
- [spree/api/app/controllers/concerns/spree/api/v3/rate_limit_headers.rb](spree/api/app/controllers/concerns/spree/api/v3/rate_limit_headers.rb)
- [spree/api/app/controllers/concerns/spree/api/v3/security_headers.rb](spree/api/app/controllers/concerns/spree/api/v3/security_headers.rb)
- [spree/api/app/controllers/spree/api/v3/base_controller.rb](spree/api/app/controllers/spree/api/v3/base_controller.rb)
- [spree/api/app/controllers/spree/api/v3/store/auth_controller.rb](spree/api/app/controllers/spree/api/v3/store/auth_controller.rb)
- [spree/api/app/controllers/spree/api/v3/store/base_controller.rb](spree/api/app/controllers/spree/api/v3/store/base_controller.rb)
- [spree/api/app/controllers/spree/api/v3/store/resource_controller.rb](spree/api/app/controllers/spree/api/v3/store/resource_controller.rb)
- [spree/api/config/routes.rb](spree/api/config/routes.rb)
- [spree/api/lib/spree/api/dependencies.rb](spree/api/lib/spree/api/dependencies.rb)
- [spree/api/spec/controllers/concerns/spree/api/v3/admin_authentication_spec.rb](spree/api/spec/controllers/concerns/spree/api/v3/admin_authentication_spec.rb)
- [spree/api/spec/controllers/concerns/spree/api/v3/channel_resolution_spec.rb](spree/api/spec/controllers/concerns/spree/api/v3/channel_resolution_spec.rb)
- [spree/api/spec/controllers/concerns/spree/api/v3/rate_limiting_spec.rb](spree/api/spec/controllers/concerns/spree/api/v3/rate_limiting_spec.rb)
- [spree/api/spec/controllers/concerns/spree/api/v3/security_headers_spec.rb](spree/api/spec/controllers/concerns/spree/api/v3/security_headers_spec.rb)
- [spree/api/spec/requests/spree/api/v3/deleted_store_api_keys_spec.rb](spree/api/spec/requests/spree/api/v3/deleted_store_api_keys_spec.rb)
- [spree/core/config/locales/en.yml](spree/core/config/locales/en.yml)

</details>



The API Layer provides a comprehensive suite of high-performance, version 3 interfaces for interacting with Spree Commerce. Designed around an API-first and headless architecture, Spree separates customer-facing storefront operations, administrative controls, and multi-vendor seller management into distinct, dedicated API surfaces backed by shared controller infrastructure, comprehensive OpenAPI specifications, and type-safe TypeScript SDKs.

For detailed documentation on each specific surface, refer to the child pages:
- [Storefront API](#2.1) — Customer API v3 (`/api/v3/store`), catalogs, carts, checkout, and legacy v2.
- [Admin API](#2.2) — Administrative API v3 (`/api/v3/admin`), resource controllers, Ransack filters, and reporting.
- [Seller API](#2.3) — Vendor-facing API v3 (`/api/v3/seller`), listings, fulfillments, and permissions.
- [TypeScript SDKs](#2.4) — Client libraries (`@spree/sdk`, `@spree/admin-sdk`, `@spree/seller-sdk`, `@spree/sdk-core`).
- [Authentication and Authorization](#2.5) — JWT auth, cookies, API keys, scopes, and CanCanCan permissions.

---

## 1. API Surfaces Architecture

Spree v3 organizes its endpoints into three primary namespaces under `spree_api`, each optimized for a distinct actor in the commerce ecosystem.

```mermaid
graph TD
    subgraph "API Surfaces v3"
        Store["Store API v3 (/api/v3/store)"]
        Admin["Admin API v3 (/api/v3/admin)"]
        Seller["Seller API v3 (/api/v3/seller)"]
    end

    subgraph "Routing and Controllers"
        StoreRoutes["spree/api/config/routes.rb"]
        BaseController["Spree::Api::V3::BaseController"]
    end

    Store --> StoreRoutes
    Admin --> StoreRoutes
    Seller --> StoreRoutes
    StoreRoutes --> BaseController
```
Sources: [spree/api/config/routes.rb:1-143]()

- **Store API v3**: Tailored for shoppers and frontend applications, handling product browsing, disjunctive faceting, cart management, checkout execution, and customer self-service [spree/api/config/routes.rb:5-125]().
- **Admin API v3**: Powers the React admin dashboard and server-to-server operations, offering robust resource controllers, bulk imports/exports, reporting metrics, and custom field handling.
- **Seller API v3**: Enables multi-vendor workflows, allowing external sellers to manage their own catalogs, digital assets, fulfillment methods, and orders.

For deep dives into each API, see [Storefront API](#2.1), [Admin API](#2.2), and [Seller API](#2.3).

---

## 2. Shared Controller Infrastructure & OpenAPI Specs

All v3 API endpoints inherit from a unified controller foundation within `spree_api`. This infrastructure standardizes error handling, request parameter transformations, rate limiting, channel/market resolution, and security headers.

- **OpenAPI Specifications**: Automated specs are maintained under `docs/api-reference/` for both store and admin surfaces, defining request bodies, headers, and consistent JSON error formats [docs/api-reference/admin.yaml:1-40](), [docs/api-reference/store.yaml:1-40]().
- **Error Consistency**: Errors adhere to a strict structure containing error codes, messages, and validation details [docs/api-reference/admin.yaml:28-39]().

Sources: [docs/api-reference/admin.yaml:1-40](), [docs/api-reference/store.yaml:1-40]()

---

## 3. TypeScript SDKs Ecosystem

To ensure end-to-end type safety when interacting with Spree APIs, the monorepo provides a modular suite of TypeScript packages under `packages/`.

```mermaid
graph LR
    subgraph "TypeScript SDK Packages"
        Core["@spree/sdk-core"]
        StoreSDK["@spree/sdk"]
        AdminSDK["@spree/admin-sdk"]
        SellerSDK["@spree/seller-sdk"]
    end

    subgraph "API Endpoints"
        StoreV3["/api/v3/store"]
        AdminV3["/api/v3/admin"]
        SellerV3["/api/v3/seller"]
    end

    StoreSDK --> StoreV3
    AdminSDK --> AdminV3
    SellerSDK --> SellerV3
    StoreSDK --> Core
    AdminSDK --> Core
    SellerSDK --> Core
```
Sources: [packages/admin-sdk/src/admin-client.ts:1-25]()

- **`@spree/sdk-core`**: Provides shared utilities, list parameters transformation, pagination metadata, and preference schemas [packages/admin-sdk/src/params.ts:1-15]().
- **`@spree/sdk` & `@spree/admin-sdk`**: Offer tailored client constructors, generated filter/sort types, and helper methods for authentication, carts, and resource querying [packages/admin-sdk/src/admin-client.ts:1-50]().

For implementation details, code samples, and type extension mechanisms, see [TypeScript SDKs](#2.4).

---

## 4. Authentication and Authorization

Spree supports hybrid authentication strategies tailored to the actor type and security requirements:

- **Customers**: Authenticate via email/password or third-party providers (e.g., Auth0, Okta, Firebase) against `/api/v3/store/auth/login`, receiving JWT access tokens and secure HttpOnly refresh tokens [docs/api-reference/store.yaml:43-110]().
- **Administrators**: Authenticate via secret API keys (`x-spree-api-key` header) or admin user sessions with scoped RBAC and CanCanCan authorization rules [docs/api-reference/admin.yaml:12-27]().

For full details on token rotation, OAuth discovery, scoping, and staff permissions, see [Authentication and Authorization](#2.5).

---

