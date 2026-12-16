<!-- source: DeepWiki mcp.deepwiki.com · repo robertdavidgraham/masscan · page 7 Building and Installing · fetched 2026-11-19 -->

# Building and Installing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [Makefile](Makefile)
- [README.md](README.md)
- [VULNINFO.md](VULNINFO.md)
- [src/rawsock.c](src/rawsock.c)
- [vs10/masscan.vcxproj](vs10/masscan.vcxproj)
- [vs10/masscan.vcxproj.filters](vs10/masscan.vcxproj.filters)

</details>



This page provides detailed instructions for building and installing Masscan from source code across different operating systems and platforms. Masscan is designed to be portable across various systems with minimal dependencies, making it relatively straightforward to build in most environments.

## Overview

Masscan has minimal dependencies, primarily requiring only a C compiler. The build process varies slightly depending on your platform, but the core steps remain consistent. This document covers:

- Prerequisites and dependencies
- Building on Linux/Unix systems
- Building on Windows systems
- Building on macOS
- Building on FreeBSD and other platforms
- Building with PF_RING for enhanced performance
- Installation and verification

For information about using Masscan after installation, see [Command Line Usage](#1.1).

## Build Process Overview

The diagram below illustrates the general build process for Masscan across platforms:

```mermaid
flowchart TD
    Start["Start Build Process"] --> CheckPlatform["Determine Platform"]
    CheckPlatform --> Linux["Linux/Unix"]
    CheckPlatform --> Windows["Windows"]
    CheckPlatform --> MacOS["macOS"]
    CheckPlatform --> FreeBSD["FreeBSD/Other Unix"]
    
    Linux --> LinuxDeps["Install Dependencies:
    git, make, gcc"]
    LinuxDeps --> LinuxBuild["make
    (creates bin/masscan)"]
    LinuxBuild --> LinuxInstall["make install
    (optional)"]
    
    Windows --> WinChoice["Choose Build Method"]
    WinChoice --> VisualStudio["Visual Studio"]
    WinChoice --> MinGW["MinGW"]
    VisualStudio --> VSBuild["Use VS10 Project"]
    MinGW --> MinGWBuild["make"]
    
    MacOS --> MacChoice["Choose Build Method"]
    MacChoice --> XCode["XCode"]
    MacChoice --> MacCLI["Command Line"]
    XCode --> XCodeBuild["Use XCode4 Project"]
    MacCLI --> MacCLIBuild["make"]
    
    FreeBSD --> FreeBuild["gmake"]
    
    LinuxInstall --> VerifyBuild["Verify Build:
    bin/masscan --version"]
    VSBuild --> VerifyBuild
    MinGWBuild --> VerifyBuild
    XCodeBuild --> VerifyBuild
    MacCLIBuild --> VerifyBuild
    FreeBuild --> VerifyBuild
```

Sources: [README.md:29-61](), [Makefile:4-19]()

## Code Structure and Build System

Masscan's build system is designed to detect the platform automatically and apply appropriate compiler settings:

```mermaid
classDiagram
    class BuildSystem {
        +Makefile
        +VS10 Project
        +XCode Project
        +Detect compiler
        +Detect platform
        +Apply platform-specific settings
        +Compile source files
    }
    
    class PlatformSettings {
        +Linux configurations
        +Windows configurations
        +macOS configurations
        +FreeBSD configurations
    }
    
    class SourceFiles {
        +Core components
        +Protocol parsers
        +Output formatters
        +Network adapters
    }
    
    class BuildTargets {
        +bin/masscan (main binary)
        +selftest (regression tests)
    }
    
    BuildSystem --> PlatformSettings: uses
    BuildSystem --> SourceFiles: compiles
    BuildSystem --> BuildTargets: produces
```

Sources: [Makefile:1-97](), [vs10/masscan.vcxproj:1-20]()

## Prerequisites

### Linux/Unix Systems

Required packages:
- git (for downloading the source)
- make (for running the build system)
- gcc or clang (C compiler)

### Windows Systems

For Visual Studio:
- Visual Studio 2010 or newer
- Windows SDK

For MinGW:
- MinGW with GCC
- Make for Windows

### macOS

- Xcode Command Line Tools (at minimum)
- Full Xcode (if using the Xcode project)

### FreeBSD and Other Unix-like Systems

- GNU Make (gmake)
- GCC or compatible C compiler

## Building on Linux/Unix Systems

Linux is the primary development platform for Masscan and offers the most straightforward build process:

1. Install dependencies:
   ```
   sudo apt-get --assume-yes install git make gcc
   ```

2. Clone the repository:
   ```
   git clone https://github.com/robertdavidgraham/masscan
   ```

3. Change to the masscan directory:
   ```
   cd masscan
   ```

4. Build the program:
   ```
   make
   ```
   
   For faster builds on multi-core systems, use parallel make:
   ```
   make -j
   ```
   
   Note: On systems with limited memory (like Raspberry Pi), you may need to limit the parallel jobs:
   ```
   make -j4
   ```

5. Verify the build:
   ```
   bin/masscan --version
   ```

Sources: [README.md:29-50](), [Makefile:101-138]()

## Building on Windows Systems

Windows supports multiple build methods with varying levels of performance.

### Using Visual Studio

1. Open the provided Visual Studio project file in the vs10 directory
2. Select the desired configuration (Debug/Release) and platform (Win32/x64)
3. Build the solution
4. The binary will be created in the bin directory

The Visual Studio project is configured with the following settings:

| Configuration | Platform | Output Directory | Intermediate Directory |
|---------------|----------|------------------|------------------------|
| Debug         | Win32    | ..\bin\          | ..\tmp\$(Configuration)\ |
| Debug         | x64      | ..\bin\          | ..\tmp\                 |
| Release       | Win32    | ..\bin\          | ..\tmp\$(Configuration)\ |
| Release       | x64      | ..\bin\          | ..\tmp\$(Configuration)\ |

### Using MinGW

1. Install MinGW with GCC and Make
2. Open a MinGW shell or command prompt with MinGW in the PATH
3. Navigate to the masscan directory
4. Run:
   ```
   make
   ```

Note: Cygwin is not supported for building Masscan.

Sources: [README.md:55-57](), [vs10/masscan.vcxproj:244-307]()

## Building on macOS

Masscan can be built on macOS either using Xcode or the command line.

### Using Xcode

1. Open the Xcode project in the XCode4 directory
2. Select the desired configuration
3. Build the project

### Using Command Line

1. Install the Xcode Command Line Tools:
   ```
   xcode-select --install
   ```

2. Clone the repository:
   ```
   git clone https://github.com/robertdavidgraham/masscan
   ```

3. Change to the masscan directory:
   ```
   cd masscan
   ```

4. Build the program:
   ```
   make
   ```

Note: macOS binaries work on Apple Silicon systems under Rosetta 2 emulation with similar performance to native x86 binaries.

Sources: [README.md:58-59](), [README.md:63-64]()

## Building on FreeBSD and Other Unix-like Systems

FreeBSD requires GNU Make (gmake) rather than the standard BSD make:

1. Install gmake if not already present:
   ```
   pkg install gmake
   ```

2. Clone the repository:
   ```
   git clone https://github.com/robertdavidgraham/masscan
   ```

3. Change to the masscan directory:
   ```
   cd masscan
   ```

4. Build using gmake:
   ```
   gmake
   ```

For other Unix-like systems, try compiling all source files together:
```
cc src/*.c -o bin/masscan
```

Sources: [README.md:60-61](), [Makefile:85-97]()

## Installation

On Linux and Unix-like systems, you can install Masscan system-wide after building:

```
sudo make install
```

This will install the binary to `/usr/bin/masscan` by default. The installation path can be customized by setting the PREFIX variable:

```
sudo make PREFIX=/usr/local install
```

Sources: [README.md:41-43](), [Makefile:21-22](), [Makefile:135-136]()

## Building with PF_RING Support (Linux)

For high-performance scanning on Linux, Masscan supports PF_RING, which enables packet transmission rates up to 10 million packets per second.

### PF_RING Integration

```mermaid
flowchart TD
    subgraph "Standard Stack"
        MasscanStd["Masscan"] --> LibpcapStd["libpcap"] --> KernelStd["Kernel Network Stack"] --> NICStd["Network Interface Card"]
    end
    
    subgraph "PF_RING Stack"
        MasscanPF["Masscan (--pfring)"] --> PFRing["PF_RING ZC Library"] --> PFDriver["PF_RING Kernel Driver"] --> IxgbeDriver["Modified ixgbe Driver"] --> NIC["Intel 10Gbps NIC"]
    end
    
    style MasscanStd fill:#f9f9f9,stroke:#333,stroke-width:1px
    style MasscanPF fill:#f9f9f9,stroke:#333,stroke-width:1px
    style PFRing fill:#f9f9f9,stroke:#333,stroke-width:1px
    style NIC fill:#f9f9f9,stroke:#333,stroke-width:1px
```

To build with PF_RING support, you need to:

1. Install the PF_RING components:
   - libpfring.so (installed in /usr/lib/libpfring.so)
   - pf_ring.ko (kernel driver)
   - ixgbe.ko (modified Intel 10Gbps driver)

2. Build Masscan normally with make

3. When running Masscan, use adapters with "zc:" prefix:
   ```
   masscan --pfring --interface zc:eth0 [other options]
   ```

Masscan automatically detects PF_RING adapters by their "zc:" or "dna" prefix.

Sources: [README.md:545-560](), [src/rawsock.c:546-586]()

## Testing the Build

Masscan includes regression tests that can be run to verify the build:

```
make regress
```

or

```
bin/masscan --selftest
```

You can also run a simple performance test:

```
bin/masscan 0.0.0.0/4 -p80 --rate 100000000 --router-mac 66-55-44-33-22-11
```

The bogus router-mac keeps packets on the local network segment so they don't reach the Internet.

To test in "offline" mode, which benchmarks the core algorithms without sending packets:

```
bin/masscan 0.0.0.0/4 -p80 --rate 100000000 --offline
```

Sources: [README.md:563-570](), [README.md:576-590](), [Makefile:130-134]()

## Troubleshooting

### Common Build Issues

| Issue | Platform | Solution |
|-------|----------|----------|
| Permission denied for network adapters | Linux/Unix | Run with sudo or as root |
| Slow packet transmission | Windows | Use --sendq option to enable the send queue feature |
| "No PF_RING adapter available" | Linux | Install PF_RING or run without the --pfring option |
| Unresolved external symbols | Windows | Ensure all dependencies are installed |
| "gmake: Command not found" | FreeBSD | Install gmake: `pkg install gmake` |

### Platform-Specific Notes

#### Linux
- For maximum performance, consider using PF_RING with an Intel 10Gbps adapter
- Ubuntu/Debian packages should install dependencies with `apt-get install git make gcc`

#### Windows
- Windows packet transmission is limited to around 300k packets/second using the sendq feature
- Without sendq, Windows is limited to around 40k packets/second

#### macOS
- Apple Silicon Macs run the x86 binary under Rosetta 2 with good performance
- No special build flags are needed for Apple Silicon support

Sources: [README.md:297-304](), [src/rawsock.c:822-827](), [README.md:63-64]()

## Conclusion

Masscan is designed to be portable and easy to build on most platforms. This document has covered the main build and installation scenarios. After successful installation, you can verify that Masscan is working with:

```
masscan --version
```

For more information on usage, see [Command Line Usage](#1.1) and [Key Features](#1.2).

---

