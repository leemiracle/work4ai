<!-- source: DeepWiki mcp.deepwiki.com · repo we-promise/sure · page 11 Client Applications · fetched 2026-11-12 -->

# Client Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobile/.gitignore](mobile/.gitignore)
- [mobile/README.md](mobile/README.md)
- [mobile/android/app/src/main/java/io/flutter/plugins/GeneratedPluginRegistrant.java](mobile/android/app/src/main/java/io/flutter/plugins/GeneratedPluginRegistrant.java)
- [mobile/android/gradle/wrapper/gradle-wrapper.properties](mobile/android/gradle/wrapper/gradle-wrapper.properties)
- [mobile/android/settings.gradle](mobile/android/settings.gradle)
- [mobile/docs/TECHNICAL_GUIDE.md](mobile/docs/TECHNICAL_GUIDE.md)
- [mobile/docs/iOS_TESTFLIGHT.md](mobile/docs/iOS_TESTFLIGHT.md)
- [mobile/ios/Flutter/AppFrameworkInfo.plist](mobile/ios/Flutter/AppFrameworkInfo.plist)
- [mobile/ios/Flutter/Debug.xcconfig](mobile/ios/Flutter/Debug.xcconfig)
- [mobile/ios/Flutter/Profile.xcconfig](mobile/ios/Flutter/Profile.xcconfig)
- [mobile/ios/Flutter/Release.xcconfig](mobile/ios/Flutter/Release.xcconfig)
- [mobile/ios/Podfile](mobile/ios/Podfile)
- [mobile/ios/Runner.xcodeproj/project.pbxproj](mobile/ios/Runner.xcodeproj/project.pbxproj)
- [mobile/ios/Runner.xcodeproj/xcshareddata/xcschemes/Runner.xcscheme](mobile/ios/Runner.xcodeproj/xcshareddata/xcschemes/Runner.xcscheme)
- [mobile/ios/Runner/GeneratedPluginRegistrant.h](mobile/ios/Runner/GeneratedPluginRegistrant.h)
- [mobile/ios/Runner/GeneratedPluginRegistrant.m](mobile/ios/Runner/GeneratedPluginRegistrant.m)
- [mobile/lib/main.dart](mobile/lib/main.dart)
- [mobile/lib/models/offline_transaction.dart](mobile/lib/models/offline_transaction.dart)
- [mobile/lib/models/transaction.dart](mobile/lib/models/transaction.dart)
- [mobile/lib/providers/auth_provider.dart](mobile/lib/providers/auth_provider.dart)
- [mobile/lib/providers/transactions_provider.dart](mobile/lib/providers/transactions_provider.dart)
- [mobile/lib/screens/backend_config_screen.dart](mobile/lib/screens/backend_config_screen.dart)
- [mobile/lib/screens/login_screen.dart](mobile/lib/screens/login_screen.dart)
- [mobile/lib/screens/settings_screen.dart](mobile/lib/screens/settings_screen.dart)
- [mobile/lib/services/api_config.dart](mobile/lib/services/api_config.dart)
- [mobile/lib/services/auth_service.dart](mobile/lib/services/auth_service.dart)
- [mobile/lib/services/biometric_service.dart](mobile/lib/services/biometric_service.dart)
- [mobile/lib/services/database_helper.dart](mobile/lib/services/database_helper.dart)
- [mobile/lib/services/offline_storage_service.dart](mobile/lib/services/offline_storage_service.dart)
- [mobile/lib/services/preferences_service.dart](mobile/lib/services/preferences_service.dart)
- [mobile/lib/services/sync_service.dart](mobile/lib/services/sync_service.dart)
- [mobile/lib/services/transactions_service.dart](mobile/lib/services/transactions_service.dart)
- [mobile/pubspec.lock](mobile/pubspec.lock)
- [mobile/pubspec.yaml](mobile/pubspec.yaml)
- [mobile/test/models/transaction_metadata_test.dart](mobile/test/models/transaction_metadata_test.dart)
- [mobile/test/services/transactions_service_test.dart](mobile/test/services/transactions_service_test.dart)
- [mobile/test/widgets/api_key_login_dialog_test.dart](mobile/test/widgets/api_key_login_dialog_test.dart)
- [mobile/web/favicon.png](mobile/web/favicon.png)

</details>



The Sure personal finance system provides native client applications for mobile (iOS and Android) and desktop (macOS) to complement the core web application. These clients offer platform-specific features like biometric security, native notifications, and offline-first capabilities.

This page provides a high-level overview of the client application landscape. For deep technical details, refer to the child pages:

- **[Mobile App (iOS & Android)](#11.1)** — Detailed Flutter architecture, design tokens, offline storage, and mobile-specific features like the transaction calendar.
- **[Mobile Authentication & API Integration](#11.2)** — OAuth 2.0 flows via Doorkeeper, mobile device registration, and the AI chat interface.
- **[Desktop App (macOS)](#11.3)** — Tauri-based native shell, multi-server management, deep linking (`sure://`), and macOS integration.
- **[Native iOS App (SwiftUI)](#11.4)** — Document the native SwiftUI application (bitrig/): architecture using `SureStore` observable state and `KeychainStore`.

---

## Mobile Application (Flutter)

The mobile application is a cross-platform Flutter client located in the `mobile/` directory [mobile/pubspec.yaml:1-2](). It provides a mobile-optimized interface for tracking balances and managing transactions with offline-first capabilities [mobile/lib/main.dart:75-100]().

### Key Mobile Features
- **Offline-First Management**: Transactions are managed via `TransactionsProvider` which utilizes `OfflineStorageService` and `SyncService` to handle local state and connectivity-aware updates via `ConnectivityService` [mobile/lib/providers/transactions_provider.dart:11-20]().
- **Biometric Security**: Support for Face ID/Fingerprint app locking via `BiometricService` and the `local_auth` package [mobile/lib/screens/settings_screen.dart:145-146]() [mobile/pubspec.yaml:32]().
- **Privacy Mode**: A "Hide amounts" feature managed by `PrivacyProvider` that masks financial values app-wide, defaulting to a fail-closed masked state [mobile/lib/main.dart:38-40]() [mobile/lib/providers/privacy_provider.dart:13-14]().
- **Flexible Auth**: Supports standard email/password, API keys, and MFA via `AuthProvider` and `AuthService` [mobile/lib/providers/auth_provider.dart:132-205]() [mobile/lib/services/auth_service.dart:87-144]().
- **AI Integration**: A dedicated `ChatProvider` facilitates interaction with the AI assistant directly from the mobile interface [mobile/lib/main.dart:68]().
- **Automated Updates**: Integrated update checking via the `upgrader` package to notify users of new releases [mobile/lib/screens/settings_screen.dart:68-104]() [mobile/pubspec.yaml:35]().

**Diagram: Mobile Component Architecture**

```mermaid
graph TD
    subgraph "UI Layer [mobile/lib/screens/]"
        MNS["MainNavigationScreen<br/>(main_navigation_screen.dart)"]
        LS["LoginScreen<br/>(login_screen.dart)"]
        SS["SettingsScreen<br/>(settings_screen.dart)"]
        BCS["BackendConfigScreen<br/>(backend_config_screen.dart)"]
    end

    subgraph "State Management [mobile/lib/providers/]"
        AP["AuthProvider<br/>(auth_provider.dart)"]
        TP["TransactionsProvider<br/>(transactions_provider.dart)"]
        PP["PrivacyProvider<br/>(privacy_provider.dart)"]
        ACP["AccountsProvider<br/>(accounts_provider.dart)"]
        CP["ChatProvider<br/>(chat_provider.dart)"]
    end

    subgraph "Services [mobile/lib/services/]"
        AS["AuthService<br/>(auth_service.dart)"]
        AC["ApiConfig<br/>(api_config.dart)"]
        OSS["OfflineStorageService<br/>(offline_storage_service.dart)"]
        BS["BiometricService<br/>(biometric_service.dart)"]
        TS["TelemetryService<br/>(telemetry_service.dart)"]
    end

    MNS --> TP
    MNS --> PP
    MNS --> CP
    LS --> AP
    SS --> BS
    TP --> OSS
    AP --> AS
    AS --> AC
    LS --> BCS
    AP --> TS
```
**Sources:** [mobile/lib/main.dart:63-101](), [mobile/lib/screens/settings_screen.dart:145-156](), [mobile/lib/providers/auth_provider.dart:14-26](), [mobile/lib/services/telemetry_service.dart:48-50](), [mobile/lib/services/offline_storage_service.dart:8-11]()

---

## Data Synchronization Strategy

The mobile app employs an offline-first strategy for transactions. The `TransactionsProvider` acts as the coordinator between the UI, the local SQLite database via `OfflineStorageService`, and the remote API via `SyncService` [mobile/lib/providers/transactions_provider.dart:11-15]().

**Diagram: Mobile Data Flow & Sync**

```mermaid
graph LR
    subgraph "Local Device"
        UI["Transaction UI"]
        DB[("SQLite DB<br/>(database_helper.dart)")]
        OSS["OfflineStorageService"]
        TP["TransactionsProvider"]
    end

    subgraph "Network"
        SYN["SyncService"]
        CON["ConnectivityService"]
    end

    subgraph "Remote Server"
        API["Rails API<br/>(/api/v1/transactions)"]
    end

    UI --> TP
    TP --> OSS
    OSS --> DB
    TP -- "triggers if online" --> SYN
    SYN -- "POST/GET" --> API
    CON -- "notifies" --> TP
```
**Sources:** [mobile/lib/providers/transactions_provider.dart:90-157](), [mobile/lib/services/offline_storage_service.dart:14-71](), [mobile/lib/services/sync_service.dart:136-200](), [mobile/lib/services/database_helper.dart:5]()

---

## Desktop Application (macOS/Tauri)

The desktop application is built using **Tauri 2** and **WKWebView**. It acts as a native macOS shell that wraps the Sure web application while providing deeper OS integration.

### Key Desktop Features
- **Multi-Server Support**: Ability to remember and switch between different Sure server instances.
- **Native Integration**: Support for macOS dock badges, system notifications, and native menu bars.
- **Secure Authentication**: Implements SSO with PKCE for secure login flows, distinct from the mobile OAuth implementation.
- **Deep Linking**: Registers the `sure://` protocol to handle external links and authentication callbacks.

---

## Tech Stack Comparison

| Feature | Mobile (Flutter) | Desktop (Tauri) | Native iOS (SwiftUI) |
|---|---|---|---|
| **Language** | Dart [mobile/pubspec.yaml:7]() | Rust / TypeScript | Swift |
| **UI Framework** | Material 3 [mobile/pubspec.yaml:44]() | Web-based (React/Tailwind) | SwiftUI |
| **Storage** | SQLite (`sqflite`) [mobile/pubspec.yaml:24]() | Native Key-Value / SQLite | `SureStore` / Core Data |
| **Security** | `flutter_secure_storage` [mobile/pubspec.yaml:19]() | OS Keychain | `KeychainStore` |
| **Deep Links** | `app_links` [mobile/pubspec.yaml:28]() | Tauri Deep Link Plugin | Native Universal Links |
| **Telemetry** | `sentry_flutter` [mobile/pubspec.yaml:34]() | Sentry Rust/JS | Sentry Cocoa |
| **Biometrics** | `local_auth` [mobile/pubspec.yaml:32]() | Native macOS APIs | LocalAuthentication |

**Sources:** [mobile/pubspec.yaml:10-35](), [mobile/lib/main.dart:109-111](), [mobile/lib/services/auth_service.dart:12-16](), [mobile/lib/services/biometric_service.dart:50]()

---

