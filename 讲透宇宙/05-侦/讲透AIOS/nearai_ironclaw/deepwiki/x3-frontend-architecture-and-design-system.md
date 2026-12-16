<!-- source: DeepWiki mcp.deepwiki.com · repo nearai/ironclaw · extra page Frontend Architecture and Design System · fetched 2026-11-16 -->

# Frontend Architecture and Design System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/product/ironclaw_webui/frontend/package.json](crates/product/ironclaw_webui/frontend/package.json)
- [crates/product/ironclaw_webui/frontend/pnpm-lock.yaml](crates/product/ironclaw_webui/frontend/pnpm-lock.yaml)
- [crates/product/ironclaw_webui/frontend/public/wallet-connect.html](crates/product/ironclaw_webui/frontend/public/wallet-connect.html)
- [crates/product/ironclaw_webui/frontend/src/components/link-payload-panel.tsx](crates/product/ironclaw_webui/frontend/src/components/link-payload-panel.tsx)
- [crates/product/ironclaw_webui/frontend/src/components/pairing-web-code-panel.tsx](crates/product/ironclaw_webui/frontend/src/components/pairing-web-code-panel.tsx)
- [crates/product/ironclaw_webui/frontend/src/design-system/badge.tsx](crates/product/ironclaw_webui/frontend/src/design-system/badge.tsx)
- [crates/product/ironclaw_webui/frontend/src/design-system/card.tsx](crates/product/ironclaw_webui/frontend/src/design-system/card.tsx)
- [crates/product/ironclaw_webui/frontend/src/design-system/icons.tsx](crates/product/ironclaw_webui/frontend/src/design-system/icons.tsx)
- [crates/product/ironclaw_webui/frontend/src/design-system/input.tsx](crates/product/ironclaw_webui/frontend/src/design-system/input.tsx)
- [crates/product/ironclaw_webui/frontend/src/design-system/modal.tsx](crates/product/ironclaw_webui/frontend/src/design-system/modal.tsx)
- [crates/product/ironclaw_webui/frontend/src/design-system/primitives.tsx](crates/product/ironclaw_webui/frontend/src/design-system/primitives.tsx)
- [crates/product/ironclaw_webui/frontend/src/design-system/props.type-test.tsx](crates/product/ironclaw_webui/frontend/src/design-system/props.type-test.tsx)
- [crates/product/ironclaw_webui/frontend/src/design-system/spinner.tsx](crates/product/ironclaw_webui/frontend/src/design-system/spinner.tsx)
- [crates/product/ironclaw_webui/frontend/src/design-system/types.ts](crates/product/ironclaw_webui/frontend/src/design-system/types.ts)
- [crates/product/ironclaw_webui/frontend/src/hooks/useSidebar.ts](crates/product/ironclaw_webui/frontend/src/hooks/useSidebar.ts)
- [crates/product/ironclaw_webui/frontend/src/i18n/ar.ts](crates/product/ironclaw_webui/frontend/src/i18n/ar.ts)
- [crates/product/ironclaw_webui/frontend/src/i18n/de.ts](crates/product/ironclaw_webui/frontend/src/i18n/de.ts)
- [crates/product/ironclaw_webui/frontend/src/i18n/en.ts](crates/product/ironclaw_webui/frontend/src/i18n/en.ts)
- [crates/product/ironclaw_webui/frontend/src/i18n/es.ts](crates/product/ironclaw_webui/frontend/src/i18n/es.ts)
- [crates/product/ironclaw_webui/frontend/src/i18n/fr.ts](crates/product/ironclaw_webui/frontend/src/i18n/fr.ts)
- [crates/product/ironclaw_webui/frontend/src/i18n/hi.ts](crates/product/ironclaw_webui/frontend/src/i18n/hi.ts)
- [crates/product/ironclaw_webui/frontend/src/i18n/ja.ts](crates/product/ironclaw_webui/frontend/src/i18n/ja.ts)
- [crates/product/ironclaw_webui/frontend/src/i18n/ko.ts](crates/product/ironclaw_webui/frontend/src/i18n/ko.ts)
- [crates/product/ironclaw_webui/frontend/src/i18n/pt-BR.ts](crates/product/ironclaw_webui/frontend/src/i18n/pt-BR.ts)
- [crates/product/ironclaw_webui/frontend/src/i18n/uk.ts](crates/product/ironclaw_webui/frontend/src/i18n/uk.ts)
- [crates/product/ironclaw_webui/frontend/src/i18n/zh-CN.ts](crates/product/ironclaw_webui/frontend/src/i18n/zh-CN.ts)
- [crates/product/ironclaw_webui/frontend/src/layout/gateway-layout.stories.tsx](crates/product/ironclaw_webui/frontend/src/layout/gateway-layout.stories.tsx)
- [crates/product/ironclaw_webui/frontend/src/lib/api-boundary.test.ts](crates/product/ironclaw_webui/frontend/src/lib/api-boundary.test.ts)
- [crates/product/ironclaw_webui/frontend/src/lib/api.test.ts](crates/product/ironclaw_webui/frontend/src/lib/api.test.ts)
- [crates/product/ironclaw_webui/frontend/src/lib/api.ts](crates/product/ironclaw_webui/frontend/src/lib/api.ts)
- [crates/product/ironclaw_webui/frontend/src/lib/channel-connection-events.ts](crates/product/ironclaw_webui/frontend/src/lib/channel-connection-events.ts)
- [crates/product/ironclaw_webui/frontend/src/lib/channel-setup-api.ts](crates/product/ironclaw_webui/frontend/src/lib/channel-setup-api.ts)
- [crates/product/ironclaw_webui/frontend/src/lib/device-link-api.test.ts](crates/product/ironclaw_webui/frontend/src/lib/device-link-api.test.ts)
- [crates/product/ironclaw_webui/frontend/src/lib/device-link-api.ts](crates/product/ironclaw_webui/frontend/src/lib/device-link-api.ts)
- [crates/product/ironclaw_webui/frontend/src/lib/device-push.test.ts](crates/product/ironclaw_webui/frontend/src/lib/device-push.test.ts)
- [crates/product/ironclaw_webui/frontend/src/lib/device-push.ts](crates/product/ironclaw_webui/frontend/src/lib/device-push.ts)
- [crates/product/ironclaw_webui/frontend/src/lib/extension-pairing-api.test.ts](crates/product/ironclaw_webui/frontend/src/lib/extension-pairing-api.test.ts)
- [crates/product/ironclaw_webui/frontend/src/lib/notifications.ts](crates/product/ironclaw_webui/frontend/src/lib/notifications.ts)
- [crates/product/ironclaw_webui/frontend/src/pages/automations/components/automation-detail-panel.test.ts](crates/product/ironclaw_webui/frontend/src/pages/automations/components/automation-detail-panel.test.ts)
- [crates/product/ironclaw_webui/frontend/src/pages/automations/components/automations-summary-strip.tsx](crates/product/ironclaw_webui/frontend/src/pages/automations/components/automations-summary-strip.tsx)
- [crates/product/ironclaw_webui/frontend/src/pages/chat/components/activity-run.tsx](crates/product/ironclaw_webui/frontend/src/pages/chat/components/activity-run.tsx)
- [crates/product/ironclaw_webui/frontend/src/pages/chat/components/markdown-renderer.tsx](crates/product/ironclaw_webui/frontend/src/pages/chat/components/markdown-renderer.tsx)
- [crates/product/ironclaw_webui/frontend/src/pages/chat/components/tool-activity.test.ts](crates/product/ironclaw_webui/frontend/src/pages/chat/components/tool-activity.test.ts)
- [crates/product/ironclaw_webui/frontend/src/pages/chat/components/tool-activity.tsx](crates/product/ironclaw_webui/frontend/src/pages/chat/components/tool-activity.tsx)
- [crates/product/ironclaw_webui/frontend/src/pages/workspace/lib/workspace-api.test.ts](crates/product/ironclaw_webui/frontend/src/pages/workspace/lib/workspace-api.test.ts)

</details>



## Purpose and Scope

This page documents the frontend architecture and design system of `ironclaw_webui`, the React single-page application (SPA) embedded within the IronClaw web gateway. It details the component structure, the core design-system primitives (`SelectMenu`, `Modal`, `InlineNotice`, and core inputs), the icon management subsystem, the multi-language internationalization (i18n) localization packs, and the API boundary helper modules that link the browser environment to the Axum backend.

---

## React SPA Structure and Component Layout

The frontend codebase is housed under `crates/product/ironclaw_webui/frontend/` and follows a modular domain layout. The application layout divides responsibilities into distinct view routers, state hooks, and presentation components.

```mermaid
graph TD
    subicon["NaturalLanguage: Browser Gateway Client"] -->|Renders| AppRoot["CodeEntity: [crates/product/ironclaw_webui/frontend/src/App.tsx]()"]
    AppRoot --> RouteRouter["CodeEntity: [crates/product/ironclaw_webui/frontend/src/router.tsx]()"]
    RouteRouter --> ChatPage["CodeEntity: [crates/product/ironclaw_webui/frontend/src/pages/chat/index.tsx]()"]
    RouteRouter --> WorkspacePage["CodeEntity: [crates/product/ironclaw_webui/frontend/src/pages/workspace/index.tsx]()"]
    RouteRouter --> SettingsPage["CodeEntity: [crates/product/ironclaw_webui/frontend/src/pages/settings/index.tsx]()"]
    RouteRouter --> AdminPage["CodeEntity: [crates/product/ironclaw_webui/frontend/src/pages/admin/index.tsx]()"]
    RouteRouter --> LogsPage["CodeEntity: [crates/product/ironclaw_webui/frontend/src/pages/logs/index.tsx]()"]
```
*Sources: [crates/product/ironclaw_webui/frontend/src/App.tsx]()*, [crates/product/ironclaw_webui/frontend/src/router.tsx]()

---

## Design-System Primitives

The design system establishes a uniform look-and-feel across all operator surfaces using lightweight, accessible React components. 

* **`Modal`**: Manages overlay dialogs, focus trapping, and backdrop click handlers (`[crates/product/ironclaw_webui/frontend/src/design-system/modal.tsx]()`).
* **`SelectMenu`**: Provides dropdown selection with keyboard navigation and custom option renderers (`[crates/product/ironclaw_webui/frontend/src/design-system/primitives.tsx]()`).
* **`InlineNotice`**: Displays contextual alerts, warning banners, and success notices with severity-based styling (`[crates/product/ironclaw_webui/frontend/src/design-system/primitives.tsx]()`).
* **Inputs & Badges**: Standardized input fields, buttons, and badge indicators for operational states (`[crates/product/ironclaw_webui/frontend/src/design-system/input.tsx](), [crates/product/ironclaw_webui/frontend/src/design-system/badge.tsx]()`).

```mermaid
graph TD
    subds["NaturalLanguage: Design System Primitives"] --> ModalComp["CodeEntity: [crates/product/ironclaw_webui/frontend/src/design-system/modal.tsx]()"]
    subds --> PrimitiveComp["CodeEntity: [crates/product/ironclaw_webui/frontend/src/design-system/primitives.tsx]()"]
    subds --> InputComp["CodeEntity: [crates/product/ironclaw_webui/frontend/src/design-system/input.tsx]()"]
    subds --> CardComp["CodeEntity: [crates/product/ironclaw_webui/frontend/src/design-system/card.tsx]()"]
```
*Sources: [crates/product/ironclaw_webui/frontend/src/design-system/modal.tsx](), [crates/product/ironclaw_webui/frontend/src/design-system/primitives.tsx](), [crates/product/ironclaw_webui/frontend/src/design-system/input.tsx](), [crates/product/ironclaw_webui/frontend/src/design-system/card.tsx]()`

---

## Icon System and Glyph Management

Icons are encapsulated within a centralized SVG path registry component (`Icon`). The system uses a canonical list derived directly from a path dictionary (`paths`), preventing runtime drift or missing glyph errors. Unknown names fall back to a default spark icon (`[crates/product/ironclaw_webui/frontend/src/design-system/icons.tsx:1-179]()`).

```mermaid
graph TD
    subicons["NaturalLanguage: Icon Registry & Renderer"] --> IconDef["CodeEntity: [crates/product/ironclaw_webui/frontend/src/design-system/icons.tsx:3-141]()"]
    subicons --> IconFunc["CodeEntity: [crates/product/ironclaw_webui/frontend/src/design-system/icons.tsx:158-179]()"]
    IconDef -->|Supplies Paths| IconFunc
    IconFunc -->|Renders SVG| Dom["Browser DOM"]
```
*Sources: [crates/product/ironclaw_webui/frontend/src/design-system/icons.tsx:3-179]()*

---

## i18n Localization Packs and Translation Registry

Internationalization is managed via locale-specific registration modules that register key-value translation dictionaries into a global runtime registry (`[crates/product/ironclaw_webui/frontend/src/lib/i18n.ts]()`). Supported languages include English (`en`), French (`fr`), Simplified Chinese (`zh-CN`), Ukrainian (`uk`), Brazilian Portuguese (`pt-BR`), Korean (`ko`), Arabic (`ar`), Hindi (`hi`), Spanish (`es`), Japanese (`ja`), and German (`de`).

```mermaid
graph TD
    subi18n["NaturalLanguage: Localization System"] --> RegLib["CodeEntity: [crates/product/ironclaw_webui/frontend/src/lib/i18n.ts]()"]
    RegLib --> PackEn["CodeEntity: [crates/product/ironclaw_webui/frontend/src/i18n/en.ts:1-10]()"]
    RegLib --> PackFr["CodeEntity: [crates/product/ironclaw_webui/frontend/src/i18n/fr.ts:1-7]()"]
    RegLib --> PackZh["CodeEntity: [crates/product/ironclaw_webui/frontend/src/i18n/zh-CN.ts:1-7]()"]
    RegLib --> PackUk["CodeEntity: [crates/product/ironclaw_webui/frontend/src/i18n/uk.ts:1-7]()"]
    RegLib --> PackDe["CodeEntity: [crates/product/ironclaw_webui/frontend/src/i18n/de.ts:1-7]()"]
```
*Sources: [crates/product/ironclaw_webui/frontend/src/i18n/en.ts:1-10](), [crates/product/ironclaw_webui/frontend/src/i18n/fr.ts:1-7](), [crates/product/ironclaw_webui/frontend/src/i18n/zh-CN.ts:1-7](), [crates/product/ironclaw_webui/frontend/src/i18n/uk.ts:1-7](), [crates/product/ironclaw_webui/frontend/src/i18n/de.ts:1-7]()`

---

## API Boundary Helpers and Client Communications

The frontend communicates with the IronClaw backend via structured API boundary helpers (`[crates/product/ironclaw_webui/frontend/src/lib/api.ts]()`). These helpers manage authentication state (bearer tokens, session cookies), SSE/WebSocket event streams, and error boundaries for HTTP requests.

* **API Client**: Wraps `fetch` with automatic header injection and error deserialization.
* **Event Streams**: Manages real-time updates for agent turns, workspace modifications, and tool approvals.

```mermaid
graph TD
    subapi["NaturalLanguage: Frontend API Boundary"] --> ApiClient["CodeEntity: [crates/product/ironclaw_webui/frontend/src/lib/api.ts]()"]
    subapi --> ApiTest["CodeEntity: [crates/product/ironclaw_webui/frontend/src/lib/api.test.ts]()"]
    subapi --> NotificationStore["CodeEntity: [crates/product/ironclaw_webui/frontend/src/lib/notifications.ts]()"]
    ApiClient -->|HTTP / SSE| Backend["Axum Gateway Server"]
```
*Sources: [crates/product/ironclaw_webui/frontend/src/lib/api.ts](), [crates/product/ironclaw_webui/frontend/src/lib/api.test.ts](), [crates/product/ironclaw_webui/frontend/src/lib/notifications.ts]()`

---

## Styling and Bundle Budgets

Styling is implemented using Tailwind CSS coupled with design system CSS variables. Bundle sizes are strictly monitored via Vite build configurations to ensure fast initial load times for local gateway deployments. Asset optimization routines bundle icons and localization packs on-demand.

* **Build Target**: Modern ES modules with optimized chunk splitting.
* **CSS Engine**: Utility-first styling with theme-aware color tokens.

```mermaid
graph TD
    subbuild["NaturalLanguage: Build and Asset Pipeline"] --> ViteConfig["CodeEntity: [crates/product/ironclaw_webui/frontend/package.json]()"]
    ViteConfig --> BundleOutput["Optimized SPA Distribution"]
```
*Sources: [crates/product/ironclaw_webui/frontend/package.json]()`

---

