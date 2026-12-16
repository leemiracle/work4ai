<!-- source: DeepWiki mcp.deepwiki.com · repo tashfeenahmed/freellmapi · page 6 Dashboard (React Frontend) · fetched 2026-11-19 -->

# Dashboard (React Frontend)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/public/favicon.svg](client/public/favicon.svg)
- [client/src/App.tsx](client/src/App.tsx)
- [client/src/components/keys/custom-provider-section.tsx](client/src/components/keys/custom-provider-section.tsx)
- [client/src/components/model-combobox.tsx](client/src/components/model-combobox.tsx)
- [client/src/components/page-header.tsx](client/src/components/page-header.tsx)
- [client/src/components/tooltip.tsx](client/src/components/tooltip.tsx)
- [client/src/components/ui/button.tsx](client/src/components/ui/button.tsx)
- [client/src/components/ui/card.tsx](client/src/components/ui/card.tsx)
- [client/src/components/ui/popover.tsx](client/src/components/ui/popover.tsx)
- [client/src/components/ui/segmented-control.tsx](client/src/components/ui/segmented-control.tsx)
- [client/src/components/ui/select.tsx](client/src/components/ui/select.tsx)
- [client/src/index.css](client/src/index.css)
- [desktop/renderer/popover.html](desktop/renderer/popover.html)
- [desktop/src/preload.ts](desktop/src/preload.ts)
- [server/src/__tests__/routes/keys-export-custom-roundtrip.test.ts](server/src/__tests__/routes/keys-export-custom-roundtrip.test.ts)

</details>



The FreeLLMAPI Dashboard is a React-based Single Page Application (SPA) serving as the primary administrative interface for managing the inference proxy, tracking provider keys, configuring fallback routing chains, and testing models interactively.

Built with React 19, TypeScript, Tailwind CSS 4, and TanStack Query v5 [client/src/App.tsx:3-4](), the frontend is embedded directly within the Express server and supports both browser-based web access and desktop app wrapping via Electron [client/src/App.tsx:146-148]().

---

## 1. Navigation & Routing Structure

Client-side routing is managed via `react-router-dom` [client/src/App.tsx:2](). The main application layout defines primary navigation items covering chat fallback tables, the interactive playground, key management vaults, agent setup guides, analytics, and license management [client/src/App.tsx:67-74]().

Modality-specific pages (`FallbackPage`, `EmbeddingsPage`, `ImagePage`, `VideoPage`, `AudioPage`, `FusionPage`) are organized under dropdown submenus to keep the top-level bar clean [client/src/App.tsx:79-86](). Similarly, server logs (`LogsPage`) hang off the analytics tree rather than taking up primary navbar slots [client/src/App.tsx:88-93]().

| Path | Component | Description |
| :--- | :--- | :--- |
| `/models/chat` | `FallbackPage` | Drag-and-drop routing table and model fallback reordering [client/src/App.tsx:31](). |
| `/keys` | `KeysPage` | Provider key vault, custom endpoint registration, and quota management [client/src/App.tsx:29](). |
| `/analytics` | `AnalyticsPage` | Visual token usage, TTFT metrics, and error distributions [client/src/App.tsx:40](). |
| `/playground` | `PlaygroundPage` | Interactive multi-turn chat testing environment [client/src/App.tsx:30](). |
| `/agents` | `AgentsPage` | Auto-configuration guides for coding agents [client/src/App.tsx:44](). |
| `/premium` | `PremiumPage` | Catalog subscription tiers and license management [client/src/App.tsx:42](). |

Sources: [client/src/App.tsx:2](), [client/src/App.tsx:29-44](), [client/src/App.tsx:67-93]()

---

## 2. Core Infrastructure & Data Flow

The dashboard relies on several core infrastructure providers initialized at the root of the React application in `client/src/App.tsx`:

*   **QueryClient & Mutation Management**: Configured with a default `staleTime` of 30 seconds (`queryClient`) to prevent redundant network requests during mount storms [client/src/App.tsx:49-58](). A global `MutationCache` automatically intercepts failed mutations and surfaces toast errors, unless explicitly bypassed with `meta: { silenceToast: true }` [client/src/App.tsx:59-64]().
*   **Authentication Gate**: All administrative routes are guarded by the `AuthGate` wrapper component [client/src/App.tsx:17]() to secure proxy access.
*   **Theming & Desktop Integration**: Supports dark mode via `ThemeProvider` [client/src/App.tsx:28]() and adapts automatically when running inside the Electron desktop shell by reading `window.__FREEAPI_DESKTOP__` [client/src/App.tsx:146-148](). This enables translucent glass backdrops (`html.desktop`) [client/src/index.css:143-149]() and turns the navigation bar into a draggable window title bar, communicating theme/locale updates through `desktop/src/preload.ts` [desktop/src/preload.ts:65-79]().

Sources: [client/src/App.tsx:17](), [client/src/App.tsx:28](), [client/src/App.tsx:49-64](), [client/src/App.tsx:146-148](), [client/src/index.css:143-149](), [desktop/src/preload.ts:65-79]()

---

## 3. Shared UI Component Library & Command Palette

To maintain visual and functional consistency across feature modules, the frontend utilizes a shared UI component library built on top of Tailwind CSS and Base UI primitives:

*   **Command Palette**: A global command menu (`CommandPalette`) accessible via keyboard shortcuts or the search icon for quick navigation and actions [client/src/App.tsx:18-19]().
*   **Model Combobox**: A searchable model selector (`ModelCombobox`) supporting substring filtering over identifiers, custom display names, provider badges, and tool/vision notes [client/src/components/model-combobox.tsx:1-164]().
*   **Custom Provider Section**: Reusable input forms (`CustomProviderSection`) for registering custom OpenAI-compatible endpoints with auto-model discovery options [client/src/components/keys/custom-provider-section.tsx:1-165]().
*   **Tooltip & Layout Components**: Portal-based tooltips (`Tooltip`) that avoid clipping inside table scroll containers [client/src/components/tooltip.tsx:4-7]().

Sources: [client/src/App.tsx:18-19](), [client/src/components/model-combobox.tsx:1-164](), [client/src/components/keys/custom-provider-section.tsx:1-165](), [client/src/components/tooltip.tsx:4-7]()

---

## 4. UI-to-Backend Architecture

```mermaid
graph TD
    subgraph "React UI (Client Space)"
        App["App.tsx"]
        AuthGate["AuthGate (auth-gate.tsx)"]
        QueryClient["QueryClient (App.tsx)"]
        KeysPage["KeysPage.tsx"]
        FallbackPage["FallbackPage.tsx"]
    end

    subgraph "Backend API (Server Space)"
        AuthRouter["/api/auth (auth.ts)"]
        KeysRouter["/api/keys (keys.ts)"]
        FallbackRouter["/api/fallback (fallback.ts)"]
        ProxyRouter["/v1 (proxy.ts)"]
    end

    QueryClient -- "apiFetch()" --> KeysRouter
    QueryClient -- "apiFetch()" --> FallbackRouter
    AuthGate -- "checkStatus()" --> AuthRouter
    KeysPage -- "Mutation" --> KeysRouter
    FallbackPage -- "Reorder Chain" --> FallbackRouter
```
Sources: [client/src/App.tsx:17](), [client/src/App.tsx:49](), [client/src/App.tsx:29](), [client/src/App.tsx:31]()

---

## 5. Component Composition Map

```mermaid
graph LR
    subgraph "Shared UI Components"
        Combo["ModelCombobox (model-combobox.tsx)"]
        Tooltip["Tooltip (tooltip.tsx)"]
    end

    subgraph "Feature Pages & Sections"
        CustomSec["CustomProviderSection (custom-provider-section.tsx)"]
        Keys["KeysPage.tsx"]
        Playground["PlaygroundPage.tsx"]
        Fallback["FallbackPage.tsx"]
    end

    Keys --> CustomSec
    Keys --> Combo
    CustomSec --> Tooltip
    Playground --> Combo
    Combo --> Tooltip
```
Sources: [client/src/components/model-combobox.tsx:1-164](), [client/src/components/tooltip.tsx:1-91](), [client/src/components/keys/custom-provider-section.tsx:1-165]()

---

## 6. Sub-Topics & Child Pages

For granular technical details on specific dashboard subsystems, refer to the child pages:

- **[Key Management UI](#6.1)** — The `KeysPage` and its sub-components: adding/editing/deleting provider keys, custom endpoint registration, import/export pipeline, quota signals, unified key display, client profiles, and Anthropic mapping.
- **[Models & Fallback Management UI](#6.2)** — The `FallbackPage` and `ModelDetailPage`: drag-and-drop chain reordering, routing strategy selector, model overrides, unified model grouping, axis bars, guardrail multipliers, Penalty Inspector, and named profiles.
- **[Analytics Dashboard UI](#6.3)** — The `AnalyticsPage`: KPI summary, platform/model/key breakdowns, timeline charts, error distribution, cost-savings estimation, TTFT metrics, client IP/UA tracking, and the two-tier data persistence strategy.
- **[Playground & Premium UI](#6.4)** — The `PlaygroundPage` for interactive model testing, conversation sidebar and settings rail, the `PremiumPage` for license management and catalog tier selection, and markdown rendering.
- **[Internationalization (i18n)](#6.5)** — The i18n system: 60 supported locales including RTL support, `I18nProvider`, locale switching, desktop locale mirroring via IPC, the `SUPPORTED_LOCALES` registry, and key terminology translations.

Sources: [client/src/App.tsx:25](), [client/src/App.tsx:29-44]()

---

