<!-- source: DeepWiki mcp.deepwiki.com · repo sigrokproject/pulseview · page 3 Architecture Overview · fetched 2026-11-16 -->

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pv/data/signalbase.cpp](pv/data/signalbase.cpp)
- [pv/data/signalbase.hpp](pv/data/signalbase.hpp)
- [pv/mainwindow.cpp](pv/mainwindow.cpp)
- [pv/mainwindow.hpp](pv/mainwindow.hpp)
- [pv/session.cpp](pv/session.cpp)
- [pv/session.hpp](pv/session.hpp)
- [pv/storesession.cpp](pv/storesession.cpp)
- [pv/toolbars/mainbar.cpp](pv/toolbars/mainbar.cpp)
- [pv/toolbars/mainbar.hpp](pv/toolbars/mainbar.hpp)
- [pv/views/trace/view.cpp](pv/views/trace/view.cpp)
- [pv/views/trace/view.hpp](pv/views/trace/view.hpp)
- [pv/views/viewbase.cpp](pv/views/viewbase.cpp)
- [pv/views/viewbase.hpp](pv/views/viewbase.hpp)

</details>



## Purpose and Scope

This document describes the high-level architecture of PulseView, explaining how major subsystems are organized and how they interact. It covers the layered structure, core components, data flow patterns, and threading model. For detailed information about specific subsystems:

- For application initialization and startup, see [Application Initialization](#2.2)
- For individual layers, see [Layered Architecture](#3.1) and [Data Flow Pipeline](#3.2)
- For session management details, see [MainWindow and Session Management](#4.1)
- For the data model, see [Data Layer](#5)
- For visualization, see [Visualization System](#7)

## System Organization

PulseView is organized as a layered Qt application that acquires data from hardware devices (via libsigrokcxx), processes it, optionally decodes protocols (via libsigrokdecode), and visualizes the results. The architecture follows a clear separation of concerns:

**Application Layer**: `MainWindow` manages multiple sessions in a tabbed interface. `GlobalSettings` provides application-wide configuration.

**Session Layer**: Each `Session` coordinates device interaction, data acquisition, signal management, and view registration. `DeviceManager` abstracts hardware devices.

**Data Layer**: `SignalBase` represents individual signals (logic, analog, decoded, or math). Data is stored in segment-based containers (`LogicSegment`, `AnalogSegment`) with optimized structures for rendering.

**View Layer**: Multiple view types (`trace::View`, `decoder_binary::View`, `tabular_decoder::View`) display data. Each view can show different perspectives of the same session data.

**Rendering Layer**: Signal-specific rendering classes (`LogicSignal`, `AnalogSignal`, `DecodeTrace`) handle the actual drawing using Qt's `QPainter`.

## Core Component Relationships

```mermaid
graph TB
    subgraph "Application Layer"
        MainWindow["MainWindow"]
        GlobalSettings["GlobalSettings"]
    end
    
    subgraph "Session Layer"
        Session["Session<br/>sample_thread_proc()"]
        DeviceManager["DeviceManager"]
        MainBar["MainBar<br/>Toolbar Controls"]
    end
    
    subgraph "View Layer"
        TraceView["trace::View"]
        Viewport["Viewport<br/>QWidget Canvas"]
        Ruler["Ruler<br/>Time Scale"]
        Header["Header<br/>Signal Names"]
    end
    
    subgraph "Data Layer"
        SignalBase["SignalBase<br/>Base Class"]
        Logic["Logic<br/>logic_data_"]
        Analog["Analog<br/>analog_data_"]
        LogicSegment["LogicSegment<br/>mip_map_[10]"]
        AnalogSegment["AnalogSegment<br/>envelope_levels_[10]"]
    end
    
    subgraph "Device Abstraction"
        HardwareDevice["devices::HardwareDevice"]
        SessionFile["devices::SessionFile"]
        InputFile["devices::InputFile"]
    end
    
    MainWindow -->|"sessions_<br/>list<shared_ptr>"| Session
    MainWindow -->|"view_docks_<br/>map<QDockWidget*>"| TraceView
    MainWindow -->|device_manager_| DeviceManager
    
    Session -->|"device_<br/>shared_ptr"| HardwareDevice
    Session -->|"device_"| SessionFile
    Session -->|"device_"| InputFile
    Session -->|"signalbases_<br/>vector<shared_ptr>"| SignalBase
    Session -->|"main_bar_"| MainBar
    Session -->|"views_<br/>vector<shared_ptr>"| TraceView
    
    TraceView -->|"signals_<br/>vector<shared_ptr>"| SignalBase
    TraceView -->|viewport_| Viewport
    TraceView -->|ruler_| Ruler
    TraceView -->|header_| Header
    
    SignalBase -->|data_| Logic
    SignalBase -->|data_| Analog
    Logic -->|"logic_segments_<br/>deque<shared_ptr>"| LogicSegment
    Analog -->|"analog_segments_<br/>deque<shared_ptr>"| AnalogSegment
    
    DeviceManager -->|"devices_<br/>list<shared_ptr>"| HardwareDevice
    
    GlobalSettings -.->|"settings queries"| MainWindow
    GlobalSettings -.->|"settings queries"| TraceView
```

**Key Architectural Decisions:**

1. **Multi-Session Design**: `MainWindow` manages multiple independent `Session` instances, each with its own device and data [pv/mainwindow.hpp:157-158]().

2. **Shared Data Model**: All views of a session share the same `SignalBase` objects, enabling synchronized updates [pv/session.hpp:294]().

3. **Segment-Based Storage**: Data is stored in segments that can be individually rendered or completed, supporting streaming acquisition [pv/data/signalbase.hpp:263]().

4. **Qt Signal/Slot Architecture**: Components communicate primarily through Qt's signal/slot mechanism for loose coupling [pv/mainwindow.cpp:82-83]().

Sources: [pv/mainwindow.hpp:67-180](), [pv/session.hpp:117-331](), [pv/views/trace/view.hpp:83-450](), [pv/data/signalbase.hpp:87-392]()

## Data Acquisition Flow

```mermaid
graph LR
    subgraph "Hardware Thread"
        HW["Hardware Device"]
        SR["sigrok::Device<br/>config_get/set()"]
    end
    
    subgraph "Sampling Thread"
        ThreadProc["Session::<br/>sample_thread_proc()"]
        Callback["data_feed_in()<br/>callback"]
    end
    
    subgraph "Session Data Management"
        FeedLogic["Session::<br/>feed_in_logic()"]
        FeedAnalog["Session::<br/>feed_in_analog()"]
        CurLogicSeg["cur_logic_segment_"]
        CurAnalogSeg["cur_analog_segments_<br/>map by channel"]
    end
    
    subgraph "Data Storage"
        LogicSeg["LogicSegment::<br/>append_payload()"]
        AnalogSeg["AnalogSegment::<br/>append_interleaved_samples()"]
        MipMap["Logic Mip-Map<br/>10 levels"]
        Envelope["Analog Envelope<br/>10 levels"]
    end
    
    subgraph "View Updates"
        Signal["data::SignalBase<br/>samples_added signal"]
        ViewUpdate["ViewBase::<br/>on_samples_added()"]
        Render["Views trigger<br/>delayed_view_updater_"]
    end
    
    HW -->|"USB/Serial/TCP"| SR
    SR -->|"session()->run()"| ThreadProc
    ThreadProc -->|"packet callback"| Callback
    
    Callback -->|"Logic packet"| FeedLogic
    Callback -->|"Analog packet"| FeedAnalog
    
    FeedLogic --> CurLogicSeg
    FeedAnalog --> CurAnalogSeg
    
    CurLogicSeg -->|"append()"| LogicSeg
    CurAnalogSeg -->|"append()"| AnalogSeg
    
    LogicSeg -->|"auto-generate"| MipMap
    AnalogSeg -->|"auto-generate"| Envelope
    
    LogicSeg -.->|"emit samples_added"| Signal
    AnalogSeg -.->|"emit samples_added"| Signal
    Signal -.-> ViewUpdate
    ViewUpdate -.-> Render
```

**Threading Model:**

1. **Main Thread**: Runs Qt event loop, handles UI updates, and manages session lifecycle [pv/mainwindow.cpp:72-84]().

2. **Sampling Thread**: Created in `Session::start_capture()`, runs `sample_thread_proc()` which calls libsigrok's blocking `run()` method [pv/session.cpp:841]().

3. **Datafeed Callbacks**: Executed in sampling thread context, must be thread-safe when accessing shared data [pv/session.cpp:623-626]().

4. **Conversion Threads**: `SignalBase` can spawn threads for analog-to-logic conversion using `conversion_thread_` [pv/data/signalbase.cpp:136-138]().

5. **Decode Threads**: `DecodeSignal` runs protocol decoding in separate threads (`decode_proc()` and `logic_mux_proc()`).

**Data Flow Synchronization:**

- `Session` uses `data_mutex_` (recursive) to protect signalbase and segment lists [pv/session.hpp:302]()
- `Session` uses `sampling_mutex_` to protect `capture_state_` [pv/session.hpp:291]()
- Views use `delayed_view_updater_` timer to batch updates and limit refresh rate to 25 Hz [pv/views/viewbase.cpp:44]()

Sources: [pv/session.cpp:841-852](), [pv/session.cpp:1431-1523](), [pv/views/viewbase.cpp:191-202](), [pv/data/signalbase.cpp:632-826]()

## Session Architecture

```mermaid
graph TB
    subgraph "Session Lifecycle"
        Create["Session()<br/>constructor"]
        SelectDev["set_device()"]
        UpdateSigs["update_signals()"]
        StartCap["start_capture()"]
        SampleThread["sample_thread_proc()<br/>std::thread"]
        StopCap["stop_capture()<br/>join thread"]
    end
    
    subgraph "Session State"
        State["capture_state_<br/>enum: Stopped,<br/>AwaitingTrigger,<br/>Running"]
        Signals["signalbases_<br/>vector<shared_ptr>"]
        Views["views_<br/>vector<shared_ptr>"]
        Device["device_<br/>shared_ptr"]
    end
    
    subgraph "Data Containers"
        LogicData["logic_data_<br/>shared by all logic channels"]
        AnalogDatas["Individual Analog<br/>per channel"]
        Segments["Segments per acquisition<br/>highest_segment_id_"]
    end
    
    subgraph "View Registration"
        RegView["register_view()"]
        DeregView["deregister_view()"]
        MainView["main_view_<br/>first registered"]
    end
    
    Create --> SelectDev
    SelectDev --> UpdateSigs
    UpdateSigs --> Signals
    
    StartCap --> State
    StartCap --> SampleThread
    SampleThread -.->|"updates"| Segments
    StopCap --> SampleThread
    
    Signals --> LogicData
    Signals --> AnalogDatas
    
    RegView --> Views
    RegView --> MainView
    DeregView --> Views
    
    Views -.->|"observe"| Signals
    Views -.->|"render"| Segments
```

**Session Responsibilities:**

1. **Device Management**: Owns the device instance and configures it [pv/session.cpp:563-632]().

2. **Signal Creation**: Creates `SignalBase` objects for each device channel [pv/session.cpp:1129-1163]().

3. **Data Acquisition**: Runs sampling thread and processes data feed callbacks [pv/session.cpp:800-852]().

4. **View Coordination**: Registers views and notifies them of data/state changes [pv/session.cpp:854-891]().

5. **Persistence**: Saves and restores session configuration [pv/session.cpp:221-306](), [pv/session.cpp:308-374]().

**Session-View Communication:**

- `signals_changed()` - emitted when signal list changes [pv/session.hpp:258]()
- `capture_state_changed(int)` - emitted on acquisition state transitions [pv/session.hpp:255]()
- `new_segment(int)` - emitted when new acquisition segment starts [pv/session.hpp:264]()
- `data_received()` - emitted when new sample data arrives [pv/session.hpp:267]()

Sources: [pv/session.hpp:117-331](), [pv/session.cpp:120-144](), [pv/session.cpp:563-632](), [pv/session.cpp:1079-1163]()

## MainWindow Multi-Session Management

```mermaid
graph TB
    subgraph "MainWindow Structure"
        MW["MainWindow"]
        TabWidget["session_selector_<br/>QTabWidget"]
        StaticWidget["static_tab_widget_<br/>Corner buttons"]
        NewSession["new_session_button_"]
        RunStop["run_stop_button_"]
        Settings["settings_button_"]
    end
    
    subgraph "Session Windows"
        Sessions["sessions_<br/>list<shared_ptr<Session>>"]
        SessionWin["session_windows_<br/>map<Session*, QMainWindow*>"]
        LastFocused["last_focused_session_<br/>shared_ptr<Session>"]
    end
    
    subgraph "Dockable Views per Session"
        ViewDocks["view_docks_<br/>map<QDockWidget*, shared_ptr<ViewBase>>"]
        SubWindows["sub_windows_<br/>map<QDockWidget*, SubWindowBase>"]
    end
    
    subgraph "Session Operations"
        AddSession["add_session()"]
        RemoveSession["remove_session()"]
        AddView["add_view(ViewType, Session)"]
        RemoveView["remove_view()"]
    end
    
    MW --> TabWidget
    MW --> StaticWidget
    StaticWidget --> NewSession
    StaticWidget --> RunStop
    StaticWidget --> Settings
    
    MW --> Sessions
    MW --> SessionWin
    MW --> ViewDocks
    MW --> SubWindows
    MW --> LastFocused
    
    AddSession --> Sessions
    AddSession --> SessionWin
    RemoveSession --> Sessions
    
    AddView --> ViewDocks
    RemoveView --> ViewDocks
    
    TabWidget -.->|"displays"| SessionWin
```

**Multi-Session Design:**

Each tab in `MainWindow` represents a separate session with independent:
- Device connection
- Signal configuration  
- Data acquisition state
- Views and visualization settings

`MainWindow` tracks the focused session and routes toolbar actions accordingly [pv/mainwindow.cpp:754-762]().

**View Management:**

Views are created as `QDockWidget` containers with an inner `QMainWindow` to support toolbars [pv/mainwindow.cpp:156-181](). Each session can have multiple view types simultaneously:
- `ViewTypeTrace` - main waveform view
- `ViewTypeDecoderBinary` - binary decoder output
- `ViewTypeTabularDecoder` - tabular decoder output

Sources: [pv/mainwindow.hpp:154-180](), [pv/mainwindow.cpp:72-95](), [pv/mainwindow.cpp:134-236](), [pv/mainwindow.cpp:334-365]()

## Signal Data Model

```mermaid
graph TB
    subgraph "SignalBase Hierarchy"
        SignalBase["SignalBase<br/>Abstract base"]
        LogicCh["LogicChannel"]
        AnalogCh["AnalogChannel"]
        DecodeCh["DecodeChannel"]
        MathCh["MathChannel"]
    end
    
    subgraph "Data Containers"
        SignalData["SignalData<br/>Abstract base"]
        LogicData["Logic<br/>num_channels_"]
        AnalogData["Analog<br/>min/max tracking"]
    end
    
    subgraph "Segment Storage"
        Segment["Segment<br/>sample_count_<br/>data_chunks_"]
        LogicSeg["LogicSegment<br/>mip_map_[10]<br/>unit_size_"]
        AnalogSeg["AnalogSegment<br/>envelope_levels_[10]"]
    end
    
    subgraph "Conversion"
        ConvType["conversion_type_<br/>NoConversion,<br/>A2LConversionByThreshold,<br/>A2LConversionBySchmittTrigger"]
        ConvData["converted_data_<br/>Logic for A2L"]
        ConvThread["conversion_thread_<br/>std::thread"]
    end
    
    SignalBase --> LogicCh
    SignalBase --> AnalogCh
    SignalBase --> DecodeCh
    SignalBase --> MathCh
    
    SignalBase -->|"data_"| SignalData
    SignalBase -->|"converted_data_"| ConvData
    SignalBase --> ConvType
    SignalBase --> ConvThread
    
    SignalData --> LogicData
    SignalData --> AnalogData
    
    SignalData -->|"segments_"| Segment
    Segment --> LogicSeg
    Segment --> AnalogSeg
    
    LogicData -->|"logic_segments_<br/>deque"| LogicSeg
    AnalogData -->|"analog_segments_<br/>deque"| AnalogSeg
```

**Key Data Model Concepts:**

1. **Channel Types**: `SignalBase::ChannelType` enum distinguishes logic, analog, decode, and math signals [pv/data/signalbase.hpp:93-98]().

2. **Shared Logic Data**: All logic channels in a session share a single `Logic` container with multiple bit channels packed together [pv/session.cpp:1116-1126]().

3. **Independent Analog Data**: Each analog channel has its own `Analog` container [pv/session.cpp:1150-1160]().

4. **Segment Model**: Data is organized into segments (acquisitions). Each segment has independent storage [pv/data/signalbase.hpp:263]().

5. **Conversion Pipeline**: Analog signals can be converted to logic using configurable thresholds. Conversion runs in a background thread [pv/data/signalbase.cpp:632-826]().

**Mip-Map and Envelope Optimization:**

- `LogicSegment` maintains 10 levels of mip-maps for fast rendering at different zoom levels [pv/data/logicsegment.cpp:71-88]()
- `AnalogSegment` maintains 10 envelope levels storing min/max pairs for efficient trace rendering [pv/data/analogsegment.cpp:106-129]()

Sources: [pv/data/signalbase.hpp:87-392](), [pv/data/signalbase.cpp:120-151](), [pv/session.cpp:1108-1163](), [pv/data/logicsegment.cpp:71-88]()

## View Rendering Pipeline

```mermaid
graph LR
    subgraph "View Hierarchy"
        View["trace::View<br/>TraceTreeItemOwner"]
        Splitter["splitter_<br/>QSplitter"]
        Header["Header<br/>signal names"]
        Viewport["Viewport<br/>QWidget canvas"]
        Ruler["Ruler<br/>time axis"]
    end
    
    subgraph "View State"
        Scale["scale_<br/>seconds per pixel"]
        Offset["offset_<br/>left edge time"]
        ZeroOff["zero_offset_<br/>time reference"]
        SegMode["segment_display_mode_"]
        CurSeg["current_segment_"]
    end
    
    subgraph "Signal Traces"
        Signals["signals_<br/>vector<shared_ptr<Signal>>"]
        LogicSig["LogicSignal"]
        AnalogSig["AnalogSignal"]
        MathSig["MathSignal"]
    end
    
    subgraph "Rendering"
        PaintMid["Signal::paint_mid()"]
        Painter["QPainter"]
        GetSamples["LogicSegment::<br/>get_subsampled_edges()"]
        GetEnv["AnalogSegment::<br/>get_envelope_section()"]
    end
    
    View --> Splitter
    Splitter --> Header
    Splitter --> Viewport
    View --> Ruler
    
    View --> Scale
    View --> Offset
    View --> ZeroOff
    View --> SegMode
    View --> CurSeg
    
    View --> Signals
    Signals --> LogicSig
    Signals --> AnalogSig
    Signals --> MathSig
    
    Viewport -.->|"paintEvent()"| PaintMid
    PaintMid --> Painter
    
    LogicSig --> GetSamples
    AnalogSig --> GetEnv
    GetSamples --> Painter
    GetEnv --> Painter
```

**View Architecture:**

1. **Layout**: Uses `QSplitter` to separate header (signal names) from trace area [pv/views/trace/view.cpp:131-174]().

2. **Time Scale Management**: `scale_` and `offset_` define visible time window. `calculate_tick_spacing()` determines ruler markings [pv/views/trace/view.cpp:1647-1730]().

3. **Paint Pipeline**: 
   - Viewport receives `paintEvent()`
   - Calls `paint_mid()` on each visible trace
   - Traces query segments for data in visible range
   - Uses mip-maps/envelopes for efficient rendering

4. **Segment Display Modes**: Controls whether to show single segment, last segment, or all segments overlaid [pv/views/trace/view.cpp:778-822]().

**Rendering Optimization:**

Logic rendering uses subsampled edges from appropriate mip-map level based on zoom [pv/views/trace/logicsignal.cpp:295-437]().

Analog rendering uses envelope sections to draw min/max bands efficiently [pv/views/trace/analogsignal.cpp:485-664]().

Sources: [pv/views/trace/view.hpp:83-450](), [pv/views/trace/view.cpp:127-266](), [pv/views/trace/view.cpp:578-622](), [pv/views/trace/logicsignal.cpp:295-437]()

## External Library Integration

```mermaid
graph TB
    subgraph "libsigrokcxx Integration"
        SigrokContext["sigrok::Context"]
        SigrokDevice["sigrok::Device<br/>config_get/set/list()"]
        SigrokSession["sigrok::Session<br/>run()"]
        SigrokPacket["sigrok::Packet<br/>Logic/Analog payloads"]
    end
    
    subgraph "Device Abstraction Layer"
        DevManager["DeviceManager<br/>context_"]
        HWDevice["devices::<br/>HardwareDevice"]
        SessFile["devices::<br/>SessionFile"]
        InFile["devices::<br/>InputFile"]
    end
    
    subgraph "libsigrokdecode Integration"
        SRDSession["srd_session"]
        SRDDecoder["srd_decoder"]
        DecSignal["data::DecodeSignal"]
        DecProc["decode_proc()<br/>worker thread"]
    end
    
    subgraph "Qt Framework"
        QMainWindow["QMainWindow<br/>main UI"]
        QDockWidget["QDockWidget<br/>view containers"]
        QPainter["QPainter<br/>rendering"]
        QSettings["QSettings<br/>persistence"]
        Signals["Qt Signals/Slots<br/>event system"]
    end
    
    DevManager --> SigrokContext
    HWDevice --> SigrokDevice
    SessFile --> SigrokDevice
    InFile --> SigrokDevice
    
    HWDevice -->|"session()"| SigrokSession
    SigrokSession -->|"callbacks"| SigrokPacket
    
    DecSignal -->|"srd_session_*"| SRDSession
    SRDSession --> SRDDecoder
    DecProc -->|"runs in thread"| SRDSession
    
    QMainWindow -.->|"base class"| MainWindow
    QDockWidget -.->|"contains"| Views
    QPainter -.->|"renders"| Traces
    QSettings -.->|"saves"| SessionState
    Signals -.->|"connects"| Components
```

**Dependency Management:**

1. **libsigrokcxx** (C++ bindings for libsigrok):
   - Device enumeration and configuration
   - Data acquisition with callbacks
   - Input/output format handling
   - Used via: [pv/devicemanager.cpp:66-138](), [pv/session.cpp:612-632]()

2. **libsigrokdecode** (Protocol decoding):
   - Protocol decoder loading
   - Annotation generation
   - Binary output extraction
   - Used via: [pv/data/decodesignal.cpp:various]()

3. **Qt 5/6** (UI framework):
   - Widget system (QMainWindow, QDockWidget)
   - Event loop and signal/slot mechanism
   - Graphics rendering (QPainter)
   - Settings persistence (QSettings)
   - Used throughout codebase

**Context Initialization:**

- `Session::sr_context` is a static shared context initialized once [pv/session.hpp:128]()
- `DeviceManager` creates and manages the sigrok context [pv/devicemanager.cpp:66-81]()
- libsigrokdecode initialized in `Application` constructor if ENABLE_DECODE defined

Sources: [pv/devicemanager.cpp:66-138](), [pv/session.cpp:612-632](), [pv/mainwindow.cpp:41-84](), [pv/session.hpp:128]()

## Key Interaction Patterns

**Device Configuration Flow:**
1. User selects device in `MainBar::device_selector_`
2. `MainBar::on_device_selected()` calls `Session::select_device()`
3. `Session::set_device()` configures device and calls `update_signals()`
4. `update_signals()` creates `SignalBase` objects for each channel
5. Session emits `signals_changed()` to notify views
6. Views call `add_signalbase()` to create visual representations

**Acquisition Flow:**
1. User clicks Run button (handled by `MainWindow::on_run_stop_clicked()`)
2. `Session::start_capture()` spawns `sampling_thread_`
3. Thread calls `sample_thread_proc()` which calls `sr_session->run()`
4. Callbacks feed data via `data_feed_in()` → `feed_in_logic()`/`feed_in_analog()`
5. Data appended to segments, which emit `samples_added()` signals
6. Views receive signals and schedule updates via `delayed_view_updater_`

**Settings Persistence Flow:**
1. `MainWindow::closeEvent()` calls `save_ui_settings()` and `save_sessions()`
2. Each `Session::save_settings()` iterates signalbases and views
3. Individual components implement `save_settings(QSettings&)`
4. On startup, `MainWindow::restore_sessions()` recreates session state

Sources: [pv/mainwindow.cpp:671-717](), [pv/session.cpp:800-852](), [pv/mainwindow.cpp:601-624](), [pv/mainwindow.cpp:450-489]()

---

