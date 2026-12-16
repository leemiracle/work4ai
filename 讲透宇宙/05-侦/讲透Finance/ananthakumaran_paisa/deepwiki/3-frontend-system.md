<!-- source: DeepWiki mcp.deepwiki.com · repo ananthakumaran/paisa · page 3 Frontend System · fetched 2026-11-12 -->

# Frontend System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/server/cash_flow.go](internal/server/cash_flow.go)
- [internal/server/expense.go](internal/server/expense.go)
- [internal/server/server.go](internal/server/server.go)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/app.d.ts](src/app.d.ts)
- [src/app.scss](src/app.scss)
- [src/lib/allocation.ts](src/lib/allocation.ts)
- [src/lib/cash_flow.ts](src/lib/cash_flow.ts)
- [src/lib/colors.ts](src/lib/colors.ts)
- [src/lib/components/Navbar.svelte](src/lib/components/Navbar.svelte)
- [src/lib/components/PostingCard.svelte](src/lib/components/PostingCard.svelte)
- [src/lib/components/PostingNote.svelte](src/lib/components/PostingNote.svelte)
- [src/lib/components/Postings.svelte](src/lib/components/Postings.svelte)
- [src/lib/components/Transaction.svelte](src/lib/components/Transaction.svelte)
- [src/lib/components/TransactionCard.svelte](src/lib/components/TransactionCard.svelte)
- [src/lib/components/TransactionNote.svelte](src/lib/components/TransactionNote.svelte)
- [src/lib/expense.ts](src/lib/expense.ts)
- [src/lib/expense/monthly.ts](src/lib/expense/monthly.ts)
- [src/lib/expense/yearly.ts](src/lib/expense/yearly.ts)
- [src/lib/income.ts](src/lib/income.ts)
- [src/lib/investment.ts](src/lib/investment.ts)
- [src/lib/posting.ts](src/lib/posting.ts)
- [src/lib/repayment.ts](src/lib/repayment.ts)
- [src/lib/utils.ts](src/lib/utils.ts)
- [src/routes/+layout.svelte](src/routes/+layout.svelte)
- [src/routes/+layout.ts](src/routes/+layout.ts)
- [src/store.ts](src/store.ts)
- [svelte.config.js](svelte.config.js)

</details>



The Paisa frontend system is a modern web application built with Svelte and TypeScript that provides an intuitive interface for personal finance management. It communicates with the Go backend (see [Backend System](#2)) through a RESTful API to fetch, display, and manipulate ledger data, while offering rich visualizations, interactive components, and responsive design.

## Architecture Overview

The frontend uses a component-based architecture with reactive state management and SvelteKit for routing.

### High-Level Architecture

```mermaid
graph TD
    User["User"] -->|"interacts with"| UI["UI Components"]
    UI -->|"composed in"| Routes["Routes (SvelteKit)"]
    UI -->|"use"| Stores["Svelte Stores (src/store.ts)"]
    UI -->|"request data via"| Ajax["ajax() (src/lib/utils.ts)"]
    Ajax -->|"communicates with"| Backend["Backend API (internal/server/server.go)"]
    UI -->|"use"| D3["D3.js Visualizations"]
    UI -->|"styled with"| Bulma["Bulma CSS (src/app.scss)"]
    Stores -->|"persisted via"| LocalStorage["Local Storage (persisted_store.ts)"]
```

The frontend codebase follows a clear structure:
- `/src/routes/*` - SvelteKit routes defining application pages [src/routes/+layout.ts:1-8]()
- `/src/lib/components/*` - Reusable UI components [src/lib/components/Navbar.svelte:1-187]()
- `/src/lib/utils.ts` - Type definitions and core utility functions [src/lib/utils.ts:14-320]()
- `/src/store.ts` - Global state management using Svelte stores [src/store.ts:1-147]()
- `/src/app.scss` - Global styling based on Bulma CSS framework [src/app.scss:1-60]()

Sources: [src/lib/utils.ts:1-320](), [src/app.scss:1-60](), [package.json:1-115](), [src/store.ts:1-147](), [src/routes/+layout.ts:1-8]()

## Core Technologies

The frontend leverages several key technologies:

| Technology | Purpose | Source |
|------------|---------|--------|
| Svelte 4.x | Component framework | [package.json:102]() |
| SvelteKit 2.x | Routing and SSR | [package.json:73]() |
| TypeScript | Type safety | [package.json:108]() |
| D3.js | Data visualization | [package.json:41]() |
| Bulma CSS | UI styling framework | [package.json:32]() |
| Tabulator | Interactive data tables | [package.json:59]() |
| CodeMirror 6 | Code editing | [package.json:38]() |

Sources: [package.json:17-112]()

## Component System

The frontend is built from composable Svelte components that encapsulate specific functionality.

### Component Hierarchy

```mermaid
graph TD
    App["App Root (+layout.svelte)"] --> Navbar["Navbar.svelte"]
    App --> PageContent["Page Content (+page.svelte)"]
    
    Navbar --> Actions["Actions.svelte"]
    Navbar --> DateRange["DateRange.svelte"]
    Navbar --> ThemeSwitcher["ThemeSwitcher.svelte"]
    Navbar --> MonthPicker["MonthPicker.svelte"]
    
    subgraph "Financial Components"
        Transaction["Transaction.svelte"]
        Postings["Postings.svelte"]
        TransactionCard["TransactionCard.svelte"]
        PostingCard["PostingCard.svelte"]
    end
```

Key components include:
- **Navbar**: Main navigation system with hierarchical menu structure for Assets, Liabilities, and Ledger [src/lib/components/Navbar.svelte:51-128]().
- **Actions**: Dropdown menu for global actions like syncing and obscuring numbers [src/lib/components/Navbar.svelte:3]().
- **Transaction & Postings**: Specialized components for displaying ledger entries [src/lib/components/Transaction.svelte:1-5](), [src/lib/components/Postings.svelte:1-5]().

For details, see [Core Components](#3.1).

Sources: [src/lib/components/Navbar.svelte:1-187](), [src/lib/utils.ts:33-107]()

## State Management

Paisa uses Svelte's built-in store mechanism for reactive state management, allowing components to stay in sync with financial data and user preferences.

### Store Types

```mermaid
graph TD
    Stores["State Management (src/store.ts)"] --> SessionStores["Session Stores"]
    Stores --> PersistedStores["Persisted Stores (src/persisted_store.ts)"]
    
    SessionStores --> Month["month (YYYY-MM)"]
    SessionStores --> Year["year (Financial Year)"]
    SessionStores --> Loading["loading (Boolean)"]
    SessionStores --> EditorState["editorState (Object)"]
    
    PersistedStores --> Obscure["obscure (Privacy mode)"]
    PersistedStores --> Depth["cashflowExpenseDepth"]
```

Key stores include:
- `month`: Current month selection (YYYY-MM format) [src/store.ts:58]().
- `year`: Current financial year selection [src/store.ts:59]().
- `loading`: Tracks active API requests to show progress indicators [src/store.ts:81]().
- `obscure`: A privacy toggle that hides sensitive financial numbers across the UI [src/lib/components/Navbar.svelte:10]().

Sources: [src/store.ts:54-147](), [src/lib/components/Navbar.svelte:4-15]()

## Navigation System

The navigation system is defined as a hierarchical structure of links, often requiring specific context like a `monthPicker` or `financialYearPicker` [src/lib/components/Navbar.svelte:51-144]().

- **Cash Flow**: Includes Income Statement and Monthly/Yearly views [src/lib/components/Navbar.svelte:56-72]().
- **Assets**: Covers Balance, Networth, Investment, and Gain analysis [src/lib/components/Navbar.svelte:84-93]().
- **Liabilities**: Tracks Credit Cards, Repayment, and Interest [src/lib/components/Navbar.svelte:96-103]().
- **Ledger**: Tools for Import, Editor, and Transaction management [src/lib/components/Navbar.svelte:107-115]().

Sources: [src/lib/components/Navbar.svelte:51-152]()

## Data Visualization

Paisa extensively uses D3.js for rich data visualizations. The system includes logic for rendering complex financial charts:
- **Allocation Targets**: Treemaps and bar charts for portfolio balancing [src/lib/allocation.ts:22-224]().
- **Investment Timelines**: Monthly and yearly stacked bar charts showing credit/debit flows [src/lib/investment.ts:24-196]().
- **Networth Tracking**: Historical balance and gain visualizations [src/lib/utils.ts:123-131]().

For details, see [Data Visualization](#3.2).

Sources: [src/lib/allocation.ts:1-237](), [src/lib/investment.ts:1-260]()

## Specialized Systems

The frontend includes several specialized modules for advanced financial management:

- **Editor System**: A CodeMirror-based ledger editor with real-time error tracking and autocomplete [src/store.ts:15-29](). For details, see [Editor System](#3.3).
- **Data Import**: Mechanisms for processing external financial data into ledger format. For details, see [Data Import](#3.4).
- **Goals and Planning**: Features for retirement and savings goal tracking [src/app.d.ts:17-26](). For details, see [Goals and Planning](#3.5).

Sources: [src/store.ts:15-56](), [src/app.d.ts:17-43]()

---

