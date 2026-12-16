<!-- source: DeepWiki mcp.deepwiki.com · repo yi1108/printfilm · page 6 User-Facing Frontend · fetched 2026-11-12 -->

# User-Facing Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- frontend/src/App.tsx
- frontend/src/components/ui/HelpCenter.tsx
- frontend/src/i18n/locales/en/shell.ts
- frontend/src/i18n/locales/zh/shell.ts
- frontend/src/pages/HelpPage.tsx
- frontend/src/pages/ToolsPage.tsx
- frontend/src/styles/printfilm.css

</details>



## Purpose and Scope

The user-facing frontend of PRINTFILM is built as a modern React 19 single-page application powered by Vite, TypeScript, and React Router [README.md:87-87, frontend/src/App.tsx:1-30](). It provides the complete creator experience, spanning public marketing pages, workspace orchestration for both AI Short Videos (Kepu) and AI Dramas, user authentication, billing alerts, shared UI primitives, and multi-language support.

This page serves as a high-level parent overview of the frontend subsystem. For implementation specifics, consult the designated child pages:
- [App Shell, Routing & Marketing Pages](#6.1)
- [Studio Workspace (Kepu UI)](#6.2)
- [Auth, Settings & Shared UI](#6.3)
- [Internationalization & Theming](#6.4)

```mermaid
title "Frontend Architecture & Child Navigation"
graph TD
  Root["Frontend Root App\nfrontend/src/App.tsx"] --> Shell["App Shell & Routing\nfrontend/src/components/layout/AppShell.tsx"]
  Root --> Studio["Studio & Drama Workspaces\nfrontend/src/pages/StudioPage.tsx"]
  Root --> AuthSettings["Auth & Settings\nfrontend/src/pages/AuthPage.tsx"]
  Root --> I18nTheme["I18n & Theming\nfrontend/src/i18n/"]

  Root --> Child1["6.1 App Shell, Routing & Marketing Pages"]
  Root --> Child2["6.2 Studio Workspace (Kepu UI)"]
  Root --> Child3["6.3 Auth, Settings & Shared UI"]
  Root --> Child4["6.4 Internationalization & Theming"]
```
Sources: `frontend/src/App.tsx:1-76`, `README.md:87-90`

---

## 6.1 App Shell, Routing & Marketing Pages

The application routing layer is centralized in `frontend/src/App.tsx`, mapping paths to respective pages wrapped inside a global `BrowserRouter` and hosting global UI overlays such as `DialogHost`, `BillingAlertHost`, and `DramaGenQueuePanel` [frontend/src/App.tsx:33-75](). 

The navigation shell (`AppShell`) provides consistent branding, sticky navigation headers (`pf-nav`), language switchers, and responsive footer links. Marketing, legal, and utility pages—including the home page (`HomePage`), tool discovery (`ToolsPage`), help center (`HelpPage`), pricing, terms, and privacy policies—rely on this unified layout container to maintain design continuity across public and authenticated routes.

For comprehensive details on route declarations, site navigation components, and marketing views, see [App Shell, Routing & Marketing Pages](#6.1).

```mermaid
title "Routing & Navigation Entity Flow"
graph LR
  Router["BrowserRouter\nfrontend/src/App.tsx"] --> Routes["Route Definitions"]
  Routes --> Home["HomePage\nfrontend/src/pages/HomePage.tsx"]
  Routes --> Tools["ToolsPage\nfrontend/src/pages/ToolsPage.tsx"]
  Routes --> Help["HelpPage\nfrontend/src/pages/HelpPage.tsx"]
  Routes --> Shell["AppShell\nfrontend/src/components/layout/AppShell.tsx"]
  Shell --> Nav["pf-nav\nfrontend/src/styles/printfilm.css"]
```
Sources: `frontend/src/App.tsx:33-76`, `frontend/src/styles/printfilm.css:32-186`, `frontend/src/pages/ToolsPage.tsx:1-76`

---

## 6.2 Studio Workspace (Kepu UI)

The Kepu (Short Video) Studio offers a guided pipeline for creating theme-driven or script-driven short videos. Users begin at project creation (`CreateProjectPage`), proceed through style configuration (`StyleConfigPage`), fine-tune individual shots in the storyboard workspace (`StoryboardPage`), and track execution history (`HistoryPage`).

The workspace enforces runtime validations, such as segment duration limits and shot status tracking (e.g., draft, scripting, imaging, videoing, composing, done), updating users via real-time status helpers and progress indicators.

For step-by-step documentation on storyboard states, segment duration clamping, and project lifecycles, see [Studio Workspace (Kepu UI)](#6.2).

```mermaid
title "Kepu Studio Pipeline Flow"
graph TD
  New["CreateProjectPage\nfrontend/src/pages/studio/CreateProjectPage.tsx"] --> Style["StyleConfigPage\nfrontend/src/pages/studio/StyleConfigPage.tsx"]
  Style --> Board["StoryboardPage\nfrontend/src/pages/studio/StoryboardPage.tsx"]
  Board --> Editor["EditorPage\nfrontend/src/pages/studio/EditorPage.tsx"]
  Editor --> History["HistoryPage\nfrontend/src/pages/HistoryPage.tsx"]
```
Sources: `frontend/src/App.tsx:51-55`

---

## 6.3 Auth, Settings & Shared UI

Authentication and user settings are handled through dedicated interfaces like `AuthPage` and `SettingsPage`. `AuthPage` provides validation for credentials, registration, and password recovery workflows. `SettingsPage` organizes user profiles, project histories, and team configurations into categorized tabs.

Shared UI primitives—such as reusable modals (`Modal`), global notification hosts (`DialogHost`), and vector icon integrations—ensure consistent interactive patterns across the application. Billing alerts and consumption warnings are surfaced dynamically via `BillingAlertHost`.

For implementation details on form validators, settings panels, asset libraries, and UI component APIs, see [Auth, Settings & Shared UI](#6.3).

```mermaid
title "Shared UI & Settings Component Structure"
graph TD
  Settings["SettingsPage\nfrontend/src/pages/SettingsPage.tsx"] --> Tabs["Account & Project Tabs"]
  Auth["AuthPage\nfrontend/src/pages/AuthPage.tsx"] --> Val["Validation Logic"]
  Shared["Shared Primitives"] --> Modals["Modal / DialogHost\nfrontend/src/components/ui/DialogHost.tsx"]
  Shared --> Alerts["BillingAlertHost\nfrontend/src/components/billing/BillingAlertHost.tsx"]
```
Sources: `frontend/src/App.tsx:2-6`, `frontend/src/App.tsx:15-15`

---

## 6.4 Internationalization & Theming

PRINTFILM features a lightweight, robust internationalization system supporting English (`en`) and Chinese (`zh`) locale dictionaries [frontend/src/i18n/locales/en/shell.ts:3-224, frontend/src/i18n/locales/zh/shell.ts:3-222](). The translation bundles cover meta descriptions, generic actions, navigation labels, authentication prompts, and status descriptions.

Visual styling and layout design tokens are declared in `frontend/src/styles/printfilm.css`, establishing standard shell dimensions, CSS custom properties (`--pf-bg`, `--pf-ink`, `--pf-lime`), sticky navigation behavior, and responsive grid layouts for workspaces and marketing cards [frontend/src/styles/printfilm.css:1-323]().

For deep dives into locale dictionary structures, translation helpers, and design token specifications, see [Internationalization & Theming](#6.4).

```mermaid
title "I18n & Theming System Entities"
graph LR
  I18n["I18n Context\nfrontend/src/i18n/"] --> En["English Bundle\nen/shell.ts"]
  I18n --> Zh["Chinese Bundle\nzh/shell.ts"]
  Css["Design Tokens\nprintfilm.css"] --> ShellStyles[".pf-shell & .pf-nav"]
```
Sources: `frontend/src/styles/printfilm.css:1-45`, `frontend/src/i18n/locales/en/shell.ts:3-20`, `frontend/src/i18n/locales/zh/shell.ts:3-20`

---

