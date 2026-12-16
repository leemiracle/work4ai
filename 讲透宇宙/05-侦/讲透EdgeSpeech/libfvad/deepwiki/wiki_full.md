# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [README.md](README.md)
- [include/fvad.h](include/fvad.h)
- [m4/.gitkeep](m4/.gitkeep)
- [src/fvad.c](src/fvad.c)
- [tests/vad_unittest.c](tests/vad_unittest.c)

</details>



This document introduces libfvad, a standalone Voice Activity Detection (VAD) library extracted from the WebRTC project. It covers the library's purpose, origins, architecture, and key components. For detailed API documentation, see [API Reference](#3). For build instructions and usage examples, see [Getting Started](#2).

## Purpose and Scope

libfvad is a C library that provides Voice Activity Detection functionality for audio processing applications. Voice Activity Detection is a technique used to distinguish between segments of audio that contain speech versus those that contain silence, background noise, or other non-speech audio.

The library serves as a standalone, lightweight alternative to using the full WebRTC stack when only VAD functionality is needed. It maintains the same algorithms and performance characteristics as the original WebRTC implementation while providing a simpler, more focused API.

**Sources:** [README.md:1-8]()

## Origins from WebRTC

libfvad is a direct fork of the Voice Activity Detection engine from Google's WebRTC Native Code package. The extraction was performed to create a standalone library that could be used independently of the larger WebRTC ecosystem.

```mermaid
graph LR
    A["WebRTC Native Code<br/>webrtc/common_audio/vad/"] --> B["libfvad<br/>src/vad/"]
    C["WebRTC Signal Processing<br/>webrtc/common_audio/signal_processing/"] --> D["libfvad<br/>src/signal_processing/"]
    E["WebRTC Test Data<br/>data/voice_engine/"] --> F["libfvad<br/>tests/data/"]
    G["WebRTC Legal Files<br/>LICENSE, AUTHORS, PATENTS"] --> H["libfvad<br/>Root Directory"]
```

The library currently maintains functional parity with the original WebRTC implementation, with no changes to the underlying algorithms or behavior. This ensures that applications can migrate from WebRTC's VAD to libfvad without modification.

**Sources:** [README.md:31-43]()

## Core Architecture

libfvad follows a layered architecture that separates the public API from the internal VAD implementation. The system processes audio frames through multiple stages to produce binary voice activity decisions.

### Public API Layer

The public interface consists of a simple C API exposed through `fvad.h` that provides lifecycle management and processing functions:

```mermaid
graph TD
    A["fvad_new()"] --> B["Fvad Instance"]
    B --> C["fvad_set_mode()"]
    B --> D["fvad_set_sample_rate()"]
    B --> E["fvad_process()"]
    B --> F["fvad_reset()"]
    B --> G["fvad_free()"]
    
    H["Application"] --> A
    H --> C
    H --> D
    H --> E
    H --> F
    H --> G
```

The `Fvad` structure encapsulates the VAD state and configuration, providing a clean abstraction over the internal WebRTC components.

**Sources:** [include/fvad.h:22-96](), [src/fvad.c:32-35]()

### Internal VAD System

The core VAD functionality is implemented through the WebRTC `VadInstT` structure and associated processing functions. The system supports multiple sample rates through dedicated processing functions:

```mermaid
graph TD
    A["fvad_process()"] --> B["valid_length()"]
    B --> C["process_funcs[]"]
    C --> D["WebRtcVad_CalcVad8khz()"]
    C --> E["WebRtcVad_CalcVad16khz()"]
    C --> F["WebRtcVad_CalcVad32khz()"]
    C --> G["WebRtcVad_CalcVad48khz()"]
    
    H["VadInstT core"] --> D
    H --> E
    H --> F
    H --> G
```

The library maintains arrays of valid sample rates and frame lengths to ensure proper input validation before processing.

**Sources:** [src/fvad.c:18-30](), [src/fvad.c:85-107]()

## Supported Features

### Sample Rate Support

libfvad supports four standard sample rates with automatic internal downsampling to 8 kHz for processing:

| Sample Rate | Internal Processing | Typical Use Case |
|-------------|-------------------|------------------|
| 8 kHz       | Direct processing | Telephony, VoIP |
| 16 kHz      | Downsampled to 8 kHz | Wideband audio |
| 32 kHz      | Downsampled to 8 kHz | High-quality audio |
| 48 kHz      | Downsampled to 8 kHz | Professional audio |

### Frame Length Support

The library processes audio in fixed-length frames corresponding to 10, 20, or 30 milliseconds of audio at the configured sample rate:

| Sample Rate | 10ms Frame | 20ms Frame | 30ms Frame |
|-------------|------------|------------|------------|
| 8 kHz       | 80 samples | 160 samples | 240 samples |
| 16 kHz      | 160 samples | 320 samples | 480 samples |
| 32 kHz      | 320 samples | 640 samples | 960 samples |
| 48 kHz      | 480 samples | 960 samples | 1440 samples |

### Operating Modes

The VAD supports four aggressiveness modes that control the trade-off between sensitivity and false positive rate:

- **Mode 0 ("quality")**: Least aggressive, optimized for audio quality
- **Mode 1 ("low bitrate")**: Moderate aggressiveness for bandwidth optimization
- **Mode 2 ("aggressive")**: More restrictive speech detection
- **Mode 3 ("very aggressive")**: Most restrictive, highest precision

**Sources:** [include/fvad.h:51-64](), [include/fvad.h:67-76](), [tests/vad_unittest.c:16-42]()

## Development and Maintenance

### WebRTC Synchronization

libfvad maintains a sophisticated branching strategy to facilitate merging upstream changes from WebRTC:

```mermaid
graph LR
    A["WebRTC Upstream"] --> B["upstream-import Branch"]
    B --> C["upstream-renamed Branch"]
    C --> D["master Branch"]
    
    E["tools/import.sh"] --> B
    F["tools/import-paths"] --> E
    G["tools/import-commit"] --> E
```

This three-branch approach ensures that changes can be systematically imported and merged while preserving the ability to track modifications made specifically for libfvad.

### Build System Support

The library supports multiple build systems to accommodate different development environments:

- **Autotools**: Primary build system with full feature support
- **CMake**: Cross-platform build support
- **Direct Make**: Simplified building for embedded systems

**Sources:** [README.md:44-63](), [README.md:9-22]()

## Testing Infrastructure

libfvad includes comprehensive testing covering both unit tests and integration tests. The test suite validates API behavior, internal algorithm correctness, and compatibility with various audio formats and sample rates.

For detailed information about the testing infrastructure, see [Testing](#6).

**Sources:** [tests/vad_unittest.c:45-96](), [README.md:29]()

---

# Page: Getting Started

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

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/fvad.h](include/fvad.h)
- [src/fvad.c](src/fvad.c)
- [tests/vad_unittest.c](tests/vad_unittest.c)

</details>



This document provides complete documentation for the libfvad public API. The API consists of a small set of C functions that provide Voice Activity Detection functionality for audio processing applications.

For information about the internal VAD algorithm implementation, see [VAD Core Algorithm](#4.1). For usage examples and practical applications, see [Examples](#7).

## Overview

The libfvad API follows a simple object-oriented pattern in C, where users create and manage `Fvad` instances to perform voice activity detection on audio frames. The API is designed to be thread-safe when each thread uses its own `Fvad` instance.

```mermaid
graph TD
    A[fvad_new] --> B["Fvad Instance"]
    B --> C[fvad_set_mode]
    B --> D[fvad_set_sample_rate]
    B --> E[fvad_reset]
    C --> F[fvad_process]
    D --> F
    E --> F
    F --> G["VAD Decision (0/1/-1)"]
    B --> H[fvad_free]
```

**API Usage Flow**

Sources: [include/fvad.h:1-96](), [src/fvad.c:1-108]()

## Data Types

### Fvad

```c
typedef struct Fvad Fvad;
```

An opaque structure representing a VAD instance. The internal structure is not exposed to users and should only be accessed through the provided API functions.

**Internal Structure:**
- Contains a `VadInstT core` for the WebRTC VAD algorithm
- Maintains a `rate_idx` for efficient sample rate handling

Sources: [include/fvad.h:25](), [src/fvad.c:32-35]()

## Functions

### Instance Management

#### fvad_new()

```c
Fvad *fvad_new(void);
```

Creates and initializes a new VAD instance with default settings.

**Returns:**
- Pointer to new `Fvad` instance on success
- `NULL` on memory allocation failure

**Default Settings:**
- Mode: 0 (quality mode)
- Sample rate: 8000 Hz

Sources: [include/fvad.h:28-36](), [src/fvad.c:38-43]()

#### fvad_free()

```c
void fvad_free(Fvad *inst);
```

Frees the dynamic memory allocated for a VAD instance.

**Parameters:**
- `inst`: Pointer to `Fvad` instance to free

**Note:** The instance pointer becomes invalid after this call.

Sources: [include/fvad.h:38-41](), [src/fvad.c:46-50]()

#### fvad_reset()

```c
void fvad_reset(Fvad *inst);
```

Reinitializes a VAD instance, clearing all internal state and resetting to default settings.

**Parameters:**
- `inst`: Pointer to `Fvad` instance to reset

**Effects:**
- Clears all internal VAD state
- Resets mode to 0 (quality)
- Resets sample rate to 8000 Hz

Sources: [include/fvad.h:44-48](), [src/fvad.c:53-60]()

### Configuration

#### fvad_set_mode()

```c
int fvad_set_mode(Fvad* inst, int mode);
```

Sets the VAD operating mode (aggressiveness level).

**Parameters:**
- `inst`: Pointer to `Fvad` instance
- `mode`: Aggressiveness mode (0-3)

**Valid Modes:**
| Mode | Description | Behavior |
|------|-------------|----------|
| 0    | Quality | Least restrictive, best for general use |
| 1    | Low bitrate | Moderate restriction |
| 2    | Aggressive | More restrictive speech detection |
| 3    | Very aggressive | Most restrictive, highest false negative rate |

**Returns:**
- `0` on success
- `-1` if mode is invalid

Sources: [include/fvad.h:51-64](), [src/fvad.c:63-69]()

#### fvad_set_sample_rate()

```c
int fvad_set_sample_rate(Fvad* inst, int sample_rate);
```

Sets the input sample rate for the VAD instance.

**Parameters:**
- `inst`: Pointer to `Fvad` instance
- `sample_rate`: Sample rate in Hz

**Valid Sample Rates:**
- 8000 Hz
- 16000 Hz
- 32000 Hz
- 48000 Hz

**Returns:**
- `0` on success
- `-1` if sample rate is invalid

**Note:** All processing is performed at 8 kHz internally; higher sample rates are downsampled.

Sources: [include/fvad.h:67-76](), [src/fvad.c:72-82]()

### Processing

#### fvad_process()

```c
int fvad_process(Fvad* inst, const int16_t* frame, size_t length);
```

Processes an audio frame and returns a VAD decision.

**Parameters:**
- `inst`: Pointer to `Fvad` instance
- `frame`: Array of signed 16-bit audio samples
- `length`: Number of samples in frame

**Valid Frame Lengths:**
Frame length must correspond to 10, 20, or 30 milliseconds of audio at the configured sample rate.

| Sample Rate | 10ms | 20ms | 30ms |
|-------------|------|------|------|
| 8000 Hz     | 80   | 160  | 240  |
| 16000 Hz    | 160  | 320  | 480  |
| 32000 Hz    | 320  | 640  | 960  |
| 48000 Hz    | 480  | 960  | 1440 |

**Returns:**
- `1` if voice activity detected
- `0` if no voice activity detected
- `-1` if frame length is invalid

Sources: [include/fvad.h:79-90](), [src/fvad.c:96-107]()

## API Implementation Details

```mermaid
graph TD
    A["fvad_process()"] --> B["valid_length()"]
    B --> C["Check frame length validity"]
    C --> D["process_funcs[rate_idx]"]
    D --> E["WebRtcVad_CalcVad8khz"]
    D --> F["WebRtcVad_CalcVad16khz"]
    D --> G["WebRtcVad_CalcVad32khz"]
    D --> H["WebRtcVad_CalcVad48khz"]
    E --> I["VAD Decision"]
    F --> I
    G --> I
    H --> I
```

**Internal Processing Flow**

The API implementation uses function pointers to efficiently dispatch to the appropriate sample rate-specific processing function:

```c
static int (*const process_funcs[])(VadInstT*, const int16_t*, size_t) = {
    WebRtcVad_CalcVad8khz,
    WebRtcVad_CalcVad16khz,
    WebRtcVad_CalcVad32khz,
    WebRtcVad_CalcVad48khz,
};
```

Sources: [src/fvad.c:21-26](), [src/fvad.c:85-93]()

## Error Handling

The libfvad API uses simple integer return codes for error handling:

```mermaid
graph TD
    A["API Call"] --> B{"Valid Parameters?"}
    B -->|Yes| C["Execute Operation"]
    B -->|No| D["Return -1"]
    C --> E{"Success?"}
    E -->|Yes| F["Return 0 or 1"]
    E -->|No| G["Return -1"]
```

**Error Handling Pattern**

**Common Error Conditions:**
- Invalid VAD mode (not 0-3)
- Invalid sample rate (not 8000, 16000, 32000, or 48000 Hz)
- Invalid frame length (not 10, 20, or 30 ms worth of samples)
- Memory allocation failure in `fvad_new()`

**Best Practices:**
- Always check return values from configuration functions
- Validate frame lengths before calling `fvad_process()`
- Handle `NULL` return from `fvad_new()`

Sources: [src/fvad.c:63-69](), [src/fvad.c:72-82](), [src/fvad.c:96-107]()

## Usage Patterns

### Basic Usage

```c
// Create and configure VAD instance
Fvad *vad = fvad_new();
if (!vad) {
    // Handle allocation failure
}

// Configure for 16kHz, aggressive mode
fvad_set_sample_rate(vad, 16000);
fvad_set_mode(vad, 2);

// Process audio frames
int16_t frame[320]; // 20ms at 16kHz
// ... fill frame with audio data ...
int is_voice = fvad_process(vad, frame, 320);

// Cleanup
fvad_free(vad);
```

### Thread Safety

Each thread should use its own `Fvad` instance. The API functions are not thread-safe when called on the same instance from multiple threads.

Sources: [tests/vad_unittest.c:46-95](), [include/fvad.h:1-96]()

## Parameter Validation

The API performs comprehensive parameter validation as demonstrated in the test suite:

```mermaid
graph TD
    A["fvad_set_mode()"] --> B{"mode >= 0 && mode <= 3?"}
    B -->|Yes| C["Return 0"]
    B -->|No| D["Return -1"]
    
    E["fvad_set_sample_rate()"] --> F{"rate in {8000,16000,32000,48000}?"}
    F -->|Yes| G["Return 0"]
    F -->|No| H["Return -1"]
    
    I["fvad_process()"] --> J{"valid_length(rate_idx, length)?"}
    J -->|Yes| K["Process frame"]
    J -->|No| L["Return -1"]
```

**Parameter Validation Flow**

Sources: [tests/vad_unittest.c:17-42](), [tests/vad_unittest.c:65-89]()

---

# Page: Internal Architecture

# Internal Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AUTHORS](AUTHORS)
- [LICENSE](LICENSE)
- [PATENTS](PATENTS)
- [src/Makefile.am](src/Makefile.am)
- [src/common.h](src/common.h)
- [src/signal_processing/resample_fractional.c](src/signal_processing/resample_fractional.c)
- [src/vad/vad_core.c](src/vad/vad_core.c)
- [src/vad/vad_core.h](src/vad/vad_core.h)
- [tests/data/wavtest.expect](tests/data/wavtest.expect)
- [tests/test_common.h](tests/test_common.h)
- [tests/wavtest.sh](tests/wavtest.sh)

</details>



This document provides a detailed technical overview of libfvad's internal architecture, covering the system design, data flow, and key algorithmic components. It focuses on the implementation details of the Voice Activity Detection (VAD) system and how the various subsystems interact.

For information about the public API interface, see [API Reference](#3). For details about the core VAD algorithm and Gaussian Mixture Models, see [VAD Core Algorithm](#4.1). For signal processing utilities, see [Signal Processing Components](#4.2).

## System Overview

The libfvad library implements a Voice Activity Detection system based on the WebRTC VAD algorithm. The architecture consists of several key subsystems that work together to process audio frames and determine speech activity.

```mermaid
graph TD
    subgraph "Public API Layer"
        A["fvad.c"] --> B["VadInstT Structure"]
    end
    
    subgraph "Core VAD Processing"
        C["WebRtcVad_CalcVad48khz"] --> D["WebRtcVad_CalcVad32khz"]
        D --> E["WebRtcVad_CalcVad16khz"]
        E --> F["WebRtcVad_CalcVad8khz"]
        F --> G["WebRtcVad_CalculateFeatures"]
        G --> H["GmmProbability"]
    end
    
    subgraph "Signal Processing"
        I["WebRtcSpl_Resample48khzTo8khz"] --> J["WebRtcVad_Downsampling"]
        J --> K["WebRtcVad_SplitFilter"]
        K --> L["WebRtcVad_GetLogEnergy"]
    end
    
    subgraph "Feature Extraction"
        M["WebRtcVad_CalculateFeatures"] --> N["filterbank processing"]
        N --> O["energy calculation"]
        O --> P["feature_vector[kNumChannels]"]
    end
    
    A --> C
    C --> I
    G --> M
    H --> Q["VAD Decision"]
    
    style B fill:#f9f9f9
    style H fill:#f9f9f9
    style P fill:#f9f9f9
```

Sources: [src/vad/vad_core.c:605-682](), [src/vad/vad_core.h:26-55](), [src/Makefile.am:4-24]()

## Core Data Structures

The system centers around the `VadInstT` structure, which maintains all state information required for VAD processing:

| Component | Purpose | Key Fields |
|-----------|---------|------------|
| GMM Parameters | Speech/noise models | `noise_means`, `speech_means`, `noise_stds`, `speech_stds` |
| Filter States | Downsampling filters | `downsampling_filter_states`, `state_48_to_8` |
| Feature Processing | Current frame analysis | `feature_vector`, `total_power` |
| Decision Logic | Threshold management | `over_hang_max_1`, `over_hang_max_2`, `individual`, `total` |
| History Tracking | Temporal smoothing | `over_hang`, `num_of_speech`, `frame_counter` |

```mermaid
graph LR
    subgraph "VadInstT Structure"
        A["noise_means[kTableSize]"] --> B["GMM Noise Model"]
        C["speech_means[kTableSize]"] --> D["GMM Speech Model"]
        E["downsampling_filter_states[4]"] --> F["Resampling State"]
        G["feature_vector[kNumChannels]"] --> H["Current Features"]
        I["over_hang"] --> J["Temporal Smoothing"]
        K["individual[3]"] --> L["Mode Thresholds"]
    end
    
    subgraph "Constants"
        M["kNumChannels = 6"] --> N["Frequency Bands"]
        O["kNumGaussians = 2"] --> P["GMM Components"]
        Q["kTableSize = 12"] --> R["Total Parameters"]
    end
    
    B --> S["Probability Calculation"]
    D --> S
    H --> S
    J --> T["Final Decision"]
    L --> T
```

Sources: [src/vad/vad_core.h:26-55](), [src/vad/vad_core.h:21-24]()

## Audio Processing Pipeline

The system processes audio through a multi-stage pipeline that normalizes different sample rates to 8 kHz before performing VAD analysis:

```mermaid
flowchart TD
    A["Audio Input"] --> B{"Sample Rate?"}
    B -->|"48kHz"| C["WebRtcVad_CalcVad48khz"]
    B -->|"32kHz"| D["WebRtcVad_CalcVad32khz"]
    B -->|"16kHz"| E["WebRtcVad_CalcVad16khz"]
    B -->|"8kHz"| F["WebRtcVad_CalcVad8khz"]
    
    C --> G["WebRtcSpl_Resample48khzTo8khz"]
    D --> H["WebRtcVad_Downsampling (32->16->8)"]
    E --> I["WebRtcVad_Downsampling (16->8)"]
    
    G --> F
    H --> F
    I --> F
    
    F --> J["WebRtcVad_CalculateFeatures"]
    J --> K["GmmProbability"]
    K --> L["VAD Decision"]
```

Sources: [src/vad/vad_core.c:605-682](), [src/vad/vad_core.c:630-651](), [src/vad/vad_core.c:653-668]()

## Feature Extraction Architecture

The feature extraction process transforms time-domain audio into frequency-domain features suitable for classification:

```mermaid
graph TD
    subgraph "Feature Extraction Pipeline"
        A["speech_frame[frame_length]"] --> B["WebRtcVad_HpOutput"]
        B --> C["WebRtcVad_SplitFilter"]
        C --> D["Upper Band Processing"]
        C --> E["Lower Band Processing"]
        D --> F["WebRtcVad_GetLogEnergy"]
        E --> F
        F --> G["feature_vector[kNumChannels]"]
        G --> H["total_power"]
    end
    
    subgraph "Filter Bank Structure"
        I["Channel 0-5"] --> J["6 Frequency Bands"]
        J --> K["Logarithmic Energy"]
        K --> L["GMM Input Features"]
    end
    
    G --> I
    H --> M["Energy Threshold Check"]
    M --> N["GmmProbability Gating"]
```

Sources: [src/vad/vad_core.c:674-681](), [src/vad/vad_core.h:21]()

## Gaussian Mixture Model Processing

The core classification system uses a dual-GMM approach to distinguish between speech and noise:

```mermaid
graph TD
    subgraph "GMM Classification"
        A["features[kNumChannels]"] --> B["For each channel"]
        B --> C["For each Gaussian"]
        C --> D["WebRtcVad_GaussianProbability"]
        D --> E["noise_probability[k]"]
        D --> F["speech_probability[k]"]
        E --> G["h0_test (noise hypothesis)"]
        F --> H["h1_test (speech hypothesis)"]
        G --> I["WebRtcSpl_NormW32"]
        H --> I
        I --> J["log_likelihood_ratio"]
        J --> K["sum_log_likelihood_ratios"]
        K --> L["Global VAD Decision"]
    end
    
    subgraph "Model Update"
        M["VAD Decision"] --> N{"Speech?"}
        N -->|"Yes"| O["Update speech_means/stds"]
        N -->|"No"| P["Update noise_means/stds"]
        O --> Q["Model Adaptation"]
        P --> Q
    end
    
    L --> M
```

Sources: [src/vad/vad_core.c:131-485](), [src/vad/vad_core.c:195-209](), [src/vad/vad_core.c:225-233]()

## Aggressiveness Mode Configuration

The system supports four aggressiveness modes (0-3) that control sensitivity thresholds:

| Mode | Description | Threshold Arrays |
|------|-------------|------------------|
| 0 | Quality | `kOverHangMax1Q`, `kLocalThresholdQ`, `kGlobalThresholdQ` |
| 1 | Low bitrate | `kOverHangMax1LBR`, `kLocalThresholdLBR`, `kGlobalThresholdLBR` |
| 2 | Aggressive | `kOverHangMax1AGG`, `kLocalThresholdAGG`, `kGlobalThresholdAGG` |
| 3 | Very aggressive | `kOverHangMax1VAG`, `kLocalThresholdVAG`, `kGlobalThresholdVAG` |

```mermaid
graph LR
    subgraph "Mode Configuration"
        A["WebRtcVad_set_mode_core"] --> B{"mode value"}
        B -->|"0"| C["Quality Mode"]
        B -->|"1"| D["Low Bitrate Mode"]
        B -->|"2"| E["Aggressive Mode"]
        B -->|"3"| F["Very Aggressive Mode"]
        
        C --> G["kOverHangMax1Q[3]"]
        D --> H["kOverHangMax1LBR[3]"]
        E --> I["kOverHangMax1AGG[3]"]
        F --> J["kOverHangMax1VAG[3]"]
        
        G --> K["self->over_hang_max_1"]
        H --> K
        I --> K
        J --> K
    end
```

Sources: [src/vad/vad_core.c:546-600](), [src/vad/vad_core.c:71-89]()

## Temporal Smoothing and Hysteresis

The system implements temporal smoothing to reduce false positives and negatives:

```mermaid
graph TD
    subgraph "Temporal Decision Logic"
        A["Raw VAD Decision"] --> B{"vadflag?"}
        B -->|"0 (noise)"| C["over_hang > 0?"]
        B -->|"1 (speech)"| D["Increment num_of_speech"]
        C -->|"Yes"| E["vadflag = 2 + over_hang"]
        C -->|"No"| F["vadflag = 0"]
        D --> G["num_of_speech > kMaxSpeechFrames?"]
        G -->|"Yes"| H["over_hang = overhead2"]
        G -->|"No"| I["over_hang = overhead1"]
        E --> J["Decrement over_hang"]
        F --> K["num_of_speech = 0"]
        H --> L["Final VAD Decision"]
        I --> L
        J --> L
        K --> L
    end
```

Sources: [src/vad/vad_core.c:469-485](), [src/vad/vad_core.c:57]()

## Initialization and State Management

The system initialization process establishes default parameters and clears all state:

```mermaid
graph TD
    subgraph "WebRtcVad_InitCore"
        A["VadInstT* self"] --> B["Initialize General State"]
        B --> C["self->vad = 1"]
        C --> D["self->frame_counter = 0"]
        D --> E["Clear Filter States"]
        E --> F["Initialize PDF Parameters"]
        F --> G["Load kNoiseDataMeans"]
        G --> H["Load kSpeechDataMeans"]
        H --> I["Initialize Vectors"]
        I --> J["WebRtcVad_set_mode_core(kDefaultMode)"]
        J --> K["self->init_flag = kInitCheck"]
    end
    
    subgraph "Default Parameters"
        L["kNoiseDataMeans[kTableSize]"] --> M["Initial Noise Model"]
        N["kSpeechDataMeans[kTableSize]"] --> O["Initial Speech Model"]
        P["kDefaultMode = 0"] --> Q["Quality Mode"]
    end
    
    F --> L
    F --> N
    J --> P
```

Sources: [src/vad/vad_core.c:489-543](), [src/vad/vad_core.c:41-52](), [src/vad/vad_core.c:62-64]()

---

# Page: VAD Core Algorithm

# VAD Core Algorithm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/vad/vad_core.c](src/vad/vad_core.c)
- [src/vad/vad_core.h](src/vad/vad_core.h)
- [tests/vad_core_unittest.c](tests/vad_core_unittest.c)
- [tests/vad_filterbank_unittest.c](tests/vad_filterbank_unittest.c)
- [tests/vad_gmm_unittest.c](tests/vad_gmm_unittest.c)
- [tests/vad_sp_unittest.c](tests/vad_sp_unittest.c)

</details>



This document provides a detailed explanation of the Voice Activity Detection (VAD) core algorithm implemented in libfvad. The VAD core is responsible for the fundamental decision-making process that determines whether an audio frame contains speech or noise using Gaussian Mixture Models (GMM) and statistical analysis.

For information about the signal processing components that feed into the VAD core, see [Signal Processing Components](#4.2). For details about the public API that wraps this core functionality, see [API Reference](#3).

## Algorithm Overview

The VAD core algorithm operates on a frame-by-frame basis, processing audio through a multi-stage pipeline that combines feature extraction, statistical modeling, and decision logic with hysteresis.

```mermaid
graph TD
    A[Audio Frame] --> B["WebRtcVad_CalcVad8khz"]
    B --> C["WebRtcVad_CalculateFeatures"]
    C --> D["Feature Vector (6 channels)"]
    D --> E["GmmProbability"]
    E --> F["Local VAD Tests"]
    E --> G["Global VAD Test"]
    F --> H["Hysteresis Logic"]
    G --> H
    H --> I["Final VAD Decision"]
    E --> J["GMM Parameter Update"]
    J --> K["VadInstT State"]
```

Sources: [src/vad/vad_core.c:670-682](), [src/vad/vad_core.h:85-112]()

The algorithm follows these key steps:
1. **Feature Extraction**: Convert audio frame to 6-channel feature vector
2. **GMM Evaluation**: Calculate speech/noise probabilities using Gaussian Mixture Models
3. **Decision Making**: Apply local and global thresholds with aggressiveness settings
4. **Parameter Adaptation**: Update GMM parameters based on VAD decision
5. **Hysteresis**: Apply hang-over logic for temporal smoothing

## Core Data Structures

The VAD algorithm maintains its state in the `VadInstT` structure, which contains the GMM parameters, filter states, and configuration settings.

```mermaid
graph TB
    subgraph "VadInstT Structure"
        A["noise_means[12]"] --> B["GMM Noise Model"]
        C["speech_means[12]"] --> D["GMM Speech Model"]
        E["noise_stds[12]"] --> B
        F["speech_stds[12]"] --> D
        G["over_hang_max_1[3]"] --> H["Hysteresis Parameters"]
        I["over_hang_max_2[3]"] --> H
        J["individual[3]"] --> K["Threshold Configuration"]
        L["total[3]"] --> K
        M["feature_vector[6]"] --> N["Current Frame Features"]
        O["frame_counter"] --> P["State Tracking"]
        Q["over_hang"] --> P
        R["num_of_speech"] --> P
    end
```

Sources: [src/vad/vad_core.h:26-55]()

The structure contains:
- **GMM Parameters**: 12 values each for means and standard deviations (6 channels × 2 Gaussians)
- **Thresholds**: Mode-specific values for local and global decisions
- **State Variables**: Frame counting, hang-over tracking, and decision history
- **Filter States**: Downsampling and preprocessing filter memories

## GMM-Based Decision Making

The core VAD decision is made by the `GmmProbability` function, which implements a likelihood ratio test using Gaussian Mixture Models.

```mermaid
graph TD
    A["features[6]"] --> B["For each channel (0-5)"]
    B --> C["For each Gaussian (0-1)"]
    C --> D["WebRtcVad_GaussianProbability"]
    D --> E["noise_probability[k]"]
    D --> F["speech_probability[k]"]
    E --> G["h0_test += noise_probability[k]"]
    F --> H["h1_test += speech_probability[k]"]
    G --> I["log_likelihood_ratio = shifts_h0 - shifts_h1"]
    H --> I
    I --> J["Local Test: ratio * 4 > individualTest"]
    I --> K["Global Test: sum_ratios >= totalTest"]
    J --> L["Final VAD Decision"]
    K --> L
```

Sources: [src/vad/vad_core.c:131-273]()

The algorithm implements:
- **Hypothesis Testing**: H0 (noise) vs H1 (speech) for each frequency channel
- **Likelihood Calculation**: Using pre-trained GMM parameters with 2 Gaussians per channel
- **Log-Likelihood Ratio**: Approximated using bit shifts for computational efficiency
- **Dual Thresholding**: Both local (per-channel) and global (weighted sum) decisions

## Parameter Adaptation

The GMM parameters are continuously updated based on the VAD decision to adapt to changing acoustic conditions.

```mermaid
graph TB
    subgraph "Parameter Update Logic"
        A["VAD Decision"] --> B{"vadflag == 0?"}
        B -->|Yes| C["Update Noise Model"]
        B -->|No| D["Update Speech Model"]
        C --> E["noise_means[i] += learning_rate * delta"]
        C --> F["noise_stds[i] += variance_update"]
        D --> G["speech_means[i] += learning_rate * delta"]
        D --> H["speech_stds[i] += variance_update"]
        E --> I["Long-term Correction"]
        F --> I
        G --> J["Drift Control"]
        H --> J
        I --> K["Model Separation Check"]
        J --> K
    end
```

Sources: [src/vad/vad_core.c:275-465]()

Key adaptation features:
- **Learning Rates**: Different constants for noise (`kNoiseUpdateConst`) and speech (`kSpeechUpdateConst`)
- **Long-term Correction**: Prevents model drift using minimum feature tracking
- **Drift Control**: Enforces bounds on mean values to prevent invalid models
- **Model Separation**: Ensures minimum difference between speech and noise models

## Aggressiveness Modes

The algorithm supports four aggressiveness modes (0-3) that control sensitivity through different threshold configurations.

| Mode | Description | Local Threshold | Global Threshold | Hang-over Max |
|------|-------------|----------------|------------------|---------------|
| 0 | Quality | Low | Low | High |
| 1 | Low Bitrate | Medium | Medium | High |
| 2 | Aggressive | High | High | Medium |
| 3 | Very Aggressive | Very High | Very High | Low |

Sources: [src/vad/vad_core.c:68-89](), [src/vad/vad_core.c:546-600]()

The mode configuration affects:
- **Threshold Values**: Higher modes require stronger speech evidence
- **Hang-over Duration**: How long to maintain speech decision after detection
- **Frame Length Adaptation**: Different thresholds for 10ms, 20ms, and 30ms frames

## Multi-rate Processing Pipeline

The VAD core supports multiple sample rates through a downsampling pipeline that converts all inputs to 8kHz for processing.

```mermaid
graph LR
    A["48kHz Input"] --> B["WebRtcVad_CalcVad48khz"]
    B --> C["WebRtcSpl_Resample48khzTo8khz"]
    C --> D["WebRtcVad_CalcVad8khz"]
    
    E["32kHz Input"] --> F["WebRtcVad_CalcVad32khz"]
    F --> G["WebRtcVad_Downsampling (32→16)"]
    G --> H["WebRtcVad_Downsampling (16→8)"]
    H --> D
    
    I["16kHz Input"] --> J["WebRtcVad_CalcVad16khz"]
    J --> K["WebRtcVad_Downsampling (16→8)"]
    K --> D
    
    L["8kHz Input"] --> D
    D --> M["Feature Extraction"]
    M --> N["GMM Processing"]
    N --> O["VAD Decision"]
```

Sources: [src/vad/vad_core.c:605-682]()

The multi-rate processing:
- **Unified Processing**: All sample rates are converted to 8kHz for consistent feature extraction
- **Filter State Management**: Maintains downsampling filter states in `VadInstT`
- **Frame Length Scaling**: Adjusts frame lengths proportionally during downsampling
- **Memory Optimization**: Uses temporary buffers for resampling operations

## Hysteresis and Temporal Smoothing

The algorithm applies hang-over logic to smooth VAD decisions over time, preventing rapid switching between speech and noise states.

```mermaid
graph TD
    A["Raw VAD Decision"] --> B{"vadflag == 0?"}
    B -->|Yes| C{"over_hang > 0?"}
    B -->|No| D["num_of_speech++"]
    C -->|Yes| E["Return 2 + over_hang"]
    C -->|No| F["Return 0"]
    E --> G["over_hang--"]
    D --> H{"num_of_speech > kMaxSpeechFrames?"}
    H -->|Yes| I["over_hang = overhead2"]
    H -->|No| J["over_hang = overhead1"]
    I --> K["Return 1"]
    J --> K
```

Sources: [src/vad/vad_core.c:469-485]()

The hysteresis mechanism:
- **Hang-over Counters**: Maintain speech state for configured duration after detection ends
- **Speech Frame Tracking**: Count consecutive speech frames to adjust hang-over duration
- **Return Values**: 0 (silence), 1 (speech), 2-6 (hang-over with decreasing confidence)
- **Mode Dependency**: Hang-over duration varies with aggressiveness mode

---

# Page: Signal Processing Components

# Signal Processing Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Makefile.am](src/Makefile.am)
- [src/signal_processing/resample_fractional.c](src/signal_processing/resample_fractional.c)
- [tests/data/wavtest.expect](tests/data/wavtest.expect)
- [tests/signal_processing_unittest.c](tests/signal_processing_unittest.c)
- [tests/vad_unittest.h](tests/vad_unittest.h)
- [tests/wavtest.sh](tests/wavtest.sh)

</details>



## Purpose and Scope

This document covers the signal processing utilities that form the foundation of libfvad's Voice Activity Detection capabilities. These components handle low-level audio signal manipulation including resampling, energy calculation, bit operations, and mathematical utilities. For information about how these components are used in the VAD algorithm implementation, see [VAD Core Algorithm](#4.1).

The signal processing components are derived from the WebRTC project and provide the mathematical and computational backbone for audio analysis in libfvad.

## Component Overview

The signal processing system consists of several specialized modules that handle different aspects of audio signal manipulation:

```mermaid
graph TD
    subgraph "Signal Processing Library"
        A[signal_processing_library.h] --> B[WebRtcSpl API]
        B --> C[spl_inl.h]
        B --> D[spl_inl.c]
    end
    
    subgraph "Resampling System"
        E[resample_fractional.c] --> F[WebRtcSpl_Resample48khzTo32khz]
        G[resample_by_2_internal.c] --> H[WebRtcSpl_DownBy2IntToShort]
        I[resample_48khz.c] --> J[WebRtcSpl_Resample48khzTo8khz]
    end
    
    subgraph "Mathematical Operations"
        K[energy.c] --> L[WebRtcSpl_Energy]
        M[division_operations.c] --> N[WebRtcSpl_DivW32W16]
        O[get_scaling_square.c] --> P[WebRtcSpl_GetScalingSquare]
    end
    
    subgraph "VAD Integration"
        Q[vad_sp.c] --> R[VAD Signal Processing]
        S[vad_filterbank.c] --> T[Feature Extraction]
    end
    
    A --> E
    A --> G
    A --> I
    A --> K
    A --> M
    A --> O
    
    R --> L
    R --> N
    T --> L
    T --> P
    
    style A fill:#f9f,stroke:#333,stroke-width:2px
    style R fill:#bbf,stroke:#333,stroke-width:2px
```

**Sources**: [src/Makefile.am:4-24]()

## Core Signal Processing Functions

### Mathematical and Bit Operations

The signal processing library provides essential mathematical operations and bit manipulation functions:

| Function | Purpose | Location |
|----------|---------|----------|
| `WebRtcSpl_GetSizeInBits` | Calculate number of bits needed to represent a value | `spl_inl.c` |
| `WebRtcSpl_NormW32` | Normalize 32-bit word (count leading zeros) | `spl_inl.c` |
| `WebRtcSpl_NormU32` | Normalize unsigned 32-bit word | `spl_inl.c` |
| `WebRtcSpl_CountLeadingZeros32` | Count leading zeros in 32-bit word | `spl_inl.c` |
| `WebRtcSpl_DivW32W16` | Divide 32-bit word by 16-bit word | `division_operations.c` |

These functions are tested extensively in the unit test suite to ensure correct behavior across different input ranges.

**Sources**: [tests/signal_processing_unittest.c:32-44](), [tests/signal_processing_unittest.c:49-61](), [tests/signal_processing_unittest.c:66-73]()

### Energy Calculation

The energy calculation function `WebRtcSpl_Energy` computes the energy of a signal vector and provides automatic scaling:

```mermaid
graph LR
    A[Input_Vector] --> B[WebRtcSpl_Energy]
    B --> C[Energy_Value]
    B --> D[Scale_Factor]
    
    E[b16_array] --> B
    F[kVectorSize] --> B
    G[bScale_pointer] --> B
    
    style B fill:#f9f,stroke:#333,stroke-width:2px
```

The function handles overflow prevention by automatically scaling the input and returning the scale factor used.

**Sources**: [tests/signal_processing_unittest.c:89-98]()

## Resampling System

### Fractional Resampling

The fractional resampling system handles conversion between different sample rates using interpolation coefficients:

```mermaid
graph TD
    subgraph "Resampling Coefficients"
        A[kCoefficients48To32] --> B[Filter_Coefficients]
        B --> C[Two_Phase_Filter]
    end
    
    subgraph "Resampling Process"
        D[Input_48kHz] --> E[WebRtcSpl_Resample48khzTo32khz]
        E --> F[Output_32kHz]
        
        G[3_Input_Samples] --> E
        E --> H[2_Output_Samples]
    end
    
    subgraph "Filter Implementation"
        I[tmp_accumulator] --> J[Coefficient_Multiplication]
        J --> K[Sum_with_Offset]
        K --> L[Final_Output]
    end
    
    C --> E
    E --> I
    
    style E fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
```

The resampling function processes audio in blocks, converting 3 input samples to 2 output samples (48kHz to 32kHz conversion ratio of 2:3).

**Sources**: [src/signal_processing/resample_fractional.c:21-24](), [src/signal_processing/resample_fractional.c:32-70]()

### Resampling Implementation Details

The `WebRtcSpl_Resample48khzTo32khz` function implements a two-phase filtering approach:

1. **Phase 1**: Applies first set of coefficients to input samples with offset
2. **Phase 2**: Applies second set of coefficients to overlapping input samples
3. **Block Processing**: Processes K blocks of 3 input samples each

The implementation uses fixed-point arithmetic with a bias of `1 << 14` (16384) to maintain precision.

**Sources**: [src/signal_processing/resample_fractional.c:42-69]()

## Testing Infrastructure

### Unit Test Coverage

The signal processing components are thoroughly tested with dedicated unit tests:

```mermaid
graph TD
    subgraph "Test Categories"
        A[TEST_SPL_MACRO] --> B[Macro_Tests]
        C[TEST_SPL_INLINE] --> D[Inline_Function_Tests]
        E[TEST_SPL_LEADING_ZEROS] --> F[Bit_Operation_Tests]
        G[TEST_SPL_MATH_OPERATIONS] --> H[Math_Function_Tests]
        I[TEST_SPL_SIGNAL_PROCESSING] --> J[Energy_Calculation_Tests]
        K[TEST_SPL_RESAMPLE_48] --> L[Resampling_Tests]
    end
    
    subgraph "Test Data"
        M[kVectorSaturated] --> N[Saturated_Input_Vector]
        O[kRefValue32kHz1] --> P[Expected_Output_Values]
        Q[kRefValue32kHz2] --> P
    end
    
    subgraph "Test Execution"
        R[test_main] --> S[EXPECT_EQ_Assertions]
        T[kBlockSize] --> U[Block_Processing_Tests]
    end
    
    L --> M
    L --> O
    L --> Q
    B --> R
    D --> R
    F --> R
    H --> R
    J --> R
    L --> R
    
    style R fill:#f9f,stroke:#333,stroke-width:2px
    style N fill:#bbf,stroke:#333,stroke-width:2px
```

### Integration Testing

The signal processing components are validated through integration tests that process actual audio files at different sample rates and frame lengths:

| Test Parameter | Values | Purpose |
|----------------|---------|---------|
| Sample Rates | 8, 16, 32, 48 kHz | Validate resampling across all supported rates |
| Frame Lengths | 10, 20, 30 ms | Test different processing block sizes |
| VAD Modes | 0, 1, 2, 3 | Ensure signal processing works with all VAD sensitivity levels |

**Sources**: [tests/wavtest.sh:14-25](), [tests/vad_unittest.h:17-29](), [tests/data/wavtest.expect:1-241]()

## Function Reference

### Core WebRTC SPL Functions

The signal processing library exposes these key functions through the WebRTC SPL interface:

- **Energy Functions**: `WebRtcSpl_Energy` - calculates signal energy with automatic scaling
- **Division Functions**: `WebRtcSpl_DivW32W16` - performs 32-bit by 16-bit division
- **Bit Operations**: `WebRtcSpl_GetSizeInBits`, `WebRtcSpl_NormW32`, `WebRtcSpl_NormU32`
- **Resampling Functions**: `WebRtcSpl_Resample48khzTo32khz` - converts between sample rates
- **Scaling Functions**: `WebRtcSpl_GetScalingSquare` - calculates scaling factors

These functions form the computational foundation that enables the VAD algorithm to analyze audio signals effectively across different sample rates and processing conditions.

**Sources**: [src/Makefile.am:5-14](), [tests/signal_processing_unittest.c:16-147]()

---

# Page: Build Systems

# Build Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [Makefile.am](Makefile.am)
- [configure.ac](configure.ac)
- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/Makefile.am](src/Makefile.am)
- [src/signal_processing/resample_fractional.c](src/signal_processing/resample_fractional.c)
- [tests/data/wavtest.expect](tests/data/wavtest.expect)
- [tests/test_common.c](tests/test_common.c)
- [tests/wavtest.sh](tests/wavtest.sh)

</details>



This document covers the multiple build systems supported by libfvad and their configuration options. The library supports both Autotools and CMake build systems, with Autotools being the primary system used for releases and packaging.

For information about creating distribution packages, see [Packaging](#5.3). For details on running tests after building, see [Testing](#6).

## Overview

libfvad provides two complete build systems to accommodate different development environments and preferences:

| Build System | Primary Use | Key Features |
|--------------|-------------|--------------|
| **Autotools** | Release builds, packaging | Full feature set, shared/static libraries, pkg-config |
| **CMake** | Development, cross-platform | Simplified configuration, static library only |

Both build systems produce the same core library functionality but differ in their configuration options and output formats.

```mermaid
graph TD
    subgraph "Build Configuration"
        A[configure.ac] --> B["configure script"]
        C[CMakeLists.txt] --> D["CMake build files"]
        E[Makefile.am] --> F["Automake templates"]
    end
    
    subgraph "Build Targets"
        G["libfvad library"]
        H["fvadwav example"]
        I["unit tests"]
        J["integration tests"]
    end
    
    subgraph "Build Artifacts"
        K["libfvad.so/.a"]
        L["libfvad.pc"]
        M["fvadwav binary"]
        N["test executables"]
    end
    
    B --> G
    B --> H
    B --> I
    D --> G
    D --> H
    F --> G
    F --> H
    
    G --> K
    G --> L
    H --> M
    I --> N
    J --> N
```

Sources: [configure.ac:1-49](), [CMakeLists.txt:1-13](), [Makefile.am:1-17]()

## Autotools Build System

The Autotools build system is the primary build system for libfvad, providing comprehensive configuration options and generating both shared and static libraries.

### Configuration Process

The build process starts with `configure.ac` which defines the project metadata and build requirements:

```mermaid
graph TD
    A[configure.ac] --> B["AC_INIT libfvad 1.0"]
    A --> C["AC_PREREQ 2.60"]
    A --> D["AM_INIT_AUTOMAKE"]
    A --> E["AC_PROG_CC"]
    A --> F["C11 support check"]
    A --> G["LT_INIT"]
    A --> H["PKG_CHECK_MODULES sndfile"]
    
    B --> I["Project identification"]
    C --> J["Minimum autoconf version"]
    D --> K["Automake initialization"]
    E --> L["Compiler detection"]
    F --> M["Language standard validation"]
    G --> N["Libtool initialization"]
    H --> O["Optional dependency check"]
    
    I --> P["configure script generation"]
    J --> P
    K --> P
    L --> P
    M --> P
    N --> P
    O --> P
```

Sources: [configure.ac:1-20](), [configure.ac:23-31]()

### Library Structure

The Autotools build creates a dual-library structure to support both public API usage and internal testing:

| Library | Purpose | Symbol Export |
|---------|---------|---------------|
| `libfvad_int.la` | Internal library | All symbols exported |
| `libfvad.la` | Public library | Only `fvad_*` symbols |

The public library uses version info `0:0:0` and exports only symbols matching the regex `^fvad_` as defined in [src/Makefile.am:29]().

### Configuration Options

The Autotools build supports the following configuration options:

```mermaid
graph TD
    A["./configure"] --> B["--enable-examples"]
    A --> C["--prefix=PATH"]
    A --> D["CC=compiler"]
    A --> E["CFLAGS=flags"]
    
    B --> F["PKG_CHECK_MODULES sndfile"]
    B --> G["AM_CONDITIONAL BUILD_EXAMPLES"]
    C --> H["Installation prefix"]
    D --> I["Compiler selection"]
    E --> J["Compiler flags"]
    
    F --> K["libsndfile dependency"]
    G --> L["Conditional example build"]
    H --> M["Install directories"]
    I --> N["Build toolchain"]
    J --> O["Compilation options"]
```

Sources: [configure.ac:23-31](), [configure.ac:38-48]()

## CMake Build System

The CMake build system provides a simpler alternative configuration with cross-platform support:

### Project Configuration

The CMake configuration is minimal and focused on essential build requirements:

```mermaid
graph TD
    A[CMakeLists.txt] --> B["cmake_minimum_required 3.5"]
    A --> C["project libfvad VERSION 1.0.1"]
    A --> D["option ENABLE_EXAMPLES"]
    A --> E["include_directories include"]
    A --> F["add_subdirectory src"]
    A --> G["add_subdirectory examples"]
    
    B --> H["Minimum CMake version"]
    C --> I["Project metadata"]
    D --> J["Build option"]
    E --> K["Header path"]
    F --> L["Source compilation"]
    G --> M["Example compilation"]
    
    H --> N["Build system validation"]
    I --> N
    J --> N
    K --> N
    L --> N
    M --> N
```

Sources: [CMakeLists.txt:1-13](), [src/CMakeLists.txt:1-32]()

### Library Target

The CMake build creates a single static library target with position-independent code:

| Property | Value |
|----------|-------|
| Target name | `fvad` |
| Library type | `STATIC` |
| PIC | Enabled |
| Include directories | `../include` |
| Install destination | `lib` |

Sources: [src/CMakeLists.txt:23-31]()

## Build Targets and Outputs

Both build systems produce similar outputs with some differences in library types and configuration:

### Core Library Components

The library source files are consistently defined across both build systems:

```mermaid
graph TD
    subgraph "Core Sources"
        A["fvad.c"]
        B["common.h"]
    end
    
    subgraph "VAD Components"
        C["vad/vad_core.c"]
        D["vad/vad_filterbank.c"]
        E["vad/vad_gmm.c"]
        F["vad/vad_sp.c"]
    end
    
    subgraph "Signal Processing"
        G["signal_processing/energy.c"]
        H["signal_processing/division_operations.c"]
        I["signal_processing/get_scaling_square.c"]
        J["signal_processing/resample_48khz.c"]
        K["signal_processing/resample_by_2_internal.c"]
        L["signal_processing/resample_fractional.c"]
        M["signal_processing/spl_inl.c"]
    end
    
    A --> N["libfvad library"]
    B --> N
    C --> N
    D --> N
    E --> N
    F --> N
    G --> N
    H --> N
    I --> N
    J --> N
    K --> N
    L --> N
    M --> N
```

Sources: [src/Makefile.am:4-24](), [src/CMakeLists.txt:2-21]()

### Example Application

Both build systems support building the `fvadwav` example application when enabled:

| Build System | Configuration | Dependencies |
|--------------|---------------|--------------|
| Autotools | `--enable-examples` | `libsndfile` via pkg-config |
| CMake | `-DENABLE_EXAMPLES=ON` | `sndfile` target |

The example application links against both the libfvad library and libsndfile for audio file processing.

Sources: [configure.ac:23-31](), [CMakeLists.txt:4-10](), [examples/CMakeLists.txt:1-6]()

### Testing Integration

The build systems integrate with the testing infrastructure through make targets and test scripts:

```mermaid
graph TD
    A["make check"] --> B["unit test executables"]
    A --> C["tests/wavtest.sh"]
    
    B --> D["vad_core_unittest"]
    B --> E["signal_processing_unittest"]
    B --> F["vad_filterbank_unittest"]
    
    C --> G["../examples/fvadwav"]
    C --> H["tests/data/audio_tiny*.wav"]
    C --> I["tests/data/wavtest.expect"]
    
    D --> J["libfvad_int.la"]
    E --> J
    F --> J
    G --> K["libfvad.la"]
    
    H --> L["test audio files"]
    I --> M["expected results"]
    L --> N["integration test validation"]
    M --> N
```

Sources: [tests/wavtest.sh:1-29](), [tests/test_common.c:31-35]()

## Configuration Validation

Both build systems include validation steps to ensure proper build environment setup:

### Autotools Validation

The Autotools system performs comprehensive environment validation:

1. **C11 Support Check**: Validates compiler C11 capability using `_Static_assert`
2. **Dependency Resolution**: Checks for libsndfile when examples are enabled
3. **Tool Availability**: Verifies autoconf, automake, and libtool presence

Sources: [configure.ac:13-18](), [configure.ac:27-29]()

### CMake Validation

The CMake system performs basic validation:

1. **Minimum Version**: Requires CMake 3.5 or higher
2. **Compiler Detection**: Automatic C compiler detection
3. **Target Dependencies**: Validates target link dependencies

Sources: [CMakeLists.txt:1](), [src/CMakeLists.txt:1]()

---

# Page: Autotools Build

# Autotools Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [Makefile.am](Makefile.am)
- [README.md](README.md)
- [configure.ac](configure.ac)
- [m4/.gitkeep](m4/.gitkeep)
- [tests/test_common.c](tests/test_common.c)

</details>



This document covers the Autotools build system for libfvad, including configuration, compilation, and installation procedures. The Autotools build system is the primary and recommended build method for libfvad. For information about alternative build systems, see [CMake Build](#5.2). For packaging considerations, see [Packaging](#5.3).

## Overview

The libfvad Autotools build system uses the standard GNU Autotools toolchain (autoconf, automake, libtool) to provide cross-platform compilation and installation. The system is configured through `configure.ac` and `Makefile.am` files, which generate the necessary build scripts and makefiles.

## Build System Architecture

The following diagram shows the complete Autotools build flow with actual file names and generated outputs:

```mermaid
graph TD
    subgraph "Source Configuration"
        A["configure.ac"]
        B["Makefile.am"] 
        C["src/Makefile.am"]
        D["examples/Makefile.am"]
        E["tests/Makefile.am"]
        F["libfvad.pc.in"]
    end
    
    subgraph "Build Generation"
        G["autoreconf -i"]
        H["configure script"]
        I["config.h"]
        J["Makefile"]
        K["libfvad.pc"]
    end
    
    subgraph "Build Outputs"
        L["libfvad.so/.a"]
        M["fvadwav executable"]
        N["test executables"]
        O["installed headers"]
    end
    
    A --> G
    B --> G
    C --> G
    D --> G
    E --> G
    
    G --> H
    H --> I
    H --> J
    H --> K
    
    J --> L
    J --> M
    J --> N
    J --> O
```

Sources: [configure.ac:1-49](), [Makefile.am:1-17](), [README.md:10-21](), [.travis.yml:10-13]()

## Configuration System

The `configure.ac` file defines the project configuration and build requirements:

```mermaid
graph TD
    subgraph "Project Initialization"
        A["AC_INIT"]
        B["AC_PREREQ"]
        C["AM_INIT_AUTOMAKE"]
    end
    
    subgraph "Compiler Configuration"
        D["AC_PROG_CC"]
        E["C11 Support Check"]
        F["LT_INIT"]
    end
    
    subgraph "Optional Features"
        G["AC_ARG_ENABLE examples"]
        H["PKG_CHECK_MODULES sndfile"]
        I["AM_CONDITIONAL BUILD_EXAMPLES"]
    end
    
    subgraph "Output Generation"
        J["AC_CONFIG_HEADERS config.h"]
        K["AC_CONFIG_FILES Makefile"]
        L["AC_OUTPUT"]
    end
    
    A --> D
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
    K --> L
```

Sources: [configure.ac:1-36]()

### Core Configuration Elements

The configuration system performs several key functions:

| Configuration Macro | Purpose | Line Reference |
|-------------------|---------|----------------|
| `AC_INIT` | Initializes package with name, version, contact info | [configure.ac:1]() |
| `AC_PREREQ` | Requires minimum autoconf version 2.60 | [configure.ac:2]() |
| `AM_INIT_AUTOMAKE` | Configures automake with specific flags | [configure.ac:6-9]() |
| `AC_PROG_CC` | Detects C compiler | [configure.ac:11]() |
| `LT_INIT` | Initializes libtool for shared library support | [configure.ac:20]() |

### C11 Requirement

The build system enforces C11 standard compliance through a custom check:

```
CFLAGS="$CFLAGS -std=c11"
AC_COMPILE_IFELSE([AC_LANG_PROGRAM([[_Static_assert(1, "1 is true");]])],
                  [AC_MSG_RESULT([yes])],
                  [AC_MSG_ERROR([Your compiler does not support C11, which is required.])])
```

Sources: [configure.ac:13-18]()

## Build Process

### Standard Build Commands

The typical build sequence follows standard GNU conventions:

```bash
# Generate configure script (only needed when building from git)
autoreconf -i

# Configure the build
./configure

# Compile the library
make

# Install the library
sudo make install
```

Sources: [README.md:11-14](), [README.md:17-18]()

### Makefile Structure

The top-level `Makefile.am` coordinates the build across multiple subdirectories:

| Directory | Purpose | Conditional |
|-----------|---------|-------------|
| `src` | Core library compilation | Always built |
| `examples` | Example programs | `BUILD_EXAMPLES` |
| `tests` | Unit and integration tests | Always built |

The build system uses `SUBDIRS` to process each directory in order, with examples being conditionally included based on the `--enable-examples` flag.

Sources: [Makefile.am:1-5]()

## Configuration Options

### Examples Support

The `--enable-examples` option builds the `fvadwav` utility:

```bash
./configure --enable-examples
```

This option requires the `libsndfile` development package and is configured through:

```
AC_ARG_ENABLE([examples],
    [AS_HELP_STRING([--enable-examples],
        [build the fvadwav example program; requires libsndfile @<:@default=no@:>@])])
```

Sources: [configure.ac:23-31](), [README.md:19-21]()

### Library Configuration

The build system creates both static and shared libraries by default, with libtool configured for:
- `disable-static`: Preference for shared libraries
- `pic-only`: Position-independent code generation

Sources: [configure.ac:20]()

## Installation Components

The build system installs the following components:

| Component | Installation Path | Source |
|-----------|------------------|---------|
| Shared library | `$(libdir)/libfvad.so` | Built from `src/` |
| Static library | `$(libdir)/libfvad.a` | Built from `src/` |
| Header file | `$(includedir)/fvad.h` | [Makefile.am:15]() |
| PKG-Config file | `$(libdir)/pkgconfig/libfvad.pc` | [Makefile.am:11-12]() |

## Testing Integration

The build system integrates with the test suite through the `tests` subdirectory:

```bash
# Run all tests
make check

# Distribution testing
make distcheck
```

The `make distcheck` target performs comprehensive testing including:
- Source distribution creation
- Out-of-tree build testing
- Installation testing
- Clean uninstall verification

Sources: [README.md:29](), [.travis.yml:13](), [Makefile.am:6]()

## Development Workflow

### Building from Git Repository

When building from a git clone (rather than a release tarball), additional steps are required:

1. Install development dependencies:
   ```bash
   sudo apt install autoconf libtool pkg-config
   ```

2. Generate the configure script:
   ```bash
   autoreconf -i
   ```

3. Proceed with normal build process

Sources: [README.md:17-18]()

### Continuous Integration

The Travis CI configuration demonstrates the complete build process:

```yaml
script:
  - autoreconf -i
  - ./configure
  - make distcheck
```

This ensures that the build system works correctly across different environments and that distribution packages are properly created.

Sources: [.travis.yml:10-13]()

---

# Page: CMake Build

# CMake Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [src/CMakeLists.txt](src/CMakeLists.txt)

</details>



This document covers the CMake build system for libfvad, including configuration options, build targets, and installation procedures. The CMake build system provides a cross-platform alternative to the Autotools build system documented in [Autotools Build](#5.1).

## Overview

The CMake build system is organized hierarchically across three `CMakeLists.txt` files that define the project structure, library compilation, and example programs. The system supports building a static library, optional example programs, and provides standard installation targets.

## Build Configuration

The main project configuration is defined in the root `CMakeLists.txt` file, which establishes project metadata and build options.

### Project Setup

The CMake project is configured with the following parameters:
- **Minimum CMake Version**: 3.5 
- **Project Name**: libfvad
- **Version**: 1.0.1
- **Language**: C

[CMakeLists.txt:1-2]()

### Build Options

The build system provides the following configurable option:

| Option | Default | Description |
|--------|---------|-------------|
| `ENABLE_EXAMPLES` | `OFF` | Build the `fvadwav` example program (requires libsndfile) |

The `ENABLE_EXAMPLES` option controls whether the examples subdirectory is processed during the build.

[CMakeLists.txt:4]()

## Library Target

The core libfvad library is built as a static library target named `fvad`.

### Source Files

The library includes the following source components:

```mermaid
graph TD
    subgraph "Library Target: fvad"
        A["fvad.c"]
        B["common.h"]
        
        subgraph "Signal Processing"
            C["division_operations.c"]
            D["energy.c"]
            E["get_scaling_square.c"]
            F["resample_48khz.c"]
            G["resample_by_2_internal.c"]
            H["resample_fractional.c"]
            I["signal_processing_library.h"]
            J["spl_inl.c"]
        end
        
        subgraph "VAD Core"
            K["vad_core.c"]
            L["vad_filterbank.c"]
            M["vad_gmm.c"]
            N["vad_sp.c"]
        end
    end
    
    A --> K
    B --> C
    B --> D
    B --> E
```

Sources: [src/CMakeLists.txt:2-21]()

### Library Configuration

The `fvad` library target is configured with the following properties:

- **Library Type**: Static (`STATIC`)
- **Include Directories**: `../include` (public)
- **Position Independent Code**: Enabled
- **Install Destination**: `lib`

[src/CMakeLists.txt:23](), [src/CMakeLists.txt:25-28](), [src/CMakeLists.txt:30](), [src/CMakeLists.txt:31]()

## Example Programs

When `ENABLE_EXAMPLES` is enabled, the build system creates the `fvadwav` executable target.

### fvadwav Target

The example program is configured as follows:

```mermaid
graph TD
    subgraph "Example Target: fvadwav"
        A["fvadwav.c"]
        B["fvadwav executable"]
        C["sndfile library"]
        D["fvad library"]
    end
    
    A --> B
    C --> B
    D --> B
```

- **Source File**: `fvadwav.c`
- **Dependencies**: `sndfile`, `fvad`
- **Install Destination**: `bin`

Sources: [examples/CMakeLists.txt:3-5]()

## Build Process

The CMake build process follows this directory structure:

```mermaid
graph TD
    subgraph "CMake Build Structure"
        A["CMakeLists.txt<br/>(root)"]
        B["src/CMakeLists.txt"]
        C["examples/CMakeLists.txt"]
        
        D["libfvad static library"]
        E["fvadwav executable"]
        F["include headers"]
    end
    
    A --> B
    A --> C
    B --> D
    C --> E
    A --> F
```

### Directory Processing

The build system processes subdirectories in the following order:

1. **src/**: Always processed, builds the `fvad` library
2. **examples/**: Conditionally processed when `ENABLE_EXAMPLES` is `ON`

[CMakeLists.txt:7-10]()

## Installation

The CMake install targets provide the following components:

| Component | Source | Destination |
|-----------|--------|-------------|
| Headers | `include/` directory | `.` (install prefix) |
| Library | `fvad` target | `lib/` |
| Example | `fvadwav` target | `bin/` |

### Header Installation

The public headers are installed by copying the entire `include` directory to the install destination.

[CMakeLists.txt:12]()

### Library Installation

The static library is installed to the `lib` directory within the install prefix.

[src/CMakeLists.txt:31]()

## Usage

### Basic Build

```bash
mkdir build
cd build
cmake ..
make
```

### Build with Examples

```bash
mkdir build
cd build
cmake -DENABLE_EXAMPLES=ON ..
make
```

### Installation

```bash
make install
```

The installation will place files according to the standard CMake installation layout relative to the configured install prefix.

Sources: [CMakeLists.txt:1-13](), [src/CMakeLists.txt:1-32](), [examples/CMakeLists.txt:1-6]()

---

# Page: Packaging

# Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [debian/changelog](debian/changelog)
- [debian/compat](debian/compat)
- [debian/control](debian/control)
- [debian/copyright](debian/copyright)
- [debian/rules](debian/rules)
- [debian/source/format](debian/source/format)

</details>



This document covers the distribution packaging system for libfvad, focusing on the Debian packaging infrastructure and the processes for creating distributable packages. The packaging system transforms the library source code into installable packages for various Linux distributions.

For information about the underlying build systems that packaging depends on, see [Autotools Build](#5.1) and [CMake Build](#5.2).

## Package Structure

The libfvad repository includes a complete Debian packaging configuration located in the `debian/` directory. This configuration defines how the library is packaged for Debian and Ubuntu distributions.

```mermaid
graph TD
    subgraph "debian_dir" ["debian/ Directory"]
        A["control"] --> B["Package Metadata"]
        C["rules"] --> D["Build Instructions"]
        E["changelog"] --> F["Version History"]
        G["copyright"] --> H["License Information"]
        I["compat"] --> J["Debhelper Version"]
        K["source/format"] --> L["Source Format"]
    end
    
    subgraph "generated_files" ["Generated Files"]
        M["libfvad-dev.deb"] --> N["Development Package"]
        O["libfvad-dev.changes"] --> P["Build Changes"]
        Q["libfvad-dev.dsc"] --> R["Source Description"]
    end
    
    subgraph "build_system" ["Build System Integration"]
        S["autotools"] --> T["configure script"]
        U["make"] --> V["compilation"]
        W["dh_auto_configure"] --> X["package configuration"]
    end
    
    A --> M
    C --> M
    E --> M
    G --> M
    
    T --> W
    V --> M
    X --> M
    
    C --> S
    C --> U
```

**Package Metadata Structure**
Sources: [debian/control:1-15]()

The `libfvad-dev` package is defined as a development package containing the library and headers needed for linking against libfvad.

## Build Dependencies and Configuration

The packaging system integrates with the Autotools build system through specific configuration directives.

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `debhelper` | Package building framework | Version 9 minimum |
| `autotools-dev` | Autotools integration | Standard configuration |
| `libtool` | Library building support | Required for shared libraries |

```mermaid
graph TD
    subgraph "build_deps" ["Build Dependencies"]
        A["debhelper_9"] --> B["Package Framework"]
        C["autotools_dev"] --> D["Autotools Integration"]
        E["libtool"] --> F["Library Building"]
    end
    
    subgraph "configure_process" ["Configuration Process"]
        G["dh_auto_configure"] --> H["./configure --prefix=/usr"]
        I["override_dh_auto_configure"] --> J["Custom Configuration"]
        K["dh_gencontrol"] --> L["Version Generation"]
    end
    
    subgraph "build_output" ["Build Output"]
        M["libfvad.a"] --> N["Static Library"]
        O["libfvad.so"] --> P["Shared Library"]
        Q["fvad.h"] --> R["Public Headers"]
        S["libfvad.pc"] --> T["pkg-config File"]
    end
    
    A --> G
    C --> G
    E --> G
    
    H --> M
    H --> O
    H --> Q
    H --> S
    
    J --> H
    L --> K
```

**Build Rules Configuration**
Sources: [debian/rules:1-16]()

The `dh $@ --with autoreconf` directive enables automatic reconfiguration of the build system, while `override_dh_auto_configure` specifies the prefix for installation.

## Version Management

The packaging system implements dynamic version generation based on build date and distribution.

```mermaid
graph TD
    subgraph "version_components" ["Version Components"]
        A["DATE"] --> B["$(shell date +%Y%m%d)"]
        C["DISTRIBUTION"] --> D["$(shell lsb_release -sc)"]
        E["PACKAGEVERSION"] --> F["$(DATE)~$(DISTRIBUTION)"]
    end
    
    subgraph "version_generation" ["Version Generation Process"]
        G["override_dh_gencontrol"] --> H["dh_gencontrol -- -v$(PACKAGEVERSION)"]
        I["changelog_base"] --> J["libfvad (0.0-0) UNRELEASED"]
        K["dynamic_version"] --> L["20180726~xenial"]
    end
    
    subgraph "package_metadata" ["Package Metadata"]
        M["package_name"] --> N["libfvad-dev"]
        O["architecture"] --> P["any"]
        Q["section"] --> R["libdevel"]
        S["priority"] --> T["optional"]
    end
    
    B --> F
    D --> F
    F --> H
    
    J --> G
    H --> K
    
    N --> M
    P --> O
    R --> Q
    T --> S
```

**Version Calculation**
Sources: [debian/rules:3-5](), [debian/rules:14-15]()

The version format combines the build date with the target distribution identifier, creating unique version strings for each build.

## Package Generation Workflow

The packaging process follows the standard Debian package building workflow with customizations for libfvad.

```mermaid
graph TD
    subgraph "source_preparation" ["Source Preparation"]
        A["debian/source/format"] --> B["3.0 (native)"]
        C["debian/compat"] --> D["9"]
        E["debian/changelog"] --> F["Version History"]
    end
    
    subgraph "build_process" ["Build Process"]
        G["dh_auto_configure"] --> H["./configure --prefix=/usr"]
        I["dh_auto_build"] --> J["make"]
        K["dh_auto_install"] --> L["make install DESTDIR=..."]
        M["dh_strip"] --> N["Debug Symbol Extraction"]
    end
    
    subgraph "package_creation" ["Package Creation"]
        O["dh_gencontrol"] --> P["Control File Generation"]
        Q["dh_builddeb"] --> R["libfvad-dev.deb"]
        S["dh_clean"] --> T["Cleanup"]
    end
    
    subgraph "test_overrides" ["Test Overrides"]
        U["override_dh_auto_test"] --> V["Test Skipping"]
    end
    
    B --> G
    D --> G
    F --> G
    
    H --> I
    J --> K
    L --> M
    N --> O
    
    P --> Q
    Q --> R
    R --> S
    
    V --> U
```

**Build Rule Overrides**
Sources: [debian/rules:10-11](), [debian/rules:13]()

The `override_dh_auto_test` directive disables automatic test execution during package building, allowing for controlled testing environments.

## Distribution and Maintenance

The packaging configuration supports deployment across multiple Debian-based distributions through the dynamic versioning system.

| Distribution | Version Format | Example |
|--------------|----------------|---------|
| Ubuntu 16.04 | `DATE~xenial` | `20180726~xenial` |
| Ubuntu 18.04 | `DATE~bionic` | `20180726~bionic` |
| Debian 9 | `DATE~stretch` | `20180726~stretch` |
| Debian 10 | `DATE~buster` | `20180726~buster` |

**Package Metadata**
Sources: [debian/control:1-15]()

The package description identifies libfvad as a WebRTC-derived VAD library, providing clear attribution and purpose statement for package managers and users.

**Copyright and Licensing**
Sources: [debian/copyright:1-6]()

The copyright file establishes the packaging contributor's rights while maintaining reference to the original WebRTC licensing through the upstream source.

Sources: [debian/control:1-15](), [debian/rules:1-16](), [debian/changelog:1-6](), [debian/copyright:1-6](), [debian/compat:1](), [debian/source/format:1]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/data/audio_tiny16.wav](tests/data/audio_tiny16.wav)
- [tests/data/audio_tiny32.wav](tests/data/audio_tiny32.wav)
- [tests/data/audio_tiny48.wav](tests/data/audio_tiny48.wav)
- [tests/data/audio_tiny8.wav](tests/data/audio_tiny8.wav)
- [tests/signal_processing_unittest.c](tests/signal_processing_unittest.c)
- [tests/vad_core_unittest.c](tests/vad_core_unittest.c)
- [tests/vad_filterbank_unittest.c](tests/vad_filterbank_unittest.c)
- [tests/vad_gmm_unittest.c](tests/vad_gmm_unittest.c)
- [tests/vad_sp_unittest.c](tests/vad_sp_unittest.c)
- [tests/vad_unittest.h](tests/vad_unittest.h)

</details>



This document provides a comprehensive overview of the testing infrastructure in libfvad, including unit tests, integration tests, and test data. The testing system validates both the Voice Activity Detection algorithms and the underlying signal processing components.

For information about the build systems that compile and run these tests, see [Build Systems](#5). For details about the example applications used in integration testing, see [Examples](#7).

## Test Framework Architecture

libfvad uses a custom test framework built around conditional compilation and test macros. The framework is designed to run individual test functions in isolation, with each test suite focusing on a specific component.

```mermaid
graph TD
    subgraph "Test Framework"
        A[test_common.h] --> B["Test Macros"]
        A --> C["Test Parameters"]
        D[test_common.c] --> E["Test Main Function"]
        D --> F["Assertion Functions"]
    end
    
    subgraph "Test Definitions"
        G[vad_unittest.h] --> H["Common Test Constants"]
        G --> I["ValidRatesAndFrameLengths()"]
        G --> J["kModes[], kRates[], kFrameLengths[]"]
    end
    
    subgraph "Unit Test Suites"
        K[vad_core_unittest.c] --> L["TEST_VAD_CORE_INIT"]
        K --> M["TEST_VAD_CORE_SET_MODE"]
        K --> N["TEST_VAD_CORE_CALC_VAD"]
        O[signal_processing_unittest.c] --> P["TEST_SPL_MACRO"]
        O --> Q["TEST_SPL_INLINE"]
        O --> R["TEST_SPL_LEADING_ZEROS"]
        S[vad_filterbank_unittest.c] --> T["Feature Extraction Tests"]
        U[vad_gmm_unittest.c] --> V["Gaussian Probability Tests"]
        W[vad_sp_unittest.c] --> X["Signal Processing Tests"]
    end
    
    A --> K
    A --> O
    A --> S
    A --> U
    A --> W
    G --> K
    G --> S
    G --> U
    G --> W
```

**Sources:** [tests/test_common.h](), [tests/test_common.c](), [tests/vad_unittest.h]()

## Test Execution Model

The testing framework uses preprocessor macros to enable specific test functions. Each test file contains multiple test functions, but only one is compiled and executed at a time based on the defined macro.

```mermaid
graph LR
    subgraph "Build System"
        A[Makefile] --> B["Define TEST_* Macro"]
        B --> C["Compile Single Test"]
    end
    
    subgraph "Test Execution"
        C --> D[test_main]
        D --> E["EXPECT_EQ()"]
        D --> F["ASSERT_EQ()"]
        E --> G["Test Pass/Fail"]
        F --> G
    end
    
    subgraph "Test Results"
        G --> H["Exit Code 0"]
        G --> I["Exit Code 1"]
        H --> J["Success"]
        I --> K["Failure"]
    end
```

**Sources:** [tests/test_common.c](), [tests/vad_core_unittest.c:15-30](), [tests/signal_processing_unittest.c:17-26]()

## VAD Core Testing

The VAD core tests validate the primary Voice Activity Detection functionality, including initialization, mode setting, and VAD calculation functions.

### Core Initialization Tests

The `TEST_VAD_CORE_INIT` test verifies proper initialization of the `VadInstT` structure:

```mermaid
graph TD
    A[WebRtcVad_InitCore] --> B["Null Pointer Check"]
    A --> C["Valid Pointer Check"]
    B --> D["Returns -1"]
    C --> E["Returns 0"]
    C --> F["Sets init_flag = 42"]
    
    G[test_main] --> H["malloc(sizeof(VadInstT))"]
    H --> A
    E --> I["EXPECT_EQ(0, result)"]
    F --> J["EXPECT_EQ(42, self->init_flag)"]
```

**Sources:** [tests/vad_core_unittest.c:15-30]()

### Mode Setting Tests

The `TEST_VAD_CORE_SET_MODE` test validates the mode setting functionality across all supported VAD modes:

| Test Case | Expected Result |
|-----------|----------------|
| Invalid mode (-1) | Returns -1 |
| Invalid mode (1000) | Returns -1 |
| Valid modes (0-3) | Returns 0 |

**Sources:** [tests/vad_core_unittest.c:33-52](), [tests/vad_unittest.h:16-18]()

### VAD Calculation Tests

The `TEST_VAD_CORE_CALC_VAD` test verifies VAD calculation functions for different sample rates:

- `WebRtcVad_CalcVad8khz()`
- `WebRtcVad_CalcVad16khz()`
- `WebRtcVad_CalcVad32khz()`
- `WebRtcVad_CalcVad48khz()`

**Sources:** [tests/vad_core_unittest.c:55-105](), [tests/vad_unittest.h:20-29]()

## Signal Processing Tests

The signal processing tests validate the WebRTC Signal Processing Library functions used by the VAD algorithm.

### Macro Tests

The `TEST_SPL_MACRO` test validates mathematical macros:

```mermaid
graph TD
    A[WEBRTC_SPL_MUL] --> B["Input: a=-3, B=21"]
    A --> C["Input: a=-3, b=WEBRTC_SPL_WORD32_MAX"]
    B --> D["Expected: -63"]
    C --> E["Expected: -2147483645"]
    
    F[test_main] --> G["EXPECT_EQ(-63, WEBRTC_SPL_MUL(a, B))"]
    F --> H["EXPECT_EQ(-2147483645, WEBRTC_SPL_MUL(a, b))"]
```

**Sources:** [tests/signal_processing_unittest.c:16-26]()

### Inline Function Tests

The `TEST_SPL_INLINE` test validates inline mathematical functions:

- `WebRtcSpl_GetSizeInBits()`
- `WebRtcSpl_NormW32()`
- `WebRtcSpl_NormU32()`

**Sources:** [tests/signal_processing_unittest.c:29-46]()

### Leading Zeros Tests

The `TEST_SPL_LEADING_ZEROS` test validates bit counting functions:

- `WebRtcSpl_CountLeadingZeros32()`
- `WebRtcSpl_CountLeadingZeros32_NotBuiltin()`

**Sources:** [tests/signal_processing_unittest.c:49-62]()

## Filterbank and GMM Tests

### Filterbank Tests

The filterbank tests validate feature extraction functionality using the `WebRtcVad_CalculateFeatures()` function with known reference values.

**Sources:** [tests/vad_filterbank_unittest.c:18-84]()

### GMM Tests  

The GMM tests validate Gaussian probability calculations using the `WebRtcVad_GaussianProbability()` function:

| Test Case | Input | Mean | Precision | Expected Output |
|-----------|-------|------|-----------|-----------------|
| At mean | 0 | 0 | 128 | 1048576 |
| Edge case | 59 | 0 | 128 | 1024 |
| Out of range | 105 | 0 | 128 | 0 |

**Sources:** [tests/vad_gmm_unittest.c:15-36]()

## Test Data and Audio Files

The test suite includes audio files in WAV format for different sample rates, used for integration testing and validation:

```mermaid
graph TD
    subgraph "Test Audio Files"
        A[audio_tiny8.wav] --> B["8kHz Sample Rate"]
        C[audio_tiny16.wav] --> D["16kHz Sample Rate"]
        E[audio_tiny32.wav] --> F["32kHz Sample Rate"]
        G[audio_tiny48.wav] --> H["48kHz Sample Rate"]
    end
    
    subgraph "Usage"
        I[wavtest.sh] --> J["Integration Test Script"]
        K[fvadwav] --> L["Example Application"]
        J --> A
        J --> C
        J --> E
        J --> G
        L --> A
        L --> C
        L --> E
        L --> G
    end
```

**Sources:** [tests/data/audio_tiny8.wav](), [tests/data/audio_tiny16.wav](), [tests/data/audio_tiny32.wav](), [tests/data/audio_tiny48.wav]()

## Test Parameter Constants

The test framework defines common constants used across multiple test suites:

- **Modes:** `kModes[] = {0, 1, 2, 3}` - All supported VAD modes
- **Sample Rates:** `kRates[] = {8000, 12000, 16000, 24000, 32000, 48000}` - Supported sample rates
- **Frame Lengths:** `kFrameLengths[] = {80, 120, 160, 240, 320, 480, 640, 960, 1440}` - Valid frame sizes

The `ValidRatesAndFrameLengths()` function validates combinations of sample rates and frame lengths to ensure only supported configurations are tested.

**Sources:** [tests/vad_unittest.h:16-35]()

---

# Page: Unit Tests

# Unit Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile.am](Makefile.am)
- [configure.ac](configure.ac)
- [tests/signal_processing_unittest.c](tests/signal_processing_unittest.c)
- [tests/test_common.c](tests/test_common.c)
- [tests/vad_core_unittest.c](tests/vad_core_unittest.c)
- [tests/vad_filterbank_unittest.c](tests/vad_filterbank_unittest.c)
- [tests/vad_gmm_unittest.c](tests/vad_gmm_unittest.c)
- [tests/vad_sp_unittest.c](tests/vad_sp_unittest.c)
- [tests/vad_unittest.h](tests/vad_unittest.h)

</details>



This document covers the unit test framework and test suites for the libfvad Voice Activity Detection library. The unit tests verify the correctness of both the core VAD algorithm components and the underlying signal processing utilities.

For information about integration testing using WAV files, see [Integration Tests](#6.2). For details on the build system configuration that enables testing, see [Build Systems](#5).

## Test Framework Architecture

The libfvad unit test framework is a lightweight custom testing system built around assertion macros. The framework consists of a main test harness that executes individual test functions and reports failures.

```mermaid
graph TD
    A[test_common.c] --> B["`test_main()`"]
    B --> C["`main()`"]
    
    D[test_common.h] --> E["`ASSERT_EQ`"]
    D --> F["`EXPECT_EQ`"]
    
    G[Individual Test Files] --> H["`TEST_VAD_CORE_INIT`"]
    G --> I["`TEST_SPL_SIGNAL_PROCESSING`"]
    G --> J["`TEST_VAD_FILTERBANK`"]
    
    E --> K["`assert_fail()`"]
    F --> L["`expect_fail()`"]
    
    H --> B
    I --> B
    J --> B
    
    K --> M["`exit(1)`"]
    L --> N["Sets expect_failed flag"]
    
    C --> O["Exit code 0: Success"]
    C --> P["Exit code 1: Assertion failed"]
    C --> Q["Exit code 2: Expectation failed"]
```

**Test Framework Components**

Sources: [tests/test_common.c:1-36]()

The test framework provides two types of assertions:

| Macro | Function | Behavior |
|-------|----------|----------|
| `ASSERT_EQ` | `assert_fail()` | Immediately exits with code 1 on failure |
| `EXPECT_EQ` | `expect_fail()` | Continues execution, exits with code 2 at end |

Each test file defines a `test_main()` function that contains the test logic. The framework calls this function from the main entry point at [tests/test_common.c:32-35]().

## Test Compilation Model

The unit tests use a unique compilation approach where individual test cases are controlled by preprocessor macros. Each test file contains multiple test functions, but only one is compiled per test executable based on the defined macro.

```mermaid
graph TD
    A["`signal_processing_unittest.c`"] --> B["`TEST_SPL_MACRO`"]
    A --> C["`TEST_SPL_INLINE`"]
    A --> D["`TEST_SPL_LEADING_ZEROS`"]
    A --> E["`TEST_SPL_MATH_OPERATIONS`"]
    A --> F["`TEST_SPL_SIGNAL_PROCESSING`"]
    A --> G["`TEST_SPL_RESAMPLE_48`"]
    
    H["`vad_core_unittest.c`"] --> I["`TEST_VAD_CORE_INIT`"]
    H --> J["`TEST_VAD_CORE_SET_MODE`"]
    H --> K["`TEST_VAD_CORE_CALC_VAD`"]
    
    B --> L["Compile with -DTEST_SPL_MACRO"]
    C --> M["Compile with -DTEST_SPL_INLINE"]
    I --> N["Compile with -DTEST_VAD_CORE_INIT"]
    
    L --> O["Test Executable: test_spl_macro"]
    M --> P["Test Executable: test_spl_inline"]
    N --> Q["Test Executable: test_vad_core_init"]
```

Sources: [tests/signal_processing_unittest.c:16-26](), [tests/vad_core_unittest.c:15-30]()

## Signal Processing Unit Tests

The signal processing tests verify the mathematical operations and utilities used by the VAD algorithm. These tests focus on the WebRTC signal processing library components.

### Mathematical Operations Tests

The `TEST_SPL_MACRO` test verifies basic multiplication operations:

```mermaid
graph TD
    A["`TEST_SPL_MACRO`"] --> B["`WEBRTC_SPL_MUL(a, B)`"]
    A --> C["`WEBRTC_SPL_MUL(a, b)`"]
    
    B --> D["Input: a=-3, B=21"]
    C --> E["Input: a=-3, b=WEBRTC_SPL_WORD32_MAX"]
    
    D --> F["Expected: -63"]
    E --> G["Expected: -2147483645"]
    
    F --> H["`EXPECT_EQ(-63, result)`"]
    G --> I["`EXPECT_EQ(-2147483645, result)`"]
```

Sources: [tests/signal_processing_unittest.c:17-25]()

### Bit Manipulation Tests

The `TEST_SPL_INLINE` test validates bit counting and normalization functions:

- `WebRtcSpl_GetSizeInBits()` - Calculates number of bits needed to represent a value
- `WebRtcSpl_NormW32()` - Normalizes 32-bit signed integers
- `WebRtcSpl_NormU32()` - Normalizes 32-bit unsigned integers

Sources: [tests/signal_processing_unittest.c:30-45]()

### Leading Zero Count Tests

The `TEST_SPL_LEADING_ZEROS` test verifies the leading zero counting implementations:

```mermaid
graph TD
    A["`TEST_SPL_LEADING_ZEROS`"] --> B["`WebRtcSpl_CountLeadingZeros32()`"]
    A --> C["`WebRtcSpl_CountLeadingZeros32_NotBuiltin()`"]
    
    B --> D["Test with 0: Expected 32"]
    C --> E["Test with 0: Expected 32"]
    
    B --> F["Test with powers of 2"]
    C --> G["Test with powers of 2"]
    
    F --> H["single_one = 1 << i"]
    G --> I["all_ones = 2 * single_one - 1"]
    
    H --> J["Expected: 31 - i"]
    I --> K["Expected: 31 - i"]
```

Sources: [tests/signal_processing_unittest.c:50-61]()

### Energy Calculation Tests

The `TEST_SPL_SIGNAL_PROCESSING` test validates the energy calculation function:

```mermaid
graph TD
    A["`TEST_SPL_SIGNAL_PROCESSING`"] --> B["Test Vector: [1, 2, 33, 100]"]
    
    B --> C["`WebRtcSpl_Energy(b16, kVectorSize, &bScale)`"]
    
    C --> D["Expected Energy: 11094"]
    C --> E["Expected Scale: 0"]
    
    D --> F["`EXPECT_EQ(11094, result)`"]
    E --> G["`EXPECT_EQ(0, bScale)`"]
```

Sources: [tests/signal_processing_unittest.c:78-98]()

## VAD Core Unit Tests

The VAD core tests verify the main Voice Activity Detection algorithm components, including initialization, mode setting, and VAD calculation functions.

### Initialization Tests

The `TEST_VAD_CORE_INIT` test validates the `WebRtcVad_InitCore()` function:

```mermaid
graph TD
    A["`TEST_VAD_CORE_INIT`"] --> B["Null pointer test"]
    A --> C["Valid pointer test"]
    
    B --> D["`WebRtcVad_InitCore(nullptr)`"]
    C --> E["`WebRtcVad_InitCore(self)`"]
    
    D --> F["Expected return: -1"]
    E --> G["Expected return: 0"]
    
    E --> H["Check init_flag = 42"]
    
    F --> I["`EXPECT_EQ(-1, result)`"]
    G --> J["`EXPECT_EQ(0, result)`"]
    H --> K["`EXPECT_EQ(42, self->init_flag)`"]
```

Sources: [tests/vad_core_unittest.c:16-29]()

### Mode Setting Tests

The `TEST_VAD_CORE_SET_MODE` test verifies the mode configuration function:

```mermaid
graph TD
    A["`TEST_VAD_CORE_SET_MODE`"] --> B["Invalid mode tests"]
    A --> C["Valid mode tests"]
    
    B --> D["`WebRtcVad_set_mode_core(self, -1)`"]
    B --> E["`WebRtcVad_set_mode_core(self, 1000)`"]
    
    C --> F["Loop through kModes array"]
    
    D --> G["Expected: -1"]
    E --> H["Expected: -1"]
    
    F --> I["kModes = [0, 1, 2, 3]"]
    I --> J["`WebRtcVad_set_mode_core(self, kModes[j])`"]
    J --> K["Expected: 0 for each mode"]
```

Sources: [tests/vad_core_unittest.c:34-51](), [tests/vad_unittest.h:17-18]()

### VAD Calculation Tests

The `TEST_VAD_CORE_CALC_VAD` test validates the VAD calculation functions for different sample rates:

- `WebRtcVad_CalcVad8khz()` - 8kHz VAD processing
- `WebRtcVad_CalcVad16khz()` - 16kHz VAD processing  
- `WebRtcVad_CalcVad32khz()` - 32kHz VAD processing
- `WebRtcVad_CalcVad48khz()` - 48kHz VAD processing

Sources: [tests/vad_core_unittest.c:56-104]()

## VAD Component Unit Tests

### Filterbank Tests

The filterbank tests verify the feature extraction component that processes audio into frequency bands for VAD analysis.

```mermaid
graph TD
    A["`vad_filterbank_unittest.c`"] --> B["`WebRtcVad_CalculateFeatures()`"]
    
    B --> C["Test with speech signal"]
    B --> D["Test with zero signal"]
    B --> E["Test with constant signal"]
    
    C --> F["Expected reference values"]
    D --> G["Expected kOffsetVector"]
    E --> H["Expected kOffsetVector"]
    
    F --> I["kReference = [48, 11, 11]"]
    G --> J["kOffsetVector = [368, 368, 272, 176, 176, 176]"]
    H --> K["Same as zero signal"]
```

Sources: [tests/vad_filterbank_unittest.c:18-83]()

### Gaussian Mixture Model Tests

The GMM tests validate the statistical modeling component used for VAD decision making:

```mermaid
graph TD
    A["`vad_gmm_unittest.c`"] --> B["`WebRtcVad_GaussianProbability()`"]
    
    B --> C["Input at mean"]
    B --> D["Largest valid input"]
    B --> E["Too large input"]
    
    C --> F["Expected: 1048576, delta: 0"]
    D --> G["Expected: 1024, delta: 7552"]
    E --> H["Expected: 0, delta: 13440"]
    
    F --> I["Mean test cases"]
    G --> J["Boundary test cases"]
    H --> K["Overflow test cases"]
```

Sources: [tests/vad_gmm_unittest.c:15-36]()

### VAD Signal Processing Tests

The VAD signal processing tests verify downsampling and minimum finding functions:

```mermaid
graph TD
    A["`vad_sp_unittest.c`"] --> B["`WebRtcVad_Downsampling()`"]
    A --> C["`WebRtcVad_FindMinimum()`"]
    
    B --> D["Test with zeros"]
    B --> E["Test with speech signal"]
    
    C --> F["Test with reference values"]
    C --> G["Test with different inputs"]
    
    D --> H["Expected: all outputs zero"]
    E --> I["Expected: state[0]=207, state[1]=2270"]
    
    F --> J["kReferenceMin array"]
    G --> K["Value-dependent minimums"]
```

Sources: [tests/vad_sp_unittest.c:15-65]()

## Test Parameters and Utilities

The test framework uses shared parameters and utilities defined in `vad_unittest.h`:

### Supported Configurations

| Parameter | Values | Purpose |
|-----------|--------|---------|
| Modes | `[0, 1, 2, 3]` | VAD sensitivity levels |
| Sample Rates | `[8000, 12000, 16000, 24000, 32000, 48000]` | Supported audio sample rates |
| Frame Lengths | `[80, 120, 160, 240, 320, 480, 640, 960, 1440]` | Valid frame sizes |

### Rate and Frame Length Validation

The `ValidRatesAndFrameLengths()` function validates that sample rate and frame length combinations are supported by the VAD algorithm. This ensures tests only run with valid configurations.

Sources: [tests/vad_unittest.h:17-34]()

## Test Data Management

The unit tests use programmatically generated test data rather than external files:

- **Zero signals**: All-zero arrays for silence testing
- **Speech signals**: Generated using `speech[i] = i * i` pattern
- **Constant signals**: Arrays filled with constant values
- **Reference vectors**: Pre-calculated expected output values

This approach ensures tests are self-contained and don't require external test data files, unlike the integration tests which use WAV files.

Sources: [tests/vad_core_unittest.c:84-86](), [tests/vad_filterbank_unittest.c:32-35]()

---

# Page: Integration Tests

# Integration Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Makefile.am](src/Makefile.am)
- [src/signal_processing/resample_fractional.c](src/signal_processing/resample_fractional.c)
- [tests/data/audio_tiny16.wav](tests/data/audio_tiny16.wav)
- [tests/data/audio_tiny32.wav](tests/data/audio_tiny32.wav)
- [tests/data/audio_tiny48.wav](tests/data/audio_tiny48.wav)
- [tests/data/audio_tiny8.wav](tests/data/audio_tiny8.wav)
- [tests/data/wavtest.expect](tests/data/wavtest.expect)
- [tests/wavtest.sh](tests/wavtest.sh)

</details>



## Purpose and Scope

This document describes libfvad's integration test infrastructure, which validates the complete system by testing the `fvadwav` example application against real audio data. These tests verify that the library correctly processes audio files at various sample rates, VAD modes, and frame lengths, ensuring the entire pipeline works as expected.

For information about unit tests that validate individual components, see [Unit Tests](#6.1). For details about the example application being tested, see [Examples](#7).

## Test Architecture

The integration tests are built around a comprehensive shell script that exercises the `fvadwav` example application using pre-recorded audio samples. The tests validate the complete audio processing pipeline from file input to VAD decision output.

```mermaid
graph TD
    A[wavtest.sh] --> B[fvadwav]
    B --> C[libfvad.so]
    C --> D[VAD Algorithm]
    
    E[Test Audio Files] --> B
    F[Expected Results] --> G[Result Comparison]
    B --> H[Actual Results]
    H --> G
    
    E1[audio_tiny8.wav] --> E
    E2[audio_tiny16.wav] --> E
    E3[audio_tiny32.wav] --> E
    E4[audio_tiny48.wav] --> E
    
    F1[wavtest.expect] --> F
```

Sources: [tests/wavtest.sh:1-29]()

## Test Execution Framework

The main integration test is implemented in `wavtest.sh`, which systematically tests all combinations of supported parameters:

### Test Parameters

The test script validates the following parameter combinations:

| Parameter | Values | Description |
|-----------|--------|-------------|
| Sample Rate | 8, 16, 32, 48 kHz | Supported audio sample rates |
| VAD Mode | 0, 1, 2, 3 | Aggressiveness levels (0=least, 3=most) |
| Frame Length | 10, 20, 30 ms | Audio frame durations |

### Test Matrix

```mermaid
graph LR
    A[4 Sample Rates] --> B[4 VAD Modes]
    B --> C[3 Frame Lengths]
    C --> D[48 Test Cases]
    
    A1[8kHz] --> A
    A2[16kHz] --> A
    A3[32kHz] --> A
    A4[48kHz] --> A
    
    B1[Mode 0] --> B
    B2[Mode 1] --> B
    B3[Mode 2] --> B
    B4[Mode 3] --> B
    
    C1[10ms] --> C
    C2[20ms] --> C
    C3[30ms] --> C
```

Sources: [tests/wavtest.sh:14-25]()

## Test Data

The integration tests use four carefully crafted audio files that contain identical audio content at different sample rates:

### Audio Test Files

- `audio_tiny8.wav` - 8 kHz sample rate
- `audio_tiny16.wav` - 16 kHz sample rate  
- `audio_tiny32.wav` - 32 kHz sample rate
- `audio_tiny48.wav` - 48 kHz sample rate

These files are small WAV files containing audio samples designed to test voice activity detection across the full range of supported sample rates.

### Expected Results

The `wavtest.expect` file contains the expected output for all 48 test combinations. Each test case is clearly delimited with headers indicating the specific parameters being tested.

Sources: [tests/wavtest.sh:4](), [tests/data/audio_tiny8.wav:1](), [tests/data/audio_tiny16.wav:1](), [tests/data/audio_tiny32.wav:1]()

## Test Workflow

The integration test follows this execution pattern:

```mermaid
sequenceDiagram
    participant Script as wavtest.sh
    participant App as fvadwav
    participant Lib as libfvad
    participant Files as Audio Files
    
    Script->>App: Check executable exists
    Script->>Files: For each audio file
    Script->>App: Run with parameters
    App->>Lib: Process audio
    Lib-->>App: VAD decisions
    App-->>Script: Output results
    Script->>Script: Append to result file
    Script->>Script: Compare with expected
    Script->>Script: Exit with status
```

### Execution Steps

1. **Executable Check**: Verify that `fvadwav` is built and executable
2. **Parameter Iteration**: Loop through all combinations of sample rates, modes, and frame lengths
3. **Test Execution**: Run `fvadwav` with current parameters on corresponding audio file
4. **Result Capture**: Collect output from each test run
5. **Comparison**: Compare consolidated results against expected output
6. **Status Report**: Return appropriate exit code for test success/failure

Sources: [tests/wavtest.sh:8-11](), [tests/wavtest.sh:14-25](), [tests/wavtest.sh:27-28]()

## Build Integration

The integration tests are integrated into the build system through the Makefile infrastructure. The test relies on the `fvadwav` executable being built and available in the expected location.

### Test Dependencies

```mermaid
graph TD
    A[Integration Tests] --> B[fvadwav executable]
    B --> C[libfvad library]
    C --> D[Core VAD components]
    
    E[Test Audio Files] --> A
    F[Expected Results] --> A
    
    D1[vad_core.c] --> D
    D2[vad_filterbank.c] --> D
    D3[vad_gmm.c] --> D
    D4[signal_processing] --> D
```

The build system ensures all necessary components are compiled before running integration tests.

Sources: [src/Makefile.am:27-30]()

## Running Integration Tests

### Prerequisites

- Built `fvadwav` executable in `../examples/` directory
- Test audio files in `tests/data/` directory
- Expected results file `tests/data/wavtest.expect`

### Execution

```bash
cd tests
./wavtest.sh
```

### Exit Codes

- `0` - All tests passed
- `1` - Test execution failed
- `2` - Results don't match expected output
- `77` - Test skipped (fvadwav not executable)

### Output Format

Each test case produces output in the format:
```
=== filename; mode X; Y ms ===
[VAD decision output]
```

Sources: [tests/wavtest.sh:18-22]()

## Test Coverage

The integration tests provide comprehensive coverage of the libfvad system by testing:

- **All supported sample rates** (8, 16, 32, 48 kHz)
- **All VAD aggressiveness modes** (0-3)
- **All supported frame lengths** (10, 20, 30 ms)
- **Real audio data processing** (not synthetic test signals)
- **Complete API usage** through the example application
- **Output format consistency** across all parameter combinations

This ensures that any changes to the core library components are validated against the expected behavior across the full operational parameter space.

Sources: [tests/wavtest.sh:14-25]()

---

# Page: Examples

# Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/fvadwav.c](examples/fvadwav.c)
- [include/fvad.h](include/fvad.h)
- [src/fvad.c](src/fvad.c)
- [tests/vad_unittest.c](tests/vad_unittest.c)

</details>



This document provides a detailed walkthrough of example applications that demonstrate real-world usage patterns of the libfvad library. The primary focus is on the `fvadwav` utility, which shows how to integrate libfvad with audio processing pipelines and handle various input/output scenarios.

For basic API usage patterns, see [API Reference](#3). For information about the testing infrastructure that also contains usage examples, see [Testing](#6).

## Overview

The libfvad repository includes a comprehensive example application called `fvadwav` that demonstrates practical usage of the Voice Activity Detection library. This command-line utility processes WAV audio files and provides voice activity detection results in multiple output formats.

### fvadwav Application Architecture

The `fvadwav` application in [examples/fvadwav.c]() demonstrates a complete integration of libfvad with audio file processing using the libsndfile library.

```mermaid
graph TD
    A[main] --> B["parse_int()"]
    A --> C["fvad_new()"]
    A --> D["Command Line Parsing"]
    A --> E["sf_open() - Input File"]
    A --> F["sf_open() - Output Files"]
    A --> G["process_sf()"]
    
    G --> H["sf_read_double()"]
    G --> I["Audio Format Conversion"]
    G --> J["fvad_process()"]
    G --> K["sf_write_double()"]
    G --> L["Statistics Collection"]
    
    D --> M["fvad_set_mode()"]
    D --> N["fvad_set_sample_rate()"]
    
    A --> O["fvad_free()"]
    A --> P["sf_close()"]
    
    subgraph "libfvad API"
        C
        M
        N
        J
        O
    end
    
    subgraph "libsndfile API"
        E
        F
        H
        K
        P
    end
```

Sources: [examples/fvadwav.c:101-249](), [include/fvad.h:36-90]()

## Command-Line Interface

The `fvadwav` utility provides a comprehensive command-line interface for voice activity detection processing:

### Command-Line Options

| Option | Parameter | Description | Default |
|--------|-----------|-------------|---------|
| `-m` | MODE | VAD operating mode (0-3) | 0 |
| `-f` | DURATION | Frame length in milliseconds (10, 20, 30) | 10 |
| `-o` | FILE | Output file for detected voice frames | None |
| `-n` | FILE | Output file for detected non-voice frames | None |
| `-l` | FILE | List file for per-frame detection results | None |
| `-h` | | Display help and exit | |

### Parameter Validation

The application includes robust parameter validation using the `parse_int()` function:

```mermaid
graph TD
    A["parse_int()"] --> B["strtol()"]
    B --> C{"errno == 0 && *endp == 0"}
    C -->|Yes| D{"val >= min && val <= max"}
    C -->|No| E["Return false"]
    D -->|Yes| F["Set *dest = val"]
    D -->|No| E
    F --> G["Return true"]
    
    H["Mode Validation"] --> I["parse_int(&mode, optarg, 0, 3)"]
    I --> J["fvad_set_mode(vad, mode)"]
    
    K["Frame Length Validation"] --> L["parse_int(&frame_ms, optarg, 10, 30)"]
    L --> M{"frame_ms % 10 == 0"}
    M -->|Yes| N["Accept frame length"]
    M -->|No| O["Reject frame length"]
```

Sources: [examples/fvadwav.c:85-98](), [examples/fvadwav.c:123-135]()

## Core Processing Flow

The main processing logic is implemented in the `process_sf()` function, which demonstrates the complete VAD processing pipeline:

### Audio Processing Pipeline

```mermaid
graph TD
    A["process_sf()"] --> B["Allocate buffers"]
    B --> C["buf0 = malloc(framelen * sizeof(double))"]
    B --> D["buf1 = malloc(framelen * sizeof(int16_t))"]
    
    C --> E["Read Loop"]
    D --> E
    
    E --> F["sf_read_double(infile, buf0, framelen)"]
    F --> G{"Read complete frame?"}
    G -->|Yes| H["Convert double to int16_t"]
    G -->|No| I["End processing"]
    
    H --> J["buf1[i] = buf0[i] * INT16_MAX"]
    J --> K["fvad_process(vad, buf1, framelen)"]
    
    K --> L{"VAD result"}
    L -->|"vadres < 0"| M["Error: VAD processing failed"]
    L -->|"vadres >= 0"| N["vadres = !!vadres"]
    
    N --> O["Write to output files"]
    N --> P["Write to list file"]
    N --> Q["Update statistics"]
    
    O --> R["sf_write_double(outfiles[vadres], buf0, framelen)"]
    P --> S["fprintf(listfile, '%d\n', vadres)"]
    Q --> T["frames[vadres]++"]
    Q --> U["Update segments if changed"]
    
    R --> V["Continue loop"]
    S --> V
    T --> V
    U --> V
    V --> F
    
    I --> W["Print statistics"]
    W --> X["Free buffers"]
```

Sources: [examples/fvadwav.c:21-80](), [examples/fvadwav.c:38-63]()

## API Usage Patterns

The `fvadwav` example demonstrates the complete libfvad API usage pattern:

### Initialization and Configuration

```mermaid
graph TD
    A["Application Start"] --> B["fvad_new()"]
    B --> C{"Instance created?"}
    C -->|No| D["Handle allocation error"]
    C -->|Yes| E["Configuration Phase"]
    
    E --> F["fvad_set_mode(vad, mode)"]
    F --> G{"Mode valid?"}
    G -->|No| H["Invalid mode error"]
    G -->|Yes| I["fvad_set_sample_rate(vad, rate)"]
    
    I --> J{"Sample rate valid?"}
    J -->|No| K["Invalid sample rate error"]
    J -->|Yes| L["Ready for processing"]
    
    L --> M["Processing Loop"]
    M --> N["fvad_process(vad, frame, length)"]
    N --> O{"Return value"}
    O -->|"-1"| P["Invalid frame length"]
    O -->|"0"| Q["Non-voice frame"]
    O -->|"1"| R["Voice frame"]
    
    Q --> S["Continue processing"]
    R --> S
    S --> M
    
    T["Application End"] --> U["fvad_free(vad)"]
```

Sources: [examples/fvadwav.c:114-118](), [examples/fvadwav.c:126-129](), [examples/fvadwav.c:190-193](), [examples/fvadwav.c:246]()

### Frame Processing Details

The example shows proper handling of different frame lengths and sample rates:

```mermaid
graph TD
    A["Audio File Properties"] --> B["in_info.samplerate"]
    A --> C["in_info.channels"]
    
    B --> D["fvad_set_sample_rate(vad, samplerate)"]
    C --> E{"channels == 1"}
    E -->|No| F["Error: Multi-channel not supported"]
    E -->|Yes| G["Calculate frame length"]
    
    G --> H["framelen = samplerate / 1000 * frame_ms"]
    H --> I["Valid combinations"]
    
    I --> J["8kHz: 80, 160, 240 samples"]
    I --> K["16kHz: 160, 320, 480 samples"]
    I --> L["32kHz: 320, 640, 960 samples"]
    I --> M["48kHz: 480, 960, 1440 samples"]
    
    J --> N["fvad_process(vad, frame, framelen)"]
    K --> N
    L --> N
    M --> N
```

Sources: [examples/fvadwav.c:185-193](), [examples/fvadwav.c:224-226](), [include/fvad.h:67-76](), [include/fvad.h:79-90]()

## Error Handling

The example demonstrates comprehensive error handling patterns:

### Error Handling Strategy

| Error Type | Detection Method | Handler Response |
|------------|------------------|-------------------|
| Memory allocation | `malloc()` returns NULL | Print error, goto cleanup |
| File operations | `sf_open()` returns NULL | Print libsndfile error, goto cleanup |
| Invalid parameters | API returns -1 | Print parameter error, goto cleanup |
| VAD processing | `fvad_process()` returns -1 | Print VAD error, goto cleanup |
| Audio format | Channel count != 1 | Print format error, goto cleanup |

### Cleanup Pattern

```mermaid
graph TD
    A["Error Detected"] --> B["Set retval = EXIT_FAILURE"]
    B --> C["goto fail"]
    C --> D["fail: label"]
    D --> E["goto end"]
    E --> F["end: label"]
    
    F --> G["Cleanup Resources"]
    G --> H["if (in_sf) sf_close(in_sf)"]
    G --> I["if (out_sf[i]) sf_close(out_sf[i])"]
    G --> J["if (list_file) fclose(list_file)"]
    G --> K["if (vad) fvad_free(vad)"]
    
    H --> L["return retval"]
    I --> L
    J --> L
    K --> L
    
    M["Success Path"] --> N["success: label"]
    N --> O["retval = EXIT_SUCCESS"]
    O --> E
```

Sources: [examples/fvadwav.c:231-249](), [examples/fvadwav.c:34-36](), [examples/fvadwav.c:45-48]()

## Output Formats and Statistics

The `fvadwav` utility provides multiple output formats for analysis:

### Statistical Output

The application calculates and displays comprehensive statistics:

```mermaid
graph TD
    A["Statistics Collection"] --> B["frames[2] = {0, 0}"]
    A --> C["segments[2] = {0, 0}"]
    
    D["Per-frame Processing"] --> E["frames[vadres]++"]
    D --> F{"prev != vadres"}
    F -->|Yes| G["segments[vadres]++"]
    F -->|No| H["Continue"]
    G --> I["prev = vadres"]
    
    J["Statistics Display"] --> K["Voice detection percentage"]
    J --> L["Voice segments count"]
    J --> M["Average voice segment length"]
    J --> N["Non-voice segments count"]
    J --> O["Average non-voice segment length"]
    
    K --> P["100.0 * frames[1] / (frames[0] + frames[1])"]
    L --> Q["segments[1]"]
    M --> R["frames[1] / segments[1]"]
    N --> S["segments[0]"]
    O --> T["frames[0] / segments[0]"]
```

Sources: [examples/fvadwav.c:28-29](), [examples/fvadwav.c:60-62](), [examples/fvadwav.c:65-72]()

### File Output Options

| Output Type | File Extension | Content | Usage |
|-------------|----------------|---------|-------|
| Voice frames | `.wav` | Audio containing only voice segments | `-o voice.wav` |
| Non-voice frames | `.wav` | Audio containing only non-voice segments | `-n noise.wav` |
| Detection list | `.txt` | Per-frame detection results (0/1) | `-l results.txt` |

Sources: [examples/fvadwav.c:50-58](), [examples/fvadwav.c:137-144]()

## Integration with Audio Libraries

The example demonstrates integration with the libsndfile library for audio I/O:

### Audio Format Handling

```mermaid
graph TD
    A["Input Audio"] --> B["sf_read_double()"]
    B --> C["Double-precision samples"]
    C --> D["Convert to int16_t"]
    D --> E["buf1[i] = buf0[i] * INT16_MAX"]
    
    E --> F["fvad_process(vad, buf1, framelen)"]
    F --> G["VAD Result"]
    
    G --> H["Output Processing"]
    H --> I["sf_write_double(outfiles[vadres], buf0, framelen)"]
    
    J["Output Configuration"] --> K["SF_FORMAT_WAV | SF_FORMAT_PCM_16"]
    K --> L["Single channel"]
    L --> M["Same sample rate as input"]
    
    subgraph "Format Conversion"
        N["libsndfile: double"] --> O["libfvad: int16_t"] 
        O --> P["libsndfile: double"]
    end
```

Sources: [examples/fvadwav.c:38-42](), [examples/fvadwav.c:56-57](), [examples/fvadwav.c:200-204]()

This example application serves as a comprehensive reference for integrating libfvad into real-world audio processing applications, demonstrating proper API usage, error handling, and output generation patterns.

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [README.md](README.md)
- [m4/.gitkeep](m4/.gitkeep)
- [tools/import-commit](tools/import-commit)
- [tools/import-paths](tools/import-paths)
- [tools/import.sh](tools/import.sh)

</details>



This guide covers the development workflow, contribution guidelines, and maintenance procedures for libfvad. It provides essential information for developers who want to contribute to or maintain the project, including code standards, testing procedures, and the upstream synchronization process.

For detailed information about importing changes from the upstream WebRTC repository, see [WebRTC Synchronization](#8.1). For documentation of shared utility functions and debugging aids, see [Common Utilities](#8.2).

## Development Environment Setup

The libfvad project supports development on Unix-like systems with standard C development tools. The required toolchain includes:

- **C Compiler**: GCC or Clang with C11 support
- **Build System**: Autotools (autoconf, automake, libtool) and pkg-config
- **Optional Dependencies**: libsndfile for example applications
- **Testing**: Standard Make-based test runner

### Recommended Compiler Flags

The project recommends specific compiler flags for development to ensure code quality and portability:

```
-std=c11 -Wall -Wextra -Wpedantic
```

These flags enable C11 standard compliance and comprehensive warning detection during development.

Sources: [README.md:28]()

## Code Standards and Architecture

The codebase follows a clean separation between public API and internal implementation:

### Development Workflow

```mermaid
graph TD
    A["Developer Setup"] --> B["autoreconf -i"]
    B --> C["./configure --enable-examples"]
    C --> D["make"]
    D --> E["make check"]
    E --> F["Development Testing"]
    F --> G["make distcheck"]
    G --> H["CI Validation"]
    
    subgraph "Build Outputs"
        I["libfvad.a/.so"]
        J["fvadwav example"]
        K["test executables"]
    end
    
    subgraph "Test Suite"
        L["Unit Tests"]
        M["Integration Tests"]
        N["WAV Processing Tests"]
    end
    
    D --> I
    D --> J
    E --> K
    E --> L
    E --> M
    F --> N
    
    H --> O["Ready for Release"]
```

Sources: [README.md:10-29](), [.travis.yml:11-13]()

## Contributing Workflow

### Branch Structure

The project maintains a specific branching strategy to facilitate upstream synchronization:

```mermaid
graph TD
    subgraph "WebRTC Upstream"
        A["WebRTC Repository<br/>chromium.googlesource.com/external/webrtc"]
    end
    
    subgraph "libfvad Branches"
        B["upstream-import<br/>Unmodified WebRTC Files"]
        C["upstream-renamed<br/>Files Moved to libfvad Structure"]
        D["master<br/>Final libfvad Code"]
    end
    
    subgraph "Import Tools"
        E["tools/import.sh<br/>Import Script"]
        F["tools/import-paths<br/>File List Configuration"]
        G["tools/import-commit<br/>Commit Hash Tracking"]
    end
    
    A --> E
    E --> B
    B --> C
    C --> D
    
    F --> E
    G --> E
    E --> G
    
    subgraph "Merge Process"
        H["Import Changes"] --> I["Merge to upstream-renamed"]
        I --> J["Merge to master"]
        J --> K["Resolve Conflicts"]
        K --> L["Test Integration"]
    end
    
    B --> H
    C --> I
    D --> J
```

The intermediate `upstream-renamed` branch is necessary because git merge would treat heavily modified and renamed files as new files without this step.

Sources: [README.md:49-63]()

## Testing and Continuous Integration

### Test Execution

Tests are run using the standard Make-based test runner:

```bash
make check
```

### CI Configuration

The project uses Travis CI for continuous integration with the following configuration:

```mermaid
graph TD
    subgraph "CI Environment"
        A["Travis CI<br/>Linux Environment"]
        B["GCC Compiler"]
        C["Clang Compiler"]
        D["libsndfile1-dev<br/>Package Dependency"]
    end
    
    subgraph "Build Steps"
        E["autoreconf -i<br/>Generate Build Scripts"]
        F["./configure<br/>Configure Build"]
        G["make distcheck<br/>Full Test Suite"]
    end
    
    subgraph "Test Coverage"
        H["Unit Tests"]
        I["Integration Tests"]
        J["Distribution Package Tests"]
    end
    
    A --> B
    A --> C
    A --> D
    B --> E
    C --> E
    D --> F
    E --> F
    F --> G
    G --> H
    G --> I
    G --> J
```

The `make distcheck` target provides comprehensive validation including:
- Source code compilation
- Test suite execution
- Distribution package creation
- Clean build verification

Sources: [.travis.yml:1-13](), [README.md:29]()

## Maintenance and Upstream Synchronization

### Import Process Overview

The project maintains synchronization with the upstream WebRTC codebase through a structured import process:

```mermaid
graph TD
    subgraph "Import Configuration"
        A["tools/import-paths<br/>File List"]
        B["tools/import-commit<br/>Current Commit Hash"]
    end
    
    subgraph "Import Process"
        C["tools/import.sh<br/>Import Script"]
        D["Local WebRTC Clone<br/>Source Repository"]
        E["git format-patch<br/>Extract Changes"]
        F["git am<br/>Apply Changes"]
    end
    
    subgraph "Tracked Files"
        G["common_audio/vad/*<br/>VAD Implementation"]
        H["common_audio/signal_processing/*<br/>Signal Processing"]
        I["data/voice_engine/*.wav<br/>Test Audio Files"]
        J["LICENSE, AUTHORS, PATENTS<br/>Legal Files"]
    end
    
    A --> C
    B --> C
    C --> D
    D --> E
    E --> F
    F --> B
    
    G --> A
    H --> A
    I --> A
    J --> A
```

The import process tracks specific files from the WebRTC repository as defined in `tools/import-paths` and maintains the current synchronization state in `tools/import-commit`.

Sources: [tools/import.sh:1-46](), [tools/import-paths:1-79](), [tools/import-commit:1-2](), [README.md:44-63]()

## Release Process

### Distribution Validation

The project uses `make distcheck` as the primary validation mechanism for releases. This target:

1. Creates a distribution tarball
2. Extracts it to a clean directory
3. Builds the entire project from scratch
4. Runs the complete test suite
5. Verifies the installation process

### Version Management

Version information is managed through the autotools build system configuration, ensuring consistent versioning across all build outputs and package metadata.

Sources: [.travis.yml:13](), [README.md:10-15]()

---

# Page: WebRTC Synchronization

# WebRTC Synchronization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [README.md](README.md)
- [m4/.gitkeep](m4/.gitkeep)
- [tools/import-commit](tools/import-commit)
- [tools/import-paths](tools/import-paths)
- [tools/import.sh](tools/import.sh)

</details>



This document explains how to import changes from the upstream WebRTC repository and maintain synchronization with the WebRTC Native Code package. This process ensures that libfvad can benefit from bug fixes and improvements made to the VAD engine in the upstream WebRTC codebase.

For information about the internal VAD algorithm components that are synchronized, see [VAD Core Algorithm](#4.1). For details about the signal processing components that are imported, see [Signal Processing Components](#4.2).

## Branch Structure

The libfvad repository uses a three-branch workflow to facilitate clean merging of upstream changes while maintaining the libfvad-specific directory structure and API adaptations.

### Branch Workflow

```mermaid
graph TD
    A["WebRTC Native Code Repository"] --> B["upstream-import branch"]
    B --> C["upstream-renamed branch"] 
    C --> D["master branch"]
    
    subgraph "libfvad Repository"
        B
        C
        D
    end
    
    E["tools/import.sh"] --> B
    F["Manual file moves"] --> C
    G["libfvad API adaptations"] --> D
    
    B --> H["Unmodified WebRTC files<br/>Original directory structure"]
    C --> I["Unmodified WebRTC files<br/>libfvad directory structure"]
    D --> J["Final libfvad code<br/>with API wrapper"]
```

**Sources:** [README.md:48-63]()

The three branches serve distinct purposes:

| Branch | Purpose | Content |
|--------|---------|---------|
| `upstream-import` | Raw WebRTC import | Contains unmodified files from WebRTC in original directory structure |
| `upstream-renamed` | Structure alignment | Same files but moved to libfvad directory structure |
| `master` | Production code | Final libfvad code with API wrapper and adaptations |

This intermediate branch structure is necessary because Git would treat files that were both renamed and heavily modified as entirely new files, making merge tracking difficult.

**Sources:** [README.md:61-63]()

## Import Tools and Process

### Import Script Architecture

```mermaid
graph TD
    A["tools/import.sh"] --> B["tools/import-paths"]
    A --> C["tools/import-commit"]
    A --> D["WebRTC Repository Clone"]
    
    B --> E["File path list<br/>grep -e '^[^#]'"]
    C --> F["Previous commit hash<br/>head -n 1"]
    D --> G["New commit hash<br/>git log --format='%H' -1"]
    
    E --> H["git format-patch"]
    F --> H
    G --> H
    
    H --> I["git am --whitespace=fix"]
    I --> J["Updated import/ directory"]
    J --> K["tools/import-commit updated"]
```

**Sources:** [tools/import.sh:1-46]()

### Import Configuration Files

The import process is controlled by two key configuration files:

#### import-paths File Structure

The `tools/import-paths` file contains a hand-edited list of all files imported from WebRTC:

```
# Core VAD files
common_audio/vad/vad_core.c
common_audio/vad/vad_core.h
common_audio/vad/vad_filterbank.c
common_audio/vad/vad_gmm.c
common_audio/vad/webrtc_vad.c

# Signal processing files  
common_audio/signal_processing/energy.c
common_audio/signal_processing/division_operations.c
common_audio/signal_processing/resample_48khz.c

# Test files
common_audio/vad/vad_core_unittest.cc
common_audio/signal_processing/signal_processing_unittest.cc

# Test data
data/voice_engine/audio_tiny8.wav
data/voice_engine/audio_tiny16.wav
```

**Sources:** [tools/import-paths:1-79]()

#### import-commit Tracking

The `tools/import-commit` file contains the most recent imported commit hash:

```
ebd9abc1a23db8fe9acfd163155e0f9bc544b10e
```

**Sources:** [tools/import-commit:1-2]()

## File Mapping

### WebRTC to libfvad Directory Structure

```mermaid
graph LR
    subgraph "WebRTC Repository"
        A["common_audio/vad/vad_core.c"]
        B["common_audio/vad/vad_filterbank.c"] 
        C["common_audio/vad/vad_gmm.c"]
        D["common_audio/signal_processing/energy.c"]
        E["common_audio/signal_processing/resample_48khz.c"]
        F["data/voice_engine/audio_tiny8.wav"]
    end
    
    subgraph "libfvad Repository"
        G["src/vad/vad_core.c"]
        H["src/vad/vad_filterbank.c"]
        I["src/vad/vad_gmm.c"] 
        J["src/signal_processing/energy.c"]
        K["src/signal_processing/resample_48khz.c"]
        L["tests/data/audio_tiny8.wav"]
    end
    
    A --> G
    B --> H
    C --> I
    D --> J
    E --> K
    F --> L
```

**Sources:** [README.md:36-42](), [tools/import-paths:19-33](), [tools/import-paths:72-78]()

### Imported Component Categories

| Category | WebRTC Source | libfvad Destination | Purpose |
|----------|---------------|---------------------|---------|
| VAD Core | `common_audio/vad/` | `src/vad/` | Voice activity detection algorithm |
| Signal Processing | `common_audio/signal_processing/` | `src/signal_processing/` | Audio processing utilities |
| Unit Tests | `*_unittest.cc` | `tests/` | Test suite validation |
| Test Data | `data/voice_engine/` | `tests/data/` | Audio samples for testing |
| Legal Files | `LICENSE`, `AUTHORS`, `PATENTS` | Root directory | Legal compliance |

**Sources:** [tools/import-paths:4-37]()

## Synchronization Workflow

### Step-by-Step Process

1. **Preparation**: Ensure you have a local clone of the WebRTC repository
2. **Switch to import branch**: Check out the `upstream-import` branch
3. **Run import script**: Execute the import process
4. **Merge to renamed branch**: Move changes to `upstream-renamed` branch
5. **Final merge**: Integrate changes into `master` branch

### Import Script Execution

The `tools/import.sh` script performs the following operations:

```bash
# Check for new commits in WebRTC affecting imported files
OLDCOMMIT=$(head -n 1 tools/import-commit)
NEWCOMMIT=$(cd "$SRCREPO"; git log --format='%H' -1 -- $PATHS)

# Generate and apply patches
(cd "$SRCREPO"; git format-patch -M -B --stdout "$OLDCOMMIT..$NEWCOMMIT" -- $PATHS) | \
    git am --whitespace=fix --directory=import

# Update commit tracking
echo "$NEWCOMMIT" > tools/import-commit
```

**Sources:** [tools/import.sh:25-40]()

### Script Usage

```bash
./tools/import.sh /path/to/webrtc/repository
```

The script validates:
- Must be run from repository root directory
- WebRTC repository path must be a valid directory
- Automatically detects if there are new changes to import

**Sources:** [tools/import.sh:5-21]()

### Handling Directory Structure Changes

The import process accounts for WebRTC's evolving directory structure. The `tools/import-paths` file includes both current and legacy path formats:

- Current format: `common_audio/vad/vad_core.c`
- Legacy format: `webrtc/common_audio/vad/vad_core.c`

This dual approach ensures compatibility with different WebRTC repository states and handles the historical reorganization where the `webrtc/` subdirectory was moved one level up.

**Sources:** [tools/import-paths:40-70]()

### Merge Strategy

The three-branch workflow prevents Git from losing track of file history during the synchronization process:

1. **upstream-import**: Raw import preserves original WebRTC file structure
2. **upstream-renamed**: File moves are handled as pure renames without content changes
3. **master**: Content modifications for libfvad integration are applied separately

This approach ensures that `git merge` can properly track file evolution across both renaming and content modification operations.

**Sources:** [README.md:60-63]()

---

# Page: Common Utilities

# Common Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AUTHORS](AUTHORS)
- [LICENSE](LICENSE)
- [PATENTS](PATENTS)
- [src/common.h](src/common.h)
- [tests/test_common.h](tests/test_common.h)

</details>



This page documents the shared utility functions, macros, and debugging aids used throughout the libfvad codebase. These utilities provide cross-platform compatibility, debugging support, and testing infrastructure that enables the library to work consistently across different environments while maintaining compatibility with the upstream WebRTC codebase.

For information about WebRTC synchronization and upstream compatibility, see [WebRTC Synchronization](#8.1). For testing infrastructure that uses these utilities, see [Testing](#6).

## Core Common Utilities

The primary common utilities are defined in `src/common.h`, which serves as the central header for shared functionality across the entire libfvad codebase. This header provides WebRTC compatibility macros, debugging utilities, and platform-specific workarounds.

### WebRTC Compatibility Layer

The library maintains compatibility with WebRTC's debugging and assertion infrastructure through a set of replacement macros that map WebRTC's original macros to standard C equivalents:

| WebRTC Macro | libfvad Replacement | Purpose |
|--------------|-------------------|---------|
| `RTC_COMPILE_ASSERT` | `static_assert` | Compile-time assertions |
| `RTC_DCHECK` | `assert` | Runtime debug checks |
| `RTC_DCHECK_GT` | `assert((a) > (b))` | Greater-than debug checks |
| `RTC_DCHECK_LT` | `assert((a) < (b))` | Less-than debug checks |
| `RTC_DCHECK_LE` | `assert((a) <= (b))` | Less-than-or-equal debug checks |

These macros are defined in [src/common.h:20-24]() and enable libfvad to use the same debugging patterns as the upstream WebRTC code while providing appropriate behavior in a standalone library context.

### Sanitizer Support

The library includes conditional support for compiler sanitizers through the `RTC_NO_SANITIZE` macro system. This allows specific functions to be excluded from sanitizer analysis when necessary:

```c
#define RTC_NO_SANITIZE(what) __attribute__((no_sanitize(what)))
```

The implementation uses compiler feature detection to provide sanitizer support only when available, falling back to an empty macro definition on unsupported compilers. This is implemented in [src/common.h:27-34]().

### Array Utilities

A simple but widely-used utility macro `arraysize` provides compile-time array size calculation:

```c
#define arraysize(a) (sizeof (a) / sizeof *(a))
```

This macro is defined in [src/common.h:36]() and is used throughout the codebase for safe array iteration and bounds checking.

## Utility Dependencies and Usage

Common Utilities Dependency Graph:

```mermaid
graph TD
    subgraph "Standard Headers"
        A["stdlib.h"]
        B["stdint.h"] 
        C["stdbool.h"]
        D["assert.h"]
    end
    
    subgraph "Core Utilities"
        E["src/common.h"]
        F["RTC_COMPILE_ASSERT"]
        G["RTC_DCHECK_*"]
        H["RTC_NO_SANITIZE"]
        I["arraysize"]
    end
    
    subgraph "Test Utilities"
        J["tests/test_common.h"]
        K["ASSERT_TRUE"]
        L["EXPECT_TRUE"]
        M["assert_fail"]
        N["expect_fail"]
    end
    
    subgraph "Core Library Components"
        O["src/vad/*.c"]
        P["src/signal_processing/*.c"]
        Q["src/fvad.c"]
    end
    
    subgraph "Test Components"
        R["tests/*_unittest.c"]
        S["Test Framework"]
    end
    
    A --> E
    B --> E
    C --> E
    D --> E
    
    E --> F
    E --> G
    E --> H
    E --> I
    
    E --> J
    J --> K
    J --> L
    J --> M
    J --> N
    
    E --> O
    E --> P
    E --> Q
    
    J --> R
    J --> S
    
    F --> O
    G --> O
    H --> O
    I --> O
    
    F --> P
    G --> P
    H --> P
    I --> P
```

Sources: [src/common.h:1-39](), [tests/test_common.h:1-27]()

## Test Utilities Framework

The test utilities in `tests/test_common.h` extend the core common utilities with testing-specific functionality. This framework provides a lightweight testing infrastructure that mirrors common testing patterns while remaining minimal and self-contained.

### Test Assertion Macros

The test framework provides assertion macros that follow the Google Test pattern but are implemented using simple C constructs:

| Macro | Purpose | Behavior |
|-------|---------|----------|
| `ASSERT_TRUE(cond)` | Fatal assertion | Calls `assert_fail` on failure |
| `EXPECT_TRUE(cond)` | Non-fatal assertion | Calls `expect_fail` on failure |
| `ASSERT_EQ(val1, val2)` | Fatal equality check | Wrapper around `ASSERT_TRUE` |
| `EXPECT_EQ(val1, val2)` | Non-fatal equality check | Wrapper around `EXPECT_TRUE` |

These macros are defined in [tests/test_common.h:16-21]() and provide file and line number information for debugging test failures.

### Test Failure Handling

The test framework includes dedicated failure handling functions that provide detailed error reporting:

- `assert_fail(const char *s, const char *file, int line)` - Handles fatal test failures
- `expect_fail(const char *s, const char *file, int line)` - Handles non-fatal test failures

These functions are declared in [tests/test_common.h:22-23]() and implemented in the test framework to provide consistent error reporting across all unit tests.

### Compatibility Definitions

The test utilities include compatibility definitions for modern C++ concepts used in the original WebRTC tests:

```c
#define nullptr NULL
```

This definition in [tests/test_common.h:25]() allows test code to use `nullptr` while maintaining C compatibility.

## Test Utilities Integration

Test Framework Integration:

```mermaid
graph TD
    subgraph "Test Common Framework"
        A["tests/test_common.h"]
        B["ASSERT_TRUE"]
        C["EXPECT_TRUE"]
        D["assert_fail"]
        E["expect_fail"]
    end
    
    subgraph "Core Common Utilities"
        F["src/common.h"]
        G["RTC_DCHECK"]
        H["assert.h"]
    end
    
    subgraph "Unit Test Suites"
        I["tests/vad_core_unittest.c"]
        J["tests/vad_filterbank_unittest.c"]
        K["tests/vad_gmm_unittest.c"]
        L["tests/signal_processing_unittest.c"]
    end
    
    subgraph "Test Execution"
        M["test_main"]
        N["Test Results"]
        O["Error Reporting"]
    end
    
    F --> A
    H --> F
    G --> F
    
    A --> B
    A --> C
    A --> D
    A --> E
    
    B --> I
    B --> J
    B --> K
    B --> L
    
    C --> I
    C --> J
    C --> K
    C --> L
    
    D --> M
    E --> M
    
    I --> N
    J --> N
    K --> N
    L --> N
    
    D --> O
    E --> O
```

Sources: [tests/test_common.h:14-27](), [src/common.h:17-24]()

## Usage Patterns

### Debug Assertions in Core Code

Throughout the VAD and signal processing components, debug assertions are used to verify preconditions and invariants:

```c
// Example usage pattern from VAD core
RTC_DCHECK_GT(frame_length, 0);
RTC_DCHECK_LE(frame_length, kMaxFrameLength);
```

These assertions are active in debug builds and are compiled out in release builds, providing runtime verification during development without performance overhead in production.

### Array Size Calculations

The `arraysize` macro is commonly used for safe iteration over statically-allocated arrays:

```c
// Example usage pattern
static const int kFilterCoeffs[] = {1, 2, 3, 4, 5};
for (int i = 0; i < arraysize(kFilterCoeffs); i++) {
    // Process coefficient
}
```

This pattern ensures that loops automatically adjust when array sizes change, preventing buffer overrun vulnerabilities.

### Test Assertion Patterns

Unit tests use the assertion macros to verify expected behavior:

```c
// Example test pattern
EXPECT_EQ(0, fvad_set_mode(vad, 0));
ASSERT_TRUE(vad != nullptr);
```

The distinction between `ASSERT_*` and `EXPECT_*` macros allows tests to continue execution after non-fatal failures while stopping on critical failures.

## Relationship to WebRTC Upstream

The common utilities serve as a compatibility layer that allows libfvad to maintain synchronization with the upstream WebRTC codebase while providing appropriate behavior in a standalone library context. The macro definitions in `src/common.h` directly correspond to WebRTC's internal debugging and assertion infrastructure, enabling imported code to compile and behave correctly without modification.

This compatibility layer is essential for the import process described in [WebRTC Synchronization](#8.1), as it allows WebRTC code to be imported with minimal changes while maintaining the same debugging and safety characteristics.

Sources: [src/common.h:1-39](), [tests/test_common.h:1-27](), [AUTHORS:1-97](), [LICENSE:1-31]()