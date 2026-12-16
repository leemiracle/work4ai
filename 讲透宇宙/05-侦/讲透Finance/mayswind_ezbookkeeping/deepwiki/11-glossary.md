<!-- source: DeepWiki mcp.deepwiki.com · repo mayswind/ezbookkeeping · page 11 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/initializer.go](cmd/initializer.go)
- [cmd/webserver.go](cmd/webserver.go)
- [conf/ezbookkeeping.ini](conf/ezbookkeeping.ini)
- [pkg/api/map_image_proxies.go](pkg/api/map_image_proxies.go)
- [pkg/api/transactions.go](pkg/api/transactions.go)
- [pkg/api/user_custom_icons.go](pkg/api/user_custom_icons.go)
- [pkg/core/user_feature_restriction.go](pkg/core/user_feature_restriction.go)
- [pkg/core/user_feature_restriction_test.go](pkg/core/user_feature_restriction_test.go)
- [pkg/errs/map_image_proxy.go](pkg/errs/map_image_proxy.go)
- [pkg/errs/transaction.go](pkg/errs/transaction.go)
- [pkg/errs/transaction_picture.go](pkg/errs/transaction_picture.go)
- [pkg/models/transaction.go](pkg/models/transaction.go)
- [pkg/services/transactions.go](pkg/services/transactions.go)
- [pkg/settings/setting.go](pkg/settings/setting.go)
- [pkg/utils/datetimes.go](pkg/utils/datetimes.go)
- [pkg/utils/datetimes_test.go](pkg/utils/datetimes_test.go)
- [src/locales/de.json](src/locales/de.json)
- [src/locales/en.json](src/locales/en.json)
- [src/locales/es.json](src/locales/es.json)
- [src/locales/it.json](src/locales/it.json)
- [src/locales/ja.json](src/locales/ja.json)
- [src/locales/pt_BR.json](src/locales/pt_BR.json)
- [src/locales/ru.json](src/locales/ru.json)
- [src/locales/uk.json](src/locales/uk.json)
- [src/locales/vi.json](src/locales/vi.json)
- [src/locales/zh_Hans.json](src/locales/zh_Hans.json)
- [src/locales/zh_Hant.json](src/locales/zh_Hant.json)
- [src/models/transaction.ts](src/models/transaction.ts)

</details>



This page provides definitions and technical context for codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the **ezBookkeeping** project that an onboarding engineer needs to know.

## Core Domain Concepts

### Transaction Types
The system categorizes every financial record into one of four internal database types. These types determine how balances are calculated across accounts in the `TransactionService`.

*   **Income (`TRANSACTION_DB_TYPE_INCOME`)**: Increases the balance of a single account [pkg/models/transaction.go:25-26]().
*   **Expense (`TRANSACTION_DB_TYPE_EXPENSE`)**: Decreases the balance of a single account [pkg/models/transaction.go:26-27]().
*   **Transfer (`TRANSACTION_DB_TYPE_TRANSFER_OUT` / `TRANSACTION_DB_TYPE_TRANSFER_IN`)**: A dual-entry record representing money moving from a source account to a destination account [pkg/models/transaction.go:62-64]().
*   **Modify Balance (`TRANSACTION_DB_TYPE_MODIFY_BALANCE`)**: A special transaction used to reconcile an account's balance to a specific value, creating an adjustment record [pkg/models/transaction.go:24-25]().

Sources: [pkg/models/transaction.go:24-64]()

### Account Categories and Balance Logic
Accounts are grouped into categories which dictate their mathematical sign in net worth calculations. The `TransactionService` uses these to calculate `totalInflows`, `totalOutflows`, and `accumulatedBalance` during statement generation [pkg/services/transactions.go:137-158]().

| Category | Behavior |
| :--- | :--- |
| **Asset** | Positive contribution to net worth; `MODIFY_BALANCE` increases inflow [pkg/services/transactions.go:167-169](). |
| **Liability** | Negative contribution to net worth; `MODIFY_BALANCE` increases outflow [pkg/services/transactions.go:170-172](). |

Sources: [pkg/services/transactions.go:107-190]()

## Technical Terms & Jargon

### Context (`core.Context` / `core.WebContext`)
A wrapper around the standard Go `context.Context` (or Gin's `*gin.Context`) that carries request-scoped metadata, specifically the `CurrentUid` (Authenticated User ID) and `ClientTimezone`. It is passed to almost all service methods to ensure data isolation [pkg/services/transactions.go:43-43](), [pkg/api/transactions.go:65-65]().

Sources: [pkg/services/transactions.go:43-51](), [pkg/api/transactions.go:65-114]()

### Service Container
A pattern used for Dependency Injection. Global variables like `datastore.Container`, `uuid.Container`, and `settings.Container` hold the initialized providers for database connections, ID generation, and configuration, which are then injected into services and APIs [pkg/services/transactions.go:31-40](), [pkg/api/transactions.go:44-62]().

Sources: [pkg/services/transactions.go:31-40](), [pkg/api/transactions.go:44-62]()

### Model Context Protocol (MCP)
A protocol implementation that allows AI models to interact with ezBookkeeping data. The system uses an `McpContainer` to manage these interactions. Handlers manage specific tool logic for AI agents, enabling them to query account balances or add transactions. The configuration for enabling MCP is found in `conf/ezbookkeeping.ini` under the `[mcp]` section.

Sources: [conf/ezbookkeeping.ini:40-41]()

### Insights Explorer
A frontend feature for advanced multi-dimensional analysis. It allows users to perform custom queries with pivot tables and charts. The `ExplorerStore` manages the state for these queries, and the `ExplorerPage` provides the primary interface. On the backend, it supports exporting these queries to files.

Sources: [src/locales/zh_Hans.json:151-152](), [src/locales/en.json:151-152](), [src/locales/es.json:151-152]()

### Localization (i18n) and Defaults
The system uses JSON-based locale files to define translations as well as region-specific defaults like `currency`, `firstDayOfWeek`, and `dateDisplayType` [src/locales/zh_Hans.json:32-45]().

| Locale | Default Currency | First Day of Week | Date Format |
| :--- | :--- | :--- | :--- |
| **zh_Hans** | CNY [src/locales/zh_Hans.json:32-32]() | Monday [src/locales/zh_Hans.json:33-33]() | YearMonthDay [src/locales/zh_Hans.json:37-37]() |
| **en** | USD [src/locales/en.json:32-32]() | Sunday [src/locales/en.json:33-33]() | MonthDayYear [src/locales/en.json:37-37]() |
| **es** | EUR [src/locales/es.json:32-32]() | Monday [src/locales/es.json:33-33]() | DayMonthYear [src/locales/es.json:37-37]() |
| **ru** | RUB [src/locales/ru.json:32-32]() | Monday [src/locales/ru.json:33-33]() | DayMonthYear [src/locales/ru.json:37-37]() |
| **vi** | VND [src/locales/vi.json:32-32]() | Monday [src/locales/vi.json:33-33]() | DayMonthYear [src/locales/vi.json:37-37]() |
| **de** | EUR [src/locales/de.json:32-32]() | Monday [src/locales/de.json:33-33]() | DayMonthYear [src/locales/de.json:37-37]() |
| **ja** | JPY [src/locales/ja.json:32-32]() | Sunday [src/locales/ja.json:33-33]() | YearMonthDay [src/locales/ja.json:37-37]() |
| **uk** | UAH [src/locales/uk.json:32-32]() | Monday [src/locales/uk.json:33-33]() | DayMonthYear [src/locales/uk.json:37-37]() |
| **zh_Hant** | TWD [src/locales/zh_Hant.json:32-32]() | Sunday [src/locales/zh_Hant.json:33-33]() | YearMonthDay [src/locales/zh_Hant.json:37-37]() |

Sources: [src/locales/zh_Hans.json:32-45](), [src/locales/en.json:32-45](), [src/locales/es.json:32-45](), [src/locales/ru.json:32-45](), [src/locales/vi.json:32-45](), [src/locales/de.json:32-45](), [src/locales/ja.json:32-45](), [src/locales/uk.json:32-45](), [src/locales/zh_Hant.json:32-45]()

## Data Flow: Natural Language to Code Entities

### Transaction List Page Type Selection
This diagram illustrates how a user's selection of a transaction list page type in the UI maps to internal enums and influences the displayed content.

Diagram: Transaction List Page Type Selection Flow
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        UserSelectPageType["User selects a transaction list view type"]
    end

    subgraph CodeEntitySpace
        DesktopListPage["src/views/desktop/transactions/ListPage.vue"]
        MobileListPage["src/views/mobile/transactions/ListPage.vue"]
        TransactionListPageTypeEnum["src/models/transaction.ts::TransactionListPageType"]
        QueryPageTypeVar["queryPageType"]
        PageTypeVar["pageType"]
        ActiveTabVar["activeTab"]
        CalendarComponent["TransactionCalendar"]
    end

    UserSelectPageType --> DesktopListPage
    UserSelectPageType --> MobileListPage

    DesktopListPage --> QueryPageTypeVar
    MobileListPage --> PageTypeVar

    QueryPageTypeVar --> TransactionListPageTypeEnum
    PageTypeVar --> TransactionListPageTypeEnum

    TransactionListPageTypeEnum --> ActiveTabVar
    TransactionListPageTypeEnum --> CalendarComponent

    DesktopListPage --> ActiveTabVar
    MobileListPage --> CalendarComponent
```
Sources: [src/models/transaction.ts:1-10]()

### Transaction Edit Page Type and Mode
This diagram shows how the context of editing a transaction is managed through `TransactionEditScopeType` and `TransactionEditPageMode` enums, affecting UI elements and available actions.

Diagram: Transaction Edit Page Type and Mode Logic
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        UserAction["User wants to add, edit, or view a transaction/template"]
    end

    subgraph CodeEntitySpace
        DesktopEditDialog["src/views/desktop/transactions/list/dialogs/EditDialog.vue"]
        MobileEditPage["src/views/mobile/transactions/EditPage.vue"]
        TransactionEditScopeTypeEnum["src/models/transaction.ts::TransactionEditScopeType"]
        TransactionEditPageModeEnum["src/models/transaction.ts::TransactionEditPageMode"]
        ModeVar["mode prop"]
        TypeVar["type prop"]
        PageTypeAndModeVar["pageTypeAndMode computed"]
        SaveButton["Save Button"]
        EditButton["Edit Button"]
        TransactionTypeTabs["Transaction Type Tabs"]
    end

    UserAction --> DesktopEditDialog
    UserAction --> MobileEditPage

    DesktopEditDialog --> ModeVar
    DesktopEditDialog --> TypeVar
    MobileEditPage --> PageTypeAndModeVar

    ModeVar --> TransactionEditPageModeEnum
    TypeVar --> TransactionEditScopeTypeEnum
    PageTypeAndModeVar --> TransactionEditScopeTypeEnum
    PageTypeAndModeVar --> TransactionEditPageModeEnum

    TransactionEditPageModeEnum --> SaveButton
    TransactionEditPageModeEnum --> EditButton
    TransactionEditScopeTypeEnum --> TransactionTypeTabs
    TransactionEditPageModeEnum --> TransactionTypeTabs

    DesktopEditDialog --> SaveButton
    DesktopEditDialog --> EditButton
    DesktopEditDialog --> TransactionTypeTabs
    MobileEditPage --> SaveButton
    MobileEditPage --> TransactionTypeTabs
```
Sources: [src/models/transaction.ts:1-10]()

### Transaction Retrieval and Filtering Logic
This diagram bridges the user's intent to view filtered transactions with the specific backend services and API handlers.

Diagram: Transaction List Query Logic
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        UserView["User filters transactions by account and date"]
    end

    subgraph CodeEntitySpace
        ApiHandler["pkg/api/transactions.go:TransactionListHandler"]
        Service["pkg/services/transactions.go:TransactionService.GetTransactionsByMaxTime"]
        Models["pkg/models/transaction.go:TransactionListByMaxTimeRequest"]
        DBFunc["pkg/services/transactions.go:UserDataDB"]
    end

    UserView --> ApiHandler
    ApiHandler --> Models
    ApiHandler --> Service
    Service --> DBFunc
```
Sources: [pkg/api/transactions.go:117-181](), [pkg/services/transactions.go:58-72](), [pkg/services/transactions.go:48-48]()

### Transaction Count Calculation
This diagram illustrates the association between the user requesting a summary and the underlying service methods.

Diagram: Transaction Count Logic Flow
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        UserCount["User checks total number of transactions"]
    end

    subgraph CodeEntitySpace
        ApiHandler["pkg/api/transactions.go:TransactionCountHandler"]
        Service["pkg/services/transactions.go:TransactionService.GetTotalTransactionCountByUid"]
        CountReq["pkg/models/transaction.go:TransactionCountRequest"]
        CountFunc["pkg/services/transactions.go:GetTotalTransactionCountByUid"]
        DB["UserDataDB"]
    end

    UserCount --> ApiHandler
    ApiHandler --> CountReq
    ApiHandler --> CountFunc
    CountFunc --> DB
```
Sources: [pkg/api/transactions.go:65-114](), [pkg/services/transactions.go:43-51]()

## Key File Pointers

| Term | File Path | Description |
| :--- | :--- | :--- |
| **Transaction Model** | [pkg/models/transaction.go]() | Defines the DB schema, JSON structure, and request/response models for transactions [pkg/models/transaction.go:1-100](). |
| **Transaction Service** | [pkg/services/transactions.go]() | Contains business logic for balance accumulation, paging, and complex filtering [pkg/services/transactions.go:24-103](). |
| **API Handlers** | [pkg/api/transactions.go]() | Manages HTTP requests, parameter parsing (e.g., timezone, UID), and response formatting [pkg/api/transactions.go:31-114](). |
| **System Settings** | `pkg/settings/setting.go` | Defines configuration constants for DB, LLM providers, and core application settings. |
| **Web Server** | `cmd/webserver.go` | Entry point for the Gin-based web server and route registration. |
| **Frontend Deps** | `package.json` | Lists core frontend libraries including Vue 3, Pinia, Vuetify, and Framework7. |
| **DateTime Helpers** | `pkg/utils/datetimes.go` | Provides utilities for date and time manipulation, including timezone handling and calendar type conversions [pkg/utils/datetimes.go:1-159](). |
| **Localization Helpers** | `src/locales/en.json` | Contains functions and types for internationalization, currency formatting, and locale-specific settings. |

Sources: [pkg/models/transaction.go:1-100](), [pkg/services/transactions.go:1-103](), [pkg/api/transactions.go:1-181](), [pkg/utils/datetimes.go:1-159](), [src/locales/en.json:1-162]()