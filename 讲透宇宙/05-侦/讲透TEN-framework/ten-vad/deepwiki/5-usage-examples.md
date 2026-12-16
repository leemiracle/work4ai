<!-- source: DeepWiki mcp.deepwiki.com · repo TEN-framework/ten-vad · page 5 Usage Examples · fetched 2026-11-25 -->

# Usage Examples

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



This page provides an overview of common usage patterns and example structures across all supported programming languages and platforms. It demonstrates the core VAD lifecycle, data flow patterns, and integration approaches that apply regardless of the specific language binding being used.

For language-specific implementation details, see the sub-pages: [Python Examples](#5.1), [Java Examples](#5.2), [Go Examples](#5.3), [C Examples](#5.4), [JavaScript/Node.js Examples](#5.5), and [ONNX Runtime Examples](#5.6). For API reference documentation, see [API Reference](#4).

## Common Usage Patterns

All TEN VAD implementations follow a consistent three-phase lifecycle regardless of programming language or deployment method:

```mermaid
graph LR
    Create["Create Phase<br/>ten_vad_create()<br/>TenVad constructor"]
    Process["Process Phase<br/>ten_vad_process()<br/>TenVad.process()"]
    Destroy["Destroy Phase<br/>ten_vad_destroy()<br/>TenVad.destroy()"]
    
    Create --> Process
    Process --> Process
    Process --> Destroy
```

**Sources:** [README.md:304-719](), [include/ten_vad.py:12-137](), [include/TenVad.java:15-103]()

### Lifecycle Phases

The following table summarizes the purpose and key operations in each lifecycle phase:

| Phase | Purpose | Key Parameters | Operations |
|-------|---------|---------------|------------|
| **Create** | Initialize VAD instance with configuration | `hop_size` (160 or 256 samples)<br/>`threshold` (0.0-1.0) | Allocate internal state buffers<br/>Load model parameters<br/>Initialize processing pipeline |
| **Process** | Analyze audio frames for voice activity | Audio frame (`int16[]` of length `hop_size`) | Extract acoustic features<br/>Run inference<br/>Apply threshold<br/>Return probability and flag |
| **Destroy** | Release allocated resources | VAD instance handle | Free internal buffers<br/>Release model resources |

**Sources:** [README.md:104-228](), [include/ten_vad.py:77-136](), [include/TenVad.java:28-54]()

## Audio Processing Pipeline

The diagram below illustrates how audio data flows through TEN VAD from input to output, showing the key data transformations and decision points:

```mermaid
graph TD
    Input["Audio Input<br/>16kHz, 16-bit, Mono<br/>PCM samples"]
    Frame["Frame Buffer<br/>short[] or np.int16<br/>Length = hop_size"]
    API["API Call<br/>ten_vad_process()<br/>process()"]
    Engine["VAD Engine<br/>Feature extraction<br/>Model inference"]
    Threshold["Threshold Comparison<br/>probability >= threshold"]
    Output["Output Tuple<br/>(probability, flag)<br/>(float, int)"]
    
    Input --> Frame
    Frame --> API
    API --> Engine
    Engine --> Threshold
    Threshold --> Output
    
    Output -.->|"Loop"| Frame
```

**Sources:** [README.md:224-228](), [include/ten_vad.py:115-136](), [examples/TestTenVad.java:64-125]()

### Input Requirements

All implementations require audio data conforming to these specifications:

```mermaid
graph LR
    subgraph "Required Format"
        Rate["Sample Rate<br/>16000 Hz"]
        Bits["Bit Depth<br/>16-bit signed"]
        Channels["Channels<br/>Mono (1)"]
        Type["Data Type<br/>int16 / short"]
    end
    
    subgraph "Frame Configuration"
        HopSize["hop_size<br/>160 or 256 samples"]
        Duration["Duration<br/>10ms or 16ms"]
    end
    
    Rate --> HopSize
    Bits --> Type
    Channels --> HopSize
    Type --> Duration
```

**Sources:** [README.md:224-228](), [examples/TestTenVad.java:72-85]()

### Output Format

Each processed frame produces two values:

```mermaid
graph TB
    subgraph "VAD Output"
        Prob["probability<br/>float [0.0, 1.0]<br/>Confidence score"]
        Flag["flag<br/>int {0, 1}<br/>Binary decision"]
    end
    
    Prob -.->|"if probability >= threshold"| Flag
    
    subgraph "Interpretation"
        Voice["flag = 1<br/>Voice detected"]
        Silence["flag = 0<br/>Non-speech/silence"]
    end
    
    Flag --> Voice
    Flag --> Silence
```

**Sources:** [include/ten_vad.py:127-136](), [include/TenVad.java:63-73]()

## Deployment Methods

TEN VAD supports two primary deployment methods, each with different trade-offs:

### Prebuilt Library Method

Uses platform-specific compiled libraries for immediate integration:

```mermaid
graph TB
    subgraph "Prebuilt Libraries"
        Linux["lib/Linux/x64/<br/>libten_vad.so<br/>306 KB"]
        Windows["lib/Windows/x64/<br/>ten_vad.dll<br/>508 KB"]
        macOS["lib/macOS/<br/>ten_vad.framework<br/>731 KB"]
        Android["lib/Android/arm64-v8a/<br/>libten_vad.so<br/>532 KB"]
        iOS["lib/iOS/<br/>ten_vad.framework<br/>320 KB"]
        Web["lib/Web/<br/>ten_vad.wasm<br/>277 KB"]
    end
    
    subgraph "Language Bindings"
        PyLib["include/ten_vad.py<br/>ctypes wrapper"]
        JavaLib["include/TenVad.java<br/>JNA wrapper"]
        GoLib["examples/go-tenvad/<br/>CGo wrapper"]
        JSLib["include/ten_vad.js<br/>WASM loader"]
    end
    
    Linux --> PyLib
    Windows --> JavaLib
    macOS --> GoLib
    Web --> JSLib
```

**Sources:** [README.md:248-301](), [setup.py:20-26](), [include/ten_vad.py:20-72]()

### ONNX Runtime Method

Requires ONNX Runtime 1.17.1+ for maximum portability:

```mermaid
graph TB
    Model["src/onnx_model/<br/>silero_vad.onnx<br/>Model files"]
    Runtime["ONNX Runtime<br/>1.17.1+<br/>Inference engine"]
    Scripts["examples_onnx/<br/>build-and-deploy-*.sh<br/>Build scripts"]
    
    Model --> Scripts
    Runtime --> Scripts
    Scripts --> Demo["Demo Applications<br/>C++ and Python"]
```

**Sources:** [README.md:381-397](), [README.md:583-600]()

## Common Integration Patterns

### File Processing Pattern

Sequential processing of audio files is the most common usage pattern:

```mermaid
graph TB
    LoadFile["Load Audio File<br/>WAV, PCM, etc."]
    ValidateFormat["Validate Format<br/>16kHz, 16-bit, mono"]
    CreateVAD["Create VAD Instance<br/>hop_size=256, threshold=0.5"]
    ExtractFrame["Extract Frame<br/>samples[i:i+hop_size]"]
    ProcessFrame["Process Frame<br/>vad.process(frame)"]
    StoreResult["Store Result<br/>(probability, flag)"]
    CheckEnd{"More frames?"}
    DestroyVAD["Destroy VAD Instance"]
    SaveOutput["Save Results<br/>output.txt"]
    
    LoadFile --> ValidateFormat
    ValidateFormat --> CreateVAD
    CreateVAD --> ExtractFrame
    ExtractFrame --> ProcessFrame
    ProcessFrame --> StoreResult
    StoreResult --> CheckEnd
    CheckEnd -->|"Yes"| ExtractFrame
    CheckEnd -->|"No"| DestroyVAD
    DestroyVAD --> SaveOutput
```

**Sources:** [examples/TestTenVad.java:64-125](), [README.md:357-361]()

### Streaming/Real-Time Pattern

Continuous processing of incoming audio streams:

```mermaid
graph TB
    InitMic["Initialize Audio Source<br/>Microphone, network stream"]
    CreateVAD["Create VAD Instance<br/>Long-lived object"]
    WaitFrame["Wait for Audio Frame<br/>Blocking or async"]
    ProcessFrame["Process Frame<br/>vad.process(frame)"]
    HandleResult["Handle Result<br/>Trigger actions on detection"]
    CheckStop{"Continue?"}
    DestroyVAD["Destroy VAD Instance"]
    
    InitMic --> CreateVAD
    CreateVAD --> WaitFrame
    WaitFrame --> ProcessFrame
    ProcessFrame --> HandleResult
    HandleResult --> CheckStop
    CheckStop -->|"Yes"| WaitFrame
    CheckStop -->|"No"| DestroyVAD
```

**Sources:** [examples/TestTenVad.java:140-183](), [README.md:134-138]()

## Example Code Structure Mapping

The following diagram maps conceptual components to actual code files in the repository:

```mermaid
graph TB
    subgraph "Python Examples"
        PyTest["examples/test.py<br/>File processing demo"]
        PyModule["include/ten_vad.py<br/>TenVad class"]
        PySetup["setup.py<br/>Package builder"]
    end
    
    subgraph "Java Examples"
        JavaTest["examples/TestTenVad.java<br/>TestTenVad.main()<br/>processAudioFile()"]
        JavaInterface["include/TenVad.java<br/>TenVad class<br/>VadResult class"]
    end
    
    subgraph "JavaScript Examples"
        JSNode["examples/test_node.js<br/>Node.js demo"]
        JSBrowser["examples/test_browser.html<br/>Browser demo"]
        JSModule["include/ten_vad.js<br/>TenVAD class"]
    end
    
    subgraph "Go Examples"
        GoMain["examples/go-tenvad/main.go<br/>Main function"]
        GoWrapper["examples/go-tenvad/tenvad.go<br/>Vad struct"]
    end
    
    subgraph "C Examples"
        CMain["examples/main.c<br/>main() function"]
        CHeader["include/ten_vad.h<br/>C API declarations"]
        CBuild["examples/build-and-deploy-*.sh<br/>Build scripts"]
    end
    
    subgraph "ONNX Examples"
        OnnxCpp["examples_onnx/main.cpp<br/>C++ demo"]
        OnnxPy["examples_onnx/python/test.py<br/>Python ONNX demo"]
        OnnxBuild["examples_onnx/build-and-deploy-*.sh<br/>ONNX build scripts"]
    end
```

**Sources:** [README.md:304-719](), [examples/TestTenVad.java:1-185](), [include/TenVad.java:1-103]()

## Installation and Setup Patterns

Different languages use different package management and library loading mechanisms:

| Language | Installation Method | Library Loading | Configuration |
|----------|-------------------|-----------------|---------------|
| **Python** | `pip install ten_vad`<br/>or `git clone` | Automatic via `ctypes`<br/>Platform detection in `__init__` | [include/ten_vad.py:20-72]() |
| **Java** | Manual JAR + native libs<br/>JNA dependency | Runtime via `getLibPath()`<br/>Native.load() | [include/TenVad.java:75-102]() |
| **Go** | `go build` with CGo<br/>`LD_LIBRARY_PATH` setup | Build-time linking<br/>CGo directives | [README.md:508-520]() |
| **JavaScript** | Include WASM module<br/>npm or CDN | Async WASM instantiation<br/>Module.onRuntimeInitialized | [README.md:400-418]() |
| **C/C++** | Link prebuilt library<br/>or build with CMake | Platform linker<br/>LD_LIBRARY_PATH/DYLD | [README.md:525-556]() |

**Sources:** [setup.py:1-52](), [include/ten_vad.py:12-95](), [include/TenVad.java:15-103]()

## Parameter Configuration

Common configurable parameters across all implementations:

### Hop Size Selection

```mermaid
graph LR
    subgraph "Supported Values"
        H160["hop_size = 160<br/>10ms frames<br/>Lower latency"]
        H256["hop_size = 256<br/>16ms frames<br/>Better accuracy"]
    end
    
    subgraph "Trade-offs"
        Latency["Response Latency"]
        Accuracy["Detection Accuracy"]
        CPU["CPU Usage"]
    end
    
    H160 -.->|"Lower"| Latency
    H256 -.->|"Higher"| Accuracy
    H160 -.->|"Higher"| CPU
```

**Sources:** [README.md:224-228](), [examples/TestTenVad.java:28-29]()

### Threshold Tuning

The `threshold` parameter (range 0.0-1.0) controls the sensitivity-specificity trade-off:

| Threshold Value | Effect | Use Case |
|----------------|--------|----------|
| **< 0.5** | Higher sensitivity<br/>More voice detection<br/>More false positives | Ensuring no speech is missed<br/>Transcription applications |
| **0.5** (default) | Balanced<br/>Standard precision-recall | General-purpose VAD<br/>Most applications |
| **> 0.5** | Higher specificity<br/>Fewer false positives<br/>May miss some speech | Noise-robust detection<br/>Low false alarm requirement |

**Sources:** [README.md:120-121](), [examples/TestTenVad.java:29]()

## Testing and Validation

The repository provides testing infrastructure across platforms:

```mermaid
graph TB
    subgraph "CI Testing"
        GHA[".github/workflows/<br/>test-platforms.yml<br/>GitHub Actions"]
        Matrix["Test Matrix<br/>Ubuntu + macOS<br/>Python 3.9-3.12"]
    end
    
    subgraph "Example Applications"
        TestFiles["examples/<br/>Language-specific tests<br/>test.py, TestTenVad.java, etc."]
        SampleAudio["examples/s0724-s0730.wav<br/>Test audio file"]
    end
    
    subgraph "Performance Evaluation"
        PRScript["examples/plot_pr_curves.py<br/>Benchmark tool"]
        TestSet["testset/<br/>TEN-VAD-TestSet<br/>Annotated audio"]
    end
    
    GHA --> Matrix
    Matrix --> TestFiles
    TestFiles --> SampleAudio
    PRScript --> TestSet
```

**Sources:** [.github/workflows/test-platforms.yml:1-70](), [README.md:123-131]()

## Error Handling Patterns

All implementations follow consistent error handling approaches:

```mermaid
graph TD
    CreateCall["VAD Creation Call<br/>ten_vad_create()"]
    CreateCheck{"Return == 0?"}
    CreateError["Error:<br/>Creation failed"]
    ProcessCall["Process Call<br/>ten_vad_process()"]
    ValidateInput{"Input valid?"}
    InputError["Error:<br/>Invalid audio format<br/>Wrong frame size"]
    ProcessOK["Process frame"]
    DestroyCall["Destroy Call<br/>ten_vad_destroy()"]
    
    CreateCall --> CreateCheck
    CreateCheck -->|"No"| CreateError
    CreateCheck -->|"Yes"| ProcessCall
    ProcessCall --> ValidateInput
    ValidateInput -->|"No"| InputError
    ValidateInput -->|"Yes"| ProcessOK
    ProcessOK --> DestroyCall
```

**Sources:** [include/ten_vad.py:97-113](), [include/TenVad.java:28-54](), [examples/TestTenVad.java:42-58]()

### Common Error Conditions

| Error Type | C Return Code | Language Exception | Typical Cause |
|-----------|---------------|-------------------|---------------|
| Creation failure | Non-zero from `ten_vad_create()` | RuntimeException / AssertionError | Invalid parameters<br/>Memory allocation failure |
| Invalid input | AssertionError / IllegalArgumentException | ValueError / IllegalArgumentException | Wrong frame size<br/>Wrong data type<br/>Wrong sample rate |
| Processing failure | Non-zero from `ten_vad_process()` | RuntimeException | Corrupted VAD state |
| Library not found | - | FileNotFoundError / UnsatisfiedLinkError | Missing native library<br/>Wrong library path |

**Sources:** [include/ten_vad.py:98-105](), [include/TenVad.java:32-44](), [examples/TestTenVad.java:72-85]()

## Performance Considerations

Key performance characteristics to consider when choosing implementation approaches:

### Real-Time Factor (RTF) by Platform

```mermaid
graph TB
    subgraph "Desktop Platforms"
        LinuxRTF["Linux x64<br/>RTF: 0.0086-0.0150<br/>Library: 306 KB"]
        WindowsRTF["Windows x64<br/>RTF: 0.0150<br/>Library: 508 KB"]
        macOSRTF["macOS M1<br/>RTF: 0.0160<br/>Library: 731 KB"]
    end
    
    subgraph "Mobile Platforms"
        AndroidRTF["Android ARM<br/>RTF: 0.0490-0.0570<br/>Library: 373-532 KB"]
        iOSRTF["iOS A11<br/>RTF: 0.0050<br/>Library: 320 KB"]
    end
    
    subgraph "Web Platform"
        WebRTF["Web WASM<br/>RTF: 0.010<br/>Library: 277 KB"]
    end
```

**Sources:** [README.md:142-215]()

### Memory and CPU Usage

All implementations maintain minimal memory footprint:
- **Library sizes:** 277 KB (WASM) to 731 KB (macOS)
- **Runtime memory:** Proportional to `hop_size` (typically < 10 KB working memory)
- **CPU usage:** RTF < 0.06 on all platforms (processes faster than real-time)

**Sources:** [README.md:142-215]()

---

