<!-- source: DeepWiki mcp.deepwiki.com · repo mayswind/ezbookkeeping · extra page Transaction Filtering and Search · fetched 2026-11-12 -->

# Transaction Filtering and Search

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/base/TransactionTagSelectionBase.ts](src/components/base/TransactionTagSelectionBase.ts)
- [src/components/desktop/TransactionTagAutoComplete.vue](src/components/desktop/TransactionTagAutoComplete.vue)
- [src/stores/transaction.ts](src/stores/transaction.ts)
- [src/views/base/settings/AccountFilterSettingPageBase.ts](src/views/base/settings/AccountFilterSettingPageBase.ts)
- [src/views/base/settings/CategoryFilterSettingPageBase.ts](src/views/base/settings/CategoryFilterSettingPageBase.ts)
- [src/views/base/settings/TransactionTagFilterSettingPageBase.ts](src/views/base/settings/TransactionTagFilterSettingPageBase.ts)
- [src/views/base/transactions/TransactionEditPageBase.ts](src/views/base/transactions/TransactionEditPageBase.ts)
- [src/views/base/transactions/TransactionListPageBase.ts](src/views/base/transactions/TransactionListPageBase.ts)
- [src/views/desktop/transactions/ListPage.vue](src/views/desktop/transactions/ListPage.vue)
- [src/views/desktop/transactions/list/dialogs/EditDialog.vue](src/views/desktop/transactions/list/dialogs/EditDialog.vue)
- [src/views/mobile/settings/TextSizeSettingsPage.vue](src/views/mobile/settings/TextSizeSettingsPage.vue)
- [src/views/mobile/transactions/EditPage.vue](src/views/mobile/transactions/EditPage.vue)
- [src/views/mobile/transactions/ListPage.vue](src/views/mobile/transactions/ListPage.vue)

</details>



## Purpose and Scope

This document describes the comprehensive filtering and search system for transactions in ezBookkeeping. It covers the architecture, implementation, and capabilities of filtering transactions by date ranges, transaction types, categories, accounts, tags, amounts, and keywords. The system supports complex multi-criteria filtering with special operators for tag-based queries across both desktop and mobile platforms.

For information about transaction CRUD operations and validation, see [Transaction Service Layer (3.1.1)](). For transaction data models and types, see [Transaction Types and Structure (3.1.2)]().

Sources:
- [src/views/base/transactions/TransactionListPageBase.ts:81-101]()

---

## Filter Architecture Overview

The transaction filtering system follows a three-tier architecture with filter state management in Pinia stores (`src/stores/transaction.ts`), shared business logic in base composables, and platform-specific UI implementations.

### Filter Data Flow

Title: "TransactionFilterArchitectureAndDataFlow"

```mermaid
graph TB
    subgraph "NaturalLanguageSpace [UI Components]"
        DesktopUI["ListPage.vue"]
        MobileUI["ListPage.vue"]
        FilterDialogs["FilterDialogsOrSheets"]
    end
    
    subgraph "CodeEntitySpace [Logic & State]"
        SharedBase["useTransactionListPageBase"]
        FilterStore["useTransactionsStore"]
        FilterFields["transactionsFilter"]
    end
    
    subgraph "BackendCodeEntitySpace [API & Services]"
        Services["services.getTransactionList"]
        BackendAPI["/api/v1/transactions"]
        BackendHandler["TransactionListHandler"]
    end
    
    DesktopUI --> SharedBase
    MobileUI --> SharedBase
    SharedBase --> FilterStore
    FilterStore --> FilterFields
    
    FilterFields -.-> Services
    Services --> BackendAPI
    BackendAPI --> BackendHandler
```

The user interface components for filtering transactions appear prominently in the desktop `ListPage.vue` and mobile `ListPage.vue` views. These components utilize shared business logic from `useTransactionListPageBase` in `src/views/base/transactions/TransactionListPageBase.ts`, which binds the UI controls to the reactive filter state managed in the Pinia `useTransactionsStore` (`src/stores/transaction.ts`). The store maintains a `transactionsFilter` object holding all filtering criteria [src/stores/transaction.ts:66-90]().

When filters change, the store triggers the API call through `services.getTransactionList`, sending the filter parameters to the backend REST API at endpoint `/api/v1/transactions`. The backend handler `TransactionListHandler` in `pkg/api/transactions.go` interprets these parameters, querying the database and returning filtered lists [pkg/api/transactions.go:117-181]().

Sources:
- [src/views/base/transactions/TransactionListPageBase.ts:81-101]()
- [src/stores/transaction.ts:66-90]()
- [pkg/api/transactions.go:117-181]()

---

## Filter Parameters and Data Models

### Frontend Filter State Model

The transaction list filter parameters are defined in the `TransactionListFilter` interface and managed by the store (`src/stores/transaction.ts`) [src/stores/transaction.ts:66-90](), [src/stores/transaction.ts:121-132]().

| Parameter     | Type   | Description                                                               |
|---------------|---------|---------------------------------------------------------------------------|
| `dateType`    | number  | Predefined date range selector (e.g., this month, last month)             |
| `maxTime`     | number  | Unix timestamp upper bound for transaction time                           |
| `minTime`     | number  | Unix timestamp lower bound for transaction time                           |
| `type`        | number  | Transaction type filter (All, ModifyBalance, Income, Expense, Transfer)    |
| `categoryIds` | string  | Comma-separated list of transaction category ids                          |
| `accountIds`  | string  | Comma-separated list of account ids                                       |
| `tagFilter`   | string  | Complex tag filter string encoding tag filter conditions                   |
| `amountFilter`| string  | Filter expression for transaction amount (e.g., `>100`)                   |
| `keyword`     | string  | Search keyword for filtering by transaction description or comment        |
| `matchMode`   | number  | Keyword matching mode (default, fuzzy, strict, etc.)                      |

### Backend Query Processing

The backend receives these filter parameters via the HTTP request query strings. The core API handler `TransactionListHandler` in `pkg/api/transactions.go` parses and validates these, then passes them to `GetTransactionsByMaxTime` in the service layer (`pkg/services/transactions.go`) to build SQL queries safely [pkg/api/transactions.go:117-181]().

Title: "BackendQueryProcessingFlow"

```mermaid
graph LR
    subgraph "BackendCodeEntitySpace [API and Services]"
        API["TransactionListHandler"]
        Svc["GetTransactionsByMaxTime"]
        DB["XormSession"]
    end

    API -- "Calls" --> Svc
    Svc -- "Builds WHERE clause with filters" --> DB
```

Parameters such as date ranges, category filters, accounts, tags, and keyword criteria are translated into complex SQL WHERE clauses using the Xorm ORM, ensuring efficient and accurate filtering [pkg/services/transactions.go:535-715]().

Sources:
- [src/stores/transaction.ts:66-90]()
- [src/stores/transaction.ts:121-132]()
- [pkg/api/transactions.go:117-181]()
- [pkg/services/transactions.go:535-715]()

---

## Date Range Filtering

### Date Range Selection and Representation

The frontend provides common date ranges (Today, This Month, Last Month, Custom) encapsulated in the `dateType` field, along with explicit timestamps `minTime` and `maxTime` to cover custom date filtering.

The `DateRange` type and helper functions provide a mapping between UI labels and Unix timestamps [src/views/base/transactions/TransactionListPageBase.ts:117-121](). The `allDateRanges` computed property in `useTransactionListPageBase` generates available date ranges based on the `DateRangeScene.Normal` context [src/views/base/transactions/TransactionListPageBase.ts:117-121]().

### Backend Date Filtering Logic

The backend service method `GetTransactionsByMaxTime` processes date range filters by applying conditions on the transaction `time` field. If `maxTime` is omitted, the current system time is used [pkg/services/transactions.go:535-545]().

Sources:
- [src/views/base/transactions/TransactionListPageBase.ts:117-121]()
- [pkg/services/transactions.go:535-545]()

---

## Category and Account Filtering

### Multi-Selection Filtering

Category and account filters accept multiple selections, serialized as comma-separated strings of IDs in `categoryIds` and `accountIds`. The frontend supports hierarchical selection of categories and accounts, reflecting their tree structures.

### UI Components for Selection

| Platform | Component                          | Location                                      |
|----------|----------------------------------|-----------------------------------------------|
| Mobile   | CategoryFilterSettingsPage        | `src/views/mobile/settings/CategoryFilterSettingsPage.vue` |
| Mobile   | AccountFilterSettingsPage         | `src/views/mobile/settings/AccountFilterSettingsPage.vue`  |
| Base     | CategoryFilterSettingPageBase     | `src/views/base/settings/CategoryFilterSettingPageBase.ts` |
| Desktop  | CategoryFilterSettingsDialog      | `src/views/desktop/common/dialogs/CategoryFilterSettingsDialog.vue` |
| Desktop  | AccountFilterSettingsDialog       | `src/views/desktop/common/dialogs/AccountFilterSettingsDialog.vue` |

These components implement search and filtering with support for expansion/collapse of hierarchies, indeterminate checkbox states, and textual search within the lists.

### Hierarchical State Management

- For accounts, the UI determines checkbox states considering multi-level accounts and sub-accounts via `useAccountFilterSettingPageBase` (`src/views/base/settings/AccountFilterSettingPageBase.ts`), using functions like `isAccountOrSubAccountsAllChecked` and `isAccountOrSubAccountsHasButNotAllChecked` [src/views/mobile/settings/AccountFilterSettingsPage.vue:77-85](), [src/views/base/settings/AccountFilterSettingPageBase.ts:18-146]().
- For categories, the filter system considers category types and their subcategories via `useCategoryFilterSettingPageBase` (`src/views/base/settings/CategoryFilterSettingPageBase.ts`), using filtering utilities like `filterTransactionCategories` [src/views/mobile/settings/CategoryFilterSettingsPage.vue:90-98](), [src/lib/category.ts:139-198]().

### Backend Expansion

The backend expands selected parent category and account IDs to also include relevant child entities to ensure completeness in filtering [pkg/api/transactions.go:144-156]().

Sources:
- [src/views/mobile/settings/CategoryFilterSettingsPage.vue:1-112]()
- [src/views/mobile/settings/AccountFilterSettingsPage.vue:1-105]()
- [src/views/base/settings/CategoryFilterSettingPageBase.ts:20-175]()
- [src/views/base/settings/AccountFilterSettingPageBase.ts:18-146]()
- [src/lib/category.ts:139-198]()
- [pkg/api/transactions.go:144-156]()
- [src/views/desktop/common/dialogs/CategoryFilterSettingsDialog.vue:1-101]()

---

## Tag Filtering System

### Tag Filter Logic and Types

ezBookkeeping supports detailed tag filtering including inclusion and exclusion states with logical operators. The tag filter data is encoded in the `tagFilter` string, constructed from tag filter objects defined by `TransactionTagFilter` in the model.

The possible filtering modes include:

| Mode                   | Description                                             |
|------------------------|---------------------------------------------------------|
| `HasAny`               | Transaction has any tag of the provided list             |
| `HasAll`               | Transaction has all tags of the provided list             |
| `NotHasAny`            | Transaction has none of the provided tags                 |
| `NotHasAll`            | Transaction does not have all listed tags                  |

These are defined in `TransactionTagFilterType` (`pkg/models/transaction.go`) [pkg/models/transaction.go:116-124]().

### UI Tag Filter Management

The mobile tag filter settings page (`src/views/mobile/settings/TransactionTagFilterSettingsPage.vue`) allows users to select tags and toggle their inclusion/exclusion state per tag or group [src/views/mobile/settings/TransactionTagFilterSettingsPage.vue:74-94](). The supporting base class `src/views/base/settings/TransactionTagFilterSettingPageBase.ts` organizes tag groups and tracks user selection states [src/views/base/settings/TransactionTagFilterSettingPageBase.ts:20-24](). The desktop equivalent is `src/views/desktop/common/dialogs/TransactionTagFilterSettingsDialog.vue` [src/views/desktop/common/dialogs/TransactionTagFilterSettingsDialog.vue:58-88]().

Title: "TagFilteringComponentRelationships"

```mermaid
graph LR
    subgraph "CodeEntitySpace [Tag Logic]"
        TagStore["useTransactionTagsStore"]
        TagFilterModel["TransactionTagFilter"]
        TagFilterUI_Mobile["TransactionTagFilterSettingsPage.vue"]
        TagFilterUI_Desktop["TransactionTagFilterSettingsDialog.vue"]
        TagFilterState["TransactionTagFilterState Enum"]
    end

    TagStore --> TagFilterUI_Mobile
    TagStore --> TagFilterUI_Desktop
    TagFilterUI_Mobile --> TagFilterState
    TagFilterUI_Desktop --> TagFilterState
    TagFilterState --> TagFilterModel
```

Sources:
- [src/views/mobile/settings/TransactionTagFilterSettingsPage.vue:1-101]()
- [src/views/base/settings/TransactionTagFilterSettingPageBase.ts:17-105]()
- [pkg/models/transaction.go:116-124]()
- [src/views/desktop/common/dialogs/TransactionTagFilterSettingsDialog.vue:1-91]()

---

## Amount Filtering

### Amount Filter Logic and Types

The amount filtering system allows users to filter transactions based on their monetary value using various comparison operators. The `amountFilter` string encodes the filter type and the amount(s) to be used for comparison.

The `AmountFilterType` enum defines the available comparison types:

| Type           | Description                                     | Parameter Count |
|----------------|-------------------------------------------------|-----------------|
| `Equal`        | Amount is equal to a specific value             | 1               |
| `NotEqual`     | Amount is not equal to a specific value         | 1               |
| `GreaterThan`  | Amount is greater than a specific value         | 1               |
| `LessThan`     | Amount is less than a specific value            | 1               |
| `Between`      | Amount is between two values (inclusive)        | 2               |
| `NotBetween`   | Amount is not between two values (inclusive)    | 2               |

These types are defined in `src/core/numeral.ts`. The `getAmountFilterParameterCount` function determines how many amount parameters are expected for a given filter type [src/views/mobile/transactions/AmountFilterPage.vue:136-139]().

### UI Amount Filter Management

The `src/views/mobile/transactions/AmountFilterPage.vue` component provides the user interface for selecting an amount filter type and entering the corresponding amount values [src/views/mobile/transactions/AmountFilterPage.vue:1-62](). The component uses number-pad sheets for amount input and dynamically adjusts headers based on the selected filter type [src/views/mobile/transactions/AmountFilterPage.vue:114-134]().

Sources:
- [src/views/mobile/transactions/AmountFilterPage.vue:1-177]()
- [src/core/numeral.ts]()

---

## Keyword Search

### Frontend Keyword Handling

The keyword search supports filtering transactions by matching the description or comment field according to the keyword string. The `keyword` property in the filter state is maintained and updated by UI input elements in both desktop and mobile list pages [src/stores/transaction.ts:130](). The mobile `ListPage.vue` uses an `f7-searchbar` component for this purpose.

### Backend Keyword Processing

The backend service applies the keyword filter by constructing `LIKE` queries or other match conditions based on the `matchMode` (default or customized). In particular, in `GetTransactionsByMaxTime`, keyword matching applies a case-insensitive LIKE operation on the transaction comment field when a keyword is provided [pkg/services/transactions.go:656-681]().

Sources:
- [src/stores/transaction.ts:130]()
- [pkg/services/transactions.go:656-681]()

---

## Summary Table of Filter Attributes

| Filter Attribute    | Data Type      | Representation                                  | Platform UI Example                                                  |
|---------------------|----------------|------------------------------------------------|--------------------------------------------------------------------|
| Date Range          | number, number | `dateType`, `minTime`, `maxTime`                | Date range selectable UI in desktop and mobile list pages          |
| Transaction Type    | number         | Enum values 0-4 representing transaction types  | Dropdown/select for type in desktop `ListPage.vue`                 |
| Categories          | string         | Comma-separated category IDs                     | Filter dialogs for hierarchical category selection                  |
| Accounts            | string         | Comma-separated account IDs                       | Account filter dialogs with multi-account support                   |
| Tags                | string         | Encoded logical tag filter string                 | Tag filter UI with inclusion/exclusion toggles                      |
| Amount Filter       | string         | Text expression like `>100`                      | Advanced filter settings (amount range filter) [src/views/mobile/transactions/AmountFilterPage.vue:1-62]()                      |
| Keyword Search      | string         | Search input for description/comment             | Search bars in mobile and desktop UI |

Sources:
- [src/views/mobile/transactions/AmountFilterPage.vue:1-62]()

---

## Detailed Interaction and Filtering Flow Diagram

Title: "ComprehensiveEndToEndFilteringDataFlow"

```mermaid
graph TD
    UI_Desktop["ListPage.vue"] -->|binds to| BaseLogic["useTransactionListPageBase"]
    UI_Mobile["ListPage.vue"] -->|binds to| BaseLogic
    
    BaseLogic -->|updates| FilterStore["transactionsFilter"]
    
    FilterStore -->|onChange invokes| APIService["services.getTransactionList"]
    
    APIService -->|HTTP Request| BackendAPI["/api/v1/transactions"]
    BackendAPI -->|handles| BackendHandler["TransactionListHandler"]
    
    BackendHandler -->|queries| TransactionService["GetTransactionsByMaxTime"]
    TransactionService -->|applies filters to| DBQuery["Xorm DB Query Session"]
    
    BackendHandler -->|returns filtered data| APIService
    APIService -->|updates| FilterStore
    
    subgraph NaturalLanguageSpace [UI Component Layer]
      FilterDialogs["FilterDialogsOrSheets"]
      UI_Desktop
      UI_Mobile
      FilterDialogs --> FilterStore
    end
```

Sources:
- [src/views/base/transactions/TransactionListPageBase.ts:81-101]()
- [src/stores/transaction.ts:66-90]()
- [pkg/api/transactions.go:117-181]()
- [pkg/services/transactions.go:535-715]()

---

## Sources

- [src/stores/transaction.ts:66-90]()
- [src/stores/transaction.ts:121-132]()
- [pkg/api/transactions.go:117-181]()
- [pkg/services/transactions.go:535-715]()
- [src/views/mobile/settings/CategoryFilterSettingsPage.vue:1-112]()
- [src/views/mobile/settings/AccountFilterSettingsPage.vue:1-105]()
- [src/views/mobile/settings/TransactionTagFilterSettingsPage.vue:1-101]()
- [src/views/base/settings/TransactionTagFilterSettingPageBase.ts:17-105]()
- [src/views/base/settings/CategoryFilterSettingPageBase.ts:20-175]()
- [src/views/base/settings/AccountFilterSettingPageBase.ts:18-146]()
- [src/lib/category.ts:139-198]()
- [pkg/models/transaction.go:116-124]()
- [src/views/mobile/transactions/AmountFilterPage.vue:1-177]()
- [src/core/numeral.ts]()
- [src/views/base/transactions/TransactionListPageBase.ts:117-121]()
- [src/views/desktop/common/dialogs/CategoryFilterSettingsDialog.vue:1-101]()

---

