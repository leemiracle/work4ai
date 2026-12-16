<!-- source: DeepWiki mcp.deepwiki.com · repo jameskokoska/Cashew · page 8 Settings & Configuration · fetched 2026-11-12 -->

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

