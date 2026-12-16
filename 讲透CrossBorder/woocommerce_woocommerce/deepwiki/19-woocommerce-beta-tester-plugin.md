<!-- source: DeepWiki mcp.deepwiki.com · repo woocommerce/woocommerce · page 19 WooCommerce Beta Tester Plugin · fetched 2026-11-17 -->

# WooCommerce Beta Tester Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/woocommerce-beta-tester/.distignore](plugins/woocommerce-beta-tester/.distignore)
- [plugins/woocommerce-beta-tester/.eslintignore](plugins/woocommerce-beta-tester/.eslintignore)
- [plugins/woocommerce-beta-tester/.eslintrc](plugins/woocommerce-beta-tester/.eslintrc)
- [plugins/woocommerce-beta-tester/.gitignore](plugins/woocommerce-beta-tester/.gitignore)
- [plugins/woocommerce-beta-tester/NEXT_CHANGELOG.md](plugins/woocommerce-beta-tester/NEXT_CHANGELOG.md)
- [plugins/woocommerce-beta-tester/assets/css/admin.css](plugins/woocommerce-beta-tester/assets/css/admin.css)
- [plugins/woocommerce-beta-tester/assets/js/version-information.js](plugins/woocommerce-beta-tester/assets/js/version-information.js)
- [plugins/woocommerce-beta-tester/assets/js/version-information.min.js](plugins/woocommerce-beta-tester/assets/js/version-information.min.js)
- [plugins/woocommerce-beta-tester/assets/js/version-picker.js](plugins/woocommerce-beta-tester/assets/js/version-picker.js)
- [plugins/woocommerce-beta-tester/assets/js/version-picker.min.js](plugins/woocommerce-beta-tester/assets/js/version-picker.min.js)
- [plugins/woocommerce-beta-tester/bin/build-zip.sh](plugins/woocommerce-beta-tester/bin/build-zip.sh)
- [plugins/woocommerce-beta-tester/changelog.txt](plugins/woocommerce-beta-tester/changelog.txt)
- [plugins/woocommerce-beta-tester/changelog/.gitkeep](plugins/woocommerce-beta-tester/changelog/.gitkeep)
- [plugins/woocommerce-beta-tester/changelog/55796-add-54370-hide_flat_rate_when_free](plugins/woocommerce-beta-tester/changelog/55796-add-54370-hide_flat_rate_when_free)
- [plugins/woocommerce-beta-tester/changelog/fix-beta-tester-delete-option-error](plugins/woocommerce-beta-tester/changelog/fix-beta-tester-delete-option-error)
- [plugins/woocommerce-beta-tester/changelog/update-switch-version-button-location](plugins/woocommerce-beta-tester/changelog/update-switch-version-button-location)
- [plugins/woocommerce-beta-tester/composer.json](plugins/woocommerce-beta-tester/composer.json)
- [plugins/woocommerce-beta-tester/composer.lock](plugins/woocommerce-beta-tester/composer.lock)
- [plugins/woocommerce-beta-tester/includes/class-wc-beta-tester-admin-assets.php](plugins/woocommerce-beta-tester/includes/class-wc-beta-tester-admin-assets.php)
- [plugins/woocommerce-beta-tester/includes/class-wc-beta-tester-admin-menus.php](plugins/woocommerce-beta-tester/includes/class-wc-beta-tester-admin-menus.php)
- [plugins/woocommerce-beta-tester/includes/class-wc-beta-tester-channel.php](plugins/woocommerce-beta-tester/includes/class-wc-beta-tester-channel.php)
- [plugins/woocommerce-beta-tester/includes/class-wc-beta-tester-import-export.php](plugins/woocommerce-beta-tester/includes/class-wc-beta-tester-import-export.php)
- [plugins/woocommerce-beta-tester/includes/class-wc-beta-tester-plugin-upgrader.php](plugins/woocommerce-beta-tester/includes/class-wc-beta-tester-plugin-upgrader.php)
- [plugins/woocommerce-beta-tester/includes/class-wc-beta-tester-version-picker.php](plugins/woocommerce-beta-tester/includes/class-wc-beta-tester-version-picker.php)
- [plugins/woocommerce-beta-tester/includes/class-wc-beta-tester.php](plugins/woocommerce-beta-tester/includes/class-wc-beta-tester.php)
- [plugins/woocommerce-beta-tester/includes/wc-beta-tester-settings-list.php](plugins/woocommerce-beta-tester/includes/wc-beta-tester-settings-list.php)
- [plugins/woocommerce-beta-tester/package.json](plugins/woocommerce-beta-tester/package.json)
- [plugins/woocommerce-beta-tester/phpcs.xml](plugins/woocommerce-beta-tester/phpcs.xml)
- [plugins/woocommerce-beta-tester/plugin.php](plugins/woocommerce-beta-tester/plugin.php)
- [plugins/woocommerce-beta-tester/src/admin-notes/add-note.js](plugins/woocommerce-beta-tester/src/admin-notes/add-note.js)
- [plugins/woocommerce-beta-tester/src/admin-notes/admin-notes.js](plugins/woocommerce-beta-tester/src/admin-notes/admin-notes.js)
- [plugins/woocommerce-beta-tester/src/admin-notes/delete-all-notes.js](plugins/woocommerce-beta-tester/src/admin-notes/delete-all-notes.js)
- [plugins/woocommerce-beta-tester/src/app/index.js](plugins/woocommerce-beta-tester/src/app/index.js)
- [plugins/woocommerce-beta-tester/src/index.js](plugins/woocommerce-beta-tester/src/index.js)
- [plugins/woocommerce-beta-tester/src/remote-logging/constants.ts](plugins/woocommerce-beta-tester/src/remote-logging/constants.ts)
- [plugins/woocommerce-beta-tester/src/remote-logging/index.tsx](plugins/woocommerce-beta-tester/src/remote-logging/index.tsx)
- [plugins/woocommerce-beta-tester/src/remote-logging/register-exception-filter.tsx](plugins/woocommerce-beta-tester/src/remote-logging/register-exception-filter.tsx)
- [plugins/woocommerce-beta-tester/src/rest-api-filters/data/actions.js](plugins/woocommerce-beta-tester/src/rest-api-filters/data/actions.js)
- [plugins/woocommerce-beta-tester/src/rest-api-filters/index.js](plugins/woocommerce-beta-tester/src/rest-api-filters/index.js)
- [plugins/woocommerce-beta-tester/src/tools/commands/disable-email.js](plugins/woocommerce-beta-tester/src/tools/commands/disable-email.js)
- [plugins/woocommerce-beta-tester/webpack.config.js](plugins/woocommerce-beta-tester/webpack.config.js)
- [plugins/woocommerce-beta-tester/woocommerce-beta-tester.php](plugins/woocommerce-beta-tester/woocommerce-beta-tester.php)
- [plugins/woocommerce/includes/admin/settings/class-wc-settings-shipping.php](plugins/woocommerce/includes/admin/settings/class-wc-settings-shipping.php)
- [plugins/woocommerce/tests/php/includes/settings/class-wc-settings-shipping-test.php](plugins/woocommerce/tests/php/includes/settings/class-wc-settings-shipping-test.php)

</details>



The `woocommerce-beta-tester` plugin is a developer-focused utility within the WooCommerce monorepo designed to facilitate the testing of pre-release versions of WooCommerce. It allows developers and testers to switch between different release channels (Stable, Beta, RC), pick specific historical versions, and utilize specialized debugging tools like remote logging simulation and settings import/export.

## Overview and Purpose

The primary role of the Beta Tester plugin is to replace the installed version of WooCommerce with a version from a selected release channel or a specific tag from the WordPress.org repository [plugins/woocommerce-beta-tester/woocommerce-beta-tester.php:3-6](). It is intended strictly for development and staging environments.

### Key Capabilities
*   **Version Switching:** Easily move between Stable, Beta, and RC versions [plugins/woocommerce-beta-tester/includes/class-wc-beta-tester.php:162-178]().
*   **Version Picker:** A UI to select and install any historical tag of WooCommerce [plugins/woocommerce-beta-tester/includes/class-wc-beta-tester-version-picker.php:13-112]().
*   **Developer Tooling:** Includes an "Admin Test Helper" that provides tools for resetting onboarding, simulating errors, and managing feature flags [plugins/woocommerce-beta-tester/woocommerce-beta-tester.php:101-124]().
*   **Live Branches:** Functionality to install WooCommerce directly from GitHub branches [plugins/woocommerce-beta-tester/woocommerce-beta-tester.php:181-182]().

## System Architecture

The plugin is bootstrapped via `woocommerce-beta-tester.php`, which ensures WooCommerce is active before initializing the core Beta Tester logic [plugins/woocommerce-beta-tester/woocommerce-beta-tester.php:50-78](). It utilizes a singleton pattern for its main controller class.

### Code Entity Map: Core Components

The following diagram maps the logical features of the plugin to their respective PHP classes and entry points.

```mermaid
graph TD
    subgraph "Plugin Entry"
        Entry["woocommerce-beta-tester.php"]
    end

    subgraph "Core Logic"
        Main["WC_Beta_Tester"]
        UP["WC_Beta_Tester_Plugin_Upgrader"]
    end

    subgraph "Admin Interface"
        Menus["WC_Beta_Tester_Admin_Menus"]
        VP["WC_Beta_Tester_Version_Picker"]
        IE["WC_Beta_Tester_Import_Export"]
    end

    Entry -->|"Initializes"| Main
    Main -->|"Loads"| Menus
    Main -->|"Loads"| VP
    VP -->|"Uses"| UP
    Entry -->|"Loads"| IE
```
**Sources:** [plugins/woocommerce-beta-tester/woocommerce-beta-tester.php:50-72](), [plugins/woocommerce-beta-tester/includes/class-wc-beta-tester.php:117-121](), [plugins/woocommerce-beta-tester/includes/class-wc-beta-tester-version-picker.php:52-67]().

## Detailed Components

### Version Management
The plugin interacts with the WordPress.org API to fetch available versions of WooCommerce [plugins/woocommerce-beta-tester/includes/class-wc-beta-tester.php:94-100](). It overrides the standard plugin update transient to present pre-release versions as available updates [plugins/woocommerce-beta-tester/includes/class-wc-beta-tester.php:256-280]().

For details on the version selection logic and upgrader implementation, see **[Beta Tester Architecture](#19.1)**.

### Admin Test Helper
The plugin enqueues a significant JavaScript application (`build/index.js`) into the WooCommerce Admin interface [plugins/woocommerce-beta-tester/woocommerce-beta-tester.php:83-108](). This "Admin Test Helper" provides a React-based UI for:
*   Toggling WooCommerce feature flags.
*   Simulating remote logging events.
*   Resetting onboarding wizards and store profiles.

For details on the REST API endpoints supporting these tools and the userscripts, see **[Beta Tester API and Userscripts](#19.2)**.

### Import/Export Utility
The `WC_Beta_Tester_Import_Export` class allows developers to snapshot WooCommerce settings into a JSON file and restore them on different sites [plugins/woocommerce-beta-tester/includes/class-wc-beta-tester-import-export.php:13-113](). This is useful for reproducing bugs that depend on specific configurations.

### Code Entity Map: Build and Assets

This diagram illustrates how the plugin's frontend assets are organized and enqueued.

```mermaid
graph LR
    subgraph "Source (JS/TS)"
        SRC["src/index.js"]
        RL["src/remote-logging/"]
        AF["src/rest-api-filters/"]
    end

    subgraph "Build Process"
        WPK["webpack.config.js"]
        UGL["pnpm uglify"]
    end

    subgraph "Distribution"
        BJS["build/index.js"]
        BCSS["build/index.css"]
        AJS["assets/js/version-information.js"]
    end

    SRC --> WPK --> BJS
    BJS -.->|"Enqueued by"| PHP["add_extension_register_script()"]
```
**Sources:** [plugins/woocommerce-beta-tester/package.json:65-91](), [plugins/woocommerce-beta-tester/woocommerce-beta-tester.php:83-124](), [plugins/woocommerce-beta-tester/webpack.config.js]().

## Related Pages
*   **[Beta Tester Architecture](#19.1):** Deep dive into the `WC_Beta_Tester` class, version picking mechanics, and the custom upgrader skin.
*   **[Beta Tester API and Userscripts](#19.2):** Technical documentation for the REST API controllers and the JavaScript-based developer tools.

---

