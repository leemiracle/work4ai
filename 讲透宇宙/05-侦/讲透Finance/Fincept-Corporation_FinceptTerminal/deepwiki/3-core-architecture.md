<!-- source: DeepWiki mcp.deepwiki.com · repo Fincept-Corporation/FinceptTerminal · page 3 Core Architecture · fetched 2026-11-12 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/workflows/build-cpp.yml](.github/workflows/build-cpp.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/test-setup.yml](.github/workflows/test-setup.yml)
- [.github/workflows/translate-readme.yml](.github/workflows/translate-readme.yml)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/COMMERCIAL_LICENSE.md](docs/COMMERCIAL_LICENSE.md)
- [fincept-qt/CMakeLists.txt](fincept-qt/CMakeLists.txt)
- [fincept-qt/src/app/TerminalShell.cpp](fincept-qt/src/app/TerminalShell.cpp)
- [fincept-qt/src/app/main.cpp](fincept-qt/src/app/main.cpp)
- [fincept-qt/src/core/i18n/LanguageManager.cpp](fincept-qt/src/core/i18n/LanguageManager.cpp)
- [fincept-qt/src/datahub/DataHub.cpp](fincept-qt/src/datahub/DataHub.cpp)
- [fincept-qt/src/screens/about/AboutScreen.cpp](fincept-qt/src/screens/about/AboutScreen.cpp)
- [fincept-qt/src/screens/dashboard/widgets/PortfolioSummaryWidget.cpp](fincept-qt/src/screens/dashboard/widgets/PortfolioSummaryWidget.cpp)
- [fincept-qt/translations/fincept_zh_TW.ts](fincept-qt/translations/fincept_zh_TW.ts)

</details>



Fincept Terminal is a high-performance, native C++20 desktop application built on the **Qt6** framework. It utilizes a multi-layered architecture designed for financial intelligence, integrating real-time market data, CFA-level quantitative analytics via embedded **Python**, and AI-driven automation through the **Model Context Protocol (MCP)**.

For details on the specific technologies used, see [Technology Stack & Build System](#3.1).

## System Layer Architecture

The codebase is organized into a four-layer design that separates low-level platform concerns from high-level financial modules.

```mermaid
graph TD
    subgraph "UI Layer"
        UI_MW["MainWindow"]
        UI_SC["Screens (50+)"]
        UI_WD["Widgets/Charts"]
        UI_TH["ThemeManager (Obsidian)"]
    end

    subgraph "Application Layer"
        APP_TS["TerminalShell"]
        APP_SM["SessionManager"]
        APP_DH["DataHub (Pub/Sub)"]
        APP_AM["AuthManager"]
    end

    subgraph "Infrastructure Layer"
        INF_PR["PythonRunner"]
        INF_TS["Trading/ExchangeService"]
        INF_MS["MarketDataService"]
        INF_MCP["McpManager"]
    end

    subgraph "Platform Layer"
        PL_DB["SQLite / MigrationRunner"]
        PL_SS["SecureStorage (Keyring)"]
        PL_NET["HttpClient / WebSockets"]
        PL_CH["CrashHandler"]
    end

    UI_MW --> APP_TS
    APP_TS --> UI_SC
    UI_SC --> APP_DH
    APP_DH --> INF_TS
    APP_DH --> INF_MS
    INF_PR --> PL_DB
    INF_MCP --> INF_PR
```
**Sources:** [fincept-qt/src/app/main.cpp:149-250](), [fincept-qt/src/app/TerminalShell.cpp:44-160]()

## Key Architectural Components

### 1. Application Entrypoint & Window Management
The application starts in `main.cpp`, which initializes core services, enforces TLS backends (OpenSSL), and manages single-instance logic via `InstanceLock` [fincept-qt/src/app/main.cpp:149-165](). The `TerminalShell` acts as the primary orchestrator for the application lifecycle, managing profiles and workspace catalogs [fincept-qt/src/app/TerminalShell.cpp:39-60]().
*   **Multi-Window Support:** `WindowCycler` and `WindowRegistry` manage multiple `WindowFrame` instances across monitors [fincept-qt/src/app/main.cpp:121-131]().
*   **Lazy Loading:** Screens are managed and surfaced via specialized routers and the `ComponentCatalog`.
*   **State Persistence:** `SessionManager` and `WorkspaceSnapshotRing` track window geometry and dock layouts across restarts [fincept-qt/src/app/main.cpp:20-32]().
*   For details, see [Application Entrypoint & Window Management](#3.2).

**Sources:** [fincept-qt/src/app/main.cpp:149-165](), [fincept-qt/src/app/TerminalShell.cpp:52-80](), [fincept-qt/src/app/main.cpp:121-131]()

### 2. DataHub Pub/Sub System
The `DataHub` is the central message bus of the terminal. It is a thread-safe, topic-based system that decouples data producers from UI consumers [fincept-qt/src/app/main.cpp:57-58]().
*   **Topic Policies:** Managed via `TopicPolicy`, defining TTL, minimum intervals, and coalescing rules for high-frequency data like `market:quote` [fincept-qt/src/app/main.cpp:58-58]().
*   **Metatypes:** `DataHubMetaTypes` registers complex financial structures for safe transmission across threads [fincept-qt/src/app/main.cpp:24-24]().
*   For details, see [DataHub Pub/Sub Architecture](#3.3).

**Sources:** [fincept-qt/src/app/main.cpp:57-58](), [fincept-qt/src/app/main.cpp:24-24]()

### 3. Python Runtime & Dual Environment
Fincept Terminal embeds Python 3.11+ to execute analytics and AI agents [README.md:8-8](). It manages virtual environments through `PythonSetupManager` to handle library versioning [fincept-qt/src/app/main.cpp:27-27]().
*   **Service Dispatch:** `AgentService` and `AlphaArenaEngine` dispatch complex tasks to the Python runtime [fincept-qt/src/app/main.cpp:33-46]().
*   **Streaming Protocol:** Facilitates real-time feedback for AI personas and quantitative models.
*   For details, see [Python Runtime & Dual Environment Strategy](#3.4).

**Sources:** [README.md:8-8](), [fincept-qt/src/app/main.cpp:27-33](), [fincept-qt/src/app/main.cpp:46-46]()

### 4. Database & Persistence
Local state is managed via **SQLite** with a repository-based abstraction layer.
*   **Migrations:** `MigrationRunner` handles versioned schema updates [fincept-qt/src/app/main.cpp:76-76]().
*   **Repositories:** Specific data domains are handled by classes like `SettingsRepository` and `NewsArticleRepository` [fincept-qt/src/app/main.cpp:72-73]().
*   **Workspace DB:** `WorkspaceDb` and `WorkspaceSnapshotRing` provide per-profile persistence for layouts and state [fincept-qt/src/app/TerminalShell.cpp:25-26]().
*   For details, see [Database & Local Persistence](#3.5).

**Sources:** [fincept-qt/src/app/main.cpp:72-76](), [fincept-qt/src/app/TerminalShell.cpp:25-26]()

## Code Entity Mapping

The following diagram maps high-level system concepts to their specific implementation classes and entry points.

```mermaid
classDiagram
    class ApplicationEntry {
        <<main.cpp>>
        +main(argc, argv)
        +wire_app_lifecycle()
    }
    class LifecycleShell {
        <<TerminalShell>>
        +initialise()
        +active_profile_id()
    }
    class MessagingBus {
        <<DataHub>>
        +publish(topic, payload)
        +subscribe(topic, callback)
    }
    class TranslationManager {
        <<LanguageManager>>
        +set_language(code)
        +detect_system_language()
    }
    class Persistence {
        <<Database>>
        +MigrationRunner runner
        +QSqlDatabase db
    }

    ApplicationEntry ..> LifecycleShell : initializes
    LifecycleShell ..> MessagingBus : utilizes
    LifecycleShell ..> TranslationManager : configures
    MessagingBus ..> Persistence : uses for history
```
**Sources:** [fincept-qt/src/app/main.cpp:149-165](), [fincept-qt/src/app/TerminalShell.cpp:39-75](), [fincept-qt/src/core/i18n/LanguageManager.cpp:53-72]()

## Core Design Patterns

| Pattern | Implementation | Purpose |
|:---|:---|:---|
| **Singleton** | `TerminalShell`, `DataHub`, `LanguageManager` | Ensures global access to core service coordinators [fincept-qt/src/app/TerminalShell.cpp:39-42](), [fincept-qt/src/core/i18n/LanguageManager.cpp:17-20](). |
| **Pub/Sub** | `DataHub` | Decouples data providers (Services) from UI consumers (Widgets) [fincept-qt/src/app/main.cpp:57-58](). |
| **Repository** | `SettingsRepository`, `NewsArticleRepository` | Abstracts SQLite storage logic from business logic [fincept-qt/src/app/main.cpp:72-73](). |
| **Observer** | `MonitorWatcher` | Reacts to OS-level display topology changes to rescue windows [fincept-qt/src/app/TerminalShell.cpp:75-81](). |
| **Adapter** | `PolymarketAdapter`, `KalshiAdapter` | Normalizes disparate prediction market APIs into a standard interface [fincept-qt/src/app/main.cpp:52-53](). |

**Sources:** [fincept-qt/src/app/TerminalShell.cpp:39-81](), [fincept-qt/src/app/main.cpp:52-73](), [fincept-qt/src/core/i18n/LanguageManager.cpp:17-20]()

---

