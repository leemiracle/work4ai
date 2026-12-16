<!-- source: DeepWiki mcp.deepwiki.com · repo libimobiledevice/libimobiledevice · page 1 Overview · fetched 2026-11-16 -->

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

