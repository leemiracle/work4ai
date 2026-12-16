<!-- source: DeepWiki mcp.deepwiki.com · repo horsicq/XAPKDetector · page 7 Infrastructure and Deployment · fetched 2026-11-16 -->

# Infrastructure and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build.pri](build.pri)
- [build_msvc_win32.bat](build_msvc_win32.bat)
- [build_msvc_win64.bat](build_msvc_win64.bat)
- [build_msvc_winxp.bat](build_msvc_winxp.bat)
- [xapkdetector_source.pro](xapkdetector_source.pro)

</details>



This section provides a high-level overview of the XAPKDetector build systems, packaging workflows, and update mechanisms. The project is designed to be cross-platform, supporting Windows (including legacy versions), Linux, and macOS through a dual-build system architecture and automated packaging scripts.

## Build Systems

XAPKDetector utilizes a dual-build system approach to ensure compatibility across various development environments and platforms. The primary build system for development and official releases is **qmake**, while **CMake** is provided for modern integration and cross-platform flexibility.

The build process is hierarchical, starting with the compilation of library submodules before building the GUI and console frontends [xapkdetector_source.pro:1-5](). Global build parameters, such as compiler flags for security and platform-specific compatibility, are centralized in a shared configuration file [build.pri:1-42]().

### Core Components
*   **Hierarchical Subdirs**: The top-level project file orchestrates the build order: `build_libs` -> `gui_source` -> `console_source` [xapkdetector_source.pro:3-5]().
*   **Unified Output**: Binaries are directed to a central `build` directory, separated by `debug` or `release` configurations [build.pri:3-7]().
*   **Compiler Hardening**: Includes flags for format security and error handling across GCC, Clang, and MSVC [build.pri:17-42]().

For detailed configuration of submodules and compiler flags, see [Build System (qmake and CMake)](#7.1).

**Sources:** [xapkdetector_source.pro:1-13](), [build.pri:1-66]()

---

## Platform Packaging and Distribution

XAPKDetector is distributed in several formats, including portable archives, installers, and platform-specific packages. The project maintains automated build scripts for Windows and utilizes standard metadata for Linux deployments.

### Windows Distribution
The Windows build process is automated via batch scripts that target specific architectures and runtime requirements. Notably, the project maintains support for **Windows XP** by using specific MSVC 2013 toolsets and linker flags [build.pri:45-56]().

| Target | Toolchain | Package Type | Script |
| :--- | :--- | :--- | :--- |
| **Win64** | MSVC 2019 / Qt 5.15.2 | Portable/Installer | [build_msvc_win64.bat:1-12]() |
| **Win32** | MSVC 2019 / Qt 5.15.2 | Portable/Installer | [build_msvc_win32.bat:1-12]() |
| **WinXP** | MSVC 2013 / Qt 5.6.3 | Portable | [build_msvc_winxp.bat:1-11]() |

### Linux and macOS
*   **Linux**: Support includes Debian packaging (via `DEBIAN/control`), AppImage for portability, and Docker for containerized analysis.
*   **macOS**: Distributed as a PKG bundle.
*   **Installation**: A standard `install.sh` script handles Unix-like prefix installations [xapkdetector_source.pro:12]().

For details on installer scripts and package metadata, see [Platform Packaging and Distribution](#7.2).

**Sources:** [build_msvc_win64.bat:1-12](), [build_msvc_win32.bat:1-12](), [build_msvc_winxp.bat:1-11](), [build.pri:44-58]()

---

## Update Mechanism and Online Tools

To ensure detection signatures and engine capabilities remain current, XAPKDetector incorporates an automated update framework. This system connects the local client to remote repositories for version checking and data synchronization.

*   **XUpdate**: The core client-side component responsible for downloading and applying updates.
*   **XGithub**: Integrates with the GitHub API to monitor for new releases and fetch version information from `release_version.txt` [build_msvc_win64.bat:10]().
*   **XOnlineTools**: Provides utility functions for looking up file information or signatures against online databases.

For details on the update protocol and online integrations, see [Update Mechanism and Online Tools](#7.3).

---

## Infrastructure Overview

The following diagram illustrates the relationship between the source configuration, the build systems, and the resulting deployment artifacts.

### Build and Deployment Pipeline
```mermaid
graph TD
    subgraph "Source Configuration"
        A["xapkdetector_source.pro"] -- "SUBDIRS" --> B["build_libs"]
        A -- "SUBDIRS" --> C["gui_source"]
        A -- "SUBDIRS" --> D["console_source"]
        E["build.pri"] -. "Inclusion" .-> A
    end

    subgraph "Build Systems"
        F["qmake"]
        G["CMake"]
    end

    subgraph "Deployment Artifacts"
        H["Windows Installer (Inno Setup)"]
        I["Portable Zip (7-Zip)"]
        J["Linux Debian Package"]
        K["AppImage / Docker"]
    end

    A --> F
    F --> H
    F --> I
    F --> J
    F --> K
    G --> K
```
**Sources:** [xapkdetector_source.pro:1-5](), [build_msvc_win64.bat:1-4](), [build.pri:1-7]()

### Code-to-Infrastructure Mapping
This diagram maps build-time variables and scripts to the physical file entities they manage.

```mermaid
graph LR
    subgraph "Code Entity Space"
        L1["DESTDIR"]
        L2["QMAKE_LFLAGS"]
        L3["X_RELEASE_VERSION"]
        L4["target.path"]
    end

    subgraph "System/Infrastructure"
        S1["build/release/"]
        S2["/SUBSYSTEM:WINDOWS,5.01"]
        S3["release_version.txt"]
        S4["install.sh"]
    end

    L1 -- "defines output" --> S1
    L2 -- "sets XP compatibility" --> S2
    L3 -- "reads version from" --> S3
    L4 -- "invokes" --> S4
```
**Sources:** [build.pri:6](), [build.pri:49](), [build_msvc_win64.bat:10](), [xapkdetector_source.pro:12]()

---

