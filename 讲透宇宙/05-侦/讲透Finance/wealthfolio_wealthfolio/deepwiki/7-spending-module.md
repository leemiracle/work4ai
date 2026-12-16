<!-- source: DeepWiki mcp.deepwiki.com · repo wealthfolio/wealthfolio · page 7 Spending Module · fetched 2026-11-12 -->

# Spending Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/frontend/src/features/spending/components/budget-editor.tsx](apps/frontend/src/features/spending/components/budget-editor.tsx)
- [apps/frontend/src/features/spending/components/budget-line-chart-card.tsx](apps/frontend/src/features/spending/components/budget-line-chart-card.tsx)
- [apps/frontend/src/features/spending/components/event-form-dialog.tsx](apps/frontend/src/features/spending/components/event-form-dialog.tsx)
- [apps/frontend/src/features/spending/components/events-card.tsx](apps/frontend/src/features/spending/components/events-card.tsx)
- [apps/frontend/src/features/spending/components/reports/category-hierarchy-table.tsx](apps/frontend/src/features/spending/components/reports/category-hierarchy-table.tsx)
- [apps/frontend/src/features/spending/components/reports/category-transactions-sheet.tsx](apps/frontend/src/features/spending/components/reports/category-transactions-sheet.tsx)
- [apps/frontend/src/features/spending/components/reports/heatmap-cell-sheet.tsx](apps/frontend/src/features/spending/components/reports/heatmap-cell-sheet.tsx)
- [apps/frontend/src/features/spending/components/reports/insights/what-changed-stage.tsx](apps/frontend/src/features/spending/components/reports/insights/what-changed-stage.tsx)
- [apps/frontend/src/features/spending/components/reports/insights/when-where-stage.tsx](apps/frontend/src/features/spending/components/reports/insights/when-where-stage.tsx)
- [apps/frontend/src/features/spending/components/reports/insights/when-you-spend-card.tsx](apps/frontend/src/features/spending/components/reports/insights/when-you-spend-card.tsx)
- [apps/frontend/src/features/spending/components/reports/insights/where-i-am-stage.tsx](apps/frontend/src/features/spending/components/reports/insights/where-i-am-stage.tsx)
- [apps/frontend/src/features/spending/components/spending-period-toggle.tsx](apps/frontend/src/features/spending/components/spending-period-toggle.tsx)
- [apps/frontend/src/features/spending/components/spending-tab-content.tsx](apps/frontend/src/features/spending/components/spending-tab-content.tsx)
- [apps/frontend/src/features/spending/pages/spending-insights-page.tsx](apps/frontend/src/features/spending/pages/spending-insights-page.tsx)
- [apps/frontend/src/pages/allocation-targets/hooks/use-allocation-targets.test.tsx](apps/frontend/src/pages/allocation-targets/hooks/use-allocation-targets.test.tsx)
- [crates/ai/src/tools/propose_categories.rs](crates/ai/src/tools/propose_categories.rs)
- [crates/spending/src/activity_classification.rs](crates/spending/src/activity_classification.rs)
- [crates/spending/src/analytics/mod.rs](crates/spending/src/analytics/mod.rs)
- [crates/spending/src/analytics/model.rs](crates/spending/src/analytics/model.rs)
- [crates/spending/src/analytics/service.rs](crates/spending/src/analytics/service.rs)
- [crates/spending/src/budget/service.rs](crates/spending/src/budget/service.rs)
- [crates/spending/src/cash_activities/model.rs](crates/spending/src/cash_activities/model.rs)
- [crates/spending/src/cash_activities/service.rs](crates/spending/src/cash_activities/service.rs)
- [crates/spending/src/events/service.rs](crates/spending/src/events/service.rs)
- [crates/spending/src/insight/model.rs](crates/spending/src/insight/model.rs)
- [crates/spending/src/insight/service.rs](crates/spending/src/insight/service.rs)
- [crates/storage-sqlite/migrations/2026-05-25-000001_spending_module/down.sql](crates/storage-sqlite/migrations/2026-05-25-000001_spending_module/down.sql)
- [crates/storage-sqlite/migrations/2026-05-25-000001_spending_module/up.sql](crates/storage-sqlite/migrations/2026-05-25-000001_spending_module/up.sql)
- [crates/storage-sqlite/src/taxonomies/sync.rs](crates/storage-sqlite/src/taxonomies/sync.rs)

</details>



The **Spending Module** provides a comprehensive personal finance tracking suite within Wealthfolio. It extends the core portfolio engine by focusing on cash-flow management, budgeting, and behavioral spending analysis. The module is designed to help users understand not just what they own, but how they spend across their various accounts.

### System Overview

The module operates as a layer on top of `wealthfolio-core`, specifically utilizing the `ActivityService` and `TaxonomyService` to classify cash movements. It introduces a specialized classification engine that distinguishes between consumption (spending), income, savings, and neutral transfers.

```mermaid
graph TD
    subgraph "Backend (Rust)"
        CA["CashActivity / Activity"]
        CRS["CategorizationRulesService"]
        BS["BudgetService"]
        AS["AnalyticsService"]
        IS["InsightService"]
    end

    subgraph "Frontend (React)"
        STC["SpendingTabContent"]
        IP["SpendingInsightsPage"]
        BC["BudgetLineChartCard"]
    end

    CA --> CRS
    CRS --> AS
    AS --> IS
    IS --> STC
    BS --> BC
    BC --> IP
```
**Sources:** [crates/spending/src/insight/service.rs:47-76](), [apps/frontend/src/features/spending/pages/spending-insights-page.tsx:108-117]()

---

### Cash Activities & Categorization

At the foundation of the module is the **Cash Activity** pipeline. Unlike investment activities (Buy/Sell), cash activities focus on the flow of money into and out of the "Spending" ecosystem. 

*   **Bucketing:** Activities are classified into `Spending`, `Income`, `Saving`, or `Neutral` buckets based on the account type and transaction nature [crates/spending/src/analytics/service.rs:19-24]().
*   **Categorization Rules:** The `CategorizationRulesService` manages a user-defined rule engine that automatically assigns categories to transactions based on merchant names or descriptions.
*   **Taxonomy Integration:** The module uses dedicated taxonomies: `spending_categories`, `income_sources`, and `savings_categories` [crates/spending/src/budget/service.rs:27-29]().

For details, see **[Cash Activities & Categorization](#7.1)**.

**Sources:** [crates/spending/src/analytics/service.rs:26-33](), [crates/spending/src/insight/service.rs:33-35]()

---

### Budgets & Spending Insights

The module provides high-level analytical tools to track financial health and progress against goals.

*   **Budgeting:** The `BudgetService` allows users to set targets at the category or group level (e.g., "Needs", "Wants"). It supports rollovers and group-level buffers [crates/spending/src/budget/service.rs:187-216]().
*   **Insight Stages:** The frontend organizes analysis into a three-stage narrative [apps/frontend/src/features/spending/pages/spending-insights-page.tsx:110-114]():
    1.  **Where I Am:** Real-time pacing against budget and current cash flow [apps/frontend/src/features/spending/components/reports/insights/where-i-am-stage.tsx:62-75]().
    2.  **What Changed:** Period-over-period comparisons and "movers" analysis [apps/frontend/src/features/spending/components/reports/insights/what-changed-stage.tsx:55-66]().
    3.  **When & Where:** Behavioral patterns using heatmaps and specific "Spending Events" (like trips or holidays) [apps/frontend/src/features/spending/components/reports/insights/when-where-stage.tsx:22-44]().

For details, see **[Budgets & Spending Insights](#7.2)**.

**Sources:** [apps/frontend/src/features/spending/components/budget-line-chart-card.tsx:58-92](), [crates/spending/src/insight/service.rs:78-83]()

---

### Data Flow: Activity to Insight

This diagram illustrates how raw activity data is transformed into the visual insights seen on the dashboard.

```mermaid
sequenceDiagram
    participant DB as SQLite (storage-sqlite)
    participant AS as AnalyticsService
    participant IS as InsightService
    participant UI as SpendingInsightsPage

    UI->>IS: compute(SpendingInsightRequest)
    IS->>AS: monthly_report(ReportRequest)
    AS->>DB: query activities where account_purpose = Spending
    DB-->>AS: Raw Activity Rows
    AS->>AS: Apply FX Conversion & Categorization
    AS-->>IS: MonthlyReport (Bucketed Data)
    IS->>IS: Calculate Pace & HealthStatus
    IS-->>UI: SpendingInsight (JSON Payload)
    UI->>UI: Render Stages (Where/Changed/When)
```
**Sources:** [crates/spending/src/analytics/service.rs:110-115](), [crates/spending/src/insight/service.rs:78-83](), [apps/frontend/src/features/spending/hooks/use-spending-insight.ts]()

### Key Components & Services

| Entity | Location | Role |
| :--- | :--- | :--- |
| `BudgetService` | `crates/spending/src/budget/service.rs` | Manages budget targets, groups, and rollover logic. |
| `AnalyticsService` | `crates/spending/src/analytics/service.rs` | Aggregates raw activities into category and day buckets. |
| `InsightService` | `crates/spending/src/insight/service.rs` | High-level service that reconciles budgets vs. actuals for the UI. |
| `SpendingInsightsPage` | `apps/frontend/.../spending-insights-page.tsx` | Main UI container for the three-stage insights flow. |
| `BudgetLineChartCard` | `apps/frontend/.../budget-line-chart-card.tsx` | Visualizes spending pace against a historical curve. |

**Sources:** [crates/spending/src/budget/service.rs:187-195](), [crates/spending/src/analytics/service.rs:46-55](), [apps/frontend/src/features/spending/pages/spending-insights-page.tsx:127-142]()

---

