<!-- source: DeepWiki mcp.deepwiki.com · repo dolphin-emu/dolphin · page 5 User Interface · fetched 2026-11-12 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/model/AchievementModel.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/model/BooleanSetting.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/model/Settings.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/model/StringSetting.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/model/view/DirectoryPicker.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/model/view/FilePicker.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/ui/LoginDialog.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/ui/SettingsActivityResultLaunchers.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/ui/SettingsFragmentPresenter.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/fragments/MenuFragment.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/overlay/InputOverlay.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/overlay/InputOverlayDrawableButton.kt
- Source/Android/app/src/main/res/layout/dialog_login.xml
- Source/Android/app/src/main/res/menu/menu_overlay_controls_gc.xml
- Source/Android/app/src/main/res/menu/menu_overlay_controls_wii.xml
- Source/Android/app/src/main/res/values/arrays.xml
- Source/Android/app/src/main/res/values/strings.xml
- Source/Android/jni/AchievementAdapter.cpp
- Source/Android/jni/MainAndroid.cpp
- Source/Core/Core/Host.h
- Source/Core/DolphinNoGUI/MainNoGUI.cpp
- Source/Core/DolphinQt/CMakeLists.txt
- Source/Core/DolphinQt/DolphinQt.vcxproj
- Source/Core/DolphinQt/Host.cpp
- Source/Core/DolphinQt/Host.h
- Source/Core/DolphinQt/Main.cpp
- Source/Core/DolphinQt/MainWindow.cpp
- Source/Core/DolphinQt/MainWindow.h
- Source/Core/DolphinQt/MenuBar.cpp
- Source/Core/DolphinQt/MenuBar.h
- Source/Core/DolphinQt/Settings.cpp
- Source/Core/DolphinQt/Settings.h
- Source/Core/DolphinQt/Settings/InterfacePane.cpp
- Source/Core/DolphinQt/Settings/InterfacePane.h
- Source/Core/DolphinTool/ToolHeadlessPlatform.cpp
- Source/DSPTool/StubHost.cpp
- Source/UnitTests/StubHost.cpp

</details>



This page documents Dolphin Emulator's user interface architecture, covering its various UI implementations, component structure, and how the UI interacts with the emulation core. For information about specific UI components like the graphics configuration window or controller settings, see their respective wiki pages.

## Overview

Dolphin provides user interface implementations for desktop and mobile platforms. The primary implementations are:

| Platform | Implementation | Key Technologies |
|----------|---------------|------------------|
| Desktop (Windows/macOS/Linux) | Qt-based UI | Qt6 Widgets, C++ |
| Android | Native Android UI | Kotlin/Java Activities and Fragments, JNI |

Both implementations provide game list management, configuration interfaces, and rendering surfaces for the emulation core. The desktop UI includes additional debugging tools and advanced configuration options.

**Platform-Specific UI Architecture**

```mermaid
graph TD
    subgraph Desktop["Desktop Qt UI (Source/Core/DolphinQt)"]
        MainWindow["MainWindow"]
        MenuBar["MenuBar"]
        ToolBar["ToolBar"]
        GameList["GameList"]
        RenderWidget["RenderWidget"]
        SettingsWindow["SettingsWindow"]
        DebugWidgets["Debug Widgets"]
    end
    
    subgraph Mobile["Android UI (Source/Android)"]
        MainActivity["MainActivity"]
        SettingsActivity["SettingsActivity"]
        EmulationActivity["EmulationActivity"]
        NativeLibrary["NativeLibrary (JNI)"]
    end
    
    subgraph Core["Emulation Core"]
        CoreSystem["Core::System"]
        Host["Host Interface (Core/Host.h)"]
    end
    
    MainWindow --> Host
    MainActivity --> NativeLibrary
    NativeLibrary --> Host
    Host --> CoreSystem
```

Sources:
- [Source/Core/DolphinQt/MainWindow.h:82-294]()
- [Source/Core/DolphinQt/MainWindow.cpp:1-214]()
- [Source/Core/DolphinQt/CMakeLists.txt:1-24]()
- [Source/Android/jni/MainAndroid.cpp:115-130]()
- [Source/Android/app/src/main/res/values/strings.xml:1-50]()

## Qt UI Architecture (Desktop)

The desktop UI is built using Qt and follows an object-oriented architecture where the `MainWindow` class is the central component that creates and manages other UI elements.

### Main Components

The `MainWindow` class (defined in [Source/Core/DolphinQt/MainWindow.h:82-294]()) serves as the primary container for all desktop UI components. It manages navigation, content display, and various utility windows.

**Core UI Components**

```mermaid
graph TD
    MW["MainWindow (DolphinQt/MainWindow.h)"]
    
    subgraph Navigation["Navigation Components"]
        MB["m_menu_bar (MenuBar*)"]
        TB["m_tool_bar (ToolBar*)"]
        SB["m_search_bar (SearchBar*)"]
    end
    
    subgraph Content["Content Display"]
        Stack["m_stack (QStackedWidget*)"]
        GL["m_game_list (GameList*)"]
        RW["m_render_widget (RenderWidget*)"]
    end
    
    subgraph Settings["Settings Windows"]
        SW["m_settings_window (SettingsWindow*)"]
        HW["m_hotkey_window (MappingWindow*)"]
        FW["m_freelook_window (FreeLookWindow*)"]
    end
    
    subgraph Debug["Debug Widgets (Dockable)"]
        LW["m_log_widget (LogWidget*)"]
        CW["m_code_widget (CodeWidget*)"]
        MW2["m_memory_widget (MemoryWidget*)"]
        JW["m_jit_widget (JITWidget*)"]
        RG["m_register_widget (RegisterWidget*)"]
        TW["m_thread_widget (ThreadWidget*)"]
        WW["m_watch_widget (WatchWidget*)"]
        BW["m_breakpoint_widget (BreakpointWidget*)"]
        NW["m_network_widget (NetworkWidget*)"]
        AW["m_assembler_widget (AssemblerWidget*)"]
    end
    
    MW --> MB
    MW --> TB
    MW --> SB
    MW --> Stack
    MW --> GL
    MW --> RW
    MW --> SW
    MW --> HW
    MW --> FW
    MW --> LW
    MW --> CW
    MW --> MW2
    MW --> JW
    MW --> RG
    MW --> TW
    MW --> WW
    MW --> BW
    MW --> NW
    MW --> AW
```

The main content area uses `m_stack` (QStackedWidget) to switch between the game list view and the render widget during emulation. Debug widgets are implemented as dockable Qt widgets that can be arranged by the user when "Debug Mode" is enabled.

For details, see [Qt Desktop UI](#5.1).

Sources:
- [Source/Core/DolphinQt/MainWindow.h:239-294]()
- [Source/Core/DolphinQt/MainWindow.cpp:161-203]()
- [Source/Core/DolphinQt/MainWindow.cpp:137-151]()

### Initialization Flow

The application entry point is in `Source/Core/DolphinQt/Main.cpp`, which initializes the `QApplication`, handles command-line arguments, and instantiates `MainWindow`.

```mermaid
sequenceDiagram
    participant Main as Main.cpp
    participant MW as MainWindow
    participant UI as UI Components
    participant Core as Core::System
    
    Main->>MW: Create MainWindow(system, ...)
    MW->>UI: CreateComponents()
    MW->>UI: ConnectMenuBar()
    MW->>UI: ConnectToolBar()
    MW->>UI: ConnectRenderWidget()
    MW->>UI: ConnectGameList()
    MW->>UI: ConnectHotkeys()
    MW->>MW: InitControllers()
    MW->>MW: InitCoreCallbacks()
    MW->>Core: Register callbacks
    MW->>MW: Restore state from settings
```

Sources:
- [Source/Core/DolphinQt/Main.cpp:120-214]()
- [Source/Core/DolphinQt/MainWindow.cpp:137-151]()

### MenuBar and Action Flow

The `MenuBar` class (defined in [Source/Core/DolphinQt/MenuBar.h:74-217]()) defines the application menus. Menu items are added during initialization in methods like `AddFileMenu()`, `AddEmulationMenu()`, and `AddToolsMenu()`.

| Menu Action | Signal / Action | MainWindow Slot / Logic |
|-------------|-----------------|-------------------------|
| File → Open | `MenuBar::Open` | `MainWindow::Open()` |
| Emulation → Play | `m_play_action` | `MainWindow::Play()` |
| Emulation → Stop | `m_stop_action` | `MainWindow::RequestStop()` |
| Options → Configure | `MenuBar::Configure` | `MainWindow::ShowSettingsWindow()` |
| Tools → FIFO Player | `MenuBar::ShowFIFOPlayer` | `MainWindow::ShowFIFOPlayer()` |

Sources:
- [Source/Core/DolphinQt/MenuBar.cpp:83-109]()
- [Source/Core/DolphinQt/MenuBar.cpp:111-170]()
- [Source/Core/DolphinQt/MainWindow.h:103-128]()

## Android UI Architecture

The Android UI is implemented using native Android components (Activities, Fragments) written in Kotlin/Java. It communicates with the C++ emulation core through JNI (Java Native Interface) via the `NativeLibrary` class.

**Android UI Component Structure**

```mermaid
graph TD
    subgraph Resources["Android Resources"]
        StringsXML["strings.xml\n(UI text strings)"]
        ArraysXML["arrays.xml\n(Setting options)"]
    end
    
    subgraph Activities["Android Activities"]
        MainActivity["MainActivity\n(Game list)"]
        EmulationActivity["EmulationActivity\n(Game rendering)"]
        SettingsActivity["SettingsActivity\n(Configuration)"]
    end
    
    subgraph Fragments["Settings Fragments"]
        SettingsFragment["SettingsFragment"]
        SettingsFragmentPresenter["SettingsFragmentPresenter"]
    end
    
    subgraph Native["Native Layer"]
        MainAndroid["MainAndroid.cpp\n(JNI implementation)"]
        AndroidHost["Android Host"]
        CoreSystem["Core::System"]
    end
    
    StringsXML --> Activities
    ArraysXML --> SettingsFragment
    MainActivity --> EmulationActivity
    SettingsActivity --> SettingsFragment
    SettingsFragment --> SettingsFragmentPresenter
    SettingsFragmentPresenter --> MainAndroid
    MainAndroid --> AndroidHost
    AndroidHost --> CoreSystem
```

For details, see [Android UI](#5.2).

Sources:
- [Source/Android/jni/MainAndroid.cpp:115-130]()
- [Source/Android/app/src/main/res/values/strings.xml:1-100]()
- [Source/Android/app/src/main/res/values/arrays.xml:1-206]()
- [Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/ui/SettingsFragmentPresenter.kt:41-100]()

## Settings and Configuration UI

Both platforms provide comprehensive configuration interfaces for emulation settings, graphics options, and controller mapping.

### Qt Desktop Settings

The desktop UI uses a `SettingsWindow` class that contains multiple panes for different configuration categories. The `InterfacePane` class provides UI-specific settings like language and theme.

**Settings Storage**

The Qt UI uses two storage mechanisms:

| Storage Type | Class | Purpose | Storage Location |
|-------------|-------|---------|------------------|
| UI Settings | `QSettings` | Window geometry, visibility states | `Qt.ini` |
| Core Settings | `Config::Info` | Emulation configuration | Various INI files |

The `Settings` singleton class (defined in [Source/Core/DolphinQt/Settings.h:48-189]()) manages these and provides signals for configuration changes.

Sources:
- [Source/Core/DolphinQt/Settings.cpp:111-117]()
- [Source/Core/DolphinQt/Settings/InterfacePane.cpp:88-113]()
- [Source/Core/DolphinQt/Config/SettingsWindow.cpp:1-258]()

### Qt Theme System

The desktop UI supports multiple visual themes through the `Settings::StyleType` enum. The `ApplyStyle()` method in the `Settings` class handles theme application by modifying the `QApplication` palette and style.

| StyleType | Implementation |
|-----------|----------------|
| `FusionLight` | Custom QPalette with light colors |
| `FusionDark` | Custom QPalette with dark colors |
| `User` | Custom stylesheet loaded from `User/Styles/` |

Sources:
- [Source/Core/DolphinQt/Settings.h:63-82]()
- [Source/Core/DolphinQt/Settings.cpp:158-203]()

### Android Settings System

Android settings are organized into categories managed by `SettingsFragmentPresenter`. It maps UI actions to the native configuration system using various setting models (e.g., `BooleanSetting`, `StringSetting`).

Sources:
- [Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/ui/SettingsFragmentPresenter.kt:102-170]()
- [Source/Android/app/src/main/res/values/arrays.xml:196-208]()

## Controller Configuration UI

Both platforms provide interfaces for configuring input devices, abstracting the underlying `ControllerInterface`.

### Desktop Controller Configuration

The desktop UI provides a comprehensive controller configuration system through the `MappingWindow` class and related widgets like `GamecubeControllersWidget`.

**GameCube Controller Configuration**

```mermaid
graph TD
    subgraph GCWidget["GamecubeControllersWidget (DolphinQt/Config)"]
        GCBoxes["m_gc_controller_boxes[4]\n(QComboBox*)"]
        GCButtons["m_gc_buttons[4]\n(QPushButton*)"]
    end
    
    subgraph Mapping["Mapping System"]
        MW["MappingWindow"]
        GCEmu["GCPadEmu"]
    end
    
    GCWidget --> GCButtons
    GCButtons --> MW
    MW --> GCEmu
```

Sources:
- [Source/Core/DolphinQt/Config/GamecubeControllersWidget.cpp:32-73]()
- [Source/Core/DolphinQt/Config/Mapping/GCPadEmu.cpp:14-48]()

## UI-Core Communication Flow

The communication between the UI and the emulation core follows a bidirectional pattern mediated by the `Host` interface.

```mermaid
sequenceDiagram
    participant UI as User Interface (Qt/Android)
    participant Host as Host Interface (Core/Host.h)
    participant Core as Emulation Core (Core/Core.h)
    
    UI->>Core: Core::SetState / Core::Stop
    Core->>Host: Host_UpdateTitle / Host_Message
    Host->>UI: Update UI elements / Signal dispatcher
```

Sources:
- [Source/Android/jni/MainAndroid.cpp:115-130]()
- [Source/Android/jni/MainAndroid.cpp:238-257]()
- [Source/Core/DolphinQt/Settings.cpp:50-58]()

---

