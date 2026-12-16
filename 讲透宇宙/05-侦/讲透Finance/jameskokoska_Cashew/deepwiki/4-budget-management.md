<!-- source: DeepWiki mcp.deepwiki.com · repo jameskokoska/Cashew · page 4 Budget Management · fetched 2026-11-12 -->

# Budget Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [budget/lib/pages/budgetPage.dart](budget/lib/pages/budgetPage.dart)
- [budget/lib/pages/budgetsListPage.dart](budget/lib/pages/budgetsListPage.dart)
- [budget/lib/pages/pastBudgetsPage.dart](budget/lib/pages/pastBudgetsPage.dart)
- [budget/lib/pages/walletDetailsPage.dart](budget/lib/pages/walletDetailsPage.dart)
- [budget/lib/widgets/budgetContainer.dart](budget/lib/widgets/budgetContainer.dart)

</details>



The Budget Management system in Cashew enables users to establish financial targets, monitor spending against custom timelines and categories, analyze historical performance, and collaborate through shared budgets. This parent page provides a high-level overview of how budgets are structured, created, visualized, and shared across the application.

For detailed information, refer to the child pages:
- [Budget Creation & Editing](#4.1) — Detail the budget creation/modification process, recurrence options, filters, and category spending limits
- [Budget Visualization](#4.2) — Explain budget containers, timelines, progress bars, line graphs, and the past budgets history view
- [Shared Budgets](#4.3) — Explain multi-user shared budgets, Firebase-backed sharing, member spending breakdowns, and shared budget settings

---

## 4.1 Budget Creation & Editing

Budgets are modeled via the `Budget` database entity and managed primarily through `AddBudgetPage` and `EditBudgetPage`. Users can configure parameters such as target amounts, income versus expense polarities, recurrence rules (daily, weekly, monthly, yearly, custom), selected categories or exclusions, and specific wallet associations. 

For finer-grained limits, category-specific caps can be enforced via `EditBudgetLimitsPage`. 

```mermaid
classDiagram
    class Budget {
        String budgetPk
        String name
        double amount
        String colour
        DateTime startDate
        DateTime endDate
        List<String> categoryFks
        List<String> categoryFksExclude
        bool addedTransactionsOnly
        int periodLength
        BudgetReoccurence reoccurrence
        String walletFk
    }
    class AddBudgetPage {
        +build()
    }
    class EditBudgetPage {
        +build()
    }
    AddBudgetPage --> Budget : "creates/modifies"
    EditBudgetPage --> Budget : "manages/sorts"
```

For complete details on configuring recurrence rules, transaction filters, and category spending limits, see [Budget Creation & Editing](#4.1).

Sources:
- [budget/lib/pages/addBudgetPage.dart:107-339]()
- [budget/lib/pages/editBudgetPage.dart:64-279]()

---

## 4.2 Budget Visualization

Once created, budgets are rendered across the application using components like `BudgetContainer` on dashboard lists and the comprehensive `BudgetPage` view. These views compute time progress, daily spending rates, and category breakdowns. Historical performance across prior periods is accessible through `PastBudgetsPage` and interactive line graphs.

```mermaid
flowchart TD
    BudgetsListPage["BudgetsListPage"] --> |"Renders"| BudgetContainer["BudgetContainer"]
    BudgetContainer --> |"Tap"| BudgetPage["BudgetPage"]
    BudgetPage --> |"History View"| PastBudgetsPage["PastBudgetsPage"]
```

For detailed explanations of budget containers, progress timelines, percentage calculations, and past budget history views, see [Budget Visualization](#4.2).

Sources:
- [budget/lib/pages/budgetPage.dart:46-78]()
- [budget/lib/widgets/budgetContainer.dart:30-71]()
- [budget/lib/pages/pastBudgetsPage.dart:39-60]()

---

## 4.3 Shared Budgets

Cashew supports collaborative financial tracking via shared budgets. Budgets can be synchronized using Firebase backends, allowing multiple members to contribute transactions and view participant spending breakdowns and specific shared budget settings.

```mermaid
flowchart TD
    Budget["Budget Entity"] --> |"sharedKey != null"| SharedBudget["SharedBudgetService"]
    SharedBudget --> Firebase["Firebase Backend Sync"]
    Firebase --> MemberBreakdown["Member Spending Breakdown"]
```

For details on multi-user synchronization, member filtering, and permission management, see [Shared Budgets](#4.3).

Sources:
- [budget/lib/widgets/budgetContainer.dart:67-70]()
- [budget/lib/pages/budgetPage.dart:100]()

---

