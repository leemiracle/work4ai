<!-- source: DeepWiki mcp.deepwiki.com · repo WerWolv/ImHex · page 4 User Interface · fetched 2026-11-16 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/libimhex/include/hex/api/shortcut_manager.hpp](lib/libimhex/include/hex/api/shortcut_manager.hpp)
- [lib/libimhex/include/hex/ui/view.hpp](lib/libimhex/include/hex/ui/view.hpp)
- [lib/libimhex/source/api/shortcut_manager.cpp](lib/libimhex/source/api/shortcut_manager.cpp)
- [lib/libimhex/source/ui/view.cpp](lib/libimhex/source/ui/view.cpp)
- [plugins/builtin/source/content/views.cpp](plugins/builtin/source/content/views.cpp)
- [plugins/builtin/source/content/window_decoration.cpp](plugins/builtin/source/content/window_decoration.cpp)

</details>



This page serves as a parent overview for the ImHex user interface architecture, detailing how the UI system is structured, initialized, and rendered using Dear ImGui and GLFW [plugins/builtin/source/content/window_decoration.cpp:17-27](). ImHex organizes its interface into dockable panels via the `hex::View` class [lib/libimhex/include/hex/ui/view.hpp:20](), window decorations, and a content registry system [plugins/builtin/source/content/views.cpp:26-47](). 

For detailed deep-dives into specific components, refer to the child pages listed below:
- **Main Window & Decoration**: [Main Window & Decoration](#4.1)
- **Hex Editor View**: [Hex Editor View](#4.2)
- **Data Inspector View**: [Data Inspector View](#4.3)
- **Welcome Screen**: [Welcome Screen](#4.4)
- **Settings View**: [Settings View](#4.5)
- **About Dialog & Content Store**: [About Dialog & Content Store](#4.6)
- **Data Processor View**: [Data Processor View](#4.7)
- **Analysis & Information Views**: [Analysis & Information Views](#4.8)
- **Find, Bookmarks & Tools**: [Find, Bookmarks & Tools](#4.9)
- **Text Editor Widget**: [Text Editor Widget](#4.10)
- **Tutorials & Achievements**: [Tutorials & Achievements](#4.11)

## UI Architecture Overview

The ImHex user interface is built on top of Dear ImGui with GLFW as the windowing backend [plugins/builtin/source/content/window_decoration.cpp:17-27](). The UI consists of a main window containing an `ImHexMainDock` dockspace that hosts dockable views (`hex::View`), while window decorations like menu bars, toolbars, sidebars, and footers are handled via rendering callbacks [plugins/builtin/source/content/window_decoration.cpp:150-157](). The `ContentRegistry::Views` class serves as the central hub for registering UI views [plugins/builtin/source/content/views.cpp:26-47]().

```mermaid
graph TD
    subgraph "Window System"
        Window["hex::View"]
        GLFW["GLFW Backend"]
        ImGui["ImGui Context"]
    end

    subgraph "Window Decoration - plugin::builtin"
        TitleBar["drawTitleBarBackDrop"]
        MenuBar["createNestedMenu"]
        Sidebar["SidebarState"]
        Footer["drawFooter"]
        DockSpace["ImHexMainDock"]
    end

    subgraph "View System"
        ViewRegistry["ContentRegistry::Views"]
        ViewInstances["View classes"]
    end

    subgraph "Supporting Systems"
        ShortcutManager["hex::ShortcutManager"]
        SettingsRegistry["ContentRegistry::Settings"]
    end

    Window --> GLFW
    Window --> ImGui
    
    DockSpace --> ViewRegistry
    ViewRegistry --> ViewInstances
    
    MenuBar --> ShortcutManager
    
    ViewInstances --> SettingsRegistry
```

Sources:
- [lib/libimhex/include/hex/ui/view.hpp:20-29]()
- [lib/libimhex/source/ui/view.cpp:107-119]()
- [plugins/builtin/source/content/window_decoration.cpp:54-157]()
- [plugins/builtin/source/content/views.cpp:26-47]()

## View System Hierarchy

ImHex organizes functionality in dockable views derived from the `hex::View` base class [lib/libimhex/include/hex/ui/view.hpp:20](). Views are registered via `ContentRegistry::Views::add<T>()` [plugins/builtin/source/content/views.cpp:26-47]() and their open/closed states are tracked and persisted through the `LayoutManager` [plugins/builtin/source/content/views.cpp:49-66]().

```mermaid
classDiagram
    class View {
        <<Abstract>>
        #UnlocalizedString m_unlocalizedViewName
        #bool m_windowOpen
        #bool m_focused
        +getName() std::string
        +shouldProcess() bool
        +shouldDraw() bool
        +draw(ImGuiWindowFlags extraFlags)*
        +drawContent()*
        +onOpen()
        +onClose()
    }
    class Window {
        #ImGuiWindow* m_focusedSubWindow
        +drawHelpText()*
        +allowScroll() bool
    }
    class Special {
        +draw(ImGuiWindowFlags extraFlags)
    }
    class Floating {
        +shouldStoreWindowState() bool
    }
    class Scrolling {
        +allowScroll() bool
    }
    class Modal {
        +draw(ImGuiWindowFlags extraFlags)
    }

    View <|-- Window
    View <|-- Special
    View <|-- Modal
    Window <|-- Floating
    Window <|-- Scrolling
```

### View Types and Subclasses
- **`View::Window`**: The standard dockable window container implementing focus restoration (`handleFocusRestoration`) [lib/libimhex/include/hex/ui/view.hpp:148-169]().
- **`View::Scrolling`**: A specialized window subclass providing automated scrolling bounds [lib/libimhex/include/hex/ui/view.hpp:197-205]().
- **`View::Floating`**: Non-dockable floating windows that do not persist their state (`shouldStoreWindowState` returns `false`) [lib/libimhex/include/hex/ui/view.hpp:184-192]().
- **`View::Modal`**: Blocking modal dialogs rendered on top of the main dockspace [lib/libimhex/include/hex/ui/view.hpp:130]().
- **`View::Special`**: Views that bypass default window wrappers to render custom UI containers [lib/libimhex/include/hex/ui/view.hpp:175-180]().

Sources:
- [lib/libimhex/include/hex/ui/view.hpp:20-205]()
- [lib/libimhex/source/ui/view.cpp:19-190]()
- [plugins/builtin/source/content/views.cpp:26-66]()

## Shortcut Management

Keyboard interactions across views and global scopes are managed by `hex::ShortcutManager` [lib/libimhex/include/hex/api/shortcut_manager.hpp:86](). Shortcuts support combination modifiers such as `CTRL`, `ALT`, `SHIFT`, `SUPER`, and `CurrentView` [lib/libimhex/include/hex/api/shortcut_manager.hpp:40-48](). View-specific shortcuts are evaluated against the active view using `ShortcutManager::addShortcut` [lib/libimhex/include/hex/api/shortcut_manager.hpp:115-116](), while global shortcuts are processed via `ShortcutManager::addGlobalShortcut` [lib/libimhex/include/hex/api/shortcut_manager.hpp:104-105]().

Sources:
- [lib/libimhex/include/hex/api/shortcut_manager.hpp:40-116]()
- [lib/libimhex/source/api/shortcut_manager.cpp:25-82]()

## Summary of UI Views & Child Pages

| Section | Child Page Title | Key Components & Classes |
| ------- | ---------------- | ------------------------ |
| **4.1** | [Main Window & Decoration](#4.1) | `window_decoration.cpp`, `createNestedMenu`, `drawFooter`, title bar backdrop, native menu integration. |
| **4.2** | [Hex Editor View](#4.2) | `ViewHexEditor`, `ui::HexEditor`, data rendering, highlighting, minimap, popup find/goto/fill. |
| **4.3** | [Data Inspector View](#4.3) | `ViewDataInspector`, binary interpretation, type handlers, custom encodings, Pattern Language integration. |
| **4.4** | [Welcome Screen](#4.4) | Startup splash screen, recent files manager, crash recovery, auto-backup initialization tasks. |
| **4.5** | [Settings View](#4.5) | `ViewSettings`, settings widgets (`ScalingWidget`), persistence via `settings.json`, theme manager. |
| **4.6** | [About Dialog & Content Store](#4.6) | `ViewAbout` modal, `ViewStore` content store backed by GitHub and tips APIs. |
| **4.7** | [Data Processor View](#4.7) | `ViewDataProcessor`, node-based visual data flow, pull-based execution model, custom node types. |
| **4.8** | [Analysis & Information Views](#4.8) | `ViewInformation`, entropy, byte distribution, digram diagrams, libmagic file ID, YARA rule scanner. |
| **4.9** | [Find, Bookmarks & Tools](#4.9) | `ViewFind` search engine, `ViewBookmarks` annotation system, patches view, tools panel (demangler, color picker). |
| **4.10** | [Text Editor Widget](#4.10) | Plugins/ui text editor component, syntax highlighting, UTF-8 support, code folding, line comments. |
| **4.11** | [Tutorials & Achievements](#4.11) | `TutorialManager` guided tours, achievement manager, `ViewAchievements`, logs view. |

Sources:
- [plugins/builtin/source/content/views.cpp:26-47]()
- [plugins/builtin/source/content/window_decoration.cpp:45-54]()

---

