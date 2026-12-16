<!-- source: DeepWiki mcp.deepwiki.com · repo TNT-Likely/BeeCount · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [android/app/src/main/AndroidManifest.xml](android/app/src/main/AndroidManifest.xml)
- [ios/Podfile.lock](ios/Podfile.lock)
- [lib/main.dart](lib/main.dart)
- [lib/pages/settings/about_page.dart](lib/pages/settings/about_page.dart)
- [pubspec.lock](pubspec.lock)
- [pubspec.yaml](pubspec.yaml)

</details>



This document provides a high-level introduction to BeeCount, a cross-platform personal finance management application. It covers the application's purpose, core architecture, technology stack, and key subsystems. For detailed information about specific subsystems, refer to the specialized pages: [Internationalization System](#2), [Application Architecture](#3), [Data Layer](#4), [User Interface](#5), [AI and Automation Features](#6), [Cloud Synchronization](#7), and [Build and Deployment](#8).

---

## What is BeeCount?

BeeCount is an open-source, privacy-focused personal finance tracking application built with Flutter. The application's core differentiator is **data sovereignty**: users can choose where their financial data is stored (local-only, iCloud, self-hosted Supabase, WebDAV NAS, or S3-compatible storage), ensuring developers cannot access user data.

**Key Characteristics**:
- **Offline-first architecture**: All features work without network connectivity
- **Multi-platform**: iOS (15.5+), Android (5.0+), HarmonyOS (5.0+)
- **AI-powered automation**: OCR receipt scanning, voice billing, screenshot monitoring
- **Self-hosted cloud options**: iCloud, Supabase, WebDAV, S3 protocol
- **Open source**: Business Source License (free for personal use)

Sources: [README.md:1-90](), [README_EN.md:1-83]()

---

## Core Philosophy and Design Principles

BeeCount's architecture reflects three foundational principles:

| Principle | Implementation | Code Reference |
|-----------|----------------|----------------|
| **Data Sovereignty** | Users control where data is stored; repository abstraction allows runtime switching between local and cloud backends | [lib/data/repository/base_repository.dart]() |
| **Offline-First** | SQLite (`BeeDatabase`) provides full functionality without network; cloud sync is optional | [lib/data/db.dart]() |
| **Privacy by Design** | No analytics, no tracking, no developer access to user data; cloud backends are user-configured | [README.md:161-173]() |

The application enforces these principles through:
- Repository pattern with `AppMode` switching ([lib/providers/cloud_mode_providers.dart]())
- Local persistence as the primary data source ([lib/data/repository/local_repository.dart]())
- User-controlled cloud configurations ([lib/models/cloud_config.dart]())

Sources: [README.md:59-90](), [lib/providers/cloud_mode_providers.dart](), [lib/data/repository/base_repository.dart]()

---

## Technology Stack

```mermaid
graph TD
    subgraph "Frontend Framework"
        Flutter["Flutter 3.27.3<br/>Dart 3.6+"]
    end
    
    subgraph "State Management"
        Riverpod["Riverpod 2.5.1<br/>Providers & Notifiers"]
    end
    
    subgraph "Local Persistence"
        Drift["Drift 2.20.2<br/>SQLite ORM"]
        SQLite["sqlite3_flutter_libs<br/>Native SQLite"]
        SharedPrefs["SharedPreferences<br/>Settings Cache"]
    end
    
    subgraph "Cloud Backends"
        Supabase["supabase_flutter 2.5.6<br/>Postgres + Storage"]
        CloudSync["flutter_cloud_sync<br/>Abstraction Layer"]
        WebDAV["flutter_cloud_sync_webdav"]
        iCloud["flutter_cloud_sync_icloud"]
        S3["flutter_cloud_sync_s3"]
    end
    
    subgraph "AI Services"
        AIKit["flutter_ai_kit<br/>Unified Interface"]
        Zhipu["flutter_ai_kit_zhipu<br/>GLM-4 Models"]
        TFLite["flutter_ai_kit_tflite<br/>Local OCR"]
        MLKit["google_mlkit_text_recognition<br/>OCR Engine"]
    end
    
    subgraph "UI Components"
        Material["Material Design 3"]
        Charts["fl_chart 0.68.0<br/>Analytics Visualization"]
        L10n["AppLocalizations<br/>3 Languages"]
    end
    
    Flutter --> Riverpod
    Flutter --> Material
    Flutter --> L10n
    
    Riverpod --> Drift
    Riverpod --> CloudSync
    Riverpod --> AIKit
    
    Drift --> SQLite
    
    CloudSync --> Supabase
    CloudSync --> WebDAV
    CloudSync --> iCloud
    CloudSync --> S3
    
    AIKit --> Zhipu
    AIKit --> TFLite
    TFLite --> MLKit
    
    Charts --> Material
```

**Core Dependencies**:
- **flutter_riverpod**: Reactive state management with provider chains
- **drift**: Type-safe SQL queries with automatic schema migrations
- **supabase_flutter**: Cloud authentication and storage (optional)
- **google_mlkit_text_recognition**: On-device OCR for receipt scanning
- **intl**: Number/date formatting with locale support

Sources: [pubspec.yaml:1-127](), [pubspec.lock:1-902]()

---

## Application Architecture

BeeCount follows a layered architecture with clear separation of concerns:

```mermaid
graph TB
    subgraph "Entry & Initialization"
        main["main.dart<br/>main()"]
        MainApp["MainApp<br/>ConsumerWidget"]
        SplashPage["SplashPage<br/>Initialization Screen"]
        WelcomePage["WelcomePage<br/>First-time Setup"]
    end
    
    subgraph "Application Layer"
        BeeApp["BeeApp<br/>Main Navigation"]
        HomePage["HomePage<br/>Transaction List"]
        AnalyticsPage["AnalyticsPage<br/>Charts & Reports"]
        MinePage["MinePage<br/>Settings Hub"]
    end
    
    subgraph "State Management Layer"
        appModeProvider["appModeProvider<br/>AppMode Switch"]
        repositoryProvider["repositoryProvider<br/>BaseRepository"]
        currentLedgerIdProvider["currentLedgerIdProvider<br/>Active Ledger"]
        themeProviders["themeModeProvider<br/>primaryColorProvider"]
    end
    
    subgraph "Business Logic Layer"
        BillCreationService["BillCreationService<br/>Transaction Creation"]
        AIServices["AI Services<br/>OCR, Voice, Chat"]
        CloudSyncServices["Cloud Sync Services<br/>Multi-provider Sync"]
        ExportService["Export/Import Services<br/>CSV, YAML Config"]
    end
    
    subgraph "Data Access Layer"
        BaseRepository["BaseRepository<br/>Interface"]
        LocalRepository["LocalRepository<br/>Drift Queries"]
        CloudRepository["CloudRepository<br/>Supabase API"]
    end
    
    subgraph "Persistence Layer"
        BeeDatabase["BeeDatabase<br/>Drift Tables"]
        SQLiteDB[("SQLite Database<br/>14 Tables<br/>Schema v14")]
        SharedPreferences["SharedPreferences<br/>Settings KV Store"]
    end
    
    main --> MainApp
    MainApp --> SplashPage
    MainApp --> WelcomePage
    MainApp --> BeeApp
    
    BeeApp --> HomePage
    BeeApp --> AnalyticsPage
    BeeApp --> MinePage
    
    HomePage -.watches.-> repositoryProvider
    HomePage -.watches.-> currentLedgerIdProvider
    BeeApp -.watches.-> themeProviders
    
    BillCreationService --> repositoryProvider
    AIServices --> BillCreationService
    CloudSyncServices --> repositoryProvider
    
    repositoryProvider --> appModeProvider
    appModeProvider -->|local mode| LocalRepository
    appModeProvider -->|cloud mode| CloudRepository
    
    LocalRepository --> BeeDatabase
    CloudRepository --> SupabaseClient
    BeeDatabase --> SQLiteDB
    
    themeProviders --> SharedPreferences
    appModeProvider --> SharedPreferences
```

**Initialization Sequence** ([lib/main.dart:30-111]()):
1. `WidgetsFlutterBinding.ensureInitialized()` - Flutter framework initialization
2. `NotificationFactory.initializeTimeZone()` - Timezone data for reminders
3. `HomeWidget.setAppGroupId()` - iOS widget data sharing (line 46)
4. Notification service initialization (line 54-59)
5. `_restoreUserReminder()` - Restore reminder settings from SharedPreferences (line 62)
6. `ReminderMonitorService().startMonitoring()` - Background reminder monitoring (line 66)
7. `_initializeAppMode()` - Load `AppMode` (local/cloud) from SharedPreferences (line 76)
8. `_autoMigrateToV2()` - Database schema migrations (line 83)
9. `WidgetManager.registerCallback()` - Home screen widget callbacks (line 90)
10. `runApp(ProviderScope(...))` - Start Flutter app with Riverpod (line 106)

**Runtime State Flow**:
- UI components watch Riverpod providers (e.g., `ref.watch(repositoryProvider)`)
- Providers compute derived state and trigger rebuilds
- User actions call service methods (e.g., `BillCreationService.createTransaction()`)
- Services interact with repositories through `BaseRepository` interface
- Repositories persist to `BeeDatabase` (local) or cloud backend

Sources: [lib/main.dart:30-111](), [lib/app.dart](), [lib/providers.dart]()

---

## Data Architecture: Dual-Mode Repository Pattern

BeeCount's data layer supports both local-only and cloud-synchronized operation through the repository pattern:

```mermaid
graph LR
    subgraph "UI Components"
        HomePage["HomePage"]
        TransactionEditor["TransactionEditorPage"]
    end
    
    subgraph "Riverpod Providers"
        repositoryProvider["repositoryProvider<br/>Ref.watch()"]
        appModeProvider["appModeProvider<br/>StateNotifier"]
    end
    
    subgraph "Repository Abstraction"
        BaseRepository["BaseRepository<br/>Abstract Interface"]
    end
    
    subgraph "Local Implementation"
        LocalRepository["LocalRepository<br/>Drift Queries"]
        BeeDatabase["BeeDatabase<br/>14 Tables"]
    end
    
    subgraph "Cloud Implementation"
        CloudRepository["CloudRepository<br/>HTTP + Realtime"]
        SupabaseClient["Supabase Client<br/>Postgres + Storage"]
    end
    
    subgraph "Sync Layer"
        TransactionsSyncManager["TransactionsSyncManager<br/>Background Sync"]
    end
    
    HomePage --> repositoryProvider
    TransactionEditor --> repositoryProvider
    
    repositoryProvider --> appModeProvider
    appModeProvider -->|AppMode.local| LocalRepository
    appModeProvider -->|AppMode.cloud| CloudRepository
    
    LocalRepository -.implements.-> BaseRepository
    CloudRepository -.implements.-> BaseRepository
    
    LocalRepository --> BeeDatabase
    CloudRepository --> SupabaseClient
    
    BeeDatabase <-.bidirectional sync.-> TransactionsSyncManager
    TransactionsSyncManager <-.sync.-> SupabaseClient
```

**Repository Interface** (`BaseRepository`):
- Defines CRUD operations for all entities (transactions, categories, accounts, ledgers)
- Returns `Stream<List<T>>` for reactive UI updates
- Both `LocalRepository` and `CloudRepository` implement the same interface

**Mode Switching** (`AppMode`):
- Enum values: `AppMode.local`, `AppMode.cloud`
- Stored in SharedPreferences: `prefs.getString('app_mode')`
- Changes trigger repository re-initialization via `appModeProvider.notifier.switchMode()`
- UI automatically rebuilds when mode changes (Riverpod reactivity)

**Database Schema** (`BeeDatabase`):
- 14 tables managed by Drift ORM (see [Database Schema and Models](#4.1))
- Schema version 14 (automatic migrations via `MigrationService`)
- Tables: `transactions`, `categories`, `accounts`, `ledgers`, `budgets`, `tags`, `recurring_transactions`, etc.

Sources: [lib/data/repository/base_repository.dart](), [lib/data/repository/local_repository.dart](), [lib/data/repository/cloud_repository.dart](), [lib/providers/cloud_mode_providers.dart]()

---

## Key Subsystems

BeeCount is composed of several major subsystems, each responsible for distinct functionality:

| Subsystem | Purpose | Entry Point | Documentation |
|-----------|---------|-------------|---------------|
| **Internationalization** | 3-language support (en, zh, zh_TW) with 400+ strings | `AppLocalizations` | [Page 2](#2) |
| **Application Core** | Navigation, initialization, theme management | `BeeApp`, `main.dart` | [Page 3](#3) |
| **Data Persistence** | SQLite database, repository pattern, migrations | `BeeDatabase`, `BaseRepository` | [Page 4](#4) |
| **User Interface** | Pages, widgets, transaction input, analytics | `HomePage`, `TransactionEditorPage` | [Page 5](#5) |
| **AI & Automation** | OCR, voice billing, chat assistant, screenshot monitoring | `AIBillingService`, `OCRService` | [Page 6](#6) |
| **Cloud Sync** | Multi-provider sync (Supabase, WebDAV, iCloud, S3) | `CloudSyncService`, `TransactionsSyncManager` | [Page 7](#7) |
| **Build & Deployment** | CI/CD, multi-platform builds, distribution | `.github/workflows/release.yml` | [Page 8](#8) |

**Subsystem Interactions**:
- **AI → Data**: AI services call `BillCreationService` to create transactions
- **Cloud Sync → Data**: `TransactionsSyncManager` syncs `BeeDatabase` with cloud backends
- **UI → Data**: Pages watch `repositoryProvider` for reactive updates
- **Localization → All**: `AppLocalizations` provides translated strings to all layers

Sources: [README.md:143-232](), [lib/app.dart](), [lib/main.dart:30-111]()

---

## Application Startup Flow

```mermaid
sequenceDiagram
    participant User
    participant main.dart
    participant ProviderContainer
    participant appModeProvider
    participant SharedPreferences
    participant BeeDatabase
    participant MainApp
    participant SplashPage
    participant BeeApp
    
    User->>main.dart: Launch App
    
    main.dart->>main.dart: WidgetsFlutterBinding.ensureInitialized()
    main.dart->>main.dart: NotificationFactory.initializeTimeZone()
    main.dart->>main.dart: HomeWidget.setAppGroupId()
    main.dart->>main.dart: NotificationFactory.getInstance().initialize()
    main.dart->>main.dart: _restoreUserReminder()
    main.dart->>SharedPreferences: getBool('reminder_enabled')
    SharedPreferences-->>main.dart: true/false
    
    main.dart->>main.dart: ReminderMonitorService().startMonitoring()
    
    main.dart->>ProviderContainer: Create container
    
    main.dart->>main.dart: _initializeAppMode(container)
    main.dart->>SharedPreferences: getString('app_mode')
    SharedPreferences-->>main.dart: 'local' or 'cloud'
    main.dart->>appModeProvider: switchMode(mode)
    
    main.dart->>main.dart: _autoMigrateToV2()
    main.dart->>BeeDatabase: Create instance
    main.dart->>BeeDatabase: Check migration status
    BeeDatabase-->>main.dart: Migration complete
    
    main.dart->>main.dart: WidgetManager.registerCallback()
    
    main.dart->>MainApp: runApp(ProviderScope(...))
    
    MainApp->>MainApp: Check shouldShowWelcomeProvider
    alt First Launch
        MainApp->>WelcomePage: Navigate
        WelcomePage->>User: Show welcome
    else Normal Launch
        MainApp->>SplashPage: Show splash
        SplashPage->>SplashPage: appSplashInitProvider
        SplashPage->>BeeDatabase: Initialize schema
        SplashPage->>BeeDatabase: Generate recurring transactions
        SplashPage->>MainApp: Set AppInitState.ready
        MainApp->>BeeApp: Navigate to main app
    end
```

**Key Initialization Steps**:

1. **Platform Setup** (lines 31-60 in main.dart):
   - Flutter bindings, timezone data, notifications
   - iOS-specific: App Group configuration for widget data sharing

2. **User Settings Restoration** (lines 62-187):
   - `_restoreUserReminder()`: Restore daily reminder settings
   - `_restoreScreenshotMonitor()`: Restore screenshot auto-billing (Android only)

3. **App Mode Initialization** (lines 220-243):
   - Read `app_mode` from SharedPreferences
   - Initialize `appModeProvider` before any database operations
   - Ensures `repositoryProvider` returns correct implementation

4. **Database Migrations** (lines 245-294):
   - `_autoMigrateToV2()`: Account independence migration (v1.15.0)
   - `_autoMigrateTransferTransactions()`: Transfer category migration (v2.7.1)

5. **Service Initialization**:
   - Widget callbacks for home screen widget updates
   - Screenshot monitoring service (Android)
   - Image share handler for billing from photos
   - URL listener for App Links (deep linking)

6. **App Launch** (lines 365-502):
   - Check `shouldShowWelcomeProvider` for first-run experience
   - Display `SplashPage` during async initialization
   - `appSplashInitProvider` performs database setup
   - Transition to `BeeApp` main navigation

Sources: [lib/main.dart:30-354](), [lib/pages/auth/splash_page.dart](), [lib/pages/auth/welcome_page.dart]()

---

## Multi-Platform Support

BeeCount targets three platforms with platform-specific adaptations:

| Platform | Version Support | Build Configuration | Platform-Specific Features |
|----------|----------------|---------------------|---------------------------|
| **iOS** | iOS 15.5+ | `ios/` directory, Podfile | iCloud Drive sync, TestFlight distribution, App Store signing |
| **Android** | Android 5.0+ (API 21+) | `android/` directory, Gradle | Screenshot monitoring, accessibility service, APK direct install |
| **HarmonyOS** | HarmonyOS 5.0+ | Separate repository | Native HarmonyOS SDK (planned) |

**Platform Abstractions**:
- **Cloud Sync**: `flutter_cloud_sync_icloud` uses iOS-only APIs (CloudKit)
- **Screenshot Monitoring**: Android-only via `ScreenshotMonitorService`
- **Notifications**: `flutter_local_notifications` with platform-specific channels

**Build Artifacts** (see [Build and Deployment](#8)):
- **iOS**: Signed IPA (App Store/TestFlight), unsigned IPA (dev), simulator build
- **Android**: APK (direct install), AAB (Google Play)
- **HarmonyOS**: Separate codebase at [beecount-openharmony](https://github.com/TNT-Likely/beecount-openharmony)

**Platform Detection**:
```dart
import 'dart:io' show Platform;

if (Platform.isIOS) {
  await HomeWidget.setAppGroupId('group.com.tntlikely.beecount');
}

if (Platform.isAndroid) {
  _setupImageShareHandler(container);
}
```

Sources: [lib/main.dart:46-101](), [android/app/src/main/AndroidManifest.xml:1-155](), [ios/Podfile.lock:1-361]()

---

## Feature Highlights

**Core Financial Features**:
- Multi-ledger management with independent accounts
- Hierarchical categories (2-level depth)
- Account transfers with automatic balance updates
- Budget tracking (category and total budgets)
- Recurring transactions (daily/weekly/monthly/yearly)
- Tag system with color coding

**AI & Automation** (see [AI and Automation Features](#6)):
- OCR receipt scanning (MLKit + TFLite + GLM-4 enhancement)
- Voice billing via speech-to-text
- AI chat assistant for conversational billing
- Screenshot auto-billing (Android accessibility service)
- 5 execution strategies (local-first, cloud-first, local-only, cloud-only, cost-optimized)

**Data Management** (see [Data Layer](#4)):
- CSV import/export (Alipay, WeChat Pay, custom formats)
- YAML configuration export (ledgers, categories, accounts, budgets)
- Attachment management (receipt images)
- Batch operations (delete, category migration)

**Cloud Sync** (see [Cloud Synchronization](#7)):
- iCloud Drive (iOS, zero-config)
- Supabase (free tier, RLS security)
- WebDAV (NAS/Nextcloud/ownCloud)
- S3 protocol (Cloudflare R2, AWS S3, MinIO)

**Analytics & Reporting** (see [User Interface](#5)):
- Category ranking charts
- Monthly/annual reports with shareable posters
- Trend analysis with date filtering
- Real-time statistics (income, expense, balance)

Sources: [README.md:143-232](), [README_EN.md:135-224]()

---

## Localization Strategy

BeeCount supports 3 languages with comprehensive coverage:

| Language | Locale Code | String Count | Coverage |
|----------|-------------|--------------|----------|
| English | `en` | 400+ | 100% |
| Simplified Chinese | `zh` | 400+ | 100% |
| Traditional Chinese | `zh_TW` | 400+ | 100% |

**Localization Architecture**:
- ARB files in `lib/l10n/` (app_en.arb, app_zh.arb, app_zh_TW.arb)
- Generated classes: `AppLocalizations`, `AppLocalizationsEn`, `AppLocalizationsZh`
- Code generation via `flutter gen-l10n` (configured in pubspec.yaml)

**Feature-Specific String Organization** (see [Internationalization System](#2)):
- Common UI elements (buttons, navigation, weekdays)
- Financial terms (income, expense, balance, transfer)
- AI features (OCR, voice, chat prompts)
- Cloud sync states (8 distinct sync statuses)
- Import system (3 source types with specialized terminology)

**Usage in Code**:
```dart
import 'package:beecount/l10n/app_localizations.dart';

final l10n = AppLocalizations.of(context);
Text(l10n.appTitle);  // "BeeCount" in all languages
Text(l10n.homePageTitle);  // "Home", "首页", "首頁"
```

Sources: [lib/l10n/](), [lib/main.dart:477-488](), [README.md:218-230]()

---

## Development and Distribution

**Development Environment**:
- Flutter SDK 3.27.3+
- Dart 3.6+
- Build runner for code generation: `dart run build_runner build --delete-conflicting-outputs`

**CI/CD Pipeline** (see [Build and Deployment](#8)):
- GitHub Actions workflow: `.github/workflows/release.yml`
- Parallel Android/iOS builds on tag push
- Automated signing (Android keystore, iOS certificates)
- Distribution to App Store, TestFlight, Google Play, GitHub Releases

**Distribution Channels**:
- **iOS**: App Store (id6754611670), TestFlight public beta
- **Android**: Google Play, direct APK via GitHub Releases, in-app updates
- **HarmonyOS**: Separate repository (planned store distribution)

**Update Mechanisms**:
- iOS/Google Play: Automatic store updates
- Android APK: In-app update checker (`UpdateService.checkUpdateWithUI()`)

Sources: [lib/pages/settings/about_page.dart:166-231](), [README.md:466-494](), [pubspec.yaml:1-127]()

---

## Summary

BeeCount is a privacy-focused, offline-first personal finance application with the following architectural characteristics:

1. **Layered Architecture**: Clear separation of UI, state management, business logic, and data access layers
2. **Repository Pattern**: Unified interface for local (Drift/SQLite) and cloud (Supabase/WebDAV/iCloud/S3) data sources
3. **Reactive State Management**: Riverpod providers enable automatic UI updates and dependency injection
4. **Modular Design**: AI services, cloud sync, and localization are independently developed subsystems
5. **Multi-Platform**: Flutter enables iOS/Android/HarmonyOS support with platform-specific optimizations

For detailed information about specific subsystems, continue to the specialized documentation pages.

Sources: [README.md:1-702](), [README_EN.md:1-706](), [lib/main.dart:1-504](), [pubspec.yaml:1-127]()

---

