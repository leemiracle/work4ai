# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NEWS](NEWS)
- [README.md](README.md)
- [include/libimobiledevice/libimobiledevice.h](include/libimobiledevice/libimobiledevice.h)
- [src/idevice.c](src/idevice.c)
- [src/idevice.h](src/idevice.h)

</details>



**libimobiledevice** is a cross-platform software library that provides native protocols to communicate with iOS, iPadOS, watchOS, and tvOS devices without requiring jailbreak or proprietary Apple libraries [README.md:1-15](). It enables applications to access device services including file systems, backups, application management, system logs, and debugging capabilities [README.md:25-47]().

This page provides a high-level introduction to the library. For detailed technical information, refer to the child pages:
- [Architecture](#1.1) — Layered architecture of device, service, and client layers.
- [Build System](#1.2) — Autotools configuration, SSL backend selection, and compilation.
- [Installation and Dependencies](#1.3) — External libraries, version requirements, and installation procedures.

```mermaid
graph TB
    subgraph "Parent Overview Page"
        OVERVIEW["libimobiledevice Overview<br/>src/idevice.c:1-50"]
    end
    
    subgraph "Child Pages"
        ARCH["1.1 Architecture<br/>Device, Service, Client Layers"]
        BUILD["1.2 Build System<br/>Autotools, SSL Backends"]
        INSTALL["1.3 Installation & Dependencies<br/>libplist, libusbmuxd, libtatsu"]
    end
    
    OVERVIEW --> ARCH
    OVERVIEW --> BUILD
    OVERVIEW --> INSTALL
```

**Diagram: Overview Structure and Child Pages**

Sources: [src/idevice.c:1-50](), [README.md:1-47]()

## 1.1 Architecture

libimobiledevice employs a layered architecture separating low-level transport and device discovery from high-level service clients and command-line utilities. At the foundation, the device layer (`idevice.c`) manages connections via USB and network layers using `usbmuxd` [src/idevice.c:228-245](). Above the transport layer, the service layer manages raw sockets and property list (`plist`) framing, while the client layer implements specific iOS protocols such as AFC, MobileBackup2, and syslog relay. The central service broker, `lockdownd`, coordinates authentication, pairing records, and service startup.

For a comprehensive explanation of how these components interact across the device, service, and client layers, see [Architecture](#1.1).

Sources: [src/idevice.c:228-245](), [src/idevice.h:84-100]()

## 1.2 Build System

The library utilizes an Autotools-based build system (`configure.ac`, `Makefile.am`) to manage compilation across Linux, macOS, and Windows platforms. It supports conditional compilation flags and multiple SSL/TLS backends—specifically OpenSSL, GnuTLS, and MbedTLS—allowing developers to tailor dependencies to their target environment [README.md:21](). The build configuration also handles optional components such as Python bindings via Cython and bundled third-party cryptography implementations [NEWS:7-10]().

For detailed documentation on configuration options, conditional compilation, SSL library selection, and platform-specific builds, see [Build System](#1.2).

Sources: [configure.ac:1-291](), [README.md:21](), [NEWS:7-10]()

## 1.3 Installation and Dependencies

Building and running libimobiledevice requires several external core libraries, including `libusbmuxd`, `libplist`, `libimobiledevice-glue`, and `libtatsu` [README.md:54-75](). Additionally, recent versions embed third-party implementations for algorithms like Ed25519 and SRP6a to support modern wireless pairing and authentication features [NEWS:9-10](). Installation procedures involve standard Autotools commands (`./autogen.sh`, `make`, `make install`) alongside platform-specific package manager instructions [README.md:84-103]().

For complete details on external dependencies, version requirements, bundled third-party code, and installation workflows, see [Installation and Dependencies](#1.3).

Sources: [README.md:54-103](), [NEWS:9-10]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/libimobiledevice/libimobiledevice.h](include/libimobiledevice/libimobiledevice.h)
- [include/libimobiledevice/property_list_service.h](include/libimobiledevice/property_list_service.h)
- [include/libimobiledevice/service.h](include/libimobiledevice/service.h)
- [src/device_link_service.c](src/device_link_service.c)
- [src/device_link_service.h](src/device_link_service.h)
- [src/idevice.c](src/idevice.c)
- [src/idevice.h](src/idevice.h)
- [src/property_list_service.c](src/property_list_service.c)
- [src/property_list_service.h](src/property_list_service.h)
- [src/screenshotr.c](src/screenshotr.c)
- [src/service.c](src/service.c)
- [src/service.h](src/service.h)

</details>



This page describes the layered architecture of `libimobiledevice`, explaining how the core components interact to provide iOS device communication. For information about specific device services, see [Device Services](#3). For build configuration details, see [Build System](#1.2).

Sources: `[src/idevice.h:84-100]()`, `[src/lockdown.h:32-40]()`, `[include/libimobiledevice/libimobiledevice.h:63-67]()`

## Overview

`libimobiledevice` implements a five-layer architecture that separates concerns from low-level device connectivity to high-level service abstractions. At the heart of this architecture is the lockdown service (`lockdownd`), which acts as a gatekeeper for all device operations—handling pairing, authentication, SSL session establishment, and service brokering.

The architecture follows a strict dependency hierarchy where upper layers depend on lower layers but never vice versa. This design enables modular development, where new device services can be added without modifying core communication layers.

Sources: `[src/idevice.c:1-120]()`, `[src/service.c:59-120]()`, `[src/property_list_service.c:61-79]()`

## Architectural Layers

The system is organized into five primary layers, each with distinct responsibilities and mapped directly to concrete code entities.

### Diagram: Layered Architecture and Code Entity Mapping

```mermaid
graph TB
    subgraph "Layer1: UserInterface"
        CLI["CLI Tools<br/>tools/idevice*.c"]
        BINDINGS["Cython Bindings<br/>cython/"]
    end
    
    subgraph "Layer2: ServiceClients"
        LOCKDOWN["lockdownd_client_t<br/>src/lockdown.h"]
        AFC["afc_client_t<br/>src/afc.h"]
        BACKUP["mobilebackup2_client_t<br/>src/mobilebackup2.h"]
        DEBUG["debugserver_client_t<br/>src/debugserver.h"]
        SYSLOG["syslog_relay_client_t<br/>src/syslog_relay.h"]
    end
    
    subgraph "Layer3: ProtocolServices"
        PLIST_SVC["property_list_service_client_t<br/>src/property_list_service.h"]
        SERVICE["service_client_t<br/>src/service.h"]
    end
    
    subgraph "Layer4: CoreDeviceCommunication"
        IDEVICE["idevice_t<br/>src/idevice.h"]
        IDEVICE_CONN["idevice_connection_t<br/>src/idevice.h"]
        SSL_LAYER["ssl_data_t<br/>src/idevice.h"]
    end
    
    subgraph "Layer5: SystemIntegration"
        USERPREF["userpref API<br/>common/userpref.h"]
        USBMUXD["usbmuxd Integration<br/>libusbmuxd"]
    end
    
    CLI --> LOCKDOWN
    CLI --> AFC
    CLI --> BACKUP
    BINDINGS --> LOCKDOWN
    BINDINGS --> IDEVICE
    
    LOCKDOWN --> PLIST_SVC
    AFC --> SERVICE
    BACKUP --> PLIST_SVC
    DEBUG --> SERVICE
    SYSLOG --> SERVICE
    
    PLIST_SVC --> SERVICE
    SERVICE --> IDEVICE_CONN
    
    IDEVICE_CONN --> IDEVICE
    IDEVICE_CONN --> SSL_LAYER
    
    IDEVICE --> USBMUXD
    IDEVICE --> USERPREF
    SSL_LAYER --> USERPREF
    LOCKDOWN --> USERPREF
```
Sources: `[src/idevice.h:62-100]()`, `[src/service.h:28-30]()`, `[src/property_list_service.h:29-31]()`, `[src/device_link_service.h:40-44]()`

### Layer 1: User Interface
This layer consists of command-line utilities and language bindings that expose functionality to end users and developers.
- Command-line tools (`tools/idevice*.c`)
- Python bindings via Cython (`cython/`)

These components directly instantiate service clients and orchestrate multi-step operations.

Sources: `[include/libimobiledevice/libimobiledevice.h:63-67]()`

### Layer 2: Service Clients
Service clients provide typed, domain-specific APIs for iOS services. Each client corresponds to a specific service on the device, wrapping lower-level protocol clients.

**Critical Service: `lockdownd_client_t`**
The `lockdownd_client_t` structure handles:
- **Pairing**: Manages device trust establishment via `lockdownd_pair()` and `lockdownd_validate_pair()`
- **Service Brokering**: Starts other services via `lockdownd_start_service()` `[src/service.c:94]()`
- **Session Management**: Establishes SSL sessions via `lockdownd_start_session()`
- **Device Queries**: Retrieves device information through `lockdownd_get_value()`

Sources: `[src/lockdown.h:32-40]()`, `[src/service.c:83-120]()`

### Layer 3: Protocol Services
- `property_list_service_client_t`: Handles property list (plist) serialization and deserialization for services using structured data exchange (`[src/property_list_service.c:109-163]()`).
- `service_client_t`: Provides raw socket-based communication for services using binary protocols (`[src/service.c:135-180]()`).

Sources: `[src/property_list_service.c:61-79]()`, `[src/service.c:59-81]()`

### Layer 4: Core Device Communication
The foundation of all device interaction, handling discovery, connections, and encryption (`[src/idevice.h:62-100]()`).
- `idevice_new_with_options()`: Creates device handles with lookup options
- `idevice_connect()`: Establishes socket connections to device ports (`[src/idevice.c:519-598]`)
- `idevice_connection_enable_ssl()`: Enables SSL/TLS encryption across backends (OpenSSL, GnuTLS, MbedTLS)

Sources: `[src/idevice.h:62-100]()`, `[src/idevice.c:473-598]()`

### Layer 5: System Integration
This layer interfaces with platform-specific services and manages persistent state (`[src/idevice.c:228-240]()`).
- `common/userpref.c`: Manages pairing records, certificates, and system BUID storage
- `usbmuxd`: Multiplexes USB and network connections to multiple iOS services

Sources: `[common/userpref.h]()`, `[src/idevice.c:228-240]()`

## Service Discovery and Connection Flow

### Diagram: Connection and Service Initialization Sequence
```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant IDev as "idevice_t<br/>idevice.c"
    participant Lock as "lockdownd_client_t<br/>lockdown.c"
    participant Device as "iOS Device<br/>com.apple.mobile.lockdown"
    participant Svc as "Target Service<br/>service.c"
    
    App->>IDev: idevice_new_with_options(udid, options)
    Note over IDev: Queries usbmuxd<br/>Returns idevice_t
    IDev-->>App: device handle
    
    App->>Lock: lockdownd_client_new_with_handshake(device)
    Lock->>Device: Connect to port 0xf27e via idevice_connect()
    Lock->>Device: QueryType request
    Device-->>Lock: "com.apple.mobile.lockdown"
    
    Note over Lock,Device: Pairing & Validation
    Lock->>Device: ValidatePair / Pair
    Device-->>Lock: Pair record exchange
    
    Lock->>Device: StartSession(HostID, SystemBUID)
    Device-->>Lock: SessionID, EnableSessionSSL=true
    
    Note over Lock: Enable SSL/TLS via<br/>idevice_connection_enable_ssl()
    Lock-->>App: lockdown client ready
    
    App->>Lock: lockdownd_start_service("com.apple.afc")
    Lock->>Device: StartService request
    Device->>Svc: Spawn service on dynamic port
    Device-->>Lock: Service descriptor (port, ssl_enabled)
    Lock-->>App: Service connection info
    
    App->>Svc: service_client_new(device, service)
    App->>Svc: Direct service communication via service_send() / service_receive()
```
Sources: `[src/idevice.c:473-598]()`, `[src/service.c:59-180]()`, `[src/property_list_service.c:61-163]()`

## Pairing and Cryptographic Architecture

`libimobiledevice` supports traditional RSA pairing and wireless pairing (iOS 7+) using SRP6a, Ed25519, HKDF-SHA512, and ChaCha20-Poly1305 (`[src/lockdown-cu.c]()`). Multi-backend SSL/TLS is supported through OpenSSL, GnuTLS, or MbedTLS via `ssl_data_t` (`[src/idevice.h:62-81]()`).

Sources: `[src/idevice.h:62-81]()`, `[src/idevice.c:44-58]()`

## Error Handling Architecture

Errors are typed and mapped across layers, from low-level `idevice_error_t` (`[include/libimobiledevice/libimobiledevice.h:52-61]()`) through `service_error_t` (`[include/libimobiledevice/service.h:34-43]()`) and `property_list_service_error_t` (`[include/libimobiledevice/property_list_service.h:35-44]()`).

Sources: `[include/libimobiledevice/libimobiledevice.h:52-61]()`, `[include/libimobiledevice/service.h:34-43]()`, `[include/libimobiledevice/property_list_service.h:35-44]()`

## Thread Safety and Initialization

Library initialization is handled via constructor attributes (`INITIALIZER`) in `[src/idevice.c:184-210]()`, setting up SSL global states and threading callbacks where required.

Sources: `[src/idevice.c:184-210]()`

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [3rd_party/ed25519/Makefile.am](3rd_party/ed25519/Makefile.am)
- [Makefile.am](Makefile.am)
- [autogen.sh](autogen.sh)
- [configure.ac](configure.ac)
- [docs/Makefile.am](docs/Makefile.am)
- [git-version-gen](git-version-gen)
- [include/Makefile.am](include/Makefile.am)
- [m4/as-compiler-flag.m4](m4/as-compiler-flag.m4)
- [m4/ax_pthread.m4](m4/ax_pthread.m4)
- [m4/ax_python_devel.m4](m4/ax_python_devel.m4)
- [src/Makefile.am](src/Makefile.am)
- [tools/Makefile.am](tools/Makefile.am)

</details>



This document details the Autotools-based build system used by `libimobiledevice`, focusing on configuration, package dependencies, conditional compilation, SSL library selection, and cross-platform build considerations. For information about the overall library architecture, refer to [Architecture](#1.1). For external package installation guides, see [Installation and Dependencies](#1.3).

Sources: [configure.ac:1-123](), [Makefile.am:1-21]()

## Overview

The `libimobiledevice` project uses GNU Autotools (`autoconf`, `automake`, and `libtool`) to manage source compilation across Linux, macOS, and Windows operating systems. 

### Key Build System Files

| File | Purpose |
|------|---------|
| `configure.ac` | Autoconf template processed to create the `configure` script |
| `Makefile.am` | Automake templates used to generate `Makefile`s across directories |
| `autogen.sh` | Convenience wrapper script to bootstrap Autotools and invoke `configure` |
| `git-version-gen` | Helper script determining version strings from git tags or tarballs |
| `.github/workflows/build.yml` | GitHub Actions CI/CD workflows for multi-platform compilation |

Sources: [configure.ac:1-12](), [Makefile.am:1-8](), [autogen.sh:1-26](), [git-version-gen:1-20]()

### Build System Flow

```mermaid
flowchart TD
    subgraph "Bootstrap Phase"
        autogen["autogen.sh"] --> |"Invokes autotools"| configureSh["configure script"]
        configureac["configure.ac"] --> |"Processed by autoconf"| configureSh
        makefileam["Makefile.am"] --> |"Processed by automake"| configureSh
    end
    
    subgraph "Configuration Phase"
        configureSh --> |"Reads system specs"| configh["config.h"]
        configureSh --> |"Generates"| makefile["Makefile"]
    end
    
    subgraph "Build Phase"
        makefile --> |"make"| libtarget["src/libimobiledevice-1.0.la"]
        makefile --> |"make"| tooltarget["tools/* binaries"]
    end
    
    subgraph "Installation Phase"
        libtarget --> |"make install"| prefixpath["/usr/local/lib & headers"]
        tooltarget --> |"make install"| binpath["/usr/local/bin"]
    end
```

Sources: [configure.ac:1-123](), [autogen.sh:1-26](), [Makefile.am:1-4]()

## Dependencies and Package Versions

The configure script relies on `pkg-config` to verify minimum versions of required external shared libraries.

### Core Dependencies

| Package | Minimum Version Variable | Minimum Version | `configure.ac` Check |
|---------|-------------------------|----------------|---------------------|
| `libusbmuxd` | `LIBUSBMUXD_VERSION` | `2.0.2` | `PKG_CHECK_MODULES(libusbmuxd, ...)` [configure.ac:28]() |
| `libplist` | `LIBPLIST_VERSION` | `2.3.0` | `PKG_CHECK_MODULES(libplist, ...)` [configure.ac:29]() |
| `libimobiledevice-glue` | `LIMD_GLUE_VERSION` | `1.3.0` | `PKG_CHECK_MODULES(limd_glue, ...)` [configure.ac:30]() |
| `libtatsu` | `LIBTATSU_VERSION` | `1.0.3` | `PKG_CHECK_MODULES(libtatsu, ...)` [configure.ac:31]() |

Sources: [configure.ac:27-47]()

### Optional Dependencies

- **`libreadline`**: Used by `afcclient` for interactive command line parsing. Enabled by default unless `--without-readline` is passed [configure.ac:48-58]().
- **`Cython`**: Required for compiling Python bindings. Managed via `--without-cython` and checks for `libplist` Cython headers [configure.ac:129-172]().

Sources: [configure.ac:48-60](), [configure.ac:129-172]()

## Build System Components and Code Entities

The following diagram bridges the high-level build targets to their exact underlying Autotools configuration entities and source files.

```mermaid
graph LR
    subgraph "Configuration Entities"
        CA["configure.ac"]
        SA["src/Makefile.am"]
        TA["tools/Makefile.am"]
    end
    
    subgraph "Code Entities and Subsystems"
        LIB["libimobiledevice-1.0.la"]
        SRC["idevice.c / lockdown.c / afc.c"]
        BIN["bin_PROGRAMS (ideviceinfo, idevicepair, etc.)"]
        ED["3rd_party/ed25519/libed25519.la"]
        SRP["3rd_party/libsrp6a-sha512/libsrp6a-sha512.la"]
    end
    
    CA --> |"Defines version & flags"| LIB
    SA --> |"Lists SOURCES & LIBADD"| LIB
    SA --> |"Compiles core sources"| SRC
    SA --> |"Conditionally adds"| ED
    SA --> |"Conditionally adds"| SRP
    TA --> |"Declares bin_PROGRAMS"| BIN
```

Sources: [configure.ac:1-356](), [src/Makefile.am:1-70](), [tools/Makefile.am:1-144]()

### Library Target Definition (`src/Makefile.am`)

The core library is built as a libtool library (`libimobiledevice-1.0.la`) [src/Makefile.am:23](). 
- **Version Info**: Governed by `LIBIMOBILEDEVICE_SO_VERSION=7:0:1` [configure.ac:18](), mapping to current, revision, and age interface versions.
- **Internal Common**: Links against `common/libinternalcommon.la` [src/Makefile.am:24]().
- **Wireless Pairing**: When enabled, statically links bundled cryptographic libraries `libed25519.la` and `libsrp6a-sha512.la` from `3rd_party/` [src/Makefile.am:25-27]().

Sources: [configure.ac:12-20](), [src/Makefile.am:1-32]()

## SSL Library Selection

`libimobiledevice` requires an underlying cryptographic and TLS provider for secure sessions with iOS devices (`lockdownd`). The build system supports multiple backends:

```mermaid
flowchart TD
    start["SSL Selection Flag"] --> checkOpenSSL{"--with-openssl?"}
    checkOpenSSL --> |"Yes (Default)"| useOpenSSL["Configure OpenSSL Flags & Libs"]
    checkOpenSSL --> |"No"| checkGnuTLS{"--with-gnutls?"}
    checkGnuTLS --> |"Yes"| useGnuTLS["Configure GnuTLS Flags & Libs"]
    checkGnuTLS --> |"No"| checkMbedTLS{"--with-mbedtls?"}
    checkMbedTLS --> |"Yes"| useMbedTLS["Configure MbedTLS Flags & Libs"]
    checkMbedTLS --> |"No"| error["Error: No SSL library selected"]
```

Sources: [configure.ac:174-278]()

- **OpenSSL**: Selected by default (`default_openssl=yes`) [configure.ac:174](). Searches for `libcrypto` and `libssl`.
- **GnuTLS**: Enabled via `--with-gnutls` [configure.ac:184]().
- **MbedTLS**: Enabled via `--with-mbedtls` [configure.ac:176]().

Sources: [configure.ac:174-278]()

## Platform-Specific Build Adjustments

The configure script inspects the `host_os` variable to apply platform-specific compiler definitions and linker flags.

```mermaid
graph TD
    subgraph "Platform Detection Space"
        HOST["host_os check"] --> |"*mingw32* or *cygwin*"| WIN["Windows Code Branch"]
        HOST --> |"darwin*"| MAC["macOS Code Branch"]
        HOST --> |"Other (Linux/BSD)"| LIN["POSIX/Linux Code Branch"]
    end
    
    subgraph "Code Entity Adjustments"
        WIN --> |"Defines"| WDEF["WINVER 0x0501 & pass_all checks"]
        WIN --> |"Links"| WLIB["-lole32 -lws2_32 -lgdi32"]
        MAC --> |"Frameworks"| MWRK["-framework CoreFoundation -framework SystemConfiguration"]
        LIN --> |"Threading"| LTHR["AX_PTHREAD & pthread_once"]
    end
```

Sources: [configure.ac:105-123](), [src/Makefile.am:29-31](), [src/Makefile.am:64-67]()

- **Windows (MinGW / Cygwin)**:
  - Sets minimum Windows target version via `WINVER` [configure.ac:111]().
  - Avoids version suffixes on DLLs and forces static libgcc [src/Makefile.am:65]().
  - Links Win32 system libraries `-lole32 -lws2_32 -lgdi32` [src/Makefile.am:66]().
- **macOS (Darwin)**:
  - Automatically links required system frameworks `-framework CoreFoundation -framework SystemConfiguration` [src/Makefile.am:29-31]().
- **Linux / Other POSIX**:
  - Validates POSIX thread support using `AX_PTHREAD` and verifies `pthread_once` [configure.ac:120-121]().

Sources: [configure.ac:105-123](), [src/Makefile.am:28-67]()

## CI/CD Integration

Continuous integration is managed through GitHub Actions (`.github/workflows/build.yml`), which builds and packages artifacts across Ubuntu Linux, macOS, and Windows runners [.#github/workflows/build.yml:1-265]().

1. **Ubuntu Linux Build (`build-linux-ubuntu`)**: Fetches upstream dependency packages, runs `./autogen.sh`, compiles with `--enable-debug`, and packs binaries [.#github/workflows/build.yml:10-74]().
2. **macOS Build (`build-macOS`)**: Installs dependencies via Homebrew/MacPorts, downloads LibreSSL (`libressl`), and configures compiler flags for universal/multi-architecture builds [.#github/workflows/build.yml:75-178]().
3. **Windows Build (`build-windows`)**: Sets up an MSYS2 MinGW environment to cross-compile Windows DLLs and command-line utilities [.#github/workflows/build.yml:179-265]().

Sources: [.github/workflows/build.yml:1-264]()

---

# Page: Installation and Dependencies

# Installation and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3rd_party/Makefile.am](3rd_party/Makefile.am)
- [3rd_party/README.md](3rd_party/README.md)
- [3rd_party/ed25519/LICENSE](3rd_party/ed25519/LICENSE)
- [3rd_party/libsrp6a-sha512/Makefile.am](3rd_party/libsrp6a-sha512/Makefile.am)
- [3rd_party/libsrp6a-sha512/t_math.c](3rd_party/libsrp6a-sha512/t_math.c)
- [3rd_party/libsrp6a-sha512/t_sha.c](3rd_party/libsrp6a-sha512/t_sha.c)
- [3rd_party/libsrp6a-sha512/t_sha.h](3rd_party/libsrp6a-sha512/t_sha.h)
- [configure.ac](configure.ac)
- [src/Makefile.am](src/Makefile.am)
- [src/libimobiledevice-1.0.pc.in](src/libimobiledevice-1.0.pc.in)
- [tools/Makefile.am](tools/Makefile.am)

</details>



This page documents the external dependencies required to build and use libimobiledevice, their minimum version requirements, installation procedures across platforms, bundled third-party cryptography libraries, and available configuration options. For details on the build system configuration and compilation flags, see [Build System](#1.2).

---

## Core Dependencies

libimobiledevice requires four mandatory core libraries that provide low-level transport multiplexing, property list serialization, common utility functions, and ticket signing service communication. These must be present prior to building the library.

### Required Libraries and Version Constraints

The minimum version requirements are defined in `configure.ac` and enforced via `pkg-config` modules during the configure phase.

| Library | Minimum Version | Purpose / Role in Codebase | Configuration Check |
|---------|----------------|-----------------------------|---------------------|
| `libusbmuxd-2.0` | 2.0.2 | USB and network device multiplexing communication | [configure.ac:28,44]() |
| `libplist-2.0` | 2.3.0 | Property list serialization (`plist_t` handling) | [configure.ac:29,45]() |
| `libimobiledevice-glue-1.0` | 1.3.0 | Shared utility functions, sockets, and threading | [configure.ac:30,46]() |
| `libtatsu-1.0` | 1.0.3 | TSS (Ticket Signing Service) communication | [configure.ac:31,47]() |

```mermaid
graph TB
    subgraph "Code Entity Space: configure.ac & pkg-config"
        CFG["configure.ac<br/>LIBUSBMUXD_VERSION=2.0.2<br/>LIBPLIST_VERSION=2.3.0<br/>LIMD_GLUE_VERSION=1.3.0<br/>LIBTATSU_VERSION=1.0.3"]
        PKG["PKG_CHECK_MODULES macro"]
        PCIN["src/libimobiledevice-1.0.pc.in<br/>Requires / Requires.private"]
    end

    subgraph "External Libraries"
        MBOX["libusbmuxd-2.0"]
        PLIST["libplist-2.0"]
        GLUE["libimobiledevice-glue-1.0"]
        TATSU["libtatsu-1.0"]
    end

    CFG --> PKG
    PKG --> MBOX
    PKG --> PLIST
    PKG --> GLUE
    PKG --> TATSU
    MBOX --> PCIN
    PLIST --> PCIN
    GLUE --> PCIN
    TATSU --> PCIN
```

**Sources:** [configure.ac:27-47](), [src/libimobiledevice-1.0.pc.in:1-12]()

---

## SSL/TLS Backend Selection

libimobiledevice relies on an underlying cryptographic and SSL/TLS backend to establish secure communication sessions with iOS devices (such as lockdown SSL handshakes). The build system allows choosing exactly one backend.

### Supported SSL Backends

| Backend | Configuration Flag | Default | Required Packages / Headers |
|---------|-------------------|---------|-----------------------------|
| OpenSSL | `--with-openssl` / `--without-openssl` | Yes | `openssl >= 0.9.8` (or LibreSSL) |
| GnuTLS | `--with-gnutls` / `--without-gnutls` | No | `gnutls >= 2.2.0`, `libgcrypt` |
| MbedTLS | `--with-mbedtls` / `--without-mbedtls` | No | MbedTLS headers and libraries |

### SSL Resolution Logic

```mermaid
graph TB
    subgraph "Code Entity Space: SSL Configuration"
        START["configure script execution"]
        CHECK_MBED["ARG_WITH mbedtls<br/>use_mbedtls=yes/no"]
        CHECK_GNUTLS["ARG_WITH gnutls<br/>use_gnutls=yes/no"]
        CHECK_OPENSSL["ARG_WITH openssl<br/>default_openssl=yes"]
        
        DEF_OPENSSL["OpenSSL Selected<br/>AC_DEFINE(HAVE_OPENSSL)"]
        DEF_GNUTLS["GnuTLS Selected<br/>AC_DEFINE(HAVE_GNUTLS)<br/>AC_CHECK_LIB(gcrypt, gcry_control)"]
        DEF_MBED["MbedTLS Selected<br/>AC_DEFINE(HAVE_MBEDTLS)"]
        
        ERR["AC_MSG_ERROR: No SSL library configured"]
    end

    START --> CHECK_MBED
    CHECK_MBED -->|yes| DEF_MBED
    CHECK_MBED -->|no| CHECK_GNUTLS
    
    CHECK_GNUTLS -->|yes| DEF_GNUTLS
    CHECK_GNUTLS -->|no| CHECK_OPENSSL
    
    CHECK_OPENSSL -->|yes| DEF_OPENSSL
    CHECK_OPENSSL -->|no| ERR
```

**Sources:** [configure.ac:174-291]()

---

## Bundled Third-Party Code

To support wireless pairing features across diverse host environments without requiring external cryptographic extensions that might be missing or lack specific algorithms, libimobiledevice bundles two minimal third-party libraries under `3rd_party/`.

### Bundled Components

| Component | Source Path | Upstream Reference | Purpose in libimobiledevice |
|-----------|-------------|-------------------|-----------------------------|
| `ed25519` | `3rd_party/ed25519/` | github.com/orlp/ed25519 | Ed25519 public key cryptography for wireless pairing |
| `libsrp6a-sha512` | `3rd_party/libsrp6a-sha512/` | secure-remote-password/stanford-srp | Modified SRP6a key exchange protocol using SHA-512 |

These components are compiled as convenience libraries (`noinst_LTLIBRARIES`) and linked into `libimobiledevice-1.0.la` conditionally when wireless pairing is enabled.

```mermaid
graph LR
    subgraph "Code Entity Space: 3rd_party Build Integration"
        AM_TOP["3rd_party/Makefile.am<br/>HAVE_WIRELESS_PAIRING"]
        SUB_ED["ed25519/libed25519.la"]
        SUB_SRP["libsrp6a-sha512/libsrp6a-sha512.la"]
        SRC_AM["src/Makefile.am<br/>libimobiledevice_1_0_la_LIBADD"]
        MATH["3rd_party/libsrp6a-sha512/t_math.c<br/>BigInteger implementation"]
        SHA["3rd_party/libsrp6a-sha512/t_sha.h<br/>SHA1/SHA512 wrappers"]
    end

    AM_TOP --> SUB_ED
    AM_TOP --> SUB_SRP
    SUB_ED --> SRC_AM
    SUB_SRP --> SRC_AM
    SUB_SRP --> MATH
    SUB_SRP --> SHA
```

**Sources:** [3rd_party/README.md:1-36](), [3rd_party/Makefile.am:1-6](), [3rd_party/libsrp6a-sha512/Makefile.am:1-32](), [3rd_party/libsrp6a-sha512/t_math.c:35-100](), [3rd_party/libsrp6a-sha512/t_sha.h:1-147](), [src/Makefile.am:25-27]()

---

## Optional Dependencies and Features

The build system inspects the environment for additional optional development tools and features:

- **libplist Extended Features:** Checks for JSON support (`HAVE_PLIST_JSON`) via `plist_from_json` declaration and Unix date API (`HAVE_PLIST_UNIX_DATE`) via `plist_new_unix_date()` [configure.ac:88-103]().
- **Readline:** Checked via `PKG_CHECK_MODULES(readline)` to provide line editing in `afcclient` [configure.ac:48-59](), [tools/Makefile.am:140-143]().
- **Python Bindings:** Cython-based bindings require Cython >= 3.0.0, Python >= 3.0, and libplist Cython development modules [configure.ac:129-172]().

**Sources:** [configure.ac:48-172](), [tools/Makefile.am:140-143]()

---

## Installation Procedures

### Building from Source

To compile and install libimobiledevice from a Git checkout:

```bash
# 1. Bootstrap autotools environment
./autogen.sh

# 2. Configure the build package
./configure --prefix=/usr/local

# 3. Compile binaries and shared libraries
make

# 4. Install files
sudo make install
```

### Common Configuration Flags

- `./configure --without-openssl --with-gnutls` — Build using GnuTLS instead of OpenSSL.
- `./configure --disable-wireless-pairing` — Disable wireless pairing features, omitting `ed25519` and `libsrp6a-sha512` linking.
- `./configure --without-cython` — Skip generating Python bindings.

**Sources:** [autogen.sh:1-26](), [configure.ac:1-356]()

---

# Page: Core Library

# Core Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/libimobiledevice/libimobiledevice.h](include/libimobiledevice/libimobiledevice.h)
- [include/libimobiledevice/lockdown.h](include/libimobiledevice/lockdown.h)
- [src/idevice.c](src/idevice.c)
- [src/idevice.h](src/idevice.h)
- [src/lockdown.c](src/lockdown.c)
- [src/lockdown.h](src/lockdown.h)

</details>



## Purpose and Scope

The Core Library provides the foundational components for all device communication in `libimobiledevice`. It handles device discovery, connection establishment across USB and network transports, service brokerage via `lockdownd`, property list (plist) communication, and cryptographic pairing/preferences management. 

Because this is a parent overview page, it summarizes the core subsystems and their interrelationships. For in-depth technical documentation, please refer to the child pages:
- **Device Discovery and Connections:** [Device Connectivity](#2.1)
- **Service Brokerage and Authentication:** [Lockdown Service](#2.2)
- **Serialization and Messaging Layer:** [Property List Communication](#2.3)
- **Pairing Records and Cryptography:** [User Preferences and Pairing](#2.4)

---

## 2.1 Device Connectivity

The device connectivity layer manages physical discovery and session transports for iOS devices. It defines core opaque handles such as `idevice_t` (representing a device) and `idevice_connection_t` (representing an active connection socket), along with multi-backend SSL/TLS support (`OpenSSL`, `GnuTLS`, and `MbedTLS`).

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        A["DeviceDiscovery"]
        B["ConnectionManagement"]
        C["SecureTransport"]
    end

    subgraph "CodeEntitySpace"
        D["idevice_get_device_list_extended()"]
        E["idevice_new_with_options()"]
        F["idevice_connect()"]
        G["idevice_connection_enable_ssl()"]
    end

    A --> D
    A --> E
    B --> F
    C --> G

    style A fill:#ffffff
    style B fill:#ffffff
    style C fill:#ffffff
    style D fill:#ffffff
    style E fill:#ffffff
    style F fill:#ffffff
    style G fill:#ffffff
```

Title: Device Connectivity Architecture

The subsystem supports asynchronous event subscriptions (`idevice_events_subscribe`) and synchronous enumeration, bridging USB (`usbmuxd`) and network connection types (`enum idevice_connection_type`) [include/libimobiledevice/libimobiledevice.h:76-146](). 

For full details on device discovery, connection flags, socket descriptors, and multi-backend SSL implementations, see [Device Connectivity](#2.1).

Sources: `include/libimobiledevice/libimobiledevice.h:63-146()`, `src/idevice.c:200-405()`, `src/idevice.h:62-100()`

---

## 2.2 Lockdown Service

The `lockdownd` service acts as the central service broker for iOS devices. Running on port 62078, it manages the initial handshake, pairing validation, session activation, and dynamic service discovery (launching specialized daemons like AFC or debugserver on-demand).

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        H["ServiceBroker"]
        I["PairingHandshake"]
        J["SessionActivation"]
    end

    subgraph "CodeEntitySpace"
        K["lockdownd_client_new()"]
        L["lockdownd_client_new_with_handshake()"]
        M["lockdownd_start_service()"]
        N["lockdownd_pair()"]
    end

    H --> K
    H --> M
    I --> L
    I --> N

    style H fill:#ffffff
    style J fill:#ffffff
    style I fill:#ffffff
    style K fill:#ffffff
    style L fill:#ffffff
    style M fill:#ffffff
    style N fill:#ffffff
```

Title: Lockdown Service Client Operations

The `lockdownd_client_t` structure encapsulates property list communication over an active `idevice_t` handle [src/lockdown.h:32-40](). It handles error code mapping from native device responses (`lockdownd_error_t`) [include/libimobiledevice/lockdown.h:35-80]() and supports both legacy and wireless pairing protocols.

For details on pairing dialogs, escrow bags, session IDs, and service descriptors, see [Lockdown Service](#2.2).

Sources: `src/lockdown.c:55-145()`, `src/lockdown.h:32-40()`, `include/libimobiledevice/lockdown.h:35-103()`

---

## 2.3 Property List Communication

Higher-level communication across `libimobiledevice` relies heavily on structured property lists (`plist_t`). The property list service layer provides utility wrappers around raw socket clients to send and receive binary or XML plists seamlessly.

This subsystem provides raw service clients (`property_list_service_client_t`), device link service helpers, and formatting utilities used by all service daemons to transmit command dictionaries and parse responses.

For detailed documentation on serialization helpers, packet length framing, and debug logging functions, see [Property List Communication](#2.3).

Sources: `src/property_list_service.c:1-150()`, `src/property_list_service.h:1-50()`

---

## 2.4 User Preferences and Pairing

The `userpref` subsystem handles local persistence of pairing records, cryptographic keys, and X.509 certificates. Each paired host maintains a unique `HostID` and system-wide `SystemBUID` alongside generated root and host certificates.

Key responsibilities include:
- Storing pairing records in platform-specific configuration directories.
- Generating RSA/ECC certificates used during SSL handshakes.
- Managing modern wireless pairing mechanisms involving SRP-6a authentication, Ed25519 keys, and ChaCha20 encryption.

For storage paths, certificate generation workflows, and cryptographic routines, see [User Preferences and Pairing](#2.4).

Sources: `src/common/userpref.c:1-200()`, `src/common/userpref.h:1-60()`

---

# Page: Device Connectivity

# Device Connectivity

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/asprintf.h](include/asprintf.h)
- [include/endianness.h](include/endianness.h)
- [include/libimobiledevice/libimobiledevice.h](include/libimobiledevice/libimobiledevice.h)
- [include/libimobiledevice/reverse_proxy.h](include/libimobiledevice/reverse_proxy.h)
- [src/idevice.c](src/idevice.c)
- [src/idevice.h](src/idevice.h)
- [src/reverse_proxy.c](src/reverse_proxy.c)
- [src/reverse_proxy.h](src/reverse_proxy.h)

</details>



## Purpose and Scope

This page documents the foundational device connectivity layer of libimobiledevice. This layer provides the low-level mechanisms for discovering iOS devices, establishing connections to them (via USB or network), and managing secure communication channels with SSL/TLS encryption. The primary implementation resides in [src/idevice.c]() with the public API defined in [include/libimobiledevice/libimobiledevice.h]().

For information about the lockdown service that acts as the central service broker after establishing connectivity, see [Lockdown Service](#2.2). For information about pairing records and certificate management, see [User Preferences and Pairing](#2.4).

Sources: [src/idevice.c:1-3](), [include/libimobiledevice/libimobiledevice.h:1-3]()

## Core Data Structures

The device connectivity layer uses three primary opaque types that encapsulate device handles, connections, and SSL/TLS state:

### idevice_t - Device Handle

Represents a discovered iOS device. The internal structure is defined in [src/idevice.h:93-100]():

| Field | Type | Description |
|-------|------|-------------|
| `udid` | `char*` | Unique Device Identifier (40-character hex string) |
| `mux_id` | `uint32_t` | usbmuxd handle for this device |
| `conn_type` | `enum idevice_connection_type` | `CONNECTION_USBMUXD` or `CONNECTION_NETWORK` |
| `conn_data` | `void*` | Connection-specific data (e.g., network address) |
| `version` | `int` | Cached iOS version (format: `(major << 16) | (minor << 8) | patch`) |
| `device_class` | `int` | Device class constant (iPhone, iPad, iPod, Apple TV, Watch) |

Sources: [src/idevice.h:93-100](), [include/libimobiledevice/libimobiledevice.h:63-64]()

### idevice_connection_t - Connection Handle

Represents an active connection to a specific port on an iOS device. Defined in [src/idevice.h:84-91]():

| Field | Type | Description |
|-------|------|-------------|
| `device` | `idevice_t` | Pointer to the device this connection belongs to |
| `type` | `enum idevice_connection_type` | Connection type (USB or network) |
| `data` | `void*` | Socket file descriptor (stored as `void*`) |
| `ssl_data` | `ssl_data_t` | SSL/TLS session data (`NULL` if SSL not enabled) |
| `ssl_recv_timeout` | `unsigned int` | Timeout for SSL receive operations |
| `status` | `idevice_error_t` | Last error status |

Sources: [src/idevice.h:84-91](), [include/libimobiledevice/libimobiledevice.h:66-67]()

### ssl_data_t - SSL Session Data

Contains backend-specific SSL/TLS context. The structure varies by SSL backend, defined in [src/idevice.h:62-82]():

**OpenSSL Backend:**
- `session`: `SSL*` - OpenSSL session handle
- `ctx`: `SSL_CTX*` - OpenSSL context

**GnuTLS Backend:**
- `session`: `gnutls_session_t` - GnuTLS session
- `certificate`: `gnutls_certificate_credentials_t` - Certificate credentials
- `root_cert`, `host_cert`: X.509 certificates
- `root_privkey`, `host_privkey`: Private keys

**MbedTLS Backend:**
- `ctx`: `mbedtls_ssl_context` - SSL context
- `config`: `mbedtls_ssl_config` - SSL configuration
- `entropy`: `mbedtls_entropy_context` - Entropy source
- `ctr_drbg`: `mbedtls_ctr_drbg_context` - Random number generator
- `certificate`: `mbedtls_x509_crt` - X.509 certificate chain
- `root_privkey`: `mbedtls_pk_context` - Private key

Sources: [src/idevice.h:62-82]()

## Device Discovery

libimobiledevice provides both asynchronous (event-based) and synchronous methods for discovering iOS devices. All discovery mechanisms delegate to the `usbmuxd` service for actual device enumeration.

### Event-Based Discovery (Asynchronous)

Title: Event Subscription and Notification Flow
```mermaid
graph TB
    App["ApplicationCode"]
    Subscribe["idevice_events_subscribe"]
    Context["idevice_subscription_context_t"]
    UsbmuxSub["usbmuxd_events_subscribe"]
    UsbmuxCallback["usbmux_event_cb"]
    AppCallback["idevice_event_cb_t"]
    
    App --> Subscribe
    Subscribe --> Context
    Subscribe --> UsbmuxSub
    UsbmuxSub --> UsbmuxCallback
    UsbmuxCallback --> AppCallback
    
    UsbmuxCallback -.converts.-> Event["idevice_event_t"]
    Event --> AppCallback
```

**Event Subscription Process**

Applications register a callback function that gets invoked when devices are added, removed, or complete pairing. The implementation in [src/idevice.c:249-286]():

1. **`idevice_events_subscribe()`** [src/idevice.c:249-269]() - Creates a subscription context and registers with usbmuxd.
2. **`usbmux_event_cb()`** [src/idevice.c:228-247]() - Internal callback that converts usbmuxd events to libimobiledevice events.
3. **Application callback** - Receives `idevice_event_t` with event type, UDID, and connection type.

**Event Types** (from [include/libimobiledevice/libimobiledevice.h:92-96]()):
- `IDEVICE_DEVICE_ADD` - Device connected.
- `IDEVICE_DEVICE_REMOVE` - Device disconnected.
- `IDEVICE_DEVICE_PAIRED` - Device completed pairing.

Sources: [src/idevice.c:220-303](), [include/libimobiledevice/libimobiledevice.h:92-135]()

### Synchronous Device List Retrieval

Applications can retrieve a snapshot of currently connected devices:

Title: Synchronous Device List Query Architecture
```mermaid
graph LR
    App["Application"]
    GetList["idevice_get_device_list_extended"]
    UsbmuxdList["usbmuxd_get_device_list"]
    DevList["idevice_info_t"]
    
    App --> GetList
    GetList --> UsbmuxdList
    UsbmuxdList --> GetList
    GetList --> DevList
    DevList --> App
    
    DevList -.contains.-> DevInfo["UDIDAndConnectionType"]
```

**Two API Variants:**

| Function | Returns | Notes |
|----------|---------|-------|
| `idevice_get_device_list()` | `char**` (UDIDs only) | USB devices only; simpler but limited |
| `idevice_get_device_list_extended()` | `idevice_info_t*` | USB and network; includes connection metadata |

**Extended Device Info** [include/libimobiledevice/libimobiledevice.h:83-88]():
- `udid`: Device unique identifier.
- `conn_type`: `CONNECTION_USBMUXD` or `CONNECTION_NETWORK`.
- `conn_data`: For network devices, contains `struct sockaddr` (IPv4/IPv6 address).

Implementation in [src/idevice.c:305-373]() iterates through the usbmuxd device list and constructs the appropriate structures, handling both USB and network connection types.

Sources: [src/idevice.c:305-418](), [include/libimobiledevice/libimobiledevice.h:171-215]()

## Device Creation and Lifecycle

### Device Handle Creation

Title: Device Handle Creation Flow
```mermaid
graph TB
    App["Application"]
    Options["idevice_options"]
    UsbmuxdGet["usbmuxd_get_device"]
    MuxDev["usbmuxd_device_info_t"]
    FromMux["idevice_from_mux_device"]
    Device["idevice_t"]
    
    App --> Options
    Options --> UsbmuxdGet
    UsbmuxdGet --> MuxDev
    MuxDev --> FromMux
    FromMux --> Device
    Device --> App
    
    FromMux -.allocates.-> Struct["idevice_private"]
```

**Creation Flow** [src/idevice.c:473-500]():

1. **`idevice_new_with_options(device, udid, options)`** - Main entry point.
   - `options` parameter controls lookup behavior:
     - `IDEVICE_LOOKUP_USBMUX` - Search USB-connected devices.
     - `IDEVICE_LOOKUP_NETWORK` - Search network-connected devices.
     - `IDEVICE_LOOKUP_PREFER_NETWORK` - Prefer network if available via both.
   - If `options` is 0, defaults to USB-only lookup.
2. **`usbmuxd_get_device(udid, &muxdev, usbmux_options)`** - Query usbmuxd for device.
3. **`idevice_from_mux_device(&muxdev)`** [src/idevice.c:425-471]() - Converts to `idevice_t`.
   - Allocates `idevice_private` structure.
   - Copies UDID and mux handle.
   - For network devices, copies `sockaddr` structure to `conn_data`.
   - Supports IPv4 (`AF_INET`) and IPv6 (`AF_INET6`).

**Legacy API**: `idevice_new(device, udid)` [src/idevice.c:497-500]() calls `idevice_new_with_options()` with options=0 (USB-only).

Sources: [src/idevice.c:425-500](), [include/libimobiledevice/libimobiledevice.h:217-266]()

### Device Cleanup

**`idevice_free(device)`** [src/idevice.c:502-517]() releases all resources:
- Frees UDID string.
- Frees connection data (e.g., network address).
- Frees device structure.

Sources: [src/idevice.c:502-517](), [include/libimobiledevice/libimobiledevice.h:262-266]()

## Connection Management

After obtaining a device handle, applications establish connections to specific TCP ports on the device. The connection mechanism differs between USB and network devices but presents a unified interface.

### Connection Establishment

Title: Connection Establishment Sequence
```mermaid
sequenceDiagram
    participant App as Application
    participant Connect as idevice_connect
    participant UsbmuxConnect as usbmuxd_connect
    participant SocketConnect as socket_connect_addr
    participant ConnStruct as idevice_connection_private
    
    App->>Connect: idevice_connect(device, port, &connection)
    
    alt USB Connection (CONNECTION_USBMUXD)
        Connect->>UsbmuxConnect: usbmuxd_connect(mux_id, port)
        UsbmuxConnect-->>Connect: socket fd
    else Network Connection (CONNECTION_NETWORK)
        Connect->>SocketConnect: socket_connect_addr(sockaddr, port)
        SocketConnect-->>Connect: socket fd
    end
    
    Connect->>ConnStruct: Allocate and populate
    ConnStruct-->>App: connection handle
```

**USB Connection Path** [src/idevice.c:525-548]():
- Uses `usbmuxd_connect(device->mux_id, port)` to establish connection.
- usbmuxd multiplexes all USB device communication over a single USB connection.
- Returns error codes: `ECONNREFUSED` → `IDEVICE_E_CONNREFUSED`, `ENODEV` → `IDEVICE_E_NO_DEVICE`.

**Network Connection Path** [src/idevice.c:549-594]():
- Extracts `sockaddr` from `device->conn_data`.
- Uses `socket_connect_addr()` from libimobiledevice-glue to establish TCP connection.
- Supports IPv4 and IPv6.
- Debug logging includes IP address conversion via `socket_addr_to_string()`.

**Connection Structure Initialization**:
Both paths allocate `idevice_connection_private` and set:
- `type`: `CONNECTION_USBMUXD` or `CONNECTION_NETWORK`.
- `data`: Socket file descriptor (cast to `void*`).
- `device`: Pointer to owning device.
- `ssl_data`: Initially `NULL` (SSL enabled separately).
- `ssl_recv_timeout`: Set to `(unsigned int)-1` (no timeout).

Sources: [src/idevice.c:519-598](), [include/libimobiledevice/libimobiledevice.h:268-280]()

### Connection Teardown

**`idevice_disconnect(connection)`** [src/idevice.c:600-626]():
1. Disables SSL if enabled via `idevice_connection_disable_ssl()`.
2. Closes socket based on connection type:
   - USB: `usbmuxd_disconnect(fd)`.
   - Network: `socket_close(fd)`.
3. Frees connection structure.

Sources: [src/idevice.c:600-626](), [include/libimobiledevice/libimobiledevice.h:282-289]()

### Data Transmission

The connection layer provides blocking send/receive operations with optional timeouts:

#### Send Operations

Title: Send Operation Routing
```mermaid
graph TB
    AppSend["idevice_connection_send"]
    CheckSSL{SSL Enabled}
    SSLWrite["SSLWriteFunctions"]
    InternalSend["internal_connection_send"]
    UsbmuxSend["usbmuxd_send"]
    SocketSend["socket_send"]
    
    AppSend --> CheckSSL
    CheckSSL -->|Yes| SSLWrite
    CheckSSL -->|No| InternalSend
    InternalSend -->|USB| UsbmuxSend
    InternalSend -->|Network| SocketSend
```

**`idevice_connection_send(connection, data, len, sent_bytes)`** [src/idevice.c:663-723]():
- If SSL enabled: Uses SSL backend's write function, loops until all data sent.
- If SSL disabled: Calls `internal_connection_send()` which delegates to:
  - USB: `usbmuxd_send()` with retry on `EAGAIN`.
  - Network: `socket_send()`.
- Returns `IDEVICE_E_SUCCESS` if all bytes sent, `IDEVICE_E_NOT_ENOUGH_DATA` if partial.

Sources: [src/idevice.c:631-723](), [include/libimobiledevice/libimobiledevice.h:291-304]()

#### Receive Operations

**Two variants:**

| Function | Timeout Behavior |
|----------|------------------|
| `idevice_connection_receive()` | Predefined timeout (implementation-defined) |
| `idevice_connection_receive_timeout()` | Caller-specified timeout in milliseconds |

**`idevice_connection_receive_timeout(connection, data, len, recv_bytes, timeout)`** [src/idevice.c:778-844]():

- If SSL enabled:
  - Sets `connection->ssl_recv_timeout` for use by SSL read callback.
  - Calls backend SSL read function (`SSL_read()`, `gnutls_record_recv()`, or `mbedtls_ssl_read()`).
  - Loops until requested length received or error occurs.
  - Resets timeout to `(unsigned int)-1` before returning.
- If SSL disabled:
  - Calls `internal_connection_receive_timeout()` which delegates to:
    - USB: `usbmuxd_recv_timeout(fd, data, len, recv_bytes, timeout)`.
    - Network: `socket_receive_timeout(fd, data, len, 0, timeout)`.
  - Converts socket errors via `socket_recv_to_idevice_error()`:
    - `-EAGAIN` → `IDEVICE_E_NOT_ENOUGH_DATA`.
    - `-ETIMEDOUT` → `IDEVICE_E_TIMEOUT`.
    - Other → `IDEVICE_E_UNKNOWN_ERROR`.

Sources: [src/idevice.c:725-908](), [include/libimobiledevice/libimobiledevice.h:306-336]()

## SSL/TLS Support

The device connectivity layer supports transparent SSL/TLS encryption with runtime selection of cryptographic backend. SSL is typically enabled after the lockdown handshake establishes trust.

### Multi-Backend Architecture

Title: Multi-Backend SSL Initialization Architecture
```mermaid
graph TB
    App["idevice_connection_enable_ssl"]
    LoadPair["userpref_read_pair_record"]
    Backend{CompileTimeSSLBackend}
    OpenSSL["OpenSSL_Backend"]
    GnuTLS["GnuTLS_Backend"]
    MbedTLS["MbedTLS_Backend"]
    Handshake["SSLHandshake"]
    Ready["SSLEnabledConnection"]
    
    App --> LoadPair
    LoadPair --> Backend
    Backend -->|HAVE_OPENSSL| OpenSSL
    Backend -->|HAVE_GNUTLS| GnuTLS
    Backend -->|HAVE_MBEDTLS| MbedTLS
    OpenSSL --> Handshake
    GnuTLS --> Handshake
    MbedTLS --> Handshake
    Handshake --> Ready
```

**Backend Selection** [src/idevice.c:44-58]():
The backend is selected at compile time via `configure` script. Exactly one must be defined:
- `HAVE_OPENSSL` - OpenSSL/LibreSSL.
- `HAVE_GNUTLS` - GnuTLS.
- `HAVE_MBEDTLS` - Mbed TLS.

If none defined, compilation fails with `#error` directive.

Sources: [src/idevice.c:44-58]()

### SSL Initialization and Handshake

**`idevice_connection_enable_ssl(connection)`** [src/idevice.c:1204-1479]():

Title: SSL Handshake Sequence
```mermaid
sequenceDiagram
    participant App
    participant EnableSSL as idevice_connection_enable_ssl
    participant UserPref as userpref_read_pair_record
    participant Backend as SSLBackendInit
    participant Handshake as SSLHandshake
    
    App->>EnableSSL: Enable SSL
    EnableSSL->>UserPref: Load certificates and keys
    UserPref-->>EnableSSL: Root cert, host cert, private keys
    
    alt OpenSSL / GnuTLS / MbedTLS
        EnableSSL->>Backend: Initialize backend context and certificates
        EnableSSL->>Callbacks: Configure BIO / I/O transport callbacks
    end
    
    EnableSSL->>Handshake: Perform SSL handshake
    Handshake-->>EnableSSL: Session established
    EnableSSL-->>App: IDEVICE_E_SUCCESS
```

**Key Steps:**

1. **Load Pairing Certificates** [src/idevice.c:1210-1226]():
   - Calls `userpref_read_pair_record(device->udid, &pair_record)`.
   - Extracts root certificate and private key using `pair_record_import_crt_with_name()` and `pair_record_import_key_with_name()`.
2. **Backend-Specific Initialization**:
   - **OpenSSL** [src/idevice.c:1228-1296](): Creates SSL context with `SSL_CTX_new(TLS_method())`, sets security level to 0 [src/idevice.c:1241-1244](), loads certificates, creates custom BIO [src/idevice.c:1107-1118]().
   - **GnuTLS** [src/idevice.c:1298-1379](): Initializes session with `gnutls_init()`, imports certificates, sets certificate callback [src/idevice.c:1158-1184]().
   - **MbedTLS** [src/idevice.c:1381-1458](): Initializes entropy and DRBG, configures defaults, parses certificates, sets BIO callbacks.
3. **SSL Handshake**:
   - Performs handshake using backend-specific function.
   - On success, stores `ssl_data` in connection structure.
   - On failure, cleans up via `internal_ssl_cleanup()` [src/idevice.c:1030-1069]().

Sources: [src/idevice.c:1204-1479](), [include/libimobiledevice/libimobiledevice.h:338-347]()

### SSL I/O Callbacks

To integrate SSL with the connection layer's send/receive functions, custom I/O callbacks redirect SSL backend operations:

- **`internal_ssl_read(connection, buffer, length)`** [src/idevice.c:972-1008](): Reads encrypted data from socket.
- **`internal_ssl_write(connection, buffer, length)`** [src/idevice.c:1013-1025](): Writes encrypted data to socket.
- **OpenSSL BIO Callback** [src/idevice.c:1071-1105](): Intercepts BIO read/write operations and routes them to internal handlers.

Sources: [src/idevice.c:972-1118]()

### SSL Teardown

- **`idevice_connection_disable_ssl(connection)`** [src/idevice.c:1481-1501](): Sends SSL shutdown notification and cleans up backend resources.
- **`idevice_connection_disable_bypass_ssl(connection, sslBypass)`** [src/idevice.c:1503-1526](): Teardown that can skip shutdown notification if `sslBypass` is true.

Sources: [src/idevice.c:1481-1526](), [include/libimobiledevice/libimobiledevice.h:349-371]()

## iOS Version-Specific Behavior

The connectivity layer adapts its behavior based on the iOS version of the connected device:

- **Version Detection** [src/idevice.c:949-961](): `idevice_get_device_version(device)` returns cached version or queries via lockdown (format: `(major << 16) | (minor << 8) | patch`).
- **SSL/TLS Protocol Restrictions**:
  - iOS < 10.0.0: Restricted to TLS 1.0 only [src/idevice.c:1248-1269]().
  - iOS >= 10.0.0: Supports TLS 1.2 and higher.

Sources: [src/idevice.c:949-961](), [src/idevice.c:1248-1277]()

## Library Initialization

The library performs automatic initialization and cleanup using compiler-specific constructor/destructor attributes:

Title: Library Initialization and Cleanup Flow
```mermaid
graph LR
    ProgramStart["ProgramStart"]
    Constructor["internal_idevice_init"]
    SSLInit["SSLLibraryInit"]
    ProgramRun["ApplicationExecution"]
    Atexit["atexitHandler"]
    Destructor["internal_idevice_deinit"]
    ProgramEnd["ProgramEnd"]
    
    ProgramStart --> Constructor
    Constructor --> SSLInit
    SSLInit -.registers.-> Atexit
    Constructor --> ProgramRun
    ProgramRun --> ProgramEnd
    ProgramEnd --> Destructor
```

- **`internal_idevice_init()`** [src/idevice.c:184-210](): Marked with `INITIALIZER` macro [src/idevice.c:128-152](). Initializes SSL library and thread locking mechanisms, registers `internal_idevice_deinit()` with `atexit()`.
- **`internal_idevice_deinit()`** [src/idevice.c:154-182](): Cleans up SSL backend resources and thread locks upon exit.

Sources: [src/idevice.c:128-210]()

## Error Handling

All functions return `idevice_error_t` enum values defined in [include/libimobiledevice/libimobiledevice.h:52-61]():

| Error Code | Value | Description |
|------------|-------|-------------|
| `IDEVICE_E_SUCCESS` | 0 | Operation succeeded |
| `IDEVICE_E_INVALID_ARG` | -1 | Invalid function argument |
| `IDEVICE_E_UNKNOWN_ERROR` | -2 | Unspecified error |
| `IDEVICE_E_NO_DEVICE` | -3 | Device not found or disconnected |
| `IDEVICE_E_NOT_ENOUGH_DATA` | -4 | Partial data received/sent |
| `IDEVICE_E_CONNREFUSED` | -5 | Connection refused by device |
| `IDEVICE_E_SSL_ERROR` | -6 | SSL/TLS error occurred |
| `IDEVICE_E_TIMEOUT` | -7 | Operation timed out |

`idevice_strerror(err)` converts error codes to human-readable strings [include/libimobiledevice/libimobiledevice.h:420-426]().

Sources: [include/libimobiledevice/libimobiledevice.h:52-61](), [include/libimobiledevice/libimobiledevice.h:420-426]()

## Debug Support

Debug logging is controlled via `idevice_set_debug_level(level)` [src/idevice.c:420-423]():
- Level 0: No debug output.
- Level 1: Enables verbose logging via `debug_info()` macro.

Sources: [src/idevice.c:420-423](), [common/debug.c](), [common/debug.h]()

## Connection Type Summary

| Aspect | USB Connection | Network Connection |
|--------|----------------|-------------------|
| Enumeration | Via usbmuxd | Via usbmuxd (device announces itself) |
| Connection Setup | `usbmuxd_connect(mux_id, port)` | `socket_connect_addr(sockaddr, port)` |
| Connection Type | `CONNECTION_USBMUXD` | `CONNECTION_NETWORK` |
| `conn_data` | `NULL` | `struct sockaddr*` (IPv4/IPv6) |
| Send Operation | `usbmuxd_send()` | `socket_send()` |
| Receive Operation | `usbmuxd_recv_timeout()` | `socket_receive_timeout()` |
| Disconnect | `usbmuxd_disconnect()` | `socket_close()` |
| Multiplexing | Multiplexed through usbmuxd | Direct TCP connection per port |

Sources: [src/idevice.c:519-598]()

## Usage Example

```c
idevice_t device = NULL;
idevice_connection_t connection = NULL;

// Create device handle (prefer network if available)
idevice_error_t err = idevice_new_with_options(
    &device, 
    NULL,  // NULL = first available device
    IDEVICE_LOOKUP_USBMUX | IDEVICE_LOOKUP_NETWORK | IDEVICE_LOOKUP_PREFER_NETWORK
);

if (err != IDEVICE_E_SUCCESS) {
    return -1;
}

// Connect to lockdown port (62078)
err = idevice_connect(device, 62078, &connection);
if (err != IDEVICE_E_SUCCESS) {
    idevice_free(device);
    return -1;
}

// Enable SSL after lockdown handshake
err = idevice_connection_enable_ssl(connection);
if (err != IDEVICE_E_SUCCESS) {
    idevice_disconnect(connection);
    idevice_free(device);
    return -1;
}

// Cleanup
idevice_disconnect(connection);
idevice_free(device);
```

Sources: [src/idevice.c](), [include/libimobiledevice/libimobiledevice.h]()

---

# Page: Lockdown Service

# Lockdown Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/userpref.c](common/userpref.c)
- [common/userpref.h](common/userpref.h)
- [include/libimobiledevice/lockdown.h](include/libimobiledevice/lockdown.h)
- [src/lockdown-cu.c](src/lockdown-cu.c)
- [src/lockdown.c](src/lockdown.c)
- [src/lockdown.h](src/lockdown.h)

</details>



## Purpose and Scope

The Lockdown Service (`lockdownd_client`) is the central service broker for iOS device communication in `libimobiledevice`. It handles device pairing, authentication, session establishment, and acts as a gatekeeper that starts other device services. This document covers the lockdown client implementation, pairing protocols, session management, and service discovery mechanisms.

For information about device discovery and connection management, see [Device Connectivity](#2.1). For pairing record storage and cryptographic details, see [User Preferences and Pairing](#2.4). For property list communication protocols, see [Property List Communication](#2.3).

Sources: [src/lockdown.c:1-50](), [src/lockdown.h:23-44]()

## Overview

The lockdown service is the first service that must be contacted when communicating with an iOS device. It operates on a fixed port (`0xf27e`) and provides the following core functions:

- **Device Pairing**: Establishes trust between host and device through certificate exchange (`lockdownd_pair` / `lockdownd_do_pair`) [src/lockdown.c:898-1064]()
- **Session Management**: Creates authenticated sessions with optional SSL/TLS encryption (`lockdownd_start_session`) [src/lockdown.c:1158-1246]()
- **Service Brokering**: Starts other device services and provides their connection details (`lockdownd_start_service`) [src/lockdown.c:1320-1400]()
- **Device Information**: Queries device properties and configuration values (`lockdownd_get_value`) [src/lockdown.c:403-455]()
- **Activation/Deactivation**: Manages device activation state (`lockdownd_activate`) [src/lockdown.c:1412-1449]()

Every command-line tool and service client must establish a lockdown connection before accessing specialized services.

Sources: [src/lockdown.c:1-50](), [src/lockdown.h:23-44](), [src/lockdown.c:403-455](), [src/lockdown.c:898-1064](), [src/lockdown.c:1158-1246](), [src/lockdown.c:1320-1400](), [src/lockdown.c:1412-1449]()

## Client Structure and Lifecycle

### Client Structure

The `lockdownd_client_private` structure maintains the state of a lockdown connection, bridging high-level client operations to underlying property list communication routines:

Title: Lockdown Client Structure Code Entity Mapping

```mermaid
graph TB
    subgraph "Code Entity Space"
        CLIENT["struct lockdownd_client_private"]
        PARENT["property_list_service_client_t parent"]
        SSL["int ssl_enabled"]
        SESSION["char* session_id"]
        LABEL["char* label"]
        DEVICE["idevice_t device"]
        CU_KEY["unsigned char* cu_key"]
    end
    
    CLIENT --> PARENT
    CLIENT --> SSL
    CLIENT --> SESSION
    CLIENT --> LABEL
    CLIENT --> DEVICE
    CLIENT --> CU_KEY
    
    PARENT -.-> PLIST_SVC["property_list_service_client_private"]
    DEVICE -.-> IDEVICE["struct idevice_private"]
```

**Figure 1: Lockdown Client Structure Code Entity Mapping**

| Field | Type | Purpose |
|-------|------|---------|
| `parent` | `property_list_service_client_t` | Underlying plist communication channel [src/lockdown.h:33]() |
| `ssl_enabled` | `int` | Whether SSL/TLS is enabled for this connection [src/lockdown.h:34]() |
| `session_id` | `char*` | Active session identifier (NULL if no session) [src/lockdown.h:35]() |
| `label` | `char*` | Client label sent with requests [src/lockdown.h:36]() |
| `device` | `idevice_t` | Reference to the device connection [src/lockdown.h:37]() |
| `cu_key` | `unsigned char*` | Credential update key for wireless pairing [src/lockdown.h:38]() |
| `cu_key_len` | `unsigned int` | Length of cu_key data [src/lockdown.h:39]() |

Sources: [src/lockdown.h:32-40]()

### Client Lifecycle Functions

Title: Lockdown Client Lifecycle Sequence

```mermaid
sequenceDiagram
    participant App as Application
    participant Client as lockdownd_client_t
    participant PList as property_list_service
    participant Device as iOS Device
    
    App->>Client: lockdownd_client_new(device, &client, label)
    Client->>PList: property_list_service_client_new(port 0xf27e)
    PList->>Device: Connect to lockdownd
    Device-->>PList: Connected
    Client->>Device: QueryType request
    Device-->>Client: "com.apple.mobile.lockdown"
    Client->>Device: GetValue("ProductVersion")
    Client->>Device: GetValue("DeviceClass")
    Client-->>App: client ready
    
    Note over App,Device: Perform operations...
    
    App->>Client: lockdownd_client_free(client)
    Client->>Device: StopSession (if active)
    Client->>PList: property_list_service_disable_ssl()
    Client->>PList: property_list_service_client_free()
    Client-->>App: Freed
```

**Figure 2: Client Lifecycle Sequence**

Key lifecycle functions:

- **`lockdownd_client_new()`**: Defined in `src/lockdown.c:615-697](); creates a basic lockdown client, connects to port `0xf27e`, verifies the service type, and retrieves device version/class information.
- **`lockdownd_client_new_with_handshake()`**: Defined in `src/lockdown.c:699-790](); creates a client and performs a complete handshake including pairing validation and session establishment.
- **`lockdownd_client_free()`**: Defined in `src/lockdown.c:316-330](); stops any active session and frees client resources.
- **`lockdownd_client_set_label()`**: Defined in `src/lockdown.c:332-340](); sets the client label used in requests.

Sources: [src/lockdown.c:316-340](), [src/lockdown.c:615-790]()

## Pairing System

### Pairing Protocol

The pairing system establishes trust between a host computer and an iOS device through certificate exchange. The core function implementing pairing operations is `lockdownd_do_pair()` [src/lockdown.c:898-1064]().

Title: Pairing Operation Flow

```mermaid
graph TB
    subgraph "Pairing Operations"
        PAIR["lockdownd_pair"]
        VALIDATE["lockdownd_validate_pair"]
        UNPAIR["lockdownd_unpair"]
        DO_PAIR["lockdownd_do_pair"]
    end
    
    subgraph "Pair Record Management"
        GEN["pair_record_generate_keys_and_certs"]
        READ["userpref_read_pair_record"]
        SAVE["userpref_save_pair_record"]
    end
    
    subgraph "Device Communication"
        SEND["lockdownd_send"]
        RECV["lockdownd_receive"]
        CHECK["lockdown_check_result"]
    end
    
    PAIR --> DO_PAIR
    VALIDATE --> DO_PAIR
    UNPAIR --> DO_PAIR
    
    DO_PAIR --> GEN
    DO_PAIR --> READ
    DO_PAIR --> SAVE
    
    DO_PAIR --> SEND
    DO_PAIR --> RECV
    DO_PAIR --> CHECK
```

**Figure 3: Pairing Operation Flow**

### Pairing Functions

| Function | Purpose | Request Type | Code Citation |
|----------|---------|--------------|---------------|
| `lockdownd_pair()` | Initiates pairing with device | "Pair" | [src/lockdown.c:1066-1075]() |
| `lockdownd_validate_pair()` | Validates existing pairing | "ValidatePair" | [src/lockdown.c:1077-1085]() |
| `lockdownd_unpair()` | Removes pairing | "Unpair" | [src/lockdown.c:1087-1092]() |
| `lockdownd_pair_with_options()` | Pairs with custom options | "Pair" | [src/lockdown.c:898-1064]() |

The core pairing implementation in `lockdownd_do_pair()` [src/lockdown.c:898-1064]() executes:
1. Loads or generates pair record via `userpref_read_pair_record()` [common/userpref.c:67]().
2. Retrieves device public key using `lockdownd_get_device_public_key_as_key_data()` [src/lockdown.c:577-596]().
3. Generates certificates via `pair_record_generate_keys_and_certs()` [common/userpref.c:71]().
4. Transmits pairing plist via `lockdownd_send()` [src/lockdown.c:350-356]() with protocol version `"2"` [src/lockdown.h:30]().

Sources: [src/lockdown.c:350-356](), [src/lockdown.c:577-596](), [src/lockdown.c:898-1092](), [src/lockdown.h:30](), [common/userpref.c:67-71]()

### Pair Record Format

The pair record plist sent to the device contains:
- `DeviceCertificate`: Device's X.509 certificate (`PLIST_DATA`)
- `HostCertificate`: Host's X.509 certificate (`PLIST_DATA`)
- `HostID`: Unique host identifier (`PLIST_STRING`)
- `RootCertificate`: Root CA certificate (`PLIST_DATA`)
- `SystemBUID`: System's Base Unique Identifier (`PLIST_STRING`)

Private keys are stored locally via `userpref_save_pair_record()` [common/userpref.c:68]() but never transmitted to the device.

Sources: [src/lockdown.c:800-814](), [common/userpref.c:68]()

### Pairing Error Handling

The lockdown service maps error strings via `lockdownd_strtoerr()` [src/lockdown.c:104-115]() using `lockdownd_error_str_map` [src/lockdown.c:61-93]():

| Error String | Error Code | Meaning |
|--------------|------------|---------|
| "PasswordProtected" | `LOCKDOWN_E_PASSWORD_PROTECTED` | Device requires password entry [src/lockdown.c:69]() |
| "UserDeniedPairing" | `LOCKDOWN_E_USER_DENIED_PAIRING` | User declined pairing dialog [src/lockdown.c:70]() |
| "PairingDialogResponsePending" | `LOCKDOWN_E_PAIRING_DIALOG_RESPONSE_PENDING` | Waiting for user response [src/lockdown.c:71]() |
| "InvalidHostID" | `LOCKDOWN_E_INVALID_HOST_ID` | Device doesn't recognize host [src/lockdown.c:73]() |
| "MissingPairRecord" | `LOCKDOWN_E_MISSING_PAIR_RECORD` | No pair record found [src/lockdown.c:81]() |
| "InvalidPairRecord" | `LOCKDOWN_E_INVALID_PAIR_RECORD` | Pair record validation failed [src/lockdown.c:83]() |

Sources: [src/lockdown.c:61-93](), [src/lockdown.c:104-115]()

## Session Management

### Starting a Session

After successful pairing, an authenticated session must be started via `lockdownd_start_session()` [src/lockdown.c:1158-1246]() to enable service access and SSL/TLS encryption.

Title: Session Establishment Sequence

```mermaid
sequenceDiagram
    participant Client as lockdownd_client_t
    participant Device as lockdownd (Device)
    
    Client->>Device: StartSession Request
    Device->>Device: Validate HostID & Pairing
    
    alt Success
        Device-->>Client: Response (SessionID, EnableSessionSSL)
        Client->>Client: Store session_id
        alt SSL Enabled
            Client->>Device: Enable SSL/TLS
            Client->>Client: property_list_service_enable_ssl()
            Device-->>Client: Handshake Complete
        end
    else Failure
        Device-->>Client: Error Response
    end
```

**Figure 4: Session Establishment Sequence**

The function `lockdownd_start_session()` [src/lockdown.c:1158-1246]() clears any existing session, builds a StartSession request containing `HostID` and `SystemBUID`, parses the returned `SessionID`, and calls `property_list_service_enable_ssl()` if requested.

Sources: [src/lockdown.c:1158-1246]()

### Stopping a Session

The function `lockdownd_stop_session()` [src/lockdown.c:233-283]() sends a StopSession request, disables SSL, and clears `client->session_id`. Sessions are automatically terminated when calling `lockdownd_client_free()` [src/lockdown.c:316-330]().

Sources: [src/lockdown.c:233-283](), [src/lockdown.c:316-330]()

## Service Discovery and Starting

### Starting Device Services

The lockdown service acts as a broker to start specialized daemon services on demand.

Title: Service Starting Workflow Code Entity Mapping

```mermaid
graph LR
    subgraph "Code Entity Space"
        APP["Application"]
        LOCKDOWN["lockdownd_start_service"]
        DO_START["lockdownd_do_start_service"]
        DESC["lockdownd_service_descriptor_t"]
    end
    
    subgraph "Device Daemon"
        LOCKDOWND["com.apple.mobile.lockdown"]
        TARGET["Target Service Port"]
    end
    
    APP --> LOCKDOWN
    LOCKDOWN --> DO_START
    DO_START -->|"StartService Request"| LOCKDOWND
    LOCKDOWND --> TARGET
    LOCKDOWND -->|"Port & SSL info"| DO_START
    DO_START --> DESC
```

**Figure 5: Service Starting Workflow Code Entity Mapping**

### Service Descriptor Structure

The service descriptor structure `lockdownd_service_descriptor` [include/libimobiledevice/lockdown.h:96-100]() holds:
- `port`: uint16_t service port number [include/libimobiledevice/lockdown.h:97]()
- `ssl_enabled`: uint8_t indicator if SSL is required [include/libimobiledevice/lockdown.h:98]()
- `identifier`: char* service identifier [include/libimobiledevice/lockdown.h:99]()

Sources: [include/libimobiledevice/lockdown.h:96-100](), [src/lockdown.c:1320-1400]()

### Service Starting Functions

- `lockdownd_start_service()`: Initiates service start without escrow bag [src/lockdown.c:1320-1400]()
- `lockdownd_start_service_with_escrow_bag()`: Initiates service start including the escrow bag from pair record [src/lockdown.c:1402-1410]()
- `lockdownd_build_start_service_request()`: Constructs the property list payload [src/lockdown.c:1260-1304]()

Sources: [src/lockdown.c:1260-1410]()

## Device Information and Value Operations

### Value Query System

The lockdown service exposes key-value configuration operations implemented via `lockdownd_get_value()` [src/lockdown.c:403-455](), `lockdownd_set_value()` [src/lockdown.c:457-503](), and `lockdownd_remove_value()` [src/lockdown.c:505-550]().

Common queries include retrieving `UniqueDeviceID`, `DeviceName`, `ProductVersion`, `DeviceClass`, and `WiFiAddress`. Convenience APIs like `lockdownd_get_device_udid()` [src/lockdown.c:552-566]() and `lockdownd_get_device_name()` [src/lockdown.c:598-613]() wrap these calls.

Sources: [src/lockdown.c:403-566](), [src/lockdown.c:598-613]()

## Communication Protocol

### Request/Response Pattern

All communication relies on property list exchange functions `lockdownd_send()` [src/lockdown.c:350-356](), `lockdownd_receive()` [src/lockdown.c:342-348](), and result validation via `lockdown_check_result()` [src/lockdown.c:159-216](). The protocol version string is defined as `LOCKDOWN_PROTOCOL_VERSION` `"2"` [src/lockdown.h:30]().

Sources: [src/lockdown.h:30](), [src/lockdown.c:159-216](), [src/lockdown.c:342-356]()

## Error Handling

Errors are translated from device-returned strings via `lockdownd_strtoerr()` [src/lockdown.c:104-115]` referencing `lockdownd_error_str_map` [src/lockdown.c:61-93](), or converted from property list service errors via `lockdownd_error()` [src/lockdown.c:126-145](). Human-readable error strings are provided by `lockdownd_strerror()` [src/lockdown.c:1575-1611]().

Sources: [src/lockdown.c:61-145](), [src/lockdown.c:1575-1611]()

## Special Operations

Specialized lockdown control functions include `lockdownd_query_type()` [src/lockdown.c:358-401](), `lockdownd_activate()` [src/lockdown.c:1412-1449](), `lockdownd_deactivate()` [src/lockdown.c:1451-1484](), `lockdownd_enter_recovery()` [src/lockdown.c:1094-1122](), and `lockdownd_goodbye()` [src/lockdown.c:1124-1156]().

Sources: [src/lockdown.c:358-401](), [src/lockdown.c:1094-1156](), [src/lockdown.c:1412-1484]()

---

# Page: Property List Communication

# Property List Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/Makefile.am](common/Makefile.am)
- [common/debug.c](common/debug.c)
- [common/debug.h](common/debug.h)
- [include/libimobiledevice/property_list_service.h](include/libimobiledevice/property_list_service.h)
- [include/libimobiledevice/service.h](include/libimobiledevice/service.h)
- [src/device_link_service.c](src/device_link_service.c)
- [src/device_link_service.h](src/device_link_service.h)
- [src/property_list_service.c](src/property_list_service.c)
- [src/property_list_service.h](src/property_list_service.h)
- [src/screenshotr.c](src/screenshotr.c)
- [src/service.c](src/service.c)
- [src/service.h](src/service.h)

</details>



Property list (plist) communication is the structured data exchange protocol used throughout libimobiledevice for communicating with iOS device services. This page documents the property list service abstraction layer, the underlying raw service client, the device link service, and the debug logging helpers used throughout libimobiledevice.

For information about the underlying device connection layer, see [Device Connectivity](#2.1). For information about the lockdown service which heavily uses plist communication, see [Lockdown Service](#2.2).

## Overview

Property lists are Apple's structured data format, supporting dictionaries, arrays, strings, integers, booleans, data blobs, and dates. iOS device services communicate by exchanging plist-formatted messages over socket connections managed by `service_client_t` and `property_list_service_client_t`.

```mermaid
graph TB
    subgraph "Service Clients"
        LOCKDOWN["lockdownd_client_t"]
        BACKUP["mobilebackup2_client_t"]
        SCREENSHOT["screenshotr_client_t"]
    end
    
    subgraph "Device Link Service Layer"
        DL_CLIENT["device_link_service_client_t"]
    end
    
    subgraph "Property List Service Layer"
        PLS_CLIENT["property_list_service_client_t"]
        PLS_SEND["property_list_service_send_xml_plist()<br/>property_list_service_send_binary_plist()"]
        PLS_RECV["property_list_service_receive_plist()"]
    end
    
    subgraph "Raw Service Layer"
        SVC_CLIENT["service_client_t"]
        SVC_SEND["service_send()"]
        SVC_RECV["service_receive_with_timeout()"]
    end
    
    subgraph "Connection Layer"
        IDEVICE["idevice_connection_t"]
    end
    
    LOCKDOWN --> PLS_CLIENT
    BACKUP --> DL_CLIENT
    SCREENSHOT --> DL_CLIENT
    DL_CLIENT --> PLS_CLIENT
    
    PLS_CLIENT --> PLS_SEND
    PLS_CLIENT --> PLS_RECV
    
    PLS_SEND --> SVC_SEND
    PLS_RECV --> SVC_RECV
    
    SVC_SEND --> SVC_CLIENT
    SVC_RECV --> SVC_CLIENT
    SVC_CLIENT --> IDEVICE
```

Sources: `[src/property_list_service.c:61-79]()`, `[src/device_link_service.c:110-129]()`, `[src/service.c:59-81]()`

---

## Raw Service Client (`service_client_t`)

The base communication primitive beneath all property list services is `service_client_t`, defined in `src/service.h` and implemented in `src/service.c`. It wraps an `idevice_connection_t` and handles raw byte transmission, reception with timeout, and SSL lifecycle management.

### Structure and Key Functions

```c
struct service_client_private {
    idevice_connection_t connection;
};
```
Sources: `[src/service.h:28-30]()`

- `service_client_new(idevice_t device, lockdownd_service_descriptor_t service, service_client_t *client)`: Establishes a raw connection to the port specified in the service descriptor and initializes a `service_client_t` structure `[src/service.c:59-81]()`.
- `service_client_free(service_client_t client)`: Disconnects the underlying connection and releases client memory `[src/service.c:122-133]()`.
- `service_send(service_client_t client, const char* data, uint32_t size, uint32_t *sent)`: Sends raw bytes over the connection `[src/service.c:135-154]()`.
- `service_receive_with_timeout(service_client_t client, char* data, uint32_t size, uint32_t *received, unsigned int timeout)`: Receives raw bytes with a specified timeout `[src/service.c:156-175]()`.
- `service_enable_ssl(service_client_t client)`: Enables TLS encryption on the underlying connection `[src/service.c:182-187]()`.

```mermaid
graph TB
    subgraph "Code Entity Space"
        SNEW["service_client_new()"]
        SSEND["service_send()"]
        SRECV["service_receive_with_timeout()"]
        SSSL["service_enable_ssl()"]
        SFREE["service_client_free()"]
    end
    
    subgraph "Transport & Protocol Space"
        CONN["idevice_connect()"]
        SEND_IO["idevice_connection_send()"]
        RECV_IO["idevice_connection_receive_timeout()"]
        TLS_IO["idevice_connection_enable_ssl()"]
        DISC["idevice_disconnect()"]
    end
    
    SNEW --> CONN
    SSEND --> SEND_IO
    SRECV --> RECV_IO
    SSSL --> TLS_IO
    SFREE --> DISC
```

Sources: `[src/service.c:59-207]()`

---

## Property List Service Layer (`property_list_service_client_t`)

Built on top of `service_client_t`, the property list service client (`property_list_service_client_t`) handles automatic framing and serialization of `plist_t` structures.

### Wire Framing Protocol

Messages exchanged via `property_list_service` are framed using a 4-byte big-endian length prefix followed by the serialized XML or binary plist payload:

```mermaid
sequenceDiagram
    participant App as "Application / Service Client"
    participant PLS as "property_list_service.c"
    participant SVC as "service.c"
    participant Device as "iOS Device"
    
    App->>PLS: property_list_service_send_xml_plist(client, plist)
    Note over PLS: plist_to_xml() & htobe32() length
    PLS->>SVC: service_send(parent, &nlen, 4)
    PLS->>SVC: service_send(parent, content, length)
    SVC->>Device: Raw Socket Write
    
    Device->>SVC: Raw Socket Read
    SVC->>PLS: service_receive() (4-byte length)
    Note over PLS: be32toh(pktlen)
    SVC->>PLS: service_receive() (payload)
    Note over PLS: plist_from_xml() or plist_from_binary()
    PLS-->>App: plist_t *plist
```

Sources: `[src/property_list_service.c:109-192]()`

### Core API Functions

- `property_list_service_client_new(idevice_t device, lockdownd_service_descriptor_t service, property_list_service_client_t *client)`: Allocates and initializes a plist service client by wrapping `service_client_new()` `[src/property_list_service.c:61-79]()`.
- `property_list_service_client_free(property_list_service_client_t client)`: Frees the plist service client and its parent `[src/property_list_service.c:81-92]()`.
- `property_list_service_send_xml_plist(property_list_service_client_t client, plist_t plist)`: Serializes a plist to XML and transmits it with a length prefix `[src/property_list_service.c:109-158]()`.
- `property_list_service_send_binary_plist(property_list_service_client_t client, plist_t plist)`: Serializes a plist to binary format and transmits it `[src/property_list_service.c:109-163]()`.
- `property_list_service_receive_plist(property_list_service_client_t client, plist_t *plist)`: Receives a framed message and parses it into a `plist_t` object `[src/property_list_service.c:183-193]()`.

Sources: `[src/property_list_service.c:61-193]`, `[include/libimobiledevice/property_list_service.h:63-143]()`

---

## Device Link Service (`device_link_service_client_t`)

The DeviceLink service (`device_link_service_client_t`) is a specialized session protocol built on top of `property_list_service`. It is used by higher-level services like `screenshotr`, `mobilebackup`, and `mobilebackup2` to manage stateful command-reply workflows, version exchanges, and pings.

### Structure and Implementation

```c
struct device_link_service_client_private {
    property_list_service_client_t parent;
};
```
Sources: `[src/device_link_service.h:40-42]()`

### Key Functions

- `device_link_service_client_new(idevice_t device, lockdownd_service_descriptor_t service, device_link_service_client_t *client)`: Creates a new DeviceLink client wrapping a property list service client `[src/device_link_service.c:110-129]()`.
- `device_link_service_version_exchange(device_link_service_client_t client, uint64_t version_major, uint64_t version_minor)`: Performs the initial `DLMessageVersionExchange` handshake required by DeviceLink-based services `[src/device_link_service.c:169-194]()`.
- `device_link_service_send_process_message(device_link_service_client_t client, plist_t message)`: Sends process messages (e.g., `ScreenShotRequest`) `[src/screenshotr.c:120-124]()`.
- `device_link_service_receive_process_message(device_link_service_client_t client, plist_t *message)`: Receives responses (e.g., `ScreenShotReply`) `[src/screenshotr.c:131-135]()`.

Sources: `[src/device_link_service.c:31-194]`, `[src/device_link_service.h:46-55]()`, `[src/screenshotr.c:68-165]()`

---

## Debug Logging Helpers

Throughout libimobiledevice, debugging and tracing of property list communications and raw buffers are handled by utility functions defined in `common/debug.h` and implemented in `common/debug.c`.

### Core Debug Functions

- `internal_set_debug_level(int level)`: Sets the global debug verbosity level (`debug_level`) `[common/debug.c:47-50]()`.
- `debug_info_real(const char *func, const char *file, int line, const char *format, ...)`: Formats and prints timestamped debug information to `stderr` when debugging is enabled, wrapped by the `debug_info(...)` macro `[common/debug.h:29]`, `[common/debug.c:85-103]()`.
- `debug_buffer(const char *data, const int length)`: Dumps raw binary buffers in hex/ASCII format to `stderr` `[common/debug.c:105-138]()`.
- `debug_plist_real(const char *func, const char *file, int line, plist_t plist)`: Serializes a `plist_t` object to XML and logs it via `debug_info_real`, wrapped by the `debug_plist(a)` macro `[common/debug.h:30]`, `[common/debug.c:152-173]()`.

```mermaid
graph TB
    subgraph "Logging Macro Interface"
        DI["debug_info()"]
        DP["debug_plist()"]
        DB["debug_buffer()"]
    end
    
    subgraph "Backend Implementation"
        DIR["debug_info_real()"]
        DPR["debug_plist_real()"]
        DBUF["debug_buffer()"]
        DPL["plist_to_xml()"]
    end
    
    subgraph "Output"
        STDERR["fprintf(stderr, ...)"]
    end
    
    DI --> DIR
    DP --> DPR
    DB --> DBUF
    DPR --> DPL
    DPR --> DIR
    DIR --> STDERR
    DBUF --> STDERR
```

Sources: `[common/debug.h:28-50]`, `[common/debug.c:47-173]()`

---

## Summary

The property list communication stack bridges raw network sockets and structured application data:
1. **Raw Service Layer (`service.c`)**: Manages socket connections, timeouts, and SSL/TLS encryption.
2. **Property List Service Layer (`property_list_service.c`)**: Handles length-prefixed framing and automatic XML/binary plist serialization.
3. **Device Link Service Layer (`device_link_service.c`)**: Provides session and message-exchange protocols for higher-level services.
4. **Debug Helpers (`common/debug.c`)**: Offers rich inspection capabilities for buffers, function traces, and plist structures.

Sources: `[src/service.c:1-208]`, `[src/property_list_service.c:1-193]`, `[src/device_link_service.c:1-194]`, `[common/debug.c:1-173]()`

---

# Page: User Preferences and Pairing

# User Preferences and Pairing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3rd_party/ed25519/README.md](3rd_party/ed25519/README.md)
- [3rd_party/ed25519/add_scalar.c](3rd_party/ed25519/add_scalar.c)
- [3rd_party/ed25519/ed25519.h](3rd_party/ed25519/ed25519.h)
- [3rd_party/ed25519/fe.c](3rd_party/ed25519/fe.c)
- [3rd_party/ed25519/fe.h](3rd_party/ed25519/fe.h)
- [3rd_party/ed25519/fixedint.h](3rd_party/ed25519/fixedint.h)
- [3rd_party/ed25519/ge.c](3rd_party/ed25519/ge.c)
- [3rd_party/libsrp6a-sha512/srp.c](3rd_party/libsrp6a-sha512/srp.c)
- [common/userpref.c](common/userpref.c)
- [common/userpref.h](common/userpref.h)
- [src/lockdown-cu.c](src/lockdown-cu.c)

</details>



## Purpose and Scope

This page documents the **userpref subsystem** and **pairing mechanisms** in libimobiledevice. The userpref subsystem manages pairing records that contain cryptographic certificates and keys required to establish trusted connections with iOS devices. This page covers:

- Pairing record storage and retrieval
- Certificate and key generation (RSA 2048-bit with X.509)
- Traditional lockdown-based pairing
- Wireless pairing using SRP6a, Ed25519, and ChaCha20-Poly1305
- Platform-specific storage locations

For information about the lockdown service that uses these pairing records, see [2.2](). For SSL/TLS connection establishment using pairing records, see [2.1]().

---

## System Architecture

The userpref subsystem provides platform-independent pairing record management with three SSL/TLS backend options (OpenSSL, GnuTLS, MbedTLS) for cryptographic operations. Pairing records are stored via `usbmuxd` and contain all credentials needed for secure device communication.

### Storage Location and Configuration

Title: Userpref Storage and Configuration Architecture

```mermaid
graph TB
    subgraph "Platform-Specific Paths"
        WIN["Windows<br/>CSIDL_COMMON_APPDATA\Apple\Lockdown"]
        MAC["macOS<br/>/var/db/lockdown"]
        LINUX["Linux<br/>/var/lib/lockdown"]
    end
    
    subgraph "userpref Module"
        GETDIR["userpref_get_config_dir()"]
        CONFIG["__config_dir<br/>global variable"]
    end
    
    subgraph "Storage via usbmuxd"
        USBMUXD["usbmuxd Service"]
        READ["usbmuxd_read_pair_record()"]
        SAVE["usbmuxd_save_pair_record_with_device_id()"]
        DELETE["usbmuxd_delete_pair_record()"]
    end
    
    subgraph "Pairing Record Files"
        PLIST1["<UDID>.plist<br/>Binary plist format"]
        PLIST2["<UDID2>.plist"]
        SYSCONF["SystemConfiguration.plist<br/>SystemBUID storage"]
    end
    
    WIN --> GETDIR
    MAC --> GETDIR
    LINUX --> GETDIR
    GETDIR --> CONFIG
    
    CONFIG --> USBMUXD
    READ --> USBMUXD
    SAVE --> USBMUXD
    DELETE --> USBMUXD
    
    USBMUXD --> PLIST1
    USBMUXD --> PLIST2
    USBMUXD --> SYSCONF
```

Sources: [common/userpref.c:152-194](), [common/userpref.c:298-310](), [common/userpref.c:323-350](), [common/userpref.c:359-364]()

The configuration directory path is determined at runtime by `userpref_get_config_dir()` [common/userpref.c:152-194]() and cached in the global `__config_dir` variable [common/userpref.c:115](). On Windows, it uses `SHGetSpecialFolderLocation()` to retrieve the common application data directory [common/userpref.c:165-172](). On Unix-like systems, it uses `/var/lib` (Linux) or `/var/db` (macOS) [common/userpref.c:174-179]().

All pairing record operations are delegated to `usbmuxd`, which manages the actual file I/O and persistence. This abstraction allows libimobiledevice to work correctly even when multiple processes need to access pairing records simultaneously.

---

## Pairing Record Structure

A pairing record is a property list (plist) dictionary containing cryptographic credentials and device metadata. The structure is defined by constants in [common/userpref.h:43-51]().

### Pairing Record Components

| Key | Type | Description |
|-----|------|-------------|
| `DeviceCertificate` | Data | X.509 certificate for the device (PEM format) |
| `HostCertificate` | Data | X.509 certificate for the host computer (PEM format) |
| `RootCertificate` | Data | Self-signed root CA certificate (PEM format) |
| `HostPrivateKey` | Data | RSA 2048-bit private key for host (PEM format) |
| `RootPrivateKey` | Data | RSA 2048-bit private key for root CA (PEM format) |
| `HostID` | String | UUID identifying the host computer |
| `SystemBUID` | String | System identifier from usbmuxd |
| `EscrowBag` | Data | Optional escrow bag from device (iOS 5+) |
| `WiFiMACAddress` | String | Device's WiFi MAC address |

Title: Pairing Record plist and Consumer Mapping

```mermaid
graph TB
    subgraph "Pairing Record plist"
        PR["plist_t<br/>PLIST_DICT"]
        
        DEVCERT["DeviceCertificate<br/>PLIST_DATA"]
        HOSTCERT["HostCertificate<br/>PLIST_DATA"]
        ROOTCERT["RootCertificate<br/>PLIST_DATA"]
        HOSTKEY["HostPrivateKey<br/>PLIST_DATA"]
        ROOTKEY["RootPrivateKey<br/>PLIST_DATA"]
        HOSTID["HostID<br/>PLIST_STRING<br/>UUID"]
        SYSBUID["SystemBUID<br/>PLIST_STRING"]
        ESCROW["EscrowBag<br/>PLIST_DATA<br/>(optional)"]
        WIFIMAC["WiFiMACAddress<br/>PLIST_STRING<br/>(optional)"]
    end
    
    PR --> DEVCERT
    PR --> HOSTCERT
    PR --> ROOTCERT
    PR --> HOSTKEY
    PR --> ROOTKEY
    PR --> HOSTID
    PR --> SYSBUID
    PR --> ESCROW
    PR --> WIFIMAC
    
    subgraph "Used By"
        SSL["SSL/TLS Connection<br/>idevice_connection_enable_ssl()"]
        LOCKDOWN["Lockdown Session<br/>lockdownd_start_session()"]
    end
    
    HOSTCERT --> SSL
    HOSTKEY --> SSL
    ROOTCERT --> SSL
    HOSTID --> LOCKDOWN
```

Sources: [common/userpref.h:43-51](), [common/userpref.c:1130-1150]()

---

## Certificate and Key Generation

When pairing with a device for the first time, libimobiledevice generates a complete PKI hierarchy: a self-signed root CA certificate, a host certificate signed by the root CA, and a device certificate signed by the root CA. This process is implemented with support for three SSL backends.

### Certificate Generation Process

Title: Certificate Generation Workflow

```mermaid
graph TB
    START["pair_record_generate_keys_and_certs()"]
    GETPUB["lockdownd_get_device_public_key_as_key_data()<br/>Retrieve device's RSA public key"]
    
    subgraph "SSL Backend Selection"
        OPENSSL["OpenSSL<br/>HAVE_OPENSSL"]
        GNUTLS["GnuTLS<br/>HAVE_GNUTLS"]
        MBEDTLS["MbedTLS<br/>HAVE_MBEDTLS"]
    end
    
    subgraph "Root CA Generation"
        ROOTGEN["Generate RSA 2048-bit keypair<br/>RSA_generate_key_ex() / gnutls_x509_privkey_generate()"]
        ROOTCERT["Create X.509 v3 certificate<br/>Serial: 0x01, CA:TRUE<br/>Validity: 10 years"]
        ROOTSIGN["Self-sign with root private key<br/>SHA1 (iOS <4) or SHA256"]
    end
    
    subgraph "Host Certificate Generation"
        HOSTGEN["Generate RSA 2048-bit keypair"]
        HOSTCERT["Create X.509 v3 certificate<br/>Serial: 0x01, CA:FALSE<br/>KeyUsage: digitalSignature, keyEncipherment"]
        HOSTSIGN["Sign with root private key<br/>SHA1 (iOS <4) or SHA256"]
    end
    
    subgraph "Device Certificate Generation"
        DEVCERT["Create X.509 v3 certificate<br/>Using device's public key<br/>CA:FALSE"]
        DEVSIGN["Sign with root private key<br/>SHA1 (iOS <4) or SHA256"]
    end
    
    EXPORT["Export all keys and certs to PEM format<br/>BIO_write / gnutls_x509_crt_export"]
    STORE["Store in pair_record plist<br/>pair_record_set_item_from_key_data()"]
    
    START --> GETPUB
    GETPUB --> OPENSSL
    GETPUB --> GNUTLS
    GETPUB --> MBEDTLS
    
    OPENSSL --> ROOTGEN
    GNUTLS --> ROOTGEN
    MBEDTLS --> ROOTGEN
    
    ROOTGEN --> ROOTCERT
    ROOTCERT --> ROOTSIGN
    ROOTSIGN --> HOSTGEN
    HOSTGEN --> HOSTCERT
    HOSTCERT --> HOSTSIGN
    HOSTSIGN --> DEVCERT
    DEVCERT --> DEVSIGN
    DEVSIGN --> EXPORT
    EXPORT --> STORE
```

Sources: [common/userpref.c:423-1038]()

### SSL Backend-Specific Implementation

The certificate generation process varies by SSL backend:

- **OpenSSL** [common/userpref.c:438-638](): Uses `EVP_RSA_gen()` or `RSA_generate_key_ex()`, constructs X.509 structures with `X509_new()`, and exports with `PEM_write_bio_X509()`.
- **GnuTLS** [common/userpref.c:639-809](): Uses `gnutls_x509_privkey_generate()`, creates certificates via `gnutls_x509_crt_init()`, and exports with `gnutls_x509_crt_export()`.
- **MbedTLS** [common/userpref.c:809-1014](): Uses `mbedtls_rsa_gen_key()`, initializes `mbedtls_x509write_crt_init()`, and writes PEM using `mbedtls_x509write_crt_pem()`.

All backends generate **RSA 2048-bit keys** and use **SHA-256** signatures for iOS 4.0+, or **SHA-1** for older iOS versions.

---

## Traditional Pairing Workflow

Traditional pairing is the standard method for establishing trust between a computer and an iOS device over USB. It involves a multi-step protocol managed by the lockdown service.

### Pairing Protocol Flow

Title: Traditional Pairing Sequence

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Lock as "lockdownd_client"
    participant PairGen as "pair_record_generate()"
    participant Device as "iOS Device lockdownd"
    participant Userpref as "userpref_save_pair_record()"
    
    App->>Lock: lockdownd_pair(client, NULL)
    Lock->>Lock: lockdownd_do_pair("Pair")
    
    Lock->>PairGen: Generate new pair record
    PairGen->>Device: Get device public key (GetValue DevicePublicKey)
    Device-->>PairGen: RSA public key (PEM)
    PairGen->>PairGen: pair_record_generate_keys_and_certs()
    PairGen->>PairGen: Generate root CA, host cert, device cert
    PairGen->>PairGen: Set SystemBUID, generate HostID (UUID)
    PairGen-->>Lock: pair_record_plist
    
    Lock->>Device: WiFiAddress query (for iOS 7+ compatibility)
    Device-->>Lock: WiFiMACAddress
    
    Lock->>Lock: Remove private keys from request
    Lock->>Device: Pair request with PairRecord dict
    
    alt User approves pairing
        Device-->>Lock: Success + EscrowBag (iOS 5+)
        Lock->>Lock: Add EscrowBag to pair_record_plist
        Lock->>Lock: Add WiFiMACAddress to pair_record_plist
        Lock->>Userpref: userpref_save_pair_record(udid, device_id, pair_record)
        Userpref->>Userpref: usbmuxd_save_pair_record_with_device_id()
        Userpref-->>Lock: Success
        Lock-->>App: LOCKDOWN_E_SUCCESS
    else User denies pairing
        Device-->>Lock: Error: UserDeniedPairing
        Lock-->>App: LOCKDOWN_E_USER_DENIED_PAIRING
    else Device is password protected
        Device-->>Lock: Error: PasswordProtected
        Lock-->>App: LOCKDOWN_E_PASSWORD_PROTECTED
    end
```

Sources: [src/lockdown.c:1066-1077](), [src/lockdown.c:898-1064](), [src/lockdown.c:825-879]()

### Key Functions in Traditional Pairing

- `lockdownd_pair()` [src/lockdown.c:1066-1077](): Public API initiating pairing.
- `lockdownd_do_pair()` [src/lockdown.c:898-1064](): Core pairing handler supporting "Pair", "ValidatePair", and "Unpair".
- `lockdownd_validate_pair()` [src/lockdown.c:1084-1087](): Validates existing pairing.
- `lockdownd_unpair()` [src/lockdown.c:1089-1092](): Removes pairing from device and deletes local record.

---

## Wireless Pairing (CU Protocol)

iOS 7+ devices support wireless pairing using the **CU (Cryptographic Unlock) protocol**, which employs modern cryptography: SRP6a for password-authenticated key exchange, HKDF-SHA512 for key derivation, Ed25519 for digital signatures, and ChaCha20-Poly1305 for authenticated encryption.

### CU Pairing Architecture

Title: Wireless Pairing Cryptographic Subsystem Architecture

```mermaid
graph TB
    subgraph "Application Layer"
        APP["Application<br/>Provides PIN callback"]
    end
    
    subgraph "CU Pairing API"
        CREATE["lockdownd_cu_pairing_create()<br/>SRP6a handshake + key exchange"]
        GETVAL["lockdownd_get_value_cu()<br/>Encrypted queries"]
        PAIR["lockdownd_pair_cu()<br/>Save pairing record"]
    end
    
    subgraph "Cryptographic Protocol Stack"
        SRP["SRP6a (3072-bit)<br/>Password-authenticated key exchange<br/>srp.c implementation"]
        HKDF["HKDF-SHA512<br/>Key derivation for encryption keys"]
        ED25519["Ed25519<br/>Digital signatures<br/>ed25519_sign() / ed25519_verify()"]
        CHACHA["ChaCha20-Poly1305<br/>AEAD encryption"]
    end
    
    subgraph "Data Encoding"
        TLV["TLV (Type-Length-Value)<br/>Protocol message encoding"]
        OPACK["OPACK<br/>Binary plist alternative"]
    end
    
    subgraph "Storage"
        CUKEY["client->cu_key<br/>Shared secret from SRP"]
        PAIRREC["Pair Record<br/>Generated certificates"]
    end
    
    APP --> CREATE
    CREATE --> SRP
    SRP --> HKDF
    HKDF --> ED25519
    HKDF --> CHACHA
    
    CREATE --> TLV
    CREATE --> OPACK
    
    SRP --> CUKEY
    CUKEY --> GETVAL
    CUKEY --> PAIR
    
    GETVAL --> HKDF
    GETVAL --> CHACHA
    
    PAIR --> PAIRREC
```

Sources: [src/lockdown-cu.c:497-937](), [src/lockdown-cu.c:1104-1197]()

### SRP6a Pairing Protocol

Title: Wireless CU Pairing Sequence

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Client as "lockdownd_client"
    participant Device as "iOS Device"
    
    App->>Client: lockdownd_cu_pairing_create(callback)
    
    Client->>Device: CUPairingCreate (Flags=1, Method=0x00)
    Device-->>Client: State=2, Salt + ServerPublicKey (SRP B)
    
    App->>Client: PIN callback (LOCKDOWN_CU_PAIRING_PIN_REQUESTED)
    App-->>Client: User enters PIN
    
    Client->>Client: SRP_gen_pub() - Generate client public key
    Client->>Client: SRP_compute_key() - Compute shared secret
    Client->>Client: SRP_respond() - Generate proof M1
    Client->>Device: CUPairingCreate (State=3, ClientPublicKey, Proof M1)
    Device-->>Client: State=4, Proof M2
    Client->>Client: SRP_verify(M2) - Verify device proof
    
    Client->>Client: HKDF(shared_secret) -> setup_encryption_key
    Client->>Client: Generate Ed25519 keypair & signature
    Client->>Device: CUPairingCreate (State=5, encrypted TLV)
    Device-->>Client: State=6, encrypted device info
    
    Client->>Client: Store shared_secret in client->cu_key
    
    App->>Client: lockdownd_pair_cu()
    Client->>Device: PairCU (encrypted with cu_key)
    Device-->>Client: UDID, EscrowBag
    Client->>Client: pair_record_generate_keys_and_certs()
    Client->>Client: userpref_save_pair_record()
```

Sources: [src/lockdown-cu.c:497-937](), [src/lockdown-cu.c:556-909]()

---

## API Reference

### Pairing Record Management
- `userpref_read_pair_record()` [common/userpref.c:323-350]() — Reads a pairing record for a given UDID.
- `userpref_save_pair_record()` [common/userpref.c:298-310]() — Saves a pairing record.
- `userpref_delete_pair_record()` [common/userpref.c:359-364]() — Removes a pairing record.
- `userpref_get_paired_udids()` [common/userpref.c:230-286]() — Retrieves all paired UDIDs.

### Certificate Generation
- `pair_record_generate_keys_and_certs()` [common/userpref.c:423-1038]() — Generates RSA keys and X.509 certs.
- `pair_record_get_host_id()` / `pair_record_set_host_id()` [common/userpref.c:1112-1128]() — HostID accessors.

### Traditional and Wireless Pairing
- `lockdownd_pair()` / `lockdownd_validate_pair()` / `lockdownd_unpair()` [src/lockdown.c:1066-1092]() — USB pairing functions.
- `lockdownd_cu_pairing_create()` / `lockdownd_pair_cu()` / `lockdownd_get_value_cu()` [src/lockdown-cu.c:497-1197]() — Wireless CU protocol APIs.

Sources: [common/userpref.h:65-87](), [src/lockdown.c:1066-1092](), [src/lockdown-cu.c:497-1197]()

---

## Error Handling

### userpref Error Codes
Defined in [common/userpref.h:54-63]():
- `USERPREF_E_SUCCESS` (0): Success
- `USERPREF_E_INVALID_ARG` (-1): Invalid argument
- `USERPREF_E_NOENT` (-2): Record not found
- `USERPREF_E_INVALID_CONF` (-3): Malformed config
- `USERPREF_E_SSL_ERROR` (-4): SSL operation failure
- `USERPREF_E_READ_ERROR` (-5): Read failure
- `USERPREF_E_WRITE_ERROR` (-6): Write failure
- `USERPREF_E_UNKNOWN_ERROR` (-256): Unknown error

Sources: [common/userpref.h:54-63]()

---

## Platform-Specific Considerations

- **Windows**: `%PROGRAMDATA%\Apple\Lockdown` via `CSIDL_COMMON_APPDATA` [common/userpref.c:165-172]().
- **macOS**: `/var/db/lockdown` [common/userpref.c:175]().
- **Linux**: `/var/lib/lockdown` [common/userpref.c:177]().

Sources: [common/userpref.c:152-194]()

---

# Page: Device Services

# Device Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3rd_party/ed25519/Makefile.am](3rd_party/ed25519/Makefile.am)
- [Makefile.am](Makefile.am)
- [autogen.sh](autogen.sh)
- [docs/Makefile.am](docs/Makefile.am)
- [include/Makefile.am](include/Makefile.am)
- [src/afc.h](src/afc.h)
- [src/installation_proxy.h](src/installation_proxy.h)
- [src/mobile_image_mounter.h](src/mobile_image_mounter.h)
- [src/notification_proxy.h](src/notification_proxy.h)
- [src/sbservices.h](src/sbservices.h)

</details>



## Purpose and Scope

This page provides an overview of the various iOS device services that `libimobiledevice` can communicate with. Device services are specialized interfaces provided by iOS daemons that enable operations like file access, application management, backups, debugging, logging, and system control. Each service communicates over a dedicated port or channel established via `lockdownd`, using either binary packet protocols (such as AFC) or property list (`plist`) messaging.

As a parent page, this section offers a high-level summary. For deep technical details, protocol specifications, and complete function references, refer to the child pages:
- [File System Access (AFC)](#3.1)
- [Application Management](#3.2)
- [Backup, Sync and Restore](#3.3)
- [Debugging Services](#3.4)
- [System Logging](#3.5)
- [Device Information Services](#3.6)
- [Proxy and Notification Services](#3.7)

Sources: [include/Makefile.am:5-33](), [src/afc.h:36-59]()

---

## Device Services Architecture

Device services follow a consistent client-server architecture. The iOS device runs specific service daemons, while `libimobiledevice` provides client implementations via header files defined in `include/libimobiledevice/`.

```mermaid
flowchart TD
    subgraph "Client Application"
        app["Application"]
    end
    
    subgraph "libimobiledevice Service Layer"
        lockdown["Lockdown Client"]
        afc["AFC Client"]
        instproxy["Installation Proxy"]
        other["Other Service Clients"]
    end
    
    subgraph "iOS Device Daemons"
        lockdownd["lockdownd"]
        afcd["AFC Daemon"]
        instproxyd["installation_proxy"]
        otherd["Service Daemons"]
    end
    
    app --> lockdown
    lockdown --> afc & instproxy & other
    afc --> afcd
    instproxy --> instproxyd
    other --> otherd
    lockdown --> lockdownd
    lockdownd --> afcd & instproxyd & otherd
```

Sources: [include/Makefile.am:5-33](), [src/afc.h:53-59]()

---

## 3.1 File System Access (AFC)

The Apple File Conduit (AFC) protocol provides file system access to specific directories on the iOS device, enabling file reading, writing, directory listing, and file locking.

For full details on the AFC packet format, operations, and file handle management, see [File System Access (AFC)](#3.1).

Sources: [src/afc.h:33-106]()

---

## 3.2 Application Management

Application management services allow querying installed apps, installing or uninstalling packages, managing sandboxed containers, handling developer provisioning profiles, and interacting with SpringBoard icon layouts.

For details, see [Application Management](#3.2).

Sources: [src/installation_proxy.h:31-35](), [src/sbservices.h:30-33]()

---

## 3.3 Backup, Sync and Restore

The backup, synchronization, and restore services handle device backups (both full and incremental), encryption, file metadata transfer, and PIM synchronization.

For details, see [Backup, Sync and Restore](#3.3).

Sources: [include/Makefile.am:15-18]()

---

## 3.4 Debugging Services

Debugging services facilitate remote application debugging on iOS devices via the GDB remote protocol encapsulation over the `debugserver` service.

For details, see [Debugging Services](#3.4).

Sources: [include/Makefile.am:24]()

---

## 3.5 System Logging

System logging services stream diagnostic logs, crash reports, and Bluetooth packet logs from iOS devices in real-time.

For details, see [System Logging](#3.5).

Sources: [include/Makefile.am:25-26](), [include/Makefile.am:31]()

---

## 3.6 Device Information Services

Device information and control services allow querying hardware specifications, managing diagnostics, handling device activation, preboarding, and screenshot capture.

For details, see [Device Information Services](#3.6).

Sources: [include/Makefile.am:13-14](), [include/Makefile.am:22-23](), [include/Makefile.am:27-28]()

---

## 3.7 Proxy and Notification Services

Proxy and notification services manage event notifications, companion proxy bridges, web inspector debugging tunnels, and developer disk image mounting.

For details, see [Proxy and Notification Services](#3.7).

Sources: [include/Makefile.am:9-10](), [include/Makefile.am:13](), [include/Makefile.am:21](), [include/Makefile.am:29-30]()

---

# Page: File System Access (AFC)

# File System Access (AFC)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/libimobiledevice/afc.h](include/libimobiledevice/afc.h)
- [include/libimobiledevice/file_relay.h](include/libimobiledevice/file_relay.h)
- [src/afc.c](src/afc.c)
- [src/afc.h](src/afc.h)
- [src/file_relay.c](src/file_relay.c)
- [src/file_relay.h](src/file_relay.h)
- [src/installation_proxy.h](src/installation_proxy.h)
- [src/mobile_image_mounter.h](src/mobile_image_mounter.h)
- [src/notification_proxy.h](src/notification_proxy.h)
- [src/sbservices.h](src/sbservices.h)

</details>



The Apple File Conduit (AFC) service provides file system access to iOS devices, enabling applications to read, write, and manipulate files and directories within the device's accessible file system partitions. This page documents the AFC protocol implementation, packet format, and client operations provided by libimobiledevice.

For information about starting the AFC service, see [Lockdown Service](#2.2). For tools that use AFC for file operations, see [File and Device Management Tools](#4.5).

## Service Overview

AFC operates as a service that must be started through the lockdown service broker. Once started, AFC provides a complete file system interface supporting standard operations like reading, writing, directory listing, and file metadata retrieval.

```mermaid
graph TB
    App["Application Code"]
    AFCClient["afc_client_t"]
    ServiceClient["service_client_t"]
    Lockdown["lockdownd_client_t"]
    AFCService["com.apple.afc<br/>Device Service"]
    
    App -->|"afc_client_start_service()"| AFCClient
    AFCClient -->|uses| ServiceClient
    App -->|"1. lockdownd_start_service()<br/>'com.apple.afc'"| Lockdown
    Lockdown -->|"2. Returns port & SSL info"| App
    App -->|"3. afc_client_new()"| AFCClient
    AFCClient -->|"4. File operations"| AFCService
    
    ServiceClient -->|"Raw socket I/O"| AFCService
```
Sources: [include/libimobiledevice/afc.h:35](), [src/afc.c:140-145]()

### Service Identifier

The AFC service is identified by the service name `"com.apple.afc"` which must be passed to `lockdownd_start_service()` to obtain a service descriptor.

| Constant | Value | Description |
|----------|-------|-------------|
| `AFC_SERVICE_NAME` | `"com.apple.afc"` | Standard AFC service identifier |

Sources: [include/libimobiledevice/afc.h:35]()

## AFC Protocol Structure

The AFC protocol uses a binary packet format with a fixed header followed by variable-length data. All multi-byte values use little-endian byte order.

```mermaid
graph LR
    subgraph "AFCPacket Structure"
        Magic["Magic<br/>8 bytes<br/>'CFA6LPAA'"]
        EntireLen["Entire Length<br/>8 bytes"]
        ThisLen["This Length<br/>8 bytes"]
        PacketNum["Packet Number<br/>8 bytes"]
        Operation["Operation<br/>8 bytes"]
    end
    
    Magic --> EntireLen
    EntireLen --> ThisLen
    ThisLen --> PacketNum
    PacketNum --> Operation
    
    Operation --> Data["Variable Data<br/>(this_length - 40 bytes)"]
    Data --> Payload["Optional Payload<br/>(entire_length - this_length bytes)"]
```
Sources: [src/afc.c:106-114](), [src/afc.c:187-191](), [src/afc.h:36-39]()

### Packet Header Format

The AFC packet header is 40 bytes and contains:

| Field | Offset | Size | Description |
|-------|--------|------|-------------|
| `magic` | 0 | 8 | Magic string identifying AFC packet |
| `entire_length` | 8 | 8 | Total packet size including header and all data |
| `this_length` | 16 | 8 | Size of header plus inline data |
| `packet_num` | 24 | 8 | Packet sequence number (increments per request) |
| `operation` | 32 | 8 | Operation code identifying the command |

Sources: [src/afc.c:106-114](), [src/afc.c:187-191](), [src/afc.h:36-39]()

### Operation Codes

AFC operations are identified by 64-bit operation codes:

| Operation | Code | Description |
|-----------|------|-------------|
| `AFC_OP_STATUS` | 0x00000001 | Status response from device |
| `AFC_OP_DATA` | 0x00000002 | Data response from device |
| `AFC_OP_READ_DIR` | 0x00000003 | List directory contents |
| `AFC_OP_READ_FILE` | 0x00000004 | Read file content |
| `AFC_OP_WRITE_FILE` | 0x00000005 | Write file content |
| `AFC_OP_GET_DEVINFO` | 0x0000000B | Get device storage information |
| `AFC_OP_GET_FILE_INFO` | 0x0000000A | Get file/directory metadata |
| `AFC_OP_FILE_OPEN` | 0x0000000D | Open file for I/O |
| `AFC_OP_FILE_OPEN_RES` | 0x0000000E | File open response with handle |
| `AFC_OP_FILE_READ` | 0x0000000F | Read data from file handle |
| `AFC_OP_FILE_WRITE` | 0x00000010 | Write data to file handle |
| `AFC_OP_FILE_CLOSE` | 0x00000014 | Close file handle |
| `AFC_OP_FILE_LOCK` | 0x0000001B | Lock/unlock file handle |
| `AFC_OP_FILE_SEEK` | 0x00000011 | Seek position in file |
| `AFC_OP_FILE_TELL` | 0x00000012 | Get current file position |
| `AFC_OP_FILE_SET_SIZE` | 0x00000015 | Truncate file handle to size |
| `AFC_OP_MAKE_DIR` | 0x00000009 | Create directory |
| `AFC_OP_REMOVE_PATH` | 0x00000008 | Delete file or empty directory |
| `AFC_OP_REMOVE_PATH_AND_CONTENTS` | 0x00000022 | Delete directory recursively |
| `AFC_OP_RENAME_PATH` | 0x00000018 | Rename/move path |
| `AFC_OP_MAKE_LINK` | 0x0000001C | Create link (hard/symlink) |
| `AFC_OP_SET_FILE_MOD_TIME` | 0x0000001E | Set modification time |

Sources: [src/afc.h:62-105]()

## Client Initialization

The AFC client must be initialized before performing file operations. There are multiple initialization paths depending on whether you already have a service descriptor.

```mermaid
sequenceDiagram
    participant App
    participant afc_client_t
    participant lockdownd_client_t
    participant Device
    
    App->>lockdownd_client_t: lockdownd_client_new_with_handshake()
    lockdownd_client_t->>Device: Establish session
    Device-->>lockdownd_client_t: Session ready
    
    App->>lockdownd_client_t: lockdownd_start_service("com.apple.afc")
    lockdownd_client_t->>Device: Start AFC service
    Device-->>lockdownd_client_t: Service descriptor (port, SSL)
    
    App->>afc_client_t: afc_client_new(device, service_descriptor)
    afc_client_t->>afc_client_t: malloc(struct afc_client_private)
    afc_client_t->>afc_client_t: Allocate AFCPacket buffer
    afc_client_t->>afc_client_t: mutex_init()
    afc_client_t-->>App: afc_client_t
    
    Note over App,Device: Client ready for file operations
```
Sources: [src/afc.c:121-138](), [src/afc.c:140-145]()

### Client Creation Functions

| Function | Description |
|----------|-------------|
| `afc_client_new()` | Creates client from existing service descriptor |
| `afc_client_new_with_service_client()` | Creates client from service_client_t |
| `afc_client_start_service()` | Convenience function that starts service and creates client |
| `afc_client_free()` | Frees client and optionally closes connection |

Sources: [src/afc.c:95-145](), [src/afc.c:147-160]()

### Client Structure

The `afc_client_t` (`struct afc_client_private`) maintains:

- **service_client_t parent**: Underlying service connection for socket I/O
- **AFCPacket *afc_packet**: Pre-allocated packet buffer that grows as needed
- **mutex_t mutex**: Thread safety lock for concurrent operations
- **uint32_t packet_extra**: Extra buffer space beyond base packet size
- **int free_parent**: Whether to free the parent service client on cleanup

Sources: [src/afc.c:95-119](), [src/afc.h:53-59]()

## Packet Dispatch and Reception

AFC operations follow a request-response pattern where the client dispatches a packet and receives a response.

```mermaid
graph TB
    subgraph "Request Dispatch"
        PrepHeader["afc_dispatch_packet()<br/>Set operation, lengths, packet_num"]
        Convert["AFCPacket_to_LE()"]
        SendHeader["service_send() (Header + Data)"]
        SendPayload["service_send() (Payload)"]
    end
    
    subgraph "Response Reception"
        RecvHeader["service_receive() (40-byte Header)"]
        ValidateHeader["Validate AFC_MAGIC & packet_num"]
        RecvData["service_receive() (Inline Data)"]
        RecvRemaining["service_receive() (Loop Payload)"]
        ParseResponse["afc_receive_data()<br/>Parse status/data response"]
    end
    
    PrepHeader --> Convert
    Convert --> SendHeader
    SendHeader --> SendPayload
    SendPayload --> RecvHeader
    
    RecvHeader --> ValidateHeader
    ValidateHeader --> RecvData
    RecvData --> RecvRemaining
    RecvRemaining --> ParseResponse
```
Sources: [src/afc.c:175-232](), [src/afc.c:243-407]()

### afc_dispatch_packet()

The `afc_dispatch_packet()` function handles sending AFC requests:

1. **Increment packet number** to maintain sequence tracking
2. **Set operation code** for the requested command
3. **Calculate lengths**: `entire_length` = header + data + payload, `this_length` = header + data
4. **Convert to little-endian** byte order via `AFCPacket_to_LE()`
5. **Send header and inline data** as a single write via `service_send()`
6. **Send optional payload** as a second write if `payload_length > 0`
7. **Return bytes sent** or error code

Sources: [src/afc.c:175-232](), [src/afc.h:41-45]()

### afc_receive_data()

The `afc_receive_data()` function handles receiving AFC responses:

1. **Receive 40-byte header** via `service_receive()` and validate magic string matches `AFC_MAGIC`
2. **Verify packet number** matches the last sent request packet number
3. **Receive inline data** based on `this_length - 40`
4. **Receive remaining payload** in a loop until `entire_length` is satisfied
5. **Parse response type**:
   - `AFC_OP_STATUS`: Extract error code from first 8 bytes, return as error if non-zero
   - `AFC_OP_DATA`: Data response, return buffer to caller
   - `AFC_OP_FILE_OPEN_RES`: File handle response
   - `AFC_OP_FILE_TELL_RES`: File position response
6. **Return buffer and byte count** to caller

Sources: [src/afc.c:243-407](), [src/afc.h:33-34]()

## File Operations

AFC provides a comprehensive set of file I/O operations similar to standard POSIX file operations.

```mermaid
graph LR
    subgraph "File Lifecycle"
        Open["afc_file_open()"]
        Read["afc_file_read()"]
        Write["afc_file_write()"]
        Seek["afc_file_seek()"]
        Tell["afc_file_tell()"]
        Truncate["afc_file_set_size()"]
        Lock["afc_file_lock()"]
        Close["afc_file_close()"]
    end
    
    Open --> Read
    Open --> Write
    Open --> Seek
    Open --> Tell
    Open --> Truncate
    Open --> Lock
    
    Read --> Close
    Write --> Close
    Seek --> Close
    Tell --> Close
    Truncate --> Close
    Lock --> Close
```
Sources: [src/afc.c:834-1141]()

### File Opening Modes

AFC supports multiple file opening modes defined by `afc_file_mode_t`:

| Mode | Value | Equivalent | Description |
|------|-------|------------|-------------|
| `AFC_FOPEN_RDONLY` | 0x00000001 | `r` | Read-only access (`O_RDONLY`) |
| `AFC_FOPEN_RW` | 0x00000002 | `r+` | Read-write, create if needed (`O_RDWR` \| `O_CREAT`) |
| `AFC_FOPEN_WRONLY` | 0x00000003 | `w` | Write-only, truncate (`O_WRONLY` \| `O_CREAT` \| `O_TRUNC`) |
| `AFC_FOPEN_WR` | 0x00000004 | `w+` | Read-write, truncate (`O_RDWR` \| `O_CREAT` \| `O_TRUNC`) |
| `AFC_FOPEN_APPEND` | 0x00000005 | `a` | Write-only append (`O_WRONLY` \| `O_APPEND` \| `O_CREAT`) |
| `AFC_FOPEN_RDAPPEND` | 0x00000006 | `a+` | Read-write append (`O_RDWR` \| `O_APPEND` \| `O_CREAT`) |

Sources: [include/libimobiledevice/afc.h:72-79]()

### Core File APIs

- `afc_file_open()`: Opens a file with specified mode and returns a file handle via `AFC_OP_FILE_OPEN_RES` [src/afc.c:834-884]().
- `afc_file_read()`: Reads data from an open handle via `AFC_OP_FILE_READ` [src/afc.c:886-940]().
- `afc_file_write()`: Writes data to an open handle via `AFC_OP_FILE_WRITE` [src/afc.c:942-975]().
- `afc_file_close()`: Closes an active file handle via `AFC_OP_FILE_CLOSE` [src/afc.c:977-1006]().
- `afc_file_seek()`: Changes file offset via `AFC_OP_FILE_SEEK` [src/afc.c:1042-1074]().
- `afc_file_tell()`: Retrieves current file position via `AFC_OP_FILE_TELL` [src/afc.c:1076-1109]().
- `afc_file_set_size()`: Truncates an open file via `AFC_OP_FILE_SET_SIZE` [src/afc.c:1111-1141]().

Sources: [src/afc.c:834-1141]()

## File Locking

AFC supports file locking operations using `flock()` semantics through `afc_file_lock()` [src/afc.c:1008-1040]().

### Lock Operations

| Operation | Value | Description |
|-----------|-------|-------------|
| `AFC_LOCK_SH` | 1 \| 4 | Shared lock (read lock) |
| `AFC_LOCK_EX` | 2 \| 4 | Exclusive lock (write lock) |
| `AFC_LOCK_UN` | 8 \| 4 | Unlock |

Sources: [include/libimobiledevice/afc.h:88-92](), [src/afc.c:1008-1040]()

## Directory Operations

AFC provides directory listing and manipulation operations.

```mermaid
graph TB
    ReadDir["afc_read_directory()"]
    MakeDir["afc_make_directory()"]
    RemovePath["afc_remove_path()"]
    RemoveContents["afc_remove_path_and_contents()"]
    RenamePath["afc_rename_path()"]
    
    ReadDir -->|"Returns null-terminated list"| Result1["char**"]
    MakeDir -->|"AFC_OP_MAKE_DIR"| Result2["AFC_E_SUCCESS"]
    RemovePath -->|"AFC_OP_REMOVE_PATH"| Result3["AFC_E_DIR_NOT_EMPTY"]
    RemoveContents -->|"AFC_OP_REMOVE_PATH_AND_CONTENTS"| Result4["AFC_E_SUCCESS"]
    RenamePath -->|"AFC_OP_RENAME_PATH"| Result5["AFC_E_SUCCESS"]
```
Sources: [src/afc.c:512-756](), [src/afc.c:1250-1280]()

### Key Directory APIs

- `afc_read_directory()`: Lists contents of a path into a `char**` array parsed via `make_strings_list()` [src/afc.c:512-554](), [src/afc.c:434-451]().
- `afc_make_directory()`: Creates a new directory [src/afc.c:726-756]().
- `afc_remove_path()`: Deletes a file or empty directory [src/afc.c:654-688]().
- `afc_remove_path_and_contents()`: Recursively deletes path and contents (iOS 6+) [src/afc.c:1250-1280]().
- `afc_rename_path()`: Renames or moves a file or directory [src/afc.c:690-724]().

Sources: [src/afc.c:434-554](), [src/afc.c:654-756](), [src/afc.c:1250-1280]()

## Device and File Information

AFC queries partition storage and file metadata using `afc_get_device_info()` [src/afc.c:556-591](), `afc_get_device_info_plist()` [src/afc.c:593-625](), `afc_get_file_info()` [src/afc.c:758-794](), and `afc_get_file_info_plist()` [src/afc.c:796-832](). Parsed dictionaries are constructed using `make_dictionary()` [src/afc.c:453-495]().

Sources: [src/afc.c:453-625](), [src/afc.c:758-832]()

## Thread Safety

AFC client operations are thread-safe through internal mutex locking and packet buffer management.

```mermaid
graph TB
    Operation["afc_file_read() / afc_file_write()"]
    Lock["afc_lock(client)<br/>mutex_lock(&client->mutex)"]
    CheckBuf["_afc_check_packet_buffer()"]
    Dispatch["afc_dispatch_packet()"]
    Receive["afc_receive_data()"]
    Unlock["afc_unlock(client)<br/>mutex_unlock(&client->mutex)"]
    
    Operation --> Lock
    Lock --> CheckBuf
    CheckBuf --> Dispatch
    Dispatch --> Receive
    Receive --> Unlock
```
Sources: [src/afc.c:45-60](), [src/afc.c:497-508]()

### Mutex and Buffer Management

- `afc_lock()` and `afc_unlock()` wrap critical sections using `mutex_lock()` and `mutex_unlock()` [src/afc.c:45-60]().
- `_afc_check_packet_buffer()` dynamically reallocates `client->afc_packet` when larger payloads are needed [src/afc.c:497-508]().

Sources: [src/afc.c:45-60](), [src/afc.c:497-508]()

## Memory Management

- `afc_dictionary_free()` deallocates string arrays and individual items [src/afc.c:1282-1295]().
- `afc_client_free()` releases client packets, destroys the mutex, and frees the parent service client if requested [src/afc.c:147-160]().

Sources: [src/afc.c:147-160](), [src/afc.c:1282-1295]()

---

# Page: Application Management

# Application Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/libimobiledevice/house_arrest.h](include/libimobiledevice/house_arrest.h)
- [include/libimobiledevice/installation_proxy.h](include/libimobiledevice/installation_proxy.h)
- [include/libimobiledevice/misagent.h](include/libimobiledevice/misagent.h)
- [include/libimobiledevice/screenshotr.h](include/libimobiledevice/screenshotr.h)
- [src/house_arrest.c](src/house_arrest.c)
- [src/installation_proxy.c](src/installation_proxy.c)
- [src/misagent.c](src/misagent.c)
- [src/notification_proxy.c](src/notification_proxy.c)
- [src/sbservices.c](src/sbservices.c)

</details>



This document details the application management capabilities in libimobiledevice through four specialized services: `installation_proxy` for application lifecycle operations, `house_arrest` for sandboxed file access within applications, `misagent` for managing provisioning profiles, and `sbservices` for SpringBoard interaction (such as icon layout and app icon retrieval).

Sources: [include/libimobiledevice/installation_proxy.h:37](), [include/libimobiledevice/house_arrest.h:36](), [include/libimobiledevice/misagent.h:35]()

## Overview of Application Management Services

libimobiledevice provides four complementary services for application management:

| Service | Service Name | Client Type | Purpose |
|---------|-------------|-------------|---------|
| **installation_proxy** | `com.apple.mobile.installation_proxy` | `instproxy_client_t` | Install, uninstall, upgrade, browse, and query applications |
| **house_arrest** | `com.apple.mobile.house_arrest` | `house_arrest_client_t` | Access sandboxed file systems within application containers |
| **misagent** | `com.apple.misagent` | `misagent_client_t` | Manage provisioning profiles required for app installation and signing |
| **sbservices** | `com.apple.springboardservices` | `sbservices_client_t` | Query and modify SpringBoard icon states and retrieve icon PNG data |

### Service Architecture and Code Entity Mapping

```mermaid
graph TB
    subgraph "Client API Layer"
        IPC["instproxy_client_t<br/>src/installation_proxy.c"]
        HAC["house_arrest_client_t<br/>src/house_arrest.c"]
        MAC["misagent_client_t<br/>src/misagent.c"]
        SBC["sbservices_client_t<br/>src/sbservices.c"]
    end
    
    subgraph "Core Service Protocol Layer"
        PLS["property_list_service_client_t<br/>src/property_list_service.c"]
        AFC["afc_client_t<br/>src/afc.c"]
    end
    
    subgraph "iOS Device Daemons"
        IPD["com.apple.mobile.installation_proxy"]
        HAD["com.apple.mobile.house_arrest"]
        MAD["com.apple.misagent"]
        SBD["com.apple.springboardservices"]
    end
    
    IPC --> PLS
    HAC --> PLS
    MAC --> PLS
    SBC --> PLS
    
    HAC -.->|afc_client_new_from_house_arrest_client| AFC
    
    PLS --> IPD
    PLS --> HAD
    PLS --> MAD
    PLS --> SBD
    AFC --> HAD
```

Sources: [src/installation_proxy.c:1-50](), [src/house_arrest.c:34-79](), [src/misagent.c:96-110](), [src/sbservices.c:86-100]()

## Installation Proxy Service (`installation_proxy`)

The `installation_proxy` service (`INSTPROXY_SERVICE_NAME`) manages the complete application lifecycle on iOS devices, translating plist commands into device actions.

### Core Operations and Functions

| Operation | API Function | Description |
|-----------|--------------|-------------|
| Client Init | `instproxy_client_new()` / `instproxy_client_start_service()` | Connect to the installation proxy service |
| Browse | `instproxy_browse()` | List installed applications with options |
| Lookup | `instproxy_lookup()` | Query metadata for specific bundle identifiers |
| Install | `instproxy_install()` | Install application package from path |
| Upgrade | `instproxy_upgrade()` | Upgrade an existing application package |
| Uninstall | `instproxy_uninstall()` | Remove application by bundle identifier |
| Archive | `instproxy_archive()` | Create archive of an application |
| Restore | `instproxy_restore()` | Restore an archived application |

Sources: [include/libimobiledevice/installation_proxy.h:120-373](), [src/installation_proxy.c:64-187]()

### Status Handling and Error Mapping

The function `instproxy_strtoerr()` maps native string error identifiers returned by iOS (e.g., `AlreadyArchived`, `ApplicationAlreadyInstalled`, `ApplicationSandboxFailed`) to typed `instproxy_error_t` codes.

```mermaid
sequenceDiagram
    participant App as "Client Application"
    participant IPAPI as "installation_proxy API"
    participant Dev as "iOS Device Daemon"
    
    App->>IPAPI: instproxy_install(client, pkg_path, options, cb, user_data)
    IPAPI->>Dev: Send XML/Binary Plist Command (Install)
    loop Progress / Status Loop
        Dev-->>IPAPI: Send Status Plist (PercentComplete, Status)
        IPAPI->>App: Invoke instproxy_status_cb_t callback
    end
    Dev-->>IPAPI: Final Status Response
    IPAPI-->>App: Return instproxy_error_t result
```

Sources: [src/installation_proxy.c:64-187](), [include/libimobiledevice/installation_proxy.h:40-109]()

## House Arrest Service (`house_arrest`)

The `house_arrest` service (`HOUSE_ARREST_SERVICE_NAME`) enables access to the sandboxed file containers of installed applications (such as documents or container directories) by establishing a secure communication tunnel that can be transparently converted into an AFC (Apple File Conduit) client session.

### Key Functions and Data Structures

- `house_arrest_client_new()` / `house_arrest_client_start_service()`: Initialize and start the service.
- `house_arrest_send_command()`: Sends a command (`VendContainer` or `VendDocuments`) along with an application identifier (`Identifier`).
- `house_arrest_get_result()`: Retrieves the response plist indicating success or failure.
- `afc_client_new_from_house_arrest_client()`: Switches the client mode from `HOUSE_ARREST_CLIENT_MODE_NORMAL` to `HOUSE_ARREST_CLIENT_MODE_AFC` and instantiates an `afc_client_t` over the underlying connection.

```mermaid
graph TB
    subgraph "Code Entity Space: house_arrest.c"
        HAC_NEW["house_arrest_client_new()"]
        SEND_CMD["house_arrest_send_command()"]
        GET_RES["house_arrest_get_result()"]
        AFC_CONV["afc_client_new_from_house_arrest_client()"]
    end
    
    subgraph "Operations Flow"
        S1["1. Connect & Start Service"] --> S2["2. Send VendDocuments / VendContainer"]
        S2 --> S3["3. Receive Status Response"]
        S3 --> S4["4. Transition to AFC Client Session"]
    end
    
    HAC_NEW --> S1
    SEND_CMD --> S2
    GET_RES --> S3
    AFC_CONV --> S4
```

Sources: [src/house_arrest.c:65-167](), [include/libimobiledevice/house_arrest.h:64-160]()

## Misagent Service (`misagent`)

The `misagent` service (`MISAGENT_SERVICE_NAME`) manages provisioning profiles (`.mobileprovision`) on iOS devices, allowing developers to install, list, and remove provisioning profiles required for running debug builds and non-App Store applications.

### Key Functions and Implementation

- `misagent_client_new()` / `misagent_client_start_service()`: Establish client connection.
- `misagent_install()`: Sends an `Install` message containing the profile data (`PLIST_DATA`) and `ProfileType` set to `Provisioning`.
- `misagent_copy()`: Retrieves installed provisioning profiles for iOS 9.2.1 or below.
- `misagent_copy_all()`: Retrieves all installed provisioning profiles for iOS 9.3 or higher.
- `misagent_remove()`: Removes a provisioning profile by its UUID `profileID`.
- `misagent_check_result()`: Internal validator that inspects the `Status` integer in the response dictionary.

```mermaid
sequenceDiagram
    participant Client as "Client Application"
    participant MisAPI as "misagent_client_t (src/misagent.c)"
    participant Dev as "com.apple.misagent Daemon"
    
    Client->>MisAPI: misagent_install(client, profile_plist_data)
    MisAPI->>Dev: Send XML Plist (MessageType: Install, ProfileType: Provisioning, Profile: data)
    Dev-->>MisAPI: Return Response Plist (Status: 0)
    MisAPI->>MisAPI: misagent_check_result() parses status
    MisAPI-->>Client: Return MISAGENT_E_SUCCESS
    
    Client->>MisAPI: misagent_copy_all(client, &profiles_array)
    MisAPI->>Dev: Send XML Plist (MessageType: Copy, ProfileType: Provisioning)
    Dev-->>MisAPI: Return Response Plist (Status: 0, Payload: array)
    MisAPI-->>Client: Return profiles array
```

Sources: [src/misagent.c:48-218](), [include/libimobiledevice/misagent.h:63-162]()

## SpringBoard Services (`sbservices`)

The `sbservices` service (`SBSERVICES_SERVICE_NAME`) interacts with SpringBoard (`com.apple.springboardservices`) to query and modify application icon layouts, retrieve icon PNG images, and manage home screen geometry.

### Key Functions and Implementation

- `sbservices_client_new()` / `sbservices_client_start_service()`: Initialize the client.
- `sbservices_get_icon_state()`: Sends a `getIconState` command with an optional `formatVersion` parameter and returns the device's icon state plist.
- `sbservices_set_icon_state()`: Sends an `setIconState` command to update the SpringBoard icon arrangement.
- `sbservices_get_icon_pngdata()`: Requests the PNG icon data for a given `bundleId` using the `getIconPNGData` command.

```mermaid
graph TB
    subgraph "Code Entity Space: sbservices.c"
        SBS_NEW["sbservices_client_new()"]
        GET_STATE["sbservices_get_icon_state()"]
        SET_STATE["sbservices_set_icon_state()"]
        GET_ICON["sbservices_get_icon_pngdata()"]
    end
    
    subgraph "Operations Flow"
        O1["Connect & Start sbservices"] --> O2["Send getIconState / setIconState / getIconPNGData"]
        O2 --> O3["Exchange Binary Plist via property_list_service"]
        O3 --> O4["Return Plist State or Raw PNG Data Buffer"]
    end
    
    SBS_NEW --> O1
    GET_STATE --> O2
    SET_STATE --> O2
    GET_ICON --> O2
    O2 --> O3
    O3 --> O4
```

Sources: [src/sbservices.c:86-220](), [include/libimobiledevice/sbservices.h]()

---

# Page: Backup, Sync and Restore

# Backup, Sync and Restore

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/libimobiledevice/mobilebackup.h](include/libimobiledevice/mobilebackup.h)
- [include/libimobiledevice/mobilebackup2.h](include/libimobiledevice/mobilebackup2.h)
- [include/libimobiledevice/mobilesync.h](include/libimobiledevice/mobilesync.h)
- [include/libimobiledevice/restore.h](include/libimobiledevice/restore.h)
- [src/mobilebackup.c](src/mobilebackup.c)
- [src/mobilebackup.h](src/mobilebackup.h)
- [src/mobilebackup2.c](src/mobilebackup2.c)
- [src/mobilebackup2.h](src/mobilebackup2.h)
- [src/mobilesync.c](src/mobilesync.c)
- [src/restore.c](src/restore.c)
- [src/restore.h](src/restore.h)

</details>



This document provides a comprehensive technical overview of the backup, synchronization, and restore functionality in `libimobiledevice`. It details the architecture, protocol implementations, and APIs used for interacting with iOS data services: `MobileBackup`, `MobileBackup2`, `MobileSync`, and the restore daemon (`restored`).

## Architecture and Service Overview

The backup, sync, and restore subsystem relies on distinct Apple service daemons running on the iOS device, bridged via `lockdownd` service startup routines and managed by dedicated client structures in the library.

```mermaid
graph TD
    subgraph "Code Entity Space"
        idev[("idevice_t")]
        lock[("lockdownd_client_t")]
        mb2Client[("mobilebackup2_client_t")]
        msyncClient[("mobilesync_client_t")]
        restClient[("restored_client_t")]
    end

    subgraph "Device Service Names"
        s1["com.apple.mobilebackup2"]
        s2["com.apple.mobilesync"]
        s3["com.apple.mobile.restored"]
    end

    idev --> lock
    lock -->|mobilebackup2_client_start_service| mb2Client
    lock -->|mobilesync_client_start_service| msyncClient
    lock -->|restored_client_new| restClient

    mb2Client -.->|communicates with| s1
    msyncClient -.->|communicates with| s2
    restClient -.->|communicates with| s3
```
Sources: [src/mobilebackup2.c:71-104](). [src/mobilesync.c:74-109](). [src/restore.c:114-140]().

### Service Breakdown

1. **`MobileBackup` (`com.apple.mobilebackup`)**: Legacy backup service used primarily on iOS 3 and earlier versions. Wraps the device link protocol. Defined in `[include/libimobiledevice/mobilebackup.h:35-52]()`.
2. **`MobileBackup2` (`com.apple.mobilebackup2`)**: Modern backup service introduced in iOS 4+ supporting encrypted backups, raw stream chunks, and improved performance. Implemented via `[src/mobilebackup2.c:71-117]()`.
3. **`MobileSync` (`com.apple.mobilesync`)**: Handles data class synchronization (calendars, contacts, notes) between the host and the device using anchors and versioning. Implemented via `[src/mobilesync.c:74-119]()`.
4. **`restored` (`com.apple.mobile.restored`)**: Operates when the device is in restore mode or handling low-level OS restore/reboot operations. Implemented via `[src/restore.c:114-237]()`.

---

## MobileBackup and MobileBackup2 Protocols

Both `MobileBackup` and `MobileBackup2` sit on top of the underlying `device_link_service` abstraction layer, which standardizes property list and binary data exchanges.

```mermaid
sequenceDiagram
    participant Host as Host Application
    participant MB2 as mobilebackup2_client_t
    participant DL as device_link_service
    participant Dev as iOS Device

    Host->>MB2: mobilebackup2_client_start_service()
    MB2->>DL: device_link_service_client_new()
    MB2->>Dev: version_exchange(400, 0)
    Dev-->>MB2: Version OK
    
    Host->>MB2: mobilebackup2_send_message("Backup", options)
    MB2->>DL: device_link_service_send_process_message()
    DL->>Dev: Transmit plist
    
    Dev-->>DL: Send response message
    DL-->>MB2: mobilebackup2_receive_message()
    MB2-->>Host: Return message plist
```
Sources: [src/mobilebackup2.c:71-117](). [src/mobilebackup2.c:119-194]().

### Version Exchange and Initialization

Clients must perform a version handshake immediately after connecting to the service port provided by `lockdownd`.
- `MobileBackup` initializes with version `100.0` [src/mobilebackup.c:35-97]().
- `MobileBackup2` initializes with version `400.0` [src/mobilebackup2.c:33-97]().

---

## MobileSync and Data Synchronization

`MobileSync` coordinates PIM (Personal Information Management) data classes. Synchronization sessions rely on anchor strings and data class versions to decide whether a fast-sync, slow-sync, or reset-sync is required.

```mermaid
graph TD
    subgraph "MobileSync Workflow"
        start["mobilesync_client_start_service"] --> clientInit["mobilesync_client_new"]
        clientInit --> syncReq["mobilesync_start(...)"]
        syncReq --> checkType{"Evaluate sync_type_t"}
        
        checkType -->|MOBILESYNC_SYNC_TYPE_FAST| fast["Delta Sync (Changes since anchor)"]
        checkType -->|MOBILESYNC_SYNC_TYPE_SLOW| slow["Full Sync (All items sent)"]
        checkType -->|MOBILESYNC_SYNC_TYPE_RESET| reset["Reset Sync (Clear & Resend)"]
    end
```
Sources: [src/mobilesync.c:74-200](). [include/libimobiledevice/mobilesync.h:57-61]().

### Sync Types

The synchronization protocol classifies sessions into three distinct types (`mobilesync_sync_type_t`):
- `MOBILESYNC_SYNC_TYPE_FAST`: Only transmits modifications made since the previous computer/device anchor match `[include/libimobiledevice/mobilesync.h:58]().`
- `MOBILESYNC_SYNC_TYPE_SLOW`: Requires full evaluation of records because anchors did not match cleanly `[include/libimobiledevice/mobilesync.h:59]().`
- `MOBILESYNC_SYNC_TYPE_RESET`: Forces the computer to clear state and re-transmit all records `[include/libimobiledevice/mobilesync.h:60]().`

---

## Backup Files, Manifests, and Metadata

Backups generated via `MobileBackup2` store data files alongside metadata files in an encrypted or unencrypted directory structure on the host file system.

- **`Info.plist`**: Contains device-specific properties including UDID, serial number, device name, and product version.
- **`Status.plist`**: Records backup state, success flags, and backup version identifiers.
- **`Manifest.plist`**: Indexes every backed-up file, detailing relative paths, domains, file ownership, access permissions, and cryptographic hashes.
- **`*.mddata`**: Raw binary data files containing the contents of backed-up paths.
- **`*.mdinfo`**: Property list containing metadata parameters associated with each `.mddata` file.

Sources: [src/mobilebackup2.c:119-149]()

---

## Restore Operations and Restored Service

The `restored` service (`com.apple.mobile.restored`) manages device firmware flashing, baseband updates, and user data restores when in recovery/restore mode.

```mermaid
sequenceDiagram
    participant App as Host Application
    participant RC as restored_client_t
    participant Dev as iOS Device (restored)

    App->>RC: restored_client_new(device, &client, label)
    RC->>Dev: Connect to com.apple.mobile.restored
    App->>RC: restored_query_type(client, &type, &version)
    Dev-->>RC: Returns "Restore" and version
    
    App->>RC: restored_start_restore(client, options, version)
    Dev-->>RC: Acknowledge & enter restore streaming
    
    Note over App,Dev: Firmware / Backup chunk streaming
    
    App->>RC: restored_reboot(client)
    Dev-->>RC: Reboots device
```
Sources: [src/restore.c:114-166](). [src/restore.c:168-225]().

### Restore Flags and Options

When executing a restore via `MobileBackup`/`MobileBackup2`, several flags can be passed to dictate device behavior:
- `MB_RESTORE_NOTIFY_SPRINGBOARD`: Triggers SpringBoard to display a restore progress screen `[include/libimobiledevice/mobilebackup.h:55]()`.
- `MB_RESTORE_PRESERVE_SETTINGS`: Prevents overwriting existing system configuration settings `[include/libimobiledevice/mobilebackup.h:56]()`.
- `MB_RESTORE_PRESERVE_CAMERA_ROLL`: Skips overwriting user photos stored in the camera roll `[include/libimobiledevice/mobilebackup.h:57]()`.

---

## API Reference and Error Codes

Each service defines specific error enumerations mapped from underlying transport and property list layers.

### Error Mapping Table

| Subsystem | Error Enum Type | Success Code | Common Error Codes |
|---|---|---|---|
| **MobileBackup** | `mobilebackup_error_t` | `MOBILEBACKUP_E_SUCCESS` (0) | `_INVALID_ARG` (-1), `_PLIST_ERROR` (-2), `_MUX_ERROR` (-3) |
| **MobileBackup2** | `mobilebackup2_error_t` | `MOBILEBACKUP2_E_SUCCESS` (0) | `_BAD_VERSION` (-6), `_REPLY_NOT_OK` (-7) |
| **MobileSync** | `mobilesync_error_t` | `MOBILESYNC_E_SUCCESS` (0) | `_SYNC_REFUSED` (-7), `_CANCELLED` (-8) |
| **Restore** | `restored_error_t` | `RESTORE_E_SUCCESS` (0) | `_NOT_ENOUGH_DATA` (-4), `_RECEIVE_TIMEOUT` (-5) |

Sources: [include/libimobiledevice/mobilebackup.h:38-48](). [include/libimobiledevice/mobilebackup2.h:38-49](). [include/libimobiledevice/mobilesync.h:41-54](). [include/libimobiledevice/restore.h:34-43]().

---

# Page: Debugging Services

# Debugging Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/libimobiledevice/debugserver.h](include/libimobiledevice/debugserver.h)
- [src/debugserver.c](src/debugserver.c)
- [src/debugserver.h](src/debugserver.h)
- [tools/idevicedebug.c](tools/idevicedebug.c)

</details>



## Purpose and Scope

This document describes the **debugserver service** (`com.apple.debugserver`) in libimobiledevice, which implements the GDB remote protocol for debugging iOS applications. The debugserver service enables developers to launch applications with specified arguments and environment variables, control execution, and receive output from running applications.

For information about the command-line tool that uses this service, see [Debugging Tools](#4.3).

Sources: [include/libimobiledevice/debugserver.h:1-272](), [src/debugserver.c:1-657]()

---

## Service Overview

The debugserver service provides application-level debugging capabilities through a text-based protocol compatible with GDB and LLDB debuggers. The service must be started through lockdownd and requires the **Developer Disk Image** to be mounted on the device before use.

### Service Identifiers

| Service Name | Purpose |
|--------------|---------|
| `com.apple.debugserver` | Standard debugserver service |
| `com.apple.debugserver.DVTSecureSocketProxy` | Secure variant with SSL/TLS |

The client attempts to connect to the secure variant first, falling back to the standard service if unavailable.

Sources: [include/libimobiledevice/debugserver.h:33-36](), [src/debugserver.c:101-110]()

### Prerequisites

Before using debugserver, the following conditions must be met:

1. Device must be paired and a lockdown session established
2. Developer Disk Image must be mounted using `ideviceimagemounter`
3. Application to be debugged must be installed on the device
4. Application bundle identifier and executable path must be known

Sources: [tools/idevicedebug.c:389-396]()

---

## GDB Remote Protocol

The debugserver service implements a subset of the **GDB Remote Serial Protocol**, a text-based request-response protocol originally designed for remote debugging. Commands and responses are encoded in ASCII with hexadecimal encoding for binary data.

### Protocol Packet Format

```
$<command>#<checksum>
```

- **`$`** - Packet start delimiter
- **`<command>`** - Command name and hex-encoded arguments
- **`#`** - Checksum delimiter
- **`<checksum>`** - Two-digit hex checksum (sum of command bytes)

```mermaid
graph LR
    subgraph "Packet Structure"
        START["$ (start)"]
        COMMAND["Command + Args<br/>(hex-encoded)"]
        DELIM["# (delimiter)"]
        CHECK["XX<br/>(checksum)"]
    end
    
    START --> COMMAND
    COMMAND --> DELIM
    DELIM --> CHECK
```

**Diagram: GDB Remote Protocol Packet Structure**

Sources: [src/debugserver.c:307-339](), [src/debugserver.h:29]()

### Checksum Calculation

The checksum is an 8-bit sum of all bytes in the command portion, encoded as two hexadecimal characters:

```
checksum = sum(command_bytes) & 0xFF
```

The `debugserver_get_checksum_for_buffer` function implements this calculation, and `debugserver_response_is_checksum_valid` validates received checksums.

Sources: [src/debugserver.c:247-276]()

### ACK/NACK Mode

The protocol supports two acknowledgment modes:

| Mode | Behavior |
|------|----------|
| **ACK Mode** (default) | Client sends `+` after valid packet, `-` after invalid packet |
| **NoACK Mode** | Acknowledgments disabled for faster communication |

NoACK mode is enabled by sending the `QStartNoAckMode` command. The client tracks the current mode in the `noack_mode` field.

Sources: [src/debugserver.h:31-36](), [src/debugserver.c:353-363](), [src/debugserver.c:547-550]()

---

## Client Architecture

### Core Data Structures

```mermaid
graph TB
    subgraph "debugserver_client_private"
        PARENT["service_client_t parent<br/>(base communication)"]
        NOACK["int noack_mode<br/>(ACK protocol state)"]
        CANCEL["int (*cancel_receive)()<br/>(cancellation callback)"]
        TIMEOUT["int receive_loop_timeout<br/>(polling interval in ms)"]
    end
    
    subgraph "debugserver_command_private"
        NAME["char* name<br/>(command name)"]
        ARGC["int argc<br/>(argument count)"]
        ARGV["char** argv<br/>(argument array)"]
    end
    
    PARENT -.inherits.-> SERVICE["service_client_t<br/>(socket layer)"]
```

**Diagram: debugserver Client Structures**

Sources: [src/debugserver.h:31-42]()

### Client Lifecycle

```mermaid
sequenceDiagram
    participant App as Application
    participant Client as debugserver_client_t
    participant Service as service_client_t
    participant Device as iOS Device
    
    App->>Client: debugserver_client_start_service()
    Client->>Device: Start secure service<br/>(com.apple.debugserver.DVTSecureSocketProxy)
    
    alt Secure service available
        Device-->>Client: Service descriptor
    else Fallback to standard
        Client->>Device: Start standard service<br/>(com.apple.debugserver)
        Device-->>Client: Service descriptor
    end
    
    Client->>Service: service_client_new()
    Service-->>Client: Initialized
    
    Client-->>App: debugserver_client_t handle
    
    Note over Client: Client ready for commands
    
    App->>Client: debugserver_client_send_command()
    Client->>Device: Formatted packet with checksum
    Device-->>Client: ACK + response packet
    Client-->>App: Parsed response
    
    App->>Client: debugserver_client_free()
    Client->>Service: service_client_free()
```

**Diagram: debugserver Client Lifecycle**

Sources: [src/debugserver.c:67-110](), [src/debugserver.c:112-122]()

---

## Command Construction and Encoding

### Command Object Creation

Commands are created using `debugserver_command_new`, which takes a command name and optional arguments:

```c
debugserver_command_t command;
char* args[] = {"arg1", "arg2"};
debugserver_command_new("CommandName", 2, args, &command);
```

The command structure stores the name and arguments separately. Arguments are later hex-encoded before transmission.

Sources: [src/debugserver.c:175-198](), [include/libimobiledevice/debugserver.h:228-238]()

### Hex Encoding

Binary data and arguments are hex-encoded before transmission:

| Function | Purpose |
|----------|---------|
| `debugserver_encode_string` | Converts ASCII string to hex (each byte → 2 hex chars) |
| `debugserver_decode_string` | Converts hex back to ASCII |
| `DEBUGSERVER_HEX_ENCODE_FIRST_BYTE` | Extracts high nibble |
| `DEBUGSERVER_HEX_ENCODE_SECOND_BYTE` | Extracts low nibble |

Example: `"Hello"` → `48656C6C6F`

Sources: [src/debugserver.c:224-305](), [include/libimobiledevice/debugserver.h:251-266]()

### Command Formatting

The `debugserver_format_command` function assembles the complete packet:

```mermaid
graph LR
    NAME["Command Name"]
    ARGS["Arguments<br/>(raw)"]
    HEX["Hex Encoded<br/>Arguments"]
    CONCAT["Concatenated<br/>String"]
    CKSUM["Calculated<br/>Checksum"]
    PACKET["$command#XX"]
    
    NAME --> CONCAT
    ARGS --> HEX
    HEX --> CONCAT
    CONCAT --> CKSUM
    CONCAT --> PACKET
    CKSUM --> PACKET
```

**Diagram: Command Formatting Pipeline**

Sources: [src/debugserver.c:307-339]()

---

## Common Commands

The debugserver protocol defines numerous commands. Key commands used by idevicedebug:

| Command | Purpose | Arguments |
|---------|---------|-----------|
| `QSetLogging` | Enable debug logging | Bitmask (e.g., `bitmask=LOG_ALL`) |
| `QSetMaxPacketSize` | Set maximum packet size | Decimal size (e.g., `1024`) |
| `QSetWorkingDir` | Set working directory | Hex-encoded path |
| `QEnvironmentHexEncoded` | Set environment variable | Hex-encoded `KEY=VALUE` |
| `A` | Set argv for launch | Custom format: `,len,idx,hexdata...` |
| `qLaunchSuccess` | Query launch status | None |
| `Hc` | Set thread for operations | Thread ID (e.g., `Hc0` for all threads) |
| `c` | Continue execution | None |
| `k` | Kill process | None |
| `D` | Detach from process | None |

Sources: [tools/idevicedebug.c:408-593](), [src/debugserver.c:562-657]()

### Special Command: Set argv

The `A` command has a custom format for setting application arguments:

```
A,<hexlen>,<index>,<hexdata>,<hexlen>,<index>,<hexdata>,...
```

The `debugserver_client_set_argv` function constructs this format, where:
- `hexlen` = length of hex-encoded argument (2 × string length)
- `index` = argument index (0-based)
- `hexdata` = hex-encoded argument value

Sources: [src/debugserver.c:581-657]()

---

## Response Handling

### Response Format

Responses follow similar packet format: `$<response>#<checksum>`

The client parses responses in `debugserver_client_receive_response`:

1. Wait for ACK (`+`) if in ACK mode
2. Wait for packet start (`$`)
3. Read until checksum delimiter (`#`)
4. Read 2-byte checksum
5. Validate checksum
6. Send ACK/NACK based on validation

Sources: [src/debugserver.c:395-504]()

### Response Types

| Prefix | Meaning | Example |
|--------|---------|---------|
| `OK` | Success | Command executed successfully |
| `O` | Output | `O48656C6C6F` (stdout/stderr, hex-encoded) |
| `E` | Error | `ENN` where NN is error code |
| `T` | Thread stopped | Thread stopped with signal/trap |
| `W` | Exit status | `WXX` where XX is exit code |
| `X` | Exit signal | `XXX` where XX is signal number |

The `debugserver_client_handle_response` function in idevicedebug interprets these response codes and takes appropriate action (printing output, setting exit status, etc.).

Sources: [tools/idevicedebug.c:118-176]()

---

## Application Launch Workflow

The following diagram shows the complete workflow for launching and debugging an application:

```mermaid
sequenceDiagram
    participant Tool as idevicedebug
    participant Lockdown as lockdownd_client
    participant InstProxy as instproxy_client
    participant DebugSrv as debugserver_client
    participant Device as iOS Device
    
    Tool->>Lockdown: lockdownd_client_new_with_handshake()
    Lockdown-->>Tool: Session established
    
    Tool->>InstProxy: instproxy_client_start_service()
    Tool->>InstProxy: instproxy_client_get_path_for_bundle_identifier()
    InstProxy-->>Tool: App executable path
    
    Tool->>InstProxy: Get Container path
    InstProxy-->>Tool: Working directory
    
    Tool->>DebugSrv: debugserver_client_start_service()
    Note over DebugSrv: Requires Developer Disk Image
    DebugSrv-->>Tool: debugserver_client_t
    
    Tool->>DebugSrv: debugserver_client_set_receive_params()<br/>(set timeout & cancel callback)
    
    Tool->>DebugSrv: Send QSetLogging (optional)
    Tool->>DebugSrv: Send QSetMaxPacketSize:1024
    Tool->>DebugSrv: Send QSetWorkingDir:<container_path>
    
    loop For each environment variable
        Tool->>DebugSrv: Send QEnvironmentHexEncoded:<KEY=VALUE>
    end
    
    Tool->>DebugSrv: debugserver_client_set_argv()<br/>(app path + arguments)
    
    Tool->>DebugSrv: Send qLaunchSuccess
    DebugSrv-->>Tool: OK (or error)
    
    alt Run command
        Tool->>DebugSrv: Send Hc0 (set thread)
        Tool->>DebugSrv: Send c (continue)
        
        loop Until quit or process exits
            DebugSrv-->>Tool: Response packets (O/T/W/X/E)
            Tool->>Tool: debugserver_client_handle_response()
            Note over Tool: Print output, check exit status
        end
        
        Tool->>DebugSrv: Send \x03 (interrupt)
        Tool->>DebugSrv: Send k (kill)
    else Kill command
        Tool->>DebugSrv: Send k (kill immediately)
    else Detach command
        Tool->>DebugSrv: Send D (detach, keep running)
    end
    
    Tool->>DebugSrv: debugserver_client_free()
```

**Diagram: Application Launch and Debug Workflow**

Sources: [tools/idevicedebug.c:204-625]()

### Workflow Steps

1. **Device Connection**: Connect to device via `idevice_new_with_options`
2. **App Information Retrieval**: Use `instproxy_client` to get:
   - Executable path via `instproxy_client_get_path_for_bundle_identifier`
   - Container path (working directory) from app metadata
3. **Debugserver Connection**: Start debugserver service (requires mounted Developer Disk Image)
4. **Configuration**: Set up debugging environment:
   - Logging bitmask (if debug mode enabled)
   - Maximum packet size
   - Working directory
   - Environment variables
   - Application arguments (argv)
5. **Launch Verification**: Query launch success with `qLaunchSuccess`
6. **Execution Control**:
   - **Run**: Set thread context, continue execution, monitor output
   - **Kill**: Send kill command immediately
   - **Detach**: Detach debugger, leave app running
7. **Cleanup**: Free debugserver client and device handle

Sources: [tools/idevicedebug.c:350-625]()

---

## Receive Loop and Cancellation

The debugserver client supports cancellable receive operations through a callback mechanism:

```mermaid
graph TB
    START["debugserver_client_receive()"]
    RECV["debugserver_client_receive_with_timeout()"]
    TIMEOUT{"Timeout?"}
    CANCEL{"cancel_receive<br/>callback set?"}
    SHOULD_CANCEL{"cancel_receive()<br/>returns true?"}
    RETURN_SUCCESS["Return success<br/>with data"]
    RETURN_TIMEOUT["Return timeout"]
    
    START --> RECV
    RECV --> TIMEOUT
    TIMEOUT -->|No| RETURN_SUCCESS
    TIMEOUT -->|Yes| CANCEL
    CANCEL -->|No| RECV
    CANCEL -->|Yes| SHOULD_CANCEL
    SHOULD_CANCEL -->|No| RECV
    SHOULD_CANCEL -->|Yes| RETURN_TIMEOUT
```

**Diagram: Receive Loop with Cancellation**

The `debugserver_client_set_receive_params` function configures:
- **`cancel_receive`**: Function pointer checked periodically to determine if receive should be cancelled
- **`receive_loop_timeout`**: Timeout in milliseconds between cancellation checks

This allows the tool to respond to signals (e.g., Ctrl+C) while waiting for debugserver responses.

Sources: [src/debugserver.c:165-173](), [src/debugserver.c:365-376](), [tools/idevicedebug.c:59-69]()

---

## API Reference

### Client Management

| Function | Description |
|----------|-------------|
| `debugserver_client_new` | Create client from service descriptor |
| `debugserver_client_start_service` | Start service and create client in one call |
| `debugserver_client_free` | Disconnect and free client |

Sources: [include/libimobiledevice/debugserver.h:69-95]()

### Communication

| Function | Description |
|----------|-------------|
| `debugserver_client_send` | Send raw data |
| `debugserver_client_receive` | Receive raw data (blocking with timeout loop) |
| `debugserver_client_receive_with_timeout` | Receive with explicit timeout |
| `debugserver_client_send_command` | Send formatted command and receive response |
| `debugserver_client_receive_response` | Receive and parse response packet |

Sources: [include/libimobiledevice/debugserver.h:97-167]()

### Configuration

| Function | Description |
|----------|-------------|
| `debugserver_client_set_ack_mode` | Enable/disable ACK protocol handling |
| `debugserver_client_set_receive_params` | Set cancellation callback and timeout |
| `debugserver_client_set_argv` | Set application arguments for launch |
| `debugserver_client_set_environment_hex_encoded` | Set environment variable |

Sources: [include/libimobiledevice/debugserver.h:169-225]()

### Command Construction

| Function | Description |
|----------|-------------|
| `debugserver_command_new` | Create command object |
| `debugserver_command_free` | Free command object |
| `debugserver_encode_string` | Hex-encode string |
| `debugserver_decode_string` | Decode hex string |

Sources: [include/libimobiledevice/debugserver.h:228-266]()

---

## Error Codes

The `debugserver_error_t` enumeration defines the following error codes:

| Error Code | Value | Description |
|------------|-------|-------------|
| `DEBUGSERVER_E_SUCCESS` | 0 | Operation successful |
| `DEBUGSERVER_E_INVALID_ARG` | -1 | Invalid argument passed |
| `DEBUGSERVER_E_MUX_ERROR` | -2 | USB multiplexer error |
| `DEBUGSERVER_E_SSL_ERROR` | -3 | SSL/TLS error |
| `DEBUGSERVER_E_RESPONSE_ERROR` | -4 | Invalid response or checksum mismatch |
| `DEBUGSERVER_E_TIMEOUT` | -5 | Operation timed out |
| `DEBUGSERVER_E_UNKNOWN_ERROR` | -256 | Unknown error |

The `debugserver_error` function converts `service_error_t` codes to `debugserver_error_t` codes for consistent error reporting.

Sources: [include/libimobiledevice/debugserver.h:39-47](), [src/debugserver.c:48-65]()

---

## Implementation Notes

### SSL/TLS Handling

When using the secure service variant (`com.apple.debugserver.DVTSecureSocketProxy`), the client automatically disables SSL bypass:

```c
if (service->identifier && (strcmp(service->identifier, DEBUGSERVER_SECURE_SERVICE_NAME) != 0)) {
    service_disable_bypass_ssl(parent, 1);
}
```

This ensures encrypted communication when the secure service is in use.

Sources: [src/debugserver.c:85-87]()

### Exit Status Mapping

The idevicedebug tool maps debugserver response codes to POSIX exit codes:

- `WXX`: Exit status = XX (decimal value from hex)
- `XXX`: Exit signal = 128 + XX (following bash convention)
- `T`: Thread stopped (e.g., assertion failure) = 128 + SIGABRT

This allows shell scripts to correctly interpret application exit conditions.

Sources: [tools/idevicedebug.c:136-161]()

### Memory Management

Command arguments are deep-copied in `debugserver_command_new` and must be freed with `debugserver_command_free`. Response strings returned by `debugserver_client_send_command` and `debugserver_client_receive_response` are dynamically allocated and must be freed by the caller.

Sources: [src/debugserver.c:175-222](), [src/debugserver.c:395-504]()

---

# Page: System Logging

# System Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/idevicebtlogger.1](docs/idevicebtlogger.1)
- [include/libimobiledevice/bt_packet_logger.h](include/libimobiledevice/bt_packet_logger.h)
- [include/libimobiledevice/ostrace.h](include/libimobiledevice/ostrace.h)
- [include/libimobiledevice/syslog_relay.h](include/libimobiledevice/syslog_relay.h)
- [src/bt_packet_logger.c](src/bt_packet_logger.c)
- [src/bt_packet_logger.h](src/bt_packet_logger.h)
- [src/ostrace.c](src/ostrace.c)
- [src/ostrace.h](src/ostrace.h)
- [src/syslog_relay.c](src/syslog_relay.c)
- [src/syslog_relay.h](src/syslog_relay.h)
- [tools/idevicebtlogger.c](tools/idevicebtlogger.c)

</details>



This page documents the system logging and Bluetooth packet logging services provided by `libimobiledevice`: `syslog_relay`, `ostrace` (`os_trace_relay`), and `bt_packet_logger`. These services enable real-time log streaming, structured log processing, process/message filtering, archive generation, and HCI traffic capturing from iOS devices.

Sources: [include/libimobiledevice/syslog_relay.h:1-25](), [include/libimobiledevice/ostrace.h:1-25](), [include/libimobiledevice/bt_packet_logger.h:1-25]()

## 1. Service Architecture & Selection

The libimobiledevice library implements three core telemetry and logging services through dedicated client modules. Depending on the target iOS version and requested logging mode, command-line utilities like `idevicesyslog` [tools/idevicesyslog.c:620-632]() and `idevicebtlogger` [tools/idevicebtlogger.c:202-221]() select the appropriate service constructor and connection broker.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        SyslogRequest["StreamingSystemLogs"]
        BtRequest["CapturingBluetoothTraffic"]
    end

    subgraph "CodeEntitySpace"
        SyslogSelect["connect_service() / idevice_get_device_version()"]
        SysMsg["syslog_relay_client_start_service()"]
        OsTrace["ostrace_client_start_service()"]
        BtLog["bt_packet_logger_client_start_service()"]
    end

    SyslogRequest --> SyslogSelect
    SyslogSelect -->|"iOS < 9.0"| SysMsg
    SyslogSelect -->|"iOS >= 9.0"| OsTrace
    BtRequest --> BtLog
```
*Figure 1: Natural Language to Code Mapping for Logging Services*

Sources: [tools/idevicesyslog.c:620-632](), [tools/idevicebtlogger.c:202-221]()

## 2. syslog_relay Service

The `syslog_relay` service (`com.apple.syslog_relay`) provides a legacy character-based streaming interface for system logs. 

### Implementation & Client APIs

The client is defined by `struct syslog_relay_client_private` [src/syslog_relay.h:30-33]() and managed via functions in `src/syslog_relay.c`:
- `syslog_relay_client_new()` [src/syslog_relay.c:70-96](): Wraps a base `service_client_t` into a `syslog_relay_client_t`.
- `syslog_relay_client_start_service()` [src/syslog_relay.c:98-103](): Negotiates with `lockdownd` using `SYSLOG_RELAY_SERVICE_NAME` [include/libimobiledevice/syslog_relay.h:35].
- `syslog_relay_start_capture()` [src/syslog_relay.c:178-204](): Spawns `syslog_relay_worker` [src/syslog_relay.c:141-176]() to read from the service socket and invoke the user-supplied `syslog_relay_receive_cb_t` callback [include/libimobiledevice/syslog_relay.h:52].

```mermaid
sequenceDiagram
    participant User as UserApp
    participant Client as syslog_relay_client_t
    participant Worker as syslog_relay_worker
    participant Device as iOSDevice

    User->>Client: syslog_relay_start_capture(client, callback, user_data)
    Client->>Worker: thread_new(syslog_relay_worker)
    loop Worker Loop
        Worker->>Device: syslog_relay_receive_with_timeout()
        Device-->>Worker: Raw characters (1 byte)
        Worker->>User: callback(c, user_data)
    end
```
*Figure 2: syslog_relay Worker Data Flow*

Sources: [src/syslog_relay.c:70-204](), [include/libimobiledevice/syslog_relay.h:35-52]()

## 3. ostrace (`os_trace_relay`) Service

The `ostrace` service (`com.apple.os_trace_relay`) is the modern unified logging client introduced for iOS 9 and later. It parses structured binary log packets and provides process management and archive capabilities [include/libimobiledevice/ostrace.h:34]().

### Data Structures & Packet Parsing

Packets are received by `ostrace_worker` [src/ostrace.h:35]() and structured according to `ostrace_packet_header_t` [include/libimobiledevice/ostrace.h:53-85](), which contains process IDs, timestamps, log levels (`Notice`, `Info`, `Debug`, `Error`, `Fault`), and subsystem identifiers.

```mermaid
graph TB
    subgraph "CodeEntitySpace"
        OstraceWorker["ostrace_worker()"]
        ReceivePlist["ostrace_receive_plist()"]
        CheckResult["_ostrace_check_result()"]
        StartActivity["ostrace_start_activity()"]
    end

    subgraph "NaturalLanguageSpace"
        ProcessStream["StreamStructuredOSLogs"]
        QueryPIDs["RetrieveRunningProcesses"]
        GetArchive["RequestLogArchiveTar"]
    end

    ProcessStream --> StartActivity
    StartActivity --> OstraceWorker
    QueryPIDs --> ReceivePlist
    ReceivePlist --> CheckResult
```
*Figure 3: Natural Language to Code Mapping for ostrace Operations*

Sources: [src/ostrace.c:203-231](), [include/libimobiledevice/ostrace.h:53-85]()

## 4. bt_packet_logger Service

The `bt_packet_logger` service (`com.apple.bluetooth.BTPacketLogger`) streams Bluetooth HCI traffic from iOS devices running iOS 13 or higher [include/libimobiledevice/bt_packet_logger.h:33]().

### Implementation & Client APIs

The client is managed via `bt_packet_logger_client_t` [include/libimobiledevice/bt_packet_logger.h:54]:
- `bt_packet_logger_client_new()` [src/bt_packet_logger.c:72-96](): Instantiates a packet logger client over a base service connection.
- `bt_packet_logger_client_start_service()` [src/bt_packet_logger.c:98-103](): Starts `BT_PACKETLOGGER_SERVICE_NAME` [include/libimobiledevice/bt_packet_logger.h:33] via lockdownd.
- `bt_packet_logger_start_capture()` [src/bt_packet_logger.c:189-231](): Launches `bt_packet_logger_worker()` [src/bt_packet_logger.c:136-187]() to read frame lengths, fetch packet payloads, and pass them to `bt_packet_logger_receive_cb_t` [include/libimobiledevice/bt_packet_logger.h:57].

```mermaid
sequenceDiagram
    participant Tool as idevicebtlogger
    participant Client as bt_packet_logger_client_t
    participant Worker as bt_packet_logger_worker
    participant Device as iOSDevice

    Tool->>Client: bt_packet_logger_start_capture(client, callback, user_data)
    Client->>Worker: thread_new(bt_packet_logger_worker)
    loop Packet Capture Loop
        Worker->>Device: bt_packet_logger_receive_with_timeout(2 bytes len)
        Device-->>Worker: Packet Length
        Worker->>Device: bt_packet_logger_receive_with_timeout(payload)
        Device-->>Worker: HCI Packet Data
        Worker->>Tool: callback(rxbuff, len, user_data)
    end
```
*Figure 4: bt_packet_logger Worker Lifecycle*

Sources: [src/bt_packet_logger.c:72-231](), [include/libimobiledevice/bt_packet_logger.h:33-57]()

## Summary of Service Constants

| Service Name Macro | Service Identifier String | Client Handle Type | Primary Purpose |
|--------------------|---------------------------|--------------------|-----------------|
| `SYSLOG_RELAY_SERVICE_NAME` [include/libimobiledevice/syslog_relay.h:35]() | `com.apple.syslog_relay` | `syslog_relay_client_t` | Legacy text-based system logs |
| `OSTRACE_SERVICE_NAME` [include/libimobiledevice/ostrace.h:34]() | `com.apple.os_trace_relay` | `ostrace_client_t` | Unified logging & process tracing |
| `BT_PACKETLOGGER_SERVICE_NAME` [include/libimobiledevice/bt_packet_logger.h:33]() | `com.apple.bluetooth.BTPacketLogger` | `bt_packet_logger_client_t` | Bluetooth HCI traffic capture |

Sources: [include/libimobiledevice/syslog_relay.h:35](), [include/libimobiledevice/ostrace.h:34](), [include/libimobiledevice/bt_packet_logger.h:33]()

---

# Page: Device Information Services

# Device Information Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/libimobiledevice/diagnostics_relay.h](include/libimobiledevice/diagnostics_relay.h)
- [include/libimobiledevice/heartbeat.h](include/libimobiledevice/heartbeat.h)
- [include/libimobiledevice/mobileactivation.h](include/libimobiledevice/mobileactivation.h)
- [include/libimobiledevice/preboard.h](include/libimobiledevice/preboard.h)
- [include/libimobiledevice/webinspector.h](include/libimobiledevice/webinspector.h)
- [src/diagnostics_relay.c](src/diagnostics_relay.c)
- [src/heartbeat.c](src/heartbeat.c)
- [src/mobileactivation.c](src/mobileactivation.c)
- [src/mobileactivation.h](src/mobileactivation.h)
- [src/preboard.c](src/preboard.c)
- [src/preboard.h](src/preboard.h)
- [src/screenshotr.h](src/screenshotr.h)
- [src/webinspector.c](src/webinspector.c)
- [src/webinspector.h](src/webinspector.h)

</details>



This page documents the iOS device services used to retrieve device information, manage device activation, maintain network connectivity, handle preboarding/stashbags, and perform system diagnostics. The primary services covered are:

- **screenshotr** (`com.apple.mobile.screenshotr`) - Captures screenshots from the device display
- **diagnostics_relay** (`com.apple.mobile.diagnostics_relay`) - Provides system diagnostics, device characteristics, IORegistry queries, and power management
- **heartbeat** (`com.apple.mobile.heartbeat`) - Sends periodic heartbeats to maintain service connections over network interfaces
- **mobileactivation** (`com.apple.mobileactivationd`) - Handles device activation, deactivation, and activation record verification
- **preboard** (`com.apple.preboardservice_v2`) - Manages preboarding operations and stashbag creation during firmware updates

---

## Architecture Overview

Device information and control services operate independently via `lockdownd` service brokerage, sitting on top of underlying property list communication channels or device link services.

```mermaid
graph TB
    subgraph "Command-Line Tools / Clients"
        SCREENSHOT["idevicescreenshot<br/>[tools/idevicescreenshot.c:1]()"]
        DIAG["idevicediagnostics<br/>[tools/idevicediagnostics.c:1]()"]
    end
    
    subgraph "Service Client Layer"
        SCREENSHOTR["screenshotr_client_t<br/>[include/libimobiledevice/screenshotr.h:59]()"]
        DIAGRELAY["diagnostics_relay_client_t<br/>[include/libimobiledevice/diagnostics_relay.h:59]()"]
        HEARTBEAT["heartbeat_client_t<br/>[include/libimobiledevice/heartbeat.h:49]()"]
        MACT["mobileactivation_client_t<br/>[include/libimobiledevice/mobileactivation.h:48]()"]
        PREBOARD["preboard_client_t<br/>[include/libimobiledevice/preboard.h:50]()"]
    end
    
    subgraph "Core Transport Layer"
        LOCKDOWN["lockdownd_client_t<br/>[include/libimobiledevice/lockdown.h:1]()"]
        PROPLIST["property_list_service_client_t<br/>[src/property_list_service.h:1]()"]
        DEVLINK["device_link_service_client_t<br/>[src/device_link_service.h:1]()"]
    end
    
    subgraph "iOS Device Services"
        SCREENSHOTR_SVC["com.apple.mobile.screenshotr"]
        DIAG_SVC["com.apple.mobile.diagnostics_relay"]
        HEARTBEAT_SVC["com.apple.mobile.heartbeat"]
        MACT_SVC["com.apple.mobileactivationd"]
        PREBOARD_SVC["com.apple.preboardservice_v2"]
    end
    
    SCREENSHOT --> SCREENSHOTR
    DIAG --> DIAGRELAY
    
    SCREENSHOTR --> DEVLINK
    DIAGRELAY --> PROPLIST
    HEARTBEAT --> PROPLIST
    MACT --> PROPLIST
    PREBOARD --> PROPLIST
    
    DEVLINK --> LOCKDOWN
    PROPLIST --> LOCKDOWN
    
    LOCKDOWN -.-> SCREENSHOTR_SVC
    LOCKDOWN -.-> DIAG_SVC
    LOCKDOWN -.-> HEARTBEAT_SVC
    LOCKDOWN -.-> MACT_SVC
    LOCKDOWN -.-> PREBOARD_SVC
    
    style SCREENSHOTR_SVC fill:#f9f9f9
    style DIAG_SVC fill:#f9f9f9
    style HEARTBEAT_SVC fill:#f9f9f9
    style MACT_SVC fill:#f9f9f9
    style PREBOARD_SVC fill:#f9f9f9
```

**Sources:** [tools/idevicescreenshot.c:1-242](), [tools/idevicediagnostics.c:1-344](), [include/libimobiledevice/screenshotr.h:36](), [include/libimobiledevice/diagnostics_relay.h:34](), [include/libimobiledevice/heartbeat.h:34](), [include/libimobiledevice/mobileactivation.h:34](), [include/libimobiledevice/preboard.h:34]()

---

## Screenshotr Service

The `screenshotr` service enables capturing the current display content from an iOS device as an image. This service requires a developer disk image to be mounted on the device.

### Service Properties

| Property | Value |
|----------|-------|
| Service Name | `com.apple.mobile.screenshotr` |
| Availability | iOS 1.0+ (requires developer image) |
| Protocol | Device Link Service over service connection |
| Client Type | `screenshotr_client_t` |

**Sources:** [include/libimobiledevice/screenshotr.h:36](), [src/screenshotr.h:29-31]()

### API Structure

```mermaid
graph LR
    NEW["screenshotr_client_new()"]
    START["screenshotr_client_start_service()"]
    TAKE["screenshotr_take_screenshot()"]
    FREE["screenshotr_client_free()"]
    
    NEW --> TAKE
    START --> TAKE
    TAKE --> FREE
```

| Function | Purpose |
|----------|---------|
| `screenshotr_client_new()` | Connect to existing service descriptor |
| `screenshotr_client_start_service()` | Start service and connect in one call |
| `screenshotr_take_screenshot()` | Capture screenshot and return raw image data |
| `screenshotr_client_free()` | Disconnect and release client |

**Sources:** [include/libimobiledevice/screenshotr.h:54-112]()

### Screenshot Capture Flow

```mermaid
sequenceDiagram
    participant Tool as idevicescreenshot
    participant Lockdown as lockdownd_client
    participant Screenshot as screenshotr_client
    participant Device as iOS Device
    
    Tool->>Lockdown: lockdownd_client_new_with_handshake()
    Lockdown-->>Tool: client handle
    Tool->>Lockdown: lockdownd_start_service("com.apple.mobile.screenshotr")
    Lockdown->>Device: Start screenshotr service
    Device-->>Lockdown: service descriptor (port)
    Lockdown-->>Tool: service descriptor
    Tool->>Screenshot: screenshotr_client_new(device, service)
    Screenshot-->>Tool: screenshotr client
    Tool->>Screenshot: screenshotr_take_screenshot()
    Screenshot->>Device: Request screenshot (DeviceLink packet)
    Device->>Device: Capture display buffer
    Device-->>Screenshot: Raw image payload (PNG/TIFF)
    Screenshot-->>Tool: imgdata, imgsize
    Tool->>Tool: fwrite() to file
    Tool->>Screenshot: screenshotr_client_free()
```

**Sources:** [tools/idevicescreenshot.c:185-233](), [include/libimobiledevice/screenshotr.h:54-112]()

**Sources:** [include/libimobiledevice/screenshotr.h:1-118](), [src/screenshotr.h:1-33]()

---

## Diagnostics Relay Service

The `diagnostics_relay` service provides comprehensive system diagnostics, device characteristics, IORegistry inspection, and power management commands.

### Service Properties

| Property | Value |
|----------|-------|
| Service Names | `com.apple.mobile.diagnostics_relay` (iOS 5+)<br/>`com.apple.iosdiagnostics.relay` (iOS 4) |
| Availability | iOS 4.0+ |
| Protocol | Property list over service connection |
| Client Type | `diagnostics_relay_client_t` |

**Sources:** [include/libimobiledevice/diagnostics_relay.h:34](), [src/diagnostics_relay.c:76-113]()

### Supported Commands & Functions

The diagnostics_relay service implementation exposes functions mapped to specific plist commands:

```mermaid
graph TB
    DIAG_CLIENT["diagnostics_relay_client_t<br/>[src/diagnostics_relay.c:88]()"]
    
    DIAG_CLIENT --> REQ_DIAG["diagnostics_relay_request_diagnostics()<br/>[include/libimobiledevice/diagnostics_relay.h:160]()"]
    DIAG_CLIENT --> REQ_GESTALT["diagnostics_relay_query_mobilegestalt()<br/>[include/libimobiledevice/diagnostics_relay.h:175]()"]
    DIAG_CLIENT --> REQ_IOREG["diagnostics_relay_query_ioregistry_plane()<br/>[include/libimobiledevice/diagnostics_relay.h:191]()"]
    DIAG_CLIENT --> REQ_POWER["diagnostics_relay_restart() / _sleep()<br/>[src/diagnostics_relay.c:204-250]()"]
```

**Sources:** [src/diagnostics_relay.c:76-250](), [include/libimobiledevice/diagnostics_relay.h:73-210]()

**Sources:** [src/diagnostics_relay.c:1-467](), [include/libimobiledevice/diagnostics_relay.h:1-228]()

---

## Heartbeat Service

The `heartbeat` service (`com.apple.mobile.heartbeat`) is responsible for sending periodic heartbeat messages to the device. This is crucial for keeping network-based (Wi-Fi) service connections alive and preventing teardowns by the device daemon.

### Service Properties & API

| Property | Value |
|----------|-------|
| Service Name | `com.apple.mobile.heartbeat` |
| Client Type | `heartbeat_client_t` |

Key functions defined in `include/libimobiledevice/heartbeat.h`:
- `heartbeat_client_new(idevice_t device, lockdownd_service_descriptor_t service, heartbeat_client_t *client)` [include/libimobiledevice/heartbeat.h:63]()
- `heartbeat_client_start_service(idevice_t device, heartbeat_client_t *client, const char* label)` [include/libimobiledevice/heartbeat.h:78]()
- `heartbeat_client_free(heartbeat_client_t client)` [include/libimobiledevice/heartbeat.h:89]()
- `heartbeat_send(heartbeat_client_t client, plist_t plist)` [include/libimobiledevice/heartbeat.h:101]()
- `heartbeat_receive_with_timeout(heartbeat_client_t client, plist_t *plist, uint32_t timeout_ms)` [include/libimobiledevice/heartbeat.h:131]()

**Sources:** [src/heartbeat.c:1-147](), [include/libimobiledevice/heartbeat.h:1-137]()

---

## Mobile Activation Service

The `mobileactivation` service (`com.apple.mobileactivationd`) handles device activation status queries, session information creation, and activation record installation.

### Service Properties & API

| Property | Value |
|----------|-------|
| Service Name | `com.apple.mobileactivationd` |
| Client Type | `mobileactivation_client_t` |

Key functions provided by `include/libimobiledevice/mobileactivation.h`:
- `mobileactivation_client_new()` / `mobileactivation_client_start_service()` [include/libimobiledevice/mobileactivation.h:62-77]()
- `mobileactivation_get_activation_state(mobileactivation_client_t client, plist_t *state)` [include/libimobiledevice/mobileactivation.h:105]()
- `mobileactivation_create_activation_session_info(mobileactivation_client_t client, plist_t *blob)` [include/libimobiledevice/mobileactivation.h:119]()
- `mobileactivation_create_activation_info(mobileactivation_client_t client, plist_t *info)` [include/libimobiledevice/mobileactivation.h:133]()
- `mobileactivation_activate(mobileactivation_client_t client, plist_t activation_record)` [include/libimobiledevice/mobileactivation.h:160]()

**Sources:** [src/mobileactivation.c:1-314](), [include/libimobiledevice/mobileactivation.h:1-192]()

---

## Preboard Service

The `preboard` service (`com.apple.preboardservice_v2`) is used to "preboard" a device during firmware updates, prompting the user for a device passcode in order to generate and store a secure token (stashbag) used during system updates.

### Service Properties & API

| Property | Value |
|----------|-------|
| Service Name | `com.apple.preboardservice_v2` |
| Client Type | `preboard_client_t` |

Key functions in `include/libimobiledevice/preboard.h`:
- `preboard_client_start_service(idevice_t device, preboard_client_t *client, const char* label)` [include/libimobiledevice/preboard.h:82]()
- `preboard_create_stashbag(preboard_client_t client, plist_t manifest, preboard_status_cb_t status_cb, void *user_data)` [include/libimobiledevice/preboard.h:160]()
- `preboard_commit_stashbag(preboard_client_t client, plist_t manifest, preboard_status_cb_t status_cb, void *user_data)` [include/libimobiledevice/preboard.h:170]()

The service runs a background status loop thread (`preboard_receive_status_loop_thread`) to handle asynchronous dialog notifications from the device (`{ ShowDialog: true }`, `{ Timeout: true }`, `{ HideDialog: true }`).

**Sources:** [src/preboard.c:1-256](), [include/libimobiledevice/preboard.h:1-187]()

---

## Error Handling & Implementation Notes

All device information and control services follow standard libimobiledevice error propagation patterns, wrapping underlying `property_list_service` or `device_link_service` error codes into service-specific enums (`diagnostics_relay_error_t`, `heartbeat_error_t`, `mobileactivation_error_t`, `preboard_error_t`, etc.).

**Sources:** [src/diagnostics_relay.c:45-74](), [src/mobileactivation.c:40-55](), [src/preboard.c:42-63]()

---

# Page: Proxy and Notification Services

# Proxy and Notification Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/asprintf.h](include/asprintf.h)
- [include/endianness.h](include/endianness.h)
- [include/libimobiledevice/companion_proxy.h](include/libimobiledevice/companion_proxy.h)
- [include/libimobiledevice/mobile_image_mounter.h](include/libimobiledevice/mobile_image_mounter.h)
- [include/libimobiledevice/notification_proxy.h](include/libimobiledevice/notification_proxy.h)
- [include/libimobiledevice/reverse_proxy.h](include/libimobiledevice/reverse_proxy.h)
- [include/libimobiledevice/sbservices.h](include/libimobiledevice/sbservices.h)
- [src/companion_proxy.c](src/companion_proxy.c)
- [src/companion_proxy.h](src/companion_proxy.h)
- [src/mobile_image_mounter.c](src/mobile_image_mounter.c)
- [src/notification_proxy.c](src/notification_proxy.c)
- [src/reverse_proxy.c](src/reverse_proxy.c)
- [src/reverse_proxy.h](src/reverse_proxy.h)
- [src/sbservices.c](src/sbservices.c)

</details>



This section documents the auxiliary device services in `libimobiledevice` responsible for event notification routing, companion device proxying (such as Apple Watch integration), network reverse-proxying, web content inspection, and developer disk image mounting. These services rely on the underlying property list service layer and `lockdownd` service broker infrastructure.

---

## 1. Notification Proxy (`notification_proxy`)

The notification proxy service (`com.apple.mobile.notification_proxy`) enables bi-directional asynchronous event notifications between the host and the iOS device. Clients can post notifications to trigger device actions or observe specific system notifications (such as application installations, synchronization triggers, or device name changes).

### Implementation and Client API
The client interface is defined in `include/libimobiledevice/notification_proxy.h` and implemented in `src/notification_proxy.c`. Communication flows over a property list client channel (`property_list_service_client_t`).

Key functions include:
- `np_client_new()` / `np_client_start_service()`: Initializes and starts the notification proxy service via lockdownd [src/notification_proxy.c:97-120]().
- `np_client_free()`: Sends a `"Shutdown"` command, awaits `"ProxyDeath"`, and cleans up resources [src/notification_proxy.c:122-174]().
- `np_post_notification()`: Sends a dictionary with `"Command"` set to `"PostNotification"` and `"Name"` set to the target notification string [src/notification_proxy.c:176-195]().
- `np_observe_notification()` / `np_observe_notifications()`: Registers observation interest for specific notification keys by sending `"ObserveNotification"` commands [src/notification_proxy.c:197-239]().

```mermaid
graph TD
    A["Host Application"] -->|np_client_start_service| B["lockdownd"]
    B -->|Service Descriptor| C["np_client_new"]
    C -->|Property List Stream| D["com.apple.mobile.notification_proxy"]
    D -->|np_post_notification| E["Device Event Bus"]
    E -->|np_observe_notification| F["Async Notifier Thread"]
    F -->|Callback| A
```
*Sources: `src/notification_proxy.c:97-239()`, `include/libimobiledevice/notification_proxy.h:35-165()`*

### Common Notification Constants
Clients can observe or post standard keys defined in the header:
- **Client to Device**: `NP_SYNC_WILL_START`, `NP_SYNC_DID_START`, `NP_SYNC_DID_FINISH` [include/libimobiledevice/notification_proxy.h:53-56]()
- **Device to Client**: `NP_APP_INSTALLED`, `NP_APP_UNINSTALLED`, `NP_DEV_IMAGE_MOUNTED`, `NP_PHONE_NUMBER_CHANGED` [include/libimobiledevice/notification_proxy.h:70-84]()

Sources: `src/notification_proxy.c:1-239()`, `include/libimobiledevice/notification_proxy.h:1-165()`

---

## 2. Companion Proxy (`companion_proxy`)

The companion proxy service (`com.apple.companion_proxy`) manages communication and discovery for companion devices paired with the iOS device, most notably Apple Watches.

### Client API and Threading
The client structure `companion_proxy_client_private` maintains a property list parent client and a background event listener thread (`event_thread`) [src/companion_proxy.h:30-33]() and [src/companion_proxy.c:83-86]().

Key APIs defined in `include/libimobiledevice/companion_proxy.h`:
- `companion_proxy_client_new()` / `companion_proxy_client_start_service()`: Instantiates the companion proxy client [src/companion_proxy.c:65-98]().
- `companion_proxy_get_device_registry()`: Sends a `"GetDeviceRegistry"` command to retrieve an array of paired companion device UDIDs (`PairedDevicesArray`) [src/companion_proxy.c:146-184]().
- `companion_proxy_start_listening_for_devices()`: Spawns `companion_proxy_event_thread` to listen for incoming companion device discovery events [src/companion_proxy.c:186-199]().

```mermaid
graph TD
    A["companion_proxy_client_new"] --> B["property_list_service_client_new"]
    B --> C["com.apple.companion_proxy"]
    C -->|GetDeviceRegistry| D["Device Registry Plist"]
    C -->|StartListeningForDevices| E["companion_proxy_event_thread"]
    E -->|Callback| F["companion_proxy_device_event_cb_t"]
```
*Sources: `src/companion_proxy.c:65-199()`, `src/companion_proxy.h:30-33()`, `include/libimobiledevice/companion_proxy.h:34-149()`*

Sources: `src/companion_proxy.c:1-199()`, `src/companion_proxy.h:1-35()`, `include/libimobiledevice/companion_proxy.h:1-213()`

---

## 3. Reverse Proxy (`reverse_proxy`)

The reverse proxy service (`com.apple.PurpleReverseProxy`) establishes a tunnel allowing traffic to be forwarded between host sockets and services running on or through the iOS device.

### Architecture and Data Flow
Implemented in `src/reverse_proxy.c`, the reverse proxy manages control connections (`CTRL_PORT` 1082) and data forwarding streams.
- Control commands include `BeginCtrl`, `HelloCtrl`, and `HelloConn` [src/reverse_proxy.c:50-54]().
- `_reverse_proxy_handle_proxy_cmd()` parses incoming proxy commands (`0 3 hostlen <host> <port>`), resolves targets, initiates socket connections via `socket_connect()`, and streams data bi-directionally [src/reverse_proxy.c:125-225]().

```mermaid
graph TD
    A["reverse_proxy_client"] -->|Control Port 1082| B["BeginCtrl / HelloCtrl"]
    B --> C["_reverse_proxy_handle_proxy_cmd"]
    C -->|Parse Host/Port| D["socket_connect"]
    D -->|Bidirectional Stream| E["Forward Data Loop"]
```
*Sources: `src/reverse_proxy.c:50-225()`*

Sources: `src/reverse_proxy.c:1-811()`, `include/libimobiledevice/reverse_proxy.h:1-100()`

---

## 4. Web Inspector (`webinspector`)

The web inspector service (`com.apple.webinspector`) provides remote debugging and inspection capabilities for web content running inside Safari and UIWebViews/WKWebViews on the iOS device. 

### Protocol Overview
- **Service Name**: `com.apple.webinspector`
- **Data Exchange**: Communicates using property lists and structured message framing over the service socket layer.
- **Client Workflow**: Initiated via `lockdownd_start_service()`, allowing developer tools to inspect DOM trees, execute JavaScript, and profile network requests on target web views.

Sources: `include/libimobiledevice/lockdown.h:1-200()`

---

## 5. Mobile Image Mounter (`mobile_image_mounter`)

The mobile image mounter service (`com.apple.mobile.mobile_image_mounter`) is responsible for mounting developer, debug, or personalization disk images (`DeveloperDiskImage.dmg` and their corresponding `.dmg.signature` files) onto the iOS device to enable developer features and application debugging.

### API and Operations
Defined in `include/libimobiledevice/mobile_image_mounter.h` and implemented in `src/mobile_image_mounter.c`:

- `mobile_image_mounter_lookup_image()`: Queries whether an image of a specific type (e.g. `"Developer"`) is currently mounted [include/libimobiledevice/mobile_image_mounter.h:100-112]() and [src/mobile_image_mounter.c:122-149]().
- `mobile_image_mounter_upload_image()`: Uploads disk image chunks using an upload callback (`mobile_image_mounter_upload_cb_t`) with an optional cryptographic signature [include/libimobiledevice/mobile_image_mounter.h:115-131]() and [src/mobile_image_mounter.c:188-198]().
- `process_result()`: Evaluates the response plist from the device, handling statuses like `DeviceLocked` or expected success criteria [src/mobile_image_mounter.c:151-186]().

```mermaid
graph TD
    A["Host Tool"] -->|mobile_image_mounter_start_service| B["com.apple.mobile.mobile_image_mounter"]
    B -->|LookupImage| C["mobile_image_mounter_lookup_image"]
    C -->|Not Mounted| D["mobile_image_mounter_upload_image"]
    D -->|Stream DMG Chunks| E["ReceiveBytes Command"]
    E -->|MountImage| F["Developer Disk Image Mounted"]
```
*Sources: `src/mobile_image_mounter.c:102-198()`, `include/libimobiledevice/mobile_image_mounter.h:73-152()`*

Sources: `src/mobile_image_mounter.c:1-597()`, `include/libimobiledevice/mobile_image_mounter.h:1-276()`

---

# Page: Command-Line Tools

# Command-Line Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3rd_party/ed25519/Makefile.am](3rd_party/ed25519/Makefile.am)
- [Makefile.am](Makefile.am)
- [autogen.sh](autogen.sh)
- [docs/Makefile.am](docs/Makefile.am)
- [include/Makefile.am](include/Makefile.am)
- [tools/idevice_id.c](tools/idevice_id.c)
- [tools/idevicedate.c](tools/idevicedate.c)
- [tools/idevicedebugserverproxy.c](tools/idevicedebugserverproxy.c)
- [tools/idevicediagnostics.c](tools/idevicediagnostics.c)
- [tools/ideviceenterrecovery.c](tools/ideviceenterrecovery.c)
- [tools/idevicescreenshot.c](tools/idevicescreenshot.c)

</details>



The libimobiledevice project includes 26+ command-line utilities defined in `[tools/Makefile.am]()` that provide direct, standalone access to iOS device services. Each tool follows a consistent architectural pattern: discovering the device via `idevice_t`, establishing a session and service broker connection via `lockdownd_client_t`, and initializing a specialized service client to perform operations. 

For comprehensive details on specific tool suites, refer to the child pages linked below.

## Architecture Overview

The command-line tools sit at the highest layer of the libimobiledevice architecture, wrapping service client functionality in user-accessible interfaces. 

```mermaid
graph TB
    subgraph tools["Command-Line Tools (tools/*.c)"]
        direction TB
        info["Device Info Tools<br/>(ideviceinfo, idevicepair, etc.)"]
        backup["Backup Tools<br/>(idevicebackup2)"]
        debug["Debugging Tools<br/>(idevicedebug, idevicedebugserverproxy)"]
        monitor["System Monitoring Tools<br/>(idevicesyslog, idevicebtlogger)"]
        mgmt["File & Device Mgmt Tools<br/>(afcclient, ideviceimagemounter, etc.)"]
    end
    
    subgraph clients["Core & Service Clients (src/*.c)"]
        lockdownd["lockdownd_client_t"]
        service_clients["Service-Specific Clients<br/>(afc, mobilebackup2, debugserver, etc.)"]
    end
    
    subgraph core["Core Layer"]
        idevice["idevice_t"]
    end
    
    info --> lockdownd
    backup --> lockdownd
    backup --> service_clients
    debug --> lockdownd
    debug --> service_clients
    monitor --> lockdownd
    monitor --> service_clients
    mgmt --> lockdownd
    mgmt --> service_clients
    
    lockdownd --> idevice
    service_clients --> idevice
    
    style lockdownd fill:#ffcccc
    style service_clients fill:#ffddcc
```

**Critical Pattern**: Every tool calls `lockdownd_client_new_with_handshake()` [tools/idevicediagnostics.c:225-225]() before starting any specific service. The lockdown client acts as the universal service broker that starts other specialized services via `lockdownd_start_service()`.

Sources: `[tools/Makefile.am]()`, `[tools/idevicediagnostics.c:220-230]()`, `[tools/idevice_id.c:120-140]()`

---

## 4.1. Device Information Tools

Device information tools query foundational attributes, manage pairings, and control basic power or operational modes directly through lockdown services or minimal relay interactions without requiring mounted developer disk images. This group includes `idevice_id`, `ideviceinfo`, `idevicediagnostics`, `idevicedate`, `ideviceenterrecovery`, `idevicename`, and `idevicepair`.

For details, see [Device Information Tools](#4.1).

Sources: `[tools/idevice_id.c:1-174]()`, `[tools/idevicedate.c:1-256]()`, `[tools/ideviceenterrecovery.c:1-139]()`, `[tools/idevicediagnostics.c:1-344]()`

---

## 4.2. Backup and Restore Tools

The backup and restore utilities (`idevicebackup` and `idevicebackup2`) manage full and incremental device backups, restores, encryption settings, and metadata synchronization. They coordinate multiple underlying services including `mobilebackup(2)`, AFC for file locking, and notification proxies for sync events.

For details, see [Backup and Restore Tools](#4.2).

Sources: `[include/libimobiledevice/mobilebackup.h]()`, `[include/libimobiledevice/mobilebackup2.h]()`, `[docs/Makefile.am:6-7]()`

---

## 4.3. Debugging Tools

Debugging utilities (`idevicedebug` and `idevicedebugserverproxy`) enable launching, terminating, and remotely debugging applications on iOS devices using the GDB Remote Serial Protocol wrapped around the device `debugserver` service.

For details, see [Debugging Tools](#4.3).

Sources: `[tools/idevicedebugserverproxy.c:1-375]()`, `[include/libimobiledevice/debugserver.h]()`, `[docs/Makefile.am:14]()`

---

## 4.4. System Monitoring Tools

System monitoring tools (`idevicesyslog` and `idevicebtlogger`) stream live diagnostic feeds from iOS devices. `idevicesyslog` automatically selects between legacy `syslog_relay` and modern `os_trace` services depending on the target iOS version, providing real-time filtering, triggers, and archiving capabilities.

For details, see [System Monitoring Tools](#4.4).

Sources: `[include/libimobiledevice/syslog_relay.h]()`, `[include/libimobiledevice/ostrace.h]()`, `[docs/Makefile.am:4-5]()`

---

## 4.5. File and Device Management Tools

File and device management utilities handle tasks such as mounting developer disk images (`ideviceimagemounter`), extracting crash reports (`idevicecrashreport`), managing provisioning profiles (`ideviceprovision`), capturing screenshots (`idevicescreenshot`), interactive file system manipulation (`afcclient`), controlling Developer Mode (`idevicedevmodectl`), setting simulated locations (`idevicesetlocation`), and observing device notifications (`idevicenotificationproxy`).

For details, see [File and Device Management Tools](#4.5).

Sources: `[tools/idevicescreenshot.c:1-242]()`, `[tools/ideviceimagemounter.c:1-742](), [docs/Makefile.am:8-22]()`

---

# Page: Device Information Tools

# Device Information Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ideviceenterrecovery.1](docs/ideviceenterrecovery.1)
- [docs/ideviceinfo.1](docs/ideviceinfo.1)
- [docs/idevicepair.1](docs/idevicepair.1)
- [docs/idevicescreenshot.1](docs/idevicescreenshot.1)
- [tools/idevice_id.c](tools/idevice_id.c)
- [tools/idevicedate.c](tools/idevicedate.c)
- [tools/idevicedebugserverproxy.c](tools/idevicedebugserverproxy.c)
- [tools/idevicediagnostics.c](tools/idevicediagnostics.c)
- [tools/ideviceenterrecovery.c](tools/ideviceenterrecovery.c)
- [tools/ideviceinfo.c](tools/ideviceinfo.c)
- [tools/idevicename.c](tools/idevicename.c)
- [tools/idevicepair.c](tools/idevicepair.c)
- [tools/idevicescreenshot.c](tools/idevicescreenshot.c)

</details>



This page documents the command-line utilities provided by `libimobiledevice` for querying device information, managing device state, handling pairing relationships, and executing control operations on connected iOS devices.

## Overview

The `libimobiledevice` suite includes several specialized utilities dedicated to device discovery, querying property values, retrieving diagnostic metrics, managing time settings, controlling power/recovery states, and managing cryptographic pairing.

The following tools are covered in this section:
1. `idevice_id` — Lists connected USB and network devices or retrieves UDIDs/names ([tools/idevice_id.c:1-174]()).
2. `ideviceinfo` — Queries detailed device properties across multiple lockdown domains ([tools/ideviceinfo.c:1-224]()).
3. `idevicediagnostics` — Interacts with the diagnostics relay service for MobileGestalt, IORegistry, diagnostics, and power states ([tools/idevicediagnostics.c:1-225]()).
4. `idevicedate` — Queries or synchronizes device system time via `TimeIntervalSince1970` ([tools/idevicedate.c:1-237]()).
5. `ideviceenterrecovery` — Forces a device into recovery mode via lockdownd ([tools/ideviceenterrecovery.c:1-139]()).
6. `idevicename` — Retrieves or updates the device name via `DeviceName` ([tools/idevicename.c:1-159]()).
7. `idevicepair` — Manages host pairing records, BUIDs, host IDs, and wireless pairing ([tools/idevicepair.c:1-214]()).

### Tool Architecture and Data Flow

```mermaid
graph TD
    subgraph "Command-Line Utilities"
        id["idevice_id\ntools/idevice_id.c"]
        info["ideviceinfo\ntools/ideviceinfo.c"]
        diag["idevicediagnostics\ntools/idevicediagnostics.c"]
        date["idevicedate\ntools/idevicedate.c"]
        rec["ideviceenterrecovery\ntools/ideviceenterrecovery.c"]
        name["idevicename\ntools/idevicename.c"]
        pair["idevicepair\tools/idevicepair.c"]
    end

    subgraph "Core Client Libraries"
        libidevice["libimobiledevice\nidevice_new_with_options()"]
        lockdown["lockdownd\nlockdownd_client_new_with_handshake()"]
        diagrelay["diagnostics_relay\ndiagnostics_relay_client_new()"]
        userpref["userpref\nuserpref_read_system_buid()"]
    end

    id -->|"idevice_get_device_list_extended()"| libidevice
    info -->|"lockdownd_get_value()"| lockdown
    diag -->|"diagnostics_relay_client_start_service()"| diagrelay
    date -->|"lockdownd_get_value()"| lockdown
    rec -->|"lockdownd_enter_recovery()"| lockdown
    name -->|"lockdownd_get_device_name()"| lockdown
    pair -->|"userpref / lockdownd"| userpref
```

Sources: [tools/idevice_id.c:1-174](), [tools/ideviceinfo.c:1-224](), [tools/idevicediagnostics.c:1-225](), [tools/idevicedate.c:1-237](), [tools/ideviceenterrecovery.c:1-139](), [tools/idevicename.c:1-159](), [tools/idevicepair.c:1-214]()

---

## The `idevice_id` Tool

The `idevice_id` utility lists attached iOS devices or queries specific device identifiers across USB and network transports [tools/idevice_id.c:39-60]().

### Implementation Details

`idevice_id` operates in two primary modes (`MODE_LIST_DEVICES` or `MODE_SHOW_ID`) controlled by command-line flags (`-l`, `-n`) and positional arguments [tools/idevice_id.c:35-38]():

- **Device Listing (`MODE_LIST_DEVICES`)**: Calls `idevice_get_device_list_extended()` to retrieve all connected devices, filtering by connection type (`CONNECTION_USBMUXD` vs `CONNECTION_NETWORK`) according to user options [tools/idevice_id.c:153-170]().
- **Single Device Query (`MODE_SHOW_ID`)**: Connects to a specific UDID using `idevice_new_with_options()`, establishes a lockdown client via `lockdownd_client_new()`, and queries the device name using `lockdownd_get_device_name()` [tools/idevice_id.c:122-140]().

```mermaid
graph TD
    Start["main()\ntools/idevice_id.c:62"] --> Parse["getopt_long()\ntools/idevice_id.c:85"]
    Parse --> ModeCheck{"Arg count / Mode"}
    ModeCheck -->|"List mode (-l / -n)"| ListDev["idevice_get_device_list_extended()\ntools/idevice_id.c:153"]
    ListDev --> PrintList["Print UDID & transport type\ntools/idevice_id.c:157-169"]
    ModeCheck -->|"Show ID mode ([UDID])"| Connect["idevice_new_with_options()\ntools/idevice_id.c:122"]
    Connect --> LD["lockdownd_client_new()\ntools/idevice_id.c:128"]
    LD --> GetName["lockdownd_get_device_name()\ntools/idevice_id.c:134"]
    GetName --> PrintName["Print device name\ntools/idevice_id.c:143"]
```

Sources: [tools/idevice_id.c:35-174]()

---

## The `ideviceinfo` Tool

The `ideviceinfo` utility extracts detailed configuration and status properties from connected devices by querying `lockdownd` domains [tools/ideviceinfo.c:1-224]().

### Domains and Key Querying

`ideviceinfo` supports querying predefined domains such as `com.apple.disk_usage`, `com.apple.mobile.battery`, `com.apple.international`, and `com.apple.mobile.lockdownd` [tools/ideviceinfo.c:45-80](). The function `is_domain_known()` validates user-supplied domains against this known registry [tools/ideviceinfo.c:82-91]().

### Implementation Flow

```mermaid
sequenceDiagram
    participant CLI as "ideviceinfo"
    participant Dev as "idevice_t"
    participant LD as "lockdownd_client_t"
    
    CLI->>Dev: idevice_new_with_options(udid, flags)
    Dev-->>CLI: IDEVICE_E_SUCCESS
    CLI->>LD: lockdownd_client_new_with_handshake()
    LD-->>CLI: LOCKDOWN_E_SUCCESS
    CLI->>LD: lockdownd_get_value(client, domain, key, &node)
    LD-->>CLI: Return plist node
    CLI->>CLI: plist_to_xml() / plist_write_to_stream()
    CLI->>LD: lockdownd_client_free()
    CLI->>Dev: idevice_free()
```

Sources: [tools/ideviceinfo.c:125-224]()

---

## The `idevicediagnostics` Tool

The `idevicediagnostics` utility interfaces with the iOS `diagnostics_relay` service (available on iOS 4+) to retrieve gas gauge, Wi-Fi, NAND, or IORegistry data, and to execute power control commands (`shutdown`, `restart`, `sleep`) [tools/idevicediagnostics.c:42-90]().

### Command Modes

| Command | Argument | Description | Code Reference |
|---------|----------|-------------|----------------|
| `diagnostics` | `All`, `WiFi`, `GasGauge`, `NAND`, `HDMI` | Queries diagnostic statistics | [tools/idevicediagnostics.c:165-178]() |
| `mobilegestalt` | `KEY [...]` | Queries specific MobileGestalt keys | [tools/idevicediagnostics.c:179-193]() |
| `ioreg` | `[PLANE]` | Prints IORegistry (IODeviceTree, IOPower, IOService) | [tools/idevicediagnostics.c:194-200]() |
| `ioregentry` | `[KEY]` | Prints specific IORegistry entry | [tools/idevicediagnostics.c:201-207]() |
| `shutdown` | None | Shuts down the device | [tools/idevicediagnostics.c:162-164]() |
| `restart` | None | Restarts the device | [tools/idevicediagnostics.c:159-161]() |
| `sleep` | None | Puts device into sleep mode | [tools/idevicediagnostics.c:156-158]() |

Sources: [tools/idevicediagnostics.c:42-208]()

---

## The `idevicedate` Tool

The `idevicedate` utility queries or sets the device's RTC clock via the `TimeIntervalSince1970` lockdownd key [tools/idevicedate.c:1-237]().

### Implementation Details

- **Get Date**: Retrieves `TimeIntervalSince1970` from lockdownd (parsed as `PLIST_UINT` or `PLIST_REAL`), converts it using `localtime()` and formats it with `strftime()` according to locale settings (`DATE_FMT_LANGINFO`) [tools/idevicedate.c:178-219]().
- **Set Date**: Constructs a new plist node with the specified or system time timestamp and pushes it back via lockdownd [tools/idevicedate.c:220-237](). *Note: Setting time on iOS 6+ is restricted to pre-activation setup assistant screens [tools/idevicedate.c:61-62].*

Sources: [tools/idevicedate.c:78-237]()

---

## The `ideviceenterrecovery` Tool

The `ideviceenterrecovery` utility forces a connected device operating in normal mode to reboot into recovery mode [tools/ideviceenterrecovery.c:1-139]().

### Data Flow

```mermaid
sequenceDiagram
    participant Tool as "ideviceenterrecovery"
    participant Dev as "idevice_t"
    participant LD as "lockdownd_client_t"
    
    Tool->>Dev: idevice_new(&device, udid)
    Tool->>LD: lockdownd_client_new(device, &client, TOOL_NAME)
    Tool->>LD: lockdownd_enter_recovery(client)
    alt Session Inactive
        LD-->>Tool: LOCKDOWN_E_SESSION_INACTIVE
        Tool->>LD: lockdownd_client_new_with_handshake(device, &client, TOOL_NAME)
        Tool->>LD: lockdownd_enter_recovery(client)
    end
    LD-->>Tool: LOCKDOWN_E_SUCCESS
```

Sources: [tools/ideviceenterrecovery.c:103-138]()

---

## The `idevicename` Tool

The `idevicename` utility gets or sets the user-visible device name (`DeviceName`) [tools/idevicename.c:1-159]().

- **Get Name**: If no arguments are passed, calls `lockdownd_get_device_name()` and prints the resulting string [tools/idevicename.c:133-143]().
- **Set Name**: If a name string argument is provided, invokes `lockdownd_set_value()` with the `DeviceName` key and a new string plist node [tools/idevicename.c:144-153]().

Sources: [tools/idevicename.c:60-159]()

---

## The `idevicepair` Tool

The `idevicepair` utility manages cryptographic pairing relationships between the host machine and connected iOS devices [tools/idevicepair.c:1-214]().

### Commands

- `systembuid`: Prints the system Backup Unique Identifier (BUID) managed by `usbmuxd` via `userpref_read_system_buid()` [tools/idevicepair.c:155]().
- `hostid`: Prints the host ID associated with the target device [tools/idevicepair.c:156]().
- `pair` / `validate` / `unpair` / `list`: Executes lockdown pairing operations and session handshakes. Supports wireless pairing (`-w`) for Apple TV devices via PIN callbacks (`pairing_cb`) [tools/idevicepair.c:95-110]().

Sources: [tools/idevicepair.c:43-214](), [docs/idevicepair.1:1-80]()

---

# Page: Backup and Restore Tools

# Backup and Restore Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/idevice_id.1](docs/idevice_id.1)
- [docs/idevicebackup.1](docs/idevicebackup.1)
- [docs/idevicebackup2.1](docs/idevicebackup2.1)
- [docs/idevicedate.1](docs/idevicedate.1)
- [docs/ideviceimagemounter.1](docs/ideviceimagemounter.1)
- [tools/idevicebackup.c](tools/idevicebackup.c)
- [tools/idevicebackup2.c](tools/idevicebackup2.c)

</details>



This document covers the command-line tools for backing up and restoring iOS devices provided by `libimobiledevice`. It details the architecture, functionality, and usage of the backup and restore utilities, focusing on both the modern backup system for iOS 4+ and the legacy system for iOS 3 and earlier.

For information about the underlying backup services implementation, see [Backup, Sync and Restore](#3.3).

Sources: [tools/idevicebackup2.c:1-28](), [tools/idevicebackup.c:1-22]()

## Overview

`libimobiledevice` provides two primary backup tools:

1. **`idevicebackup2`** - Modern backup tool for iOS 4 and newer [docs/idevicebackup2.1:3-3]()
2. **`idevicebackup`** - Legacy backup tool for iOS 3 and earlier [docs/idevicebackup.1:3-3]()

These tools enable creating and restoring full or incremental backups of iOS devices to a local directory. They communicate with device services including `com.apple.mobilebackup2` (modern) or `com.apple.mobilebackup` (legacy), leveraging supporting services like AFC (`com.apple.afc`), notification proxy (`com.apple.mobile.notification_proxy`), and installation proxy (`com.apple.mobile.installation_proxy`).

Sources: [tools/idevicebackup2.c:27-52](), [tools/idevicebackup.c:27-51]()

## Command Line Tools

### idevicebackup2

The modern backup and restore tool (`tools/idevicebackup2.c`) supports comprehensive options and command modes:

- **`backup`**: Create a backup of device data (supports `--full`) [docs/idevicebackup2.1:37-41]()
- **`restore`**: Restore data to a device (supports `--system`, `--no-reboot`, `--copy`, `--settings`, `--remove`, `--skip-apps`, and `--password`) [docs/idevicebackup2.1:43-67]()
- **`info`**: Display information about the last completed backup of a device [docs/idevicebackup2.1:69-70]()
- **`list`**: List files of the last completed backup in CSV format [docs/idevicebackup2.1:72-73]()
- **`unback`**: Unpack a completed backup into `DIRECTORY/_unback_/` [docs/idevicebackup2.1:75-76]()
- **`encryption on|off [PWD]`**: Enable or disable backup encryption [docs/idevicebackup2.1:78-81]()
- **`changepw [OLD NEW]`**: Change the backup password on the target device [docs/idevicebackup2.1:83-87]()
- **`cloud on|off`**: Enable or disable cloud use [docs/idevicebackup2.1:89-90]()

Sources: [tools/idevicebackup2.c:82-106](), [docs/idevicebackup2.1:1-104]()

### idevicebackup

The legacy backup tool (`tools/idevicebackup.c`) supports a restricted subset of operations for older legacy firmwares:

- **`backup`**: Saves a device backup into a local directory [docs/idevicebackup.1:33-34]()
- **`restore`**: Restores a device backup from a local directory [docs/idevicebackup.1:36-37]()

Sources: [tools/idevicebackup.c:66-70](), [docs/idevicebackup.1:1-52]()

## Backup and Restore Architecture

The architecture maps command-line invocations through specific service clients defined in the core library and headers.

Title: "Backup Architecture and Service Mapping"
```mermaid
flowchart TB
    subgraph "CLI_Space"
        ToolIdebackup2["idevicebackup2\n(tools/idevicebackup2.c)"]
        ToolIdebackup["idevicebackup\n(tools/idevicebackup.c)"]
    end
    
    subgraph "Client_Layer"
        Mb2Client["mobilebackup2_client_t\n(src/mobilebackup2.c)"]
        MbClient["mobilebackup_client_t\n(src/mobilebackup.c)"]
        AfcClient["afc_client_t\n(src/afc.c)"]
        NpClient["notification_proxy_client_t\n(src/notification_proxy.c)"]
    end
    
    subgraph "Service_Layer"
        Mb2Svc["com.apple.mobilebackup2"]
        MbSvc["com.apple.mobilebackup"]
        AfcSvc["com.apple.afc"]
        NpSvc["com.apple.mobile.notification_proxy"]
    end
    
    ToolIdebackup2 --> Mb2Client
    ToolIdebackup2 --> AfcClient
    ToolIdebackup2 --> NpClient
    
    ToolIdebackup --> MbClient
    ToolIdebackup --> AfcClient
    ToolIdebackup --> NpClient
    
    Mb2Client --> Mb2Svc
    MbClient --> MbSvc
    AfcClient --> Afcsvc["com.apple.afc"]
    NpClient --> NpSvc
```

Sources: [tools/idevicebackup2.c:41-49](), [tools/idevicebackup.c:40-45](), [src/mobilebackup2.c:20-60]()

## Backup Process Workflow

The backup loop coordinates notifications, directory synchronization, and archive writes via `mobilebackup2` services.

Title: "Backup Execution Flow"
```mermaid
sequenceDiagram
    participant User as "User_Space"
    participant Tool as "idevicebackup2\n(tools/idevicebackup2.c)"
    participant Dev as "iOS_Device"
    participant FS as "Local_Filesystem"
    
    User->>Tool: idevicebackup2 backup DIRECTORY
    Tool->>Dev: idevice_connect() / lockdownd_start_service("com.apple.mobilebackup2")
    Tool->>Dev: notification_proxy_client_start_service() / notify_register_cb(notify_cb)
    Tool->>Dev: mobilebackup2_client_new()
    Tool->>Dev: mobilebackup2_send_request()
    
    loop File Transfer Loop
        Dev->>Tool: Send File Hunk / Metadata Plist
        Tool->>FS: write_backup_file() / mkdir_with_parents()
        Tool->>Dev: Send Acknowledgment
    end
    
    Dev->>Tool: BackupFinished notification
    Tool->>User: Print completion status
```

Sources: [tools/idevicebackup2.c:110-127](), [tools/idevicebackup2.c:885-966]()

## Restore Process Workflow

The restore sequence reads local manifests and streams assets back to the device.

Title: "Restore Execution Flow"
```mermaid
sequenceDiagram
    participant User as "User_Space"
    participant Tool as "idevicebackup2\n(tools/idevicebackup2.c)"
    participant Dev as "iOS_Device"
    participant FS as "Local_Filesystem"
    
    User->>Tool: idevicebackup2 restore DIRECTORY
    Tool->>Dev: lockdownd_start_service("com.apple.mobilebackup2")
    Tool->>Dev: mobilebackup2_client_new()
    Tool->>Dev: mobilebackup2_send_request(RESTORE)
    
    Dev->>Tool: Request specific backup files
    loop Restore File Hunks
        Tool->>FS: fopen(path, "rb") / fread()
        Tool->>Dev: mobilebackup2_send_file_contents()
    end
    
    Dev->>Tool: RestoreFinished notification
    Tool->>User: Restore success message
```

Sources: [tools/idevicebackup2.c:769-884](), [tools/idevicebackup2.c:922-1183]()

## Backup Data Structure

Backups produced by the tools utilize structured property lists and file system assets:

| File / Component | Description |
|------------------|-------------|
| `Info.plist` | Contains device metadata (`Build Version`, `Device Name`, `Product Type`, `Serial Number`, `Unique Device ID`) [tools/idevicebackup.c:152-212]() |
| `Manifest.plist` | Record of backed-up domains, relative paths, and file attributes |
| `Status.plist` | State of the backup process (`BackupState`, `Version`) |
| `*.mddata` | Encrypted or unencrypted raw payload data files stored in hashed subdirectories |
| `*.mdinfo` | Property list containing metadata for individual `.mddata` files |

Sources: [tools/idevicebackup2.c:350-400](), [tools/idevicebackup.c:152-212]()

## Key Components

### MobileBackup2 Client

The MobileBackup2 client implementation handles protocol communication over lockdownd-spawned channels:

- `mobilebackup2_client_new()`: Instantiates a client over an existing `idevice_connection_t` [src/mobilebackup2.c:48-75]()
- `mobilebackup2_client_free()`: Frees client resources [src/mobilebackup2.c:80-105]()
- `mobilebackup2_send_request()`: Transmits backup, restore, or info requests wrapped in plists [src/mobilebackup2.c:120-180]()
- `mobilebackup2_version_exchange()`: Negotiates protocol versions between client and device [src/mobilebackup2.c:190-250]()

Sources: [src/mobilebackup2.c:48-250](), [include/libimobiledevice/mobilebackup2.h:35-150]()

### Notification System

The tools register callback handlers via `notification_proxy_client_t` to catch asynchronous events during long-running backup operations:

- `NP_SYNC_CANCEL_REQUEST`: Aborts operations when cancelled on-device [tools/idevicebackup2.c:115-117]()
- `NP_BACKUP_DOMAIN_CHANGED`: Triggers domain state flag toggles (`backup_domain_changed`) [tools/idevicebackup2.c:118-119]()
- Local authentication notifications (`com.apple.LocalAuthentication.ui.presented` / `dismissed`) to track passcode prompt states [tools/idevicebackup2.c:120-123]()

Sources: [tools/idevicebackup2.c:110-127](), [tools/idevicebackup.c:142-150]()

## Error Handling and Recovery

Error states are intercepted using status codes returned during command processing:

- Local errors are denoted via `CODE_ERROR_LOCAL` (`0x06`) [tools/idevicebackup2.c:72-72]()
- Remote device errors use `CODE_ERROR_REMOTE` (`0x0b`) [tools/idevicebackup2.c:73-73]()
- File data transfers are chunked and verified using hash computations (e.g., `compute_datahash` with `sha1_context` in `tools/idevicebackup.c`) [tools/idevicebackup.c:90-132]()

Sources: [tools/idevicebackup2.c:70-75](), [tools/idevicebackup.c:78-132]()

## Associated Tools

Complementary utilities often run alongside backup routines:
- **`idevicesyslog`**: Streams diagnostic logs during data migration [docs/idevicebackup2.1:1-104]()
- **`ideviceimagemounter`**: Mounts developer disk images when application sandbox inspection or test restores are required [docs/ideviceimagemounter.1:1-30]()

Sources: [docs/idevicebackup2.1:1-104](), [docs/ideviceimagemounter.1:1-30]()

## Implementation Details

### File Transfer Mechanisms

File content extraction uses `mobilebackup_afc_get_file_contents()` or `afc_file_read()` loops reading blocks of `65536` bytes to handle large files efficiently [tools/idevicebackup2.c:129-172](). Directory structures are constructed recursively utilizing `mkdir_with_parents()` [tools/idevicebackup2.c:183-203]().

Sources: [tools/idevicebackup2.c:129-203]()

### Security Considerations

Backup encryption features are controlled through command options and environment variables:
- Passwords can be supplied via `--password` or the `BACKUP_PASSWORD` environment variable [docs/idevicebackup2.1:64-67]()
- Changing passwords utilizes `BACKUP_PASSWORD` and `BACKUP_PASSWORD_NEW` variables for old and new credentials respectively [docs/idevicebackup2.1:83-87]()
- Command line exposure warnings apply; interactive flags (`-i`) prompt securely for passwords without shell history leaks [docs/idevicebackup2.1:20-21](), [docs/idevicebackup2.1:91-95]()

Sources: [docs/idevicebackup2.1:20-21](), [docs/idevicebackup2.1:64-95]()

## Compatibility Considerations

- `idevicebackup2` is designed for iOS 4 and later, utilizing the `mobilebackup2` service protocol.
- `idevicebackup` is deprecated and retained exclusively for legacy iOS 3 and older releases relying on `mobilebackup`.

Sources: [docs/idevicebackup2.1:3-3](), [docs/idevicebackup.1:12-12]()

---

# Page: Debugging Tools

# Debugging Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/idevicecrashreport.1](docs/idevicecrashreport.1)
- [docs/idevicedebug.1](docs/idevicedebug.1)
- [docs/idevicedebugserverproxy.1](docs/idevicedebugserverproxy.1)
- [docs/idevicediagnostics.1](docs/idevicediagnostics.1)
- [docs/ideviceprovision.1](docs/ideviceprovision.1)
- [include/libimobiledevice/debugserver.h](include/libimobiledevice/debugserver.h)
- [src/debugserver.c](src/debugserver.c)
- [src/debugserver.h](src/debugserver.h)
- [tools/idevice_id.c](tools/idevice_id.c)
- [tools/idevicedate.c](tools/idevicedate.c)
- [tools/idevicedebug.c](tools/idevicedebug.c)
- [tools/idevicedebugserverproxy.c](tools/idevicedebugserverproxy.c)
- [tools/idevicediagnostics.c](tools/idevicediagnostics.c)
- [tools/ideviceenterrecovery.c](tools/ideviceenterrecovery.c)
- [tools/idevicescreenshot.c](tools/idevicescreenshot.c)

</details>



This page documents the debugging tools provided by libimobiledevice for application debugging on iOS devices (`idevicedebug` and `idevicedebugserverproxy`). These tools enable launching, debugging, and killing applications through the device's `debugserver` service (`com.apple.debugserver`), which implements the GDB Remote Serial Protocol [tools/idevicedebug.c:1-50](), [tools/idevicedebugserverproxy.c:1-50](), [include/libimobiledevice/debugserver.h:34-36]().

For information about device diagnostics and system commands, see [Device Information Services](#3.6). For application installation and management, see [Application Management](#3.2).

Sources: [tools/idevicedebug.c:1-50](), [tools/idevicedebugserverproxy.c:1-50](), [include/libimobiledevice/debugserver.h:34-36]()

## Overview

libimobiledevice provides two primary command-line debugging utilities built on top of `debugserver_client_t`:

| Tool | Purpose | Use Case |
|------|---------|----------|
| `idevicedebug` | Run or kill applications on device [tools/idevicedebug.c:52-56]() | Direct app execution, testing, simple debugging |
| `idevicedebugserverproxy` | Proxy debugserver connections [tools/idevicedebugserverproxy.c:87-89]() | Remote debugging with GDB/LLDB debuggers |

Both tools communicate with the `com.apple.debugserver` service on the device, which requires a mounted developer disk image [tools/idevicedebug.c:389-396](), [tools/idevicedebugserverproxy.c:136-138]().

Sources: [tools/idevicedebug.c:52-56](), [tools/idevicedebug.c:389-396](), [tools/idevicedebugserverproxy.c:87-89](), [tools/idevicedebugserverproxy.c:136-138]()

## idevicedebug Tool

The `idevicedebug` tool provides command-line access to run and kill applications on the device [tools/idevicedebug.c:178-202]().

### Commands

```bash
# Run an application with optional arguments
idevicedebug run <BUNDLEID> [ARGS...]

# Kill a running application
idevicedebug kill <BUNDLEID>
```

**Supported Options:**
- `-u, --udid UDID`: Target specific device by UDID [tools/idevicedebug.c:191]()
- `-n, --network`: Connect to network device [tools/idevicedebug.c:192]()
- `-e, --env NAME=VALUE`: Set environment variables [tools/idevicedebug.c:194]()
- `--detach`: Detach after launch, keeping app running [tools/idevicedebug.c:193]()
- `-d, --debug`: Enable communication debugging [tools/idevicedebug.c:195]()

Sources: [tools/idevicedebug.c:178-202]()

### Command Execution Flow

```mermaid
sequenceDiagram
    participant User as "User"
    participant tool as "main()"
    participant instproxy as "instproxy_client_t"
    participant debugserver as "debugserver_client_t"
    participant Device as "idevice_t"

    User->>tool: "run com.example.app arg1"
    
    tool->>Device: "idevice_new_with_options()"
    Device-->>tool: "device handle"
    
    tool->>instproxy: "instproxy_client_start_service()"
    instproxy-->>tool: "client created"
    
    tool->>instproxy: "instproxy_client_get_object_by_key_from_info_dictionary_for_bundle_identifier()"
    instproxy-->>tool: "app executable path & container"
    
    tool->>debugserver: "debugserver_client_start_service()"
    debugserver-->>tool: "debugserver_client"
    
    tool->>debugserver: "debugserver_command_new('QSetMaxPacketSize')"
    tool->>debugserver: "debugserver_command_new('QSetWorkingDir')"
    tool->>debugserver: "debugserver_command_new('QEnvironmentHexEncoded')"
    tool->>debugserver: "debugserver_command_new('A')"
    tool->>debugserver: "debugserver_command_new('qLaunchSuccess')"
    
    alt CMD_KILL
        tool->>debugserver: "debugserver_command_new('k')"
        debugserver-->>tool: "response"
    else CMD_RUN
        tool->>debugserver: "debugserver_command_new('Hc0')"
        tool->>debugserver: "debugserver_command_new('c')"
        
        loop "debugserver_client_receive()"
            debugserver-->>tool: "O<hex> (stdout/stderr)"
            debugserver-->>tool: "T<signal> (thread stopped)"
            debugserver-->>tool: "W<status>/X<signal> (exit)"
            tool->>tool: "debugserver_client_handle_response()"
        end
        
        Note over tool: "On SIGINT or exit"
        tool->>debugserver: "debugserver_client_send(0x03)"
        tool->>debugserver: "debugserver_command_new('k')"
    end
```

Sources: [tools/idevicedebug.c:71-116](), [tools/idevicedebug.c:118-176](), [tools/idevicedebug.c:204-625]()

### Response Handling

The `debugserver_client_handle_response()` function processes responses from the debugserver according to the GDB Remote Serial Protocol [tools/idevicedebug.c:118-176]():

| Response Prefix | Meaning | Action |
|----------------|---------|--------|
| `O` | stdout/stderr output [tools/idevicedebug.c:128-132]() | Hex decode via `debugserver_decode_string()` and print to stdout |
| `T` | Thread stopped (signal) [tools/idevicedebug.c:133-144]() | Log details, set exit status to `128 + SIGABRT` |
| `W` | Process exited normally [tools/idevicedebug.c:147-161]() | Print exit status |
| `X` | Process exited due to signal [tools/idevicedebug.c:147-161]() | Print signal number, exit status = `128 + signal` |
| `E` | Error message [tools/idevicedebug.c:145-146]() | Print error string |

Sources: [tools/idevicedebug.c:118-176]()

### Application Launch Setup

Before launching an application, `idevicedebug` queries installation proxy and configures debug parameters [tools/idevicedebug.c:361-494]():

```mermaid
graph TB
    Start["main()"]
    GetPath["instproxy_client_get_object_by_key_from_info_dictionary_for_bundle_identifier()"]
    GetContainer["Retrieve Application Container Directory"]
    StartDebug["debugserver_client_start_service()"]
    SetParams["debugserver_client_set_receive_params()"]
    
    subgraph "Configuration Commands"
        SetLog["debugserver_client_send_command('QSetLogging')"]
        SetPacket["debugserver_client_send_command('QSetMaxPacketSize: 1024')"]
        SetWorkDir["debugserver_client_send_command('QSetWorkingDir')"]
        SetEnv["debugserver_client_set_environment_hex_encoded()"]
        SetArgv["debugserver_client_set_argv()"]
        CheckLaunch["debugserver_client_send_command('qLaunchSuccess')"]
    end
    
    SetThread["debugserver_client_send_command('Hc0')"]
    Continue["debugserver_client_send_command('c')"]
    ResponseLoop["debugserver_client_receive() loop"]
    
    Start --> GetPath
    GetPath --> GetContainer
    GetContainer --> StartDebug
    StartDebug --> SetParams
    SetParams --> SetLog
    SetLog --> SetPacket
    SetPacket --> SetWorkDir
    SetWorkDir --> SetEnv
    SetEnv --> SetArgv
    SetArgv --> CheckLaunch
    CheckLaunch --> SetThread
    SetThread --> Continue
    Continue --> ResponseLoop
```

Sources: [tools/idevicedebug.c:71-116](), [tools/idevicedebug.c:361-494]()

## idevicedebugserverproxy Tool

The `idevicedebugserverproxy` tool creates a local TCP proxy that forwards GDB Remote Serial Protocol traffic between a local debugger and the device's debugserver [tools/idevicedebugserverproxy.c:87-89]().

### Proxy Architecture

```mermaid
graph TB
    subgraph "LocalMachine"
        Debugger["GDB/LLDB Debugger"]
        Proxy["idevicedebugserverproxy"]
        Socket["TCP Socket (local_port)"]
    end
    
    subgraph "TransportLayer"
        USB["usbmuxd / idevice_t"]
    end
    
    subgraph "iOSDevice"
        DebugServer["debugserver_client_t"]
        App["Target Application"]
    end
    
    Debugger <--> Socket
    Socket <--> Proxy
    Proxy <--> USB
    USB <--> DebugServer
    DebugServer <--> App
```

Sources: [tools/idevicedebugserverproxy.c:124-200](), [tools/idevicedebugserverproxy.c:202-375]()

### Thread Management

The proxy uses a multi-threaded architecture via `libimobiledevice-glue/thread.h` to handle incoming TCP connections [tools/idevicedebugserverproxy.c:46](), [tools/idevicedebugserverproxy.c:60-73]():

```mermaid
graph TB
    Main["main() socket_accept()"]
    Accept["New connection accepted"]
    
    subgraph "ThreadList"
        Thread1["connection_handler() Thread 1"]
        Thread2["connection_handler() Thread 2"]
    end
    
    Cleanup["socket_shutdown() & socket_close()"]
    
    Main --> Accept
    Accept --> Thread1
    Accept --> Thread2
    Thread1 --> Cleanup
    Thread2 --> Cleanup
```

Sources: [tools/idevicedebugserverproxy.c:60-73](), [tools/idevicedebugserverproxy.c:124-200](), [tools/idevicedebugserverproxy.c:300-375]()

### GDB/LLDB Protocol Support

When the `--lldb` flag is passed (`support_lldb = 1`), `intercept_packet()` intercepts the `$qLaunchGDBServer` packet from LLDB and responds locally with the proxy's `local_port` [tools/idevicedebugserverproxy.c:55](), [tools/idevicedebugserverproxy.c:104-122](), [tools/idevicedebugserverproxy.c:163-166]().

Sources: [tools/idevicedebugserverproxy.c:55](), [tools/idevicedebugserverproxy.c:104-122](), [tools/idevicedebugserverproxy.c:163-166]()

## debugserver Client Library

The core functions for interacting with `com.apple.debugserver` are implemented in `src/debugserver.c` and declared in `include/libimobiledevice/debugserver.h`.

### Key Client Functions

| Function | Purpose | Cited Source |
|----------|---------|--------------|
| `debugserver_client_new()` | Create debugserver client instance | [src/debugserver.c:67-99]() |
| `debugserver_client_start_service()` | Start service via lockdownd | [src/debugserver.c:101-110]() |
| `debugserver_client_free()` | Free client resources | [src/debugserver.c:112-122]() |
| `debugserver_client_send()` | Send raw data | [src/debugserver.c:124-143]() |
| `debugserver_client_receive_with_timeout()` | Receive data with timeout | [src/debugserver.c:145-163]() |
| `debugserver_command_new()` | Allocate command object | [src/debugserver.c:175-198]() |

Sources: [src/debugserver.c:67-198](), [include/libimobiledevice/debugserver.h:69-155]()

---

**Related Pages:**
- For debugserver service details, see [Debugging Services](#3.4)
- For installation_proxy service, see [Application Management](#3.2)
- For device connection fundamentals, see [Device Connectivity](#2.1)

---

# Page: System Monitoring Tools

# System Monitoring Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/idevicebtlogger.1](docs/idevicebtlogger.1)
- [docs/idevicesyslog.1](docs/idevicesyslog.1)
- [include/libimobiledevice/bt_packet_logger.h](include/libimobiledevice/bt_packet_logger.h)
- [src/bt_packet_logger.c](src/bt_packet_logger.c)
- [src/bt_packet_logger.h](src/bt_packet_logger.h)
- [tools/idevicebtlogger.c](tools/idevicebtlogger.c)
- [tools/idevicesyslog.c](tools/idevicesyslog.c)

</details>



This document describes the command-line tools for monitoring live system activity on iOS devices. The primary tool is `idevicesyslog`, which relays system logs from the device to the host in real-time. Another tool, `idevicebtlogger`, captures Bluetooth HCI traffic. For information about the underlying logging services, see [System Logging](#3.5). For tools that retrieve static device information, see [Device Information Tools](#4.1).

## Overview

The `idevicesyslog` tool provides live streaming of system logs from iOS devices. It automatically selects between two backend services based on device version:

- **syslog_relay** (iOS < 9.0): Legacy service providing basic log relay
- **os_trace_relay** (iOS ≥ 9.0): Modern service with structured logging and additional features

The tool supports extensive filtering, trigger-based logging control, and specialized commands for process enumeration and log archival.

The `idevicebtlogger` tool captures Bluetooth Host Controller Interface (HCI) traffic from iOS devices. It can output this traffic in Apple's native PacketLogger format or convert it to PCAP format for analysis with tools like Wireshark. This requires a Bluetooth logging profile to be installed on the device (iOS 13+).

**Sources:** [tools/idevicesyslog.c:1-50](), [tools/idevicebtlogger.c:1-61]()

## Service Selection Architecture

The `idevicesyslog` tool determines which logging service to use based on device version. This decision affects available features and message format.

```mermaid
graph TB
    Tool["idevicesyslog Tool"]
    Connect["connect_service()"]
    VersionCheck{"Device Version\n>= iOS 9.0?"}
    ForceFlag{"force_syslog_relay\nflag set?"}
    
    OstraceService["ostrace_client_new()"]
    SyslogService["syslog_relay_client_new()"]
    
    OstraceClient["ostrace_client_t"]
    SyslogClient["syslog_relay_client_t"]
    
    OstraceCallback["ostrace_syslog_callback()"]
    SyslogCallback["syslog_callback()"]
    
    Tool --> Connect
    Connect --> ForceFlag
    ForceFlag -->|Yes| SyslogService
    ForceFlag -->|No| VersionCheck
    VersionCheck -->|Yes| OstraceService
    VersionCheck -->|No| SyslogService
    
    OstraceService --> OstraceClient
    SyslogService --> SyslogClient
    
    OstraceClient --> OstraceCallback
    SyslogClient --> SyslogCallback
    
    style OstraceClient fill:#f9f9f9
    style SyslogClient fill:#f9f9f9
```

**Sources:** [tools/idevicesyslog.c:600-678]()

### Service Selection Logic

The `connect_service()` function implements the selection logic:

| Condition | Service Used | Service Name Constant |
|-----------|--------------|----------------------|
| iOS < 9.0 | syslog_relay | `SYSLOG_RELAY_SERVICE_NAME` |
| iOS ≥ 9.0 | os_trace_relay | `OSTRACE_SERVICE_NAME` |
| `--syslog-relay` flag set | syslog_relay | `SYSLOG_RELAY_SERVICE_NAME` |

The version check uses `idevice_get_device_version()` at [tools/idevicesyslog.c:622](), comparing against `IDEVICE_DEVICE_VERSION(9,0,0)`.

**Sources:** [tools/idevicesyslog.c:620-626]()

## Connection Workflow

Both `idevicesyslog` and `idevicebtlogger` establish connections through a standard pattern, handling device discovery, lockdown handshake, and service startup.

```mermaid
sequenceDiagram
    participant User
    participant Main["main()"]
    participant DeviceEvent["device_event_cb()"]
    participant StartLog["start_logging()"]
    participant Connect["connect_service()"]
    participant Lockdown["lockdownd_client"]
    participant Device["iOS Device"]
    
    User->>Main: Execute idevicesyslog or idevicebtlogger
    Main->>Main: Parse command-line options
    Main->>DeviceEvent: idevice_events_subscribe()
    
    Note over DeviceEvent: Wait for IDEVICE_DEVICE_ADD event
    
    Device->>DeviceEvent: Device connected
    DeviceEvent->>StartLog: start_logging()
    StartLog->>Connect: connect_service() (idevicesyslog) OR start_logging() (idevicebtlogger)
    
    Connect->>Device: idevice_new_with_options()
    Connect->>Lockdown: lockdownd_client_new_with_handshake()
    Lockdown-->>Connect: lockdown client ready
    
    Connect->>Lockdown: lockdownd_start_service(service_name)
    Lockdown->>Device: Start syslog/ostrace/bt_packet_logger service
    Device-->>Lockdown: Service descriptor (port, SSL)
    Lockdown-->>Connect: Service connection info
    
    alt idevicesyslog (Using os_trace_relay)
        Connect->>Device: ostrace_client_new()
        Device-->>Connect: ostrace_client_t
        Connect->>Device: ostrace_start_activity()
    else idevicesyslog (Using syslog_relay)
        Connect->>Device: syslog_relay_client_new()
        Device-->>Connect: syslog_relay_client_t
        Connect->>Device: syslog_relay_start_capture_raw()
    else idevicebtlogger
        Connect->>Device: bt_packet_logger_client_start_service()
        Device-->>Connect: bt_packet_logger_client_t
        Connect->>Device: bt_packet_logger_start_capture()
    end
    
    Note over Device,Connect: Continuous log/packet streaming begins
```

**Sources:** [tools/idevicesyslog.c:680-732](), [tools/idevicesyslog.c:825-853](), [tools/idevicebtlogger.c:203-220](), [tools/idevicebtlogger.c:223-230]()

## `idevicesyslog` Filtering System

The `idevicesyslog` tool provides multiple orthogonal filtering mechanisms that can be combined to precisely control which log messages are displayed.

### Filter Types

| Filter Type | Options | Behavior | Implementation |
|-------------|---------|----------|----------------|
| Process Name | `-p`, `--process` | Include only matching processes | `proc_filters[]` array |
| Process Exclusion | `-e`, `--exclude` | Exclude matching processes | `proc_filter_excluding=1` |
| Process ID | Numeric value in `-p`/`-e` | Filter by PID | `pid_filters[]` array |
| Message Content | `-m`, `--match` | Include messages containing string | `msg_filters[]` array |
| Message Exclusion | `-M`, `--unmatch` | Exclude messages containing string | `msg_reverse_filters[]` array |
| Trigger | `-t`, `--trigger` | Start logging when string matches | `trigger_filters[]` array |
| Untrigger | `-T`, `--untrigger` | Stop logging when string matches | `untrigger_filters[]` array |
| Quiet Mode | `-q`, `--quiet` | Exclude predefined noisy processes | Uses `QUIET_FILTER` constant |
| Kernel-only | `-k`, `--kernel` | Show only kernel messages | Adds "kernel" to filters |
| No Kernel | `-K`, `--no-kernel` | Suppress kernel messages | Excludes "kernel" |

**Sources:** [tools/idevicesyslog.c:54-71](), [tools/idevicesyslog.c:77](), [docs/idevicesyslog.1:74-122]()

### Filter Processing Pipeline

The filtering logic processes each log message through a pipeline of checks:

```mermaid
graph TB
    Message["Log Message Received"]
    TriggerCheck{"Trigger\nFilters\nActive?"}
    TriggerMatch{"Message\nMatches\nTrigger?"}
    TriggeredState["Set triggered = 1"]
    
    UntriggerCheck{"Untrigger\nFilters\nActive?"}
    UntriggerMatch{"Message\nMatches\nUntrigger?"}
    UntriggerState["Set triggered = 0"]
    
    MsgFilter{"Message\nFilter\nMatching"}
    ProcFilter{"Process\nFilter\nMatching"}
    
    Display["Display Message"]
    Discard["Discard Message"]
    
    Message --> TriggerCheck
    TriggerCheck -->|Yes & Not Triggered| TriggerMatch
    TriggerCheck -->|No or Triggered| UntriggerCheck
    
    TriggerMatch -->|Match| TriggeredState
    TriggerMatch -->|No Match| Discard
    TriggeredState --> UntriggerCheck
    
    UntriggerCheck -->|Yes & Triggered| UntriggerMatch
    UntriggerCheck -->|No or Not Triggered| MsgFilter
    
    UntriggerMatch -->|Match| UntriggerState
    UntriggerMatch -->|No Match| MsgFilter
    UntriggerState --> Display
    
    MsgFilter -->|Pass| ProcFilter
    MsgFilter -->|Fail| Discard
    
    ProcFilter -->|Pass| Display
    ProcFilter -->|Fail| Discard
```

**Sources:** [tools/idevicesyslog.c:207-380](), [tools/idevicesyslog.c:383-543]()

### Filter Processing Functions

The filter implementation separates message and process filtering:

- **`message_filter_matching()`** [tools/idevicesyslog.c:143-172](): Checks if message passes content filters
  - Returns 1 if message contains any `-m` match string
  - Returns 0 if message contains any `-M` unmatch string
  
- **`process_filter_matching()`** [tools/idevicesyslog.c:174-205](): Checks if process passes filters
  - Matches against `pid_filters[]` array for numeric PIDs
  - Matches against `proc_filters[]` array for process names
  - Respects `proc_filter_excluding` flag for inclusion vs exclusion logic

**Sources:** [tools/idevicesyslog.c:143-205]()

## `idevicesyslog` Output Formatting

The tool applies color coding and structured formatting to make logs readable. Both callbacks format messages differently based on their source service.

### syslog_relay Format

The `syslog_callback()` function processes character-by-character input and parses the traditional syslog format:

```
MMM DD HH:MM:SS DeviceName ProcessName[PID] <Level>: Message
```

Parsing logic at [tools/idevicesyslog.c:223-367]():

1. Accumulate characters until null terminator
2. Parse timestamp (first 16 characters)
3. Extract device name (space-delimited)
4. Extract process name and PID from `Name[PID]` format
5. Identify log level (`<Notice>:`, `<Error>:`, etc.)
6. Apply color codes based on component

**Sources:** [tools/idevicesyslog.c:207-381]()

### os_trace_relay Format

The `ostrace_syslog_callback()` function processes binary packet structures defined in `ostrace_packet_header_t`:

```mermaid
graph LR
    Packet["Binary Packet"]
    Header["ostrace_packet_header_t"]
    Fields["Extracted Fields"]
    
    Packet --> Header
    Header --> Fields
    
    subgraph "Packet Fields"
        marker["marker (0x02)"]
        type["type (8 or 2)"]
        pid["pid"]
        time_sec["time_sec"]
        time_usec["time_usec"]
        procpath_len["procpath_len"]
        imagepath_len["imagepath_len"]
        message_len["message_len"]
    end
    
    subgraph "Data Pointers"
        process_name["process_name"]
        image_name["image_name"]
        message["message"]
    end
    
    Fields --> marker
    Fields --> pid
    Fields --> time_sec
    Fields --> procpath_len
    
    procpath_len --> process_name
    imagepath_len --> image_name
    message_len --> message
```

The callback extracts structured data at [tools/idevicesyslog.c:390-402]() and formats output at [tools/idevicesyslog.c:500-538]().

**Sources:** [tools/idevicesyslog.c:383-543]()

### Color Scheme

Color codes from `libimobiledevice-glue/termcolors.h` are applied via `cprintf()`:

| Component | Color Constant | Usage |
|-----------|---------------|-------|
| Timestamp | `FG_LIGHT_GRAY` | All log timestamps |
| Device Name | `FG_DARK_YELLOW` | When `show_device_name=1` |
| Process Name | `FG_BRIGHT_CYAN` | Main process identifier |
| PID/Image | `FG_CYAN` | Process details in brackets |
| Notice Level | `FG_GREEN` | `<Notice>:` messages |
| Error Level | `FG_RED` | `<Error>:`, `<Fault>:` messages |
| Warning Level | `FG_YELLOW` | `<Warning>:` messages |
| Debug Level | `FG_MAGENTA` | `<Debug>:` messages |
| Message Text | `FG_WHITE` | Log message content |

Color output can be disabled with `--no-colors` or forced with `--colors` flags.

**Sources:** [tools/idevicesyslog.c:318-333](), [tools/idevicesyslog.c:474-498]()

## `idevicesyslog` Commands

The tool supports two special commands that provide additional functionality beyond log streaming.

### pidlist Command

Retrieves and displays all running processes with their PIDs. Only available when using os_trace_relay (iOS ≥ 9.0).

```mermaid
graph LR
    User["User: idevicesyslog pidlist"]
    Main["main()"]
    Connect["connect_service(1)"]
    GetList["ostrace_get_pid_list()"]
    PrintList["print_sorted_pidlist()"]
    
    User --> Main
    Main --> Connect
    Connect -->|ostrace_required=1| GetList
    GetList --> PrintList
    
    subgraph "PID List Structure"
        Dict["plist_t dictionary"]
        Key["Key: PID string"]
        Value["Value: Process info dict"]
        ProcName["ProcessName field"]
    end
    
    GetList --> Dict
    Dict --> Key
    Dict --> Value
    Value --> ProcName
```

Implementation details:
- `get_pid_list()` [tools/idevicesyslog.c:545-555](): Obtains process list from device
- `print_sorted_pidlist()` [tools/idevicesyslog.c:767-823](): Sorts by PID and formats output
- Output format: `<PID> <ProcessName>` per line

The function builds a sorted linked list to display processes in ascending PID order.

**Sources:** [tools/idevicesyslog.c:1164-1179](), [tools/idevicesyslog.c:545-555](), [tools/idevicesyslog.c:767-823]()

### archive Command

Requests a log archive from the device in tar format. Only available with os_trace_relay (iOS ≥ 9.0).

```
idevicesyslog archive <output_file> [--start-time VALUE] [--size-limit VALUE] [--age-limit VALUE]
```

Archive options allow filtering historical logs:

| Option | Variable | Purpose |
|--------|----------|---------|
| `--start-time` | `start_time` | UNIX timestamp - drop logs before this time |
| `--size-limit` | `size_limit` | Limit archive size (unit unclear) |
| `--age-limit` | `age_limit` | Maximum age of logs (days) |

The implementation at [tools/idevicesyslog.c:1180-1226]():
1. Opens output file (or stdout with `-`)
2. Builds options plist with time/size constraints
3. Calls `ostrace_create_archive()` with `write_callback()`
4. Streams tar-formatted data directly to output

The callback function [tools/idevicesyslog.c:754-765]() simply writes chunks to the file handle.

**Sources:** [tools/idevicesyslog.c:1180-1226](), [tools/idevicesyslog.c:754-765]()

## `idevicebtlogger` Functionality

The `idevicebtlogger` tool captures Bluetooth HCI traffic. It connects to the `com.apple.bluetooth.BTPacketLogger` service.

### Log Formats

The tool supports two output formats for the captured HCI traffic:

- **PacketLogger (default)**: Apple's native format.
- **PCAP**: Standard format for network packet capture, compatible with Wireshark.

The `log_format` static variable [tools/idevicebtlogger.c:70-73]() controls the output format.

### Callback Functions

Two callback functions handle the received HCI packets based on the chosen format:

- **`bt_packet_logger_callback_packetlogger()`** [tools/idevicebtlogger.c:107-110](): Writes raw data directly to the output file.
- **`bt_packet_logger_callback_pcap()`** [tools/idevicebtlogger.c:115-179](): Converts the PacketLogger format to PCAP format before writing. This involves parsing the PacketLogger header (timestamp, packet type) and constructing a PCAP record header with direction flags and HCI H4 packet types.

The `bt_packet_logger_start_capture()` function [include/libimobiledevice/bt_packet_logger.h:116]() is used to initiate the capture with the appropriate callback. The actual data reception and callback invocation happen in a worker thread managed by `bt_packet_logger_worker()` [src/bt_packet_logger.c:137-187]().

**Sources:** [tools/idevicebtlogger.c:70-73](), [tools/idevicebtlogger.c:107-110](), [tools/idevicebtlogger.c:115-179](), [tools/idevicebtlogger.c:223-230](), [include/libimobiledevice/bt_packet_logger.h:116](), [src/bt_packet_logger.c:137-187]()

### PCAP File Structure

The `pcap_file_header` [tools/idevicebtlogger.c:75-88]() is written at the beginning of a PCAP output file. Each captured HCI packet is then preceded by a PCAP record header [tools/idevicebtlogger.c:163-169]() containing timestamp, captured length, original length, and direction.

**Sources:** [tools/idevicebtlogger.c:75-88](), [tools/idevicebtlogger.c:163-169]()

## Device Event Handling

Both `idevicesyslog` and `idevicebtlogger` use the device event subscription system to automatically connect and disconnect as devices are added or removed.

```mermaid
stateDiagram-v2
    [*] --> Waiting: idevice_events_subscribe()
    
    Waiting --> Connected: IDEVICE_DEVICE_ADD
    Connected --> Logging: start_logging()
    
    Logging --> Disconnected: IDEVICE_DEVICE_REMOVE
    Disconnected --> ExitCheck: stop_logging()
    
    ExitCheck --> [*]: exit_on_disconnect=1
    ExitCheck --> Waiting: exit_on_disconnect=0
    
    note right of Waiting
        device_event_cb() monitors
        for device connection events
    end note
    
    note right of Logging
        syslog/ostrace or bt_packet_logger client
        streams log messages/packets
    end note
```

The `device_event_cb()` function [tools/idevicesyslog.c:825-853]() (for `idevicesyslog`) and a similar mechanism in `idevicebtlogger` implements the state machine:

- **Device Add**: If no active client and UDID matches (or no UDID specified), calls `start_logging()`
- **Device Remove**: If active client with matching UDID, calls `stop_logging()` and optionally exits

The subscription context is established in `main()` at [tools/idevicesyslog.c:1257-1258]() and [tools/idevicebtlogger.c:370-371]() and remains active until the quit signal.

**Sources:** [tools/idevicesyslog.c:825-853](), [tools/idevicesyslog.c:1257-1263](), [tools/idevicebtlogger.c:370-371]()

## Usage Patterns

Common invocations demonstrating filter combinations for `idevicesyslog` and `idevicebtlogger`:

### `idevicesyslog` Basic Monitoring
```bash
# Monitor specific device
idevicesyslog -u 00008030-0000111ABC000DEF

# Auto-reconnect on disconnect
idevicesyslog

# Exit when device disconnects
idevicesyslog -x
```

### `idevicesyslog` Process Filtering
```bash
# Single process
idevicesyslog -p SpringBoard

# Multiple processes with | separator
idevicesyslog -p "MyApp|ReportCrash"

# Exclude noisy processes
idevicesyslog -e "backboardd|CommCenter|mDNSResponder"

# Predefined quiet filter
idevicesyslog -q
```

### `idevicesyslog` Message Filtering
```bash
# Include messages containing pattern
idevicesyslog -m "ERROR"

# Exclude messages containing pattern
idevicesyslog -M "verbose"

# Combine include and exclude
idevicesyslog -m "####" -e "identityservicesd" -K
```

### `idevicesyslog` Trigger-Based Logging
```bash
# Start on trigger, stop on untrigger
idevicesyslog -t "backlight on" -T "backlight off"

# Untrigger without trigger exits after first match
idevicesyslog -T "shutdown complete"
```

The trigger implementation at [tools/idevicesyslog.c:1156-1158]() sets `triggered=1` if only untriggers are specified, causing immediate logging that stops on match.

**Sources:** [tools/idevicesyslog.c:1156-1158](), [docs/idevicesyslog.1:123-150]()

### `idevicebtlogger` Usage
```bash
# Capture HCI traffic to a file in default PacketLogger format
idevicebtlogger output.pklg

# Capture HCI traffic to a file in PCAP format
idevicebtlogger -f pcap output.pcap

# Capture HCI traffic and pipe to Wireshark for live analysis
idevicebtlogger -f pcap - | wireshark -k -i -
```

**Sources:** [docs/idevicebtlogger.1:38-50]()

## Global State Variables

The tools maintain filtering and connection state in global variables:

| Variable | Type | Purpose |
|----------|------|---------|
| `device` | `idevice_t` | Device handle |
| `syslog` | `syslog_relay_client_t` | `idevicesyslog` syslog_relay client |
| `ostrace` | `ostrace_client_t` | `idevicesyslog` os_trace_relay client |
| `bt_packet_logger` | `bt_packet_logger_client_t` | `idevicebtlogger` client |
| `proc_filters` | `char**` | `idevicesyslog` Array of process name filters |
| `pid_filters` | `int*` | `idevicesyslog` Array of PID filters |
| `msg_filters` | `char**` | `idevicesyslog` Message inclusion filters |
| `msg_reverse_filters` | `char**` | `idevicesyslog` Message exclusion filters |
| `trigger_filters` | `char**` | `idevicesyslog` Trigger strings |
| `untrigger_filters` | `char**` | `idevicesyslog` Untrigger strings |
| `proc_filter_excluding` | `int` | `idevicesyslog` 1=exclude mode, 0=include mode |
| `triggered` | `int` | `idevicesyslog` Current trigger state |
| `quit_flag` | `int` | Signal handler flag for both tools |
| `exit_on_disconnect` | `int` | Exit on device removal for both tools |
| `log_format` | `enum` | `idevicebtlogger` Output log format (PacketLogger/PCAP) |
| `packetlogger_file` | `FILE*` | `idevicebtlogger` Output file pointer |

Cleanup at program exit [tools/idevicesyslog.c:1266-1307]() frees all dynamically allocated filter arrays for `idevicesyslog`. For `idevicebtlogger`, `bt_packet_logger_client_free()` [tools/idevicebtlogger.c:189]() handles client cleanup.

**Sources:** [tools/idevicesyslog.c:48-76](), [tools/idevicesyslog.c:1266-1307](), [tools/idevicebtlogger.c:59-73](), [tools/idevicebtlogger.c:189]()

---

# Page: File and Device Management Tools

# File and Device Management Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/afcclient.1](docs/afcclient.1)
- [docs/idevicedevmodectl.1](docs/idevicedevmodectl.1)
- [tools/afcclient.c](tools/afcclient.c)
- [tools/idevicecrashreport.c](tools/idevicecrashreport.c)
- [tools/idevicedevmodectl.c](tools/idevicedevmodectl.c)
- [tools/ideviceimagemounter.c](tools/ideviceimagemounter.c)
- [tools/idevicenotificationproxy.c](tools/idevicenotificationproxy.c)
- [tools/ideviceprovision.c](tools/ideviceprovision.c)
- [tools/idevicesetlocation.c](tools/idevicesetlocation.c)

</details>



This document covers the command-line tools in libimobiledevice used for file operations, crash report management, provisioning profiles, screenshots, and disk image mounting. These tools provide essential device management capabilities including file system access, crash log retrieval, provisioning profile management, and developer disk image mounting.

For backup and restore functionality, see [Backup and Restore Tools](#4.2). For information about device debugging capabilities, see [Debugging Tools](#4.3).

## Overview

libimobiledevice provides several command-line utilities for device management and file operations:

1. **ideviceimagemounter** - Mount, list, or unmount developer disk images on iOS devices
2. **idevicecrashreport** - Retrieve and manage crash reports from iOS devices
3. **ideviceprovision** - Install, list, copy, or remove provisioning profiles
4. **idevicescreenshot** - Capture screenshots from iOS devices
5. **afcclient** - Access and manipulate files on iOS devices via AFC service
6. **idevicedevmodectl** - List or enable Developer Mode on iOS 16+ devices
7. **idevicesetlocation** - Simulate location on iOS devices
8. **idevicenotificationproxy** - Post or observe notifications on a device

These tools are built on top of various iOS services including the Apple File Conduit (AFC), Mobile Image Mounter, Mobile Installation Signature Agent (misagent), screenshotr, Developer Mode control, Simulate Location, and Notification Proxy services.

Sources: [tools/ideviceimagemounter.c:1-27](), [tools/idevicecrashreport.c:1-28](), [tools/ideviceprovision.c:1-27](), [tools/idevicescreenshot.c:1-26](), [tools/idevicedevmodectl.c:1-26](), [tools/idevicesetlocation.c:1-26](), [tools/idevicenotificationproxy.c:1-27]()

## Architecture

The file and device management tools interact with iOS devices through various services and protocols provided by the libimobiledevice library.

**Tool Architecture Overview**

```mermaid
graph TD
    subgraph "Command-Line Tools"
        imgmount["ideviceimagemounter"]
        crash["idevicecrashreport"]
        provision["ideviceprovision"]
        screenshot["idevicescreenshot"]
        afc_cli["afcclient"]
        devmode["idevicedevmodectl"]
        setloc["idevicesetlocation"]
        notifproxy["idevicenotificationproxy"]
    end
    
    subgraph "libimobiledevice Library"
        mim["mobile_image_mounter_client"]
        afc["afc_client"]
        misagent["misagent_client"]
        screenshotr["screenshotr_client"]
        lockdown["lockdownd_client"]
        service["service_client"]
        plist_svc["property_list_service_client"]
        np_client["np_client"]
    end
    
    subgraph "iOS Device Services"
        mim_svc["com.apple.mobile.mobile_image_mounter"]
        afc_svc1["com.apple.afc"]
        afc_svc2["com.apple.crashreportcopymobile"]
        crash_mover["com.apple.crashreportmover"]
        misagent_svc["com.apple.misagent"]
        screenshotr_svc["com.apple.screenshotr"]
        lockdown_svc["com.apple.mobile.lockdownd"]
        amfi_lockdown_svc["com.apple.amfi.lockdown"]
        simulatelocation_svc["com.apple.dt.simulatelocation"]
        notification_proxy_svc["com.apple.mobile.notification_proxy"]
        insecure_notification_proxy_svc["com.apple.mobile.insecure_notification_proxy"]
    end
    
    imgmount --> mim
    imgmount --> afc
    imgmount --> lockdown
    
    crash --> afc
    crash --> service
    crash --> lockdown
    
    provision --> misagent
    provision --> lockdown
    
    screenshot --> screenshotr
    screenshot --> lockdown
    
    afc_cli --> afc
    afc_cli --> lockdown

    devmode --> lockdown
    devmode --> plist_svc

    setloc --> lockdown
    setloc --> service

    notifproxy --> lockdown
    notifproxy --> np_client
    
    mim --> mim_svc
    afc --> afc_svc1
    afc --> afc_svc2
    service --> crash_mover
    misagent --> misagent_svc
    screenshotr --> screenshotr_svc
    lockdown --> lockdown_svc
    plist_svc --> amfi_lockdown_svc
    service --> simulatelocation_svc
    np_client --> notification_proxy_svc
    np_client --> insecure_notification_proxy_svc
```

Sources: [tools/ideviceimagemounter.c:44-52](), [tools/idevicecrashreport.c:40-53](), [tools/ideviceprovision.c:46-49](), [tools/idevicescreenshot.c:39-41](), [tools/idevicedevmodectl.c:48-54](), [tools/idevicesetlocation.c:34-37](), [tools/idevicenotificationproxy.c:43-46]()

## Apple File Conduit (AFC)

The Apple File Conduit (AFC) service provides file system access to iOS devices. It allows applications to perform file operations on the device, including reading directories, getting file information, and manipulating files.

### AFC Architecture and Operation Flow

```mermaid
graph TD
    subgraph "AFC Client Structure"
        client["afc_client_t - Client structure"]
        packet["AFCPacket - Protocol packet"]
        ops["AFC Operations - Protocol commands"]
    end
    
    subgraph "File Operations"
        read_dir["afc_read_directory - List directory contents"]
        file_info["afc_get_file_info - Get file metadata"]
        file_open["afc_file_open - Open a file"]
        file_read["afc_file_read - Read file data"]
        file_write["afc_file_write - Write to file"]
        make_dir["afc_make_directory - Create directory"]
        remove["afc_remove_path - Delete file/directory"]
    end
    
    subgraph "Device Communication"
        dispatch["afc_dispatch_packet - Send commands"]
        receive["afc_receive_data - Get responses"]
    end
    
    client --> packet
    client --> ops
    
    ops --> read_dir
    ops --> file_info
    ops --> file_open
    ops --> file_read
    ops --> file_write
    ops --> make_dir
    ops --> remove
    
    read_dir --> dispatch
    file_info --> dispatch
    file_open --> dispatch
    file_read --> dispatch
    file_write --> dispatch
    make_dir --> dispatch
    remove --> dispatch
    
    dispatch --> receive
```

The AFC client communicates with the device using a packet-based protocol. Each operation corresponds to a specific operation code defined in the `afc.h` file.

Sources: [src/afc.c:40-201](), [src/afc.h:61-106]()

### Key AFC Operations

| Operation | Code | Description |
|-----------|------|-------------|
| AFC_OP_STATUS | 0x00000001 | Status response |
| AFC_OP_DATA | 0x00000002 | Data response |
| AFC_OP_READ_DIR | 0x00000003 | List directory contents |
| AFC_OP_READ_FILE | 0x00000004 | Read file data |
| AFC_OP_WRITE_FILE | 0x00000005 | Write file data |
| AFC_OP_REMOVE_PATH | 0x00000008 | Delete file/directory |
| AFC_OP_MAKE_DIR | 0x00000009 | Create directory |
| AFC_OP_GET_FILE_INFO | 0x0000000A | Get file metadata |
| AFC_OP_GET_DEVINFO | 0x0000000B | Get device information |
| AFC_OP_FILE_OPEN | 0x0000000D | Open file |
| AFC_OP_FILE_CLOSE | 0x00000014 | Close file |
| AFC_OP_RENAME_PATH | 0x00000018 | Rename file/directory |

Sources: [src/afc.h:61-106]()

### AFC Client Interface

The AFC client interface provides functions for performing file operations on the device. Key functions include:

- `afc_client_new`: Create a new AFC client
- `afc_read_directory`: List directory contents
- `afc_get_file_info`: Get file information
- `afc_make_directory`: Create a directory
- `afc_remove_path`: Delete a file or directory
- `afc_file_open`: Open a file
- `afc_file_read`: Read data from a file
- `afc_file_write`: Write data to a file
- `afc_file_close`: Close a file

Sources: [src/afc.c:100-117](), [src/afc.c:420-462](), [src/afc.c:600-630](), [src/afc.c:632-670](), [src/afc.c:672-722](), [src/afc.c:724-778](), [src/afc.c:780-814](), [src/afc.c:815-844]()

## ideviceimagemounter

The `ideviceimagemounter` tool allows developers to mount, list, and unmount disk images on iOS devices. This is particularly useful for development and debugging, as it enables developers to mount developer disk images that provide additional development capabilities.

### Command Line Interface

```
Usage: ideviceimagemounter [OPTIONS] COMMAND [COMMAND OPTIONS...]

Mount, list, or unmount a disk image on the device.

COMMANDS:
  mount PATH     Mount the developer disk image at PATH.
                 For iOS 17+, PATH is a directory containing a .dmg image,
                 a BuildManifest.plist, and a Firmware sub-directory;
                 for older versions PATH is a .dmg filename with a
                 .dmg.signature in the same directory, or with another
                 parameter pointing to a file elsewhere.
  list           List mounted disk images.
  unmount PATH   Unmount the image mounted at PATH.
  devmodestatus  Query the developer mode status (iOS 16+)

OPTIONS:
  -u, --udid UDID       target specific device by UDID
  -n, --network         connect to network device
  -t, --imagetype TYPE  Image type to use, default is 'Developer'
  -x, --xml             Use XML output
  -d, --debug           enable communication debugging
  -h, --help            prints usage information
  -v, --version         prints version information
```

Sources: [tools/ideviceimagemounter.c:79-110]()

### Image Mounting Process

```mermaid
sequenceDiagram
    participant User
    participant ideviceimagemounter
    participant Device as "iOS Device"
    
    User->>ideviceimagemounter: "mount DeveloperDiskImage.dmg"
    
    ideviceimagemounter->>Device: "Connect to lockdownd service"
    Device-->>ideviceimagemounter: "Connection established"
    
    alt iOS 16+ check
        ideviceimagemounter->>Device: "Check Developer Mode status"
        Device-->>ideviceimagemounter: "Developer Mode status"
        Note over ideviceimagemounter: Verify Developer Mode enabled
    end
    
    ideviceimagemounter->>Device: "Start mobile_image_mounter service"
    Device-->>ideviceimagemounter: "Service started"
    
    alt iOS < 7 (AFC Upload)
        ideviceimagemounter->>Device: "Start AFC service"
        Device-->>ideviceimagemounter: "AFC service started"
        ideviceimagemounter->>Device: "Upload image via AFC to /var/mobile/Media/PublicStaging"
        Device-->>ideviceimagemounter: "Upload complete"
    else iOS 7+ (Direct Upload)
        ideviceimagemounter->>Device: "Upload image via mobile_image_mounter"
        Device-->>ideviceimagemounter: "Upload complete"
    end
    
    alt iOS 17+ (Personalized image)
        ideviceimagemounter->>Device: "Query personalization identifiers"
        Device-->>ideviceimagemounter: "Device identifiers"
        
        ideviceimagemounter->>Device: "Query nonce for image"
        Device-->>ideviceimagemounter: "Nonce received"
        
        ideviceimagemounter->>External: "Request TSS signature"
        External-->>ideviceimagemounter: "Personalization manifest"
    end
    
    ideviceimagemounter->>Device: "Mount image"
    Device-->>ideviceimagemounter: "Mount result"
    
    ideviceimagemounter-->>User: "Display mount status"
```

Sources: [tools/ideviceimagemounter.c:169-607]()

### iOS Version-Specific Behavior

The image mounting process varies depending on the iOS version:

1. **iOS < 7**: The disk image is uploaded using the AFC service to `/var/mobile/Media/PublicStaging` before mounting.
2. **iOS 7-16**: The disk image is uploaded directly using the Mobile Image Mounter service.
3. **iOS 17+**: Requires a personalized disk image format. The tool handles:
   - Reading a BuildManifest.plist
   - Obtaining personalization identifiers from the device
   - Querying a nonce from the device
   - Building a TSS request for image personalization
   - Creating a personalized mount request
4. **iOS 16+**: Requires Developer Mode to be enabled on the device.

Sources: [tools/ideviceimagemounter.c:277-299](), [tools/ideviceimagemounter.c:399-580]()

## idevicecrashreport

The `idevicecrashreport` tool retrieves crash reports from iOS devices and optionally saves them to a local directory. It uses both the crash report mover service and the AFC service to access crash logs.

### Command Line Interface

```
Usage: idevicecrashreport [OPTIONS] DIRECTORY

Move crash reports from device to a local DIRECTORY.

OPTIONS:
  -u, --udid UDID       target specific device by UDID
  -n, --network         connect to network device
  -e, --extract         extract raw crash report into separate '.crash' file
  -k, --keep            copy but do not remove crash reports from device
  -d, --debug           enable communication debugging
  -f, --filter NAME     filter crash reports by NAME (case sensitive)
  -h, --help            prints usage information
  -v, --version         prints version information
  --remove-all          remove all crash logs found
```

Sources: [tools/idevicecrashreport.c:324-345]()

### Crash Report Retrieval Process

**Crash Report Workflow**

```mermaid
sequenceDiagram
    participant User
    participant Tool as "idevicecrashreport"
    participant Mover as "crashreportmover service"
    participant AFC as "crashreportcopymobile AFC"
    participant Device
    
    User->>Tool: "idevicecrashreport ./crashes"
    Tool->>Device: "lockdownd_client_new_with_handshake"
    Device-->>Tool: "Lockdown connection"
    
    Tool->>Mover: "Start com.apple.crashreportmover"
    Mover->>Device: "Move crash reports to safe location"
    Mover-->>Tool: "Send 'ping' when complete"
    
    Tool->>AFC: "Start com.apple.crashreportcopymobile"
    AFC-->>Tool: "AFC connection established"
    
    Tool->>AFC: "afc_read_directory(.)"
    AFC-->>Tool: "List of crash reports"
    
    loop For each crash report
        Tool->>AFC: "afc_get_file_info_plist(filename)"
        AFC-->>Tool: "File metadata"
        
        Tool->>AFC: "afc_file_open(filename)"
        AFC-->>Tool: "File handle"
        
        Tool->>AFC: "afc_file_read(handle)"
        AFC-->>Tool: "File data chunks"
        
        Tool->>Tool: "Write to local file"
        
        alt Extract raw crash (if -e flag)
            Tool->>Tool: "extract_raw_crash_report"
            Tool->>Tool: "Write .crash file"
        end
        
        alt Keep reports (if -k flag)
            Note over Tool: Skip removal
        else
            Tool->>AFC: "afc_remove_path(filename)"
        end
    end
    
    Tool-->>User: "Crash reports saved"
```

Sources: [tools/idevicecrashreport.c:348-544]()

### Crash Report File Structure

The tool handles crash reports that are stored as plist files containing a `description` key with the raw crash log text. When the `-e` flag is used, it extracts this raw text into separate `.crash` files.

| Operation | Function | Description |
|-----------|----------|-------------|
| Start crash mover | `lockdownd_start_service` with `CRASH_REPORT_MOVER_SERVICE` | Moves crash logs to accessible location |
| Wait for completion | `service_receive_with_timeout` | Waits for "ping" message |
| Access crash reports | `afc_client_new` with `CRASH_REPORT_COPY_MOBILE_SERVICE` | Opens AFC connection to crash directory |
| List crash reports | `afc_read_directory` | Gets list of available crash reports |
| Retrieve metadata | `afc_get_file_info_plist` | Gets file size, type, modification time |
| Download report | `afc_file_open`, `afc_file_read` | Reads crash report data |
| Extract raw crash | `extract_raw_crash_report` | Parses plist and extracts description field |
| Remove from device | `afc_remove_path` | Deletes crash report after copying |

Sources: [tools/idevicecrashreport.c:463-544](), [tools/idevicecrashreport.c:70-107](), [tools/idevicecrashreport.c:109-322]()

## ideviceprovision

The `ideviceprovision` tool manages provisioning profiles on iOS devices. Provisioning profiles are required for installing and running applications on devices during development.

### Command Line Interface

```
Usage: ideviceprovision [OPTIONS] COMMAND

Manage provisioning profiles on a device.

Where COMMAND is one of:
  install FILE  Installs the provisioning profile specified by FILE.
                A valid .mobileprovision file is expected.
  list          Get a list of all provisioning profiles on the device.
  copy PATH     Retrieves all provisioning profiles from the device and
                stores them into the existing directory specified by PATH.
                The files will be stored as UUID.mobileprovision
  copy UUID PATH  Retrieves the provisioning profile identified by UUID
                from the device and stores it into the existing directory
                specified by PATH. The file will be stored as UUID.mobileprovision.
  remove UUID   Removes the provisioning profile identified by UUID.
  remove-all    Removes all installed provisioning profiles.
  dump FILE     Prints detailed information about the provisioning profile
                specified by FILE.

The following OPTIONS are accepted:
  -u, --udid UDID       target specific device by UDID
  -n, --network         connect to network device
  -x, --xml             print XML output when using the 'dump' command
  -d, --debug           enable communication debugging
  -h, --help            prints usage information
  -v, --version         prints version information
```

Sources: [tools/ideviceprovision.c:51-84]()

### Provisioning Profile Management

**Provisioning Profile Structure**

The tool works with `.mobileprovision` files which are signed PKCS#7 containers containing an embedded plist. The plist contains profile metadata including:

- **UUID**: Unique identifier for the profile
- **Name**: Display name of the profile
- **ApplicationIdentifierPrefix**: App ID prefix
- **DeveloperCertificates**: Signing certificates
- **ProvisionedDevices**: List of device UDIDs allowed to use this profile
- **Entitlements**: App capabilities and permissions

The tool uses ASN.1 parsing to extract the embedded plist from the signed container:

```mermaid
graph TD
    A["mobileprovision file"] --> B["ASN.1 SEQUENCE"]
    B --> C["Object Identifier"]
    B --> D["ASN.1 CONTAINER"]
    D --> E["ASN.1 SEQUENCE"]
    E --> F["Skip 2 elements"]
    F --> G["ASN.1 SEQUENCE"]
    G --> H["Object Identifier"]
    G --> I["ASN.1 CONTAINER"]
    I --> J["ASN.1 OCTET_STRING"]
    J --> K["Embedded Plist XML"]
```

Sources: [tools/ideviceprovision.c:96-244]()

### Provisioning Operations

| Command | misagent API | Description |
|---------|--------------|-------------|
| `install FILE` | `misagent_install` | Uploads profile to device |
| `list` | `misagent_copy` (iOS < 9.3)<br/>`misagent_copy_all` (iOS 9.3+) | Lists all installed profiles |
| `copy PATH` | `misagent_copy_all` | Downloads all profiles to directory |
| `copy UUID PATH` | `misagent_copy` | Downloads specific profile by UUID |
| `remove UUID` | `misagent_remove` | Removes profile by UUID |
| `remove-all` | `misagent_remove_all` | Removes all profiles |
| `dump FILE` | Local operation | Parses and displays profile info |

The tool connects to the `com.apple.misagent` service for all device operations:

```mermaid
sequenceDiagram
    participant User
    participant Tool as "ideviceprovision"
    participant MIS as "misagent_client"
    participant Device
    
    User->>Tool: "install profile.mobileprovision"
    Tool->>Tool: "profile_read_from_file"
    Tool->>Tool: "plist_new_data(profile_data)"
    
    Tool->>Device: "lockdownd_start_service(MISAGENT_SERVICE_NAME)"
    Device-->>Tool: "Service descriptor"
    
    Tool->>MIS: "misagent_client_new"
    MIS-->>Tool: "Client handle"
    
    Tool->>MIS: "misagent_install(pdata)"
    MIS->>Device: "Send install command"
    Device-->>MIS: "Status response"
    MIS-->>Tool: "MISAGENT_E_SUCCESS or error"
    
    alt Success
        Tool-->>User: "Profile installed successfully"
    else Failure
        Tool->>MIS: "misagent_get_status_code"
        MIS-->>Tool: "Error code"
        Tool-->>User: "Installation failed with code"
    end
```

Sources: [tools/ideviceprovision.c:473-523](), [tools/ideviceprovision.c:525-577]()

## idevicescreenshot

The `idevicescreenshot` tool captures screenshots from iOS devices. It requires a mounted developer disk image to access the screenshotr service.

### Command Line Interface

```
Usage: idevicescreenshot [OPTIONS] [FILE]

Gets a screenshot from a connected device.

The image is in PNG format for iOS 9+ and otherwise in TIFF format.
The screenshot is saved as an image with the given FILE name.
If FILE has no extension, FILE will be a prefix of the saved filename.
If FILE is not specified, "screenshot-DATE", will be used as a prefix
of the filename, e.g.:
   ./screenshot-2013-12-31-23-59-59.tiff

NOTE: A mounted developer disk image is required on the device, otherwise
the screenshotr service is not available.

  -u, --udid UDID       target specific device by UDID
  -n, --network         connect to network device
  -d, --debug           enable communication debugging
  -h, --help            prints usage information
  -v, --version         prints version information
```

Sources: [tools/idevicescreenshot.c:95-122]()

### Screenshot Capture Process

**Screenshot Capture Flow**

```mermaid
sequenceDiagram
    participant User
    participant Tool as "idevicescreenshot"
    participant Screenshotr as "screenshotr_client"
    participant Device
    
    User->>Tool: "idevicescreenshot [filename]"
    
    Tool->>Device: "lockdownd_client_new_with_handshake"
    Device-->>Tool: "Lockdown connection"
    
    Tool->>Device: "lockdownd_start_service(SCREENSHOTR_SERVICE_NAME)"
    Device-->>Tool: "Service descriptor"
    
    Tool->>Screenshotr: "screenshotr_client_new"
    Screenshotr-->>Tool: "Client handle"
    
    Tool->>Screenshotr: "screenshotr_take_screenshot"
    Screenshotr->>Device: "Request screenshot"
    Device->>Device: "Capture screen"
    Device-->>Screenshotr: "Image data (PNG/TIFF)"
    Screenshotr-->>Tool: "imgdata, imgsize"
    
    Tool->>Tool: "get_image_filename(imgdata)"
    
    alt Check image format
        Tool->>Tool: "Check magic bytes: \\x89PNG"
        Note over Tool: PNG format (iOS 9+)
    else
        Tool->>Tool: "Check magic bytes: MM\\x00*"
        Note over Tool: TIFF format (iOS < 9)
    end
    
    Tool->>Tool: "Generate unique filename"
    Tool->>Tool: "fopen, fwrite"
    
    Tool-->>User: "Screenshot saved to filename"
```

Sources: [tools/idevicescreenshot.c:124-242]()

### Filename Generation

The tool automatically generates filenames based on the image format and ensures uniqueness:

1. **Format Detection**: Examines magic bytes to determine if the image is PNG (`\x89PNG`) or TIFF (`MM\x00*`)
2. **Extension Assignment**: Uses `.png` for PNG format, `.tiff` for TIFF format, `.dat` for unknown formats
3. **Base Filename**: Uses provided filename or generates `screenshot-YYYY-MM-DD-HH-MM-SS` based on current time
4. **Uniqueness Check**: Appends numeric suffix (`-2`, `-3`, etc.) if file already exists

Sources: [tools/idevicescreenshot.c:43-93]()

## afcclient

The `afcclient` tool provides command-line access to the AFC (Apple File Conduit) service, enabling direct file system manipulation on iOS devices. This tool is particularly useful for accessing the Media directory and sandboxed application directories.

### Command Line Interface

```
Usage: afcclient [OPTIONS]

Interact with AFC/HouseArrest service on a connected device.

OPTIONS:
  -u, --udid UDID       target specific device by UDID
  -n, --network         connect to network device (not recommended!)
  --container <appid>   Access container of given app
  --documents <appid>   Access Documents directory of given app
  -h, --help            prints usage information
  -d, --debug           enable communication debugging
  -v, --version         prints version information
```

Sources: [tools/afcclient.c:116-132]()

### Key Features

- Directory listing and navigation (`ls`)
- File upload (`put`) and download (`get`)
- Creating and removing directories (`mkdir`, `rm`)
- Getting file information (`info`)
- File manipulation (`mv`, `ln`, `rm`)
- Interactive shell-like interface

The tool operates through the AFC service and can work with different AFC domains:
- Default AFC service (`com.apple.afc`) - Access to `/var/mobile/Media/` directory
- Crash report AFC (`com.apple.crashreportcopymobile`) - Access to crash reports
- Application-specific AFC via house_arrest service - Access to app sandboxes (`--container`, `--documents` options)

Sources: [tools/afcclient.c:193-207](), [tools/afcclient.c:71-72](), [tools/afcclient.c:116-132]()

## idevicedevmodectl

The `idevicedevmodectl` tool allows listing or enabling Developer Mode on iOS 16+ devices. Developer Mode is a security feature introduced in iOS 16 that must be explicitly enabled by the user to allow certain developer functionalities, such as installing apps from Xcode or mounting developer disk images.

### Command Line Interface

```
Usage: idevicedevmodectl [OPTIONS] COMMAND

Enable Developer Mode on iOS 16+ devices or print the current status.

Where COMMAND is one of:
  list          Print the Developer Mode status of all connected devices
                or for a specific one if --udid is given.
  enable        Enable Developer Mode (device will reboot),
                and confirm it after device booted up again.

  arm           Arm the Developer Mode (device will reboot)
  confirm       Confirm enabling of Developer Mode
  reveal        Reveal the Developer Mode menu on the device

The following OPTIONS are accepted:
  -u, --udid UDID       target specific device by UDID
  -n, --network         connect to network device
  -d, --debug           enable communication debugging
  -h, --help            print usage information
  -v, --version         print version information
```

Sources: [tools/idevicedevmodectl.c:58-85]()

### Developer Mode Operations

The tool interacts with the `com.apple.amfi.lockdown` service to manage Developer Mode.

| Command | Action | Description |
|---------|--------|-------------|
| `list` | `get_developer_mode_status` | Queries the `DeveloperModeStatus` key from the `com.apple.security.mac.amfi` domain via `lockdownd_get_value`. |
| `enable` | `amfi_send_action(DEV_MODE_ENABLE)` | Sends an "enable" action to the AMFI lockdown service. This typically triggers a device reboot and requires manual confirmation on the device. |
| `arm` | `amfi_send_action(DEV_MODE_ARM)` | Arms Developer Mode, which also triggers a reboot. |
| `confirm` | `amfi_send_action(DEV_MODE_CONFIRM)` | Confirms the enabling of Developer Mode after a reboot. |
| `reveal` | `amfi_send_action(DEV_MODE_REVEAL)` | Reveals the Developer Mode menu in Settings -> Privacy & Security. |

**Developer Mode Workflow**

```mermaid
sequenceDiagram
    participant User
    participant Tool as "idevicedevmodectl"
    participant Lockdown as "lockdownd_client"
    participant AMFI as "com.apple.amfi.lockdown service"
    participant Device
    
    User->>Tool: "idevicedevmodectl enable"
    
    Tool->>Device: "idevice_new_with_options"
    Tool->>Lockdown: "lockdownd_client_new_with_handshake"
    Lockdown-->>Tool: "Lockdown connection"
    
    Tool->>Lockdown: "lockdownd_start_service(AMFI_LOCKDOWN_SERVICE_NAME)"
    Lockdown-->>Tool: "Service descriptor"
    
    Tool->>AMFI: "property_list_service_client_new"
    AMFI-->>Tool: "Client handle"
    
    Tool->>Tool: "plist_new_dict() with 'action': DEV_MODE_ENABLE"
    Tool->>AMFI: "property_list_service_send_xml_plist(dict)"
    AMFI->>Device: "Send enable command"
    Device-->>AMFI: "Status response"
    AMFI-->>Tool: "Reply plist"
    
    alt Success (e.g., device reboots)
        Tool-->>User: "Developer Mode armed. Device will reboot."
        Note over Device: Device reboots
        User->>Tool: "idevicedevmodectl confirm"
        Tool->>AMFI: "property_list_service_send_xml_plist(dict with 'action': DEV_MODE_CONFIRM)"
        AMFI->>Device: "Send confirm command"
        Device-->>AMFI: "Status response"
        AMFI-->>Tool: "Reply plist"
        Tool-->>User: "Developer Mode confirmed."
    else Failure (e.g., passcode required)
        Tool-->>User: "Error: Passcode required on device."
    end
```

Sources: [tools/idevicedevmodectl.c:100-134](), [tools/idevicedevmodectl.c:170-210](), [tools/idevicedevmodectl.c:96-99]()

## idevicesetlocation

The `idevicesetlocation` tool allows simulating a GPS location on an iOS device. This feature is primarily used for testing location-based applications. It requires a mounted developer disk image to function.

### Command Line Interface

```
Usage: idevicesetlocation [OPTIONS] -- <LAT> <LONG>
       idevicesetlocation [OPTIONS] reset

OPTIONS:
  -u, --udid UDID       target specific device by UDID
  -n, --network         connect to network device
  -d, --debug           enable communication debugging
  -h, --help            prints usage information
  -v, --version         prints version information
```

Sources: [tools/idevicesetlocation.c:52-65]()

### Location Simulation Process

The tool connects to the `com.apple.dt.simulatelocation` service. It sends a command to either set a new latitude and longitude or reset the location simulation.

**Location Simulation Workflow**

```mermaid
sequenceDiagram
    participant User
    participant Tool as "idevicesetlocation"
    participant Lockdown as "lockdownd_client"
    participant SimulateLocation as "com.apple.dt.simulatelocation service"
    participant Device
    
    User->>Tool: "idevicesetlocation -- 34.0522 -118.2437"
    
    Tool->>Device: "idevice_new_with_options"
    Tool->>Lockdown: "lockdownd_client_new_with_handshake"
    Lockdown-->>Tool: "Lockdown connection"
    
    Tool->>Lockdown: "lockdownd_start_service(DT_SIMULATELOCATION_SERVICE)"
    Lockdown-->>Tool: "Service descriptor"
    
    Tool->>SimulateLocation: "service_client_new"
    SimulateLocation-->>Tool: "Client handle"
    
    Tool->>SimulateLocation: "service_send(mode: SET_LOCATION)"
    Tool->>SimulateLocation: "service_send(latitude, longitude)"
    SimulateLocation->>Device: "Set simulated location"
    Device-->>SimulateLocation: "Confirmation"
    SimulateLocation-->>Tool: "Success"
    
    Tool-->>User: "Location set successfully"
    
    User->>Tool: "idevicesetlocation reset"
    Tool->>SimulateLocation: "service_send(mode: RESET_LOCATION)"
    SimulateLocation->>Device: "Reset simulated location"
    Device-->>SimulateLocation: "Confirmation"
    SimulateLocation-->>Tool: "Success"
    Tool-->>User: "Location reset successfully"
```

Sources: [tools/idevicesetlocation.c:130-175](), [tools/idevicesetlocation.c:177-197]()

### Requirements

- A developer disk image must be mounted on the device for the `com.apple.dt.simulatelocation` service to be available.
- This tool is currently not supported on iOS 17+.

Sources: [tools/idevicesetlocation.c:152-159]()

## idevicenotificationproxy

The `idevicenotificationproxy` tool allows posting and observing notifications on an iOS device. This can be useful for triggering actions or monitoring system events.

### Command Line Interface

```
Usage: idevicenotificationproxy [OPTIONS] COMMAND

Post or observe notifications on a device.

Where COMMAND is one of:
  post ID [...]         post notification IDs to device and exit
  observe ID [...]      observe notification IDs in foreground until CTRL+C
                        or signal is received

The following OPTIONS are accepted:
  -u, --udid UDID       target specific device by UDID
  -i, --insecure        use insecure notification proxy (non-paired device)
  -n, --network         connect to network device
  -d, --debug           enable communication debugging
  -h, --help            prints usage information
  -v, --version         prints version information
```

Sources: [tools/idevicenotificationproxy.c:64-87]()

### Notification Operations

The tool connects to either the secure `com.apple.mobile.notification_proxy` service or the insecure `com.apple.mobile.insecure_notification_proxy` service.

| Command | Function | Description |
|---------|----------|-------------|
| `post ID [...]` | `np_post_notification` | Sends specified notification IDs to the device. |
| `observe ID [...]` | `np_observe_notifications`, `np_set_notification_callback` | Registers a callback function to receive specified notification IDs from the device. Runs in the foreground until interrupted. |

**Notification Proxy Workflow**

```mermaid
sequenceDiagram
    participant User
    participant Tool as "idevicenotificationproxy"
    participant Lockdown as "lockdownd_client"
    participant NP as "notification_proxy_client"
    participant Device
    
    User->>Tool: "idevicenotificationproxy observe com.apple.springboard.lockstate"
    
    Tool->>Device: "idevice_new_with_options"
    Tool->>Lockdown: "lockdownd_client_new_with_handshake"
    Lockdown-->>Tool: "Lockdown connection"
    
    Tool->>Lockdown: "lockdownd_start_service(NP_SERVICE_NAME)"
    Lockdown-->>Tool: "Service descriptor"
    
    Tool->>NP: "np_client_new"
    NP-->>Tool: "Client handle"
    
    Tool->>NP: "np_set_notification_callback(notify_cb)"
    Tool->>NP: "np_observe_notifications(notification_ids)"
    NP->>Device: "Register for notifications"
    
    loop Device events
        Device->>NP: "Notification received (e.g., 'com.apple.springboard.lockstate')"
        NP->>Tool: "notify_cb('com.apple.springboard.lockstate')"
        Tool-->>User: "> com.apple.springboard.lockstate"
    end
    
    User->>Tool: CTRL+C
    Tool->>NP: "np_unobserve_notifications(notification_ids)"
    NP->>Device: "Unregister notifications"
    Tool-->>User: "Exiting..."
```

Sources: [tools/idevicenotificationproxy.c:215-239](), [tools/idevicenotificationproxy.c:90-93](), [tools/idevicenotificationproxy.c:241-299]()

## Integration with Other Services

The file and device management tools integrate with multiple iOS services and build upon the core libimobiledevice infrastructure:

**Service Integration Architecture**

```mermaid
graph TD
    subgraph "Command-Line Tools"
        imgmount["ideviceimagemounter"]
        crash["idevicecrashreport"]
        provision["ideviceprovision"]
        screenshot["idevicescreenshot"]
        afccli["afcclient"]
        devmodectl["idevicedevmodectl"]
        setlocation["idevicesetlocation"]
        notifproxy["idevicenotificationproxy"]
    end
    
    subgraph "Core Services"
        lockdown["lockdownd_client<br/>Device authentication & pairing"]
        service["service_client<br/>Generic service communication"]
        plist_svc["property_list_service_client<br/>Plist-based communication"]
        np_client["np_client<br/>Notification Proxy communication"]
    end
    
    subgraph "Device Services"
        mim_svc["mobile_image_mounter<br/>Developer disk images"]
        afc_svc["afc_client<br/>File system access"]
        crash_svc["crashreportmover<br/>Crash log management"]
        mis_svc["misagent_client<br/>Provisioning profiles"]
        screen_svc["screenshotr_client<br/>Screen capture"]
        amfi_svc["com.apple.amfi.lockdown<br/>Developer Mode control"]
        simloc_svc["com.apple.dt.simulatelocation<br/>Location simulation"]
        notif_svc["notification_proxy<br/>Device notifications"]
    end
    
    subgraph "Prerequisites"
        pair["Device Pairing<br/>idevicepair"]
        dev_mode["Developer Mode<br/>(iOS 16+)"]
        dev_image["Developer Disk Image<br/>(for screenshotr, simulatelocation)"]
    end
    
    pair --> lockdown
    
    imgmount --> lockdown
    imgmount --> mim_svc
    imgmount --> afc_svc
    imgmount --> dev_mode
    
    crash --> lockdown
    crash --> service
    crash --> afc_svc
    crash --> crash_svc
    
    provision --> lockdown
    provision --> mis_svc
    
    screenshot --> lockdown
    screenshot --> screen_svc
    screenshot --> dev_image
    
    afccli --> lockdown
    afccli --> afc_svc

    devmodectl --> lockdown
    devmodectl --> plist_svc
    devmodectl --> amfi_svc

    setlocation --> lockdown
    setlocation --> service
    setlocation --> simloc_svc
    setlocation --> dev_image

    notifproxy --> lockdown
    notifproxy --> np_client
    notifproxy --> notif_svc
    
    dev_image --> mim_svc
```

Sources: [tools/ideviceimagemounter.c:257-298](), [tools/idevicecrashreport.c:456-516](), [tools/ideviceprovision.c:473-499](), [tools/idevicescreenshot.c:194-232](), [tools/idevicedevmodectl.c:170-210](), [tools/idevicesetlocation.c:130-175](), [tools/idevicenotificationproxy.c:215-239]()

## Common Usage Examples

### Mounting a Developer Disk Image

```bash
# Mount a developer disk image (iOS < 17)
ideviceimagemounter /path/to/DeveloperDiskImage.dmg

# Mount with explicit signature file
ideviceimagemounter /path/to/DeveloperDiskImage.dmg /path/to/DeveloperDiskImage.dmg.signature

# Mount personalized image (iOS 17+)
# Directory should contain .dmg, BuildManifest.plist, and Firmware/ subdirectory
ideviceimagemounter /path/to/DiskImages/DeviceSupport/17.0/

# List mounted disk images
ideviceimagemounter list

# Query developer mode status (iOS 16+)
ideviceimagemounter devmodestatus

# Unmount a disk image
ideviceimagemounter unmount /var/mobile/Media/PublicStaging/staging.dimage
```

### Retrieving Crash Reports

```bash
# Download all crash reports to local directory
idevicecrashreport ./crash_logs

# Keep crash reports on device (don't remove)
idevicecrashreport -k ./crash_logs

# Extract raw .crash files from plist format
idevicecrashreport -e ./crash_logs

# Filter crash reports by app name
idevicecrashreport -f MyApp ./crash_logs

# Remove all crash reports without downloading
idevicecrashreport --remove-all
```

### Managing Provisioning Profiles

```bash
# Install a provisioning profile
ideviceprovision install MyApp.mobileprovision

# List all installed provisioning profiles
ideviceprovision list

# Copy all profiles from device
ideviceprovision copy ./profiles

# Copy specific profile by UUID
ideviceprovision copy A1B2C3D4-E5F6-7890-ABCD-EF1234567890 ./profiles

# Remove a specific profile
ideviceprovision remove A1B2C3D4-E5F6-7890-ABCD-EF1234567890

# Remove all profiles
ideviceprovision remove-all

# Dump profile information without device
ideviceprovision dump MyApp.mobileprovision
ideviceprovision dump -x MyApp.mobileprovision  # XML output
```

### Capturing Screenshots

```bash
# Take screenshot with auto-generated filename
idevicescreenshot

# Take screenshot with specific filename
idevicescreenshot my_screenshot.png

# Take screenshot with filename prefix (extension auto-detected)
idevicescreenshot my_screenshot

# Screenshot from network-connected device
idevicescreenshot -n screenshot.png
```

### Managing Developer Mode (iOS 16+)

```bash
# List current Developer Mode status
idevicedevmodectl list

# Enable Developer Mode (requires device interaction and reboot)
idevicedevmodectl enable

# Arm Developer Mode (triggers reboot)
idevicedevmodectl arm

# Confirm Developer Mode after reboot
idevicedevmodectl confirm

# Reveal Developer Mode menu in Settings
idevicedevmodectl reveal
```

### Simulating Device Location

```bash
# Set device location to specific coordinates
idevicesetlocation -- 34.0522 -118.2437

# Reset device location to actual GPS
idevicesetlocation reset
```

### Posting and Observing Notifications

```bash
# Post a notification to the device
idevicenotificationproxy post com.apple.springboard.lockstate

# Observe notifications (e.g., lock state, power events)
idevicenotificationproxy observe com.apple.springboard.lockstate com.apple.mobile.battery_changed
```

## Conclusion

The file and image tools in libimobiledevice provide powerful capabilities for working with iOS devices. They enable developers to access the device file system, mount developer disk images for debugging, and retrieve device information. These tools are essential for iOS application development, device management, and troubleshooting.

---

# Page: Developer Resources

# Developer Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cython/Makefile.am](cython/Makefile.am)
- [cython/imobiledevice.pxd](cython/imobiledevice.pxd)
- [cython/imobiledevice.pyx](cython/imobiledevice.pyx)
- [docs/doxygen/favicon.ico](docs/doxygen/favicon.ico)
- [docs/doxygen/footer.html](docs/doxygen/footer.html)
- [docs/doxygen/header.html](docs/doxygen/header.html)
- [docs/doxygen/layout.xml](docs/doxygen/layout.xml)
- [docs/doxygen/logo-vector-clean.svg](docs/doxygen/logo-vector-clean.svg)
- [doxygen.cfg.in](doxygen.cfg.in)

</details>



This page provides resources for developers integrating libimobiledevice into their applications. It covers API usage patterns, language bindings (primarily Python via Cython), error handling, and integration examples.

## API Architecture Overview

libimobiledevice uses a layered client-service architecture. All device communication flows through `idevice_t` (device handle), then through `lockdownd_client_t` (service broker), and finally to service-specific clients.

**API Architecture with Core Types**

```mermaid
flowchart TD
    App["Application Code"]
    
    subgraph "Core Layer [src/idevice.c]"
        idevice_new["idevice_new()"]
        idevice_t["idevice_t*"]
        idevice_connection_t["idevice_connection_t*"]
    end
    
    subgraph "Lockdown Layer [src/lockdown.c]"
        lockdownd_client_new["lockdownd_client_new_with_handshake()"]
        lockdownd_client_t["lockdownd_client_t"]
        lockdownd_start_service["lockdownd_start_service()"]
        lockdownd_service_descriptor_t["lockdownd_service_descriptor_t"]
    end
    
    subgraph "Service Layer"
        afc_client_new["afc_client_new()"]
        afc_client_t["afc_client_t"]
        other_clients["installation_proxy_client_t,\nmobilebackup2_client_t,\nsyslog_relay_client_t, etc."]
    end
    
    App --> idevice_new
    idevice_new --> idevice_t
    App --> lockdownd_client_new
    lockdownd_client_new --> lockdownd_client_t
    idevice_t --> lockdownd_client_new
    App --> lockdownd_start_service
    lockdownd_start_service --> lockdownd_service_descriptor_t
    lockdownd_client_t --> lockdownd_start_service
    App --> afc_client_new
    lockdownd_service_descriptor_t --> afc_client_new
    idevice_t --> afc_client_new
    afc_client_new --> afc_client_t
    lockdownd_service_descriptor_t --> other_clients
```

Sources: [src/lockdown.c:615-697](), [src/lockdown.h:32-40](), [cython/imobiledevice.pxd:22-41]()

## Standard API Call Sequence

All service clients follow this standard initialization and cleanup pattern:

**Typical Service Client Lifecycle**

```mermaid
sequenceDiagram
    participant App as Application
    participant idevice as idevice_t
    participant lockdownd as lockdownd_client_t
    participant descriptor as lockdownd_service_descriptor_t
    participant afc as afc_client_t
    
    Note over App,afc: 1. Device Connection
    App->>idevice: idevice_new(&device, udid)
    
    Note over App,afc: 2. Lockdown Session (with pairing/SSL)
    App->>lockdownd: lockdownd_client_new_with_handshake(device, &client, label)
    Note over lockdownd: Handles pairing, validation, SSL session
    
    Note over App,afc: 3. Start Service
    App->>lockdownd: lockdownd_start_service(client, "com.apple.afc", &service)
    lockdownd-->>App: descriptor (port, SSL flag)
    
    Note over App,afc: 4. Create Service Client
    App->>afc: afc_client_new(device, service, &afc_client)
    
    Note over App,afc: 5. Service Operations
    App->>afc: afc_read_directory(afc_client, "/", &list)
    App->>afc: afc_file_open(afc_client, path, AFC_FOPEN_RDONLY, &handle)
    
    Note over App,afc: 6. Cleanup (reverse order)
    App->>afc: afc_client_free(afc_client)
    App->>descriptor: lockdownd_service_descriptor_free(service)
    App->>lockdownd: lockdownd_client_free(client)
    App->>idevice: idevice_free(device)
```

Sources: [src/lockdown.c:699-790](), [src/lockdown.c:615-697](), [src/lockdown.c:233-283]()

## Available Service APIs

libimobiledevice exposes multiple iOS device services through dedicated client types. Each client type follows the same initialization pattern via `lockdownd_start_service()`.

| Service Client Type | Header File | Purpose | Service Identifier |
|---------------------|-------------|---------|-------------------|
| `lockdownd_client_t` | lockdown.h | Device pairing, authentication, service broker | (built-in port 0xf27e) |
| `afc_client_t` | afc.h | File system access (read/write/list/lock) | "com.apple.afc" |
| `notification_proxy_client_t` | notification_proxy.h | Subscribe to device notifications | "com.apple.mobile.notification_proxy" |
| `sbservices_client_t` | sbservices.h | Icon layout, app icons | "com.apple.springboardservices" |
| `instproxy_client_t` | installation_proxy.h | App install/uninstall/browse | "com.apple.mobile.installation_proxy" |
| `mobilesync_client_t` | mobilesync.h | Contact/calendar sync | "com.apple.mobilesync" |
| `mobilebackup2_client_t` | mobilebackup2.h | Device backup/restore | "com.apple.mobilebackup2" |
| `debugserver_client_t` | debugserver.h | GDB remote protocol debugging | "com.apple.debugserver" |
| `syslog_relay_client_t` | syslog_relay.h | System log streaming | "com.apple.syslog_relay" |
| `diagnostics_relay_client_t` | diagnostics_relay.h | Diagnostics, sleep, shutdown | "com.apple.mobile.diagnostics_relay" |
| `screenshotr_client_t` | screenshotr.h | Capture device screenshots | "com.apple.screenshotr" |
| `house_arrest_client_t` | house_arrest.h | Sandboxed app document access | "com.apple.mobile.house_arrest" |
| `mobile_image_mounter_client_t` | mobile_image_mounter.h | Mount developer disk images | "com.apple.mobile.mobile_image_mounter" |

Sources: [src/lockdown.c:620-623](), [cython/Makefile.am:23-41]()

## Error Handling Pattern

All API functions return service-specific error codes as `typedef enum` types. Each service defines its own error enum following a consistent pattern.

**Core Error Types and Codes**

```mermaid
graph TB
    subgraph "Base Device Layer"
        idevice_error_t["idevice_error_t"]
        IDEVICE_E_SUCCESS["IDEVICE_E_SUCCESS = 0"]
        IDEVICE_E_INVALID_ARG["IDEVICE_E_INVALID_ARG = -1"]
        IDEVICE_E_NO_DEVICE["IDEVICE_E_NO_DEVICE = -3"]
        IDEVICE_E_SSL_ERROR["IDEVICE_E_SSL_ERROR = -6"]
        IDEVICE_E_TIMEOUT["IDEVICE_E_TIMEOUT = -7"]
    end
    
    subgraph "Lockdown Service"
        lockdownd_error_t["lockdownd_error_t"]
        LOCKDOWN_E_SUCCESS["LOCKDOWN_E_SUCCESS = 0"]
        LOCKDOWN_E_INVALID_ARG["LOCKDOWN_E_INVALID_ARG = -1"]
        LOCKDOWN_E_INVALID_CONF["LOCKDOWN_E_INVALID_CONF = -2"]
        LOCKDOWN_E_PLIST_ERROR["LOCKDOWN_E_PLIST_ERROR = -3"]
        LOCKDOWN_E_PAIRING_FAILED["LOCKDOWN_E_PAIRING_FAILED = -4"]
        LOCKDOWN_E_PASSWORD_PROTECTED["LOCKDOWN_E_PASSWORD_PROTECTED = -18"]
        LOCKDOWN_E_INVALID_HOST_ID["LOCKDOWN_E_INVALID_HOST_ID = -22"]
    end
    
    subgraph "AFC Service"
        afc_error_t["afc_error_t"]
        AFC_E_SUCCESS["AFC_E_SUCCESS = 0"]
        AFC_E_UNKNOWN_ERROR["AFC_E_UNKNOWN_ERROR = 1"]
        AFC_E_OP_HEADER_INVALID["AFC_E_OP_HEADER_INVALID = 2"]
        AFC_E_NO_RESOURCES["AFC_E_NO_RESOURCES = 3"]
        AFC_E_READ_ERROR["AFC_E_READ_ERROR = 4"]
        AFC_E_OBJECT_NOT_FOUND["AFC_E_OBJECT_NOT_FOUND = 8"]
    end
    
    idevice_error_t --> IDEVICE_E_SUCCESS
    idevice_error_t --> IDEVICE_E_INVALID_ARG
    idevice_error_t --> IDEVICE_E_NO_DEVICE
    idevice_error_t --> IDEVICE_E_SSL_ERROR
    idevice_error_t --> IDEVICE_E_TIMEOUT
    
    lockdownd_error_t --> LOCKDOWN_E_SUCCESS
    lockdownd_error_t --> LOCKDOWN_E_INVALID_ARG
    lockdownd_error_t --> LOCKDOWN_E_INVALID_CONF
    lockdownd_error_t --> LOCKDOWN_E_PLIST_ERROR
    lockdownd_error_t --> LOCKDOWN_E_PAIRING_FAILED
    lockdownd_error_t --> LOCKDOWN_E_PASSWORD_PROTECTED
    lockdownd_error_t --> LOCKDOWN_E_INVALID_HOST_ID
    
    afc_error_t --> AFC_E_SUCCESS
    afc_error_t --> AFC_E_UNKNOWN_ERROR
    afc_error_t --> AFC_E_OP_HEADER_INVALID
    afc_error_t --> AFC_E_NO_RESOURCES
    afc_error_t --> AFC_E_READ_ERROR
    afc_error_t --> AFC_E_OBJECT_NOT_FOUND
```

**Standard C Error Handling Pattern:**

```c
lockdownd_error_t err;
lockdownd_client_t client = NULL;

err = lockdownd_client_new_with_handshake(device, &client, "MyApp");
if (err != LOCKDOWN_E_SUCCESS) {
    fprintf(stderr, "Failed to create lockdown client: %d\n", err);
    return -1;
}

// Use client...

lockdownd_client_free(client);
```

**Error String Conversion:**

libimobiledevice provides internal error string mapping for lockdown errors via [src/lockdown.c:61-93]() (`lockdownd_error_str_map` table) and the `lockdownd_strtoerr()` function [src/lockdown.c:104-115]().

Sources: [src/lockdown.c:55-93](), [src/lockdown.c:104-145](), [cython/imobiledevice.pyx:34-75]()

## Python Bindings Overview

libimobiledevice includes Cython-based Python bindings that wrap the C API. The bindings are generated from `.pyx` (implementation) and `.pxi` (service includes) files. For details, see [Python Bindings](#5.1).

**Python Binding Architecture**

```mermaid
flowchart TB
    subgraph "Python Layer"
        PyApp["Python Application"]
        iDevice_class["iDevice class"]
        LockdownClient_class["LockdownClient class"]
        AfcClient_class["AfcClient class"]
        BaseError_class["BaseError / iDeviceError classes"]
    end
    
    subgraph "Cython Bridge [cython/imobiledevice.pyx]"
        pyx["imobiledevice.pyx\n(Cython implementation)"]
        pxd["imobiledevice.pxd\n(Type declarations)"]
        pxi_files["lockdown.pxi, afc.pxi,\nmobilebackup2.pxi, etc.\n(Service includes)"]
    end
    
    subgraph "C Library"
        idevice_new_func["idevice_new()"]
        lockdownd_client_new_func["lockdownd_client_new_with_handshake()"]
        afc_client_new_func["afc_client_new()"]
        idevice_t_struct["idevice_t*"]
        lockdownd_client_t_struct["lockdownd_client_t"]
        afc_client_t_struct["afc_client_t"]
    end
    
    PyApp --> iDevice_class
    PyApp --> LockdownClient_class
    PyApp --> AfcClient_class
    
    iDevice_class --> pyx
    LockdownClient_class --> pyx
    AfcClient_class --> pyx
    BaseError_class --> pyx
    
    pyx --> pxd
    pyx --> pxi_files
    
    pyx --> idevice_new_func
    pyx --> lockdownd_client_new_func
    pyx --> afc_client_new_func
    
    idevice_new_func --> idevice_t_struct
    lockdownd_client_new_func --> lockdownd_client_t_struct
    afc_client_new_func --> afc_client_t_struct
```

**Core Python Classes:**

| Python Class | Wraps C Type | Defined In | Purpose |
|--------------|--------------|------------|---------|
| `iDevice` | `idevice_t` | [cython/imobiledevice.pyx:176-225]() | Device connection handle |
| `iDeviceConnection` | `idevice_connection_t` | [cython/imobiledevice.pyx:132-172]() | Raw connection for send/receive |
| `LockdownClient` | `lockdownd_client_t` | lockdown.pxi | Lockdown service operations |
| `AfcClient` | `afc_client_t` | afc.pxi | File system operations |
| `MobileBackup2Client` | `mobilebackup2_client_t` | mobilebackup2.pxi | Backup/restore |
| `iDeviceError` | error codes | [cython/imobiledevice.pyx:64-75]() | Exception for idevice errors |
| `LockdownError` | `lockdownd_error_t` | [cython/imobiledevice.pxd:83]() | Exception for lockdown errors |

**Python Error Handling:**

Python bindings convert C error codes to exceptions via the `BaseError` class [cython/imobiledevice.pyx:1-23](). Each service has its own error class with a lookup table:

```python
# Example from imobiledevice.pyx
cdef class iDeviceError(BaseError):
    def __init__(self, *args, **kwargs):
        self._lookup_table = {
            IDEVICE_E_SUCCESS: 'Success',
            IDEVICE_E_INVALID_ARG: 'Invalid argument',
            IDEVICE_E_NO_DEVICE: 'No device',
            IDEVICE_E_SSL_ERROR: 'SSL Error',
            IDEVICE_E_TIMEOUT: 'Connection timeout'
        }
```

**Python Usage Example:**

```python
from imobiledevice import iDevice, LockdownClient

# Create device handle (auto-detects first device if no UDID)
device = iDevice()

# Create lockdown client (handles pairing automatically)
lockdown = LockdownClient(device)

# Query device information
device_name = lockdown.get_value(None, "DeviceName")
print(device_name)

# Cleanup handled by Python garbage collection
```

Sources: [cython/imobiledevice.pyx:1-294](), [cython/imobiledevice.pxd:1-110](), [cython/Makefile.am:16-84]()

## Building Python Bindings

The Python bindings are built via Cython when the `HAVE_CYTHON` configure flag is set. The build process is controlled by [cython/Makefile.am](). For details, see [Python Bindings](#5.1).

**Build Components:**

| Component | File(s) | Purpose |
|-----------|---------|---------|
| Main implementation | imobiledevice.pyx | Core Python wrapper code |
| Type definitions | imobiledevice.pxd | C type declarations for Cython |
| Service includes | lockdown.pxi, afc.pxi, mobilebackup2.pxi, etc. | Individual service wrappers |
| Generated C code | imobiledevice.c | Cython output (auto-generated) |
| Extension module | imobiledevice.so / imobiledevice.pyd | Compiled Python extension |

**Build Process:**

```mermaid
flowchart LR
    pyx["imobiledevice.pyx"]
    pxd["imobiledevice.pxd"]
    pxi["*.pxi files"]
    cython["Cython Compiler"]
    c_code["imobiledevice.c"]
    gcc["C Compiler"]
    so["imobiledevice.so"]
    
    pyx --> cython
    pxd --> cython
    pxi --> cython
    cython --> c_code
    c_code --> gcc
    gcc --> so
```

**Build Command:**

The Cython compiler is invoked via the `.pyx.c` rule [cython/Makefile.am:81-82]():

```make
.pyx.c:
    $(CYTHON) -I$(CYTHON_PLIST_INCLUDE_DIR) -I$(top_srcdir)/src -o $@ $<
```

The resulting C code is compiled with Python include paths and linked against `libimobiledevice-1.0.la` [cython/Makefile.am:77]().

Sources: [cython/Makefile.am:16-84](), [cython/imobiledevice.pyx:1-23]()

## Integration Approaches

Developers can integrate libimobiledevice in three ways:

1.  **C API (Direct Linking)**
    -   Link application against `libimobiledevice-1.0.so`
    -   Include headers from `include/libimobiledevice/`
    -   Provides full control and performance
    -   Example: `gcc myapp.c -limobiledevice-1.0 -lplist-2.0`
    For a high-level overview of the most important public interfaces, see [API Reference](#5.2).

2.  **Python Bindings**
    -   Import `imobiledevice` module
    -   Automatic memory management via Python
    -   Rapid prototyping and scripting
    -   Example: `import imobiledevice; device = imobiledevice.iDevice()`
    For details, see [Python Bindings](#5.1).

3.  **Command-Line Tools**
    -   Execute tools as subprocesses
    -   Parse stdout/stderr for results
    -   Simple integration, no library dependencies
    -   Example: `ideviceinfo -k DeviceName`

**Integration Considerations:**

-   **Threading**: libimobiledevice is not thread-safe; use external synchronization
-   **SSL Backend**: Chosen at configure time (OpenSSL/GnuTLS/MbedTLS); ensure availability
-   **Device Events**: Use `idevice_event_subscribe()` for hotplug detection
-   **Error Handling**: Always check return codes; use proper cleanup on errors
-   **Version Compatibility**: Test against multiple iOS versions (APIs change between iOS releases)

Sources: [src/lockdown.c:615-697](), [cython/imobiledevice.pyx:102-108]()

## Common Development Tasks

### Device Detection

```c
// Get list of connected devices
char **devices = NULL;
int count = 0;
idevice_get_device_list(&devices, &count);

// Use first device or a specific one by UDID
idevice_t device = NULL;
idevice_new(&device, devices[0]); // or specific UDID

// Free device list when done
idevice_device_list_free(devices);
```

### Starting a Service

```c
// Start lockdown client
lockdownd_client_t lockdown = NULL;
lockdownd_client_new_with_handshake(device, &lockdown, "my_app_name");

// Start a service (e.g., AFC)
lockdownd_service_descriptor_t service = NULL;
lockdownd_start_service(lockdown, "com.apple.afc", &service);

// Create service client
afc_client_t afc = NULL;
afc_client_new(device, service, &afc);

// Cleanup service descriptor when done
lockdownd_service_descriptor_free(service);
```

### Event Monitoring

```c
// Register for device add/remove events
idevice_event_subscribe(my_callback_function, user_data);

// In your callback function
void my_callback_function(const idevice_event_t *event, void *user_data) {
    if (event->event == IDEVICE_DEVICE_ADD) {
        // Device connected
    } else if (event->event == IDEVICE_DEVICE_REMOVE) {
        // Device disconnected
    }
}

// Unsubscribe when done
idevice_event_unsubscribe();
```

Sources: [include/libimobiledevice/lockdown.h:115-153](), [include/libimobiledevice/afc.h:98-131](), [include/libimobiledevice/notification_proxy.h:95-196]()

## Documentation and Man Pages

libimobiledevice uses Doxygen for generating API documentation and provides a set of man pages. For details on the configuration, theme, and generation process, see [Documentation and Man Pages](#5.3).

**Doxygen Configuration Example:**

The main Doxygen configuration file is `doxygen.cfg.in` [doxygen.cfg.in:1-155](). It defines project-specific settings like `PROJECT_NAME`, `PROJECT_NUMBER`, and `PROJECT_LOGO`.

```
PROJECT_NAME           = @PACKAGE@
PROJECT_NUMBER         = @VERSION@
PROJECT_BRIEF          = "API Documentation"
PROJECT_LOGO           = docs/doxygen/logo-vector-clean.svg
OUTPUT_DIRECTORY       = docs
```

Sources: [doxygen.cfg.in:1-155](), [docs/doxygen/logo-vector-clean.svg:1-1](), [docs/doxygen/favicon.ico:1-1]()

## Best Practices

1.  **Resource Management**:
    -   Always free resources in reverse order of allocation
    -   Use proper error handling to avoid resource leaks

2.  **Error Handling**:
    -   Check return values from all API calls
    -   Use the service-specific error messages for debugging

3.  **Threading**:
    -   The library is not thread-safe; use external synchronization
    -   Don't share client handles across threads

4.  **Device Connectivity**:
    -   Handle device disconnection gracefully
    -   Subscribe to device events for automatic reconnection

5.  **API Usage**:
    -   Start with the lockdown service for authentication
    -   Use the appropriate service for each task

By following these developer resources and best practices, you'll be able to effectively integrate libimobiledevice into your applications and leverage its full potential for iOS device interaction.

---

# Page: Python Bindings

# Python Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cython/Makefile.am](cython/Makefile.am)
- [cython/afc.pxi](cython/afc.pxi)
- [cython/debugserver.pxi](cython/debugserver.pxi)
- [cython/diagnostics_relay.pxi](cython/diagnostics_relay.pxi)
- [cython/file_relay.pxi](cython/file_relay.pxi)
- [cython/heartbeat.pxi](cython/heartbeat.pxi)
- [cython/house_arrest.pxi](cython/house_arrest.pxi)
- [cython/imobiledevice.pxd](cython/imobiledevice.pxd)
- [cython/imobiledevice.pyx](cython/imobiledevice.pyx)
- [cython/installation_proxy.pxi](cython/installation_proxy.pxi)
- [cython/lockdown.pxi](cython/lockdown.pxi)
- [cython/misagent.pxi](cython/misagent.pxi)
- [cython/mobile_image_mounter.pxi](cython/mobile_image_mounter.pxi)
- [cython/mobilebackup.pxi](cython/mobilebackup.pxi)
- [cython/mobilebackup2.pxi](cython/mobilebackup2.pxi)
- [cython/mobilesync.pxi](cython/mobilesync.pxi)
- [cython/notification_proxy.pxi](cython/notification_proxy.pxi)
- [cython/restore.pxi](cython/restore.pxi)
- [cython/sbservices.pxi](cython/sbservices.pxi)
- [cython/screenshotr.pxi](cython/screenshotr.pxi)
- [cython/webinspector.pxi](cython/webinspector.pxi)
- [m4/ac_pkg_cython.m4](m4/ac_pkg_cython.m4)
- [m4/cython_python.m4](m4/cython_python.m4)

</details>





## Purpose and Scope

This document describes the Cython-based Python bindings for libimobiledevice, which provide a Python interface to the native C library. The bindings enable Python applications to discover iOS devices, establish connections, and communicate with device services using Python objects and methods instead of raw C APIs.

For documentation on the underlying C API, see [API Reference](#5.2). For command-line tools that use the C library directly, see [Command-Line Tools](#4).

The Python bindings are distributed as a compiled extension module (`imobiledevice.so`) that wraps the core libimobiledevice functionality. They provide Pythonic access to device management, service clients, and error handling while maintaining the same architectural patterns as the C library.

---

## Architecture Overview

The Python bindings are implemented using Cython, which allows writing Python-like code that compiles to efficient C code. The bindings wrap libimobiledevice's C types and functions into Python classes and methods.

### Layered Binding Structure

```mermaid
graph TB
    subgraph "Python User Code"
        USER["Python Application"]
    end
    
    subgraph "Python Bindings Layer"
        IDEVICE["iDevice class<br/>Wraps idevice_t"]
        ICONN["iDeviceConnection class<br/>Wraps idevice_connection_t"]
        LOCKDOWN["LockdownClient class<br/>Wraps lockdownd_client_t"]
        SERVICES["Service Client Classes<br/>AfcClient, MobileBackup2Client, etc."]
        ERRORS["Error Classes<br/>BaseError, iDeviceError, etc."]
    end
    
    subgraph "Cython Bridge"
        PYX["imobiledevice.pyx<br/>Main implementation"]
        PXD["imobiledevice.pxd<br/>Type declarations"]
        PXI["Service .pxi files<br/>lockdown.pxi, afc.pxi, etc."]
    end
    
    subgraph "Native C Library"
        LIBIMD["libimobiledevice-1.0.so"]
    end
    
    USER --> IDEVICE
    USER --> LOCKDOWN
    USER --> SERVICES
    
    IDEVICE --> ICONN
    LOCKDOWN --> SERVICES
    
    IDEVICE --> PYX
    ICONN --> PYX
    LOCKDOWN --> PYX
    SERVICES --> PXI
    ERRORS --> PYX
    
    PYX --> PXD
    PXI --> PXD
    
    PYX --> LIBIMD
    PXI --> LIBIMD
    
    style PYX fill:#f9f9f9
    style LIBIMD fill:#e9e9e9
```

**Sources:** [cython/imobiledevice.pyx:1-294](), [cython/imobiledevice.pxd:1-110](), [cython/Makefile.am:1-84]()

---

## Build System and Compilation

The Python bindings are built using the Autotools build system in conjunction with Cython. The build process converts Cython source files (`.pyx`) into C code, which is then compiled into a Python extension module.

### Build Components

| Component | File | Purpose |
|-----------|------|---------|
| Build Configuration | `cython/Makefile.am` | Defines build rules, dependencies, and compiler flags |
| Main Implementation | `imobiledevice.pyx` | Core Cython implementation with device and connection classes |
| Type Declarations | `imobiledevice.pxd` | C type declarations and Python class definitions |
| Service Implementations | `*.pxi` files | Individual service client implementations (21 services) |

### Compilation Flow

```mermaid
graph LR
    subgraph "Source Files"
        PYX["imobiledevice.pyx"]
        PXD["imobiledevice.pxd"]
        PXI["Service .pxi files<br/>lockdown.pxi<br/>afc.pxi<br/>mobilebackup2.pxi<br/>etc."]
    end
    
    subgraph "Cython Compiler"
        CYTHON["cython command<br/>-I CYTHON_PLIST_INCLUDE_DIR<br/>-I src/"]
    end
    
    subgraph "C Compilation"
        CCODE["imobiledevice.c<br/>Generated C code"]
        GCC["C Compiler<br/>with Python headers"]
    end
    
    subgraph "Output"
        SO["imobiledevice.so<br/>Python extension module"]
    end
    
    PYX --> CYTHON
    PXD --> CYTHON
    PXI --> CYTHON
    
    CYTHON --> CCODE
    CCODE --> GCC
    GCC --> SO
    
    style CYTHON fill:#f9f9f9
    style SO fill:#e9e9e9
```

The Makefile defines the compilation rule at [cython/Makefile.am:79-82]() which invokes Cython with include paths for both plist support and libimobiledevice headers.

**Sources:** [cython/Makefile.am:16-84](), [cython/Makefile.am:18-41]()

### Service Modules Included

The bindings include 21 service client implementations, each in a separate `.pxi` file:

| Service | File | Purpose |
|---------|------|---------|
| Lockdown | `lockdown.pxi` | Device pairing and service broker |
| AFC | `afc.pxi` | File system access |
| MobileBackup | `mobilebackup.pxi` | Legacy backup service |
| MobileBackup2 | `mobilebackup2.pxi` | Modern backup/restore |
| MobileSync | `mobilesync.pxi` | Data synchronization |
| NotificationProxy | `notification_proxy.pxi` | Device notifications |
| SpringBoardServices | `sbservices.pxi` | SpringBoard interface |
| FileRelay | `file_relay.pxi` | System file access |
| ScreenshotR | `screenshotr.pxi` | Screenshot capture |
| InstallationProxy | `installation_proxy.pxi` | App management |
| MobileImageMounter | `mobile_image_mounter.pxi` | Disk image mounting |
| WebInspector | `webinspector.pxi` | Web debugging |
| Heartbeat | `heartbeat.pxi` | Connection keepalive |
| DiagnosticsRelay | `diagnostics_relay.pxi` | Device diagnostics |
| MisAgent | `misagent.pxi` | Provisioning profiles |
| HouseArrest | `house_arrest.pxi` | App sandbox access |
| Restore | `restore.pxi` | Device restore protocol |
| DebugServer | `debugserver.pxi` | Application debugging |

**Sources:** [cython/Makefile.am:23-41]()

---

## Core Classes

### Class Hierarchy

```mermaid
graph TB
    BASE["Base<br/>handle_error()<br/>_error()"]
    BASEERROR["BaseError<br/>Exception base class"]
    BASESERVICE["BaseService"]
    
    IDEVICE["iDevice<br/>Device discovery & management"]
    IDEVCONN["iDeviceConnection<br/>Connection management"]
    
    IDEVICEERROR["iDeviceError"]
    LOCKDOWNERROR["LockdownError"]
    AFCERROR["AfcError"]
    MOBILESYNCERROR["MobileSyncError"]
    NPERROR["NotificationProxyError"]
    INSTPROXYERROR["InstallationProxyError"]
    SBSERVICESERROR["SpringboardServicesError"]
    DEBUGSERVERERROR["DebugServerError"]
    MOBILEIMAGEMOUNTERROR["MobileImageMounterError"]
    
    PLISTSVC["PropertyListService<br/>send()<br/>receive()"]
    DEVICELINKSVC["DeviceLinkService"]
    
    LOCKDOWN["LockdownClient<br/>Service broker"]
    AFCCLIENT["AfcClient<br/>File operations"]
    MOBILESYNCCLIENT["MobileSyncClient<br/>Sync operations"]
    NPCLIENT["NotificationProxyClient<br/>Notifications"]
    INSTPROXYCLIENT["InstallationProxyClient<br/>App management"]
    SBSERVICESCLIENT["SpringboardServicesClient<br/>Springboard interaction"]
    DEBUGSERVERCLIENT["DebugServerClient<br/>Debugging"]
    MOBILEIMAGEMOUNTERCLIENT["MobileImageMounterClient<br/>Image mounting"]
    
    BASE --> IDEVICE
    BASE --> IDEVCONN
    BASE --> BASESERVICE
    BASE --> PLISTSVC
    
    BASEERROR --> IDEVICEERROR
    BASEERROR --> LOCKDOWNERROR
    BASEERROR --> AFCERROR
    BASEERROR --> MOBILESYNCERROR
    BASEERROR --> NPERROR
    BASEERROR --> INSTPROXYERROR
    BASEERROR --> SBSERVICESERROR
    BASEERROR --> DEBUGSERVERERROR
    BASEERROR --> MOBILEIMAGEMOUNTERROR
    
    BASESERVICE --> PLISTSVC
    PLISTSVC --> DEVICELINKSVC
    PLISTSVC --> LOCKDOWN
    
    DEVICELINKSVC --> MOBILESYNCCLIENT
    PLISTSVC --> AFCCLIENT
    PLISTSVC --> NPCLIENT
    PLISTSVC --> INSTPROXYCLIENT
    PLISTSVC --> SBSERVICESCLIENT
    PLISTSVC --> DEBUGSERVERCLIENT
    PLISTSVC --> MOBILEIMAGEMOUNTERCLIENT
    
    style BASE fill:#f9f9f9
    style BASEERROR fill:#f9f9f9
    style PLISTSVC fill:#e9e9e9
```

**Sources:** [cython/imobiledevice.pyx:25-32](), [cython/imobiledevice.pyx:176-225](), [cython/imobiledevice.pyx:230-275](), [cython/imobiledevice.pxd:12-66](), [cython/lockdown.pxi:71-117](), [cython/afc.pxi:75-107](), [cython/mobilesync.pxi:58-74](), [cython/notification_proxy.pxi:76-85](), [cython/installation_proxy.pxi:33-44](), [cython/sbservices.pxi:17-26](), [cython/debugserver.pxi:33-43](), [cython/mobile_image_mounter.pxi:21-30]()

---

## Device Management Classes

### iDevice Class

The `iDevice` class wraps the `idevice_t` C type and provides device discovery and connection management.

#### Class Definition and Construction

```mermaid
graph LR
    subgraph "Python Interface"
        INIT["__cinit__<br/>udid: str or None"]
        DEALLOC["__dealloc__<br/>Cleanup"]
        CONNECT["connect(port)<br/>Returns iDeviceConnection"]
        PROPS["Properties:<br/>udid<br/>handle"]
    end
    
    subgraph "C API Calls"
        NEW["idevice_new<br/>idevice_t* device<br/>char* udid"]
        FREE["idevice_free<br/>idevice_t device"]
        CONN_C["idevice_connect<br/>uint16_t port<br/>idevice_connection_t* conn"]
        GETUDID["idevice_get_udid"]
        GETHANDLE["idevice_get_handle"]
    end
    
    INIT --> NEW
    DEALLOC --> FREE
    CONNECT --> CONN_C
    PROPS --> GETUDID
    PROPS --> GETHANDLE
    
    style INIT fill:#f9f9f9
    style NEW fill:#e9e9e9
```

**Implementation Details:**

- **Constructor** [cython/imobiledevice.pyx:177-183](): Accepts optional `udid` parameter (string or None). If `udid` is `None`, connects to the first available device.
- **Destructor** [cython/imobiledevice.pyx:185-187](): Automatically calls `idevice_free()` when object is garbage collected.
- **connect() method** [cython/imobiledevice.pyx:192-207](): Creates and returns an `iDeviceConnection` object for a specific port.
- **udid property** [cython/imobiledevice.pyx:209-220](): Returns the device's unique identifier.
- **handle property** [cython/imobiledevice.pyx:221-225](): Returns the underlying device handle.

**Sources:** [cython/imobiledevice.pyx:176-225](), [cython/imobiledevice.pxd:52-55]()

### iDeviceConnection Class

The `iDeviceConnection` class wraps `idevice_connection_t` and provides methods for sending and receiving data over a device connection.

#### Connection Methods

| Method | Parameters | Returns | Purpose |
|--------|------------|---------|---------|
| `receive()` | `max_len`: int | bytes | Receive data (blocking) |
| `receive_timeout()` | `max_len`: int, `timeout`: unsigned int | bytes | Receive with timeout |
| `disconnect()` | None | None | Close connection |

**Implementation:**

```mermaid
graph TB
    subgraph "Python Methods"
        RECV["receive(max_len)<br/>Blocking receive"]
        RECV_TO["receive_timeout(max_len, timeout)<br/>Receive with timeout"]
        DISC["disconnect()<br/>Close connection"]
    end
    
    subgraph "C Functions"
        RECV_C["idevice_connection_receive<br/>char* data<br/>uint32_t len<br/>uint32_t* recv_bytes"]
        RECV_TO_C["idevice_connection_receive_timeout<br/>+ unsigned int timeout"]
        DISC_C["idevice_disconnect<br/>idevice_connection_t conn"]
    end
    
    subgraph "Memory Management"
        MALLOC["malloc(max_len)<br/>Allocate buffer"]
        FREE["free(c_data)<br/>Release buffer"]
    end
    
    RECV --> MALLOC
    RECV_TO --> MALLOC
    
    MALLOC --> RECV_C
    MALLOC --> RECV_TO_C
    
    RECV_C --> FREE
    RECV_TO_C --> FREE
    
    DISC --> DISC_C
    
    style RECV fill:#f9f9f9
    style RECV_C fill:#e9e9e9
```

**Key Implementation Notes:**

- **receive()** [cython/imobiledevice.pyx:151-164](): Allocates a C buffer using `malloc()`, calls the native receive function, converts the result to Python bytes, and ensures buffer cleanup in a `finally` block.
- **receive_timeout()** [cython/imobiledevice.pyx:136-149](): Same pattern as `receive()` but with timeout parameter.
- **disconnect()** [cython/imobiledevice.pyx:166-169](): Explicitly closes the connection.

**Sources:** [cython/imobiledevice.pyx:132-172](), [cython/imobiledevice.pxd:45-50]()

---

## Error Handling

The Python bindings implement a hierarchical error handling system that translates C error codes into Python exceptions.

### Error Class Hierarchy

```mermaid
graph TB
    EXCEPTION["Exception<br/>Python built-in"]
    
    BASEERROR["BaseError<br/>_c_errcode: int16_t<br/>_lookup_table: dict<br/>message property<br/>code property"]
    
    IDEVICEERROR["iDeviceError<br/>Device-level errors"]
    LOCKDOWNERROR["LockdownError<br/>Lockdown service errors"]
    AFCERROR["AfcError<br/>File system errors"]
    MOBILESYNCERROR["MobileSyncError<br/>MobileSync service errors"]
    NPERROR["NotificationProxyError<br/>Notification Proxy service errors"]
    INSTPROXYERROR["InstallationProxyError<br/>Installation Proxy service errors"]
    SBSERVICESERROR["SpringboardServicesError<br/>Springboard Services errors"]
    DEBUGSERVERERROR["DebugServerError<br/>Debug Server errors"]
    MOBILEIMAGEMOUNTERROR["MobileImageMounterError<br/>Mobile Image Mounter errors"]
    
    EXCEPTION --> BASEERROR
    BASEERROR --> IDEVICEERROR
    BASEERROR --> LOCKDOWNERROR
    BASEERROR --> AFCERROR
    BASEERROR --> MOBILESYNCERROR
    BASEERROR --> NPERROR
    BASEERROR --> INSTPROXYERROR
    BASEERROR --> SBSERVICESERROR
    BASEERROR --> DEBUGSERVERERROR
    BASEERROR --> MOBILEIMAGEMOUNTERROR
    
    style BASEERROR fill:#f9f9f9
```

### BaseError Implementation

The `BaseError` class [cython/imobiledevice.pyx:1-23]() provides the foundation for all error handling:

**Structure:**
- `_c_errcode`: Stores the numeric error code from C API
- `_lookup_table`: Dictionary mapping error codes to human-readable messages
- `message` property: Returns descriptive error message
- `code` property: Returns numeric error code

**Error Handling Pattern:**

```mermaid
sequenceDiagram
    participant PY as "Python Code"
    participant BASE as "Base.handle_error()"
    participant CERR as "C Function"
    participant EXC as "Exception Raised"
    
    PY->>BASE: Call method
    BASE->>CERR: Execute C function
    CERR-->>BASE: Return error code
    
    alt Error code == 0 (success)
        BASE-->>PY: Return normally
    else Error code != 0 (failure)
        BASE->>BASE: Create error object<br/>via _error(ret)
        BASE->>EXC: raise error
        EXC-->>PY: Exception propagated
    end
```

The `Base` class [cython/imobiledevice.pyx:25-32]() provides the `handle_error()` method used by all service classes to check return codes and raise appropriate exceptions.

**Sources:** [cython/imobiledevice.pyx:1-32](), [cython/imobiledevice.pxd:12-20]()

### iDeviceError Codes

The `iDeviceError` class [cython/imobiledevice.pyx:64-75]() defines error codes for device-level operations:

| Error Code | Constant | Message |
|------------|----------|---------|
| 0 | `IDEVICE_E_SUCCESS` | Success |
| -1 | `IDEVICE_E_INVALID_ARG` | Invalid argument |
| -2 | `IDEVICE_E_UNKNOWN_ERROR` | Unknown error |
| -3 | `IDEVICE_E_NO_DEVICE` | No device |
| -4 | `IDEVICE_E_NOT_ENOUGH_DATA` | Not enough data |
| -6 | `IDEVICE_E_SSL_ERROR` | SSL Error |
| -7 | `IDEVICE_E_TIMEOUT` | Connection timeout |

**Sources:** [cython/imobiledevice.pyx:34-75]()

---

## Service Client Classes

Service clients are built on top of two base classes that provide different communication patterns:

### PropertyListService Base Class

The `PropertyListService` class [cython/imobiledevice.pyx:233-272]() provides plist-based communication for most iOS services:

**Methods:**
- `send(node)`: Send a plist node to the service
- `receive()`: Receive a plist node from the service (blocking)
- `receive_with_timeout(timeout_ms)`: Receive with timeout

```mermaid
graph LR
    subgraph "Python Layer"
        SEND["send(plist.Node)<br/>Convert Python to C"]
        RECV["receive()<br/>Convert C to Python"]
    end
    
    subgraph "C Layer"
        SEND_C["_send(plist_t)<br/>Implemented by subclass"]
        RECV_C["_receive(plist_t*)<br/>Implemented by subclass"]
    end
    
    subgraph "Plist Library"
        PLIST_NODE["plist.Node<br/>Python wrapper"]
        PLIST_C["plist_t<br/>C type"]
        CONVERT["plist_t_to_node()<br/>C to Python conversion"]
    end
    
    SEND --> SEND_C
    RECV --> RECV_C
    
    SEND_C --> PLIST_C
    RECV_C --> PLIST_C
    PLIST_C --> CONVERT
    CONVERT --> PLIST_NODE
    
    style SEND fill:#f9f9f9
    style PLIST_C fill:#e9e9e9
```

**Sources:** [cython/imobiledevice.pyx:233-272](), [cython/imobiledevice.pxd:60-66]()

### DeviceLinkService Base Class

The `DeviceLinkService` class [cython/imobiledevice.pyx:274-275]() extends `PropertyListService` for services that use the DeviceLink protocol (e.g., MobileBackup2, MobileSync).

### Service Client Pattern

Each service is implemented in a separate `.pxi` file and follows a consistent pattern:

```mermaid
graph TB
    subgraph "Service Client Structure"
        ERROR["ServiceError class<br/>Inherits BaseError<br/>Defines error codes"]
        CLIENT["ServiceClient class<br/>Inherits PropertyListService<br/>or DeviceLinkService"]
        WRAPPER["Wrapper Methods<br/>Python-friendly interface"]
        CPRIVATE["_c_client handle<br/>Wraps C service_client_t"]
    end
    
    subgraph "Common Methods"
        NEW["__cinit__<br/>Creates client from<br/>LockdownServiceDescriptor"]
        DEALLOC["__dealloc__<br/>Frees C client"]
        CUSTOM["Service-specific methods<br/>Wrap C API calls"]
    end
    
    CLIENT --> ERROR
    CLIENT --> CPRIVATE
    CLIENT --> NEW
    CLIENT --> DEALLOC
    CLIENT --> CUSTOM
    CLIENT --> WRAPPER
    
    style CLIENT fill:#f9f9f9
```

**Sources:** [cython/imobiledevice.pyx:230-275](), [cython/Makefile.am:23-41]()

---

## Module-Level Functions

The bindings provide several module-level functions for device management and debugging:

### Device Discovery and Events

| Function | Parameters | Returns | Purpose |
|----------|------------|---------|---------|
| `get_device_list()` | None | list of bytes | Returns list of device UDIDs |
| `event_subscribe()` | callback function | None | Subscribe to device events |
| `event_unsubscribe()` | None | None | Unsubscribe from events |
| `set_debug_level()` | level: int | None | Set library debug verbosity |

**Event Handling Flow:**

```mermaid
sequenceDiagram
    participant APP as "Python Application"
    participant BIND as "Python Bindings"
    participant CB as "idevice_event_cb<br/>C callback"
    participant LIB as "libimobiledevice"
    
    APP->>BIND: event_subscribe(callback)
    BIND->>LIB: idevice_event_subscribe<br/>(C callback, user_data)
    LIB-->>BIND: Registered
    
    Note over LIB: Device connected/disconnected
    
    LIB->>CB: Invoke callback
    CB->>CB: Create iDeviceEvent object
    CB->>APP: Call Python callback(event)
    APP-->>CB: Process event
```

**Implementation Details:**

- **get_device_list()** [cython/imobiledevice.pyx:110-130](): Calls `idevice_get_device_list()`, converts the C array to Python list, and ensures proper cleanup.
- **event_subscribe()** [cython/imobiledevice.pyx:102-104](): Registers a Python callback function for device add/remove events. Uses a C callback wrapper [cython/imobiledevice.pyx:97-100]() to bridge C and Python.
- **iDeviceEvent class** [cython/imobiledevice.pyx:80-95](): Wraps device event information with properties: `event` (add/remove), `udid`, and `conn_type`.

**Sources:** [cython/imobiledevice.pyx:77-130]()

---

## LockdownClient Integration

The `LockdownClient` is the primary interface for interacting with iOS devices and starting services. It is defined in the included `lockdown.pxi` file.

### LockdownClient Structure

```mermaid
graph TB
    subgraph "LockdownClient"
        CLIENT["LockdownClient<br/>Inherits PropertyListService"]
        HANDLE["_c_client<br/>lockdownd_client_t*"]
        DEVICE["device property<br/>Reference to iDevice"]
    end
    
    subgraph "Core Methods"
        NEW["__cinit__<br/>Creates from iDevice<br/>Performs handshake"]
        QUERY["query_type()<br/>Get device type"]
        GETVAL["get_value(domain, key)<br/>Query device info"]
        SETVAL["set_value(domain, key, value)<br/>Set device value"]
    end
    
    subgraph "Service Management"
        START["start_service(service_name)<br/>Returns ServiceDescriptor"]
        GETCLIENT["get_service_client(class)<br/>Creates service client"]
    end
    
    subgraph "Pairing"
        PAIR["pair(pair_record)<br/>Pair device"]
        VALIDATE["validate_pair(pair_record)<br/>Validate pairing"]
        UNPAIR["unpair(pair_record)<br/>Remove pairing"]
    end
    
    subgraph "Session Management"
        SESSION["start_session(host_id)<br/>Start SSL session"]
        STOP["stop_session(session_id)<br/>End session"]
        GOODBYE["goodbye()<br/>Close lockdown"]
    end
    
    CLIENT --> HANDLE
    CLIENT --> DEVICE
    CLIENT --> NEW
    CLIENT --> QUERY
    CLIENT --> GETVAL
    CLIENT --> SETVAL
    CLIENT --> START
    CLIENT --> GETCLIENT
    CLIENT --> PAIR
    CLIENT --> VALIDATE
    CLIENT --> UNPAIR
    CLIENT --> SESSION
    CLIENT --> STOP
    CLIENT --> GOODBYE
    
    style CLIENT fill:#f9f9f9
    style START fill:#e9e9e9
```

**Key Methods:**

- **start_service()**: Requests the lockdown daemon to start a specific service, returns a `LockdownServiceDescriptor` with port and SSL information.
- **get_service_client()**: Convenience method that calls `start_service()` and instantiates the appropriate service client class.

**Sources:** [cython/imobiledevice.pxd:68-110]()

---

## Installation and Usage

### Installation Requirements

The Python bindings require:
- Python development headers (`python-dev` or `python3-dev`)
- Cython compiler (`cython`)
- libplist Python bindings
- libimobiledevice C library and headers

### Build Configuration

The build system checks for Cython support and conditionally builds the bindings:

```mermaid
graph LR
    subgraph "Configure Phase"
        CONFIGURE["configure.ac<br/>Check HAVE_CYTHON"]
    end
    
    subgraph "Conditional Build"
        COND["if HAVE_CYTHON"]
        BUILD["Build imobiledevice.la"]
        SKIP["Skip Python bindings"]
    end
    
    subgraph "Installation"
        INSTALL["Install to pyexecdir<br/>Python site-packages"]
    end
    
    CONFIGURE --> COND
    COND -->|Yes| BUILD
    COND -->|No| SKIP
    BUILD --> INSTALL
    
    style CONFIGURE fill:#f9f9f9
    style BUILD fill:#e9e9e9
```

The installation directory is configured via the `pyexecdir` variable [cython/Makefile.am:53-54](), which points to the Python site-packages directory. The `AC_PROG_CYTHON` macro [m4/ac_pkg_cython.m4:2-67]() is used to locate the `cython` executable and verify its version.

**Sources:** [cython/Makefile.am:16-84](), [m4/ac_pkg_cython.m4:2-67]()

### Basic Usage Pattern

The typical workflow for using the Python bindings follows this pattern:

1. **Import the module**: `import imobiledevice`
2. **Create device instance**: `device = imobiledevice.iDevice(udid=None)`
3. **Create lockdown client**: `lockdown = imobiledevice.LockdownClient(device)`
4. **Start service**: `service_client = lockdown.get_service_client(ServiceClass)`
5. **Use service**: Call service-specific methods
6. **Cleanup**: Objects are automatically cleaned up when garbage collected

**Exception Handling:**

All operations that can fail raise service-specific exceptions (e.g., `iDeviceError`, `LockdownError`). Applications should wrap calls in try-except blocks to handle errors appropriately.

**Sources:** [cython/imobiledevice.pyx:1-294]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3rd_party/ed25519/Makefile.am](3rd_party/ed25519/Makefile.am)
- [Makefile.am](Makefile.am)
- [autogen.sh](autogen.sh)
- [docs/Makefile.am](docs/Makefile.am)
- [include/Makefile.am](include/Makefile.am)
- [include/libimobiledevice/afc.h](include/libimobiledevice/afc.h)
- [include/libimobiledevice/libimobiledevice.h](include/libimobiledevice/libimobiledevice.h)
- [include/libimobiledevice/lockdown.h](include/libimobiledevice/lockdown.h)
- [src/afc.c](src/afc.c)
- [src/idevice.c](src/idevice.c)
- [src/idevice.h](src/idevice.h)
- [src/lockdown.c](src/lockdown.c)
- [src/lockdown.h](src/lockdown.h)

</details>



This page provides high-level documentation of the most important public interfaces in libimobiledevice. It covers device discovery, connection management, the lockdown service broker, and common service clients like AFC. For information about using the Python bindings, see [Python Bindings](#5.1). For detailed protocol documentation, see the relevant sections in [Device Services](#3).

## Core Type Hierarchy

The library uses an object-oriented design with opaque handle types. All client types follow a consistent pattern for creation, usage, and cleanup.

```mermaid
graph TB
    subgraph "Device Layer"
        IDEV["idevice_t<br/>Device Handle"]
        CONN["idevice_connection_t<br/>Raw Connection"]
    end
    
    subgraph "Service Broker Layer"
        LOCK["lockdownd_client_t<br/>Lockdown Client"]
        DESC["lockdownd_service_descriptor_t<br/>Service Descriptor"]
    end
    
    subgraph "Service Client Layer"
        AFC["afc_client_t<br/>AFC Client"]
        MBAK["mobilebackup2_client_t<br/>Backup Client"]
        SYSLOG["syslog_relay_client_t<br/>Syslog Client"]
        OTHER["Other Service Clients"]
    end
    
    IDEV -->|"idevice_connect()"| CONN
    CONN -->|"property_list_service_client_new()"| LOCK
    LOCK -->|"lockdownd_start_service()"| DESC
    DESC -->|"afc_client_new()"| AFC
    DESC -->|"mobilebackup2_client_new()"| MBAK
    DESC -->|"syslog_relay_client_new()"| SYSLOG
    DESC --> OTHER
```

**Sources:** [include/libimobiledevice/libimobiledevice.h:63-67](), [include/libimobiledevice/lockdown.h:82-101](), [include/libimobiledevice/afc.h:94-95]()

## Device Discovery and Connection

The `idevice_t` type represents a physical or network-connected iOS device. The connection handle `idevice_connection_t` represents an active socket connection to a specific port on the device.

### Device Discovery Functions

| Function | Purpose |
|----------|---------|
| `idevice_get_device_list()` | Get list of USB-connected devices (UDIDs only) |
| `idevice_get_device_list_extended()` | Get devices with connection type information |
| `idevice_events_subscribe()` | Subscribe to device add/remove events |
| `idevice_events_unsubscribe()` | Unsubscribe from events |

**Sources:** [include/libimobiledevice/libimobiledevice.h:186-215]()

### Device Creation and Connection

```mermaid
sequenceDiagram
    participant App as "Application"
    participant API as "libimobiledevice API"
    participant Dev as "iOS Device"
    
    App->>API: idevice_new_with_options(udid, options)
    API-->>App: idevice_t device
    
    App->>API: idevice_connect(device, port)
    API->>Dev: Connect to port
    Dev-->>API: Connection established
    API-->>App: idevice_connection_t connection
    
    App->>API: idevice_connection_send(data)
    API->>Dev: Send data
    
    App->>API: idevice_connection_receive(buffer)
    Dev-->>API: Receive data
    API-->>App: bytes received
    
    App->>API: idevice_disconnect(connection)
    App->>API: idevice_free(device)
```

**Sources:** [include/libimobiledevice/libimobiledevice.h:236-289]()

### Key Device Functions

```c
// Create device handle
idevice_error_t idevice_new_with_options(
    idevice_t *device,
    const char *udid,
    enum idevice_options options  // IDEVICE_LOOKUP_USBMUX | IDEVICE_LOOKUP_NETWORK
);

// Connect to port
idevice_error_t idevice_connect(
    idevice_t device,
    uint16_t port,
    idevice_connection_t *connection
);

// Send data
idevice_error_t idevice_connection_send(
    idevice_connection_t connection,
    const char *data,
    uint32_t len,
    uint32_t *sent_bytes
);

// Receive data
idevice_error_t idevice_connection_receive(
    idevice_connection_t connection,
    char *data,
    uint32_t len,
    uint32_t *recv_bytes
);

// Enable SSL/TLS
idevice_error_t idevice_connection_enable_ssl(
    idevice_connection_t connection
);

// Cleanup
idevice_error_t idevice_disconnect(idevice_connection_t connection);
idevice_error_t idevice_free(idevice_t device);
```

**Sources:** [include/libimobiledevice/libimobiledevice.h:259-358]()

### Device Options

The `idevice_options` enum controls device lookup behavior:

| Option | Value | Description |
|--------|-------|-------------|
| `IDEVICE_LOOKUP_USBMUX` | `1 << 1` | Include USB devices |
| `IDEVICE_LOOKUP_NETWORK` | `1 << 2` | Include network devices |
| `IDEVICE_LOOKUP_PREFER_NETWORK` | `1 << 3` | Prefer network if available via both |

**Sources:** [include/libimobiledevice/libimobiledevice.h:70-74]()

## Lockdown Client

The `lockdownd_client_t` is the central service broker. All iOS services must be started through lockdown, which handles authentication, pairing, and session management.

### Lockdown Client Lifecycle

```mermaid
graph LR
    NEW["lockdownd_client_new()"] --> QUERY["lockdownd_query_type()"]
    QUERY --> PAIR["lockdownd_pair()"]
    PAIR --> VALIDATE["lockdownd_validate_pair()"]
    VALIDATE --> SESSION["lockdownd_start_session()"]
    SESSION --> SERVICES["lockdownd_start_service()"]
    SERVICES --> STOP["lockdownd_stop_session()"]
    STOP --> FREE["lockdownd_client_free()"]
    
    NEW -.shortcut.-> HANDSHAKE["lockdownd_client_new_with_handshake()"]
    HANDSHAKE --> SERVICES
```

**Sources:** [include/libimobiledevice/lockdown.h:133-162](), [src/lockdown.c:615-697](), [src/lockdown.c:699-790]()

### Key Lockdown Functions

#### Client Creation

```c
// Manual creation (requires pairing/session setup)
lockdownd_error_t lockdownd_client_new(
    idevice_t device,
    lockdownd_client_t *client,
    const char *label
);

// Automatic handshake (handles pairing and session)
lockdownd_error_t lockdownd_client_new_with_handshake(
    idevice_t device,
    lockdownd_client_t *client,
    const char *label
);
```

**Sources:** [include/libimobiledevice/lockdown.h:133-152](), [src/lockdown.c:615-697](), [src/lockdown.c:699-790]()

#### Device Information

```c
// Get device value (domain/key lookup)
lockdownd_error_t lockdownd_get_value(
    lockdownd_client_t client,
    const char *domain,      // NULL for global
    const char *key,         // NULL for all keys
    plist_t *value
);

// Set device value
lockdownd_error_t lockdownd_set_value(
    lockdownd_client_t client,
    const char *domain,
    const char *key,
    plist_t value
);

// Query lockdown type ("com.apple.mobile.lockdown")
lockdownd_error_t lockdownd_query_type(
    lockdownd_client_t client,
    char **type
);
```

**Sources:** [include/libimobiledevice/lockdown.h:177-212](), [src/lockdown.c:358-401](), [src/lockdown.c:403-455]()

#### Pairing Operations

```c
// Pair device (generates or uses pair record)
lockdownd_error_t lockdownd_pair(
    lockdownd_client_t client,
    lockdownd_pair_record_t pair_record  // NULL to use internal management
);

// Validate existing pairing
lockdownd_error_t lockdownd_validate_pair(
    lockdownd_client_t client,
    lockdownd_pair_record_t pair_record
);

// Unpair device
lockdownd_error_t lockdownd_unpair(
    lockdownd_client_t client,
    lockdownd_pair_record_t pair_record
);
```

**Sources:** [include/libimobiledevice/lockdown.h:297-349](), [src/lockdown.c:1066-1092]()

#### Session Management

```c
// Start secure session with device
lockdownd_error_t lockdownd_start_session(
    lockdownd_client_t client,
    const char *host_id,
    char **session_id,
    int *ssl_enabled
);

// Stop session
lockdownd_error_t lockdownd_stop_session(
    lockdownd_client_t client,
    const char *session_id
);
```

**Sources:** [include/libimobiledevice/lockdown.h:245-269](), [src/lockdown.c:1158-1240](), [src/lockdown.c:233-283]()

#### Service Startup

```c
// Start a service and get connection descriptor
lockdownd_error_t lockdownd_start_service(
    lockdownd_client_t client,
    const char *identifier,                    // e.g., "com.apple.afc"
    lockdownd_service_descriptor_t *service
);

// Service descriptor structure
struct lockdownd_service_descriptor {
    uint16_t port;         // Port number
    uint8_t ssl_enabled;   // Whether SSL is required
    char* identifier;      // Service identifier
};
```

**Sources:** [include/libimobiledevice/lockdown.h:96-101](), [include/libimobiledevice/lockdown.h:215-226](), [src/lockdown.c:1244-1307]()

### Common Lockdown Values

Frequently accessed device information keys:

| Key | Domain | Description |
|-----|--------|-------------|
| `UniqueDeviceID` | NULL | Device UDID |
| `DeviceName` | NULL | User-assigned device name |
| `ProductVersion` | NULL | iOS version (e.g., "15.0") |
| `DeviceClass` | NULL | "iPhone", "iPad", "iPod", etc. |
| `ProductType` | NULL | Hardware model identifier |
| `WiFiAddress` | NULL | WiFi MAC address |
| `BluetoothAddress` | NULL | Bluetooth MAC address |

**Sources:** [src/lockdown.c:552-566](), [src/lockdown.c:598-613](), [src/lockdown.c:658-694]()

## AFC Client

The `afc_client_t` provides file system access via the Apple File Conduit protocol. It implements standard file operations with a handle-based API similar to POSIX.

### AFC Client Creation

```c
// Create AFC client from service descriptor
afc_error_t afc_client_new(
    idevice_t device,
    lockdownd_service_descriptor_t service,
    afc_client_t *client
);

// Convenience function (does lockdown + start service)
afc_error_t afc_client_start_service(
    idevice_t device,
    afc_client_t *client,
    const char *label
);

// Cleanup
afc_error_t afc_client_free(afc_client_t client);
```

**Sources:** [include/libimobiledevice/afc.h:111-132](), [src/afc.c:121-145]()

### AFC File Operations

```mermaid
graph TB
    OPEN["afc_file_open(path, mode)"] --> HANDLE["File Handle: uint64_t"]
    HANDLE --> READ["afc_file_read(handle, buffer, length)"]
    HANDLE --> WRITE["afc_file_write(handle, data, length)"]
    HANDLE --> SEEK["afc_file_seek(handle, offset, whence)"]
    HANDLE --> TELL["afc_file_tell(handle)"]
    HANDLE --> TRUNC["afc_file_truncate(handle, size)"]
    HANDLE --> LOCK["afc_file_lock(handle, operation)"]
    HANDLE --> CLOSE["afc_file_close(handle)"]
```

**Sources:** [include/libimobiledevice/afc.h:202-296]()

### Key AFC Functions

#### File Operations

```c
// Open file
afc_error_t afc_file_open(
    afc_client_t client,
    const char *filename,
    afc_file_mode_t file_mode,  // AFC_FOPEN_RDONLY, AFC_FOPEN_WR, etc.
    uint64_t *handle
);

// Read from file
afc_error_t afc_file_read(
    afc_client_t client,
    uint64_t handle,
    char *data,
    uint32_t length,
    uint32_t *bytes_read
);

// Write to file
afc_error_t afc_file_write(
    afc_client_t client,
    uint64_t handle,
    const char *data,
    uint32_t length,
    uint32_t *bytes_written
);

// Close file
afc_error_t afc_file_close(
    afc_client_t client,
    uint64_t handle
);

// Lock file (flock semantics)
afc_error_t afc_file_lock(
    afc_client_t client,
    uint64_t handle,
    afc_lock_op_t operation  // AFC_LOCK_SH, AFC_LOCK_EX, AFC_LOCK_UN
);
```

**Sources:** [include/libimobiledevice/afc.h:202-233](), [src/afc.c:834-904](), [src/afc.c:1091-1188]()

#### Directory Operations

```c
// List directory contents
afc_error_t afc_read_directory(
    afc_client_t client,
    const char *path,
    char ***directory_information  // NULL-terminated string array
);

// Get file/directory information
afc_error_t afc_get_file_info(
    afc_client_t client,
    const char *path,
    char ***file_information  // Key-value pairs
);

// Create directory
afc_error_t afc_make_directory(
    afc_client_t client,
    const char *path
);

// Remove file or empty directory
afc_error_t afc_remove_path(
    afc_client_t client,
    const char *path
);

// Remove directory recursively (iOS 6+)
afc_error_t afc_remove_path_and_contents(
    afc_client_t client,
    const char *path
);

// Rename/move
afc_error_t afc_rename_path(
    afc_client_t client,
    const char *from,
    const char *to
);

// Free dictionary results
afc_error_t afc_dictionary_free(char **dictionary);
```

**Sources:** [include/libimobiledevice/afc.h:163-398](), [src/afc.c:512-554](), [src/afc.c:758-794]()

#### Device Information

```c
// Get AFC device info (free space, block size)
afc_error_t afc_get_device_info(
    afc_client_t client,
    char ***device_information
);

// Get specific device info key
afc_error_t afc_get_device_info_key(
    afc_client_t client,
    const char *key,    // "Model", "FSTotalBytes", "FSFreeBytes", "FSBlockSize"
    char **value
);
```

**Sources:** [include/libimobiledevice/afc.h:135-161](), [src/afc.c:556-625]()

### AFC File Modes

| Mode | Value | Description | POSIX Equivalent |
|------|-------|-------------|------------------|
| `AFC_FOPEN_RDONLY` | `0x1` | Read only | `O_RDONLY` |
| `AFC_FOPEN_RW` | `0x2` | Read/write, create if needed | `O_RDWR \| O_CREAT` |
| `AFC_FOPEN_WRONLY` | `0x3` | Write only, truncate | `O_WRONLY \| O_CREAT \| O_TRUNC` |
| `AFC_FOPEN_WR` | `0x4` | Read/write, truncate | `O_RDWR \| O_CREAT \| O_TRUNC` |
| `AFC_FOPEN_APPEND` | `0x5` | Append only | `O_WRONLY \| O_APPEND \| O_CREAT` |
| `AFC_FOPEN_RDAPPEND` | `0x6` | Read/append | `O_RDWR \| O_APPEND \| O_CREAT` |

**Sources:** [include/libimobiledevice/afc.h:72-79]()

## Common Patterns

### Complete Service Client Usage Pattern

This pattern applies to all service clients (AFC, MobileBackup2, InstallationProxy, etc.):

```mermaid
sequenceDiagram
    participant App
    participant Device as "idevice_t"
    participant Lockdown as "lockdownd_client_t"
    participant Service as "Service Client"
    
    App->>Device: idevice_new_with_options()
    App->>Lockdown: lockdownd_client_new_with_handshake()
    Note over Lockdown: Handles pairing, validation,<br/>and session setup
    
    App->>Lockdown: lockdownd_start_service("com.apple.xxx")
    Lockdown-->>App: lockdownd_service_descriptor_t
    
    App->>Service: xxx_client_new(device, descriptor)
    
    loop Service Operations
        App->>Service: xxx_operation()
    end
    
    App->>Service: xxx_client_free()
    App->>Lockdown: lockdownd_client_free()
    App->>Device: idevice_free()
```

**Sources:** [src/lockdown.c:699-790](), [src/lockdown.c:1244-1307](), [src/afc.c:121-138]()

### Error Handling Pattern

All libimobiledevice functions return error codes. Always check return values:

```c
idevice_t device = NULL;
lockdownd_client_t lockdown = NULL;
afc_client_t afc = NULL;
lockdownd_service_descriptor_t service = NULL;
idevice_error_t err;
lockdownd_error_t lerr;
afc_error_t aerr;

// Device connection
err = idevice_new_with_options(&device, udid, IDEVICE_LOOKUP_USBMUX);
if (err != IDEVICE_E_SUCCESS) {
    fprintf(stderr, "Error: %s\n", idevice_strerror(err));
    goto cleanup;
}

// Lockdown handshake
lerr = lockdownd_client_new_with_handshake(device, &lockdown, "my_app");
if (lerr != LOCKDOWN_E_SUCCESS) {
    fprintf(stderr, "Lockdown error: %d\n", lerr);
    goto cleanup;
}

// Start AFC service
lerr = lockdownd_start_service(lockdown, AFC_SERVICE_NAME, &service);
if (lerr != LOCKDOWN_E_SUCCESS) {
    goto cleanup;
}

// Create AFC client
aerr = afc_client_new(device, service, &afc);
if (aerr != AFC_E_SUCCESS) {
    goto cleanup;
}

// Use AFC client...

cleanup:
    if (afc) afc_client_free(afc);
    if (service) lockdownd_service_descriptor_free(service);
    if (lockdown) lockdownd_client_free(lockdown);
    if (device) idevice_free(device);
```

**Sources:** [include/libimobiledevice/libimobiledevice.h:52-61](), [include/libimobiledevice/lockdown.h:36-80](), [include/libimobiledevice/afc.h:38-69]()

### Thread Safety

All client types include internal locking for thread safety:

- **AFC Client**: Uses mutex locking via `afc_lock()` and `afc_unlock()` around all operations [src/afc.c:45-60]()
- **Other Clients**: Most service clients are not thread-safe and should not be used from multiple threads
- **idevice_t**: Device handles can be used from multiple threads, but each thread should create its own service clients

**Sources:** [src/afc.c:45-60]()

### SSL/TLS Support

Lockdown sessions automatically enable SSL when required:

```c
// SSL is enabled automatically during session start if device requires it
char *session_id = NULL;
int ssl_enabled = 0;
lockdownd_start_session(lockdown, host_id, &session_id, &ssl_enabled);

// For manual connection SSL:
idevice_connection_t connection;
idevice_connect(device, port, &connection);
if (ssl_required) {
    idevice_connection_enable_ssl(connection);
}
```

The library supports three SSL backends (selected at compile time):
- OpenSSL (default)
- GnuTLS
- mbedTLS

**Sources:** [src/idevice.c:1047-1292](), [src/lockdown.c:1158-1240]()

### Service Discovery

To find available service identifiers:

```c
// Get all device values
plist_t value = NULL;
lockdownd_get_value(lockdown, NULL, NULL, &value);

// Look for Services key
plist_t services = plist_dict_get_item(value, "Services");
// Services is a dictionary with service names as keys
```

Common service identifiers:
- `com.apple.afc` - File system access
- `com.apple.afc2` - Root file system access (jailbroken)
- `com.apple.mobilebackup2` - Backup/restore
- `com.apple.syslog_relay` - System log streaming
- `com.apple.crashreportcopymobile` - Crash reports
- `com.apple.mobile.installation_proxy` - App installation

**Sources:** [src/lockdown.c:1244-1307]()

## Error Code Reference

### idevice_error_t

| Error Code | Value | Description |
|------------|-------|-------------|
| `IDEVICE_E_SUCCESS` | 0 | Success |
| `IDEVICE_E_INVALID_ARG` | -1 | Invalid argument |
| `IDEVICE_E_UNKNOWN_ERROR` | -2 | Unknown error |
| `IDEVICE_E_NO_DEVICE` | -3 | No device found |
| `IDEVICE_E_NOT_ENOUGH_DATA` | -4 | Not enough data received |
| `IDEVICE_E_CONNREFUSED` | -5 | Connection refused |
| `IDEVICE_E_SSL_ERROR` | -6 | SSL error |
| `IDEVICE_E_TIMEOUT` | -7 | Timeout |

**Sources:** [include/libimobiledevice/libimobiledevice.h:52-61]()

### lockdownd_error_t

Key lockdown error codes:

| Error Code | Value | Description |
|------------|-------|-------------|
| `LOCKDOWN_E_SUCCESS` | 0 | Success |
| `LOCKDOWN_E_INVALID_ARG` | -1 | Invalid argument |
| `LOCKDOWN_E_INVALID_CONF` | -2 | Invalid configuration |
| `LOCKDOWN_E_PLIST_ERROR` | -3 | Plist error |
| `LOCKDOWN_E_PAIRING_FAILED` | -4 | Pairing failed |
| `LOCKDOWN_E_SSL_ERROR` | -5 | SSL error |
| `LOCKDOWN_E_PASSWORD_PROTECTED` | -17 | Device is password protected |
| `LOCKDOWN_E_USER_DENIED_PAIRING` | -18 | User denied pairing |
| `LOCKDOWN_E_PAIRING_DIALOG_RESPONSE_PENDING` | -19 | Waiting for user |
| `LOCKDOWN_E_MISSING_HOST_ID` | -20 | Host ID missing |
| `LOCKDOWN_E_INVALID_HOST_ID` | -21 | Invalid host ID |
| `LOCKDOWN_E_MISSING_SERVICE` | -26 | Service not found |
| `LOCKDOWN_E_INVALID_SERVICE` | -27 | Invalid service |

**Sources:** [include/libimobiledevice/lockdown.h:36-80](), [src/lockdown.c:61-93]()

### afc_error_t

Key AFC error codes:

| Error Code | Value | Description |
|------------|-------|-------------|
| `AFC_E_SUCCESS` | 0 | Success |
| `AFC_E_UNKNOWN_ERROR` | 1 | Unknown error |
| `AFC_E_OP_HEADER_INVALID` | 2 | Invalid packet header |
| `AFC_E_INVALID_ARG` | 7 | Invalid argument |
| `AFC_E_OBJECT_NOT_FOUND` | 8 | File/directory not found |
| `AFC_E_OBJECT_IS_DIR` | 9 | Object is a directory |
| `AFC_E_PERM_DENIED` | 10 | Permission denied |
| `AFC_E_OBJECT_EXISTS` | 16 | Object already exists |
| `AFC_E_OBJECT_BUSY` | 17 | Object is busy/locked |
| `AFC_E_NO_SPACE_LEFT` | 18 | No space left on device |
| `AFC_E_DIR_NOT_EMPTY` | 33 | Directory not empty |

**Sources:** [include/libimobiledevice/afc.h:38-69]()

## Helper Functions

### String Conversion

```c
// Get readable error string
const char* idevice_strerror(idevice_error_t err);
const char* afc_strerror(afc_error_t err);

// Get library version
const char* libimobiledevice_version();
```

**Sources:** [include/libimobiledevice/libimobiledevice.h:421-433](), [include/libimobiledevice/afc.h:401-407]()

### Debugging

```c
// Enable debug output
void idevice_set_debug_level(int level);  // 0 = off, 1 = on
```

Debug output includes:
- Function entry/exit
- Packet hex dumps
- Plist contents
- SSL handshake details

**Sources:** [include/libimobiledevice/libimobiledevice.h:120](), [common/debug.c:47-174]()

---

# Page: Documentation and Man Pages

# Documentation and Man Pages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/doxygen/custom.css](docs/doxygen/custom.css)
- [docs/doxygen/favicon.ico](docs/doxygen/favicon.ico)
- [docs/doxygen/footer.html](docs/doxygen/footer.html)
- [docs/doxygen/header.html](docs/doxygen/header.html)
- [docs/doxygen/layout.xml](docs/doxygen/layout.xml)
- [docs/doxygen/logo-vector-clean.svg](docs/doxygen/logo-vector-clean.svg)
- [docs/idevicename.1](docs/idevicename.1)
- [docs/idevicenotificationproxy.1](docs/idevicenotificationproxy.1)
- [docs/idevicesetlocation.1](docs/idevicesetlocation.1)
- [doxygen.cfg.in](doxygen.cfg.in)

</details>



This page details the documentation generation process for `libimobiledevice`, focusing on the Doxygen configuration for API documentation and the creation and installation of man pages. It explains how these documentation artifacts are produced and integrated into the project.

## Doxygen Configuration and Theme

The `libimobiledevice` project uses Doxygen to generate API documentation. The configuration for Doxygen is managed through the `doxygen.cfg.in` file [doxygen.cfg.in:1-2806](). This file defines various settings that control the output format, content, and appearance of the generated documentation.

### Project-Specific Settings

Key project-related settings in `doxygen.cfg.in` include:
*   `PROJECT_NAME`: Set to `@PACKAGE@`, which is replaced by the package name during configuration [doxygen.cfg.in:45]().
*   `PROJECT_NUMBER`: Set to `@VERSION@`, replaced by the project version [doxygen.cfg.in:51]().
*   `PROJECT_BRIEF`: A short description, "API Documentation" [doxygen.cfg.in:57]().
*   `PROJECT_LOGO`: Specifies the project logo, `docs/doxygen/logo-vector-clean.svg` [doxygen.cfg.in:64](). This SVG file [docs/doxygen/logo-vector-clean.svg:1-1] contains the vector graphic for the logo.
*   `OUTPUT_DIRECTORY`: The output directory for generated documentation is `docs` [doxygen.cfg.in:77]().
*   `OUTPUT_LANGUAGE`: Set to `English` [doxygen.cfg.in:122]().

### Custom HTML Layout and Styling

The Doxygen output is customized using several files located in the `docs/doxygen/` directory:
*   `header.html`: This file [docs/doxygen/header.html:1-64]() defines the header section of the generated HTML pages, including meta tags, title, and links to stylesheets and scripts. It incorporates the project name, number, and brief description.
*   `footer.html`: This file [docs/doxygen/footer.html:1-9]() defines the footer section, including copyright information and links to the project website and Doxygen.
*   `custom.css`: This stylesheet [docs/doxygen/custom.css:1-1723]() provides custom styling for the Doxygen output, overriding default Doxygen styles to match the project's branding. It defines fonts, heading styles, link colors, and code block appearances.
*   `layout.xml`: This XML file [docs/doxygen/layout.xml:1-226]() customizes the layout of various Doxygen pages, such as navigation tabs, class pages, namespace pages, and file pages. It controls the visibility and order of different sections within the documentation.
*   `favicon.ico`: The favicon for the documentation website [docs/doxygen/favicon.ico:1-2]().

### Doxygen Configuration Flow

The `doxygen.cfg.in` file uses placeholders like `@PACKAGE@` and `@VERSION@`. These are typically replaced by values from the Autotools build system during the `configure` stage, generating the final `doxygen.cfg` file.

#### Doxygen Configuration Generation
```mermaid
graph TD
    A[doxygen.cfg.in] --> B{Autotools Configure Script};
    B -- @PACKAGE@, @VERSION@ --> C[doxygen.cfg];
    C --> D[Doxygen Tool];
    D -- HTML, XML Output --> E[Generated API Documentation];
    E -- Styling --> F[docs/doxygen/custom.css];
    E -- Header --> G[docs/doxygen/header.html];
    E -- Footer --> H[docs/doxygen/footer.html];
    E -- Layout --> I[docs/doxygen/layout.xml];
    E -- Logo --> J[docs/doxygen/logo-vector-clean.svg];
    E -- Favicon --> K[docs/doxygen/favicon.ico];
```
Sources: [doxygen.cfg.in:1-2806](), [docs/doxygen/custom.css:1-1723](), [docs/doxygen/header.html:1-64](), [docs/doxygen/footer.html:1-9](), [docs/doxygen/layout.xml:1-226](), [docs/doxygen/logo-vector-clean.svg:1-1](), [docs/doxygen/favicon.ico:1-2]()

## Man Pages

`libimobiledevice` provides man pages for its command-line tools, offering detailed usage information directly from the terminal. These man pages are located in the `docs/` directory and follow the standard `groff` man page format.

### Structure of Man Pages

Each man page is a text file with a `.1` extension (e.g., `idevicenotificationproxy.1` [docs/idevicenotificationproxy.1:1-49](), `idevicesetlocation.1` [docs/idevicesetlocation.1:1-38](), `idevicename.1` [docs/idevicename.1:1-41]()). They typically include the following sections:
*   `.TH`: Title header, specifying the command name and section number [docs/idevicenotificationproxy.1:1]().
*   `.SH NAME`: The name of the command and a brief description [docs/idevicenotificationproxy.1:2-3]().
*   `.SH SYNOPSIS`: A concise summary of the command's syntax [docs/idevicenotificationproxy.1:4-6]().
*   `.SH DESCRIPTION`: A more detailed explanation of what the command does [docs/idevicenotificationproxy.1:9-11]().
*   `.SH OPTIONS`: A list of command-line options with their descriptions [docs/idevicenotificationproxy.1:13-30]().
*   `.SH COMMANDS`: For tools with subcommands, this section lists and describes them [docs/idevicenotificationproxy.1:32-38]().
*   `.SH AUTHORS`: Credits to the authors of the tool [docs/idevicenotificationproxy.1:40-44]().
*   `.SH ON THE WEB`: Links to the project's website and GitHub repository [docs/idevicenotificationproxy.1:46-49]().

### Example Man Page: `idevicenotificationproxy`

The `idevicenotificationproxy` man page [docs/idevicenotificationproxy.1:1-49]() describes a tool used to post or observe notifications on an iOS device. It outlines options like `-u` for UDID targeting, `-i` for insecure connections, and `-d` for debugging. It also details the `post` and `observe` commands for managing notifications.

### Example Man Page: `idevicesetlocation`

The `idevicesetlocation` man page [docs/idevicesetlocation.1:1-38]() explains how to simulate location on an iOS device. It specifies the syntax for setting a location with latitude and longitude, or resetting it. It also lists common options such as `-u` for UDID and `-n` for network devices.

### Example Man Page: `idevicename`

The `idevicename` man page [docs/idevicename.1:1-41]() describes a utility to display or set the device name. It shows how to retrieve the current name by calling the tool without arguments, or set a new name by providing it as an argument.

### Man Page Generation and Installation

Man pages are typically written manually in the `groff` format. During the build process, these files are installed into the appropriate system directories (e.g., `/usr/local/share/man/man1/`) so that they can be accessed using the `man` command. The Autotools build system handles the installation of these files.

#### Man Page Workflow
```mermaid
graph TD
    A[Man Page Source File (e.g., docs/idevicenotificationproxy.1)] --> B{Autotools Build System};
    B -- Installation Command --> C[System Man Page Directory (e.g., /usr/local/share/man/man1/)];
    C --> D[User Access via "man idevicenotificationproxy"];
```
Sources: [docs/idevicenotificationproxy.1:1-49](), [docs/idevicesetlocation.1:1-38](), [docs/idevicename.1:1-41]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/userpref.c](common/userpref.c)
- [common/userpref.h](common/userpref.h)
- [include/libimobiledevice/afc.h](include/libimobiledevice/afc.h)
- [include/libimobiledevice/libimobiledevice.h](include/libimobiledevice/libimobiledevice.h)
- [include/libimobiledevice/lockdown.h](include/libimobiledevice/lockdown.h)
- [src/afc.c](src/afc.c)
- [src/idevice.c](src/idevice.c)
- [src/idevice.h](src/idevice.h)
- [src/lockdown-cu.c](src/lockdown-cu.c)
- [src/lockdown.c](src/lockdown.c)
- [src/lockdown.h](src/lockdown.h)
- [tools/idevicebackup.c](tools/idevicebackup.c)
- [tools/idevicebackup2.c](tools/idevicebackup2.c)

</details>



This page defines key terms, jargon, abbreviations, and domain concepts specific to the `libimobiledevice` codebase. Understanding these terms is crucial for navigating the project's architecture, code, and documentation. Where applicable, code pointers are provided to illustrate their implementation or usage.

## UDID (Unique Device Identifier)

The UDID is a 40-character hexadecimal string that uniquely identifies an iOS device. It's a fundamental identifier used throughout `libimobiledevice` to target specific devices for communication and operations.

In the codebase, the UDID is often passed as a `char*` parameter to functions that interact with a specific device. For example, when subscribing to device events, the `idevice_event_t` structure contains the UDID of the device involved in the event [include/libimobiledevice/libimobiledevice.h:103](). Similarly, pairing records are stored and retrieved based on the device's UDID [common/userpref.h:67-68]().

Sources:
- [include/libimobiledevice/libimobiledevice.h:103]()
- [common/userpref.h:67-68]()

## lockdownd

`lockdownd` is a central service running on iOS devices that acts as a broker for all other services. It handles device pairing, authentication, session management, and service discovery. `libimobiledevice` communicates with `lockdownd` to establish secure connections and initiate other device services.

The `lockdownd` service is represented by the `lockdownd_client_t` type in `libimobiledevice` [include/libimobiledevice/lockdown.h:83](). The `lockdownd_client_new` function [include/libimobiledevice/lockdown.h:133-133]() creates a new client connection to this service. Error codes related to `lockdownd` operations are defined in `lockdownd_error_t` [include/libimobiledevice/lockdown.h:36-79](). The `lockdown_check_result` function [src/lockdown.c:159-181]() is used internally to parse responses from the `lockdownd` service.

```mermaid
graph TD
    A[Host Application] --> B{libimobiledevice API}
    B --> C[lockdownd_client_new()]
    C --> D[lockdownd_client_private]
    D -- "Establishes connection" --> E[iOS Device]
    E -- "Runs lockdownd service" --> F[lockdownd]
    F -- "Manages services" --> G[Other iOS Services (e.g., AFC, MobileBackup)]
    G -- "Returns service descriptor" --> D
    D -- "Uses service descriptor" --> B
```
**Diagram: `lockdownd` Interaction Flow**

Sources:
- [include/libimobiledevice/lockdown.h:36-79]()
- [include/libimobiledevice/lockdown.h:83]()
- [include/libimobiledevice/lockdown.h:133-133]()
- [src/lockdown.c:159-181]()

## AFC (Apple File Conduit)

AFC is a protocol used for accessing the file system on iOS devices. `libimobiledevice` provides an AFC client (`afc_client_t`) to perform operations like reading, writing, listing directories, and managing files on the device.

The AFC service is identified by the name `"com.apple.afc"` [include/libimobiledevice/afc.h:35](). The `afc_client_t` type [include/libimobiledevice/afc.h:95]() represents a client connection to this service. Functions like `afc_client_new` [include/libimobiledevice/afc.h:111]() and `afc_client_start_service` [include/libimobiledevice/afc.h:124]() are used to establish and manage AFC connections. The `afc_dispatch_packet` function [src/afc.c:175-212]() is a core internal function for sending AFC commands.

```mermaid
graph TD
    A[Host Application] --> B{libimobiledevice API}
    B --> C[afc_client_start_service()]
    C -- "Starts service via lockdownd" --> D[lockdownd]
    D -- "Returns service descriptor" --> C
    C --> E[afc_client_t]
    E -- "Sends AFC commands" --> F[iOS Device]
    F -- "Runs AFC service" --> G[AFC]
    G -- "File System Operations" --> H[Device File System]
```
**Diagram: AFC Service Interaction**

Sources:
- [include/libimobiledevice/afc.h:35]()
- [include/libimobiledevice/afc.h:95]()
- [include/libimobiledevice/afc.h:111]()
- [include/libimobiledevice/afc.h:124]()
- [src/afc.c:175-212]()

## Pair Record

A pair record is a collection of cryptographic keys and certificates exchanged between a host computer and an iOS device during the pairing process. This record allows the host to securely communicate with the device without requiring re-authentication for every connection. It typically includes the device's certificate, the host's certificate, a root certificate, a unique HostID, and a SystemBUID.

The `lockdownd_pair_record` structure [include/libimobiledevice/lockdown.h:85-91]() defines the components of a pair record. These records are managed by the `userpref` subsystem, with functions like `userpref_read_pair_record` [common/userpref.h:67]() and `userpref_save_pair_record` [common/userpref.h:68]() handling their persistence. The `pair_record_generate_keys_and_certs` function [common/userpref.h:71]() is responsible for generating the necessary cryptographic material.

Sources:
- [include/libimobiledevice/lockdown.h:85-91]()
- [common/userpref.h:67]()
- [common/userpref.h:68]()
- [common/userpref.h:71]()

## Escrow Bag

The escrow bag is a secure container used by iOS devices to store sensitive pairing information, particularly when a device is paired with a host. It's part of the secure pairing mechanism, ensuring that only authorized hosts can access the device's services. The `USERPREF_ESCROW_BAG_KEY` [common/userpref.h:44]() is a key used to identify the escrow bag within a pair record.

Sources:
- [common/userpref.h:44]()

## SystemBUID (System Build Unique Identifier)

The SystemBUID is a unique identifier for the host system. It's used in conjunction with the HostID as part of the pairing process to identify the host computer to the iOS device.

The `USERPREF_SYSTEM_BUID_KEY` [common/userpref.h:50]() defines the key for this identifier. The `userpref_read_system_buid` function [common/userpref.c:204-212]() is responsible for reading the SystemBUID from the host's configuration.

Sources:
- [common/userpref.h:50]()
- [common/userpref.c:204-212]()

## usbmuxd

`usbmuxd` (USB Multiplex Daemon) is a daemon running on the host computer that multiplexes connections to iOS devices over USB. It allows multiple applications to connect to different services on an iOS device simultaneously. `libimobiledevice` relies on `usbmuxd` for USB connectivity to devices.

The `idevice_events_subscribe` function [include/libimobiledevice/libimobiledevice.h:135]() uses `usbmuxd` to subscribe to device add/remove events. The `usbmux_event_cb` function [src/idevice.c:228-240]() is the callback that processes events received from `usbmuxd`.

Sources:
- [include/libimobiledevice/libimobiledevice.h:135]()
- [src/idevice.c:228-240]()

## DLMessage (DeviceLink Message)

While not explicitly defined as "DLMessage" in the provided snippets, the concept refers to the messages exchanged over the DeviceLink protocol, which is a low-level communication protocol used by Apple devices. In `libimobiledevice`, communication with services often involves sending and receiving property lists (plists) over a connection established via `lockdownd`. These plists encapsulate the commands and data for various services.

The `property_list_service` module handles the sending and receiving of these plist-based messages. For example, `lockdownd` operations involve sending requests and receiving responses as plists, which are then checked for errors using `lockdown_check_result` [src/lockdown.c:159-181]().

Sources:
- [src/lockdown.c:159-181]()

## ostrace

`ostrace` is a service on iOS devices that provides unified logging. It's a more modern logging system compared to `syslog_relay`. `libimobiledevice` can connect to this service to retrieve detailed system logs from the device.

This term is mentioned in the context of system monitoring tools, specifically `idevicesyslog`, which can select between `syslog_relay` and `ostrace` for log streaming.

Sources:
- No direct code citations for `ostrace` implementation were provided in the given snippets, but its mention in the context of `idevicesyslog` implies its role.

## OPACK (Open Packet)

OPACK is a custom binary serialization format used by some Apple services, particularly older ones. It's a compact way to represent data, often used for efficiency in low-level communication.

While not explicitly detailed in the provided snippets, the presence of `endianness.h` [src/afc.c:38]() and functions like `AFCPacket_to_LE` and `AFCPacket_from_LE` [src/afc.c:195-199]() in the AFC implementation suggests that AFC packets, which are a form of structured binary data, might be related to or inspired by such custom packet formats. These functions handle byte order conversions, which are critical for cross-platform binary communication.

Sources:
- [src/afc.c:38]()
- [src/afc.c:195-199]()

## TLV (Type-Length-Value)

TLV is a common encoding scheme for optional information elements in a protocol. Each data element is described by its type, length, and value. This allows for flexible and extensible protocols where new data elements can be added without breaking compatibility with older implementations.

Similar to OPACK, while not explicitly named "TLV" in the provided code, the structure of many low-level protocols on iOS devices, including AFC, often implicitly follows a TLV-like pattern for its data fields. The `AFCPacket` structure and its associated data handling in `src/afc.c` demonstrate a fixed header followed by variable-length data, which is a common characteristic of TLV-encoded messages.

Sources:
- No direct code citations for "TLV" were provided, but the concept is inherent in many binary protocol designs.

## SRP-6a (Secure Remote Password Protocol version 6a)

SRP-6a is a secure password-authenticated key exchange protocol. It allows a client and server to establish a shared secret key over an insecure channel without transmitting the password in plaintext, and it resists dictionary attacks. In `libimobiledevice`, SRP-6a is used for wireless pairing (Wi-Fi pairing) with iOS devices to establish a secure connection.

The `libimobiledevice` project bundles `libsrp6a-sha512` as a third-party dependency, indicating its use for cryptographic operations related to secure pairing.

Sources:
- Mentioned as a bundled 3rd_party code in the overall project description.

## Developer Disk Image

A developer disk image is a disk image (`.dmg`) file that contains developer tools and resources necessary for debugging and developing applications on an iOS device. When an iOS device is connected to Xcode, it mounts a developer disk image to enable advanced debugging features.

`libimobiledevice` provides the `ideviceimagemounter` tool to mount and unmount these developer disk images on a device. This functionality is crucial for developers who use `libimobiledevice` in their development workflows.

Sources:
- Mentioned in the context of `ideviceimagemounter` tool in the overall project description.