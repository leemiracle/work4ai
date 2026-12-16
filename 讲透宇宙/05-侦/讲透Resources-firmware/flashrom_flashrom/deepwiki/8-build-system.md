<!-- source: DeepWiki mcp.deepwiki.com · repo flashrom/flashrom · page 8 Build System · fetched 2026-11-16 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/programmer.h](include/programmer.h)
- [meson.build](meson.build)
- [meson_options.txt](meson_options.txt)
- [programmer_table.c](programmer_table.c)
- [spidriver.c](spidriver.c)
- [subprojects/.gitignore](subprojects/.gitignore)
- [test_build.sh](test_build.sh)

</details>



The flashrom project uses Meson as its build system. This page documents how to build flashrom, the structure of the build system, and the available configuration options. The build system handles compiling the project, managing dependencies, selecting programmer support, and generating installable artifacts.

## Overview of the Build System

Flashrom employs the Meson build system with Ninja as the backend. The build configuration is primarily defined in the root `meson.build` file, with additional options specified in `meson_options.txt`. The build system offers extensive flexibility in terms of which programmers (hardware interfaces) to enable, library configuration, and platform-specific optimizations.

```mermaid
flowchart TD
    subgraph "Build Configuration Files"
        meson["meson.build"]
        options["meson_options.txt"]
        platform["platform/meson.build"]
    end

    subgraph "Build Process"
        configure["Configure\nDefine Options\nCheck Environment"]
        dependencies["Resolve Dependencies\nlibpci, libusb, etc."]
        programmers["Select Programmers\nand Features"]
        compile["Compile Sources\nLibrary and CLI"]
        install["Install\nBinaries, Libraries,\nHeaders, Documentation"]
    end

    meson --> configure
    options --> configure
    platform --> configure
    configure --> dependencies
    dependencies --> programmers
    programmers --> compile
    compile --> install
```

Sources: [meson.build:1-816](), [meson_options.txt:1-31](), [programmer_table.c:1-189]()

## Basic Usage

### Building flashrom

To build flashrom with default settings, use the following commands:

```bash
meson setup builddir
ninja -C builddir
```

This will create a build directory and compile flashrom with the auto-detected programmers and dependencies.

### Installing flashrom

To install flashrom after building:

```bash
ninja -C builddir install
```

By default, this installs:
- The `flashrom` binary to the system's `sbin` directory
- The `libflashrom` library
- Headers for development
- Man pages and documentation if enabled

## Build Configuration Options

Flashrom's build system provides many configuration options that can be specified during the setup phase.

```mermaid
flowchart TD
    subgraph "Core Options"
        cliOption["classic_cli\nEnable classic CLI interface"]
        libOption["default_library\nBuild static/shared/both"]
        defaultProg["default_programmer_name\nSet default programmer"]
        defaultArgs["default_programmer_args\nSet default programmer args"]
    end

    subgraph "Documentation Options"
        manPages["man-pages\nGenerate man pages"]
        htmlDocs["documentation\nGenerate HTML docs"]
        bashComp["bash_completion\nInstall bash completion"]
    end

    subgraph "Testing Options"
        tests["tests\nBuild and run unit tests"]
        llvmCov["llvm_cov\nGenerate code coverage"]
    end

    setup["meson setup builddir -Doption=value"]
    setup --> cliOption
    setup --> libOption
    setup --> defaultProg
    setup --> defaultArgs
    setup --> manPages
    setup --> htmlDocs
    setup --> bashComp
    setup --> tests
    setup --> llvmCov
```

Sources: [meson_options.txt:1-31](), [meson.build:15-22](), [meson.build:703-729](), [meson.build:735-768](), [meson.build:772-800]()

### Key Configuration Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `classic_cli` | feature | enabled | Build the classic flashrom CLI binary |
| `default_programmer_name` | string | "" | Set the default programmer to use |
| `default_programmer_args` | string | "" | Set default arguments for the default programmer |
| `programmer` | array | ["auto"] | Specify which programmers to build (see below) |
| `tests` | feature | auto | Build and run unit tests |
| `man-pages` | feature | auto | Build man pages |
| `documentation` | feature | auto | Build HTML documentation |
| `bash_completion` | feature | auto | Install bash completion script |
| `delay_minimum_sleep_us` | integer | 100 | Minimum microseconds to sleep when a delay is required |
| `llvm_cov` | feature | disabled | Enable LLVM code coverage support |

Sources: [meson_options.txt:1-31](), [meson.build:15-22](), [meson.build:64-107](), [meson.build:113-116]()

## Programmer Configuration

Flashrom supports numerous programmers (hardware interfaces to communicate with flash chips). The build system allows selecting which programmers to build support for.

### Programmer Selection

To build with specific programmers:

```bash
meson setup builddir -Dprogrammer=dediprog,ch341a_spi,internal
```

Special values include:
- `all`: Build all available programmers
- `auto`: Build programmers if dependencies are available (default)
- `group_internal`: Build all internal programmers
- `group_external`: Build all external programmers
- `group_ftdi`, `group_usb`, `group_pci`, etc.: Build specific groups

```mermaid
flowchart LR
    subgraph "Programmer Groups"
        direction TB
        internal["group_internal\nMotherboard-based"]
        external["group_external\nExternal devices"]
        usb["group_usb\nUSB-based"]
        pci["group_pci\nPCI-based"]
        ftdi["group_ftdi\nFTDI-based"]
        serial["group_serial\nSerial port"]
        i2c["group_i2c\nI2C-based"]
        jlink["group_jlink\nJ-Link based"]
    end

    subgraph "Example Internal Programmers"
        ich["Internal Intel ICH"]
        sb600["Internal AMD SB600"]
        it87["Internal ITE IT87xx"]
        rayer["Rayer SPI"]
    end

    subgraph "Example External Programmers"
        ch341["CH341A SPI"]
        ft2232["FT2232 SPI"]
        dediprog["Dediprog"]
        buspirate["Bus Pirate SPI"]
    end

    internal --> ich
    internal --> sb600
    internal --> it87
    internal --> rayer
    external --> ch341
    external --> ft2232
    external --> dediprog
    external --> buspirate
    usb --> ch341
    usb --> dediprog
    ftdi --> ft2232
    serial --> buspirate
```

Sources: [meson.build:153-159](), [meson.build:233-564](), [programmer_table.c:17-186]()

### Programmer Dependencies

Each programmer may require specific dependencies. The build system checks for these and only enables programmers if their dependencies are available.

| Programmer Group | Key Dependencies |
|-----------------|------------------|
| `group_pci` | libpci (>=2.2.0) |
| `group_usb` | libusb-1.0 |
| `group_ftdi` | libftdi1 |
| `group_jlink` | libjaylink (>=0.3.0) |
| `group_i2c` | Linux headers (i2c, spidev) |
| `group_serial` | Serial port support for host OS |

Sources: [meson.build:153-167](), [meson.build:217-221](), [meson.build:567-631]()

## Building the Library

Flashrom can be built as a library (libflashrom) that can be used by other applications.

```mermaid
flowchart TD
    subgraph "Library Configuration"
        libType["default_library\nstatic/shared/both"]
        soVersion["lt_current, lt_revision, lt_age\nLibrary versioning"]
        interface["libflashrom.h\nAPI interface"]
        mapfile["libflashrom.map\nSymbol versioning"]
    end

    libConfig["meson setup builddir --default-library=both"]
    libConfig --> libType
    libType --> buildLib["Build libflashrom"]
    soVersion --> buildLib
    interface --> buildLib
    mapfile --> buildLib
    buildLib --> buildCLI["Build flashrom CLI\n(if enabled)"]
    buildLib --> installLib["Install library,\nheaders, and pkg-config"]
```

Sources: [meson.build:15-22](), [meson.build:24-28](), [meson.build:662-701]()

The library is built with proper versioning:
- `lt_current`: API version
- `lt_revision`: Implementation revision
- `lt_age`: API backward compatibility

Key library build options:
- `--default-library=static`: Build only static library
- `--default-library=shared`: Build only shared library
- `--default-library=both`: Build both (default)

Note: Building the classic CLI with only a shared library is not supported because it needs internal symbols.

Sources: [meson.build:15-22](), [meson.build:24-28](), [meson.build:675-690]()

## Platform-Specific Considerations

The build system adapts to different platforms with platform-specific code and configuration.

```mermaid
flowchart TD
    subgraph "Platform Detection"
        osDetect["Detect Host OS"]
        cpuDetect["Detect CPU Architecture"]
    end

    osDetect --> platformCfg{"Configure Platform-Specific Code"}
    cpuDetect --> platformCfg

    platformCfg --> linuxCfg["Linux Configuration\nI2C, MTD, SPI devices"]
    platformCfg --> windowsCfg["Windows Configuration\nNI845x support"]
    platformCfg --> bsdCfg["BSD Configuration\nStatic libpci on OpenBSD"]
    platformCfg --> dosCfg["DOS Configuration\nCustom delay implementation"]

    subgraph "Hardware Access"
        hwAccess["Configure Hardware Access"]
    end

    linuxCfg --> hwAccess
    windowsCfg --> hwAccess
    bsdCfg --> hwAccess
    dosCfg --> hwAccess

    hwAccess --> x86IO["X86 I/O\n(Port I/O, MSR)"]
    hwAccess --> physMap["Physical Memory Mapping"]
```

Sources: [meson.build:108-146](), [meson.build:148-151](), [meson.build:209-214](), [meson.build:162-167](), [meson.build:183-205]()

### OS-Specific Features

| Operating System | Special Handling |
|-----------------|------------------|
| Linux | MTD, SPI device, I2C support, custom baud rate handling |
| Windows | NI845x support, custom baud rate handling |
| BSD variants | Static linking with libpci on OpenBSD |
| DOS | Custom delay implementation |

Sources: [meson.build:108-138](), [meson.build:139-146](), [meson.build:162-167](), [meson.build:183-205]()

## Testing Framework

Flashrom includes a testing framework using cmocka for unit tests.

```mermaid
flowchart TB
    subgraph "Test Configuration"
        testOption["tests option\nEnable/disable tests"]
        cmocka["cmocka\nUnit testing framework"]
    end

    testOption --> cmockaDep["Check for cmocka dependency"]
    cmockaDep --> buildTests["Build unit tests"]
    buildTests --> runTests["Run tests"]

    subgraph "Test Types"
        unitTests["Unit tests\nFor individual components"]
        programmerTests["Programmer-specific tests"]
    end

    buildTests --> unitTests
    buildTests --> programmerTests
```

Sources: [meson.build:772-800](), [meson_options.txt:6]()

To build and run tests:

```bash
meson setup builddir -Dtests=enabled
ninja -C builddir test
```

## Building with Custom Configurations

The build system supports a comprehensive test build script that can build flashrom with various programmer configurations:

```bash
./test_build.sh
```

This script builds flashrom with each programmer individually enabled to ensure all combinations work correctly.

Sources: [test_build.sh:1-54]()

## Debugging and Development

For development builds with debugging information:

```bash
meson setup builddir --buildtype=debug
```

For optimized release builds:

```bash
meson setup builddir --buildtype=release
```

To generate code coverage with LLVM:

```bash
meson setup builddir -Dllvm_cov=enabled
ninja -C builddir llvm-cov-cli
```

Sources: [meson.build:657-660](), [meson.build:727-729]()

## Conclusion

Flashrom's Meson-based build system provides a flexible and efficient way to build the project with customized programmer support, platform-specific optimizations, and various build options. By understanding the available options and configuration patterns, users can tailor the build to their specific needs.

The system effectively manages the complexity of supporting numerous programmers, each with different dependencies and platform requirements, while providing a consistent build interface across different operating systems.

---

