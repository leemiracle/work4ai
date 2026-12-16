# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [README.md](README.md)
- [cmake/make_uninstall.cmake](cmake/make_uninstall.cmake)

</details>



This document provides an introduction to the linux-can/can-utils repository, a comprehensive collection of userspace utilities for interacting with the Linux Controller Area Network (CAN) subsystem, known as SocketCAN. These utilities enable monitoring, testing, configuring, and interfacing with CAN networks directly from Linux systems.

Sources: [README.md:5-8]()

## Purpose and Scope

The can-utils repository provides command-line tools that serve as the interface between users and the Linux kernel's SocketCAN subsystem. These utilities allow users to:

- Monitor and analyze CAN bus traffic
- Record and replay CAN messages
- Test and diagnose CAN networks
- Configure CAN interfaces
- Work with higher-level protocols built on CAN (ISO-TP, J1939)
- Bridge CAN networks with IP networks
- Convert between different CAN log formats

For build system details, see [Build System](#1.1).  
For installation instructions, see [Installation](#1.2).

Sources: [README.md:7-9](), [README.md:10-62]()

## Architecture Overview

### SocketCAN Subsystem Architecture

The following diagram illustrates the high-level architecture of the SocketCAN system and how can-utils interact with it:

```mermaid
flowchart TD
    subgraph "Physical Layer"
        canbus["CAN Bus Hardware"]
    end

    subgraph "Kernel Space"
        socketcan["SocketCAN Kernel Subsystem"]
        subgraph "Socket Interfaces"
            rawsock["CAN_RAW<br>(Raw CAN frames)"]
            bcmsock["CAN_BCM<br>(Broadcast Manager)"]
            isotpsock["CAN_ISOTP<br>(ISO-TP Protocol)"]
            j1939sock["CAN_J1939<br>(J1939 Protocol)"]
        end
        drivers["CAN Interface Drivers<br>(vcan, slcan, can_raw, etc)"]
    end

    subgraph "User Space (can-utils)"
        direction LR
        subgraph "Basic Utilities"
            candump["candump"]
            cansend["cansend"]
            cangen["cangen"]
            canplayer["canplayer"]
        end

        subgraph "Protocol-Specific Utilities"
            isotptools["ISO-TP Tools<br>(isotpsend, isotprecv, etc)"]
            j1939tools["J1939 Tools<br>(j1939cat, j1939spy, etc)"]
        end

        subgraph "Analysis Tools"
            canbusload["canbusload"]
            cansniffer["cansniffer"]
        end

        subgraph "Configuration Tools"
            slcan["SLCAN Tools<br>(slcan_attach, slcand)"]
            cangw["cangw"]
        end

        subgraph "Libraries"
            lib["lib.c/lib.h<br>Common Functionality"]
            libj1939["libj1939.c/libj1939.h<br>J1939 Protocol Support"]
        end
    end

    canbus <--> drivers
    drivers <--> socketcan
    socketcan <--> rawsock & bcmsock & isotpsock & j1939sock
    
    rawsock <--> Basic Utilities
    rawsock <--> Analysis Tools
    isotpsock <--> isotptools
    j1939sock <--> j1939tools
    bcmsock <--> canplayer
    
    Basic Utilities & Protocol-Specific Utilities & Analysis Tools --> lib
    j1939tools --> libj1939
    libj1939 --> lib
```

Sources: [Makefile:64-132](), [README.md:10-49]()

### Data Flow in CAN Utilities

The following diagram shows how data flows between the utilities and the CAN subsystem:

```mermaid
flowchart LR
    subgraph "Physical CAN Network"
        canbus["CAN Bus"]
    end
    
    subgraph "Linux Kernel"
        socketcan["SocketCAN Subsystem"]
    end
    
    subgraph "can-utils Tools"
        subgraph "Input Tools"
            cansend["cansend<br>Send single frame"]
            cangen["cangen<br>Generate frames"]
            canplayer["canplayer<br>Replay log files"]
        end
        
        subgraph "Monitoring Tools"
            candump["candump<br>Monitor and log"]
            cansniffer["cansniffer<br>Visualize changes"]
            canbusload["canbusload<br>Measure bus load"]
        end
        
        subgraph "Processing"
            logs["CAN Log Files<br>(.log format)"]
            converters["Format Converters<br>log2asc, asc2log"]
        end
    end
    
    canbus <--> socketcan
    socketcan <--> Input Tools
    socketcan <--> Monitoring Tools
    candump --> logs
    logs --> canplayer
    logs <--> converters
```

Sources: [README.md:10-17](), [README.md:54-57]()

## Utility Categories

The can-utils repository includes over 30 utilities organized into several functional categories:

### Basic CAN Tools

These tools form the core of can-utils, allowing users to interact directly with the CAN bus:

| Utility | Description | Source File |
|---------|-------------|-------------|
| `candump` | Display, filter and log CAN data to files | [candump.c]() |
| `cansend` | Send a single CAN frame | [cansend.c]() |
| `cangen` | Generate random or specified CAN traffic | [cangen.c]() |
| `canplayer` | Replay CAN logfiles | [canplayer.c]() |
| `cansequence` | Send and check sequence of frames with incrementing payload | [cansequence.c]() |
| `cansniffer` | Display CAN data content differences | [cansniffer.c]() |

Sources: [README.md:10-17](), [Makefile:112-126]()

### Protocol-Specific Utilities

These tools support higher-level protocols built on top of CAN:

#### ISO-TP Tools

| Utility | Description |
|---------|-------------|
| `isotpsend` | Send an ISO-TP PDU (ISO 15765-2) |
| `isotprecv` | Receive ISO-TP PDUs |
| `isotpsniffer` | Monitor ISO-TP PDUs |
| `isotpdump` | Monitor and interpret CAN messages |
| `isotpserver` | TCP/IP to ISO-TP bridge server |
| `isotptun` | Create IP tunnel over ISO-TP |
| `isotpperf` | ISO-TP protocol performance visualization |

#### J1939 Tools

| Utility | Description |
|---------|-------------|
| `j1939acd` | Address claim daemon |
| `j1939cat` | Transfer files over J1939 |
| `j1939spy` | Monitor J1939 messages |
| `j1939sr` | Send/receive from stdin/stdout |
| `testj1939` | Test packet transmission |

Sources: [README.md:34-48](), [Makefile:80-98]()

### Analysis and Testing Tools

| Utility | Description |
|---------|-------------|
| `canbusload` | Calculate and display CAN bus load |
| `can-calc-bit-timing` | Calculate CAN bit timing parameters |
| `canfdtest` | Full-duplex test program |
| `canerrsim` | CAN error message simulator |

Sources: [README.md:28-33](), [Makefile:113-118]()

### Interface Configuration Tools

| Utility | Description |
|---------|-------------|
| `slcan_attach` | Configure serial line CAN interface |
| `slcand` | Daemon for serial line CAN configuration |
| `slcanpty` | Create PTY for slcan ASCII protocol |
| `cangw` | Configure CAN gateway via netlink |

Sources: [README.md:25-27](), [README.md:58-62](), [Makefile:64-65](), [Makefile:100-103]()

### Log File Converters

| Utility | Description |
|---------|-------------|
| `asc2log` | Convert ASC logfile to compact format |
| `log2asc` | Convert compact logfile to ASC format |
| `log2long` | Convert compact format to readable format |

Sources: [README.md:54-57](), [Makefile:112-124]()

### Network Integration Tools

| Utility | Description |
|---------|-------------|
| `canlogserver` | Server for logging CAN frames |
| `bcmserver` | Interactive BCM configuration |

Sources: [README.md:19-23](), [Makefile:130-132]()

## Socket Interfaces

SocketCAN implements several different socket interfaces, each serving a specific purpose:

```mermaid
flowchart TD
    subgraph "SocketCAN Socket Types"
        direction LR
        
        raw["CAN_RAW<br>PF_CAN, SOCK_RAW"]
        bcm["CAN_BCM<br>PF_CAN, SOCK_DGRAM"]
        isotp["CAN_ISOTP<br>PF_CAN, SOCK_DGRAM"]
        j1939["CAN_J1939<br>PF_CAN, SOCK_DGRAM"]
    end
    
    subgraph "Frame Types"
        classic["Classical CAN<br>8 bytes max"]
        fd["CAN FD<br>64 bytes max"]
        xl["CAN XL<br>2048 bytes max"]
    end
    
    subgraph "can-utils Applications"
        rawapps["candump, cansend,<br>cangen, cansniffer"]
        bcmapps["canplayer, bcmserver"]
        isotpapps["isotpsend, isotprecv,<br>isotpsniffer, isotptun"]
        j1939apps["j1939cat, j1939spy,<br>j1939sr, j1939acd"]
    end
    
    classic --> raw
    fd --> raw
    xl --> raw
    
    raw --> bcm
    raw --> isotp
    
    raw --> rawapps
    bcm --> bcmapps
    isotp --> isotpapps
    j1939 --> j1939apps
```

Sources: [Makefile:52-62]()

### Socket Interface Descriptions

| Socket Type | Description |
|-------------|-------------|
| `CAN_RAW` | Basic CAN frame transmission and reception |
| `CAN_BCM` | Broadcast Manager for cyclic and event-driven frame transmission |
| `CAN_ISOTP` | ISO 15765-2 Transport Protocol support |
| `CAN_J1939` | SAE J1939 protocol support |

Sources: [Makefile:52-62]()

## Core Libraries

The utilities in can-utils share common functionality through reusable libraries:

| Library | Purpose | Source |
|---------|---------|--------|
| `lib.c`/`lib.h` | Basic CAN functions and frame parsing/formatting | [lib.h](), [lib.c]() |
| `libj1939.c`/`libj1939.h` | J1939 protocol support | [libj1939.h](), [libj1939.c]() |
| `canframelen.c`/`canframelen.h` | CAN frame length calculation | [canframelen.h](), [canframelen.c]() |

The dependencies between utilities and libraries are defined in the Makefile:

```mermaid
flowchart TD
    subgraph "Common Libraries"
        lib["lib.c/lib.h"]
        libj1939["libj1939.c/libj1939.h"]
        canframelen["canframelen.c/canframelen.h"]
    end
    
    subgraph "CAN Utilities"
        candump["candump"]
        cansend["cansend"]
        cangen["cangen"]
        canplayer["canplayer"]
        j1939tools["J1939 Tools"]
        canbusload["canbusload"]
    end
    
    lib --> candump & cansend & cangen & canplayer
    libj1939 --> j1939tools
    libj1939 --> lib
    canframelen --> canbusload
```

Sources: [Makefile:147-184]()

## Build System

The project supports two build systems:

1. Traditional Makefile-based build
2. CMake-based build (for cross-platform support)

For detailed information about the build system configuration and options, see [Build System](#1.1).

For installation instructions, see [Installation](#1.2).

Sources: [Makefile:1-40](), [README.md:63-73]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [Makefile](Makefile)
- [canerrsim.c](canerrsim.c)
- [j1939_vehicle_position/j1939_vehicle_position_cmn.h](j1939_vehicle_position/j1939_vehicle_position_cmn.h)
- [j1939_vehicle_position/j1939_vehicle_position_srv.c](j1939_vehicle_position/j1939_vehicle_position_srv.c)

</details>



This document explains the build system used by the CAN utilities project. The project supports both traditional Make-based and CMake-based build systems, allowing flexibility for different environments and developer preferences.

## Overview

The can-utils repository utilizes a dual build system approach, supporting both:

1. Traditional GNU Make through a `Makefile`
2. Modern CMake through `CMakeLists.txt`

Both build systems compile the same set of utilities and libraries, with similar configuration options and dependency handling. The primary difference is in the workflow and integration with other development tools.

```mermaid
graph TD
    subgraph "Build Systems"
        make["GNU Make
        (Makefile)"]
        cmake["CMake
        (CMakeLists.txt)"]
    end
    
    subgraph "Dependencies"
        libgps["libgps (optional)"]
        fork["fork() function"]
    end

    subgraph "Libraries"
        lib["lib.c/lib.o
        CAN Frame Utilities"]
        libj1939["libj1939.c/libj1939.o
        J1939 Support"]
        canframelen["canframelen.c/canframelen.o
        Frame Length Utilities"]
    end

    subgraph "Program Groups"
        core["Core CAN Utilities
        (candump, cansend, etc.)"]
        isotp["ISO-TP Utilities
        (isotpdump, isotpsend, etc.)"]
        j1939["J1939 Utilities
        (j1939acd, j1939cat, etc.)"]
        servers["Server Utilities
        (canlogserver, bcmserver, etc.)"]
        isobusfs["ISOBUS File System Utilities
        (isobusfs-srv, isobusfs-cli)"]
    end

    make --> lib
    make --> libj1939
    make --> canframelen
    cmake --> lib
    cmake --> libj1939
    cmake --> canframelen

    lib --> core
    lib --> isotp
    lib --> j1939
    lib --> servers
    lib --> isobusfs
    libj1939 --> j1939
    libj1939 --> isobusfs

    libgps -.-> j1939
    fork -.-> servers
```

Sources: [Makefile:104-132](), [CMakeLists.txt:51-109]()

## Build Requirements

### Common Requirements

- C compiler (GCC or compatible)
- Development tools (make or cmake)
- Linux kernel headers (for CAN definitions)

### Optional Dependencies

- **libgps**: Required for GPS-related functionality (j1939-vehicle-position-srv)
- **fork() function**: Required for server utilities (canlogserver, bcmserver, isotpserver)

## Build Process Flow

```mermaid
flowchart TD
    subgraph "Make Build Flow"
        m1["make all"]
        m2["Compile Libraries
        (lib.o, libj1939.o, etc.)"]
        m3["Compile Programs"]
        m4["make install"]
        m1 --> m2 --> m3 --> m4
    end

    subgraph "CMake Build Flow"
        c1["cmake ."]
        c2["cmake --build ."]
        c3["cmake --install ."]
        c1 --> c2 --> c3
    end

    subgraph "Compilation Steps"
        s1["Check Dependencies
        (fork, libgps)"]
        s2["Set Compile Flags"]
        s3["Build Libraries"]
        s4["Build Programs"]
        s5["Install Binaries"]
        s1 --> s2 --> s3 --> s4 --> s5
    end
    
    m1 -.-> s1
    c1 -.-> s1
```

Sources: [Makefile:134-145](), [CMakeLists.txt:234-249]()

## Using the Make Build System

The Make-based build uses a traditional `Makefile` to control compilation and installation.

### Basic Usage

```
# Build all utilities
make

# Install to system (default: /usr/local/bin)
sudo make install

# Clean build artifacts
make clean

# Complete clean (including generated binaries)
make distclean
```

### Customization Options

The Makefile supports several environment variables to customize the build:

| Variable | Description | Default |
|----------|-------------|---------|
| `DESTDIR` | Installation destination root | Empty (/) |
| `PREFIX` | Installation prefix | `/usr/local` |
| `CFLAGS` | C compiler flags | `-O2 -Wall -Wno-parentheses -Wsign-compare` |

Example:
```
make PREFIX=/usr
sudo make PREFIX=/usr install
```

Sources: [Makefile:41-46](), [Makefile:140-142]()

## Using the CMake Build System

The CMake-based build uses modern CMake conventions for configuration, building, and installation.

### Basic Usage

```
# Configure build
mkdir build && cd build
cmake ..

# Build all utilities
cmake --build .

# Install to system
sudo cmake --install .
```

### Customization Options

CMake supports several options to customize the build:

| Option | Description | Default |
|--------|-------------|---------|
| `CMAKE_BUILD_TYPE` | Build type (Release, Debug, etc.) | `Release` |
| `ENABLE_WERROR` | Treat warnings as errors | `OFF` |
| `ENABLE_GPS` | Enable GPS support | `OFF` |
| `BUILD_SHARED_LIBS` | Build shared libraries | `ON` |
| `CMAKE_INSTALL_PREFIX` | Installation prefix | `/usr/local` |

Example:
```
cmake -DCMAKE_BUILD_TYPE=Debug -DENABLE_GPS=ON ..
```

Sources: [CMakeLists.txt:11-22](), [CMakeLists.txt:251-255]()

## Feature Dependency Graph

The build system conditionally includes features based on available dependencies:

```mermaid
flowchart LR
    subgraph "System Capabilities"
        fork["fork() function"]
        gps["libgps library"]
    end

    subgraph "Conditional Features"
        server["Server Utilities
        - canlogserver
        - bcmserver
        - isotpserver"]
        
        vehicle_pos["Vehicle Position
        - j1939-vehicle-position-srv"]
    end

    fork -->|"required for"| server
    gps -->|"required for"| vehicle_pos
```

Sources: [Makefile:88-91](), [Makefile:127-132](), [CMakeLists.txt:64-66](), [CMakeLists.txt:106-109](), [CMakeLists.txt:210-226]()

## Program Organization

The build system organizes the utilities into logical groups:

| Group | Description | Example Programs |
|-------|-------------|------------------|
| Core CAN | Basic CAN utilities | candump, cansend, cangen |
| ISO-TP | ISO 15765-2 protocol utilities | isotpsend, isotprecv, isotpsniffer |
| J1939 | J1939 protocol utilities | j1939acd, j1939cat, j1939spy |
| SLCAN | Serial Line CAN utilities | slcan_attach, slcand |
| Servers | Socket server utilities | canlogserver, bcmserver |
| ISOBUS FS | ISOBUS filesystem utilities | isobusfs-srv, isobusfs-cli |
| J1939 Timedate | J1939 time/date services | j1939-timedate-srv, j1939-timedate-cli |
| Specialized | Specialized utilities | can-calc-bit-timing, mcp251xfd-dump |

Sources: [Makefile:64-126](), [CMakeLists.txt:51-109]()

## Library Dependencies

The build system compiles and links several core libraries that support the utilities:

```mermaid
graph TD
    subgraph "Libraries"
        can["lib.c/lib.o
        Common CAN Utilities"]
        j1939["libj1939.c/libj1939.o
        J1939 Protocol Support"]
        frame["canframelen.c/canframelen.o
        Frame Length Calculation"]
        isobusfs["isobusfs Library
        (Multiple Source Files)"]
    end

    subgraph "Program Dependencies"
        cancore["Core CAN Programs
        (candump, cansend, etc.)"]
        j1939prog["J1939 Programs
        (j1939acd, j1939cat, etc.)"]
        isotp["ISO-TP Programs
        (isotpsend, isotprecv, etc.)"]
        busload["canbusload"]
        fsutils["ISOBUS Filesystem Utilities"]
    end
    
    can -->|"linked to"| cancore
    can -->|"linked to"| j1939prog
    can -->|"linked to"| isotp
    can -->|"linked to"| fsutils
    
    j1939 -->|"linked to"| j1939prog
    j1939 -->|"linked to"| fsutils
    
    frame -->|"linked to"| busload
    
    isobusfs -->|"linked to"| fsutils
```

Sources: [Makefile:147-184](), [CMakeLists.txt:125-133](), [CMakeLists.txt:148-178](), [CMakeLists.txt:230-246]()

## Common Build Flags and Definitions

Both build systems set similar compiler flags and preprocessor definitions to ensure proper interaction with the Linux CAN subsystem.

Key preprocessor definitions:

| Definition | Value | Purpose |
|------------|-------|---------|
| `AF_CAN` | `PF_CAN` | CAN address family definition |
| `PF_CAN` | `29` | CAN protocol family number |
| `SO_RXQ_OVFL` | `40` | Socket option for RX queue overflow |
| `CLOCK_TAI` | `11` | Clock identifier for TAI time |
| `SO_TXTIME` | `61` | Socket option for TX time |

These definitions ensure compatibility with the SocketCAN kernel API.

Sources: [Makefile:51-62](), [CMakeLists.txt:35-44]()

## Build System Differences

While both build systems produce the same binaries, there are some key differences in their implementation:

| Feature | Make | CMake |
|---------|------|-------|
| Dependency Checking | Simple shell script | Built-in functions |
| Library Building | Static only | Configurable (static/shared) |
| Uninstall Support | Not included | Provided via custom target |
| Cross-compilation | Basic support | Enhanced support |
| Build Customization | Environment variables | CMake cache variables |

Sources: [Makefile:48](), [CMakeLists.txt:22](), [CMakeLists.txt:257-259]()

## Conclusion

The can-utils project provides two equivalent build systems that can be used based on developer preference or environment requirements. Both systems support the same set of utilities and have similar dependency checks and conditional compilation features.

For general usage, either build system will produce the same result. The Make-based system follows a traditional approach familiar to Unix/Linux developers, while the CMake-based system offers improved integration with modern development environments and cross-compilation workflows.

For information about installation steps and procedures, see [Installation](#1.2).

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [Makefile](Makefile)
- [README.md](README.md)
- [canerrsim.c](canerrsim.c)
- [cmake/make_uninstall.cmake](cmake/make_uninstall.cmake)
- [j1939_vehicle_position/j1939_vehicle_position_cmn.h](j1939_vehicle_position/j1939_vehicle_position_cmn.h)
- [j1939_vehicle_position/j1939_vehicle_position_srv.c](j1939_vehicle_position/j1939_vehicle_position_srv.c)

</details>



This page provides detailed instructions for installing the SocketCAN utilities (can-utils) on Linux systems. These userspace utilities allow you to interact with CAN bus interfaces on your system. For information about the utilities' functionality and capabilities, see [Overview](#1).

## Installation Methods Overview

There are three primary methods for installing can-utils on a Linux system, as illustrated in the diagram below:

```mermaid
flowchart TD
    A["Installation Options"]
    A --> B["Package Manager\n(simplest)"]
    A --> C["Source: Make"]
    A --> D["Source: CMake"]
    
    B --> B1["Debian/Ubuntu:\napt install can-utils"]
    B --> B2["Fedora/RHEL:\ndnf install can-utils"]
    B --> B3["Arch Linux:\npacman -S can-utils"]
    
    C --> C1["git clone"]
    C1 --> C2["make"]
    C2 --> C3["make install"]
    
    D --> D1["git clone"]
    D1 --> D2["cmake -B build"]
    D2 --> D3["cmake --build build"]
    D3 --> D4["sudo cmake --install build"]
```

Sources: [Makefile:141-142](), [CMakeLists.txt:180-255](), [README.md:63-73]()

## System Requirements

Before installing can-utils, ensure your system meets the following requirements:

- Linux operating system (kernel 2.6.25 or newer with SocketCAN support)
- Basic development tools (GCC, make)
- For CMake build: CMake 3.5 or newer
- Optional dependencies:
  - libgps-dev (for GPS-dependent utilities)

## Package Manager Installation

The simplest way to install can-utils is through your distribution's package manager.

### Debian/Ubuntu

```bash
sudo apt update
sudo apt install can-utils
```

### Fedora/RHEL

```bash
sudo dnf install can-utils
```

### Arch Linux

```bash
sudo pacman -S can-utils
```

## Building from Source

Building from source gives you the latest features and the flexibility to customize the installation.

### Getting the Source Code

Clone the repository from GitHub:

```bash
git clone https://github.com/linux-can/can-utils.git
cd can-utils
```

## Using Make

The traditional build system uses make and is configured in the project's Makefile.

```mermaid
flowchart LR
    A["Makefile"] --> B["make\n(compilation)"]
    B --> C["make install\n(installation)"]
    A --> D["Dependencies Check:\ncheck_cc.sh"]
    D --> |"Enables conditional features"| B
    A --> E["Installation Paths:\nPREFIX = /usr/local"]
    E --> C
```

Sources: [Makefile:41-42](), [Makefile:48-49](), [Makefile:88-91](), [Makefile:128-132](), [Makefile:140-142]()

### Building with Make

```bash
make
```

This will compile all utilities. The build system automatically detects optional features:

- Fork support: enables additional utilities (`canlogserver`, `bcmserver`, `isotpserver`)
- libgps: enables GPS-dependent utilities (`j1939-vehicle-position-srv`)

### Installing with Make

```bash
sudo make install
```

By default, the utilities will be installed to `/usr/local/bin`. You can change the installation path by setting the `PREFIX` environment variable:

```bash
sudo make install PREFIX=/usr
```

## Using CMake

CMake provides a more flexible build system with better cross-platform support.

```mermaid
flowchart LR
    A["CMakeLists.txt"] --> B["cmake -B build\n(configuration)"]
    B --> C["cmake --build build\n(compilation)"]
    C --> D["cmake --install build\n(installation)"]
    A --> E["Dependencies Check:\nfind_package()"]
    E --> |"Enables conditional features"| B
    A --> F["Installation Paths:\nCMAKE_INSTALL_PREFIX"]
    F --> D
```

Sources: [CMakeLists.txt:3-4](), [CMakeLists.txt:11-16](), [CMakeLists.txt:19-22](), [CMakeLists.txt:49-50](), [CMakeLists.txt:248-255]()

### Building with CMake

```bash
cmake -B build
cmake --build build
```

To enable GPS support (for `j1939-vehicle-position-srv`), use:

```bash
cmake -B build -DENABLE_GPS=ON
cmake --build build
```

### Installing with CMake

```bash
sudo cmake --install build
```

To specify an installation directory:

```bash
cmake -B build -DCMAKE_INSTALL_PREFIX=/usr
cmake --build build
sudo cmake --install build
```

### Uninstalling with CMake

CMake provides an uninstall target for easy removal:

```bash
cd build
sudo cmake --build . --target uninstall
```

Sources: [CMakeLists.txt:257-259](), [cmake/make_uninstall.cmake:1-24]()

## Cross-Compilation with CMake

CMake supports cross-compilation for various platforms. Here are some examples from the README:

### Android

```bash
cmake -DCMAKE_TOOLCHAIN_FILE=~/Android/Sdk/ndk-bundle/build/cmake/android.toolchain.cmake -DANDROID_PLATFORM=android-21 -DANDROID_ABI=armeabi-v7a .. && make
```

### Raspberry Pi

```bash
cmake -DCMAKE_TOOLCHAIN_FILE=~/rpi/tools/build/cmake/rpi.toolchain.cmake .. && make
```

### Eclipse Integration

For Eclipse Photon (Debug):

```bash
CC=clang cmake -G"Eclipse CDT4 - Unix Makefiles" ../can-utils/ -DCMAKE_BUILD_TYPE=Debug -DCMAKE_ECLIPSE_VERSION=4.8.0
```

Sources: [README.md:63-73]()

## Verifying Installation

To verify that the utilities were installed correctly, run one of the basic can-utils commands:

```bash
candump --help
```

This should display the help information for the `candump` utility. If you see an error about the command not being found, check that the installation directory is in your PATH.

## Installation Components

The following table shows the main components installed by can-utils:

| Component Type | Examples | Description |
|----------------|----------|-------------|
| Basic CAN Utilities | `candump`, `cansend`, `cangen` | Core tools for monitoring and interacting with CAN traffic |
| Protocol-Specific Utilities | `isotpsend`, `j1939cat` | Tools for specific CAN-based protocols |
| CAN Bus Analysis | `canbusload`, `canfdtest` | Tools for analyzing and testing CAN bus performance |
| Log and Format Tools | `asc2log`, `log2asc` | Tools for converting between different log formats |
| Interface Tools | `slcan_attach`, `cangw` | Tools for interface configuration and gateway setup |

Sources: [Makefile:64-126](), [CMakeLists.txt:51-104]()

## Troubleshooting

### Common Installation Issues

1. **Missing dependencies**:
   - Error: `fatal error: linux/can.h: No such file or directory`
   - Solution: Install kernel headers package (e.g., `linux-headers-generic` on Ubuntu)

2. **Permission issues**:
   - Error: `Permission denied` during installation
   - Solution: Make sure you're using `sudo` for the installation step

3. **GPS support missing**:
   - Error: `j1939-vehicle-position-srv` not built
   - Solution: Install libgps development package and enable GPS support:
     - For make: The build system automatically detects libgps
     - For CMake: Use `-DENABLE_GPS=ON` option

4. **CMake version too old**:
   - Error: `CMake 3.5 or higher is required`
   - Solution: Update CMake or use the make-based build system

For more detailed information about using the utilities after installation, refer to the [Core CAN Utilities](#2) section.

---

# Page: Core CAN Utilities

# Core CAN Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [candump.c](candump.c)
- [cangen.c](cangen.c)
- [cansend.c](cansend.c)

</details>



The Core CAN Utilities provide fundamental tools for interacting with Controller Area Network (CAN) buses through Linux's SocketCAN subsystem. These utilities enable monitoring, generating, and transmitting CAN frames with support for Classical CAN (CAN 2.0), CAN FD (Flexible Data-rate), and CAN XL (Extended Length) protocols. This page documents the architecture, common interfaces, and functionality of these essential utilities.

For protocol-specific tools built on top of the core utilities, see [Protocol-Specific Utilities](#3). For information about log file conversion tools, see [Log File Conversion](#4.1).

## Architecture Overview

The Core CAN Utilities are user-space applications that interface with the Linux kernel's SocketCAN subsystem through the CAN_RAW socket interface.

### Component Interaction Diagram

```mermaid
flowchart TD
    subgraph "Linux Kernel"
        socketcan["SocketCAN Subsystem"]
        rawsock["CAN_RAW Socket Interface"]
    end
    
    subgraph "Core CAN Utilities"
        candump["candump\nMonitor CAN traffic"]
        cangen["cangen\nGenerate CAN frames"]
        cansend["cansend\nSend single CAN frame"]
        canplayer["canplayer\nReplay recorded CAN traffic"]
        canbusload["canbusload\nMeasure bus load"]
        cansniffer["cansniffer\nVisualize changing data"]
    end
    
    subgraph "Physical Hardware"
        candev["CAN Interface\n(vcan0, can0, etc.)"]
    end
    
    candev <--> socketcan
    socketcan <--> rawsock
    
    candump --> rawsock
    cangen --> rawsock
    cansend --> rawsock
    canplayer --> rawsock
    canbusload --> rawsock
    cansniffer --> rawsock
```

Sources: [candump.c:493-505](), [cangen.c:740-754](), [cansend.c:134-149]()

### Socket Interface Model

```mermaid
flowchart LR
    subgraph "Socket Creation"
        socket_pf["socket(PF_CAN, SOCK_RAW, CAN_RAW)"]
        bind_if["bind() to CAN interface"]
        socket_opt["Set socket options\n- CAN_RAW_FILTER\n- CAN_RAW_FD_FRAMES\n- CAN_RAW_XL_FRAMES"]
    end
    
    subgraph "Frame Processing"
        cc["Classical CAN\n8 bytes max"]
        fd["CAN FD\n64 bytes max"]
        xl["CAN XL\n2048 bytes max"]
    end
    
    subgraph "I/O Operations"
        read_op["read()/recvmsg()"]
        write_op["write()/sendmsg()"]
    end
    
    socket_pf --> bind_if
    bind_if --> socket_opt
    
    socket_opt --> read_op
    socket_opt --> write_op
    
    read_op --> cc
    read_op --> fd
    read_op --> xl
    
    cc --> write_op
    fd --> write_op
    xl --> write_op
```

Sources: [candump.c:493-534](), [cansend.c:133-203](), [cangen.c:740-829]()

## Frame Type Support

The core utilities support three CAN frame types:

1. **Classical CAN (CAN 2.0)**: Up to 8 bytes payload with standard (11-bit) or extended (29-bit) identifiers
2. **CAN FD**: Up to 64 bytes payload with optional bitrate switching
3. **CAN XL**: Up to 2048 bytes payload with additional header fields

### Frame Structure Overview

```mermaid
flowchart TD
    subgraph "Frame Storage Union"
        direction LR
        cu["cu_t Union"]
        
        subgraph "Classical CAN"
            cc["struct can_frame
            - can_id (32 bits)
            - len (8 bits)
            - len8_dlc (8 bits)
            - __res0 (8 bits)
            - __res1 (8 bits)
            - data[8]"]
        end
        
        subgraph "CAN FD"
            fd["struct canfd_frame
            - can_id (32 bits)
            - len (8 bits)
            - flags (8 bits)
            - __res0 (8 bits)
            - __res1 (8 bits)
            - data[64]"]
        end
        
        subgraph "CAN XL"
            xl["struct canxl_frame
            - prio (32 bits)
            - flags (8 bits)
            - sdt (8 bits)
            - len (16 bits)
            - af (32 bits)
            - data[...]"]
        end
        
        cu --> cc
        cu --> fd
        cu --> xl
    end
```

Sources: [candump.c:714-715](), [cangen.c:452-887](), [cansend.c:116-186]()

### Frame Type Detection and Handling

The utilities detect and handle different frame types based on MTU (Maximum Transmission Unit) size:

| Frame Type | MTU Constant | Size | Maximum Data Length |
|------------|--------------|------|---------------------|
| Classical CAN | CAN_MTU | 16 bytes | 8 bytes |
| CAN FD | CANFD_MTU | 72 bytes | 64 bytes |
| CAN XL | CANXL_MTU | variable | up to 2048 bytes |

Sources: [candump.c:758-778](), [cansend.c:151-186](), [cangen.c:780-830]()

## Core Utilities

### candump

The `candump` utility monitors CAN traffic on one or more interfaces and displays received frames. It provides real-time visibility into CAN bus activity.

Key features:
- Multiple interface monitoring
- Timestamp support (absolute, delta, zero)
- Hardware timestamps
- Color-coded output
- ASCII or binary representation
- Filtering based on CAN ID and/or error mask
- Log file creation
- Drop monitor

Example usage:
```
candump -c -t a can0,123:7FF,400:700,#000000FF
```

Sources: [candump.c:123-167](), [candump.c:282-450]()

### cangen

The `cangen` utility generates CAN frames with configurable properties and timing. It's useful for testing and simulation.

Key features:
- Configurable gap between frames
- Customizable ID generation (random, incremental, fixed)
- Customizable data length and content
- Support for all frame types (Classical CAN, CAN FD, CAN XL)
- Burst mode transmission
- SO_TXTIME support for precise timing

Example usage:
```
cangen vcan0 -g 4 -I 42A -L 1 -D i -v -v
```

Sources: [cangen.c:167-225](), [cangen.c:451-717]()

### cansend

The `cansend` utility sends a single CAN frame with specified properties. It provides a simple way to inject specific frames onto the bus.

Key features:
- Support for all frame types
- Flexible frame specification syntax
- Direct command-line specification of frame content

Example usage:
```
cansend vcan0 5A1#11.2233.44556677.88
```

Sources: [cansend.c:59-104](), [cansend.c:106-214]()

## Common Implementation Patterns

### Socket Configuration

All utilities follow a similar pattern for socket setup:

1. Create a socket with `socket(PF_CAN, SOCK_RAW, CAN_RAW)`
2. Determine the interface index 
3. Configure socket options for the desired frame type
4. Bind the socket to the CAN interface
5. Set additional socket options as needed (filtering, timestamps, etc.)

```mermaid
sequenceDiagram
    participant App as "CAN Utility"
    participant Sock as "Socket Layer"
    participant SocketCAN as "SocketCAN Subsystem"
    participant Device as "CAN Device"
    
    App->>Sock: socket(PF_CAN, SOCK_RAW, CAN_RAW)
    Sock-->>App: socket_fd
    
    App->>Sock: ioctl(SIOCGIFINDEX)
    Sock-->>App: interface_index
    
    Note over App,Sock: Enable extended features as needed
    App->>Sock: setsockopt(CAN_RAW_FD_FRAMES)
    App->>Sock: setsockopt(CAN_RAW_XL_FRAMES)
    App->>Sock: setsockopt(CAN_RAW_FILTER)
    
    App->>Sock: bind(socket_fd, can_interface)
    Sock->>SocketCAN: Register socket
    SocketCAN->>Device: Configure interface
    
    Note over App,Device: Transmission/Reception
    App->>Sock: write/send (for transmit)
    Sock->>SocketCAN: Forward frame
    SocketCAN->>Device: Transmit frame
    
    Device->>SocketCAN: Receive frame
    SocketCAN->>Sock: Forward to socket
    Sock->>App: read/recv (for receive)
```

Sources: [candump.c:493-676](), [cangen.c:740-848](), [cansend.c:134-203]()

### Frame Handling

The utilities use a common union structure (`cu_t`) to handle all frame types:

```c
union {
    struct can_frame cc;     /* Classical CAN */
    struct canfd_frame fd;   /* CAN FD */
    struct canxl_frame xl;   /* CAN XL */
} cu;
```

This allows efficient processing of any frame type while minimizing code duplication.

Sources: [candump.c:322](), [cangen.c:496](), [cansend.c:116]()

### Timestamp Handling

The utilities provide several timestamp modes:

1. Absolute timestamps (`-t a`)
2. Absolute timestamps with date (`-t A`)
3. Delta timestamps (`-t d`)
4. Zero-based timestamps (`-t z`)
5. Hardware timestamps (`-H`)

These modes are implemented in the `sprint_timestamp()` function, which formats timestamps for display.

Sources: [candump.c:223-279](), [candump.c:344-356](), [candump.c:640-660]()

## Advanced Features

### Frame Filtering

The utilities support sophisticated filtering using the CAN_RAW_FILTER socket option:

- ID and mask filtering: `<can_id>:<can_mask>` (matches when `<received_can_id> & mask == can_id & mask`)
- Inverse filtering: `<can_id>~<can_mask>` (matches when `<received_can_id> & mask != can_id & mask`)
- Error frame filtering: `#<error_mask>`
- Logical AND (join) filters: `[j|J]`

These filters are applied at the kernel level, significantly reducing CPU usage by filtering frames before they reach user space.

Sources: [candump.c:535-601](), [candump.c:152-159]()

### Bus Load Monitoring

The `canbusload` utility computes and displays CAN bus load as a percentage of the theoretical maximum bandwidth, helping to identify potential congestion issues.

### Real-Time Visualization

The `cansniffer` utility provides a dynamic view of CAN traffic, highlighting changing data bytes for easier pattern recognition.

## Command Line Interface Patterns

The core utilities share common command-line interface patterns:

1. The first argument typically specifies the CAN interface
2. Frame specifications follow a consistent syntax
3. Options follow the POSIX-style single-letter format
4. Verbose modes use multiple `-v` flags
5. Help is available via `-h` or invalid usage

Most utilities support extra interface specifications like:
```
<ifname>[,filter]*
```

Where filters can be any of the filter expressions described in the filtering section.

Sources: [candump.c:148-159](), [cangen.c:197-205](), [cansend.c:97-103]()

## Frame Specification Format

The utilities use a consistent format for specifying CAN frames on the command line:

### Classical CAN:
```
<can_id>#<data>          - Data frame
<can_id>#R<len>          - RTR frame
<can_id>#<data>_<dlc>    - Data frame with specific DLC
```

### CAN FD:
```
<can_id>##<flags><data>  - CAN FD frame with flags
```

### CAN XL:
```
<vcid><prio>#<flags>:<sdt>:<af>#<data> - CAN XL frame
```

Sources: [cansend.c:66-96](), [cansend.c:126-127]()

For a deeper understanding of how to use these utilities in specific scenarios, see [CAN Bus Monitoring](#2.1) for information on monitoring tools, [CAN Frame Generation and Transmission](#2.2) for details on sending frames, and [CAN Bus Analysis and Testing](#2.3) for analyzing bus behavior.

---

# Page: CAN Bus Monitoring

# CAN Bus Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [candump.c](candump.c)
- [cansniffer.c](cansniffer.c)
- [isotpdump.c](isotpdump.c)
- [isotpperf.c](isotpperf.c)
- [isotpsniffer.c](isotpsniffer.c)

</details>



This page documents the CAN bus monitoring tools provided in the can-utils package. These tools enable users to observe, analyze, and record CAN bus traffic for debugging, development, and diagnostic purposes. For information about generating and transmitting CAN frames, see [CAN Frame Generation and Transmission](#2.2).

## Overview of CAN Monitoring Tools

The can-utils repository provides several specialized tools for monitoring CAN bus traffic, each designed for different monitoring scenarios:

```mermaid
flowchart TD
    can_bus["CAN Bus Hardware"] --> socketcan["SocketCAN Kernel Subsystem"]
    
    socketcan --> candump["candump
    General-purpose monitoring
    Display and log all traffic"]
    
    socketcan --> cansniffer["cansniffer
    Visual data monitoring
    Highlight changing values"]
    
    socketcan --> isotp_tools["ISO-TP Monitoring Tools"]
    
    isotp_tools --> isotpdump["isotpdump
    Decodes ISO-TP frames"]
    
    isotp_tools --> isotpsniffer["isotpsniffer
    Monitor ISO-TP datagrams"]
    
    isotp_tools --> isotpperf["isotpperf
    Measure ISO-TP performance"]
```

Sources: [candump.c:45-68](), [cansniffer.c:45-69](), [isotpdump.c:45-63](), [isotpsniffer.c:45-62](), [isotpperf.c:45-62]()

## Basic CAN Monitoring with candump

`candump` is the primary tool for monitoring CAN bus traffic. It captures and displays CAN frames from one or more interfaces with various filtering and formatting options.

### Key Features

- Monitor multiple interfaces simultaneously
- Filter frames by CAN ID and mask patterns
- Time-stamping options (absolute, delta, zero)
- Display formats (standard, ASCII, binary)
- Color-coding for better readability
- Error frame display
- CAN FD and CAN XL support
- Logging to files in standard format

### Command Line Options

```
candump [options] <CAN interface>+
```

Key options include:

| Option | Description |
|--------|-------------|
| `-t <type>` | Timestamp: (a)bsolute/(d)elta/(z)ero/(A)bsolute with date |
| `-c` | Color mode (incremental) |
| `-i` | Binary output format |
| `-a` | Additional ASCII output |
| `-e` | Dump CAN error frames |
| `-x` | Print extra message info (rx/tx, BRS, ESI) |
| `-l` | Log CAN frames to file |
| `-f <fname>` | Log CAN frames to specified file |
| `-s <level>` | Silent mode level |
| `-r <size>` | Set socket receive buffer size |

### Filtering Syntax

Filters can be specified for each interface in the form:
- `<can_id>:<can_mask>` (matches when ID & mask == can_id & mask)
- `<can_id>~<can_mask>` (matches when ID & mask != can_id & mask)
- `#<error_mask>` (sets error frame filter)

Example:
```
candump -c -t a can0,123:7FF,400:700 can1,500:7FF
```
This monitors interfaces can0 and can1, with specific filters for each.

### Internal Structure

```mermaid
flowchart LR
    input["Command-line Arguments"] --> parser["Option Parser"]
    parser --> filters["Filter Setup"]
    parser --> format["Output Format"]
    
    filters --> sockets["Socket Configuration"]
    format --> display["Display Handler"]
    
    sockets --> epoll["Epoll Event Loop"]
    epoll --> frame_handler["Frame Handler"]
    
    frame_handler --> timestamp["Timestamp Processing"]
    frame_handler --> format_handler["Format Handler"]
    format_handler --> display
    frame_handler --> logger["File Logger"]
```

Sources: [candump.c:280-456](), [candump.c:713-892]()

## Real-time Data Visualization with cansniffer

`cansniffer` provides a dynamic, real-time view of CAN bus data with emphasis on showing which data bytes are changing.

### Key Features

- Real-time display of CAN data
- Highlight changes in data values
- Color mode for better visibility
- Binary or hex/ASCII display modes
- Filtering capabilities for specific CAN IDs
- Timeout for inactive IDs
- Save/load filter configurations
- CAN FD support

### Displaying Changes

When data in a CAN frame changes, `cansniffer` highlights the changed bytes, making it easy to identify which signals are active.

```mermaid
sequenceDiagram
    participant CAN as "CAN Bus"
    participant CS as "cansniffer"
    participant Display as "Terminal Display"
    
    CAN->>CS: Frame ID: 0x123, Data: [01 02 03 04]
    CS->>Display: Show 0x123 [01 02 03 04]
    Note over Display: Initial display
    
    CAN->>CS: Frame ID: 0x123, Data: [01 02 FF 04]
    CS->>Display: Show 0x123 [01 02 FF 04] with FF highlighted
    Note over Display: Byte 3 changed (highlighted)
    
    CAN->>CS: Frame ID: 0x123, Data: [01 02 FF 04]
    Note over CS: No change, no update
    
    CAN->>CS: Frame ID: 0x123, Data: [01 05 FF 04]
    CS->>Display: Show 0x123 [01 05 FF 04] with 05 highlighted
    Note over Display: Byte 2 changed (highlighted)
```

Sources: [cansniffer.c:609-702](), [cansniffer.c:764-856]()

### Interactive Commands

`cansniffer` provides an interactive interface that accepts commands at runtime:

| Command | Description |
|---------|-------------|
| `q` | Quit |
| `b` | Toggle binary/HEX-ASCII display |
| `c` | Toggle color mode |
| `@` | Toggle ASCII output |
| `SPACE` | Force clear screen |
| `#` | Notch currently marked/changed bits |
| `*` | Clear notched marked bits |
| `a` | Enable all Standard CAN IDs |
| `A` | Enable all Extended CAN IDs |
| `+<filter>` | Add CAN IDs to monitor |
| `-<filter>` | Remove CAN IDs from monitor |

Sources: [cansniffer.c:175-242](), [cansniffer.c:454-602]()

## ISO-TP Protocol Monitoring

For monitoring higher-level ISO-TP protocol data (ISO 15765-2), can-utils provides specialized tools.

### ISO-TP Protocol Overview

```mermaid
flowchart TD
    subgraph "ISO-TP Message Types"
        sf["Single Frame (SF)
        Complete message in one frame"]
        
        ff["First Frame (FF)
        First segment of multi-frame message"]
        
        cf["Consecutive Frame (CF)
        Continuation segments"]
        
        fc["Flow Control (FC)
        Control message flow"]
    end
    
    subgraph "Monitoring Tools"
        isotpdump["isotpdump
        Shows frame-level details"]
        
        isotpsniffer["isotpsniffer
        Shows complete messages"]
        
        isotpperf["isotpperf
        Performance measurement"]
    end
    
    sf --> isotpdump
    ff --> isotpdump
    cf --> isotpdump
    fc --> isotpdump
    
    isotpdump --> analysis["Frame-by-frame Analysis"]
    isotpsniffer --> complete["Complete Message View"]
    isotpperf --> performance["Throughput Metrics"]
```

Sources: [isotpdump.c:429-497](), [isotpsniffer.c:196-176](), [isotpperf.c:266-341]()

### Using isotpdump

`isotpdump` shows the ISO-TP protocol frames and explains them:

```
isotpdump [options] <CAN interface>
```

Key options:
- `-s <can_id>` - Source CAN ID
- `-d <can_id>` - Destination CAN ID
- `-x <addr>` - Extended addressing mode
- `-c` - Color output
- `-a` - Show ASCII representation
- `-u` - Show UDS message information

Output shows frame type (SF/FF/CF/FC), data length, and payload content with protocol explanation.

Sources: [isotpdump.c:357-534]()

### Using isotpsniffer

`isotpsniffer` provides a complete view of ISO-TP messages:

```
isotpsniffer [options] <CAN interface>
```

Key options:
- `-s <can_id>` - Source CAN ID
- `-d <can_id>` - Destination CAN ID
- `-x <addr>` - Extended addressing mode
- `-c` - Color output
- `-f <format>` - Output format (HEX/ASCII/both)
- `-L` - CAN FD mode settings

This tool shows reassembled ISO-TP messages instead of individual frames, making it easier to see complete diagnostic messages.

Sources: [isotpsniffer.c:351-397]()

### Performance Analysis with isotpperf

`isotpperf` visualizes ISO-TP protocol performance:

```
isotpperf [options] <CAN interface>
```

Key features:
- Shows progress bar for message transmission
- Calculates and displays throughput (bytes/second)
- Shows Block Size (BS) and Separation Time (STmin) parameters
- Supports both CAN 2.0 and CAN FD

This is particularly useful when testing or optimizing ISO-TP configurations.

Sources: [isotpperf.c:357-416]()

## Practical Usage Examples

### Basic Traffic Monitoring

To monitor all traffic on a CAN interface:
```
candump can0
```

Output example:
```
can0  123  [8]  01 02 03 04 05 06 07 08
can0  456  [3]  AA BB CC
```

### Filtering for Specific IDs

To monitor only certain CAN IDs:
```
candump can0,123:7FF,456:7FF
```

This shows only frames with IDs 0x123 and 0x456.

### Logging CAN Traffic

To log CAN traffic to a file:
```
candump -l can0
```

This creates a timestamped log file that can be replayed later with `canplayer`.

### Monitoring Data Changes

To visualize changing data values:
```
cansniffer can0
```

This displays a dynamic screen showing which bytes are changing in real-time.

### Diagnostic Message Monitoring

To monitor UDS diagnostic messages using ISO-TP:
```
isotpsniffer -s 7DF -d 7E8 can0
```

This shows complete diagnostic messages between the specified IDs.

## Integration with Other Tools

CAN monitoring tools work in conjunction with other utilities in the can-utils package:

```mermaid
flowchart LR
    subgraph "Data Capture"
        candump["candump"] --> log["Log Files"]
    end
    
    subgraph "Data Analysis"
        log --> canplayer["canplayer
        Replay recorded data"]
        
        log --> log2asc["log2asc
        Convert to text format"]
        
        log2asc --> external["External Analysis Tools"]
    end
    
    subgraph "Diagnostic Tools"
        isotpsniffer --> isotpsend["isotpsend
        Send ISO-TP messages"]
        
        isotpsniffer --> isotprecv["isotprecv
        Receive ISO-TP messages"]
    end
```

Sources: [candump.c:678-711](), [candump.c:843-845]()

## Summary

The CAN bus monitoring tools provide comprehensive capabilities for observing, analyzing, and logging CAN traffic:

- `candump` for general-purpose monitoring and logging
- `cansniffer` for real-time visualization of changing data
- `isotpdump` and `isotpsniffer` for higher-level protocol monitoring
- `isotpperf` for performance measurement

These tools can be used individually or together to provide a complete picture of CAN bus activity for debugging, development, and diagnostic purposes.

---

# Page: CAN Frame Generation and Transmission

# CAN Frame Generation and Transmission

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cangen.c](cangen.c)
- [cansend.c](cansend.c)
- [cansequence.c](cansequence.c)

</details>



This page documents the utilities in the linux-can/can-utils repository that are used for generating and transmitting CAN frames. These tools enable users to send CAN frames with specific properties to CAN interfaces for testing, development, and debugging purposes. For information about monitoring CAN traffic, see [CAN Bus Monitoring](#2.1).

## Overview of Frame Generation Utilities

The SocketCAN utilities include several specialized tools for generating and transmitting CAN frames, each serving different purposes:

| Utility | Purpose | Frame Types | Primary Use Case |
|---------|---------|-------------|------------------|
| `cansend` | Single frame transmission | CC, FD, XL | Simple one-off frame transmission |
| `cangen` | Versatile frame generation | CC, FD, XL | Generating test traffic with various patterns |
| `cansequence` | Sequential frame testing | CC, FD | Testing link reliability and frame loss |

Sources: [cansend.c:1-10](), [cangen.c:1-10](), [cansequence.c:1-10]()

## Frame Generation Architecture

### CAN Frame Generation Data Flow

```mermaid
flowchart LR
    subgraph "User Parameters"
        id["CAN ID Configuration"]
        data["Data Values"]
        dlc["Data Length Code"]
        flags["Frame Flags"]
    end

    subgraph "Generation Modes"
        direction TB
        random["MODE_RANDOM
        Random values"]
        fixed["MODE_FIX
        Fixed values"]
        increment["MODE_INCREMENT
        Incrementing values"]
        randomEven["MODE_RANDOM_EVEN
        Even random values"]
        randomOdd["MODE_RANDOM_ODD
        Odd random values"]
        randomFixed["MODE_RANDOM_FIX
        Partially random values"]
    end

    subgraph "Frame Construction"
        cu["Frame Union (cu_t)"]
        cc["Classical CAN Frame"]
        fd["CAN FD Frame"]
        xl["CAN XL Frame"]
    end

    subgraph "Socket Layer"
        socket["PF_CAN Socket"]
        raw["CAN_RAW"]
    end

    id --> cu
    data --> cu
    dlc --> cu
    flags --> cu
    
    random --> id
    random --> data
    random --> dlc
    fixed --> id
    fixed --> data
    fixed --> dlc
    increment --> id
    increment --> data
    increment --> dlc
    randomEven --> id
    randomOdd --> id
    randomFixed --> data

    cu --> cc
    cu --> fd
    cu --> xl
    
    cc --> socket
    fd --> socket
    xl --> socket
    
    socket --> raw
    raw --> interface["CAN Interface"]
```

Sources: [cangen.c:75-89](), [cansend.c:105-214]()

### Tool Components and Relationships

```mermaid
flowchart TB
    subgraph "CAN Frame Generation Tools"
        cansend["cansend
        Single frame transmission"]
        cangen["cangen
        Flexible frame generation"]
        cansequence["cansequence
        Sequential testing"]
    end

    subgraph "Core Libraries"
        lib["lib.c/lib.h
        Frame parsing/formatting"]
    end

    subgraph "Socket Interfaces"
        socket["Socket API (socket, bind, write)"]
        ioctl["Interface Control (ioctl)"]
    end

    subgraph "Frame Types"
        cc["Classical CAN
        8 bytes max"]
        fd["CAN FD
        64 bytes max"]
        xl["CAN XL
        2048 bytes max"]
    end

    cansend --> lib
    cangen --> lib
    cansequence --> lib

    lib --> cc
    lib --> fd
    lib --> xl

    cansend --> socket
    cangen --> socket
    cansequence --> socket

    cansend --> ioctl
    cangen --> ioctl
    cansequence --> ioctl
```

Sources: [cansend.c:104-214](), [cangen.c:450-1110](), [cansequence.c:270-446]()

## CAN Frame Types

The utilities support three types of CAN frames:

1. **Classical CAN (CC)** - Standard CAN 2.0 frames with up to 8 bytes of data
2. **CAN FD** - Flexible Data-rate frames with up to 64 bytes of data and higher transfer rates
3. **CAN XL** - Extended frames with up to 2048 bytes of data and additional protocol features

Each frame type has different structures and capabilities that are supported by the generation tools.

Sources: [cangen.c:870-887](), [cansend.c:151-182]()

### Frame Structure Parameters

| Parameter | Classical CAN | CAN FD | CAN XL |
|-----------|---------------|--------|--------|
| Maximum Data Length | 8 bytes | 64 bytes | 2048 bytes |
| CAN ID Types | SFF (11-bit), EFF (29-bit) | SFF, EFF | 11-bit priority |
| Special Flags | RTR | FDF, BRS, ESI | XLF, SEC |
| Additional Fields | None | None | SDT, AF, VCID |
| MTU Value | CAN_MTU | CANFD_MTU | CANXL_MTU |

Sources: [cangen.c:870-887](), [cansend.c:60-104]()

## Frame Generation Utilities

### cansend - Single Frame Transmission

The `cansend` utility provides a simple way to send a single CAN frame with specified properties to a CAN interface.

#### Basic Usage

```
cansend <device> <can_frame>
```

Where `<device>` is the CAN interface name (e.g., can0) and `<can_frame>` is the frame specification in a special format:

For Classical CAN:
```
<can_id>#{data}
```

For CAN FD:
```
<can_id>##<flags>{data}
```

For CAN XL:
```
<vcid><prio>#<flags>:<sdt>:<af>#<data>
```

The utility parses the frame specification, configures the appropriate socket options based on the frame type, and transmits the frame to the specified interface.

Sources: [cansend.c:59-104](), [cansend.c:126-191]()

### cangen - Flexible Frame Generation

The `cangen` utility is a versatile CAN frame generator that can produce frames with various properties and patterns. It supports different generation modes for CAN IDs, data content, and data length.

#### Supported Generation Modes

1. **Random (`r`)** - Generate random values
2. **Fixed (`<value>`)** - Use a fixed value
3. **Increment (`i`)** - Increment values sequentially
4. **Random Even (`e`)** - Generate random even values (for IDs)
5. **Random Odd (`o`)** - Generate random odd values (for IDs)
6. **Random Fixed (`x` characters)** - Partially randomize specific data positions

These modes can be applied independently to different frame properties like ID, data content, and length.

Sources: [cangen.c:79-89](), [cangen.c:167-224]()

#### Key Features

- Configurable gap between frames (in milliseconds)
- Support for all CAN frame types (CC, FD, XL)
- Ability to mix different frame types
- Optional extended frame format (EFF)
- Bitrate switch (BRS) and error state indicator (ESI) for CAN FD
- Absolute time or relative time scheduling
- Socket priority configuration
- Polling mechanism for high-load situations

Sources: [cangen.c:75-101](), [cangen.c:517-717]()

#### Command Line Options

```
cangen <can-interface> [options]
```

Common options include:
- `-g <ms>` - Gap in milliseconds between frame transmissions
- `-I <mode>` - CAN ID generation mode
- `-L <mode>` - Data length code generation mode
- `-D <mode>` - Data content generation mode
- `-e` - Use extended frame format (29-bit IDs)
- `-f` - Generate CAN FD frames
- `-X` - Generate CAN XL frames
- `-n <count>` - Terminate after sending `<count>` frames

Sources: [cangen.c:166-224](), [cangen.c:517-717]()

### cansequence - Sequential Frame Testing

The `cansequence` utility sends CAN frames with a rising sequence number as payload. It can also work as a receiver to detect missing frames, making it useful for testing CAN link reliability.

#### Key Features

- Transmit mode: Sends frames with incrementing sequence numbers
- Receive mode: Monitors incoming frames for sequence errors
- Support for CAN FD frames
- Configurable CAN ID
- Options for extended frames and bitrate switching

The tool is particularly useful for detecting frame loss in CAN networks, as it can identify missing sequence numbers and provide statistics about the reliability of the connection.

Sources: [cansequence.c:7-85](), [cansequence.c:213-268](), [cansequence.c:88-211]()

## Implementation Details

### Frame Construction Process

```mermaid
flowchart TB
    subgraph "Frame Generation"
        direction LR
        params["Parameter Parsing"]
        socket["Socket Creation"]
        config["Socket Configuration"]
        construct["Frame Construction"]
        transmit["Frame Transmission"]
    end

    subgraph "Frame Components"
        direction TB
        can_id["CAN ID"]
        can_data["Frame Data"]
        can_dlc["Data Length Code"]
        can_flags["Frame Flags"]
    end

    subgraph "Socket Options"
        direction TB
        fd_frames["CAN_RAW_FD_FRAMES"]
        xl_frames["CAN_RAW_XL_FRAMES"]
        raw_filter["CAN_RAW_FILTER"]
        priority["SO_PRIORITY"]
        loopback["CAN_RAW_LOOPBACK"]
    end

    params --> can_id
    params --> can_data
    params --> can_dlc
    params --> can_flags
    
    socket --> config
    config --> fd_frames
    config --> xl_frames
    config --> raw_filter
    config --> priority
    config --> loopback
    
    can_id --> construct
    can_data --> construct
    can_dlc --> construct
    can_flags --> construct
    
    construct --> transmit
```

Sources: [cansend.c:133-191](), [cangen.c:740-830]()

### Frame Transmission Methods

The frame transmission mechanism varies slightly between the utilities:

1. **cansend**
   - Creates a socket and configures it based on frame type
   - Sends a single frame using `write()` system call
   - Closes the socket and exits

2. **cangen**
   - Creates a socket and configures it based on user options
   - Enters a loop to generate frames according to specified modes
   - Controls transmission timing using gap parameter
   - Can handle buffer full situations using polling

3. **cansequence**
   - Similar to cangen but specifically increments a sequence number in the data
   - Can operate in both send and receive modes
   - In receive mode, monitors for gaps in sequence numbers

Sources: [cansend.c:196-214](), [cangen.c:302-374](), [cansequence.c:213-268]()

## Advanced Features

### High-Load Testing

For stress testing CAN interfaces, both `cangen` and `cansequence` provide options to handle high-load situations:

- `cangen -g 0 -i -x` - Generate frames as fast as possible, ignoring buffer full errors
- `cangen -g 0 -p 10 -x` - Generate frames with polling on buffer full, 10ms timeout
- `cansequence -p` - Use polling to manage buffer full conditions

These options are useful for testing the performance limits of CAN interfaces and the reliability of CAN connections under heavy load.

Sources: [cangen.c:216-224](), [cansequence.c:238-255]()

### Timing Control

The `cangen` utility provides several options for controlling the timing of frame transmissions:

- Standard gap-based timing using relative delays
- Absolute time scheduling
- Support for hardware transmission scheduling using `SO_TXTIME`

These options allow precise control over frame timing, which is important for testing real-time CAN applications.

Sources: [cangen.c:522-530](), [cangen.c:396-416]()

## Conclusion

The CAN frame generation and transmission utilities in the linux-can/can-utils repository provide flexible and powerful tools for working with CAN networks. From simple one-off frame transmission with `cansend` to complex pattern generation with `cangen` and reliability testing with `cansequence`, these utilities cover a wide range of use cases for CAN development and testing.

These tools support all modern CAN protocols (Classical CAN, CAN FD, and CAN XL) and provide various options for controlling frame properties and transmission behavior. They form an essential part of the CAN development toolkit for Linux platforms.

---

# Page: CAN Bus Analysis and Testing

# CAN Bus Analysis and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [canbusload.c](canbusload.c)
- [canfdtest.c](canfdtest.c)
- [cangw.c](cangw.c)
- [cansequence.c](cansequence.c)
- [slcanpty.c](slcanpty.c)

</details>



This document covers the utilities within the linux-can/can-utils repository specifically focused on analyzing CAN bus performance, testing communication reliability, and simulating error conditions. These tools provide essential capabilities for monitoring, diagnosing, and validating CAN bus networks.

For information about capturing and examining CAN traffic, see [CAN Bus Monitoring](#2.1). For details on generating and transmitting CAN frames, see [CAN Frame Generation and Transmission](#2.2).

## Overview of Analysis and Testing Tools

The CAN analysis and testing tools in this repository serve different but complementary purposes:

```mermaid
flowchart TD
    subgraph "CAN Analysis & Testing Tools"
        canbusload["canbusload\nMonitor bus utilization\nVisual load tracking"]
        canfdtest["canfdtest\nBidirectional communication test\nFull-duplex validation"]
        cansequence["cansequence\nSequential frame testing\nReliability assessment"]
        canerrsim["canerrsim\nError simulation\nFault injection"]
    end

    subgraph "Testing Purposes"
        load["Bus Load Analysis\nDetect performance bottlenecks"]
        comm["Communication Validation\nVerify bidirectional data transfer"]
        reliability["Reliability Testing\nDetect frame loss or corruption"]
        error["Error Handling\nTest system response to faults"]
    end

    canbusload --> load
    canfdtest --> comm
    cansequence --> reliability
    canerrsim --> error
```

Sources: [canbusload.c:1-656](), [canfdtest.c:1-626](), [cansequence.c:1-446]()

## CAN Bus Load Monitoring

The `canbusload` utility provides real-time monitoring of CAN bus utilization, helping to identify potential bottlenecks and performance issues in CAN networks.

### How canbusload Works

```mermaid
sequenceDiagram
    participant User
    participant canbusload
    participant SocketCAN
    participant CANBus as "CAN Bus Hardware"
    
    User->>canbusload: Start with interface(s) and bitrate(s)
    Note over canbusload: Initialize statistics
    canbusload->>SocketCAN: Socket setup (CAN_RAW)
    activate SocketCAN
    canbusload->>canbusload: Set alarm for periodic stats
    
    loop Every received frame
        CANBus->>SocketCAN: CAN frames
        SocketCAN->>canbusload: Frame data
        canbusload->>canbusload: Update statistics
        Note over canbusload: Count frames, bits payload, etc.
    end
    
    loop Every second (alarm)
        canbusload->>canbusload: Calculate load percentages
        canbusload->>User: Display statistics
        Note over canbusload: Reset counters
    end
    
    User->>canbusload: CTRL-C to terminate
    canbusload->>SocketCAN: Close socket
    deactivate SocketCAN
```

Sources: [canbusload.c:375-648]()

### Key Features

1. **Multi-interface Monitoring**: Can monitor multiple CAN interfaces simultaneously
2. **Busload Calculation**: Calculates bus load percentage based on received frames and bitrate
3. **Bitstuffing Estimation**: Accounts for bitstuffing overhead in calculations (can be configured)
4. **Visual Representation**: Offers bargraph and visualization options for load tracking
5. **Load Statistics**: Shows minimum, maximum, and average load over time
6. **CAN FD Support**: Handles both classical CAN and CAN FD frames

### Command Line Options

The `canbusload` utility offers various display and calculation options:

| Option | Description |
|--------|-------------|
| `-t` | Show current time on the first line |
| `-c` | Colorize output lines |
| `-b` | Show bargraph with load visualization |
| `-r` | Redraw the terminal (similar to top utility) |
| `-i` | Ignore bitstuffing in bandwidth calculation |
| `-e` | Use exact calculation of stuffed bits |
| `-s` | Show statistics (min/max/averages) |
| `-v` | Show busload visualization over time |

Each monitored interface requires a specified bitrate for accurate load calculation: `<ifname>@<bitrate>[,<dbitrate>]`

Sources: [canbusload.c:136-165]()

### Example Usage

```
canbusload can0@100000 can1@500000,2000000 -r -t -b
```

This command monitors both `can0` (at 100 kbit/s) and `can1` (at 500 kbit/s with 2 Mbit/s data bitrate for CAN FD) with a time display, bargraph, and continuous refresh.

Example output:
```
canbusload 2023-05-22 15:30:42 (worst case bitstuffing)
 can0@100k      427   48763   21350       0  49% |XXXXXXXXX...........|
 can1@500k/2M   823  147627   82300   51432  29% |XXXXX................|
```

The output shows:
- Interface name and bitrate
- Number of received frames
- Total bits on the bus
- Payload bits
- FD bitrate payload bits
- Busload percentage
- Visual bargraph of the load

Sources: [canbusload.c:210-356]()

## CAN Full-Duplex Testing

The `canfdtest` utility provides a comprehensive test of bidirectional CAN communication between two devices, validating both transmission and reception capabilities.

### Architecture and Operation

```mermaid
flowchart TD
    subgraph "Device Under Test (DUT) Mode"
        dut_receive["Receive ping frame"]
        dut_check["Check frame integrity"]
        dut_modify["Increment data bytes"]
        dut_send["Send pong response"]
    end

    subgraph "Host (Generator) Mode"
        host_generate["Generate sequence frames"]
        host_send["Send ping frames"]
        host_receive["Receive pong responses"]
        host_verify["Verify response integrity"]
    end

    subgraph "Test Validation"
        compare["Compare sent/received data"]
        detect["Detect lost/corrupted frames"]
    end

    host_generate --> host_send
    host_send --> dut_receive
    dut_receive --> dut_check
    dut_check --> dut_modify
    dut_modify --> dut_send
    dut_send --> host_receive
    host_receive --> host_verify
    host_verify --> compare
    compare --> detect
```

Sources: [canfdtest.c:140-168](), [canfdtest.c:287-345](), [canfdtest.c:347-450]()

### Operation Modes

The `canfdtest` utility operates in two complementary modes:

1. **Device Under Test (DUT) Mode** - Default mode
   - Listens for incoming frames
   - Checks frame content for integrity
   - Increments all data bytes (and optionally CAN ID)
   - Responds with modified frame

2. **Generator Mode** - Activated with `-g` option
   - Generates and sends test frames with sequential data
   - Expects to receive incremented responses
   - Verifies integrity of received data
   - Reports success or errors

### Key Features

- **Classical CAN and CAN FD Support**: Tests both traditional CAN and CAN FD frames
- **Full-Duplex Testing**: Validates both transmission and reception simultaneously
- **Data Validation**: Automatically verifies data integrity between sent and received frames
- **Error Detection**: Identifies missing or corrupted frames
- **Configurable Test Parameters**: Customizable frame IDs, payload size, and test behavior
- **Bit Rate Switch Testing**: Can test CAN FD bit rate switching capability

### Command Line Options

| Option | Description |
|--------|-------------|
| `-b` | Enable CAN FD bit rate switch |
| `-d` | Use CAN FD frames instead of classic CAN |
| `-e` | Use extended (29-bit) frame format |
| `-f COUNT` | Number of frames in flight (default: 50) |
| `-g` | Generate messages (host mode) |
| `-i ID` | CAN ID for frames to DUT (ping) |
| `-l COUNT` | Test loop count |
| `-o ID` | CAN ID for frames to host (pong) |
| `-s SIZE` | Frame payload size in bytes |
| `-v` | Verbose output (use twice for more detail) |
| `-x` | Ignore other frames on bus |

Sources: [canfdtest.c:65-101]()

### Example Usage

For a basic test between two CAN interfaces:

1. On the Device Under Test:
   ```
   canfdtest -v can0
   ```

2. On the Host:
   ```
   canfdtest -g -v can1
   ```

Sources: [canfdtest.c:92-98]()

## CAN Sequence Testing

The `cansequence` utility is designed for testing the reliability of CAN links by sending frames with a rising sequence number as payload and detecting any gaps in reception.

### How Sequence Testing Works

```mermaid
sequenceDiagram
    participant Sender
    participant CANBus as "CAN Bus"
    participant Receiver
    
    Note over Sender: Initialize with sequence=0
    loop Until completion
        Sender->>CANBus: Send frame with sequence number
        Note over Sender: Increment sequence
        CANBus->>Receiver: Frame transmission
        Receiver->>Receiver: Check received sequence
        alt Sequence as expected
            Note over Receiver: Log successful reception
        else Sequence gap detected
            Note over Receiver: Report missing sequence
            Note over Receiver: Log bus error details
        end
    end
```

Sources: [cansequence.c:214-267](), [cansequence.c:88-211]()

### Operation Modes

The `cansequence` utility operates in two modes:

1. **Sender Mode** (default)
   - Sends CAN frames with increasing sequence numbers
   - Simple incrementing counter in first data byte
   - Can operate in loop or for a specified count

2. **Receiver Mode** (with `-r` option)
   - Monitors for frames with the specified CAN ID
   - Checks for sequential counting pattern in received frames
   - Reports and counts any missed sequences
   - Can track socket overflow conditions

### Key Features

- **Sequence Tracking**: Uses incrementing sequence in first data byte
- **Error Detection**: Identifies missing sequence numbers
- **Overflow Monitoring**: Differentiates between hardware and socket buffer overflows
- **CAN FD Support**: Works with both Classical CAN and CAN FD frames
- **Exit Control**: Can exit after specified number of errors or on any error
- **Poll Support**: Can use poll() for handling buffer full conditions

### Command Line Options

| Option | Description |
|--------|-------------|
| `-e` | Send/receive extended frames |
| `-f` | Use CAN FD frames |
| `-s` | Strict mode - refuse classical CAN in CAN FD mode |
| `-b` | Send CAN FD frames with bit rate switch (BRS) |
| `-i ID` | CAN identifier (default: 2) |
| `--loop=COUNT` | Send message COUNT times |
| `-p` | Use poll() to wait for buffer space |
| `-q [NUM]` | Quit if NUM wrong sequences are encountered |
| `-r` | Work as receiver |
| `-v` | Be verbose |

Sources: [cansequence.c:57-80]()

### Example Usage

For testing reliability between two CAN interfaces:

1. On the receiver:
   ```
   cansequence -r -v can0
   ```

2. On the sender:
   ```
   cansequence -v can1
   ```

Output from the receiver when sequences are missed:
```
sequence CNT: 0x000123  RX: 0x25  expected: 0x24  missing: 1   skt overflow delta: 0  absolute: 0   hw - skt: 1   incident: 1
```

Sources: [cansequence.c:176-196]()

## Integration with SocketCAN

All analysis and testing tools integrate with the Linux SocketCAN framework, providing a consistent approach to accessing CAN interfaces.

```mermaid
flowchart TD
    subgraph "SocketCAN Kernel Interface"
        socket["CAN_RAW Socket Interface"]
        netdev["CAN Network Devices"]
    end
    
    subgraph "Analysis Tools"
        busload["canbusload\nBus load analysis"]
        fdtest["canfdtest\nBidirectional testing"]
        seqtest["cansequence\nSequential reliability"]
    end
    
    busload -->|socket()| socket
    fdtest -->|socket()| socket
    seqtest -->|socket()| socket
    
    socket -->|bind()| netdev
    netdev -->|recvmsg()| busload
    netdev -->|recvmsg()| fdtest
    netdev -->|recvmsg()| seqtest
    
    busload -->|PF_CAN, SOCK_RAW| socket
    fdtest -->|CAN_RAW_RECV_OWN_MSGS| socket
    seqtest -->|CAN_RAW_FILTER| socket
```

Sources: [canbusload.c:534-550](), [canfdtest.c:554-572](), [cansequence.c:383-397]()

## Summary

The CAN bus analysis and testing tools provided in the linux-can/can-utils package offer a comprehensive set of capabilities for monitoring, testing, and validating CAN network implementations:

- **canbusload**: Monitors real-time bus utilization, helping identify performance issues
- **canfdtest**: Validates bidirectional communication with integrity checking
- **cansequence**: Tests link reliability by detecting frame loss or corruption

These tools work together to provide a complete testing solution for CAN networks, enabling users to verify both functional correctness and performance characteristics of their implementations.

---

# Page: CAN Log Recording and Replay

# CAN Log Recording and Replay

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [asc2log.c](asc2log.c)
- [candump.c](candump.c)
- [canlogserver.c](canlogserver.c)
- [canplayer.c](canplayer.c)
- [log2asc.c](log2asc.c)

</details>



This page documents the tools and processes for recording, replaying, and converting CAN bus data logs in the Linux SocketCAN utilities. These capabilities are essential for debugging, testing, and analyzing CAN networks. For information about monitoring CAN traffic without logging, see [CAN Bus Monitoring](#2.1).

## Log Recording with candump

The primary tool for recording CAN traffic is `candump`, which can capture CAN frames from one or more interfaces and save them to log files while displaying the data on screen (optional).

### Log Recording Options

| Option | Description |
|--------|-------------|
| `-l` | Enable logging to a default file named `candump-YYYY-MM-DD_HHMMSS.log` |
| `-f <filename>` | Specify a custom log filename |
| `-L` | Use log file format on stdout (no fancy output) |
| `-s <level>` | Silent mode level (0: off, 1: animation, 2: silent) |

When logging is enabled with `-l` or `-f`, silent mode is automatically set to level 2 (complete silence) unless overridden.

```bash
# Log all CAN traffic from can0 to a file
candump -l can0

# Log specific IDs (only 0x123) to a custom filename
candump -f mydump.log can0,123:7FF

# Log only error frames
candump -l any,0~0,#FFFFFFFF
```

The log format is a compact representation with timestamps, interface names, and CAN frame data. Each line follows this pattern:

```
(1648652325.743410) can0 123#0102030405060708
```

Sources: [candump.c:136-148](), [candump.c:677-711](), [candump.c:833-845]()

## Log Replay with canplayer

The `canplayer` utility reads log files created by `candump` and transmits the CAN frames to specified CAN interfaces with precise timing control.

### Replay Options

| Option | Description |
|--------|-------------|
| `-I <infile>` | Input file (default: stdin) |
| `-l <num>` | Process input file multiple times (use 'i' for infinite) |
| `-t` | Ignore timestamps (send frames immediately) |
| `-g <ms>` | Gap between frames in milliseconds (default: 1ms) |
| `-s <s>` | Skip gaps in timestamps longer than s seconds |
| `-x` | Disable local loopback of sent frames |
| `-v` | Verbose mode (print sent frames) |

### Interface Assignment

The canplayer tool allows mapping between interfaces in the log file and physical interfaces for replay:

```bash
# Replay frames from can0 log to vcan0
canplayer vcan0=can0 < candump.log

# Replay all frames to the same interfaces they were recorded from
canplayer < candump.log
```

Sources: [canplayer.c:93-122](), [canplayer.c:177-255](), [canplayer.c:429-528]()

## Log File Format Conversion

The can-utils package includes tools for converting between different log file formats to support interoperability with other CAN analysis tools.

### asc2log - Convert ASC to Binary Format

Converts Vector ASC format log files (text-based) to the compact binary format used by candump/canplayer.

```bash
asc2log -I input.asc -O output.log
```

### log2asc - Convert Binary to ASC Format

Converts the compact binary format to Vector ASC format.

```bash
log2asc -I input.log -O output.asc can0
```

Sources: [asc2log.c:76-84](), [log2asc.c:69-80]()

## CAN Log Flow

```mermaid
flowchart TD
    subgraph "Physical Layer"
        canbus["CAN Bus Hardware"]
    end
    
    subgraph "Logging Tools"
        candump["candump\nRecord CAN frames"]
        canplayer["canplayer\nReplay CAN frames"]
        canlogserver["canlogserver\nStream logs over network"]
    end
    
    subgraph "Storage Formats"
        binary_log["Binary Log Format\n(.log files)"]
        asc_log["ASC Log Format\n(.asc files)"]
    end
    
    subgraph "Conversion Tools"
        asc2log["asc2log\nConvert ASC to binary"]
        log2asc["log2asc\nConvert binary to ASC"]
    end
    
    subgraph "Network Layer"
        network_client["Remote Client\n(e.g., nc localhost 28700)"]
    end
    
    canbus -->|"CAN frames"| candump
    candump -->|"Record with timestamps"| binary_log
    binary_log -->|"Read recorded frames"| canplayer
    canplayer -->|"Replay with timing"| canbus
    
    asc_log -->|"Convert"| asc2log
    asc2log -->|"Write"| binary_log
    binary_log -->|"Convert"| log2asc
    log2asc -->|"Write"| asc_log
    
    candump -->|"Stream data"| canlogserver
    canlogserver -->|"TCP/IP connection"| network_client
```

Sources: [candump.c](), [canplayer.c](), [asc2log.c](), [log2asc.c](), [canlogserver.c]()

## Log Format Details

### Binary Log Format (candump)

The native binary format used by candump and canplayer consists of lines with:
1. Timestamp in parentheses: `(1234567890.123456)`
2. Interface name: `can0`
3. CAN frame in hexadecimal: `123#0102030405060708`

For CAN FD frames, the format includes additional flags:
```
(1234567890.123456) can0 123##1112233445566778899AABBCCDDEEFF
```

### ASC Format

Vector ASCII format with a header section followed by timestamped entries:
```
date Fri Mar 10 10:35:44 2023
base hex  timestamps absolute
// version 18.2.0
0.002367 1 390x Rx d 8 17 00 14 00 C0 00 08 00
```

## Remote Logging with canlogserver

The `canlogserver` tool allows streaming CAN logs over a network connection, enabling remote monitoring and analysis.

```bash
# Start server on default port (28700)
canlogserver can0

# Connect from another machine
nc hostname 28700
```

The server streams log data in the same format as candump log files.

Sources: [canlogserver.c:86-107](), [canlogserver.c:174-467]()

## Log Conversion and Replay Architecture

```mermaid
graph TD
    subgraph "Code Components"
        candump_code["candump.c\nsprintframe_canframe()\nfprintf(logfile)"]
        canplayer_code["canplayer.c\nparse_canframe()\nsendto()"]
        log2asc_code["log2asc.c\ncan_asc()\ncanfd_asc()\ncanxl_asc()"]
        asc2log_code["asc2log.c\neval_can()\neval_canfd()\neval_canxl()"]
    end
    
    subgraph "Format Specifications"
        binary_format["Binary Format\n(timestamp) interface ID#data"]
        asc_format["ASC Format\ntime channel ID direction dlc data flags"]
    end
    
    subgraph "File Operations"
        read_log["Read Log File\nfgets()"]
        write_log["Write Log File\nfprintf()"]
        parse_binary["Parse Binary Format\nsscanf()"]
        format_binary["Format to Binary\nsprintf()"]
    end
    
    candump_code -->|"Creates"| write_log
    write_log -->|"Produces"| binary_format
    binary_format -->|"Read by"| read_log
    read_log -->|"Feeds"| canplayer_code
    read_log -->|"Feeds"| log2asc_code
    
    log2asc_code -->|"Converts to"| asc_format
    asc_format -->|"Read by"| asc2log_code
    asc2log_code -->|"Converts to"| binary_format
    
    parse_binary -->|"Extracts"| canplayer_code
    canplayer_code -->|"Sends to CAN"| format_binary
```

Sources: [candump.c:832-845](), [canplayer.c:503-519](), [log2asc.c:82-125](), [asc2log.c:106-115]()

## Usage Examples

### Recording and Replaying

```bash
# Record CAN traffic for 1 minute
candump -l -n 1000 can0

# Replay the recorded traffic
canplayer -v < candump-2023-03-10_123456.log

# Replay to a different interface
canplayer vcan0=can0 < candump-2023-03-10_123456.log

# Replay with 10ms gaps between frames
canplayer -g 10 < candump-2023-03-10_123456.log

# Convert to ASC format for analysis in other tools
log2asc -I candump-2023-03-10_123456.log -O mycan.asc can0
```

### Remote Logging Setup

```bash
# On the logging server
canlogserver can0 can1

# On the client machine
nc logging-server 28700 > remote-candump.log
```

### Format Conversion Workflow

```bash
# Convert third-party ASC file to candump format
asc2log -I third-party.asc -O converted.log

# Replay the converted log
canplayer < converted.log

# Convert back to ASC format after processing
log2asc -I processed.log -O final.asc can0
```

## Supported CAN Frame Types

All log tools support:
- Classic CAN frames (up to 8 bytes)
- CAN FD frames (up to 64 bytes)
- CAN XL frames (up to 2048 bytes)
- Error frames

Sources: [candump.c:757-778](), [canplayer.c:504-511](), [asc2log.c:154-177](), [log2asc.c:82-126]()

---

# Page: Protocol-Specific Utilities

# Protocol-Specific Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [isotprecv.c](isotprecv.c)
- [isotpsend.c](isotpsend.c)
- [isotptun.c](isotptun.c)
- [j1939acd.c](j1939acd.c)
- [j1939cat.c](j1939cat.c)
- [j1939spy.c](j1939spy.c)
- [j1939sr.c](j1939sr.c)

</details>



## Overview

This page documents the utilities available for working with higher-level protocols built on top of the basic CAN bus protocol in the SocketCAN subsystem. While the [Core CAN Utilities](#2) focus on raw CAN frame transmission and reception, the protocol-specific utilities provide functionality for working with protocols that add message segmentation, flow control, addressing, and other features on top of the basic CAN protocol.

The main protocols covered by these utilities are:

1. **ISO-TP (ISO 15765-2)** - Transport protocol that provides message segmentation and flow control, commonly used in automotive diagnostics
2. **SAE J1939** - Higher-level protocol used in commercial vehicles that provides advanced addressing and network management capabilities
3. **ISOBUS FS** - File server protocol based on J1939, used in agricultural and forestry equipment

Sources: [isotpsend.c:1-44](), [isotprecv.c:1-44](), [j1939cat.c:1-18](), [j1939acd.c:1-11]()

## Protocol Stack Architecture

```mermaid
flowchart TD
    subgraph "Protocol Stack"
        direction TB
        app["Application Layer"]
        netl["Network Layer"]
        dll["Data Link Layer"]
        phys["Physical Layer"]
    end

    subgraph "CAN Protocols"
        direction TB
        ip["IP (via isotptun)"]
        j1939["SAE J1939"]
        isobusfs["ISOBUS File Server"]
        isotp["ISO-TP (ISO 15765-2)"]
        canraw["CAN Raw/CAN FD"]
        canphy["CAN Physical Layer"]
    end

    subgraph "Utilities by Protocol"
        direction TB
        isotp_utils["ISO-TP Utilities
        - isotpsend
        - isotprecv 
        - isotptun
        - isotpsniffer
        - isotpdump"]
        
        j1939_utils["J1939 Utilities
        - j1939cat
        - j1939acd
        - j1939spy
        - j1939sr"]

        isobus_utils["ISOBUS Utilities
        - isobusfs-srv
        - isobusfs-cli"]
    end
    
    app --- ip
    app --- isobusfs
    app --- j1939
    
    netl --- isotp
    
    dll --- canraw
    phys --- canphy
    
    ip --- isotp
    isobusfs --- j1939
    j1939 --- canraw
    isotp --- canraw
    canraw --- canphy
    
    isotp -.-> isotp_utils
    j1939 -.-> j1939_utils
    isobusfs -.-> isobus_utils
```

Sources: [isotptun.c:1-49](), [j1939cat.c:1-18](), [j1939acd.c:1-11]()

## ISO-TP Protocol Utilities

ISO-TP (ISO 15765-2) is a transport protocol that sits on top of CAN, allowing the transmission of messages larger than 8 bytes by segmenting them into multiple CAN frames. It also provides flow control mechanisms to ensure reliable delivery.

### ISO-TP Utility Overview

| Utility | Purpose | Key Features |
|---------|---------|--------------|
| isotpsend | Send data using ISO-TP protocol | Supports extended addressing, padding, flow control options |
| isotprecv | Receive data using ISO-TP protocol | Configurable blocksize, flow control parameters |
| isotptun | IP-over-CAN tunneling using ISO-TP | Creates Linux network interface for IP traffic over CAN |
| isotpsniffer | Monitor ISO-TP traffic | Display ISO-TP messages in real-time |
| isotpdump | Capture and analyze ISO-TP traffic | Detailed packet analysis |
| isotpperf | Test ISO-TP performance | Benchmark throughput capabilities |

Sources: [isotpsend.c:1-44](), [isotprecv.c:1-44](), [isotptun.c:1-49]()

### ISO-TP Socket Communication

```mermaid
flowchart TD
    subgraph "ISO-TP Socket Abstraction"
        direction TB
        sock_create["socket(PF_CAN, SOCK_DGRAM, CAN_ISOTP)"]
        sock_opts["setsockopt(SOL_CAN_ISOTP, CAN_ISOTP_OPTS)"]
        sock_bind["bind()"]
        sock_io["send()/recv()"]
    end

    subgraph "ISO-TP Addressing"
        direction TB
        addr["struct sockaddr_can {
            .can_family = AF_CAN,
            .can_addr.tp.tx_id = TX_CAN_ID,
            .can_addr.tp.rx_id = RX_CAN_ID
        }"]
    end

    subgraph "ISO-TP Options"
        direction TB
        opts["struct can_isotp_options {
            .flags
            .frame_txtime
            .ext_address
            .tx_padding
            .rx_padding
        }"]
        
        fc_opts["struct can_isotp_fc_options {
            .bs (blocksize)
            .stmin
            .wftmax
        }"]
    end
    
    sock_create --> sock_opts
    sock_opts --> sock_bind
    sock_bind --> sock_io
    
    addr --> sock_bind
    opts --> sock_opts
    fc_opts --> sock_opts
```

Sources: [isotpsend.c:222-274](), [isotprecv.c:222-251](), [isotptun.c:253-324]()

### isotpsend

The `isotpsend` utility sends data over the CAN bus using the ISO-TP protocol. It can read data from standard input or generate test patterns, and offers various configuration options.

```mermaid
flowchart LR
    subgraph "isotpsend Workflow"
        direction LR
        data["Input Data
        - STDIN
        - Fixed pattern"]
        
        socket["ISO-TP Socket
        Setup"]
        
        config["Configuration
        - CAN IDs
        - Ext. addressing
        - Padding
        - Flow control"]
        
        send["Send Data
        - Single or repeated
        - Optional wait time"]
    end
    
    data --> socket
    config --> socket
    socket --> send
```

Key features:
- Send data from standard input or generate test patterns
- Configure extended addressing, padding, and frame transmission timing
- Set CAN-FD parameters for higher throughput
- Support for broadcast mode (no flow control)
- Support for sending repeated messages with configurable delays

Sources: [isotpsend.c:87-323]()

### isotprecv

The `isotprecv` utility receives data over the CAN bus using the ISO-TP protocol and outputs it to standard output.

```mermaid
flowchart LR
    subgraph "isotprecv Workflow"
        direction LR
        socket["ISO-TP Socket
        Setup"]
        
        config["Configuration
        - CAN IDs
        - Ext. addressing
        - Flow control options
        - Blocksize/timing"]
        
        recv["Receive Data"]
        
        output["Output to
        STDOUT"]
    end
    
    config --> socket
    socket --> recv
    recv --> output
```

Key features:
- Configure flow control parameters (blocksize, minimum separation time)
- Support for extended addressing and padding verification
- Optional looping for continuous reception
- CAN-FD support for high-speed transfers

Sources: [isotprecv.c:83-264]()

### isotptun

The `isotptun` utility creates a virtual network interface (`ctunX`) that tunnels IP traffic over CAN using the ISO-TP protocol, enabling IP communication over a CAN bus.

```mermaid
flowchart TD
    subgraph "isotptun Architecture"
        direction TB
        
        tun["TUN Device
        (ctunX)"]
        
        isotp["ISO-TP Socket"]
        
        can["CAN Bus Interface"]
        
        app["IP Applications"]
    end
    
    app <--> tun
    tun <--> isotp
    isotp <--> can
    
    subgraph "Data Flow"
        direction LR
        eth_frames["Ethernet Frames"]
        isotp_pdus["ISO-TP PDUs"]
        can_frames["CAN Frames"]
    end
    
    eth_frames <--> isotp_pdus
    isotp_pdus <--> can_frames
```

Key features:
- Creates a virtual network interface for IP communication
- Supports point-to-point connections (e.g., `123.123.123.1` to `123.123.123.2`)
- Configurable protocol options (addressing, padding, timing)
- Can operate as a daemon in the background
- Supports CAN FD for higher throughput

Example usage:
```
isotptun -s 7E0 -d 7E8 vcan0
ifconfig ctun0 192.168.7.1 pointopoint 192.168.7.2 up
```

Sources: [isotptun.c:51-413]()

## J1939 Protocol Utilities

SAE J1939 is a higher-level protocol built on CAN that is widely used in commercial vehicles. It provides features like:
- 29-bit extended addressing
- Multi-packet messages
- Network management with address claiming
- Predefined parameter groups (PGNs)

### J1939 Utility Overview

| Utility | Purpose | Key Features |
|---------|---------|--------------|
| j1939cat | Netcat-like tool for J1939 data transfer | File transfer over J1939, with repeat and broadcast options |
| j1939acd | Address claim daemon | Manages the dynamic address assignment process |
| j1939spy | Protocol analyzer for J1939 | Monitors and displays J1939 traffic |
| j1939sr | Send/receive tool for J1939 | General-purpose data exchange over J1939 |

Sources: [j1939cat.c:19-78](), [j1939acd.c:12-32](), [j1939spy.c:12-32](), [j1939sr.c:12-32]()

### J1939 Addressing Model

```mermaid
flowchart TD
    subgraph "J1939 Addressing"
        direction TB
        
        name["NAME (64-bit)
        - Manufacturer Code
        - ECU Instance
        - Function Instance
        - Function
        - Vehicle System
        - Vehicle System Instance
        - Industry Group
        - Arbitrary Address Capable"]
        
        sa["Source Address (8-bit)
        - 0 to 253: Valid addresses
        - 254: Null address
        - 255: Broadcast"]
        
        pgn["Parameter Group Number
        - Reserved
        - Data Page
        - PDU Format
        - PDU Specific (Dest Addr or Group Extension)"]
        
        prio["Priority (3-bit)
        - 0: Highest
        - 7: Lowest"]
    end
    
    subgraph "J1939 Socket API"
        direction TB
        sock["socket(PF_CAN, SOCK_DGRAM, CAN_J1939)"]
        addr["struct sockaddr_can {
            .can_family = AF_CAN,
            .can_addr.j1939.name = NAME,
            .can_addr.j1939.addr = SA,
            .can_addr.j1939.pgn = PGN
        }"]
    end
    
    name --> addr
    sa --> addr
    pgn --> addr
    prio --> addr
    addr --> sock
```

Sources: [j1939acd.c:98-124](), [j1939spy.c:58-70](), [j1939cat.c:53-77]()

### j1939cat

The `j1939cat` utility is a netcat-like tool for transferring data over J1939 networks. It can send files or receive data, with various configuration options.

```mermaid
flowchart TD
    subgraph "j1939cat Components"
        direction TB
        
        priv["struct j1939cat_priv
        - Socket configuration
        - I/O files
        - Addressing
        - Flow control parameters
        - Statistics"]
        
        stats["struct j1939cat_stats
        - Error tracking
        - Packet counters
        - Address information"]
        
        sock["J1939 Socket 
        Setup & Options"]
        
        send["Send Functions
        - File transfer
        - Packet transmission"]
        
        recv["Receive Functions
        - Data collection
        - Error handling"]
    end
    
    priv --> stats
    priv --> sock
    sock --> send
    sock --> recv
```

Key features:
- Send files over J1939 networks
- Receive data from J1939 networks
- Configure priority, source/destination addresses, and names
- Support for broadcast packets
- Configurable transmission parameters
- Error reporting and statistics

Sources: [j1939cat.c:78-781]()

### j1939acd

The `j1939acd` utility is an address claiming daemon for J1939 networks, managing the dynamic address assignment process.

```mermaid
flowchart TD
    subgraph "j1939acd State Machine"
        direction TB
        
        initial["STATE_INITIAL
        Send request for 
        address claims"]
        
        req_sent["STATE_REQ_SENT
        Request sent"]
        
        req_pending["STATE_REQ_PENDING
        Wait 1250ms for
        existing claims"]
        
        operational["STATE_OPERATIONAL
        Address claimed and
        operational"]
    end
    
    initial --> req_sent
    req_sent --> req_pending
    req_pending --> operational
    
    subgraph "Address Selection"
        direction TB
        
        ranges["Address Ranges
        Configure permitted
        address ranges"]
        
        cache["Address Cache
        Remember previously
        used addresses"]
        
        choose["Address Selection Logic
        Find available address
        or contest occupied one"]
    end
    
    ranges --> choose
    cache --> choose
    choose --> req_pending
```

Key features:
- Implements the J1939 address claim procedure
- Configurable address ranges
- Address persistence with cache files
- Name and address conflict resolution
- Dynamic response to network events

Sources: [j1939acd.c:98-642]()

### j1939spy

The `j1939spy` utility is a monitoring tool for J1939 networks, displaying traffic in a human-readable format.

```mermaid
flowchart LR
    subgraph "j1939spy Architecture"
        direction TB
        
        sock["J1939 Socket with
        Optional Filters"]
        
        recv["Message Reception
        with Control Messages"]
        
        parse["Parse Messages and
        Control Data"]
        
        display["Format and Display
        - Timestamps
        - Addresses
        - Priority
        - Data content"]
    end
    
    sock --> recv
    recv --> parse
    parse --> display
```

Key features:
- Filter messages by source address, name, or PGN
- Promiscuous mode for receiving all traffic
- Configurable timestamp formats
- Display source and destination addresses and names
- Show message priorities and data content

Sources: [j1939spy.c:92-295]()

### j1939sr

The `j1939sr` utility is a general-purpose send/receive tool for J1939 communication.

```mermaid
flowchart LR
    subgraph "j1939sr Workflow"
        direction TB
        
        config["Configuration
        - Source/Destination
        - Priority
        - Packet size"]
        
        sock["J1939 Socket Setup"]
        
        poll["Poll for I/O Events"]
        
        stdin["Read from STDIN"]
        
        send["Send to J1939 Network"]
        
        recv["Receive from J1939 Network"]
        
        stdout["Write to STDOUT"]
    end
    
    config --> sock
    sock --> poll
    poll --> stdin
    poll --> recv
    stdin --> send
    recv --> stdout
```

Key features:
- Simple bidirectional data transfer
- Configurable priority
- Support for strict serialization of packets
- Auto-detection of packet size
- Pipe-friendly I/O with standard streams

Sources: [j1939sr.c:89-218]()

## Socket Programming Interface

The protocol-specific utilities share a common socket programming interface provided by the Linux kernel's SocketCAN subsystem. Understanding this interface is key to working with these utilities or developing custom applications.

### ISO-TP Socket Interface

```
// Create an ISO-TP socket
int s = socket(PF_CAN, SOCK_DGRAM, CAN_ISOTP);

// Configure ISO-TP options
struct can_isotp_options opts;
// Set options...
setsockopt(s, SOL_CAN_ISOTP, CAN_ISOTP_OPTS, &opts, sizeof(opts));

// Configure flow control options
struct can_isotp_fc_options fcopts;
// Set flow control options...
setsockopt(s, SOL_CAN_ISOTP, CAN_ISOTP_RECV_FC, &fcopts, sizeof(fcopts));

// Set up addressing
struct sockaddr_can addr = {
    .can_family = AF_CAN,
    .can_ifindex = if_nametoindex("can0"),
    .can_addr.tp.tx_id = 0x7E0,  // Transmit CAN ID
    .can_addr.tp.rx_id = 0x7E8   // Receive CAN ID
};

// Bind socket to address
bind(s, (struct sockaddr *)&addr, sizeof(addr));

// Send/receive data using standard I/O functions
write(s, data, data_size);
read(s, buf, buf_size);
```

Sources: [isotpsend.c:254-287](), [isotprecv.c:222-251]()

### J1939 Socket Interface

```
// Create a J1939 socket
int s = socket(PF_CAN, SOCK_DGRAM, CAN_J1939);

// Configure J1939 filters (optional)
struct j1939_filter filt = {
    .name = NAME,
    .name_mask = NAME_MASK,
    .pgn = PGN,
    .pgn_mask = PGN_MASK,
    .addr = SA,
    .addr_mask = SA_MASK
};
setsockopt(s, SOL_CAN_J1939, SO_J1939_FILTER, &filt, sizeof(filt));

// Set priority (optional)
int priority = 6;
setsockopt(s, SOL_CAN_J1939, SO_J1939_SEND_PRIO, &priority, sizeof(priority));

// Set up addressing
struct sockaddr_can addr = {
    .can_family = AF_CAN,
    .can_ifindex = if_nametoindex("can0"),
    .can_addr.j1939.name = NAME,
    .can_addr.j1939.addr = SA,
    .can_addr.j1939.pgn = PGN
};

// Bind socket to address
bind(s, (struct sockaddr *)&addr, sizeof(addr));

// For destination-specific communication
struct sockaddr_can dest = {
    .can_family = AF_CAN,
    .can_addr.j1939.name = DEST_NAME,
    .can_addr.j1939.addr = DEST_SA,
    .can_addr.j1939.pgn = DEST_PGN
};
connect(s, (struct sockaddr *)&dest, sizeof(dest));

// Send/receive data
send(s, data, data_size, 0);
recv(s, buf, buf_size, 0);
```

Sources: [j1939cat.c:605-677](), [j1939spy.c:142-192](), [j1939acd.c:189-230]()

## Summary

The protocol-specific utilities in the SocketCAN toolset provide a comprehensive set of tools for working with higher-level CAN protocols:

1. **ISO-TP Utilities** - Enable working with the ISO 15765-2 transport protocol, providing message segmentation and flow control for larger data transfers over CAN.

2. **J1939 Utilities** - Support the SAE J1939 protocol used in commercial vehicles, with tools for address management, data transfer, and network monitoring.

These utilities leverage the Linux SocketCAN subsystem's protocol-specific socket interfaces, making it possible to work with these higher-level protocols using familiar socket programming paradigms. The utilities can be used for diagnostics, development, testing, and production environments where CAN-based protocols are employed.

For information about the core CAN utilities that work with raw CAN frames, see the [Core CAN Utilities](#2) page.

---

# Page: ISO-TP Protocol Tools

# ISO-TP Protocol Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bcmserver.c](bcmserver.c)
- [cansniffer.c](cansniffer.c)
- [isotpdump.c](isotpdump.c)
- [isotpperf.c](isotpperf.c)
- [isotprecv.c](isotprecv.c)
- [isotpsend.c](isotpsend.c)
- [isotpserver.c](isotpserver.c)
- [isotpsniffer.c](isotpsniffer.c)
- [isotptun.c](isotptun.c)

</details>



This page documents the ISO-TP (ISO 15765-2) protocol utilities in the can-utils package. These tools enable working with ISO Transport Protocol over CAN bus, which allows transmitting data packets larger than a single CAN frame by segmenting and reassembling with appropriate flow control. ISO-TP is commonly used in automotive diagnostic applications (UDS, OBD-II), ECU reprogramming, and other scenarios requiring transmission of large data blocks over CAN.

## ISO-TP Protocol Overview

ISO-TP (ISO 15765-2) is a transport layer protocol that sits on top of the CAN protocol. It enables the transmission of messages that exceed the 8-byte (Classical CAN) or 64-byte (CAN FD) payload limit of a single CAN frame.

### Protocol Frame Types

ISO-TP defines four types of protocol control information (PCI) frames:

1. **Single Frame (SF)** - For messages that fit in a single CAN frame
2. **First Frame (FF)** - Initial frame of a multi-frame message, containing length information
3. **Consecutive Frame (CF)** - Subsequent frames of a multi-frame message, containing sequence numbers
4. **Flow Control (FC)** - Sent by the receiver to control the flow of CF frames, includes parameters:
   - Block Size (BS) - Number of frames after which a new FC is expected
   - Minimum Separation Time (STmin) - Minimum delay between consecutive frames
   - Flow Status - Continue to send (CTS), wait (WT), or overflow (OVFLW)

### ISO-TP Communication Flow Diagram

```mermaid
sequenceDiagram
    participant Sender as "Sender"
    participant Receiver as "Receiver"
    
    Note over Sender,Receiver: Single Frame Transfer (≤7 bytes)
    Sender->>Receiver: "SF [data payload]"
    
    Note over Sender,Receiver: Multi-Frame Transfer (>7 bytes)
    Sender->>Receiver: "FF [length + first data segment]"
    Receiver->>Sender: "FC [BS, STmin, status]"
    Sender->>Receiver: "CF #0 [data segment]"
    Sender->>Receiver: "CF #1 [data segment]"
    Note over Sender,Receiver: After BS frames...
    Receiver->>Sender: "FC [BS, STmin, status]"
    Sender->>Receiver: "CF #2 [data segment]"
    Sender->>Receiver: "CF #n [last data segment]"
```

Sources: [isotpdump.c:66-67](), [isotpperf.c:257-271]()

## Socket Interface

All ISO-TP tools in can-utils use the Linux SocketCAN framework with the ISO-TP socket address family (`PF_CAN` with `SOCK_DGRAM` and `CAN_ISOTP`). This provides a socket-based API for sending and receiving ISO-TP datagrams.

### Key Socket Options

The ISO-TP tools utilize several socket options to configure protocol behavior:

1. `CAN_ISOTP_OPTS` - Basic protocol options:
   - Addressing modes (standard or extended)
   - Padding configuration
   - Timing parameters

2. `CAN_ISOTP_RECV_FC` - Flow control options:
   - Block size (BS)
   - Minimum separation time (STmin)
   - Maximum wait frames (wftmax)

3. `CAN_ISOTP_LL_OPTS` - Link layer options for CAN FD:
   - MTU size
   - Data length
   - Transmission flags

### ISO-TP Tools Architecture

```mermaid
graph TD
    subgraph "User Space Tools"
        send["isotpsend\n(Send ISO-TP PDUs)"]
        recv["isotprecv\n(Receive ISO-TP PDUs)"]
        dump["isotpdump\n(Analyze raw frames)"]
        sniffer["isotpsniffer\n(Monitor connections)"]
        perf["isotpperf\n(Measure performance)"]
        tun["isotptun\n(IP over ISO-TP)"]
        server["isotpserver\n(TCP bridge)"]
    end
    
    subgraph "Socket Layer"
        isotp_sock["CAN_ISOTP Socket\n(SOCK_DGRAM)"]
        raw_sock["CAN_RAW Socket\n(SOCK_RAW)"]
    end
    
    subgraph "Kernel Space"
        can_core["SocketCAN Core"]
        can_dev["CAN Device Drivers"]
    end
    
    subgraph "External Interfaces"
        tcp["TCP/IP Network"]
        tun_dev["TUN/TAP Device"]
    end
    
    send --> isotp_sock
    recv --> isotp_sock
    sniffer --> isotp_sock
    tun --> isotp_sock
    server --> isotp_sock
    
    dump --> raw_sock
    perf --> raw_sock
    
    isotp_sock --> can_core
    raw_sock --> can_core
    can_core --> can_dev
    
    server --> tcp
    tun --> tun_dev
```

Sources: [isotpsend.c:254-260](), [isotprecv.c:222-228](), [isotptun.c:291-299](), [isotpsniffer.c:275-286]()

## Tools Overview

### Tool Comparison Table

| Tool | Purpose | Socket Type | Input | Output |
|------|---------|-------------|-------|--------|
| isotpsend | Send ISO-TP messages | ISOTP | Hex values from stdin or test data | Raw ISO-TP on CAN |
| isotprecv | Receive ISO-TP messages | ISOTP | Raw ISO-TP on CAN | Hex values to stdout |
| isotpdump | Analyze ISO-TP protocol | RAW | Raw CAN frames | Decoded protocol info |
| isotpsniffer | Monitor ISO-TP connections | ISOTP (two sockets) | Raw ISO-TP on CAN | Formatted hex/ASCII data |
| isotptun | Create IP tunnel over ISO-TP | ISOTP + TUN | IP packets | ISO-TP frames |
| isotpperf | Measure ISO-TP performance | RAW | Raw CAN frames | Performance metrics |
| isotpserver | Bridge TCP/IP with ISO-TP | ISOTP + TCP | ASCII hex TCP messages | ISO-TP frames |

## isotpsend

The `isotpsend` utility sends ISO-TP PDUs (Protocol Data Units) over a CAN interface. It can read data from standard input or generate fixed test patterns.

### Key Features

- Configurable source and destination CAN IDs
- Support for extended addressing mode
- Padding configuration
- CAN FD support
- Flow control options
- Single PDU or looped transmission

### Usage Example

```
isotpsend -s 7E0 -d 7E8 can0
```

This command would set up an ISO-TP socket with:
- Source CAN ID: 0x7E0
- Destination CAN ID: 0x7E8
- Interface: can0

The PDU content is read from standard input as space-separated hex bytes:

```
11 22 33 44 55
```

### Implementation Details

`isotpsend` creates an ISO-TP socket, configures it using socket options, and then writes data to it:

1. Create socket: `socket(PF_CAN, SOCK_DGRAM, CAN_ISOTP)`
2. Set options: `setsockopt(s, SOL_CAN_ISOTP, CAN_ISOTP_OPTS, &opts, sizeof(opts))`
3. Bind to interface: `bind(s, (struct sockaddr *)&addr, sizeof(addr))`
4. Write data: `write(s, buf, buflen)`

Sources: [isotpsend.c:87-323]()

## isotprecv

The `isotprecv` utility receives ISO-TP PDUs and outputs them as hexadecimal values to standard output.

### Key Features

- Configurable source and destination CAN IDs
- Support for extended addressing mode
- Padding configuration
- CAN FD support
- Flow control configuration
- Optional continuous reception (loop mode)

### Usage Example

```
isotprecv -s 7E8 -d 7E0 can0
```

This command would set up an ISO-TP socket with:
- Source CAN ID: 0x7E8 (responses from the ECU)
- Destination CAN ID: 0x7E0 (requests to the ECU)
- Interface: can0

The received PDU content is printed to standard output as space-separated hex bytes.

### Implementation Details

`isotprecv` creates an ISO-TP socket, configures it, and then reads data from it:

1. Create socket: `socket(PF_CAN, SOCK_DGRAM, CAN_ISOTP)`
2. Set options: `setsockopt(s, SOL_CAN_ISOTP, CAN_ISOTP_OPTS, &opts, sizeof(opts))`
3. Set flow control: `setsockopt(s, SOL_CAN_ISOTP, CAN_ISOTP_RECV_FC, &fcopts, sizeof(fcopts))`
4. Bind to interface: `bind(s, (struct sockaddr *)&addr, sizeof(addr))`
5. Read data: `read(s, msg, BUFSIZE)`
6. Print as hex: `printf("%02X ", msg[i])`

Sources: [isotprecv.c:83-264]()

## isotpdump

The `isotpdump` utility monitors CAN traffic and decodes ISO-TP protocol information, providing detailed visibility into ISO-TP communications.

### Key Features

- Raw monitoring of ISO-TP frames
- Detailed protocol analysis
- Frame type identification (SF, FF, CF, FC)
- Timestamp options
- Optional ASCII output
- UDS (Unified Diagnostic Services) protocol decoding

### Usage Example

```
isotpdump -s 7E0 -d 7E8 -c -a can0
```

This command would monitor ISO-TP communication between:
- Source CAN ID: 0x7E0
- Destination CAN ID: 0x7E8
- Interface: can0
- With color output (-c) and ASCII representation (-a)

### Implementation Details

`isotpdump` uses a raw CAN socket to monitor the bus and decode ISO-TP frames:

1. Create socket: `socket(PF_CAN, SOCK_RAW, CAN_RAW)`
2. Enable CAN FD: `setsockopt(s, SOL_CAN_RAW, CAN_RAW_FD_FRAMES, &canfd_on, sizeof(canfd_on))`
3. Set up filters for specific CAN IDs
4. Read frames: `read(s, &frame, sizeof(frame))`
5. Decode PCI (Protocol Control Information): `n_pci = frame.data[ext]`
6. Identify frame type and extract information based on PCI

The tool includes detailed logic for parsing different ISO-TP frame types and displaying the protocol workings.

Sources: [isotpdump.c:45-540]()

## isotpsniffer

The `isotpsniffer` utility monitors ISO-TP connections using the ISO-TP socket API rather than raw frames, providing higher-level visibility into the data being transferred.

### Key Features

- Bidirectional monitoring (two sockets)
- Color coding for traffic direction
- Hex and/or ASCII output format
- Timestamp options
- CAN FD support
- Head option to limit output length

### Usage Example

```
isotpsniffer -s 7E0 -d 7E8 -c -f 3 can0
```

This command would monitor ISO-TP communication between:
- Source CAN ID: 0x7E0
- Destination CAN ID: 0x7E8
- Interface: can0
- With color output (-c) and both hex and ASCII format (-f 3)

### Implementation Details

`isotpsniffer` creates two ISO-TP sockets (one for each direction) and monitors both:

1. Create two sockets: `socket(PF_CAN, SOCK_DGRAM, CAN_ISOTP)`
2. Configure sockets with appropriate options
3. Bind to interface with swapped rx/tx IDs for each socket
4. Use `select()` to monitor both sockets: `select(t+1, &rdfs, NULL, NULL, NULL)`
5. Read data from each socket: `read(s, buffer, 4096)`
6. Format and display the data with direction indicators

Sources: [isotpsniffer.c:45-407]()

## isotptun

The `isotptun` utility creates a Linux tunnel network device that allows IP communication over CAN using ISO-TP as the transport.

### Key Features

- Creates a virtual network interface (e.g., "ctun0")
- Point-to-point IP communication over CAN
- Configurable device name
- CAN FD support
- Extended addressing support
- Can run as a daemon
- Half-duplex option

### Usage Example

```
isotptun -s 7E0 -d 7E8 -n ctun0 can0
```

Then configure the IP interface:

```
ifconfig ctun0 192.168.10.1 pointopoint 192.168.10.2 up
```

### Implementation Details

`isotptun` combines an ISO-TP socket with a TUN device to bridge between IP and CAN:

1. Create ISO-TP socket: `socket(PF_CAN, SOCK_DGRAM, CAN_ISOTP)`
2. Configure socket options
3. Open TUN device: `open("/dev/net/tun", O_RDWR)`
4. Configure TUN interface: `ioctl(t, TUNSETIFF, (void *) &ifr)`
5. Optional: Daemonize with `daemon(0, 0)`
6. Use `select()` to monitor both the TUN and ISO-TP sockets
7. Bridge data between IP and CAN: `read` from one socket, `write` to the other

Sources: [isotptun.c:51-413]()

## isotpperf

The `isotpperf` utility visualizes ISO-TP protocol performance by monitoring transfer progress and calculating throughput.

### Key Features

- Progress bar visualization
- Transfer rate calculation
- Flow control parameter display
- CAN FD capability detection
- Extended addressing support

### Usage Example

```
isotpperf -s 7E0 -d 7E8 can0
```

This command monitors performance of ISO-TP transfers between:
- Source CAN ID: 0x7E0
- Destination CAN ID: 0x7E8
- Interface: can0

### Implementation Details

`isotpperf` uses a raw CAN socket to monitor frames and calculate performance:

1. Create raw CAN socket: `socket(PF_CAN, SOCK_RAW, CAN_RAW)`
2. Enable CAN FD: `setsockopt(s, SOL_CAN_RAW, CAN_RAW_FD_FRAMES, &canfd_on, sizeof(canfd_on))`
3. Set up filters for specific CAN IDs
4. Monitor frames and track progress by counting bytes received
5. Calculate transfer rates based on timestamps: `ioctl(s, SIOCGSTAMP, &tv)`
6. Display visual progress bar and performance metrics

Sources: [isotpperf.c:45-422]()

## isotpserver

The `isotpserver` utility implements a socket server that bridges between TCP/IP and ISO-TP, allowing remote access to ISO-TP services over a network.

### Key Features

- ASCII hex format for TCP messages
- Bidirectional bridging
- Configurable port number
- Multiple client support (via fork)
- CAN FD support
- Full ISO-TP configuration options

### Usage Example

```
isotpserver -l 12345 -s 7E0 -d 7E8 can0
```

This command starts a server on TCP port 12345 that bridges to ISO-TP on can0 with:
- Source CAN ID: 0x7E0
- Destination CAN ID: 0x7E8

Clients can then connect to port 12345 and send/receive ISO-TP messages using the format:
- Send: `<1122334455>` (hex bytes enclosed in angle brackets)
- Receive: `<1122334455>\n` (similar format with newline)

### Implementation Details

`isotpserver` combines a TCP socket with an ISO-TP socket:

1. Create TCP socket: `socket(PF_INET, SOCK_STREAM, 0)`
2. Bind to port and listen for connections
3. On connection, fork a new process: `fork()`
4. In child process:
   a. Create ISO-TP socket: `socket(PF_CAN, SOCK_DGRAM, CAN_ISOTP)`
   b. Configure socket options
   c. Use `select()` to monitor both sockets
   d. Translate between ASCII hex and binary formats
   e. Bridge data between sockets

Sources: [isotpserver.c:60-441]()

## Common Command Line Options

Most ISO-TP tools share common command-line options:

- `-s <can_id>` - Source CAN ID (use 8 digits for extended IDs)
- `-d <can_id>` - Destination CAN ID (use 8 digits for extended IDs)
- `-x <addr>[:<rxaddr>]` - Extended addressing mode
- `-p [tx]:[rx]` - Set and enable tx/rx padding bytes
- `-P <mode>` - Check rx padding (l=length, c=content, a=all)
- `-L <mtu>:<tx_dl>:<tx_flags>` - Link layer options for CAN FD

Tool-specific options provide additional functionality for each utility.

## CAN FD Support

All ISO-TP tools support CAN FD (Flexible Data-rate), which extends Classical CAN with:
- Higher data rates (up to 8 Mbps vs 1 Mbps)
- Larger data payloads (up to 64 bytes per frame vs 8 bytes)

CAN FD support is enabled via:
1. The `-L` option to set link layer parameters
2. Socket options to enable CAN FD frames

This allows for significantly higher throughput when using ISO-TP over CAN FD.

Sources: [isotpsend.c:219-233](), [isotprecv.c:192-200](), [isotpdump.c:314-315](), [isotpsniffer.c:229-232]()

---

# Page: J1939 Protocol Tools

# J1939 Protocol Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [canerrsim.c](canerrsim.c)
- [j1939_vehicle_position/j1939_vehicle_position_cmn.h](j1939_vehicle_position/j1939_vehicle_position_cmn.h)
- [j1939_vehicle_position/j1939_vehicle_position_srv.c](j1939_vehicle_position/j1939_vehicle_position_srv.c)
- [j1939acd.c](j1939acd.c)
- [j1939cat.c](j1939cat.c)
- [j1939spy.c](j1939spy.c)
- [j1939sr.c](j1939sr.c)
- [libj1939.c](libj1939.c)
- [libj1939.h](libj1939.h)
- [testj1939.c](testj1939.c)

</details>



This page documents the utilities for working with the SAE J1939 protocol, which is a higher-layer protocol built on top of CAN bus commonly used in heavy-duty vehicles, agricultural equipment, marine applications, and industrial machinery. For information about other protocol-specific tools like ISO-TP, see [ISO-TP Protocol Tools](#3.1).

## Purpose and Overview

The J1939 protocol tools enable users to interact with J1939 networks through the SocketCAN subsystem. These tools provide functionality for:

- Address claiming and management
- Message monitoring and analysis
- Data transmission and reception
- Protocol testing and debugging
- Specialized services like time/date and vehicle position

```mermaid
flowchart TD
    subgraph "J1939 Protocol Tools"
        j1939acd["j1939acd\nAddress claiming daemon"]
        j1939cat["j1939cat\nNetcat-like tool for J1939"]
        j1939spy["j1939spy\nJ1939 traffic monitoring"]
        j1939sr["j1939sr\nSend/receive utility"]
        testj1939["testj1939\nDemonstration utility"]
    end

    subgraph "J1939 Services"
        td["J1939 TimeDate Service\nj1939-timedate-srv\nj1939-timedate-cli"]
        vp["J1939 Vehicle Position\nj1939-vehicle-position-srv"]
        isobusfs["ISOBUS File System\nisobusfs-srv\nisobusfs-cli"]
    end

    subgraph "Library Support"
        libj1939["libj1939.c/libj1939.h\nJ1939 Support Library"]
    end

    libj1939 --> j1939acd
    libj1939 --> j1939cat
    libj1939 --> j1939spy
    libj1939 --> j1939sr
    libj1939 --> testj1939
    libj1939 --> td
    libj1939 --> vp
    libj1939 --> isobusfs

    subgraph "SocketCAN"
        can_j1939["CAN_J1939 Socket\nPF_CAN, SOCK_DGRAM, CAN_J1939"]
    end

    j1939acd --> can_j1939
    j1939cat --> can_j1939
    j1939spy --> can_j1939
    j1939sr --> can_j1939
    testj1939 --> can_j1939
    td --> can_j1939
    vp --> can_j1939
    isobusfs --> can_j1939
```

Sources: [CMakeLists.txt:67-88](), [libj1939.c:4-11]()

## J1939 Protocol Core Concepts

SAE J1939 defines how electronic control units (ECUs) in a vehicle communicate over CAN. Key concepts include:

- **Source Addresses (SA)**: 8-bit addresses uniquely identifying ECUs (0-253)
- **Parameter Group Numbers (PGN)**: Message identifiers for specific data types
- **NAME**: 64-bit identifier containing manufacturer, function, and instance information
- **Address Claiming**: Process where ECUs negotiate for addresses on the network
- **Transport Protocols**: Methods for sending messages larger than 8 bytes

```mermaid
graph TD
    subgraph "J1939 Message Structure"
        canid["CAN ID (29-bit)"]
        data["Data (8-64 bytes)"]
    end

    subgraph "CAN ID Components"
        prio["Priority\n(3-bit)"]
        pgn["Parameter Group Number\n(18-bit)"]
        sa["Source Address\n(8-bit)"]
    end

    canid --> prio
    canid --> pgn
    canid --> sa

    subgraph "Transport Protocols"
        tp_cmn["Transport Protocol\nFor messages > 8 bytes"]
        tp_dt["Direct Transfer\n(≤ 8 bytes)"]
        tp_bam["Broadcast Announce Mode\n(9-1785 bytes)"]
        tp_cmdt["Connection Mode Data Transfer\n(9-1785 bytes)"]
    end

    tp_cmn --> tp_dt
    tp_cmn --> tp_bam
    tp_cmn --> tp_cmdt
```

Sources: [j1939cat.c:18-27](), [libj1939.h:15-20]()

## Core Tools

The following tools provide essential functionality for working with J1939 networks:

### j1939acd - Address Claiming Daemon

The j1939acd utility handles the J1939 address claiming process, which is essential for establishing communication on a J1939 network.

**Key Features:**
- Manages the address negotiation process for J1939 devices
- Handles address conflicts according to J1939 priority rules
- Maintains address persistence via cache files
- Monitors address claims from other nodes
- Supports configurable source address ranges

**Usage Example:**
```
j1939acd -r 100,80-120 -c /tmp/1122334455667788.jacd 1122334455667788 can0
```

Where:
- `-r` specifies address ranges to use (e.g. 80-120, 100)
- `-c` specifies a cache file to store/restore the source address
- `1122334455667788` is the 64-bit NAME identifier
- `can0` is the CAN interface

Sources: [j1939acd.c:1-642](), [CMakeLists.txt:69-73]()

### j1939cat - NetCat-like Tool for J1939

The j1939cat utility functions similarly to netcat but for J1939 networks, allowing data to be sent and received over the J1939 protocol.

**Key Features:**
- Send and receive data over J1939 networks
- Support for large data transfers using J1939 transport protocols
- Stream data from files or standard input/output
- Configure transmission parameters (priority, repetition, etc.)
- Monitor transport protocol activity with timestamps

**Usage Example:**
```
# Send a file
j1939cat -i some_file_to_send can0:0x80 :0x90,0x12300

# Receive data
j1939cat can0:0x90 -r > /tmp/some_file_to_receive
```

Sources: [j1939cat.c:1-781](), [CMakeLists.txt:69-73]()

### j1939spy - Traffic Monitor

The j1939spy utility monitors J1939 traffic on the network, displaying messages with various formatting options.

**Key Features:**
- Real-time monitoring of J1939 messages
- Filtering by NAME, source address, and PGN
- Timestamp display in various formats (absolute, delta, zero-based)
- Promiscuous mode for seeing all traffic regardless of destination
- Detailed packet information display

**Usage Example:**
```
j1939spy -t can0:0x80
```

Where:
- `-t` enables timestamp display
- `can0:0x80` specifies the interface and source address

```mermaid
sequenceDiagram
    participant User as "User"
    participant j1939spy as "j1939spy"
    participant Socket as "J1939 Socket"
    participant Network as "CAN Network"
    
    User->>j1939spy: "Start with options"
    j1939spy->>Socket: "socket(PF_CAN, SOCK_DGRAM, CAN_J1939)"
    j1939spy->>Socket: "Configure filters/promiscuous mode"
    j1939spy->>Socket: "bind() to interface"
    
    loop Message Reception
        Network->>Socket: "J1939 Message"
        Socket->>j1939spy: "recvfrom()"
        j1939spy->>User: "Display formatted message"
    end
```

Sources: [j1939spy.c:1-296](), [CMakeLists.txt:69-73]()

### j1939sr - Send/Receive Utility

The j1939sr utility provides bidirectional communication for J1939 messages.

**Key Features:**
- Sends and receives J1939 messages
- Supports serialized outgoing packets
- Configurable priority settings
- Stream-oriented interface (stdin/stdout)
- Flexible addressing options

**Usage Example:**
```
j1939sr -v -p 6 can0:0x80,0x12300 0x90
```

Where:
- `-v` enables verbose mode
- `-p 6` sets priority to 6
- `can0:0x80,0x12300` specifies the interface, source address, and PGN
- `0x90` specifies the destination address

Sources: [j1939sr.c:1-220](), [CMakeLists.txt:69-73]()

### testj1939 - Demonstration Tool

The testj1939 utility demonstrates how to use J1939 sockets for communication.

**Key Features:**
- Example implementation for educational purposes
- Demonstrates core socket operations (socket(), bind(), connect(), send(), recv())
- Configurable test parameters
- Echo functionality
- Supports both connected and connectionless modes

**Usage Example:**
```
testj1939 -v -s=8 -c can1:0x80 0x90,0xFF00
```

Where:
- `-v` enables verbose mode
- `-s=8` sets the send data size to 8 bytes
- `-c` enables connect() mode
- `can1:0x80` specifies the interface and source address
- `0x90,0xFF00` specifies the destination address and PGN

Sources: [testj1939.c:1-317](), [CMakeLists.txt:69-73]()

## J1939 Library

The `libj1939` library provides common functionality for J1939 applications, abstracting the complexity of the socket API.

```mermaid
classDiagram
    class libj1939_cmn {
        +int epoll_fd
        +struct epoll_event* epoll_events
        +size_t epoll_events_size
        +struct timespec next_send_time
        +struct timespec last_time
    }
    
    class Functions {
        +libj1939_parse_canaddr()
        +libj1939_str2addr()
        +libj1939_addr2str()
        +libj1939_init_sockaddr_can()
        +libj1939_open_socket()
        +libj1939_bind_socket()
        +libj1939_connect_socket()
        +libj1939_socket_prio()
        +libj1939_set_broadcast()
        +libj1939_add_socket_to_epoll()
        +libj1939_create_epoll()
        +libj1939_prepare_for_events()
    }
```

**Key Components:**

- **Socket Management**: Functions to create, bind, and connect J1939 sockets
- **Address Handling**: Conversion between string representations and internal structures
- **Event Handling**: Integration with epoll for efficient I/O multiplexing
- **Utility Functions**: Helper functions for common J1939 operations

**Usage Example:**
```c
// Open a J1939 socket
int sock = libj1939_open_socket();

// Initialize a sockaddr_can structure for PGN 0x12300
struct sockaddr_can addr;
libj1939_init_sockaddr_can(&addr, 0x12300);

// Parse an address string like "can0:80,12300"
libj1939_parse_canaddr("can0:80,12300", &addr);

// Bind socket to the address
libj1939_bind_socket(sock, &addr);
```

Sources: [libj1939.c:1-457](), [libj1939.h:1-60]()

## Specialized Services

These services provide higher-level functionality built on the J1939 protocol:

### J1939 TimeDate Service

Provides time and date information over the J1939 network.

**Components:**
- **j1939-timedate-srv**: Server that broadcasts time/date information
- **j1939-timedate-cli**: Client that receives time/date information

**Key Features:**
- Synchronizes time between J1939 network devices
- Complies with J1939 time/date message formats
- Configurable transmission parameters

Sources: [CMakeLists.txt:185-208]()

### J1939 Vehicle Position Service

Provides vehicle position information over the J1939 network.

**Components:**
- **j1939-vehicle-position-srv**: Server that broadcasts position information

**Key Features:**
- Integrates with GPS receivers using libgps
- Provides position data in J1939 format
- Supports both J1939 and NMEA 2000 protocols
- Includes additional parameters like dilution of precision

```mermaid
graph TD
    subgraph "Vehicle Position Service"
        srv["j1939-vehicle-position-srv"]
        gps["GPS Receiver\n(via libgps)"]
        pgn1["PGN 65267\nVehicle Position 1"]
        pgn2["PGN 64502\nVehicle Position 2"]
    end
    
    gps --> srv
    srv --> pgn1
    srv --> pgn2
    
    pgn1 --> can["CAN Bus"]
    pgn2 --> can
    
    subgraph "Receivers"
        ecu1["ECU 1"]
        ecu2["ECU 2"]
    end
    
    can --> ecu1
    can --> ecu2
```

Sources: [j1939_vehicle_position/j1939_vehicle_position_cmn.h:1-686](), [j1939_vehicle_position/j1939_vehicle_position_srv.c:1-1000](), [CMakeLists.txt:210-226]()

### ISOBUS File System

Implements a file system service over J1939 for ISOBUS applications.

**Components:**
- **isobusfs-srv**: File system server
- **isobusfs-cli**: File system client

**Key Features:**
- File access over J1939/ISOBUS networks
- Directory hierarchy management
- File transfer operations

Sources: [CMakeLists.txt:133-183]()

## Socket Programming Model

The J1939 tools use the SocketCAN J1939 socket interface to communicate with the CAN network:

```mermaid
graph TD
    app["J1939 Application"]
    socket["Socket API\nsocket(PF_CAN, SOCK_DGRAM, CAN_J1939)"]
    kernel["Linux Kernel\nSocketCAN J1939"]
    can["CAN Device Driver"]
    hw["CAN Hardware"]
    
    app -- "bind()\nconnect()\nsend()/recv()" --> socket
    socket --> kernel
    kernel --> can
    can --> hw
    
    subgraph "Address Components"
        addr["struct sockaddr_can"]
        name["can_addr.j1939.name\n64-bit NAME"]
        pgn["can_addr.j1939.pgn\nParameter Group Number"]
        sa["can_addr.j1939.addr\nSource Address"]
        if["can_ifindex\nCAN Interface Index"]
    end
    
    addr --> name
    addr --> pgn
    addr --> sa
    addr --> if
    
    app -- "Uses" --> addr
```

The tools primarily interact with the J1939 protocol through the following socket operations:

1. **socket(PF_CAN, SOCK_DGRAM, CAN_J1939)**: Creates a J1939 socket
2. **bind()**: Binds the socket to a local address (interface, NAME, source address, PGN)
3. **connect()**: Connects the socket to a remote address (optional)
4. **send()/sendto()**: Sends data through the socket
5. **recv()/recvfrom()**: Receives data from the socket
6. **setsockopt()**: Configures socket options (filters, broadcast, priority, etc.)

**Common Socket Options:**
- `SO_J1939_FILTER`: Sets filters for incoming messages
- `SO_J1939_PROMISC`: Enables promiscuous mode
- `SO_J1939_SEND_PRIO`: Sets the priority for outgoing messages
- `SO_BROADCAST`: Enables broadcasting

Sources: [testj1939.c:169-174](), [j1939cat.c:605-645](), [j1939acd.c:185-229](), [j1939spy.c:143-182]()

## Data Flow Example

This diagram illustrates the data flow when using `j1939cat` to send and receive data:

```mermaid
sequenceDiagram
    participant Sender as "j1939cat (Sender)"
    participant SrcSocket as "Source Socket"
    participant Network as "CAN Network"
    participant DstSocket as "Destination Socket"
    participant Receiver as "j1939cat (Receiver)"
    
    Note over Sender, Receiver: Setup Phase
    Sender->>SrcSocket: socket(PF_CAN, SOCK_DGRAM, CAN_J1939)
    Sender->>SrcSocket: setsockopt(SO_J1939_SEND_PRIO)
    Sender->>SrcSocket: bind(interface, source_addr)
    Sender->>SrcSocket: connect(dest_addr) (optional)
    
    Receiver->>DstSocket: socket(PF_CAN, SOCK_DGRAM, CAN_J1939)
    Receiver->>DstSocket: bind(interface, dest_addr)
    
    Note over Sender, Receiver: Data Transfer Phase
    Sender->>Sender: Read data from file/stdin
    Sender->>SrcSocket: send()/sendto() data
    SrcSocket->>Network: J1939 Message(s)
    
    alt Small Message (≤8 bytes)
        Network->>DstSocket: Direct Transfer
    else Large Message (>8 bytes)
        Network->>DstSocket: Transport Protocol (BAM/CMDT)
    end
    
    DstSocket->>Receiver: recv()/recvfrom() data
    Receiver->>Receiver: Write data to file/stdout
```

Sources: [j1939cat.c:99-541]()

## Conclusion

The J1939 Protocol Tools provide a comprehensive suite of utilities for interacting with J1939 networks through the Linux SocketCAN subsystem. These tools enable developers and system administrators to monitor, debug, and communicate with J1939-based systems, from basic testing to complex application development.

The modular design with a shared library (`libj1939`) promotes code reuse and consistent behavior across all the tools while specialized services extend functionality for specific use cases like time synchronization and position reporting.

---

# Page: Gateway and Bridging Tools

# Gateway and Bridging Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bcmserver.c](bcmserver.c)
- [canbusload.c](canbusload.c)
- [cangw.c](cangw.c)
- [canlogserver.c](canlogserver.c)
- [canplayer.c](canplayer.c)
- [isotpserver.c](isotpserver.c)
- [slcanpty.c](slcanpty.c)

</details>



This page describes the tools provided for bridging CAN networks with other networks (like TCP/IP) and for routing messages between different CAN interfaces. These gateway and bridging tools enable integration of SocketCAN with various network types and protocols, allowing for flexible system architectures and protocol translations.

For information about protocol-specific tools like ISO-TP and J1939 tools, see [ISO-TP Protocol Tools](#3.1) and [J1939 Protocol Tools](#3.2) respectively.

## 1. CAN Gateway Tool (cangw)

The CAN gateway utility `cangw` enables routing of CAN frames between different CAN bus interfaces at the kernel level. It uses the Linux netlink protocol to configure the kernel's CAN gateway module, providing a powerful way to create sophisticated routing setups.

### 1.1 Architecture

The CAN gateway operates directly in the kernel space, facilitating high-performance routing without requiring user-space intervention for each frame.

```mermaid
flowchart LR
    subgraph "User Space"
        cangw["cangw command\nline utility"]
    end
    
    subgraph "Kernel Space"
        netlink["Netlink\nInterface"]
        gwmodule["CAN Gateway\nModule"]
        
        can0["CAN Interface\ncan0"]
        can1["CAN Interface\ncan1"]
        can2["CAN Interface\ncan2"]
    end
    
    cangw --> |"Configure routing\nvia netlink"|netlink
    netlink --> gwmodule
    
    can0 <--> gwmodule
    can1 <--> gwmodule
    can2 <--> gwmodule
    
    can0 --> |"Routed frames\nbased on rules"|can1
    can1 --> |"Routed frames\nbased on rules"|can2
```

Sources: [cangw.c:25-43]()

### 1.2 Key Features

The CAN gateway offers extensive configuration options:

- **Frame filtering**: Filter frames based on CAN IDs and masks
- **Frame modification**: Modify frame properties before forwarding
- **Hop limiting**: Control the number of times a frame can be routed
- **CAN FD support**: Route between Classical CAN and CAN FD buses
- **Checksum calculation**: Automatically calculate checksums in forwarded frames

### 1.3 Command Examples

Adding a new routing rule:

```
cangw -A -s can0 -d vcan0 -f 123:7FF -e
```

This creates a route from can0 to vcan0, forwarding only frames with CAN ID 0x123 and enabling echo.

Deleting a routing rule:

```
cangw -D -s can0 -d vcan0
```

Listing all active routing rules:

```
cangw -L
```

Sources: [cangw.c:220-280]()

## 2. Network Server Tools

SocketCAN includes several utilities that enable interaction between TCP/IP networks and CAN buses. These servers allow remote applications to send and receive CAN frames over network connections.

```mermaid
flowchart TD
    subgraph "TCP/IP Network"
        client1["TCP Client\n(e.g., telnet, nc)"]
        client2["TCP Client\n(Application specific)"]
        client3["TCP Client\n(ISO-TP enabled)"]
    end
    
    subgraph "Server Tools"
        canlogserver["canlogserver\n(Raw CAN frames)"]
        bcmserver["bcmserver\n(Broadcast Manager)"]
        isotpserver["isotpserver\n(ISO-TP Protocol)"]
    end
    
    subgraph "SocketCAN"
        raw["RAW CAN\nSockets"]
        bcm["Broadcast\nManager"]
        isotp["ISO-TP\nProtocol"]
        canbus["CAN Bus\nInterfaces"]
    end
    
    client1 --> canlogserver
    client2 --> bcmserver
    client3 --> isotpserver
    
    canlogserver --> raw
    bcmserver --> bcm
    isotpserver --> isotp
    
    raw --> canbus
    bcm --> canbus
    isotp --> canbus
```

Sources: [canlogserver.c:1-43](), [bcmserver.c:1-109](), [isotpserver.c:1-58]()

### 2.1 CAN Log Server (canlogserver)

`canlogserver` logs CAN frames and makes them available to TCP/IP clients. It establishes a TCP server that clients can connect to for receiving CAN traffic in ASCII-formatted text.

#### Features:

- Supports multiple CAN interfaces simultaneously
- Configurable CAN frame filtering
- Provides timestamp information
- Outputs human-readable frame representation

#### Usage:

```
canlogserver -p 28700 can0 can1
```

This starts a server on port 28700 that logs frames from both can0 and can1 interfaces.

Sources: [canlogserver.c:86-107]()

### 2.2 Broadcast Manager Server (bcmserver)

`bcmserver` provides a TCP/IP gateway to SocketCAN's Broadcast Manager (BCM) functionality, allowing remote clients to configure cyclic transmission and reception of CAN frames.

#### Features:

- Remote control of cyclic transmissions
- Frame content change detection
- ASCII command protocol for easy integration
- Supports both TX and RX paths

#### Example command set:

- `< vcan1 A 1 0 123 8 11 22 33 44 55 66 77 88 >` - Add a cyclic transmission
- `< vcan1 U 0 0 123 3 11 22 33 >` - Update a frame's content
- `< vcan1 D 0 0 123 0 >` - Delete a transmission
- `< vcan1 R 0 0 123 1 FF >` - Configure content change detection

Sources: [bcmserver.c:12-63]()

### 2.3 ISO-TP Server (isotpserver)

`isotpserver` bridges TCP/IP networks with CAN buses using the ISO-TP protocol (ISO 15765-2), which enables the transmission of large data packets over CAN.

#### Features:

- Support for ISO-TP addressing modes (normal, extended)
- Padding configuration
- Flow control options
- CAN FD support via link layer options

#### Usage:

```
isotpserver -l 28700 -s 7E0 -d 7E8 can0
```

Starts a server on port 28700, configuring ISO-TP with source ID 0x7E0 and destination ID 0x7E8 on the can0 interface.

Sources: [isotpserver.c:101-130]()

## 3. Serial Line CAN Bridge (slcanpty)

The `slcanpty` utility creates a pseudoterminal interface for applications that use the SLCAN ASCII protocol (also known as LAWICEL protocol), allowing them to communicate with SocketCAN interfaces.

### 3.1 Architecture

```mermaid
flowchart LR
    subgraph "Applications"
        app["SLCAN-compatible\nApplication"]
    end
    
    subgraph "Bridge Layer"
        slcanpty["slcanpty\nPTY<->SocketCAN\nAdapter"]
        
        subgraph "Interfaces"
            pty["Pseudoterminal\n/dev/pts/N"]
            sockcan["Raw CAN\nSocket"]
        end
    end
    
    subgraph "Kernel"
        cancore["SocketCAN\nCore"]
        canif["CAN Interface\n(e.g., can0)"]
    end
    
    app <--> pty
    pty <--> slcanpty
    slcanpty <--> sockcan
    sockcan <--> cancore
    cancore <--> canif
```

Sources: [slcanpty.c:1-25]()

### 3.2 SLCAN Protocol Commands

`slcanpty` implements the SLCAN protocol, translating between ASCII commands and SocketCAN frames:

| Command | Description | Example |
|---------|-------------|---------|
| `Oxx` | Open channel | `O` |
| `Cxx` | Close channel | `C` |
| `tiiildd..` | Transmit standard frame | `t1230011223344` |
| `Tiiiiiiiildd..` | Transmit extended frame | `T00000123011223344` |
| `riiil` | RTR standard frame | `r12300` |
| `Riiiiiiiil` | RTR extended frame | `R0000012300` |
| `Z0/Z1` | Timestamps off/on | `Z1` |

Sources: [slcanpty.c:52-314]()

### 3.3 Usage

```
slcanpty /dev/ptmx can0
```

This creates a pseudoterminal that SLCAN-compatible applications can connect to for accessing the can0 interface.

Sources: [slcanpty.c:391-407]()

## 4. Integration Example Scenarios

Below are common usage scenarios for these gateway and bridging tools:

### 4.1 Remote CAN Monitoring

```mermaid
flowchart LR
    subgraph "Remote System"
        client["Monitoring\nClient"]
    end
    
    subgraph "Gateway System"
        canlogserver["canlogserver"]
        can["CAN Interface"]
    end
    
    subgraph "CAN Network"
        node1["ECU 1"]
        node2["ECU 2"]
        node3["ECU 3"]
    end
    
    client <--> |"TCP/IP\nNetwork"|canlogserver
    canlogserver --> can
    can <--> node1
    can <--> node2
    can <--> node3
```

Sources: [canlogserver.c:174-467]()

### 4.2 Legacy SLCAN Device Integration

```mermaid
flowchart LR
    subgraph "Legacy System"
        legacy["Legacy Application\n(SLCAN Protocol)"]
    end
    
    subgraph "Modern System"
        slcanpty["slcanpty"]
        socketcan["SocketCAN\nInterface"]
    end
    
    legacy <--> |"SLCAN ASCII\nProtocol"|slcanpty
    slcanpty <--> socketcan
```

Sources: [slcanpty.c:409-532]()

### 4.3 Multi-Bus Routing with Filtering

```mermaid
flowchart TD
    subgraph "CAN Network 1"
        ecu1["Engine ECU"]
        ecu2["Transmission ECU"]
    end
    
    subgraph "Gateway"
        can0["can0"]
        can1["can1"]
        can2["can2"]
        cangw["cangw routing rules"]
    end
    
    subgraph "CAN Network 2"
        diag["Diagnostic System"]
    end
    
    subgraph "CAN Network 3"
        body["Body Control\nModules"]
    end
    
    ecu1 <--> can0
    ecu2 <--> can0
    can0 <--> cangw
    cangw <--> can1
    cangw <--> can2
    can1 <--> diag
    can2 <--> body
```

Sources: [cangw.c:677-1030]()

## 5. Performance Considerations

When implementing gateway and bridging solutions with these tools, consider the following:

- Kernel-based routing (using `cangw`) is more efficient than user-space routing
- For high-throughput applications, dedicated hardware CAN gateways may be required
- TCP/IP bridges introduce additional latency compared to direct CAN communication
- Filter rules should be used to minimize unnecessary traffic forwarding

Sources: [cangw.c:45-63](), [canlogserver.c:45-60]()

---

# Page: Supporting Utilities

# Supporting Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [asc2log.c](asc2log.c)
- [calc-bit-timing/can-calc-bit-timing.c](calc-bit-timing/can-calc-bit-timing.c)
- [calc-bit-timing/compat.h](calc-bit-timing/compat.h)
- [log2asc.c](log2asc.c)
- [slcan_attach.c](slcan_attach.c)
- [slcand.c](slcand.c)

</details>



This page provides detailed information about the support tools in the linux-can/can-utils repository that enhance CAN bus development and usage. These utilities complement the core CAN utilities by providing additional functionality for log file conversion, serial line CAN interfacing, and parameter calculation. For information about core CAN utilities like candump and cansend, see [Core CAN Utilities](#2).

## Log File Conversion Tools

The SocketCAN utilities include tools for converting between different CAN log formats, which is essential for analyzing and processing CAN bus data with various tools.

### CAN Log Format Conversion

Two complementary utilities handle the conversion between human-readable ASC format (used by many commercial CAN tools) and the compact binary format used by SocketCAN:

```mermaid
flowchart LR
    subgraph "Log Formats"
        asc["ASCII Log\n(.asc)"]
        bin["Binary Log\n(.log)"]
    end
    
    subgraph "Conversion Tools"
        asc2log["asc2log"]
        log2asc["log2asc"]
    end
    
    asc -- "convert to binary" --> asc2log
    asc2log -- "creates" --> bin
    bin -- "convert to ASCII" --> log2asc
    log2asc -- "creates" --> asc
    
    candump["candump\n(with -l option)"] -- "creates" --> bin
    bin -- "replay with" --> canplayer["canplayer"]
```

#### asc2log

This utility converts ASC (ASCII) format log files to the more compact binary format used by SocketCAN.

**Usage:**
```
asc2log [options]
  -I <infile>     (default stdin)
  -O <outfile>    (default stdout)
  -d              (disable direction information R/T)
  -v              (verbose)
```

**Example:**
```
asc2log -I candump.asc -O candump.log
```

The tool can handle various ASC formats, including:
- Classic CAN frames
- CAN FD frames
- CAN XL frames
- Error frames

Sources: [asc2log.c:75-84](), [asc2log.c:149-151](), [asc2log.c:257-259](), [asc2log.c:383-385]()

#### log2asc

This utility performs the reverse operation, converting binary log files into human-readable ASC format.

**Usage:**
```
log2asc [options] [can-interfaces]
  -I <infile>     (default stdin)
  -O <outfile>    (default stdout)
  -4              (reduce decimal place to 4 digits)
  -n              (set newline to cr/lf - default lf)
  -f              (use CANFD format also for CAN CC)
  -x              (use CANXL format also for CAN CC/FD)
  -r              (suppress dlc for RTR frames - pre v8.5 tools)
```

**Example:**
```
log2asc -I candump.log -O candump.asc can0
```

Sources: [log2asc.c:68-80](), [log2asc.c:325-366]()

### Log Format Structure

The conversion tools handle several frame types and formats:

| Format | Description | Tools Support |
|--------|-------------|---------------|
| ASC Format | Human-readable text format with timestamps and frame data | Both tools |
| Binary Log | Compact binary format for efficient storage | Both tools |
| CAN Classic | Standard CAN frames with up to 8 bytes of data | Full support |
| CAN FD | Flexible data rate frames with up to 64 bytes | Full support |
| CAN XL | Extended length frames with up to 2048 bytes | Full support |

Sources: [asc2log.c:57-70](), [log2asc.c:57-64]()

## Serial Line CAN (SLCAN) Tools

The SLCAN utilities provide support for using serial devices as CAN interfaces through the serial line CAN protocol.

```mermaid
flowchart TD
    subgraph "Serial Hardware"
        uart["Serial Device\n(UART/USB)"]
    end
    
    subgraph "Kernel Space"
        ldisc["N_SLCAN\nLine Discipline"]
        socketcan["SocketCAN\nSubsystem"]
    end
    
    subgraph "User Space Tools"
        slcan_attach["slcan_attach\n(Configuration/Setup)"]
        slcand["slcand\n(Daemon)"]
        can_utils["CAN Utilities\n(candump, cansend, etc.)"]
    end
    
    uart <--> ldisc
    ldisc <--> socketcan
    socketcan <--> can_utils
    slcan_attach -- "configures" --> uart
    slcan_attach -- "attaches line discipline" --> ldisc
    slcand -- "manages" --> uart
    slcand -- "attaches/maintains" --> ldisc
```

### slcan_attach

This tool configures and attaches a serial device to the SLCAN line discipline, making it available as a CAN network interface.

**Usage:**
```
slcan_attach [options] <tty> [canif-name]
  -o               (send open command 'O\r')
  -l               (send listen only command 'L\r', overrides -o)
  -c               (send close command 'C\r')
  -f               (read status flags with 'F\r' to reset error states)
  -s <speed>       (set CAN speed 0..8)
  -b <btr>         (set bit time register value)
  -d               (only detach line discipline)
  -w               (attach - wait for keypress - detach)
  -n <name>        (assign created netdevice name)
```

**Example:**
```
slcan_attach -o -s6 /dev/ttyUSB0 can0
```

Sources: [slcan_attach.c:58-90](), [slcan_attach.c:211-224]()

### slcand

This daemon provides a persistent service for maintaining a serial line CAN interface. It's especially useful for systems where you need the CAN interface to be automatically managed.

**Usage:**
```
slcand [options] <tty> [canif-name]
  -o               (send open command 'O\r')
  -c               (send close command 'C\r')
  -f               (read status flags with 'F\r' to reset error states)
  -l               (send listen only command 'L\r', overrides -o)
  -s <speed>       (set CAN speed 0..8)
  -S <speed>       (set UART speed in baud)
  -t <type>        (set UART flow control type 'hw' or 'sw')
  -b <btr>         (set bit time register value)
  -F               (stay in foreground; no daemonize)
```

**Example:**
```
slcand -o -c -f -s6 /dev/ttyUSB0 can0
```

**CAN Speed Settings:**

| Speed Option | Bitrate |
|--------------|---------|
| 0 | 10 Kbit/s |
| 1 | 20 Kbit/s |
| 2 | 50 Kbit/s |
| 3 | 100 Kbit/s |
| 4 | 125 Kbit/s |
| 5 | 250 Kbit/s |
| 6 | 500 Kbit/s |
| 7 | 800 Kbit/s |
| 8 | 1000 Kbit/s |

Sources: [slcand.c:73-91](), [slcan_attach.c:72-83]()

### SLCAN Communication Protocol

The serial line CAN protocol uses ASCII commands sent to the serial device:

| Command | Description |
|---------|-------------|
| `O\r` | Open CAN channel |
| `L\r` | Open CAN channel in listen-only mode |
| `C\r` | Close CAN channel |
| `F\r` | Read status flags |
| `S<n>\r` | Set CAN speed (0-8) |
| `s<btr>\r` | Set bit timing registers directly |

Sources: [slcand.c:328-341](), [slcan_attach.c:173-209]()

## CAN Bit Timing Calculation

The `can-calc-bit-timing` utility helps calculate appropriate bit timing parameters for CAN controllers.

```mermaid
flowchart LR
    subgraph "Input Parameters"
        bitrate["Desired Bitrate"]
        sample_point["Sample Point"]
        clock["Controller Clock"]
        controller["Controller Type"]
    end
    
    subgraph "can-calc-bit-timing"
        algorithms["Bit Timing Algorithms"]
        constraints["Controller Constraints"]
        calculator["Parameter Calculator"]
    end
    
    subgraph "Output Parameters"
        prop_seg["Propagation Segment"]
        phase_seg1["Phase Segment 1"]
        phase_seg2["Phase Segment 2"]
        sjw["Sync Jump Width"]
        brp["Bit Rate Prescaler"]
        register_values["Controller Registers"]
    end
    
    bitrate --> calculator
    sample_point --> calculator
    clock --> calculator
    controller --> constraints
    constraints --> calculator
    algorithms --> calculator
    
    calculator --> prop_seg
    calculator --> phase_seg1
    calculator --> phase_seg2
    calculator --> sjw
    calculator --> brp
    calculator --> register_values
```

### can-calc-bit-timing

This utility calculates appropriate bit timing parameters for a wide range of CAN controllers, helping users configure their CAN hardware correctly.

**Usage:**
```
can-calc-bit-timing [options] [<CAN-controller-name>]
  -q              don't print header line
  -v              verbose output, print bit timing const
  -l              list all support CAN controller names
  -b <bitrate>    arbitration bit-rate in bits/sec
  -d <bitrate>    data bit-rate in bits/sec
  -s <samp_pt>    sample-point in one-tenth of a percent
                  or 0 for CIA recommended sample points
  -c <clock>      real CAN system clock in Hz
  --alg <alg>     choose specified algorithm for bit-timing calculation
```

**Example:**
```
can-calc-bit-timing -b 500000 -c 24000000 mcp251x
```

For manual bit timing parameter specification:
```
can-calc-bit-timing --tq 125 --prop-seg 6 --phase-seg1 7 --phase-seg2 2 --sjw 1 --brp 8
```

Sources: [calc-bit-timing/can-calc-bit-timing.c:96-122](), [calc-bit-timing/can-calc-bit-timing.c:1133-1181]()

### Supported Controllers

The utility supports many different CAN controllers, each with specific constraints on bit timing parameters:

| Controller | Description | CAN FD Support |
|------------|-------------|---------------|
| bxcan | STM32 series | No |
| mcp251x | Microchip SPI CAN controllers | No |
| mcp251xfd | Microchip SPI CAN FD controllers | Yes |
| sja1000 | NXP SJA1000 and compatible | No |
| flexcan | NXP FlexCAN | No |
| flexcan-fd | NXP FlexCAN FD | Yes |
| mcan | Bosch M_CAN | Yes |
| ti_hecc | TI HECC CAN | No |
| c_can | Bosch C_CAN | No |
| *and many more* | | |

The tool will provide relevant register values for the selected controller.

Sources: [calc-bit-timing/can-calc-bit-timing.c:287-1097]()

### Bit Timing Algorithms

The calculator offers several algorithm implementations from different kernel versions:

| Algorithm | Description |
|-----------|-------------|
| v6.3 | Latest algorithm (default) |
| v5.19 | Kernel v5.19 algorithm |
| v5.16 | Kernel v5.16 algorithm |
| v4.8 | Kernel v4.8 algorithm |
| v3.18 | Kernel v3.18 algorithm |
| v2.6.31 | Kernel v2.6.31 algorithm |

Sources: [calc-bit-timing/can-calc-bit-timing.c:1185-1212]()

## Integration with Core CAN Utilities

The supporting utilities work together with the core CAN utilities to form a complete ecosystem for CAN development and analysis.

```mermaid
flowchart TD
    subgraph "Physical Layer"
        can_hw["CAN Hardware"]
        serial["Serial Devices"]
    end
    
    subgraph "Kernel Space"
        socketcan["SocketCAN\nKernel Subsystem"]
        slcan_ldisc["SLCAN\nLine Discipline"]
    end
    
    subgraph "Supporting Utilities"
        slcan_tools["SLCAN Tools\nslcan_attach, slcand"]
        log_conv["Log Conversion\nasc2log, log2asc"]
        timing_calc["Bit Timing Calculation\ncan-calc-bit-timing"]
    end
    
    subgraph "Core CAN Utilities"
        monitor["Monitoring Tools\ncandump, cansniffer"]
        transmit["Transmission Tools\ncansend, cangen"]
        playback["Playback Tool\ncanplayer"]
    end
    
    can_hw <--> socketcan
    serial <--> slcan_ldisc
    slcan_ldisc <--> socketcan
    
    slcan_tools -- "configures" --> slcan_ldisc
    timing_calc -- "helps configure" --> can_hw
    
    socketcan <--> monitor
    socketcan <--> transmit
    socketcan <--> playback
    
    monitor -- "generates logs" --> log_conv
    log_conv -- "converts logs for" --> playback
```

Sources: [asc2log.c:1-44](), [log2asc.c:1-44](), [slcan_attach.c:1-44](), [slcand.c:1-44](), [calc-bit-timing/can-calc-bit-timing.c:1-18]()

---

# Page: Log File Conversion

# Log File Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [asc2log.c](asc2log.c)
- [log2asc.c](log2asc.c)

</details>



This page documents the utilities in the linux-can/can-utils repository that convert between different CAN log file formats. These conversion tools are essential for analyzing CAN bus data captured with different tooling ecosystems, sharing logs across different analysis environments, and preparing data for various processing tools.

## Overview

The conversion tools support two primary log formats:

1. **ASC Format** - A human-readable text format commonly used by Vector CANalyzer and other CAN analysis tools
2. **SocketCAN Format** - A compact binary format used by SocketCAN utilities like `candump`

Two main utilities handle conversion between these formats:

1. **asc2log** - Converts ASC format to SocketCAN format
2. **log2asc** - Converts SocketCAN format to ASC format

These utilities fully support Classic CAN, CAN FD, and CAN XL frame formats, along with handling error frames and timestamps of varying precision.

Sources: [asc2log.c:1-963](), [log2asc.c:1-469]()

## Conversion Flow

```mermaid
flowchart LR
    subgraph "External Tools"
        cananalyzer["Vector CANalyzer\nOther ASC-based Tools"]
        customparsers["Custom Analysis Scripts\nand Parsers"]
    end
    
    subgraph "Linux-CAN Utilities"
        direction TB
        candump["candump\n(capture to SocketCAN format)"]
        canplayer["canplayer\n(replay from SocketCAN format)"]
        asc2log["asc2log\n(ASC → SocketCAN)"]
        log2asc["log2asc\n(SocketCAN → ASC)"]
    end
    
    cananalyzer -->|"ASC files (.asc)"| asc2log
    asc2log -->|"SocketCAN files (.log)"| canplayer
    
    candump -->|"SocketCAN files (.log)"| log2asc
    log2asc -->|"ASC files (.asc)"| cananalyzer
    log2asc -->|"ASC files (.asc)"| customparsers
```

Sources: [asc2log.c:45-64](), [log2asc.c:44-64]()

## Supported Log Formats

### ASC Format

ASC (ASCII) format is a human-readable text format with the following characteristics:

- Text-based with timestamp, channel, ID, direction, and data
- Supports varying levels of timestamp precision
- Includes header with base, timestamp type, and date
- Exists in several variants (for Classic CAN, CAN FD, and CAN XL)

#### Classic CAN ASC Format Example
```
0.002367 1 390x Rx d 8 17 00 14 00 C0 00 08 00
```

#### CAN FD ASC Format Example
```
21.671796 CANFD 1 Tx 11 1 0 a 16 00 00 00 00 00 00 00 00 00 00 00 00 00 00 59 c0 100000 214 223040 80000000
```

#### CAN XL ASC Format Example
```
59.171614 CANXL 2 Rx XLFF 984438 4656 432 e0 0 1fe 511 1 1f96 00 00000000 e1 89 e8 c2 b9 6d 5a f1 c5 97 c7 e3 4e f6 bf 12cfbd62
```

Sources: [asc2log.c:149-733](), [log2asc.c:82-295]()

### SocketCAN Format

SocketCAN format is a compact binary format that directly maps to the kernel's CAN frame structures:

- Binary, more space-efficient than ASC format
- Timestamps represented as Linux `struct timeval`
- Directly maps to kernel CAN frame structures
- Three variants based on frame type:
  - `struct can_frame` for Classic CAN (CAN_MTU - 16 bytes)
  - `struct canfd_frame` for CAN FD (CANFD_MTU - 72 bytes)
  - `struct canxl_frame` for CAN XL (CANXL_MTU - 2060 bytes)

Sources: [asc2log.c:86-104](), [log2asc.c:297-311]()

## Frame Type Conversion

The log conversion tools handle three main types of CAN frames:

```mermaid
graph TD
    subgraph "CAN Frame Types"
        direction TB
        classic["Classic CAN\n8 bytes max payload\n11/29-bit IDs"]
        canfd["CAN FD\n64 bytes max payload\nBRS/ESI flags"]
        canxl["CAN XL\n2048 bytes max payload\nSDT/VCID/AF fields"]
    end
    
    subgraph "Frame Conversion"
        direction TB
        asc2log["asc2log.c\nParsing Functions:\neval_can()\neval_canfd()\neval_canxl()"]
        log2asc["log2asc.c\nFormatting Functions:\ncan_asc()\ncanfd_asc()\ncanxl_asc()"]
    end
    
    classic --> asc2log
    canfd --> asc2log
    canxl --> asc2log
    
    asc2log --> classic
    asc2log --> canfd
    asc2log --> canxl
    
    classic --> log2asc
    canfd --> log2asc
    canxl --> log2asc
    
    log2asc --> classic
    log2asc --> canfd
    log2asc --> canxl
```

Sources: [asc2log.c:149-733](), [log2asc.c:82-295]()

## Utility Reference

### asc2log

Converts ASC (ASCII) logfiles to compact SocketCAN format.

#### Usage
```
asc2log [options]
```

#### Options
| Option | Description |
|--------|-------------|
| `-I <infile>` | Input file (default: stdin) |
| `-O <outfile>` | Output file (default: stdout) |
| `-d` | Disable direction information (R/T) |
| `-v` | Verbose mode |

#### Key Functions
- `eval_can()` - Processes classic CAN frames
- `eval_canfd()` - Processes CAN FD frames
- `eval_canxl()` - Processes CAN XL frames with various formats
- `calc_tv()` - Calculates timestamps based on file format
- `get_date()` - Parses date information from ASC files

Sources: [asc2log.c:75-85](), [asc2log.c:836-963]()

### log2asc

Converts compact SocketCAN logfiles to ASC format.

#### Usage
```
log2asc [options] [can-interfaces]
```

#### Options
| Option | Description |
|--------|-------------|
| `-I <infile>` | Input file (default: stdin) |
| `-O <outfile>` | Output file (default: stdout) |
| `-4` | Reduce decimal place to 4 digits |
| `-n` | Set newline to CR/LF (default: LF) |
| `-f` | Use CANFD format also for classic CAN |
| `-x` | Use CANXL format also for CAN CC/FD |
| `-r` | Suppress DLC for RTR frames (for pre v8.5 tools) |

#### Key Functions
- `can_asc()` - Formats classic CAN frames
- `canfd_asc()` - Formats CAN FD frames
- `canxl_asc()` - Formats CAN XL frames with various formats

Sources: [log2asc.c:68-80](), [log2asc.c:313-468]()

## Data Structure Mapping

The following diagram shows how the frame data is mapped between the two formats:

```mermaid
graph TD
    subgraph "ASC Format (Text)"
        ascTimestamp["Timestamp\n(e.g., 0.002367)"]
        ascChannel["Channel\n(e.g., 1)"]
        ascID["CAN ID\n(e.g., 390x)"]
        ascDir["Direction\n(e.g., Rx/Tx)"]
        ascType["Frame Type\n(e.g., d/r)"]
        ascDLC["DLC\n(e.g., 8)"]
        ascData["Data Bytes\n(e.g., 17 00 14...)"]
        ascFlags["Flags\n(for FD/XL only)"]
    end
    
    subgraph "SocketCAN Format (Binary)"
        canTimeval["struct timeval\n(tv_sec, tv_usec)"]
        canInterface["Interface Name\n(e.g., can0)"]
        
        subgraph "Frame Structures"
            canFrame["struct can_frame\n- can_id (with flags)\n- len\n- data[8]"]
            canfdFrame["struct canfd_frame\n- can_id (with flags)\n- flags (BRS, ESI)\n- len\n- data[64]"]
            canxlFrame["struct canxl_frame\n- prio\n- flags\n- sdt\n- af\n- len\n- data[2048]"]
        end
    end
    
    ascTimestamp --> canTimeval
    ascChannel --> canInterface
    ascID --> canFrame
    ascID --> canfdFrame
    ascID --> canxlFrame
    ascDir --> canFrame
    ascDir --> canfdFrame
    ascDir --> canxlFrame
    ascType --> canFrame
    ascDLC --> canFrame
    ascDLC --> canfdFrame
    ascDLC --> canxlFrame
    ascData --> canFrame
    ascData --> canfdFrame
    ascData --> canxlFrame
    ascFlags --> canfdFrame
    ascFlags --> canxlFrame
```

Sources: [asc2log.c:107-115](), [asc2log.c:149-185](), [log2asc.c:82-126](), [log2asc.c:128-185](), [log2asc.c:186-295]()

## Common Use Cases

### Converting Vector CANalyzer Logs to SocketCAN Format

To convert an ASC file from Vector CANalyzer to SocketCAN format for replay with `canplayer`:

```
asc2log -I candata.asc -O candata.log
```

### Converting candump Logs to ASC Format for External Tools

To convert a `candump` log to ASC format for analysis in external tools:

```
log2asc -I candump-log.log -O analysis-data.asc can0 can1
```

Note: The interface names (can0, can1, etc.) must be specified to map the interface numbers in the ASC file.

### Converting Without Direction Information

For some analysis tools that don't use direction information:

```
asc2log -d -I candata.asc -O candata.log
```

### Converting with Different Timestamp Precision

To convert to ASC format with reduced timestamp precision:

```
log2asc -4 -I candump-log.log -O analysis-data.asc can0
```

Sources: [asc2log.c:836-887](), [log2asc.c:313-374]()

## Implementation Details

### Timestamp Handling

Both tools handle timestamps with varying levels of precision:
- 4, 5, or 6 decimal places of precision
- Absolute or relative timestamps
- Date information from the ASC file header

The `calc_tv()` function in `asc2log` adjusts timestamps based on the format and precision of the ASC file:

```c
calc_tv(&tv, &read_tv, date_tvp, timestamps, dplace);
```

Sources: [asc2log.c:117-147](), [log2asc.c:440-450]()

### Frame Type Detection

For ASC to SocketCAN conversion, frame types are detected based on format patterns:
- Classic CAN is detected by the basic timestamp/ID/DLC pattern
- CAN FD has a "CANFD" tag followed by specific fields
- CAN XL has a "CANXL" tag followed by format-specific fields like "XLFF", "FBFF", etc.

For SocketCAN to ASC conversion, frame types are detected by examining the MTU size:
- CAN_MTU (16 bytes) for Classic CAN
- CANFD_MTU (72 bytes) for CAN FD
- CANXL_MTU (2060 bytes) for CAN XL

Sources: [asc2log.c:734-777](), [log2asc.c:434-457]()

## Summary

The log conversion utilities provide a flexible way to work with CAN logs from different ecosystems. They support all major CAN frame types and handle various timestamp formats and precision levels. By converting between ASC and SocketCAN formats, these tools enable interoperability between SocketCAN utilities and external CAN analysis software.

For information about capturing CAN bus traffic to log files, see [CAN Log Recording and Replay](#2.4).

Sources: [asc2log.c:1-43](), [log2asc.c:1-43]()

---

# Page: Serial Line CAN (SLCAN) Tools

# Serial Line CAN (SLCAN) Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [canbusload.c](canbusload.c)
- [cangw.c](cangw.c)
- [slcan_attach.c](slcan_attach.c)
- [slcand.c](slcand.c)
- [slcanpty.c](slcanpty.c)

</details>



## Overview

The Serial Line CAN (SLCAN) tools provide interfaces between standard serial devices and the Linux SocketCAN subsystem. These utilities enable CAN communication over serial connections, allowing users to connect to CAN networks using serial adapters that implement the SLCAN ASCII protocol.

The SLCAN tools consist of three main utilities:
- `slcan_attach`: Basic utility for attaching serial devices to the SLCAN line discipline
- `slcand`: A daemon version of `slcan_attach` for persistent operation
- `slcanpty`: Creates a pseudoterminal for applications using the SLCAN ASCII protocol

These tools bridge the gap between hardware that uses the SLCAN protocol and the Linux kernel's SocketCAN framework, enabling CAN communication through serial interfaces like UART/RS-232 or USB-to-serial converters.

Sources: [slcan_attach.c:1-73](), [slcand.c:1-23](), [slcanpty.c:1-25]()

## SLCAN Protocol Overview

The SLCAN protocol is an ASCII-based protocol that allows CAN frame transmission over serial lines. It uses simple text commands terminated with carriage return (`\r`) characters to control the CAN interface and transmit or receive CAN frames.

### Key Protocol Commands

| Command | Description | Format Example |
|---------|-------------|----------------|
| `O` | Open channel | `O\r` |
| `C` | Close channel | `C\r` |
| `S{n}` | Setup CAN speed (0-8) | `S6\r` (500 kbit/s) |
| `s{btr}` | Setup BTR register | `s0014\r` |
| `L` | Listen-only mode | `L\r` |
| `F` | Read status flags | `F\r` |
| `T{id}{len}{data}` | Transmit standard data frame | `T1FF3112233\r` |
| `t{id}{len}{data}` | Transmit standard data frame | `t1FF3112233\r` |
| `R{id}{len}` | Transmit standard RTR frame | `R1FF3\r` |
| `r{id}{len}` | Transmit standard RTR frame | `r1FF3\r` |

The protocol also includes extended frame formats (using uppercase `T`/`R`) and timestamps.

Sources: [slcanpty.c:48-49](), [slcanpty.c:114-184](), [slcanpty.c:333-344]()

## Architecture and Data Flow

### SLCAN Integration with SocketCAN

```mermaid
flowchart LR
    subgraph "Serial Devices"
        SerialHW["Serial Hardware\nRS-232/USB-Serial"]
    end

    subgraph "Linux Kernel"
        tty["TTY Subsystem"]
        slcan["N_SLCAN\nLine Discipline"]
        socketcan["SocketCAN\nSubsystem"]
    end

    subgraph "SLCAN Tools"
        slcan_attach["slcan_attach\nAttach/Detach utility"]
        slcand["slcand\nDaemon process"]
        slcanpty["slcanpty\nPseudoterminal"]
    end

    subgraph "Applications"
        canutils["CAN Utilities\ncandump, cansend, etc."]
        slcanapps["SLCAN-compatible\nApplications"]
    end

    SerialHW <--> tty
    tty <--> slcan
    slcan <--> socketcan

    slcan_attach --> tty
    slcand --> tty
    slcanpty --> socketcan
    slcanpty <--> slcanapps

    socketcan <--> canutils
```

Sources: [slcan_attach.c:212-215](), [slcand.c:365-370](), [slcanpty.c:471-490]()

### Data Flow Through SLCAN Devices

```mermaid
sequenceDiagram
    participant App as "CAN Application"
    participant SocketCAN as "SocketCAN"
    participant SLCAN as "N_SLCAN Line Discipline"
    participant TTY as "TTY Driver"
    participant Serial as "Serial Hardware"
    participant Device as "CAN Device"

    App->>SocketCAN: CAN frame
    SocketCAN->>SLCAN: CAN frame
    
    SLCAN->>TTY: ASCII SLCAN protocol<br>(e.g., "T1FF3112233\r")
    TTY->>Serial: Serial data
    Serial->>Device: Serial data
    
    Device->>Serial: Serial data
    Serial->>TTY: Serial data
    TTY->>SLCAN: ASCII SLCAN protocol<br>(e.g., "t1A23112233\r")
    
    SLCAN->>SocketCAN: CAN frame
    SocketCAN->>App: CAN frame
```

Sources: [slcanpty.c:52-314](), [slcanpty.c:317-367]()

## SLCAN Tools

### slcan_attach

The `slcan_attach` utility connects a serial line device to the SLCAN line discipline in the kernel. It is a simple, non-daemon tool that performs the attachment operation and optionally sets initial configuration.

#### Key features:

- Attach/detach serial lines to the SLCAN line discipline
- Configure CAN parameters (speed, bit timing)
- Send open, close, or listen-only commands
- Rename the created CAN network interface
- Interactive mode with "wait for keypress" option

#### Usage examples:

```
# Attach ttyUSB0 with 500 kbit/s speed, send open and read flags
slcan_attach -o -f -s6 /dev/ttyUSB0

# Attach, wait for keypress, then detach
slcan_attach -w /dev/ttyUSB0

# Attach with custom interface name
slcan_attach -n can15 /dev/ttyUSB0

# Just detach an already attached interface
slcan_attach -d /dev/ttyUSB0
```

#### Supported CAN bit rates:

| Speed Index | Bit Rate |
|-------------|----------|
| 0 | 10 kbit/s |
| 1 | 20 kbit/s |
| 2 | 50 kbit/s |
| 3 | 100 kbit/s |
| 4 | 125 kbit/s |
| 5 | 250 kbit/s |
| 6 | 500 kbit/s |
| 7 | 800 kbit/s |
| 8 | 1 Mbit/s |

Sources: [slcan_attach.c:58-90](), [slcan_attach.c:92-272]()

### slcand

The `slcand` daemon is similar to `slcan_attach` but runs as a persistent background process. It's designed for production environments where a serial CAN interface needs to be maintained continuously.

#### Key features:

- Runs as a daemon process in the background
- Maintains the SLCAN discipline persistently
- Configurable UART settings (speed, flow control)
- Configurable CAN parameters
- Handles signals and cleanly detaches on termination
- Can rename the created CAN network interface

#### Usage examples:

```
# Start slcand with 500 kbit/s on ttyUSB0, naming the interface "can0"
slcand -o -c -f -s6 /dev/ttyUSB0 can0

# Start with 1Mbit/s and hardware flow control
slcand -o -c -f -s8 -S 115200 -t hw /dev/ttyUSB0 can0

# Stay in foreground (don't daemonize)
slcand -F -o -s6 /dev/ttyUSB0 can0
```

#### UART flow control options:

- Hardware flow control (RTS/CTS): `-t hw`
- Software flow control (XON/XOFF): `-t sw`
- No flow control (default)

Sources: [slcand.c:73-93](), [slcand.c:175-453]()

### slcanpty

The `slcanpty` utility creates a pseudo-terminal (pty) that emulates an SLCAN device, converting between the SLCAN ASCII protocol and SocketCAN frames. This allows applications designed for SLCAN devices to work with any SocketCAN interface.

#### Key features:

- Creates a pseudo-terminal for SLCAN applications
- Connects to any SocketCAN interface 
- Bidirectional translation between SLCAN ASCII protocol and CAN frames
- Supports all SLCAN protocol commands and frame types
- Handles regular and extended CAN frames
- Optional timestamping support

#### Usage examples:

```
# Create a pty connected to can0
slcanpty /dev/ptmx can0

# Create a specific pty device
slcanpty /dev/ptyc0 can0
```

When using `/dev/ptmx`, the tool will create a device in `/dev/pts/N` and print its name.

Sources: [slcanpty.c:391-407](), [slcanpty.c:409-532]()

## SLCAN Tool Comparison

```mermaid
graph TD
    subgraph "SLCAN Tools Functionality"
        direction TB
        
        subgraph "slcan_attach"
            attach1["Basic attachment"]
            attach2["Interactive mode"]
            attach3["One-time configuration"]
            attach4["Manual detachment"]
        end
        
        subgraph "slcand"
            daemon1["Daemon process"]
            daemon2["Persistent operation"]
            daemon3["UART configuration"]
            daemon4["Clean termination"]
        end
        
        subgraph "slcanpty"
            pty1["Pseudoterminal creation"]
            pty2["Protocol translation"]
            pty3["Legacy app support"]
            pty4["No kernel discipline needed"]
        end
    end
```

Sources: [slcan_attach.c:92-272](), [slcand.c:175-453](), [slcanpty.c:409-532]()

## Common Usage Scenarios

### Basic Serial CAN Adapter Setup

For a typical USB-to-CAN adapter that supports SLCAN:

1. Connect the adapter to a USB port
2. Identify the serial device (e.g., `/dev/ttyUSB0`)
3. Use `slcand` to create a persistent interface:
   ```
   sudo slcand -o -c -f -s6 /dev/ttyUSB0 can0
   sudo ip link set up can0
   ```
4. Now you can use standard SocketCAN tools with the `can0` interface

### Supporting Legacy SLCAN Applications

For applications that only work with SLCAN devices and cannot use SocketCAN:

1. Set up your CAN interface (e.g., `can0`)
2. Run `slcanpty` to create a virtual SLCAN device:
   ```
   slcanpty /dev/ptmx can0
   ```
3. Note the created device (e.g., `/dev/pts/3`)
4. Configure your application to use this device

### Temporary Testing Setup

For quick testing without a daemon process:

1. Use `slcan_attach` with the wait option:
   ```
   sudo slcan_attach -w -o -f -s6 /dev/ttyUSB0
   sudo ip link set up slcan0
   ```
2. Perform your tests with SocketCAN tools
3. Press any key to detach the interface when done

Sources: [slcan_attach.c:248-251](), [slcand.c:281-283](), [slcanpty.c:467-468]()

## Troubleshooting

### Common Issues

| Issue | Potential Solutions |
|-------|---------------------|
| `ioctl TIOCSETD: Operation not permitted` | Run the tool with root privileges (sudo) |
| `ioctl SIOCGIFNAME: No such device` | The kernel module `slcan` may not be loaded. Try `modprobe slcan` |
| No data transmission | Check serial port permissions, baud rate, and flow control settings |
| Device disappears after system suspend | Use `slcand` with systemd service to reconnect automatically |
| Errors on high CAN bus load | Increase UART baud rate, some frames might be dropped at low speeds |

### Verifying Proper Operation

To verify your SLCAN setup is working:

1. Check if the interface exists:
   ```
   ip link show
   ```

2. Check the interface statistics:
   ```
   ip -details link show can0
   ```

3. Monitor receive/transmit with `candump`:
   ```
   candump can0
   ```

4. Try sending a test frame:
   ```
   cansend can0 123#DEADBEEF
   ```

Sources: [slcan_attach.c:212-214](), [slcand.c:365-369](), [slcanpty.c:484-490]()

## Conclusion

The SLCAN tools provide a flexible interface between serial devices and the Linux SocketCAN subsystem. Whether you need a simple one-time connection (`slcan_attach`), a persistent daemon (`slcand`), or a virtual SLCAN device for legacy applications (`slcanpty`), these tools offer a comprehensive solution for integrating serial-based CAN adapters into the Linux CAN ecosystem.

For more information about the general SocketCAN framework, see [Overview](#1).

---

# Page: CAN Bit Timing Calculation

# CAN Bit Timing Calculation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [calc-bit-timing/can-calc-bit-timing.c](calc-bit-timing/can-calc-bit-timing.c)
- [calc-bit-timing/compat.h](calc-bit-timing/compat.h)

</details>



## Introduction

The `can-calc-bit-timing` utility provides a mechanism to calculate and verify appropriate bit timing parameters for various CAN controller hardware. Proper bit timing configuration is critical for reliable CAN bus communication, as incorrect settings can lead to communication errors, data corruption, or complete communication failure.

For information about CAN core utilities, see [Core CAN Utilities](#2), and for information about CAN frame structures, see [CAN Frame Structures](#5.2).

Sources: [calc-bit-timing/can-calc-bit-timing.c:1-17]()

## CAN Bit Timing Fundamentals

CAN bit timing consists of multiple segments that define how a single bit is transmitted and sampled on the CAN bus. Understanding these segments is essential for proper CAN network configuration.

### Bit Time Segments

A CAN bit is divided into four key segments:

```mermaid
flowchart LR
    subgraph "CAN Bit Structure"
        direction LR
        sync["Sync_Seg<br>(1 TQ)"] --> prop["Prop_Seg<br>(programmable)"] --> phase1["Phase_Seg1<br>(programmable)"] --> sp{{"Sample<br>Point"}} --> phase2["Phase_Seg2<br>(programmable)"]
    end
    
    %% Annotations
    tseg1["TSEG1 = Prop_Seg + Phase_Seg1"] -.-> prop
    tseg1 -.-> phase1
    tseg2["TSEG2 = Phase_Seg2"] -.-> phase2
    bit["Nominal Bit Time = Sync_Seg + Prop_Seg + Phase_Seg1 + Phase_Seg2<br>= 1 + TSEG1 + TSEG2 (in Time Quanta)"] -.- sync
```

- **Sync_Seg**: Synchronization Segment (fixed at 1 Time Quantum)
- **Prop_Seg**: Propagation Segment (compensates for physical delay times)
- **Phase_Seg1**: Phase Buffer Segment 1 (compensates for edge phase errors)
- **Phase_Seg2**: Phase Buffer Segment 2 (compensates for edge phase errors)
- **Sample Point**: The point at which the bus level is read and interpreted

Sources: [calc-bit-timing/can-calc-bit-timing.c:128-226](), [calc-bit-timing/can-calc-bit-timing.c:1214-1226]()

### Key Bit Timing Parameters

The following parameters are used to configure CAN bit timing:

| Parameter | Description |
|-----------|-------------|
| TQ | Time Quantum - basic time unit for CAN bit timing (in nanoseconds) |
| BRP | Bit Rate Prescaler - divides the system clock to produce the Time Quantum |
| TSEG1 | Time Segment 1 - sum of Prop_Seg and Phase_Seg1 |
| TSEG2 | Time Segment 2 - equivalent to Phase_Seg2 |
| SJW | Synchronization Jump Width - maximum adjustment of bit timing during resynchronization |
| Sample Point | Position where the bus level is sampled (expressed as percentage of bit time) |

Sources: [calc-bit-timing/can-calc-bit-timing.c:31-41](), [calc-bit-timing/can-calc-bit-timing.c:124-126]()

## Calculation Process

The `can-calc-bit-timing` utility calculates optimal bit timing settings based on:
1. Target bitrate
2. Controller clock frequency
3. Desired sample point
4. Controller-specific constraints

```mermaid
flowchart TD
    A["Input Parameters:
    - CAN Controller
    - Target Bitrate
    - Clock Frequency
    - Sample Point"] --> B["Validate Parameters"]
    B --> C["Select Calculation Algorithm"]
    C --> D["Calculate Optimal BRP"]
    D --> E["Calculate TSEG1 & TSEG2"]
    E --> F["Calculate TQ & SJW"]
    F --> G["Validate against Controller Constraints"]
    G -->|"Valid"| H["Output Bit Timing Parameters"]
    G -->|"Invalid"| I["Try Alternative Configuration"]
    I --> D
```

Sources: [calc-bit-timing/can-calc-bit-timing.c:1228-1321](), [calc-bit-timing/can-calc-bit-timing.c:1370-1378]()

## Supported CAN Controllers

The utility supports a wide range of CAN controllers, each with specific timing constraints. For each controller, the tool stores:

- Minimum and maximum values for TSEG1, TSEG2, and SJW
- BRP (Bit Rate Prescaler) range and increment value
- Reference clock frequencies

```mermaid
classDiagram
    class calc_bittiming_const {
        +bittiming_const: struct
        +data_bittiming_const: struct
        +ref_clk[]: struct calc_ref_clk
        +printf_btr(): function
        +printf_data_btr(): function
    }
    
    class can_bittiming_const {
        +name: string
        +tseg1_min: uint
        +tseg1_max: uint
        +tseg2_min: uint
        +tseg2_max: uint
        +sjw_max: uint
        +brp_min: uint
        +brp_max: uint
        +brp_inc: uint
    }
    
    class calc_ref_clk {
        +clk: uint
        +name: string
    }
    
    calc_bittiming_const --> can_bittiming_const
    calc_bittiming_const --> calc_ref_clk
```

Examples of supported controllers include:
- SJA1000
- MCP251x and MCP251xFD
- MCAN (Bosch M_CAN)
- FlexCAN
- Rockchip and Renesas CAN controllers
- Various USB CAN adapters (PCAN, Kvaser, etc.)

Sources: [calc-bit-timing/can-calc-bit-timing.c:287-1098]()

## CIA Recommended Sample Points

The CAN in Automation (CIA) organization provides recommendations for sample points based on bitrate:

| Bitrate Range | Recommended Sample Point |
|---------------|--------------------------|
| > 800 kbit/s  | 75.0% |
| 500-800 kbit/s| 80.0% |
| < 500 kbit/s  | 87.5% |

These recommendations are followed by default when no sample point is specified.

Sources: [calc-bit-timing/can-calc-bit-timing.c:1214-1226]()

## Bit Timing Algorithms

The utility includes multiple bit timing calculation algorithms from different Linux kernel versions:

| Algorithm | Description |
|-----------|-------------|
| v6.3 | Default algorithm from Linux kernel 6.3 |
| v5.19 | Algorithm from Linux kernel 5.19 |
| v5.16 | Algorithm from Linux kernel 5.16 |
| v4.8 | Algorithm from Linux kernel 4.8 |
| v3.18 | Algorithm from Linux kernel 3.18 |
| v2.6.31 | Legacy algorithm from kernel 2.6.31 |

Newer algorithms generally provide better bit timing calculations with lower error rates.

Sources: [calc-bit-timing/can-calc-bit-timing.c:1132-1184](), [calc-bit-timing/can-calc-bit-timing.c:1185-1212]()

## Command-Line Usage

The utility provides a command-line interface with several options for specifying bit timing parameters:

```
can-calc-bit-timing [options] [<CAN-controller-name>]
```

### Common Options

| Option | Description |
|--------|-------------|
| `-q` | Don't print header line |
| `-v` | Verbose output, print bit timing constants |
| `-l` | List all supported CAN controller names |
| `-b <bitrate>` | Arbitration bit-rate in bits/sec |
| `-d <bitrate>` | Data bit-rate in bits/sec (for CAN FD) |
| `-s <samp_pt>` | Sample-point in one-tenth of a percent (875 = 87.5%) |
| `-c <clock>` | Real CAN system clock in Hz |
| `--alg <alg>` | Choose specific algorithm for bit-timing calculation |

### Advanced Timing Parameters

For direct parameter specification:

| Option | Description |
|--------|-------------|
| `--tq` | Time quantum in ns |
| `--prop-seg` | Propagation segment in TQs |
| `--phase-seg1` | Phase buffer segment 1 in TQs |
| `--phase-seg2` | Phase buffer segment 2 in TQs |
| `--sjw` | Synchronization jump width in TQs |
| `--brp` | Bit-rate prescaler |
| `--tseg1` | Time segment 1 = prop-seg + phase-seg1 |
| `--tseg2` | Time segment 2 = phase-seg2 |

Sources: [calc-bit-timing/can-calc-bit-timing.c:96-122](), [calc-bit-timing/can-calc-bit-timing.c:1455-1622]()

## Output Format

The utility provides a detailed output of bit timing parameters:

```
Bit timing parameters for <controller> with <clock> MHz ref clock [...] using algo '<algorithm>'
 
 nominal                                  real  Bitrt    nom   real   SampP
 Bitrate TQ[ns] PrS PhS1 PhS2 SJW BRP  Bitrate  Error  SampP  SampP   Error  <controller-specific>
 <values calculated for each parameter>
```

Additionally, controller-specific register values may be displayed to assist with direct hardware configuration.

Sources: [calc-bit-timing/can-calc-bit-timing.c:1248-1321]()

## Controller-Specific Register Formats

For many controllers, the utility can output register values in the correct format for direct hardware configuration:

| Controller | Register Format Function |
|------------|--------------------------|
| SJA1000 | `printf_btr_sja1000` - Outputs BTR0 and BTR1 registers |
| MCP251x | `printf_btr_mcp251x` - Outputs CNF1, CNF2, and CNF3 registers |
| Bosch M_CAN | `printf_btr_mcan` - Outputs NBTP register |
| FlexCAN | `printf_btr_flexcan` - Outputs CAN_CTRL register |
| Renesas R-Car | `printf_btr_rcar_can` - Outputs CiBCR register |
| STM32 bxCAN | `printf_btr_bxcan` - Outputs CAN_BTR register |

Sources: [calc-bit-timing/can-calc-bit-timing.c:124-285]()

## Common Bitrates

The utility includes predefined sets of common bitrates for both standard CAN and CAN FD:

### Standard CAN Bitrates
1000000, 800000, 666666, 500000, 250000, 125000, 100000, 83333, 50000, 33333, 20000, 10000

### CAN FD Data Bitrates
12000000, 10000000, 8000000, 5000000, 4000000, 2000000, 1000000, 800000, 500000, 250000, 125000, 100000

Sources: [calc-bit-timing/can-calc-bit-timing.c:1100-1130]()

## Internal Implementation Details

The utility is based on the Linux kernel's CAN bit timing calculation code, adapted for user-space execution. It includes:

1. Structures to model CAN controller constraints
2. Multiple calculation algorithms from different kernel versions
3. Support for both standard CAN and CAN FD bit timing
4. Hardware-specific output formatters

```mermaid
flowchart TD
    A["main()"] --> B["Parse Command-Line Options"]
    B --> C["Select CAN Controller"]
    C --> D["Load Controller Constraints"]
    D --> E["Select Algorithm"]
    E --> F["Calculate Bit Timing"]
    F --> G["Print Results"]
    
    subgraph "Controller Selection"
        C1["List Controllers<br>do_list()"] -.-> C
        C2["Find Controller<br>do_calc()"] -.-> C
    end
    
    subgraph "Calculation Algorithms"
        E1["v6.3 (default)"] -.-> E
        E2["v5.19"] -.-> E
        E3["v5.16"] -.-> E
        E4["v4.8"] -.-> E
        E5["v3.18"] -.-> E
        E6["v2.6.31"] -.-> E
    end
    
    subgraph "Result Processing"
        G1["Format Controller Register Values"] -.-> G
        G2["Calculate Error Percentages"] -.-> G
        G3["Display Human-Readable Results"] -.-> G
    end
```

Sources: [calc-bit-timing/can-calc-bit-timing.c:1386-1622](), [calc-bit-timing/compat.h:14-127]()

## Summary

The `can-calc-bit-timing` utility is an essential tool for CAN bus configuration, allowing users to:

1. Calculate optimal bit timing parameters for specific CAN controllers
2. Verify existing configurations for compatibility
3. Generate controller-specific register values
4. Support both standard CAN and CAN FD configurations

By ensuring correct bit timing configuration, the tool helps prevent communication errors and ensures reliable operation of CAN networks.

---

# Page: Developer Resources

# Developer Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/linux/can.h](include/linux/can.h)
- [include/linux/can/j1939.h](include/linux/can/j1939.h)
- [include/linux/can/netlink.h](include/linux/can/netlink.h)
- [lib.c](lib.c)
- [lib.h](lib.h)

</details>



This page provides essential information for developers who want to understand, modify, or extend the CAN utilities in the linux-can/can-utils repository. It serves as a central reference for the core libraries, data structures, and programming patterns used throughout the codebase.

For build system details, see [Build System](#1.1). For installation instructions, see [Installation](#1.2).

## Library Architecture

The CAN utilities are built on a common set of libraries that handle frame parsing, formatting, and socket communications. These libraries provide a consistent foundation for the various utility applications.

### Core Library Structure

```mermaid
graph TD
    subgraph "Core Libraries"
        lib["lib.c/lib.h<br>CAN Frame Parsing/Formatting"]
        libj1939["libj1939.c/libj1939.h<br>J1939 Protocol Support"]
    end
    
    subgraph "User Applications"
        basic["Basic CAN Utilities<br>(candump, cansend, etc.)"]
        j1939["J1939 Utilities<br>(j1939cat, j1939spy, etc.)"]
        isotp["ISO-TP Utilities<br>(isotpsend, isotprecv, etc.)"]
    end
    
    lib --> basic
    lib --> isotp
    lib --> libj1939
    libj1939 --> j1939
```

Sources: [lib.c](), [lib.h]()

### Frame Processing Flow

```mermaid
flowchart LR
    subgraph "Frame Processing"
        direction TB
        parse["parse_canframe()<br>ASCII to CAN struct"] --> process["CAN Frame Processing"]
        process --> format["snprintf_canframe()<br>CAN struct to ASCII"]
    end
    
    subgraph "Socket Layer"
        direction TB
        socket["Socket API"] --> send["send()"]
        recv["recv()"] --> socket
    end
    
    format --> send
    recv --> parse
```

Sources: [lib.c:157-309](), [lib.c:311-433]()

## Key Data Structures

The CAN utilities work with several key data structures that represent CAN frames in different formats. Understanding these structures is essential for developers working with the codebase.

### CAN Frame Structures

```mermaid
classDiagram
    class can_frame {
        canid_t can_id
        __u8 len
        __u8 __pad
        __u8 __res0
        __u8 len8_dlc
        __u8 data[8]
    }
    
    class canfd_frame {
        canid_t can_id
        __u8 len
        __u8 flags
        __u8 __res0
        __u8 __res1
        __u8 data[64]
    }
    
    class canxl_frame {
        canid_t prio
        __u8 flags
        __u8 sdt
        __u16 len
        __u32 af
        __u8 data[2048]
    }
    
    class cu_t {
        +struct can_frame cc
        +struct canfd_frame fd
        +struct canxl_frame xl
    }
    
    cu_t o-- can_frame
    cu_t o-- canfd_frame
    cu_t o-- canxl_frame
```

Sources: [include/linux/can.h:120-134](), [include/linux/can.h:173-180](), [include/linux/can.h:213-220](), [lib.h:60-64]()

### CAN Frame Types Comparison

| Type | Max Data Length | Header Size | Total Frame Size | Flags |
|------|----------------|-------------|-----------------|-------|
| Classical CAN | 8 bytes | 4 bytes | 16 bytes | RTR, EFF, ERR |
| CAN FD | 64 bytes | 8 bytes | 72 bytes | BRS, ESI, FDF |
| CAN XL | 2048 bytes | 12 bytes | 2060 bytes | XLF, SEC, RRS |

Sources: [include/linux/can.h:89-105](), [include/linux/can.h:160-162](), [include/linux/can.h:193-195]()

## Frame Parsing and Formatting

The library provides functions for converting between ASCII string representations and binary CAN frame structures. These functions are central to many of the CAN utilities.

### Frame Parsing Functions

| Function | Purpose | Input Format | Return Value |
|----------|---------|--------------|--------------|
| `parse_canframe()` | Convert ASCII to CAN frame structure | `"123#11.22.33"` or `"123##112233"` or `"45123#81:00:12345678#11.22.33"` | Frame size (CAN_MTU, CANFD_MTU, or CANXL_MTU) |
| `snprintf_canframe()` | Convert CAN frame to ASCII | CAN frame in `cu_t` | Length of formatted string |
| `snprintf_long_canframe()` | Format CAN frame with additional details | CAN frame in `cu_t` + view options | Length of formatted string |
| `snprintf_can_error_frame()` | Format error frame details | Error frame | Length of formatted string |

Sources: [lib.c:157-309](), [lib.c:311-433](), [lib.c:435-658](), [lib.c:821-878]()

### ASCII CAN Frame Format Examples

| Frame Type | ASCII Format | Description |
|------------|--------------|------------|
| Classical CAN | `123#1122334455667788` | Standard ID, 8 bytes data |
| Classical CAN | `12345678#1122334455667788` | Extended ID, 8 bytes data |
| Classical CAN with RTR | `123#R` | RTR frame, no data |
| Classical CAN with DLC | `123#1122334455667788_E` | 8 bytes data with DLC=14 |
| CAN FD | `123##11122334455667788` | CAN FD frame with flags=1 |
| CAN XL | `45123#81:00:12345678#11223344` | CAN XL frame with VCID=0x45, PRIO=0x123 |

Sources: [lib.h:112-172](), [lib.h:182-202]()

## Programming with SocketCAN

SocketCAN provides a socket-based API for CAN communication. This section covers the key aspects of programming with the SocketCAN interface.

### Socket Communication Flow

```mermaid
sequenceDiagram
    participant App as "CAN Application"
    participant Socket as "Socket API"
    participant Driver as "CAN Driver"
    participant Interface as "CAN Interface"
    
    App->>Socket: socket(PF_CAN, SOCK_RAW, CAN_RAW)
    App->>Socket: bind(sockfd, &addr, sizeof(addr))
    
    App->>Socket: send(sockfd, &frame, sizeof(frame), 0)
    Socket->>Driver: Write CAN frame
    Driver->>Interface: Transmit on bus
    
    Interface->>Driver: Receive from bus
    Driver->>Socket: Read CAN frame
    Socket->>App: recv(sockfd, &frame, sizeof(frame), 0)
```

Sources: [include/linux/can.h:230-237](), [include/linux/can.h:255-281]()

### Socket Protocol Types

| Protocol | Constant | Description | Use Case |
|----------|----------|-------------|----------|
| CAN_RAW | 1 | Raw CAN frame access | Basic frame transmission/reception |
| CAN_BCM | 2 | Broadcast Manager | Cyclic transmission, content filtering |
| CAN_ISOTP | 6 | ISO 15765-2 Transport Protocol | Multi-frame messaging |
| CAN_J1939 | 7 | SAE J1939 | Heavy-duty vehicle networking |

Sources: [include/linux/can.h:230-237]()

## Working with CAN Identifiers

CAN identifiers are a fundamental part of CAN communication. Understanding their structure and manipulation is important for developers.

### CAN Identifier Structure

```mermaid
graph TD
    subgraph "CAN Identifier (32 bits)"
        direction LR
        eff["EFF Flag<br>bit 31"] --> rtr["RTR Flag<br>bit 30"]
        rtr --> err["ERR Flag<br>bit 29"]
        err --> eid["Extended ID<br>bits 0-28"]
    end
    
    subgraph "CAN SFF (11 bits)"
        sff["Standard ID<br>bits 0-10"]
    end
    
    subgraph "CAN EFF (29 bits)"
        eff_id["Extended ID<br>bits 0-28"]
    end
    
    subgraph "CAN XL Priority (11 bits + VCID)"
        prio["Priority<br>bits 0-10"] --> vcid["VCID<br>8 bits in separate field"]
    end
```

Sources: [include/linux/can.h:55-64](), [include/linux/can.h:198-200]()

### CAN Identifier Flags and Masks

| Constant | Value | Purpose |
|----------|-------|---------|
| CAN_EFF_FLAG | 0x80000000 | Extended Frame Format flag |
| CAN_RTR_FLAG | 0x40000000 | Remote Transmission Request flag |
| CAN_ERR_FLAG | 0x20000000 | Error Message Frame flag |
| CAN_SFF_MASK | 0x000007FF | Standard Frame Format mask (11 bits) |
| CAN_EFF_MASK | 0x1FFFFFFF | Extended Frame Format mask (29 bits) |
| CANXL_PRIO_MASK | 0x000007FF | CAN XL priority mask (11 bits) |

Sources: [include/linux/can.h:55-64]()

## Error Handling

Error handling is an important aspect of CAN programming. The SocketCAN utilities provide support for detecting and reporting various error conditions.

### Error Classes and Types

```mermaid
graph TD
    subgraph "Error Classes"
        direction LR
        tx_timeout["tx-timeout"]
        lost_arb["lost-arbitration"]
        ctrl_prob["controller-problem"]
        proto_viol["protocol-violation"]
        transceiver["transceiver-status"]
        no_ack["no-acknowledgement"]
        bus_off["bus-off"]
        bus_error["bus-error"]
        restart["restarted-after-bus-off"]
        counter["error-counter-tx-rx"]
    end
    
    subgraph "Controller Problems"
        direction LR
        rx_overflow["rx-overflow"]
        tx_overflow["tx-overflow"]
        rx_warning["rx-error-warning"]
        tx_warning["tx-error-warning"]
        rx_passive["rx-error-passive"]
        tx_passive["tx-error-passive"]
        back_active["back-to-error-active"]
    end
    
    ctrl_prob --> rx_overflow
    ctrl_prob --> tx_overflow
    ctrl_prob --> rx_warning
    ctrl_prob --> tx_warning
    ctrl_prob --> rx_passive
    ctrl_prob --> tx_passive
    ctrl_prob --> back_active
```

Sources: [lib.c:660-671](), [lib.c:673-681]()

## J1939 Protocol Support

The SocketCAN utilities include support for the SAE J1939 protocol, which is commonly used in heavy-duty vehicles.

### J1939 Addressing

```mermaid
graph TD
    subgraph "J1939 Address Components"
        direction LR
        pgn["PGN<br>Parameter Group Number"] --> pf["PF<br>PDU Format"]
        pgn --> ps["PS<br>PDU Specific"]
        pgn --> dp["DP<br>Data Page"]
        
        name["NAME<br>64-bit Identifier"] --> id["Identity Number<br>21 bits"]
        name --> mfr["Manufacturer Code<br>11 bits"]
        name --> function["Function<br>8 bits"]
        name --> instance["Function Instance<br>5 bits"]
    end
```

Sources: [include/linux/can/j1939.h:30-39](), [include/linux/can/j1939.h:47-60]()

### J1939 Socket Options

| Option | Purpose |
|--------|---------|
| SO_J1939_FILTER | Set message filters |
| SO_J1939_PROMISC | Set/clear promiscuous mode |
| SO_J1939_SEND_PRIO | Set priority for outgoing messages |
| SO_J1939_ERRQUEUE | Access error queue |

Sources: [include/linux/can/j1939.h:62-69]()

## Best Practices for CAN Development

Based on the design patterns in the linux-can/can-utils codebase, here are some recommended best practices for CAN development:

1. **Use Common Library Functions**: Leverage the functions in `lib.c`/`lib.h` for parsing and formatting CAN frames
2. **Handle Multiple Frame Types**: Design your code to handle Classical CAN, CAN FD, and CAN XL frames using the `cu_t` union
3. **Check Return Values**: Always check the return values of functions like `parse_canframe()` for error conditions
4. **Use Appropriate Socket Type**: Choose the right socket type (RAW, BCM, ISOTP, J1939) based on your application needs
5. **Handle Errors Gracefully**: Use error frames to detect and handle bus errors appropriately

Sources: [lib.c](), [lib.h]()

## Contributing to the Project

When contributing to the CAN utilities project, follow these guidelines:

1. **Maintain Compatibility**: Ensure backward compatibility with existing APIs
2. **Follow Coding Style**: Match the existing coding style in the repository
3. **Add Tests**: Test your changes with different CAN frame types and edge cases
4. **Update Documentation**: Provide clear documentation for new features or changes
5. **Submit Pull Requests**: Submit your changes via pull requests to the [GitHub repository](https://github.com/linux-can/can-utils)

## Further Resources

For more detailed information on specific topics, refer to these wiki sections:

- [Core Library Functions](#5.1) - Detailed documentation of individual library functions
- [CAN Frame Structures](#5.2) - In-depth explanation of CAN frame structures
- [Socket Programming with SocketCAN](#5.3) - Comprehensive guide to socket programming

External resources:
- Linux Kernel CAN Documentation: `/Documentation/networking/can.rst` in the Linux kernel source
- SocketCAN Mailing List: linux-can@vger.kernel.org

---

# Page: Core Library Functions

# Core Library Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib.c](lib.c)
- [lib.h](lib.h)

</details>



The core library functions in the linux-can/can-utils project provide essential utilities for CAN frame parsing, formatting, and manipulation. These functions form the foundation for all the command-line utilities in the repository, offering a consistent interface for handling different CAN frame types (Classical CAN, CAN FD, and CAN XL) and enabling conversion between text and binary representations.

For information about the socket programming interface with SocketCAN, see [Socket Programming with SocketCAN](#5.3). For details about the CAN frame structures, refer to [CAN Frame Structures](#5.2).

## Function Overview and Relationships

The core library functions are defined in `lib.c` and declared in `lib.h`. These functions are broadly categorized into several functional groups that work together to provide the foundation for CAN utilities.

```mermaid
graph TD
    subgraph "Core Library"
        lib["lib.c/lib.h"]
    end
    
    subgraph "Frame Parsing and Formatting"
        parse["parse_canframe()\nASCII to binary"]
        sprint["snprintf_canframe()\nCompact format"]
        sprintlong["snprintf_long_canframe()\nHuman-readable format"]
        sprinterr["snprintf_can_error_frame()\nError frame format"]
    end
    
    subgraph "Helper Functions"
        dlc["CAN FD DLC Conversion\ncan_fd_dlc2len()\ncan_fd_len2dlc()"]
        hex["Hex Conversion\nasc2nibble()\nhexstring2data()"]
        time["Time Utilities\ntimespec_diff_ms()\ntimespec_add_ms()"]
    end
    
    subgraph "CAN Utilities"
        candump["candump\nMonitoring"]
        cansend["cansend\nTransmission"]
        cangen["cangen\nFrame Generation"]
        cansniffer["cansniffer\nData Visualization"]
        isotp["ISO-TP Tools"]
        j1939["J1939 Tools"]
    end
    
    lib --> parse
    lib --> sprint
    lib --> sprintlong
    lib --> sprinterr
    lib --> dlc
    lib --> hex
    lib --> time
    
    parse --> candump
    parse --> cansend
    parse --> cangen
    parse --> isotp
    parse --> j1939
    
    sprint --> candump
    sprint --> cansniffer
    
    sprintlong --> cansniffer
    sprintlong --> candump
    
    sprinterr --> candump
    
    dlc --> cangen
    dlc --> isotp
    
    hex --> cansend
    hex --> j1939
    
    time --> candump
    time --> canplayer["canplayer\nLog Replay"]
```

Sources: [lib.c:1-896](), [lib.h:1-261]()

## CAN Frame Union

The library uses a union structure `cu_t` to provide a unified interface for handling different types of CAN frames. This allows functions to work with any frame type through a consistent API.

```mermaid
classDiagram
    class cu_t {
        +struct can_frame cc
        +struct canfd_frame fd
        +struct canxl_frame xl
    }
    
    class "can_frame" {
        +canid_t can_id
        +__u8 len
        +__u8 len8_dlc
        +__u8 data[8]
    }
    
    class "canfd_frame" {
        +canid_t can_id
        +__u8 len
        +__u8 flags
        +__u8 data[64]
    }
    
    class "canxl_frame" {
        +canid_t prio
        +__u8 flags
        +__u8 sdt
        +__u32 af
        +__u16 len
        +__u8 data[2048]
    }
    
    cu_t *-- "can_frame"
    cu_t *-- "canfd_frame"
    cu_t *-- "canxl_frame"
```

Sources: [lib.h:59-64]()

## Frame Parsing Function

The `parse_canframe` function converts ASCII text representations of CAN frames into their binary form stored in the `cu_t` union. It provides a consistent parsing interface for all the different CAN frame formats.

### Function Signature

```c
int parse_canframe(char *cs, cu_t *cu);
```

- **Parameters**:
  - `cs`: Input ASCII string representing a CAN frame
  - `cu`: Output CAN frame structure (union of different CAN frame types)
- **Return value**: Frame MTU size (CAN_MTU, CANFD_MTU, or CANXL_MTU) on success, 0 on error

### Supported Input Formats

| Frame Type | Format Example | Description |
|------------|----------------|-------------|
| Classical CAN | `123#1122334455667788` | Standard ID (0x123), 8 bytes of data |
| Classical CAN | `12345678#1122334455667788` | Extended ID (0x12345678), 8 bytes of data |
| Classical CAN RTR | `123#R` | Standard ID, RTR frame, no data |
| Classical CAN RTR | `123#R8` | Standard ID, RTR frame, length 8 (no actual data) |
| Classical CAN + DLC | `123#1122334455667788_E` | Standard ID, 8 bytes, raw DLC = 14 |
| CAN FD | `123##0112233` | Standard ID, flags=0, 3 bytes of data |
| CAN FD | `123##1112233` | Standard ID, flags=CANFD_BRS, 3 bytes of data |
| CAN XL | `45123#81:00:12345678#11223344` | VCID=0x45, PRIO=0x123, flags=0x81, sdt=0x00, af=0x12345678, 4 bytes of data |

Sources: [lib.c:157-309](), [lib.h:111-179]()

## Frame Processing Flow

The following diagram illustrates the flow of data through the parsing and formatting functions:

```mermaid
flowchart LR
    InputASCII["ASCII Input\ne.g. '123#1122'"] --> parse_canframe
    
    parse_canframe --> CU["CU Union\n(Binary Frame)"]
    
    CU --> snprintf_canframe --> CompactASCII["Compact ASCII\ne.g. '123#1122'"]
    CU --> snprintf_long_canframe --> VerboseASCII["Verbose ASCII\ne.g. '  123  [2]  11 22'"]
    CU --> snprintf_can_error_frame --> ErrorASCII["Error Description\ne.g. 'tx-timeout,bus-off'"]
    
    subgraph "parse_canframe Processing"
        ParseID["Parse CAN ID"] --> ParseType["Determine Frame Type\n(CC/FD/XL)"]
        ParseType --> ParseFlags["Parse Flags\n(for CAN FD/XL)"]
        ParseFlags --> ParseData["Parse Data Bytes"]
    end
```

Sources: [lib.c:157-309](), [lib.c:311-433](), [lib.c:435-658](), [lib.c:660-878]()

## Frame Formatting Functions

### Compact Format Function

The `snprintf_canframe` function converts a CAN frame structure to a compact ASCII representation.

```c
int snprintf_canframe(char *buf, size_t size, cu_t *cu, int sep);
```

- **Parameters**:
  - `buf`: Output buffer for the ASCII representation
  - `size`: Size of the output buffer
  - `cu`: Input CAN frame structure
  - `sep`: Flag to indicate whether to separate data bytes with periods
- **Return value**: Number of characters written (excluding null terminator)

Sources: [lib.c:311-433](), [lib.h:181-203]()

### Human-Readable Format Function

The `snprintf_long_canframe` function creates a more verbose, human-readable representation of a CAN frame.

```c
int snprintf_long_canframe(char *buf, size_t size, cu_t *cu, int view);
```

- **Parameters**:
  - `buf`: Output buffer for the ASCII representation
  - `size`: Size of the output buffer
  - `cu`: Input CAN frame structure
  - `view`: Formatting options (bit flags)
- **Return value**: Number of characters written (excluding null terminator)

The `view` parameter can include the following flags:
- `CANLIB_VIEW_ASCII`: Include ASCII representation of data
- `CANLIB_VIEW_BINARY`: Use binary instead of hexadecimal for data
- `CANLIB_VIEW_SWAP`: Swap byte order (little endian)
- `CANLIB_VIEW_ERROR`: Show error details for error frames
- `CANLIB_VIEW_INDENT_SFF`: Indent Standard Frame Format (SFF) CAN IDs
- `CANLIB_VIEW_LEN8_DLC`: Show raw DLC for 8-byte Classical CAN frames

Sources: [lib.c:435-658](), [lib.h:205-237]()

### Error Frame Formatting Function

The `snprintf_can_error_frame` function creates a human-readable representation of CAN error frames.

```c
int snprintf_can_error_frame(char *buf, size_t len, const struct canfd_frame *cf, const char *sep);
```

- **Parameters**:
  - `buf`: Output buffer for the ASCII representation
  - `len`: Size of the output buffer
  - `cf`: Input CAN frame structure (must have CAN_ERR_FLAG set)
  - `sep`: Separator string between error classes (default is comma)
- **Return value**: Number of characters written (excluding null terminator)

Sources: [lib.c:660-878](), [lib.h:239-241]()

## Helper Functions

### Data Length Code Functions

CAN FD introduces a non-linear mapping between Data Length Code (DLC) and actual data length. These functions convert between the two:

```c
unsigned char can_fd_dlc2len(unsigned char dlc);
unsigned char can_fd_len2dlc(unsigned char len);
```

| DLC | Data Length |
|-----|-------------|
| 0-8 | 0-8 bytes   |
| 9   | 12 bytes    |
| 10  | 16 bytes    |
| 11  | 20 bytes    |
| 12  | 24 bytes    |
| 13  | 32 bytes    |
| 14  | 48 bytes    |
| 15  | 64 bytes    |

Sources: [lib.c:86-113](), [lib.h:78-81]()

### Hex String Conversion Functions

These functions convert between ASCII hex characters/strings and binary data:

```c
unsigned char asc2nibble(char c);
int hexstring2data(char *arg, unsigned char *data, int maxdlen);
```

- `asc2nibble`: Converts a single ASCII hex character (0-9, A-F, a-f) to its 4-bit value
- `hexstring2data`: Converts an ASCII hex string to binary data

Sources: [lib.c:115-155](), [lib.h:83-109]()

### Time Utility Functions

These functions help with time calculations, especially useful for CAN frame timestamps:

```c
int64_t timespec_diff_ms(struct timespec *ts1, struct timespec *ts2);
void timespec_add_ms(struct timespec *ts, uint64_t milliseconds);
```

- `timespec_diff_ms`: Calculates the difference between two timespec structures in milliseconds
- `timespec_add_ms`: Adds a specified number of milliseconds to a timespec structure

Sources: [lib.c:881-896](), [lib.h:245-259]()

## Error Handling

The library provides comprehensive error handling for CAN error frames. Error frames are identified by the `CAN_ERR_FLAG` bit in the CAN ID and can represent various error conditions:

| Error Class | Description |
|-------------|-------------|
| `tx-timeout` | Transmit timeout |
| `lost-arbitration` | Lost arbitration during transmission |
| `controller-problem` | Controller issues (overflow, error warnings) |
| `protocol-violation` | CAN protocol violations |
| `transceiver-status` | Transceiver status changes |
| `no-acknowledgement-on-tx` | No acknowledgment received |
| `bus-off` | Controller went bus-off |
| `bus-error` | Bus error detected |
| `restarted-after-bus-off` | Controller restarted |
| `error-counter-tx-rx` | Error counter values changed |

Sources: [lib.c:660-732]()

## Function Usage Examples

### Parsing a CAN Frame

```c
cu_t frame;
char *input = "123#1122334455667788";
int nbytes = parse_canframe(input, &frame);
if (nbytes == CAN_MTU) {
    // Successfully parsed a Classical CAN frame
} else if (nbytes == CANFD_MTU) {
    // Successfully parsed a CAN FD frame
} else if (nbytes == CANXL_MTU) {
    // Successfully parsed a CAN XL frame
} else {
    // Error in parsing
}
```

### Formatting a CAN Frame

```c
char buf[100];
cu_t frame;
// Assuming frame is already populated

// Compact format
int len = snprintf_canframe(buf, sizeof(buf), &frame, 0);

// Human-readable format
len = snprintf_long_canframe(buf, sizeof(buf), &frame, CANLIB_VIEW_ASCII);

// Error frame format (if applicable)
if (frame.fd.can_id & CAN_ERR_FLAG) {
    len = snprintf_can_error_frame(buf, sizeof(buf), &frame.fd, ",");
}
```

## Conclusion

The core library functions provide the essential foundation for all the CAN utilities in the linux-can/can-utils repository. They handle the parsing and formatting of different CAN frame types, allowing the utilities to focus on their specific functionality rather than the details of CAN frame handling. This modular approach promotes code reuse and ensures consistent behavior across all the utilities.

---

# Page: CAN Frame Structures

# CAN Frame Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/linux/can.h](include/linux/can.h)
- [include/linux/can/j1939.h](include/linux/can/j1939.h)
- [include/linux/can/netlink.h](include/linux/can/netlink.h)
- [lib.c](lib.c)
- [lib.h](lib.h)

</details>



This page provides a detailed technical overview of the CAN frame structures used within the SocketCAN utilities. These data structures form the foundation for representing, processing, and exchanging CAN bus messages in the SocketCAN subsystem. For information about socket programming using these structures, see [Socket Programming with SocketCAN](#5.3).

## Overview of CAN Frame Types

The linux-can/can-utils repository supports three main types of CAN frames, each representing a different version of the CAN protocol:

1. **Classical CAN frames** (CAN 2.0B) - Limited to 8 bytes of payload
2. **CAN FD frames** (Flexible Data rate) - Supports up to 64 bytes of payload 
3. **CAN XL frames** (Extended Length) - Supports up to 2048 bytes of payload

Each frame type is represented by a specific structure, with a common union type (`cu_t`) provided to handle all of them in a unified way.

```mermaid
graph TD
    subgraph "CAN Frame Types"
        cc["Classical CAN\n(struct can_frame)\n8 bytes max"]
        fd["CAN FD\n(struct canfd_frame)\n64 bytes max"]
        xl["CAN XL\n(struct canxl_frame)\n2048 bytes max"]
    end
    
    common["CAN Frame Union\n(cu_t)"]
    common --> cc
    common --> fd
    common --> xl
```

Sources: [include/linux/can.h:108-134](), [include/linux/can.h:164-180](), [include/linux/can.h:202-220](), [lib.h:59-64]()

## Common Frame Fields and Identifiers

All CAN frame types share some common concepts, particularly in how they identify messages:

### CAN Identifiers and Flags

The CAN identifier (`can_id`) field in Classical CAN and CAN FD frames is a 32-bit value that contains:

- The actual CAN ID (11 or 29 bits)
- Flag bits to indicate frame properties

```mermaid
graph LR
    subgraph "canid_t (32-bit)"
        id["CAN ID (11 or 29 bits)"]
        err["ERR (bit 29)"]
        rtr["RTR (bit 30)"]
        eff["EFF (bit 31)"]
    end
```

The flag bits have the following meanings:

| Flag | Hex Value | Description |
|------|-----------|-------------|
| CAN_EFF_FLAG | 0x80000000 | Extended Frame Format (29-bit identifier vs 11-bit) |
| CAN_RTR_FLAG | 0x40000000 | Remote Transmission Request (no data) |
| CAN_ERR_FLAG | 0x20000000 | Error message frame |

CAN ID masks are provided to extract the actual identifier from the combined ID+flags field:

| Mask | Hex Value | Description |
|------|-----------|-------------|
| CAN_SFF_MASK | 0x000007FF | Standard Frame Format (11-bit) |
| CAN_EFF_MASK | 0x1FFFFFFF | Extended Frame Format (29-bit) |

Sources: [include/linux/can.h:55-64](), [include/linux/can.h:67-74]()

## Classical CAN Frame Structure

The Classical CAN frame structure (`struct can_frame`) represents traditional CAN 2.0B messages.

```mermaid
classDiagram
    class can_frame {
        canid_t can_id
        __u8 len
        __u8 __pad
        __u8 __res0
        __u8 len8_dlc
        __u8 data[8]
    }
```

| Field | Description |
|-------|-------------|
| `can_id` | 32-bit CAN identifier + EFF/RTR/ERR flags |
| `len` | Payload length in bytes (0-8) |
| `len8_dlc` | Optional DLC value (9-15) when payload length is 8 bytes |
| `data` | CAN frame payload (up to 8 bytes) |

Note: The field `can_dlc` is deprecated but maintained for compatibility as a union with `len`.

### Data Length Code (DLC)

In Classical CAN, the DLC is normally equal to the actual data length (0-8). However, there's an extension when the payload is 8 bytes:

- When `len` is 8, the optional `len8_dlc` field can contain values 9-15 to indicate special DLC values.
- This requires the `CAN_CTRLMODE_CC_LEN8_DLC` flag to be enabled in the CAN driver.

Sources: [include/linux/can.h:108-134](), [include/linux/can.h:89-92](), [lib.c:85-113]()

## CAN FD Frame Structure

The CAN FD frame structure (`struct canfd_frame`) represents Flexible Data Rate messages, which support larger payloads and higher data rates.

```mermaid
classDiagram
    class canfd_frame {
        canid_t can_id
        __u8 len
        __u8 flags
        __u8 __res0
        __u8 __res1
        __u8 data[64]
    }
```

| Field | Description |
|-------|-------------|
| `can_id` | 32-bit CAN identifier + EFF/RTR/ERR flags |
| `len` | Payload length in bytes (0-64) |
| `flags` | Additional flags for CAN FD |
| `data` | CAN FD frame payload (up to 64 bytes) |

### CAN FD Flags

The `flags` field in a CAN FD frame can contain:

| Flag | Hex Value | Description |
|------|-----------|-------------|
| CANFD_BRS | 0x01 | Bit Rate Switch (second bitrate for payload) |
| CANFD_ESI | 0x02 | Error State Indicator of the transmitting node |
| CANFD_FDF | 0x04 | Mark CAN FD for dual use of struct canfd_frame |

The CANFD_FDF flag is important as it distinguishes CAN FD frames from Classical CAN frames when both use the same structure.

### CAN FD DLC Mapping

CAN FD uses a non-linear mapping between DLC values and actual data length:

| DLC | Data length |
|-----|-------------|
| 0-8 | 0-8 bytes (same as Classical CAN) |
| 9 | 12 bytes |
| 10 | 16 bytes |
| 11 | 20 bytes |
| 12 | 24 bytes |
| 13 | 32 bytes |
| 14 | 48 bytes |
| 15 | 64 bytes |

The utility functions `can_fd_dlc2len()` and `can_fd_len2dlc()` handle this conversion.

Sources: [include/linux/can.h:164-180](), [include/linux/can.h:160-162](), [include/linux/can.h:94-96](), [lib.c:85-113]()

## CAN XL Frame Structure

The CAN XL frame structure (`struct canxl_frame`) represents Extended Length messages, supporting much larger payloads (up to 2048 bytes).

```mermaid
classDiagram
    class canxl_frame {
        canid_t prio
        __u8 flags
        __u8 sdt
        __u16 len
        __u32 af
        __u8 data[2048]
    }
```

| Field | Description |
|-------|-------------|
| `prio` | 11-bit arbitration priority + optional 8-bit VCID |
| `flags` | Additional flags for CAN XL |
| `sdt` | Service Data Unit (SDU) type |
| `len` | Frame payload length in bytes (1-2048) |
| `af` | Acceptance field (32 bits) |
| `data` | CAN XL frame payload (up to 2048 bytes) |

### CAN XL Flags

The `flags` field in a CAN XL frame must always include the CANXL_XLF bit and can contain:

| Flag | Hex Value | Description |
|------|-----------|-------------|
| CANXL_XLF | 0x80 | Mandatory CAN XL frame flag (must always be set!) |
| CANXL_SEC | 0x01 | Simple Extended Content (security/segmentation) |
| CANXL_RRS | 0x02 | Remote Request Substitution |

Note that the CANXL_XLF flag is crucial - it must always be set to indicate a valid CAN XL frame.

### VCID in CAN XL

The 8-bit Virtual CAN network ID (VCID) is optionally placed in the `prio` element:

```mermaid
graph LR
    subgraph "prio field (32-bit)"
        vcid["VCID (8 bits at offset 16)"]
        prio_bits["Priority (11 bits)"]
        reserved["Reserved bits"]
    end
```

| Constant | Value | Description |
|----------|-------|-------------|
| CANXL_VCID_OFFSET | 16 | Bit offset of VCID in prio element |
| CANXL_VCID_MASK | 0xFF0000 | Mask to extract VCID from prio |
| CANXL_PRIO_MASK | 0x7FF | Mask to extract priority bits |

Sources: [include/linux/can.h:202-220](), [include/linux/can.h:193-195](), [include/linux/can.h:198-200](), [include/linux/can.h:98-106]()

## CAN Frame Union

To handle all three frame types in a unified way, the library provides a union called `cu_t`:

```c
typedef union {
    struct can_frame cc;
    struct canfd_frame fd;
    struct canxl_frame xl;
} cu_t;
```

This union allows functions to work with all frame types through a single interface. The actual frame type is determined by examining the flags:

1. If `xl.flags & CANXL_XLF` is set, it's a CAN XL frame
2. Otherwise, if `fd.flags` is non-zero, it's a CAN FD frame
3. Otherwise, it's a Classical CAN frame

```mermaid
flowchart TD
    start["CAN Frame (cu_t)"] --> check_xl{"xl.flags & CANXL_XLF?"}
    check_xl -->|"Yes"| xl["Process as CAN XL"]
    check_xl -->|"No"| check_fd{"fd.flags != 0?"}
    check_fd -->|"Yes"| fd["Process as CAN FD"]
    check_fd -->|"No"| cc["Process as Classical CAN"]
```

Sources: [lib.h:59-64](), [lib.c:315-323](), [lib.c:497-501]()

## Frame Size Constants

The SocketCAN system defines constants for the maximum sizes of different frame types:

| Constant | Value | Description |
|----------|-------|-------------|
| CAN_MTU | sizeof(struct can_frame) | Size of a Classical CAN frame |
| CANFD_MTU | sizeof(struct canfd_frame) | Size of a CAN FD frame |
| CANXL_MTU | sizeof(struct canxl_frame) | Size of a CAN XL frame |

These constants are used by functions to determine the appropriate structure size when sending or receiving frames.

Sources: [include/linux/can.h:222-227]()

## Utility Functions for CAN Frames

The library provides several utility functions for working with CAN frames:

### Parsing and Formatting

- `parse_canframe()` - Parses an ASCII string representation into a CAN frame structure
- `snprintf_canframe()` - Formats a CAN frame as a compact ASCII string
- `snprintf_long_canframe()` - Formats a CAN frame in a more readable format

These functions handle all three frame types and automatically detect which type is being used.

```mermaid
flowchart LR
    subgraph "String Representations"
        ascii_str["ASCII String\n123#1122334455667788"]
        compact["Compact Format\n123#1122334455667788"]
        long["Long Format\n123   [8]  11 22 33 44 55 66 77 88"]
    end
    
    subgraph "Frame Structures"
        frame["CAN Frame (cu_t)"]
    end
    
    ascii_str -->|"parse_canframe()"| frame
    frame -->|"snprintf_canframe()"| compact
    frame -->|"snprintf_long_canframe()"| long
```

### DLC Conversion

- `can_fd_dlc2len()` - Converts a DLC value to actual data length
- `can_fd_len2dlc()` - Converts a data length to the appropriate DLC value

These functions handle the non-linear mapping between DLC and data length for CAN FD frames.

Sources: [lib.h:111-203](), [lib.h:214-237](), [lib.c:157-309](), [lib.c:311-658](), [lib.c:90-113]()

## CAN Frame String Formats

The library supports several string representations for CAN frames:

### Compact Format

Examples:
- `123#1122334455667788` - Standard CAN ID with 8 bytes of data
- `12345678#11.22.33.44.55.66.77.88` - Extended CAN ID with 8 bytes of data (period-separated)
- `123##11122` - CAN FD frame with flags 0x1 and 3 bytes of data
- `45123#81:00:12345678#11223344.556677` - CAN XL frame 

### Long Format

Examples:
- `123   [8]  11 22 33 44 55 66 77 88` - Classical CAN frame
- `12345678  [03]  11 22 33` - CAN FD frame 
- `123 [0003] (45|81:00:12345678) 11 22 33` - CAN XL frame

This format is more human-readable and includes additional formatting for better visualization.

Sources: [lib.h:145-179](), [lib.h:225-237]()

## Error Frames

CAN also supports error frames, which are identified by the CAN_ERR_FLAG bit in the can_id field. These frames contain information about errors detected on the CAN bus.

The error frame handling is implemented in `snprintf_can_error_frame()` and supports various error classes:

| Error Class | Description |
|-------------|-------------|
| tx-timeout | Transmission timeout |
| lost-arbitration | Lost arbitration during transmission |
| controller-problem | Controller problems (overflows, warnings, etc.) |
| protocol-violation | Protocol violations (bit errors, format errors, etc.) |
| transceiver-status | Transceiver status changes |
| no-acknowledgement-on-tx | No acknowledgement received |
| bus-off | Bus-off condition |
| bus-error | Bus error |
| restarted-after-bus-off | Controller restarted after bus-off |
| error-counter-tx-rx | TX/RX error counter changes |

Error frames use the data field to carry specific error information depending on the error class.

Sources: [lib.c:660-878](), [include/linux/can.h:56-58]()

---

# Page: Socket Programming with SocketCAN

# Socket Programming with SocketCAN

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [candump.c](candump.c)
- [cangen.c](cangen.c)
- [include/linux/can.h](include/linux/can.h)
- [include/linux/can/j1939.h](include/linux/can/j1939.h)
- [include/linux/can/netlink.h](include/linux/can/netlink.h)

</details>



This page provides a technical guide to programming with the SocketCAN API in Linux. SocketCAN exposes CAN bus functionality through the standard BSD socket programming interface, allowing developers to interact with CAN networks using familiar socket operations. For information about the CAN frame structures used by this API, see [CAN Frame Structures](#5.2).

## Overview of SocketCAN Socket Interface

SocketCAN implements a Berkeley socket interface for CAN communications, making CAN bus interactions similar to TCP/IP network programming. This architecture allows applications to use standard socket functions like `socket()`, `bind()`, `recvmsg()`, and `sendmsg()` for CAN communication.

```mermaid
flowchart TD
    subgraph "User Space"
        A["Application Code"]
        C["Socket Interface<br>socket(), bind(), sendmsg(), recvmsg()"]
    end
    
    subgraph "Kernel Space"
        P["Protocol Handlers<br>CAN_RAW, CAN_BCM, CAN_ISOTP, CAN_J1939"]
        N["Network Device Layer"]
        D["CAN Device Drivers"]
    end
    
    A --> C
    C --> P
    P --> N
    N --> D
    D --> CAN["CAN Bus Hardware"]
```

Sources: [include/linux/can.h:229-237](), [candump.c:494-495](), [cangen.c:740-741]()

## Socket Types

SocketCAN supports multiple socket protocols, each offering different functionality:

| Protocol | Value | Description | Use Case |
|----------|-------|-------------|----------|
| CAN_RAW | 1 | Raw frame access to CAN bus | Direct sending/receiving of CAN frames |
| CAN_BCM | 2 | Broadcast Manager | Cyclic transmission, content filtering |
| CAN_ISOTP | 6 | ISO-TP (ISO 15765-2) | Multi-frame message transport (up to 4095 bytes) |
| CAN_J1939 | 7 | SAE J1939 | Heavy-duty vehicle network protocol |

```mermaid
graph TD
    subgraph "SocketCAN Protocol Family"
        raw["CAN_RAW<br>Direct frame access"]
        bcm["CAN_BCM<br>Broadcast Manager"]
        isotp["CAN_ISOTP<br>Multi-frame messages"]
        j1939["CAN_J1939<br>Heavy-duty vehicle protocol"]
    end
    
    app["Application"] --> |"socket(PF_CAN, SOCK_RAW, CAN_RAW)"| raw
    app --> |"socket(PF_CAN, SOCK_DGRAM, CAN_BCM)"| bcm
    app --> |"socket(PF_CAN, SOCK_DGRAM, CAN_ISOTP)"| isotp
    app --> |"socket(PF_CAN, SOCK_DGRAM, CAN_J1939)"| j1939
    
    raw --> kernel["Linux Kernel<br>SocketCAN Subsystem"]
    bcm --> kernel
    isotp --> kernel
    j1939 --> kernel
    
    kernel --> hardware["CAN Hardware"]
```

Sources: [include/linux/can.h:229-237]()

## Creating a SocketCAN Socket

Creating a CAN socket follows the standard socket API pattern but uses CAN-specific address family and protocol values:

1. Create a socket with the appropriate protocol family and type
2. Configure socket options as needed
3. Bind the socket to a CAN interface

### Basic Socket Creation

```c
// Create a raw CAN socket
int s = socket(PF_CAN, SOCK_RAW, CAN_RAW);
if (s < 0) {
    perror("socket");
    return 1;
}
```

Sources: [candump.c:494-495](), [cangen.c:740-741]()

### Socket Binding

Before a CAN socket can transmit or receive data, it must be bound to a specific CAN interface (or to all interfaces):

```c
struct sockaddr_can addr;
struct ifreq ifr;

// Set up interface name
strcpy(ifr.ifr_name, "can0");
ioctl(s, SIOCGIFINDEX, &ifr); // Get interface index

// Set up address
addr.can_family = AF_CAN;
addr.can_ifindex = ifr.ifr_ifindex;

// Bind the socket
if (bind(s, (struct sockaddr *)&addr, sizeof(addr)) < 0) {
    perror("bind");
    return 1;
}
```

To bind to all CAN interfaces, set `addr.can_ifindex = 0` instead of obtaining a specific interface index.

Sources: [candump.c:522-675](), [cangen.c:746-847]()

## Frame Types and Data Structures

SocketCAN supports three types of CAN frames, with different data structures for each:

1. Classical CAN (CAN 2.0): `struct can_frame`
2. CAN FD (Flexible Data Rate): `struct canfd_frame`
3. CAN XL (Extended Length): `struct canxl_frame`

```mermaid
classDiagram
    class sockaddr_can {
        __kernel_sa_family_t can_family
        int can_ifindex
        union can_addr
    }
    
    class can_frame {
        canid_t can_id
        __u8 len/can_dlc
        __u8 data[8]
    }
    
    class canfd_frame {
        canid_t can_id
        __u8 len
        __u8 flags
        __u8 data[64]
    }
    
    class canxl_frame {
        canid_t prio
        __u8 flags
        __u8 sdt
        __u16 len
        __u32 af
        __u8 data[2048]
    }
    
    sockaddr_can -- can_frame : uses
    sockaddr_can -- canfd_frame : uses
    sockaddr_can -- canxl_frame : uses
```

Sources: [include/linux/can.h:108-134](), [include/linux/can.h:164-180](), [include/linux/can.h:202-220]()

## Sending CAN Frames

You can send CAN frames using standard socket operations:

### Using write()

```c
struct can_frame frame;


// Set up frame data
frame.can_id = 0x123;  // CAN ID
frame.len = 2;         // Data length
frame.data[0] = 0xAB;  // Data bytes
frame.data[1] = 0xCD;

// Send the frame
if (write(s, &frame, sizeof(struct can_frame)) != sizeof(struct can_frame)) {
    perror("write");
    return 1;
}
```

### Using sendmsg() with Control Messages

For more advanced scenarios, especially with timestamping, you can use `sendmsg()`:

```c
struct can_frame frame;
struct msghdr msg;
struct iovec iov;

// Set up frame data
frame.can_id = 0x123;
frame.len = 2;
frame.data[0] = 0xAB;
frame.data[1] = 0xCD;

// Set up I/O vector
iov.iov_base = &frame;
iov.iov_len = sizeof(frame);

// Set up message header
msg.msg_name = &addr;    // Socket address
msg.msg_namelen = sizeof(addr);
msg.msg_iov = &iov;      // I/O vector
msg.msg_iovlen = 1;
msg.msg_control = NULL;  // No control messages
msg.msg_controllen = 0;
msg.msg_flags = 0;

// Send the message
if (sendmsg(s, &msg, 0) != sizeof(frame)) {
    perror("sendmsg");
    return 1;
}
```

Sources: [cangen.c:302-371]()

## Receiving CAN Frames

### Using read()

```c
struct can_frame frame;

// Receive a CAN frame
if (read(s, &frame, sizeof(struct can_frame)) != sizeof(struct can_frame)) {
    perror("read");
    return 1;
}

// Process the received frame...
printf("Received CAN frame: ID=0x%X, DLC=%d, data=", 
       frame.can_id & CAN_EFF_MASK,
       frame.len);
```

### Using recvmsg() with Control Messages

For receiving frames with additional metadata (like timestamps):

```c
struct can_frame frame;
struct msghdr msg;
struct iovec iov;
char ctrlmsg[CMSG_SPACE(sizeof(struct timeval))];
struct timeval tv;
struct cmsghdr *cmsg;

// Set up buffers
iov.iov_base = &frame;
iov.iov_len = sizeof(frame);

msg.msg_name = &addr;
msg.msg_namelen = sizeof(addr);
msg.msg_iov = &iov;
msg.msg_iovlen = 1;
msg.msg_control = &ctrlmsg;
msg.msg_controllen = sizeof(ctrlmsg);
msg.msg_flags = 0;

// Receive message
if (recvmsg(s, &msg, 0) != sizeof(frame)) {
    perror("recvmsg");
    return 1;
}

// Process control messages (like timestamps)
for (cmsg = CMSG_FIRSTHDR(&msg); cmsg; cmsg = CMSG_NXTHDR(&msg, cmsg)) {
    if (cmsg->cmsg_level == SOL_SOCKET && cmsg->cmsg_type == SO_TIMESTAMP)
        memcpy(&tv, CMSG_DATA(cmsg), sizeof(tv));
}
```

Sources: [candump.c:715-803]()

## Socket Options

SocketCAN supports various socket options that can be set with `setsockopt()`:

### Common Socket Options

| Option | Description |
|--------|-------------|
| CAN_RAW_FILTER | Set message filters |
| CAN_RAW_ERR_FILTER | Set error mask for error frames |
| CAN_RAW_LOOPBACK | Enable/disable loopback of sent frames |
| CAN_RAW_RECV_OWN_MSGS | Enable/disable reception of own messages |
| CAN_RAW_FD_FRAMES | Enable CAN FD support |
| CAN_RAW_XL_FRAMES | Enable CAN XL support |
| CAN_RAW_JOIN_FILTERS | Join set filters with AND semantics |
| SO_TIMESTAMP | Enable timestamping of received frames |
| SO_TIMESTAMPING | Enable hardware timestamping |
| SO_RXQUEUE_OVFL | Enable queue overflow monitoring |

### Setting Socket Options Example

```c
// Enable CAN FD frames
int enable_canfd = 1;
if (setsockopt(s, SOL_CAN_RAW, CAN_RAW_FD_FRAMES, 
               &enable_canfd, sizeof(enable_canfd))) {
    perror("setsockopt CAN_RAW_FD_FRAMES");
    return 1;
}

// Disable loopback
int loopback = 0;
if (setsockopt(s, SOL_CAN_RAW, CAN_RAW_LOOPBACK,
               &loopback, sizeof(loopback))) {
    perror("setsockopt CAN_RAW_LOOPBACK");
    return 1;
}

// Enable timestamping
int timestamp_on = 1;
if (setsockopt(s, SOL_SOCKET, SO_TIMESTAMP,
               &timestamp_on, sizeof(timestamp_on))) {
    perror("setsockopt SO_TIMESTAMP");
    return 1;
}
```

Sources: [candump.c:580-670](), [cangen.c:761-829]()

## CAN Frame Filtering

SocketCAN allows for efficient filtering of CAN frames in the kernel:

```c
struct can_filter rfilter[2];

// Accept only frames with CAN ID 0x123 and 0x456
rfilter[0].can_id   = 0x123;
rfilter[0].can_mask = CAN_SFF_MASK;
rfilter[1].can_id   = 0x456;
rfilter[1].can_mask = CAN_SFF_MASK;

// Set filter
if (setsockopt(s, SOL_CAN_RAW, CAN_RAW_FILTER, 
               rfilter, sizeof(rfilter))) {
    perror("setsockopt CAN_RAW_FILTER");
    return 1;
}
```

Filters use a mask and value approach:
- A frame matches when `(received_id & filter_mask) == (filter_id & filter_mask)`
- Multiple filters are applied with OR logic by default (a frame matching any filter passes)
- The CAN_RAW_JOIN_FILTERS option changes this to AND logic (a frame must match all filters)
- Setting can_id with CAN_INV_FILTER creates an inverted filter (matching when NOT equal)

Sources: [include/linux/can.h:283-299](), [candump.c:547-599]()

## Error Frame Handling

SocketCAN can report CAN bus errors through error frames:

```c
// Set error mask to receive all error frames
can_err_mask_t err_mask = CAN_ERR_MASK;
if (setsockopt(s, SOL_CAN_RAW, CAN_RAW_ERR_FILTER,
               &err_mask, sizeof(err_mask))) {
    perror("setsockopt CAN_RAW_ERR_FILTER");
    return 1;
}

// In your receive loop, check for error frames
if (received_frame.can_id & CAN_ERR_FLAG) {
    // This is an error frame, handle accordingly
    // Decode error data from received_frame.data
}
```

Sources: [candump.c:585-587]()

## Complete SocketCAN Socket Programming Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Socket as "SocketCAN API"
    participant Kernel as "Linux Kernel"
    participant Hardware as "CAN Hardware"
    
    App->>Socket: "socket(PF_CAN, SOCK_RAW, CAN_RAW)"
    Socket->>App: "socket descriptor (fd)"
    
    App->>Socket: "setsockopt(fd, SOL_CAN_RAW, ...)"
    Socket->>App: "status"
    
    App->>Socket: "ioctl(fd, SIOCGIFINDEX, &ifr)"
    Socket->>App: "interface index"
    
    App->>Socket: "bind(fd, &addr, sizeof(addr))"
    Socket->>App: "status"
    
    Note over App,Socket: Socket Ready for I/O
    
    App->>Socket: "write(fd, &frame, size)"
    Socket->>Kernel: "CAN frame"
    Kernel->>Hardware: "CAN message"
    
    Hardware->>Kernel: "CAN message"
    Kernel->>Socket: "CAN frame"
    Socket->>App: "read(fd, &frame, size)"
    
    App->>Socket: "close(fd)"
```

Sources: [candump.c:280-906](), [cangen.c:450-1109]()

## Advanced Techniques

### Non-blocking I/O

SocketCAN sockets can be used in non-blocking mode:

```c
// Set socket to non-blocking mode
int flags = fcntl(s, F_GETFL, 0);
fcntl(s, F_SETFL, flags | O_NONBLOCK);

// When writing to a non-blocking socket
int ret = write(s, &frame, sizeof(frame));
if (ret < 0 && errno == EAGAIN) {
    // Socket buffer is full, try again later
}
```

### Multiple Socket Handling with poll()/select()

When working with multiple CAN interfaces:

```c
struct pollfd fds[2];
fds[0].fd = s1;  // First CAN socket
fds[1].fd = s2;  // Second CAN socket
fds[0].events = POLLIN;
fds[1].events = POLLIN;

// Wait for data on either socket
if (poll(fds, 2, -1) < 0) {
    perror("poll");
    return 1;
}

// Check which socket has data
if (fds[0].revents & POLLIN) {
    // Read from s1
}
if (fds[1].revents & POLLIN) {
    // Read from s2
}
```

### Handling Dropped Frames

SocketCAN can notify applications of dropped frames:

```c
int dropmonitor = 1;
if (setsockopt(s, SOL_SOCKET, SO_RXQ_OVFL,
               &dropmonitor, sizeof(dropmonitor))) {
    perror("setsockopt SO_RXQ_OVFL");
    return 1;
}

// When receiving messages
struct msghdr msg;
// ... set up message structure as in previous examples ...

if (recvmsg(s, &msg, 0) < 0) {
    perror("recvmsg");
    return 1;
}

// Check for dropped frames in control messages
for (cmsg = CMSG_FIRSTHDR(&msg); cmsg; cmsg = CMSG_NXTHDR(&msg, cmsg)) {
    if (cmsg->cmsg_level == SOL_SOCKET && cmsg->cmsg_type == SO_RXQ_OVFL) {
        __u32 dropcnt;
        memcpy(&dropcnt, CMSG_DATA(cmsg), sizeof(dropcnt));
        printf("Dropped %u frames\n", dropcnt);
    }
}
```

Sources: [candump.c:663-670](), [candump.c:799-817]()

## Practical Considerations

1. **Kernel Buffer Sizing**: For high-throughput applications, consider increasing socket buffer size:
   ```c
   int rcvbuf_size = 8388608; // 8 MB buffer
   if (setsockopt(s, SOL_SOCKET, SO_RCVBUF, &rcvbuf_size, sizeof(rcvbuf_size)) < 0) {
       perror("setsockopt SO_RCVBUF");
   }
   ```

2. **Frame Compatibility**: Always check interface capabilities before using CAN FD or CAN XL:
   ```c
   struct ifreq ifr;
   strcpy(ifr.ifr_name, "can0");
   if (ioctl(s, SIOCGIFMTU, &ifr) < 0) {
       perror("SIOCGIFMTU");
       return 1;
   }
   
   if (ifr.ifr_mtu < CANFD_MTU) {
       printf("Interface does not support CAN FD\n");
   }
   
   if (ifr.ifr_mtu < CANXL_MIN_MTU) {
       printf("Interface does not support CAN XL\n");
   }
   ```

3. **Error Handling**: Robustly handle errors, especially ENOBUFS which indicates buffer overflows:
   ```c
   if (write(s, &frame, sizeof(frame)) < 0) {
       if (errno == ENOBUFS) {
           // Handle buffer full condition
           printf("TX queue full\n");
       } else {
           perror("write");
           return 1;
       }
   }
   ```

Sources: [candump.c:612-638](), [cangen.c:782-830](), [cangen.c:338-350]()

## Additional SocketCAN Resources

- For examples of practical SocketCAN applications, examine the source code of `candump.c` and `cangen.c` in the can-utils repository
- For detailed protocol-specific utilities, see [Protocol-Specific Utilities](#3)
- For information about log file formats and conversion, see [CAN Log Recording and Replay](#2.4)