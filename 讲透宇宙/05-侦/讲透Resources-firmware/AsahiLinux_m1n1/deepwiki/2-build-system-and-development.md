<!-- source: DeepWiki mcp.deepwiki.com · repo AsahiLinux/m1n1 · page 2 Build System and Development · fetched 2026-11-16 -->

# Build System and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/installer.yml](.github/workflows/installer.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.gitmodules](.gitmodules)
- [3rdparty_licenses/LICENSE.BSD-3.dwc3](3rdparty_licenses/LICENSE.BSD-3.dwc3)
- [3rdparty_licenses/LICENSE.OFL-1.1](3rdparty_licenses/LICENSE.OFL-1.1)
- [CODEOWNERS](CODEOWNERS)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [README.md](README.md)
- [data/bootlogo_128.bin](data/bootlogo_128.bin)
- [data/bootlogo_256.bin](data/bootlogo_256.bin)
- [data/makelogo.sh](data/makelogo.sh)
- [docker-compose.yml](docker-compose.yml)
- [font/README.md](font/README.md)
- [font/SourceCodePro-Bold.ttf](font/SourceCodePro-Bold.ttf)
- [font/font.bin](font/font.bin)
- [font/font_retina.bin](font/font_retina.bin)
- [font/makefont.sh](font/makefont.sh)
- [proxyclient/m1n1/toolchain.py](proxyclient/m1n1/toolchain.py)
- [pytest.ini](pytest.ini)
- [requirements.ini](requirements.ini)
- [requirements.txt](requirements.txt)
- [rust/Cargo.lock](rust/Cargo.lock)
- [rust/Cargo.toml](rust/Cargo.toml)
- [rust/src/chainload.rs](rust/src/chainload.rs)
- [rust/src/dlmalloc.rs](rust/src/dlmalloc.rs)
- [rust/src/lib.rs](rust/src/lib.rs)
- [src/kboot.c](src/kboot.c)
- [src/main.c](src/main.c)
- [src/usb_dwc3_regs.h](src/usb_dwc3_regs.h)
- [tests/python/.gitkeep](tests/python/.gitkeep)
- [tests/python/test_proxyclient/test_m1n1/test_toolchain.py](tests/python/test_proxyclient/test_m1n1/test_toolchain.py)
- [tools/kmutil.sh](tools/kmutil.sh)
- [version.sh](version.sh)

</details>



## Purpose and Scope

This document describes the build infrastructure for m1n1, including the cross-compilation toolchain setup, build targets, C and Rust integration, configuration system, and development workflow. The build system is primarily driven by a single top-level `Makefile` that handles cross-platform compilation, multiple architectures, and hybrid C/Rust code generation.

For information about the boot entry point and initialization sequence after m1n1 is built, see [Boot Entry Point and Main Flow]().

---

## Toolchain Configuration

The build system automatically detects the host platform and configures the appropriate cross-compilation toolchain for building ARM64 code.

### Platform Detection and Compiler Selection

```mermaid
flowchart TD
    Start["Build Start"]
    DetectOS{"uname == Darwin?"}
    UseBrew["Set USE_CLANG=1<br/>Detect brew toolchain"]
    FindLLVM["TOOLCHAIN = brew --prefix llvm"]
    CheckLLD{"ld.lld in TOOLCHAIN?"}
    SetLLDDir1["LLDDIR = TOOLCHAIN"]
    SetLLDDir2["LLDDIR = brew --prefix lld"]
    DetectArch{"uname -m == aarch64?"}
    SetArchEmpty["ARCH = (empty)"]
    SetArchCross["ARCH = aarch64-linux-gnu-"]
    CheckClang{"USE_CLANG == 1?"}
    SetClang["CC = clang --target=ARCH<br/>LD = ld.lld<br/>OBJCOPY = llvm-objcopy"]
    SetGCC["CC = ARCH-gcc<br/>LD = ARCH-ld<br/>OBJCOPY = ARCH-objcopy"]
    Done["Toolchain Configured"]
    
    Start --> DetectOS
    DetectOS -->|Yes| UseBrew
    DetectOS -->|No| DetectArch
    UseBrew --> FindLLVM
    FindLLVM --> CheckLLD
    CheckLLD -->|Yes| SetLLDDir1
    CheckLLD -->|No| SetLLDDir2
    SetLLDDir1 --> DetectArch
    SetLLDDir2 --> DetectArch
    DetectArch -->|Yes| SetArchEmpty
    DetectArch -->|No| SetArchCross
    SetArchEmpty --> CheckClang
    SetArchCross --> CheckClang
    CheckClang -->|Yes| SetClang
    CheckClang -->|No| SetGCC
    SetClang --> Done
    SetGCC --> Done
```

**Toolchain Detection:**
- [Makefile:3-14]() - macOS (Darwin) detection using `uname` and Homebrew toolchain discovery via `llvm-config`.
- [Makefile:27-31]() - Architecture detection for native ARM64 vs. cross-compilation.
- [Makefile:33-47]() - Compiler and linker tool selection based on `USE_CLANG` variable.

**Key Variables:**
- `TOOLCHAIN` - Base path for compiler binaries (from Homebrew on macOS) [Makefile:13]().
- `LLDDIR` - Separate path for LLD linker if not co-located with LLVM [Makefile:18]().
- `ARCH` - Target architecture prefix for cross-compilation tools [Makefile:30]().
- `USE_CLANG` - Flag to use Clang/LLVM toolchain vs. GCC [Makefile:33]().

Sources: [Makefile:1-50](), [proxyclient/m1n1/toolchain.py:120-162]()

---

## Compilation Flags

The build system uses carefully configured compiler flags to produce freestanding ARM64 code suitable for bare-metal execution.

### Base Compiler Flags

| Flag Category | Flags | Purpose |
|--------------|-------|---------|
| **Optimization** | `-O2` | Balance code size and performance [Makefile:59](). |
| **Warnings** | `-Wall -Wundef -Werror=strict-prototypes` | Strict error checking [Makefile:59-60](). |
| **Code Generation** | `-fno-common -fno-PIE -ffreestanding -fpic` | Position-independent freestanding code [Makefile:59-62](). |
| **Sections** | `-ffunction-sections -fdata-sections` | Enable dead code elimination [Makefile:62](). |
| **Include Paths** | `-nostdinc -isystem` | Custom include paths, no standard library [Makefile:63](). |
| **ARM Specific** | `-mstrict-align -march=armv8.2-a` | ARMv8.2-A with strict alignment [Makefile:64](). |
| **Stack Protection** | `-fno-stack-protector` | Disable stack canaries (no runtime support) [Makefile:64](). |

**Flag Definitions:**
- [Makefile:59-65]() - `BASE_CFLAGS` used for most compilation units.
- [Makefile:67]() - `CFLAGS` adds `-mgeneral-regs-only` to prevent implicit FP register usage in core code.
- [Makefile:88-90]() - `LDFLAGS` for linking position-independent executable with garbage collection.

### Special Compilation Requirements

```mermaid
graph TB
    Sources["Source Files"]
    StdObjects["Standard Objects<br/>OBJECTS list"]
    FPObjects["FP Objects<br/>FP_OBJECTS list"]
    RustLib["Rust Library"]
    
    StdCompile["Compile with CFLAGS<br/>-mgeneral-regs-only"]
    FPCompile["Compile with BASE_CFLAGS<br/>FP registers allowed"]
    RustCompile["cargo build<br/>aarch64-unknown-none-softfloat"]
    
    StdObjFiles["build/*.o"]
    FPObjFiles["build/kboot_gpu.o<br/>build/math/*.o"]
    RustLibFile["build/librust.a"]
    
    Linker["ld / ld.lld"]
    ElfFile["m1n1.elf / m1n1-raw.elf"]
    
    Sources --> StdObjects
    Sources --> FPObjects
    Sources --> RustLib
    
    StdObjects --> StdCompile
    FPObjects --> FPCompile
    RustLib --> RustCompile
    
    StdCompile --> StdObjFiles
    FPCompile --> FPObjFiles
    RustCompile --> RustLibFile
    
    StdObjFiles --> Linker
    FPObjFiles --> Linker
    RustLibFile --> Linker
    
    Linker --> ElfFile
```

**Floating-Point Code Handling:**
- [Makefile:182-187]() - `FP_OBJECTS` defined for GPU code and math library (expf, powf).
- [Makefile:225-230]() - Special compilation rule using `BASE_CFLAGS` instead of `CFLAGS`.
- **Purpose:** GPU initialization code (`kboot_gpu.o`) and math functions require floating-point registers, while exception handlers and most kernel code must avoid them to prevent register corruption without context switching.

Sources: [Makefile:59-67](), [Makefile:182-230]()

---

## Build Targets and Artifacts

### Build Process Flow

```mermaid
flowchart LR
    subgraph "Source Files"
        CSrc["C Sources<br/>src/*.c"]
        AsmSrc["Assembly<br/>src/*.S"]
        RustSrc["Rust Sources<br/>rust/src/**/*.rs"]
        ExtLib["External Libs<br/>libfdt, minilzlib, etc."]
    end
    
    subgraph "Object Files"
        CObj["build/*.o"]
        AsmObj["build/*_asm.o"]
        RustObj["build/librust.a"]
        ExtObj["build/libfdt/*.o<br/>build/minilzlib/*.o"]
    end
    
    subgraph "Linked Binaries"
        ELF["build/m1n1.elf"]
        RawELF["build/m1n1-raw.elf"]
    end
    
    subgraph "Final Artifacts"
        Macho["build/m1n1.macho<br/>(Mach-O format)"]
        Bin["build/m1n1.bin<br/>(Raw binary)"]
    end
    
    CSrc --> CObj
    AsmSrc --> AsmObj
    RustSrc --> RustObj
    ExtLib --> ExtObj
    
    CObj --> ELF
    AsmObj --> ELF
    RustObj --> ELF
    ExtObj --> ELF
    
    CObj --> RawELF
    AsmObj --> RawELF
    RustObj --> RawELF
    ExtObj --> RawELF
    
    ELF --> Macho
    RawELF --> Bin
```

**Primary Build Targets:**

| Target | Format | Purpose | Generation |
|--------|--------|---------|------------|
| `m1n1.macho` | Mach-O | Loaded by Apple Boot ROM (iBoot) [README.md:27]() | [Makefile:249-251]() |
| `m1n1.bin` | Raw Binary | Alternative chainloading/debugging [README.md:54-58]() | [Makefile:254-266]() |
| `m1n1.elf` | ELF | PIE executable with standard linking | [Makefile:241-243]() |
| `m1n1-raw.elf` | ELF | Raw linked executable for binary conversion | [Makefile:245-247]() |

**Object File Categories:**
- [Makefile:111-180]() - `OBJECTS` list: core m1n1 functionality and embedded 3rd party libs.
- [Makefile:182-187]() - `FP_OBJECTS` list: floating-point code.
- [Makefile:92-102]() - External library objects (minilzlib, tinf, dlmalloc, libfdt).
- [Makefile:104-109]() - DCP (Display Controller Processor) firmware interfaces.

Sources: [Makefile:111-180](), [Makefile:241-266]()

---

## Source File Organization

### Source Directory Structure

```mermaid
graph TB
    Root["m1n1 Repository"]
    
    SrcDir["src/<br/>(C source files)"]
    RustDir["rust/<br/>(Rust crate)"]
    DataDir["data/<br/>(Binary assets)"]
    SysIncDir["sysinc/<br/>(System headers)"]
    ExtLib["External Libraries"]
    
    SrcMain["main.c<br/>startup.c<br/>start.S"]
    SrcCore["Core: adt.c, aic.c, uart.c<br/>exception.c, utils.c"]
    SrcDrivers["Drivers: usb.c, nvme.c<br/>pcie.c, display.c"]
    SrcHV["Hypervisor: hv.c, hv_vm.c<br/>hv_exc.c, hv_asm.S"]
    SrcKboot["Boot: kboot.c, kboot_gpu.c<br/>payload.c"]
    SrcDCP["dcp/: DCP subsystem<br/>dpav_ep.c, system_ep.c"]
    SrcMath["math/: FP math library<br/>expf.c, powf.c"]
    
    RustSrcMain["src/lib.rs"]
    RustGPU["src/gpu/<br/>AGX GPU support"]
    RustHW["src/gpu/hw/<br/>Hardware definitions"]
    
    LibFDT["libfdt/<br/>Device tree library"]
    MiniLZ["minilzlib/<br/>LZMA decompression"]
    Tinf["tinf/<br/>DEFLATE decompression"]
    DLMalloc["dlmalloc/<br/>Memory allocator"]
    
    Root --> SrcDir
    Root --> RustDir
    Root --> DataDir
    Root --> SysIncDir
    Root --> ExtLib
    
    SrcDir --> SrcMain
    SrcDir --> SrcCore
    SrcDir --> SrcDrivers
    SrcDir --> SrcHV
    SrcDir --> SrcKboot
    SrcDir --> SrcDCP
    SrcDir --> SrcMath
    
    RustDir --> RustSrcMain
    RustDir --> RustGPU
    RustDir --> RustHW
    
    ExtLib --> LibFDT
    ExtLib --> MiniLZ
    ExtLib --> Tinf
    ExtLib --> DLMalloc
```

**File Categories by Function:**

| Category | Files | Purpose |
|----------|-------|---------|
| **Entry & Init** | `start.S`, `startup.c`, `main.c` | Boot entry and initialization [Makefile:151,168-169](). |
| **Hardware Abstraction** | `adt.c`, `aic.c`, `pmgr.c`, `dart.c` | Device discovery and management [Makefile:112,114,133,158](). |
| **Communication** | `uart.c`, `uartproxy.c`, `proxy.c`, `usb.c` | Host-device communication [Makefile:159,173-175](). |
| **Exception Handling** | `exception.c`, `exception_asm.S` | Exception vectors and handlers [Makefile:139](). |
| **Hypervisor** | `hv.c`, `hv_vm.c`, `hv_exc.c`, `hv_asm.S` | Virtualization support [Makefile:144](). |
| **Boot** | `kboot.c`, `kboot_gpu.c`, `payload.c` | Kernel/payload booting [Makefile:149,156,183](). |
| **Drivers** | `nvme.c`, `pcie.c`, `display.c`, `usb_dwc3.c` | Peripheral drivers [Makefile:137,155,157,175](). |
| **GPU (Rust)** | `rust/src/gpu/*.rs` | AGX GPU management [Makefile:212](). |

Sources: [Makefile:111-180]()

---

## Rust Integration

The build system integrates Rust code primarily for the AGX GPU subsystem and chainloading support, compiling it to a static library linked with the C binary.

### Rust Build Process

```mermaid
flowchart TB
    RustSources["rust/src/*.rs<br/>rust/src/gpu/*.rs<br/>rust/src/gpu/hw/*.rs"]
    CargoToml["rust/Cargo.toml<br/>rust/Cargo.lock"]
    
    CargoBuild["cargo build<br/>--target aarch64-unknown-none-softfloat<br/>--lib --release"]
    
    CheckBuildStd{"BUILDSTD=1?"}
    AddFlag["Add -Z build-std=alloc,core"]
    
    RustcBootstrap["RUSTC_BOOTSTRAP=1<br/>(Enable unstable features)"]
    
    TargetDir["build/aarch64-unknown-none-softfloat/<br/>release/librust.a"]
    
    CopyLib["Copy to build/librust.a"]
    
    LinkWithC["Link with C objects<br/>in ld step"]
    
    RustSources --> CargoBuild
    CargoToml --> CargoBuild
    CargoBuild --> CheckBuildStd
    CheckBuildStd -->|Yes| AddFlag
    CheckBuildStd -->|No| RustcBootstrap
    AddFlag --> RustcBootstrap
    RustcBootstrap --> TargetDir
    TargetDir --> CopyLib
    CopyLib --> LinkWithC
```

**Rust Compilation Configuration:**
- [Makefile:1]() - `RUSTARCH ?= aarch64-unknown-none-softfloat` defines the target triple.
- [Makefile:75]() - `export RUSTC_BOOTSTRAP=1` enables unstable Rust features in a `no_std` environment.
- [Makefile:77-81]() - Optional `-Z build-std` flag to rebuild `alloc` and `core` from source.
- [Makefile:212-217]() - Cargo invocation with target directory and release mode.
- [rust/src/lib.rs:33-35]() - Implements a global allocator using `DLMalloc` for the Rust environment.

**Rust Features:**
- `chainload` feature: Enables GPT and NVMe support in Rust [rust/src/lib.rs:15-23]().
- GPU support: AGX management is primarily implemented in Rust [rust/src/lib.rs:21]().

Sources: [Makefile:1, 75-81, 212-217](), [rust/src/lib.rs:1-54]()

---

## Configuration System

The build system generates configuration headers that embed build-time information and compile-time feature flags into the binary.

### Configuration Header Generation

**Build Tag Generation:**
- [Makefile:271-275]() - `build-tag` target invokes `version.sh` script.
- [src/main.c:35-37]() - Version string embedded in binary with special marker `##m1n1_ver##` and `BUILD_TAG`.

**Configuration Flags:**
- [Makefile:69-72]() - `CFG` variable accumulates feature flags (e.g., `RELEASE`).
- [Makefile:277-281]() - `build-cfg` target generates `#define` statements in `build/build_cfg.h`.
- [src/main.c:3]() - `build_cfg.h` included for conditional compilation.

Sources: [Makefile:69-72, 271-281](), [src/main.c:3, 35-37]()

---

## CI/CD and Docker Support

### CI/CD Pipelines
m1n1 uses GitHub Actions for automated testing and building.
- **build.yml**: Compiles m1n1 with `CHAINLOADING=1` and uploads artifacts [build.yml:3-43]().
- **installer.yml**: Builds a UEFI-only `boot.bin` by concatenating m1n1, device trees, and U-Boot [installer.yml:3-97]().
- **test.yml**: Runs Python-based tests using `pytest` across Ubuntu and macOS [test.yml:1-67]().
- **main.yml**: Performs format checks for both C (`clang-format`) and Rust (`cargo fmt`) [main.yml:3-45]().

### Docker Support
The repository provides a `Dockerfile` and `docker-compose.yml` to ensure a consistent build environment.
- [Dockerfile:1-12]() - Installs `gcc-aarch64-linux-gnu`, `rustup`, and `aarch64-unknown-none-softfloat` target.
- [README.md:31-41]() - Instructions for building using `podman-compose` or `docker-compose`.

Sources: [.github/workflows/build.yml](), [.github/workflows/installer.yml](), [.github/workflows/test.yml](), [Dockerfile](), [docker-compose.yml]()

---

## Testing Infrastructure

The testing infrastructure includes both host-side Python tests and an assembly JIT for on-device testing.

### Host-side Testing
- [test.yml:30-39]() - Python dependencies (`pytest`, `requirements.txt`) are installed in CI.
- [proxyclient/m1n1/asm.py:11-56]() - `BaseAsm` and `ARMAsm` classes allow for assembling ARM64 snippets on the host, compiling them via the toolchain, and extracting binary data for injection into the target.

### Toolchain Abstraction in Python
- [proxyclient/m1n1/toolchain.py:99-184]() - `Toolchain` class replicates the Makefile's logic for finding compilers (GCC or Clang) on the host system to support the Python client's assembly and compilation features.

Sources: [.github/workflows/test.yml](), [proxyclient/m1n1/asm.py](), [proxyclient/m1n1/toolchain.py]()

---

