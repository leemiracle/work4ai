<!-- source: DeepWiki mcp.deepwiki.com · repo dpirch/libfvad · page 1 Overview · fetched 2026-11-25 -->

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

