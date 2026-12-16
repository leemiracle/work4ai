<!-- source: DeepWiki mcp.deepwiki.com · repo akaunting/akaunting · page 3 User Interface Framework · fetched 2026-11-12 -->

# User Interface Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Http/Livewire/Tab/Pin.php](app/Http/Livewire/Tab/Pin.php)
- [presets.js](presets.js)
- [public/akaunting-js/generalAction.js](public/akaunting-js/generalAction.js)
- [public/css/app.css](public/css/app.css)
- [resources/assets/js/components/NotificationPlugin/Notification.vue](resources/assets/js/components/NotificationPlugin/Notification.vue)
- [resources/assets/js/components/NotificationPlugin/Notifications.vue](resources/assets/js/components/NotificationPlugin/Notifications.vue)
- [resources/assets/js/components/NotificationPlugin/index.js](resources/assets/js/components/NotificationPlugin/index.js)
- [resources/assets/js/mixins/global.js](resources/assets/js/mixins/global.js)
- [resources/assets/js/mixins/wizardAction.js](resources/assets/js/mixins/wizardAction.js)
- [resources/assets/js/views/auth/common.js](resources/assets/js/views/auth/common.js)
- [resources/assets/js/views/common/contacts.js](resources/assets/js/views/common/contacts.js)
- [resources/assets/sass/app.css](resources/assets/sass/app.css)
- [resources/views/components/contacts/show/content.blade.php](resources/views/components/contacts/show/content.blade.php)
- [resources/views/components/documents/index/content.blade.php](resources/views/components/documents/index/content.blade.php)
- [resources/views/components/form/index.blade.php](resources/views/components/form/index.blade.php)
- [resources/views/components/index/category.blade.php](resources/views/components/index/category.blade.php)
- [resources/views/components/table/td.blade.php](resources/views/components/table/td.blade.php)
- [resources/views/components/table/th.blade.php](resources/views/components/table/th.blade.php)
- [resources/views/components/tabs/index.blade.php](resources/views/components/tabs/index.blade.php)
- [resources/views/components/tabs/nav-link.blade.php](resources/views/components/tabs/nav-link.blade.php)
- [resources/views/components/tabs/nav-pin.blade.php](resources/views/components/tabs/nav-pin.blade.php)
- [resources/views/components/tabs/nav.blade.php](resources/views/components/tabs/nav.blade.php)
- [resources/views/livewire/tab/pin.blade.php](resources/views/livewire/tab/pin.blade.php)
- [resources/views/widgets/account_balance.blade.php](resources/views/widgets/account_balance.blade.php)
- [resources/views/widgets/cash_flow.blade.php](resources/views/widgets/cash_flow.blade.php)
- [safelist.txt](safelist.txt)

</details>



The Akaunting User Interface Framework combines Vue.js components, Tailwind CSS styling, Blade templates, Alpine.js, and Livewire to create a hybrid, responsive frontend architecture. This page provides a high-level overview of the UI architecture, design system, form components, interactive elements, and layout hierarchies.

For deep technical details, see the child pages:
- [Vue Application Architecture](#3.1)
- [Styling and Design System](#3.2)
- [Form Components](#3.3)
- [Interactive UI Elements](#3.4)
- [Layouts, Menus, and Livewire Components](#3.5)

```mermaid
graph TD
    subgraph "UI Framework Overview"
        BladeTemplates["Blade Templates & Components"]
        VueApp["Vue.js Applications & Global Mixins"]
        AlpineLivewire["Alpine.js & Livewire Components"]
        TailwindCSS["Tailwind CSS & presets.js"]
    end

    BladeTemplates -->|"renders"| TailwindCSS
    VueApp -->|"global registration"| Resources["resources/assets/js/mixins/global.js"]
    AlpineLivewire -->|"state management"| DOM["DOM Interactions"]

    subgraph "Child Architectural Modules"
        VueArch["3.1 Vue Application Architecture"]
        StylingSys["3.2 Styling and Design System"]
        FormComps["3.3 Form Components"]
        InteractiveEls["3.4 Interactive UI Elements"]
        LayoutsMenus["3.5 Layouts, Menus, & Livewire"]
    end

    Resources -.-> VueArch
    TailwindCSS -.-> StylingSys
    Resources -.-> FormComps
    DOM -.-> InteractiveEls
    BladeTemplates -.-> LayoutsMenus
```

Sources: [resources/assets/js/mixins/global.js:59-93](), [presets.js:1-18](), [resources/assets/sass/app.css:1-7]()

---

## 3.1 Vue Application Architecture

Akaunting structures its frontend around Vue.js (version 2.7), utilizing a global mixin pattern (`global.js`) to register core UI components globally across all views [resources/assets/js/mixins/global.js:1-93](). Element UI libraries are integrated alongside custom plugins like forms, bulk actions, and error trackers (Bugsnag/Sentry) [resources/assets/js/mixins/global.js:34-55](). View-specific entry points (such as `contacts.js`, `items.js`, and `documents.js`) manage dedicated domain pages.

For comprehensive details on mixins, component registration, and view scripts, see [Vue Application Architecture](#3.1).

```mermaid
graph TD
    subgraph "Code Entity Space"
        GlobalJS["resources/assets/js/mixins/global.js"]
        ElementUI["Element UI components (Select, Button, Tooltip)"]
        ExceptionTrackers["Bugsnag / Sentry trackers"]
        ViewScripts["View Entrypoints (contacts.js, documents.js)"]
    end

    GlobalJS -->|"registers"| ElementUI
    GlobalJS -->|"boots"| ExceptionTrackers
    ViewScripts -->|"extends"| GlobalJS
```

Sources: [resources/assets/js/mixins/global.js:1-93]()

---

## 3.2 Styling and Design System

The application relies on Tailwind CSS configured via `presets.js`, which establishes the custom color palette (including `purple`, `green`, `red`, `orange`, `blue`, and `black`), Quicksand font families, and safelist rules [presets.js:1-74](). Styles are compiled through `app.css`, which incorporates third-party custom CSS and Tailwind layers [resources/assets/sass/app.css:1-63](). Support for RTL/LTR layouts and print stylesheets (`print.css`) ensures documents render consistently across locales.

For further information on Tailwind configuration, color palettes, and compilation, see [Styling and Design System](#3.2).

```mermaid
graph TD
    subgraph "Styling Code Entities"
        PresetsJS["presets.js"]
        AppCSS["resources/assets/sass/app.css"]
        TailwindBase["Tailwind CSS Base/Components/Utilities"]
    end

    PresetsJS -->|"defines themes & safelists"| AppCSS
    AppCSS -->|"imports"| TailwindBase
```

Sources: [presets.js:1-74](), [resources/assets/sass/app.css:1-63]()

---

## 3.3 Form Components

A suite of reusable form components provides unified data entry interfaces integrated with Blade `x-form.group.*` components. These include specialized inputs such as `AkauntingSelect`, `AkauntingSelectRemote`, `AkauntingDate`, `AkauntingMoney`, rich text editors (`AkauntingHtmlEditor`), and dropzone file uploaders (`AkauntingDropzoneFileUpload`) [resources/assets/js/mixins/global.js:5-20](). Many support an 'Add New' modal workflow directly from dropdown selectors.

For property definitions, events, slots, and validation bindings, see [Form Components](#3.3).

```mermaid
graph TD
    subgraph "Form Component Entities"
        GlobalMixin["resources/assets/js/mixins/global.js"]
        SelectComp["AkauntingSelect.vue"]
        RemoteComp["AkauntingSelectRemote.vue"]
        MoneyComp["AkauntingMoney.vue"]
        DateComp["AkauntingDate.vue"]
    end

    GlobalMixin --> SelectComp
    GlobalMixin --> RemoteComp
    GlobalMixin --> MoneyComp
    GlobalMixin --> DateComp
```

Sources: [resources/assets/js/mixins/global.js:5-93]()

---

## 3.4 Interactive UI Elements

Client-side DOM behaviors are coordinated through `generalAction.js`, handling table row navigation, tooltips, dropdown positioning via Popper.js, accordions, and marquee text truncation (`[data-truncate-marquee]`) [public/akaunting-js/generalAction.js:1-189](). Modals (`AkauntingModal`, `AkauntingModalAddNew`) and index table layouts manage data interaction states.

For implementation specifics on client interactions, tables, and modal triggers, see [Interactive UI Elements](#3.4).

```mermaid
graph TD
    subgraph "Interactive Code Entities"
        GeneralAction["public/akaunting-js/generalAction.js"]
        TableComponents["resources/views/components/table/td.blade.php"]
        ModalComp["AkauntingModalAddNew.vue"]
    end

    GeneralAction -->|"manages row clicks & tooltips"| TableComponents
    ModalComp -->|"handles forms & popups"| GeneralAction
```

Sources: [public/akaunting-js/generalAction.js:1-189](), [resources/views/components/table/td.blade.php:1-44]()

---

## 3.5 Layouts, Menus, and Livewire Components

Akaunting organizes page structure into distinct layout hierarchies including `admin`, `portal`, `modules`, `wizard`, `print`, and `signed`. Navigation menus are constructed via middleware and presenters, while Livewire components power real-time UI features like notifications, favourites, pin tabs (`app/Http/Livewire/Tab/Pin.php`), and global search [resources/views/components/tabs/index.blade.php:1-26]().

For layout templates, menu builders, and Livewire component structures, see [Layouts, Menus, and Livewire Components](#3.5).

```mermaid
graph TD
    subgraph "Layout and Livewire Entities"
        TabsIndex["resources/views/components/tabs/index.blade.php"]
        PinLivewire["app/Http/Livewire/Tab/Pin.php"]
        PinView["resources/views/livewire/tab/pin.blade.php"]
    end

    TabsIndex -->|"hosts dynamic tabs"| PinView
    PinLivewire -->|"powers backend state"| PinView
```

Sources: [resources/views/components/tabs/index.blade.php:1-26](), [app/Http/Livewire/Tab/Pin.php:1-1]()

---

