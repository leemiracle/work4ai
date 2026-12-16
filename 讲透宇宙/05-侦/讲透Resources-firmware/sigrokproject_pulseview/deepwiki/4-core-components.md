<!-- source: DeepWiki mcp.deepwiki.com · repo sigrokproject/pulseview · page 4 Core Components · fetched 2026-11-16 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pv/dialogs/settings.cpp](pv/dialogs/settings.cpp)
- [pv/dialogs/settings.hpp](pv/dialogs/settings.hpp)
- [pv/globalsettings.cpp](pv/globalsettings.cpp)
- [pv/globalsettings.hpp](pv/globalsettings.hpp)
- [pv/mainwindow.cpp](pv/mainwindow.cpp)
- [pv/mainwindow.hpp](pv/mainwindow.hpp)
- [pv/session.cpp](pv/session.cpp)
- [pv/session.hpp](pv/session.hpp)
- [pv/storesession.cpp](pv/storesession.cpp)
- [pv/toolbars/mainbar.cpp](pv/toolbars/mainbar.cpp)
- [pv/toolbars/mainbar.hpp](pv/toolbars/mainbar.hpp)

</details>



This page documents the essential components that form the backbone of PulseView's architecture. These components provide the application framework, coordinate data acquisition, manage hardware devices, and maintain application state.

For details on view rendering and signal visualization, see [Visualization System](#7). For protocol decoding specifics, see [Protocol Decoding](#6). For data storage mechanisms, see [Data Layer](#5).

## Overview

The core components establish PulseView's operational structure through several key classes:

| Component | Primary Class | Responsibility |
|-----------|--------------|----------------|
| Application Window | `MainWindow` | Tab-based session container, UI orchestration |
| Data Acquisition | `Session` | Device control, signal management, acquisition coordination |
| Device Abstraction | `DeviceManager` | Hardware discovery, connection management |
| User Controls | `MainBar` | Toolbar with device/sample configuration |
| Configuration | `GlobalSettings` | Application-wide settings, theme management |
| Persistence | `StoreSession` | Data export, session saving |

Sources: [pv/mainwindow.hpp:67-180](), [pv/session.hpp:117-331](), [pv/globalsettings.hpp:51-148]()

## Architecture Overview

```mermaid
graph TB
    App["Application<br/>(main.cpp)"]
    DM["DeviceManager"]
    MW["MainWindow"]
    GS["GlobalSettings<br/>(QSettings)"]
    
    S1["Session 1"]
    S2["Session 2"]
    SN["Session N"]
    
    MW_Tab["QTabWidget<br/>session_selector_"]
    MW_Windows["session_windows_<br/>map&lt;Session*, QMainWindow*&gt;"]
    
    MB1["MainBar"]
    MB2["MainBar"]
    
    Views1["views_<br/>vector&lt;ViewBase&gt;"]
    Views2["views_<br/>vector&lt;ViewBase&gt;"]
    
    Device1["devices::Device"]
    Device2["devices::Device"]
    
    App --> MW
    App --> DM
    App --> GS
    
    MW --> DM
    MW --> MW_Tab
    MW --> MW_Windows
    
    MW_Windows --> S1
    MW_Windows --> S2
    MW_Windows --> SN
    
    S1 --> MB1
    S1 --> Views1
    S1 --> Device1
    S1 --> DM
    
    S2 --> MB2
    S2 --> Views2
    S2 --> Device2
    S2 --> DM
    
    MB1 -.query.-> Device1
    MB2 -.query.-> Device2
    
    DM --> Device1
    DM --> Device2
```

**Core Component Relationships**

This diagram shows how `MainWindow` manages multiple `Session` instances through a tab-based interface. Each `Session` owns its `MainBar` toolbar, view list, and device reference. All sessions share a single `DeviceManager` and `GlobalSettings` instance.

Sources: [pv/mainwindow.hpp:154-167](), [pv/session.hpp:282-289](), [pv/mainwindow.cpp:72-84]()

## Component Responsibilities

### MainWindow: Application Shell

The `MainWindow` class serves as the top-level application container, managing multiple concurrent sessions through a tabbed interface.

**Key Responsibilities:**
- Session lifecycle management (`add_session()`, `remove_session()`)
- View creation and destruction (`add_view()`, `remove_view()`)
- Sub-window management for decoder selector
- Tab switching and focus tracking
- Global keyboard shortcuts
- UI state persistence

**Core Data Members:**

```cpp
// Session management
list<shared_ptr<Session>> sessions_;
shared_ptr<Session> last_focused_session_;

// View tracking
map<QDockWidget*, shared_ptr<views::ViewBase>> view_docks_;
map<shared_ptr<Session>, QMainWindow*> session_windows_;

// UI controls
QTabWidget session_selector_;
QToolButton *new_session_button_, *run_stop_button_, *settings_button_;
```

Sources: [pv/mainwindow.hpp:154-180](), [pv/mainwindow.cpp:334-365](), [pv/mainwindow.cpp:134-236]()

### Session: Acquisition Coordinator

The `Session` class coordinates data acquisition, signal management, and view synchronization for a single acquisition session.

**Key Responsibilities:**
- Device selection and configuration
- Capture state management (`Stopped`, `AwaitingTrigger`, `Running`)
- Signal base management (logic, analog, decode, math signals)
- View registration and notification
- Segment tracking and sample counting
- Settings persistence (save/restore setup)

**Core Data Members:**

```cpp
// Device and data
DeviceManager &device_manager_;
shared_ptr<devices::Device> device_;
vector<shared_ptr<data::SignalBase>> signalbases_;
shared_ptr<data::Logic> logic_data_;

// Views and UI
vector<shared_ptr<views::ViewBase>> views_;
shared_ptr<views::ViewBase> main_view_;
shared_ptr<pv::toolbars::MainBar> main_bar_;

// Capture state
capture_state capture_state_;  // Stopped/AwaitingTrigger/Running
std::thread sampling_thread_;
mutable mutex sampling_mutex_;
```

Sources: [pv/session.hpp:279-321](), [pv/session.cpp:120-131](), [pv/session.cpp:800-842]()

### MainBar: User Controls

The `MainBar` toolbar provides device selection, sample configuration, and acquisition controls.

```mermaid
graph LR
    MB["MainBar<br/>(QToolBar)"]
    
    DS["device_selector_<br/>DeviceToolButton"]
    CB["configure_button_<br/>PopupToolButton"]
    ChB["channels_button_<br/>PopupToolButton"]
    SC["sample_count_<br/>SweepTimingWidget"]
    SR["sample_rate_<br/>SweepTimingWidget"]
    
    DevOpts["DeviceOptions<br/>Popup"]
    ChanPop["Channels<br/>Popup"]
    
    MB --> DS
    MB --> CB
    MB --> ChB
    MB --> SC
    MB --> SR
    
    CB -.shows.-> DevOpts
    ChB -.shows.-> ChanPop
    
    DS -.selects.-> Session
    SC -.configures.-> Session
    SR -.configures.-> Session
```

**MainBar Control Widgets**

The toolbar contains specialized widgets for device control and sample configuration. `DeviceToolButton` shows available devices, `PopupToolButton` instances display configuration popups, and `SweepTimingWidget` controls handle sample rate/count.

Sources: [pv/toolbars/mainbar.hpp:159-190](), [pv/toolbars/mainbar.cpp:91-296]()

**Configuration Flow:**

| User Action | Method | Effect |
|-------------|--------|--------|
| Change sample rate | `on_sample_rate_changed()` → `commit_sample_rate()` | Updates device via `ConfigKey::SAMPLERATE` |
| Change sample count | `on_sample_count_changed()` → `commit_sample_count()` | Updates device via `ConfigKey::LIMIT_SAMPLES` |
| Select device | `on_device_selected()` → `session_.select_device()` | Switches active hardware device |
| Configure channels | `channels_button_` popup | Opens `Channels` popup for enable/disable |

Sources: [pv/toolbars/mainbar.cpp:572-625](), [pv/toolbars/mainbar.cpp:773-787]()

### GlobalSettings: Configuration Management

The `GlobalSettings` class extends `QSettings` to provide application-wide configuration with change tracking and observer notifications.

**Key Features:**
- Theme management (light/dark themes with color schemes)
- Language selection with runtime switching
- View preferences (colors, heights, behaviors)
- Decoder export format configuration
- Change tracking for undo capability

**Settings Categories:**

```cpp
// General settings
static const QString Key_General_Language;
static const QString Key_General_Theme;
static const QString Key_General_Style;
static const QString Key_General_SaveWithSetup;

// View settings
static const QString Key_View_ColoredBG;
static const QString Key_View_ShowSamplingPoints;
static const QString Key_View_DefaultDivHeight;
static const QString Key_View_CursorFillColor;

// Decoder settings
static const QString Key_Dec_ExportFormat;
static const QString Key_Dec_AlwaysShowAllRows;
```

Sources: [pv/globalsettings.hpp:51-86](), [pv/globalsettings.cpp:51-81]()

**Observer Pattern:**

```mermaid
graph TB
    GS["GlobalSettings"]
    CB1["GlobalSettingsInterface<br/>Implementation 1"]
    CB2["GlobalSettingsInterface<br/>Implementation 2"]
    CBN["GlobalSettingsInterface<br/>Implementation N"]
    
    GS -->|"setValue(key, value)"| Notify["Notify all observers"]
    Notify -->|"on_setting_changed(key, value)"| CB1
    Notify -->|"on_setting_changed(key, value)"| CB2
    Notify -->|"on_setting_changed(key, value)"| CBN
    
    CB1 -.register via.-> AddHandler["add_change_handler(cb)"]
    CB2 -.register via.-> AddHandler
    CBN -.register via.-> AddHandler
    
    AddHandler --> GS
```

**GlobalSettings Observer Pattern**

Components implement `GlobalSettingsInterface` and register via `add_change_handler()`. When `setValue()` is called, all registered observers receive `on_setting_changed()` notifications.

Sources: [pv/globalsettings.hpp:44-48](), [pv/globalsettings.cpp:275-304]()

## Lifecycle and Initialization

### Application Startup Sequence

```mermaid
sequenceDiagram
    participant Main as main()
    participant App as Application
    participant MW as MainWindow
    participant GS as GlobalSettings
    participant DM as DeviceManager
    participant S as Session
    
    Main->>App: create
    Main->>GS: set_defaults_where_needed()
    Main->>GS: apply_theme()
    Main->>GS: apply_language()
    
    Main->>DM: create(context)
    Note over DM: Enumerate devices
    
    Main->>MW: create(device_manager)
    MW->>MW: setup_ui()
    MW->>MW: restore_ui_settings()
    
    alt File to open
        Main->>MW: add_session_with_file()
    else Default session
        Main->>MW: add_default_session()
    end
    
    MW->>S: create(device_manager, name)
    MW->>S: add_view(ViewTypeTrace)
    S->>S: update_signals()
```

**Application Initialization Flow**

The startup sequence initializes global settings, creates the device manager to enumerate hardware, constructs the main window, and establishes the first session with a default view.

Sources: [pv/mainwindow.cpp:72-84](), [pv/mainwindow.cpp:334-365](), [pv/mainwindow.cpp:420-448]()

### Session Creation Flow

When a new session is created via `MainWindow::add_session()`:

1. **Create Session Object**: Instantiate `Session` with `DeviceManager` reference and unique name
2. **Create Session Window**: Allocate dedicated `QMainWindow` for session's dock widgets
3. **Add Tab**: Insert window into `session_selector_` tab widget
4. **Create Main View**: Call `add_view(ViewTypeTrace)` to create initial trace view
5. **Create MainBar**: First view creation instantiates `MainBar` toolbar
6. **Connect Signals**: Wire session state changes to UI updates

Sources: [pv/mainwindow.cpp:334-365](), [pv/mainwindow.cpp:134-236]()

## Inter-Component Communication

### Signal/Slot Connections

The core components use Qt's signal/slot mechanism for event propagation:

**Session → MainWindow:**
```cpp
// Session state changes
connect(session.get(), SIGNAL(capture_state_changed(int)),
    this, SLOT(on_session_capture_state_changed(int)));

connect(session.get(), SIGNAL(device_changed()),
    this, SLOT(on_session_device_changed()));

connect(session.get(), SIGNAL(name_changed()),
    this, SLOT(on_session_name_changed()));
```

**MainBar → Session:**
```cpp
// Device selection
connect(&device_selector_, SIGNAL(device_selected()),
    this, SLOT(on_device_selected()));

// Sample configuration
connect(&sample_count_, SIGNAL(value_changed()),
    this, SLOT(on_sample_count_changed()));

connect(&sample_rate_, SIGNAL(value_changed()),
    this, SLOT(on_sample_rate_changed()));
```

**Session → Views:**
```cpp
// Trigger events
connect(&session, SIGNAL(trigger_event(int, util::Timestamp)),
    view, SLOT(trigger_event(int, util::Timestamp)));

// Data updates
connect(&session, SIGNAL(data_received()),
    view, SLOT(on_data_received()));
```

Sources: [pv/mainwindow.cpp:194-199](), [pv/mainwindow.cpp:341-348](), [pv/toolbars/mainbar.cpp:244-271]()

### Acquisition State Management

```mermaid
stateDiagram-v2
    [*] --> Stopped
    
    Stopped --> AwaitingTrigger: start_capture()
    AwaitingTrigger --> Running: feed_in_trigger()
    Running --> Stopped: stop_capture()
    AwaitingTrigger --> Stopped: stop_capture()
    
    Stopped --> Stopped: device_changed()
    
    note right of Stopped
        capture_state_ = Stopped
        UI controls enabled
        device configurable
    end note
    
    note right of AwaitingTrigger
        capture_state_ = AwaitingTrigger
        UI controls disabled
        waiting for trigger condition
    end note
    
    note right of Running
        capture_state_ = Running
        UI controls disabled
        sampling_thread_ active
        data_feed_in() callbacks
    end note
```

**Session Capture State Machine**

The `Session::capture_state` enum tracks acquisition progress. State transitions occur via `start_capture()`, `stop_capture()`, and trigger detection. The `MainBar` reflects state by enabling/disabling UI controls.

Sources: [pv/session.hpp:122-126](), [pv/session.cpp:800-852](), [pv/toolbars/mainbar.cpp:313-322]()

## Settings Persistence

### Session Setup Storage

Sessions can save and restore their configuration using Qt's `QSettings` infrastructure:

**Save Operations:**
```cpp
void Session::save_setup(QSettings &settings) const {
    // Save channel configurations
    for (const shared_ptr<data::SignalBase>& base : signalbases_) {
        settings.beginGroup(base->internal_name());
        base->save_settings(settings);
        settings.endGroup();
    }
    
    // Save decode signals
    settings.setValue("decode_signals", decode_signal_count);
    
    // Save view states
    settings.beginGroup("view0");
    main_view_->save_settings(settings);
    settings.endGroup();
}
```

**Restore Operations:**
```cpp
void Session::restore_setup(QSettings &settings) {
    // Restore channels
    for (shared_ptr<data::SignalBase> base : signalbases_) {
        settings.beginGroup(base->internal_name());
        base->restore_settings(settings);
        settings.endGroup();
    }
    
    // Restore decode signals
    int decode_signal_count = settings.value("decode_signals").toInt();
    for (int i = 0; i < decode_signal_count; i++) {
        shared_ptr<data::DecodeSignal> signal = add_decode_signal();
        signal->restore_settings(settings);
    }
}
```

Sources: [pv/session.cpp:221-306](), [pv/session.cpp:376-467]()

### Application Settings Storage

`MainWindow` saves UI geometry and active sessions:

```cpp
void MainWindow::save_sessions() {
    QSettings settings;
    int id = 0;
    
    for (shared_ptr<Session>& session : sessions_) {
        // Skip demo device sessions
        if (session->device() && !is_demo_device(session->device())) {
            settings.beginGroup("Session" + QString::number(id++));
            session->save_settings(settings);
            settings.endGroup();
        }
    }
    
    settings.setValue("sessions", id);
}
```

Sources: [pv/mainwindow.cpp:450-489](), [pv/mainwindow.cpp:601-624]()

## Data Export with StoreSession

The `StoreSession` class handles asynchronous data export to various formats:

```mermaid
graph TB
    User["User Action"]
    MainBar["MainBar::export_file()"]
    SS["StoreSession"]
    Thread["store_proc()<br/>worker thread"]
    Output["sigrok::Output"]
    File["Output File"]
    
    User -->|"Select format & file"| MainBar
    MainBar -->|"create"| SS
    MainBar -->|"start()"| SS
    
    SS -->|"spawn"| Thread
    
    Thread -->|"get_samples()"| LogicSegment["LogicSegment"]
    Thread -->|"get_samples()"| AnalogSegment["AnalogSegment"]
    
    LogicSegment -->|"sample data"| Thread
    AnalogSegment -->|"sample data"| Thread
    
    Thread -->|"create_logic_packet()<br/>create_analog_packet()"| Output
    Output -->|"receive(packet)"| FormatStr["formatted string"]
    FormatStr -->|"write"| File
    
    Thread -.progress updates.-> SS
    SS -.progress_updated() signal.-> ProgressDlg["Progress Dialog"]
```

**Data Export Pipeline**

`StoreSession` spawns a worker thread that reads samples from segments, packages them into sigrok packets, passes them through the output format, and writes the result to disk. Progress updates are signaled back to the UI.

Sources: [pv/storesession.cpp:59-75](), [pv/storesession.cpp:93-212](), [pv/storesession.cpp:225-324]()

### Export File Format Selection

```cpp
// Create output with device and options
output_ = output_format_->create_output(file_name_, device, options);

// Send metadata header
auto meta = context->create_meta_packet(
    {{ConfigKey::SAMPLERATE, Glib::Variant<guint64>::create(samplerate)}});
output_->receive(meta);

// Send data packets
for (each sample block) {
    auto logic = context->create_logic_packet(data, size, unit_size);
    const string output_str = output_->receive(logic);
    output_stream_ << output_str;
}
```

Sources: [pv/storesession.cpp:172-193](), [pv/storesession.cpp:256-305]()

## Summary

The core components establish PulseView's operational framework:

- **MainWindow** provides the tabbed interface and manages session lifecycle
- **Session** coordinates device acquisition, signal management, and view synchronization  
- **MainBar** offers user controls for device configuration and capture
- **GlobalSettings** maintains application-wide configuration with observer notifications
- **DeviceManager** abstracts hardware device discovery and access
- **StoreSession** handles asynchronous data export to various formats

These components communicate through Qt signals/slots for loose coupling and maintain state through QSettings for persistence across application runs. For deeper details on specific subsystems, see the child pages: [MainWindow and Session Management](#4.1), [Device Management](#4.2), and [Settings System](#4.3).

---

