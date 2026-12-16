<!-- source: DeepWiki mcp.deepwiki.com · repo we-promise/sure · page 4 User Interface & Experience · fetched 2026-11-12 -->

# User Interface & Experience

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/controllers/import/cleans_controller.rb](app/controllers/import/cleans_controller.rb)
- [app/helpers/application_helper.rb](app/helpers/application_helper.rb)
- [app/javascript/application.js](app/javascript/application.js)
- [app/javascript/controllers/app_layout_controller.js](app/javascript/controllers/app_layout_controller.js)
- [app/javascript/controllers/notification_tray_controller.js](app/javascript/controllers/notification_tray_controller.js)
- [app/javascript/controllers/settings_scroll_controller.js](app/javascript/controllers/settings_scroll_controller.js)
- [app/javascript/controllers/sync_toast_controller.js](app/javascript/controllers/sync_toast_controller.js)
- [app/models/balance_sheet/account_totals.rb](app/models/balance_sheet/account_totals.rb)
- [app/models/family/sync_complete_event.rb](app/models/family/sync_complete_event.rb)
- [app/views/accounts/_account_sidebar_tabs.html.erb](app/views/accounts/_account_sidebar_tabs.html.erb)
- [app/views/accounts/_accountable_group.html.erb](app/views/accounts/_accountable_group.html.erb)
- [app/views/accounts/_sync_controls.html.erb](app/views/accounts/_sync_controls.html.erb)
- [app/views/accounts/new.html.erb](app/views/accounts/new.html.erb)
- [app/views/impersonation_sessions/_approval_bar.html.erb](app/views/impersonation_sessions/_approval_bar.html.erb)
- [app/views/impersonation_sessions/_super_admin_bar.html.erb](app/views/impersonation_sessions/_super_admin_bar.html.erb)
- [app/views/import/cleans/show.html.erb](app/views/import/cleans/show.html.erb)
- [app/views/import/confirms/_mappings.html.erb](app/views/import/confirms/_mappings.html.erb)
- [app/views/import/confirms/show.html.erb](app/views/import/confirms/show.html.erb)
- [app/views/import/rows/_form.html.erb](app/views/import/rows/_form.html.erb)
- [app/views/layouts/application.html.erb](app/views/layouts/application.html.erb)
- [app/views/layouts/settings.html.erb](app/views/layouts/settings.html.erb)
- [app/views/shared/notifications/_sync_toast.html.erb](app/views/shared/notifications/_sync_toast.html.erb)
- [app/views/simplefin_items/_replacement_prompt.html.erb](app/views/simplefin_items/_replacement_prompt.html.erb)
- [config/locales/views/accounts/ca.yml](config/locales/views/accounts/ca.yml)
- [config/locales/views/imports/hu.yml](config/locales/views/imports/hu.yml)
- [config/locales/views/imports/pl.yml](config/locales/views/imports/pl.yml)
- [config/locales/views/shared/ca.yml](config/locales/views/shared/ca.yml)
- [db/migrate/20260621000000_add_exclude_from_reports_to_accounts.rb](db/migrate/20260621000000_add_exclude_from_reports_to_accounts.rb)
- [test/controllers/impersonation_sessions_controller_test.rb](test/controllers/impersonation_sessions_controller_test.rb)
- [test/fixtures/impersonation_sessions.yml](test/fixtures/impersonation_sessions.yml)
- [test/helpers/application_helper_test.rb](test/helpers/application_helper_test.rb)
- [test/models/family/sync_complete_event_test.rb](test/models/family/sync_complete_event_test.rb)
- [test/models/impersonation_session_test.rb](test/models/impersonation_session_test.rb)

</details>



This page provides an overview of the UI architecture, layout system, component model, and front-end patterns used across the Sure web application. It covers the shared infrastructure that all pages build on top of — including the layout shells, navigation structure, the design system and theming, core Stimulus controllers, and how user interactions are structured.

For detailed technical information and descriptions for individual major UI areas, please consult the sub-pages:
- [Application Layout & Navigation](#4.1) — Covers the responsive layout system, navigation modes (intro vs. normal), sidebar and mobile menu management, and core Stimulus controllers driving those behaviors.
- [Dashboard System](#4.2) — Details the modular dashboard architecture, sections management, user preferences for ordering and collapsing, and data flows for dynamic widgets.
- [Reports & Analytics](#4.3) — Explains financial statement generation (balance sheet, income statement, investment statement), period selection, and visualization components.
- [Design System & UI Components](#4.4) — Documents the ViewComponent-based design system, Hotwire/Turbo integration, Stimulus controllers, and reusable UI components.

---

## Technology Stack

The Sure UI is built primarily as a server-rendered Rails 7.2 application augmented by Hotwire for SPA-like navigation and realtime features.

| Layer | Library/Framework | Role/Description |
|---|---|---|
| CSS | `tailwindcss-rails` | Utility-first styling based on design tokens. |
| JavaScript Framework | `stimulus-rails` | Lightweight JS controllers for granular UI behavior management. Controllers are attached declaratively with `data-controller` attributes [app/views/layouts/application.html.erb:25](). |
| Navigation & Updates | `turbo-rails` | Enables SPA-like navigation and partial updates with `turbo-frame` and `turbo-stream` [app/javascript/application.js:2-3](). |
| Component System | `view_component` | Server-side reusable UI components encapsulating markup and behavior (e.g. `DS::Link`, `DS::Tabs`) [app/views/accounts/_account_sidebar_tabs.html.erb:22-31](). |
| Iconography | `lucide-rails` & `inline_svg` | Lucide icon set and inline SVG rendering helpers [app/helpers/application_helper.rb:35-56](). |
| Markdown Rendering | `redcarpet` | Converts markdown text to safe HTML used for rendering user-generated or AI-generated content [app/helpers/application_helper.rb:196-218](). |

**Sources:** [app/views/layouts/application.html.erb:25](), [app/javascript/application.js:2-3](), [app/helpers/application_helper.rb:35-56](), [app/helpers/application_helper.rb:196-218](), [app/views/accounts/_account_sidebar_tabs.html.erb:22-31]()

---

## Layout Architecture

The UI layout is structured through a hierarchy of ERB templates combined with Stimulus controllers to provide responsive behavior and dynamic regions.

### Overall Layout Structure

The primary application layout establishes global constraints and mounts three key Stimulus controllers: `app-layout` (manages sidebar visibility), `privacy-mode` (controls masking sensitive data), and `sidebar-resize` (handles desktop sidebar width) [app/views/layouts/application.html.erb:24-25]().

#### Application Layout Structure
```mermaid
flowchart LR
  root["[app/views/layouts/application.html.erb]\n'data-controller=app-layout privacy-mode sidebar-resize'"]
  mobileSidebar["Mobile Account Sidebar (overlay)\n[app/views/accounts/_account_sidebar_tabs.html.erb]"]
  mobileTopNav["Mobile Top Navigation Bar (lg:hidden)\n[app/views/layouts/application.html.erb:50-73]"]
  desktopLeftNav["Desktop Icon-only Navbar (fixed w-[84px])\n[app/views/layouts/application.html.erb:76-103]"]
  desktopLeftSidebar["Desktop Left Sidebar (collapsible/resizable)\n[app/views/layouts/application.html.erb:106-144]"]
  main["[main#main]\nPage content yield"]

  root --> mobileSidebar
  root --> mobileTopNav
  root --> desktopLeftNav
  root --> desktopLeftSidebar
  root --> main
```
**Sources:** [app/views/layouts/application.html.erb:24-148](), [app/views/layouts/application.html.erb:50-73](), [app/views/layouts/application.html.erb:76-103](), [app/views/layouts/application.html.erb:106-144]()

#### Navigation Modes

The application supports two navigation modes based on the user's state:
- **Intro Mode**: For users in an introductory state (`Current.user&.ui_layout_intro?` is true). The homepage defaults to `chats_path` [app/views/layouts/application.html.erb:1-7]().
- **Normal Mode**: The regular UI state rendering the standard navigation for Dashboard, Transactions, Reports, and the Plan hub (Budgets/Goals) [app/views/layouts/application.html.erb:8-17]().

**Sources:** [app/views/layouts/application.html.erb:1-17]()

---

## Component Architecture

Sure's UI components are implemented server-side using `view_component` in Ruby. Generic Design System components are organized under the `DS::` namespace. 

#### Design System Entity Mapping
```mermaid
flowchart TD
  subgraph "Natural Language Space"
    Tabs["Tabbed Navigation Interface"]
    Disclosure["Collapsible Content Section"]
    FilledIcon["Colored Background Icon"]
  end

  subgraph "Code Entity Space"
    DSTabs["DS::Tabs\n[app/views/accounts/_account_sidebar_tabs.html.erb:22]"]
    DSDisclosure["DS::Disclosure\n[app/views/accounts/_accountable_group.html.erb:5]"]
    DSFilledIcon["DS::FilledIcon\n[app/views/accounts/new.html.erb:31]"]
  end

  Tabs --> DSTabs
  Disclosure --> DSDisclosure
  FilledIcon --> DSFilledIcon
```
**Sources:** [app/views/accounts/_account_sidebar_tabs.html.erb:22](), [app/views/accounts/_accountable_group.html.erb:5](), [app/views/accounts/new.html.erb:31]()

---

## Helper Utilities

Implemented in `ApplicationHelper`, these helpers simplify common UI rendering tasks:

| Helper | Description |
|---|---|
| `icon` | Unified helper for rendering Lucide icons or custom SVG icons. Normalizes keys to lowercase [app/helpers/application_helper.rb:35-56](). |
| `format_money` | Formats monetary values respecting currency and locale via the `Money` library [app/helpers/application_helper.rb:147-151](). |
| `plan_nav_item` | Dynamically returns either the "Plan" hub (if preview features are enabled) or the standard "Budgets" link [app/helpers/application_helper.rb:96-115](). |
| `preview_gated_nav_item` | Conditionally shows navigation links based on the `preview_features_enabled?` flag [app/helpers/application_helper.rb:85-88](). |
| `markdown` | Safely renders Markdown to HTML using Redcarpet [app/helpers/application_helper.rb:196-218](). |

**Sources:** [app/helpers/application_helper.rb:35-218]()

---

## Design System & Theming

The design system uses a combination of ViewComponents and Stimulus for interactivity.

- **Sidebar Management**: The `AppLayoutController` handles toggling sidebars and persisting user preferences for `show_sidebar` and `show_ai_sidebar` via `PATCH` requests to the user resource [app/javascript/controllers/app_layout_controller.js:22-61]().
- **Form System**: Styled forms use a custom `StyledFormBuilder` via the `styled_form_with` helper [app/helpers/application_helper.rb:12-15]().
- **Real-time Updates**: `Family::SyncCompleteEvent` broadcasts `turbo-stream` updates to replace the `sync-toast` and `accounts-sync-controls` elements when background synchronization finishes [app/models/family/sync_complete_event.rb:8-37]().
- **Settings Layout**: A specialized layout `layouts/settings.html.erb` provides a two-column interface for configuration pages, utilizing `preserve-scroll` and `settings-scroll` controllers [app/views/layouts/settings.html.erb:1-49]().
- **Account Creation Wizard**: A multi-step interface for adding various account types (Depository, Investment, Crypto, etc.) with support for manual entry or provider linking [app/views/accounts/new.html.erb:1-40]().

**Sources:** [app/javascript/controllers/app_layout_controller.js:22-61](), [app/helpers/application_helper.rb:12-15](), [app/models/family/sync_complete_event.rb:8-37](), [app/views/layouts/settings.html.erb:1-49](), [app/views/accounts/new.html.erb:1-40]()

---

# Summary

This UI & UX architecture chapter situates the major web interface building blocks within the Sure Rails codebase.

#### UI Architecture Overview
```mermaid
flowchart TD
  UI["User Interface & Experience"]
  Nav["Navigation System"]
  Layout["Layout Shell"]
  DesignSys["Design System & Components"]

  Layout -->|ERB & Stimulus| AppLayout["[app/views/layouts/application.html.erb]\n(app-layout, privacy-mode, sidebar-resize)"]
  
  DesignSys --> DS["DS:: Components\n(Tabs, Disclosure, FilledIcon, Link)"]
  DesignSys --> Helpers["ApplicationHelper\n(icon, format_money, markdown)"]

  UI --> Layout
  UI --> Nav
  UI --> DesignSys
```
**Sources:** [app/views/layouts/application.html.erb:23-148](), [app/helpers/application_helper.rb:1-225](), [app/views/accounts/_account_sidebar_tabs.html.erb:22-31]()

Please explore the linked child pages below for focused technical deep-dives:
- [Application Layout & Navigation](#4.1)
- [Dashboard System](#4.2)
- [Reports & Analytics](#4.3)
- [Design System & UI Components](#4.4)

---

