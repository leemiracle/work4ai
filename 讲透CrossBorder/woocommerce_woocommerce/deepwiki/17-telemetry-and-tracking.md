<!-- source: DeepWiki mcp.deepwiki.com · repo woocommerce/woocommerce · page 17 Telemetry and Tracking · fetched 2026-11-17 -->

# Telemetry and Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/woocommerce/client/admin/client/homescreen/email-improvements-modal/email-improvements.png](plugins/woocommerce/client/admin/client/homescreen/email-improvements-modal/email-improvements.png)
- [plugins/woocommerce/client/admin/client/homescreen/email-improvements-modal/index.tsx](plugins/woocommerce/client/admin/client/homescreen/email-improvements-modal/index.tsx)
- [plugins/woocommerce/client/admin/client/homescreen/email-improvements-modal/style.scss](plugins/woocommerce/client/admin/client/homescreen/email-improvements-modal/style.scss)
- [plugins/woocommerce/client/blocks/assets/js/dependency-detection/index.ts](plugins/woocommerce/client/blocks/assets/js/dependency-detection/index.ts)
- [plugins/woocommerce/client/blocks/assets/js/dependency-detection/test/utils.test.ts](plugins/woocommerce/client/blocks/assets/js/dependency-detection/test/utils.test.ts)
- [plugins/woocommerce/client/blocks/assets/js/dependency-detection/utils.ts](plugins/woocommerce/client/blocks/assets/js/dependency-detection/utils.ts)
- [plugins/woocommerce/includes/README.md](plugins/woocommerce/includes/README.md)
- [plugins/woocommerce/includes/blocks/class-wc-blocks-utils.php](plugins/woocommerce/includes/blocks/class-wc-blocks-utils.php)
- [plugins/woocommerce/includes/class-wc-tracker.php](plugins/woocommerce/includes/class-wc-tracker.php)
- [plugins/woocommerce/includes/customizer/class-wc-shop-customizer.php](plugins/woocommerce/includes/customizer/class-wc-shop-customizer.php)
- [plugins/woocommerce/includes/tracks/class-wc-site-tracking.php](plugins/woocommerce/includes/tracks/class-wc-site-tracking.php)
- [plugins/woocommerce/includes/tracks/class-wc-tracks-client.php](plugins/woocommerce/includes/tracks/class-wc-tracks-client.php)
- [plugins/woocommerce/includes/tracks/class-wc-tracks-event.php](plugins/woocommerce/includes/tracks/class-wc-tracks-event.php)
- [plugins/woocommerce/includes/tracks/class-wc-tracks-footer-pixel.php](plugins/woocommerce/includes/tracks/class-wc-tracks-footer-pixel.php)
- [plugins/woocommerce/includes/tracks/class-wc-tracks.php](plugins/woocommerce/includes/tracks/class-wc-tracks.php)
- [plugins/woocommerce/includes/tracks/events/class-wc-product-collection-block-tracking.php](plugins/woocommerce/includes/tracks/events/class-wc-product-collection-block-tracking.php)
- [plugins/woocommerce/includes/tracks/events/class-wc-products-tracking.php](plugins/woocommerce/includes/tracks/events/class-wc-products-tracking.php)
- [plugins/woocommerce/src/Blocks/DependencyDetection.php](plugins/woocommerce/src/Blocks/DependencyDetection.php)
- [plugins/woocommerce/src/Internal/Admin/EmailImprovements/EmailImprovements.php](plugins/woocommerce/src/Internal/Admin/EmailImprovements/EmailImprovements.php)
- [plugins/woocommerce/src/Internal/Admin/Notes/EmailImprovements.php](plugins/woocommerce/src/Internal/Admin/Notes/EmailImprovements.php)
- [plugins/woocommerce/src/Internal/DependencyManagement/RuntimeContainer.php](plugins/woocommerce/src/Internal/DependencyManagement/RuntimeContainer.php)
- [plugins/woocommerce/src/Internal/README.md](plugins/woocommerce/src/Internal/README.md)
- [plugins/woocommerce/src/Internal/Utilities/BlocksUtil.php](plugins/woocommerce/src/Internal/Utilities/BlocksUtil.php)
- [plugins/woocommerce/src/Proxies/LegacyProxy.php](plugins/woocommerce/src/Proxies/LegacyProxy.php)
- [plugins/woocommerce/src/README.md](plugins/woocommerce/src/README.md)
- [plugins/woocommerce/templates/emails/plain/admin-new-order.php](plugins/woocommerce/templates/emails/plain/admin-new-order.php)
- [plugins/woocommerce/tests/Tools/DependencyManagement/MockableLegacyProxy.php](plugins/woocommerce/tests/Tools/DependencyManagement/MockableLegacyProxy.php)
- [plugins/woocommerce/tests/legacy/framework/class-wc-unit-test-case.php](plugins/woocommerce/tests/legacy/framework/class-wc-unit-test-case.php)
- [plugins/woocommerce/tests/legacy/mockable-functions.php](plugins/woocommerce/tests/legacy/mockable-functions.php)
- [plugins/woocommerce/tests/legacy/unit-tests/woocommerce-admin/features/onboarding-tasks/task-list.php](plugins/woocommerce/tests/legacy/unit-tests/woocommerce-admin/features/onboarding-tasks/task-list.php)
- [plugins/woocommerce/tests/php/includes/class-wc-importer-tracking-test.php](plugins/woocommerce/tests/php/includes/class-wc-importer-tracking-test.php)
- [plugins/woocommerce/tests/php/includes/class-wc-products-tracking-test.php](plugins/woocommerce/tests/php/includes/class-wc-products-tracking-test.php)
- [plugins/woocommerce/tests/php/includes/class-wc-settings-tracking-test.php](plugins/woocommerce/tests/php/includes/class-wc-settings-tracking-test.php)
- [plugins/woocommerce/tests/php/includes/class-wc-tracker-test.php](plugins/woocommerce/tests/php/includes/class-wc-tracker-test.php)
- [plugins/woocommerce/tests/php/includes/class-wc-tracks-test.php](plugins/woocommerce/tests/php/includes/class-wc-tracks-test.php)
- [plugins/woocommerce/tests/php/includes/tracks/class-wc-tracks-client-test.php](plugins/woocommerce/tests/php/includes/tracks/class-wc-tracks-client-test.php)
- [plugins/woocommerce/tests/php/src/Blocks/DependencyDetectionTest.php](plugins/woocommerce/tests/php/src/Blocks/DependencyDetectionTest.php)
- [plugins/woocommerce/tests/php/src/Internal/DependencyManagement/RuntimeContainerTest.php](plugins/woocommerce/tests/php/src/Internal/DependencyManagement/RuntimeContainerTest.php)
- [plugins/woocommerce/tests/php/src/Internal/Utilities/BlocksUtilTest.php](plugins/woocommerce/tests/php/src/Internal/Utilities/BlocksUtilTest.php)
- [plugins/woocommerce/tests/php/src/Proxies/ClassThatDependsOnLegacyCodeTest.php](plugins/woocommerce/tests/php/src/Proxies/ClassThatDependsOnLegacyCodeTest.php)
- [plugins/woocommerce/tests/php/src/Proxies/ExampleClasses/ClassWithNonWooNamespace.php](plugins/woocommerce/tests/php/src/Proxies/ExampleClasses/ClassWithNonWooNamespace.php)
- [plugins/woocommerce/tests/php/src/Proxies/LegacyProxyTest.php](plugins/woocommerce/tests/php/src/Proxies/LegacyProxyTest.php)

</details>



WooCommerce includes robust systems for monitoring usage, tracking user interactions, and collecting system data to improve the platform. These systems are divided into two primary mechanisms: the **WC_Tracker** for high-level system snapshots and the **Tracks** system for real-time event logging.

## System Overview

The telemetry architecture bridges PHP-side data collection with remote APIs. While `WC_Tracker` focuses on periodic snapshots of the store's state, `WC_Tracks` handles granular user actions. Both systems respect user privacy and require explicit opt-in via the onboarding wizard or settings.

### Telemetry Entity Mapping

The following diagram maps the logical telemetry concepts to their specific implementations in the codebase.

**Telemetry Component Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Usage Tracking"]
        B["Event Tracking"]
        C["Remote Logging"]
    end

    subgraph "Code Entity Space"
        A --> WC_Tracker["class WC_Tracker"]
        B --> WC_Tracks["class WC_Tracks"]
        B --> WC_Site_Tracking["class WC_Site_Tracking"]
        C --> WC_Logger["class WC_Logger"]
    end

    WC_Tracker -- "Sends Data to" --> API["tracking.woocommerce.com"]
    WC_Tracks -- "Sends Data to" --> Pixel["stats.wp.com/w.js"]

    style WC_Tracker stroke-width:2px
    style WC_Tracks stroke-width:2px
    style WC_Site_Tracking stroke-width:2px
```
**Sources:** [plugins/woocommerce/includes/class-wc-tracker.php:29-37](), [plugins/woocommerce/includes/tracks/class-wc-tracks.php:11-16](), [plugins/woocommerce/includes/tracks/class-wc-site-tracking.php:13-19]()

---

## Usage Tracking (WC_Tracker)

`WC_Tracker` is responsible for collecting aggregate data about the WooCommerce installation. This includes version information, active plugins, store settings, and general counts (products, orders, users).

*   **Frequency**: By default, data is sent once per week via a scheduled cron job [plugins/woocommerce/includes/class-wc-tracker.php:43-65]().
*   **Data Points**: It gathers theme info, server environment (PHP/MySQL versions), and active payment gateways [plugins/woocommerce/includes/class-wc-tracker.php:143-200]().
*   **Endpoint**: Data is POSTed to `https://tracking.woocommerce.com/v1/` [plugins/woocommerce/includes/class-wc-tracker.php:37-37]().

For a detailed breakdown of collected data and the opt-in mechanism, see **[WC_Tracker and Usage Data](#17.1)**.

---

## Tracks Event System

The Tracks system records specific user actions (e.g., "product_edit", "settings_view") to understand how the interface is used. It operates on both the server-side (PHP) and client-side (JavaScript).

### Event Flow and Logic

```mermaid
graph LR
    subgraph "PHP Context"
        PHP_Event["WC_Tracks::record_event()"] --> PHP_Obj["WC_Tracks_Event"]
        PHP_Obj --> PHP_Client["WC_Tracks_Client"]
    end

    subgraph "Browser Context"
        JS_Event["window.wcTracks.recordEvent()"] --> JS_Pixel["stats.wp.com/w.js"]
    end

    PHP_Client -- "HTTP POST" --> Remote["Automattic Tracks API"]
    JS_Pixel -- "Image Request" --> Remote
```
**Sources:** [plugins/woocommerce/includes/tracks/class-wc-tracks.php:119-142](), [plugins/woocommerce/includes/tracks/class-wc-site-tracking.php:117-135](), [plugins/woocommerce/includes/tracks/class-wc-tracks-event.php:57-63]()

### Key Components
*   **WC_Tracks**: The main PHP interface for recording events [plugins/woocommerce/includes/tracks/class-wc-tracks.php:11-12]().
*   **WC_Site_Tracking**: Manages the initialization of tracking scripts and the frontend `window.wcTracks` object [plugins/woocommerce/includes/tracks/class-wc-site-tracking.php:13-14]().
*   **Domain Specific Trackers**: Specialized classes like `WC_Products_Tracking` hook into WordPress actions (e.g., `edit_post`, `created_product_cat`) to trigger events automatically [plugins/woocommerce/includes/tracks/events/class-wc-products-tracking.php:36-49]().

For implementation details and event naming conventions, see **[Tracks Event System](#17.2)**.

---

## Remote Logging

WooCommerce supports remote logging for debugging critical issues in production environments, primarily used within the Beta Tester plugin or specific opt-in debugging scenarios. This allows developers to receive error logs directly from a site to identify edge-case failures.

*   **Integration**: Managed via `WC_Logger` and specialized handlers.
*   **Security**: Requires explicit permission and often utilizes the `WC_Helper` connection for authenticated data transfer.

For more information on the logging infrastructure, see the **[Logging System](#10.4)** section of the Admin Interface documentation.

---

## Summary Table

| System | Primary Class | Data Type | Transport |
| :--- | :--- | :--- | :--- |
| **Usage Tracking** | `WC_Tracker` | Snapshot (Aggregates) | Async POST to WooCommerce API |
| **Event Tracking** | `WC_Tracks` | Behavioral (Actions) | Pixel request / Tracks Client |
| **Site Identity** | `WC_Tracks_Client` | Identity (Store ID) | Encrypted headers/params |

**Sources:** [plugins/woocommerce/includes/class-wc-tracker.php:79-92](), [plugins/woocommerce/includes/tracks/class-wc-tracks.php:182-199](), [plugins/woocommerce/includes/tracks/class-wc-tracks-event.php:118-135]()

---

