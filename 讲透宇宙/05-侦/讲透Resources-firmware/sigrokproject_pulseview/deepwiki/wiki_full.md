# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [INSTALL](INSTALL)
- [contrib/pulseview_cross.nsi.in](contrib/pulseview_cross.nsi.in)
- [icons/pulseview.ico](icons/pulseview.ico)
- [main.cpp](main.cpp)
- [manual/CMakeLists.txt](manual/CMakeLists.txt)
- [manual/manual.txt](manual/manual.txt)
- [pulseviewico.rc](pulseviewico.rc)
- [pv/application.cpp](pv/application.cpp)
- [pv/application.hpp](pv/application.hpp)
- [pv/exprtk.hpp](pv/exprtk.hpp)
- [test/CMakeLists.txt](test/CMakeLists.txt)

</details>



This page provides an overview of how to build, install, and run PulseView for the first time. It covers the basic prerequisites, build configuration options, and the initial startup sequence. For detailed build instructions, see [Building from Source](#2.1). For an in-depth explanation of the application initialization process, see [Application Initialization](#2.2).

## Overview

PulseView is a Qt-based GUI application for sigrok that uses CMake as its build system. The build process involves:

1. Installing required dependencies (libsigrok, Qt, Boost, etc.)
2. Configuring the build with CMake options
3. Compiling the source code
4. Running the resulting executable

The application initializes by setting up the sigrok context, loading protocol decoders (if enabled), and creating the main window interface.

Sources: [main.cpp:1-380](), [CMakeLists.txt:1-724](), [INSTALL:1-82]()

## Prerequisites

PulseView requires the following dependencies to build and run:

| Component | Minimum Version | Purpose |
|-----------|----------------|---------|
| C++ compiler | C++11 support | Application compilation |
| CMake | 2.8.12 | Build system |
| Qt | 5.3 or 6.2+ | GUI framework |
| libsigrokcxx | 0.5.2 | Hardware device support (C++ bindings) |
| libsigrokdecode | 0.5.2 | Protocol decoder support (optional) |
| Boost | 1.55+ | Filesystem, serialization, unit tests |
| glib/glibmm | 2.28.0+ | Core library dependencies |

**Optional Dependencies:**

- `libsigrokflow` (0.1.0+) - For data flow functionality
- `libboost-stacktrace` (1.65.1+) - For crash stack traces
- `asciidoctor` - For building HTML/PDF manuals

Sources: [CMakeLists.txt:75-207](), [INSTALL:5-33]()

## Build Options

CMake provides several configuration options to customize the PulseView build:

```mermaid
graph TB
    CMAKE["cmake ."]
    
    subgraph "Build Options"
        DECODE["ENABLE_DECODE<br/>(default: TRUE)"]
        SIGNALS["ENABLE_SIGNALS<br/>(default: TRUE)"]
        STACKTRACE["ENABLE_STACKTRACE<br/>(default: FALSE)"]
        FLOW["ENABLE_FLOW<br/>(default: FALSE)"]
        TESTS["ENABLE_TESTS<br/>(default: FALSE)"]
        WERROR["DISABLE_WERROR<br/>(default: TRUE)"]
        STATIC["STATIC_PKGDEPS_LIBS<br/>(default: FALSE, TRUE on Windows)"]
    end
    
    CMAKE --> DECODE
    CMAKE --> SIGNALS
    CMAKE --> STACKTRACE
    CMAKE --> FLOW
    CMAKE --> TESTS
    CMAKE --> WERROR
    CMAKE --> STATIC
    
    DECODE -->|Enables| LIBSRD["libsigrokdecode<br/>Protocol Decoders"]
    SIGNALS -->|Enables| SIGHAND["signalhandler.cpp<br/>UNIX Signal Handling"]
    STACKTRACE -->|Enables| BOOST_ST["boost::stacktrace<br/>Crash Diagnostics"]
    FLOW -->|Enables| LIBFLOW["libsigrokflow<br/>Data Flow Processing"]
    TESTS -->|Enables| UNITTEST["test/<br/>Unit Test Framework"]
```

**Key Build Options:**

- **`ENABLE_DECODE`** - Includes protocol decoder support via libsigrokdecode. When enabled, compiles decoder-related sources from `pv/data/decodesignal.cpp`, `pv/views/trace/decodetrace.cpp`, etc.

- **`ENABLE_SIGNALS`** - Enables UNIX signal handling for graceful shutdown (disabled on Windows). Includes `signalhandler.cpp` when enabled.

- **`ENABLE_STACKTRACE`** - Enables crash stack trace generation using Boost.Stacktrace for debugging. Requires Boost 1.65.1+.

- **`STATIC_PKGDEPS_LIBS`** - Statically links to pkg-config libraries. Automatically enabled on Windows/MinGW builds.

Sources: [CMakeLists.txt:40-61](), [CMakeLists.txt:479-521](), [CMakeLists.txt:578-595]()

## Quick Start

### Basic Build and Run

```bash
# Clone the repository
git clone git://sigrok.org/pulseview
cd pulseview

# Configure the build
cmake .

# Compile
make

# Install (optional)
sudo make install

# Run
./pulseview
```

### Build with Custom Options

```bash
# Enable stack traces and disable protocol decoders
cmake -DENABLE_STACKTRACE=ON -DENABLE_DECODE=OFF .
make

# Enable unit tests
cmake -DENABLE_TESTS=ON .
make
make test
```

### Building the Manual

```bash
cd manual
make manual         # Builds both HTML and PDF
make manual-html    # HTML only
make manual-pdf     # PDF only (requires asciidoctor-pdf)
```

Sources: [INSTALL:36-51](), [INSTALL:65-78](), [manual/CMakeLists.txt:56-89]()

## Application Startup Sequence

When PulseView launches, it follows a specific initialization sequence:

```mermaid
graph TB
    MAIN["main()<br/>main.cpp:171"]
    
    subgraph "Pre-Application Initialization"
        GSTINIT["Gst::init()<br/>(if ENABLE_FLOW)"]
        SRFINIT["Srf::init()<br/>(if ENABLE_FLOW)"]
        APP["Application(argc, argv)<br/>pv/application.cpp:61"]
    end
    
    subgraph "Context and Settings"
        QREG["qRegisterMetaType<br/>Register Qt types"]
        GLOBSET["GlobalSettings<br/>Load configuration"]
        SRCTX["sigrok::Context::create()<br/>Initialize libsigrok"]
        SETSRCTX["Session::sr_context = context"]
    end
    
    subgraph "Decoder Initialization"
        SRDINIT["srd_init()<br/>(if ENABLE_DECODE)"]
        SRDLOAD["srd_decoder_load_all()<br/>Load protocol decoders"]
    end
    
    subgraph "Device and Window"
        DEVMGR["DeviceManager(context)<br/>pv/devicemanager.cpp"]
        MAINWIN["MainWindow(device_manager)<br/>pv/mainwindow.cpp"]
        SHOWWIN["w.show()<br/>Display window"]
        RESTORE["w.restore_sessions()<br/>(if enabled)"]
        ADDSESS["w.add_default_session()<br/>or add_session_with_file()"]
    end
    
    subgraph "Event Loop"
        SIGHAND["SignalHandler<br/>(if ENABLE_SIGNALS)"]
        EXEC["a.exec()<br/>Start Qt event loop"]
    end
    
    MAIN --> GSTINIT
    GSTINIT --> SRFINIT
    SRFINIT --> APP
    APP --> QREG
    QREG --> GLOBSET
    GLOBSET --> SRCTX
    SRCTX --> SETSRCTX
    SETSRCTX --> SRDINIT
    SRDINIT --> SRDLOAD
    SRDLOAD --> DEVMGR
    DEVMGR --> MAINWIN
    MAINWIN --> SHOWWIN
    SHOWWIN --> RESTORE
    RESTORE --> ADDSESS
    ADDSESS --> SIGHAND
    SIGHAND --> EXEC
```

**Initialization Steps:**

1. **Library Initialization** ([main.cpp:181-187]()): If `ENABLE_FLOW` is defined, initializes GStreamer and libsigrokflow for data streaming support.

2. **Application Object** ([main.cpp:189]()): Creates the `Application` instance, which is a subclass of `QApplication`. This sets the application name, version, and organization metadata.

3. **Type Registration** ([main.cpp:280-283]()): Registers custom Qt meta types used for signal/slot communication across threads, including `uint64_t`, `util::Timestamp`, and `SharedPtrToSegment`.

4. **Global Settings** ([main.cpp:286-291]()): Initializes the `GlobalSettings` singleton, which loads user preferences from QSettings (stored in a platform-specific INI file). This includes language, theme, and default values.

5. **Logging** ([main.cpp:293]()): Initializes the logging system via `pv::logging.init()`.

6. **Sigrok Context** ([main.cpp:296-297]()): Creates the libsigrok context, which manages hardware drivers and devices. This is stored as a static member `Session::sr_context`.

7. **Stack Trace Handler** ([main.cpp:299-309]()): If `ENABLE_STACKTRACE` is enabled, sets up signal handlers for `SIGSEGV` and `SIGABRT` to capture crash diagnostics.

8. **Protocol Decoder Initialization** ([main.cpp:318-326]()): If `ENABLE_DECODE` is enabled, calls `srd_init()` to initialize libsigrokdecode and `srd_decoder_load_all()` to load all available protocol decoders from the search paths.

9. **Device Manager** ([main.cpp:333]()): Creates the `DeviceManager` instance, which scans for connected hardware devices (unless `-D` flag is used) and manages device lifecycle.

10. **Main Window** ([main.cpp:340-350]()): Creates and shows the `MainWindow`, then optionally restores previous sessions or adds a default session. If files were specified on the command line, they are loaded.

11. **Signal Handler** ([main.cpp:352-360]()): If `ENABLE_SIGNALS` is enabled, sets up a `SignalHandler` to gracefully handle SIGINT and SIGTERM signals by closing the main window.

12. **Event Loop** ([main.cpp:363]()): Starts the Qt event loop with `a.exec()`, which blocks until the application exits.

Sources: [main.cpp:171-380](), [pv/application.cpp:61-68](), [CMakeLists.txt:479-521]()

## Platform-Specific Considerations

### Windows

Windows builds require static linking to dependencies and do not support UNIX signals:

- **Static Linking**: `STATIC_PKGDEPS_LIBS` is automatically set to `TRUE` on Windows ([CMakeLists.txt:53-60]())
- **No Signal Support**: `ENABLE_SIGNALS` is forced to `FALSE` on Windows ([CMakeLists.txt:58-60]())
- **Qt Plugins**: Windows builds statically link Qt SVG and Windows integration plugins ([CMakeLists.txt:634-652]())
- **Installer**: NSIS installer script is generated at [contrib/pulseview_cross.nsi.in]() for creating Windows installers

The installer includes:
- PulseView executable
- Zadig tool for WinUSB driver installation
- Python runtime and protocol decoders
- Firmware files for hardware devices
- Example data files (optional)

Sources: [CMakeLists.txt:53-61](), [CMakeLists.txt:516-521](), [CMakeLists.txt:634-652](), [contrib/pulseview_cross.nsi.in:1-344]()

### Linux/Unix

Linux builds use dynamic linking by default and support UNIX signal handling:

- **Signal Handling**: Enabled by default, allows `Ctrl+C` and other signals to gracefully close the application
- **Installation Paths**: Uses standard GNU install directories (`CMAKE_INSTALL_*` variables)
- **Desktop Integration**: Installs `.desktop` file and icons to standard XDG locations ([CMakeLists.txt:681-695]())

Sources: [CMakeLists.txt:44-60](), [CMakeLists.txt:681-695]()

### Android

Android builds have special requirements:

- **Library Support**: Requires `libsigrokandroidutils` (0.1.0+) for Android-specific utilities ([CMakeLists.txt:144-146]())
- **Shared Library**: Built as a shared library instead of executable ([CMakeLists.txt:664-668]())
- **Asset Reading**: Uses custom `AndroidAssetReader` and `AndroidLogHandler` ([main.cpp:65-69](), [main.cpp:191-195]())
- **Resource Reader**: Sets custom resource reader on sigrok context ([main.cpp:312-314]())

Sources: [CMakeLists.txt:144-146](), [CMakeLists.txt:523-528](), [CMakeLists.txt:664-668](), [main.cpp:65-69](), [main.cpp:191-195]()

## Command Line Options

PulseView supports several command line options for customizing startup behavior:

| Option | Description |
|--------|-------------|
| `-V, --version` | Display version information and exit |
| `-h, --help` | Show help message |
| `-l, --loglevel` | Set libsigrok/libsigrokdecode log level (0-5) |
| `-d, --driver` | Specify device driver to use |
| `-D, --dont-scan` | Don't auto-scan for devices, use only `-d` spec |
| `-i, --input-file` | Load input from file |
| `-I, --input-format` | Specify input file format |
| `-s, --settings` | Load PulseView session setup from file |
| `-c, --clean` | Don't restore previous sessions on startup |

**Example Usage:**

```bash
# Run with debug logging
pulseview -l 5

# Load a specific file
pulseview -i capture.sr

# Don't scan for devices, use demo driver
pulseview -D -d demo

# Clean start without restoring sessions
pulseview -c
```

Sources: [main.cpp:150-169](), [main.cpp:197-278]()

## Version Information

PulseView collects comprehensive version information at startup, accessible via the `-V` flag or the About dialog:

```mermaid
graph LR
    APP["Application::collect_version_info()<br/>pv/application.cpp:152"]
    
    subgraph "Library Versions"
        PV["PulseView version<br/>PV_VERSION_STRING"]
        QT["Qt version<br/>qVersion()"]
        GLIBMM["glibmm version<br/>PV_GLIBMM_VERSION"]
        BOOST["Boost version<br/>BOOST_LIB_VERSION"]
        EXPRTK["exprtk date<br/>exprtk::information::date"]
        LIBSR["libsigrok build/runtime"]
        LIBSRD["libsigrokdecode build/runtime"]
    end
    
    subgraph "Search Paths"
        FWPATH["Firmware paths<br/>sr_resourcepaths_get()"]
        PDPATH["Protocol decoder paths<br/>srd_searchpaths_get()"]
    end
    
    subgraph "Capabilities"
        DRIVERS["Hardware drivers<br/>context->drivers()"]
        INFMT["Input formats<br/>context->input_formats()"]
        OUTFMT["Output formats<br/>context->output_formats()"]
        DECODERS["Protocol decoders<br/>srd_decoder_list()"]
    end
    
    APP --> PV
    APP --> QT
    APP --> GLIBMM
    APP --> BOOST
    APP --> EXPRTK
    APP --> LIBSR
    APP --> LIBSRD
    APP --> FWPATH
    APP --> PDPATH
    APP --> DRIVERS
    APP --> INFMT
    APP --> OUTFMT
    APP --> DECODERS
```

The version information includes:
- **Application metadata**: PulseView version (from [CMakeLists.txt:287]() and git hash if available)
- **Library versions**: Qt, glibmm, Boost, exprtk, libsigrok, libsigrokdecode with both compile-time and runtime versions
- **Build information**: Host system, SCPI backends, linked libraries
- **Resource paths**: Firmware and protocol decoder search paths
- **Supported features**: Hardware drivers, input/output formats, protocol decoders

Sources: [pv/application.cpp:152-246](), [pv/application.hpp:51-60](), [CMakeLists.txt:286-320]()

## Next Steps

After successfully building and running PulseView:

- For detailed build configuration and troubleshooting, see [Building from Source](#2.1)
- For an in-depth explanation of initialization internals, see [Application Initialization](#2.2)
- To understand the overall architecture, see [Architecture Overview](#3)
- To learn about device management, see [Device Management](#4.2)
- To explore the settings system, see [Settings System](#4.3)

Sources: [CMakeLists.txt:1-724](), [main.cpp:1-380](), [INSTALL:1-82]()

---

# Page: Building from Source

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [INSTALL](INSTALL)
- [main.cpp](main.cpp)
- [pv/application.cpp](pv/application.cpp)
- [pv/application.hpp](pv/application.hpp)
- [pv/exprtk.hpp](pv/exprtk.hpp)
- [test/CMakeLists.txt](test/CMakeLists.txt)

</details>



This document provides comprehensive instructions for building PulseView from source code using CMake. It covers required dependencies, build configuration options, platform-specific considerations, and the complete build workflow.

For information about application initialization after building, see [Application Initialization](#2.2).

---

## Overview

PulseView uses CMake as its build system, with support for multiple platforms including Linux, Windows, macOS, and Android. The build process involves dependency resolution, configuration of optional features, compilation, and optional installation.

**Sources:** [CMakeLists.txt:1-724](), [INSTALL:1-82]()

---

## Build System Architecture

The following diagram shows the CMake build system structure and how different components are configured:

```mermaid
graph TB
    ROOT["CMakeLists.txt<br/>Root Build Configuration"]
    MANUAL["manual/<br/>CMakeLists.txt"]
    TEST["test/<br/>CMakeLists.txt"]
    
    CONFIG["config.h.in<br/>Configuration Header"]
    CONFIGOUT["config.h<br/>Generated Header"]
    
    DEPS["Dependency Resolution"]
    PKGCONFIG["pkg-config<br/>Library Detection"]
    FINDQT["Qt5/Qt6<br/>Detection"]
    FINDBOOST["Boost<br/>Detection"]
    
    OPTIONS["Build Options"]
    ENABLE_DECODE["ENABLE_DECODE"]
    ENABLE_FLOW["ENABLE_FLOW"]
    ENABLE_TESTS["ENABLE_TESTS"]
    ENABLE_SIGNALS["ENABLE_SIGNALS"]
    ENABLE_STACKTRACE["ENABLE_STACKTRACE"]
    STATIC_LIBS["STATIC_PKGDEPS_LIBS"]
    
    SOURCES["Source Files"]
    MAINSRC["pulseview_SOURCES"]
    TESTSRC["pulseview_TEST_SOURCES"]
    RESOURCES["pulseview_RESOURCES"]
    
    TARGET["Build Targets"]
    MAINEXE["pulseview executable"]
    TESTEXE["pulseview-test"]
    
    ROOT --> MANUAL
    ROOT --> TEST
    ROOT --> CONFIG
    CONFIG --> CONFIGOUT
    
    ROOT --> DEPS
    DEPS --> PKGCONFIG
    DEPS --> FINDQT
    DEPS --> FINDBOOST
    
    ROOT --> OPTIONS
    OPTIONS --> ENABLE_DECODE
    OPTIONS --> ENABLE_FLOW
    OPTIONS --> ENABLE_TESTS
    OPTIONS --> ENABLE_SIGNALS
    OPTIONS --> ENABLE_STACKTRACE
    OPTIONS --> STATIC_LIBS
    
    ROOT --> SOURCES
    SOURCES --> MAINSRC
    SOURCES --> TESTSRC
    SOURCES --> RESOURCES
    
    ROOT --> TARGET
    TARGET --> MAINEXE
    TARGET --> TESTEXE
```

**Sources:** [CMakeLists.txt:22-724]()

---

## Required Dependencies

### Core Dependencies

The following table lists the core dependencies required to build PulseView:

| Dependency | Minimum Version | Purpose | Detection Method |
|------------|----------------|---------|------------------|
| CMake | 2.8.12 | Build system | Version check |
| C++ Compiler | C++11 support | Compilation | Compiler flags check |
| Qt | 5.3 or 6.2 | UI framework | `find_package(Qt5/Qt6)` |
| Boost | 1.55 or 1.65.1* | Utilities, filesystem | `find_package(Boost)` |
| glib-2.0 | 2.28.0 | Core library | pkg-config |
| glibmm | 2.4 or 2.68 | C++ bindings | pkg-config |
| libsigrokcxx | 0.5.2 | Hardware abstraction | pkg-config |
| pkg-config | 0.22 | Dependency detection | System check |

*Boost 1.65.1 required if `ENABLE_STACKTRACE` is enabled

**Sources:** [CMakeLists.txt:78-208](), [INSTALL:5-32]()

### Qt Components

PulseView requires the following Qt modules:

```mermaid
graph LR
    QT["Qt Framework<br/>(5.3+ or 6.2+)"]
    
    CORE["Qt5Core/Qt6Core"]
    GUI["Qt5Gui/Qt6Gui"]
    WIDGETS["Qt5Widgets/Qt6Widgets"]
    SVG["Qt5Svg/Qt6Svg"]
    LINGUIST["Qt5LinguistTools"]
    
    QT --> CORE
    QT --> GUI
    QT --> WIDGETS
    QT --> SVG
    QT --> LINGUIST
    
    PLUGINS["Platform Plugins<br/>(Windows only)"]
    QSVG["QSvgPlugin"]
    QWINDOWS["QWindowsIntegrationPlugin"]
    
    QT --> PLUGINS
    PLUGINS --> QSVG
    PLUGINS --> QWINDOWS
```

**Sources:** [CMakeLists.txt:157-184](), [CMakeLists.txt:634-651]()

### Boost Components

The required Boost libraries vary based on build options:

| Component | Always Required | Conditional |
|-----------|----------------|-------------|
| `boost_filesystem` | Yes | - |
| `boost_serialization` | Yes | - |
| `boost_unit_test_framework` | No | `ENABLE_TESTS=ON` |
| `boost_stacktrace_backtrace` | No | `ENABLE_STACKTRACE=ON` + Backtrace found |
| `boost_stacktrace_basic` | No | `ENABLE_STACKTRACE=ON` + No Backtrace |

**Sources:** [CMakeLists.txt:186-203]()

---

## Optional Dependencies

### Protocol Decoder Support

| Dependency | Version | CMake Option | Purpose |
|------------|---------|--------------|---------|
| libsigrokdecode | 0.5.2 | `ENABLE_DECODE` | Protocol decoding |

When enabled, the following sources are added to the build:

**Sources:** [CMakeLists.txt:140-142](), [CMakeLists.txt:484-514]()

### Flow Graph Support

| Dependency | Version | CMake Option | Purpose |
|------------|---------|--------------|---------|
| libsigrokflow | 0.1.0 | `ENABLE_FLOW` | Flow-based processing |
| gstreamermm-1.0 | 1.8.0 | `ENABLE_FLOW` | GStreamer C++ bindings |

**Sources:** [CMakeLists.txt:132-135]()

### Platform-Specific Dependencies

| Dependency | Platform | Purpose |
|------------|----------|---------|
| libsigrokandroidutils | Android | Android-specific utilities |

**Sources:** [CMakeLists.txt:144-146]()

---

## Build Configuration Options

### CMake Option Reference

The following options can be passed to CMake using `-D<OPTION>=<VALUE>`:

```mermaid
graph TD
    OPTIONS["CMake Build Options"]
    
    DECODE["ENABLE_DECODE<br/>Default: TRUE"]
    FLOW["ENABLE_FLOW<br/>Default: FALSE"]
    SIGNALS["ENABLE_SIGNALS<br/>Default: TRUE"]
    STACKTRACE["ENABLE_STACKTRACE<br/>Default: FALSE"]
    TESTS["ENABLE_TESTS<br/>Default: FALSE"]
    WERROR["DISABLE_WERROR<br/>Default: TRUE"]
    STATIC["STATIC_PKGDEPS_LIBS<br/>Default: FALSE*"]
    TS["ENABLE_TS_UPDATE<br/>Default: FALSE"]
    
    OPTIONS --> DECODE
    OPTIONS --> FLOW
    OPTIONS --> SIGNALS
    OPTIONS --> STACKTRACE
    OPTIONS --> TESTS
    OPTIONS --> WERROR
    OPTIONS --> STATIC
    OPTIONS --> TS
    
    DECODE --> DECSRC["Adds decoder sources"]
    DECODE --> DECDEF["Defines ENABLE_DECODE"]
    
    FLOW --> FLOWDEF["Defines ENABLE_FLOW"]
    
    SIGNALS --> SIGDEF["Defines ENABLE_SIGNALS"]
    SIGNALS --> SIGSRC["Adds signalhandler.cpp"]
    
    STACKTRACE --> STDEF["Defines ENABLE_STACKTRACE"]
    STACKTRACE --> STBOOST["Requires Boost.Stacktrace"]
    
    TESTS --> TESTDIR["Builds test/ subdirectory"]
    
    STATIC --> STATLINK["Static linking of libraries"]
    
    NOTE["*Automatically TRUE on Windows"]
    STATIC -.-> NOTE
```

**Sources:** [CMakeLists.txt:44-60]()

### Option Details

#### ENABLE_DECODE (Default: TRUE)

Enables protocol decoder support via libsigrokdecode.

**Effect on build:**
- Defines preprocessor macro `ENABLE_DECODE` [CMakeLists.txt:578-580]()
- Adds decoder-related source files [CMakeLists.txt:484-514]()
- Links against libsigrokdecode
- Initializes libsigrokdecode in [main.cpp:317-326]()

#### ENABLE_FLOW (Default: FALSE)

Enables experimental flow graph support.

**Effect on build:**
- Defines preprocessor macro `ENABLE_FLOW` [CMakeLists.txt:574-576]()
- Requires gstreamermm and libsigrokflow
- Initializes in [main.cpp:181-187]()

#### ENABLE_SIGNALS (Default: TRUE, forced FALSE on Windows)

Enables UNIX signal handling for graceful shutdown.

**Effect on build:**
- Defines preprocessor macro `ENABLE_SIGNALS` [CMakeLists.txt:586-588]()
- Adds [signalhandler.cpp]() and [signalhandler.hpp]() [CMakeLists.txt:479-482]()
- Sets up signal handlers in [main.cpp:352-360]()

#### ENABLE_STACKTRACE (Default: FALSE)

Enables stack trace generation on crashes for debugging.

**Effect on build:**
- Defines preprocessor macros `ENABLE_STACKTRACE` and optionally `BOOST_STACKTRACE_USE_BACKTRACE` [CMakeLists.txt:590-595]()
- Requires Boost >= 1.65.1 with stacktrace libraries [CMakeLists.txt:191-203]()
- Adds `-no-pie -fno-pie` compiler/linker flags
- Implements crash handlers in [main.cpp:86-148]()

#### STATIC_PKGDEPS_LIBS (Default: FALSE, forced TRUE on Windows)

Controls whether to statically link pkg-config managed libraries.

**Effect on build:**
- Changes include directories and link flags [CMakeLists.txt:607-632]()
- Automatically enabled on Windows [CMakeLists.txt:53-56]()

#### ENABLE_TESTS (Default: FALSE)

Enables unit test compilation.

**Effect on build:**
- Adds `boost_unit_test_framework` requirement [CMakeLists.txt:187-189]()
- Processes [test/CMakeLists.txt:1-217]()
- Creates `pulseview-test` executable [test/CMakeLists.txt:210-216]()

**Sources:** [CMakeLists.txt:44-60](), [CMakeLists.txt:574-595]()

---

## Standard Build Configuration

### Compiler Requirements

PulseView requires C++11, C++14, or C++17 support:

```mermaid
graph LR
    CHECK["Compiler Check"]
    
    CXX17["C++17 Available?"]
    CXX14["C++14 Available?"]
    CXX11["C++11 Available?"]
    
    USE17["Use -std=c++17<br/>CMAKE_CXX_STANDARD=17"]
    USE14["Use -std=c++14<br/>CMAKE_CXX_STANDARD=14"]
    USE11["Use -std=c++11<br/>CMAKE_CXX_STANDARD=11"]
    ERROR["FATAL_ERROR"]
    
    CHECK --> CXX17
    CXX17 -->|Yes| USE17
    CXX17 -->|No| CXX14
    CXX14 -->|Yes| USE14
    CXX14 -->|No| CXX11
    CXX11 -->|Yes| USE11
    CXX11 -->|No| ERROR
```

**Sources:** [CMakeLists.txt:86-119]()

### Atomic Operations

PulseView checks for atomic operation support:

1. First checks if atomics work without explicit linking [CMakeLists.txt:236-238]()
2. If not, searches for `libatomic` and tests with it [CMakeLists.txt:241-252]()
3. Adds `libatomic` to link libraries if needed [CMakeLists.txt:623]()

**Sources:** [CMakeLists.txt:209-253]()

### Preprocessor Definitions

The build system adds the following global definitions:

| Definition | Purpose |
|------------|---------|
| `QT_NO_KEYWORDS` | Prevents Qt macro conflicts |
| `__STDC_LIMIT_MACROS` | Enables stdint.h limit macros |
| `BOOST_MATH_DISABLE_FLOAT128=1` | Disables Boost float128 |
| `-Wall -Wextra` | Enable warnings |
| `-Werror` | Warnings as errors (unless `DISABLE_WERROR=TRUE`) |

**Sources:** [CMakeLists.txt:564-584]()

---

## Build Process

### Step-by-Step Build Instructions

#### 1. Obtain Source Code

```bash
git clone git://sigrok.org/pulseview
cd pulseview
```

#### 2. Configure Build

Basic configuration:
```bash
cmake .
```

Configuration with options:
```bash
cmake . \
  -DENABLE_DECODE=ON \
  -DENABLE_TESTS=ON \
  -DCMAKE_BUILD_TYPE=RelWithDebInfo
```

#### 3. Compile

```bash
make
```

For parallel compilation (e.g., 4 cores):
```bash
make -j4
```

#### 4. Install (Optional)

```bash
sudo make install
```

**Sources:** [INSTALL:38-51]()

### Build Types

CMake supports several build types controlled by `CMAKE_BUILD_TYPE`:

| Build Type | Optimization | Debug Info | Purpose |
|------------|-------------|------------|---------|
| `Debug` | `-O0` | Full | Development |
| `Release` | `-O3` | None | Production |
| `RelWithDebInfo` | `-O2` | Full | Default, debugging optimized builds |
| `MinSizeRel` | `-Os` | None | Size-constrained environments |

Default is `RelWithDebInfo` [CMakeLists.txt:62-66]()

**Sources:** [CMakeLists.txt:62-66]()

---

## Platform-Specific Configuration

### Windows Build

Windows builds have special requirements:

```mermaid
graph TB
    WINBUILD["Windows Build"]
    
    STATIC["STATIC_PKGDEPS_LIBS=TRUE<br/>(forced)"]
    NOSIGNALS["ENABLE_SIGNALS=FALSE<br/>(forced)"]
    
    QTPLUGINS["Static Qt Plugins"]
    QSVG["QSvgPlugin"]
    QWIN["QWindowsIntegrationPlugin"]
    QPLAT["Qt5PlatformSupport<br/>(Qt < 5.8.0 only)"]
    
    BIGOBJ["-Wa,-mbig-obj -O3<br/>(large object files)"]
    
    ICON["pulseviewico.rc<br/>(Application Icon)"]
    
    MWINDOWS["-mwindows flag<br/>(Release builds)"]
    
    NSIS["NSIS Installer<br/>pulseview_cross.nsi"]
    
    WINBUILD --> STATIC
    WINBUILD --> NOSIGNALS
    WINBUILD --> QTPLUGINS
    WINBUILD --> BIGOBJ
    WINBUILD --> ICON
    WINBUILD --> MWINDOWS
    WINBUILD --> NSIS
    
    QTPLUGINS --> QSVG
    QTPLUGINS --> QWIN
    QTPLUGINS --> QPLAT
```

**Key configurations:**
- Static linking enabled automatically [CMakeLists.txt:53-56]()
- UNIX signals disabled [CMakeLists.txt:58-60]()
- Large object file compilation flags [CMakeLists.txt:570-572]()
- Static Qt plugins required [CMakeLists.txt:634-651]()
- Application icon resource [CMakeLists.txt:516-521]()
- Hide console in release builds [CMakeLists.txt:672-675]()
- NSIS installer script generation [CMakeLists.txt:698]()

**Sources:** [CMakeLists.txt:53-60](), [CMakeLists.txt:516-521](), [CMakeLists.txt:634-675](), [CMakeLists.txt:698]()

### Android Build

Android builds create a shared library instead of an executable:

```mermaid
graph LR
    ANDROID["Android Build"]
    
    UTILS["libsigrokandroidutils"]
    ASSETREADER["AndroidAssetReader"]
    LOGHANDLER["AndroidLogHandler"]
    
    SHAREDLIB["Shared Library<br/>(not executable)"]
    LIBLOG["Link -llog"]
    
    ANDROID --> UTILS
    ANDROID --> ASSETREADER
    ANDROID --> LOGHANDLER
    ANDROID --> SHAREDLIB
    ANDROID --> LIBLOG
```

**Key configurations:**
- Requires libsigrokandroidutils [CMakeLists.txt:144-146]()
- Adds Android-specific sources [CMakeLists.txt:523-528]()
- Creates shared library instead of executable [CMakeLists.txt:665]()
- Links against Android log library [CMakeLists.txt:659-661]()
- Initializes Android utilities in [main.cpp:191-195]()

**Sources:** [CMakeLists.txt:144-146](), [CMakeLists.txt:523-528](), [CMakeLists.txt:659-668]()

---

## Source File Organization

### Main Application Sources

The build process compiles the following source categories:

```mermaid
graph TB
    SOURCES["pulseview_SOURCES"]
    
    CORE["Core Application"]
    MAINENTRY["main.cpp"]
    APPLICATION["pv/application.cpp"]
    MAINWINDOW["pv/mainwindow.cpp"]
    SESSION["pv/session.cpp"]
    DEVMGR["pv/devicemanager.cpp"]
    GLOBALSETTINGS["pv/globalsettings.cpp"]
    
    DATA["Data Layer"]
    SIGNALBASE["pv/data/signalbase.cpp"]
    LOGIC["pv/data/logic.cpp"]
    ANALOG["pv/data/analog.cpp"]
    SEGMENTS["pv/data/*segment.cpp"]
    
    VIEWS["View Layer"]
    TRACEVIEW["pv/views/trace/view.cpp"]
    SIGNALS["pv/views/trace/*signal.cpp"]
    
    DIALOGS["Dialogs & Widgets"]
    CONNECT["pv/dialogs/connect.cpp"]
    SETTINGS["pv/dialogs/settings.cpp"]
    WIDGETS["pv/widgets/*.cpp"]
    
    OPTIONAL["Optional Components"]
    DECODE["Decoder Sources<br/>(ENABLE_DECODE)"]
    SIGHANDLER["signalhandler.cpp<br/>(ENABLE_SIGNALS)"]
    
    SOURCES --> CORE
    CORE --> MAINENTRY
    CORE --> APPLICATION
    CORE --> MAINWINDOW
    CORE --> SESSION
    CORE --> DEVMGR
    CORE --> GLOBALSETTINGS
    
    SOURCES --> DATA
    DATA --> SIGNALBASE
    DATA --> LOGIC
    DATA --> ANALOG
    DATA --> SEGMENTS
    
    SOURCES --> VIEWS
    VIEWS --> TRACEVIEW
    VIEWS --> SIGNALS
    
    SOURCES --> DIALOGS
    DIALOGS --> CONNECT
    DIALOGS --> SETTINGS
    DIALOGS --> WIDGETS
    
    SOURCES --> OPTIONAL
    OPTIONAL --> DECODE
    OPTIONAL --> SIGHANDLER
```

**Complete source list:** [CMakeLists.txt:331-409]()

**Sources:** [CMakeLists.txt:331-528]()

### Decoder Sources (Optional)

When `ENABLE_DECODE=ON`, additional sources are compiled:

| Category | Files |
|----------|-------|
| Decoder Core | `pv/data/decodesignal.cpp`, `pv/data/decode/*.cpp` |
| Decoder UI | `pv/subwindows/decoder_selector/*.cpp` |
| Decoder Views | `pv/views/decoder_binary/*.cpp`, `pv/views/tabular_decoder/*.cpp` |
| Decoder Widgets | `pv/widgets/decoder*.cpp` |
| Trace Display | `pv/views/trace/decodetrace.cpp` |

**Sources:** [CMakeLists.txt:484-514]()

### Qt Resources and Translations

The build system processes Qt resources and translations:

```mermaid
graph LR
    RESOURCES["Qt Resources"]
    QRC["pulseview.qrc"]
    
    TRANSLATIONS["Translations"]
    TS["l10n/*.ts files"]
    QM["l10n/*.qm files"]
    TRANSQRC["translations.qrc"]
    
    QT5["Qt5 Build"]
    QT6["Qt6 Build"]
    
    AUTORCC["Qt RCC Processing"]
    
    RESOURCES --> QRC
    TRANSLATIONS --> TS
    TS --> QM
    QM --> TRANSQRC
    
    QRC --> AUTORCC
    TRANSQRC --> AUTORCC
    
    AUTORCC --> QT5
    AUTORCC --> QT6
```

**Sources:** [CMakeLists.txt:475-558]()

---

## Configuration Header Generation

CMake generates `config.h` from `config.h.in` with version and build information:

### Version Information

| Macro | Source | Example |
|-------|--------|---------|
| `PV_TITLE` | Static | "PulseView" |
| `PV_VERSION_STRING` | Git-derived | "0.5.0" or "0.5.0-git-a1b2c3d" |
| `PV_VERSION_MAJOR` | Parsed from version | 0 |
| `PV_VERSION_MINOR` | Parsed from version | 5 |
| `PV_VERSION_MICRO` | Parsed from version | 0 |

**Git version detection:**
```mermaid
graph TD
    GITCHECK["git_describe()"]
    TAGGED["On tagged release?"]
    NOTAG["Not on tag"]
    
    USEBASE["Use base version<br/>PV_VERSION_STRING"]
    GETHASH["get_git_head_revision()"]
    APPENDHASH["Append -git-SHORTHASH<br/>to version"]
    
    GITCHECK --> TAGGED
    TAGGED -->|Yes| USEBASE
    TAGGED -->|No| NOTAG
    NOTAG --> GETHASH
    GETHASH --> APPENDHASH
```

**Sources:** [CMakeLists.txt:286-320](), [CMakeLists.txt:322-325]()

### Feature Detection

The configuration header includes results from feature detection:

| Macro | Detection Method | Purpose |
|-------|------------------|---------|
| `HAVE_UNALIGNED_LITTLE_ENDIAN_ACCESS` | `memaccess_check_unaligned_le()` | Optimize memory access |
| `HAVE_SRD_SESSION_SEND_EOF` | Compile test | libsigrokdecode API version |

**Sources:** [CMakeLists.txt:280](), [CMakeLists.txt:257-274]()

---

## Linking Configuration

### Library Link Order

The final executable links against libraries in the following order:

```mermaid
graph TD
    TARGET["pulseview executable"]
    
    BOOST["Boost Libraries"]
    QT["Qt Libraries"]
    THREAD["CMAKE_THREAD_LIBS_INIT"]
    ATOMIC["LIBATOMIC_LIBRARY"]
    PKGDEPS["pkg-config Libraries"]
    
    BOOSTFS["boost_filesystem"]
    BOOSTSER["boost_serialization"]
    BOOSTTEST["boost_unit_test_framework<br/>(tests only)"]
    BOOSTSTACK["boost_stacktrace_*<br/>(stacktrace only)"]
    
    QTCORE["Qt5/6::Core"]
    QTGUI["Qt5/6::Gui"]
    QTWIDGETS["Qt5/6::Widgets"]
    QTSVG["Qt5/6::Svg"]
    
    QPLUGINS["Qt Static Plugins<br/>(Windows)"]
    
    SIGROKCXX["libsigrokcxx"]
    SROKDECODE["libsigrokdecode"]
    GLIB["glib-2.0, glibmm"]
    
    TARGET --> BOOST
    TARGET --> QT
    TARGET --> THREAD
    TARGET --> ATOMIC
    TARGET --> PKGDEPS
    
    BOOST --> BOOSTFS
    BOOST --> BOOSTSER
    BOOST --> BOOSTTEST
    BOOST --> BOOSTSTACK
    
    QT --> QTCORE
    QT --> QTGUI
    QT --> QTWIDGETS
    QT --> QTSVG
    QT --> QPLUGINS
    
    PKGDEPS --> SIGROKCXX
    PKGDEPS --> SROKDECODE
    PKGDEPS --> GLIB
```

**Sources:** [CMakeLists.txt:619-670]()

### Static vs Dynamic Linking

Controlled by `STATIC_PKGDEPS_LIBS`:

| Mode | Include Dirs | Link Libraries |
|------|-------------|----------------|
| Dynamic | `PKGDEPS_INCLUDE_DIRS` | `PKGDEPS_LIBRARIES` |
| Static | `PKGDEPS_STATIC_INCLUDE_DIRS` | `PKGDEPS_STATIC_LDFLAGS` |

**Sources:** [CMakeLists.txt:607-632]()

---

## Installation

### Install Targets

Running `make install` installs the following components:

| Component | Destination | Source |
|-----------|-------------|--------|
| Executable | `${CMAKE_INSTALL_PREFIX}/bin/` | `pulseview` |
| Man page | `${CMAKE_INSTALL_MANDIR}/man1/` | `doc/pulseview.1` |
| Desktop file | `${CMAKE_INSTALL_DATAROOTDIR}/applications/` | `contrib/org.sigrok.PulseView.desktop` |
| AppData | `${CMAKE_INSTALL_DATAROOTDIR}/metainfo/` | `contrib/org.sigrok.PulseView.appdata.xml` |
| Icons (PNG) | `${CMAKE_INSTALL_DATAROOTDIR}/icons/hicolor/48x48/apps/` | `icons/pulseview.png` |
| Icons (SVG) | `${CMAKE_INSTALL_DATAROOTDIR}/icons/hicolor/scalable/apps/` | `icons/pulseview.svg` |

**Sources:** [CMakeLists.txt:681-696]()

### Packaging

CPack is configured for source package generation:

```bash
mkdir dist
cd dist
cmake ..
make package_source
```

This creates a `.tar.gz` source distribution with version information.

**Sources:** [CMakeLists.txt:701-713](), [INSTALL:54-63]()

---

## Testing

### Test Build Configuration

When `ENABLE_TESTS=ON`, a separate test executable is built:

```mermaid
graph LR
    TESTSRC["pulseview_TEST_SOURCES"]
    MAINSRC["Main Application Sources"]
    TESTSRC_ONLY["Test-Specific Sources"]
    
    TESTEXE["pulseview-test executable"]
    
    BOOST_UTF["boost_unit_test_framework"]
    
    TESTSRC --> MAINSRC
    TESTSRC --> TESTSRC_ONLY
    
    TESTSRC --> TESTEXE
    BOOST_UTF --> TESTEXE
    
    TESTSRC_ONLY --> DATA_TESTS["test/data/*.cpp"]
    TESTSRC_ONLY --> VIEW_TESTS["test/view/*.cpp"]
    TESTSRC_ONLY --> UTIL_TESTS["test/util.cpp"]
    TESTSRC_ONLY --> TEST_MAIN["test/test.cpp"]
```

**Test sources include:**
- Most application sources (reused) [test/CMakeLists.txt:22-104]()
- Test-specific files [test/CMakeLists.txt:98-104]()
- Decoder tests if `ENABLE_DECODE=ON` [test/CMakeLists.txt:173-203]()

**Running tests:**
```bash
cmake . -DENABLE_TESTS=ON
make
make test
# or directly:
./test/pulseview-test
```

**Sources:** [test/CMakeLists.txt:1-217](), [CMakeLists.txt:719-723]()

---

## Troubleshooting

### Common Build Issues

#### Missing Dependencies

**Error:** `Could not find package Qt5`
**Solution:** Install Qt5 development packages and ensure `CMAKE_PREFIX_PATH` includes Qt installation directory.

**Error:** `libsigrok C++ bindings missing`
**Solution:** Build and install libsigrok with C++ bindings enabled [CMakeLists.txt:148-151]()

#### Compiler Issues

**Error:** `Need modern C++, at least language standard 11`
**Solution:** Update compiler to one supporting C++11 or newer [CMakeLists.txt:103](), [CMakeLists.txt:117]()

**Error:** `Compiler must support std::atomic!`
**Solution:** Install libatomic or use a newer toolchain [CMakeLists.txt:248]()

#### Qt Version Conflicts

**Error:** Qt5 and Qt6 detection conflicts
**Solution:** Explicitly set Qt version:
```bash
cmake . -DCMAKE_PREFIX_PATH=/path/to/qt5
```

**Sources:** [CMakeLists.txt:156-178]()

### Build System Verification

To verify the build configuration, examine CMake output:

```bash
cmake . 2>&1 | grep -E "Qt version|C\+\+|PKGDEPS|Boost"
```

Expected output includes:
- C++ standard being used [CMakeLists.txt:91](), [CMakeLists.txt:95](), [CMakeLists.txt:99]()
- Qt version detected [CMakeLists.txt:161](), [CMakeLists.txt:164]()
- Boost version and components
- pkg-config library versions

**Sources:** [CMakeLists.txt:86-165]()

---

## Advanced Build Scenarios

### Out-of-Source Builds

Recommended for keeping source tree clean:

```bash
mkdir build
cd build
cmake ..
make
```

### Cross-Compilation

For cross-compilation, specify a toolchain file:

```bash
cmake .. -DCMAKE_TOOLCHAIN_FILE=/path/to/toolchain.cmake
```

Windows cross-compilation from Linux typically requires:
- MinGW toolchain
- Cross-compiled Qt
- Cross-compiled dependencies

**Sources:** [CMakeLists.txt:698]() (NSIS installer for Windows cross-compilation)

### Manual Dependency Paths

Override automatic detection:

```bash
cmake . \
  -DCMAKE_PREFIX_PATH="/opt/Qt/5.15.2;/opt/boost_1_75_0" \
  -DBoost_INCLUDE_DIR=/opt/boost_1_75_0/include \
  -DBoost_LIBRARY_DIR=/opt/boost_1_75_0/lib
```

---

## Summary

This page documented the complete PulseView build system based on CMake, including:

1. **Dependencies**: Core libraries (Qt, Boost, libsigrok*) and optional components (decoders, flow, tests)
2. **Configuration**: Build options controlling features and compilation behavior
3. **Build Process**: Standard CMake workflow from configuration to installation
4. **Platform Support**: Special handling for Windows, Android, and Linux
5. **Testing**: Unit test compilation and execution
6. **Troubleshooting**: Common issues and solutions

For the next steps after building, see [Application Initialization](#2.2) to understand how PulseView starts up and initializes its subsystems.

**Sources:** [CMakeLists.txt:1-724](), [INSTALL:1-82](), [main.cpp:171-380](), [test/CMakeLists.txt:1-217]()

---

# Page: Application Initialization

# Application Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [INSTALL](INSTALL)
- [main.cpp](main.cpp)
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

This document describes the PulseView application startup sequence, from program entry at `main()` through library initialization, settings configuration, and window display. It covers the initialization of core subsystems including libsigrok, libsigrokdecode (if enabled), the Qt application framework, and the main user interface.

For information about building the application from source, see [Building from Source](#2.1). For details on session management after initialization, see [MainWindow and Session Management](#4.1).

## Overview

Application initialization follows a well-defined sequence to ensure all dependencies are available before higher-level components are constructed. The process is orchestrated by the `main()` function in [main.cpp](), which coordinates the setup of external libraries, the Qt application framework, global settings, and finally the main window and device manager.

The initialization can be divided into these phases:

1. **Pre-Qt Library Initialization** - GStreamer and libsigrokflow (optional)
2. **Qt Application Creation** - Construction of the `Application` object
3. **Command-Line Argument Processing** - Parsing user-specified options
4. **Settings and Configuration** - Global settings initialization and theme/language setup
5. **Library Context Creation** - libsigrok and libsigrokdecode initialization
6. **Signal Handlers** - Optional crash handling and UNIX signal setup
7. **Device Manager Creation** - Hardware device discovery
8. **Main Window Setup** - UI construction and display
9. **Session Restoration** - Loading previous state if requested

## Initialization Sequence

### Phase 1: Pre-Qt Library Initialization

```mermaid
graph TD
    Start["main() Entry<br/>[main.cpp:171]"]
    
    Start --> GstCheck{"ENABLE_FLOW<br/>defined?"}
    GstCheck -->|Yes| GstInit["Gst::init()<br/>[main.cpp:183]"]
    GstInit --> SrfInit["Srf::init()<br/>[main.cpp:186]"]
    SrfInit --> AppCreate
    GstCheck -->|No| AppCreate["Application(argc, argv)<br/>[main.cpp:189]"]
    
    AppCreate --> AndroidCheck{"Android<br/>Platform?"}
    AndroidCheck -->|Yes| AndroidInit["srau_init_environment()<br/>AndroidLogHandler::install_callbacks()<br/>[main.cpp:192-193]"]
    AndroidInit --> ArgParse
    AndroidCheck -->|No| ArgParse["Parse Command-Line Args<br/>[main.cpp:198-278]"]
```

**Sources:** [main.cpp:171-196]()

The very first step occurs before Qt is even initialized. If the application is compiled with `ENABLE_FLOW` support (for GStreamer-based data acquisition), GStreamer must be initialized via `Gst::init()` [main.cpp:183](). This is followed by libsigrokflow initialization via `Srf::init()` [main.cpp:186]().

On Android platforms, additional initialization includes setting up the environment with `srau_init_environment()` and installing custom log handlers [main.cpp:192-194]().

### Phase 2: Qt Application and Settings

```mermaid
graph TD
    AppObj["Application Object Created<br/>[main.cpp:189]"]
    AppObj --> MetaReg["Register Qt Meta Types<br/>uint64_t, Timestamp, etc.<br/>[main.cpp:280-283]"]
    
    MetaReg --> GS["GlobalSettings Initialization<br/>[main.cpp:286]"]
    GS --> AddHandler["settings.add_change_handler(&a)<br/>[main.cpp:287]"]
    AddHandler --> SaveDefaults["settings.save_internal_defaults()<br/>[main.cpp:288]"]
    SaveDefaults --> SetDefaults["settings.set_defaults_where_needed()<br/>[main.cpp:289]"]
    SetDefaults --> ApplyLang["settings.apply_language()<br/>[main.cpp:290]"]
    ApplyLang --> ApplyTheme["settings.apply_theme()<br/>[main.cpp:291]"]
    
    ApplyTheme --> LogInit["pv::logging.init()<br/>[main.cpp:293]"]
```

**Sources:** [main.cpp:189](), [main.cpp:280-293](), [pv/application.cpp:61-68]()

The `Application` class (derived from `QApplication`) is instantiated at [main.cpp:189](). This establishes the Qt event loop and application metadata [pv/application.cpp:64-67]():
- Application version: `PV_VERSION_STRING`
- Application name: "PulseView"
- Organization name: "sigrok"
- Organization domain: "sigrok.org"

Before creating any UI elements, Qt meta-types are registered [main.cpp:280-283](). These include `uint64_t`, `pv::util::Timestamp`, `SharedPtrToSegment`, and `shared_ptr<pv::data::SignalBase>`, which are necessary for Qt's signal/slot mechanism to work with these types across thread boundaries.

The `GlobalSettings` object is then initialized [main.cpp:286](), which:
- Connects to the `Application` object as a change handler
- Saves internal defaults to ensure all required keys exist
- Sets any missing values to defaults
- Applies the user's language preference
- Applies the user's theme preference

Finally, the logging subsystem is initialized via `pv::logging.init()` [main.cpp:293]().

### Phase 3: Library Context Creation

```mermaid
graph TD
    LogInit["Logging Initialized"]
    
    LogInit --> SrCtx["sigrok::Context::create()<br/>[main.cpp:296]"]
    SrCtx --> SetSrCtx["Session::sr_context = context<br/>[main.cpp:297]"]
    
    SetSrCtx --> StackCheck{"ENABLE_STACKTRACE?"}
    StackCheck -->|Yes| StackSetup["Setup Signal Handlers<br/>SIGSEGV, SIGABRT<br/>[main.cpp:305-306]"]
    StackSetup --> StackExist{"Stacktrace<br/>file exists?"}
    StackExist -->|Yes| StackProc["process_stacktrace()<br/>[main.cpp:309]"]
    StackExist -->|No| AndroidRes
    StackCheck -->|No| AndroidRes
    StackProc --> AndroidRes
    
    AndroidRes{"Android?"}
    AndroidRes -->|Yes| SetResReader["context->set_resource_reader(&asset_reader)<br/>[main.cpp:313]"]
    SetResReader --> SrdInit
    AndroidRes -->|No| SrdInit
    
    SrdInit{"ENABLE_DECODE?"}
    SrdInit -->|Yes| SrdInitCall["srd_init(nullptr)<br/>[main.cpp:319]"]
    SrdInitCall --> SrdLoadCheck{"Init<br/>successful?"}
    SrdLoadCheck -->|Yes| SrdLoad["srd_decoder_load_all()<br/>[main.cpp:325]"]
    SrdLoad --> DevMgr
    SrdLoadCheck -->|No| Error["Error: libsigrokdecode init failed"]
    SrdInit -->|No| DevMgr["DeviceManager(context, driver, do_scan)<br/>[main.cpp:333]"]
```

**Sources:** [main.cpp:295-333]()

The libsigrok context is created via `sigrok::Context::create()` [main.cpp:296](). This context object provides access to hardware drivers, input/output formats, and other sigrok capabilities. A static pointer to this context is stored in `Session::sr_context` [main.cpp:297]() to make it globally accessible.

If stacktrace support is enabled (`ENABLE_STACKTRACE`), signal handlers are registered for `SIGSEGV` and `SIGABRT` [main.cpp:305-306](). If a previous crash left a stacktrace file, it is processed and displayed to the user [main.cpp:308-309]().

On Android, a custom resource reader is configured to allow libsigrok to access assets from the APK [main.cpp:313]().

If protocol decoding is enabled (`ENABLE_DECODE`), libsigrokdecode is initialized via `srd_init()` [main.cpp:319](). If initialization succeeds, all available protocol decoders are loaded with `srd_decoder_load_all()` [main.cpp:325]().

### Phase 4: Device Manager and Main Window

```mermaid
graph TD
    DevMgr["DeviceManager Created<br/>[main.cpp:333]"]
    
    DevMgr --> VerCheck{"show_version<br/>flag set?"}
    VerCheck -->|Yes| CollVer["a.collect_version_info(device_manager)<br/>[main.cpp:335]"]
    CollVer --> PrintVer["a.print_version_info()<br/>[main.cpp:337]"]
    PrintVer --> End["Exit Application"]
    
    VerCheck -->|No| CollVerAlt["a.collect_version_info(device_manager)<br/>[main.cpp:335]"]
    CollVerAlt --> CreateWin["MainWindow w(device_manager)<br/>[main.cpp:340]"]
    CreateWin --> ShowWin["w.show()<br/>[main.cpp:341]"]
    
    ShowWin --> RestCheck{"restore_sessions<br/>flag?"}
    RestCheck -->|Yes| RestSess["w.restore_sessions()<br/>[main.cpp:344]"]
    RestSess --> FileCheck
    RestCheck -->|No| FileCheck
    
    FileCheck{"open_files<br/>empty?"}
    FileCheck -->|Yes| DefSess["w.add_default_session()<br/>[main.cpp:347]"]
    FileCheck -->|No| AddSess["w.add_session_with_file()<br/>for each file<br/>[main.cpp:349-350]"]
    
    DefSess --> SigSetup
    AddSess --> SigSetup{"ENABLE_SIGNALS?"}
    SigSetup -->|Yes| PrepSig["SignalHandler::prepare_signals()<br/>[main.cpp:353]"]
    PrepSig --> SigCheck{"Prep<br/>successful?"}
    SigCheck -->|Yes| ConnSig["Connect int_received, term_received<br/>usr1_received signals<br/>[main.cpp:354-357]"]
    ConnSig --> Exec
    SigCheck -->|No| WarnSig["qWarning()<br/>[main.cpp:359]"]
    WarnSig --> Exec
    SigSetup -->|No| Exec["a.exec()<br/>Run Qt Event Loop<br/>[main.cpp:363]"]
```

**Sources:** [main.cpp:333-363](), [pv/mainwindow.cpp:72-84]()

The `DeviceManager` is constructed [main.cpp:333](), passing the libsigrok context, an optional driver specification from command-line arguments, and a flag indicating whether to scan for devices. The `DeviceManager` constructor performs hardware discovery if scanning is enabled.

Version information is collected from all libraries and components [main.cpp:335](). If the `--version` flag was specified, this information is printed to stdout [main.cpp:337]() and the application exits. Otherwise, the `MainWindow` is created and displayed [main.cpp:340-341]().

The `MainWindow` constructor [pv/mainwindow.cpp:72-84]() performs the following:
1. Stores a reference to the `DeviceManager`
2. Initializes the session selector (tab widget)
3. Loads UI icons (red, green, grey status indicators)
4. Calls `setup_ui()` to construct the main window layout
5. Calls `restore_ui_settings()` to restore window geometry
6. Connects the `session_error_raised` signal

After the window is shown, the application either:
- Restores previously saved sessions if `restore_sessions` is true [main.cpp:344]()
- Opens files specified on the command line [main.cpp:349-350]()
- Creates a default session with auto-detected hardware [main.cpp:347]()

If UNIX signal handling is enabled (`ENABLE_SIGNALS`), signal handlers are prepared for graceful shutdown [main.cpp:353-359]().

Finally, `a.exec()` is called [main.cpp:363]() to enter the Qt event loop. The application now responds to user input and processes events until the user exits.

## Key Classes and Components

### Application Class

```mermaid
classDiagram
    class Application {
        +Application(argc, argv)
        +get_languages() QStringList
        +switch_language(language)
        +on_setting_changed(key, value)
        +collect_version_info(device_manager)
        +print_version_info()
        -app_translator_ QTranslator
        -qt_translator_ QTranslator
        -qtbase_translator_ QTranslator
        -version_info_ vector
        -fw_path_list_ vector
        -pd_path_list_ vector
    }
    
    class QApplication {
        <<Qt Framework>>
    }
    
    class GlobalSettingsInterface {
        <<interface>>
        +on_setting_changed(key, value)
    }
    
    Application --|> QApplication
    Application ..|> GlobalSettingsInterface
```

**Sources:** [pv/application.hpp:38-76](), [pv/application.cpp:61-68]()

The `Application` class extends `QApplication` and implements `GlobalSettingsInterface` to receive notifications when global settings change. It manages:
- Application metadata (name, version, organization)
- Language translations via `QTranslator` objects
- Version information collection from all libraries
- Exception handling for the entire application [pv/application.cpp:322-336]()

### MainWindow Construction

```mermaid
graph LR
    MW["MainWindow(device_manager)"]
    MW --> Store["Store device_manager reference<br/>[mainwindow.cpp:74]"]
    Store --> InitSel["Initialize session_selector_<br/>QTabWidget<br/>[mainwindow.cpp:75]"]
    InitSel --> LoadIcons["Load Status Icons<br/>red, green, grey<br/>[mainwindow.cpp:76-78]"]
    LoadIcons --> SetupUI["setup_ui()<br/>[mainwindow.cpp:80]"]
    SetupUI --> RestoreUI["restore_ui_settings()<br/>[mainwindow.cpp:81]"]
    RestoreUI --> ConnSig["Connect session_error_raised<br/>[mainwindow.cpp:82-83]"]
```

**Sources:** [pv/mainwindow.cpp:72-84]()

The `MainWindow` constructor is minimal, deferring most work to `setup_ui()` [pv/mainwindow.cpp:491-580](). The `setup_ui()` method:
1. Creates the central widget (session selector tab widget)
2. Sets the window icon
3. Creates keyboard shortcuts for common actions
4. Constructs toolbar buttons (new session, run/stop, settings)
5. Creates separators and layout
6. Configures the tab widget with closable tabs and corner widgets
7. Connects all signals and slots

### GlobalSettings Initialization

The `GlobalSettings` object is a singleton that wraps Qt's `QSettings` and provides change notification. During initialization [main.cpp:287-291]():

| Method | Purpose |
|--------|---------|
| `add_change_handler(&a)` | Registers the Application object to receive setting change notifications |
| `save_internal_defaults()` | Writes default values for all built-in settings to ensure they exist |
| `set_defaults_where_needed()` | Checks for missing settings and sets them to defaults |
| `apply_language()` | Loads and applies the user's language preference |
| `apply_theme()` | Applies the user's theme (light/dark mode) |

**Sources:** [main.cpp:286-291](), [pv/globalsettings.cpp]()

### DeviceManager Initialization

```mermaid
graph TD
    DM["DeviceManager(context, driver, do_scan)"]
    DM --> StoreCtx["Store sigrok context reference"]
    StoreCtx --> DriverSpec{"driver<br/>specified?"}
    DriverSpec -->|Yes| ParseDriver["Parse driver specification<br/>Extract driver name and options"]
    ParseDriver --> FindDriver["Find driver in context"]
    FindDriver --> CreateDev["Create user_spec_device"]
    CreateDev --> ScanCheck
    DriverSpec -->|No| ScanCheck{"do_scan<br/>true?"}
    
    ScanCheck -->|Yes| ScanAll["Scan all available drivers<br/>Discover hardware devices"]
    ScanAll --> StoreDevs["Store discovered devices"]
    StoreDevs --> Done["DeviceManager Ready"]
    ScanCheck -->|No| Done
```

**Sources:** [pv/devicemanager.cpp](), [main.cpp:333]()

The `DeviceManager` constructor accepts:
- `context`: The libsigrok context containing available drivers
- `driver`: Optional driver specification string (e.g., "demo:samplerate=1000000")
- `do_scan`: Boolean flag controlling whether to scan for hardware

If a driver specification is provided, it's parsed and used to create a `user_spec_device` without scanning. Otherwise, if `do_scan` is true, all available drivers are scanned for compatible hardware.

## Command-Line Arguments

The application accepts several command-line options that affect initialization:

| Option | Description | Effect |
|--------|-------------|--------|
| `-V`, `--version` | Show version information | Prints library versions and exits before creating UI |
| `-l`, `--loglevel` | Set log level (0-5) | Configures libsigrok and libsigrokdecode verbosity |
| `-d`, `--driver` | Specify device driver | Pre-selects a hardware driver (e.g., "demo" or "fx2lafw") |
| `-D`, `--dont-scan` | Don't auto-scan devices | Skips hardware discovery, only uses `-d` specified device |
| `-i`, `--input-file` | Load file(s) | Opens specified files at startup |
| `-s`, `--settings` | Load session setup | Restores session configuration from file |
| `-I`, `--input-format` | Input format | Specifies format for `-i` files (e.g., "csv") |
| `-c`, `--clean` | Don't restore sessions | Starts fresh, ignoring saved session state |

**Sources:** [main.cpp:198-273]()

## Initialization Dependencies

The following diagram illustrates critical initialization dependencies:

```mermaid
graph TD
    Main["main()"]
    
    Main --> Gst["GStreamer Init<br/>(optional)"]
    Gst --> App["Application Object"]
    Main --> App
    
    App --> MetaTypes["Qt Meta Type<br/>Registration"]
    MetaTypes --> GS["GlobalSettings"]
    GS --> Lang["Language & Theme<br/>Application"]
    Lang --> Log["Logging Init"]
    
    Log --> SrCtx["libsigrok Context"]
    SrCtx --> SessCtx["Session::sr_context<br/>static pointer"]
    
    SrCtx --> SrdInit["libsigrokdecode Init<br/>(optional)"]
    SrdInit --> LoadDec["Load Decoders"]
    
    SessCtx --> DM["DeviceManager"]
    LoadDec --> DM
    
    DM --> MW["MainWindow"]
    MW --> Sessions["Session Creation/<br/>Restoration"]
    Sessions --> EventLoop["Qt Event Loop<br/>a.exec()"]
```

**Sources:** [main.cpp:171-378]()

Key observations:
1. GStreamer must be initialized before Qt if flow support is enabled
2. Qt meta-types must be registered before any cross-thread signal/slot connections
3. GlobalSettings must be initialized before logging (which may read log-related settings)
4. The libsigrok context must exist before DeviceManager
5. If decoding is enabled, decoders must be loaded before sessions can use them
6. The MainWindow must exist before sessions can be created or restored

## Error Handling During Initialization

The initialization sequence includes several error checks:

```mermaid
graph TD
    Start["Initialization Start"]
    
    Start --> SrdCheck["libsigrokdecode init"]
    SrdCheck --> SrdOK{"srd_init()<br/>== SRD_OK?"}
    SrdOK -->|No| SrdErr["qDebug() error message<br/>break from do-while<br/>[main.cpp:320-322]"]
    SrdOK -->|Yes| LoadDec["srd_decoder_load_all()"]
    
    LoadDec --> TryCatch["try-catch block<br/>wraps main code"]
    TryCatch --> DevMgr["DeviceManager creation"]
    DevMgr --> MWCreate["MainWindow creation"]
    MWCreate --> RestoreSess["Session restoration"]
    
    RestoreSess --> StackOpt{"ENABLE_STACKTRACE?"}
    StackOpt -->|No| CatchBlock["catch(exception& e)"]
    CatchBlock --> PrintErr["qDebug() exception info<br/>[main.cpp:368]"]
    StackOpt -->|Yes| Rethrow["Rethrow exception<br/>for stack trace<br/>[main.cpp:330]"]
    
    SrdErr --> Exit["Cleanup and Exit"]
    PrintErr --> Exit
    Rethrow --> SigHandler["Signal handler catches<br/>Dumps stack trace"]
```

**Sources:** [main.cpp:319-322](), [main.cpp:328-370](), [main.cpp:88-93]()

If `ENABLE_STACKTRACE` is defined, exceptions are re-thrown [main.cpp:330]() to trigger the signal handler, which dumps a stack trace using Boost.Stacktrace [main.cpp:88-93](). Otherwise, exceptions are caught and printed [main.cpp:367-369]() before the application exits.

The libsigrokdecode initialization is outside the try-catch block and uses a do-while(false) pattern for early exit on failure [main.cpp:315-377]().

## Platform-Specific Initialization

### Android

On Android platforms, additional initialization occurs:

```mermaid
graph LR
    AndroidDet["Android Platform<br/>Detected"]
    AndroidDet --> EnvInit["srau_init_environment()<br/>[main.cpp:192]"]
    EnvInit --> LogHand["AndroidLogHandler::install_callbacks()<br/>[main.cpp:193]"]
    LogHand --> AssetRead["Create AndroidAssetReader<br/>[main.cpp:194]"]
    AssetRead --> SetReader["context->set_resource_reader(&asset_reader)<br/>[main.cpp:313]"]
```

**Sources:** [main.cpp:191-195](), [main.cpp:313]()

The `AndroidAssetReader` allows libsigrok to read firmware and other resources from the Android APK file system.

### Windows

On Windows, static Qt plugins must be imported:

```cpp
#ifdef _WIN32
#include <QtPlugin>
#ifdef QT_STATIC
Q_IMPORT_PLUGIN(QWindowsIntegrationPlugin)
Q_IMPORT_PLUGIN(QSvgPlugin)
#endif
#endif
```

**Sources:** [main.cpp:71-77]()

These macros ensure the Windows integration and SVG plugins are linked statically when building with static Qt libraries.

## Post-Initialization State

Once initialization completes successfully and `a.exec()` returns control to `main()`:

1. libsigrokdecode is shut down via `srd_exit()` (if it was initialized) [main.cpp:374]()
2. The application return code is returned to the operating system [main.cpp:379]()

At this point:
- The `MainWindow` is visible and responsive
- At least one `Session` exists (either default, restored, or file-based)
- The `DeviceManager` has discovered available hardware (unless `-D` was specified)
- All protocol decoders are loaded and ready
- The Qt event loop is running and processing user interactions

**Sources:** [main.cpp:372-379]()

---

# Page: Architecture Overview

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

# Page: Layered Architecture

# Layered Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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

This document describes the layered architecture of PulseView, explaining how the application is organized into distinct layers with well-defined responsibilities. The layers separate concerns such as UI management, session coordination, data acquisition, data storage, and visualization. This separation enables modularity, maintainability, and the ability to support multiple views of the same data.

For information about the complete data flow pipeline from hardware to display, see [Data Flow Pipeline](#3.2). For details on specific components within each layer, see [Core Components](#4), [Data Layer](#5), and [Visualization System](#7).

---

## Architectural Overview

PulseView is organized into five primary layers that communicate through well-defined interfaces:

| Layer | Primary Responsibility | Key Components |
|-------|----------------------|----------------|
| **Application Layer** | Application lifecycle, window management, global coordination | `MainWindow`, `Application`, `GlobalSettings` |
| **Session Layer** | Data acquisition coordination, device management, signal orchestration | `Session`, `DeviceManager`, `MainBar` |
| **Data Layer** | Signal data storage, processing, and organization | `SignalBase`, `Logic`, `Analog`, `Segment` classes |
| **View Layer** | Data visualization and user interaction | `ViewBase`, `View`, `DecodeTrace`, `Signal` rendering |
| **Device Layer** | Hardware abstraction and communication | `Device`, `HardwareDevice`, libsigrokcxx wrapper |

Each layer depends only on layers below it, ensuring clean separation of concerns and preventing circular dependencies.

**Sources:** [pv/mainwindow.cpp](), [pv/session.cpp](), [pv/views/viewbase.cpp](), [pv/views/trace/view.cpp]()

---

## Layer Structure and Communication

```mermaid
graph TB
    subgraph "Application Layer"
        MW["MainWindow"]
        GS["GlobalSettings"]
    end
    
    subgraph "Session Layer"
        SESS["Session"]
        DM["DeviceManager"]
        MB["MainBar"]
    end
    
    subgraph "View Layer"
        VB["ViewBase (abstract)"]
        TV["View (TraceView)"]
        DVB["DecoderBinaryView"]
        TDV["TabularDecoderView"]
    end
    
    subgraph "Data Layer"
        SB["SignalBase"]
        SD["SignalData (Logic/Analog)"]
        SEG["Segment (Logic/Analog)"]
    end
    
    subgraph "Device Layer"
        DEV["Device"]
        HW["HardwareDevice"]
        SIGROK["libsigrokcxx"]
    end
    
    MW -->|manages| SESS
    MW -->|creates/destroys| VB
    SESS -->|coordinates| DM
    SESS -->|owns| SB
    SESS -->|registers| VB
    MB -->|controls| SESS
    VB -->|observes| SESS
    TV -.inherits.-> VB
    DVB -.inherits.-> VB
    TDV -.inherits.-> VB
    TV -->|renders| SB
    SB -->|contains| SD
    SD -->|stores| SEG
    SESS -->|acquires from| DEV
    DM -->|discovers| DEV
    DEV -->|wraps| SIGROK
    HW -.inherits.-> DEV
```

**Sources:** [pv/mainwindow.cpp:72-84](), [pv/session.cpp:120-131](), [pv/views/viewbase.cpp:46-65]()

---

## Application Layer

The **Application Layer** sits at the top of the architecture and is responsible for application-wide concerns such as window management, session lifecycle, and global settings.

### Key Components

**`MainWindow`** [pv/mainwindow.cpp:67-181]()  
The central orchestrator that:
- Manages the tab-based interface where each tab contains a `Session`
- Creates and destroys `Session` instances via `add_session()` and `remove_session()`
- Creates and manages multiple views for each session via `add_view()`
- Handles global keyboard shortcuts and application-level UI events
- Coordinates save/restore of application state

```mermaid
graph LR
    MW["MainWindow"] --> TABS["QTabWidget<br/>session_selector_"]
    MW --> SESSIONS["list&lt;shared_ptr&lt;Session&gt;&gt;<br/>sessions_"]
    MW --> VIEWS["map&lt;QDockWidget*, ViewBase&gt;<br/>view_docks_"]
    MW --> WINDOWS["map&lt;Session*, QMainWindow*&gt;<br/>session_windows_"]
    
    TABS --> SW1["Session Window 1"]
    TABS --> SW2["Session Window 2"]
    SW1 --> V1["View Dock 1"]
    SW1 --> V2["View Dock 2"]
```

**`GlobalSettings`** [referenced in pv/globalsettings.hpp]()  
Manages application-wide settings that persist across sessions, such as:
- Theme and language preferences
- Default colors and trace heights
- View behavior settings (sticky scrolling, colored backgrounds)

### Communication Patterns

The Application Layer communicates with the Session Layer through:
- **Direct method calls**: `MainWindow::add_session()` creates `Session` objects
- **Qt signals**: Sessions emit `name_changed()`, `device_changed()`, `capture_state_changed()` which MainWindow observes
- **Weak ownership**: MainWindow owns Session objects via `shared_ptr` but views can also reference them

**Sources:** [pv/mainwindow.cpp:72-96](), [pv/mainwindow.hpp:67-180](), [pv/mainwindow.cpp:334-365]()

---

## Session Layer

The **Session Layer** is the core coordination layer that manages data acquisition, signal processing, and acts as the mediator between devices, data, and views.

### Key Components

**`Session`** [pv/session.cpp:120-144]()  
The central coordinator that:
- Owns the `Device` instance and manages hardware interaction
- Maintains the collection of `SignalBase` objects (channels, decoders, math signals)
- Coordinates data acquisition through a dedicated sampling thread
- Registers and notifies multiple `ViewBase` instances of data changes
- Manages capture state transitions (Stopped, AwaitingTrigger, Running)

Key data members:
```cpp
// From session.hpp:279-320
DeviceManager &device_manager_;
shared_ptr<devices::Device> device_;
vector<shared_ptr<views::ViewBase>> views_;
shared_ptr<views::ViewBase> main_view_;
vector<shared_ptr<data::SignalBase>> signalbases_;
shared_ptr<data::Logic> logic_data_;
```

**`DeviceManager`** [pv/devicemanager.hpp]()  
Abstracts hardware discovery and connection:
- Discovers available devices through libsigrok drivers
- Maintains list of available hardware devices
- Provides device lookup and connection management

**`MainBar`** [pv/toolbars/mainbar.cpp:88-296]()  
The toolbar that provides user controls for:
- Device selection via `device_selector_`
- Sample rate and count configuration
- Start/stop capture controls
- File operations (open, save, import/export)

### Coordination Flow

```mermaid
graph TB
    USER["User Action"] --> MB["MainBar"]
    MB -->|start_capture| SESS["Session"]
    SESS -->|sample_thread_proc| THR["Sampling Thread"]
    THR -->|data_feed_in| SESS
    SESS -->|feed_in_logic/analog| SB["SignalBase"]
    SB -->|samples_added signal| VIEW["ViewBase instances"]
    SESS -->|signals_changed| VIEW
    SESS -->|capture_state_changed| MB
    SESS -->|capture_state_changed| VIEW
```

### Session Lifecycle

1. **Creation**: `MainWindow::add_session()` constructs a new `Session` [pv/mainwindow.cpp:334-365]()
2. **Device Setup**: `Session::set_device()` configures the hardware [pv/session.cpp:563-632]()
3. **Signal Creation**: `update_signals()` creates `SignalBase` for each channel [pv/session.cpp:1079-1196]()
4. **View Registration**: `register_view()` connects views to data [pv/session.cpp:854-891]()
5. **Acquisition**: `start_capture()` spawns sampling thread [pv/session.cpp:800-842]()
6. **Data Flow**: `data_feed_in()` routes packets to signals [pv/session.cpp:1267-1354]()

**Sources:** [pv/session.cpp:120-144](), [pv/session.cpp:800-852](), [pv/toolbars/mainbar.cpp:88-296]()

---

## Data Layer

The **Data Layer** is responsible for storing, organizing, and processing signal data acquired from devices. It provides an abstraction over different signal types and enables efficient data access for visualization.

### Key Components

**`SignalBase`** [referenced from pv/data/signalbase.hpp]()  
Abstract representation of a signal channel:
- Wraps a sigrok `Channel` (logic or analog)
- Contains reference to `SignalData` (logic or analog data container)
- Supports signal processing (analog-to-logic conversion, math operations)
- Emits signals when data changes to notify views

**`SignalData` Hierarchy**  
Abstract base class with concrete implementations:
- **`Logic`**: Stores digital signal data, shared by all logic channels
- **`Analog`**: Stores analog waveform data, one per analog channel

**`Segment` Hierarchy**  
Chunk-based storage for sample data:
- **`LogicSegment`**: Digital samples with mip-map optimization for zoom [pv/data/logicsegment.hpp]()
- **`AnalogSegment`**: Analog samples with envelope optimization [pv/data/analogsegment.hpp]()

### Data Storage Architecture

```mermaid
graph TB
    subgraph "Session owns SignalBases"
        SESS["Session<br/>signalbases_"]
    end
    
    subgraph "SignalBase Types"
        SB1["SignalBase<br/>(Logic Channel)"]
        SB2["SignalBase<br/>(Analog Channel)"]
        SB3["DecodeSignal<br/>(Protocol Decoder)"]
        SB4["MathSignal<br/>(Math Channel)"]
    end
    
    subgraph "SignalData Containers"
        LD["Logic<br/>shared by all logic"]
        AD1["Analog<br/>channel 1"]
        AD2["Analog<br/>channel 2"]
    end
    
    subgraph "Segment Storage"
        LS["LogicSegment<br/>with mip_map_[10]"]
        AS1["AnalogSegment<br/>with envelope_levels_"]
        AS2["AnalogSegment"]
    end
    
    SESS --> SB1
    SESS --> SB2
    SESS --> SB3
    SESS --> SB4
    SB1 -->|data_| LD
    SB2 -->|data_| AD1
    SB3 -->|data_| AD2
    LD -->|segments_| LS
    AD1 -->|segments_| AS1
    AD2 -->|segments_| AS2
```

### Data Flow During Acquisition

From [pv/session.cpp:1267-1354]():

1. **Hardware generates packet**: Device produces `sigrok::Packet`
2. **Session receives**: `data_feed_in()` is called in sampling thread
3. **Packet routing**: 
   - `feed_in_logic()` -> `LogicSegment::append_payload()` [session.cpp:1425-1464]()
   - `feed_in_analog()` -> `AnalogSegment::append_interleaved_samples()` [session.cpp:1467-1527]()
4. **Signal emission**: `SignalBase` emits `samples_added()` signal
5. **View notification**: Views receive signal and schedule update

**Sources:** [pv/session.cpp:1079-1196](), [pv/session.cpp:1267-1354](), [pv/session.cpp:1425-1527]()

---

## View Layer

The **View Layer** transforms data into visual representations and handles user interaction. PulseView supports multiple view types that can operate simultaneously on the same session data.

### Key Components

**`ViewBase`** [pv/views/viewbase.cpp:46-65]()  
Abstract base class for all views:
- Connects to `Session` for data notifications
- Maintains list of visible `SignalBase` objects
- Provides interface for `save_settings()` and `restore_settings()`
- Implements delayed update mechanism to throttle redraws (25 Hz max)

**Concrete View Types:**

| View Type | Class | Purpose |
|-----------|-------|---------|
| Trace View | `View` | Main oscilloscope-style waveform display |
| Decoder Binary | `decoder_binary::View` | Binary protocol decoder output |
| Tabular Decoder | `tabular_decoder::View` | Table view of decoded annotations |

**`View` (Trace View)** [pv/views/trace/view.cpp:127-266]()  
The primary visualization component with complex layout:

```mermaid
graph TB
    V["View<br/>(QWidget)"]
    V --> SPLIT["QSplitter<br/>splitter_"]
    SPLIT --> HDR["Header<br/>header_<br/>(signal names)"]
    SPLIT --> TRACE["Trace Container"]
    TRACE --> RULER["Ruler<br/>ruler_<br/>(time scale)"]
    TRACE --> SCROLL["CustomScrollArea<br/>scrollarea_"]
    SCROLL --> VP["Viewport<br/>viewport_<br/>(signal canvas)"]
    VP --> SIG1["LogicSignal"]
    VP --> SIG2["AnalogSignal"]
    VP --> SIG3["DecodeTrace"]
```

### View-Session Communication

Views observe sessions through Qt signals:

```cpp
// From viewbase.cpp:54-62
connect(&session_, SIGNAL(signals_changed()),
    this, SLOT(signals_changed()));
connect(&session_, SIGNAL(capture_state_changed(int)),
    this, SLOT(capture_state_updated(int)));
connect(&session_, SIGNAL(new_segment(int)),
    this, SLOT(on_new_segment(int)));
```

And signalbases notify views of data changes:

```cpp
// From viewbase.cpp:108-111
connect(signalbase.get(), SIGNAL(samples_added(uint64_t, uint64_t, uint64_t)),
    this, SLOT(on_samples_added(uint64_t, uint64_t, uint64_t)));
```

### View Lifecycle

1. **Creation**: `MainWindow::add_view()` constructs view instance [pv/mainwindow.cpp:134-236]()
2. **Registration**: `Session::register_view()` connects view to session [pv/session.cpp:854-891]()
3. **Signal Assignment**: `add_signalbase()` adds channels to view [pv/views/trace/view.cpp:354-394]()
4. **Update Loop**: 
   - Data arrives -> `on_samples_added()` [viewbase.cpp:191-202]()
   - Timer triggers -> `perform_delayed_view_update()` (throttled)
   - View redraws viewport
5. **Cleanup**: `Session::deregister_view()` disconnects [pv/session.cpp:893-905]()

**Sources:** [pv/views/viewbase.cpp:46-65](), [pv/views/trace/view.cpp:127-266](), [pv/mainwindow.cpp:134-236]()

---

## Device Layer

The **Device Layer** provides hardware abstraction, isolating the upper layers from the specifics of device communication through libsigrok.

### Key Components

**Device Hierarchy:**

```mermaid
graph TB
    DEV["Device<br/>(abstract base)"]
    DEV --> HW["HardwareDevice<br/>(physical devices)"]
    DEV --> INP["InputFile<br/>(recorded files)"]
    DEV --> SESS["SessionFile<br/>(.sr files)"]
    
    HW --> SIGROK["sigrok::Device<br/>(libsigrokcxx)"]
    INP --> INFMT["sigrok::InputFormat"]
    SESS --> SRFILE["sigrok::Session::load"]
```

**Device Management Flow:**

```mermaid
sequenceDiagram
    participant App as Application
    participant DM as DeviceManager
    participant Dev as Device
    participant SR as libsigrok
    
    App->>DM: Initialize
    DM->>SR: enumerate drivers
    SR-->>DM: available devices
    DM->>DM: Store device list
    
    App->>DM: User selects device
    DM->>Dev: open()
    Dev->>SR: sr_dev_open()
    SR-->>Dev: device handle
    
    App->>Dev: start acquisition
    Dev->>SR: sr_session_start()
    SR->>Dev: data_feed_in callback
    Dev->>App: Session::data_feed_in()
```

### Device Abstraction Benefits

The Device layer abstraction provides:

1. **Unified Interface**: File and hardware devices use same API
2. **Driver Independence**: Upper layers don't depend on libsigrok details
3. **Test Support**: Mock devices can be injected for testing
4. **Format Support**: Different file formats (srzip, wav, vcd) handled uniformly

**Sources:** [pv/devices/hardwaredevice.hpp](), [pv/devicemanager.cpp](), [pv/session.cpp:563-632]()

---

## Layer Interaction Patterns

### Data Acquisition Flow (Complete Path)

```mermaid
sequenceDiagram
    participant HW as Hardware Device
    participant Dev as Device Layer
    participant Sess as Session Layer
    participant Data as Data Layer
    participant View as View Layer
    
    HW->>Dev: USB packet
    Dev->>Sess: data_feed_in(packet)
    Sess->>Sess: feed_in_logic(logic)
    Sess->>Data: LogicSegment::append_payload()
    Data->>Data: Store in chunks
    Data->>Sess: samples stored
    Sess->>View: samples_added signal
    View->>View: delayed_view_updater.start()
    View->>View: perform_delayed_view_update()
    View->>Data: Segment::get_samples()
    Data-->>View: sample data
    View->>View: repaint viewport
```

### View Creation Flow

```mermaid
sequenceDiagram
    participant User
    participant MW as MainWindow
    participant Sess as Session
    participant View as View
    participant SB as SignalBase
    
    User->>MW: Click "New View"
    MW->>MW: add_view(ViewTypeTrace)
    MW->>View: new View(session)
    MW->>Sess: register_view(view)
    Sess->>Sess: views_.push_back(view)
    Sess->>View: add_signalbase() for each signal
    View->>SB: connect samples_added signal
    View->>View: Initial render
```

### Settings Persistence Flow

```mermaid
sequenceDiagram
    participant User
    participant MW as MainWindow
    participant Sess as Session
    participant View as View
    participant QS as QSettings
    
    User->>MW: Close application
    MW->>MW: closeEvent()
    MW->>MW: save_sessions()
    MW->>Sess: save_settings(settings)
    Sess->>Sess: save_setup(settings)
    Sess->>View: save_settings(settings)
    View->>QS: setValue("scale", scale_)
    View->>QS: setValue("offset", offset_)
    QS->>QS: Write to disk
```

**Sources:** [pv/session.cpp:1267-1354](), [pv/mainwindow.cpp:134-236](), [pv/mainwindow.cpp:450-489]()

---

## Layer Independence and Benefits

### Separation of Concerns

Each layer has a clearly defined responsibility:

| Layer | Can Access | Cannot Access | Reason |
|-------|-----------|---------------|---------|
| Application | Session, Views | Data, Device internals | Orchestrates high-level flow |
| Session | Data, Device | View internals | Coordinates acquisition |
| Data | Nothing below | Session, Views | Pure data storage |
| View | Session, Data | Device | Display only |
| Device | libsigrok | Upper layers | Hardware abstraction |

### Architectural Benefits

1. **Multiple Views**: Same session data can have multiple simultaneous views (trace, tabular, binary)
2. **View Independence**: Views can be added/removed without affecting data acquisition
3. **Device Abstraction**: File playback and live acquisition use same code path
4. **Testability**: Each layer can be tested independently with mocks
5. **Extensibility**: New view types can be added by subclassing `ViewBase`

### Communication Mechanisms

The layers communicate through:

1. **Direct Method Calls**: Synchronous, for immediate operations (e.g., `Session::start_capture()`)
2. **Qt Signals/Slots**: Asynchronous, for event notification (e.g., `samples_added()`)
3. **Shared Pointers**: For ownership transfer (e.g., `shared_ptr<Session>`)
4. **Weak References**: For observation without ownership

**Sources:** [pv/mainwindow.cpp:72-84](), [pv/session.cpp:120-144](), [pv/views/viewbase.cpp:46-65](), [pv/views/trace/view.cpp:127-266]()

---

# Page: Data Flow Pipeline

# Data Flow Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pv/data/analog.cpp](pv/data/analog.cpp)
- [pv/data/analog.hpp](pv/data/analog.hpp)
- [pv/data/analogsegment.cpp](pv/data/analogsegment.cpp)
- [pv/data/analogsegment.hpp](pv/data/analogsegment.hpp)
- [pv/data/logic.cpp](pv/data/logic.cpp)
- [pv/data/logic.hpp](pv/data/logic.hpp)
- [pv/data/logicsegment.cpp](pv/data/logicsegment.cpp)
- [pv/data/logicsegment.hpp](pv/data/logicsegment.hpp)
- [pv/data/segment.cpp](pv/data/segment.cpp)
- [pv/data/segment.hpp](pv/data/segment.hpp)
- [pv/data/signaldata.hpp](pv/data/signaldata.hpp)
- [pv/mainwindow.cpp](pv/mainwindow.cpp)
- [pv/mainwindow.hpp](pv/mainwindow.hpp)
- [pv/session.cpp](pv/session.cpp)
- [pv/session.hpp](pv/session.hpp)
- [pv/storesession.cpp](pv/storesession.cpp)
- [pv/toolbars/mainbar.cpp](pv/toolbars/mainbar.cpp)
- [pv/toolbars/mainbar.hpp](pv/toolbars/mainbar.hpp)

</details>



This page describes how data flows through PulseView from hardware acquisition to screen display and file storage. It covers the complete pipeline from device sampling through storage optimization to rendering, focusing on the infrastructure and coordination mechanisms rather than specific signal types or visualization details.

For information about the data model structure and signal types, see [Signal Data Model](#5.1). For details on mip-maps and envelopes, see [Data Storage and Segments](#5.2). For visualization specifics, see [Signal Rendering](#7.2).

## Overview

The data flow pipeline consists of five major stages that transform raw hardware samples into rendered traces on screen:

```mermaid
graph LR
    HW["Hardware Device"] --> ACQ["Acquisition Stage<br/>Session::data_feed_in()"]
    ACQ --> STORE["Storage Stage<br/>Segment Classes"]
    STORE --> PROC["Processing Stage<br/>Optional Transforms"]
    PROC --> VIS["Visualization Stage<br/>Signal Paint Methods"]
    VIS --> SCREEN["Screen Display"]
    STORE -.-> EXPORT["Export Stage<br/>StoreSession"]
    EXPORT -.-> FILE["File Output"]
```

**Pipeline Stages:**

| Stage | Primary Classes | Key Functions | Purpose |
|-------|----------------|---------------|---------|
| Acquisition | `Session`, `DeviceManager` | `sample_thread_proc()`, `data_feed_in()` | Receive samples from hardware |
| Storage | `LogicSegment`, `AnalogSegment` | `append_payload()`, `append_samples()` | Store samples in memory with optimization structures |
| Processing | `DecodeSignal`, `MathSignal` | `decode_proc()`, `generate_samples()` | Optional protocol decoding or computed signals |
| Visualization | `LogicSignal`, `AnalogSignal`, `DecodeTrace` | `paint_mid()`, `paint_trace()` | Render traces to viewport |
| Export | `StoreSession` | `store_proc()` | Save data to files |

Sources: [pv/session.cpp:800-852](), [pv/session.cpp:1270-1350](), [pv/storesession.cpp:59-212]()

## Data Acquisition Stage

### Hardware Connection and Sampling

The acquisition stage begins when `Session::start_capture()` spawns a dedicated sampling thread that runs `Session::sample_thread_proc()`. This thread manages the libsigrok session and receives data packets through the `data_feed_in()` callback.

```mermaid
graph TB
    START["User clicks Run"] --> START_CAP["Session::start_capture()"]
    START_CAP --> SPAWN["Create sampling_thread_<br/>std::thread"]
    SPAWN --> THREAD["Session::sample_thread_proc()"]
    THREAD --> SR_START["device_->start()"]
    SR_START --> SR_RUN["sr_session_run()"]
    
    subgraph "Callback Path"
        SR_RUN --> CALLBACK["datafeed callback"]
        CALLBACK --> FEED_IN["Session::data_feed_in()"]
    end
    
    FEED_IN --> PACKET_TYPE{"packet->type()"}
    PACKET_TYPE -->|"Header"| FEED_HDR["feed_in_header()"]
    PACKET_TYPE -->|"Meta"| FEED_META["feed_in_meta()"]
    PACKET_TYPE -->|"Logic"| FEED_LOGIC["feed_in_logic()"]
    PACKET_TYPE -->|"Analog"| FEED_ANALOG["feed_in_analog()"]
    PACKET_TYPE -->|"Trigger"| FEED_TRIG["feed_in_trigger()"]
    
    FEED_LOGIC --> APPEND_L["LogicSegment::append_payload()"]
    FEED_ANALOG --> APPEND_A["AnalogSegment::append_interleaved_samples()"]
```

**Key Callback Implementation:**

The `data_feed_in()` method [pv/session.cpp:1270-1350]() dispatches incoming data packets based on their type. It maintains current segment pointers (`cur_logic_segment_`, `cur_analog_segments_`) to efficiently route data to the appropriate storage structures.

Sources: [pv/session.cpp:800-852](), [pv/session.cpp:1270-1350](), [pv/session.hpp:230-252]()

### Data Packet Routing

```mermaid
graph LR
    PKT["sigrok::Packet"] --> LOGIC_Q{"Logic Data?"}
    PKT --> ANALOG_Q{"Analog Data?"}
    
    LOGIC_Q -->|Yes| CUR_LSEG["cur_logic_segment_<br/>shared_ptr"]
    ANALOG_Q -->|Yes| CUR_ASEG["cur_analog_segments_<br/>map per channel"]
    
    CUR_LSEG --> LOGIC_DATA["logic_data_<br/>shared_ptr<Logic>"]
    CUR_ASEG --> ANALOG_DATA["AnalogSegment per channel"]
    
    LOGIC_DATA --> ALL_SIG["signalbases_<br/>vector<SignalBase>"]
    ANALOG_DATA --> ALL_SIG
    
    ALL_SIG --> VIEWS["views_<br/>vector<ViewBase>"]
```

Sources: [pv/session.cpp:1270-1350](), [pv/session.hpp:303-309](), [pv/session.hpp:294-296]()

## Data Storage Stage

### Segment Memory Architecture

Sample data is stored in `Segment` subclasses (`LogicSegment`, `AnalogSegment`) which use a chunked memory allocation strategy. Each segment divides memory into chunks to avoid large contiguous allocations and enable efficient growth.

```mermaid
graph TB
    SEG["Segment<br/>Base Class"] --> CHUNKS["data_chunks_<br/>deque<uint8_t*>"]
    CHUNKS --> C0["Chunk 0<br/>MaxChunkSize bytes"]
    CHUNKS --> C1["Chunk 1"]
    CHUNKS --> CN["Chunk N"]
    
    SEG --> CUR["current_chunk_<br/>uint8_t*"]
    CUR --> C_USED["used_samples_"]
    CUR --> C_UNUSED["unused_samples_"]
    
    subgraph "Append Flow"
        APP["append_samples()"] --> CHECK{"Room in<br/>current_chunk_?"}
        CHECK -->|Yes| COPY["memcpy to chunk"]
        CHECK -->|No| NEW["Allocate new chunk"]
        NEW --> PUSH["Push to data_chunks_"]
        PUSH --> COPY
    end
```

**Memory Constants:**
- `Segment::MaxChunkSize`: 10 MiB per chunk [pv/data/segment.cpp:37]()
- Chunks are allocated on demand as data arrives
- Final chunk is resized to exact size when segment completes via `free_unused_memory()` [pv/data/segment.cpp:113-133]()

Sources: [pv/data/segment.cpp:37-68](), [pv/data/segment.cpp:113-133](), [pv/data/segment.cpp:156-212](), [pv/data/segment.hpp:104-106]()

### Logic Data Optimization: Mip-Maps

`LogicSegment` maintains a 10-level mip-map hierarchy for efficient edge rendering at different zoom levels. Each mip-map level contains downsampled edge data at 16× reduction from the previous level.

```mermaid
graph TB
    RAW["Raw Samples<br/>Level 0"] --> MM1["Mip Map Level 1<br/>16× reduction"]
    MM1 --> MM2["Level 2<br/>256× reduction"]
    MM2 --> MM3["Level 3<br/>4096× reduction"]
    MM3 --> DOTS["..."]
    DOTS --> MM9["Level 9<br/>16^9× reduction"]
    
    subgraph "MipMapLevel Structure"
        MML["MipMapLevel"] --> LEN["length<br/>uint64_t"]
        MML --> DATA_LEN["data_length<br/>uint64_t"]
        MML --> DATA_PTR["data<br/>void*"]
    end
    
    subgraph "Downsampling"
        APPEND["append_payload()"] --> BUILD["append_payload_to_mipmap()"]
        BUILD --> DS1["downsampleT<>()<br/>Level 0 → 1"]
        DS1 --> DS2["Level 1 → 2"]
        DS2 --> DSN["Continue until<br/>too few samples"]
    end
```

**Mip-Map Constants:**
- `MipMapScalePower`: 4 [pv/data/logicsegment.cpp:47]()
- `MipMapScaleFactor`: 16 [pv/data/logicsegment.cpp:48]()
- Each level stores XOR-accumulated transitions for edge detection

Sources: [pv/data/logicsegment.cpp:47-50](), [pv/data/logicsegment.cpp:84-198](), [pv/data/logicsegment.hpp:64-70](), [pv/data/logicsegment.hpp:143]()

### Analog Data Optimization: Envelopes

`AnalogSegment` maintains envelope data for efficient waveform rendering. Each envelope level stores min/max pairs at progressively lower sampling rates.

```mermaid
graph TB
    RAW_A["Raw Samples<br/>float values"] --> ENV0["Envelope Level 0<br/>EnvelopeSample pairs"]
    ENV0 --> ENV1["Level 1<br/>16× reduction"]
    ENV1 --> ENV2["Level 2<br/>256× reduction"]
    ENV2 --> DOTS_A["..."]
    DOTS_A --> ENV9["Level 9"]
    
    subgraph "EnvelopeSample"
        ES["EnvelopeSample"] --> ES_MIN["min: float"]
        ES --> ES_MAX["max: float"]
    end
    
    subgraph "Building Envelopes"
        APPEND_A["append_interleaved_samples()"] --> DEINT["Deinterleave samples"]
        DEINT --> APPEND_S["append_samples()"]
        APPEND_S --> BUILD_E["append_payload_to_envelope_levels()"]
        BUILD_E --> MIN_MAX["Compute min/max<br/>per block"]
        MIN_MAX --> SUBSAMPLE["Subsample to<br/>higher levels"]
    end
```

**Envelope Constants:**
- `EnvelopeScalePower`: 4 [pv/data/analogsegment.cpp:46]()
- `EnvelopeScaleFactor`: 16 [pv/data/analogsegment.cpp:47]()
- `EnvelopeDataUnit`: 64 KiB allocation unit [pv/data/analogsegment.cpp:49]()

Sources: [pv/data/analogsegment.cpp:46-59](), [pv/data/analogsegment.cpp:68-97](), [pv/data/analogsegment.cpp:171-267](), [pv/data/analogsegment.hpp:47-67]()

## Signal Data Organization

### Logic Signal Flow

Logic channels share a common `Logic` data container. All logic channels reference the same `LogicSegment` instances, with individual bits representing each channel.

```mermaid
graph TB
    DEV["Hardware Device<br/>8 logic channels"] --> FEED["feed_in_logic()"]
    FEED --> LD["logic_data_<br/>shared_ptr<Logic>"]
    LD --> LSEG["LogicSegment<br/>unit_size = 1 byte"]
    
    LSEG --> SB0["SignalBase 0<br/>Logic Channel"]
    LSEG --> SB1["SignalBase 1<br/>Logic Channel"]
    LSEG --> SB7["SignalBase 7<br/>Logic Channel"]
    
    subgraph "Logic Data Container"
        LDC["Logic"] --> NUM["num_channels_: 8"]
        LDC --> SEGS["segments_<br/>deque<LogicSegment>"]
    end
```

**Data Sharing:**
- All logic `SignalBase` objects share the same `Logic` data [pv/session.cpp:1116-1126]()
- Individual channels extract their bit from the packed samples
- `unit_size_` determines bytes per sample based on channel count

Sources: [pv/session.cpp:1108-1161](), [pv/data/logic.cpp:33-44](), [pv/data/logic.hpp:43-46]()

### Analog Signal Flow

Each analog channel has its own `Analog` data container and separate `AnalogSegment` instances.

```mermaid
graph TB
    DEV_A["Hardware Device<br/>2 analog channels"] --> FEED_A["feed_in_analog()"]
    FEED_A --> CH0_MAP["cur_analog_segments_<br/>map<Channel, AnalogSegment>"]
    
    CH0_MAP --> ASEG0["AnalogSegment 0"]
    CH0_MAP --> ASEG1["AnalogSegment 1"]
    
    ASEG0 --> AD0["Analog 0<br/>data container"]
    ASEG1 --> AD1["Analog 1<br/>data container"]
    
    AD0 --> SB_A0["SignalBase<br/>Analog Channel 0"]
    AD1 --> SB_A1["SignalBase<br/>Analog Channel 1"]
    
    subgraph "Per-Channel Storage"
        PCS["Each analog channel"] --> OWN_SEG["Own AnalogSegment"]
        OWN_SEG --> OWN_DATA["Own Analog data"]
    end
```

Sources: [pv/session.cpp:1396-1444](), [pv/session.hpp:306-307](), [pv/data/analog.cpp:33-47]()

## Data Export Stage

The `StoreSession` class handles exporting acquired data to files. It runs in a separate thread and iterates through segments to write data in the selected output format.

```mermaid
graph TB
    EXPORT["MainBar::export_file()"] --> CREATE["Create StoreSession"]
    CREATE --> START["StoreSession::start()"]
    
    START --> VALIDATE["Validate segments<br/>and sample range"]
    VALIDATE --> CREATE_OUT["output_format_->create_output()"]
    CREATE_OUT --> THREAD["Spawn store_proc()<br/>thread"]
    
    THREAD --> LOOP["For each block"]
    LOOP --> GET_L["LogicSegment::get_samples()"]
    LOOP --> GET_A["AnalogSegment::get_samples()"]
    GET_L --> CREATE_PKT["Create sigrok packet"]
    GET_A --> CREATE_PKT
    CREATE_PKT --> OUTPUT["output_->receive()"]
    OUTPUT --> WRITE["Write to file"]
    WRITE --> LOOP
    
    LOOP --> END_PKT["Create end packet"]
    END_PKT --> DONE["Export complete"]
```

**Export Process:**
- Data is read from segments in blocks of `StoreSession::BlockSize` (10 MiB) [pv/storesession.cpp:59]()
- Logic and analog data are interleaved per libsigrok requirements
- Progress is tracked via `units_stored_` and `unit_count_` atomics
- Output format (srzip, VCD, CSV, etc.) handles actual encoding

Sources: [pv/storesession.cpp:59-212](), [pv/storesession.cpp:225-324](), [pv/toolbars/mainbar.cpp:636-727]()

## Flow Control and Threading

### Thread Architecture

```mermaid
graph TB
    MAIN["Main GUI Thread"] --> UI["UI Updates<br/>Qt Event Loop"]
    
    MAIN --> START_T["Start Sampling"]
    START_T --> SAMP_T["Sampling Thread<br/>sample_thread_proc()"]
    SAMP_T --> SR_T["libsigrok session<br/>callback context"]
    SR_T --> FEED["data_feed_in()"]
    
    FEED --> APPEND["Append to Segments<br/>with mutex lock"]
    APPEND --> SIGNAL["Q_EMIT samples_added()"]
    SIGNAL --> QUEUE["Qt queued connection"]
    QUEUE --> MAIN
    
    MAIN --> DECODE_START["DecodeSignal start"]
    DECODE_START --> DECODE_T["Decode Thread<br/>decode_proc()"]
    
    MAIN --> CONVERT_START["A2L Conversion start"]  
    CONVERT_START --> CONVERT_T["Conversion Thread<br/>conversion_thread()"]
    
    MAIN --> EXPORT_START["Export start"]
    EXPORT_START --> EXPORT_T["Export Thread<br/>store_proc()"]
```

**Thread Coordination:**
- `sampling_mutex_` protects `capture_state_` [pv/session.hpp:291-292]()
- `data_mutex_` protects data structures during acquisition [pv/session.hpp:302]()
- `Segment::mutex_` protects individual segment data [pv/data/segment.hpp:103]()
- Qt signals/slots provide thread-safe communication to GUI

Sources: [pv/session.cpp:800-852](), [pv/session.hpp:291-292](), [pv/session.hpp:302](), [pv/data/segment.hpp:103]()

### Data Flow Signals

Key Qt signals that propagate data through the pipeline:

| Signal | Emitter | Purpose | Connected Slots |
|--------|---------|---------|-----------------|
| `samples_added()` | `Logic`, `Analog` | New data available | View update triggers |
| `segment_completed()` | `Segment` | Segment finalized | Data processing chains |
| `data_received()` | `Session` | General data notification | UI refresh |
| `capture_state_changed()` | `Session` | Acquisition state | UI state updates |

Sources: [pv/data/logic.hpp:68-72](), [pv/data/analog.hpp:68-74](), [pv/data/segment.hpp:87-88](), [pv/session.hpp:254-270]()

## Performance Optimizations

### Chunked Allocation Strategy

The chunked memory approach provides several benefits:
- **Avoids reallocation**: No need to copy data when growing
- **Reduces fragmentation**: 10 MiB chunks balance memory efficiency with allocation overhead
- **Enables streaming**: Data can be written while acquisition continues
- **Supports iteration**: `SegmentDataIterator` provides efficient sequential access

Sources: [pv/data/segment.cpp:37-68](), [pv/data/segment.cpp:258-296]()

### Mip-Map and Envelope Benefits

Pre-computed optimization structures enable fast rendering:
- **Mip-maps**: Allow edge extraction without scanning all samples at low zoom levels
- **Envelopes**: Provide min/max bounds for analog traces without full sample access
- **Level selection**: Automatically choose appropriate detail level based on screen resolution
- **Incremental updates**: Built progressively as data arrives

The `get_subsampled_edges()` method [pv/data/logicsegment.cpp:406-573]() implements fast-forward algorithm that:
1. Starts at minimum required mip-map level
2. Zooms out to higher levels when no changes detected
3. Zooms back in when transitions found
4. Returns to raw samples only when necessary

Sources: [pv/data/logicsegment.cpp:406-573](), [pv/data/analogsegment.cpp:136-158]()

---

# Page: Core Components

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

# Page: MainWindow and Session Management

# MainWindow and Session Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pv/mainwindow.cpp](pv/mainwindow.cpp)
- [pv/mainwindow.hpp](pv/mainwindow.hpp)
- [pv/session.cpp](pv/session.cpp)
- [pv/session.hpp](pv/session.hpp)
- [pv/storesession.cpp](pv/storesession.cpp)
- [pv/toolbars/mainbar.cpp](pv/toolbars/mainbar.cpp)
- [pv/toolbars/mainbar.hpp](pv/toolbars/mainbar.hpp)

</details>



## Purpose and Scope

This document describes the MainWindow and Session management subsystem in PulseView, which provides the top-level application window orchestration and coordinates multiple data acquisition sessions. The MainWindow class manages the tab-based interface where each tab contains a Session with its associated views and controls. For device hardware abstraction, see [Device Management](#4.2). For configuration persistence details, see [Settings System](#4.3).

**Sources:** [pv/mainwindow.hpp:1-185](), [pv/session.hpp:1-336]()

---

## Architecture Overview

The MainWindow acts as the top-level coordinator, managing multiple Session instances in a tabbed interface. Each Session represents an independent data acquisition context with its own device, signal data, and views. The MainBar toolbar provides per-session controls for device selection, capture configuration, and file operations.

### MainWindow-Session-View Hierarchy

```mermaid
graph TD
    MW["MainWindow<br/>(QMainWindow)"]
    DM["DeviceManager"]
    Tabs["session_selector_<br/>(QTabWidget)"]
    
    SW1["Session Window 1<br/>(QMainWindow)"]
    SW2["Session Window 2<br/>(QMainWindow)"]
    
    S1["Session 1"]
    S2["Session 2"]
    
    MB1["MainBar"]
    MB2["MainBar"]
    
    VD1["View Dock 1<br/>(QDockWidget)"]
    VD2["View Dock 2<br/>(QDockWidget)"]
    VD3["View Dock 3<br/>(QDockWidget)"]
    
    TV["TraceView"]
    DBV["DecoderBinaryView"]
    TDV["TabularDecoderView"]
    
    MW --> DM
    MW --> Tabs
    Tabs --> SW1
    Tabs --> SW2
    
    MW -- "sessions_" --> S1
    MW -- "sessions_" --> S2
    MW -- "session_windows_" --> SW1
    MW -- "session_windows_" --> SW2
    
    S1 -- "main_bar_" --> MB1
    S2 -- "main_bar_" --> MB2
    
    SW1 --> VD1
    SW1 --> VD2
    SW2 --> VD3
    
    MW -- "view_docks_" --> VD1
    MW -- "view_docks_" --> VD2
    MW -- "view_docks_" --> VD3
    
    VD1 --> TV
    VD2 --> DBV
    VD3 --> TDV
    
    S1 -- "views_" --> TV
    S1 -- "views_" --> DBV
    S2 -- "views_" --> TDV
```

**Sources:** [pv/mainwindow.hpp:154-167](), [pv/mainwindow.cpp:72-84](), [pv/session.hpp:286-289]()

---

## MainWindow Class

The `MainWindow` class (`QMainWindow` subclass) is the application's top-level window, responsible for:

- Managing multiple `Session` instances via `sessions_` list
- Maintaining a tab widget (`session_selector_`) where each tab contains a per-session `QMainWindow`
- Creating and destroying view docks and subwindows
- Coordinating UI state (window title, acquisition button state)
- Handling global keyboard shortcuts
- Persisting and restoring session configurations

### Key Data Members

| Member | Type | Purpose |
|--------|------|---------|
| `device_manager_` | `DeviceManager&` | Reference to device manager singleton |
| `sessions_` | `list<shared_ptr<Session>>` | All active sessions |
| `last_focused_session_` | `shared_ptr<Session>` | Currently focused session |
| `session_windows_` | `map<shared_ptr<Session>, QMainWindow*>` | Maps sessions to their container windows |
| `view_docks_` | `map<QDockWidget*, shared_ptr<ViewBase>>` | Maps dock widgets to views |
| `sub_windows_` | `map<QDockWidget*, shared_ptr<SubWindowBase>>` | Maps dock widgets to subwindows |
| `session_selector_` | `QTabWidget` | Tab widget containing session windows |

**Sources:** [pv/mainwindow.hpp:154-167](), [pv/mainwindow.cpp:72-84]()

### Static Tab Widget Controls

The MainWindow provides three global buttons in the tab widget's corner:

1. **New Session Button** (`new_session_button_`) - Creates new session
2. **Run/Stop Button** (`run_stop_button_`) - Starts/stops acquisition
3. **Settings Button** (`settings_button_`) - Opens global settings dialog

These widgets persist in `static_tab_widget_` even when all tabs are closed.

**Sources:** [pv/mainwindow.cpp:516-547]()

### Global Keyboard Shortcuts

| Shortcut | Action | Handler |
|----------|--------|---------|
| `Space` | Run/Stop acquisition | `on_run_stop_clicked()` |
| `Ctrl+Q` | Close application | `close()` |
| `Ctrl+W` | Close current tab | `on_close_current_tab()` |
| `S` | Toggle sticky scrolling | `on_view_sticky_scrolling_shortcut()` |
| `.` (Period) | Toggle sampling points | `on_view_show_sampling_points_shortcut()` |
| `G` | Toggle analog minor grid | `on_view_show_analog_minor_grid_shortcut()` |
| `B` | Toggle colored background | `on_view_colored_bg_shortcut()` |

**Sources:** [pv/mainwindow.cpp:503-513](), [pv/mainwindow.cpp:527-528](), [pv/mainwindow.cpp:556-560]()

---

## Session Class

The `Session` class coordinates a single data acquisition context, including:

- Device management (selection, configuration)
- Signal data storage and processing
- View registration and updates
- Data capture thread management
- Decoder signal coordination
- Setup persistence

### Session Lifecycle States

```mermaid
stateDiagram-v2
    [*] --> Stopped: Session created
    Stopped --> AwaitingTrigger: start_capture()
    AwaitingTrigger --> Running: Trigger received
    Running --> Stopped: stop_capture()
    AwaitingTrigger --> Stopped: stop_capture()
    Stopped --> [*]: Session destroyed
```

The capture state is tracked by `capture_state_` enum with values: `Stopped`, `AwaitingTrigger`, `Running`.

**Sources:** [pv/session.hpp:122-126](), [pv/session.cpp:800-852]()

### Key Responsibilities

**Device Management:**
- `device_` - Current device (HardwareDevice, SessionFile, InputFile)
- `set_device()` - Changes device, resets all data
- `select_device()` - Attempts device selection with fallback

**Signal Management:**
- `signalbases_` - All signal channels (logic, analog, decode, math)
- `update_signals()` - Creates SignalBase objects from device channels
- `logic_data_` - Shared logic data container for all logic channels

**View Management:**
- `views_` - All registered views
- `main_view_` - Primary trace view
- `register_view()` / `deregister_view()` - View lifecycle
- Notifies views via signals: `signals_changed()`, `data_received()`, `trigger_event()`

**Capture Management:**
- `sample_thread_proc()` - Acquisition thread procedure
- `start_capture()` / `stop_capture()` - Control acquisition
- `data_feed_in()` - Callback receiving data from libsigrok

**Sources:** [pv/session.hpp:117-335](), [pv/session.cpp:120-144]()

### Session-View Communication

```mermaid
sequenceDiagram
    participant Session
    participant ViewBase
    participant SignalBase
    
    Session->>ViewBase: register_view()
    ViewBase->>Session: Request signalbases
    Session->>ViewBase: add_signalbase() for each
    
    Note over Session: Data acquisition
    
    Session->>Session: data_feed_in()
    Session->>SignalBase: Append data to segments
    Session->>ViewBase: data_received() signal
    ViewBase->>ViewBase: Trigger repaint
    
    Session->>Session: Trigger detected
    Session->>ViewBase: trigger_event() signal
    ViewBase->>ViewBase: Add trigger marker
```

**Sources:** [pv/session.cpp:854-905](), [pv/session.cpp:1406-1569]()

---

## Creating and Managing Sessions

### Adding a New Session

The `MainWindow::add_session()` method creates a new session:

1. Generates unique session name (e.g., "Session 1")
2. Creates `Session` object with `DeviceManager` reference
3. Connects session signals to MainWindow slots
4. Creates new `QMainWindow` as tab container
5. Adds tab to `session_selector_` with session name
6. Creates default TraceView via `add_view(views::ViewTypeTrace, *session)`
7. Returns `shared_ptr<Session>`

**Sources:** [pv/mainwindow.cpp:334-365]()

### Session Removal

The `MainWindow::remove_session()` method:

1. Stops capture if running (calls `session->stop_capture()`)
2. Processes Qt events to ensure capture state updates
3. Removes all views via `remove_view()` for each view
4. Removes tab from `session_selector_`
5. Erases from `session_windows_` map
6. Removes from `sessions_` list (destroying the session)

If removing the last session, the tab widget height is preserved to keep static buttons visible.

**Sources:** [pv/mainwindow.cpp:367-411]()

### Session Focus Management

Focus tracking uses `last_focused_session_` to determine which session receives run/stop commands. Focus changes occur when:

- User clicks a view in a different session's window
- User switches tabs via `session_selector_`
- `on_focus_changed()` detects Qt focus changes
- `on_tab_changed()` handles explicit tab switches

When focus changes, `on_focused_session_changed()` updates:
- Window title to show session name
- Run/Stop button icon and text based on capture state

**Sources:** [pv/mainwindow.cpp:727-762](), [pv/mainwindow.cpp:878-884]()

---

## View Management

### Adding Views to Sessions

The `MainWindow::add_view()` method creates a dockable view:

**View Creation Flow:**

```mermaid
graph LR
    A["add_view(type, session)"] --> B["Find session's QMainWindow"]
    B --> C["Create QDockWidget with title"]
    C --> D["Create inner QMainWindow"]
    D --> E["Create ViewBase subclass"]
    E --> F["Register view with session"]
    F --> G["Set dock widget central widget"]
    G --> H["Connect signals"]
    H --> I["Create toolbar if main view"]
```

View types supported:
- `ViewTypeTrace` - Main trace visualization (always created first)
- `ViewTypeDecoderBinary` - Binary data from protocol decoders
- `ViewTypeTabularDecoder` - Annotation table view

**Sources:** [pv/mainwindow.cpp:134-236]()

### Main View vs Additional Views

The **first** TraceView created for a session becomes the `main_view_` and gets special treatment:

1. Creates `MainBar` toolbar with full device controls
2. Stored in `session.main_view_` pointer
3. Close button requires confirmation if unsaved data exists
4. Closing main view destroys entire session

Additional views:
1. Get `StandardBar` with limited controls
2. Can be closed freely without data loss
3. Used for alternative visualizations of same data

**Sources:** [pv/mainwindow.cpp:205-231](), [pv/mainwindow.cpp:864-876]()

### View Removal

The `MainWindow::remove_view()` method:

1. Finds which session owns the view
2. Calls `session->deregister_view(view)`
3. Sets view parent to `nullptr` to prevent Qt double-free
4. Deletes dock widget via `deleteLater()`
5. Removes from `view_docks_` map

**Sources:** [pv/mainwindow.cpp:238-264]()

---

## MainBar Toolbar

The `MainBar` class provides the primary toolbar for session control, located at the top of the main TraceView window.

### MainBar Component Layout

```mermaid
graph LR
    A["New View Button"] --> B["Open Button"]
    B --> C["Save Button"]
    C --> D["Device Selector"]
    D --> E["Configure Button"]
    E --> F["Channels Button"]
    F --> G["Sample Count Widget"]
    G --> H["Sample Rate Widget"]
    H --> I["Add Decoder Button"]
    I --> J["Add Math Signal Button"]
```

**Sources:** [pv/toolbars/mainbar.cpp:91-296]()

### Device and Capture Controls

| Component | Type | Purpose |
|-----------|------|---------|
| `device_selector_` | `DeviceToolButton` | Dropdown menu for device selection |
| `configure_button_` | `PopupToolButton` | Device configuration options popup |
| `channels_button_` | `PopupToolButton` | Channel enable/disable popup |
| `sample_count_` | `SweepTimingWidget` | Sample count/limit selector |
| `sample_rate_` | `SweepTimingWidget` | Sample rate selector |

When device is selected via `device_selector_`:
1. Triggers `on_device_selected()` slot
2. Calls `session_.select_device(device)`
3. Session changes device, updates signals
4. `on_device_changed()` slot updates toolbar widgets
5. `update_device_config_widgets()` rebuilds popups

**Sources:** [pv/toolbars/mainbar.cpp:244-246](), [pv/toolbars/mainbar.cpp:773-787]()

### File Operations Actions

| Action | Shortcut | Handler | Purpose |
|--------|----------|---------|---------|
| `action_open_` | Ctrl+O | `on_actionOpen_triggered()` | Open .sr session file |
| `action_save_` | Ctrl+S | `on_actionSave_triggered()` | Save to existing path |
| `action_save_as_` | - | `on_actionSaveAs_triggered()` | Save with new path |
| `action_save_selection_as_` | Ctrl+R | `on_actionSaveSelectionAs_triggered()` | Save cursor range |
| `action_restore_setup_` | - | `on_actionRestoreSetup_triggered()` | Restore .pvs setup |
| `action_save_setup_` | - | `on_actionSaveSetup_triggered()` | Save .pvs setup |
| `action_connect_` | - | `on_actionConnect_triggered()` | Open device connect dialog |

The save operations use `export_file()` which creates a `StoreSession` object to perform background save.

**Sources:** [pv/toolbars/mainbar.cpp:124-191](), [pv/toolbars/mainbar.cpp:636-727]()

### Sample Rate and Count Configuration

**Sample Rate Widget:**
- Displays available sample rates from device capabilities
- Shows as list (discrete rates) or range (continuous rates)
- Updates via `update_sample_rate_selector()` when device changes
- Commits changes via `commit_sample_rate()` using `ConfigKey::SAMPLERATE`

**Sample Count Widget:**
- Shows when device supports `ConfigKey::LIMIT_SAMPLES`
- Hidden for streaming devices
- Default value: 1,000,000 samples
- Updates via `update_sample_count_selector()`
- Commits via `commit_sample_count()`

**Sources:** [pv/toolbars/mainbar.cpp:354-438](), [pv/toolbars/mainbar.cpp:462-526]()

---

## Session Persistence

PulseView supports two persistence mechanisms:

1. **Full Session Persistence** - Saves device, data, and setup to QSettings
2. **Setup-Only Persistence** - Saves device configuration, decoder settings, view layout

### Saving Session State

The `MainWindow::save_sessions()` method iterates all sessions and calls `session->save_settings()` for hardware devices (excluding demo device).

The `Session::save_settings()` method stores:

**Device Information:**
- Device type: "hardware", "sessionfile", or "inputfile"
- For hardware: vendor, model, version, serial_num, connection_id
- For files: absolute file path

**Setup Information (via `save_setup()`):**
- Channel states (enabled, name, color)
- Decode signals and their configurations
- Generated signals (math signals)
- View settings (scale, offset, visible range)
- Meta objects (time markers, cursor positions)

**Sources:** [pv/mainwindow.cpp:450-474](), [pv/session.cpp:308-374](), [pv/session.cpp:221-306]()

### Restoring Session State

The `MainWindow::restore_sessions()` method reads session count from QSettings and creates sessions via `restore_settings()`.

The `Session::restore_settings()` method:

1. **Identifies Device:**
   - Hardware: Searches `DeviceManager` for matching device info
   - Session file: Creates `devices::SessionFile` with path
   - Input file: Creates `devices::InputFile` with options

2. **Restores Setup (via `restore_setup()`):**
   - Restores channel configurations
   - Recreates generated signals (math signals)
   - Recreates decode signals with decoder stacks
   - Restores view settings
   - Restores meta objects (markers, cursors)

3. **Starts Capture** (for file devices)

**Sources:** [pv/mainwindow.cpp:476-489](), [pv/session.cpp:469-549](), [pv/session.cpp:376-467]()

### Workspace Files (.pvs)

When saving to .srzip format, PulseView can optionally save a companion .pvs file containing setup information:

- Controlled by `GlobalSettings::Key_General_SaveWithSetup`
- Created in `StoreSession::start()` after beginning save
- Uses `session_.save_setup(settings)`
- Allows restoring decoder and view configurations when reopening files

**Sources:** [pv/storesession.cpp:198-209]()

---

## Run/Stop Acquisition Control

### Multi-Session vs Single-Session Mode

The `MainWindow::on_run_stop_clicked()` handler supports two modes:

**Multi-Session Mode** (when `GlobalSettings::Key_General_StartAllSessions` is true):
1. Collects all sessions with hardware devices
2. Checks if any are currently running
3. If any running: stops all
4. If none running: starts all

**Single-Session Mode** (default):
1. Uses `last_focused_session_`
2. Toggles capture state for focused session only

**Sources:** [pv/mainwindow.cpp:671-717]()

### Acquisition Button State

The `update_acq_button()` method updates the run/stop button based on session state:

| State | Icon | Text |
|-------|------|------|
| `Stopped` with file device | grey | "Reload" |
| `Stopped` with hardware | grey | "Run" |
| `AwaitingTrigger` | red | "Stop" |
| `Running` | green | "Stop" |

Icons are loaded from resources: `icon_grey_`, `icon_red_`, `icon_green_`.

**Sources:** [pv/mainwindow.cpp:582-599]()

---

## Subwindows

Subwindows are dockable panels distinct from views, used for auxiliary UI:

### Decoder Selector Subwindow

The `SubWindowTypeDecoderSelector` creates a decoder selection panel:

1. Created via `MainWindow::add_subwindow()`
2. Managed in `sub_windows_` map
3. Allows browsing and adding protocol decoders
4. Toggles visibility (close if already open)
5. Can be closed via ESC key

**Sources:** [pv/mainwindow.cpp:266-332](), [pv/mainwindow.cpp:902-925]()

---

## Session Error Handling

Errors from session operations are propagated to MainWindow via Qt signals:

1. Session emits `session_error_raised(text, info_text)` signal
2. Connected to `MainWindow::on_session_error_raised()` slot
3. Displays via static `MainWindow::show_session_error()` method
4. Shows QMessageBox with error details

This mechanism handles:
- Device open failures
- Capture start failures
- File load errors
- Configuration errors

**Sources:** [pv/mainwindow.cpp:82-83](), [pv/mainwindow.cpp:97-107](), [pv/mainwindow.cpp:987-989]()

---

## Tab Management

### Tab Close Behavior

When user requests tab close via `on_tab_close_requested()`:

1. Retrieves session from tab index
2. Checks if `session->data_saved()` returns false
3. If unsaved data exists, shows confirmation dialog
4. If confirmed (or data saved), calls `remove_session()`
5. If last session removed, updates acquisition button state to disabled

**Sources:** [pv/mainwindow.cpp:886-900]()

### Application Close Behavior

The `MainWindow::closeEvent()` override:

1. Iterates all sessions checking `data_saved()` status
2. If any session has unsaved data, shows confirmation dialog
3. If user confirms close:
   - Calls `save_ui_settings()` (window geometry)
   - Calls `save_sessions()` (device configurations)
   - Accepts close event
4. Otherwise ignores close event (keeps window open)

**Sources:** [pv/mainwindow.cpp:636-653]()

---

## Summary

The MainWindow and Session management subsystem provides:

- **Multi-session workspace** with tab-based interface
- **Session lifecycle management** (create, focus, remove)
- **View and subwindow orchestration** via dock widgets
- **Device control integration** through MainBar toolbar
- **Persistent configuration** via QSettings
- **Flexible UI layout** with dockable, floatable panels

This architecture enables users to work with multiple devices simultaneously, compare signals across sessions, and maintain consistent workspace configurations across application restarts.

**Sources:** [pv/mainwindow.cpp:1-992](), [pv/session.cpp:1-1650](), [pv/toolbars/mainbar.cpp:1-997]()

---

# Page: Device Management

# Device Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pv/devicemanager.cpp](pv/devicemanager.cpp)
- [pv/devicemanager.hpp](pv/devicemanager.hpp)
- [pv/dialogs/connect.cpp](pv/dialogs/connect.cpp)
- [pv/dialogs/connect.hpp](pv/dialogs/connect.hpp)
- [pv/mainwindow.cpp](pv/mainwindow.cpp)
- [pv/mainwindow.hpp](pv/mainwindow.hpp)
- [pv/session.cpp](pv/session.cpp)
- [pv/session.hpp](pv/session.hpp)
- [pv/storesession.cpp](pv/storesession.cpp)
- [pv/toolbars/mainbar.cpp](pv/toolbars/mainbar.cpp)
- [pv/toolbars/mainbar.hpp](pv/toolbars/mainbar.hpp)
- [signalhandler.hpp](signalhandler.hpp)

</details>



## Purpose and Scope

This document describes PulseView's device management subsystem, which handles hardware device discovery, connection, configuration, and lifecycle management. Device management encompasses automatic driver scanning, manual device connection, device abstraction, and integration with acquisition sessions.

For information about data acquisition from devices, see page [4.1](#4.1). For device-specific configuration options and property binding, see page [8.3](#8.3).

## Architecture Overview

Device management in PulseView is centered around the `DeviceManager` class, which maintains the list of available hardware devices and provides device discovery through libsigrok driver scanning. Devices are accessed by sessions through an abstraction layer, and the UI provides both automatic device selection and manual connection through the Connect dialog.

**Diagram: Device Management System Architecture**

```mermaid
graph TB
    subgraph "Application Layer"
        APP["Application<br/>main.cpp"]
        MW["MainWindow"]
    end
    
    subgraph "Device Management"
        DM["DeviceManager<br/>devices_<br/>user_spec_device_"]
        CONN["Connect Dialog<br/>dialogs::Connect"]
        SEL["DeviceToolButton<br/>device_selector_"]
    end
    
    subgraph "Device Abstraction"
        DBASE["devices::Device<br/>(abstract)"]
        HW["devices::HardwareDevice"]
        SF["devices::SessionFile"]
        IF["devices::InputFile"]
    end
    
    subgraph "Session Integration"
        SESS["Session<br/>device_<br/>device_manager_"]
        MB["MainBar<br/>device_selector_"]
    end
    
    subgraph "libsigrok"
        CTX["sigrok::Context"]
        DRV["sigrok::Driver"]
        DEV["sigrok::Device"]
    end
    
    APP --> DM
    APP --> MW
    MW --> SESS
    MW --> DM
    SESS --> DM
    SESS --> DBASE
    MB --> SEL
    SEL --> DM
    CONN --> DM
    DM --> CTX
    DM --> HW
    HW --> DEV
    SF --> DEV
    IF --> DEV
    DBASE --> HW
    DBASE --> SF
    DBASE --> IF
    DRV --> DEV
    CTX --> DRV
    
    style DM fill:#e1f5ff
    style DBASE fill:#fff3e0
    style SESS fill:#f3e5f5
```

Sources: [pv/devicemanager.hpp:58-97](), [pv/mainwindow.cpp:72-84](), [pv/session.hpp:117-331](), [pv/toolbars/mainbar.hpp:66-191]()

## DeviceManager Class

The `DeviceManager` class is the central component responsible for device lifecycle management. It maintains the master list of discovered devices and provides methods for driver scanning, device lookup, and device information retrieval.

### Initialization and Driver Scanning

During construction, `DeviceManager` performs automatic scanning of all supported drivers to discover connected hardware. The scan process can be controlled through constructor parameters.

**Initialization Parameters:**
- `context`: Shared pointer to `sigrok::Context`
- `driver`: Optional user-specified driver string with scan options
- `do_scan`: Boolean to enable/disable automatic scanning

The initialization process [pv/devicemanager.cpp:60-150]():

1. Creates a progress dialog to show scan progress
2. Iterates through all drivers in the sigrok context
3. Filters drivers using `driver_supported()` to only scan oscilloscopes and logic analyzers
4. Performs generic auto-detection scan for each supported driver
5. Optionally performs a second scan with user-specified driver options
6. Stores user-specified device in `user_spec_device_` if found

**Diagram: Device Discovery Flow**

```mermaid
sequenceDiagram
    participant App as "Application"
    participant DM as "DeviceManager"
    participant CTX as "sigrok::Context"
    participant DRV as "sigrok::Driver"
    participant HW as "HardwareDevice"
    
    App->>DM: DeviceManager(context, driver, do_scan)
    DM->>DM: Show progress dialog
    
    loop For each driver in context
        DM->>DM: driver_supported(driver)?
        alt Driver supported
            DM->>DRV: driver->scan(drvopts)
            DRV-->>DM: List of sigrok::Device
            loop For each device
                DM->>HW: new HardwareDevice(context, device)
                DM->>DM: devices_.push_back(hw_device)
            end
        end
    end
    
    alt User specified driver
        DM->>DM: Parse driver options
        DM->>DM: drive_scan_options(user_opts)
        DM->>DRV: driver->scan(scan_opts)
        DRV-->>DM: List of devices
        DM->>DM: user_spec_device_ = first device
    end
    
    DM->>DM: Sort devices by name
    DM-->>App: DeviceManager ready
```

Sources: [pv/devicemanager.cpp:60-150]()

### Driver Support and Scanning

The `driver_supported()` method filters drivers to only include those that provide sampling functionality [pv/devicemanager.cpp:227-238]():

```cpp
bool DeviceManager::driver_supported(shared_ptr<Driver> driver) const
{
    const auto keys = driver->config_keys();
    return keys.count(ConfigKey::LOGIC_ANALYZER) | 
           keys.count(ConfigKey::OSCILLOSCOPE);
}
```

The `driver_scan()` method performs scanning with optional driver-specific options [pv/devicemanager.cpp:240-279]():

1. Validates driver support
2. Removes any existing devices from this driver
3. Calls `driver->scan(drvopts)` with provided options
4. Wraps each discovered `sigrok::HardwareDevice` in a `devices::HardwareDevice`
5. Adds new devices to `devices_` list and sorts by display name

### Device Information and Lookup

`DeviceManager` provides methods to retrieve and match devices:

**`get_device_info()`** [pv/devicemanager.cpp:281-301]() returns a map containing:
- `vendor`: Device vendor string
- `model`: Device model string  
- `version`: Firmware/hardware version
- `serial_num`: Serial number
- `connection_id`: Connection identifier (USB path, etc.)

**`find_device_from_info()`** [pv/devicemanager.cpp:303-352]() implements a matching algorithm with priority:
1. **Best match**: vendor/model/serial_num (if serial is not "0")
2. **Second best**: vendor/model/connection_id
3. **Third best**: vendor/model/version
4. **Fallback**: vendor/model only

This is used by session restoration to find previously used devices.

Sources: [pv/devicemanager.cpp:227-362](), [pv/devicemanager.hpp:58-97]()

## Device Abstraction Hierarchy

PulseView uses an abstraction layer to unify access to different device types. All device types inherit from the abstract `devices::Device` class.

**Diagram: Device Type Hierarchy**

```mermaid
classDiagram
    class Device {
        <<abstract>>
        +device() sigrok::Device
        +session() sigrok::Session
        +display_name() string
        +open()
        +close()
    }
    
    class HardwareDevice {
        -hardware_device_ sigrok::HardwareDevice
        -device_index_ unsigned int
        +hardware_device() sigrok::HardwareDevice
        +display_name() string
    }
    
    class SessionFile {
        -full_name_ string
        +full_name() string
        +display_name() string
    }
    
    class InputFile {
        -format_ InputFormat
        -options_ map
        +format() InputFormat
        +save_meta_to_settings()
        +display_name() string
    }
    
    Device <|-- HardwareDevice
    Device <|-- SessionFile
    Device <|-- InputFile
    
    HardwareDevice --> "1" sigrok_HardwareDevice : wraps
    SessionFile --> "1" sigrok_Session : creates
    InputFile --> "1" sigrok_Input : uses
    
    class sigrok_HardwareDevice {
        +driver() Driver
        +channels() vector~Channel~
        +config_get() Variant
        +config_set() void
    }
    
    class sigrok_Session {
        +filename() string
        +devices() vector~Device~
    }
    
    class sigrok_Input {
        +format() InputFormat
        +send() void
        +end() void
    }
```

**Device Types:**

| Type | Purpose | Usage |
|------|---------|-------|
| `HardwareDevice` | Physical hardware (logic analyzers, oscilloscopes) | Live data acquisition |
| `SessionFile` | Pre-recorded `.sr` session files | Replay saved data |
| `InputFile` | Generic input formats | Import various file formats |

Sources: [pv/session.cpp:563-632](), [pv/devices/hardwaredevice.hpp](), [pv/devices/sessionfile.hpp](), [pv/devices/inputfile.hpp]()

## Device Selection and Session Integration

### Session-Device Lifecycle

Each `Session` maintains a reference to the currently selected device and the `DeviceManager`. The device lifecycle within a session is managed through these key methods:

**`Session::select_device()`** [pv/session.cpp:551-561]():
- Attempts to set the device
- Falls back to demo device on error
- Shows error messages through `MainWindow::show_session_error()`

**`Session::set_device()`** [pv/session.cpp:563-632]():
1. Stops any running capture
2. Closes previous device if present
3. Resets session name to default
4. Clears all signal data and views
5. Opens new device
6. Registers datafeed callback
7. Calls `update_signals()` to create signal bases
8. Emits `device_changed()` signal

**`Session::set_default_device()`** [pv/session.cpp:634-647]():
- Prefers demo device for initial session
- Falls back to first available device

**Diagram: Device Selection in Session**

```mermaid
sequenceDiagram
    participant UI as "UI (MainBar/MainWindow)"
    participant SESS as "Session"
    participant DM as "DeviceManager"
    participant DEV as "Device"
    participant VIEW as "Views"
    
    UI->>SESS: select_device(device)
    SESS->>SESS: stop_capture()
    
    alt Previous device exists
        SESS->>DEV: device_->close()
    end
    
    SESS->>SESS: Clear signal data
    SESS->>VIEW: clear_signalbases()
    SESS->>VIEW: reset_view_state()
    
    SESS->>DEV: device_->open()
    
    alt Open successful
        SESS->>DEV: Register datafeed callback
        SESS->>SESS: update_signals()
        SESS->>UI: device_changed() signal
    else Open failed
        SESS->>UI: show_session_error()
    end
```

Sources: [pv/session.cpp:551-647](), [pv/session.hpp:163-174]()

### MainBar Device Selector

The `MainBar` toolbar contains a `DeviceToolButton` widget that provides the device selection interface. 

**Device List Updates** [pv/toolbars/mainbar.cpp:298-311]():
- `update_device_list()` is called when devices change
- Retrieves devices from `DeviceManager`
- Includes currently selected device even if not in discovered list
- Updates the `device_selector_` widget
- Triggers `update_device_config_widgets()`

**Device Selection Handler** [pv/toolbars/mainbar.cpp:773-781]():
```cpp
void MainBar::on_device_selected()
{
    shared_ptr<devices::Device> device = device_selector_.selected_device();
    if (device)
        session_.select_device(device);
    else
        reset_device_selector();
}
```

**Configuration Widget Updates** [pv/toolbars/mainbar.cpp:528-570]():
- Shows/hides configure button based on available options
- Creates `DeviceOptions` popup for device settings
- Creates `Channels` popup for channel configuration
- Updates sample rate and sample count selectors

Sources: [pv/toolbars/mainbar.cpp:298-311](), [pv/toolbars/mainbar.cpp:528-570](), [pv/toolbars/mainbar.cpp:773-787]()

### Default Device Selection

When `MainWindow` adds a default session, it selects an appropriate device [pv/mainwindow.cpp:420-448]():

**Priority order:**
1. User-specified device from command-line scan options (`device_manager_.user_spec_device()`)
2. Non-demo hardware device
3. Demo device as fallback

This ensures that real hardware is preferred when available, while still providing functionality when no hardware is connected.

Sources: [pv/mainwindow.cpp:420-448]()

## Connect Dialog

The `Connect` dialog provides a manual device connection interface for advanced scenarios where automatic discovery is insufficient (serial devices, network devices, etc.).

### Dialog Structure

The dialog is organized into four steps [pv/dialogs/connect.cpp:62-160]():

1. **Driver Selection**: Dropdown list of supported drivers
2. **Interface Type**: Radio buttons for USB, Serial Port, or TCP/IP
3. **Scan**: Button to trigger driver scan with selected options
4. **Device Selection**: List of discovered devices

**Diagram: Connect Dialog Workflow**

```mermaid
stateDiagram-v2
    [*] --> SelectDriver: Dialog opened
    
    SelectDriver --> ConfigureInterface: Driver selected
    
    state ConfigureInterface {
        [*] --> USB
        USB --> Serial: Toggle serial
        Serial --> TCP: Toggle TCP
        TCP --> USB: Toggle USB
        
        state Serial {
            [*] --> ChoosePort: Select port
            ChoosePort --> SetBaudRate: Set baud rate
        }
        
        state TCP {
            [*] --> EnterHost: Enter hostname/IP
            EnterHost --> SetPort: Set port number
            SetPort --> ChooseProtocol: Select protocol
        }
    }
    
    ConfigureInterface --> ScanDevices: Click "Scan"
    
    ScanDevices --> PopulateList: Build drvopts map
    PopulateList --> BuildList: driver->scan(drvopts)
    BuildList --> SelectDevice: Devices found
    
    SelectDevice --> [*]: Click OK
    
    note right of ScanDevices
        drvopts may contain:
        - ConfigKey::CONN
        - ConfigKey::SERIALCOMM
    end note
```

Sources: [pv/dialogs/connect.cpp:62-160]()

### Interface Configuration

**Serial Configuration** [pv/dialogs/connect.cpp:85-102]():
- `serial_devices_`: Editable combo box with discovered serial ports
- `serial_baudrate_`: Common baud rates (921600, 115200, 57600, 19200, 9600)
- Populated by `populate_serials()` which calls `context()->serials(driver)`

**TCP Configuration** [pv/dialogs/connect.cpp:104-122]():
- `tcp_host_`: IP address or hostname (default: "192.168.1.100")
- `tcp_port_`: Port number (range: 1-65535, default: 5555)
- `tcp_protocol_`: Protocol selection (Raw TCP or VXI)

### Scanning Process

When the user clicks "Scan" [pv/dialogs/connect.cpp:222-285]():

1. Clear existing device list
2. Get selected driver from `drivers_` combo box
3. Build `drvopts` map based on enabled interface:
   - **Serial**: Sets `ConfigKey::CONN` to selected port, optionally `ConfigKey::SERIALCOMM` with baud rate
   - **TCP**: Sets `ConfigKey::CONN` to protocol string (e.g., "tcp-raw/192.168.1.100/5555")
4. Call `device_manager_.driver_scan(driver, drvopts)`
5. Populate `device_list_` with discovered devices
6. Enable OK button if devices found

**Option Building Example** [pv/dialogs/connect.cpp:237-267]():
```cpp
map<const ConfigKey *, VariantBase> drvopts;

if (serial_config_->isEnabled()) {
    drvopts[ConfigKey::CONN] = Variant<ustring>::create(
        serial.toUtf8().constData());
    
    if (serial_baudrate_.currentText().length() > 0)
        drvopts[ConfigKey::SERIALCOMM] = Variant<ustring>::create(
            QString("%1/8n1").arg(serial_baudrate_.currentText())
                .toUtf8().constData());
}

if (tcp_config_->isEnabled()) {
    QString conn = tcp_protocol_->itemData(
        tcp_protocol_->currentIndex()).toString();
    conn = conn.arg(host, port);
    
    drvopts[ConfigKey::CONN] = Variant<ustring>::create(
        conn.toUtf8().constData());
}
```

Sources: [pv/dialogs/connect.cpp:222-285]()

### Driver Population

The dialog populates supported drivers on initialization [pv/dialogs/connect.cpp:171-193]():

- Iterates through `device_manager_.context()->drivers()`
- Filters using `config_keys()` to only show:
  - `ConfigKey::LOGIC_ANALYZER`
  - `ConfigKey::OSCILLOSCOPE`
- Adds driver with format: "Long Name (short_name)"
- Stores driver as `QVariant` in combo box user data

When a driver is selected, `driver_selected()` slot:
- Clears device list
- Calls `populate_serials(driver)` to update serial port list

Sources: [pv/dialogs/connect.cpp:171-295]()

## Session Persistence

Device information is saved and restored as part of session settings.

### Saving Device Settings

`Session::save_settings()` [pv/session.cpp:308-374]() stores:

**For HardwareDevice** [pv/session.cpp:313-338]():
- `device_type`: "hardware"
- `vendor`, `model`, `version`, `serial_num`, `connection_id`: Retrieved from `device_manager_.get_device_info()`

**For SessionFile** [pv/session.cpp:350-359]():
- `device_type`: "sessionfile"
- `filename`: Absolute path to `.sr` file

**For InputFile** [pv/session.cpp:361-369]():
- `device_type`: "inputfile"
- Format-specific metadata via `save_meta_to_settings()`

### Restoring Device Settings

`Session::restore_settings()` [pv/session.cpp:469-549]() performs device lookup:

**Hardware devices** [pv/session.cpp:475-507]():
1. Builds `dev_info` map from saved settings
2. Calls `device_manager_.find_device_from_info(dev_info)`
3. Matches using serial number, connection ID, or version

**File-based devices** [pv/session.cpp:510-547]():
- Validates file existence with `QFileInfo(filename).isReadable()`
- Creates new `SessionFile` or `InputFile` device
- Automatically starts capture for file replay

Sources: [pv/session.cpp:308-549]()

## Device Configuration

Once a device is selected, its configuration options are accessed through the `DeviceOptions` popup and device configuration keys.

### Sample Rate and Count

The `MainBar` provides UI controls for sample rate and count configuration [pv/toolbars/mainbar.cpp:354-526]():

**Sample Rate Selector** [pv/toolbars/mainbar.cpp:354-438]():
- Queries `ConfigKey::SAMPLERATE` with `Capability::LIST`
- Supports two list formats:
  - `samplerate-steps`: Min/max/step values, displayed as 1-2-5 sequence if step=1
  - `samplerates`: Explicit list of supported rates
- Reads current value with `ConfigKey::SAMPLERATE` / `Capability::GET`
- Commits changes via `commit_sample_rate()` using `config_set()`

**Sample Count Selector** [pv/toolbars/mainbar.cpp:462-526]():
- Queries `ConfigKey::LIMIT_SAMPLES` with `Capability::LIST` for min/max
- Displays as 1-2-5 sequence list
- Uses default of `DefaultSampleCount` (1,000,000) if not set
- Commits changes via `commit_sample_count()`

**Configuration Commit** [pv/toolbars/mainbar.cpp:572-625]():
```cpp
void MainBar::commit_sample_rate()
{
    uint64_t sample_rate = sample_rate_.value();
    sr_dev->config_set(ConfigKey::SAMPLERATE,
        Glib::Variant<guint64>::create(sample_rate));
    update_sample_rate_selector();
    update_sample_count_selector();  // Some devices have interdependent limits
}
```

Sources: [pv/toolbars/mainbar.cpp:354-625]()

### Device Options Popup

The `DeviceOptions` popup provides access to all configurable device parameters. It uses the property binding system (see page [8.3](#8.3)) to automatically generate UI controls for each configuration key supported by the device.

The configure button is only shown if the device has configurable options [pv/toolbars/mainbar.cpp:548-550]():
```cpp
DeviceOptions *const opts = new DeviceOptions(sr_dev, this);
configure_button_action_->setVisible(!opts->binding().properties().empty());
configure_button_.set_popup(opts);
```

Changes to device options trigger `on_config_changed()` which re-commits sample rate and count, as some devices adjust available ranges based on other settings.

Sources: [pv/toolbars/mainbar.cpp:528-570](), [pv/toolbars/mainbar.cpp:806-814]()

---

# Page: Settings System

# Settings System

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



## Purpose and Scope

The Settings System manages application preferences and session configurations in PulseView. It implements a two-tier architecture where **global settings** control application-wide behavior (themes, language, default values) while **session settings** preserve per-session state (device configuration, signal properties, decoder stacks, view layouts).

For information about device-specific configuration through the UI, see [Device Management](#4.2). For details on protocol decoder configuration, see [Decoder Management](#6.2).

---

## Architecture Overview

The settings system operates at two distinct levels with different persistence mechanisms and lifecycles:

```mermaid
graph TB
    subgraph "Global Settings Layer"
        GS["GlobalSettings<br/>(QSettings)"]
        SDLG["Settings Dialog<br/>dialogs::Settings"]
        KEYS["Setting Keys<br/>Key_General_*<br/>Key_View_*<br/>Key_Dec_*"]
        INI["~/.config/pulseview.conf<br/>(INI format)"]
    end
    
    subgraph "Session Settings Layer"
        SESS["Session"]
        QSET["QSettings API"]
        PVS["*.pvs files<br/>(Workspace)"]
        SRZIP["*.sr files<br/>(with setup)"]
    end
    
    subgraph "Consumers"
        APP["Application<br/>Language/Theme"]
        MW["MainWindow<br/>UI State"]
        TV["TraceView<br/>Colors/Heights"]
        DS["DecodeSignal<br/>Export Format"]
    end
    
    GS --> KEYS
    SDLG --> GS
    GS --> INI
    GS --> APP
    GS --> MW
    GS --> TV
    GS --> DS
    
    SESS --> QSET
    QSET --> PVS
    QSET --> SRZIP
```

**Sources:** [pv/globalsettings.hpp:51-148](), [pv/session.hpp:117-331](), [pv/dialogs/settings.hpp:39-103]()

**Global settings** persist in the user's configuration file (`~/.config/sigrok/PulseView.conf` on Linux) and apply to all sessions. **Session settings** can be saved to `.pvs` workspace files or embedded within `.sr` archive files when `Key_General_SaveWithSetup` is enabled.

---

## GlobalSettings Class

The `GlobalSettings` class extends Qt's `QSettings` and provides centralized management of application-wide preferences with change tracking and notification capabilities.

### Class Structure

```mermaid
classDiagram
    class QSettings {
        +value(key)
        +setValue(key, value)
        +contains(key)
        +beginGroup(name)
    }
    
    class GlobalSettings {
        -static callbacks_: vector~GlobalSettingsInterface*~
        -static tracking_: bool
        -static tracked_changes_: map~QString, QVariant~
        -static default_style_: QString
        -static default_palette_: QPalette
        -static is_dark_theme_: bool
        +GlobalSettings()
        +setValue(key, value)
        +start_tracking()
        +stop_tracking()
        +undo_tracked_changes()
        +apply_theme()
        +apply_language()
        +static add_change_handler(cb)
        +static store_gvariant(settings, v)
        +static store_timestamp(settings, name, ts)
    }
    
    class GlobalSettingsInterface {
        <<interface>>
        +on_setting_changed(key, value)*
    }
    
    QSettings <|-- GlobalSettings
    GlobalSettings --> GlobalSettingsInterface : notifies
```

**Sources:** [pv/globalsettings.hpp:44-148](), [pv/globalsettings.cpp:89-423]()

### Setting Key Constants

All setting keys are defined as static constants for type-safe access:

| Category | Examples | Purpose |
|----------|----------|---------|
| `Key_General_*` | `Language`, `Theme`, `Style`, `SaveWithSetup` | Application behavior |
| `Key_View_*` | `ColoredBG`, `ShowSamplingPoints`, `DefaultDivHeight` | Trace view appearance |
| `Key_Dec_*` | `InitialStateConfigurable`, `ExportFormat` | Decoder behavior |
| `Key_Log_*` | `BufferSize`, `NotifyOfStacktrace` | Logging configuration |

**Sources:** [pv/globalsettings.hpp:56-85](), [pv/globalsettings.cpp:51-80]()

### Change Notification System

Components that need to react to setting changes implement `GlobalSettingsInterface`:

```mermaid
sequenceDiagram
    participant User
    participant Dialog as Settings Dialog
    participant GS as GlobalSettings
    participant CB1 as Application
    participant CB2 as TraceView
    
    User->>Dialog: Change setting
    Dialog->>GS: setValue(key, value)
    GS->>GS: QSettings::setValue()
    loop For each registered callback
        GS->>CB1: on_setting_changed(key, value)
        GS->>CB2: on_setting_changed(key, value)
    end
    CB1->>CB1: Update UI/behavior
    CB2->>CB2: Repaint with new colors
```

**Sources:** [pv/globalsettings.cpp:289-304](), [pv/globalsettings.hpp:44-48]()

Components register callbacks via `GlobalSettings::add_change_handler()` and receive notifications through their `on_setting_changed()` implementation. This enables immediate UI updates when preferences change.

---

## Settings Dialog

The `dialogs::Settings` class provides a multi-page dialog for editing global settings. It uses change tracking to support cancellation.

### Dialog Structure

```mermaid
graph TB
    subgraph "Settings Dialog"
        DLG["Settings<br/>(QDialog)"]
        PLIST["PageListWidget<br/>(QListWidget)"]
        STACK["QStackedWidget"]
    end
    
    subgraph "Pages"
        GEN["General Page<br/>get_general_settings_form()"]
        VIEW["View Page<br/>get_view_settings_form()"]
        DEC["Decoder Page<br/>get_decoder_settings_form()"]
        ABOUT["About Page<br/>get_about_page()"]
        LOG["Logging Page<br/>get_logging_page()"]
    end
    
    DLG --> PLIST
    DLG --> STACK
    PLIST -.->|navigate| STACK
    
    STACK --> GEN
    STACK --> VIEW
    STACK --> DEC
    STACK --> ABOUT
    STACK --> LOG
    
    GEN --> |Language| LANG["QComboBox"]
    GEN --> |Theme| THEME["QComboBox"]
    GEN --> |Style| STYLE["QComboBox"]
    
    VIEW --> |Colors| CB["ColorButton"]
    VIEW --> |Heights| SB["QSpinBox"]
    VIEW --> |Flags| CHK["QCheckBox"]
```

**Sources:** [pv/dialogs/settings.cpp:86-175](), [pv/dialogs/settings.hpp:39-103]()

### Page Construction

Each page is constructed by a dedicated method that creates form layouts with appropriate widgets:

- **General Page** [`get_general_settings_form()`](pv/dialogs/settings.cpp:204-289): Language selection, theme/style choosers, behavior flags
- **View Page** [`get_view_settings_form()`](pv/dialogs/settings.cpp:292-402): Trace view colors, heights, display options
- **Decoder Page** [`get_decoder_settings_form()`](pv/dialogs/settings.cpp:405-448): Protocol decoder preferences, export format template
- **About Page** [`get_about_page()`](pv/dialogs/settings.cpp:450-557): Version information, library versions, supported features
- **Logging Page** [`get_logging_page()`](pv/dialogs/settings.cpp:559-623): Log level, buffer size, log viewer

**Sources:** [pv/dialogs/settings.cpp:204-623]()

### Change Tracking Flow

The dialog implements undo capability through `GlobalSettings`' change tracking:

```mermaid
sequenceDiagram
    participant User
    participant MW as MainWindow
    participant DLG as Settings Dialog
    participant GS as GlobalSettings
    
    User->>MW: Click Settings button
    MW->>DLG: new Settings(device_manager_)
    DLG->>GS: start_tracking()
    Note over GS: tracking_ = true<br/>tracked_changes_ = {}
    
    User->>DLG: Modify settings
    DLG->>GS: setValue(key, new_value)
    GS->>GS: tracked_changes_[key] = old_value
    GS->>GS: QSettings::setValue(key, new_value)
    
    alt User clicks OK
        User->>DLG: accept()
        DLG->>GS: stop_tracking()
        Note over GS: Changes committed
    else User clicks Cancel
        User->>DLG: reject()
        DLG->>GS: undo_tracked_changes()
        Note over GS: Restore all old values
    end
```

**Sources:** [pv/dialogs/settings.cpp:122-125](), [pv/dialogs/settings.cpp:632-645](), [pv/globalsettings.cpp:306-326]()

The tracking system stores the original value of each modified setting, allowing complete rollback if the user cancels the dialog at [`reject()`](pv/dialogs/settings.cpp:638-645).

---

## Session Persistence

Individual sessions save their state separately from global settings, preserving device configuration, signal properties, decoder stacks, and view layouts.

### Session Save/Restore Flow

```mermaid
sequenceDiagram
    participant MW as MainWindow
    participant SESS as Session
    participant SIG as SignalBase
    participant VIEW as ViewBase
    participant QS as QSettings
    participant FILE as File System
    
    Note over MW,FILE: Save Flow
    MW->>MW: closeEvent()
    MW->>MW: save_sessions()
    loop For each session
        MW->>SESS: save_settings(settings)
        SESS->>SESS: save_setup(settings)
        
        loop For each signal
            SESS->>SIG: save_settings(settings)
        end
        
        loop For each view
            SESS->>VIEW: save_settings(settings)
        end
        
        SESS->>QS: setValue(device_type, ...)
        SESS->>QS: setValue(device/*,...)
    end
    QS->>FILE: Write to .conf
    
    Note over MW,FILE: Restore Flow
    MW->>MW: restore_sessions()
    loop For each saved session
        MW->>SESS: restore_settings(settings)
        SESS->>SESS: restore_setup(settings)
        
        loop For each signal
            SESS->>SIG: restore_settings(settings)
        end
        
        loop For each view
            SESS->>VIEW: restore_settings(settings)
        end
    end
```

**Sources:** [pv/mainwindow.cpp:450-489](), [pv/session.cpp:221-373](), [pv/session.cpp:376-467]()

### Session Settings Content

The `Session::save_setup()` method at [pv/session.cpp:221-306]() stores:

| Component | Settings Stored |
|-----------|----------------|
| **Channels** | Enabled state, name, color, conversion type |
| **Decode Signals** | Decoder stack, channel assignments, options |
| **Generated Signals** | Type, expression, sample rate |
| **Views** | Scale, offset, cursor positions, flags |
| **Meta Objects** | Time markers, cursor ranges |

Settings are organized into groups using `QSettings::beginGroup()`. For example, decode signals are stored as `decode_signal0`, `decode_signal1`, etc.

### Workspace Files (.pvs)

When saving to `.sr` format with `Key_General_SaveWithSetup` enabled, a companion `.pvs` file is automatically created:

```mermaid
graph LR
    USER["User Action:<br/>Save As..."]
    SS["StoreSession"]
    SRZIP["capture.sr<br/>(signal data)"]
    PVS["capture.pvs<br/>(session setup)"]
    
    USER --> SS
    SS --> SRZIP
    SS --> |"save_with_setup == true"| CHECK{Check Setting}
    CHECK --> |Yes| PVS
    CHECK --> |No| SKIP[Skip]
```

**Sources:** [pv/storesession.cpp:198-209](), [pv/globalsettings.hpp:59]()

The `.pvs` file contains the full session configuration in INI format, allowing users to restore the exact signal names, decoder configurations, and view layouts when reopening the data file.

---

## Theme and Style Management

`GlobalSettings` manages application appearance through theme and style settings.

### Theme Application

```mermaid
graph TB
    GS["GlobalSettings"]
    THM["Key_General_Theme"]
    STY["Key_General_Style"]
    
    subgraph "Theme Resources"
        NONE["Theme: None"]
        QDS["Theme: QDarkStyleSheet<br/>:/themes/qdarkstyle/style.qss"]
        DARK["Theme: DarkStyle<br/>:/themes/darkstyle/darkstyle.qss"]
    end
    
    subgraph "Qt Styles"
        SYS["System Default"]
        FUS["Fusion"]
        OTH["Windows/Other"]
    end
    
    subgraph "Effects"
        CSS["qApp->setStyleSheet()"]
        PAL["qApp->setPalette()"]
        STYLE["qApp->setStyle()"]
    end
    
    GS --> THM
    GS --> STY
    THM --> NONE
    THM --> QDS
    THM --> DARK
    STY --> SYS
    STY --> FUS
    STY --> OTH
    
    NONE --> CSS
    QDS --> CSS
    DARK --> CSS
    QDS --> PAL
    DARK --> PAL
    
    SYS --> STYLE
    FUS --> STYLE
    OTH --> STYLE
```

**Sources:** [pv/globalsettings.cpp:209-267](), [pv/globalsettings.cpp:45-49]()

The `apply_theme()` method at [pv/globalsettings.cpp:209-267]() performs three operations:
1. Loads and applies the theme's QSS stylesheet
2. Sets the appropriate `QPalette` for dark themes
3. Applies the selected Qt widget style

The `is_dark_theme_` flag is set based on theme selection and affects default color choices for cursors and signal fills via [`set_dark_theme_default_colors()`](pv/globalsettings.cpp:195-202).

---

## Special Type Serialization

`GlobalSettings` provides static utility methods for serializing complex types to `QSettings`.

### Supported Types

```mermaid
graph LR
    subgraph "Serialization Methods"
        GV["store_gvariant(settings, v)<br/>restore_gvariant(settings)"]
        VB["store_variantbase(settings, v)<br/>restore_variantbase(settings)"]
        TS["store_timestamp(settings, name, ts)<br/>restore_timestamp(settings, name)"]
    end
    
    subgraph "Types"
        GVAR["GVariant*<br/>(libsigrok)"]
        VBASE["Glib::VariantBase<br/>(glibmm)"]
        TIME["pv::util::Timestamp<br/>(boost::multiprecision)"]
    end
    
    GV -.-> GVAR
    VB -.-> VBASE
    TS -.-> TIME
    
    subgraph "Storage Format"
        BYTES["QByteArray<br/>(raw data)"]
        TYPE["QString<br/>(type string)"]
        SERIAL["QString<br/>(boost::archive)"]
    end
    
    GVAR --> BYTES
    VBASE --> BYTES
    GVAR --> TYPE
    VBASE --> TYPE
    TIME --> SERIAL
```

**Sources:** [pv/globalsettings.cpp:328-421]()

- **GVariant storage** [`store_gvariant()`](pv/globalsettings.cpp:328-344): Saves type string and binary data for libsigrok configuration values
- **Timestamp storage** [`store_timestamp()`](pv/globalsettings.cpp:399-405): Uses Boost serialization to preserve high-precision time values
- **VariantBase storage** [`store_variantbase()`](pv/globalsettings.cpp:367-373): Handles Glib variant types used throughout the codebase

These methods enable session restoration to preserve exact device configuration values and timing information.

---

## Settings Access Patterns

### MainWindow Integration

The `MainWindow` class interacts with settings at application lifecycle points:

```mermaid
sequenceDiagram
    participant CTOR as MainWindow()
    participant UI as UI Events
    participant MW as MainWindow
    participant GS as GlobalSettings
    participant QS as QSettings
    
    CTOR->>MW: setup_ui()
    CTOR->>MW: restore_ui_settings()
    MW->>QS: value("MainWindow/geometry")
    MW->>MW: restoreGeometry()
    
    UI->>MW: on_settings_clicked()
    MW->>MW: new Settings(device_manager_)
    Note over MW: User edits settings
    
    UI->>MW: closeEvent()
    MW->>MW: save_ui_settings()
    MW->>QS: setValue("MainWindow/state")
    MW->>MW: save_sessions()
    
    UI->>MW: on_view_colored_bg_shortcut()
    MW->>GS: value(Key_View_ColoredBG)
    MW->>GS: setValue(Key_View_ColoredBG, !state)
    Note over MW: All views update immediately
```

**Sources:** [pv/mainwindow.cpp:80-84](), [pv/mainwindow.cpp:601-624](), [pv/mainwindow.cpp:769-773](), [pv/mainwindow.cpp:948-978]()

The main window uses both global settings (via `GlobalSettings`) and UI state persistence (via `QSettings` directly) to save window geometry and dock widget positions at [pv/mainwindow.cpp:601-624]().

### Keyboard Shortcuts for Settings

Several view-related settings can be toggled via keyboard shortcuts:

| Shortcut | Method | Setting Key |
|----------|--------|-------------|
| **S** | `on_view_sticky_scrolling_shortcut()` | `Key_View_StickyScrolling` |
| **.** (period) | `on_view_show_sampling_points_shortcut()` | `Key_View_ShowSamplingPoints` |
| **G** | `on_view_show_analog_minor_grid_shortcut()` | `Key_View_ShowAnalogMinorGrid` |
| **B** | `on_view_colored_bg_shortcut()` | `Key_View_ColoredBG` |

**Sources:** [pv/mainwindow.cpp:503-513](), [pv/mainwindow.cpp:948-978]()

These shortcuts toggle the boolean settings and trigger immediate notifications to all registered consumers, providing quick access to frequently-adjusted view options.

---

## Default Values and Initialization

### Defaults Initialization Flow

```mermaid
graph TB
    START["Application Start"]
    SAVE["save_internal_defaults()"]
    CHECK["set_defaults_where_needed()"]
    
    START --> SAVE
    SAVE --> CHECK
    
    CHECK --> LANG{Language<br/>set?}
    LANG -->|No| DETLANG["Detect from QLocale"]
    LANG -->|Yes| SKIP1[Skip]
    
    CHECK --> THEME{Theme<br/>set?}
    THEME -->|No| DEFTHEME["Set to None (0)"]
    THEME -->|Yes| SKIP2[Skip]
    
    CHECK --> COLORS{Colors<br/>set?}
    COLORS -->|No| BRIGHT["set_bright_theme_default_colors()"]
    COLORS -->|Yes| SKIP3[Skip]
    
    CHECK --> HEIGHTS{Heights<br/>set?}
    HEIGHTS -->|No| CALCHEIGHTS["Calculate from QFontMetrics"]
    HEIGHTS -->|Yes| SKIP4[Skip]
```

**Sources:** [pv/globalsettings.cpp:95-184]()

The `set_defaults_where_needed()` method at [pv/globalsettings.cpp:104-184]() checks for missing settings and applies sensible defaults:

- **Language**: Auto-detected from system locale via `QLocale().uiLanguages()`
- **Theme/Style**: Default to no theme and system style
- **Trace Heights**: Calculated from font metrics (3× height for analog, 2× for logic)
- **Colors**: Bright theme colors (light backgrounds, subtle highlights)

Default values that depend on runtime information (font sizes, system locale) cannot be hardcoded and are determined on first run.

---

# Page: Data Layer

# Data Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pv/data/analog.cpp](pv/data/analog.cpp)
- [pv/data/analog.hpp](pv/data/analog.hpp)
- [pv/data/analogsegment.cpp](pv/data/analogsegment.cpp)
- [pv/data/analogsegment.hpp](pv/data/analogsegment.hpp)
- [pv/data/logic.cpp](pv/data/logic.cpp)
- [pv/data/logic.hpp](pv/data/logic.hpp)
- [pv/data/logicsegment.cpp](pv/data/logicsegment.cpp)
- [pv/data/logicsegment.hpp](pv/data/logicsegment.hpp)
- [pv/data/segment.cpp](pv/data/segment.cpp)
- [pv/data/segment.hpp](pv/data/segment.hpp)
- [pv/data/signalbase.cpp](pv/data/signalbase.cpp)
- [pv/data/signalbase.hpp](pv/data/signalbase.hpp)
- [pv/data/signaldata.hpp](pv/data/signaldata.hpp)

</details>



## Purpose and Scope

The Data Layer manages all signal data acquisition, storage, and processing in PulseView. It provides abstractions for different signal types (logic, analog, protocol decode, and math), implements efficient storage mechanisms with optimized data structures for visualization, and handles signal transformations such as analog-to-logic conversion.

For information about:
- Specific signal types and properties, see [Signal Data Model](#5.1)
- Storage implementation and optimization techniques, see [Data Storage and Segments](#5.2)
- Analog-to-logic conversion mechanisms, see [Signal Processing](#5.3)
- Math signal expression evaluation, see [Math Signals](#5.4)

## Architecture Overview

The data layer is structured around three primary abstractions: `SignalBase` (representing individual channels), `SignalData` (containing the actual sample data), and `Segment` (managing memory-efficient storage).

```mermaid
graph TB
    subgraph "Signal Abstraction Layer"
        SB["SignalBase<br/>pv::data::SignalBase"]
        SG["SignalGroup<br/>Organizes signals"]
    end
    
    subgraph "Data Container Layer"
        SD["SignalData<br/>Abstract base"]
        LOGIC["Logic<br/>num_channels_<br/>logic_segments_"]
        ANALOG["Analog<br/>analog_segments_<br/>min/max tracking"]
    end
    
    subgraph "Storage Layer"
        SEG["Segment<br/>Chunked allocation<br/>data_chunks_"]
        LSEG["LogicSegment<br/>mip_map_[10]<br/>unit_size_"]
        ASEG["AnalogSegment<br/>envelope_levels_[10]<br/>min_value_/max_value_"]
    end
    
    SB -->|"data_"| SD
    SB -->|"converted_data_"| SD
    SG -->|"signals_"| SB
    
    SD <|-- LOGIC
    SD <|-- ANALOG
    
    LOGIC -->|"segments_"| LSEG
    ANALOG -->|"segments_"| ASEG
    
    SEG <|-- LSEG
    SEG <|-- ASEG
```

**Sources:** [pv/data/signalbase.hpp:87-427](), [pv/data/signaldata.hpp:37-60](), [pv/data/logic.hpp:39-81](), [pv/data/analog.hpp:40-82](), [pv/data/segment.hpp:59-126](), [pv/data/logicsegment.hpp:51-153](), [pv/data/analogsegment.hpp:42-107]()

## Core Data Components

### SignalBase: Universal Signal Abstraction

`SignalBase` is the primary abstraction for all signal types in PulseView. It provides a unified interface regardless of whether the signal originates from hardware, protocol decoding, or mathematical operations.

| Component | Class | Key Members | Purpose |
|-----------|-------|-------------|---------|
| Signal Abstraction | `SignalBase` | `channel_`, `data_`, `converted_data_` | Unified signal interface |
| Logic Container | `Logic` | `num_channels_`, `segments_` | Multi-channel logic data |
| Analog Container | `Analog` | `segments_`, `min_value_`, `max_value_` | Single-channel analog data |
| Storage Unit | `Segment` | `data_chunks_`, `sample_count_` | Chunked memory allocation |

**Channel Types:**

```mermaid
graph LR
    SB["SignalBase<br/>ChannelType enum"]
    
    SB --> AC["AnalogChannel<br/>type = 1"]
    SB --> LC["LogicChannel<br/>type = 2"]
    SB --> DC["DecodeChannel<br/>type = 3"]
    SB --> MC["MathChannel<br/>type = 4"]
    
    AC --> AD["Analog data_<br/>AnalogSegment storage"]
    LC --> LD["Logic data_<br/>LogicSegment storage"]
    DC --> DD["DecodeSignal<br/>See section 6"]
    MC --> MD["MathSignal<br/>See section 5.4"]
```

**Sources:** [pv/data/signalbase.hpp:93-98](), [pv/data/signalbase.cpp:120-146]()

### SignalData Hierarchy

The `SignalData` abstract base class defines the interface for data containers. Two concrete implementations exist:

```mermaid
classDiagram
    class SignalData {
        <<abstract>>
        +segments() vector~Segment~
        +get_segment_count() uint32_t
        +clear() void
        +max_sample_count() uint64_t
        +get_samplerate() double
        +set_samplerate(double) void
    }
    
    class Logic {
        -samplerate_ double
        -num_channels_ uint
        -segments_ deque~LogicSegment~
        +push_segment(LogicSegment&)
        +logic_segments() deque~LogicSegment~
        +notify_samples_added()
    }
    
    class Analog {
        -samplerate_ double
        -segments_ deque~AnalogSegment~
        +push_segment(AnalogSegment&)
        +analog_segments() deque~AnalogSegment~
        +notify_min_max_changed(float, float)
    }
    
    SignalData <|-- Logic
    SignalData <|-- Analog
```

**Sources:** [pv/data/signaldata.hpp:37-60](), [pv/data/logic.hpp:39-81](), [pv/data/analog.hpp:40-82]()

## Data Storage Architecture

### Chunked Memory Allocation

All signal data is stored in `Segment` objects using a chunked allocation strategy to handle arbitrarily large captures efficiently. Each segment contains multiple fixed-size chunks (up to 10MB each) allocated on demand.

```mermaid
graph TB
    subgraph "Segment Memory Layout"
        SEG["Segment<br/>sample_count_: 15M samples<br/>unit_size_: 4 bytes"]
        
        C0["Chunk 0<br/>10 MB<br/>(2.5M samples)"]
        C1["Chunk 1<br/>10 MB<br/>(2.5M samples)"]
        C2["Chunk 2<br/>10 MB<br/>(2.5M samples)"]
        C3["Chunk 3<br/>10 MB<br/>(2.5M samples)"]
        C4["Chunk 4<br/>10 MB<br/>(2.5M samples)"]
        C5["Chunk 5<br/>10 MB<br/>(2.5M samples)"]
        
        SEG --> C0
        SEG --> C1
        SEG --> C2
        SEG --> C3
        SEG --> C4
        SEG --> C5
    end
    
    subgraph "Chunk Access"
        ITER["SegmentDataIterator<br/>sample_index<br/>chunk_num<br/>chunk_offs<br/>chunk*"]
    end
    
    ITER -->|"Points into"| C2
```

**Key characteristics:**
- **MaxChunkSize**: 10 MB per chunk ([pv/data/segment.cpp:37]())
- **Dynamic allocation**: Chunks created on demand as samples arrive
- **Iterator pattern**: `SegmentDataIterator` provides efficient sequential access across chunk boundaries
- **Memory optimization**: Unused memory freed when segment marked complete

**Sources:** [pv/data/segment.hpp:59-126](), [pv/data/segment.cpp:39-68](), [pv/data/segment.cpp:156-212]()

### Multi-Level Mip-Maps for Logic Data

`LogicSegment` implements a 10-level mip-map hierarchy for efficient rendering at any zoom level. Each level represents samples at progressively lower resolution.

```mermaid
graph TB
    subgraph "Mip-Map Hierarchy"
        L0["Level 0<br/>MipMapScaleFactor: 16<br/>Base data downsampled"]
        L1["Level 1<br/>16x from Level 0<br/>256x from raw"]
        L2["Level 2<br/>16x from Level 1<br/>4096x from raw"]
        L3["Level 3<br/>..."]
        L9["Level 9<br/>Highest reduction"]
        
        RAW["Raw Sample Data<br/>get_raw_samples()"]
        
        RAW -->|downsampleT| L0
        L0 --> L1
        L1 --> L2
        L2 --> L3
        L3 --> L9
    end
    
    subgraph "MipMapLevel Structure"
        MML["MipMapLevel<br/>length: uint64_t<br/>data_length: uint64_t<br/>data: void*"]
    end
    
    LSEG["LogicSegment<br/>mip_map_[10]"]
    LSEG --> MML
```

**Mip-map properties:**
- **ScaleStepCount**: 10 levels ([pv/data/logicsegment.hpp:58]())
- **MipMapScaleFactor**: 16 samples per mip-map sample ([pv/data/logicsegment.cpp:48]())
- **Algorithm**: OR of transitions between consecutive samples ([pv/data/logicsegment.cpp:85-93]())
- **Purpose**: Enables constant-time edge detection at any zoom level

**Sources:** [pv/data/logicsegment.hpp:51-153](), [pv/data/logicsegment.cpp:47-50](), [pv/data/logicsegment.cpp:631-715]()

### Envelope Levels for Analog Data

`AnalogSegment` maintains 10 envelope levels, where each level stores min/max pairs representing signal bounds at progressively coarser time scales.

```mermaid
graph TB
    subgraph "Envelope Structure"
        E0["Level 0<br/>EnvelopeScaleFactor: 16<br/>{min, max} per 16 samples"]
        E1["Level 1<br/>16x from Level 0<br/>{min, max} per 256 samples"]
        E2["Level 2<br/>16x from Level 1<br/>{min, max} per 4096 samples"]
        E9["Level 9<br/>Highest reduction"]
        
        RAW["Raw Analog Samples<br/>float values"]
        
        RAW -->|"min_element()<br/>max_element()"| E0
        E0 -->|"min/max of 16 pairs"| E1
        E1 --> E2
        E2 --> E9
    end
    
    subgraph "EnvelopeSample"
        ES["struct EnvelopeSample<br/>min: float<br/>max: float"]
    end
    
    ASEG["AnalogSegment<br/>envelope_levels_[10]<br/>min_value_<br/>max_value_"]
    ASEG --> ES
```

**Envelope characteristics:**
- **ScaleStepCount**: 10 levels ([pv/data/analogsegment.hpp:70]())
- **EnvelopeScaleFactor**: 16 samples per envelope sample ([pv/data/analogsegment.cpp:47]())
- **Storage**: Min/max pairs at each level ([pv/data/analogsegment.hpp:47-51]())
- **Global tracking**: Segment-wide `min_value_` and `max_value_` updated incrementally

**Sources:** [pv/data/analogsegment.hpp:42-107](), [pv/data/analogsegment.cpp:46-49](), [pv/data/analogsegment.cpp:171-267]()

## Signal Processing Pipeline

### Analog-to-Logic Conversion

`SignalBase` implements on-demand analog-to-logic conversion in a separate thread, allowing analog signals to be used as inputs to protocol decoders.

```mermaid
graph LR
    subgraph "Conversion Types"
        CT["ConversionType enum"]
        CT --> NC["NoConversion = 0"]
        CT --> THR["A2LConversionByThreshold = 1"]
        CT --> SCH["A2LConversionBySchmittTrigger = 2"]
    end
    
    subgraph "Data Flow"
        ASEG["AnalogSegment<br/>analog_data_"]
        CONV["conversion_thread_proc()<br/>convert_single_segment()"]
        LSEG["LogicSegment<br/>converted_data_"]
        
        ASEG -->|"Read samples"| CONV
        CONV -->|"append_payload()"| LSEG
    end
    
    subgraph "Threshold Configuration"
        OPT["conversion_options_<br/>map<QString, QVariant>"]
        PRE["ConversionPreset<br/>DynamicPreset<br/>TTL, CMOS presets"]
        
        OPT --> PRE
        PRE --> CONV
    end
```

**Conversion process:**
1. **Thread creation**: Spawned in `start_conversion()` ([pv/data/signalbase.cpp:849-865]())
2. **Block processing**: Converts `ConversionBlockSize` (4096) samples at a time ([pv/data/signalbase.cpp:632-733]())
3. **Threshold application**: Uses libsigrok's `get_logic_via_threshold()` or `get_logic_via_schmitt_trigger()` ([pv/data/signalbase.cpp:662-723]())
4. **Progressive output**: Emits `samples_added` signals as conversion progresses

**Sources:** [pv/data/signalbase.hpp:100-104](), [pv/data/signalbase.cpp:771-847](), [pv/data/signalbase.cpp:632-733]()

## Signal Organization

### SignalGroup

Signals can be organized into named groups for UI presentation:

```mermaid
graph TB
    SG["SignalGroup<br/>name_: QString<br/>signals_: deque<SignalBase>"]
    
    SG --> SB1["SignalBase<br/>group_ pointer"]
    SG --> SB2["SignalBase<br/>group_ pointer"]
    SG --> SB3["SignalBase<br/>group_ pointer"]
    
    SB1 -->|"set_group()"| SG
    SB2 -->|"set_group()"| SG
    SB3 -->|"set_group()"| SG
```

**Sources:** [pv/data/signalbase.hpp:67-84](), [pv/data/signalbase.cpp:77-117]()

## Data Flow Example

The following diagram illustrates how data flows from acquisition through storage to conversion:

```mermaid
sequenceDiagram
    participant Session
    participant SignalBase
    participant Analog
    participant AnalogSegment
    participant Logic
    participant LogicSegment
    
    Session->>SignalBase: set_data(analog_data)
    Session->>Analog: push_segment(asegment)
    Analog->>AnalogSegment: append_interleaved_samples()
    AnalogSegment->>AnalogSegment: append_payload_to_envelope_levels()
    AnalogSegment->>Analog: notify_samples_added()
    Analog->>SignalBase: samples_added signal
    
    SignalBase->>SignalBase: on_samples_added()
    SignalBase->>SignalBase: start_conversion()
    SignalBase->>SignalBase: conversion_thread_proc()
    
    loop Conversion Loop
        SignalBase->>AnalogSegment: get_samples()
        SignalBase->>SignalBase: convert_single_segment_range()
        SignalBase->>LogicSegment: append_payload()
        LogicSegment->>LogicSegment: append_payload_to_mipmap()
        SignalBase->>SignalBase: samples_added signal
    end
```

**Sources:** [pv/data/signalbase.cpp:271-298](), [pv/data/analogsegment.cpp:68-97](), [pv/data/signalbase.cpp:771-847](), [pv/data/logicsegment.cpp:335-364]()

## Performance Optimizations

The data layer implements several key optimizations:

| Optimization | Implementation | Purpose |
|--------------|----------------|---------|
| **Chunked allocation** | Fixed 10MB chunks | Avoids large realloc operations |
| **Mip-maps** | 10-level hierarchy, 16x scaling | O(1) edge queries at any zoom |
| **Envelopes** | 10-level min/max pairs | Fast analog waveform rendering |
| **Lazy conversion** | Delayed start with 1s timer | Avoids conversion churn during acquisition |
| **Block processing** | 4096-sample blocks | Efficient libsigrok API usage |
| **Iterator pattern** | Sequential chunk access | Eliminates per-sample bounds checks |

**Sources:** [pv/data/segment.cpp:37](), [pv/data/logicsegment.cpp:47-50](), [pv/data/analogsegment.cpp:46-49](), [pv/data/signalbase.cpp:73-74](), [pv/data/segment.cpp:258-272]()

## Thread Safety

Signal data is accessed from multiple threads:
- **Acquisition thread**: Appends samples to segments
- **Conversion thread**: Reads analog data, writes logic data
- **UI thread**: Reads data for rendering

Protection mechanisms:
- All `Segment` operations protected by `recursive_mutex` ([pv/data/segment.hpp:103]())
- `SignalBase` conversion uses `conversion_input_mutex_` and condition variables ([pv/data/signalbase.hpp:418-419]())
- Segments emit `completed()` signal when acquisition finishes ([pv/data/segment.cpp:100-105]())

**Sources:** [pv/data/segment.hpp:103](), [pv/data/signalbase.hpp:418-419](), [pv/data/segment.cpp:100-105]()

## Related Systems

- **Session Management** ([Section 4.1](#4.1)): Creates and manages `SignalBase` instances
- **Protocol Decoding** ([Section 6](#6)): Consumes logic data from `SignalBase`
- **Visualization** ([Section 7](#7)): Reads segment data through mip-maps/envelopes
- **Device Management** ([Section 4.2](#4.2)): Provides channels wrapped by `SignalBase`

---

# Page: Signal Data Model

# Signal Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pv/data/analog.cpp](pv/data/analog.cpp)
- [pv/data/analog.hpp](pv/data/analog.hpp)
- [pv/data/logic.cpp](pv/data/logic.cpp)
- [pv/data/logic.hpp](pv/data/logic.hpp)
- [pv/data/signalbase.cpp](pv/data/signalbase.cpp)
- [pv/data/signalbase.hpp](pv/data/signalbase.hpp)
- [pv/data/signaldata.hpp](pv/data/signaldata.hpp)

</details>



## Purpose and Scope

This document describes the signal data model in PulseView, focusing on the `SignalBase` class hierarchy and how different types of signal channels are represented. It covers signal properties, channel types, and the association between signals and their underlying data containers.

For information about how sample data is stored in memory segments, see [Data Storage and Segments](#5.2). For details on analog-to-logic conversion processing, see [Signal Processing](#5.3). For math signal expression evaluation, see [Math Signals](#5.4).

## Overview

The signal data model in PulseView centers around the `SignalBase` class, which represents an individual channel or signal. Each `SignalBase` instance maintains:
- Channel metadata (name, color, index, enabled state)
- A reference to underlying sample data via `SignalData`
- Optional conversion settings for analog-to-logic transformations
- Association with a `SignalGroup` for visual organization

**Sources:** [pv/data/signalbase.hpp:87-427](), [pv/data/signalbase.cpp:120-146]()

## SignalBase Class Hierarchy

```mermaid
classDiagram
    class SignalBase {
        +shared_ptr~sigrok::Channel~ channel_
        +ChannelType channel_type_
        +shared_ptr~SignalData~ data_
        +shared_ptr~SignalData~ converted_data_
        +SignalGroup* group_
        +QColor color_
        +QString internal_name_
        +unsigned int index_
        +ConversionType conversion_type_
        +enabled() bool
        +type() ChannelType
        +name() QString
        +color() QColor
        +analog_data() shared_ptr~Analog~
        +logic_data() shared_ptr~Logic~
        +set_conversion_type(ConversionType)
    }

    class ChannelType {
        <<enumeration>>
        AnalogChannel
        LogicChannel
        DecodeChannel
        MathChannel
    }

    class SignalData {
        <<abstract>>
        +segments() vector~shared_ptr~Segment~~
        +get_segment_count() uint32_t
        +get_samplerate() double
        +max_sample_count() uint64_t
    }

    class Logic {
        -unsigned int num_channels_
        -deque~shared_ptr~LogicSegment~~ segments_
        -double samplerate_
        +logic_segments() deque~shared_ptr~LogicSegment~~
        +push_segment(shared_ptr~LogicSegment~)
    }

    class Analog {
        -deque~shared_ptr~AnalogSegment~~ segments_
        -double samplerate_
        +analog_segments() deque~shared_ptr~AnalogSegment~~
        +push_segment(shared_ptr~AnalogSegment~)
        +notify_min_max_changed(float, float)
    }

    class SignalGroup {
        -deque~shared_ptr~SignalBase~~ signals_
        -QString name_
        +append_signal(shared_ptr~SignalBase~)
        +remove_signal(shared_ptr~SignalBase~)
        +signals() deque~shared_ptr~SignalBase~~
    }

    SignalBase --> ChannelType : channel_type_
    SignalBase --> SignalData : data_
    SignalBase --> SignalData : converted_data_
    SignalBase --> SignalGroup : group_
    SignalData <|-- Logic
    SignalData <|-- Analog
    SignalGroup o-- SignalBase
```

The `SignalBase` class is the central abstraction for all signal channels in PulseView. It does not use subclassing for different channel types; instead, it uses a `channel_type_` enumeration to distinguish between `LogicChannel`, `AnalogChannel`, `DecodeChannel`, and `MathChannel`.

**Sources:** [pv/data/signalbase.hpp:87-427](), [pv/data/signalbase.hpp:93-98](), [pv/data/signaldata.hpp:37-60](), [pv/data/logic.hpp:39-81](), [pv/data/analog.hpp:40-82]()

## Channel Types

PulseView supports four distinct channel types, identified by the `ChannelType` enumeration:

| Channel Type | Value | Description | Has sigrok::Channel |
|-------------|-------|-------------|---------------------|
| `AnalogChannel` | 1 | Analog voltage measurements from hardware | Yes |
| `LogicChannel` | 2 | Digital logic levels from hardware | Yes |
| `DecodeChannel` | 3 | Protocol decoder output using libsigrokdecode | No |
| `MathChannel` | 4 | Computed signals from mathematical expressions | No |

### Generated vs Hardware Channels

A `SignalBase` can represent either:
- **Hardware channels**: Associated with a `sigrok::Channel` from a physical device
- **Generated channels**: Virtual signals (decode/math) with no hardware backing

The `is_generated()` method returns `true` for generated channels where `channel_` is `nullptr`.

**Sources:** [pv/data/signalbase.hpp:93-98](), [pv/data/signalbase.cpp:158-162]()

### Channel Type Determination

```mermaid
graph TD
    SB["SignalBase Instance"]
    CT["channel_type_ Field"]
    
    HW["Hardware Channel?"]
    SR["sigrok::Channel*"]
    
    AT["AnalogChannel"]
    LT["LogicChannel"]
    DT["DecodeChannel"]
    MT["MathChannel"]
    
    SB --> CT
    SB --> HW
    HW -->|Yes| SR
    HW -->|No| GEN["Generated Signal"]
    
    CT --> AT
    CT --> LT
    CT --> DT
    CT --> MT
    
    AT --> AD["Analog SignalData"]
    LT --> LD["Logic SignalData"]
    DT --> DD["DecodeSignal Logic"]
    MT --> MD["Math Logic/Analog"]
```

**Sources:** [pv/data/signalbase.hpp:177-179](), [pv/data/signalbase.cpp:158-162]()

## Signal Properties

### Naming

Each `SignalBase` maintains multiple name representations:

| Property | Method | Description |
|----------|--------|-------------|
| Internal Name | `internal_name()` | Device/generator assigned name, immutable after creation |
| Display Name | `name()` | User-facing name, returns `sigrok::Channel::name()` if available |
| Full Display Name | `display_name()` | Combined format: "name (internal_name)" if different |

**Sources:** [pv/data/signalbase.cpp:210-244]()

### Colors and Visual Properties

Each signal has configurable colors used for trace rendering:

```cpp
// Predefined color palettes
static const QColor AnalogSignalColors[8];  // Lines 45-55
static const QColor LogicSignalColors[10];  // Lines 57-69
```

The `bgcolor_` is automatically derived from `color_` with reduced alpha (`ColorBGAlpha = 8 * 256 / 100`), providing a semi-transparent background color.

On construction, signals auto-assign colors based on their channel type and index:
- `LogicChannel`: Uses `LogicSignalColors[index() % 10]`
- `AnalogChannel`: Uses `AnalogSignalColors[index() % 8]`

**Sources:** [pv/data/signalbase.cpp:45-72](), [pv/data/signalbase.cpp:142-145](), [pv/data/signalbase.cpp:251-258]()

### Index and Identification

The `index_` field serves dual purposes:
- For hardware channels: Represents the device driver's channel index
- For logic channels specifically: Also represents the bit position in multi-bit logic samples

The `logic_bit_index()` method returns `index_` for `LogicChannel` types and `0` otherwise.

**Sources:** [pv/data/signalbase.cpp:182-198]()

### Enabled State

For hardware channels, the enabled state is delegated to the underlying `sigrok::Channel`:

```cpp
bool enabled() const {
    return (channel_) ? channel_->enabled() : true;
}
```

Generated signals (decode/math) are always considered enabled.

**Sources:** [pv/data/signalbase.cpp:164-175]()

## Signal Data Association

### Data Ownership Model

```mermaid
graph LR
    SB["SignalBase"]
    
    subgraph "Primary Data"
        DATA["data_<br/>(shared_ptr&lt;SignalData&gt;)"]
        L["Logic"]
        A["Analog"]
    end
    
    subgraph "Converted Data"
        CDATA["converted_data_<br/>(shared_ptr&lt;SignalData&gt;)"]
        CL["Logic (from A2L)"]
    end
    
    SB -->|owns| DATA
    SB -->|owns| CDATA
    DATA -->|dynamic_cast| L
    DATA -->|dynamic_cast| A
    CDATA --> CL
    
    LSEG["LogicSegment"]
    ASEG["AnalogSegment"]
    
    L --> LSEG
    A --> ASEG
    CL --> LSEG
```

Each `SignalBase` maintains two `SignalData` references:
- **`data_`**: Primary sample data acquired from hardware or generated
- **`converted_data_`**: Output from analog-to-logic conversion (if active)

**Sources:** [pv/data/signalbase.hpp:409-410](), [pv/data/signalbase.cpp:271-298]()

### Data Type Access

The `SignalBase` provides type-specific accessors that perform dynamic casts:

| Method | Returns | Behavior |
|--------|---------|----------|
| `analog_data()` | `shared_ptr<Analog>` | Returns `data_` cast to `Analog` |
| `logic_data()` | `shared_ptr<Logic>` | Returns converted logic data if A2L conversion active, otherwise `data_` |
| `data()` | `shared_ptr<SignalData>` | Returns raw `data_` pointer |

**Sources:** [pv/data/signalbase.cpp:309-336]()

### Data Connection and Signals

When `set_data()` is called, the `SignalBase` establishes Qt signal/slot connections to track data changes:

```cpp
connect(data.get(), SIGNAL(samples_cleared()),
    this, SLOT(on_samples_cleared()));
connect(data.get(), SIGNAL(samples_added(SharedPtrToSegment, uint64_t, uint64_t)),
    this, SLOT(on_samples_added(SharedPtrToSegment, uint64_t, uint64_t)));
```

For analog data specifically, it also monitors min/max value changes to update conversion thresholds dynamically.

**Sources:** [pv/data/signalbase.cpp:271-298]()

## Signal Groups

The `SignalGroup` class provides logical grouping of related signals:

```mermaid
classDiagram
    class SignalGroup {
        -deque~shared_ptr~SignalBase~~ signals_
        -QString name_
        +SignalGroup(QString name)
        +append_signal(shared_ptr~SignalBase~)
        +remove_signal(shared_ptr~SignalBase~)
        +signals() deque~shared_ptr~SignalBase~~
        +clear()
        +name() QString
    }
    
    class SignalBase {
        -SignalGroup* group_
        +set_group(SignalGroup*)
        +group() SignalGroup*
    }
    
    SignalGroup "1" o-- "*" SignalBase : contains
    SignalBase --> SignalGroup : group_
```

Groups are bidirectionally linked:
- `SignalGroup` maintains a collection of `SignalBase` shared pointers
- Each `SignalBase` has a raw pointer back to its containing group

When `append_signal()` is called, the group automatically calls `signal->set_group(this)` to establish the back-reference.

**Sources:** [pv/data/signalbase.hpp:67-84](), [pv/data/signalbase.cpp:77-117]()

## Conversion Support

`SignalBase` supports analog-to-logic conversion for `AnalogChannel` types:

| Conversion Type | Enum Value | Description |
|----------------|------------|-------------|
| `NoConversion` | 0 | No conversion active |
| `A2LConversionByThreshold` | 1 | Single threshold comparison |
| `A2LConversionBySchmittTrigger` | 2 | Dual-threshold hysteresis |

When a conversion is active:
- `converted_data_` contains a `Logic` instance with converted samples
- `logic_data()` returns `converted_data_` instead of `data_`
- A background thread (`conversion_thread_`) performs the conversion

The conversion system also supports presets for common voltage standards (CMOS, TTL) and dynamic threshold calculation based on signal min/max values.

**Sources:** [pv/data/signalbase.hpp:100-104](), [pv/data/signalbase.cpp:404-431](), [pv/data/signalbase.cpp:519-542]()

## Session Persistence

`SignalBase` implements `save_settings()` and `restore_settings()` for workspace file persistence:

### Saved Properties
- Signal name
- Enabled state
- Color (as RGBA value)
- Conversion type and options

### Restoration Handling
The restore process includes workarounds for platform-specific Qt serialization issues, particularly for `QColor` on macOS where the value may be stored as either a `QColor` object or a raw `uint32_t` RGBA value.

**Sources:** [pv/data/signalbase.cpp:565-624]()

## Data Container Classes

### Logic Class

The `Logic` class stores digital logic data:

```cpp
class Logic : public SignalData {
    unsigned int num_channels_;           // Number of logic channels
    deque<shared_ptr<LogicSegment>> segments_;  // Sample segments
    double samplerate_;                   // Samples per second
};
```

Key characteristics:
- Stores multiple channels in a single `Logic` instance
- Each segment represents a contiguous capture period
- Samplerate is inherited from segments on push

**Sources:** [pv/data/logic.hpp:39-81](), [pv/data/logic.cpp:33-93]()

### Analog Class

The `Analog` class stores continuous voltage measurements:

```cpp
class Analog : public SignalData {
    deque<shared_ptr<AnalogSegment>> segments_;  // Sample segments
    double samplerate_;                          // Samples per second
};
```

Unlike `Logic`, each `Analog` instance typically represents a single analog channel. The class emits a `min_max_changed()` signal when segments report updated value ranges.

**Sources:** [pv/data/analog.hpp:40-82](), [pv/data/analog.cpp:33-108]()

## Signal Lifecycle and Sample Data

```mermaid
sequenceDiagram
    participant Session
    participant SignalBase
    participant SignalData
    participant Segment
    
    Session->>SignalBase: Create with sigrok::Channel
    SignalBase->>SignalBase: Auto-assign color by index
    
    Session->>SignalData: Create Logic/Analog
    Session->>SignalBase: set_data(SignalData)
    SignalBase->>SignalData: Connect signals
    
    Session->>Segment: Create segment
    Session->>SignalData: push_segment()
    SignalData->>Segment: Connect completed signal
    
    Note over Session,Segment: Data acquisition in progress
    
    Segment->>SignalData: samples_added signal
    SignalData->>SignalBase: samples_added signal
    SignalBase->>SignalBase: on_samples_added()
    SignalBase-->>Session: samples_added (forwarded)
    
    Segment->>Segment: Mark complete
    Segment->>SignalData: completed signal
    SignalData->>SignalBase: segment_completed (via SignalData)
```

The signal propagation chain ensures that:
1. Segments notify their parent `SignalData` when samples are added
2. `SignalData` forwards notifications to associated `SignalBase` instances
3. `SignalBase` instances can trigger conversion processing and notify views

**Sources:** [pv/data/signalbase.cpp:271-298](), [pv/data/signalbase.cpp:886-917](), [pv/data/logic.cpp:46-54](), [pv/data/analog.cpp:39-47]()

---

# Page: Data Storage and Segments

# Data Storage and Segments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pv/data/analog.cpp](pv/data/analog.cpp)
- [pv/data/analog.hpp](pv/data/analog.hpp)
- [pv/data/analogsegment.cpp](pv/data/analogsegment.cpp)
- [pv/data/analogsegment.hpp](pv/data/analogsegment.hpp)
- [pv/data/logic.cpp](pv/data/logic.cpp)
- [pv/data/logic.hpp](pv/data/logic.hpp)
- [pv/data/logicsegment.cpp](pv/data/logicsegment.cpp)
- [pv/data/logicsegment.hpp](pv/data/logicsegment.hpp)
- [pv/data/segment.cpp](pv/data/segment.cpp)
- [pv/data/segment.hpp](pv/data/segment.hpp)
- [pv/data/signaldata.hpp](pv/data/signaldata.hpp)

</details>



## Purpose and Scope

This document describes the segment-based data storage architecture in PulseView, which handles efficient storage and retrieval of sample data from logic analyzers and oscilloscopes. The segment system provides chunked memory allocation, zoom-optimized data structures (mip-maps for logic signals, envelopes for analog signals), and efficient iteration mechanisms for accessing large datasets.

For information about the signal data model and how segments relate to SignalBase objects, see [Signal Data Model](#5.1). For signal processing operations on stored data, see [Signal Processing](#5.3).

---

## Architecture Overview

The storage system is organized hierarchically with `Segment` as the base class, specialized by `LogicSegment` and `AnalogSegment` for different signal types. Container classes (`Logic` and `Analog`) manage collections of segments representing different acquisition runs.

### Class Hierarchy

```mermaid
classDiagram
    class Segment {
        +uint32_t segment_id_
        +uint64_t sample_count_
        +double samplerate_
        +unsigned int unit_size_
        +deque~uint8_t*~ data_chunks_
        +uint64_t chunk_size_
        +append_samples(data, samples)
        +get_raw_samples(start, count, dest)
        +begin_sample_iteration(start) SegmentDataIterator*
        +free_unused_memory()
    }
    
    class LogicSegment {
        +MipMapLevel mip_map_[10]
        +append_payload(logic)
        +get_subsampled_edges(edges, start, end, min_length, sig_index)
        +get_unpacked_sample(index) uint64_t
        -append_payload_to_mipmap()
        -downsampleT~T~(in, out, len)
    }
    
    class AnalogSegment {
        +Envelope envelope_levels_[10]
        +float min_value_
        +float max_value_
        +append_interleaved_samples(data, count, stride)
        +get_envelope_section(s, start, end, min_length)
        -append_payload_to_envelope_levels()
    }
    
    class Logic {
        +unsigned int num_channels_
        +deque~shared_ptr~LogicSegment~~ segments_
        +push_segment(segment)
        +notify_samples_added(segment, start, end)
    }
    
    class Analog {
        +deque~shared_ptr~AnalogSegment~~ segments_
        +push_segment(segment)
        +notify_min_max_changed(min, max)
    }
    
    class SignalData {
        <<interface>>
        +segments() vector~shared_ptr~Segment~~
        +get_segment_count() uint32_t
        +max_sample_count() uint64_t
    }
    
    Segment <|-- LogicSegment
    Segment <|-- AnalogSegment
    SignalData <|-- Logic
    SignalData <|-- Analog
    Logic "1" *-- "0..*" LogicSegment
    Analog "1" *-- "0..*" AnalogSegment
```

**Sources:** [pv/data/segment.hpp:59-126](), [pv/data/logicsegment.hpp:51-153](), [pv/data/analogsegment.hpp:42-107](), [pv/data/logic.hpp:39-81](), [pv/data/analog.hpp:40-82](), [pv/data/signaldata.hpp:37-60]()

---

## Base Segment Class

The `Segment` class provides the foundation for storing sample data using a chunked allocation strategy that balances memory efficiency with allocation overhead.

### Chunked Memory Allocation

Sample data is stored in dynamically allocated chunks rather than a single contiguous buffer. This approach prevents large memory allocations that could fail and allows incremental growth.

**Key Parameters:**

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `MaxChunkSize` | 10 MiB | Maximum size of each allocated chunk |
| `chunk_size_` | `min(MaxChunkSize, (MaxChunkSize / unit_size_) * unit_size_)` | Actual chunk size aligned to sample boundaries |
| `unit_size_` | 1-8 bytes | Size of one sample in bytes |

```mermaid
graph LR
    subgraph "Segment Memory Layout"
        DC["data_chunks_<br/>deque&lt;uint8_t*&gt;"]
        C0["Chunk 0<br/>[10 MiB]"]
        C1["Chunk 1<br/>[10 MiB]"]
        C2["Chunk 2<br/>[partial]"]
        
        DC --> C0
        DC --> C1
        DC --> C2
        
        CC["current_chunk_<br/>uint8_t*"]
        CC -.-> C2
    end
    
    US["used_samples_<br/>samples in current chunk"]
    UNS["unused_samples_<br/>remaining capacity"]
    
    C2 --> US
    C2 --> UNS
```

**Sources:** [pv/data/segment.hpp:64](), [pv/data/segment.cpp:37](), [pv/data/segment.cpp:39-60]()

### Sample Append Operations

The `append_samples()` method handles bulk data insertion by filling the current chunk and allocating new chunks as needed.

**Algorithm:**

1. Calculate samples that fit in current chunk (`unused_samples_`)
2. Copy data using `memcpy` for maximum efficiency
3. When chunk is full, allocate new chunk with safety margin
4. Continue until all samples are stored

```mermaid
sequenceDiagram
    participant Client
    participant Segment
    participant CurrentChunk as "current_chunk_"
    participant DataChunks as "data_chunks_"
    
    Client->>Segment: append_samples(data, 150000)
    
    loop While remaining_samples > 0
        alt unused_samples_ >= remaining
            Segment->>CurrentChunk: memcpy(all remaining)
            Note over Segment: Update counters
        else unused_samples_ < remaining
            Segment->>CurrentChunk: memcpy(fill chunk)
            Segment->>Segment: new uint8_t[chunk_size_ + 7]
            Segment->>DataChunks: push_back(new chunk)
            Note over Segment: Reset used/unused counters
        end
    end
    
    Segment->>Segment: sample_count_ += 150000
```

**Sources:** [pv/data/segment.cpp:156-212]()

### Data Iterator Pattern

For efficient sequential access across multiple chunks, `Segment` provides an iterator pattern that maintains chunk boundaries internally.

**Iterator Structure:**

```cpp
struct SegmentDataIterator {
    uint64_t sample_index;   // Current sample number
    uint64_t chunk_num;      // Current chunk index
    uint64_t chunk_offs;     // Offset within chunk
    uint8_t* chunk;          // Pointer to current chunk
};
```

**Iterator Methods:**

| Method | Purpose |
|--------|---------|
| `begin_sample_iteration(start)` | Create iterator at sample position |
| `get_iterator_value(it)` | Get pointer to current sample |
| `get_iterator_valid_length(it)` | Get contiguous samples remaining in chunk |
| `continue_sample_iteration(it, increase)` | Advance iterator, crossing chunks if needed |
| `end_sample_iteration(it)` | Destroy iterator and allow memory optimization |

**Sources:** [pv/data/segment.hpp:54-57](), [pv/data/segment.cpp:258-310]()

### Memory Optimization

When acquisition completes, `free_unused_memory()` resizes the last chunk to eliminate unused capacity.

**Protection Mechanism:** The optimization is deferred if iterators are active (`iterator_count_ > 0`) to prevent dangling pointers. A flag (`mem_optimization_requested_`) ensures optimization occurs when the last iterator is destroyed.

**Sources:** [pv/data/segment.cpp:112-133](), [pv/data/segment.cpp:286-295]()

---

## LogicSegment: Mip-Map Optimization

`LogicSegment` extends `Segment` with a 10-level mip-map hierarchy that enables efficient edge detection at any zoom level without processing all samples.

### Mip-Map Structure

Each mip-map level stores downsampled data where each output sample represents the OR of XOR operations on `MipMapScaleFactor` (16) consecutive input samples. This captures any signal transitions within the downsampled region.

**Key Constants:**

| Constant | Value | Description |
|----------|-------|-------------|
| `ScaleStepCount` | 10 | Number of mip-map levels |
| `MipMapScalePower` | 4 | Power-of-2 scale between levels |
| `MipMapScaleFactor` | 16 | Samples per mip-map entry (2^4) |
| `MipMapDataUnit` | 64 KiB | Allocation granularity |

```mermaid
graph TD
    subgraph "LogicSegment Mip-Map Hierarchy"
        L0["Level 0: 1:16 downsampling<br/>mip_map_[0]"]
        L1["Level 1: 1:256 downsampling<br/>mip_map_[1]"]
        L2["Level 2: 1:4096 downsampling<br/>mip_map_[2]"]
        L9["Level 9: 1:68B downsampling<br/>mip_map_[9]"]
        
        RAW["Raw Sample Data<br/>(in Segment chunks)"]
        
        RAW -->|"downsampleT()"| L0
        L0 -->|"OR(XOR) 16 samples"| L1
        L1 -->|"OR(XOR) 16 samples"| L2
        L2 --> L9
    end
```

**Mip-Map Level Structure:**

```cpp
struct MipMapLevel {
    uint64_t length;        // Number of downsampled entries
    uint64_t data_length;   // Allocated memory size
    void *data;            // Downsampled sample data
};
```

**Sources:** [pv/data/logicsegment.hpp:58-70](), [pv/data/logicsegment.cpp:47-50]()

### Downsampling Algorithm

The `downsampleT<T>()` template function processes raw samples into mip-map level 0. Specialized implementations for `uint8_t`, `uint16_t`, etc., optimize by processing multiple samples per operation.

**Downsampling Formula:**

For each group of 16 samples, compute:
```
output = OR(sample[i] XOR sample[i-1]) for i in [0..15]
```

This captures any bit transitions in the group. A bit is set in the output if the corresponding signal changed at any point.

**Sources:** [pv/data/logicsegment.cpp:84-259](), [pv/data/logicsegment.cpp:631-715]()

### Edge Detection with Mip-Maps

The `get_subsampled_edges()` method uses mip-maps to efficiently find signal transitions at any zoom level without examining every sample.

**Algorithm Overview:**

1. **Determine minimum level:** Calculate which mip-map level matches the requested `min_length` (zoom factor)
2. **Fast-forward phase:** Scan coarser levels (higher numbers) while no transitions exist
3. **Zoom-in phase:** When transition detected, descend to finer levels to locate exact position
4. **Linear search:** At finest resolution, examine individual samples

```mermaid
flowchart TD
    Start["get_subsampled_edges(start, end, min_length, sig_index)"]
    CalcLevel["Calculate min_level<br/>from min_length"]
    FastForward["Fast-forward mode:<br/>Scan level N for changes"]
    HasChange{Change detected<br/>in mip-map block?}
    Ascend["Ascend to level N+1<br/>(coarser)"]
    Descend["Descend to level N-1<br/>(finer)"]
    AtMin{At min_level?}
    Linear["Linear search<br/>individual samples"]
    StoreEdge["Store edge<br/>in output vector"]
    Done["Return edges"]
    
    Start --> CalcLevel
    CalcLevel --> FastForward
    FastForward --> HasChange
    HasChange -->|No change| Ascend
    HasChange -->|Change found| Descend
    Ascend --> FastForward
    Descend --> AtMin
    AtMin -->|No| FastForward
    AtMin -->|Yes| Linear
    Linear --> StoreEdge
    StoreEdge --> Done
```

**Key Optimization:** The algorithm never processes more samples than necessary. At 1:1 zoom it examines all samples; at 1000:1 zoom it primarily uses high-level mip-maps.

**Sources:** [pv/data/logicsegment.cpp:406-573]()

### Sample Packing and Unpacking

For samples wider than standard types (e.g., 24-bit logic analyzers), `LogicSegment` provides `unpack_sample()` and `pack_sample()` utilities with platform-specific optimizations.

**On little-endian systems with unaligned access support:**
```cpp
return *(uint64_t*)ptr;  // Direct cast
```

**On other systems:**
```cpp
// Byte-by-byte assembly
value |= ((uint64_t)ptr[7]) << 56;
value |= ((uint64_t)ptr[6]) << 48;
// ... etc
```

**Sources:** [pv/data/logicsegment.cpp:261-333]()

---

## AnalogSegment: Envelope Optimization

`AnalogSegment` stores floating-point analog samples with a 10-level envelope hierarchy for efficient waveform rendering at any zoom level.

### Envelope Structure

Each envelope level stores min/max pairs representing the range of sample values within a downsampled region. This allows rendering accurate waveform outlines without fetching all individual samples.

**Key Constants:**

| Constant | Value | Description |
|----------|-------|-------------|
| `ScaleStepCount` | 10 | Number of envelope levels |
| `EnvelopeScalePower` | 4 | Power-of-2 scale between levels |
| `EnvelopeScaleFactor` | 16 | Samples per envelope entry |
| `EnvelopeDataUnit` | 64 KiB | Allocation granularity |

```cpp
struct EnvelopeSample {
    float min;  // Minimum value in range
    float max;  // Maximum value in range
};

struct Envelope {
    uint64_t length;           // Number of envelope entries
    uint64_t data_length;      // Allocated memory
    EnvelopeSample *samples;   // Min/max pairs
};
```

**Sources:** [pv/data/analogsegment.hpp:47-67](), [pv/data/analogsegment.cpp:46-49]()

### Envelope Generation

When samples are appended, `append_payload_to_envelope_levels()` builds the envelope hierarchy bottom-up.

**Level 0 Generation:** For each group of 16 consecutive samples:
```cpp
EnvelopeSample sub_sample = {
    *min_element(samples, samples + 16),
    *max_element(samples, samples + 16)
};
```

**Higher Level Generation:** Each higher level downsamples the previous level by combining 16 entries:
```cpp
sub_sample.min = min(all 16 min values);
sub_sample.max = max(all 16 max values);
```

```mermaid
graph TD
    subgraph "Envelope Level Generation"
        S["Raw Samples<br/>[s0, s1, ..., s15]"]
        E0["Envelope Level 0<br/>{min: min(s0..s15),<br/>max: max(s0..s15)}"]
        E1["Envelope Level 1<br/>{min: min(16 level-0 mins),<br/>max: max(16 level-0 maxs)}"]
        E2["Envelope Level 2"]
        
        S -->|"min_element()<br/>max_element()"| E0
        E0 -->|"min(16 entries)<br/>max(16 entries)"| E1
        E1 --> E2
    end
    
    MM["min_value_<br/>max_value_<br/>(global extrema)"]
    S -.->|"track during<br/>construction"| MM
```

**Global Min/Max Tracking:** During envelope construction, `min_value_` and `max_value_` are updated whenever new extrema are encountered. Changes trigger `owner_.notify_min_max_changed()` for UI updates.

**Sources:** [pv/data/analogsegment.cpp:171-267]()

### Envelope Retrieval

The `get_envelope_section()` method returns the appropriate envelope level for a given zoom factor.

**Parameters:**

| Parameter | Description |
|-----------|-------------|
| `start` | Start sample index |
| `end` | End sample index |
| `min_length` | Minimum distinguishable samples (zoom factor) |

**Algorithm:**

1. Calculate appropriate level: `min_level = floor(log(min_length) / log(16)) - 1`
2. Compute scale power: `scale_power = (min_level + 1) * 4`
3. Scale start/end indices: `start >>= scale_power`
4. Copy envelope samples from level

**Output Structure:**

```cpp
struct EnvelopeSection {
    uint64_t start;           // Starting sample (scaled)
    unsigned int scale;       // Samples per envelope entry (2^scale_power)
    uint64_t length;          // Number of envelope samples
    EnvelopeSample *samples;  // Min/max data
};
```

**Sources:** [pv/data/analogsegment.cpp:136-158](), [pv/data/analogsegment.hpp:53-59]()

---

## Data Container Classes

### Logic Container

The `Logic` class manages a collection of `LogicSegment` objects, each representing an acquisition segment or captured data segment.

**Key Responsibilities:**

- Store multiple logic segments in a deque
- Track overall sample rate
- Forward segment completion signals
- Notify observers of new samples

```mermaid
graph LR
    subgraph "Logic Data Container"
        L["Logic<br/>num_channels_: unsigned int<br/>samplerate_: double"]
        SEG["segments_<br/>deque&lt;shared_ptr&lt;LogicSegment&gt;&gt;"]
        LS1["LogicSegment<br/>segment_id: 0"]
        LS2["LogicSegment<br/>segment_id: 1"]
        LS3["LogicSegment<br/>segment_id: 2"]
        
        L --> SEG
        SEG --> LS1
        SEG --> LS2
        SEG --> LS3
    end
    
    SIG["Signals Emitted"]
    L -->|"samples_added()"| SIG
    L -->|"segment_completed()"| SIG
```

**Methods:**

| Method | Purpose |
|--------|---------|
| `push_segment(segment)` | Add new segment to collection |
| `logic_segments()` | Access segment deque |
| `notify_samples_added(segment, start, end)` | Emit signal for new data |
| `max_sample_count()` | Find longest segment |

**Sources:** [pv/data/logic.hpp:39-81](), [pv/data/logic.cpp:33-115]()

### Analog Container

The `Analog` class mirrors `Logic` but for analog segments, with additional min/max change notification.

**Additional Signals:**

- `min_max_changed(float min, float max)` - Emitted when global extrema change during sample append

**Sources:** [pv/data/analog.hpp:40-82](), [pv/data/analog.cpp:33-109]()

---

## Data Access Patterns

### Random Access

For fetching arbitrary sample ranges, use `get_raw_samples()` which handles chunk boundaries transparently.

**Example Usage:**

```cpp
// Fetch 1000 samples starting at index 50000
uint8_t buffer[1000 * unit_size];
segment->get_raw_samples(50000, 1000, buffer);
```

**Internal Logic:**

1. Calculate starting chunk: `chunk_num = (start * unit_size) / chunk_size`
2. Calculate offset within chunk: `chunk_offs = (start * unit_size) % chunk_size`
3. Copy data, spanning chunks if necessary
4. Advance to next chunk when current is exhausted

**Sources:** [pv/data/segment.cpp:228-256]()

### Sequential Access via Iterator

For processing large ranges, iterators minimize chunk boundary calculations.

**Example Pattern:**

```cpp
SegmentDataIterator* it = segment->begin_sample_iteration(start_sample);
while (samples_remaining > 0) {
    uint8_t* data_ptr = segment->get_iterator_value(it);
    uint64_t available = segment->get_iterator_valid_length(it);
    
    // Process up to 'available' contiguous samples
    uint64_t to_process = min(available, samples_remaining);
    process_samples(data_ptr, to_process);
    
    segment->continue_sample_iteration(it, to_process);
    samples_remaining -= to_process;
}
segment->end_sample_iteration(it);
```

**Efficiency:** The iterator caches chunk pointers and only recalculates on chunk transitions, making sequential access very efficient.

**Sources:** [pv/data/segment.cpp:258-310](), [pv/data/logicsegment.cpp:656-678]()

### Optimized Edge/Envelope Queries

For visualization, use the specialized query methods that leverage mip-maps/envelopes:

**LogicSegment:**
```cpp
vector<EdgePair> edges;
logic_segment->get_subsampled_edges(edges, start, end, min_length, sig_index);
// edges now contains only visible transitions
```

**AnalogSegment:**
```cpp
EnvelopeSection section;
analog_segment->get_envelope_section(section, start, end, min_length);
// section contains min/max envelopes for rendering
```

**Sources:** [pv/data/logicsegment.cpp:406-573](), [pv/data/analogsegment.cpp:136-158]()

---

## Memory Management

### Allocation Strategy

The chunked approach provides several benefits:

1. **Fragmentation Tolerance:** Works even when contiguous memory is unavailable
2. **Incremental Growth:** No reallocation/copying of existing data
3. **Bounded Allocations:** No single allocation exceeds 10 MiB
4. **Safety Margin:** Workaround for issue #1284 adds 7 extra bytes to each chunk

**Dummy Allocation Technique:** When allocating a new chunk, the code temporarily allocates and frees a dummy chunk to ensure sufficient memory is available, allowing graceful failure before corrupting existing data.

**Sources:** [pv/data/segment.cpp:184-203]()

### Completion and Optimization

When acquisition completes:

1. `Segment::set_complete()` marks segment as finished
2. `free_unused_memory()` is called to resize the last chunk
3. If iterators are active, optimization is deferred via `mem_optimization_requested_`
4. When last iterator is destroyed, deferred optimization executes

**Thread Safety:** All data access is protected by `recursive_mutex mutex_` to support concurrent readers and the acquisition thread.

**Sources:** [pv/data/segment.cpp:100-110](), [pv/data/segment.cpp:112-133]()

### Mip-Map and Envelope Reallocation

Both `LogicSegment` and `AnalogSegment` grow their mip-map/envelope arrays incrementally using `MipMapDataUnit` (64 KiB) and `EnvelopeDataUnit` (64 KiB) granularities.

**Reallocation Logic:**

```cpp
const uint64_t new_data_length = 
    ((length + DataUnit - 1) / DataUnit) * DataUnit;
if (new_data_length > current_data_length) {
    data = realloc(data, new_data_length * unit_size);
}
```

This reduces `realloc()` calls while avoiding large over-allocations.

**Sources:** [pv/data/logicsegment.cpp:615-629](), [pv/data/analogsegment.cpp:160-169]()

---

## Performance Characteristics

### Space Complexity

| Structure | Space Per Sample | Notes |
|-----------|------------------|-------|
| Raw logic data | `unit_size` bytes | 1-8 bytes depending on channel count |
| LogicSegment mip-maps | ~6% overhead | 10 levels, each 1/16th of previous |
| Raw analog data | 4 bytes (float) | Single-precision floating point |
| AnalogSegment envelopes | ~13% overhead | 10 levels of min/max pairs (8 bytes each) |

### Time Complexity

| Operation | Complexity | Notes |
|-----------|------------|-------|
| `append_samples()` | O(n) | Linear in sample count |
| `get_raw_samples()` | O(n) | Linear in sample count, few chunk lookups |
| `get_subsampled_edges()` | O(log(n)) to O(n) | Logarithmic when zoomed out, linear at 1:1 zoom |
| `get_envelope_section()` | O(1) | Direct index into appropriate level |
| Mip-map generation | O(n) | One pass per sample through all levels |
| Envelope generation | O(n) | One pass per sample through all levels |

**Sources:** Based on algorithmic analysis of [pv/data/segment.cpp](), [pv/data/logicsegment.cpp](), [pv/data/analogsegment.cpp]()

---

# Page: Signal Processing

# Signal Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pv/data/signalbase.cpp](pv/data/signalbase.cpp)
- [pv/data/signalbase.hpp](pv/data/signalbase.hpp)

</details>



## Purpose and Scope

This document describes PulseView's signal processing capabilities, specifically the analog-to-logic (A2L) conversion system that transforms analog voltage signals into digital logic levels. This functionality allows analog signals to be used with protocol decoders that require logic inputs.

For information about the signal data model and storage structures, see [Signal Data Model](#5.1). For details about math signals and expression-based signal generation, see [Math Signals](#5.4).

## Overview

PulseView provides real-time analog-to-logic conversion through the `SignalBase` class. This conversion runs in a dedicated background thread, processing analog samples in blocks and generating corresponding logic data. The conversion can be applied to any analog channel, enabling analog signals to be fed into protocol decoders that expect digital inputs.

The conversion system supports two main algorithms:
- **Threshold-based conversion**: Uses a single voltage threshold
- **Schmitt trigger conversion**: Uses dual thresholds with hysteresis

Both algorithms can use predefined voltage presets (for common logic families) or custom user-specified thresholds.

**Key Design Features:**
- Non-blocking conversion in a separate thread
- Incremental processing during ongoing acquisition
- Block-based processing for efficiency (4096 samples per block)
- Support for multiple segments
- Dynamic threshold calculation based on signal range

Sources: [pv/data/signalbase.hpp:100-104](), [pv/data/signalbase.cpp:73-74]()

## Conversion Types

### ConversionType Enumeration

```mermaid
graph TD
    CT["ConversionType Enum"]
    CT --> NC["NoConversion = 0<br/>No processing"]
    CT --> TH["A2LConversionByThreshold = 1<br/>Single threshold"]
    CT --> ST["A2LConversionBySchmittTrigger = 2<br/>Dual threshold with hysteresis"]
    
    TH --> THD["Compares analog value<br/>against single threshold"]
    ST --> STD["Uses lo_thr and hi_thr<br/>with state memory"]
```

**Threshold Conversion**

The threshold conversion compares each analog sample against a single voltage level. If the sample voltage exceeds the threshold, the output logic level is HIGH (1); otherwise, it is LOW (0).

This is the simpler conversion method but can be susceptible to noise around the threshold boundary, causing rapid oscillation between logic states.

**Schmitt Trigger Conversion**

The Schmitt trigger uses two thresholds (`lo_thr` and `hi_thr`) with hysteresis to provide noise immunity. The logic state transitions depend on both the current voltage and the previous state:
- Logic goes HIGH when voltage exceeds `hi_thr`
- Logic goes LOW when voltage drops below `lo_thr`
- Between the thresholds, the previous state is maintained

This provides a "dead zone" that filters out noise and prevents oscillation.

Sources: [pv/data/signalbase.hpp:100-104](), [pv/data/signalbase.cpp:662-688](), [pv/data/signalbase.cpp:690-723]()

## Conversion Presets

### Preset System

```mermaid
graph LR
    subgraph "ConversionPreset Enum"
        NP["NoPreset = -1<br/>Custom values"]
        DP["DynamicPreset = 0<br/>Calculated from signal"]
        P1["Preset 1<br/>1.8V CMOS"]
        P2["Preset 2<br/>3.3V CMOS"]
        P3["Preset 3<br/>5.0V CMOS"]
        P4["Preset 4<br/>TTL"]
    end
    
    NP --> UV["User specifies<br/>exact voltage(s)"]
    DP --> CALC["threshold = (min + max) / 2"]
    P1 --> V1["Threshold: 0.9V<br/>Schmitt: 0.3V/1.2V"]
    P2 --> V2["Threshold: 1.8V<br/>Schmitt: 0.7V/2.5V"]
    P3 --> V3["Threshold: 2.5V<br/>Schmitt: 1.3V/3.7V"]
    P4 --> V4["Threshold: 1.5V<br/>Schmitt: 0.8V/2.0V"]
```

The preset system provides quick access to standard logic family voltage levels without requiring users to know the exact threshold values:

| Preset | Threshold (V) | Schmitt Low (V) | Schmitt High (V) | Use Case |
|--------|---------------|-----------------|------------------|----------|
| Dynamic | (min+max)/2 | center - 15% | center + 15% | Auto-adapt to signal |
| 1.8V CMOS | 0.9 | 0.3 | 1.2 | 1.8V logic devices |
| 3.3V CMOS | 1.8 | 0.7 | 2.5 | 3.3V logic devices |
| 5.0V CMOS | 2.5 | 1.3 | 3.7 | 5.0V logic devices |
| TTL | 1.5 | 0.8 | 2.0 | TTL logic devices |

The **Dynamic Preset** (preset 0) automatically calculates thresholds based on the signal's observed minimum and maximum voltages. For threshold conversion, it uses the midpoint. For Schmitt trigger, it creates a 15% hysteresis margin around the center point.

Sources: [pv/data/signalbase.cpp:519-542](), [pv/data/signalbase.cpp:451-517]()

## Conversion Threading Model

### Thread Architecture

```mermaid
sequenceDiagram
    participant User
    participant SignalBase
    participant DelayTimer as "delayed_conversion_starter_"
    participant ConvThread as "conversion_thread_"
    participant AnalogSeg as "AnalogSegment"
    participant LogicSeg as "LogicSegment"

    User->>SignalBase: set_conversion_type(A2LConversionByThreshold)
    SignalBase->>SignalBase: stop existing conversion
    SignalBase->>SignalBase: create converted_data_ (Logic)
    SignalBase->>SignalBase: start_conversion()
    SignalBase->>ConvThread: spawn conversion_thread_proc()
    
    loop Conversion Loop
        ConvThread->>AnalogSeg: check sample_count
        alt Insufficient samples
            ConvThread->>ConvThread: wait on conversion_input_cond_
        else Sufficient samples
            ConvThread->>AnalogSeg: get_samples(block of 4096)
            ConvThread->>ConvThread: apply threshold/Schmitt
            ConvThread->>LogicSeg: append_payload()
            ConvThread->>SignalBase: emit samples_added()
        end
    end
    
    Note over AnalogSeg,SignalBase: When new samples arrive
    AnalogSeg->>SignalBase: samples_added signal
    SignalBase->>ConvThread: notify conversion_input_cond_
```

### Delayed Start Mechanism

The conversion system uses a 1-second delay timer (`delayed_conversion_starter_`) to avoid unnecessary restarts when settings are being adjusted. This timer is particularly useful when:
- The user is adjusting threshold values through a UI slider
- Multiple conversion options are being changed in quick succession
- The signal's min/max values are still stabilizing during acquisition

When `start_conversion(delayed_start=true)` is called, the timer resets. If the timer expires without being reset, conversion begins. This debouncing mechanism prevents CPU thrashing during interactive threshold adjustment.

Sources: [pv/data/signalbase.cpp:849-865](), [pv/data/signalbase.cpp:135-138]()

## Conversion Implementation

### Data Flow During Conversion

```mermaid
graph TB
    subgraph "Input: Analog Domain"
        AD["data_<br/>(Analog)"]
        AS["AnalogSegment"]
        ASAMP["float samples[]<br/>voltage values"]
    end
    
    subgraph "Conversion Process"
        CT["conversion_thread_proc()"]
        CSR["convert_single_segment_range()"]
        BLOCK["ConversionBlockSize = 4096"]
        
        subgraph "libsigrokcxx Conversion"
            PKT["sigrok::Analog packet"]
            CONV1["get_logic_via_threshold()"]
            CONV2["get_logic_via_schmitt_trigger()"]
        end
    end
    
    subgraph "Output: Logic Domain"
        CD["converted_data_<br/>(Logic)"]
        LS["LogicSegment"]
        LSAMP["uint8_t samples[]<br/>bit values"]
    end
    
    AD --> AS
    AS --> ASAMP
    ASAMP --> CT
    CT --> CSR
    CSR --> BLOCK
    BLOCK --> PKT
    PKT --> CONV1
    PKT --> CONV2
    CONV1 --> LSAMP
    CONV2 --> LSAMP
    LSAMP --> LS
    LS --> CD
    
    CD -.->|"Used by"| DEC["Protocol Decoders<br/>via logic_data()"]
```

### Block Processing

The conversion processes samples in blocks of 4096 samples (`ConversionBlockSize`) for efficiency. This block size balances:
- Memory allocation overhead
- Cache efficiency
- Responsiveness during live acquisition

The `convert_single_segment_range()` method handles the block-based processing:

**Processing Loop (Threshold Example):**
1. Read 4096 analog samples into `asamples[]` buffer
2. Create a `sigrok::Analog` packet wrapping the buffer
3. Call libsigrokcxx's `get_logic_via_threshold()` to convert the block
4. Append the converted logic data to the `LogicSegment`
5. Emit `samples_added()` signal for UI updates
6. Advance to next block

For the final partial block (less than 4096 samples), a new packet is created with the exact remaining sample count.

Sources: [pv/data/signalbase.cpp:632-733](), [pv/data/signalbase.cpp:662-688](), [pv/data/signalbase.cpp:690-723]()

### Threshold Value Determination

```mermaid
graph TD
    START["get_conversion_thresholds()"]
    START --> PRESET{"Check preset type"}
    
    PRESET -->|NoPreset| CUSTOM["Read from<br/>conversion_options_<br/>threshold_value<br/>threshold_value_low/high"]
    PRESET -->|DynamicPreset| DYN["Calculate from signal<br/>Threshold: (min + max) / 2<br/>Schmitt: center ± 15%"]
    PRESET -->|Preset 1-4| FIXED["Use fixed voltages<br/>from preset table"]
    
    CUSTOM --> RET["Return vector&lt;double&gt;"]
    DYN --> RET
    FIXED --> RET
```

The `get_conversion_thresholds()` method provides a unified interface for obtaining threshold values regardless of whether a preset or custom values are used. This abstraction allows the conversion code to work with threshold values without needing to understand the preset system.

**Dynamic Preset Calculation:**
- For threshold: `threshold = (min_value_ + max_value_) * 0.5`
- For Schmitt trigger:
  - `amplitude = max_value_ - min_value_`
  - `center = min_value_ + (amplitude / 2)`
  - `lo_thr = center - (amplitude * 0.15)`  // 15% below center
  - `hi_thr = center + (amplitude * 0.15)`  // 15% above center

The `min_value_` and `max_value_` are tracked by the underlying `AnalogSegment` and updated as samples arrive. When using the Dynamic preset, the conversion automatically restarts if these values change significantly.

Sources: [pv/data/signalbase.cpp:451-517](), [pv/data/signalbase.cpp:476-485](), [pv/data/signalbase.cpp:500-514]()

### Multi-Segment Handling

```mermaid
stateDiagram-v2
    [*] --> WaitingForSegment: conversion_thread_proc() starts
    WaitingForSegment --> ConvertingSegment: analog segment available
    
    ConvertingSegment --> ConvertingSegment: convert_single_segment()<br/>process blocks
    ConvertingSegment --> CheckComplete: segment complete?
    
    CheckComplete --> AdvanceSegment: yes, more segments exist
    CheckComplete --> WaitingForData: no, wait for more samples
    CheckComplete --> [*]: conversion_interrupt_
    
    AdvanceSegment --> CreateLogicSegment: create new LogicSegment
    CreateLogicSegment --> ConvertingSegment: process next segment
    
    WaitingForData --> ConvertingSegment: samples_added signal received
    WaitingForData --> [*]: conversion_interrupt_
```

The conversion thread handles multiple segments automatically during long acquisitions or when using segment-based triggering. When an analog segment is marked complete and additional segments exist, the thread:

1. Disconnects the `completed()` signal from the current analog segment
2. Increments `segment_id`
3. Retrieves the next `AnalogSegment` from the analog data
4. Creates a new `LogicSegment` with matching segment ID
5. Connects the new analog segment's `completed()` signal
6. Continues conversion on the new segment

This seamless segment transition ensures that conversions work correctly with PulseView's segment display modes.

Sources: [pv/data/signalbase.cpp:771-847](), [pv/data/signalbase.cpp:810-836]()

### Conversion Control Methods

**Key Methods in SignalBase:**

| Method | Purpose | Thread Safety |
|--------|---------|---------------|
| `set_conversion_type(ConversionType t)` | Changes conversion algorithm, restarts thread | Main thread |
| `start_conversion(bool delayed_start)` | Starts or schedules conversion thread | Main thread |
| `stop_conversion()` | Stops conversion thread gracefully | Main thread |
| `conversion_thread_proc()` | Main conversion loop | Conversion thread |
| `convert_single_segment()` | Processes one segment | Conversion thread |
| `convert_single_segment_range()` | Converts sample range | Conversion thread |

**Thread Synchronization:**
- `conversion_interrupt_` (atomic bool): Signals thread to stop
- `conversion_input_mutex_` + `conversion_input_cond_`: Wakes conversion thread when new samples arrive
- `delayed_conversion_starter_` (QTimer): Debounces conversion restarts

Sources: [pv/data/signalbase.cpp:849-865](), [pv/data/signalbase.cpp:876-883](), [pv/data/signalbase.cpp:771-847]()

## Integration with Signal Data Model

The conversion system integrates tightly with PulseView's data model:

**Data Storage:**
- Original analog data remains in `data_` member (type: `Analog`)
- Converted logic data stored in `converted_data_` member (type: `Logic`)
- The `logic_data()` method returns `converted_data_` when A2L conversion is active

**Signal Routing:**
```cpp
// From signalbase.cpp:317-331
shared_ptr<data::Logic> SignalBase::logic_data() const
{
    shared_ptr<Logic> result;
    
    if (((conversion_type_ == A2LConversionByThreshold) ||
        (conversion_type_ == A2LConversionBySchmittTrigger)))
        result = dynamic_pointer_cast<Logic>(converted_data_);
    else
        result = dynamic_pointer_cast<Logic>(data_);
    
    return result;
}
```

This design allows protocol decoders to transparently work with converted data: they call `logic_data()` and receive logic samples regardless of whether the underlying channel is truly logic or analog-with-conversion.

**Event Propagation:**
- Analog segment emits `samples_added()` → triggers `on_samples_added()` in SignalBase
- SignalBase notifies conversion thread via condition variable
- Conversion thread processes new samples and emits its own `samples_added()` signal
- This propagates to views and decoders for rendering/decoding updates

Sources: [pv/data/signalbase.cpp:317-331](), [pv/data/signalbase.cpp:893-908](), [pv/data/signalbase.cpp:910-917]()

## Configuration and Persistence

### Conversion Options Storage

Conversion settings are stored in a `map<QString, QVariant>` named `conversion_options_`:

**Common Option Keys:**
- `"preset"`: Integer preset ID (or -1 for custom)
- `"threshold_value"`: Custom threshold for single-threshold conversion
- `"threshold_value_low"`: Custom low threshold for Schmitt trigger
- `"threshold_value_high"`: Custom high threshold for Schmitt trigger

The `set_conversion_option()` method returns `true` if the value changed, allowing the UI to determine whether a restart is necessary.

### Settings Persistence

Conversion configuration is saved with session files:

```cpp
// From signalbase.cpp:565-579
void SignalBase::save_settings(QSettings &settings) const
{
    settings.setValue("conversion_type", (int)conversion_type_);
    settings.setValue("conv_options", (int)(conversion_options_.size()));
    
    int i = 0;
    for (auto& kvp : conversion_options_) {
        settings.setValue(QString("conv_option%1_key").arg(i), kvp.first);
        settings.setValue(QString("conv_option%1_value").arg(i), kvp.second);
        i++;
    }
}
```

This allows users to save workspace files (*.pvs) with conversion settings intact, preserving their analysis configuration across sessions.

Sources: [pv/data/signalbase.cpp:565-579](), [pv/data/signalbase.cpp:581-624](), [pv/data/signalbase.cpp:433-449]()

---

# Page: Math Signals

# Math Signals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [icons/math.svg](icons/math.svg)
- [pv/data/mathsignal.cpp](pv/data/mathsignal.cpp)
- [pv/data/mathsignal.hpp](pv/data/mathsignal.hpp)
- [pv/views/trace/mathsignal.cpp](pv/views/trace/mathsignal.cpp)
- [pv/views/trace/mathsignal.hpp](pv/views/trace/mathsignal.hpp)

</details>



## Purpose and Scope

Math Signals are computed analog signals that generate sample data based on user-defined mathematical expressions. Unlike hardware-sourced signals, Math Signals synthesize data by evaluating expressions that can reference other signals, perform arithmetic operations, use mathematical functions, and access historical sample values. This system enables signal processing, filtering, signal combination, and synthetic waveform generation within PulseView.

This page documents the math signal data model, expression evaluation system, sample generation pipeline, and user interface components. For information about the base signal abstraction, see [Signal Data Model](#5.1). For analog signal visualization, see [Signal Rendering](#7.2).

---

## Architecture Overview

The Math Signal system consists of two main components: a data layer class (`pv::data::MathSignal`) that handles expression parsing and sample generation, and a view layer class (`pv::views::trace::MathSignal`) that provides the user interface for configuring expressions.

**High-Level Component Structure:**

```mermaid
graph TB
    subgraph "Data Layer"
        MS["MathSignal<br/>(pv::data)"]
        EXPR["exprtk Expression<br/>Parser & Evaluator"]
        GTHREAD["Generation Thread<br/>generation_proc()"]
        SIGDATA["signal_data<br/>Input Signal Tracking"]
    end
    
    subgraph "View Layer"
        MSV["MathSignal<br/>(pv::views::trace)"]
        MED["MathEditDialog<br/>Expression Editor"]
        POPUP["Popup Form<br/>Quick Config"]
    end
    
    subgraph "Base Classes"
        SB["SignalBase"]
        AS["AnalogSignal"]
        ANALOG["Analog<br/>Data Container"]
        ASEG["AnalogSegment<br/>Sample Storage"]
    end
    
    subgraph "Input Sources"
        SIG1["SignalBase<br/>Input Signal 1"]
        SIG2["SignalBase<br/>Input Signal 2"]
        SIGN["SignalBase<br/>Input Signal N"]
    end
    
    MS --|extends| SB
    MSV --|extends| AS
    
    MS --> EXPR
    MS --> GTHREAD
    MS --> SIGDATA
    MS --> ANALOG
    ANALOG --> ASEG
    
    SIGDATA --> SIG1
    SIGDATA --> SIG2
    SIGDATA --> SIGN
    
    MSV --> MS
    MSV --> MED
    MSV --> POPUP
    
    GTHREAD --|generates| ASEG
    EXPR --|reads from| SIGDATA
```

**Sources:**
- [pv/data/mathsignal.hpp:63-144]()
- [pv/views/trace/mathsignal.hpp:44-94]()

---

## Core Data Model

### MathSignal Class

The `MathSignal` class extends `SignalBase` with the `MathChannel` type and implements analog data generation based on mathematical expressions. It manages the expression compilation, input signal tracking, and threaded sample generation.

**Key Responsibilities:**

| Responsibility | Implementation |
|---------------|----------------|
| Expression parsing | Uses exprtk library to compile user expressions |
| Signal resolution | Maps signal names in expressions to `SignalBase` instances |
| Sample generation | Produces analog samples by evaluating expression per sample |
| Thread management | Runs `generation_proc()` in separate thread |
| Error handling | Tracks and reports expression/signal errors |
| Settings persistence | Saves/restores expression and configuration |

**Class Structure:**

```mermaid
classDiagram
    class SignalBase {
        <<abstract>>
        +data_
        +channel_
        +enabled_
    }
    
    class MathSignal {
        -Session& session_
        -QString expression_
        -map~string,signal_data~ input_signals_
        -uint64_t custom_sample_rate_
        -uint64_t custom_sample_count_
        -bool use_custom_sample_rate_
        -bool use_custom_sample_count_
        -thread gen_thread_
        -atomic~bool~ gen_interrupt_
        -exprtk::symbol_table* exprtk_symbol_table_
        -exprtk::expression* exprtk_expression_
        -exprtk::parser* exprtk_parser_
        -fnc_sample* fnc_sample_
        +MathSignal(Session&)
        +get_expression() QString
        +set_expression(QString)
        +save_settings(QSettings&)
        +restore_settings(QSettings&)
        -begin_generation()
        -generation_proc()
        -generate_samples(uint32_t, uint64_t, int64_t) uint64_t
        -signal_from_name(string&) signal_data*
        -update_signal_sample(signal_data*, uint32_t, uint64_t)
        -get_working_sample_count(uint32_t) uint64_t
    }
    
    class signal_data {
        +shared_ptr~SignalBase~ sb
        +uint64_t sample_num
        +double sample_value
        +double* ref
    }
    
    class fnc_sample~T~ {
        -MathSignal& owner_
        -signal_data* sig_data
        +uint32_t current_segment
        +operator()(parameter_list_t) T
    }
    
    SignalBase <|-- MathSignal
    MathSignal o-- signal_data : input_signals_
    MathSignal o-- fnc_sample : fnc_sample_
    signal_data --> SignalBase : sb
    fnc_sample --> MathSignal : owner_
```

**Sources:**
- [pv/data/mathsignal.hpp:63-144]()
- [pv/data/mathsignal.cpp:93-114]()

---

## Expression System

### Expression Evaluation with exprtk

Math Signals use the [exprtk](https://github.com/ArashPartow/exprtk) library for expression parsing and evaluation. The library is configured with specific features disabled for security and performance:

- `exprtk_disable_rtl_io_file` - Disables file I/O functions
- `exprtk_disable_rtl_vecops` - Disables vector operations
- `exprtk_disable_caseinsensitivity` - Enables case-sensitive variables (allows both `t` and `T`)

**Sources:**
- [pv/data/mathsignal.hpp:23-25]()

### Built-in Variables and Constants

The expression environment provides several built-in variables that are automatically updated during sample generation:

| Variable | Type | Description |
|----------|------|-------------|
| `T` | Constant | Sampling interval (1 / sample_rate) |
| `t` | Variable | Current time in seconds for the sample being generated |
| `s` | Variable | Current sample number (integer) |
| `pi`, `e`, etc. | Constants | Standard mathematical constants from exprtk |

**Sources:**
- [pv/data/mathsignal.cpp:323-327]()
- [pv/views/trace/mathsignal.cpp:94-97]()

### Signal References

Expressions can reference other analog signals by name. When a signal name appears in an expression as a scalar variable, it is automatically resolved to the current sample value of that signal:

```
// Examples:
A0 * 2              // Double the amplitude of signal A0
A1 + A2             // Sum two signals
CH1 * sin(2*pi*1e6*t)  // Modulate CH1 with 1MHz sine
```

**Signal Resolution Process:**

```mermaid
graph TB
    PARSE["Expression Parse<br/>exprtk_parser_->compile()"]
    UNKNOWN["Extract Unknown Symbols<br/>exprtk_unknown_symbol_table_"]
    RESOLVE["For Each Unknown Symbol"]
    LOOKUP["signal_from_name(name)"]
    CHECK["Check if Signal Exists<br/>and has Analog Data"]
    CONNECT["Connect to Signal's<br/>samples_added() Signal"]
    ADDMAP["Add to input_signals_ Map<br/>with signal_data Struct"]
    ERROR["Set MATH_ERR_INVALID_SIGNAL"]
    LINKREF["Link ref Pointer to<br/>exprtk Variable"]
    
    PARSE --> UNKNOWN
    UNKNOWN --> RESOLVE
    RESOLVE --> LOOKUP
    LOOKUP --> CHECK
    CHECK -->|Valid| CONNECT
    CHECK -->|Invalid| ERROR
    CONNECT --> ADDMAP
    ADDMAP --> LINKREF
```

**Sources:**
- [pv/data/mathsignal.cpp:358-368]()
- [pv/data/mathsignal.cpp:500-540]()

### The sample() Function

The `sample()` function provides access to historical sample values from any signal:

**Signature:** `sample('signal_name', sample_number)`

**Implementation:**

The `fnc_sample` template class implements this custom exprtk function:

```mermaid
graph TB
    CALL["sample('A1', s-5) Called"]
    PARSE["Parse Parameters<br/>string_t signal_name<br/>scalar_t sample_num"]
    CACHE["Check sig_data Cache"]
    RESOLVE["signal_from_name(name)"]
    VALID["Check sample_num >= 0"]
    UPDATE["update_signal_sample()<br/>Fetch from AnalogSegment"]
    RETURN["Return sample_value"]
    RETZERO["Return 0"]
    
    CALL --> PARSE
    PARSE --> CACHE
    CACHE -->|Miss| RESOLVE
    CACHE -->|Hit| VALID
    RESOLVE --> VALID
    VALID -->|Valid| UPDATE
    VALID -->|Negative| RETZERO
    UPDATE --> RETURN
```

**Key Points:**

- Sample numbers are zero-based indices
- Requesting samples beyond segment bounds returns 0
- The function caches the `signal_data` pointer for performance
- Segment ID is tracked in `fnc_sample::current_segment`

**Sources:**
- [pv/data/mathsignal.cpp:49-90]()
- [pv/data/mathsignal.cpp:542-569]()

### Self-Reference Detection

If an expression references its own signal name, the system detects this and sets `generation_chunk_size_ = 1`. This ensures each sample is immediately available in the output segment before the next sample is generated, enabling recursive definitions like IIR filters:

```
// Example: Single-pole IIR low-pass filter
a * A4 + (1 - a) * sample('Math1', s - 1)
```

**Sources:**
- [pv/data/mathsignal.cpp:504-506]()
- [pv/data/mathsignal.cpp:417-420]()

---

## Sample Generation Pipeline

### Generation Thread Lifecycle

The `generation_proc()` method runs in a separate thread and continuously generates samples as input data becomes available:

```mermaid
stateDiagram-v2
    [*] --> WaitSampleRate: Thread Start
    WaitSampleRate --> CheckInterrupt: Sample Rate Valid
    WaitSampleRate --> WaitSampleRate: Rate = 1, Wait on gen_input_cond_
    CheckInterrupt --> [*]: gen_interrupt_ = true
    CheckInterrupt --> CreateSegment: Continue
    CreateSegment --> GenerateLoop: segment_id = 0
    GenerateLoop --> CalcWorkingSamples: Check Input Availability
    CalcWorkingSamples --> GenerateChunks: samples_to_process > 0
    CalcWorkingSamples --> CheckComplete: samples_to_process = 0
    GenerateChunks --> CallGenerate: Process Chunk
    CallGenerate --> NotifyConsumers: samples_added() Signal
    NotifyConsumers --> GenerateChunks: More to Process
    NotifyConsumers --> CheckComplete: Chunk Complete
    CheckComplete --> UpdateComplete: Update Segment Completeness
    UpdateComplete --> NextSegment: Segment Complete & More Exist
    UpdateComplete --> WaitInput: Not Complete
    NextSegment --> CreateSegment: segment_id++
    WaitInput --> GenerateLoop: Data Received / gen_input_cond_
    GenerateLoop --> [*]: gen_interrupt_ = true
```

**Thread Synchronization:**

| Mechanism | Purpose |
|-----------|---------|
| `gen_input_cond_` | Condition variable signaled when input data arrives |
| `input_mutex_` | Protects condition variable wait |
| `gen_interrupt_` | Atomic flag to stop thread gracefully |

**Sources:**
- [pv/data/mathsignal.cpp:430-498]()

### Sample Generation Process

The `generate_samples()` method evaluates the expression for each sample:

```mermaid
graph TB
    START["generate_samples(segment_id, start_sample, sample_count)"]
    SETUP["Setup:<br/>- Get AnalogSegment<br/>- Set fnc_sample segment<br/>- Allocate sample_data buffer"]
    LOOP["For i = 0 to sample_count"]
    UPDATETIME["exprtk_current_time_ = sample / rate<br/>exprtk_current_sample_ = current"]
    UPDATEINPUTS["For Each input_signals_:<br/>update_signal_sample()"]
    EVAL["value = exprtk_expression_->value()"]
    STORE["sample_data[i] = value"]
    CHECKCHUNK["generation_chunk_size_ == 1?"]
    BREAK["Break Loop<br/>(Self-reference detected)"]
    CONTINUE["Continue Loop"]
    APPEND["segment->append_interleaved_samples()"]
    CLEANUP["delete[] sample_data"]
    RETURN["Return sample count"]
    
    START --> SETUP
    SETUP --> LOOP
    LOOP --> UPDATETIME
    UPDATETIME --> UPDATEINPUTS
    UPDATEINPUTS --> EVAL
    EVAL --> STORE
    STORE --> CHECKCHUNK
    CHECKCHUNK -->|Yes| BREAK
    CHECKCHUNK -->|No| CONTINUE
    CONTINUE --> LOOP
    BREAK --> APPEND
    LOOP -->|Complete| APPEND
    APPEND --> CLEANUP
    CLEANUP --> RETURN
```

**Chunk Size Management:**

- Default: `ChunkLength = 256 * 1024` samples
- Reduced to 1 if self-reference detected
- Balances performance with feedback loop requirements

**Sources:**
- [pv/data/mathsignal.cpp:386-428]()
- [pv/data/mathsignal.cpp:46]()

### Working Sample Count Calculation

The `get_working_sample_count()` method determines how many samples can be generated based on input signal availability:

**Logic:**

1. If `use_custom_sample_count_` is true, return `custom_sample_count_` for segment 0 only
2. Otherwise, find the minimum sample count across all input signals for the given segment
3. If no input signals, use session's segment sample count

**Sources:**
- [pv/data/mathsignal.cpp:175-211]()

### Completeness Tracking

The `update_completeness()` method marks segments as complete when:

1. All input signals' segments are complete
2. The output has generated at least as many samples as the shortest input
3. If no inputs, the session is stopped and all session samples are generated

**Sources:**
- [pv/data/mathsignal.cpp:213-253]()

---

## Error Handling

Math Signals track errors through an error type enum and message string:

**Error Types:**

| Error Code | Constant | Meaning |
|-----------|----------|---------|
| 0 | `MATH_ERR_NONE` | No error |
| 1 | `MATH_ERR_EMPTY_EXPR` | Expression string is empty |
| 2 | `MATH_ERR_EXPRESSION` | Expression parsing/compilation failed |
| 3 | `MATH_ERR_INVALID_SIGNAL` | Referenced signal name doesn't exist or isn't analog |
| 4 | `MATH_ERR_ENABLE` | Input signal(s) are disabled |

**Error Reporting:**

```mermaid
graph LR
    ERROR["set_error(type, msg)"]
    STORE["Store error_type_<br/>Store error_message_"]
    LOG["qDebug() Log Error"]
    SIGNAL["Emit error_message_changed()"]
    
    ERROR --> STORE
    STORE --> LOG
    LOG --> SIGNAL
```

**Sources:**
- [pv/data/mathsignal.cpp:40-44]()
- [pv/data/mathsignal.cpp:165-173]()

---

## User Interface Components

### MathSignal Trace View Class

The `pv::views::trace::MathSignal` class extends `AnalogSignal` to provide math signal-specific UI controls:

```mermaid
graph TB
    AS["AnalogSignal<br/>(Base Trace View)"]
    MS["MathSignal<br/>(Trace View)"]
    POPUP["populate_popup_form()"]
    
    subgraph "Popup Form Widgets"
        EXPR["QLineEdit<br/>expression_edit_"]
        SCOUNT["QComboBox<br/>sample_count_cb_"]
        SRATE["QComboBox<br/>sample_rate_cb_"]
        EDITBTN["Edit Button<br/>Icons: math.svg"]
    end
    
    subgraph "Delayed Update Timers"
        EXPRTIMER["delayed_expr_updater_<br/>2000ms delay"]
    end
    
    DIALOG["MathEditDialog"]
    DATAMODEL["pv::data::MathSignal"]
    
    AS <|-- MS
    MS --> POPUP
    POPUP --> EXPR
    POPUP --> SCOUNT
    POPUP --> SRATE
    POPUP --> EDITBTN
    EXPR --> EXPRTIMER
    EXPRTIMER --> DATAMODEL
    EDITBTN --> DIALOG
    DIALOG --> DATAMODEL
```

**Key Features:**

- **Expression Quick Edit:** `QLineEdit` with 2-second delay timer before applying changes
- **Edit Button:** Opens full `MathEditDialog` for complex expressions
- **Sample Count/Rate:** Combo boxes for custom sampling parameters
- **Icon:** `math.svg` icon for visual identification

**Sources:**
- [pv/views/trace/mathsignal.hpp:70-94]()
- [pv/views/trace/mathsignal.cpp:290-358]()
- [icons/math.svg]()

### MathEditDialog - Expression Editor

The `MathEditDialog` provides a comprehensive expression editing interface with help documentation:

**Dialog Structure:**

```mermaid
graph TB
    DIALOG["MathEditDialog"]
    TABS["QTabWidget"]
    EDIT["QPlainTextEdit<br/>expr_edit_"]
    BTNS["QDialogButtonBox<br/>OK/Cancel"]
    
    subgraph "Help Pages"
        BASICS["Basics Tab<br/>Variables, Operators, Assignments"]
        FUNC1["Functions 1 Tab<br/>abs, avg, ceil, clamp, etc."]
        FUNC2["Functions 2 Tab<br/>log, max, min, pow, etc."]
        TRIG["Trigonometry Tab<br/>sin, cos, tan, etc."]
        LOGIC["Logic Tab<br/>and, or, not, xor"]
        CONTROL1["Flow Control 1 Tab<br/>if, switch, comparisons"]
        CONTROL2["Flow Control 2 Tab<br/>while, for, repeat"]
        EXAMPLES["Examples Tab<br/>Practical Examples with Copy Buttons"]
    end
    
    DIALOG --> TABS
    DIALOG --> EDIT
    DIALOG --> BTNS
    TABS --> BASICS
    TABS --> FUNC1
    TABS --> FUNC2
    TABS --> TRIG
    TABS --> LOGIC
    TABS --> CONTROL1
    TABS --> CONTROL2
    TABS --> EXAMPLES
```

**Example Expressions:**

The dialog includes pre-written examples users can copy:

| Example | Description |
|---------|-------------|
| `A1 * A2` | Product of two signals |
| `sin(1e6 * 2 * pi * t)` | 1MHz sine wave |
| Multi-line averaging | Average past 4 samples using loop |
| Frequency sweep | Linear chirp from 1Hz to 1MHz |
| IIR filter | Single-pole low-pass filter |

**Sources:**
- [pv/views/trace/mathsignal.hpp:44-67]()
- [pv/views/trace/mathsignal.cpp:46-77]()
- [pv/views/trace/mathsignal.cpp:80-287]()

---

## Settings Persistence

Math Signals save and restore their configuration through the `QSettings` mechanism:

**Saved Settings:**

| Setting Key | Data Type | Description |
|------------|-----------|-------------|
| `expression` | QString | The mathematical expression |
| `custom_sample_rate` | qulonglong | Custom sample rate value |
| `custom_sample_count` | qulonglong | Custom sample count value |
| `use_custom_sample_rate` | bool | Whether to use custom rate |
| `use_custom_sample_count` | bool | Whether to use custom count |

Plus all base `SignalBase` settings (name, color, enabled state, etc.)

**Sources:**
- [pv/data/mathsignal.cpp:121-151]()

---

## Integration with Session

Math Signals integrate with the session's data flow through several signal/slot connections:

**Event Connections:**

```mermaid
graph LR
    subgraph "Session Events"
        CAPSTATE["Session::capture_state_changed"]
        DATARX["Session::data_received"]
    end
    
    subgraph "Input Signal Events"
        SIGRX["SignalBase::analog_data::samples_added"]
        SIGCOMPLETE["SignalBase::analog_data::segment_completed"]
        SIGENABLED["SignalBase::enabled_changed"]
    end
    
    subgraph "MathSignal Slots"
        ONCAP["on_capture_state_changed()"]
        ONDATA["on_data_received()"]
        ONENABLED["on_enabled_changed()"]
    end
    
    subgraph "Actions"
        BEGIN["begin_generation()"]
        NOTIFY["gen_input_cond_.notify_one()"]
        CHECKERR["Check All Enabled / Set Error"]
    end
    
    CAPSTATE --> ONCAP
    ONCAP -->|Running| BEGIN
    ONCAP -->|Stopped| NOTIFY
    
    DATARX --> ONDATA
    SIGRX --> ONDATA
    SIGCOMPLETE --> ONDATA
    ONDATA --> NOTIFY
    
    SIGENABLED --> ONENABLED
    ONENABLED --> CHECKERR
```

**Connection Setup:**

- **Capture state:** Connected in constructor, triggers `begin_generation()` when capture starts
- **Data received:** Connected when `input_signals_` is empty (no inputs) or for each input signal
- **Enabled changes:** Connected for each input signal to detect when they're disabled

**Sources:**
- [pv/data/mathsignal.cpp:112-113]()
- [pv/data/mathsignal.cpp:377-382]()
- [pv/data/mathsignal.cpp:522-528]()
- [pv/data/mathsignal.cpp:590-616]()

---

## Implementation Notes

### Thread Safety

- `input_mutex_` and `gen_input_cond_` protect generation thread wait states
- `gen_interrupt_` is atomic for lock-free termination signaling
- Signal data access is safe because generation pauses when inputs aren't ready

### Memory Management

- **exprtk objects:** Manually managed with `new`/`delete` in `reset_generation()`
- **Sample buffers:** Allocated per chunk and deleted after appending to segment
- **Input signals map:** Uses `map<string, signal_data>` for name lookup

### Performance Considerations

- Chunk-based generation (256K samples default) reduces function call overhead
- Signal value caching in `signal_data` avoids redundant segment lookups
- Self-reference detection forces chunk size to 1 only when necessary

**Sources:**
- [pv/data/mathsignal.cpp:256-299]()
- [pv/data/mathsignal.cpp:401-425]()
- [pv/data/mathsignal.cpp:546-548]()

---

# Page: Protocol Decoding

# Protocol Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pv/data/decode/annotation.cpp](pv/data/decode/annotation.cpp)
- [pv/data/decode/annotation.hpp](pv/data/decode/annotation.hpp)
- [pv/data/decode/decoder.cpp](pv/data/decode/decoder.cpp)
- [pv/data/decode/decoder.hpp](pv/data/decode/decoder.hpp)
- [pv/data/decode/row.cpp](pv/data/decode/row.cpp)
- [pv/data/decode/row.hpp](pv/data/decode/row.hpp)
- [pv/data/decode/rowdata.cpp](pv/data/decode/rowdata.cpp)
- [pv/data/decode/rowdata.hpp](pv/data/decode/rowdata.hpp)
- [pv/data/decodesignal.cpp](pv/data/decodesignal.cpp)
- [pv/data/decodesignal.hpp](pv/data/decodesignal.hpp)
- [pv/views/trace/decodetrace.cpp](pv/views/trace/decodetrace.cpp)
- [pv/views/trace/decodetrace.hpp](pv/views/trace/decodetrace.hpp)

</details>



## Purpose and Scope

This document describes the protocol decoding subsystem in PulseView, which integrates with libsigrokdecode to analyze captured logic signals and extract higher-level protocol information. The decoder system transforms raw digital samples into human-readable annotations, supporting decoder stacking for layered protocols (e.g., SPI data → SD card commands).

For information about the underlying signal data model, see [Data Layer](#5). For details on how decoded annotations are rendered, see [DecodeTrace Rendering](#7.3) and [Tabular Decoder View](#7.4).

## System Architecture

The protocol decoding system consists of three major subsystems:

1. **DecodeSignal** - Coordinates the decoding process, manages decoder stack, and executes decoding threads
2. **Decoder Management** - Handles decoder instances, channel assignments, and options
3. **Annotation System** - Stores and provides access to decoded protocol data

### Core Components

```mermaid
graph TB
    subgraph "Signal Layer"
        SB1["SignalBase<br/>(Logic Channel)"]
        SB2["SignalBase<br/>(Logic Channel)"]
        LSEG["LogicSegment<br/>(Sample Data)"]
    end
    
    subgraph "DecodeSignal Coordination"
        DS["DecodeSignal<br/>(SignalBase subclass)"]
        CHANNELS["channels_<br/>vector&lt;DecodeChannel&gt;"]
        STACK["stack_<br/>vector&lt;shared_ptr&lt;Decoder&gt;&gt;"]
    end
    
    subgraph "Threading"
        LMUX["logic_mux_thread_<br/>Combines input signals"]
        DECODE["decode_thread_<br/>Runs libsigrokdecode"]
        LMDATA["logic_mux_data_<br/>Combined Logic"]
    end
    
    subgraph "libsigrokdecode Integration"
        SRDSESS["srd_session_<br/>(libsigrokdecode session)"]
        DECINST1["srd_decoder_inst*<br/>(Decoder 1)"]
        DECINST2["srd_decoder_inst*<br/>(Decoder 2)"]
    end
    
    subgraph "Output Storage"
        SEGMENTS["segments_<br/>deque&lt;DecodeSegment&gt;"]
        ANNROWS["annotation_rows<br/>map&lt;Row*, RowData&gt;"]
        ANNOTATIONS["annotations_<br/>deque&lt;Annotation&gt;"]
    end
    
    subgraph "Visualization"
        DTRACE["DecodeTrace<br/>(Trace subclass)"]
    end
    
    SB1 --> DS
    SB2 --> DS
    SB1 --> LSEG
    
    DS --> CHANNELS
    DS --> STACK
    DS --> LMUX
    DS --> DECODE
    
    CHANNELS --> LMUX
    LSEG --> LMUX
    LMUX --> LMDATA
    LMDATA --> DECODE
    
    STACK --> DECINST1
    STACK --> DECINST2
    
    DECODE --> SRDSESS
    SRDSESS --> DECINST1
    DECINST1 --> DECINST2
    
    DECINST1 --> SEGMENTS
    DECINST2 --> SEGMENTS
    SEGMENTS --> ANNROWS
    ANNROWS --> ANNOTATIONS
    
    DS --> DTRACE
    SEGMENTS --> DTRACE
```

Sources: [pv/data/decodesignal.hpp:93-280](), [pv/data/decodesignal.cpp:59-269]()

## DecodeSignal Class

`DecodeSignal` is a subclass of `SignalBase` that orchestrates the entire decoding process. It manages decoder instances, input channel assignments, threading, and output storage.

### Key Members

| Member | Type | Purpose |
|--------|------|---------|
| `stack_` | `vector<shared_ptr<Decoder>>` | Decoder stack (decoders execute in order) |
| `channels_` | `vector<DecodeChannel>` | Maps decoder input channels to signals |
| `srd_session_` | `srd_session*` | libsigrokdecode session handle |
| `logic_mux_data_` | `shared_ptr<Logic>` | Combined logic data for all assigned channels |
| `segments_` | `deque<DecodeSegment>` | Decoded output organized by segment |
| `decode_thread_` | `std::thread` | Background thread running libsigrokdecode |
| `logic_mux_thread_` | `std::thread` | Background thread combining input signals |

Sources: [pv/data/decodesignal.hpp:251-280]()

### Decoder Stacking

Decoders can be stacked such that the output of one decoder becomes the input to the next. This enables hierarchical protocol analysis (e.g., I²C → EEPROM data).

```mermaid
graph LR
    subgraph "Input Signals"
        SCL["SCL Signal"]
        SDA["SDA Signal"]
    end
    
    subgraph "Decoder Stack"
        DEC1["Decoder 1<br/>I²C Protocol"]
        DEC2["Decoder 2<br/>EEPROM<br/>(stacked on I²C)"]
    end
    
    subgraph "Output"
        ANN1["I²C Annotations<br/>(START, STOP, ACK)"]
        ANN2["EEPROM Annotations<br/>(READ, WRITE, Address)"]
    end
    
    SCL --> DEC1
    SDA --> DEC1
    DEC1 --> ANN1
    DEC1 -->|"I²C output stream"| DEC2
    DEC2 --> ANN2
```

Sources: [pv/data/decodesignal.cpp:95-124](), [pv/data/decodesignal.cpp:126-146]()

The `stack_decoder()` method adds a decoder to the stack:

```
void DecodeSignal::stack_decoder(const srd_decoder *decoder, bool restart_decode)
```

This method:
1. Creates a new `Decoder` instance wrapping the `srd_decoder`
2. Adds it to `stack_` vector
3. Updates channel list with the decoder's input channels
4. Attempts auto-assignment of signals to channels
5. Optionally restarts the decode process

Sources: [pv/data/decodesignal.cpp:95-124]()

## Channel Assignment System

Before decoding can begin, decoder input channels must be assigned to actual logic signals from the capture.

### DecodeChannel Structure

```mermaid
classDiagram
    class DecodeChannel {
        +uint16_t id
        +uint16_t bit_id
        +bool is_optional
        +shared_ptr~SignalBase~ assigned_signal
        +QString name
        +QString desc
        +int initial_pin_state
        +shared_ptr~Decoder~ decoder_
        +srd_channel* pdch_
    }
    
    class SignalBase {
        +logic_data()
    }
    
    class Decoder {
        +get_srd_decoder()
    }
    
    DecodeChannel --> SignalBase : assigned_signal
    DecodeChannel --> Decoder : decoder_
```

Sources: [pv/data/decode/decoder.hpp:80-90]()

### Auto-Assignment Algorithm

The `auto_assign_signals()` method attempts to automatically map decoder channels to available signals by name matching:

**Algorithm Steps:**
1. For each decoder channel without an assigned signal
2. Normalize channel name (lowercase, remove `-_.`)
3. Search all available signals for name matches
4. Select signal with best name match (most characters matched)
5. Ensure signal not already assigned to another channel

Sources: [pv/data/decodesignal.cpp:295-365]()

### Manual Assignment

Users can manually assign signals via `assign_signal()`:

```
void DecodeSignal::assign_signal(uint16_t channel_id, shared_ptr<const SignalBase> signal)
```

This triggers:
- Channel list update
- Logic mux data invalidation (requires re-muxing)
- Decode restart

Sources: [pv/data/decodesignal.cpp:367-385]()

## Threading Architecture

Protocol decoding uses a two-thread architecture to separate data preparation from actual decoding.

### Thread Communication

```mermaid
sequenceDiagram
    participant Main as Main Thread
    participant Mux as logic_mux_thread_
    participant Dec as decode_thread_
    participant SRD as libsigrokdecode
    
    Main->>Mux: begin_decode()
    Main->>Dec: begin_decode()
    
    loop Until input exhausted
        Mux->>Mux: mux_logic_samples()
        Mux->>Mux: Combine channels into<br/>logic_mux_data_
        Mux-->>Dec: decode_input_cond_.notify_one()
        
        Dec->>Dec: Wait for new data
        Dec->>Dec: decode_data()
        Dec->>SRD: srd_session_send()
        SRD-->>Dec: annotation_callback()
        Dec->>Dec: Store to segments_
    end
    
    Mux->>Mux: Mark segment complete
    Dec->>Dec: Finalize decoding
    Dec-->>Main: decode_finished()
```

Sources: [pv/data/decodesignal.cpp:206-269](), [pv/data/decodesignal.cpp:1208-1290]()

### Logic Mux Thread

The `logic_mux_proc()` method runs in `logic_mux_thread_` and combines multiple input signals into a single unified logic stream.

**Purpose:** Each assigned signal may have samples stored separately (different `LogicSegment` instances). The mux thread combines them into a single `Logic` object where each sample contains bits from all channels.

**Process:**
1. Wait for input data availability
2. Create output `LogicSegment` with appropriate unit size
3. For each chunk of samples (256KB chunks):
   - Extract samples from each input signal
   - Bit-pack them into output format
   - Append to `logic_mux_data_`
4. Notify decode thread of new data

Sources: [pv/data/decodesignal.cpp:1208-1290](), [pv/data/decodesignal.cpp:1119-1206]()

### Decode Thread

The `decode_proc()` method runs in `decode_thread_` and feeds data to libsigrokdecode.

**Process:**
1. Wait for muxed logic data
2. Create/configure `srd_session` and decoder instances
3. For each chunk of decoded data:
   - Call `decode_data()` to feed samples to libsigrokdecode
   - libsigrokdecode calls annotation callbacks
   - Callbacks store annotations in `DecodeSegment`
4. Handle segment transitions
5. Signal decode completion

Sources: [pv/data/decodesignal.cpp:1293-1424](), [pv/data/decodesignal.cpp:1450-1596]()

### Synchronization Primitives

| Primitive | Purpose |
|-----------|---------|
| `decode_interrupt_` | Atomic flag to stop decode thread |
| `logic_mux_interrupt_` | Atomic flag to stop mux thread |
| `decode_input_cond_` | Notifies decode thread of new mux data |
| `decode_pause_cond_` | Implements pause/resume functionality |
| `output_mutex_` | Protects `segments_` during annotation storage |

Sources: [pv/data/decodesignal.hpp:268-273]()

## libsigrokdecode Integration

PulseView interfaces with libsigrokdecode through the `srd_session` API.

### Session Management

```mermaid
graph TB
    DS["DecodeSignal"]
    
    subgraph "Session Lifecycle"
        START["start_srd_session()"]
        RUN["decode_proc()"]
        TERM["terminate_srd_session()"]
        STOP["stop_srd_session()"]
    end
    
    subgraph "libsigrokdecode"
        CREATE["srd_session_new()"]
        INST["srd_inst_new()"]
        SEND["srd_session_send()"]
        DESTROY["srd_session_destroy()"]
    end
    
    DS --> START
    START --> CREATE
    START --> INST
    
    START --> RUN
    RUN --> SEND
    SEND -->|callbacks| DS
    
    DS --> TERM
    TERM --> DESTROY
    
    DS --> STOP
    STOP --> DESTROY
```

Sources: [pv/data/decodesignal.cpp:1426-1448](), [pv/data/decodesignal.cpp:1598-1620](), [pv/data/decodesignal.cpp:1622-1637]()

### Callback Registration

libsigrokdecode invokes callbacks when decoders produce output:

**Annotation Callback:**
```
static void annotation_callback(srd_proto_data *pdata, void *decode_signal)
```

Called when a decoder outputs an annotation. The callback:
1. Extracts annotation data from `pdata`
2. Creates `Annotation` object
3. Stores in appropriate `RowData` within `DecodeSegment`
4. Emits `new_annotations()` signal

Sources: [pv/data/decodesignal.cpp:1639-1710]()

**Binary Callback:**
```
static void binary_callback(srd_proto_data *pdata, void *decode_signal)
```

Called when a decoder outputs binary data. Stores data chunks in `DecodeBinaryClass` structures.

Sources: [pv/data/decodesignal.cpp:1712-1768]()

**Logic Output Callback:**
```
static void logic_output_callback(srd_proto_data *pdata, void *decode_signal)
```

Called when a decoder produces logic output (for feeding to stacked decoders or creating output signals).

Sources: [pv/data/decodesignal.cpp:1770-1851]()

## Decoder Class Hierarchy

The `Decoder` class wraps `srd_decoder` instances from libsigrokdecode and manages their configuration and output.

```mermaid
classDiagram
    class Decoder {
        -srd_decoder* srd_decoder_
        -uint8_t stack_level_
        -bool visible_
        -vector~DecodeChannel*~ channels_
        -deque~Row~ rows_
        -deque~AnnotationClass~ ann_classes_
        -map~string,GVariant*~ options_
        -srd_decoder_inst* decoder_inst_
        
        +get_srd_decoder()
        +get_stack_level()
        +visible()
        +channels()
        +set_channels()
        +options()
        +set_option()
        +have_required_channels()
        +create_decoder_inst()
        +get_rows()
        +ann_classes()
    }
    
    class Row {
        -uint32_t index_
        -Decoder* decoder_
        -srd_decoder_annotation_row* srd_row_
        -bool visible_
        -QColor color_
        
        +title()
        +visible()
        +ann_classes()
        +get_class_color()
    }
    
    class AnnotationClass {
        +size_t id
        +char* name
        +char* description
        +Row* row
        -bool visible_
        
        +visible()
        +set_visible()
    }
    
    Decoder "1" *-- "*" Row : rows_
    Decoder "1" *-- "*" AnnotationClass : ann_classes_
    AnnotationClass --> Row : row
```

Sources: [pv/data/decode/decoder.hpp:106-170](), [pv/data/decode/row.hpp:45-91](), [pv/data/decode/decoder.hpp:57-78]()

### Decoder Initialization

When a `Decoder` is constructed, it queries the `srd_decoder` for its annotation classes, rows, and binary output classes:

**Annotation Classes:** Each decoder defines annotation types (e.g., "start-bit", "data", "stop-bit"). These are queried from `dec->annotations`.

**Rows:** Decoders organize annotation classes into rows for display. Queried from `dec->annotation_rows`. If no rows are defined, a fallback row containing all classes is created.

**Binary Classes:** Output types for binary data, queried from `dec->binary`.

Sources: [pv/data/decode/decoder.cpp:61-109]()

### Decoder Instance Creation

The `create_decoder_inst()` method instantiates an `srd_decoder_inst` within a libsigrokdecode session:

**Steps:**
1. Convert options map to GHashTable
2. Call `srd_inst_new()` to create instance
3. Map channels using `srd_inst_channel_set_all()`
4. Set initial pin states with `srd_inst_initial_pins_set_all()`

Sources: [pv/data/decode/decoder.cpp:197-245]()

## Annotation Storage System

Decoded annotations are stored in a hierarchical structure: `DecodeSegment` → `RowData` → `Annotation`.

### Storage Hierarchy

```mermaid
graph TB
    subgraph "DecodeSignal"
        SEGMENTS["segments_<br/>deque&lt;DecodeSegment&gt;"]
    end
    
    subgraph "DecodeSegment [segment_id]"
        ANNROWS["annotation_rows<br/>map&lt;const Row*, RowData&gt;"]
        BINCLASS["binary_classes<br/>vector&lt;DecodeBinaryClass&gt;"]
        ALLANN["all_annotations<br/>deque&lt;const Annotation*&gt;"]
        SAMPLERATE["samplerate"]
        STARTTIME["start_time"]
    end
    
    subgraph "RowData (per Row)"
        ANNS["annotations_<br/>deque&lt;Annotation&gt;"]
        TEXTS["ann_texts_<br/>unordered_map&lt;QString,vector&lt;QString&gt;&gt;"]
    end
    
    subgraph "Annotation"
        STARTSAMP["start_sample_"]
        ENDSAMP["end_sample_"]
        TEXTPTR["texts_*"]
        CLASSID["ann_class_id_"]
    end
    
    SEGMENTS --> ANNROWS
    SEGMENTS --> BINCLASS
    SEGMENTS --> ALLANN
    ANNROWS --> ANNS
    ANNS --> STARTSAMP
    ANNS --> ENDSAMP
    ANNS --> TEXTPTR
    ANNS --> CLASSID
    TEXTPTR --> TEXTS
```

Sources: [pv/data/decodesignal.hpp:78-91](), [pv/data/decode/rowdata.hpp:53-81](), [pv/data/decode/annotation.hpp:41-77]()

### DecodeSegment Structure

Each capture segment (continuous acquisition period) has a corresponding `DecodeSegment`:

```cpp
struct DecodeSegment {
    map<const Row*, RowData> annotation_rows;
    pv::util::Timestamp start_time;
    double samplerate;
    int64_t samples_decoded_incl, samples_decoded_excl;
    vector<DecodeBinaryClass> binary_classes;
    deque<const Annotation*> all_annotations;
};
```

Sources: [pv/data/decodesignal.hpp:78-91]()

### RowData Class

`RowData` manages annotations for a single row within a segment. It maintains:

- `annotations_`: Sorted deque of `Annotation` objects
- `ann_texts_`: Deduplicated storage for annotation text strings

The `emplace_annotation()` method handles annotation insertion while maintaining sort order by start sample.

Sources: [pv/data/decode/rowdata.cpp:103-155]()

### Annotation Class

The `Annotation` class represents a single decoded protocol element:

```cpp
class Annotation {
    uint64_t start_sample_;
    uint64_t end_sample_;
    const vector<QString>* texts_;  // Pointer into RowData::ann_texts_
    uint32_t ann_class_id_;
    const RowData* data_;
};
```

**Text Storage:** Instead of duplicating text strings, annotations point to deduplicated strings in `RowData::ann_texts_`. The longest text is used as the deduplication key.

Sources: [pv/data/decode/annotation.hpp:41-77](), [pv/data/decode/annotation.cpp:35-65]()

## Annotation Retrieval

The `get_annotation_subset()` methods provide filtered access to annotations:

```
void get_annotation_subset(deque<const Annotation*> &dest, 
                           const Row* row,
                           uint32_t segment_id,
                           uint64_t start_sample, 
                           uint64_t end_sample) const
```

**Filtering:**
1. Sample range: Only annotations overlapping `[start_sample, end_sample]`
2. Row visibility: Respects `Row::visible()` setting
3. Class visibility: Respects `AnnotationClass::visible()` setting

Sources: [pv/data/decodesignal.cpp:582-609](), [pv/data/decode/rowdata.cpp:56-96]()

## Decode State Management

The decoding process can be controlled with several methods:

| Method | Purpose |
|--------|---------|
| `begin_decode()` | Start/restart decoding from beginning |
| `reset_decode()` | Stop all threads, clear segments |
| `pause_decode()` | Temporarily suspend decoding |
| `resume_decode()` | Continue paused decoding |

Sources: [pv/data/decodesignal.cpp:206-269](), [pv/data/decodesignal.cpp:166-204](), [pv/data/decodesignal.cpp:271-283]()

### Decode Progress Tracking

Two key metrics track decode progress:

**Working Sample Count:**
```
int64_t get_working_sample_count(uint32_t segment_id)
```
Returns the number of samples available for decoding (minimum across all assigned input signals).

Sources: [pv/data/decodesignal.cpp:483-512]()

**Decoded Sample Count:**
```
int64_t get_decoded_sample_count(uint32_t segment_id, bool include_processing)
```
Returns number of samples processed by decoders. If `include_processing=true`, includes samples currently being decoded.

Sources: [pv/data/decodesignal.cpp:514-530]()

## Settings Persistence

DecodeSignal can save and restore its configuration to QSettings.

### Saved State

- Decoder stack (decoder IDs, visibility, stack order)
- Decoder options (only non-default values)
- Row visibility per decoder
- Annotation class visibility per decoder
- Channel assignments (by signal name)
- Initial pin states

Sources: [pv/data/decodesignal.cpp:750-828](), [pv/data/decodesignal.cpp:831-938]()

### Restoration Process

1. Load decoder list from settings
2. Create `Decoder` instances for each saved decoder
3. Restore decoder options
4. Restore row/class visibility
5. Restore channel assignments by matching signal names
6. Trigger decode start

Sources: [pv/data/decodesignal.cpp:831-938]()

---

# Page: DecodeSignal Architecture

# DecodeSignal Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pv/data/decode/decoder.cpp](pv/data/decode/decoder.cpp)
- [pv/data/decode/decoder.hpp](pv/data/decode/decoder.hpp)
- [pv/data/decode/row.cpp](pv/data/decode/row.cpp)
- [pv/data/decode/row.hpp](pv/data/decode/row.hpp)
- [pv/data/decodesignal.cpp](pv/data/decodesignal.cpp)
- [pv/data/decodesignal.hpp](pv/data/decodesignal.hpp)
- [pv/views/trace/decodetrace.cpp](pv/views/trace/decodetrace.cpp)
- [pv/views/trace/decodetrace.hpp](pv/views/trace/decodetrace.hpp)

</details>



## Purpose and Scope

This document describes the architecture of the `DecodeSignal` class and its associated systems. `DecodeSignal` is responsible for orchestrating protocol decoding by interfacing with libsigrokdecode, managing decoder stacks, multiplexing input logic channels, and storing decoded annotations. 

For information about how decoded annotations are visualized in the trace view, see [DecodeTrace Rendering](#7.3). For details on annotation data structures and storage, see [Annotation System](#6.3). For decoder management UI, see [Decoder Management](#6.2).

---

## High-Level Architecture

The `DecodeSignal` architecture consists of three primary subsystems: input channel management, dual-threaded data processing (logic muxing and decoding), and output storage/visualization.

```mermaid
graph TB
    subgraph "Input Layer"
        SB1["SignalBase\n(Logic Channel 1)"]
        SB2["SignalBase\n(Logic Channel 2)"]
        SBN["SignalBase\n(Logic Channel N)"]
    end
    
    subgraph "DecodeSignal Core"
        DS["DecodeSignal\n(SignalBase subclass)"]
        CHANNELS["channels_\nvector<DecodeChannel>"]
        STACK["stack_\nvector<Decoder>"]
    end
    
    subgraph "Logic Mux Thread"
        LMUX_THREAD["logic_mux_thread_\nstd::thread"]
        LMUX_PROC["logic_mux_proc()"]
        LMUX_DATA["logic_mux_data_\nshared_ptr<Logic>"]
    end
    
    subgraph "Decode Thread"
        DEC_THREAD["decode_thread_\nstd::thread"]
        DEC_PROC["decode_proc()"]
        SRD_SESS["srd_session_\nlibsigrokdecode"]
    end
    
    subgraph "Output Storage"
        SEGMENTS["segments_\ndeque<DecodeSegment>"]
        ROWDATA["RowData\nper Row"]
        ANNS["Annotations"]
    end
    
    subgraph "Visualization"
        DTRACE["DecodeTrace"]
    end
    
    SB1 --> CHANNELS
    SB2 --> CHANNELS
    SBN --> CHANNELS
    
    CHANNELS --> DS
    STACK --> DS
    
    DS --> LMUX_THREAD
    LMUX_THREAD --> LMUX_PROC
    LMUX_PROC --> LMUX_DATA
    
    LMUX_DATA --> DEC_THREAD
    DEC_THREAD --> DEC_PROC
    DEC_PROC --> SRD_SESS
    
    SRD_SESS -.->|"annotation_callback()"| SEGMENTS
    SEGMENTS --> ROWDATA
    ROWDATA --> ANNS
    
    DS --> DTRACE
    SEGMENTS --> DTRACE
```

**Sources:** [pv/data/decodesignal.hpp:93-280](), [pv/data/decodesignal.cpp:59-269]()

---

## Core Classes

### DecodeSignal

`DecodeSignal` is the central orchestrator that inherits from `SignalBase` and manages the entire protocol decoding pipeline.

| Member | Type | Purpose |
|--------|------|---------|
| `stack_` | `vector<shared_ptr<Decoder>>` | Ordered list of decoders in the stack |
| `channels_` | `vector<DecodeChannel>` | Input channel assignments for all decoders |
| `srd_session_` | `srd_session*` | libsigrokdecode session handle |
| `logic_mux_data_` | `shared_ptr<Logic>` | Combined logic data from input channels |
| `segments_` | `deque<DecodeSegment>` | Decoded annotation data per segment |
| `decode_thread_` | `std::thread` | Thread running `decode_proc()` |
| `logic_mux_thread_` | `std::thread` | Thread running `logic_mux_proc()` |
| `output_logic_` | `map<const srd_decoder*, shared_ptr<Logic>>` | Logic output from decoders |

**Sources:** [pv/data/decodesignal.hpp:93-280]()

### Decoder

The `Decoder` class wraps a libsigrokdecode decoder instance and manages its configuration, channels, and annotation rows.

| Member | Type | Purpose |
|--------|------|---------|
| `srd_decoder_` | `const srd_decoder*` | libsigrokdecode decoder definition |
| `stack_level_` | `uint8_t` | Position in decoder stack (0 = first) |
| `channels_` | `vector<DecodeChannel*>` | Assigned input channels |
| `rows_` | `deque<Row>` | Annotation rows defined by this decoder |
| `ann_classes_` | `deque<AnnotationClass>` | Annotation classes (types) |
| `options_` | `map<string, GVariant*>` | Decoder-specific options |
| `decoder_inst_` | `srd_decoder_inst*` | libsigrokdecode decoder instance |

**Sources:** [pv/data/decode/decoder.hpp:106-170](), [pv/data/decode/decoder.cpp:61-110]()

### DecodeChannel

A structure representing the assignment of an input signal to a decoder channel.

| Field | Type | Purpose |
|-------|------|---------|
| `id` | `uint16_t` | Global channel ID in the stack |
| `bit_id` | `uint16_t` | Bit position within muxed sample |
| `is_optional` | `bool` | Whether channel is optional |
| `assigned_signal` | `shared_ptr<const SignalBase>` | Input signal assignment |
| `initial_pin_state` | `int` | Initial logic level |
| `decoder_` | `shared_ptr<Decoder>` | Decoder owning this channel |
| `pdch_` | `const srd_channel*` | libsigrokdecode channel definition |

**Sources:** [pv/data/decode/decoder.hpp:80-90]()

### DecodeSegment

A structure containing all decoded data for one input data segment.

| Field | Type | Purpose |
|-------|------|---------|
| `annotation_rows` | `map<const Row*, RowData>` | Annotations organized by row |
| `start_time` | `pv::util::Timestamp` | Segment start time |
| `samplerate` | `double` | Sample rate for this segment |
| `samples_decoded_incl` | `int64_t` | Samples decoded (including in-progress) |
| `samples_decoded_excl` | `int64_t` | Samples decoded (completed only) |
| `binary_classes` | `vector<DecodeBinaryClass>` | Binary data output |
| `all_annotations` | `deque<const Annotation*>` | All annotations in order |

**Sources:** [pv/data/decodesignal.hpp:78-91]()

---

## Threading Architecture

`DecodeSignal` uses a dual-threaded architecture to separate channel multiplexing from protocol decoding.

```mermaid
graph LR
    subgraph "Main Thread"
        BEGIN["begin_decode()"]
        ASSIGN["assign_signal()"]
    end
    
    subgraph "Logic Mux Thread"
        LMUX_PROC["logic_mux_proc()"]
        MUX_SAMPLES["mux_logic_samples()"]
        LMUX_NOTIFY["notify decode thread"]
    end
    
    subgraph "Decode Thread"
        DEC_PROC["decode_proc()"]
        DEC_DATA["decode_data()"]
        SRD["srd_session_send()"]
        CALLBACKS["annotation_callback()\nbinary_callback()\nlogic_output_callback()"]
    end
    
    subgraph "Synchronization"
        LMUX_COND["logic_mux_cond_"]
        DEC_COND["decode_input_cond_"]
        LMUX_INT["logic_mux_interrupt_"]
        DEC_INT["decode_interrupt_"]
    end
    
    BEGIN --> LMUX_PROC
    BEGIN --> DEC_PROC
    ASSIGN --> LMUX_INT
    
    LMUX_PROC --> MUX_SAMPLES
    MUX_SAMPLES --> LMUX_NOTIFY
    LMUX_NOTIFY --> DEC_COND
    
    DEC_COND --> DEC_PROC
    DEC_PROC --> DEC_DATA
    DEC_DATA --> SRD
    SRD --> CALLBACKS
    
    LMUX_COND -.-> LMUX_PROC
    DEC_COND -.-> DEC_PROC
```

**Sources:** [pv/data/decodesignal.cpp:206-269](), [pv/data/decodesignal.cpp:1208-1290]()

### Logic Mux Thread Lifecycle

1. **Initialization**: Started by `begin_decode()` at [pv/data/decodesignal.cpp:264]()
2. **Wait for Input**: Blocks on `logic_mux_cond_` until input data arrives
3. **Muxing Loop**: Calls `mux_logic_samples()` to combine channels
4. **Notification**: Notifies decode thread via `decode_input_cond_`
5. **Segment Completion**: Marks muxed segment complete when all inputs complete
6. **Termination**: Exits when `logic_mux_interrupt_` is set

**Sources:** [pv/data/decodesignal.cpp:1208-1290]()

### Decode Thread Lifecycle

1. **Initialization**: Started by `begin_decode()` at [pv/data/decodesignal.cpp:268]()
2. **Session Setup**: Calls `start_srd_session()` to configure libsigrokdecode
3. **Wait for Data**: Blocks on `decode_input_cond_` until muxed data available
4. **Decoding Loop**: Calls `decode_data()` to process sample chunks
5. **Callback Handling**: Receives annotations via `annotation_callback()`
6. **Termination**: Exits when `decode_interrupt_` is set or all data processed

**Sources:** [pv/data/decodesignal.cpp:1292-1453]()

---

## Decoder Stack Management

Decoders are organized in a sequential stack where each decoder can consume the output of the previous decoder.

```mermaid
graph TB
    subgraph "Stack Configuration"
        STACK_DEC["stack_decoder()"]
        REMOVE["remove_decoder()"]
        TOGGLE["toggle_decoder_visibility()"]
    end
    
    subgraph "Decoder Stack"
        D1["Decoder 0\n(stack_level=0)\ne.g., UART"]
        D2["Decoder 1\n(stack_level=1)\ne.g., SPI"]
        D3["Decoder 2\n(stack_level=2)\ne.g., Protocol on SPI"]
    end
    
    subgraph "Channel Management"
        UPDATE_CH["update_channel_list()"]
        COMMIT_CH["commit_decoder_channels()"]
        AUTO_ASSIGN["auto_assign_signals()"]
    end
    
    subgraph "Configuration State"
        STACK_CHANGED["stack_config_changed_"]
        CH_LIST["channels_"]
    end
    
    STACK_DEC --> D1
    D1 --> D2
    D2 --> D3
    
    STACK_DEC --> UPDATE_CH
    UPDATE_CH --> CH_LIST
    COMMIT_CH --> CH_LIST
    AUTO_ASSIGN --> CH_LIST
    
    CH_LIST --> STACK_CHANGED
    STACK_CHANGED -.->|"triggers"| BEGIN["begin_decode()"]
```

**Sources:** [pv/data/decodesignal.cpp:95-164]()

### Adding a Decoder

The `stack_decoder()` method adds a decoder to the stack:

1. Creates new `Decoder` instance at [pv/data/decodesignal.cpp:106]()
2. Connects visibility change signals
3. Calls `update_channel_list()` to create `DecodeChannel` entries
4. Calls `auto_assign_signals()` to match channels by name
5. Calls `commit_decoder_channels()` to finalize bit assignments
6. Calls `begin_decode()` to restart decoding

**Sources:** [pv/data/decodesignal.cpp:95-124]()

### Channel Assignment

Channel assignment maps input `SignalBase` objects to decoder channels:

```mermaid
graph LR
    subgraph "Input Signals"
        SIG_D0["SignalBase 'D0'"]
        SIG_D1["SignalBase 'D1'"]
        SIG_CLK["SignalBase 'CLK'"]
    end
    
    subgraph "DecodeChannel List"
        CH0["DecodeChannel\nid=0, bit_id=0\nname='data'"]
        CH1["DecodeChannel\nid=1, bit_id=1\nname='clock'"]
    end
    
    subgraph "Decoder Channels"
        DEC_CH0["Decoder::channels_[0]\n'data'"]
        DEC_CH1["Decoder::channels_[1]\n'clock'"]
    end
    
    SIG_D0 -.->|"assigned_signal"| CH0
    SIG_CLK -.->|"assigned_signal"| CH1
    
    CH0 -.->|"commit_decoder_channels()"| DEC_CH0
    CH1 -.->|"commit_decoder_channels()"| DEC_CH1
```

**Sources:** [pv/data/decodesignal.cpp:295-385](), [pv/data/decodesignal.cpp:1099-1117]()

The `auto_assign_signals()` method attempts to match decoder channels with signals by name using fuzzy string matching at [pv/data/decodesignal.cpp:295-365](). The `commit_decoder_channels()` method assigns bit IDs and passes channel lists to each decoder at [pv/data/decodesignal.cpp:1099-1117]().

---

## Logic Muxing Process

Logic muxing combines multiple single-bit or multi-bit logic signals into a unified sample stream for libsigrokdecode.

### Muxing Architecture

```mermaid
graph TB
    subgraph "Input Signals"
        LS1["LogicSegment 1\n8 channels\nbit 2 assigned"]
        LS2["LogicSegment 2\n4 channels\nbit 0 assigned"]
        LS3["LogicSegment 3\n1 channel\nbit 0 assigned"]
    end
    
    subgraph "Muxing Configuration"
        CH1["DecodeChannel 0\nbit_id=0"]
        CH2["DecodeChannel 1\nbit_id=1"]
        CH3["DecodeChannel 2\nbit_id=2"]
    end
    
    subgraph "Muxing Process"
        MUX["mux_logic_samples()\nExtract and combine bits"]
        UNIT["logic_mux_unit_size_\n= (num_channels + 7) / 8"]
    end
    
    subgraph "Output"
        LMUX["logic_mux_data_\nLogicSegment\n3 channels packed"]
    end
    
    LS1 --> MUX
    LS2 --> MUX
    LS3 --> MUX
    CH1 --> MUX
    CH2 --> MUX
    CH3 --> MUX
    UNIT --> MUX
    MUX --> LMUX
```

**Sources:** [pv/data/decodesignal.cpp:1119-1206]()

### Sample-by-Sample Muxing

The `mux_logic_samples()` method processes samples in chunks:

1. **Extract bit positions**: Determines which byte and bit position contains each channel's data at [pv/data/decodesignal.cpp:1154-1156]()
2. **Allocate output buffer**: Creates buffer for muxed samples at [pv/data/decodesignal.cpp:1171]()
3. **Per-sample loop**: For each sample at [pv/data/decodesignal.cpp:1174-1199]():
   - Zero-initialize output sample
   - Extract bit from each input channel
   - Pack bits sequentially into output sample
4. **Append to segment**: Adds muxed samples to `logic_mux_data_` segment at [pv/data/decodesignal.cpp:1201]()

**Sources:** [pv/data/decodesignal.cpp:1119-1206]()

### Chunk Processing

Muxing occurs in chunks defined by `DecodeChunkLength` (256 KB) at [pv/data/decodesignal.cpp:56](). The logic mux thread processes available samples incrementally and notifies the decode thread after each chunk at [pv/data/decodesignal.cpp:1261]().

**Sources:** [pv/data/decodesignal.cpp:1237-1264]()

---

## Decoding Process

The decoding process feeds muxed logic data to libsigrokdecode and handles callbacks for generated annotations.

### Decode Thread Flow

```mermaid
graph TB
    START["decode_proc()"]
    WAIT_INPUT["Wait for input segment"]
    CREATE_SEG["create_decode_segment()"]
    START_SRD["start_srd_session()"]
    
    LOOP_START["Decoding Loop"]
    WAIT_DATA["Wait for muxed data"]
    GET_CHUNK["Get next chunk"]
    DECODE_DATA["decode_data()"]
    SRD_SEND["srd_session_send()"]
    
    ANN_CB["annotation_callback()"]
    BIN_CB["binary_callback()"]
    LOGIC_CB["logic_output_callback()"]
    
    STORE["Store in DecodeSegment"]
    SIGNAL["Emit new_annotations()"]
    
    CHECK_DONE{"All data\nprocessed?"}
    CHECK_INT{"Interrupt\nrequested?"}
    
    TERMINATE["terminate_srd_session()"]
    END["Thread exits"]
    
    START --> WAIT_INPUT
    WAIT_INPUT --> CREATE_SEG
    CREATE_SEG --> START_SRD
    START_SRD --> LOOP_START
    
    LOOP_START --> WAIT_DATA
    WAIT_DATA --> CHECK_INT
    CHECK_INT -->|No| GET_CHUNK
    CHECK_INT -->|Yes| TERMINATE
    GET_CHUNK --> DECODE_DATA
    DECODE_DATA --> SRD_SEND
    
    SRD_SEND -.->|callback| ANN_CB
    SRD_SEND -.->|callback| BIN_CB
    SRD_SEND -.->|callback| LOGIC_CB
    
    ANN_CB --> STORE
    STORE --> SIGNAL
    
    SIGNAL --> CHECK_DONE
    CHECK_DONE -->|No| WAIT_DATA
    CHECK_DONE -->|Yes| TERMINATE
    TERMINATE --> END
```

**Sources:** [pv/data/decodesignal.cpp:1292-1453]()

### Session Initialization

The `start_srd_session()` method initializes libsigrokdecode:

1. Creates `srd_session` at [pv/data/decodesignal.cpp:1455-1458]()
2. Sets metadata (sample rate, unit size) at [pv/data/decodesignal.cpp:1460-1469]()
3. Creates decoder instances for each decoder in stack at [pv/data/decodesignal.cpp:1474-1481]()
4. Stacks decoders if stack has multiple levels at [pv/data/decodesignal.cpp:1483-1492]()
5. Registers output callbacks at [pv/data/decodesignal.cpp:1494-1499]()
6. Starts session at [pv/data/decodesignal.cpp:1501]()

**Sources:** [pv/data/decodesignal.cpp:1455-1512]()

### Data Submission

The `decode_data()` method submits sample data to libsigrokdecode:

1. Gets muxed logic segment at [pv/data/decodesignal.cpp:1614-1623]()
2. Extracts sample buffer at [pv/data/decodesignal.cpp:1625-1627]()
3. Calls `srd_session_send()` at [pv/data/decodesignal.cpp:1632]()
4. Handles pause requests at [pv/data/decodesignal.cpp:1644-1650]()
5. Updates decode progress counters at [pv/data/decodesignal.cpp:1652-1662]()

**Sources:** [pv/data/decodesignal.cpp:1598-1664]()

### Annotation Callbacks

The static `annotation_callback()` receives annotations from libsigrokdecode:

1. Extracts `DecodeSignal` pointer from user data at [pv/data/decodesignal.cpp:1666-1672]()
2. Parses annotation data from `srd_proto_data` at [pv/data/decodesignal.cpp:1674-1686]()
3. Finds corresponding `Row` for the annotation at [pv/data/decodesignal.cpp:1693-1706]()
4. Creates `Annotation` object at [pv/data/decodesignal.cpp:1708-1710]()
5. Stores in `DecodeSegment` at [pv/data/decodesignal.cpp:1712-1714]()
6. Emits `new_annotations()` signal at [pv/data/decodesignal.cpp:1719]()

**Sources:** [pv/data/decodesignal.cpp:1666-1720]()

---

## Annotation Storage

Annotations are stored in a hierarchical structure organized by segment, row, and time range.

### Storage Hierarchy

```mermaid
graph TB
    subgraph "DecodeSignal"
        SEGMENTS["segments_\ndeque<DecodeSegment>"]
    end
    
    subgraph "DecodeSegment"
        SEG_MAP["annotation_rows\nmap<Row*, RowData>"]
        ALL_ANN["all_annotations\ndeque<Annotation*>"]
    end
    
    subgraph "RowData"
        ANN_VEC["annotations_\nvector<Annotation>"]
        EMPLACE["emplace_annotation()"]
    end
    
    subgraph "Annotation"
        START["start_sample_"]
        END["end_sample_"]
        TEXTS["annotations_\nvector<QString>"]
        CLASS["ann_class_id_"]
    end
    
    SEGMENTS --> SEG_MAP
    SEG_MAP --> ANN_VEC
    ANN_VEC --> START
    ANN_VEC --> END
    ANN_VEC --> TEXTS
    ANN_VEC --> CLASS
    
    SEGMENTS --> ALL_ANN
    ALL_ANN -.-> ANN_VEC
```

**Sources:** [pv/data/decodesignal.hpp:78-91](), [pv/data/decode/rowdata.hpp]()

### Query Methods

`DecodeSignal` provides methods to retrieve annotations:

| Method | Purpose |
|--------|---------|
| `get_annotation_count()` | Returns total annotations for a row at [pv/data/decodesignal.cpp:564-580]() |
| `get_annotation_subset()` | Extracts annotations within sample range at [pv/data/decodesignal.cpp:582-609]() |
| `get_all_annotations_by_segment()` | Returns all annotations for a segment at [pv/data/decodesignal.cpp:739-748]() |

**Sources:** [pv/data/decodesignal.cpp:564-609]()

---

## Output Signals

Some protocol decoders generate logic output that can be used as input to other decoders or visualized as virtual signals.

### Logic Output Architecture

```mermaid
graph LR
    subgraph "Decoder with Logic Output"
        DEC["Decoder\nhas_logic_output()=true"]
        LOGIC_CH["logic_output_channels()"]
    end
    
    subgraph "Output Storage"
        OUT_LOGIC["output_logic_\nmap<srd_decoder*, Logic>"]
        OUT_SEG["LogicSegment"]
    end
    
    subgraph "Generated SignalBase"
        OUT_SIG["output_signals_\nvector<SignalBase>"]
        SIG1["SignalBase\n'OUT0 (Decoder)'"]
        SIG2["SignalBase\n'OUT1 (Decoder)'"]
    end
    
    subgraph "Callback"
        LOGIC_CB["logic_output_callback()"]
        APPEND["Append samples"]
    end
    
    DEC --> LOGIC_CH
    LOGIC_CH --> OUT_LOGIC
    OUT_LOGIC --> OUT_SEG
    
    LOGIC_CB --> APPEND
    APPEND --> OUT_SEG
    
    OUT_SEG --> OUT_SIG
    OUT_SIG --> SIG1
    OUT_SIG --> SIG2
```

**Sources:** [pv/data/decodesignal.cpp:394-448](), [pv/data/decodesignal.cpp:1767-1825]()

### Creating Output Signals

The `update_output_signals()` method creates virtual signals for decoder logic output:

1. Iterates through decoder stack at [pv/data/decodesignal.cpp:396]()
2. Checks if decoder has logic output at [pv/data/decodesignal.cpp:399]()
3. Creates `Logic` data container at [pv/data/decodesignal.cpp:413-420]()
4. Creates `LogicSegment` at [pv/data/decodesignal.cpp:418-420]()
5. Creates `SignalBase` for each output channel at [pv/data/decodesignal.cpp:422-432]()
6. Registers with session at [pv/data/decodesignal.cpp:430]()

**Sources:** [pv/data/decodesignal.cpp:394-448]()

### Logic Output Callback

The `logic_output_callback()` handles logic data from decoders:

1. Receives `srd_proto_data_logic` from libsigrokdecode at [pv/data/decodesignal.cpp:1767-1774]()
2. Finds output logic data structure at [pv/data/decodesignal.cpp:1780-1786]()
3. Buffers muxed data at [pv/data/decodesignal.cpp:1797-1818]()
4. Appends complete samples to output segment at [pv/data/decodesignal.cpp:1820-1823]()

**Sources:** [pv/data/decodesignal.cpp:1767-1825]()

---

## Settings Persistence

`DecodeSignal` supports saving and restoring decoder configuration.

### Saved Configuration

The `save_settings()` method stores:

1. **Decoder stack**: Number of decoders and their IDs at [pv/data/decodesignal.cpp:750-803]()
2. **Decoder options**: Modified option values at [pv/data/decodesignal.cpp:768-783]()
3. **Row visibility**: Per-row visibility state at [pv/data/decodesignal.cpp:784-791]()
4. **Class visibility**: Per-annotation-class visibility at [pv/data/decodesignal.cpp:793-800]()
5. **Channel mapping**: Assigned signals and initial pin states at [pv/data/decodesignal.cpp:805-827]()

**Sources:** [pv/data/decodesignal.cpp:750-829]()

### Configuration Restoration

The `restore_settings()` method:

1. Loads decoder list and creates instances at [pv/data/decodesignal.cpp:836-857]()
2. Restores decoder options at [pv/data/decodesignal.cpp:859-868]()
3. Restores row visibility at [pv/data/decodesignal.cpp:873-880]()
4. Restores class visibility at [pv/data/decodesignal.cpp:882-889]()
5. Restores channel assignments by signal name at [pv/data/decodesignal.cpp:899-925]()
6. Calls `begin_decode()` to start decoding at [pv/data/decodesignal.cpp:937]()

**Sources:** [pv/data/decodesignal.cpp:831-938]()

---

## Key Constants

| Constant | Value | Purpose |
|----------|-------|---------|
| `DecodeMargin` | 1.0 | Safety margin for decode range at [pv/data/decodesignal.cpp:54]() |
| `DecodeThreshold` | 0.2 | Threshold for decode decisions at [pv/data/decodesignal.cpp:55]() |
| `DecodeChunkLength` | 256 KB | Sample chunk size for processing at [pv/data/decodesignal.cpp:56]() |

**Sources:** [pv/data/decodesignal.cpp:54-56]()

---

# Page: Decoder Management

# Decoder Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pv/data/decode/decoder.cpp](pv/data/decode/decoder.cpp)
- [pv/data/decode/decoder.hpp](pv/data/decode/decoder.hpp)
- [pv/data/decode/row.cpp](pv/data/decode/row.cpp)
- [pv/data/decode/row.hpp](pv/data/decode/row.hpp)
- [pv/data/decodesignal.cpp](pv/data/decodesignal.cpp)
- [pv/data/decodesignal.hpp](pv/data/decodesignal.hpp)
- [pv/subwindows/decoder_selector/item.cpp](pv/subwindows/decoder_selector/item.cpp)
- [pv/subwindows/decoder_selector/model.cpp](pv/subwindows/decoder_selector/model.cpp)
- [pv/subwindows/decoder_selector/subwindow.cpp](pv/subwindows/decoder_selector/subwindow.cpp)
- [pv/subwindows/decoder_selector/subwindow.hpp](pv/subwindows/decoder_selector/subwindow.hpp)
- [pv/subwindows/subwindowbase.cpp](pv/subwindows/subwindowbase.cpp)
- [pv/subwindows/subwindowbase.hpp](pv/subwindows/subwindowbase.hpp)
- [pv/views/trace/decodetrace.cpp](pv/views/trace/decodetrace.cpp)
- [pv/views/trace/decodetrace.hpp](pv/views/trace/decodetrace.hpp)

</details>



## Purpose and Scope

This document describes the decoder management system in PulseView, which handles the selection, stacking, configuration, and channel assignment of protocol decoders. This includes the decoder selector UI, the decoder stack data structures, channel assignment mechanisms, and the configuration interface.

For information about the underlying decode signal architecture and threading, see [DecodeSignal Architecture](#6.1). For details on annotation storage and retrieval, see [Annotation System](#6.3).

## Decoder Selection

### Decoder Selector Subwindow

The `SubWindow` class in the `decoder_selector` namespace provides a dedicated interface for browsing and selecting protocol decoders from libsigrokdecode.

```mermaid
graph TB
    subgraph "Decoder Selector UI"
        SW["SubWindow"]
        TV["QCustomTreeView<br/>tree_view_"]
        FILTER["QLineEdit<br/>Filter Input"]
        INFO["Info Panel<br/>info_box_"]
    end
    
    subgraph "Data Model"
        DCM["DecoderCollectionModel<br/>model_"]
        PROXY["QCustomSortFilterProxyModel<br/>sort_filter_model_"]
        ROOT["DecoderCollectionItem<br/>root_"]
    end
    
    subgraph "libsigrokdecode"
        SRD["srd_decoder_list()"]
        DECODER["srd_decoder"]
    end
    
    SW --> TV
    SW --> FILTER
    SW --> INFO
    SW --> DCM
    DCM --> PROXY
    PROXY --> TV
    DCM --> ROOT
    ROOT --> DECODER
    SRD --> DECODER
    
    TV -->|"item activated"| SW
    SW -->|"new_decoders_selected"| SESSION["Session"]
```

**Decoder Selection Workflow:**

Sources: [pv/subwindows/decoder_selector/subwindow.cpp:82-172](), [pv/subwindows/decoder_selector/subwindow.hpp:105-148]()

The decoder selector organizes available decoders in a tree structure:

1. **Model Construction** - `DecoderCollectionModel` queries `srd_decoder_list()` and creates a hierarchical tree with tag-based grouping
2. **Filtering** - Users can filter decoders by name/description using the search field, which updates `sort_filter_model_`
3. **Selection** - Double-clicking a decoder in `tree_view_` triggers `on_item_activated()`
4. **Auto-stacking** - The system automatically resolves decoder dependencies

Sources: [pv/subwindows/decoder_selector/subwindow.cpp:225-336](), [pv/subwindows/decoder_selector/model.cpp:36-109]()

### Automatic Decoder Stacking

When a decoder is selected that requires input from other decoders, PulseView automatically builds the necessary decoder stack:

```mermaid
graph LR
    subgraph "Stacking Resolution"
        CHOSEN["Chosen Decoder"]
        CHECK["Check inputs[]"]
        LOGIC{"Input is<br/>'logic'?"}
        FIND["get_decoders_providing()"]
        PROV["Providing Decoders"]
        PROMPT["User Selection Dialog"]
        STACK["Build Stack"]
    end
    
    CHOSEN --> CHECK
    CHECK --> LOGIC
    LOGIC -->|"Yes"| STACK
    LOGIC -->|"No"| FIND
    FIND --> PROV
    PROV -->|"Multiple"| PROMPT
    PROV -->|"Single"| STACK
    PROMPT --> STACK
    STACK -->|"Iterate"| CHECK
```

**Stacking Algorithm:**

1. Get decoder's `inputs` list using `get_decoder_inputs()` [194-202]()
2. If input is "logic", stack is complete
3. Otherwise, call `get_decoders_providing()` to find decoders that provide the required output [204-223]()
4. If multiple providers exist, prompt user with `QInputDialog` [312-324]()
5. Add selected decoder to stack and repeat from step 1
6. Reverse the decoder list so dependencies are at the bottom

Sources: [pv/subwindows/decoder_selector/subwindow.cpp:270-336]()

## Decoder Stack Management

### Stack Data Structure

The decoder stack is maintained by the `DecodeSignal` class as `vector<shared_ptr<Decoder>> stack_`:

```mermaid
graph TD
    subgraph "DecodeSignal"
        DS["DecodeSignal"]
        STACK["stack_<br/>vector&lt;shared_ptr&lt;Decoder&gt;&gt;"]
        CHANNELS["channels_<br/>vector&lt;DecodeChannel&gt;"]
    end
    
    subgraph "Decoder Stack (Ordered)"
        D0["Decoder[0]<br/>Base Protocol<br/>(e.g. UART)"]
        D1["Decoder[1]<br/>Stacked on D0<br/>(e.g. SPI)"]
        D2["Decoder[2]<br/>Stacked on D1"]
    end
    
    DS --> STACK
    DS --> CHANNELS
    STACK --> D0
    STACK --> D1
    STACK --> D2
    
    D0 -.->|"provides output"| D1
    D1 -.->|"provides output"| D2
```

Each `Decoder` object contains:
- `srd_decoder_` - pointer to libsigrokdecode decoder definition
- `stack_level_` - position in the stack (0-based)
- `channels_` - assigned decode channels
- `options_` - decoder-specific options
- `visible_` - visibility flag
- `rows_` - annotation rows for this decoder

Sources: [pv/data/decode/decoder.hpp:106-170](), [pv/data/decodesignal.hpp:252-263]()

### Adding Decoders

The `stack_decoder()` method adds a decoder to the stack:

```mermaid
sequenceDiagram
    participant UI as UI/Session
    participant DS as DecodeSignal
    participant D as Decoder
    
    UI->>DS: stack_decoder(srd_decoder*)
    DS->>D: Create Decoder(dec, stack_level)
    DS->>DS: Set name if first/unchanged
    DS->>DS: stack_.push_back(dec)
    DS->>D: Connect annotation_visibility_changed
    DS->>DS: update_channel_list()
    DS->>DS: auto_assign_signals(dec)
    DS->>DS: commit_decoder_channels()
    DS->>DS: update_output_signals()
    DS->>UI: decoder_stacked signal
    DS->>DS: begin_decode() if restart_decode
```

**Key Steps:**

1. Create `Decoder` instance with `stack_.size()` as stack level [106]()
2. Add to `stack_` vector [107]()
3. Connect signal for annotation visibility changes [109-110]()
4. Update channel list to include new decoder's channels [113]()
5. Attempt automatic signal assignment [116]()
6. Commit channel configuration to decoder [117]()
7. Update output signals if decoder has logic output [118]()
8. Emit `decoder_stacked` signal [120]()
9. Start decoding if requested [122-123]()

Sources: [pv/data/decodesignal.cpp:95-124]()

### Removing Decoders

The `remove_decoder()` method removes a decoder from the stack:

**Remove Process:**

1. Find decoder at specified index in `stack_` [132-133]()
2. Emit `decoder_removed` signal [137]()
3. Erase from `stack_` vector [140]()
4. Call `update_channel_list()` to remove decoder's channels [144]()
5. Call `begin_decode()` to restart with new stack [145]()

Sources: [pv/data/decodesignal.cpp:126-146]()

### Decoder Visibility

The `toggle_decoder_visibility()` method controls whether a decoder's annotations are shown:

```cpp
bool DecodeSignal::toggle_decoder_visibility(int index)
{
    // Find decoder at index
    shared_ptr<Decoder> dec = *iter;
    
    // Toggle and return new state
    bool state = !dec->visible();
    dec->set_visible(state);
    return state;
}
```

When visibility changes:
1. `Decoder::set_visible()` is called [160]()
2. `annotation_visibility_changed()` signal is emitted from the decoder
3. UI redraws to show/hide annotations

Sources: [pv/data/decodesignal.cpp:148-164](), [pv/data/decode/decoder.cpp:138-143]()

## Channel Assignment

### Channel Data Structure

The `DecodeChannel` struct represents a mapping between a decoder's input channel and a signal source:

| Field | Type | Description |
|-------|------|-------------|
| `id` | `uint16_t` | Global numerical ID across all decoders |
| `bit_id` | `uint16_t` | Bit position within muxed data |
| `is_optional` | `bool` | Whether channel is required |
| `assigned_signal` | `shared_ptr<SignalBase>` | Source signal (nullptr if unassigned) |
| `name` | `QString` | Channel name from decoder |
| `desc` | `QString` | Channel description |
| `initial_pin_state` | `int` | Initial logic level |
| `decoder_` | `shared_ptr<Decoder>` | Parent decoder |
| `pdch_` | `srd_channel*` | libsigrokdecode channel definition |

Sources: [pv/data/decode/decoder.hpp:80-90]()

### Channel List Management

The `update_channel_list()` method rebuilds the channel list when decoders are added/removed:

```mermaid
graph TD
    START["update_channel_list()"]
    SAVE["Save prev_channels"]
    CLEAR["channels_.clear()"]
    LOOP["For each decoder in stack_"]
    MAND["Process Mandatory Channels"]
    OPT["Process Optional Channels"]
    COPY{"Channel existed<br/>before?"}
    REUSE["Reuse with new ID"]
    NEW["Create new DecodeChannel"]
    CHECK["Check if assignment changed"]
    INVALID["Set logic_mux_data_invalid_"]
    EMIT["Emit channels_updated()"]
    
    START --> SAVE
    SAVE --> CLEAR
    CLEAR --> LOOP
    LOOP --> MAND
    MAND --> OPT
    OPT --> COPY
    COPY -->|"Yes"| REUSE
    COPY -->|"No"| NEW
    REUSE --> CHECK
    NEW --> CHECK
    CHECK --> INVALID
    INVALID --> EMIT
```

**Process:**

1. Save existing `channels_` to `prev_channels` [1020]()
2. Clear `channels_` vector [1021]()
3. For each decoder, iterate through mandatory channels (`srd_dec->channels`) [1031-1051]()
4. Then iterate through optional channels (`srd_dec->opt_channels`) [1054-1074]()
5. For each channel, check if it existed before with matching `pdch_` [1036-1042, 1059-1065]()
6. If yes, reuse with updated ID; if no, create new `DecodeChannel` [1044-1050, 1067-1073]()
7. Compare channel assignments to detect changes [1078-1093]()
8. Set `logic_mux_data_invalid_` if changes detected [1080, 1089]()
9. Emit `channels_updated()` signal [1096]()

Sources: [pv/data/decodesignal.cpp:1018-1097]()

### Manual Channel Assignment

The `assign_signal()` method manually assigns a signal to a decoder channel:

**Assignment Steps:**

1. Disconnect all input signal notifications [370]()
2. Find channel by ID in `channels_` vector [372]()
3. Set `assigned_signal` to the provided signal [374]()
4. Mark `logic_mux_data_invalid_` [375]()
5. Reconnect input notifiers to receive data updates [379]()
6. Set `stack_config_changed_` flag [381]()
7. Commit channel assignments to decoders [382]()
8. Emit `channels_updated()` signal [383]()
9. Start decoding with new assignment [384]()

Sources: [pv/data/decodesignal.cpp:367-385]()

### Automatic Channel Assignment

The `auto_assign_signals()` method attempts to automatically assign signals based on name matching:

```mermaid
graph TD
    START["auto_assign_signals()"]
    DISCONNECT["disconnect_input_notifiers()"]
    LOOP["For each channel in channels_"]
    SKIP{"Already<br/>assigned?"}
    NORMALIZE["Normalize channel name:<br/>lowercase, replace [-_.] with space"]
    SEARCH["Search session.signalbases()"]
    MATCH{"Name contains<br/>or contained?"}
    BETTER{"Better match<br/>than current?"}
    UPDATE["Update match"]
    USED{"Signal already<br/>used?"}
    ASSIGN["Assign signal to channel"]
    CONNECT["connect_input_notifiers()"]
    INVALIDATE["Set logic_mux_data_invalid_"]
    EMIT["Emit channels_updated()"]
    
    START --> DISCONNECT
    DISCONNECT --> LOOP
    LOOP --> SKIP
    SKIP -->|"Yes"| LOOP
    SKIP -->|"No"| NORMALIZE
    NORMALIZE --> SEARCH
    SEARCH --> MATCH
    MATCH -->|"No"| SEARCH
    MATCH -->|"Yes"| BETTER
    BETTER -->|"Yes"| UPDATE
    BETTER -->|"No"| SEARCH
    UPDATE --> USED
    USED -->|"No"| ASSIGN
    USED -->|"Yes"| SEARCH
    ASSIGN --> CONNECT
    CONNECT --> INVALIDATE
    INVALIDATE --> EMIT
```

**Matching Algorithm:**

1. Skip channels that already have assignments [308-309]()
2. Normalize channel name: convert to lowercase, replace `[-_.]` with spaces [311-316]()
3. Iterate through all `session_.signalbases()` [319]()
4. Skip disabled signals [320-321]()
5. Normalize signal name similarly [323-328]()
6. Check if signal has logic data [330]()
7. Match if either name contains the other [331]()
8. Select best match based on unmatched character count [336-339]()
9. Verify signal isn't already used by another channel [345-348]()
10. Assign if valid match found [350-353]()

Sources: [pv/data/decodesignal.cpp:295-365]()

### Initial Pin State Configuration

Each channel can have an initial pin state configured via `set_initial_pin_state()`:

**Pin States:**
- `SRD_INITIAL_PIN_SAME_AS_SAMPLE0` - Use first sample value
- `0` - Force low initially
- `1` - Force high initially

This is applied when creating the decoder instance in `Decoder::create_decoder_inst()` via `srd_inst_initial_pins_set_all()` [241]().

Sources: [pv/data/decodesignal.cpp:450-459](), [pv/data/decode/decoder.cpp:219-242]()

## Configuration UI

### Decoder Forms

The `populate_popup_form()` method in `DecodeTrace` creates the configuration UI:

```mermaid
graph TD
    subgraph "Popup Form"
        FORM["QFormLayout"]
        LOOP["For each decoder in stack"]
        DEC_FORM["create_decoder_form()"]
        GROUP["DecoderGroupBox"]
        CHANNELS["Channel Selectors"]
        OPTIONS["Decoder Options"]
        ROWS["Row Visibility"]
        CLASSES["Class Visibility"]
    end
    
    subgraph "Actions"
        STACK_BTN["Stack Decoder Button"]
        MENU["DecoderMenu"]
    end
    
    FORM --> LOOP
    LOOP --> DEC_FORM
    DEC_FORM --> GROUP
    GROUP --> CHANNELS
    GROUP --> OPTIONS
    GROUP --> ROWS
    GROUP --> CLASSES
    FORM --> STACK_BTN
    STACK_BTN --> MENU
```

**Form Construction:**

1. Clear existing bindings and maps [447-450]()
2. For each decoder in `decoder_stack()` [461-464]():
   - Call `create_decoder_form()` to build UI for that decoder
   - Create `DecoderGroupBox` widget
   - Add channel selectors
   - Add option bindings
   - Add row/class visibility controls
3. Add "Stack Decoder" button at bottom [471-477]()
4. Update button's menu via `update_stack_button()` [473]()

Sources: [pv/views/trace/decodetrace.cpp:439-478]()

### Channel Selectors

The `create_channel_selector()` method creates dropdown menus for channel assignment:

**Selector Creation:**

1. Create `QComboBox` [line in create_channel_selector]()
2. Add "None" option for optional channels
3. Iterate through all `session_.signalbases()` that have logic data
4. Add each signal as a combo box item
5. Store mapping in `channel_id_map_` (QComboBox* → channel ID)
6. Connect `activated(int)` signal to `on_channel_selected()`
7. Select currently assigned signal if any

When user selects a channel:
1. `on_channel_selected()` is called
2. Look up channel ID from `channel_id_map_`
3. Look up selected signal from combo box
4. Call `decode_signal_->assign_signal()`

Sources: [pv/views/trace/decodetrace.cpp:create_channel_selector](), [pv/views/trace/decodetrace.cpp:on_channel_selected]()

### Channel Commit Process

The `commit_decoder_channels()` method synchronizes channel assignments to decoders:

```mermaid
sequenceDiagram
    participant DS as DecodeSignal
    participant D as Decoder
    
    DS->>DS: For each decoder in stack_
    DS->>DS: Build channel list for decoder
    DS->>D: dec->set_channels(channel_list)
    DS->>DS: Assign bit_id to channels
    Note over DS: bit_id = sequential for assigned channels
```

**Commit Process:**

1. For each decoder in `stack_` [1102]()
2. Build list of `DecodeChannel*` for that decoder [1103-1107]()
3. Call `dec->set_channels()` to update decoder's channel list [1109]()
4. Assign sequential `bit_id` values to channels with assigned signals [1113-1116]()

The `bit_id` represents the bit position in the muxed logic data that will be fed to libsigrokdecode.

Sources: [pv/data/decodesignal.cpp:1099-1117]()

### Settings Persistence

Decoder configuration is persisted via `save_settings()` and `restore_settings()`:

**Saved Information:**
- Number of decoders in stack
- For each decoder:
  - Decoder ID
  - Visibility state
  - Modified options (only non-defaults)
  - Row visibility
  - Annotation class visibility
- For each channel:
  - Assigned signal name
  - Initial pin state

**Restoration Process:**

1. Query `srd_decoder_list()` [836]()
2. For each saved decoder, find matching `srd_decoder` by ID [845-850]()
3. Create `Decoder` instance and add to `stack_` [851-856]()
4. Restore options from settings [860-868]()
5. Restore row/class visibility [873-889]()
6. Restore channel assignments by matching signal names [900-925]()
7. Call `update_channel_list()`, `commit_decoder_channels()`, `update_output_signals()` [931-933]()
8. Start decoding [937]()

Sources: [pv/data/decodesignal.cpp:750-829](), [pv/data/decodesignal.cpp:831-938]()

---

# Page: Annotation System

# Annotation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pv/data/decode/annotation.cpp](pv/data/decode/annotation.cpp)
- [pv/data/decode/annotation.hpp](pv/data/decode/annotation.hpp)
- [pv/data/decode/decoder.cpp](pv/data/decode/decoder.cpp)
- [pv/data/decode/decoder.hpp](pv/data/decode/decoder.hpp)
- [pv/data/decode/row.cpp](pv/data/decode/row.cpp)
- [pv/data/decode/row.hpp](pv/data/decode/row.hpp)
- [pv/data/decode/rowdata.cpp](pv/data/decode/rowdata.cpp)
- [pv/data/decode/rowdata.hpp](pv/data/decode/rowdata.hpp)
- [pv/data/decodesignal.cpp](pv/data/decodesignal.cpp)
- [pv/data/decodesignal.hpp](pv/data/decodesignal.hpp)
- [pv/views/trace/decodetrace.cpp](pv/views/trace/decodetrace.cpp)
- [pv/views/trace/decodetrace.hpp](pv/views/trace/decodetrace.hpp)

</details>



## Purpose and Scope

The Annotation System manages the storage, organization, and filtering of decoded protocol annotations in PulseView. Annotations are the fundamental output of protocol decoders—they represent interpreted data with associated timing information, classification, and display text. This document covers the core data structures (`Annotation`, `AnnotationClass`, `RowData`, `Row`) and their interactions within the decoding pipeline.

For information about how annotations are generated during decoding, see [DecodeSignal Architecture](#6.1). For details on rendering annotations to the screen, see [DecodeTrace Rendering](#7.3). For tabular annotation display, see [Tabular Decoder View](#7.4).

---

## Core Data Structures

### Annotation Class

The `Annotation` class represents a single decoded annotation—a time-bounded piece of interpreted data with associated display text and classification.

**Key Properties:**
- `start_sample_`: Sample number where the annotation begins
- `end_sample_`: Sample number where the annotation ends
- `texts_`: Pointer to a vector of QString display texts (ordered from longest to shortest)
- `ann_class_id_`: Identifier for the annotation class (type)
- `data_`: Pointer back to the owning `RowData` container

**Key Methods:**

| Method | Return Type | Purpose |
|--------|-------------|---------|
| `start_sample()` | `uint64_t` | Returns start sample number |
| `end_sample()` | `uint64_t` | Returns end sample number |
| `length()` | `uint64_t` | Returns annotation duration in samples |
| `ann_class_id()` | `uint32_t` | Returns annotation class identifier |
| `annotations()` | `const vector<QString>*` | Returns all text variants |
| `longest_annotation()` | `QString` | Returns the first (longest) text variant |
| `visible()` | `bool` | Checks visibility considering decoder, row, and class |
| `color()` / `dark_color()` / `bright_color()` | `QColor` | Returns colors for rendering |

The `operator<` is defined to enable sorting by start sample [pv/data/decode/annotation.cpp:146-149]().

**Sources:** [pv/data/decode/annotation.hpp](), [pv/data/decode/annotation.cpp]()

---

### Text Storage Optimization

Annotation text strings are not duplicated. Instead, `RowData` maintains an `unordered_map<QString, vector<QString>>` called `ann_texts_` that acts as a string intern pool. When a new annotation arrives, if its longest text string already exists in the map, the annotation simply references that existing vector. This optimization significantly reduces memory usage when decoders produce many annotations with identical text.

```mermaid
graph LR
    A1["Annotation 1<br/>texts_*"] --> T1["vector&lt;QString&gt;<br/>{'0xFF', '0x', 'F'}"]
    A2["Annotation 2<br/>texts_*"] --> T1
    A3["Annotation 3<br/>texts_*"] --> T2["vector&lt;QString&gt;<br/>{'0x00', '0x', '0'}"]
    A4["Annotation 4<br/>texts_*"] --> T1
    
    T1 -.-> M["ann_texts_<br/>unordered_map"]
    T2 -.-> M
```

**Diagram: Text String Interning**
Multiple annotations share text string storage to reduce memory overhead.

**Sources:** [pv/data/decode/rowdata.cpp:103-124](), [pv/data/decode/rowdata.hpp:78]()

---

### AnnotationClass

The `AnnotationClass` structure holds metadata about an annotation type defined by a decoder. Each decoder can have multiple annotation classes (e.g., a UART decoder might have "Start bit", "Data bit", "Parity bit", "Stop bit" classes).

**Properties:**
- `id`: Numeric identifier for the class
- `name`: Human-readable name (e.g., "data")
- `description`: Longer description
- `row`: Pointer to the `Row` this class belongs to
- `visible_`: Boolean visibility flag

The class provides `visible()` and `set_visible()` methods, and emits a `visibility_changed()` signal when toggled [pv/data/decode/decoder.cpp:39-58]().

**Sources:** [pv/data/decode/decoder.hpp:57-78](), [pv/data/decode/decoder.cpp:39-58]()

---

### RowData Class

`RowData` is the primary storage container for annotations belonging to a single decoder row. It maintains a `deque<Annotation>` called `annotations_` that stores annotations in start-sample order.

**Key Responsibilities:**
1. **Annotation Storage:** Maintains sorted collection of annotations
2. **Text Interning:** Manages the `ann_texts_` string pool
3. **Insertion Logic:** Handles both in-order and out-of-order annotation insertion
4. **Subset Retrieval:** Provides filtered annotation queries

**Important Methods:**

| Method | Purpose |
|--------|---------|
| `emplace_annotation(srd_proto_data*)` | Inserts new annotation, maintaining sort order |
| `get_annotation_subset(deque<const Annotation*>&, start, end)` | Retrieves annotations in sample range with visibility filtering |
| `get_annotation_count()` | Returns total annotation count |
| `get_max_sample()` | Returns the end sample of the last annotation |

**Insertion Algorithm:**

The `emplace_annotation()` method maintains sorted order by comparing incoming annotation start samples with `prev_ann_start_sample_`. If the new annotation is chronologically later, it's appended (O(1)). If earlier, a backward search locates the insertion point [pv/data/decode/rowdata.cpp:132-155]().

```mermaid
flowchart TD
    Start["emplace_annotation(pdata)"]
    Start --> CheckOrder{"pdata->start_sample <br/>< prev_ann_start_sample_?"}
    CheckOrder -->|No| Append["annotations_.emplace_back()<br/>(Fast path)"]
    CheckOrder -->|Yes| Search["Backward search<br/>to find insertion point"]
    Search --> Insert["annotations_.emplace(it, ...)"]
    Append --> UpdatePrev["prev_ann_start_sample_ = <br/>pdata->start_sample"]
    Insert --> Done["Return const Annotation*"]
    UpdatePrev --> Done
```

**Diagram: Annotation Insertion Flow**

**Sources:** [pv/data/decode/rowdata.hpp](), [pv/data/decode/rowdata.cpp:103-155]()

---

### Row Class

A `Row` represents a single annotation row within a decoder. Protocol decoders define annotation rows in their metadata (e.g., "RX", "TX" for UART), grouping related annotation classes together.

**Key Properties:**
- `index_`: Numeric index of the row within the decoder
- `decoder_`: Pointer to the owning `Decoder`
- `srd_row_`: Pointer to libsigrokdecode's `srd_decoder_annotation_row` structure
- `visible_`: Row visibility flag
- `color_`: Base color for the row
- `ann_class_color_`: Map from class ID to display color

**Color Generation:**

Row colors are algorithmically generated based on the decoder's base color, with offsets to ensure visual distinction [pv/data/decode/row.cpp:118-144]():

```
Row color HSL: (base_hue + 20 * row_index) % 360
Class color HSL: (row_hue + 55 * class_id) % 360
```

**Sources:** [pv/data/decode/row.hpp](), [pv/data/decode/row.cpp:118-144]()

---

## Storage Architecture

Annotations flow from libsigrokdecode callbacks through the DecodeSignal to storage in DecodeSegment structures. The following diagram shows the complete storage hierarchy:

```mermaid
graph TB
    subgraph DecodeSignal
        DS["DecodeSignal"]
        SEG["segments_<br/>deque&lt;DecodeSegment&gt;"]
    end
    
    subgraph DecodeSegment
        DSEG["DecodeSegment"]
        ANNROWS["annotation_rows<br/>map&lt;const Row*, RowData&gt;"]
        ALLANN["all_annotations<br/>deque&lt;const Annotation*&gt;"]
    end
    
    subgraph RowData_Storage
        RD["RowData"]
        ANNS["annotations_<br/>deque&lt;Annotation&gt;"]
        TEXTS["ann_texts_<br/>unordered_map&lt;QString, vector&lt;QString&gt;&gt;"]
    end
    
    subgraph Row_Metadata
        ROW["Row"]
        CLASSES["ann_classes()<br/>vector&lt;AnnotationClass*&gt;"]
    end
    
    DS --> SEG
    SEG --> DSEG
    DSEG --> ANNROWS
    DSEG --> ALLANN
    ANNROWS --> RD
    RD --> ROW
    RD --> ANNS
    RD --> TEXTS
    ROW --> CLASSES
    ALLANN -.points to.-> ANNS
```

**Diagram: Annotation Storage Hierarchy**

**Key Structures:**

1. **`DecodeSegment`** [pv/data/decodesignal.hpp:78-91]():
   - `annotation_rows`: Map from `Row*` to `RowData`, organizing annotations by decoder row
   - `all_annotations`: Flat deque of pointers to all annotations across all rows (for fast export)
   - `samples_decoded_incl/excl`: Track decoding progress

2. **`annotation_rows` Map:**
   - Key: `const Row*` - The row metadata
   - Value: `RowData` - The annotation storage for that row
   - Created dynamically as decoders emit annotations

3. **Callback Path:**
   - `srd_decoder` → `annotation_callback()` [pv/data/decodesignal.cpp:2086-2188]()
   - Locates appropriate `DecodeSegment` and `RowData`
   - Calls `RowData::emplace_annotation()`
   - Adds pointer to `all_annotations` deque

**Sources:** [pv/data/decodesignal.hpp:78-91](), [pv/data/decodesignal.cpp:2086-2188]()

---

## Annotation Retrieval and Filtering

### Three-Level Visibility Model

PulseView implements a hierarchical visibility system with three levels:

```mermaid
graph TD
    DEC["Decoder visible?<br/>decoder_->visible()"]
    ROW["Row visible?<br/>row_->visible()"]
    CLASS["Class visible?<br/>ann_class->visible()"]
    
    DEC -->|No| HIDE1["Annotation Hidden"]
    DEC -->|Yes| ROW
    ROW -->|No| HIDE2["Annotation Hidden"]
    ROW -->|Yes| CLASS
    CLASS -->|No| HIDE3["Annotation Hidden"]
    CLASS -->|Yes| SHOW["Annotation Visible"]
```

**Diagram: Visibility Decision Tree**

The `Annotation::visible()` method checks all three levels [pv/data/decode/annotation.cpp:123-129]():

```cpp
bool Annotation::visible() const {
    const Row* row = data_->row();
    return (row->visible() && 
            row->class_is_visible(ann_class_id_) &&
            row->decoder()->visible());
}
```

**Sources:** [pv/data/decode/annotation.cpp:123-129]()

---

### Annotation Subset Retrieval

The `DecodeSignal::get_annotation_subset()` method retrieves annotations for rendering. It supports both per-row and all-row queries:

**Per-Row Query:**
```
DecodeSignal::get_annotation_subset(dest, row, segment_id, start_sample, end_sample)
```

**All-Row Query:**
```
DecodeSignal::get_annotation_subset(dest, segment_id, start_sample, end_sample)
```

The implementation [pv/data/decodesignal.cpp:582-609]():

1. Locks `output_mutex_` to prevent concurrent modification
2. Validates segment_id
3. Looks up `annotation_rows` map for the requested row
4. Delegates to `RowData::get_annotation_subset()`

**RowData Filtering Logic:**

The `RowData::get_annotation_subset()` method implements optimized visibility filtering [pv/data/decode/rowdata.cpp:56-96]():

```mermaid
flowchart TD
    Start["get_annotation_subset(dest, start, end)"]
    Start --> CheckVis["Check annotation class<br/>visibility flags"]
    CheckVis --> AllEnabled{"All classes<br/>enabled?"}
    AllEnabled -->|Yes| NoFilter["Fast path:<br/>No filtering needed"]
    AllEnabled -->|No| AllDisabled{"All classes<br/>disabled?"}
    AllDisabled -->|Yes| Return["Return empty"]
    AllDisabled -->|No| BuildMask["Build visibility mask<br/>class_visible[class_id]"]
    BuildMask --> FilterLoop["Iterate annotations_<br/>Filter by visibility & range"]
    NoFilter --> RangeLoop["Iterate annotations_<br/>Filter by range only"]
    RangeLoop --> Return
    FilterLoop --> Return
```

**Diagram: Annotation Filtering Algorithm**

**Performance Optimizations:**

1. **Fast path for all-visible:** When all annotation classes are enabled, skip visibility checks entirely
2. **Early exit for all-hidden:** Return immediately if all classes are disabled
3. **Bitmask filtering:** Build a `vector<size_t>` visibility mask to avoid repeated map lookups

**Sources:** [pv/data/decodesignal.cpp:582-609](), [pv/data/decode/rowdata.cpp:56-96]()

---

## Annotation Lifecycle

```mermaid
sequenceDiagram
    participant SRD as libsigrokdecode
    participant CB as annotation_callback()
    participant DS as DecodeSignal
    participant SEG as DecodeSegment
    participant RD as RowData
    participant ANN as Annotation

    SRD->>CB: srd_proto_data*
    CB->>CB: Extract row, segment info
    CB->>DS: Locate DecodeSegment
    CB->>SEG: Get/create annotation_rows[row]
    CB->>RD: emplace_annotation(pdata)
    RD->>RD: Intern text strings
    RD->>ANN: Construct Annotation
    RD->>RD: Insert maintaining sort order
    RD-->>CB: Return const Annotation*
    CB->>SEG: all_annotations.push_back(ptr)
    CB->>DS: Emit new_annotations()
```

**Diagram: Annotation Creation Sequence**

**Steps:**

1. **Decoder Output:** libsigrokdecode calls the annotation callback registered during session setup
2. **Callback Processing:** `DecodeSignal::annotation_callback()` [pv/data/decodesignal.cpp:2086-2188]() receives `srd_proto_data*`
3. **Row Lookup:** Determines which `Row` the annotation belongs to based on decoder instance and row ID
4. **Segment Selection:** Identifies the correct `DecodeSegment` based on sample number
5. **RowData Access:** Gets or creates the `RowData` entry in `annotation_rows` map
6. **Text Interning:** Checks if the text string exists in `ann_texts_`; reuses if found
7. **Annotation Creation:** Constructs `Annotation` object with references to interned text
8. **Insertion:** Adds annotation to `annotations_` deque in sorted order
9. **Global List:** Appends pointer to `all_annotations` for bulk operations
10. **Signal Emission:** Emits `new_annotations()` signal to trigger UI update

**Sources:** [pv/data/decodesignal.cpp:2086-2188]()

---

## Integration with Rendering

While rendering is covered in detail in [DecodeTrace Rendering](#7.3), the annotation system interfaces with rendering through these key methods:

**DecodeTrace Retrieval Pattern:**
```cpp
// Get visible sample range
pair<uint64_t, uint64_t> sample_range = 
    get_view_sample_range(pp.left(), pp.right());

// Retrieve annotations for this row
deque<const Annotation*> annotations;
decode_signal_->get_annotation_subset(annotations, r.decode_row,
    current_segment_, sample_range.first, sample_range.second);

// Draw each annotation
for (const Annotation* a : annotations) {
    draw_annotation(a, p, pp, y, row);
}
```

The rendering code accesses annotation properties:
- `start_sample()` / `end_sample()`: For position calculation
- `annotations()`: For text display (tries each text length until one fits)
- `color()` / `dark_color()`: For visual appearance
- `ann_class_id()`: For grouped rendering of similar annotations

**Sources:** [pv/views/trace/decodetrace.cpp:716-800]()

---

## Memory Management

Key memory considerations:

1. **Annotation Object Storage:**
   - `deque<Annotation>` allows stable pointers (required by `all_annotations`)
   - Annotations use move semantics to avoid copies [pv/data/decode/annotation.cpp:45-65]()

2. **Text String Deduplication:**
   - `unordered_map` ensures pointer stability
   - Significant memory savings for repetitive protocols (e.g., thousands of "0xFF" annotations)

3. **Pointer-Based Cross-References:**
   - `all_annotations` contains pointers to annotations in `RowData::annotations_`
   - No duplication of annotation data

4. **Clearing Annotations:**
   - `DecodeSignal::reset_decode()` clears `segments_`, which destructs all `DecodeSegment` objects
   - This cascades to destroy all `RowData` and `Annotation` objects

**Sources:** [pv/data/decode/annotation.cpp:45-65](), [pv/data/decode/rowdata.hpp:78](), [pv/data/decodesignal.cpp:166-204]()

---

## Class Relationships

```mermaid
classDiagram
    class Annotation {
        -uint64_t start_sample_
        -uint64_t end_sample_
        -const vector~QString~* texts_
        -uint32_t ann_class_id_
        -const RowData* data_
        +start_sample() uint64_t
        +end_sample() uint64_t
        +annotations() const vector~QString~*
        +visible() bool
        +color() QColor
    }
    
    class AnnotationClass {
        +size_t id
        +char* name
        +char* description
        +Row* row
        -bool visible_
        +visible() bool
        +set_visible(bool)
    }
    
    class RowData {
        -deque~Annotation~ annotations_
        -unordered_map~QString,vector~QString~~ ann_texts_
        -Row* row_
        -uint64_t prev_ann_start_sample_
        +get_annotation_subset()
        +emplace_annotation()
        +get_annotation_count() uint64_t
    }
    
    class Row {
        -uint32_t index_
        -Decoder* decoder_
        -bool visible_
        -QColor color_
        -map~uint32_t,QColor~ ann_class_color_
        +ann_classes() vector~AnnotationClass*~
        +visible() bool
        +get_class_color() QColor
    }
    
    class Decoder {
        -deque~Row~ rows_
        -deque~AnnotationClass~ ann_classes_
        +get_rows() vector~Row*~
        +get_ann_class_by_id() AnnotationClass*
    }
    
    class DecodeSegment {
        +map~const Row*,RowData~ annotation_rows
        +deque~const Annotation*~ all_annotations
    }
    
    Annotation --> RowData : data_*
    Annotation --> "vector~QString~" : texts_*
    RowData --> Row : row_*
    RowData *-- Annotation : contains
    Row --> Decoder : decoder_*
    Row --> AnnotationClass : references
    Decoder *-- Row : contains
    Decoder *-- AnnotationClass : contains
    DecodeSegment o-- RowData : maps Row to
    DecodeSegment --> Annotation : pointers in all_annotations
```

**Diagram: Class Relationship Model**

**Sources:** [pv/data/decode/annotation.hpp](), [pv/data/decode/rowdata.hpp](), [pv/data/decode/row.hpp](), [pv/data/decode/decoder.hpp](), [pv/data/decodesignal.hpp:78-91]()

---

## Summary

The Annotation System provides:

1. **Efficient Storage:** Text interning, sorted insertion, deque-based stable pointers
2. **Hierarchical Organization:** Decoder → Row → RowData → Annotation
3. **Flexible Filtering:** Three-level visibility control (decoder/row/class)
4. **Optimized Retrieval:** Fast-path filtering for all-visible cases
5. **Rendering Integration:** Direct access to timing, text, and color information

This architecture supports real-time decoding of high-speed protocols while maintaining responsive UI updates through selective annotation retrieval and visibility filtering.

---

# Page: Visualization System

# Visualization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pv/data/decode/decoder.cpp](pv/data/decode/decoder.cpp)
- [pv/data/decode/decoder.hpp](pv/data/decode/decoder.hpp)
- [pv/data/decode/row.cpp](pv/data/decode/row.cpp)
- [pv/data/decode/row.hpp](pv/data/decode/row.hpp)
- [pv/data/decodesignal.cpp](pv/data/decodesignal.cpp)
- [pv/data/decodesignal.hpp](pv/data/decodesignal.hpp)
- [pv/views/trace/analogsignal.cpp](pv/views/trace/analogsignal.cpp)
- [pv/views/trace/analogsignal.hpp](pv/views/trace/analogsignal.hpp)
- [pv/views/trace/decodetrace.cpp](pv/views/trace/decodetrace.cpp)
- [pv/views/trace/decodetrace.hpp](pv/views/trace/decodetrace.hpp)
- [pv/views/trace/logicsignal.cpp](pv/views/trace/logicsignal.cpp)
- [pv/views/trace/logicsignal.hpp](pv/views/trace/logicsignal.hpp)
- [pv/views/trace/signal.cpp](pv/views/trace/signal.cpp)
- [pv/views/trace/signal.hpp](pv/views/trace/signal.hpp)
- [pv/views/trace/trace.cpp](pv/views/trace/trace.cpp)
- [pv/views/trace/trace.hpp](pv/views/trace/trace.hpp)
- [pv/views/trace/view.cpp](pv/views/trace/view.cpp)
- [pv/views/trace/view.hpp](pv/views/trace/view.hpp)
- [pv/views/viewbase.cpp](pv/views/viewbase.cpp)
- [pv/views/viewbase.hpp](pv/views/viewbase.hpp)

</details>



## Purpose and Scope

The Visualization System is responsible for rendering signal data and protocol decoder annotations to the screen in PulseView. This document covers the view architecture, signal rendering pipeline, and coordinate transformations that enable real-time display of logic analyzer and oscilloscope data.

For information about the data layer that feeds this visualization system, see [Data Layer](#5). For details about protocol decoding that produces annotations to visualize, see [Protocol Decoding](#6). For UI components like toolbars and dialogs, see [User Interface Components](#8).

## View Architecture

PulseView uses a layered architecture for visualization, with `View` as the central orchestrator managing multiple sub-components.

### View Hierarchy

```mermaid
graph TD
    VB["ViewBase<br/>(abstract base)"]
    V["View<br/>trace view"]
    VP["Viewport<br/>signal canvas"]
    R["Ruler<br/>time scale"]
    H["Header<br/>signal names"]
    SA["CustomScrollArea<br/>scroll container"]
    SP["QSplitter<br/>layout manager"]
    
    VB -->|inherits| V
    V -->|owns| VP
    V -->|owns| R
    V -->|owns| H
    V -->|owns| SA
    V -->|owns| SP
    SA -->|contains| VP
    SP -->|manages| H
    SP -->|manages| SA
```

**Sources:** [pv/views/trace/view.hpp:83-565](), [pv/views/viewbase.hpp:66-143]()

### Key View Components

| Component | Class | Purpose |
|-----------|-------|---------|
| View | `pv::views::trace::View` | Main trace view, coordinates rendering and user interaction |
| Viewport | `pv::views::trace::Viewport` | Canvas widget where signals are painted |
| Ruler | `pv::views::trace::Ruler` | Displays time scale with tick marks |
| Header | `pv::views::trace::Header` | Shows signal names and labels |
| CustomScrollArea | `CustomScrollArea` | Scroll container for viewport |

**Sources:** [pv/views/trace/view.hpp:104-156](), [pv/views/trace/view.cpp:127-175]()

### View Initialization

The `View` class initializes its components in a specific layout:

```mermaid
graph LR
    SP["QSplitter"]
    HC["header_container<br/>(QWidget)"]
    TC["trace_container<br/>(QWidget)"]
    H["Header"]
    R["Ruler"]
    SA["CustomScrollArea"]
    VP["Viewport"]
    
    SP -->|left pane| HC
    SP -->|right pane| TC
    HC -->|contains| H
    TC -->|VBoxLayout| R
    TC -->|VBoxLayout| SA
    SA -->|viewport| VP
```

**Sources:** [pv/views/trace/view.cpp:136-174]()

## Trace Rendering Architecture

### Trace Class Hierarchy

All visual elements that span horizontally across the view inherit from the `Trace` class:

```mermaid
classDiagram
    TraceTreeItem <|-- Trace
    Trace <|-- Signal
    Signal <|-- LogicSignal
    LogicSignal <|-- AnalogSignal
    Trace <|-- DecodeTrace
    
    class Trace {
        +base_ SignalBase
        +segment_display_mode_
        +current_segment_
        +paint_back()
        +paint_mid()
        +paint_fore()
        +paint_label()
        +v_extents()
    }
    
    class Signal {
        +session_ Session
        +enabled()
        +set_name()
    }
    
    class LogicSignal {
        +signal_height_
        +paint_mid()
        +get_logic_segment_to_paint()
    }
    
    class AnalogSignal {
        +scale_
        +pos_vdivs_
        +neg_vdivs_
        +paint_trace()
        +paint_envelope()
        +paint_grid()
    }
    
    class DecodeTrace {
        +decode_signal_ DecodeSignal
        +rows_ DecodeTraceRow
        +draw_annotations()
        +draw_annotation()
    }
```

**Sources:** [pv/views/trace/trace.hpp:63-157](), [pv/views/trace/logicsignal.hpp:56-149](), [pv/views/trace/analogsignal.hpp:46-201](), [pv/views/trace/decodetrace.hpp:118-335]()

### Three-Phase Rendering Pipeline

Each trace renders in three phases during the paint cycle:

| Phase | Method | Purpose |
|-------|--------|---------|
| Background | `paint_back()` | Paint backgrounds, axes, grids |
| Mid-layer | `paint_mid()` | Paint signal waveforms and annotations |
| Foreground | `paint_fore()` | Paint labels, markers, overlays |

**Sources:** [pv/views/trace/trace.hpp:108-128](), [pv/views/trace/view.cpp:283]()

```mermaid
sequenceDiagram
    participant V as View
    participant VP as Viewport
    participant T as Trace
    participant LS as LogicSignal
    participant AS as AnalogSignal
    participant DT as DecodeTrace
    
    V->>VP: paint event
    VP->>T: paint_back(p, pp)
    T->>T: paint_axis()
    VP->>LS: paint_mid(p, pp)
    LS->>LS: get_logic_segment_to_paint()
    LS->>LS: paint edges and levels
    VP->>AS: paint_mid(p, pp)
    AS->>AS: paint_grid()
    AS->>AS: paint_trace() or paint_envelope()
    VP->>DT: paint_mid(p, pp)
    DT->>DT: draw_annotations()
    VP->>T: paint_fore(p, pp)
    T->>T: paint_label()
    T->>T: paint_hover_marker()
```

**Sources:** [pv/views/trace/view.cpp:277-354]()

## LogicSignal Rendering

`LogicSignal` renders digital (logic) waveforms with edge transitions.

### Rendering Strategy

LogicSignal uses subsampled edges for efficient rendering:

```mermaid
graph TD
    LSD["LogicSegment::get_subsampled_edges()"]
    PMI["paint_mid()"]
    EDGE["Draw edge transitions"]
    SAMP["Draw sampling points"]
    HIGH["Draw high areas (optional)"]
    
    PMI -->|samples_per_pixel| LSD
    LSD -->|vector of edges| EDGE
    EDGE --> SAMP
    EDGE --> HIGH
```

**Key rendering parameters:**
- `Oversampling = 2.0f` - oversampling factor for edge detection
- Sampling points shown when `samples_per_pixel < 0.25`
- High areas filled when `fill_high_areas_` is enabled

**Sources:** [pv/views/trace/logicsignal.cpp:153-291](), [pv/views/trace/logicsignal.hpp:61]()

### Edge Detection and Rendering

The edge rendering process:

1. Get subsampled edges from `LogicSegment` [pv/views/trace/logicsignal.cpp:194-196]()
2. Convert sample positions to pixel coordinates
3. Draw vertical lines at transitions [pv/views/trace/logicsignal.cpp:228-235]()
4. Optionally fill high regions [pv/views/trace/logicsignal.cpp:237-260]()
5. Draw sampling points if zoom is sufficient [pv/views/trace/logicsignal.cpp:204-211]()

**Sources:** [pv/views/trace/logicsignal.cpp:153-291]()

## AnalogSignal Rendering

`AnalogSignal` renders analog waveforms with two rendering modes based on zoom level.

### Dual Rendering Mode

```mermaid
graph TD
    PMI["paint_mid()"]
    CHK{samples_per_pixel < EnvelopeThreshold?}
    TRACE["paint_trace()<br/>individual samples"]
    ENV["paint_envelope()<br/>min/max envelopes"]
    GRID["paint_grid()<br/>voltage divisions"]
    
    PMI --> GRID
    PMI --> CHK
    CHK -->|yes, zoomed in| TRACE
    CHK -->|no, zoomed out| ENV
```

**Key Constants:**
- `EnvelopeThreshold = 64.0f` - threshold for switching rendering modes
- `TracePaintBlockSize = 1024 * 1024` - block size for trace painting

**Sources:** [pv/views/trace/analogsignal.cpp:89-90](), [pv/views/trace/analogsignal.cpp:249-294]()

### Trace Mode (Zoomed In)

When zoomed in, individual samples are rendered as connected points:

1. Fetch sample blocks from `AnalogSegment` [pv/views/trace/analogsignal.cpp:420-423]()
2. Convert samples to pixel coordinates [pv/views/trace/analogsignal.cpp:438-441]()
3. Draw polyline connecting samples [pv/views/trace/analogsignal.cpp:468-469]()
4. Optionally draw sampling point rectangles [pv/views/trace/analogsignal.cpp:448-463]()

**Sources:** [pv/views/trace/analogsignal.cpp:390-486]()

### Envelope Mode (Zoomed Out)

When zoomed out, min/max envelopes provide fast rendering:

1. Get envelope section from segment [pv/views/trace/analogsignal.cpp:500]()
2. Draw rectangles representing min/max range [pv/views/trace/analogsignal.cpp:511-528]()
3. Overlap adjacent samples to avoid gaps [pv/views/trace/analogsignal.cpp:519-520]()

**Sources:** [pv/views/trace/analogsignal.cpp:488-535]()

### Grid and Scale Display

AnalogSignal displays a voltage grid with major and minor divisions:

```mermaid
graph LR
    GRID["paint_grid()"]
    MAJ["Draw major divisions<br/>GridMajorColor"]
    MIN["Draw minor divisions<br/>GridMinorColor"]
    POS["Positive vdivs<br/>above centerline"]
    NEG["Negative vdivs<br/>below centerline"]
    
    GRID --> MAJ
    GRID --> MIN
    MAJ --> POS
    MAJ --> NEG
    MIN --> POS
    MIN --> NEG
```

The grid is drawn at intervals determined by `pos_vdivs_`, `neg_vdivs_`, and `div_height_`.

**Sources:** [pv/views/trace/analogsignal.cpp:340-388]()

## DecodeTrace Rendering

`DecodeTrace` visualizes protocol decoder annotations as colored regions with text labels.

### Annotation Rendering Architecture

```mermaid
graph TD
    PMI["paint_mid()"]
    GET["get_annotation_subset()<br/>from DecodeSignal"]
    DRAW["draw_annotations()"]
    BLOCK["draw_annotation_block()<br/>multiple annotations"]
    SINGLE["draw_annotation()<br/>single annotation"]
    RANGE["draw_range()<br/>time span"]
    INST["draw_instant()<br/>instant event"]
    
    PMI --> GET
    GET --> DRAW
    DRAW -->|many close annotations| BLOCK
    DRAW -->|sparse annotations| SINGLE
    SINGLE -->|has duration| RANGE
    SINGLE -->|point event| INST
```

**Sources:** [pv/views/trace/decodetrace.cpp:283-354](), [pv/views/trace/decodetrace.cpp:717-800]()

### Annotation Grouping Strategy

Annotations are grouped into blocks when they're close together in screen space:

1. Iterate through annotations in sample range [pv/views/trace/decodetrace.cpp:735]()
2. Check if annotation is wide enough for label [pv/views/trace/decodetrace.cpp:749-758]()
3. Check if gap to previous annotation exceeds 1 pixel [pv/views/trace/decodetrace.cpp:761]()
4. Either start new block or continue current block [pv/views/trace/decodetrace.cpp:762-792]()
5. Draw accumulated blocks [pv/views/trace/decodetrace.cpp:763-767]()

**Sources:** [pv/views/trace/decodetrace.cpp:717-800]()

### Annotation Drawing Types

| Drawing Method | When Used | Visual Representation |
|----------------|-----------|----------------------|
| `draw_instant()` | `start_sample == end_sample` | Circle with text |
| `draw_range()` | Normal duration | Hexagonal region with text |
| `draw_annotation_block()` | Multiple close annotations | Rectangle with pattern fill |

**Sources:** [pv/views/trace/decodetrace.cpp:802-925]()

### Row Expansion and Visibility

DecodeTrace supports expandable rows for detailed decoder views:

```mermaid
stateDiagram-v2
    [*] --> Collapsed
    Collapsed --> Expanding: user clicks marker
    Expanding --> Expanded: animation complete
    Expanded --> Collapsing: user clicks marker
    Collapsing --> Collapsed: animation complete
    
    note right of Expanding
        animation_step increases
        anim_height interpolated
    end note
    
    note right of Collapsing
        animation_step decreases
        anim_height interpolated
    end note
```

The `DecodeTraceRow` structure tracks row state including `expanded`, `expanding`, `collapsing`, and `animation_step`.

**Sources:** [pv/views/trace/decodetrace.hpp:87-103](), [pv/views/trace/decodetrace.cpp:669-714]()

## Coordinate Systems and Transformations

### ViewItemPaintParams

The `ViewItemPaintParams` structure provides coordinate transformation parameters for rendering:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `pixels_offset()` | double | Horizontal pixel offset |
| `scale()` | double | Time scale (seconds per pixel) |
| `offset()` | Timestamp | Time offset of left edge |
| `left()` | int | Left edge in widget coordinates |
| `right()` | int | Right edge in widget coordinates |

**Sources:** Used throughout [pv/views/trace/logicsignal.cpp:181-186](), [pv/views/trace/analogsignal.cpp:265-271](), [pv/views/trace/decodetrace.cpp:295]()

### Sample to Pixel Conversion

The standard formula for converting sample positions to screen pixels:

```
pixel_x = (sample_number / samples_per_pixel) - pixels_offset + left_edge
```

Where:
- `samples_per_pixel = samplerate * scale`
- `pixels_offset = pp.pixels_offset()`
- `left_edge = pp.left()`

**Sources:** [pv/views/trace/logicsignal.cpp:184-186](), [pv/views/trace/analogsignal.cpp:269-271]()

### Scale and Zoom Management

The `View` class manages zoom and panning:

```mermaid
graph TD
    ZOOM["zoom(steps, offset)"]
    SETZOOM["set_zoom(scale, offset)"]
    SETSCALE["set_scale(scale)"]
    SETOFF["set_offset(offset)"]
    CALC["calculate_tick_spacing()"]
    UPDATE["update_scroll()"]
    
    ZOOM --> SETZOOM
    SETZOOM --> SETSCALE
    SETZOOM --> SETOFF
    SETSCALE --> CALC
    SETSCALE --> UPDATE
    SETOFF --> UPDATE
```

**Zoom Scale Constraints:**
- `MaxScale = 1e9` (1 second per pixel)
- `MinScale = 1e-14` (very small time scale)

**Sources:** [pv/views/trace/view.hpp:94-95](), [pv/views/trace/view.cpp:824-832]()

## Segment Display Modes

PulseView supports multiple segment display modes for viewing captured data:

```mermaid
graph TD
    MODE{Segment Display Mode}
    LAST["ShowLastSegmentOnly<br/>Display newest segment"]
    LASTCOMP["ShowLastCompleteSegmentOnly<br/>Display last complete"]
    SINGLE["ShowSingleSegmentOnly<br/>User selectable segment"]
    ALL["ShowAllSegments<br/>Overlay all segments"]
    ACCUM["ShowAccumulatedIntensity<br/>Intensity-graded overlay"]
    
    MODE --> LAST
    MODE --> LASTCOMP
    MODE --> SINGLE
    MODE --> ALL
    MODE --> ACCUM
```

The mode is set via `View::set_segment_display_mode()` and propagated to all traces via `Trace::set_segment_display_mode()`.

**Sources:** [pv/views/trace/trace.hpp:70-81](), [pv/views/trace/view.cpp:778-822]()

## Performance Optimizations

### Viewport Update Throttling

View updates are throttled to prevent excessive redraws:

- Maximum update rate: `MaxTraceUpdateRate = 1 Hz` for DecodeTrace
- Updates queued via `delayed_trace_updater_` timer
- Prevents UI freezing during heavy decode operations

**Sources:** [pv/views/trace/decodetrace.cpp:94](), [pv/views/trace/decodetrace.cpp:209-212]()

### Render Region Clipping

Rendering is optimized by only drawing visible regions:

1. Calculate visible sample range from viewport coordinates [pv/views/trace/decodetrace.cpp:295]()
2. Request only relevant annotations from `DecodeSignal` [pv/views/trace/decodetrace.cpp:317-318]()
3. Skip drawing for off-screen annotations [pv/views/trace/decodetrace.cpp:815-816]()

**Sources:** [pv/views/trace/decodetrace.cpp:283-354]()

### Drawing Padding

A padding constant allows smooth scrolling by rendering slightly beyond viewport:

- `DrawPadding = 100` pixels
- Used in bounds checking: `(start > right + DrawPadding) || (end < left - DrawPadding)`

**Sources:** [pv/views/trace/decodetrace.cpp:92](), [pv/views/trace/decodetrace.cpp:815-816]()

---

# Page: Trace View System

# Trace View System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pv/views/trace/view.cpp](pv/views/trace/view.cpp)
- [pv/views/trace/view.hpp](pv/views/trace/view.hpp)
- [pv/views/viewbase.cpp](pv/views/viewbase.cpp)
- [pv/views/viewbase.hpp](pv/views/viewbase.hpp)

</details>



## Purpose and Scope

The Trace View System provides the primary visualization interface for displaying captured signal data in PulseView. It renders logic and analog signals as waveforms along a horizontal time axis, with support for zooming, panning, multiple segments, and interactive time markers. This document covers the `View` class and its associated UI components (`Viewport`, `Ruler`, `Header`), zoom/pan management, segment display modes, and the scrolling system.

For information about rendering individual signal traces, see [Signal Rendering](#7.2). For protocol decoder annotation visualization, see [DecodeTrace Rendering](#7.3). For the data model underlying these visualizations, see [Signal Data Model](#5.1).

---

## Architecture Overview

The Trace View System is centered around the `View` class, which inherits from `ViewBase` and `TraceTreeItemOwner`. The `View` orchestrates multiple specialized widgets in a split-pane layout and manages the temporal viewport (zoom level, time offset, visible time range).

### Class Hierarchy

```mermaid
classDiagram
    class ViewBase {
        <<QWidget>>
        +Session session_
        +bool is_main_view_
        +uint32_t current_segment_
        +vector~SignalBase~ signalbases_
        +get_type() ViewType
        +add_signalbase()
        +signals_changed()
    }
    
    class TraceTreeItemOwner {
        <<interface>>
        +session() Session
        +view() View
        +owner_visual_v_offset() int
    }
    
    class View {
        +Viewport* viewport_
        +Ruler* ruler_
        +Header* header_
        +CustomScrollArea* scrollarea_
        +QSplitter* splitter_
        +double scale_
        +Timestamp offset_
        +Timestamp ruler_offset_
        +Timestamp zero_offset_
        +vector~Signal~ signals_
        +vector~DecodeTrace~ decode_traces_
        +zoom()
        +set_scale_offset()
        +calculate_tick_spacing()
        +update_scroll()
    }
    
    ViewBase <|-- View
    TraceTreeItemOwner <|-- View
    
    View *-- Viewport
    View *-- Ruler
    View *-- Header
    View *-- CustomScrollArea
```

**Sources:** [pv/views/trace/view.hpp:83-582](), [pv/views/viewbase.hpp:66-138]()

### Key Responsibilities

| Component | Responsibility |
|-----------|---------------|
| `View` | Zoom/pan coordination, time axis management, layout orchestration |
| `Viewport` | Canvas for rendering signal traces |
| `Ruler` | Time axis with tick marks and labels |
| `Header` | Signal names and controls on the left side |
| `CustomScrollArea` | Custom scrolling behavior wrapper |

**Sources:** [pv/views/trace/view.cpp:127-266]()

---

## Widget Hierarchy and Layout

The `View` uses a `QSplitter` to divide the window into two resizable panes: the header (left) and the trace area (right). The trace area contains the ruler and viewport stacked vertically.

### Physical Layout Structure

```mermaid
graph TB
    View["View<br/>(QWidget)"]
    VBox["QVBoxLayout<br/>(root_layout)"]
    Split["QSplitter<br/>(splitter_)"]
    
    HeaderCont["Header Container<br/>(QWidget)"]
    HeaderLayout["QVBoxLayout<br/>(header_layout)"]
    Header["Header<br/>(header_)"]
    
    TraceCont["Trace Container<br/>(QWidget)"]
    TraceLayout["QVBoxLayout<br/>(trace_layout)<br/>spacing=0"]
    Ruler["Ruler<br/>(ruler_)"]
    Scroll["CustomScrollArea<br/>(scrollarea_)"]
    Viewport["Viewport<br/>(viewport_)"]
    
    View --> VBox
    VBox --> Split
    Split --> HeaderCont
    Split --> TraceCont
    
    HeaderCont --> HeaderLayout
    HeaderLayout --> Header
    
    TraceCont --> TraceLayout
    TraceLayout --> Ruler
    TraceLayout --> Scroll
    Scroll --> Viewport
```

**Sources:** [pv/views/trace/view.cpp:136-174]()

### Layout Construction Details

The constructor creates this hierarchy:

```
1. Root QVBoxLayout with no margins
2. QSplitter added to root layout
   - Handle width: 1 pixel (minimal rubber band)
   - Both panes non-collapsible
   - Left pane (header) has stretch factor 0
   - Right pane (traces) has stretch factor 1
3. Header container with top margin = ruler height
4. Trace container with ruler and scrollarea stacked vertically
```

**Sources:** [pv/views/trace/view.cpp:136-174]()

---

## Core Components

### View Class

The `View` class is the central coordinator. It manages the temporal viewport state and delegates rendering to child widgets.

**Key Member Variables:**

| Variable | Type | Purpose |
|----------|------|---------|
| `scale_` | `double` | Seconds per pixel (zoom level) |
| `offset_` | `Timestamp` | Time at left edge of viewport |
| `ruler_offset_` | `Timestamp` | Ruler display offset (includes zero_offset_) |
| `zero_offset_` | `Timestamp` | Custom zero point offset |
| `tick_period_` | `Timestamp` | Distance between major tick marks |
| `tick_prefix_` | `SIPrefix` | SI prefix for time labels (e.g., milli, micro) |
| `tick_precision_` | `unsigned int` | Number of decimal places |
| `segment_display_mode_` | `SegmentDisplayMode` | How to show multiple segments |
| `current_segment_` | `uint32_t` | Currently displayed segment ID |

**Sources:** [pv/views/trace/view.hpp:527-551]()

### CustomScrollArea

A specialized `QAbstractScrollArea` that filters viewport events to prevent default Qt handling of mouse and paint events, allowing the `Viewport` widget to handle them directly.

```mermaid
graph LR
    CustomScrollArea["CustomScrollArea::viewportEvent()"]
    Filter{"Event Type?"}
    Pass["Return false<br/>(let widget handle)"]
    Default["QAbstractScrollArea::viewportEvent()<br/>(default handling)"]
    
    CustomScrollArea --> Filter
    Filter -->|"Paint, Mouse,<br/>Wheel, Touch"| Pass
    Filter -->|"Other"| Default
```

**Sources:** [pv/views/trace/view.cpp:104-125]()

### Zoom Scale Constraints

The `View` enforces strict zoom limits:

```cpp
const Timestamp View::MaxScale("1e9");      // Most zoomed out: 1 billion seconds/pixel
const Timestamp View::MinScale("1e-14");    // Most zoomed in: 100 femtoseconds/pixel
```

The scale is clamped between these values in [pv/views/trace/view.cpp:1226-1228]().

**Sources:** [pv/views/trace/view.cpp:94-95]()

---

## Zoom and Pan System

### Time Coordinate System

The `View` maintains two offset values:

- **`offset_`**: Internal time offset representing the absolute time at the left edge of the viewport
- **`ruler_offset_`**: Display offset shown on the ruler, calculated as `offset_ + zero_offset_`

The `zero_offset_` allows users to set a custom reference point (e.g., trigger position as time zero).

```mermaid
graph LR
    AbsTime["Absolute Time<br/>(from device)"]
    ZeroOff["+ zero_offset_"]
    Offset["offset_<br/>(left edge)"]
    RulerOff["ruler_offset_<br/>(displayed time)"]
    
    AbsTime --> ZeroOff
    ZeroOff --> Offset
    Offset --> RulerOff
    
    style Offset fill:#f9f9f9
    style RulerOff fill:#f9f9f9
```

**Sources:** [pv/views/trace/view.cpp:593-623]()

### Zoom Operations

The `View` provides multiple zoom entry points:

| Method | Description |
|--------|-------------|
| `zoom(double steps)` | Zoom in/out by specified steps around viewport center |
| `zoom(double steps, int offset)` | Zoom around specific pixel offset |
| `zoom_fit(bool gui_state)` | Fit all data in viewport |
| `set_zoom(double scale, int offset)` | Low-level zoom setter |
| `set_scale_offset(double scale, Timestamp offset)` | Set both scale and offset atomically |

**Zoom Implementation:**

The `zoom()` method uses a 1.5x multiplier per step:

```cpp
// From pv/views/trace/view.cpp:829-832
void View::zoom(double steps, int offset)
{
    set_zoom(scale_ * pow(3.0 / 2.0, -steps), offset);
}
```

The `set_zoom()` method calculates the new offset to keep the specified pixel position fixed:

```
cursor_offset = offset_ + scale_ * offset_pixels
new_offset = cursor_offset - new_scale * offset_pixels
```

**Sources:** [pv/views/trace/view.cpp:824-832](), [pv/views/trace/view.cpp:1219-1229]()

### Zoom to Fit

The `zoom_fit()` method calculates the time extents of all visible data and sets the scale to show it all:

1. Call `get_time_extents()` to find earliest and latest samples
2. Calculate required scale: `delta / viewport_width`
3. Clamp to `MinScale`/`MaxScale`
4. Set scale and offset to show full range

**Sources:** [pv/views/trace/view.cpp:834-857]()

### Tick Spacing Calculation

The `calculate_tick_spacing()` method determines appropriate tick marks for the ruler:

```mermaid
graph TD
    Start["calculate_tick_spacing()"]
    MinWidth["min_width = 10.0"]
    Loop{"Iterate"}
    CalcPeriod["min_period = scale * min_width"]
    Order["order = floor(log10(min_period))"]
    TryUnits["Try ScaleUnits 1, 2, 5<br/>with order_decimal"]
    CheckFit{"Labels fit?"}
    IncWidth["min_width += 10"]
    Done["Set tick_period_,<br/>tick_prefix_,<br/>tick_precision_"]
    
    Start --> MinWidth
    MinWidth --> Loop
    Loop --> CalcPeriod
    CalcPeriod --> Order
    Order --> TryUnits
    TryUnits --> CheckFit
    CheckFit -->|No| IncWidth
    IncWidth --> Loop
    CheckFit -->|Yes| Done
```

The algorithm:
1. Start with a minimum spacing of 10 pixels
2. Calculate the minimum time period for that spacing
3. Find the nearest "nice" value using scale units {1, 2, 5} × 10^order
4. Format a sample label and check if it fits
5. If labels collide, increase spacing and retry

**Sources:** [pv/views/trace/view.cpp:1231-1297]()

---

## Segment Display Modes

The `View` supports multiple ways to display segmented acquisitions (e.g., from repeated triggers):

### Display Modes

```mermaid
graph TD
    SegMode["Trace::SegmentDisplayMode"]
    
    ShowLast["ShowLastSegmentOnly<br/>Display only newest segment"]
    ShowLastComplete["ShowLastCompleteSegmentOnly<br/>Display last fully captured"]
    ShowSingle["ShowSingleSegmentOnly<br/>User-selected segment"]
    ShowAll["ShowAllSegments<br/>Overlay all segments"]
    ShowAccum["ShowAccumulatedIntensity<br/>Intensity graded overlay"]
    
    SegMode --> ShowLast
    SegMode --> ShowLastComplete
    SegMode --> ShowSingle
    SegMode --> ShowAll
    SegMode --> ShowAccum
```

**Sources:** [pv/views/trace/view.cpp:778-822]()

### Mode Behavior

| Mode | Current Segment Selection | Segment Selectable? |
|------|--------------------------|-------------------|
| `ShowLastSegmentOnly` | Automatically set to latest segment | No |
| `ShowLastCompleteSegmentOnly` | Latest complete segment | No |
| `ShowSingleSegmentOnly` | User-specified | Yes |
| `ShowAllSegments` | N/A (all shown) | No |
| `ShowAccumulatedIntensity` | N/A (all shown) | No |

When the mode changes, `set_segment_display_mode()` updates all signals and decode traces:

```cpp
// From pv/views/trace/view.cpp:780-783
for (const shared_ptr<Signal>& signal : signals_)
    signal->set_segment_display_mode(mode);
```

**Sources:** [pv/views/trace/view.cpp:778-822]()

---

## Time Markers

The `View` manages three types of time markers:

### Marker Types

```mermaid
classDiagram
    class TimeItem {
        <<abstract>>
        +set_time(Timestamp)
        +get_time() Timestamp
    }
    
    class CursorPair {
        +Cursor first_
        +Cursor second_
        +delta() Timestamp
    }
    
    class Cursor {
        +Timestamp time_
    }
    
    class Flag {
        +Timestamp time_
        +QString text_
    }
    
    class TriggerMarker {
        +Timestamp time_
    }
    
    TimeItem <|-- CursorPair
    TimeItem <|-- Cursor
    TimeItem <|-- Flag
    TimeItem <|-- TriggerMarker
    
    CursorPair *-- Cursor : "2"
```

**Sources:** [pv/views/trace/view.hpp:554-559]()

### Cursor Management

The `View` maintains a `CursorPair` that can be shown or hidden:

```cpp
// From view.hpp
bool show_cursors_;
shared_ptr<CursorPair> cursors_;
```

Key methods:
- `show_cursors(bool show)` - Toggle visibility
- `set_cursors(Timestamp& first, Timestamp& second)` - Set positions
- `center_cursors()` - Place at 40% and 60% of viewport width

**Sources:** [pv/views/trace/view.cpp:973-1010]()

### Flags

Flags are user-created time markers labeled alphabetically ('A', 'B', 'C', ...):

```cpp
// From view.cpp:1012-1023
shared_ptr<Flag> View::add_flag(const Timestamp& time)
{
    shared_ptr<Flag> flag = make_shared<Flag>(*this, time, 
        QString("%1").arg(next_flag_text_));
    flags_.push_back(flag);
    
    next_flag_text_ = (next_flag_text_ >= 'Z') ? 'A' : (next_flag_text_ + 1);
    
    time_item_appearance_changed(true, true);
    return flag;
}
```

**Sources:** [pv/views/trace/view.cpp:1012-1040]()

### Trigger Markers

Trigger markers are automatically created when triggers occur. They are stored in `trigger_markers_` and updated when the current segment changes:

```cpp
// From view.cpp:754-758
vector<util::Timestamp> triggers = session_.get_triggers(current_segment_);

trigger_markers_.clear();
for (util::Timestamp timestamp : triggers)
    trigger_markers_.push_back(make_shared<TriggerMarker>(*this, timestamp));
```

**Sources:** [pv/views/trace/view.cpp:743-766]()

---

## Scrolling System

### Custom Scroll Behavior

The `View` implements custom scrolling with several special features:

1. **Horizontal Scrolling**: Linked to time offset
2. **Vertical Scrolling**: Manages signal trace positions
3. **Sticky Scrolling**: Auto-scroll to follow new data
4. **Scroll Limits**: Prevents scrolling beyond data extents

### Horizontal Scroll Bar

The horizontal scrollbar represents the time axis. The `update_scroll()` method calculates the scrollbar range based on data extents:

```cpp
// Calculate total time span
get_scroll_layout(length, offset);
length = max(length - areaSize.width(), 0.0);

// Map to scrollbar
if (length < MaxScrollValue) {
    hscrollbar->setRange(0, length);
    hscrollbar->setSliderPosition(offset.convert_to<double>());
} else {
    // Proportional mapping for very large ranges
    hscrollbar->setRange(0, MaxScrollValue);
    hscrollbar->setSliderPosition(
        (offset_ * MaxScrollValue / (scale_ * length)).convert_to<double>());
}
```

**Sources:** [pv/views/trace/view.cpp:1323-1353]()

### Vertical Scroll Bar

The vertical scrollbar controls which traces are visible. The range is set based on trace extents:

```cpp
const pair<int, int> extents = v_extents();

vscrollbar->setRange(extents.first - areaSize.height() + top_margin,
                     extents.second - btm_margin);
```

The `ViewScrollMargin` (50 pixels) prevents traces from being scrolled completely out of view.

**Sources:** [pv/views/trace/view.cpp:1355-1368](), [pv/views/trace/view.cpp:100]()

### Sticky Scrolling

Sticky scrolling automatically pans the view to keep newly acquired data visible. When enabled, the view scrolls to the end as new samples arrive. This feature is disabled when the user manually pans during acquisition:

```cpp
// From view.cpp:891-905
if ((scale_ == scale) && (offset_ != offset) &&
    (session_.get_capture_state() == Session::Running)) {
    
    if (sticky_scrolling_) {
        sticky_scrolling_ = false;
        sticky_scrolling_changed(false);
    }
    
    if (always_zoom_to_fit_) {
        always_zoom_to_fit_ = false;
        always_zoom_to_fit_changed(false);
    }
}
```

**Sources:** [pv/views/trace/view.cpp:891-905]()

---

## Zero Position Management

The `View` allows users to set a custom zero position for the time axis. This is useful for measuring times relative to a specific event (e.g., a trigger).

### Zero Offset Calculation

Two modes exist:
1. **Manual Zero Position**: User explicitly sets via `set_zero_position()`
2. **Automatic Trigger Zero**: First trigger of current segment becomes zero

```cpp
void View::reset_zero_position()
{
    zero_offset_ = 0;
    
    // Check if trigger should be zero time
    GlobalSettings settings;
    bool trigger_is_zero_time = 
        settings.value(GlobalSettings::Key_View_TriggerIsZeroTime).toBool();
    
    if (trigger_is_zero_time) {
        vector<util::Timestamp> triggers = session_.get_triggers(current_segment_);
        if (triggers.size() > 0)
            zero_offset_ = triggers.front();
    }
    
    custom_zero_offset_set_ = false;
    set_offset(offset_, true);  // Force update
    ruler_->update();
}
```

The `ruler_offset_` displayed on the ruler is always `offset_ + zero_offset_`.

**Sources:** [pv/views/trace/view.cpp:625-645]()

---

## Edge Snapping

The `View` provides edge snapping functionality to help users align cursors and markers to signal transitions.

### Snapping Algorithm

The `get_nearest_level_change()` method finds the closest edge to the cursor:

```mermaid
graph TD
    Start["get_nearest_level_change(QPoint p)"]
    CheckDist{"snap_distance_ > 0?"}
    ReturnNone["Return -1<br/>(snapping disabled)"]
    BuildList["Build list of signals to check"]
    GetEdges["For each signal:<br/>get_nearest_level_changes(sample_num)"]
    CalcDelta["Calculate pixel distance<br/>to each edge"]
    MarkDense{"Both edges<br/>within snap distance?"}
    SetDense["Mark signal as dense"]
    FindBest["Find closest non-dense edge"]
    CheckFallback{"Non-dense found?"}
    FindDense["Find closest dense edge"]
    Return["Return sample number"]
    
    Start --> CheckDist
    CheckDist -->|No| ReturnNone
    CheckDist -->|Yes| BuildList
    BuildList --> GetEdges
    GetEdges --> CalcDelta
    CalcDelta --> MarkDense
    MarkDense -->|Yes| SetDense
    SetDense --> FindBest
    MarkDense -->|No| FindBest
    FindBest --> CheckFallback
    CheckFallback -->|Yes| Return
    CheckFallback -->|No| FindDense
    FindDense --> Return
```

**Sources:** [pv/views/trace/view.cpp:1052-1151]()

### Dense Signal Handling

When signal edges are very close together (both within `snap_distance_`), the signal is marked as "dense". The algorithm prefers snapping to non-dense signals first, falling back to dense signals only if no suitable edge is found on clearer signals.

**Sources:** [pv/views/trace/view.cpp:1105-1141]()

---

## Settings Persistence

### Saved Settings

The `View` persists the following state to `QSettings`:

| Setting Key | Type | Description |
|------------|------|-------------|
| `"scale"` | `double` | Zoom level (seconds per pixel) |
| `"offset"` | `Timestamp` | Time offset |
| `"zero_offset"` | `Timestamp` | Custom zero position (if set) |
| `"v_offset"` | `int` | Vertical scroll position |
| `"splitter_state"` | `QByteArray` | Header/trace pane sizes |
| `"segment_display_mode"` | `int` | Segment display mode enum value |

Additionally, each signal's settings are saved in a group named by its internal name.

**Sources:** [pv/views/trace/view.cpp:496-517]()

### Restoration Challenges

Settings restoration has timing constraints. The vertical offset cannot be reliably restored in `restore_settings()` because the view is not yet visible and properly sized. The `eventFilter()` handles this:

```cpp
// From view.cpp:1568-1591
if (type == QEvent::Show) {
    update_layout();
    
    if (restoring_state_)
        determine_if_header_was_shrunk();
    else
        resize_header_to_fit();
    
    if (scroll_needs_defaults_) {
        set_scroll_default();
        scroll_needs_defaults_ = false;
    }
    
    if (restoring_state_)
        set_v_offset(saved_v_offset_);
}
```

The actual vertical offset is applied when the `QEvent::Show` event is received, after the widget is fully laid out.

**Sources:** [pv/views/trace/view.cpp:519-558](), [pv/views/trace/view.cpp:1568-1591]()

---

## Keyboard Shortcuts

The `View` registers several keyboard shortcuts:

| Key | Action | Implementation |
|-----|--------|----------------|
| `+` / Up Arrow | Zoom In | [view.cpp:218-229]() |
| `-` / Down Arrow | Zoom Out | [view.cpp:222-229]() |
| `Home` | Scroll to Start | [view.cpp:231-237]() |
| `End` | Scroll to End | [view.cpp:235-237]() |
| `1` | Grab Left Ruler | [view.cpp:239-243]() |
| `2` | Grab Right Ruler | [view.cpp:245-249]() |
| `Escape` | Cancel Grab | [view.cpp:251-255]() |

**Sources:** [pv/views/trace/view.cpp:217-256]()

---

## Event Handling

### Mouse Event Filtering

The `View` installs itself as an event filter on viewport, ruler, and header widgets:

```cpp
viewport_->installEventFilter(this);
ruler_->installEventFilter(this);
header_->installEventFilter(this);
```

The `eventFilter()` method tracks mouse position and updates `hover_point_` and `hover_widget_`:

```cpp
if (type == QEvent::MouseMove) {
    if (object)
        hover_widget_ = qobject_cast<QWidget*>(object);
    
    const QMouseEvent *mouse_event = (QMouseEvent*)event;
    if (object == viewport_)
        hover_point_ = mouse_event->pos();
    else if (object == ruler_)
        hover_point_ = mouse_event->pos();
    else if (object == header_)
        hover_point_ = QPoint(0, mouse_event->y());
    else
        hover_point_ = QPoint(-1, -1);
    
    update_hover_point();
}
```

**Sources:** [pv/views/trace/view.cpp:176-178](), [pv/views/trace/view.cpp:1518-1594]()

### Widget Grabbing

When a time marker is "grabbed" (for dragging), the `grabbed_widget_` pointer is set. Mouse move events then update the marker position with optional edge snapping:

```cpp
if (grabbed_widget_) {
    int64_t nearest = get_nearest_level_change(hover_point_);
    pv::util::Timestamp mouse_time = offset_ + hover_point_.x() * scale_;
    
    if (nearest == -1) {
        grabbed_widget_->set_time(mouse_time);
    } else {
        grabbed_widget_->set_time(nearest / 
            get_signal_under_mouse_cursor()->base()->get_samplerate());
    }
}
```

**Sources:** [pv/views/trace/view.cpp:1543-1552]()

---

## Signal and DecodeTrace Management

The `View` maintains separate lists for signals and decode traces. When signal bases are added or removed from the session, the `View` creates corresponding visualization objects:

### Signal Creation

```cpp
void View::add_signalbase(const shared_ptr<data::SignalBase> signalbase)
{
    ViewBase::add_signalbase(signalbase);
    
    shared_ptr<Signal> signal;
    
    switch (signalbase->type()) {
    case SignalBase::LogicChannel:
        signal = shared_ptr<Signal>(new LogicSignal(session_, signalbase));
        break;
    case SignalBase::AnalogChannel:
        signal = shared_ptr<Signal>(new AnalogSignal(session_, signalbase));
        break;
    case SignalBase::MathChannel:
        signal = shared_ptr<Signal>(new MathSignal(session_, signalbase));
        break;
    default:
        assert(false);
        break;
    }
    
    signals_.push_back(signal);
    signal->set_segment_display_mode(segment_display_mode_);
    signal->set_current_segment(current_segment_);
}
```

**Sources:** [pv/views/trace/view.cpp:354-394]()

### Settings Synchronization

For secondary views (non-main views), signal settings are copied from the main view:

```cpp
if (!is_main_view()) {
    shared_ptr<View> main_tv = dynamic_pointer_cast<View>(session_.main_view());
    shared_ptr<Signal> main_signal = main_tv->get_signal_by_signalbase(signalbase);
    if (main_signal)
        signal->restore_settings(main_signal->save_settings());
}
```

**Sources:** [pv/views/trace/view.cpp:384-390]()

---

## Summary

The Trace View System provides a sophisticated multi-component visualization interface:

- **View** orchestrates layout, zoom, pan, and temporal navigation
- **Viewport** renders signal traces (delegated to individual Signal objects)
- **Ruler** displays the time axis with calculated tick spacing
- **Header** shows signal names and allows vertical reordering
- **CustomScrollArea** provides custom scroll behavior

The system supports complex scenarios including:
- Multi-segment acquisitions with various display modes
- High dynamic range zoom (14 orders of magnitude)
- Custom zero positions and ruler offsets
- Interactive time markers (cursors, flags, triggers)
- Edge snapping for precise cursor placement
- Automatic tick spacing calculation
- Settings persistence and restoration

**Sources:** [pv/views/trace/view.cpp:1-2457](), [pv/views/trace/view.hpp:1-589]()

---

# Page: Signal Rendering

# Signal Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pv/views/trace/analogsignal.cpp](pv/views/trace/analogsignal.cpp)
- [pv/views/trace/analogsignal.hpp](pv/views/trace/analogsignal.hpp)
- [pv/views/trace/logicsignal.cpp](pv/views/trace/logicsignal.cpp)
- [pv/views/trace/logicsignal.hpp](pv/views/trace/logicsignal.hpp)
- [pv/views/trace/signal.cpp](pv/views/trace/signal.cpp)
- [pv/views/trace/signal.hpp](pv/views/trace/signal.hpp)
- [pv/views/trace/trace.cpp](pv/views/trace/trace.cpp)
- [pv/views/trace/trace.hpp](pv/views/trace/trace.hpp)

</details>



This page documents the signal rendering system in PulseView, which transforms stored sample data into visual waveforms displayed on screen. The rendering system handles both digital (logic) and analog signals, with optimizations for different zoom levels and customizable visual settings.

For information about the trace view system that hosts these signals, see [Trace View System](#7.1). For protocol decoder annotation rendering, see [DecodeTrace Rendering](#7.3). For the underlying data storage structures, see [Data Storage and Segments](#5.2).

## Rendering Architecture

PulseView uses a three-layer painting architecture where each trace draws itself in multiple passes. This allows proper z-ordering of visual elements across all traces.

### Three-Layer Rendering System

```mermaid
graph TD
    VP["Viewport::paintEvent()"] --> Layer1["Layer 1: Background"]
    VP --> Layer2["Layer 2: Mid (Signal Data)"]
    VP --> Layer3["Layer 3: Foreground"]
    
    Layer1 --> PB1["Trace::paint_back()"]
    Layer1 --> PB2["Signal::paint_back()"]
    Layer1 --> PB3["AnalogSignal::paint_back()"]
    
    Layer2 --> PM1["LogicSignal::paint_mid()"]
    Layer2 --> PM2["AnalogSignal::paint_mid()"]
    
    Layer3 --> PF1["LogicSignal::paint_fore()"]
    Layer3 --> PF2["AnalogSignal::paint_fore()"]
    
    PB3 --> Grid["paint_grid()"]
    PB3 --> Thresh["Threshold Backgrounds"]
    
    PM1 --> Edges["Edge Lines"]
    PM1 --> Caps["High/Low Caps"]
    PM1 --> SP1["Sampling Points"]
    
    PM2 --> Decide{"samples_per_pixel < EnvelopeThreshold?"}
    Decide -->|Yes| PT["paint_trace()"]
    Decide -->|No| PE["paint_envelope()"]
    
    PF1 --> TrigMarker["Trigger Markers"]
    PF1 --> HoverMarker["Hover Marker"]
    
    PF2 --> InfoText["V/div Info Text"]
    PF2 --> HoverValue["Value at Hover"]
```

**Sources:** [pv/views/trace/trace.cpp:299-314](), [pv/views/trace/signal.cpp:126-130](), [pv/views/trace/logicsignal.cpp:153-307](), [pv/views/trace/analogsignal.cpp:200-294]()

The three layers ensure correct visual ordering:
- **Background layer**: Colored backgrounds, grids, threshold regions
- **Mid layer**: The actual signal waveforms and data
- **Foreground layer**: Overlays like trigger markers, info text, hover indicators

### Class Hierarchy

```mermaid
classDiagram
    TraceTreeItem <|-- Trace
    Trace <|-- Signal
    Signal <|-- LogicSignal
    LogicSignal <|-- AnalogSignal
    
    class TraceTreeItem {
        <<abstract>>
        +owner_
    }
    
    class Trace {
        +base_: shared_ptr~SignalBase~
        +segment_display_mode_
        +current_segment_
        +paint_back()
        +paint_axis()
        +paint_hover_marker()
    }
    
    class Signal {
        +session_
        +paint_back()
        +enabled()
    }
    
    class LogicSignal {
        +signal_height_
        +high_level_offset_
        +low_level_offset_
        +paint_mid()
        +paint_fore()
        +paint_caps()
        +get_logic_segment_to_paint()
    }
    
    class AnalogSignal {
        +scale_
        +pos_vdivs_
        +neg_vdivs_
        +div_height_
        +display_type_
        +paint_back()
        +paint_mid()
        +paint_fore()
        +paint_grid()
        +paint_trace()
        +paint_envelope()
    }
```

**Sources:** [pv/views/trace/trace.hpp:63-222](), [pv/views/trace/signal.hpp:60-114](), [pv/views/trace/logicsignal.hpp:56-161](), [pv/views/trace/analogsignal.hpp:46-201]()

## LogicSignal Rendering

`LogicSignal` renders digital (binary) signals as high/low waveforms with sharp edges.

### Edge-Based Rendering

Logic signals are rendered using edge information rather than raw samples. The segment provides subsampled edges optimized for the current zoom level.

```mermaid
graph LR
    LSD["LogicSegment::get_subsampled_edges()"] --> Edges["vector&lt;pair&lt;int64_t, bool&gt;&gt;"]
    Edges --> EdgeLines["Edge Vertical Lines"]
    Edges --> CapLines["Horizontal Cap Lines"]
    Edges --> SampPts["Sampling Points (optional)"]
    
    EdgeLines --> QPainter1["p.drawLines()"]
    CapLines --> QPainter2["p.drawLines() High/Low"]
    SampPts --> QPainter3["p.drawRects()"]
    
    Config1["Oversampling = 2.0f"] --> LSD
    Config2["base_->logic_bit_index()"] --> LSD
    Config3["show_sampling_points_"] --> SampPts
    Config4["fill_high_areas_"] --> HighFill["High Area Rectangles"]
    HighFill --> QPainter4["p.drawRects()"]
```

**Sources:** [pv/views/trace/logicsignal.cpp:153-307]()

### Paint Mid Implementation

The `paint_mid()` method follows this sequence:

| Step | Action | Key Variables |
|------|--------|---------------|
| 1 | Calculate time range | `start_sample`, `end_sample` from `pp.offset()` and `pp.width()` |
| 2 | Get subsampled edges | `segment->get_subsampled_edges()` with `Oversampling = 2.0f` |
| 3 | Calculate pixel positions | `samples_per_pixel`, `pixels_offset` |
| 4 | Render edge lines | Vertical lines at transitions using `EdgeColor` |
| 5 | Render high/low caps | Horizontal lines using `HighColor` and `LowColor` |
| 6 | Optionally fill high areas | Rectangles filled with `high_fill_color_` |
| 7 | Optionally draw sampling points | Small rectangles using `SamplingPointColor` |

**Sources:** [pv/views/trace/logicsignal.cpp:153-307]()

### Visual Elements

```mermaid
graph TD
    subgraph "Logic Signal Visual Components"
        BG["Background: BrightGrayBGColor / DarkGrayBGColor"]
        Edges["Edge Lines: EdgeColor (0x80, 0x80, 0x80)"]
        High["High Caps: HighColor (0x00, 0xC0, 0x00)"]
        Low["Low Caps: LowColor (0xC0, 0x00, 0x00)"]
        Fill["High Fill: high_fill_color_ (optional)"]
        Samp["Sampling Points: SamplingPointColor (0x77, 0x77, 0x77)"]
        Trig["Trigger Marker: TriggerMarkerBackgroundColor"]
    end
    
    Settings1["GlobalSettings::Key_View_ShowSamplingPoints"] --> Samp
    Settings2["GlobalSettings::Key_View_FillSignalHighAreas"] --> Fill
    Settings3["GlobalSettings::Key_View_FillSignalHighAreaColor"] --> Fill
    
    Trig --> Icons["TriggerMarkerIcons[8]"]
```

**Sources:** [pv/views/trace/logicsignal.cpp:66-87](), [pv/views/trace/logicsignal.cpp:99-106]()

### Level Offset Calculation

Logic signals use offsets to position high and low levels within the trace height:

```
high_level_offset_ = low_level_offset_ - signal_height_
low_level_offset_ = 0.5f
```

For analog signals with logic conversion, the offsets are adjusted based on vertical divisions:

```
high_level_offset_ = -min(pos_vdivs_, 1) * div_height_ + signal_margin + 0.5f
low_level_offset_ = min(neg_vdivs_, 1) * div_height_ - signal_margin - 0.5f
```

**Sources:** [pv/views/trace/logicsignal.cpp:627-631](), [pv/views/trace/analogsignal.cpp:578-587]()

## AnalogSignal Rendering

`AnalogSignal` renders continuous analog waveforms with support for vertical scaling, grids, and conversion to logic levels.

### Display Modes

`AnalogSignal` supports three display modes controlled by the `DisplayType` enum:

| Display Type | Value | Behavior |
|--------------|-------|----------|
| `DisplayAnalog` | 0 | Show only analog trace |
| `DisplayConverted` | 1 | Show only converted logic trace |
| `DisplayBoth` | 2 | Show both analog and logic traces |

**Sources:** [pv/views/trace/analogsignal.hpp:68-72]()

### Trace vs Envelope Rendering

The rendering method depends on the zoom level, determined by `samples_per_pixel`:

```mermaid
graph TD
    PMid["paint_mid()"] --> Calc["Calculate samples_per_pixel"]
    Calc --> Decision{"samples_per_pixel < EnvelopeThreshold?"}
    
    Decision -->|"Yes (< 64.0)"| Trace["paint_trace()"]
    Decision -->|"No (>= 64.0)"| Envelope["paint_envelope()"]
    
    Trace --> GetSamples["segment->get_samples()"]
    GetSamples --> Block["Process in TracePaintBlockSize chunks"]
    Block --> Points["Build QPointF array"]
    Points --> DrawLines["p.drawLine() per sample"]
    DrawLines --> OptSamp["Optional: sampling points"]
    
    Envelope --> GetEnv["segment->get_envelope_section()"]
    GetEnv --> EnvData["EnvelopeSection with min/max"]
    EnvData --> Rects["Build QRectF array"]
    Rects --> DrawRects["p.drawRects()"]
```

**Sources:** [pv/views/trace/analogsignal.cpp:259-294]()

### Trace Rendering (Zoomed In)

When `samples_per_pixel < 64.0`, individual samples are rendered using `paint_trace()`:

```mermaid
graph LR
    Start["start_sample to end_sample"] --> BlockSize["TracePaintBlockSize = 1MB chunks"]
    BlockSize --> Fetch["segment->get_samples()"]
    Fetch --> Transform["Transform to screen coordinates"]
    Transform --> Points["Array of QPointF"]
    
    Transform --> AbsX["abs_x = sample / samples_per_pixel - pixels_offset"]
    Transform --> Y["y - sample_value * scale_"]
    
    Points --> DrawLines["Manual p.drawLine() loop"]
    
    Transform --> OptCheck{"show_sampling_points_ || paint_thr_dots?"}
    OptCheck -->|Yes| SampPts["sampling_points vector"]
    SampPts --> ColorCode["Color by threshold state"]
    SampPts --> DrawSamp["p.drawRects()"]
    
    Transform --> HoverCheck{"show_hover_marker_?"}
    HoverCheck -->|Yes| BuildLUT["process_next_sample_value()"]
    BuildLUT --> LookupTable["value_at_pixel_pos_"]
```

**Sources:** [pv/views/trace/analogsignal.cpp:390-486]()

The trace painting processes samples in blocks to manage memory:

```cpp
const int64_t TracePaintBlockSize = 1024 * 1024;  // 4 MiB (due to float)
```

This prevents excessive memory allocation for very long sample ranges.

**Sources:** [pv/views/trace/analogsignal.cpp:89]()

### Envelope Rendering (Zoomed Out)

When `samples_per_pixel >= 64.0`, envelopes are used for efficient rendering:

```mermaid
graph TD
    GetEnv["segment->get_envelope_section()"] --> EnvSec["EnvelopeSection"]
    EnvSec --> Scale["e.scale, e.start"]
    EnvSec --> Samples["e.samples array"]
    EnvSec --> Length["e.length"]
    
    Samples --> MinMax["EnvelopeSample { min, max }"]
    
    Loop["For each sample i"] --> CalcX["x = (e.scale * i + e.start) / samples_per_pixel"]
    Loop --> Overlap["Overlap with next sample"]
    Overlap --> Top["t = y - min(s->min, (s+1)->max) * scale_"]
    Overlap --> Bottom["b = y - max(s->max, (s+1)->min) * scale_"]
    
    Top --> Height["h = b - t"]
    Bottom --> Height
    Height --> MinHeight["Ensure |h| >= 1 pixel"]
    MinHeight --> Rect["QRectF(x, t, 1.0f, h)"]
    
    Rect --> DrawAll["p.drawRects(rects, e.length)"]
```

**Sources:** [pv/views/trace/analogsignal.cpp:488-535]()

The envelope rendering leverages pre-computed min/max values stored in `AnalogSegment::envelope_levels_[10]` for efficient zoomed-out display.

### Vertical Scaling System

Analog signals use a division-based scaling system similar to oscilloscopes:

```mermaid
graph TD
    Params["User Parameters"] --> PosDiv["pos_vdivs_: positive divisions"]
    Params --> NegDiv["neg_vdivs_: negative divisions"]
    Params --> DivH["div_height_: pixels per division"]
    Params --> ScaleIdx["scale_index_: resolution selector"]
    
    ScaleIdx --> Resolution["resolution_ = get_resolution(scale_index_)"]
    Resolution --> Values["1, 2, 5, 10, 20, 50, ... V/div"]
    
    Resolution --> CalcScale["scale_ = div_height_ / resolution_"]
    DivH --> CalcScale
    
    CalcScale --> Transform["screen_y = center_y - sample_value * scale_"]
    
    Extents["v_extents()"] --> Top["top = -pos_vdivs_ * div_height_"]
    Extents --> Bottom["bottom = neg_vdivs_ * div_height_"]
```

**Sources:** [pv/views/trace/analogsignal.cpp:561-576](), [pv/views/trace/analogsignal.cpp:192-198]()

The `get_resolution()` function provides standard 1-2-5 sequences:

```cpp
float get_resolution(int scale_index) {
    const float seq[] = {1.0f, 2.0f, 5.0f};
    const int offset = numeric_limits<int>::max() / (2 * countof(seq));
    const div_t d = div((int)(scale_index + countof(seq) * offset), countof(seq));
    return powf(10.0f, d.quot - offset) * seq[d.rem];
}
```

This generates: 0.01, 0.02, 0.05, 0.1, 0.2, 0.5, 1, 2, 5, 10, 20, 50, 100, ...

**Sources:** [pv/views/trace/analogsignal.cpp:561-570]()

### Grid Rendering

Analog signals can display major and minor grid lines:

```mermaid
graph TD
    PaintGrid["paint_grid()"] --> Major1["Positive major divs"]
    PaintGrid --> Major2["Negative major divs"]
    PaintGrid --> Minor1["Positive minor divs"]
    PaintGrid --> Minor2["Negative minor divs"]
    
    Major1 --> MajorColor["GridMajorColor, DashLine"]
    Major2 --> MajorColor
    
    Minor1 --> MinorColor["GridMinorColor, DashLine"]
    Minor2 --> MinorColor
    Minor1 --> SubDiv["0.25, 0.50, 0.75 subdivisions"]
    Minor2 --> SubDiv
    
    Setting["show_analog_minor_grid_"] --> Minor1
    Setting --> Minor2
    
    Loop1["for i = 1 to pos_vdivs_"] --> DrawMaj1["p.drawLine(y - i*div_height_)"]
    Loop2["for i = 1 to neg_vdivs_"] --> DrawMaj2["p.drawLine(y + i*div_height_)"]
```

**Sources:** [pv/views/trace/analogsignal.cpp:340-388]()

Grid colors are semi-transparent for subtle appearance:
- Major grid: `QColor(0, 0, 0, 40% alpha)`
- Minor grid: `QColor(0, 0, 0, 20% alpha)`

**Sources:** [pv/views/trace/analogsignal.cpp:76-78]()

### Conversion Threshold Visualization

When analog-to-logic conversion is active, thresholds can be visualized in two modes:

| Mode | GlobalSettings Value | Behavior |
|------|---------------------|----------|
| Background | `ConvThrDispMode_Background` | Paint colored regions in `paint_back()` |
| Dots | `ConvThrDispMode_Dots` | Color sampling points by threshold state |

**Background mode regions:**

```mermaid
graph LR
    Single["Single Threshold"] --> High1["Above: ThresholdColorHi"]
    Single --> Low1["Below: ThresholdColorLo"]
    
    Schmitt["Schmitt Trigger (2 thresholds)"] --> High2["Above upper: ThresholdColorHi"]
    Schmitt --> Neutral["Between: ThresholdColorNe"]
    Schmitt --> Low2["Below lower: ThresholdColorLo"]
```

**Sources:** [pv/views/trace/analogsignal.cpp:200-246]()

**Dots mode:**
Sampling points are colored based on their threshold state when `paint_thr_dots` is true:
- `SamplingPointColorHi`: Green (0, 200, 0) for high samples
- `SamplingPointColorLo`: Red (200, 0, 0) for low samples  
- `SamplingPointColorNe`: Black (0, 0, 0) for neutral/between samples

**Sources:** [pv/views/trace/analogsignal.cpp:80-82](), [pv/views/trace/analogsignal.cpp:448-463]()

### Autoranging

The `perform_autoranging()` function automatically adjusts vertical scaling to fit the signal:

```mermaid
graph TD
    Auto["perform_autoranging()"] --> MinMax["Get min/max from all segments"]
    MinMax --> Compare["Compare with signal_min_, signal_max_"]
    Compare --> Changed{"Values changed?"}
    
    Changed -->|No| Done["Return (unless force_update)"]
    Changed -->|Yes| Update["Update signal_min_, signal_max_"]
    
    Update --> KeepCheck{"keep_divs?"}
    KeepCheck -->|No| Adjust["Adjust div allocation"]
    KeepCheck -->|Yes| SkipAdjust["Keep current div allocation"]
    
    Adjust --> PosOnly{"min == 0?"}
    PosOnly -->|Yes| AllPos["Use all divs for positive"]
    PosOnly -->|No| Split{"min < 0 && neg_vdivs_ == 0?"}
    Split -->|Yes| SplitDiv["Split divs in half"]
    
    AllPos --> CalcMin["Calculate min_value_per_div"]
    SplitDiv --> CalcMin
    SkipAdjust --> CalcMin
    
    CalcMin --> FindScale["Find first scale > min_value_per_div"]
    FindScale --> SetScale["Set scale_index_"]
    SetScale --> UpdateScale["update_scale()"]
```

**Sources:** [pv/views/trace/analogsignal.cpp:664-733]()

## Optimization Techniques

### Sampling Point Visibility Threshold

Both logic and analog signals only show sampling points when zoomed in sufficiently:

```cpp
// Logic signals
const bool show_sampling_points = show_sampling_points_ && (samples_per_pixel < 0.25);

// Analog signals  
const bool show_sampling_points = 
    (show_sampling_points_ || paint_thr_dots) && (samples_per_pixel < 0.25);
```

This prevents visual clutter at normal zoom levels.

**Sources:** [pv/views/trace/logicsignal.cpp:204](), [pv/views/trace/analogsignal.cpp:408-409]()

### Envelope Threshold

Analog signals switch from sample-by-sample rendering to envelope rendering at:

```cpp
const float EnvelopeThreshold = 64.0f;
```

This means when there are 64 or more samples per pixel, envelopes are used instead.

**Sources:** [pv/views/trace/analogsignal.cpp:90](), [pv/views/trace/analogsignal.cpp:278]()

### Chunked Sample Processing

To avoid excessive memory allocation, `paint_trace()` processes samples in chunks:

```cpp
const int64_t TracePaintBlockSize = 1024 * 1024;  // 4 MiB (due to float)

int64_t sample_count = min(points_count, TracePaintBlockSize);
float *sample_block = new float[TracePaintBlockSize];
segment->get_samples(start, start + sample_count, sample_block);
```

**Sources:** [pv/views/trace/analogsignal.cpp:89](), [pv/views/trace/analogsignal.cpp:420-423]()

### Manual Line Drawing

Instead of using `QPainter::drawPolyline()` which is slow, traces manually draw each line segment:

```cpp
// QPainter::drawPolyline() is slow, let's paint the lines ourselves
for (int64_t i = 1; i < points_count; i++)
    p.drawLine(points[i - 1], points[i]);
```

**Sources:** [pv/views/trace/analogsignal.cpp:467-469]()

### Hover Value Lookup Table

When the hover marker is enabled, analog signals build a lookup table mapping pixel positions to sample values:

```mermaid
graph TD
    Enable["show_hover_marker_ = true"] --> Reset["reset_pixel_values()"]
    Reset --> Clear["value_at_pixel_pos_.clear()"]
    
    Paint["During paint_trace()"] --> Process["process_next_sample_value()"]
    Process --> Track["Track min/max per pixel"]
    Process --> Interp["Interpolate for gaps"]
    
    Track --> PixelPos["current_pixel_pos_"]
    Track --> MinVal["min_value_at_pixel_"]
    Track --> MaxVal["max_value_at_pixel_"]
    
    Interp --> Gradient["gradient = (end - start) / steps"]
    Interp --> Fill["Fill intermediate pixels"]
    
    Paint --> Store["value_at_pixel_pos_ vector"]
    
    Hover["hover_point_changed()"] --> Lookup["value_at_pixel_pos_[hp.x()]"]
    Lookup --> Display["value_at_hover_pos_"]
    Display --> InfoText["Shown in paint_fore()"]
```

**Sources:** [pv/views/trace/analogsignal.cpp:425-426](), [pv/views/trace/analogsignal.cpp:735-791](), [pv/views/trace/analogsignal.cpp:903-918]()

This allows efficient value-at-cursor display without re-processing samples on every mouse move.

## Visual Customization

### Global Settings Integration

Many rendering behaviors are controlled by `GlobalSettings`:

| Setting Key | Controls | Signal Type |
|------------|----------|-------------|
| `Key_View_ShowSamplingPoints` | Display sampling point dots | Both |
| `Key_View_FillSignalHighAreas` | Fill high logic levels | Both |
| `Key_View_FillSignalHighAreaColor` | Color for high area fill | Both |
| `Key_View_ShowAnalogMinorGrid` | Display minor grid subdivisions | Analog |
| `Key_View_ConversionThresholdDispMode` | Threshold visualization mode | Analog |
| `Key_View_DefaultLogicHeight` | Initial trace height | Logic |
| `Key_View_DefaultDivHeight` | Initial division height | Analog |

**Sources:** [pv/views/trace/logicsignal.cpp:99-106](), [pv/views/trace/analogsignal.cpp:117-128]()

Settings are monitored via the `on_setting_changed()` slot:

```cpp
void LogicSignal::on_setting_changed(const QString &key, const QVariant &value) {
    if (key == GlobalSettings::Key_View_ShowSamplingPoints)
        show_sampling_points_ = value.toBool();
    if (key == GlobalSettings::Key_View_FillSignalHighAreas)
        fill_high_areas_ = value.toBool();
    if (key == GlobalSettings::Key_View_FillSignalHighAreaColor)
        high_fill_color_ = QColor::fromRgba(value.value<uint32_t>());
}
```

**Sources:** [pv/views/trace/logicsignal.cpp:633-645](), [pv/views/trace/analogsignal.cpp:920-942]()

### Per-Signal Configuration

Users can customize individual signals through popup forms:

**Logic signals:**
- `signal_height_`: Trace height in pixels (5-1000)
- Trigger settings: None, Rising, Falling, High, Low, Change

**Analog signals:**
- `pos_vdivs_`, `neg_vdivs_`: Number of positive/negative divisions (0-10)
- `div_height_`: Pixels per division (20-1000)
- `scale_index_`: Vertical resolution (MinScaleIndex=-6 to MaxScaleIndex=10)
- `autoranging_`: Automatic vertical scaling
- `display_type_`: Analog, Converted, or Both
- Conversion type: None, Threshold, Schmitt Trigger
- Conversion thresholds: Custom voltage values

**Sources:** [pv/views/trace/logicsignal.cpp:528-564](), [pv/views/trace/analogsignal.cpp:793-901]()

### Info Text Display

Analog signals show information in the top-right corner:

```cpp
QString infotext;
if (show_hover_marker_ && !std::isnan(value_at_hover_pos_)) {
    infotext = QString("[%1] %2 V/div")
        .arg(format_value_si(value_at_hover_pos_, prefix, 3, "V", false))
        .arg(resolution_);
} else {
    infotext = QString("%1 V/div").arg(resolution_);
}
```

This displays both the current resolution and, when hovering, the signal value at the cursor.

**Sources:** [pv/views/trace/analogsignal.cpp:296-334]()

### Segment Display Modes

All traces support multiple segment display modes via `segment_display_mode_`:

```mermaid
graph TD
    Mode["SegmentDisplayMode"] --> Last["ShowLastSegmentOnly"]
    Mode --> Complete["ShowLastCompleteSegmentOnly"]
    Mode --> Single["ShowSingleSegmentOnly"]
    Mode --> All["ShowAllSegments"]
    Mode --> Intensity["ShowAccumulatedIntensity"]
    
    Last --> GetLast["segments.back()"]
    Complete --> GetComplete["segments.at(current_segment_)"]
    Single --> GetSingle["segments.at(current_segment_)"]
    
    GetLast --> Paint["paint_mid()"]
    GetComplete --> Paint
    GetSingle --> Paint
```

**Sources:** [pv/views/trace/trace.hpp:80-86](), [pv/views/trace/logicsignal.cpp:396-418](), [pv/views/trace/analogsignal.cpp:537-559]()

The mode is typically set by the `View` and controls which segment is rendered when multiple capture segments exist.

---

# Page: DecodeTrace Rendering

# DecodeTrace Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pv/data/decode/decoder.cpp](pv/data/decode/decoder.cpp)
- [pv/data/decode/decoder.hpp](pv/data/decode/decoder.hpp)
- [pv/data/decode/row.cpp](pv/data/decode/row.cpp)
- [pv/data/decode/row.hpp](pv/data/decode/row.hpp)
- [pv/data/decodesignal.cpp](pv/data/decodesignal.cpp)
- [pv/data/decodesignal.hpp](pv/data/decodesignal.hpp)
- [pv/views/trace/decodetrace.cpp](pv/views/trace/decodetrace.cpp)
- [pv/views/trace/decodetrace.hpp](pv/views/trace/decodetrace.hpp)

</details>



## Purpose and Scope

This page documents how protocol decoder annotations are rendered as colored regions with text labels in the trace view. DecodeTrace is responsible for visualizing the output of protocol decoders (see [Protocol Decoding](#6) for decoder architecture) as graphical annotations overlaid on the time axis.

For information about the overall trace view system and viewport architecture, see [Trace View System](#7.1). For rendering of logic and analog signals, see [Signal Rendering](#7.2). For the alternative tabular presentation of annotations, see [Tabular Decoder View](#7.4).

## Overview

DecodeTrace (`DecodeTrace` class in [pv/views/trace/decodetrace.cpp]()) renders protocol decoder annotations by:

1. Fetching annotations for the visible sample range from `DecodeSignal`
2. Grouping annotations into visual "blocks" for efficient rendering
3. Drawing annotations as colored polygons with text labels
4. Managing expandable rows for different decoder output rows
5. Providing visual feedback for decoding progress

The rendering is optimized to handle large numbers of annotations by:
- Only fetching annotations within the visible viewport
- Merging adjacent annotations into blocks when text won't fit
- Deferring updates to avoid excessive repaints during active decoding

Sources: [pv/views/trace/decodetrace.cpp:1-354](), [pv/views/trace/decodetrace.hpp:118-335]()

## Architecture Overview

```mermaid
graph TB
    subgraph "Data Layer"
        DS["DecodeSignal<br/>annotation data"]
        DSEG["DecodeSegment<br/>annotation storage"]
        RD["RowData<br/>per-row annotations"]
    end
    
    subgraph "DecodeTrace Components"
        DT["DecodeTrace<br/>main rendering class"]
        DTR["DecodeTraceRow<br/>row state & layout"]
        ROW["Row<br/>color & visibility"]
        ANNCLS["AnnotationClass<br/>class colors"]
    end
    
    subgraph "Paint Pipeline"
        PAINTMID["paint_mid()<br/>annotation rendering"]
        PAINTFORE["paint_fore()<br/>row titles & markers"]
        DRAWANN["draw_annotations()<br/>block grouping"]
        DRAWONE["draw_annotation()<br/>single annotation"]
        DRAWBLK["draw_annotation_block()<br/>merged block"]
    end
    
    subgraph "Helper Functions"
        DRAWINST["draw_instant()<br/>point annotation"]
        DRAWRNG["draw_range()<br/>range annotation"]
        DRAWUNRES["draw_unresolved_period()<br/>decoding progress"]
    end
    
    DS --> DSEG
    DSEG --> RD
    DS --> DT
    ROW --> DTR
    ANNCLS --> ROW
    
    DT --> PAINTMID
    DT --> PAINTFORE
    PAINTMID --> DRAWANN
    DRAWANN --> DRAWONE
    DRAWANN --> DRAWBLK
    DRAWONE --> DRAWINST
    DRAWONE --> DRAWRNG
    PAINTMID --> DRAWUNRES
    
    DTR --> PAINTFORE
```

**Diagram: DecodeTrace Rendering Architecture**

The rendering system separates data management (DecodeSignal), row state tracking (DecodeTraceRow), and paint operations into distinct responsibilities.

Sources: [pv/views/trace/decodetrace.cpp:143-226](), [pv/views/trace/decodetrace.hpp:87-103]()

## Data Flow for Rendering

```mermaid
graph LR
    subgraph "Viewport State"
        VP["viewport coordinates<br/>left, right pixels"]
        SCALE["samples_per_pixel<br/>pixels_offset"]
    end
    
    subgraph "Sample Range Calculation"
        GSR["get_view_sample_range()<br/>pixel to sample"]
        SRANGE["sample_range<br/>start, end"]
    end
    
    subgraph "Data Retrieval"
        DS["DecodeSignal"]
        GAS["get_annotation_subset()<br/>per row"]
        ANNQ["deque&lt;const Annotation*&gt;<br/>annotations"]
    end
    
    subgraph "Rendering"
        DRAWANN["draw_annotations()<br/>iterate & group"]
        PAINT["QPainter operations<br/>colored polygons + text"]
    end
    
    VP --> GSR
    SCALE --> GSR
    GSR --> SRANGE
    SRANGE --> GAS
    DS --> GAS
    GAS --> ANNQ
    ANNQ --> DRAWANN
    DRAWANN --> PAINT
```

**Diagram: Annotation Data Flow from Viewport to Paint**

The rendering pipeline converts viewport pixel coordinates to sample ranges, fetches relevant annotations, and paints them.

Sources: [pv/views/trace/decodetrace.cpp:283-354](), [pv/views/trace/decodetrace.cpp:959-975]()

## Paint Pipeline

### paint_mid() - Main Rendering

The `paint_mid()` method is called by the trace view to render the annotation layer. It operates in several phases:

| Phase | Operations | Key Code |
|-------|-----------|----------|
| **Setup** | Calculate visible sample range, set QPainter defaults | [decodetrace.cpp:283-304]() |
| **Row Iteration** | For each DecodeTraceRow, check visibility | [decodetrace.cpp:306-314]() |
| **Data Fetch** | Get annotations from DecodeSignal for row and range | [decodetrace.cpp:316-318]() |
| **Visibility Logic** | Determine if row should be visible based on annotations | [decodetrace.cpp:320-328]() |
| **Rendering** | Call draw_annotations() for the row | [decodetrace.cpp:331-334]() |
| **Progress** | Draw unresolved period if decoding incomplete | [decodetrace.cpp:337]() |

```mermaid
graph TD
    START["paint_mid() called"]
    RANGE["get_view_sample_range()<br/>from left, right pixels"]
    CROP["crop to decoded samples<br/>get_decoded_sample_count()"]
    
    FORLOOP["for each row in rows_"]
    VISCHECK["check decoder & row visibility"]
    SKIP["skip if hidden & not expanding"]
    
    GETANN["decode_signal_->get_annotation_subset()<br/>for row and sample range"]
    VISLOGIC["determine currently_visible<br/>based on annotations or settings"]
    
    DRAW["draw_annotations()<br/>annotations, painter, y, row"]
    YINC["y += row.height"]
    
    UNRES["draw_unresolved_period()<br/>if decoding incomplete"]
    UPDATE["update visible_rows_<br/>trigger extents_changed()"]
    
    START --> RANGE
    RANGE --> CROP
    CROP --> FORLOOP
    FORLOOP --> VISCHECK
    VISCHECK -->|not visible| SKIP
    VISCHECK -->|visible| GETANN
    SKIP --> FORLOOP
    GETANN --> VISLOGIC
    VISLOGIC -->|visible| DRAW
    VISLOGIC -->|not visible| FORLOOP
    DRAW --> YINC
    YINC --> FORLOOP
    FORLOOP -->|done| UNRES
    UNRES --> UPDATE
```

**Diagram: paint_mid() Execution Flow**

Sources: [pv/views/trace/decodetrace.cpp:283-354]()

### paint_fore() - Row Headers and Markers

The `paint_fore()` method draws row titles and expansion markers on top of the annotation layer:

```mermaid
graph TD
    START["paint_fore() called"]
    UPDATE["update_expanded_rows()<br/>resize containers"]
    
    LOOP["for each row in rows_"]
    CHECKVIS["if !currently_visible continue"]
    
    BRUSH["set brush color<br/>highlight, hidden, warn, or normal"]
    MARKER["draw expansion marker polygon<br/>at left edge"]
    
    OUTLINE["draw text outline<br/>for contrast"]
    TEXT["draw row title text<br/>decoder: row name"]
    
    NEXT["y += row.height"]
    HOVER["if show_hover_marker_<br/>paint_hover_marker()"]
    
    START --> UPDATE
    UPDATE --> LOOP
    LOOP --> CHECKVIS
    CHECKVIS --> BRUSH
    BRUSH --> MARKER
    MARKER --> OUTLINE
    OUTLINE --> TEXT
    TEXT --> NEXT
    NEXT --> LOOP
    LOOP -->|done| HOVER
```

**Diagram: paint_fore() Row Header Rendering**

Expansion markers use different colors to indicate state:
- **Normal**: Default brush color (row is visible, no issues)
- **Highlighted**: Palette highlight (mouse hover)
- **Hidden**: `ExpandMarkerHiddenColor` (#696969) - row is hidden
- **Warning**: `ExpandMarkerWarnColor` (#FFA500) - row has hidden annotation classes

Sources: [pv/views/trace/decodetrace.cpp:356-410](), [pv/views/trace/decodetrace.hpp:123-126]()

## Annotation Rendering Strategies

DecodeTrace uses different rendering strategies depending on annotation characteristics:

### Annotation Grouping Algorithm

The `draw_annotations()` method implements a sophisticated grouping algorithm to optimize rendering:

```mermaid
graph TD
    START["draw_annotations() called<br/>with annotation deque"]
    INIT["init block state:<br/>block_start, block_class, block_ann_count"]
    
    LOOP["for each annotation in deque"]
    CALC["calculate pixel positions<br/>a_start, a_end from samples"]
    
    CHECKWIDTH["a_width >= min_useful_label_width_?"]
    CHECKTEXT["any text fits in width?"]
    SEPARATE["a_is_separate = true"]
    
    CHECKDELTA["abs(delta) > 1 or a_is_separate?"]
    DRAWBLK["draw current block<br/>draw_annotation_block() or<br/>draw_annotation()"]
    RESETBLK["reset block_ann_count = 0"]
    
    CHECKSEP["if a_is_separate"]
    DRAWSINGLE["draw_annotation()<br/>for this annotation"]
    SETMIN["set prev_end = INT_MIN"]
    
    ADDBLK["add to block:<br/>update prev_end, prev_ann<br/>increment block_ann_count"]
    CHECKCLASS["check if ann_class_id differs<br/>set block_class_uniform"]
    
    FINAL["draw final block if any"]
    
    START --> INIT
    INIT --> LOOP
    LOOP --> CALC
    CALC --> CHECKWIDTH
    CHECKWIDTH -->|yes| CHECKTEXT
    CHECKWIDTH -->|no| CHECKDELTA
    CHECKTEXT -->|yes| SEPARATE
    CHECKTEXT -->|no| CHECKDELTA
    SEPARATE --> CHECKDELTA
    
    CHECKDELTA -->|yes| DRAWBLK
    CHECKDELTA -->|no| CHECKSEP
    DRAWBLK --> RESETBLK
    RESETBLK --> CHECKSEP
    
    CHECKSEP -->|yes| DRAWSINGLE
    CHECKSEP -->|no| ADDBLK
    DRAWSINGLE --> SETMIN
    SETMIN --> LOOP
    ADDBLK --> CHECKCLASS
    CHECKCLASS --> LOOP
    
    LOOP -->|done| FINAL
```

**Diagram: Annotation Grouping Algorithm**

The algorithm groups annotations into "blocks" when:
1. Annotations are less than 1 pixel apart
2. No annotation is wide enough to display text
3. Annotations belong to the same visual region

This significantly reduces the number of draw calls for dense annotations.

Sources: [pv/views/trace/decodetrace.cpp:717-800]()

### Rendering Methods by Annotation Type

| Annotation Type | Method | Visual Representation |
|----------------|--------|----------------------|
| **Instant** (start == end) | `draw_instant()` | Small rounded rectangle at single sample point |
| **Range** (start != end, text fits) | `draw_range()` | Hexagonal shape with caps, text label inside |
| **Range** (narrow, no text) | Part of `draw_annotation_block()` | Merged into colored block with pattern |
| **Block** (multiple merged) | `draw_annotation_block()` | Solid or patterned rectangular block |

Sources: [pv/views/trace/decodetrace.cpp:802-925]()

### draw_instant() - Point Annotations

Renders an annotation at a single sample:

```mermaid
graph LR
    ANN["Annotation*<br/>a"]
    TEXT["get text<br/>a->annotations()->back()"]
    WIDTH["calculate width<br/>boundingRect + annotation_height_"]
    RECT["QRectF at x ± w/2<br/>height = annotation_height_"]
    ROUNDRECT["drawRoundedRect()<br/>radius = height/2"]
    DRAWTEXT["drawText() centered<br/>black pen"]
    
    ANN --> TEXT
    TEXT --> WIDTH
    WIDTH --> RECT
    RECT --> ROUNDRECT
    ROUNDRECT --> DRAWTEXT
```

**Diagram: Instant Annotation Rendering**

Sources: [pv/views/trace/decodetrace.cpp:852-864]()

### draw_range() - Range Annotations with Text

Renders an annotation spanning multiple samples with text label:

```mermaid
graph TD
    START["draw_range() called"]
    CHECK["if start + 1 > end"]
    VLINE["draw vertical line<br/>degenerate case"]
    
    CALCAP["cap_width = min((end-start)/4, EndCapWidth)"]
    HEXAGON["define 6 points:<br/>start, start+cap, end-cap, end<br/>top, center, bottom"]
    POLY["drawConvexPolygon()<br/>hexagonal shape"]
    
    CHECKANN["if annotations empty return"]
    CALCREAL["calculate real_start, real_end<br/>clip to visible area<br/>account for row_title_width"]
    CHECKRECT["if rect.width <= 4 return"]
    
    FINDTEXT["iterate annotations<br/>find text that fits best"]
    FALLBACK["use last annotation if none fit"]
    ELIDE["elide text with fontMetrics<br/>if too wide"]
    DRAWTEXT["drawText() centered<br/>black pen"]
    
    START --> CHECK
    CHECK -->|yes| VLINE
    CHECK -->|no| CALCAP
    CALCAP --> HEXAGON
    HEXAGON --> POLY
    POLY --> CHECKANN
    CHECKANN --> CALCREAL
    CALCREAL --> CHECKRECT
    CHECKRECT --> FINDTEXT
    FINDTEXT --> FALLBACK
    FALLBACK --> ELIDE
    ELIDE --> DRAWTEXT
```

**Diagram: Range Annotation Rendering with Text Selection**

The method uses a hexagonal shape with end caps for visual clarity. Text selection algorithm finds the longest text that fits within the visible portion of the annotation.

Sources: [pv/views/trace/decodetrace.cpp:866-925]()

### draw_annotation_block() - Merged Annotation Blocks

When multiple annotations are too close or too narrow for individual text, they're merged into a block:

```cpp
// Simplified logic from draw_annotation_block()
if (use_ann_format) {
    // All annotations in block have same type - use that type's color
    p.setPen(row.decode_row->get_dark_class_color(ann_class));
    p.setBrush(QBrush(row.decode_row->get_class_color(ann_class), Qt::Dense4Pattern));
} else {
    // Mixed types - use neutral gray with pattern
    p.setPen(QColor(Qt::darkGray));
    p.setBrush(QBrush(Qt::gray, Qt::Dense4Pattern));
}

if (width <= 1)
    p.drawLine(QPointF(start, top), QPointF(start, bottom));  // Vertical line
else
    p.drawRoundedRect(rect, r, r);  // Rounded rectangle
```

The block uses `Qt::Dense4Pattern` brush to visually distinguish it from single annotations. When all annotations in the block share the same annotation class, the block uses that class's color; otherwise, it uses gray.

Sources: [pv/views/trace/decodetrace.cpp:824-850]()

## Row Management and Layout

### DecodeTraceRow Structure

Each decoder output row is represented by a `DecodeTraceRow` structure:

| Field | Type | Purpose |
|-------|------|---------|
| `decode_row` | `Row*` | Pointer to decode::Row with color/visibility info |
| `height` | `unsigned int` | Current height in pixels |
| `expanded_height` | `unsigned int` | Height when expanded (includes widgets) |
| `title_width` | `unsigned int` | Width of row title text |
| `currently_visible` | `bool` | Whether row is visible in current viewport |
| `exists` | `bool` | Whether row has been initialized |
| `expanded` | `bool` | Whether row is currently expanded |
| `expanding` / `collapsing` | `bool` | Animation state flags |
| `anim_height` / `anim_shape` | `float` | Animation interpolation values |
| `expand_marker_shape` | `QPolygon` | Triangle shape for expansion marker |
| `container` | `ContainerWidget*` | Widget container for expanded content |
| `selectors` | `vector<QCheckBox*>` | Checkboxes for annotation class visibility |

Sources: [pv/views/trace/decodetrace.hpp:87-103]()

### Row Visibility Logic

Rows become visible based on several criteria:

```mermaid
graph TD
    START["check row visibility"]
    DECVIS["decoder->visible()?"]
    ROWVIS["decode_row->visible()?"]
    SHOWHID["show_hidden_rows_?"]
    EXPAND["r.expanding or r.expanded or r.collapsing?"]
    
    GETANN["get annotations for row"]
    ANNEMPTY["!annotations.empty()?"]
    
    ANNCOUNT["get total annotation count<br/>for segment"]
    SETTINGS["always_show_all_rows_?"]
    HASHID["r.has_hidden_classes?"]
    
    SETVIS["r.currently_visible = true"]
    SETHID["r.currently_visible = false"]
    
    START --> DECVIS
    DECVIS -->|no| SETHID
    DECVIS -->|yes| ROWVIS
    ROWVIS -->|no| SHOWHID
    SHOWHID -->|no| EXPAND
    SHOWHID -->|yes| GETANN
    EXPAND -->|no| SETHID
    EXPAND -->|yes| GETANN
    
    ROWVIS -->|yes| GETANN
    GETANN --> ANNEMPTY
    ANNEMPTY -->|yes| SETVIS
    ANNEMPTY -->|no| ANNCOUNT
    
    ANNCOUNT --> SETTINGS
    SETTINGS -->|yes, count > 0| SETVIS
    SETTINGS -->|no| HASHID
    HASHID -->|yes, count > 0| SETVIS
    HASHID -->|no| SETHID
```

**Diagram: Row Visibility Decision Logic**

The visibility logic ensures that:
- Hidden decoders don't show rows
- Rows with annotations in the viewport are visible
- Rows with annotations elsewhere can be visible if `always_show_all_rows_` is set
- Rows with hidden annotation classes show a warning marker

Sources: [pv/views/trace/decodetrace.cpp:306-334]()

### Row Expansion and Animation

Rows can be expanded to show controls for annotation class visibility. The expansion is animated:

```mermaid
graph LR
    CLICK["mouse click on expand marker"]
    CHECK["check r.expanded"]
    
    COLLAPSE["r.collapsing = true<br/>r.expanded = false<br/>r.anim_shape = ArrowSize"]
    EXPAND["r.expanding = true<br/>r.anim_shape = 0<br/>show container<br/>calculate expanded_height"]
    
    ANIM["r.animation_step = 0<br/>r.anim_height = r.height<br/>animation_timer_.start()"]
    
    TIMER["on_animation_timer()<br/>every 1000/50 ms"]
    INTERP["interpolate anim_height<br/>and anim_shape<br/>based on animation_step"]
    STEP["animation_step++"]
    
    DONE["animation_step >= AnimationDurationInTicks"]
    FINISH["set final state<br/>stop timer"]
    
    CLICK --> CHECK
    CHECK -->|expanded| COLLAPSE
    CHECK -->|collapsed| EXPAND
    COLLAPSE --> ANIM
    EXPAND --> ANIM
    
    ANIM --> TIMER
    TIMER --> INTERP
    INTERP --> STEP
    STEP --> DONE
    DONE -->|no| TIMER
    DONE -->|yes| FINISH
```

**Diagram: Row Expansion Animation Flow**

The animation runs for `AnimationDurationInTicks` (7) timer ticks at 50 Hz, giving a smooth ~140ms animation.

Sources: [pv/views/trace/decodetrace.cpp:669-714](), [pv/views/trace/decodetrace.hpp:135-136]()

## Color System

### Color Generation Hierarchy

Colors are generated using HSV color space with deterministic offsets:

```mermaid
graph TD
    BASE["DecodeTrace base color<br/>h = (120 + 160 * index) % 360"]
    ROW["Row::set_base_color()<br/>h = (base.hue + 20 * row_index) % 360<br/>s = 180, v = 170"]
    
    ANNCLASS["for each AnnotationClass<br/>h = (row.hue + 55 * ann_class_id) % 360<br/>s = 180, v = 170"]
    
    BRIGHT["ann_bright_class_color_<br/>.lighter()"]
    DARK["ann_dark_class_color_<br/>.darker()"]
    
    BASE --> ROW
    ROW --> ANNCLASS
    ANNCLASS --> BRIGHT
    ANNCLASS --> DARK
```

**Diagram: Color Generation Hierarchy**

The color system uses prime-like offsets (160, 20, 55) to ensure visual distinctness between:
- Different decoder stacks (base color)
- Rows within a decoder (row color)
- Annotation classes within a row (class color)

Each annotation class has three variants stored in `Row`:
- `ann_class_color_` - Base color for annotation fill
- `ann_bright_class_color_` - Lighter variant (currently unused in rendering)
- `ann_dark_class_color_` - Darker variant for borders and outlines

Sources: [pv/views/trace/decodetrace.cpp:167-176](), [pv/data/decode/row.cpp:118-144]()

### Color Storage and Access

```mermaid
graph TD
    subgraph "Row Class"
        ROWCOLOR["color_<br/>QColor"]
        ANNMAP["ann_class_color_<br/>map&lt;uint32_t, QColor&gt;"]
        BRIGHTMAP["ann_bright_class_color_<br/>map&lt;uint32_t, QColor&gt;"]
        DARKMAP["ann_dark_class_color_<br/>map&lt;uint32_t, QColor&gt;"]
    end
    
    subgraph "Access Methods"
        GETCOLOR["get_class_color(ann_class_id)"]
        GETBRIGHT["get_bright_class_color(ann_class_id)"]
        GETDARK["get_dark_class_color(ann_class_id)"]
    end
    
    subgraph "Usage in Rendering"
        ANNFILL["annotation fill brush"]
        ANNBORDER["annotation border pen"]
        BLOCKFILL["annotation block brush"]
    end
    
    ANNMAP --> GETCOLOR
    BRIGHTMAP --> GETBRIGHT
    DARKMAP --> GETDARK
    
    GETCOLOR --> ANNFILL
    GETCOLOR --> BLOCKFILL
    GETDARK --> ANNBORDER
```

**Diagram: Color Storage and Access Pattern**

When an annotation is rendered, `draw_annotation()` calls:
```cpp
p.setPen(a->dark_color());    // Border - uses darker variant
p.setBrush(a->color());       // Fill - uses base color
```

The `Annotation` class internally queries the `Row` to get these colors based on its annotation class ID.

Sources: [pv/data/decode/row.cpp:151-178](), [pv/views/trace/decodetrace.cpp:802-822]()

## Performance Optimizations

### Deferred Update Mechanism

To avoid excessive repaints during active decoding, updates are throttled:

```mermaid
graph TD
    SIG["new_annotations() signal<br/>from DecodeSignal"]
    SCHED["schedule delayed update"]
    TIMER["delayed_trace_updater_<br/>QTimer, 1000ms / MaxTraceUpdateRate"]
    RUNNING["isActive()?"]
    
    START["start timer"]
    WAIT["wait for timer"]
    FIRE["on_delayed_trace_update()"]
    UPDATE["owner_->row_item_appearance_changed()"]
    
    SIG --> SCHED
    SCHED --> RUNNING
    RUNNING -->|no| START
    RUNNING -->|yes| WAIT
    START --> WAIT
    WAIT --> FIRE
    FIRE --> UPDATE
```

**Diagram: Deferred Update Mechanism**

The `MaxTraceUpdateRate` constant is set to 1 Hz, ensuring the view updates at most once per second during continuous decoding. This prevents UI lag while still providing progress feedback.

Sources: [pv/views/trace/decodetrace.cpp:209-212](), [pv/views/trace/decodetrace.hpp:134]()

### Annotation Subset Fetching

DecodeTrace only fetches annotations within the visible sample range:

```cpp
// Get visible sample range from viewport pixels
pair<uint64_t, uint64_t> sample_range = get_view_sample_range(pp.left(), pp.right());

// Crop to what's actually decoded
sample_range.second = min((int64_t)sample_range.second,
    decode_signal_->get_decoded_sample_count(current_segment_, false));

// Fetch only annotations in range
decode_signal_->get_annotation_subset(annotations, r.decode_row,
    current_segment_, sample_range.first, sample_range.second);
```

This avoids loading potentially millions of annotations when only a small time window is visible.

Sources: [pv/views/trace/decodetrace.cpp:295-318]()

### Draw Padding Optimization

Annotations slightly outside the viewport are culled to avoid unnecessary draw operations:

```cpp
// In draw_annotation()
const double start = a->start_sample() / samples_per_pixel - pixels_offset;
const double end = a->end_sample() / samples_per_pixel - pixels_offset;

if ((start > (pp.right() + DrawPadding)) || (end < (pp.left() - DrawPadding)))
    return;  // Skip this annotation
```

The `DrawPadding` constant (100 pixels) provides a small buffer to ensure annotations at viewport edges are rendered correctly while still culling distant annotations.

Sources: [pv/views/trace/decodetrace.cpp:815-816](), [pv/views/trace/decodetrace.hpp:132]()

### Annotation Block Merging

The grouping algorithm significantly reduces draw calls:

| Scenario | Without Grouping | With Grouping | Reduction |
|----------|-----------------|---------------|-----------|
| 1000 dense annotations (all 1 pixel apart) | 1000 draw calls | 1 draw call | 99.9% |
| 1000 annotations with text | 1000 draw calls | ~1000 draw calls | 0% |
| Mixed (500 dense, 500 with text) | 1000 draw calls | ~500 draw calls | 50% |

The algorithm is particularly effective for high-speed protocols where annotations are densely packed at typical zoom levels.

Sources: [pv/views/trace/decodetrace.cpp:717-800]()

## Unresolved Period Visualization

While decoding is in progress, a special overlay indicates which portion of the trace hasn't been decoded yet:

```mermaid
graph LR
    GETCOUNT["get_working_sample_count()<br/>available samples"]
    GETDEC["get_decoded_sample_count()<br/>processed samples"]
    
    COMPARE["decoded < available?"]
    CALC["calculate pixel start<br/>samples_decoded / samples_per_pixel"]
    CALCE["calculate pixel end<br/>sample_count / samples_per_pixel"]
    
    RECT["draw white rectangle<br/>then overlay with NoDecodeColor<br/>Qt::Dense6Pattern brush"]
    
    GETCOUNT --> GETDEC
    GETDEC --> COMPARE
    COMPARE -->|yes| CALC
    CALC --> CALCE
    CALCE --> RECT
    COMPARE -->|no| SKIP["skip drawing"]
```

**Diagram: Unresolved Period Drawing Logic**

The unresolved period uses `NoDecodeColor` (#888A85, a medium gray) with a `Qt::Dense6Pattern` brush to create a distinctive hatched appearance that clearly indicates "not yet decoded" versus "no annotations here".

Sources: [pv/views/trace/decodetrace.cpp:927-957](), [pv/views/trace/decodetrace.hpp:123]()

## Key Constants and Configuration

| Constant | Value | Purpose |
|----------|-------|---------|
| `NoDecodeColor` | QColor(0x88, 0x8A, 0x85) | Color for unresolved decode regions |
| `ExpandMarkerWarnColor` | QColor(0xFF, 0xA5, 0x00) | Orange - row has hidden classes |
| `ExpandMarkerHiddenColor` | QColor(0x69, 0x69, 0x69) | Gray - row is hidden |
| `ArrowSize` | 6 | Size of expansion marker triangle |
| `EndCapWidth` | 5.0 | Width of hexagon end caps |
| `RowTitleMargin` | 7 | Margin around row title text |
| `DrawPadding` | 100 | Pixels beyond viewport to consider |
| `MaxTraceUpdateRate` | 1 Hz | Maximum update frequency during decode |
| `AnimationDurationInTicks` | 7 | Length of expand/collapse animation |
| `HiddenRowHideDelay` | 1000 ms | Delay before hiding temporarily shown rows |

Sources: [pv/views/trace/decodetrace.hpp:123-136](), [pv/views/trace/decodetrace.cpp:83-96]()

## Integration with DecodeSignal

DecodeTrace connects to `DecodeSignal` signals to trigger updates:

```mermaid
graph LR
    subgraph "DecodeSignal Signals"
        NEWANN["new_annotations()"]
        RESET["decode_reset()"]
        FINISH["decode_finished()"]
        CHUPD["channels_updated()"]
    end
    
    subgraph "DecodeTrace Slots"
        ONNEWANN["on_new_annotations()<br/>schedule update"]
        ONRESET["on_decode_reset()<br/>update_rows()"]
        ONFINISH["on_decode_finished()<br/>immediate update"]
        ONCHUPD["on_channels_updated()<br/>recreate rows"]
    end
    
    NEWANN --> ONNEWANN
    RESET --> ONRESET
    FINISH --> ONFINISH
    CHUPD --> ONCHUPD
```

**Diagram: Signal-Slot Connections for DecodeTrace Updates**

Key behaviors:
- `new_annotations()` - Deferred update (throttled to 1 Hz)
- `decode_reset()` - Immediate update, rebuild row structures
- `decode_finished()` - Immediate final update
- `channels_updated()` - Rebuild rows when decoder configuration changes

Sources: [pv/views/trace/decodetrace.cpp:181-188]()

---

# Page: Tabular Decoder View

# Tabular Decoder View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pv/metadata_obj.cpp](pv/metadata_obj.cpp)
- [pv/metadata_obj.hpp](pv/metadata_obj.hpp)
- [pv/views/tabular_decoder/model.cpp](pv/views/tabular_decoder/model.cpp)
- [pv/views/tabular_decoder/view.cpp](pv/views/tabular_decoder/view.cpp)
- [pv/views/tabular_decoder/view.hpp](pv/views/tabular_decoder/view.hpp)

</details>



## Purpose and Scope

The Tabular Decoder View provides an alternative presentation of protocol decoder annotations as a sortable, filterable table with export capabilities. Unlike the graphical DecodeTrace rendering (see [7.3](#7.3)), this view displays annotations in a structured tabular format with columns for sample number, time, decoder name, annotation row, class, and value. It supports synchronized viewing with the main trace view, CSV export, and dynamic filtering.

This document covers the tabular decoder view implementation, its data model, filtering mechanisms, view mode synchronization, and export functionality.

**Sources:** [pv/views/tabular_decoder/view.hpp:1-222](), [pv/views/tabular_decoder/view.cpp:1-711]()

---

## Architecture Overview

The Tabular Decoder View consists of four primary classes that work together to present decoder annotations in a table format:

```mermaid
graph TB
    subgraph "View Layer"
        View["View<br/>(ViewBase + MetadataObjObserverInterface)"]
        CustomTableView["CustomTableView<br/>(QTableView)"]
    end
    
    subgraph "UI Controls"
        DecoderSelector["decoder_selector_<br/>(QComboBox)"]
        ViewModeSelector["view_mode_selector_<br/>(QComboBox)"]
        HideHiddenCB["hide_hidden_cb_<br/>(QCheckBox)"]
        SaveButton["save_button_<br/>(QToolButton)"]
    end
    
    subgraph "Data Layer"
        Model["AnnotationCollectionModel<br/>(QAbstractTableModel)"]
        ProxyModel["CustomFilterProxyModel<br/>(QSortFilterProxyModel)"]
    end
    
    subgraph "Data Source"
        DecodeSignal["DecodeSignal"]
        AllAnnotations["all_annotations_<br/>(deque<Annotation*>)"]
    end
    
    subgraph "Session"
        Session["Session"]
        MetadataObjManager["MetadataObjManager"]
    end
    
    View --> CustomTableView
    View --> DecoderSelector
    View --> ViewModeSelector
    View --> HideHiddenCB
    View --> SaveButton
    View --> Model
    View --> ProxyModel
    View --> Session
    
    CustomTableView --> ProxyModel
    ProxyModel --> Model
    Model --> DecodeSignal
    DecodeSignal --> AllAnnotations
    
    Session --> MetadataObjManager
    MetadataObjManager --> View
    
    View -.->|"observes"| MetadataObjManager
```

**Key Components:**

| Class | Purpose | File |
|-------|---------|------|
| `View` | Main view controller, toolbar management, signal handling | [pv/views/tabular_decoder/view.cpp:151-263]() |
| `AnnotationCollectionModel` | Qt model providing annotation data to table | [pv/views/tabular_decoder/model.cpp:42-65]() |
| `CustomFilterProxyModel` | Filters annotations by sample range | [pv/views/tabular_decoder/view.cpp:67-121]() |
| `CustomTableView` | Custom table with keyboard navigation | [pv/views/tabular_decoder/view.cpp:123-149]() |

**Sources:** [pv/views/tabular_decoder/view.hpp:40-220](), [pv/views/tabular_decoder/view.cpp:151-263]()

---

## View Class and UI Components

### View Initialization

The `View` class constructor creates the complete UI hierarchy including toolbar and table:

```mermaid
graph TD
    Constructor["View::View()"]
    
    subgraph "Toolbar Creation"
        Toolbar["QToolBar"]
        AddDecoder["Add decoder_selector_"]
        AddViewMode["Add view_mode_selector_"]
        AddHideHidden["Add hide_hidden_cb_"]
        AddSave["Add save_button_"]
    end
    
    subgraph "Table Setup"
        CreateTable["Create CustomTableView"]
        SetupModel["Setup AnnotationCollectionModel"]
        SetupProxy["Setup CustomFilterProxyModel"]
        ConfigureColumns["Hide columns >= first_hidden_column_"]
    end
    
    subgraph "Signal Connections"
        ConnectToolbar["Connect toolbar signals"]
        ConnectTable["Connect table signals"]
        ConnectSession["Register as metadata observer"]
    end
    
    Constructor --> Toolbar
    Toolbar --> AddDecoder
    Toolbar --> AddViewMode
    Toolbar --> AddHideHidden
    Toolbar --> AddSave
    
    Constructor --> CreateTable
    CreateTable --> SetupModel
    SetupModel --> SetupProxy
    SetupProxy --> ConfigureColumns
    
    Constructor --> ConnectToolbar
    Constructor --> ConnectTable
    Constructor --> ConnectSession
```

The toolbar provides these controls:

| Control | Type | Purpose |
|---------|------|---------|
| `decoder_selector_` | `QComboBox` | Selects which decoder's annotations to display |
| `view_mode_selector_` | `QComboBox` | Switches between All, Latest, and Visible modes |
| `hide_hidden_cb_` | `QCheckBox` | Toggles visibility of hidden annotation rows/classes |
| `save_button_` | `QToolButton` | Exports table data as CSV |

**Sources:** [pv/views/tabular_decoder/view.cpp:151-263](), [pv/views/tabular_decoder/view.hpp:199-215]()

### Decoder Selection and Registration

When decode signals are added to the view, their decoders populate the dropdown:

```mermaid
sequenceDiagram
    participant Session
    participant View
    participant DecoderSelector as decoder_selector_
    participant DecodeSignal
    
    Session->>View: add_decode_signal(signal)
    View->>View: Connect signal name_changed
    View->>View: Connect decoder_stacked
    View->>View: Connect decoder_removed
    View->>DecodeSignal: Get decoder_stack()
    DecodeSignal-->>View: vector<Decoder>
    View->>DecoderSelector: addItem(signal->name(), dec.get())
    
    Note over View,DecoderSelector: Stores decoder pointer as QVariant
```

The view maintains connections to:
- `name_changed()` - Updates decoder selector item text
- `decoder_stacked()` - Adds new decoder to selector  
- `decoder_removed()` - Removes decoder from selector
- `color_changed()` - Refreshes table display
- `new_annotations()` - Updates table data
- `decode_reset()` - Resets model connection

**Sources:** [pv/views/tabular_decoder/view.cpp:290-311](), [pv/views/tabular_decoder/view.cpp:452-480](), [pv/views/tabular_decoder/view.cpp:566-598]()

---

## Data Model and Filtering

### AnnotationCollectionModel

The `AnnotationCollectionModel` implements `QAbstractTableModel` to provide annotation data in a table structure:

**Table Columns:**

| Index | Column Name | Data Source | Hidden |
|-------|-------------|-------------|--------|
| 0 | Sample | `ann->start_sample()` | No |
| 1 | Time | Formatted timestamp | No |
| 2 | Decoder | `ann->row()->decoder()->name()` | No |
| 3 | Ann Row | `ann->row()->description()` | No |
| 4 | Ann Class | `ann->ann_class_description()` | No |
| 5 | Value | `ann->longest_annotation()` | No |
| 6 | End Sample | `ann->end_sample()` | Yes |

```mermaid
graph LR
    subgraph "Model Data Flow"
        Signal["DecodeSignal"]
        AllAnns["all_annotations_<br/>(deque<Annotation*>)"]
        FilteredAnns["all_annotations_without_hidden_<br/>(deque<Annotation*>)"]
        Dataset["dataset_<br/>(pointer to active deque)"]
        Model["AnnotationCollectionModel"]
    end
    
    Signal -->|"get_all_annotations_by_segment()"| AllAnns
    AllAnns -->|"if hide_hidden_"| FilteredAnns
    AllAnns -.->|"else"| Dataset
    FilteredAnns -.->|"if hide_hidden_"| Dataset
    Dataset --> Model
    
    Model -->|"index() creates"| QModelIndex
    QModelIndex -->|"internalPointer()"| Annotation
```

The model maintains two datasets:
- `all_annotations_` - Points to all annotations from `DecodeSignal::get_all_annotations_by_segment()`
- `all_annotations_without_hidden_` - Filtered copy excluding hidden annotations
- `dataset_` - Active pointer to either dataset based on `hide_hidden_` setting

**Sources:** [pv/views/tabular_decoder/model.cpp:42-98](), [pv/views/tabular_decoder/view.hpp:61-106]()

### Data Retrieval and Display

The model's `data()` method provides annotation values for each cell:

```mermaid
graph TD
    DataRequest["data(index, role)"]
    CheckValid["Check index.isValid()"]
    GetAnnotation["Get Annotation* from<br/>index.internalPointer()"]
    
    subgraph "Role Handling"
        DisplayRole["Qt::DisplayRole<br/>Qt::ToolTipRole"]
        ForegroundRole["Qt::ForegroundRole"]
        BackgroundRole["Qt::BackgroundRole"]
    end
    
    subgraph "Display Data"
        DataFromAnn["data_from_ann(ann, column)"]
        GetStartSample["Column 0: start_sample()"]
        GetTime["Column 1: Formatted time"]
        GetDecoder["Column 2: decoder()->name()"]
        GetRow["Column 3: row()->description()"]
        GetClass["Column 4: ann_class_description()"]
        GetValue["Column 5: longest_annotation()"]
        GetEndSample["Column 6: end_sample()"]
    end
    
    subgraph "Color Handling"
        CheckHighlight["Check if annotation<br/>contains highlight_sample_num_"]
        ChooseColor["Highlighted: ann->color()<br/>Not highlighted: dark/bright_color()"]
    end
    
    DataRequest --> CheckValid
    CheckValid --> GetAnnotation
    GetAnnotation --> DisplayRole
    GetAnnotation --> ForegroundRole
    GetAnnotation --> BackgroundRole
    
    DisplayRole --> DataFromAnn
    DataFromAnn --> GetStartSample
    DataFromAnn --> GetTime
    DataFromAnn --> GetDecoder
    DataFromAnn --> GetRow
    DataFromAnn --> GetClass
    DataFromAnn --> GetValue
    DataFromAnn --> GetEndSample
    
    BackgroundRole --> CheckHighlight
    CheckHighlight --> ChooseColor
```

**Highlighting Logic:** When the mouse cursor (tracked via `MetadataObjMousePos`) overlaps an annotation's sample range, that row is highlighted with the annotation's full color. Otherwise, dark or bright variants are used depending on the theme.

**Sources:** [pv/views/tabular_decoder/model.cpp:77-149](), [pv/views/tabular_decoder/model.cpp:315-354]()

### CustomFilterProxyModel

The proxy model filters rows based on sample range when "Show visible in main view" mode is active:

```mermaid
graph TD
    FilterRequest["filterAcceptsRow(sourceRow)"]
    CheckEnabled["range_filtering_enabled_?"]
    
    subgraph "Range Check"
        GetStart["Get ann_start_sample from Column 0"]
        GetEnd["Get ann_end_sample from Column 6"]
        CheckLeftOf["ann_end_sample < range_start_sample_?"]
        CheckRightOf["ann_start_sample > range_end_sample_?"]
        Entirely["entirely_outside_of_range =<br/>left_of_range OR right_of_range"]
        Result["return !entirely_outside_of_range"]
    end
    
    FilterRequest --> CheckEnabled
    CheckEnabled -->|"false"| ReturnTrue["return true"]
    CheckEnabled -->|"true"| GetStart
    GetStart --> GetEnd
    GetEnd --> CheckLeftOf
    CheckLeftOf --> CheckRightOf
    CheckRightOf --> Entirely
    Entirely --> Result
```

The filter considers an annotation visible if it:
- Begins before the range and ends within it, OR
- Begins and ends within the range, OR  
- Begins within the range and ends after it

This is equivalent to: `!(ends_before_range || starts_after_range)`

**Sources:** [pv/views/tabular_decoder/view.cpp:67-121](), [pv/views/tabular_decoder/view.hpp:109-126]()

---

## View Modes and Synchronization

The Tabular Decoder View supports three view modes controlled by `view_mode_selector_`:

### View Mode Types

```mermaid
graph TB
    subgraph "ViewModeAll (0)"
        ModeAll["Show all annotations"]
        DisableFilter1["disable range filtering"]
    end
    
    subgraph "ViewModeLatest (1)"
        ModeLatest["Show all + scroll to bottom"]
        DisableFilter2["disable range filtering"]
        AutoScroll["Auto-scroll on new_annotations()"]
    end
    
    subgraph "ViewModeVisible (2)"
        ModeVisible["Show only visible in main view"]
        EnableFilter["enable range filtering"]
        SyncRange["Sync with MetadataObjMainViewRange"]
    end
    
    ViewModeSelector["view_mode_selector_"] -->|"0"| ModeAll
    ViewModeSelector -->|"1"| ModeLatest
    ViewModeSelector -->|"2"| ModeVisible
    
    ModeAll --> DisableFilter1
    ModeLatest --> DisableFilter2
    ModeLatest --> AutoScroll
    ModeVisible --> EnableFilter
    ModeVisible --> SyncRange
```

**Sources:** [pv/views/tabular_decoder/view.cpp:60-64](), [pv/views/tabular_decoder/view.hpp:49-55]()

### Main View Synchronization

When in `ViewModeVisible`, the table synchronizes with the main trace view's visible range through the metadata object system:

```mermaid
sequenceDiagram
    participant MainView as Main Trace View
    participant MetadataObjManager
    participant TabularView as Tabular Decoder View
    participant ProxyModel as CustomFilterProxyModel
    
    MainView->>MetadataObjManager: Update MetadataObjMainViewRange
    MetadataObjManager->>TabularView: on_metadata_object_changed(obj, EndSample)
    
    alt ViewModeVisible active
        TabularView->>TabularView: Get start_sample, end_sample
        TabularView->>ProxyModel: set_sample_range(start, end)
        ProxyModel->>ProxyModel: invalidateFilter()
        Note over ProxyModel: Re-filters all rows
    end
```

The view also observes `MetadataObjMousePos` to highlight rows under the cursor:

```mermaid
sequenceDiagram
    participant MainView as Main Trace View
    participant MetadataObjManager
    participant TabularView as Tabular Decoder View
    participant Model as AnnotationCollectionModel
    
    MainView->>MetadataObjManager: Update MetadataObjMousePos
    MetadataObjManager->>TabularView: on_metadata_object_changed(obj, StartSample)
    TabularView->>TabularView: Get first_visible_idx, last_visible_idx
    TabularView->>Model: update_highlighted_rows(first, last, sample_num)
    Model->>Model: Set highlight_sample_num_
    Model->>Model: dataChanged(first, last)
    Note over Model: Triggers repaint with highlighting
    
    alt ViewModeVisible
        TabularView->>TabularView: Scroll to first highlighted row
    end
```

**Sources:** [pv/views/tabular_decoder/view.cpp:490-515](), [pv/views/tabular_decoder/view.cpp:663-700](), [pv/metadata_obj.hpp:36-56]()

---

## Export Functionality

The view supports CSV export with two format options:

### Save Types

| Type | Enum | Escape Method | Example Output |
|------|------|---------------|----------------|
| CSV Escaped | `SaveTypeCSVEscaped` | Escape commas as `\,` | `value,with\,comma` |
| CSV Quoted | `SaveTypeCSVQuoted` | Quote fields, escape quotes as `""` | `"value,with,comma"` |

**Sources:** [pv/views/tabular_decoder/view.cpp:55-58](), [pv/views/tabular_decoder/view.hpp:43-47]()

### Export Process

```mermaid
graph TD
    SaveTrigger["save_action_ triggered"]
    GetType["Get save_type from action data"]
    
    subgraph "File Selection"
        CheckSignal["Check signal_ exists"]
        GetSaveDir["Get save directory from GlobalSettings"]
        ShowDialog["QFileDialog::getSaveFileName()"]
    end
    
    subgraph "Selection Handling"
        CheckSelection["selectionModel()->hasSelection()?"]
        SelectAll["If no selection: selectAll()"]
        GetSelected["Get selectedRows()"]
    end
    
    subgraph "Header Writing"
        IterateColumns["For each visible column in visual order"]
        GetLogicalIndex["horizontalHeader()->logicalIndex(i)"]
        GetTitle["headerData(column, DisplayRole)"]
        FormatField["Format per save_type"]
        WriteHeader["Write to out_stream"]
    end
    
    subgraph "Row Writing"
        IterateRows["For each selected row"]
        IterateRowColumns["For each visible column"]
        GetData["data(idx, DisplayRole)"]
        EscapeFormat["Escape/Quote per save_type"]
        WriteRow["Write to out_stream"]
    end
    
    SaveTrigger --> GetType
    GetType --> CheckSignal
    CheckSignal --> GetSaveDir
    GetSaveDir --> ShowDialog
    ShowDialog --> CheckSelection
    CheckSelection --> SelectAll
    SelectAll --> GetSelected
    GetSelected --> IterateColumns
    IterateColumns --> GetLogicalIndex
    GetLogicalIndex --> GetTitle
    GetTitle --> FormatField
    FormatField --> WriteHeader
    WriteHeader --> IterateRows
    IterateRows --> IterateRowColumns
    IterateRowColumns --> GetData
    GetData --> EscapeFormat
    EscapeFormat --> WriteRow
```

**Key Implementation Details:**

1. **Column Order:** Writes columns in visual order (from `horizontalHeader()->logicalIndex(i)`) not logical order, respecting user rearrangement
2. **Hidden Columns:** Skips columns marked as hidden with `isSectionHidden()`
3. **RFC 4180 Compliance:** Follows CSV standard with `\r\n` line endings
4. **Format Handling:**
   - `SaveTypeCSVEscaped`: Replaces `,` with `\,` using `QString::replace()`
   - `SaveTypeCSVQuoted`: Wraps fields in quotes, replaces `"` with `""`

**Sources:** [pv/views/tabular_decoder/view.cpp:362-450](), [pv/views/tabular_decoder/view.cpp:600-608]()

---

## User Interactions

### Table Interactions

```mermaid
graph TD
    subgraph "Click Events"
        Click["Single click"]
        ClickForce["Force viewport update"]
    end
    
    subgraph "Double Click / Enter"
        DoubleClick["Double click or Enter key"]
        GetAnn["Get Annotation* from index"]
        GetMainView["session_.main_view()"]
        FocusRange["main_view->focus_on_range(start, end)"]
    end
    
    subgraph "Header Context Menu"
        RightClick["Right click header"]
        ShowMenu["Show column visibility menu"]
        ToggleCol["Toggle column visibility"]
        UpdateView["setSectionHidden()"]
    end
    
    Click --> ClickForce
    
    DoubleClick --> GetAnn
    GetAnn --> GetMainView
    GetMainView --> FocusRange
    
    RightClick --> ShowMenu
    ShowMenu --> ToggleCol
    ToggleCol --> UpdateView
```

**Custom Keyboard Handling:** The `CustomTableView` class overrides `keyPressEvent()` to emit `activatedByKey()` signal for Enter/Return keys, enabling the same focus behavior as double-clicking.

**Sources:** [pv/views/tabular_decoder/view.cpp:142-148](), [pv/views/tabular_decoder/view.cpp:610-628](), [pv/views/tabular_decoder/view.cpp:630-661]()

### Settings Persistence

The view saves and restores its state through the session settings system:

```mermaid
graph LR
    subgraph "save_settings()"
        SaveBase["ViewBase::save_settings()"]
        SaveViewMode["settings.setValue('view_mode', index)"]
        SaveHideHidden["settings.setValue('hide_hidden', checked)"]
    end
    
    subgraph "restore_settings()"
        RestoreBase["ViewBase::restore_settings()"]
        CheckViewMode["settings.contains('view_mode')?"]
        SetViewMode["view_mode_selector_->setCurrentIndex()"]
        CheckHideHidden["settings.contains('hide_hidden')?"]
        SetHideHidden["hide_hidden_cb_->setChecked()"]
    end
    
    SaveBase --> SaveViewMode
    SaveViewMode --> SaveHideHidden
    
    RestoreBase --> CheckViewMode
    CheckViewMode -->|"true"| SetViewMode
    RestoreBase --> CheckHideHidden
    CheckHideHidden -->|"true"| SetHideHidden
```

**Sources:** [pv/views/tabular_decoder/view.cpp:332-349]()

---

## Performance Considerations

### Incremental Updates

The model tracks previous state to minimize unnecessary updates:

```mermaid
graph TD
    NewAnns["on_new_annotations()"]
    CheckMode["Check view mode"]
    
    subgraph "ViewModeLatest"
        UpdateImmediate["update_data() immediately"]
        ScrollBottom["scrollTo(last_row, PositionAtBottom)"]
    end
    
    subgraph "Other Modes"
        CheckTimer["delayed_view_updater_.isActive()?"]
        StartTimer["Start timer"]
        DelayedUpdate["perform_delayed_view_update() on timer"]
    end
    
    NewAnns --> CheckMode
    CheckMode -->|"ViewModeLatest"| UpdateImmediate
    UpdateImmediate --> ScrollBottom
    
    CheckMode -->|"Other"| CheckTimer
    CheckTimer -->|"false"| StartTimer
    StartTimer --> DelayedUpdate
```

**Update Tracking:** The model stores `prev_segment_` and `prev_last_row_` to emit `dataChanged()` only for new rows, avoiding full model resets.

**Sources:** [pv/views/tabular_decoder/view.cpp:546-557](), [pv/views/tabular_decoder/model.cpp:217-269]()

### Memory Management

When `hide_hidden_` is enabled, the model maintains a filtered copy of annotations:

- **Population:** `update_annotations_without_hidden()` pre-allocates in chunks of 100 to reduce reallocations
- **Cleanup:** When disabled, `all_annotations_without_hidden_.clear()` releases memory
- **Visibility Check:** Each annotation's `visible()` method is called to determine inclusion

**Sources:** [pv/views/tabular_decoder/model.cpp:271-313]()

---

# Page: User Interface Components

# User Interface Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pv/binding/binding.cpp](pv/binding/binding.cpp)
- [pv/binding/binding.hpp](pv/binding/binding.hpp)
- [pv/binding/decoder.cpp](pv/binding/decoder.cpp)
- [pv/binding/decoder.hpp](pv/binding/decoder.hpp)
- [pv/binding/device.cpp](pv/binding/device.cpp)
- [pv/binding/device.hpp](pv/binding/device.hpp)
- [pv/binding/inputoutput.cpp](pv/binding/inputoutput.cpp)
- [pv/binding/inputoutput.hpp](pv/binding/inputoutput.hpp)
- [pv/mainwindow.cpp](pv/mainwindow.cpp)
- [pv/mainwindow.hpp](pv/mainwindow.hpp)
- [pv/popups/channels.cpp](pv/popups/channels.cpp)
- [pv/popups/channels.hpp](pv/popups/channels.hpp)
- [pv/popups/deviceoptions.hpp](pv/popups/deviceoptions.hpp)
- [pv/session.cpp](pv/session.cpp)
- [pv/session.hpp](pv/session.hpp)
- [pv/storesession.cpp](pv/storesession.cpp)
- [pv/toolbars/mainbar.cpp](pv/toolbars/mainbar.cpp)
- [pv/toolbars/mainbar.hpp](pv/toolbars/mainbar.hpp)
- [test/data/analogsegment.cpp](test/data/analogsegment.cpp)
- [test/data/logicsegment.cpp](test/data/logicsegment.cpp)

</details>



## Purpose and Scope

This document describes the various user interface elements in PulseView, including toolbars, dialogs, popups, and interactive controls. It covers the main window structure, toolbar components, configuration dialogs, and the property binding system that connects UI widgets to backend configuration options.

For information about the main window's session management capabilities, see [MainWindow and Session Management](#4.1). For details about view components like TraceView and DecodeTrace, see [Visualization System](#7).

## UI Architecture Overview

PulseView's UI follows a hierarchical structure where the `MainWindow` contains multiple sessions in tabs, each with its own toolbar and dockable views. The following diagram shows the component hierarchy:

**Overall UI Component Hierarchy**

```mermaid
graph TD
    MW["MainWindow<br/>(QMainWindow)"]
    TabWidget["session_selector_<br/>(QTabWidget)"]
    StaticWidgets["Static Widgets"]
    NewSessionBtn["new_session_button_"]
    RunStopBtn["run_stop_button_"]
    SettingsBtn["settings_button_"]
    
    SessionWindow["Session QMainWindow<br/>(per session)"]
    MainBarWidget["MainBar Toolbar"]
    ViewDock["View Dock<br/>(QDockWidget)"]
    SubWindowDock["Sub-Window Dock<br/>(QDockWidget)"]
    
    TraceViewContent["TraceView<br/>(ViewBase)"]
    DecoderSelectorContent["DecoderSelector<br/>(SubWindowBase)"]
    
    DeviceSelector["device_selector_<br/>(DeviceToolButton)"]
    ConfigureBtn["configure_button_<br/>(PopupToolButton)"]
    ChannelsBtn["channels_button_<br/>(PopupToolButton)"]
    SampleWidgets["Sample Rate/Count<br/>Widgets"]
    
    DeviceOptionsPopup["DeviceOptions Popup"]
    ChannelsPopup["Channels Popup"]
    
    MW --> TabWidget
    MW --> StaticWidgets
    StaticWidgets --> NewSessionBtn
    StaticWidgets --> RunStopBtn
    StaticWidgets --> SettingsBtn
    
    TabWidget --> SessionWindow
    SessionWindow --> MainBarWidget
    SessionWindow --> ViewDock
    SessionWindow --> SubWindowDock
    
    ViewDock --> TraceViewContent
    SubWindowDock --> DecoderSelectorContent
    
    MainBarWidget --> DeviceSelector
    MainBarWidget --> ConfigureBtn
    MainBarWidget --> ChannelsBtn
    MainBarWidget --> SampleWidgets
    
    ConfigureBtn -.-> DeviceOptionsPopup
    ChannelsBtn -.-> ChannelsPopup
```

Sources: [pv/mainwindow.hpp:67-180](), [pv/mainwindow.cpp:72-84](), [pv/mainwindow.cpp:491-580](), [pv/toolbars/mainbar.hpp:66-191](), [pv/toolbars/mainbar.cpp:91-296]()

## Main Window Structure

The `MainWindow` class serves as the top-level application window and manages multiple sessions through a tab-based interface.

### Key Components

| Component | Type | Purpose |
|-----------|------|---------|
| `session_selector_` | `QTabWidget` | Tab widget containing all open sessions |
| `session_windows_` | `map<shared_ptr<Session>, QMainWindow*>` | Maps each session to its window |
| `view_docks_` | `map<QDockWidget*, shared_ptr<ViewBase>>` | Maps dock widgets to their views |
| `sub_windows_` | `map<QDockWidget*, shared_ptr<SubWindowBase>>` | Maps dock widgets to sub-windows |
| `new_session_button_` | `QToolButton*` | Button to create new sessions |
| `run_stop_button_` | `QToolButton*` | Button to start/stop acquisition |
| `settings_button_` | `QToolButton*` | Button to open settings dialog |

Sources: [pv/mainwindow.hpp:154-171](), [pv/mainwindow.cpp:72-84]()

### Static Tab Widget

The static tab widget sits in the corner of the tab bar and contains global controls that affect all sessions:

**Static Tab Widget Layout**

```mermaid
graph LR
    StaticWidget["static_tab_widget_<br/>(QWidget)"]
    Layout["QHBoxLayout"]
    NewSession["new_session_button_<br/>Create New Session"]
    Sep1["QFrame Separator"]
    RunStop["run_stop_button_<br/>Start/Stop Acquisition"]
    Sep2["QFrame Separator"]
    Settings["settings_button_<br/>Open Settings"]
    
    StaticWidget --> Layout
    Layout --> NewSession
    Layout --> Sep1
    Layout --> RunStop
    Layout --> Sep2
    Layout --> Settings
```

Sources: [pv/mainwindow.cpp:516-552]()

### Global Keyboard Shortcuts

The main window defines several global keyboard shortcuts that affect the active view:

| Shortcut | Action | Handler Method |
|----------|--------|----------------|
| `S` | Toggle sticky scrolling | `on_view_sticky_scrolling_shortcut()` |
| `.` (period) | Toggle sampling points display | `on_view_show_sampling_points_shortcut()` |
| `G` | Toggle analog minor grid | `on_view_show_analog_minor_grid_shortcut()` |
| `B` | Toggle colored background | `on_view_colored_bg_shortcut()` |
| `Space` | Start/stop acquisition | Triggers `run_stop_button_` click |
| `Ctrl+Q` | Close application | `close()` |
| `Ctrl+W` | Close current tab | `on_close_current_tab()` |

Sources: [pv/mainwindow.cpp:503-562]()

### Run/Stop Button State Management

The `run_stop_button_` changes its appearance based on the current capture state:

**Capture State and Button State**

```mermaid
stateDiagram-v2
    [*] --> Stopped
    Stopped --> AwaitingTrigger: start_capture()
    Stopped --> Running: start_capture() (file device)
    AwaitingTrigger --> Running: trigger received
    AwaitingTrigger --> Stopped: stop_capture()
    Running --> Stopped: stop_capture()
    
    note right of Stopped
        Icon: icon_grey_
        Text: "Run" or "Reload"
        (file devices)
    end note
    
    note right of AwaitingTrigger
        Icon: icon_red_
        Text: "Stop"
    end note
    
    note right of Running
        Icon: icon_green_
        Text: "Stop"
    end note
```

Sources: [pv/mainwindow.cpp:582-599](), [pv/mainwindow.hpp:169-171]()

## MainBar Toolbar

The `MainBar` class extends `StandardBar` and provides the primary toolbar for each session. It contains controls for device selection, file operations, configuration, and data acquisition.

### MainBar Component Layout

**MainBar Toolbar Organization**

```mermaid
graph LR
    subgraph "File Operations"
        NewView["new_view_button_"]
        Open["open_button_"]
        Save["save_button_"]
    end
    
    subgraph "Device Controls"
        DevSel["device_selector_<br/>(DeviceToolButton)"]
        Configure["configure_button_<br/>(PopupToolButton)"]
        Channels["channels_button_<br/>(PopupToolButton)"]
    end
    
    subgraph "Acquisition Controls"
        SampleCount["sample_count_<br/>(SweepTimingWidget)"]
        SampleRate["sample_rate_<br/>(SweepTimingWidget)"]
    end
    
    subgraph "Signal Operations"
        AddDecoder["add_decoder_button_"]
        AddMath["add_math_signal_button_"]
    end
```

Sources: [pv/toolbars/mainbar.hpp:159-191](), [pv/toolbars/mainbar.cpp:91-296]()

### Device Selector

The `device_selector_` is a `DeviceToolButton` that provides a dropdown menu for device selection:

- Displays the current device's name
- Lists all available devices from the `DeviceManager`
- Includes "Connect to Device..." option for manual connections
- Updates via `update_device_list()` when devices are added/removed
- Emits `device_selected()` signal when user selects a device

Sources: [pv/toolbars/mainbar.cpp:104](), [pv/toolbars/mainbar.cpp:244-245](), [pv/toolbars/mainbar.cpp:298-311]()

### Sample Rate and Count Controls

Both controls use `SweepTimingWidget` which provides flexible value input with units:

**Sample Rate Widget** (`sample_rate_`):
- Shows available sample rates from device capabilities
- Supports 1-2-5 series listing (e.g., 1 Hz, 2 Hz, 5 Hz, 10 Hz...)
- Can show continuous range with min/max/step
- Allows user-entered values when external clock is enabled
- Unit suffix: "Hz"
- Updated via `update_sample_rate_selector()`

**Sample Count Widget** (`sample_count_`):
- Shows limit samples if device supports `SR_CONF_LIMIT_SAMPLES`
- Typically displays 1-2-5 series (e.g., 1k, 2k, 5k, 10k samples)
- Unit suffix: "samples"
- Can display "No Limit" for continuous acquisition (value 0)
- Updated via `update_sample_count_selector()`

Sources: [pv/toolbars/mainbar.cpp:109-110](), [pv/toolbars/mainbar.cpp:354-438](), [pv/toolbars/mainbar.cpp:462-526]()

### Buttons with Dropdown Menus

Several toolbar buttons use `QToolButton::MenuButtonPopup` mode, providing both a default action and a dropdown menu:

**Button Menu Structure**

```mermaid
graph TD
    NewViewBtn["new_view_button_"]
    NewViewMenu["Menu: View Types"]
    TraceView["Trace View"]
    DecoderBinary["Decoder Binary View"]
    TabularDecoder["Tabular Decoder View"]
    
    OpenBtn["open_button_"]
    OpenMenu["Menu: Open Options"]
    OpenFile["Open File..."]
    RestoreSetup["Restore Setup..."]
    ImportFormats["Import Format X..."]
    
    SaveBtn["save_button_"]
    SaveMenu["Menu: Save Options"]
    Save["Save..."]
    SaveAs["Save As..."]
    SaveSelection["Save Selection..."]
    SaveSetup["Save Setup..."]
    ExportFormats["Export Format Y..."]
    
    NewViewBtn --> NewViewMenu
    NewViewMenu --> TraceView
    NewViewMenu --> DecoderBinary
    NewViewMenu --> TabularDecoder
    
    OpenBtn --> OpenMenu
    OpenMenu --> OpenFile
    OpenMenu --> RestoreSetup
    OpenMenu --> ImportFormats
    
    SaveBtn --> SaveMenu
    SaveMenu --> Save
    SaveMenu --> SaveAs
    SaveMenu --> SaveSelection
    SaveMenu --> SaveSetup
    SaveMenu --> ExportFormats
```

Sources: [pv/toolbars/mainbar.cpp:193-241]()

### Capture State Management

When capture state changes, the toolbar enables/disables controls accordingly:

```cpp
// In set_capture_state():
bool ui_enabled = (state == pv::Session::Stopped) ? true : false;

device_selector_.setEnabled(ui_enabled);
configure_button_.setEnabled(ui_enabled);
channels_button_.setEnabled(ui_enabled);
sample_count_.setEnabled(ui_enabled);
sample_rate_.setEnabled(ui_enabled);
```

This prevents users from changing device configuration during active acquisition.

Sources: [pv/toolbars/mainbar.cpp:313-322]()

## Popups and Dialogs

PulseView uses popup widgets that appear below toolbar buttons to provide configuration interfaces without modal dialogs interrupting workflow.

### Channels Popup

The `Channels` class extends `pv::widgets::Popup` and provides a comprehensive interface for enabling/disabling channels. It organizes channels by device-defined channel groups and provides bulk enable/disable operations.

**Channels Popup Layout**

```mermaid
graph TD
    ChannelsPopup["Channels Popup"]
    FilterBar["Filter Buttons Bar<br/>(QGridLayout)"]
    DisableRow["Disable Row"]
    EnableRow["Enable Row"]
    
    DisableAll["All"]
    DisableLogic["Logic"]
    DisableAnalog["Analog"]
    DisableUnnamed["Unnamed"]
    DisableNonChanging["Non-changing"]
    
    EnableAll["All"]
    EnableLogic["Logic"]
    EnableAnalog["Analog"]
    EnableNamed["Named"]
    EnableChanging["Changing"]
    
    ChannelGroups["Channel Groups<br/>(One per device group)"]
    GroupTitle["Group Title (if applicable)"]
    ChannelGrid["Channel Grid<br/>(8 columns)"]
    Checkboxes["Channel Checkboxes"]
    RowButtons["Row All/None Buttons"]
    GroupButtons["Group All/None Buttons"]
    
    ChannelsPopup --> FilterBar
    FilterBar --> DisableRow
    FilterBar --> EnableRow
    
    DisableRow --> DisableAll
    DisableRow --> DisableLogic
    DisableRow --> DisableAnalog
    DisableRow --> DisableUnnamed
    DisableRow --> DisableNonChanging
    
    EnableRow --> EnableAll
    EnableRow --> EnableLogic
    EnableRow --> EnableAnalog
    EnableRow --> EnableNamed
    EnableRow --> EnableChanging
    
    ChannelsPopup --> ChannelGroups
    ChannelGroups --> GroupTitle
    ChannelGroups --> ChannelGrid
    ChannelGrid --> Checkboxes
    ChannelGrid --> RowButtons
    ChannelGroups --> GroupButtons
```

Sources: [pv/popups/channels.cpp:58-168](), [pv/popups/channels.cpp:224-328]()

### Channels Popup Features

**1. Bulk Enable/Disable Operations:**

The filter buttons allow enabling or disabling channels based on various criteria:

| Button | Criteria |
|--------|----------|
| All | All channels |
| Logic | Channels of type `SignalBase::LogicChannel` |
| Analog | Channels of type `SignalBase::AnalogChannel` |
| Named | Channels where `name() != internal_name()` |
| Unnamed | Channels where `name() == internal_name()` |
| Changing | Logic channels with edges detected in segments |
| Non-changing | Logic channels without edges in segments |

The "Changing" detection works by calling `LogicSegment::get_subsampled_edges()` on all segments and checking if more than 2 edges are found.

Sources: [pv/popups/channels.cpp:128-155](), [pv/popups/channels.cpp:431-495]()

**2. Channel Organization:**

Channels are organized into groups based on `sigrok::ChannelGroup` definitions from the device:
- Channels in device-defined groups appear together with a group title
- Ungrouped channels appear in separate logic and analog sections
- Each channel becomes a `QCheckBox` in a grid layout (8 columns per row)

Sources: [pv/popups/channels.cpp:90-126](), [pv/popups/channels.cpp:224-328]()

**3. Dynamic Updates:**

The popup updates channel names and enable states when shown via `showEvent()`:

```cpp
// Updates checkboxes to reflect current signal state
for (auto& entry : check_box_signal_map_) {
    QCheckBox *cb = entry.first;
    const shared_ptr<SignalBase> sig = entry.second;
    cb->setChecked(sig->enabled());
    cb->setText(sig->display_name());
}
```

Sources: [pv/popups/channels.cpp:330-360]()

**4. Data Structures:**

| Member | Type | Purpose |
|--------|------|---------|
| `check_box_signal_map_` | `map<QCheckBox*, shared_ptr<SignalBase>>` | Maps checkboxes to their signals |
| `group_label_map_` | `map<shared_ptr<ChannelGroup>, QLabel*>` | Maps channel groups to title labels |
| `group_bindings_` | `vector<shared_ptr<binding::Device>>` | Property bindings for group options |
| `updating_channels_` | `bool` | Prevents recursive updates during bulk operations |

Sources: [pv/popups/channels.hpp:102-120]()

### DeviceOptions Popup

The `DeviceOptions` class provides a property form for device-specific configuration options. It uses the property binding system to automatically generate appropriate UI controls.

**DeviceOptions Structure**

```mermaid
graph TD
    DeviceOptions["DeviceOptions Popup<br/>(pv::widgets::Popup)"]
    Layout["layout_<br/>(QVBoxLayout)"]
    Binding["binding_<br/>(pv::binding::Device)"]
    PropertyForm["Property Form<br/>(QFormLayout)"]
    Properties["Device Properties"]
    
    DeviceOptions --> Layout
    Layout --> Binding
    Binding --> PropertyForm
    PropertyForm --> Properties
    
    Properties --> CaptureRatio["Capture Ratio<br/>(Int 0-100%)"]
    Properties --> TriggerSource["Trigger Source<br/>(Enum)"]
    Properties --> Coupling["Coupling<br/>(Enum)"]
    Properties --> Timebase["Timebase<br/>(Enum with formatting)"]
    Properties --> VDiv["Voltage Division<br/>(Enum with formatting)"]
    Properties --> Filter["Filter<br/>(Bool)"]
    Properties --> Others["... other options"]
```

The popup uses `binding_.add_properties_to_form(&layout_, true)` to automatically generate the UI with auto-commit enabled, so changes take effect immediately.

Sources: [pv/popups/deviceoptions.hpp:38-55](), [pv/binding/device.cpp:54-160]()

## Property Binding System

The property binding system provides a generic mechanism to connect backend configuration options to UI widgets. It abstracts the process of creating appropriate Qt widgets for different data types and handling value synchronization.

### Binding Architecture

**Property Binding Class Hierarchy**

```mermaid
graph TD
    BindingBase["Binding<br/>(base class)<br/>pv/binding/binding.hpp"]
    
    DeviceBinding["Device<br/>pv/binding/device.hpp"]
    DecoderBinding["Decoder<br/>pv/binding/decoder.hpp"]
    InputOutputBinding["InputOutput<br/>pv/binding/inputoutput.hpp"]
    
    Properties["properties_<br/>vector of shared_ptr Property"]
    
    PropertyTypes["Property Types<br/>pv/prop/"]
    BoolProp["Bool"]
    IntProp["Int"]
    DoubleProp["Double"]
    EnumProp["Enum"]
    StringProp["String"]
    
    Widgets["Qt Widgets"]
    QCheckBox["QCheckBox"]
    QSpinBox["QSpinBox"]
    QDoubleSpinBox["QDoubleSpinBox"]
    QComboBox["QComboBox"]
    QLineEdit["QLineEdit"]
    
    BindingBase --> DeviceBinding
    BindingBase --> DecoderBinding
    BindingBase --> InputOutputBinding
    
    BindingBase --> Properties
    Properties --> PropertyTypes
    
    PropertyTypes --> BoolProp
    PropertyTypes --> IntProp
    PropertyTypes --> DoubleProp
    PropertyTypes --> EnumProp
    PropertyTypes --> StringProp
    
    BoolProp -.->|creates| QCheckBox
    IntProp -.->|creates| QSpinBox
    DoubleProp -.->|creates| QDoubleSpinBox
    EnumProp -.->|creates| QComboBox
    StringProp -.->|creates| QLineEdit
```

Sources: [pv/binding/binding.hpp:52-75](), [pv/binding/device.hpp:45-76](), [pv/binding/decoder.hpp:42-60](), [pv/binding/inputoutput.hpp:43-79]()

### Binding Workflow

The property binding system follows this workflow:

1. **Construction**: A binding subclass is constructed with a configurable object (device, decoder, input/output format)
2. **Property Discovery**: The binding queries available configuration options from the backend
3. **Widget Creation**: For each option, the binding creates an appropriate `Property` subclass that generates Qt widgets
4. **Form Generation**: `add_properties_to_form(QFormLayout*, bool auto_commit)` adds all widgets to a form layout
5. **Value Synchronization**: Property getter/setter lambdas handle reading and writing values
6. **Change Notification**: Bindings emit signals when configuration changes

Sources: [pv/binding/binding.cpp:52-109]()

### Device Binding Details

The `Device` binding connects to sigrok device configuration via the `sigrok::Configurable` interface:

**Device Binding Property Creation Flow**

```mermaid
sequenceDiagram
    participant Binding as Device Binding
    participant Configurable as sigrok::Configurable
    participant Property as Property Object
    participant Widget as Qt Widget
    
    Note over Binding: Constructor
    Binding->>Configurable: config_keys()
    Configurable-->>Binding: vector of ConfigKey
    
    loop For each ConfigKey
        Binding->>Configurable: config_capabilities(key)
        Configurable-->>Binding: set of Capability
        
        alt Has GET and SET capabilities
            Note over Binding: Create getter/setter lambdas
            Binding->>Binding: Create Property with lambdas
            Note over Property: Getter calls config_get(key)<br/>Setter calls config_set(key, value)
        else Missing GET or SET
            Note over Binding: Skip this key<br/>(may log warning)
        end
    end
    
    Note over Binding: Later: add_properties_to_form()
    Binding->>Property: get_widget(parent, auto_commit)
    Property->>Widget: Create QWidget
    Widget-->>Binding: Widget pointer
```

Sources: [pv/binding/device.cpp:54-160]()

### Supported Device Properties

The `Device` binding handles various sigrok configuration keys with appropriate widgets and formatting:

| Config Key | Widget Type | Special Handling |
|------------|-------------|------------------|
| `SR_CONF_SAMPLERATE` | (not bound) | Shown in MainBar's `sample_rate_` widget |
| `SR_CONF_CAPTURE_RATIO` | Int (0-100) | Suffix: "%", Range: 0-100 |
| `SR_CONF_LIMIT_FRAMES` | Int | Special value "No Limit" for 0 |
| `SR_CONF_PATTERN_MODE` | Enum | Lists available test patterns |
| `SR_CONF_TRIGGER_SOURCE` | Enum | Lists trigger sources |
| `SR_CONF_TRIGGER_SLOPE` | Enum | Edge/level trigger options |
| `SR_CONF_COUPLING` | Enum | AC/DC coupling modes |
| `SR_CONF_TIMEBASE` | Enum | Formatted with `sr_period_string()` |
| `SR_CONF_VDIV` | Enum | Formatted with `sr_voltage_string()` |
| `SR_CONF_VOLTAGE_THRESHOLD` | Enum | Custom format: "L<1.4V H>3.3V" |
| `SR_CONF_PROBE_FACTOR` | Int or Enum | Probe attenuation (1x, 10x, etc.) |
| `SR_CONF_FILTER` | Bool | Enable/disable filter |
| `SR_CONF_EXTERNAL_CLOCK` | Bool | External clock source |
| `SR_CONF_RLE` | Bool | Run-length encoding |
| `SR_CONF_AVERAGING` | Bool | Sample averaging |

The binding automatically determines the widget type based on:
- ConfigKey capabilities (LIST capability → Enum)
- GVariant type (`"b"` → Bool, `"i"/"t"/"u"` → Int, `"d"` → Double, `"s"` → String)

Sources: [pv/binding/device.cpp:94-158]()

### Property Widget with Help Button

When a property has a description, the binding adds a help button with a toggle-able help label:

**Property Help System**

```mermaid
graph TD
    FormLayout["QFormLayout"]
    PropertyRow["Property Row"]
    HBoxLayout["QHBoxLayout"]
    Widget["Input Widget<br/>(e.g., QComboBox)"]
    HelpBtn["Help Button<br/>(QPushButton)"]
    HelpLabel["Help Label<br/>(QLabel, hidden by default)"]
    
    FormLayout --> PropertyRow
    PropertyRow --> HBoxLayout
    HBoxLayout --> Widget
    HBoxLayout --> HelpBtn
    FormLayout --> HelpLabel
    
    HelpBtn -.->|clicked()| HelpLabel
    
    Note right of HelpBtn: Icon: help-browser.png<br/>Flat style<br/>Tooltip shows description
    Note right of HelpLabel: Word wrap enabled<br/>Size policy: MinimumExpanding<br/>Toggled by help button
```

Sources: [pv/binding/binding.cpp:64-87]()

### Decoder Binding

The `Decoder` binding provides UI for protocol decoder options defined in `srd_decoder_option` structures:

```cpp
// For each option in dec->options:
const Property::Getter get = [&, opt]() {
    return getter(opt->id); };
const Property::Setter set = [&, opt](Glib::VariantBase value) {
    setter(opt->id, value); };
```

The setter calls `decoder_->set_option()` and triggers `decode_signal_->begin_decode()` to restart decoding with new options.

Sources: [pv/binding/decoder.cpp:49-140]()

### InputOutput Binding

The `InputOutput` binding handles options for input and output file formats:

- Used by import/export dialogs (`dialogs::InputOutputOptions`)
- Stores option values in `options_` map (`map<string, Glib::VariantBase>`)
- Determines property types automatically from variant types
- Options are passed to `InputFormat::create_input()` or `OutputFormat::create_output()`

Sources: [pv/binding/inputoutput.cpp:59-116]()

## Widget Interaction Flows

### Device Configuration Update Flow

When a user changes device configuration (e.g., sample rate), the following sequence occurs:

**Sample Rate Change Sequence**

```mermaid
sequenceDiagram
    participant User
    participant Widget as sample_rate_<br/>(SweepTimingWidget)
    participant MainBar
    participant Device as sigrok::Device
    
    User->>Widget: Edit value
    Widget->>MainBar: value_changed() signal
    MainBar->>MainBar: on_sample_rate_changed()
    
    alt Not currently updating
        MainBar->>MainBar: commit_sample_rate()
        MainBar->>Device: config_set(SAMPLERATE, value)
        Device-->>MainBar: Success
        
        Note over MainBar: Device may impose constraints
        MainBar->>MainBar: update_sample_rate_selector()
        Note over MainBar: Update display if device changed value
        
        MainBar->>MainBar: update_sample_count_selector()
        Note over MainBar: Some devices limit sample count<br/>based on sample rate
    end
```

The `updating_sample_rate_` flag prevents recursive updates when `commit_sample_rate()` calls `update_sample_rate_selector()`, which would otherwise trigger `value_changed()` again.

Sources: [pv/toolbars/mainbar.cpp:800-804](), [pv/toolbars/mainbar.cpp:572-625]()

### Channel Enable/Disable Flow

When a user toggles a channel checkbox in the Channels popup:

**Channel Toggle Sequence**

```mermaid
sequenceDiagram
    participant User
    participant Checkbox as QCheckBox
    participant Channels as Channels Popup
    participant SignalBase
    participant Session
    participant Views as All Views
    
    User->>Checkbox: Click checkbox
    Checkbox->>Channels: toggled(bool) signal
    Channels->>Channels: check_box_mapper_.map()
    Channels->>Channels: on_channel_checked(QWidget*)
    
    alt Not batch updating (updating_channels_ == false)
        Channels->>Channels: Find signal in check_box_signal_map_
        Channels->>SignalBase: set_enabled(state)
        
        Note over SignalBase: Signal propagates to views
        SignalBase->>Session: enabled_changed signal (implicit)
        Session->>Views: Update channel visibility
        
        Note over Views: Views show/hide trace<br/>based on enabled state
    end
```

The `updating_channels_` flag is set to `true` during bulk operations (e.g., "Enable All Logic") to prevent individual signal updates from triggering view updates until all channels are processed.

Sources: [pv/popups/channels.cpp:256-273](), [pv/popups/channels.cpp:362-383](), [pv/popups/channels.cpp:170-184]()

### Capture State UI Update Flow

When capture state changes, multiple UI components are updated:

**Capture State Change Propagation**

```mermaid
sequenceDiagram
    participant Session
    participant MainWindow
    participant MainBar
    participant Widgets as UI Widgets
    
    Session->>Session: set_capture_state(Running)
    Session->>Session: Q_EMIT capture_state_changed(Running)
    
    par MainBar update
        Session->>MainBar: capture_state_changed(Running) signal
        MainBar->>MainBar: on_capture_state_changed(Running)
        MainBar->>MainBar: set_capture_state(Running)
        MainBar->>Widgets: setEnabled(false)
        Note over Widgets: Disables:<br/>- device_selector_<br/>- configure_button_<br/>- channels_button_<br/>- sample_count_<br/>- sample_rate_
    and MainWindow update
        Session->>MainWindow: capture_state_changed(Running) signal
        MainWindow->>MainWindow: on_session_capture_state_changed(Running)
        MainWindow->>MainWindow: update_acq_button(session)
        Note over MainWindow: Updates run_stop_button_:<br/>- Icon: icon_green_<br/>- Text: "Stop"
    end
```

When capture stops, widgets are re-enabled:
```cpp
bool ui_enabled = (state == pv::Session::Stopped) ? true : false;
```

Sources: [pv/session.cpp:1061-1077](), [pv/toolbars/mainbar.cpp:313-322](), [pv/mainwindow.cpp:582-599](), [pv/mainwindow.cpp:816-829]()

## Summary

PulseView's user interface components follow a modular, hierarchical architecture:

**Key Architectural Patterns:**

1. **Separation of Concerns**: `MainWindow` manages sessions and global UI, `MainBar` handles per-session controls, popups provide focused configuration
2. **Property Binding System**: Generic framework automatically generates UI widgets from backend metadata, eliminating need for custom code per device/decoder
3. **Signal/Slot Communication**: Qt signals connect components loosely, allowing UI updates without tight coupling
4. **State Management**: UI widgets enable/disable based on capture state to prevent invalid operations
5. **Non-Modal Popups**: Configuration popups allow users to adjust settings without blocking the main window

**Component Responsibilities:**

| Component | Responsibility |
|-----------|----------------|
| `MainWindow` | Session lifecycle, tab management, global shortcuts |
| `MainBar` | Device selection, acquisition controls, file operations |
| `Channels` popup | Channel enable/disable, bulk operations |
| `DeviceOptions` popup | Device-specific configuration |
| `Binding` classes | Generic property-to-widget mapping |

This design allows PulseView to support a wide variety of devices, decoders, and file formats without requiring custom UI code for each one.

Sources: [pv/mainwindow.cpp:1-991](), [pv/toolbars/mainbar.cpp:1-890](), [pv/binding/binding.cpp:1-145](), [pv/binding/device.cpp:1-244]()

---

# Page: Toolbars and Controls

# Toolbars and Controls

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pv/mainwindow.cpp](pv/mainwindow.cpp)
- [pv/mainwindow.hpp](pv/mainwindow.hpp)
- [pv/popups/deviceoptions.cpp](pv/popups/deviceoptions.cpp)
- [pv/session.cpp](pv/session.cpp)
- [pv/session.hpp](pv/session.hpp)
- [pv/storesession.cpp](pv/storesession.cpp)
- [pv/toolbars/mainbar.cpp](pv/toolbars/mainbar.cpp)
- [pv/toolbars/mainbar.hpp](pv/toolbars/mainbar.hpp)

</details>



This document describes the toolbar and control UI components in PulseView that provide user interface for device configuration, data acquisition control, and session management. These components are primarily implemented in the MainWindow's static toolbar and the session-specific MainBar toolbar.

For information about the property binding system used by device and decoder configuration, see [Property Binding System](#8.3). For details on the dialogs and popups triggered by these controls, see [Dialogs and Popups](#8.2).

## Overview

PulseView has a two-level toolbar hierarchy:

1. **MainWindow Static Toolbar**: Provides session-level controls (new session, run/stop acquisition, settings)
2. **MainBar Toolbar**: Provides acquisition configuration controls (device selection, sample rate/count, channels, file operations)

The MainWindow toolbar is shared across all sessions via a corner widget in the tab selector, while each session has its own MainBar instance attached to its main trace view.

**Toolbar Architecture Diagram**

```mermaid
graph TB
    MW["MainWindow"]
    StaticWidget["static_tab_widget_<br/>(QWidget)"]
    SessionSelector["session_selector_<br/>(QTabWidget)"]
    
    NewBtn["new_session_button_<br/>(QToolButton)"]
    RunStopBtn["run_stop_button_<br/>(QToolButton)"]
    SettingsBtn["settings_button_<br/>(QToolButton)"]
    
    SessionWindow["QMainWindow<br/>(per session)"]
    MainBarInst["MainBar<br/>(toolbar instance)"]
    TraceView["views::trace::View"]
    
    DeviceSelector["device_selector_<br/>(DeviceToolButton)"]
    SampleRate["sample_rate_<br/>(SweepTimingWidget)"]
    SampleCount["sample_count_<br/>(SweepTimingWidget)"]
    ConfigBtn["configure_button_<br/>(PopupToolButton)"]
    ChannelsBtn["channels_button_<br/>(PopupToolButton)"]
    
    MW --> SessionSelector
    SessionSelector --> StaticWidget
    StaticWidget --> NewBtn
    StaticWidget --> RunStopBtn
    StaticWidget --> SettingsBtn
    
    SessionSelector --> SessionWindow
    SessionWindow --> MainBarInst
    SessionWindow --> TraceView
    
    MainBarInst --> DeviceSelector
    MainBarInst --> SampleRate
    MainBarInst --> SampleCount
    MainBarInst --> ConfigBtn
    MainBarInst --> ChannelsBtn
```

Sources: [pv/mainwindow.cpp:491-580](), [pv/toolbars/mainbar.cpp:91-296]()

## MainWindow Static Toolbar

The static toolbar is created in `MainWindow::setup_ui()` and contains controls that affect all sessions or the application globally.

### Components

| Button | Member Variable | Purpose | Keyboard Shortcut |
|--------|----------------|---------|-------------------|
| New Session | `new_session_button_` | Creates a new session tab | None |
| Run/Stop | `run_stop_button_` | Starts/stops data acquisition | Space |
| Settings | `settings_button_` | Opens global settings dialog | None |

### Run/Stop Button State Management

The run/stop button dynamically updates its icon and text based on the current session's capture state:

**Run/Stop Button State Machine**

```mermaid
stateDiagram-v2
    [*] --> Grey: No session
    Grey --> Grey: icon_grey_<br/>Text: "Run"
    Grey --> Red: start_capture()
    Red --> Red: icon_red_<br/>Text: "Stop"
    Red --> Green: trigger acquired
    Green --> Green: icon_green_<br/>Text: "Stop"
    Red --> Grey: stop_capture()
    Green --> Grey: stop_capture()
    
    note right of Red
        AwaitingTrigger state
    end note
    
    note right of Green
        Running state
    end note
```

The button state is updated in `MainWindow::update_acq_button()` which is called when:
- Session capture state changes (`on_session_capture_state_changed`)
- Session device changes (`on_session_device_changed`)
- Focus switches between sessions (`on_focused_session_changed`)

For file devices, the button text changes from "Run" to "Reload" to indicate that it will re-read the file.

Sources: [pv/mainwindow.cpp:516-534](), [pv/mainwindow.cpp:582-599](), [pv/mainwindow.cpp:671-717]()

### Layout and Visual Structure

The static toolbar uses a `QHBoxLayout` with visual separators between button groups:

```
[New Session] | [Run/Stop] | [Settings]
```

The layout is set as the corner widget of the `session_selector_` QTabWidget using `Qt::TopLeftCorner` positioning.

Sources: [pv/mainwindow.cpp:536-552]()

## MainBar Toolbar

The MainBar provides per-session controls for device configuration and data acquisition parameters. It inherits from `views::trace::StandardBar` and is instantiated for each session's main trace view.

### Device Selector

The `device_selector_` is a `DeviceToolButton` widget that displays the currently selected device and allows switching between available devices.

**Device Selection Flow**

```mermaid
sequenceDiagram
    participant User
    participant DeviceSelector as device_selector_
    participant MainBar
    participant Session
    participant DeviceManager
    
    User->>DeviceSelector: Click dropdown
    DeviceSelector->>DeviceManager: Get device list
    DeviceManager-->>DeviceSelector: Return devices
    DeviceSelector-->>User: Show device menu
    User->>DeviceSelector: Select device
    DeviceSelector->>MainBar: device_selected() signal
    MainBar->>Session: select_device()
    Session->>Session: set_device()
    Session->>MainBar: device_changed() signal
    MainBar->>MainBar: update_device_config_widgets()
```

When a device is selected, the following update sequence occurs:
1. `on_device_selected()` is called
2. Session's `select_device()` sets the new device
3. Session emits `device_changed()` signal
4. `on_device_changed()` updates the device list and configuration widgets

Sources: [pv/toolbars/mainbar.cpp:104](), [pv/toolbars/mainbar.cpp:244-245](), [pv/toolbars/mainbar.cpp:773-787]()

### Sample Rate Control

The `sample_rate_` widget is a `SweepTimingWidget` that allows users to configure the sampling rate. It supports different presentation modes based on device capabilities:

**Sample Rate Widget Modes**

| Mode | Condition | Description |
|------|-----------|-------------|
| List | Device provides discrete rates | Shows dropdown of available rates |
| 1-2-5 List | Step size is 1 | Shows common engineering values |
| Spin box | Custom step size | Shows min/max/step configuration |
| User entry | External clock enabled | Allows arbitrary rate input |
| None | No samplerate support | Widget hidden |

The update logic in `update_sample_rate_selector()`:

1. Checks if device supports `ConfigKey::EXTERNAL_CLOCK` - if enabled, allows user-entered values
2. Queries device for `ConfigKey::SAMPLERATE` capability list
3. Parses the returned variant to determine if it's:
   - `samplerate-steps`: min/max/step tuple
   - `samplerates`: array of discrete values
4. Configures widget display mode accordingly

Sources: [pv/toolbars/mainbar.cpp:109-110](), [pv/toolbars/mainbar.cpp:354-438]()

### Sample Count Control

The `sample_count_` widget controls the number of samples to acquire. It's only visible when the device supports `ConfigKey::LIMIT_SAMPLES`.

**Sample Count Configuration**

```mermaid
graph LR
    Check["Check device capability"]
    Query["Query LIMIT_SAMPLES range"]
    Default["Set default<br/>(1M samples)"]
    Clamp["Clamp to min/max"]
    Display["Show 1-2-5 list"]
    Commit["Commit to device"]
    
    Check --> Query
    Query --> Default
    Default --> Clamp
    Clamp --> Display
    Display --> Commit
```

Constants defined in MainBar:
- `MinSampleCount = 100`
- `MaxSampleCount = 1000000000000` (1 trillion)
- `DefaultSampleCount = 1000000` (1 million)

The widget automatically commits changes to the device when the user modifies the value, triggering `on_sample_count_changed()` → `commit_sample_count()`.

Sources: [pv/toolbars/mainbar.cpp:84-86](), [pv/toolbars/mainbar.cpp:462-526](), [pv/toolbars/mainbar.cpp:599-625]()

### Configure Button

The `configure_button_` is a `PopupToolButton` that opens a `DeviceOptions` popup containing device-specific configuration options.

The popup is dynamically created in `update_device_config_widgets()`:
1. Creates new `DeviceOptions` instance with current device
2. Sets as popup content for the button
3. Button visibility controlled by whether device has configurable properties
4. `DeviceOptions` uses property binding system (see [Property Binding System](#8.3))

When device options change:
- `DeviceOptions::binding()` emits `config_changed()` signal
- Connected to `MainBar::on_config_changed()`
- Triggers re-commit of sample rate and count to handle interdependencies

Sources: [pv/toolbars/mainbar.cpp:105-106](), [pv/toolbars/mainbar.cpp:547-550](), [pv/toolbars/mainbar.cpp:806-814](), [pv/popups/deviceoptions.cpp:36-60]()

### Channels Button

The `channels_button_` opens a `Channels` popup for enabling/disabling individual channels and configuring channel properties.

**Channels Configuration Flow**

```mermaid
graph TD
    ClickBtn["Click channels_button_"]
    ShowPopup["Display Channels popup"]
    UserConfig["User enables/disables<br/>channels"]
    UpdateSignals["Update signal bases"]
    RefreshView["Refresh trace view"]
    
    ClickBtn --> ShowPopup
    ShowPopup --> UserConfig
    UserConfig --> UpdateSignals
    UpdateSignals --> RefreshView
```

The channels popup is recreated each time the device changes to reflect the current device's channel configuration.

Sources: [pv/toolbars/mainbar.cpp:107-108](), [pv/toolbars/mainbar.cpp:552-554]()

### File Operation Buttons

MainBar provides three file operation buttons with dropdown menus:

#### New View Button

Creates new views of different types (Trace, Decoder Binary, Tabular Decoder). Uses a menu to select view type:

```mermaid
graph LR
    NewViewBtn["new_view_button_"]
    Menu["QMenu with view types"]
    Action["QAction per type"]
    Signal["new_view() signal"]
    MainWindow["MainWindow::on_new_view()"]
    AddView["add_view()"]
    
    NewViewBtn --> Menu
    Menu --> Action
    Action --> Signal
    Signal --> MainWindow
    MainWindow --> AddView
```

Sources: [pv/toolbars/mainbar.cpp:101](), [pv/toolbars/mainbar.cpp:193-205](), [pv/toolbars/mainbar.cpp:816-823]()

#### Open Button

Opens files or imports data. The button menu includes:
- "Open..." action (`action_open_`)
- Separator
- "Restore Session Setup..." action
- Import submenu with available input formats

The import menu is dynamically populated from sigrok's available input formats.

Sources: [pv/toolbars/mainbar.cpp:102](), [pv/toolbars/mainbar.cpp:207-222](), [pv/toolbars/mainbar.cpp:729-771]()

#### Save Button

Saves data or exports to various formats. Menu structure:
- "Save..." action (`action_save_`)
- "Save As..." action
- "Save Selected Range As..." action (Ctrl+R)
- Separator
- "Save Session Setup..." action
- Export submenu with available output formats

The export functionality supports saving either the full capture or a cursor-selected range.

Sources: [pv/toolbars/mainbar.cpp:103](), [pv/toolbars/mainbar.cpp:224-241](), [pv/toolbars/mainbar.cpp:636-727]()

### Signal Addition Buttons

Two buttons allow adding generated signals:

**Add Decoder Button** (when `ENABLE_DECODE` is defined):
- Icon: `:/icons/add-decoder.svg`
- Tooltip: "Add protocol decoder"
- Shortcut: D key
- Action: Emits `show_decoder_selector()` signal → Opens decoder selector subwindow

**Add Math Signal Button**:
- Icon: `:/icons/add-math-signal.svg`  
- Tooltip: "Add math signal"
- Shortcut: M key
- Action: Creates new `MathSignal` instance and adds to session

Sources: [pv/toolbars/mainbar.cpp:248-265]()

## Control Interdependencies

Device configuration controls have interdependencies that require careful update ordering:

**Configuration Update Dependencies**

```mermaid
graph TD
    DevChange["Device Changed"]
    UpdateRate["update_sample_rate_selector()"]
    UpdateCount["update_sample_count_selector()"]
    RateChange["Sample Rate Changed"]
    CountChange["Sample Count Changed"]
    CommitRate["commit_sample_rate()"]
    CommitCount["commit_sample_count()"]
    
    DevChange --> UpdateRate
    DevChange --> UpdateCount
    
    RateChange --> CommitRate
    CommitRate --> UpdateCount
    
    CountChange --> CommitCount
    CommitCount --> UpdateRate
    
    style CommitRate fill:#f9f9f9
    style CommitCount fill:#f9f9f9
```

Key observations:
1. Committing sample rate may affect available sample count range (devices with limited memory)
2. Committing sample count may affect available sample rate options
3. Update methods check `updating_sample_rate_` and `updating_sample_count_` flags to prevent recursion
4. Device configuration changes trigger both rate and count re-evaluation

Sources: [pv/toolbars/mainbar.cpp:572-625](), [pv/toolbars/mainbar.cpp:806-814]()

## Enable/Disable State Management

Controls are enabled/disabled based on capture state to prevent configuration changes during acquisition:

**Capture State Control Logic**

| Control | Stopped | AwaitingTrigger/Running |
|---------|---------|-------------------------|
| Device Selector | Enabled | Disabled |
| Configure Button | Enabled | Disabled |
| Channels Button | Enabled | Disabled |
| Sample Count | Enabled | Disabled |
| Sample Rate | Enabled | Disabled |

Implementation in `set_capture_state()`:

```cpp
bool ui_enabled = (state == pv::Session::Stopped) ? true : false;

device_selector_.setEnabled(ui_enabled);
configure_button_.setEnabled(ui_enabled);
channels_button_.setEnabled(ui_enabled);
sample_count_.setEnabled(ui_enabled);
sample_rate_.setEnabled(ui_enabled);
```

Sources: [pv/toolbars/mainbar.cpp:313-322]()

## Widget Update Sequence

When a device is changed, the following update sequence ensures all widgets reflect the new device's capabilities:

**Device Change Update Sequence**

```mermaid
sequenceDiagram
    participant Session
    participant MainBar
    participant DeviceSelector as device_selector_
    participant ConfigBtn as configure_button_
    participant ChannelsBtn as channels_button_
    participant SampleRate as sample_rate_
    participant SampleCount as sample_count_
    
    Session->>MainBar: device_changed() signal
    MainBar->>MainBar: on_device_changed()
    MainBar->>MainBar: update_device_list()
    MainBar->>DeviceSelector: set_device_list()
    MainBar->>MainBar: update_device_config_widgets()
    
    MainBar->>ConfigBtn: Create new DeviceOptions popup
    MainBar->>ChannelsBtn: Create new Channels popup
    MainBar->>ConfigBtn: Set visibility based on properties
    
    MainBar->>MainBar: update_sample_count_selector()
    MainBar->>SampleCount: Check LIMIT_SAMPLES capability
    MainBar->>SampleCount: show_125_list() or show_none()
    
    MainBar->>MainBar: update_sample_rate_selector()
    MainBar->>SampleRate: Check SAMPLERATE capability
    MainBar->>SampleRate: show_list() / show_125_list() / show_min_max_step()
    MainBar->>MainBar: update_sample_rate_selector_value()
```

Sources: [pv/toolbars/mainbar.cpp:298-311](), [pv/toolbars/mainbar.cpp:528-570](), [pv/toolbars/mainbar.cpp:783-787]()

## Toolbar Creation and Lifecycle

MainBar instances are created when a trace view is added to a session:

1. `MainWindow::add_view()` creates a trace view
2. If this is the first view for the session (no `main_bar_` exists):
   - Creates `MainBar` instance passing session and trace view
   - Adds toolbar to dock's QMainWindow
   - Stores in session via `session.set_main_bar()`
   - Connects signals for new view creation and decoder selection
3. Additional trace views get a `StandardBar` instead of `MainBar`

Sources: [pv/mainwindow.cpp:205-230](), [pv/toolbars/mainbar.cpp:91-296]()

---

# Page: Dialogs and Popups

# Dialogs and Popups

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pv/binding/binding.cpp](pv/binding/binding.cpp)
- [pv/binding/binding.hpp](pv/binding/binding.hpp)
- [pv/devicemanager.cpp](pv/devicemanager.cpp)
- [pv/devicemanager.hpp](pv/devicemanager.hpp)
- [pv/dialogs/connect.cpp](pv/dialogs/connect.cpp)
- [pv/dialogs/connect.hpp](pv/dialogs/connect.hpp)
- [pv/popups/channels.cpp](pv/popups/channels.cpp)
- [pv/popups/channels.hpp](pv/popups/channels.hpp)
- [pv/popups/deviceoptions.cpp](pv/popups/deviceoptions.cpp)
- [pv/popups/deviceoptions.hpp](pv/popups/deviceoptions.hpp)
- [signalhandler.hpp](signalhandler.hpp)

</details>



This page documents the dialog windows and popup widgets used in PulseView for device connection, channel configuration, and device options. These provide focused user interfaces for specific tasks without replacing the main application window.

For information about the main application settings dialog and global configuration, see [Settings System](#4.3). For device discovery and management infrastructure, see [Device Management](#4.2).

## Overview

PulseView uses two distinct types of modal UI components:

- **Dialogs**: Standard Qt `QDialog` windows that block interaction with other windows until dismissed. Used for complex, multi-step operations.
- **Popups**: Custom `pv::widgets::Popup` widgets that appear as floating overlays. Used for quick configuration changes without full modal blocking.

The three main UI components covered in this page are:

| Component | Type | Purpose | Location |
|-----------|------|---------|----------|
| Connect | Dialog | Multi-step device connection wizard | `pv/dialogs/connect.cpp` |
| Channels | Popup | Enable/disable channels with filtering | `pv/popups/channels.cpp` |
| DeviceOptions | Popup | Configure device-specific settings | `pv/popups/deviceoptions.cpp` |

Sources: [pv/dialogs/connect.hpp:58](), [pv/popups/channels.hpp:64](), [pv/popups/deviceoptions.hpp:38]()

## Connect Dialog Architecture

The `Connect` dialog provides a four-step wizard interface for discovering and connecting to hardware devices. It is invoked from the MainBar toolbar when the user wants to connect to a new device.

### Dialog Components

```mermaid
graph TB
    subgraph "Connect Dialog (QDialog)"
        LAYOUT["layout_<br/>(QVBoxLayout)"]
        FORM["form_<br/>(QWidget)"]
        FORM_LAYOUT["form_layout_<br/>(QFormLayout)"]
        BBOX["button_box_<br/>(QDialogButtonBox)"]
    end
    
    subgraph "Step 1: Driver Selection"
        DRIVERS["drivers_<br/>(QComboBox)"]
        GB1["QGroupBox:<br/>'Choose the driver'"]
    end
    
    subgraph "Step 2: Interface Configuration"
        USB_RB["USB RadioButton"]
        SERIAL_RB["Serial Port RadioButton"]
        TCP_RB["TCP/IP RadioButton"]
        SERIAL_CFG["serial_config_<br/>(QWidget)"]
        TCP_CFG["tcp_config_<br/>(QWidget)"]
        GB2["QGroupBox:<br/>'Choose the interface'"]
    end
    
    subgraph "Serial Configuration"
        SERIAL_DEV["serial_devices_<br/>(QComboBox)"]
        SERIAL_BAUD["serial_baudrate_<br/>(QComboBox)"]
    end
    
    subgraph "TCP Configuration"
        TCP_HOST["tcp_host_<br/>(QLineEdit)"]
        TCP_PORT["tcp_port_<br/>(QSpinBox)"]
        TCP_PROTO["tcp_protocol_<br/>(QComboBox)"]
    end
    
    subgraph "Step 3: Scan"
        SCAN_BTN["scan_button_<br/>(QPushButton)"]
        GB3["QGroupBox:<br/>'Scan for devices'"]
    end
    
    subgraph "Step 4: Device Selection"
        DEV_LIST["device_list_<br/>(QListWidget)"]
        GB4["QGroupBox:<br/>'Select the device'"]
    end
    
    LAYOUT --> FORM
    LAYOUT --> BBOX
    FORM --> FORM_LAYOUT
    
    FORM_LAYOUT --> GB1
    FORM_LAYOUT --> GB2
    FORM_LAYOUT --> GB3
    FORM_LAYOUT --> GB4
    
    GB1 --> DRIVERS
    
    GB2 --> USB_RB
    GB2 --> SERIAL_RB
    GB2 --> SERIAL_CFG
    GB2 --> TCP_RB
    GB2 --> TCP_CFG
    
    SERIAL_CFG --> SERIAL_DEV
    SERIAL_CFG --> SERIAL_BAUD
    
    TCP_CFG --> TCP_HOST
    TCP_CFG --> TCP_PORT
    TCP_CFG --> TCP_PROTO
    
    GB3 --> SCAN_BTN
    GB4 --> DEV_LIST
```

Sources: [pv/dialogs/connect.hpp:82-103](), [pv/dialogs/connect.cpp:50-160]()

### Driver Population and Scanning

The dialog interacts with `DeviceManager` to discover and scan for devices:

```mermaid
graph LR
    CONNECT["Connect Dialog"]
    DM["DeviceManager"]
    CTX["sigrok::Context"]
    DRV["sigrok::Driver"]
    HWDEV["HardwareDevice"]
    
    CONNECT -->|"populate_drivers()"| DM
    DM -->|"context()->drivers()"| CTX
    CTX -->|"driver list"| CONNECT
    
    CONNECT -->|"scan_pressed()"| DRV
    CONNECT -->|"build drvopts map"| DRV
    DRV -->|"driver_scan(driver, drvopts)"| DM
    DM -->|"driver->scan()"| CTX
    CTX -->|"list<HardwareDevice>"| DM
    DM -->|"devices"| CONNECT
    
    CONNECT -->|"populate device_list_"| DEV_LIST["QListWidget"]
    CONNECT -->|"get_selected_device()"| HWDEV
```

Sources: [pv/dialogs/connect.cpp:171-193](), [pv/dialogs/connect.cpp:222-285]()

### Key Methods

**`populate_drivers()`** [pv/dialogs/connect.cpp:171-193]()
- Iterates through all drivers from `device_manager_.context()->drivers()`
- Filters drivers supporting `LOGIC_ANALYZER` or `OSCILLOSCOPE` config keys
- Populates `drivers_` QComboBox with long name and driver name

**`populate_serials(shared_ptr<Driver> driver)`** [pv/dialogs/connect.cpp:195-202]()
- Queries available serial ports for the selected driver
- Uses `device_manager_.context()->serials(driver)`
- Populates `serial_devices_` QComboBox

**`scan_pressed()`** [pv/dialogs/connect.cpp:222-285]()
- Builds a `drvopts` map with connection parameters:
  - For serial: `ConfigKey::CONN` (device path) and `ConfigKey::SERIALCOMM` (baud rate)
  - For TCP: `ConfigKey::CONN` (formatted connection string)
- Calls `device_manager_.driver_scan(driver, drvopts)`
- Populates `device_list_` with discovered devices
- Each list item stores the `HardwareDevice` in `Qt::UserRole` data

**`get_selected_device()`** [pv/dialogs/connect.cpp:162-169]()
- Returns the `HardwareDevice` from the currently selected list item
- Used by MainWindow to get the user's device selection

Sources: [pv/dialogs/connect.cpp:171-285]()

### Connection String Formats

The dialog supports multiple connection methods:

| Method | ConfigKey | Format Example |
|--------|-----------|----------------|
| USB | Auto-detected | Automatic via driver scan |
| Serial | `CONN`, `SERIALCOMM` | `/dev/ttyUSB0`, `115200/8n1` |
| TCP Raw | `CONN` | `tcp-raw/192.168.1.100/5555` |
| TCP VXI | `CONN` | `vxi/192.168.1.100/5555` |

Sources: [pv/dialogs/connect.cpp:237-267]()

## Channels Popup

The `Channels` popup provides an interface for enabling/disabling channels and configuring channel group properties. It inherits from `pv::widgets::Popup` rather than `QDialog`, making it a non-blocking overlay.

### Popup Structure

```mermaid
graph TB
    POPUP["Channels<br/>(Popup)"]
    LAYOUT["layout_<br/>(QFormLayout)"]
    
    subgraph "Channel Groups"
        GRP1["Channel Group 1<br/>(QGridLayout)"]
        GRP2["Channel Group 2<br/>(QGridLayout)"]
        GRP3["Ungrouped Logic<br/>(QGridLayout)"]
        GRP4["Ungrouped Analog<br/>(QGridLayout)"]
    end
    
    subgraph "Group Contents"
        TITLE["Group Title<br/>(QLabel)"]
        CHECKBOXES["Channel Checkboxes<br/>(8 per row)"]
        ROW_BTNS["Row All/None<br/>(QPushButton)"]
        GRP_BTNS["Group All/None<br/>(QPushButton)"]
        BINDING["Device Binding<br/>(group properties)"]
    end
    
    subgraph "Filter Buttons"
        FILTER_BAR["filter_buttons_bar_<br/>(QGridLayout)"]
        EN_ALL["enable_all_channels_"]
        DIS_ALL["disable_all_channels_"]
        EN_LOGIC["enable_all_logic_channels_"]
        EN_ANALOG["enable_all_analog_channels_"]
        EN_NAMED["enable_all_named_channels_"]
        EN_CHANGING["enable_all_changing_channels_"]
    end
    
    POPUP --> LAYOUT
    LAYOUT --> GRP1
    LAYOUT --> GRP2
    LAYOUT --> GRP3
    LAYOUT --> GRP4
    LAYOUT --> FILTER_BAR
    
    GRP1 --> TITLE
    GRP1 --> CHECKBOXES
    GRP1 --> ROW_BTNS
    GRP1 --> GRP_BTNS
    GRP1 --> BINDING
    
    FILTER_BAR --> EN_ALL
    FILTER_BAR --> DIS_ALL
    FILTER_BAR --> EN_LOGIC
    FILTER_BAR --> EN_ANALOG
    FILTER_BAR --> EN_NAMED
    FILTER_BAR --> EN_CHANGING
```

Sources: [pv/popups/channels.hpp:64-121](), [pv/popups/channels.cpp:58-168]()

### Channel Organization

The popup organizes channels by their hardware-defined groups:

```mermaid
graph LR
    SESSION["Session"]
    DEVICE["sigrok::Device"]
    
    subgraph "Channel Collection"
        SIGS["signalbases_"]
        CH_GRP["channel_groups()"]
    end
    
    subgraph "Grouped Channels"
        GRP1_SIGS["Group 1 Signals"]
        GRP2_SIGS["Group 2 Signals"]
    end
    
    subgraph "Ungrouped Channels"
        GLOBAL_LOGIC["Global Logic Signals"]
        GLOBAL_ANALOG["Global Analog Signals"]
    end
    
    POPUP["Channels Popup"]
    
    SESSION --> SIGS
    SESSION --> DEVICE
    DEVICE --> CH_GRP
    
    POPUP --> SIGS
    POPUP --> CH_GRP
    
    POPUP -->|"populate_group(group, sigs)"| GRP1_SIGS
    POPUP -->|"populate_group(group, sigs)"| GRP2_SIGS
    POPUP -->|"populate_group(nullptr, sigs)"| GLOBAL_LOGIC
    POPUP -->|"populate_group(nullptr, sigs)"| GLOBAL_ANALOG
```

Sources: [pv/popups/channels.cpp:80-126]()

### Data Structures

**`check_box_signal_map_`** [pv/popups/channels.hpp:110]()
- Maps `QCheckBox*` to `shared_ptr<SignalBase>`
- Used to look up which signal a checkbox controls
- Updated in `populate_group()` for each channel

**`group_bindings_`** [pv/popups/channels.hpp:109]()
- Vector of `shared_ptr<binding::Device>` objects
- Each binding provides property widgets for a channel group
- Allows configuring group-level device options

**`check_box_mapper_`** [pv/popups/channels.hpp:120]()
- `QSignalMapper` that maps checkbox signals to slots
- Handles checkbox state changes via `on_channel_checked()`

Sources: [pv/popups/channels.hpp:109-120]()

### Filter Operations

The popup provides multiple filtering operations for bulk enable/disable:

```mermaid
graph TB
    POPUP["Channels Popup"]
    
    subgraph "Filter Functions"
        SET_ALL["set_all_channels(bool)"]
        EN_COND["enable_channels_conditionally(cond_func)"]
        DIS_COND["disable_channels_conditionally(cond_func)"]
    end
    
    subgraph "Condition Predicates"
        IS_LOGIC["type == LogicChannel"]
        IS_ANALOG["type == AnalogChannel"]
        IS_NAMED["name != internal_name"]
        HAS_EDGES["segment->get_subsampled_edges() > 2"]
    end
    
    subgraph "Slot Methods"
        EN_ALL["enable_all_channels()"]
        EN_LOGIC["enable_all_logic_channels()"]
        EN_ANALOG["enable_all_analog_channels()"]
        EN_NAMED["enable_all_named_channels()"]
        EN_CHANGING["enable_all_changing_channels()"]
        DIS_NON_CHANGING["disable_all_non_changing_channels()"]
    end
    
    POPUP --> SET_ALL
    POPUP --> EN_COND
    POPUP --> DIS_COND
    
    EN_ALL --> SET_ALL
    EN_LOGIC --> EN_COND
    EN_ANALOG --> EN_COND
    EN_NAMED --> EN_COND
    EN_CHANGING --> EN_COND
    DIS_NON_CHANGING --> DIS_COND
    
    EN_COND --> IS_LOGIC
    EN_COND --> IS_ANALOG
    EN_COND --> IS_NAMED
    EN_COND --> HAS_EDGES
```

Sources: [pv/popups/channels.cpp:170-222](), [pv/popups/channels.cpp:385-495]()

### Changing Channels Detection

The "changing channels" filter performs edge detection to determine if a logic channel has activity:

**`enable_all_changing_channels()`** [pv/popups/channels.cpp:431-461]()
- For each logic channel, examines all segments
- Calls `segment->get_subsampled_edges()` with full sample range
- Uses `LogicSegment::MipMapScaleFactor` for efficient subsampling
- Enables channel if any segment has more than 2 edges
- Non-logic channels are always considered "changing"

**`disable_all_non_changing_channels()`** [pv/popups/channels.cpp:464-494]()
- Inverse operation: disables channels with no edge activity
- Always disables channels without sample data

Sources: [pv/popups/channels.cpp:431-494]()

### Update on Show

**`showEvent(QShowEvent* event)`** [pv/popups/channels.cpp:330-360]()
- Called when popup becomes visible
- Updates group labels from current channel group names
- Refreshes checkbox states from `SignalBase::enabled()`
- Updates checkbox text from `SignalBase::display_name()`
- Sets `updating_channels_` flag to prevent signal recursion

Sources: [pv/popups/channels.cpp:330-360]()

## DeviceOptions Popup

The `DeviceOptions` popup provides a simple interface for configuring device-specific hardware options. It uses the property binding system to automatically generate a form from device capabilities.

### Structure

```mermaid
graph TB
    POPUP["DeviceOptions<br/>(Popup)"]
    LAYOUT["layout_<br/>(QVBoxLayout)"]
    BINDING["binding_<br/>(binding::Device)"]
    DEVICE["device_<br/>(shared_ptr<sigrok::Device>)"]
    
    FORM["Property Form<br/>(QWidget)"]
    FORM_LAYOUT["QFormLayout"]
    
    subgraph "Property Widgets"
        PROP1["Property 1<br/>(e.g. Sample Limit)"]
        PROP2["Property 2<br/>(e.g. Trigger Slope)"]
        PROP3["Property 3<br/>(e.g. Voltage Range)"]
    end
    
    POPUP --> LAYOUT
    POPUP --> BINDING
    POPUP --> DEVICE
    
    LAYOUT --> FORM
    FORM --> FORM_LAYOUT
    
    BINDING -->|"get_property_form()"| FORM
    BINDING --> DEVICE
    
    FORM_LAYOUT --> PROP1
    FORM_LAYOUT --> PROP2
    FORM_LAYOUT --> PROP3
```

Sources: [pv/popups/deviceoptions.hpp:38-55](), [pv/popups/deviceoptions.cpp:36-45]()

### Construction and Display

**Constructor** [pv/popups/deviceoptions.cpp:36-45]()
- Takes `shared_ptr<sigrok::Device>` and parent widget
- Creates `binding::Device` object with the device
- Calls `binding_.get_property_form(this, true)` to generate widget
- Adds the form to the popup's vertical layout

**`show()`** [pv/popups/deviceoptions.cpp:52-59]()
- Overrides `Popup::show()` to update values before displaying
- Calls `binding_.update_property_widgets()` to refresh current device settings
- Then calls base class `Popup::show()`

Sources: [pv/popups/deviceoptions.cpp:36-59]()

### Integration with MainBar

The DeviceOptions popup is created and shown from MainBar:

```mermaid
sequenceDiagram
    participant MB as MainBar
    participant DO as DeviceOptions
    participant BD as binding::Device
    participant DEV as sigrok::Device
    
    MB->>DO: new DeviceOptions(device, parent)
    DO->>BD: new binding::Device(device)
    BD->>DEV: config_keys(), config_list()
    BD-->>DO: binding created
    DO->>BD: get_property_form(this, true)
    BD-->>DO: QWidget with properties
    DO-->>MB: popup created
    
    MB->>DO: show()
    DO->>BD: update_property_widgets()
    BD->>DEV: config_get() for each property
    BD-->>DO: widgets updated
    DO->>DO: Popup::show()
```

Sources: [pv/popups/deviceoptions.cpp:36-59]()

## Property Binding System

The popup components rely on a generic property binding system defined in `pv::binding::Binding` to automatically generate configuration forms.

### Binding Architecture

```mermaid
graph TB
    subgraph "Binding Base Class"
        BINDING["Binding<br/>(QObject)"]
        PROPS["properties_<br/>(vector<shared_ptr<Property>>)"]
        HELP["help_labels_<br/>(map<QWidget*, QLabel*>)"]
    end
    
    subgraph "Specialized Bindings"
        DEV_BIND["binding::Device"]
        DEC_BIND["binding::Decoder"]
        OUT_BIND["binding::OutputOptions"]
        INP_BIND["binding::InputOptions"]
    end
    
    subgraph "Property Types"
        BOOL_PROP["prop::Bool"]
        DOUBLE_PROP["prop::Double"]
        ENUM_PROP["prop::Enum"]
        INT_PROP["prop::Int"]
        STRING_PROP["prop::String"]
    end
    
    subgraph "Form Generation"
        ADD_FORM["add_properties_to_form(QFormLayout*)"]
        GET_FORM["get_property_form(QWidget*)"]
        UPDATE["update_property_widgets()"]
        COMMIT["commit()"]
    end
    
    BINDING --> PROPS
    BINDING --> HELP
    BINDING --> ADD_FORM
    BINDING --> GET_FORM
    BINDING --> UPDATE
    BINDING --> COMMIT
    
    BINDING <|-- DEV_BIND
    BINDING <|-- DEC_BIND
    BINDING <|-- OUT_BIND
    BINDING <|-- INP_BIND
    
    PROPS --> BOOL_PROP
    PROPS --> DOUBLE_PROP
    PROPS --> ENUM_PROP
    PROPS --> INT_PROP
    PROPS --> STRING_PROP
```

Sources: [pv/binding/binding.hpp:52-75](), [pv/binding/binding.cpp:39-117]()

### Form Generation Methods

**`add_properties_to_form(QFormLayout* layout, bool auto_commit)`** [pv/binding/binding.cpp:52-100]()
- Iterates through all properties in `properties_` vector
- For each property:
  - Creates a help button with icon if property has a description
  - Calls `property->get_widget(parent, auto_commit)` to create input widget
  - Adds widget to form layout
  - If property description exists, adds collapsible help label
- Populates `help_labels_` map for help button toggling

**`get_property_form(QWidget* parent, bool auto_commit)`** [pv/binding/binding.cpp:102-109]()
- Creates a new QWidget with QFormLayout
- Calls `add_properties_to_form(layout, auto_commit)`
- Returns the configured form widget

**`update_property_widgets()`** [pv/binding/binding.cpp:111-117]()
- Calls `property->update_widget()` on each property
- Refreshes widget values from underlying backend (e.g., device config)

**`commit()`** [pv/binding/binding.cpp:44-50]()
- Calls `property->commit()` on each property
- Writes widget values back to underlying backend

Sources: [pv/binding/binding.cpp:44-117]()

### Help Button System

Properties can include help text that appears when clicking a help icon:

```mermaid
graph LR
    PROP["Property<br/>with desc()"]
    HELP_BTN["QPushButton<br/>(help icon)"]
    HELP_LBL["QLabel<br/>(description text)"]
    
    PROP -->|"has desc()"| HELP_BTN
    HELP_BTN -->|"clicked()"| SLOT["on_help_clicked()"]
    SLOT -->|"toggle visibility"| HELP_LBL
    
    HELP_BTN -.->|"stored in<br/>help_labels_"| HELP_LBL
```

**`on_help_clicked()`** [pv/binding/binding.cpp:134-141]()
- Slot connected to help button clicks
- Looks up corresponding label in `help_labels_` map
- Toggles label visibility with `setVisible(!isVisible())`

Sources: [pv/binding/binding.cpp:52-100](), [pv/binding/binding.cpp:134-141]()

### Auto-Commit Mode

When `auto_commit` is true, property widgets immediately apply changes:
- Widget value changes trigger `property->commit()`
- Used in popups where changes should apply immediately
- When false, changes require explicit commit (e.g., OK button in dialog)

Sources: [pv/binding/binding.cpp:52](), [pv/binding/binding.cpp:102]()

## Usage from MainBar

The MainBar toolbar creates and displays these dialogs and popups in response to user actions:

| UI Element | Action | Component Created |
|------------|--------|-------------------|
| "Connect to Device" button | Clicked | `Connect` dialog via MainWindow |
| Channel list button | Clicked | `Channels` popup |
| Device options button | Clicked | `DeviceOptions` popup |

### Interaction Flow

```mermaid
sequenceDiagram
    participant User
    participant MainBar
    participant Connect
    participant Channels
    participant DeviceOptions
    participant Session
    
    User->>MainBar: Click "Connect"
    MainBar->>Connect: new Connect(parent, device_manager)
    Connect-->>User: Show dialog
    User->>Connect: Select device, click OK
    Connect->>MainBar: exec() returns
    MainBar->>Connect: get_selected_device()
    Connect-->>MainBar: HardwareDevice
    MainBar->>Session: set_device(device)
    
    User->>MainBar: Click "Channels"
    MainBar->>Channels: new Channels(session, parent)
    Channels->>Session: Get signalbases
    Channels-->>User: Show popup
    User->>Channels: Toggle checkboxes
    Channels->>Session: SignalBase::set_enabled()
    
    User->>MainBar: Click "Device Options"
    MainBar->>DeviceOptions: new DeviceOptions(device, parent)
    DeviceOptions-->>User: Show popup
    User->>DeviceOptions: Modify properties
    DeviceOptions->>Session: Device::config_set()
```

Sources: [pv/popups/channels.cpp:58](), [pv/popups/deviceoptions.cpp:36](), [pv/dialogs/connect.cpp:50]()

## Summary Table

| Component | Base Class | Modal | Purpose | Data Source |
|-----------|-----------|-------|---------|-------------|
| Connect | QDialog | Yes | Device discovery and connection | DeviceManager |
| Channels | Popup | No | Enable/disable channels, configure groups | Session signalbases |
| DeviceOptions | Popup | No | Configure device settings | sigrok::Device config |
| Binding | QObject | N/A | Generate property forms | Device/Decoder properties |

Sources: [pv/dialogs/connect.hpp:58](), [pv/popups/channels.hpp:64](), [pv/popups/deviceoptions.hpp:38](), [pv/binding/binding.hpp:52]()

---

# Page: Property Binding System

# Property Binding System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pv/binding/binding.cpp](pv/binding/binding.cpp)
- [pv/binding/binding.hpp](pv/binding/binding.hpp)
- [pv/binding/decoder.cpp](pv/binding/decoder.cpp)
- [pv/binding/decoder.hpp](pv/binding/decoder.hpp)
- [pv/binding/device.cpp](pv/binding/device.cpp)
- [pv/binding/device.hpp](pv/binding/device.hpp)
- [pv/binding/inputoutput.cpp](pv/binding/inputoutput.cpp)
- [pv/binding/inputoutput.hpp](pv/binding/inputoutput.hpp)
- [pv/popups/channels.cpp](pv/popups/channels.cpp)
- [pv/popups/channels.hpp](pv/popups/channels.hpp)
- [pv/popups/deviceoptions.hpp](pv/popups/deviceoptions.hpp)
- [test/data/analogsegment.cpp](test/data/analogsegment.cpp)
- [test/data/logicsegment.cpp](test/data/logicsegment.cpp)

</details>



The Property Binding System provides a generic mechanism for mapping configuration options to Qt UI widgets. It creates interactive forms where users can view and modify settings for devices, decoders, and input/output formats. The system abstracts the details of data type handling, widget creation, and value synchronization, presenting a uniform interface for all configuration dialogs in PulseView.

For information about the actual property widgets themselves, see [User Interface Components](#8). For device-specific configuration, see [Device Management](#4.2). For decoder configuration, see [Decoder Management](#6.2).

## System Overview

The binding system consists of a base `Binding` class and specialized subclasses for different configuration sources. Each binding creates a collection of `Property` objects that represent individual configurable options, automatically selecting appropriate widget types based on data types.

```mermaid
graph TD
    subgraph "Property Types"
        PropBase["prop::Property<br/>(abstract base)"]
        PropBool["prop::Bool"]
        PropInt["prop::Int"]
        PropDouble["prop::Double"]
        PropEnum["prop::Enum"]
        PropString["prop::String"]
    end
    
    subgraph "Binding Classes"
        BindBase["binding::Binding<br/>(base class)"]
        BindDevice["binding::Device"]
        BindDecoder["binding::Decoder"]
        BindIO["binding::InputOutput"]
    end
    
    subgraph "Configuration Sources"
        SigrokConfig["sigrok::Configurable<br/>(device/channel group)"]
        DecoderOpts["srd_decoder_option<br/>(libsigrokdecode)"]
        IOOpts["sigrok::Option<br/>(input/output formats)"]
    end
    
    subgraph "UI Integration"
        QForm["QFormLayout"]
        QWidget["QWidget with form"]
        Channels["popups::Channels"]
        DevOpts["popups::DeviceOptions"]
    end
    
    PropBase --> PropBool
    PropBase --> PropInt
    PropBase --> PropDouble
    PropBase --> PropEnum
    PropBase --> PropString
    
    BindBase --> BindDevice
    BindBase --> BindDecoder
    BindBase --> BindIO
    
    BindDevice --> PropBool
    BindDevice --> PropInt
    BindDevice --> PropEnum
    
    BindDecoder --> PropDouble
    BindDecoder --> PropInt
    BindDecoder --> PropEnum
    BindDecoder --> PropString
    
    BindIO --> PropBool
    BindIO --> PropDouble
    BindIO --> PropInt
    BindIO --> PropEnum
    BindIO --> PropString
    
    SigrokConfig --> BindDevice
    DecoderOpts --> BindDecoder
    IOOpts --> BindIO
    
    BindBase --> QForm
    BindBase --> QWidget
    BindDevice --> Channels
    BindDevice --> DevOpts
```

**Sources:** [pv/binding/binding.hpp:20-81](), [pv/binding/device.hpp:20-82](), [pv/binding/decoder.hpp:20-66](), [pv/binding/inputoutput.hpp:20-85]()

## Base Binding Class

The `Binding` class serves as the abstract base for all binding implementations. It maintains a vector of `Property` objects and provides methods for UI generation and value synchronization.

### Core Data Members

| Member | Type | Purpose |
|--------|------|---------|
| `properties_` | `vector<shared_ptr<prop::Property>>` | Collection of all properties in this binding |
| `help_labels_` | `map<QWidget*, QLabel*>` | Maps help buttons to their description labels |

**Sources:** [pv/binding/binding.hpp:73-74]()

### Key Methods

The base class provides several methods for working with properties and generating UI:

```mermaid
graph LR
    subgraph "Binding Methods"
        Properties["properties()<br/>returns vector<Property>"]
        Commit["commit()<br/>writes all values"]
        AddToForm["add_properties_to_form()<br/>QFormLayout"]
        GetForm["get_property_form()<br/>returns QWidget"]
        Update["update_property_widgets()<br/>refreshes UI"]
    end
    
    subgraph "Property Lifecycle"
        Create["Property Creation<br/>(subclass responsibility)"]
        Display["Widget Display<br/>(Binding handles)"]
        UserEdit["User Edits Value"]
        Commit2["Commit to Backend"]
    end
    
    Create --> Properties
    Properties --> AddToForm
    AddToForm --> Display
    Display --> UserEdit
    UserEdit --> Commit
    Commit --> Commit2
    Update --> Display
```

**Sources:** [pv/binding/binding.hpp:57-65](), [pv/binding/binding.cpp:39-117]()

#### properties()

Returns the vector of all `Property` objects in this binding. Used by UI code to iterate through available configuration options.

[pv/binding/binding.cpp:39-42]()

#### commit()

Iterates through all properties and calls `commit()` on each, writing modified values back to the configuration source. This is typically called when a user clicks "OK" or "Apply".

[pv/binding/binding.cpp:44-50]()

#### add_properties_to_form()

Adds all properties as rows in a `QFormLayout`. Each property gets a label (from `Property::name()`) and a widget (from `Property::get_widget()`). If the property has a description, a help button is added that toggles visibility of a description label.

[pv/binding/binding.cpp:52-100]()

#### get_property_form()

Creates a new `QWidget` with a `QFormLayout` containing all properties. This is a convenience method that combines widget creation with `add_properties_to_form()`.

[pv/binding/binding.cpp:102-109]()

#### update_property_widgets()

Calls `update_widget()` on all properties, refreshing their displayed values from the configuration source. Used when the backend state changes externally.

[pv/binding/binding.cpp:111-117]()

## Property Getter and Setter Pattern

All property bindings use lambda functions to create getter and setter callbacks. This pattern decouples the property widgets from the underlying data storage.

```mermaid
graph TD
    subgraph "Property Creation Pattern"
        CreateProp["Create Property Object"]
        GetterLambda["Getter Lambda<br/>[&, key]() { return get_value(key); }"]
        SetterLambda["Setter Lambda<br/>[&, key](value) { set_value(key, value); }"]
        PropInstance["Property Instance<br/>(Bool/Int/Enum/etc)"]
    end
    
    subgraph "Runtime Behavior"
        Widget["Qt Widget<br/>(QCheckBox/QSpinBox/QComboBox)"]
        GetCall["Widget needs value"]
        SetCall["User changes value"]
        Backend["Configuration Backend<br/>(device/decoder/options map)"]
    end
    
    CreateProp --> GetterLambda
    CreateProp --> SetterLambda
    GetterLambda --> PropInstance
    SetterLambda --> PropInstance
    
    PropInstance --> Widget
    Widget --> GetCall
    GetCall --> GetterLambda
    GetterLambda --> Backend
    
    Widget --> SetCall
    SetCall --> SetterLambda
    SetterLambda --> Backend
```

**Sources:** [pv/binding/device.cpp:87-92](), [pv/binding/decoder.cpp:65-68](), [pv/binding/inputoutput.cpp:74-77]()

The getter returns a `Glib::VariantBase` containing the current value, while the setter accepts a `Glib::VariantBase` with the new value. This design allows the property system to work with multiple backend types (sigrok devices, decoders, I/O options) through a common interface.

## Device Binding

The `Device` binding connects sigrok device configuration keys to UI widgets. It queries the device's `Configurable` interface for available options and creates appropriate properties.

### Class Structure

```mermaid
classDiagram
    class Device {
        -shared_ptr~Configurable~ configurable_
        +Device(configurable)
        +signal config_changed()
        -bind_bool(name, desc, getter, setter)
        -bind_enum(name, desc, key, caps, getter, setter, printer)
        -bind_int(name, desc, suffix, range, getter, setter, special_text)
        -print_timebase(gvar) QString
        -print_vdiv(gvar) QString
        -print_voltage_threshold(gvar) QString
        -print_probe_factor(gvar) QString
        -print_averages(gvar) QString
    }
    
    class Binding {
        #vector properties_
        +properties()
        +commit()
        +add_properties_to_form()
    }
    
    class Configurable {
        <<sigrok>>
        +config_keys()
        +config_capabilities(key)
        +config_get(key)
        +config_set(key, value)
        +config_list(key)
    }
    
    Device --|> Binding
    Device --> Configurable : uses
```

**Sources:** [pv/binding/device.hpp:45-76](), [pv/binding/device.cpp:54-241]()

### Construction and Property Discovery

The `Device` constructor iterates through all configuration keys exposed by the `Configurable` object, filtering for keys that support both GET and SET capabilities:

[pv/binding/device.cpp:54-160]()

Key steps:
1. Get all config keys from the device
2. For each key, check capabilities (GET and SET required)
3. Skip read-only keys like `SR_CONF_CONTINUOUS`, `SR_CONF_NUM_LOGIC_CHANNELS`, etc.
4. Create getter/setter lambdas that capture the key
5. Based on key ID, call appropriate `bind_*` method

### Special Configuration Key Handling

The binding handles different configuration keys differently based on their semantics:

| Config Key | Widget Type | Special Handling |
|------------|-------------|------------------|
| `SR_CONF_SAMPLERATE` | (not bound) | Shown in MainBar instead |
| `SR_CONF_CAPTURE_RATIO` | Int | Range 0-100%, suffix "%" |
| `SR_CONF_LIMIT_FRAMES` | Int | Range 0-1000000, "No Limit" for 0 |
| `SR_CONF_PATTERN_MODE` | Enum | Lists available patterns |
| `SR_CONF_TRIGGER_SOURCE` | Enum | Lists trigger sources |
| `SR_CONF_COUPLING` | Enum | AC/DC coupling options |
| `SR_CONF_TIMEBASE` | Enum | Custom printer for period strings |
| `SR_CONF_VDIV` | Enum | Custom printer for voltage strings |
| `SR_CONF_VOLTAGE_THRESHOLD` | Enum | Custom printer for threshold pairs |
| `SR_CONF_PROBE_FACTOR` | Enum or Int | Factor multipliers (1x, 10x, etc.) |
| `SR_CONF_FILTER` | Bool | Enable/disable filter |
| `SR_CONF_RLE` | Bool | Run-length encoding |
| `SR_CONF_AVERAGING` | Bool | Signal averaging |

**Sources:** [pv/binding/device.cpp:94-159]()

### Custom Printers for Special Types

Some configuration values require custom formatting for display. The binding provides static printer functions:

**print_timebase()** - Formats timebase tuples (period, divisor) as human-readable period strings (e.g., "1 ms/div"):
[pv/binding/device.cpp:207-212]()

**print_vdiv()** - Formats voltage division tuples as voltage strings (e.g., "500 mV/div"):
[pv/binding/device.cpp:214-219]()

**print_voltage_threshold()** - Formats threshold pairs as ranges (e.g., "L<1.2V H>3.3V"):
[pv/binding/device.cpp:221-226]()

**print_probe_factor()** - Formats probe multiplication factors (e.g., "10x"):
[pv/binding/device.cpp:228-233]()

### Usage in Channel Groups

The `Channels` popup uses `Device` bindings to display configuration options for channel groups:

[pv/popups/channels.cpp:224-328]()

When a device has channel groups (e.g., separate settings for different oscilloscope channels), the popup creates one `Device` binding per group. The binding automatically queries available options and adds them to the form layout below the channel enable/disable checkboxes.

**Sources:** [pv/popups/channels.hpp:109](), [pv/popups/channels.cpp:232-234]()

## Decoder Binding

The `Decoder` binding connects libsigrokdecode decoder options to UI widgets, allowing users to configure protocol decoder parameters.

### Class Structure

```mermaid
classDiagram
    class Decoder {
        -shared_ptr~DecodeSignal~ decode_signal_
        -shared_ptr~decode::Decoder~ decoder_
        +Decoder(decode_signal, decoder)
        -bind_enum(name, desc, option, getter, setter) Property
        -getter(id) VariantBase
        -setter(id, value)
    }
    
    class DecodeSignal {
        +begin_decode()
    }
    
    class decode_Decoder {
        +get_srd_decoder() srd_decoder*
        +options() map~string,GVariant*~
        +set_option(id, value)
    }
    
    class srd_decoder {
        <<libsigrokdecode>>
        +options GSList*
    }
    
    class srd_decoder_option {
        <<libsigrokdecode>>
        +id char*
        +desc char*
        +def GVariant*
        +values GSList*
    }
    
    Decoder --> DecodeSignal : triggers
    Decoder --> decode_Decoder : configures
    decode_Decoder --> srd_decoder : wraps
    srd_decoder --> srd_decoder_option : contains
```

**Sources:** [pv/binding/decoder.hpp:42-60](), [pv/binding/decoder.cpp:49-142]()

### Construction and Option Discovery

The decoder binding iterates through the decoder's option list from libsigrokdecode:

[pv/binding/decoder.cpp:49-88]()

Process:
1. Get the `srd_decoder` structure from the decoder wrapper
2. Iterate through the `options` GSList
3. For each option, create appropriate property based on type:
   - If `values` list exists → Enum property
   - If type is "d" (double) → Double property with 2 decimal places
   - If type is "x" (int64) → Int property
   - If type is "s" (string) → String property
4. Create getter/setter lambdas that call `getter()` and `setter()` methods

### Getter and Setter Implementation

**getter()** - Retrieves option value, checking the decoder's option map first, falling back to default:
[pv/binding/decoder.cpp:104-130]()

**setter()** - Writes new value to decoder and triggers re-decode:
[pv/binding/decoder.cpp:132-139]()

The setter is critical because it immediately calls `decode_signal_->begin_decode()`, ensuring that any configuration change triggers protocol re-analysis.

### Enum Binding for Decoder Options

When a decoder option has a list of valid values (like baud rates for UART), an enum property is created:

[pv/binding/decoder.cpp:90-102]()

The method iterates through the option's `values` GSList, creating display strings using `print_gvariant()` for each possible value.

**Sources:** [pv/binding/decoder.cpp:49-142]()

## Input/Output Binding

The `InputOutput` binding handles configuration for file import and export formats. It creates properties for sigrok input and output module options.

### Class Structure

```mermaid
classDiagram
    class InputOutput {
        -map~string,VariantBase~ options_
        +InputOutput(options_map)
        +options() map~string,VariantBase~
        -bind_enum(name, desc, values, getter, setter) Property
    }
    
    class Option {
        <<sigrok>>
        +id() string
        +name() string
        +description() string
        +default_value() VariantBase
        +values() vector~VariantBase~
    }
    
    InputOutput --> Option : processes
```

**Sources:** [pv/binding/inputoutput.hpp:43-79](), [pv/binding/inputoutput.cpp:59-116]()

### Construction and Type Detection

The constructor receives a map of `sigrok::Option` objects and creates properties based on their types:

[pv/binding/inputoutput.cpp:59-101]()

Type detection logic:
1. Check if option has a `values()` list → Enum property
2. Check default value type:
   - "b" (boolean) → Bool property
   - "d" (double) → Double property with 2 decimals
   - "i", "t", "u" (various integer types) → Int property
   - "s" (string) → String property

The getter and setter lambdas access the internal `options_` map, which stores the current configuration state.

### Options Map

The `options_` member stores the current values of all options. This map is:
- Initialized with default values from each `Option` object
- Updated by property setters when user changes values
- Returned by `options()` method for use by I/O modules

[pv/binding/inputoutput.cpp:72](), [pv/binding/inputoutput.cpp:103-106]()

**Sources:** [pv/binding/inputoutput.cpp:59-119]()

## Data Flow and Widget Integration

The following diagram shows the complete data flow from configuration source to UI widget and back:

```mermaid
sequenceDiagram
    participant User
    participant Widget as Qt Widget
    participant Prop as Property Object
    participant Binding as Binding Class
    participant Backend as Config Backend
    
    Note over Binding,Backend: Construction Phase
    Backend->>Binding: Enumerate options
    Binding->>Binding: Create getter/setter lambdas
    Binding->>Prop: Create Property with callbacks
    
    Note over User,Widget: Display Phase
    Binding->>Widget: get_widget() / add_to_form()
    Widget->>Prop: Request initial value
    Prop->>Backend: Call getter lambda
    Backend->>Prop: Return VariantBase
    Prop->>Widget: Display value
    Widget->>User: Show UI
    
    Note over User,Backend: Modification Phase
    User->>Widget: Change value
    Widget->>Prop: Value changed signal
    Prop->>Backend: Call setter lambda
    Backend->>Backend: Update configuration
    alt Device Binding
        Backend->>Binding: Emit config_changed()
    else Decoder Binding
        Backend->>Backend: begin_decode()
    end
    
    Note over User,Backend: Commit Phase (optional)
    User->>Binding: Click Apply/OK
    Binding->>Prop: commit()
    Prop->>Backend: Write final value
```

**Sources:** [pv/binding/binding.cpp:52-100](), [pv/binding/device.cpp:87-92](), [pv/binding/decoder.cpp:65-68](), [pv/binding/inputoutput.cpp:74-77]()

### Auto-Commit vs Manual Commit

The `add_properties_to_form()` method accepts an `auto_commit` parameter:

- **auto_commit = false**: Properties only update the backend when `commit()` is explicitly called. Used for dialogs with OK/Cancel buttons.
- **auto_commit = true**: Properties immediately write values to the backend on every change. Used for popups without explicit commit actions.

[pv/binding/binding.cpp:52](), [pv/binding/binding.cpp:61]()

## Usage Examples in PulseView

### Channels Popup - Device Configuration

The `Channels` popup creates a `Device` binding for each channel group:

```mermaid
graph LR
    subgraph "Channels Popup Flow"
        CP["popups::Channels"]
        PG["populate_group()"]
        DB["binding::Device"]
        ATF["add_properties_to_form()"]
        Layout["QFormLayout"]
        
        CP --> PG
        PG --> DB
        DB --> ATF
        ATF --> Layout
    end
```

[pv/popups/channels.cpp:224-328]()

Key points:
- Only creates binding if the group is not null (global options shown elsewhere)
- Uses `auto_commit = true` for immediate effect
- Properties appear below channel checkboxes in the form

### Device Options Popup

The `DeviceOptions` popup displays global device settings:

[pv/popups/deviceoptions.hpp:38-55]()

The binding is stored as a member variable and its form is added to the popup's layout. The `show()` method updates property widgets before display to reflect current values.

### Decoder Configuration

When a decoder is added to a `DecodeSignal`, the binding system creates a configuration form. The decoder options appear in the decoder's configuration UI, allowing users to set parameters like:
- UART baud rate
- SPI clock polarity
- I2C address format
- Protocol-specific options

Any change to an option immediately triggers `begin_decode()` to re-analyze the captured data with new settings.

**Sources:** [pv/binding/decoder.cpp:132-139]()

## Helper Utilities

### print_gvariant()

Static utility method to convert `Glib::VariantBase` to human-readable `QString`:

[pv/binding/binding.cpp:119-132]()

Handles:
- Null variants → "(null)"
- String variants → Extract string value
- Other types → Use GLib's print() method

Used extensively for enum display values and debugging.

### Help Button System

When a property has a non-empty description, the binding adds a help button with a help icon. Clicking the button toggles visibility of a description label:

[pv/binding/binding.cpp:67-87]()

The help labels are stored in `help_labels_` map for later reference by the `on_help_clicked()` slot:

[pv/binding/binding.cpp:134-141]()

**Sources:** [pv/binding/binding.cpp:52-100](), [pv/binding/binding.cpp:134-141]()

---

# Page: Utilities and Supporting Systems

# Utilities and Supporting Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README](README)
- [icons/edit-paste.svg](icons/edit-paste.svg)
- [icons/information.svg](icons/information.svg)
- [pulseview.qrc](pulseview.qrc)
- [pv/util.cpp](pv/util.cpp)
- [pv/util.hpp](pv/util.hpp)
- [pv/widgets/timestampspinbox.cpp](pv/widgets/timestampspinbox.cpp)
- [test/util.cpp](test/util.cpp)
- [test/view/ruler.cpp](test/view/ruler.cpp)

</details>



This document covers the utility functions, data types, and supporting infrastructure that underpin PulseView's functionality. This includes the high-precision timestamp system, formatting utilities, and the Qt resource system for embedded assets. For application-level configuration, see [Settings System](#4.3). For data storage structures, see [Data Storage and Segments](#5.2).

## High-Precision Timestamp System

### The Timestamp Type

PulseView uses a specialized high-precision timestamp type defined in [pv/util.hpp:64-67]():

```cpp
typedef boost::multiprecision::number<
    boost::multiprecision::cpp_dec_float<24>,
    boost::multiprecision::et_off> Timestamp;
```

This `Timestamp` type provides **yoctosecond resolution** (10^-24 seconds), which is necessary for:
- Logic analyzers sampling at GHz+ rates
- Accurate protocol decoder timing analysis
- Zooming to nanosecond and sub-nanosecond scales
- Precise cursor measurements and time calculations

The type is registered as a Qt metatype [pv/util.hpp:162]() to enable its use in signal/slot connections throughout the application.

Sources: [pv/util.hpp:64-67](), [pv/util.hpp:162]()

### SI Prefix System

#### Prefix Enumeration

The `SIPrefix` enum [pv/util.hpp:50-59]() represents metric prefixes from yocto (10^-24) to yotta (10^24):

| Enum Value | Symbol | Exponent | Use Case |
|------------|--------|----------|----------|
| `yocto` | y | -24 | Theoretical minimum |
| `zepto` | z | -21 | |
| `atto` | a | -18 | |
| `femto` | f | -15 | Ultra-fast signals |
| `pico` | p | -12 | Picosecond timing |
| `nano` | n | -9 | Nanosecond timing |
| `micro` | μ | -6 | Microsecond timing |
| `milli` | m | -3 | Millisecond timing |
| `none` | (no prefix) | 0 | Base seconds |
| `kilo` | k | 3 | Kiloseconds |
| `mega` | M | 6 | Megaseconds |
| `giga` | G | 9 | Gigaseconds |
| `tera` | T | 12 | Teraseconds |
| `peta` | P | 15 | |
| `exa` | E | 18 | |
| `zetta` | Z | 21 | |
| `yotta` | Y | 24 | Theoretical maximum |
| `unspecified` | | -1 | Automatic selection |

The `exponent()` function [pv/util.cpp:68-71]() converts a prefix to its power-of-10 exponent:
```
exponent(SIPrefix::none) = 0
exponent(SIPrefix::milli) = -3
exponent(SIPrefix::kilo) = 3
```

Sources: [pv/util.hpp:50-59](), [pv/util.cpp:68-71]()

#### Automatic Prefix Selection

```mermaid
graph TD
    Input["Input Value<br/>(Timestamp or double)"]
    CheckZero{"Value == 0?"}
    ReturnNone["Return SIPrefix::none"]
    InitPrefix["Start at SIPrefix::yocto<br/>exponent = -24"]
    ScaleValue["scaled = abs(v) × 10^exp"]
    CheckRange{"scaled > 999<br/>AND<br/>prefix < yotta?"}
    NextPrefix["prefix++<br/>exponent -= 3"]
    ReturnPrefix["Return prefix"]
    
    Input --> CheckZero
    CheckZero -->|Yes| ReturnNone
    CheckZero -->|No| InitPrefix
    InitPrefix --> ScaleValue
    ScaleValue --> CheckRange
    CheckRange -->|Yes| NextPrefix
    NextPrefix --> ScaleValue
    CheckRange -->|No| ReturnPrefix
```

The `determine_value_prefix()` function [pv/util.cpp:113-130]() automatically selects the most appropriate SI prefix such that the displayed value is between 1 and 999. For example:
- 0.000234 → `nano` prefix → displays as "234 n"
- 1234000 → `mega` prefix → displays as "1 M"

Sources: [pv/util.cpp:113-130]()

### Time Formatting Functions

PulseView provides multiple formatting functions for different display contexts:

#### format_time_si()

Primary formatting function [pv/util.cpp:132-151]() with signature:
```cpp
QString format_time_si(const Timestamp& v,
    SIPrefix prefix = SIPrefix::unspecified,
    unsigned int precision = 0,
    QString unit = "s",
    bool sign = true);
```

**Parameters:**
- `v` - Value to format
- `prefix` - SI prefix to use, or `unspecified` for automatic selection
- `precision` - Number of decimal places
- `unit` - Unit string (default "s" for seconds)
- `sign` - Whether to show "+" for positive values

**Example outputs:**
```
format_time_si(Timestamp("0.001234")) → "+1 ms"
format_time_si(Timestamp("0.001234"), milli, 3) → "+1.234 ms"
format_time_si(Timestamp("1.5"), none, 2) → "+1.50 s"
format_time_si(Timestamp("-0.000005"), micro) → "-5 μs"
```

**Implementation details:**
1. Calls `determine_value_prefix()` if prefix is `unspecified`
2. Multiplies value by 10^(-exponent) to scale to the prefix
3. Uses `QTextStream` for formatting with special handling for the Boost multiprecision bug where precision=0 prints all digits [pv/util.cpp:79-111]()
4. Outputs the micro symbol as Unicode character 0x03BC (μ)

Sources: [pv/util.cpp:132-151](), [pv/util.cpp:79-111]()

#### format_time_si_adjusted()

Wrapper around `format_time_si()` [pv/util.cpp:180-192]() that adjusts precision based on the prefix. The `precision` parameter represents decimal places as if no prefix were used, and the function adjusts accordingly.

**Example:**
```cpp
// precision=6 means 6 decimals in base seconds
format_time_si_adjusted(Timestamp("1.5"), milli, 6)
// → "+1500.000 ms" (adjusted to 3 decimals for milli)
```

Sources: [pv/util.cpp:180-192]()

#### format_time_minutes()

Formats timestamps in human-readable `DD:HH:MM:SS.fraction` format [pv/util.cpp:200-258]():

```mermaid
graph LR
    Input["Timestamp t"]
    
    ExtractDays["days = floor(abs(t) / 86400)"]
    ExtractHours["hours = fmod(abs(t) / 3600, 24)"]
    ExtractMins["minutes = fmod(abs(t) / 60, 60)"]
    ExtractSecs["seconds = fmod(abs(t), 60)"]
    ExtractFrac["fraction = abs(t) - floor(abs(t))"]
    
    FormatDays["Format: days:"]
    FormatHours["Format: HH:"]
    FormatMins["Format: MM:"]
    FormatSecs["Format: SS"]
    FormatFrac["Format: .fff fff fff"]
    
    Concat["Concatenate<br/>with padding"]
    Output["Output string"]
    
    Input --> ExtractDays
    Input --> ExtractHours
    Input --> ExtractMins
    Input --> ExtractSecs
    Input --> ExtractFrac
    
    ExtractDays --> FormatDays
    ExtractHours --> FormatHours
    ExtractMins --> FormatMins
    ExtractSecs --> FormatSecs
    ExtractFrac --> FormatFrac
    
    FormatDays --> Concat
    FormatHours --> Concat
    FormatMins --> Concat
    FormatSecs --> Concat
    FormatFrac --> Concat
    Concat --> Output
```

**Example outputs:**
```
format_time_minutes(Timestamp("59")) → "+0:59"
format_time_minutes(Timestamp("3661")) → "+1:01:01"
format_time_minutes(Timestamp("10641906.007008009"), 9)
    → "+123:04:05:06.007 008 009"
```

**Features:**
- Omits days/hours if zero (but if days are shown, hours are too)
- Pads with zeros for consistent alignment
- Inserts spaces every 3 fractional digits for readability
- Supports configurable precision for fractional seconds

Sources: [pv/util.cpp:200-258]()

#### format_value_si()

Similar to `format_time_si()` but for non-time values [pv/util.cpp:153-178]():

```cpp
QString format_value_si(double v,
    SIPrefix prefix = SIPrefix::unspecified,
    unsigned precision = 0,
    QString unit = "",
    bool sign = true);
```

Used for voltage, current, or other measurements.

Sources: [pv/util.cpp:153-178]()

### Supporting Utilities

#### split_string()

Simple tokenization utility [pv/util.cpp:268-280]():

```cpp
vector<string> split_string(string text, string separator);
```

Splits a string at all occurrences of the separator and returns a vector of tokens.

#### text_width()

Qt version compatibility wrapper [pv/util.cpp:290-297]():

```cpp
std::streamsize text_width(const QFontMetrics &metric, const QString &string);
```

Returns pixel width of text in a given font. Uses:
- `QFontMetrics::horizontalAdvance()` on Qt 5.11+
- `QFontMetrics::width()` on older versions

Used throughout PulseView for calculating layout dimensions in custom-painted widgets.

Sources: [pv/util.cpp:268-297]()

### TimestampSpinBox Widget

The `TimestampSpinBox` class [pv/widgets/timestampspinbox.cpp]() provides a specialized spin box for editing `Timestamp` values:

```mermaid
graph TB
    Widget["TimestampSpinBox"]
    
    ValueMember["value_<br/>(Timestamp)"]
    PrecMember["precision_<br/>(unsigned)"]
    StepMember["stepsize_<br/>(Timestamp)"]
    
    UserInput["User types in text"]
    RegexParse["Parse with regex:<br/>[-+]?[0-9]+.?[0-9]*"]
    ValidInput{"Valid format?"}
    ConvertStr["Convert string to Timestamp"]
    UpdateValue["Update value_"]
    EmitSignal["Emit valueChanged()"]
    RevertDisplay["Revert to previous value"]
    UpdateDisplay["updateEdit():<br/>format_time_si(value_)"]
    
    StepButton["Step buttons clicked"]
    AddStep["value_ += stepsize_"]
    
    Widget --> ValueMember
    Widget --> PrecMember
    Widget --> StepMember
    
    UserInput --> RegexParse
    RegexParse --> ValidInput
    ValidInput -->|Yes| ConvertStr
    ValidInput -->|No| RevertDisplay
    ConvertStr --> UpdateValue
    UpdateValue --> EmitSignal
    EmitSignal --> UpdateDisplay
    RevertDisplay --> UpdateDisplay
    
    StepButton --> AddStep
    AddStep --> EmitSignal
```

**Key methods:**
- `setValue(const Timestamp& val)` - Sets the current value [pv/widgets/timestampspinbox.cpp:88-96]()
- `on_editingFinished()` - Parses user input using regex [pv/widgets/timestampspinbox.cpp:98-127]()
- `updateEdit()` - Formats value for display using `format_time_si()` [pv/widgets/timestampspinbox.cpp:129-138]()
- `stepBy(int steps)` - Implements increment/decrement [pv/widgets/timestampspinbox.cpp:43-46]()

**Regex validation pattern** [pv/widgets/timestampspinbox.cpp:100]():
```regex
\s*([-+]?)\s*([0-9]+\.?[0-9]*).*
```

This accepts formats like: `"1.234"`, `"+5.67"`, `"-0.89"`, `"42"`

Sources: [pv/widgets/timestampspinbox.cpp]()

## Qt Resource System

PulseView embeds all UI assets (icons, themes) directly into the executable using Qt's resource system, eliminating the need for separate file distribution.

### Resource File Organization

The main resource file [pulseview.qrc]() organizes resources into logical groups:

```mermaid
graph TD
    QRC["pulseview.qrc<br/>(Compiled into executable)"]
    
    IconsGroup["Icons Group<br/>prefix: /"]
    ThemesGroup["Themes Group<br/>prefix: /"]
    
    ActionIcons["Action Icons"]
    AppExit["application-exit.png"]
    DocNew["document-new.png"]
    DocOpen["document-open.png"]
    DocSave["document-save-as.png"]
    EditPaste["edit-paste.svg"]
    
    MediaIcons["Media Control Icons"]
    PlayStart["media-playback-start.png"]
    PlayPause["media-playback-pause.png"]
    
    CustomIcons["Custom Icons"]
    AddDecoder["add-decoder.svg"]
    AddMath["add-math-signal.svg"]
    Channels["channels.svg"]
    DecoderDel["decoder-delete.svg"]
    DecoderShow["decoder-shown.svg"]
    DecoderHide["decoder-hidden.svg"]
    
    StatusIcons["Status Icons"]
    StatusGreen["status-green.svg"]
    StatusRed["status-red.svg"]
    StatusGrey["status-grey.svg"]
    
    TriggerIcons["Trigger Icons"]
    TrigRise["trigger-rising.svg"]
    TrigFall["trigger-falling.svg"]
    TrigChange["trigger-change.svg"]
    TrigHigh["trigger-high.svg"]
    TrigLow["trigger-low.svg"]
    TrigNone["trigger-none.svg"]
    
    ViewIcons["View Icons"]
    ZoomIn["zoom-in.png"]
    ZoomOut["zoom-out.png"]
    ZoomFit["zoom-fit-best.png"]
    ShowCursors["show-cursors.svg"]
    DisplayMode["view-displaymode-*.svg"]
    
    QDarkTheme["QDarkStyleSheet"]
    QDarkQSS["themes/qdarkstyle/style.qss"]
    QDarkResources["rc/ (45+ images)"]
    
    DarkTheme["DarkStyle"]
    DarkQSS["themes/darkstyle/darkstyle.qss"]
    DarkResources["icon_* (20+ images)"]
    
    QRC --> IconsGroup
    QRC --> ThemesGroup
    
    IconsGroup --> ActionIcons
    IconsGroup --> MediaIcons
    IconsGroup --> CustomIcons
    IconsGroup --> StatusIcons
    IconsGroup --> TriggerIcons
    IconsGroup --> ViewIcons
    
    ActionIcons --> AppExit
    ActionIcons --> DocNew
    ActionIcons --> DocOpen
    ActionIcons --> DocSave
    ActionIcons --> EditPaste
    
    MediaIcons --> PlayStart
    MediaIcons --> PlayPause
    
    CustomIcons --> AddDecoder
    CustomIcons --> AddMath
    CustomIcons --> Channels
    CustomIcons --> DecoderDel
    CustomIcons --> DecoderShow
    CustomIcons --> DecoderHide
    
    StatusIcons --> StatusGreen
    StatusIcons --> StatusRed
    StatusIcons --> StatusGrey
    
    TriggerIcons --> TrigRise
    TriggerIcons --> TrigFall
    TriggerIcons --> TrigChange
    TriggerIcons --> TrigHigh
    TriggerIcons --> TrigLow
    TriggerIcons --> TrigNone
    
    ViewIcons --> ZoomIn
    ViewIcons --> ZoomOut
    ViewIcons --> ZoomFit
    ViewIcons --> ShowCursors
    ViewIcons --> DisplayMode
    
    ThemesGroup --> QDarkTheme
    ThemesGroup --> DarkTheme
    
    QDarkTheme --> QDarkQSS
    QDarkTheme --> QDarkResources
    
    DarkTheme --> DarkQSS
    DarkTheme --> DarkResources
```

Sources: [pulseview.qrc:1-121]()

### Icon Categories

#### Action Icons (Tango Library)

Icons from the Tango Desktop Project [README:50-66](), all in the Public Domain:

| Icon File | Purpose |
|-----------|---------|
| `application-exit.png` | Exit/Quit action |
| `document-new.png` | New session |
| `document-open.png` | Open file |
| `document-save-as.png` | Save as... |
| `edit-paste.svg` | Paste action |
| `help-browser.png` | Help documentation |
| `preferences-system.png` | Settings/Preferences |
| `window-new.png` | New window |
| `zoom-in.png`, `zoom-out.png`, `zoom-fit-best.png` | Zoom controls |

Sources: [pulseview.qrc:3-47](), [README:50-66]()

#### Custom Application Icons

PulseView-specific SVG icons [pulseview.qrc:3-47]():

| Icon | Purpose |
|------|---------|
| `add-decoder.svg` | Add protocol decoder button |
| `add-math-signal.svg` | Add math signal button |
| `channels.svg` | Channel configuration popup |
| `decoder-delete.svg` | Remove decoder |
| `decoder-shown.svg` | Decoder visible indicator |
| `decoder-hidden.svg` | Decoder hidden indicator |
| `math.svg` | Math signal indicator |
| `menu.svg` | Menu button |
| `search.svg` | Search/find function |
| `show-cursors.svg` | Toggle cursor display |

#### Status Indicators

Simple colored SVG indicators [pulseview.qrc:26-28]():

```mermaid
graph LR
    Status["Device/Acquisition Status"]
    Green["status-green.svg<br/>Connected/Running"]
    Red["status-red.svg<br/>Error/Disconnected"]
    Grey["status-grey.svg<br/>Inactive/Idle"]
    
    Status --> Green
    Status --> Red
    Status --> Grey
```

Sources: [pulseview.qrc:26-28]()

#### Trigger Icons

Visual indicators for trigger conditions [pulseview.qrc:30-40]():

| Icon | Trigger Type |
|------|--------------|
| `trigger-rising.svg` | Rising edge trigger |
| `trigger-falling.svg` | Falling edge trigger |
| `trigger-change.svg` | Any edge trigger |
| `trigger-high.svg` | Logic high level |
| `trigger-low.svg` | Logic low level |
| `trigger-none.svg` | No trigger |

Plus marker variants (`trigger-marker-*.svg`) for displaying trigger points on traces.

Sources: [pulseview.qrc:30-40]()

#### View Mode Icons

Display mode selectors [pulseview.qrc:41-43]():

- `view-displaymode-single_segment.svg` - Display single segment only
- `view-displaymode-last_segment.svg` - Display last captured segment
- `view-displaymode-last_complete_segment.svg` - Display last complete segment

Sources: [pulseview.qrc:41-43]()

### Theme System

PulseView includes two complete dark themes as embedded resources:

#### QDarkStyleSheet

Comprehensive dark theme by Colin Duquesnoy [README:79-83]():

```mermaid
graph TB
    QDSS["QDarkStyleSheet"]
    
    MainQSS["themes/qdarkstyle/style.qss<br/>(Main stylesheet)"]
    
    Resources["Resource Directory: rc/"]
    Arrows["Arrow icons<br/>up/down/left/right<br/>enabled/disabled variants"]
    Checkboxes["Checkbox icons<br/>checked/unchecked/indeterminate<br/>normal/focus/disabled"]
    Radios["Radio button icons<br/>checked/unchecked<br/>normal/focus/disabled"]
    Toolbars["Toolbar elements<br/>Hmovetoolbar.png<br/>Vmovetoolbar.png<br/>Hsepartoolbar.png<br/>Vsepartoolbar.png"]
    Tree["Tree view elements<br/>branch_open/closed<br/>stylesheet-branch-*"]
    Window["Window controls<br/>close.png<br/>close-hover.png<br/>close-pressed.png<br/>undock.png"]
    Misc["Miscellaneous<br/>sizegrip.png<br/>transparent.png"]
    
    QDSS --> MainQSS
    QDSS --> Resources
    Resources --> Arrows
    Resources --> Checkboxes
    Resources --> Radios
    Resources --> Toolbars
    Resources --> Tree
    Resources --> Window
    Resources --> Misc
```

**License:** CC-BY 4.0

**Resource count:** 45+ image files [pulseview.qrc:50-92]()

**QSS usage example:**
```css
QCheckBox::indicator:checked {
    image: url(:/themes/qdarkstyle/rc/checkbox_checked.png);
}
```

Sources: [pulseview.qrc:50-92](), [README:79-83]()

#### DarkStyle

Alternative dark theme by Juergen Skrotzky [README:85-89]():

```mermaid
graph TB
    DS["DarkStyle"]
    
    MainQSS["themes/darkstyle/darkstyle.qss"]
    
    Resources["Icon Resources"]
    Window["Window controls<br/>icon_close.png<br/>icon_restore.png<br/>icon_undock.png"]
    Tree["Tree elements<br/>icon_branch_closed/open/end/more<br/>icon_vline.png"]
    Checkbox["Checkbox states<br/>icon_checkbox_*<br/>normal/pressed/disabled"]
    Radio["Radio button states<br/>icon_radiobutton_*<br/>normal/pressed/disabled"]
    
    DS --> MainQSS
    DS --> Resources
    Resources --> Window
    Resources --> Tree
    Resources --> Checkbox
    Resources --> Radio
```

**License:** MIT

**Resource count:** 20+ icon files [pulseview.qrc:94-120]()

Sources: [pulseview.qrc:94-120](), [README:85-89]()

### Resource Access in Code

Resources are accessed using the `:` prefix in Qt code:

```cpp
// Load an icon
QIcon decoderIcon(":/icons/add-decoder.svg");

// Load a pixmap
QPixmap logo(":/icons/pulseview.png");

// Apply a theme stylesheet
QFile styleFile(":/themes/qdarkstyle/style.qss");
styleFile.open(QFile::ReadOnly);
QString styleSheet = QLatin1String(styleFile.readAll());
qApp->setStyleSheet(styleSheet);
```

The Qt resource system:
1. **Compiles resources into binary** - No separate files needed
2. **Platform-independent** - Same code works on all platforms
3. **Read-only access** - Resources are immutable
4. **Instant availability** - No file I/O or path resolution at runtime

Sources: [pulseview.qrc]()

## Resource Licensing and Attribution

PulseView's resources come from multiple open-source projects [README:47-101]():

| Component | Author/Source | License | Notes |
|-----------|---------------|---------|-------|
| Tango icons | Tango Desktop Project | Public Domain | Standard desktop icons |
| information.svg | Bobarino (Wikipedia) | GFDL 1.2+ / CC-BY-SA 3.0 | Info icon |
| add-math-channel.svg | Inductiveload (Wikipedia) | Public Domain | Math icon |
| QDarkStyleSheet | Colin Duquesnoy | CC-BY 4.0 | Full dark theme |
| DarkStyle | Juergen Skrotzky | MIT | Alternative dark theme |
| QHexView | Victor Anjin | MIT | Hex viewer widget |
| ExprTk | Arash Partow | MIT | Math expression library |

**Important:** While PulseView as a whole is licensed under GPLv3+, individual resource files may have more permissive licenses (Public Domain, MIT, CC-BY) allowing reuse in other projects.

Sources: [README:47-101]()

## Test Coverage

The utility functions have comprehensive test coverage using Boost.Test framework:

### Utility Function Tests

Test suite in [test/util.cpp]():

```mermaid
graph TD
    TestSuite["test/util.cpp<br/>BOOST_AUTO_TEST_SUITE(UtilTest)"]
    
    ExponentTest["exponent_test<br/>Verify SI prefix exponents<br/>yocto(-24) to yotta(24)"]
    
    FormatSITest["format_time_si_test<br/>• Automatic prefix selection<br/>• Manual prefix specification<br/>• Precision & rounding<br/>• Sign display (+/-)"]
    
    FormatAdjTest["format_time_si_adjusted_test<br/>• Precision adjustment by prefix<br/>• Decimal place calculations"]
    
    FormatMinTest["format_time_minutes_test<br/>• DD:HH:MM:SS format<br/>• Fractional seconds<br/>• Padding and alignment"]
    
    TestSuite --> ExponentTest
    TestSuite --> FormatSITest
    TestSuite --> FormatAdjTest
    TestSuite --> FormatMinTest
```

**Example test cases:**

**Prefix calculation** [test/util.cpp:68-126]():
```cpp
BOOST_CHECK_EQUAL(format_time_si(ts("1e-9")), "+1 ns");
BOOST_CHECK_EQUAL(format_time_si(ts("1e-6")), QString("+1 ") + mu + "s");
BOOST_CHECK_EQUAL(format_time_si(ts("1e3")), "+1 ks");
```

**Precision handling** [test/util.cpp:155-164]():
```cpp
BOOST_CHECK_EQUAL(format_time_si(ts("1.2345678"), unspecified, 2), "+1.23 s");
BOOST_CHECK_EQUAL(format_time_si(ts("1.2345678"), unspecified, 3), "+1.235 s");
BOOST_CHECK_EQUAL(format_time_si(ts("1.2345678"), milli, 3), "+1234.568 ms");
```

**Minutes format** [test/util.cpp:225-234]():
```cpp
BOOST_CHECK_EQUAL(fmt(ts("10641906.007008009"), 9),
    "+123:04:05:06.007 008 009");
```

Sources: [test/util.cpp:1-242]()

### Ruler Tests

Test suite in [test/view/ruler.cpp]() verifies tick position calculations that use the formatting utilities:

```mermaid
graph TD
    RulerTests["test/view/ruler.cpp<br/>BOOST_AUTO_TEST_SUITE(RulerTest)"]
    
    Test0["tick_position_test_0<br/>Basic tick calculation<br/>scale=0.001, width=500"]
    
    Test1["tick_position_test_1<br/>Negative offset<br/>offset=-0.463"]
    
    Test2["tick_position_test_2<br/>Large scale<br/>period=20, scale=0.129746"]
    
    RulerTests --> Test0
    RulerTests --> Test1
    RulerTests --> Test2
```

**Purpose:** Verify that ruler tick positions are calculated correctly and that timestamp formatting produces expected string labels for major ticks.

**Example assertions** [test/view/ruler.cpp:64-69]():
```cpp
BOOST_CHECK_EQUAL(ts.major[0].second, "0.000000 s");
BOOST_CHECK_EQUAL(ts.major[1].second, "+0.100000 s");
BOOST_CHECK_EQUAL(ts.major[2].second, "+0.200000 s");
```

Sources: [test/view/ruler.cpp:1-180]()

## Usage Throughout PulseView

The utility functions and resources are used extensively across the codebase:

### Timestamp Usage Contexts

| Component | Usage |
|-----------|-------|
| `SignalBase` | Stores conversion timestamps |
| `Segment` | Stores sample timestamps and sample rates |
| `Annotation` | Stores annotation start/end times |
| `Cursor` | Cursor position with yoctosecond precision |
| `Ruler` | Time axis calculation and display |
| `DecodeSignal` | Protocol timing information |
| `MathSignal` | Sample time calculations |

### Formatting Usage Contexts

| Location | Function Used | Purpose |
|----------|---------------|---------|
| `Ruler::calculate_tick_positions()` | `format_time_si()` | Time axis labels |
| `Cursor` display | `format_time_si()` | Cursor position text |
| `TimeDivision` display | `format_time_si()` | Time/division setting |
| `SampleRate` display | `format_value_si()` | Sample rate in Hz |
| Protocol export | `format_time_si()` | CSV/JSON timestamps |
| `TimestampSpinBox` | `format_time_si()` | User input/output |

### Icon Usage Contexts

| Icon | Primary Usage Location |
|------|------------------------|
| `add-decoder.svg` | Decoder selection dialog, toolbar |
| `status-*.svg` | MainBar device status indicator |
| `trigger-*.svg` | Channel configuration, trace overlays |
| `zoom-*.png` | Zoom toolbar buttons |
| `channels.svg` | MainBar channels button |
| Theme resources | Applied globally via QSS |

Sources: [pv/util.hpp](), [pv/util.cpp](), [pulseview.qrc]()

---

# Page: Timestamp and Formatting

# Timestamp and Formatting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pv/util.cpp](pv/util.cpp)
- [pv/util.hpp](pv/util.hpp)
- [pv/widgets/timestampspinbox.cpp](pv/widgets/timestampspinbox.cpp)
- [test/util.cpp](test/util.cpp)
- [test/view/ruler.cpp](test/view/ruler.cpp)

</details>



## Purpose and Scope

This document describes PulseView's high-precision timestamp representation and formatting utilities. These utilities provide yoctosecond-resolution time values and flexible formatting functions with SI prefix support. The system enables accurate time measurement and human-readable display across the entire application.

For information about how these utilities are used in the visualization layer, see [Trace View System](#7.1). For device timing configuration, see [Device Management](#4.2).

---

## The Timestamp Type

PulseView uses a custom high-precision `Timestamp` type to represent time values with exceptional accuracy.

### Type Definition

The `Timestamp` type is defined as a Boost multiprecision floating-point number:

```cpp
typedef boost::multiprecision::number<
    boost::multiprecision::cpp_dec_float<24>,
    boost::multiprecision::et_off> Timestamp;
```

This provides 24 decimal digits of precision, enabling resolution down to yoctoseconds (10⁻²⁴ seconds).

**Key Properties:**
- **Resolution**: Yoctosecond (10⁻²⁴ s) - smallest SI unit of time
- **Range**: Supports values from yoctoseconds to yottaseconds (10²⁴ s)
- **Precision**: 24 decimal digits
- **Expression Templates**: Disabled (`et_off`) for consistent behavior

The type supports standard arithmetic operations, comparisons, and mathematical functions like `abs()`, `floor()`, `round()`, and `fmod()`.

Sources: [pv/util.hpp:64-67]()

---

## SI Prefix System

### SIPrefix Enumeration

The `SIPrefix` enum defines all standard SI unit prefixes from yocto (10⁻²⁴) to yotta (10²⁴):

| Enum Value | Symbol | Exponent | Multiplier |
|------------|--------|----------|------------|
| `yocto` | y | -24 | 10⁻²⁴ |
| `zepto` | z | -21 | 10⁻²¹ |
| `atto` | a | -18 | 10⁻¹⁸ |
| `femto` | f | -15 | 10⁻¹⁵ |
| `pico` | p | -12 | 10⁻¹² |
| `nano` | n | -9 | 10⁻⁹ |
| `micro` | μ | -6 | 10⁻⁶ |
| `milli` | m | -3 | 10⁻³ |
| `none` | (none) | 0 | 10⁰ |
| `kilo` | k | 3 | 10³ |
| `mega` | M | 6 | 10⁶ |
| `giga` | G | 9 | 10⁹ |
| `tera` | T | 12 | 10¹² |
| `peta` | P | 15 | 10¹⁵ |
| `exa` | E | 18 | 10¹⁸ |
| `zetta` | Z | 21 | 10²¹ |
| `yotta` | Y | 24 | 10²⁴ |

An additional `unspecified` value indicates automatic prefix selection.

```mermaid
graph LR
    subgraph "SI Prefix Scale"
        Y24["yocto<br/>10^-24"]
        Z21["zepto<br/>10^-21"]
        A18["atto<br/>10^-18"]
        F15["femto<br/>10^-15"]
        P12["pico<br/>10^-12"]
        N9["nano<br/>10^-9"]
        U6["micro<br/>10^-6"]
        M3["milli<br/>10^-3"]
        NONE["none<br/>10^0"]
        K3["kilo<br/>10^3"]
        M6["mega<br/>10^6"]
        G9["giga<br/>10^9"]
        T12["tera<br/>10^12"]
        P15["peta<br/>10^15"]
        E18["exa<br/>10^18"]
        Z21["zetta<br/>10^21"]
        Y24b["yotta<br/>10^24"]
    end
    
    Y24 --> Z21 --> A18 --> F15 --> P12 --> N9 --> U6 --> M3 --> NONE
    NONE --> K3 --> M6 --> G9 --> T12 --> P15 --> E18 --> Z21 --> Y24b
```

### Core Functions

**`exponent(SIPrefix prefix)`** - Returns the base-10 exponent for a given prefix:

```cpp
int exponent(SIPrefix prefix)
{
    return 3 * (static_cast<int>(prefix) - static_cast<int>(SIPrefix::none));
}
```

**`determine_value_prefix(double v)`** - Automatically selects an appropriate prefix so the value is between 1 and 999:

The function iterates through prefixes starting from yocto, finding the largest prefix where `|v| * 10^exponent <= 999`.

Sources: [pv/util.hpp:50-62](), [pv/util.cpp:68-71](), [pv/util.cpp:113-130]()

---

## Time Formatting Functions

### format_time_si

Primary function for formatting timestamps with SI prefixes:

```cpp
QString format_time_si(const Timestamp& v,
    SIPrefix prefix = SIPrefix::unspecified,
    unsigned precision = 0,
    QString unit = "s",
    bool sign = true);
```

**Parameters:**
- `v` - The timestamp value to format
- `prefix` - SI prefix to use (auto-selected if `unspecified`)
- `precision` - Number of decimal places
- `unit` - Unit suffix (default "s" for seconds)
- `sign` - Whether to show '+' for positive values

**Examples:**
- `format_time_si(Timestamp("1.234"))` → `"+1 s"`
- `format_time_si(Timestamp("0.000123"))` → `"+123 μs"`
- `format_time_si(Timestamp("1.234"), SIPrefix::milli, 3)` → `"+1234.000 ms"`

```mermaid
graph TD
    INPUT["Timestamp value"]
    PREFIX_CHECK{"prefix ==<br/>unspecified?"}
    DETERMINE["determine_value_prefix()"]
    CALC_MULT["Calculate multiplier<br/>10^-exponent(prefix)"]
    MULTIPLY["value * multiplier"]
    FORMAT["QTextStream format<br/>with precision"]
    APPEND["Append space + prefix + unit"]
    OUTPUT["QString result"]
    
    INPUT --> PREFIX_CHECK
    PREFIX_CHECK -->|Yes| DETERMINE
    PREFIX_CHECK -->|No| CALC_MULT
    DETERMINE --> CALC_MULT
    CALC_MULT --> MULTIPLY
    MULTIPLY --> FORMAT
    FORMAT --> APPEND
    APPEND --> OUTPUT
```

Sources: [pv/util.hpp:92-94](), [pv/util.cpp:132-151]()

### format_time_si_adjusted

Wrapper around `format_time_si()` that adjusts precision based on the prefix:

```cpp
QString format_time_si_adjusted(const Timestamp& t,
    SIPrefix prefix,
    unsigned precision = 0,
    QString unit = "s",
    bool sign = true);
```

The key difference is that `precision` is interpreted relative to `SIPrefix::none`. For example, with `precision=6` and `prefix=milli`, the actual precision used is 9 (6 + 3) to maintain the same number of significant figures.

**Adjustment Logic:**
```
relative_precision = (prefix >= none) ? precision : max(precision - prefix_order, 0)
where prefix_order = -exponent(prefix)
```

Sources: [pv/util.hpp:129-130](), [pv/util.cpp:180-192]()

### format_time_minutes

Formats timestamps in `[+-]DD:HH:MM:SS.fraction` format for long durations:

```cpp
QString format_time_minutes(const Timestamp& t,
    signed precision = 0,
    bool sign = true);
```

**Format Components:**
- **DD**: Days (omitted if zero)
- **HH**: Hours (omitted if zero and no days; zero-padded otherwise)
- **MM**: Minutes (always shown; zero-padded if hours/days present)
- **SS**: Seconds (always shown; zero-padded)
- **Fractional seconds**: Shown with spaces every 3 digits for readability

**Examples:**
- `format_time_minutes(Timestamp("100"))` → `"+1:40"`
- `format_time_minutes(Timestamp("4000"))` → `"+1:06:40"`
- `format_time_minutes(Timestamp("10641906.007008009"), 9)` → `"+123:04:05:06.007 008 009"`

```mermaid
graph TD
    INPUT["Timestamp t"]
    ABS["abs(t)"]
    DAYS["floor(t / 86400)"]
    HOURS["fmod(t / 3600, 24)"]
    MINUTES["fmod(t / 60, 60)"]
    SECONDS["fmod(t, 60)"]
    FRAC["fraction = abs(t) - whole_seconds"]
    
    BUILD_SIGN["Add sign<br/>(-, +, or none)"]
    BUILD_DD{"days > 0?"}
    BUILD_HH{"hours > 0<br/>or days > 0?"}
    BUILD_MM["Append MM<br/>(zero-pad if needed)"]
    BUILD_SS["Append :SS<br/>(always zero-padded)"]
    BUILD_FRAC{"precision > 0?"}
    FORMAT_FRAC["Format fraction<br/>with space separators"]
    
    OUTPUT["QString result"]
    
    INPUT --> ABS
    ABS --> DAYS
    ABS --> HOURS
    ABS --> MINUTES
    ABS --> SECONDS
    ABS --> FRAC
    
    INPUT --> BUILD_SIGN
    DAYS --> BUILD_DD
    BUILD_DD -->|Yes| BUILD_HH
    BUILD_DD -->|No| BUILD_HH
    HOURS --> BUILD_HH
    BUILD_HH --> BUILD_MM
    MINUTES --> BUILD_MM
    BUILD_MM --> BUILD_SS
    SECONDS --> BUILD_SS
    BUILD_SS --> BUILD_FRAC
    BUILD_FRAC -->|Yes| FORMAT_FRAC
    BUILD_FRAC -->|No| OUTPUT
    FRAC --> FORMAT_FRAC
    FORMAT_FRAC --> OUTPUT
```

Sources: [pv/util.hpp:145-146](), [pv/util.cpp:200-258]()

---

## Value Formatting

### format_value_si

Formats general numeric values (not timestamps) with SI prefixes:

```cpp
QString format_value_si(double v,
    SIPrefix prefix = SIPrefix::unspecified,
    unsigned precision = 0,
    QString unit = "",
    bool sign = true);
```

Similar to `format_time_si()` but operates on `double` values and includes automatic precision adjustment when the prefix is auto-selected. The precision is adjusted based on the chosen prefix to maintain consistent significant figures.

**Precision Adjustment Formula:**
```
adjusted_precision = (prefix >= none) 
    ? max(precision + prefix_order, 0)
    : max(precision - prefix_order, 0)
```

This function is used throughout PulseView for formatting voltages, frequencies, and other physical quantities.

Sources: [pv/util.hpp:110-112](), [pv/util.cpp:153-178]()

---

## Stream Operators

### Timestamp Stream Insertion

Custom stream operator for inserting `Timestamp` values into `QTextStream`:

The implementation works around a Boost multiprecision bug where precision=0 prints all decimal places instead of none. The workaround:
1. If precision is 0, set precision to 1 and round the value
2. Format using `std::ostringstream` with fixed-point notation
3. If precision was 0, remove the last 2 characters (decimal point and digit)

### SIPrefix Stream Insertion

Outputs the appropriate symbol for each SI prefix. The micro symbol (μ) is output as Unicode character `0x03BC`.

Sources: [pv/util.cpp:44-66](), [pv/util.cpp:79-111]()

---

## Usage in PulseView Components

### TimestampSpinBox Widget

The `TimestampSpinBox` class provides a UI widget for timestamp input/editing:

```mermaid
graph TD
    WIDGET["TimestampSpinBox<br/>QAbstractSpinBox"]
    VALUE["value_: Timestamp"]
    STEPSIZE["stepsize_: Timestamp"]
    PRECISION["precision_: unsigned"]
    
    UPDATE["updateEdit()"]
    STEP["stepBy(int steps)"]
    PARSE["on_editingFinished()"]
    
    FORMAT_SI["format_time_si()"]
    QLINEEDIT["QLineEdit<br/>text display"]
    
    WIDGET --> VALUE
    WIDGET --> STEPSIZE
    WIDGET --> PRECISION
    
    VALUE --> UPDATE
    STEPSIZE --> STEP
    UPDATE --> FORMAT_SI
    FORMAT_SI --> QLINEEDIT
    
    QLINEEDIT --> PARSE
    PARSE --> VALUE
```

**Key Operations:**
- **Display Update**: Uses `format_time_si()` with `SIPrefix::none` and stored precision
- **User Input**: Parses text using regex pattern `\s*([-+]?)\s*([0-9]+\.?[0-9]*.*)` 
- **Stepping**: Increments/decrements value by `stepsize_` amount

Sources: [pv/widgets/timestampspinbox.cpp:32-141]()

### Ruler Tick Calculation

The `Ruler` class uses formatting functions to generate tick labels:

```mermaid
graph LR
    CALC["Ruler::calculate_tick_positions()"]
    MAJOR["major_period"]
    OFFSET["offset"]
    SCALE["scale"]
    
    FORMATTER["Format function<br/>(lambda or function ptr)"]
    FORMAT_SI["format_time_si()"]
    
    TICKS["TickPositions"]
    MAJOR_TICKS["major: vector<pair<double,QString>>"]
    MINOR_TICKS["minor: vector<double>"]
    
    CALC --> MAJOR
    CALC --> OFFSET
    CALC --> SCALE
    CALC --> FORMATTER
    
    FORMATTER --> FORMAT_SI
    FORMAT_SI --> MAJOR_TICKS
    
    CALC --> TICKS
    TICKS --> MAJOR_TICKS
    TICKS --> MINOR_TICKS
```

The ruler passes a lambda or function pointer that calls `format_time_si()` with appropriate parameters for each major tick position.

Sources: [test/view/ruler.cpp:34-37](), [test/view/ruler.cpp:52-53]()

### Throughout the Application

Formatting functions are used extensively across PulseView:

| Component | Function Used | Purpose |
|-----------|---------------|---------|
| **Ruler** | `format_time_si()` | Time axis labels |
| **Cursors** | `format_time_si()` | Cursor position display |
| **Triggers** | `format_time_si()` | Trigger time display |
| **AnalogSignal** | `format_value_si()` | Voltage axis labels |
| **DecodeTrace** | `format_time_si()` | Annotation timestamps |
| **TimestampSpinBox** | `format_time_si()` | User input/display |
| **Session info** | `format_time_minutes()` | Total capture duration |

---

## Implementation Details

### Multiprecision Handling

The implementation carefully handles Boost multiprecision types:

**Conversion to String:**
Uses `std::ostringstream` with `std::fixed` and `std::setprecision()` to control output format. This avoids Qt's default number formatting which doesn't handle multiprecision types.

**Precision Zero Bug Workaround:**
Boost's stream insertion operator treats precision=0 as "print all digits" rather than "no decimal places." The code works around this by:
1. Using precision=1 and rounding
2. Removing the last 2 characters (`.X`) from the output

Sources: [pv/util.cpp:79-111]()

### Prefix Selection Algorithm

The `determine_value_prefix()` function implements a simple iterative algorithm:

```mermaid
graph TD
    START["Input: double v"]
    CHECK_ZERO{"v == 0?"}
    INIT["prefix = yocto<br/>exp = -24"]
    LOOP{"abs(v) * 10^exp > 999<br/>AND prefix < yotta?"}
    INCREMENT["prefix++<br/>exp -= 3"]
    RETURN["Return prefix"]
    
    START --> CHECK_ZERO
    CHECK_ZERO -->|Yes| RET_NONE["Return SIPrefix::none"]
    CHECK_ZERO -->|No| INIT
    INIT --> LOOP
    LOOP -->|Yes| INCREMENT
    INCREMENT --> LOOP
    LOOP -->|No| RETURN
```

This ensures the formatted value will be in the range [1, 999] with the chosen prefix, providing intuitive human-readable output.

Sources: [pv/util.cpp:113-130]()

### Test Coverage

The utility functions have comprehensive unit test coverage:

**format_time_si tests:**
- Automatic prefix selection across all scales (yocto to yotta)
- Manual prefix specification
- Precision and rounding behavior
- Unit and sign handling

**format_time_si_adjusted tests:**
- Precision adjustment with various prefixes
- Edge cases around zero

**format_time_minutes tests:**
- Short durations (seconds only)
- Medium durations (minutes/hours)
- Long durations (days)
- Subsecond precision with space separators

**Exponent calculation tests:**
- Verification of exponent for each SI prefix

Sources: [test/util.cpp:45-241]()

---

## Helper Functions

### split_string

Generic string tokenization utility:

```cpp
vector<string> split_string(string text, string separator);
```

Splits a string at all occurrences of a separator and returns a vector of tokens. Used for parsing formatted strings.

### text_width

Qt version-independent text width measurement:

```cpp
std::streamsize text_width(const QFontMetrics &metric, const QString &string);
```

Abstracts the difference between Qt 5.11+ (`horizontalAdvance()`) and older versions (`width()`). Used for layout calculations throughout the UI.

Sources: [pv/util.hpp:148](), [pv/util.hpp:157](), [pv/util.cpp:268-297]()

---

# Page: Resources and Packaging

# Resources and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README](README)
- [contrib/pulseview_cross.nsi.in](contrib/pulseview_cross.nsi.in)
- [icons/edit-paste.svg](icons/edit-paste.svg)
- [icons/information.svg](icons/information.svg)
- [icons/pulseview.ico](icons/pulseview.ico)
- [manual/CMakeLists.txt](manual/CMakeLists.txt)
- [manual/manual.txt](manual/manual.txt)
- [pulseview.qrc](pulseview.qrc)
- [pulseviewico.rc](pulseviewico.rc)

</details>



This page documents PulseView's resource management system, including embedded assets, theming infrastructure, and packaging configurations for distribution. This covers the Qt resource system (`pulseview.qrc`), icon sets, theme files, Windows installer configuration, and manual documentation generation.

For information about application settings and configuration persistence, see [Settings System](#4.3).

## Purpose and Scope

PulseView bundles various resources directly into the application binary using Qt's resource system, maintains multiple UI themes, and provides platform-specific packaging configurations. This document covers:

- Embedded resource compilation and access patterns
- Icon asset organization and licensing
- Theme file structure and integration
- Windows NSIS installer configuration
- User manual generation and packaging

## Qt Resource System

PulseView uses Qt's resource system to embed assets directly into the application binary, eliminating runtime dependencies on external files and simplifying deployment.

### Resource File Structure

The main resource file [pulseview.qrc:1-122]() defines three resource prefixes, all mapped to the root (`/`):

```mermaid
graph TD
    QRC["pulseview.qrc"]
    
    PREFIX1["Prefix: /"]
    PREFIX2["Prefix: /"]
    PREFIX3["Prefix: /"]
    
    ICONS["icons/*<br/>47 icon files"]
    QDARK["themes/qdarkstyle/*<br/>QDarkStyleSheet"]
    DARK["themes/darkstyle/*<br/>DarkStyle"]
    
    APP["Application Binary<br/>pulseview.exe"]
    
    QRC --> PREFIX1
    QRC --> PREFIX2
    QRC --> PREFIX3
    
    PREFIX1 --> ICONS
    PREFIX2 --> QDARK
    PREFIX3 --> DARK
    
    ICONS --> APP
    QDARK --> APP
    DARK --> APP
```

Sources: [pulseview.qrc:1-122]()

### Icon Categories

The resource file includes 47 icon files organized by function:

| Category | Icons | Purpose |
|----------|-------|---------|
| **Application** | `pulseview.png`, `pulseview.svg` | Main application icon |
| **File Operations** | `document-new.png`, `document-open.png`, `document-save-as.png`, `window-new.png` | File and session management |
| **Acquisition** | `media-playback-start.png`, `media-playback-pause.png` | Capture control |
| **Navigation** | `zoom-in.png`, `zoom-out.png`, `zoom-fit-best.png`, `show-cursors.svg` | View manipulation |
| **Decoders** | `add-decoder.svg`, `decoder-delete.svg`, `decoder-shown.svg`, `decoder-hidden.svg` | Protocol decoder management |
| **Signals** | `channels.svg`, `add-math-signal.svg`, `math.svg` | Signal configuration |
| **Triggers** | `trigger-*.svg` | Trigger type indicators (rising, falling, high, low, change, none) |
| **View Modes** | `view-displaymode-*.svg` | Segment display mode selection |
| **Status** | `status-green.svg`, `status-grey.svg`, `status-red.svg` | Device connection status |
| **Settings** | `preferences-system.png`, `settings-general.png`, `settings-views.svg` | Configuration dialogs |

Sources: [pulseview.qrc:3-47]()

### Resource Access Pattern

Resources are accessed at runtime using the `:/` prefix:

```
:/icons/pulseview.svg
:/themes/qdarkstyle/style.qss
:/themes/darkstyle/darkstyle.qss
```

The Qt resource compiler (`rcc`) converts `pulseview.qrc` into C++ code that is linked into the application binary during build.

Sources: [pulseview.qrc:1-122]()

## Theme System Integration

PulseView includes two complete dark theme implementations as embedded resources, providing consistent styling across platforms without external dependencies.

### Theme File Organization

```mermaid
graph LR
    THEMES["Theme Resources"]
    
    QD["QDarkStyleSheet"]
    DS["DarkStyle"]
    
    QD_QSS["style.qss<br/>Main stylesheet"]
    QD_RC["rc/ subdirectory<br/>41 PNG resources"]
    
    DS_QSS["darkstyle.qss<br/>Main stylesheet"]
    DS_ICONS["Icon PNGs<br/>20 icon files"]
    
    THEMES --> QD
    THEMES --> DS
    
    QD --> QD_QSS
    QD --> QD_RC
    
    DS --> DS_QSS
    DS --> DS_ICONS
```

Sources: [pulseview.qrc:50-121]()

### QDarkStyleSheet Theme

The QDarkStyleSheet theme [pulseview.qrc:52-92]() includes:

- **Main Stylesheet**: `themes/qdarkstyle/style.qss` - Complete Qt stylesheet
- **Resource Directory**: `themes/qdarkstyle/rc/` containing 41 PNG files for:
  - Window controls (close, restore, undock buttons)
  - Tree view decorations (branch indicators, vlines)
  - Scroll arrows (up, down, left, right in normal and disabled states)
  - Checkbox states (checked, unchecked, indeterminate with focus/disabled variants)
  - Radio button states (checked, unchecked with focus/disabled variants)
  - Toolbar move and separator graphics

Sources: [pulseview.qrc:50-92](), [README:79-83]()

### DarkStyle Theme

The DarkStyle theme [pulseview.qrc:96-120]() provides:

- **Main Stylesheet**: `themes/darkstyle/darkstyle.qss`
- **Icon Set**: 20 PNG files for window controls and form elements with pressed and disabled states

Sources: [pulseview.qrc:94-121](), [README:85-89]()

## Icon Asset Management

### Icon Sources and Licensing

PulseView's icons come from multiple sources with different licenses:

| Source | Icons | License |
|--------|-------|---------|
| **Tango Icon Library** | `application-exit.png`, `document-*.png`, `media-playback-*.png`, `zoom-*.png`, `window-new.png`, `help-browser.png`, `preferences-system.png`, `search.svg`, `edit-paste.svg` | Public Domain |
| **Bobarino (Wikipedia)** | `information.svg` | GFDL 1.2+ / CC-BY-SA 3.0 |
| **Inductiveload (Wikipedia)** | `add-math-channel.svg` | Public Domain |
| **Custom/Project-Specific** | `pulseview.svg`, `pulseview.png`, `channels.svg`, `decoder-*.svg`, `trigger-*.svg`, `view-displaymode-*.svg`, `status-*.svg`, `math.svg`, `show-cursors.svg`, `menu.svg`, `settings-views.svg` | GPLv3+ (project license) |

Sources: [README:47-101]()

### Application Icon Resources

The application icon exists in multiple formats for different use cases:

```mermaid
graph TD
    SOURCES["Icon Source Files"]
    
    SVG["icons/pulseview.svg<br/>Scalable vector"]
    PNG["icons/pulseview.png<br/>Raster bitmap"]
    ICO["icons/pulseview.ico<br/>Windows multi-res icon"]
    
    QRC["pulseview.qrc<br/>Embedded in binary"]
    RC["pulseviewico.rc<br/>Windows resource"]
    NSIS["Installer icon<br/>MUI_ICON"]
    
    SOURCES --> SVG
    SOURCES --> PNG
    SOURCES --> ICO
    
    SVG --> QRC
    PNG --> QRC
    ICO --> RC
    ICO --> NSIS
```

Sources: [pulseview.qrc:23-24](), [pulseviewico.rc:1](), [contrib/pulseview_cross.nsi.in:63]()

### Windows Icon Resource

The file [pulseviewico.rc:1]() defines the Windows application icon using the `.ico` format, which contains multiple resolutions. This resource is compiled into the executable on Windows platforms to provide the taskbar and file association icons.

Sources: [pulseviewico.rc:1](), [icons/pulseview.ico:1]()

## Windows Installer Configuration

PulseView provides a comprehensive NSIS (Nullsoft Scriptable Install System) installer configuration for Windows deployment, supporting both 32-bit and 64-bit architectures.

### Installer Build Configuration

```mermaid
graph TB
    TEMPLATE["pulseview_cross.nsi.in<br/>CMake template"]
    
    VARS["CMake Variables<br/>PV_VERSION_STRING<br/>PROJECT_SOURCE_DIR<br/>CMAKE_INSTALL_PREFIX"]
    
    NSI["pulseview_cross.nsi<br/>Generated script"]
    
    NSIS["NSIS Compiler<br/>makensis"]
    
    INSTALLER["pulseview-VERSION-installer.exe<br/>Windows installer"]
    
    TEMPLATE --> VARS
    VARS --> NSI
    NSI --> NSIS
    NSIS --> INSTALLER
```

The installer template [contrib/pulseview_cross.nsi.in:1-345]() uses CMake variable substitution:

- `@PV_VERSION_STRING@` - Version number for installer filename and registry
- `@PROJECT_SOURCE_DIR@` - Source directory for license file and icon
- `@CMAKE_INSTALL_PREFIX@` - Cross-compilation output directory (CROSS variable)
- `@PV_MANUAL_VERSION@` - Version for manual URL links

Sources: [contrib/pulseview_cross.nsi.in:40-82]()

### Installer Components and Structure

The NSIS script defines two installable sections:

| Section | Required | Contents |
|---------|----------|----------|
| **PulseView (required)** | Yes | Application binary, Python runtime, protocol decoders, firmware files, uninstaller, shortcuts |
| **Example data** | No | 15 sample `.sr` files demonstrating various protocols and capture types |

Sources: [contrib/pulseview_cross.nsi.in:147-270]()

### Installation Directory Structure

```mermaid
graph TD
    ROOT["$INSTDIR<br/>C:\Program Files\sigrok\PulseView"]
    
    BIN["Binary Files<br/>pulseview.exe<br/>zadig.exe<br/>python34.dll<br/>python34.zip<br/>*.pyd"]
    
    SHARE["share/<br/>subdirectory"]
    
    DEC["libsigrokdecode/<br/>Protocol decoders<br/>__pycache__ excluded"]
    
    FW["sigrok-firmware/<br/>Device firmware"]
    
    EX["examples/<br/>Sample .sr files<br/>Optional component"]
    
    ROOT --> BIN
    ROOT --> SHARE
    ROOT --> EX
    
    SHARE --> DEC
    SHARE --> FW
```

Sources: [contrib/pulseview_cross.nsi.in:151-176]()

### File Association Registration

The installer registers the `.sr` file extension:

```mermaid
graph LR
    FINISH["Installer Finish Page"]
    
    CHECK["Checkbox<br/>'Register .sr files<br/>with PulseView'<br/>Checked by default"]
    
    REG["register_sr_files()<br/>Function"]
    
    EXT["registerExtension<br/>FileAssociation.nsh"]
    
    NOTIFY["SHChangeNotify<br/>Force icon cache update"]
    
    FINISH --> CHECK
    CHECK --> REG
    REG --> EXT
    EXT --> NOTIFY
```

The registration mechanism [contrib/pulseview_cross.nsi.in:90-95]():

1. Uses the `FileAssociation.nsh` header's `registerExtension` macro
2. Associates `.sr` extension with `pulseview.exe`
3. Sets file type description to "sigrok session file"
4. Calls `Shell32::SHChangeNotify` to force Windows to update the icon cache

Sources: [contrib/pulseview_cross.nsi.in:34](), [contrib/pulseview_cross.nsi.in:90-95](), [contrib/pulseview_cross.nsi.in:124-128]()

### Start Menu Integration

The installer creates a structured start menu hierarchy:

**Location**: `$SMPROGRAMS\sigrok\PulseView\`

| Shortcut | Target | Command Line | Purpose |
|----------|--------|--------------|---------|
| `PulseView.lnk` | `pulseview.exe` | (none) | Normal application launch |
| `PulseView (Safe Mode).lnk` | `pulseview.exe` | `-c -D` | Launch with clean config and demo device |
| `PulseView (Debug).lnk` | `pulseview.exe` | `-l 5` | Launch with verbose logging |
| `Zadig (PulseView).lnk` | `zadig.exe` | (none) | USB driver installation tool |
| `Zadig (PulseView, Win XP).lnk` | `zadig_xp.exe` | (none) | USB driver tool for Windows XP |
| `Uninstall PulseView.lnk` | `Uninstall.exe` | (none) | Remove application |
| `Examples (PulseView).lnk` | `$INSTDIR\examples` | (none) | Open examples folder |
| `PulseView HTML manual.lnk` | Web URL | (none) | Online HTML manual |
| `PulseView PDF manual.lnk` | Web URL | (none) | Online PDF manual |

Sources: [contrib/pulseview_cross.nsi.in:184-220]()

### Registry Configuration

The installer creates registry entries under `HKLM\Software\Microsoft\Windows\CurrentVersion\Uninstall\PulseView`:

| Key | Value | Purpose |
|-----|-------|---------|
| `DisplayName` | "PulseView" | Application name in control panel |
| `UninstallString` | Path to `Uninstall.exe` | Uninstaller location |
| `InstallLocation` | Installation directory | Install path |
| `DisplayIcon` | Path to `pulseview.ico` | Icon for control panel |
| `Publisher` | "sigrok" | Software publisher |
| `HelpLink` | sigrok.org wiki URL | Online documentation |
| `URLUpdateInfo` | sigrok.org downloads | Update information |
| `URLInfoAbout` | sigrok.org | Project website |
| `DisplayVersion` | Version string | Installed version |
| `Contact` | Mailing list address | Support contact |
| `Comments` | Description | Application description |
| `NoModify` | `1` (DWORD) | Disable modify button |
| `NoRepair` | `1` (DWORD) | Disable repair button |

Sources: [contrib/pulseview_cross.nsi.in:222-243]()

### Example Data Distribution

The optional example data section [contrib/pulseview_cross.nsi.in:246-270]() installs 15 sample capture files from the sigrok-dumps repository:

- **ARM Trace**: STM32F105 trace example
- **DHT Sensors**: AM2301 temperature/humidity sensor
- **AVR ISP**: ATmega88 ISP programming sequence
- **CAN Bus**: MCP2515 CAN controller messages
- **DCF77**: Radio time signal decoding
- **I²C**: EEPROM (24LC02B, 24LC64) and potentiometer (AD5258) captures
- **MDIO**: Ethernet PHY register access (LAN8720A)
- **1-Wire**: DS28EA00 temperature sensor
- **SD Card**: CMD23/CMD18 command sequences
- **SPI**: MX25L1605D flash memory read
- **UART**: GPS MTK3339 NMEA data
- **USB**: HID mouse traffic
- **Z80**: KC85 microcomputer bus activity

Each example demonstrates a different protocol or device type, providing immediate test data for users learning PulseView's capabilities.

Sources: [contrib/pulseview_cross.nsi.in:246-270]()

### Uninstaller Implementation

The uninstaller section [contrib/pulseview_cross.nsi.in:275-332]() performs cleanup in the following order:

1. **Delete uninstaller** itself first (required NSIS pattern)
2. **Remove application files**: binaries, DLLs, Python runtime
3. **Delete decoder and firmware directories** recursively (including `__pycache__` and `.pyc` files)
4. **Remove example files** if installed
5. **Delete URL shortcut files** for online manuals
6. **Clean up directories**: `share/`, `examples/`, and root install directory
7. **Remove start menu shortcuts** and directory structure
8. **Delete registry keys** from `HKLM`
9. **Unregister file extension** using `unregisterExtension` macro
10. **Force icon cache update** via `SHChangeNotify` API call

Sources: [contrib/pulseview_cross.nsi.in:275-332]()

## Manual Documentation Packaging

PulseView includes a user manual built from AsciiDoc sources using the Asciidoctor toolchain.

### Manual Build System

```mermaid
graph TB
    SRC["manual.txt<br/>Main AsciiDoc source"]
    
    INCLUDES["Include Files<br/>license.txt<br/>overview.txt<br/>installation.txt<br/>acquisition.txt<br/>analysis.txt<br/>decoders.txt<br/>import_export.txt<br/>cli.txt"]
    
    IMAGES["images/<br/>subdirectory<br/>PNG/SVG figures"]
    
    CMAKE["CMakeLists.txt<br/>Build configuration"]
    
    ASCIIDOC["asciidoctor<br/>HTML generator"]
    ASCIIDOCPDF["asciidoctor-pdf<br/>PDF generator"]
    
    HTML["manual.html<br/>HTML output"]
    PDF["manual.pdf<br/>PDF output"]
    
    INSTALL["Installation<br/>share/doc/pulseview/"]
    
    SRC --> CMAKE
    INCLUDES --> SRC
    IMAGES --> CMAKE
    
    CMAKE --> ASCIIDOC
    CMAKE --> ASCIIDOCPDF
    
    ASCIIDOC --> HTML
    ASCIIDOCPDF --> PDF
    
    HTML --> INSTALL
    PDF --> INSTALL
    IMAGES --> INSTALL
```

Sources: [manual/CMakeLists.txt:1-106](), [manual/manual.txt:1-29]()

### Build Targets and Configuration

The manual build system [manual/CMakeLists.txt:20-90]() defines three targets:

| Target | Command | Output | Dependencies |
|--------|---------|--------|--------------|
| `manual-html` | `asciidoctor` with stylesheet | `manual.html` | `asciidoctor` executable required |
| `manual-pdf` | `asciidoctor-pdf` | `manual.pdf` | `asciidoctor-pdf` executable (optional) |
| `manual` | (meta-target) | Both outputs | Depends on both html and pdf targets |

**Stylesheet Configuration**:
- Style: `readthedocs.css` from `asciidoctor-stylesheet-factory/stylesheets`
- Table of contents: Left sidebar (`-a toc=left`)

Sources: [manual/CMakeLists.txt:24-89]()

### Image Symlink Creation

For out-of-source builds, the CMake configuration [manual/CMakeLists.txt:39-53]() creates a symbolic link from the build directory to the source `images/` directory. This allows generated output documents to reference images without copying files:

```
CMAKE_CURRENT_SOURCE_DIR/images -> CMAKE_CURRENT_BINARY_DIR/images
```

If symlink creation fails (e.g., on Windows without appropriate permissions), a warning is issued: "manual rendering will lack images".

Sources: [manual/CMakeLists.txt:39-53]()

### Installation Configuration

The manual installation [manual/CMakeLists.txt:91-105]() uses the `OPTIONAL` flag, allowing PulseView to install even if the manual wasn't generated:

- **Destination**: `share/doc/pulseview/`
- **Files**: `manual.html`, `manual.pdf` (if generated)
- **Images**: Entire `images/` directory (excluding `.xcf` GIMP source files)
- **Permissions**: Owner read/write, group/world read only

Sources: [manual/CMakeLists.txt:91-105]()

## Resource Compilation Flow

The complete resource compilation and packaging flow:

```mermaid
graph TB
    subgraph "Source Assets"
        ICONS_SRC["icons/*.svg<br/>icons/*.png"]
        THEMES_SRC["themes/qdarkstyle/*<br/>themes/darkstyle/*"]
        ICO_SRC["icons/pulseview.ico"]
    end
    
    subgraph "Resource Definition"
        QRC["pulseview.qrc<br/>Qt resource file"]
        RC["pulseviewico.rc<br/>Windows resource"]
    end
    
    subgraph "Build Process"
        RCC["rcc (Qt Resource Compiler)<br/>Generates C++ code"]
        WINDRES["windres<br/>Windows resource compiler"]
        LINK["Linker<br/>Creates executable"]
    end
    
    subgraph "Packaging"
        CMAKE["CMake configure<br/>Generates .nsi from .nsi.in"]
        NSIS["NSIS compiler<br/>Creates installer"]
        MANUAL["Asciidoctor<br/>Generates manual"]
    end
    
    subgraph "Distribution"
        EXE["pulseview.exe<br/>Application binary<br/>with embedded resources"]
        INSTALLER["pulseview-VERSION-installer.exe<br/>Windows installer"]
    end
    
    ICONS_SRC --> QRC
    THEMES_SRC --> QRC
    ICO_SRC --> RC
    
    QRC --> RCC
    RC --> WINDRES
    
    RCC --> LINK
    WINDRES --> LINK
    LINK --> EXE
    
    EXE --> CMAKE
    CMAKE --> NSIS
    MANUAL --> NSIS
    NSIS --> INSTALLER
```

Sources: [pulseview.qrc:1-122](), [pulseviewico.rc:1](), [contrib/pulseview_cross.nsi.in:1-345](), [manual/CMakeLists.txt:1-106]()

## Third-Party Resource Attribution

PulseView includes several third-party resources with specific licensing requirements:

### Embedded Libraries and Themes

| Component | Author | Repository | License |
|-----------|--------|------------|---------|
| **QDarkStyleSheet** | Colin Duquesnoy | github.com/ColinDuquesnoy/QDarkStyleSheet | CC-BY 4.0 |
| **DarkStyle** | Juergen Skrotzky | github.com/Jorgen-VikingGod/Qt-Frameless-Window-DarkStyle | MIT |
| **QHexView** | Victor Anjin | github.com/virinext/QHexView | MIT |
| **ExprTk** | Arash Partow | partow.net/programming/exprtk | MIT |

Sources: [README:79-101]()

### License Compliance

The README [README:18-28]() clarifies the overall licensing:

- **Individual files**: Some are GPLv2+, some GPLv3+, some MIT
- **Combined work**: Licensed as GPLv3+ (most restrictive license)
- **Reason**: Links against GPLv3+ libraries (e.g., libsigrokdecode)

This ensures license compatibility while preserving attribution for individual contributions under more permissive licenses.

Sources: [README:18-45]()