<!-- source: DeepWiki mcp.deepwiki.com · repo panda-re/panda · page 3 Building and Configuration · fetched 2026-11-16 -->

# Building and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [Makefile.objs](Makefile.objs)
- [Makefile.target](Makefile.target)
- [configure](configure)
- [crypto/Makefile.objs](crypto/Makefile.objs)
- [crypto/random-platform.c](crypto/random-platform.c)
- [default-configs/sparc-softmmu.mak](default-configs/sparc-softmmu.mak)
- [docs/qemu-ga-ref.texi](docs/qemu-ga-ref.texi)
- [docs/qemu-qmp-ref.texi](docs/qemu-qmp-ref.texi)
- [docs/qemu_logo.pdf](docs/qemu_logo.pdf)
- [rules.mak](rules.mak)
- [tests/.gitignore](tests/.gitignore)
- [tests/Makefile.include](tests/Makefile.include)
- [tests/prom-env-test.c](tests/prom-env-test.c)

</details>



This page provides instructions for building PANDA (Platform for Architecture-Neutral Dynamic Analysis) from source code and explains the available configuration options. If you're looking for information about PANDA's architecture, see [Architecture](#2).

## Building PANDA from Source

PANDA's build system is based on QEMU's with modifications to support dynamic analysis capabilities. This section explains how to build PANDA from source.

### Build Prerequisites

Before building PANDA, make sure you have the following dependencies installed:

| Category | Dependencies |
|----------|-------------|
| Build tools | gcc/g++, make, pkg-config, git |
| Libraries | zlib, glib, pixman, libtool |
| Optional | llvm (for LLVM plugins), protobuf (for record/replay) |

#### Installing Dependencies on Ubuntu/Debian

```bash
sudo apt-get update
sudo apt-get install build-essential git
sudo apt-get install zlib1g-dev libglib2.0-dev libpixman-1-dev libtool
sudo apt-get install llvm-11-dev libprotobuf-dev protobuf-compiler
```

For other distributions, use the appropriate package manager and package names.

Sources: [configure:1-500]()

### Basic Build Process

PANDA uses a standard autotools-like build process with a configure script followed by make:

```bash
git clone https://github.com/panda-re/panda.git
cd panda
./configure --target-list="x86_64-softmmu" --enable-llvm
make -j$(nproc)
```

This builds PANDA for the x86_64 architecture. After the build completes, you will find executables in the current directory named `panda-system-<target>` (e.g., `panda-system-x86_64`).

Sources: [Makefile:382-390](), [Makefile.target:15-25]()

### Build System Overview

The following diagram illustrates PANDA's build system architecture:

```mermaid
graph TD
    subgraph "Configuration Phase"
        Configure["./configure script"]
        ConfigOpts["Configuration Options"]
        HostDetect["Host System Detection"]
        
        Configure --> ConfigOpts
        Configure --> HostDetect
        
        ConfigOpts --> GenConfigFiles["Generate Config Files"]
        HostDetect --> GenConfigFiles
        
        GenConfigFiles --> ConfigHostMak["config-host.mak"]
        GenConfigFiles --> ConfigHostH["config-host.h"]
        GenConfigFiles --> ConfigTargetMak["config-target.mak"]
    end
    
    subgraph "Build Phase"
        MainMake["Makefile"]
        RulesMak["rules.mak"]
        MakeObjs["Makefile.objs"]
        MakeTarget["Makefile.target"]
        PandaMake["panda/Makefile.panda"]
        
        ConfigHostMak --> MainMake
        ConfigHostH --> MainMake
        ConfigTargetMak --> MakeTarget
        
        MainMake --> RulesMak
        MainMake --> MakeObjs
        MainMake --> MakeTarget
        MainMake --> PandaMake
        
        MakeTarget --> BinaryOutput["panda-system-* binary"]
        PandaMake --> PluginsBuild["PANDA Plugins"]
    end
```

Sources: [Makefile:1-50](), [Makefile.target:1-40](), [rules.mak:1-30]()

## Configuration Options

PANDA's `configure` script supports numerous options to customize the build. Some of the most important options are:

### Target Architecture Options

| Option | Description |
|--------|-------------|
| `--target-list` | Comma-separated list of targets to build (e.g., `x86_64-softmmu,i386-softmmu`) |
| `--cpu` | Specify the host CPU to optimize for |
| `--enable-debug` | Build with debugging information |

### PANDA-specific Options

| Option | Description |
|--------|-------------|
| `--enable-llvm` | Enable LLVM support for JIT and plugins |
| `--with-llvm=PATH` | Path to LLVM installation (default: `/usr/lib/llvm-11`) |
| `--extra-plugins-path=PATH` | Additional path to look for plugins |
| `--disable-panda` | Build regular QEMU without PANDA extensions |

### General Build Options

| Option | Description |
|--------|-------------|
| `--prefix=PATH` | Installation prefix (default: `/usr/local`) |
| `--extra-cflags=FLAGS` | Additional compiler flags |
| `--extra-ldflags=FLAGS` | Additional linker flags |
| `--enable-werror` | Treat compiler warnings as errors |

Sources: [configure:854-1327](), [configure:427-453]()

## The Configure Script

The configure script is the starting point of the build process. It performs the following tasks:

1. Detects the host system and available tools
2. Processes command-line options
3. Checks for required and optional dependencies
4. Generates configuration files for the build

```mermaid
flowchart TD
    subgraph "Configure Script Flow"
        Start["./configure [options]"] --> DetectHost["Detect Host System"]
        DetectHost --> CheckCompilers["Check Compilers"]
        CheckCompilers --> CheckLibs["Check Libraries"]
        CheckLibs --> ProcessOpts["Process Options"]
        ProcessOpts --> GenConfig["Generate Configuration"]
        GenConfig --> End["Exit"]
    end
    
    subgraph "Generated Files"
        GenConfig --> ConfigHost["config-host.mak"]
        GenConfig --> ConfigHeader["config-host.h"]
        GenConfig --> MakeVars["Build Variables"]
    end
```

The configure script creates several configuration files:

- `config-host.mak`: Make variables for the build system
- `config-host.h`: C header with feature defines
- `config-target.mak`: Target-specific configurations
- `config-devices.mak`: Device configurations

Sources: [configure:500-600](), [configure:1385-1435]()

## Building PANDA Plugins

PANDA has a powerful plugin system for extending its functionality. Plugins are built as shared libraries (`.so` files) that can be loaded at runtime.

The build system automatically builds plugins defined in the `panda/plugins` directory:

```mermaid
graph TD
    subgraph "Plugin Build Process"
        PluginDir["panda/plugins/*/"] --> MakePanda["panda/Makefile.panda"]
        MakePanda --> CompileObj["Compile Plugin Objects"]
        CompileObj --> LinkSO["Link Shared Object"]
        LinkSO --> PluginSO["panda_*.so"]
        
        PluginSO --> Install["Install Plugin"]
    end
```

Plugins can depend on each other and specify additional compiler flags in their makefiles.

Sources: [Makefile.target:86-90](), [Makefile:312-315]()

## Installation

After building, you can install PANDA and its plugins with:

```bash
make install
```

This installs:
- PANDA binaries to `$PREFIX/bin/`
- Plugins to `$PREFIX/lib/panda/$TARGET_ARCH/`
- Support files to `$PREFIX/share/panda/`

The default installation prefix is `/usr/local` but can be changed with the `--prefix` option to configure.

Sources: [Makefile:655-689](), [Makefile.target:257-298]()

## Advanced Configuration

### Cross-Compilation

To cross-compile PANDA for a different architecture:

```bash
./configure --cross-prefix=aarch64-linux-gnu- --target-list="aarch64-softmmu"
make
```

### Custom Compiler Flags

Add custom compiler flags with:

```bash
./configure --extra-cflags="-O3 -march=native" --extra-ldflags="-static"
```

Sources: [configure:435-447](), [rules.mak:70-99]()

### Building Specific Targets

Build only specific targets with:

```bash
# Configure with multiple targets
./configure --target-list="x86_64-softmmu,i386-softmmu,arm-softmmu"

# Build just one target
make -C x86_64-softmmu
```

## Troubleshooting

### Common Build Issues

| Issue | Solution |
|-------|----------|
| Missing dependencies | Install required packages mentioned in prerequisites |
| LLVM version mismatch | Use `--with-llvm=/path/to/llvm` to specify LLVM path |
| Compiler errors | Check compiler version (GCC 5+ recommended) |
| Make errors | Try running make with `-j1` to see detailed errors |

### Debugging the Build Process

To see what the build is doing, use:

```bash
make V=1
```

This shows the full commands being executed.

Sources: [rules.mak:132-138]()

## Summary

Building PANDA involves:
1. Installing prerequisites
2. Running `./configure` with appropriate options
3. Running `make` to build the binaries and plugins
4. Optionally, installing with `make install`

The build system is modular and allows for extensive customization through configure options and make targets.

---

