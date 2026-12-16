<!-- source: DeepWiki mcp.deepwiki.com · repo woocommerce/woocommerce · page 16 Shipping System · fetched 2026-11-17 -->

# Shipping System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/js/data/changelog/64523-wooplug-6560-wcship-row-layout](packages/js/data/changelog/64523-wooplug-6560-wcship-row-layout)
- [packages/js/data/src/shipping-methods/types.ts](packages/js/data/src/shipping-methods/types.ts)
- [packages/php/remote-specs-validation/changelog/remove-sendcloud-shipping-partner](packages/php/remote-specs-validation/changelog/remove-sendcloud-shipping-partner)
- [packages/php/remote-specs-validation/tests/fixtures/shipping-partner-suggestions.json](packages/php/remote-specs-validation/tests/fixtures/shipping-partner-suggestions.json)
- [plugins/woocommerce/assets/images/icons/move-icon.svg](plugins/woocommerce/assets/images/icons/move-icon.svg)
- [plugins/woocommerce/assets/images/shipping_partners/easyship-column.svg](plugins/woocommerce/assets/images/shipping_partners/easyship-column.svg)
- [plugins/woocommerce/assets/images/shipping_partners/easyship-row.svg](plugins/woocommerce/assets/images/shipping_partners/easyship-row.svg)
- [plugins/woocommerce/assets/images/shipping_partners/shipstation-row.svg](plugins/woocommerce/assets/images/shipping_partners/shipstation-row.svg)
- [plugins/woocommerce/assets/images/shipping_partners/wcs-row.svg](plugins/woocommerce/assets/images/shipping_partners/wcs-row.svg)
- [plugins/woocommerce/client/admin/client/layout/style.scss](plugins/woocommerce/client/admin/client/layout/style.scss)
- [plugins/woocommerce/client/admin/client/task-lists/fills/experimental-shipping-recommendation/components/plugin-banner.scss](plugins/woocommerce/client/admin/client/task-lists/fills/experimental-shipping-recommendation/components/plugin-banner.scss)
- [plugins/woocommerce/client/admin/client/task-lists/fills/experimental-shipping-recommendation/components/plugin-banner.tsx](plugins/woocommerce/client/admin/client/task-lists/fills/experimental-shipping-recommendation/components/plugin-banner.tsx)
- [plugins/woocommerce/client/admin/client/task-lists/fills/shipping/shipping-providers/partners.tsx](plugins/woocommerce/client/admin/client/task-lists/fills/shipping/shipping-providers/partners.tsx)
- [plugins/woocommerce/client/legacy/Gruntfile.js](plugins/woocommerce/client/legacy/Gruntfile.js)
- [plugins/woocommerce/client/legacy/js/admin/backbone-modal.js](plugins/woocommerce/client/legacy/js/admin/backbone-modal.js)
- [plugins/woocommerce/client/legacy/js/admin/wc-shipping-classes.js](plugins/woocommerce/client/legacy/js/admin/wc-shipping-classes.js)
- [plugins/woocommerce/client/legacy/js/admin/wc-shipping-zone-methods.js](plugins/woocommerce/client/legacy/js/admin/wc-shipping-zone-methods.js)
- [plugins/woocommerce/client/legacy/js/admin/wc-shipping-zones.js](plugins/woocommerce/client/legacy/js/admin/wc-shipping-zones.js)
- [plugins/woocommerce/client/legacy/package.json](plugins/woocommerce/client/legacy/package.json)
- [plugins/woocommerce/includes/admin/class-wc-admin-setup-wizard.php](plugins/woocommerce/includes/admin/class-wc-admin-setup-wizard.php)
- [plugins/woocommerce/includes/admin/settings/views/html-admin-page-shipping-classes.php](plugins/woocommerce/includes/admin/settings/views/html-admin-page-shipping-classes.php)
- [plugins/woocommerce/includes/admin/settings/views/html-admin-page-shipping-providers.php](plugins/woocommerce/includes/admin/settings/views/html-admin-page-shipping-providers.php)
- [plugins/woocommerce/includes/admin/settings/views/html-admin-page-shipping-zone-methods.php](plugins/woocommerce/includes/admin/settings/views/html-admin-page-shipping-zone-methods.php)
- [plugins/woocommerce/includes/admin/settings/views/html-admin-page-shipping-zones.php](plugins/woocommerce/includes/admin/settings/views/html-admin-page-shipping-zones.php)
- [plugins/woocommerce/includes/shipping/flat-rate/class-wc-shipping-flat-rate.php](plugins/woocommerce/includes/shipping/flat-rate/class-wc-shipping-flat-rate.php)
- [plugins/woocommerce/includes/shipping/flat-rate/includes/settings-flat-rate.php](plugins/woocommerce/includes/shipping/flat-rate/includes/settings-flat-rate.php)
- [plugins/woocommerce/includes/shipping/free-shipping/class-wc-shipping-free-shipping.php](plugins/woocommerce/includes/shipping/free-shipping/class-wc-shipping-free-shipping.php)
- [plugins/woocommerce/includes/shipping/local-pickup/class-wc-shipping-local-pickup.php](plugins/woocommerce/includes/shipping/local-pickup/class-wc-shipping-local-pickup.php)
- [plugins/woocommerce/src/Admin/API/ShippingPartnerSuggestions.php](plugins/woocommerce/src/Admin/API/ShippingPartnerSuggestions.php)
- [plugins/woocommerce/src/Admin/Features/OnboardingTasks/Tasks/Shipping.php](plugins/woocommerce/src/Admin/Features/OnboardingTasks/Tasks/Shipping.php)
- [plugins/woocommerce/src/Admin/Features/ShippingPartnerSuggestions/DefaultShippingPartners.php](plugins/woocommerce/src/Admin/Features/ShippingPartnerSuggestions/DefaultShippingPartners.php)
- [plugins/woocommerce/src/Internal/Admin/Homescreen.php](plugins/woocommerce/src/Internal/Admin/Homescreen.php)
- [plugins/woocommerce/tests/legacy/unit-tests/rest-api/Tests/Version2/shipping-zones.php](plugins/woocommerce/tests/legacy/unit-tests/rest-api/Tests/Version2/shipping-zones.php)
- [plugins/woocommerce/tests/legacy/unit-tests/rest-api/Tests/Version3/shipping-zones.php](plugins/woocommerce/tests/legacy/unit-tests/rest-api/Tests/Version3/shipping-zones.php)
- [plugins/woocommerce/tests/legacy/unit-tests/woocommerce-admin/features/onboarding-tasks/tasks/shipping.php](plugins/woocommerce/tests/legacy/unit-tests/woocommerce-admin/features/onboarding-tasks/tasks/shipping.php)
- [plugins/woocommerce/tests/php/includes/class-wc-cart-shipping-rounding-test.php](plugins/woocommerce/tests/php/includes/class-wc-cart-shipping-rounding-test.php)
- [plugins/woocommerce/tests/php/includes/shipping/flat-rate/class-wc-shipping-flat-rate-test.php](plugins/woocommerce/tests/php/includes/shipping/flat-rate/class-wc-shipping-flat-rate-test.php)
- [plugins/woocommerce/tests/php/src/Admin/Features/ShippingPartnerSuggestions/DefaultShippingPartnersTest.php](plugins/woocommerce/tests/php/src/Admin/Features/ShippingPartnerSuggestions/DefaultShippingPartnersTest.php)

</details>



The WooCommerce shipping system provides a framework for calculating delivery costs based on geographic regions (Zones) and specific logic (Methods). It integrates a legacy Backbone.js-based administration UI with a robust PHP backend that handles complex cost evaluations, including shipping classes and mathematical formulas.

## Architectural Overview

The system is centered around the concept of **Shipping Zones**, which are groups of locations (countries, states, or postcodes) matched against a customer's address. Each zone contains one or more **Shipping Methods** that determine the available rates.

### System Mapping: Code to Logic

The following diagram illustrates how natural language shipping concepts map to specific classes and files within the WooCommerce core.

**Shipping Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Shipping Zone"]
        B["Shipping Method"]
        C["Shipping Class"]
        D["Cost Formula"]
    end

    subgraph "Code Entity Space"
        A1["WC_Shipping_Zone"]
        B1["WC_Shipping_Method"]
        C1["WC_Shipping_Classes"]
        D1["WC_Eval_Math"]
        
        A --> A1
        B --> B1
        C --> C1
        D --> D1
    end

    A1 -->|"loads"| B1
    B1 -->|"evaluates"| D1
    B1 -.->|"optional filter"| C1
```
**Sources:**
- `plugins/woocommerce/includes/shipping/flat-rate/class-wc-shipping-flat-rate.php:14-14`
- `plugins/woocommerce/includes/shipping/flat-rate/class-wc-shipping-flat-rate.php:81-81`
- `plugins/woocommerce/includes/admin/settings/views/html-admin-page-shipping-zones.php:61-61`

## Shipping Zones and Methods

Shipping zones allow merchants to define where they ship and what methods are available in those areas. Methods are instantiated per zone, allowing different configurations (e.g., a "Flat Rate" of $10 for the US and $20 for the UK).

*   **WC_Shipping**: The main controller for the shipping system.
*   **WC_Shipping_Zone**: Represents a geographic zone. It handles matching locations and retrieving associated methods [plugins/woocommerce/includes/admin/settings/views/html-admin-page-shipping-zones.php:61-62]().
*   **Built-in Methods**: 
    *   `WC_Shipping_Flat_Rate`: Charges fixed costs or formula-based fees [plugins/woocommerce/includes/shipping/flat-rate/class-wc-shipping-flat-rate.php:14-14]().
    *   `WC_Shipping_Free_Shipping`: Triggers based on minimum spend or coupons [plugins/woocommerce/includes/shipping/free-shipping/class-wc-shipping-free-shipping.php:23-23]().
    *   `WC_Shipping_Local_Pickup`: Allows customers to pick up orders in person.

For details on implementation and the zone-matching algorithm, see [Shipping Zones and Methods](#16.1).

**Sources:**
- `plugins/woocommerce/includes/shipping/flat-rate/class-wc-shipping-flat-rate.php`
- `plugins/woocommerce/includes/shipping/free-shipping/class-wc-shipping-free-shipping.php`

## Admin Interface and Configuration

The shipping settings UI is located under `WooCommerce > Settings > Shipping`. It utilizes a hybrid approach: PHP templates for the layout and Backbone.js for the interactive zone and method management.

### Admin UI Component Interaction
The UI manages complex state transitions between zone lists, method configurations, and modal-based settings.

**Shipping Admin UI Workflow**
```mermaid
sequenceDiagram
    participant User
    participant View as "html-admin-page-shipping-zone-methods.php"
    participant JS as "wc-shipping-zone-methods.js"
    participant Model as "Backbone.Model (ShippingMethod)"
    participant Ajax as "admin-ajax.php"

    User->>View: Clicks 'Add shipping method'
    View->>JS: Triggers onAddShippingMethod()
    JS->>User: Displays Backbone Modal
    User->>JS: Submits Method Settings
    JS->>Model: logChanges()
    User->>View: Clicks 'Save Changes'
    View->>JS: onSubmit()
    JS->>Model: save()
    Model->>Ajax: action: woocommerce_shipping_zone_methods_save_changes
```
**Sources:**
- `plugins/woocommerce/client/legacy/js/admin/wc-shipping-zone-methods.js:11-79`
- `plugins/woocommerce/client/legacy/js/admin/wc-shipping-zone-methods.js:101-101`
- `plugins/woocommerce/includes/admin/settings/views/html-admin-page-shipping-zone-methods.php:115-131`

## Shipping Partners and Suggestions

WooCommerce includes an onboarding and recommendation engine to help merchants set up shipping quickly. This includes "Smart Defaults" that automatically create shipping zones based on the store's location during the Core Profiler flow [plugins/woocommerce/src/Internal/Admin/Homescreen.php:77-156]().

*   **DefaultShippingPartners**: A registry of recommended shipping extensions (e.g., ShipStation, Easyship, Packlink) filtered by store country [plugins/woocommerce/src/Admin/Features/ShippingPartnerSuggestions/DefaultShippingPartners.php:15-15]().
*   **Shipping Task**: Part of the WooCommerce Admin Task List, guiding users to select shipping options [plugins/woocommerce/src/Admin/Features/OnboardingTasks/Tasks/Shipping.php:13-13]().

For details on how recommendations are served and the logic behind smart defaults, see [Shipping Partners and Suggestions](#16.2).

**Sources:**
- `plugins/woocommerce/src/Internal/Admin/Homescreen.php:77-156`
- `plugins/woocommerce/src/Admin/Features/ShippingPartnerSuggestions/DefaultShippingPartners.php`
- `plugins/woocommerce/src/Admin/Features/OnboardingTasks/Tasks/Shipping.php`

## Data Structures and Calculations

| Component | Responsibility | File Reference |
| :--- | :--- | :--- |
| **Shipping Classes** | Groups products for different rates (e.g., "Heavy") | [plugins/woocommerce/includes/admin/settings/views/html-admin-page-shipping-classes.php]() |
| **Cost Evaluation** | Evaluates strings like `10.00 * [qty]` using `WC_Eval_Math` | [plugins/woocommerce/includes/shipping/flat-rate/class-wc-shipping-flat-rate.php:75-119]() |
| **Rounding** | Ensures shipping taxes and totals round to store decimals | [plugins/woocommerce/includes/shipping/free-shipping/class-wc-shipping-free-shipping.php:187-187]() |

**Sources:**
- `plugins/woocommerce/includes/shipping/flat-rate/class-wc-shipping-flat-rate.php`
- `plugins/woocommerce/includes/shipping/free-shipping/class-wc-shipping-free-shipping.php`
- `plugins/woocommerce/includes/admin/settings/views/html-admin-page-shipping-classes.php`

---

