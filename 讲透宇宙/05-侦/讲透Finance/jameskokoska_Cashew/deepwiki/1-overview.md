<!-- source: DeepWiki mcp.deepwiki.com · repo jameskokoska/Cashew · page 1 Overview · fetched 2026-11-12 -->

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

