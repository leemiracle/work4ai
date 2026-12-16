<!-- source: DeepWiki mcp.deepwiki.com · repo jameskokoska/Cashew · page 9 Additional Features · fetched 2026-11-12 -->

# Additional Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [budget/lib/pages/aboutPage.dart](budget/lib/pages/aboutPage.dart)
- [budget/lib/pages/addObjectivePage.dart](budget/lib/pages/addObjectivePage.dart)
- [budget/lib/pages/billSplitter.dart](budget/lib/pages/billSplitter.dart)
- [budget/lib/pages/editObjectivesPage.dart](budget/lib/pages/editObjectivesPage.dart)

</details>



This page provides a high-level overview of supplementary features in Cashew that extend beyond core financial tracking, including the bill splitting utility, premium subscription model, savings/expense goals, and automated transaction scanning. 

For deep technical details, participant tracking, purchase flows, and scanner implementations, see the child pages:
- [Bill Splitter](#9.1)
- [Premium Features](#9.2)
- [Goals & Objectives](#9.3)
- [Automation: Email Scanning & Activity Log](#9.4)

Sources: [budget/lib/pages/billSplitter.dart:39-98](), [budget/lib/pages/editObjectivesPage.dart:35-58]().

---

## 9.1 Bill Splitter

The **Bill Splitter** utility allows users to divide expenses among multiple participants, track individual contributions, and generate corresponding loan transactions [budget/lib/pages/billSplitter.dart:39-98](). It supports even splits and custom percentage allocations across custom names or imported loan entities [budget/lib/pages/billSplitter.dart:476-488]().

For detailed information on participant tracking, split logic, and loan generation, see [Bill Splitter](#9.1).

Sources: [budget/lib/pages/billSplitter.dart:39-98](), [budget/lib/pages/billSplitter.dart:476-488]().

---

## 9.2 Premium Features

Cashew offers a subscription model ("Cashew Pro") that unlocks advanced functionality such as unlimited budgets and goals, past budget analysis, and extensive color customization [budget/lib/pages/aboutPage.dart:29-45](). Purchases are managed through platform in-app purchase integrations and guarded by feature-specific access checks.

For information on purchase flows, store integration, and feature gating, see [Premium Features](#9.2).

Sources: [budget/lib/pages/aboutPage.dart:29-45]().

---

## 9.3 Goals & Objectives

The goals and objectives framework (`Objective`) handles savings targets and debt/loan tracking [budget/lib/pages/editObjectivesPage.dart:35-58](). These entities integrate directly with home page dashboards and support reactive list views, custom color pickers, and reordering [budget/lib/pages/editObjectivesPage.dart:165-181]().

For details on objective creation, database entities, and home integration, see [Goals & Objectives](#9.3).

Sources: [budget/lib/pages/editObjectivesPage.dart:35-58](), [budget/lib/pages/editObjectivesPage.dart:165-181]().

---

## 9.4 Automation: Email Scanning & Activity Log

Cashew provides automated email transaction parsing via customized templates, background notification processing, and a detailed transaction activity log to track changes and audit history.

For information on email regex templates, notification listeners, and activity logging, see [Automation: Email Scanning & Activity Log](#9.4).

Sources: [budget/lib/pages/aboutPage.dart:29-45]().

---

## Feature Integration Map

The following diagram illustrates how supplementary features interact with core application components:

```mermaid
flowchart TD
    subgraph "Core Entities"
        Budgets["Budgets"]
        Objectives["Goals & Loans"]
        Transactions["Transactions"]
    end
    
    subgraph "Additional Features"
        Premium["Premium Features"]
        BillSplitter["Bill Splitter"]
        Automation["Email Scanning & Activity Log"]
    end
    
    Premium -->|"Unlocks limits"| Budgets
    Premium -->|"Unlocks limits"| Objectives
    BillSplitter -->|"Generates"| Transactions
    BillSplitter -.->|"Imports from"| Objectives
    Automation -->|"Creates"| Transactions
```

Sources: [budget/lib/pages/billSplitter.dart:476-488](), [budget/lib/pages/editObjectivesPage.dart:35-58]().

---

