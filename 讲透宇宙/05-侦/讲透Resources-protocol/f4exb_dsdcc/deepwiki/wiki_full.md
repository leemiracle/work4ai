# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Readme.md](Readme.md)
- [debian/manpage.xml.ex](debian/manpage.xml.ex)
- [debian/watch.ex](debian/watch.ex)
- [dsd_decoder.cpp](dsd_decoder.cpp)
- [dsd_main.cpp](dsd_main.cpp)
- [dsd_opts.cpp](dsd_opts.cpp)
- [dsd_opts.h](dsd_opts.h)
- [messagefile.md](messagefile.md)

</details>



## Purpose and Scope

DSDcc is a C++ library and command-line tool for decoding digital radio signals. It provides a complete rewrite of the original DSD (Digital Speech Decoder) project with a focus on modular design and library integration. The system can decode multiple digital radio protocols including DMR/MOTOTRBO, D-Star, dPMR, YSF (Yaesu System Fusion), and NXDN.

This document covers the high-level architecture and core components of the dsdcc system. For details about specific protocols, see [Digital Radio Protocols](#3). For information about using the command-line tool, see [Command-Line Tool (dsdccx)](#5.1). For library integration guidance, see [Library Integration](#5.2).

## System Architecture

The dsdcc system follows a layered architecture with the `DSDDecoder` class serving as the central orchestrator. The system processes raw audio samples through a pipeline that includes synchronization, protocol detection, frame decoding, and audio output.

```mermaid
graph TB
    subgraph "Application Layer"
        dsdccx["dsdccx Executable"]
        CLI["Command Line Interface<br/>File I/O, Options"]
    end
    
    subgraph "Core Library (libdsdcc)"
        DSDDecoder["DSDDecoder<br/>Central Orchestrator"]
        DSDSymbol["DSDSymbol<br/>Sample Processing"]
        DSDState["DSDState<br/>Runtime State"]
        DSDOpts["DSDOpts<br/>Configuration"]
        DSDLogger["DSDLogger<br/>Logging System"]
    end
    
    subgraph "Protocol Decoders"
        DSDDMR["DSDDMR<br/>DMR Protocol"]
        DSDNXDN["DSDNXDN<br/>NXDN Protocol"]
        DSDdPMR["DSDdPMR<br/>dPMR Protocol"]
        DSDDstar["DSDDstar<br/>D-Star Protocol"]
        DSDYSF["DSDYSF<br/>YSF Protocol"]
    end
    
    subgraph "Signal Processing"
        DSDFilters["DSDFilters<br/>Digital Filters"]
        DSDSync["DSDSync<br/>Sync Detection"]
        Viterbi["Viterbi Decoders<br/>Error Correction"]
    end
    
    subgraph "Audio Output"
        DSDMBEDecoder["DSDMBEDecoder<br/>Voice Decoder"]
        DSDUpsampler["DSDUpsampler<br/>Audio Processing"]
    end
    
    dsdccx --> CLI
    CLI --> DSDDecoder
    DSDDecoder --> DSDSymbol
    DSDDecoder --> DSDState
    DSDDecoder --> DSDOpts
    DSDDecoder --> DSDLogger
    
    DSDDecoder --> DSDDMR
    DSDDecoder --> DSDNXDN
    DSDDecoder --> DSDdPMR
    DSDDecoder --> DSDDstar
    DSDDecoder --> DSDYSF
    
    DSDSymbol --> DSDFilters
    DSDSymbol --> DSDSync
    
    DSDDMR --> Viterbi
    DSDNXDN --> Viterbi
    DSDdPMR --> Viterbi
    DSDDstar --> Viterbi
    DSDYSF --> Viterbi
    
    DSDDecoder --> DSDMBEDecoder
    DSDMBEDecoder --> DSDUpsampler
```

Sources: [dsd_decoder.cpp:28-54](), [dsd_main.cpp:174-175](), [Readme.md:88-99]()

## Core Components

### DSDDecoder Class

The `DSDDecoder` class is the central component that orchestrates the entire decoding process. It implements a finite state machine that transitions between different processing states based on detected synchronization patterns.

```mermaid
stateDiagram-v2
    [*] --> DSDLookForSync
    
    DSDLookForSync --> DSDSyncFound : "Sync Pattern Detected"
    DSDSyncFound --> DSDprocessDMRvoice : "DMR Voice Sync"
    DSDSyncFound --> DSDprocessDMRdata : "DMR Data Sync"
    DSDSyncFound --> DSDprocessDSTAR : "D-Star Sync"
    DSDSyncFound --> DSDprocessNXDN : "NXDN Sync"
    DSDSyncFound --> DSDprocessDPMR : "dPMR Sync"
    DSDSyncFound --> DSDprocessYSF : "YSF Sync"
    
    DSDprocessDMRvoice --> DSDLookForSync : "Frame Complete"
    DSDprocessDMRdata --> DSDLookForSync : "Frame Complete"
    DSDprocessDSTAR --> DSDLookForSync : "Frame Complete"
    DSDprocessNXDN --> DSDLookForSync : "Frame Complete"
    DSDprocessDPMR --> DSDLookForSync : "Frame Complete"
    DSDprocessYSF --> DSDLookForSync : "Frame Complete"
    
    DSDLookForSync --> DSDLookForSync : "Continue Searching"
```

The decoder maintains key state information including current FSM state, synchronization type, data rate, and signal format. Key methods include:

- `run(short sample)` - Main processing method that accepts new samples
- `getFrameSync()` - Detects and identifies sync patterns for different protocols
- `processFrameInit()` - Initializes protocol-specific processing based on detected sync
- `resetFrameSync()` - Resets the sync detection engine

Sources: [dsd_decoder.cpp:28-50](), [dsd_decoder.cpp:335-424](), [dsd_decoder.cpp:600-631]()

### Signal Processing Pipeline

The signal processing begins with the `DSDSymbol` class, which converts raw audio samples into digital symbols through filtering, synchronization, and digitization.

```mermaid
flowchart LR
    RawSamples["Raw Audio Samples<br/>S16LE @ 48kS/s"] --> DSDSymbol["DSDSymbol::pushSample()"]
    DSDSymbol --> Filtering["Digital Filtering<br/>DSDFilters"]
    Filtering --> Sync["Symbol Synchronization<br/>PLL & Zero Crossing"]
    Sync --> Digitize["Symbol Digitization<br/>FSK Demodulation"]
    Digitize --> DSDDecoder["DSDDecoder::run()"]
    DSDDecoder --> ProtocolDecode["Protocol-Specific<br/>Frame Processing"]
    ProtocolDecode --> VoiceFrames["Voice Frames<br/>MBE/AMBE Data"]
    ProtocolDecode --> ControlData["Control Data<br/>IDs, Status, GPS"]
    VoiceFrames --> DSDMBEDecoder["DSDMBEDecoder"]
    DSDMBEDecoder --> AudioOutput["PCM Audio Output<br/>8kS/s or 48kS/s"]
```

The `DSDSymbol` class processes samples at different rates based on the configured data rate:
- 2400 baud: 20 samples per symbol
- 4800 baud: 10 samples per symbol  
- 9600 baud: 5 samples per symbol

Sources: [dsd_decoder.cpp:310-333](), [dsd_decoder.cpp:359-423]()

## Protocol Support

DSDcc supports multiple digital radio protocols through dedicated decoder classes. Each protocol decoder inherits common functionality while implementing protocol-specific frame processing logic.

| Protocol | Class | Data Rate | Description |
|----------|-------|-----------|-------------|
| DMR/MOTOTRBO | `DSDDMR` | 4800 baud | ETSI two-slot TDMA standard |
| D-Star | `DSDDstar` | 4800 baud | Icom digital voice standard |
| dPMR | `DSDdPMR` | 2400 baud | ETSI narrowband FDMA standard |
| YSF | `DSDYSF` | 4800 baud | Yaesu System Fusion |
| NXDN | `DSDNXDN` | 2400/4800 baud | NXDN48/NXDN96 protocols |

The protocol selection is controlled through the `DSDOpts` configuration object, which contains frame type enable flags such as `frame_dmr`, `frame_dstar`, `frame_dpmr`, etc.

Sources: [dsd_decoder.cpp:129-173](), [dsd_opts.h:45-53](), [Readme.md:34-38]()

## Audio Processing

Audio output is handled by the `DSDMBEDecoder` class, which processes MBE (Multi-Band Excitation) voice frames into PCM audio. The system supports multiple output configurations:

- **mbelib Integration**: Software-based voice decoding using the mbelib library
- **SerialDV Support**: Hardware-based decoding using DVSI AMBE3000 devices (e.g., ThumbDV)
- **Raw MBE Output**: Export of raw MBE frames for external processing

The `DSDUpsampler` class provides optional upsampling from the native 8kS/s rate to 48kS/s for compatibility with audio systems that require higher sample rates.

Sources: [dsd_main.cpp:439-450](), [dsd_decoder.cpp:222-250](), [Readme.md:23-26]()

## Integration Points

### Library Interface

The libdsdcc library is designed for integration into larger applications through a push-based sample processing model. Key integration points include:

- **Sample Input**: `DSDDecoder::run(short sample)` method accepts S16LE samples at 48kS/s
- **Audio Output**: `getAudio1()` and `getAudio2()` methods provide decoded audio buffers
- **Status Information**: `formatStatusText()` provides protocol-specific status information
- **Configuration**: `DSDOpts` object controls decoder behavior and protocol selection

### Command-Line Tool

The `dsdccx` executable provides a file-based interface for integration with shell commands and scripts. It supports:

- Input from files, stdin, or named pipes
- Output to files, stdout, or named pipes  
- Configurable protocol selection and decoder options
- Status message logging to files for monitoring and analysis

Sources: [dsd_main.cpp:167-631](), [Readme.md:104-123]()

---

# Page: Project Structure and Build System

# Project Structure and Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake/Modules/FindLibMbe.cmake](cmake/Modules/FindLibMbe.cmake)
- [cmake/Modules/FindSerialDV.cmake](cmake/Modules/FindSerialDV.cmake)
- [doublebuffer.h](doublebuffer.h)

</details>



This page documents the CMake-based build system of dsdcc, the source code organization, and how the library and executable targets are constructed. For information about using the built library in applications, see [Library Integration](#5.2). For details about the command-line tool usage, see [Command-Line Tool (dsdccx)](#5.1).

## Overview

The dsdcc project is organized as a CMake-based C++ library with an optional command-line tool. The build system creates two primary targets: a shared library (`libdsdcc.so`) containing the core decoding functionality, and an executable tool (`dsdccx`) that provides a command-line interface to the library.

## Build System Architecture

The project uses CMake 3.1.0 or later with C++11 standard compliance. The main build configuration is defined in the root `CMakeLists.txt` file, which orchestrates the compilation of approximately 30 source files into cohesive build targets.

### Build System Structure

```mermaid
graph TB
    CMAKE["CMakeLists.txt"] --> LIBDSDCC["libdsdcc.so"]
    CMAKE --> DSDCCX["dsdccx executable"]
    CMAKE --> PKGCONFIG["libdsdcc.pc"]
    CMAKE --> HEADERS["Header installation"]
    
    FINDMBE["FindLibMbe.cmake"] --> CMAKE
    FINDSERIAL["FindSerialDV.cmake"] --> CMAKE
    
    LIBDSDCC --> DSDCCX
    
    subgraph "Optional Dependencies"
        MBELIB["mbelib"]
        SERIALDV["SerialDV"]
    end
    
    MBELIB -.-> LIBDSDCC
    SERIALDV -.-> LIBDSDCC
```

**Sources:** [CMakeLists.txt:1-227](), [cmake/Modules/FindLibMbe.cmake:1-28](), [cmake/Modules/FindSerialDV.cmake:1-28]()

### Version and Package Configuration

The project version is defined as `1.9.0` with semantic versioning components stored in separate CMake variables:

| Variable | Value | Purpose |
|----------|-------|---------|
| `MAJOR_VERSION` | 1 | Library ABI compatibility |
| `MINOR_VERSION` | 9 | Feature additions |
| `PATCH_VERSION` | 0 | Bug fixes |
| `PACKAGE` | libdsdcc | Package name |

**Sources:** [CMakeLists.txt:5-10]()

## Source Code Organization

The codebase is organized into logical modules based on functionality, with each digital radio protocol having dedicated source files alongside core infrastructure components.

### Source File Categories

```mermaid
graph TB
    subgraph "Core Infrastructure"
        DECODER["dsd_decoder.cpp"]
        STATE["dsd_state.cpp"]
        SYMBOL["dsd_symbol.cpp"]
        FILTERS["dsd_filters.cpp"]
        LOGGER["dsd_logger.cpp"]
        OPTS["dsd_opts.cpp"]
        SYNC["dsd_sync.cpp"]
    end
    
    subgraph "Protocol Implementations"
        DMR["dmr.cpp"]
        NXDN["nxdn.cpp"]
        DPMR["dpmr.cpp"]
        DSTAR["dstar.cpp"]
        YSF["ysf.cpp"]
    end
    
    subgraph "Signal Processing"
        FEC["fec.cpp"]
        VITERBI["viterbi.cpp"]
        VITERBI3["viterbi3.cpp"]
        VITERBI5["viterbi5.cpp"]
        CRC["crc.cpp"]
        PHASELOCK["phaselock.cpp"]
    end
    
    subgraph "Audio Processing"
        MBE["dsd_mbe.cpp"]
        UPSAMPLE["dsd_upsample.cpp"]
        MBEFEC["mbefec.cpp"]
    end
    
    subgraph "Utility Components"
        DESCRAMBLE["descramble.cpp"]
        PN["pn.cpp"]
        LOCATOR["locator.cpp"]
        TIMEUTIL["timeutil.cpp"]
    end
    
    subgraph "Application"
        MAIN["dsd_main.cpp"]
    end
```

**Sources:** [CMakeLists.txt:67-97]()

### Protocol-Specific Components

Each digital radio protocol has dedicated source files containing protocol-specific frame processing logic:

| Protocol | Source Files | Purpose |
|----------|-------------|---------|
| DMR | `dmr.cpp`, `dmr.h` | DMR frame processing and CACH decoding |
| NXDN | `nxdn.cpp`, `nxdnconvolution.cpp`, `nxdncrc.cpp`, `nxdnmessage.cpp` | NXDN frame processing with dedicated FEC |
| dPMR | `dpmr.cpp`, `dpmr.h` | dPMR frame processing |
| D-Star | `dstar.cpp`, `dstar.h` | D-Star frame processing |
| YSF | `ysf.cpp`, `ysf.h` | YSF frame processing |

**Sources:** [CMakeLists.txt:69,78-84]()

## Dependencies and Optional Features

The build system supports optional dependencies that enhance functionality when available. These dependencies are detected using custom CMake modules and conditionally compiled based on availability.

### Dependency Detection

```mermaid
graph TB
    CMAKE["CMakeLists.txt"] --> FINDMBE["FindLibMbe.cmake"]
    CMAKE --> FINDSERIAL["FindSerialDV.cmake"]
    
    FINDMBE --> MBELIB_FOUND{"LIBMBE_FOUND"}
    FINDSERIAL --> SERIALDV_FOUND{"LIBSERIALDV_FOUND"}
    
    MBELIB_FOUND -->|Yes| DEFINE_MBELIB["add_definitions(-DDSD_USE_MBELIB)"]
    SERIALDV_FOUND -->|Yes| DEFINE_SERIALDV["add_definitions(-DDSD_USE_SERIALDV)"]
    
    DEFINE_MBELIB --> LINK_MBELIB["target_link_libraries(dsdcc ${LIBMBE_LIBRARY})"]
    DEFINE_SERIALDV --> LINK_SERIALDV["target_link_libraries(dsdcc ${LIBSERIALDV_LIBRARY})"]
```

**Sources:** [CMakeLists.txt:57-66,164-170]()

### Optional Dependencies

| Dependency | Purpose | CMake Variable | Preprocessor Define |
|------------|---------|----------------|-------------------|
| mbelib | Voice codec library for MBE/AMBE decoding | `USE_MBELIB` | `DSD_USE_MBELIB` |
| SerialDV | Hardware AMBE vocoder support | `LIBSERIALDV_FOUND` | `DSD_USE_SERIALDV` |

**Sources:** [CMakeLists.txt:57-65]()

## Build Targets

The CMake configuration produces multiple build artifacts designed for different use cases.

### Primary Build Targets

```mermaid
graph TB
    subgraph "Source Files"
        SOURCES["dsdcc_SOURCES<br/>~30 .cpp files"]
        HEADERS["dsdcc_HEADERS<br/>~30 .h files"]
        MAIN_SRC["dsd_main.cpp"]
    end
    
    subgraph "Build Targets"
        LIBDSDCC["libdsdcc.so<br/>Shared Library<br/>SOVERSION=1"]
        DSDCCX["dsdccx<br/>Executable Tool"]
        PKGCONFIG["libdsdcc.pc<br/>pkg-config file"]
    end
    
    subgraph "Installation"
        LIB_INSTALL["${CMAKE_INSTALL_LIBDIR}/"]
        BIN_INSTALL["bin/"]
        INCLUDE_INSTALL["include/dsdcc/"]
        PC_INSTALL["lib/pkgconfig/"]
    end
    
    SOURCES --> LIBDSDCC
    HEADERS --> INCLUDE_INSTALL
    MAIN_SRC --> DSDCCX
    LIBDSDCC --> DSDCCX
    LIBDSDCC --> LIB_INSTALL
    DSDCCX --> BIN_INSTALL
    PKGCONFIG --> PC_INSTALL
```

**Sources:** [CMakeLists.txt:159-227]()

### Build Options

The build system provides several configuration options:

| Option | Default | Purpose |
|--------|---------|---------|
| `BUILD_TOOL` | ON | Build the `dsdccx` command-line tool |
| `USE_MBELIB` | User-defined | Enable mbelib support |
| `BUILD_TYPE` | Release | Build configuration (Release/Debug/etc.) |

**Sources:** [CMakeLists.txt:12,44-55,183-194]()

### Compiler Configuration

The build system enforces C++11 standard compliance and applies appropriate compiler flags:

```cmake
set(CMAKE_CXX_STANDARD 11)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} -Wall -Wextra -fmax-errors=10 -O2 -ffast-math -ftree-vectorize")
```

**Sources:** [CMakeLists.txt:14-37]()

## Installation and Packaging

The build system provides comprehensive installation targets and pkg-config support for easy integration with other projects.

### Installation Layout

| Component | Destination | Purpose |
|-----------|-------------|---------|
| `libdsdcc.so` | `${CMAKE_INSTALL_LIBDIR}` | Shared library |
| `dsdccx` | `bin/` | Command-line tool |
| Header files | `include/dsdcc/` | Development headers |
| `libdsdcc.pc` | `lib/pkgconfig/` | pkg-config metadata |

The pkg-config file enables other projects to easily discover and link against libdsdcc using standard build tools.

**Sources:** [CMakeLists.txt:196-227]()

---

# Page: Development History

# Development History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG](CHANGELOG)
- [debian/changelog](debian/changelog)

</details>



This document traces the evolution of the dsdcc library from its initial Debian packaging through its major feature additions and technical improvements. It covers the development timeline, major milestones, and the incremental enhancement of digital radio protocol support and signal processing capabilities.

For information about the current project structure and build system, see [Project Structure and Build System](#1.1). For details about individual protocol implementations, see [Digital Radio Protocols](#3).

## Development Timeline Overview

The dsdcc project has evolved through systematic feature additions and improvements from version 1.6.0 (January 2017) to version 1.9.0 (July 2020). The development demonstrates a progression from basic digital signal decoding to a comprehensive multi-protocol digital radio decoder with advanced signal processing capabilities.

```mermaid
timeline
    title "DSDcc Development Timeline"
    
    section 2017
        Jan 2017 : v1.6.0 Initial Debian Release
                 : Code refactoring
                 : Traffic control logging
                 : Geographical position support
        
        May 2017 : v1.7.0 PLL Implementation
                 : Symbol synchronization tracking
                 : Segfault fixes
        
        May 2017 : v1.7.1 PLL Optimization
                 : Optional PLL control
                 : YSF FICH fixes
        
        May 2017 : v1.7.2 Compiler Warnings
                 : Code quality improvements
        
        Dec 2017 : v1.7.3 Audio Filtering
                 : High pass filter implementation
    
    section 2018
        Jan 2018 : v1.7.4 Filter Tuning
                 : 240 Hz cutoff adjustment
        
        Mar 2018 : v1.7.5 DMR Negative
                 : DMR polarity handling
        
        Apr 2018 : v1.7.6 Audio Upsampling
                 : Multi-rate upsampling support
        
        Apr 2018 : v1.7.7 DMR Reversion
                 : DMR negative implementation reverted
        
        Jun 2018 : v1.8.0 NXDN Support
                 : Major protocol addition
        
        Jun 2018 : v1.8.1-1.8.2 Stability
                 : Filter enhancements
                 : Compilation fixes
        
        Jun 2018 : v1.8.3 NXDN Enhancement
                 : Full rate (EFR) support
        
        Dec 2018 : v1.8.4 NXDN Completion
                 : RTCH-C frame support
                 : MSVC compatibility
    
    section 2020
        Jul 2020 : v1.9.0 Sync Tolerance
                 : Mismatched symbol handling
                 : DMR BP optimization
```

Sources: [debian/changelog:1-98](), [CHANGELOG:1-98]()

## Major Version Milestones

### Version 1.6.0: Foundation Release (January 2017)

This marked the first formal Debian package release, establishing the project's public interface and basic architecture. Key foundational elements included:

- **Code Refactoring**: Complete restructuring from version 1.5.5 with interface changes
- **Traffic Control Logging**: Implementation of formatted message logging for control information
- **Geographical Positioning**: Addition of user position specification capabilities

### Version 1.7.x Series: Signal Processing Enhancements (2017-2018)

The 1.7.x series focused on improving signal processing reliability and audio quality:

```mermaid
graph TB
    subgraph "Signal Processing Evolution"
        PLL["PLL Implementation<br/>v1.7.0"]
        PLL_OPT["Optional PLL Control<br/>v1.7.1"]
        AUDIO_FILTER["Audio High Pass Filter<br/>v1.7.3"]
        FILTER_TUNE["Filter Cutoff Tuning<br/>v1.7.4"]
        UPSAMPLE["Multi-rate Upsampling<br/>v1.7.6"]
    end
    
    subgraph "DMR Protocol Experiments"
        DMR_NEG["DMR Negative Implementation<br/>v1.7.5"]
        DMR_REVERT["DMR Negative Reversion<br/>v1.7.7"]
    end
    
    subgraph "Code Quality"
        WARNINGS["Compiler Warning Fixes<br/>v1.7.2"]
        CPPCHECK["Cppcheck Integration<br/>v1.7.0"]
        SEGFAULT["Segfault Prevention<br/>v1.7.0"]
    end
    
    PLL --> PLL_OPT
    PLL_OPT --> AUDIO_FILTER
    AUDIO_FILTER --> FILTER_TUNE
    FILTER_TUNE --> UPSAMPLE
    
    DMR_NEG --> DMR_REVERT
    
    WARNINGS --> CPPCHECK
    CPPCHECK --> SEGFAULT
```

Sources: [debian/changelog:39-87](), [CHANGELOG:39-87]()

### Version 1.8.x Series: Protocol Expansion (2018)

The 1.8.x series represented a major expansion in protocol support with the addition of NXDN:

- **v1.8.0**: Complete NXDN protocol implementation
- **v1.8.1**: High pass filter enhancements for improved audio quality
- **v1.8.2**: Compilation error fixes for broader platform support
- **v1.8.3**: NXDN full rate (EFR) support addition
- **v1.8.4**: NXDN RTCH-C frame support and MSVC compatibility

### Version 1.9.0: Robustness Improvements (2020)

The latest major release focused on improving decoder robustness:

- **Sync Tolerance**: Implementation of mismatched symbol tolerance in sync sequences
- **DMR BP Optimization**: Refined DMR Burst Position processing to 49-bit data segments

Sources: [debian/changelog:1-6](), [CHANGELOG:1-6]()

## Feature Evolution by Category

### Protocol Support Evolution

```mermaid
graph LR
    subgraph "Protocol Timeline"
        EXISTING["Pre-1.6.0<br/>DMR, D-Star, YSF, dPMR<br/>Basic Support"]
        YSF_FIX["v1.7.1<br/>YSF FICH<br/>Improvements"]
        NXDN_BASE["v1.8.0<br/>NXDN<br/>Implementation"]
        NXDN_EFR["v1.8.3<br/>NXDN EFR<br/>Full Rate"]
        NXDN_RTCH["v1.8.4<br/>NXDN RTCH-C<br/>Frame Support"]
        SYNC_TOL["v1.9.0<br/>All Protocols<br/>Sync Tolerance"]
    end
    
    EXISTING --> YSF_FIX
    YSF_FIX --> NXDN_BASE
    NXDN_BASE --> NXDN_EFR
    NXDN_EFR --> NXDN_RTCH
    NXDN_RTCH --> SYNC_TOL
```

Sources: [debian/changelog:10-78](), [CHANGELOG:10-78]()

### Signal Processing Enhancements

The signal processing capabilities evolved through systematic improvements:

| Version | Enhancement | Technical Impact |
|---------|-------------|------------------|
| 1.7.0 | PLL Implementation | Symbol synchronization tracking |
| 1.7.1 | Optional PLL | Performance optimization control |
| 1.7.3 | Audio High Pass Filter | Improved audio quality with mbelib |
| 1.7.4 | Filter Cutoff Tuning | Optimized 240 Hz @ -3dB response |
| 1.7.6 | Multi-rate Upsampling | Support for 2x, 3x, 4x, 5x upsampling |
| 1.8.1 | Filter Enhancement | Improved high pass filter implementation |
| 1.9.0 | Sync Tolerance | Robust sync pattern detection |

### Audio Processing Development

Audio processing capabilities expanded significantly:

```mermaid
flowchart TD
    subgraph "Audio Processing Evolution"
        BASIC["Basic Audio Output<br/>Pre-1.7.3"]
        HPF["High Pass Filter<br/>v1.7.3"]
        HPF_TUNE["Filter Tuning<br/>240 Hz @ -3dB<br/>v1.7.4"]
        UPSAMPLE["Multi-rate Upsampling<br/>2x, 3x, 4x, 5x<br/>v1.7.6"]
        HPF_ENH["Filter Enhancement<br/>v1.8.1"]
    end
    
    BASIC --> HPF
    HPF --> HPF_TUNE
    HPF_TUNE --> UPSAMPLE
    UPSAMPLE --> HPF_ENH
```

Sources: [debian/changelog:29-67](), [CHANGELOG:29-67]()

## Technical Debt and Maintenance

### Code Quality Initiatives

The project demonstrates consistent attention to code quality and maintainability:

- **v1.7.0**: Integration of cppcheck static analysis and Eclipse IDE fixes
- **v1.7.2**: Activation of compiler warnings with corresponding fixes
- **v1.8.4**: MSVC compatibility improvements for Windows platform support

### Experimental Features and Reversions

The development history shows careful experimentation with features:

- **v1.7.5**: DMR negative implementation attempted
- **v1.7.7**: DMR negative implementation reverted, indicating thorough testing and quality control

### Platform Compatibility

Progressive improvement in platform support:

- **v1.6.0**: Initial Debian package support
- **v1.8.2**: Compilation error fixes for broader compatibility
- **v1.8.4**: MSVC compatibility for Windows development

Sources: [debian/changelog:21-87](), [CHANGELOG:21-87]()

## Current State and Development Patterns

### Release Cadence

The project shows active development with focused release cycles:

- **2017**: 5 releases focusing on signal processing infrastructure
- **2018**: 5 releases emphasizing protocol expansion and stability
- **2020**: 1 major release focusing on robustness improvements

### Feature Development Approach

The development pattern demonstrates:

1. **Incremental Enhancement**: Small, focused improvements in each release
2. **Protocol-Centric Development**: Major versions often centered on protocol additions
3. **Quality Assurance**: Reversions and fixes show thorough testing processes
4. **Cross-Platform Considerations**: Ongoing attention to compilation and compatibility

### Architecture Stability

The project shows mature architecture with:

- **Interface Stability**: Limited interface changes since v1.6.0 refactoring
- **Modular Enhancement**: Features added without major structural changes
- **Backward Compatibility**: Careful attention to maintaining existing functionality

Sources: [debian/changelog:1-98](), [CHANGELOG:1-98]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dsd_decoder.cpp](dsd_decoder.cpp)
- [dsd_decoder.h](dsd_decoder.h)
- [dsd_state.cpp](dsd_state.cpp)
- [dsd_state.h](dsd_state.h)

</details>



## Purpose and Scope

This document details the central orchestration layer of the dsdcc system, focusing on the `DSDDecoder` class that coordinates all digital signal decoding operations. The `DSDDecoder` serves as the main entry point and state machine controller that manages the entire decoding pipeline from raw audio samples to protocol-specific processing.

For information about signal processing details, see [Signal Processing Pipeline](#2.1). For protocol-specific decoding implementations, see [Digital Radio Protocols](#3).

## Central DSDDecoder Class

The `DSDDecoder` class in [dsd_decoder.h:38-337]() is the core orchestrator that implements a finite state machine to coordinate all decoding operations. It maintains instances of all protocol decoders and manages the overall system state.

### Key Responsibilities

| Component | Purpose | Code Location |
|-----------|---------|---------------|
| **State Machine** | Controls decoding flow through FSM states | [dsd_decoder.cpp:361-422]() |
| **Sync Detection** | Identifies frame sync patterns for different protocols | [dsd_decoder.cpp:600-1131]() |
| **Protocol Routing** | Dispatches processing to appropriate protocol decoder | [dsd_decoder.cpp:426-598]() |
| **Audio Management** | Coordinates MBE voice decoding for output | [dsd_decoder.h:314-316]() |
| **Configuration** | Manages decode modes, data rates, and options | [dsd_decoder.cpp:111-220]() |

```mermaid
graph TB
    subgraph "DSDDecoder Core"
        FSM["DSDFSMState m_fsmState<br/>State Machine Controller"]
        SYNC["getFrameSync()<br/>Sync Pattern Detection"]
        INIT["processFrameInit()<br/>Protocol Dispatcher"]
        RUN["run(short sample)<br/>Main Processing Loop"]
    end
    
    subgraph "Protocol Decoders"
        DMR["DSDDMR m_dsdDMR"]
        NXDN["DSDNXDN m_dsdNXDN"]
        DSTAR["DSDDstar m_dsdDstar"]
        YSF["DSDYSF m_dsdYSF"]
        DPMR["DSDdPMR m_dsdDPMR"]
    end
    
    subgraph "Support Systems"
        SYMBOL["DSDSymbol m_dsdSymbol<br/>Sample Processing"]
        STATE["DSDState m_state<br/>System State"]
        LOGGER["DSDLogger m_dsdLogger<br/>Logging System"]
        MBE1["DSDMBEDecoder m_mbeDecoder1"]
        MBE2["DSDMBEDecoder m_mbeDecoder2"]
    end
    
    RUN --> FSM
    FSM --> SYNC
    SYNC --> INIT
    INIT --> DMR
    INIT --> NXDN
    INIT --> DSTAR
    INIT --> YSF
    INIT --> DPMR
    
    RUN --> SYMBOL
    FSM --> STATE
    FSM --> LOGGER
    INIT --> MBE1
    INIT --> MBE2
```

**Sources:** [dsd_decoder.h:38-337](), [dsd_decoder.cpp:28-50]()

## Finite State Machine Architecture

The decoder implements a comprehensive FSM with states defined in the `DSDFSMState` enumeration [dsd_decoder.h:79-101](). The main processing loop in `run()` [dsd_decoder.cpp:335-424]() orchestrates state transitions based on sync detection and protocol-specific processing requirements.

### State Machine Flow

```mermaid
stateDiagram-v2
    [*] --> DSDLookForSync : "Initial State"
    
    DSDLookForSync --> DSDLookForSync : "getFrameSync() returns -2<br/>(still searching)"
    DSDLookForSync --> DSDLookForSync : "getFrameSync() returns -1<br/>(invalid sync, reset)"
    DSDLookForSync --> DSDSyncFound : "getFrameSync() returns >=0<br/>(valid sync found)"
    
    DSDSyncFound --> DSDprocessDMRvoice : "DMR Voice Sync<br/>processFrameInit()"
    DSDSyncFound --> DSDprocessDMRdata : "DMR Data Sync"
    DSDSyncFound --> DSDprocessDMRvoiceMS : "DMR Voice MS Sync"
    DSDSyncFound --> DSDprocessDMRdataMS : "DMR Data MS Sync"
    DSDSyncFound --> DSDprocessDSTAR : "D-Star Voice Sync"
    DSDSyncFound --> DSDprocessDSTAR_HD : "D-Star Header Sync"
    DSDSyncFound --> DSDprocessNXDN : "NXDN Sync"
    DSDSyncFound --> DSDprocessDPMR : "dPMR Sync"
    DSDSyncFound --> DSDprocessYSF : "YSF Sync"
    
    DSDprocessDMRvoice --> DSDprocessDMRvoice : "Continue Processing"
    DSDprocessDMRdata --> DSDprocessDMRdata : "Continue Processing"
    DSDprocessDMRvoiceMS --> DSDprocessDMRvoiceMS : "Continue Processing"
    DSDprocessDMRdataMS --> DSDprocessDMRdataMS : "Continue Processing"
    DSDprocessDSTAR --> DSDprocessDSTAR : "Continue Processing"
    DSDprocessDSTAR_HD --> DSDprocessDSTAR_HD : "Continue Processing"
    DSDprocessNXDN --> DSDprocessNXDN : "Continue Processing"
    DSDprocessDPMR --> DSDprocessDPMR : "Continue Processing"
    DSDprocessYSF --> DSDprocessYSF : "Continue Processing"
    
    DSDprocessDMRvoice --> DSDLookForSync : "Frame Complete/Timeout"
    DSDprocessDMRdata --> DSDLookForSync : "Frame Complete/Timeout"
    DSDprocessDMRvoiceMS --> DSDLookForSync : "Frame Complete/Timeout"
    DSDprocessDMRdataMS --> DSDLookForSync : "Frame Complete/Timeout"
    DSDprocessDSTAR --> DSDLookForSync : "Frame Complete/Timeout"
    DSDprocessDSTAR_HD --> DSDLookForSync : "Frame Complete/Timeout"
    DSDprocessNXDN --> DSDLookForSync : "Frame Complete/Timeout"
    DSDprocessDPMR --> DSDLookForSync : "Frame Complete/Timeout"
    DSDprocessYSF --> DSDLookForSync : "Frame Complete/Timeout"
```

**Sources:** [dsd_decoder.cpp:361-422](), [dsd_decoder.h:79-101]()

### Sync Detection Process

The `getFrameSync()` method [dsd_decoder.cpp:600-1131]() implements a comprehensive sync pattern matching system that identifies different digital radio protocols:

| Sync Type | Code Reference | Protocol |
|-----------|----------------|----------|
| `DSDSyncDMRDataP/MS` | [dsd_decoder.cpp:773-813]() | DMR Data Frames |
| `DSDSyncDMRVoiceP/MS` | [dsd_decoder.cpp:815-855]() | DMR Voice Frames |
| `DSDSyncDStarP/N` | [dsd_decoder.cpp:1044-1075]() | D-Star Voice |
| `DSDSyncDStarHeaderP/N` | [dsd_decoder.cpp:1076-1107]() | D-Star Headers |
| `DSDSyncNXDNP/N` | [dsd_decoder.cpp:896-1021]() | NXDN Protocol |
| `DSDSyncDPMR` | [dsd_decoder.cpp:1025-1040]() | dPMR Protocol |
| `DSDSyncYSF` | [dsd_decoder.cpp:754-769]() | YSF Protocol |

**Sources:** [dsd_decoder.cpp:600-1131](), [dsd_decoder.h:103-131]()

## State Management System

The `DSDState` class [dsd_state.h:30-71]() maintains the runtime state of the decoder, including current frame information, protocol-specific data, and processing buffers.

### State Components

```mermaid
graph TB
    subgraph "DSDState Members"
        FRAME["Frame State<br/>ftype[16], fsubtype[16]<br/>symbolcnt, carrier"]
        PROTOCOL["Protocol Data<br/>lasttg, lastsrc, nac<br/>currentslot"]
        BUFFERS["Processing Buffers<br/>maxbuf[1024], minbuf[1024]<br/>output_buffer"]
        CRYPTO["Encryption Info<br/>algid[9], keyid[17]<br/>p25kid"]
        DISPLAY["Display Data<br/>slot0light[27], slot1light[27]"]
    end
    
    subgraph "DSDDecoder State Control"
        RESET["resetFrameSync()<br/>State Reset"]
        NOCARRIER["noCarrier()<br/>Idle State"]
        FORMAT["formatStatusText()<br/>Status Display"]
    end
    
    RESET --> FRAME
    RESET --> PROTOCOL
    NOCARRIER --> FRAME
    NOCARRIER --> PROTOCOL
    NOCARRIER --> DISPLAY
    FORMAT --> DISPLAY
    FORMAT --> PROTOCOL
```

**Sources:** [dsd_state.h:30-71](), [dsd_decoder.cpp:1133-1210]()

## Configuration and Control Interface

The `DSDDecoder` provides comprehensive configuration through methods that control decoding behavior, audio processing, and protocol selection:

### Decode Mode Configuration

The `setDecodeMode()` method [dsd_decoder.cpp:111-220]() enables/disables specific protocol decoders and automatically configures appropriate data rates:

| Mode | Data Rate | Enabled Protocols |
|------|-----------|-------------------|
| `DSDDecodeAuto` | Variable | All protocols based on detected rate |
| `DSDDecodeDMR` | 4800 baud | DMR/MOTOTRBO |
| `DSDDecodeNXDN48` | 2400 baud | NXDN 2400 baud |
| `DSDDecodeNXDN96` | 4800 baud | NXDN 4800 baud |
| `DSDDecodeDPMR` | 2400 baud | dPMR Tier 1/2 |
| `DSDDecodeYSF` | 4800 baud | Yaesu System Fusion |

### Audio and Processing Control

| Configuration Method | Purpose | Code Reference |
|---------------------|---------|----------------|
| `setAudioGain()` | Configure MBE decoder gain | [dsd_decoder.cpp:222-250]() |
| `setUpsampling()` | Set audio upsampling factor | [dsd_decoder.cpp:265-278]() |
| `setStereo()` | Enable stereo audio output | [dsd_decoder.cpp:280-284]() |
| `setTDMAStereo()` | Configure TDMA slot stereo separation | [dsd_decoder.cpp:1198-1210]() |
| `enableCosineFiltering()` | Enable/disable filtering | [dsd_decoder.cpp:292-296]() |

**Sources:** [dsd_decoder.cpp:111-333](), [dsd_decoder.h:241-261]()

## Integration Architecture

The `DSDDecoder` integrates with the broader system through well-defined interfaces:

```mermaid
graph TB
    subgraph "External Interface"
        APP["Application Layer<br/>dsdccx main()"]
        SAMPLES["Audio Samples<br/>short sample"]
        CONFIG["Configuration<br/>Command Line Options"]
    end
    
    subgraph "DSDDecoder Core"
        RUN["run(short sample)<br/>Main Entry Point"]
        GETTERS["Status Getters<br/>getSyncType(), getFrameTypeText()"]
        AUDIO_OUT["Audio Output<br/>getAudio1(), getAudio2()<br/>getMbeDVFrame1/2()"]
    end
    
    subgraph "Internal Components"
        SYMBOL_PROC["DSDSymbol<br/>Symbol Processing"]
        PROTOCOL_DEC["Protocol Decoders<br/>DMR, NXDN, D-Star, etc"]
        MBE_DEC["MBE Decoders<br/>Voice Processing"]
    end
    
    APP --> CONFIG
    APP --> SAMPLES
    CONFIG --> RUN
    SAMPLES --> RUN
    RUN --> GETTERS
    RUN --> AUDIO_OUT
    
    RUN --> SYMBOL_PROC
    RUN --> PROTOCOL_DEC
    RUN --> MBE_DEC
    
    GETTERS --> APP
    AUDIO_OUT --> APP
```

**Sources:** [dsd_decoder.h:155-273](), [dsd_decoder.cpp:335-424]()

---

# Page: Signal Processing Pipeline

# Signal Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dsd_filters.cpp](dsd_filters.cpp)
- [dsd_filters.h](dsd_filters.h)
- [dsd_symbol.cpp](dsd_symbol.cpp)
- [dsd_symbol.h](dsd_symbol.h)
- [iirfilter.h](iirfilter.h)

</details>



This document describes the signal processing pipeline that converts raw audio samples into digitized symbols for digital radio protocol decoding. The pipeline handles symbol timing recovery, level tracking, filtering, and digitization for various digital radio protocols.

For information about how these digitized symbols are processed by protocol-specific decoders, see [Digital Radio Protocols](#3). For details about error correction applied to the digitized symbols, see [Error Correction and Forward Error Correction](#2.2).

## Overview

The signal processing pipeline transforms continuous audio samples (typically 16-bit signed integers at 48 kS/s) into discrete digital symbols that represent the transmitted data. The pipeline must handle varying signal levels, timing drift, and noise while maintaining synchronization with the transmitted symbol rate.

The core processing is implemented in the `DSDSymbol` class, which coordinates filtering, timing recovery, level adaptation, and symbol digitization. The pipeline supports multiple symbol rates (9600, 4800, and 2400 baud) and both binary FSK (2FSK) and quaternary FSK (4FSK) modulation schemes.

## Signal Processing Flow

```mermaid
flowchart TD
    INPUT[Raw Audio Sample<br/>16-bit signed @ 48kS/s] --> MATCHED{Matched Filter<br/>Enabled?}
    
    MATCHED -->|Yes| PROTOCOL_FILTER{Protocol Type}
    MATCHED -->|No| LEVEL_TRACK[Level Tracking<br/>m_lmmSamples.update]
    
    PROTOCOL_FILTER -->|2400 baud| NXDN_FILTER[NXDN Filter<br/>m_dsdFilters.nxdn_filter]
    PROTOCOL_FILTER -->|4800/9600 baud| DMR_FILTER[DMR Filter<br/>m_dsdFilters.dmr_filter]
    
    NXDN_FILTER --> LEVEL_TRACK
    DMR_FILTER --> LEVEL_TRACK
    
    LEVEL_TRACK --> RINGING[Ringing Filter<br/>m_ringingFilter.run]
    
    RINGING --> TIMING{Timing Method}
    
    TIMING -->|PLL Enabled| PLL_SYNC[PLL Synchronization<br/>m_pll.process]
    TIMING -->|PLL Disabled| ZERO_CROSS[Zero Crossing Detection<br/>Rising Edge Analysis]
    
    PLL_SYNC --> TIMING_CORRECTION[Timing Correction<br/>m_zeroCrossingCorrectionProfile]
    ZERO_CROSS --> TIMING_CORRECTION
    
    TIMING_CORRECTION --> ACCUMULATE[Sample Accumulation<br/>m_sum += sample during symbol window]
    
    ACCUMULATE --> SYMBOL_READY{Symbol Period<br/>Complete?}
    
    SYMBOL_READY -->|No| INPUT
    SYMBOL_READY -->|Yes| CALCULATE[Calculate Symbol<br/>m_symbol = m_sum / m_count]
    
    CALCULATE --> DIGITIZE[Digitize Symbol<br/>digitizeIntoBinaryBuffer]
    
    DIGITIZE --> BUFFER_STORE[Store in Buffers<br/>m_binSymbolBuffer<br/>m_syncSymbolBuffer]
    
    BUFFER_STORE --> LEVEL_UPDATE[Update Min/Max Levels<br/>snapMinMax every 24 symbols]
    
    LEVEL_UPDATE --> COMPLETE[Symbol Available<br/>Return true]
```

**Sources:** [dsd_symbol.cpp:99-311](), [dsd_symbol.h:44]()

## Symbol Timing and Synchronization

The pipeline supports two timing recovery methods: PLL-based synchronization and zero-crossing detection. The method is selected via the `m_pllLock` flag.

### PLL-Based Timing Recovery

When PLL is enabled, the ringing filter output is processed by a `SimplePhaseLock` instance configured with protocol-specific parameters:

| Protocol | Samples/Symbol | PLL Parameters (alpha, beta, max_freq) |
|----------|----------------|----------------------------------------|
| 9600 baud | 5 | 0.2, 0.003, 0.25 |
| 4800 baud | 10 | 0.1, 0.003, 0.25 |
| 2400 baud | 20 | 0.05, 0.003, 0.25 |

The PLL tracks zero crossings in the squared and filtered signal, providing timing corrections that are applied using correction profiles.

### Zero-Crossing Detection

When PLL is disabled, the system detects rising edges in the ringing filter output with sufficient slope:
```
slope_threshold = (m_max - m_min) / m_zeroCrossingSlopeDivisor
```

The slope divisor varies by protocol: 164 for 9600 baud, 232 for 4800 baud, and 328 for 2400 baud.

### Timing Correction Profiles

Both methods use correction profiles to adjust sample timing:

```mermaid
graph LR
    PROFILE_2400[m_zeroCrossingCorrectionProfile2400<br/>"{ 0, 1, 1, 1, 2, 2, 3, 3, 4, 4, 4}"]
    PROFILE_4800[m_zeroCrossingCorrectionProfile4800<br/>"{ 0, 1, 1, 1, 2, 2, 2, 2, 2, 2, 2}"]
    PROFILE_9600[m_zeroCrossingCorrectionProfile9600<br/>"{ 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1}"]
    
    BAUD_2400[2400 baud<br/>20 samples/symbol] --> PROFILE_2400
    BAUD_4800[4800 baud<br/>10 samples/symbol] --> PROFILE_4800
    BAUD_9600[9600 baud<br/>5 samples/symbol] --> PROFILE_9600
```

**Sources:** [dsd_symbol.cpp:27-30](), [dsd_symbol.cpp:122-173](), [dsd_symbol.cpp:357-397]()

## Level Tracking and Symbol Digitization

The pipeline continuously tracks signal levels to adapt to varying signal strengths and maintain proper symbol decision thresholds.

### Adaptive Level Tracking

Signal levels are tracked using a running min/max calculator (`lemiremaxmintruestreaming<short>`) that operates over a sliding window. Every 24 symbols, levels are updated using exponential averaging:

```
m_max = m_max + (new_max - m_max) / 4    // alpha = 0.25
m_min = m_min + (new_min - m_min) / 4    // alpha = 0.25
m_center = (m_max + m_min) / 2
```

### Symbol Digitization

The digitization process converts analog symbol values to discrete levels based on the FSK type:

```mermaid
flowchart TD
    SYMBOL_VALUE[Symbol Value<br/>m_symbol] --> FSK_TYPE{FSK Type}
    
    FSK_TYPE -->|2FSK Binary| BINARY_DECISION{symbol > m_center}
    FSK_TYPE -->|4FSK Quaternary| QUATERNARY_DECISION[Four-Level Decision Tree]
    
    BINARY_DECISION -->|Yes| BINARY_HIGH[Return: m_invertedFSK ? 1 : 0]
    BINARY_DECISION -->|No| BINARY_LOW[Return: m_invertedFSK ? 0 : 1]
    
    QUATERNARY_DECISION --> UPPER_HALF{symbol > m_center}
    UPPER_HALF -->|Yes| UPPER_MID{symbol > m_umid}
    UPPER_HALF -->|No| LOWER_MID{symbol < m_lmid}
    
    UPPER_MID -->|Yes| Q_LEVEL_3[Level 3: ±3 deviation]
    UPPER_MID -->|No| Q_LEVEL_1[Level 1: ±1 deviation]
    LOWER_MID -->|Yes| Q_LEVEL_2[Level 2: ∓3 deviation]
    LOWER_MID -->|No| Q_LEVEL_0[Level 0: ∓1 deviation]
```

Where `m_umid = (m_max - m_center)/2 + m_center` and `m_lmid = (m_min - m_center)/2 + m_center`.

**Sources:** [dsd_symbol.cpp:408-456](), [dsd_symbol.cpp:329-337](), [dsd_symbol.cpp:313-327]()

## Filtering Subsystem

The filtering subsystem provides matched filters optimized for different digital radio protocols. Each filter uses root raised cosine characteristics with protocol-specific parameters.

### Filter Selection and Configuration

```mermaid
graph TD
    SAMPLE_INPUT[Input Sample] --> FILTER_ENABLED{use_cosine_filter<br/>Option Enabled?}
    
    FILTER_ENABLED -->|No| BYPASS[No Filtering<br/>Direct Pass-Through]
    FILTER_ENABLED -->|Yes| SYMBOL_RATE{Samples Per Symbol}
    
    SYMBOL_RATE -->|20 samples<br/>2400 baud| NXDN_FILTER[NXDN Filter<br/>DSDFilters::nxdn_filter<br/>6.25 kHz bandwidth]
    SYMBOL_RATE -->|10 samples<br/>4800 baud| DMR_FILTER[DMR Filter<br/>DSDFilters::dmr_filter<br/>12.5 kHz bandwidth]
    SYMBOL_RATE -->|5 samples<br/>9600 baud| DMR_FILTER
    
    NXDN_FILTER --> FILTERED_OUTPUT[Filtered Sample Output]
    DMR_FILTER --> FILTERED_OUTPUT
    BYPASS --> FILTERED_OUTPUT
```

### Filter Implementations

| Filter Type | Coefficients | Taps | Alpha | Gain | Use Case |
|-------------|--------------|------|--------|------|----------|
| DMR (Original) | `xcoeffs[]` | 61 | 0.2 | 7.423 | Legacy 4800 baud |
| DMR (Updated) | `dmrcoeffs[]` | 61 | 0.7 | 6.830 | Modern DMR/4FSK |
| NXDN | `nxcoeffs[]` | 135 | 0.2 | 15.959 | 2400 baud systems |
| dPMR | `dpmrcoeffs[]` | 135 | 0.2 | 14.608 | dPMR protocol |

### Ringing Filter

A second-order recursive bandpass filter (`DSDSecondOrderRecursiveFilter`) processes the squared matched filter output for symbol timing extraction:

```
y[n] = (1-r)×x[n] + 2r×cos(2π×f_ratio)×y[n-1] - r²×y[n-2]
```

Where `f_ratio = symbol_rate / sampling_rate` and `r` values are protocol-specific (0.99 for most, 0.996 for 2400 baud).

**Sources:** [dsd_filters.cpp:29-124](), [dsd_filters.cpp:206-244](), [dsd_symbol.cpp:103-112]()

## Data Structures and Buffer Management

The symbol processing system uses several circular buffers and data structures to manage the flow of samples and symbols.

### Key Data Structures

```mermaid
classDiagram
    class DSDSymbol {
        -int m_symbol
        -int m_sampleIndex
        -int m_sum, m_count
        -int m_min, m_max, m_center
        -int m_umid, m_lmid
        -DSDFilters m_dsdFilters
        -SimplePhaseLock m_pll
        -DSDSecondOrderRecursiveFilter m_ringingFilter
        -DoubleBuffer~unsigned char~ m_binSymbolBuffer
        -DoubleBuffer~unsigned char~ m_syncSymbolBuffer
        -lemiremaxmintruestreaming~short~ m_lmmSamples
        +bool pushSample(short)
        +int getDibit()
        +unsigned char* getDibitBack(unsigned int)
    }
    
    class DSDFilters {
        -float xv[NZEROS+1]
        -float nxv[NXZEROS+1]
        +short dmr_filter(short)
        +short nxdn_filter(short)
        +short dsd_input_filter(short, int)
    }
    
    class DSDSecondOrderRecursiveFilter {
        -float m_r
        -float m_frequencyRatio
        -float m_v[3]
        +short run(short)
        +void setFrequencies(float, float)
    }
    
    DSDSymbol --> DSDFilters
    DSDSymbol --> DSDSecondOrderRecursiveFilter
```

### Buffer Access Patterns

The system provides multiple views of the same symbol data for different processing needs:

- `m_binSymbolBuffer`: Digitized symbols for protocol decoding
- `m_syncSymbolBuffer`: Binary representation for sync pattern detection  
- `m_nonInvertedSyncSymbolBuffer`: Non-inverted sync symbols for correlation

Each buffer supports both forward access (`getLatest()`) and historical access (`getBack(shift)`) for pattern matching and error correction.

**Sources:** [dsd_symbol.h:31-129](), [dsd_symbol.cpp:458-465](), [dsd_symbol.cpp:399-406]()

---

# Page: Error Correction and Forward Error Correction

# Error Correction and Forward Error Correction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crc.cpp](crc.cpp)
- [crc.h](crc.h)
- [testfec/crc.cpp](testfec/crc.cpp)
- [viterbi.cpp](viterbi.cpp)
- [viterbi.h](viterbi.h)
- [viterbi3.cpp](viterbi3.cpp)
- [viterbi3.h](viterbi3.h)
- [viterbi5.cpp](viterbi5.cpp)
- [viterbi5.h](viterbi5.h)

</details>



This section covers the error correction and forward error correction (FEC) systems used throughout the dsdcc digital radio decoding library. These systems provide both error detection (CRC) and error correction (Viterbi decoding) capabilities that are essential for reliable decoding of digital radio protocols.

For information about the broader signal processing pipeline, see [Signal Processing Pipeline](#2.1). For protocol-specific implementations, see [Digital Radio Protocols](#3).

## Overview

The dsdcc library implements two primary types of error correction:

1. **Forward Error Correction (FEC)** - Viterbi decoders that can correct transmission errors
2. **Error Detection** - CRC systems that detect but do not correct transmission errors

These systems work together in the decoding pipeline to ensure reliable extraction of voice and data from digital radio signals that may be corrupted by noise, interference, or poor signal conditions.

```mermaid
graph TB
    subgraph "Error Correction Systems"
        INPUT[Received Bits/Symbols] --> FEC[Forward Error Correction]
        FEC --> VITERBI[Viterbi Decoders]
        VITERBI --> CORRECTED[Error-Corrected Data]
        
        CORRECTED --> CRC[CRC Verification]
        CRC --> VALID{CRC Valid?}
        VALID -->|Yes| OUTPUT[Valid Data]
        VALID -->|No| DISCARD[Discard Frame]
        
        subgraph "Viterbi Decoders"
            VITERBI_GENERIC[Viterbi<br/>Generic K,N]
            VITERBI_3[Viterbi3<br/>K=3 Optimized]
            VITERBI_5[Viterbi5<br/>K=5 Optimized]
        end
        
        subgraph "CRC Systems"
            CRC_GENERIC[CRC<br/>Configurable Polynomial]
            CRC_DSTAR[DStarCRC<br/>D-Star Specific]
        end
    end
```

Sources: [viterbi.h:29-106](), [crc.h:27-136]()

## Viterbi Forward Error Correction

### Base Viterbi Implementation

The `Viterbi` class provides a generic implementation of the Viterbi algorithm for convolutional code decoding. It supports configurable constraint lengths (K) and code rates (N) with various generator polynomials.

| Parameter | Description | Example Values |
|-----------|-------------|----------------|
| K | Constraint length | 3, 4, 5 |
| N | Code rate (output symbols per input bit) | 2 (rate 1/2) |
| Polynomials | Generator polynomials in octal | 0x7, 0x5 for K=3 |
| MSB First | Bit ordering | true/false |

The decoder implements the standard Viterbi algorithm with:
- Branch metric calculation using Hamming distance
- Path metric accumulation 
- Traceback for bit recovery
- Dynamic memory allocation for different frame sizes

```mermaid
graph LR
    subgraph "Viterbi Decoder Process"
        BITS[Input Bits] --> SYMBOLS[Convert to Symbols]
        SYMBOLS --> BRANCH[Calculate Branch Metrics]
        BRANCH --> PATH[Update Path Metrics]
        PATH --> TRACE[Traceback]
        TRACE --> DECODED[Decoded Bits]
        
        subgraph "Path Metrics"
            STATE0[State 0]
            STATE1[State 1]
            STATE2[State 2]
            STATE3[State N-1]
        end
        
        BRANCH --> STATE0
        BRANCH --> STATE1
        BRANCH --> STATE2
        BRANCH --> STATE3
    end
```

Sources: [viterbi.h:29-106](), [viterbi.cpp:114-394]()

### Predefined Generator Polynomials

The system includes several predefined polynomial sets for common applications:

| Polynomial Set | Usage | Values |
|----------------|-------|--------|
| `Poly23` | MIT lecture example | {0x7, 0x6} |
| `Poly23a` | D-Star protocol | {0x7, 0x5} |
| `Poly24` | K=4 applications | {0xf, 0xb} |
| `Poly25` | K=5 applications | {0x17, 0x19} |
| `Poly25a` | K=5 variant | {0x13, 0x1b} |
| `Poly25y` | YSF/NXDN SACCH | {0x13, 0x1d} |

Sources: [viterbi.h:73-78](), [viterbi.cpp:25-30]()

### Specialized Implementations

#### Viterbi3 (K=3 Decoder)

The `Viterbi3` class provides an optimized implementation for constraint length 3 decoders, commonly used in digital radio protocols. It hardcodes the trellis structure for 4 states to improve performance.

```mermaid
stateDiagram-v2
    [*] --> S0
    [*] --> S1
    [*] --> S2
    [*] --> S3
    
    S0 --> S0 : input=0
    S0 --> S2 : input=1
    S1 --> S0 : input=0
    S1 --> S2 : input=1
    S2 --> S1 : input=0
    S2 --> S3 : input=1
    S3 --> S1 : input=0
    S3 --> S3 : input=1
    
    note right of S0 : 4-state trellis
    note right of S1 : for K=3 decoder
```

Sources: [viterbi3.h:28-71](), [viterbi3.cpp:28-277]()

#### Viterbi5 (K=5 Decoder)

The `Viterbi5` class implements an optimized K=5 decoder with 16 states. It uses separate path memory arrays for each state to maximize decoding performance for higher constraint length codes.

The implementation includes hardcoded trellis transitions and separate `doMetrics()` and `traceBack()` methods optimized for the 16-state structure.

Sources: [viterbi5.h:28-95](), [viterbi5.cpp:28-601]()

## CRC Error Detection Systems

### Generic CRC Implementation

The `CRC` class provides a flexible CRC calculator supporting various polynomials and configurations used across different digital radio protocols.

| CRC Configuration | Parameter | Purpose |
|-------------------|-----------|---------|
| Polynomial | Generator polynomial | Defines CRC algorithm |
| Order | Number of CRC bits | 8, 16, 32 bits |
| Init Value | Initial register value | Protocol-specific |
| XOR Value | Final XOR value | Protocol-specific |
| Reflection | Bit order reversal | UART compatibility |

```mermaid
flowchart TD
    subgraph "CRC Calculation Methods"
        INPUT[Input Data] --> METHOD{Calculation Method}
        METHOD --> BITBYBIT[crcbitbybit<br/>Bit-by-bit with augmentation]
        METHOD --> BITFAST[crcbitbybitfast<br/>Bit-by-bit without augmentation]  
        METHOD --> TABLE[crctable<br/>Table lookup with augmentation]
        METHOD --> TABLEFAST[crctablefast<br/>Table lookup without augmentation]
        
        BITBYBIT --> CRC_OUT[CRC Value]
        BITFAST --> CRC_OUT
        TABLE --> CRC_OUT
        TABLEFAST --> CRC_OUT
    end
```

Sources: [crc.h:27-114](), [crc.cpp:27-285]()

### Predefined CRC Polynomials

The system includes commonly used CRC polynomials:

- `PolyCCITT16` (0x1021) - Standard CCITT CRC-16
- `PolyDStar16` (0x8408) - D-Star specific CRC-16

Sources: [crc.h:93-94](), [crc.cpp:24-25]()

### D-Star Specific CRC

The `DStarCRC` class implements D-Star's unique CRC calculation algorithm, which differs significantly from standard CRC implementations. It uses a specialized bit-processing approach required for D-Star header and data validation.

Key features:
- Custom `fcsbit()` function for bit processing
- X-modem CRC polynomial (0x8408)
- Specialized bit ordering for D-Star frames

Sources: [crc.h:120-135](), [crc.cpp:289-359]()

## Protocol Integration

Different digital radio protocols use specific combinations of Viterbi decoders and CRC systems:

| Protocol | Viterbi Decoder | CRC System | Usage |
|----------|----------------|------------|-------|
| DMR | Various K values | CCITT-16 | Voice and data frames |
| NXDN | K=3, K=5 | CCITT-16 | SACCH and voice |
| D-Star | K=3 (Poly23a) | DStarCRC | Headers and slow data |
| YSF | K=5 (Poly25y) | CCITT-16 | Voice and data |
| dPMR | Protocol-specific | CCITT-16 | Control and voice |

```mermaid
graph TB
    subgraph "Protocol-Specific Error Correction"
        DMR_PROTO[DMR Protocol] --> VITERBI_DMR[Multiple Viterbi Configs]
        NXDN_PROTO[NXDN Protocol] --> VITERBI_NXDN[K=3,K=5 + Poly25y]
        DSTAR_PROTO[D-Star Protocol] --> VITERBI_DSTAR[K=3 + Poly23a]
        YSF_PROTO[YSF Protocol] --> VITERBI_YSF[K=5 + Poly25y]
        DPMR_PROTO[dPMR Protocol] --> VITERBI_DPMR[Protocol-specific]
        
        VITERBI_DMR --> CRC_CCITT[CCITT-16 CRC]
        VITERBI_NXDN --> CRC_CCITT
        VITERBI_DSTAR --> CRC_DSTAR[DStarCRC]
        VITERBI_YSF --> CRC_CCITT
        VITERBI_DPMR --> CRC_CCITT
    end
```

Sources: [viterbi.h:74-78](), [crc.h:93-94]()

## Performance Optimizations

The error correction system includes several performance optimizations:

1. **Specialized Decoder Classes** - `Viterbi3` and `Viterbi5` provide hardcoded trellis structures
2. **Lookup Tables** - Precomputed parity and bit count tables for fast branch metric calculation
3. **Dynamic Memory Management** - Efficient allocation of path metrics and traceback memory
4. **Multiple CRC Algorithms** - Fast table-based and bit-by-bit implementations

Key optimization constants:
- `Partab[]` - Precomputed parity lookup table
- `NbOnes[]` - Bit count lookup table for Hamming distance calculation
- `m_maxMetric` - Maximum path metric value to prevent overflow

Sources: [viterbi.h:79-80](), [viterbi.cpp:32-111]()

---

# Page: Digital Radio Protocols

# Digital Radio Protocols

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dmr.cpp](dmr.cpp)
- [dmr.h](dmr.h)
- [dsd_decoder.cpp](dsd_decoder.cpp)
- [nxdn.cpp](nxdn.cpp)
- [nxdn.h](nxdn.h)
- [nxdnmessage.cpp](nxdnmessage.cpp)
- [nxdnmessage.h](nxdnmessage.h)

</details>



This page provides an overview of the digital radio protocols supported by dsdcc and their common characteristics. dsdcc implements decoders for five major digital radio standards, each with distinct frame structures, sync patterns, and voice encoding methods.

For detailed implementation specifics of individual protocols, see [DMR](#3.1), [NXDN](#3.2), [dPMR](#3.3), [D-Star](#3.4), and [YSF](#3.5). For information about the central orchestration logic, see [Core Architecture](#2).

## Supported Protocol Overview

dsdcc supports five primary digital radio protocols, each implemented as a dedicated processor class within the decoder architecture:

| Protocol | Class | Data Rate | Voice Codec | Primary Use |
|----------|-------|-----------|-------------|-------------|
| DMR | `DSDDMR` | 4800 baud | AMBE+2 | Trunked, Conventional |
| NXDN | `DSDNXDN` | 2400/4800 baud | AMBE+2 | Trunked, Conventional |
| dPMR | `DSDdPMR` | 2400 baud | AMBE+2 | PMR, Conventional |
| D-Star | `DSDDstar` | 4800 baud | AMBE | Amateur Radio |
| YSF | `DSDYSF` | 4800 baud | AMBE+/IMBE | Amateur Radio |

Sources: [dsd_decoder.cpp:111-220](), [dmr.h:56](), [nxdn.h:30]()

## Protocol Detection Architecture

The `DSDDecoder` class orchestrates protocol detection through a finite state machine that searches for sync patterns and initializes the appropriate protocol processor:

```mermaid
graph TD
    DSDLookForSync["DSDLookForSync<br/>State Machine Entry"]
    getFrameSync["getFrameSync()<br/>Pattern Matching"]
    SyncFound["DSDSyncFound<br/>Protocol Identified"]
    processFrameInit["processFrameInit()<br/>Protocol Initialization"]
    
    DMRProcessor["DSDDMR<br/>DMR Protocol"]
    NXDNProcessor["DSDNXDN<br/>NXDN Protocol"]
    DPMRProcessor["DSDdPMR<br/>dPMR Protocol"]
    DStarProcessor["DSDDstar<br/>D-Star Protocol"]
    YSFProcessor["DSDYSF<br/>YSF Protocol"]
    
    DSDLookForSync --> getFrameSync
    getFrameSync --> SyncFound
    SyncFound --> processFrameInit
    
    processFrameInit --> DMRProcessor
    processFrameInit --> NXDNProcessor
    processFrameInit --> DPMRProcessor
    processFrameInit --> DStarProcessor
    processFrameInit --> YSFProcessor
```

Sources: [dsd_decoder.cpp:361-424](), [dsd_decoder.cpp:600-631](), [dsd_decoder.cpp:426-598]()

## Sync Pattern Detection

Each protocol uses distinct sync patterns for frame identification. The `getFrameSync()` method implements pattern matching for all supported protocols:

```mermaid
graph LR
    SyncBuffer["m_dsdSymbol<br/>Symbol Buffer"]
    SyncEngine["DSDSync<br/>Pattern Matcher"]
    
    DMRSync["DMR Sync<br/>DSDSyncDMRDataBS<br/>DSDSyncDMRVoiceBS"]
    NXDNSync["NXDN Sync<br/>DSDSyncNXDNRDCHFull<br/>DSDSyncNXDNRDCHFSW"]
    DPMRSync["dPMR Sync<br/>DSDSyncDPMRFS1"]
    DStarSync["D-Star Sync<br/>DSDSyncDStar<br/>DSDSyncDStarHeader"]
    YSFSync["YSF Sync<br/>DSDSyncYSF"]
    
    SyncBuffer --> SyncEngine
    SyncEngine --> DMRSync
    SyncEngine --> NXDNSync
    SyncEngine --> DPMRSync
    SyncEngine --> DStarSync
    SyncEngine --> YSFSync
```

Sources: [dsd_decoder.cpp:638-1131](), [dsd_decoder.cpp:771-856](), [dsd_decoder.cpp:894-1041]()

## Common Frame Structure Elements

Despite protocol differences, all supported protocols share certain structural elements that enable unified processing:

### Voice Frame Processing
All protocols utilize similar AMBE voice processing through the `DSDMBEDecoder` class:

```mermaid
graph TD
    SymbolInput["Digital Symbols<br/>FSK Demodulated"]
    ProtocolDecoder["Protocol Decoder<br/>DSDDMR/DSDNXDN/etc"]
    MBEFrames["AMBE Frame Data<br/>ambe_fr[4][24]"]
    MBEDecoder["DSDMBEDecoder<br/>Voice Synthesis"]
    AudioOutput["PCM Audio Output"]
    
    SymbolInput --> ProtocolDecoder
    ProtocolDecoder --> MBEFrames
    MBEFrames --> MBEDecoder
    MBEDecoder --> AudioOutput
```

Sources: [dmr.cpp:724-749](), [nxdn.cpp:915-925](), [dsd_decoder.cpp:28-50]()

### Data Rate Configuration
The decoder adjusts symbol timing based on protocol requirements through `setDataRate()`:

| Data Rate | Samples/Symbol | Protocols |
|-----------|----------------|-----------|
| 2400 baud | 20 samples | NXDN48, dPMR |
| 4800 baud | 10 samples | DMR, NXDN96, D-Star, YSF |
| 9600 baud | 5 samples | ProVoice |

Sources: [dsd_decoder.cpp:314-333](), [dsd_decoder.cpp:184-210]()

## Protocol State Management

Each protocol implements its own state machine for frame processing, but follows common patterns:

### DMR TDMA Slot Management
DMR uniquely implements Time Division Multiple Access with dual slot processing:

```mermaid
stateDiagram-v2
    [*] --> DMRInit: "initVoice()/initData()"
    DMRInit --> ProcessSlot1: "m_slot = DSDDMRSlot1"
    DMRInit --> ProcessSlot2: "m_slot = DSDDMRSlot2"
    
    ProcessSlot1 --> SyncOrSkip: "processVoice()/processData()"
    ProcessSlot2 --> SyncOrSkip: "processVoice()/processData()"
    
    SyncOrSkip --> ProcessSlot1: "Slot alternation"
    SyncOrSkip --> ProcessSlot2: "Slot alternation"
    SyncOrSkip --> [*]: "Frame complete"
```

Sources: [dmr.cpp:305-440](), [dmr.h:69-75]()

### NXDN Frame Synchronization
NXDN implements frame sync tracking with drift correction:

```mermaid
stateDiagram-v2
    [*] --> NXDNFrame: "init()"
    NXDNFrame --> ProcessLICH: "LICH bits 0-7"
    ProcessLICH --> ProcessChannel: "Channel bits 8-181"
    ProcessChannel --> NXDNPostFrame: "Look for next sync"
    
    NXDNPostFrame --> FSWCheck: "processFSW()"
    FSWCheck --> NXDNFrame: "Sync found"
    FSWCheck --> NXDNSwallow: "Timing adjustment"
    FSWCheck --> [*]: "Sync lost"
    
    NXDNSwallow --> NXDNFrame: "Timing corrected"
```

Sources: [nxdn.cpp:299-318](), [nxdn.cpp:403-489]()

## Voice Encoding Characteristics

All protocols use variants of the AMBE (Advanced Multi-Band Excitation) voice codec with different rates and configurations:

| Protocol | MBE Rate | Frame Size | Interleaving |
|----------|----------|------------|-------------|
| DMR | 3600x2450 | 72 bits | `rW`, `rX`, `rY`, `rZ` arrays |
| NXDN | 3600x2450/7200x4400 | 36 symbols | Protocol-specific |
| dPMR | 3600x2450 | 72 bits | Similar to DMR |
| D-Star | 3600x2400 | 72 bits | FEC + Interleaving |
| YSF | Variable | Variable | FICH-dependent |

Sources: [dmr.cpp:65-100](), [nxdn.cpp:31-66](), [dsd_decoder.cpp:31-44]()

## Error Correction Integration

All protocols integrate with the dsdcc error correction subsystem through common interfaces:

```mermaid
graph LR
    RawBits["Raw Channel Bits"]
    Deinterleave["Protocol Deinterleaving"]
    ViterbiDecoder["Viterbi Decoder"]
    CRCCheck["CRC Validation"]
    DecodedData["Validated Data"]
    
    RawBits --> Deinterleave
    Deinterleave --> ViterbiDecoder
    ViterbiDecoder --> CRCCheck
    CRCCheck --> DecodedData
```

This common error correction pattern is implemented across all protocol decoders, with protocol-specific interleaving patterns and polynomial configurations. For detailed information about the error correction implementations, see [Error Correction and Forward Error Correction](#2.2).

Sources: [dmr.cpp:568-641](), [nxdn.cpp:594-708]()

---

# Page: DMR (Digital Mobile Radio)

# DMR (Digital Mobile Radio)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dmr.cpp](dmr.cpp)
- [dmr.h](dmr.h)

</details>



This document covers the DMR protocol implementation in dsdcc, specifically the `DSDDMR` class and related functionality for decoding Digital Mobile Radio signals. DMR is a TDMA-based digital radio standard that uses two time slots per carrier frequency.

For information about the overall decoder architecture, see [Core Architecture](#2). For audio processing from decoded voice frames, see [Audio Processing](#4).

## DMR Protocol Overview

DMR operates using Time Division Multiple Access (TDMA) with two alternating time slots, each containing 30ms frames. The protocol supports both voice and data transmission with various frame types and embedded signaling.

### DMR Frame Structure

```mermaid
graph TD
    Frame["DMR Frame (30ms, 288 bits)"]
    Frame --> CACH["CACH (24 bits)<br/>Common Announcement Channel"]
    Frame --> Data1["Data/Voice Part 1 (98/108 bits)"]
    Frame --> SlotType1["Slot Type Part 1 (10 bits)"]
    Frame --> Sync["Sync/Embedded Signaling (48 bits)"]
    Frame --> SlotType2["Slot Type Part 2 (10 bits)"]
    Frame --> Data2["Data/Voice Part 2 (98/108 bits)"]
    
    CACH --> CACHDecode["decodeCACH()"]
    SlotType1 --> SlotTypeDecode["processSlotTypePDU()"]
    SlotType2 --> SlotTypeDecode
    Sync --> EmbeddedSig["Embedded Signaling<br/>processVoiceEmbeddedSignalling()"]
    
    Data1 --> VoiceProc["Voice Processing<br/>processVoiceDibit()"]
    Data2 --> VoiceProc
    Data1 --> DataProc["Data Processing<br/>processDataDibit()"]
    Data2 --> DataProc
```

Sources: [dmr.h:26-41](), [dmr.cpp:568-641](), [dmr.cpp:666-929]()

## DSDDMR Class Architecture

The `DSDDMR` class serves as the main DMR protocol processor, managing both time slots and coordinating with the central decoder.

```mermaid
graph TB
    subgraph "DSDDMR Core"
        DSDDMR["DSDDMR"]
        DSDDMR --> BurstType["m_burstType<br/>DSDDMRBurstType"]
        DSDDMR --> Slot["m_slot<br/>DSDDMRSlot"]
        DSDDMR --> ColorCode["m_colorCode"]
        DSDDMR --> DataType["m_dataType<br/>DSDDMRDataTYpe"]
    end
    
    subgraph "Processing Methods"
        InitData["initData()"]
        InitVoice["initVoice()"]
        ProcessData["processData()"]
        ProcessVoice["processVoice()"]
        SyncOrSkip["processSyncOrSkip()"]
    end
    
    subgraph "FEC Decoders"
        Hamming74["m_hamming_7_4<br/>Hamming_7_4"]
        Golay208["m_golay_20_8<br/>Golay_20_8"]
        QR1676["m_qr_16_7_6<br/>QR_16_7_6"]
        Hamming161114["m_hamming_16_11_4<br/>Hamming_16_11_4"]
    end
    
    subgraph "State Management"
        Voice1Count["m_voice1FrameCount"]
        Voice2Count["m_voice2FrameCount"]
        Continuation["m_continuation"]
        CACHBuffer["m_cachBits[24]"]
    end
    
    DSDDMR --> ProcessData
    DSDDMR --> ProcessVoice
    ProcessData --> Hamming74
    ProcessVoice --> QR1676
    ProcessVoice --> Hamming161114
    DSDDMR --> Voice1Count
    DSDDMR --> Voice2Count
```

Sources: [dmr.h:56-188](), [dmr.cpp:133-169]()

## Frame Processing State Machine

DMR processing follows a complex state machine that handles frame synchronization, slot alternation, and superframe management.

```mermaid
stateDiagram-v2
    [*] --> InitData: "Data Sync Detected"
    [*] --> InitVoice: "Voice Sync Detected"
    
    InitData --> ProcessData: "processDataFirstHalf()"
    InitVoice --> ProcessVoice: "processVoiceFirstHalf()"
    
    ProcessData --> SlotCheck: "Frame Complete"
    ProcessVoice --> SlotCheck: "Frame Complete"
    
    SlotCheck --> Slot1: "m_slot == DSDDMRSlot1"
    SlotCheck --> Slot2: "m_slot == DSDDMRSlot2"
    
    Slot1 --> CheckVoice2: "m_voice1FrameCount < 6"
    Slot2 --> CheckVoice1: "m_voice2FrameCount < 6"
    
    CheckVoice2 --> ContinueVoice: "Voice2 Active"
    CheckVoice1 --> ContinueVoice: "Voice1 Active"
    CheckVoice2 --> SyncOrSkip: "Voice2 Inactive"
    CheckVoice1 --> SyncOrSkip: "Voice1 Inactive"
    
    ContinueVoice --> ProcessVoice: "m_continuation = true"
    SyncOrSkip --> ProcessData: "Data Sync Found"
    SyncOrSkip --> ProcessVoice: "Voice Sync Found"
    SyncOrSkip --> [*]: "No Sync / Reset"
```

Sources: [dmr.cpp:199-286](), [dmr.cpp:305-398](), [dmr.cpp:400-440]()

## TDMA Slot Management

DMR uses TDMA with two alternating time slots. The decoder must track which slot is active and manage voice superframes independently for each slot.

### Slot Processing Flow

```mermaid
graph TD
    CACHDecode["decodeCACH(m_cachBits)"] --> SlotDetermination["Slot Determination"]
    SlotDetermination --> Slot1["DSDDMRSlot1<br/>m_dsdDecoder->m_state.slot0light"]
    SlotDetermination --> Slot2["DSDDMRSlot2<br/>m_dsdDecoder->m_state.slot1light"]
    
    Slot1 --> Voice1["Voice1 Processing<br/>m_voice1FrameCount<br/>m_voice1EmbSig_dibitsIndex"]
    Slot2 --> Voice2["Voice2 Processing<br/>m_voice2FrameCount<br/>m_voice2EmbSig_dibitsIndex"]
    
    Voice1 --> MBE1["m_mbeDecoder1.processFrame()"]
    Voice2 --> MBE2["m_mbeDecoder2.processFrame()"]
    
    Voice1 --> Addresses1["m_slot1Addresses<br/>DMRAddresses"]
    Voice2 --> Addresses2["m_slot2Addresses<br/>DMRAddresses"]
```

Sources: [dmr.cpp:931-977](), [dmr.cpp:524-547](), [dmr.h:114-126]()

## Voice Processing Pipeline

Voice frames contain AMBE encoded audio data with embedded signaling. The processing involves deinterleaving, error correction, and MBE decoding.

```mermaid
graph LR
    VoiceDibit["Voice Dibit Input"] --> Privacy["BasicPrivacyXOR()"]
    Privacy --> AMBEDeinterleave["AMBE Deinterleaving<br/>rW, rX, rY, rZ arrays"]
    AMBEDeinterleave --> AMBEFrame["m_dsdDecoder->ambe_fr"]
    AMBEFrame --> MBEDecoder["MBE Decoder<br/>processFrame()"]
    
    VoiceDibit --> DVSIStore["storeSymbolDV()<br/>m_mbeDVFrame1/2"]
    DVSIStore --> DVSIReady["m_mbeDVReady1/2 = true"]
    
    VoiceDibit --> EmbeddedSig["Embedded Signaling<br/>m_voiceEmbSig_dibits"]
    EmbeddedSig --> BPTC["BPTC Matrix<br/>m_embSigInterleave"]
    BPTC --> Addresses["DMRAddresses<br/>source, target, group"]
```

Sources: [dmr.cpp:666-929](), [dmr.cpp:65-100](), [dmr.cpp:1040-1151]()

## Data Processing

Data frames carry various types of control and user data. The slot type PDU determines the specific data type being transmitted.

### Data Frame Structure

| Data Type | Value | Description |
|-----------|-------|-------------|
| PIH | 0 | Privacy Indicator Header |
| VLC | 1 | Voice LC Header |
| TLC | 2 | Terminator with LC |
| CSB | 3 | CSBK (Control Signaling Block) |
| MBH | 4 | Multi Block Header |
| MBC | 5 | Multi Block Continuation |
| DAH | 6 | Data Header |
| D12 | 7 | 1/2 Rate Data |
| D34 | 8 | 3/4 Rate Data |
| IDL | 9 | Idle |

Sources: [dmr.cpp:46-59](), [dmr.h:76-92]()

## Error Correction and Signaling

DMR employs multiple Forward Error Correction schemes depending on the data type:

```mermaid
graph TB
    subgraph "FEC Methods"
        CACH["CACH Decoding"] --> Hamming74["Hamming(7,4)<br/>m_hamming_7_4.decode()"]
        SlotType["Slot Type PDU"] --> Golay208["Golay(20,8)<br/>m_golay_20_8.decode()"]
        EMB["EMB Processing"] --> QR1676["QR(16,7,6)<br/>m_qr_16_7_6.decode()"]
        EmbSig["Embedded Signaling"] --> Hamming161114["Hamming(16,11,4)<br/>m_hamming_16_11_4.decode()"]
    end
    
    Hamming74 --> SlotInfo["Slot Number<br/>Activity Indicator<br/>LCSS"]
    Golay208 --> TypeInfo["Color Code<br/>Data Type"]
    QR1676 --> EmbInfo["Color Code<br/>LCSS"]
    Hamming161114 --> AddressInfo["Source/Target IDs<br/>Group Flag"]
```

Sources: [dmr.cpp:931-977](), [dmr.cpp:979-1014](), [dmr.cpp:1016-1038](), [dmr.h:172-175]()

## Integration with DSDDecoder

The `DSDDMR` class integrates closely with the main `DSDDecoder` through state management and audio output coordination.

```mermaid
graph TD
    DSDDecoder["DSDDecoder"] --> DMRInstance["DSDDMR m_dmr"]
    DMRInstance --> StateUpdate["State Updates"]
    StateUpdate --> Slot0Light["m_state.slot0light"]
    StateUpdate --> Slot1Light["m_state.slot1light"]
    StateUpdate --> CurrentSlot["m_state.currentslot"]
    
    DMRInstance --> VoiceFlags["Voice Status Flags"]
    VoiceFlags --> Voice1On["m_voice1On"]
    VoiceFlags --> Voice2On["m_voice2On"]
    
    DMRInstance --> MBEOutput["MBE Frame Output"]
    MBEOutput --> MBEDecoder1["m_mbeDecoder1"]
    MBEOutput --> MBEDecoder2["m_mbeDecoder2"]
    MBEOutput --> DVFrames["m_mbeDVFrame1/2"]
    MBEOutput --> DVReady["m_mbeDVReady1/2"]
    
    DMRInstance --> FSMControl["State Machine Control"]
    FSMControl --> ProcessDMRvoice["DSDprocessDMRvoice"]
    FSMControl --> ProcessDMRdata["DSDprocessDMRdata"]
    FSMControl --> ProcessDMRsyncOrSkip["DSDprocessDMRsyncOrSkip"]
```

Sources: [dmr.cpp:133-169](), [dmr.cpp:741-748](), [dmr.cpp:1168-1194]()

## Basic Privacy Support

DMR supports Basic Privacy encryption through XOR operations with predefined keys. This is primarily used in MotoTRBO systems.

```mermaid
graph LR
    VoiceData["Voice Dibit"] --> PrivacyCheck["m_opts.dmr_bp_key != 0"]
    PrivacyCheck --> XOROperation["BasicPrivacyXOR()"]
    XOROperation --> KeyLookup["BasicPrivacyKeys[key_number]"]
    KeyLookup --> Decrypt["dibit XOR key_bits"]
    Decrypt --> ProcessedData["Processed Dibit"]
    
    PrivacyCheck --> PassThrough["No Encryption<br/>Pass Through"]
    PassThrough --> ProcessedData
```

Sources: [dmr.cpp:103-130](), [dmr.cpp:643-664]()

---

# Page: NXDN Protocol

# NXDN Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nxdn.cpp](nxdn.cpp)
- [nxdn.h](nxdn.h)
- [nxdnmessage.cpp](nxdnmessage.cpp)
- [nxdnmessage.h](nxdnmessage.h)

</details>



This document covers the NXDN (Next Generation Digital Narrowband) protocol implementation in dsdcc, specifically focusing on frame processing, channel decoding, and voice frame handling. The `DSDNXDN` class serves as the main orchestrator for all NXDN protocol operations, managing state transitions, channel processing, and message extraction.

For DMR protocol implementation, see [DMR (Digital Mobile Radio)](#3.1). For general protocol architecture, see [Digital Radio Protocols](#3).

## Protocol Overview

NXDN is a digital radio standard supporting both 2400 and 4800 baud rates with two voice codec modes: Enhanced Half Rate (EHR) at 3600x2450 and Enhanced Full Rate (EFR) at 7200x4400. The protocol uses a 192-symbol frame structure with Link Information Channel Header (LICH) for control information and various functional channels for voice and data transmission.

The implementation centers around the `DSDNXDN` class which processes incoming symbols through a state machine, extracts LICH information, and routes data to appropriate channel processors based on the detected RF channel type.

Sources: [nxdn.h:30-31](), [nxdn.cpp:247-277]()

## Frame Structure and State Machine

The NXDN decoder operates through three primary states managed by the `NXDNState` enumeration:

```mermaid
stateDiagram-v2
    [*] --> NXDNFrame : "init() called"
    
    NXDNFrame --> NXDNFrame : "symbolIndex < 182<br/>processFrame()"
    NXDNFrame --> NXDNPostFrame : "symbolIndex == 182<br/>Frame complete"
    
    NXDNPostFrame --> NXDNFrame : "FSW match found<br/>init()"
    NXDNPostFrame --> NXDNSwallow : "Timing correction needed<br/>swallowCount set"
    NXDNPostFrame --> [*] : "Sync lost<br/>resetFrameSync()"
    
    NXDNSwallow --> NXDNSwallow : "swallowCount > 0"
    NXDNSwallow --> NXDNFrame : "swallowCount == 0<br/>init()"
    
    note right of NXDNFrame
        Processes LICH (8 symbols)
        Then functional channel (174 symbols)
    end note
    
    note right of NXDNPostFrame
        Processes FSW sync pattern
        Handles timing corrections
    end note
```

Each 192-symbol frame consists of:
- 8 LICH symbols containing control information
- 174 functional channel symbols for voice/data
- 10 Frame Sync Word (FSW) symbols for next frame synchronization

Sources: [nxdn.h:33-38](), [nxdn.cpp:299-318](), [nxdn.cpp:326-374]()

## RF Channel Types and Processing

The LICH determines the RF channel type, which dictates how the 174 functional channel symbols are processed:

```mermaid
flowchart TD
    LICH["LICH Processing<br/>processLICH()"] --> RFChannel{"RF Channel Type<br/>m_rfChannel"}
    
    RFChannel -->|"NXDNRCCH"| RCCH["Control Channel<br/>processRCCH()"]
    RFChannel -->|"NXDNRTCH<br/>NXDNRDCH<br/>NXDNRTCHC"| RTDCH["Traffic/Data Channel<br/>processRTDCH()"]
    RFChannel -->|"NXDNRFCHUnknown"| Skip["Skip Processing"]
    
    RCCH --> CACOut["CAC Outbound<br/>CACOutbound::decode()"]
    RCCH --> CACShort["CAC Short<br/>CACShort::decode()"]
    RCCH --> CACLong["CAC Long<br/>CACLong::decode()"]
    
    RTDCH --> SACCH_Proc["SACCH Processing<br/>SACCH::decode()"]
    RTDCH --> UDCH_Proc["UDCH Processing<br/>UDCH::decode()"]
    
    SACCH_Proc --> Voice["Voice Frames<br/>processVoiceFrameEHR()<br/>processVoiceFrameEFR()"]
    SACCH_Proc --> FACCH1_Proc["FACCH1 Processing<br/>processFACCH1()"]
    
    UDCH_Proc --> DataOnly["Data Channel Only"]
```

| RF Channel | Description | Frame Structure Options |
|------------|-------------|------------------------|
| `NXDNRCCH` | Random access Control Channel | CAC Outbound, CAC Short, CAC Long |
| `NXDNRTCH` | Radio Traffic Channel | SACCH, UDCH, SACCH Superframe |
| `NXDNRDCH` | Radio Data Channel | SACCH, UDCH, SACCH Superframe |
| `NXDNRTCHC` | Radio Traffic Channel Composite | SACCH, UDCH, SACCH Superframe |

Sources: [nxdn.h:40-47](), [nxdn.cpp:346-360](), [nxdn.cpp:594-727]()

## Channel Processing Classes

The NXDN implementation uses a hierarchy of channel processing classes, all inheriting from the abstract `FnChannel` base class:

```mermaid
classDiagram
    class FnChannel {
        <<abstract>>
        +int m_index
        +int m_nbPuncture
        +int m_rawSize
        +unsigned char* m_bufRaw
        +unsigned char* m_bufTmp
        +const int* m_interleave
        +const int* m_punctureList
        +reset()
        +pushDibit(dibit)
        +unpuncture()
        +decode()* abstract
    }
    
    class SACCH {
        +unsigned char m_sacchRaw[60]
        +unsigned char m_temp[90]
        +unsigned char m_data[5]
        +Message m_message
        +int m_decodeCount
        +decode() bool
        +getRAN() unsigned char
        +getCountdown() unsigned char
    }
    
    class CACOutbound {
        +unsigned char m_cacRaw[300]
        +unsigned char m_temp[420]
        +unsigned char m_data[22]
        +decode() bool
        +getRAN() unsigned char
        +isHeadOfSuperframe() bool
        +hasDualMessageFormat() bool
    }
    
    class FACCH1 {
        +unsigned char m_facch1Raw[192]
        +unsigned char m_temp[210]
        +unsigned char m_data[12]
        +decode() bool
    }
    
    class UDCH {
        +unsigned char m_udchRaw[406]
        +unsigned char m_temp[420]
        +unsigned char m_data[26]
        +decode() bool
        +getRAN() unsigned char
        +getStructure() unsigned char
    }
    
    FnChannel <|-- SACCH
    FnChannel <|-- CACOutbound
    FnChannel <|-- CACLong
    FnChannel <|-- CACShort
    FnChannel <|-- FACCH1
    FnChannel <|-- UDCH
```

Each channel class implements specific interleaving patterns, puncturing schemes, and CRC validation appropriate for its channel type. The `decode()` method performs Viterbi decoding using `CNXDNConvolution` and validates the result with NXDN-specific CRC checks.

Sources: [nxdn.h:108-125](), [nxdn.cpp:888-936](), [nxdn.cpp:937-989]()

## Voice Processing

NXDN supports two voice encoding modes determined by the full-rate flag in layer-3 messages:

### Enhanced Half Rate (EHR) - 3600x2450
```mermaid
flowchart LR
    Input["36 dibits per frame"] --> Deinterleave["AMBE Deinterleaving<br/>rW, rX, rY, rZ arrays"]
    Deinterleave --> AMBEFrame["ambe_fr[4][24] array"]
    AMBEFrame --> MBEDecoder["m_mbeDecoder1.processFrame()"]
    MBEDecoder --> AudioOut["PCM Audio Output"]
    
    Input --> DVSIStore["DVSI Frame Storage<br/>storeSymbolDV()"]
    DVSIStore --> HardwareDecoder["Hardware MBE Decoder<br/>m_mbeDVReady1 = true"]
```

### Enhanced Full Rate (EFR) - 7200x4400
```mermaid  
flowchart LR
    Input2["72 dibits per frame"] --> DVSIOnly["DVSI Frame Storage Only<br/>storeSymbolDV()"]
    DVSIOnly --> HardwareDecoder2["Hardware MBE Decoder<br/>m_mbeDVReady1 = true"]
```

The voice processing uses interleaving matrices defined in static arrays `rW`, `rX`, `rY`, `rZ` for EHR mode, mapping the 36 received dibits into the AMBE frame structure. EFR mode bypasses software decoding and relies entirely on hardware DVSI decoders.

Sources: [nxdn.cpp:31-66](), [nxdn.cpp:1248-1287](), [nxdn.cpp:1289-1307]()

## Stealing and FACCH Processing

The SACCH channel supports voice frame "stealing" where FACCH1 (Fast Associated Control Channel) data replaces voice frames based on the `NXDNSteal` enumeration:

| Steal Mode | Description | Frame Layout |
|------------|-------------|--------------|
| `NXDNStealNone` | No stealing | 4 voice frames (EHR) or 2 voice frames (EFR) |
| `NXDNSteal1` | First half stolen | FACCH1 + 2 voice frames (EHR) or 1 voice frame (EFR) |
| `NXDNSteal2` | Second half stolen | 2 voice frames + FACCH1 (EHR) or 1 voice frame + FACCH1 (EFR) |
| `NXDNStealBoth` | All stolen | 2 × FACCH1 |

The stealing logic is implemented in `processRTDCH()` where the voice/FACCH1 processing is determined by `m_steal` and the current symbol index within the 144-symbol voice/control section.

Sources: [nxdn.h:61-68](), [nxdn.cpp:764-812](), [nxdn.cpp:853-886]()

## Message Processing and Layer-3 Integration

NXDN messages are extracted from various channels and processed through the `Message` class:

```mermaid
flowchart TD
    Channels["Channel Decoders"] --> MessageSources{"Message Sources"}
    
    MessageSources -->|"SACCH"| SACCHMsg["Message::setFromSACCH()<br/>Superframe assembly"]
    MessageSources -->|"FACCH1"| FACCH1Msg["Message::setFromFACCH1()<br/>Single frame"]
    MessageSources -->|"UDCH/FACCH2"| FACCH2Msg["Message::setFromFACCH2()<br/>Single frame"]
    MessageSources -->|"CAC variants"| CACMsg["Message::setFromCAC*()<br/>Broadcast messages"]
    
    SACCHMsg --> MessageData["Message Data Extraction"]
    FACCH1Msg --> MessageData
    FACCH2Msg --> MessageData
    CACMsg --> MessageData
    
    MessageData --> SourceDest["getSourceUnitId()<br/>getDestinationGroupId()"]
    MessageData --> CallInfo["isGroupCall()<br/>isFullRate()"]
    MessageData --> SiteInfo["getLocationId()<br/>getServiceInformation()"]
    MessageData --> Adjacent["getAdjacentSitesInformation()"]
```

The `Message` class supports dual-message formats where two messages can be packed into a single CAC frame, accessed through the `setMessageIndex()` method. Message types are identified by constants like `NXDN_MESSAGE_TYPE_VCALL`, `NXDN_MESSAGE_TYPE_SITE_INFO`, etc.

Sources: [nxdnmessage.h:32-95](), [nxdnmessage.cpp:59-129](), [nxdnmessage.cpp:271-287]()

## PN Scrambling and Synchronization

NXDN employs PN (Pseudo-Noise) scrambling using a `PN_9_5` generator with initial value `0xe4`. The descrambling occurs in `unscrambleDibit()` where bit 1 of the dibit is conditionally inverted based on the PN sequence state.

Frame synchronization uses FSW (Frame Sync Word) pattern matching with tolerance for timing errors up to ±2 symbols. The `processFSW()` method implements this with match counting across different timing offsets, automatically correcting synchronization through the `NXDNSwallow` state when needed.

Sources: [nxdn.cpp:320-324](), [nxdn.cpp:403-489](), [nxdn.h:249]()

---

# Page: dPMR (Digital Private Mobile Radio)

# dPMR (Digital Private Mobile Radio)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dpmr.cpp](dpmr.cpp)
- [dpmr.h](dpmr.h)
- [dsd_sync.cpp](dsd_sync.cpp)
- [dsd_sync.h](dsd_sync.h)

</details>



This document covers the implementation of dPMR (Digital Private Mobile Radio) protocol decoding within the dsdcc library. The dPMR decoder processes digital radio frames according to the ETSI dPMR standard, handling voice communications, data transmissions, and control signaling.

For information about other digital radio protocols, see [Digital Radio Protocols](#3). For details on the core decoding architecture, see [Core Architecture](#2).

## Overview

The dPMR protocol implementation centers around the `DSDdPMR` class, which manages the complete decoding pipeline from frame synchronization through voice reconstruction. dPMR operates as a FDMA (Frequency Division Multiple Access) system using 4FSK modulation, supporting both voice and data communications with various frame types and communication modes.

**Sources:** [dpmr.h:28-166](), [dpmr.cpp:23-863]()

## Frame Structure and Types

dPMR organizes data into several frame types, each serving specific purposes in the communication protocol:

### Frame Type Hierarchy

```mermaid
graph TB
    subgraph "Frame Types"
        NoFrame["DPMRNoFrame<br/>No synchronization"]
        ExtSearch["DPMRExtSearchFrame<br/>Extensive sync search"]
        Header["DPMRHeaderFrame<br/>Header frame"]
        Payload["DPMRPayloadFrame<br/>Payload superframe"]
        Voice["DPMRVoiceframe<br/>Voice superframe"]
        DataVoice["DPMRDataVoiceframe<br/>Voice + data"]
        Data1["DPMRData1frame<br/>Data without FEC"]
        Data2["DPMRData2frame<br/>Data with FEC"]
        End["DPMREndFrame<br/>End frame"]
    end
    
    subgraph "Header Types"
        CommStart["DPMRCommStartHeader"]
        ConnReq["DPMRConnReqHeader"]
        UnConnReq["DPMRUnConnReqHeader"]
        Ack["DPMRAckHeader"]
        SysReq["DPMRSysReqHeader"]
    end
    
    subgraph "Communication Modes"
        VoiceMode["DPMRVoiceMode"]
        VoiceSLD["DPMRVoiceSLDMode"]
        VoiceData["DPMRVoiceDataMode"]
        DataMode1["DPMRData1Mode"]
        DataMode2["DPMRData2Mode"]
        DataMode3["DPMRData3Mode"]
    end
    
    Header --> CommStart
    Header --> ConnReq
    Header --> UnConnReq
    Header --> Ack
    Header --> SysReq
    
    Payload --> Voice
    Payload --> DataVoice
    Payload --> Data1
    Payload --> Data2
    
    Voice --> VoiceMode
    Voice --> VoiceSLD
    DataVoice --> VoiceData
    Data1 --> DataMode1
    Data2 --> DataMode2
```

**Sources:** [dpmr.h:31-77](), [dpmr.cpp:69-79]()

### SuperFrame Structure

dPMR superframes consist of four individual frames, each containing Control Channel (CCH) and Traffic Channel (TCH) components:

| Frame | Structure | Purpose |
|-------|-----------|---------|
| Frame 0 | CCH0 (36 symbols) + TCH0 (144 symbols) + CC0 (12 symbols) | Initial frame with color code |
| Frame 1 | CCH1 (36 symbols) + TCH1 (144 symbols) + FS2 (12 symbols) | Continuation with sync pattern |
| Frame 2 | CCH2 (36 symbols) + TCH2 (144 symbols) + CC1 (12 symbols) | Second color code |
| Frame 3 | CCH3 (36 symbols) + TCH3 (144 symbols) | Final frame |

**Sources:** [dpmr.cpp:392-461]()

## State Machine Operation

The dPMR decoder operates through a finite state machine that processes frames sequentially:

```mermaid
stateDiagram-v2
    [*] --> DPMRHeader
    
    DPMRHeader --> DPMRPostFrame : "processHeader()<br/>Header complete"
    DPMRPostFrame --> DPMRSuperFrame : "FS2 sync found"
    DPMRPostFrame --> DPMREnd : "FS3 sync found"
    DPMRPostFrame --> DPMRExtSearch : "No sync found"
    DPMRPostFrame --> [*] : "Preamble detected"
    
    DPMRExtSearch --> DPMRSuperFrame : "FS2 sync found"
    DPMRExtSearch --> [*] : "Timeout/Preamble"
    
    DPMRSuperFrame --> DPMRPostFrame : "Superframe complete"
    DPMRSuperFrame --> [*] : "Sync loss"
    
    DPMREnd --> [*] : "End frame complete"
    
    note right of DPMRHeader
        processHeader()
        Decode HI0, CC, HI1
    end note
    
    note right of DPMRSuperFrame
        processSuperFrame()
        Process CCH and TCH
    end note
    
    note right of DPMRExtSearch
        processExtSearch()
        Extensive sync search
    end note
```

**Sources:** [dpmr.h:106-113](), [dpmr.cpp:132-154]()

## Synchronization Patterns

dPMR uses four distinct synchronization patterns for frame identification:

| Pattern | Purpose | Length | Tolerance |
|---------|---------|---------|-----------|
| `SyncDPMRFS1` | Non-packet data header | 24 symbols | 2 errors |
| `SyncDPMRFS4` | Packet data header | 24 symbols | 2 errors |
| `SyncDPMRFS2` | Superframe sync | 12 symbols | 1 error |
| `SyncDPMRFS3` | End frame sync | 12 symbols | 1 error |

**Sources:** [dsd_sync.cpp:34-37](), [dsd_sync.cpp:66-69]()

## Processing Pipeline

The dPMR processing pipeline handles different frame components through specialized methods:

```mermaid
flowchart TD
    Input["Raw dibits from<br/>DSDSymbol"]
    
    subgraph "Frame Processing"
        Header["processHeader()<br/>HI0 + CC + HI1"]
        PostFrame["processPostFrame()<br/>Sync detection"]
        SuperFrame["processSuperFrame()<br/>CCH + TCH processing"]
        EndFrame["processEndFrame()<br/>Termination"]
    end
    
    subgraph "Component Processing"
        ColourCode["processColourCode()<br/>12-bit color code"]
        CCH["processCCH()<br/>Control Channel<br/>Hamming(12,8) + CRC7"]
        TCH["processTCH()<br/>Traffic Channel"]
        VoiceFrame["processVoiceFrame()<br/>AMBE voice data"]
    end
    
    subgraph "Error Correction"
        Hamming["Hamming_12_8<br/>decoder"]
        CRC7["checkCRC7()<br/>Control data"]
        CRC8["checkCRC8()<br/>Header data"]
        Scrambling["LFSRGenerator<br/>De-scrambling"]
    end
    
    Input --> Header
    Input --> PostFrame
    Input --> SuperFrame
    Input --> EndFrame
    
    SuperFrame --> ColourCode
    SuperFrame --> CCH
    SuperFrame --> TCH
    
    CCH --> Hamming
    CCH --> CRC7
    Header --> CRC8
    
    TCH --> VoiceFrame
    VoiceFrame --> Scrambling
    
    style Input fill:#e1f5fe
    style VoiceFrame fill:#e8f5e8
```

**Sources:** [dpmr.cpp:156-710]()

## Voice Processing

Voice frame processing extracts AMBE voice data and prepares it for audio reconstruction:

### AMBE Interleaving

dPMR uses specific interleaving patterns for AMBE voice data:

```mermaid
graph LR
    subgraph "Interleave Arrays"
        rW["rW[36]<br/>AMBE frame W index"]
        rX["rX[36]<br/>AMBE frame X index"] 
        rY["rY[36]<br/>AMBE frame Y index"]
        rZ["rZ[36]<br/>AMBE frame Z index"]
    end
    
    subgraph "Voice Processing"
        Dibit["Input dibit<br/>from TCH"]
        Bit1["Bit 1<br/>dibit >> 1"]
        Bit0["Bit 0<br/>dibit & 1"]
        AmbeFrame["ambe_fr[w][x]<br/>ambe_fr[y][z]"]
        MBEDecoder["m_mbeDecoder1<br/>processFrame()"]
    end
    
    Dibit --> Bit1
    Dibit --> Bit0
    
    rW --> AmbeFrame
    rX --> AmbeFrame
    rY --> AmbeFrame
    rZ --> AmbeFrame
    
    Bit1 --> AmbeFrame
    Bit0 --> AmbeFrame
    AmbeFrame --> MBEDecoder
```

**Sources:** [dpmr.cpp:30-65](), [dpmr.cpp:711-746]()

## Error Correction

dPMR implements multiple error correction mechanisms:

### CRC Checking

Two CRC algorithms protect different data types:

- **CRC7**: Protects Control Channel data (41 bits + 7 CRC bits)
- **CRC8**: Protects Header data (72 bits + 8 CRC bits)

### Hamming Code

Control Channel data uses Hamming(12,8) error correction, processing 72 bits with 6 parity blocks.

### Scrambling

A Linear Feedback Shift Register (LFSR) generator provides scrambling/descrambling:

```mermaid
graph LR
    subgraph "LFSRGenerator"
        SR["m_sr = 0x3FF<br/>10-bit shift register"]
        Feedback["feedback = (sr>>4) ^ (sr&1)<br/>XOR bits 4 and 0"]
        Next["next()<br/>Returns LSB"]
    end
    
    SR --> Feedback
    Feedback --> SR
    SR --> Next
    
    subgraph "Scrambling Application"
        ScrambleBits["m_scrambleBits[120]<br/>Pre-computed sequence"]
        InputBit["Input bit"]
        OutputBit["output = input ^ scramble"]
    end
    
    Next --> ScrambleBits
    ScrambleBits --> OutputBit
    InputBit --> OutputBit
```

**Sources:** [dpmr.cpp:763-861](), [dpmr.cpp:786-835]()

## Control Channel Processing

Control Channel (CCH) frames carry essential communication metadata:

### CCH Data Structure

| Field | Bits | Description |
|-------|------|-------------|
| Frame Number | 2 | Superframe position (0-3) |
| Called ID | 24 | Destination radio ID |
| Own ID | 24 | Source radio ID |
| Mode | 3 | Communication mode |
| Format | 4 | Communication format |
| CRC7 | 7 | Error detection |

### ID Reconstruction

Radio IDs are transmitted across two frames due to CCH size limitations:

- **Frame 0**: Called ID upper 12 bits
- **Frame 1**: Called ID lower 12 bits  
- **Frame 2**: Own ID upper 12 bits
- **Frame 3**: Own ID lower 12 bits

**Sources:** [dpmr.cpp:545-697]()

## Integration Points

The dPMR decoder integrates with the broader dsdcc architecture through several key interfaces:

- **DSDDecoder**: Main orchestration and state management
- **DSDSymbol**: Symbol-level input processing
- **DSDMBEDecoder**: Voice frame reconstruction
- **DSDSync**: Synchronization pattern matching
- **DSDLogger**: Debug and status logging

**Sources:** [dpmr.h:132](), [dpmr.cpp:82-111]()

---

# Page: D-Star Protocol

# D-Star Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dstar.cpp](dstar.cpp)
- [dstar.h](dstar.h)

</details>



This document covers the D-Star digital radio protocol implementation in dsdcc, focusing on frame processing, voice/data decoding, and slow data extraction. The D-Star decoder is implemented in the `DSDDstar` class which handles the complete D-Star protocol stack including voice frames, data frames, header decoding, and auxiliary data processing.

For information about the overall signal processing pipeline that feeds into D-Star decoding, see [Signal Processing Pipeline](#2.1). For details about MBE voice decoding used by D-Star, see [MBE Voice Decoding](#4.1).

## Protocol Overview and State Machine

The D-Star protocol implementation operates as a state machine that processes different frame types in sequence. The protocol alternates between voice frames and data frames, with periodic sync frames for synchronization.

### D-Star Frame State Machine

```mermaid
stateDiagram-v2
    [*] --> "DStarVoiceFrame"
    "DStarVoiceFrame" --> "DStarDataFrame" : "m_symbolIndex == 71"
    "DStarDataFrame" --> "DStarVoiceFrame" : "m_symbolIndex == 23"
    "DStarVoiceFrame" --> "DStarSyncFrame" : "m_voiceFrameCount >= 20"
    "DStarSyncFrame" --> "DStarVoiceFrame" : "Sync detected"
    "DStarSyncFrame" --> "[*]" : "Termination sequence"
    "DStarSyncFrame" --> "[*]" : "Lost sync (m_symbolIndex >= 72)"
    
    note right of "DStarVoiceFrame" : "processVoice()\n72 symbols\nMBE voice data"
    note right of "DStarDataFrame" : "processData()\n24 symbols\nSlow data"
    note right of "DStarSyncFrame" : "processSync()\nSync pattern or termination"
```

The state machine is controlled by the `DStarFrameTYpe` enum and managed through the `m_frameType` member variable. Each frame type has a specific symbol count and processing function.

**Sources:** [dstar.h:51-56](), [dstar.cpp:201-215]()

### D-Star Protocol Class Structure

```mermaid
classDiagram
    class DSDDstar {
        -DSDDecoder* m_dsdDecoder
        -int m_voiceFrameCount
        -DStarFrameTYpe m_frameType
        -int m_symbolIndex
        -int m_symbolIndexHD
        -Viterbi3 m_viterbi
        -DStarCRC m_crcDStar
        -DStarHeader m_header
        -DStarSlowData m_slowData
        -DPRS m_dprs
        +process()
        +processVoice()
        +processData()
        +processSync()
        +processHD()
        +dstar_header_decode()
    }
    
    class DStarHeader {
        -string m_rpt1
        -string m_rpt2
        -string m_yourSign
        -string m_mySign
        +setRpt1()
        +setRpt2()
        +setYourSign()
        +setMySign()
    }
    
    class DStarSlowData {
        -int counter
        -char radioHeader[41]
        -char text[21]
        -char gpsNMEA[256]
        -DStarSlowDataType currentDataType
        +init()
    }
    
    class DPRS {
        -float m_lon
        -float m_lat
        -LocPoint m_locPoint
        +matchDSTAR()
        +getCRC()
    }
    
    DSDDstar --> DStarHeader
    DSDDstar --> DStarSlowData
    DSDDstar --> DPRS
```

**Sources:** [dstar.h:31-35](), [dstar.h:58-118](), [dstar.h:133-167](), [dstar.h:169-182]()

## Voice Frame Processing  

Voice frames contain 72 symbols of MBE-encoded audio data. The `processVoice()` function extracts voice bits and arranges them according to the D-Star voice frame format using predefined mapping tables.

### Voice Frame Symbol Mapping

The voice frame processing uses two lookup tables (`dW` and `dX`) that map the 72 input symbols to specific positions in the MBE frame structure:

| Symbol Range | Purpose | Mapping Tables |
|--------------|---------|----------------|
| 0-71 | MBE voice bits | `dW[72]` and `dX[72]` arrays |
| N/A | Frame synchronization | `m_symbolIndex` counter |
| N/A | DVSI frame storage | `storeSymbolDV()` function |

The voice processing extracts dibits from symbols and stores them in the `ambe_fr` array using the formula:
```
m_dsdDecoder->ambe_fr[*w][*x] = (1 & bit)
```

**Sources:** [dstar.cpp:217-258](), [dstar.cpp:34-83](), [dstar.cpp:85-134]()

### Voice Frame Processing Flow

```mermaid
flowchart TD
    A["processVoice()"] --> B["getDibit()"]
    B --> C["m_symbolIndex == 0?"]
    C -->|Yes| D["initVoiceFrame()"]
    C -->|No| E["Map to ambe_fr[*w][*x]"]
    D --> E
    E --> F["storeSymbolDV(bit)"]
    F --> G["m_symbolIndex == 71?"]
    G -->|No| H["m_symbolIndex++"]
    G -->|Yes| I["m_mbeDecoder1.processFrame()"]
    I --> J["m_voiceFrameCount < 20?"]
    J -->|Yes| K["m_frameType = DStarDataFrame"]
    J -->|No| L["m_frameType = DStarSyncFrame"]
    H --> A
    K --> M["Next frame"]
    L --> M
```

**Sources:** [dstar.cpp:217-258](), [dstar.cpp:183-190]()

## Data Frame and Slow Data Processing

Data frames contain 24 symbols that carry slow data information including station identifiers, GPS coordinates, and text messages. The slow data is descrambled and processed according to its type.

### Slow Data Types and Processing

```mermaid
flowchart TD
    A["processData()"] --> B["Collect 24 symbols"]
    B --> C["Descramble with XOR pattern\n0x70, 0x4f, 0x93"]
    C --> D["processSlowData()"]
    D --> E{"dataType from\nfirst frame?"}
    E -->|"0"| F["DStarSlowData0"]
    E -->|"1"| G["DStarSlowData1"] 
    E -->|"2"| H["DStarSlowData2"]
    E -->|"3"| I["DStarSlowDataGPS"]
    E -->|"4"| J["DStarSlowDataText"]
    E -->|"5"| K["DStarSlowDataHeader"]
    E -->|"6"| L["DStarSlowDataFiller"]
    F --> M["processSlowDataGroup()"]
    G --> M
    H --> M
    I --> N["GPS NMEA processing"]
    J --> O["Text message extraction"]
    K --> P["Radio header CRC check"]
    L --> M
    N --> M
    O --> M
    P --> M
```

The slow data processing handles different data types identified by a 4-bit type field in the first byte:

| Type | Name | Purpose | Counter |
|------|------|---------|---------|
| 0-2 | `DStarSlowData0-2` | Reserved | Variable |
| 3 | `DStarSlowDataGPS` | GPS/DPRS data | Variable |
| 4 | `DStarSlowDataText` | Text messages | 5 bytes |
| 5 | `DStarSlowDataHeader` | Station header | Variable |
| 6 | `DStarSlowDataFiller` | Padding | 2 bytes |

**Sources:** [dstar.cpp:260-303](), [dstar.cpp:305-391](), [dstar.h:121-131]()

### DPRS GPS Processing

The D-Star implementation includes DPRS (D-Star Packet Reporting System) support for GPS position reporting. GPS data is transmitted in NMEA format within slow data frames.

```mermaid
flowchart TD
    A["processDPRS()"] --> B["Check for '$$CRC' prefix"]
    B -->|Found| C["Extract CRC from position 5-8"]
    B -->|Not found| D["Ignore frame"]
    C --> E["m_crcDStar.check_crc()"]
    E -->|Valid| F["m_dprs.matchDSTAR()"]
    E -->|Invalid| D
    F -->|Matched| G["Extract lat/lon from DSTAR*:/ format"]
    F -->|No match| D
    G --> H["Convert to decimal degrees"]
    H --> I["Calculate bearing and distance"]
    I --> J["Update m_slowData.locator"]
```

The DPRS parser specifically looks for the `DSTAR*:/` format within the NMEA sentence and extracts coordinates in the format `DDMMmmN/DDDMMmmE` where:
- `DD`/`DDD` = degrees
- `MM` = minutes  
- `mm` = fractional minutes
- `N/S` = latitude hemisphere
- `E/W` = longitude hemisphere

**Sources:** [dstar.cpp:574-597](), [dstar.cpp:608-648]()

## Header Decoding

D-Star headers contain station identification and routing information transmitted at the beginning of a transmission. The header decoding process involves descrambling, deinterleaving, and Viterbi decoding.

### Header Processing Pipeline

```mermaid
flowchart TD
    A["processHD()"] --> B["m_symbolIndexHD == 659?"]
    B -->|No| C["m_symbolIndexHD++"]
    B -->|Yes| D["dstar_header_decode()"]
    D --> E["Descramble::scramble(660 bits)"]
    E --> F["Descramble::deinterleave()"]
    F --> G["m_viterbi.decodeFromBits(660 → 330 bits)"]
    G --> H["Convert 328 bits to 41 bytes"]
    H --> I["Extract header fields"]
    I --> J["RPT2: bytes 3-10"]
    J --> K["RPT1: bytes 11-18"] 
    K --> L["YOUR: bytes 19-26"]
    L --> M["MY: bytes 27-34 + 35-38"]
    M --> N["Log header information"]
    C --> A
```

The header decoding extracts the following fields from the 41-byte header:

| Field | Byte Range | Description |
|-------|------------|-------------|
| RPT2 | 3-10 | Second repeater callsign |
| RPT1 | 11-18 | First repeater callsign |  
| YOUR | 19-26 | Destination callsign |
| MY | 27-34, 35-38 | Source callsign + suffix |

**Sources:** [dstar.cpp:493-509](), [dstar.cpp:511-560]()

## Synchronization and Termination

The D-Star protocol uses sync patterns and termination sequences to maintain frame alignment and detect end of transmission.

### Sync Pattern Detection

```mermaid
flowchart TD
    A["processSync()"] --> B["m_symbolIndex >= 72?"]
    B -->|Yes| C["Lost sync - resetFrameSync()"]
    B -->|No| D["m_symbolIndex >= 12?"]
    D -->|Yes| E["DSDSync::matchSome(24 bits)"]
    D -->|No| F["m_symbolIndex++"]
    E --> G["isMatching(SyncDStar)?"]
    G -->|Yes| H["Reset to voice frame"]
    G -->|No| I["m_symbolIndex >= 36?"]
    I -->|Yes| J["Check termination sequence"]
    I -->|No| F
    J --> K["memcmp with m_terminationSequence?"]
    K -->|Match| L["End transmission"]
    K -->|No match| F
    H --> M["Continue processing"]
    C --> N["End"]
    L --> N
    F --> A
```

The termination sequence is a 48-symbol pattern that signals the end of a D-Star transmission:

```
m_terminationSequence[48] = {
    3,1,3,1,3,1,3,1,3,1,3,1,3,1,3,1,
    3,1,3,1,3,1,3,1,3,1,3,1,3,1,3,1,
    1,1,1,3,1,1,3,3,1,3,1,3,3,3,3,1
}
```

**Sources:** [dstar.cpp:448-491](), [dstar.cpp:28-32]()

## API Interface

The `DSDDstar` class provides public methods to access decoded D-Star information:

| Method | Return Type | Purpose |
|--------|-------------|---------|
| `getRpt1()` | `const std::string&` | First repeater callsign |
| `getRpt2()` | `const std::string&` | Second repeater callsign |
| `getYourSign()` | `const std::string&` | Destination callsign |
| `getMySign()` | `const std::string&` | Source callsign |
| `getInfoText()` | `const char*` | Text message from slow data |
| `getLocator()` | `const char*` | Grid locator from GPS |
| `getBearing()` | `int` | Bearing to station |
| `getDistance()` | `float` | Distance to station |

**Sources:** [dstar.h:41-48]()

---

# Page: YSF (Yaesu System Fusion)

# YSF (Yaesu System Fusion)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ysf.cpp](ysf.cpp)
- [ysf.h](ysf.h)

</details>



This document covers the YSF (Yaesu System Fusion) protocol implementation in dsdcc, including frame structure, voice/data processing, and integration with the main decoder pipeline. YSF is a digital radio protocol developed by Yaesu that supports both voice communication and data transmission over amateur radio frequencies.

For information about the overall digital radio protocol architecture, see [Digital Radio Protocols](#3). For details about audio processing and MBE decoding, see [Audio Processing](#4).

## Protocol Overview

The YSF protocol is implemented through the `DSDYSF` class, which handles frame synchronization, FICH (Frame Information Channel Header) decoding, and processing of various frame types including voice and data frames. YSF frames are 480 dibits long with a 20-dibit sync pattern.

```mermaid
graph TB
    subgraph "YSF Frame Structure"
        SYNC["Sync Pattern<br/>20 dibits"]
        FICH["FICH<br/>100 dibits<br/>Frame Information"]
        PAYLOAD["Payload<br/>360 dibits<br/>Voice/Data Content"]
    end
    
    subgraph "Frame Types"
        HEADER["Header Frame<br/>FIHeader<br/>Call Signaling Data"]
        COMM["Communication Frame<br/>FICommunication<br/>Voice/Data Content"]
        TERM["Terminator Frame<br/>FITerminator<br/>End of Transmission"]
        TEST["Test Frame<br/>FITest<br/>System Testing"]
    end
    
    subgraph "Data Types"
        VD1["Voice/Data Type 1<br/>DTVoiceData1<br/>AMBE 3600x2450"]
        VD2["Voice/Data Type 2<br/>DTVoiceData2<br/>AMBE 2450"]
        VFR["Voice Full Rate<br/>DTVoiceFullRate<br/>IMBE 7200x4400"]
        DFR["Data Full Rate<br/>DTDataFullRate<br/>Full Data Channel"]
    end
    
    SYNC --> FICH
    FICH --> PAYLOAD
    
    FICH --> HEADER
    FICH --> COMM
    FICH --> TERM
    FICH --> TEST
    
    COMM --> VD1
    COMM --> VD2
    COMM --> VFR
    COMM --> DFR
```

Sources: [ysf.h:38-68](), [ysf.cpp:167-186]()

## FICH Processing

The Frame Information Channel Header (FICH) contains critical metadata about each YSF frame. The FICH is processed through Viterbi decoding, Golay error correction, and CRC verification.

```mermaid
graph LR
    subgraph "FICH Processing Pipeline"
        RAW["Raw FICH Dibits<br/>m_fichRaw[100]"]
        DEINT["De-interleaving<br/>m_fichInterleave"]
        VIT["Viterbi Decoder<br/>m_viterbiFICH"]
        GOLAY["Golay 24,12 FEC<br/>m_golay_24_12"]
        CRC["CRC16 Check<br/>m_crc"]
        FICH_STRUCT["FICH Structure<br/>Frame Information"]
    end
    
    RAW --> DEINT
    DEINT --> VIT
    VIT --> GOLAY
    GOLAY --> CRC
    CRC --> FICH_STRUCT
    
    subgraph "FICH Content"
        FI["Frame Information<br/>FI: 2 bits"]
        CM["Call Mode<br/>CM: 2 bits"]
        DT["Data Type<br/>DT: 2 bits"]
        FN["Frame Number<br/>FN: 3 bits"]
        MR["Message Routing<br/>MR: 3 bits"]
    end
    
    FICH_STRUCT --> FI
    FICH_STRUCT --> CM
    FICH_STRUCT --> DT
    FICH_STRUCT --> FN
    FICH_STRUCT --> MR
```

The `FICH` struct provides accessor methods for extracting frame parameters:

| Field | Bits | Method | Purpose |
|-------|------|--------|---------|
| Frame Information | 31:30 | `getFrameInformation()` | Header/Communication/Terminator/Test |
| Call Mode | 27:26 | `getCallMode()` | Group/Individual/RadioID calling |
| Data Type | 9:8 | `getDataType()` | Voice/Data format selection |
| Frame Number | 21:19 | `getFrameNumber()` | Current frame in sequence |
| Message Routing | 13:11 | `getMessageRouting()` | Direct/Uplink/Downlink routing |

Sources: [ysf.h:78-182](), [ysf.cpp:313-351]()

## Frame Processing State Machine

The `DSDYSF::process()` method implements a state machine that processes symbols based on their position within the 480-dibit YSF frame.

```mermaid
stateDiagram-v2
    [*] --> FICH_Processing
    
    state "FICH Processing" as FICH_Processing {
        [*] --> Collect_FICH_Symbols
        Collect_FICH_Symbols --> FICH_Complete : symbolIndex == 99
        FICH_Complete --> [*]
    }
    
    FICH_Processing --> Frame_Processing : symbolIndex >= 100
    
    state "Frame Processing" as Frame_Processing {
        [*] --> Check_Frame_Type
        
        Check_Frame_Type --> Header_Processing : FIHeader
        Check_Frame_Type --> Communication_Processing : FICommunication
        Check_Frame_Type --> Terminator_Processing : FITerminator
        
        state "Communication Processing" as Communication_Processing {
            [*] --> Check_Data_Type
            Check_Data_Type --> VD1_Processing : DTVoiceData1
            Check_Data_Type --> VD2_Processing : DTVoiceData2
            Check_Data_Type --> VFR_Processing : DTVoiceFullRate
            Check_Data_Type --> Data_Processing : DTDataFullRate
        }
        
        Header_Processing --> [*]
        Communication_Processing --> [*]
        Terminator_Processing --> [*]
    }
    
    Frame_Processing --> Frame_Complete : symbolIndex >= 460
    Frame_Complete --> [*]
```

Sources: [ysf.cpp:236-311]()

## Voice Processing

YSF supports multiple voice encoding formats, each with different bit rates and processing requirements:

### Voice/Data Type 1 (VD1) - AMBE 3600x2450

VD1 frames contain both voice and data channels, using AMBE encoding at 3600 bps voice with 2450 bps FEC.

```mermaid
graph TB
    subgraph "VD1 Frame Structure"
        DCH0["DCH(0)<br/>36 dibits<br/>Data Channel"]
        VCH0["VCH(0)<br/>36 dibits<br/>Voice Channel"]
        DCH1["DCH(1)<br/>36 dibits"]
        VCH1["VCH(1)<br/>36 dibits"]
        DCH2["DCH(2)<br/>36 dibits"]
        VCH2["VCH(2)<br/>36 dibits"]
        DCH3["DCH(3)<br/>36 dibits"]
        VCH3["VCH(3)<br/>36 dibits"]
        DCH4["DCH(4)<br/>36 dibits"]
        VCH4["VCH(4)<br/>36 dibits"]
    end
    
    subgraph "AMBE Processing"
        DEINT["De-interleaving<br/>rW, rX, rY, rZ arrays"]
        AMBE_FRAME["AMBE Frame<br/>ambe_fr[4][24]"]
        MBE_DEC["MBE Decoder<br/>m_mbeDecoder1"]
        DVSI["DVSI Frame<br/>m_mbeDVFrame1[9]"]
    end
    
    VCH0 --> DEINT
    VCH1 --> DEINT
    VCH2 --> DEINT
    VCH3 --> DEINT
    VCH4 --> DEINT
    
    DEINT --> AMBE_FRAME
    DEINT --> DVSI
    AMBE_FRAME --> MBE_DEC
```

Sources: [ysf.cpp:473-541](), [ysf.cpp:761-787]()

### Voice/Data Type 2 (VD2) - AMBE 2450

VD2 uses a lower bit rate AMBE encoding with different interleaving and error correction.

```mermaid
graph TB
    subgraph "VD2 Processing"
        RAW_BITS["Raw Bits<br/>m_vd2BitsRaw[104]"]
        DEINT_DEWHITE["De-interleave & De-whiten<br/>m_vd2Interleave + PN sequence"]
        MAJORITY["Majority Vote Decoding<br/>3-bit to 1-bit"]
        MBE_BITS["MBE Bits<br/>m_vd2MBEBits[72]"]
        DVSI_FRAME["DVSI Frame<br/>m_mbeDVFrame1[9]"]
    end
    
    RAW_BITS --> DEINT_DEWHITE
    DEINT_DEWHITE --> MAJORITY
    MAJORITY --> MBE_BITS
    MBE_BITS --> DVSI_FRAME
```

Sources: [ysf.cpp:629-683]()

### Voice Full Rate (VFR) - IMBE 7200x4400

VFR provides the highest quality voice using IMBE encoding at 7200 bps with 4400 bps FEC.

```mermaid
graph TB
    subgraph "VFR Processing"
        VFR_RAW["Raw VFR Bits<br/>m_vfrBitsRaw[144]"]
        DEINT["De-interleaving<br/>m_vfrInterleave"]
        DESCRAMBLE["Descrambling<br/>scrambleVFR()"]
        FEC["Forward Error Correction"]
        VFR_BITS["VFR Bits<br/>m_vfrBits[88]"]
        DVSI_18["DVSI Frame<br/>18 bytes"]
    end
    
    subgraph "FEC Processing"
        U0["u0: Golay 23,12<br/>GolayMBE::mbe_golay2312"]
        U1["u1: Golay 23,12"]
        U2["u2: Golay 23,12"]
        U3["u3: Golay 23,12"]
        U4["u4: Hamming 15,11<br/>HammingMBE::mbe_hamming1511"]
        U5["u5: Hamming 15,11"]
        U6["u6: Hamming 15,11"]
        U7["u7: Unprotected<br/>7 bits direct copy"]
    end
    
    VFR_RAW --> DEINT
    DEINT --> DESCRAMBLE
    DESCRAMBLE --> FEC
    
    FEC --> U0
    FEC --> U1
    FEC --> U2
    FEC --> U3
    FEC --> U4
    FEC --> U5
    FEC --> U6
    FEC --> U7
    
    U0 --> VFR_BITS
    U1 --> VFR_BITS
    U2 --> VFR_BITS
    U3 --> VFR_BITS
    U4 --> VFR_BITS
    U5 --> VFR_BITS
    U6 --> VFR_BITS
    U7 --> VFR_BITS
    
    VFR_BITS --> DVSI_18
```

Sources: [ysf.cpp:685-759](), [ysf.cpp:789-849]()

## Call Signaling Data (CSD)

YSF frames carry call signaling data that identifies stations and routing information. This data is extracted from DCH (Data Channel) portions and includes callsigns, radio IDs, and repeater information.

### CSD Processing

```mermaid
graph TB
    subgraph "CSD Types"
        CSD1["CSD1<br/>Destination & Source"]
        CSD2["CSD2<br/>Downlink & Uplink"]
        CSD3["CSD3<br/>Supplementary Info"]
    end
    
    subgraph "Call Mode Processing"
        CALLSIGN_MODE["Callsign Mode<br/>10-character strings"]
        RADIO_ID_MODE["Radio ID Mode<br/>5-character IDs"]
    end
    
    subgraph "Data Extraction"
        DCH_RAW["DCH Raw Data<br/>m_dch1Raw, m_dch2Raw"]
        VITERBI["Viterbi Decoding<br/>m_viterbiFICH"]
        CRC_CHECK["CRC16 Validation<br/>checkCRC16()"]
        STORAGE["String Storage<br/>m_dest, m_src, etc."]
    end
    
    CSD1 --> CALLSIGN_MODE
    CSD1 --> RADIO_ID_MODE
    CSD2 --> CALLSIGN_MODE
    CSD3 --> CALLSIGN_MODE
    
    DCH_RAW --> VITERBI
    VITERBI --> CRC_CHECK
    CRC_CHECK --> STORAGE
```

### CSD Data Fields

| CSD Type | Field | Size | Storage Variable | Purpose |
|----------|-------|------|------------------|---------|
| CSD1 | Destination | 10 chars | `m_dest` | Target callsign |
| CSD1 | Source | 10 chars | `m_src` | Source callsign |
| CSD1 | Dest ID | 5 chars | `m_destId` | Target radio ID |
| CSD1 | Src ID | 5 chars | `m_srcId` | Source radio ID |
| CSD2 | Downlink | 10 chars | `m_downlink` | Repeater downlink |
| CSD2 | Uplink | 10 chars | `m_uplink` | Repeater uplink |
| CSD3 | Rem1-4 | 5 chars each | `m_rem1-4` | Supplementary data |

Sources: [ysf.cpp:425-471](), [ysf.h:255-264]()

## Integration with DSDDecoder

The `DSDYSF` class integrates with the main `DSDDecoder` through several key interfaces:

```mermaid
graph LR
    subgraph "DSDDecoder Interface"
        SYMBOL["DSDSymbol<br/>getDibit()"]
        VOICE_FLAG["m_voice1On<br/>Voice Activity"]
        MBE_RATE["m_mbeRate<br/>Codec Selection"]
        MBE_DECODER["m_mbeDecoder1<br/>Voice Processing"]
        DVSI_FRAME["m_mbeDVFrame1<br/>Hardware Support"]
        DVSI_READY["m_mbeDVReady1<br/>Frame Ready Flag"]
    end
    
    subgraph "DSDYSF Processing"
        PROCESS["process()<br/>Main Processing Loop"]
        FICH_PROC["processFICH()<br/>Header Processing"]
        VOICE_PROC["Voice Processing<br/>VD1/VD2/VFR"]
        DATA_PROC["Data Processing<br/>CSD Extraction"]
    end
    
    SYMBOL --> PROCESS
    PROCESS --> FICH_PROC
    PROCESS --> VOICE_PROC
    PROCESS --> DATA_PROC
    
    VOICE_PROC --> VOICE_FLAG
    VOICE_PROC --> MBE_RATE
    VOICE_PROC --> MBE_DECODER
    VOICE_PROC --> DVSI_FRAME
    VOICE_PROC --> DVSI_READY
```

### MBE Rate Configuration

YSF configures different MBE rates based on the data type:

| Data Type | MBE Rate | Constant | Voice Format |
|-----------|----------|----------|--------------|
| DTVoiceData1 | 3600x2450 | `DSDMBERate3600x2450` | AMBE |
| DTVoiceData2 | 2450 | `DSDMBERate2450` | AMBE |
| DTVoiceFullRate | 4400 | `DSDMBERate4400` | IMBE |

Sources: [ysf.cpp:283-292](), [ysf.h:227]()

## Constants and Interleaving Matrices

The YSF implementation uses several pre-computed interleaving matrices for different data types:

| Matrix | Size | Purpose |
|--------|------|---------|
| `m_fichInterleave` | 100 | FICH symbol de-interleaving |
| `m_dchInterleave` | 180 | DCH data channel de-interleaving |
| `m_vd2Interleave` | 104 | VD2 voice channel de-interleaving |
| `m_vd2DVSIInterleave` | 49 | VD2 DVSI hardware format |
| `m_vfrInterleave` | 144 | VFR voice frame de-interleaving |
| `rW`, `rX`, `rY`, `rZ` | 36 each | AMBE 3600x2450 bit positioning |

Sources: [ysf.cpp:24-165](), [ysf.h:268-277]()

---

# Page: Audio Processing

# Audio Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dsd_decoder.cpp](dsd_decoder.cpp)
- [dsd_mbe.cpp](dsd_mbe.cpp)
- [dsd_mbe.h](dsd_mbe.h)

</details>



This document covers the audio processing pipeline in dsdcc, which transforms decoded digital voice frames into PCM audio output. The system handles Multi-Band Excitation (MBE) voice decoding, audio post-processing, and output generation.

For information about specific MBE voice decoding implementation details, see [MBE Voice Decoding](#4.1). For protocol-specific voice frame handling, see [Digital Radio Protocols](#3).

## Audio Processing Architecture

The audio processing system centers around the `DSDMBEDecoder` class, which handles voice synthesis from digital radio protocols. Two decoder instances operate in parallel to support TDMA protocols like DMR that transmit multiple voice streams simultaneously.

```mermaid
graph TB
    subgraph "Protocol Decoders"
        DMR["DSDDMR"]
        NXDN["DSDNXDN"] 
        DPMR["DSDdPMR"]
        DSTAR["DSDDstar"]
        YSF["DSDYSF"]
    end
    
    subgraph "Audio Processing Core"
        MBE1["DSDMBEDecoder m_mbeDecoder1"]
        MBE2["DSDMBEDecoder m_mbeDecoder2"]
        MBELIB["mbelib Integration"]
    end
    
    subgraph "Audio Post-Processing"
        GAIN["Auto Gain Control"]
        UPSAMPLE["Upsampling Filter"]
        STEREO["Stereo Processing"]
    end
    
    subgraph "Output"
        BUFFER["Audio Buffer"]
        PCM["PCM S16LE Output"]
    end
    
    DMR --> MBE1
    DMR --> MBE2
    NXDN --> MBE1
    DPMR --> MBE1
    DSTAR --> MBE1
    YSF --> MBE1
    
    MBE1 --> MBELIB
    MBE2 --> MBELIB
    
    MBELIB --> GAIN
    GAIN --> UPSAMPLE
    UPSAMPLE --> STEREO
    STEREO --> BUFFER
    BUFFER --> PCM
```

Sources: [dsd_decoder.cpp:28-44](), [dsd_mbe.h:29-99]()

## MBE Voice Decoding Process

The `DSDMBEDecoder` class processes voice frames using the mbelib library when available. Different MBE rates are supported depending on the protocol:

| Protocol | MBE Rate | Frame Size | Sample Rate |
|----------|----------|------------|-------------|
| DMR | 3600x2450 | 4x24 bits | 8 kHz |
| D-Star | 3600x2400 | 4x24 bits | 8 kHz |
| NXDN | 3600x2450 | 4x24 bits | 8 kHz |
| P25 | 7200x4400 | 8x23 bits | 8 kHz |

The decoder handles two main voice processing paths:

```mermaid
graph TD
    VOICE_FRAME["Voice Frame Data"]
    FRAME_CHECK{"Frame Type?"}
    FRAME_PROC["processFrame()"]
    DATA_PROC["processData()"]
    MBE_LIB["mbelib Processing"]
    AUDIO_POST["processAudio()"]
    SAMPLES["160 Audio Samples @ 8kHz"]
    
    VOICE_FRAME --> FRAME_CHECK
    FRAME_CHECK -->|"Structured Frame"| FRAME_PROC
    FRAME_CHECK -->|"Raw Data"| DATA_PROC
    FRAME_PROC --> MBE_LIB
    DATA_PROC --> MBE_LIB
    MBE_LIB --> AUDIO_POST
    AUDIO_POST --> SAMPLES
```

Sources: [dsd_mbe.cpp:86-127](), [dsd_mbe.cpp:129-165]()

## Audio Post-Processing Pipeline

After MBE decoding produces 160 samples at 8 kHz, several post-processing stages enhance the audio output:

### Automatic Gain Control

The system implements adaptive gain control to maintain consistent audio levels across different signal conditions:

```mermaid
graph LR
    SAMPLES["160 Audio Samples"]
    DETECT["Peak Detection"]
    HISTORY["25-Frame History Buffer"]
    CALC["Gain Calculation"]
    APPLY["Gain Application"]
    OUTPUT["Gain-Adjusted Samples"]
    
    SAMPLES --> DETECT
    DETECT --> HISTORY
    HISTORY --> CALC
    CALC --> APPLY
    SAMPLES --> APPLY
    APPLY --> OUTPUT
```

The gain control algorithm maintains a history buffer (`m_aout_max_buf[25]`) to track peak levels and applies gradual gain adjustments to prevent audio artifacts.

Sources: [dsd_mbe.cpp:172-254]()

### Upsampling and Filtering

Audio can be upsampled from 8 kHz to higher sample rates (up to 7x upsampling for 56 kHz output):

```mermaid
graph TD
    INPUT["8kHz Audio Sample"]
    FILTER_HP["High-Pass Filter (optional)"]
    INTERP["Triangle Interpolation"]
    FILTER_LP["Low-Pass Filter"]
    OUTPUT["Upsampled Samples"]
    
    INPUT --> FILTER_HP
    FILTER_HP --> INTERP
    INTERP --> FILTER_LP
    FILTER_LP --> OUTPUT
```

The upsampling uses triangle interpolation with configurable low-pass and high-pass filtering via the `DSDMBEAudioInterpolatorFilter` class.

Sources: [dsd_mbe.cpp:264-285](), [dsd_mbe.cpp:364-487]()

### Stereo Processing

For TDMA protocols like DMR, the system can output separate audio streams to left and right channels:

```mermaid
graph LR
    DECODER1["m_mbeDecoder1 (Slot 1)"]
    DECODER2["m_mbeDecoder2 (Slot 2)"]
    CHANNEL_CTRL["Channel Control m_channels"]
    STEREO_OUT["Stereo PCM Output"]
    
    DECODER1 --> CHANNEL_CTRL
    DECODER2 --> CHANNEL_CTRL
    CHANNEL_CTRL --> STEREO_OUT
```

Channel routing is controlled by the `m_channels` bitmask: bit 0 for left channel, bit 1 for right channel.

Sources: [dsd_mbe.cpp:299-321](), [dsd_decoder.cpp:1198-1210]()

## Audio Configuration Interface

The `DSDDecoder` class provides methods to configure audio processing parameters:

### Gain Control Configuration

Audio gain can be set to automatic mode (value 0.0) or manual mode with specific gain values:

- `setAudioGain(0.0f)` - Enable automatic gain control
- `setAudioGain(value)` - Set manual gain factor

Sources: [dsd_decoder.cpp:222-250]()

### Upsampling Configuration

Upsampling factors from 0 (no upsampling) to 7 (56 kHz output):

- `setUpsampling(factor)` - Configure upsampling multiplier
- Output sample rates: 8k, 16k, 24k, 32k, 40k, 48k, 56k Hz

Sources: [dsd_decoder.cpp:265-278]()

### Stereo and TDMA Configuration

For protocols supporting multiple simultaneous voice streams:

- `setStereo(bool)` - Enable stereo output mode
- `setTDMAStereo(bool)` - Configure TDMA slot-to-channel mapping

Sources: [dsd_decoder.cpp:280-284](), [dsd_decoder.cpp:1198-1210]()

## Integration with Protocol Decoders

Protocol decoders feed voice data to the MBE decoders through the main decoder orchestration. The `DSDDecoder` maintains decoder states and routes voice frames appropriately:

```mermaid
graph TB
    PROTOCOL["Protocol Decoder"]
    VOICE_STATE["m_voice1On / m_voice2On"]
    MBE_READY["m_mbeDVReady1"]
    DECODER_SEL{"Select Decoder"}
    MBE1["m_mbeDecoder1"]
    MBE2["m_mbeDecoder2"]
    
    PROTOCOL --> VOICE_STATE
    VOICE_STATE --> MBE_READY
    MBE_READY --> DECODER_SEL
    DECODER_SEL -->|"Slot 1"| MBE1
    DECODER_SEL -->|"Slot 2"| MBE2
```

The system tracks voice activity states and manages decoder availability to ensure proper audio output continuity.

Sources: [dsd_decoder.cpp:1194-1196](), [dsd_decoder.cpp:34-35]()

---

# Page: MBE Voice Decoding

# MBE Voice Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dsd_mbe.cpp](dsd_mbe.cpp)
- [dsd_mbe.h](dsd_mbe.h)

</details>



This document covers the Multi-Band Excitation (MBE) voice decoding system in dsdcc, which converts digital voice frames from various protocols into PCM audio output. The MBE decoder handles both IMBE (Improved Multi-Band Excitation) and AMBE (Advanced Multi-Band Excitation) voice codecs used by digital radio protocols.

For information about the overall audio processing pipeline, see [Audio Processing](#4). For details about protocol-specific voice frame extraction, see [Digital Radio Protocols](#3).

## MBE Decoder Architecture

The `DSDMBEDecoder` class serves as the central component for voice decoding, integrating with the external mbelib library for actual codec processing while handling audio post-processing internally.

### MBE Decoder System Overview

```mermaid
graph TB
    subgraph "Protocol Layer"
        DMR["DMR Protocol"]
        NXDN["NXDN Protocol"] 
        DPMR["dPMR Protocol"]
        DSTAR["D-Star Protocol"]
        YSF["YSF Protocol"]
    end
    
    subgraph "DSDMBEDecoder"
        DECODER["DSDMBEDecoder"]
        FRAME_PROC["processFrame()"]
        DATA_PROC["processData()"]
        AUDIO_PROC["processAudio()"]
        UPSAMPLE["upsample()"]
    end
    
    subgraph "External Libraries"
        MBELIB["mbelib"]
        SERIALDV["SerialDV"]
    end
    
    subgraph "Audio Output"
        TEMP_BUF["m_audio_out_temp_buf[160]"]
        FLOAT_BUF["m_audio_out_float_buf[1120]"]
        OUT_BUF["m_audio_out_buf[96000]"]
        PCM_OUT["PCM Audio Output"]
    end
    
    DMR --> DECODER
    NXDN --> DECODER
    DPMR --> DECODER
    DSTAR --> DECODER
    YSF --> DECODER
    
    DECODER --> FRAME_PROC
    DECODER --> DATA_PROC
    
    FRAME_PROC --> MBELIB
    DATA_PROC --> MBELIB
    FRAME_PROC -.-> SERIALDV
    DATA_PROC -.-> SERIALDV
    
    MBELIB --> TEMP_BUF
    SERIALDV -.-> TEMP_BUF
    
    TEMP_BUF --> AUDIO_PROC
    AUDIO_PROC --> UPSAMPLE
    UPSAMPLE --> FLOAT_BUF
    FLOAT_BUF --> OUT_BUF
    OUT_BUF --> PCM_OUT
```

Sources: [dsd_mbe.h:29-101](), [dsd_mbe.cpp:29-69]()

## MBE Rate Support

The decoder supports multiple MBE encoding rates corresponding to different digital radio standards:

| MBE Rate | Type | Bit Rate | Usage |
|----------|------|----------|--------|
| `DSDMBERate7200x4400` | IMBE | 7200/4400 | P25 Phase 1 |
| `DSDMBERate7100x4400` | IMBE | 7100/4400 | P25 Phase 2 |
| `DSDMBERate3600x2400` | AMBE | 3600/2400 | DMR, NXDN |
| `DSDMBERate3600x2450` | AMBE | 3600/2450 | Default AMBE |
| `DSDMBERate4400` | IMBE | 4400 | P25 data mode |
| `DSDMBERate2400` | AMBE | 2400 | AMBE data mode |
| `DSDMBERate2450` | AMBE | 2450 | AMBE data mode |

### MBE Processing Flow

```mermaid
flowchart TD
    INPUT["Voice Frame Input"]
    RATE_CHECK{"MBE Rate Detection"}
    
    RATE_CHECK -->|"DSDMBERate7200x4400"| IMBE7200["mbe_processImbe7200x4400Framef()"]
    RATE_CHECK -->|"DSDMBERate7100x4400"| IMBE7100["mbe_processImbe7100x4400Framef()"]
    RATE_CHECK -->|"DSDMBERate3600x2400"| AMBE2400["mbe_processAmbe3600x2400Framef()"]
    RATE_CHECK -->|"DSDMBERate3600x2450"| AMBE2450["mbe_processAmbe3600x2450Framef()"]
    RATE_CHECK -->|"DSDMBERate4400"| IMBE_DATA["mbe_processImbe4400Dataf()"]
    RATE_CHECK -->|"DSDMBERate2400"| AMBE_DATA2400["mbe_processAmbe2400Dataf()"]
    RATE_CHECK -->|"DSDMBERate2450"| AMBE_DATA2450["mbe_processAmbe2450Dataf()"]
    
    INPUT --> RATE_CHECK
    
    IMBE7200 --> TEMP_BUF["m_audio_out_temp_buf[160]"]
    IMBE7100 --> TEMP_BUF
    AMBE2400 --> TEMP_BUF
    AMBE2450 --> TEMP_BUF
    IMBE_DATA --> TEMP_BUF
    AMBE_DATA2400 --> TEMP_BUF
    AMBE_DATA2450 --> TEMP_BUF
    
    TEMP_BUF --> AUDIO_PROCESSING["processAudio()"]
```

Sources: [dsd_mbe.cpp:86-127](), [dsd_mbe.cpp:129-165]()

## Voice Frame Processing

The decoder provides two main entry points for voice data processing:

### Structured Frame Processing

The `processFrame()` method handles structured voice frames with organized data layouts:

- **IMBE Frames**: `imbe_fr[8][23]` - 8 blocks of 23 bytes each
- **AMBE Frames**: `ambe_fr[4][24]` - 4 blocks of 24 bytes each  
- **IMBE 7100 Frames**: `imbe7100_fr[7][24]` - 7 blocks of 24 bytes each

### Raw Data Processing

The `processData()` method handles raw voice data streams:

- **IMBE Data**: `imbe_data[88]` - 88 bytes of raw IMBE data
- **AMBE Data**: `ambe_data[49]` - 49 bytes of raw AMBE data

Both methods integrate with mbelib through the `DSDmbelibParms` structure containing current and previous voice parameters for frame continuity.

Sources: [dsd_mbe.cpp:86-127](), [dsd_mbe.cpp:129-165]()

## Audio Processing Pipeline

After MBE decoding, the audio undergoes several processing stages before final output:

### Audio Processing Architecture

```mermaid
flowchart TD
    MBE_OUT["MBE Decoder Output<br/>160 float samples @ 8kHz"]
    
    subgraph "Automatic Gain Control"
        PEAK_DETECT["Peak Detection<br/>25-frame history"]
        GAIN_CALC["Gain Calculation<br/>Target: 30000"]
        GAIN_APPLY["Gain Application<br/>Smooth transitions"]
    end
    
    subgraph "Upsampling"
        UPSAMPLE_CHECK{"Upsampling Factor"}
        TRIANGLE_INTERP["Triangle Interpolation"]
        LP_FILTER["Low-pass Filtering<br/>m_upsamplingFilter"]
    end
    
    subgraph "Output Formatting"
        STEREO_CHECK{"Stereo Mode?"}
        CHANNEL_SELECT["Channel Selection<br/>Left/Right/Both"]
        CLIPPING["Audio Clipping<br/>±32760"]
        BUFFER_OUT["Output Buffer<br/>m_audio_out_buf"]
    end
    
    MBE_OUT --> PEAK_DETECT
    PEAK_DETECT --> GAIN_CALC
    GAIN_CALC --> GAIN_APPLY
    
    GAIN_APPLY --> UPSAMPLE_CHECK
    UPSAMPLE_CHECK -->|"≥2"| TRIANGLE_INTERP
    UPSAMPLE_CHECK -->|"<2"| STEREO_CHECK
    
    TRIANGLE_INTERP --> LP_FILTER
    LP_FILTER --> STEREO_CHECK
    
    STEREO_CHECK -->|"Yes"| CHANNEL_SELECT
    STEREO_CHECK -->|"No"| CLIPPING
    CHANNEL_SELECT --> CLIPPING
    CLIPPING --> BUFFER_OUT
```

Sources: [dsd_mbe.cpp:167-362]()

### Automatic Gain Control

The AGC system maintains consistent audio levels by:

1. **Peak Detection**: Tracks maximum amplitude over 25 frames (200ms window)
2. **Gain Calculation**: Targets 30,000 peak amplitude with 50x maximum gain
3. **Smooth Transitions**: Applies gradual gain changes (5% per frame maximum)

### Upsampling Support

The decoder supports upsampling from 8kHz to higher sample rates:

| Factor | Output Rate | Interpolation Method |
|--------|-------------|---------------------|
| 2x | 16kHz | Triangle interpolation |
| 3x | 24kHz | Triangle interpolation |
| 4x | 32kHz | Triangle interpolation |
| 5x | 40kHz | Triangle interpolation |
| 6x | 48kHz | Triangle interpolation |
| 7x | 56kHz | Triangle interpolation |

Each upsampled frame passes through a low-pass filter (`DSDMBEAudioInterpolatorFilter`) to reduce aliasing artifacts.

Sources: [dsd_mbe.cpp:364-487](), [dsd_mbe.h:94-98]()

## Configuration and Control

The `DSDMBEDecoder` provides extensive configuration options for audio output:

### Audio Control Methods

```cpp
void setAudioGain(float aout_gain)      // Manual gain setting
void setAutoGain(bool auto_gain)        // Enable/disable AGC
void setVolume(float volume)            // Volume multiplier
void setStereo(bool stereo)             // Stereo output mode
void setChannels(unsigned char channels) // Channel selection (0-3)
void setUpsamplingFactor(int upsample)  // Upsampling rate
void useHP(bool useHP)                  // High-pass filter enable
```

### Audio Buffer Management

The decoder maintains multiple audio buffers:

- `m_audio_out_temp_buf[160]`: Raw MBE output (160 samples @ 8kHz)
- `m_audio_out_float_buf[1120]`: Upsampled float data (up to 7x upsampling)
- `m_audio_out_buf[96000]`: Final 16-bit PCM output (1 second @ 48kHz stereo)

Buffer management includes automatic overflow protection and reset capabilities through `resetAudio()`.

Sources: [dsd_mbe.h:39-58](), [dsd_mbe.cpp:44-56]()

---

# Page: Application Interface

# Application Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dsd_decoder.h](dsd_decoder.h)
- [dsd_main.cpp](dsd_main.cpp)
- [dsd_opts.cpp](dsd_opts.cpp)
- [dsd_opts.h](dsd_opts.h)

</details>



This document describes how to use dsdcc for digital radio signal decoding, covering both the command-line tool interface and the programmatic library API. The dsdcc system provides two primary interfaces: the `dsdccx` executable for standalone operation and the `libdsdcc` library for integration into other applications.

For detailed command-line usage and options, see [Command-Line Tool (dsdccx)](#5.1). For programmatic integration examples and API reference, see [Library Integration](#5.2).

## Interface Architecture

The dsdcc application interface is built around a layered architecture that separates the core decoding engine from the user interfaces:

```mermaid
graph TB
    subgraph "Application Interfaces"
        CLI["dsdccx Command-Line Tool<br/>dsd_main.cpp"]
        API["Library API<br/>DSDDecoder Class"]
    end
    
    subgraph "Core Library (libdsdcc)"
        DECODER["DSDDecoder<br/>Central Processing Engine"]
        OPTS["DSDOpts<br/>Configuration Management"]
        STATE["DSDState<br/>Runtime State"]
    end
    
    subgraph "Input/Output Systems"
        AUDIO_IN["Audio Input<br/>Raw S16LE Samples"]
        AUDIO_OUT["Audio Output<br/>Decoded PCM Audio"]
        LOGGING["Logging System<br/>DSDLogger"]
        STATUS["Status Output<br/>Frame Information"]
    end
    
    subgraph "External Dependencies"
        MBELIB["mbelib<br/>Voice Codec"]
        SERIALDV["SerialDV<br/>Hardware AMBE"]
    end
    
    CLI --> DECODER
    API --> DECODER
    CLI --> OPTS
    API --> OPTS
    
    DECODER --> AUDIO_IN
    DECODER --> AUDIO_OUT
    DECODER --> LOGGING
    DECODER --> STATUS
    DECODER --> STATE
    
    DECODER -.-> MBELIB
    DECODER -.-> SERIALDV
```

Sources: [dsd_main.cpp:1-631](), [dsd_decoder.h:17-341](), [dsd_opts.h:17-63]()

## Core API Components

The primary interface to dsdcc functionality is through the `DSDDecoder` class, which provides a unified API for all digital radio protocols:

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `DSDDecoder` | Main processing engine | `run()`, `getAudio1()`, `resetAudio1()` |
| `DSDOpts` | Configuration management | Constructor sets defaults |
| Audio Processing | Voice output handling | `getAudio1()`, `getAudio2()`, `resetAudio1()` |
| Protocol Decoders | Format-specific processing | `getDMRDecoder()`, `getDStarDecoder()` |
| Status Reporting | Runtime information | `getSyncType()`, `getFrameTypeText()` |

Sources: [dsd_decoder.h:38-273](), [dsd_opts.h:25-59]()

## Basic Usage Patterns

### Command-Line Tool Operation

The `dsdccx` executable provides a complete digital radio decoding solution:

```mermaid
flowchart LR
    INPUT["Audio Input<br/>File or stdin"]
    DSDCCX["dsdccx Process<br/>Command-line Options"]
    OUTPUT["Audio Output<br/>File or stdout"]
    STATUS["Status Information<br/>stderr/log files"]
    
    INPUT --> DSDCCX
    DSDCCX --> OUTPUT
    DSDCCX --> STATUS
    
    subgraph "Internal Processing"
        SAMPLE["Sample Processing<br/>dsdDecoder.run()"]
        DECODE["Protocol Decoding<br/>Auto-detection"]
        AUDIO["Audio Generation<br/>MBE/AMBE decode"]
    end
    
    DSDCCX --> SAMPLE
    SAMPLE --> DECODE
    DECODE --> AUDIO
```

Sources: [dsd_main.cpp:167-631](), [dsd_main.cpp:85-159]()

### Library Integration Pattern

Applications can integrate `libdsdcc` by creating a `DSDDecoder` instance and feeding it audio samples:

```mermaid
sequenceDiagram
    participant APP as "Host Application"
    participant DEC as "DSDDecoder"
    participant MBE as "MBE Decoder"
    participant OUT as "Audio Output"
    
    APP->>DEC: "new DSDDecoder()"
    APP->>DEC: "setDecodeMode()"
    APP->>DEC: "setAudioGain()"
    
    loop "For each audio sample"
        APP->>DEC: "run(sample)"
        DEC->>MBE: "Process voice frames"
        DEC->>APP: "getAudio1(nbSamples)"
        APP->>OUT: "Write audio data"
        APP->>DEC: "resetAudio1()"
    end
```

Sources: [dsd_main.cpp:485](), [dsd_main.cpp:529-550](), [dsd_decoder.h:187-205]()

## Configuration and Control

The dsdcc interfaces support extensive configuration through the `DSDOpts` class and `DSDDecoder` methods:

### Decode Mode Configuration

| Mode | Description | API Method |
|------|-------------|------------|
| Auto-detect | Automatic protocol detection | `setDecodeMode(DSDDecodeAuto, true)` |
| DMR | DMR/MOTOTRBO only | `setDecodeMode(DSDDecodeDMR, true)` |
| D-Star | D-Star protocol only | `setDecodeMode(DSDDecodeDStar, true)` |
| NXDN | NXDN 48/96 protocols | `setDecodeMode(DSDDecodeNXDN48/96, true)` |
| YSF | Yaesu System Fusion | `setDecodeMode(DSDDecodeYSF, true)` |
| dPMR | Digital PMR | `setDecodeMode(DSDDecodeDPMR, true)` |

Sources: [dsd_main.cpp:315-355](), [dsd_decoder.h:49-62]()

### Audio Processing Options

The audio subsystem provides multiple output methods and processing options:

```mermaid
graph TB
    subgraph "Audio Processing Chain"
        VOICE["Voice Frames<br/>MBE/AMBE Data"]
        MBELIB_DEC["mbelib Decoder<br/>Software Processing"]
        SERIALDV_DEC["SerialDV Decoder<br/>Hardware AMBE3000"]
        UPSAMPLE["Upsampling Engine<br/>8kHz to 48kHz"]
        OUTPUT["PCM Audio Output<br/>S16LE Format"]
    end
    
    VOICE --> MBELIB_DEC
    VOICE --> SERIALDV_DEC
    MBELIB_DEC --> UPSAMPLE
    SERIALDV_DEC --> UPSAMPLE
    UPSAMPLE --> OUTPUT
    
    subgraph "Configuration Options"
        GAIN["Audio Gain<br/>setAudioGain()"]
        UPSAMP_FACTOR["Upsampling Factor<br/>setUpsampling()"]
        HP_FILTER["High-pass Filter<br/>useHPMbelib()"]
    end
    
    GAIN --> MBELIB_DEC
    UPSAMP_FACTOR --> UPSAMPLE
    HP_FILTER --> MBELIB_DEC
```

Sources: [dsd_main.cpp:487-523](), [dsd_decoder.h:249-272](), [dsd_main.cpp:283-288]()

## Status and Monitoring

Both interfaces provide comprehensive status information about the decoding process:

### Runtime Status Information

| Information Type | API Access | Description |
|------------------|------------|-------------|
| Sync Status | `getSyncType()` | Current synchronization state |
| Frame Type | `getFrameTypeText()` | Decoded frame type string |
| Audio Levels | `getInLevel()` | Input signal level |
| Symbol Quality | `getSymbolSyncQuality()` | Symbol timing quality |
| Voice Activity | `getVoice1On()`, `getVoice2On()` | Voice channel status |
| Protocol Info | `getDMRDecoder()`, etc. | Protocol-specific decoders |

Sources: [dsd_decoder.h:214-238](), [dsd_main.cpp:601-602]()

The application interfaces provide flexible access to dsdcc's digital radio decoding capabilities, supporting both simple command-line usage and complex programmatic integration scenarios.

---

# Page: Command-Line Tool (dsdccx)

# Command-Line Tool (dsdccx)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dsd_main.cpp](dsd_main.cpp)
- [dsd_opts.cpp](dsd_opts.cpp)
- [dsd_opts.h](dsd_opts.h)

</details>



The `dsdccx` executable is the primary command-line interface for the dsdcc digital radio signal decoding system. It provides a comprehensive set of options for decoding various digital radio protocols from audio input streams and outputting the decoded audio and status information. For information about integrating dsdcc as a library in other applications, see [Library Integration](#5.2).

## Overview

The `dsdccx` tool operates as a real-time or offline digital signal processor that:
- Accepts raw audio input (16-bit signed samples at 48 kHz) from files, stdin, or audio devices
- Automatically detects or selectively decodes digital radio protocols (DMR, NXDN, dPMR, D-Star, YSF)
- Outputs decoded audio to files, stdout, or audio devices
- Provides detailed logging and status information
- Supports both software (mbelib) and hardware (SerialDV) voice decoding

## Command-Line Interface Structure

The tool's command-line interface is organized into several functional categories, each controlled by specific option flags:

```mermaid
graph TB
    CLI["dsdccx Command Line"]
    
    subgraph "Option Categories"
        DISPLAY["Display Options<br/>-e, -q, -t, -v"]
        IO["Input/Output Options<br/>-i, -o, -g, -U, -n"]
        LOGGING["Logging Options<br/>-L, -M, -m"]
        SCANNER["Scanner Control<br/>-R"]
        DECODER["Decoder Options<br/>-d, -f*, -T, -l, -u"]
        ADVANCED["Advanced Options<br/>-H, -P, -Q, -x, -k"]
    end
    
    CLI --> DISPLAY
    CLI --> IO
    CLI --> LOGGING
    CLI --> SCANNER
    CLI --> DECODER
    CLI --> ADVANCED
    
    DISPLAY --> DSDSTATE["DSDDecoder State<br/>Configuration"]
    IO --> FILEIO["File I/O<br/>Processing"]
    LOGGING --> LOGFILES["Log File<br/>Management"]
    DECODER --> PROTOCOLS["Protocol<br/>Selection"]
```

Sources: [dsd_main.cpp:85-159]()

## Display and Verbosity Options

| Option | Description | Default |
|--------|-------------|---------|
| `-e` | Show frame info and error bars | Enabled |
| `-q` | Suppress frame info/error bars | Disabled |
| `-t` | Show symbol timing during sync | Disabled |
| `-v <num>` | Set frame information verbosity level | 2 |

The verbosity system controls the amount of diagnostic information displayed during decoding:

```mermaid
graph LR
    VERBOSITY["Verbosity Level"]
    
    V0["Level 0<br/>Minimal Output"]
    V1["Level 1<br/>Basic Status"]
    V2["Level 2<br/>Default Detail"]
    V3["Level 3+<br/>Debug Info"]
    
    VERBOSITY --> V0
    VERBOSITY --> V1  
    VERBOSITY --> V2
    VERBOSITY --> V3
    
    V0 --> QUIET["Quiet Operation"]
    V1 --> BASIC["Basic Protocol Info"]
    V2 --> STANDARD["Frame Details"]
    V3 --> DEBUG["Debug Traces"]
```

Sources: [dsd_main.cpp:92-100](), [dsd_main.cpp:245-249]()

## Input/Output Configuration

### Audio Input/Output

The tool supports flexible audio input and output configuration:

| Option | Description | Default |
|--------|-------------|---------|
| `-i <device>` | Audio input device or file | `/dev/audio` |
| `-o <device>` | Audio output device or file | `/dev/audio` |
| `-g <num>` | Audio output gain (0=auto, -1=disable) | 0 |
| `-n` | Disable synthesized speech output | Enabled |

Special device names:
- `-` for stdin/stdout (pipe operations)
- File paths for offline processing

### Audio Processing Options

| Option | Description | Values |
|--------|-------------|--------|
| `-U <num>` | Audio upsampling mode | 0=none (8kHz), 6=48kHz, 7=7x |
| `-H` | Enable high-pass filter with mbelib | Disabled |

Sources: [dsd_main.cpp:102-111](), [dsd_main.cpp:265-292]()

## Protocol Decoding Configuration

### Frame Type Selection

The decoder can operate in automatic detection mode or be configured to decode specific protocols:

| Option | Protocol | Description |
|--------|----------|-------------|
| `-fa` | Auto-detect | Automatically detect frame type (default) |
| `-fr` | DMR | Decode only DMR/MOTOTRBO |
| `-fd` | D-Star | Decode only D-Star |
| `-fm` | dPMR | Decode only dPMR Tier 1/2 (6.25 kHz) |
| `-fy` | YSF | Decode only YSF |
| `-fi` | NXDN48 | Decode only NXDN48 (6.25 kHz) |
| `-fn` | NXDN96 | Decode only NXDN96 (12.5 kHz) |

### Data Rate and TDMA Configuration

| Option | Description | Values |
|--------|-------------|--------|
| `-d <num>` | Set data rate | 0=2400, 1=4800 (default), 2=9800 baud |
| `-T <num>` | TDMA slots processed | 0=none, 1=slot #1, 2=slot #2, 3=both |

Sources: [dsd_main.cpp:122-142](), [dsd_main.cpp:314-356]()

## Main Processing Flow

The core processing loop implements a continuous decode cycle:

```mermaid
graph TD
    START["Program Start"]
    INIT["Initialize DSDDecoder<br/>Parse Command Line"]
    OPENFILES["Open Input/Output<br/>Files/Devices"]
    
    MAINLOOP["Main Processing Loop"]
    READSAMPLE["Read Audio Sample<br/>read(16-bit)"]
    DECODE["dsdDecoder.run(sample)"]
    
    CHECKDV{"SerialDV<br/>Available?"}
    SERIALDV["Process Hardware<br/>AMBE Decoding"]
    MBELIB["Process Software<br/>Audio Decoding"]
    
    SLOTS{"Check TDMA<br/>Slots"}
    SLOT1["Process Slot 1<br/>Audio"]
    SLOT2["Process Slot 2<br/>Audio"]
    MIXAUDIO["Mix Both Slots<br/>Audio Output"]
    
    WRITEAUDIO["Write Audio<br/>to Output"]
    FORMATTEXT["Update Status<br/>Text Output"]
    
    CHECKEXIT{"Exit Flag<br/>Set?"}
    CLEANUP["Close Files<br/>Cleanup Resources"]
    END["Program End"]
    
    START --> INIT
    INIT --> OPENFILES
    OPENFILES --> MAINLOOP
    MAINLOOP --> READSAMPLE
    READSAMPLE --> DECODE
    DECODE --> CHECKDV
    
    CHECKDV -->|Yes| SERIALDV
    CHECKDV -->|No| MBELIB
    
    SERIALDV --> SLOTS
    MBELIB --> SLOTS
    
    SLOTS --> SLOT1
    SLOTS --> SLOT2
    SLOTS --> MIXAUDIO
    
    SLOT1 --> WRITEAUDIO
    SLOT2 --> WRITEAUDIO
    MIXAUDIO --> WRITEAUDIO
    
    WRITEAUDIO --> FORMATTEXT
    FORMATTEXT --> CHECKEXIT
    CHECKEXIT -->|No| READSAMPLE
    CHECKEXIT -->|Yes| CLEANUP
    CLEANUP --> END
```

Sources: [dsd_main.cpp:471-607]()

## Logging and Status Output

### Log File Configuration

| Option | Description |
|--------|-------------|
| `-L <filename>` | Log messages to specified file (default: stderr) |
| `-M <filename>` | Log formatted status messages to file |
| `-m <float>` | Formatted message refresh rate in seconds (default: 0.1) |

### Formatted Status Messages

The formatted status output (`-M` option) provides structured information about decoded traffic:
- Radio IDs and callsigns  
- Talkgroup information
- GPS coordinates (when available)
- Signal quality metrics

The output format varies by protocol and frame type, with fields at fixed column positions for easy parsing.

Sources: [dsd_main.cpp:111-116](), [dsd_main.cpp:254-264](), [dsd_main.cpp:593-606]()

## Hardware Integration

### SerialDV Support

When compiled with SerialDV support, the tool can utilize hardware AMBE decoders:

| Option | Description |
|--------|-------------|
| `-D <device>` | Use DVSI AMBE3000 device (e.g., ThumbDV) |

The hardware decoder path bypasses mbelib and provides potentially higher quality audio output.

### GPS Integration

| Option | Description |
|--------|-------------|
| `-P <float>` | Set own latitude in decimal degrees |
| `-Q <float>` | Set own longitude in decimal degrees |

These coordinates are used for distance calculations when status messages contain geographical data (primarily D-Star).

Sources: [dsd_main.cpp:145-154](), [dsd_main.cpp:370-375](), [dsd_main.cpp:438-450]()

## Advanced Configuration

### Signal Processing Options

| Option | Description | Default |
|--------|-------------|---------|
| `-l` | Disable matched filter | Enabled |
| `-x` | Disable symbol PLL lock | Enabled |
| `-u <num>` | Unvoiced speech quality | 3 |

### Security Options

| Option | Description |
|--------|-------------|
| `-k <num>` | DMR Basic Privacy key number (1-255) |

Sources: [dsd_main.cpp:142-144](), [dsd_main.cpp:367-383]()

## Usage Examples

### Basic Usage
```bash
# Decode from stdin, output to stdout
dsdccx -i - -o -

# Process audio file with verbose output
dsdccx -i input.raw -o output.raw -v 3

# DMR-only decoding with status logging
dsdccx -fr -M status.log -i input.raw
```

### Advanced Configuration
```bash
# Hardware AMBE with upsampling
dsdccx -D /dev/ttyUSB0 -U 6 -i input.raw -o output.wav

# Mixed TDMA slots with formatted output
dsdccx -T 3 -M traffic.log -m 0.5 -i scanner.raw
```

Sources: [dsd_main.cpp:85-159]()

---

# Page: Library Integration

# Library Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [dsd_decoder.h](dsd_decoder.h)

</details>



This document provides a comprehensive guide for integrating the libdsdcc library into external applications. It covers the build system integration, core API usage patterns, and advanced configuration options for developers who want to incorporate digital radio signal decoding capabilities into their own software.

For information about the command-line tool usage, see [Command-Line Tool (dsdccx)](#5.1). For technical implementation details of the library internals, see [Implementation Details](#6).

## Library Overview

The libdsdcc library provides a C++ API for decoding multiple digital radio protocols from raw audio samples. The library is designed around a single-threaded, sample-by-sample processing model where applications feed 16-bit signed audio samples at 48 kHz to the decoder and receive decoded audio and metadata.

### Core Architecture

```mermaid
graph TB
    subgraph "Application Code"
        APP["Application"]
        SAMPLES["Raw Audio Samples<br/>S16LE @ 48kS/s"]
        AUDIO_OUT["Decoded Audio Output"]
        METADATA["Protocol Metadata"]
    end
    
    subgraph "libdsdcc Public API"
        DECODER["DSDDecoder<br/>Main Entry Point"]
        GETTERS["Status Getters<br/>getFrameTypeText()<br/>getSyncType()<br/>getStationType()"]
        AUDIO_API["Audio API<br/>getAudio1()<br/>getAudio2()"]
        CONFIG["Configuration<br/>setDecodeMode()<br/>setAudioGain()"]
    end
    
    subgraph "Internal Processing"
        SYMBOL["DSDSymbol<br/>Signal Processing"]
        PROTOCOLS["Protocol Decoders<br/>DSDDMR, DSDNXDN, etc."]
        MBE["DSDMBEDecoder<br/>Voice Synthesis"]
    end
    
    APP --> SAMPLES
    SAMPLES --> DECODER
    DECODER --> SYMBOL
    SYMBOL --> PROTOCOLS
    PROTOCOLS --> MBE
    
    DECODER --> GETTERS
    DECODER --> AUDIO_API
    DECODER --> CONFIG
    
    GETTERS --> METADATA
    AUDIO_API --> AUDIO_OUT
    
    APP --> CONFIG
    APP --> GETTERS
    APP --> AUDIO_API
```

Sources: [dsd_decoder.h:38-341]()

## Build System Integration

### CMake Integration

The library provides standard CMake support through pkg-config. Applications can integrate libdsdcc using the following CMake configuration:

```cmake
find_package(PkgConfig REQUIRED)
pkg_check_modules(DSDCC REQUIRED libdsdcc)

target_include_directories(your_app PRIVATE ${DSDCC_INCLUDE_DIRS})
target_link_libraries(your_app ${DSDCC_LIBRARIES})
target_compile_options(your_app PRIVATE ${DSDCC_CFLAGS_OTHER})
```

### Build Dependencies

```mermaid
graph TB
    subgraph "Required Dependencies"
        LIBDSDCC["libdsdcc.so<br/>Core Library"]
        HEADERS["Public Headers<br/>include/dsdcc/"]
    end
    
    subgraph "Optional Dependencies"
        MBELIB["mbelib<br/>Voice Codec Library<br/>USE_MBELIB=ON"]
        SERIALDV["SerialDV<br/>Hardware AMBE Support<br/>LIBSERIALDV_FOUND"]
    end
    
    subgraph "Application"
        APP["Your Application"]
        PKGCONFIG["pkg-config<br/>libdsdcc.pc"]
    end
    
    APP --> PKGCONFIG
    PKGCONFIG --> LIBDSDCC
    PKGCONFIG --> HEADERS
    
    LIBDSDCC -.-> MBELIB
    LIBDSDCC -.-> SERIALDV
```

Sources: [CMakeLists.txt:57-66](), [CMakeLists.txt:197-219]()

The library supports optional dependencies that must be detected at build time:
- **mbelib**: Enables software MBE voice decoding when `USE_MBELIB` is defined
- **SerialDV**: Enables hardware AMBE support when `LIBSERIALDV_FOUND` is defined

## Core API Usage

### Main Decoder Class

The primary interface is the `DSDDecoder` class, which provides a complete decoding pipeline:

```mermaid
classDiagram
    class DSDDecoder {
        +DSDDecoder()
        +~DSDDecoder()
        +run(short sample) void
        +getSyncType() DSDSyncType
        +getFrameTypeText() const char*
        +getStationType() DSDStationType
        +getAudio1(int& nbSamples) short*
        +getAudio2(int& nbSamples) short*
        +setDecodeMode(DSDDecodeMode mode, bool on) void
        +setAudioGain(float gain) void
        +enableMbelib(bool enable) void
        +getDMRDecoder() const DSDDMR&
        +getNXDNDecoder() const DSDNXDN&
    }
    
    class DSDSyncType {
        <<enumeration>>
        DSDSyncDMRDataP
        DSDSyncDMRVoiceP
        DSDSyncNXDNP
        DSDSyncDStarP
        DSDSyncYSF
        DSDSyncDPMR
    }
    
    class DSDDecodeMode {
        <<enumeration>>
        DSDDecodeAuto
        DSDDecodeDMR
        DSDDecodeNXDN48
        DSDDecodeNXDN96
        DSDDecodeDStar
        DSDDecodeYSF
        DSDDecodeDPMR
    }
    
    DSDDecoder --> DSDSyncType
    DSDDecoder --> DSDDecodeMode
```

Sources: [dsd_decoder.h:38-153](), [dsd_decoder.h:49-62](), [dsd_decoder.h:104-131]()

### Basic Usage Pattern

The typical integration follows this pattern:

```mermaid
sequenceDiagram
    participant App
    participant DSDDecoder
    participant "Audio Buffer"
    
    App->>DSDDecoder: new DSDDecoder()
    App->>DSDDecoder: setDecodeMode(DSDDecodeAuto, true)
    App->>DSDDecoder: enableMbelib(true)
    
    loop For each audio sample
        App->>DSDDecoder: run(sample)
        
        alt Voice frame decoded
            App->>DSDDecoder: getAudio1(nbSamples)
            DSDDecoder-->>App: decoded audio samples
            App->>"Audio Buffer": write samples
        end
        
        alt Protocol info available
            App->>DSDDecoder: getSyncType()
            App->>DSDDecoder: getFrameTypeText()
            DSDDecoder-->>App: protocol metadata
        end
    end
```

Sources: [dsd_decoder.h:155](), [dsd_decoder.h:187-205](), [dsd_decoder.h:214-238]()

## Advanced Integration Features

### Protocol-Specific Decoders

Applications can access protocol-specific information through dedicated decoder objects:

| Protocol | Decoder Class | Key Methods |
|----------|---------------|-------------|
| DMR | `DSDDMR` | `getDMRDecoder()` |
| NXDN | `DSDNXDN` | `getNXDNDecoder()` |
| D-Star | `DSDDstar` | `getDStarDecoder()` |
| YSF | `DSDYSF` | `getYSFDecoder()` |
| dPMR | `DSDdPMR` | `getDPMRDecoder()` |

Sources: [dsd_decoder.h:234-238]()

### TDMA Support

For TDMA protocols like DMR, the library provides dual-channel audio support:

```mermaid
graph LR
    subgraph "TDMA Input"
        SAMPLES["Audio Samples<br/>Timeslot 1 + 2"]
    end
    
    subgraph "DSDDecoder Processing"
        DECODER["DSDDecoder<br/>run(sample)"]
        SLOT1["Slot 1 Processing<br/>m_mbeDecoder1"]
        SLOT2["Slot 2 Processing<br/>m_mbeDecoder2"]
    end
    
    subgraph "Audio Output"
        AUDIO1["getAudio1()<br/>Timeslot 1 Audio"]
        AUDIO2["getAudio2()<br/>Timeslot 2 Audio"]
    end
    
    SAMPLES --> DECODER
    DECODER --> SLOT1
    DECODER --> SLOT2
    SLOT1 --> AUDIO1
    SLOT2 --> AUDIO2
```

Sources: [dsd_decoder.h:187-205](), [dsd_decoder.h:315-316]()

### Hardware AMBE Support

When compiled with SerialDV support, applications can access raw MBE frames for hardware decoding:

```mermaid
graph TB
    subgraph "Software Path"
        MBELIB["mbelib Decoder<br/>getAudio1/2()"]
        SW_AUDIO["PCM Audio Output"]
    end
    
    subgraph "Hardware Path"
        DVSI_FRAMES["getMbeDVFrame1/2()<br/>Raw MBE Data"]
        HW_AMBE["Hardware AMBE<br/>SerialDV Device"]
        HW_AUDIO["Hardware Audio"]
    end
    
    subgraph "DSDDecoder"
        DECODER["Frame Processing"]
    end
    
    DECODER --> MBELIB
    DECODER --> DVSI_FRAMES
    
    MBELIB --> SW_AUDIO
    DVSI_FRAMES --> HW_AMBE
    HW_AMBE --> HW_AUDIO
```

Sources: [dsd_decoder.h:161-183](), [dsd_decoder.h:317-321]()

### Configuration Options

The library provides extensive configuration through the `DSDDecoder` API:

| Configuration Method | Purpose | Parameters |
|---------------------|---------|------------|
| `setDecodeMode()` | Enable/disable specific protocols | `DSDDecodeMode`, `bool` |
| `setAudioGain()` | Adjust output audio level | `float gain` |
| `setDataRate()` | Set symbol rate for NXDN | `DSDRate` |
| `setTDMAStereo()` | Enable stereo TDMA output | `bool tdmaStereo` |
| `setSymbolPLLLock()` | Control symbol synchronization | `bool pllLock` |
| `setUvQuality()` | Set unvoiced quality threshold | `int uvquality` |

Sources: [dsd_decoder.h:242-261]()

## Error Handling and Status Monitoring

### Signal Quality Monitoring

Applications can monitor signal quality and decoder status:

```mermaid
graph TB
    subgraph "Signal Quality Metrics"
        LEVEL["getInLevel()<br/>Input Signal Level"]
        CARRIER["getCarrierPos()<br/>Carrier Position"]
        SYNC["getSymbolSyncQuality()<br/>Sync Quality"]
        PLL["getSymbolPLLLocked()<br/>PLL Lock Status"]
    end
    
    subgraph "Protocol Status"
        FRAME_TYPE["getFrameTypeText()<br/>Current Frame Type"]
        SYNC_TYPE["getSyncType()<br/>Detected Sync Pattern"]
        STATION["getStationType()<br/>Base/Mobile Station"]
        VOICE["getVoice1On()<br/>Voice Activity"]
    end
    
    subgraph "Application Logic"
        APP["Application<br/>Status Display"]
    end
    
    LEVEL --> APP
    CARRIER --> APP
    SYNC --> APP
    PLL --> APP
    FRAME_TYPE --> APP
    SYNC_TYPE --> APP
    STATION --> APP
    VOICE --> APP
```

Sources: [dsd_decoder.h:220-232]()

This comprehensive API allows applications to implement sophisticated signal monitoring and user feedback systems while maintaining real-time decoding performance.

---

# Page: Implementation Details

# Implementation Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crc.cpp](crc.cpp)
- [crc.h](crc.h)
- [dsd_symbol.cpp](dsd_symbol.cpp)
- [testfec/crc.cpp](testfec/crc.cpp)
- [viterbi.cpp](viterbi.cpp)
- [viterbi.h](viterbi.h)

</details>



This page provides technical details for developers working on the dsdcc codebase itself, covering internal data structures, algorithms, and implementation patterns. This material focuses on the core signal processing pipeline, error correction systems, and memory management strategies used throughout the library.

For information about using the dsdcc library in applications, see [Library Integration](#5.2). For protocol-specific decoding details, see [Digital Radio Protocols](#3).

## Core Signal Processing Pipeline

The signal processing pipeline in dsdcc follows a multi-stage approach that transforms raw audio samples into digital symbols suitable for protocol decoding. The central orchestrator for this process is the `DSDSymbol` class.

### Symbol Processing Architecture

```mermaid
flowchart TD
    RAW_SAMPLES["Raw Audio Samples<br/>16-bit PCM @ 48kS/s"] --> DSDSYMBOL["DSDSymbol::pushSample()"]
    
    DSDSYMBOL --> MATCHED_FILTER["Matched Filter<br/>dmr_filter() / nxdn_filter()"]
    MATCHED_FILTER --> RINGING_FILTER["Ringing Filter<br/>m_ringingFilter.run()"]
    
    RINGING_FILTER --> SYNC_CHOICE{Synchronization Method}
    SYNC_CHOICE -->|PLL Enabled| PLL_SYNC["PLL Synchronization<br/>m_pll.process()"]
    SYNC_CHOICE -->|PLL Disabled| ZERO_CROSSING["Zero Crossing Detection<br/>Zero Crossing Slope Analysis"]
    
    PLL_SYNC --> SYMBOL_TIMING["Symbol Timing Recovery<br/>m_sampleIndex Management"]
    ZERO_CROSSING --> SYMBOL_TIMING
    
    SYMBOL_TIMING --> SYMBOL_ESTIMATION["Symbol Value Estimation<br/>m_sum / m_count"]
    SYMBOL_ESTIMATION --> DIGITIZATION["Symbol Digitization<br/>digitize() / digitizeIntoBinaryBuffer()"]
    
    DIGITIZATION --> BIN_BUFFER["Binary Symbol Buffer<br/>m_binSymbolBuffer"]
    DIGITIZATION --> SYNC_BUFFER["Sync Symbol Buffer<br/>m_syncSymbolBuffer"]
    
    BIN_BUFFER --> PROTOCOL_DECODER["Protocol Decoders<br/>DMR, NXDN, dPMR, etc."]
```

**Sources:** [dsd_symbol.cpp:99-311]()

### Sampling Rate Configurations

The `DSDSymbol` class supports three primary sampling configurations, each optimized for different baud rates:

| Baud Rate | Samples Per Symbol | Zero Crossing Profile | Ringing Filter Freq | PLL Configuration |
|-----------|-------------------|----------------------|-------------------|------------------|
| 2400      | 20                | `m_zeroCrossingCorrectionProfile2400` | 2400.0 Hz | α=0.05, β=0.003 |
| 4800      | 10                | `m_zeroCrossingCorrectionProfile4800` | 4800.0 Hz | α=0.1, β=0.003 |
| 9600      | 5                 | `m_zeroCrossingCorrectionProfile9600` | 9600.0 Hz | α=0.2, β=0.003 |

**Sources:** [dsd_symbol.cpp:27-30](), [dsd_symbol.cpp:357-397]()

### Symbol Synchronization Implementation

```mermaid
stateDiagram-v2
    [*] --> SAMPLE_PROCESSING : "pushSample()"
    
    SAMPLE_PROCESSING --> FILTER_STAGE : "Apply Matched Filter"
    FILTER_STAGE --> SYNC_DETECTION : "Ringing Filter"
    
    SYNC_DETECTION --> PLL_SYNC : "PLL Enabled"
    SYNC_DETECTION --> ZERO_CROSS_SYNC : "PLL Disabled"
    
    PLL_SYNC --> TIMING_CORRECTION : "m_pll.process()"
    ZERO_CROSS_SYNC --> TIMING_CORRECTION : "Zero Crossing Analysis"
    
    TIMING_CORRECTION --> SYMBOL_READY : "m_sampleIndex == m_samplesPerSymbol - 1"
    TIMING_CORRECTION --> SAMPLE_PROCESSING : "Continue Sampling"
    
    SYMBOL_READY --> DIGITIZE : "digitizeIntoBinaryBuffer()"
    DIGITIZE --> BUFFER_UPDATE : "Update Circular Buffers"
    BUFFER_UPDATE --> [*] : "Return true"
```

**Sources:** [dsd_symbol.cpp:122-174](), [dsd_symbol.cpp:458-465]()

## Error Correction Systems

The dsdcc library implements two primary error correction mechanisms: Viterbi decoding for Forward Error Correction (FEC) and Cyclic Redundancy Check (CRC) for error detection.

### Viterbi Decoder Architecture

```mermaid
classDiagram
    class Viterbi {
        -uint m_k
        -int m_n
        -uint* m_polys
        -bool m_msbFirst
        -uint32_t* m_pathMetrics
        -uchar* m_traceback
        -uchar* m_branchCodes
        -uchar* m_predA
        -uchar* m_predB
        +encodeToSymbols()
        +encodeToBits()
        +decodeFromSymbols()
        +decodeFromBits()
        -initCodes()
        -initTreillis()
    }
    
    class ViterbiPolynomials {
        +Poly23[] : "MIT lecture example"
        +Poly23a[] : "D-Star"
        +Poly24[]
        +Poly25[]
        +Poly25a[]
        +Poly25y[] : "YSF/NXDN SACCH"
    }
    
    Viterbi --> ViterbiPolynomials : "Uses predefined polynomials"
    
    class ViterbiMemory {
        +m_pathMetrics : "Path metrics storage"
        +m_traceback : "Traceback matrix"
        +m_symbols : "Symbol buffer"
        +m_branchCodes : "Branch code LUT"
    }
    
    Viterbi --> ViterbiMemory : "Manages dynamic memory"
```

**Sources:** [viterbi.h:29-106](), [viterbi.cpp:114-131]()

### Viterbi Decoding Process

The Viterbi decoder implements a trellis-based maximum likelihood sequence estimation algorithm:

```mermaid
flowchart TD
    INPUT_SYMBOLS["Input Symbols<br/>unsigned char* symbols"] --> INIT_METRICS["Initialize Path Metrics<br/>m_pathMetrics[startstate] = 0"]
    
    INIT_METRICS --> SYMBOL_LOOP["For each symbol<br/>is = 0 to nbSymbols-1"]
    
    SYMBOL_LOOP --> BRANCH_LOOP["For each branch<br/>ib = 0 to (1<<(m_k-1))-1"]
    
    BRANCH_LOOP --> COMPUTE_PATHS["Compute Path Metrics<br/>predA = m_predA[ib]<br/>predB = m_predB[ib]"]
    
    COMPUTE_PATHS --> BRANCH_METRICS["Calculate Branch Metrics<br/>bmA = NbOnes[codeA ^ symbols[is]]<br/>bmB = NbOnes[codeB ^ symbols[is]]"]
    
    BRANCH_METRICS --> PATH_DECISION["Path Decision<br/>Select minimum metric path"]
    
    PATH_DECISION --> UPDATE_TRACEBACK["Update Traceback<br/>m_traceback[ib + is*(1<<(m_k-1))] = pred"]
    
    UPDATE_TRACEBACK --> NEXT_BRANCH["Next Branch"]
    NEXT_BRANCH --> BRANCH_LOOP
    NEXT_BRANCH --> NEXT_SYMBOL["Next Symbol"]
    NEXT_SYMBOL --> SYMBOL_LOOP
    
    NEXT_SYMBOL --> TRACEBACK_PHASE["Traceback Phase<br/>Reconstruct data bits"]
    TRACEBACK_PHASE --> OUTPUT_BITS["Output Data Bits<br/>unsigned char* dataBits"]
```

**Sources:** [viterbi.cpp:251-392]()

### CRC Implementation Architecture

```mermaid
classDiagram
    class CRC {
        -uint m_order
        -ulong m_poly
        -int m_direct
        -ulong m_crcinit
        -ulong m_crcxor
        -int m_refin
        -int m_refout
        -ulong m_crctab[256]
        +crctable()
        +crctablefast()
        +crcbitbybit()
        +crcbitbybitfast()
        -generate_crc_table()
        -reflect()
    }
    
    class DStarCRC {
        -uint crc
        +check_crc()
        +compute_crc()
        -fcsbit()
        -bitRead()
    }
    
    class CRCPolynomials {
        +PolyCCITT16 : "0x1021"
        +PolyDStar16 : "0x8408"
    }
    
    CRC --> CRCPolynomials : "Uses standard polynomials"
    DStarCRC -.-> CRC : "Specialized implementation"
```

**Sources:** [crc.h:27-136](), [crc.cpp:287-359]()

## Memory Management and Data Structures

### Circular Buffer Implementation

The dsdcc library uses several circular buffers for efficient symbol and sample management:

```mermaid
classDiagram
    class CircularBuffers {
        +m_binSymbolBuffer : "Binary symbols (1024 elements)"
        +m_syncSymbolBuffer : "Sync symbols (64 elements)"
        +m_nonInvertedSyncSymbolBuffer : "Non-inverted sync (64 elements)"
        +m_lmmSamples : "Min/Max samples (variable size)"
    }
    
    class DSDSymbol {
        -int m_sampleIndex
        -int m_symbol
        -int m_sum
        -int m_count
        -bool m_noSignal
        -int m_samplesPerSymbol
        -int m_zeroCrossing
        -bool m_zeroCrossingInCycle
        +pushSample()
        +digitizeIntoBinaryBuffer()
        +getDibit()
    }
    
    DSDSymbol --> CircularBuffers : "Manages circular buffers"
    
    class DynamicMemory {
        +m_pathMetrics : "Viterbi path metrics"
        +m_traceback : "Viterbi traceback matrix"
        +m_symbols : "Symbol conversion buffer"
        +m_branchCodes : "Branch code lookup"
    }
    
    class Viterbi {
        -uint m_nbSymbolsMax
        -uint m_nbBitsMax
        +~Viterbi()
    }
    
    Viterbi --> DynamicMemory : "Dynamic allocation based on input size"
```

**Sources:** [dsd_symbol.cpp:32-59](), [viterbi.cpp:258-271]()

### Symbol Processing State Management

The `DSDSymbol` class maintains several critical state variables for symbol processing:

| State Variable | Purpose | Type | Reset Condition |
|---------------|---------|------|-----------------|
| `m_sampleIndex` | Current position within symbol | `int` | At symbol boundary |
| `m_symbol` | Current symbol value | `int` | After digitization |
| `m_sum` / `m_count` | Symbol accumulation | `int` | At symbol boundary |
| `m_zeroCrossing` | Zero crossing offset | `int` | Per symbol cycle |
| `m_zeroCrossingInCycle` | Zero crossing detected | `bool` | Per symbol cycle |
| `m_numflips` | Synchronization quality | `int` | Every 100 symbols |

**Sources:** [dsd_symbol.cpp:79-91](), [dsd_symbol.cpp:263-290]()

## Algorithm Implementation Details

### Zero Crossing Correction Profiles

The library uses empirically-derived correction profiles for different baud rates to maintain symbol synchronization:

```mermaid
graph TD
    ZERO_DETECT["Zero Crossing Detection<br/>Rising edge with sufficient slope"] --> POSITION_CALC["Calculate Target Position<br/>targetZero = (m_sampleIndex - T/4) % T"]
    
    POSITION_CALC --> LAG_CHECK{targetZero < T/2}
    LAG_CHECK -->|Yes| LAG_CORRECTION["Lag Correction<br/>m_zeroCrossing = -targetZero"]
    LAG_CHECK -->|No| LEAD_CORRECTION["Lead Correction<br/>m_zeroCrossing = T - targetZero"]
    
    LAG_CORRECTION --> APPLY_PROFILE["Apply Correction Profile<br/>m_sampleIndex -= profile[-m_zeroCrossing]"]
    LEAD_CORRECTION --> APPLY_PROFILE_LEAD["Apply Correction Profile<br/>m_sampleIndex += profile[m_zeroCrossing]"]
    
    APPLY_PROFILE --> SYNC_COMPLETE["Synchronization Complete"]
    APPLY_PROFILE_LEAD --> SYNC_COMPLETE
```

**Sources:** [dsd_symbol.cpp:245-261]()

### FSK Symbol Digitization

The digitization process converts analog symbol values to digital symbols based on configurable FSK parameters:

```mermaid
flowchart TD
    SYMBOL_INPUT["Symbol Value<br/>int symbol"] --> FSK_CHECK{FSK Type}
    
    FSK_CHECK -->|2FSK| BINARY_DIGITIZE["Binary Digitization<br/>symbol > center ? 0 : 1"]
    FSK_CHECK -->|4FSK| QUATERNARY_DIGITIZE["Quaternary Digitization<br/>Four-level comparison"]
    
    BINARY_DIGITIZE --> INVERT_CHECK{Inverted FSK?}
    QUATERNARY_DIGITIZE --> INVERT_CHECK_4["Invert Check<br/>Apply inversion if needed"]
    
    INVERT_CHECK -->|Yes| INVERT_BINARY["Return inverted bit"]
    INVERT_CHECK -->|No| RETURN_BINARY["Return bit as-is"]
    
    INVERT_CHECK_4 --> QUATERNARY_LEVELS["Level Comparison<br/>umid/center/lmid thresholds"]
    QUATERNARY_LEVELS --> RETURN_DIBIT["Return 2-bit dibit"]
    
    INVERT_BINARY --> BUFFER_UPDATE["Update Symbol Buffers"]
    RETURN_BINARY --> BUFFER_UPDATE
    RETURN_DIBIT --> BUFFER_UPDATE
```

**Sources:** [dsd_symbol.cpp:408-456](), [dsd_symbol.cpp:458-465]()

### Adaptive Level Tracking

The library implements adaptive level tracking to handle varying signal conditions:

```mermaid
stateDiagram-v2
    [*] --> SAMPLE_COLLECTION : "Collect samples"
    
    SAMPLE_COLLECTION --> MIN_MAX_UPDATE : "m_lmmSamples.update()"
    MIN_MAX_UPDATE --> LEVEL_CALC : "24 samples collected"
    
    LEVEL_CALC --> ALPHA_FILTER : "Apply α=0.25 filter"
    ALPHA_FILTER --> RECALIBRATE : "Update center/umid/lmid"
    
    RECALIBRATE --> SAMPLE_COLLECTION : "Continue sampling"
    
    note right of ALPHA_FILTER : "m_max = m_max + (new_max - m_max) / 4"
    note right of RECALIBRATE : "m_center = (m_max + m_min) / 2"
```

**Sources:** [dsd_symbol.cpp:329-337]()

---

# Page: Synchronization and Symbol Detection

# Synchronization and Symbol Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dpmr.cpp](dpmr.cpp)
- [dpmr.h](dpmr.h)
- [dsd_symbol.cpp](dsd_symbol.cpp)
- [dsd_symbol.h](dsd_symbol.h)
- [dsd_sync.cpp](dsd_sync.cpp)
- [dsd_sync.h](dsd_sync.h)

</details>



This document covers the technical implementation of symbol synchronization and sync pattern detection in dsdcc. The system converts raw audio samples into digital symbols while maintaining proper timing alignment, and detects frame synchronization patterns to identify protocol types and frame boundaries.

For information about the overall signal processing pipeline, see [Signal Processing Pipeline](#2.1). For protocol-specific frame processing details, see [Digital Radio Protocols](#3).

## Purpose and Scope

The synchronization and symbol detection subsystem performs two critical functions:

1. **Symbol Processing**: Converts continuous audio samples into discrete digital symbols while maintaining proper timing alignment through Phase-Locked Loop (PLL) or zero-crossing detection
2. **Sync Pattern Detection**: Identifies known synchronization sequences in the symbol stream to determine protocol type and frame boundaries

The primary classes involved are `DSDSymbol` for symbol processing and `DSDSync` for pattern matching.

## Symbol Processing Pipeline

The `DSDSymbol` class implements a complete symbol processing pipeline that transforms raw audio samples into digitized symbols with proper timing recovery.

```mermaid
flowchart TD
    INPUT["Raw Audio Sample<br/>(16-bit signed)"] --> FILTER["Matched Filter<br/>DMR/NXDN cosine filters"]
    FILTER --> RINGFILTER["Ringing Filter<br/>Squared signal through<br/>narrow bandpass"]
    RINGFILTER --> SYNC_METHOD{"Synchronization<br/>Method"}
    
    SYNC_METHOD -->|"PLL Enabled"| PLL["Phase Lock Loop<br/>SimplePhaseLock"]
    SYNC_METHOD -->|"PLL Disabled"| ZEROCROSS["Zero Crossing<br/>Detection"]
    
    PLL --> TIMING["Symbol Timing<br/>Recovery"]
    ZEROCROSS --> TIMING
    
    TIMING --> ACCUMULATE["Symbol Value<br/>Accumulation"]
    ACCUMULATE --> DECISION{"Sample Index<br/>== samplesPerSymbol-1"}
    
    DECISION -->|"No"| INCREMENT["Increment<br/>sampleIndex"]
    INCREMENT --> INPUT
    
    DECISION -->|"Yes"| DIGITIZE["Digitize Symbol<br/>digitizeIntoBinaryBuffer()"]
    DIGITIZE --> BUFFERS["Store in Buffers<br/>m_binSymbolBuffer<br/>m_syncSymbolBuffer"]
    BUFFERS --> RESET["Reset Symbol<br/>Processing"]
    RESET --> INPUT
```

**Symbol Processing Flow**
Sources: [dsd_symbol.cpp:99-311](), [dsd_symbol.h:31-133]()

The `pushSample()` method processes each audio sample through several stages:

1. **Matched Filtering**: Optional cosine filters for protocol-specific bandwidth limiting
2. **Signal Conditioning**: The signal is squared and passed through a narrow bandpass filter centered on the symbol rate
3. **Synchronization**: Either PLL-based or zero-crossing based timing recovery
4. **Symbol Accumulation**: Samples are accumulated during the optimal sampling window
5. **Digitization**: At symbol completion, the accumulated value is digitized and stored

## Synchronization Methods

The system supports two synchronization approaches configured via the `m_pllLock` flag:

### Phase-Locked Loop Synchronization

When PLL is enabled, the `SimplePhaseLock` class provides precise symbol timing recovery:

```mermaid
flowchart TD
    RINGING["Ringing Filter Output<br/>(sampleRinging)"] --> NORMALIZE["Normalize to<br/>±1.0 range"]
    NORMALIZE --> PLL_PROC["SimplePhaseLock<br/>process()"]
    PLL_PROC --> PLL_OUT["PLL Output<br/>pllOut[0] * 16384"]
    PLL_OUT --> ZERO_DETECT["Zero Crossing<br/>Detection"]
    ZERO_DETECT --> TIMING_ADJ["Calculate<br/>Timing Adjustment"]
    TIMING_ADJ --> SAMPLE_INDEX["Adjust<br/>m_sampleIndex"]
```

**PLL-Based Synchronization**
Sources: [dsd_symbol.cpp:122-150](), [dsd_symbol.h:121]()

### Zero-Crossing Synchronization

When PLL is disabled, zero-crossing detection with slope thresholding is used:

```mermaid
flowchart TD
    SAMPLE_CURR["Current Sample<br/>(sampleRinging)"] --> SLOPE_CHECK{"Slope ><br/>threshold?"}
    SAMPLE_PREV["Previous Sample<br/>(m_lastsample)"] --> SLOPE_CHECK
    
    SLOPE_CHECK -->|"Yes"| ZERO_CROSS["Zero Crossing<br/>Detected"]
    SLOPE_CHECK -->|"No"| WAIT["Wait for<br/>Next Sample"]
    
    ZERO_CROSS --> TARGET_CALC["Calculate Target<br/>Zero Position"]
    TARGET_CALC --> PHASE_ADJ["Phase<br/>Adjustment"]
    PHASE_ADJ --> CORRECTION["Apply Correction<br/>Profile"]
```

**Zero-Crossing Synchronization**
Sources: [dsd_symbol.cpp:154-173](), [dsd_symbol.cpp:27-30]()

The system uses different correction profiles for different symbol rates:
- 9600 baud (5 samples/symbol): `m_zeroCrossingCorrectionProfile9600`
- 4800 baud (10 samples/symbol): `m_zeroCrossingCorrectionProfile4800` 
- 2400 baud (20 samples/symbol): `m_zeroCrossingCorrectionProfile2400`

## Symbol Rate Configuration

The `setSamplesPerSymbol()` method configures the system for different symbol rates:

| Symbol Rate | Samples/Symbol | Filter Frequency | PLL Parameters | Correction Profile |
|-------------|----------------|------------------|----------------|-------------------|
| 9600 baud   | 5             | 9600 Hz         | α=0.2, β=0.003 | Profile9600       |
| 4800 baud   | 10            | 4800 Hz         | α=0.1, β=0.003 | Profile4800       |
| 2400 baud   | 20            | 2400 Hz         | α=0.05, β=0.003| Profile2400       |

Sources: [dsd_symbol.cpp:357-397]()

## Sync Pattern Detection

The `DSDSync` class provides pattern matching capabilities for protocol identification and frame synchronization:

```mermaid
flowchart TD
    SYMBOLS["Symbol Buffer<br/>(24-32 symbols)"] --> MATCH_ENGINE["DSDSync<br/>matchSome() or matchAll()"]
    
    PATTERNS["Sync Patterns<br/>m_syncPatterns[27][32]"] --> MATCH_ENGINE
    TOLERANCE["Error Tolerance<br/>m_syncLenTol[27][2]"] --> MATCH_ENGINE
    
    MATCH_ENGINE --> ERROR_COUNT["Calculate<br/>m_syncErrors[pattern]"]
    ERROR_COUNT --> THRESHOLD{"Errors ≤<br/>Tolerance?"}
    
    THRESHOLD -->|"Yes"| MATCH_FOUND["Pattern Match<br/>Found"]
    THRESHOLD -->|"No"| NO_MATCH["No Pattern<br/>Match"]
    
    MATCH_FOUND --> PROTOCOL_ID["Identify Protocol<br/>and Frame Type"]
```

**Sync Pattern Matching Process**
Sources: [dsd_sync.cpp:97-148](), [dsd_sync.h:25-74]()

### Supported Sync Patterns

The system recognizes sync patterns for multiple protocols:

| Protocol | Pattern Type | Length | Tolerance | Pattern ID |
|----------|-------------|--------|-----------|------------|
| DMR      | Data BS     | 24     | 2         | SyncDMRDataBS |
| DMR      | Voice BS    | 24     | 2         | SyncDMRVoiceBS |
| dPMR     | FS1 Header  | 24     | 2         | SyncDPMRFS1 |
| dPMR     | FS2 Super   | 12     | 1         | SyncDPMRFS2 |
| dPMR     | FS3 End     | 12     | 1         | SyncDPMRFS3 |
| NXDN     | RDCH Full   | 19     | 1         | SyncNXDNRDCHFull |
| D-Star   | Header      | 24     | 2         | SyncDStarHeader |
| YSF      | Frame Sync  | 20     | 1         | SyncYSF |

Sources: [dsd_sync.cpp:23-89]()

## Protocol-Specific Sync Usage

Each protocol decoder uses sync patterns differently for frame boundary detection:

```mermaid
flowchart TD
    SYMBOL_STREAM["Symbol Stream"] --> BUFFER["Sync Detection<br/>Buffer"]
    
    BUFFER --> DMR_SYNC["DMR Sync<br/>24-symbol patterns"]
    BUFFER --> DPMR_SYNC["dPMR Sync<br/>12/24-symbol patterns"]
    BUFFER --> NXDN_SYNC["NXDN Sync<br/>10/19-symbol patterns"]
    
    DMR_SYNC --> DMR_FRAMES["DMR Frame<br/>Processing"]
    DPMR_SYNC --> DPMR_STATE["dPMR State<br/>Machine"]
    NXDN_SYNC --> NXDN_FRAMES["NXDN Frame<br/>Processing"]
    
    DPMR_STATE --> EXTENSIVE_SEARCH["Extensive Sync<br/>Search"]
    EXTENSIVE_SEARCH --> DPMR_RECOVER["Sync Recovery"]
```

**Protocol Sync Pattern Usage**
Sources: [dpmr.cpp:260-379](), [dsd_sync.cpp:117-148]()

### dPMR Extensive Sync Search

The dPMR implementation includes sophisticated sync recovery mechanisms:

```mermaid
stateDiagram-v2
    [*] --> PostFrame: "Frame Complete"
    PostFrame --> SuperFrame: "FS2 Detected"
    PostFrame --> EndFrame: "FS3 Detected"
    PostFrame --> ExtSearch: "No Sync Found"
    
    ExtSearch --> ExtSearch: "Continue Search<br/>m_syncCycle++"
    ExtSearch --> SuperFrame: "FS2 Found"
    ExtSearch --> [*]: "Preamble Detected<br/>Full Resync"
    
    SuperFrame --> PostFrame: "Superframe Complete"
    EndFrame --> [*]: "End Frame Complete"
```

**dPMR Sync State Machine**
Sources: [dpmr.cpp:330-379](), [dpmr.cpp:106-154]()

## Data Structures and Buffers

The symbol processing system uses several circular buffers to manage symbol streams:

| Buffer | Type | Size | Purpose |
|--------|------|------|---------|
| `m_binSymbolBuffer` | DoubleBuffer\<unsigned char\> | 1024 | Digitized symbols for protocol processing |
| `m_syncSymbolBuffer` | DoubleBuffer\<unsigned char\> | 64 | Symbols for sync detection (±1 → 1, ±3 → 3) |
| `m_nonInvertedSyncSymbolBuffer` | DoubleBuffer\<unsigned char\> | 64 | Non-inverted sync symbols |
| `m_lmmSamples` | lemiremaxmintruestreaming\<short\> | Variable | Running min/max calculation |

Sources: [dsd_symbol.h:119-125](), [dsd_symbol.cpp:40-45]()

## Symbol Quality Metrics

The system provides several quality indicators:

- **Symbol Sync Quality**: Based on timing correction frequency over 100-symbol periods
- **PLL Lock Status**: Indicates if the PLL has achieved lock
- **Signal Level**: Calculated as `(max - min) / 328`
- **Zero Crossing Position**: Timing offset from optimal sampling point

Sources: [dsd_symbol.cpp:279-290](), [dsd_symbol.h:53-61]()

---

# Page: Data Structures and Buffers

# Data Structures and Buffers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/Modules/FindLibMbe.cmake](cmake/Modules/FindLibMbe.cmake)
- [cmake/Modules/FindSerialDV.cmake](cmake/Modules/FindSerialDV.cmake)
- [doublebuffer.h](doublebuffer.h)
- [dsd_state.cpp](dsd_state.cpp)
- [dsd_state.h](dsd_state.h)

</details>



This document describes the internal data structures and buffer management systems used throughout the dsdcc library for maintaining decoder state, managing circular buffers, and handling audio output. These structures form the backbone of the signal processing pipeline and protocol decoders.

For information about the high-level signal processing flow, see [Signal Processing Pipeline](#2.1). For details about audio output processing, see [Audio Processing](#4).

## Core State Management

The central data structure in dsdcc is the `DSDState` class, which maintains all decoder state information, buffers, and output management. This class serves as a shared context across all protocol decoders and processing stages.

### DSDState Structure Layout

```mermaid
classDiagram
    class DSDState {
        +int maxbuf[1024]
        +int minbuf[1024]
        +int midx
        +char fsubtype[16]
        +char ftype[16]
        +int symbolcnt
        +char tg[25][16]
        +int tgcount
        +char slot0light[27]
        +char slot1light[27]
        +char algid[9]
        +char keyid[17]
        +short* output_buffer
        +float* output_samples
        +int output_offset
        +int output_num_samples
        +int output_length
        +P25Heuristics p25_heuristics
        +P25Heuristics inv_p25_heuristics
        +DSDState()
        +~DSDState()
    }
```

Sources: [dsd_state.h:30-71](), [dsd_state.cpp:22-78]()

### Signal Level Tracking Buffers

The `DSDState` class maintains circular buffers for tracking signal amplitude characteristics:

| Buffer | Size | Purpose | Initialization |
|--------|------|---------|----------------|
| `maxbuf` | 1024 entries | Track maximum signal levels | Set to 15000 |
| `minbuf` | 1024 entries | Track minimum signal levels | Set to -15000 |
| `midx` | Single index | Current position in min/max buffers | Set to 0 |

These buffers work together to maintain a rolling window of signal amplitude data, essential for automatic gain control and signal quality assessment during decoding.

Sources: [dsd_state.cpp:28-38]()

### Protocol State Buffers

The state structure maintains various fixed-size character arrays for protocol-specific information:

```mermaid
graph TB
    subgraph "Frame Type Information"
        ftype["ftype[16]<br/>Frame type string"]
        fsubtype["fsubtype[16]<br/>Frame subtype string"]
    end
    
    subgraph "Talkgroup Management"
        tg["tg[25][16]<br/>Talkgroup history array"]
        tgcount["tgcount<br/>Current talkgroup count"]
        lasttg["lasttg<br/>Last talkgroup ID"]
        lastsrc["lastsrc<br/>Last source ID"]
    end
    
    subgraph "DMR Slot Display"
        slot0light["slot0light[27]<br/>Slot 0 status display"]
        slot1light["slot1light[27]<br/>Slot 1 status display"]
        currentslot["currentslot<br/>Active slot indicator"]
    end
    
    subgraph "Encryption Information"
        algid["algid[9]<br/>Algorithm ID string"]
        keyid["keyid[17]<br/>Key ID string"]
    end
```

Sources: [dsd_state.h:40-61](), [dsd_state.cpp:39-66]()

### Audio Output Buffer System

The output buffer system manages the conversion from decoded voice frames to PCM audio output:

```mermaid
graph LR
    subgraph "Output Buffer Management"
        output_buffer["output_buffer<br/>short* PCM samples"]
        output_samples["output_samples<br/>float* processed audio"]
        output_offset["output_offset<br/>Current write position"]
        output_num_samples["output_num_samples<br/>Available samples"]
        output_length["output_length<br/>Total buffer size"]
        output_finished["output_finished<br/>Completion flag"]
    end
    
    output_buffer --> output_samples
    output_offset --> output_buffer
    output_num_samples --> output_samples
```

Sources: [dsd_state.h:65-70](), [dsd_state.cpp:70-75]()

## Circular Buffer Implementation

The `DoubleBuffer` template class provides an efficient circular buffer implementation used throughout the signal processing pipeline. This design eliminates the need for data copying when accessing contiguous sequences that wrap around the buffer boundary.

### DoubleBuffer Architecture

```mermaid
graph TB
    subgraph "DoubleBuffer Template Class"
        size["m_size<br/>Buffer capacity"]
        index["m_index<br/>Current write position"]
        buffer["m_buffer<br/>T* data array (2*m_size)"]
    end
    
    subgraph "Memory Layout"
        first_half["First Half<br/>[0...m_size-1]"]
        second_half["Second Half<br/>[m_size...2*m_size-1]"]
    end
    
    buffer --> first_half
    buffer --> second_half
    index --> first_half
    index --> second_half
    
    subgraph "Key Operations"
        push["push(T item)<br/>Add item to both positions"]
        getData["getData(shift)<br/>Get pointer to oldest data"]
        getBack["getBack(shift)<br/>Get pointer from newest"]
        move["move(distance)<br/>Adjust read position"]
    end
```

The double buffer maintains two identical copies of the data, allowing contiguous access to sequences that would otherwise wrap around the buffer boundary.

Sources: [doublebuffer.h:26-127]()

### Buffer Access Patterns

The `DoubleBuffer` class provides several access methods optimized for different use cases:

| Method | Purpose | Return Type | Use Case |
|--------|---------|-------------|----------|
| `push(T item)` | Add new data | void | Write operations |
| `getData(shift=0)` | Access from oldest | T* | Forward sequential reads |
| `getBack(shift=0)` | Access from newest | T* | Reverse sequential reads |
| `getLatest()` | Get most recent | T& | Single item access |
| `move(distance)` | Adjust position | void | Buffer repositioning |

The implementation ensures that `m_buffer[i]` and `m_buffer[i + m_size]` always contain identical data, eliminating boundary checks during sequential access operations.

Sources: [doublebuffer.h:76-121]()

### Memory Management Strategy

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant DB as "DoubleBuffer"
    participant Mem as "Memory"
    
    App->>DB: DoubleBuffer(size)
    DB->>Mem: new T[2*size]
    DB->>DB: reset()
    
    loop Data Processing
        App->>DB: push(item)
        DB->>Mem: buffer[index] = item
        DB->>Mem: buffer[index+size] = item
        DB->>DB: index = (index+1) % size
    end
    
    App->>DB: getData(shift)
    DB->>App: &buffer[index+shift]
    
    App->>DB: ~DoubleBuffer()
    DB->>Mem: delete[] buffer
```

Sources: [doublebuffer.h:30-66]()

## Memory Allocation Patterns

The dsdcc library uses several memory management patterns optimized for real-time signal processing:

### Stack-Based Fixed Arrays

Most protocol state information uses fixed-size arrays allocated on the stack or as class members:

```mermaid
graph TB
    subgraph "Fixed Size Allocations"
        maxmin["maxbuf[1024], minbuf[1024]<br/>Signal level tracking"]
        talkgroups["tg[25][16]<br/>Talkgroup history"]
        display["slot0light[27], slot1light[27]<br/>Status displays"]
        crypto["algid[9], keyid[17]<br/>Encryption metadata"]
    end
    
    subgraph "Advantages"
        predictable["Predictable memory usage"]
        fast["Fast allocation/deallocation"]
        cache["Good cache locality"]
    end
    
    maxmin --> predictable
    talkgroups --> fast
    display --> cache
```

Sources: [dsd_state.h:37-59]()

### Dynamic Buffer Allocation

Audio output buffers use dynamic allocation to handle variable-length decoded audio:

```mermaid
graph LR
    subgraph "Dynamic Allocation"
        init["Initialization<br/>output_buffer = 0"]
        alloc["Runtime Allocation<br/>Based on audio requirements"]
        manage["Managed by decoder<br/>Resize as needed"]
        cleanup["Automatic cleanup<br/>In destructor"]
    end
    
    init --> alloc
    alloc --> manage
    manage --> cleanup
```

Sources: [dsd_state.cpp:70-75]()

## Buffer Synchronization and Thread Safety

The data structures in dsdcc are designed for single-threaded operation within the decoder pipeline. The `DoubleBuffer` class and `DSDState` structure assume sequential access patterns typical of signal processing applications.

### Access Pattern Optimization

```mermaid
graph TB
    subgraph "Signal Processing Access Pattern"
        input["Input Samples"]
        process["Sequential Processing"]
        output["Output Generation"]
    end
    
    subgraph "Buffer Design"
        circular["Circular buffers for streaming"]
        double["Double buffering for wraparound"]
        fixed["Fixed arrays for state"]
    end
    
    input --> circular
    process --> double
    output --> fixed
    
    subgraph "Performance Benefits"
        nocopy["No data copying"]
        predictable["Predictable access times"]
        cache_friendly["Cache-friendly patterns"]
    end
    
    circular --> nocopy
    double --> predictable
    fixed --> cache_friendly
```

Sources: [doublebuffer.h:94-121](), [dsd_state.h:30-71]()