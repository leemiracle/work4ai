<!-- source: DeepWiki mcp.deepwiki.com · repo apple/foundationdb · page 11 Installation and Deployment · fetched 2026-11-19 -->

# Installation and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/windows-boost-test.yml](.github/workflows/windows-boost-test.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [bindings/CMakeLists.txt](bindings/CMakeLists.txt)
- [bindings/c/test/unit/third_party/CMakeLists.txt](bindings/c/test/unit/third_party/CMakeLists.txt)
- [cmake/AddFdbTest.cmake](cmake/AddFdbTest.cmake)
- [cmake/CompileBoost.cmake](cmake/CompileBoost.cmake)
- [cmake/CompileRocksDB.cmake](cmake/CompileRocksDB.cmake)
- [cmake/CompileZstd.cmake](cmake/CompileZstd.cmake)
- [cmake/ConfigureCompiler.cmake](cmake/ConfigureCompiler.cmake)
- [cmake/FDBComponents.cmake](cmake/FDBComponents.cmake)
- [cmake/FindRocksDB.cmake](cmake/FindRocksDB.cmake)
- [cmake/GetFmt.cmake](cmake/GetFmt.cmake)
- [cmake/Jemalloc.cmake](cmake/Jemalloc.cmake)
- [cmake/user-config.jam.cmake](cmake/user-config.jam.cmake)
- [contrib/boost_zstd/zstd.cpp](contrib/boost_zstd/zstd.cpp)
- [documentation/sphinx/source/downloads.rst](documentation/sphinx/source/downloads.rst)
- [documentation/sphinx/source/guide-common.rst.inc](documentation/sphinx/source/guide-common.rst.inc)
- [documentation/sphinx/source/release-notes/release-notes-620.rst](documentation/sphinx/source/release-notes/release-notes-620.rst)
- [documentation/sphinx/source/release-notes/release-notes-630.rst](documentation/sphinx/source/release-notes/release-notes-630.rst)
- [documentation/sphinx/source/release-notes/release-notes-700.rst](documentation/sphinx/source/release-notes/release-notes-700.rst)
- [fdbclient/CMakeLists.txt](fdbclient/CMakeLists.txt)
- [fdbrpc/CMakeLists.txt](fdbrpc/CMakeLists.txt)
- [fdbserver/CMakeLists.txt](fdbserver/CMakeLists.txt)
- [fdbserver/logrouter/CMakeLists.txt](fdbserver/logrouter/CMakeLists.txt)
- [fdbserver/tester/CMakeLists.txt](fdbserver/tester/CMakeLists.txt)
- [flow/CMakeLists.txt](flow/CMakeLists.txt)
- [flow/CompressionUtils.cpp](flow/CompressionUtils.cpp)
- [flow/config.h.cmake](flow/config.h.cmake)
- [packaging/deb/builddebs.sh](packaging/deb/builddebs.sh)
- [packaging/deb/foundationdb-init](packaging/deb/foundationdb-init)
- [packaging/msi/FDBInstaller.wxs](packaging/msi/FDBInstaller.wxs)
- [packaging/rpm/buildrpms.sh](packaging/rpm/buildrpms.sh)
- [packaging/rpm/foundationdb-init](packaging/rpm/foundationdb-init)
- [packaging/rpm/foundationdb.spec.in](packaging/rpm/foundationdb.spec.in)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)

</details>



This document covers the installation and deployment mechanisms for FoundationDB, including the build system architecture, packaging formats, service deployment, and platform-specific considerations. It focuses on the technical implementation of how FoundationDB is built, packaged, and deployed across different platforms.

For information about cluster management and configuration after deployment, see [Cluster Management](#3). For details about the command-line interface used during deployment, see [Command Line Interface](#8).

## Build System Architecture

FoundationDB uses a CMake-based build system that supports cross-platform compilation and various build configurations. The build system is designed to handle complex dependencies, multiple target platforms, and different deployment scenarios.

### Core Build Configuration

The main build configuration is defined in [CMakeLists.txt:1-278](), which establishes the project structure and component dependencies. The build system supports multiple configurations through compiler-specific settings in [cmake/ConfigureCompiler.cmake:1-157]().

Key build features include:
- **C++20 standard** requirement with platform-specific compiler flags [cmake/ConfigureCompiler.cmake:102-104]().
- **Sanitizer support**: AddressSanitizer (ASAN), ThreadSanitizer (TSAN), MemorySanitizer (MSAN), and UndefinedBehaviorSanitizer (UBSAN) [cmake/ConfigureCompiler.cmake:8-12]().
- **Cross-compilation support** including Swift interoperability [CMakeLists.txt:32-34]().
- **LTO (Link Time Optimization)** and platform-specific optimizations.

```mermaid
graph TB
    subgraph "Build System Core"
        CMakeMain["CMakeLists.txt<br/>Main Build Config"]
        CompilerConfig["ConfigureCompiler.cmake<br/>Compiler Settings"]
        FDBComp["FDBComponents.cmake<br/>Dependency Logic"]
    end
    
    subgraph "Dependency Management"
        BoostBuild["CompileBoost.cmake<br/>Boost Library Build"]
        ExternalDeps["External Dependencies<br/>RocksDB, Jemalloc, Zstd"]
        ActorCompiler["Actor Compiler<br/>C# or Python Implementation"]
    end
    
    subgraph "Target Generation"
        ServerBinaries["fdbserver, fdbcli<br/>Core Binaries"]
        ClientLibs["fdb_c.lib/so<br/>Client Libraries"]
        LanguageBindings["Python, Java, Go, Swift<br/>Language Bindings"]
        TestSuite["ctest Integration<br/>Simulation Tests"]
    end
    
    CMakeMain --> CompilerConfig
    CMakeMain --> FDBComp
    FDBComp --> BoostBuild
    FDBComp --> ExternalDeps
    
    BoostBuild --> ServerBinaries
    ExternalDeps --> ClientLibs
    ServerBinaries --> LanguageBindings
    ServerBinaries --> TestSuite
```

**Sources:** [CMakeLists.txt:1-278](), [cmake/ConfigureCompiler.cmake:1-157](), [cmake/FDBComponents.cmake:1-200]()

### Dependency Management

The build system manages several critical dependencies, often downloading or compiling them from source to ensure deterministic environments:

| Dependency | Configuration | Purpose |
|------------|--------------|---------|
| **Boost** | [cmake/CompileBoost.cmake]() | Core libraries for context, filesystem, and iostreams. |
| **RocksDB** | [cmake/CompileRocksDB.cmake]() | Integrated as a high-performance storage engine option [fdbserver/CMakeLists.txt:20-26](). |
| **jemalloc** | [cmake/FDBComponents.cmake:7-13]() | Production memory allocator, enabled by default on Linux [cmake/ConfigureCompiler.cmake:44-50](). |
| **Swift** | [fdbserver/CMakeLists.txt:53-163]() | Swift-to-CXX interop for modern server-side logic. |

For details on the compilation pipeline and actor transformation, see [Build System](#11.1).

**Sources:** [fdbserver/CMakeLists.txt:20-163](), [cmake/FDBComponents.cmake:1-200](), [cmake/ConfigureCompiler.cmake:44-50]()

## Platform Support and Package Formats

FoundationDB supports multiple platforms with platform-specific packaging. The `foundationdb-clients` package contains the CLI and C API, while `foundationdb-server` contains the actual database daemon.

### Platform Matrix

| Platform | Format | Details |
|----------|--------|---------|
| **macOS** | `.pkg` | Supported on 10.7+ (x86_64 and arm64) [documentation/sphinx/source/downloads.rst:10-16](). |
| **Ubuntu** | `.deb` | Supported on 64-bit Ubuntu 12.04+ [documentation/sphinx/source/downloads.rst:18-24](). |
| **RHEL/CentOS** | `.rpm` | Supported on 64-bit EL7+ [documentation/sphinx/source/downloads.rst:27-33](). |
| **Windows** | `.msi` | Supported on 64-bit Windows XP and later [documentation/sphinx/source/downloads.rst:35-40](). |

**Sources:** [documentation/sphinx/source/downloads.rst:1-70](), [packaging/msi/FDBInstaller.wxs:1-134]()

### Windows MSI Package Structure

The Windows installer is defined in [packaging/msi/FDBInstaller.wxs:1-134]() and manages the installation of the `fdbserver.exe`, `fdbcli.exe`, and `backup_agent.exe` binaries [packaging/msi/FDBInstaller.wxs:126-134]().

**Configuration Management:**
- Default cluster file: `fdb.cluster` [packaging/msi/FDBInstaller.wxs:16]().
- Default config file: `foundationdb.conf` [packaging/msi/FDBInstaller.wxs:17]().
- Environment Variables: Sets `FOUNDATIONDB_INSTALL_PATH` [packaging/msi/FDBInstaller.wxs:100]().

For detailed installation steps and platform-specific service setup (like `fdbmonitor`), see [Installation Process](#11.2).

**Sources:** [packaging/msi/FDBInstaller.wxs:1-134]()

## Deployment and Containerization

Modern FoundationDB deployments frequently utilize containers and Kubernetes. The project provides specialized monitoring tools to manage the lifecycle of FDB processes within these environments.

### Container Architecture

```mermaid
graph TB
    subgraph "Kubernetes Pod"
        FDBKubeMon["fdbkubernetesmonitor<br/>(Go Binary)"]
        FDBServer["fdbserver<br/>(Main Process)"]
        ConfigMap["ConfigMap<br/>(foundationdb.conf)"]
    end

    subgraph "Host / Cluster"
        KubeAPI["Kubernetes API"]
        Storage["Persistent Volume"]
    end

    FDBKubeMon -- "Reads" --> ConfigMap
    FDBKubeMon -- "Spawns/Monitors" --> FDBServer
    FDBServer -- "Writes" --> Storage
    FDBKubeMon -- "Reports Status" --> KubeAPI
```

**Sources:** [fdbserver/CMakeLists.txt:46-51](), [README.md:55-82]()

The official Docker image for building and running FoundationDB is `foundationdb/build`, which includes the necessary toolchains like `clang`, `ninja`, and `mono` [README.md:55-66]().

For details on Kubernetes-specific monitoring and container entrypoints, see [Container and Kubernetes Deployment](#11.3).

## Testing and Release Management

FoundationDB releases are extensively validated through a deterministic simulation framework before being marked as stable.

### Release Validation
- **Simulation Tests**: Enabled via `ENABLE_SIMULATION_TESTS` in CMake [tests/CMakeLists.txt:5]().
- **Restart Tests**: Exercise upgrade paths from older stable releases (e.g., 7.1.69) to the current build [tests/CMakeLists.txt:14-20]().
- **Buggify**: A fault-injection mechanism enabled during testing to simulate rare race conditions and hardware failures [tests/CMakeLists.txt:4](), [cmake/AddFdbTest.cmake:121-123]().

**Sources:** [tests/CMakeLists.txt:1-140](), [cmake/AddFdbTest.cmake:1-165]()

---

