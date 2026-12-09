<!-- source: DeepWiki mcp.deepwiki.com · repo chirlu/sox · page 3 Core Library (libSoX) · fetched 2026-12-09 -->

# Core Library (libSoX)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/effects.c](src/effects.c)
- [src/effects_i.c](src/effects_i.c)
- [src/formats.c](src/formats.c)
- [src/libsox.c](src/libsox.c)
- [src/libsox_i.c](src/libsox_i.c)
- [src/rate.c](src/rate.c)
- [src/sox.h](src/sox.h)
- [src/sox_i.h](src/sox_i.h)
- [src/spectrogram.c](src/spectrogram.c)
- [src/util.c](src/util.c)
- [src/util.h](src/util.h)

</details>



The Core Library (libSoX) is the foundational component of the SoX (Sound eXchange) audio processing system. It provides a comprehensive API for audio manipulation, format conversion, and effects processing. This document covers the architecture, key components, and functionality of libSoX that powers the SoX command-line tool. For information about using the command-line interface, see [Command Line Interface](#2).

## Overview

libSoX serves as the engine behind SoX's audio processing capabilities, providing a unified API for handling various audio formats and applying transformations. It abstracts the complexities of audio file formats, sample encodings, and processing algorithms, offering a consistent interface for audio manipulation.

The library uses a plugin architecture for both format handlers and effects, allowing for easy extension and customization. It maintains a consistent internal representation of audio data using `sox_sample_t` (32-bit signed integer) samples regardless of the source or destination format.

```mermaid
graph TD
    CLI["SoX CLI"] --> LibSoX["libSoX Core Library"]
    Apps["External Applications"] --> LibSoX
    
    LibSoX --> FormatSubsystem["Format Subsystem"]
    LibSoX --> EffectsSubsystem["Effects Subsystem"]
    
    FormatSubsystem --> FormatHandlers["Format Handlers"]
    FormatHandlers --> AudioFiles["Audio Files"]
    
    EffectsSubsystem --> EffectHandlers["Effect Handlers"]
    EffectHandlers --> AudioProcessing["Audio Processing"]
    
    classDef component fill:#f9f9f9,stroke:#333,stroke-width:1px
    class CLI,Apps,LibSoX,FormatSubsystem,EffectsSubsystem,FormatHandlers,EffectHandlers,AudioFiles,AudioProcessing component
```

Sources: [src/sox.h:1-137](), [src/libsox.c:1-34]()

## Core Architecture

libSoX is organized around several key subsystems that work together to provide audio processing capabilities:

```mermaid
classDiagram
    class sox_format_t {
        +FILE* fp
        +sox_signalinfo_t signal
        +sox_encodinginfo_t encoding
        +void* priv
        +read()
        +write()
        +seek()
        +close()
    }
    
    class sox_effect_t {
        +sox_effect_handler_t handler
        +sox_signalinfo_t in_signal
        +sox_signalinfo_t out_signal
        +void* priv
        +int flows
    }
    
    class sox_effects_chain_t {
        +sox_effect_t** effects
        +size_t length
        +sox_encodinginfo_t* in_enc
        +sox_encodinginfo_t* out_enc
    }
    
    class sox_globals_t {
        +unsigned verbosity
        +sox_output_message_handler output_message
        +size_t bufsiz
    }
    
    sox_effects_chain_t o-- sox_effect_t : contains
    sox_effect_t *-- sox_effect_handler_t : uses
    
    sox_format_t --> sox_format_handler_t : uses
```

Sources: [src/sox_i.h:19-94](), [src/effects.c:58-75](), [src/formats.c:304-346]()

### Key Components:

1. **Format Subsystem**: Handles reading and writing of different audio file formats
2. **Effects Subsystem**: Processes audio data through a chain of effects
3. **I/O Subsystem**: Provides mechanisms for input/output operations
4. **Global State**: Maintains global configuration and state information

## Core Data Types

libSoX defines several key data types to represent audio data and processing:

### Sample Types

```
sox_sample_t      - Native SoX audio sample type (signed 32-bit integer)
sox_rate_t        - Sample rate (stored as double)
sox_uint64_t      - Used for sample counts and lengths
```

Sources: [src/sox.h:385-463]()

### Audio Signal Information

```
sox_signalinfo_t  - Contains information about audio signal characteristics
sox_encodinginfo_t - Contains information about audio encoding
sox_comments_t    - Contains file metadata
```

The `sox_signalinfo_t` structure represents the essential characteristics of an audio signal:

| Field | Type | Description |
|-------|------|-------------|
| rate | sox_rate_t | Sample rate in Hz |
| channels | unsigned | Number of channels |
| precision | unsigned | Precision in bits |
| length | uint64_t | Length in samples * channels |
| mult | double * | Effects headroom multiplier |

Sources: [src/sox.h:385-463](), [src/formats.c:208-214]()

### Format Structures

```
sox_format_t         - Represents an open audio file
sox_format_handler_t - Interface for format handlers
```

The `sox_format_t` structure encapsulates an audio file with its associated properties and methods:

| Field | Description |
|-------|-------------|
| fp | File pointer |
| signal | Audio signal information |
| encoding | Audio encoding information |
| filetype | File format type |
| filename | File name |
| seekable | Whether the file is seekable |
| handler | Format handler for this file |

Sources: [src/sox.h:1-150](), [src/formats.c:304-346]()

### Effect Structures

```
sox_effect_t         - Represents an audio effect instance
sox_effect_handler_t - Interface for effect handlers
sox_effects_chain_t  - Chain of effects for processing
```

Sources: [src/effects.c:58-75](), [src/effects.c:91-107]()

## Processing Pipeline

The audio processing pipeline in libSoX follows a clear flow from input to output:

```mermaid
flowchart LR
    subgraph "File I/O"
        Input["sox_open_read()"] --> InFormat["Format Handler\n(read)"]
        OutFormat["Format Handler\n(write)"] --> Output["sox_close()"]
    end
    
    subgraph "Processing"
        EffectsChain["sox_create_effects_chain()"] --> AddEffects["sox_add_effect()"]
        AddEffects --> FlowEffects["sox_flow_effects()"]
    end
    
    InFormat --> EffectsChain
    FlowEffects --> OutFormat
    
    style Input fill:#f9f9f9,stroke:#333
    style Output fill:#f9f9f9,stroke:#333
    style InFormat fill:#f9f9f9,stroke:#333
    style OutFormat fill:#f9f9f9,stroke:#333
    style EffectsChain fill:#f9f9f9,stroke:#333
    style AddEffects fill:#f9f9f9,stroke:#333
    style FlowEffects fill:#f9f9f9,stroke:#333
```

Sources: [src/formats.c:634-641](), [src/effects.c:402-485]()

### Input/Output Process

1. **Opening Input Files**:
   - `sox_open_read()` opens an audio file for reading
   - Format detection occurs automatically or based on specified format type
   - The appropriate format handler is called via `startread()`
   - Audio is decoded into the standard `sox_sample_t` format

2. **Effects Processing**:
   - `sox_create_effects_chain()` creates an effect chain for processing
   - `sox_add_effect()` adds effects to the chain
   - `sox_flow_effects()` processes the audio through the chain
   - Effects are applied sequentially in the order they were added

3. **Output Generation**:
   - `sox_open_write()` opens an output file for writing
   - The processed audio data is encoded to the output format
   - `sox_close()` completes the process and closes the files

Sources: [src/formats.c:486-632](), [src/formats.c:687-924](), [src/effects.c:402-485]()

## Format Handling System

The format handling system provides a consistent API for reading and writing different audio file formats:

```mermaid
classDiagram
    class sox_format_handler_t {
        +const char** names
        +unsigned int flags
        +int (*startread)()
        +size_t (*read)()
        +int (*stopread)()
        +int (*startwrite)()
        +size_t (*write)()
        +int (*stopwrite)()
        +int (*seek)()
    }
    
    class sox_format_t {
        +FILE* fp
        +sox_signalinfo_t signal
        +sox_encodinginfo_t encoding
        +sox_format_handler_t handler
    }
    
    sox_format_handler_t <|-- WAVHandler
    sox_format_handler_t <|-- AIFFHandler
    sox_format_handler_t <|-- FLACHandler
    sox_format_handler_t <|-- MP3Handler
    sox_format_handler_t <|-- OggVorbisHandler
    
    sox_format_t --> sox_format_handler_t : uses
```

Sources: [src/formats.c:48-121](), [src/formats.c:486-632]()

Format handlers implement the `sox_format_handler_t` interface, which defines methods for:
- Starting read/write operations
- Reading/writing samples
- Seeking within the file
- Stopping read/write operations

The `LSX_FORMAT_HANDLER` macro is used to register format handlers with libSoX.

## Effects System

The effects system provides a framework for applying transformations to audio data:

```mermaid
classDiagram
    class sox_effect_handler_t {
        +const char* name
        +const char* usage
        +unsigned int flags
        +int (*getopts)()
        +int (*start)()
        +int (*flow)()
        +int (*drain)()
        +int (*stop)()
        +int (*kill)()
    }
    
    class sox_effect_t {
        +sox_effect_handler_t handler
        +sox_signalinfo_t in_signal
        +sox_signalinfo_t out_signal
        +void* priv
    }
    
    class sox_effects_chain_t {
        +sox_effect_t** effects
        +size_t length
        +size_t table_size
    }
    
    sox_effects_chain_t *-- sox_effect_t : contains
    sox_effect_t *-- sox_effect_handler_t : uses
    
    sox_effect_handler_t <|-- VolumeEffect
    sox_effect_handler_t <|-- ReverbEffect
    sox_effect_handler_t <|-- EqualizerEffect
```

Sources: [src/effects.c:29-75](), [src/effects.c:89-107]()

Each effect implements the `sox_effect_handler_t` interface, which defines lifecycle methods:
- `getopts`: Parse and validate effect parameters
- `start`: Initialize effect state
- `flow`: Process audio data (main processing function)
- `drain`: Flush any remaining audio data
- `stop`: Clean up effect resources
- `kill`: Free all resources

Effects are chained together in an effects chain, with data flowing through each effect in sequence.

## Sample Conversion System

libSoX includes a robust system for converting between different sample formats:

```mermaid
flowchart TD
    subgraph "External Formats"
        Raw["Raw Audio Data\nVarious Formats"]
    end
    
    subgraph "Internal Format"
        Native["sox_sample_t\n32-bit signed integer"]
    end
    
    subgraph "Conversion Macros"
        ToNative["SOX_*_TO_SAMPLE()"]
        FromNative["SOX_SAMPLE_TO_*()"]
    end
    
    Raw --> ToNative
    ToNative --> Native
    Native --> FromNative
    FromNative --> Raw
```

Sources: [src/sox.h:699-964]()

libSoX provides macros for converting between its native `sox_sample_t` format and various external formats:

| Direction | Macros | Description |
|-----------|--------|-------------|
| To native | `SOX_*_TO_SAMPLE()` | Convert external format to native sox_sample_t |
| From native | `SOX_SAMPLE_TO_*()` | Convert native sox_sample_t to external format |

These macros handle various formats including:
- 8/16/24/32-bit signed/unsigned PCM
- 32/64-bit float
- Text float

## Initialization and Cleanup

libSoX requires proper initialization and cleanup to function correctly:

```c
// Initialize libSoX
int result = sox_init();
if (result != SOX_SUCCESS) {
    // Handle initialization error
}

// Use libSoX...

// Clean up libSoX
result = sox_quit();
if (result != SOX_SUCCESS) {
    // Handle cleanup error
}
```

The initialization process sets up the effects system and other internal components. The cleanup process ensures that all resources are properly released.

Sources: [src/libsox.c:215-224]()

## Error Handling

libSoX uses a combination of error codes and string messages for error handling:

```c
// Function returns SOX_SUCCESS or error code
int result = sox_function();
if (result != SOX_SUCCESS) {
    // Get error message
    const char* error_message = sox_strerror(result);
    // Handle error
}
```

Error codes include:
- `SOX_SUCCESS`: Operation succeeded
- `SOX_EOF`: End of file or other error
- `SOX_EHDR`: Invalid audio header
- `SOX_EFMT`: Unsupported data format
- `SOX_ENOMEM`: Can't allocate memory
- `SOX_EPERM`: Operation not permitted
- `SOX_ENOTSUP`: Operation not supported
- `SOX_EINVAL`: Invalid argument

Sources: [src/sox.h:494-503](), [src/libsox.c:155-171]()

## Global Configuration

libSoX maintains global configuration through the `sox_globals_t` structure:

```c
sox_globals_t* globals = sox_get_globals();

// Configure libSoX
globals->verbosity = 3;       // Set verbosity level
globals->bufsiz = 16384;      // Set buffer size
globals->use_magic = sox_true; // Enable libmagic for format detection
```

Important global settings include:
- `verbosity`: Controls the amount of diagnostic output
- `bufsiz`: Buffer size for audio processing
- `use_magic`: Whether to use libmagic for file type detection
- `use_threads`: Whether to use multiple threads for processing

Sources: [src/libsox.c:124-143]()

---

