<!-- source: DeepWiki mcp.deepwiki.com · repo dsh-market/dsh-market · page 6 Client UI Components · fetched 2026-11-13 -->

# Client UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/client.js](client/client.js)
- [src/client/Market.module.css](src/client/Market.module.css)
- [src/client/MarketSection.tsx](src/client/MarketSection.tsx)

</details>



The `dsh-market` client is a React-based single-page application (SPA) injected into the DeepSeek Harness (DSH) settings interface. It provides a unified interface for plugin discovery, installation management, theme selection, and system diagnostics. The UI is built on a custom CSS module design system that consumes DSH design tokens, ensuring visual consistency with the host application.

## Component Hierarchy

The entry point for the market UI is the `MarketSection` component, which manages the primary navigation and state orchestration. It coordinates data fetching from the host API and renders the appropriate sub-views based on the active tab.

### Core Component Tree

```mermaid
graph TD
    subgraph "Market UI Root"
        MS["MarketSection (src/client/MarketSection.tsx)"]
    end

    subgraph "Navigation Tabs"
        MS --> T1["Discover Tab"]
        MS --> T2["Themes Tab"]
        MS --> T3["Installed Tab"]
        MS --> T4["Backup Tab"]
        MS --> T5["Diagnostics Tab"]
    end

    subgraph "Shared UI Entities"
        T1 --> PC["Plugin Card"]
        T3 --> PC
        T2 --> TC["Theme Card"]
        T5 --> DIAG["Diagnostics (src/client/Diagnostics.tsx)"]
    end

    subgraph "Overlays & Feedback"
        MS --> IT["InstallToast"]
        MS --> MODAL["Action Modals (Install/Uninstall)"]
    end
```

**Sources:**
- `src/client/MarketSection.tsx:1-45` (Component imports and tab structure)
- `src/client/MarketSection.tsx:36` (Diagnostics component integration)
- `src/client/Market.module.css:8-18` (Root layout and body scrolling)

## Design System & Styling

The UI utilizes a "bundle-pure" CSS Module approach. While layout and bespoke components (like progress bars or theme swatches) are defined locally, all interactive primitives and color tokens are inherited from the DSH host environment.

### CSS Design Tokens
The market uses `--dsw-alias-*` variables for theming. This allows the UI to automatically adapt when the user switches themes within DSH.

| Token Category | Example Variable | Usage |
|:---|:---|:---|
| **Backgrounds** | `--dsw-alias-bg-layer-1` | Card backgrounds [src/client/Market.module.css:43]() |
| **Borders** | `--dsw-alias-border-l2` | Tab separators and card borders [src/client/Market.module.css:12]() |
| **Labels** | `--dsw-alias-label-primary` | Main text color [src/client/Market.module.css:8]() |
| **States** | `--dsw-alias-state-success-primary` | "Live" status indicator [src/client/Market.module.css:62]() |

### UI Primitives
The project depends on a set of `REQUIRED_PRIMITIVES` provided by the host. If the host version is too old to provide these, the market will fail to mount to prevent runtime crashes.
- **Components:** `Button`, `Input`, `Menu`, `Modal`, `Toast`, `Tooltip`, `DisclosureRow`.
- **Icons:** A standardized set of `Icon*` components for consistent iconography.

**Sources:**
- `src/client/MarketSection.tsx:7-34` (Primitive imports)
- `src/client/Market.module.css:1-6` (Design system overview)
- `client/client.js:35-186` (Bilingual locale definitions)

## Key Subsystems

The UI is divided into several specialized areas, each handled by specific logic in `MarketSection.tsx` or dedicated child components.

### Market Navigation & Plugin Cards
The main interface for browsing the curated registry and managing installed plugins. It includes a complex pipeline for filtering, sorting, and paginating plugins based on metadata like categories, star counts, and release dates.
- For details, see [MarketSection & Plugin Cards](#6.1).

### Theme Management
A specialized view for plugins categorized as themes. It enforces a "one-active-theme" rule and provides visual swatches to preview colors before applying them.
- For details, see [Themes Tab & Theme Management](#6.2).

### Diagnostics & AI Fix
A technical panel that analyzes the current profile for dependency conflicts, orphan patches, or load order issues. It provides an "AI Fix" feature to generate prompts for LLM-assisted troubleshooting.
- For details, see [Diagnostics & Bundle Ordering](#5).

### Localization
The entire UI is bilingual (Simplified Chinese and English). The `Translate` function (`t`) is bound to the current host locale and handles dynamic string replacement for complex messages like progress updates.
- For details, see [Localization & UI Primitives](#6.3).

**Sources:**
- `src/client/MarketSection.tsx:102-107` (Phase labels for progress tracking)
- `src/client/MarketSection.tsx:139-167` (Screenshot strip logic)
- `client/client.js:35-45` (Locale keys for navigation)

---

