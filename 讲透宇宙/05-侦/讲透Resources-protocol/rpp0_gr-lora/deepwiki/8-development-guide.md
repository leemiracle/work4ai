<!-- source: DeepWiki mcp.deepwiki.com · repo rpp0/gr-lora · page 8 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [apps/grlora_analyze.py](apps/grlora_analyze.py)
- [include/lora/CMakeLists.txt](include/lora/CMakeLists.txt)
- [include/lora/controller.h](include/lora/controller.h)
- [include/lora/debugger.h](include/lora/debugger.h)
- [lib/CMakeLists.txt](lib/CMakeLists.txt)
- [lib/dbugr.hpp](lib/dbugr.hpp)
- [lib/debugger.cc](lib/debugger.cc)
- [python/CMakeLists.txt](python/CMakeLists.txt)
- [python/__init__.py](python/__init__.py)
- [python/lorasocket.py](python/lorasocket.py)

</details>



This guide provides resources for developers who want to extend, modify, or contribute to the gr-lora project. It covers the build system configuration, debugging utilities, and procedures for adding new GNU Radio blocks to the module.

For information about using gr-lora as an end-user, see [Getting Started](#2). For detailed API documentation, see [Reference](#9).

## Overview

The gr-lora project follows the GNU Radio Out-Of-Tree (OOT) module conventions, with a CMake-based build system that manages compilation of C++ core components, Python bindings, and GNU Radio Companion block definitions. The codebase includes comprehensive debugging utilities and a well-structured testing framework to facilitate development.

**Sources:** [CMakeLists.txt:1-179](), [lib/CMakeLists.txt:1-89](), [python/CMakeLists.txt:1-52]()

## Project Structure

The repository is organized into distinct directories for different components:

```mermaid
graph TB
    ROOT["gr-lora/"]
    
    ROOT --> INCLUDE["include/lora/<br/>Public C++ Headers<br/>decoder.h, channelizer.h<br/>controller.h, debugger.h"]
    ROOT --> LIB["lib/<br/>C++ Implementation<br/>decoder_impl.cc<br/>channelizer_impl.cc<br/>dbugr.hpp"]
    ROOT --> PYTHON["python/<br/>Python Modules<br/>lora_receiver.py<br/>loraconfig.py<br/>lorasocket.py"]
    ROOT --> GRC["grc/<br/>Block Definitions<br/>*.block.yml"]
    ROOT --> APPS["apps/<br/>Applications<br/>grlora_analyze.py<br/>lora_receive_*.py"]
    ROOT --> CMAKE["cmake/<br/>Build Modules<br/>loraConfig.cmake"]
    ROOT --> TESTS["tests/<br/>Test Data<br/>short_test_*.sigmf-*<br/>long_test_*.sigmf-*"]
    
    LIB --> LIB_CMAKE["lib/CMakeLists.txt<br/>Shared Library Build"]
    PYTHON --> PY_CMAKE["python/CMakeLists.txt<br/>Python Install + Tests"]
    INCLUDE --> INC_CMAKE["include/lora/CMakeLists.txt<br/>Header Install"]
    GRC --> GRC_CMAKE["grc/CMakeLists.txt<br/>Block Install"]
```

**Sources:** [CMakeLists.txt:159-171](), [lib/CMakeLists.txt:25-33](), [python/CMakeLists.txt:22-37](), [include/lora/CMakeLists.txt:23-35]()

## Build Configuration

The build system supports several compile-time options that affect system behavior:

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `GRLORA_DEBUG` | Boolean | OFF | Enable debug output and macros |
| `HAS_MONGODB` | Boolean | OFF | Enable MongoDB storage support |
| `CMAKE_BUILD_TYPE` | String | Release | Build type (Release/Debug) |
| `ENABLE_DOXYGEN` | Boolean | ON/OFF | Build API documentation |

These options are set during CMake configuration:

```bash
cmake -DGRLORA_DEBUG=ON -DHAS_MONGODB=OFF ..
```

When `GRLORA_DEBUG` is enabled, the preprocessor symbol `GRLORA_DEBUG` is defined, activating debugging macros throughout the codebase:

[CMakeLists.txt:12-18]()

**Sources:** [CMakeLists.txt:12-18](), [CMakeLists.txt:138-142]()

## Development Workflow

The typical development workflow involves building, testing, and debugging modifications to the codebase:

```mermaid
graph LR
    EDIT["Edit Source<br/>C++/Python Files"]
    BUILD["cmake && make"]
    INSTALL["sudo make install"]
    TEST["Run Tests<br/>qa_*.py"]
    DEBUG["Debug with<br/>DBGR macros<br/>grlora_analyze.py"]
    
    EDIT --> BUILD
    BUILD --> INSTALL
    INSTALL --> TEST
    TEST --> DEBUG
    DEBUG --> EDIT
    
    BUILD -.->|Failure| EDIT
    TEST -.->|Failure| DEBUG
```

**Detailed Build Steps:**

1. **Configure**: `cmake -B build -S . -DGRLORA_DEBUG=ON`
2. **Compile**: `cmake --build build`
3. **Install**: `sudo cmake --install build`
4. **Test**: `cd build && ctest -V`

**Sources:** [CMakeLists.txt:23-25](), [python/CMakeLists.txt:42-51]()

## Debugging Infrastructure

The gr-lora project provides multiple debugging mechanisms for signal processing development:

### DBGR Macro System

The debug macro system in [lib/dbugr.hpp:1-168]() provides conditional compilation of debug code:

```mermaid
graph TB
    subgraph "Debug Macros - dbugr.hpp"
        PAUSE["DBGR_PAUSE(MSG)<br/>Interactive breakpoint"]
        FILE["DBGR_QUICK_TO_FILE<br/>Write data to file"]
        SIGNAL["DBGR_WRITE_SIGNAL<br/>Compare ideal vs. actual"]
        CHRONO_START["DBGR_START_TIME_MEASUREMENT<br/>Begin timing"]
        CHRONO_INTER["DBGR_INTERMEDIATE_TIME_MEASUREMENT<br/>Checkpoint timing"]
        CHRONO_STOP["DBGR_STOP_TIME_MEASUREMENT<br/>Report total time"]
    end
    
    subgraph "Conditional Compilation"
        GRLORA_DEBUG["#ifdef GRLORA_DEBUG"]
        DBGR_CHRONO["#ifdef DBGR_CHRONO"]
        
        GRLORA_DEBUG -.enables.-> PAUSE
        GRLORA_DEBUG -.enables.-> FILE
        GRLORA_DEBUG -.enables.-> SIGNAL
        DBGR_CHRONO -.enables.-> CHRONO_START
        DBGR_CHRONO -.enables.-> CHRONO_INTER
        DBGR_CHRONO -.enables.-> CHRONO_STOP
    end
```

When `GRLORA_DEBUG` is not defined, all debug macros expand to empty statements with zero runtime overhead. When enabled, they provide:

- **DBGR_PAUSE**: Interactive breakpoints with custom messages [lib/dbugr.hpp:39]()
- **DBGR_QUICK_TO_FILE**: Write arrays to files for external analysis [lib/dbugr.hpp:41-55]()
- **DBGR_WRITE_SIGNAL**: Compare ideal and sample signals, output to `/tmp/DBGR.txt` [lib/dbugr.hpp:57-94]()
- **DBGR_START_TIME_MEASUREMENT**: Begin performance timing with nanosecond precision [lib/dbugr.hpp:131-138]()
- **DBGR_INTERMEDIATE_TIME_MEASUREMENT**: Record checkpoint times [lib/dbugr.hpp:146-155]()
- **DBGR_STOP_TIME_MEASUREMENT**: Report total execution time [lib/dbugr.hpp:157-160]()

**Sources:** [lib/dbugr.hpp:34-96](), [lib/dbugr.hpp:99-166]()

### Unix Socket Debugger

The `debugger` class provides real-time signal streaming to external analysis tools via Unix domain sockets:

```mermaid
sequenceDiagram
    participant Decoder as "decoder_impl"
    participant Debugger as "debugger class<br/>(lib/debugger.cc)"
    participant Socket as "Unix Socket<br/>/tmp/gr_lora.sock"
    participant Analyzer as "grlora_analyze.py"
    
    Decoder->>Debugger: attach("/tmp/gr_lora.sock")
    Debugger->>Socket: connect()
    
    Note over Analyzer: python3 grlora_analyze.py
    Analyzer->>Socket: listen()
    
    loop Signal Processing
        Decoder->>Debugger: store_samples(samples, length)
        Debugger->>Debugger: d_samples.push_back()
    end
    
    Decoder->>Debugger: analyze_samples(clear, draw_over)
    Debugger->>Socket: send(header)
    Debugger->>Socket: send(gr_complex array)
    Socket->>Analyzer: receive data
    Analyzer->>Analyzer: plot with matplotlib
```

**Key Classes and Methods:**

- `debugger::attach(path)`: Connect to Unix socket [lib/debugger.cc:21-37]()
- `debugger::store_samples(samples, length)`: Buffer samples for transmission [lib/debugger.cc:77-81]()
- `debugger::analyze_samples(clear, draw_over)`: Send buffered samples [lib/debugger.cc:51-75]()
- `Plotter` class in `grlora_analyze.py`: Receive and visualize signals [apps/grlora_analyze.py:48-120]()

**Sources:** [lib/debugger.cc:1-84](), [include/lora/debugger.h:1-56](), [apps/grlora_analyze.py:1-152]()

## Test Infrastructure

The project includes comprehensive unit tests for all major components:

```mermaid
graph TB
    subgraph "Python Tests - python/CMakeLists.txt"
        QA_CHAN["qa_channelizer.py"]
        QA_CTRL["qa_controller.py"]
        QA_DBGR["qa_debugger.py"]
        QA_DEC["qa_decoder.py"]
        QA_FSINK["qa_message_file_sink.py"]
        QA_SSINK["qa_message_socket_sink.py"]
        QA_SSRC["qa_message_socket_source.py"]
    end
    
    subgraph "C++ Tests - lib/CMakeLists.txt"
        TEST_LORA["test_lora.cc"]
        QA_LORA["qa_lora.cc"]
        QA_SOCKET["qa_message_socket_sink.cc"]
    end
    
    subgraph "Test Execution"
        CTEST["ctest -V"]
    end
    
    QA_CHAN --> CTEST
    QA_CTRL --> CTEST
    QA_DBGR --> CTEST
    QA_DEC --> CTEST
    QA_FSINK --> CTEST
    QA_SSINK --> CTEST
    QA_SSRC --> CTEST
    TEST_LORA --> CTEST
    QA_LORA --> CTEST
    QA_SOCKET --> CTEST
```

Tests are registered using the `GR_ADD_TEST` and `GR_ADD_CPP_TEST` CMake macros:

[python/CMakeLists.txt:44-51]()
[lib/CMakeLists.txt:84-88]()

To run all tests: `cd build && ctest -V`

For comprehensive system-level validation using captured RF signals, see [Testing and Validation](#7).

**Sources:** [python/CMakeLists.txt:42-51](), [lib/CMakeLists.txt:65-88]()

## Extending gr-lora

### Adding C++ Blocks

To add a new GNU Radio block to gr-lora:

1. **Generate skeleton**: Use `gr_modtool` to create block scaffolding
2. **Implement**: Add C++ implementation in `lib/` and header in `include/lora/`
3. **Register**: Update [lib/CMakeLists.txt:25-33]() to include new source files
4. **Expose**: Update [include/lora/CMakeLists.txt:23-34]() to install public headers
5. **Bind**: Create Python bindings in `python/bindings/`
6. **Define GRC block**: Create `*.block.yml` in `grc/` directory

For detailed guidance, see [Adding New Blocks](#8.3).

**Sources:** [lib/CMakeLists.txt:25-33](), [include/lora/CMakeLists.txt:23-35]()

### Python-Only Components

Python-only components (like `lora_receiver.py`, `lorasocket.py`) are simpler to add:

1. **Create module**: Add `.py` file in `python/` directory
2. **Register**: Update [python/CMakeLists.txt:22-29]() with new filename
3. **Import**: Update [python/__init__.py:22-24]() if needed

The `LoRaUDPServer` class demonstrates a pure Python utility:

[python/lorasocket.py:4-34]()

**Sources:** [python/CMakeLists.txt:22-37](), [python/__init__.py:1-25](), [python/lorasocket.py:1-35]()

## Conditional Features

### MongoDB Support

When `HAS_MONGODB` is enabled, the `message_mongodb_sink.py` module is installed:

[python/CMakeLists.txt:31-37]()

This allows decoded LoRa frames to be stored directly to MongoDB for persistence and analysis.

**Sources:** [CMakeLists.txt:12](), [python/CMakeLists.txt:31-37]()

### Debug Mode Impact

Enabling `GRLORA_DEBUG` has several effects:

1. **Macro activation**: All `DBGR_*` macros become active [lib/dbugr.hpp:34-96]()
2. **Performance impact**: Additional file I/O and timing measurements
3. **Binary size**: Debug symbols and additional code paths included
4. **Output verbosity**: Console messages and file outputs generated

Production deployments should use `GRLORA_DEBUG=OFF` for optimal performance.

**Sources:** [CMakeLists.txt:15-18](), [lib/dbugr.hpp:34-96]()

## Build Artifacts

The build process generates the following artifacts:

| Artifact | Location | Purpose |
|----------|----------|---------|
| `libgnuradio-lora.so` | `lib${LIB_SUFFIX}/` | Shared library with C++ blocks |
| `lora_python.so` | Python site-packages | Python bindings via pybind11 |
| `*.block.yml` | `${GR_PKG_DATA_DIR}/grc/blocks/` | GRC block definitions |
| Python modules | `${GR_PYTHON_DIR}/lora/` | Pure Python components |

**Sources:** [CMakeLists.txt:96-108](), [lib/CMakeLists.txt:41-54]()

## Development Tools

### Signal Analysis

The `grlora_analyze.py` tool provides real-time visualization of signal processing:

- **Launch**: `python3 apps/grlora_analyze.py`
- **Socket path**: `/tmp/gr_lora.sock` [apps/grlora_analyze.py:52]()
- **Visualization**: Real and imaginary components, instantaneous frequency [apps/grlora_analyze.py:109-110]()

**Sources:** [apps/grlora_analyze.py:1-152]()

### Performance Profiling

Enable timing measurements by defining `DBGR_CHRONO`:

[lib/dbugr.hpp:99-166]()

This provides per-function timing with nanosecond precision, useful for identifying performance bottlenecks.

**Sources:** [lib/dbugr.hpp:99-166]()

## Next Steps

For detailed information on specific development topics, see:

- [Build System](#8.1) - CMake configuration and compilation options
- [Debugging and Profiling](#8.2) - Advanced debugging techniques and tools
- [Adding New Blocks](#8.3) - Step-by-step guide for extending gr-lora

---

