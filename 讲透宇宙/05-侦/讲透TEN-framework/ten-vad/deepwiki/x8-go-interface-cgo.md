<!-- source: DeepWiki mcp.deepwiki.com · repo TEN-framework/ten-vad · extra page Go Interface (CGo) · fetched 2026-11-25 -->

# Go Interface (CGo)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/go-tenvad/go.mod](examples/go-tenvad/go.mod)
- [examples/go-tenvad/go.sum](examples/go-tenvad/go.sum)
- [examples/go-tenvad/main.go](examples/go-tenvad/main.go)
- [examples/go-tenvad/vad.go](examples/go-tenvad/vad.go)

</details>



## Purpose and Scope

This document describes the CGo-based Go wrapper for TEN VAD, which provides idiomatic Go access to the native C library. The Go interface enables cross-platform VAD functionality on Linux, macOS, and Windows through platform-specific CGo directives and library loading mechanisms.

For C API details, see [2.2](#2.2). For usage examples, see [5.3](#5.3). For installation instructions, see [3.1.3](#3.1.3).

## CGo Binding Architecture

The Go interface consists of a single wrapper file that uses CGo to bridge Go code with the native C library. The architecture employs platform-specific compiler and linker flags to locate and link against the appropriate platform library.

**Architecture Overview**

```mermaid
graph TB
    subgraph "Go Application Layer"
        App["User Application<br/>main.go"]
        VadAPI["Go Wrapper API<br/>vad.go"]
    end
    
    subgraph "CGo Boundary"
        CgoDirectives["CGo Directives<br/>#cgo CFLAGS, LDFLAGS"]
        ImportC["import C"]
    end
    
    subgraph "C Library Layer"
        TenVadH["ten_vad.h<br/>C API declarations"]
        Platform["Platform-specific library<br/>libten_vad.so / .dll / .framework"]
    end
    
    App --> VadAPI
    VadAPI --> ImportC
    ImportC --> CgoDirectives
    CgoDirectives --> TenVadH
    CgoDirectives --> Platform
    TenVadH -.-> Platform
```

Sources: [examples/go-tenvad/vad.go:1-35]()

## Platform-Specific CGo Configuration

The Go wrapper uses conditional CGo directives to configure compilation and linking for different platforms. Each platform requires specific include paths, library paths, and linking flags.

**CGo Directive Configuration by Platform**

| Platform | CGo CFLAGS | CGo LDFLAGS | Library Location |
|----------|------------|-------------|------------------|
| **macOS (Darwin)** | `-I${SRCDIR}/../../lib/macOS/ten_vad.framework/Versions/A/Headers` | `-F${SRCDIR}/../../lib/macOS -framework ten_vad -Wl,-rpath,${SRCDIR}/../../lib/macOS` | `lib/macOS/ten_vad.framework` |
| **Linux AMD64** | `-I${SRCDIR}/../../include` | `-L${SRCDIR}/../../lib/Linux/x64 -lten_vad -Wl,-rpath,'$ORIGIN'/../../lib/Linux/x64` | `lib/Linux/x64/libten_vad.so` |
| **Windows AMD64** | `-I${SRCDIR}/../../include` | `-L${SRCDIR}/../../lib/Windows/x64 -lten_vad` | `lib/Windows/x64/ten_vad.lib` + `ten_vad.dll` |

**CGo Directives Implementation**

```mermaid
graph LR
    subgraph "CGo Build Tags"
        Darwin["darwin<br/>Universal Framework"]
        LinuxAMD64["linux,amd64<br/>Shared Library"]
        WindowsAMD64["windows,amd64<br/>Import Library"]
    end
    
    subgraph "Include Paths"
        Framework["ten_vad.framework/.../Headers"]
        Include["include/ten_vad.h"]
    end
    
    subgraph "Library Paths"
        DarwinLib["lib/macOS"]
        LinuxLib["lib/Linux/x64"]
        WindowsLib["lib/Windows/x64"]
    end
    
    Darwin --> Framework
    Darwin --> DarwinLib
    LinuxAMD64 --> Include
    LinuxAMD64 --> LinuxLib
    WindowsAMD64 --> Include
    WindowsAMD64 --> WindowsLib
```

Sources: [examples/go-tenvad/vad.go:9-28]()

### Platform-Specific Notes

**macOS**: Uses a universal framework that supports both AMD64 and ARM64 architectures. The `-rpath` flag ensures the framework can be located at runtime relative to the executable.

**Linux**: Uses a standard shared library (`.so`) with `$ORIGIN`-based rpath to enable runtime library discovery relative to the executable location.

**Windows**: Requires both the import library (`.lib`) for linking and the DLL for runtime. The DLL must be in the system PATH or alongside the executable.

Sources: [examples/go-tenvad/vad.go:12-22]()

## Go Wrapper API Structure

The Go wrapper provides an idiomatic Go interface with automatic memory management, error handling, and type-safe access to the C VAD functionality.

**Core Types and Functions**

```mermaid
graph TB
    subgraph "Public API"
        Vad["type Vad struct<br/>instance: ten_vad_handle_t<br/>hopSize: int"]
        NewVad["func NewVad(hopSize, threshold)<br/>→ (*Vad, error)"]
        Process["func (v *Vad) Process([]int16)<br/>→ (float32, bool, error)"]
        Close["func (v *Vad) Close()<br/>→ error"]
        FrameSize["func (v *Vad) FrameSize()<br/>→ int"]
    end
    
    subgraph "Supporting Types"
        VadError["type VadError struct<br/>Code: int<br/>Message: string"]
        VadMode["type VadMode int<br/>Constants 0-3"]
    end
    
    subgraph "C Library Calls"
        CCreate["C.ten_vad_create"]
        CProcess["C.ten_vad_process"]
        CDestroy["C.ten_vad_destroy"]
    end
    
    NewVad --> CCreate
    Process --> CProcess
    Close --> CDestroy
    NewVad --> Vad
    Process -.->|"uses"| Vad
    Close -.->|"uses"| Vad
    FrameSize -.->|"uses"| Vad
    
    NewVad -.->|"returns"| VadError
    Process -.->|"returns"| VadError
    Close -.->|"returns"| VadError
```

Sources: [examples/go-tenvad/vad.go:100-186]()

### Vad Structure

The `Vad` type wraps the C library handle and maintains the frame size (hop size) for validation during processing:

- `instance`: C handle of type `C.ten_vad_handle_t`
- `hopSize`: Number of samples per processing frame

Sources: [examples/go-tenvad/vad.go:100-104]()

### VadMode Constants

The wrapper defines VAD mode constants for potential future use:

- `VadModeNormal` (0): Normal sensitivity
- `VadModeLowBitrate` (1): Optimized for low bitrate
- `VadModeAggressive` (2): Aggressive speech detection
- `VadModeVeryAggressive` (3): Most aggressive detection

Note: The current API uses a threshold parameter instead of mode constants.

Sources: [examples/go-tenvad/vad.go:37-49]()

## Type Mapping Between Go and C

The Go wrapper performs bidirectional type conversion between Go and C types, ensuring type safety and proper memory handling.

**Go-to-C Type Conversions**

```mermaid
graph LR
    subgraph "Go Types"
        GoInt["int (hopSize)"]
        GoFloat32["float32 (threshold)"]
        GoSliceInt16["[]int16 (audio)"]
        GoPointer["*Vad (instance)"]
    end
    
    subgraph "C Types"
        CSizeT["C.size_t"]
        CFloat["C.float"]
        CShortPtr["*C.short"]
        CHandle["C.ten_vad_handle_t"]
    end
    
    subgraph "C Return Types"
        CInt["C.int (result code)"]
        CFloatOut["C.float (probability)"]
        CIntOut["C.int (flag)"]
    end
    
    GoInt -->|"C.size_t(hopSize)"| CSizeT
    GoFloat32 -->|"C.float(threshold)"| CFloat
    GoSliceInt16 -->|"unsafe.Pointer"| CShortPtr
    GoPointer -->|"instance field"| CHandle
    
    CInt -.->|"mapErrorCodeToError"| GoInt
    CFloatOut -.->|"float32()"| GoFloat32
    CIntOut -.->|"== 1"| GoInt
```

Sources: [examples/go-tenvad/vad.go:109-180]()

### Type Conversion in NewVad

The `NewVad` function performs the following conversions:

```
Go Input          C Parameter
int hopSize    →  C.size_t
float32        →  C.float
*ten_vad_handle_t ← C.ten_vad_handle_t (output)
```

Sources: [examples/go-tenvad/vad.go:109-126]()

### Type Conversion in Process

The `Process` method handles audio data and output conversions:

```
Go Input            C Parameter
[]int16         →   *C.short (via unsafe.Pointer)
int (len)       →   C.size_t

C Output            Go Return
C.float         →   float32 (probability)
C.int           →   bool (isSpeech)
C.int           →   error (result code)
```

Sources: [examples/go-tenvad/vad.go:159-179]()

## Memory Management and Resource Lifecycle

The Go wrapper employs Go's runtime finalizers for automatic cleanup while also providing explicit resource management through the `Close` method.

**Memory Management Strategy**

```mermaid
graph TB
    subgraph "Initialization"
        NewVad["NewVad()<br/>Allocate C resources"]
        SetFinalizer["runtime.SetFinalizer<br/>Register cleanup"]
    end
    
    subgraph "Active Usage"
        UserCode["User code<br/>calls Process()"]
        ValidateInstance["Check instance != nil"]
    end
    
    subgraph "Resource Cleanup"
        ExplicitClose["Explicit Close()<br/>User-initiated"]
        Finalizer["Finalizer callback<br/>GC-triggered"]
        CDestroy["C.ten_vad_destroy<br/>Free C resources"]
        SetNil["Set instance = nil"]
        RemoveFinalizer["Remove finalizer"]
    end
    
    NewVad --> SetFinalizer
    SetFinalizer --> UserCode
    UserCode --> ValidateInstance
    ValidateInstance --> UserCode
    
    UserCode --> ExplicitClose
    UserCode -.->|"if not closed"| Finalizer
    
    ExplicitClose --> CDestroy
    Finalizer --> CDestroy
    CDestroy --> SetNil
    ExplicitClose --> RemoveFinalizer
```

Sources: [examples/go-tenvad/vad.go:127-153]()

### Finalizer Registration

During initialization, `NewVad` registers a finalizer that automatically destroys the C instance when the Go object is garbage collected:

```
runtime.SetFinalizer(v, func(vad *Vad) {
    if vad.instance != nil {
        C.ten_vad_destroy(&vad.instance)
        vad.instance = nil
    }
})
```

This ensures no C resource leaks even if the user forgets to call `Close`.

Sources: [examples/go-tenvad/vad.go:133-138]()

### Explicit Resource Management

The `Close` method provides deterministic resource cleanup:

1. Validates that the instance is not already closed
2. Calls `C.ten_vad_destroy` to free C resources
3. Sets `instance` to `nil` to prevent double-free
4. Removes the finalizer to avoid redundant cleanup

Sources: [examples/go-tenvad/vad.go:145-153]()

## Error Handling System

The Go wrapper provides comprehensive error handling with predefined error types and automatic error code mapping from the C library.

**Error Type Hierarchy**

```mermaid
graph TB
    subgraph "Go Error Interface"
        ErrorInterface["error interface"]
    end
    
    subgraph "VadError Type"
        VadError["type VadError<br/>Code: int<br/>Message: string<br/>Error() string"]
    end
    
    subgraph "Predefined Errors"
        InitFailed["ErrVadInitFailed<br/>Code: -1"]
        InvalidSR["ErrVadInvalidSampleRate<br/>Code: -2"]
        InvalidFL["ErrVadInvalidFrameLength<br/>Code: -3"]
        InvalidMode["ErrVadInvalidMode<br/>Code: -4"]
        Uninit["ErrVadUninitialized<br/>Code: -5"]
        ProcessErr["ErrVadProcessError<br/>Code: -6"]
        InvalidParam["ErrVadInvalidParameter<br/>Code: -7"]
        Internal["ErrVadInternalError<br/>Code: -100"]
    end
    
    subgraph "Error Mapping"
        CCode["C.int (return code)"]
        Mapper["mapErrorCodeToError()"]
    end
    
    VadError -.->|"implements"| ErrorInterface
    
    InitFailed -.->|"instance of"| VadError
    InvalidSR -.->|"instance of"| VadError
    InvalidFL -.->|"instance of"| VadError
    InvalidMode -.->|"instance of"| VadError
    Uninit -.->|"instance of"| VadError
    ProcessErr -.->|"instance of"| VadError
    InvalidParam -.->|"instance of"| VadError
    Internal -.->|"instance of"| VadError
    
    CCode --> Mapper
    Mapper --> VadError
```

Sources: [examples/go-tenvad/vad.go:51-98]()

### VadError Structure

The `VadError` type implements the Go `error` interface with structured error information:

- `Code`: Numeric error code from C library
- `Message`: Human-readable error description
- `Error()`: Method returning formatted error string

Sources: [examples/go-tenvad/vad.go:52-59]()

### Predefined Error Variables

The wrapper defines package-level error variables for common error conditions:

| Error Variable | Code | Description |
|----------------|------|-------------|
| `ErrVadInitFailed` | -1 | Initialization failed |
| `ErrVadInvalidSampleRate` | -2 | Invalid sample rate (must be 8000/16000/32000/48000) |
| `ErrVadInvalidFrameLength` | -3 | Invalid frame length (must be 10/20/30 ms) |
| `ErrVadInvalidMode` | -4 | Invalid mode parameter |
| `ErrVadUninitialized` | -5 | VAD instance is uninitialized or closed |
| `ErrVadProcessError` | -6 | Error during audio processing |
| `ErrVadInvalidParameter` | -7 | Invalid parameter for set operations |
| `ErrVadInternalError` | -100 | Unknown internal error |

Sources: [examples/go-tenvad/vad.go:61-70]()

### Error Code Mapping

The `mapErrorCodeToError` function converts C integer return codes to Go errors:

```mermaid
graph LR
    CCode["C return code"]
    
    subgraph "Code Ranges"
        Zero["0 or 1<br/>Success"]
        Negative["< 0<br/>Error codes"]
    end
    
    subgraph "Mapping Result"
        Nil["nil (no error)"]
        Predefined["Predefined error"]
        Dynamic["Dynamic VadError"]
    end
    
    CCode --> Zero
    CCode --> Negative
    
    Zero --> Nil
    Negative --> Predefined
    Negative --> Dynamic
```

**Mapping Logic:**
- Codes `0` and `1`: Return `nil` (success, speech/non-speech)
- Codes `-1` to `-7`, `-100`: Return corresponding predefined error
- Other negative codes: Create dynamic `VadError` with code and message

Sources: [examples/go-tenvad/vad.go:72-98]()

## Usage Pattern and Lifecycle

The typical usage pattern follows a standard create-process-close lifecycle with validation at each step.

**Complete Usage Flow**

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Vad as "Vad Wrapper"
    participant C as "C Library"
    
    App->>Vad: NewVad(hopSize, threshold)
    Vad->>Vad: Validate parameters
    Vad->>C: ten_vad_create(&inst, hopSize, threshold)
    C-->>Vad: handle / error code
    Vad->>Vad: runtime.SetFinalizer
    Vad-->>App: *Vad / error
    
    loop For each audio frame
        App->>Vad: Process([]int16)
        Vad->>Vad: Validate instance != nil
        Vad->>Vad: Validate len(frame) == hopSize
        Vad->>C: ten_vad_process(inst, data, len, &prob, &flag)
        C-->>Vad: result code, probability, flag
        Vad->>Vad: mapErrorCodeToError(result)
        Vad-->>App: float32, bool, error
    end
    
    App->>Vad: Close()
    Vad->>Vad: Validate instance != nil
    Vad->>C: ten_vad_destroy(&inst)
    Vad->>Vad: Set instance = nil
    Vad->>Vad: runtime.SetFinalizer(v, nil)
    Vad-->>App: error / nil
```

Sources: [examples/go-tenvad/vad.go:106-186](), [examples/go-tenvad/main.go:72-138]()

### Initialization Validation

`NewVad` performs validation before creating the C instance:

1. Validates threshold is in range [0.0, 1.0]
2. Validates hopSize is positive
3. Calls `C.ten_vad_create`
4. Checks return code and handle validity
5. Registers finalizer for automatic cleanup

Sources: [examples/go-tenvad/vad.go:109-140]()

### Processing Validation

`Process` validates inputs before calling C:

1. Checks that instance is not `nil` (not closed)
2. Validates that input frame length equals expected `hopSize`
3. Converts Go slice to C pointer using `unsafe.Pointer`
4. Calls `C.ten_vad_process`
5. Maps C return code to Go error
6. Converts C outputs to Go types

Sources: [examples/go-tenvad/vad.go:159-180]()

### Example Usage Pattern

From the example application in `main.go`:

```
1. Load audio samples from WAV file
2. vadInstance, err := NewVad(hopSize, threshold)
3. defer vadInstance.Close()
4. Loop through audio frames:
   - Extract frame of hopSize samples
   - probability, isSpeech, err := vadInstance.Process(frame)
   - Handle results
5. Close() called via defer
```

Sources: [examples/go-tenvad/main.go:72-138]()

## Integration with Go Module System

The Go wrapper is distributed as a standard Go module with external dependencies for audio file handling.

**Module Dependencies**

```mermaid
graph TB
    subgraph "tenvad Module"
        VadGo["vad.go<br/>CGo wrapper"]
        MainGo["main.go<br/>Example application"]
    end
    
    subgraph "External Dependencies"
        GoAudio["github.com/go-audio/audio<br/>v1.0.0"]
        Riff["github.com/go-audio/riff<br/>v1.0.0"]
        Wav["github.com/go-audio/wav<br/>v1.1.0"]
    end
    
    subgraph "System Dependencies"
        CGo["CGo toolchain"]
        CLib["Platform C library<br/>libten_vad.*"]
    end
    
    MainGo --> Wav
    Wav --> GoAudio
    Wav --> Riff
    
    VadGo --> CGo
    CGo --> CLib
```

**Module Configuration:**

```
module tenvad
go 1.23.6

require (
    github.com/go-audio/audio v1.0.0
    github.com/go-audio/riff v1.0.0
    github.com/go-audio/wav v1.1.0
)
```

Sources: [examples/go-tenvad/go.mod:8-16](), [examples/go-tenvad/go.sum:1-7]()

### Module Dependencies

- `go-audio/audio`: Core audio data structures
- `go-audio/riff`: RIFF format parsing
- `go-audio/wav`: WAV file decoding

These dependencies are used only in the example application (`main.go`) for loading test audio files. The core wrapper (`vad.go`) has no external Go dependencies.

Sources: [examples/go-tenvad/go.mod:12-15](), [examples/go-tenvad/main.go:14]()

## Cross-Platform Library Resolution

The CGo directives handle library resolution differently across platforms, accounting for each platform's library search mechanisms.

**Library Search Strategies**

| Platform | Library Type | Search Mechanism | Runtime Path |
|----------|--------------|------------------|--------------|
| **macOS** | Framework | `-F` flag + `-framework` | `-rpath` relative to `${SRCDIR}` |
| **Linux** | Shared library | `-L` flag + `-l` | `-rpath` with `$ORIGIN` (relative to executable) |
| **Windows** | Import lib + DLL | `-L` flag + `-l` | DLL in PATH or with executable |

**Runtime Library Location Resolution**

```mermaid
graph TB
    subgraph "macOS"
        MacExe["Executable"]
        MacRpath["-Wl,-rpath,${SRCDIR}/../../lib/macOS"]
        MacFramework["lib/macOS/ten_vad.framework"]
        
        MacExe --> MacRpath
        MacRpath --> MacFramework
    end
    
    subgraph "Linux"
        LinExe["Executable"]
        LinRpath["-Wl,-rpath,'$ORIGIN'/../../lib/Linux/x64"]
        LinSo["lib/Linux/x64/libten_vad.so"]
        
        LinExe --> LinRpath
        LinRpath --> LinSo
    end
    
    subgraph "Windows"
        WinExe["Executable"]
        WinPath["System PATH or<br/>same directory"]
        WinDll["ten_vad.dll"]
        
        WinExe --> WinPath
        WinPath --> WinDll
    end
```

Sources: [examples/go-tenvad/vad.go:12-22]()

### macOS Framework Loading

The macOS configuration uses the framework search path (`-F`) and the `-framework` linker flag. The `-rpath` directive is set to the framework directory relative to the source directory, allowing the runtime loader to find the framework without system-wide installation.

Sources: [examples/go-tenvad/vad.go:13-14]()

### Linux Shared Library Loading

The Linux configuration uses `$ORIGIN` in the rpath, which resolves to the directory containing the executable at runtime. This enables relocatable binaries that can find their libraries relative to their own location.

Sources: [examples/go-tenvad/vad.go:17]()

### Windows DLL Loading

Windows requires the DLL to be either in the system PATH or in the same directory as the executable. The linker uses the import library (`.lib`) at compile time, but the DLL must be available at runtime.

Sources: [examples/go-tenvad/vad.go:22]()

---

