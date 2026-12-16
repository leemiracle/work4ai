<!-- source: DeepWiki mcp.deepwiki.com · repo TEN-framework/ten-vad · page 4 API Reference · fetched 2026-11-25 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-platforms.yml](.github/workflows/test-platforms.yml)
- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [examples/TestTenVad.java](examples/TestTenVad.java)
- [include/TenVad.java](include/TenVad.java)
- [include/ten_vad.py](include/ten_vad.py)
- [setup.py](setup.py)

</details>



This document provides a comprehensive reference for the TEN VAD API across all supported language bindings. It covers the core API structure, common patterns, and essential information for integrating TEN VAD into your application.

For language-specific API details and usage patterns, see the following pages:
- C API: [C API Reference](#4.1)
- Python API: [Python API Reference](#4.2)
- Java API: [Java API Reference](#4.3)
- Go API: [Go API Reference](#4.4)
- JavaScript API: [JavaScript API Reference](#4.5)

For complete usage examples, see [Usage Examples](#5).

---

## API Architecture

TEN VAD implements a layered API architecture where all language bindings wrap the same native C implementation, ensuring consistent behavior across platforms.

```mermaid
graph TD
    subgraph "Application Layer"
        PyApp["Python Application<br/>TenVad class"]
        JavaApp["Java Application<br/>TenVad class"]
        GoApp["Go Application<br/>Vad struct"]
        JSApp["JavaScript Application<br/>TenVAD class"]
        CApp["C Application<br/>Direct API calls"]
    end
    
    subgraph "Language Binding Layer"
        PyBinding["ten_vad.py<br/>ctypes wrapper"]
        JavaBinding["TenVad.java<br/>JNA wrapper"]
        GoBinding["vad.go<br/>CGo wrapper"]
        JSBinding["ten_vad.js<br/>WASM wrapper"]
    end
    
    subgraph "Native Core API"
        CreateFunc["ten_vad_create()<br/>Initialize VAD instance"]
        ProcessFunc["ten_vad_process()<br/>Process audio frame"]
        DestroyFunc["ten_vad_destroy()<br/>Release resources"]
        VersionFunc["ten_vad_get_version()<br/>Get library version"]
    end
    
    subgraph "Platform Libraries"
        LinuxLib["libten_vad.so<br/>Linux x64"]
        WinLib["ten_vad.dll<br/>Windows x86/x64"]
        MacLib["ten_vad.framework<br/>macOS arm64/x86_64"]
        AndroidLib["libten_vad.so<br/>Android arm64/v7a"]
        iOSLib["ten_vad.framework<br/>iOS arm64"]
        WASMLib["ten_vad.wasm<br/>Web"]
    end
    
    PyApp --> PyBinding
    JavaApp --> JavaBinding
    GoApp --> GoBinding
    JSApp --> JSBinding
    CApp --> CreateFunc
    
    PyBinding --> CreateFunc
    PyBinding --> ProcessFunc
    PyBinding --> DestroyFunc
    
    JavaBinding --> CreateFunc
    JavaBinding --> ProcessFunc
    JavaBinding --> DestroyFunc
    JavaBinding --> VersionFunc
    
    GoBinding --> CreateFunc
    GoBinding --> ProcessFunc
    GoBinding --> DestroyFunc
    
    JSBinding --> CreateFunc
    JSBinding --> ProcessFunc
    JSBinding --> DestroyFunc
    
    CreateFunc --> LinuxLib
    CreateFunc --> WinLib
    CreateFunc --> MacLib
    CreateFunc --> AndroidLib
    CreateFunc --> iOSLib
    CreateFunc --> WASMLib
    
    ProcessFunc --> LinuxLib
    ProcessFunc --> WinLib
    ProcessFunc --> MacLib
    ProcessFunc --> AndroidLib
    ProcessFunc --> iOSLib
    ProcessFunc --> WASMLib
    
    DestroyFunc --> LinuxLib
    DestroyFunc --> WinLib
    DestroyFunc --> MacLib
    DestroyFunc --> AndroidLib
    DestroyFunc --> iOSLib
    DestroyFunc --> WASMLib
```

**Sources:** [include/ten_vad.py:1-139](), [include/TenVad.java:1-104](), [README.md:248-301]()

---

## Core API Lifecycle

All TEN VAD implementations follow a consistent three-phase lifecycle pattern:

```mermaid
stateDiagram-v2
    [*] --> Uninitialized
    
    Uninitialized --> Initialized: ten_vad_create(hopSize, threshold)
    
    Initialized --> Processing: ten_vad_process(audioFrame)
    Processing --> Processing: ten_vad_process(audioFrame)
    Processing --> Initialized: Continue processing
    
    Initialized --> Destroyed: ten_vad_destroy()
    Processing --> Destroyed: ten_vad_destroy()
    
    Destroyed --> [*]
    
    note right of Initialized
        VAD instance ready
        Internal state initialized
    end note
    
    note right of Processing
        Process audio frames
        Returns probability and flag
        Can be called repeatedly
    end note
    
    note right of Destroyed
        Resources released
        Instance invalidated
    end note
```

**Sources:** [include/ten_vad.py:77-95](), [include/TenVad.java:28-35]()

---

## Core API Functions

The following table summarizes the core API functions available across all language bindings:

| Function | Purpose | Parameters | Return Value |
|----------|---------|------------|--------------|
| `ten_vad_create` | Initialize VAD instance | `hopSize` (int), `threshold` (float) | Success/error code or instance |
| `ten_vad_process` | Process audio frame | `audioData` (int16[]), `hopSize` (int) | `probability` (float), `flag` (int) |
| `ten_vad_destroy` | Release VAD resources | VAD instance handle | Success/error code |
| `ten_vad_get_version` | Get library version | None | Version string |

**Sources:** [include/ten_vad.py:77-94](), [include/TenVad.java:18-21](), [README.md:477-499]()

---

## Audio Format Requirements

TEN VAD enforces strict audio format requirements to ensure optimal performance:

| Parameter | Required Value | Notes |
|-----------|---------------|-------|
| **Sample Rate** | 16,000 Hz (16kHz) | Must be resampled if different |
| **Sample Format** | 16-bit signed integer (int16) | Little-endian on most platforms |
| **Channels** | Mono (1 channel) | Multi-channel audio must be downmixed |
| **Frame Size** | `hopSize` samples | Typically 160 or 256 samples |
| **Frame Duration** | 10ms (160) or 16ms (256) | At 16kHz sample rate |

**Sources:** [README.md:224-228](), [examples/TestTenVad.java:72-85]()

---

## Initialization Parameters

### hopSize

The `hopSize` parameter defines the number of audio samples processed per frame:

- **Type:** Integer (size_t in C, int in other languages)
- **Valid Values:** 160 or 256 samples
- **Frame Duration:** 
  - 160 samples = 10ms at 16kHz
  - 256 samples = 16ms at 16kHz
- **Usage:** Determines processing granularity and latency

**Example values:**
```
hopSize = 160  // 10ms frames, lower latency
hopSize = 256  // 16ms frames, optimal performance
```

**Sources:** [README.md:224-228](), [include/ten_vad.py:13-14]()

### threshold

The `threshold` parameter controls the sensitivity of voice detection:

- **Type:** Float
- **Range:** 0.0 to 1.0
- **Default:** 0.5
- **Behavior:**
  - Lower values (e.g., 0.3): More sensitive, detects quieter speech
  - Higher values (e.g., 0.7): Less sensitive, reduces false positives
  - Output `flag` = 1 when `probability` ≥ `threshold`
  - Output `flag` = 0 when `probability` < `threshold`

**Tuning guidance:**
```
threshold = 0.3  // High sensitivity, may have false positives
threshold = 0.5  // Balanced (default)
threshold = 0.7  // High precision, may miss quiet speech
```

**Sources:** [README.md:120](), [include/ten_vad.py:13-15]()

---

## Output Values

The `ten_vad_process` function returns two values:

### probability

- **Type:** Float
- **Range:** 0.0 to 1.0
- **Meaning:** Continuous probability estimate of speech presence
- **Usage:** For fine-grained control, visualization, or custom thresholding

### flag

- **Type:** Integer
- **Values:** 0 or 1
- **Meaning:** Binary speech indicator
  - `0`: Non-speech / silence
  - `1`: Speech detected
- **Computation:** `flag = (probability >= threshold) ? 1 : 0`

**Sources:** [include/ten_vad.py:127-136](), [include/TenVad.java:37-46]()

---

## Language-Specific API Mapping

The following diagram shows how each language binding maps to the core C API:

```mermaid
graph LR
    subgraph "Python (ctypes)"
        PyInit["TenVad.__init__()"]
        PyProc["TenVad.process()"]
        PyDel["TenVad.__del__()"]
    end
    
    subgraph "Java (JNA)"
        JavaInit["new TenVad()"]
        JavaProc["vad.process()"]
        JavaDest["vad.destroy()"]
        JavaVer["TenVad.getVersion()"]
    end
    
    subgraph "Go (CGo)"
        GoNew["NewVad()"]
        GoProc["vad.Process()"]
        GoDest["vad.Destroy()"]
    end
    
    subgraph "JavaScript (WASM)"
        JSNew["new TenVAD()"]
        JSProc["tenVad.process()"]
        JSDest["tenVad.destroy()"]
    end
    
    subgraph "C API Core"
        CCreate["ten_vad_create"]
        CProc["ten_vad_process"]
        CDest["ten_vad_destroy"]
        CVersion["ten_vad_get_version"]
    end
    
    PyInit --> CCreate
    PyProc --> CProc
    PyDel --> CDest
    
    JavaInit --> CCreate
    JavaProc --> CProc
    JavaDest --> CDest
    JavaVer --> CVersion
    
    GoNew --> CCreate
    GoProc --> CProc
    GoDest --> CDest
    
    JSNew --> CCreate
    JSProc --> CProc
    JSDest --> CDest
```

**Sources:** [include/ten_vad.py:12-137](), [include/TenVad.java:15-58](), [README.md:304-520]()

---

## Return Value Structures

Different language bindings use different structures to return results:

| Language | Return Type | Access Pattern |
|----------|-------------|----------------|
| **C** | Output parameters | `float* outProbability`, `int* outFlag` |
| **Python** | Tuple | `probability, flag = vad.process(audio)` |
| **Java** | `VadResult` object | `result.getProbability()`, `result.getFlag()`, `result.isVoiceDetected()` |
| **Go** | Multiple return values | `probability, flag, err := vad.Process(audio)` |
| **JavaScript** | Object | `{probability: float, flag: int}` |

**Java VadResult Example:**
```java
public static class VadResult {
    private final float probability;
    private final int flag;
    
    public float getProbability()
    public int getFlag()
    public boolean isVoiceDetected()
}
```

**Sources:** [include/TenVad.java:63-73](), [include/ten_vad.py:127-136]()

---

## Error Handling Patterns

Error handling varies by language binding:

### C API
- **Return Code:** Integer (0 = success, non-zero = error)
- **Pattern:** Check return value of each function call

### Python
- **Exceptions:** `AssertionError` on failure
- **Pattern:** Assertions validate return codes internally
- **Common Errors:**
  - `FileNotFoundError`: Library not found
  - `AssertionError`: API call failed
  - Shape/type validation errors

**Example from Python binding:**
```python
assert (
    self.vad_library.ten_vad_create(...) == 0
), "[TEN VAD]: create handler failure!"
```

### Java
- **Exceptions:** `RuntimeException` on failure
- **Pattern:** Throw exception if return code indicates error
- **Common Errors:**
  - `RuntimeException`: "Create VAD failed"
  - `RuntimeException`: "VAD process failed"
  - `IllegalArgumentException`: Invalid audio data length

### Go
- **Error Values:** Returns `error` type
- **Pattern:** Check `err != nil`

### JavaScript
- **Exceptions:** Throws on error
- **Pattern:** Try-catch blocks

**Sources:** [include/ten_vad.py:98-113](), [include/TenVad.java:32-44]()

---

## Platform-Specific Library Loading

Each language binding implements platform-specific logic to locate and load the native library:

```mermaid
graph TD
    subgraph "Python Library Resolution"
        PyDetect["Platform Detection<br/>platform.system()"]
        PyGit["Git Repo Path<br/>../lib/Platform/"]
        PyPip["Pip Install Path<br/>lib/Platform/"]
        PyLoad["CDLL() Load"]
    end
    
    subgraph "Java Library Resolution"
        JavaDetect["System Properties<br/>os.name, os.arch"]
        JavaSearch["Search Project Root<br/>Find lib/ directory"]
        JavaPath["Construct Path<br/>lib/Platform/Arch/"]
        JavaLoad["Native.load()"]
    end
    
    PyDetect --> PyGit
    PyDetect --> PyPip
    PyGit --> PyLoad
    PyPip --> PyLoad
    
    JavaDetect --> JavaSearch
    JavaSearch --> JavaPath
    JavaPath --> JavaLoad
    
    style PyDetect fill:#f9f9f9
    style JavaDetect fill:#f9f9f9
```

**Python Platform Detection:**
```python
if platform.system() == "Linux" and platform.machine() == "x86_64":
    lib_path = "lib/Linux/x64/libten_vad.so"
elif platform.system() == "Darwin":
    lib_path = "lib/macOS/ten_vad.framework/Versions/A/ten_vad"
elif platform.system() == "Windows":
    lib_path = "lib/Windows/x64/ten_vad.dll"
```

**Sources:** [include/ten_vad.py:20-72](), [include/TenVad.java:75-102]()

---

## Version Information

All language bindings support retrieving library version information:

| Language | Method | Return Type | Example |
|----------|--------|-------------|---------|
| **C** | `ten_vad_get_version()` | `const char*` | Direct function call |
| **Python** | Not exposed | N/A | N/A |
| **Java** | `TenVad.getVersion()` | `String` | Static method |
| **Go** | Not exposed | N/A | N/A |
| **JavaScript** | Not exposed | N/A | N/A |

**Java Example:**
```java
String version = TenVad.getVersion();
System.out.println("TEN VAD Version: " + version);
```

**Sources:** [include/TenVad.java:56-58](), [README.md:488]()

---

## Memory Management

Memory management patterns differ by language:

### C
- **Manual:** Caller must call `ten_vad_destroy()`
- **Ownership:** Caller owns the VAD handle after `ten_vad_create()`

### Python
- **Automatic:** Destructor (`__del__`) calls `ten_vad_destroy()`
- **Reference Counting:** Cleanup when object goes out of scope

### Java
- **Manual:** Must call `destroy()` method
- **No Finalizer:** GC does not automatically clean up native resources
- **Pattern:** Use try-finally or try-with-resources pattern

### Go
- **Manual:** Must call `Destroy()` method
- **Pattern:** Use `defer vad.Destroy()`

### JavaScript
- **Manual:** Must call `destroy()` method
- **No GC Integration:** Resources not automatically released

**Java Best Practice:**
```java
TenVad vad = null;
try {
    vad = new TenVad(256, 0.5f);
    // Process audio...
} finally {
    if (vad != null) {
        vad.destroy();
    }
}
```

**Sources:** [include/ten_vad.py:107-113](), [include/TenVad.java:48-54](), [examples/TestTenVad.java:40-52]()

---

## Thread Safety

TEN VAD instances are **not thread-safe**:

- Each VAD instance maintains internal state
- Concurrent calls to `ten_vad_process()` on the same instance are unsafe
- **Recommended Pattern:** One VAD instance per processing thread
- Multiple instances can be created independently for parallel processing

**Multi-threaded Usage:**
```
Thread 1: TenVad instance A → process audio stream 1
Thread 2: TenVad instance B → process audio stream 2
```

**Sources:** General API design pattern from [include/ten_vad.py:12-137]()

---

## Input Data Requirements

All language bindings require audio data in specific formats:

### Python
- **Type:** `numpy.ndarray` with `dtype=np.int16`
- **Shape:** `(hopSize,)` - 1D array
- **Validation:** Explicit checks for shape and dtype

```python
audio_data = np.array([...], dtype=np.int16)  # Shape: (256,)
```

### Java
- **Type:** `short[]` array
- **Length:** Must equal `hopSize`
- **Validation:** Length check in `process()` method

```java
short[] audioFrame = new short[256];
```

### C
- **Type:** `int16_t*` or `void*` pointer
- **Length:** Passed as separate parameter
- **No Validation:** Caller responsible for correctness

### Go
- **Type:** `[]int16` slice
- **Length:** Must equal `hopSize`

### JavaScript
- **Type:** `Int16Array`
- **Length:** Must equal `hopSize`

**Sources:** [include/ten_vad.py:115-125](), [include/TenVad.java:37-46]()

---

## API Usage Patterns Summary

### Basic Usage Pattern (All Languages)

1. **Create** VAD instance with `hopSize` and `threshold`
2. **Loop** through audio data in frames
3. **Process** each frame with `process()` method
4. **Check** returned probability and flag
5. **Destroy** VAD instance when done

### Streaming Pattern

For real-time or streaming audio:

1. Create VAD instance once
2. Continuously feed audio frames as they arrive
3. Process each frame immediately
4. Maintain VAD instance for entire session
5. Destroy when stream ends

### File Processing Pattern

For batch processing of audio files:

1. Load entire audio file
2. Create VAD instance
3. Split audio into fixed-size frames
4. Process all frames sequentially
5. Collect results
6. Destroy VAD instance

**Sources:** [examples/TestTenVad.java:64-125](), [README.md:346-378]()

---

## Cross-Language API Comparison

The following table compares API patterns across all supported languages:

| Aspect | C | Python | Java | Go | JavaScript |
|--------|---|--------|------|----|-----------| 
| **Initialization** | Function call | Constructor | Constructor | Factory function | Constructor |
| **Return Values** | Out parameters | Tuple | Object | Multiple returns | Object |
| **Error Handling** | Return codes | Assertions | Exceptions | Error values | Exceptions |
| **Cleanup** | Manual | Automatic | Manual | Manual | Manual |
| **Platform Loading** | Link-time | Runtime detection | Runtime detection | Build-time | Module import |
| **Type Safety** | Minimal | Runtime checks | Compile-time | Compile-time | Runtime |

**Sources:** [include/ten_vad.py:1-139](), [include/TenVad.java:1-104](), [README.md:304-520]()

---

## Next Steps

For detailed language-specific API documentation:
- [C API Reference](#4.1) - Core C API functions and usage
- [Python API Reference](#4.2) - TenVad class methods and ctypes binding
- [Java API Reference](#4.3) - TenVad and VadResult classes
- [Go API Reference](#4.4) - Vad struct and CGo wrapper
- [JavaScript API Reference](#4.5) - TenVAD class and WASM module

For practical examples:
- [Usage Examples](#5) - Complete examples in all languages

For configuration and optimization:
- [Configuration and Tuning](#8.2) - Parameter tuning guidelines

---

