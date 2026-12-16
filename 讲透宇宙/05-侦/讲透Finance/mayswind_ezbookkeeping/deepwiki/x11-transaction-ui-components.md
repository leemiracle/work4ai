<!-- source: DeepWiki mcp.deepwiki.com · repo mayswind/ezbookkeeping · extra page Transaction UI Components · fetched 2026-11-12 -->

# Transaction UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/stores/transaction.ts](src/stores/transaction.ts)
- [src/views/base/transactions/TransactionEditPageBase.ts](src/views/base/transactions/TransactionEditPageBase.ts)
- [src/views/base/transactions/TransactionListPageBase.ts](src/views/base/transactions/TransactionListPageBase.ts)
- [src/views/desktop/transactions/ListPage.vue](src/views/desktop/transactions/ListPage.vue)
- [src/views/desktop/transactions/import/dialogs/BatchCreateDialog.vue](src/views/desktop/transactions/import/dialogs/BatchCreateDialog.vue)
- [src/views/desktop/transactions/import/dialogs/BatchReplaceDialog.vue](src/views/desktop/transactions/import/dialogs/BatchReplaceDialog.vue)
- [src/views/desktop/transactions/list/dialogs/EditDialog.vue](src/views/desktop/transactions/list/dialogs/EditDialog.vue)
- [src/views/mobile/settings/TextSizeSettingsPage.vue](src/views/mobile/settings/TextSizeSettingsPage.vue)
- [src/views/mobile/transactions/EditPage.vue](src/views/mobile/transactions/EditPage.vue)
- [src/views/mobile/transactions/ListPage.vue](src/views/mobile/transactions/ListPage.vue)

</details>



This document describes the Vue 3 UI components used for displaying and editing transactions in ezBookkeeping. These components implement the transaction management user interface for both desktop (Vuetify) and mobile (Framework7) platforms, sharing core business logic through composition functions.

For backend transaction processing, see [Transaction Service Layer](3.1.1). For transaction filtering and search functionality, see [Transaction Filtering and Search](3.1.3). For transaction data models and stores, see [State Management with Pinia](2.4).

---

## Component Architecture Overview

The transaction UI follows a dual-platform architecture pattern where desktop and mobile components share business logic through composition functions while maintaining platform-specific rendering implementations.

Title: "Transaction UI Component Hierarchy"
```mermaid
graph TB
    subgraph "Desktop_Vuetify"
        DesktopList["ListPage.vue"] -->|UI| DesktopListComponent["src/views/desktop/transactions/ListPage.vue"]
        DesktopEdit["EditDialog.vue"] -->|UI| DesktopEditComponent["src/views/desktop/transactions/list/dialogs/EditDialog.vue"]
    end

    subgraph "Mobile_Framework7"
        MobileList["ListPage.vue"] -->|UI| MobileListComponent["src/views/mobile/transactions/ListPage.vue"]
        MobileEdit["EditPage.vue"] -->|UI| MobileEditComponent["src/views/mobile/transactions/EditPage.vue"]
    end

    subgraph "Shared_Composables"
        ListBase["useTransactionListPageBase"] -->|Composition Logic| ListBaseFile["src/views/base/transactions/TransactionListPageBase.ts"]
        EditBase["useTransactionEditPageBase"] -->|Composition Logic| EditBaseFile["src/views/base/transactions/TransactionEditPageBase.ts"]
    end

    subgraph "Pinia_Stores"
        TransactionStore["useTransactionsStore"] -->|State Management| TransactionStoreFile["src/stores/transaction.ts"]
        AccountStore["useAccountsStore"]
        CategoryStore["useTransactionCategoriesStore"]
        TagStore["useTransactionTagsStore"]
        ExchangeStore["useExchangeRatesStore"]
    end

    DesktopList --> ListBase
    MobileList --> ListBase
    DesktopEdit --> EditBase
    MobileEdit --> EditBase

    ListBase --> TransactionStore
    ListBase --> AccountStore
    ListBase --> CategoryStore

    EditBase --> TransactionStore
    EditBase --> AccountStore
    EditBase --> CategoryStore
    EditBase --> TagStore
    EditBase --> ExchangeStore
```
Sources: [src/views/desktop/transactions/ListPage.vue:1-50](), [src/views/desktop/transactions/list/dialogs/EditDialog.vue:1-82](), [src/views/mobile/transactions/EditPage.vue:1-100](), [src/views/mobile/transactions/ListPage.vue:1-70](), [src/views/base/transactions/TransactionEditPageBase.ts:76-94]()

---

## Transaction List Components

### Desktop List Page (`ListPage.vue`)

The desktop transaction list UI is implemented in `src/views/desktop/transactions/ListPage.vue` using Vuetify components. It provides comprehensive transaction browsing with filtering, pagination control, and different view modes including list, calendar, and gallery.

#### Key Features

| Feature | Description | Reference Location |
|---|---|---|
| Navigation Drawer | Filters for transaction type, dates, accounts | [src/views/desktop/transactions/ListPage.vue:4-48]() |
| Transaction Types | Select from All, Modify Balance, Income, Expense, Transfer | [src/views/desktop/transactions/ListPage.vue:15-29]() |
| Pagination Control | Select transactions per page | [src/views/desktop/transactions/ListPage.vue:31-40]() |
| Recent Date Filters | Quick links for recent month date ranges | [src/views/desktop/transactions/ListPage.vue:41-47]() |
| View Modes | Tabs for List, Calendar, and Gallery views | [src/views/desktop/transactions/ListPage.vue:51-60]() |
| AI Recognition | Buttons for AI Clipboard Text and Image Recognition | [src/views/desktop/transactions/ListPage.vue:60-71]() |
| Import/Export | Transaction data import and export menus | [src/views/desktop/transactions/ListPage.vue:80-113]() |
| Add Transaction | Add transactions via UI or templates | [src/views/desktop/transactions/ListPage.vue:56-79]() |

#### Component Structure

Title: "Desktop List Page Structure"
```mermaid
graph LR
    ListPage["src/views/desktop/transactions/ListPage.vue"] --> Nav["Navigation Drawer (Filters)"]
    ListPage --> Window["v-window (Main View Container)"]
    ListPage --> EditDialog["src/views/desktop/transactions/list/dialogs/EditDialog.vue"]
    
    Nav --> TypeFilter["Transaction Type Select (v-select)"]
    Nav --> PageSize["Transactions Per Page Select (v-select)"]
    Nav --> DateTabs["Recent Month Date Range Links (v-tabs)"]

    Window --> ListTab["v-window-item: List View"]
    Window --> CalendarTab["v-window-item: Calendar View"]
    CalendarTab --> CalendarComp["TransactionCalendar.vue"]
    Window --> GalleryTab["v-window-item: Gallery View"]
```
Sources: [src/views/desktop/transactions/ListPage.vue:1-104]()

---

### Mobile List Page (`ListPage.vue`)

The mobile transaction list UI is implemented in `src/views/mobile/transactions/ListPage.vue` using Framework7. It supports pull-to-refresh, infinite scroll for pagination, and uses bottom toolbar and popover menus for filtering.

#### UI Features and Differences to Desktop

| Aspect | Desktop | Mobile |
|---|---|---|
| Navigation | Left sidebar drawer | Bottom toolbar with popover menus |
| Filtering | Select dropdowns and tabs | Popover menus for date, category, account, and more |
| Pagination | Fixed page size | Infinite scrolling with preloader |
| Interaction | Click-based selection | Pull-to-refresh and touch-based infinite scroll |
| Calendar View | Calendar tab with detailed daily totals | Calendar view in list with segmented navigation |

Example key mobile UI usage:
- Header navbar with popover menus for page type and filter options [src/views/mobile/transactions/ListPage.vue:10-21]()
- Bottom toolbar allowing date navigation and filter popovers [src/views/mobile/transactions/ListPage.vue:51-70]()
- Transaction calendar with daily total amounts shown [src/views/mobile/transactions/ListPage.vue:72-82]()

Sources: [src/views/mobile/transactions/ListPage.vue:1-106]()

---

## Transaction Edit Components

### Desktop Edit Dialog (`EditDialog.vue`)

The desktop transaction editor is a modal dialog implemented with `v-dialog` in `src/views/desktop/transactions/list/dialogs/EditDialog.vue`. It supports editing all four transaction types: Expense, Income, Transfer, and Modify Balance.

#### Dialog Layout and Features

Title: "Desktop Edit Dialog Layout"
```mermaid
graph TB
    Dialog["src/views/desktop/transactions/list/dialogs/EditDialog.vue"]
    
    Dialog --> Header["Dialog Title and Toolbar"]
    Header --> Title["Dialog Title Slot"]
    Header --> AIButton["AI Clipboard/Image Recognition Buttons"]
    Header --> ActionMenu["More Actions Menu"]

    Dialog --> NavigationTabs["Transaction Type Tabs (Expense, Income, Transfer, Modify Balance)"]
    Dialog --> DetailTabs["Information Tabs (Basic Info, Map, Pictures)"]

    Dialog --> Content["Transaction Form Content"]
    Content --> AmountInput["AmountInput Component"]
    Content --> CategorySelect["TwoColumnSelect for Categories"]
    Content --> AccountSelect["TwoColumnSelect for Accounts"]
```
Sources: [src/views/desktop/transactions/list/dialogs/EditDialog.vue:1-89]()

Key actions like swapping accounts/amounts, hiding/showing amount, and toggling map location are managed inside the menu in the toolbar [src/views/desktop/transactions/list/dialogs/EditDialog.vue:25-66]().

---

### Mobile Edit Page (`EditPage.vue`)

The mobile transaction editor in `src/views/mobile/transactions/EditPage.vue` uses a full page layout with a top navbar and utilizes multiple bottom sheets for input fields, providing a native-like experience with Framework7.

#### Specialized Input Sheets and Components

| Input Field | Mobile Sheet/Component | File Path |
|---|---|---|
| Amount Input | `NumberPadSheet` | [src/views/mobile/transactions/EditPage.vue:76-81]() |
| Category / Account | `TwoColumnListItemSelectionSheet` | [src/components/mobile/TwoColumnListItemSelectionSheet.vue:1-73]() |
| Tags | `TransactionTagSelectionSheet` | [src/components/mobile/TransactionTagSelectionSheet.vue:1-96]() |
| Color Selection | `ColorSelectionSheet` | [src/components/mobile/ColorSelectionSheet.vue:1-35]() |

These sheets support searching, selecting, adding new tags, and display in a bottom-slide fashion for compact UX on mobile devices.

Multiple tabs allow transaction type selection, basic info editing, and additional info like map and pictures [src/views/mobile/transactions/EditPage.vue:12-27]().

Sources: [src/views/mobile/transactions/EditPage.vue:1-86]()

---

## Specialized Input Components

### Desktop Amount Input (`AmountInput.vue`)

The `AmountInput.vue` component provides a rich text field for entering transaction amounts with features:
- Supports localized numeral systems and decimal separators based on user locale.
- Includes a formula mode where the user can enter simple mathematical expressions evaluated to an amount.
- Enforces minimum and maximum transaction amount limits (`TRANSACTION_MIN_AMOUNT` and `TRANSACTION_MAX_AMOUNT`) [src/stores/transaction.ts:21-21]().
- Shows currency prepend and append labels dynamically.

Sources: [src/stores/transaction.ts:21-21]()

---

### Mobile Number Pad (`NumberPadSheet.vue`)

The `NumberPadSheet.vue` provides a customized numeric keypad as a bottom sheet for amount entry on mobile. Features:
- Buttons for digits 0 through 9, decimal separator, basic operators (+, −, ×).
- Supports paste action from clipboard via context menu.
- Supports arithmetic operations with internal calculation logic.
- Adapts to current currency's decimal support.
- Confirms input to propagate value back to parent components.

Title: "Mobile Number Input Logic"
```mermaid
sequenceDiagram
    participant User
    participant Pad["NumberPadSheet.vue"]
    participant Logic["Localization & Evaluation"]

    User->>Pad: "Tap digits/operators"
    Pad->>Logic: "Get localized digits & decimal separator"
    Logic-->>Pad: "Provide localized symbols"
    Pad->>Pad: "Evaluate formula when needed"
    User->>Pad: "Confirm input"
    Pad->>User: "Emit update:modelValue with parsed amount"
```
Sources: [src/views/mobile/transactions/EditPage.vue:76-81]()

---

## Shared Composition Logic

### `useTransactionEditPageBase()`

This composition function (in `src/views/base/transactions/TransactionEditPageBase.ts`) governs the shared business logic for transaction editing on both desktop and mobile platforms.

Key responsibilities:
- Manages reactive states: `loading`, `submitting`, `recognizing`, and `uploadingPicture` [src/views/base/transactions/TransactionEditPageBase.ts:105-109]().
- Holds the core `transaction` model and provides computed properties to access and manipulate it [src/views/base/transactions/TransactionEditPageBase.ts:113-142]().
- Provides utilities for dealing with geographic location data and map interactions [src/views/base/transactions/TransactionEditPageBase.ts:97-97]().
- Interfaces with Pinia stores for accounts, categories, tags, and exchange rates to supply UI data [src/views/base/transactions/TransactionEditPageBase.ts:89-95]().
- Supports AI-assisted recognition by integrating clipboard text and image recognition features [src/views/base/transactions/TransactionEditPageBase.ts:106-106]().

Sources: [src/views/base/transactions/TransactionEditPageBase.ts:77-142]()

---

### `useTransactionListPageBase()`

Located in `src/views/base/transactions/TransactionListPageBase.ts`, this composition function manages the transaction listing logic for desktop and mobile.

Responsibilities include:
- Handling current page type (list, calendar, gallery) via reactive state [src/views/base/transactions/TransactionListPageBase.ts:112-112]().
- Managing filters: date ranges, categories, accounts, tags, amount, and keyword [src/views/base/transactions/TransactionListPageBase.ts:113-116]().
- Providing computed properties to resolve available accounts, categories, and tags for filter UI [src/views/base/transactions/TransactionListPageBase.ts:128-148]().
- Supporting pagination logic and loading states [src/views/base/transactions/TransactionListPageBase.ts:113-113]().
- Exposing formatted localized strings for date ranges, amounts, and transaction types [src/views/base/transactions/TransactionListPageBase.ts:91-102]().
- Interfacing with the `useTransactionsStore` Pinia store for data retrieval and updates [src/views/base/transactions/TransactionListPageBase.ts:109-110]().

Title: "Transaction List State Flow to Code Entities"
```mermaid
flowchart TD
    subgraph "UI Code Entities"
        DesktopListPage["src/views/desktop/transactions/ListPage.vue"]
        MobileListPage["src/views/mobile/transactions/ListPage.vue"]
    end

    subgraph "Composition Layer"
        ListPageBase["useTransactionListPageBase() <br> src/views/base/transactions/TransactionListPageBase.ts"]
    end

    subgraph "Store Layer"
        TransactionsStore["useTransactionsStore() <br> src/stores/transaction.ts"]
    end

    subgraph "Backend API"
        ApiEndpoint["/api/transactions"]
    end

    DesktopListPage -->|calls filter/pagination| ListPageBase
    MobileListPage -->|calls filter/pagination| ListPageBase
    ListPageBase -->|updates transactionsFilter| TransactionsStore
    TransactionsStore -->|fetchTransactions()| ApiEndpoint
    ApiEndpoint -->|TransactionPageWrapper| TransactionsStore
    TransactionsStore -->|reactively binds data| ListPageBase
```
Sources: [src/views/base/transactions/TransactionListPageBase.ts:90-148](), [src/stores/transaction.ts:121-146]()

---

### Transaction Calendar Component (`TransactionCalendar.vue`)

The `TransactionCalendar.vue` component is a reusable Vue component that displays a calendar with daily transaction summaries. It is used in both desktop and mobile list pages, as well as in overview widgets.

#### Key Features
- **Daily Total Amounts**: Displays income and expense totals for each day.
- **Alternate Dates**: Can show alternate calendar dates if configured.
- **Customizable Display**: Options to show/hide amounts, income, expense, and alternate dates.
- **Read-only Mode**: Can be set to read-only, preventing date selection.
- **Dark Mode Support**: Adapts its appearance based on the dark mode setting.
- **Localization**: Weekday names and date formatting are localized based on user preferences.
- **Styling**: Desktop styles are defined in `src/styles/desktop/components/_transaction-calendar.scss` and mobile styles in `src/styles/mobile/components/_transaction-calendar.scss`.

Sources: [src/views/mobile/transactions/ListPage.vue:72-82]()

---

# Summary

The transaction UI components form a robust, flexible system enabling smooth management of transaction data on desktop and mobile devices. Utilizing Vue 3, Pinia stores, and platform-specific UI frameworks, ezBookkeeping achieves feature parity with optimized UX on both platforms. Shared composition functions enable centralized business logic with consistent behavior across the UI variants.

Key file references:

| Component/Logic | Path |
|---|---|
| Desktop Transaction List | [src/views/desktop/transactions/ListPage.vue:1-104]() |
| Mobile Transaction List | [src/views/mobile/transactions/ListPage.vue:1-106]() |
| Desktop Transaction Edit Dialog | [src/views/desktop/transactions/list/dialogs/EditDialog.vue:1-89]() |
| Mobile Transaction Edit Page | [src/views/mobile/transactions/EditPage.vue:1-86]() |
| Mobile Number Pad Input Component | [src/views/mobile/transactions/EditPage.vue:76-81]() |
| Shared Transaction List Logic | [src/views/base/transactions/TransactionListPageBase.ts:51-148]() |
| Shared Transaction Edit Logic | [src/views/base/transactions/TransactionEditPageBase.ts:76-141]() |
| Transaction Calendar Component | [src/components/common/TransactionCalendar.vue:1-140]() |

Sources: [src/views/desktop/transactions/ListPage.vue:1-104](), [src/views/desktop/transactions/list/dialogs/EditDialog.vue:1-89](), [src/views/mobile/transactions/ListPage.vue:1-106](), [src/views/mobile/transactions/EditPage.vue:1-86](), [src/views/base/transactions/TransactionListPageBase.ts:51-148](), [src/views/base/transactions/TransactionEditPageBase.ts:76-141]()

---

