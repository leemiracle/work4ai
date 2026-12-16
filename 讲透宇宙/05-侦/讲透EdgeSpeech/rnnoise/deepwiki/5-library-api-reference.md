<!-- source: DeepWiki mcp.deepwiki.com · repo xiph/rnnoise · page 5 Library API Reference · fetched 2026-11-25 -->

# Library API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/rnnoise_demo.c](examples/rnnoise_demo.c)
- [include/rnnoise.h](include/rnnoise.h)
- [src/common.h](src/common.h)

</details>



## Purpose and Scope

This document provides a comprehensive reference for the public API of the RNNoise library. It covers all functions and data types exposed by the library, their parameters, return values, and proper usage patterns. This reference is intended for developers integrating RNNoise's noise suppression capabilities into their applications.

For information about the core denoising system implementation, see [Core Denoising System](#2).

Sources: [include/rnnoise.h:1-132]()

## API Overview

The RNNoise API is designed to be simple and straightforward, focusing on three main operations:

1. Initialization (creating denoising state)
2. Frame processing (denoising audio frames)
3. Cleanup (releasing resources)

The API also provides optional functionality for loading custom neural network models.

### API Data Structures

```mermaid
classDiagram
    class "DenoiseState" {
        <<opaque struct>>
        Internal state for noise suppression
    }
    
    class "RNNModel" {
        <<opaque struct>>
        Neural network model data
    }
    
    "DenoiseState" --> "RNNModel" : references
```

Sources: [include/rnnoise.h:51-52]()

## Function Categories

The RNNoise API functions can be grouped into three main categories:

### API Function Categories

```mermaid
flowchart TB
    subgraph "RNNoise API"
        direction TB
        A["Memory Management"] --> A1["rnnoise_get_size()"]
        A --> A2["rnnoise_init()"]
        A --> A3["rnnoise_create()"]
        A --> A4["rnnoise_destroy()"]
        
        B["Audio Processing"] --> B1["rnnoise_get_frame_size()"]
        B --> B2["rnnoise_process_frame()"]
        
        C["Model Management"] --> C1["rnnoise_model_from_buffer()"]
        C --> C2["rnnoise_model_from_file()"]
        C --> C3["rnnoise_model_from_filename()"]
        C --> C4["rnnoise_model_free()"]
    end
```

Sources: [include/rnnoise.h:57-125]()

## Typical API Usage Pattern

Below is the typical sequence for using the RNNoise API:

### API Usage Flow

```mermaid
sequenceDiagram
    participant "App" as Application
    participant "API" as RNNoise API
    participant "DS" as DenoiseState
    participant "RM" as RNNModel
    
    Note over "App": Initialization Phase
    
    opt Load Custom Model
        "App"->>+"API": rnnoise_model_from_filename("model.bin")
        "API"->>+"RM": Create and load
        "RM"-->>-"API": Model loaded
        "API"-->>-"App": Return RNNModel pointer
    end
    
    "App"->>+"API": rnnoise_create(model)
    "API"->>+"DS": Allocate and initialize
    "DS"-->>-"API": Initialization complete
    "API"-->>-"App": Return DenoiseState pointer
    
    Note over "App": Processing Phase
    
    loop For each audio frame
        "App"->>+"API": rnnoise_process_frame(st, out, in)
        "API"->>+"DS": Process frame
        "DS"-->>-"API": Return processed data
        "API"-->>-"App": Return VAD probability
    end
    
    Note over "App": Cleanup Phase
    
    "App"->>+"API": rnnoise_destroy(st)
    "API"->>+"DS": Free resources
    "DS"-->>-"API": Resources freed
    "API"-->>-"App": Complete
    
    opt If custom model was used
        "App"->>+"API": rnnoise_model_free(model)
        "API"->>+"RM": Free resources
        "RM"-->>-"API": Resources freed
        "API"-->>-"App": Complete
    end
```

Sources: [include/rnnoise.h:80-125](), [examples/rnnoise_demo.c:33-68]()

## Memory Management Functions

### rnnoise_get_size

```c
int rnnoise_get_size(void);
```

Returns the size of the `DenoiseState` structure in bytes.

**Returns:**
- Size of `DenoiseState` in bytes.

**Usage:**
Useful when manually allocating memory for a `DenoiseState` object.

Sources: [include/rnnoise.h:57]()

### rnnoise_init

```c
int rnnoise_init(DenoiseState *st, RNNModel *model);
```

Initializes a pre-allocated `DenoiseState` structure.

**Parameters:**
- `st`: Pointer to a pre-allocated `DenoiseState` structure.
- `model`: Pointer to an `RNNModel` to use, or NULL to use the default model.

**Returns:**
- 0 on success.

**Usage:**
Use when you want to allocate the `DenoiseState` yourself rather than using `rnnoise_create()`.

Sources: [include/rnnoise.h:71]()

### rnnoise_create

```c
DenoiseState *rnnoise_create(RNNModel *model);
```

Allocates and initializes a new `DenoiseState`.

**Parameters:**
- `model`: Pointer to an `RNNModel` to use, or NULL to use the default model.

**Returns:**
- Pointer to the newly created `DenoiseState` on success.
- NULL on failure.

**Usage:**
The standard way to create a new denoising instance.

Sources: [include/rnnoise.h:80]()

### rnnoise_destroy

```c
void rnnoise_destroy(DenoiseState *st);
```

Frees a `DenoiseState` created by `rnnoise_create()`.

**Parameters:**
- `st`: Pointer to the `DenoiseState` to free.

**Usage:**
Must be called for any `DenoiseState` created with `rnnoise_create()` to avoid memory leaks.

Sources: [include/rnnoise.h:87]()

## Audio Processing Functions

### rnnoise_get_frame_size

```c
int rnnoise_get_frame_size(void);
```

Returns the number of samples processed by `rnnoise_process_frame()` at a time.

**Returns:**
- Number of samples per frame (typically 480 for 10ms at 48kHz).

**Usage:**
Used to allocate appropriate buffer sizes for processing.

Sources: [include/rnnoise.h:62]()

### rnnoise_process_frame

```c
float rnnoise_process_frame(DenoiseState *st, float *out, const float *in);
```

Processes a frame of audio, removing noise.

**Parameters:**
- `st`: Pointer to the `DenoiseState`.
- `out`: Output buffer for denoised samples (must be at least `rnnoise_get_frame_size()` large).
- `in`: Input buffer containing noisy samples (must be at least `rnnoise_get_frame_size()` large).

**Returns:**
- Voice activity detection (VAD) probability between 0 and 1.

**Usage:**
The core function for processing audio frames.

Sources: [include/rnnoise.h:94]()

## Model Management Functions

### rnnoise_model_from_buffer

```c
RNNModel *rnnoise_model_from_buffer(const void *ptr, int len);
```

Loads a model from a memory buffer.

**Parameters:**
- `ptr`: Pointer to the buffer containing the model data.
- `len`: Length of the buffer in bytes.

**Returns:**
- Pointer to the loaded `RNNModel` on success.
- NULL on failure.

**Usage:**
Useful for loading models from memory rather than files.

**Note:**
The buffer must remain valid until after the returned model is destroyed.

Sources: [include/rnnoise.h:102]()

### rnnoise_model_from_file

```c
RNNModel *rnnoise_model_from_file(FILE *f);
```

Loads a model from an opened file.

**Parameters:**
- `f`: Pointer to an opened FILE.

**Returns:**
- Pointer to the loaded `RNNModel` on success.
- NULL on failure.

**Usage:**
Use when you already have an open file handle.

**Note:**
The file must not be closed until after the returned model is destroyed.

Sources: [include/rnnoise.h:111]()

### rnnoise_model_from_filename

```c
RNNModel *rnnoise_model_from_filename(const char *filename);
```

Loads a model from a file specified by name.

**Parameters:**
- `filename`: Path to the model file.

**Returns:**
- Pointer to the loaded `RNNModel` on success.
- NULL on failure.

**Usage:**
The most straightforward way to load a custom model.

Sources: [include/rnnoise.h:118]()

### rnnoise_model_free

```c
void rnnoise_model_free(RNNModel *model);
```

Frees a custom model loaded with the model loading functions.

**Parameters:**
- `model`: Pointer to the model to free.

**Usage:**
Must be called for any custom model to avoid memory leaks. Ensure all `DenoiseState` instances using the model are freed first.

Sources: [include/rnnoise.h:125]()

## Audio Processing Pipeline

The following diagram illustrates how audio data flows through the RNNoise processing pipeline when calling `rnnoise_process_frame()`:

### Processing Pipeline

```mermaid
flowchart LR
    A["Input Buffer\n(noisy audio)"] --> B["rnnoise_process_frame()"]
    B --> C["Frame Analysis\nFFT/Features"]
    C --> D["RNN Model Processing"]
    D --> E["Gain Computation"]
    E --> F["Frame Synthesis"]
    F --> G["Output Buffer\n(denoised audio)"]
    D --> H["VAD Probability"]
    H --> I["Return Value"]
```

Sources: [include/rnnoise.h:94]()

## Memory Allocation Notes

The RNNoise library uses internal memory allocation functions that can be overridden if needed. By default, these functions use standard `malloc()` and `free()` from the C standard library:

```c
static RNN_INLINE void *rnnoise_alloc(size_t size)
{
   return malloc(size);
}

static RNN_INLINE void rnnoise_free(void *ptr)
{
   free(ptr);
}
```

If your application has special memory allocation requirements, you can override these functions by defining `OVERRIDE_RNNOISE_ALLOC` and `OVERRIDE_RNNOISE_FREE` before including the RNNoise headers.

Sources: [src/common.h:13-28]()

## Usage Example

Here's a complete example demonstrating how to use the RNNoise API to process an audio file:

```c
#include <stdio.h>
#include "rnnoise.h"

#define FRAME_SIZE 480

int main(int argc, char **argv) {
    int i;
    int first = 1;
    float x[FRAME_SIZE];
    FILE *f1, *fout;
    DenoiseState *st;
    
    // Create a denoiser instance with the default model
    st = rnnoise_create(NULL);
    
    // Alternative: Load a custom model
    // RNNModel *model = rnnoise_model_from_filename("weights.bin");
    // st = rnnoise_create(model);
    
    if (argc != 3) {
        fprintf(stderr, "usage: %s <noisy speech> <output denoised>\n", argv[0]);
        return 1;
    }
    
    f1 = fopen(argv[1], "rb");
    fout = fopen(argv[2], "wb");
    
    // Process the audio file frame by frame
    while (1) {
        short tmp[FRAME_SIZE];
        fread(tmp, sizeof(short), FRAME_SIZE, f1);
        if (feof(f1)) break;
        
        // Convert from short to float
        for (i = 0; i < FRAME_SIZE; i++) x[i] = tmp[i];
        
        // Process the frame
        rnnoise_process_frame(st, x, x);
        
        // Convert back to short
        for (i = 0; i < FRAME_SIZE; i++) tmp[i] = x[i];
        
        // Skip the first frame (contains initialization artifacts)
        if (!first) fwrite(tmp, sizeof(short), FRAME_SIZE, fout);
        first = 0;
    }
    
    // Clean up
    rnnoise_destroy(st);
    fclose(f1);
    fclose(fout);
    
    // If a custom model was used:
    // rnnoise_model_free(model);
    
    return 0;
}
```

Sources: [examples/rnnoise_demo.c:33-68]()

## Implementation Details and Thread Safety

- The RNNoise API is not explicitly thread-safe. Each `DenoiseState` should be used by only one thread at a time.
- Multiple instances of `DenoiseState` can be used concurrently in different threads.
- The audio frame size is fixed at 480 samples, which corresponds to 10ms of audio at 48kHz.
- The library uses a combination of FFT-based processing and neural networks to achieve noise suppression.
- The default model is embedded in the library and does not require loading external files.

## Memory Management Best Practices

- Always call `rnnoise_destroy()` for any `DenoiseState` created with `rnnoise_create()`.
- Always call `rnnoise_model_free()` for any custom model after all `DenoiseState` instances using it have been destroyed.
- When using `rnnoise_model_from_buffer()`, the buffer must remain valid until the model is freed.
- When using `rnnoise_model_from_file()`, the file must not be closed until the model is freed.

## Platform-Specific Considerations

The API includes support for platform-specific export declarations through the `RNNOISE_EXPORT` macro. This ensures proper symbol exporting on different platforms:

- On Windows with DLL_EXPORT defined: `__declspec(dllexport)`
- On GCC/compatible compilers: `__attribute__ ((visibility ("default")))`
- Default: empty macro (no special declaration)

Sources: [include/rnnoise.h:37-49]()

---

