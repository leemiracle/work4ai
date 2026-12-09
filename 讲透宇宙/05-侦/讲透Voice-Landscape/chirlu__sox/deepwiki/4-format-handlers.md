<!-- source: DeepWiki mcp.deepwiki.com · repo chirlu/sox · page 4 Format Handlers · fetched 2026-12-09 -->

# Format Handlers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/8svx.c](src/8svx.c)
- [src/aiff.c](src/aiff.c)
- [src/au.c](src/au.c)
- [src/cdr.c](src/cdr.c)
- [src/hcom.c](src/hcom.c)
- [src/maud.c](src/maud.c)
- [src/raw.c](src/raw.c)
- [src/sf.c](src/sf.c)
- [src/smp.c](src/smp.c)
- [src/sndfile.c](src/sndfile.c)
- [src/voc.c](src/voc.c)
- [src/wav.c](src/wav.c)
- [src/wve.c](src/wve.c)

</details>



Format Handlers in SoX are components responsible for reading from and writing to audio files in different formats. They provide a consistent interface for accessing and manipulating audio data, regardless of the underlying file format. This page explains how format handlers are designed, implemented, and registered within the SoX system.

For information about the effects system that processes audio, see [Effects System](#5).

## Format Handler Architecture

Format handlers in SoX follow a plugin architecture that allows the core library to handle many different audio formats through a uniform interface. Each format handler implements a set of standard functions for reading and writing audio data in a specific format (such as WAV, AIFF, FLAC, etc.) and registers itself with the system.

```mermaid
flowchart TD
    LibSoX["libSoX Core"]
    
    subgraph Handlers["Format Handlers"]
        WAV["WAV Handler"]
        AIFF["AIFF Handler"]
        AU["AU Handler"]
        FLAC["FLAC Handler"]
        LibSndFile["LibSndFile Handler"]
        Raw["Raw Handler"]
        Other["Other Handlers..."]
    end
    
    Files["Audio Files"]
    
    LibSoX --> Handlers
    Handlers --> Files
```

Sources: [src/wav.c](). [src/aiff.c](). [src/au.c](). [src/sndfile.c](). [src/raw.c]().

## Format Handler Interface

Each format handler implements a common interface defined by the `sox_format_handler_t` structure. This structure contains function pointers for operations like reading, writing, and seeking within audio files, along with metadata about the format itself.

```mermaid
classDiagram
    class sox_format_handler_t {
        +char* name
        +char** names
        +unsigned flags
        +startread()
        +read()
        +stopread()
        +startwrite()
        +write()
        +stopwrite()
        +seek()
        +encodings
        +rates
        +priv_size
    }
    
    sox_format_handler_t <|-- WAVHandler
    sox_format_handler_t <|-- AIFFHandler
    sox_format_handler_t <|-- AUHandler
    sox_format_handler_t <|-- FlacHandler
    sox_format_handler_t <|-- RawHandler
```

Sources: [src/wav.c:543-607](). [src/aiff.c:39-154](). [src/raw.c:22-67]().

### Key Interface Functions

1. **startread**: Initializes reading from a file, parses the header, and sets up format-specific state
2. **read**: Reads audio samples from the file, converting to SoX's internal format
3. **stopread**: Performs cleanup after reading is complete
4. **startwrite**: Initializes writing to a file, often writing an initial header
5. **write**: Writes audio samples to the file, converting from SoX's internal format
6. **stopwrite**: Finalizes the file (e.g., updating headers) and performs cleanup
7. **seek**: Moves to a specific position in the file (if supported)

## Format Handler Registration

Format handlers are registered with SoX using the `LSX_FORMAT_HANDLER` macro, which defines a factory function that returns a handler structure. Each format handler specifies:

- The format name and file extensions
- Supported encodings and sample rates
- Function pointers for reading/writing operations
- Size of the private data structure

```mermaid
flowchart LR
    Macro["LSX_FORMAT_HANDLER Macro"]
    Handler["sox_format_handler_t Structure"]
    Registry["Format Handler Registry"]
    
    Macro --> Handler
    Handler --> Registry
    Registry --> LibSoX["libSoX Core"]
```

Here's an example of format handler registration from the WAV handler:

```
LSX_FORMAT_HANDLER(wav)
{
  static char const * const names[] = {"wav", "wave", NULL};
  static unsigned const write_encodings[] = {
    SOX_ENCODING_SIGN2, 32, 24, 16, 8, 0,
    SOX_ENCODING_UNSIGNED, 8, 0,
    SOX_ENCODING_ULAW, 8, 0,
    SOX_ENCODING_ALAW, 8, 0,
    SOX_ENCODING_MS_ADPCM, 4, 0,
    SOX_ENCODING_IMA_ADPCM, 4, 0,
    SOX_ENCODING_GSM, 0,
    SOX_ENCODING_FLOAT, 32, 64, 0,
    0};
  static sox_format_handler_t const handler = {SOX_LIB_VERSION_CODE,
    "Microsoft WAVE format",
    names, SOX_FILE_LIT_END|SOX_FILE_REWIND,
    startread, read_samples, stopread,
    wavstartwrite, write_samples, stopwrite,
    sox_wavseek, write_encodings, NULL, sizeof(priv_t)
  };
  return &handler;
}
```

Sources: [src/wav.c:1144-1164](). [src/aiff.c:648-802](). [src/au.c:220-237]().

## Format Handler Lifecycle

When a file is opened in SoX, the system attempts to find a format handler that can read or write the format. The lifecycle of a format handler operation is as follows:

```mermaid
sequenceDiagram
    participant Client
    participant SoX as SoX Core
    participant Handler as Format Handler
    
    Client->>SoX: Open file
    SoX->>SoX: Identify format
    SoX->>Handler: Initialize handler
    SoX->>Handler: Call startread()
    
    loop Reading
        Client->>SoX: Read samples
        SoX->>Handler: Call read()
        Handler-->>SoX: Return samples
        SoX-->>Client: Return samples
    end
    
    Client->>SoX: Close file
    SoX->>Handler: Call stopread()
    SoX->>SoX: Free resources
    SoX-->>Client: Complete
```

Sources: [src/wav.c:779-976](). [src/aiff.c:39-439](). [src/raw.c:171-196]().

## Format-Specific Data

Each format handler uses a private data structure (`priv_t`) to maintain state during reading or writing operations. This structure is format-specific and may include:

- Format-specific parameters (e.g., block alignment, samples per block)
- Buffering for samples or encoded data
- Encoding/decoding state
- Tracking information for chunks, samples read/written, etc.

Here's an example of a private data structure from the WAV format handler:

```
typedef struct {
    uint64_t  numSamples;    
    size_t    dataLength;    
    unsigned short formatTag;      
    unsigned short samplesPerBlock;
    unsigned short blockAlign;
    uint16_t bitsPerSample;     
    size_t dataStart;           
    int ignoreSize;             
    /* ADPCM specific fields */
    unsigned short nCoefs;          
    short         *lsx_ms_adpcm_i_coefs;
    void          *ms_adpcm_data;   
    unsigned char *packet;         
    short         *samples;        
    short         *samplePtr;      
    short         *sampleTop;      
    unsigned short blockSamplesRemaining;
    int            state[16];      
    /* GSM specific fields */
    gsm            gsmhandle;
    gsm_signal     *gsmsample;
    int            gsmindex;
    size_t      gsmbytecount;    
} priv_t;
```

Sources: [src/wav.c:85-118](). [src/aiff.c:41-67](). [src/hcom.c:46-74]().

## Format Detection and I/O Operations

Format handlers typically detect their format by checking for magic numbers or characteristic patterns in the file header. They then handle format-specific I/O operations, including:

1. **Parsing format headers**: Reading metadata like sample rate, channels, etc.
2. **Sample conversion**: Converting between the file's native format and SoX's internal format
3. **Chunk management**: For chunk-based formats like WAV and AIFF
4. **Compression/decompression**: For compressed formats
5. **Handling metadata**: Comments, loop points, markers, etc.

### Format Recognition Example

```mermaid
flowchart TD
    Start["Start Format Detection"]
    ReadHeader["Read File Header"]
    CheckWAV["Check WAV Magic"]
    CheckAIFF["Check AIFF Magic"]
    CheckAU["Check AU Magic"] 
    DefaultRaw["Assume Raw Format"]
    
    Start --> ReadHeader
    ReadHeader --> CheckWAV
    CheckWAV -- "Yes" --> UseWAV["Use WAV Handler"]
    CheckWAV -- "No" --> CheckAIFF
    CheckAIFF -- "Yes" --> UseAIFF["Use AIFF Handler"] 
    CheckAIFF -- "No" --> CheckAU
    CheckAU -- "Yes" --> UseAU["Use AU Handler"]
    CheckAU -- "No" --> DefaultRaw
```

Sources: [src/wav.c:779-829](). [src/aiff.c:39-83](). [src/au.c:70-86]().

## Common Helper Functions

SoX provides several helper functions that are used across multiple format handlers for common operations:

1. **Raw I/O functions**: `lsx_rawread()` and `lsx_rawwrite()` handle basic sample reading and writing
2. **Buffer operations**: Functions for reading/writing bytes, words, etc.
3. **Sample conversion**: Functions for converting between different sample formats
4. **Error handling**: Functions for reporting errors and warnings

These helper functions simplify the implementation of format handlers and ensure consistent behavior across different formats.

Sources: [src/raw.c:22-196](). [src/sndfile.c:101-132]().

## Supported Formats

SoX supports a wide range of audio formats through its format handlers. Each format handler typically handles one or more related formats. The main format handlers include:

| Format Handler | File Extensions | Description |
|----------------|----------------|-------------|
| WAV | .wav, .wave | Microsoft WAVE format |
| AIFF | .aif, .aiff | Audio Interchange File Format |
| AU | .au, .snd | Sun/NeXT audio |
| FLAC | .flac | Free Lossless Audio Codec |
| MP3 | .mp3 | MPEG Layer 3 audio |
| OGG | .ogg | Ogg Vorbis audio |
| RAW | .raw | Raw audio data |
| SNDFILE | various | LibSndFile wrapper for various formats |
| VOC | .voc | Creative Voice file |
| WVE | .wve | Psion 3 audio format |
| 8SVX | .8svx | Amiga 8-bit sound |
| HCOM | .hcom | Macintosh HCOM format |

Sources: [src/wav.c:543-607](). [src/aiff.c:648-802](). [src/sndfile.c:489-532]().

## Format Handler Extensions

The format handler system in SoX is designed to be extensible. New format handlers can be added by:

1. Creating an implementation that follows the format handler interface
2. Registering the handler using the `LSX_FORMAT_HANDLER` macro
3. Adding the format to the build system

The libsndfile wrapper (`sndfile.c`) provides an example of how to integrate external libraries to add support for additional formats without having to implement all the parsing and processing from scratch.

Sources: [src/sndfile.c:489-532]().

---

