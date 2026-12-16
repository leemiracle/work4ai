<!-- source: DeepWiki mcp.deepwiki.com · repo dpirch/libfvad · page 3 API Reference · fetched 2026-11-25 -->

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

