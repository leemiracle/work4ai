<!-- source: DeepWiki mcp.deepwiki.com · repo skywind3000/kcp · page 6 Project Information · fetched 2026-11-12 -->

# Project Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- LICENSE

</details>



This page provides essential information about the KCP project infrastructure, including repository structure, build system architecture, and distribution mechanisms. For detailed licensing terms and contribution guidelines, see [License and Contributing](#6.1). For comprehensive build system documentation and CI/CD configuration, see [Build System](#6.2). For practical integration patterns and usage examples, see [Integration Examples](#6.3).

## Repository Overview

KCP is maintained by Lin Wei (skywind3000@gmail.com) and distributed under the MIT License. The project is hosted at https://github.com/skywind3000/kcp and consists of a focused set of files designed for minimal dependencies and straightforward integration.

| Property | Value |
|----------|-------|
| **Author** | Lin Wei (skywind3000) |
| **License** | MIT License |
| **Primary Language** | C (C89 compatible) |
| **Repository URL** | https://github.com/skywind3000/kcp |
| **Core Implementation** | Single translation unit (ikcp.c) |
| **Public API** | 17 exported functions |
| **Build System** | CMake 3.10+ |
| **CI Platform** | Travis CI (GCC + Clang) |

**Sources:** [LICENSE:1-21](), [CMakeLists.txt:1-3]()

## Repository Structure

The repository follows a flat, minimal structure optimized for library distribution:

```mermaid
graph TB
    ROOT["kcp/ (root)"]
    
    ROOT --> CORE_H["ikcp.h"]
    ROOT --> CORE_C["ikcp.c"]
    ROOT --> CMAKE["CMakeLists.txt"]
    ROOT --> LICENSE["LICENSE"]
    
    ROOT --> DOCS["Documentation Files"]
    DOCS --> README_CN["README.md"]
    DOCS --> README_EN["README.en.md"]
    DOCS --> PROTOCOL["protocol.txt"]
    
    ROOT --> TEST["Testing Infrastructure"]
    TEST --> TEST_CPP["test.cpp"]
    TEST --> TEST_H["test.h"]
    
    ROOT --> CI["CI Configuration"]
    CI --> TRAVIS[".travis.yml"]
    
    ROOT --> ASSETS["Assets"]
    ASSETS --> IMAGES["*.png"]
    ASSETS --> SVG["kcp.svg"]
    
    style CORE_C fill:#f9f9f9,stroke:#333,stroke-width:2px
    style CORE_H fill:#f9f9f9,stroke:#333,stroke-width:2px
    style CMAKE fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Key Files:**
- `ikcp.h` - Public API header with type definitions and function declarations
- `ikcp.c` - Complete protocol implementation (~3000 lines)
- `CMakeLists.txt` - Build configuration and installation rules
- `test.cpp` / `test.h` - Echo test harness with network simulator
- `LICENSE` - MIT License text
- Documentation files provide implementation details and usage examples in Chinese and English

**Sources:** Repository structure analysis from all provided files

## Build and Distribution Pipeline

The KCP project uses CMake as its build system, supporting both shared and static library builds across multiple platforms. The build process generates the library, installs headers, and exports CMake package configuration for downstream integration.

### Build Pipeline Flow

```mermaid
graph LR
    subgraph "Source Files"
        IKCP_H["ikcp.h<br/>(Public API)"]
        IKCP_C["ikcp.c<br/>(Implementation)"]
        TEST_CPP["test.cpp<br/>(Test Harness)"]
    end
    
    subgraph "CMake Build Process"
        CMAKE_CONFIG["CMake Configure<br/>CMAKE_MINIMUM_REQUIRED 3.10<br/>project(kcp LANGUAGES C)"]
        
        LIB_BUILD["add_library(kcp ikcp.c)"]
        TEST_BUILD["add_executable(kcp_test test.cpp)<br/>if BUILD_TESTING=ON"]
        
        CMAKE_CONFIG --> LIB_BUILD
        CMAKE_CONFIG --> TEST_BUILD
    end
    
    subgraph "Build Variants"
        STATIC["libkcp.a<br/>(Static Library)"]
        SHARED["libkcp.so / kcp.dll<br/>(Shared Library)"]
        EXPORTS_DEF["exports.def<br/>(Windows DLL Exports)"]
        
        LIB_BUILD --> STATIC
        LIB_BUILD --> SHARED
        SHARED -.->|Windows only| EXPORTS_DEF
    end
    
    subgraph "Installation"
        INSTALL_HEADER["CMAKE_INSTALL_INCLUDEDIR<br/>ikcp.h"]
        INSTALL_LIB["CMAKE_INSTALL_LIBDIR<br/>libkcp.a / libkcp.so"]
        INSTALL_CMAKE["CMAKE_INSTALL_LIBDIR/cmake/kcp<br/>kcp-config.cmake"]
        
        IKCP_H --> INSTALL_HEADER
        STATIC --> INSTALL_LIB
        SHARED --> INSTALL_LIB
        LIB_BUILD --> INSTALL_CMAKE
    end
    
    subgraph "Consumer Integration"
        FIND_PKG["find_package(kcp)"]
        LINK_LIB["target_link_libraries(kcp::kcp)"]
        
        INSTALL_CMAKE --> FIND_PKG
        FIND_PKG --> LINK_LIB
    end
    
    IKCP_C --> LIB_BUILD
    IKCP_H --> LIB_BUILD
    TEST_CPP --> TEST_BUILD
```

**Sources:** [CMakeLists.txt:1-63]()

## Exported API Surface

The KCP library exports a minimal, focused set of 17 public functions. On Windows shared library builds, these symbols are explicitly exported via a `.def` file to ensure proper DLL linkage.

### Public Function Exports

| Function Category | Function Name | Purpose |
|------------------|---------------|---------|
| **Lifecycle** | `ikcp_create` | Create KCP control block |
| | `ikcp_release` | Destroy KCP control block |
| **Data Transfer** | `ikcp_send` | Queue data for transmission |
| | `ikcp_recv` | Retrieve received data |
| | `ikcp_input` | Process incoming packet |
| **Protocol Driving** | `ikcp_update` | Update protocol state |
| | `ikcp_check` | Query next update time |
| | `ikcp_flush` | Force packet transmission |
| **Configuration** | `ikcp_setoutput` | Set output callback |
| | `ikcp_setmtu` | Configure MTU size |
| | `ikcp_wndsize` | Set send/receive windows |
| | `ikcp_nodelay` | Configure fast mode parameters |
| **Utility** | `ikcp_peeksize` | Query next message size |
| | `ikcp_waitsnd` | Query send queue length |
| | `ikcp_getconv` | Get conversation ID |
| | `ikcp_log` | Set logging callback |
| | `ikcp_allocator` | Set custom allocator |

**Windows DLL Export Configuration:**

The build system generates an explicit exports definition file for Windows shared library builds to control symbol visibility:

```
EXPORTS 
    ikcp_create
    ikcp_release
    ikcp_setoutput
    ikcp_recv
    ikcp_send
    ikcp_update
    ikcp_check
    ikcp_input
    ikcp_flush
    ikcp_peeksize
    ikcp_setmtu
    ikcp_wndsize
    ikcp_waitsnd
    ikcp_nodelay
    ikcp_log
    ikcp_allocator
    ikcp_getconv
```

**Sources:** [CMakeLists.txt:10-34]()

## CMake Build Options

The build system supports several configuration options that control library variant and testing:

| CMake Variable | Type | Default | Effect |
|---------------|------|---------|--------|
| `BUILD_SHARED_LIBS` | BOOL | OFF | Build shared library instead of static |
| `BUILD_TESTING` | BOOL | ON | Build test executable (`kcp_test`) |
| `CMAKE_INSTALL_PREFIX` | PATH | System-dependent | Installation root directory |
| `CMAKE_INSTALL_INCLUDEDIR` | PATH | `include` | Header installation path |
| `CMAKE_INSTALL_LIBDIR` | PATH | `lib` | Library installation path |
| `CMAKE_INSTALL_BINDIR` | PATH | `bin` | Binary installation path (DLLs on Windows) |

**Build Commands:**

```bash
# Configure build (static library)
cmake -B build -DBUILD_SHARED_LIBS=OFF

# Configure build (shared library)
cmake -B build -DBUILD_SHARED_LIBS=ON

# Build
cmake --build build

# Install
cmake --install build --prefix /usr/local

# Build and run tests
cmake -B build -DBUILD_TESTING=ON
cmake --build build
cd build && ctest
```

**Sources:** [CMakeLists.txt:1-63]()

## Installation and Package Discovery

The build system installs three key components that enable seamless downstream integration:

### Installation Components

```mermaid
graph TB
    subgraph "Installation Layout"
        PREFIX["CMAKE_INSTALL_PREFIX<br/>(e.g., /usr/local)"]
        
        INC_DIR["include/<br/>ikcp.h"]
        LIB_DIR["lib/<br/>libkcp.a or libkcp.so"]
        CMAKE_DIR["lib/cmake/kcp/<br/>kcp-config.cmake"]
        BIN_DIR["bin/<br/>kcp.dll (Windows only)"]
        
        PREFIX --> INC_DIR
        PREFIX --> LIB_DIR
        PREFIX --> CMAKE_DIR
        PREFIX --> BIN_DIR
    end
    
    subgraph "CMake Package Config"
        CONFIG["kcp-config.cmake"]
        TARGET_EXPORT["kcp-targets<br/>(export configuration)"]
        NAMESPACE["kcp::kcp<br/>(imported target)"]
        
        CONFIG --> TARGET_EXPORT
        TARGET_EXPORT --> NAMESPACE
    end
    
    subgraph "Consumer CMakeLists.txt"
        FIND["find_package(kcp REQUIRED)"]
        TARGET["target_link_libraries(myapp PRIVATE kcp::kcp)"]
        
        FIND --> TARGET
    end
    
    CMAKE_DIR -.->|provides| CONFIG
    NAMESPACE -.->|used by| TARGET
```

**Installation Process:**

1. **Header Installation**: `ikcp.h` is installed to `${CMAKE_INSTALL_INCLUDEDIR}` (typically `include/`)
2. **Library Installation**: Library binary is installed to `${CMAKE_INSTALL_LIBDIR}` (typically `lib/`)
   - Static library: `libkcp.a` (Unix) or `kcp.lib` (Windows)
   - Shared library: `libkcp.so` (Linux), `libkcp.dylib` (macOS), or `kcp.dll` (Windows)
3. **CMake Config Installation**: Package configuration files are installed to `${CMAKE_INSTALL_LIBDIR}/cmake/kcp/`
   - `kcp-config.cmake` - Main configuration file
   - Contains exported target `kcp::kcp` with proper include directories and link dependencies

**Sources:** [CMakeLists.txt:39-53]()

## Continuous Integration

The project uses Travis CI to validate builds across multiple compilers, ensuring cross-platform compatibility and code quality. The CI configuration is defined in `.travis.yml`.

### CI Build Matrix

| Compiler | Version | Purpose |
|----------|---------|---------|
| GCC | Latest | Primary Linux build validation |
| Clang | Latest | Alternative compiler validation |

**CI Workflow:**
1. Push/PR triggers webhook to Travis CI
2. Travis spawns parallel jobs for GCC and Clang
3. Each job executes:
   - `cmake -B build`
   - `cmake --build build`
   - Test execution if configured
4. Build status reported back to GitHub

**Sources:** Diagram 3 (Development Workflow) from high-level architecture

## Testing Infrastructure

When `BUILD_TESTING` is enabled, the build system compiles the test harness:

- **Executable**: `kcp_test`
- **Source**: [test.cpp:1-end]()
- **Dependencies**: [test.h:1-end]() (network simulator)
- **Compiler**: C++ (enabled via `enable_language(CXX)`)
- **UTF-8 Support**: MSVC builds use `/utf-8` flag for proper encoding

The test harness implements an echo protocol with network simulation (packet loss, variable latency) to validate KCP's reliability mechanisms under realistic conditions. For detailed testing documentation, see [Testing Framework](#5).

**Sources:** [CMakeLists.txt:55-62]()

## Library Characteristics

KCP is designed as a pure algorithm library with specific characteristics:

| Characteristic | Implementation Detail |
|---------------|----------------------|
| **No System Calls** | All I/O through user-provided callbacks |
| **No Threading** | Single-threaded, deterministic execution |
| **No Dynamic Allocation** | Optional custom allocator via `ikcp_allocator` |
| **Platform Independent** | Pure C89, no platform-specific code |
| **Zero External Dependencies** | Self-contained implementation |
| **Header-only Option** | Not provided; requires linking library |

**Memory Management:**
- Default: Uses standard `malloc`/`free`
- Custom: Application can provide allocator via `ikcp_allocator`
- Control block size: ~4KB (IKCPCB structure)
- Segment size: 24 bytes + data payload

**Thread Safety:**
- KCP is NOT thread-safe
- Each `ikcpcb` instance should be accessed from single thread
- Multiple instances can be used concurrently in different threads

**Sources:** Diagram 2 (KCP Protocol Architecture Layers) from high-level architecture

## Integration Requirements

To integrate KCP into an application, the following components are required:

### Required Components

```mermaid
graph TB
    subgraph "Application Layer"
        APP["Application Code"]
        OUTPUT_CB["output callback<br/>int (*output)(const char*, int, ikcpcb*, void*)"]
        UPDATE_TIMER["Periodic Timer<br/>(calls ikcp_update)"]
        RECV_HANDLER["Packet Reception Handler<br/>(calls ikcp_input)"]
    end
    
    subgraph "KCP Library"
        IKCP_CREATE["ikcp_create(conv, user)"]
        IKCP_SETOUTPUT["ikcp_setoutput(kcp, output_cb)"]
        IKCP_UPDATE["ikcp_update(current_ms)"]
        IKCP_INPUT["ikcp_input(kcp, data, size)"]
        IKCP_SEND["ikcp_send(kcp, buffer, len)"]
        IKCP_RECV["ikcp_recv(kcp, buffer, len)"]
    end
    
    subgraph "Transport Layer"
        UDP["UDP Socket<br/>(or custom transport)"]
        NETWORK["Network"]
    end
    
    APP --> IKCP_CREATE
    APP --> IKCP_SETOUTPUT
    OUTPUT_CB --> IKCP_SETOUTPUT
    
    UPDATE_TIMER --> IKCP_UPDATE
    IKCP_UPDATE -.->|may trigger| OUTPUT_CB
    OUTPUT_CB --> UDP
    UDP --> NETWORK
    
    NETWORK --> UDP
    UDP --> RECV_HANDLER
    RECV_HANDLER --> IKCP_INPUT
    IKCP_INPUT -.->|may trigger ACKs| OUTPUT_CB
    
    APP --> IKCP_SEND
    APP --> IKCP_RECV
```

**Minimal Integration Checklist:**
1. ✅ Implement `output` callback for packet transmission
2. ✅ Set up periodic timer to call `ikcp_update` every 10-100ms
3. ✅ Call `ikcp_input` when packets arrive from transport
4. ✅ Use `ikcp_send`/`ikcp_recv` for data transfer
5. ✅ Configure via `ikcp_nodelay`, `ikcp_wndsize`, `ikcp_setmtu` as needed
6. ✅ Call `ikcp_release` on shutdown

**Sources:** Diagram 2 and Diagram 5 from high-level architecture, API documentation

## License Terms

KCP is distributed under the MIT License, which permits:

- ✅ Commercial use
- ✅ Modification
- ✅ Distribution
- ✅ Private use
- ✅ Sublicensing

**Requirements:**
- Include copyright notice and license text in distributions
- Provide "as-is" without warranty

**Copyright:** Lin Wei (skywind3000@gmail.com), 2017

Full license text: [LICENSE:1-21]()

**Sources:** [LICENSE:1-21]()

---

