<!-- source: DeepWiki mcp.deepwiki.com · repo tinygo-org/tinygo · page 5 Build System · fetched 2026-11-17 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.github/workflows/build-macos.yml](.github/workflows/build-macos.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/linux.yml](.github/workflows/linux.yml)
- [.github/workflows/llvm.yml](.github/workflows/llvm.yml)
- [.github/workflows/windows.yml](.github/workflows/windows.yml)
- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [GNUmakefile](GNUmakefile)
- [README.md](README.md)
- [builder/builtins.go](builder/builtins.go)
- [builder/commands.go](builder/commands.go)
- [builder/config.go](builder/config.go)
- [builder/error.go](builder/error.go)
- [builder/mingw-w64.go](builder/mingw-w64.go)
- [builder/musl.go](builder/musl.go)
- [builder/picolibc.go](builder/picolibc.go)
- [builder/tools.go](builder/tools.go)
- [compiler/syscall.go](compiler/syscall.go)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [lib/picolibc-stdio.c](lib/picolibc-stdio.c)
- [src/runtime/debug/debug.go](src/runtime/debug/debug.go)
- [testdata/errors/linker-flashoverflow.go](testdata/errors/linker-flashoverflow.go)
- [testdata/errors/linker-ramoverflow.go](testdata/errors/linker-ramoverflow.go)
- [testdata/errors/linker-undefined.go](testdata/errors/linker-undefined.go)

</details>



The TinyGo build system is responsible for compiling the TinyGo compiler, its dependencies, libraries, and toolchain. It orchestrates the entire build process from fetching source code to producing installable binaries for various platforms and targets. This document explains the architecture and components of the build system, and how they work together to create TinyGo.

For information about the compiler's internal architecture and how the code is transformed, see [Compiler Architecture](#2).

## Architecture Overview

TinyGo's build system is primarily implemented using GNU Make, with supporting code in Go. The build system handles various aspects including LLVM integration, library management, cross-compilation support, and device-specific code generation.

Diagram: Build System Architecture
```mermaid
graph TD
    User["User"] -->|"make tinygo"| Makefile["GNUmakefile"]
    
    Makefile --> LLVM["LLVM Build"]
    Makefile --> Libraries["Libraries"]
    Makefile --> TinyGo["TinyGo Compiler"]
    Makefile --> Tests["Tests"]
    
    LLVM --> LLVMSource["Fetch LLVM Source"]
    LLVM --> LLVMBuild["Build LLVM/Clang/LLD"]
    
    Libraries --> CompilerRT["compiler-rt"]
    Libraries --> Picolibc["picolibc"]
    Libraries --> WASILibc["wasi-libc"]
    Libraries --> MinGW["MinGW-w64"]
    Libraries --> Musl["musl"]
    
    TinyGo --> GenDevice["Generate Device Code"]
    TinyGo --> BuildCompiler["Build Compiler"]
    
    Tests --> UnitTests["Unit Tests"]
    Tests --> StdlibTests["Standard Library Tests"]
    Tests --> SmokeTests["Smoke Tests"]
```

Sources: [GNUmakefile], [.github/workflows/linux.yml], [.github/workflows/windows.yml], [.github/workflows/build-macos.yml]

## Build Process

The TinyGo build process consists of several steps, managed by the GNUmakefile. The process is designed to handle different operating systems, architectures, and target platforms.

Diagram: Build Process Flow
```mermaid
flowchart TD
    Start["Start Build"] --> LLVMSource["Fetch LLVM Source\nmake llvm-source"]
    LLVMSource --> LLVMBuild["Build LLVM/Clang/LLD\nmake llvm-build"]
    LLVMBuild --> Binaryen["Build Binaryen\nmake binaryen"]
    Binaryen --> WASILibc["Build wasi-libc\nmake wasi-libc"]
    WASILibc --> GenDevice["Generate Device Code\nmake gen-device"]
    GenDevice --> BuildTinyGo["Build TinyGo Compiler\nmake tinygo"]
    BuildTinyGo --> Tests["Run Tests\nmake test"]
    Tests --> Release["Create Release Artifacts\nmake release"]
```

Sources: [GNUmakefile:3-10], [GNUmakefile:293-297]

### Prerequisites

To build TinyGo, you need:

- Go 1.19-1.24 (supported version range)
- Git (for submodules)
- CMake and Ninja (for LLVM build)
- Python 3 (for LLVM build scripts)
- Appropriate C/C++ toolchain for your platform

### Main Build Commands

| Command | Description |
|---------|-------------|
| `make` or `make all` | Build the TinyGo compiler |
| `make llvm-source` | Fetch LLVM source code |
| `make llvm-build` | Build LLVM, Clang, and LLD |
| `make binaryen` | Build Binaryen WebAssembly optimizer |
| `make wasi-libc` | Build wasi-libc sysroot |
| `make gen-device` | Generate device-specific code |
| `make test` | Run unit tests |
| `make tinygo-test` | Test standard library packages |
| `make smoketest` | Run smoke tests |
| `make release` | Create release artifacts |

Sources: [GNUmakefile:3-4], [GNUmakefile:293-297], [builder/config.go:27-36]

## LLVM Integration

TinyGo relies heavily on LLVM for code generation and optimization. The build system manages LLVM integration through several key mechanisms.

Diagram: LLVM Component Integration
```mermaid
graph TD
    TinyGo["TinyGo Compiler"] --> LLVM["LLVM Infrastructure"]
    
    LLVM --> LLVMCore["LLVM Core"]
    LLVM --> ClangLibs["Clang Libraries"]
    LLVM --> LLDLibs["LLD Libraries"]
    
    LLVMCore --> CodeGen["Code Generation"]
    LLVMCore --> Optimization["Optimization Passes"]
    LLVMCore --> BackendTargets["Backend Targets"]
    
    ClangLibs --> CGo["CGo Processing"]
    
    LLDLibs --> Linking["Linking"]
    
    BackendTargets --> x86["X86"]
    BackendTargets --> ARM["ARM/AArch64"]
    BackendTargets --> AVR["AVR"]
    BackendTargets --> RISCV["RISC-V"]
    BackendTargets --> WASM["WebAssembly"]
    BackendTargets --> Xtensa["Xtensa"]
```

Sources: [GNUmakefile:114], [GNUmakefile:246-247]

### LLVM Source and Build Management

TinyGo uses a fork of LLVM that includes support for the Xtensa architecture (used in ESP32 chips). The build system:

1. Clones the LLVM repository with Xtensa support:
   ```makefile
   $(LLVM_PROJECTDIR)/llvm:
       git clone -b xtensa_release_19.1.2 --depth=1 https://github.com/espressif/llvm-project $(LLVM_PROJECTDIR)
   ```

2. Configures LLVM with specific options for TinyGo:
   ```makefile
   $(LLVM_BUILDDIR)/build.ninja:
       mkdir -p $(LLVM_BUILDDIR) && cd $(LLVM_BUILDDIR) && cmake -G Ninja $(TINYGO_SOURCE_DIR)/$(LLVM_PROJECTDIR)/llvm "-DLLVM_TARGETS_TO_BUILD=X86;ARM;AArch64;AVR;Mips;RISCV;WebAssembly" "-DLLVM_EXPERIMENTAL_TARGETS_TO_BUILD=Xtensa" -DCMAKE_BUILD_TYPE=Release -DLIBCLANG_BUILD_STATIC=ON [...additional options...]
   ```

3. Builds only the necessary LLVM components:
   ```makefile
   NINJA_BUILD_TARGETS = clang llvm-config llvm-ar llvm-nm lld $(addprefix lib/lib,$(addsuffix .a,$(LIB_NAMES)))
   ```

Sources: [GNUmakefile:240-250], [GNUmakefile:169]

### LLVM Version Management

TinyGo supports multiple versions of LLVM (15-19), with a preference for newer versions. The build system autodetects available LLVM versions:

```makefile
LLVM_VERSIONS = 19 18 17 16 15
findLLVMTool = $(call detect,$(1),$(abspath llvm-build/bin/$(1)) $(foreach ver,$(LLVM_VERSIONS),$(call toolSearchPathsVersion,$(1),$(ver))) $(1))
CLANG ?= $(call findLLVMTool,clang)
LLVM_AR ?= $(call findLLVMTool,llvm-ar)
LLVM_NM ?= $(call findLLVMTool,llvm-nm)
```

Sources: [GNUmakefile:11-27]

## Library Management

TinyGo includes several libraries that provide essential functionality for different platforms. These libraries are built as part of the build process.

Diagram: Library Management
```mermaid
graph TD
    Libraries["Libraries"] --> CompilerRT["compiler-rt\n(LLVM Runtime)"]
    Libraries --> Picolibc["picolibc\n(Embedded C Library)"]
    Libraries --> WASILibc["wasi-libc\n(WebAssembly)"]
    Libraries --> MinGW["MinGW-w64\n(Windows)"]
    Libraries --> Musl["musl\n(Linux)"]
    
    CompilerRT --> GenericBuiltins["Generic Builtins"]
    CompilerRT --> ArchSpecificBuiltins["Architecture-Specific\nBuiltins"]
    
    Picolibc --> EmbeddedLibC["Embedded C Library"]
    Picolibc --> StringFunctions["String Functions"]
    Picolibc --> MathFunctions["Math Functions"]
    
    WASILibc --> WASISyscalls["WASI Syscalls"]
    MinGW --> WindowsAPIs["Windows APIs"]
    Musl --> LinuxLibC["Linux C Library"]
```

Sources: [builder/builtins.go], [builder/picolibc.go], [builder/musl.go], [builder/mingw-w64.go]

### Library Building Process

Each library is managed using a common `Library` interface in the Go code:

```go
type Library struct {
    name            string
    makeHeaders     func(target, includeDir string) error
    cflags          func(target, headerPath string) []string
    sourceDir       func() string
    librarySources  func(target string) ([]string, error)
    crt1Source      string
}
```

The library building process typically involves:

1. **Making Headers**: Creating necessary header files for the library
2. **Setting Compiler Flags**: Configuring the compiler with appropriate flags
3. **Selecting Sources**: Determining which source files to compile based on the target
4. **Compiling**: Building the library with the configured flags and sources

Sources: [builder/builtins.go:209-235], [builder/picolibc.go:13-59], [builder/musl.go:15-197]

### Key Libraries

1. **compiler-rt**: Provides runtime support functions required by LLVM-compiled code, such as 64-bit arithmetic on 32-bit platforms
   ```go
   var libCompilerRT = Library{
       name: "compiler-rt",
       // Configuration...
       librarySources: func(target string) ([]string, error) {
           builtins := append([]string{}, genericBuiltins...) // copy genericBuiltins
           switch compileopts.CanonicalArchName(target) {
           case "arm":
               builtins = append(builtins, aeabiBuiltins...)
           case "avr":
               builtins = append(builtins, avrBuiltins...)
           case "x86_64", "aarch64", "riscv64": // any 64-bit arch
               builtins = append(builtins, genericBuiltins128...)
           }
           return builtins, nil
       },
   }
   ```

2. **picolibc**: A compact C library for embedded systems
   ```go
   var libPicolibc = Library{
       name: "picolibc",
       // Configuration...
       librarySources: func(target string) ([]string, error) {
           sources := append([]string(nil), picolibcSources...)
           if !strings.HasPrefix(target, "avr") {
               // Small chips without long jumps can't compile many files
               sources = append(sources, picolibcSourcesLarge...)
           }
           return sources, nil
       },
   }
   ```

3. **wasi-libc**: Provides C library support for WebAssembly System Interface
   ```makefile
   wasi-libc: lib/wasi-libc/sysroot/lib/wasm32-wasi/libc.a
   lib/wasi-libc/sysroot/lib/wasm32-wasi/libc.a:
       @if [ ! -e lib/wasi-libc/Makefile ]; then echo "Submodules have not been downloaded. Please download them using:\n  git submodule update --init"; exit 1; fi
       cd lib/wasi-libc && $(MAKE) -j4 EXTRA_CFLAGS="-O2 -g -DNDEBUG -mnontrapping-fptoint -msign-ext" MALLOC_IMPL=none CC="$(CLANG)" AR=$(LLVM_AR) NM=$(LLVM_NM)
   ```

Sources: [builder/builtins.go:209-235], [builder/picolibc.go:13-59], [GNUmakefile:262-267]

## Device Code Generation

TinyGo supports a wide range of microcontrollers by generating device-specific code from SVD (System View Description) files provided by chip manufacturers.

Diagram: Device Code Generation Process
```mermaid
graph TD
    GenDevice["gen-device"] --> SVDFiles["SVD Files"]
    GenDevice --> GoCode["Device Go Code"]
    
    SVDFiles --> NRF["Nordic nRF"]
    SVDFiles --> STM32["STM32"]
    SVDFiles --> ESP["ESP32"]
    SVDFiles --> SAM["SAMD/SAME"]
    SVDFiles --> AVR["AVR"]
    SVDFiles --> RISCV["RISC-V"]
    SVDFiles --> RP["Raspberry Pi RP2040"]
    
    GoCode --> PeripheralDefinitions["Peripheral Definitions"]
    GoCode --> RegisterDefinitions["Register Definitions"]
    GoCode --> InterruptDefinitions["Interrupt Definitions"]
```

Sources: [GNUmakefile:188-238]

### Device Generation Tool

The device generation is performed by the `gen-device-svd` tool:

```makefile
build/gen-device-svd: ./tools/gen-device-svd/*.go
    $(GO) build -o $@ ./tools/gen-device-svd/

gen-device-nrf: build/gen-device-svd
    ./build/gen-device-svd -source=https://github.com/NordicSemiconductor/nrfx/tree/master/mdk lib/nrfx/mdk/ src/device/nrf/
    GO111MODULE=off $(GO) fmt ./src/device/nrf
```

The device generation process:
1. Parses SVD files that describe hardware registers and peripherals
2. Generates Go code with constants, structs, and functions for accessing hardware
3. Creates interrupt handlers and register manipulation code
4. Formats the generated code

Sources: [GNUmakefile:200-238]

## Cross-compilation Support

TinyGo supports cross-compilation for various targets, including microcontrollers, WebAssembly, and different operating systems.

Diagram: Cross-compilation Architecture
```mermaid
graph TD
    CrossCompilation["Cross-Compilation"] --> ToolchainSetup["Toolchain Setup"]
    CrossCompilation --> TargetSpecific["Target-Specific Code"]
    
    ToolchainSetup --> CROSS["CROSS Variable"]
    ToolchainSetup --> CompilerFlags["Compiler Flags"]
    ToolchainSetup --> LinkerFlags["Linker Flags"]
    
    TargetSpecific --> ARM["ARM Support"]
    TargetSpecific --> AArch64["AArch64 Support"]
    TargetSpecific --> WASM["WebAssembly Support"]
    TargetSpecific --> Windows["Windows Support"]
    
    CROSS --> ARMLinux["arm-linux-gnueabihf"]
    CROSS --> AArch64Linux["aarch64-linux-gnu"]
```

Sources: [GNUmakefile:80-110], [.github/workflows/linux.yml:282-413]

### Cross-compilation Configuration

Cross-compilation is configured through the `CROSS` variable in the GNUmakefile:

```makefile
ifneq ($(CROSS),)
    CC = $(CROSS)-gcc
    CXX = $(CROSS)-g++
    LLVM_OPTION += \
        -DCMAKE_C_COMPILER=$(CC) \
        -DCMAKE_CXX_COMPILER=$(CXX) \
        -DLLVM_DEFAULT_TARGET_TRIPLE=$(CROSS) \
        -DCROSS_TOOLCHAIN_FLAGS_NATIVE="-UCMAKE_C_COMPILER;-UCMAKE_CXX_COMPILER"
    ifeq ($(CROSS), arm-linux-gnueabihf)
        # Assume we're building on a Debian-like distro, with QEMU installed.
        LLVM_CONFIG_PREFIX = qemu-arm -L /usr/arm-linux-gnueabihf/
        # The CMAKE_SYSTEM_NAME flag triggers cross compilation mode.
        LLVM_OPTION += \
            -DCMAKE_SYSTEM_NAME=Linux \
            -DLLVM_TARGET_ARCH=ARM
        GOENVFLAGS = GOARCH=arm CC=$(CC) CXX=$(CXX) CGO_ENABLED=1
        BINARYEN_OPTION += -DCMAKE_C_COMPILER=$(CC) -DCMAKE_CXX_COMPILER=$(CXX)
    else ifeq ($(CROSS), aarch64-linux-gnu)
        # Similar configuration for AArch64
    else
        $(error Unknown cross compilation target: $(CROSS))
    endif
endif
```

Sources: [GNUmakefile:80-110]

### CI/CD Integration

The CI/CD workflows demonstrate how cross-compilation is used to build TinyGo for different platforms:

```yaml
build-linux-cross:
  # Build ARM Linux binaries, ready for release.
  strategy:
    matrix:
      goarch: [ arm, arm64 ]
      include:
        - goarch: arm64
          toolchain: aarch64-linux-gnu
          libc: arm64
        - goarch: arm
          toolchain: arm-linux-gnueabihf
          libc: armhf
```

Sources: [.github/workflows/linux.yml:282-413]

## Tool Chain Integration

The build system integrates with various external tools, primarily from the LLVM toolchain, configuring and invoking them as needed.

Diagram: Tool Chain Integration
```mermaid
graph TD
    ToolChain["Tool Chain"] --> Detection["Tool Detection"]
    ToolChain --> Invocation["Tool Invocation"]
    
    Detection --> CommandsMap["Commands Map"]
    CommandsMap --> ClangCmd["clang-{version}"]
    CommandsMap --> LLDCmd["ld.lld-{version}"]
    CommandsMap --> WasmLDCmd["wasm-ld-{version}"]
    
    Invocation --> RunCCompiler["runCCompiler()"]
    Invocation --> Link["link()"]
    
    RunCCompiler --> BuiltinOrExternal["Builtin or External Clang"]
    Link --> LinkerFlags["Linker Flags and Options"]
```

Sources: [builder/commands.go], [builder/tools.go]

### Tool Detection and Configuration

The build system detects and configures tools like Clang, LLD, and wasm-ld, with fallbacks for different platforms:

```go
func init() {
    llvmMajor := strings.Split(llvm.Version, ".")[0]
    commands["clang"] = []string{"clang-" + llvmMajor}
    commands["ld.lld"] = []string{"ld.lld-" + llvmMajor, "ld.lld"}
    commands["wasm-ld"] = []string{"wasm-ld-" + llvmMajor, "wasm-ld"}
    commands["lldb"] = []string{"lldb-" + llvmMajor, "lldb"}
    // Add the path to a Homebrew-installed LLVM for ease of use
    if runtime.GOOS == "darwin" {
        var prefix string
        switch runtime.GOARCH {
        case "amd64":
            prefix = "/usr/local/opt/llvm@" + llvmMajor + "/bin/"
        case "arm64":
            prefix = "/opt/homebrew/opt/llvm@" + llvmMajor + "/bin/"
        }
        commands["clang"] = append(commands["clang"], prefix+"clang-"+llvmMajor)
        // Additional tool configurations...
    }
    // Platform-specific paths...
}
```

Sources: [builder/commands.go:19-60]

### Tool Invocation

The build system provides functions to invoke tools with the appropriate settings:

```go
func runCCompiler(flags ...string) error {
    // Find the right command to run Clang.
    var cmd *exec.Cmd
    if hasBuiltinTools {
        // Compile this with the internal Clang compiler.
        cmd = exec.Command(os.Args[0], append([]string{"clang"}, flags...)...)
    } else {
        // Compile this with an external invocation of the Clang compiler.
        name, err := LookupCommand("clang")
        if err != nil {
            return err
        }
        cmd = exec.Command(name, flags...)
    }
    
    // Configure environment and run command...
}

func link(linker string, flags ...string) error {
    // We only support LLD.
    if linker != "ld.lld" && linker != "wasm-ld" {
        return fmt.Errorf("unexpected: linker %s should be ld.lld or wasm-ld", linker)
    }
    
    // Create and run command...
}
```

Sources: [builder/tools.go:15-56], [builder/tools.go:58-88]

## Testing Infrastructure

TinyGo includes a comprehensive testing infrastructure to validate the compiler, standard library, and programs across different platforms.

Diagram: Testing Infrastructure
```mermaid
graph TD
    Testing["Testing Infrastructure"] --> TestTypes["Test Types"]
    Testing --> Platforms["Test Platforms"]
    
    TestTypes --> UnitTests["Unit Tests\nmake test"]
    TestTypes --> StdlibTests["Standard Library Tests\nmake tinygo-test"]
    TestTypes --> SmokeTests["Smoke Tests\nmake smoketest"]
    TestTypes --> CorpusTests["External Corpus Tests\nmake test-corpus"]
    
    Platforms --> NativePlatform["Native Platform"]
    Platforms --> WASM["WebAssembly/WASI"]
    Platforms --> Baremetal["Baremetal/QEMU"]
    
    StdlibTests --> FastTests["Fast Tests"]
    StdlibTests --> SlowTests["Slow Tests"]
    
    SmokeTests --> ExamplePrograms["Example Programs"]
    SmokeTests --> BoardTargets["Target Boards"]
```

Sources: [GNUmakefile:297-531]

### Test Commands and Packages

The build system defines various test targets and package sets to test different components:

```makefile
# Test known-working standard library packages.
tinygo-test:
    $(TINYGO) test $(TEST_PACKAGES_HOST) $(TEST_PACKAGES_SLOW)
    @# io/fs requires os.ReadDir, not yet supported on windows or wasi. It also
    @# requires a large stack-size. Hence, io/fs is only run conditionally.
ifeq ($(TEST_IOFS),true)
    $(TINYGO) test -stack-size=6MB io/fs
endif

tinygo-test-fast:
    $(TINYGO) test $(TEST_PACKAGES_HOST)
    
# Test on WebAssembly and WASI
tinygo-test-wasm:
    $(TINYGO) test -target wasm $(TEST_PACKAGES_WASM)
tinygo-test-wasi:
    $(TINYGO) test -target wasip1 $(TEST_PACKAGES_FAST) $(TEST_PACKAGES_SLOW) ./tests/runtime_wasi
```

The standard library packages to test are defined based on the platform:

```makefile
# Standard library packages that pass tests quickly on the current platform
ifeq ($(shell uname),Darwin)
TEST_PACKAGES_HOST := $(TEST_PACKAGES_FAST) $(TEST_PACKAGES_DARWIN)
TEST_IOFS := true
endif
ifeq ($(shell uname),Linux)
TEST_PACKAGES_HOST := $(TEST_PACKAGES_FAST) $(TEST_PACKAGES_LINUX)
TEST_IOFS := true
endif
ifeq ($(OS),Windows_NT)
TEST_PACKAGES_HOST := $(TEST_PACKAGES_FAST) $(TEST_PACKAGES_WINDOWS)
TEST_IOFS := false
endif
```

Sources: [GNUmakefile:467-497], [GNUmakefile:452-463]

### Smoke Testing

Smoke tests verify that TinyGo can compile and run basic programs for various targets:

```makefile
.PHONY: smoketest
smoketest: testchdir
    $(TINYGO) version
    $(TINYGO) targets > /dev/null
    # regression test for #2892
    cd tests/testing/recurse && ($(TINYGO) test ./... > recurse.log && cat recurse.log && test $$(wc -l < recurse.log) = 2 && rm recurse.log)
    # compile-only platform-independent examples
    cd tests/text/template/smoke && $(TINYGO) test -c && rm -f smoke.test
    # regression test for #2563
    cd tests/os/smoke && $(TINYGO) test -c -target=pybadge && rm smoke.test
    # test all examples (except pwm)
    $(TINYGO) build -size short -o test.hex -target=pga2350             examples/echo
    @$(MD5SUM) test.hex
    # Many more test targets...
```

Sources: [GNUmakefile:543-823]

## Error Handling

The build system includes robust error handling, particularly for linker errors that are parsed and presented in a more user-friendly way.

```go
func parseLLDErrors(text string) error {
    // Parse linker errors...
    
    if flashOverflow > 0 {
        linkErrors = append(linkErrors, LinkerError{
            Msg: fmt.Sprintf("program too large for this chip (flash overflowed by %d bytes)\n\toptimization guide: https://tinygo.org/docs/guides/optimizing-binaries/", flashOverflow),
        })
    }
    if ramOverflow > 0 {
        linkErrors = append(linkErrors, LinkerError{
            Msg: fmt.Sprintf("program uses too much static RAM on this chip (RAM overflowed by %d bytes)", ramOverflow),
        })
    }

    return newMultiError(linkErrors, "")
}
```

Common error types include:
1. **Flash Overflow**: When the compiled program is too large for the target device's flash memory
2. **RAM Overflow**: When the program uses too much static RAM for the target device
3. **Undefined Symbols**: When the linker cannot find required symbols

Sources: [builder/tools.go:92-181], [builder/error.go], [testdata/errors/linker-flashoverflow.go], [testdata/errors/linker-ramoverflow.go], [testdata/errors/linker-undefined.go]

## CI/CD Pipeline Integration

TinyGo's build system is tightly integrated with CI/CD pipelines for automated testing and releases across platforms.

Diagram: CI/CD Integration
```mermaid
graph TD
    CICD["CI/CD Pipelines"] --> LinuxWorkflow["Linux Workflow"]
    CICD --> WindowsWorkflow["Windows Workflow"]
    CICD --> MacOSWorkflow["macOS Workflow"]
    CICD --> DockerWorkflow["Docker Workflow"]
    
    LinuxWorkflow --> BuildLinux["Build Linux"]
    LinuxWorkflow --> TestLinux["Test Linux"]
    LinuxWorkflow --> CrossCompile["Cross-compile ARM/ARM64"]
    
    WindowsWorkflow --> BuildWindows["Build Windows"]
    WindowsWorkflow --> TestWindows["Test Windows"]
    
    MacOSWorkflow --> BuildMacAMD64["Build macOS AMD64"]
    MacOSWorkflow --> BuildMacARM64["Build macOS ARM64"]
    MacOSWorkflow --> TestMacOS["Test macOS"]
    
    DockerWorkflow --> BuildImage["Build Docker Image"]
    DockerWorkflow --> PublishImage["Publish Image"]
```

Sources: [.github/workflows/linux.yml], [.github/workflows/windows.yml], [.github/workflows/build-macos.yml], [.github/workflows/docker.yml]

The CI/CD workflows use the same build system as local development, ensuring consistency across environments. They perform:

1. **Dependency Caching**: LLVM source, LLVM build, and other dependencies are cached to speed up builds
2. **Cross-Platform Testing**: Tests run on Linux, macOS, and Windows
3. **Release Artifact Creation**: Builds installable packages for various platforms
4. **Docker Image Publishing**: Creates and publishes Docker images for development

## Conclusion

The TinyGo build system is a comprehensive infrastructure that manages the complex task of building a Go compiler and runtime for resource-constrained environments. It handles LLVM integration, cross-compilation, library management, and testing across a wide range of platforms and architectures.

Understanding the build system is essential for contributing to TinyGo development, extending support for new platforms, and debugging build issues.

Sources: [GNUmakefile], [builder/*.go], [.github/workflows/*.yml]

---

