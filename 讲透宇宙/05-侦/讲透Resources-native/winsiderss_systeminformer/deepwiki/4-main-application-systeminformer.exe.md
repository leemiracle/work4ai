<!-- source: DeepWiki mcp.deepwiki.com · repo winsiderss/systeminformer · page 4 Main Application (SystemInformer.exe) · fetched 2026-11-16 -->

# Main Application (SystemInformer.exe)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SystemInformer/SystemInformer.rc](SystemInformer/SystemInformer.rc)
- [SystemInformer/include/mainwnd.h](SystemInformer/include/mainwnd.h)
- [SystemInformer/include/mainwndp.h](SystemInformer/include/mainwndp.h)
- [SystemInformer/include/phapp.h](SystemInformer/include/phapp.h)
- [SystemInformer/include/phsettings.h](SystemInformer/include/phsettings.h)
- [SystemInformer/kdump.c](SystemInformer/kdump.c)
- [SystemInformer/main.c](SystemInformer/main.c)
- [SystemInformer/mainwnd.c](SystemInformer/mainwnd.c)
- [SystemInformer/mdump.c](SystemInformer/mdump.c)
- [SystemInformer/options.c](SystemInformer/options.c)
- [SystemInformer/resource.h](SystemInformer/resource.h)
- [SystemInformer/settings.c](SystemInformer/settings.c)
- [SystemInformer/tokprp.c](SystemInformer/tokprp.c)

</details>



This page provides a high-level overview of the System Informer main application executable, **SystemInformer.exe**. It outlines the application's structure, user interface (UI) architecture, and data flow. Details for specific components are delegated to child pages covering the application lifecycle, process provider and tree view, settings management, and actions with elevation.

The main application is the central user-mode component that presents comprehensive system information (processes, services, network connections, etc.) through a rich graphical interface. It orchestrates asynchronous data collection via provider threads, integrates plugins to extend functionality, and manages user-triggered actions often requiring elevated privileges.

---

## Application Structure Overview

System Informer’s main application is structured around the following primary components:

- **Entry Point and Initialization**  
  The application entry point is `wWinMain` [SystemInformer/main.c:53-211](). It initializes internal libraries (`phlib`), processes startup parameters such as command-line options, loads settings, initializes kernel driver communication (KSI support), loads plugins if enabled, and finally creates the main window.

- **Main Window Management**  
  The UI is centered around a main window (`PhMainWndHandle`) created and managed in [SystemInformer/mainwnd.c:90-140]()). This window hosts a tab control with multiple pages, menu bars, status bars, notification icons, and other UI components. It handles messages via a window procedure (`PhMwpWndProc`) that dispatches events to various handlers [SystemInformer/mainwnd.c:151-234]()).

- **Provider Threads**  
  Dedicated provider threads run asynchronously to gather system data. These include the primary, secondary, and tertiary provider threads (`PhPrimaryProviderThread`, `PhSecondaryProviderThread`, `PhTertiaryProviderThread`) [SystemInformer/main.c:39-44]()). Each thread is responsible for enumerating and monitoring data such as processes, services, and network endpoints.

- **Message Loop and Event Dispatch**  
  The main thread runs a traditional Windows message loop (`PhMainMessageLoop`), which dispatches messages to the main window, dialogs, and registered message filters, including those added by plugins. It also handles accelerators and manages efficient memory usage by draining auto pools after processing messages [SystemInformer/main.c:221-263]()).

- **Settings and Configuration Management**  
  User preferences and application state are loaded from and saved to settings storage. Settings support multiple data types, caching for performance, and default values registration [SystemInformer/settings.c:19-119](), [SystemInformer/include/phsettings.h:1-213]()).

- **Action Execution and Privilege Elevation**  
  User-initiated operations such as process termination or service control are routed through a uniform action system. If direct execution lacks necessary privileges, it will prompt for elevation and attempt to perform actions via the `PhSvc` privileged service or fallback mechanisms [SystemInformer/actions.c]()).

- **Plugins Integration**  
  Plugins are dynamically loaded components that extend the application's functionality. Plugins can add new tabs, UI elements, and respond to custom events. Plugin lifecycle is integrated closely with the main window and provider systems [SystemInformer/main.c:128-131](), [SystemInformer/mainwnd.c:43-154]()).

Sources: [SystemInformer/main.c:39-211](), [SystemInformer/mainwnd.c:43-234](), [SystemInformer/settings.c:19-119](), [SystemInformer/include/phsettings.h:1-213]()

---

## User Interface Architecture

### Main Window and Tab Control

The main window is the top-level container for the application’s user interface:

- `PhMainWndHandle` is the main window handle created at startup by `PhMainWndInitialization` [SystemInformer/mainwnd.c:90-140]()).
- The main window contains a menu bar with application commands, a tab control (`TabControlHandle`) hosting multiple tab pages, and notification icons for system tray integration [SystemInformer/mainwnd.c:74-78]()).
- The tab control supports core tabs such as Processes, Services, Network, and plugin-added tabs.
- Each tab hosts specialized custom controls, often wrapping the internal `TreeNew` control for efficient hierarchical data display.

Diagram: Main Window UI Component Hierarchy
```mermaid
graph TB
    MainWindow["PhMainWndHandle (mainwnd.c:51)"] --> MenuBar["Menu Bar"]
    MainWindow --> TabControl["TabControlHandle (mainwnd.c:74)"]
    TabControl --> ProcessesTab["Processes Tab"]
    TabControl --> ServicesTab["Services Tab"]
    TabControl --> NetworkTab["Network Tab"]
    TabControl --> PluginTabs["Plugin-added tabs"]

    ProcessesTab --> ProcessTree["TreeNew control (process tree)"]
    ServicesTab --> ServiceTree["TreeNew control (service list)"]
    NetworkTab --> NetworkTree["TreeNew control (network connections)"]
```

Sources: [SystemInformer/mainwnd.c:51-140]()

---

## Provider Threads and Data Flow

The data collection subsystem is composed of several background provider threads:

- **Primary Provider Thread** (`PhPrimaryProviderThread`): Handles processes and related information [SystemInformer/main.c:42]()).
- **Secondary Provider Thread** (`PhSecondaryProviderThread`): Handles services, network connections, and other secondary data [SystemInformer/main.c:43]()).
- **Tertiary Provider Thread** (`PhTertiaryProviderThread`): Used mainly by plugins and additional providers [SystemInformer/main.c:44]()).

Providers perform asynchronous queries and enqueue events describing additions, modifications, or removals of system entities into event queues. The main UI thread periodically flushes these queues to update visible tree views, reducing flicker and improving responsiveness.

Sources: [SystemInformer/main.c:39-44]()

---

## Message Loop and Event Dispatching

The application's main thread runs a Windows message loop implemented by `PhMainMessageLoop()` [SystemInformer/main.c:221-263]() which:

- Retrieves and dispatches messages for the main window and dialogs.
- Routes messages to any registered message loop filters, allowing plugins or subsystems to intervene in message processing [SystemInformer/main.c:240-255]()).
- Handles keyboard accelerators loaded via `LoadAccelerators` [SystemInformer/main.c:230]()).
- Calls `PhDrainAutoPool` after processing messages to manage memory efficiently [SystemInformer/main.c:199]()).
- Dispatches custom internal messages (`WM_PH_` range) to handlers managing internal communication for UI updates and actions [SystemInformer/include/mainwnd.h:22-40]()).

Sources: [SystemInformer/main.c:199-263](), [SystemInformer/include/mainwnd.h:22-40]()

---

## Settings and Configuration System

System Informer uses a structured settings system to persist application state and user preferences, driven primarily from configuration files:

- **Defaults and Registration**: Defaults are registered via `PhAddDefaultSettings()` [SystemInformer/settings.c:19-119]()).
- **Caching**: Frequently used settings are cached in global variables for fast access [SystemInformer/include/phsettings.h:38-213]()).
- **Types of Settings**: Includes strings, integers, integer pairs, and scalable integer pairs used for DPI-aware UI scaling [SystemInformer/settings.c:99-100]()).
- **Loading and Saving**: Settings are loaded early in application initialization and saved at shutdown and on specific triggers via `PhMwpLoadSettings` and `PhMwpSaveSettings` [SystemInformer/mainwnd.c:174,296-302]()).

Sources: [SystemInformer/settings.c:19-119](), [SystemInformer/include/phsettings.h:1-213](), [SystemInformer/mainwnd.c:174,296-302]()

---

## Action Execution and Privilege Elevation

Actions represent user-initiated operations like terminating processes, modifying services, or changing system parameters. The action system is responsible for:

- **Privilege Checking and Elevation**: Actions initially attempt to execute with current rights. On failure due to insufficient privileges, the system prompts the user for elevation and routes requests through the `PhSvc` privileged service or fallback mechanisms [SystemInformer/actions.c]()).
- **Settings Control**: Elevation prompting and behavior is configurable via settings like `SETTING_ELEVATION_LEVEL` [SystemInformer/settings.c:30]()).
- **Unified API**: UI commands invoke execution routines that manage the elevation flow transparently.

Sources: [SystemInformer/actions.c](), [SystemInformer/settings.c:30]()

---

## Application Lifecycle and Shutdown

The lifecycle of the main application involves:

- **Initialization**: Setup of core libraries, policies, plugins, kernel driver communication, creating the main window, and initializing providers [SystemInformer/main.c:53-195]()).
- **Message Loop Run**: Window messages are processed continuously until exit via `PhMainMessageLoop` [SystemInformer/main.c:201]()).
- **Shutdown**: When the main window is closed or session ends, providers stop enumerations, plugins are unloaded, settings are saved, notification icons and UI resources are cleaned up, and the application exits cleanly [SystemInformer/mainwnd.c:192-195]()).

Sources: [SystemInformer/main.c:53-211](), [SystemInformer/mainwnd.c:192-195]()

---

## Navigation to Detailed Child Pages

For deep technical details, refer to the following child pages:

- **4.1 [Application Lifecycle and Main Window](#4.1)** — Document initialization, main message loop, tab system, window management, the informer window, notification icons, and the system information panels (CPU, memory, I/O graphs).
- **4.2 [Process Provider and Tree View](#4.2)** — Document the provider-consumer pattern, process enumeration, async queries, tree node management, thread/module/memory/handle sub-providers, and process properties.
- **4.3 [Settings and Configuration](#4.3)** — Document the settings system including persistence, caching, JSON serialization, the options dialog, and handle/token property pages.
- **4.4 [Actions and Elevation](#4.4)** — Document action execution system, privilege checking, PhSvc integration, Run As dialog, service control, network provider, and device provider.

---

### Code Entity to System Name Diagram: Main Application Initialization & Message Flow

```mermaid
graph LR
    wWinMain["wWinMain (main.c:53-211)"] -->|Calls| PhMainWndInitialization["PhMainWndInitialization (mainwnd.c:90-140)"]

    PhMainWndInitialization -->|Creates| PhMainWndHandle["PhMainWndHandle (HWND) (mainwnd.c:51)"]
    PhMainWndHandle -->|Hosts| TabControlHandle["TabControlHandle (mainwnd.c:74)"]
    TabControlHandle --> ProcessesPage["Processes Tab"]
    TabControlHandle --> ServicesPage["Services Tab"]
    TabControlHandle --> NetworkPage["Network Tab"]

    wWinMain -->|Starts| PhPrimaryProviderThread["PhPrimaryProviderThread (main.c:42)"]
    wWinMain -->|Starts| PhSecondaryProviderThread["PhSecondaryProviderThread (main.c:43)"]

    PhMainWndHandle -->|Processes| PhMainMessageLoop["PhMainMessageLoop (main.c:221-263)"]
    PhMainMessageLoop --> FilterList["FilterList (main.c:51)"]

    PhMainWndHandle -->|Handles commands| PhMwpOnCommand["PhMwpOnCommand (mainwnd.c:215-218)"]
```

Sources: [SystemInformer/main.c:39-263](), [SystemInformer/mainwnd.c:51-140,215-218]()

---

### Natural Language to Code Entity Diagram: UI Interaction and Command Dispatch

```mermaid
flowchart TD
    User["User Interactions (clicks, menu commands)"] --> WM_COMMAND["WM_COMMAND -> PhMwpOnCommand (mainwnd.c)"]
    WM_COMMAND --> ExecuteAction["Execute action with elevation via actions.c"]

    Providers["Provider Threads (PhPrimaryProviderThread, PhSecondaryProviderThread)"] --> UpdateCallback["Provider event callbacks (add/modify/remove)"]
    UpdateCallback --> EventQueue["PH_PROVIDER_EVENT_QUEUE (batch events)"]
    EventQueue --> MainThread["Main UI Thread flushes queue"]
    MainThread --> UpdateUI["Update TreeNew controls in tab pages"]

    MainWnd["Main Window (PhMainWndHandle)"] --> TabCtrl["Tab Control with multiple tabs"]
    TabCtrl --> TabPage["Tab Page Objects"]
    TabPage --> TabWindow["Tab page window and child controls"]
```

Sources: [SystemInformer/main.c:39-44](), [SystemInformer/mainwnd.c:51,215-218]()

---

