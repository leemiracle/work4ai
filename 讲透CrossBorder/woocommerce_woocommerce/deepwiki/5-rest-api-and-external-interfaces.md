<!-- source: DeepWiki mcp.deepwiki.com · repo woocommerce/woocommerce · page 5 REST API and External Interfaces · fetched 2026-11-17 -->

# REST API and External Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/js/data/changelog/fix-plugin-install-permission-error-message](packages/js/data/changelog/fix-plugin-install-permission-error-message)
- [plugins/woocommerce/bin/composer/phpunit/composer.json](plugins/woocommerce/bin/composer/phpunit/composer.json)
- [plugins/woocommerce/changelog/remove-products-catalog-api](plugins/woocommerce/changelog/remove-products-catalog-api)
- [plugins/woocommerce/client/admin/client/core-profiler/pages/Plugins/components/plugin-error-banner/PluginErrorBanner.tsx](plugins/woocommerce/client/admin/client/core-profiler/pages/Plugins/components/plugin-error-banner/PluginErrorBanner.tsx)
- [plugins/woocommerce/client/admin/client/core-profiler/pages/Plugins/components/plugin-error-banner/test/index.tsx](plugins/woocommerce/client/admin/client/core-profiler/pages/Plugins/components/plugin-error-banner/test/index.tsx)
- [plugins/woocommerce/includes/admin/class-wc-admin-api-keys.php](plugins/woocommerce/includes/admin/class-wc-admin-api-keys.php)
- [plugins/woocommerce/includes/admin/class-wc-admin-notices.php](plugins/woocommerce/includes/admin/class-wc-admin-notices.php)
- [plugins/woocommerce/includes/admin/class-wc-admin-webhooks-table-list.php](plugins/woocommerce/includes/admin/class-wc-admin-webhooks-table-list.php)
- [plugins/woocommerce/includes/admin/class-wc-admin-webhooks.php](plugins/woocommerce/includes/admin/class-wc-admin-webhooks.php)
- [plugins/woocommerce/includes/admin/settings/class-wc-settings-advanced.php](plugins/woocommerce/includes/admin/settings/class-wc-settings-advanced.php)
- [plugins/woocommerce/includes/admin/settings/views/html-keys-edit.php](plugins/woocommerce/includes/admin/settings/views/html-keys-edit.php)
- [plugins/woocommerce/includes/admin/settings/views/html-webhooks-edit.php](plugins/woocommerce/includes/admin/settings/views/html-webhooks-edit.php)
- [plugins/woocommerce/includes/admin/views/html-notice-legacy-shipping.php](plugins/woocommerce/includes/admin/views/html-notice-legacy-shipping.php)
- [plugins/woocommerce/includes/class-wc-autoloader.php](plugins/woocommerce/includes/class-wc-autoloader.php)
- [plugins/woocommerce/includes/class-wc-webhook.php](plugins/woocommerce/includes/class-wc-webhook.php)
- [plugins/woocommerce/includes/data-stores/class-wc-webhook-data-store.php](plugins/woocommerce/includes/data-stores/class-wc-webhook-data-store.php)
- [plugins/woocommerce/includes/rest-api/Controllers/Version4/class-wc-rest-v4-controller.php](plugins/woocommerce/includes/rest-api/Controllers/Version4/class-wc-rest-v4-controller.php)
- [plugins/woocommerce/includes/rest-api/Server.php](plugins/woocommerce/includes/rest-api/Server.php)
- [plugins/woocommerce/includes/wc-rest-functions.php](plugins/woocommerce/includes/wc-rest-functions.php)
- [plugins/woocommerce/includes/wc-webhook-functions.php](plugins/woocommerce/includes/wc-webhook-functions.php)
- [plugins/woocommerce/src/Admin/API/AI/Middleware.php](plugins/woocommerce/src/Admin/API/AI/Middleware.php)
- [plugins/woocommerce/src/Admin/API/AI/Patterns.php](plugins/woocommerce/src/Admin/API/AI/Patterns.php)
- [plugins/woocommerce/src/Admin/API/AI/Product.php](plugins/woocommerce/src/Admin/API/AI/Product.php)
- [plugins/woocommerce/src/Admin/API/AI/StoreTitle.php](plugins/woocommerce/src/Admin/API/AI/StoreTitle.php)
- [plugins/woocommerce/src/Admin/API/Init.php](plugins/woocommerce/src/Admin/API/Init.php)
- [plugins/woocommerce/src/Admin/API/Marketing.php](plugins/woocommerce/src/Admin/API/Marketing.php)
- [plugins/woocommerce/src/Admin/API/MarketingCampaignTypes.php](plugins/woocommerce/src/Admin/API/MarketingCampaignTypes.php)
- [plugins/woocommerce/src/Admin/API/MarketingCampaigns.php](plugins/woocommerce/src/Admin/API/MarketingCampaigns.php)
- [plugins/woocommerce/src/Admin/API/MarketingChannels.php](plugins/woocommerce/src/Admin/API/MarketingChannels.php)
- [plugins/woocommerce/src/Admin/API/MarketingOverview.php](plugins/woocommerce/src/Admin/API/MarketingOverview.php)
- [plugins/woocommerce/src/Admin/API/MarketingRecommendations.php](plugins/woocommerce/src/Admin/API/MarketingRecommendations.php)
- [plugins/woocommerce/src/Admin/API/PaymentGatewaySuggestions.php](plugins/woocommerce/src/Admin/API/PaymentGatewaySuggestions.php)
- [plugins/woocommerce/src/Admin/Marketing/InstalledExtensions.php](plugins/woocommerce/src/Admin/Marketing/InstalledExtensions.php)
- [plugins/woocommerce/src/Admin/Marketing/MarketingCampaign.php](plugins/woocommerce/src/Admin/Marketing/MarketingCampaign.php)
- [plugins/woocommerce/src/Admin/Marketing/MarketingCampaignType.php](plugins/woocommerce/src/Admin/Marketing/MarketingCampaignType.php)
- [plugins/woocommerce/src/Admin/Marketing/MarketingChannelInterface.php](plugins/woocommerce/src/Admin/Marketing/MarketingChannelInterface.php)
- [plugins/woocommerce/src/Admin/Marketing/MarketingChannels.php](plugins/woocommerce/src/Admin/Marketing/MarketingChannels.php)
- [plugins/woocommerce/src/Admin/Marketing/Price.php](plugins/woocommerce/src/Admin/Marketing/Price.php)
- [plugins/woocommerce/src/Admin/PageController.php](plugins/woocommerce/src/Admin/PageController.php)
- [plugins/woocommerce/src/Internal/Admin/Marketing.php](plugins/woocommerce/src/Internal/Admin/Marketing.php)
- [plugins/woocommerce/src/Internal/Admin/Marketing/MarketingSpecs.php](plugins/woocommerce/src/Internal/Admin/Marketing/MarketingSpecs.php)
- [plugins/woocommerce/src/Internal/Utilities/LegacyRestApiStub.php](plugins/woocommerce/src/Internal/Utilities/LegacyRestApiStub.php)
- [plugins/woocommerce/src/Internal/Utilities/WebhookUtil.php](plugins/woocommerce/src/Internal/Utilities/WebhookUtil.php)
- [plugins/woocommerce/src/StoreApi/Routes/V1/AI/Middleware.php](plugins/woocommerce/src/StoreApi/Routes/V1/AI/Middleware.php)
- [plugins/woocommerce/src/StoreApi/Routes/V1/AI/Products.php](plugins/woocommerce/src/StoreApi/Routes/V1/AI/Products.php)
- [plugins/woocommerce/src/StoreApi/RoutesController.php](plugins/woocommerce/src/StoreApi/RoutesController.php)
- [plugins/woocommerce/src/StoreApi/SchemaController.php](plugins/woocommerce/src/StoreApi/SchemaController.php)
- [plugins/woocommerce/src/StoreApi/Schemas/V1/AI/ProductsSchema.php](plugins/woocommerce/src/StoreApi/Schemas/V1/AI/ProductsSchema.php)
- [plugins/woocommerce/tests/legacy/unit-tests/util/api-functions.php](plugins/woocommerce/tests/legacy/unit-tests/util/api-functions.php)
- [plugins/woocommerce/tests/legacy/unit-tests/webhooks/functions.php](plugins/woocommerce/tests/legacy/unit-tests/webhooks/functions.php)
- [plugins/woocommerce/tests/php/includes/class-wc-post-data-test.php](plugins/woocommerce/tests/php/includes/class-wc-post-data-test.php)
- [plugins/woocommerce/tests/php/includes/class-wc-webhook-tests.php](plugins/woocommerce/tests/php/includes/class-wc-webhook-tests.php)
- [plugins/woocommerce/tests/php/includes/data-stores/class-wc-webhook-data-store-test.php](plugins/woocommerce/tests/php/includes/data-stores/class-wc-webhook-data-store-test.php)
- [plugins/woocommerce/tests/php/includes/rest-api/Controllers/Version3/class-wc-rest-customers-controller-tests.php](plugins/woocommerce/tests/php/includes/rest-api/Controllers/Version3/class-wc-rest-customers-controller-tests.php)
- [plugins/woocommerce/tests/php/includes/settings/class-wc-settings-advanced-test.php](plugins/woocommerce/tests/php/includes/settings/class-wc-settings-advanced-test.php)
- [plugins/woocommerce/tests/php/includes/wc-rest-functions-test.php](plugins/woocommerce/tests/php/includes/wc-rest-functions-test.php)
- [plugins/woocommerce/tests/php/src/Admin/API/MarketingRecommendationsTest.php](plugins/woocommerce/tests/php/src/Admin/API/MarketingRecommendationsTest.php)
- [plugins/woocommerce/tests/php/src/Admin/Marketing/MarketingCampaignTest.php](plugins/woocommerce/tests/php/src/Admin/Marketing/MarketingCampaignTest.php)
- [plugins/woocommerce/tests/php/src/Admin/Marketing/MarketingChannelsTest.php](plugins/woocommerce/tests/php/src/Admin/Marketing/MarketingChannelsTest.php)
- [plugins/woocommerce/tests/php/src/Admin/PageControllerTest.php](plugins/woocommerce/tests/php/src/Admin/PageControllerTest.php)

</details>



## Purpose and Scope

This page provides a high-level overview of WooCommerce's HTTP-based APIs and external integration points, focusing on the REST API architecture, authentication and security models, the Store API used primarily by blocks, and the MCP (Managed Commerce Platform) integration for agentic commerce workflows.

It serves as a parent page to several specialized child pages that dive deeper into each sub-area:

- [REST API Architecture](#5.1) — REST API versioning, controller patterns, and bootstrap
- [Authentication and Security](#5.2) — Authentication mechanisms, permission checks, nonce validation, and Store API auth
- [Store API (Blocks REST API)](#5.3) — Store API routes, schemas, cart and checkout endpoints, and rate limiting
- [MCP Integration](#5.4) — Model Context Protocol support, MCP adapters, abilities, and WooCommerce-specific AI access

The goal here is to introduce these components, illustrate their relationships, and explain their roles within the WooCommerce ecosystem.

---

## REST API Architecture Overview

WooCommerce's REST API is implemented on top of the WordPress REST API infrastructure and exposes comprehensive e-commerce functionality.

### Key Characteristics

- **Versioned Namespaces:** The API maintains multiple versioned namespaces:
  - `wc/v1`, `wc/v2`, `wc/v3` (legacy and stable endpoints, evolving over time)
  - `wc/v4` (modern namespace supporting WordPress Core Data compatibility and new endpoints)
  - `wc-telemetry` for usage and telemetry data
- **Controller-based Architecture:** Each REST endpoint group is managed by a controller class responsible for routing, data validation, CRUD operations, and permission enforcement.
- **Data Stores Integration:** Controllers interact with WooCommerce data stores such as `OrdersTableDataStore` (for HPOS), CPT-based data stores for legacy order storage, and product factories.

### Initialization and Controller Registration

The `Automattic\WooCommerce\RestApi\Server` class is responsible for bootstrapping the REST API. It loads and registers controller classes for each versioned namespace during the `rest_api_init` WordPress action.

```mermaid
flowchart TB
  WC["WooCommerce Plugin Init"]
  INIT["Server::init()"]
  REGISTER["Server::register_rest_routes()"]
  NAMESPACES["REST API Namespaces"]
  CONTROLLERS["Controller Instances"]

  WC --> INIT
  INIT --> REGISTER
  REGISTER --> NAMESPACES
  NAMESPACES --> CONTROLLERS
```

Each controller registers its routes with WordPress using `register_rest_route()`. The namespace-to-controller mapping is defined within `Server::get_rest_namespaces()`.

**Sources:**  
[plugins/woocommerce/includes/rest-api/Server.php:30-93]()

### API Versioning

WooCommerce maintains legacy and modern REST API versions to support backward compatibility and new features:

| Namespace | API Version | Remarks                                |
|-----------|-------------|----------------------------------------|
| `wc/v1`   | v1          | Initial version with basic CRUD endpoints |
| `wc/v2`   | v2          | Added enhancements and new controllers    |
| `wc/v3`   | v3          | Stable APIs with broad coverage            |
| `wc/v4`   | v4          | Modern, Core Data compatible with enhanced features and new endpoints  |
| `wc-telemetry` | N/A    | Telemetry data collection endpoints         |

The `v4` namespace introduces new payment gateway settings routes, enhanced order filtering, and data structures compatible with Core Data patterns.

**Sources:**  
[plugins/woocommerce/includes/rest-api/Server.php:70-94]()  
[changelog.txt:81-128]()

---

## Authentication and Security

WooCommerce supports multiple authentication methods to secure REST API access, each mapped to the context of usage and client capabilities.

### Supported Authentication Methods

- **REST API Keys:** Consumer key/secret pairs generated in the WooCommerce admin under *Advanced > REST API keys*.  
- **OAuth 1.0a:** Signature-based OAuth for clients that do not support Basic Auth or API keys in headers.  
- **MCP Authentication:** Specialized header (`X-MCP-API-Key`) for Managed Commerce Platform clients integrating via custom transport.

Authentication is handled primarily by the `WC_API_Authentication` class or by MCP-specific transports, which validate keys against the `wp_woocommerce_api_keys` table.

### REST API Keys Details

- Keys have permission levels: `read`, `write`, or `read_write`.
- Secrets are securely stored using PHP's `password_hash()`.
- Authentication proceeds by extracting credentials from HTTP headers or query params, validating them, then setting the WordPress user context for permission checks.

```mermaid
sequenceDiagram
  participant Client
  participant WP_REST_API as "WP REST API"
  participant Auth as "WC_API_Authentication"
  participant DB as "wp_woocommerce_api_keys"
  participant User as "WP_User"
  participant Controller

  Client->>WP_REST_API: Request with consumer_key and consumer_secret
  WP_REST_API->>Auth: authenticate()
  Auth->>DB: Look up consumer_key
  DB-->>Auth: Return hashed secret and permissions
  Auth->>Auth: password_verify()
  Auth->>User: wp_set_current_user()
  User->>Controller: current_user_can()
  Controller->>Client: Return Resource Data
```

### MCP Authentication

The MCP integration uses a custom transport class `WooCommerceRestTransport` that:

- Extracts the API key and secret from the `X-MCP-API-Key` HTTP header.
- Validates the key and secret similarly to standard API keys.
- Checks permissions using WooCommerce's Abilities API to ensure granular authorization.
- Enforces HTTP method restrictions based on key permissions (`read` vs `write`).

This transport class defines key methods such as `check_permission()`, `validate_request()`, and `check_ability_permission()` to perform these checks.

```mermaid
sequenceDiagram
  participant MCPClient
  participant Transport as "WooCommerceRestTransport"
  participant DB as "wp_woocommerce_api_keys"
  participant Abilities as "AbilitiesRegistry"
  participant WPUser as "wp_set_current_user()"
  participant Controller as "REST Controller"

  MCPClient->>Transport: Request with X-MCP-API-Key: ck_xxx:cs_xxx
  Transport->>Transport: validate_request()
  Transport->>DB: Lookup consumer_key
  DB-->>Transport: Return hashed secret and meta
  Transport->>Transport: password_verify()
  Transport->>WPUser: Set current user
  Transport->>Abilities: check_ability_permission()
  Abilities->>Controller: Authorization granted or denied
  Controller->>MCPClient: Response
```

---

## Abilities API Integration

WooCommerce leverages the WordPress Abilities API to provide fine-grained permissions checking beyond standard roles and caps. This allows more flexible control especially for REST API endpoints and MCP integrations.

- The `AbilitiesRegistry` initializes the registry of abilities and categories during plugin start.
- Compatibility is maintained with WordPress 6.9+ (core abilities API) and earlier versions that use a vendor package.
- Custom WooCommerce abilities include managing products, orders, customers, and settings.
- REST controllers and the MCP transport invoke ability checks via `current_user_can()` wrappers, enabling declarative access control.

```mermaid
graph TB
  AbilitiesRegistry["AbilitiesRegistry"]
  CategoriesRegistry["WP_Ability_Categories_Registry"]
  CategoriesInit["wp_abilities_api_categories_init"]
  AbilitiesInit["wp_abilities_api_init"]

  WooAbilities["WooCommerce Abilities"]
  RESTControllers["REST Controllers permission checks"]
  MCPTransport["MCP Transport permission checks"]
  UserCaps["current_user_can()"]

  AbilitiesRegistry --> CategoriesRegistry
  CategoriesRegistry --> CategoriesInit
  CategoriesRegistry --> AbilitiesInit
  CategoriesInit --> WooAbilities
  RESTControllers --> UserCaps
  MCPTransport --> UserCaps
  UserCaps --> WooAbilities
```

**Sources:**  
[plugins/woocommerce/includes/class-woocommerce.php:350-380](),  
[plugins/woocommerce/src/Internal/MCP/Transport/WooCommerceRestTransport.php]()  

---

## MCP (Managed Commerce Platform) Integration

The MCP integration enables AI agents and automated commerce assistants to interact with WooCommerce using a specialized protocol (`Model Context Protocol`) and transport layer.

### Architecture Overview

- The `MCPAdapterProvider` class initializes the MCP adapter implementation using the external `wordpress/mcp-adapter` package (version ^0.3.0).
- `WooCommerceRestTransport` implements a custom MCP-compatible REST transport with authentication and permission mapping.
- MCP endpoints expose agentic commerce workflows such as checkout sessions, complete checkout actions, and webhook events.
- Payment gateways can declare support for the `agentic_commerce` feature flag to control relevant capabilities.
- Admin pages provide configuration and monitoring of the MCP integration.

```mermaid
graph TB
  AIClients["AI Agents / Automation Tools"]
  MCPAdapter["MCP Adapter (wordpress/mcp-adapter:^0.3.0)"]
  Transport["WooCommerceRestTransport"]
  AdapterProvider["MCPAdapterProvider (WooCommerce Init)"]
  AgenticEndpoints["Agentic Checkout Sessions, Webhooks, Complete"]
  CoreAPI["REST API v3/v4 endpoints"]
  PaymentGateways["Payment gateway support for Agentic"]
  AdminUI["Admin Integration Page"]

  AIClients --> MCPAdapter
  MCPAdapter --> Transport
  AdapterProvider --> Transport
  Transport --> AgenticEndpoints
  AgenticEndpoints --> CoreAPI
  PaymentGateways --> AgenticEndpoints
  AdapterProvider --> AdminUI
```

### Features and Endpoints

| Endpoint                  | Description                            | Notes            |
|---------------------------|------------------------------------|------------------|
| `/checkout_sessions`       | Manage agentic checkout sessions     | Experimental     |
| `/complete`               | Complete agentic checkout            | Experimental     |
| Agentic Webhooks          | Webhook events for agent subscriptions | Experimental     |
| Admin Integration Page    | UI for configuring the MCP feature   | Experimental     |

The integration is feature-flag gated and designed to support agent-driven commerce automation workflows.

**Sources:**  
[plugins/woocommerce/includes/class-woocommerce.php:350-380](),  
[plugins/woocommerce/src/Internal/MCP/Transport/WooCommerceRestTransport.php](),  
[changelog.txt:109-121,135,146]()

---

## REST API Controllers and Endpoint Patterns

WooCommerce REST API controllers extend `WC_REST_Controller` base classes and follow common patterns:

- Implement clear permission checks per action.
- Define JSON schemas for request/response validation.
- Support CRUD operations per resource.
- Handle pagination, filtering, and embedding.

```mermaid
flowchart TB
  Controller["WC_REST_Controller Base"]
  Permissions["Permission Checks"]
  Schema["Item Schema Definition"]
  CRUD["CRUD Methods (get, create, update, delete)"]
  v3Controllers["v3 Controllers (products, orders, customers, settings)"]
  v4Controllers["v4 Controllers (payments, shipping zones, fulfillments)"]
  CoreData["Core Data Compatibility Layer"]

  Controller --> Permissions
  Controller --> Schema
  Controller --> CRUD
  Controller --> v3Controllers
  Controller --> v4Controllers
  v4Controllers --> CoreData
```

### REST API v4 Enhancements

The v4 API supports new features not found in earlier versions:

- Payment gateway settings endpoints supporting providers and offline methods.
- Shipping zones and shipping methods with granular control.
- Product catalog feed optimized for mobile apps.
- Fulfillment provider data.
- Embeddable resources for refunds and payment gateway settings within workflows.

These additions modernize WooCommerce's API landscape and facilitate improved integrations.

**Sources:**  
[plugins/woocommerce/includes/rest-api/Server.php:70-94](),  
[changelog.txt:81-128]()

---

## External Integrations and Webhooks

WooCommerce exposes webhook capabilities that enable external systems to listen and react to store events in near-real-time.

### Webhook System Overview

- Webhooks are stored as custom entities linked to delivery URLs, authentication secrets, and topics.
- The `WC_Webhook` class manages creation, storage, validation, and delivery of webhooks.
- Webhooks can be triggered on a variety of core events: order lifecycle, product CRUD operations, customer updates, coupon changes, and agentic events.
- Delivery is queued and handled asynchronously using Action Scheduler to ensure reliability and scalability.
- Webhook status, delivery failures, and retries are managed automatically.

```mermaid
flowchart TB
  WooCommerce["WooCommerce Events (order, product, customer, agentic)"]
  Hooks["WooCommerce Trigger Hooks (do_action)"]
  WebhookInit["WebhookUtil::init()"]
  Queue["Action Scheduler Webhook Queue"]
  Delivery["Webhook Deliverer"]
  External["External Subscribers"]

  WooCommerce --> Hooks
  Hooks --> WebhookInit
  WebhookInit --> Queue
  Queue --> Delivery
  Delivery --> External
```

### Webhook Configuration

- Managed via admin UI under *Advanced > Webhooks*.
- Topics support granular events like `order.created`, `product.updated`, `coupon.deleted`, and `agentic_commerce.order.created`.
- Secure delivery supported with secrets for signature verification.

**Sources:**  
[plugins/woocommerce/includes/class-wc-webhook.php]()  
[plugins/woocommerce/includes/class-woocommerce.php:350-380]()  
[changelog.txt:121]()

---

## Additional Resources and Documentation

For developers implementing or extending WooCommerce's external interfaces, detailed technical info is available in dedicated child pages and source files:

| Subject               | Location / Page                                         |
|-----------------------|--------------------------------------------------------|
| REST API Architecture | #5.1 [REST API Architecture](#5.1)                     |
| Authentication        | #5.2 [Authentication and Security](#5.2)               |
| Store API             | #5.3 [Store API (Blocks REST API)](#5.3)                |
| MCP Integration       | #5.4 [MCP Integration](#5.4)                            |
| REST Controllers      | `plugins/woocommerce/includes/rest-api/`               |
| MCP Transport         | `plugins/woocommerce/src/Internal/MCP/Transport/`      |
| Webhooks              | `plugins/woocommerce/includes/class-wc-webhook.php`    |
| Admin REST API        | `plugins/woocommerce/src/Admin/API/Init.php`           |

---

This overview sets the foundation for understanding how WooCommerce exposes and secures its APIs for external usage and automation. For detailed implementation, usage, and extension instructions, consult the linked child pages.

---

**Sources:**

- [plugins/woocommerce/includes/rest-api/Server.php:30-94]()  
- [plugins/woocommerce/src/Admin/API/Init.php:20-134]()  
- [plugins/woocommerce/src/Internal/MCP/Transport/WooCommerceRestTransport.php:1-180]()  
- [plugins/woocommerce/src/StoreApi/RoutesController.php:10-110]()  
- [plugins/woocommerce/src/StoreApi/SchemaController.php:10-85]()  
- [plugins/woocommerce/includes/class-wc-webhook.php:20-288]()  
- [changelog.txt:80-140,160-190]()  
- [plugins/woocommerce/composer.json:55-65]()

---

