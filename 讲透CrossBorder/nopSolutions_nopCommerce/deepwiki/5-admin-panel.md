<!-- source: DeepWiki mcp.deepwiki.com · repo nopSolutions/nopCommerce · page 5 Admin Panel · fetched 2026-11-17 -->

# Admin Panel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Presentation/Nop.Web.Framework/Infrastructure/AdminWidgetZones.cs](src/Presentation/Nop.Web.Framework/Infrastructure/AdminWidgetZones.cs)
- [src/Presentation/Nop.Web.Framework/Models/BaseSearchModel.cs](src/Presentation/Nop.Web.Framework/Models/BaseSearchModel.cs)
- [src/Presentation/Nop.Web.Framework/Models/DataTables/ColumnProperty.cs](src/Presentation/Nop.Web.Framework/Models/DataTables/ColumnProperty.cs)
- [src/Presentation/Nop.Web.Framework/Models/DataTables/DataTablesModel.cs](src/Presentation/Nop.Web.Framework/Models/DataTables/DataTablesModel.cs)
- [src/Presentation/Nop.Web.Framework/Models/DataTables/FilterParameter.cs](src/Presentation/Nop.Web.Framework/Models/DataTables/FilterParameter.cs)
- [src/Presentation/Nop.Web.Framework/Models/IPagingRequestModel.cs](src/Presentation/Nop.Web.Framework/Models/IPagingRequestModel.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Factories/ActivityLogModelFactory.cs](src/Presentation/Nop.Web/Areas/Admin/Factories/ActivityLogModelFactory.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Factories/CustomerModelFactory.cs](src/Presentation/Nop.Web/Areas/Admin/Factories/CustomerModelFactory.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Factories/OrderModelFactory.cs](src/Presentation/Nop.Web/Areas/Admin/Factories/OrderModelFactory.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Factories/ProductModelFactory.cs](src/Presentation/Nop.Web/Areas/Admin/Factories/ProductModelFactory.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Payment/MethodRestrictions.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Payment/MethodRestrictions.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Security/AccessDenied.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Security/AccessDenied.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Security/Permissions.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Security/Permissions.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Shared/Table.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Shared/Table.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Shared/_AdminLayout.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Shared/_AdminLayout.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Shared/_AdminPopupLayout.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Shared/_AdminPopupLayout.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Shared/_GridLocalization.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Shared/_GridLocalization.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Shared/_Table.Definition.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Shared/_Table.Definition.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Shipping/Restrictions.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Shipping/Restrictions.cshtml)
- [src/Presentation/Nop.Web/Themes/DefaultClean/Content/css/print.css](src/Presentation/Nop.Web/Themes/DefaultClean/Content/css/print.css)
- [src/Presentation/Nop.Web/Views/Shared/_Print.cshtml](src/Presentation/Nop.Web/Views/Shared/_Print.cshtml)
- [src/Presentation/Nop.Web/Views/Shared/_Root.Head.cshtml](src/Presentation/Nop.Web/Views/Shared/_Root.Head.cshtml)
- [src/Presentation/Nop.Web/wwwroot/css/admin/styles.css](src/Presentation/Nop.Web/wwwroot/css/admin/styles.css)
- [src/Presentation/Nop.Web/wwwroot/css/admin/styles.rtl.css](src/Presentation/Nop.Web/wwwroot/css/admin/styles.rtl.css)
- [src/Presentation/Nop.Web/wwwroot/js/admin.common.js](src/Presentation/Nop.Web/wwwroot/js/admin.common.js)
- [src/Presentation/Nop.Web/wwwroot/js/admin.table.js](src/Presentation/Nop.Web/wwwroot/js/admin.table.js)

</details>



The Admin Panel provides the administrative interface for managing the nopCommerce e-commerce platform. It enables store administrators to manage products, orders, customers, settings, and other business operations through a web-based interface. This document covers the admin panel's architecture, layout system, UI components, and integration with the broader nopCommerce system.

For information about specific administrative functions like product management, see [Product Management](#5.2). For order and customer administration, see [Order and Customer Management](#5.3).

## Admin Panel Architecture

The admin panel operates as part of the presentation layer within the nopCommerce Areas structure. It follows ASP.NET Core's Area pattern to organize administrative functionality separately from the public store.

```mermaid
graph TB
    subgraph "Admin Area Structure"
        AdminArea["`AdminArea
        /Areas/Admin/`"]
        AdminControllers["`Admin Controllers
        ProductController
        OrderController
        CustomerController`"]
        AdminViews["`Admin Views
        _AdminLayout.cshtml
        _AdminPopupLayout.cshtml`"]
        AdminFactories["`Admin Model Factories
        ProductModelFactory
        OrderModelFactory
        CustomerModelFactory`"]
    end
    
    subgraph "Admin Infrastructure"
        AdminStyles["`Admin Styles
        styles.css
        styles.rtl.css`"]
        AdminJS["`Admin JavaScript
        admin.common.js
        admin.table.js`"]
        AdminComponents["`Admin Components
        DataTables
        Modal Windows`"]
    end
    
    AdminArea --> AdminControllers
    AdminArea --> AdminViews
    AdminArea --> AdminFactories
    
    AdminViews --> AdminStyles
    AdminViews --> AdminJS
    AdminViews --> AdminComponents
    
    AdminControllers --> AdminFactories
    AdminFactories --> AdminViews
```

Sources: [src/Presentation/Nop.Web/Areas/Admin/Views/Shared/_AdminLayout.cshtml:1-34](), [src/Presentation/Nop.Web/Areas/Admin/Factories/ProductModelFactory.cs:41-86](), [src/Presentation/Nop.Web/Areas/Admin/Factories/OrderModelFactory.cs:44-92]()

## Layout System

The admin panel uses two primary layout templates that provide the structural foundation for all administrative pages.

### Main Admin Layout

The `_AdminLayout.cshtml` serves as the master layout for standard admin pages, providing navigation, header, and content structure. It injects several services to handle localization, customer context, and events.

```mermaid
graph TB
    AdminLayout["`_AdminLayout.cshtml`"]
    
    subgraph "Layout Structure"
        Header["`Header Navigation
        navbar-dark bg-dark`"]
        Sidebar["`Sidebar Navigation
        main-sidebar`"]
        ContentWrapper["`Content Wrapper
        content-wrapper`"]
        Footer["`Footer
        main-footer`"]
    end
    
    subgraph "Header Components"
        SidebarToggle["`Sidebar Toggle
        #nopSideBarPusher`"]
        LanguageSelector["`Language Selector
        AdminLanguageSelectorViewComponent`"]
        MaintenanceMenu["`Maintenance Menu
        ClearCache / RestartApplication`"]
    end
    
    AdminLayout --> Header
    AdminLayout --> Sidebar
    AdminLayout --> ContentWrapper
    AdminLayout --> Footer
    
    Header --> SidebarToggle
    Header --> LanguageSelector
    Header --> MaintenanceMenu
```

Sources: [src/Presentation/Nop.Web/Areas/Admin/Views/Shared/_AdminLayout.cshtml:76-130](), [src/Presentation/Nop.Web/Areas/Admin/Views/Shared/_AdminLayout.cshtml:17-34]()

### Popup Layout

The `_AdminPopupLayout.cshtml` provides a simplified layout for modal windows and popup dialogs, omitting the main navigation sidebar.

| Component | Purpose | Implementation |
|-----------|---------|-------------|
| Modal Wrapper | Structural container | `wrapper`, `content-wrapper` |
| Notifications | Display system alerts | `Notifications.cshtml` |
| Security | CSRF protection | `nop-antiforgery-token` |
| Resources | Admin scripts | `_AdminScripts.cshtml` |

Sources: [src/Presentation/Nop.Web/Areas/Admin/Views/Shared/_AdminPopupLayout.cshtml:14-48]()

## Styling and UI Framework

The admin panel's visual design is built on the AdminLTE framework with extensive customizations. It supports both Left-to-Right (LTR) and Right-to-Left (RTL) layouts.

### Core Styling Architecture

The system dynamically switches between `styles.css` and `styles.rtl.css` based on the active language's direction property.

| Feature | CSS Class / Property | File Reference |
|---------|----------------------|----------------|
| Sticky Header | `.sticky-header-layout .content-header` | [src/Presentation/Nop.Web/wwwroot/css/admin/styles.css:202-208]() |
| Collapsible Cards | `.card.card-secondary` | [src/Presentation/Nop.Web/wwwroot/css/admin/styles.css:252-259]() |
| Search Blocks | `.card-search .search-body` | [src/Presentation/Nop.Web/wwwroot/css/admin/styles.css:318-326]() |
| Validation | `.field-validation-error` | [src/Presentation/Nop.Web/wwwroot/css/admin/styles.css:94-96]() |

Sources: [src/Presentation/Nop.Web/wwwroot/css/admin/styles.css:1-208](), [src/Presentation/Nop.Web/wwwroot/css/admin/styles.rtl.css:1-208]()

## JavaScript Framework

The admin panel JavaScript provides utilities for AJAX operations, UI state management, and grid interactions.

### Core JavaScript Utilities

```mermaid
graph TB
    subgraph "admin.common.js"
        CSRF["`addAntiForgeryToken(data)`"]
        UI["`showElement() / hideElement()`"]
        Store["`checkOverriddenStoreValue()`"]
        Errors["`display_nop_error(e)`"]
    end
    
    subgraph "admin.table.js"
        Grid["`DataTables Integration`"]
        MasterCB["`updateMasterCheckbox()`"]
    end
    
    CSRF --> Grid
    UI --> Grid
```

| Function | Purpose |
|----------|---------|
| `addAntiForgeryToken` | Appends `__RequestVerificationToken` to data objects for secure POST requests. |
| `display_nop_error` | Parses and alerts error messages returned from server-side JSON responses. |
| `initNestedSetting` | Manages visibility of dependent settings in configuration forms. |
| `showThrobber` | Displays a "Please Wait" loading overlay during long-running operations. |

Sources: [src/Presentation/Nop.Web/wwwroot/js/admin.common.js:111-122](), [src/Presentation/Nop.Web/wwwroot/js/admin.common.js:85-108](), [src/Presentation/Nop.Web/wwwroot/js/admin.common.js:191-206](), [src/Presentation/Nop.Web/wwwroot/js/admin.common.js:26-31]()

## Data Tables and Grid System

The admin panel uses a standardized grid system based on the `DataTables` library, configured via the `DataTablesModel`.

### Grid Implementation Flow

1.  **Model Definition**: The `DataTablesModel` class defines columns, AJAX URLs, and paging options.
2.  **View Rendering**: `Table.cshtml` renders the HTML table and initializes the jQuery plugin.
3.  **Definition Mapping**: `_Table.Definition.cshtml` maps C# properties to JavaScript configuration options.

```mermaid
graph LR
    subgraph "Code Entity Space"
        DTM["`DataTablesModel.cs`"]
        TC["`Table.cshtml`"]
        TD["`_Table.Definition.cshtml`"]
        AT["`admin.table.js`"]
    end
    
    subgraph "System Logic"
        Read["`UrlRead (AJAX POST)`"]
        Delete["`UrlDelete`"]
        Update["`UrlUpdate`"]
    end
    
    DTM --> TD
    TD --> TC
    TC --> AT
    AT --> Read
    TC --> Delete
```

Sources: [src/Presentation/Nop.Web.Framework/Models/DataTables/DataTablesModel.cs:6-181](), [src/Presentation/Nop.Web/Areas/Admin/Views/Shared/Table.cshtml:31-59](), [src/Presentation/Nop.Web/Areas/Admin/Views/Shared/_Table.Definition.cshtml:152-226]()

### Key Grid Features
*   **Server-side Processing**: Enabled by default via `ServerSide = true`.
*   **Master Checkbox**: Handles bulk selection of rows across pages.
*   **Inline Editing**: Supports editable columns via `UrlUpdate` and `Editable` properties.
*   **Localization**: Integrated via `_GridLocalization.cshtml`.

Sources: [src/Presentation/Nop.Web.Framework/Models/DataTables/DataTablesModel.cs:19-32](), [src/Presentation/Nop.Web/Areas/Admin/Views/Shared/Table.cshtml:72-94](), [src/Presentation/Nop.Web/Areas/Admin/Views/Shared/_Table.Definition.cshtml:231]()

---

