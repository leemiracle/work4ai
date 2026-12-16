<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/Llama-Windows · page 4 User Interface · fetched 2026-11-18 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Views/MainWindow.xaml](Views/MainWindow.xaml)
- [Views/MainWindow.xaml.cs](Views/MainWindow.xaml.cs)

</details>



## Purpose and Scope

The `LlamaApp` presentation layer is built on WinUI 3 and Windows App SDK, styled as a lightweight system tray companion that mirrors a native macOS menu-bar utility on Windows 11 `[Views/MainWindow.xaml:12-16]()`. Rather than operating as a conventional multi-window desktop application, the primary entry point is a borderless, Mica-backed flyout anchored to the system notification area, backed by a global spotlight chat overlay, a settings window, and detailed model views.

For detailed specifications, see the child pages:
- [Tray Icon and Flyout Window](#4.1) — TrayIconManager (`H.NotifyIcon`), retry loop, taskbar restart, theme-aware icons, MainWindow flyout positioning, window corners, notifications.
- [Model List and ModelItem State Machine](#4.2) — `MainWindow.xaml` templates and selectors, `ModelItem` view-model flags and reconciliation, progress ring/arc, empty state, recommended filtering, browse tail refresh, avatar cache.
- [Hub Search UI](#4.3) — Hub search section: `HubModelItemViewModel`, `HubRowPresentation`, pagination, results template selector, search failure presentation and avatar fetch gate.
- [Details Views for Models and Families](#4.4) — `ModelItemDetailsViewModel` / `ModelFamilyDetailsViewModel`, host interfaces, context ladder, quantization presentation, hardware fit badges, API request (curl) builder.
- [Spotlight Overlay and WebView2 Chat](#4.5) — `OverlayWindow` `WS_POPUP` styling, `Alt+Space` global hotkey, `WebView2` prewarm, auth header injection, prompt/image injection into the WebUI composer.
- [Settings Window and Persistence](#4.6) — Settings singleton and `settings.json`, DPAPI-protected secrets, `NavigationView` layout, folder pickers, KV cache types, idle unload, max loaded models.
- [Assets and Branding](#4.7) — `Assets/` layout: app icons, splash/store logos at multiple scales, model brand logos (light/dark variants), Fit badges SVGs, brand name mapping.

---

## High-Level UI Architecture

The presentation layer connects user intent to the underlying `LlamaManager` server supervisor and Hugging Face client libraries. The following diagram illustrates how user-facing components map to codebase entities across natural language and code spaces.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Tray["System Tray Icon"] --> Flyout["Main Flyout Window"]
        GlobalHotkey["Alt+Space Hotkey"] --> Overlay["Spotlight Chat Overlay"]
        ModelRow["Model List Row"] --> Details["Model Details View"]
        SettingsNav["Settings Navigation"] --> SettingsWin["Settings Window"]
    end

    subgraph "Code Entity Space"
        Tray --> TIM["TrayIconManager.cs"]
        Flyout --> MW["Views/MainWindow.xaml"]
        GlobalHotkey --> OW["Views/OverlayWindow.cs"]
        ModelRow --> MI["Views/ModelItem.cs"]
        Details --> MVD["Views/ModelItemDetailsViewModel.cs"]
        SettingsWin --> ST["Views/SettingsWindow.xaml"]
    end
```
*Diagram 1: Natural Language to Code Entity Mapping for UI Components*

Sources: `[TrayIconManager.cs:1-62]()`, `[Views/MainWindow.xaml:12-40]()`, `[Views/ModelItem.cs:9-16]()`

---

## 4.1 Tray Icon and Flyout Window

The system tray integration is managed by `TrayIconManager`, utilizing low-level Win32 `H.NotifyIcon.Core` bindings rather than background thread wrappers `[TrayIconManager.cs:28-47]()`. It provides crash-safe tray icon creation with exponential retries during explorer restarts or early logon phases, theme-aware icon switching (`llama.ico` vs `llama-white.ico`) reacting to system color changes, and anchor positioning for `MainWindow` `[TrayIconManager.cs:52-105]()`.

For details, see [Tray Icon and Flyout Window](#4.1).

Sources: `[TrayIconManager.cs:1-140]()`, `[Views/MainWindow.xaml:1-40]()`

---

## 4.2 Model List and ModelItem State Machine

The core interface inside `MainWindow` presents downloaded models, browse catalogs, and active processing states through a single unified `ListView` utilizing custom data templates and item selectors `[Views/MainWindow.xaml:52-61]()`. The underlying view-model `ModelItem` implements `INotifyPropertyChanged` to orchestrate dynamic glyph visibility, state machines for downloading, pausing, loading, and file path reconciliation `[Views/ModelItem.cs:9-32]()`. Formatting helpers such as `DownloadProgressPresentation` compute smoothed transfer rates and ETAs `[Views/DownloadProgressPresentation.cs:9-10]()`.

For details, see [Model List and ModelItem State Machine](#4.2).

```mermaid
graph TD
    subgraph "State Machine Space"
        Idle["ModelItem (Idle)"] -->|Start Download| Downloading["ModelItem (IsDownloading = true)"]
        Downloading -->|Pause Click| Paused["ModelItem (DownloadPaused = true)"]
        Paused -->|Resume Click| Downloading
        Downloading -->|Completion| Cached["ModelItem (FilePath Set)"]
        Cached -->|Play Click| Loading["ModelItem (IsLoading = true)"]
        Loading -->|Server Ready| Loaded["ModelItem (IsLoaded = true)"]
    end

    subgraph "Code Implementation"
        Idle -.-> MI["Views/ModelItem.cs"]
        Downloading -.-> DPP["Views/DownloadProgressPresentation.cs"]
        Loading -.-> LM["Llama.LlamaManager.cs"]
    end
```
*Diagram 2: ModelItem State Machine and Download Presentation Flow*

Sources: `[Views/ModelItem.cs:15-136]()`, `[Views/DownloadProgressPresentation.cs:1-78]()`, `[Views/MainWindow.xaml:52-65]()`

---

## 4.3 Hub Search UI

The Hub search section offers live querying of Hugging Face repositories directly within the flyout. It combines `HubModelItemViewModel` with paginated row presentations, dedicated template selectors for search results, failure classification handlers, and avatar fetch throttling gates.

For details, see [Hub Search UI](#4.3).

Sources: `[Views/MainWindow.xaml:25-28]()`, `[Views/ModelItem.cs:15-42]()`

---

## 4.4 Details Views for Models and Families

When a user selects an installed model or catalog family item, `ModelItemDetailsViewModel` and `ModelFamilyDetailsViewModel` expose comprehensive deep-dive properties. These include host interface bindings, context length ladders, quantization tier breakdowns, hardware fit warning badges, and an integrated cURL API request builder.

For details, see [Details Views for Models and Families](#4.4).

Sources: `[Views/ModelItem.cs:137-166]()`, `[Views/MainWindow.xaml:85-103]()`

---

## 4.5 Spotlight Overlay and WebView2 Chat

The spotlight overlay (`OverlayWindow`) renders as a borderless `WS_POPUP` window activated globally via `Alt+Space`. It hosts a prewarmed `WebView2` instance executing the embedded WebUI, automatically injecting authentication headers, prompt payloads, and image attachments into the active chat composer.

For details, see [Spotlight Overlay and WebView2 Chat](#4.5).

Sources: `[Views/MainWindow.xaml.cs:41-52]()`

---

## 4.6 Settings Window and Persistence

Application configuration is centralized through a singleton settings manager persisting to `settings.json`. Secrets are protected via Windows DPAPI. The UI presents a fluent `NavigationView` organizing runtime parameters, custom folder pickers for model enrollment, KV cache optimizations, idle auto-unload thresholds, and concurrency limits.

For details, see [Settings Window and Persistence](#4.6).

Sources: `[Views/MainWindow.xaml:33-36]()`

---

## 4.7 Assets and Branding

The `Assets/` directory houses visual resources including application icons, multi-scale MSIX splash and store logos, light and dark variants of model brand emblems, quantization fit badge SVGs, and brand mapping dictionaries.

For details, see [Assets and Branding](#4.7).

Sources: `[Views/MainWindow.xaml:75-122]()`

---

