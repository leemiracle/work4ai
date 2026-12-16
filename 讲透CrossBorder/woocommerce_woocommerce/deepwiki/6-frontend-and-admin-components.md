<!-- source: DeepWiki mcp.deepwiki.com · repo woocommerce/woocommerce · page 6 Frontend and Admin Components · fetched 2026-11-17 -->

# Frontend and Admin Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/js/components/package.json](packages/js/components/package.json)
- [packages/js/csv-export/package.json](packages/js/csv-export/package.json)
- [packages/js/currency/package.json](packages/js/currency/package.json)
- [packages/js/customer-effort-score/package.json](packages/js/customer-effort-score/package.json)
- [packages/js/data/package.json](packages/js/data/package.json)
- [packages/js/date/package.json](packages/js/date/package.json)
- [packages/js/experimental/package.json](packages/js/experimental/package.json)
- [packages/js/explat/package.json](packages/js/explat/package.json)
- [packages/js/navigation/package.json](packages/js/navigation/package.json)
- [packages/js/notices/package.json](packages/js/notices/package.json)
- [packages/js/number/package.json](packages/js/number/package.json)
- [packages/js/onboarding/package.json](packages/js/onboarding/package.json)
- [plugins/woocommerce-beta-tester/userscripts/wc-live-branches.user.js](plugins/woocommerce-beta-tester/userscripts/wc-live-branches.user.js)
- [plugins/woocommerce/changelog/remove-coming-soon-newsletter-template-flag](plugins/woocommerce/changelog/remove-coming-soon-newsletter-template-flag)
- [plugins/woocommerce/client/admin/client/typings/global.d.ts](plugins/woocommerce/client/admin/client/typings/global.d.ts)
- [plugins/woocommerce/client/admin/config/core.json](plugins/woocommerce/client/admin/config/core.json)
- [plugins/woocommerce/client/admin/config/development.json](plugins/woocommerce/client/admin/config/development.json)
- [plugins/woocommerce/client/blocks/assets/js/blocks/coming-soon/index.tsx](plugins/woocommerce/client/blocks/assets/js/blocks/coming-soon/index.tsx)
- [plugins/woocommerce/client/blocks/assets/js/global.d.ts](plugins/woocommerce/client/blocks/assets/js/global.d.ts)
- [plugins/woocommerce/src/Admin/Features/Features.php](plugins/woocommerce/src/Admin/Features/Features.php)
- [plugins/woocommerce/src/Admin/Features/LaunchYourStore.php](plugins/woocommerce/src/Admin/Features/LaunchYourStore.php)
- [plugins/woocommerce/src/Internal/Admin/Analytics.php](plugins/woocommerce/src/Internal/Admin/Analytics.php)

</details>



## Purpose and Scope

This page offers a high-level overview of WooCommerce's frontend and admin components system. This system delivers the React-based user interfaces for the WordPress admin dashboard as well as block-based editing experiences like product editing and checkout.

The system consists of multiple interrelated JavaScript packages, bundled and integrated into the WooCommerce plugin. These packages collectively provide the UI building blocks, block templates, data stores, and admin features that power the WooCommerce experience in the WordPress admin area.

For detailed technical information on each aspect, please refer to the respective child pages:
- [JavaScript Package Ecosystem](#6.1)
- [Product Block Editor](#6.2)
- [Admin Layout and Components](#6.3)
- [Block Templates System](#6.4)
- [Settings and Admin Notes](#6.5)

---

## Architecture Overview

The frontend and admin UI are decomposed into multiple JavaScript packages primarily located in the `packages/js/` directory, and integrated into the plugin code under `plugins/woocommerce/client/` subfolders.

These packages are built with a modern frontend stack using React and TypeScript, leveraging WordPress's Gutenberg framework and APIs. The UI builds are managed via webpack and Babel, with assets compiled into plugin directories for usage in the WordPress admin.

```mermaid
flowchart TB
    subgraph "WooCommerce Core Plugin"
        PLUGIN["plugins/woocommerce/"]
        CLIENT_ADMIN["client/admin/"]
        CLIENT_BLOCKS["client/blocks/"]
        CLIENT_LEGACY["client/legacy/"]
    end

    subgraph "JavaScript Packages"
        PRODUCT_EDITOR["@woocommerce/product-editor"]
        ADMIN_LAYOUT["@woocommerce/admin-layout"]
        COMPONENTS["@woocommerce/components"]
        BLOCK_TEMPLATES["@woocommerce/block-templates"]
        DATA["@woocommerce/data"]
        NAVIGATION["@woocommerce/navigation"]
        TRACKS["@woocommerce/tracks"]
        EXPERIMENTAL["@woocommerce/experimental"]
        CES["@woocommerce/customer-effort-score"]
        EXPRESSION_EVAL["@woocommerce/expression-evaluation"]
    end

    subgraph "WordPress Dependencies"
        WP_COMPONENTS["@wordpress/components"]
        WP_DATA["@wordpress/data"]
        WP_ELEMENT["@wordpress/element"]
        WP_BLOCK_EDITOR["@wordpress/block-editor"]
        WP_BLOCKS["@wordpress/blocks"]
        WP_CORE_DATA["@wordpress/core-data"]
    end

    subgraph "Build Output"
        ADMIN_BUILD["assets/client/admin/"]
        BLOCKS_BUILD["assets/client/blocks/"]
    end

    CLIENT_ADMIN --> ADMIN_BUILD
    CLIENT_BLOCKS --> BLOCKS_BUILD

    CLIENT_ADMIN --> PRODUCT_EDITOR
    CLIENT_ADMIN --> ADMIN_LAYOUT
    CLIENT_ADMIN --> DATA
    CLIENT_ADMIN --> COMPONENTS

    CLIENT_BLOCKS --> BLOCK_TEMPLATES
    CLIENT_BLOCKS --> COMPONENTS
    CLIENT_BLOCKS --> DATA

    PRODUCT_EDITOR --> BLOCK_TEMPLATES
    PRODUCT_EDITOR --> COMPONENTS
    PRODUCT_EDITOR --> DATA
    PRODUCT_EDITOR --> NAVIGATION
    PRODUCT_EDITOR --> CES
    PRODUCT_EDITOR --> EXPRESSION_EVAL

    ADMIN_LAYOUT --> COMPONENTS

    COMPONENTS --> DATA
    COMPONENTS --> NAVIGATION
    COMPONENTS --> TRACKS
    COMPONENTS --> EXPERIMENTAL

    COMPONENTS --> WP_COMPONENTS
    COMPONENTS --> WP_ELEMENT
    COMPONENTS --> WP_BLOCK_EDITOR
    COMPONENTS --> WP_BLOCKS

    DATA --> WP_DATA
    DATA --> WP_CORE_DATA

    PRODUCT_EDITOR --> WP_BLOCK_EDITOR
    PRODUCT_EDITOR --> WP_BLOCKS
    PRODUCT_EDITOR --> WP_CORE_DATA
```

This architecture shows how the plugin client directories consume and build these workspace packages for admin and block-related features. WordPress official packages provide foundational React components and data stores that WooCommerce extends.

**Sources:**  
[packages/js/product-editor/package.json:1-132](),  
[packages/js/admin-layout/package.json:1-80](),  
[packages/js/block-templates/package.json:1-124](),  
[packages/js/components/package.json:2-146](),  
[packages/js/data/package.json:2-148](),  
[packages/js/navigation/package.json:2-134]()

---

## JavaScript Package Ecosystem

WooCommerce's frontend UI uses a rich set of JavaScript packages managed via `pnpm` workspaces. These packages enable modular development, reuse, and clear separation of concerns.

| Package                      | Purpose                                                  | Location                        |
|------------------------------|----------------------------------------------------------|--------------------------------|
| `@woocommerce/product-editor` | Block-based product editing UI and experimental products app | `packages/js/product-editor/`   |
| `@woocommerce/admin-layout`   | Layout components and page structure for admin pages     | `packages/js/admin-layout/`     |
| `@woocommerce/components`     | Reusable React UI components (buttons, forms, charts)    | `packages/js/components/`       |
| `@woocommerce/block-templates`| Block template registration and rendering system         | `packages/js/block-templates/`  |
| `@woocommerce/data`           | Redux data stores and data fetching utilities             | `packages/js/data/`             |
| `@woocommerce/navigation`    | URL and navigation utilities for admin routing            | `packages/js/navigation/`       |
| `@woocommerce/customer-effort-score` | Components and logic for customer effort surveys       | `packages/js/customer-effort-score/` |
| `@woocommerce/experimental` | Experimental UI components and utilities                   | `packages/js/experimental/`     |
| `@woocommerce/expression-evaluation` | Expression language engine for conditional UI rendering | `packages/js/expression-evaluation/` |

### WordPress Dependencies

WooCommerce UI packages depend on specific pinned versions of WordPress block editor and component packages (e.g. `@wordpress/components`, `@wordpress/data`, etc.) to maintain compatibility. These are managed through syncing tooling, documented at the workspace level.

**Sources:**  
[packages/js/components/package.json:2-146](),  
[packages/js/data/package.json:2-148](),  
[packages/js/customer-effort-score/package.json:2-109](),  
[packages/js/experimental/package.json:2-158](),  
[packages/js/navigation/package.json:2-134]()

---

## Product Block Editor

The Product Block Editor provides a modern, block-based interface for product creation and editing, replacing legacy meta-boxes. It leverages Gutenberg blocks coupled with a block template system to define the editing experience.

```mermaid
flowchart TB
    subgraph "Product Editor Package"
        PE["@woocommerce/product-editor"]
        BLOCK_REG["Block Registry"]
        TEMPLATE_SYS["Block Templates System"]
        PRODUCT_FORM["Product Form Components"]
    end

    subgraph "Dependencies"
        BLOCK_TEMPLATES["@woocommerce/block-templates"]
        COMPONENTS["@woocommerce/components"]
        DATA["@woocommerce/data"]
        WP_BLOCK_EDITOR["@wordpress/block-editor"]
        WP_CORE_DATA["@wordpress/core-data"]
    end

    PE --> BLOCK_REG
    PE --> TEMPLATE_SYS
    PE --> PRODUCT_FORM

    BLOCK_REG --> PRODUCT_FORM
    TEMPLATE_SYS --> BLOCK_TEMPLATES

    PE --> COMPONENTS
    PE --> DATA

    PE --> WP_BLOCK_EDITOR
    PE --> WP_CORE_DATA
```

Key points about the product editor:

- **Block Templates** define standard layouts for product detail sections (General, Pricing, Inventory, Shipping, Attributes, Variations).
- Integration with WordPress core data store and WooCommerce data store enables seamless REST API data synchronization.
- Specialized blocks handle domain-specific fields such as pricing, stock, shipping attributes, and variations.
- Expression evaluation supports conditional UI elements based on product state or type.

This package also powers an experimental product app UI integrated in the admin.

**Sources:**  
[packages/js/product-editor/package.json:1-132](),  
[packages/js/block-templates/package.json:1-124](),  
[plugins/woocommerce/src/Internal/Admin/FeaturePlugin.php:1-218]()

---

## Admin Layout and Components

The `@woocommerce/admin-layout` and `@woocommerce/components` packages provide foundational building blocks used throughout WooCommerce's admin UI.

```mermaid
flowchart TB
    subgraph "Admin Layout Package"
        LAYOUT["@woocommerce/admin-layout"]
        LAYOUT_CTX["Layout Context Provider"]
        HEADER["Header Components"]
        FOOTER["Footer Components"]
    end

    subgraph "Components Package"
        COMPONENTS["@woocommerce/components"]
        TABLES["Table Components"]
        CHARTS["Chart Components"]
        FORMS["Form Controls"]
        FILTERS["Filter Panels"]
        PAGINATION["Pagination Controls"]
        SEARCH["Search Inputs"]
        DATE_PICKER["Date Range Pickers"]
    end

    subgraph "Utility Packages"
        DATA["@woocommerce/data"]
        NAVIGATION["@woocommerce/navigation"]
        CURRENCY["@woocommerce/currency"]
        DATE["@woocommerce/date"]
        CSV_EXPORT["@woocommerce/csv-export"]
    end

    LAYOUT --> COMPONENTS

    COMPONENTS --> TABLES
    COMPONENTS --> CHARTS
    COMPONENTS --> FORMS
    COMPONENTS --> FILTERS
    COMPONENTS --> PAGINATION
    COMPONENTS --> SEARCH
    COMPONENTS --> DATE_PICKER

    COMPONENTS --> DATA
    COMPONENTS --> NAVIGATION
    COMPONENTS --> CURRENCY
    COMPONENTS --> DATE
    COMPONENTS --> CSV_EXPORT
```

Highlights of `@woocommerce/components` UI library:

- Advanced data visualization charts powered by D3 modules.
- Rich form and input controls with improved usability.
- E-commerce specific components like product selectors, badges, and currency formatting.
- Responsive layouts aligned with WordPress admin aesthetics.
- Integration with WordPress `@wordpress/components` for consistency.

This library is core to internal admin pages and experimental interfaces alike.

**Sources:**  
[packages/js/admin-layout/package.json:1-80](),  
[packages/js/components/package.json:2-146](),  
[pnpm-lock.yaml:312-624]()

---

## Block Templates System

The `@woocommerce/block-templates` package manages the registration and rendering of block templates used in admin interfaces, such as product editing screens.

```mermaid
flowchart LR
    PHP_REG["PHP registers templates"] --> TEMPLATE_DATA["Template Data Structure"]
    TEMPLATE_DATA --> TEMPLATE_REG["Templates Registry"]

    TEMPLATE_REG --> BLOCK_TEMPLATES["@woocommerce/block-templates"]
    BLOCK_TEMPLATES --> EXPRESSION_EVAL["@woocommerce/expression-evaluation"]

    WP_BLOCKS["@wordpress/blocks"] --> BLOCK_TEMPLATES
    WP_BLOCK_EDITOR["@wordpress/block-editor"] --> BLOCK_TEMPLATES
    WP_DATA["@wordpress/data"] --> BLOCK_TEMPLATES

    TEMPLATE_REG --> BLOCK_RENDERER["BlockRenderer"]
    EXPRESSION_EVAL --> CONDITION_EVAL["Conditional Visibility Evaluation"]

    CONDITION_EVAL --> BLOCK_OUTPUT["Rendered Block UI"]
    BLOCK_RENDERER --> BLOCK_OUTPUT
```

Templates define:

- A unique template ID
- A human-readable title
- An array of nested block definitions, including type and attributes
- Conditional expressions to control block visibility at runtime

Example snippet of a product general section template:

```javascript
{
  id: 'product-general-section',
  title: 'General',
  blocks: [
    {
      id: 'product-name',
      blockName: 'woocommerce/product-name-field',
      attributes: { label: 'Product name' }
    },
    {
      id: 'product-description',
      blockName: 'woocommerce/product-description-field',
      hideConditions: [
        { expression: 'product.type === "external"' }
      ]
    }
  ]
}
```

This flexible system supports dynamic UI tailored per product type and features.

**Sources:**  
[packages/js/block-templates/package.json:1-124](),  
[pnpm-lock.yaml:197-311]()

---

## Settings and Admin Notes

WooCommerce integrates settings and admin notification systems using a combination of React components and PHP backend code.

### Settings

- Settings pages and UI are powered by React components consuming the shared data store.
- PHP manages setting registration and persistence.
- This approach allows dynamic settings UI updated via API and rich validation/interaction.

### Admin Notes

Admin notes provide frictionless notifications, alerts, and calls to action inside the WooCommerce admin UI.

```mermaid
flowchart LR
    NOTES_INIT["Notes::init()"] --> NOTE_CLASSES["Individual Note Classes"]
    EVENTS_INIT["Events::init()"] --> NOTE_TRIGGERS["Note Event Triggers"]

    NOTE_CLASSES --> NOTES_TABLE["wc_admin_notes DB Table"]
    NOTE_CLASSES --> ACTIONS_TABLE["wc_admin_note_actions DB Table"]

    NOTES_TABLE --> INBOX_COMPONENT["Admin Notes Inbox UI"]
    ACTIONS_TABLE --> INBOX_COMPONENT

    INBOX_COMPONENT --> ADMIN_UI["Displayed in WooCommerce Admin Dashboard"]

    subgraph "Example Notes"
        ORDER_MILESTONES["OrderMilestones"]
        TRACKING_OPT_IN["TrackingOptIn"]
        WC_PAYMENTS["WooCommercePayments"]
        SCHEDULED_UPDATES["ScheduledUpdatesPromotion"]
    end

    NOTE_TRIGGERS --> ORDER_MILESTONES
    NOTE_TRIGGERS --> TRACKING_OPT_IN
    NOTE_TRIGGERS --> WC_PAYMENTS
    NOTE_TRIGGERS --> SCHEDULED_UPDATES
```

Notes can be informational, require user action, or promote features and extensions. They have well-defined lifecycles with database storage and action callbacks.

This system is initialized primarily via the `FeaturePlugin` class and related admin features code.

**Sources:**  
[plugins/woocommerce/src/Internal/Admin/FeaturePlugin.php:1-218](),  
[plugins/woocommerce/src/Internal/Admin/Events.php:1-242]()

---

## Summary

WooCommerce's frontend and admin components system comprises:

- A modern React+TypeScript monorepo workspace with modular packages specializing in admin UI, product editing, blocks, and utilities
- Deep integration with WordPress Gutenberg and block editor frameworks
- A sophisticated block template system enabling flexible admin UI layouts
- A comprehensive data store layer for state management and API synchronization
- Reusable UI components and admin layout primitives for building consistent interfaces
- An extensible admin notes and settings infrastructure for store management and user guidance
- A mature build and tooling setup leveraging pnpm workspaces, webpack, Babel, and caching

This system balances rich interactivity with performance and extensibility, enabling ongoing enhancement of WooCommerce's admin and block-based user experiences.

For detailed coverage of each topic, please explore the child pages of this section.

**Sources Recap:**  
- [packages/js/product-editor/package.json](), [packages/js/block-templates/package.json](),  
- [packages/js/components/package.json](), [packages/js/admin-layout/package.json](),  
- [packages/js/data/package.json](), [packages/js/navigation/package.json](),  
- [plugins/woocommerce/src/Internal/Admin/FeaturePlugin.php](),  
- [plugins/woocommerce/src/Internal/Admin/Events.php]()

---

