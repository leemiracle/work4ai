<!-- source: DeepWiki mcp.deepwiki.com · repo TNT-Likely/BeeCount · page 5 User Interface · fetched 2026-11-12 -->

# User Interface Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/app.dart](lib/app.dart)
- [lib/pages/account/account_detail_page.dart](lib/pages/account/account_detail_page.dart)
- [lib/pages/account/accounts_page.dart](lib/pages/account/accounts_page.dart)
- [lib/pages/calendar/calendar_page.dart](lib/pages/calendar/calendar_page.dart)
- [lib/pages/tag/tag_detail_page.dart](lib/pages/tag/tag_detail_page.dart)
- [lib/pages/transaction/category_detail_page.dart](lib/pages/transaction/category_detail_page.dart)
- [lib/utils/lru_cache.dart](lib/utils/lru_cache.dart)
- [lib/widgets/biz/account_selector.dart](lib/widgets/biz/account_selector.dart)
- [lib/widgets/biz/amount_editor_sheet.dart](lib/widgets/biz/amount_editor_sheet.dart)
- [lib/widgets/biz/amount_text.dart](lib/widgets/biz/amount_text.dart)
- [lib/widgets/biz/note_picker_dialog.dart](lib/widgets/biz/note_picker_dialog.dart)
- [lib/widgets/biz/transaction_list.dart](lib/widgets/biz/transaction_list.dart)
- [lib/widgets/biz/transaction_list_item.dart](lib/widgets/biz/transaction_list_item.dart)

</details>



## Purpose and Scope

This document describes BeeCount's Flutter-based user interface architecture, covering the tab navigation structure, page implementations, state management integration, and reusable UI components. The UI layer follows Flutter's reactive programming model, leveraging Riverpod for state management and Material Design for visual consistency.

For details on state management providers and data flows, see [Data Layer and State Management](#4). For internationalization of UI text, see [Internationalization System](#2). For native platform integration (notifications, updates), see [Native Platform Integration](#6).

---

## Application-Level Tab Navigation

The application uses a bottom tab navigation structure with four primary tabs, controlled by the `bottomTabIndexProvider` state.

```mermaid
graph TB
    subgraph "App Shell - main.dart"
        MainApp["MyApp Widget"]
        TabScaffold["Scaffold with BottomNavigationBar"]
        TabController["bottomTabIndexProvider<br/>StateProvider<int>"]
    end
    
    subgraph "Tab Pages"
        Tab0["Tab 0: HomePage<br/>Transaction List<br/>Monthly Summary"]
        Tab1["Tab 1: AnalyticsPage<br/>Charts & Statistics<br/>Category Rankings"]
        Tab2["Tab 2: LedgersPage<br/>Account Books<br/>Account Management"]
        Tab3["Tab 3: MinePage<br/>Settings Hub<br/>Cloud Sync<br/>Import/Export"]
    end
    
    subgraph "Navigation State"
        BottomNav["BottomNavigationBar<br/>4 items"]
        IndexedStack["IndexedStack<br/>Keeps page state"]
    end
    
    MainApp --> TabScaffold
    TabScaffold --> BottomNav
    TabScaffold --> IndexedStack
    BottomNav --> TabController
    TabController --> IndexedStack
    
    IndexedStack --> Tab0
    IndexedStack --> Tab1
    IndexedStack --> Tab2
    IndexedStack --> Tab3
    
    Tab0 -.->|read/watch| TabController
    Tab1 -.->|read/watch| TabController
    Tab2 -.->|read/watch| TabController
    Tab3 -.->|read/watch| TabController
```

**Tab Navigation Implementation:**

| Tab Index | Page | Purpose | Key Features |
|-----------|------|---------|--------------|
| 0 | `HomePage` | Transaction list with date grouping | Month navigation, hide amounts toggle, search access |
| 1 | `AnalyticsPage` | Charts and statistics | Time scope selection, type cycling, category rankings |
| 2 | `LedgersPage` | Account book management | Ledger switching, account CRUD |
| 3 | `MinePage` | Settings and utilities | Cloud sync, import/export, personalization |

The `IndexedStack` widget preserves the state of all tabs, preventing re-initialization when switching between tabs. The `bottomTabIndexProvider` [lib/providers/ui_state_providers.dart:11]() controls which tab is visible.

**Sources:** [lib/providers/ui_state_providers.dart:10-11]()

---

## HomePage Architecture

The `HomePage` is the primary view for browsing transactions, implementing sophisticated month navigation and scroll synchronization using `FlutterListView`.

```mermaid
graph TB
    subgraph "HomePage State"
        HomePageWidget["HomePage<br/>ConsumerStatefulWidget"]
        State["_HomePageState"]
        ListKey["_transactionListKey<br/>GlobalKey"]
        ListController["FlutterListViewController<br/>_listController"]
        VisibleHeaders["_visibleHeaders<br/>Set<String>"]
        IsJumping["_isJumping bool<br/>prevent concurrent jumps"]
    end
    
    subgraph "UI Components"
        Header["PrimaryHeader<br/>Month Display<br/>Summary Stats"]
        HideButton["Hide Amounts Toggle<br/>IconButton"]
        SearchButton["Search Button<br/>Navigate to SearchPage"]
        MonthSelector["Month InkWell<br/>WheelDatePicker"]
        Summary["_HeaderCenterSummary<br/>Income/Expense/Balance"]
        ListArea["TransactionList<br/>FlutterListView"]
    end
    
    subgraph "Data Providers"
        SelectedMonth["selectedMonthProvider<br/>DateTime"]
        HideAmounts["hideAmountsProvider<br/>bool"]
        CachedData["cachedTransactionsWithCategoryProvider<br/>List or null"]
        TxStream["transactionsWithCategoryAll<br/>Stream from repo"]
        MonthlyTotals["monthlyTotalsProvider<br/>(income, expense)"]
    end
    
    subgraph "Navigation Features"
        ScrollTop["homeScrollToTopProvider<br/>trigger int"]
        JumpToMonth["jumpToMonth method<br/>FlutterListView precision"]
        VisibilityTracking["VisibilityDetector<br/>onDateVisibilityChanged"]
        MonthUpdate["_updateCurrentMonth<br/>debounced 100ms"]
    end
    
    HomePageWidget --> State
    State --> ListKey
    State --> ListController
    State --> VisibleHeaders
    State --> IsJumping
    
    State --> Header
    Header --> HideButton
    Header --> SearchButton
    Header --> MonthSelector
    Header --> Summary
    
    State --> ListArea
    ListArea --> ListKey
    ListArea --> ListController
    
    State -.->|watch| SelectedMonth
    State -.->|watch| HideAmounts
    State -.->|watch| CachedData
    State -.->|watch| TxStream
    Summary -.->|watch| MonthlyTotals
    Summary -.->|watch| SelectedMonth
    
    MonthSelector -->|user selects| SelectedMonth
    MonthSelector -->|triggers| JumpToMonth
    
    ListArea -->|emits| VisibilityTracking
    VisibilityTracking -->|updates| VisibleHeaders
    VisibleHeaders -->|debounced| MonthUpdate
    MonthUpdate -->|updates| SelectedMonth
    
    ScrollTop -.->|listen| State
    ScrollTop -->|triggers| JumpToMonth
```

### Key HomePage Features

**1. Month Navigation and Scroll Synchronization**

The HomePage implements bidirectional synchronization between the selected month provider and visible date headers:

- **User-initiated jumps:** When the user taps the month selector [lib/pages/home_page.dart:117-133](), `WheelDatePicker` displays, and the selected month updates `selectedMonthProvider`, which triggers `jumpToMonth()` [lib/pages/home_page.dart:46-66]() to scroll the list.

- **Scroll-driven updates:** As the user scrolls, `VisibilityDetector` widgets around date headers [lib/widgets/biz/transaction_list.dart:183-192]() report visibility changes. The HomePage tracks visible headers in `_visibleHeaders` set [lib/pages/home_page.dart:30](), and a debounced timer [lib/pages/home_page.dart:80-83]() updates `selectedMonthProvider` to reflect the topmost visible month [lib/pages/home_page.dart:86-112]().

- **Jump prevention:** The `_isJumping` flag [lib/pages/home_page.dart:26]() prevents scroll-driven updates during programmatic jumps, avoiding feedback loops.

**2. Data Loading Strategy**

The HomePage uses a two-phase data loading approach:

```
StreamBuilder                     cachedTransactionsWithCategoryProvider
    ↓                                           ↓
transactionsWithCategoryAll              (preloaded during splash)
    ↓                                           ↓
snapshot.hasData?  → Yes → use snapshot.data
                   → No  → use cachedData
```

This strategy eliminates loading spinners on app launch. The `appSplashInitProvider` [lib/providers/ui_state_providers.dart:98-160]() preloads transaction data during the splash screen [lib/providers/ui_state_providers.dart:136-139](), storing it in `cachedTransactionsWithCategoryProvider`. The HomePage uses cached data until the stream emits [lib/pages/home_page.dart:297]().

**3. Header Components**

The `PrimaryHeader` [lib/pages/home_page.dart:158-289]() contains:
- Hide amounts toggle (top-left) [lib/pages/home_page.dart:168-181]()
- App title with BeeIcon (center) [lib/pages/home_page.dart:183-203]()
- Search button (top-right) [lib/pages/home_page.dart:206-220]()
- Month selector with year/month display [lib/pages/home_page.dart:228-276]()
- Monthly summary stats (`_HeaderCenterSummary`) [lib/pages/home_page.dart:283]()

The `_HeaderCenterSummary` [lib/pages/home_page.dart:321-368]() displays income, expense, and balance for the selected month, using cached totals from `lastMonthlyTotalsProvider` [lib/pages/home_page.dart:332]() for instant display.

**Sources:** [lib/pages/home_page.dart:17-369](), [lib/widgets/biz/transaction_list.dart:18-280](), [lib/providers/ui_state_providers.dart:94-161]()

---

## TransactionList Component

The `TransactionList` is a highly reusable widget for displaying grouped transactions, used by both HomePage and SearchPage.

```mermaid
graph TB
    subgraph "TransactionList Widget"
        Widget["TransactionList<br/>ConsumerStatefulWidget"]
        State["TransactionListState"]
        Controller["FlutterListViewController<br/>_controller"]
    end
    
    subgraph "Props/Configuration"
        TxProp["transactions prop<br/>List<(Transaction, Category?)>"]
        HideProp["hideAmounts prop<br/>bool"]
        VisibilityProp["enableVisibilityTracking prop<br/>bool"]
        CallbackProp["onDateVisibilityChanged prop<br/>Function?"]
        EmptyProp["emptyWidget prop<br/>Widget?"]
        ControllerProp["controller prop<br/>FlutterListViewController?"]
    end
    
    subgraph "Internal Data Structures"
        FlatItems["_flatItems<br/>List<dynamic><br/>mixed headers & transactions"]
        DateIndexMap["_dateIndexMap<br/>Map<String, int><br/>date → list index"]
    end
    
    subgraph "Public Methods"
        JumpToTop["jumpToTop()<br/>scrolls to index 0"]
        JumpToMonth["jumpToMonth(DateTime)<br/>finds month in _dateIndexMap<br/>returns bool"]
    end
    
    subgraph "Rendering Logic"
        BuildFlatItems["_buildFlatItems()<br/>groups by date<br/>sorts descending<br/>flattens to list"]
        FlutterListView["FlutterListView<br/>with FlutterListViewDelegate"]
        ItemBuilder["delegate builder<br/>renders header or transaction"]
    end
    
    subgraph "Item Types"
        Header["('header', dateKey, list)<br/>DaySectionHeader<br/>VisibilityDetector?"]
        TxItem["('transaction', item, allInDay)<br/>Dismissible<br/>TransactionListItem"]
    end
    
    Widget --> State
    State --> Controller
    
    Widget --> TxProp
    Widget --> HideProp
    Widget --> VisibilityProp
    Widget --> CallbackProp
    Widget --> EmptyProp
    Widget --> ControllerProp
    
    State --> FlatItems
    State --> DateIndexMap
    State --> JumpToTop
    State --> JumpToMonth
    
    State --> BuildFlatItems
    BuildFlatItems --> FlatItems
    BuildFlatItems --> DateIndexMap
    
    State --> FlutterListView
    FlutterListView --> Controller
    FlutterListView --> ItemBuilder
    
    ItemBuilder --> Header
    ItemBuilder --> TxItem
    
    Header -.->|if enableVisibilityTracking| CallbackProp
    TxItem --> TransactionListItem["TransactionListItem widget<br/>icon, title, amount"]
    TxItem --> Dismissible["Dismissible<br/>swipe to delete"]
```

### TransactionList Implementation Details

**Data Transformation Pipeline:**

1. **Grouping:** Raw transactions are grouped by date using `DateFormat('yyyy-MM-dd')` [lib/widgets/biz/transaction_list.dart:107-113]()
2. **Sorting:** Date keys are sorted in descending order (newest first) [lib/widgets/biz/transaction_list.dart:114]()
3. **Flattening:** For each date, the list adds a header tuple followed by transaction tuples [lib/widgets/biz/transaction_list.dart:120-130]()
4. **Index Mapping:** `_dateIndexMap` stores the flat list index for each date, enabling O(1) jump-to-date [lib/widgets/biz/transaction_list.dart:56]()

**Item Rendering:**

Each item in `_flatItems` is a tuple with structure:
- Headers: `('header', dateKey, transactionsList)` [lib/widgets/biz/transaction_list.dart:125]()
- Transactions: `('transaction', transactionItem, allTransactionsInDay)` [lib/widgets/biz/transaction_list.dart:128]()

The delegate builder [lib/widgets/biz/transaction_list.dart:150-277]() switches on the tuple's first element to render either a `DaySectionHeader` or `TransactionListItem` wrapped in `Dismissible`.

**Visibility Tracking (Optional):**

When `enableVisibilityTracking` is true [lib/widgets/biz/transaction_list.dart:28](), each date header is wrapped in a `VisibilityDetector` [lib/widgets/biz/transaction_list.dart:184-192](). This is used by HomePage to update the selected month as the user scrolls. SearchPage disables this feature [lib/pages/search_page.dart:331]().

**Dismissible Swipe-to-Delete:**

Each transaction item is wrapped in `Dismissible` [lib/widgets/biz/transaction_list.dart:206-273]() with:
- Confirmation dialog [lib/widgets/biz/transaction_list.dart:216-221]()
- Database deletion [lib/widgets/biz/transaction_list.dart:224-227]()
- Provider invalidation [lib/widgets/biz/transaction_list.dart:231-232]()
- Cloud sync trigger [lib/widgets/biz/transaction_list.dart:233]()

**Sources:** [lib/widgets/biz/transaction_list.dart:18-280]()

---

## MinePage - Settings and Utilities Hub

The `MinePage` serves as the central hub for application settings, cloud synchronization, data import/export, and utility functions.

```mermaid
graph TB
    subgraph "MinePage Structure"
        MinePage["MinePage<br/>ConsumerWidget"]
        Header["PrimaryHeader<br/>BeeIcon + Stats Dashboard"]
        ScrollView["ListView with sections"]
    end
    
    subgraph "Header Stats Dashboard"
        DaysCount["Days Count<br/>mineDaysCount"]
        TxCount["Total Records<br/>mineTotalRecords"]
        Balance["Current Balance<br/>mineCurrentBalance"]
        StatsProviders["countsForLedgerProvider<br/>currentBalanceProvider"]
    end
    
    subgraph "Cloud Sync Section"
        ServiceTile["Cloud Service Tile<br/>Default/Custom/WebDAV"]
        SyncStatus["Sync Status Tile<br/>SyncDiff display"]
        Upload["Upload Button<br/>manual trigger"]
        Download["Download Button<br/>manual restore"]
        LoginLogout["Login/Logout Tile<br/>Navigate to LoginPage"]
        AutoSync["Auto Sync Switch<br/>SwitchListTile"]
        FirstUpload["First Full Upload Tile<br/>conditional display"]
    end
    
    subgraph "Import/Export Section"
        Import["Import Tile<br/>Navigate to ImportPage"]
        Export["Export Tile<br/>Navigate to ExportPage"]
        ImportProgress["Import Progress Display<br/>importProgressProvider"]
    end
    
    subgraph "Personalization Section"
        CategoryMgmt["Category Management"]
        CategoryMigration["Category Migration"]
        RecurringTx["Recurring Transactions"]
        Reminders["Reminder Settings"]
        Personalize["Personalize Tile<br/>Theme, colors, header style"]
    end
    
    subgraph "System Sections"
        DisplayScale["Display Scale Settings<br/>FontSettingsPage"]
        Language["Language Settings<br/>LanguageSettingsPage"]
        About["About & Version<br/>GitHub link"]
        CheckUpdate["Check Update<br/>UpdateService"]
        SupportProject["Support Project<br/>Donations"]
    end
    
    subgraph "State Dependencies"
        AuthService["authServiceProvider"]
        SyncService["syncServiceProvider"]
        SyncStatusProv["syncStatusProvider(ledgerId)"]
        CloudConfig["activeCloudConfigProvider"]
        AutoSyncProv["autoSyncValueProvider"]
    end
    
    MinePage --> Header
    MinePage --> ScrollView
    
    Header --> DaysCount
    Header --> TxCount
    Header --> Balance
    DaysCount -.-> StatsProviders
    TxCount -.-> StatsProviders
    Balance -.-> StatsProviders
    
    ScrollView --> CloudSyncSec["SectionCard: Cloud Sync"]
    CloudSyncSec --> ServiceTile
    CloudSyncSec --> FirstUpload
    CloudSyncSec --> SyncStatus
    CloudSyncSec --> Upload
    CloudSyncSec --> Download
    CloudSyncSec --> LoginLogout
    CloudSyncSec --> AutoSync
    
    ScrollView --> ImportExportSec["SectionCard: Import/Export"]
    ImportExportSec --> Import
    ImportExportSec --> ImportProgress
    ImportExportSec --> Export
    
    ScrollView --> PersonalSec["SectionCard: Personalization"]
    PersonalSec --> CategoryMgmt
    PersonalSec --> CategoryMigration
    PersonalSec --> RecurringTx
    PersonalSec --> Reminders
    PersonalSec --> Personalize
    
    ScrollView --> SystemSec["SectionCards: System"]
    SystemSec --> DisplayScale
    SystemSec --> Language
    SystemSec --> About
    SystemSec --> CheckUpdate
    SystemSec --> SupportProject
    
    ServiceTile -.-> CloudConfig
    SyncStatus -.-> SyncStatusProv
    Upload -.-> SyncService
    Download -.-> SyncService
    LoginLogout -.-> AuthService
    AutoSync -.-> AutoSyncProv
```

### MinePage Key Features

**1. Statistics Dashboard**

The header displays three key metrics [lib/pages/mine_page.dart:117-169]():
- **Days Count:** Total days with transactions (`countsForLedgerProvider`)
- **Total Records:** Total transaction count
- **Current Balance:** Ledger balance with currency formatting

These use async providers with cached fallback (`countsAsync.asData?.value ?? 0`) for instant display.

**2. Cloud Sync Section**

The sync section [lib/pages/mine_page.dart:356-705]() implements a complex state machine:

| Sync Status | Icon | Description | Actions Available |
|-------------|------|-------------|------------------|
| `notLoggedIn` | `lock_outline` | User must authenticate | Login button enabled |
| `notConfigured` | `cloud_off_outlined` | No cloud service configured | Configure service |
| `noRemote` | `cloud_queue_outlined` | No cloud backup exists | Upload enabled |
| `inSync` | `verified_outlined` | Local and cloud match | Upload/Download disabled |
| `localNewer` | `upload_outlined` | Local has newer data | Upload enabled |
| `cloudNewer` | `download_outlined` | Cloud has newer data | Download enabled |
| `different` | `change_circle_outlined` | Fingerprints differ | Manual resolution |
| `error` | `error_outline` | Sync operation failed | Retry available |

**First Full Upload:** For custom Supabase or WebDAV services, a special tile appears [lib/pages/mine_page.dart:440-474]() until the first upload completes, controlled by `firstFullUploadPendingProvider`.

**Upload/Download Flow:** 
- Upload [lib/pages/mine_page.dart:558-594](): Calls `sync.uploadCurrentLedger()`, shows success dialog, refreshes fingerprint with exponential backoff (6 attempts, starting at 500ms)
- Download [lib/pages/mine_page.dart:619-635](): Calls `sync.downloadAndRestoreToCurrentLedger()`, displays result statistics (inserted/skipped/deleted)

**3. Import Progress Tracking**

The import section [lib/pages/mine_page.dart:707-758]() dynamically displays:
- **Normal state:** "Import" button
- **Running:** Progress bar with `(done/total, ok/fail)` statistics [lib/pages/mine_page.dart:725-735]()
- **Complete:** Success tile or failure summary [lib/pages/mine_page.dart:737-744]()

The `importProgressProvider` (not shown in files but referenced) tracks this state.

**4. Update Checking UI**

The update checking tile [lib/pages/mine_page.dart:791-863]() has three states:

- **Idle:** "Check Update" title
- **Loading:** "Detecting updates..." with spinner [lib/pages/mine_page.dart:802-810]()
- **Downloading:** Progress indicator with download status [lib/pages/mine_page.dart:811-823]()

The `checkUpdateLoadingProvider` and `updateProgressProvider` [lib/providers/ui_state_providers.dart:25-29]() control the display state.

**Sources:** [lib/pages/mine_page.dart:36-1346](), [lib/providers/ui_state_providers.dart:25-29]()

---

## SearchPage Architecture

The `SearchPage` provides full-text search across transactions with optional amount range filtering.

```mermaid
graph TB
    subgraph "SearchPage State"
        Widget["SearchPage<br/>ConsumerStatefulWidget"]
        State["_SearchPageState"]
        SearchCtrl["_searchController<br/>TextEditingController"]
        MinCtrl["_minAmountController"]
        MaxCtrl["_maxAmountController"]
    end
    
    subgraph "Search State Variables"
        Results["_searchResults<br/>List<(Transaction, Category?)>"]
        AllTx["_allTransactions<br/>full dataset"]
        IsSearching["_isSearching bool"]
        SearchText["_searchText string"]
        MinAmount["_minAmount double?"]
        MaxAmount["_maxAmount double?"]
        ShowFilter["_showAmountFilter bool"]
    end
    
    subgraph "UI Components"
        Header["PrimaryHeader<br/>Search Title"]
        SearchBox["TextField<br/>search icon, clear button"]
        AmountToggle["Amount Range Switch<br/>persisted to SharedPreferences"]
        MinInput["Min Amount TextField<br/>numberWithOptions"]
        MaxInput["Max Amount TextField<br/>numberWithOptions"]
        ResultsList["TransactionList<br/>enableVisibilityTracking: false"]
        EmptyStates["Empty State Displays"]
    end
    
    subgraph "Search Logic"
        OnTextChange["_onSearchChanged()<br/>debounced"]
        OnAmountChange["_onAmountFilterChanged()"]
        PerformSearch["_performSearch()<br/>filter _allTransactions"]
        TextMatch["Text matching:<br/>note, categoryName, amount"]
        AmountMatch["Amount range matching:<br/>min <= amount <= max"]
    end
    
    subgraph "Data & Providers"
        TxStream["transactionsWithCategoryAll<br/>Stream from repo"]
        HideAmounts["hideAmountsProvider"]
        FilterEnabled["searchAmountFilterEnabledProvider<br/>FutureProvider"]
        FilterSetter["searchSettingsSetterProvider"]
    end
    
    Widget --> State
    State --> SearchCtrl
    State --> MinCtrl
    State --> MaxCtrl
    State --> Results
    State --> AllTx
    State --> IsSearching
    State --> SearchText
    State --> MinAmount
    State --> MaxAmount
    State --> ShowFilter
    
    State --> Header
    State --> SearchBox
    State --> AmountToggle
    State --> MinInput
    State --> MaxInput
    State --> ResultsList
    State --> EmptyStates
    
    SearchBox --> SearchCtrl
    SearchCtrl -.->|listener| OnTextChange
    MinInput --> MinCtrl
    MaxInput --> MaxCtrl
    MinCtrl -.->|onChange| OnAmountChange
    MaxCtrl -.->|onChange| OnAmountChange
    
    OnTextChange --> PerformSearch
    OnAmountChange --> PerformSearch
    
    PerformSearch --> TextMatch
    PerformSearch --> AmountMatch
    TextMatch --> Results
    AmountMatch --> Results
    
    TxStream -.->|StreamBuilder| AllTx
    ResultsList -.-> Results
    ResultsList -.-> HideAmounts
    
    AmountToggle -.->|read| FilterEnabled
    AmountToggle -.->|write| FilterSetter
```

### Search Implementation Details

**1. Text Search Algorithm**

The `_performSearch()` method [lib/pages/search_page.dart:63-112]() filters transactions using case-insensitive substring matching:

```
Search Query (lowercase)
    ↓
Match against:
    - transaction.note (lowercase)
    - category.name (localized, lowercase)  
    - transaction.amount (as string)
    ↓
Results: transactions where any field contains query
```

The `CategoryUtils.getDisplayName()` is used to get localized category names [lib/pages/search_page.dart:86]().

**2. Amount Range Filtering**

When the amount filter toggle is enabled [lib/pages/search_page.dart:194-213](), users can specify min/max bounds. The filter applies:

```dart
if (minAmount != null && amount < minAmount) → exclude
if (maxAmount != null && amount > maxAmount) → exclude
```

Both text and amount filters apply simultaneously (AND logic) [lib/pages/search_page.dart:82-106]().

**3. Persistent Filter State**

The amount filter toggle state persists across app sessions using `SharedPreferences` [lib/providers/ui_state_providers.dart:74-92]():

- `searchAmountFilterEnabledProvider` reads the saved value
- `SearchSettingsSetter.setAmountFilterEnabled()` writes changes
- Initial state loads on first build [lib/pages/search_page.dart:122-131]()

**4. Empty State Handling**

The SearchPage displays three distinct empty states:

| Condition | Icon | Message |
|-----------|------|---------|
| No search input | `search` | "Enter keywords or amount range to search" |
| Search in progress | spinner | Loading indicator |
| No results found | `search_off` | "No matching records found" |

These are implemented in [lib/pages/search_page.dart:275-324]().

**5. TransactionList Integration**

Search results use the same `TransactionList` component as HomePage [lib/pages/search_page.dart:328-336](), but with `enableVisibilityTracking: false` since month navigation isn't needed.

**Sources:** [lib/pages/search_page.dart:11-344](), [lib/providers/ui_state_providers.dart:74-92]()

---

## UI State Management Integration

The UI layer interacts with Riverpod providers for reactive state management and data access.

```mermaid
graph TB
    subgraph "UI State Providers"
        BottomTab["bottomTabIndexProvider<br/>StateProvider<int>"]
        SelectedMonth["selectedMonthProvider<br/>StateProvider<DateTime>"]
        HideAmounts["hideAmountsProvider<br/>StateProvider<bool>"]
        ScrollTop["homeScrollToTopProvider<br/>StateProvider<int>"]
        InitState["appInitStateProvider<br/>StateProvider<AppInitState>"]
    end
    
    subgraph "Data Providers"
        CachedTx["cachedTransactionsWithCategoryProvider<br/>StateProvider"]
        MonthlyTotals["monthlyTotalsProvider<br/>FutureProvider"]
        LastTotals["lastMonthlyTotalsProvider<br/>StateProvider"]
        CountsLedger["countsForLedgerProvider<br/>FutureProvider"]
        CurrentBalance["currentBalanceProvider<br/>FutureProvider"]
    end
    
    subgraph "Initialization Flow"
        AppInit["appSplashInitProvider<br/>FutureProvider"]
        ThemeInit["primaryColorInitProvider"]
        ConfigInit["appInitProvider"]
        FontInit["fontScaleInitProvider"]
        DBInit["databaseProvider"]
        PreloadData["Preload key data:<br/>- monthly totals<br/>- counts<br/>- transaction list"]
    end
    
    subgraph "UI Components Consuming State"
        HomePage["HomePage<br/>watches: selectedMonth<br/>hideAmounts, cachedData"]
        Header["_HeaderCenterSummary<br/>watches: monthlyTotals<br/>selectedMonth"]
        MinePage["MinePage<br/>watches: countsForLedger<br/>currentBalance"]
        SearchPage["SearchPage<br/>watches: hideAmounts<br/>searchAmountFilterEnabled"]
        TransactionList["TransactionList<br/>props only, no direct provider access"]
    end
    
    subgraph "Update Providers"
        CheckLoading["checkUpdateLoadingProvider<br/>StateProvider<bool>"]
        DownloadProgress["updateProgressProvider<br/>StateProvider<UpdateProgress?>"]
        UpdateProgress["UpdateProgress class:<br/>isActive, progress, status"]
    end
    
    AppInit --> ThemeInit
    AppInit --> ConfigInit
    AppInit --> FontInit
    AppInit --> DBInit
    AppInit --> PreloadData
    
    PreloadData --> CachedTx
    PreloadData --> LastTotals
    PreloadData --> CountsLedger
    
    PreloadData -.->|marks ready| InitState
    
    HomePage -.->|watch| SelectedMonth
    HomePage -.->|watch| HideAmounts
    HomePage -.->|watch| CachedTx
    HomePage -.->|listen| ScrollTop
    
    Header -.->|watch| MonthlyTotals
    Header -.->|watch| LastTotals
    Header -.->|watch| SelectedMonth
    
    MinePage -.->|watch| CountsLedger
    MinePage -.->|watch| CurrentBalance
    MinePage -.->|watch| CheckLoading
    MinePage -.->|watch| DownloadProgress
    
    SearchPage -.->|watch| HideAmounts
    
    CheckLoading --> UpdateProgress
    DownloadProgress --> UpdateProgress
```

### Provider Patterns in UI

**1. StateProvider for Simple State**

UI toggle states use `StateProvider<T>` for direct read/write access:

```dart
// Read current value
final hide = ref.watch(hideAmountsProvider);

// Update value
ref.read(hideAmountsProvider.notifier).state = !hide;
```

Examples: `bottomTabIndexProvider` [lib/providers/ui_state_providers.dart:11](), `hideAmountsProvider` (referenced in HomePage), `selectedMonthProvider` [lib/providers/ui_state_providers.dart:17-20]()

**2. FutureProvider for Async Data**

Async data loading uses `FutureProvider<T>` with `.autoDispose` for automatic cleanup:

```dart
final asyncValue = ref.watch(monthlyTotalsProvider(params));
asyncValue.when(
  data: (totals) => /* use totals */,
  loading: () => /* show loading */,
  error: (e, st) => /* handle error */,
);
```

**3. Cached State Pattern**

Critical data uses a cache + async pattern for instant display:

```dart
// Preload during splash
final data = await ref.read(monthlyTotalsProvider(params).future);
ref.read(lastMonthlyTotalsProvider(params).notifier).state = data;

// In UI - use cached data immediately
final cached = ref.watch(lastMonthlyTotalsProvider(params));
final (income, expense) = cached ?? (0.0, 0.0);
```

This pattern appears in:
- `cachedTransactionsWithCategoryProvider` + `transactionsWithCategoryAll` stream [lib/providers/ui_state_providers.dart:95]()
- `lastMonthlyTotalsProvider` + `monthlyTotalsProvider` [lib/pages/home_page.dart:331-333]()
- `lastSyncStatusProvider` + `syncStatusProvider` [lib/pages/mine_page.dart:229-231]()

**4. Trigger Providers**

Some providers use an incrementing integer as a refresh trigger:

```dart
// Trigger refresh
ref.read(statsRefreshProvider.notifier).state++;

// Downstream providers invalidate
ref.watch(statsRefreshProvider); // in provider definition
```

Examples: `homeScrollToTopProvider` [lib/providers/ui_state_providers.dart:14]() (scroll trigger), `statsRefreshProvider` (data invalidation trigger)

**5. Update Progress State**

The update checking system uses a custom class for progress tracking [lib/providers/ui_state_providers.dart:28-29]():

```dart
class UpdateProgress {
  bool isActive;
  double progress; // 0.0 to 1.0
  String status; // localized message
}
```

The MinePage watches `updateProgressProvider` and displays a `CircularProgressIndicator` with the current progress [lib/pages/mine_page.dart:811-823]().

**Sources:** [lib/providers/ui_state_providers.dart:1-161](), [lib/pages/home_page.dart:326-368](), [lib/pages/mine_page.dart:117-169]()

---

## Reusable UI Components

BeeCount's UI layer includes several reusable components exported through `lib/widgets/biz/biz.dart` [lib/widgets/biz/biz.dart:1-10]().

### Core Business Components

| Component | File | Purpose |
|-----------|------|---------|
| `TransactionList` | `transaction_list.dart` | Grouped transaction display with date headers |
| `TransactionListItem` | `transaction_list_item.dart` | Individual transaction row (icon, text, amount) |
| `DaySectionHeader` | `day_section_header.dart` | Date header with daily income/expense summary |
| `SectionCard` | `section_card.dart` | Card container for grouped settings items |
| `AppListTile` | `app_list_tile.dart` | Settings list item with leading icon, title, subtitle |
| `AppEmpty` | `app_empty.dart` | Empty state display with icon and text |
| `AmountText` | `amount_text.dart` | Formatted currency amount display |
| `InfoTag` | `info_tag.dart` | Colored badge for categories or statuses |
| `formatMoney` / `formatMoneyCompact` | `format_money.dart` | Currency formatting utilities |

### PrimaryHeader Component

The `PrimaryHeader` widget (referenced in multiple pages but not in provided files) provides a consistent header structure:

- **Properties:**
  - `title`: Main title text
  - `showBack`: Display back button
  - `showTitleSection`: Show/hide title area
  - `compact`: Reduced padding mode
  - `content`: Custom header content widget
  - `bottom`: Widget below header

- **Usage Pattern:**
```dart
PrimaryHeader(
  title: AppLocalizations.of(context).searchTitle,
  showBack: true,
  content: /* custom header widgets */,
  bottom: /* tabs or dividers */,
)
```

Examples: [lib/pages/home_page.dart:158](), [lib/pages/mine_page.dart:77](), [lib/pages/search_page.dart:138]()

### WheelDatePicker

The month/date selection dialog appears in HomePage [lib/pages/home_page.dart:119-124]():

```dart
final res = await showWheelDatePicker(
  context,
  initial: month,
  mode: WheelDatePickerMode.ym, // year-month only
  maxDate: DateTime.now(),
);
```

This creates an iOS-style scrolling wheel picker for date selection.

**Sources:** [lib/widgets/biz/biz.dart:1-10](), [lib/pages/home_page.dart:119-124](), [lib/pages/mine_page.dart:77-178](), [lib/pages/search_page.dart:138-141]()

---

## Update Checking UI Flow

The update checking system integrates deeply with the UI, providing visual feedback during all phases of the update process.

```mermaid
graph TB
    subgraph "MinePage Update Tile"
        Tile["AppListTile: Check Update"]
        State{Display State}
        Idle["Idle: 'Check Update'<br/>icon: system_update_alt"]
        Checking["Checking: 'Detecting...'<br/>icon: hourglass_empty<br/>trailing: spinner"]
        Downloading["Downloading: 'Downloading...'<br/>icon: download<br/>trailing: progress indicator"]
    end
    
    subgraph "Update Flow States"
        SetLoading["setLoading callback<br/>updates checkUpdateLoadingProvider"]
        SetProgress["setProgress callback<br/>updates updateProgressProvider"]
    end
    
    subgraph "UpdateService Interaction"
        CheckAPI["UpdateService.checkUpdate()<br/>GitHub API call"]
        ShowDialog["UpdateDialogs.showDownloadConfirmDialog<br/>version + release notes"]
        DownloadAPK["UpdateService.downloadAndInstallUpdate<br/>progress callbacks"]
        InstallDialog["UpdateDialogs.showInstallDialog<br/>install now?"]
    end
    
    subgraph "State Providers"
        LoadingProv["checkUpdateLoadingProvider<br/>StateProvider<bool>"]
        ProgressProv["updateProgressProvider<br/>StateProvider<UpdateProgress?>"]
        ProgressClass["UpdateProgress:<br/>isActive, progress, status"]
    end
    
    Tile --> State
    State --> Idle
    State --> Checking
    State --> Downloading
    
    Idle -->|user taps| CheckAPI
    CheckAPI --> SetLoading
    SetLoading --> LoadingProv
    LoadingProv -.->|watch| Checking
    
    CheckAPI -->|hasUpdate| ShowDialog
    ShowDialog -->|user confirms| DownloadAPK
    ShowDialog -->|user cancels| Idle
    
    DownloadAPK --> SetProgress
    SetProgress --> ProgressProv
    ProgressProv --> ProgressClass
    ProgressClass -.->|watch| Downloading
    
    DownloadAPK -->|complete| InstallDialog
    InstallDialog -->|install| Idle
    InstallDialog -->|later| Idle
```

### Update Service UI Integration

The `UpdateService.checkUpdateWithUI()` method [lib/services/update_service.dart:308-408]() orchestrates the entire update flow with UI feedback:

**Phase 1: Check for Updates (Loading State)**

```dart
setLoading(true);
setProgress(0.0, AppLocalizations.of(context).updateCheckingUpdate);
final checkResult = await checkUpdate();
```

The MinePage shows a spinner [lib/pages/mine_page.dart:806-810]() while checking GitHub API.

**Phase 2: Download Confirmation**

If an update exists, `UpdateDialogs.showDownloadConfirmDialog()` [lib/services/update_service.dart:350-354]() displays version number and release notes. User can:
- **Confirm:** Proceed to download
- **Cancel:** Clear loading state and return [lib/services/update_service.dart:356-361]()

**Phase 3: Download Progress**

During download, `onProgress` callback updates the UI [lib/services/update_service.dart:364-368]():

```dart
await downloadAndInstallUpdate(
  context,
  checkResult.downloadUrl!,
  onProgress: setProgress, // calls updateProgressProvider
);
```

The MinePage displays a `CircularProgressIndicator` with download percentage [lib/pages/mine_page.dart:815-822]().

**Phase 4: Install Prompt**

After download completes, `UpdateDialogs.showInstallDialog()` [lib/services/update_service.dart:197]() asks:
- **Install Now:** Launch Android package installer
- **Later:** Keep APK cached for manual installation

**Error Handling:**

Network errors or API failures trigger `UpdateDialogs.showUpdateErrorWithFallback()` [lib/services/update_service.dart:333](), which provides a GitHub link as a fallback option.

**Sources:** [lib/services/update_service.dart:59-424](), [lib/pages/mine_page.dart:791-863](), [lib/providers/ui_state_providers.dart:25-29]()

---

## Summary

BeeCount's UI architecture demonstrates several Flutter best practices:

1. **Modular Component Design:** `TransactionList` is reused across HomePage and SearchPage with different configurations
2. **Reactive State Management:** Riverpod providers separate UI state from business logic
3. **Performance Optimization:** Cached data pattern eliminates loading spinners on app launch
4. **Sophisticated Navigation:** Bidirectional month-scroll synchronization with jump prevention
5. **Progressive Disclosure:** Complex features (sync status, import progress) adapt UI based on current state
6. **Accessibility:** Hide amounts toggle, localized text, responsive layouts

The architecture maintains clear separation between presentation (widgets), state (providers), and data (repository), making the codebase maintainable and testable.

---

