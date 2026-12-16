<!-- source: DeepWiki mcp.deepwiki.com · repo lsalzman/enet · page 5 Building and Installing ENet · fetched 2026-11-12 -->

# Building and Installing ENet

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Makefile.am
- README
- configure.ac
- docs/install.dox

</details>



This document provides comprehensive instructions for building and installing the ENet library on various operating systems. It covers the standard build process, platform-specific considerations, and integration methods. For details about the build system configuration options, see [Build System](#5.1). For guidance on integrating ENet into other projects, see [Integration with Other Projects](#5.2).

## Overview

ENet is designed to be easily built and integrated into most applications. The library uses the GNU Autotools build system on Unix-like platforms, while providing project files and pre-built libraries for Windows.

```mermaid
flowchart TD
    A["ENet Source Code"] --> B{Platform}
    B -->|Unix-like| C["./configure && make && make install"]
    B -->|Windows| D{Build Method}
    
    C --> E["libenet.so / libenet.a"]
    
    D -->|Pre-built| F["Use enet.lib/enet64.lib"]
    D -->|Custom Build| G["Build with MSVC Project"]
    
    G --> H["enet.lib"]
    
    E --> I["Installed Library"]
    F --> I
    H --> I
    
    I --> J["Application Integration"]
```

Sources: [README](), [docs/install.dox]()

## Prerequisites

Before building ENet, ensure you have the following tools installed:

| Platform | Required Tools |
|----------|----------------|
| Unix-like | C compiler (GCC/Clang), Autotools (if building from GitHub) |
| Windows | Microsoft Visual Studio |

If you're building from the GitHub repository rather than a release package, you'll need additional tools to generate the build system:

- autoconf
- automake
- libtool

Sources: [README:7-9](), [docs/install.dox:14-18]()

## Building on Unix-like Systems

### Standard Build Process

For official release packages, the build process is straightforward:

```bash
./configure
make
make install
```

This will compile the library and install it to the default location (typically `/usr/local/`).

Sources: [README:11-13](), [docs/install.dox:9-12]()

### Building from GitHub Source

If you obtained ENet from GitHub, you must first generate the build system:

```bash
autoreconf -vfi
./configure
make
make install
```

The `autoreconf` command generates the necessary build files including the `configure` script using the information in [configure.ac]().

Sources: [README:7-13](), [docs/install.dox:14-18]()

### Build Configuration

The configuration process is handled by `configure.ac`, which checks for necessary system functions and features:

```mermaid
flowchart TD
    A["configure.ac"] --> B["Check for network functions"]
    A --> C["Check for system types"]
    
    B --> D{Available?}
    C --> D
    
    D -->|Yes| E["Define appropriate macros"]
    D -->|No| F["Build without those features"]
    
    E --> G["Generate Makefile"]
    F --> G
    
    G --> H["Ready for build"]
```

The configuration process checks for functions such as:
- `getaddrinfo` and `getnameinfo` for address resolution
- `poll` for I/O multiplexing
- `fcntl` for socket control
- `inet_pton` and `inet_ntop` for IP address conversion

Sources: [configure.ac:10-17]()

### Special Cases: Solaris and BSD

When building on Solaris or BSD systems, you need to specify additional libraries:

```bash
LIBS="-lsocket -lnsl" ./configure
make
make install
```

This ensures that the socket libraries are properly linked into the final binary.

Sources: [docs/install.dox:21-25]()

## Building on Windows

### Using Pre-built Libraries

The simplest approach for Windows is to use the included pre-built static libraries:

- `enet.lib` - For 32-bit applications
- `enet64.lib` - For 64-bit applications

These libraries can be directly linked to your project without any additional build steps.

Sources: [docs/install.dox:29-31]()

### Building from Source

If you prefer to build the library yourself, ENet provides a Visual Studio project file:

1. Open the `enet.dsp` project file in Visual Studio
   - For newer versions of MSVC, allow conversion of the project file
2. Build the project to generate `enet.lib` in either the `Debug/` or `Release/` directory
3. Copy the generated `enet.lib` and the header files from the `include/` directory to your project

Remember to link your project against the Windows Socket libraries:
- `ws2_32.lib` - Windows Socket 2.0 API
- `winmm.lib` - Windows Multimedia API

Sources: [docs/install.dox:32-53]()

### Building as a DLL

To build ENet as a Dynamic Link Library (DLL):

1. Define the `ENET_DLL` preprocessor macro in the project settings
   - Alternatively, add the definition at the top of `enet.h`
2. Build the project as usual

```mermaid
graph TD
    A["ENet Source"] --> B{Build Type}
    B -->|Static Library| C["Standard Build"]
    B -->|DLL| D["Define ENET_DLL"]
    D --> E["Build Project"]
    C --> F["enet.lib"]
    E --> G["enet.dll + enet.lib"]
```

Sources: [docs/install.dox:55-61]()

## Library Structure

The ENet library consists of several source files that are compiled into a single library:

| Component Files | Description |
|-----------------|-------------|
| callbacks.c | Callback mechanisms for memory allocation and packet handling |
| compress.c | Packet compression implementation |
| host.c | Host management functions |
| list.c | Doubly-linked list implementation |
| packet.c | Packet management functions |
| peer.c | Peer connection management |
| protocol.c | Core protocol implementation |
| unix.c | Unix-specific implementation |
| win32.c | Windows-specific implementation |

The build process compiles these files and bundles them into the library according to the `libenet_la_SOURCES` definition in the Makefile.

```mermaid
graph TD
    A["Source Files"] --> B["Build Process"]
    B --> C["Library Output"]
    
    subgraph "Source Files"
        S1["callbacks.c"]
        S2["compress.c"]
        S3["host.c"]
        S4["list.c"]
        S5["packet.c"]
        S6["peer.c"]
        S7["protocol.c"]
        S8["unix.c/win32.c"]
    end
    
    subgraph "Library Output"
        L1["libenet.so (Shared)"]
        L2["libenet.a (Static)"]
        L3["enet.lib (Windows)"]
    end
```

Sources: [Makefile.am:16-17]()

## Installation Output

After installation, the following files are placed in your system:

| Component | Destination | Description |
|-----------|-------------|-------------|
| Library files | $(libdir) | The compiled library files (libenet.so, libenet.a) |
| Header files | $(includedir)/enet | Public API header files |
| pkg-config file | $(libdir)/pkgconfig | libenet.pc for pkg-config integration |

The installed header files include:
- callbacks.h
- enet.h
- list.h
- protocol.h
- time.h
- types.h
- unix.h
- utility.h
- win32.h

Sources: [Makefile.am:1-14]()

## Verifying Installation

To verify that ENet has been properly installed:

1. For Unix systems, check that the library files exist:
   ```bash
   ls -l /usr/local/lib/libenet.*
   ls -l /usr/local/include/enet/
   ```

2. For Windows, ensure the static library and headers are in your project's library and include paths.

3. Try compiling a simple test program that includes the ENet headers:
   ```c
   #include <enet/enet.h>
   
   int main() {
       if (enet_initialize() != 0) {
           return 1;
       }
       enet_deinitialize();
       return 0;
   }
   ```

If the program compiles and runs successfully, ENet is properly installed and configured.

Sources: [docs/install.dox]()

## Common Issues and Troubleshooting

### Unix/Linux Build Issues

- **Missing Autotools**: If you get "command not found" for `autoconf` or `automake`, install these packages through your system's package manager.
- **Missing Libraries**: On some systems, you may need to install development packages for required libraries.
- **Permission Denied**: If `make install` fails with permission errors, use `sudo make install` or adjust your installation prefix with `./configure --prefix=/path/to/install`.

### Windows Build Issues

- **Linking Errors**: Ensure you've added `ws2_32.lib` and `winmm.lib` to your project's linker input.
- **Include Path**: Make sure the ENet include directory is in your project's include path.
- **MSVC Version Compatibility**: If using a newer version of Visual Studio with the provided project file, you may need to upgrade the project file format.

Sources: [docs/install.dox:32-39](), [docs/install.dox:21-25]()

This page provides a comprehensive guide to building and installing ENet across different platforms. For more specific information about configuring the build system or integrating ENet with your projects, refer to the [Build System](#5.1) and [Integration with Other Projects](#5.2) pages respectively.

---

