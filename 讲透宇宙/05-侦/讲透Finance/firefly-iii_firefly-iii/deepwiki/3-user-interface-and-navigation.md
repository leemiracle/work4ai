<!-- source: DeepWiki mcp.deepwiki.com · repo firefly-iii/firefly-iii · page 3 User Interface and Navigation · fetched 2026-11-12 -->

# User Interface and Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Listeners/Model/TransactionGroup/StoresAuditLogEntry.php](app/Listeners/Model/TransactionGroup/StoresAuditLogEntry.php)
- [app/View/Components/Lists/Accounts.php](app/View/Components/Lists/Accounts.php)
- [app/View/Components/Lists/Subscriptions.php](app/View/Components/Lists/Subscriptions.php)
- [package.json](package.json)
- [public/v1/js/ff/accounts/reconcile.js](public/v1/js/ff/accounts/reconcile.js)
- [public/v1/js/ff/index.js](public/v1/js/ff/index.js)
- [public/v1/js/ff/piggy-banks/index.js](public/v1/js/ff/piggy-banks/index.js)
- [public/v1/js/ff/rules/index.js](public/v1/js/ff/rules/index.js)
- [resources/assets/v3/js/api/model/account/put.js](resources/assets/v3/js/api/model/account/put.js)
- [resources/assets/v3/js/boot/bootstrap.js](resources/assets/v3/js/boot/bootstrap.js)
- [resources/assets/v3/js/pages/dashboard/boxes.js](resources/assets/v3/js/pages/dashboard/boxes.js)
- [resources/assets/v3/js/pages/dashboard/dashboard.js](resources/assets/v3/js/pages/dashboard/dashboard.js)
- [resources/assets/v3/js/pages/shared/dates.js](resources/assets/v3/js/pages/shared/dates.js)
- [resources/assets/v3/js/pages/webhooks/edit.js](resources/assets/v3/js/pages/webhooks/edit.js)
- [resources/assets/v3/js/pages/webhooks/index.js](resources/assets/v3/js/pages/webhooks/index.js)
- [resources/assets/v3/js/shared/draw-chart.js](resources/assets/v3/js/shared/draw-chart.js)
- [resources/assets/v3/js/support/get-viewrange.js](resources/assets/v3/js/support/get-viewrange.js)
- [resources/assets/v3/sass/app.scss](resources/assets/v3/sass/app.scss)
- [resources/views/bills/index.blade.php](resources/views/bills/index.blade.php)
- [resources/views/budgets/index.blade.php](resources/views/budgets/index.blade.php)
- [resources/views/components/dashboard/boxes.blade.php](resources/views/components/dashboard/boxes.blade.php)
- [resources/views/components/lists/accounts.blade.php](resources/views/components/lists/accounts.blade.php)
- [resources/views/components/lists/categories.blade.php](resources/views/components/lists/categories.blade.php)
- [resources/views/components/lists/periods.blade.php](resources/views/components/lists/periods.blade.php)
- [resources/views/components/lists/piggy-banks.blade.php](resources/views/components/lists/piggy-banks.blade.php)
- [resources/views/components/lists/subscriptions.blade.php](resources/views/components/lists/subscriptions.blade.php)
- [resources/views/currencies/index.blade.php](resources/views/currencies/index.blade.php)
- [resources/views/index.blade.php](resources/views/index.blade.php)
- [resources/views/layout/v3/session.blade.php](resources/views/layout/v3/session.blade.php)
- [resources/views/piggy-banks/index.blade.php](resources/views/piggy-banks/index.blade.php)
- [resources/views/recurring/index.blade.php](resources/views/recurring/index.blade.php)
- [resources/views/rules/index.blade.php](resources/views/rules/index.blade.php)
- [resources/views/webhooks/index.blade.php](resources/views/webhooks/index.blade.php)

</details>



This document provides a high-level overview of Firefly III's user interface architecture, layout structure, navigation system, view components, and front-end asset pipeline. Firefly III leverages modern Laravel Blade templates combined with AdminLTE 4, Bootstrap 5, Alpine.js, and a Vite-managed asset pipeline.

For deep technical details on specific UI areas, consult the following child pages:
- [Dashboard and Reports](#3.1) — Covers dashboard summary boxes, chart generation via Chart.js, report controllers, and report generators (standard, budget, category, tag, audit).
- [Account Management](#3.2) — Covers account index/show/create/edit views and controllers, reconciliation flows, and period overviews.
- [Transaction Management](#3.3) — Covers transaction creation, editing, splitting, bulk editing, conversion, and linking, including JavaScript form logic for split transactions.
- [Forms, View Components and Front-end Assets](#3.4) — Covers form helpers (`ExpandedForm`, `FormSupport`), Blade view components, the v3 Vite asset pipeline, and legacy public/v1 JavaScript.

---

## 1. Interface Architecture and Blade Layouts

Firefly III uses Laravel Blade templates to render server-driven HTML layouts integrated with client-side interactivity via Alpine.js. The primary authenticated session layout is `resources/views/layout/v3/session.blade.php`, which sets up the HTML skeleton, color scheme initialization, accessibility meta tags, and Vite asset loading [resources/views/layout/v3/session.blade.php:1-73]().

```mermaid
graph TD
    subgraph "View Layer [Blade & Alpine.js]"
        Browser["Web Browser"]
        SessionLayout["layout/v3/session.blade.php"]
        IndexView["index.blade.php"]
    end
    
    subgraph "Asset Pipeline [Vite]"
        SassApp["sass/app.scss"]
        BootstrapJS["bootstrap.js"]
    end
    
    subgraph "Components"
        Boxes["x-dashboard.boxes"]
        GroupsTiny["x-lists.groups-tiny"]
    end
    
    Browser --> SessionLayout
    SessionLayout --> IndexView
    SessionLayout --> SassApp
    IndexView --> Boxes
    IndexView --> GroupsTiny
```

Sources:
- [resources/views/layout/v3/session.blade.php:1-81]()
- [resources/views/index.blade.php:1-10]()

---

## 2. Front-End Asset Pipeline and Build

The front-end build system is structured around Vite with a workspace located under `resources/assets/v3` [package.json:5-7](). Styling is handled via Sass (`resources/assets/v3/sass/app.scss`), integrating Bootstrap 5 and AdminLTE styling rules alongside custom dark/light mode rules [resources/assets/v3/sass/app.scss:21-51]().

JavaScript execution is bootstrapped through `resources/assets/v3/js/boot/bootstrap.js`, which registers Alpine.js (CSP variant), Axios, and i18next translations, and initializes Shepherd.js tours [resources/assets/v3/js/boot/bootstrap.js:21-96](). Charts are dynamically rendered using Chart.js with annotation plugins via `resources/assets/v3/js/shared/draw-chart.js` [resources/assets/v3/js/shared/draw-chart.js:21-27]().

```mermaid
graph TB
    subgraph "Asset Pipeline"
        ViteConfig["Vite Workspace resources/assets/v3"]
        Sass["sass/app.scss"]
        BootstrapJS["boot/bootstrap.js"]
    end
    
    subgraph "Libraries & Frameworks"
        Alpine["@alpinejs/csp"]
        ChartJS["Chart.js / draw-chart.js"]
        AdminLTE["AdminLTE 4 / Bootstrap 5"]
    end
    
    ViteConfig --> Sass
    ViteConfig --> BootstrapJS
    BootstrapJS --> Alpine
    BootstrapJS --> ChartJS
    Sass --> AdminLTE
```

Sources:
- [package.json:5-7]()
- [resources/assets/v3/sass/app.scss:21-51]()
- [resources/assets/v3/js/boot/bootstrap.js:21-36]()
- [resources/assets/v3/js/shared/draw-chart.js:21-27]()

---

## 3. Navigation and Date Range System

Navigation state and global date filters are managed via Alpine.js components (such as `dates.js`) combined with a reactive client-side store (`store.js`) and server-side session persistence. The date range picker component allows users to switch between predefined ranges (e.g., last 7 days, month-to-date, year-to-date) or custom ranges.

```mermaid
sequenceDiagram
    participant User
    participant AlpineDates as dates.js
    participant Store as window.store
    participant API as Backend Summary API
    
    User->>AlpineDates: Selects Date Range / Period
    AlpineDates->>Store: set("start", newStart), set("end", newEnd)
    Store->>AlpineDates: Trigger observe("start") / observe("end")
    AlpineDates->>API: Fetch updated summary / box data
    API-->>AlpineDates: Return JSON metrics
    AlpineDates->>User: Re-render UI components & charts
```

Sources:
- [resources/assets/v3/js/boot/bootstrap.js:37-68]()
- [resources/assets/v3/js/pages/shared/dates.js:26-100]()
- [resources/assets/v3/js/pages/dashboard/boxes.js:40-84]()

---

## 4. View Components and Localization

Firefly III implements a rich library of Blade view components (e.g., `<x-dashboard.boxes>`, `<x-lists.groups-tiny>`, `<x-layout.range>`) that encapsulate repeated UI structures. Localization strings are loaded asynchronously or via i18next on the client side, pulling translations from resource catalogs to support multi-language interfaces.

For details on component implementation and helper classes, see [Forms, View Components and Front-end Assets](#3.4).

Sources:
- [resources/views/layout/v3/session.blade.php:121-124]()
- [resources/views/index.blade.php:5-10]()
- [resources/assets/v3/js/boot/bootstrap.js:34-88]()

---

## 5. Child Pages Reference

- [Dashboard and Reports](#3.1)
- [Account Management](#3.2)
- [Transaction Management](#3.3)
- [Forms, View Components and Front-end Assets](#3.4)

---

