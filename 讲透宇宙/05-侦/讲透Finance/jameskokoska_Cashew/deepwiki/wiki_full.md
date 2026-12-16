# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/firebase-hosting-pull-request.yml](.github/workflows/firebase-hosting-pull-request.yml)
- [README.md](README.md)
- [budget/lib/database/tables.dart](budget/lib/database/tables.dart)
- [budget/lib/functions.dart](budget/lib/functions.dart)
- [budget/lib/main.dart](budget/lib/main.dart)
- [budget/lib/pages/addTransactionPage.dart](budget/lib/pages/addTransactionPage.dart)
- [budget/lib/widgets/showChangelog.dart](budget/lib/widgets/showChangelog.dart)
- [budget/pubspec.lock](budget/pubspec.lock)
- [budget/pubspec.yaml](budget/pubspec.yaml)
- [promotional/GitHub/SocialPreviewGitHub.png](promotional/GitHub/SocialPreviewGitHub.png)
- [promotional/material-apps-feature/material-apps-feature.png](promotional/material-apps-feature/material-apps-feature.png)
- [promotional/store-banners/app-store-badge.png](promotional/store-banners/app-store-badge.png)
- [promotional/store-banners/github-badge.png](promotional/store-banners/github-badge.png)
- [promotional/store-banners/google-play-badge.png](promotional/store-banners/google-play-badge.png)
- [promotional/store-banners/pwa-badge.png](promotional/store-banners/pwa-badge.png)
- [promotional/youtube-promo/playbutton-overlay.png](promotional/youtube-promo/playbutton-overlay.png)
- [promotional/youtube-promo/thumbnail-oss.png](promotional/youtube-promo/thumbnail-oss.png)
- [promotional/youtube-promo/thumbnail-year-best.png](promotional/youtube-promo/thumbnail-year-best.png)
- [promotional/youtube-promo/thumbnail.png](promotional/youtube-promo/thumbnail.png)

</details>



Cashew is a full-featured, feature-rich finance management application designed to empower users in managing their personal finances effectively [README.md:44](). Built using Flutter for cross-platform support, Drift for robust SQLite database operations, and Firebase for cloud synchronization and authentication [README.md:44](), Cashew offers a reactive architecture where UI components automatically reflect underlying data changes.

As the parent page for the application overview, this document summarizes Cashew's purpose, high-level architecture, core features, and navigation entry points. For granular technical details, refer to the child pages:
- For architectural deep dives and application startup (`main.dart`), see [System Architecture](#1.1)
- For route navigation, initial routing, and layout shells, see [Onboarding & Navigation](#1.2)

Sources: [README.md:44](), [budget/lib/main.dart:44-75]()

---

## 1.1. System Architecture

The application is structured into distinct layers: a Data Layer powered by Drift (`FinanceDatabase`) [budget/lib/database/tables.dart](), a Business Logic Layer managing domain entities, and a UI Layer rendered via Flutter widgets. Application startup is initiated in `main()` within [budget/lib/main.dart:44-75](), where asynchronous initializers set up Firebase [README.md:44](), `SharedPreferences`, Drift database construction (`constructDb`), local notifications [budget/lib/main.dart:53](), and localization (`EasyLocalization`) [budget/lib/main.dart:50]().

State management relies heavily on `provider` [budget/pubspec.yaml:83](), `StatefulWidget` component trees, and reactive Drift streams that push database updates directly to UI consumers.

```mermaid
graph TD
    subgraph "Initialization & Entry"
        Main["main() @ budget/lib/main.dart:44"] --> InitFirebase["Firebase.initializeApp()"]
        Main --> InitDb["constructDb('db')"]
        Main --> RunApp["runApp(DevicePreview)"]
        RunApp --> InitApp["InitializeApp @ budget/lib/main.dart:81"]
        InitApp --> AppWidget["App @ budget/lib/main.dart:99"]
    end

    subgraph "UI Framework Layer"
        AppWidget --> MaterialApp["MaterialApp @ budget/lib/main.dart:105"]
        MaterialApp --> Sidebar["NavigationSidebar @ budget/lib/main.dart:126"]
        MaterialApp --> Navigator["InitialPageRouteNavigator @ budget/lib/main.dart:130"]
    end

    subgraph "Data & Storage Layer"
        InitDb --> DB[(FinanceDatabase @ budget/lib/database/tables.dart)]
        DB --> Transactions[Transactions Table]
        DB --> Categories[Categories Table]
        DB --> Wallets[Wallets Table]
        DB --> Budgets[Budgets Table]
    end

    Sources: [budget/lib/main.dart:44-135](), [budget/lib/database/tables.dart:27-30]()
```

For a comprehensive breakdown of major components, dependency injection, and state management relationships, see [System Architecture](#1.1).

Sources: [budget/lib/main.dart:44-135](), [budget/lib/database/tables.dart:27-30]()

---

## 1.2. Onboarding & Navigation

Cashew provides a multi-platform navigation framework supporting both mobile touch interfaces and desktop layouts. The root application shell sets up a persistent `NavigationSidebar` alongside an `InitialPageRouteNavigator` inside `App` [budget/lib/main.dart:126-130](). Depending on whether the user has completed setup or restored a backup, the initial route orchestrates the onboarding workflow or lands directly on the dashboard (`HomePage`).

```mermaid
graph TD
    AppShell["App @ budget/lib/main.dart:99"] --> HandleWillPop["HandleWillPopScope"]
    HandleWillPop --> RootLayout["Row Layout @ budget/lib/main.dart:124"]
    RootLayout --> Sidebar["NavigationSidebar @ budget/lib/main.dart:126"]
    RootLayout --> NavStack["Stack @ budget/lib/main.dart:127"]
    NavStack --> Router["InitialPageRouteNavigator @ budget/lib/main.dart:130"]
    Router --> Onboarding["Onboarding / Welcome Flow"]
    Router --> Home["HomePage Dashboard"]

    Sources: [budget/lib/main.dart:99-135]()
```

For details on onboarding steps, route transition frameworks, bottom navigation bars, and desktop sidebar integration, see [Onboarding & Navigation](#1.2).

Sources: [budget/lib/main.dart:99-135]()

---

## High-Level Summary of Core Features

Beyond the foundational architecture and navigation, Cashew incorporates several key functional domains:

- **Transaction Management**: Supports standard expenses/incomes along with special transaction types like upcoming payments, subscriptions, repetitive schedules, and credit/debt (loans) [README.md:123](). Transactions can be created or edited via `AddTransactionPage` [budget/lib/pages/addTransactionPage.dart:90-131]().
- **Budget Management**: Flexible recurring periods (daily, weekly, monthly, yearly, custom), category spending limits, and past budget history tracking [README.md:115-118]().
- **Account & Currency Management**: Multi-account management (Wallets) with decimal precision up to 12 places, balance corrections, transfers, and real-time multi-currency conversions [README.md:131]().
- **Security & Cloud Sync**: Biometric authentication locks and Google Drive cloud backup/synchronization via `SyncClient` [README.md:136-137]().

Sources: [README.md:115-137](), [budget/lib/pages/addTransactionPage.dart:90-131]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [budget/lib/database/tables.dart](budget/lib/database/tables.dart)
- [budget/lib/functions.dart](budget/lib/functions.dart)
- [budget/lib/main.dart](budget/lib/main.dart)
- [budget/lib/pages/addTransactionPage.dart](budget/lib/pages/addTransactionPage.dart)
- [budget/lib/struct/settings.dart](budget/lib/struct/settings.dart)
- [budget/lib/widgets/showChangelog.dart](budget/lib/widgets/showChangelog.dart)
- [budget/pubspec.lock](budget/pubspec.lock)
- [budget/pubspec.yaml](budget/pubspec.yaml)

</details>



This page provides a comprehensive overview of the core architecture of the Cashew budget tracking application, detailing how various components interact to create a cohesive system. For information about specific features or modules, please refer to their dedicated pages in this wiki.

Sources: [budget/lib/main.dart:44-179]()

## Core Technology Stack

Cashew is built using the following key technologies:

| Technology | Purpose |
|------------|---------|
| Flutter | Cross-platform UI framework for Android, iOS, and Web |
| Drift | SQL ORM for local storage (built on SQLite) |
| Firebase | Authentication, cloud synchronization, and analytics |
| Provider | App-wide state management |
| Easy Localization | Internationalization and localization support |
| fl_chart | Data visualization components |

Sources: [budget/pubspec.yaml:23-101]()

## High-Level Architecture Overview

Title: "High-Level Architecture Overview"
```mermaid
graph TD
    subgraph "Data Layer"
        DB["FinanceDatabase"] --> Tables["FinanceDatabase Tables"]
        Tables --> Transactions["Transactions"]
        Tables --> Categories["Categories"]
        Tables --> Wallets["Accounts/Wallets"]
        Tables --> Budgets["Budgets"]
        Tables --> Objectives["Goals/Objectives"]
        DB <--> SyncSystem["Cloud Sync System"]
    end

    subgraph "Business Logic"
        DB <--> TransactionMgmt["Transaction Management"]
        DB <--> BudgetMgmt["Budget Management"]
        DB <--> CategoryMgmt["Category Management"]
        DB <--> WalletMgmt["Account Management"]
        DB <--> GoalMgmt["Goal Management"]
        SyncSystem <--> GoogleAuth["Google Authentication"]
    end

    subgraph "UI Layer"
        TransactionMgmt --> TransactionPages["Transaction Pages"]
        BudgetMgmt --> BudgetPages["Budget Pages"]
        WalletMgmt --> WalletPages["Account Pages"]
        CategoryMgmt --> CategoryPages["Category Pages"]
        GoalMgmt --> GoalPages["Goal Pages"]
        
        HomePageComponents["Home Page Components"] --> SpendingGraphs["Spending Graphs"]
        HomePageComponents --> PieCharts["Pie Charts"] 
        HomePageComponents --> AccountsList["Accounts List"]
        
        SettingsSystem["Settings"] --> ThemeSettings["Theme Settings"]
        SettingsSystem --> CloudSettings["Backup & Sync"]
        SettingsSystem --> FormatSettings["Number Format"]
    end

    subgraph "Service Layer"
        I18N["Internationalization"]
        Auth["Authentication"]
        Auth --> Biometrics["Biometrics"]
        Auth --> GoogleAuth
        Notifications["Notifications"]
        QuickActions["Quick Actions"]
        AppLinks["App Links"]
    end
```

The architecture follows a layered pattern, with clear separation between data storage, business logic, user interface, and supporting services.

Sources: [budget/lib/main.dart:44-75](), [budget/lib/database/tables.dart:30-222]()

## Database Schema

The data foundation of Cashew is a SQLite database managed through the Drift ORM (`FinanceDatabase`). This diagram shows the core entities and their relationships:

Title: "Database Entity Relationship Diagram"
```mermaid
erDiagram
    Transactions {
        string transactionPk PK
        string name
        real amount
        string note
        string categoryFk FK
        string subCategoryFk FK
        string walletFk FK
        datetime dateCreated
        boolean income
        enum type
        boolean paid
    }
    
    Categories {
        string categoryPk PK
        string name
        string colour
        string iconName
        string mainCategoryPk FK
        boolean income
        int order
    }
    
    Wallets {
        string walletPk PK
        string name
        string colour
        string iconName
        string currency
        int decimals
    }
    
    Budgets {
        string budgetPk PK
        string name
        real amount
        string colour
        datetime startDate
        datetime endDate
        string walletFks
        string categoryFks
        boolean income
        int periodLength
        enum reoccurrence
    }
    
    Objectives {
        string objectivePk PK
        enum type
        string name
        real amount
        string colour
        datetime endDate
        boolean income
    }

    Transactions ||--o{ Categories : "categorized"
    Transactions ||--o{ Wallets : "stored in"
    Transactions }o--o{ Objectives : "tracks"
    Categories ||--o{ Categories : "subcategories"
    Budgets }o--o{ Categories : "tracks"
```

Key database components:
1. `FinanceDatabase`: The central database class that extends Drift's generated code [budget/lib/database/tables.dart:30-222]()
2. Enum types such as `TransactionSpecialType`, `BudgetReoccurence`, and `ObjectiveType` defining categorization [budget/lib/database/tables.dart:42-56]()

Sources: [budget/lib/database/tables.dart:30-222]()

## Application Initialization Flow (`main.dart`)

Title: "Application Initialization Flow"
```mermaid
flowchart TD
    main["main()"] --> ensureInitialized["WidgetsFlutterBinding.ensureInitialized()"]
    ensureInitialized --> firebaseInit["Firebase.initializeApp()"]
    firebaseInit --> localizationInit["EasyLocalization.ensureInitialized()"]
    localizationInit --> prefsInit["SharedPreferences.getInstance()"]
    prefsInit --> dbInit["constructDb('db')"]
    dbInit --> notificationsInit["initializeNotifications()"]
    notificationsInit --> loadCurrencyJSON["loadCurrencyJSON()"]
    loadCurrencyJSON --> loadLanguageNamesJSON["loadLanguageNamesJSON()"]
    loadLanguageNamesJSON --> initializeSettings["initializeSettings()"]
    initializeSettings --> setTimezone["timezone initialization"]
    setTimezone --> runApp["runApp(RestartApp(InitializeApp))"]
    runApp --> appComponents["Core App Components"]
    
    subgraph appComponents["Core App Components"]
        direction TB
        MaterialApp["MaterialApp"] --> NavigationSidebar["NavigationSidebar"]
        MaterialApp --> InitialPageRouteNavigator["InitialPageRouteNavigator"]
        MaterialApp --> CrossCuttingConcerns["Cross-cutting Services"]
        
        subgraph CrossCuttingConcerns["Cross-cutting Services"]
            direction LR
            Biometrics["InitializeBiometrics"]
            NotificationService["InitializeNotificationService"]
            AppLinks["InitializeAppLinks"]
            WalletWatcher["WatchAllWallets"]
        end
    end
```

The app initialization process is managed in `main.dart`, which sets up all required asynchronous services, databases, localizations, and state loaders before rendering the root `MaterialApp` widget.

Sources: [budget/lib/main.dart:44-179]()

## Data Flow & Reactive Architecture

Cashew uses a reactive architecture where changes in the Drift database trigger UI updates through streams:

Title: "Data Flow Architecture"
```mermaid
flowchart LR
    User["User"] --> UI["UI Components"]
    UI --> BusinessLogic["Business Logic"]
    BusinessLogic --> Database[(FinanceDatabase)]
    Database -->|Streams| UI
    Database <-->|Sync| CloudStorage["Google Drive Storage"]
```

When users perform mutations (e.g., adding a transaction in `AddTransactionPage`), changes persist via Drift and automatically propagate to streams listened to by lists, budgets, and wallet detail views.

Sources: [budget/lib/pages/addTransactionPage.dart:133-160](), [budget/lib/database/tables.dart:30-222]()

## State Management

Cashew uses a hybrid approach to state management combining `Provider`, global settings maps, and reactive Drift streams:

Title: "State Management Architecture"
```mermaid
flowchart TD
    subgraph "Global State"
        Provider["Provider Pattern"] --> AllWallets["AllWallets"]
        Provider --> SelectedWalletPk["SelectedWalletPk"]
        AppSettings["appStateSettings"] --> UserPreferences["User Preferences"]
        AppSettings --> AppConfiguration["App Configuration"]
    end
    
    subgraph "Reactive State"
        DatabaseStreams["Database Streams"] --> TransactionStreams["Transaction data"]
        DatabaseStreams --> BudgetStreams["Budget data"]
        DatabaseStreams --> WalletStreams["Wallet data"]
        DatabaseStreams --> CategoryStreams["Category data"]
    end
    
    subgraph "Local UI State"
        StatefulWidget["StatefulWidget state"] --> PageState["Page-specific state"]
        GlobalKeys["GlobalKeys"] --> CrossPageCommunication["Cross-page communication"]
    end
    
    Provider --> UI["UI Components"]
    AppSettings --> UI
    DatabaseStreams --> UI
    StatefulWidget --> UI
    GlobalKeys --> UI
```

Key state management components:
- `AllWallets` provider for app-wide access to accounts/wallets [budget/lib/main.dart:158-161]()
- `SelectedWalletPk` for tracking the active wallet [budget/lib/struct/settings.dart:127-129]()
- `appStateSettings` global `Map` loaded via `initializeSettings()` storing user preferences [budget/lib/struct/settings.dart:32-78]()

Sources: [budget/lib/struct/settings.dart:32-159](), [budget/lib/main.dart:149-167]()

## Cross-Cutting Concerns & Services

### Internationalization
Localization is powered by `easy_localization`, initialized during `main()` and accessed via extension methods on strings across UI widgets [budget/lib/main.dart:37-50]().

### Cloud Synchronization & Security
Cloud backups interact with Google Drive via `googleapis`, while local security features handle biometric authentication and device startup workflows [budget/lib/main.dart:154-157](), [budget/pubspec.yaml:39-43]().

Sources: [budget/lib/main.dart:37-167](), [budget/pubspec.yaml:23-101]()

---

# Page: Onboarding & Navigation

# Onboarding & Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [budget/lib/pages/debugPage.dart](budget/lib/pages/debugPage.dart)
- [budget/lib/pages/onBoardingPage.dart](budget/lib/pages/onBoardingPage.dart)
- [budget/lib/pages/settingsPage.dart](budget/lib/pages/settingsPage.dart)
- [budget/lib/struct/defaultPreferences.dart](budget/lib/struct/defaultPreferences.dart)
- [budget/lib/widgets/accountAndBackup.dart](budget/lib/widgets/accountAndBackup.dart)
- [budget/lib/widgets/bottomNavBar.dart](budget/lib/widgets/bottomNavBar.dart)
- [budget/lib/widgets/framework/pageFramework.dart](budget/lib/widgets/framework/pageFramework.dart)
- [budget/lib/widgets/navigationFramework.dart](budget/lib/widgets/navigationFramework.dart)
- [budget/lib/widgets/navigationSidebar.dart](budget/lib/widgets/navigationSidebar.dart)

</details>



## Purpose and Scope
This page details the initialization, onboarding state machine, core routing configuration, navigation bars, and page layout frameworks in Cashew. It explains how the app handles first-time user flows, transitions from onboarding to primary navigation, renders responsive bottom bars or desktop sidebars depending on screen width, and encapsulates individual views within standard page wrappers.

---

## 1. Onboarding Flow
The onboarding process introduces the app, prompts the user for initial preferences (such as setting an initial budget or importing preview data), and updates global settings upon completion.

The onboarding interface is managed by `OnBoardingPage` and `OnBoardingPageBody` [budget/lib/pages/onBoardingPage.dart:29-60](). When a user advances through or completes the onboarding screens, `nextNavigation()` is invoked [budget/lib/pages/onBoardingPage.dart:91-135](). This function:
1. Optionally creates a default budget based on user input (`database.createOrUpdateBudget(...)`) [budget/lib/pages/onBoardingPage.dart:93-122]().
2. Optionally generates demo preview data if requested (`generatePreviewData()`) [budget/lib/pages/onBoardingPage.dart:124-128]().
3. Updates the `hasOnboarded` persistence flag via `updateSettings("hasOnboarded", true, ...)` [budget/lib/pages/onBoardingPage.dart:132-134](), triggering a rebuild of the root navigator.
4. Initializes the default database structure via `initializeDefaultDatabase()` after UI mounting [budget/lib/pages/onBoardingPage.dart:158-163]().

```mermaid
graph TD
  A["OnBoardingPage"] --> B["OnBoardingPageBody"]
  B --> C["User Configures Initial Budget & Settings"]
  C --> D["nextNavigation()"]
  D --> E["database.createOrUpdateBudget()"]
  D --> F["updateSettings('hasOnboarded', true)"]
  F --> G["InitialPageRouteNavigator Rebuilds"]

  style A fill:none
  style B fill:none
  style C fill:none
  style D fill:none
  style E fill:none
  style F fill:none
  style G fill:none
```
*Sources: [budget/lib/pages/onBoardingPage.dart:29-163]()*

---

## 2. Initial Route Navigator
Root-level routing and onboarding evaluation are handled by `InitialPageRouteNavigator` [budget/lib/widgets/navigationFramework.dart:81-127](). 

`InitialPageRouteNavigator` wraps a `Navigator` instance configured with a global `navigatorKey` [budget/lib/widgets/navigationFramework.dart:78,86](). Within its route builder, it evaluates `appStateSettings["hasOnboarded"]` [budget/lib/widgets/navigationFramework.dart:115]():
- If `false`, it displays `OnBoardingPage` with a sliding transition [budget/lib/widgets/navigationFramework.dart:116]().
- If `true`, it mounts `PageNavigationFrameworkSafeArea` enclosing `PageNavigationFramework` [budget/lib/widgets/navigationFramework.dart:117-121]().

```mermaid
graph TD
  H["InitialPageRouteNavigator"] --> I["Navigator with navigatorKey"]
  I --> J{"appStateSettings['hasOnboarded']"}
  J -- "False" --> K["OnBoardingPage"]
  J -- "True" --> L["PageNavigationFramework"]

  style H fill:none
  style I fill:none
  style J fill:none
  style K fill:none
  style L fill:none
```
*Sources: [budget/lib/widgets/navigationFramework.dart:78-127]()*

---

## 3. Bottom Navigation Bar & Desktop Sidebar
Cashew supports adaptive navigation based on screen dimensions, switching between a mobile bottom navigation bar (`BottomNavBar`) and a desktop/tablet navigation sidebar (`NavigationSidebar`) [budget/lib/widgets/bottomNavBar.dart:23-36](), [budget/lib/widgets/navigationSidebar.dart:65-70]().

### Bottom Navigation Bar
`BottomNavBar` manages customizable shortcuts mapped via `navBarIconsData` [budget/lib/widgets/bottomNavBar.dart:23-86](). When an item is tapped:
- `onItemTapped()` checks if the target tab matches the current index [budget/lib/widgets/bottomNavBar.dart:39-43](). If it matches and re-application is disabled, it scrolls the active page to the top [budget/lib/widgets/bottomNavBar.dart:45-62]().
- Otherwise, it invokes `widget.onChanged(navigationStackedIndex)` to switch tabs [budget/lib/widgets/bottomNavBar.dart:65]().

### Desktop Navigation Sidebar
`NavigationSidebar` is rendered when screen width exceeds minimum thresholds determined by `getWidthNavigationSidebar(context)` (e.g., minimum 700px width) [budget/lib/widgets/navigationSidebar.dart:23-36](). It provides a persistent vertical column containing application destinations, quick actions, and contextual tooltips.

```mermaid
graph TD
  M["Screen Width Evaluation"] --> N{"Width >= 700px?"}
  N -- "Yes" --> O["NavigationSidebar"]
  N -- "No" --> P["BottomNavBar"]
  P --> Q["onItemTapped()"]
  O --> R["Sidebar Selection State"]

  style M fill:none
  style N fill:none
  style O fill:none
  style P fill:none
  style Q fill:none
  style R fill:none
```
*Sources: [budget/lib/widgets/bottomNavBar.dart:23-86](), [budget/lib/widgets/navigationSidebar.dart:23-36]*

---

## 4. Page Routing & Layout Framework
Individual views within the application rely on `PageFramework` [budget/lib/widgets/framework/pageFramework.dart:26-134]() for consistent header generation, scrolling management, and dismissal behaviors.

### Key Features of `PageFramework`
- **Scroll Controllers**: Automatically manages or accepts a custom `ScrollController` to handle programmatic scrolling via `scrollToTop()` and `scrollToBottom()` [budget/lib/widgets/framework/pageFramework.dart:140-192]().
- **Dismissal Handling**: Supports `dragDownToDismiss` and back-swipe-to-dismiss configurations [budget/lib/widgets/framework/pageFramework.dart:99-101]().
- **Sliver Architecture**: Combines `slivers`, `listWidgets`, and custom app bar headers into a unified scroll view [budget/lib/widgets/framework/pageFramework.dart:32-34]().

```mermaid
graph TD
  S["PageNavigationFramework"] --> T["PageFramework"]
  T --> U["ScrollController management"]
  T --> V["Slivers & listWidgets"]
  T --> W["Drag/Swipe to Dismiss Logic"]

  style S fill:none
  style T fill:none
  style U fill:none
  style V fill:none
  style W fill:none
```
*Sources: [budget/lib/widgets/framework/pageFramework.dart:26-134]()*

---

# Page: Database Schema

# Database Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [budget/lib/database/tables.dart](budget/lib/database/tables.dart)
- [budget/lib/database/tables.g.dart](budget/lib/database/tables.g.dart)
- [budget/lib/functions.dart](budget/lib/functions.dart)
- [budget/lib/main.dart](budget/lib/main.dart)
- [budget/lib/pages/addTransactionPage.dart](budget/lib/pages/addTransactionPage.dart)
- [budget/lib/widgets/showChangelog.dart](budget/lib/widgets/showChangelog.dart)
- [budget/pubspec.lock](budget/pubspec.lock)
- [budget/pubspec.yaml](budget/pubspec.yaml)

</details>



This wiki page provides a high-level overview of the persistent storage architecture in the Cashew budget app. The application utilizes [Drift](https://drift.simonbinder.eu/) (formerly Moor), a reactive persistence library built on top of SQLite, leveraging Dart code generation for type-safe database access [budget/pubspec.yaml:33-35](), [budget/lib/database/tables.dart:28-29]().

Below is the database initialization and startup architecture linking application entry points to the database engine:

Title: "Database Initialization and Drift Engine Architecture"
```mermaid
graph TD
    subgraph NaturalLanguage["System Initialization"]
        AppStart[""App Startup Entry""] --> DBInit[""Database Construction""]
        DBInit --> MigrationCheck[""Schema Version & Migrations""]
    end

    subgraph CodeSpace["Code Entities"]
        AppStart -->|calls| Main[""main() in lib/main.dart""]
        Main -->|invokes| ConstructDb[""constructDb('db') in lib/database/tables.dart""]
        ConstructDb -->|instantiates| FinanceDB[""FinanceDatabase (Drift Engine)""]
        FinanceDB -->|applies| SchemaVer[""schemaVersionGlobal (v46)""]
    end
```

Sources: [budget/lib/main.dart:44-54](), [budget/lib/database/tables.dart:28-29]()

---

## 2.1 Core Financial Entities

The foundational data models of Cashew center around accounts, classifications, ledger records, and spending limits. The primary tables include `Wallets` (`TransactionWallet`), `Transactions`, `Categories` (`TransactionCategory`), and `Budgets`. These entities handle user money flow, categorization, and period limits.

For complete data models, field definitions, and entity relationships, see [Core Financial Entities](#2.1).

Title: "Core Financial Entities Mapping"
```mermaid
graph LR
    subgraph NaturalLanguageSpace["Financial Concepts"]
        Account["Account/Wallet"] --> Ledger["Transaction Entry"]
        CategoryClass["Category Classification"] --> Ledger
        SpendingBudget["Budget Control"] --> CategoryClass
    end

    subgraph CodeEntitySpace["Drift Table Classes"]
        WalletTable[""$WalletsTable (TransactionWallet)""] --> TxTable[""$TransactionsTable (Transaction)""]
        CategoryTable[""$CategoriesTable (TransactionCategory)""] --> TxTable
        BudgetTable[""$BudgetsTable (Budget)""] --> CategoryLimitTable[""$CategoryBudgetLimitsTable""]
    end
```

Sources: [budget/lib/database/tables.dart:6-388]()

---

## 2.2 Secondary Entities

Beyond primary ledger records, Cashew maintains supplementary tables for financial goals, loan tracking, title autocomplete suggestions, receipt parsing templates, and change audit trails. These include `Objectives` (`Objective`), `AssociatedTitles`, scanner templates, and `DeleteLogs`.

For detailed descriptions of these records and their respective schemas, see [Secondary Entities](#2.2).

Sources: [budget/lib/database/tables.dart:214-248](), [budget/lib/database/tables.dart:394-408](), [budget/lib/database/tables.dart:514-539]()

---

## 2.3 Queries, Migrations & Preview Data

Cashew relies on reactive Drift query streams to update the UI instantly upon database mutations. Schema versioning is managed via `schemaVersionGlobal` [budget/lib/database/tables.dart:28-29]() along with migration paths defined in generated files and `tables.g.dart` [budget/lib/database/tables.g.dart:1-174](). Additionally, the app supports generating mock preview data for testing and onboarding.

For information on reactive query implementation, version migration scripts, and demo data generation, see [Queries, Migrations & Preview Data](#2.3).

Sources: [budget/lib/database/tables.dart:28-29](), [budget/lib/database/tables.g.dart:1-174]()

---

# Page: Core Financial Entities

# Core Financial Entities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [budget/lib/database/tables.dart](budget/lib/database/tables.dart)
- [budget/lib/functions.dart](budget/lib/functions.dart)
- [budget/lib/main.dart](budget/lib/main.dart)
- [budget/lib/pages/addTransactionPage.dart](budget/lib/pages/addTransactionPage.dart)
- [budget/lib/widgets/showChangelog.dart](budget/lib/widgets/showChangelog.dart)
- [budget/lib/widgets/walletEntry.dart](budget/lib/widgets/walletEntry.dart)
- [budget/pubspec.lock](budget/pubspec.lock)
- [budget/pubspec.yaml](budget/pubspec.yaml)

</details>



This document describes the fundamental data structures that form the financial modeling backbone of the Cashew app (`budget`). These core entities define how financial data is stored, organized, and related throughout the application via Drift/SQLite data models. For information about transaction creation and management, see [Transaction Management](#3).

## Overview

Cashew's financial model is built around five primary entities managed via Drift definitions:

1. **Transactions** — Records of financial events (expenses, income, transfers)
2. **Categories** — Classification system for transactions, supporting hierarchical organization
3. **Wallets** (Accounts) — Sources and destinations for money
4. **Budgets** — Spending plans or limits organized by categories and time periods
5. **Objectives** — Goals and loans for long-end financial tracking

These entities interact through a relational database structure defined in `budget/lib/database/tables.dart`, providing the foundation for all financial features in the app.

Sources: [budget/lib/database/tables.dart:29-691]()

## Entity Relationships & Code Mapping

The following diagram bridges natural language concepts of the core financial entities directly to their underlying Drift table classes and file representations in the codebase.

Title: "Core Entity to Drift Class Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Trans["Transactions"]
        NL_Cat["Categories"]
        NL_Wallet["Wallets (Accounts)"]
        NL_Budget["Budgets"]
        NL_Obj["Objectives (Goals/Loans)"]
    end

    subgraph "Code Entity Space (budget/lib/database/tables.dart)"
        Code_Trans["Transactions (Table class)"]
        Code_Cat["TransactionCategories (Table class)"]
        Code_Wallet["TransactionWallets (Table class)"]
        Code_Budget["Budgets (Table class)"]
        Code_Obj["Objectives (Table class)"]
        Code_Limits["CategoryBudgetLimits (Table class)"]
        Code_Titles["AssociatedTitles (Table class)"]
    end

    NL_Trans --> Code_Trans
    NL_Cat --> Code_Cat
    NL_Wallet --> Code_Wallet
    NL_Budget --> Code_Budget
    NL_Obj --> Code_Obj

    Code_Trans -->|walletFk| Code_Wallet
    Code_Trans -->|categoryFk| Code_Cat
    Code_Budget -->|categoryFks| Code_Cat
    Code_Budget -->|walletFks| Code_Wallet
    Code_Limits -->|budgetFk| Code_Budget
    Code_Limits -->|categoryFk| Code_Cat
    Code_Titles -->|categoryFk| Code_Cat

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

Sources: [budget/lib/database/tables.dart:250-539]()

## Core Entities in Detail

### Transactions

Transactions are the most fundamental financial records in Cashew, representing money movement including expenses, income, transfers, credits, and debts.

#### Transaction Properties

| Property | Description |
|----------|-------------|
| `transactionPk` | Unique identifier (Primary Key) |
| `name` | Transaction title |
| `amount` | Monetary value |
| `note` | Additional details |
| `categoryFk` | Associated main category foreign key |
| `subCategoryFk` | Optional subcategory foreign key |
| `walletFk` | Source/destination account foreign key |
| `dateCreated` | When transaction occurred |
| `income` | Boolean: income (`true`) or expense (`false`) |
| `type` | Special type (`TransactionSpecialType`) |
| `paid` | Payment status (`PaidStatus`) |
| `objectiveFk` | Link to a goal (optional) |
| `objectiveLoanFk` | Link to a loan (optional) |

#### Transaction Types

Transactions can be classified using the `TransactionSpecialType` enum defined in `budget/lib/database/tables.dart`.

Title: "Transaction Types Hierarchy"
```mermaid
graph TD
    Transaction["TransactionSpecialType Enum"]
    Default["Default (Regular)"]
    Upcoming["upcoming"]
    Subscription["subscription"]
    Repetitive["repetitive"]
    Credit["credit (Lent)"]
    Debt["debt (Borrowed)"]

    Transaction --> Default
    Transaction --> Upcoming
    Transaction --> Subscription
    Transaction --> Repetitive
    Transaction --> Credit
    Transaction --> Debt
```

Special transaction types include:
- **Default**: Regular, one-time transactions
- **Upcoming**: Future-dated transactions not yet paid
- **Subscription**: Recurring transactions with fixed amounts
- **Repetitive**: Recurring transactions with variable amounts
- **Credit/Debt**: Tracks lending or borrowing money (`ObjectiveType` link)

Sources: [budget/lib/database/tables.dart:44-50](), [budget/lib/pages/addTransactionPage.dart:75-88]()

### Categories

Categories provide a classification system for transactions and support hierarchical organization through subcategories.

#### Category Properties

| Property | Description |
|----------|-------------|
| `categoryPk` | Unique identifier |
| `name` | Category name |
| `colour` | Visual color identifier string |
| `iconName` | Icon reference string |
| `emojiIconName` | Alternative emoji icon string |
| `order` | Display position index |
| `income` | Whether this is an income category |
| `mainCategoryPk` | Parent category foreign key (if this is a subcategory) |

#### Associated Titles

The `AssociatedTitles` table maps transaction titles to categories, enabling automatic categorization suggestions based on transaction names via matching logic.

| Property | Description |
|----------|-------------|
| `associatedTitlePk` | Unique identifier |
| `categoryFk` | Referenced category foreign key |
| `title` | Transaction title text |
| `isExactMatch` | Whether exact matching is required |

Sources: [budget/lib/database/tables.dart:342-408]()

### Wallets (Accounts)

Wallets represent financial accounts that hold money, such as bank accounts, cash, credit cards, or virtual accounts.

#### Wallet Properties

| Property | Description |
|----------|-------------|
| `walletPk` | Unique identifier |
| `name` | Account name |
| `colour` | Visual color identifier |
| `iconName` | Icon reference (typically currency symbol) |
| `currency` | Account currency code (e.g., USD, EUR) |
| `currencyFormat` | How currency is displayed |
| `decimals` | Decimal precision limit |
| `order` | Display position |

Sources: [budget/lib/database/tables.dart:250-271]()

### Budgets

Budgets track and limit spending across categories within specific time periods.

#### Budget Properties

| Property | Description |
|----------|-------------|
| `budgetPk` | Unique identifier |
| `name` | Budget name |
| `amount` | Total budget amount |
| `colour` | Visual color identifier |
| `startDate` | Period start datetime |
| `endDate` | Period end datetime |
| `income` | Whether this is for income tracking |
| `archived` | Whether budget is active or archived |
| `reoccurrence` | Recurrence pattern (`BudgetReoccurence`) |
| `periodLength` | Length of budget period multiplier |
| `walletFk` | Primary currency wallet |
| `walletFks` | Monitored wallets list |
| `categoryFks` | Included categories list |
| `categoryFksExclude` | Excluded categories list |
| `addedTransactionsOnly` | Only track manually added transactions |

#### CategoryBudgetLimits

The `CategoryBudgetLimits` table defines individual spending limits for specific categories within a budget.

| Property | Description |
|----------|-------------|
| `categoryLimitPk` | Unique identifier |
| `categoryFk` | Referenced category |
| `budgetFk` | Referenced budget |
| `amount` | Limit amount |
| `walletFk` | Currency for the limit |

Sources: [budget/lib/database/tables.dart:422-475](), [budget/lib/database/tables.dart:376-388]()

### Objectives

Objectives represent financial goals or loans being tracked over time.

#### Objective Properties

| Property | Description |
|----------|-------------|
| `objectivePk` | Unique identifier |
| `type` | Goal or Loan (`ObjectiveType`) |
| `name` | Objective name |
| `amount` | Target amount |
| `colour` | Visual color identifier |
| `iconName` | Icon reference |
| `emojiIconName` | Alternative emoji icon |
| `income` | For loans: lent (`true`) or borrowed (`false`) |
| `endDate` | Target completion date |
| `archived` | Whether objective is active |
| `walletFk` | Currency wallet foreign key |

Sources: [budget/lib/database/tables.dart:514-539]()

## Transaction Flow and Mutation Architecture

The following diagram bridges the UI interaction layer (`AddTransactionPage`) and the underlying database write operations executed on core financial entities.

Title: "Transaction Form to Database Mutation Flow"
```mermaid
graph TD
    UI["AddTransactionPage (budget/lib/pages/addTransactionPage.dart)"] -->|User Inputs Amount, Category, Wallet| Controller["_AddTransactionPageState State"]
    Controller -->|Validates & Constructs Companion| DriftQuery["Database Insert/Update Mutation (budget/lib/database/tables.dart)"]
    
    DriftQuery -->|Updates Table| TransTable["Transactions Table"]
    DriftQuery -->|Triggers Recalculation| WalletUpdate["TransactionWallets Balance Update"]
    DriftQuery -->|Triggers Check| BudgetCheck["Budget / CategoryLimit Evaluation"]
    DriftQuery -->|Optional Link| ObjectiveUpdate["Objectives / Loans Progress Update"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

Sources: [budget/lib/pages/addTransactionPage.dart:132-700](), [budget/lib/database/tables.dart:250-340]()

## Data and Currency Handling

Cashew supports multiple currencies and complex financial calculations. The wallet's `decimals` property determines precision for currency display and calculations.

Key points about financial data handling:
1. **Currency Conversion**: Supports automatic conversion between different wallet currencies using loaded currency tables.
2. **Decimal Precision**: Configurable decimal places (up to 12 as of recent updates) for different currencies [budget/lib/widgets/showChangelog.dart:73]().
3. **Number Formatting**: Handles locale-specific formatting of monetary values via `convertToMoney()` in [budget/lib/functions.dart:170-208]().

Sources: [budget/lib/functions.dart:170-332](), [budget/lib/database/tables.dart:594-626]()

## Composite Data Structures

To support UI rendering and calculations, Cashew defines several composite data structures that combine information from multiple entities:

| Composite Structure | Purpose |
|---------------------|---------|
| `TransactionWithCategory` | Associates transaction with its category data |
| `CategoryWithTotal` | Combines category with its spending total |
| `WalletWithDetails` | Attaches financial totals to wallet data [budget/lib/widgets/walletEntry.dart:27-41]() |
| `AllWallets` | Container for all wallet data with utility methods |

These structures bridge the gap between raw database entities and the app's UI components, enabling efficient rendering and calculations.

Sources: [budget/lib/database/tables.dart:541-667](), [budget/lib/widgets/walletEntry.dart:24-41]()

---

# Page: Secondary Entities

# Secondary Entities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [budget/lib/database/tables.dart](budget/lib/database/tables.dart)
- [budget/lib/functions.dart](budget/lib/functions.dart)
- [budget/lib/main.dart](budget/lib/main.dart)
- [budget/lib/pages/addAssociatedTitlePage.dart](budget/lib/pages/addAssociatedTitlePage.dart)
- [budget/lib/pages/addTransactionPage.dart](budget/lib/pages/addTransactionPage.dart)
- [budget/lib/pages/objectivePage.dart](budget/lib/pages/objectivePage.dart)
- [budget/lib/widgets/showChangelog.dart](budget/lib/widgets/showChangelog.dart)
- [budget/pubspec.lock](budget/pubspec.lock)
- [budget/pubspec.yaml](budget/pubspec.yaml)

</details>



Secondary entities in Cashew are additional data structures that complement the core financial entities (Transactions, Categories, Wallets/Accounts, and Budgets described in [Core Financial Entities](#2.1)). These secondary entities enhance the app's functionality by providing goal tracking, loan management, auto-categorization via associated titles, template-based scanning, and activity delete logs.

Sources: `[budget/database/tables.dart:1-222]()`

---

## Objectives (Goals and Loans)

Objectives represent financial targets or debt/lending relationships tracked over time. Cashew defines two objective types in the `ObjectiveType` enum: `goal` and `loan` `[budget/lib/database/tables.dart:52-55]()`.

### Objective Structure and Code Space Mapping

The following diagram bridges the natural language concept of goals and loans to the actual Drift table schema and page navigation controllers (`Objective` entity class, `ObjectivePage`, and `AddObjectivePage`).

```mermaid
classDiagram
    class ObjectiveTable {
        +TextColumn objectivePk
        +IntColumn type
        +TextColumn name
        +RealColumn amount
        +TextColumn colour
        +TextColumn iconName
        +BoolColumn income
        +BoolColumn pinned
        +BoolColumn archived
    }
    
    class Objective {
        <<drift-data-class>>
        +String objectivePk
        +ObjectiveType type
        +String name
        +double amount
        +bool income
    }

    class ObjectivePage {
        <<widget>>
        +build(BuildContext context)
        +_ObjectivePageContentState state
    }

    class AddObjectivePage {
        <<widget>>
        +createOrUpdateObjective()
    }

    ObjectiveTable --> Objective : "generates"
    ObjectivePage --> Objective : "streams via database.getObjective()"
    AddObjectivePage --> ObjectiveTable : "inserts/updates row"
```

Sources: `[budget/lib/database/tables.dart:514-539]()`, `[budget/lib/pages/objectivePage.dart:37-60]()`, `[budget/lib/pages/addObjectivePage.dart:1-50]()`

### Key Properties & Difference-Only Loans

| Property | Type | Description |
|----------|------|-------------|
| `objectivePk` | `String` | Primary key identifier |
| `type` | `ObjectiveType` | `goal` or `loan` |
| `amount` | `double` | Target amount; set to `-1` for Difference-Only Loans |
| `income` | `bool` | Determines direction (Savings vs Expense for goals; Lent vs Borrowed for loans) |
| `pinned` | `bool` | Pins the objective to the home dashboard |
| `archived` | `bool` | Hides the objective from main views |

A special "Difference-Only Loan" operates when the amount is set to `-1`, calculating outstanding balances dynamically from transactions rather than checking against a fixed loan principal `[budget/lib/pages/addObjectivePage.dart:293-296]()`.

Sources: `[budget/lib/database/tables.dart:514-539]()`, `[budget/lib/pages/editObjectivesPage.dart:255-265]()`

---

## Associated Titles

Associated Titles (`TransactionAssociatedTitle`) provide a smart auto-categorization mechanism. When a user inputs a transaction title, Cashew checks existing associated titles to suggest or assign a matching category `[budget/lib/database/tables.dart:394-408]()`.

### Associated Titles Code Space Mapping

```mermaid
flowchart TD
    subgraph NaturalLanguage["Natural Language Space"]
        NL1["User types 'Grocery Store'"]
        NL2["System matches substring or exact name"]
        NL3["Category 'Food' auto-assigned"]
    end

    subgraph CodeSpace["Code Entity Space"]
        AT["TransactionAssociatedTitle (tables.dart)"]
        CB["AddAssociatedTitlePage (addAssociatedTitlePage.dart)"]
        DB["database.createOrUpdateAssociatedTitle()"]
        TP["AddTransactionPage (addTransactionPage.dart)"]
    end

    NL1 --> TP
    TP -->|"queries"| AT
    CB -->|"persists via"| DB
    AT -->|"links categoryFk"| DB
    NL3 --> NL2
```

Sources: `[budget/lib/database/tables.dart:394-408]()`, `[budget/lib/pages/addAssociatedTitlePage.dart:17-74]()`, `[budget/lib/pages/addTransactionPage.dart:462-467]()`

Sources: `[budget/lib/database/tables.dart:394-408]()`, `[budget/lib/pages/addAssociatedTitlePage.dart:17-74]()`

---

## Special Transaction Types & Credit/Debt

Cashew supports specialized transaction types via the `TransactionSpecialType` enumeration `[budget/lib/database/tables.dart:44-50]()`:

- `upcoming`: Future-dated transactions awaiting occurrence.
- `subscription`: Recurring payments evaluated over periodic cycles.
- `repetitive`: Periodic transactions with custom repetition rules.
- `credit`: Money lent out (`income = false`, tracked as credit).
- `debt`: Money borrowed (`income = true`, tracked as debt).

### Credit and Debt Paid-State Workflow

For credit and debt transactions, the `paid` boolean utilizes inverted logic compared to standard income/expenses:
- `paid = true`: The loan or debt is currently active/outstanding and impacts net worth/totals.
- `paid = false`: The credit/debt has been settled or repaid.

```mermaid
flowchart TD
    A["Create Credit/Debt Transaction"] --> B{"Is Transaction Paid?"}
    B -->|Paid = true| C["Active Outstanding Balance (Impacts Totals)"]
    B -->|Paid = false| D["Settled / Inactive"]
    C --> E["User receives/repays funds"]
    E --> F["Mark as Paid = false"]
    F --> D
```

Sources: `[budget/lib/database/tables.dart:44-50]`, `[budget/lib/database/tables.dart:310-314]()`, `[budget/lib/pages/addTransactionPage.dart:252-259]()`

---

## Scanner Templates and Delete Logs

### Scanner Templates
Scanner templates allow the application to parse incoming push notifications or emails (e.g., banking alerts) to automatically extract transaction details, amounts, and titles. They map text patterns to database categories.

### Delete Logs
Cashew maintains an audit trail of deleted entities via the `DeleteLogType` enumeration `[budget/lib/database/tables.dart:214-222]`. This covers:
- `TransactionWallet`
- `TransactionCategory`
- `Budget`
- `CategoryBudgetLimit`
- `Transaction`
- `TransactionAssociatedTitle`
- `ScannerTemplate`
- `Objective`

These logs power recovery features and the transaction activity log (`ActivityPage`) `[budget/lib/widgets/showChangelog.dart:67]()`.

Sources: `[budget/lib/database/tables.dart:214-222]()`, `[budget/lib/pages/activityPage.dart:1-25]()`

---

## Bill Splitter & Entity Relationships

The Bill Splitter feature allows users to divide expenses among multiple participants (`SplitPerson` and `BillSplitterItem`) and automatically generate loan or credit transactions linked directly to `Objective` entities `[budget/lib/pages/billSplitter.dart:39-98]()`.

### Entity Relationship Diagram

```mermaid
erDiagram
    TRANSACTION ||--o{ OBJECTIVE : "linked via objectiveFk"
    TRANSACTION ||--o{ ASSOCIATED_TITLE : "matches title"
    CATEGORY ||--o{ ASSOCIATED_TITLE : "categorizes"
    WALLET ||--o{ OBJECTIVE : "belongs to walletFk"
    
    TRANSACTION {
        string transactionPk
        string categoryFk
        string walletFk
        string objectiveFk
        TransactionSpecialType type
        bool paid
    }
    
    OBJECTIVE {
        string objectivePk
        ObjectiveType type
        double amount
        bool income
    }
    
    ASSOCIATED_TITLE {
        string associatedTitlePk
        string categoryFk
        string title
        bool isExactMatch
    }
```

Sources: `[budget/lib/database/tables.dart:514-539]()`, `[budget/lib/database/tables.dart:394-408]()`, `[budget/lib/database/tables.dart:274-336]()`

---

# Page: Queries, Migrations & Preview Data

# Queries, Migrations & Preview Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [budget/lib/database/generatePreviewData.dart](budget/lib/database/generatePreviewData.dart)
- [budget/lib/database/tables.dart](budget/lib/database/tables.dart)
- [budget/lib/database/tables.g.dart](budget/lib/database/tables.g.dart)
- [budget/lib/functions.dart](budget/lib/functions.dart)
- [budget/lib/main.dart](budget/lib/main.dart)
- [budget/lib/pages/addTransactionPage.dart](budget/lib/pages/addTransactionPage.dart)
- [budget/lib/widgets/showChangelog.dart](budget/lib/widgets/showChangelog.dart)
- [budget/pubspec.lock](budget/pubspec.lock)
- [budget/pubspec.yaml](budget/pubspec.yaml)

</details>



This page details the reactive query architecture powered by the Drift ORM, schema versioning strategies, code-generated table bindings, and the preview/demo data generation framework within the Cashew codebase.

---

## 1. Reactive Drift Query Patterns

Cashew utilizes **Drift** as its reactive SQLite database abstraction layer (`budget/lib/database/tables.dart`) [budget/lib/database/tables.dart:17](). Reactive queries are established by wrapping SQL SELECT statements into Dart streams (`watch()`), allowing user interfaces to automatically rebuild whenever underlying records change (insert, update, delete).

The global database instance is initialized via `constructDb('db')` during app startup in `budget/lib/main.dart` [budget/lib/main.dart:52](). Repositories and UI components subscribe to these streams using Drift's reactive query builders, mapping table rows directly into strongly-typed domain data models (e.g., `Transaction`, `TransactionWallet`, `Budget`).

```mermaid
graph TD
  A["Database Mutation (Insert/Update/Delete)"] --> B["Drift Query Engine"]
  B --> C["Stream Watcher Emit"]
  C --> D["Stateful Widgets / Provider Listeners"]
  D --> E["UI Rebuild (e.g., TransactionsListPage)"]

  subgraph Code Entities
    B["database.select() / .watch()"]
    C["Stream<List<T>>"]
  end
```
*Sources: [budget/lib/database/tables.dart:17](), [budget/lib/main.dart:52]()*

---

## 2. Schema Versioning & Generated Code (`tables.g.dart`)

The SQLite database schema is versioned globally through `schemaVersionGlobal` defined in `budget/lib/database/tables.dart` [budget/lib/database/tables.dart:29](). 

### Schema Migrations
Database upgrades are managed through Drift's migration API, referencing schema snapshots and migration callbacks. Custom type converters such as `IntListInColumnConverter`, `BudgetTransactionFiltersListInColumnConverter`, and `StringListInColumnConverter` handle complex Dart types (like `List<int>` or custom enums) by serializing them into JSON strings inside SQLite columns [budget/lib/database/tables.dart:132-199]().

### Generated Table Bindings (`tables.g.dart`)
The `build_runner` package compiles table definitions from `tables.dart` into `tables.g.dart`. This generated file contains concrete table classes such as `$WalletsTable`, column descriptors (`GeneratedColumn`), integrity validators (`validateIntegrity`), and row mapping functions (`map`) [budget/lib/database/tables.g.dart:6-174]().

```mermaid
graph TD
  A["tables.dart (Table Definitions)"] --> B["build_runner / drift_dev"]
  B --> C["tables.g.dart (Generated Code)"]
  C --> D["$WalletsTable Class"]
  C --> E["GeneratedColumn / TypeConverters"]
  C --> F["Row Mapping (map)"]

  subgraph Code Entities
    A["budget/lib/database/tables.dart"]
    C["budget/lib/database/tables.g.dart"]
    D["$WalletsTable"]
  end
```
*Sources: [budget/lib/database/tables.dart:29](), [budget/lib/database/tables.dart:132-199](), [budget/lib/database/tables.g.dart:6-174]()`*

---

## 3. Demo Preview Data Generation

Cashew includes a preview data generator (`budget/lib/database/generatePreviewData.dart`) that populates the SQLite database with mock accounts, budgets, goals, and transactions to showcase the app's visualization features [budget/lib/database/generatePreviewData.dart:77-226]().

### Preview Data Lifecycle
1. **Generation (`generatePreviewData`)**: Sets the `previewDemo` setting to `true`, provisions default categories, creates mock wallets (`walletPk: "0"` for Bank, `"10"` for Euros, `"11"` for Bitcoin), adds sample budgets (e.g., "Vacation"), objectives ("Trip Savings Jar", "Car Payment Loan"), and inserts associated transactions with `MethodAdded.preview` [budget/lib/database/generatePreviewData.dart:78-226]().
2. **Cleanup (`deletePreviewData`)**: Queries all preview-flagged transactions using `database.getAllPreviewTransactions()`, removes associated mock wallets, resets primary wallet selections, and clears delete logs [budget/lib/database/generatePreviewData.dart:18-75]().

```mermaid
graph TD
  A["User Enters Preview Mode"] --> B["generatePreviewData()"]
  B --> C["createDefaultCategories()"]
  B --> D["createOrUpdateWallet() (Wallets: 0, 10, 11)"]
  B --> E["createOrUpdateBudget() (Budget: 10)"]
  B --> F["createOrUpdateObjective() (Objectives: 10, 11)"]
  B --> G["createOrUpdateTransaction() (MethodAdded.preview)"]
  
  H["User Exits Preview Mode"] --> I["deletePreviewData()"]
  I --> J["database.getAllPreviewTransactions()"]
  I --> K["database.deleteTransactions()"]
  I --> L["database.deleteWallet()"]
  I --> M["database.deleteAllDeleteLogs()"]

  subgraph Code Entities
    B["budget/lib/database/generatePreviewData.dart:77-226()"]
    I["budget/lib/database/generatePreviewData.dart:18-75()"]
    G["MethodAdded.preview"]
  end
```
*Sources: [budget/lib/database/generatePreviewData.dart:18-226]()*

---

# Page: Transaction Management

# Transaction Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [budget/lib/pages/transactionsListPage.dart](budget/lib/pages/transactionsListPage.dart)
- [budget/lib/widgets/transactionEntries.dart](budget/lib/widgets/transactionEntries.dart)

</details>



This document provides a high-level overview of the transaction management system in the Cashew budget tracking application. It covers the core transaction data model and summarizes how transactions are created, edited, displayed, filtered, and managed across the application.

For detailed information, refer to the child pages:
- [Adding & Editing Transactions](#3.1) — Details on the transaction creation and modification flow in `AddTransactionPage`, amount selection, category selection, and attachments.
- [Special Transaction Types](#3.2) — Covers subscriptions, repetitive, upcoming/overdue, and credit/debt (loan) transactions and their paid-state workflows.
- [Transaction Lists, Search & Filters](#3.3) — Explains the transactions list page, search page, filter system, selection app bar, and entry widgets.

---

## Transaction Data Model

The backbone of transaction management is the `Transaction` table and its associated Drift entity classes defined in the database schema. Each transaction records financial properties such as amount, date, wallet reference, category/subcategory, and specific special types.

```mermaid
classDiagram
    class Transaction {
        +String transactionPk
        +String pairedTransactionFk
        +String name
        +double amount
        +String note
        +String categoryFk
        +String subCategoryFk
        +String walletFk
        +DateTime dateCreated
        +DateTime dateTimeModified
        +bool income
        +TransactionSpecialType type
        +bool paid
    }
```
*Figure: The `Transaction` table entity structure.*

Sources: [budget/lib/database/tables.dart:251-340]()

---

## 3.1 Adding & Editing Transactions

The creation and modification of individual transactions are handled primarily through `AddTransactionPage`. Users input financial amounts, assign categories and subcategories, choose accounts (wallets), attach notes, and manage attachments or related metadata. 

For deep technical details on form state, decimal handling, amount input workflows, and attachment handling, see [Adding & Editing Transactions](#3.1).

Sources: [budget/lib/pages/addTransactionPage.dart:1-100]()

---

## 3.2 Special Transaction Types

Cashew supports specialized financial entries beyond standard income and expenses. These include recurring subscriptions, repetitive transactions, scheduled upcoming/overdue items, and debt/credit loan records. Each type triggers specific recurring workflows and paid-state transitions.

For comprehensive coverage of subscription scheduling, loan tracking, and recurrence logic, see [Special Transaction Types](#3.2).

Sources: [budget/lib/database/tables.dart:44-50]()

---

## 3.3 Transaction Lists, Search & Filters

Transactions are displayed using dynamic container widgets like `TransactionEntries` and rendered within `TransactionsListPage`. Users can perform deep filtering by date, wallet, category, or custom query strings via `TransactionsSearchPage`, and manage multi-selection batch operations using `SelectedTransactionsAppBar`.

```mermaid
graph TD
    A["TransactionsListPage"] --> B["MonthSelector"]
    A --> C["TransactionEntries"]
    C --> D["TransactionEntry"]
    A --> E["TransactionsSearchPage"]
    A --> F["SelectedTransactionsAppBar"]
```
*Figure: Transaction list navigation and display components.*

For full details on list slivers, search mechanics, filter rules, and selection widgets, see [Transaction Lists, Search & Filters](#3.3).

Sources: [budget/lib/pages/transactionsListPage.dart:28-185](), [budget/lib/widgets/transactionEntries.dart:42-127]()

---

# Page: Adding & Editing Transactions

# Adding & Editing Transactions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [budget/lib/database/tables.dart](budget/lib/database/tables.dart)
- [budget/lib/functions.dart](budget/lib/functions.dart)
- [budget/lib/main.dart](budget/lib/main.dart)
- [budget/lib/pages/addBudgetPage.dart](budget/lib/pages/addBudgetPage.dart)
- [budget/lib/pages/addCategoryPage.dart](budget/lib/pages/addCategoryPage.dart)
- [budget/lib/pages/addTransactionPage.dart](budget/lib/pages/addTransactionPage.dart)
- [budget/lib/pages/addWalletPage.dart](budget/lib/pages/addWalletPage.dart)
- [budget/lib/pages/editAssociatedTitlesPage.dart](budget/lib/pages/editAssociatedTitlesPage.dart)
- [budget/lib/pages/editBudgetPage.dart](budget/lib/pages/editBudgetPage.dart)
- [budget/lib/pages/editCategoriesPage.dart](budget/lib/pages/editCategoriesPage.dart)
- [budget/lib/pages/editWalletsPage.dart](budget/lib/pages/editWalletsPage.dart)
- [budget/lib/widgets/selectAmount.dart](budget/lib/widgets/selectAmount.dart)
- [budget/lib/widgets/selectCategory.dart](budget/lib/widgets/selectCategory.dart)
- [budget/lib/widgets/showChangelog.dart](budget/lib/widgets/showChangelog.dart)
- [budget/pubspec.lock](budget/pubspec.lock)
- [budget/pubspec.yaml](budget/pubspec.yaml)

</details>



This document covers the transaction management system in Cashew, focusing specifically on how transactions are created, modified, and handled via `AddTransactionPage`. It details amount selection, category selection, and attachments. For information about special transaction types like subscriptions or upcoming transactions, see [Special Transaction Types](#3.2).

## Overview

The transaction system is a core component of the Cashew app, allowing users to record their financial activities. Transactions represent money movements (income or expenses) and can be associated with categories, accounts, budgets, and objectives (goals/loans).

```mermaid
flowchart TD
    subgraph "Transaction Creation Flow"
        User["User"] --> InitiateAdd["Initiate Add Transaction\nAddTransactionPage"]
        InitiateAdd --> SelectType["Select Transaction Type\nTransactionSpecialType"]
        SelectType --> EnterDetails["Enter Transaction Details"]
        EnterDetails --> Save["Save Transaction\naddTransactionLocked()"]
        
        EnterDetails --> |Required| Amount["Set Amount\nSelectAmount"]
        EnterDetails --> |Required| Category["Select Category\nSelectCategory"]
        EnterDetails --> |Required| Account["Select Account\nwalletFk"]
        EnterDetails --> |Optional| Title["Enter Title\nselectedTitle"]
        EnterDetails --> |Optional| Date["Set Date\nselectedDate"]
        EnterDetails --> |Optional| Note["Add Note\nselectedNotes"]
        EnterDetails --> |Optional| Budget["Add to Budget\nselectedBudgetPk"]
        EnterDetails --> |Optional| Objective["Add to Objective\nselectedObjectivePk"]
    end
```

Sources: 
- [budget/lib/pages/addTransactionPage.dart:90-131]()
- [budget/lib/database/tables.dart:273-340]()

## Transaction Data Model

Transactions in Cashew are represented by the `Transaction` class in the database schema (`tables.dart`). Each transaction contains core information about a financial activity.

### Core Fields

| Field | Type | Description |
|-------|------|-------------|
| `transactionPk` | String | Unique identifier for the transaction |
| `name` | String | Title of the transaction |
| `amount` | double | Transaction amount (positive for income, negative for expense) |
| `note` | String | Additional details or notes about the transaction |
| `categoryFk` | String | Foreign key to the associated category |
| `subCategoryFk` | String | Optional foreign key to a subcategory |
| `walletFk` | String | Foreign key to the associated account/wallet |
| `dateCreated` | DateTime | Date and time of the transaction |
| `income` | bool | Flag indicating whether the transaction is income (true) or expense (false) |
| `paid` | bool | Flag indicating whether the transaction has been paid/completed |

### Relationships with Other Entities

```mermaid
erDiagram
    Transaction ||--o{ TransactionWallet : "walletFk"
    Transaction ||--o{ TransactionCategory : "categoryFk"
    Transaction ||--o{ TransactionCategory : "subCategoryFk"
    Transaction ||--o| Budget : "selectedBudgetPk"
    Transaction ||--o| Objective : "selectedObjectivePk"
    Transaction ||--|| Transaction : "pairedTransactionPk"
    
    TransactionWallet {
        string walletPk
        string name
        string currency
    }
    
    TransactionCategory {
        string categoryPk
        string name
        string mainCategoryPk
    }
    
    Budget {
        string budgetPk
        string name
    }
    
    Objective {
        string objectivePk
        string name
        enum type
    }
```

Sources:
- [budget/lib/database/tables.dart:273-340]()
- [budget/lib/database/tables.dart:250-270]()
- [budget/lib/database/tables.dart:343-373]()
- [budget/lib/database/tables.dart:422-475]()
- [budget/lib/database/tables.dart:514-539]()

## Adding Transactions

The transaction creation process is handled by the `AddTransactionPage` widget, which collects all necessary information from the user.

### UI Flow and Components

```mermaid
sequenceDiagram
    participant User
    participant AddTransactionPage
    participant TextInput
    participant SelectCategory
    participant SelectAmount
    participant ShowDatePicker
    participant Database

    User->>AddTransactionPage: Tap add transaction button
    AddTransactionPage->>User: Display transaction form
    
    User->>SelectAmount: Enter amount
    SelectAmount->>AddTransactionPage: setSelectedAmount()
    
    User->>SelectCategory: Select category
    SelectCategory->>AddTransactionPage: setSelectedCategory()
    
    User->>TextInput: Enter title
    TextInput->>AddTransactionPage: setSelectedTitle()
    
    User->>ShowDatePicker: Set date/time
    ShowDatePicker->>AddTransactionPage: Update selectedDate
    
    User->>AddTransactionPage: Tap Save
    AddTransactionPage->>AddTransactionPage: addTransactionLocked()
    AddTransactionPage->>Database: createOrUpdateTransaction()
    Database->>AddTransactionPage: Return success
    AddTransactionPage->>User: Close page, display confirmation
```

Sources:
- [budget/lib/pages/addTransactionPage.dart:90-131]()
- [budget/lib/pages/addTransactionPage.dart:133-623]()
- [budget/lib/widgets/textInput.dart:67-312]()

### Key Methods for Adding a Transaction

The main logic for adding a transaction is in the `addTransactionLocked()` method, which validates and persists data:

```mermaid
flowchart TD
    Start["addTransaction()"] --> Lock["lockAddTransaction = true"]
    Lock --> AddLocked["addTransactionLocked()"]
    AddLocked --> ProcessAssociatedTitles["Add associated titles for category"]
    ProcessAssociatedTitles --> CreateTransaction["createTransaction()"]
    CreateTransaction --> CheckRelatedTransfers["Check for related transfers"]
    CheckRelatedTransfers --> SaveTransaction["database.createOrUpdateTransaction()"]
    SaveTransaction --> HandleRecurring["Set up notifications if recurring"]
    HandleRecurring --> Unlock["lockAddTransaction = false"]
    Unlock --> End["Return result"]
```

Sources:
- [budget/lib/pages/addTransactionPage.dart:391-623]()

## Amount & Category Selection, and Attachments

### Amount Selection (`SelectAmount`)
Amount selection is handled by the `SelectAmount` widget (`lib/widgets/selectAmount.dart`), offering:
- Custom calculator / expression evaluation (`math_expressions`).
- Custom numeric keypads supporting decimal separators per user settings (`getDecimalSeparator()`).
- Wallet currency alignment (`walletPkForCurrency`).

Sources:
- [budget/lib/widgets/selectAmount.dart:55-107]()
- [budget/lib/widgets/selectAmount.dart:110-195]()

### Category Selection (`SelectCategory`)
Category selection is managed within transaction entry and category selection pickers. Main categories and subcategories are loaded via reactive streams from Drift (`database.watchAllMainCategoriesWithDetails()`), ensuring category constraints (income vs expense flags) match the active transaction type.

Sources:
- [budget/lib/pages/addTransactionPage.dart:351-365]()
- [budget/lib/pages/editCategoriesPage.dart:135-148]()

### Attachments & Media
Attachments are managed via `UploadAttachment` utilities (`lib/struct/uploadAttachment.dart`) and `image_picker`, allowing users to attach receipt photos or documents directly to a transaction entry.

Sources:
- [budget/lib/struct/uploadAttachment.dart]()
- [budget/lib/pages/addTransactionPage.dart:18-58]()

## Editing Transactions

Editing an existing transaction uses the same UI layout as adding, but pre-populates values using the passed `Transaction` instance.

### Handling Paired Transactions

For paired transactions (such as account transfers), the app provides an option to update both counterpart transactions simultaneously via `updateCloselyRelatedBalanceTransfer()`:

```mermaid
flowchart TD
    EditTransaction["Edit Transaction"] --> CheckPaired["Check for paired transaction"]
    CheckPaired -->|Has paired| ShowDialog["Show update confirmation dialog"]
    ShowDialog -->|Update both| UpdatePair["Update both transactions"]
    ShowDialog -->|Update single| UpdateSingle["Update only this transaction"]
    CheckPaired -->|No paired| UpdateSingle
    UpdatePair --> Save["database.createOrUpdateTransaction()"]
    UpdateSingle --> Save
```

Sources:
- [budget/lib/pages/addTransactionPage.dart:476-547]()

Sources:
- [budget/lib/pages/addTransactionPage.dart:1-624]()
- [budget/lib/database/tables.dart:44-50]()
- [budget/lib/widgets/selectAmount.dart:55-107]()

---

# Page: Special Transaction Types

# Special Transaction Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [budget/lib/pages/creditDebtTransactionsPage.dart](budget/lib/pages/creditDebtTransactionsPage.dart)
- [budget/lib/pages/subscriptionsPage.dart](budget/lib/pages/subscriptionsPage.dart)
- [budget/lib/pages/upcomingOverdueTransactionsPage.dart](budget/lib/pages/upcomingOverdueTransactionsPage.dart)
- [budget/lib/struct/upcomingTransactionsFunctions.dart](budget/lib/struct/upcomingTransactionsFunctions.dart)
- [budget/lib/widgets/selectedTransactionsAppBar.dart](budget/lib/widgets/selectedTransactionsAppBar.dart)
- [budget/lib/widgets/transactionEntry/transactionEntry.dart](budget/lib/widgets/transactionEntry/transactionEntry.dart)
- [budget/lib/widgets/transactionEntry/transactionEntryTag.dart](budget/lib/widgets/transactionEntry/transactionEntryTag.dart)

</details>



## Purpose and Scope

This document details the architecture, data flows, and paid-state workflows for special transaction types in Cashew. Beyond standard income and expense items, Cashew implements specialized transaction categories handled via `TransactionSpecialType` (`budget/database/tables.dart`) to support recurring schedules, reminders, overdue tracking, and debt/credit (loan) management.

For standard entry creation flows, refer to [Adding & Editing Transactions](#3.1).

---

## Overview of Special Transaction Types

Cashew extends basic transaction models with specialized fields for recurrence rules (`BudgetReoccurence`), end dates, and objective tracking (`ObjectiveType.loan`). The core special transaction types are modeled via the `TransactionSpecialType` enum and processed through dedicated structural logic.

```mermaid
graph TD
    Trans["Transaction (database/tables.dart)"] --> Sub["TransactionSpecialType.subscription<br/>(subscriptionsPage.dart)"]
    Trans --> Rep["TransactionSpecialType.repetitive<br/>(upcomingTransactionsFunctions.dart)"]
    Trans --> Up["TransactionSpecialType.upcoming<br/>(upcomingOverdueTransactionsPage.dart)"]
    Trans --> Cred["TransactionSpecialType.credit<br/>(creditDebtTransactionsPage.dart)"]
    Trans --> Deb["TransactionSpecialType.debt<br/>(creditDebtTransactionsPage.dart)"]
    
    Sub --"createNewSubscriptionTransaction()"--> NextSub["Create Next Occurrence"]
    Rep --"createNewSubscriptionTransaction()"--> NextRep["Create Next Occurrence"]
    Up --"markAsPaid()"--> PaidUp["Mark as Paid Workflow"]
    Cred --"Settle Workflow"--> SettleCred["Mark as Collected/Paid"]
    Deb --"Settle Workflow"--> SettleDeb["Mark as Settled/Paid"]
```

Sources:
- [budget/lib/struct/upcomingTransactionsFunctions.dart:21-133]()
- [budget/lib/pages/subscriptionsPage.dart:31-123]()
- [budget/lib/pages/creditDebtTransactionsPage.dart:38-160]()

---

## Subscription Transactions

Subscription transactions represent recurring financial obligations (e.g., streaming services, monthly memberships). They are managed via `SubscriptionsPage` and evaluated using recurrence logic.

### Key Properties & Lifecycle

```mermaid
classDiagram
    class Transaction {
        +String transactionPk
        +TransactionSpecialType type
        +BudgetReoccurence reoccurrence
        +int periodLength
        +DateTime dateCreated
        +DateTime endDate
        +bool createdAnotherFutureTransaction
    }
    class SubscriptionsPage {
        +SelectedSubscriptionsType selectedType
        +scrollToTop()
    }
    SubscriptionsPage --> Transaction : "Streams getAllSubscriptions()"
```

When a subscription transaction is marked as paid, `createNewSubscriptionTransaction()` computes the next occurrence date based on `reoccurrence` (`daily`, `weekly`, `monthly`, `yearly`) and `periodLength`, then inserts a new unpaid transaction record with a generated predictable key.

### Implementation Details

- **UI Routing & List:** `SubscriptionsPage` (`budget/lib/pages/subscriptionsPage.dart:31-170`) handles streaming subscription instances via `database.getAllSubscriptions()`.
- **Auto-Generation:** `createNewSubscriptionTransaction()` (`budget/lib/struct/upcomingTransactionsFunctions.dart:21-133`) checks `transaction.createdAnotherFutureTransaction`, verifies end dates and goal targets (`Objective`), and persists the subsequent instance.

Sources:
- [budget/lib/pages/subscriptionsPage.dart:31-170]()
- [budget/lib/struct/upcomingTransactionsFunctions.dart:21-133]()

---

## Repetitive Transactions

Repetitive transactions use `TransactionSpecialType.repetitive` (`budget/lib/struct/upcomingTransactionsFunctions.dart:25-26`) to handle routine manual tasks or non-subscription recurring entries.

### Key Differences from Subscriptions
- Handled through identical recurrence calculation rules as subscriptions via `createNewSubscriptionTransaction()`.
- Typically displayed in scheduled views or custom notification queues rather than the dedicated subscription totals screen.

Sources:
- [budget/lib/struct/upcomingTransactionsFunctions.dart:21-133]()

---

## Upcoming and Overdue Transactions

Upcoming transactions are scheduled one-time future entries. Once their scheduled `dateCreated` passes without payment, they transition to an overdue state.

### Upcoming Transaction State Flow

```mermaid
stateDiagram-v2
    [*] --> Scheduled: AddTransactionPage (selectedType = upcoming)
    Scheduled --> Overdue: dateCreated < DateTime.now() && paid == false
    Scheduled --> Paid: markAsPaid() executed
    Overdue --> Paid: markAsPaid() executed
    Scheduled --> Skipped: markAsSkipped() executed
    Overdue --> Skipped: markAsSkipped() executed
    Paid --> [*]
    Skipped --> [*]
```

### Key Management Functions
- **View Widget:** `UpcomingOverdueTransactions` (`budget/lib/pages/upcomingOverdueTransactionsPage.dart:36-149`) watches transactions using `database.watchAllOverdueUpcomingTransactions()` or `database.watchTotalWithCountOfUpcomingOverdue()`.
- **Status Mutations:** Functions like `markAsPaid()`, `markAsSkipped()`, and unpay routines mutate transaction state flags within `upcomingTransactionsFunctions.dart`.

Sources:
- [budget/lib/pages/upcomingOverdueTransactionsPage.dart:36-149]()
- [budget/lib/struct/upcomingTransactionsFunctions.dart:511-573]()

---

## Credit and Debt Transactions

Credit and debt transactions track external loans—either money owed to the user (`isCredit = true`) or money the user owes (`isCredit = false`).

### Loan Architecture

```mermaid
graph TD
    CreditDebtPage["CreditDebtTransactions<br/>(creditDebtTransactionsPage.dart)"] --> OneTime["One-Time Loans<br/>database.watchAllCreditDebtTransactions()"]
    CreditDebtPage --> LongTerm["Long-Term Loans<br/>ObjectiveList(objectiveType: ObjectiveType.loan)"]
    
    OneTime --> Settle["Settlement Workflow:<br/>Zero out impact or spawn partial objective"]
    LongTerm --> Obj["Managed via Objective Entities"]
```

### Settlement Process
Within `CreditDebtTransactions` (`budget/lib/pages/creditDebtTransactionsPage.dart:38-160`), users can review one-time loan entries or switch tabs to view long-term loans tracked via `ObjectiveList`. Full settlement zeros out transaction impacts, while partial settlements can automatically spawn objective allocations.

Sources:
- [budget/lib/pages/creditDebtTransactionsPage.dart:38-160]()
- [budget/lib/struct/upcomingTransactionsFunctions.dart:357-508]()

---

## Transaction UI and User Interaction

Special transactions expose contextual metadata, action buttons, and tag wrappers within the list interface.

### Transaction Entry Components

```mermaid
flowchart TD
    TE["TransactionEntry<br/>(transactionEntry.dart)"] --> TET["TransactionEntryTag<br/>(transactionEntryTag.dart)"]
    TET --> AccountTag["Wallet Color & Name Tag"]
    TET --> SubCatTag["SubCategoryTag"]
    TET --> BudgetTag["Budget Tag"]
    TET --> ObjTag["ObjectivePercentTag"]
    
    TE --> Action["Action Trigger:<br/>Pay / Collect / Settle"]
```

- **Badges and Tags:** `TransactionEntryTag` (`budget/lib/widgets/transactionEntry/transactionEntryTag.dart:14-168`) evaluates flags such as `transaction.subCategoryFk`, `transaction.objectiveFk`, and `transaction.sharedReferenceBudgetPk` to render corresponding container tags.
- **Batch Processing:** `SelectedTransactionsAppBar` (`budget/lib/widgets/selectedTransactionsAppBar.dart:33-135`) coordinates multi-item selection using `globalSelectedID`, powering batch deletions, bulk date modifications, and aggregate calculation streams like `database.watchTotalSpentGivenList()`.

Sources:
- [budget/lib/widgets/transactionEntry/transactionEntry.dart:91-156]()
- [budget/lib/widgets/transactionEntry/transactionEntryTag.dart:14-168]()
- [budget/lib/widgets/selectedTransactionsAppBar.dart:33-135]()

---

## Implementation Details

### Predictable Key Generation
When recurring entries generate subsequent futures, the app utilizes `updatePredictableKey()` to format predictable string identifiers (`originalKey::predict::counter`). This ensures synchronized clients produce identical primary keys for automated occurrences.

### Auto-Payment Execution
Background routines and settings checks invoke automated processing helpers (e.g., `markSubscriptionsAsPaid()`, `markUpcomingAsPaid()`) to locate due items, update drift table records, and spawn subsequent cycle entries without manual user intervention.

Sources:
- [budget/lib/struct/upcomingTransactionsFunctions.dart:21-133]()
- [budget/lib/struct/upcomingTransactionsFunctions.dart:192-212]()

---

# Page: Transaction Lists, Search & Filters

# Transaction Lists, Search & Filters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [budget/lib/pages/transactionFilters.dart](budget/lib/pages/transactionFilters.dart)
- [budget/lib/pages/transactionsListPage.dart](budget/lib/pages/transactionsListPage.dart)
- [budget/lib/pages/transactionsSearchPage.dart](budget/lib/pages/transactionsSearchPage.dart)
- [budget/lib/widgets/transactionEntry/transactionEntryAmount.dart](budget/lib/widgets/transactionEntry/transactionEntryAmount.dart)

</details>



This page covers the architecture and implementation of transaction list views, advanced search capabilities, filter state management, multi-selection bars, and entry visualization widgets within the Cashew application.

Sources: `budget/lib/pages/transactionsListPage.dart:1-429`, `budget/lib/pages/transactionsSearchPage.dart:1-451`, `budget/lib/pages/transactionFilters.dart:1-1605`, `budget/lib/widgets/transactionEntry/transactionEntryAmount.dart:1-144`

---

## 1. Transactions List Page & Month Navigation

The primary transaction listing interface is handled by `TransactionsListPage` and its state class `TransactionsListPageState` [budget/lib/pages/transactionsListPage.dart:28-35]. This page organizes transactions chronologically or by month using a paginated layout combined with a scrollable wrapper.

### Key Components & Data Flow
- **`ScrollController` & `PageController`**: Manages vertical scrolling and horizontal/page-based month navigation (`_pageController` initialized with an offset page index) [budget/lib/pages/transactionsListPage.dart:38-39].
- **`MonthSelector`**: Synchronizes date ranges with the current page view, allowing users to jump across months [budget/lib/pages/transactionsListPage.dart:175-185].
- **Nested Scrolling**: Utilizes `NestedScrollView` to wrap custom slivers, supporting pinned headers and scroll overlap absorbers (`SliverOverlapAbsorber`, `MultiSliver`) [budget/lib/pages/transactionsListPage.dart:163-174].
- **Filter Persistence**: Loads and stores filters via `appStateSettings["transactionsListPageSetFiltersString"]` [budget/lib/pages/transactionsListPage.dart:67-71].

```mermaid
graph TD
  A["User Action: Scroll/Tap Month"] --> B["TransactionsListPageState"]
  B --> C["PageController animateToPage"]
  B --> D["MonthSelectorState"]
  B --> E["NestedScrollView & SliverOverlapAbsorber"]
  E --> F["TransactionEntries Widget"]

  subclass["Code Entities"]
  style A fill:none
  style B fill:none
  style C fill:none
  style D fill:none
  style E fill:none
  style F fill:none
```
*Figure 1: Transactions list navigation data flow connecting UI interactions to controller and sliver components.*

Sources: `budget/lib/pages/transactionsListPage.dart:28-185`

---

## 2. Transactions Search Page & Query Parsing

The search interface is encapsulated in `TransactionsSearchPage` and `TransactionsSearchPageState` [budget/lib/pages/transactionsSearchPage.dart:29-40]. It provides real-time query filtering, debounced text input, and quick filter toggles.

### Query Processing & Debouncing
- **`Debouncer`**: Delays query updates by 500 milliseconds to optimize database search queries during rapid typing [budget/lib/pages/transactionsSearchPage.dart:46].
- **Search Query Analyzers**: Parses raw text strings to extract embedded parameters such as date ranges (`parseSearchQueryForDateTimeText`) and amount boundaries (`parseSearchQueryForAmountText`) [budget/lib/pages/transactionsSearchPage.dart:113-118].
- **Date Range Picking**: Integrates `showCustomDateRangePicker` to filter transactions across custom epochs or all-time bounds [budget/lib/pages/transactionsSearchPage.dart:133-142].

```mermaid
graph TD
  UI["TransactionsSearchPage UI"] -->|Input Text| Debouncer["Debouncer (500ms)"]
  Debouncer --> QueryParser["parseSearchQueryForDateTimeText & AmountText"]
  QueryParser --> SearchFiltersModel["SearchFilters Object"]
  SearchFiltersModel --> DBQuery["Drift Database Reactive Query"]

  subclass["Search Pipeline Entities"]
  style UI fill:none
  style Debouncer fill:none
  style QueryParser fill:none
  style SearchFiltersModel fill:none
  style DBQuery fill:none
```
*Figure 2: Search pipeline showing text input debouncing and query parsing leading to database retrieval.*

Sources: `budget/lib/pages/transactionsSearchPage.dart:29-156`

---

## 3. Filtering Architecture & `SearchFilters` Model

Filtering logic across lists and search results is centralized in the `SearchFilters` class [budget/lib/pages/transactionFilters.dart:26-90]. It maintains state across multiple dimensions.

### Filter Dimensions
- **Entity Foreign Keys**: `walletPks`, `categoryPks`, `subcategoryPks`, `budgetPks`, `objectivePks` [budget/lib/pages/transactionFilters.dart:71-78].
- **Transaction Attributes**: `expenseIncome`, `positiveCashFlow`, `paidStatus`, `transactionTypes`, `methodAdded` [budget/lib/pages/transactionFilters.dart:79-85].
- **Ranges & Queries**: `amountRange`, `dateTimeRange`, `searchQuery`, `titleContains`, `noteContains` [budget/lib/pages/transactionFilters.dart:86-90].
- **Methods**: Provides `copyWith()`, `clearSearchFilters()`, and `isClear()` to evaluate filter states and serialize preferences [budget/lib/pages/transactionFilters.dart:92-160].
- **UI Sheet**: `TransactionFiltersSelection` renders filter chips and selection options within bottom sheet popups [budget/lib/pages/transactionsListPage.dart:81-93].

Sources: `budget/lib/pages/transactionFilters.dart:26-160`, `budget/lib/pages/transactionsListPage.dart:81-102`

---

## 4. Selection Management & AppBar

When users long-press or select transactions within list or search pages, a multi-selection state is activated via `globalSelectedID` and managed by `SelectedTransactionsAppBar` [budget/lib/pages/transactionsSearchPage.dart:160-169].

- **Back Button Interception**: `WillPopScope` captures hardware/swipe back gestures to clear active selections before popping the route [budget/lib/pages/transactionsSearchPage.dart:160-169].
- **Action Bar**: Provides batch operations (delete, edit, duplicate) across selected transaction identifiers.

Sources: `budget/lib/pages/transactionsSearchPage.dart:160-169`, `budget/lib/pages/transactionsListPage.dart:40`

---

## 5. Transaction Entry Widgets & Amount Rendering

Individual transaction items rendered within lists rely on modular widgets, notably `TransactionEntryAmount` for monetary display and formatting [budget/lib/widgets/transactionEntry/transactionEntryAmount.dart:14-24].

### Amount Calculation & Formatting
- **Multi-Currency Conversion**: Computes primary currency equivalents using `amountRatioToPrimaryCurrencyGivenPk` [budget/lib/widgets/transactionEntry/transactionEntryAmount.dart:27-29].
- **Animated Count**: Wraps amounts in `CountNumber` and `AnimatedSizeSwitcher` for smooth state transitions [budget/lib/widgets/transactionEntry/transactionEntryAmount.dart:36-44].
- **Dynamic Coloring**: `getTransactionAmountColor` evaluates transaction types (credit, debt, transfers, paid status, overdue/upcoming) to return context-appropriate text and background colors [budget/lib/widgets/transactionEntry/transactionEntryAmount.dart:106-143].
  - Unpaid loans/debt apply specific warning colors (`unPaidOverdue`, `unPaidUpcoming`) [budget/lib/widgets/transactionEntry/transactionEntryAmount.dart:107-118].
  - Balance transfers (`categoryFk == "0"`) adapt to user color preferences [budget/lib/widgets/transactionEntry/transactionEntryAmount.dart:134-141].

Sources: `budget/lib/widgets/transactionEntry/transactionEntryAmount.dart:14-144`

---

# Page: Budget Management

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

# Page: Budget Creation & Editing

# Budget Creation & Editing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [budget/lib/pages/addBudgetPage.dart](budget/lib/pages/addBudgetPage.dart)
- [budget/lib/pages/addCategoryPage.dart](budget/lib/pages/addCategoryPage.dart)
- [budget/lib/pages/addWalletPage.dart](budget/lib/pages/addWalletPage.dart)
- [budget/lib/pages/editAssociatedTitlesPage.dart](budget/lib/pages/editAssociatedTitlesPage.dart)
- [budget/lib/pages/editBudgetLimitsPage.dart](budget/lib/pages/editBudgetLimitsPage.dart)
- [budget/lib/pages/editBudgetPage.dart](budget/lib/pages/editBudgetPage.dart)
- [budget/lib/pages/editCategoriesPage.dart](budget/lib/pages/editCategoriesPage.dart)
- [budget/lib/pages/editWalletsPage.dart](budget/lib/pages/editWalletsPage.dart)
- [budget/lib/widgets/categoryLimits.dart](budget/lib/widgets/categoryLimits.dart)
- [budget/lib/widgets/selectAmount.dart](budget/lib/widgets/selectAmount.dart)

</details>



This document details the technical implementation of the budget creation and editing system in Cashew (`AddBudgetPage`), covering the processes for creating new budgets, modifying existing ones, recurrence options, filters, and category spending limits (`CategoryLimits`). For budget visualization and analytics, see [Budget Visualization](#4.2).

## Budget Data Model

The foundational model for budgets is the `Budget` class defined in database tables, mapping budget fields to SQLite columns.

```mermaid
classDiagram
    class AddBudgetPage {
        +Budget? budget
        +bool isAddedOnlyBudget
        +_AddBudgetPageState createState()
    }
    class Budget {
        +String budgetPk
        +String name
        +double amount
        +String colour
        +DateTime startDate
        +DateTime endDate
        +List<String> categoryFks
        +List<String> categoryFksExclude
        +bool addedTransactionsOnly
        +int periodLength
        +BudgetReoccurence reoccurrence
        +bool income
        +bool isAbsoluteSpendingLimit
    }
    class BudgetReoccurence {
        <<enumeration>>
        custom
        daily
        weekly
        monthly
        yearly
    }
    AddBudgetPage --> Budget : "edits/creates"
    Budget --> BudgetReoccurence : "uses"
```

Key budget properties managed by `AddBudgetPage` include:
- `budgetPk`: Unique identifier for the budget [budget/lib/pages/addBudgetPage.dart:50-66]()
- `name`: User-given name [budget/lib/pages/addBudgetPage.dart:113]()
- `amount`: The budget limit [budget/lib/pages/addBudgetPage.dart:111]()
- `income`: Boolean flag indicating income (true) or expense (false) tracking [budget/lib/pages/addBudgetPage.dart:122]()
- `categoryFks` / `categoryFksExclude`: Included or excluded categories [budget/lib/pages/addBudgetPage.dart:109-110]()
- `reoccurrence`: Period cycle (`BudgetReoccurence`) [budget/lib/pages/addBudgetPage.dart:119]()
- `addedTransactionsOnly`: When true, only tracks explicitly added transactions [budget/lib/pages/addBudgetPage.dart:123]()

Sources: [budget/lib/pages/addBudgetPage.dart:50-66](), [budget/lib/pages/addBudgetPage.dart:109-123]()

## Budget Creation Process & Code Flow

The budget creation flow is managed inside `_AddBudgetPageState` within `AddBudgetPage`, handling user inputs, validation, and database persistence via `database.createOrUpdateBudget`.

```mermaid
flowchart TD
    Start["User initiates AddBudgetPage"] --> ConfigName["Set title & amount via SelectAmount"]
    ConfigName --> ConfigRecurrence["Select recurrence & periodLength"]
    ConfigRecurrence --> ConfigCategories{{"addedTransactionsOnly?"}}
    ConfigCategories -->|True| SaveBudget["Call database.createOrUpdateBudget"]
    ConfigCategories -->|False| SelectCats["Select categoryFks or categoryFksExclude"]
    SelectCats --> SaveBudget
    SaveBudget --> End["Pop route & show snackbar"]
```

The creation flow includes validation inside `_AddBudgetPageState` to ensure required fields are populated:
- Budget name must be defined [budget/lib/pages/addBudgetPage.dart:139]()
- Amount must be valid [budget/lib/pages/addBudgetPage.dart:111]()

Sources: [budget/lib/pages/addBudgetPage.dart:107-182]()

## Budget Types and Configuration

Cashew supports multiple budget configurations:
- **All Transactions Budget**: Tracks all transactions matching category filters [budget/lib/pages/addBudgetPage.dart:124-126]().
- **Added-only Budget**: Tracks only explicitly linked transactions (`selectedAddedTransactionsOnly`) [budget/lib/pages/addBudgetPage.dart:123]().
- **Income vs. Expense Budgets**: Controlled by `selectedIncome` (`true` for saving/income, `false` for spending) [budget/lib/pages/addBudgetPage.dart:122]().
- **Category Limits**: Configured via `EditBudgetLimitsPage` and rendered using `CategoryLimits`, supporting both absolute monetary amounts and percentage shares [budget/lib/pages/editBudgetLimitsPage.dart:16-103](), [budget/lib/widgets/categoryLimits.dart:27-148]().

Sources: [budget/lib/pages/addBudgetPage.dart:122-126](), [budget/lib/pages/editBudgetLimitsPage.dart:16-103](), [budget/lib/widgets/categoryLimits.dart:27-148]()

## Category Limits & Spending Rules

Category limits allow granular control over subcategories or specific categories within a budget, supporting absolute sums or percentage proportions.

```mermaid
flowchart TD
    EditLimits["EditBudgetLimitsPage"] --> ToggleType["Toggle isAbsoluteSpendingLimit"]
    ToggleType --> CalcLimit["database.toggleAbsolutePercentSpendingCategoryBudgetLimits"]
    CalcLimit --> RenderLimits["CategoryLimits Widget"]
    RenderLimits --> WatchTotal["database.watchTotalOfCategoryLimitsInBudgetWithCategories"]
    WatchTotal --> CompareTotal{{"Exceeds Budget Limit?"}}
    CompareTotal -->|Yes| FlagOver["Display 'over' warning in red"]
    CompareTotal -->|No| FlagRemain["Display 'remaining' amount"]
```

The `CategoryLimits` widget queries category limit sums using `database.watchTotalOfCategoryLimitsInBudgetWithCategories` and validates whether limits exceed the primary budget limit [budget/lib/widgets/categoryLimits.dart:64-72]().

Sources: [budget/lib/pages/editBudgetLimitsPage.dart:27-101](), [budget/lib/widgets/categoryLimits.dart:64-142]()

## Budget Editing and Management

Editing an existing budget relies on passing an instance of `Budget` into `AddBudgetPage`, which prepopulates fields such as `selectedTitle`, `selectedAmount`, `selectedColor`, and recurrence settings [budget/lib/pages/addBudgetPage.dart:50-66]().

Management operations like archiving, reordering, and viewing past periods are handled via `EditBudgetPage` and `PastBudgetsPage`, interacting directly with database helper methods like `database.fixOrderBudgets()` and `database.watchAllBudgets()` [budget/lib/pages/editBudgetPage.dart:80-184]().

Sources: [budget/lib/pages/addBudgetPage.dart:50-66](), [budget/lib/pages/editBudgetPage.dart:80-184]()

---

# Page: Budget Visualization

# Budget Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [budget/lib/pages/budgetPage.dart](budget/lib/pages/budgetPage.dart)
- [budget/lib/pages/pastBudgetsPage.dart](budget/lib/pages/pastBudgetsPage.dart)
- [budget/lib/pages/walletDetailsPage.dart](budget/lib/pages/walletDetailsPage.dart)
- [budget/lib/widgets/budgetContainer.dart](budget/lib/widgets/budgetContainer.dart)
- [budget/lib/widgets/budgetHistoryLineGraph.dart](budget/lib/widgets/budgetHistoryLineGraph.dart)
- [budget/lib/widgets/lineGraph.dart](budget/lib/widgets/lineGraph.dart)

</details>



This page provides full technical documentation for the budget visualization subsystem in Cashew (`https://github.com/jameskokoska/Cashew`). It details the implementation, data flows, and code architectures powering interactive budget containers, timelines, category breakdowns, line graphs, and historical past budgets. For budget creation and editing logic, see [Budget Creation & Editing](#4.1).

## 1. Overview of Budget Visualization Components

Cashew uses a reactive, stream-driven architecture to render budget statuses, category distributions, and historical trends. The core UI entry points are `BudgetPage` (`[budget/lib/pages/budgetPage.dart:46-78]()`), `BudgetContainer` (`[budget/lib/widgets/budgetContainer.dart:30-47]()`), and `PastBudgetsPage` (`[budget/lib/pages/pastBudgetsPage.dart:39-60]()`). 

The following diagram maps the high-level budget visualization concepts directly to their underlying Dart classes and database query methods:

```mermaid
flowchart TD
    subgraph NaturalLanguageSpace ["Visual Components"]
        NC["Budget Containers"]
        NT["Timelines & Progress"]
        NP["Pie Charts & Categories"]
        NH["History Line Graphs"]
    end

    subgraph CodeEntitySpace ["Code & Database Entities"]
        BC["BudgetContainer\nbudget/lib/widgets/budgetContainer.dart"]
        BP["BudgetPage\nbudget/lib/pages/budgetPage.dart"]
        PP["PastBudgetsPage\nbudget/lib/pages/pastBudgetsPage.dart"]
        BG["BudgetHistoryLineGraph\nbudget/lib/widgets/budgetHistoryLineGraph.dart"]
        LC["_LineChart\nbudget/lib/widgets/lineGraph.dart"]
        DB["database.watchTotalSpentInEachCategoryInTimeRangeFromCategories()\ndatabase/tables.dart"]
        SZ["StreamZip\nasync/async.dart"]
    end

    NC --> BC
    NT --> BC
    NP --> BP
    NH --> PP
    PP --> BG
    BG --> LC
    BC --> DB
    BP --> DB
    PP --> SZ
```

Sources: [budget/lib/pages/budgetPage.dart:46-78](), [budget/lib/widgets/budgetContainer.dart:30-47](), [budget/lib/pages/pastBudgetsPage.dart:39-60](), [budget/lib/widgets/budgetHistoryLineGraph.dart:15-32](), [budget/lib/widgets/lineGraph.dart:13-45]()

## 2. Budget Containers & Timelines

The `BudgetContainer` widget (`[budget/lib/widgets/budgetContainer.dart:30-47]`) is rendered on dashboards and summary views, providing a compacted representation of a budget's health. 

### Data Flow and Reactive Streaming
`BudgetContainer` wraps its contents in a `StreamBuilder` that listens to `database.watchTotalSpentInEachCategoryInTimeRangeFromCategories()` (`[budget/lib/widgets/budgetContainer.dart:57-71]()`). It calculates the total spent relative to the budget limit (`budgetAmountToPrimaryCurrency` in `[budget/lib/widgets/budgetContainer.dart:50-51]()`).

```mermaid
flowchart TD
    subgraph StreamFlow ["Reactive Stream Pipeline"]
        AW["AllWallets Provider"] --> WTC["database.watchTotalSpentInEachCategoryInTimeRangeFromCategories()"]
        BD["Budget Object"] --> WTC
        WTC --> SB["StreamBuilder<List<CategoryWithTotal>>"]
        SB --> TS["Sum Total Spent Calculation"]
        TS --> AG["AnimatedGooBackground Renderer"]
        TS --> CN["CountNumber Widget"]
    end
```

Sources: [budget/lib/widgets/budgetContainer.dart:30-145]()

## 3. Category Breakdown Visualization

Within `BudgetPage` (`[budget/lib/pages/budgetPage.dart:46-78]()`), spending is broken down via pie charts (`PieChartWrapper` / `PieChartDisplay`) and category lists (`CategoryEntry`).

### Interaction and State Flow
Users can tap pie chart sections to isolate specific categories. The selected category state (`selectedCategory`) updates the `_PieChartDisplayStateKey` to trigger smooth UI highlight transitions.

```mermaid
flowchart TD
    subgraph InteractionSpace ["Category Breakdown & Selection Flow"]
        TP["FlTouchEvent (User Tap)"] --> PC["PieChartDisplayState"]
        PC --> SC["setSelectedCategory(TransactionCategory)"]
        SC --> UP["Update selectedCategory State"]
        UP --> CE["CategoryEntry & Subcategory Widgets"]
        UP --> TC["Highlight Pie Chart Section"]
    end
```

Sources: [budget/lib/pages/budgetPage.dart:100-179](), [budget/lib/widgets/budgetContainer.dart:50-145]()

## 4. Budget History & Line Graphs

Historical tracking of budgets is managed by `PastBudgetsPage` (`[budget/lib/pages/pastBudgetsPage.dart:39-60]()`) and visualized using `BudgetHistoryLineGraph` (`[budget/lib/widgets/budgetHistoryLineGraph.dart:15-32]()`).

### Stream Merging in Past Budgets
To chart historical performance over multiple cycles, `_PastBudgetsPageContentState.loadLines()` (`[budget/lib/pages/pastBudgetsPage.dart:114-169]()`) builds arrays of streams for budget totals and category totals, merging them via `StreamZip`.

```mermaid
flowchart TD
    subgraph HistoryCodeSpace ["Past Budgets Code Architecture"]
        PBP["PastBudgetsPage\npastBudgetsPage.dart"] --> LPC["_PastBudgetsPageContentState.loadLines()"]
        LPC --> DBD["database.watchTotalSpentInTimeRangeFromCategories()"]
        DBD --> SZL["StreamZip<List<double?>>"]
        SZL --> BHL["BudgetHistoryLineGraph\nbudgetHistoryLineGraph.dart"]
        BHL --> LC_CHART["_LineChart\nlineGraph.dart"]
        LC_CHART --> FLC["fl_chart LineChart Renderer"]
    end
```

Sources: [budget/lib/pages/pastBudgetsPage.dart:39-169](), [budget/lib/widgets/budgetHistoryLineGraph.dart:15-198](), [budget/lib/widgets/lineGraph.dart:13-74]()

## 5. Performance, Optimization & Customization

The budget visualization architecture incorporates several performance and configuration strategies:

1. **Lazy Loading of Historical Periods**: `PastBudgetsPage` initially loads a fixed count of past periods (`amountLoaded = 8`, `[budget/lib/pages/pastBudgetsPage.dart:76]()`), fetching deeper history on demand.
2. **Stream Filtering**: Database queries (`database.watchTotalSpentInEachCategoryInTimeRangeFromCategories`, `[budget/lib/widgets/budgetContainer.dart:57-71]()`) restrict calculations to precise time bounds (`budgetRange.start`, `budgetRange.end`), avoiding heavy client-side aggregation.
3. **Zero-Handling Algorithms**: `BudgetHistoryLineGraph` automatically trims or preserves trailing zero-spending periods depending on user preferences (`loadAllEvenIfZero`, `[budget/lib/widgets/budgetHistoryLineGraph.dart:43]()`).

Sources: [budget/lib/pages/pastBudgetsPage.dart:73-164](), [budget/lib/widgets/budgetHistoryLineGraph.dart:50-130]()

---

# Page: Shared Budgets

# Shared Budgets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [budget/lib/pages/sharedBudgetSettings.dart](budget/lib/pages/sharedBudgetSettings.dart)
- [budget/lib/struct/shareBudget.dart](budget/lib/struct/shareBudget.dart)

</details>



## Purpose and Scope
The Shared Budgets module enables multi-user collaboration on financial budgets within Cashew. By integrating local Drift (SQLite) storage with Firebase Firestore, users can share individual budgets, invite members via email, synchronize transactions in real-time, and view member-specific spending breakdowns while maintaining offline-first capabilities.

Sources: `budget/lib/struct/shareBudget.dart:1-68` [budget/lib/struct/shareBudget.dart:1-68](), `budget/lib/pages/sharedBudgetSettings.dart:25-68` [budget/lib/pages/sharedBudgetSettings.dart:25-68]()

---

## Firebase-Backed Sharing Architecture
Shared budgets bridge local SQLite entities with cloud documents stored in Google Cloud Firestore. When a user elects to share a budget, an entry is created in the Firestore `budgets` collection, and the local budget record is updated to store the resulting cloud document ID (`sharedKey`) and ownership status (`sharedOwnerMember`).

```mermaid
graph TD
  UserAction["User Initiates Share"] --> CallShare["shareBudget(Budget budgetToShare, context)"]
  CallShare --> CheckSettings["appStateSettings['sharedBudgets']"]
  CheckSettings -->|Enabled| GetDB["firebaseGetDBInstance()"]
  GetDB --> CreateDoc["Firestore.collection('budgets').add(budgetEntry)"]
  CreateDoc --> UpdateLocal["database.createOrUpdateBudget()"]
  UpdateLocal --> SetSharedKey["Budget.copyWith(sharedKey: cloudId)"]
```
*Figure 1: Data flow and function execution path when sharing a local budget instance.*

Sources: `budget/lib/struct/shareBudget.dart:19-68` [budget/lib/struct/shareBudget.dart:19-68]()

---

## Core Sharing Operations & Functions
The sharing lifecycle is managed by a set of asynchronous utility functions located in `shareBudget.dart`. These functions govern creation, member updates, leaving groups, and complete teardowns.

### Key Functions and Classes

* **`shareBudget(Budget? budgetToShare, context)`**: Defined in `budget/lib/struct/shareBudget.dart`, this function validates global shared budget settings, retrieves the Firestore database instance, constructs a cloud budget map containing name, amount, color, dates, reoccurrence rules, and owner metadata, and links the local Drift budget record to the new cloud document.
* **`addMemberToBudget(String sharedKey, String member, Budget budget)`**: Adds a member's email to the Firestore `members` array field using `FieldValue.arrayUnion([member])`, and updates the local Drift budget instance's `sharedMembers` and `sharedAllMembersEver` lists.
* **`removeMemberFromBudget(String sharedKey, String member, Budget budget)`**: Removes an email from the Firestore `members` array via `FieldValue.arrayRemove([member])` and synchronizes the local `sharedMembers` list.
* **`leaveSharedBudget(Budget sharedBudget)`**: Allows a non-owner member to disassociate from a shared budget by invoking `removeMemberFromBudget` and clearing local shared flags via `removedSharedFromBudget`.
* **`removedSharedFromBudget(Budget sharedBudget, {bool removeFromServer = true})`**: Deletes all cloud-backed transaction subcollections and the parent Firestore budget document (if requested by the owner), unlinks local transactions associated with the budget (`sharedKey = null`), and clears local metadata fields.

```mermaid
graph TD
  Sub1["shareBudget()"] -->|Writes| FirestoreDoc["Cloud Firestore /budgets/{sharedKey}"]
  Sub2["addMemberToBudget()"] -->|Updates| FirestoreMembers["Firestore /budgets/{sharedKey} members[]"]
  Sub3["removeMemberFromBudget()"] -->|Updates| FirestoreMembers
  Sub4["leaveSharedBudget()"] -->|Triggers| Sub2 & Sub3
  Sub5["removedSharedFromBudget()"] -->|Deletes| FirestoreDoc
```
*Figure 2: Component architecture linking sharing utility functions to Firebase Firestore entities.*

Sources: `budget/lib/struct/shareBudget.dart:19-188` [budget/lib/struct/shareBudget.dart:19-188]()

---

## Member Management & Settings UI
The `SharedBudgetSettings` stateful widget manages the presentation and modification of shared budget members within a popup frame. It performs asynchronous initialization to fetch group members and enforces role-based access control (allowing only owners to add or remove participants).

### State & Validation Flow
When initialized, `_SharedBudgetSettingsState` calls `getMembersFromBudget()` using the budget's `sharedKey`. If successful, the member list is rendered in the UI. 

```mermaid
graph TD
  Init["_SharedBudgetSettingsState.initState()"] --> Fetch["getMembersFromBudget(sharedKey, budget)"]
  Fetch --> Success{Response Valid?}
  Success -->|Yes| SetMembers["setState: members = response, isLoaded = true"]
  Success -->|No/Error| SetError["setState: isErrored = true, show Snackbar"]
  AddAction["addMember(String member)"] --> ValidateEmail["Check contains '@' and '.com'"]
  ValidateEmail --> ValidateUnique["Check members.contains(member)"]
  ValidateUnique -->|Valid| CloudUpdate["addMemberToBudget() & setState"]
```
*Figure 3: Initialization and member addition validation lifecycle.*

* **`addMember(String member, {bool updateEntry = false, String originalMember = ""})`**: Validates format constraints (ensuring a valid email containing `@` and `.com`) and checks against duplicate entries before updating Firestore and local state.
* **`removeMember(String member)`**: Triggers cloud removal and updates local UI state.

Sources: `budget/lib/pages/sharedBudgetSettings.dart:25-120` [budget/lib/pages/sharedBudgetSettings.dart:25-120]()

---

## Member Spending Breakdowns & Transaction Synchronization
Shared budgets track transactions across multiple members. Transactions belonging to a shared budget are queried via `database.getAllTransactionsBelongingToSharedBudget(sharedBudget.budgetPk)` [budget/lib/struct/shareBudget.dart:102-103](). 

When a shared budget is unlinked or deleted via `removedSharedFromBudget()`, all associated local transactions have their synchronization fields (`sharedKey`, `sharedDateUpdated`, `sharedStatus`) reset to `null`, isolating the financial history back to the local user's standalone dataset while preserving the transaction records themselves.

Sources: `budget/lib/struct/shareBudget.dart:102-124` [budget/lib/struct/shareBudget.dart:102-124]()

---

# Page: Account Management

# Account Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [budget/lib/pages/accountsPage.dart](budget/lib/pages/accountsPage.dart)
- [budget/lib/widgets/settingsContainers.dart](budget/lib/widgets/settingsContainers.dart)
- [budget/lib/widgets/walletEntry.dart](budget/lib/widgets/walletEntry.dart)

</details>



Account management in Cashew handles financial accounts (referred to in code and UI as wallets) that serve as containers for all financial transactions, balances, and currency configurations. This page provides a high-level overview of how accounts are created, viewed, managed, and converted across currencies.

This is a parent page. For detailed implementation and operation specifics, refer to the child pages:
- [Account Creation & Editing](#5.1) — Account creation, initial balances, decimal precision, balance correction, transfers, and merging.
- [Account Details & History](#5.2) — Wallet details page, summary views, date-range selections, and transaction histories.
- [Currencies & Exchange Rates](#5.3) — Currency data assets, picker logic, conversion utilities, and exchange rates.

---

## Overview of Account Architecture

Accounts are represented in the database as `TransactionWallet` entities (`[budget/lib/database/tables.dart]()`). Each account maintains attributes such as a unique primary key (`walletPk`), name, color, currency code, decimal precision, and custom ordering index.

```mermaid
---
title: "Account Entity Relationship to System Components"
---
classDiagram
    direction LR
    class TransactionWallet {
        +String walletPk
        +String name
        +String colour
        +String currency
        +int decimals
        +int order
    }
    class AddWalletPage {
        +createOrUpdateWallet()
    }
    class WalletDetailsPage {
        +WatchedWalletDetailsPage
    }
    class AllWallets {
        +list
        +watchAllWalletsWithDetails()
    }
    AddWalletPage --> TransactionWallet : "creates/updates"
    WalletDetailsPage --> TransactionWallet : "displays details"
    AllWallets --> TransactionWallet : "manages state"
```
Sources:
- [budget/lib/database/tables.dart:1-50](budget/lib/database/tables.dart:1-50)
- [budget/lib/pages/addWalletPage.dart:113-131](budget/lib/pages/addWalletPage.dart:113-131)

---

## 5.1 Account Creation & Editing

The creation and modification of accounts are handled through dedicated forms and database routines. Users can set initial balances, choose custom color identifiers, define custom decimal precision, and manage account transfers or merges. 

For complete details on creating accounts, setting initial balances, handling balance corrections, and merging wallets, see [Account Creation & Editing](#5.1).

```mermaid
---
title: "Account Creation Flow to Code Entities"
---
flowchart TD
    A["User Input\n(Name, Currency, Color)"] --> B["AddWalletPage\n[budget/lib/pages/addWalletPage.dart]"]
    B --> C["createTransactionWallet()\n[budget/lib/pages/addWalletPage.dart]"]
    C --> D["database.createOrUpdateWallet()\n[budget/lib/database/tables.dart]"]
    D --> E["correctWalletBalance()\n(if initial balance set)"]
```
Sources:
- [budget/lib/pages/addWalletPage.dart:92-131](budget/lib/pages/addWalletPage.dart:92-131)
- [budget/lib/pages/addWalletPage.dart:264-296](budget/lib/pages/addWalletPage.dart:264-296)

---

## 5.2 Account Details & History

The account details view provides a comprehensive summary of an individual wallet's financial standing, including net totals, income/expense breakdowns, and transaction history filtered specifically to that wallet or a group of wallets sharing the same currency.

For detailed breakdowns of the wallet details page, all-spending summaries, date-range filtering, and transaction lists, see [Account Details & History](#5.2).

```mermaid
---
title: "Wallet Details Component Structure"
---
flowchart TD
    subgraph "UI Layer"
        A["WalletDetailsPage\n[budget/lib/pages/walletDetailsPage.dart]"]
        B["WatchedWalletDetailsPage\n[budget/lib/widgets/walletEntry.dart]"]
    end
    subgraph "Data Layer"
        C["SearchFilters\n[budget/lib/pages/transactionFilters.dart]"]
        D["AllWallets Provider\n[budget/lib/widgets/watchAllWallets.dart]"]
    end
    A --> C
    B --> A
    D --> A
```
Sources:
- [budget/lib/widgets/walletEntry.dart:157-172](budget/lib/widgets/walletEntry.dart:157-172)
- [budget/lib/pages/walletDetailsPage.dart:58-110](budget/lib/pages/walletDetailsPage.dart:58-110)

---

## 5.3 Currencies & Exchange Rates

Cashew supports multi-currency environments by tying each wallet to a specific currency code. The application includes currency data assets, currency picker components, conversion utilities, and dedicated exchange rate management screens.

For details on currency data structures, currency pickers, exchange rate tables, and conversion logic, see [Currencies & Exchange Rates](#5.3).

Sources:
- [budget/lib/pages/addWalletPage.dart:224-263](budget/lib/pages/addWalletPage.dart:224-263)

---

# Page: Account Creation & Editing

# Account Creation & Editing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [budget/lib/pages/addBudgetPage.dart](budget/lib/pages/addBudgetPage.dart)
- [budget/lib/pages/addCategoryPage.dart](budget/lib/pages/addCategoryPage.dart)
- [budget/lib/pages/addWalletPage.dart](budget/lib/pages/addWalletPage.dart)
- [budget/lib/pages/editAssociatedTitlesPage.dart](budget/lib/pages/editAssociatedTitlesPage.dart)
- [budget/lib/pages/editBudgetPage.dart](budget/lib/pages/editBudgetPage.dart)
- [budget/lib/pages/editCategoriesPage.dart](budget/lib/pages/editCategoriesPage.dart)
- [budget/lib/pages/editWalletsPage.dart](budget/lib/pages/editWalletsPage.dart)
- [budget/lib/widgets/selectAmount.dart](budget/lib/widgets/selectAmount.dart)

</details>



This page documents how Cashew handles the creation and editing of accounts (referred to as `TransactionWallet` in the codebase). Accounts represent financial sources like bank accounts, cash, credit cards, and other currency-bound money containers. This document covers the UI components, data flows, balance management, decimal precision, and account merging/transfer mechanisms.

For information about account history and transaction viewing, see [Account Details & History](#5.2).

## Account Data Model & Code Entities

The core entity governing accounts is `TransactionWallet`, defined in Drift database schemas. The UI layer is controlled by `AddWalletPage` and managed centrally through `EditWalletsPage`.

```mermaid
classDiagram
    class TransactionWallet {
        +String walletPk
        +String name
        +String colour
        +String currency
        +int decimals
        +DateTime dateCreated
        +DateTime dateTimeModified
        +int order
        +String homePageWidgetDisplay
    }
    
    class AddWalletPage {
        +TransactionWallet? wallet
        +RoutesToPopAfterDelete routesToPopAfterDelete
        +addWallet()
        +createTransactionWallet()
    }

    class EditWalletsPage {
        +initState()
        +build()
    }

    AddWalletPage --> TransactionWallet : "creates or modifies"
    EditWalletsPage --> AddWalletPage : "triggers navigation"
    TransactionWallet --> database : "persisted via Drift DAO"
```
Sources: [budget/lib/pages/addWalletPage.dart:38-132](), [budget/lib/pages/editWalletsPage.dart:36-60]()

## Account Creation & Editing UI Flow

The account creation and modification lifecycle is handled within `AddWalletPage`. When creating a new wallet, an initial balance can be supplied which automatically provisions a balance-correction transaction.

```mermaid
flowchart TD
    Start["User starts action"] --> AddWalletPage["AddWalletPage (addWalletPage.dart)"]
    
    AddWalletPage --> EntName["setSelectedTitle(text)"]
    EntName --> SelColor["setSelectedColor(color)"]
    SelColor --> SelCurrency["setSelectedCurrency(currencyKey)"]
    SelCurrency --> SetDecimals["Set decimal precision"]
    
    subgraph "New Account Branch"
        SetDecimals --> SetInitBal["initialBalance selection via SelectAmount"]
    end
    
    SetDecimals --> Save["addWallet() invoked"]
    SetInitBal --> Save
    
    Save --> |"widget.wallet == null"| CreateWallet["database.createOrUpdateWallet(insert: true)"]
    Save --> |"widget.wallet != null"| UpdateWallet["database.createOrUpdateWallet(insert: false)"]
    
    CreateWallet --> |"initialBalance != 0"| CorrectBal["correctWalletBalance(...)"]
    
    CreateWallet --> End["popRoute(context)"]
    UpdateWallet --> End
    CorrectBal --> End
```
Sources: [budget/lib/pages/addWalletPage.dart:38-132](), [budget/lib/pages/addWalletPage.dart:92-113]()

## Account Creation Process

Creating a new wallet involves collecting metadata, selecting a currency, configuring decimal precision, and optionally specifying an initial balance.

### 1. Basic Account Information

Essential attributes such as name, display color, and currency code are captured via standard form elements:

```dart
TextInput(
  labelText: "name-placeholder".tr(),
  initialValue: selectedTitle,
  onChanged: (text) {
    setSelectedTitle(text);
  },
  fontSize: 30,
  fontWeight: FontWeight.bold,
)
```
Sources: [budget/lib/pages/addWalletPage.dart:439-454]()

### 2. Currency Configuration

The currency system leverages JSON currency assets to map currency keys (e.g., `usd`, `eur`) to display symbols, codes, and locale formatting rules.

```mermaid
flowchart TD
    Init["populateCurrencies()"] --> Search["searchCurrencies(searchTerm)"]
    Search --> Select["setSelectedCurrency(currencyKey)"]
    Select --> Decimals["Update selectedDecimals (0-12)"]
    Decimals --> Validation["determineBottomButton() enables save"]
```
Sources: [budget/lib/pages/addWalletPage.dart:133-141](), [budget/lib/pages/addWalletPage.dart:182-194](), [budget/lib/pages/addWalletPage.dart:196-222]()

### 3. Initial Balance & Decimal Precision

When creating a new account, users specify an initial balance using the `SelectAmount` widget. If an initial balance is specified, `addWallet()` invokes `correctWalletBalance()` after retrieving the newly inserted wallet's Drift row ID [budget/lib/pages/addWalletPage.dart:97-105]().

```dart
TappableTextEntry(
  title: convertToMoney(
    Provider.of<AllWallets>(context),
    currencyKey: selectedCurrency,
    initialBalance,
    decimals: selectedDecimals,
  ),
  onTap: () {
    openEnterInitialBalanceBottomSheet();
  },
  fontSize: 32,
  fontWeight: FontWeight.bold,
)
```
Sources: [budget/lib/pages/addWalletPage.dart:608-659](), [budget/lib/widgets/selectAmount.dart:122-129]()

## Balance Management & Account Merging

Editing an existing account provides administrative tools for correcting totals, transferring balances, or merging accounts.

```mermaid
flowchart TD
    Edit["EditWalletsPage / AddWalletPage"] --> BalanceMgmt["Balance Management"]
    BalanceMgmt --> Correct["Correct Total Balance (correctWalletBalance)"]
    BalanceMgmt --> Transfer["Transfer Balance (transferWalletPopup)"]
    BalanceMgmt --> Merge["Merge Wallet (mergeWalletPopup)"]

    Merge --> MoveTr["database.moveWalletTransactions(...)"]
    MoveTr --> DelWallet["database.deleteWallet(...)"]
```
Sources: [budget/lib/pages/addWalletPage.dart:477-501](), [budget/lib/pages/editWalletsPage.dart:435-495]()

### Account Merging Logic

Merging moves all transaction records associated with `walletOriginal` into a target destination wallet before removing the original entry:

```dart
void mergeWalletPopup(
  BuildContext context, {
  required TransactionWallet walletOriginal,
  required RoutesToPopAfterDelete routesToPopAfterDelete,
}) async {
  var selectedWalletResult = await selectWalletPopup(
    context,
    removeWalletPks: [walletOriginal.walletPk],
    subtitle: "account-to-transfer-all-transactions-to".tr(),
    allowEditWallet: false,
  );
  
  if (selectedWalletResult != null) {
    final result = await openPopup(
      context,
      title: "merge-into".tr() + " " + selectedWalletResult.name + "?",
    );
    
    if (result == true) {
      await database.moveWalletTransactions(
        walletOriginal.walletPk,
        selectedWalletResult.walletPk,
      );
      await database.deleteWallet(
        walletOriginal.walletPk, 
        walletOriginal.order
      );
    }
  }
}
```
Sources: [budget/lib/pages/editWalletsPage.dart:435-495]()

## Primary Account Designation

Cashew designates a single primary account (stored in `appStateSettings["selectedWalletPk"]`) which serves as the fallback target for newly created transactions and base currency calculations [budget/lib/pages/editWalletsPage.dart:672-727]().

```dart
void setPrimaryWallet(String walletPk, {AllWallets? allWallets}) async {
  await updateSettings("selectedWalletPk", walletPk,
    pagesNeedingRefresh: [0, 1, 2, 3], 
    updateGlobalState: true,
    updateSelectedWalletProvider: true
  );
}
```
Sources: [budget/lib/pages/editWalletsPage.dart:672-727]()

Sources: 
- [budget/lib/pages/addWalletPage.dart:38-132]()
- [budget/lib/pages/editWalletsPage.dart:36-60]()
- [budget/lib/pages/editWalletsPage.dart:435-495]()
- [budget/lib/widgets/selectAmount.dart:122-129]()

---

# Page: Account Details & History

# Account Details & History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [budget/lib/pages/budgetPage.dart](budget/lib/pages/budgetPage.dart)
- [budget/lib/pages/pastBudgetsPage.dart](budget/lib/pages/pastBudgetsPage.dart)
- [budget/lib/pages/walletDetailsPage.dart](budget/lib/pages/walletDetailsPage.dart)
- [budget/lib/widgets/budgetContainer.dart](budget/lib/widgets/budgetContainer.dart)

</details>



This page documents the implementation of the wallet details page, "All Spending" summary view, date-range selection logic, and transaction history view in the Cashew app. These components are primarily implemented in `budget/lib/pages/walletDetailsPage.dart` [budget/lib/pages/walletDetailsPage.dart:1-3004]().

## Overview and Entry Points

The wallet details and history screen serves as the central hub for monitoring individual accounts (wallets) or viewing an aggregated "All Spending" summary across all accounts. It is accessed via `WatchedWalletDetailsPage`, which wraps a stream builder around `database.getWallet(walletPk)` to handle custom color themes based on the selected wallet's accent color [budget/lib/pages/walletDetailsPage.arai:89-110]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    WWDP["WatchedWalletDetailsPage"]
    WDP["WalletDetailsPage"]
    WDPS["WalletDetailsPageState"]
    end

    subgraph "CodeEntitySpace"
    DBGet["database.getWallet(walletPk)"]
    TabC["TabController"]
    SF["SearchFilters"]
    end

    WWDP -->|"builds with"| DBGet
    WWDP -->|"instantiates"| WDP
    WDP -->|"creates state"| WDPS
    WDPS -->|"initializes"| TabC
    WDPS -->|"loads"| SF
```
Sources: [budget/lib/pages/walletDetailsPage.dart:89-169]()

## Page State & Tab Management

The state class `WalletDetailsPageState` manages a `TabController` with a dynamic length depending on whether a specific wallet is provided or if the view represents the "All Spending Summary" (`widget.wallet == null`) [budget/lib/pages/walletDetailsPage.dart:125-139](). 

```mermaid
classDiagram
    class WatchedWalletDetailsPage {
      +String walletPk
      +build(BuildContext context)
    }
    class WalletDetailsPage {
      +TransactionWallet? wallet
      +SearchFilters? initialSearchFilters
      +createState()
    }
    class WalletDetailsPageState {
      +String listID
      +TabController _tabController
      +SearchFilters? searchFilters
      +DateTimeRange? selectedDateTimeRange
      +scrollToTop()
      +initState()
    }
    WatchedWalletDetailsPage --> WalletDetailsPage : "wraps stream"
    WalletDetailsPage --> WalletDetailsPageState : "has state"
```
Sources: [budget/lib/pages/walletDetailsPage.dart:89-139]()

## Date-Range Selection & Safety Functions

Time bounds for transaction history and summaries are strictly guarded using helper functions that prevent inverted ranges or malformed queries. 

- `createSafeDateTimeRange`: Validates start and end dates, returning a normalized `DateTimeRange` or swapping them if `start` is after `end` [budget/lib/pages/walletDetailsPage.dart:62-73]().
- `getDateTimeRangeForPassedSearchFilters`: Resolves active date filters based on custom period settings extensions [budget/lib/pages/walletDetailsPage.dart:75-87]().

```mermaid
sequenceDiagram
    participant Caller
    participant SafeRange as "createSafeDateTimeRange"
    participant FilterRange as "getDateTimeRangeForPassedSearchFilters"

    Caller->>FilterRange: Request date range with extension
    FilterRange->>SafeRange: Evaluate start and end bounds
    SafeRange-->>FilterRange: Return normalized DateTimeRange
    FilterRange-->>Caller: Active DateTimeRange
```
Sources: [budget/lib/pages/walletDetailsPage.dart:62-87]()

## Transaction History & Filtering Architecture

The transaction history view renders entries dynamically using query parameters stored within `SearchFilters`. Depending on the tab state, transactions are filtered by wallet primary key, date ranges, categories, and custom search queries.

```mermaid
graph LR
    subgraph "FilterPipeline"
    SF["SearchFilters"]
    DTR["DateTimeRange"]
    WFilter["Wallet Filter"]
    end

    subgraph "DataDestination"
    TE["TransactionEntries"]
    DBQ["Database Stream Queries"]
    end

    SF --> DTR
    SF --> WFilter
    DTR --> DBQ
    WFilter --> DBQ
    DBQ --> TE
```
Sources: [budget/lib/pages/walletDetailsPage.dart:131-165](), [budget/lib/pages/walletDetailsPage.dart:40-42]()

Sources: [budget/lib/pages/walletDetailsPage.dart:62-169]()

---

# Page: Currencies & Exchange Rates

# Currencies & Exchange Rates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [budget/assets/categories/healthy-food.png](budget/assets/categories/healthy-food.png)
- [budget/assets/categories/organic-food.png](budget/assets/categories/organic-food.png)
- [budget/assets/categories/salad.png](budget/assets/categories/salad.png)
- [budget/assets/static/Convert.py](budget/assets/static/Convert.py)
- [budget/assets/static/currenciesInfo.json](budget/assets/static/currenciesInfo.json)
- [budget/assets/static/currenciesInfo2.json](budget/assets/static/currenciesInfo2.json)
- [budget/assets/static/generated/currencies.json](budget/assets/static/generated/currencies.json)
- [budget/lib/pages/exchangeRatesPage.dart](budget/lib/pages/exchangeRatesPage.dart)
- [budget/lib/widgets/currencyPicker.dart](budget/lib/widgets/currencyPicker.dart)

</details>



This wiki page covers the currency data asset pipeline, the interactive `CurrencyPicker` widget, exchange rate management and customization via `ExchangeRates`, and currency conversion state mechanics within the Cashew codebase.

---

## 1. Currency Data Assets & Pipeline

Cashew relies on a comprehensive set of static JSON assets defining global fiat currencies, cryptocurrencies, regional symbols, and country associations. The primary runtime asset is compiled from raw metadata sources using a Python build script.

The conversion pipeline processes raw data from `budget/assets/static/currenciesInfo.json`, `budget/assets/static/currenciesInfo2.json`, and `budget/assets/static/countries.json` via `budget/assets/static/Convert.py` to generate the unified currency reference file `budget/assets/static/generated/currencies.json`.

```mermaid
graph TD
    A["currenciesInfo.json"] -->|ProcessedBy| D["Convert.py"]
    B["currenciesInfo2.json"] -->|ProcessedBy| D
    C["countries.json"] -->|ProcessedBy| D
    D -->|Outputs| E["generated/currencies.json"]

    subclassDef default stroke:#000,fill:none;
```
*Sources: `budget/assets/static/Convert.py:1-59`, `budget/assets/static/generated/currencies.json:1-319`, `budget/assets/static/currenciesInfo.json:1-210`*

Each entry in `currencies.json` provides metadata including the currency name, ISO code, native/display symbol, associated country name, country code, and flags for unrecognized or legacy symbols (`NotKnown`).

---

## 2. Currency Picker Widget

The currency selection mechanism is implemented in `budget/lib/widgets/currencyPicker.dart`. It provides a filterable, searchable list containing both popular local currencies and the full catalog of global currencies.

```mermaid
graph TD
    A["CurrencyPickerState.initState"] -->|LoadsDefault| B["getDevicesDefaultCurrencyCode"]
    A -->|Populates| C["currenciesJSON"]
    D["TextInput.onChanged"] -->|Triggers| E["_CurrencyPickerState.searchCurrencies"]
    E -->|Filters| C
    F["ButtonIcon"] -->|OpensPopup| G["ExchangeRates"]

    subclassDef default stroke:#000,fill:none;
```
*Sources: `budget/lib/widgets/currencyPicker.dart:17-183`*

### Key Implementation Details
* **Initialization (`initState`)**: Determines whether an `initialCurrency` is provided. If null, it defaults to the device's locale-based currency via `getDevicesDefaultCurrencyCode()` [budget/lib/widgets/currencyPicker.dart:47-50](). It dynamically manages a local popular currencies list (`popularCurrenciesLocal`) [budget/lib/widgets/currencyPicker.dart:42]().
* **Search Execution (`searchCurrencies`)**: Iterates through `currenciesJSON` keys, matching search terms against `CountryName`, `Currency`, or `Code` fields case-insensitively [budget/lib/widgets/currencyPicker.dart:77-104]().
* **Exchange Rate Notice Modal**: Allows users to inspect rate notices and seamlessly transition to the `ExchangeRates` management page [budget/lib/widgets/currencyPicker.dart:151-175]().

---

## 3. Exchange Rates Page & Custom Currencies

The exchange rates management interface is located in `budget/lib/pages/exchangeRatesPage.dart`. It renders cached exchange rates, allows adding/deleting custom currencies, and interfaces with external exchange rate APIs (such as Fawaz Ahmed's Exchange API).

```mermaid
graph TD
    A["ExchangeRates.build"] -->|Reads| B["appStateSettings customCurrencies"]
    A -->|Reads| C["appStateSettings cachedCurrencyExchange"]
    D["_ExchangeRatesState.addCustomCurrency"] -->|Updates| B
    E["_ExchangeRatesState.deleteCustomCurrency"] -->|Removes| B
    F["TextInput"] -->|Filters| G["currencyExchangeFiltered"]

    subclassDef default stroke:#000,fill:none;
```
*Sources: `budget/lib/pages/exchangeRatesPage.dart:25-183`*

### Key Implementation Details
* **State Integration**: Combines user-defined custom currencies (`customCurrencies`) with cached exchange rates (`cachedCurrencyExchange`) stored within `appStateSettings` [budget/lib/pages/exchangeRatesPage.dart:72-82]().
* **Custom Currency Mutation**: 
  * `addCustomCurrency(String customKey)` appends a custom currency key to `appStateSettings["customCurrencies"]` without triggering global state reloads immediately [budget/lib/pages/exchangeRatesPage.dart:35-44]().
  * `deleteCustomCurrency(String customKey)` prompts an deletion confirmation via `openDeletePopup` and cleans up both `customCurrencies` and `customCurrencyAmountsMap` [budget/lib/pages/exchangeRatesPage.dart:46-68]().
* **Filtering & Search**: Supports real-time filtering of the currency exchange map based on country names and currency codes [budget/lib/pages/exchangeRatesPage.dart:91-111]().

---

## 4. Conversion Functions & Runtime State

Currency conversions and formatting utilize shared helper utilities defined across the settings and structural directories. Rates and custom currency multipliers are persisted globally through `appStateSettings`, allowing reactive updates across wallets, transactions, and budgets.

*Sources: `budget/lib/struct/currencyFunctions.dart`*, `budget/lib/struct/settings.dart`

---

# Page: Category Management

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

# Page: Category Creation & Editing

# Category Creation & Editing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [budget/lib/pages/addBudgetPage.dart](budget/lib/pages/addBudgetPage.dart)
- [budget/lib/pages/addCategoryPage.dart](budget/lib/pages/addCategoryPage.dart)
- [budget/lib/pages/addWalletPage.dart](budget/lib/pages/addWalletPage.dart)
- [budget/lib/pages/editAssociatedTitlesPage.dart](budget/lib/pages/editAssociatedTitlesPage.dart)
- [budget/lib/pages/editBudgetPage.dart](budget/lib/pages/editBudgetPage.dart)
- [budget/lib/pages/editCategoriesPage.dart](budget/lib/pages/editCategoriesPage.dart)
- [budget/lib/pages/editWalletsPage.dart](budget/lib/pages/editWalletsPage.dart)
- [budget/lib/struct/iconObjects.dart](budget/lib/struct/iconObjects.dart)
- [budget/lib/widgets/categoryIcon.dart](budget/lib/widgets/categoryIcon.dart)
- [budget/lib/widgets/selectAmount.dart](budget/lib/widgets/selectAmount.dart)
- [budget/lib/widgets/selectCategoryImage.dart](budget/lib/widgets/selectCategoryImage.dart)

</details>



This document details the category and subcategory creation, modification, icons, colors, merging, reordering, and associated titles within Cashew. Categories are core financial entities managed via `TransactionCategory` objects that allow users to organize their income and expense transactions.

Sources: `[budget/lib/pages/addCategoryPage.dart:1-57]()`

## Category Data Model & Architecture

Categories are represented in the Drift database schema by the `TransactionCategory` data class. They support hierarchical relationships through `mainCategoryPk`, visual styling through `colour`, `iconName`, and `emojiIconName`, and sorting through `order`.

```mermaid
classDiagram
    class TransactionCategory {
        +String categoryPk
        +String name
        +DateTime dateCreated
        +DateTime? dateTimeModified
        +bool income
        +int order
        +String? colour
        +String? iconName
        +String? emojiIconName
        +String? methodAdded
        +String? mainCategoryPk
    }
    class AddCategoryPage {
        +TransactionCategory? category
        +RoutesToPopAfterDelete routesToPopAfterDelete
        +String? mainCategoryPkWhenSubCategory
        +bool initiallyIsExpense
        +createTransactionCategory() Future<TransactionCategory>
        +addCategory() Future
    }
    class EditCategoriesPage {
        +initState()
        +build()
    }
    AddCategoryPage --> TransactionCategory : "creates/modifies"
    EditCategoriesPage --> TransactionCategory : "displays/manages"
```

Sources: `[budget/lib/pages/addCategoryPage.dart:40-191]()`, `[budget/lib/pages/editCategoriesPage.dart:31-51]()`

## Category Creation & Editing Workflow

The `AddCategoryPage` widget controls both the creation of new categories and editing of existing records. The lifecycle involves collecting inputs, validating whether a title is present via `determineBottomButton()`, and calling `database.createOrUpdateCategory()`.

```mermaid
sequenceDiagram
    participant User
    participant AddCategoryPage as "AddCategoryPage (_AddCategoryPageState)"
    participant Database as "AppDatabase (databaseGlobal.dart)"
    
    User->>AddCategoryPage: "Input title, icon/emoji, color, income/expense type"
    AddCategoryPage->>AddCategoryPage: "determineBottomButton() evaluates canAddCategory"
    User->>AddCategoryPage: "Tap save button"
    AddCategoryPage->>AddCategoryPage: "createTransactionCategory()"
    AddCategoryPage->>Database: "database.createOrUpdateCategory(insert: bool, category)"
    Database-->>AddCategoryPage: "Confirm persistence"
    AddCategoryPage->>User: "popRoute(context)"
```

Sources: `[budget/lib/pages/addCategoryPage.dart:40-174]`, `[budget/lib/pages/addCategoryPage.dart:138-150]`

## Icon, Emoji, and Color Selection System

Visual assets for categories are chosen via dedicated selection widgets that map natural language tags to underlying icon files and emojis.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        CategorySelector["Category Icon Picker"]
        SearchKeywords["Keyword Tag Filtering"]
        EmojiPicker["Emoji Selection Popup"]
    end
    subgraph CodeEntitySpace["Code Entity Space"]
        SelectCategoryImage["SelectCategoryImage widget (selectCategoryImage.dart)"]
        IconObjects["List<IconForCategory> iconObjects (iconObjects.dart)"]
        CacheCategoryIcon["CacheCategoryIcon widget (categoryIcon.dart)"]
        EmojiIcon["EmojiIcon widget (categoryIcon.dart)"]
    end
    CategorySelector --> SelectCategoryImage
    SearchKeywords --> IconObjects
    EmojiPicker --> SelectCategoryImage
    SelectCategoryImage --> CacheCategoryIcon
    SelectCategoryImage --> EmojiIcon
```

Sources: `[budget/lib/widgets/selectCategoryImage.dart:31-91]()`, `[budget/lib/struct/iconObjects.dart:1-10]()`, `[budget/lib/widgets/categoryIcon.dart:13-170]()`

## Hierarchy, Subcategories, and Management Interfaces

Main categories can house multiple subcategories. The `EditCategoriesPage` provides stream builders to list categories, handle reordering (`database.fixOrderCategories()`), and filter via real-time search queries.

```mermaid
graph TD
    subgraph CodeEntitySpace["Code Entity Space"]
        EditCategoriesPage["EditCategoriesPage (editCategoriesPage.dart)"]
        WatchMainCats["database.watchAllMainCategoriesWithDetails()"]
        WatchSubCats["database.watchAllSubCategoriesIndexedByMainCategoryPk()"]
        CategoryIconWidget["CategoryIcon (categoryIcon.dart)"]
    end
    EditCategoriesPage --> WatchMainCats
    EditCategoriesPage --> WatchSubCats
    WatchMainCats --> CategoryIconWidget
    WatchSubCats --> CategoryIconWidget
```

Sources: `[budget/lib/pages/editCategoriesPage.dart:31-170]()`, `[budget/lib/widgets/categoryIcon.dart:13-58]()`

---

# Page: Category Visualization

# Category Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [budget/lib/widgets/categoryEntry.dart](budget/lib/widgets/categoryEntry.dart)
- [budget/lib/widgets/pieChart.dart](budget/lib/widgets/pieChart.dart)

</details>



## Purpose and Scope

This document details how the Cashew app implements category visualization for individual entries, pie charts, and spending breakdowns. Category visualization translates financial data into intuitive UI elements using custom Flutter widgets like `CategoryEntry` [budget/lib/widgets/categoryEntry.dart:23]() and `PieChartDisplay` [budget/lib/widgets/pieChart.dart:156]().

For category creation and modification mechanics, refer to [Category Creation & Editing](#6.1). For home page visual dashboards, see [Visualizations](#7.1).

Sources:
- [budget/lib/widgets/categoryEntry.dart:23-50]()
- [budget/lib/widgets/pieChart.dart:13-30]()

---

## Category Visual Elements

Categories utilize unique visual identifiers stored in the database schema (`TransactionCategory`), including custom colors, standard icon identifiers, and emoji icons.

```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        CategoryData["Category Data Attributes"]
        VisualPresentation["Visual Representation Widget Layer"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        TransactionCategory["TransactionCategory table entity in budget/database/tables.dart"]
        CategoryEntry["CategoryEntry class in budget/lib/widgets/categoryEntry.dart"]
        CategoryIconPercent["CategoryIconPercent widget in budget/widgets/categoryIcon.dart"]
    end

    CategoryData --> TransactionCategory
    VisualPresentation --> CategoryEntry
    VisualPresentation --> CategoryIconPercent
```
*Diagram: Bridging Natural Language Space to Code Entity Space for Category Attributes*

Sources:
- [budget/lib/widgets/categoryEntry.dart:23-80]()
- [budget/lib/widgets/pieChart.dart:13-30]()

### Color Coding and Dynamic Styling

Each category holds a hex color string (`colour`). The application computes contrasting styles and background fills. Pastel modifications are dynamically applied depending on light or dark mode settings.

Sources:
- [budget/lib/widgets/categoryEntry.dart:157-164]()
- [budget/lib/widgets/pieChart.dart:124-147]()

---

## Category Entry Display (`CategoryEntry`)

The `CategoryEntry` widget [budget/lib/widgets/categoryEntry.dart:23]() renders individual category rows across transaction lists, budget breakdowns, and selection sheets.

```mermaid
flowchart TD
    subgraph CodeSpace["Code Entity Space"]
        CE["CategoryEntry.build() in budget/lib/widgets/categoryEntry.dart"]
        CIP["CategoryIconPercent in budget/widgets/categoryIcon.dart"]
        TP["ThinProgress in budget/widgets/categoryLimits.dart"]
    end

    CE --> CIP
    CE --> TP
```
*Diagram: Category Entry Widget Composition Mapping*

### Computation of Spending Percentages

The widget computes spending proportions (`percentSpent`) differently depending on whether a budget limit exists:
1. **Unbudgeted Categories**: Ratio of `categorySpent` against `totalSpent`.
2. **Absolute Spending Limits**: Ratio of `categorySpent` against `categoryLimitAmount`.
3. **Percentage Limits**: Ratio against an adjusted limit derived from the parent budget's threshold.

Sources:
- [budget/lib/widgets/categoryEntry.dart:102-122]()
- [budget/lib/widgets/categoryEntry.dart:123-134]()

---

## Pie Chart Visualization (`PieChartWrapper` & `PieChartDisplay`)

The pie chart implementation aggregates spending totals by category, rendering interactive segments via the `fl_chart` package dependencies.

```mermaid
flowchart LR
    subgraph CodeSpacePie["Pie Chart Code Entities"]
        PCW["PieChartWrapper in budget/lib/widgets/pieChart.dart"]
        PCD["PieChartDisplay in budget/lib/widgets/pieChart.dart"]
        GCD["getCategoryDetails() in budget/lib/widgets/pieChart.dart"]
    end

    PCW --> PCD
    PCD --> GCD
```
*Diagram: Pie Chart Rendering Architecture and Code Map*

### Component Breakdown and Data Filtering

`PieChartWrapper` [budget/lib/widgets/pieChart.dart:55]() filters out categories with zero transaction totals to prevent touch-index offset errors within the underlying chart display states. `PieChartDisplayState` [budget/lib/widgets/pieChart.dart:173]() manages staggered fade-in animations and touched index states for active segments.

Sources:
- [budget/lib/widgets/pieChart.dart:55-152]()
- [budget/lib/widgets/pieChart.dart:173-213]()

---

## Heatmap Visualization

Heatmaps provide calendar-style density tracking over multi-month date ranges, using intensity scaling determined by daily transaction volumes and income/expense classification.

Sources:
- [budget/lib/pages/homePage/homePageHeatmap.dart:22-88]()
- [budget/lib/pages/homePage/homePageHeatmap.dart:324-358]()

---

## Line Graph Visualization

Line graphs map cumulative or absolute spending totals over customizable time horizons, supporting real-time stream updates and category-specific data series filters.

Sources:
- [budget/lib/pages/homePage/homePageLineGraph.dart:22-103]()
- [budget/lib/pages/homePage/homePageLineGraph.dart:105-267]()

---

## Technical Implementation Notes

1. **Reactive Streams**: Visual widgets subscribe to Drift database streams to ensure immediate re-rendering upon transaction mutations.
2. **Performance Constraints**: Expensive aggregation computations and color lookups are isolated or cached where appropriate to prevent frame drops during scrolling.

Sources:
- [budget/lib/widgets/categoryEntry.dart:82-95]()
- [budget/lib/widgets/pieChart.dart:31-44]()

---

# Page: Home Page & Dashboards

# Home Page & Dashboards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [budget/lib/pages/editHomePage.dart](budget/lib/pages/editHomePage.dart)
- [budget/lib/pages/homePage/homePage.dart](budget/lib/pages/homePage/homePage.dart)

</details>



The Home Page serves as the central dashboard of the Cashew budget application, engineered to aggregate, compute, and visualize multi-account financial telemetry. The core UI container `HomePage` [`budget/lib/pages/homePage/homePage.dart:44-51`] manages a reactive scroll controller [`budget/lib/pages/homePage/homePage.dart:85-87`], dynamic header animation states [`budget/lib/pages/homePage/homePage.dart:76-77`], and a customizable modular stack of financial widgets configured via `EditHomePage` [`budget/lib/pages/editHomePage.dart:59-64`]. 

For comprehensive documentation on specific charts and metric components, see [Visualizations](#7.1). For details regarding platform widgets, deep links, and launch checks, see [Home Widgets & Integration](#7.2).

## Home Page Architecture & Customization

The home dashboard renders its enabled sections sequentially based on the `appStateSettings["homePageOrder"]` configuration vector [`budget/lib/pages/homePage/homePage.dart:110`]. The stateful wrapper `HomePageState` [`budget/lib/pages/homePage/homePage.dart:53-105`] handles lifecycle events, scroll listener offsets for sticky headers [`budget/lib/pages/homePage/homePage.dart:89-97`], and transaction sliding selector state [`budget/lib/pages/homePage/homePage.dart:78`].

```mermaid
graph TD
    HP["HomePage\n(budget/lib/pages/homePage/homePage.dart)"] --> HPS["HomePageState\n(budget/lib/pages/homePage/homePage.dart)"]
    HPS --> SC["ScrollController\nAnimationControllers"]
    HPS --> EHP["EditHomePage\n(budget/lib/pages/editHomePage.dart)"]
    EHP --> AS["appStateSettings['homePageOrder']"]
    
    subgraph "WidgetsStack"
        HPS --> W1["HomePageWalletSwitcher"]
        HPS --> W2["HomePagePieChart"]
        HPS --> W3["HomePageLineGraph"]
        HPS --> W4["HomePageHeatmap"]
        HPS --> W5["HomeTransactions"]
    end
```

Users can customize section visibility, sorting order, and pinned accounts through `EditHomePage` [`budget/lib/pages/editHomePage.dart:59-64`], which persists layout preferences back into the global `appStateSettings` state dictionary.

Sources:
- `budget/lib/pages/homePage/homePage.dart:44-105`
- `budget/lib/pages/editHomePage.dart:59-71`

## Core Visualizations Overview

The dashboard exposes several analytical components that ingest Drift database streams to render financial metrics. These include categorical spending breakdowns, chronological trend lines, activity heatmaps, net worth calculations, and cash flow summaries.

```mermaid
graph TD
    DB[(Drift Database)] -->|Transactions / Wallets / Budgets| Streams[Reactive Database Streams]
    
    Streams --> PC["HomePagePieChart\n(budget/lib/pages/homePage/homePagePieChart.dart)"]
    Streams --> LG["HomePageLineGraph\n(budget/lib/pages/homePage/homePageLineGraph.dart)"]
    Streams --> HM["HomePageHeatmap\n(budget/lib/pages/homePage/homePageHeatmap.dart)"]
    Streams --> NW["HomePageNetWorth\n(budget/lib/pages/homePage/homePageNetWorth.dart)"]
    Streams --> SS["HomePageAllSpendingSummary\n(budget/lib/pages/homePage/homePageAllSpendingSummary.dart)"]
```

For exhaustive details on calculation algorithms, point-generation logic (`calculatePoints`), custom date filtering, and charting widgets, refer to [Visualizations](#7.1).

Sources:
- `budget/lib/pages/homePage/homePage.dart:5-16`
- `budget/lib/pages/homePage/homePageLineGraph.dart:1-25`

## Home Screen Integration & System Services

Beyond in-app rendering, the dashboard subsystem integrates with host operating systems via home screen widgets, quick actions, app links, notification handlers, and biometric launch checks.

- **Widgets & Launch Handling**: Android and iOS home screen widgets refresh visual summaries and invoke `CheckWidgetLaunch` [`budget/lib/widgets/util/checkWidgetLaunch.dart:41`] upon user interaction.
- **Quick Actions & App Links**: System shortcuts and URI deep-links route users directly to specific workflows, such as transaction creation or account transfers.
- **Biometric Authentication**: Security checks run on app startup via `InitializeBiometrics` to protect sensitive financial dashboards.

For deep-dive documentation on these system-level integrations and handlers, refer to [Home Widgets & Integration](#7.2).

Sources:
- `budget/lib/pages/homePage/homePage.dart:38-42`
- `budget/lib/widgets/util/checkWidgetLaunch.dart:19-45`

---

# Page: Visualizations

# Visualizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [budget/lib/pages/homePage/homePageAllSpendingSummary.dart](budget/lib/pages/homePage/homePageAllSpendingSummary.dart)
- [budget/lib/pages/homePage/homePageHeatmap.dart](budget/lib/pages/homePage/homePageHeatmap.dart)
- [budget/lib/pages/homePage/homePageLineGraph.dart](budget/lib/pages/homePage/homePageLineGraph.dart)
- [budget/lib/pages/homePage/homePageNetWorth.dart](budget/lib/pages/homePage/homePageNetWorth.dart)
- [budget/lib/pages/homePage/homePagePieChart.dart](budget/lib/pages/homePage/homePagePieChart.dart)
- [budget/lib/struct/currencyFunctions.dart](budget/lib/struct/currencyFunctions.dart)
- [budget/lib/struct/initializeBiometrics.dart](budget/lib/struct/initializeBiometrics.dart)
- [budget/lib/struct/initializeNotifications.dart](budget/lib/struct/initializeNotifications.dart)
- [budget/lib/struct/quickActions.dart](budget/lib/struct/quickActions.dart)
- [budget/lib/widgets/exportCSV.dart](budget/lib/widgets/exportCSV.dart)
- [budget/lib/widgets/framework/popupFramework.dart](budget/lib/widgets/framework/popupFramework.dart)
- [budget/lib/widgets/importCSV.dart](budget/lib/widgets/importCSV.dart)
- [budget/lib/widgets/lineGraph.dart](budget/lib/widgets/lineGraph.dart)
- [budget/lib/widgets/util/appLinks.dart](budget/lib/widgets/util/appLinks.dart)
- [budget/lib/widgets/util/checkWidgetLaunch.dart](budget/lib/widgets/util/checkWidgetLaunch.dart)

</details>



This document provides a technical overview of the data visualization components in Cashew, explaining how spending data is transformed into visual representations. This page focuses specifically on the implementation of pie charts, line graphs, heat maps, net worth, and spending summary components.

For information about how visualizations integrate with the Home Page dashboard, see [Home Page & Dashboards](#7) and [Home Widgets & Integration](#7.2).

## Visualization Overview

Cashew employs several primary visualization types, each serving a specific purpose in helping users understand their financial data:

1. **Pie Charts** - Display spending distribution by category (`HomePagePieChart`) [budget/lib/pages/homePage/homePagePieChart.dart:28-155]().
2. **Line Graphs** - Show spending trends over time (`HomePageLineGraph`, `PastSpendingGraph`) [budget/lib/pages/homePage/homePageLineGraph.dart:23-103]().
3. **Heat Maps** - Visualize transaction patterns on a calendar interface (`HomePageHeatMap`, `HeatMap`) [budget/lib/pages/homePage/homePageHeatmap.dart:22-89]().
4. **Net Worth & Spending Summaries** - Aggregate account balances and cash flows (`HomePageNetWorth`) [budget/lib/pages/homePage/homePageNetWorth.dart:22-114]().

These visualizations are implemented as discrete components that consume transaction streams from the database and render them using reactive Flutter widgets.

```mermaid
flowchart TD
    subgraph "Database Layer"
        DB["database (AppDatabase)"] --> TransactionStream["getTransactionsInTimeRangeFromCategories()"]
        DB --> WalletStream["getAllPinnedWallets()"]
    end

    subgraph "Data Processing & Bridge"
        CalculatePoints["calculatePoints(CalculatePointsParams p)"]
        PairStruct["Pair (x, y coordinates)"]
        GetHeatMapColor["getHeatMapColor()"]
        
        TransactionStream --> CalculatePoints
        CalculatePoints --> PairStruct
        PairStruct --> GetHeatMapColor
    end

    subgraph "Visualization Code Entities"
        PieChart["HomePagePieChart / PieChartDisplay"]
        LineGraph["HomePageLineGraph / PastSpendingGraph"]
        HeatMapWidget["HomePageHeatMap / HeatMap"]
        NetWorthWidget["HomePageNetWorth / TransactionsAmountBox"]
        
        PairStruct --> LineGraph
        PairStruct --> HeatMapWidget
        WalletStream --> NetWorthWidget
    end

    subgraph "Page Integration"
        Home["HomePage"]
        NetWorth["WalletDetailsPage"]
        
        PieChart --> Home
        LineGraph --> Home
        HeatMapWidget --> Home
        NetWorthWidget --> Home
    end
```

Sources: [budget/lib/pages/homePage/homePagePieChart.dart:28-155](), [budget/lib/pages/homePage/homePageLineGraph.dart:23-103](), [budget/lib/pages/homePage/homePageHeatmap.dart:22-89](), [budget/lib/pages/homePage/homePageNetWorth.dart:22-114]()

## Pie Chart Visualization

Pie charts in Cashew visualize the distribution of spending across different categories, utilizing the `fl_chart` library.

### Core Components

The pie chart implementation consists of the following key classes:

1. **`HomePagePieChart`** - Stateful wrapper handling page switching between outgoing and incoming spending views [budget/lib/pages/homePage/homePagePieChart.dart:28-155]().
2. **`PieChartDisplay`** - Core rendering component that maps category totals to chart sections.

```mermaid
classDiagram
    class HomePagePieChart {
        +openPieChartSettings()
        +build(BuildContext context)
    }
    
    class PieChartHomeAndCategorySummary {
        +bool isIncome
        +bool animatedSizeCategoryContainer
        +TransactionCategory selectedCategory
        +build(BuildContext context)
    }
    
    class IncomeOutcomeArrowPageIndicator {
        +PageController controller
        +Function onTap
        +build(BuildContext context)
    }
    
    HomePagePieChart --> PieChartHomeAndCategorySummary : renders
    HomePagePieChart --> IncomeOutcomeArrowPageIndicator : controls
```

Sources: [budget/lib/pages/homePage/homePagePieChart.dart:28-155]()

### Data Flow and Rendering

The pie chart listens to category spending streams and handles layout breakpoints: when width is constrained (`constraints.maxWidth < 320 * 2 + 50`), it uses an `ExpandablePageView` to toggle between expense and income pie charts with an `IncomeOutcomeArrowPageIndicator` [budget/lib/pages/homePage/homePagePieChart.dart:70-124](). Otherwise, it displays them side by side in a `Row` [budget/lib/pages/homePage/homePageLineGraph.dart]().

Sources: [budget/lib/pages/homePage/homePagePieChart.dart:70-147]()

## Line Graph Visualization

Line graphs display spending trends over time, supporting multiple display modes configured via `appStateSettings["lineGraphDisplayType"]` [budget/lib/pages/homePage/homePageLineGraph.dart:57-99]().

### Display Modes

| Mode Enum | Description | Implementation |
|-----------|-------------|----------------|
| `Default30Days` | Last 30 days of transactions | Uses `PastSpendingGraph` with default window [budget/lib/pages/homePage/homePageLineGraph.dart:57-62]() |
| `CustomStartDate` | Custom date range specified by user | Parses `appStateSettings["lineGraphStartDate"]` [budget/lib/pages/homePage/homePageLineGraph.dart:70-77]() |
| `Budget` | References a specific budget | Queries `database.getBudget(...)` and renders `BudgetLineGraph` [budget/lib/pages/homePage/homePageLineGraph.dart:78-95]() |
| `AllTime` | Shows all transactions from earliest record | Sets `allTimeUpToFirstTransaction = true` [budget/lib/pages/homePage/homePageLineGraph.dart:63-69]() |

Sources: [budget/lib/pages/homePage/homePageLineGraph.dart:16-99]()

### Core Components and Data Processing

The line graph rendering uses `_LineChart` (backed by `fl_chart`) and `PastSpendingGraph` [budget/lib/widgets/lineGraph.dart:13-45](), [budget/lib/pages/homePage/homePageLineGraph.dart:105-135]().

```mermaid
classDiagram
    class HomePageLineGraph {
        +int selectedSlidingSelector
        +build(BuildContext context)
    }
    
    class PastSpendingGraph {
        +bool isIncome
        +int monthsToLoad
        +DateTime customStartDate
        +buildLineChart()
        +build(BuildContext context)
    }
    
    class _LineChart {
        +List~List~FlSpot~~ spots
        +Pair maxPair
        +Pair minPair
        +Color color
        +bool isCurved
        +LineChartData data
        +build(BuildContext context)
    }
    
    HomePageLineGraph --> PastSpendingGraph : selects mode
    PastSpendingGraph --> _LineChart : passes points
```

Sources: [budget/lib/pages/homePage/homePageLineGraph.dart:23-135](), [budget/lib/widgets/lineGraph.dart:13-45]()

## Heat Map Visualization

The heat map provides a calendar-style grid visualization of daily transaction intensity.

### Implementation

The heat map is composed of `HomePageHeatMap` (which fetches transaction streams for multiple months) and `HeatMap` (which renders the scrollable grid) [budget/lib/pages/homePage/homePageHeatmap.dart:22-105]().

```mermaid
classDiagram
    class HomePageHeatMap {
        +int monthsToLoad
        +loadMoreMonths(int amountToLoad)
        +build(BuildContext context)
    }
    
    class HeatMap {
        +List~Pair~ points
        +double dayWidth
        +double dayPadding
        +double bottomTitleSpacing
        +Function loadMoreMonths
        +getMaxY()
        +getMinY()
        +build(BuildContext context)
    }
    
    HomePageHeatMap --> HeatMap : passes points and loadMoreMonths
```

Sources: [budget/lib/pages/homePage/homePageHeatmap.dart:22-105]()

### Heat Map Rendering and Interaction

`HeatMap` calculates weekday offsets based on locale settings (`appStateSettings["firstDayOfWeek"]`) and builds a horizontally reverse-scrolling `ListView` of weeks [budget/lib/pages/homePage/homePageHeatmap.dart:134-192](). Reaching the edge triggers `loadMoreMonths!(1)` via a `NotificationListener<ScrollNotification>` [budget/lib/pages/homePage/homePageHeatmap.dart:178-186]().

Sources: [budget/lib/pages/homePage/homePageHeatmap.dart:134-192]()

## Net Worth & Spending Summary Components

Net worth and total spending summaries are encapsulated in widgets like `HomePageNetWorth` [budget/lib/pages/homePage/homePageNetWorth.dart:22-114]().

### Core Components

```mermaid
classDiagram
    class HomePageNetWorth {
        +build(BuildContext context)
    }
    
    class TransactionsAmountBox {
        +Function onLongPress
        +String label
        +Function getTextColor
        +Stream totalWithCountStream
        +Widget openPage
        +build(BuildContext context)
    }
    
    class WalletPickerPeriodCycle {
        +String allWalletsSettingKey
        +String cycleSettingsExtension
        +HomePageWidgetDisplay homePageWidgetDisplay
        +build(BuildContext context)
    }
    
    HomePageNetWorth --> TransactionsAmountBox : renders net total
    WalletPickerPeriodCycle --> HomePageNetWorth : configures wallet/cycle scope
```

Sources: [budget/lib/pages/homePage/homePageNetWorth.dart:22-152]()

`HomePageNetWorth` queries `database.getAllPinnedWallets(HomePageWidgetDisplay.NetWorth)` and watches total sums via `database.watchTotalWithCountOfWallet(...)` [budget/lib/pages/homePage/homePageNetWorth.dart:28-88](). It supports custom conditional text coloring (`getTextColor`) based on whether `netTotalsColorful` is enabled and formats values according to the selected wallet's decimal precision [budget/lib/pages/homePage/homePageNetWorth.dart:53-75]().

Sources: [budget/lib/pages/homePage/homePageNetWorth.dart:28-105]()

## Summary

Cashew's visualization system integrates reactive database streams with specialized charting components (`fl_chart`, custom grids, and summary boxes). These components ensure that charts, heat maps, and net worth calculations update in real time when transactions are created, edited, or deleted.

Sources: [budget/lib/pages/homePage/homePagePieChart.dart](), [budget/lib/pages/homePage/homePageLineGraph.dart](), [budget/lib/pages/homePage/homePageHeatmap.dart](), [budget/lib/pages/homePage/homePageNetWorth.dart]()

---

# Page: Home Widgets & Integration

# Home Widgets & Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [budget/lib/pages/homePage/homePageAllSpendingSummary.dart](budget/lib/pages/homePage/homePageAllSpendingSummary.dart)
- [budget/lib/pages/homePage/homePageBudgets.dart](budget/lib/pages/homePage/homePageBudgets.dart)
- [budget/lib/pages/homePage/homePageCreditDebts.dart](budget/lib/pages/homePage/homePageCreditDebts.dart)
- [budget/lib/pages/homePage/homePageNetWorth.dart](budget/lib/pages/homePage/homePageNetWorth.dart)
- [budget/lib/pages/homePage/homePageObjectives.dart](budget/lib/pages/homePage/homePageObjectives.dart)
- [budget/lib/pages/homePage/homePagePieChart.dart](budget/lib/pages/homePage/homePagePieChart.dart)
- [budget/lib/pages/homePage/homePageUpcomingTransactions.dart](budget/lib/pages/homePage/homePageUpcomingTransactions.dart)
- [budget/lib/pages/homePage/homePageWalletList.dart](budget/lib/pages/homePage/homePageWalletList.dart)
- [budget/lib/pages/homePage/homePageWalletSwitcher.dart](budget/lib/pages/homePage/homePageWalletSwitcher.dart)
- [budget/lib/struct/currencyFunctions.dart](budget/lib/struct/currencyFunctions.dart)
- [budget/lib/struct/initializeBiometrics.dart](budget/lib/struct/initializeBiometrics.dart)
- [budget/lib/struct/initializeNotifications.dart](budget/lib/struct/initializeNotifications.dart)
- [budget/lib/struct/quickActions.dart](budget/lib/struct/quickActions.dart)
- [budget/lib/widgets/util/appLinks.dart](budget/lib/widgets/util/appLinks.dart)
- [budget/lib/widgets/util/checkWidgetLaunch.dart](budget/lib/widgets/util/checkWidgetLaunch.dart)

</details>



This page documents the external integration points in Cashew that extend its functionality beyond the app boundaries. This includes home screen widgets (on Android), app links (deep linking), quick actions, notifications, and biometric authentication integration. For information about cloud syncing and Google account integration, see [Account & Sync Settings](#8.1).

Sources:
- [budget/lib/widgets/util/checkWidgetLaunch.dart:1-104]()
- [budget/lib/struct/initializeBiometrics.dart:24-62]()

## Home Screen Widgets

Cashew provides home screen widgets for Android devices through the `home_widget` plugin. These widgets display financial information and provide quick access to common actions such as adding transactions or transfers.

### Widget Types

The app offers several widget types:
1. **Net Worth Widget**: Displays total net worth across all or selected accounts.
2. **Net Worth Plus Widget**: Combines net worth display with a quick-add transaction action.
3. **Plus Widget**: Quick shortcut to open the transaction creation screen.
4. **Transfer Widget**: Quick shortcut to transfer money between accounts.

```mermaid
flowchart LR
    subgraph "Android Home Screen"
        NW["Net Worth Widget"]
        NWP["Net Worth Plus Widget"]
        P["Plus Widget"]
        T["Transfer Widget"]
    end
    
    subgraph "Code Entity Space"
        WDP["WalletDetailsPage"]
        ATP["AddTransactionPage"]
        TBS["TransferBalancePopup"]
    end

    NW -->|"Tap"| WDP
    NWP -->|"Tap Net Worth"| WDP
    NWP -->|"Tap Plus"| ATP
    P -->|"Tap"| ATP
    T -->|"Tap"| TBS
```

Sources:
- [budget/lib/widgets/util/checkWidgetLaunch.dart:57-97]()

### Widget Implementation

Widget functionality is managed by the `CheckWidgetLaunch` stateful widget and `RenderHomePageWidgets`, which initialize the widget connection via `HomeWidget.setAppGroupId('WIDGET_GROUP_ID')`, listen for widget clicks via `HomeWidget.widgetClicked`, and handle initial launches using `HomeWidget.initiallyLaunchedFromHomeWidget()`.

```mermaid
classDiagram
    class CheckWidgetLaunch {
        +initState()
        -_checkForWidgetLaunch()
        -_launchedFromWidget(Uri? uri)
    }
    
    class RenderHomePageWidgets {
        +refreshState()
        +build(BuildContext context)
    }
    
    class widgetActionThrottler {
        +canProceed()
    }
    
    CheckWidgetLaunch --> widgetActionThrottler : "throttles actions"
    CheckWidgetLaunch ..> HomeWidget : "listens events"
    RenderHomePageWidgets ..> updateWidgetColorsAndText : "calls"
```

Sources:
- [budget/lib/widgets/util/checkWidgetLaunch.dart:30-104]()
- [budget/lib/widgets/util/checkWidgetLaunch.dart:106-161]()

### Widget Styling and Configuration

Widgets adapt to the app's theme and opacity settings using `updateWidgetColorsAndText(BuildContext context)`.

```mermaid
flowchart TD
    subgraph "Configuration Space"
        themeSet["widgetTheme setting"]
        opacitySet["widgetOpacity setting"]
    end
    
    subgraph "updateWidgetColorsAndText()"
        getTheme["getLightTheme() / getDarkTheme()"]
        saveData["HomeWidget.saveWidgetData()"]
        updateW["HomeWidget.updateWidget()"]
    end

    themeSet --> getTheme
    opacitySet --> saveData
    getTheme --> saveData
    saveData --> updateW
```

Sources:
- [budget/lib/widgets/util/checkWidgetLaunch.dart:113-161]()

---

## App Links (Deep Links)

Cashew supports deep linking through app links, enabling external triggers to launch Cashew with pre-defined parameters for batch processing or direct transaction creation.

### Supported Endpoints

The app supports endpoints such as `/addTransaction` and `/addTransactionRoute` to process incoming transaction parameters or navigate to creation sheets.

Sources:
- [budget/lib/widgets/util/appLinks.dart:127-361]()

---

## Quick Actions

Quick actions provide home screen shortcuts (via long-pressing the app icon). They are initialized via `runQuickActionsPayLoads(context)`.

```mermaid
flowchart TD
    subgraph "Quick Actions Initialization"
        Init["runQuickActionsPayLoads()"]
        QuickActionsAPI["QuickActions.initialize()"]
        ShortcutList["quickActions.setShortcutItems()"]
    end

    subgraph "Actions Executed"
        AddTx["addTransaction -> AddTransactionPage"]
        Transfer["transferTransaction -> TransferBalancePopup"]
        Budget["openBudget-{id} -> BudgetPage"]
    end

    Init --> QuickActionsAPI
    QuickActionsAPI --> ShortcutList
    ShortcutList --> AddTx
    ShortcutList --> Transfer
    ShortcutList --> Budget
```

Sources:
- [budget/lib/struct/quickActions.dart:21-88]()

---

## Notifications

Cashew implements a notification system for daily reminders and upcoming/overdue transactions managed in `initializeNotifications.dart`.

```mermaid
flowchart TD
    subgraph "Notification Setup"
        InitNotif["initializeNotifications()"]
        Plugin["FlutterLocalNotificationsPlugin"]
        Daily["setDailyNotifications()"]
        Upcoming["setUpcomingNotifications()"]
    end

    subgraph "Payload Actions"
        PayloadSelect["onSelectNotification()"]
        RunPay["runNotificationPayLoads()"]
    end

    InitNotif --> Plugin
    Plugin --> Daily
    Plugin --> Upcoming
    Plugin --> PayloadSelect --> RunPay
```

Sources:
- [budget/lib/struct/initializeNotifications.dart:16-145]()

---

## Biometric Launch Checks

App security via biometrics is handled by `checkBiometrics()` and the `InitializeBiometrics` widget wrapper.

```mermaid
flowchart TD
    subgraph "Biometric Verification"
        InitBio["InitializeBiometrics.initState()"]
        CheckBio["checkBiometrics()"]
        LocalAuth["LocalAuthentication.authenticate()"]
    end

    subgraph "AuthResult States"
        Waiting["AuthResult.waiting"]
        Auth["AuthResult.authenticated"]
        Unauth["AuthResult.unauthenticated"]
        Error["AuthResult.error / errorBackupRestoreLaunch"]
    end

    InitBio --> CheckBio
    CheckBio --> LocalAuth
    LocalAuth --> Waiting
    Waiting --> Auth
    Waiting --> Unauth
    Waiting --> Error
```

Sources:
- [budget/lib/struct/initializeBiometrics.dart:24-94]()

---

## Integration Architecture Overview

```mermaid
graph TD
    subgraph "External Sources"
        HW["Home Widgets"]
        AL["App Links"]
        QA["Quick Actions"]
        NT["Notifications"]
        BA["Biometric Auth"]
    end
    
    subgraph "Core App Modules"
        DB[(Drift Database)]
        NAV["navigatorKey / Navigation"]
        TX["AddTransactionPage"]
        ST["appStateSettings"]
    end
    
    HW --> NAV
    AL --> TX
    QA --> NAV
    NT --> NAV
    BA --> ST
```

Sources:
- [budget/lib/widgets/util/checkWidgetLaunch.dart:1-104]()
- [budget/lib/struct/quickActions.dart:21-88]()
- [budget/lib/struct/initializeNotifications.dart:16-106]()
- [budget/lib/struct/initializeBiometrics.dart:24-62]()

## Integration Feature Summary

| Integration Type | Purpose | Main Implementation File | Platform Support |
|------------------|---------|--------------------------|-----------------|
| Home Widgets | Display financial data on home screen | `checkWidgetLaunch.dart` | Android only |
| App Links | Allow deep linking from other apps | `appLinks.dart` | Android, iOS, Web |
| Quick Actions | Provide shortcuts to common functions | `quickActions.dart` | Android, iOS |
| Notifications | Remind users of financial events | `initializeNotifications.dart` | Android, iOS |
| Biometric Auth | Secure app access | `initializeBiometrics.dart` | Android, iOS |

Sources:
- [budget/lib/widgets/util/checkWidgetLaunch.dart:19-29]()
- [budget/lib/struct/initializeBiometrics.dart:24-41]()

---

# Page: Settings & Configuration

# Settings & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [budget/lib/pages/accountsPage.dart](budget/lib/pages/accountsPage.dart)
- [budget/lib/pages/debugPage.dart](budget/lib/pages/debugPage.dart)
- [budget/lib/pages/settingsPage.dart](budget/lib/pages/settingsPage.dart)
- [budget/lib/struct/defaultPreferences.dart](budget/lib/struct/defaultPreferences.dart)
- [budget/lib/struct/settings.dart](budget/lib/struct/settings.dart)
- [budget/lib/widgets/accountAndBackup.dart](budget/lib/widgets/accountAndBackup.dart)
- [budget/lib/widgets/framework/pageFramework.dart](budget/lib/widgets/framework/pageFramework.dart)
- [budget/lib/widgets/navigationFramework.dart](budget/lib/widgets/navigationFramework.dart)
- [budget/lib/widgets/navigationSidebar.dart](budget/lib/widgets/navigationSidebar.dart)
- [budget/lib/widgets/settingsContainers.dart](budget/lib/widgets/settingsContainers.dart)

</details>



This page outlines the architecture and configuration options within Cashew's settings framework. Cashew manages user preferences globally through an in-memory map (`appStateSettings`), which is persisted via `SharedPreferences` and initialized through `getDefaultPreferences()` [budget/lib/struct/settings.dart:26-37](), [budget/lib/struct/defaultPreferences.dart:16-17](). 

This parent page summarizes the overarching settings framework and configuration options, delegating specific technical details to its child pages:
- **[Account & Sync Settings](#8.1)** — Detail Google account login, Google Drive backups, sync client logic, and database import/export
- **[Appearance & Behavior Settings](#8.2)** — Explain theming (Material You, `colors.dart`), number/date formatting, notifications settings, biometrics, and the debug page
- **[Data Import & Export](#8.3)** — Explain CSV import with column mapping, Google Sheets import, CSV export, and raw database file import/export

---

## Settings Framework & Architecture

The app configuration system relies on a global settings map (`appStateSettings`) managed by utility functions in `settings.dart`. When settings change, `updateSettings()` mutates the state, persists the JSON map to `SharedPreferences`, and optionally triggers UI refreshes across registered components [budget/lib/struct/settings.dart:162-175]().

### Diagram: Settings Management Flow
```mermaid
graph TD
    UI["SettingsContainerSwitch"] -->|"updateSettings(key, value)"| US["updateSettings"]
    US -->|"Modify"| AS["appStateSettings"]
    US -->|"Persist JSON"| SP["SharedPreferences"]
    US -->|"Refresh"| PK["appStateKey"]
    DF["getDefaultPreferences"] -->|"Initialize"| AS
```
Sources:
- [budget/lib/struct/settings.dart:162-183]()
- [budget/lib/struct/defaultPreferences.dart:16-17]()

### Diagram: UI Component Mapping
```mermaid
classDiagram
    class MoreActionsPage {
        +MorePages()
    }
    class SettingsPageFramework {
        +refreshState()
    }
    class SettingsContainerSwitch {
        +onSwitched(bool value)
    }
    class SettingsContainerOpenPage {
        +Widget openPage
    }
    MoreActionsPage --> SettingsPageFramework : "opens"
    SettingsPageFramework --> SettingsContainerSwitch : "toggles boolean"
    SettingsPageFramework --> SettingsContainerOpenPage : "navigates"
```
Sources:
- [budget/lib/pages/settingsPage.dart:68-126]()
- [budget/lib/widgets/settingsContainers.dart:15-132]()
- [budget/lib/widgets/settingsContainers.dart:163-225]()

---

## 8.1. Account & Sync Settings

Account and backup features link local database states with Google Drive and synchronization clients. Users authenticate using `signInGoogle()` in `accountAndBackup.dart` to enable cloud backups, account profile tracking, and synchronization routines [budget/lib/widgets/accountAndBackup.dart:76-168]().

For deep technical details on Google login, backup file management, sync client logic, and database import/export utilities, see [Account & Sync Settings](#8.1).

Sources:
- [budget/lib/widgets/accountAndBackup.dart:1-1567]()
- [budget/lib/pages/accountsPage.dart:1-597]()

---

## 8.2. Appearance & Behavior Settings

The visual and operational parameters of Cashew are configured here, covering theme modes (system, light, dark), Material You dynamic coloring (`materialYou`), custom typography (`font`), number and time formatting (`use24HourFormat`), biometrics (`initializeBiometrics`), and advanced flags exposed via `DebugPage` [budget/lib/pages/debugPage.dart:33-161](), [budget/lib/struct/defaultPreferences.dart:24-33]().

For specifics regarding color definitions in `colors.dart`, notification settings, biometrics configuration, and debug tools, see [Appearance & Behavior Settings](#8.2).

Sources:
- [budget/lib/pages/debugPage.dart:1-963]()
- [budget/lib/pages/settingsPage.dart:1-1821]()

---

## 8.3. Data Import & Export

Cashew supports multiple formats for bringing external data into the local Drift/SQLite database or exporting existing datasets. This includes custom CSV mapping (`importCSV.dart`, `exportCSV.dart`), Google Sheets integration, and raw SQLite database file backups (`importDB.dart`, `exportDB.dart`) [budget/lib/widgets/importCSV.dart](), [budget/lib/widgets/exportCSV.dart](), [budget/lib/widgets/importDB.dart]().

For comprehensive guides on column mapping rules, CSV parsing pipelines, and raw database migration, see [Data Import & Export](#8.3).

Sources:
- [budget/lib/widgets/importCSV.dart:1-500]()
- [budget/lib/widgets/exportCSV.dart:1-319]()
- [budget/lib/widgets/importDB.dart:1-122]()

---

# Page: Account & Sync Settings

# Account & Sync Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [budget/lib/pages/debugPage.dart](budget/lib/pages/debugPage.dart)
- [budget/lib/pages/settingsPage.dart](budget/lib/pages/settingsPage.dart)
- [budget/lib/struct/defaultPreferences.dart](budget/lib/struct/defaultPreferences.dart)
- [budget/lib/struct/syncClient.dart](budget/lib/struct/syncClient.dart)
- [budget/lib/widgets/accountAndBackup.dart](budget/lib/widgets/accountAndBackup.dart)
- [budget/lib/widgets/exportDB.dart](budget/lib/widgets/exportDB.dart)
- [budget/lib/widgets/framework/pageFramework.dart](budget/lib/widgets/framework/pageFramework.dart)
- [budget/lib/widgets/importDB.dart](budget/lib/widgets/importDB.dart)
- [budget/lib/widgets/navigationFramework.dart](budget/lib/widgets/navigationFramework.dart)
- [budget/lib/widgets/navigationSidebar.dart](budget/lib/widgets/navigationSidebar.dart)
- [budget/lib/widgets/statusBox.dart](budget/lib/widgets/statusBox.dart)

</details>



This page documents the Google account integration, cloud backup, and device synchronization features of the Cashew app. It covers the authentication flow, backup management, and multi-device synchronization capabilities. For information about local backup and export options, see [Data Import & Export](#8.3).

## Authentication System

Cashew uses Google Sign-In to enable cloud features like backup and sync. The authentication system manages user credentials, permissions, and Google Drive access via `signInGoogle` and `GoogleAuthClient`.

```mermaid
flowchart TD
    subgraph "Authentication Flow"
        A["User Initiates Sign-In"] --> B["Check Internet Connection"]
        B --> C["Request Google Authentication"]
        C --> D{"Silent Sign-In Possible?"}
        D -->|Yes| E["Silent Sign-In signInSilently()"]
        D -->|No| F["Interactive Sign-In Flow signIn()"]
        E --> G{"Authentication Successful?"}
        F --> G
        G -->|Yes| H["Store User Info currentUserEmail"]
        G -->|No| I["Show Error"]
        H --> J["Run Post-Authentication Tasks"]
        J --> K["Refresh UI Components"]
    end
    
    subgraph "Permission Scopes"
        Scopes1["Drive AppData Scope"] 
        Scopes2["Drive File Scope (optional)"]
        Scopes3["Gmail Scopes (optional)"]
        Scopes4["User Info Scopes"]
    end
    
    C --> Scopes1
    C --> Scopes2
    C --> Scopes3
    C --> Scopes4
```

The authentication system manages Google account integration with different permission scopes based on which features the user enables.

Sources:
- [budget/lib/widgets/accountAndBackup.dart:73-204]()
- [budget/lib/struct/defaultPreferences.dart:133-137]()

### Authentication Implementation

The authentication system is primarily implemented through the `signInGoogle` function which handles both initial authentication and refreshing existing sessions [budget/lib/widgets/accountAndBackup.dart:76-168](). The function manages different authentication modes:

- **Silent Sign-In**: Attempts to authenticate without user interaction (`signInSilently()`), primarily used for background sync and auto-login checks [budget/lib/widgets/accountAndBackup.dart:139-152]().
- **Interactive Sign-In**: Prompts the user to select their Google account and grant permissions (`signIn()`) [budget/lib/widgets/accountAndBackup.dart:153]().

Authentication state is stored in the global variables `googleSignIn` and `googleUser`, which are used throughout the app to determine if the user is logged in [budget/lib/widgets/accountAndBackup.dart:73-74]().

```mermaid
classDiagram
    class GoogleAuthClient {
        -Map~String,String~ _headers
        -http.Client _client
        +send(http.BaseRequest) Future~http.StreamedResponse~
    }
    
    class AccountLoginComponents {
        +GoogleSignIn? googleSignIn
        +GoogleSignInAccount? googleUser
        +signInGoogle() Future~bool~
        +signOutGoogle() Future~bool~
        +createSyncBackup() Future~bool~
        +testIfHasGmailAccess() Future~bool~
    }
    
    GoogleAuthClient --> AccountLoginComponents : Used by
```

Sources:
- [budget/lib/widgets/accountAndBackup.dart:64-204]()

## Backup System

The backup system uses Google Drive to store database backups in the application-specific data folder (`drive.DriveApi.driveAppdataScope`) [budget/lib/widgets/accountAndBackup.dart:118](). Backups can be created manually or automatically based on user settings.

```mermaid
flowchart TD
    subgraph "Backup System"
        A["Create Backup createSyncBackup()"] --> B["Get Current Database Info"]
        B --> C["Authenticate with Google Drive GoogleAuthClient"]
        C --> D["Create Drive File"]
        D --> E["Upload Database to Drive"]
        E --> F["Update Last Backup Timestamp lastBackup"]
        
        G["Restore Backup importDB()"] --> H["List Backups in Drive"]
        H --> I["Select Backup to Restore"]
        I --> J["Download Database File"]
        J --> K["Overwrite Local Database overwriteDefaultDB()"]
        K --> L["Restart App to Load Changes restartAppPopup()"]
        
        M["Auto Backup"] --> N["Check Last Backup Date"]
        N --> O{"Backup Needed?"}
        O -->|Yes| P["Run Background Backup"]
        O -->|No| Q["Skip Backup"]
        P --> R["Delete Old Backups deleteBackup()"]
    end
```

Sources:
- [budget/lib/widgets/accountAndBackup.dart:302-341]()
- [budget/lib/widgets/syncClient.dart:77-153]()
- [budget/lib/widgets/importDB.dart:43-55]()

### Backup Management Features

The backup system provides the following key features:

1. **Manual Backups**: Users can create backups on demand via `exportDB()` and `saveDBFileToDevice()` [budget/lib/widgets/exportDB.dart:11-45]().
2. **Automatic Backups**: Configurable automatic backups based on frequency settings (`autoBackups`, `autoBackupsFrequency`) [budget/lib/struct/defaultPreferences.dart:133-134]().
3. **Backup Listing**: View and manage existing backups through Google Drive file lists.
4. **Backup Restoration**: Restore data from a previous backup file using `importDB()` [budget/lib/widgets/importDB.dart:57-105]().
5. **Backup Limits**: Control how many backups are stored to prevent space issues (`backupLimit`) [budget/lib/struct/defaultPreferences.dart:19]().

Backup files are named with a timestamp and device identifier, making it easy to identify when and where they were created. The app also handles the cleanup of old backups based on the user's backup limit setting.

Sources:
- [budget/lib/widgets/exportDB.dart:11-64]()
- [budget/lib/widgets/importDB.dart:15-122]()
- [budget/lib/struct/defaultPreferences.dart:18-23]()

## Device Synchronization

The device synchronization system allows users to keep their data consistent across multiple devices by leveraging the cloud backup infrastructure and sync clients (`syncClient.dart`) [budget/lib/struct/syncClient.dart:1-548]().

```mermaid
flowchart TD
    subgraph "Device Sync System"
        A["Initialize Sync"] --> B["Check Authentication Status signInGoogle()"]
        B --> C["Create Device-Specific Backup createSyncBackup()"]
        C --> D["Sync Pending Queue on Server"]
        D --> E["Get Cloud Budgets"]
        E --> F["Update Last Synced Timestamp lastSynced"]
        
        G["Auto Sync on Change"] --> H{"Sync Setting Enabled? backupSync"}
        H -->|Yes| I["Detect Database Changes"]
        I --> J["Create Sync Backup syncTimeoutTimer"]
        
        K["Manual Sync"] --> L["Run All Cloud Functions"]
        L --> M["Show Success/Error Message"]
    end
```

Sources:
- [budget/lib/struct/syncClient.dart:77-153]()
- [budget/lib/struct/defaultPreferences.dart:20-22]()

### Sync Implementation

The system uses special sync backup files to differentiate them from regular backups, recognized via `isSyncBackupFile()` and `getCurrentDeviceSyncBackupFileName()` [budget/lib/struct/syncClient.dart:25-38](). Device-specific sync files contain information about the device's state that needs to be synchronized with other devices.

Key sync functions include:

1. `createSyncBackup`: Manages timed debounced uploads (`backupDebounce`) when database changes occur if `syncEveryChange` is active [budget/lib/struct/syncClient.dart:77-153]().
2. `getDateOfLastSyncedWithClient` / `setDateOfLastSyncedWithClient`: Tracks per-device sync timestamps using `SharedPreferences` [budget/lib/struct/syncClient.dart:49-72]().
3. `cancelAndPreventSyncOperation`: Cancels active sync streams safely using `CancelableCompleter` [budget/lib/struct/syncClient.dart:181-188]().

Sources:
- [budget/lib/struct/syncClient.dart:25-188]()

## UI Components

The Account & Sync settings are accessible through multiple UI entry points, designed to make cloud features easily accessible across the app.

```mermaid
component "Account & Sync UI Components" {
    component "Account Page" {
        [Profile Display]
        [Login/Logout Controls accountsPage.dart]
        [Backup Controls accountAndBackup.dart]
        [Device Management]
    }
    
    component "Navigation Elements" {
        [Google Account Login Button]
        [Sidebar Sync Button navigationSidebar.dart]
        [Settings Page Entry settingsPage.dart]
    }
    
    component "Backup Management UI" {
        [Backup List Display]
        [Restore Option importDB.dart]
        [Delete Backup Controls deleteBackup]
    }
}
```

### Account Page

The Account Page is the main interface for managing account settings, backup controls, and device synchronization [budget/lib/widgets/accountAndBackup.dart:1-1567](). It provides:

1. User profile information (email, auth state) [budget/lib/widgets/accountAndBackup.dart:158-160]()
2. Login/logout controls via `signInGoogle()` and `signOutGoogle()`
3. Backup creation and restoration buttons (`ImportDB`, `ExportDB`) [budget/lib/widgets/importDB.dart:107-122](), [budget/lib/widgets/exportDB.dart:47-64]()
4. Device sync management (`backupSync`, `syncEveryChange`) [budget/lib/struct/defaultPreferences.dart:20-21]()

Sources:
- [budget/lib/widgets/accountAndBackup.dart:64-204]()
- [budget/lib/widgets/importDB.dart:107-122]()
- [budget/lib/widgets/exportDB.dart:47-64]()

### Navigation Integration

Account and sync functionality is integrated into the app's navigation system through:

1. **Google Account Login Button**: Present in settings and account panels.
2. **Sync Button**: Accessible for triggering cloud synchronization state updates.
3. **Settings Integration**: Accessible via `MoreActionsPage` in `settingsPage.dart` [budget/lib/pages/settingsPage.dart:68-125]().

Sources:
- [budget/lib/pages/settingsPage.dart:68-125]()
- [budget/lib/widgets/accountAndBackup.dart:629-763]()

## Settings Configuration

The account and sync system uses several configurable settings stored in preferences defaults:

| Setting | Default | Description |
|---------|---------|-------------|
| `backupLimit` | 20 | Maximum number of backups to keep [budget/lib/struct/defaultPreferences.dart:19]() |
| `backupSync` | true | Enable/disable cloud synchronization [budget/lib/struct/defaultPreferences.dart:20]() |
| `syncEveryChange` | kIsWeb | Sync immediately on every database write [budget/lib/struct/defaultPreferences.dart:21]() |
| `devicesHaveBeenSynced` | 1 | Count of synced devices [budget/lib/struct/defaultPreferences.dart:22]() |
| `autoBackups` | true | Enable/disable automatic backups [budget/lib/struct/defaultPreferences.dart:133]() |
| `autoBackupsFrequency` | 3 | Days between automatic backups [budget/lib/struct/defaultPreferences.dart:134]() |
| `hasSignedIn` | false | Whether user has signed in before [budget/lib/struct/defaultPreferences.dart:135]() |
| `lastBackup` | yesterday | Timestamp of last backup [budget/lib/struct/defaultPreferences.dart:136]() |
| `currentUserEmail` | "" | Current user's email address [budget/lib/struct/defaultPreferences.dart:158]() |

Sources:
- [budget/lib/struct/defaultPreferences.dart:18-23]()
- [budget/lib/struct/defaultPreferences.dart:133-136]()
- [budget/lib/struct/defaultPreferences.dart:158]()

## Platform-Specific Considerations

The account and sync system adapts its behavior and UI based on the target platform:

### Web Platform
- Silent sign-in behaves differently due to browser storage and Google Identity Services security policies [budget/lib/widgets/accountAndBackup.dart:143-152]().
- Defaults to `syncEveryChange: true` to ensure rapid persistence across web sessions [budget/lib/struct/defaultPreferences.dart:21]().

### iOS Platform
- Configures explicit `clientId` parameters from `DefaultFirebaseOptions.currentPlatform.iosClientId` during Google Sign-In initialization [budget/lib/widgets/accountAndBackup.dart:132-135]().

### Android Platform
- Standard Google Sign-In flow using standard OAuth scopes and config files placed under `android/app` [budget/lib/widgets/accountAndBackup.dart:63-66, 136]().

Sources:
- [budget/lib/widgets/accountAndBackup.dart:63-66]()
- [budget/lib/widgets/accountAndBackup.dart:132-152]()
- [budget/lib/struct/defaultPreferences.dart:21]()

---

# Page: Appearance & Behavior Settings

# Appearance & Behavior Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [budget/lib/colors.dart](budget/lib/colors.dart)
- [budget/lib/pages/debugPage.dart](budget/lib/pages/debugPage.dart)
- [budget/lib/pages/settingsPage.dart](budget/lib/pages/settingsPage.dart)
- [budget/lib/struct/defaultPreferences.dart](budget/lib/struct/defaultPreferences.dart)
- [budget/lib/widgets/accountAndBackup.dart](budget/lib/widgets/accountAndBackup.dart)
- [budget/lib/widgets/framework/pageFramework.dart](budget/lib/widgets/framework/pageFramework.dart)
- [budget/lib/widgets/navigationFramework.dart](budget/lib/widgets/navigationFramework.dart)
- [budget/lib/widgets/navigationSidebar.dart](budget/lib/widgets/navigationSidebar.dart)
- [budget/lib/widgets/notificationsSettings.dart](budget/lib/widgets/notificationsSettings.dart)

</details>



This page covers the technical implementation of Cashew's appearance customization, theming engines (including Material You and custom color extensions), number and date formatting, notification scheduling, biometric authentication, and the diagnostic debug page. These configurations control the visual presentation and interactive constraints of the application.

For cloud synchronization and account-related preferences, refer to [Account & Sync Settings](#8.1).

---

## Theme Architecture & Material You

The application's theming system revolves around dynamic color generation, dark/light modes, and custom Flutter `ThemeExtension` implementations. Default values are instantiated in `getDefaultPreferences()` [budget/lib/struct/defaultPreferences.dart:16-183](), and runtime colors are computed via `getAppColors()` in `colors.dart` [budget/lib/colors.dart:17-121]().

### Color Resolution Pipeline

```mermaid
flowchart TD
    subgraph "Code Entity Space"
        DS["getDefaultPreferences()"] --> AS["appStateSettings Map"]
        AS --> GA["getAppColors(brightness, themeData, accentColor)"]
        GA --> AC["AppColors ThemeExtension"]
        AC --> GC["getColor(context, colorName)"]
    end
    
    subgraph "Natural Language Space"
        Sub1["Initialize Default Settings"] --> Sub2["Retrieve Active Theme Flags"]
        Sub2 --> Sub3["Compute Dynamic Pastel / Accent Tints"]
        Sub3 --> Sub4["Inject into Material ThemeExtension"]
    end

    DS -.-> Sub1
    AS -.-> Sub2
    GA -.-> Sub3
    AC -.-> Sub4
```
**Sources:** `[budget/lib/struct/defaultPreferences.dart:16-35]()`, `[budget/lib/colors.dart:12-121]()`

The `AppColors` class extends `ThemeExtension<AppColors>` [budget/lib/colors.dart:142](), supplying semantic keys such as `"incomeAmount"`, `"expenseAmount"`, `"lightDarkAccent"`, and `"standardContainerColor"` [budget/lib/colors.dart:46-120](). When Material You is enabled (`appStateSettings["materialYou"] == true`), primary colors are derived from system palettes via `systemColorByDefault()` [budget/lib/struct/defaultPreferences.dart:33]().

**Sources:** `[budget/lib/colors.dart:12-168]()`, `[budget/lib/struct/defaultPreferences.dart:24-35]()`

---

## Number, Date & Time Formatting

Cashew standardizes numerical inputs, currency symbol positions, and temporal representations across localized environments. Formatting preferences are stored globally in `appStateSettings`.

- **Time Format**: Controlled via `appStateSettings["use24HourFormat"]`, supporting `"system"`, `"12-hour"`, and `"24-hour"` modes [budget/lib/struct/defaultPreferences.dart:25]().
- **Number Animations**: Controlled by `appStateSettings["numberCountUpAnimation"]`, enabling count-up transitions on financial totals [budget/lib/struct/defaultPreferences.dart:26]().
- **Keyboard & Delimiters**: Configured through specific preference keys that govern decimal separators and thousands delimiters.

```mermaid
flowchart TD
    subgraph "Code Entity Space"
        Pref["appStateSettings"] --> TimeFormat["use24HourFormat"]
        Pref --> NumAnim["numberCountUpAnimation"]
        Pref --> Font["font ('Avenir')"]
        TimeFormat --> UI["Widget Render Tree"]
        NumAnim --> UI
        Font --> UI
    end
```
**Sources:** `[budget/lib/struct/defaultPreferences.dart:25-27]()`, `[budget/lib/struct/defaultPreferences.dart:174]()`

---

## Notifications Settings

Daily reminders and notification rules are implemented in `DailyNotificationsSettings` and managed through `flutter_local_notifications` [budget/lib/widgets/notificationsSettings.dart:36-546](). 

### Notification Schedule Flow

```mermaid
flowchart TD
    subgraph "Code Entity Space"
        DNS["DailyNotificationsSettings"] --> Switched["onSwitched(value)"]
        Switched -->|True| Init["initializeNotificationsPlatform()"]
        Init --> Set["setDailyNotifications(context)"]
        Switched -->|False| Cancel["cancelDailyNotification()"]
        DNS --> Picker["showCustomTimePicker()"]
        Picker --> Upd["updateSettings('notificationHour', hour)"]
    end
```
**Sources:** `[budget/lib/widgets/notificationsSettings.dart:67-160]()`

Users can select between distinct `ReminderNotificationType` enums:
1. `IfAppNotOpened`: Triggers only if the app has remained unopened during the day.
2. `DayFromOpen`: Triggers one full day after the last session.
3. `Everyday`: Unconditional daily reminder.

**Sources:** `[budget/lib/widgets/notificationsSettings.dart:30-34]()`, `[budget/lib/widgets/notificationsSettings.dart:55-125]()`

---

## Biometrics & Authentication

Application launch security is governed by the `requireAuth` flag (`appStateSettings["requireAuth"]`) [budget/lib/struct/defaultPreferences.dart:160]() and initialized using biometric packages (`initializeBiometrics.dart`) [budget/lib/pages/settingsPage.dart:46](). When enabled, biometric authentication checks execute immediately upon application cold-start or restoration from background states.

```mermaid
flowchart TD
    subgraph "Authentication Pipeline"
        Start["App Launch / Resume"] --> Check{"requireAuth == true?"}
        Check -->|Yes| Prompt["Execute Local Authentication"]
        Prompt --> Success{"Auth Success?"}
        Success -->|Yes| App["Load Main Navigation Framework"]
        Success -->|No| Prompt
        Check -->|No| App
    end
```
**Sources:** `[budget/lib/struct/defaultPreferences.dart:160](). [budget/lib/pages/settingsPage.dart:46]()`

---

## Debug Page & Logging

The `DebugPage` widget [budget/lib/pages/debugPage.dart:33]() exposes internal feature flags, telemetry options, and overrides for developers and advanced users.

### Debug Flag Configuration

```mermaid
flowchart TD
    subgraph "Code Entity Space"
        DP["DebugPage"] --> Sc1["SettingsContainerSwitch: Show Cumulative Spending"]
        DP --> Sc2["SettingsContainerSwitch: Hide Zero Transactions"]
        DP --> Sc3["SettingsContainerSwitch: Large Transaction Entry"]
        Sc1 --> US["updateSettings(key, value, pagesNeedingRefresh)"]
        Sc2 --> US
        Sc3 --> US
    end
```
**Sources:** `[budget/lib/pages/debugPage.dart:33-161]()`

Key debugging toggles include:
- `showCumulativeSpending`: Alters line graph rendering structures [budget/lib/pages/debugPage.dart:68]()
- `removeZeroTransactionEntries`: Omits zero-sum transaction blocks [budget/lib/pages/debugPage.dart:84]()
- `nonCompactTransactions`: Expands list entry layout envelopes [budget/lib/pages/debugPage.dart:141]()
- `logging`: Enters runtime diagnostic logging views (`LogPage`) [budget/lib/pages/debugPage.dart:51]()

**Sources:** `[budget/lib/pages/debugPage.dart:67-161]()`

---

## Settings Persistence & State Flow

All appearance and behavior preferences are read and modified dynamically via the `updateSettings` function, which serializes alterations to underlying storage and dispatches change events across registered controllers.

```mermaid
sequenceDiagram
    participant UI as "SettingsContainerSwitch / Dropdown"
    participant US as "updateSettings()"
    participant AS as "appStateSettings"
    participant PF as "PageFramework / Widgets"

    UI->>US: updateSettings(key, value, pagesNeedingRefresh)
    US->>AS: Mutate in-memory map
    US->>PF: Trigger setStateAllPageFrameworks() or targeted refresh
    PF->>UI: Rebuild component tree with updated style
```
**Sources:** `[budget/lib/pages/settingsPage.dart]()`, `[budget/lib/struct/defaultPreferences.dart:15-183]()`

---

# Page: Data Import & Export

# Data Import & Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [budget/lib/pages/homePage/homePageHeatmap.dart](budget/lib/pages/homePage/homePageHeatmap.dart)
- [budget/lib/pages/homePage/homePageLineGraph.dart](budget/lib/pages/homePage/homePageLineGraph.dart)
- [budget/lib/widgets/exportCSV.dart](budget/lib/widgets/exportCSV.dart)
- [budget/lib/widgets/exportDB.dart](budget/lib/widgets/exportDB.dart)
- [budget/lib/widgets/framework/popupFramework.dart](budget/lib/widgets/framework/popupFramework.dart)
- [budget/lib/widgets/importCSV.dart](budget/lib/widgets/importCSV.dart)
- [budget/lib/widgets/importDB.dart](budget/lib/widgets/importDB.dart)
- [budget/lib/widgets/statusBox.dart](budget/lib/widgets/statusBox.dart)

</details>



This page details the implementation of data import and export mechanisms in the Cashew budget application. It covers CSV import processes with column mapping, Google Sheets integration, structured CSV data export, and raw SQLite/SQL database file import/export utilities.

---

## 1. CSV Import & Column Mapping

The CSV import flow is managed by `ImportCSV` widget (`[budget/lib/widgets/importCSV.dart:35-40]()`), which guides users through file selection, character set detection, automatic column header matching, and data ingestion.

### Implementation Details & Data Flow
1. **File Picking & Encoding Detection:**  
   The function `_getCSVStringFromBackupFile()` (`[budget/lib/widgets/importCSV.dart:54-102]`) triggers `FilePicker.platform.pickFiles()` allowing `.csv` extensions. On web platforms, it decodes bytes directly via `utf8.decode()`. On native platforms, it reads raw bytes and automatically detects character sets using `CharsetDetector.autoDecode()` from the `flutter_charset_detector` package.
2. **Parsing & Row Normalization:**  
   `_assignColumns()` (`[budget/lib/widgets/importCSV.dart:104-189]()`) converts the raw string into a list of lists using `CsvToListConverter()` from the `csv` package. It calculates max columns, pads uneven rows with empty strings, and filters out completely empty lines.
3. **Column Assignment & Mapping:**  
   Headers are analyzed to map input columns to required and optional transaction fields: `date`, `amount`, `category`, `title` (`name`), `note`, and `wallet` (`account`).

```mermaid
graph TD
    A["FilePicker.platform.pickFiles"] --> B{"kIsWeb?"}
    B -- Yes --> C["utf8.decode(fileBytes)"]
    B -- No --> D["CharsetDetector.autoDecode(fileBytes)"]
    C --> E["CsvToListConverter().convert()"]
    D --> E
    E --> F["_assignColumns()"]
    F --> G["Header Matching & Column Mapping"]
    G --> H["User Validation & Database Insertion"]

    subclassDef code fill:#f5f5f5,stroke:#333,stroke-width:1px;
    class A,B,C,D,E,F,G,H code;
```
*Sources: `[budget/lib/widgets/importCSV.dart:54-189]()`*

---

## 2. Google Sheets Import

In addition to local CSV files, Cashew supports importing data structured for Google Sheets templates (`[budget/lib/widgets/importCSV.dart:105-137]()`). 

- **Template Compatibility:** The importer looks for specific template headers like `FormattedDate` alongside standard identifiers (`[budget/lib/widgets/importCSV.dart:136-141]()`).
- **Workflow:** Users can fetch sample templates via error dialog helpers (`[budget/lib/widgets/importCSV.dart:83-87]()`) or configure custom sheet ranges to sync transaction records directly into the active Drift database.

---

## 3. CSV Export

Transactions can be exported to a standardized CSV format via the `ExportCSV` widget and its popup logic (`[budget/lib/widgets/exportCSV.dart:74-190]()`).

### Data Export Flow
1. **Query Filtering:** Queries `database.getAllTransactionsWithCategoryWalletBudgetObjectiveSubCategory()` (`[budget/lib/widgets/exportCSV.dart:84-95]()`) applying wallet filters, paid-state flags (`tbl.paid.equals(true)`), and user-selected date ranges.
2. **Row Lookup Mapping:** Iterates through matched transactions, converting properties into localized key-value string maps using custom lookups for accounts, amounts, currencies, categories, subcategories, budgets, and objectives (`[budget/lib/widgets/exportCSV.dart:105-145]()`).
3. **Serialization & Saving:** Combines headers and row values via `ListToCsvConverter()` (`[budget/lib/widgets/exportCSV.dart:151]`), generates a sanitized timestamped file name (`[budget/lib/widgets/exportCSV.dart:153-173]()`), and invokes `saveFile()` (`[budget/lib/widgets/exportCSV.dart:26-33]()`).

```mermaid
graph LR
    A["ExportCSV.exportCSV"] --> B["Database Query with Filters"]
    B --> C["TransactionWithCategory List"]
    C --> D["Map Lookups & createRowOutput"]
    D --> E["ListToCsvConverter"]
    E --> F["cleanFileNameString"]
    F --> G["saveFile / saveCSV"]

    subclassDef code fill:#f5f5f5,stroke:#333,stroke-width:1px;
    class A,B,C,D,E,F,G code;
```
*Sources: `[budget/lib/widgets/exportCSV.dart:77-176]()`*

---

## 4. Raw Database File Import & Export

Cashew provides native backup utilities to export and import the underlying Drift/SQLite database file (`.sql` / `.sqlite`).

### Database Export (`ExportDB`)
- Implemented in `[budget/lib/widgets/exportDB.dart:11-45]()`.
- Backs up settings (`backupSettings()`) (`[budget/lib/widgets/exportDB.dart:17]()`).
- Retrieves the active database file stream via `getCurrentDBFileInfo()` (`[budget/lib/widgets/exportDB.dart:22]()`), buffers media streams into `dataStore` (`[budget/lib/widgets/exportDB.dart:24-27]()`), and triggers device file saving (`saveFile`) (`[budget/lib/widgets/exportDB.dart:29-36]()`).

### Database Import (`ImportDB`)
- Implemented in `[budget/lib/widgets/importDB.dart:15-55]()`.
- Prompts users with a data overwrite warning dialog (`importDB()`) (`[budget/lib/widgets/importDB.dart:57-75]()`).
- Cancels active background sync operations (`cancelAndPreventSyncOperation()`) (`[budget/lib/widgets/importDB.dart:41]()`).
- Overwrites the default database using `overwriteDefaultDB(fileBytes)` (`[budget/lib/widgets/importDB.dart:45,49]()`), resets system language, marks `databaseJustImported` in preferences (`[budget/lib/widgets/importDB.dart:51-53]()`), and triggers an application restart popup (`restartAppPopup()`) (`[budget/lib/widgets/importDB.dart:95-101]()`).

```mermaid
graph TD
    subfile["ImportDB / ExportDB UI Widgets"]
    subfile -->|Export Action| A["exportDB() in exportDB.dart"]
    A --> B["backupSettings()"]
    B --> C["getCurrentDBFileInfo() & mediaStream"]
    C --> D["saveFile() to .sql"]

    subfile -->|Import Action| E["importDB() in importDB.dart"]
    E --> F["Data Overwrite Warning Dialog"]
    F --> G["cancelAndPreventSyncOperation()"]
    G --> H["overwriteDefaultDB(fileBytes)"]
    H --> I["restartAppPopup()"]

    subclassDef code fill:#f5f5f5,stroke:#333,stroke-width:1px;
    class A,B,C,D,E,F,G,H,I,subfile code;
```
*Sources: `[budget/lib/widgets/importDB.dart:15-105]()`, `[budget/lib/widgets/exportDB.dart:11-45]()`*

---

# Page: Additional Features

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

# Page: Bill Splitter

# Bill Splitter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [budget/lib/pages/addObjectivePage.dart](budget/lib/pages/addObjectivePage.dart)
- [budget/lib/pages/billSplitter.dart](budget/lib/pages/billSplitter.dart)
- [budget/lib/pages/editObjectivesPage.dart](budget/lib/pages/editObjectivesPage.dart)

</details>



## Purpose and Scope

The Bill Splitter is a utility in Cashew that allows users to divide expenses among multiple people with granular control. Users can add bill items, assign people to each item, and choose between even splitting and custom percentage allocations. The feature includes visualization of each person's share and integrates with Cashew's transaction system to generate loan records from the split bills.

For tracking long-term lending/borrowing relationships rather than one-time bill splits, see the [Goals & Objectives](#9.3) feature.

Sources: [budget/lib/pages/billSplitter.dart:39-98]()

## Data Model

The Bill Splitter uses three primary data structures:

```mermaid
classDiagram
    class BillSplitterItem {
        String name
        double cost
        bool evenSplit
        List~SplitPerson~ userAmounts
        toJson()
        fromJson()
    }
    
    class SplitPerson {
        String name
        double? percent
        toJson()
        fromJson()
    }
    
    class SplitPersonSummary {
        SplitPerson splitPerson
        List~BillSplitterItem~ billSplitterItems
        double total
    }
    
    BillSplitterItem "1" *-- "many" SplitPerson : contains
    SplitPersonSummary "1" *-- "1" SplitPerson : contains
    SplitPersonSummary "1" *-- "many" BillSplitterItem : references
```

1. **`BillSplitterItem`**: Represents a single item in the bill with:
   - `name`: Description of the item
   - `cost`: Basic cost of the item
   - `evenSplit`: Flag indicating whether to split evenly (`true`) or use custom percentages (`false`)
   - `userAmounts`: List of `SplitPerson` objects representing who shares this item

2. **`SplitPerson`**: Represents a person involved in the bill with:
   - `name`: Name of the person
   - `percent`: Optional percentage for custom splits (`null` if using even split)

3. **`SplitPersonSummary`**: Used in the summary view to aggregate what each person owes

Sources: [budget/lib/pages/billSplitter.dart:39-98](), [budget/lib/pages/billSplitter.dart:1286-1295]()

## System Architecture

```mermaid
flowchart TD
    subgraph "User Interface Space"
        BS["BillSplitter"]
        ABIP["AddBillItemPage"]
        PP["PeoplePage"]
        SP["SummaryPage"]
        BSIE["BillSplitterItemEntry"]
        SPRE["SummaryPersonRowEntry"]
    end
    
    subgraph "Data Management & Storage Space"
        BSIM["billSplitterAddItem /
              billSplitterUpdateItem /
              billSplitterDeleteItem"]
        BSPM["billSplitterAddPerson /
              billSplitterDeletePerson"]
        GBSIL["getBillSplitterItemList"]
        GBSPL["getBillSplitterPersonList"]
        RBSIL["resetBillSplitterItemList"]
        GMA["getMultiplierAmount /
             saveMultiplierAmount"]
        SPref["SharedPreferences"]
    end
    
    subgraph "Integration Space"
        GLTFBS["generateLoanTransactionsFromBillSummary"]
        DB["Database"]
        LO["Objective (Loan Type)"]
    end
    
    BS --> ABIP
    BS --> PP
    BS --> SP
    BS --> BSIE
    SP --> SPRE
    
    ABIP --> BSIM
    PP --> BSPM
    
    BS --> GBSIL
    BS --> GBSPL
    BS --> RBSIL
    BS --> GMA
    
    BSIM --> SPref
    BSPM --> SPref
    GBSIL --> SPref
    GBSPL --> SPref
    RBSIL --> SPref
    GMA --> SPref
    
    GBSPL -.-> LO: "Import people from"
    
    SP --> GLTFBS
    GLTFBS --> DB
    GLTFBS -.-> LO: "Associate with"
```

The Bill Splitter consists of four main UI components that interact with data management functions. All bill data is persisted in `SharedPreferences`, while transaction generation integrates with the main database and loan objectives.

Sources: [budget/lib/pages/billSplitter.dart:100-440](), [budget/lib/pages/billSplitter.dart:443-551](), [budget/lib/pages/billSplitter.dart:1398-1578]()

## UI Components

### Main Bill Splitter Page

The main page (`BillSplitter` stateful widget) displays:
- Total bill amount and amount accounted for
- Three action buttons: Clear Bill, Manage People, and Summary
- List of all bill items with visualizations of how they're split

Each bill item displays its name, total cost, and a breakdown of each person's share with a visual progress bar indicating the percentage of the item they're responsible for.

Key implementation:
- The total calculation is handled in `_BillSplitterState` 
- Item rendering is done by the `BillSplitterItemEntry` widget

Sources: [budget/lib/pages/billSplitter.dart:100-440](), [budget/lib/pages/billSplitter.dart:554-814]()

### Add/Edit Bill Item

The `AddBillItemPage` allows adding or editing bill items with:
- Item name input
- Cost input
- Multiplier adjustment (shared across all items)
- Even split toggle
- Person selection with checkboxes
- Custom percentage assignment (when not using even split)

For custom percentage splits, users can tap on each person's percentage to adjust it. The UI provides visual feedback if percentages don't add up to 100%.

Sources: [budget/lib/pages/billSplitter.dart:816-1173]()

### People Management

The `PeoplePage` provides:
- List of all people available for bill splitting
- Add button for creating new people
- Delete functionality for removing people

People are stored in `SharedPreferences` and can be imported from loan objectives if the long-term difference loan feature is enabled and no people exist yet.

Sources: [budget/lib/pages/billSplitter.dart:1215-1284](), [budget/lib/pages/billSplitter.dart:1185-1213]()

### Summary View

The `SummaryPage` shows:
- Total amount owed by each person
- Expandable breakdown of each person's share for individual items
- Button to generate loan transactions

The summary aggregates all items and calculates the total each person owes, providing a comprehensive overview for settling the bill.

Sources: [budget/lib/pages/billSplitter.dart:1286-1396](), [budget/lib/pages/billSplitter.dart:1580-1790]()

## Splitting Logic

The Bill Splitter supports two splitting methods:

1. **Even Split**: When `evenSplit` is `true`, the cost of an item is divided equally among all selected people:
   ```
   amountPerPerson = itemCost × multiplier / numberOfPeople
   ```

2. **Custom Percentage Split**: When `evenSplit` is `false`, each person is assigned a specific percentage of the item's cost:
   ```
   amountPerPerson = itemCost × multiplier × (personPercent / 100)
   ```

A global multiplier affects all calculations and is useful for adding tax, tip, or making currency adjustments.

Color coding in the UI indicates the status of allocations:
- Green: Allocations match the total cost
- Red: Allocations are less than the total cost
- Orange: Allocations exceed the total cost

Sources: [budget/lib/pages/billSplitter.dart:270-291](), [budget/lib/pages/billSplitter.dart:584-588](), [budget/lib/pages/billSplitter.dart:711-719]()

## Data Persistence

Bill Splitter data is stored in `SharedPreferences`:

| Key | Type | Purpose |
|-----|------|---------|
| `billSplitterPersonList` | JSON string | Stores all people |
| `billSplitterItemList` | JSON string | Stores all bill items |
| `billSplitterMultiplierAmount` | double | Stores global multiplier |

Data management functions handle adding, deleting, updating, and clearing items/people, alongside fetching/saving the multiplier via `SharedPreferences`. JSON serialization converts between custom objects and storage format.

Sources: [budget/lib/pages/billSplitter.dart:443-551]()

## Transaction Generation

```mermaid
flowchart TD
    A["User taps 'Generate Loan Transactions'"] --> B["Select who you are (the payer)"]
    B --> C["Enter bill name"]
    C --> D["Select transaction category"]
    D --> E["System generates transactions"]
    E --> F["database.createOrUpdateTransaction"]
    
    subgraph "For each person in bill"
        E --> G["Calculate total owed"]
        G --> H["Generate detailed note text"]
        H --> I["Create transaction record"]
        I --> J["Link to loan objective if applicable"]
    end
```

The transaction generation process is implemented via helper functions like `generateLoanTransactionsFromBillSummary`:

1. User selects who they are in the bill (the payer)
2. Provides a bill name
3. Selects a transaction category
4. System creates transactions for each person's share:
   - Negative amount transactions for what others owe to the payer
   - Linked to loan objectives if using difference loans
   - Detailed notes showing item-by-item breakdown
   - Transaction date set to the current time with a slight offset to preserve list sorting order

Sources: [budget/lib/pages/billSplitter.dart:1398-1578]()

## Integration with Loans

The Bill Splitter integrates with Cashew's loan system in two key ways:

1. **People Import**: When no people exist in the bill splitter and the long-term loans feature is enabled, people are automatically imported from difference loan objectives using `database.getAllObjectives()`.

2. **Transaction Association**: When generating transactions, the system checks if a difference loan exists for each person using `database.getPersonsLongTermDifferenceLoanInstance()` and links the transaction to that loan via `objectiveLoanFk`.

Sources: [budget/lib/pages/billSplitter.dart:477-487](), [budget/lib/pages/billSplitter.dart:1537-1540](), [budget/lib/pages/billSplitter.dart:1560]()

## Implementation Details

### Key Classes and Methods

| Class/Method | Purpose |
|--------------|---------|
| `BillSplitter` | Main UI container widget for the bill splitter |
| `BillSplitterItem` | Data model for bill items |
| `SplitPerson` | Data model for people in the bill |
| `AddBillItemPage` | UI for adding/editing bill items |
| `PeoplePage` | UI for managing people |
| `SummaryPage` | UI for viewing the bill summary |
| `BillSplitterItemEntry` | Widget for rendering individual bill items |
| `SummaryPersonRowEntry` | Widget for rendering person summary rows |
| `billSplitterAddPerson` / `billSplitterDeletePerson` | Manage people list storage |
| `billSplitterAddItem` / `billSplitterDeleteItem` / `billSplitterUpdateItem` | Manage bill items storage |
| `getBillSplitterPersonList` / `getBillSplitterItemList` | Retrieve data from storage |
| `generateLoanTransactionsFromBillSummary` | Create transactions from bill summary |

Sources: [budget/lib/pages/billSplitter.dart:39-98](), [budget/lib/pages/billSplitter.dart:100-440](), [budget/lib/pages/billSplitter.dart:554-814](), [budget/lib/pages/billSplitter.dart:1580-1790](), [budget/lib/pages/billSplitter.dart:443-551](), [budget/lib/pages/billSplitter.dart:1398-1578]()

## Limitations

1. **Storage Limitations**
   - Bill data is stored in `SharedPreferences`, not the main SQLite database.
   - Bill data is not synced across devices automatically.
   - Clearing a bill permanently deletes all items with no undo option.

2. **Integration Constraints**
   - Transactions generated from bills cannot be automatically updated if partial payments are made subsequently.
   - Manual adjustments to loan records are needed for ongoing debt tracking.

Sources: [budget/lib/pages/billSplitter.dart:538-541]()

---

# Page: Premium Features

# Premium Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [budget/lib/pages/premiumPage.dart](budget/lib/pages/premiumPage.dart)
- [budget/lib/widgets/ratingPopup.dart](budget/lib/widgets/ratingPopup.dart)
- [budget/lib/widgets/saveBottomButton.dart](budget/lib/widgets/saveBottomButton.dart)

</details>



This document details the premium subscription system in Cashew, including the implementation of in-app purchases via `in_app_purchase`, premium feature enforcement, and subscription management (`budget/lib/pages/premiumPage.dart:27-43`). It explains how the app restricts certain advanced features to premium subscribers and handles the purchase, restoration, and free-tier access flows.

## Premium Features Overview

Cashew implements a freemium model where core financial tracking is available to all users, while advanced analytical and organization features require a premium subscription (`budget/lib/pages/premiumPage.dart:112-152`). 

The premium subsystem integrates UI components, state persistence in settings, and platform store listeners:

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        A1["StoreInitialization"]
        A2["PurchaseEventListener"]
        A3["FeatureGatekeeper"]
    end

    subgraph "CodeEntitySpace"
        B1["initializeStoreAndPurchases()"]
        B2["listenToPurchaseUpdated()"]
        B3["hidePremiumPopup()"]
        B4["appStateSettings"]
        B5["PremiumPage"]
    end

    A1 --> B1
    A2 --> B2
    A3 --> B3
    B1 --> B4
    B2 --> B4
    B3 --> B4
    B5 --> B1
```

Sources: [budget/lib/pages/premiumPage.dart:28-46](), [budget/lib/pages/premiumPage.dart:580-621](), [budget/lib/pages/premiumPage.dart:720-736]()

## Premium Feature Set

Cashew restricts several capabilities for free-tier users:

| Feature | Description | Implementation Check |
|---------|-------------|----------------------|
| Unlimited Budgets & Goals | Free users are restricted to a single budget/goal (`budget/lib/pages/premiumPage.dart:128`) | `premiumPopupBudgets()`, `premiumPopupObjectives()` |
| Past Budget Periods | Access to historical budget data (`budget/lib/pages/premiumPage.dart:138`) | `premiumPopupPastBudgets()` |
| Developer Support | Supporting ongoing app development (`budget/lib/pages/premiumPage.dart:117`) | N/A |

Sources: [budget/lib/pages/premiumPage.dart:112-152](), [budget/lib/pages/premiumPage.dart:737-776]()

## Subscription Tiers

Cashew configures three product types across platforms using `productIDs` (`budget/lib/pages/premiumPage.dart:33-43`):

```mermaid
graph TD
    subgraph "SubscriptionTypes"
        Monthly["MonthlySubscription"]
        Yearly["YearlySubscription"]
        Lifetime["LifetimePurchase"]
    end
    
    subgraph "CodeEntitySpace"
        AndroidMonthly["cashew.pro.monthly"]
        iOSMonthly["cashew.pro.monthly"]
        AndroidYearly["cashew.pro.yearly"]
        iOSYearly["cashew.pro.yearly"]
        AndroidLifetime["cashew.pro.lifetime"]
        iOSLifetime["cashew.pro.life"]
    end
    
    Monthly -->|"iOS"| iOSMonthly
    Monthly -->|"Android"| AndroidMonthly
    Yearly -->|"iOS"| iOSYearly
    Yearly -->|"Android"| AndroidYearly
    Lifetime -->|"iOS"| iOSLifetime
    Lifetime -->|"Android"| AndroidLifetime
```

Sources: [budget/lib/pages/premiumPage.dart:33-43]()

## In-App Purchase Implementation

The purchase system integrates with `in_app_purchase` (`budget/lib/pages/premiumPage.dart:27`). The app queries product details, manages the `storeProducts` map, and listens to the purchase stream (`budget/lib/pages/premiumPage.dart:31-32`).

```mermaid
sequenceDiagram
    participant App as "PremiumPage"
    participant IAP as "InAppPurchase.instance"
    participant Store as "AppStoreOrPlayStore"
    participant State as "appStateSettings"
    
    App->>IAP: "isAvailable()"
    IAP->>Store: "Check availability"
    Store-->>IAP: "Available status"
    IAP-->>App: "True/False"
    
    App->>IAP: "queryProductDetails(productIDs)"
    IAP->>Store: "Fetch products"
    Store-->>IAP: "ProductDetailsResponse"
    IAP-->>App: "Populate storeProducts"
    
    Note over App,State: User initiates purchase
    App->>IAP: "buyNonConsumable(productDetails)"
    IAP->>Store: "Prompt payment"
    Store-->>IAP: "PurchaseDetails stream event"
    IAP-->>App: "listenToPurchaseUpdated()"
    App->>State: "Store purchaseID"
    App->>IAP: "completePurchase(purchaseDetails)"
```

Sources: [budget/lib/pages/premiumPage.dart:580-672]()

## Premium Page UI Components

The `PremiumPage` widget constructs the purchase interface:
1. `PremiumPage` - Main container screen (`budget/lib/pages/premiumPage.dart:47`)
2. `CashewProBanner` - Header banner widget (`budget/lib/pages/premiumPage.dart:87`)
3. `SubscriptionFeature` - Row item detailing individual benefits (`budget/lib/pages/premiumPage.dart:112`)
4. `PremiumBackground` - Animated gradient background (`budget/lib/pages/premiumPage.dart:60`)

Sources: [budget/lib/pages/premiumPage.dart:47-312](), [budget/lib/pages/premiumPage.dart:1036-1092]()

## Feature Restriction Mechanisms

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        N1["AttemptRestrictedAction"]
        N2["EvaluateSubscriptionStatus"]
    end

    subgraph "CodeEntitySpace"
        C1["hidePremiumPopup()"]
        C2["premiumPopupPushRoute()"]
        C3["LockedFeature"]
        C4["FadeOutAndLockFeature"]
        C5["PremiumPage"]
    end

    N1 --> C1
    C1 -->|"Free User"| C2
    C2 --> C5
    C3 --> C1
    C4 --> C1
```

Utility functions enforce feature limits:
- `hidePremiumPopup()` - Evaluates whether the user has a valid purchase ID (`budget/lib/pages/premiumPage.dart:720`)
- `premiumPopupPushRoute()` - Pushes the `PremiumPage` when a limit is hit (`budget/lib/pages/premiumPage.dart:736`)
- `LockedFeature` and `FadeOutAndLockFeature` - UI wrappers that restrict interactivity for free users.

Sources: [budget/lib/pages/premiumPage.dart:720-813](), [budget/lib/pages/premiumPage.dart:1188-1318]()

## Purchase Management and Restoration

Users can restore or manage subscriptions via utility functions:
- `restorePurchases()` - Interfaces with `InAppPurchase.instance.restorePurchases()` (`budget/lib/pages/premiumPage.dart:674`)
- `openManageManagePurchase()` - Directs users to the platform subscription settings URL (`budget/lib/pages/premiumPage.dart:496`)

Sources: [budget/lib/pages/premiumPage.dart:479-574](), [budget/lib/pages/premiumPage.dart:674-715]()

## Free Access Mechanism

Cashew includes a developer message component (`FreePremiumMessage`) that grants temporary or free access after a countdown timer, balancing monetization with user accessibility (`budget/lib/pages/premiumPage.dart:315`).

Sources: [budget/lib/pages/premiumPage.dart:315-428]()

## Integration with App Settings

Premium state is tracked globally inside `appStateSettings["purchaseID"]`, alongside local counters like `appStateSettings["premiumPopupAddTransactionCount"]` to pace feature promotion dialogs (`budget/lib/pages/premiumPage.dart:586-587`).

Sources: [budget/lib/pages/premiumPage.dart:586-587](), [budget/lib/pages/premiumPage.dart:784-801]()

## Summary

The premium subsystem offers a maintainable bridge between platform billing APIs and local Flutter state using `in_app_purchase`, clean gating functions like `hidePremiumPopup()`, and modular UI components.

Sources: [budget/lib/pages/premiumPage.dart:27-1541]()

---

# Page: Goals & Objectives

# Goals & Objectives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [budget/lib/pages/homePage/homePageBudgets.dart](budget/lib/pages/homePage/homePageBudgets.dart)
- [budget/lib/pages/homePage/homePageObjectives.dart](budget/lib/pages/homePage/homePageObjectives.dart)
- [budget/lib/pages/homePage/homePageWalletList.dart](budget/lib/pages/homePage/homePageWalletList.dart)
- [budget/lib/pages/homePage/homePageWalletSwitcher.dart](budget/lib/pages/homePage/homePageWalletSwitcher.dart)
- [budget/lib/pages/objectivePage.dart](budget/lib/pages/objectivePage.dart)
- [budget/lib/pages/objectivesListPage.dart](budget/lib/pages/objectivesListPage.dart)

</details>



This section covers the technical implementation of savings goals and long-term loans (collectively represented as `Objectives`) in the Cashew codebase. It explains the database models, list views, individual objective pages, confetti celebrations upon completion, and how pinned goals are integrated into the home page.

---

## 1. Objectives Data Model & Database Queries

Goals and loans are stored using the `Objectives` Drift table (`budget/lib/database/tables.dart`), which captures target amounts, due dates, colors, icons, and whether an objective is pinned or archived.

- **Objective Table & Struct**: Defined in `budget/lib/database/tables.dart`.
- **Fetching Objectives**: `database.watchAllObjectives()` retrieves objectives based on their `ObjectiveType` (e.g., `ObjectiveType.goal` or `ObjectiveType.loan`), supporting optional search strings, income filters, and archiving rules (`budget/lib/pages/objectivesListPage.dart:130-137`()).
- **Pinned Objectives**: `database.getAllPinnedObjectives()` filters goals marked for quick access on dashboards (`budget/lib/pages/homePage/homePageObjectives.dart:38-43`()).
- **Loan Calculations**: Helper functions like `getIsDifferenceOnlyLoan` and `getDifferenceOfLoan` handle specialized long-term loan mathematics (`budget/lib/pages/objectivesListPage.dart:28-41`()).

```mermaid
graph TD
    DB[(Drift SQLite DB)] -->|watchAllObjectives| OLP[ObjectivesListPage]
    DB -->|getAllPinnedObjectives| HPO[HomePageObjectives]
    OLP -->|ObjectiveType.goal| OP[ObjectivePage]
    HPO -->|Pinned Objectives| OC[ObjectiveContainer]

    classDef default stroke:#000,fill:none;
```
*Sources: `budget/lib/database/tables.dart`, `budget/lib/pages/objectivesListPage.dart`, `budget/lib/pages/homePage/homePageObjectives.dart`*

---

## 2. Objectives List View (`ObjectivesListPage`)

The main goals page (`ObjectivesListPage`) lists user-created savings objectives and provides options for managing or editing them in bulk.

- **List Framework**: Uses a `PageFramework` with drag-down-to-dismiss enabled and a title of `"goals".tr()` (`budget/lib/pages/objectivesListPage.dart:61-64`()).
- **Actions & Navigation**: Includes top app bar icons to edit existing goals via `EditObjectivesPage` or add new ones via `AddObjectivePage` (`budget/lib/pages/objectivesListPage.dart:67-101`()).
- **Demo Data Fallbacks**: If no objectives exist, `ObjectiveList` generates placeholders (`example-goals-1` and `example-goals-2`) to guide new users (`budget/lib/pages/objectivesListPage.dart:142-176`()).

```mermaid
graph TD
    A[User Navigates to Goals] --> B[ObjectivesListPage]
    B --> C{Stream has data?}
    C -- Yes --> D[Display ObjectiveList Items]
    C -- No --> E[Display Demo Objectives & Add Button]
    D --> F[Tap Objective Entry]
    F --> G[ObjectivePage]

    classDef default stroke:#000,fill:none;
```
*Sources: `budget/lib/pages/objectivesListPage.dart`*

---

## 3. Individual Objective Detail Page (`ObjectivePage`)

When a user taps an objective container, the app pushes `ObjectivePage`, passing the unique identifier `objectivePk`.

- **Stream Subscription**: Listens to `database.getObjective(objectivePk)` to reactively update metadata (`budget/lib/pages/objectivePage.dart:46-47`()).
- **Dynamic Theming**: Automatically wraps page content in a `CustomColorTheme` using the objective's configured hex color (`budget/lib/pages/objectivePage.dart:51-56`()).
- **Confetti & Celebrations**: Utilizes a `ConfettiController` and a listener to trigger animations when savings goals are successfully attained (`budget/lib/pages/objectivePage.dart:76-111`()).
- **Icon Customization**: Allows users to select custom category icons or emojis through `openBottomSheet` and `SelectCategoryImage` (`budget/lib/pages/objectivePage.dart:113-147`()).
- **Transaction Totals**: Integrates transaction lists filtered specifically for the objective using `database.getTotalCountOfTransactionsInObjective()` (`budget/lib/pages/objectivePage.dart:151-155`()).

```mermaid
graph TD
    OP[ObjectivePage] -->|StreamBuilder| DB[(Database getObjective)]
    DB -->|Snapshot Data| OCP[_ObjectivePageContent]
    OCP -->|ConfettiController| CC[Confetti Animation]
    OCP -->|StreamBuilder| TT[Transaction Count & Entries]
    OCP -->|openBottomSheet| SIC[SelectCategoryImage Widget]

    classDef default stroke:#000,fill:none;
```
*Sources: `budget/lib/pages/objectivePage.dart`*

---

## 4. Home Page Integration (`HomePageObjectives`)

Pinned objectives are displayed on the application home dashboard via `HomePageObjectives` (`budget/lib/pages/homePage/homePageObjectives.dart:22`).

- **Pinned State Streaming**: Subscribes to `database.getAllPinnedObjectives(objectiveType: widget.objectiveType)` (`budget/lib/pages/homePage/homePageObjectives.dart:38-43`()).
- **Empty State Actions**: If no objectives are pinned, renders an `AddButton` that opens `EditHomePagePinnedGoalsPopup` (`budget/lib/pages/homePage/homePageObjectives.dart:47-57`()).
- **Horizontal Carousels**: Maps valid unarchived objectives into horizontal `ObjectiveContainer` items inside a scrollable layout for full screen viewports (`budget/lib/pages/homePage/homePageObjectives.dart:78-159`()).

```mermaid
graph TD
    HPO[HomePageObjectives] -->|StreamBuilder| DB[(getAllPinnedObjectives)]
    DB -->|Empty List| AB[AddButton Widget]
    DB -->|Populated List| OC[ObjectiveContainer List]
    AB -->|Tap| POP[EditHomePagePinnedGoalsPopup]
    OC -->|Horizontal Scroll| HPS[Full Screen ListView / Carousel]

    classDef default stroke:#000,fill:none;
```
*Sources: `budget/lib/pages/homePage/homePageObjectives.dart`*

---

# Page: Automation: Email Scanning & Activity Log

# Automation: Email Scanning & Activity Log

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [budget/lib/pages/activityPage.dart](budget/lib/pages/activityPage.dart)
- [budget/lib/pages/addEmailTemplate.dart](budget/lib/pages/addEmailTemplate.dart)
- [budget/lib/pages/autoTransactionsPageEmail.dart](budget/lib/pages/autoTransactionsPageEmail.dart)
- [budget/lib/pages/notificationsPage.dart](budget/lib/pages/notificationsPage.dart)
- [budget/lib/widgets/periodCyclePicker.dart](budget/lib/widgets/periodCyclePicker.dart)

</details>



## Purpose and Scope

This document provides technical documentation for Cashew's automation and auditing features under Section 9.4. This encompasses the automatic transaction scanning system (monitoring device notifications and emails via `ScannerTemplate`), the interactive email template creation workflow, the system notification settings interface (`NotificationsPage`), and the transaction activity/audit log (`ActivityPage`) which handles recently deleted transactions and restoration workflows.

---

## 1. Automatic Transaction Scanning & Notification Integration

Cashew supports intercepting system notifications (typically from banking or payment apps on Android) to automatically parse transaction details and queue them for creation. 

The notification listening pipeline is initialized at application startup through `InitializeNotificationService` [budget/lib/pages/autoTransactionsPageEmail.dart:66-89] if platform checks confirm Android execution and the `"notificationScanning"` setting is enabled [budget/lib/pages/autoTransactionsPageEmail.dart:38-41].

```mermaid
graph TD
  A["System Notification Event"] --> B["NotificationListenerService.notificationsStream"]
  B --> C["on(ServiceNotificationEvent event)<br>budget/lib/pages/autoTransactionsPageEmail.dart:59"]
  C --> D["getNotificationMessage(event)<br>budget/lib/pages/autoTransactionsPageEmail.dart:160"]
  D --> E["queueTransactionFromMessage(messageString)<br>budget/lib/pages/autoTransactionsPageEmail.dart:91"]
  E --> F["AddTransactionPage<br>budget/lib/pages/addTransactionPage.dart"]

  style A fill:none,stroke:#000,stroke-width:2px
  style B fill:none,stroke:#000,stroke-width:2px
  style C fill:none,stroke:#000,stroke-width:2px
  style D fill:none,stroke:#000,stroke-width:2px
  style E fill:none,stroke:#000,stroke-width:2px
  style F fill:none,stroke:#000,stroke-width:2px
```

### Key Functions and Classes

- `initNotificationScanning()`: Validates permissions via `requestReadNotificationPermission()` and binds to `NotificationListenerService.notificationsStream` [budget/lib/pages/autoTransactionsPageEmail.dart:38-49].
- `onNotification(ServiceNotificationEvent event)`: Receives incoming events, formats the message string, maintains a rolling cache of up to 50 `recentCapturedNotifications`, and triggers `queueTransactionFromMessage()` [budget/lib/pages/autoTransactionsPageEmail.dart:59-64].
- `InitializeNotificationService`: A wrapper stateful widget that schedules `initNotificationScanning()` upon mounting [budget/lib/pages/autoTransactionsPageEmail.dart:66-89].

Sources: `budget/lib/pages/autoTransactionsPageEmail.dart:35-89`

---

## 2. Template-Based Parsing & `ScannerTemplate`

When a message is captured, `queueTransactionFromMessage()` queries all stored `ScannerTemplate` entities from the Drift database via `database.getAllScannerTemplates()` [budget/lib/pages/autoTransactionsPageEmail.dart:95-96].

```mermaid
graph TD
  A["queueTransactionFromMessage(messageString)<br>budget/lib/pages/autoTransactionsPageEmail.dart:91"] --> B["database.getAllScannerTemplates()<br>budget/lib/database/tables.dart"]
  B --> C{"Contains match?"}
  C -- "Yes" --> D["getTransactionTitleFromEmail()<br>getTransactionAmountFromEmail()"]
  D --> E["database.getSimilarAssociatedTitles()<br>budget/lib/database/tables.dart"]
  E --> F{"Category found?"}
  F -- "Yes" --> G["Use Associated Category"]
  F -- "No" --> H["Use template.defaultCategoryFk"]
  G --> I["pushRoute() -> AddTransactionPage<br>budget/lib/pages/addTransactionPage.dart"]
  H --> I

  style A fill:none,stroke:#000,stroke-width:2px
  style B fill:none,stroke:#000,stroke-width:2px
  style C fill:none,stroke:#000,stroke-width:2px
  style D fill:none,stroke:#000,stroke-width:2px
  style E fill:none,stroke:#000,stroke-width:2px
  style F fill:none,stroke:#000,stroke-width:2px
  style G fill:none,stroke:#000,stroke-width:2px
  style H fill:none,stroke:#000,stroke-width:2px
  style I fill:none,stroke:#000,stroke-width:2px
```

### Parsing & Matching Logic
1. **Substring Matching**: Iterates over templates to check if `messageString.contains(scannerTemplate.contains)` matches [budget/lib/pages/autoTransactionsPageEmail.dart:99-100].
2. **Extraction**: Extracts transaction titles and amounts using substring boundaries defined in the template (`titleTransactionBefore`, `titleTransactionAfter`, `amountTransactionBefore`, `amountTransactionAfter`) [budget/lib/pages/autoTransactionsPageEmail.dart:102-109].
3. **Category Resolution**: Queries `database.getSimilarAssociatedTitles()` to infer categories from previous transaction titles, falling back to `template.defaultCategoryFk` [budget/lib/pages/autoTransactionsPageEmail.dart:122-129].
4. **Action Routing**: Depending on `willPushRoute`, either pushes an interactive `AddTransactionPage` or directly commits the transaction via `processAddTransactionFromParams()` [budget/lib/pages/autoTransactionsPageEmail.dart:135-157].
5. **Template Authoring (`AddEmailTemplate`)**: Configured via `AddEmailTemplate`, allowing users to select subject triggers and anchor text visually using `SelectableText` [budget/lib/pages/addEmailTemplate.dart:26-210].

Sources: `budget/lib/pages/autoTransactionsPageEmail.dart:91-158`, `budget/lib/pages/addEmailTemplate.dart:26-210`

---

## 3. Notifications Management Page

The `NotificationsPage` widget provides a dedicated interface for managing notification preferences and verifying system-level notification permissions [budget/lib/pages/notificationsPage.dart:11-76].

### Implementation Details
- **Permission Verification**: Uses `checkNotificationsPermissionAll()` inside an `OnAppResume` lifecycle wrapper to dynamically detect if notification access has been revoked externally [budget/lib/pages/notificationsPage.dart:29-41].
- **Warning Banner**: Renders an `AnimatedExpanded` container enclosing a `StatusBox` when `notificationsEnabled` is false, offering direct redirection to system settings via `AppSettings.openAppSettings(type: AppSettingsType.notification)` [budget/lib/pages/notificationsPage.dart:47-60].
- **Sub-Settings**: Embeds `DailyNotificationsSettings` and `UpcomingTransactionsNotificationsSettings` widgets when permissions are granted [budget/lib/pages/notificationsPage.dart:62-71].

Sources: `budget/lib/pages/notificationsPage.dart:11-76`

---

## 4. Transaction Activity Log & Deletion Management

The `ActivityPage` (`ActivityPageState`) provides an audit trail of transaction creations, modifications, and deletions [budget/lib/pages/activityPage.dart:136-192].

### Key Data Structures and Functions
- `recentlyDeletedTransactions`: A static in-memory list capped at 50 entries, synchronized to `SharedPreferences` via `saveRecentlyDeletedTransactions()` and `loadRecentlyDeletedTransactions()` [budget/lib/pages/activityPage.dart:25-56].
- `addTransactionToRecentlyDeleted()`: Appends deleted transactions to the rolling cache [budget/lib/pages/activityPage.dart:27-35].
- `restoreTransaction(BuildContext context, DeleteLog deleteLog, Transaction transaction)`: Restores a deleted transaction by checking if its original category still exists, re-inserting it via `database.createOrUpdateTransaction(transaction)`, and purging the `DeleteLog` [budget/lib/pages/activityPage.dart:77-134]. If the category is missing, an error popup is displayed [budget/lib/pages/activityPage.dart:79-92].

### Stream Architecture
`ActivityPageState` builds its UI using nested `StreamBuilder` widgets querying `database.watchAllTransactionActivityLog(limit: 30)` and `database.watchAllTransactionDeleteActivityLog(limit: 30)` [budget/lib/pages/activityPage.dart:177-184].

Sources: `budget/lib/pages/activityPage.dart:25-192`

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [budget/assets/static/language-names.json](budget/assets/static/language-names.json)
- [budget/assets/translations/generated/da.json](budget/assets/translations/generated/da.json)
- [budget/assets/translations/generated/hu.json](budget/assets/translations/generated/hu.json)
- [budget/assets/translations/generated/vi.json](budget/assets/translations/generated/vi.json)
- [budget/assets/translations/translations.csv](budget/assets/translations/translations.csv)
- [budget/lib/struct/languageMap.dart](budget/lib/struct/languageMap.dart)

</details>



This section covers how Cashew supports multiple languages and regional localization, enabling users worldwide to interact with the application in their preferred language. Cashew utilizes the `easy_localization` package alongside a centralized CSV-to-JSON generation pipeline and custom locale loaders to manage strings.

This is a parent page. For detailed breakdowns of the translation workflow and language coverage, refer to the following child pages:
- [Translation System](#10.1) — Detail the CSV-to-JSON translation pipeline, `easy_localization` usage, `update_translations` script, and how new languages are added.
- [Language Coverage](#10.2) — Provide an overview of supported locales, their generated bundles, and completeness.

---

## Translation System Overview

Cashew maintains translation strings inside a master CSV file (`[budget/assets/translations/translations.csv:1-13]()`), which maps unique translation keys across over 40 language columns. At build time or via update scripts, these translations are converted into structured JSON bundles stored under `[budget/assets/translations/generated/]()`. 

At runtime, localization is initialized using `InitializeLocalizations` [budget/lib/struct/languageMap.dart:105-121](), which wraps the application with `EasyLocalization` [budget/lib/struct/languageMap.dart:111-120](). A custom asset loader class, `RootBundleAssetLoaderCustomLocaleLoader` [budget/lib/struct/languageMap.dart:80-103](), handles specific script and country subtags such as `zh_Hant` and `pt_PT` based on user preferences stored in `appStateSettings` [budget/lib/struct/languageMap.dart:80-103]().

Diagram: Natural Language Space to Code Entity Space
```mermaid
flowchart TD
    A["translations.csv\n[budget/assets/translations/translations.csv:1-13]()"] -->|"Build Script"| B["Generated JSONs\n[budget/assets/translations/generated/vi.json:1-150]()"]
    B -->|"Loaded at Runtime"| C["RootBundleAssetLoaderCustomLocaleLoader\n[budget/lib/struct/languageMap.dart:80-103]()"]
    C -->|"Resolves Subtags\nzh_Hant / pt_PT"| D["InitializeLocalizations\n[budget/lib/struct/languageMap.dart:105-121]()"]
    D -->|"Provides Locales"| E["supportedLocales Map\n[budget/lib/struct/languageMap.dart:16-63]()"]
```
Sources: [budget/assets/translations/translations.csv:1-13](), [budget/lib/struct/languageMap.dart:16-121]()

For deep technical details on the translation pipeline, script execution, and adding new keys, see [Translation System](#10.1).

---

## Language Coverage & Locales

Cashew supports a wide breadth of languages ranging from major global languages (English, French, Spanish, Simplified/Traditional Chinese, Hindi, Arabic) to regional variants (European Portuguese, Brazilian Portuguese) and localized terms stored in `[budget/assets/static/language-names.json:1-139]()`. 

The `supportedLocales` map explicitly defines all active locales available to the user interface [budget/lib/struct/languageMap.dart:16-63](). Each locale maps to corresponding JSON bundles containing keys for UI components, default account and budget names, and notifications.

Diagram: Locale Resolution Flow
```mermaid
sequenceDiagram
    participant User as "User Locale Setting"
    participant Loader as "RootBundleAssetLoaderCustomLocaleLoader\n[budget/lib/struct/languageMap.dart:80-103]()"
    participant Config as "appStateSettings['locale']"
    participant EasyLoc as "EasyLocalization\n[budget/lib/struct/languageMap.dart:111-120]()"
    
    User->>EasyLoc: App Launch / Language Change
    EasyLoc->>Loader: getLocalePath(basePath, locale)
    Loader->>Config: Check active locale preference
    Loader->>Loader: Evaluate subtag for zh_Hant / pt_PT
    Loader-->>EasyLoc: Return target JSON asset path
    EasyLoc-->>User: Render UI in target language
```
Sources: [budget/lib/struct/languageMap.dart:16-103](), [budget/assets/static/language-names.json:1-139]()

For a comprehensive catalog of supported locales, bundle sizes, and completion metrics, see [Language Coverage](#10.2).

---

# Page: Translation System

# Translation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [budget/assets/static/language-names.json](budget/assets/static/language-names.json)
- [budget/assets/translations/generated/da.json](budget/assets/translations/generated/da.json)
- [budget/assets/translations/generated/hu.json](budget/assets/translations/generated/hu.json)
- [budget/assets/translations/generated/vi.json](budget/assets/translations/generated/vi.json)
- [budget/assets/translations/translations.csv](budget/assets/translations/translations.csv)
- [budget/lib/struct/languageMap.dart](budget/lib/struct/languageMap.dart)

</details>



This document details the internationalization (i18n) framework used in Cashew to support multiple languages across the application. The system integrates `easy_localization` with a master CSV translation table, build pipelines, and runtime loaders.

## Overview and Architecture

Cashew's translation architecture bridges static natural language master files with runtime Flutter code entities. The translation pipeline transforms a centralized CSV table into localized JSON bundles, which are loaded dynamically by `InitializeLocalizations` and `RootBundleAssetLoaderCustomLocaleLoader` [budget/assets/translations/translations.csv:1-58](), [budget/lib/struct/languageMap.dart:80-121]().

```mermaid
flowchart TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        CSV["translations.csv<br>budget/assets/translations/translations.csv"]
        LangNames["language-names.json<br>budget/assets/static/language-names.json"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        JSON["Generated JSON Bundles<br>budget/assets/translations/generated/*.json"]
        Loader["RootBundleAssetLoaderCustomLocaleLoader<br>budget/lib/struct/languageMap.dart:80"]
        Init["InitializeLocalizations<br>budget/lib/struct/languageMap.dart:105"]
        Maps["supportedLocales Map<br>budget/lib/struct/languageMap.dart:16"]
    end

    CSV -->|"Pipeline Generation"| JSON
    LangNames -->|"loadLanguageNamesJSON()"| Init
    JSON --> Loader
    Maps --> Loader
    Loader --> Init
```
Sources: [budget/assets/translations/translations.csv:1-58](), [budget/lib/struct/languageMap.dart:10-121](), [budget/assets/static/language-names.json:1-139]()

## Translation Pipeline & Storage Structure

The master translation source is `budget/assets/translations/translations.csv`, where:
- **Row 1** defines ISO language codes (`en`, `fr`, `es`, `zh`, `vi`, `hu`, `da`, etc.) [budget/assets/translations/translations.csv:1]()
- **Row 2** provides human-readable language names [budget/assets/translations/translations.csv:2]()
- **Column 1** contains unique string keys (e.g., `default-account-name`, `budget-history`) [budget/assets/translations/translations.csv:3-5]().

Generated JSON asset bundles under `budget/assets/translations/generated/` (such as `vi.json`, `hu.json`, and `da.json`) store flat key-value pairs consumed directly by the localization engine at runtime [budget/assets/translations/generated/vi.json:1-15](), [budget/assets/translations/generated/hu.json:1-15](), [budget/assets/translations/generated/da.json:1-15]().

Sources: [budget/assets/translations/translations.csv:1-13](), [budget/assets/translations/generated/vi.json:1-15](), [budget/assets/translations/generated/hu.json:1-15](), [budget/assets/translations/generated/da.json:1-15]()

## Runtime Loading & Locale Resolution (`languageMap.dart`)

Runtime loading and locale management are implemented in `budget/lib/struct/languageMap.dart`:
- `supportedLocales`: A `Map<String, Locale>` defining over 45 supported languages, including script/country-specific variants like `zh_Hant` and `pt_PT` [budget/lib/struct/languageMap.dart:16-63]().
- `loadLanguageNamesJSON()`: Asynchronously decodes `assets/static/language-names.json` using `rootBundle` to load language display names [budget/lib/struct/languageMap.dart:10-14]().
- `RootBundleAssetLoaderCustomLocaleLoader`: Extends `RootBundleAssetLoader` to intercept locale requests, ensuring specialized subtags (like `zh_Hant` and `pt_PT`) resolve to correct filenames [budget/lib/struct/languageMap.dart:80-103]().
- `InitializeLocalizations`: A wrapper widget embedding `EasyLocalization` with `supportedLocales`, custom asset paths (`assets/translations/generated`), and fallback handlers [budget/lib/struct/languageMap.dart:105-121]().

```mermaid
flowchart TD
    subgraph NaturalLanguageSpace["Locale Resolution Request"]
        UserSetting["appStateSettings locale<br>budget/lib/struct/languageMap.dart:86"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        LoaderClass["RootBundleAssetLoaderCustomLocaleLoader<br>budget/lib/struct/languageMap.dart:80"]
        PathFunc["getLocalePath()<br>budget/lib/struct/languageMap.dart:84"]
        AssetFile["Asset JSON File<br>budget/assets/translations/generated/{locale}.json"]
    end

    UserSetting --> LoaderClass
    LoaderClass --> PathFunc
    PathFunc --> AssetFile
```
Sources: [budget/lib/struct/languageMap.dart:10-121](), [budget/assets/static/language-names.json:1-139]()

## Translation Key Organization & Special Features

Translation keys follow strict conventions to maintain consistency across modules:
- **Key Naming**: Lowercase hyphen-separated keys (e.g., `default-account-name`, `add-transaction`) [budget/assets/translations/translations.csv:3-13]().
- **Dynamic Interpolation**: Strings contain placeholder tags like `{app}` which are resolved at runtime [budget/assets/translations/generated/vi.json:69]().
- **Time-Aware Greetings**: Contextual greetings map to time ranges via keys such as `greetings-morning-1`, `greetings-afternoon-1`, and `greetings-evening-1` [budget/assets/translations/translations.csv:36-40]().
- **Pluralization**: Handled using distinct keys for quantities (e.g., `more-days`, `more-day`) [budget/assets/translations/generated/da.json:155-156]().

Sources: [budget/assets/translations/translations.csv:3-40](), [budget/assets/translations/generated/vi.json:69](), [budget/assets/translations/generated/da.json:155-156]()

## Adding New Languages

To introduce a new language into Cashew:
1. Open `budget/assets/translations/translations.csv` and append a new column header with the ISO language code [budget/assets/translations/translations.csv:1-2]().
2. Provide the language name in the second row [budget/assets/translations/translations.csv:2]().
3. Translate all existing translation keys down the column [budget/assets/translations/translations.csv:3-58]().
4. Generate the corresponding JSON file under `budget/assets/translations/generated/` [budget/lib/struct/languageMap.dart:115]().
5. Register the new locale mapping inside `supportedLocales` in `budget/lib/struct/languageMap.dart` [budget/lib/struct/languageMap.dart:16-63]().

Sources: [budget/assets/translations/translations.csv:1-58](), [budget/lib/struct/languageMap.dart:16-63]()

---

# Page: Language Coverage

# Language Coverage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [budget/assets/translations/generated/ar.json](budget/assets/translations/generated/ar.json)
- [budget/assets/translations/generated/bn.json](budget/assets/translations/generated/bn.json)
- [budget/assets/translations/generated/cs.json](budget/assets/translations/generated/cs.json)
- [budget/assets/translations/generated/de.json](budget/assets/translations/generated/de.json)
- [budget/assets/translations/generated/el.json](budget/assets/translations/generated/el.json)
- [budget/assets/translations/generated/en.json](budget/assets/translations/generated/en.json)
- [budget/assets/translations/generated/es.json](budget/assets/translations/generated/es.json)
- [budget/assets/translations/generated/fa.json](budget/assets/translations/generated/fa.json)
- [budget/assets/translations/generated/fi.json](budget/assets/translations/generated/fi.json)
- [budget/assets/translations/generated/fil.json](budget/assets/translations/generated/fil.json)
- [budget/assets/translations/generated/fr.json](budget/assets/translations/generated/fr.json)
- [budget/assets/translations/generated/he.json](budget/assets/translations/generated/he.json)
- [budget/assets/translations/generated/id.json](budget/assets/translations/generated/id.json)
- [budget/assets/translations/generated/it.json](budget/assets/translations/generated/it.json)
- [budget/assets/translations/generated/ja.json](budget/assets/translations/generated/ja.json)
- [budget/assets/translations/generated/ms.json](budget/assets/translations/generated/ms.json)
- [budget/assets/translations/generated/nl.json](budget/assets/translations/generated/nl.json)
- [budget/assets/translations/generated/no.json](budget/assets/translations/generated/no.json)
- [budget/assets/translations/generated/pl.json](budget/assets/translations/generated/pl.json)
- [budget/assets/translations/generated/pt.json](budget/assets/translations/generated/pt.json)
- [budget/assets/translations/generated/ro.json](budget/assets/translations/generated/ro.json)
- [budget/assets/translations/generated/ru.json](budget/assets/translations/generated/ru.json)
- [budget/assets/translations/generated/sv.json](budget/assets/translations/generated/sv.json)
- [budget/assets/translations/generated/ta.json](budget/assets/translations/generated/ta.json)
- [budget/assets/translations/generated/th.json](budget/assets/translations/generated/th.json)
- [budget/assets/translations/generated/tr.json](budget/assets/translations/generated/tr.json)
- [budget/assets/translations/generated/uk.json](budget/assets/translations/generated/uk.json)
- [budget/assets/translations/generated/ur.json](budget/assets/translations/generated/ur.json)
- [budget/assets/translations/generated/zh.json](budget/assets/translations/generated/zh.json)

</details>



This page provides a technical overview of supported locales, generated translation bundles, and completeness metrics in the Cashew application. For details on the underlying translation pipeline, see [Translation System](#10.1).

## Overview of Supported Languages

The application stores localization bundles as JSON files under `budget/assets/translations/generated/`. Each file maps translation keys to localized strings used by UI components.

```mermaid
graph TD
    subgraph "Code Entity Space"
        EN["budget/assets/translations/generated/en.json"]
        FR["budget/assets/translations/generated/fr.json"]
        RU["budget/assets/translations/generated/ru.json"]
        PL["budget/assets/translations/generated/pl.json"]
        AR["budget/assets/translations/generated/ar.json"]
        FI["budget/assets/translations/generated/fi.json"]
        DE["budget/assets/translations/generated/de.json"]
        PT["budget/assets/translations/generated/pt.json"]
        ES["budget/assets/translations/generated/es.json"]
        UK["budget/assets/translations/generated/uk.json"]
        TR["budget/assets/translations/generated/tr.json"]
        NL["budget/assets/translations/generated/nl.json"]
    end

    subgraph "Natural Language Space"
        L_EN["English (Base Reference)"]
        L_FR["French"]
        L_RU["Russian"]
        L_PL["Polish"]
        L_AR["Arabic"]
        L_FI["Finnish"]
        L_DE["German"]
        L_PT["Portuguese"]
        L_ES["Spanish"]
        L_UK["Ukrainian"]
        L_TR["Turkish"]
        L_NL["Dutch"]
    end

    EN --> L_EN
    FR --> L_FR
    RU --> L_RU
    PL --> L_PL
    AR --> L_AR
    FI --> L_FI
    DE --> L_DE
    PT --> L_PT
    ES --> L_ES
    UK --> L_UK
    TR --> L_TR
    NL --> L_NL
```

Sources:
- budget/assets/translations/generated/en.json:1-157
- budget/assets/translations/generated/fr.json:1-142
- budget/assets/translations/generated/ru.json:1-149
- budget/assets/translations/generated/pl.json:1-147
- budget/assets/translations/generated/ar.json:1-164
- budget/assets/translations/generated/fi.json:1-151
- budget/assets/translations/generated/de.json:1-145
- budget/assets/translations/generated/pt.json:1-148
- budget/assets/translations/generated/es.json:1-146
- budget/assets/translations/generated/uk.json:1-148
- budget/assets/translations/generated/tr.json:1-151
- budget/assets/translations/generated/nl.json:1-148

## Translation Completeness Metrics

Translation completeness is evaluated against the English base bundle (`en.json`). The bundles maintain parity across core keys such as `default-account-name`, `transactions`, and `budgets`.

| Language | ISO Code | Bundle Path | Status |
|----------|----------|-------------|--------|
| French | fr | `budget/assets/translations/generated/fr.json` | Active |
| Russian | ru | `budget/assets/translations/generated/ru.json` | Active |
| Polish | pl | `budget/assets/translations/generated/pl.json` | Active |
| Arabic | ar | `budget/assets/translations/generated/ar.json` | Active |
| Finnish | fi | `budget/assets/translations/generated/fi.json` | Active |
| German | de | `budget/assets/translations/generated/de.json` | Active |
| Portuguese | pt | `budget/assets/translations/generated/pt.json` | Active |
| Spanish | es | `budget/assets/translations/generated/es.json` | Active |
| Ukrainian | uk | `budget/assets/translations/generated/uk.json` | Active |
| Turkish | tr | `budget/assets/translations/generated/tr.json` | Active |
| Dutch | nl | `budget/assets/translations/generated/nl.json` | Active |
| English | en | `budget/assets/translations/generated/en.json` | Reference |

Sources:
- budget/assets/translations/generated/en.json:1-157
- budget/assets/translations/generated/fr.json:1-142
- budget/assets/translations/generated/ru.json:1-149
- budget/assets/translations/generated/pl.json:1-147
- budget/assets/translations/generated/ar.json:1-164
- budget/assets/translations/generated/fi.json:1-151
- budget/assets/translations/generated/de.json:1-145
- budget/assets/translations/generated/pt.json:1-148
- budget/assets/translations/generated/es.json:1-146
- budget/assets/translations/generated/uk.json:1-148
- budget/assets/translations/generated/tr.json:1-151
- budget/assets/translations/generated/nl.json:1-148

## Translation Process and Workflow

```mermaid
flowchart TD
    SRC["budget/assets/translations/generated/en.json"] --> PIPELINE["easy_localization Pipeline"]
    PIPELINE --> BUNDLES["JSON Bundles (/assets/translations/generated/)"]
    BUNDLES --> LOADER["EasyLocalization.of(context)"]
    LOADER --> UI["Widget Text Rendering"]
```

Sources:
- budget/assets/translations/generated/en.json:1-10
- budget/assets/translations/generated/fr.json:1-10

## Translation File Structure

Translation files store string mappings as key-value pairs. 

```json
{
  "default-account-name": "Bank",
  "default-budget-name": "Budget",
  "budget-history": "Budget History"
}
```

Sources:
- budget/assets/translations/generated/en.json:1-5
- budget/assets/translations/generated/fr.json:1-5

## Translation Integration Architecture

```mermaid
graph TD
    subgraph "Code Entity Space"
        JSON["budget/assets/translations/generated/*.json"]
        LOCALE["EasyLocalization Class"]
        WIDGET["StatelessWidget/StatefulWidget"]
    end

    subgraph "Natural Language Space"
        LANG_SET["User Language Setting"]
        UI_STR["Localized UI Strings"]
    end

    JSON --> LOCALE
    LOCALE --> WIDGET
    LANG_SET --> LOCALE
    WIDGET --> UI_STR
```

Sources:
- budget/assets/translations/generated/en.json:88-90
- budget/assets/translations/generated/fr.json:88-90

## Language Contribution Process

Contributions are integrated directly into the JSON asset repositories. Community additions follow validation against the reference keys defined in `en.json`.

Sources:
- budget/assets/translations/generated/en.json:1-157
- budget/assets/translations/generated/fr.json:1-142

## Language Selection in App

App settings persist user preference via localized string mappings:

```json
"preferences": "Preferences",
"language": "Language"
```

Sources:
- budget/assets/translations/generated/en.json:88-89
- budget/assets/translations/generated/fr.json:88-89

## Localization Elements Beyond Text

Beyond static strings, the runtime environment processes:
1. Currency formatting derived from system or account settings.
2. Regional date patterns.
3. Number formatting rules.

Sources:
- budget/assets/translations/generated/en.json:136-137
- budget/assets/translations/generated/fr.json:136-137

## Future Expansion Plans

New language bundles are added by introducing corresponding ISO-named JSON files under the generation pipeline directory, ensuring full parity with base keys.

Sources:
- budget/assets/translations/generated/en.json:1-157

---

# Page: UI Widget Library & Design System

# UI Widget Library & Design System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [budget/lib/widgets/button.dart](budget/lib/widgets/button.dart)
- [budget/lib/widgets/textWidgets.dart](budget/lib/widgets/textWidgets.dart)

</details>



The UI Widget Library & Design System forms the reusable component layer of Cashew, located primarily under `lib/widgets` alongside vendored packages. It standardizes typography, custom interactive components, layout frameworks, popup containers, and animations to ensure a cohesive user experience across mobile and desktop platforms.

For details on navigation structures and specific widgets, explore the child sections below:
- [Page & Popup Frameworks](#11.1)
- [Input & Selection Widgets](#11.2)
- [Feedback, Animation & Scrolling Utilities](#11.3)

---

## 11.1 Page & Popup Frameworks

Cashew establishes a consistent layout and presentation layer for views through specialized frame wrappers such as `PageFramework` and `PopupFramework`. These wrappers handle standard padding, app bars, back navigation, and responsive constraints across platforms. Bottom sheets and popup dialogs are invoked via helper functions like `openPopup` or custom route builders, integrating smoothly with container navigation patterns and modified sliding sheet packages.

For comprehensive details on page routing, sliding sheets, and popup mechanisms, see [Page & Popup Frameworks](#11.1).

Sources: `budget/lib/widgets/button.dart`, `budget/lib/widgets/textWidgets.dart`

---

## 11.2 Input & Selection Widgets

The input and selection component layer provides customized controls tailored to budgeting workflows. This includes standard text inputs via `TextFont` [budget/lib/widgets/textWidgets.dart:14-52]() supporting localized font fallbacks and contrast adjustments [budget/lib/widgets/textWidgets.dart:57-63](), interactive buttons such as `Button` [budget/lib/widgets/button.dart:11-57]() and `TappableOpacityButton` [budget/lib/widgets/button.dart:195-201]() with animated scale feedback [budget/lib/widgets/button.dart:98-104](), specialized dropdowns, chips, radio items, color pickers, icon pickers, and date/time pickers.

For detailed documentation on form controls and data pickers, see [Input & Selection Widgets](#11.2).

### Widget Component Architecture

```mermaid
graph TD
  UI[""UI Layer""] -->|Uses| TF[""TextFont (textWidgets.dart)""]
  UI -->|Uses| BT[""Button (button.dart)""]
  UI -->|Uses| TP[""Tappable (tappable.dart)""]
  BT -->|Wraps| TP
  TF -->|Applies Settings| ST[""appStateSettings (settings.dart)""]
```
Sources: `budget/lib/widgets/button.dart`, `budget/lib/widgets/textWidgets.dart`

---

## 11.3 Feedback, Animation & Scrolling Utilities

To maintain a responsive and polished interface, Cashew implements various feedback and animation helpers under the widget library. These utilities include custom snackbars, global loading indicators, fade-in transition wrappers, touch-feedback components (`Tappable`), floating action buttons (FAB), custom scrollbars, month selectors, and infinite scrolling mechanisms.

For details on animation curves, feedback snackbars, and scroll helpers, see [Feedback, Animation & Scrolling Utilities](#11.3).

### Design System Component Map

```mermaid
graph TD
  DS[""Design System Layer""] -->|Typography| TF[""TextFont""]
  DS -->|Actions| BT[""Button""]
  DS -->|Feedback| SB[""Snackbars & Loading""]
  DS -->|Animation| AN[""AnimatedScale & Fade""]
  TF -->|CodeEntity| TW[""textWidgets.dart""]
  BT -->|CodeEntity| BW[""button.dart""]
```
Sources: `budget/lib/widgets/button.dart`, `budget/lib/widgets/textWidgets.dart`

---

# Page: Page & Popup Frameworks

# Page & Popup Frameworks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [budget/lib/widgets/openBottomSheet.dart](budget/lib/widgets/openBottomSheet.dart)
- [budget/lib/widgets/openContainerNavigation.dart](budget/lib/widgets/openContainerNavigation.dart)
- [budget/lib/widgets/openPopup.dart](budget/lib/widgets/openPopup.dart)
- [budget/lib/widgets/textInput.dart](budget/lib/widgets/textInput.dart)
- [budget/lib/widgets/util/contextMenu.dart](budget/lib/widgets/util/contextMenu.dart)
- [budget/packages/sliding_sheet-0.5.2-modified/lib/src/sheet.dart](budget/packages/sliding_sheet-0.5.2-modified/lib/src/sheet.dart)

</details>



### Purpose and Scope
This page details the underlying architecture of Cashew's UI presentation layers, focusing on modal dialogs, sliding bottom sheets, container-transform page transitions, and keyboard focus utilities. It explains how `openPopup`, `openBottomSheet`, `OpenContainerNavigation`, and the vendored `sliding_sheet` package are implemented and coordinated across mobile and desktop form factors.

Sources:
- `budget/lib/widgets/openPopup.dart:16-35`
- `budget/lib/widgets/openBottomSheet.dart:71-88`
- `budget/lib/widgets/openContainerNavigation.dart:7-28`

---

## 1. Popup Framework (`openPopup`)
The `openPopup` utility renders high-priority dialog prompts, alerts, and confirmation boxes across the application. 

### Implementation & Data Flow
When invoked, `openPopup` checks for a valid `BuildContext` (falling back to `navigatorKey.currentContext` if necessary) [budget/lib/widgets/openPopup.dart:36-38] and immediately minimizes any active virtual keyboard via `minimizeKeyboard(context)` [budget/lib/widgets/openPopup.dart:40]. It uses Flutter's `showGeneralDialog` [budget/lib/widgets/openPopup.dart:41] with a custom scale and fade transition builder [budget/lib/widgets/openPopup.dart:47-62]. 

The dialog dynamically calculates width bounds using `getWidthBottomSheet(context)` [budget/lib/widgets/openPopup.dart:102] and styles its container background dynamically based on the Material You setting (`appStateSettings["materialYou"]`) or fallback theme brightness [budget/lib/widgets/openPopup.dart:66-75, 110-115]. A `WillPopScope` wrapper manages the `barrierDismissible` flag to control whether hardware back-button presses dismiss the popup [budget/lib/widgets/openPopup.dart:97-99].

```mermaid
title "Popup Framework Flow to Code Entities"
graph TD
  A["User Action"] --> B["openPopup(contextPassed)"]
  B --> C["minimizeKeyboard(context)"]
  C --> D["showGeneralDialog()"]
  D --> E["transitionBuilder() -> ScaleTransition & FadeTransition"]
  D --> F["pageBuilder() -> WillPopScope & ConstrainedBox"]
  F --> G["Material You & Theme Color Evaluator"]
  G --> H["Rendered Modal Dialog Box"]
```

Sources:
- `budget/lib/widgets/openPopup.dart:16-120`
- `budget/lib/widgets/textInput.dart:16-22`

---

## 2. Bottom Sheet Architecture (`openBottomSheet`)
Sliding bottom sheets serve as the primary vehicle for forms, selection lists, and detailed sub-views throughout Cashew.

### Key Components & Layout Constraints
The `openBottomSheet` function wraps the sliding sheet implementation and exposes controls for layout behavior, snapping, and keyboard resizing [budget/lib/widgets/openBottomSheet.dart:71-88]. 

- **Global Controllers**: It manages global sheet instances via `bottomSheetControllerGlobal` or custom assigned sheet controllers [budget/lib/widgets/openBottomSheet.dart:67-94].
- **Width Calculations**: `getWidthBottomSheet` restricts sheets to a maximum width of `650` logical pixels, factoring in active desktop navigation sidebars [budget/lib/widgets/openBottomSheet.dart:17-23].
- **Snapping Strategy**: `SnapSpec` configures snapping thresholds [budget/lib/widgets/openBottomSheet.dart:164-174]. On portrait devices with high aspect ratios (`deviceAspectRatio > 2`), it defaults to snappings `[0.6, 1]` unless an on-screen keyboard or full-snap constraint is requested (`[0.95, 1]`) [budget/lib/widgets/openBottomSheet.dart:167-174].

```mermaid
title "Bottom Sheet Initialization & Constraints"
graph TD
  A["openBottomSheet()"] --> B["minimizeKeyboard(context)"]
  B --> C["SheetController Initialization"]
  C --> D["showSlidingBottomSheet()"]
  D --> E["SlidingSheetDialog"]
  E --> F["getWidthBottomSheet(context)"]
  E --> G["SnapSpec Configuration ([0.95, 1] or [0.6, 1])"]
  E --> H["ScrollSpec & ScrollbarWrap"]
```

Sources:
- `budget/lib/widgets/openBottomSheet.dart:11-174`

---

## 3. Modified Sliding Sheet Package (`sliding_sheet`)
Cashew vendors a modified version of the `sliding_sheet` package located under `budget/packages/sliding_sheet-0.5.2-modified/`.

### Role and Enhancements
The `SlidingSheet` widget (`sheet.dart`) provides a unified widget that can be dragged, scrolled in a single gesture, and snapped to defined extents [budget/packages/sliding_sheet-0.5.2-modified/lib/src/sheet.dart:25-29]. The modified package includes custom adjustments for gesture interception, overscroll behavior when virtual keyboards pop up quickly, and integration with Cashew's theme data context propagation.

Sources:
- `budget/packages/sliding_sheet-0.5.2-modified/lib/src/sheet.dart:25-194`

---

## 4. Page Navigation & Container Transitions (`OpenContainerNavigation`)
To achieve smooth Material container transformations between list items and detail pages, Cashew implements `OpenContainerNavigation`.

### Implementation Details
`OpenContainerNavigation` wraps the animations package's `OpenContainer` widget [budget/lib/widgets/openContainerNavigation.dart:47]. 
- **Animation Check**: If `appStateSettings["batterySaver"]` is enabled or app animations are disabled (`appAppAnimations != AppAnimations.all.index`), it bypasses the heavy container transform and falls back to an immediate `pushRoute` invocation [budget/lib/widgets/openContainerNavigation.dart:31-36].
- **Transition Properties**: When active, it uses a `ContainerTransitionType.fade` transition with custom durations (475ms on iOS, 400ms on other platforms) and configurable border radii [budget/lib/widgets/openContainerNavigation.dart:47-75].

```mermaid
title "Container Navigation Flow and Fallback Logic"
graph TD
  A["OpenContainerNavigation.build()"] --> B{"Battery Saver or Animations Disabled?"}
  B -- Yes --> C["Fallback: pushRoute() with direct child execution"]
  B -- No --> D["OpenContainer (animations package)"]
  D --> E["ContainerTransitionType.fade"]
  D --> F["openBuilder() -> target openPage"]
  D --> G["closedBuilder() -> trigger button callback"]
```

Sources:
- `budget/lib/widgets/openContainerNavigation.dart:7-76`

---

## 5. Keyboard and Focus Management Utilities
Popup and page frameworks interact closely with input focus to prevent UI layout jumps.

### Key Functions
- **`minimizeKeyboard`**: Finds the primary focus node via `WidgetsBinding.instance.focusManager.primaryFocus` and calls `unfocus()` [budget/lib/widgets/textInput.dart:16-18].
- **`ResumeTextFieldFocus`**: A lifecycle-aware widget that listens to app resume events on Android to automatically restore text field focus after interruptions such as opening and closing the notification panel [budget/lib/widgets/textInput.dart:24-65].

Sources:
- `budget/lib/widgets/textInput.dart:13-65`

---

# Page: Input & Selection Widgets

# Input & Selection Widgets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [budget/lib/struct/dateTimePickerLocalizationsDelegate.dart](budget/lib/struct/dateTimePickerLocalizationsDelegate.dart)
- [budget/lib/widgets/button.dart](budget/lib/widgets/button.dart)
- [budget/lib/widgets/colorPicker.dart](budget/lib/widgets/colorPicker.dart)
- [budget/lib/widgets/dropdownSelect.dart](budget/lib/widgets/dropdownSelect.dart)
- [budget/lib/widgets/radioItems.dart](budget/lib/widgets/radioItems.dart)
- [budget/lib/widgets/selectChips.dart](budget/lib/widgets/selectChips.dart)
- [budget/lib/widgets/selectColor.dart](budget/lib/widgets/selectColor.dart)
- [budget/lib/widgets/textInput.dart](budget/lib/widgets/textInput.dart)
- [budget/lib/widgets/util/contextMenu.dart](budget/lib/widgets/util/contextMenu.dart)
- [budget/lib/widgets/util/showDatePicker.dart](budget/lib/widgets/util/showDatePicker.dart)
- [budget/lib/widgets/util/showTimePicker.dart](budget/lib/widgets/util/showTimePicker.dart)
- [budget/packages/sliding_sheet-0.5.2-modified/lib/src/sheet.dart](budget/packages/sliding_sheet-0.5.2-modified/lib/src/sheet.dart)

</details>



## Purpose and Scope
This page covers the technical implementation, data flow, and architecture of input and selection widgets within the Cashew UI widget library (`lib/widgets/`). These components handle user text input, button actions, dropdown selection, chips, radio lists, color/icon picking, and date/time selection while integrating with global app settings and Material You theming.

---

## 1. Text Inputs & Focus Management

The text input subsystem handles text entry, secure focus restoration across application lifecycle states, and custom context menus.

### `TextInput` and Lifecycle Management
`TextInput` is a stateless wrapper around `TextFormField` [budget/lib/widgets/textInput.dart:67-161] that incorporates platform-specific styling, border configurations, and incognito keyboard behavior (`enableIMEPersonalizedLearning` controlled via `appStateSettings["incognitoKeyboard"]`) [budget/lib/widgets/textInput.dart:177-178]. 

Focus preservation across Android app pause/resume states is managed by `ResumeTextFieldFocus` and `minimizeKeyboard(BuildContext context)` [budget/lib/widgets/textInput.dart:16-65].

```mermaid
graph TD
    A["UserAction" / "minimizeKeyboard"] -->| "Unfocus primary focus" | B["FocusManager.primaryFocus"]
    C["AppLifecycleState.resumed"] --> D["ResumeTextFieldFocus"]
    D -->| "Check shouldAutoRefocus" | E["_currentTextInputFocus.requestFocus"]
    
    style A fill:#fff,stroke:#000,stroke-width:2px
    style B fill:#fff,stroke:#000,stroke-width:2px
    style C fill:#fff,stroke:#000,stroke-width:2px
    style D fill:#fff,stroke:#000,stroke-width:2px
    style E fill:#fff,stroke:#000,stroke-width:2px
```
*Diagram 1: Natural Language Space to Code Entity Space mapping for Text Input Focus Restoration.*

Sources: `budget/lib/widgets/textInput.dart` [budget/lib/widgets/textInput.dart:1-65]

---

## 2. Buttons & Tappable Actions

`Button` is a stateful widget that manages tap feedback animations, layouts, and disabled callback routing [budget/lib/widgets/button.dart:11-177].

### Implementation Details
- **Scale Animation**: Uses `AnimatedScale` with a 200ms duration and `Curves.easeOutCubic` when `changeScale` is enabled and animations are active (`appStateSettings["appAnimations"]`) [budget/lib/widgets/button.dart:98-105].
- **Safe Area Integration**: Supports `hasBottomExtraSafeArea` and `expandToFillBottomExtraSafeArea` to dynamically pad against bottom system view insets (`MediaQuery.viewPaddingOf(context).bottom`) [budget/lib/widgets/button.dart:94-96, 136-139].
- **Tappable Foundation**: Relies on `Tappable` to handle touch highlights, custom border radii, and long-press callbacks [budget/lib/widgets/button.dart:105-134].

Sources: `budget/lib/widgets/button.dart` [budget/lib/widgets/button.dart:11-177]

---

## 3. Dropdowns & Menus

Dropdowns and popup menus provide constrained selection lists.

### `DropdownSelect`
`DropdownSelect` encapsulates a `DropdownButton<String>` with custom container styling, compact layout adjustments, and initial value validation (`checkInitialValue`) [budget/lib/widgets/dropdownSelect.dart:10-128]. Items support custom font weights (`boldedValues`) and opacity adjustments (`faintValues`) [budget/lib/widgets/dropdownSelect.dart:18-122].

### `CustomPopupMenuButton`
`CustomPopupMenuButton` builds custom icon buttons paired with `DropdownItemMenu` definitions, animating selection indicator circles via `AnimatedScale` when an item is selected (`menuItem.selected`) [budget/lib/widgets/dropdownSelect.dart:131-209].

Sources: `budget/lib/widgets/dropdownSelect.dart` [budget/lib/widgets/dropdownSelect.dart:10-209]

---

## 4. Chips & Selection Collections

`SelectChips<T>` provides horizontal scrolling or wrapped selectable choice chips [budget/lib/widgets/selectChips.dart:15-56].

### Key Features
- **Auto-Scrolling**: Utilizes an `ItemScrollController` to automatically scroll to the initially selected item upon initialization when horizontal scrolling is enabled (`scrollablePositionedList = true`) [budget/lib/widgets/selectChips.dart:63-96].
- **Archived Styling**: Automatically lowers opacity for archived entities (`Budget` or `Objective`) [budget/lib/widgets/selectChips.dart:124-131].
- **ChoiceChip Integration**: Renders custom avatars, checkmarks (`showCheckmark`), and theme-aware custom selected colors (`getCustomSelectedColor`) [budget/lib/widgets/selectChips.dart:146-181].

Sources: `budget/lib/widgets/selectChips.dart` [budget/lib/widgets/selectChips.dart:15-181]

---

## 5. Radio & Check Items

`RadioItems<T>` and `CheckItems<T>` render lists of single-selection radio rows or multi-selection check rows wrapped in `Tappable` containers [budget/lib/widgets/radioItems.dart:7-167].

### Implementation Details
- **State Management**: Tracks local `currentValue` and triggers `widget.onChanged(item)` upon tap or radio selection [budget/lib/widgets/radioItems.dart:40-78].
- **Custom Filters**: Supports `displayFilter`, `colorFilter`, `getDescription`, and `getEndInfo` lambdas to format row text, leading radio fill colors, and trailing metadata [budget/lib/widgets/radioItems.dart:10-16, 125-155].
- **Font Items Support**: When `itemsAreFonts` is true, applies font family styling directly to list item titles [budget/lib/widgets/radioItems.dart:91-102].

Sources: `budget/lib/widgets/radioItems.dart` [budget/lib/widgets/radioItems.dart:7-167]

---

## 6. Color & Icon Pickers

Color selection involves preset color grids, custom color pickers, and hue/shade sliders.

### `SelectColor` & `ColorPicker`
- `SelectColor` coordinates preset color lists, theme color options (`includeThemeColor`), and custom color pickers (`ColorIconCustom`) [budget/lib/widgets/selectColor.dart:23-148].
- `ColorPicker` uses custom custom painters (`_SliderIndicatorPainter`) to render draggable hue and shade selection bars [budget/lib/widgets/colorPicker.dart:11-35, 76-153].

Sources: 
- `budget/lib/widgets/selectColor.dart` [budget/lib/widgets/selectColor.dart:22-167]
- `budget/lib/widgets/colorPicker.dart` [budget/lib/widgets/colorPicker.dart:11-153]

---

## 7. Date & Time Pickers

Date and time selection components wrap Flutter's core pickers with localized delegates and Material You styling.

### Date Pickers
- `showCustomDatePicker` invokes Flutter's `showDatePicker` wrapped with `ApplyStartOfTheWeekSetting` and custom `datePickerTheme` configurations [budget/lib/widgets/util/showDatePicker.dart:26-66].
- `DateRangePickerPopup` manages start/end date range selections with support for an "All Time" mode (`DateTimeRangeOrAllTime`) [budget/lib/widgets/util/showDatePicker.dart:69-163].

### Time Pickers & Localization Pipeline
`showCustomTimePicker` and `Apply24HourFormatSetting` override locale settings using `DateTimePickerLocalizationsDelegate` to force 24-hour format configurations based on app preferences [budget/lib/widgets/util/showTimePicker.dart:9-110].

```mermaid
graph TD
    A["showCustomTimePicker" / "showTimePicker"] --> B["Apply24HourFormatSetting"]
    B --> C["DateTimePickerLocalizationsDelegate"]
    C --> D["DateTimePickerLocalizations.load"]
    D --> E["MaterialLocalizations override"]
    E --> F["Forced 24-Hour / AM-PM formatting"]
    
    style A fill:#fff,stroke:#000,stroke-width:2px
    style B fill:#fff,stroke:#000,stroke-width:2px
    style C fill:#fff,stroke:#000,stroke-width:2px
    style D fill:#fff,stroke:#000,stroke-width:2px
    style E fill:#fff,stroke:#000,stroke-width:2px
    style F fill:#fff,stroke:#000,stroke-width:2px
```
*Diagram 2: Natural Language Space to Code Entity Space mapping for Time Picker Localization Pipeline.*

Sources: 
- `budget/lib/widgets/util/showDatePicker.dart` [budget/lib/widgets/util/showDatePicker.dart:26-163]
- `budget/lib/widgets/util/showTimePicker.dart` [budget/lib/widgets/util/showTimePicker.dart:9-110]
- `budget/lib/struct/dateTimePickerLocalizationsDelegate.dart` [budget/lib/struct/dateTimePickerLocalizationsDelegate.dart:4-216]

---

# Page: Feedback, Animation & Scrolling Utilities

# Feedback, Animation & Scrolling Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [budget/assets/fonts/Inconsolata-Bold.ttf](budget/assets/fonts/Inconsolata-Bold.ttf)
- [budget/assets/fonts/Inconsolata-Regular.ttf](budget/assets/fonts/Inconsolata-Regular.ttf)
- [budget/lib/struct/logging.dart](budget/lib/struct/logging.dart)
- [budget/lib/widgets/editRowEntry.dart](budget/lib/widgets/editRowEntry.dart)
- [budget/lib/widgets/fab.dart](budget/lib/widgets/fab.dart)
- [budget/lib/widgets/fadeIn.dart](budget/lib/widgets/fadeIn.dart)
- [budget/lib/widgets/globalLoadingProgress.dart](budget/lib/widgets/globalLoadingProgress.dart)
- [budget/lib/widgets/globalSnackbar.dart](budget/lib/widgets/globalSnackbar.dart)
- [budget/lib/widgets/monthSelector.dart](budget/lib/widgets/monthSelector.dart)
- [budget/lib/widgets/outlinedButtonStacked.dart](budget/lib/widgets/outlinedButtonStacked.dart)
- [budget/lib/widgets/pullDownToRefreshSync.dart](budget/lib/widgets/pullDownToRefreshSync.dart)
- [budget/lib/widgets/scrollbarWrap.dart](budget/lib/widgets/scrollbarWrap.dart)
- [budget/lib/widgets/tappable.dart](budget/lib/widgets/tappable.dart)
- [budget/lib/widgets/util/multiDirectionalInfiniteScroll.dart](budget/lib/widgets/util/multiDirectionalInfiniteScroll.dart)

</details>



This page covers the technical architecture and implementation details of Cashew's UI feedback mechanisms, logging framework, animation wrappers, touch interaction primitives, custom scrollbars, and infinite-scrolling calendar/month selection components. These utilities ensure a uniform, performant, and platform-adaptive user experience across Android, iOS, and Web.

---

## 1. Feedback Systems: Snackbars & Global Loading

User feedback utilities comprise a non-blocking queue-based snackbar system with gesture dismissal (`GlobalSnackbar`) and progress indicators for background synchronization and tasks (`GlobalLoadingProgress`, `GlobalLoadingIndeterminate`).

### Global Snackbar Architecture
The `GlobalSnackbar` widget manages an overlay message queue (`currentQueue`) defined in `budget/lib/widgets/globalSnackbar.dart` [budget/lib/widgets/globalSnackbar.dart:32-38]`. It uses dual animation controllers (`_animationControllerY` and `_animationControllerX`) to handle vertical spring-in/spring-out physics and horizontal drag offsets.

- **`SnackbarMessage` Model**: Encapsulates message attributes such as `title`, optional `description`, `icon`, `timeout` duration (defaulting to 3,500ms), and an `onTap` callback `[budget/lib/widgets/globalSnackbar.dart:16-30]`.
- **Timer Management**: Utilizes `PausableTimer` from the `pausable_timer` package (`currentTimeout`), allowing timers to pause when the user initiates drag gestures (`_onPointerMove`) and resume upon release (`_onPointerUp`) `[budget/lib/widgets/globalSnackbar.dart:58-61, 105]`.
- **Gesture Control**: Tracks pointer movement to calculate a net vertical drag delta (`totalMovedNegative`). Swiping up beyond a threshold forces immediate dismissal via `animateOut()` `[budget/lib/widgets/globalSnackbar.dart:92-114]`.

```mermaid
graph TD
    A["SnackbarMessage"] -->|Posted via| B["GlobalSnackbarState.post()"]
    B -->|Queue Length <= 1| C["animateIn()"]
    C -->|Starts| D["PausableTimer"]
    D -->|Timeout Reached| E["animateOut()"]
    C -->|User Interaction| F["Listener (_onPointerMove)"]
    F -->|Pause Timer| G["currentTimeout.pause()"]
    F -->|Drag Upwards| H["_onPointerUp()"]
    H -->|Net Negative > 200| E
    
    subgraph "Code Entities"
    A
    B
    C
    D
    E
    F
    G
    H
    end
```
*Figure 1: `GlobalSnackbar` lifecycle and gesture-driven state transition flow.*  
Sources: `budget/lib/widgets/globalSnackbar.dart`

### Global Loading Progress
Loading indicators operate in two modes:
1. **Determinate (`GlobalLoadingProgress`)**: Displays a localized progress line proportional to a percentage value (`progressPercentage`), scaling across the width of the device or navigation sidebar `[budget/lib/widgets/globalLoadingProgress.dart:17-68]`.
2. **Indeterminate (`GlobalLoadingIndeterminate`)**: Features a debounced (`Debouncer` with a 5000ms ceiling) linear progress indicator for background tasks, automatically hiding when tasks conclude or time out `[budget/lib/widgets/globalLoadingProgress.dart:72-136]`.

Sources: `budget/lib/widgets/globalLoadingProgress.dart`, `budget/lib/widgets/globalSnackbar.dart`

---

## 2. Logging Infrastructure

Cashew implements a centralized logging service (`LogService`) and zone-based capture mechanism (`captureLogs`) to track application runtime behavior, UI errors, and framework messages.

### `LogService` and `LogPage`
- **Circular Log Buffer**: `LogService` maintains an in-memory `_logs` list capped at `maxLogSize` (12,500 entries), automatically pruning down to `minLogSize` (10,000 entries) when overflow occurs `[budget/lib/struct/logging.dart:13-34]`.
- **Keyword Filtering**: Filters out unwanted repetitive logs (e.g., standard localization warnings) using `filterKeywords` `[budget/lib/struct/logging.dart:19-29]`.
- **Zone Capture**: `captureLogs()` wraps execution blocks using `runZonedGuarded` with a custom `ZoneSpecification` print hook, routing all `print()` calls directly into `logService.log()` `[budget/lib/struct/logging.dart:48-60]`.
- **Inspection UI**: The `LogPage` widget renders collected logs as a sliver-based list of `CodeBlock` widgets, supporting manual log export and clipboard copying `[budget/lib/widgets/framework/pageFramework.dart]`, `[budget/lib/struct/logging.dart:62-123]`.

Sources: `budget/lib/struct/logging.dart`

---

## 3. Animation Utilities & Transitions

Animation widgets under `budget/lib/widgets/fadeIn.dart` provide reusable transitions while respecting user accessibility and battery-saving constraints (`appStateSettings["batterySaver"]`).

- **`FadeIn`**: Animates opacity from `0` to `1` using a `SingleTickerProviderStateMixin`. If `batterySaver` is enabled, the animation controller is bypassed, rendering the child immediately `[budget/lib/widgets/fadeIn.dart:8-59]`.
- **`ScaleIn`**: Employs configurable curves (defaulting to `ElasticOutCurve(0.5)`) with support for initial delays, looping delays, and loop toggling `[budget/lib/widgets/scaleIn.dart:61-144]`.
- **`ScalingWidget`**: Watches a key property (`keyToWatch`), scaling down and back up when the key changes `[budget/lib/widgets/fadeIn.dart:146-212]`.
- **`ScaledAnimatedSwitcher`**: Combines `FadeTransition` and `ScaleTransition` staggered over an `Interval` curve for widget swapping `[budget/lib/widgets/fadeIn.dart:214-251]`.

Sources: `budget/lib/widgets/fadeIn.dart`

---

## 4. Interaction Primitives: Tappable & FAB

### `Tappable` and `FadedButton`
The `Tappable` widget serves as the primary touch and click wrapper across the application, abstracting platform-specific touch feedback:
- **iOS Target**: Delegates rendering to `FadedButton`, which animates opacity down to a configured `pressedOpacity` (default `0.5`) using `FadeTransition` and `GestureDetector` `[budget/lib/widgets/tappable.dart:38-53, 90-217]`.
- **Android & Web Target**: Uses Material's `InkWell` with platform-aware splash factories (`InkSparkle.constantTurbulenceSeedSplashFactory` on native, `InkRipple.splashFactory` on web) `[budget/lib/widgets/tappable.dart:55-70]`.
- **Secondary Mouse Button Support**: On non-mobile web environments, a `Listener` interceptor maps right-click pointer events to `onLongPress` callbacks `[budget/lib/widgets/tappable.dart:71-87]`.

### Floating Action Buttons (`FAB` & `AddFAB`)
The `FAB` widget encapsulates `OpenContainerNavigation` and `Tappable` primitives to provide consistent floating action behaviors, including optional tooltips, labels, long-press contextual menus (`AddMoreThingsPopup`), and outlined variants `[budget/lib/widgets/fab.dart:11-165]`.

```mermaid
graph TD
    A["User Input"] -->|Tap / Click| B["Tappable"]
    B -->|PlatformOS.isIOS| C["FadedButton (Opacity Animation)"]
    B -->|Android / Web| D["Material InkWell (InkSparkle / InkRipple)"]
    B -->|Web Right Click| E["Listener (PointerDeviceKind.mouse)"]
    E -->|Secondary Mouse Button| F["onLongPress Callback"]
    
    subgraph "Code Entities"
    B
    C
    D
    E
    F
    end
```
*Figure 2: `Tappable` platform routing and event delegation.*  
Sources: `budget/lib/widgets/tappable.dart`

Sources: `budget/lib/widgets/tappable.dart`, `budget/lib/widgets/fab.dart`

---

## 5. Scrolling & Navigation Utilities

### `ScrollbarWrap`
`ScrollbarWrap` standardizes scrollbar presentation by wrapping scrollable children in a custom `RawScrollbar`. It conditionally disables itself in debug mode to avoid controller allocation warnings, and on web platforms where native browser scrollbars are preferred `[budget/lib/widgets/scrollbarWrap.dart:5-39]`.

### `MultiDirectionalInfiniteScroll` & `MonthSelector`
The infinite scrolling engine (`MultiDirectionalInfiniteScroll`) enables bidirectional lazy-loading lists (used heavily for date and month navigation).
- **Dual Slivers**: It manages two `SliverList` instances separated by a central anchor key (`second-sliver-list`), dynamically prepending (`top` list) and appending (`bottom` list) indices when scroll offsets breach bounds detectors (`overBoundsDetection`) `[budget/lib/widgets/util/multiDirectionalInfiniteScroll.dart:46-209]`.
- **Parent Scroll Coordination**: A `ValueNotifier<bool> cancelParentScroll` prevents parent scroll containers from conflicting with horizontal or vertical child gestures `[budget/lib/widgets/util/multiDirectionalInfiniteScroll.dart:5-7, 159-167]`.
- **`MonthSelector`**: Built on top of `MultiDirectionalInfiniteScroll`, `MonthSelector` watches earliest and latest transaction boundaries from Drift queries (`database.watchEarliestLatestTransactionDateTime`), synchronizing active month selection and programmatic scrolling positions `[budget/lib/widgets/monthSelector.dart:14-169]`.

```mermaid
graph TD
    A["MonthSelector"] -->|Wraps| B["MultiDirectionalInfiniteScroll"]
    B -->|Manages| C["ScrollController"]
    B -->|Top SliverList| D["Past Months (top index)"]
    B -->|Bottom SliverList| E["Future Months (bottom index)"]
    B -->|Boundary Check| F["database.watchEarliestLatestTransactionDateTime()"]
    
    subgraph "Code Entities"
    A
    B
    C
    D
    E
    F
    end
```
*Figure 3: Relationship between `MonthSelector` and `MultiDirectionalInfiniteScroll`.*  
Sources: `budget/lib/widgets/monthSelector.dart`, `budget/lib/widgets/util/multiDirectionalInfiniteScroll.dart`

Sources: `budget/lib/widgets/scrollbarWrap.dart`, `budget/lib/widgets/monthSelector.dart`, `budget/lib/widgets/util/multiDirectionalInfiniteScroll.dart`

---

# Page: Platform, Build & Project Infrastructure

# Platform, Build & Project Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/firebase-hosting-pull-request.yml](.github/workflows/firebase-hosting-pull-request.yml)
- [README.md](README.md)
- [budget/lib/database/tables.dart](budget/lib/database/tables.dart)
- [budget/lib/functions.dart](budget/lib/functions.dart)
- [budget/lib/main.dart](budget/lib/main.dart)
- [budget/lib/pages/addTransactionPage.dart](budget/lib/pages/addTransactionPage.dart)
- [budget/lib/widgets/showChangelog.dart](budget/lib/widgets/showChangelog.dart)
- [budget/pubspec.lock](budget/pubspec.lock)
- [budget/pubspec.yaml](budget/pubspec.yaml)
- [promotional/GitHub/SocialPreviewGitHub.png](promotional/GitHub/SocialPreviewGitHub.png)
- [promotional/material-apps-feature/material-apps-feature.png](promotional/material-apps-feature/material-apps-feature.png)
- [promotional/store-banners/app-store-badge.png](promotional/store-banners/app-store-badge.png)
- [promotional/store-banners/github-badge.png](promotional/store-banners/github-badge.png)
- [promotional/store-banners/google-play-badge.png](promotional/store-banners/google-play-badge.png)
- [promotional/store-banners/pwa-badge.png](promotional/store-banners/pwa-badge.png)
- [promotional/youtube-promo/playbutton-overlay.png](promotional/youtube-promo/playbutton-overlay.png)
- [promotional/youtube-promo/thumbnail-oss.png](promotional/youtube-promo/thumbnail-oss.png)
- [promotional/youtube-promo/thumbnail-year-best.png](promotional/youtube-promo/thumbnail-year-best.png)
- [promotional/youtube-promo/thumbnail.png](promotional/youtube-promo/thumbnail.png)

</details>



## Purpose & Scope

This page provides a high-level overview of the multi-platform targets, build configurations, scripts, and repository assets that support the Cashew budgeting application. Cashew is built using Flutter, leveraging Drift for SQLite database operations and Firebase for backend synchronization across multiple operating systems and the web [README.md:44](). 

As a parent page, this section summarizes core infrastructure components and links to dedicated child pages for deep technical dives. For platform-specific configurations, see [Android, iOS & Web Targets](#12.1). For build scripts, promotional assets, and contribution guidelines, see [Repository Assets, Scripts & Contribution](#12.2).

---

## Multi-Platform Build & Configuration Overview

Cashew targets Android, iOS, and Web platforms from a single codebase defined in `budget/pubspec.yaml` [budget/pubspec.yaml:1-117](). Platform-specific assets, launcher icons, minimum SDK versions, and dependency integrations are managed centrally and distributed through respective build pipelines and app stores [README.md:14]().

```mermaid
graph TD
    subgraph "Platform Targets"
        Android["Android Build Target"] -->|Configured in| PubspecAndroid["budget/pubspec.yaml:107"]
        iOS["iOS Build Target"] -->|Configured in| PubspecIOS["budget/pubspec.yaml:109"]
        Web["Web PWA Target"] -->|Configured in| PubspecWeb["budget/pubspec.yaml:112"]
    end
    subgraph "Application Initialization"
        Main["main.dart Entry Point"] -->|Bootstraps| InitApp["budget/lib/main.dart:44"]
    end
    Android --> Main
    iOS --> Main
    Web --> Main
```
*Diagram 1: Multi-Platform Build Target Mapping to Code Entities*

For comprehensive details on native configuration files, Gradle settings, iOS `Info.plist`/`Podfile` integration, and web entry points, see [Android, iOS & Web Targets](#12.1).

Sources: `budget/pubspec.yaml:1-117`, `budget/lib/main.dart:44-75`

---

## Repository Assets, Scripts & Contribution Infrastructure

The repository includes automation scripts, promotional store banners, GitHub workflow definitions, and documentation resources [README.md:1](). Application metadata, change logs, and version histories are maintained directly within the codebase [budget/lib/widgets/showChangelog.dart:27]().

```mermaid
graph TD
    subgraph "Project Infrastructure & Documentation"
        Changelog["Changelog Utility"] -->|Returns History| ShowChangelog["budget/lib/widgets/showChangelog.dart:27"]
        Docs["Repository README"] -->|Outlines Features| Readme["README.md:1"]
        Badges["Store Banners"] -->|References Badges| PlayBadge["promotional/store-banners/google-play-badge.png:1"]
    end
```
*Diagram 2: Project Infrastructure and Documentation Asset Mapping*

For detailed instructions on build and translation batch scripts, promotional store assets, GitHub issue templates, continuous integration workflows, and the changelog framework, see [Repository Assets, Scripts & Contribution](#12.2).

Sources: `budget/lib/widgets/showChangelog.dart:27-44`, `README.md:1-45`

---

# Page: Android, iOS & Web Targets

# Android, iOS & Web Targets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [budget/android/app/build.gradle](budget/android/app/build.gradle)
- [budget/android/app/src/main/AndroidManifest.xml](budget/android/app/src/main/AndroidManifest.xml)
- [budget/android/build.gradle](budget/android/build.gradle)
- [budget/ios/Flutter/AppFrameworkInfo.plist](budget/ios/Flutter/AppFrameworkInfo.plist)
- [budget/ios/Podfile](budget/ios/Podfile)
- [budget/ios/Podfile.lock](budget/ios/Podfile.lock)
- [budget/ios/Runner.xcodeproj/project.pbxproj](budget/ios/Runner.xcodeproj/project.pbxproj)
- [budget/ios/Runner.xcodeproj/xcshareddata/xcschemes/Runner.xcscheme](budget/ios/Runner.xcodeproj/xcshareddata/xcschemes/Runner.xcscheme)
- [budget/ios/Runner/AppDelegate.swift](budget/ios/Runner/AppDelegate.swift)
- [budget/ios/Runner/Base.lproj/Main.storyboard](budget/ios/Runner/Base.lproj/Main.storyboard)
- [budget/ios/Runner/Info.plist](budget/ios/Runner/Info.plist)
- [budget/ios/Runner/Runner.entitlements](budget/ios/Runner/Runner.entitlements)
- [budget/web/index.html](budget/web/index.html)

</details>



## Purpose and Scope
This document details the multi-platform configuration and build targets for the Cashew application across Android, iOS, and Web environments. It covers native permission manifests, gradle build dependencies, iOS entitlement and plist configurations, deep linking / app link handlers, and the web bootstrap entrypoint (`index.html`), detailing how platform-specific shells initialize the underlying Flutter and native modules.

Sources:
- `budget/android/app/src/main/AndroidManifest.xml:1-132`
- `budget/android/app/build.gradle:1-99`
- `budget/ios/Runner/Info.plist:1-96`
- `budget/ios/Runner/AppDelegate.swift:1-33`
- `budget/web/index.html:1-197`

---

## 1. Android Platform Configuration

The Android application target is configured via `AndroidManifest.xml` and `build.gradle`, handling permissions, intent filters for deep linking, widget providers, background broadcast receivers, and Java 8 desugaring.

### Manifest Declarations and Permissions
The application requests permissions for internet access (`android.permission.INTERNET`), biometric authentication (`android.permission.USE_BIOMETRIC`), local notifications (`android.permission.POST_NOTIFICATIONS`), in-app billing (`com.android.vending.BILLING`), and legacy external storage access (`android.permission.WRITE_EXTERNAL_STORAGE`, `android.permission.READ_EXTERNAL_STORAGE`) [budget/android/app/src/main/AndroidManifest.xml:3-8](). 

Query intents are declared for handling secure external links, phone dialing, SMS dispatch, and email intents [budget/android/app/src/main/AndroidManifest.xml:9-30]().

### App Links & Deep Linking
The main activity (`.MainActivity`) is configured with `launchMode="singleInstance"` and handles HTTPS intent filters targeting `cashewapp.web.app` with path prefixes `/addTransaction` and `/addTransactionRoute` [budget/android/app/src/main/AndroidManifest.xml:39-54](). 

### Broadcast Receivers and Services
The manifest registers several platform integration components:
- Notification scheduled receivers: `ScheduledNotificationReceiver` and `ScheduledNotificationBootReceiver` [budget/android/app/src/main/AndroidManifest.xml:78-86]().
- Notification listener service: `NotificationListener` [budget/android/app/src/main/AndroidManifest.xml:87-92]().
- Home screen widget providers: `PlusWidgetProvider`, `TransferWidgetProvider`, `NetWorthPlusWidgetProvider`, and `NetWorthWidgetProvider` [budget/android/app/src/main/AndroidManifest.xml:93-124]().

```mermaid
graph TD
    sub5["AndroidManifest.xml"] --> act[".MainActivity"]
    sub5 --> rec1["ScheduledNotificationReceiver"]
    sub5 --> rec2["ScheduledNotificationBootReceiver"]
    sub5 --> srv["NotificationListener"]
    sub5 --> wid1["PlusWidgetProvider"]
    sub5 --> wid2["TransferWidgetProvider"]
    act --> link["Intent Filter: https://cashewapp.web.app"]
    
    style sub5 fill:#fff,stroke:#000,stroke-width:1px
    style act fill:#fff,stroke:#000,stroke-width:1px
    style link fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 1: Android Manifest Component Mapping to Code Entities*

Sources:
- `budget/android/app/src/main/AndroidManifest.xml:1-124`

### Gradle Build Configuration
The Android build configuration (`build.gradle`) specifies an application ID of `com.budget.tracker_app`, a minimum SDK version of `23`, and target/compile SDK versions of `34` [budget/android/app/build.gradle:42-46](). 

Key configurations include:
- Multi-dex support enabled (`multiDexEnabled true`) [budget/android/app/build.gradle:49]() to accommodate large method counts from plugins.
- Core library desugaring enabled (`coreLibraryDesugaringEnabled true`) with `com.android.tools:desugar_jdk_libs:1.2.2` [budget/android/app/build.gradle:59-61,88]().
- Firebase BOM integration (`com.google.firebase:firebase-bom:31.1.1`) along with `firebase-auth` and `firebase-firestore` dependencies [budget/android/app/build.gradle:89-91]().
- AndroidX window integration and Google Play In-App Review dependencies (`com.google.android.play:review:2.0.1`) [budget/android/app/build.gradle:92-97]().

Sources:
- `budget/android/app/build.gradle:1-99`

---

## 2. iOS Platform Configuration

iOS platform configuration involves `Info.plist` settings, app entitlements for domain associations, and the `AppDelegate.swift` bootstrap implementation.

### Info.plist and Entitlements
`Info.plist` defines essential usage descriptions for permissions, including Face ID (`NSFaceIDUsageDescription`), photo library access (`NSPhotoLibraryUsageDescription`), and camera capture (`NSCameraUsageDescription`) [budget/android/ios/Runner/Info.plist:9-14](). It also includes custom URL schemes for Google Sign-In under `CFBundleURLTypes` and explicitly lists supported localizations (`en`, `fr`, `es`, `zh`, etc.) [budget/ios/Runner/Info.plist:62-93]().

Associated domains are declared in `Runner.entitlements` to support universal links via `applinks:cashewapp.web.app` [budget/ios/Runner/Runner.entitlements:7-10]().

### AppDelegate Initialization
`AppDelegate.swift` manages native plugin registration across isolates and intercepts incoming application links using the `app_links` package [budget/ios/Runner/AppDelegate.swift:1-32]().

```mermaid
graph TD
    appDel["AppDelegate.swift"] --> notif["FlutterLocalNotificationsPlugin.setPluginRegistrantCallback"]
    appDel --> un["UNUserNotificationCenter"]
    appDel --> reg["GeneratedPluginRegistrant.register"]
    appDel --> links["AppLinks.shared.getLink"]
    links --> handle["AppLinks.shared.handleLink"]

    style appDel fill:#fff,stroke:#000,stroke-width:1px
    style links fill:#fff,stroke:#000,stroke-width:1px
    style handle fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 2: iOS AppDelegate Initialization Flow*

Sources:
- `budget/ios/Runner/Info.plist:1-96`
- `budget/ios/Runner/AppDelegate.swift:1-33`
- `budget/ios/Runner/Runner.entitlements:1-12`

---

## 3. Web Target Configuration

The web application target is structured around `web/index.html`, which handles browser initialization, Firebase web SDK configuration, SQLite WASM binaries, and loading state management.

### HTML Entrypoint and Meta Tags
`index.html` sets up responsive web application metadata, Apple mobile web app tags, OpenGraph / Twitter preview properties pointing to `https://cashewapp.web.app/assets/preview.png`, and a Google Sign-In client ID meta tag (`google-signin-client_id`) [budget/web/index.html:1-53]().

### Firebase and WASM Initialization
A modular JavaScript script block initializes the Firebase app using configuration constants (`apiKey`, `authDomain`, `projectId`, `storageBucket`, `messagingSenderId`, `appId`) [budget/web/index.html:69-90](). Additionally, `sql-wasm.js` is loaded asynchronously to support Drift SQLite persistence in the browser environment [budget/web/index.html:91]().

### Engine Loading and Gesture Interception
The script loader executes `_flutter.loader.loadEntrypoint()`, initializes the engine with emoji support (`useColorEmoji: true`), and starts the application via `appRunner.runApp()` [budget/web/index.html:165-176](). A touch event listener on the `flt-glass-pane` prevents accidental edge swipe-to-navigate gestures on mobile web views [budget/web/index.html:186-192]().

Sources:
- `budget/web/index.html:1-197`

---

# Page: Repository Assets, Scripts & Contribution

# Repository Assets, Scripts & Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug-report.md](.github/ISSUE_TEMPLATE/bug-report.md)
- [.github/ISSUE_TEMPLATE/feature-request.md](.github/ISSUE_TEMPLATE/feature-request.md)
- [.github/ISSUE_TEMPLATE/question.md](.github/ISSUE_TEMPLATE/question.md)
- [.github/workflows/firebase-hosting-pull-request.yml](.github/workflows/firebase-hosting-pull-request.yml)
- [README.md](README.md)
- [budget/lib/pages/aboutPage.dart](budget/lib/pages/aboutPage.dart)
- [promotional/AppStore/iPad/Tablet Frame 1.png](promotional/AppStore/iPad/Tablet Frame 1.png)
- [promotional/AppStore/iPad/Tablet Frame 2.png](promotional/AppStore/iPad/Tablet Frame 2.png)
- [promotional/AppStore/iPad/Tablet Frame 3.png](promotional/AppStore/iPad/Tablet Frame 3.png)
- [promotional/AppStore/iPad/Tablet Frame 4.png](promotional/AppStore/iPad/Tablet Frame 4.png)
- [promotional/AppStore/iPad/Tablet Frame 5.png](promotional/AppStore/iPad/Tablet Frame 5.png)
- [promotional/AppStore/iPhone5.5/Frame 1.png](promotional/AppStore/iPhone5.5/Frame 1.png)
- [promotional/AppStore/iPhone5.5/Frame 2.png](promotional/AppStore/iPhone5.5/Frame 2.png)
- [promotional/AppStore/iPhone5.5/Frame 3.png](promotional/AppStore/iPhone5.5/Frame 3.png)
- [promotional/AppStore/iPhone5.5/Frame 4.png](promotional/AppStore/iPhone5.5/Frame 4.png)
- [promotional/AppStore/iPhone5.5/Frame 5.png](promotional/AppStore/iPhone5.5/Frame 5.png)
- [promotional/GitHub/SocialPreviewGitHub.png](promotional/GitHub/SocialPreviewGitHub.png)
- [promotional/material-apps-feature/material-apps-feature.png](promotional/material-apps-feature/material-apps-feature.png)
- [promotional/store-banners/app-store-badge.png](promotional/store-banners/app-store-badge.png)
- [promotional/store-banners/github-badge.png](promotional/store-banners/github-badge.png)
- [promotional/store-banners/google-play-badge.png](promotional/store-banners/google-play-badge.png)
- [promotional/store-banners/pwa-badge.png](promotional/store-banners/pwa-badge.png)
- [promotional/youtube-promo/playbutton-overlay.png](promotional/youtube-promo/playbutton-overlay.png)
- [promotional/youtube-promo/thumbnail-oss.png](promotional/youtube-promo/thumbnail-oss.png)
- [promotional/youtube-promo/thumbnail-year-best.png](promotional/youtube-promo/thumbnail-year-best.png)
- [promotional/youtube-promo/thumbnail.png](promotional/youtube-promo/thumbnail.png)

</details>



## Purpose and Scope
This page covers the repository infrastructure, marketing and store assets, GitHub issue templates, continuous integration workflows, documentation (`README.md`), and the application's runtime inspection and metadata presentation layer (`AboutPage`). These components ensure standardized contributions, automated deployments across platforms, and clear runtime versioning and developer credits.

---

## 1. Repository Assets & Promotional Collateral
The Cashew codebase includes a dedicated `promotional/` directory containing graphics, store banners, device frames, review thumbnails, and badges used for documentation and official store listings.

| Asset Category | Directory / File Path | Description |
| :--- | :--- | :--- |
| Store Badges | `promotional/store-banners/` | Contains `app-store-badge.png`, `google-play-badge.png` [promotional/store-banners/google-play-badge.png:1-47](), `github-badge.png` [promotional/store-banners/github-badge.png:1-40](), and `pwa-badge.png` [promotional/store-banners/pwa-badge.png:1-66]() |
| Device Frames | `promotional/AppStore/` | iPad (`Tablet Frame 1.png` [promotional/AppStore/iPad/Tablet Frame 1.png:1-29](), `Tablet Frame 2.png` [promotional/AppStore/iPad/Tablet Frame 2.png:1-29](), etc.) and iPhone mockup templates |
| Social Preview | `promotional/GitHub/SocialPreviewGitHub.png` | Banner image rendered for GitHub repository social sharing |
| Video Thumbnails | `promotional/youtube-promo/` | Review and feature thumbnails (`thumbnail.png`, `thumbnail-oss.png`) referenced in documentation |

Sources: `README.md:1-139`, `promotional/store-banners/google-play-badge.png:1-47`, `promotional/store-banners/pwa-badge.png:1-66`, `promotional/store-banners/github-badge.png:1-40`, `promotional/AppStore/iPad/Tablet Frame 1.png:1-29`

---

## 2. GitHub Workflows, Issue Templates & CI/CD
Standardized contribution channels and automated pull request validations are maintained via GitHub configuration files under `.github/`.

### Issue Templates
Standardized forms enforce issue structure for bugs, feature requests, and questions:
- `.github/ISSUE_TEMPLATE/feature-request.md` [.github/ISSUE_TEMPLATE/feature-request.md:1-25](): Defines YAML frontmatter (`name: Feature Request`, `labels: enhancement`) and prompts users for problem description, desired solution, alternatives, and feature overload context.
- `.github/ISSUE_TEMPLATE/question.md` [.github/ISSUE_TEMPLATE/question.md:1-15](): Gathers questions with predefined labels and support email routing.
- `.github/ISSUE_TEMPLATE/bug-report.md`: Captures reproduction steps, environment details, and logs.

### CI/CD Workflows
Automation scripts handle deployment previews. For example, `.github/workflows/firebase-hosting-pull-request.yml` coordinates continuous integration builds and deploys temporary hosting previews on pull requests.

```mermaid
graph TD
    PR["GitHubPullRequest"] --> WF["firebase-hosting-pull-request.yml"]
    WF --> Build["FlutterWebBuild"]
    Build --> Deploy["FirebaseHostingPreview"]
    
    Issue["UserIssueSubmission"] --> FR[".github/ISSUE_TEMPLATE/feature-request.md"]
    Issue --> QR[".github/ISSUE_TEMPLATE/question.md"]
    Issue --> BR[".github/ISSUE_TEMPLATE/bug-report.md"]
    FR --> GhRepo["GitHubRepository"]
    QR --> GhRepo
    BR --> GhRepo

    style WF fill:none,stroke:#000,stroke-width:2px
    style FR fill:none,stroke:#000,stroke-width:2px
    style QR fill:none,stroke:#000,stroke-width:2px
    style BR fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: GitHub Infrastructure & Workflow Integration Flow bridging issue submission templates to CI/CD pipelines.*

Sources: `.github/ISSUE_TEMPLATE/feature-request.md:1-26`, `.github/ISSUE_TEMPLATE/question.md:1-15`, `.github/workflows/firebase-hosting-pull-request.yml`

---

## 3. Project Documentation & README
The project entry point is `README.md`, which serves as the primary landing page for open-source contributors and users. It aggregates badges, architectural summaries, and feature lists.

Key sections within `README.md` [README.md:1-139]() include:
- **Header & Badges**: Centralized app icon and clickable destination links for iOS App Store, Google Play, GitHub Releases, and Progressive Web App (PWA) deployment [README.md:1-26]().
- **Editorial & Media Features**: Highlights YouTube review features, Google Play "New Apps We Love" editorial placement, and inclusion in the Material You application list [README.md:48-100]().
- **Core Feature Overviews**: Summarizes Budget Management, Transaction Management, Financial Flexibility, Security (Biometric Lock, Google Login), and User Experience design principles [README.md:111-139]().

Sources: `README.md:1-139`

---

## 4. About Page, Changelog & Debug Integration
The `AboutPage` widget (`budget/lib/pages/aboutPage.dart`) displays application metadata, versioning strings, lead developer contacts, database authorship credits, and secure debug hooks.

### Implementation Details
- **Dynamic Theming**: Container styling adapts dynamically based on the user's `materialYou` preference, utilizing `dynamicPastel(...)` or fallback accent colors [budget/lib/pages/aboutPage.dart:39-45]().
- **Version String & Debug Trigger**: The app version is rendered via `getVersionString()` [budget/lib/pages/aboutPage.dart:86-91](). A long-press gesture on the application title checks `allowDebugFlags` and navigates to the `DebugPage` [budget/lib/pages/aboutPage.dart:61-69]().
- **Contact Actions**: Tappable team cards utilize `openUrl('mailto:dapperappdeveloper@gmail.com')` and `copyToClipboard(...)` for direct communication [budget/lib/pages/aboutPage.dart:114-120]().

```mermaid
graph TD
    User["UserInteraction"] --> AP["AboutPage (aboutPage.dart)"]
    AP --> CheckSettings["appStateSettings['materialYou']"]
    CheckSettings --> DynamicStyle["dynamicPastel(...)"]
    AP --> AppTitle["Title Tappable Widget"]
    AppTitle --> CheckDebug{"allowDebugFlags == true?"}
    CheckDebug -- Yes --> PushDebug["pushRoute(context, DebugPage())"]
    CheckDebug -- No --> Ignore["No Action"]
    AP --> DevEmail["Lead Developer Tappable Card"]
    DevEmail --> OpenMail["openUrl('mailto:dapperappdeveloper@gmail.com')"]
    DevEmail --> CopyClip["copyToClipboard(...)"]

    style AP fill:none,stroke:#000,stroke-width:2px
    style CheckSettings fill:none,stroke:#000,stroke-width:2px
    style PushDebug fill:none,stroke:#000,stroke-width:2px
    style OpenMail fill:none,stroke:#000,stroke-width:2px
```
*Figure 2: `AboutPage` State and Navigation Flow detailing user interactions, debug gating, and platform communication routines.*

Sources: `budget/lib/pages/aboutPage.dart:29-154`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [budget/assets/translations/generated/ar.json](budget/assets/translations/generated/ar.json)
- [budget/assets/translations/generated/bn.json](budget/assets/translations/generated/bn.json)
- [budget/assets/translations/generated/en.json](budget/assets/translations/generated/en.json)
- [budget/assets/translations/generated/fil.json](budget/assets/translations/generated/fil.json)
- [budget/assets/translations/generated/he.json](budget/assets/translations/generated/he.json)
- [budget/assets/translations/generated/id.json](budget/assets/translations/generated/id.json)
- [budget/assets/translations/generated/ja.json](budget/assets/translations/generated/ja.json)
- [budget/assets/translations/generated/ro.json](budget/assets/translations/generated/ro.json)
- [budget/assets/translations/generated/ta.json](budget/assets/translations/generated/ta.json)
- [budget/assets/translations/generated/tr.json](budget/assets/translations/generated/tr.json)
- [budget/assets/translations/generated/uk.json](budget/assets/translations/generated/uk.json)
- [budget/assets/translations/generated/ur.json](budget/assets/translations/generated/ur.json)
- [budget/lib/database/tables.dart](budget/lib/database/tables.dart)
- [budget/lib/functions.dart](budget/lib/functions.dart)
- [budget/lib/main.dart](budget/lib/main.dart)
- [budget/lib/pages/addTransactionPage.dart](budget/lib/pages/addTransactionPage.dart)
- [budget/lib/pages/debugPage.dart](budget/lib/pages/debugPage.dart)
- [budget/lib/pages/settingsPage.dart](budget/lib/pages/settingsPage.dart)
- [budget/lib/struct/defaultPreferences.dart](budget/lib/struct/defaultPreferences.dart)
- [budget/lib/widgets/accountAndBackup.dart](budget/lib/widgets/accountAndBackup.dart)
- [budget/lib/widgets/framework/pageFramework.dart](budget/lib/widgets/framework/pageFramework.dart)
- [budget/lib/widgets/navigationFramework.dart](budget/lib/widgets/navigationFramework.dart)
- [budget/lib/widgets/navigationSidebar.dart](budget/lib/widgets/navigationSidebar.dart)
- [budget/lib/widgets/showChangelog.dart](budget/lib/widgets/showChangelog.dart)
- [budget/pubspec.lock](budget/pubspec.lock)
- [budget/pubspec.yaml](budget/pubspec.yaml)

</details>



## Purpose and Scope

This page defines codebase-specific terms, jargon, abbreviations, and domain concepts utilized across the Cashew budgeting application. It serves as a technical reference linking high-level business logic and user-facing terminology to their precise implementations, database schemas, and class definitions within the codebase.

Sources: [`budget/lib/database/tables.dart:1-50`]()

---

## Core Domain Entities

### Wallet (`TransactionWallet`)
A `TransactionWallet` represents a distinct financial account or container holding funds (e.g., checking account, credit card, cash wallet). Wallets manage individual currencies, decimal precision, and initial balances.
- **Code Entity:** `TransactionWallet` table defined in `budget/lib/database/tables.dart`.
- **Related Classes:** Managed via `AccountsPage` and visualized in `WalletDetailsPage`.

Sources: [`budget/lib/database/tables.dart:1-20`]()

### Objective (`Objective`)
An `Objective` represents a financial target or loan tracked by the user. Objectives are categorized by `ObjectiveType`, supporting savings goals (`ObjectiveType.goal`) and debts/loans (`ObjectiveType.loan`).
- **Code Entity:** `Objective` table and `ObjectiveType` enum.
- **Related Classes:** `AddObjectivePage`, `ObjectivesListPage`.

Sources: [`budget/lib/database/tables.dart:52-56`]()

### Associated Title (`TransactionAssociatedTitle`)
An associated title maps a transaction title string to a specific category or subcategory, enabling automated categorization and matching when new transactions are parsed or entered.
- **Code Entity:** `TransactionAssociatedTitle` table.
- **Related Classes:** `EditAssociatedTitlesPage`.

Sources: [`budget/lib/database/tables.dart:220-225`]()

### Transaction Special Types (`TransactionSpecialType`)
An enum defining specialized behavioral behaviors for transactions beyond standard income and expenses.
- **Values:** `upcoming`, `subscription`, `repetitive`, `credit` (lent/owed), `debt` (borrowed/owe).
- **Code Entity:** `TransactionSpecialType` enum.

Sources: [`budget/lib/database/tables.dart:44-50`]()

### Paid Status (`PaidStatus`)
Tracks whether a scheduled, recurring, or upcoming transaction has been realized or skipped.
- **Values:** `paid`, `notPaid`, `skipped`.
- **Code Entity:** `PaidStatus` enum.

Sources: [`budget/lib/database/tables.dart:67-71`]()

```mermaid
graph TD
    A["NaturalLanguage:Wallet"] --> B["CodeClass:TransactionWallet"]
    C["NaturalLanguage:Goal/Loan"] --> D["CodeClass:Objective"]
    E["NaturalLanguage:Auto-Categorization"] --> F["CodeClass:TransactionAssociatedTitle"]
    G["NaturalLanguage:Recurring/Debt"] --> H["CodeEnum:TransactionSpecialType"]
    
    subgraph "Database Schema Layer"
        B
        D
        F
    end
```
Sources: [`budget/lib/database/tables.dart:44-71`]()

---

## Financial & Budgeting Concepts

### Budget Transaction Filters (`BudgetTransactionFilters`)
Rules that determine which transactions contribute to a budget's calculated spending limit. Filters include exclusions or inclusions for income, debt, balance corrections, and nesting within other budgets or objectives.
- **Code Entity:** `BudgetTransactionFilters` enum and `isFilterSelectedWithDefaults()` utility.

Sources: [`budget/lib/database/tables.dart:76-118`]()

### Balance Correction
A transaction or adjustment mechanism used to reconcile wallet balances with actual bank statements without skewing normal category spending totals. Controlled via `includeBalanceCorrection`.
- **Code Entity:** `BudgetTransactionFilters.includeBalanceCorrection`.

Sources: [`budget/lib/database/tables.dart:83-106`]()

```mermaid
graph TD
    A["Budget Evaluation Logic"] --> B["isFilterSelectedWithDefaults"]
    B --> C["BudgetTransactionFilters.includeIncome"]
    B --> D["BudgetTransactionFilters.includeDebtAndCredit"]
    B --> E["BudgetTransactionFilters.includeBalanceCorrection"]
    
    subgraph "Filtering Rules"
        C
        D
        E
    end
```
Sources: [`budget/lib/database/tables.dart:99-118`]()

---

## Configuration & Architecture Infrastructure

### `appStateSettings`
A global runtime configuration map storing user preferences loaded from local persistence (`SharedPreferences`), controlling themes, feature flags, default wallets, and UI toggles.
- **Code Entity:** `appStateSettings` global variable initialized in `main.dart` with defaults from `getDefaultPreferences()`.

Sources: [`budget/lib/struct/defaultPreferences.dart:16-30`]() [`budget/lib/main.dart:51-57`](), [`budget/lib/struct/settings.dart:1-20`]()

### Drift
The reactive persistence library and Object-Relational Mapping (ORM) framework used for managing the underlying SQLite database, schema migrations, and type-safe query streams.
- **Code Entity:** `drift` package dependency and database instance.

Sources: [`budget/pubspec.yaml:34-37`]() [`budget/lib/database/tables.dart:17-27`]()

### Material You
Google's dynamic color-theming engine (`dynamic_color` / `system_theme`) that extracts color palettes from the host operating system's wallpaper to style the application UI.
- **Code Entity:** `materialYou` configuration flag in `getDefaultPreferences()`.

Sources: [`budget/lib/struct/defaultPreferences.dart:155-156`]() [`budget/lib/main.dart:117-120`]()

```mermaid
graph TD
    A["User Preferences & Flags"] --> B["appStateSettings"]
    C["SQLite Database & ORM"] --> D["Drift Framework"]
    E["Dynamic OS Theming"] --> F["Material You / system_theme"]
    
    subgraph "Infrastructure Layer"
        B
        D
        F
    end
```
Sources: [`budget/pubspec.yaml:34-37`](), [`budget/lib/struct/defaultPreferences.dart:16-30`](), [`budget/lib/main.dart:51-57`]()