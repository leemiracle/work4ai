<!-- source: DeepWiki mcp.deepwiki.com · repo sigrokproject/pulseview · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [INSTALL](INSTALL)
- [README](README)
- [icons/edit-paste.svg](icons/edit-paste.svg)
- [icons/information.svg](icons/information.svg)
- [main.cpp](main.cpp)
- [pulseview.qrc](pulseview.qrc)
- [pv/application.cpp](pv/application.cpp)
- [pv/application.hpp](pv/application.hpp)
- [pv/exprtk.hpp](pv/exprtk.hpp)
- [pv/mainwindow.cpp](pv/mainwindow.cpp)
- [pv/mainwindow.hpp](pv/mainwindow.hpp)
- [pv/session.cpp](pv/session.cpp)
- [pv/session.hpp](pv/session.hpp)
- [pv/storesession.cpp](pv/storesession.cpp)
- [pv/toolbars/mainbar.cpp](pv/toolbars/mainbar.cpp)
- [pv/toolbars/mainbar.hpp](pv/toolbars/mainbar.hpp)
- [test/CMakeLists.txt](test/CMakeLists.txt)

</details>



## Purpose and Scope

This document provides a high-level overview of PulseView's architecture, major subsystems, and core concepts. PulseView is a Qt-based graphical user interface for signal analysis that supports logic analyzers, oscilloscopes, multimeters, and other measurement devices. It is part of the sigrok project and provides visualization and protocol decoding capabilities for captured signal data.

This overview introduces the application's architecture and key components. For detailed information about specific subsystems, refer to the following pages:
- Building and initialization: [Getting Started](#2)
- Session and device management: [Core Components](#4)
- Signal data structures: [Data Layer](#5)
- Protocol decoding: [Protocol Decoding](#6)
- Visualization system: [Visualization System](#7)

**Sources:** [README:1-119](), [CMakeLists.txt:1-724](), [main.cpp:1-381]()

## Application Purpose

PulseView serves as a comprehensive signal analysis tool that:
- Connects to hardware devices through the libsigrok abstraction layer
- Acquires digital and analog signal data
- Stores and manages captured waveforms
- Decodes protocol data using libsigrokdecode
- Visualizes signals in multiple view types
- Exports and imports data in various formats
- Supports mathematical signal generation and processing

The application is designed to be portable, cross-platform, and extensible, supporting a wide variety of hardware devices and protocol decoders.

**Sources:** [README:5-11](), [INSTALL:5-32]()

## High-Level Architecture

```mermaid
graph TB
    subgraph "Application Entry"
        MAIN["main()<br/>main.cpp"]
        APP["Application<br/>pv::Application"]
    end
    
    subgraph "Window Management"
        MW["MainWindow<br/>pv::MainWindow"]
        SESSION_TAB["QTabWidget<br/>session_selector_"]
    end
    
    subgraph "Session Layer"
        SESS["Session<br/>pv::Session"]
        DM["DeviceManager<br/>pv::DeviceManager"]
        GS["GlobalSettings<br/>pv::GlobalSettings"]
    end
    
    subgraph "Hardware Abstraction"
        DEVICE["devices::Device"]
        HWDEV["devices::HardwareDevice"]
        SIGROK["libsigrokcxx<br/>sr_context"]
    end
    
    subgraph "Data Model"
        SIGBASE["SignalBase<br/>data::SignalBase"]
        LOGIC["Logic<br/>data::Logic"]
        ANALOG["Analog<br/>data::Analog"]
        DECODE["DecodeSignal<br/>data::DecodeSignal"]
    end
    
    subgraph "Visualization"
        VIEW["ViewBase<br/>views::ViewBase"]
        TRACE["trace::View"]
        MAINBAR["MainBar<br/>toolbars::MainBar"]
    end
    
    subgraph "Protocol Decoding"
        SRD["libsigrokdecode<br/>srd_session"]
    end
    
    MAIN --> APP
    APP --> MW
    MW --> SESSION_TAB
    SESSION_TAB --> SESS
    SESS --> DM
    SESS --> SIGBASE
    SESS --> VIEW
    APP --> GS
    
    DM --> DEVICE
    DEVICE --> HWDEV
    HWDEV --> SIGROK
    
    SIGBASE --> LOGIC
    SIGBASE --> ANALOG
    SIGBASE --> DECODE
    
    VIEW --> TRACE
    TRACE --> MAINBAR
    
    DECODE --> SRD
```

The architecture follows a layered design where:
1. **Application Entry** initializes libraries and creates the main window
2. **Window Management** handles multiple sessions via tabs
3. **Session Layer** coordinates data acquisition and signal management
4. **Hardware Abstraction** provides device-independent access to hardware
5. **Data Model** stores and manages signal data
6. **Visualization** renders signals to the screen
7. **Protocol Decoding** interprets digital signals as protocol data

**Sources:** [main.cpp:171-380](), [pv/mainwindow.cpp:72-84](), [pv/session.hpp:117-331](), [pv/application.cpp:61-68]()

## Major Subsystems

### Application Initialization

The entry point is `main()` in [main.cpp:171-380](), which:
- Initializes external libraries (`libsigrokcxx`, `libsigrokdecode`, optionally `libsigrokflow`)
- Creates the `Application` instance (`pv::Application`)
- Sets up `GlobalSettings` for configuration management
- Initializes the `DeviceManager` for hardware discovery
- Creates the `MainWindow` and starts the Qt event loop

```mermaid
graph LR
    MAIN["main()"] --> INIT_LIBS["Initialize Libraries<br/>sr_context::create()<br/>srd_init()"]
    INIT_LIBS --> APP["Create Application<br/>pv::Application"]
    APP --> GS["Setup GlobalSettings<br/>apply_language()<br/>apply_theme()"]
    GS --> DM["Create DeviceManager<br/>scan devices"]
    DM --> MW["Create MainWindow<br/>show()"]
    MW --> EXEC["a.exec()<br/>Qt event loop"]
```

**Sources:** [main.cpp:171-381](), [pv/application.cpp:61-68](), [pv/globalsettings.hpp:80-236]()

### Session Management

The `MainWindow` class [pv/mainwindow.cpp:72-84]() manages multiple acquisition sessions through a tab interface. Each session is represented by:
- `Session` object [pv/session.hpp:117-331]() - coordinates data acquisition
- `QMainWindow` container - holds views as dock widgets
- `MainBar` toolbar [pv/toolbars/mainbar.hpp:66-191]() - provides device controls

Key session operations:
| Operation | Method | Description |
|-----------|--------|-------------|
| Create session | `MainWindow::add_session()` | Creates new session with default device |
| Remove session | `MainWindow::remove_session()` | Stops capture and cleans up resources |
| Save session | `Session::save_settings()` | Persists session configuration |
| Restore session | `Session::restore_settings()` | Loads saved configuration |

**Sources:** [pv/mainwindow.cpp:334-411](), [pv/session.cpp:120-144](), [pv/mainwindow.hpp:67-180]()

### Device Management

The `DeviceManager` class [pv/devicemanager.hpp:45-95]() discovers and manages hardware devices:

```mermaid
graph TB
    DM["DeviceManager<br/>device_manager_"]
    
    DM --> SCAN["scan_drivers()<br/>discovers hardware"]
    DM --> USER["user_spec_device_<br/>user-specified device"]
    DM --> LIST["devices_<br/>list of Device objects"]
    
    LIST --> HW["HardwareDevice<br/>real hardware"]
    LIST --> FILE["SessionFile<br/>*.sr files"]
    LIST --> INPUT["InputFile<br/>various formats"]
    
    HW --> SRDEV["sigrok::Device<br/>libsigrok device"]
    FILE --> SRDEV
    INPUT --> SRDEV
```

Device types:
- `devices::HardwareDevice` - Physical hardware devices
- `devices::SessionFile` - Saved sigrok session files (*.sr)
- `devices::InputFile` - Input files in various formats

**Sources:** [pv/devicemanager.cpp:1-280](), [pv/devices/hardwaredevice.hpp:32-50](), [pv/devices/sessionfile.hpp:32-51]()

### Data Acquisition Flow

When a capture session starts, data flows through the following pipeline:

```mermaid
graph LR
    START["Session::start_capture()"] --> THREAD["sampling_thread_<br/>sample_thread_proc()"]
    THREAD --> DEV["device_->start()"]
    DEV --> CALLBACK["data_feed_in()<br/>datafeed callback"]
    CALLBACK --> LOGIC["feed_in_logic()<br/>Logic data"]
    CALLBACK --> ANALOG["feed_in_analog()<br/>Analog data"]
    LOGIC --> LSEG["LogicSegment<br/>append_payload()"]
    ANALOG --> ASEG["AnalogSegment<br/>append_samples()"]
    LSEG --> SIGNAL["data_received()<br/>Qt signal"]
    ASEG --> SIGNAL
    SIGNAL --> VIEW["ViewBase::data_updated()<br/>triggers repaint"]
```

The capture thread [pv/session.cpp:841-842]() runs in the background, receiving data packets from the device through libsigrok's datafeed mechanism. Data is stored in `Segment` objects which provide efficient storage with mip-maps for zoom performance.

**Sources:** [pv/session.cpp:800-852](), [pv/session.cpp:1290-1351](), [pv/data/logicsegment.hpp:43-206]()

### Signal Data Model

All signal data is represented by `SignalBase` subclasses:

```mermaid
graph TB
    SB["SignalBase<br/>abstract base"]
    
    SB --> LOGIC["LogicChannel<br/>digital signals"]
    SB --> ANALOG["AnalogChannel<br/>analog signals"]
    SB --> DECODE["DecodeSignal<br/>protocol decode"]
    SB --> MATH["MathSignal<br/>computed signals"]
    
    LOGIC --> LDATA["Logic<br/>logic_data_"]
    ANALOG --> ADATA["Analog<br/>analog_data_"]
    
    LDATA --> LSEG["LogicSegment[]<br/>logic_segments_"]
    ADATA --> ASEG["AnalogSegment[]<br/>analog_segments_"]
    
    DECODE --> DSEG["DecodeSegment[]<br/>decode_segments_"]
    MATH --> CALC["exprtk_expression_<br/>mathematical expression"]
```

Each signal type manages its own data storage:
- **Logic signals** share common `Logic` data containers with multiple channels
- **Analog signals** have individual `Analog` containers per channel
- **Decode signals** generate annotations from logic data
- **Math signals** compute values from expressions using other signals

**Sources:** [pv/data/signalbase.hpp:90-358](), [pv/data/logic.hpp:37-73](), [pv/data/analog.hpp:38-73](), [pv/data/decodesignal.hpp:76-371]()

### View System

PulseView supports multiple view types, all inheriting from `ViewBase`:

| View Type | Class | Purpose |
|-----------|-------|---------|
| Trace View | `views::trace::View` | Main waveform visualization |
| Decoder Binary | `views::decoder_binary::View` | Binary protocol data viewer |
| Tabular Decoder | `views::tabular_decoder::View` | Annotation table view |

The main trace view consists of:

```mermaid
graph TB
    VIEW["trace::View<br/>main view"]
    
    VIEW --> VIEWPORT["Viewport<br/>signal canvas"]
    VIEW --> RULER["Ruler<br/>time scale"]
    VIEW --> HEADER["Header<br/>signal names"]
    
    VIEWPORT --> LTRACE["LogicSignal<br/>digital trace"]
    VIEWPORT --> ATRACE["AnalogSignal<br/>analog trace"]
    VIEWPORT --> DTRACE["DecodeTrace<br/>annotation trace"]
    VIEWPORT --> MTRACE["MathSignal<br/>computed trace"]
    
    LTRACE --> PAINT["paint_mid()<br/>QPainter"]
    ATRACE --> PAINT
    DTRACE --> PAINT
    MTRACE --> PAINT
```

Each trace type implements custom rendering in its `paint_mid()` method using Qt's `QPainter` API.

**Sources:** [pv/views/trace/view.hpp:60-295](), [pv/views/viewbase.hpp:47-166](), [pv/views/trace/viewport.hpp:45-151]()

## Technology Stack

PulseView is built on the following key technologies:

| Component | Library/Framework | Version Requirement |
|-----------|------------------|---------------------|
| UI Framework | Qt5 or Qt6 | Qt5 ≥ 5.3 or Qt6 ≥ 6.2 |
| Hardware Abstraction | libsigrokcxx | ≥ 0.5.2 |
| Protocol Decoding | libsigrokdecode | ≥ 0.5.2 |
| Math Expressions | ExprTk | (bundled) |
| Build System | CMake | ≥ 2.8.12 |
| C++ Standard | C++11/14/17 | C++11 minimum |
| Boost Libraries | Boost | ≥ 1.55 |

The application uses:
- **Qt Widgets** for the user interface
- **Qt Signals/Slots** for event handling
- **libsigrokcxx** C++ bindings for device I/O
- **libsigrokdecode** with Python for protocol decoders
- **ExprTk** for mathematical signal expressions
- **Boost** for filesystem, serialization, and optional stacktraces

**Sources:** [CMakeLists.txt:75-203](), [INSTALL:5-32](), [pv/exprtk.hpp:1-30]()

## File Structure

The codebase is organized into the following major directories:

```
pulseview/
├── main.cpp                          # Application entry point
├── pv/                              # Main namespace
│   ├── application.cpp/hpp          # QApplication subclass
│   ├── mainwindow.cpp/hpp           # Main window
│   ├── session.cpp/hpp              # Acquisition session
│   ├── devicemanager.cpp/hpp        # Device discovery
│   ├── globalsettings.cpp/hpp       # Settings management
│   ├── data/                        # Data model classes
│   │   ├── signalbase.cpp/hpp       # Base signal class
│   │   ├── logic.cpp/hpp            # Logic data container
│   │   ├── analog.cpp/hpp           # Analog data container
│   │   ├── logicsegment.cpp/hpp     # Logic sample storage
│   │   ├── analogsegment.cpp/hpp    # Analog sample storage
│   │   ├── decodesignal.cpp/hpp     # Protocol decoder
│   │   └── mathsignal.cpp/hpp       # Math signal
│   ├── devices/                     # Device abstraction
│   │   ├── device.cpp/hpp           # Base device class
│   │   ├── hardwaredevice.cpp/hpp   # Real hardware
│   │   ├── sessionfile.cpp/hpp      # .sr files
│   │   └── inputfile.cpp/hpp        # Input file formats
│   ├── views/                       # View implementations
│   │   ├── viewbase.cpp/hpp         # Base view class
│   │   ├── trace/                   # Trace view
│   │   │   ├── view.cpp/hpp         # Main trace view
│   │   │   ├── logicsignal.cpp/hpp  # Logic rendering
│   │   │   ├── analogsignal.cpp/hpp # Analog rendering
│   │   │   └── decodetrace.cpp/hpp  # Decoder rendering
│   │   ├── decoder_binary/          # Binary data view
│   │   └── tabular_decoder/         # Annotation table
│   ├── toolbars/                    # Toolbar widgets
│   │   └── mainbar.cpp/hpp          # Main toolbar
│   ├── dialogs/                     # Dialog windows
│   ├── widgets/                     # Custom widgets
│   └── binding/                     # Property bindings
└── icons/                           # Application icons
```

**Sources:** [CMakeLists.txt:331-521](), [test/CMakeLists.txt:21-217]()

---

