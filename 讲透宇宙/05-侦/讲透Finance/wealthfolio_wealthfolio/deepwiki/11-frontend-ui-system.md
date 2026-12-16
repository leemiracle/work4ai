<!-- source: DeepWiki mcp.deepwiki.com · repo wealthfolio/wealthfolio · page 11 Frontend UI System · fetched 2026-11-12 -->

# Frontend UI System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/frontend/src/components/history-chart-marker.tsx](apps/frontend/src/components/history-chart-marker.tsx)
- [apps/frontend/src/components/history-chart-symbol.tsx](apps/frontend/src/components/history-chart-symbol.tsx)
- [apps/frontend/src/components/sonner.tsx](apps/frontend/src/components/sonner.tsx)
- [apps/frontend/src/globals.css](apps/frontend/src/globals.css)
- [apps/frontend/src/pages/activity/components/activity-date-list.tsx](apps/frontend/src/pages/activity/components/activity-date-list.tsx)
- [apps/frontend/src/pages/activity/components/activity-date-sheet.tsx](apps/frontend/src/pages/activity/components/activity-date-sheet.tsx)
- [apps/frontend/src/pages/asset/asset-history-card.tsx](apps/frontend/src/pages/asset/asset-history-card.tsx)
- [packages/ui/src/components/financial/currency-input.tsx](packages/ui/src/components/financial/currency-input.tsx)
- [packages/ui/src/components/ui/budget-gauge.tsx](packages/ui/src/components/ui/budget-gauge.tsx)
- [packages/ui/src/components/ui/icons.tsx](packages/ui/src/components/ui/icons.tsx)
- [packages/ui/src/components/ui/month-year-picker.tsx](packages/ui/src/components/ui/month-year-picker.tsx)
- [packages/ui/src/components/ui/page.tsx](packages/ui/src/components/ui/page.tsx)
- [packages/ui/src/components/ui/responsive-select.tsx](packages/ui/src/components/ui/responsive-select.tsx)
- [packages/ui/src/index.ts](packages/ui/src/index.ts)

</details>



The Wealthfolio UI is built on a modular architecture that separates design primitives, financial-specific components, and page-level orchestration. It leverages a shared UI package to ensure visual and functional consistency across the Desktop (Tauri), Mobile (Tauri), and Web (Axum) platforms.

## Shared UI Package (`@wealthfolio/ui`)

The core of the frontend is the `@wealthfolio/ui` package. This package contains the design system, atomic components, and financial-specific UI primitives used throughout the application.

*   **Design System:** Built with Tailwind CSS v4 and the **Flexoki** color palette [apps/frontend/src/globals.css:92-211](). It uses a "Liquid Glass" aesthetic with backdrop blurs and smooth transitions for a native app feel [packages/ui/src/components/ui/page.tsx:141-152]().
*   **Icon Registry:** A centralized registry in `icons.tsx` that unifies **Lucide** and **Phosphor** icons into a single `Icon` type [packages/ui/src/components/ui/icons.tsx:198-209]().
*   **Layout Primitives:** Standardized page structures using `PageScrollContainer`, `PageHeader`, and `PageContent` to handle scroll shadows, safe areas, and mobile navigation offsets [packages/ui/src/components/ui/page.tsx:19-53]().
*   **Financial Components:** High-level components for financial data entry and display, such as `CurrencyInput` [packages/ui/src/components/financial/currency-input.tsx:36](), `BudgetProgressRing` [packages/ui/src/components/ui/budget-gauge.tsx:25](), and `AmountDisplay`.

For details, see [Design System & Shared UI Package](#11.1).

## Component Architecture

Wealthfolio uses a hierarchical component structure to manage complexity:

| Layer | Responsibility | Examples |
| :--- | :--- | :--- |
| **Primitives** | Atomic UI elements | `Button`, `Input`, `Card`, `Icons` |
| **Financial** | Domain-specific inputs/displays | `CurrencyInput`, `PrivacyAmount`, `MoneyInput` |
| **Data Visualization** | Complex charts and grids | `HistoryChart`, `DataGrid`, `DonutChart` |
| **Orchestrators** | Page-level state and routing | `PortfolioPage`, `ActivityPage`, `AssetProfilePage` |

Sources: [packages/ui/src/index.ts:1-76](), [apps/frontend/src/pages/asset/asset-history-card.tsx:48-56]()

### UI System Data Flow
This diagram illustrates how data flows from the platform-agnostic UI package to specialized page components.

```mermaid
graph TD
    subgraph "Code Entity Space: @wealthfolio/ui"
        A["Icons Registry (icons.tsx)"] --> B["Base Primitives (button.tsx, card.tsx)"]
        B --> C["Financial Primitives (currency-input.tsx, budget-gauge.tsx)"]
    end

    subgraph "Code Entity Space: apps/frontend"
        C --> D["Visualization Components (history-chart-symbol.tsx)"]
        D --> E["Feature Cards (asset-history-card.tsx)"]
        E --> F["Page Orchestrators (PortfolioPage, AssetProfilePage)"]
    end

    subgraph "Natural Language Space"
        direction LR
        "Design Tokens" -.-> B
        "Market Data" -.-> D
        "User Actions" -.-> F
    end
```
Sources: [packages/ui/src/index.ts:1-76](), [apps/frontend/src/pages/asset/asset-history-card.tsx:1-56]()

## Key Frontend Patterns

### 1. Platform Parity & Responsive Strategy
The UI system uses a `useIsMobile` hook to toggle between desktop-optimized components (like Popovers) and mobile-optimized components (like Sheets/Drawers) [packages/ui/src/components/financial/currency-input.tsx:69-71]().

### 2. Financial Visualization
Charts are primarily built using **Recharts**, with custom markers for financial events. For example, `HistoryChart` supports `HistoryChartActivityMarker` to display Buy (B) and Sell (S) points directly on price curves [apps/frontend/src/components/history-chart-marker.tsx:31-73]().

### 3. Privacy & Obfuscation
The system includes a global "Balance Privacy" mode. Components like `AmountDisplay` and `PrivacyAmount` respect the `isBalanceHidden` state to mask sensitive financial figures [apps/frontend/src/pages/asset/asset-history-card.tsx:182-186]().

### 4. Layout Orchestration
Pages are composed using a "Scroll Container" pattern. The `PageHeader` is sticky and provides a `data-tauri-drag-region` to allow window dragging in desktop builds [packages/ui/src/components/ui/page.tsx:126-157]().

```mermaid
graph TD
    subgraph "Layout Hierarchy"
        PC["Page (page.tsx)"] --> PSC["PageScrollContainer"]
        PSC --> PH["PageHeader (Sticky)"]
        PSC --> PCON["PageContent"]
    end

    subgraph "Component Mapping"
        PH --> |"Provides"| DR["tauri-drag-region"]
        PCON --> |"Hosts"| GR["DataGrid / Charts"]
    end
```
Sources: [packages/ui/src/components/ui/page.tsx:19-208]()

## Feature Pages

The frontend is organized into several major functional areas, each covered in detail in child pages:

*   **Dashboard & Portfolios:** Aggregated views of net worth, performance, and asset profiles. For details, see [Dashboard, Portfolio & Asset Pages](#11.2).
*   **Activity & Transactions:** Management of financial activities through desktop forms and mobile step-based wizards. For details, see [Activity Forms & Transaction UI](#11.3).
*   **Holdings & Analytics:** Deep dives into asset composition, income history, and application settings. For details, see [Holdings, Income & Settings Pages](#11.4).

Sources: [apps/frontend/src/pages/activity/components/activity-date-list.tsx:53-127](), [apps/frontend/src/pages/asset/asset-history-card.tsx:48-56]()

---

