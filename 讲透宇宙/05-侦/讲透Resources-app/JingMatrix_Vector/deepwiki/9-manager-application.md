<!-- source: DeepWiki mcp.deepwiki.com · repo JingMatrix/Vector · page 9 Manager Application · fetched 2026-11-16 -->

# Manager Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [manager-ui/src/main/kotlin/org/matrix/vector/ui/ContextClick.kt](manager-ui/src/main/kotlin/org/matrix/vector/ui/ContextClick.kt)
- [manager/src/debug/kotlin/org/matrix/vector/manager/demo/DemoActivity.kt](manager/src/debug/kotlin/org/matrix/vector/manager/demo/DemoActivity.kt)
- [manager/src/debug/kotlin/org/matrix/vector/manager/demo/FakeManagerService.kt](manager/src/debug/kotlin/org/matrix/vector/manager/demo/FakeManagerService.kt)
- [manager/src/main/kotlin/org/matrix/vector/manager/di/ServiceLocator.kt](manager/src/main/kotlin/org/matrix/vector/manager/di/ServiceLocator.kt)
- [manager/src/main/kotlin/org/matrix/vector/manager/ui/MainActivity.kt](manager/src/main/kotlin/org/matrix/vector/manager/ui/MainActivity.kt)
- [manager/src/main/kotlin/org/matrix/vector/manager/ui/VectorApp.kt](manager/src/main/kotlin/org/matrix/vector/manager/ui/VectorApp.kt)

</details>



The **Manager Application** (`org.matrix.vector.manager`) serves as the Compose-based user interface for the Vector framework. It provides module management, scope configuration, framework updates, and diagnostic logging. The application is structured around a single-activity architecture (`MainActivity`), a hand-rolled dependency injection system (`ServiceLocator`), Jetpack Navigation 3 routing (`VectorApp`), and a shared component library (`manager-ui/`) [manager/src/main/kotlin/org/matrix/vector/manager/ui/MainActivity.kt:28-90](), [manager/src/main/kotlin/org/matrix/vector/manager/di/ServiceLocator.kt:47-62](), [manager/src/main/kotlin/org/matrix/vector/manager/ui/VectorApp.kt:63-77]().

### Core Architecture and Initialization

Unlike traditional Android applications that rely on `androidx.startup` or Content Providers for initialization, the manager often operates *parasitically* (`ParasiticManagerHooker` injects `manager.apk` into `com.android.shell`). Consequently, its manifest components may not be pre-initialized by the platform, requiring explicit, lazy, and order-independent instantiation via `ServiceLocator` [manager/src/main/kotlin/org/matrix/vector/manager/di/ServiceLocator.kt:47-61]().

*   **`MainActivity`**: The sole activity host. It initializes edge-to-edge rendering, binds the application context to `ServiceLocator`, tracks deep links via `DeepLink`, and configures secondary pointer button event handling for context menus [manager/src/main/kotlin/org/matrix/vector/manager/ui/MainActivity.kt:28-76]().
*   **`ServiceLocator`**: A static object providing thread-safe, lazy instantiation of repositories, network clients (`HttpClientFactory`, `OkHttpClient`, `VectorDns`), and daemon binders (`DaemonClient`) without using a heavy DI framework [manager/src/main/kotlin/org/matrix/vector/manager/di/ServiceLocator.kt:62-115]().
*   **`VectorApp`**: The root Compose shell. It leverages `NavigationSuiteScaffold` to adaptively switch between a bottom bar or navigation rail depending on window dimensions, integrating Navigation 3 decorators and view model store entries [manager/src/main/kotlin/org/matrix/vector/manager/ui/VectorApp.kt:63-117]().

**Manager Initialization and Service Location**
```mermaid
graph TD
    subgraph "Manager Process"
        MA["MainActivity.onCreate\n[manager/src/main/kotlin/org/matrix/vector/manager/ui/MainActivity.kt:30-90]"] --> SL["ServiceLocator.attach\n[manager/src/main/kotlin/org/matrix/vector/manager/di/ServiceLocator.kt:62-101]"]
        SL --> DC["DaemonClient\n[manager/src/main/kotlin/org/matrix/vector/manager/ipc/DaemonClient.kt]"]
        SL --> REPO["ModuleRepository / RepoRepository\n[manager/src/main/kotlin/org/matrix/vector/manager/di/ServiceLocator.kt:117-133]"]
    end
    subgraph "Daemon Process"
        IMS["IManagerService Stub\n[org.matrix.vector.ipc.IManagerService]"]
    end
    DC -.->|Binder Transaction| IMS
```
Sources: [manager/src/main/kotlin/org/matrix/vector/manager/ui/MainActivity.kt:30-90](), [manager/src/main/kotlin/org/matrix/vector/manager/di/ServiceLocator.kt:62-133]()

### Navigation and UI Shell Structure

Navigation within the manager uses Navigation 3 combined with custom panel stores. `VectorApp` manages the top-level route definitions (`TOP_LEVEL_DESTINATIONS`), deep link resolution (`DeepLink`), and floating panel configurations (`VectorFloatingNavSettings`) [manager/src/main/kotlin/org/matrix/vector/manager/ui/VectorApp.kt:77-117]().

**App Shell and Navigation Routing**
```mermaid
graph LR
    VA["VectorApp\n[manager/src/main/kotlin/org/matrix/vector/manager/ui/VectorApp.kt:77-117]"] --> NSS["NavigationSuiteScaffold"]
    NSS --> Nav["rememberNavigator\n[manager-ui/src/main/kotlin/org/matrix/vector/ui/navigation/Navigator.kt]"]
    Nav --> Disp["NavDisplay\n[manager/src/main/kotlin/org/matrix/vector/manager/ui/VectorApp.kt:23]"]
    Disp --> Screens["Destination Screens\n(HomeScreen, ModulesScreen, etc.)"]
```
Sources: [manager/src/main/kotlin/org/matrix/vector/manager/ui/VectorApp.kt:77-117]()

### Debug Demo Build

The manager includes a dedicated debug source set (`src/debug`) featuring `DemoActivity` and `FakeManagerService`. This allows developers and reviewers to test UI behavior across various unhealthy or edge-case device states (e.g., missing sepolicy, broken dex2oat inlining, daemon disconnects) without modifying actual system state or requiring a rooted device [manager/src/debug/kotlin/org/matrix/vector/manager/demo/DemoActivity.kt:38-55](), [manager/src/debug/kotlin/org/matrix/vector/manager/demo/FakeManagerService.kt:16-43]().

---

### Subsystems and Child Pages

For detailed technical documentation on specific manager subsystems, refer to the child pages below:

*   **[Screens and Navigation](#9.1)** — `manager/ui/screens` and `navigation/Route.kt`: HomeScreen, SystemStatusScreen, CrashTraceScreen, TroubleshootScreen, CanaryScreen, TOP_LEVEL_DESTINATIONS, and `manager-ui` navigation wrappers.
*   **[Module Management and Scopes](#9.2)** — ModulesScreen/ModulesViewModel, ModuleRow and PackageRow components, PackageActionMenu, ScopeScreen, ScopeViewModel, AppRepository, and ModuleInstaller.
*   **[Module Store and Repository](#9.3)** — `manager-ui/store/`: RepoScreen, RepoDetailsScreen/ViewModel, RepoModels, StoreDataSource, release markdown rendering, and GitHub repositories.
*   **[Logs and Diagnostics](#9.4)** — Log pipeline (`VectorLogSource`), `manager-ui/logs/` (LogsScreen, LogsViewModel, LogModel, LogFacetCounter, WriterLabeler), bug-report archives, and crash trace recording.
*   **[Framework Update and Canary Channel](#9.5)** — FrameworkUpdateScreen/ViewModel, FrameworkUpdateRepository, FlashStep pipeline, BuildStamp, CanaryLayout, VersionHistory, ManagerInstaller, and LaunchShortcut.
*   **[Theming, Ambience and Shared UI Components](#9.6)** — `manager-ui/theme/` and `appearance/` packages, ambience renderers (Snow, Maze, Circuit, Matrix), HomeAppearanceSheet, ColorWheel, StatusHeader, TabbedListPanel, and shared composables.
*   **[Settings, Networking and Localization](#9.7)** — SettingsRepository, DohSettingSection with VectorDns and HttpClientFactory, LocaleController, LanguageSheet, and Crowdin-managed translations.

Sources: [manager/src/main/kotlin/org/matrix/vector/manager/di/ServiceLocator.kt:1-317](), [manager/src/main/kotlin/org/matrix/vector/manager/ui/MainActivity.kt:1-134](), [manager/src/main/kotlin/org/matrix/vector/manager/ui/VectorApp.kt:1-278](), [manager/src/debug/kotlin/org/matrix/vector/manager/demo/DemoActivity.kt:1-161](), [manager/src/debug/kotlin/org/matrix/vector/manager/demo/FakeManagerService.kt:1-330]()

---

