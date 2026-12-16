<!-- source: DeepWiki mcp.deepwiki.com · repo ValveSoftware/GameNetworkingSockets · page 8 Building and Integration · fetched 2026-11-12 -->

# Building and Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- BUILDING.md
- BUILDING_WINDOWS_MANUAL.md
- CMakeLists.txt
- CMakePresets.json
- cmake/apple/build-apple-deps.sh
- cmake/apple/make-xcframework.sh
- cmake/apple/run-ios-smoke-test.sh
- cmake/tryCompileTestBCrypt.cpp
- examples/vcpkg_example_chat/CMakeLists.txt
- src/CMakeLists.txt
- tests/CMakeLists.txt
- tests/ios_smoke_test.cpp
- vcpkg.json
- vcpkg_ports/gamenetworkingsockets/portfile.cmake
- vcpkg_ports/gamenetworkingsockets/vcpkg.json

</details>



This document provides comprehensive instructions for building the GameNetworkingSockets library and integrating it into your applications. It covers build system configuration, dependencies, platform support, and integration methods.

## Build System Overview

GameNetworkingSockets uses CMake as its build system, supporting a variety of platforms including Windows, Linux, macOS, iOS, and others [CMakeLists.txt:25-47](). The library can be built as either a static or shared library [CMakeLists.txt:64-77]().

```mermaid
flowchart TD
    subgraph "Build Process"
        CMake["CMake Generation"] --> BuildSystem["Native Build System (Ninja/Make/MSVC)"]
        BuildSystem --> Outputs["Output Artifacts (.a / .so / .lib / .dylib / .framework)"]
    end

    subgraph "Configuration Options"
        BuildType["Build Type\n(Debug/Release)"]
        LibType["Library Type\n(BUILD_STATIC_LIB/BUILD_SHARED_LIB)"]
        CryptoBackend["USE_CRYPTO\n(OpenSSL/libsodium/BCrypt)"]
        P2PSupport["ENABLE_ICE / USE_STEAMWEBRTC"]
        Components["BUILD_EXAMPLES / BUILD_TESTS / BUILD_TOOLS"]
    end

    subgraph "Dependencies"
        Required["Required\n- Protobuf\n- Threads"]
        Optional["Optional\n- OpenSSL\n- libsodium\n- WebRTC"]
    end

    Configuration["CMake Configuration"] --> CMake
    BuildType --> Configuration
    LibType --> Configuration
    CryptoBackend --> Configuration
    P2PSupport --> Configuration
    Components --> Configuration
    Required --> BuildSystem
    Optional --> BuildSystem
```

Sources: [CMakeLists.txt:25-106](), [src/CMakeLists.txt:1-128]()

## Core Dependencies

GameNetworkingSockets requires certain dependencies to build, with some additional optional components depending on your configuration.

### Required Dependencies
- **CMake**: Version 3.15 or later [BUILDING.md:6]().
- **C++ Compiler**: Must be C++17-compliant (GCC 7.3+, Clang 3.3+, or VS 2017+) due to Protobuf 22+ requirements [BUILDING.md:8-14]().
- **Protobuf**: Google Protobuf 2.6.1+ is required for message serialization [BUILDING.md:21](). The `protoc` compiler and `libprotobuf` runtime versions must match [src/CMakeLists.txt:51-84]().

### Crypto Backend Options
One of the following crypto implementations is required via the `USE_CRYPTO` option [CMakeLists.txt:92-94]():

| Backend | Platform Support | Notes |
|---------|------------------|-------|
| `OpenSSL` | All platforms | Default. Requires version 1.1.1+ [BUILDING.md:16](). |
| `libsodium` | x86/x86_64 | Alternative option; AES implementation is CPU-specific [CMakeLists.txt:171-174](). |
| `BCrypt` | Windows only | Native Windows API; primary for Xbox requirements [BUILDING.md:18-20](). |

Sources: [BUILDING.md:4-27](), [CMakeLists.txt:92-102](), [src/CMakeLists.txt:136-170]()

## Build Configuration Options

For a detailed explanation of all build flags, including ICE/WebRTC enablement, LTO, and sanitizer support, see **[Build Options and Dependencies](#8.1)**.

| Option | Default | Description |
|--------|---------|-------------|
| `BUILD_STATIC_LIB` | ON | Build the static link version of the client library [CMakeLists.txt:64](). |
| `BUILD_SHARED_LIB` | ON/OFF | Build the shared library (Default OFF on embedded Apple) [CMakeLists.txt:72-77](). |
| `ENABLE_ICE` | ON | Enable NAT-punched P2P support [CMakeLists.txt:85](). |
| `USE_STEAMWEBRTC` | OFF | Use Google's WebRTC for ICE support [CMakeLists.txt:86](). |
| `LTO` | OFF | Enable Link-Time Optimization [CMakeLists.txt:84](). |

Sources: [CMakeLists.txt:64-88]()

## Building the Library

### Standard CMake Workflow
On most Unix-like systems (Linux/macOS):
```bash
mkdir build
cd build
cmake -G Ninja ..
ninja
```
Sources: [BUILDING.md:55-62]()

### Windows (vcpkg Manifest Mode)
It is recommended to use `vcpkg` for dependency management on Windows [BUILDING.md:80-82]().
```powershell
# From root folder
git clone https://github.com/microsoft/vcpkg
.\vcpkg\bootstrap-vcpkg.bat
cmake -S . -B build -G Ninja
cd build
ninja
```
Sources: [BUILDING.md:86-121]()

### Apple Platforms (macOS, iOS, tvOS)
For macOS, dependencies can be installed via Homebrew [BUILDING.md:124-138](). For iOS, the library supports cross-compilation and framework bundling [CMakeLists.txt:78-80]().
- **macOS Preset**: `cmake --preset macos` [BUILDING.md:162-167]().
- **iOS Smoke Test**: A script `cmake/apple/run-ios-smoke-test.sh` is provided to verify builds in the simulator [cmake/apple/run-ios-smoke-test.sh:1-9]().

## Integration Methods

### CMake Integration
The library exports targets that can be consumed by other CMake projects.
- `GameNetworkingSockets::shared`
- `GameNetworkingSockets::static`

For static linking, users must define `STEAMNETWORKINGSOCKETS_STATIC_LINK` [examples/vcpkg_example_chat/CMakeLists.txt:18-24]().

### C API and Language Bindings
The library provides a "flat" C API to facilitate FFI (Foreign Function Interface) for other languages. The primary entry point for this is `steamnetworkingsockets_flat.h`.

For details on implementing language bindings or using the flat C API, see **[C API and Language Bindings](#8.2)**.

```mermaid
flowchart LR
    subgraph "Native C++ Core"
        CppAPI["ISteamNetworkingSockets (ISteamNetworkingSockets.h)"]
    end
    
    subgraph "Flat C Wrapper"
        CFlat["steamnetworkingsockets_flat.cpp"]
        CHeader["steamnetworkingsockets_flat.h"]
    end
    
    subgraph "Integration"
        AppCpp["C++ Application"]
        AppFFI["Language Bindings (C#, Rust, Go)"]
    end
    
    CppAPI --> CFlat
    CFlat --> CHeader
    CppAPI -.-> AppCpp
    CHeader -.-> AppFFI
```

Sources: [src/src/CMakeLists.txt:116](), [examples/vcpkg_example_chat/CMakeLists.txt:10-24]()

## Testing the Build
The project includes a suite of tests that can be enabled with `-DBUILD_TESTS=ON` [CMakeLists.txt:82]().
- **Connection Tests**: `test_connection` [tests/CMakeLists.txt:10-18]().
- **Crypto Tests**: `test_crypto` [tests/CMakeLists.txt:20-28]().
- **P2P Tests**: `test_p2p` (requires Python for orchestration) [tests/CMakeLists.txt:34-59]().

Sources: [tests/CMakeLists.txt:1-59]()

---

