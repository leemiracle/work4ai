<!-- source: DeepWiki mcp.deepwiki.com · repo bagisto/bagisto · page 9 Admin Panel · fetched 2026-11-17 -->

# Admin Panel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/Webkul/Admin/src/Resources/views/components/layouts/anonymous.blade.php](packages/Webkul/Admin/src/Resources/views/components/layouts/anonymous.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/layouts/header/index.blade.php](packages/Webkul/Admin/src/Resources/views/components/layouts/header/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/layouts/index.blade.php](packages/Webkul/Admin/src/Resources/views/components/layouts/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/layouts/sidebar/index.blade.php](packages/Webkul/Admin/src/Resources/views/components/layouts/sidebar/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/layouts/tabs.blade.php](packages/Webkul/Admin/src/Resources/views/components/layouts/tabs.blade.php)
- [packages/Webkul/Checkout/src/Facades/Cart.php](packages/Webkul/Checkout/src/Facades/Cart.php)
- [packages/Webkul/Core/src/Console/Commands/DownCommand.php](packages/Webkul/Core/src/Console/Commands/DownCommand.php)
- [packages/Webkul/Core/src/Console/Commands/UpCommand.php](packages/Webkul/Core/src/Console/Commands/UpCommand.php)
- [packages/Webkul/Core/src/Facades/Core.php](packages/Webkul/Core/src/Facades/Core.php)
- [packages/Webkul/Core/src/Facades/ElasticSearch.php](packages/Webkul/Core/src/Facades/ElasticSearch.php)
- [packages/Webkul/Core/src/Facades/Menu.php](packages/Webkul/Core/src/Facades/Menu.php)
- [packages/Webkul/Core/src/Menu.php](packages/Webkul/Core/src/Menu.php)
- [packages/Webkul/Core/src/Menu/MenuItem.php](packages/Webkul/Core/src/Menu/MenuItem.php)
- [packages/Webkul/Core/tests/Unit/MenuTest.php](packages/Webkul/Core/tests/Unit/MenuTest.php)
- [packages/Webkul/Shop/src/Resources/views/components/layouts/account/navigation.blade.php](packages/Webkul/Shop/src/Resources/views/components/layouts/account/navigation.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/layouts/index.blade.php](packages/Webkul/Shop/src/Resources/views/components/layouts/index.blade.php)

</details>



## Purpose and Scope

The Admin Panel provides the administrative interface for managing all aspects of a Bagisto e-commerce store. This document covers the high-level architecture, the layout components, and the navigation structure of the admin interface. It serves as a parent page for detailed systems including forms, datagrids, and settings.

For detailed technical specifications, see the following child pages:
- [Admin Forms System](#9.1) — Blade-Vue hybrid forms, validation, and media components.
- [DataGrid System](#9.2) — Table listings, filtering, and mass operations.
- [Menu and Navigation](#9.3) — Sidebar configuration, ACL, and active state management.
- [Admin Settings and Configuration Pages](#9.4) — Store configuration, users, roles, and themes.

## Architecture Overview

The Admin Panel is implemented as a self-contained package at `packages/Webkul/Admin`. It utilizes a hybrid architecture where Laravel Blade templates provide the initial structure and SEO-friendly markup, while Vue.js components handle interactivity, dynamic forms, and complex UI states.

### Admin Panel Layout Architecture

The main entry point for the admin interface is the layout component which organizes the header, sidebar, and content area.

```mermaid
graph TD
    subgraph "Layout System [packages/Webkul/Admin/src/Resources/views/components/layouts/index.blade.php]"
        MAIN_LAYOUT["index.blade.php<br/>(Main Wrapper)"]
        HEADER["x-admin::layouts.header<br/>(Top Bar)"]
        SIDEBAR["x-admin::layouts.sidebar<br/>(Navigation)"]
        TABS["x-admin::layouts.tabs<br/>(3rd Level Menu)"]
        CONTENT["Slot<br/>(Page Content)"]
    end

    subgraph "Header Components [header/index.blade.php]"
        MEGA_SEARCH["v-mega-search<br/>(Global Search)"]
        DARK_MODE["v-dark<br/>(Theme Switcher)"]
        NOTIFS["v-notifications<br/>(Alerts)"]
    end

    subgraph "Navigation Logic [packages/Webkul/Core/src/Menu.php]"
        MENU_SERVICE["Menu Class<br/>getItems('admin')"]
        ACL_CHECK["bouncer()<br/>hasPermission()"]
    end

    MAIN_LAYOUT --> HEADER
    MAIN_LAYOUT --> SIDEBAR
    MAIN_LAYOUT --> TABS
    MAIN_LAYOUT --> CONTENT

    HEADER --> MEGA_SEARCH
    HEADER --> DARK_MODE
    HEADER --> NOTIFS

    SIDEBAR --> MENU_SERVICE
    MENU_SERVICE --> ACL_CHECK
```

**Sources:**
- [packages/Webkul/Admin/src/Resources/views/components/layouts/index.blade.php:1-167]()
- [packages/Webkul/Admin/src/Resources/views/components/layouts/header/index.blade.php:5-140]()
- [packages/Webkul/Admin/src/Resources/views/components/layouts/sidebar/index.blade.php:1-40]()
- [packages/Webkul/Core/src/Menu.php:47-60]()

## Core Navigation Components

The navigation system is driven by the `Webkul\Core\Menu` service, which parses configuration from `menu.php` files across all packages.

### Global Header
The header provides essential tools including:
- **Mega Search**: A Vue-powered global search component `v-mega-search` [packages/Webkul/Admin/src/Resources/views/components/layouts/header/index.blade.php:33-43]().
- **Dark Mode**: Controlled via the `v-dark` component which toggles a `dark_mode` cookie [packages/Webkul/Admin/src/Resources/views/components/layouts/header/index.blade.php:48-54]().
- **Admin Profile**: A dropdown containing account settings and the logout form [packages/Webkul/Admin/src/Resources/views/components/layouts/header/index.blade.php:81-138]().

### Sidebar and Tabs
The sidebar renders the first two levels of the menu, while the tabs component handles the third level.
- **Sidebar**: Uses `v-sidebar-collapse` to allow users to minimize the navigation rail [packages/Webkul/Admin/src/Resources/views/components/layouts/sidebar/index.blade.php:39-100]().
- **Tabs**: Dynamically retrieves children of the currently active menu item to render horizontal navigation [packages/Webkul/Admin/src/Resources/views/components/layouts/tabs.blade.php:1-20]().

**Sources:**
- [packages/Webkul/Admin/src/Resources/views/components/layouts/header/index.blade.php:1-160]()
- [packages/Webkul/Admin/src/Resources/views/components/layouts/sidebar/index.blade.php:1-120]()
- [packages/Webkul/Admin/src/Resources/views/components/layouts/tabs.blade.php:1-20]()

## UI Entity Mapping

This diagram maps natural language interface concepts to their specific code implementations within the Admin package.

```mermaid
graph LR
    subgraph "Interface Concept"
        NAV["Sidebar Navigation"]
        TOP["Top Utility Bar"]
        ANON["Login/Auth Pages"]
        SUBNAV["Horizontal Sub-menu"]
    end

    subgraph "Code Entity Space"
        SIDEBAR_COMP["x-admin::layouts.sidebar<br/>sidebar/index.blade.php"]
        HEADER_COMP["x-admin::layouts.header<br/>header/index.blade.php"]
        ANON_LAYOUT["x-admin::layouts.anonymous<br/>anonymous.blade.php"]
        TAB_COMP["x-admin::layouts.tabs<br/>tabs.blade.php"]
        MENU_MODEL["Webkul\Core\Menu\MenuItem"]
    end

    NAV --- SIDEBAR_COMP
    TOP --- HEADER_COMP
    ANON --- ANON_LAYOUT
    SUBNAV --- TAB_COMP
    SIDEBAR_COMP -. uses .-> MENU_MODEL
    TAB_COMP -. uses .-> MENU_MODEL
```

**Sources:**
- [packages/Webkul/Admin/src/Resources/views/components/layouts/index.blade.php:103-120]()
- [packages/Webkul/Admin/src/Resources/views/components/layouts/anonymous.blade.php:1-116]()
- [packages/Webkul/Core/src/Menu/MenuItem.php:7-21]()

## Key Admin Layouts

Bagisto provides three primary layout components for the admin panel:

| Component | File Path | Usage |
|-----------|-----------|-------|
| `x-admin::layouts` | `.../components/layouts/index.blade.php` | The standard authenticated layout with sidebar and header. |
| `x-admin::layouts.anonymous` | `.../components/layouts/anonymous.blade.php` | Used for login, forgot password, and reset password screens. |
| `x-admin::layouts.header` | `.../components/layouts/header/index.blade.php` | The standalone header component used within the main layout. |

**Sources:**
- [packages/Webkul/Admin/src/Resources/views/components/layouts/index.blade.php:1-167]()
- [packages/Webkul/Admin/src/Resources/views/components/layouts/anonymous.blade.php:1-116]()

## Maintenance Mode Integration
The admin panel provides custom commands to manage maintenance states across different channels. The `Webkul\Core\Console\Commands\DownCommand` and `UpCommand` update the `is_maintenance_on` flag in the `channels` table, which the admin interface respects via middleware.

**Sources:**
- [packages/Webkul/Core/src/Console/Commands/DownCommand.php:27-32]()
- [packages/Webkul/Core/src/Console/Commands/UpCommand.php:27-32]()

---

