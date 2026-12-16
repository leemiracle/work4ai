<!-- source: DeepWiki mcp.deepwiki.com · repo kresusapp/kresus · page 5 Frontend System · fetched 2026-11-12 -->

# Frontend System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/components/accesses/edit-access.tsx](client/components/accesses/edit-access.tsx)
- [client/components/budget/index.tsx](client/components/budget/index.tsx)
- [client/components/budget/item.tsx](client/components/budget/item.tsx)
- [client/helpers/index.ts](client/helpers/index.ts)
- [client/models.ts](client/models.ts)
- [client/store/backend.tsx](client/store/backend.tsx)
- [client/store/banks.ts](client/store/banks.ts)
- [client/store/budgets.ts](client/store/budgets.ts)
- [client/store/categories.ts](client/store/categories.ts)
- [client/store/helpers.ts](client/store/helpers.ts)
- [client/store/index.ts](client/store/index.ts)
- [client/store/rules.ts](client/store/rules.ts)
- [client/store/settings.ts](client/store/settings.ts)
- [client/store/ui.ts](client/store/ui.ts)

</details>



## Purpose and Scope

This document covers the React-based frontend system of Kresus, including its Redux state management architecture, component structure, API communication layer, and core UI subsystems. The frontend serves as the client-side application that users interact with to manage their personal finances.

For backend API implementation details, see [API Controllers](#4.1). For data models and persistence, see [Data Models](#4.3). For specific UI features like transaction management and reports, see [Transaction Management](#5.3) and [Reports & Analytics](#5.4).

## Architecture Overview

The frontend follows a modern React architecture with Redux Toolkit for state management and a centralized API layer for backend communication.

### Frontend Application Structure

```mermaid
graph TB
    subgraph "React Application Layer"
        MAIN["main.tsx<br/>Application Entry"]
        ROUTER["React Router<br/>URL Navigation"]
        COMPONENTS["UI Components<br/>Feature Modules"]
    end
    
    subgraph "State Management Layer"
        STORE["store/index.ts<br/>Redux Store"]
        BANKS["store/banks.ts<br/>BanksStore"]
        CATEGORIES["store/categories.ts<br/>CategoriesStore"] 
        SETTINGS["store/settings.ts<br/>SettingsStore"]
        UI["store/ui.ts<br/>UiStore"]
        BUDGETS["store/budgets.ts<br/>BudgetsStore"]
        RULES["store/rules.ts<br/>RulesStore"]
    end
    
    subgraph "Data & Communication Layer"
        BACKEND["store/backend.tsx<br/>HTTP Client"]
        MODELS["models.ts<br/>TypeScript Models"]
        HELPERS["helpers/index.ts<br/>Utility Functions"]
    end
    
    subgraph "External"
        API["Backend API<br/>Express Server"]
    end
    
    MAIN --> ROUTER
    ROUTER --> COMPONENTS
    COMPONENTS --> STORE
    
    STORE --> BANKS
    STORE --> CATEGORIES
    STORE --> SETTINGS
    STORE --> UI
    STORE --> BUDGETS
    STORE --> RULES
    
    BANKS --> BACKEND
    CATEGORIES --> BACKEND
    SETTINGS --> BACKEND
    BUDGETS --> BACKEND
    RULES --> BACKEND
    
    BACKEND --> API
    COMPONENTS --> MODELS
    COMPONENTS --> HELPERS
```

Sources: [client/store/index.ts:1-101](), [client/store/banks.ts:1-100](), [client/models.ts:1-100](), [client/helpers/index.ts:1-100]()

## State Management System

The frontend uses Redux Toolkit with a slice-based architecture where each domain has its own store slice with async thunks for API operations.

### Redux Store Configuration

```mermaid
graph TD
    subgraph "Redux Store Configuration"
        CONFIGURE["configureStore<br/>reduxStore"]
        MIDDLEWARE["Middleware Pipeline"]
        LOGGER["redux-logger"]
        RESET["resetStateMiddleware"]
    end
    
    subgraph "Store Slices"
        BANKS_SLICE["banks: BankStore.reducer"]
        BUDGETS_SLICE["budgets: BudgetStore.reducer"]
        CATEGORIES_SLICE["categories: CategoryStore.reducer"]
        INSTANCE_SLICE["instance: InstanceStore.reducer"]
        RULES_SLICE["rules: RulesStore.reducer"]
        SETTINGS_SLICE["settings: SettingsStore.reducer"]
        VIEWS_SLICE["views: ViewStore.reducer"]
        UI_SLICE["ui: UiStore.reducer"]
    end
    
    subgraph "Reset Actions"
        RESET_GLOBAL["resetGlobalState"]
        IMPORT_INSTANCE["GlobalStore.importInstance.fulfilled"]
        ENABLE_DEMO["GlobalStore.enableDemo.fulfilled"]
    end
    
    CONFIGURE --> MIDDLEWARE
    MIDDLEWARE --> LOGGER
    MIDDLEWARE --> RESET
    
    CONFIGURE --> BANKS_SLICE
    CONFIGURE --> BUDGETS_SLICE
    CONFIGURE --> CATEGORIES_SLICE
    CONFIGURE --> INSTANCE_SLICE
    CONFIGURE --> RULES_SLICE
    CONFIGURE --> SETTINGS_SLICE
    CONFIGURE --> VIEWS_SLICE
    CONFIGURE --> UI_SLICE
    
    RESET --> RESET_GLOBAL
    RESET --> IMPORT_INSTANCE
    RESET --> ENABLE_DEMO
```

The store configuration provides type-safe hooks `useKresusState` and `useKresusDispatch` for components to interact with the Redux state.

Sources: [client/store/index.ts:56-74](), [client/store/index.ts:82-86](), [client/store/index.ts:25-53]()

### Banks Store - Core Financial Data

The `BankState` manages all financial entities and their relationships:

```mermaid
graph LR
    subgraph "BankState Structure"
        BANKS["banks: Bank[]<br/>Static Bank Metadata"]
        ACCESS_IDS["accessIds: number[]<br/>Ordered Access List"]
        ACCESS_MAP["accessMap: Record<number, Access><br/>Access Details"]
        ACCOUNT_MAP["accountMap: Record<number, Account><br/>Account Details"]
        TRANSACTION_MAP["transactionMap: Record<number, Transaction><br/>Transaction Details"]
        ALERTS["alerts: Alert[]<br/>User Alerts"]
        CURRENT_ACCOUNT["currentAccountId: number | null"]
        DEFAULT_ACCOUNT["defaultAccountId: number | null"]
        CURRENCY["defaultCurrency: string"]
        TYPES["transactionTypes: Type[]"]
        RECURRING["recurringTransactionsMap: Record<number, RecurringTransaction[]>"]
    end
    
    ACCESS_MAP --> ACCOUNT_MAP
    ACCOUNT_MAP --> TRANSACTION_MAP
    CURRENT_ACCOUNT --> ACCOUNT_MAP
    DEFAULT_ACCOUNT --> ACCOUNT_MAP
    RECURRING --> ACCOUNT_MAP
```

Sources: [client/store/banks.ts:57-82](), [client/models.ts:63-99](), [client/models.ts:199-250](), [client/models.ts:305-347]()

## Component Architecture

Components are organized by feature domains with shared UI components providing common functionality.

### Key Component Categories

| Category | Purpose | Example Components |
|----------|---------|-------------------|
| **Budget Management** | Budget planning and tracking | `BudgetsList`, `BudgetListItem` |
| **Access Management** | Bank access configuration | `EditAccess`, `NewAccessForm` |
| **Transaction Views** | Transaction display and editing | Transaction lists, forms |
| **Settings** | Application configuration | Settings panels |
| **UI Components** | Reusable interface elements | `Form`, `Switch`, `AmountInput` |

### Budget Component Example

```mermaid
graph TD
    subgraph "Budget Component Hierarchy"
        BUDGET_INDEX["components/budget/index.tsx<br/>BudgetsList"]
        BUDGET_ITEM["components/budget/item.tsx<br/>BudgetListItem"]
        UNCATEGORIZED["UncategorizedTransactionsItem"]
        PREFS_POPOVER["PrefsPopover"]
    end
    
    subgraph "Store Integration"
        BUDGETS_STORE["BudgetsStore.fetchFromYearAndMonth"]
        CATEGORIES_STORE["CategoriesStore.allButNone"]
        SETTINGS_STORE["SettingsStore.getBool"]
        UI_STORE["UiStore.setSearchFields"]
    end
    
    subgraph "UI Components"
        FORM["Form"]
        SWITCH["Switch"]
        AMOUNT_INPUT["AmountInput"]
        POPOVER["Popover"]
    end
    
    BUDGET_INDEX --> BUDGET_ITEM
    BUDGET_INDEX --> UNCATEGORIZED
    BUDGET_INDEX --> PREFS_POPOVER
    
    BUDGET_INDEX --> BUDGETS_STORE
    BUDGET_INDEX --> CATEGORIES_STORE
    BUDGET_INDEX --> SETTINGS_STORE
    BUDGET_INDEX --> UI_STORE
    
    BUDGET_ITEM --> AMOUNT_INPUT
    PREFS_POPOVER --> FORM
    PREFS_POPOVER --> SWITCH
    PREFS_POPOVER --> POPOVER
```

Sources: [client/components/budget/index.tsx:142-424](), [client/components/budget/item.tsx:144-315](), [client/store/budgets.ts:54-72]()

## API Communication Layer

The frontend communicates with the backend through a centralized HTTP client that provides type-safe API methods.

### Backend Client Architecture

```mermaid
graph TD
    subgraph "HTTP Client (backend.tsx)"
        REQUEST["Request Class<br/>Fluent API Builder"]
        METHODS["HTTP Methods<br/>GET, POST, PUT, DELETE"]
        JSON_HANDLING["JSON Serialization<br/>Error Handling"]
    end
    
    subgraph "API Endpoints"
        ALL_API["'/api/all'<br/>init, importInstance, exportInstance"]
        ACCESSES_API["'/api/accesses'<br/>createAccess, updateAccess, deleteAccess"]
        ACCOUNTS_API["'/api/accounts'<br/>updateAccount, deleteAccount, resyncBalance"]
        TRANSACTIONS_API["'/api/transactions'<br/>createTransaction, updateTransaction, deleteTransaction"]
        CATEGORIES_API["'/api/categories'<br/>addCategory, updateCategory, deleteCategory"]
        BUDGETS_API["'/api/budgets'<br/>fetchBudgets, updateBudget"]
        SETTINGS_API["'/api/settings'<br/>saveSetting"]
        RULES_API["'/api/rules'<br/>loadRules, createRule, updateRule, deleteRule"]
    end
    
    subgraph "Store Integration"
        ASYNC_THUNKS["Redux Async Thunks<br/>createAsyncThunk"]
        ERROR_HANDLING["Error Boundaries<br/>User Notifications"]
    end
    
    REQUEST --> METHODS
    METHODS --> JSON_HANDLING
    
    REQUEST --> ALL_API
    REQUEST --> ACCESSES_API
    REQUEST --> ACCOUNTS_API
    REQUEST --> TRANSACTIONS_API
    REQUEST --> CATEGORIES_API
    REQUEST --> BUDGETS_API
    REQUEST --> SETTINGS_API
    REQUEST --> RULES_API
    
    ALL_API --> ASYNC_THUNKS
    ACCESSES_API --> ASYNC_THUNKS
    ACCOUNTS_API --> ASYNC_THUNKS
    
    ASYNC_THUNKS --> ERROR_HANDLING
```

The `Request` class provides a fluent API for building HTTP requests with automatic JSON handling and error processing.

Sources: [client/store/backend.tsx:21-139](), [client/store/backend.tsx:142-467](), [client/store/banks.ts:90-128]()

## Async Operations and User Actions

The system handles complex async operations including user interactions for 2FA and other authentication flows.

### User Action Flow

```mermaid
sequenceDiagram
    participant Component
    participant Store
    participant Backend
    participant API
    participant UserAction
    
    Component->>Store: dispatch(runAccountsSync)
    Store->>Backend: getNewAccounts(accessId)
    Backend->>API: POST /api/accesses/fetch/accounts
    
    alt Requires User Action
        API-->>Backend: UserActionResponse
        Backend-->>Store: { kind: 'user_action', actionKind: 'browser_question' }
        Store->>UserAction: maybeGetUserAction()
        UserAction->>Component: UiStore.requestUserAction()
        Component-->>UserAction: User provides 2FA code
        UserAction-->>Store: FinishUserActionFields
        Store->>Backend: getNewAccounts(accessId, userActionFields)
        Backend->>API: POST /api/accesses/fetch/accounts + userActionFields
    end
    
    API-->>Backend: { accounts, newTransactions }
    Backend-->>Store: SyncResult
    Store-->>Component: Updated state
```

Sources: [client/store/banks.ts:569-610](), [client/store/banks.ts:208-225](), [client/store/ui.ts:99-125]()

## Type System and Models

The frontend uses TypeScript models that mirror backend entities with validation and helper functions.

### Core Model Hierarchy

```mermaid
graph TD
    subgraph "Financial Models"
        BANK["Bank<br/>Static bank metadata"]
        ACCESS["Access<br/>Bank connection"]
        ACCOUNT["Account<br/>Bank account"]
        TRANSACTION["Transaction<br/>Financial transaction"]
    end
    
    subgraph "Configuration Models"
        CATEGORY["Category<br/>Transaction categorization"]
        BUDGET["Budget<br/>Monthly budget limits"]
        ALERT["Alert<br/>Notification rules"]
        RULE["Rule<br/>Transaction automation"]
        SETTING["Setting<br/>Application config"]
    end
    
    subgraph "Helper Types"
        PARTIAL_TRANSACTION["PartialTransaction<br/>Transaction creation"]
        CUSTOM_FIELD["AccessCustomField<br/>Bank-specific fields"]
        SEARCH_FIELDS["SearchFields<br/>Transaction filtering"]
    end
    
    BANK --> ACCESS
    ACCESS --> ACCOUNT
    ACCOUNT --> TRANSACTION
    TRANSACTION --> CATEGORY
    ACCOUNT --> BUDGET
    ACCOUNT --> ALERT
    TRANSACTION --> RULE
    
    TRANSACTION --> PARTIAL_TRANSACTION
    ACCESS --> CUSTOM_FIELD
```

Each model includes validation functions (`createValidX`, `assertValidX`) and helper methods for data transformation.

Sources: [client/models.ts:164-197](), [client/models.ts:252-303](), [client/models.ts:349-380](), [client/models.ts:407-416]()

## Internationalization and Theming

The frontend supports multiple languages and themes through a global translation system and CSS theming.

### Translation System

The `translate` function (`$t`) provides localized strings throughout the application:

```javascript
// Usage examples from the codebase
$t('client.budget.category')           // "Category"
$t('client.budget.threshold_help')     // Help text for thresholds
$t('client.general.network_error')     // Network error message
```

Theme switching is handled through CSS classes and CSS custom properties, with themes cached for performance.

Sources: [client/helpers/index.ts:302-314](), [client/helpers/index.ts:224-285](), [client/store/ui.ts:40-51]()

---

