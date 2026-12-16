<!-- source: DeepWiki mcp.deepwiki.com · repo VirusTotal/yara · page 8 Build and Configuration · fetched 2026-11-16 -->

# Build and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.gitignore](.gitignore)
- [Makefile.am](Makefile.am)
- [configure.ac](configure.ac)
- [docs/conf.py](docs/conf.py)
- [docs/gettingstarted.rst](docs/gettingstarted.rst)
- [libyara/include/yara/libyara.h](libyara/include/yara/libyara.h)
- [libyara/modules/module_list](libyara/modules/module_list)
- [windows/vs2015/libyara/libyara.vcxproj](windows/vs2015/libyara/libyara.vcxproj)
- [windows/vs2017/NuGet.Config](windows/vs2017/NuGet.Config)
- [windows/vs2017/libyara/libyara.vcxproj](windows/vs2017/libyara/libyara.vcxproj)
- [windows/vs2017/libyara/packages.config](windows/vs2017/libyara/packages.config)

</details>



This document explains how to build YARA from source code and configure its various features. It covers build processes for different platforms, configuration options, and module system configuration.

## Overview of YARA's Build System

YARA uses different build systems depending on the platform:

1. **Unix/Linux/macOS**: Uses the GNU Autotools system (automake, autoconf, libtool)
2. **Windows**: Uses Visual Studio project files or package managers

The following diagram shows the high-level build architecture:

```mermaid
flowchart TD
    subgraph "Source Code"
        SRC["YARA Source Code"]
    end

    subgraph "Build Systems"
        AUTO["GNU Autotools<br>configure.ac, Makefile.am"]
        VS["Visual Studio Projects<br>windows/vs2015, windows/vs2017"]
        PKG["Package Managers<br>vcpkg, Scoop, Chocolatey"]
    end

    subgraph "Build Products"
        LIB["libyara Library"]
        TOOLS["Command-line Tools<br>yara, yarac"]
        TESTS["Test Suite"]
    end

    SRC --> AUTO
    SRC --> VS
    SRC --> PKG
    
    AUTO --> LIB
    AUTO --> TOOLS
    AUTO --> TESTS
    
    VS --> LIB
    VS --> TOOLS
    
    PKG --> LIB
    PKG --> TOOLS
```

Sources: [configure.ac](), [Makefile.am](), [docs/gettingstarted.rst]()

## Building on Unix/Linux/macOS

### Prerequisites

Before building YARA, make sure you have the following tools installed:

| Requirement | Purpose | Installation (Debian/Ubuntu) |
|-------------|---------|------------------------------|
| automake    | Build automation | `apt-get install automake` |
| libtool     | Library tools | `apt-get install libtool` |
| make        | Build utility | `apt-get install make` |
| gcc         | C compiler | `apt-get install gcc` |
| pkg-config  | Package configuration | `apt-get install pkg-config` |
| flex, bison | Parser generators (for source modifications) | `apt-get install flex bison` |

Sources: [docs/gettingstarted.rst:18-26]()

### Basic Build Process

The standard build process involves these steps:

```
tar -zxf yara-4.5.0.tar.gz
cd yara-4.5.0
./bootstrap.sh
./configure
make
sudo make install
```

To validate the build, run the test suite:

```
make check
```

Sources: [docs/gettingstarted.rst:14-37]()

### Configuration Options

YARA provides many configuration options that can be passed to the `./configure` script. The following diagram shows the main categories:

```mermaid
flowchart TD
    CONFIG["./configure Options"]
    
    subgraph "Module Enablement"
        MODS["Optional Modules"]
        CUCKOO["--enable-cuckoo<br>Cuckoo sandbox support"]
        MAGIC["--enable-magic<br>Magic database support"]
        MACHO["--enable-macho<br>Mach-O file support"]
        DEX["--enable-dex<br>DEX file support"]
        DOTNET["--enable/disable-dotnet<br>DotNet support (enabled by default)"]
        PBTEST["--enable-pb-tests<br>Protobuf test module"]
    end
    
    subgraph "Build Type"
        BT["Build Configuration"]
        DEBUG["--enable-debug<br>Debug symbols"]
        PROF["--enable-profiling<br>Rule profiling"]
        GCOV["--enable-gcov<br>Code coverage"]
        OPT["--disable-optimization<br>Disable compiler optimizations"]
        SANS["--enable-address-sanitizer<br>Address Sanitization"]
        UBS["--enable-undefined-behaviour-sanitizer<br>UB Sanitization"]
    end
    
    subgraph "Process Scanning"
        PROC["Process Scanning"]
        DPROC["--disable-proc-scan<br>Disable process scanning"]
    end
    
    subgraph "Memory Allocators"
        MEM["Memory Allocators"]
        JEMALLOC["--with-jemalloc<br>Use jemalloc"]
        TCMALLOC["--with-tcmalloc<br>Use tcmalloc"]
        MIMALLOC["--with-mimalloc<br>Use mimalloc"]
    end

    CONFIG --> MODS
    CONFIG --> BT
    CONFIG --> PROC
    CONFIG --> MEM
    
    MODS --> CUCKOO
    MODS --> MAGIC
    MODS --> MACHO
    MODS --> DEX
    MODS --> DOTNET
    MODS --> PBTEST
    
    BT --> DEBUG
    BT --> PROF
    BT --> GCOV
    BT --> OPT
    BT --> SANS
    BT --> UBS

    PROC --> DPROC
    
    MEM --> JEMALLOC
    MEM --> TCMALLOC
    MEM --> MIMALLOC
```

Sources: [configure.ac:39-271]()

### Module System Configuration

YARA has a modular architecture that allows enabling or disabling specific file format support and functionalities. The following table lists the available modules and their configuration options:

| Module | Configuration Option | Functionality | Dependencies |
|--------|---------------------|---------------|--------------|
| cuckoo | `--enable-cuckoo` | Cuckoo sandbox integration | Jansson library |
| magic | `--enable-magic` | File type identification | libmagic library |
| macho | `--enable-macho` | Mach-O file format support | None |
| dex | `--enable-dex` | Android DEX file support | None |
| dotnet | `--disable-dotnet` | .NET format support (enabled by default) | None |
| hash | Auto-enabled with OpenSSL | Cryptographic hash functions | OpenSSL or OS-specific crypto API |
| pb_tests | `--enable-pb-tests` | Protobuf tests | protobuf-c compiler and library |

The modules are conditionally compiled based on these configuration options:

```mermaid
flowchart TD
    subgraph "Module System"
        CORE["YARA Core"]
        MODS["Module Interface<br>libyara/modules.c"]
    end
    
    subgraph "Default Modules"
        DEF["Always Enabled"]
        ELF["ELF Module<br>libyara/modules/elf/elf.c"]
        MATH["Math Module<br>libyara/modules/math/math.c"]
        TIME["Time Module<br>libyara/modules/time/time.c"]
        PE["PE Module<br>libyara/modules/pe/pe.c"]
        CONSOLE["Console Module<br>libyara/modules/console/console.c"]
        STRING["String Module<br>libyara/modules/string/string.c"]
    end
    
    subgraph "Optional Modules"
        OPT["Conditionally Compiled"]
        CUCKOO["Cuckoo Module<br>libyara/modules/cuckoo/cuckoo.c"]
        MAGIC["Magic Module<br>libyara/modules/magic/magic.c"]
        HASH["Hash Module<br>libyara/modules/hash/hash.c"]
        DOTNET["DotNet Module<br>libyara/modules/dotnet/dotnet.c"]
        MACHO["Macho Module<br>libyara/modules/macho/macho.c"]
        DEX["DEX Module<br>libyara/modules/dex/dex.c"]
        PBTEST["PB Tests Module<br>libyara/modules/pb_tests/pb_tests.c"]
    end
    
    CORE --> MODS
    MODS --> DEF
    MODS --> OPT
    
    DEF --> ELF
    DEF --> MATH
    DEF --> TIME
    DEF --> PE
    DEF --> CONSOLE
    DEF --> STRING
    
    OPT --> CUCKOO
    OPT --> MAGIC
    OPT --> HASH
    OPT --> DOTNET
    OPT --> MACHO
    OPT --> DEX
    OPT --> PBTEST
```

Sources: [libyara/modules/module_list](), [Makefile.am:86-128](), [configure.ac:148-194]()

## Building on Windows

### Using Visual Studio

YARA includes project files for Visual Studio 2015 and 2017 in the `windows/vs2015` and `windows/vs2017` directories. To build YARA using Visual Studio:

1. Open the solution file (`.sln`) in the corresponding directory
2. Select the desired configuration (Debug/Release) and platform (x86/x64)
3. Build the solution

The Visual Studio projects use NuGet to manage dependencies such as OpenSSL and Jansson. The NuGet configuration is specified in `windows/vs2017/NuGet.Config`.

Sources: [windows/vs2015/libyara/libyara.vcxproj](), [windows/vs2017/libyara/libyara.vcxproj](), [windows/vs2017/NuGet.Config]()

### Using Package Managers

Alternative methods to install YARA on Windows include:

1. **vcpkg**: 
   ```
   git clone https://github.com/microsoft/vcpkg.git
   cd vcpkg
   .\bootstrap-vcpkg.bat
   .\vcpkg integrate install
   vcpkg install yara
   ```

2. **Scoop**: `scoop install yara`

3. **Chocolatey**: `choco install yara`

4. **Pre-compiled binaries**: Download from the [GitHub releases page](https://github.com/VirusTotal/yara/releases/latest)

Sources: [docs/gettingstarted.rst:79-105]()

## Advanced Configuration Options

### Configuring Process Scanning

YARA can scan processes in memory, but the implementation is platform-specific. The build system automatically selects the appropriate process scanning implementation based on the detected platform:

```mermaid
flowchart TD
    subgraph "Process Scanning"
        PROC["proc.c<br>Platform-independent interface"]
        
        subgraph "Platform-specific Implementations"
            WIN["windows.c<br>Windows implementation"]
            LINUX["linux.c<br>Linux implementation"]
            FREEBSD["freebsd.c<br>FreeBSD implementation"]
            OPENBSD["openbsd.c<br>OpenBSD implementation"]
            MACH["mach.c<br>macOS implementation"]
            NONE["none.c<br>Null implementation"]
        end
    end
    
    PROC --> WIN
    PROC --> LINUX
    PROC --> FREEBSD
    PROC --> OPENBSD
    PROC --> MACH
    PROC --> NONE
```

The process scanning can be disabled using the `--disable-proc-scan` option, which will use the null implementation.

Sources: [configure.ac:39-84](), [Makefile.am:254-276]()

### Crypto Configuration

YARA uses OpenSSL for cryptographic operations, but can fall back to platform-specific cryptographic APIs if OpenSSL is not available:

```mermaid
flowchart TD
    subgraph "Crypto Configuration"
        CHECK["Check for OpenSSL"]
        OPENSSL["OpenSSL Available"]
        NO_OPENSSL["OpenSSL Not Available"]
        
        subgraph "Alternative APIs"
            WINCRYPT["Windows Crypto API"]
            MACOS["macOS Common Crypto API"]
            NO_CRYPTO["No Crypto Functions"]
        end
        
        subgraph "Features"
            HASH_MOD["Hash Module Enabled"]
            AUTH_MOD["Authenticode Module Enabled"]
            PE_FEATURES["Advanced PE Features"]
        end
    end
    
    CHECK --> OPENSSL
    CHECK --> NO_OPENSSL
    
    OPENSSL --> HASH_MOD
    OPENSSL --> AUTH_MOD
    OPENSSL --> PE_FEATURES
    
    NO_OPENSSL --> WINCRYPT
    NO_OPENSSL --> MACOS
    NO_OPENSSL --> NO_CRYPTO
    
    WINCRYPT --> HASH_MOD
    MACOS --> HASH_MOD
    NO_CRYPTO -.-> NO_HASH["Hash Module Disabled"]
```

You can explicitly require OpenSSL with the `--with-crypto` option.

Sources: [configure.ac:282-364]()

## Build Configurations for Different Platforms

The following diagram shows the platform-specific build configurations and preprocessor definitions:

```mermaid
flowchart TD
    subgraph "Platform Detection"
        HOST["Host Platform Detection<br>AC_CANONICAL_HOST"]
    end
    
    subgraph "Platform-specific Configuration"
        WIN["Windows<br>CFLAGS += -DUSE_WINDOWS_PROC"]
        LINUX["Linux<br>CFLAGS += -DUSE_LINUX_PROC"]
        FREEBSD["FreeBSD<br>CFLAGS += -DUSE_FREEBSD_PROC"]
        OPENBSD["OpenBSD<br>CFLAGS += -DUSE_OPENBSD_PROC"]
        MACOS["macOS<br>CFLAGS += -DUSE_MACH_PROC"]
        OTHER["Other Platforms<br>CFLAGS += -DUSE_NO_PROC"]
    end
    
    HOST --> WIN
    HOST --> LINUX
    HOST --> FREEBSD
    HOST --> OPENBSD
    HOST --> MACOS
    HOST --> OTHER
```

Sources: [configure.ac:39-84]()

## Testing

YARA includes a comprehensive test suite that can be run with the `make check` command. The tests are defined in the `Makefile.am` file and include:

| Test | Purpose |
|------|---------|
| test-arena | Tests the arena allocator |
| test-alignment | Tests memory alignment issues |
| test-atoms | Tests atom extraction |
| test-api | Tests the C API |
| test-rules | Tests rule compilation and matching |
| test-pe | Tests the PE module |
| test-elf | Tests the ELF module |
| test-version | Tests version information |
| test-bitmask | Tests bitmask operations |
| test-math | Tests the math module |
| test-stack | Tests the stack implementation |
| test-re-split | Tests regex splitting |
| test-async | Tests asynchronous scanning |
| test-string | Tests string operations |

Additional module-specific tests are run if the corresponding modules are enabled.

Sources: [Makefile.am:306-405](), [.github/workflows/build.yml]()

## Version Information

YARA version information is defined in `libyara/include/yara/libyara.h`:

```c
#define YR_MAJOR_VERSION 4
#define YR_MINOR_VERSION 5
#define YR_MICRO_VERSION 2
```

The version is used in various places, including the `configure.ac` file and documentation.

Sources: [libyara/include/yara/libyara.h:35-37](), [configure.ac:1](), [docs/conf.py:54-56]()

## Common Configuration Scenarios

Here are some common build configurations:

### Basic Build with Default Options

```
./configure
make
sudo make install
```

### Build with All Optional Modules

```
./configure --enable-cuckoo --enable-magic --enable-macho --enable-dex
make
sudo make install
```

### Debug Build with Address Sanitizer

```
./configure --enable-debug --enable-address-sanitizer
make
```

### Build for Production with Profiling

```
./configure --enable-profiling --disable-debug
make
```

Sources: [.github/workflows/build.yml:14-15](), [docs/gettingstarted.rst:28-60]()

---

