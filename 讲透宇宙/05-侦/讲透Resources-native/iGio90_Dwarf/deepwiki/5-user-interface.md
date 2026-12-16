<!-- source: DeepWiki mcp.deepwiki.com · repo iGio90/Dwarf · page 5 User Interface · fetched 2026-11-16 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dwarf_debugger/lib/adb.py](dwarf_debugger/lib/adb.py)
- [dwarf_debugger/ui/app.py](dwarf_debugger/ui/app.py)
- [dwarf_debugger/ui/panels/panel_java_trace.py](dwarf_debugger/ui/panels/panel_java_trace.py)
- [dwarf_debugger/ui/widgets/device_bar.py](dwarf_debugger/ui/widgets/device_bar.py)
- [dwarf_debugger/version.py](dwarf_debugger/version.py)
- [requirements.txt](requirements.txt)

</details>



This page describes the PyQt5 UI layer of Dwarf: how the main window is structured, how panels and dock widgets are created and destroyed during a session lifecycle, and how PyQt5 signals wire the UI components to the core debugger engine.

For documentation on the `Dwarf` core engine and its signal catalogue, see [Core Debugger Engine](#4). For the session lifecycle managed by `SessionManager`, see [Session Management](#4.2). For Android-specific UI elements like `DeviceBar`, see also [Device Window and Device Bar](#5.2).

---

## Overview

The UI layer is built on PyQt5 and centers on `AppWindow`, a `QMainWindow` subclass defined in [dwarf_debugger/ui/app.py](). `AppWindow` holds a central `QTabWidget` (`main_tabs`) and several `QDockWidget` panels arranged around it. All panels are created **lazily** — they are only instantiated when first requested, either by the session configuration or by an incoming debugger event.

UI elements are wired to the `Dwarf` core exclusively through PyQt5 signals. `AppWindow` subscribes to signals emitted by the `Dwarf` instance and routes data to the relevant panel without direct inter-panel coupling.

---

## Window Structure

**Diagram: AppWindow layout and component placement**

```mermaid
graph TD
    subgraph "AppWindow (QMainWindow)"
        MB["MenuBar\n_setup_main_menu()"]
        SB["StatusBar + QProgressBar\nprogressbar / statusbar"]

        subgraph "main_tabs (QTabWidget)"
            T1["debug\nQDebugPanel"]
            T2["modules\nModulesPanel"]
            T3["ranges\nRangesPanel"]
            T4["jvm-tracer\nJavaTracePanel"]
            T5["jvm-debugger\nJavaExplorerPanel"]
            T6["jvm-inspector\nJavaInspector"]
            T7["objc-inspector\nObjCInspector"]
            T8["data\nDataPanel"]
            T9["search\nSearchPanel"]
            T10["smali\nSmaliPanel"]
        end

        subgraph "DockWidgets (Left)"
            DL1["watchpoints_dwidget\nWatchpointsWidget"]
            DL2["breakpoint_dwiget\nBreakpointsWidget"]
            DL3["bookmarks_dwiget\nBookmarksWidget"]
        end

        subgraph "DockWidgets (Right)"
            DR1["registers_dock\nContextWidget"]
            DR2["backtrace_dock\nBacktraceWidget"]
            DR3["threads_dock\nThreadsWidget"]
        end

        subgraph "DockWidgets (Bottom)"
            DB1["console_dock\nConsoleWidget"]
        end
    end
```

Sources: [dwarf_debugger/ui/app.py:60-92](), [dwarf_debugger/ui/app.py:458-616]()

---

## Lazy UI Element Creation

All panels and dock widgets are created on demand by `_create_ui_elem(elem: str)`. The `elem` string is a lowercase key such as `"modules"`, `"registers"`, `"console"`, etc. Each created widget is tracked in the `_ui_elems` list.

**Diagram: _create_ui_elem dispatch map**

```mermaid
flowchart LR
    subgraph "AppWindow._create_ui_elem(elem)"
        Input["elem: str"]
    end

    Input -- "watchpoints" --> A["WatchpointsWidget\naddDockWidget(Left)"]
    Input -- "breakpoints" --> B["BreakpointsWidget\naddDockWidget(Left)"]
    Input -- "bookmarks" --> C["BookmarksWidget\naddDockWidget(Left)"]
    Input -- "registers" --> D["ContextWidget\naddDockWidget(Right)"]
    Input -- "console" --> E["ConsoleWidget\naddDockWidget(Bottom)"]
    Input -- "backtrace" --> F["BacktraceWidget\naddDockWidget(Right)"]
    Input -- "threads" --> G["ThreadsWidget\naddDockWidget(Right)"]
    Input -- "debug" --> H["QDebugPanel\nmain_tabs.addTab"]
    Input -- "modules" --> I["ModulesPanel\nmain_tabs.addTab"]
    Input -- "ranges" --> J["RangesPanel\nmain_tabs.addTab"]
    Input -- "jvm-tracer" --> K["JavaTracePanel\nmain_tabs.addTab"]
    Input -- "jvm-debugger" --> L["JavaExplorerPanel\nmain_tabs.addTab"]
    Input -- "jvm-inspector" --> M["JavaInspector\nmain_tabs.addTab"]
    Input -- "objc-inspector" --> N["ObjCInspector\nmain_tabs.addTab"]
    Input -- "data" --> O["DataPanel\nmain_tabs.addTab"]
    Input -- "search" --> P["SearchPanel\nmain_tabs.addTab"]
    Input -- "smali" --> Q["SmaliPanel\nmain_tabs.addTab"]
```

Sources: [dwarf_debugger/ui/app.py:458-616]()

Panels not in `_ui_elems` are imported locally at creation time (e.g., `from dwarf_debugger.ui.panels.panel_modules import ModulesPanel`). This avoids unnecessary imports at startup.

After creation, `onSystemUIElementCreated` is emitted with the element name and the widget instance, allowing plugins to receive a reference.

---

## Session Lifecycle Integration

`AppWindow` holds a `SessionManager` instance and connects to its three lifecycle signals:

| Signal | Handler | Effect |
|---|---|---|
| `sessionCreated` | `session_created()` | Builds menu, creates session UI elements, connects `Dwarf` signals |
| `sessionStopped` | `session_stopped()` | Clears tabs and dock widgets, resets `_ui_elems` |
| `sessionClosed` | `session_closed()` | Hides main window, re-shows `WelcomeDialog` if available |

On `session_created`, the session's `session_ui_sections` list determines which elements are immediately created. Dwarf core signals are also connected at this point.

Sources: [dwarf_debugger/ui/app.py:717-813]()

---

## Dwarf Core Signal Subscriptions

After a session is created, `AppWindow.session_created()` connects to the following signals on the `Dwarf` instance:

**Diagram: Dwarf → AppWindow signal wiring**

```mermaid
flowchart LR
    subgraph "Dwarf (core.py)"
        S1["onProcessAttached"]
        S2["onProcessDetached"]
        S3["onScriptLoaded"]
        S4["onSetRanges"]
        S5["onSetModules"]
        S6["onAddNativeBreakpoint"]
        S7["onApplyContext"]
        S8["onThreadResumed"]
        S9["onHitModuleInitializationBreakpoint"]
        S10["onSetData"]
        S11["onLogToConsole"]
        S12["onLogEvent"]
    end

    subgraph "AppWindow handlers"
        H1["_on_attached()\nsetWindowTitle"]
        H2["_on_detached()\nQDialogDetached or stop session"]
        H3["_on_script_loaded()\nrestore_session"]
        H4["_on_setranges()\nshow ranges tab"]
        H5["_on_setmodules()\nshow modules tab"]
        H6["_on_add_breakpoint()\nadd memory highlight"]
        H7["_apply_context()\nupdate registers/backtrace/jvm"]
        H8["on_tid_resumed()\nclear context widgets"]
        H9["_on_hit_module_initialization_breakpoint()\njump to module base"]
        H10["_on_set_data()\nshow data tab"]
        H11["_log_js_output()\nConsoleWidget.log"]
        H12["_log_event()\nevents_console.log"]
    end

    S1 --> H1
    S2 --> H2
    S3 --> H3
    S4 --> H4
    S5 --> H5
    S6 --> H6
    S7 --> H7
    S8 --> H8
    S9 --> H9
    S10 --> H10
    S11 --> H11
    S12 --> H12
```

Sources: [dwarf_debugger/ui/app.py:725-738](), [dwarf_debugger/ui/app.py:888-1082]()

---

## Menu Structure

The menu bar is built by `_setup_main_menu()` each time a session is created. It is cleared on `session_stopped`.

| Menu | Contents |
|---|---|
| **Dwarf** | Theme submenu (Black/Dark/Light), Update (if newer version), Close |
| **Session menu** | Provided by `session.main_menu`; contains Resume, Restart, Detach, Step actions |
| **Plugins** | One sub-menu per loaded plugin, populated via `plugin_instance.__get_top_menu_actions__()` |
| **View** | Panels submenu (Search, Modules, Ranges), Debug submenu, Hide/Show all dock widgets |
| **Debug** | Only shown when `dwarf_args.debug_script` is set; contains Reload core, Debug dwarf js |
| **Tools** | Populated from `prefs.get('tools')`; each entry launches an external command |
| **About** | Links to GitHub, documentation, API, Slack; Info dialog via `AboutDialog` |

Sources: [dwarf_debugger/ui/app.py:207-317]()

---

## `AppWindow` Signals

`AppWindow` itself emits three signals that plugins and external components can subscribe to:

| Signal | Signature | When emitted |
|---|---|---|
| `onRestart` | `()` | After a Dwarf self-update completes |
| `onSystemUIElementCreated` | `(str, QWidget)` | After any panel is created via `_create_ui_elem` |
| `onSystemUIElementRemoved` | `(str)` | When a tab is closed via `_on_close_tab` |
| `switchTabRequest` | `(str)` | Available for external callers to request tab switches |

Sources: [dwarf_debugger/ui/app.py:39-42]()

---

## `show_main_tab` and Tab Navigation

`show_main_tab(name: str)` is the primary method for switching the active tab. If the named element has not yet been created, it calls `_create_ui_elem` first. It maps the string key to a panel reference and calls `main_tabs.setCurrentIndex`.

```
show_main_tab('modules')   # creates ModulesPanel if needed, then focuses it
show_main_tab('jvm-tracer')
show_main_tab('data')
```

`jump_to_address(ptr, view=0, show_panel=True)` is a convenience wrapper that switches to the `debug` tab and delegates to `debug_panel.jump_to_address`.

Sources: [dwarf_debugger/ui/app.py:400-432]()

---

## Theme and Font

On construction, `AppWindow` reads the `dwarf_ui_theme` preference (defaulting to `"dark"`) and calls `utils.set_theme`. Three fonts are loaded from assets: `Anton.ttf`, `OpenSans-Regular.ttf`, and `OpenSans-Bold.ttf`. Font size defaults to 12px and is read from the `dwarf_ui_font_size` preference.

Window geometry and dock layout are persisted via `QSettings` to `dwarf_window_pos.ini` and restored on `session_created`. They are saved in `closeEvent`.

Sources: [dwarf_debugger/ui/app.py:99-130](), [dwarf_debugger/ui/app.py:816-834]()

---

## `DeviceBar` Widget

`DeviceBar` ([dwarf_debugger/ui/widgets/device_bar.py]()) is a `QWidget` used in the `DeviceWindow` dialog during the Android attach flow. It is only active when `device_type == 'usb'`.

It uses two `QThread` subclasses for background operations:

| Thread class | Signal(s) | Purpose |
|---|---|---|
| `DevicesUpdateThread` | `onAddDevice(dict)`, `onDevicesUpdated` | Calls `frida.get_device_manager().enumerate_devices()` and emits one `onAddDevice` per result |
| `FridaUpdateThread` | `onStatusUpdate(str)`, `onFinished`, `onError(str)` | Downloads frida-server `.xz`, extracts it, pushes to device via `Adb`, and starts the server |

The bar surface shows a status label and up to four context-sensitive buttons:

| Button | Condition shown |
|---|---|
| `_install_btn` ("Install Frida") | Frida not found on device |
| `_start_btn` ("Start Frida") | Frida present but not running |
| `_update_btn` ("Update Frida") | Older version running, newer available |
| `_restart_btn` ("Restart Frida") | Latest version already running |

`DeviceBar` emits three signals:

| Signal | Payload | Meaning |
|---|---|---|
| `onDeviceUpdated` | `str` (device id) | Frida is running and ready on the selected device |
| `onDeviceSelected` | `str` (device id) | User confirmed a device selection |
| `onDeviceChanged` | `str` (device id) | User changed the active device in the combo box |

Sources: [dwarf_debugger/ui/widgets/device_bar.py:32-496]()

---

## `JavaTracePanel`

`JavaTracePanel` ([dwarf_debugger/ui/panels/panel_java_trace.py:240-403]()) is the tab-hosted panel for Java method tracing. It is composed of two modes controlled by `setup_splitter` visibility:

- **Setup mode**: A horizontal splitter showing `trace_list` (classes selected for tracing) alongside `class_list` (all enumerated classes). Double-clicking a class in `class_list` moves it to `trace_list`.
- **Trace mode**: `setup_splitter` is hidden and `events_list` (`JavaTraceView`) is shown.

### Control Methods

| Method | Action |
|---|---|
| `start_trace()` | Calls `dwarf_api('startJavaTracer', [trace_classes])`, switches to trace mode |
| `pause_trace()` | Calls `dwarf_api('stopJavaTracer')`, stays in trace mode |
| `stop_trace()` | Calls `dwarf_api('stopJavaTracer')`, switches back to setup mode and clears events |

### Signal Connections

| Dwarf signal | Handler | Effect |
|---|---|---|
| `onJavaTraceEvent` | `on_event(data)` | Appends event dict to `JavaTraceView.data` |
| `onEnumerateJavaClassesStart` | `on_enumeration_start()` | Clears `class_list` |
| `onEnumerateJavaClassesMatch` | `on_enumeration_match(java_class)` | Adds class to `class_list`; auto-adds prefixed classes to `trace_list` |
| `onEnumerateJavaClassesComplete` | `on_enumeration_complete()` | Sorts both lists |

### Event Data Format

`on_event` receives a 4-tuple `(trace, event, clazz, data)`:

| Field | Type | Description |
|---|---|---|
| `trace` | `str` | Expected value: `"java_trace"` |
| `event` | `str` | `"enter"` (method called) or `"leave"` (method returned) |
| `clazz` | `str` | Fully qualified class and method name |
| `data` | `str` | Argument values (enter) or return value (leave), as a comma-separated string |

### `JavaTraceView` Custom Renderer

`JavaTraceView` (`QAbstractScrollArea`) renders trace events by painting directly in `paintEvent`. `enter` events are drawn as a right-pointing arrow polygon in `yellowgreen`; `leave` events as a left-pointing polygon in `crimson`. Auto-scroll to the bottom is disabled once the user manually scrolls up; it resumes when the user scrolls back to the bottom.

Sources: [dwarf_debugger/ui/panels/panel_java_trace.py:27-403]()

---

