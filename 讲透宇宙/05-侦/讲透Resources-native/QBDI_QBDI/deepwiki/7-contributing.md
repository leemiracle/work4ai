<!-- source: DeepWiki mcp.deepwiki.com · repo QBDI/QBDI · page 7 Contributing · fetched 2026-11-16 -->

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [cmake/QBDIOptions.cmake](cmake/QBDIOptions.cmake)
- [examples/pyqbdi/trace_preload.py](examples/pyqbdi/trace_preload.py)
- [package/CMakeLists.txt](package/CMakeLists.txt)
- [tools/CMakeLists.txt](tools/CMakeLists.txt)

</details>



This page provides a comprehensive guide for contributors to the QBDI project, covering build system configuration, development workflows, testing procedures, and packaging processes. It focuses on the technical aspects of setting up a development environment and understanding the build infrastructure.

For information about the overall build system architecture, see [Build System](#5). For details about specific tools and utilities, see [Tools and Utilities](#4). For CI/CD pipeline information, see [CI/CD and Packaging](#6).

## Development Environment Setup

QBDI uses CMake as its primary build system with extensive configuration options to support development across multiple platforms and architectures. Contributors need to understand the build option system defined in the CMake configuration files.

### Build Configuration Options

The build system provides numerous configuration options through CMake variables defined in [cmake/QBDIOptions.cmake:1-151](). These options control which components are built and how they are configured:

#### Core Library Options

| Option | Default | Purpose |
|--------|---------|---------|
| `QBDI_STATIC_LIBRARY` | ON | Build the static library |
| `QBDI_SHARED_LIBRARY` | ON | Build the shared library |
| `QBDI_CCACHE` | ON | Enable CCACHE or SCCACHE |
| `QBDI_ASAN` | OFF | Enable AddressSanitizer for debugging |
| `QBDI_LOG_DEBUG` | OFF | Enable Debug log level |

#### Development and Testing Options

| Option | Default | Purpose |
|--------|---------|---------|
| `QBDI_TEST` | ON | Compile tests |
| `QBDI_BENCHMARK` | OFF | Compile benchmark |
| `QBDI_EXAMPLES` | OFF | Compile examples |

#### Tools and Bindings Options

| Option | Default | Purpose |
|--------|---------|---------|
| `QBDI_TOOLS_QBDIPRELOAD` | ON | Compile QBDIPreload |
| `QBDI_TOOLS_VALIDATOR` | OFF | Compile the validator |
| `QBDI_TOOLS_PYQBDI` | ON | Compile Python binding |
| `QBDI_TOOLS_FRIDAQBDI` | ON | Install frida-qbdi |

Sources: [cmake/QBDIOptions.cmake:1-151]()

### Build System Dependencies

The CMake configuration enforces several dependency relationships between build options as defined in [cmake/QBDIOptions.cmake:86-115]():

```mermaid
graph TB
    StaticLib["QBDI_STATIC_LIBRARY"]
    SharedLib["QBDI_SHARED_LIBRARY"]
    Test["QBDI_TEST"]
    Benchmark["QBDI_BENCHMARK"]
    PyQBDI["QBDI_TOOLS_PYQBDI"]
    QBDIPreload["QBDI_TOOLS_QBDIPRELOAD"]
    Validator["QBDI_TOOLS_VALIDATOR"]
    Examples["QBDI_EXAMPLES"]
    
    StaticLib --> Test
    StaticLib --> Benchmark
    StaticLib --> PyQBDI
    StaticLib --> QBDIPreload
    StaticLib --> Validator
    SharedLib --> Examples
    QBDIPreload --> Validator
    
    StaticLib -.->|"FATAL_ERROR if missing"| Test
    StaticLib -.->|"FATAL_ERROR if missing"| Benchmark
    StaticLib -.->|"FATAL_ERROR if missing"| PyQBDI
    StaticLib -.->|"FATAL_ERROR if missing"| QBDIPreload
    StaticLib -.->|"FATAL_ERROR if missing"| Validator
    SharedLib -.->|"FATAL_ERROR if missing"| Examples
    QBDIPreload -.->|"FATAL_ERROR if missing"| Validator
```

**Build System Dependencies and Requirements**

Sources: [cmake/QBDIOptions.cmake:86-115]()

## Development Workflow

### Setting Up the Build Environment

Contributors should configure their build environment using the CMake options system. The recommended development configuration includes:

```bash
cmake -DQBDI_TEST=ON \
      -DQBDI_EXAMPLES=ON \
      -DQBDI_LOG_DEBUG=ON \
      -DQBDI_CCACHE=ON \
      -DCMAKE_BUILD_TYPE=Debug \
      <source_directory>
```

### Tool Development Workflow

The tools subsystem includes several components that contributors may need to work with, as defined in [tools/CMakeLists.txt:1-21]():

```mermaid
graph TB
    subgraph "Core Tools"
        QBDIPreload["QBDIPreload"]
        Validator["validator"]
        WinPreloader["QBDIWinPreloader"]
    end
    
    subgraph "Language Bindings"
        PyQBDI["pyqbdi"]
    end
    
    subgraph "Build Conditions"
        PreloadFlag["QBDI_TOOLS_QBDIPRELOAD=ON"]
        ValidatorFlag["QBDI_TOOLS_VALIDATOR=ON"]
        PyFlag["QBDI_TOOLS_PYQBDI=ON"]
        WindowsPlatform["QBDI_PLATFORM_WINDOWS"]
    end
    
    PreloadFlag --> QBDIPreload
    ValidatorFlag --> Validator
    WindowsPlatform --> WinPreloader
    PyFlag --> PyQBDI
    
    QBDIPreload --> Validator
    QBDIPreload --> WinPreloader
```

**Tools Build Configuration Flow**

Sources: [tools/CMakeLists.txt:1-21]()

### Testing and Validation

The build system includes comprehensive testing capabilities through the `QBDI_TEST` option. Contributors working on core functionality should ensure tests pass. The validator tool, enabled with `QBDI_TOOLS_VALIDATOR`, provides execution comparison between instrumented and native code.

For Python development, contributors can reference examples like [examples/pyqbdi/trace_preload.py:1-15]() which demonstrates the PyQBDI preload functionality with callback registration.

## Packaging and Distribution

### Package Components

The packaging system defines several components for distribution as specified in [package/CMakeLists.txt:23-30]():

- `QBDI`: Core library and headers
- `QBDITemplate`: Template files 
- `QBDIFridaTemplate`: Frida integration templates

### Python Package Development

Python contributors should be aware of the manifest configuration in [MANIFEST.in:1-20]() which defines what gets included in Python packages:

- CMake files and build system
- Tools including `pyqbdi` and `QBDIPreload`
- Source code and headers
- Documentation files

### Platform-Specific Packaging

The packaging system supports multiple output formats based on the target platform:

| Platform | Generator | Package Format |
|----------|-----------|----------------|
| Windows x86_64 | NSIS64 | .exe installer |
| Windows x86 | NSIS | .exe installer |
| macOS | productbuild | .pkg |
| Linux/Other | TGZ | .tar.gz |

Sources: [package/CMakeLists.txt:10-21]()

## Architecture-Specific Considerations

### AVX Support Configuration

For x86/x86_64 development, contributors should be aware of the AVX configuration option `QBDI_DISABLE_AVX` which allows forcing AVX disable if dynamic detection is problematic [cmake/QBDIOptions.cmake:10-17]().

### Platform Limitations

Certain tools have platform restrictions:
- `QBDI_TOOLS_VALIDATOR` is disabled on Windows [cmake/QBDIOptions.cmake:60-66]()
- `QBDI_TOOLS_QBDIPRELOAD` and `QBDI_TOOLS_VALIDATOR` are disabled on iOS and Android [cmake/QBDIOptions.cmake:56-70]()
- `QBDI_TOOLS_PYQBDI` is only available on 64-bit Windows, Linux, and macOS [cmake/QBDIOptions.cmake:72-80]()

## Debug and Development Features

### Logging Configuration

Debug logging is automatically enabled when `CMAKE_BUILD_TYPE=Debug` [cmake/QBDIOptions.cmake:126-133](). Contributors can also manually enable it with `QBDI_LOG_DEBUG=ON`.

### AddressSanitizer Support

The build system provides AddressSanitizer support through `QBDI_ASAN=ON` for memory debugging, though this may significantly slow down execution [cmake/QBDIOptions.cmake:19-21]().

Sources: [cmake/QBDIOptions.cmake:19-24](), [cmake/QBDIOptions.cmake:126-133]()