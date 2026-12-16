<!-- source: DeepWiki mcp.deepwiki.com · repo jameskokoska/Cashew · page 6 Category Management · fetched 2026-11-12 -->

# Category Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [budget/lib/widgets/categoryEntry.dart](budget/lib/widgets/categoryEntry.dart)
- [budget/lib/widgets/pieChart.dart](budget/lib/widgets/pieChart.dart)

</details>



This page documents the category management system within Cashew, which enables users to organize transactions into customizable categories for budgeting and expense tracking. Categories provide the foundation for financial organization in the app, allowing for detailed spending analysis and budget creation.

For information about transaction management, see [Transaction Management](#3). For budget-related category limits, see [Budget Management](#4).

## Core Concepts

Categories in Cashew serve as labels for classifying transactions. The category system is hierarchical, supporting both main categories and subcategories, and offers visual customization with colors and icons via `TransactionCategory` entities.

```mermaid
classDiagram
    class TransactionCategory {
        String categoryPk
        String name
        bool income
        String? colour
        String? iconName
        String? emojiIconName
        int order
        String? mainCategoryPk
    }
    
    class Transaction {
        String transactionPk
        String categoryFk
    }
    
    Transaction --> TransactionCategory: "categorized by"
```

Sources: [budget/lib/widgets/categoryEntry.dart:53-75](), [budget/lib/widgets/pieChart.dart:23-29]()

## 6.1. Category Creation & Editing

The creation and modification of categories and subcategories involve defining attributes such as display names, colors, icons, emojis, and income/expense states. Advanced operations include merging categories, converting between main categories and subcategories, reordering items, and configuring associated titles.

For full details on creation flows, database operations, merging, and reordering, see [Category Creation & Editing](#6.1).

Sources: [budget/lib/widgets/categoryEntry.dart:1-25]()

## 6.2. Category Visualization

Categories are rendered throughout the user interface to summarize financial data. Key components include `CategoryEntry` for list-based spending breakdowns and transaction counts, and `PieChartWrapper` / `PieChartDisplay` for proportional visual analytics.

For full details on how categories are displayed in entries, pie charts, and spending breakdowns, see [Category Visualization](#6.2).

Sources: [budget/lib/widgets/categoryEntry.dart:23-82](), [budget/lib/widgets/pieChart.dart:55-152]()

---

