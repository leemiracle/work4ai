<!-- source: DeepWiki mcp.deepwiki.com · repo actualbudget/actual · page 5 Budgeting System · fetched 2026-11-12 -->

# Budgeting System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/desktop-client/src/components/budget/BudgetCategories.tsx](packages/desktop-client/src/components/budget/BudgetCategories.tsx)
- [packages/desktop-client/src/components/budget/BudgetPageHeader.tsx](packages/desktop-client/src/components/budget/BudgetPageHeader.tsx)
- [packages/desktop-client/src/components/budget/BudgetTable.tsx](packages/desktop-client/src/components/budget/BudgetTable.tsx)
- [packages/desktop-client/src/components/budget/BudgetTotals.tsx](packages/desktop-client/src/components/budget/BudgetTotals.tsx)
- [packages/desktop-client/src/components/budget/DynamicBudgetTable.tsx](packages/desktop-client/src/components/budget/DynamicBudgetTable.tsx)
- [packages/desktop-client/src/components/budget/ExpenseCategory.tsx](packages/desktop-client/src/components/budget/ExpenseCategory.tsx)
- [packages/desktop-client/src/components/budget/ExpenseGroup.tsx](packages/desktop-client/src/components/budget/ExpenseGroup.tsx)
- [packages/desktop-client/src/components/budget/IncomeCategory.tsx](packages/desktop-client/src/components/budget/IncomeCategory.tsx)
- [packages/desktop-client/src/components/budget/IncomeGroup.tsx](packages/desktop-client/src/components/budget/IncomeGroup.tsx)
- [packages/desktop-client/src/components/budget/IncomeHeader.tsx](packages/desktop-client/src/components/budget/IncomeHeader.tsx)
- [packages/desktop-client/src/components/budget/RenderMonths.tsx](packages/desktop-client/src/components/budget/RenderMonths.tsx)
- [packages/desktop-client/src/components/budget/SidebarCategory.tsx](packages/desktop-client/src/components/budget/SidebarCategory.tsx)
- [packages/desktop-client/src/components/budget/SidebarGroup.tsx](packages/desktop-client/src/components/budget/SidebarGroup.tsx)
- [packages/desktop-client/src/components/budget/index.tsx](packages/desktop-client/src/components/budget/index.tsx)
- [packages/desktop-client/src/components/budget/util.ts](packages/desktop-client/src/components/budget/util.ts)
- [packages/desktop-client/src/components/settings/BudgetTypeSettings.tsx](packages/desktop-client/src/components/settings/BudgetTypeSettings.tsx)
- [packages/loot-core/migrations/1723665565000_prefs.js](packages/loot-core/migrations/1723665565000_prefs.js)
- [packages/loot-core/src/server/budget/actions.test.ts](packages/loot-core/src/server/budget/actions.test.ts)
- [packages/loot-core/src/server/budget/actions.ts](packages/loot-core/src/server/budget/actions.ts)
- [packages/loot-core/src/server/budget/app.ts](packages/loot-core/src/server/budget/app.ts)
- [packages/loot-core/src/server/budget/base.test.ts](packages/loot-core/src/server/budget/base.test.ts)
- [packages/loot-core/src/server/budget/base.ts](packages/loot-core/src/server/budget/base.ts)
- [packages/loot-core/src/server/prefs.ts](packages/loot-core/src/server/prefs.ts)
- [packages/loot-core/src/server/sheet.ts](packages/loot-core/src/server/sheet.ts)
- [packages/loot-core/src/server/spreadsheet/spreadsheet.ts](packages/loot-core/src/server/spreadsheet/spreadsheet.ts)

</details>



**Purpose**: This document covers Actual Budget's budgeting system, including the two budget methodologies (envelope and tracking), the template-based budget automation system, and the UI layer for budget management. For information about transaction management and rules, see [Transaction Management](#6). For details on categories and category groups, see [Categories & Category Groups](#5.4).

## Overview

The budgeting system allows users to allocate funds to categories either manually or through automated templates. It supports two distinct methodologies: **envelope budgeting** (allocating available funds) and **tracking budgeting** (forecasting future spending). The system relies on a hybrid architecture where persistent data is stored in SQLite, while reactive calculations are handled by a custom spreadsheet engine.

**Sources**: [packages/desktop-client/src/components/budget/index.tsx:39-257](), [packages/loot-core/src/server/budget/actions.ts:45-56](), [packages/desktop-client/src/components/settings/BudgetTypeSettings.tsx:13-74]()

## Budget Types

Actual Budget supports two distinct budgeting methodologies, controlled by the `budgetType` preference stored in the database.

| Budget Type | Description | Balance Behavior | Persistence Table |
|------------|-------------|------------------|-----------------|
| `envelope` | Default methodology. Allocates available funds to categories like physical envelopes. | Balances carry over month-to-month | `zero_budgets` |
| `tracking` | Alternative methodology. Forecasts spending without envelope constraints. | Balances reset each month | `reflect_budgets` |

Users can switch between types via Settings → Budget Type. Switching triggers a `reset-budget-cache` command to ensure the server-side budget system is recalculated. For implementation details, see [Budget Types & Settings](#5.1).

**Sources**: [packages/loot-core/src/server/budget/actions.ts:45-56](), [packages/desktop-client/src/components/settings/BudgetTypeSettings.tsx:14-30](), [packages/loot-core/src/server/budget/actions.ts:43-47]()

## Architecture Overview

The budgeting system bridges the UI (React), the logic engine (Budget Actions), and the persistent data layer (SQLite and Spreadsheet).

### Code Entity Relationship

```mermaid
graph TB
    subgraph "UI Layer (React)"
        Budget["Budget Component<br/>index.tsx"]
        DynamicTable["AutoSizingBudgetTable<br/>DynamicBudgetTable.tsx"]
        EnvelopeUI["EnvelopeBudgetProvider<br/>EnvelopeBudgetContext.tsx"]
        TrackingUI["TrackingBudgetProvider<br/>TrackingBudgetContext.tsx"]
    end
    
    subgraph "Server Logic (loot-core)"
        Handlers["BudgetHandlers<br/>app.ts"]
        Actions["Budget Actions<br/>actions.ts"]
        GoalTemplates["Goal Automation<br/>goal-template.ts"]
    end
    
    subgraph "Data Layer"
        Sheet["Spreadsheet Engine<br/>sheet.ts"]
        DB["SQLite Database<br/>db.ts"]
    end
    
    Budget --> Handlers
    Handlers --> Actions
    Handlers --> GoalTemplates
    Actions --> Sheet
    Actions --> DB
    GoalTemplates --> Actions
```

**Sources**: [packages/loot-core/src/server/budget/app.ts:24-70](), [packages/loot-core/src/server/budget/actions.ts:111-177](), [packages/desktop-client/src/components/budget/index.tsx:39-256]()

### Data Flow: Setting a Budget Amount

When a user modifies a budget cell, the mutation flows through the following path:

```mermaid
graph LR
    UI["User enters amount"] --> Mut["useBudgetActions()"]
    Mut --> Send["send('budget/budget-amount')"]
    Send --> App["app.method('budget/budget-amount')"]
    App --> Action["actions.setBudget()"]
    Action --> SQLite["db.update('zero_budgets' OR 'reflect_budgets')"]
    Action --> Spreadsheet["sheet.set()"]
```

**Sources**: [packages/loot-core/src/server/budget/app.ts:74-74](), [packages/loot-core/src/server/budget/actions.ts:126-153](), [packages/desktop-client/src/components/budget/index.tsx:174-176](), [packages/loot-core/src/server/budget/base.ts:161-178]()

## Budget Templates & Goal Automation

Actual Budget includes a powerful template system that allows for automated budgeting based on goals, averages, or schedules. 

- **Parsing**: Templates are traditionally defined in category notes using a specific `#template` syntax.
- **Automation Actions**: The system supports multiple batch operations such as `apply-multiple-templates`, `copy-previous-month`, and `set-n-month-avg`.
- **Note-based Templates**: The `goalNoteActions` and `storeNoteCleanups` functions manage the persistence of these templates within category notes.

For a full list of template types and technical implementation, see [Budget Templates & Goal Automation](#5.2).

**Sources**: [packages/loot-core/src/server/budget/app.ts:24-47](), [packages/loot-core/src/server/budget/app.ts:161-173](), [packages/loot-core/src/server/budget/actions.ts:218-242]()

## Budget UI & Dynamic Table

The Budget UI is a responsive table that adjusts the number of displayed months based on available screen width.

- **Responsive Logic**: `getNumPossibleMonths` calculates the display capacity based on window width and the `categoryExpandedState` preference.
- **Prewarming**: To ensure a zero-latency UI, the client "prewarms" the spreadsheet cache for visible and adjacent months using `prewarmMonth` and `prewarmAllMonths`.
- **Month Navigation**: Hotkeys (Left/Right arrows) and UI controls trigger `onMonthSelect`, which manages the sliding window of visible budget data.

For details on UI components and responsive logic, see [Budget UI & Dynamic Table](#5.3).

**Sources**: [packages/desktop-client/src/components/budget/DynamicBudgetTable.tsx:19-35](), [packages/desktop-client/src/components/budget/util.ts:181-216](), [packages/desktop-client/src/components/budget/index.tsx:87-117]()

## Categories & Category Groups

Categories are the primary organizational unit of the budget, managed via the `SidebarGroup` and `SidebarCategory` components.

- **Visibility**: Categories and groups can be hidden. The `hidden` status is reflected in the UI with reduced opacity and can be toggled via the `budget.showHiddenCategories` preference.
- **Income Groups**: Designated via `is_income`. Income categories are handled differently in budget calculations and are often excluded from standard expense copy-over actions.
- **Reordering**: Drag-and-drop reordering is implemented via `onReorderCategory` and `onReorderGroup`, which update the underlying sort order in the database.

For details on category management, see [Categories & Category Groups](#5.4).

**Sources**: [packages/desktop-client/src/components/budget/SidebarGroup.tsx:73-113](), [packages/desktop-client/src/components/budget/SidebarCategory.tsx:67-86](), [packages/desktop-client/src/components/budget/BudgetTable.tsx:113-164]()

## Schedules & Recurring Transactions

The budgeting system integrates with the scheduling engine to help users plan for recurring expenses.

- **Integration**: Budget templates can link to specific schedules (e.g., `#template schedule "Rent"`).
- **Spreadsheet Sync**: Changes to transactions or account types trigger spreadsheet recomputations via `handleTransactionChange` and `handleAccountChange` to update category `sum-amount` cells.

For details on how schedules drive budget requirements, see [Schedules & Recurring Transactions](#5.5).

**Sources**: [packages/loot-core/src/server/budget/base.ts:99-140](), [packages/desktop-client/src/components/budget/BudgetTable.tsx:14-14]()

---

