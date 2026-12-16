<!-- source: DeepWiki mcp.deepwiki.com · repo odoo/odoo · page 3 Web Client Architecture · fetched 2026-11-17 -->

# Web Client Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [addons/html_builder/__manifest__.py](addons/html_builder/__manifest__.py)
- [addons/html_builder/static/src/core/img.js](addons/html_builder/static/src/core/img.js)
- [addons/html_builder/static/src/plugins/image/image_size.js](addons/html_builder/static/src/plugins/image/image_size.js)
- [addons/html_builder/static/tests/custom_tab/builder_components/builder_button.test.js](addons/html_builder/static/tests/custom_tab/builder_components/builder_button.test.js)
- [addons/html_builder/static/tests/custom_tab/builder_components/builder_select_item.test.js](addons/html_builder/static/tests/custom_tab/builder_components/builder_select_item.test.js)
- [addons/html_builder/static/tests/helpers.js](addons/html_builder/static/tests/helpers.js)
- [addons/html_builder/static/tests/image.test.js](addons/html_builder/static/tests/image.test.js)
- [addons/html_builder/static/tests/img.test.js](addons/html_builder/static/tests/img.test.js)
- [addons/html_editor/static/src/utils/image.js](addons/html_editor/static/src/utils/image.js)
- [addons/http_routing/models/ir_qweb.py](addons/http_routing/models/ir_qweb.py)
- [addons/http_routing/tests/common.py](addons/http_routing/tests/common.py)
- [addons/portal/models/ir_qweb.py](addons/portal/models/ir_qweb.py)
- [addons/test_website/static/tests/tours/website_page_properties.js](addons/test_website/static/tests/tours/website_page_properties.js)
- [addons/test_website/tests/test_performance.py](addons/test_website/tests/test_performance.py)
- [addons/test_website/tests/test_redirect.py](addons/test_website/tests/test_redirect.py)
- [addons/website/controllers/main.py](addons/website/controllers/main.py)
- [addons/website/models/ir_http.py](addons/website/models/ir_http.py)
- [addons/website/models/ir_model.py](addons/website/models/ir_model.py)
- [addons/website/models/ir_qweb.py](addons/website/models/ir_qweb.py)
- [addons/website/models/ir_ui_view.py](addons/website/models/ir_ui_view.py)
- [addons/website/models/website.py](addons/website/models/website.py)
- [addons/website/models/website_page.py](addons/website/models/website_page.py)
- [addons/website/static/src/builder/plugins/translation/save_translation_plugin.js](addons/website/static/src/builder/plugins/translation/save_translation_plugin.js)
- [addons/website/static/src/components/dialog/add_page_dialog.js](addons/website/static/src/components/dialog/add_page_dialog.js)
- [addons/website/static/src/components/dialog/add_page_dialog.scss](addons/website/static/src/components/dialog/add_page_dialog.scss)
- [addons/website/static/src/components/dialog/add_page_dialog.xml](addons/website/static/src/components/dialog/add_page_dialog.xml)
- [addons/website/static/src/components/dialog/edit_menu.js](addons/website/static/src/components/dialog/edit_menu.js)
- [addons/website/static/src/components/dialog/seo.js](addons/website/static/src/components/dialog/seo.js)
- [addons/website/static/src/components/dialog/seo.xml](addons/website/static/src/components/dialog/seo.xml)
- [addons/website/static/src/interactions/odoo_tracker.js](addons/website/static/src/interactions/odoo_tracker.js)
- [addons/website/static/src/js/utils.js](addons/website/static/src/js/utils.js)
- [addons/website/static/tests/tours/create_missing_page.js](addons/website/static/tests/tours/create_missing_page.js)
- [addons/website/static/tests/tours/tracking.js](addons/website/static/tests/tours/tracking.js)
- [addons/website/static/tests/tours/website_optimize_seo_menu.js](addons/website/static/tests/tours/website_optimize_seo_menu.js)
- [addons/website/tests/test_converter.py](addons/website/tests/test_converter.py)
- [addons/website/tests/test_get_current_website.py](addons/website/tests/test_get_current_website.py)
- [addons/website/tests/test_page.py](addons/website/tests/test_page.py)
- [addons/website/tests/test_performance.py](addons/website/tests/test_performance.py)
- [addons/website/tests/test_qweb.py](addons/website/tests/test_qweb.py)
- [addons/website/tests/test_ui.py](addons/website/tests/test_ui.py)
- [addons/website/tests/test_views.py](addons/website/tests/test_views.py)
- [addons/website_sale/static/src/interactions/recently_viewed_products.js](addons/website_sale/static/src/interactions/recently_viewed_products.js)
- [addons/website_sale/tests/common.py](addons/website_sale/tests/common.py)
- [addons/website_sale/tests/test_cart.py](addons/website_sale/tests/test_cart.py)
- [odoo/addons/base/models/ir_http.py](odoo/addons/base/models/ir_http.py)

</details>



## Purpose and Scope

This document provides a high-level overview of Odoo's client-side web technologies, covering the web client architecture, visual website builder, HTML editor, spreadsheet engine, and website integration features.

As a **PARENT** page, it summarizes the main subsystems and links to detailed child pages:
- **Website Builder & Editor** — Documented in [Website Builder & Editor](#3.1).
- **Spreadsheets & Dashboards** — Documented in [Spreadsheets & Dashboards](#3.2).
- **Website Pages, SEO & Portal** — Documented in [Website Pages, SEO & Portal](#3.3).

---

## Overview

Odoo’s web client architecture is designed around **Owl**, a reactive frontend framework built by Odoo. It uses component-based UI architecture with hooks for lifecycle management and reactive signals for state. The core approach emphasizes modularity, reusability through plugins, and an iframe-based website preview to isolate content editing safely.

Major client subsystems integrate through standard client actions, QWeb templating, and consistent option/configuration systems. The frontend communicates with the Odoo server via RPC calls to persist edits and load dynamic data.

### Client-Side Subsystems and Corresponding Code Entities

```mermaid
graph TB
    subgraph "Code Entity Space: Client Actions & Editors"
      WebsiteBuilderCA["addons/website/static/src/client_actions/website_preview/website_builder_action.js:WebsiteBuilderClientAction"]
      HtmlEditor["addons/html_editor/static/src/..."]
      HtmlBuilderCorePlugin["addons/html_builder/static/src/core/core_plugins.js:CORE_PLUGINS"]
      SpreadsheetMain["addons/spreadsheet/static/src/o_spreadsheet/o_spreadsheet.js:o_spreadsheet"]
      WebsiteControllers["addons/website/controllers/main.py:Website"]
      WebsiteModels["addons/website/models/website_page.py:WebsitePage"]
      IrUiView["addons/website/models/ir_ui_view.py:IrUiView"]
    end

    subgraph "Natural Language Space: Subsystems"
      WebsiteBuilderSubsystem["Website Builder & Editor"]
      SpreadsheetsSubsystem["Spreadsheets & Dashboards"]
      WebsitePortalSubsystem["Website Pages, SEO & Portal"]
    end

    WebsiteBuilderCA --> WebsiteBuilderSubsystem
    HtmlEditor --> WebsiteBuilderSubsystem
    HtmlBuilderCorePlugin --> WebsiteBuilderSubsystem
    SpreadsheetMain --> SpreadsheetsSubsystem
    WebsiteControllers --> WebsitePortalSubsystem
    WebsiteModels --> WebsitePortalSubsystem
    IrUiView --> WebsitePortalSubsystem
```

This diagram highlights how critical code entities correlate with the high-level natural language subsystems.

**Sources:**
- [addons/website/static/src/client_actions/website_preview/website_builder_action.js:40-65]()
- [addons/html_builder/static/src/core/core_plugins.js:68-103]()
- [addons/spreadsheet/static/src/o_spreadsheet/o_spreadsheet.js:10-13]()
- [addons/website/controllers/main.py:1-148]()
- [addons/website/models/website_page.py:28-169]()
- [addons/website/models/ir_ui_view.py:19-154]()

---

## 3.1 Website Builder & Editor

The Website Builder subsystem provides an interactive, visual page editor embedded inside an isolated iframe preview. Editing happens live with content represented as QWeb templates backed by `ir.ui.view` and `website.page` models. The builder uses the `WebsiteBuilderClientAction` client action to orchestrate editing features and synchronize changes with the backend.

This subsystem heavily leverages the generic HTML editor framework supplemented by specialized builder plugins, e.g., the `CustomizeWebsitePlugin`. The HTML editor plugins manage functionality like links, colors, formatting, lists, tables, images, selection, paste handling, and toolbar actions. The builder enables snippet insertion and form options through a consistent `html_builder` option system.

The iframe implementation allows preview isolation with specific styles and scripts applied only to the editing preview to avoid interfering with main application UI.

```mermaid
graph LR
    subgraph "Natural Language Space"
      WebsiteBuilder["Website Builder & Editor"]
    end

    subgraph "Code Entity Space"
      WCA["addons/website/static/src/client_actions/website_preview/website_builder_action.js:WebsiteBuilderClientAction"]
      CWP["addons/website/static/src/builder/plugins/customize_website_plugin.js:CustomizeWebsitePlugin"]
      CP["addons/html_builder/static/src/core/core_plugins.js:CORE_PLUGINS"]
      HtmlEditor["addons/html_editor/static/src/...:HTML Editor"]
    end

    WebsiteBuilder --> WCA
    WCA --> CWP
    WCA --> CP
    CP --> HtmlEditor
```

For full technical details on the website builder client action, HTML editor plugins, snippet/form option systems, and the iframe builder preview, see [Website Builder & Editor](#3.1).

**Sources:**
- [addons/website/static/src/client_actions/website_preview/website_builder_action.js:40-64]()
- [addons/website/static/src/builder/plugins/customize_website_plugin.js:42-61]()
- [addons/html_builder/static/src/core/core_plugins.js:68-103]()
- [addons/html_builder/__manifest__.py:1-63]()

---

## 3.2 Spreadsheets & Dashboards

Odoo's spreadsheet subsystem integrates a feature-rich spreadsheet engine based on the `o_spreadsheet` JavaScript module. It supports connecting to Odoo data sources, pivot and list data integration, global filters across dashboards, and dynamic chart embedding for visual analytics.

The spreadsheets provide business users with powerful capabilities to create interactive financial reports and analytical dashboards using familiar spreadsheet paradigms combined with live Odoo dataset querying.

```mermaid
graph LR
    SpreadsheetsSubsystem["Spreadsheets & Dashboards"]
    SpreadsheetMain["addons/spreadsheet/static/src/o_spreadsheet/o_spreadsheet.js:o_spreadsheet"]

    SpreadsheetsSubsystem --> SpreadsheetMain
```

See [Spreadsheets & Dashboards](#3.2) for comprehensive details on the spreadsheet system architecture, chart integration, data pipelines, and dashboard features.

**Sources:**
- [addons/spreadsheet/static/src/o_spreadsheet/o_spreadsheet.js:10-13]()

---

## 3.3 Website Pages, SEO & Portal

The Website Pages, SEO & Portal subsystem governs the server-side and client-side integrations for web content delivery and navigation. It includes:

- HTTP controllers to resolve incoming URL requests to the correct QWeb views and templates.
- The `website.page` ORM model representing individual web pages, inheriting `ir.ui.view`.
- Multi-website support where each website can have specific page views or generic fallbacks.
- SEO metadata management with dialogs for keywords, descriptions, titles, and image alt texts.
- Customer portal interface integrating payment, account, and document views.

Page content is stored as editable QWeb views (`ir.ui.view`) with website-specific overrides through copy-on-write (COW) logic to customize per website.

```mermaid
graph LR
    WebsitePages["Website Pages, SEO & Portal"]
    Controllers["addons/website/controllers/main.py:Website"]
    PagesModel["addons/website/models/website_page.py:WebsitePage"]
    IrUiViewModel["addons/website/models/ir_ui_view.py:IrUiView"]

    WebsitePages --> Controllers
    WebsitePages --> PagesModel
    WebsitePages --> IrUiViewModel
```

For details on page routing, multi-website configurations, SEO tooling, page cloning, theming infrastructure, and portal front-end features, see [Website Pages, SEO & Portal](#3.3).

**Sources:**
- [addons/website/controllers/main.py:1-148]()
- [addons/website/models/website_page.py:28-169]()
- [addons/website/models/ir_ui_view.py:19-154]()
- [addons/website/tests/test_ui.py:66-110]()

---

This overview provides a consolidated mental model and code mapping for Odoo's web client architecture, serving as a gateway to the detailed subsystem-specific documentation in its child pages. The architecture relies on modular JavaScript client actions, reactive components, extensible editor plugins, and integrated backend ORM models to deliver a powerful and customizable web experience.

---

