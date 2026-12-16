<!-- source: DeepWiki mcp.deepwiki.com · repo woocommerce/woocommerce · page 13 Payment Gateways · fetched 2026-11-17 -->

# Payment Gateways

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/js/data/src/payment-settings/types.ts](packages/js/data/src/payment-settings/types.ts)
- [plugins/woocommerce/client/admin/client/settings-payments/components/buttons/settings-button.tsx](plugins/woocommerce/client/admin/client/settings-payments/components/buttons/settings-button.tsx)
- [plugins/woocommerce/client/admin/client/settings-payments/components/buttons/test/settings-button.test.tsx](plugins/woocommerce/client/admin/client/settings-payments/components/buttons/test/settings-button.test.tsx)
- [plugins/woocommerce/client/admin/client/settings-payments/components/incentive-banner/incentive-banner.tsx](plugins/woocommerce/client/admin/client/settings-payments/components/incentive-banner/incentive-banner.tsx)
- [plugins/woocommerce/client/admin/client/settings-payments/components/incentive-modal/incentive-modal.tsx](plugins/woocommerce/client/admin/client/settings-payments/components/incentive-modal/incentive-modal.tsx)
- [plugins/woocommerce/client/admin/client/settings-payments/components/other-payment-gateways/other-payment-gateways.tsx](plugins/woocommerce/client/admin/client/settings-payments/components/other-payment-gateways/other-payment-gateways.tsx)
- [plugins/woocommerce/client/admin/client/settings-payments/components/payment-extension-suggestion-list-item/payment-extension-suggestion-list-item.tsx](plugins/woocommerce/client/admin/client/settings-payments/components/payment-extension-suggestion-list-item/payment-extension-suggestion-list-item.tsx)
- [plugins/woocommerce/client/admin/client/settings-payments/components/payment-gateway-list-item/payment-gateway-list-item.tsx](plugins/woocommerce/client/admin/client/settings-payments/components/payment-gateway-list-item/payment-gateway-list-item.tsx)
- [plugins/woocommerce/client/admin/client/settings-payments/components/payment-gateway-list/payment-gateway-list.tsx](plugins/woocommerce/client/admin/client/settings-payments/components/payment-gateway-list/payment-gateway-list.tsx)
- [plugins/woocommerce/client/admin/client/settings-payments/components/payment-gateways/payment-gateways.tsx](plugins/woocommerce/client/admin/client/settings-payments/components/payment-gateways/payment-gateways.tsx)
- [plugins/woocommerce/client/admin/client/settings-payments/index.tsx](plugins/woocommerce/client/admin/client/settings-payments/index.tsx)
- [plugins/woocommerce/client/admin/client/settings-payments/settings-payments-main.scss](plugins/woocommerce/client/admin/client/settings-payments/settings-payments-main.scss)
- [plugins/woocommerce/client/admin/client/settings-payments/settings-payments-main.tsx](plugins/woocommerce/client/admin/client/settings-payments/settings-payments-main.tsx)
- [plugins/woocommerce/client/admin/client/settings-payments/settings-payments-offline.tsx](plugins/woocommerce/client/admin/client/settings-payments/settings-payments-offline.tsx)
- [plugins/woocommerce/client/admin/client/settings-payments/utils.ts](plugins/woocommerce/client/admin/client/settings-payments/utils.ts)
- [plugins/woocommerce/includes/abstracts/abstract-wc-payment-gateway.php](plugins/woocommerce/includes/abstracts/abstract-wc-payment-gateway.php)
- [plugins/woocommerce/includes/abstracts/abstract-wc-settings-api.php](plugins/woocommerce/includes/abstracts/abstract-wc-settings-api.php)
- [plugins/woocommerce/includes/class-wc-payment-gateways.php](plugins/woocommerce/includes/class-wc-payment-gateways.php)
- [plugins/woocommerce/includes/gateways/bacs/class-wc-gateway-bacs.php](plugins/woocommerce/includes/gateways/bacs/class-wc-gateway-bacs.php)
- [plugins/woocommerce/includes/gateways/cheque/class-wc-gateway-cheque.php](plugins/woocommerce/includes/gateways/cheque/class-wc-gateway-cheque.php)
- [plugins/woocommerce/includes/gateways/cod/class-wc-gateway-cod.php](plugins/woocommerce/includes/gateways/cod/class-wc-gateway-cod.php)
- [plugins/woocommerce/includes/gateways/paypal/class-wc-gateway-paypal.php](plugins/woocommerce/includes/gateways/paypal/class-wc-gateway-paypal.php)
- [plugins/woocommerce/includes/gateways/paypal/includes/class-wc-gateway-paypal-constants.php](plugins/woocommerce/includes/gateways/paypal/includes/class-wc-gateway-paypal-constants.php)
- [plugins/woocommerce/includes/gateways/paypal/includes/class-wc-gateway-paypal-helper.php](plugins/woocommerce/includes/gateways/paypal/includes/class-wc-gateway-paypal-helper.php)
- [plugins/woocommerce/includes/gateways/paypal/includes/class-wc-gateway-paypal-notices.php](plugins/woocommerce/includes/gateways/paypal/includes/class-wc-gateway-paypal-notices.php)
- [plugins/woocommerce/includes/gateways/paypal/includes/class-wc-gateway-paypal-request.php](plugins/woocommerce/includes/gateways/paypal/includes/class-wc-gateway-paypal-request.php)
- [plugins/woocommerce/includes/gateways/paypal/includes/class-wc-gateway-paypal-webhook-handler.php](plugins/woocommerce/includes/gateways/paypal/includes/class-wc-gateway-paypal-webhook-handler.php)
- [plugins/woocommerce/includes/gateways/paypal/includes/settings-paypal.php](plugins/woocommerce/includes/gateways/paypal/includes/settings-paypal.php)
- [plugins/woocommerce/includes/tracks/events/class-wc-settings-tracking.php](plugins/woocommerce/includes/tracks/events/class-wc-settings-tracking.php)
- [plugins/woocommerce/src/Gateways/PayPal/Notices.php](plugins/woocommerce/src/Gateways/PayPal/Notices.php)
- [plugins/woocommerce/src/Internal/Admin/Settings/Payments.php](plugins/woocommerce/src/Internal/Admin/Settings/Payments.php)
- [plugins/woocommerce/src/Internal/Admin/Settings/PaymentsRestController.php](plugins/woocommerce/src/Internal/Admin/Settings/PaymentsRestController.php)
- [plugins/woocommerce/tests/legacy/unit-tests/gateways/gateways.php](plugins/woocommerce/tests/legacy/unit-tests/gateways/gateways.php)
- [plugins/woocommerce/tests/legacy/unit-tests/payment-gateways/cod.php](plugins/woocommerce/tests/legacy/unit-tests/payment-gateways/cod.php)
- [plugins/woocommerce/tests/legacy/unit-tests/payment-gateways/payment-gateways.php](plugins/woocommerce/tests/legacy/unit-tests/payment-gateways/payment-gateways.php)
- [plugins/woocommerce/tests/php/includes/class-wc-payment-gateways-test.php](plugins/woocommerce/tests/php/includes/class-wc-payment-gateways-test.php)
- [plugins/woocommerce/tests/php/src/Gateways/PayPal/NoticesTest.php](plugins/woocommerce/tests/php/src/Gateways/PayPal/NoticesTest.php)
- [plugins/woocommerce/tests/php/src/Internal/Admin/Settings/Mocks/FakePaymentGateway.php](plugins/woocommerce/tests/php/src/Internal/Admin/Settings/Mocks/FakePaymentGateway.php)
- [plugins/woocommerce/tests/php/src/Internal/Admin/Settings/PaymentsRestControllerIntegrationTest.php](plugins/woocommerce/tests/php/src/Internal/Admin/Settings/PaymentsRestControllerIntegrationTest.php)
- [plugins/woocommerce/tests/php/src/Internal/Admin/Settings/PaymentsRestControllerTest.php](plugins/woocommerce/tests/php/src/Internal/Admin/Settings/PaymentsRestControllerTest.php)
- [plugins/woocommerce/tests/php/src/Internal/Admin/Settings/PaymentsTest.php](plugins/woocommerce/tests/php/src/Internal/Admin/Settings/PaymentsTest.php)
- [plugins/woocommerce/tests/php/src/Internal/Admin/Suggestions/Incentives/IncentiveTest.php](plugins/woocommerce/tests/php/src/Internal/Admin/Suggestions/Incentives/IncentiveTest.php)
- [plugins/woocommerce/tests/php/src/Internal/Admin/Suggestions/Incentives/WooPaymentsTest.php](plugins/woocommerce/tests/php/src/Internal/Admin/Suggestions/Incentives/WooPaymentsTest.php)

</details>



The WooCommerce payment gateway system provides a standardized interface for processing transactions. It manages the lifecycle of payment methods, from initialization and configuration in the admin dashboard to execution during the checkout process. The system is designed to be extensible, allowing both core-bundled gateways and third-party extensions to integrate seamlessly.

## System Overview

The payment system is divided into a backend PHP API that handles the business logic and order processing, and a modern React-based UI for management.

### Core Architecture

The system revolves around the `WC_Payment_Gateways` class, which acts as a registry and manager for all available payment methods [plugins/woocommerce/includes/class-wc-payment-gateways.php:23-23](). It handles the discovery of gateway classes via the `woocommerce_payment_gateways` filter [plugins/woocommerce/includes/class-wc-payment-gateways.php:92-92]() and manages their instantiation and global ordering.

Individual gateways must extend the `WC_Payment_Gateway` abstract class [plugins/woocommerce/includes/abstracts/abstract-wc-payment-gateway.php:31-31](), which provides the necessary boilerplate for settings management, frontend display, and transaction handling.

### Natural Language to Code Mapping

This diagram illustrates how high-level payment concepts map to specific classes and entities within the WooCommerce codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Payment Method"]
        B["Gateway Registry"]
        C["Settings UI"]
        D["Transaction Flow"]
    end

    subgraph "Code Entity Space"
        A1["WC_Payment_Gateway"]
        B1["WC_Payment_Gateways"]
        C1["PaymentsRestController"]
        C2["SettingsPaymentsMain (React)"]
        D1["process_payment()"]
    end

    A --- A1
    B --- B1
    C --- C1
    C --- C2
    D --- D1

    B1 -->|"loads"| A1
    C1 -->|"services"| C2
    A1 -->|"implements"| D1
```
Sources: [plugins/woocommerce/includes/class-wc-payment-gateways.php:23-83](), [plugins/woocommerce/includes/abstracts/abstract-wc-payment-gateway.php:31-31](), [plugins/woocommerce/src/Internal/Admin/Settings/PaymentsRestController.php:18-18](), [plugins/woocommerce/client/admin/client/settings-payments/settings-payments-main.tsx:51-51]().

## Payment Gateway API

The Gateway API defines the contract that every payment method must follow. It leverages the `WC_Settings_API` to automatically generate admin configuration panels and store settings in the WordPress database [plugins/woocommerce/includes/abstracts/abstract-wc-payment-gateway.php:27-31]().

### Built-in Gateways
WooCommerce includes several core gateways by default:
*   **Direct Bank Transfer (BACS):** Offline payment method.
*   **Check Payments:** Offline payment method.
*   **Cash on Delivery (COD):** Offline payment method.
*   **PayPal Standard:** Redirect-based payment gateway [plugins/woocommerce/includes/gateways/paypal/class-wc-gateway-paypal.php:48-48]().

For details on implementing gateways and the underlying class hierarchy, see [Payment Gateway API](#13.1).

Sources: [plugins/woocommerce/includes/class-wc-payment-gateways.php:83-89](), [plugins/woocommerce/includes/abstracts/abstract-wc-payment-gateway.php:31-31]().

## Payment Settings UI

The management interface for payment gateways is located under **WooCommerce > Settings > Payments**. In modern versions of WooCommerce, this is a React-based application that provides a more interactive experience than traditional WordPress settings pages.

### Components and Logic
The UI is driven by the `SettingsPaymentsMain` component [plugins/woocommerce/client/admin/client/settings-payments/settings-payments-main.tsx:51-51](), which communicates with the backend via the `PaymentsRestController` [plugins/woocommerce/src/Internal/Admin/Settings/PaymentsRestController.php:18-18](). This system handles:
*   **Gateway Ordering:** Drag-and-drop reordering of methods [plugins/woocommerce/client/admin/client/settings-payments/settings-payments-main.tsx:186-202]().
*   **Extension Suggestions:** Recommending relevant payment plugins based on the store's business location [plugins/woocommerce/src/Internal/Admin/Settings/Payments.php:89-92]().
*   **WooPayments Integration:** Deep integration with the WooPayments platform, including onboarding flows and status monitoring [plugins/woocommerce/client/admin/client/settings-payments/onboarding/providers/woopayments.tsx]().

For details on the React architecture and the REST endpoints servicing the UI, see [Payment Settings UI](#13.2).

Sources: [plugins/woocommerce/client/admin/client/settings-payments/index.tsx:134-134](), [plugins/woocommerce/src/Internal/Admin/Settings/PaymentsRestController.php:32-32](), [plugins/woocommerce/src/Internal/Admin/Settings/Payments.php:17-17]().

## Data Flow: Settings and Initialization

The following diagram shows the interaction between the PHP backend and the React frontend during the initialization of the payment settings page.

```mermaid
sequenceDiagram
    participant UI as SettingsPaymentsMain (React)
    participant REST as PaymentsRestController
    participant Svc as Payments Service
    participant Reg as WC_Payment_Gateways

    UI->>REST: GET /wc-admin/settings/providers?location=US
    REST->>Svc: get_payment_providers("US")
    Svc->>Reg: instance()->payment_gateways
    Reg-->>Svc: Array of WC_Payment_Gateway objects
    Svc->>Svc: Merge Suggestions & Ordering
    Svc-->>REST: Formatted Provider Data
    REST-->>UI: JSON Response
    UI->>UI: Render PaymentGatewayList
```
Sources: [plugins/woocommerce/client/admin/client/settings-payments/settings-payments-main.tsx:131-155](), [plugins/woocommerce/src/Internal/Admin/Settings/PaymentsRestController.php:192-203](), [plugins/woocommerce/src/Internal/Admin/Settings/Payments.php:78-150](), [plugins/woocommerce/includes/class-wc-payment-gateways.php:48-53]().

---

