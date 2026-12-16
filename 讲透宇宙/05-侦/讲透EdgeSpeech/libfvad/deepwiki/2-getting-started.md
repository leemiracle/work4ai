<!-- source: DeepWiki mcp.deepwiki.com · repo dpirch/libfvad · page 2 Getting Started · fetched 2026-11-25 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [Makefile.am](Makefile.am)
- [README.md](README.md)
- [configure.ac](configure.ac)
- [examples/fvadwav.c](examples/fvadwav.c)
- [m4/.gitkeep](m4/.gitkeep)
- [tests/test_common.c](tests/test_common.c)

</details>



This document provides a comprehensive guide for building, installing, and using libfvad. It covers the essential steps needed to get the library running in your environment, from initial setup through basic usage examples.

For detailed API documentation, see [API Reference](#3). For information about the internal implementation, see [Internal Architecture](#4). For advanced build configuration options, see [Build Systems](#5).

## Requirements and Dependencies

### Build Requirements

libfvad requires a C11-compliant compiler and several build tools:

| Component | Purpose | Package Examples |
|-----------|---------|------------------|
| C11 Compiler | Core compilation | `gcc`, `clang` |
| Autotools | Build system | `autoconf`, `automake`, `libtool` |
| pkg-config | Dependency management | `pkg-config` |

The build system enforces C11 compliance through compiler flags and feature detection in [configure.ac:14-18]().

### Optional Dependencies

| Component | Purpose | Required For |
|-----------|---------|--------------|
| libsndfile | Audio file I/O | Example applications |
| libsndfile-dev | Development headers | Building examples |

Sources: [configure.ac:22-31](), [README.md:17-21]()

## Build Process Overview

The following diagram illustrates the complete build workflow from source to installation:

**Build Process Flow**

```mermaid
graph TD
    A["autoreconf -i"] --> B["configure.ac"]
    B --> C["./configure"]
    C --> D["configure script"]
    D --> E["Makefile generation"]
    E --> F["make"]
    F --> G["libfvad.so/libfvad.a"]
    F --> H["fvadwav example"]
    F --> I["test executables"]
    G --> J["make install"]
    H --> J
    I --> K["make check"]
    J --> L["System installation"]
    
    M["--enable-examples"] --> C
    N["libsndfile"] --> H
    O["PKG_CHECK_MODULES"] --> N
    
    P["src/fvad.c"] --> G
    Q["examples/fvadwav.c"] --> H
    R["tests/*.c"] --> I
    
    style G fill:#f9f,stroke:#333,stroke-width:2px
    style H fill:#bbf,stroke:#333,stroke-width:2px
    style I fill:#bfb,stroke:#333,stroke-width:2px
```

Sources: [configure.ac:1-48](), [README.md:10-21](), [Makefile.am:1-16]()

## Building from Source

### From Git Repository

When building from a cloned git repository, you must first generate the build system:

```bash
autoreconf -i
./configure
make
sudo make install
```

The `autoreconf -i` command creates the missing `configure` script and is required when building from git sources [README.md:17-18]().

### From Release Tarball

Release tarballs include pre-generated build files:

```bash
./configure
make
sudo make install
```

### Build Configuration Options

The `configure` script supports several options:

| Option | Purpose | Default |
|--------|---------|---------|
| `--enable-examples` | Build fvadwav example | disabled |
| `--prefix=PATH` | Installation prefix | `/usr/local` |
| `--disable-shared` | Build static library only | shared enabled |

Example with options:
```bash
./configure --enable-examples --prefix=/opt/libfvad
```

Sources: [configure.ac:23-31](), [README.md:19-21]()

## Installation

### System Installation

The standard installation process places files in system directories:

```bash
sudo make install
```

This installs:
- Library files to `$prefix/lib/`
- Header files to `$prefix/include/`
- pkg-config file to `$prefix/lib/pkgconfig/`

### Verification

Verify the installation by checking for the pkg-config file:

```bash
pkg-config --modversion libfvad
pkg-config --cflags libfvad
pkg-config --libs libfvad
```

Sources: [Makefile.am:10-15](), [configure.ac:35]()

## Basic Usage

### API Usage Flow

The following diagram shows the typical sequence of API calls for voice activity detection:

**Basic API Usage Pattern**

```mermaid
sequenceDiagram
    participant App as "Application"
    participant API as "libfvad API"
    participant Core as "VAD Core"
    
    App->>API: fvad_new()
    API->>Core: Initialize VAD instance
    Core-->>API: Fvad* handle
    API-->>App: Fvad* handle
    
    App->>API: fvad_set_mode(vad, mode)
    API->>Core: Configure aggressiveness
    Core-->>API: 0 (success)
    API-->>App: 0 (success)
    
    App->>API: fvad_set_sample_rate(vad, rate)
    API->>Core: Configure sample rate
    Core-->>API: 0 (success)
    API-->>App: 0 (success)
    
    loop For each audio frame
        App->>API: fvad_process(vad, samples, length)
        API->>Core: Process audio frame
        Core-->>API: VAD result (0 or 1)
        API-->>App: VAD result (0 or 1)
    end
    
    App->>API: fvad_free(vad)
    API->>Core: Cleanup resources
    Core-->>API: void
    API-->>App: void
```

### Code Example

A minimal usage example:

```c
#include <fvad.h>

int main() {
    // Create VAD instance
    Fvad *vad = fvad_new();
    
    // Configure VAD
    fvad_set_mode(vad, 0);  // Least aggressive
    fvad_set_sample_rate(vad, 16000);  // 16kHz
    
    // Process audio frame (320 samples for 20ms at 16kHz)
    int16_t frame[320];
    int is_speech = fvad_process(vad, frame, 320);
    
    // Clean up
    fvad_free(vad);
    return 0;
}
```

Sources: [examples/fvadwav.c:114-118](), [examples/fvadwav.c:126-130](), [examples/fvadwav.c:190-193](), [examples/fvadwav.c:44-48]()

## Running Tests

### Test Execution

Run the test suite with:

```bash
make check
```

This executes all unit tests and integration tests to verify the library functions correctly.

### Test Framework

The test system uses a custom framework defined in [tests/test_common.c:14-35]():

- `ASSERT` macros for critical checks
- `EXPECT` macros for non-fatal checks  
- Automatic test discovery and execution

Sources: [README.md:29](), [tests/test_common.c:14-35]()

## Example Application

### fvadwav Utility

The `fvadwav` example demonstrates real-world usage by processing WAV files:

```bash
./fvadwav -m 1 -f 20 -o voice.wav -n silence.wav input.wav
```

Command line options:

| Option | Purpose | Values |
|--------|---------|--------|
| `-m MODE` | VAD aggressiveness | 0-3 |
| `-f DURATION` | Frame length | 10, 20, 30 ms |
| `-o FILE` | Output voice frames | WAV file |
| `-n FILE` | Output non-voice frames | WAV file |
| `-l FILE` | Detection results list | Text file |

### Building Examples

Examples require libsndfile and must be explicitly enabled:

```bash
./configure --enable-examples
make
```

The example executable is built as `examples/fvadwav` and demonstrates:
- Audio file loading with libsndfile
- VAD configuration and processing
- Frame-by-frame analysis
- Statistical reporting

Sources: [examples/fvadwav.c:147-157](), [examples/fvadwav.c:101-249](), [configure.ac:23-31]()

---

