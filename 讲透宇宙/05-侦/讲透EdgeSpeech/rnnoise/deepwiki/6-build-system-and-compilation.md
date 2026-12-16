<!-- source: DeepWiki mcp.deepwiki.com · repo xiph/rnnoise · page 6 Build System and Compilation · fetched 2026-11-25 -->

# Build System and Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AUTHORS](AUTHORS)
- [Makefile.am](Makefile.am)
- [configure.ac](configure.ac)
- [doc/Doxyfile.in](doc/Doxyfile.in)
- [m4/attributes.m4](m4/attributes.m4)
- [rnnoise-uninstalled.pc.in](rnnoise-uninstalled.pc.in)
- [rnnoise.pc.in](rnnoise.pc.in)
- [src/compile.sh](src/compile.sh)
- [src/cpu_support.h](src/cpu_support.h)
- [src/x86/dnn_x86.h](src/x86/dnn_x86.h)
- [src/x86/nnet_avx2.c](src/x86/nnet_avx2.c)
- [src/x86/nnet_sse4_1.c](src/x86/nnet_sse4_1.c)

</details>



This page explains how to build and customize the RNNoise library from source code. It covers the build system organization, configuration options, compilation processes, and architecture-specific optimizations. For information about installing and using the prebuilt library, see [Installation and Quick Start](#1.1).

## Build System Overview

RNNoise uses the GNU Autotools build system (Autoconf, Automake, and Libtool) for configuration and compilation. This provides a flexible and portable build process across different platforms.

```mermaid
flowchart TD
    A["configure.ac"] --> B["configure script (generated)"]
    C["Makefile.am"] --> D["Makefile.in (generated)"]
    E["m4 macros"] --> B
    B --> F["config.h"]
    B --> G["Makefile"]
    D --> G
    G --> H["Build Targets"]
    H --> H1["librnnoise.la (shared library)"]
    H --> H2["rnnoise_demo (example program)"]
    H --> H3["docs (API documentation)"]
    H --> H4["dump_features & dump_weights_blob (training tools)"]
```

Sources: [Makefile.am](), [configure.ac](), [m4/attributes.m4]()

## Prerequisites

Before building RNNoise, you need to have the following tools installed:

| Requirement | Purpose |
|-------------|---------|
| C Compiler (gcc/clang) | Compiles the source code |
| GNU Autotools | Build system (autoconf, automake, libtool) |
| Make | Build automation tool |
| Doxygen (optional) | For generating API documentation |
| pkg-config | For managing library compilation flags |

## Basic Build Process

The standard build process follows the typical Autotools workflow:

```mermaid
sequenceDiagram
    participant User
    participant Autogen as "./autogen.sh (if from git)"
    participant Configure as "./configure"
    participant Make as "make"
    participant Install as "make install"
    
    User->>Autogen: Run autogen.sh
    Note over Autogen: Generates configure script<br>and other build files
    User->>Configure: Configure with options
    Note over Configure: Checks system requirements<br>and creates Makefile
    Configure-->>User: Configuration results
    User->>Make: Build library and tools
    Make-->>User: Compilation complete
    User->>Install: Install to system
    Install-->>User: Installation complete
```

Basic build commands:

```bash
# If building from git repository
./autogen.sh 

# Configure the build
./configure

# Build the library
make

# Install the library
sudo make install
```

Sources: [Makefile.am](), [configure.ac]()

## Configuration Options

The configure script offers several options to customize the build. Here are the key options:

| Option | Description | Default |
|--------|-------------|---------|
| `--prefix=PATH` | Set installation directory | `/usr/local` |
| `--enable-assertions` | Enable assertions in code | no |
| `--disable-examples` | Do not build example applications | enabled |
| `--enable-dnn-debug-float` | Use floating-point DNN computation everywhere | no |
| `--enable-x86-rtcd` | Enable runtime CPU detection for x86 optimizations | no |
| `--disable-doc` | Do not build API documentation | enabled |

Example usage:

```bash
./configure --prefix=/usr --enable-x86-rtcd --enable-assertions
```

Sources: [configure.ac:67-96]()

## Architecture-Specific Optimizations

RNNoise includes optimized implementations for different CPU architectures. These optimizations focus on the neural network computations, which are the most computationally intensive part of the library.

```mermaid
flowchart TD
    A["CPU Feature Detection"] -->|"If enabled (--enable-x86-rtcd)"| B["Runtime CPU Detection"]
    A -->|"If disabled"| C["Generic Implementation"]
    B -->|"AVX2 Available"| D["AVX2 Optimized Code"]
    B -->|"SSE4.1 Available"| E["SSE4.1 Optimized Code"]
    B -->|"No SIMD Extensions"| F["Generic Implementation"]
    
    D -->|"Used for"| G["Neural Network Computations"]
    E -->|"Used for"| G
    F -->|"Used for"| G
    C -->|"Used for"| G
```

The three main function groups that have optimized implementations:

1. Linear layer computation (`compute_linear`)
2. Activation functions (`compute_activation`)
3. Convolutional layer computation (`compute_conv2d`)

Sources: [src/x86/nnet_sse4_1.c](), [src/x86/nnet_avx2.c](), [src/x86/dnn_x86.h](), [src/cpu_support.h]()

## Source File Organization

The RNNoise library source files are organized as follows:

```mermaid
classDiagram
    class "Main Library Sources" {
        src/denoise.c
        src/rnn.c
        src/pitch.c
        src/kiss_fft.c
        src/celt_lpc.c
        src/nnet.c
        src/nnet_default.c
        src/parse_lpcnet_weights.c
        src/rnnoise_data.c
        src/rnnoise_tables.c
    }
    
    class "Architecture-Specific Sources" {
        src/x86/nnet_sse4_1.c
        src/x86/nnet_avx2.c
        src/x86/x86_dnn_map.c
        src/x86/x86cpu.c
    }
    
    class "Public Headers" {
        include/rnnoise.h
    }
    
    class "Internal Headers" {
        src/arch.h
        src/common.h
        src/denoise.h
        src/nnet.h
        src/nnet_arch.h
        ...
    }
    
    class "Tools" {
        examples/rnnoise_demo.c
        src/dump_features.c
        src/write_weights.c
    }
    
    "Main Library Sources" --> "Internal Headers" : includes
    "Architecture-Specific Sources" --> "Internal Headers" : includes
    "Main Library Sources" --> "Public Headers" : implements
    "Tools" --> "Public Headers" : uses
```

Sources: [Makefile.am:30-49]()

## Build Targets

RNNoise's build system provides several targets for different purposes:

| Target | Description | Command |
|--------|-------------|---------|
| Default (all) | Build the library and all tools | `make` |
| Library only | Build only the library | `make librnnoise` |
| Documentation | Build API documentation | `make docs` |
| Install library | Install only the library | `make install-librnnoise` |
| Install docs | Install only the documentation | `make install-docs` |
| Debug build | Build with debug symbols | `make debug` |
| Examples | Build example applications | Built by default unless disabled |

Sources: [Makefile.am:57-90](), [Makefile.am:76-78]()

## Custom Compilation

If you need to build RNNoise with custom settings outside the Autotools system, you can use a direct compilation approach similar to the `compile.sh` script:

```bash
gcc -DTRAINING=1 -Wall -W -O3 -g -I../include denoise.c kiss_fft.c pitch.c celt_lpc.c \
    rnn.c rnn_data.c -o denoise_training -lm
```

This approach is useful for specific purposes like building the training tools or integrating with a different build system.

Sources: [src/compile.sh]()

## Library Versioning

RNNoise uses libtool's versioning scheme to maintain binary compatibility between releases:

```
CURRENT:REVISION:AGE
```

- `CURRENT`: Incremented when interfaces are added, removed, or changed
- `REVISION`: Incremented when source code changes, reset to 0 when CURRENT changes
- `AGE`: Incremented when interfaces are added, reset to 0 when interfaces are removed

The current version information is defined in [configure.ac:41-43]().

Sources: [configure.ac:33-47]()

## Package Configuration

After installation, RNNoise provides pkg-config files to help with including and linking the library in other projects:

```bash
# Get compile flags
pkg-config --cflags rnnoise

# Get linker flags
pkg-config --libs rnnoise
```

The .pc file is installed in `${libdir}/pkgconfig/rnnoise.pc`.

Sources: [rnnoise.pc.in](), [Makefile.am:73-74]()

## Compiling with Optimizations

When the x86 runtime CPU detection is enabled (`--enable-x86-rtcd`), the build system will compile multiple versions of key functions optimized for different instruction sets:

1. Generic (portable) implementation
2. SSE4.1 optimized implementation
3. AVX2 optimized implementation

The appropriate implementation is selected at runtime based on CPU capabilities detected when the library is initialized.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Lib as "RNNoise Library"
    participant CPU as "CPU Detection"
    participant Impl as "Optimized Implementation"
    
    App->>Lib: rnnoise_create()
    Lib->>CPU: rnn_select_arch()
    CPU-->>Lib: Architecture mask
    Lib->>Impl: Select optimized functions
    Lib-->>App: DenoiseState* (optimized)
    
    App->>Lib: rnnoise_process_frame()
    Lib->>Impl: Use optimized implementation
    Impl-->>Lib: Process results
    Lib-->>App: Denoised audio
```

If `--enable-x86-rtcd` is not enabled, only the generic implementation is compiled and used, which will work on all platforms but may be slower.

Sources: [Makefile.am:148-170](), [src/cpu_support.h](), [src/x86/dnn_x86.h]()

## Debugging the Build

For debugging purposes, RNNoise provides a special debug target that enables debug symbols and assertions:

```bash
make debug
```

This target sets the following build flags:
- `-O0`: Disables compiler optimizations
- `-ggdb`: Adds debugging symbols
- `-DOP_ENABLE_ASSERTIONS`: Enables runtime assertions

Sources: [Makefile.am:76-77]()

## Cross Compilation

RNNoise can be cross-compiled for different platforms using standard Autotools cross-compilation flags:

```bash
./configure --host=arm-linux-gnueabihf
```

Note that architecture-specific optimizations are primarily targeted at x86 platforms. When cross-compiling for other architectures, you should not enable the x86-specific runtime CPU detection.

Sources: [configure.ac:52-66]()

---

