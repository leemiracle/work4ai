<!-- source: DeepWiki mcp.deepwiki.com · repo sigrokproject/pulseview · page 2 Getting Started · fetched 2026-11-16 -->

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

