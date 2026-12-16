<!-- source: DeepWiki mcp.deepwiki.com · repo woocommerce/woocommerce · page 14 Onboarding and Marketplace · fetched 2026-11-17 -->

# Onboarding and Marketplace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/woocommerce/client/admin/client/activity-panel/activity-panel.js](plugins/woocommerce/client/admin/client/activity-panel/activity-panel.js)
- [plugins/woocommerce/client/admin/client/activity-panel/display-options/icons/display.js](plugins/woocommerce/client/admin/client/activity-panel/display-options/icons/display.js)
- [plugins/woocommerce/client/admin/client/activity-panel/style.scss](plugins/woocommerce/client/admin/client/activity-panel/style.scss)
- [plugins/woocommerce/client/admin/client/header/embed.tsx](plugins/woocommerce/client/admin/client/header/embed.tsx)
- [plugins/woocommerce/client/admin/client/header/index.tsx](plugins/woocommerce/client/admin/client/header/index.tsx)
- [plugins/woocommerce/client/admin/client/header/shared.tsx](plugins/woocommerce/client/admin/client/header/shared.tsx)
- [plugins/woocommerce/client/admin/client/header/style.scss](plugins/woocommerce/client/admin/client/header/style.scss)
- [plugins/woocommerce/client/admin/client/header/test/shared.test.js](plugins/woocommerce/client/admin/client/header/test/shared.test.js)
- [plugins/woocommerce/client/admin/client/marketplace/components/constants.ts](plugins/woocommerce/client/admin/client/marketplace/components/constants.ts)
- [plugins/woocommerce/client/admin/client/marketplace/components/header-account/header-account.scss](plugins/woocommerce/client/admin/client/marketplace/components/header-account/header-account.scss)
- [plugins/woocommerce/client/admin/client/marketplace/components/header-account/header-account.tsx](plugins/woocommerce/client/admin/client/marketplace/components/header-account/header-account.tsx)
- [plugins/woocommerce/client/admin/client/marketplace/components/header/header.scss](plugins/woocommerce/client/admin/client/marketplace/components/header/header.scss)
- [plugins/woocommerce/client/admin/client/marketplace/components/my-subscriptions/constants.ts](plugins/woocommerce/client/admin/client/marketplace/components/my-subscriptions/constants.ts)
- [plugins/woocommerce/client/admin/client/marketplace/components/my-subscriptions/error-utils.ts](plugins/woocommerce/client/admin/client/marketplace/components/my-subscriptions/error-utils.ts)
- [plugins/woocommerce/client/admin/client/marketplace/components/my-subscriptions/my-subscriptions-account.tsx](plugins/woocommerce/client/admin/client/marketplace/components/my-subscriptions/my-subscriptions-account.tsx)
- [plugins/woocommerce/client/admin/client/marketplace/components/my-subscriptions/my-subscriptions.tsx](plugins/woocommerce/client/admin/client/marketplace/components/my-subscriptions/my-subscriptions.tsx)
- [plugins/woocommerce/client/admin/client/marketplace/components/my-subscriptions/table/actions/connect-button.tsx](plugins/woocommerce/client/admin/client/marketplace/components/my-subscriptions/table/actions/connect-button.tsx)
- [plugins/woocommerce/client/admin/client/marketplace/components/search/search.scss](plugins/woocommerce/client/admin/client/marketplace/components/search/search.scss)
- [plugins/woocommerce/client/admin/client/marketplace/components/tabs/tabs.scss](plugins/woocommerce/client/admin/client/marketplace/components/tabs/tabs.scss)
- [plugins/woocommerce/client/admin/client/marketplace/utils/functions.tsx](plugins/woocommerce/client/admin/client/marketplace/utils/functions.tsx)
- [plugins/woocommerce/client/admin/client/settings-payments/components/header/header.scss](plugins/woocommerce/client/admin/client/settings-payments/components/header/header.scss)
- [plugins/woocommerce/client/admin/client/settings-payments/settings-payments-body.scss](plugins/woocommerce/client/admin/client/settings-payments/settings-payments-body.scss)
- [plugins/woocommerce/client/admin/client/task-lists/index.ts](plugins/woocommerce/client/admin/client/task-lists/index.ts)
- [plugins/woocommerce/includes/admin/class-wc-admin-addons.php](plugins/woocommerce/includes/admin/class-wc-admin-addons.php)
- [plugins/woocommerce/includes/admin/helper/class-wc-helper-admin.php](plugins/woocommerce/includes/admin/helper/class-wc-helper-admin.php)
- [plugins/woocommerce/includes/admin/helper/class-wc-helper-subscriptions-api.php](plugins/woocommerce/includes/admin/helper/class-wc-helper-subscriptions-api.php)
- [plugins/woocommerce/includes/admin/helper/class-wc-helper-updater.php](plugins/woocommerce/includes/admin/helper/class-wc-helper-updater.php)
- [plugins/woocommerce/includes/admin/helper/class-wc-helper.php](plugins/woocommerce/includes/admin/helper/class-wc-helper.php)
- [plugins/woocommerce/includes/admin/helper/class-wc-woo-helper-connection.php](plugins/woocommerce/includes/admin/helper/class-wc-woo-helper-connection.php)
- [plugins/woocommerce/src/Admin/API/Notice.php](plugins/woocommerce/src/Admin/API/Notice.php)
- [plugins/woocommerce/src/Admin/API/OnboardingPlugins.php](plugins/woocommerce/src/Admin/API/OnboardingPlugins.php)
- [plugins/woocommerce/src/Admin/API/Options.php](plugins/woocommerce/src/Admin/API/Options.php)
- [plugins/woocommerce/src/Admin/Features/OnboardingTasks/Task.php](plugins/woocommerce/src/Admin/Features/OnboardingTasks/Task.php)
- [plugins/woocommerce/src/Admin/Features/OnboardingTasks/TaskList.php](plugins/woocommerce/src/Admin/Features/OnboardingTasks/TaskList.php)
- [plugins/woocommerce/src/Admin/Features/OnboardingTasks/TaskLists.php](plugins/woocommerce/src/Admin/Features/OnboardingTasks/TaskLists.php)
- [plugins/woocommerce/src/Admin/Features/OnboardingTasks/Tasks/Appearance.php](plugins/woocommerce/src/Admin/Features/OnboardingTasks/Tasks/Appearance.php)
- [plugins/woocommerce/src/Admin/Features/OnboardingTasks/Tasks/Products.php](plugins/woocommerce/src/Admin/Features/OnboardingTasks/Tasks/Products.php)
- [plugins/woocommerce/src/Admin/Features/OnboardingTasks/Tasks/Tax.php](plugins/woocommerce/src/Admin/Features/OnboardingTasks/Tasks/Tax.php)
- [plugins/woocommerce/src/Admin/PluginsHelper.php](plugins/woocommerce/src/Admin/PluginsHelper.php)
- [plugins/woocommerce/src/Admin/PluginsInstallLoggers/AsyncPluginsInstallLogger.php](plugins/woocommerce/src/Admin/PluginsInstallLoggers/AsyncPluginsInstallLogger.php)
- [plugins/woocommerce/src/Admin/PluginsInstallLoggers/PluginsInstallLogger.php](plugins/woocommerce/src/Admin/PluginsInstallLoggers/PluginsInstallLogger.php)
- [plugins/woocommerce/src/Internal/Admin/Marketplace.php](plugins/woocommerce/src/Internal/Admin/Marketplace.php)
- [plugins/woocommerce/tests/php/src/Admin/API/OnboardingPluginsTest.php](plugins/woocommerce/tests/php/src/Admin/API/OnboardingPluginsTest.php)

</details>



The WooCommerce onboarding and marketplace systems provide the initial setup framework for new merchants and a integrated platform for discovering and managing extensions. These systems bridge the gap between the core WooCommerce plugin and the broader ecosystem of services and add-ons available via WooCommerce.com.

## Onboarding and Task Lists

The onboarding experience is centered around the **Core Profiler** and **Task Lists**. This system guides users through essential configuration steps such as adding products, setting up payments, and configuring tax settings.

### Core Architecture
The system is built on a hierarchical structure of lists and individual tasks:
*   **`TaskLists`**: The primary controller that manages the registration and initialization of various task lists (e.g., `setup`, `extended`) [plugins/woocommerce/src/Admin/Features/OnboardingTasks/TaskLists.php:15-118]().
*   **`TaskList`**: Represents a collection of tasks. It handles visibility logic, completion tracking, and persistent storage of "hidden" or "completed" states in the WordPress options table [plugins/woocommerce/src/Admin/Features/OnboardingTasks/TaskList.php:14-154]().
*   **`Task`**: The base class for individual onboarding steps (e.g., `Products`, `Payments`, `Shipping`). Each task defines its own completion criteria and action URLs [plugins/woocommerce/src/Admin/Features/OnboardingTasks/Tasks/Products.php:13-98]().

### Data Synchronization
The merchant's progress is tracked via the `OnboardingProfile` API, which stores business details and setup status [plugins/woocommerce/src/Admin/API/OnboardingPlugins.php:24-37]().

For details on specific task implementations and the profiler flow, see **[Onboarding Tasks and Core Profiler](#14.1)**.

---

## Extension Marketplace and Helper

The Marketplace (formerly Add-ons) is an in-app interface for browsing, purchasing, and managing WooCommerce extensions. It is powered by the **WC_Helper** system, which manages the secure connection between the local store and WooCommerce.com.

### Marketplace Components
*   **`WC_Admin_Addons`**: Manages the server-side logic for fetching featured products, categories, and sections from the WooCommerce.com API [plugins/woocommerce/includes/admin/class-wc-admin-addons.php:20-105]().
*   **`Marketplace` (Internal)**: Handles the registration of the "Extensions" admin pages and enqueues necessary scripts for the React-based marketplace UI [plugins/woocommerce/src/Internal/Admin/Marketplace.php:14-67]().
*   **`PluginsHelper`**: A utility class used to install, activate, and check the status of plugins programmatically during onboarding or marketplace interactions [plugins/woocommerce/src/Admin/PluginsHelper.php:33-155]().

### Subscription Management
The **`WC_Helper`** acts as the bridge for authentication and subscription data. It handles:
*   **Connection**: Establishing the OAuth-like link to a WooCommerce.com account [plugins/woocommerce/includes/admin/helper/class-wc-helper.php:172-185]().
*   **Updates**: Intercepting WordPress core update transients to provide packages for premium extensions [plugins/woocommerce/includes/admin/helper/class-wc-helper-updater.php:21-136]().
*   **REST API**: Exposing endpoints for the frontend to refresh subscriptions and connect/disconnect product keys [plugins/woocommerce/includes/admin/helper/class-wc-helper-subscriptions-api.php:18-128]().

For details on subscription management and the plugin installation system, see **[Extension Marketplace and Helper](#14.2)**.

---

## System Integration Diagram

The following diagram illustrates the relationship between the Onboarding Task system and the Marketplace/Helper infrastructure.

### Onboarding to Marketplace Flow
```mermaid
graph TD
    subgraph "Onboarding Space"
        TL["TaskLists (PHP)"] -- "contains" --> T["Task (e.g. Products)"]
        T -- "triggers" --> PH["PluginsHelper"]
    end

    subgraph "Marketplace Space"
        M["Marketplace Controller"] -- "renders" --> MUI["Marketplace React UI"]
        MUI -- "requests" --> SAPI["Subscriptions API"]
    end

    subgraph "Core Helper Engine"
        PH -- "calls" --> H["WC_Helper"]
        SAPI -- "proxies to" --> H
        H -- "authenticates" --> WCC["WooCommerce.com API"]
        H -- "manages" --> U["WC_Helper_Updater"]
    end

    U -- "filters" --> WPT["WP Update Transients"]
```
**Sources:** [plugins/woocommerce/src/Admin/Features/OnboardingTasks/TaskLists.php](), [plugins/woocommerce/src/Admin/PluginsHelper.php](), [plugins/woocommerce/includes/admin/helper/class-wc-helper.php](), [plugins/woocommerce/includes/admin/helper/class-wc-helper-updater.php]()

---

## Data Entities and Code Mapping

| System Name | Code Entity (Class/File) | Responsibility |
| :--- | :--- | :--- |
| **Task List Registry** | `TaskLists` | Global registry and initialization of onboarding lists [plugins/woocommerce/src/Admin/Features/OnboardingTasks/TaskLists.php:15]() |
| **Marketplace API** | `WC_Admin_Addons` | Interface for fetching remote extension data [plugins/woocommerce/includes/admin/class-wc-admin-addons.php:20]() |
| **Plugin Installer** | `PluginsHelper` | Handles async/sync installation and activation of plugins [plugins/woocommerce/src/Admin/PluginsHelper.php:33]() |
| **Connection Manager**| `WC_Helper` | Main entry point for site-to-cloud account connection [plugins/woocommerce/includes/admin/helper/class-wc-helper.php:21]() |
| **Update Interceptor** | `WC_Helper_Updater` | Hooks into `pre_set_site_transient_update_plugins` for premium updates [plugins/woocommerce/includes/admin/helper/class-wc-helper-updater.php:21]() |

### Code Entity Association Diagram

```mermaid
classDiagram
    class WC_Helper {
        +is_site_connected()
        +get_subscription_list_data()
        +refresh_helper_subscriptions()
    }
    class PluginsHelper {
        +install_plugins()
        +activate_plugins()
        +is_plugin_installed()
    }
    class TaskLists {
        +init_default_lists()
        +add_task()
    }
    class WC_Helper_Subscriptions_API {
        +register_rest_routes()
        +get_subscriptions()
    }
    
    WC_Helper_Subscriptions_API --> WC_Helper : uses
    TaskLists --> PluginsHelper : uses for plugin tasks
    WC_Helper --> WC_Helper_Updater : provides data to
```
**Sources:** [plugins/woocommerce/includes/admin/helper/class-wc-helper.php](), [plugins/woocommerce/src/Admin/PluginsHelper.php](), [plugins/woocommerce/src/Admin/Features/OnboardingTasks/TaskLists.php](), [plugins/woocommerce/includes/admin/helper/class-wc-helper-subscriptions-api.php]()

---

