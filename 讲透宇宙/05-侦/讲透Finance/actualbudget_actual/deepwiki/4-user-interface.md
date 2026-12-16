<!-- source: DeepWiki mcp.deepwiki.com · repo actualbudget/actual · page 4 User Interface · fetched 2026-11-12 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/desktop-client/src/components/FinancesApp.tsx](packages/desktop-client/src/components/FinancesApp.tsx)
- [packages/desktop-client/src/components/LoggedInUser.tsx](packages/desktop-client/src/components/LoggedInUser.tsx)
- [packages/desktop-client/src/components/NotesButton.tsx](packages/desktop-client/src/components/NotesButton.tsx)
- [packages/desktop-client/src/components/SharedArrayBufferWarning.tsx](packages/desktop-client/src/components/SharedArrayBufferWarning.tsx)
- [packages/desktop-client/src/components/ThemeSelector.tsx](packages/desktop-client/src/components/ThemeSelector.tsx)
- [packages/desktop-client/src/components/Titlebar.tsx](packages/desktop-client/src/components/Titlebar.tsx)
- [packages/desktop-client/src/components/UpdateNotification.tsx](packages/desktop-client/src/components/UpdateNotification.tsx)
- [packages/desktop-client/src/components/budget/BudgetSummaries.tsx](packages/desktop-client/src/components/budget/BudgetSummaries.tsx)
- [packages/desktop-client/src/components/common/Link.tsx](packages/desktop-client/src/components/common/Link.tsx)
- [packages/desktop-client/src/components/mobile/ActionableGridListItem.tsx](packages/desktop-client/src/components/mobile/ActionableGridListItem.tsx)
- [packages/desktop-client/src/components/mobile/MobileNavTabs.tsx](packages/desktop-client/src/components/mobile/MobileNavTabs.tsx)
- [packages/desktop-client/src/components/mobile/payees/MobilePayeesPage.tsx](packages/desktop-client/src/components/mobile/payees/MobilePayeesPage.tsx)
- [packages/desktop-client/src/components/mobile/payees/PayeesList.tsx](packages/desktop-client/src/components/mobile/payees/PayeesList.tsx)
- [packages/desktop-client/src/components/mobile/payees/PayeesListItem.tsx](packages/desktop-client/src/components/mobile/payees/PayeesListItem.tsx)
- [packages/desktop-client/src/components/modals/EditRuleModal.tsx](packages/desktop-client/src/components/modals/EditRuleModal.tsx)
- [packages/desktop-client/src/components/payees/PayeeRuleCountLabel.tsx](packages/desktop-client/src/components/payees/PayeeRuleCountLabel.tsx)
- [packages/desktop-client/src/components/responsive/narrow.ts](packages/desktop-client/src/components/responsive/narrow.ts)
- [packages/desktop-client/src/components/responsive/wide.ts](packages/desktop-client/src/components/responsive/wide.ts)
- [packages/desktop-client/src/components/sidebar/BudgetName.tsx](packages/desktop-client/src/components/sidebar/BudgetName.tsx)
- [packages/desktop-client/src/components/sidebar/Sidebar.tsx](packages/desktop-client/src/components/sidebar/Sidebar.tsx)
- [packages/desktop-client/src/components/sidebar/index.tsx](packages/desktop-client/src/components/sidebar/index.tsx)
- [packages/desktop-client/src/hooks/usePayeeRuleCounts.ts](packages/desktop-client/src/hooks/usePayeeRuleCounts.ts)
- [packages/desktop-client/src/hooks/useResizeObserver.ts](packages/desktop-client/src/hooks/useResizeObserver.ts)
- [packages/desktop-client/src/hooks/useSyncServerStatus.ts](packages/desktop-client/src/hooks/useSyncServerStatus.ts)
- [packages/desktop-client/src/hooks/useUrlParam.ts](packages/desktop-client/src/hooks/useUrlParam.ts)
- [upcoming-release-notes/complete-mobile-error-boundaries.md](upcoming-release-notes/complete-mobile-error-boundaries.md)

</details>



The User Interface layer provides the visual presentation and interaction layer for Actual Budget's desktop and mobile clients. This document covers the theming system, modal management, table components, shared component library, and UI state management patterns. The UI is built with React and uses `emotion` for CSS-in-JS styling with comprehensive theme support.

For application initialization and routing structure, see [App Initialization & Routing](#3.1). For specific feature UIs like budgeting and transactions, see [Budgeting System](#5) and [Transaction Management](#6).

## UI Architecture Overview

The desktop client UI is structured around several key subsystems that work together to provide a consistent, themeable interface across different platforms (Electron, Web, Mobile).

Actual uses a responsive design approach where `FinancesApp` detects width via `useResponsive` [packages/desktop-client/src/components/FinancesApp.tsx:91]() to switch between desktop-specific components like `FloatableSidebar` [packages/desktop-client/src/components/FinancesApp.tsx:210]() and mobile-specific components like `MobileNavTabs` [packages/desktop-client/src/components/FinancesApp.tsx:33]().

### UI Component Relationships

```mermaid
graph TB
    subgraph "UI Foundation"
        Theme["Theme System<br/>@actual-app/components/theme<br/>CSS Custom Properties"]
        Styles["Style Definitions<br/>@actual-app/components/styles<br/>Common Patterns"]
    end
    
    subgraph "Component Layer"
        ComponentLib["Component Library<br/>@actual-app/components<br/>UI Primitives (View, Text, Button)"]
        Modals["Modal System<br/>modalsSlice.ts<br/>Stack-based Management"]
        Tables["Table System<br/>Virtualized Lists<br/>Keyboard Navigation"]
    end
    
    subgraph "Main Application Layout"
        FinancesApp["FinancesApp.tsx<br/>Main Layout Container"]
        Titlebar["Titlebar.tsx<br/>Global Actions & Sync Status"]
        Sidebar["Sidebar.tsx<br/>Desktop Navigation"]
        MobileNav["MobileNavTabs.tsx<br/>Mobile Swipe Navigation"]
    end
    
    Theme --> Styles
    Styles --> ComponentLib
    
    ComponentLib --> Modals
    ComponentLib --> Tables
    
    FinancesApp --> Titlebar
    FinancesApp --> Sidebar
    FinancesApp --> MobileNav
    
    Modals -.-> FinancesApp
```

**Sources:** [packages/desktop-client/src/components/FinancesApp.tsx:198-230](), [packages/desktop-client/src/components/sidebar/Sidebar.tsx:29-143](), [packages/desktop-client/src/components/mobile/MobileNavTabs.tsx:38-258]()

## Theming System

Actual Budget supports multiple themes (Light, Dark, Midnight, Auto) implemented through CSS custom properties. The `ThemeSelector` component allows users to switch themes at runtime [packages/desktop-client/src/components/ThemeSelector.tsx:23-82](). Themes affect not just colors but also system-level attributes like the `meta-theme-color` for mobile browser chrome [packages/desktop-client/src/components/FinancesApp.tsx:92]().

For details, see [Theming System](#4.1).

**Sources:** [packages/desktop-client/src/components/ThemeSelector.tsx:31-36](), [packages/desktop-client/src/components/FinancesApp.tsx:92]()

## Modal System

The modal system manages a stack-based architecture. Modals are triggered by dispatching actions like `pushModal` or `replaceModal` to the Redux store [packages/desktop-client/src/components/sidebar/Sidebar.tsx:64]().

For details, see [Modal System](#4.2).

### Common Modal Interactions
| Trigger Source | Modal Name | File Reference |
|----------------|------------|----------------|
| Sidebar "Add Account" | `add-account` | [packages/desktop-client/src/components/sidebar/Sidebar.tsx:64]() |
| Budget Name Context Menu | `load-backup` | [packages/desktop-client/src/components/sidebar/BudgetName.tsx:80]() |
| Payee List Item | `edit-rule` | [packages/desktop-client/src/components/mobile/payees/PayeesListItem.tsx]() |

**Sources:** [packages/desktop-client/src/components/sidebar/Sidebar.tsx:63-65](), [packages/desktop-client/src/components/sidebar/BudgetName.tsx:76-81]()

## Table Components

The system utilizes specialized table implementations for desktop and mobile. While desktop uses virtualized grids, mobile often uses `react-aria-components` for accessible, touch-friendly lists.

For details, see [Table Components](#4.3).

### Specialized Mobile List Pattern
Mobile lists often implement swipe-to-action behaviors using `react-spring` and `@use-gesture/react`. The `ActionableGridListItem` provides a reusable wrapper for these swipeable interactions [packages/desktop-client/src/components/mobile/ActionableGridListItem.tsx:20-29]().

```mermaid
classDiagram
    class ActionableGridListItem {
        +actions: ReactNode
        +actionsWidth: number
        +onAction()
        +bind() useDrag
    }
    class PayeesList {
        +payees: PayeeEntity[]
        +onPayeeDelete()
    }
    PayeesList --> ActionableGridListItem : uses
```

**Sources:** [packages/desktop-client/src/components/mobile/ActionableGridListItem.tsx:45-79](), [packages/desktop-client/src/components/mobile/payees/PayeesList.tsx:75-98]()

## Component Library & Storybook

The shared library `@actual-app/components` contains UI primitives. These are designed to be composable and platform-agnostic where possible.

For details, see [Component Library & Storybook](#4.4).

### Key Reusable Components
- **View / Text / Button**: The atomic building blocks of the UI [packages/desktop-client/src/components/common/Link.tsx:5-9]().
- **Link**: A polymorphic component supporting `internal` (React Router), `external`, `button`, and `text` variants [packages/desktop-client/src/components/common/Link.tsx:154-179]().
- **NotesButton**: A standardized trigger for viewing and editing notes attached to various entities (transactions, categories, etc.) [packages/desktop-client/src/components/NotesButton.tsx:28-106]().

**Sources:** [packages/desktop-client/src/components/common/Link.tsx:154-179](), [packages/desktop-client/src/components/NotesButton.tsx:28-36]()

## State Management (Redux & React Query)

Actual uses Redux for global UI state and React Query for data fetching and caching.

For details, see [State Management (Redux & React Query)](#4.5).

### Hybrid State Usage
- **Redux**: Manages `modalStack`, `notifications`, and global preferences like `floatingSidebar` [packages/desktop-client/src/components/sidebar/Sidebar.tsx:37]().
- **React Query**: Manages entity data like `accounts` [packages/desktop-client/src/components/FinancesApp.tsx:98]().
- **Spreadsheet bindings**: Components like `UncategorizedButton` reactively update based on spreadsheet cell values via `useSheetValue` [packages/desktop-client/src/components/Titlebar.tsx:49]().

**Sources:** [packages/desktop-client/src/components/FinancesApp.tsx:98](), [packages/desktop-client/src/components/Titlebar.tsx:49](), [packages/desktop-client/src/components/sidebar/Sidebar.tsx:36-37]()

## Command Bar & Navigation

Navigation is split between the `Sidebar` (desktop) and `MobileNavTabs` (mobile). The `Command Bar` provides a global "Spotlight-style" search for navigation and actions.

For details, see [Command Bar & Navigation](#4.6).

### Navigation Components
- **Titlebar**: Contains sync status (`ServerSyncButton`), privacy toggle (`PrivacyButton`), and theme switching [packages/desktop-client/src/components/Titlebar.tsx:127-134]().
- **MobileNavTabs**: A bottom navigation bar that can be hidden/shown based on scroll direction [packages/desktop-client/src/components/mobile/MobileNavTabs.tsx:163-174]().
- **Sidebar**: A resizable, floatable navigation container for desktop [packages/desktop-client/src/components/sidebar/Sidebar.tsx:73-91]().

**Sources:** [packages/desktop-client/src/components/Titlebar.tsx:72-121](), [packages/desktop-client/src/components/mobile/MobileNavTabs.tsx:95-156](), [packages/desktop-client/src/components/sidebar/Sidebar.tsx:73-91]()

---

