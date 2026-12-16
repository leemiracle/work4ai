<!-- source: DeepWiki mcp.deepwiki.com · repo TEN-framework/ten-vad · extra page Java Interface (JNA) · fetched 2026-11-25 -->

# Java Interface (JNA)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/TestTenVad.java](examples/TestTenVad.java)
- [include/TenVad.java](include/TenVad.java)

</details>



## Purpose and Scope

The Java interface provides TEN VAD functionality to Java applications through Java Native Access (JNA), a framework that enables Java code to call native C libraries without writing JNI glue code. This binding wraps the C API layer (see page 2.2) to provide an object-oriented Java interface with automatic platform detection and library loading.

For Python integration, see page 2.4.1. For Go integration, see page 2.4.4. For practical usage examples, see page 5.2.

**Sources:** [README.md:422-500](), [include/TenVad.java:1-104]()

---

## Architecture Overview

The Java binding uses a three-layer architecture:

```mermaid
graph TD
    subgraph "Java Application Layer"
        App["Application Code<br/>(TestTenVad.java)"]
        API["TenVad Class<br/>Public API"]
    end
    
    subgraph "JNA Binding Layer"
        CLib["CLib Interface<br/>(extends Library)"]
        Loader["Platform Library Loader<br/>getLibPath()"]
        Result["VadResult Class<br/>(Data Transfer Object)"]
    end
    
    subgraph "Native Library Layer"
        Linux["libten_vad.so<br/>(Linux x64)"]
        Windows["ten_vad.dll<br/>(Windows x64/x86)"]
        macOS["ten_vad.framework<br/>(macOS arm64/x86_64)"]
        Android["libten_vad.so<br/>(Android arm64/v7a)"]
    end
    
    subgraph "C API Functions"
        Create["ten_vad_create()"]
        Process["ten_vad_process()"]
        Destroy["ten_vad_destroy()"]
        Version["ten_vad_get_version()"]
    end
    
    App --> API
    API --> CLib
    API --> Result
    CLib --> Loader
    
    Loader -->|"Linux"| Linux
    Loader -->|"Windows"| Windows
    Loader -->|"macOS"| macOS
    Loader -->|"Android"| Android
    
    Linux --> Create
    Windows --> Create
    macOS --> Create
    Android --> Create
    
    Linux --> Process
    Windows --> Process
    macOS --> Process
    Android --> Process
    
    Linux --> Destroy
    Windows --> Destroy
    macOS --> Destroy
    Android --> Destroy
    
    Linux --> Version
    Windows --> Version
    macOS --> Version
    Android --> Version
```

**JNA Binding Architecture**: The binding translates Java method calls into native C function calls through the JNA framework. The `CLib` interface declares native method signatures matching the C API, while `getLibPath()` performs runtime platform detection to load the appropriate native library. All platform-specific details are abstracted behind the `TenVad` class API.

**Sources:** [include/TenVad.java:1-104](), [examples/TestTenVad.java:1-185]()

---

## Class Structure

```mermaid
classDiagram
    class TenVad {
        -Pointer vadHandle
        -int hopSize
        -float threshold
        +TenVad(int hopSize, float threshold)
        +VadResult process(short[] audioData)
        +void destroy()
        +static String getVersion()
        +int getHopSize()
        +float getThreshold()
        -static String getLibPath()
    }
    
    class CLib {
        <<interface>>
        +CLib INSTANCE
        +int ten_vad_create(PointerByReference handle, int hopSize, float threshold)
        +int ten_vad_process(Pointer handle, short[] audioData, int audioDataLength, float[] outProbability, int[] outFlag)
        +int ten_vad_destroy(PointerByReference handle)
        +String ten_vad_get_version()
    }
    
    class VadResult {
        -float probability
        -int flag
        +VadResult(float p, int f)
        +float getProbability()
        +int getFlag()
        +boolean isVoiceDetected()
        +String toString()
    }
    
    class PointerByReference {
        <<JNA>>
    }
    
    class Pointer {
        <<JNA>>
    }
    
    class Library {
        <<JNA>>
    }
    
    TenVad --> CLib : uses
    TenVad --> VadResult : returns
    TenVad --> Pointer : manages
    CLib --> PointerByReference : parameter
    CLib --> Pointer : parameter
    CLib ..|> Library : extends
```

**Java Class Hierarchy**: The `TenVad` class provides the main public API, internally using the `CLib` JNA interface to call native functions. The `CLib.INSTANCE` singleton is created by JNA using the library path from `getLibPath()`. Each `process()` call returns a `VadResult` containing probability and flag values. The `vadHandle` pointer maintains the native VAD instance state across the JNI boundary.

**Sources:** [include/TenVad.java:15-103]()

---

## Platform-Specific Library Loading

The `getLibPath()` method performs automatic platform detection and library path resolution:

```mermaid
flowchart TD
    Start["getLibPath() invoked"] --> GetProps["Get System Properties<br/>os.name, os.arch"]
    GetProps --> FindBase["Locate Project Root<br/>TenVad.class location"]
    
    FindBase --> CheckBase{"lib/ directory<br/>exists?"}
    CheckBase -->|"No"| Fallback["Return 'ten_vad'<br/>(system search)"]
    CheckBase -->|"Yes"| DetectOS["Detect Operating System"]
    
    DetectOS --> IsLinux{"os.name<br/>contains 'linux'?"}
    IsLinux -->|"Yes"| LinuxPath["lib/Linux/x64/<br/>libten_vad.so"]
    IsLinux -->|"No"| IsWindows{"os.name<br/>contains 'windows'?"}
    
    IsWindows -->|"Yes"| CheckArch{"os.arch<br/>contains '64'?"}
    CheckArch -->|"Yes"| Win64["lib/Windows/x64/<br/>ten_vad.dll"]
    CheckArch -->|"No"| Win32["lib/Windows/x86/<br/>ten_vad.dll"]
    
    IsWindows -->|"No"| IsMac{"os.name<br/>contains 'mac'?"}
    IsMac -->|"Yes"| MacPath["lib/macOS/ten_vad.framework/<br/>Versions/A/ten_vad"]
    IsMac -->|"No"| Fallback
    
    LinuxPath --> Return["Return Absolute Path"]
    Win64 --> Return
    Win32 --> Return
    MacPath --> Return
    Fallback --> Return
    Return --> End["JNA Loads Library"]
```

**Platform Detection Logic**: The method navigates from the class location up to the project root containing the `lib/` directory, then constructs platform-specific paths based on `System.getProperty("os.name")` and `System.getProperty("os.arch")`. If the `lib/` directory cannot be found, it falls back to `"ten_vad"`, relying on the system's library search path.

**Platform-Specific Paths:**

| Platform | Architecture | Library Path | Implementation |
|----------|-------------|--------------|----------------|
| Linux | x64 | `lib/Linux/x64/libten_vad.so` | [include/TenVad.java:96]() |
| Windows | x64 | `lib/Windows/x64/ten_vad.dll` | [include/TenVad.java:97]() |
| Windows | x86 | `lib/Windows/x86/ten_vad.dll` | [include/TenVad.java:97]() |
| macOS | arm64/x86_64 | `lib/macOS/ten_vad.framework/Versions/A/ten_vad` | [include/TenVad.java:98]() |
| Android | arm64-v8a | `lib/Android/arm64-v8a/libten_vad.so` | Requires manual configuration |
| Android | armeabi-v7a | `lib/Android/armeabi-v7a/libten_vad.so` | Requires manual configuration |

**Sources:** [include/TenVad.java:75-103](), [README.md:248-300]()

---

## CLib Interface

The `CLib` interface declares JNA mappings for the C API functions:

```mermaid
graph LR
    subgraph "Java Method Signatures"
        JCreate["int ten_vad_create(<br/>PointerByReference handle,<br/>int hopSize, float threshold)"]
        JProcess["int ten_vad_process(<br/>Pointer handle, short[] audioData,<br/>int audioDataLength,<br/>float[] outProbability,<br/>int[] outFlag)"]
        JDestroy["int ten_vad_destroy(<br/>PointerByReference handle)"]
        JVersion["String ten_vad_get_version()"]
    end
    
    subgraph "Native C Functions"
        CCreate["int ten_vad_create(<br/>void** handle,<br/>int hop_size, float threshold)"]
        CProcess["int ten_vad_process(<br/>void* handle, const short* data,<br/>int data_length,<br/>float* probability,<br/>int* flag)"]
        CDestroy["int ten_vad_destroy(<br/>void** handle)"]
        CVersion["const char* ten_vad_get_version()"]
    end
    
    JCreate -.->|"JNA Marshalling"| CCreate
    JProcess -.->|"JNA Marshalling"| CProcess
    JDestroy -.->|"JNA Marshalling"| CDestroy
    JVersion -.->|"JNA Marshalling"| CVersion
```

**Type Mapping Between Java and C:**

| Java Type | C Type | Usage | Notes |
|-----------|--------|-------|-------|
| `PointerByReference` | `void**` | Handle initialization/destruction | Pass-by-reference for pointer output |
| `Pointer` | `void*` | Handle usage | Opaque pointer to VAD instance |
| `short[]` | `const short*` | Audio data input | 16-bit PCM samples |
| `int` | `int` | Scalar parameters | Hop size, data length, return codes |
| `float` | `float` | Threshold parameter | Range [0.0, 1.0] |
| `float[]` | `float*` | Probability output | Single-element array for output |
| `int[]` | `int*` | Flag output | Single-element array for output |
| `String` | `const char*` | Version string | JNA automatic string conversion |

**Sources:** [include/TenVad.java:16-22]()

---

## TenVad Class API

### Constructor

```java
public TenVad(int hopSize, float threshold)
```

Initializes a new VAD instance by calling `ten_vad_create()`. Throws `RuntimeException` if creation fails.

**Parameters:**
- `hopSize`: Frame size in samples (typically 256 for 16ms at 16kHz)
- `threshold`: Detection threshold in range [0.0, 1.0] (default 0.5)

**Implementation:** [include/TenVad.java:28-35]()

### process()

```java
public VadResult process(short[] audioData)
```

Processes a single audio frame and returns voice activity probability and detection flag.

**Parameters:**
- `audioData`: Audio samples (length must equal `hopSize`)

**Returns:** `VadResult` containing:
- `probability`: Voice activity probability [0.0, 1.0]
- `flag`: Binary detection result (0 = silence, 1 = voice)

**Throws:** `IllegalArgumentException` if array length doesn't match `hopSize`

**Implementation:** [include/TenVad.java:37-46]()

### destroy()

```java
public void destroy()
```

Releases native resources. Must be called when VAD instance is no longer needed.

**Implementation:** [include/TenVad.java:48-54]()

### getVersion()

```java
public static String getVersion()
```

Returns the native library version string.

**Implementation:** [include/TenVad.java:56-58]()

### Accessors

```java
public int getHopSize()
public float getThreshold()
```

Retrieve configuration parameters.

**Implementation:** [include/TenVad.java:60-61]()

**Sources:** [include/TenVad.java:28-61]()

---

## VadResult Class

Data transfer object encapsulating voice activity detection results:

```java
public static class VadResult {
    private final float probability;
    private final int flag;
    
    public float getProbability()      // Range [0.0, 1.0]
    public int getFlag()                // 0 or 1
    public boolean isVoiceDetected()    // Convenience method: flag == 1
    public String toString()            // Formatted output
}
```

**Field Descriptions:**

| Field | Type | Range | Description |
|-------|------|-------|-------------|
| `probability` | `float` | [0.0, 1.0] | Continuous voice activity probability from neural network output |
| `flag` | `int` | {0, 1} | Binary decision: 1 if `probability >= threshold`, else 0 |

The `isVoiceDetected()` method provides a boolean convenience wrapper around the `flag` field.

**Sources:** [include/TenVad.java:63-73]()

---

## Usage Patterns

### Basic Frame Processing

The typical usage pattern instantiates `TenVad`, processes audio frames in a loop, and explicitly calls `destroy()`:

```java
// From TestTenVad.java:42-51
TenVad vad = new TenVad(256, 0.5f);

for (int i = 0; i < numFrames; i++) {
    short[] frame = extractFrame(audioData, i, 256);
    TenVad.VadResult result = vad.process(frame);
    
    System.out.printf("[%d] %.6f, %d%n", 
        i, result.getProbability(), result.getFlag());
}

vad.destroy();
```

**Sources:** [examples/TestTenVad.java:42-52]()

### Audio Format Validation

The `TestTenVad` example demonstrates proper audio format validation before processing:

```java
// From TestTenVad.java:72-85
if (format.getSampleRate() != 16000) {
    throw new IllegalArgumentException("Audio sample rate must be 16kHz");
}

if (format.getSampleSizeInBits() != 16) {
    throw new IllegalArgumentException("Audio sample size must be 16-bit");
}

if (format.getChannels() != 1) {
    throw new IllegalArgumentException("Audio must be mono");
}
```

TEN VAD requires 16kHz mono 16-bit PCM audio. Other formats must be resampled.

**Sources:** [examples/TestTenVad.java:67-86]()

### Byte-to-Short Conversion

WAV file data is typically read as bytes and must be converted to `short[]` for processing:

```java
// From TestTenVad.java:130-135
private static short[] bytesToShorts(byte[] bytes, boolean bigEndian) {
    short[] shorts = new short[bytes.length / 2];
    ByteBuffer.wrap(bytes)
        .order(bigEndian ? ByteOrder.BIG_ENDIAN : ByteOrder.LITTLE_ENDIAN)
        .asShortBuffer()
        .get(shorts);
    return shorts;
}
```

**Sources:** [examples/TestTenVad.java:127-135]()

### Real-Time Microphone Processing

The `TestTenVad` class includes a `processMicrophoneInput()` method demonstrating real-time capture:

```java
// From TestTenVad.java:140-178
AudioFormat format = new AudioFormat(16000, 16, 1, true, false);
TargetDataLine line = (TargetDataLine) AudioSystem.getLine(info);
line.open(format);
line.start();

byte[] buffer = new byte[256 * 2];  // 16-bit samples
short[] frame = new short[256];

while (true) {
    line.read(buffer, 0, buffer.length);
    ByteBuffer.wrap(buffer)
        .order(ByteOrder.LITTLE_ENDIAN)
        .asShortBuffer()
        .get(frame);
    
    TenVad.VadResult result = vad.process(frame);
    System.out.printf("VAD: %.3f, %s%n", 
        result.getProbability(),
        result.isVoiceDetected() ? "VOICE" : "SILENCE");
}
```

**Sources:** [examples/TestTenVad.java:140-183]()

---

## Platform Requirements

### Compilation and Execution

```bash
# Download JNA library (example version 5.13.0)
wget https://repo1.maven.org/maven2/net/java/dev/jna/jna/5.13.0/jna-5.13.0.jar

# Compile with JNA on classpath
javac -encoding UTF-8 -cp jna-5.13.0.jar -d . \
    include/TenVad.java \
    examples/TestTenVad.java

# Run from project root
java -cp .:jna-5.13.0.jar TestTenVad examples/s0724-s0730.wav examples/out.txt

# Run from examples directory
java -cp ..:../jna-5.13.0.jar TestTenVad s0724-s0730.wav out.txt
```

**Sources:** [README.md:434-444]()

### Platform-Specific Dependencies

| Platform | Requirement | Notes |
|----------|-------------|-------|
| Linux | `libc++1` package | Install via `sudo apt install libc++1` |
| Windows | Visual C++ Redistributable | Typically pre-installed on Windows 10+ |
| macOS | None | Framework includes all dependencies |
| Android | Android NDK | For building native libraries; runtime has no extra dependencies |

**Sources:** [README.md:472-475]()

---

## Example Application Structure

The `TestTenVad` example demonstrates a complete VAD application:

```mermaid
flowchart TD
    Start["main(args)"] --> ValidateArgs{"args.length == 2?"}
    ValidateArgs -->|"No"| PrintUsage["Print usage message<br/>Exit with code 1"]
    ValidateArgs -->|"Yes"| CreateVAD["Create TenVad instance<br/>hopSize=256, threshold=0.5"]
    
    CreateVAD --> LoadAudio["Load WAV file<br/>AudioSystem.getAudioInputStream()"]
    LoadAudio --> ValidateFormat["Validate audio format<br/>16kHz, 16-bit, mono"]
    
    ValidateFormat --> ReadBytes["Read audio bytes<br/>ByteArrayOutputStream"]
    ReadBytes --> ConvertShorts["Convert to short[]<br/>bytesToShorts()"]
    
    ConvertShorts --> CalcFrames["Calculate numFrames<br/>= length / hopSize"]
    CalcFrames --> OpenOutput["Open output file<br/>PrintWriter"]
    
    OpenOutput --> LoopStart{"i < numFrames?"}
    LoopStart -->|"No"| CloseOutput["Close output file"]
    LoopStart -->|"Yes"| ExtractFrame["Extract frame[i]<br/>System.arraycopy()"]
    
    ExtractFrame --> ProcessFrame["result = vad.process(frame)"]
    ProcessFrame --> WriteResult["Write to file and console<br/>probability, flag"]
    WriteResult --> Increment["i++"]
    Increment --> LoopStart
    
    CloseOutput --> DestroyVAD["vad.destroy()"]
    DestroyVAD --> Success["Exit successfully"]
    
    PrintUsage --> End["End"]
    Success --> End
```

**TestTenVad Application Flow**: The application validates command-line arguments, creates a VAD instance, loads and validates the audio file format, converts byte data to shorts, processes frames in a loop writing results to a file, and cleans up resources. Error handling uses exceptions for format validation and resource management.

**Sources:** [examples/TestTenVad.java:31-125]()

---

## Error Handling

The Java binding uses exceptions for error conditions:

```java
// From TenVad.java:33-34
int res = CLib.INSTANCE.ten_vad_create(ref, hopSize, threshold);
if (res != 0) throw new RuntimeException("Create VAD failed, code=" + res);
```

**Exception Conditions:**

| Exception Type | Trigger Condition | Thrown By Method | C API Return Code |
|----------------|-------------------|------------------|-------------------|
| `RuntimeException` | `ten_vad_create()` returns non-zero | `TenVad()` constructor | [include/TenVad.java:32-33]() |
| `RuntimeException` | `ten_vad_process()` returns non-zero | `process()` | [include/TenVad.java:42-44]() |
| `IllegalArgumentException` | `audioData.length != hopSize` | `process()` | [include/TenVad.java:38-39]() |
| `IllegalArgumentException` | Sample rate != 16000 Hz | `processAudioFile()` | [examples/TestTenVad.java:72-75]() |
| `IllegalArgumentException` | Sample size != 16-bit | `processAudioFile()` | [examples/TestTenVad.java:77-80]() |
| `IllegalArgumentException` | Channels != 1 (mono) | `processAudioFile()` | [examples/TestTenVad.java:82-85]() |
| `IOException` | File read/write errors | `processAudioFile()` | Java I/O operations |
| `UnsupportedAudioFileException` | Invalid WAV format | `processAudioFile()` | `AudioSystem.getAudioInputStream()` |

**Sources:** [include/TenVad.java:28-46](), [examples/TestTenVad.java:64-85]()

---

## Thread Safety

The native TEN VAD library is **not thread-safe**. Each `TenVad` instance maintains state in the native `vadHandle` pointer and should not be accessed concurrently from multiple threads. Applications requiring concurrent processing should create separate `TenVad` instances per thread.

**Sources:** Inferred from native library design and single-handle architecture [include/TenVad.java:24]()

---

## Memory Management

The `vadHandle` pointer references native memory allocated by `ten_vad_create()`. The `destroy()` method must be called to release this memory:

```java
// From TenVad.java:48-54
public void destroy() {
    if (vadHandle != null) {
        PointerByReference ref = new PointerByReference(vadHandle);
        CLib.INSTANCE.ten_vad_destroy(ref);
        vadHandle = null;
    }
}
```

The binding does **not** implement Java's `Closeable` interface or provide automatic cleanup via finalizers. Applications must explicitly call `destroy()` or risk native memory leaks. Consider using try-finally blocks or try-with-resources pattern with a custom wrapper if automatic cleanup is required.

**Sources:** [include/TenVad.java:48-54]()

---

