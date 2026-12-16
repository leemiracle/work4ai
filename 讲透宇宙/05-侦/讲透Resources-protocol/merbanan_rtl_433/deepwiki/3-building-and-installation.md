<!-- source: DeepWiki mcp.deepwiki.com · repo merbanan/rtl_433 · page 3 Building and Installation · fetched 2026-11-16 -->

# Building and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [cmake/Modules/FindLibRTLSDR.cmake](cmake/Modules/FindLibRTLSDR.cmake)
- [cmake/Modules/FindLibUSB.cmake](cmake/Modules/FindLibUSB.cmake)
- [cmake/Modules/GetGitRevisionDescription.cmake](cmake/Modules/GetGitRevisionDescription.cmake)
- [cmake/Modules/GetGitRevisionDescription.cmake.in](cmake/Modules/GetGitRevisionDescription.cmake.in)
- [cmake/cmake_uninstall.cmake.in](cmake/cmake_uninstall.cmake.in)
- [conf/CMakeLists.txt](conf/CMakeLists.txt)
- [conf/rtl_433.example.conf](conf/rtl_433.example.conf)
- [docs/BUILDING.md](docs/BUILDING.md)
- [include/CMakeLists.txt](include/CMakeLists.txt)
- [include/compat_pthread.h](include/compat_pthread.h)
- [include/rtl_433_devices.h](include/rtl_433_devices.h)
- [man/man1/rtl_433.1](man/man1/rtl_433.1)
- [src/CMakeLists.txt](src/CMakeLists.txt)

</details>



This page provides comprehensive instructions for building and installing rtl_433 from source code on various platforms. It also covers package installations and container options. For information about running rtl_433 after installation, see [Running](#4).

## Overview of rtl_433 Build System

rtl_433 is written in portable C (C99 standard) and is designed to compile on a wide range of platforms including Linux (including embedded systems), macOS, and Windows. The project uses CMake as its build system, which provides a consistent build experience across platforms.

```mermaid
flowchart TB
    subgraph "Build Prerequisites"
        source["Source Code"]
        cmake["CMake (2.6+)"]
        compilers["C Compiler (C99)"]
    end
    
    subgraph "Optional Dependencies"
        rtlsdr["librtlsdr"]
        soapy["SoapySDR"]
        openssl["OpenSSL"]
        libusb["libusb-1.0"]
    end
    
    subgraph "Build Process"
        config["CMake Configuration"]
        compile["Compilation"]
        install["Installation"]
    end
    
    source --> config
    cmake --> config
    compilers --> compile
    rtlsdr -.-> config
    soapy -.-> config
    openssl -.-> config
    libusb -.-> rtlsdr
    
    config --> compile
    compile --> install
```

Sources: [CMakeLists.txt:1-395](), [docs/BUILDING.md:1-222](), [README.md:13-27]()

## Supported Platforms and System Requirements

rtl_433 has been successfully built and tested on the following platforms:

| Platform | Supported Architectures | Minimum Requirements |
|----------|-------------------------|-----------------------|
| Linux    | x86, x86_64, ARM, MIPS | C99 compiler, CMake 2.6+ |
| macOS    | x86_64, ARM64          | C99 compiler, CMake 2.6+ |
| Windows  | x86, x86_64            | Visual Studio 2017+, MinGW-w64, or MSys2 |
| FreeBSD  | x86_64                 | C99 compiler, CMake 2.6+ |

The project is specifically designed for use on resource-constrained systems, making it suitable for embedded platforms such as routers and single-board computers like the Raspberry Pi.

Sources: [README.md:14-18](), [docs/BUILDING.md:1-10]()

## Dependencies

rtl_433 has both required and optional dependencies:

### Required Dependencies

- **CMake** (version 2.6 or higher): Build system
- **C Compiler** with C99 support: GCC, Clang, or MSVC

### Optional Dependencies

- **librtlsdr**: Support for RTL-SDR devices (highly recommended)
- **SoapySDR**: Support for additional SDR hardware
- **OpenSSL**: For TLS support (MQTT over TLS, etc.)
- **Threads**: For multi-threading capabilities

```mermaid
flowchart LR
    rtl_433["rtl_433"]
    
    subgraph "Required"
        cmake["CMake (2.6+)"]
        compiler["C99 Compiler"]
    end
    
    subgraph "Optional"
        rtlsdr["RTL-SDR\n(librtlsdr)"]
        soapysdr["SoapySDR\n(v0.6+)"]
        openssl["OpenSSL"]
        threads["Threads"]
    end
    
    subgraph "Platform Specific"
        getopt["getopt.c\n(Windows only)"]
        libusb["libusb-1.0"]
    end
    
    cmake --> rtl_433
    compiler --> rtl_433
    rtlsdr -.-> rtl_433
    soapysdr -.-> rtl_433
    openssl -.-> rtl_433
    threads -.-> rtl_433
    getopt -.-> rtl_433
    libusb -.-> rtlsdr
```

The dependency lookup is handled by CMake modules in the `cmake/Modules` directory, specifically:
- `FindLibRTLSDR.cmake` - For finding librtlsdr
- `FindLibUSB.cmake` - For finding libusb-1.0 (used by librtlsdr)
- OpenSSL is found using CMake's built-in `FindOpenSSL.cmake`
- SoapySDR is found using CMake's `find_package` with the NO_MODULE option

Sources: [CMakeLists.txt:153-275](), [cmake/Modules/FindLibRTLSDR.cmake:1-42](), [cmake/Modules/FindLibUSB.cmake:1-56](), [docs/BUILDING.md:36-67]()

## Building on Linux and macOS

### Installing Dependencies

#### Debian/Ubuntu

```
sudo apt-get install libtool libusb-1.0-0-dev librtlsdr-dev rtl-sdr build-essential cmake pkg-config
```

For TLS support, add:
```
sudo apt-get install libssl-dev
```

#### Fedora/CentOS/RHEL

```
sudo dnf install libtool libusb1-devel rtl-sdr-devel rtl-sdr cmake
```

For TLS support, add:
```
sudo dnf install openssl-devel
```

#### macOS with Homebrew

```
brew install rtl-sdr cmake pkg-config
```

For TLS support, add:
```
brew install openssl
```

#### macOS with MacPorts

```
sudo port install rtl-sdr cmake
```

For TLS support, add:
```
sudo port install openssl
```

### Building with CMake

Once dependencies are installed, building rtl_433 is straightforward:

1. Clone the repository:
   ```
   git clone https://github.com/merbanan/rtl_433.git
   cd rtl_433/
   ```

2. Build using CMake:
   ```
   cmake -B build
   cmake --build build
   ```

3. Install (may require sudo):
   ```
   sudo cmake --build build --target install
   ```

Alternatively, you can use Ninja for faster builds:
   ```
   cmake -DFORCE_COLORED_BUILD:BOOL=ON -GNinja -B build
   cmake --build build -j 4
   sudo cmake --build build --target install
   ```

Sources: [docs/BUILDING.md:35-108](), [CMakeLists.txt:138-151]()

## Building on Windows

### Visual Studio 2017 or newer

1. Install [PothosSDR](https://downloads.myriadrf.org/builds/PothosSDR/) which provides RTL-SDR and SoapySDR libraries
   - When installing, choose "Add PothosSDR to the system PATH for the current user"

2. For TLS support, install OpenSSL:
   - Using Chocolatey: `choco install openssl`

3. Clone and build using Visual Studio:
   - Open Visual Studio
   - Select "Team Explorer" > "Projects" > "Manage Connections" > "Clone"
   - Enter `https://github.com/merbanan/rtl_433.git`
   - Build using "CMake" > "Build all"

Alternatively, build from command prompt:
   ```
   cd rtl_433
   cmake -G "Visual Studio 15 2017 Win64" -B build
   cmake --build build
   ```

### MinGW-w64

Building with MinGW-w64 is more involved and requires:
1. Installing MinGW-w64 and CMake
2. Downloading and installing libusb
3. Building librtlsdr from source with MinGW-specific modifications
4. Building rtl_433 with CMake using MinGW

Detailed instructions are available in the BUILDING.md file for this more complex setup.

Sources: [docs/BUILDING.md:118-222]()

## CMake Build Options

rtl_433 provides several CMake options to customize the build:

| Option | Default | Description |
|--------|---------|-------------|
| `ENABLE_RTLSDR` | `ON` | Enable RTL-SDR support |
| `ENABLE_SOAPYSDR` | `AUTO` | Enable SoapySDR support (auto-detected) |
| `ENABLE_OPENSSL` | `AUTO` | Enable OpenSSL TLS support (auto-detected) |
| `ENABLE_THREADS` | `AUTO` | Enable threading support (auto-detected) |
| `ENABLE_IPV6` | `TRUE` | Enable IPv6 support |
| `BUILD_DOCUMENTATION` | `OFF` | Build documentation with Doxygen |
| `BUILD_TESTING` | `ON` | Build tests |
| `FORCE_COLORED_BUILD` | `FALSE` | Force colored output in build logs |

Example of specifying options:
```
cmake -DENABLE_SOAPYSDR=ON -DENABLE_OPENSSL=ON -B build
```

For package maintainers, it's recommended to explicitly set all options:
```
cmake -DENABLE_RTLSDR=ON -DENABLE_SOAPYSDR=ON -DENABLE_OPENSSL=ON -DBUILD_DOCUMENTATION=OFF -DCMAKE_BUILD_TYPE=Release -GNinja -B build
```

Sources: [CMakeLists.txt:153-275](), [docs/BUILDING.md:110-116]()

## Installation Structure

When installed, rtl_433 files are placed in the following locations:

```mermaid
graph TD
    subgraph "Filesystem Structure"
        bin["bin/\nrtl_433 executable"]
        include["include/\nrtl_433.h\nrtl_433_devices.h"]
        etc["etc/rtl_433/\nConfiguration files"]
        man["share/man/\nMan pages"]
    end
```

The installation directories are determined by CMake's GNUInstallDirs module on Unix-like systems, or standard locations on Windows.

Key files installed:
- Executable: `rtl_433` (in `bin/`)
- Header files: `rtl_433.h`, `rtl_433_devices.h` (in `include/`)
- Configuration examples: `rtl_433.example.conf` (in `etc/rtl_433/`)
- Man page: `rtl_433.1` (in `share/man/man1/`)

Sources: [src/CMakeLists.txt:320-333](), [include/CMakeLists.txt:1-9](), [conf/CMakeLists.txt:1-15](), [CMakeLists.txt:387-394]()

## Package Installation

For users who prefer not to build from source, rtl_433 is available through several package managers:

### Debian/Ubuntu

```
sudo apt-get install rtl-433
```
Available in Debian (sid) and Ubuntu (19.10+).

### FreeBSD

```
pkg install rtl-433
```

### macOS (Homebrew)

```
brew install rtl_433
```

### Nightly Builds

#### openSUSE

```
sudo zypper addrepo -f obs://home:mnhauke:rtl_433:nightly/rtl_433 rtl_433-nightly
sudo zypper install rtl_433
```

#### Fedora

```
sudo dnf copr enable tvass/rtl_433
sudo dnf install rtl_433
```

Sources: [README.md:20-27](), [docs/BUILDING.md:12-34]()

## Docker Images

Docker images are available for users who prefer containerized deployment:

```
docker pull hertzg/rtl_433
```

These images can be found at [https://github.com/hertzg/rtl_433_docker](https://github.com/hertzg/rtl_433_docker).

Running with Docker requires passing through the RTL-SDR USB device and potentially setting up volume mounts for configuration and output files.

Sources: [README.md:28]()

## Build System Architecture

rtl_433's build system is organized in a modular way, with different components built and linked together:

```mermaid
flowchart TD
    subgraph "Build System Architecture"
        cmake_main["CMakeLists.txt\nMain project configuration"]
        cmake_src["src/CMakeLists.txt\nExecutable and library build"]
        cmake_include["include/CMakeLists.txt\nHeader installation"]
        cmake_conf["conf/CMakeLists.txt\nConfig installation"]
        cmake_modules["cmake/Modules/\nCMake modules"]
    end
    
    subgraph "Build Products"
        r_433["r_433.a\nStatic library"]
        rtl_433["rtl_433\nExecutable"]
    end
    
    cmake_main --> cmake_src
    cmake_main --> cmake_include
    cmake_main --> cmake_conf
    cmake_modules -.-> cmake_main
    
    cmake_src --> r_433
    cmake_src --> rtl_433
    r_433 --> rtl_433
```

The build system first compiles a static library `r_433` containing most of the application code, and then links it with the main executable `rtl_433`. This structure provides good organization while maintaining the simplicity of a single executable deployment.

Sources: [CMakeLists.txt:365-370](), [src/CMakeLists.txt:7-288](), [src/CMakeLists.txt:295-296]()

## Troubleshooting

### Common Build Issues

1. **Missing dependencies**: Ensure all required dependencies are installed for your platform.

2. **RTL-SDR device conflicts**: You may see this error when trying to use the RTL-SDR:
   ```
   Kernel driver is active, or device is claimed by second instance of librtlsdr.
   In the first case, please either detach or blacklist the kernel module
   (dvb_usb_rtl28xxu), or enable automatic detaching at compile time.
   ```
   
   Solution:
   ```
   sudo rmmod rtl2832_sdr dvb_usb_rtl28xxu rtl2832
   ```
   
   Or add `blacklist dvb_usb_rtl28xxu` to `/etc/modprobe.d/blacklist.conf`.

3. **CMake version too old**: Some features require newer CMake versions. If you see syntax errors in the CMake files, consider upgrading CMake.

4. **SoapySDR version conflict**: If you mix SoapySDR v0.7 and v0.8 headers and libraries, you may encounter compilation or runtime issues. Purge all SoapySDR packages and install either from packages only or from source only.

Sources: [README.md:578-593](), [docs/BUILDING.md:104-108]()

---

