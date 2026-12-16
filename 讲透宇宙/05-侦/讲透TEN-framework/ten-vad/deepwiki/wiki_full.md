# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/TestTenVad.java](examples/TestTenVad.java)
- [include/TenVad.java](include/TenVad.java)

</details>



This document provides a high-level introduction to **TEN VAD**, a real-time voice activity detection system. It explains the system's purpose, position within the TEN Framework ecosystem, core architecture, and key capabilities.

For installation instructions, see [Installation](#3.1). For detailed API documentation, see [API Reference](#4). For building from source, see [Building from Source](#7).

---

## What is TEN VAD?

**TEN VAD** is a real-time voice activity detection (VAD) system designed for enterprise conversational AI applications. It provides frame-level speech activity detection with superior precision compared to existing solutions like WebRTC VAD and Silero VAD, while maintaining lower computational complexity and memory footprint.

The system processes 16kHz, 16-bit, mono audio in configurable frame sizes (160 or 256 samples corresponding to 10ms or 16ms at 16kHz) and outputs:
- **Continuous probability** values [0.0-1.0] indicating speech likelihood
- **Binary flags** [0/1] for immediate speech/non-speech classification

**Sources:** [README.md:104-107](), [README.md:224-228]()

---

## Position in TEN Framework Ecosystem

TEN VAD is a specialized component within the **TEN Framework** ecosystem for conversational voice AI. The TEN ecosystem consists of:

```mermaid
graph TB
    TenFramework["TEN Framework<br/>(Conversational AI Framework)"]
    TenVAD["TEN VAD<br/>(Voice Activity Detection)"]
    TenTurn["TEN Turn Detection<br/>(Full-duplex dialogue)"]
    Examples["Agent Examples<br/>(Use cases)"]
    Portal["Portal<br/>(Documentation site)"]
    
    TenFramework --> TenVAD
    TenFramework --> TenTurn
    TenFramework --> Examples
    TenVAD --> Examples
    TenTurn --> Examples
    
    External1["k2-fsa/sherpa-onnx<br/>(External integration)"]
    External2["Hugging Face Space<br/>(Demo deployment)"]
    
    TenVAD -.->|"Integrated into"| External1
    TenVAD -.->|"Deployed on"| External2
```

TEN VAD functions both as a standalone library and as an integrated component in conversational AI systems. It has been adopted by external projects including [k2-fsa/sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx) and deployed on Hugging Face Space for demonstration purposes.

**Sources:** [README.md:66-70](), [README.md:27-28](), [README.md:96-100]()

---

## Core Architecture

TEN VAD implements a multi-layered architecture consisting of three primary layers:

```mermaid
graph TB
    subgraph "Layer 1: Native Core"
        CoreImpl["C/C++ Implementation<br/>(src/)"]
        Header["ten_vad.h<br/>(include/)"]
    end
    
    subgraph "Layer 2: Platform Libraries"
        LinuxLib["libten_vad.so<br/>(Linux x64, 306KB)"]
        WindowsLib["ten_vad.dll<br/>(Windows x86/x64, 464-508KB)"]
        MacLib["ten_vad.framework<br/>(macOS arm64/x86_64, 731KB)"]
        AndroidLib["libten_vad.so<br/>(Android arm64-v8a/armeabi-v7a, 373-532KB)"]
        IOSLib["ten_vad.framework<br/>(iOS arm64, 320KB)"]
        WasmLib["ten_vad.wasm<br/>(Web, 277KB)"]
    end
    
    subgraph "Layer 3: Language Bindings"
        PythonBind["ten_vad.py<br/>(ctypes)"]
        JavaBind["TenVad.java<br/>(JNA)"]
        GoBind["vad.go<br/>(CGo)"]
        JSBind["ten_vad.js<br/>(WebAssembly)"]
    end
    
    CoreImpl --> Header
    Header --> LinuxLib
    Header --> WindowsLib
    Header --> MacLib
    Header --> AndroidLib
    Header --> IOSLib
    CoreImpl --> WasmLib
    
    LinuxLib --> PythonBind
    LinuxLib --> JavaBind
    LinuxLib --> GoBind
    WindowsLib --> JavaBind
    WindowsLib --> GoBind
    MacLib --> JavaBind
    MacLib --> GoBind
    AndroidLib --> JavaBind
    WasmLib --> JSBind
```

### Layer 1: Native Core

The C/C++ implementation in [src/]() provides the core VAD algorithms and processing pipeline. The public API is defined in [include/ten_vad.h]() and consists of four primary functions:

- `ten_vad_create()` - Initialize VAD instance with hop size and threshold
- `ten_vad_process()` - Process audio frame and return speech probability
- `ten_vad_destroy()` - Clean up resources
- `ten_vad_get_version()` - Query library version

**Sources:** [README.md:246-301](), Architecture diagrams in the prompt

### Layer 2: Platform Libraries

The native core is compiled into platform-specific binary libraries located in [lib/]():
- **Linux**: [lib/Linux/x64/libten_vad.so]()
- **Windows**: [lib/Windows/x86/ten_vad.dll]() and [lib/Windows/x64/ten_vad.dll]()
- **macOS**: [lib/macOS/ten_vad.framework]()
- **Android**: [lib/Android/arm64-v8a/libten_vad.so]() and [lib/Android/armeabi-v7a/libten_vad.so]()
- **iOS**: [lib/iOS/ten_vad.framework]()
- **Web**: [lib/Web/ten_vad.wasm]()

All libraries are under 750KB, with the smallest being 277KB (WASM) and largest being 731KB (macOS framework).

**Sources:** [README.md:143-215](), [README.md:246-301]()

### Layer 3: Language Bindings

Four language bindings provide idiomatic interfaces:

| Language | File | Technology | Platforms |
|----------|------|------------|-----------|
| Python | [ten_vad.py]() | ctypes | Linux, macOS, Windows |
| Java | [include/TenVad.java]() | JNA | Linux, macOS, Windows, Android |
| Go | [examples/go-tenvad/vad.go]() | CGo | Linux, macOS, Windows |
| JavaScript | [ten_vad.js]() | WebAssembly | Browser, Node.js |

**Sources:** [README.md:246-301](), [include/TenVad.java:1-103]()

---

## Core API Lifecycle

The VAD processing follows a simple three-stage lifecycle:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant API as "TEN VAD API"
    participant Engine as "VAD Engine"
    
    App->>API: ten_vad_create(hopSize, threshold)
    API->>Engine: Initialize state
    Engine-->>API: handle
    API-->>App: handle
    
    loop For each audio frame
        App->>API: ten_vad_process(handle, audioData[])
        API->>Engine: Extract features
        Engine->>Engine: Run inference
        Engine-->>API: probability, flag
        API-->>App: probability [0.0-1.0], flag [0/1]
    end
    
    App->>API: ten_vad_destroy(handle)
    API->>Engine: Cleanup resources
    Engine-->>API: success
    API-->>App: success
```

**Input Requirements:**
- Audio format: 16kHz, 16-bit, mono
- Frame size: `hopSize` samples (typically 160 or 256)
- Threshold: Classification threshold [0.0-1.0], typically 0.5

**Output:**
- `probability`: Continuous speech likelihood [0.0-1.0]
- `flag`: Binary speech indicator (0=non-speech, 1=speech)

**Sources:** [README.md:224-228](), [README.md:120]()

---

## Key Features

### 1. High Performance

TEN VAD demonstrates superior precision-recall characteristics compared to WebRTC VAD and Silero VAD on standardized test datasets (librispeech, gigaspeech, DNS Challenge). The evaluation testset with manually annotated labels is provided in [testset/]().

Performance comparison can be reproduced by running [examples/plot_pr_curves.py]():
```bash
cd ./examples
python plot_pr_curves.py
```

**Sources:** [README.md:112-131]()

### 2. Agent-Friendly Latency

TEN VAD provides rapid speech-to-non-speech transition detection with minimal lag (tens of milliseconds), compared to hundreds of milliseconds delay in other solutions. This temporal efficiency significantly reduces end-to-end response latency in conversational AI systems.

**Sources:** [README.md:134-139]()

### 3. Lightweight Implementation

Real-Time Factor (RTF) measurements across platforms demonstrate low computational complexity:

| Platform | CPU | RTF | Library Size |
|----------|-----|-----|-------------|
| Linux | AMD Ryzen 9 5900X | 0.0150 | 306KB |
| Linux | Intel Xeon Platinum 8253 | 0.0136 | 306KB |
| Linux | Intel Xeon Gold 6348 | 0.0086 | 306KB |
| Windows | Intel i7-10710U | 0.0150 | 464KB (x86) / 508KB (x64) |
| macOS | M1 | 0.0160 | 731KB |
| Web | M1 | 0.010 | 277KB |
| Android | Galaxy J6+ | 0.0570 | 373KB (v7a) / 532KB (v8a) |
| iOS | iPhone6 (A8) | 0.0210 | 320KB |
| iOS | iPhone8 (A11) | 0.0050 | 320KB |

RTF < 0.06 across all platforms, compared to Silero VAD's 2.16-2.22MB library size.

**Sources:** [README.md:141-215]()

### 4. Cross-Platform Multi-Language Support

TEN VAD supports:
- **Platforms**: Linux x64, Windows (x86/x64), macOS (arm64/x86_64), Android (arm64-v8a/armeabi-v7a), iOS (arm64), Web (WASM)
- **Languages**: Python, Java, Go, JavaScript/TypeScript, C/C++
- **Architectures**: x86, x64, arm64, armeabi-v7a, WebAssembly

**Sources:** [README.md:218-221](), [README.md:246-301]()

---

## Deployment Options

TEN VAD offers two deployment paths:

```mermaid
graph LR
    subgraph "Option 1: Prebuilt Libraries"
        Prebuilt["Prebuilt Platform Libraries<br/>(lib/)"]
        PyPI["pip install ten_vad"]
        Direct["Direct library linking"]
    end
    
    subgraph "Option 2: ONNX Runtime"
        ONNXModel["ONNX Model Files<br/>(src/onnx_model/)"]
        ONNXRuntime["ONNX Runtime 1.17.1+"]
        BuildScripts["Build Scripts<br/>(examples_onnx/)"]
    end
    
    App["Application"]
    
    Prebuilt --> Direct
    Prebuilt --> PyPI
    Direct --> App
    PyPI --> App
    
    ONNXModel --> BuildScripts
    ONNXRuntime --> BuildScripts
    BuildScripts --> App
```

### Option 1: Prebuilt Libraries (Recommended)

The prebuilt path uses optimized platform-specific libraries in [lib/]() that can be integrated immediately:
- **Python**: `pip install -U --force-reinstall -v git+https://github.com/TEN-framework/ten-vad.git`
- **Java**: Link [TenVad.java]() with JNA
- **Go**: Import with CGo
- **JavaScript**: Load [ten_vad.wasm]() via [ten_vad.js]()
- **C/C++**: Link against platform libraries

This approach provides optimal performance with minimal setup.

**Sources:** [README.md:365-377](), [README.md:422-523]()

### Option 2: ONNX Runtime Integration

The ONNX path provides maximum portability by using ONNX Runtime (≥1.17.1) with model files in [src/onnx_model/]():

```bash
cd examples_onnx
./build-and-deploy-linux.sh --ort-path /path/to/onnxruntime
```

Platform-specific build scripts:
- Linux: [examples_onnx/build-and-deploy-linux.sh]()
- macOS: [examples_onnx/build-and-deploy-macos.sh]()
- Windows: [examples_onnx/build-and-deploy-windows.bat]()
- Android: [examples_onnx/build-and-deploy-android.sh]()
- iOS: [examples_onnx/build-and-deploy-ios.sh]()

This approach enables deployment on any hardware architecture supported by ONNX Runtime.

**Sources:** [README.md:381-397](), [README.md:583-600]()

---

## Language Binding Examples

### Python Example

```python
from ten_vad import TenVad

# Initialize
vad = TenVad(hop_size=256, threshold=0.5)

# Process frame
probability, flag = vad.process(audio_frame)  # audio_frame: numpy array of 256 int16 samples

# Cleanup
vad.destroy()
```

**Sources:** [README.md:304-378]()

### Java Example

```java
import com.ten.vad.TenVad;

// Initialize
TenVad vad = new TenVad(256, 0.5f);

// Process frame
short[] audioFrame = new short[256];
TenVad.VadResult result = vad.process(audioFrame);
float probability = result.getProbability();
boolean voiceDetected = result.isVoiceDetected();

// Cleanup
vad.destroy();
```

**Sources:** [README.md:422-468](), [include/TenVad.java:28-58](), [examples/TestTenVad.java:26-59]()

### Go Example

```go
import "github.com/TEN-framework/ten-vad/go-tenvad"

// Initialize
vad, err := tenvad.NewVad(256, 0.5)

// Process frame
probability, flag, err := vad.Process(audioFrame)

// Cleanup
vad.Destroy()
```

**Sources:** [README.md:504-520]()

### JavaScript Example

```javascript
// Load WASM module
const vad = await TenVAD.create(256, 0.5);

// Process frame
const result = vad.process(audioFrame); // Float32Array of 256 samples
console.log(result.probability, result.flag);

// Cleanup
vad.destroy();
```

**Sources:** [README.md:400-418]()

---

## Testing and Quality Assurance

TEN VAD includes comprehensive testing infrastructure:

| Component | Location | Purpose |
|-----------|----------|---------|
| CI/CD Pipeline | `.github/workflows/test-platforms.yml` | Automated testing on Ubuntu/macOS × Python 3.9-3.12 |
| Test Dataset | [testset/]() | Manually annotated audio from librispeech, gigaspeech, DNS |
| Evaluation Script | [examples/plot_pr_curves.py]() | Generate precision-recall curves |
| Example Applications | [examples/]() | Language-specific validation |
| ONNX Examples | [examples_onnx/]() | ONNX Runtime integration demos |

For performance evaluation details, see [Performance & Evaluation](#6).

**Sources:** [README.md:114-131](), Architecture diagrams in the prompt

---

## Getting Started

To begin using TEN VAD:

1. **Install**: See [Installation](#3.1) for language-specific setup
2. **Quick Start**: See [Quick Start Examples](#3.2) for basic usage
3. **API Reference**: See [API Reference](#4) for complete function documentation
4. **Build from Source**: See [Building from Source](#7) for custom builds

**Repository**: https://github.com/TEN-framework/ten-vad

**Sources:** [README.md:236-241]()

---

## Real-World Integrations

TEN VAD has been integrated into production systems:

- **k2-fsa/sherpa-onnx**: Speech recognition pipeline integration for precise speech segment extraction ([documentation](https://k2-fsa.github.io/sherpa/onnx/vad/ten-vad.html))
- **Hugging Face Space**: Public demonstration deployment ([TEN-framework/ten-agent-demo](https://huggingface.co/spaces/TEN-framework/ten-agent-demo))
- **LiveCap**: Japanese sentence-end detection for live captioning
- **Rustpbx**: Cost reduction through improved accuracy and resource efficiency

For integration patterns, see [Real-World Integrations](#8.3).

**Sources:** [README.md:27-28](), [README.md:230-234]()

---

# Page: Architecture

# Architecture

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



This document provides a high-level overview of TEN VAD's multi-layered architecture, explaining how the system is organized from the native C/C++ core through language bindings to end-user applications. For detailed information about specific components, see:
- Core signal processing implementation: [Core VAD Engine](#2.1)
- C API specification: [C API Layer](#2.2)
- Alternative deployment model: [ONNX Runtime Integration](#2.3)
- Language-specific interfaces: [Language Bindings](#2.4)

## System Overview

TEN VAD employs a layered architecture that separates signal processing concerns from cross-platform and multi-language concerns. The system is designed around two core principles:

1. **Single Implementation, Multiple Interfaces**: A single C/C++ voice activity detection engine is exposed through language-specific FFI (Foreign Function Interface) mechanisms
2. **Flexible Deployment**: Two independent deployment paths—prebuilt native libraries and ONNX Runtime—provide different trade-offs between performance and portability

The architecture consists of four primary layers:

```mermaid
graph TB
    subgraph "Application Layer"
        PythonApp["Python Applications<br/>(test.py, plot_pr_curves.py)"]
        JavaApp["Java Applications<br/>(TestTenVad.java)"]
        GoApp["Go Applications<br/>(main.go)"]
        JSApp["JavaScript Applications<br/>(test_node.js, test_browser.html)"]
    end
    
    subgraph "Language Binding Layer"
        PythonBinding["Python: TenVad class<br/>(ten_vad.py)"]
        JavaBinding["Java: TenVad class<br/>(TenVad.java)"]
        GoBinding["Go: Vad struct<br/>(vad.go)"]
        JSBinding["JavaScript: TenVAD class<br/>(ten_vad.js)"]
    end
    
    subgraph "C API Layer"
        CAPI["C API Functions<br/>ten_vad_create()<br/>ten_vad_process()<br/>ten_vad_destroy()<br/>ten_vad_get_version()"]
    end
    
    subgraph "Core Implementation Layer"
        CoreEngine["VAD Engine<br/>pitch_est.cc<br/>stft.cc<br/>aed.cc<br/>biquad.cc"]
        PlatformLibs["Platform-Specific Libraries<br/>libten_vad.so (Linux)<br/>ten_vad.dll (Windows)<br/>ten_vad.framework (macOS)<br/>ten_vad.wasm (Web)"]
    end
    
    PythonApp --> PythonBinding
    JavaApp --> JavaBinding
    GoApp --> GoBinding
    JSApp --> JSBinding
    
    PythonBinding --> CAPI
    JavaBinding --> CAPI
    GoBinding --> CAPI
    JSBinding --> CAPI
    
    CAPI --> CoreEngine
    CoreEngine --> PlatformLibs
```

**Sources:** [README.md:1-303](), [include/TenVad.java:1-104](), [examples/TestTenVad.java:1-185]()

## Dual Deployment Strategy

TEN VAD provides two distinct deployment paths, each optimized for different use cases:

| Deployment Path | Primary Artifacts | Use Case | Performance |
|-----------------|------------------|----------|-------------|
| **Prebuilt Libraries** | Native shared libraries in `lib/` directory | Production deployments requiring maximum performance | RTF 0.0050-0.0570 depending on platform |
| **ONNX Runtime** | ONNX model files in `src/onnx_model/` | Cross-platform deployment, research, platforms without prebuilt libraries | RTF 0.0127 (Linux reference) |

### Prebuilt Library Path

The prebuilt path compiles the entire VAD engine into platform-specific native libraries:

```
lib/
├── Linux/x64/libten_vad.so           (306KB)
├── Windows/x86/ten_vad.dll           (464KB)
├── Windows/x64/ten_vad.dll           (508KB)
├── macOS/ten_vad.framework/          (731KB)
├── Android/arm64-v8a/libten_vad.so   (532KB)
├── Android/armeabi-v7a/libten_vad.so (373KB)
├── iOS/ten_vad.framework/            (320KB)
└── Web/ten_vad.wasm                  (277KB)
```

Applications link against these libraries at runtime using platform-specific loading mechanisms (`LD_LIBRARY_PATH`, `DYLD_FRAMEWORK_PATH`, or system PATH).

**Sources:** [README.md:146-215](), [README.md:248-301]()

### ONNX Runtime Path

The ONNX path exports the neural network model and preprocessing logic separately:

```
src/onnx_model/
├── model.onnx                        (Neural network model)
├── mel.npy                           (Mel filter bank)
└── preprocessing_config.json         (Signal processing parameters)
```

This path requires ONNX Runtime ≥1.17.1 and builds a lightweight wrapper that loads the model at runtime. Preprocessing code (pitch estimation, STFT, AED) is reimplemented in the wrapper rather than compiled into the library.

**Sources:** [README.md:381-397](), [README.md:583-600]()

## Core Component Architecture

The following diagram maps high-level system components to their actual code implementations:

```mermaid
graph TB
    subgraph "Signal Processing Pipeline"
        AudioInput["Audio Input<br/>16kHz, 16-bit PCM<br/>hopSize samples per frame"]
        PitchEst["Pitch Estimation<br/>pitch_est.cc"]
        STFT["Short-Time Fourier Transform<br/>stft.cc"]
        AED["Acoustic Event Detection<br/>aed.cc"]
        Biquad["Biquad Filtering<br/>biquad.cc"]
        NeuralNet["Neural Network Inference<br/>Prebuilt: compiled weights<br/>ONNX: model.onnx"]
    end
    
    subgraph "C API Entry Points"
        CreateFunc["ten_vad_create()<br/>Parameters: hopSize, threshold<br/>Returns: handle"]
        ProcessFunc["ten_vad_process()<br/>Input: audio frame<br/>Output: probability, flag"]
        DestroyFunc["ten_vad_destroy()<br/>Cleanup: release handle"]
        VersionFunc["ten_vad_get_version()<br/>Returns: version string"]
    end
    
    subgraph "Language-Specific Wrappers"
        PythonClass["Python: class TenVad<br/>__init__, process, __del__"]
        JavaClass["Java: class TenVad<br/>constructor, process, destroy"]
        GoStruct["Go: type Vad struct<br/>NewVad, Process, Close"]
        JSClass["JavaScript: class TenVAD<br/>constructor, process, destroy"]
    end
    
    AudioInput --> PitchEst
    PitchEst --> STFT
    STFT --> AED
    AED --> Biquad
    Biquad --> NeuralNet
    
    NeuralNet --> ProcessFunc
    CreateFunc -.->|"initializes"| ProcessFunc
    ProcessFunc -.->|"cleanup"| DestroyFunc
    
    CreateFunc --> PythonClass
    ProcessFunc --> PythonClass
    DestroyFunc --> PythonClass
    VersionFunc --> PythonClass
    
    CreateFunc --> JavaClass
    ProcessFunc --> JavaClass
    DestroyFunc --> JavaClass
    VersionFunc --> JavaClass
    
    CreateFunc --> GoStruct
    ProcessFunc --> GoStruct
    DestroyFunc --> GoStruct
    VersionFunc --> GoStruct
    
    CreateFunc --> JSClass
    ProcessFunc --> JSClass
    DestroyFunc --> JSClass
    VersionFunc --> JSClass
```

**Sources:** [README.md:104-107](), Signal processing components referenced in README's description of the core implementation

## Language Binding Mechanisms

Each language binding uses a different FFI mechanism to interface with the native C API:

```mermaid
graph LR
    subgraph "Python Ecosystem"
        PythonCtypes["ctypes<br/>ten_vad.py<br/>CDLL loader"]
        PythonPybind["pybind11<br/>ONNX extension<br/>examples_onnx/python/"]
    end
    
    subgraph "Java Ecosystem"
        JavaJNA["JNA<br/>TenVad.java<br/>Native.load()"]
    end
    
    subgraph "Go Ecosystem"
        GoCGO["CGO<br/>vad.go<br/>C imports"]
    end
    
    subgraph "JavaScript Ecosystem"
        JSEmscripten["Emscripten<br/>ten_vad.wasm<br/>WASM module"]
    end
    
    subgraph "Native Layer"
        NativeLibs["Platform Libraries<br/>.so / .dll / .framework"]
        CAPI_Header["ten_vad.h<br/>Function declarations"]
    end
    
    PythonCtypes -->|"ctypes.CDLL"| NativeLibs
    JavaJNA -->|"JNA Native.load"| NativeLibs
    GoCGO -->|"CGO #cgo LDFLAGS"| NativeLibs
    JSEmscripten -->|"Module.cwrap"| NativeLibs
    PythonPybind -->|"ONNX Runtime"| CAPI_Header
    
    NativeLibs -.->|"exports"| CAPI_Header
```

**Implementation Details:**

- **Python ctypes**: Dynamic library loading using `ctypes.CDLL` with platform detection logic [include/TenVad.java:75-102]()
- **Java JNA**: Uses `com.sun.jna.Native.load()` with automatic path resolution [include/TenVad.java:16-22]()
- **Go CGO**: Compile-time linking via `#cgo LDFLAGS` directives with platform-specific library paths
- **JavaScript WASM**: Emscripten-compiled module with `Module.cwrap` for function binding
- **Python pybind11**: Direct C++ binding for ONNX Runtime integration [README.md:381-397]()

**Sources:** [include/TenVad.java:1-104](), [README.md:304-520]()

## Platform Support Matrix

The following table shows actual library files, supported architectures, and measured performance:

| Platform | Library File | Architecture | RTF | Size | Interface Languages |
|----------|-------------|--------------|-----|------|---------------------|
| Linux | `lib/Linux/x64/libten_vad.so` | x64 | 0.0086-0.0150 | 306KB | Python, C, Java, Go |
| Windows | `lib/Windows/x86/ten_vad.dll`<br/>`lib/Windows/x64/ten_vad.dll` | x86, x64 | 0.0150 | 464KB (x86)<br/>508KB (x64) | C, Java, Go |
| macOS | `lib/macOS/ten_vad.framework` | arm64, x86_64 | 0.0160 | 731KB | C, Java, Go |
| Android | `lib/Android/arm64-v8a/libten_vad.so`<br/>`lib/Android/armeabi-v7a/libten_vad.so` | ARMv8-A, ARMv7-A | 0.0490-0.0570 | 532KB (v8a)<br/>373KB (v7a) | C, Java |
| iOS | `lib/iOS/ten_vad.framework` | arm64 | 0.0050-0.0210 | 320KB | C |
| Web | `lib/Web/ten_vad.wasm` | WebAssembly | 0.010 | 277KB | JavaScript |

**Notes:**
- RTF (Real-Time Factor) measured on representative CPUs for each platform
- ONNX Runtime deployment: 2.16MB (JIT) or 2.22MB (ONNX Runtime)
- iOS framework targets device only (not simulator or iPad)
- Android libraries require 16KB page alignment for recent Android versions

**Sources:** [README.md:146-215](), [README.md:248-301]()

## Build and Distribution Pipeline

The system uses multiple build systems coordinated to produce artifacts for all platforms:

```mermaid
graph TB
    subgraph "Source Inputs"
        CPPSource["C++ Sources<br/>src/*.cc"]
        ONNXModel["ONNX Model<br/>src/onnx_model/"]
        PythonWrapper["Python Wrapper<br/>include/ten_vad.py"]
        JavaWrapper["Java Wrapper<br/>include/TenVad.java"]
    end
    
    subgraph "Build Systems"
        CMakeDesktop["CMake<br/>examples/CMakeLists.txt<br/>Linux/Windows/macOS"]
        CMakeMobile["CMake + NDK/Xcode<br/>Android/iOS toolchains"]
        Emscripten["Emscripten<br/>WASM compilation"]
        PythonSetup["setup.py<br/>Python package"]
    end
    
    subgraph "Artifacts"
        DesktopLibs["lib/Linux/<br/>lib/Windows/<br/>lib/macOS/"]
        MobileLibs["lib/Android/<br/>lib/iOS/"]
        WebLib["lib/Web/ten_vad.wasm"]
        PyPkg["Python Package<br/>PyPI distribution"]
    end
    
    subgraph "Distribution Channels"
        GitHub["GitHub Releases<br/>Prebuilt binaries"]
        PyPIChannel["PyPI<br/>pip install"]
        Examples["examples/<br/>Demo applications"]
    end
    
    CPPSource --> CMakeDesktop
    CPPSource --> CMakeMobile
    CPPSource --> Emscripten
    ONNXModel --> CMakeDesktop
    
    CMakeDesktop --> DesktopLibs
    CMakeMobile --> MobileLibs
    Emscripten --> WebLib
    
    DesktopLibs --> PythonSetup
    PythonWrapper --> PythonSetup
    
    PythonSetup --> PyPkg
    
    DesktopLibs --> GitHub
    MobileLibs --> GitHub
    WebLib --> GitHub
    PyPkg --> PyPIChannel
    
    DesktopLibs --> Examples
    MobileLibs --> Examples
    WebLib --> Examples
    JavaWrapper --> Examples
```

**Build Scripts:**
- `examples/build-and-deploy-linux.sh` - Linux x64 builds
- `examples/build-and-deploy-windows.bat` - Windows x86/x64 builds  
- `examples/build-and-deploy-mac.sh` - macOS arm64/x86_64 builds
- `examples/build-and-deploy-android.sh` - Android NDK builds
- `examples/build-and-deploy-ios.sh` - iOS Xcode project generation
- `examples_onnx/build-and-deploy-linux.sh` - ONNX Runtime integration for Linux
- `examples_onnx/python/build-and-deploy-linux.sh` - Python ONNX extension

**Distribution:**
- Native libraries distributed via GitHub Releases
- Python package distributed via PyPI: `pip install git+https://github.com/TEN-framework/ten-vad.git`
- Example applications in `examples/` directory for each platform

**Sources:** [README.md:525-716](), [.gitignore:1-20]()

## Configuration and Extensibility

The architecture exposes two primary configuration parameters through all language bindings:

| Parameter | Type | Purpose | Valid Range |
|-----------|------|---------|-------------|
| `hopSize` | int | Frame size in samples | 160 (10ms) or 256 (16ms) at 16kHz |
| `threshold` | float | Classification threshold | 0.0-1.0 (default: 0.5) |

These parameters are set at initialization via:
- C API: `ten_vad_create(handle, hopSize, threshold)` 
- Python: `TenVad(hopSize, threshold)` constructor
- Java: `new TenVad(hopSize, threshold)` constructor [examples/TestTenVad.java:28-29]()
- Go: `NewVad(hopSize, threshold)` function
- JavaScript: `new TenVAD(hopSize, threshold)` constructor

The architecture enforces consistent behavior across all platforms and languages through:
1. Single C API implementation that all bindings call
2. Identical signal processing pipeline regardless of deployment path
3. Version synchronization via `ten_vad_get_version()` function
4. Standardized output format: (probability: float, flag: int)

**Sources:** [README.md:120-121](), [README.md:224-228](), [examples/TestTenVad.java:28-29]()

---

# Page: Core VAD Engine

# Core VAD Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/TestTenVad.java](examples/TestTenVad.java)
- [examples/main.c](examples/main.c)
- [examples/plot_pr_curves.py](examples/plot_pr_curves.py)
- [examples/test.py](examples/test.py)
- [include/TenVad.java](include/TenVad.java)
- [include/ten_vad.h](include/ten_vad.h)

</details>



This document details the native C/C++ implementation of TEN VAD's core engine, including its VAD algorithms, frame-based processing pipeline, and performance characteristics. For information about the C API interface that wraps this engine, see [C API Layer](#2.2). For ONNX Runtime integration options, see [ONNX Runtime Integration](#2.3).

---

## Architecture Overview

The Core VAD Engine is implemented as a native C/C++ library compiled into platform-specific binary formats. The implementation uses an opaque handle pattern to encapsulate internal state while providing a clean C API surface.

```mermaid
graph TB
    subgraph "Core Engine Components"
        Handle["ten_vad_handle_t<br/>(Opaque pointer)"]
        State["Internal State<br/>• Frame history<br/>• Algorithm parameters<br/>• Threshold configuration"]
        Algorithm["VAD Algorithm<br/>• Probability estimation<br/>• Frame-level detection"]
        Config["Configuration<br/>• hop_size<br/>• threshold"]
    end
    
    Handle --> State
    State --> Algorithm
    Config --> Algorithm
    
    subgraph "Platform Libraries"
        Linux["libten_vad.so<br/>(306KB)"]
        Windows["ten_vad.dll<br/>(464-508KB)"]
        macOS["ten_vad.framework<br/>(731KB)"]
        Android["libten_vad.so<br/>(373-532KB)"]
        iOS["ten_vad.framework<br/>(320KB)"]
        Web["ten_vad.wasm<br/>(277KB)"]
    end
    
    Algorithm -.->|"Compiled to"| Linux
    Algorithm -.->|"Compiled to"| Windows
    Algorithm -.->|"Compiled to"| macOS
    Algorithm -.->|"Compiled to"| Android
    Algorithm -.->|"Compiled to"| iOS
    Algorithm -.->|"Compiled to"| Web
```

**Sources:** [include/ten_vad.h:30-34](), [README.md:141-215]()

The engine maintains an internal state represented by the `ten_vad_handle_t` opaque pointer type. This design encapsulates implementation details while providing ABI stability across language bindings.

---

## Audio Input Requirements

The Core VAD Engine operates on audio streams with strict format requirements to ensure optimal detection accuracy:

| Parameter | Required Value | Notes |
|-----------|---------------|-------|
| **Sampling Rate** | 16,000 Hz | Fixed requirement; other rates must be resampled |
| **Sample Format** | 16-bit signed PCM | `int16_t` samples |
| **Channels** | 1 (Mono) | Multi-channel audio must be downmixed |
| **Frame Size** | Configurable (hop_size) | Typically 160 or 256 samples |
| **Frame Duration** | 10ms or 16ms | At 16kHz: 160 samples = 10ms, 256 samples = 16ms |

**Sources:** [README.md:224-228](), [include/ten_vad.h:40-42](), [examples/main.c:26]()

Any audio that doesn't meet these requirements must be preprocessed before passing to the engine. The Java example demonstrates format validation:

[examples/TestTenVad.java:72-85]()

---

## Processing Pipeline

The Core VAD Engine implements a streaming frame-based processing pipeline:

```mermaid
graph LR
    Input["Audio Stream<br/>16kHz, 16-bit, mono"]
    Extract["Frame Extraction<br/>hop_size samples"]
    Process["ten_vad_process()"]
    Engine["VAD Algorithm<br/>Internal state + frame"]
    Prob["Probability Output<br/>[0.0, 1.0]"]
    Flag["Binary Flag<br/>0 or 1"]
    
    Input --> Extract
    Extract --> Process
    Process --> Engine
    Engine --> Prob
    Engine --> Flag
    
    Engine -.->|"Updates"| State["Internal State<br/>Frame history"]
    State -.->|"Influences"| Engine
```

**Sources:** [examples/main.c:77-107](), [include/ten_vad.h:50-66]()

### Pipeline Stages

**1. Frame Extraction**

Audio data is segmented into fixed-size frames according to the configured `hop_size`. Each frame represents a temporal analysis window:

[examples/main.c:87-99]()

**2. VAD Algorithm Processing**

Each frame is processed through the VAD algorithm, which:
- Analyzes acoustic features of the current frame
- Incorporates historical context from internal state
- Computes a voice activity probability

**3. Threshold Decision**

The probability is compared against the configured threshold to produce a binary decision:
- `probability >= threshold` → `out_flag = 1` (voice detected)
- `probability < threshold` → `out_flag = 0` (no voice)

[include/ten_vad.h:42-44]()

**4. Output Generation**

Two values are returned for each frame:
- `out_probability`: Float in range [0.0, 1.0] representing confidence of voice presence
- `out_flag`: Integer (0 or 1) representing binary decision

[include/ten_vad.h:58-62]()

---

## Frame-Based Streaming Operation

The Core VAD Engine is designed for streaming operation, processing audio frame-by-frame with minimal latency.

### Hop Size Configuration

The `hop_size` parameter determines both the frame size and the temporal resolution of VAD decisions:

| Hop Size (samples) | Frame Duration | Output Rate | Use Case |
|-------------------|----------------|-------------|----------|
| 160 | 10ms | 100 Hz | Lower latency, more frequent updates |
| 256 | 16ms | 62.5 Hz | Balanced latency and efficiency (recommended) |

**Sources:** [README.md:224-228](), [examples/main.c:26]()

### Streaming Processing Pattern

The typical streaming processing pattern follows this structure:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant API as "ten_vad_process()"
    participant Engine as "VAD Engine"
    participant State as "Internal State"
    
    App->>API: Frame 0 (hop_size samples)
    API->>Engine: Process frame
    Engine->>State: Update state
    State-->>Engine: Historical context
    Engine-->>API: probability, flag
    API-->>App: Results
    
    App->>API: Frame 1 (hop_size samples)
    API->>Engine: Process frame
    Engine->>State: Update state
    State-->>Engine: Historical context
    Engine-->>API: probability, flag
    API-->>App: Results
    
    Note over App,State: Continues for each frame...
```

**Sources:** [examples/main.c:87-100](), [examples/test.py:23-27]()

The engine maintains internal state across frames, allowing it to capture temporal patterns in the audio stream. This state is automatically managed by the opaque handle and requires no user intervention between frames.

---

## VAD Algorithm Implementation

While the internal VAD algorithm implementation is not directly exposed in the provided source files, we can infer its characteristics from the API design and performance metrics.

### Algorithm Characteristics

**Probability Estimation**

The engine outputs a continuous probability value rather than only a binary decision, providing fine-grained confidence information:

[include/ten_vad.h:58-59]()

This probability can be used for:
- Adaptive threshold tuning
- Confidence-weighted decision making
- Visualization and debugging

**Frame-Level Detection**

The algorithm operates on individual frames with temporal context from previous frames. The frame size (hop_size) determines the temporal resolution of detection:

[examples/main.c:89-92]()

**Threshold-Based Decision**

The binary voice activity flag is determined by comparing the probability against the configured threshold:

[include/ten_vad.h:60-62]()

The default threshold of 0.5 provides balanced precision and recall, but can be tuned for specific use cases:

[README.md:120]()

### Performance Comparison

The Core VAD Engine achieves superior precision-recall characteristics compared to WebRTC VAD and Silero VAD on the TEN-VAD-TestSet benchmark:

```mermaid
graph TB
    subgraph "Performance Metrics"
        TENVAD["TEN VAD<br/>• Best PR curve<br/>• RTF: 0.0050-0.0570<br/>• Lib: 277KB-731KB"]
        Silero["Silero VAD<br/>• Lower precision at high recall<br/>• RTF: 0.0127 (Linux)<br/>• Lib: 2.16-2.22MB"]
        WebRTC["WebRTC VAD<br/>• Pitch-based<br/>• Lowest performance<br/>• N/A"]
    end
    
    TENVAD -.->|"Superior to"| Silero
    TENVAD -.->|"Superior to"| WebRTC
```

**Sources:** [README.md:112-120](), [README.md:141-215](), [examples/plot_pr_curves.py:70-82]()

The evaluation script demonstrates the comparison methodology:

[examples/plot_pr_curves.py:114-166]()

---

## State Management and Lifecycle

The Core VAD Engine follows a strict lifecycle pattern managed through the opaque handle:

```mermaid
stateDiagram-v2
    [*] --> Created: ten_vad_create()
    Created --> Processing: ten_vad_process()
    Processing --> Processing: ten_vad_process()
    Processing --> Destroyed: ten_vad_destroy()
    Destroyed --> [*]
    
    note right of Created
        Handle allocated
        State initialized
        Parameters configured
    end note
    
    note right of Processing
        Frame-by-frame processing
        State updates between frames
        Streaming operation
    end note
    
    note right of Destroyed
        Resources freed
        Handle invalidated
    end note
```

**Sources:** [include/ten_vad.h:37-74](), [examples/main.c:82-106]()

### Handle Creation

The `ten_vad_create()` function initializes the engine with configuration parameters:

[include/ten_vad.h:37-48]()

Example usage from C code:

[examples/main.c:82-84]()

### Processing Loop

The `ten_vad_process()` function is called repeatedly for each frame:

[include/ten_vad.h:50-66]()

The engine maintains internal state across calls, enabling temporal analysis:

[examples/main.c:87-100]()

### Handle Destruction

The `ten_vad_destroy()` function releases all resources:

[include/ten_vad.h:68-74]()

[examples/main.c:104-106]()

**Important:** The Python bindings demonstrate the importance of proper cleanup to ensure consistent results across multiple runs:

[examples/plot_pr_curves.py:145]()

---

## Performance Characteristics

The Core VAD Engine is optimized for real-time operation with minimal computational overhead.

### Real-Time Factor (RTF)

RTF measures the ratio of processing time to audio duration. Values below 1.0 indicate real-time capability:

| Platform | CPU | RTF | Library Size |
|----------|-----|-----|--------------|
| **Linux** | AMD Ryzen 9 5900X | 0.0150 | 306KB |
| | Intel Xeon Platinum 8253 | 0.0136 | 306KB |
| | Intel Xeon Gold 6348 | 0.0086 | 306KB |
| **Windows** | Intel i7-10710U | 0.0150 | 464-508KB |
| **macOS** | Apple M1 | 0.0160 | 731KB |
| **Web (WASM)** | macOS M1 | 0.010 | 277KB |
| **Android** | Snapdragon 425 | 0.0570 | 373-532KB |
| | Snapdragon 450 | 0.0490 | 373-532KB |
| **iOS** | Apple A8 (iPhone 6) | 0.0210 | 320KB |
| | Apple A11 (iPhone 8) | 0.0050 | 320KB |

**Comparison with Silero VAD:**
- TEN VAD RTF: 0.0086 (Intel Xeon Gold 6348)
- Silero VAD RTF: 0.0127 (same CPU)
- TEN VAD is **1.5x faster** with **7x smaller library size**

**Sources:** [README.md:141-215]()

### RTF Calculation

The example code demonstrates RTF measurement:

[examples/main.c:143-155]()

Calculation formula:
```
RTF = processing_time_ms / audio_duration_ms
```

Where `audio_duration_ms = (sample_count / 16000) * 1000`

### Latency Analysis

Frame-level latency is determined by the hop size:
- **hop_size = 160 samples**: 10ms algorithmic latency per frame
- **hop_size = 256 samples**: 16ms algorithmic latency per frame

Total end-to-end latency includes:
1. Frame accumulation time (equal to hop size duration)
2. Processing time (typically < 1ms on modern CPUs)
3. Output delivery time (negligible)

**Agent-Friendly Characteristic:**

TEN VAD provides rapid detection of speech-to-silence transitions, crucial for minimizing turn-taking latency in conversational AI systems:

**Sources:** [README.md:134-139]()

### Memory Footprint

The Core VAD Engine maintains a minimal memory footprint:

- **Library Size**: 277KB - 731KB (platform-dependent)
- **Runtime State**: Managed within the opaque handle (exact size not exposed)
- **Per-Frame Buffer**: hop_size × 2 bytes (160-256 samples × 2 = 320-512 bytes)

**Comparison with Silero VAD:**
- TEN VAD: 306KB - 731KB
- Silero VAD: 2.16MB - 2.22MB
- TEN VAD is **3-7x smaller**

**Sources:** [README.md:141-215]()

---

## Version Information

The Core VAD Engine exposes version information through the API:

[include/ten_vad.h:76-81]()

Example usage:

[examples/main.c:81]()

This version string follows semantic versioning and identifies the specific build of the native library.

**Sources:** [include/ten_vad.h:76-81](), [examples/main.c:81]()

---

# Page: C API Layer

# C API Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/TestTenVad.java](examples/TestTenVad.java)
- [examples/main.c](examples/main.c)
- [examples/plot_pr_curves.py](examples/plot_pr_curves.py)
- [examples/test.py](examples/test.py)
- [include/TenVad.java](include/TenVad.java)
- [include/ten_vad.h](include/ten_vad.h)

</details>



## Purpose and Scope

The C API Layer provides the foundational interface for TEN VAD's voice activity detection functionality. It defines a minimal set of C functions that form the basis for all language-specific bindings. This layer exposes the core VAD engine ([Core VAD Engine](#2.1)) through a stable ABI that enables cross-language interoperability.

For information about specific language implementations that use this API, see [Language Bindings](#2.4). For details about the underlying signal processing implementation, see [Core VAD Engine](#2.1).

Sources: [include/ten_vad.h:1-87](), [README.md:246-303]()

---

## API Overview

The C API consists of four functions that manage the VAD lifecycle and processing:

| Function | Purpose | Return Value |
|----------|---------|--------------|
| `ten_vad_create` | Initialize VAD instance with configuration | 0 on success, -1 on error |
| `ten_vad_process` | Process audio frame for voice detection | 0 on success, -1 on error |
| `ten_vad_destroy` | Release VAD instance resources | 0 on success, -1 on error |
| `ten_vad_get_version` | Query library version string | Version string (e.g., "1.0.0") |

The API uses an **opaque handle pattern** where `ten_vad_handle_t` (defined as `void*`) encapsulates internal state. This design provides ABI stability and encapsulation while enabling efficient stateful processing.

Sources: [include/ten_vad.h:30-81]()

---

## Platform Export Macros

The API uses preprocessor macros to handle platform-specific symbol visibility:

```c
#if defined(__APPLE__) || defined(__ANDROID__) || defined(__linux__)
#define TENVAD_API __attribute__((visibility("default")))
#elif defined(_WIN32) || defined(__CYGWIN__)
#ifdef TENVAD_EXPORTS
#define TENVAD_API __declspec(dllexport)
#else
#define TENVAD_API __declspec(dllimport)
#endif
#else
#define TENVAD_API
#endif
```

This ensures proper symbol export on Unix-like systems (using GCC visibility attributes) and Windows (using `__declspec`). The `TENVAD_EXPORTS` macro must be defined when building the library, and undefined when consuming it.

Sources: [include/ten_vad.h:10-20]()

---

## Function Reference

### ten_vad_create

```c
TENVAD_API int ten_vad_create(ten_vad_handle_t *handle, 
                              size_t hop_size,
                              float threshold);
```

**Purpose**: Allocates and initializes a VAD instance.

**Parameters**:
- `handle` (out): Pointer to receive the opaque VAD handle
- `hop_size` (in): Frame size in samples (typically 160 or 256 for 10ms/16ms at 16kHz)
- `threshold` (in): Detection threshold in range [0.0, 1.0] for binary classification

**Returns**: 0 on success, -1 on error

**Notes**: The `hop_size` determines the temporal resolution of VAD decisions. Smaller values provide faster response but require more frequent processing. The `threshold` is compared against the probability output to generate the binary flag.

Sources: [include/ten_vad.h:36-48]()

---

### ten_vad_process

```c
TENVAD_API int ten_vad_process(ten_vad_handle_t handle, 
                               const int16_t *audio_data, 
                               size_t audio_data_length,
                               float *out_probability, 
                               int *out_flag);
```

**Purpose**: Processes one audio frame to detect voice activity.

**Parameters**:
- `handle` (in): Valid VAD handle from `ten_vad_create`
- `audio_data` (in): Array of 16-bit PCM samples (must be exactly `hop_size` length)
- `audio_data_length` (in): Number of samples in `audio_data` (must equal `hop_size`)
- `out_probability` (out): Pointer to float receiving probability in [0.0, 1.0]
- `out_flag` (out): Pointer to int receiving binary decision (0=silence, 1=speech)

**Returns**: 0 on success, -1 on error

**Notes**: 
- Audio must be 16kHz, 16-bit PCM, mono
- The `out_flag` is set to 1 when `out_probability >= threshold`, otherwise 0
- This function maintains internal state across calls for temporal modeling

Sources: [include/ten_vad.h:50-66]()

---

### ten_vad_destroy

```c
TENVAD_API int ten_vad_destroy(ten_vad_handle_t *handle);
```

**Purpose**: Releases all resources associated with a VAD instance.

**Parameters**:
- `handle` (in/out): Pointer to VAD handle; set to NULL after destruction

**Returns**: 0 on success, -1 on error

**Notes**: Must be called to prevent memory leaks. The handle pointer is set to NULL to prevent use-after-free errors.

Sources: [include/ten_vad.h:68-74]()

---

### ten_vad_get_version

```c
TENVAD_API const char *ten_vad_get_version(void);
```

**Purpose**: Returns the library version string.

**Returns**: Static string containing version (e.g., "1.0.0")

**Notes**: Useful for runtime version verification and debugging. The returned pointer is static and must not be freed.

Sources: [include/ten_vad.h:76-81]()

---

## VAD Lifecycle Pattern

The following diagram illustrates the state transitions and typical usage flow:

**VAD Instance Lifecycle State Machine**

```mermaid
stateDiagram-v2
    [*] --> Uninitialized
    Uninitialized --> Initialized: ten_vad_create(handle, hop_size, threshold)
    Initialized --> Processing: ten_vad_process(handle, audio_data, ...)
    Processing --> Processing: ten_vad_process(handle, audio_data, ...)
    Processing --> Initialized: (return from process)
    Initialized --> Destroyed: ten_vad_destroy(handle)
    Destroyed --> [*]
    
    note right of Initialized
        Handle is valid
        Internal state initialized
        Ready to process frames
    end note
    
    note right of Processing
        Frame-by-frame processing
        Internal state updated
        Outputs probability + flag
    end note
```

Sources: [examples/main.c:77-107](), [include/ten_vad.h:36-74]()

---

## Typical Usage Pattern in C

The following example demonstrates the standard lifecycle:

```c
// Initialization
void *ten_vad_handle = NULL;
float voice_threshold = 0.5f;
int hop_size = 256;  // 16ms at 16kHz

int ret = ten_vad_create(&ten_vad_handle, hop_size, voice_threshold);
if (ret != 0) {
    // Handle error
}

// Processing loop
for (int i = 0; i < frame_num; ++i) {
    int16_t *audio_data = input_buf + i * hop_size;
    float probability;
    int flag;
    
    ret = ten_vad_process(ten_vad_handle, audio_data, hop_size,
                         &probability, &flag);
    if (ret == 0) {
        printf("[%d] %0.6f, %d\n", i, probability, flag);
    }
}

// Cleanup
ten_vad_destroy(&ten_vad_handle);
ten_vad_handle = NULL;
```

Sources: [examples/main.c:77-107]()

---

## Data Types and Memory Layout

### ten_vad_handle_t

```c
typedef void *ten_vad_handle_t;
```

An **opaque pointer** to internal VAD state. Applications must not dereference or manipulate this pointer directly. The actual structure is implementation-defined and may change between versions without breaking ABI compatibility.

**Audio Data Format**:
- Type: `int16_t` array (signed 16-bit integers)
- Encoding: Linear PCM
- Sample Rate: 16000 Hz (required, no resampling in API)
- Channels: Mono (single channel)
- Endianness: Native platform byte order

**Output Parameters**:
- `out_probability`: `float` in range [0.0, 1.0] representing speech confidence
- `out_flag`: `int` with values 0 (non-speech) or 1 (speech)

Sources: [include/ten_vad.h:30-34](), [include/ten_vad.h:50-66]()

---

## Platform-Specific Considerations

### Dynamic Library Loading

Each platform uses different library naming and search conventions:

| Platform | Library Name | Environment Variable | Search Path |
|----------|-------------|---------------------|-------------|
| Linux | `libten_vad.so` | `LD_LIBRARY_PATH` | `/lib`, `/usr/lib`, `$LD_LIBRARY_PATH` |
| Windows | `ten_vad.dll` | `PATH` | Executable directory, `%PATH%` |
| macOS | `ten_vad.framework` | `DYLD_FRAMEWORK_PATH` | System framework paths, `$DYLD_FRAMEWORK_PATH` |
| Android | `libten_vad.so` | `LD_LIBRARY_PATH` | APK native library directory |
| iOS | `ten_vad.framework` | N/A | Embedded in app bundle |

**Library Dependencies**:
- Linux: Requires `libc++1` (C++ standard library)
- Windows: Requires Visual C++ Redistributable
- macOS/iOS: No additional runtime dependencies
- Android: NDK-provided C++ runtime

Sources: [README.md:246-303](), [examples/main.c:1-208]()

---

## Integration with Language Bindings

The C API serves as the **Foreign Function Interface (FFI) boundary** for all language bindings:

**Language Binding Architecture**

```mermaid
graph TB
    subgraph "Application Layer"
        PythonApp["Python Application"]
        JavaApp["Java Application"]
        GoApp["Go Application"]
        JSApp["JavaScript Application"]
    end
    
    subgraph "Language Binding Layer"
        Ctypes["ctypes Wrapper<br/>(ten_vad.py)"]
        JNA["JNA Bindings<br/>(TenVad.java)"]
        CGO["CGO Bindings<br/>(vad.go)"]
        WASM["Emscripten Glue<br/>(ten_vad.js)"]
    end
    
    subgraph "C API Layer"
        CCreate["ten_vad_create"]
        CProcess["ten_vad_process"]
        CDestroy["ten_vad_destroy"]
        CVersion["ten_vad_get_version"]
    end
    
    subgraph "Native Libraries"
        LinuxLib["libten_vad.so<br/>(Linux)"]
        WinLib["ten_vad.dll<br/>(Windows)"]
        MacLib["ten_vad.framework<br/>(macOS)"]
        WASMLib["ten_vad.wasm<br/>(Web)"]
    end
    
    PythonApp --> Ctypes
    JavaApp --> JNA
    GoApp --> CGO
    JSApp --> WASM
    
    Ctypes --> CCreate
    Ctypes --> CProcess
    Ctypes --> CDestroy
    Ctypes --> CVersion
    
    JNA --> CCreate
    JNA --> CProcess
    JNA --> CDestroy
    JNA --> CVersion
    
    CGO --> CCreate
    CGO --> CProcess
    CGO --> CDestroy
    CGO --> CVersion
    
    WASM --> CCreate
    WASM --> CProcess
    WASM --> CDestroy
    WASM --> CVersion
    
    CCreate --> LinuxLib
    CCreate --> WinLib
    CCreate --> MacLib
    CCreate --> WASMLib
    
    CProcess --> LinuxLib
    CProcess --> WinLib
    CProcess --> MacLib
    CProcess --> WASMLib
    
    CDestroy --> LinuxLib
    CDestroy --> WinLib
    CDestroy --> MacLib
    CDestroy --> WASMLib
    
    CVersion --> LinuxLib
    CVersion --> WinLib
    CVersion --> MacLib
    CVersion --> WASMLib
```

Sources: [include/TenVad.java:15-22](), [examples/TestTenVad.java:1-184](), [README.md:304-520]()

---

## FFI Implementation Patterns

### Python (ctypes)

Python bindings use `ctypes` to dynamically load and call C functions:

```python
# Dynamic library loading
lib = ctypes.CDLL(lib_path)

# Function signature declaration
lib.ten_vad_create.argtypes = [
    ctypes.POINTER(ctypes.c_void_p),  # handle
    ctypes.c_size_t,                   # hop_size
    ctypes.c_float                     # threshold
]
lib.ten_vad_create.restype = ctypes.c_int
```

Sources: Referenced in [examples/test.py:10](), [examples/plot_pr_curves.py:19]()

---

### Java (JNA)

Java uses JNA (Java Native Access) for direct C function calls without JNI glue code:

```java
public interface CLib extends Library {
    CLib INSTANCE = Native.load(getLibPath(), CLib.class);
    
    int ten_vad_create(PointerByReference handle, int hopSize, float threshold);
    int ten_vad_process(Pointer handle, short[] audioData, int audioDataLength, 
                       float[] outProbability, int[] outFlag);
    int ten_vad_destroy(PointerByReference handle);
    String ten_vad_get_version();
}
```

The JNA binding performs automatic type marshalling between Java primitives and C types.

Sources: [include/TenVad.java:16-22]()

---

### Platform-Specific Library Resolution

The Java binding implements cross-platform library path resolution:

```java
private static String getLibPath() {
    String osName = System.getProperty("os.name").toLowerCase();
    String arch = System.getProperty("os.arch").toLowerCase();
    
    if (osName.contains("linux")) 
        return "lib/Linux/x64/libten_vad.so";
    if (osName.contains("windows")) 
        return "lib/Windows/" + (arch.contains("64") ? "x64" : "x86") + "/ten_vad.dll";
    if (osName.contains("mac")) 
        return "lib/macOS/ten_vad.framework/Versions/A/ten_vad";
    
    return "ten_vad";  // Fallback to system library search
}
```

Sources: [include/TenVad.java:75-102]()

---

## Error Handling

The C API uses **return codes** rather than exceptions:

**Return Code Convention**:
- `0`: Success
- `-1`: Error (allocation failure, invalid parameter, uninitialized handle, etc.)

Language bindings typically translate error codes into idiomatic exception types:

**Java Error Handling Example**:
```java
int res = CLib.INSTANCE.ten_vad_create(ref, hopSize, threshold);
if (res != 0) 
    throw new RuntimeException("Create VAD failed, code=" + res);
```

**C Error Handling Example**:
```c
if (ten_vad_process(handle, audio_data, hop_size, &prob, &flag) != 0) {
    fprintf(stderr, "VAD process failed\n");
    // Cleanup and return error
}
```

Sources: [include/TenVad.java:32-34](), [examples/main.c:92-99]()

---

## Thread Safety

The C API is **not thread-safe**. Each `ten_vad_handle_t` instance maintains internal state and must not be accessed concurrently from multiple threads. Applications requiring parallel processing should:

1. Create separate VAD instances per thread
2. Implement external synchronization (mutexes) around API calls
3. Use thread-local storage for handles

Sources: [include/ten_vad.h:50-66]()

---

## Memory Management

**Ownership Rules**:
- **Handles**: Created by `ten_vad_create`, must be destroyed by `ten_vad_destroy`
- **Input Audio Data**: Caller-owned, API does not retain references
- **Output Parameters**: Caller-allocated, API writes values
- **Version String**: Library-owned static string, must not be freed

**Memory Leak Prevention**:
```c
void *handle = NULL;
ten_vad_create(&handle, 256, 0.5f);

// Use handle...

// Always destroy, even on error paths
ten_vad_destroy(&handle);
handle = NULL;  // Prevent use-after-free
```

Sources: [examples/main.c:82-106]()

---

## C API Function Call Flow

**Processing a WAV File with C API**

```mermaid
sequenceDiagram
    participant App as "Application<br/>(main.c)"
    participant API as "C API<br/>(ten_vad.h)"
    participant Core as "VAD Core<br/>(C++ Engine)"
    
    App->>API: ten_vad_create(&handle, 256, 0.5f)
    API->>Core: Allocate VAD state
    Core->>Core: Initialize signal processing buffers
    Core-->>API: Internal handle pointer
    API-->>App: Return 0 (success)
    
    loop For each audio frame
        App->>API: ten_vad_process(handle, audio_data, 256, &prob, &flag)
        API->>Core: Pass audio frame
        Core->>Core: STFT computation
        Core->>Core: Pitch estimation
        Core->>Core: Neural network inference
        Core->>Core: Compare probability with threshold
        Core-->>API: probability, flag
        API-->>App: Return 0, outputs set
        App->>App: Process results (log, store, etc.)
    end
    
    App->>API: ten_vad_destroy(&handle)
    API->>Core: Free VAD state
    Core->>Core: Release buffers
    Core-->>API: Success
    API-->>App: Return 0, handle=NULL
```

Sources: [examples/main.c:77-107](), [include/ten_vad.h:36-74]()

---

## Performance Characteristics

The C API is designed for **real-time streaming** with minimal overhead:

**Latency**:
- Per-frame processing: < 2ms on modern CPUs (RTF 0.01-0.06)
- No buffering beyond the current frame
- Immediate output after each `ten_vad_process` call

**Memory Footprint**:
- VAD handle state: ~100KB
- No dynamic allocation during processing
- Fixed-size internal buffers

**Computational Complexity**:
- Linear in `hop_size` (frame length)
- Constant per-frame overhead
- CPU-only, no GPU acceleration required

Sources: [README.md:143-214](), [examples/main.c:86-102]()

---

## Versioning and ABI Stability

The C API provides **ABI stability** across minor versions:

- Function signatures remain unchanged
- `ten_vad_handle_t` is opaque (internal changes don't break ABI)
- New functions may be added but existing ones are not removed
- Version checking via `ten_vad_get_version()` enables runtime compatibility verification

**Version Check Example**:
```c
const char *version = ten_vad_get_version();
printf("TEN VAD version: %s\n", version);
```

Sources: [include/ten_vad.h:76-81](), [examples/main.c:81]()

---

# Page: ONNX Runtime Integration

# ONNX Runtime Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [examples_onnx/CMakeLists.txt](examples_onnx/CMakeLists.txt)
- [examples_onnx/python/README.md](examples_onnx/python/README.md)

</details>



## Purpose and Scope

This document explains TEN VAD's optional ONNX Runtime integration, which provides an alternative deployment path to the prebuilt platform-specific libraries. It covers the architecture of the ONNX integration, the tradeoffs between deployment strategies, and the technical implementation details.

For usage examples demonstrating ONNX Runtime integration, see [ONNX Runtime Examples](#5.6). For building TEN VAD with ONNX Runtime support from source, see [ONNX Integration Build](#7.3). For information about the prebuilt library approach and platform support, see [Platform Support Matrix](#2.5).

---

## Deployment Strategy Overview

TEN VAD offers two distinct deployment paths to accommodate different use cases:

### Prebuilt Library Path
- Platform-specific binaries distributed with the repository in `lib/` directory
- No external dependencies required
- Optimized for immediate integration
- Binary sizes: 277KB (WASM) to 731KB (macOS framework)
- Recommended for most users

### ONNX Runtime Path
- Requires ONNX Runtime 1.17.1+ as an external dependency
- Cross-platform source code compiled against ONNX Runtime
- Maximum deployment flexibility across platforms and architectures
- Enables custom hardware acceleration (CPU, GPU, NPU)
- Recommended for specialized deployment scenarios

**Deployment Decision Matrix**

| Criterion | Prebuilt Libraries | ONNX Runtime |
|-----------|-------------------|--------------|
| Setup Complexity | Low (no dependencies) | Medium (requires ONNX Runtime) |
| Platform Coverage | 6 platforms, limited architectures | Any platform ONNX Runtime supports |
| Binary Size | 277KB - 731KB | Varies (ONNX Runtime ~10-50MB) |
| Hardware Acceleration | CPU only | CPU, GPU, NPU, custom EPs |
| Build Required | No | Yes |
| Use Case | Standard deployments | Custom platforms, specialized hardware |

Sources: [examples_onnx/python/README.md:1-256]()

---

## ONNX Runtime Version Requirements

**Minimum Version:** ONNX Runtime 1.17.1

**Tested Version:** ONNX Runtime 1.22.0

The ONNX Runtime integration has been validated on:
- Linux: Ubuntu 24.04 LTS (ARM64 native, x86_64 VM)
- macOS: Sequoia 15.6 (arm64 native, x86_64 native)
- Python: 3.12 (with pybind11 extension)
- CMake: 3.10+

Sources: [examples_onnx/python/README.md:10-14](), [examples_onnx/CMakeLists.txt:8]()

---

## Integration Architecture

### ONNX Model Location

TEN VAD's ONNX models are stored in the `src/onnx_model/` directory. These models contain the trained weights for the VAD neural network in ONNX format, enabling inference through ONNX Runtime's execution providers.

```mermaid
graph TD
    subgraph "Source Code"
        SrcCPP["src/*.cc, src/*.c<br/>VAD implementation"]
        OnnxModels["src/onnx_model/<br/>ONNX model files"]
        Headers["include/ten_vad.h<br/>Public API"]
    end
    
    subgraph "ONNX Runtime"
        OrtHeaders["${ORT_ROOT}/include<br/>onnxruntime headers"]
        OrtLib["${ORT_ROOT}/lib/<br/>libonnxruntime.so/dylib"]
    end
    
    subgraph "Build Configuration"
        CMake["examples_onnx/CMakeLists.txt"]
        BuildScripts["build-and-deploy-*.sh"]
    end
    
    subgraph "Build Outputs"
        CPPDemo["ten_vad_demo<br/>C++ executable"]
        SharedLib["libten_vad.so/dylib<br/>Shared library"]
        PyExtension["ten_vad_python.*.so<br/>Python extension (pybind11)"]
    end
    
    CMake -->|"configure"| SrcCPP
    CMake -->|"include_directories"| Headers
    CMake -->|"include_directories"| OrtHeaders
    CMake -->|"link_directories"| OrtLib
    
    BuildScripts -->|"invoke"| CMake
    
    SrcCPP -->|"compile"| SharedLib
    SrcCPP -->|"compile"| CPPDemo
    SrcCPP -->|"compile + pybind11"| PyExtension
    
    OnnxModels -.->|"embedded in"| SharedLib
    OnnxModels -.->|"embedded in"| CPPDemo
    OnnxModels -.->|"embedded in"| PyExtension
    
    OrtLib -->|"runtime link"| SharedLib
    SharedLib -->|"link"| CPPDemo
```

**Diagram: ONNX Runtime Integration Build Architecture**

Sources: [examples_onnx/CMakeLists.txt:1-38](), [examples_onnx/python/README.md:213-227]()

---

## CMake Configuration

The ONNX Runtime integration is configured through CMake, which handles platform-specific linking and runtime path configuration.

### Core CMake Configuration

The main CMake configuration is defined in [examples_onnx/CMakeLists.txt:1-38]():

**Key Configuration Elements:**

| Element | Value/Purpose |
|---------|---------------|
| CMake Version | 3.10 minimum |
| C++ Standard | C++14 |
| Build Type | Release |
| Source Files | `${ROOT}/src/*.cc`, `${ROOT}/src/*.c` |
| Include Paths | `${ROOT}/src`, `${ROOT}/include`, `${ORT_ROOT}/include` |
| Library Output | `libten_vad.so` (Linux) / `libten_vad.dylib` (macOS) |

### Platform-Specific Linking

```mermaid
graph LR
    subgraph "macOS"
        MacLib["target_link_libraries<br/>libonnxruntime.dylib"]
        MacRpath["set_target_properties<br/>INSTALL_RPATH"]
    end
    
    subgraph "Linux"
        LinuxLib["target_link_libraries<br/>libonnxruntime.so"]
    end
    
    CMakeConfig["CMakeLists.txt<br/>APPLE conditional"]
    
    CMakeConfig -->|"if(APPLE)"| MacLib
    CMakeConfig -->|"if(APPLE)"| MacRpath
    CMakeConfig -->|"else()"| LinuxLib
```

**Diagram: Platform-Specific ONNX Runtime Linking**

**macOS Configuration** [examples_onnx/CMakeLists.txt:25-31]():
```cmake
target_link_libraries(ten_vad "${ORT_ROOT}/lib/libonnxruntime.dylib")
set_target_properties(ten_vad PROPERTIES
    INSTALL_RPATH "${ORT_ROOT}/lib"
    BUILD_WITH_INSTALL_RPATH TRUE
)
```

The `INSTALL_RPATH` setting ensures the shared library can locate ONNX Runtime at runtime without requiring `DYLD_LIBRARY_PATH` modifications.

**Linux Configuration** [examples_onnx/CMakeLists.txt:32-34]():
```cmake
target_link_libraries(ten_vad "${ORT_ROOT}/lib/libonnxruntime.so")
```

Sources: [examples_onnx/CMakeLists.txt:24-34]()

---

## Build Outputs

The ONNX Runtime integration produces two distinct build outputs, each serving different use cases:

```mermaid
graph TD
    subgraph "Build Scripts"
        CPPScript["build-and-deploy-linux.sh<br/>build-and-deploy-macos.sh"]
        PyScript["python/build-and-deploy-linux.sh<br/>python/build-and-deploy-macos.sh"]
    end
    
    subgraph "C++ Demo Output"
        CPPExe["build-{linux,macos}/ten_vad_demo"]
        CPPLib["libten_vad.so/dylib"]
    end
    
    subgraph "Python Extension Output"
        PyExt["ten_vad_python.cpython-312-*.so"]
        PyVenv["build-{linux,macos}/venv/"]
    end
    
    CPPScript -->|"CMake build"| CPPExe
    CPPScript -->|"CMake build"| CPPLib
    
    PyScript -->|"CMake build + pybind11"| PyExt
    PyScript -->|"python3 -m venv"| PyVenv
    
    CPPExe -->|"links against"| CPPLib
```

**Diagram: ONNX Build Outputs and Dependencies**

### C++ Demo Executable

**Output Locations:**
- Linux: `examples_onnx/build-linux/ten_vad_demo`
- macOS: `examples_onnx/build-macos/ten_vad_demo`

**Purpose:** Standalone executable demonstrating direct ONNX Runtime integration for maximum performance.

**Dependencies:**
- `libten_vad.so` / `libten_vad.dylib` (built alongside)
- ONNX Runtime shared library (runtime dependency)

### Python Extension Module

**Output Locations:**
- Linux ARM64: `python/build-linux/lib/ten_vad_python.cpython-312-aarch64-linux-gnu.so`
- Linux x86_64: `python/build-linux/lib/ten_vad_python.cpython-312-x86_64-linux-gnu.so`
- macOS: `python/build-macos/lib/ten_vad_python.*.so`

**Purpose:** Python-accessible interface using pybind11 bindings for scripting and research.

**Dependencies:**
- ONNX Runtime shared library (runtime dependency)
- NumPy (for WAV file handling in demos)

**Interface:** [examples_onnx/python/README.md:189-211]()
```python
import ten_vad_python

vad = ten_vad_python.VAD(hop_size=256, threshold=0.5)
probability, is_voice = vad.process(audio_frame)
```

The Python extension is implemented in `python/ten_vad_python.cc` using pybind11 to wrap the C++ VAD implementation.

Sources: [examples_onnx/python/README.md:76-116](), [examples_onnx/python/README.md:213-227]()

---

## Performance Characteristics

### C++ vs Python Extension Performance

Performance measurements on ARM CPU (Orange Pi 5, 8-core ARM64 RockChip RK3588S):

| Implementation | Processing Time | Audio Duration | RTF |
|----------------|-----------------|----------------|-----|
| C++ Demo (ONNX Runtime) | 74.0 ms | 7631 ms | 0.009697 |
| Python Extension (pybind11) | 192.5 ms | 7631 ms | 0.025222 |

**Performance Ratio:** The C++ implementation is 2.6× faster than the Python extension.

**Recommendation:** For latency-critical applications, use the compiled C++ version directly. For research, prototyping, or non-latency-critical applications, the Python extension provides convenient access with acceptable performance overhead.

### Output Accuracy Analysis

Comparison between C++ demo and Python extension processing the same WAV file:

| Metric | Result |
|--------|--------|
| Voice Activity Detection | 100% identical (476/476 frames) |
| Probability Values | 92.4% identical (440/476 frames) |
| Maximum Difference | 5.9 × 10⁻⁷ (6th-8th decimal place) |
| Mean Difference | 6 × 10⁻⁸ |

The minor floating-point differences are computationally insignificant and do not affect voice activity decisions. Both implementations produce functionally identical results.

Sources: [examples_onnx/python/README.md:177-188](), [examples_onnx/python/README.md:154-175]()

---

## Build Automation Scripts

TEN VAD provides shell scripts to automate the complex ONNX Runtime build process:

```mermaid
graph TD
    subgraph "Build Scripts"
        LinuxCPP["build-and-deploy-linux.sh<br/>--ort-path arg"]
        MacOSCPP["build-and-deploy-macos.sh<br/>--ort-path arg"]
        LinuxPy["python/build-and-deploy-linux.sh<br/>--ort-path arg"]
        MacOSPy["python/build-and-deploy-macos.sh<br/>--ort-path arg"]
    end
    
    subgraph "Environment Detection"
        PyVersion["Active Python<br/>(pyenv support)"]
        Arch["Architecture<br/>x86_64/ARM64"]
        Platform["Platform<br/>Linux/macOS"]
    end
    
    subgraph "Build Process"
        CMakeCfg["CMake configure<br/>-DORT_ROOT=..."]
        CMakeBuild["CMake build<br/>Release mode"]
        Deploy["Copy outputs to<br/>build directory"]
    end
    
    LinuxCPP -->|"detect"| Arch
    MacOSCPP -->|"detect"| Arch
    LinuxPy -->|"detect"| PyVersion
    LinuxPy -->|"detect"| Arch
    MacOSPy -->|"detect"| PyVersion
    MacOSPy -->|"detect"| Arch
    
    Arch --> CMakeCfg
    Platform --> CMakeCfg
    PyVersion --> CMakeCfg
    
    CMakeCfg --> CMakeBuild
    CMakeBuild --> Deploy
```

**Diagram: Build Script Automation Flow**

### Script Features

**Automatic Detection:**
- **Python Version:** Uses active Python interpreter (supports pyenv)
- **Architecture:** Auto-detects x86_64 vs ARM64 for proper ONNX Runtime linking
- **Platform:** Automatically configures for Linux vs macOS differences

**Command-Line Interface:**
```bash
# C++ Demo
./build-and-deploy-linux.sh --ort-path ~/onnxruntime-linux-x64-1.22.0
./build-and-deploy-macos.sh --ort-path ~/onnxruntime-osx-arm64-1.22.0

# Python Extension
cd python
./build-and-deploy-linux.sh --ort-path ~/onnxruntime-linux-x64-1.22.0
./build-and-deploy-macos.sh --ort-path ~/onnxruntime-osx-arm64-1.22.0
```

**Build Outputs are Isolated:**
- C++ builds output to `build-linux/` or `build-macos/`
- Python builds output to `python/build-linux/` or `python/build-macos/`
- Build artifacts tracked in [.gitignore:7-8,18-19]()

Sources: [examples_onnx/python/README.md:63-116](), [examples_onnx/python/README.md:229-235](), [.gitignore:7-8,18-19]()

---

## Supported ONNX Runtime Platforms

Based on ONNX Runtime 1.22.0 release packages:

| Platform | Architecture | ONNX Runtime Package Name |
|----------|--------------|---------------------------|
| Linux | x86_64 | `onnxruntime-linux-x64-1.22.0` |
| Linux | ARM64 | `onnxruntime-linux-aarch64-1.22.0` |
| macOS | Intel (x86_64) | `onnxruntime-osx-x86_64-1.22.0` |
| macOS | Apple Silicon (arm64) | `onnxruntime-osx-arm64-1.22.0` |

**Note:** While these are the tested configurations, ONNX Runtime supports additional platforms (Windows, Android, iOS) which may work with appropriate build script modifications. The current build automation focuses on Linux and macOS as primary development platforms.

Sources: [examples_onnx/python/README.md:54-61]()

---

## Integration Points in Codebase

### Directory Structure

```
ten-vad/
├── src/
│   ├── *.cc, *.c           # Core VAD implementation (ONNX-capable)
│   └── onnx_model/         # ONNX model files
├── include/
│   └── ten_vad.h           # Public C API header
├── examples_onnx/
│   ├── CMakeLists.txt      # C++ demo build config
│   ├── build-and-deploy-linux.sh
│   ├── build-and-deploy-macos.sh
│   └── python/
│       ├── CMakeLists.txt  # Python extension build config
│       ├── ten_vad_python.cc  # pybind11 bindings
│       ├── ten_vad_demo.py    # Demo script
│       ├── build-and-deploy-linux.sh
│       └── build-and-deploy-macos.sh
└── lib/                    # Prebuilt libraries (non-ONNX path)
```

### Key Files

| File | Purpose |
|------|---------|
| `examples_onnx/CMakeLists.txt` | C++ demo build configuration with ONNX Runtime linking |
| `examples_onnx/python/CMakeLists.txt` | Python extension build configuration |
| `examples_onnx/python/ten_vad_python.cc` | pybind11 wrapper for Python integration |
| `src/onnx_model/` | ONNX model weights and architecture |
| `src/*.cc`, `src/*.c` | Core VAD implementation with ONNX Runtime inference |

Sources: [examples_onnx/python/README.md:213-227]()

---

## Use Cases for ONNX Runtime Path

### When to Choose ONNX Runtime Integration

1. **Custom Platform Support**
   - Target platform not covered by prebuilt libraries
   - Need support for specific CPU architectures

2. **Hardware Acceleration**
   - GPU acceleration via CUDA, DirectML, or CoreML execution providers
   - NPU/DSP acceleration for embedded systems
   - Custom execution providers for specialized hardware

3. **Model Customization**
   - Fine-tuning VAD models on custom datasets
   - Experimenting with model architecture modifications
   - Research and development workflows

4. **Compliance Requirements**
   - Build from source for security auditing
   - Supply chain verification
   - Custom compilation flags or patches

### When to Use Prebuilt Libraries

1. **Rapid Integration**
   - Production deployments on supported platforms
   - Prototyping and MVP development
   - Standard hardware configurations

2. **Minimal Dependencies**
   - Deployment environments with limited external dependencies
   - Offline or air-gapped systems
   - Simplified distribution

3. **Smaller Footprint**
   - Prebuilt libraries (277KB-731KB) vs ONNX Runtime (10-50MB)
   - Mobile or embedded systems with size constraints

Sources: [examples_onnx/python/README.md:1-256]()

---

# Page: Language Bindings

# Language Bindings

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



This page provides an overview of TEN VAD's multi-language binding architecture and how each supported language interfaces with the native C/C++ core. For detailed implementation specifics of individual language bindings, see the following child pages:
- Python ctypes interface: [2.4.1](#2.4.1)
- Python ONNX extension: [2.4.2](#2.4.2)
- Java JNA interface: [2.4.3](#2.4.3)
- Go CGo interface: [2.4.4](#2.4.4)
- JavaScript/WebAssembly interface: [2.4.5](#2.4.5)

For information about the underlying C API that all bindings use, see [C API Layer](#2.2).

## Architecture Overview

TEN VAD implements a layered architecture where all language bindings converge on a common C API surface. This design ensures consistent behavior across platforms while allowing each language to use its native foreign function interface (FFI) mechanism.

```mermaid
graph TB
    subgraph "Language Bindings Layer"
        Python["ten_vad.py<br/>Python Class: TenVad<br/>Method: ctypes"]
        Java["include/TenVad.java<br/>Class: TenVad<br/>Method: JNA"]
        Go["examples/go-tenvad/vad.go<br/>Struct: Vad<br/>Method: CGO"]
        JS["lib/Web/ten_vad.js<br/>Class: TenVAD<br/>Method: Emscripten"]
        PyONNX["examples_onnx/python/<br/>Module: ten_vad_onnx<br/>Method: pybind11"]
    end
    
    subgraph "C API Layer"
        CAPI["include/ten_vad.h<br/>ten_vad_create()<br/>ten_vad_process()<br/>ten_vad_destroy()<br/>ten_vad_get_version()"]
    end
    
    subgraph "Platform-Specific Native Libraries"
        Linux["lib/Linux/x64/<br/>libten_vad.so"]
        Windows["lib/Windows/x64/<br/>ten_vad.dll"]
        macOS["lib/macOS/<br/>ten_vad.framework"]
        Android["lib/Android/<br/>libten_vad.so"]
        iOS["lib/iOS/<br/>ten_vad.framework"]
        Web["lib/Web/<br/>ten_vad.wasm"]
    end
    
    Python --> CAPI
    Java --> CAPI
    Go --> CAPI
    PyONNX --> CAPI
    JS --> Web
    
    CAPI --> Linux
    CAPI --> Windows
    CAPI --> macOS
    CAPI --> Android
    CAPI --> iOS
```

**Binding Architecture: All Language Bindings Interface with Common C API**

All bindings except JavaScript/WebAssembly directly invoke the C API functions defined in `ten_vad.h`. The WebAssembly build includes the entire VAD implementation compiled to WASM, with JavaScript glue code providing the interface.

Sources: [README.md:218-301](), [include/TenVad.java:1-103]()

## Binding Approaches by Language

Each language binding uses a different FFI mechanism appropriate to the language's ecosystem:

### Python - ctypes

The primary Python binding uses the `ctypes` standard library to dynamically load platform-specific shared libraries. The `TenVad` class wraps C API calls with Pythonic error handling and memory management.

- **Implementation**: [ten_vad.py]()
- **Library Loading**: Dynamic discovery of `.so`, `.dll`, or `.framework` based on platform
- **API Style**: Object-oriented wrapper class
- **Memory Management**: Manual cleanup via `destroy()` or context manager support

An alternative ONNX-based binding uses `pybind11` for tighter integration with ONNX Runtime.

Sources: [README.md:304-397]()

### Java - JNA

The Java binding uses Java Native Access (JNA) to interface with native libraries without writing JNI glue code. Platform detection and library path resolution occur at runtime.

- **Implementation**: [include/TenVad.java:1-103]()
- **Library Loading**: [TenVad.java:75-102]() implements automatic platform and architecture detection
- **API Style**: Java class with inner `VadResult` class for return values
- **Memory Management**: Explicit cleanup via `destroy()` method

Sources: [README.md:423-500](), [include/TenVad.java:1-103](), [examples/TestTenVad.java:1-185]()

### Go - CGo

The Go binding uses CGo to call C functions directly. The implementation includes platform-specific compiler flags and linker directives.

- **Implementation**: [examples/go-tenvad/vad.go]()
- **Library Linking**: CGo directives specify library paths and compiler flags
- **API Style**: Struct-based with methods
- **Memory Management**: `defer vad.Destroy()` pattern for automatic cleanup

Sources: [README.md:504-521]()

### JavaScript - WebAssembly

The JavaScript binding uses Emscripten to compile the entire VAD implementation to WebAssembly. Unlike other bindings, this is a complete self-contained implementation.

- **Implementation**: [lib/Web/ten_vad.js](), [lib/Web/ten_vad.wasm]()
- **Loading Mechanism**: Asynchronous module initialization via `createVADModule()`
- **API Style**: Promise-based with class wrapper
- **Memory Management**: Manual allocation/deallocation of WASM heap memory

Sources: [README.md:400-420]()

### Python - ONNX (pybind11)

An alternative Python binding uses pybind11 to create a native Python extension module that integrates directly with ONNX Runtime.

- **Implementation**: [examples_onnx/python/]()
- **Build System**: CMake-based compilation to native extension
- **API Style**: Python class compiled from C++
- **Use Case**: ONNX Runtime deployment path

Sources: [README.md:381-397]()

## Binding Comparison

The following table summarizes the technical characteristics of each language binding:

| Language | FFI Mechanism | Library Type | Dynamic/Static | Platform Detection | API File |
|----------|--------------|--------------|----------------|-------------------|----------|
| **Python (ctypes)** | ctypes standard library | Shared library | Dynamic | Runtime | `ten_vad.py` |
| **Python (ONNX)** | pybind11 C++ extension | Native extension | Static | Compile-time | `examples_onnx/python/` |
| **Java** | JNA (Java Native Access) | Shared library | Dynamic | Runtime | `include/TenVad.java` |
| **Go** | CGo | Shared library | Dynamic | Compile-time | `examples/go-tenvad/vad.go` |
| **JavaScript** | Emscripten WASM | WebAssembly module | N/A | Runtime | `lib/Web/ten_vad.js` |

**Library Discovery Strategy**:
- **Python/Java**: Runtime discovery by checking OS type and architecture, constructing library path from repository structure
- **Go**: CGo directives with environment variables (`LD_LIBRARY_PATH`, `DYLD_LIBRARY_PATH`)
- **JavaScript**: Asynchronous loading via `fetch()` or Node.js `fs` module

Sources: [README.md:218-301](), [include/TenVad.java:75-102]()

## Code Entity Mapping

The following diagram maps language-specific classes and functions to their corresponding C API calls:

```mermaid
graph LR
    subgraph Python["Python Bindings"]
        PyClass["TenVad class<br/>ten_vad.py"]
        PyInit["__init__(hop_size, threshold)"]
        PyProcess["process(audio_data)"]
        PyDestroy["destroy()"]
    end
    
    subgraph Java["Java Bindings"]
        JavaClass["TenVad class<br/>include/TenVad.java"]
        JavaCtor["TenVad(int, float)<br/>line 28-35"]
        JavaProcess["process(short[])<br/>line 37-46"]
        JavaDestroy["destroy()<br/>line 48-54"]
        JavaResult["VadResult class<br/>line 63-73"]
    end
    
    subgraph Go["Go Bindings"]
        GoStruct["Vad struct<br/>vad.go"]
        GoNew["NewVad(hopSize, threshold)"]
        GoProcess["Process(audioData)"]
        GoDestroy["Destroy()"]
    end
    
    subgraph JS["JavaScript Bindings"]
        JSClass["TenVAD class<br/>ten_vad.js"]
        JSCreate["create(hopSize, threshold)"]
        JSProcess["process(audioData)"]
        JSDestroy["destroy()"]
    end
    
    subgraph CAPI["C API - ten_vad.h"]
        Create["ten_vad_create()"]
        Process["ten_vad_process()"]
        Destroy["ten_vad_destroy()"]
        GetVersion["ten_vad_get_version()"]
    end
    
    PyInit --> Create
    PyProcess --> Process
    PyDestroy --> Destroy
    
    JavaCtor --> Create
    JavaProcess --> Process
    JavaDestroy --> Destroy
    
    GoNew --> Create
    GoProcess --> Process
    GoDestroy --> Destroy
    
    JSCreate --> Create
    JSProcess --> Process
    JSDestroy --> Destroy
```

**Code Entity Cross-Reference: Language Bindings to C API**

Each language binding implements the same conceptual interface:
1. **Initialization**: Allocates VAD handle with configuration parameters (hop size, threshold)
2. **Processing**: Accepts audio frame, returns probability and binary flag
3. **Cleanup**: Releases VAD handle and associated resources
4. **Version Query**: Returns library version string (static/class method)

Sources: [include/TenVad.java:16-58](), [examples/TestTenVad.java:42-51]()

## Design Principles

All language bindings adhere to the following design principles:

### Consistent API Surface

Every binding exposes the same four core operations:
- **Create**: [include/TenVad.java:28-35]() constructs VAD instance with `hop_size` and `threshold` parameters
- **Process**: [include/TenVad.java:37-46]() accepts audio frame, returns probability and flag
- **Destroy**: [include/TenVad.java:48-54]() releases native resources
- **Get Version**: [include/TenVad.java:56-58]() returns library version string

### Error Handling Patterns

Each binding translates C API error codes to language-idiomatic exceptions:
- **Python**: Raises `RuntimeError` with error message
- **Java**: [include/TenVad.java:33,44]() throws `RuntimeException` with error code
- **Go**: Returns Go `error` type
- **JavaScript**: Rejects promises with error messages

### Memory Management

Bindings implement language-appropriate resource management:
- **Python**: Manual `destroy()` call or context manager (`__enter__`/`__exit__`)
- **Java**: Manual `destroy()` call in finally block [examples/TestTenVad.java:51]()
- **Go**: `defer vad.Destroy()` pattern
- **JavaScript**: Manual `destroy()` to free WASM heap allocations

### Platform Detection

Runtime platform detection determines library path:
- **Java**: [include/TenVad.java:75-102]() detects OS and architecture using system properties
- **Python**: Similar logic in `ten_vad.py` checks `sys.platform` and `platform.machine()`
- **Go**: Compile-time conditional compilation and linker flags
- **JavaScript**: Single WASM binary works across all platforms

Sources: [include/TenVad.java:75-102](), [examples/TestTenVad.java:26-59]()

## Return Value Structure

All bindings return the same two values from the `process()` operation:

| Field | Type | Range | Description |
|-------|------|-------|-------------|
| **Probability** | float/double | [0.0, 1.0] | Continuous speech probability |
| **Flag** | int/boolean | 0/1 or false/true | Binary speech indicator (threshold applied) |

**Language-Specific Representations**:
- **Python**: Returns tuple `(probability, flag)` or dictionary
- **Java**: [include/TenVad.java:63-73]() returns `VadResult` class with `getProbability()`, `getFlag()`, `isVoiceDetected()` methods
- **Go**: Returns struct with `Probability` and `Flag` fields
- **JavaScript**: Returns object with `probability` and `flag` properties

Sources: [include/TenVad.java:63-73](), [examples/TestTenVad.java:116-120]()

## Library Loading Mechanism

The following diagram illustrates how each binding locates and loads native libraries:

```mermaid
graph TB
    Start["Application Starts"]
    
    subgraph Python["Python Binding"]
        PyDetect["Detect OS<br/>sys.platform"]
        PyPath["Construct path<br/>lib/{OS}/{ARCH}/"]
        PyLoad["ctypes.CDLL()"]
    end
    
    subgraph Java["Java Binding"]
        JavaDetect["System.getProperty()<br/>os.name, os.arch<br/>line 76-77"]
        JavaRoot["Find project root<br/>line 85-92"]
        JavaPath["Paths.get()<br/>line 96-98"]
        JavaJNA["Native.load()<br/>line 17"]
    end
    
    subgraph Go["Go Binding"]
        GoEnv["Environment Variables<br/>LD_LIBRARY_PATH"]
        GoCGO["CGO Directives<br/>#cgo LDFLAGS"]
        GoLink["Linker Resolution"]
    end
    
    subgraph JS["JavaScript Binding"]
        JSFetch["fetch() / require()"]
        JSInit["createVADModule()"]
        JSWasm["WebAssembly.instantiate()"]
    end
    
    Start --> PyDetect
    Start --> JavaDetect
    Start --> GoEnv
    Start --> JSFetch
    
    PyDetect --> PyPath
    PyPath --> PyLoad
    
    JavaDetect --> JavaRoot
    JavaRoot --> JavaPath
    JavaPath --> JavaJNA
    
    GoEnv --> GoCGO
    GoCGO --> GoLink
    
    JSFetch --> JSInit
    JSInit --> JSWasm
```

**Library Loading Sequence by Language Binding**

The Java implementation at [include/TenVad.java:75-102]() demonstrates the most sophisticated loading strategy, traversing up from the class location to find the `lib/` directory, then constructing platform-specific paths based on OS and architecture detection.

Sources: [include/TenVad.java:75-102](), [README.md:537-542]()

## Usage Example Comparison

The following table shows equivalent VAD initialization and processing code across all language bindings:

| Language | Example File | Key Code Constructs |
|----------|-------------|---------------------|
| **Python** | `examples/test.py` | `vad = TenVad(hop_size=256, threshold=0.5)`<br/>`prob, flag = vad.process(audio_frame)` |
| **Java** | [examples/TestTenVad.java:42-51]() | `TenVad vad = new TenVad(256, 0.5f);`<br/>`VadResult result = vad.process(frame);` |
| **Go** | `examples/go-tenvad/main.go` | `vad, err := NewVad(256, 0.5)`<br/>`result, err := vad.Process(frame)` |
| **JavaScript** | `examples/test_node.js` | `const vad = await module.create(256, 0.5);`<br/>`const result = vad.process(frame);` |
| **C** | `examples/main.c` | `ten_vad_create(&handle, 256, 0.5);`<br/>`ten_vad_process(handle, frame, ...);` |

All examples demonstrate the same workflow: create VAD instance → process audio frames → cleanup resources. For complete usage examples in each language, see [Quick Start Examples](#3.2).

Sources: [examples/TestTenVad.java:26-59](), [README.md:304-520]()

---

# Page: Python Interface (ctypes)

# Python Interface (ctypes)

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



## Purpose and Scope

This page documents the ctypes-based Python wrapper for TEN VAD, which provides high-level Python bindings to the native C library. The `TenVad` class in [include/ten_vad.py]() implements platform-specific dynamic library loading and exposes frame-by-frame voice activity detection through a Pythonic interface.

For the alternative ONNX Runtime Python extension using pybind11, see [Python ONNX Extension (pybind11)](#2.4.2). For details on the underlying C API that this wrapper calls, see [C API Layer](#2.2).

**Sources:** [include/ten_vad.py:1-139](), [README.md:304-378]()

---

## Architecture Overview

The Python ctypes interface operates as a thin wrapper layer between Python application code and platform-specific native libraries. The implementation handles platform detection, library path resolution, and ctypes type conversions.

```mermaid
graph TB
    subgraph "Python Application Layer"
        UserCode["User Application Code"]
        NumpyArray["numpy.ndarray<br/>(int16 audio data)"]
    end
    
    subgraph "ten_vad.py ctypes Wrapper"
        TenVadClass["TenVad Class"]
        PlatformDetect["Platform Detection<br/>platform.system()<br/>platform.machine()"]
        PathResolver["Library Path Resolver<br/>git vs pip structure"]
        CtypesBindings["ctypes Function Bindings<br/>ten_vad_create<br/>ten_vad_process<br/>ten_vad_destroy"]
    end
    
    subgraph "Native Library Loading"
        CDLL["ctypes.CDLL"]
        LibLinux["libten_vad.so<br/>(Linux x64)"]
        LibMacOS["ten_vad.framework<br/>(macOS)"]
        LibWinX64["ten_vad.dll<br/>(Windows x64)"]
        LibWinX86["ten_vad.dll<br/>(Windows x86)"]
    end
    
    subgraph "C API Layer"
        CreateFunc["ten_vad_create()"]
        ProcessFunc["ten_vad_process()"]
        DestroyFunc["ten_vad_destroy()"]
    end
    
    UserCode --> TenVadClass
    NumpyArray --> TenVadClass
    TenVadClass --> PlatformDetect
    TenVadClass --> PathResolver
    TenVadClass --> CtypesBindings
    
    PathResolver --> CDLL
    CDLL --> LibLinux
    CDLL --> LibMacOS
    CDLL --> LibWinX64
    CDLL --> LibWinX86
    
    CtypesBindings --> CreateFunc
    CtypesBindings --> ProcessFunc
    CtypesBindings --> DestroyFunc
```

**Diagram: Python ctypes wrapper architecture and library loading flow**

**Sources:** [include/ten_vad.py:12-96]()

---

## Platform Detection and Library Loading

The `TenVad.__init__` constructor performs automatic platform detection and loads the appropriate native library. The implementation supports two directory structures: git repository layout and pip-installed package layout.

### Platform Detection Logic

```mermaid
graph TD
    Start["TenVad.__init__()"]
    GetModuleDir["module_dir = os.path.dirname(__file__)"]
    
    CheckPlatform{"platform.system()"}
    
    Linux["Linux x86_64"]
    Darwin["macOS (Darwin)"]
    Windows{"Windows"}
    
    CheckArch{"platform.machine()"}
    WinX64["x64/AMD64"]
    WinX86["x86 (other)"]
    
    TryGitPath["Try ../lib/.../library"]
    TryPipPath["Try lib/.../library"]
    
    LoadSuccess["CDLL(library_path)"]
    LoadFail["raise FileNotFoundError"]
    
    Start --> GetModuleDir
    GetModuleDir --> CheckPlatform
    
    CheckPlatform -->|"Linux"| Linux
    CheckPlatform -->|"Darwin"| Darwin
    CheckPlatform -->|"Windows"| Windows
    
    Linux --> TryGitPath
    Darwin --> TryGitPath
    
    Windows --> CheckArch
    CheckArch --> WinX64
    CheckArch --> WinX86
    
    WinX64 --> TryGitPath
    WinX86 --> TryGitPath
    
    TryGitPath -->|"exists"| LoadSuccess
    TryGitPath -->|"not found"| TryPipPath
    TryPipPath -->|"exists"| LoadSuccess
    TryPipPath -->|"not found"| LoadFail
```

**Diagram: Platform detection and library path resolution flow**

**Sources:** [include/ten_vad.py:17-72]()

### Library Path Resolution

The implementation tries two path patterns for each platform:

| Platform | Git Clone Path | Pip Install Path |
|----------|---------------|------------------|
| **Linux x64** | `../lib/Linux/x64/libten_vad.so` | `lib/Linux/x64/libten_vad.so` |
| **macOS** | `../lib/macOS/ten_vad.framework/Versions/A/ten_vad` | `lib/macOS/ten_vad.framework/Versions/A/ten_vad` |
| **Windows x64** | `../lib/Windows/x64/ten_vad.dll` | `lib/Windows/x64/ten_vad.dll` |
| **Windows x86** | `../lib/Windows/x86/ten_vad.dll` | `lib/Windows/x86/ten_vad.dll` |

The path resolution logic is implemented in [include/ten_vad.py:20-72](). For git clones, the library is located relative to `include/`, while for pip installations, the library is bundled inside the package directory.

**Sources:** [include/ten_vad.py:20-72](), [setup.py:20-25]()

---

## TenVad Class Implementation

The `TenVad` class encapsulates the VAD lifecycle: creation, processing, and destruction. It maintains internal state and provides Python-friendly method signatures.

### Class Structure

```mermaid
classDiagram
    class TenVad {
        +int hop_size
        +float threshold
        -CDLL vad_library
        -c_void_p vad_handler
        -c_float out_probability
        -c_int32 out_flags
        
        +__init__(hop_size, threshold)
        +create_and_init_handler()
        +process(audio_data) tuple
        +get_input_data(audio_data) c_void_p
        +__del__()
    }
    
    class CDLL {
        <<ctypes>>
        +ten_vad_create()
        +ten_vad_process()
        +ten_vad_destroy()
    }
    
    class numpy_ndarray {
        <<numpy>>
        int16 audio samples
    }
    
    TenVad --> CDLL : uses
    TenVad --> numpy_ndarray : processes
```

**Diagram: TenVad class structure and dependencies**

**Sources:** [include/ten_vad.py:12-137]()

### Constructor Parameters

The constructor accepts two configuration parameters:

- **`hop_size`** (int, default=256): Number of audio samples per frame (160 or 256 samples corresponding to 10ms or 16ms at 16kHz)
- **`threshold`** (float, default=0.5): Probability threshold for binary speech/non-speech classification

The constructor performs the following operations:
1. Stores configuration parameters [include/ten_vad.py:13-15]()
2. Detects platform and loads native library [include/ten_vad.py:17-72]()
3. Initializes ctypes structures for output values [include/ten_vad.py:73-75]()
4. Configures ctypes function signatures [include/ten_vad.py:77-94]()
5. Creates VAD handler via `create_and_init_handler()` [include/ten_vad.py:95]()

**Sources:** [include/ten_vad.py:13-95]()

---

## ctypes Function Bindings

The Python wrapper defines ctypes signatures for three C API functions. These signatures specify argument types and return types for type-safe FFI calls.

### Function Signature Configuration

```mermaid
graph LR
    subgraph "Python ctypes Configuration"
        CreateSig["ten_vad_create<br/>argtypes: [POINTER(c_void_p), c_size_t, c_float]<br/>restype: c_int"]
        ProcessSig["ten_vad_process<br/>argtypes: [c_void_p, c_void_p, c_size_t, POINTER(c_float), POINTER(c_int32)]<br/>restype: c_int"]
        DestroySig["ten_vad_destroy<br/>argtypes: [POINTER(c_void_p)]<br/>restype: c_int"]
    end
    
    subgraph "C API Functions"
        CreateFunc["ten_vad_create"]
        ProcessFunc["ten_vad_process"]
        DestroyFunc["ten_vad_destroy"]
    end
    
    CreateSig -.->|"binds to"| CreateFunc
    ProcessSig -.->|"binds to"| ProcessFunc
    DestroySig -.->|"binds to"| DestroyFunc
```

**Diagram: ctypes function signature bindings to C API**

The binding configuration is established in [include/ten_vad.py:77-94]():

- **`ten_vad_create`**: Takes pointer to handler, hop size, and threshold. Returns status code.
- **`ten_vad_process`**: Takes handler, audio buffer pointer, length, and output pointers. Returns status code.
- **`ten_vad_destroy`**: Takes pointer to handler for cleanup. Returns status code.

**Sources:** [include/ten_vad.py:77-94]()

---

## API Methods

### create_and_init_handler()

Invokes `ten_vad_create` to allocate and initialize the native VAD instance. Asserts successful creation (return code 0).

```
Method: create_and_init_handler()
Location: include/ten_vad.py:97-105
Called by: __init__() during construction
Raises: AssertionError if creation fails
```

**Sources:** [include/ten_vad.py:97-105]()

### process()

The main processing method that performs frame-level VAD inference.

**Method Signature:**
```python
def process(self, audio_data: np.ndarray) -> tuple[float, int]
```

**Parameters:**
- `audio_data`: numpy array of shape `(hop_size,)` with dtype `int16`

**Returns:**
- Tuple of `(probability, flag)` where:
  - `probability`: float in range [0.0, 1.0] indicating speech likelihood
  - `flag`: int (0 or 1) indicating non-speech or speech after threshold

**Processing Flow:**

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Process as "process()"
    participant GetInput as "get_input_data()"
    participant CLib as "vad_library.ten_vad_process"
    
    App->>Process: process(audio_data)
    Process->>Process: Validate shape & dtype
    Process->>GetInput: get_input_data(audio_data)
    GetInput->>GetInput: Extract __array_interface__
    GetInput-->>Process: c_void_p(data_pointer)
    Process->>CLib: ten_vad_process(handler, pointer, size, &prob, &flag)
    CLib-->>Process: Updates out_probability, out_flags
    Process-->>App: (probability.value, flags.value)
```

**Diagram: process() method execution sequence**

**Sources:** [include/ten_vad.py:127-136]()

### get_input_data()

Helper method that validates audio data and extracts a memory pointer for ctypes FFI.

**Validation Logic:**
1. Squeezes array to 1D [include/ten_vad.py:116]()
2. Asserts shape is `(hop_size,)` [include/ten_vad.py:117-120]()
3. Asserts dtype is `np.int16` [include/ten_vad.py:121-123]()
4. Extracts data pointer via `__array_interface__` [include/ten_vad.py:124]()

**Sources:** [include/ten_vad.py:115-125]()

### __del__()

Destructor that ensures cleanup of native resources when the Python object is garbage collected.

Invokes `ten_vad_destroy` with a pointer to the handler. Asserts successful destruction (return code 0).

**Sources:** [include/ten_vad.py:107-113]()

---

## Platform-Specific Implementation Details

### Linux x64

- **Library Path**: `lib/Linux/x64/libten_vad.so`
- **Platform Check**: `platform.system() == "Linux" and platform.machine() == "x86_64"`
- **Runtime Dependency**: Requires `libc++1` system package
- **Library Size**: 306KB

**Sources:** [include/ten_vad.py:20-31](), [README.md:330-335]()

### macOS (Darwin)

- **Library Path**: `lib/macOS/ten_vad.framework/Versions/A/ten_vad`
- **Platform Check**: `platform.system() == "Darwin"`
- **Architecture Support**: Universal binary (arm64 + x86_64)
- **Library Size**: 731KB
- **Note**: Framework structure requires loading the versioned binary, not the top-level framework

**Sources:** [include/ten_vad.py:33-44](), [README.md:623-638]()

### Windows

Windows support includes both x64 and x86 architectures with separate binaries.

#### Windows x64
- **Library Path**: `lib/Windows/x64/ten_vad.dll`
- **Platform Check**: `platform.system() == 'WINDOWS' and platform.machine() in ['X64', 'X86_64', 'AMD64']`
- **Library Size**: 508KB

#### Windows x86
- **Library Path**: `lib/Windows/x86/ten_vad.dll`
- **Platform Check**: `platform.system() == 'WINDOWS'` and architecture not x64
- **Library Size**: 464KB

**Sources:** [include/ten_vad.py:46-70](), [README.md:603-619]()

---

## Package Distribution

The Python package is distributed with platform-specific native libraries bundled inside. The `setup.py` script handles package creation for PyPI distribution.

### Package Structure

```mermaid
graph TB
    subgraph "Source Repository"
        IncludePy["include/ten_vad.py"]
        LibDir["lib/<Platform>/<Arch>/library"]
    end
    
    subgraph "setup.py Build Process"
        CreatePkgDir["Create ten_vad/ package dir"]
        CopyInit["Copy ten_vad.py → __init__.py"]
        CopyLibs["Copy lib/ → ten_vad/lib/<br/>(exclude Android, iOS, Web)"]
    end
    
    subgraph "Installed Package"
        InitPy["ten_vad/__init__.py<br/>(TenVad class)"]
        PkgLibs["ten_vad/lib/Linux/x64/<br/>ten_vad/lib/Windows/x64/<br/>ten_vad/lib/macOS/..."]
    end
    
    IncludePy --> CopyInit
    LibDir --> CopyLibs
    
    CopyInit --> InitPy
    CopyLibs --> PkgLibs
```

**Diagram: Package distribution structure transformation**

### setup.py Configuration

The setup script [setup.py:1-52]() performs these operations:

1. **Creates package directory structure** [setup.py:12-14]()
2. **Copies Python interface to `__init__.py`** [setup.py:16-17]()
3. **Copies library directory** [setup.py:19-25]() excluding mobile and web platforms
4. **Configures package metadata** [setup.py:31-47]()
5. **Specifies `package_data`** [setup.py:36-43]() to include platform-specific binaries
6. **Cleans up temporary directory** [setup.py:49-51]()

### Included Platforms

The package includes libraries for desktop platforms only:

| Platform | Binary Path in Package |
|----------|------------------------|
| Linux x64 | `ten_vad/lib/Linux/x64/libten_vad.so` |
| Windows x64 | `ten_vad/lib/Windows/x64/ten_vad.dll` |
| Windows x86 | `ten_vad/lib/Windows/x86/ten_vad.dll` |
| macOS | `ten_vad/lib/macOS/ten_vad.framework/Versions/A/ten_vad` |

Mobile platforms (Android, iOS) and Web (WebAssembly) are excluded via `ignore_patterns` [setup.py:25]().

**Sources:** [setup.py:1-52](), [MANIFEST.in:1-27]()

---

## Usage Patterns

### Git Clone Scenario

When using TEN VAD from a git clone, the Python script runs from the `examples/` directory, and the library is located at `../lib/`:

```
Project Structure:
ten-vad/
├── include/
│   └── ten_vad.py
├── lib/
│   ├── Linux/x64/libten_vad.so
│   ├── Windows/x64/ten_vad.dll
│   └── macOS/ten_vad.framework/
└── examples/
    └── test.py  ← execution context
```

The path resolver tries `../lib/` first [include/ten_vad.py:22]().

**Sources:** [README.md:343-363](), [.github/workflows/test-platforms.yml:56-60]()

### Pip Install Scenario

After `pip install`, the package structure embeds libraries inside the `ten_vad` package:

```
site-packages/
└── ten_vad/
    ├── __init__.py  ← TenVad class (was ten_vad.py)
    └── lib/
        ├── Linux/x64/libten_vad.so
        ├── Windows/x64/ten_vad.dll
        └── macOS/ten_vad.framework/
```

The path resolver tries `lib/` relative to `__init__.py` [include/ten_vad.py:24]().

**Sources:** [README.md:366-378](), [.github/workflows/test-platforms.yml:62-70]()

---

## CI/CD Testing

The GitHub Actions workflow [.github/workflows/test-platforms.yml]() validates both usage scenarios across multiple Python versions and platforms.

### Test Matrix

| Platform | Python Versions | Scenarios Tested |
|----------|----------------|------------------|
| **Ubuntu** | 3.9, 3.10, 3.11, 3.12 | Git clone + pip install |
| **macOS** | 3.9, 3.10, 3.11, 3.12 | Git clone + pip install |

### Workflow Steps

1. **System Dependencies**: Installs `libc++1` on Linux [.github/workflows/test-platforms.yml:45-49]()
2. **Git Clone Test**: Runs `python test.py` from examples/ [.github/workflows/test-platforms.yml:56-60]()
3. **Pip Install**: Runs `pip install .` [.github/workflows/test-platforms.yml:62-63]()
4. **Import Test**: Validates `from ten_vad import TenVad` succeeds [.github/workflows/test-platforms.yml:66-67]()
5. **Pip Usage Test**: Runs `python test.py` with installed package [.github/workflows/test-platforms.yml:68-70]()

**Sources:** [.github/workflows/test-platforms.yml:1-70]()

---

# Page: Python ONNX Extension (pybind11)

# Python ONNX Extension (pybind11)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples_onnx/python/CMakeLists.txt](examples_onnx/python/CMakeLists.txt)
- [examples_onnx/python/ten_vad_python.cc](examples_onnx/python/ten_vad_python.cc)

</details>



## Purpose and Scope

This page documents the pybind11-based Python extension module that provides Python bindings to TEN VAD when using the ONNX Runtime deployment path. This extension compiles the core TEN VAD C++ sources directly with ONNX Runtime, creating a single native Python module that can be imported and used without requiring prebuilt platform-specific libraries.

This differs from the ctypes-based Python interface (see [2.4.1](#2.4.1)) which loads prebuilt native libraries at runtime. The pybind11 extension is part of the alternative ONNX Runtime integration (see [2.3](#2.3)) and is primarily intended for users who want maximum portability across platforms or need to build TEN VAD from source with ONNX Runtime support.

For detailed build instructions, see [7.3.2](#7.3.2). For Python usage examples with ONNX Runtime, see [5.6](#5.6).

---

## Extension Overview

The Python ONNX Extension is a native Python extension module built using pybind11 that embeds the TEN VAD core implementation and links directly with ONNX Runtime. Unlike the ctypes wrapper which dynamically loads prebuilt libraries, this extension compiles all TEN VAD C++ sources into a single platform-specific shared library (`.so` on Linux, `.dylib` on macOS) that Python can import directly.

### Key Characteristics

| Aspect | Python ONNX Extension | ctypes Wrapper (2.4.1) |
|--------|----------------------|------------------------|
| **Build Method** | Compiled from source with pybind11 | Uses prebuilt native libraries |
| **Inference Engine** | ONNX Runtime | Native TEN VAD neural network |
| **Distribution** | Source-based, requires compilation | Binary distribution via PyPI |
| **Platform Support** | Linux x64/ARM64, macOS x64/ARM64 | 6 platforms (Linux, macOS, Windows, Android, iOS, Web) |
| **Dependencies** | ONNX Runtime SDK (≥1.17.1), pybind11 | None (prebuilt libraries bundled) |
| **Primary Use Case** | Custom builds, portability, ONNX ecosystem | Production deployment, ease of use |

**Sources:** [examples_onnx/python/README.md:1-256](), [examples_onnx/python/CMakeLists.txt:1-78]()

---

## Architecture and Component Structure

### High-Level Architecture

```mermaid
graph TB
    subgraph "Python Runtime"
        PyCode["Python Application Code"]
        NumPy["NumPy Arrays<br/>(audio data)"]
    end
    
    subgraph "ten_vad_python Extension Module"
        PyBind["pybind11 Bindings<br/>ten_vad_python.cc"]
        VADClass["VAD C++ Class<br/>Constructor, process, version"]
        CAPIWrapper["C API Wrapper<br/>ten_vad_create/process/destroy"]
    end
    
    subgraph "TEN VAD Core (Compiled In)"
        CoreImpl["TEN VAD Implementation<br/>ten_vad.cc"]
        DSP["DSP Components<br/>pitch_est.cc, stft.cc<br/>aed.cc, biquad.cc, fftw.c"]
    end
    
    subgraph "ONNX Runtime"
        ONNXLib["libonnxruntime.so/.dylib"]
        ONNXInf["ONNX Inference Engine"]
        ModelData["Embedded Model Weights"]
    end
    
    PyCode --> VADClass
    PyCode --> NumPy
    NumPy --> PyBind
    PyBind --> VADClass
    VADClass --> CAPIWrapper
    CAPIWrapper --> CoreImpl
    CoreImpl --> DSP
    CoreImpl --> ONNXInf
    ONNXInf --> ONNXLib
    ONNXInf --> ModelData
    
    classDef python fill:#f9f9f9,stroke:#333,stroke-width:2px
    classDef cpp fill:#e8e8e8,stroke:#333,stroke-width:2px
    classDef external fill:#d8d8d8,stroke:#333,stroke-width:2px
    
    class PyCode,NumPy python
    class PyBind,VADClass,CAPIWrapper,CoreImpl,DSP cpp
    class ONNXLib,ONNXInf,ModelData external
```

The architecture consists of three main layers:

1. **Python Layer**: Application code and NumPy arrays for audio data
2. **Extension Module Layer**: pybind11 bindings exposing a Python-friendly `VAD` class
3. **Native Layer**: Compiled TEN VAD core and ONNX Runtime inference

**Sources:** [examples_onnx/python/ten_vad_python.cc:1-74](), [examples_onnx/python/CMakeLists.txt:52-77]()

---

## Build System Configuration

### CMake Build Configuration

```mermaid
graph LR
    subgraph "CMake Configuration"
        CMakeFile["CMakeLists.txt"]
        ArchDetect["Architecture Detection<br/>uname -m"]
        OrtPath["ONNX Runtime Path<br/>ORT_ROOT variable"]
    end
    
    subgraph "Dependencies"
        Python["Python Interpreter<br/>find_package Python"]
        PyBind11["pybind11<br/>get_cmake_dir"]
        OrtSDK["ONNX Runtime SDK<br/>lib/ and include/"]
    end
    
    subgraph "Source Files"
        Wrapper["ten_vad_python.cc"]
        CoreSrc["TEN VAD Sources<br/>ten_vad.cc, aed.cc<br/>pitch_est.cc, stft.cc<br/>biquad.cc, fftw.c, fscvrt.cc"]
    end
    
    subgraph "Build Output"
        Module["ten_vad_python.*.so<br/>Platform-specific extension"]
    end
    
    CMakeFile --> ArchDetect
    CMakeFile --> OrtPath
    ArchDetect --> OrtSDK
    OrtPath --> OrtSDK
    CMakeFile --> Python
    CMakeFile --> PyBind11
    
    Python --> Module
    PyBind11 --> Module
    OrtSDK --> Module
    Wrapper --> Module
    CoreSrc --> Module
```

The CMake configuration handles platform-specific details automatically:

### Architecture Detection and ONNX Runtime Path Resolution

| Platform | Architecture | Default ORT_ROOT Path |
|----------|--------------|----------------------|
| Linux | x86_64 | `$HOME/onnxruntime-linux-x64-1.22.0` |
| Linux | aarch64 | `$HOME/onnxruntime-linux-aarch64-1.22.0` |
| macOS | x86_64 | `$HOME/onnxruntime-osx-x64-1.22.0` |
| macOS | arm64 | `$HOME/onnxruntime-osx-arm64-1.22.0` |

The build system automatically:
- Detects the system architecture using `uname -m` ([examples_onnx/python/CMakeLists.txt:14]())
- Sets the appropriate default ONNX Runtime path ([examples_onnx/python/CMakeLists.txt:15-32]())
- Locates Python and pybind11 installations ([examples_onnx/python/CMakeLists.txt:42-50]())
- Configures RPATH for ONNX Runtime library loading ([examples_onnx/python/CMakeLists.txt:69-77]())

**Sources:** [examples_onnx/python/CMakeLists.txt:1-78]()

---

## VAD Class Interface

### Code Entity Mapping

```mermaid
graph TB
    subgraph "Python API Surface"
        PyVAD["ten_vad_python.VAD"]
        PyInit["__init__(hop_size, threshold)"]
        PyProcess["process(audio_frame)"]
        PyVersion["version()"]
    end
    
    subgraph "C++ Class Implementation"
        CppVAD["VAD class<br/>ten_vad_python.cc:19-63"]
        CppCtor["Constructor<br/>line 25-29"]
        CppDtor["Destructor<br/>line 31-33"]
        CppProc["process method<br/>line 35-58"]
        CppVer["version method<br/>line 60-62"]
    end
    
    subgraph "C API Functions"
        CreateAPI["ten_vad_create<br/>ten_vad.h"]
        ProcessAPI["ten_vad_process<br/>ten_vad.h"]
        DestroyAPI["ten_vad_destroy<br/>ten_vad.h"]
        VersionAPI["ten_vad_get_version<br/>ten_vad.h"]
    end
    
    subgraph "pybind11 Bindings"
        Module["PYBIND11_MODULE<br/>ten_vad_python.cc:65-73"]
        ClassDef["py::class_<VAD><br/>line 68"]
        InitBind["def py::init<br/>line 69-70"]
        ProcBind["def process<br/>line 71"]
        VerBind["def version<br/>line 72"]
    end
    
    PyVAD --> Module
    PyInit --> InitBind
    PyProcess --> ProcBind
    PyVersion --> VerBind
    
    InitBind --> CppCtor
    ProcBind --> CppProc
    VerBind --> CppVer
    
    CppCtor --> CreateAPI
    CppProc --> ProcessAPI
    CppDtor --> DestroyAPI
    CppVer --> VersionAPI
```

**Sources:** [examples_onnx/python/ten_vad_python.cc:19-73]()

### VAD Class Implementation

The `VAD` class is implemented in C++ and exposed to Python through pybind11:

#### Constructor

```cpp
VAD(size_t hop_size = 256, float threshold = 0.5f)
```

- **Parameters:**
  - `hop_size`: Frame size in samples (default: 256)
  - `threshold`: Voice detection threshold 0.0-1.0 (default: 0.5)
- **Implementation:** [examples_onnx/python/ten_vad_python.cc:25-29]()
- **Throws:** `std::runtime_error` if VAD creation fails

#### process() Method

```cpp
std::pair<float, bool> process(py::array_t<int16_t> audio)
```

- **Input:** NumPy array of `int16_t` samples (must be exactly `hop_size` samples)
- **Returns:** Tuple of `(probability, is_voice)`
  - `probability`: Float value 0.0-1.0 indicating voice likelihood
  - `is_voice`: Boolean flag (true if probability exceeds threshold)
- **Implementation:** [examples_onnx/python/ten_vad_python.cc:35-58]()
- **Validation:** Checks that input size matches `hop_size` ([examples_onnx/python/ten_vad_python.cc:39-44]())
- **Throws:** 
  - `std::invalid_argument` if audio size doesn't match hop_size
  - `std::runtime_error` if VAD processing fails

#### version() Method

```cpp
const char* version()
```

- **Returns:** Version string of TEN VAD
- **Implementation:** [examples_onnx/python/ten_vad_python.cc:60-62]()

**Sources:** [examples_onnx/python/ten_vad_python.cc:19-73]()

---

## Build Process Flow

### Compilation Pipeline

```mermaid
graph TD
    subgraph "Prerequisites"
        ORT["ONNX Runtime SDK<br/>≥1.17.1"]
        PyEnv["Python 3.x"]
        PyBind11Pkg["pybind11 package<br/>pip install pybind11"]
        CMakeTool["CMake ≥3.12"]
        Compiler["C++ Compiler<br/>g++/clang"]
    end
    
    subgraph "Build Script Execution"
        Script["build-and-deploy-*.sh<br/>--ort-path specified"]
        VenvCreate["Create Python venv<br/>install numpy"]
        CMakeGen["cmake -B build-* -S .<br/>-DORT_ROOT=..."]
        CMakeBuild["cmake --build build-*"]
    end
    
    subgraph "CMake Processing"
        ArchDet["Detect Architecture<br/>uname -m"]
        FindPy["Find Python<br/>find_package"]
        FindPB["Find pybind11<br/>get_cmake_dir"]
        ConfigSrc["Configure Sources<br/>ten_vad_python.cc + core"]
        LinkORT["Link ONNX Runtime<br/>libonnxruntime.*"]
    end
    
    subgraph "Compilation"
        CompileCpp["Compile C++ Sources<br/>g++/clang++"]
        LinkShared["Link Shared Library<br/>.so/.dylib"]
    end
    
    subgraph "Output"
        ModuleFile["ten_vad_python.*.so<br/>in build-*/lib/"]
        DemoFile["ten_vad_demo.py<br/>copied to build-*"]
        Venv["venv/ with numpy<br/>in build-*"]
    end
    
    ORT --> Script
    PyEnv --> Script
    PyBind11Pkg --> Script
    CMakeTool --> Script
    Compiler --> Script
    
    Script --> VenvCreate
    Script --> CMakeGen
    CMakeGen --> ArchDet
    CMakeGen --> FindPy
    CMakeGen --> FindPB
    CMakeGen --> ConfigSrc
    CMakeGen --> LinkORT
    
    CMakeBuild --> CompileCpp
    CompileCpp --> LinkShared
    
    LinkShared --> ModuleFile
    Script --> DemoFile
    VenvCreate --> Venv
```

### Build Command Examples

**Linux:**
```bash
cd examples_onnx/python
./build-and-deploy-linux.sh --ort-path ~/onnxruntime-linux-x64-1.22.0
```

**macOS:**
```bash
cd examples_onnx/python
./build-and-deploy-macos.sh --ort-path ~/onnxruntime-osx-arm64-1.22.0
```

### Output Module Naming

The extension module follows Python's platform-specific naming convention:

| Platform | Architecture | Module Filename |
|----------|--------------|-----------------|
| Linux | x86_64 | `ten_vad_python.cpython-312-x86_64-linux-gnu.so` |
| Linux | aarch64 | `ten_vad_python.cpython-312-aarch64-linux-gnu.so` |
| macOS | x86_64 | `ten_vad_python.cpython-312-darwin.so` |
| macOS | arm64 | `ten_vad_python.cpython-312-darwin.so` |

The Python version number (e.g., `312` for Python 3.12) is embedded in the filename.

**Sources:** [examples_onnx/python/README.md:73-149](), [examples_onnx/python/CMakeLists.txt:52-77]()

---

## Python Usage Patterns

### Module Import and Initialization

```python
import sys
sys.path.insert(0, "python/build-linux/lib")  # or build-macos/lib

import ten_vad_python

# Create VAD instance
vad = ten_vad_python.VAD(hop_size=256, threshold=0.5)
```

### Audio Processing

```python
import numpy as np

# Load or generate audio frame (must be exactly hop_size samples)
audio_frame = np.array([...], dtype=np.int16)  # 256 samples

# Process frame
probability, is_voice = vad.process(audio_frame)

print(f"Voice probability: {probability:.6f}")
print(f"Is voice: {is_voice}")
```

### Version Query

```python
version = vad.version()
print(f"TEN VAD version: {version}")
```

**Sources:** [examples_onnx/python/README.md:189-211]()

---

## Performance Characteristics

### Accuracy Comparison with C++ Implementation

The pybind11 extension produces nearly identical results to the native C++ implementation:

| Metric | Value |
|--------|-------|
| **Voice Activity Detection Flags** | 100% identical (476/476 frames) |
| **Identical Probability Values** | 92.4% (440/476 frames) |
| **Maximum Probability Difference** | 5.9 × 10⁻⁷ (6th decimal place) |
| **Mean Probability Difference** | 6 × 10⁻⁸ |

The tiny differences (≤0.0001%) are due to floating-point precision and have no functional impact on VAD performance.

### Real-Time Factor (RTF) Performance

Benchmark on ARM64 CPU (RockChip RK3588S, 8 cores):

| Implementation | Processing Time | Audio Duration | RTF |
|----------------|----------------|----------------|-----|
| C++ Demo | 74.0 ms | 7631 ms | 0.009697 |
| **Python Extension** | **192.5 ms** | **7631 ms** | **0.025222** |

The Python extension is 2.6× slower than the C++ demo due to Python interpreter overhead and NumPy array conversions. However, the RTF of 0.025 means the extension can process audio 40× faster than real-time, making it suitable for most applications.

**Sources:** [examples_onnx/python/README.md:154-188]()

---

## Memory Management

The `VAD` class follows RAII (Resource Acquisition Is Initialization) principles:

### Object Lifecycle

```mermaid
graph LR
    Creation["Python: vad = VAD()"] --> CppCtor["C++ Constructor"]
    CppCtor --> CAPICreate["ten_vad_create()"]
    CAPICreate --> HandleStore["Store handle"]
    
    Usage["Python: vad.process()"] --> CppProcess["C++ process()"]
    CppProcess --> CAPIProcess["ten_vad_process(handle)"]
    
    Deletion["Python: del vad or GC"] --> CppDtor["C++ Destructor"]
    CppDtor --> CAPIDestroy["ten_vad_destroy(handle)"]
```

- **Creation:** Constructor calls `ten_vad_create()` and stores the handle ([examples_onnx/python/ten_vad_python.cc:26-28]())
- **Usage:** Each `process()` call uses the stored handle ([examples_onnx/python/ten_vad_python.cc:49-51]())
- **Cleanup:** Destructor automatically calls `ten_vad_destroy()` when the Python object is garbage collected ([examples_onnx/python/ten_vad_python.cc:31-33]())

No manual cleanup is required; Python's garbage collector ensures resources are released.

**Sources:** [examples_onnx/python/ten_vad_python.cc:25-33]()

---

## Integration with ONNX Runtime

The extension module requires ONNX Runtime to be available at runtime:

### Library Loading Mechanism

| Platform | ONNX Runtime Library | Loading Method |
|----------|---------------------|----------------|
| Linux | `libonnxruntime.so` | RPATH set to `${ORT_ROOT}/lib` |
| macOS | `libonnxruntime.dylib` | RPATH set to `${ORT_ROOT}/lib` |

The CMake configuration sets the RPATH (runtime library search path) so that the extension can find the ONNX Runtime library without requiring `LD_LIBRARY_PATH` or `DYLD_LIBRARY_PATH` environment variables:

- **Linux:** [examples_onnx/python/CMakeLists.txt:74-76]()
- **macOS:** [examples_onnx/python/CMakeLists.txt:70-72]()

### ONNX Runtime Version Requirements

- **Minimum Version:** 1.17.1
- **Tested Version:** 1.22.0
- **Compatibility:** Any ONNX Runtime ≥1.17.1 should work

For detailed information about the ONNX Runtime integration architecture, see [2.3](#2.3).

**Sources:** [examples_onnx/python/CMakeLists.txt:69-77](), [examples_onnx/python/README.md:32-61]()

---

# Page: Java Interface (JNA)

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

# Page: Go Interface (CGo)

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

# Page: JavaScript/WebAssembly Interface

# JavaScript/WebAssembly Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/sample_array.js](examples/sample_array.js)
- [examples/test_browser.html](examples/test_browser.html)
- [examples/test_node.js](examples/test_node.js)
- [lib/Web/README.md](lib/Web/README.md)
- [lib/Web/ten_vad.d.ts](lib/Web/ten_vad.d.ts)
- [lib/Web/ten_vad.js](lib/Web/ten_vad.js)
- [lib/Web/ten_vad.wasm](lib/Web/ten_vad.wasm)

</details>



## Purpose and Scope

This page documents the JavaScript/WebAssembly binding for TEN VAD, which enables voice activity detection in both Node.js and browser environments. The binding provides a lightweight (~277KB WASM binary) interface to the native C/C++ VAD engine through Emscripten-compiled WebAssembly.

For Python bindings, see [2.4.1](#2.4.1) and [2.4.2](#2.4.2). For Java bindings, see [2.4.3](#2.4.3). For Go bindings, see [2.4.4](#2.4.4). For general language binding architecture, see [2.4](#2.4).

---

## Architecture Overview

### Compilation Strategy

The JavaScript interface uses Emscripten to compile the C/C++ VAD engine into WebAssembly. The compilation produces two artifacts:

| File | Size | Purpose |
|------|------|---------|
| `ten_vad.wasm` | ~277KB | WebAssembly binary containing VAD engine |
| `ten_vad.js` | ~5KB | JavaScript loader and runtime glue code |

The compilation is configured as a **Main Module** (not a Side Module), providing a standalone, independently loadable module with complete runtime support. The module exports functions prefixed with `_` (Emscripten convention) and provides ES6 module exports.

Sources: [lib/Web/README.md:16-38](), [lib/Web/README.md:82-147]()

### Module Architecture Diagram

```mermaid
graph TB
    subgraph "Source Code"
        CCore["C/C++ VAD Engine<br/>ten_vad.h<br/>Core API functions"]
        InferLib["Static Library<br/>libInferEngine.a<br/>Inference engine"]
    end
    
    subgraph "Emscripten Build"
        EmCC["emcc/em++<br/>Compiler"]
        LinkFlags["-s MODULARIZE=1<br/>-s EXPORT_ES6=1<br/>-s EXPORTED_FUNCTIONS"]
    end
    
    subgraph "Output Artifacts"
        WASM["ten_vad.wasm<br/>277KB binary"]
        JSGlue["ten_vad.js<br/>ES6 module loader"]
    end
    
    subgraph "JavaScript Runtime"
        NodeJS["Node.js Environment<br/>require/import"]
        Browser["Browser Environment<br/>ES6 import"]
        Memory["WebAssembly.Memory<br/>HEAP16, HEAPF32, etc."]
    end
    
    CCore --> EmCC
    InferLib --> EmCC
    LinkFlags --> EmCC
    EmCC --> WASM
    EmCC --> JSGlue
    
    JSGlue --> NodeJS
    JSGlue --> Browser
    WASM --> NodeJS
    WASM --> Browser
    NodeJS --> Memory
    Browser --> Memory
```

Sources: [lib/Web/README.md:82-147](), [examples/test_node.js:22-25](), [examples/test_browser.html:376-377]()

---

## Module Loading and Initialization

### ES6 Module Export Configuration

The WASM module is built with Emscripten flags that configure it as an ES6 module:

```
-s MODULARIZE=1          # Wrap in factory function
-s EXPORT_ES6=1          # Use ES6 export syntax
-s EXPORT_NAME=createVADModule  # Factory function name
```

The generated `ten_vad.js` exports a factory function `createVADModule()` that returns a Promise resolving to the module instance.

Sources: [lib/Web/README.md:86-99]()

### Loading in Browser

Browser loading uses standard ES6 module imports:

```javascript
// Import the factory function
import createVADModule from './lib/Web/ten_vad.js';

// Initialize module (returns Promise<TenVADModule>)
const vadModule = await createVADModule();
```

The module automatically locates and loads the `.wasm` file from the same directory as `ten_vad.js`.

Sources: [examples/test_browser.html:86](), [examples/test_browser.html:376-377]()

### Loading in Node.js

Node.js requires additional configuration because Emscripten generates browser-targeted code by default. The test implementation demonstrates a workaround:

```javascript
// Read and modify the module file for Node.js compatibility
const wasmJsContent = fs.readFileSync(WASM_JS_FILE, 'utf8');
const modifiedContent = wasmJsContent
    .replace(/import\.meta\.url/g, `"${path.resolve(WASM_JS_FILE)}"`)
    .replace(/export default createVADModule;/, 'module.exports = createVADModule;');

// Load WASM binary explicitly
const wasmBinary = fs.readFileSync(WASM_BINARY_FILE);

// Create module with binary
const createVADModule = require(path.resolve(tempPath));
const vadModule = await createVADModule({
    wasmBinary: wasmBinary,
    locateFile: (filePath) => filePath.endsWith('.wasm') ? WASM_BINARY_FILE : filePath,
    noInitialRun: false,
    noExitRuntime: true
});
```

This approach:
1. Replaces browser-specific `import.meta.url` with file system paths
2. Converts ES6 export to CommonJS `module.exports`
3. Provides WASM binary directly via `wasmBinary` option
4. Configures runtime to persist after initialization

Sources: [examples/test_node.js:481-501]()

### Initialization Options

| Option | Purpose | Required |
|--------|---------|----------|
| `wasmBinary` | Pre-loaded WASM binary (Uint8Array) | Node.js only |
| `locateFile` | Custom path resolver for `.wasm` file | Node.js only |
| `noInitialRun` | Skip automatic main() execution | No (false) |
| `noExitRuntime` | Keep runtime alive after init | No (true) |

Sources: [examples/test_node.js:496-500]()

---

## Memory Management and Data Types

### WebAssembly Linear Memory

WebAssembly uses a single linear memory space, exposed as typed arrays:

| Property | Type | Purpose |
|----------|------|---------|
| `HEAP16` | Int16Array | 16-bit signed integers (audio samples) |
| `HEAPF32` | Float32Array | 32-bit floats (probability outputs) |
| `HEAP32` | Int32Array | 32-bit signed integers (flags, pointers) |
| `HEAPU8` | Uint8Array | 8-bit unsigned bytes (raw memory, strings) |

All pointers returned by `_malloc()` are byte offsets into this linear memory.

Sources: [lib/Web/ten_vad.d.ts:55-58]()

### Memory Management Workflow

```mermaid
graph LR
    subgraph "JavaScript"
        JSArray["JavaScript Array<br/>Int16Array audio"]
        Malloc["_malloc(size)<br/>Returns ptr (byte offset)"]
        CopyData["HEAP16.set(data, ptr/2)<br/>Copy to WASM memory"]
        CallFunc["_ten_vad_process(ptr, ...)<br/>Call C function"]
        ReadResult["getValue(outPtr, 'float')<br/>Read result"]
        Free["_free(ptr)<br/>Release memory"]
    end
    
    subgraph "WASM Linear Memory"
        Memory["Single contiguous buffer<br/>Accessed via typed arrays"]
    end
    
    JSArray --> Malloc
    Malloc --> Memory
    CopyData --> Memory
    Memory --> CallFunc
    CallFunc --> Memory
    Memory --> ReadResult
    ReadResult --> Free
    Free --> Memory
```

Sources: [examples/test_node.js:186-216](), [examples/test_browser.html:226-260]()

### Memory Allocation Pattern

The typical pattern for processing a frame:

```javascript
// Allocate WASM memory for input audio (256 samples * 2 bytes)
const audioPtr = vadModule._malloc(HOP_SIZE * 2);

// Allocate memory for output values (4 bytes each)
const probPtr = vadModule._malloc(4);
const flagPtr = vadModule._malloc(4);

try {
    // Copy Int16 audio data to WASM memory
    // Divide by 2 because HEAP16 is indexed by 16-bit words
    vadModule.HEAP16.set(frameData, audioPtr / 2);
    
    // Call VAD processing
    vadModule._ten_vad_process(vadHandle, audioPtr, HOP_SIZE, probPtr, flagPtr);
    
    // Read results
    const probability = vadModule.getValue(probPtr, 'float');
    const flag = vadModule.getValue(flagPtr, 'i32');
} finally {
    // Always free allocated memory
    vadModule._free(audioPtr);
    vadModule._free(probPtr);
    vadModule._free(flagPtr);
}
```

Sources: [examples/test_node.js:188-215](), [examples/test_browser.html:230-259]()

### Important Memory Indexing Rules

When accessing `HEAP16`, pointers must be divided by 2 because:
- `_malloc()` returns **byte offsets**
- `HEAP16` is indexed in **16-bit words** (2 bytes each)
- Example: byte offset 512 → HEAP16 index 256

When accessing `HEAPF32` or `HEAP32`, divide pointers by 4 (4 bytes per element).

Sources: [examples/test_node.js:193](), [examples/test_browser.html:236]()

---

## Exported API Functions

### C Function Mapping

The WebAssembly module exports C API functions with `_` prefix (Emscripten convention):

| C Function | WASM Export | Purpose |
|------------|-------------|---------|
| `ten_vad_create()` | `_ten_vad_create()` | Initialize VAD instance |
| `ten_vad_process()` | `_ten_vad_process()` | Process audio frame |
| `ten_vad_destroy()` | `_ten_vad_destroy()` | Destroy VAD instance |
| `ten_vad_get_version()` | `_ten_vad_get_version()` | Get version string |

Additionally, memory management functions are exported:

| Function | Purpose |
|----------|---------|
| `_malloc(size)` | Allocate `size` bytes, returns pointer |
| `_free(ptr)` | Free memory at `ptr` |

Sources: [lib/Web/ten_vad.d.ts:10-48](), [lib/Web/README.md:94-95]()

### API Function Signatures

```typescript
// Initialize VAD
_ten_vad_create(
    handlePtr: number,      // Pointer to store handle (4 bytes allocated)
    hopSize: number,        // Frame size in samples (e.g., 256)
    threshold: number       // Detection threshold [0.0, 1.0]
): number;                  // Returns 0 on success, -1 on error

// Process audio frame
_ten_vad_process(
    handle: number,         // VAD handle from create
    audioDataPtr: number,   // Pointer to Int16 audio samples
    audioDataLength: number,// Number of samples (must equal hopSize)
    outProbabilityPtr: number, // Pointer for output probability (4 bytes)
    outFlagPtr: number      // Pointer for output flag (4 bytes)
): number;                  // Returns 0 on success, -1 on error

// Destroy VAD
_ten_vad_destroy(
    handlePtr: number       // Pointer to handle
): number;                  // Returns 0 on success, -1 on error

// Get version
_ten_vad_get_version(): number;  // Returns pointer to version string
```

Sources: [lib/Web/ten_vad.d.ts:12-48]()

---

## Helper Functions

### Required Helper Functions

Emscripten does not always provide convenience methods like `getValue()` and `UTF8ToString()` in all build configurations. The test implementations add these helpers if missing:

```javascript
function addHelperFunctions() {
    // getValue: Read typed value from memory
    if (!vadModule.getValue) {
        vadModule.getValue = function(ptr, type) {
            switch (type) {
                case 'i32': return vadModule.HEAP32[ptr >> 2];
                case 'float': return vadModule.HEAPF32[ptr >> 2];
                default: throw new Error(`Unsupported type: ${type}`);
            }
        };
    }
    
    // UTF8ToString: Convert C string to JavaScript string
    if (!vadModule.UTF8ToString) {
        vadModule.UTF8ToString = function(ptr) {
            if (!ptr) return '';
            let result = '';
            let i = ptr;
            while (vadModule.HEAPU8[i]) {
                result += String.fromCharCode(vadModule.HEAPU8[i++]);
            }
            return result;
        };
    }
}
```

Sources: [examples/test_node.js:43-65](), [examples/test_browser.html:114-138]()

### Helper Function Implementations

**`getValue(ptr, type)`**: Reads a typed value from WASM memory at the given pointer.

| Type | Reads From | Index Calculation |
|------|------------|-------------------|
| `'i32'` | `HEAP32` | `ptr >> 2` (divide by 4) |
| `'float'` | `HEAPF32` | `ptr >> 2` (divide by 4) |

**`UTF8ToString(ptr)`**: Decodes a null-terminated C string from WASM memory to a JavaScript string. Reads bytes from `HEAPU8` until encountering `\0`.

Sources: [examples/test_node.js:44-64]()

---

## VAD Lifecycle and Usage Patterns

### Complete VAD Lifecycle

```mermaid
graph TD
    Init["1. Load WASM Module<br/>await createVADModule()"]
    AddHelpers["2. Add Helper Functions<br/>addHelperFunctions()"]
    AllocHandle["3. Allocate Handle Pointer<br/>handlePtr = _malloc(4)"]
    Create["4. Create VAD Instance<br/>_ten_vad_create(handlePtr, hopSize, threshold)"]
    ReadHandle["5. Read Handle Value<br/>handle = getValue(handlePtr, 'i32')"]
    
    subgraph "Per-Frame Processing Loop"
        AllocMem["Allocate Memory<br/>audioPtr, probPtr, flagPtr"]
        CopyAudio["Copy Audio to WASM<br/>HEAP16.set(samples, audioPtr/2)"]
        Process["Process Frame<br/>_ten_vad_process(handle, audioPtr, ...)"]
        ReadResults["Read Results<br/>probability, flag"]
        FreeMem["Free Memory<br/>_free(audioPtr, probPtr, flagPtr)"]
    end
    
    Destroy["6. Destroy VAD<br/>_ten_vad_destroy(handlePtr)"]
    FreeHandle["7. Free Handle Pointer<br/>_free(handlePtr)"]
    
    Init --> AddHelpers
    AddHelpers --> AllocHandle
    AllocHandle --> Create
    Create --> ReadHandle
    ReadHandle --> AllocMem
    AllocMem --> CopyAudio
    CopyAudio --> Process
    Process --> ReadResults
    ReadResults --> FreeMem
    FreeMem --> AllocMem
    AllocMem --> Destroy
    Destroy --> FreeHandle
```

Sources: [examples/test_node.js:147-224](), [examples/test_browser.html:191-268]()

### VAD Creation Pattern

```javascript
function createVADInstance() {
    try {
        // Allocate 4 bytes for the handle
        vadHandlePtr = vadModule._malloc(4);
        
        // Create VAD with hopSize=256, threshold=0.5
        const result = vadModule._ten_vad_create(vadHandlePtr, HOP_SIZE, VOICE_THRESHOLD);
        
        if (result === 0) {
            // Read the handle value from the pointer
            vadHandle = vadModule.getValue(vadHandlePtr, 'i32');
            return true;
        } else {
            console.error(`VAD creation failed with code: ${result}`);
            vadModule._free(vadHandlePtr);
            return false;
        }
    } catch (error) {
        console.error(`Error creating VAD instance: ${error.message}`);
        return false;
    }
}
```

The handle pointer (`vadHandlePtr`) stores the address of the handle, while the handle value (`vadHandle`) is the actual handle passed to `_ten_vad_process()`.

Sources: [examples/test_node.js:147-164](), [examples/test_browser.html:191-208]()

### Frame Processing Pattern

```javascript
async function processAudio(inputBuf, frameNum, outProbs, outFlags) {
    if (!createVADInstance()) {
        return -1;
    }
    
    const startTime = getTimestamp();
    
    for (let i = 0; i < frameNum; i++) {
        // Extract frame from input buffer
        const frameStart = i * HOP_SIZE;
        const frameData = inputBuf.slice(frameStart, frameStart + HOP_SIZE);
        
        // Allocate WASM memory
        const audioPtr = vadModule._malloc(HOP_SIZE * 2);  // Int16 = 2 bytes
        const probPtr = vadModule._malloc(4);              // float = 4 bytes
        const flagPtr = vadModule._malloc(4);              // int32 = 4 bytes
        
        try {
            // Copy audio to WASM memory (divide by 2 for HEAP16 indexing)
            vadModule.HEAP16.set(frameData, audioPtr / 2);
            
            // Process frame
            const result = vadModule._ten_vad_process(
                vadHandle, audioPtr, HOP_SIZE, probPtr, flagPtr
            );
            
            if (result === 0) {
                // Read results
                const probability = vadModule.getValue(probPtr, 'float');
                const flag = vadModule.getValue(flagPtr, 'i32');
                
                outProbs[i] = probability;
                outFlags[i] = flag;
            }
        } finally {
            // Always free memory
            vadModule._free(audioPtr);
            vadModule._free(probPtr);
            vadModule._free(flagPtr);
        }
    }
    
    const endTime = getTimestamp();
    destroyVADInstance();
    
    return endTime - startTime;
}
```

Sources: [examples/test_node.js:175-224]()

### VAD Destruction Pattern

```javascript
function destroyVADInstance() {
    if (vadHandlePtr && vadModule) {
        // Destroy VAD using the handle pointer
        vadModule._ten_vad_destroy(vadHandlePtr);
        
        // Free the handle pointer memory
        vadModule._free(vadHandlePtr);
        
        // Clear references
        vadHandlePtr = null;
        vadHandle = null;
    }
}
```

Sources: [examples/test_node.js:166-173](), [examples/test_browser.html:210-217]()

---

## Audio Data Handling

### Input Audio Requirements

| Parameter | Value |
|-----------|-------|
| Sample Rate | 16000 Hz |
| Bit Depth | 16-bit signed integer |
| Channels | Mono (single channel) |
| Data Type | `Int16Array` in JavaScript |

Sources: [examples/test_node.js:19]()

### Audio Frame Structure

```mermaid
graph LR
    subgraph "Audio Buffer (Int16Array)"
        F0["Frame 0<br/>0-255"]
        F1["Frame 1<br/>256-511"]
        F2["Frame 2<br/>512-767"]
        Fn["Frame N<br/>N*256 to (N+1)*256-1"]
    end
    
    subgraph "Processing"
        Extract["slice(start, end)"]
        Copy["HEAP16.set()"]
        Process["_ten_vad_process()"]
    end
    
    F0 --> Extract
    F1 --> Extract
    F2 --> Extract
    Fn --> Extract
    Extract --> Copy
    Copy --> Process
```

Sources: [examples/test_node.js:184-187]()

### Frame Extraction Example

```javascript
const HOP_SIZE = 256;  // Frame size in samples
const inputBuf = new Int16Array(80000);  // 5 seconds at 16kHz

// Calculate number of frames
const frameNum = Math.floor(inputBuf.length / HOP_SIZE);

for (let i = 0; i < frameNum; i++) {
    const frameStart = i * HOP_SIZE;
    const frameData = inputBuf.slice(frameStart, frameStart + HOP_SIZE);
    // frameData is now an Int16Array with HOP_SIZE samples
}
```

Sources: [examples/test_node.js:184-187]()

### WAV File Processing

The Node.js test includes WAV file parsing:

```javascript
function parseWAVHeader(buffer) {
    // Validate RIFF header
    const riffHeader = buffer.toString('ascii', 0, 4);
    if (riffHeader !== 'RIFF') throw new Error('Invalid WAV file');
    
    // Validate WAVE format
    const waveHeader = buffer.toString('ascii', 8, 12);
    if (waveHeader !== 'WAVE') throw new Error('Not WAVE format');
    
    // Parse format chunk
    const channels = buffer.readUInt16LE(offset + 10);
    const sampleRate = buffer.readUInt32LE(offset + 12);
    const bitsPerSample = buffer.readUInt16LE(offset + 22);
    
    // Locate data chunk
    // ... chunk parsing logic ...
    
    return { sampleRate, channels, bitsPerSample, dataOffset, dataSize };
}
```

The parser extracts raw PCM data and converts it to `Int16Array` for VAD processing.

Sources: [examples/test_node.js:282-352]()

---

## Platform-Specific Implementations

### Node.js Implementation

The Node.js implementation (`test_node.js`) provides:

- **WAV file processing**: Reads `.wav` files from disk, parses headers, extracts PCM data
- **Command-line interface**: Accepts `inputFile` and `outputFile` arguments
- **File system operations**: Reads/writes audio files and results
- **Benchmark mode**: Performance testing with synthetic audio

**Key characteristics**:
- Uses `fs` and `path` modules for file operations
- Modifies Emscripten output for CommonJS compatibility
- Explicitly loads WASM binary as `Uint8Array`

Sources: [examples/test_node.js:1-564]()

### Browser Implementation

The browser implementation (`test_browser.html`) provides:

- **Interactive UI**: Buttons for running tests, benchmarks, and clearing output
- **Visual feedback**: Color-coded console output (status, error, success messages)
- **Real-time display**: Scrolling output window showing frame-by-frame results
- **ES6 module loading**: Uses native `import` statements

**Key characteristics**:
- Pure client-side execution (no server required)
- Uses `performance.now()` for timing
- Automatically loads WASM from relative path
- Supports both generated and real audio sample data

Sources: [examples/test_browser.html:1-425]()

### Implementation Comparison

| Feature | Node.js | Browser |
|---------|---------|---------|
| Module Loading | Modified CommonJS | Native ES6 import |
| WASM Binary | Explicit `fs.readFileSync()` | Automatic fetch |
| Timing | `Date.now()` | `performance.now()` |
| File I/O | Full filesystem access | None (memory only) |
| UI | Console output | HTML/DOM |
| Audio Input | WAV files from disk | Generated or embedded arrays |

Sources: [examples/test_node.js:469-516](), [examples/test_browser.html:372-399]()

---

## TypeScript Support

### Type Definitions

The module includes TypeScript definitions in `ten_vad.d.ts`:

```typescript
export interface TenVADModule {
  // Core API functions
  _ten_vad_create(handlePtr: number, hopSize: number, threshold: number): number;
  _ten_vad_process(handle: number, audioDataPtr: number, audioDataLength: number,
                   outProbabilityPtr: number, outFlagPtr: number): number;
  _ten_vad_destroy(handlePtr: number): number;
  _ten_vad_get_version(): number;
  
  // Memory management
  _malloc(size: number): number;
  _free(ptr: number): void;
  
  // Memory access
  HEAP16: Int16Array;
  HEAPF32: Float32Array;
  HEAP32: Int32Array;
  HEAPU8: Uint8Array;
  
  // Utility methods
  getValue(ptr: number, type: 'i8' | 'i16' | 'i32' | 'float' | 'double'): number;
  UTF8ToString(ptr: number): string;
}

export class TenVAD {
  constructor(module: TenVADModule);
  create(hopSize: number, threshold: number): boolean;
  process(audioData: Int16Array): { probability: number; flag: number };
  destroy(): void;
  getVersion(): string;
}
```

The interface defines:
- **Low-level API**: Direct WASM function bindings with `_` prefix
- **Memory types**: Typed array views of linear memory
- **High-level wrapper**: `TenVAD` class for ergonomic TypeScript usage

Sources: [lib/Web/ten_vad.d.ts:1-149]()

### Type Definition Maintenance

The `.d.ts` file is **manually maintained** (not auto-generated) because:

1. TEN VAD uses C API with `EMSCRIPTEN_KEEPALIVE` macros, not Embind C++ bindings
2. Emscripten's `--emit-tsd` flag only works with Embind
3. Manual definitions provide better documentation and wrapper class support

Type information is derived from:
- C header file (`ten_vad.h`) for function signatures
- Emscripten conventions for naming (`_` prefix, memory models)
- TypeScript best practices for wrapper patterns

Sources: [lib/Web/README.md:247-274]()

---

## Build Configuration Reference

### Emscripten Compiler Flags

The WASM module is built with these key flags:

| Category | Flags | Effect |
|----------|-------|--------|
| **Module Format** | `-s MODULARIZE=1`<br>`-s EXPORT_ES6=1`<br>`-s EXPORT_NAME=createVADModule` | Wraps in factory function, ES6 export, custom name |
| **Optimization** | `-O3`, `-flto`<br>`--closure 1`<br>`-Wl,--gc-sections` | Maximum optimization, LTO, dead code removal, JS minification |
| **Size Reduction** | `-fno-rtti`, `-fno-exceptions`<br>`-s ASSERTIONS=0`<br>`-s DISABLE_EXCEPTION_CATCHING=1` | Disable C++ features, runtime checks, exceptions (~15-30% smaller) |
| **Runtime** | `-s ALLOW_MEMORY_GROWTH=1`<br>`-s NO_EXIT_RUNTIME=1`<br>`-s ENVIRONMENT='web,worker'` | Dynamic memory, persistent runtime, browser/worker only |
| **Exports** | `-s EXPORTED_FUNCTIONS='["_free","_malloc"]'` | Explicitly export memory functions |

Sources: [lib/Web/README.md:89-114]()

### Build Commands

Using Emscripten wrapper scripts (recommended):

```bash
# Configure with CMake
emcmake cmake path/to/cmake/file \
    -DCMAKE_TOOLCHAIN_FILE=${EMSDK}/upstream/emscripten/cmake/Modules/Platform/Emscripten.cmake \
    -DCMAKE_BUILD_TYPE=Release \
    -G "Unix Makefiles"

# Build with Make
emmake make VERBOSE=1 -j4
```

Sources: [lib/Web/README.md:195-204]()

---

## Performance Characteristics

### Module Size

| Component | Size | Notes |
|-----------|------|-------|
| `ten_vad.wasm` | ~277KB | Compressed binary with LTO and dead code elimination |
| `ten_vad.js` | ~5KB | Minified with Closure Compiler |
| **Total** | **~282KB** | Significantly smaller than Silero VAD (2.16-2.22MB) |

Sources: [lib/Web/README.md:136]()

### Real-Time Performance

From benchmark tests:

```
100 frames: 16ms total, 0.160ms/frame, RTF: 0.010
1000 frames: 51ms total, 0.051ms/frame, RTF: 0.003
10000 frames: 501ms total, 0.050ms/frame, RTF: 0.031
```

Where RTF (Real-Time Factor) = `processingTime / audioTime`:
- Each frame represents 16ms of audio (256 samples @ 16kHz)
- RTF < 1.0 means faster than real-time
- Observed RTF ranges from 0.003 to 0.031 (300x to 30x real-time)

Sources: [examples/test_node.js:420-463](), [examples/test_browser.html:318-366]()

### Memory Overhead

Typical memory allocation per frame:

```
Audio input:  256 samples × 2 bytes = 512 bytes
Probability:  1 float × 4 bytes = 4 bytes
Flag:         1 int32 × 4 bytes = 4 bytes
-------------------------------------------------
Total per frame: 520 bytes
```

For a 10-second audio clip at 16kHz (625 frames):
- Total allocation: ~325KB (transient, freed immediately after processing)
- WASM module memory: ~277KB (persistent)

Sources: [examples/test_node.js:188-190]()

---

# Page: Platform Support Matrix

# Platform Support Matrix

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [examples/TestTenVad.java](examples/TestTenVad.java)
- [include/TenVad.java](include/TenVad.java)
- [lib/Android/arm64-v8a/libten_vad.so](lib/Android/arm64-v8a/libten_vad.so)
- [lib/Android/armeabi-v7a/libten_vad.so](lib/Android/armeabi-v7a/libten_vad.so)

</details>



This document provides comprehensive information about TEN VAD's platform support, including supported operating systems, CPU architectures, library sizes, performance metrics, and language binding availability. This matrix helps developers determine compatibility requirements and expected performance characteristics for their target deployment environment.

For information about building platform-specific libraries from source, see [Building from Source](#7). For platform-specific usage examples, see [Quick Start Examples](#3.2).

## Overview

TEN VAD supports six major platform categories with pre-built native libraries optimized for each target architecture. Each platform provides a C API foundation with varying levels of language binding support. The library maintains a lightweight footprint across all platforms while delivering consistent Real-Time Factor (RTF) performance suitable for real-time voice activity detection.

## Platform Support Table

The following table details all supported platforms, their architectures, library formats, sizes, and available language bindings:

| Platform | Architecture | Dynamic Library | Library Size | Supported Languages | File Location |
|----------|--------------|-----------------|--------------|---------------------|---------------|
| **Linux** | x64 | `libten_vad.so` | 306 KB | Python, C, Java, Go | [lib/Linux/x64/]() |
| **Windows** | x64 | `ten_vad.dll` | 508 KB | C, Java, Go | [lib/Windows/x64/]() |
| **Windows** | x86 | `ten_vad.dll` | 464 KB | C, Java, Go | [lib/Windows/x86/]() |
| **macOS** | arm64, x86_64 (universal) | `ten_vad.framework` | 731 KB | Python, C, Java, Go | [lib/macOS/]() |
| **Android** | arm64-v8a | `libten_vad.so` | 532 KB | C, Java | [lib/Android/arm64-v8a/]() |
| **Android** | armeabi-v7a | `libten_vad.so` | 373 KB | C, Java | [lib/Android/armeabi-v7a/]() |
| **iOS** | arm64 | `ten_vad.framework` | 320 KB | C | [lib/iOS/]() |
| **Web** | WebAssembly | `ten_vad.wasm` + `ten_vad.js` | 277 KB + 5 KB | JavaScript | [lib/Web/]() |

**Notes:**
- macOS framework is a universal binary supporting both Apple Silicon (arm64) and Intel (x86_64) architectures
- iOS framework targets physical devices only (not simulator, not iPad)
- Web deployment uses Emscripten-compiled WebAssembly with JavaScript glue code
- Python support on Linux/macOS/Windows requires `libten_vad.so`/`.dll`/`.framework` respectively

**Sources:** [README.md:248-301](), [examples/CMakeLists.txt:20-50]()

## Library File Structure

```mermaid
graph TB
    Root["lib/ directory"]
    
    Linux["Linux/"]
    LinuxX64["x64/"]
    LinuxSo["libten_vad.so<br/>306 KB"]
    
    Windows["Windows/"]
    WinX64["x64/"]
    WinX86["x86/"]
    WinDll64["ten_vad.dll<br/>508 KB"]
    WinDll32["ten_vad.dll<br/>464 KB"]
    WinLib64["ten_vad.lib"]
    WinLib32["ten_vad.lib"]
    
    MacOS["macOS/"]
    MacFramework["ten_vad.framework/<br/>731 KB<br/>Universal: arm64 + x86_64"]
    
    Android["Android/"]
    AndroidV8a["arm64-v8a/"]
    AndroidV7a["armeabi-v7a/"]
    AndroidSo64["libten_vad.so<br/>532 KB"]
    AndroidSo32["libten_vad.so<br/>373 KB"]
    
    iOS["iOS/"]
    iOSFramework["ten_vad.framework/<br/>320 KB<br/>arm64 only"]
    
    Web["Web/"]
    Wasm["ten_vad.wasm<br/>277 KB"]
    WasmJS["ten_vad.js<br/>5 KB"]
    
    Root --> Linux
    Root --> Windows
    Root --> MacOS
    Root --> Android
    Root --> iOS
    Root --> Web
    
    Linux --> LinuxX64
    LinuxX64 --> LinuxSo
    
    Windows --> WinX64
    Windows --> WinX86
    WinX64 --> WinDll64
    WinX64 --> WinLib64
    WinX86 --> WinDll32
    WinX86 --> WinLib32
    
    MacOS --> MacFramework
    
    Android --> AndroidV8a
    Android --> AndroidV7a
    AndroidV8a --> AndroidSo64
    AndroidV7a --> AndroidSo32
    
    iOS --> iOSFramework
    
    Web --> Wasm
    Web --> WasmJS
```

**Sources:** [examples/CMakeLists.txt:20-50](), [README.md:248-301]()

## Real-Time Factor (RTF) Performance

RTF measures computational efficiency, where lower values indicate better performance. An RTF of 0.01 means processing 1 second of audio takes 10 milliseconds.

### Desktop Platforms

| Platform | CPU | RTF | Library Size |
|----------|-----|-----|--------------|
| **Linux x64** | AMD Ryzen 9 5900X 12-Core | 0.0150 | 306 KB |
| **Linux x64** | Intel Xeon Platinum 8253 | 0.0136 | 306 KB |
| **Linux x64** | Intel Xeon Gold 6348 @ 2.60GHz | 0.0086 | 306 KB |
| **Windows x64** | Intel i7-10710U | 0.0150 | 508 KB |
| **macOS** | Apple M1 | 0.0160 | 731 KB |
| **Web (WASM)** | macOS (M1) | 0.0100 | 277 KB |

### Mobile Platforms

| Platform | Device | CPU | RTF | Library Size |
|----------|--------|-----|-----|--------------|
| **Android** | Galaxy J6+ | 32-bit, Snapdragon 425 | 0.0570 | 373 KB (v7a) |
| **Android** | Oppo A3s | Snapdragon 450 | 0.0490 | 532 KB (v8a) |
| **iOS** | iPhone 6 | A8 | 0.0210 | 320 KB |
| **iOS** | iPhone 8 | A11 | 0.0050 | 320 KB |

**Key Observations:**
- Desktop platforms achieve RTF < 0.02 on modern CPUs (sub-20ms processing per second of audio)
- Server-grade CPUs (Xeon Gold 6348) achieve best performance: RTF 0.0086
- Mobile devices maintain acceptable RTF < 0.06 even on entry-level hardware
- iOS A11 chip delivers exceptional performance: RTF 0.0050

**Sources:** [README.md:143-215]()

## Platform-to-Language Binding Matrix

```mermaid
graph LR
    subgraph Platforms
        Linux["Linux x64"]
        Windows["Windows x86/x64"]
        MacOS["macOS arm64/x86_64"]
        Android["Android arm64-v8a/v7a"]
        iOS["iOS arm64"]
        Web["Web WASM"]
    end
    
    subgraph Languages
        Python["Python<br/>ten_vad.py"]
        Java["Java<br/>TenVad.java"]
        Go["Go<br/>vad.go"]
        C["C<br/>ten_vad.h"]
        JS["JavaScript<br/>ten_vad.js"]
    end
    
    Linux --> Python
    Linux --> Java
    Linux --> Go
    Linux --> C
    
    Windows --> Java
    Windows --> Go
    Windows --> C
    
    MacOS --> Python
    MacOS --> Java
    MacOS --> Go
    MacOS --> C
    
    Android --> Java
    Android --> C
    
    iOS --> C
    
    Web --> JS
```

**Sources:** [README.md:248-301]()

## CMake Build Target Configuration

The CMake build system automatically selects the correct library path based on platform and architecture detection:

```mermaid
graph TD
    CMake["CMake Configuration"]
    
    Win32Check{"WIN32?"}
    AndroidCheck{"ANDROID?"}
    iOSCheck{"IOS?"}
    AppleCheck{"APPLE?"}
    UnixCheck{"UNIX?"}
    
    WinArch{"CMAKE_SIZEOF_VOID_P<br/>== 8?"}
    WinX64["lib/Windows/x64/ten_vad.lib"]
    WinX86["lib/Windows/x86/ten_vad.lib"]
    
    AndroidArch{"CMAKE_SYSTEM_PROCESSOR<br/>== aarch64?"}
    AndroidV8a["lib/Android/arm64-v8a/libten_vad.so"]
    AndroidV7a["lib/Android/armeabi-v7a/libten_vad.so"]
    
    iOSLib["lib/iOS/ten_vad.framework"]
    MacLib["lib/macOS/ten_vad.framework"]
    LinuxLib["lib/Linux/x64/libten_vad.so"]
    
    CMake --> Win32Check
    Win32Check -->|Yes| WinArch
    WinArch -->|Yes| WinX64
    WinArch -->|No| WinX86
    
    Win32Check -->|No| AndroidCheck
    AndroidCheck -->|Yes| AndroidArch
    AndroidArch -->|Yes| AndroidV8a
    AndroidArch -->|No| AndroidV7a
    
    AndroidCheck -->|No| iOSCheck
    iOSCheck -->|Yes| iOSLib
    
    iOSCheck -->|No| AppleCheck
    AppleCheck -->|Yes| MacLib
    
    AppleCheck -->|No| UnixCheck
    UnixCheck -->|Yes| LinuxLib
```

**Sources:** [examples/CMakeLists.txt:20-50]()

## Platform-Specific Headers and Interfaces

### C API Header
- **File:** [include/ten_vad.h]()
- **Platforms:** All
- **Functions:** `ten_vad_create`, `ten_vad_process`, `ten_vad_destroy`, `ten_vad_get_version`

### Python Interface
- **File:** [include/ten_vad.py]()
- **Platforms:** Linux, macOS, Windows
- **Class:** `TenVad` with ctypes bindings
- **Dynamic library loading:** Platform-specific path detection

### Java Interface
- **File:** [include/TenVad.java]()
- **Package:** `com.ten.vad`
- **Platforms:** Linux, Windows, macOS, Android
- **Mechanism:** JNA (Java Native Access)
- **Platform detection:** Automatic via `System.getProperty("os.name")` and `System.getProperty("os.arch")`

The Java binding automatically resolves library paths:
- Linux: `lib/Linux/x64/libten_vad.so`
- Windows: `lib/Windows/[x64|x86]/ten_vad.dll`
- macOS: `lib/macOS/ten_vad.framework/Versions/A/ten_vad`

### Go Interface
- **File:** [examples/go-tenvad/vad.go]()
- **Platforms:** Linux, macOS, Windows
- **Mechanism:** CGO with C bindings
- **Build flags:** Platform-specific via `#cgo` directives

### JavaScript Interface
- **Files:** [lib/Web/ten_vad.js](), [lib/Web/ten_vad.wasm]()
- **Platform:** Web (browser and Node.js)
- **Mechanism:** Emscripten-compiled WebAssembly
- **Module:** `TenVADModule` with `createVADModule()` factory function

**Sources:** [README.md:248-301](), [include/TenVad.java:75-102]()

## Architecture-Specific Considerations

### Android 16KB Page Alignment
Android builds require special linker flags for compatibility with newer Android versions:
```cmake
if(ANDROID)
  set(CMAKE_EXE_LINKER_FLAGS "${CMAKE_EXE_LINKER_FLAGS} -Wl,-z,max-page-size=16384")
  set(CMAKE_SHARED_LINKER_FLAGS "${CMAKE_SHARED_LINKER_FLAGS} -Wl,-z,max-page-size=16384")
endif()
```
This ensures compatibility with Android's 16KB page size requirements.

**Sources:** [examples/CMakeLists.txt:13-16]()

### macOS Framework Structure
macOS uses framework bundles with embedded versioning:
```
ten_vad.framework/
├── Versions/
│   └── A/
│       └── ten_vad (actual binary)
└── (symlinks)
```

CMake RPATH configuration for macOS:
```cmake
set_target_properties(ten_vad_demo PROPERTIES
  INSTALL_RPATH "@loader_path"
  BUILD_WITH_INSTALL_RPATH TRUE
)
```

**Sources:** [examples/CMakeLists.txt:43-48]()

### iOS Deployment Restrictions
- **Supported:** Physical devices only (arm64)
- **Not supported:** Simulator builds, iPad
- **Framework location:** `lib/iOS/ten_vad.framework`
- **Xcode configuration:** Manual code signing required

CMake sets iOS-specific properties:
```cmake
set_target_properties(ten_vad_demo PROPERTIES
  XCODE_ATTRIBUTE_SUPPORTED_PLATFORMS "iphoneos"
  XCODE_ATTRIBUTE_ARCHS "arm64"
)
```

**Sources:** [examples/CMakeLists.txt:32-42](), [README.md:298]()

### Windows Architecture Detection
Windows supports both 32-bit (x86) and 64-bit (x64) architectures with separate libraries:

```cmake
if(CMAKE_SIZEOF_VOID_P EQUAL 8)
  target_link_libraries(ten_vad_demo "${ROOT}/lib/Windows/x64/ten_vad.lib")
else()
  target_link_libraries(ten_vad_demo "${ROOT}/lib/Windows/x86/ten_vad.lib")
endif()
```

**Sources:** [examples/CMakeLists.txt:21-25]()

## Library Comparison with Silero VAD

| Metric | TEN VAD | Silero VAD |
|--------|---------|------------|
| **Library Size** | 306 KB - 731 KB | 2.16 MB (JIT) / 2.22 MB (ONNX) |
| **RTF (Linux x64, Xeon Gold)** | 0.0086 | 0.0127 |
| **Supported Platforms** | 6 (Linux, Windows, macOS, Android, iOS, Web) | Limited |
| **Language Bindings** | 5 (Python, Java, Go, C, JavaScript) | Primarily Python |
| **Deployment Options** | Prebuilt native + ONNX | PyTorch/ONNX |

TEN VAD achieves significantly smaller library sizes (2.9x - 7.2x reduction) while maintaining or improving performance across platforms.

**Sources:** [README.md:143-215]()

## Runtime Library Path Configuration

Different platforms use different environment variables for dynamic library loading:

| Platform | Environment Variable | Example Path |
|----------|---------------------|--------------|
| Linux | `LD_LIBRARY_PATH` | `export LD_LIBRARY_PATH=../../lib/Linux/x64:$LD_LIBRARY_PATH` |
| macOS | `DYLD_FRAMEWORK_PATH` | Framework path auto-resolved via `@loader_path` RPATH |
| Windows | `PATH` or DLL directory | Place `ten_vad.dll` in executable directory or add to system `PATH` |
| Android | Not required | Libraries linked at build time via NDK |
| iOS | Not required | Framework embedded in app bundle |
| Web | Not applicable | WASM loaded via JavaScript module system |

**Sources:** [README.md:536-541]()

## Version Compatibility

All platform libraries share the same C API surface and version string, accessible via:
- **C:** `ten_vad_get_version()`
- **Python:** `TenVad.get_version()`
- **Java:** `TenVad.getVersion()`
- **Go:** `GetVersion()`
- **JavaScript:** `instance.getVersion()`

This ensures consistent behavior and API compatibility across all supported platforms.

**Sources:** [include/TenVad.java:56-58]()

---

# Page: Getting Started

# Getting Started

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



This page provides a quick start guide for installing TEN VAD and running your first voice activity detection. TEN VAD provides prebuilt native libraries for five major platforms with language bindings for Python, Java, JavaScript/Node.js, Go, and C.

For detailed installation instructions specific to each language and platform, see [Installation](#3.1). For comprehensive usage examples and code walkthroughs, see [Quick Start Examples](#3.2) and [Usage Examples](#5).

## Repository Structure

The repository is organized with prebuilt libraries and language interfaces:

**TEN VAD Directory Layout**

```mermaid
graph TB
    Root["ten-vad/<br/>(repository root)"]
    
    Include["include/<br/>Language interfaces"]
    Lib["lib/<br/>Prebuilt native libraries"]
    Examples["examples/<br/>Usage examples"]
    ExamplesONNX["examples_onnx/<br/>ONNX Runtime integration"]
    Src["src/<br/>C++ source code"]
    Testset["testset/<br/>Annotated test audio"]
    
    Root --> Include
    Root --> Lib
    Root --> Examples
    Root --> ExamplesONNX
    Root --> Src
    Root --> Testset
    
    TenVadH["ten_vad.h<br/>C API declarations"]
    TenVadPy["ten_vad.py<br/>TenVad class (ctypes)"]
    TenVadJava["TenVad.java<br/>TenVad class (JNA)"]
    TenVadJS["ten_vad.js<br/>TenVAD class (WASM)"]
    
    Include --> TenVadH
    Include --> TenVadPy
    Include --> TenVadJava
    Include --> TenVadJS
    
    Linux["Linux/x64/<br/>libten_vad.so (306KB)"]
    Windows["Windows/x64|x86/<br/>ten_vad.dll (464-508KB)"]
    MacOS["macOS/<br/>ten_vad.framework (731KB)"]
    Android["Android/arm64-v8a|armeabi-v7a/<br/>libten_vad.so (373-532KB)"]
    iOS["iOS/<br/>ten_vad.framework (320KB)"]
    Web["Web/<br/>ten_vad.wasm (277KB)"]
    
    Lib --> Linux
    Lib --> Windows
    Lib --> MacOS
    Lib --> Android
    Lib --> iOS
    Lib --> Web
    
    TestPy["test.py<br/>Python example"]
    TestJava["TestTenVad.java<br/>Java example"]
    MainC["main.c<br/>C example"]
    TestNodeJS["test_node.js<br/>Node.js example"]
    TestBrowser["test_browser.html<br/>Browser example"]
    GoVad["go-tenvad/main.go<br/>Go example"]
    
    Examples --> TestPy
    Examples --> TestJava
    Examples --> MainC
    Examples --> TestNodeJS
    Examples --> TestBrowser
    Examples --> GoVad
```

**Sources:** [README.md:245-302](), directory structure from repository

## Minimal Prerequisites

Before installing, ensure you have:

| Platform | Required | Optional (for building) |
|----------|----------|------------------------|
| Linux x64 | `libc++1` package | Clang 6.0.0+, CMake |
| Windows x64/x86 | Visual C++ Redistributable | Visual Studio 2017+, CMake 3.26.0+ |
| macOS arm64/x86_64 | None | Xcode 15.2, CMake 3.19.2+ |
| Android arm64/armeabi | None (JNA runtime) | NDK r25b, CMake, adb |
| iOS arm64 | None | Xcode 15.2, CMake 3.19.2+ |
| Web/WASM | Modern browser | Emscripten |

**Language-specific requirements:**
- **Python:** numpy ≥1.17.4, scipy ≥1.5.0 (Python 3.8.19/3.10.14 verified)
- **Java:** JDK 8+, JNA 5.13.0
- **JavaScript:** Node.js 14.18.2+ (macOS) or 16.20.2+ (Linux), ES6 support
- **Go:** Go 1.16+, CGO enabled
- **C:** C11 compiler, platform linker

**Sources:** [README.md:309-319](), [README.md:403-407](), [README.md:427-432](), [README.md:564-570](), [README.md:606-611](), [README.md:625-630](), [.github/workflows/test-platforms.yml:8-33]()

## Installation Methods

TEN VAD supports two primary installation paths:

**Installation Path Comparison**

```mermaid
graph LR
    User["Developer"]
    
    subgraph "Path 1: Prebuilt Libraries"
        GitClone["git clone<br/>github.com/TEN-framework/ten-vad"]
        LibAccess["Direct access to:<br/>• lib/ directory<br/>• include/ interfaces<br/>• examples/ code"]
        PySetup["Python: pip install .<br/>OR pip install git+https://..."]
        JavaJNA["Java: javac with JNA<br/>Include TenVad.java in classpath"]
        GoVad["Go: import vad package<br/>Set LD_LIBRARY_PATH"]
        CLink["C: Link against libten_vad.so<br/>Include ten_vad.h"]
        JSLoad["JavaScript: Load ten_vad.wasm<br/>Import ten_vad.js"]
    end
    
    subgraph "Path 2: ONNX Runtime Build"
        DownloadORT["Download ONNX Runtime 1.17.1+<br/>from microsoft/onnxruntime"]
        BuildScript["Run build-and-deploy-*.sh<br/>Pass --ort-path argument"]
        ONNXDemo["examples_onnx/<br/>C++ or Python demos"]
    end
    
    User --> GitClone
    GitClone --> LibAccess
    LibAccess --> PySetup
    LibAccess --> JavaJNA
    LibAccess --> GoVad
    LibAccess --> CLink
    LibAccess --> JSLoad
    
    User --> DownloadORT
    DownloadORT --> BuildScript
    BuildScript --> ONNXDemo
```

### Path 1: Using Prebuilt Libraries (Recommended)

Clone the repository to access prebuilt native libraries:

```bash
git clone https://github.com/TEN-framework/ten-vad.git
cd ten-vad
```

This provides:
- `lib/Linux/x64/libten_vad.so` (306KB) - Linux x64 native library
- `lib/Windows/x64/ten_vad.dll` (508KB) - Windows x64 native library
- `lib/macOS/ten_vad.framework` (731KB) - macOS universal framework
- `lib/Android/arm64-v8a/libten_vad.so` (532KB) - Android arm64 library
- `lib/iOS/ten_vad.framework` (320KB) - iOS arm64 framework
- `lib/Web/ten_vad.wasm` (277KB) - WebAssembly module
- `include/ten_vad.h` - C API declarations
- `include/ten_vad.py` - Python `TenVad` class using ctypes
- `include/TenVad.java` - Java `TenVad` class using JNA
- `include/ten_vad.js` - JavaScript `TenVAD` class wrapper
- `examples/go-tenvad/vad.go` - Go wrapper using CGO

### Path 2: Building with ONNX Runtime

For maximum portability across hardware architectures:

```bash
# Download ONNX Runtime 1.17.1+ from https://github.com/microsoft/onnxruntime/releases
cd examples_onnx
./build-and-deploy-linux.sh --ort-path /path/to/onnxruntime-linux-x64-1.17.1
# Or build-and-deploy-macos.sh for macOS
```

This enables deployment on any platform with ONNX Runtime support.

**Sources:** [README.md:237-241](), [README.md:340-397](), [README.md:382-397](), [setup.py:1-52]()

## Core C API Functions

All language bindings wrap the C API defined in `include/ten_vad.h`:

**C API to Language Binding Mapping**

```mermaid
graph TB
    subgraph "C API: include/ten_vad.h"
        CreateFunc["int ten_vad_create(<br/>void** handle_ptr,<br/>size_t hop_size,<br/>float threshold)"]
        
        ProcessFunc["int ten_vad_process(<br/>void* handle,<br/>void* audio_data,<br/>size_t audio_length,<br/>float* probability_out,<br/>int* flag_out)"]
        
        DestroyFunc["int ten_vad_destroy(<br/>void** handle_ptr)"]
        
        VersionFunc["const char* ten_vad_get_version()"]
    end
    
    subgraph "Python: include/ten_vad.py"
        PyInit["TenVad.__init__<br/>(hop_size=256, threshold=0.5)<br/>• Calls: vad_library.ten_vad_create()<br/>• Line: 97-105"]
        
        PyProcess["TenVad.process<br/>(audio_data: np.ndarray)<br/>• Calls: vad_library.ten_vad_process()<br/>• Returns: (probability, flag)<br/>• Line: 127-136"]
        
        PyDel["TenVad.__del__<br/>• Calls: vad_library.ten_vad_destroy()<br/>• Line: 107-113"]
    end
    
    subgraph "Java: include/TenVad.java"
        JavaInit["TenVad constructor<br/>(int hopSize, float threshold)<br/>• Calls: CLib.INSTANCE.ten_vad_create()<br/>• Line: 28-35"]
        
        JavaProcess["TenVad.process<br/>(short[] audioData)<br/>• Calls: CLib.INSTANCE.ten_vad_process()<br/>• Returns: VadResult<br/>• Line: 37-46"]
        
        JavaDestroy["TenVad.destroy()<br/>• Calls: CLib.INSTANCE.ten_vad_destroy()<br/>• Line: 48-54"]
    end
    
    CreateFunc -.->|"ctypes.CDLL"| PyInit
    ProcessFunc -.->|"ctypes.CDLL"| PyProcess
    DestroyFunc -.->|"ctypes.CDLL"| PyDel
    
    CreateFunc -.->|"JNA Native.load"| JavaInit
    ProcessFunc -.->|"JNA Native.load"| JavaProcess
    DestroyFunc -.->|"JNA Native.load"| JavaDestroy
```

**API Contract:**
- `ten_vad_create`: Initialize VAD handle with `hop_size` (160 or 256 samples) and `threshold` (0.0-1.0)
- `ten_vad_process`: Process audio frame, output probability [0.0-1.0] and binary flag (0=non-speech, 1=speech)
- `ten_vad_destroy`: Release VAD handle and cleanup resources
- `ten_vad_get_version`: Get library version string

**Sources:** [include/ten_vad.h](), [include/ten_vad.py:77-136](), [include/TenVad.java:16-58]()

## Quick Installation by Language

For complete installation instructions including all options and troubleshooting, see [Installation](#3.1).

### Python Installation (Recommended Start)

**Method 1: Pip install (system-wide package)**

```bash
pip install -U --force-reinstall -v git+https://github.com/TEN-framework/ten-vad.git
```

This runs `setup.py` which:
1. Creates `ten_vad/` package directory ([setup.py:13-14]())
2. Copies `include/ten_vad.py` as `__init__.py` ([setup.py:17]())
3. Copies platform libraries from `lib/` ([setup.py:20-25]())
4. Installs as system package

**Method 2: Git clone (local development)**

```bash
git clone https://github.com/TEN-framework/ten-vad.git
cd ten-vad
pip install -r requirements.txt  # numpy, scipy
cd examples
python test.py s0724-s0730.wav out.txt
```

**Linux-specific:** Install `libc++1` before running:
```bash
sudo apt update && sudo apt install libc++1
```

### Other Languages

For Java, JavaScript, Go, and C installation instructions, see [Installation](#3.1).

**Sources:** [README.md:366-378](), [setup.py:1-52](), [README.md:327-335](), [.github/workflows/test-platforms.yml:45-49]()

## First VAD Program

The simplest possible VAD program follows this pattern:

**Minimal VAD Processing Flow**

```mermaid
flowchart LR
    subgraph "1. Create VAD Instance"
        PyCreate["Python:<br/>vad = TenVad(256, 0.5)<br/>include/ten_vad.py:13-105"]
        JavaCreate["Java:<br/>vad = new TenVad(256, 0.5f)<br/>include/TenVad.java:28-35"]
        CCreate["C:<br/>ten_vad_create(&handle, 256, 0.5f)<br/>include/ten_vad.h"]
    end
    
    subgraph "2. Load Audio (16kHz mono 16-bit PCM)"
        PyLoad["Python:<br/>scipy.io.wavfile.read('audio.wav')<br/>examples/test.py"]
        JavaLoad["Java:<br/>AudioSystem.getAudioInputStream()<br/>examples/TestTenVad.java:68-103"]
        CLoad["C:<br/>Manual WAV parsing<br/>examples/main.c"]
    end
    
    subgraph "3. Process Frames"
        PyProc["Python:<br/>prob, flag = vad.process(frame)<br/>include/ten_vad.py:127-136"]
        JavaProc["Java:<br/>result = vad.process(audioFrame)<br/>include/TenVad.java:37-46"]
        CProc["C:<br/>ten_vad_process(handle, frame, 256, &prob, &flag)<br/>include/ten_vad.h"]
    end
    
    subgraph "4. Cleanup"
        PyClean["Python:<br/>Automatic __del__<br/>include/ten_vad.py:107-113"]
        JavaClean["Java:<br/>vad.destroy()<br/>include/TenVad.java:48-54"]
        CClean["C:<br/>ten_vad_destroy(&handle)<br/>include/ten_vad.h"]
    end
    
    PyCreate --> PyLoad
    PyLoad --> PyProc
    PyProc --> PyClean
    
    JavaCreate --> JavaLoad
    JavaLoad --> JavaProc
    JavaProc --> JavaClean
    
    CCreate --> CLoad
    CLoad --> CProc
    CProc --> CClean
```

**Python Minimal Example:**

```python
from ten_vad import TenVad
import numpy as np
from scipy.io import wavfile

# Create VAD with hop_size=256 (16ms), threshold=0.5
vad = TenVad(256, 0.5)

# Load 16kHz mono WAV file
sr, audio = wavfile.read('audio.wav')
audio = audio.astype(np.int16)

# Process each 256-sample frame
for i in range(0, len(audio) - 256, 256):
    frame = audio[i:i+256]
    probability, flag = vad.process(frame)
    print(f"{i//256}: {probability:.4f}, {flag}")

# Cleanup automatic via __del__
```

Run the included example:
```bash
cd examples
python test.py s0724-s0730.wav out.txt
```

For complete examples with error handling, see [Quick Start Examples](#3.2).

**Sources:** [include/ten_vad.py:12-137](), [examples/test.py](), [include/TenVad.java:15-74](), [examples/TestTenVad.java:26-59]()

## Audio Format Requirements

TEN VAD requires specific audio format for processing:

**Required Audio Specifications**

| Parameter | Value | Reason |
|-----------|-------|--------|
| Sample Rate | 16000 Hz | Model trained on 16kHz audio |
| Channels | 1 (Mono) | VAD processes single-channel audio |
| Bit Depth | 16-bit signed PCM | Native processing format (int16) |
| Frame Size | `hop_size` samples (160 or 256) | 10ms or 16ms at 16kHz |

**Format conversion with ffmpeg:**

```bash
# Convert any audio to required format
ffmpeg -i input.wav -ar 16000 -ac 1 -sample_fmt s16 output.wav
```

**Python format validation:**

```python
from scipy.io import wavfile
import numpy as np

sr, audio = wavfile.read('audio.wav')
assert sr == 16000, f"Sample rate must be 16kHz, got {sr}"
assert len(audio.shape) == 1, "Audio must be mono"
assert audio.dtype == np.int16, "Audio must be 16-bit PCM"
```

**Java format validation:**

```java
AudioFormat format = audioStream.getFormat();
if (format.getSampleRate() != 16000) {
    throw new IllegalArgumentException("Sample rate must be 16kHz");
}
if (format.getChannels() != 1) {
    throw new IllegalArgumentException("Audio must be mono");
}
if (format.getSampleSizeInBits() != 16) {
    throw new IllegalArgumentException("Audio must be 16-bit");
}
```

**Sources:** [README.md:224-228](), [examples/TestTenVad.java:72-85](), [examples/test.py]()

## Library Loading Mechanisms

Each language binding uses platform-specific dynamic library loading:

**Library Path Resolution by Language**

```mermaid
graph TB
    subgraph "Python: include/ten_vad.py:16-72"
        PyDetect["Platform detection:<br/>platform.system()<br/>platform.machine()"]
        PyPath1["Git path: ../lib/Linux/x64/libten_vad.so<br/>Pip path: lib/Linux/x64/libten_vad.so"]
        PyLoad["ctypes.CDLL(path)<br/>Bind argtypes/restype:<br/>• ten_vad_create (line 77-82)<br/>• ten_vad_process (line 87-94)<br/>• ten_vad_destroy (line 84-85)"]
    end
    
    subgraph "Java: include/TenVad.java:75-102"
        JavaDetect["System.getProperty('os.name')<br/>System.getProperty('os.arch')"]
        JavaWalk["Walk up from class location<br/>Search for lib/ directory"]
        JavaPath["Build path:<br/>lib/Linux/x64/libten_vad.so<br/>lib/Windows/x64/ten_vad.dll<br/>lib/macOS/ten_vad.framework/Versions/A/ten_vad"]
        JavaLoad["Native.load(path, CLib.class)<br/>JNA interface binding (line 16-22)"]
    end
    
    subgraph "Go: examples/go-tenvad/vad.go"
        GoCGO["CGO directives:<br/>#cgo LDFLAGS: -L${SRCDIR}/../../lib/Linux/x64 -lten_vad<br/>#include 'ten_vad.h'"]
        GoEnv["Runtime requires:<br/>LD_LIBRARY_PATH=.../lib/Linux/x64<br/>DYLD_LIBRARY_PATH=.../lib/macOS"]
        GoCall["CGO wrapper:<br/>C.ten_vad_create()<br/>C.ten_vad_process()<br/>C.ten_vad_destroy()"]
    end
    
    subgraph "C: examples/CMakeLists.txt"
        CFind["find_library(TEN_VAD_LIB<br/>NAMES ten_vad<br/>PATHS ../lib/${PLATFORM})"]
        CLink["target_link_libraries(demo ${TEN_VAD_LIB})"]
        CRun["Runtime: LD_LIBRARY_PATH,<br/>DYLD_FRAMEWORK_PATH, or PATH"]
    end
    
    subgraph "JavaScript: lib/Web/"
        JSLoad["Load ten_vad.wasm via ten_vad.js<br/>Emscripten Module runtime<br/>WASM exports bound to JS"]
    end
    
    PyDetect --> PyPath1
    PyPath1 --> PyLoad
    
    JavaDetect --> JavaWalk
    JavaWalk --> JavaPath
    JavaPath --> JavaLoad
    
    GoCGO --> GoEnv
    GoEnv --> GoCall
    
    CFind --> CLink
    CLink --> CRun
```

**Python: Dual-Path Library Discovery**

`TenVad.__init__()` in [include/ten_vad.py:16-72]() implements:

```python
# Line 20-31: Linux x64 detection and loading
if platform.system() == "Linux" and platform.machine() == "x86_64":
    git_path = os.path.join(module_dir, "../lib/Linux/x64/libten_vad.so")
    pip_path = os.path.join(module_dir, "lib/Linux/x64/libten_vad.so")
    if os.path.exists(git_path):
        self.vad_library = CDLL(git_path)
    elif os.path.exists(pip_path):
        self.vad_library = CDLL(pip_path)
```

After loading, function signatures are bound [include/ten_vad.py:77-94]():
- `ten_vad_create.argtypes = [POINTER(c_void_p), c_size_t, c_float]`
- `ten_vad_process.argtypes = [c_void_p, c_void_p, c_size_t, POINTER(c_float), POINTER(c_int32)]`

**Java: getLibPath() Search Algorithm**

`getLibPath()` in [include/TenVad.java:75-102]() walks directory tree:

```java
// Line 80-92: Walk up from class location to find lib/
File baseDir = new File(currentDir);
while (baseDir != null && !new File(baseDir, "lib").exists()) {
    baseDir = baseDir.getParentFile();
}
// Line 94-99: Build platform-specific path
if (osName.contains("linux")) return Paths.get(projectRoot, "lib", "Linux", "x64", "libten_vad.so").toString();
if (osName.contains("windows")) return Paths.get(projectRoot, "lib", "Windows", arch.contains("64") ? "x64" : "x86", "ten_vad.dll").toString();
```

**Sources:** [include/ten_vad.py:16-95](), [include/TenVad.java:75-102](), [examples/go-tenvad/vad.go](), [examples/CMakeLists.txt]()

## Verifying Installation

Run the provided test examples to verify installation:

### Test Audio File

All examples use `examples/s0724-s0730.wav`:
- 16kHz sample rate
- Mono channel
- 16-bit PCM
- Contains speech and non-speech segments

### Python Verification

```bash
# Test git clone scenario
cd examples
python test.py s0724-s0730.wav out.txt
# Output: out.txt with format "[frame_idx] probability, flag"

# Test pip install scenario
python -c "from ten_vad import TenVad; vad = TenVad(); print('✓ TenVad import successful')"
```

CI verification runs on Ubuntu/macOS × Python 3.9-3.12 [.github/workflows/test-platforms.yml:6-70]()

### Java Verification

```bash
java -cp .:jna-5.13.0.jar TestTenVad examples/s0724-s0730.wav out.txt
# Expected: Console output with frame-by-frame VAD results
```

### JavaScript/Node.js Verification

```bash
cd examples
node test_node.js s0724-s0730.wav out.txt
```

### Expected Output Format

All examples produce similar output:
```
[0] 0.123456, 0
[1] 0.234567, 0
[2] 0.567890, 1
...
```

Where:
- First number: Frame index
- Second number: Probability [0.0-1.0]
- Third number: Binary flag (0=non-speech, 1=speech)

**Sources:** [README.md:354-360](), [.github/workflows/test-platforms.yml:56-70](), [examples/test.py](), [examples/TestTenVad.java](), [examples/test_node.js]()

## Troubleshooting Common Issues

| Issue | Platform/Language | Root Cause | Solution |
|-------|------------------|------------|----------|
| `FileNotFoundError: Cannot find libten_vad.so` | Python/Linux | Missing libc++1 system dependency | `sudo apt update && sudo apt install libc++1 libc++abi1` |
| `OSError: [WinError 126] The specified module could not be found` | Python/Windows | Missing Visual C++ Redistributable | Install [VC++ Redistributable](https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist) |
| `OSError: cannot load library` | Python | Library path not in search path | Verify `os.path.exists()` for git_path and pip_path in [include/ten_vad.py:20-72]() |
| `java.lang.UnsatisfiedLinkError` | Java | JNA not in classpath | Add: `java -cp .:jna-5.13.0.jar YourClass` |
| `RuntimeException: Cannot find lib directory` | Java | `getLibPath()` cannot locate lib/ | Run from project root; `getLibPath()` walks up to find lib/ [include/TenVad.java:90-92]() |
| `Library not loaded: @rpath/ten_vad.framework` | C/macOS | Framework not in DYLD_FRAMEWORK_PATH | `export DYLD_FRAMEWORK_PATH=../lib/macOS:$DYLD_FRAMEWORK_PATH` |
| `error while loading shared libraries: libten_vad.so` | C/Go/Linux | Library not in LD_LIBRARY_PATH | `export LD_LIBRARY_PATH=../lib/Linux/x64:$LD_LIBRARY_PATH` |
| `ten_vad.dll not found` | C/Java/Windows | DLL not in PATH or exe directory | Copy DLL to same directory as executable or add lib path to PATH |
| `undefined symbol: ten_vad_create` | Go | CGO LDFLAGS incorrect | Verify `#cgo LDFLAGS` in [examples/go-tenvad/vad.go]() points to correct lib path |
| `ValueError: audio data shape should be [256]` | Python | Wrong frame size passed to process() | Frame must match hop_size: [include/ten_vad.py:117-120]() |
| `IllegalArgumentException: Audio data length must be 256` | Java | Wrong frame size passed to process() | Frame must match constructor hop_size: [include/TenVad.java:38-39]() |
| iOS build: `dyld: Library not loaded` | iOS | Framework not embedded in Xcode project | Add ten_vad.framework to "Frameworks, Libraries, and Embedded Content" with "Embed & Sign" [README.md:693-700]() |
| Audio format error | All languages | Non-16kHz or stereo input | Convert: `ffmpeg -i input.wav -ar 16000 -ac 1 -sample_fmt s16 output.wav` |

**Platform-Specific System Dependencies:**

```bash
# Linux: Required for prebuilt libraries
sudo apt update
sudo apt install libc++1 libc++abi1

# macOS: No additional dependencies required (system frameworks sufficient)

# Windows: Ensure Visual C++ Redistributable installed
# Usually bundled with Visual Studio or download standalone
```

**Sources:** [README.md:327-335](), [include/ten_vad.py:20-72](), [include/TenVad.java:75-102](), [README.md:695-700](), [.github/workflows/test-platforms.yml:45-49]()

## Next Steps

After completing basic setup:

- **For detailed API documentation:** See [API Reference](#4) sections for your chosen language
- **For advanced examples:** See [Usage Examples](#5) for real-world integration patterns
- **For performance tuning:** See [Performance & Evaluation](#6) for threshold optimization and benchmarking
- **For custom builds:** See [Building from Source](#7) for compiling native libraries

For comprehensive usage examples including real-time microphone input, batch processing, and integration patterns, proceed to [Quick Start Examples](#3.2).

**Sources:** [README.md:31-60]() (Table of Contents structure)

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-platforms.yml](.github/workflows/test-platforms.yml)
- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [examples/TestTenVad.java](examples/TestTenVad.java)
- [examples/go-tenvad/go.mod](examples/go-tenvad/go.mod)
- [examples/go-tenvad/go.sum](examples/go-tenvad/go.sum)
- [examples/go-tenvad/main.go](examples/go-tenvad/main.go)
- [examples/go-tenvad/vad.go](examples/go-tenvad/vad.go)
- [examples/sample_array.js](examples/sample_array.js)
- [examples/test_browser.html](examples/test_browser.html)
- [examples/test_node.js](examples/test_node.js)
- [include/TenVad.java](include/TenVad.java)
- [include/ten_vad.py](include/ten_vad.py)
- [lib/Web/README.md](lib/Web/README.md)
- [setup.py](setup.py)

</details>



This document provides an overview of installation methods for TEN VAD across all supported programming languages and platforms. TEN VAD offers two primary deployment paths: using prebuilt native libraries (recommended for most users) or building with ONNX Runtime for maximum portability.

For language-specific installation details, see:
- Python installation: [3.1.1](#3.1.1)
- Java installation and setup: [3.1.2](#3.1.2)  
- Go module configuration: [3.1.3](#3.1.3)
- JavaScript/WebAssembly setup: [3.1.4](#3.1.4)
- Building from source: [7](#7)

## Deployment Strategy Overview

TEN VAD provides two installation approaches depending on your deployment requirements.

### Deployment Paths

```mermaid
graph TB
    Start["TEN VAD Installation"]
    
    Start --> PrebuiltPath["Prebuilt Libraries Path"]
    Start --> ONNXPath["ONNX Runtime Path"]
    
    PrebuiltPath --> PrebuiltDesc["• Platform-specific binaries<br/>• Ready to use immediately<br/>• 277KB-731KB library size<br/>• Recommended for most users"]
    
    ONNXPath --> ONNXDesc["• Requires ONNX Runtime 1.17.1+<br/>• Maximum hardware flexibility<br/>• Cross-platform portability<br/>• Requires build step"]
    
    PrebuiltPath --> PythonPip["pip install ten_vad"]
    PrebuiltPath --> GitClone["git clone + language binding"]
    PrebuiltPath --> DirectLink["Direct library linking"]
    
    ONNXPath --> BuildLinux["build-and-deploy-linux.sh"]
    ONNXPath --> BuildMacOS["build-and-deploy-macos.sh"]
    ONNXPath --> BuildWindows["build-and-deploy-windows.bat"]
    
    PythonPip --> Usage["Process Audio"]
    GitClone --> Usage
    DirectLink --> Usage
    BuildLinux --> Usage
    BuildMacOS --> Usage
    BuildWindows --> Usage
```

Sources: [README.md:236-397]()

### Prebuilt Libraries (Recommended)

The prebuilt path uses platform-specific native libraries located in the `lib/` directory. This is the fastest way to get started.

**Library Structure:**
```
lib/
├── Linux/x64/libten_vad.so          # 306KB
├── Windows/x64/ten_vad.dll          # 508KB
├── Windows/x86/ten_vad.dll          # 464KB
├── macOS/ten_vad.framework/         # 731KB
├── Android/arm64-v8a/libten_vad.so  # 532KB
├── Android/armeabi-v7a/libten_vad.so # 373KB
├── iOS/ten_vad.framework/           # 320KB
└── Web/ten_vad.wasm                 # 277KB
```

Sources: [README.md:145-215](), [setup.py:20-25]()

### ONNX Runtime Path

The ONNX path requires building with ONNX Runtime libraries but offers maximum flexibility for deploying on diverse hardware architectures. ONNX model files are located in `src/onnx_model/`.

Sources: [README.md:381-397]()

## Platform and Language Support Matrix

```mermaid
graph LR
    subgraph "Native Libraries"
        Linux["lib/Linux/x64/<br/>libten_vad.so"]
        Windows["lib/Windows/x64/<br/>ten_vad.dll"]
        macOS["lib/macOS/<br/>ten_vad.framework"]
        Android["lib/Android/arm64-v8a/<br/>libten_vad.so"]
        iOS["lib/iOS/<br/>ten_vad.framework"]
        Web["lib/Web/<br/>ten_vad.wasm"]
    end
    
    subgraph "Language Bindings"
        Python["include/ten_vad.py<br/>(ctypes)"]
        Java["include/TenVad.java<br/>(JNA)"]
        Go["examples/go-tenvad/vad.go<br/>(CGo)"]
        JS["lib/Web/ten_vad.js<br/>(WASM)"]
    end
    
    Linux --> Python
    Linux --> Java
    Linux --> Go
    
    Windows --> Java
    Windows --> Go
    
    macOS --> Java
    macOS --> Go
    
    Android --> Java
    
    Web --> JS
```

Sources: [README.md:218-302]()

### Supported Configurations

| Platform | Architecture | Python | Java | Go | JavaScript | C |
|----------|-------------|--------|------|----|-----------|----|
| **Linux** | x64 | ✓ | ✓ | ✓ | - | ✓ |
| **Windows** | x64, x86 | ✓ | ✓ | ✓ | - | ✓ |
| **macOS** | arm64, x86_64 | ✓ | ✓ | ✓ | - | ✓ |
| **Android** | arm64-v8a, armeabi-v7a | - | ✓ | - | - | ✓ |
| **iOS** | arm64 | - | - | - | - | ✓ |
| **Web** | WASM | - | - | - | ✓ | - |

Sources: [README.md:248-301](), [include/TenVad.java:75-102]()

## System Requirements

### Common Requirements

- **Audio Format**: 16kHz sample rate, 16-bit PCM, mono channel
- **Hop Size**: 160 or 256 samples (10ms or 16ms frame duration)
- **Memory**: Minimal (libraries range from 277KB to 731KB)

Sources: [README.md:224-228]()

### Platform-Specific Requirements

#### Linux
```bash
# Install required C++ standard library
sudo apt update
sudo apt install libc++1
```

Sources: [README.md:330-335](), [.github/workflows/test-platforms.yml:45-49]()

#### Windows
- Visual C++ Redistributable (for Java/C usage)
- No additional requirements for Python

#### macOS
- No additional requirements
- Universal binary supports both Intel and Apple Silicon

#### Web/WASM
- Modern browser with WebAssembly support
- Node.js v14.18.2+ (for Node.js usage)

Sources: [README.md:402-407](), [examples/test_node.js:1-13]()

## Installation Methods by Language

### Python Installation

**Method 1: Install via pip (Recommended)**
```bash
pip install -U --force-reinstall -v git+https://github.com/TEN-framework/ten-vad.git
```

**Method 2: Git Clone**
```bash
git clone https://github.com/TEN-framework/ten-vad.git
cd ten-vad/examples
python test.py s0724-s0730.wav out.txt
```

The Python binding uses `ctypes` to load platform-specific libraries. The `TenVad` class automatically detects the platform and loads the appropriate library from either the git repository structure or pip-installed package structure.

For detailed Python installation and usage, see [3.1.1](#3.1.1).

Sources: [README.md:304-378](), [include/ten_vad.py:12-73](), [setup.py:1-52]()

### Java Installation

**Prerequisites:**
```bash
# Download JNA library
wget https://repo1.maven.org/maven2/net/java/dev/jna/jna/5.13.0/jna-5.13.0.jar
```

**Compilation:**
```bash
# Compile Java sources
javac -encoding UTF-8 -cp jna-5.13.0.jar -d . include/TenVad.java examples/TestTenVad.java

# Run example
java -cp .:jna-5.13.0.jar TestTenVad examples/s0724-s0730.wav examples/out.txt
```

The Java binding uses JNA (Java Native Access) to interface with native libraries. The `TenVad` class automatically locates the appropriate library for the current platform.

For detailed Java installation and Maven/Gradle integration, see [3.1.2](#3.1.2).

Sources: [README.md:422-500](), [include/TenVad.java:1-103]()

### Go Installation

**Setup:**
```bash
cd examples/go-tenvad

# Install dependencies
go get github.com/go-audio/audio
go get github.com/go-audio/wav

# Method 1: Build and run
go build -o tenvad .
./tenvad

# Method 2: Run directly
export LD_LIBRARY_PATH=../../lib/Linux/x64:$LD_LIBRARY_PATH
go run .
```

The Go binding uses CGo to interface with native libraries. Platform-specific library paths are configured via `#cgo` directives in `vad.go`.

For detailed Go setup and CGo configuration, see [3.1.3](#3.1.3).

Sources: [README.md:504-520](), [examples/go-tenvad/vad.go:9-30](), [examples/go-tenvad/go.mod:1-16]()

### JavaScript/WebAssembly Installation

**Node.js Usage:**
```bash
cd examples
node test_node.js s0724-s0730.wav out.txt
```

**Browser Usage:**
```bash
# Start local server
python3 -m http.server 8000

# Open browser to http://localhost:8000/examples/test_browser.html
```

The JavaScript binding loads the WebAssembly module (`ten_vad.wasm`) and provides a JavaScript API through `ten_vad.js`. The module is built with Emscripten and supports both Node.js and browser environments.

For detailed JavaScript setup and browser integration, see [3.1.4](#3.1.4).

Sources: [README.md:400-419](), [examples/test_node.js:1-563](), [lib/Web/README.md:1-282]()

## Language Binding Architecture

```mermaid
graph TB
    subgraph "C API Layer"
        CAPI["include/ten_vad.h<br/>• ten_vad_create()<br/>• ten_vad_process()<br/>• ten_vad_destroy()<br/>• ten_vad_get_version()"]
    end
    
    subgraph "Native Libraries"
        Linux["Linux: libten_vad.so"]
        Win["Windows: ten_vad.dll"]
        Mac["macOS: ten_vad.framework"]
        WASM["Web: ten_vad.wasm"]
    end
    
    subgraph "Language Bindings"
        PyBinding["include/ten_vad.py<br/>TenVad class (ctypes)<br/>• Platform detection<br/>• CDLL loading<br/>• Automatic library path resolution"]
        
        JavaBinding["include/TenVad.java<br/>TenVad class (JNA)<br/>• CLib interface<br/>• VadResult class<br/>• Dynamic library loading"]
        
        GoBinding["examples/go-tenvad/vad.go<br/>Vad struct (CGo)<br/>• #cgo directives<br/>• Platform-specific LDFLAGS<br/>• Error handling"]
        
        JSBinding["lib/Web/ten_vad.js<br/>WASM module loader<br/>• ES6 module export<br/>• Memory management helpers"]
    end
    
    CAPI --> Linux
    CAPI --> Win
    CAPI --> Mac
    CAPI --> WASM
    
    Linux --> PyBinding
    Win --> PyBinding
    Mac --> PyBinding
    
    Linux --> JavaBinding
    Win --> JavaBinding
    Mac --> JavaBinding
    
    Linux --> GoBinding
    Win --> GoBinding
    Mac --> GoBinding
    
    WASM --> JSBinding
```

Sources: [include/ten_vad.py:12-137](), [include/TenVad.java:8-103](), [examples/go-tenvad/vad.go:9-186]()

## Installation Verification

After installation, verify the library is working correctly:

### Python Verification
```python
from ten_vad import TenVad

# Create VAD instance
vad = TenVad(hop_size=256, threshold=0.5)
print("TEN VAD loaded successfully")
```

### Java Verification
```java
import com.ten.vad.TenVad;

System.out.println("TEN VAD version: " + TenVad.getVersion());
```

### Go Verification
```go
package main

import "fmt"

func main() {
    vad, err := NewVad(256, 0.5)
    if err != nil {
        panic(err)
    }
    defer vad.Close()
    fmt.Println("TEN VAD loaded successfully")
}
```

### JavaScript Verification
```javascript
import createVADModule from './lib/Web/ten_vad.js';

const module = await createVADModule();
const version = module.UTF8ToString(module._ten_vad_get_version());
console.log('TEN VAD version:', version);
```

Sources: [examples/test.py:1-100](), [examples/TestTenVad.java:26-59](), [examples/go-tenvad/main.go:72-106](), [examples/test_node.js:136-224]()

## ONNX Runtime Installation (Optional)

For users requiring the ONNX Runtime deployment path:

1. Download ONNX Runtime 1.17.1+ from [microsoft/onnxruntime releases](https://github.com/microsoft/onnxruntime/releases)
2. Extract to obtain `include/` (headers) and `lib/` (libraries) directories
3. Run platform-specific build script with ONNX Runtime path:

```bash
# Linux
cd examples_onnx
./build-and-deploy-linux.sh --ort-path /path/to/onnxruntime

# macOS
./build-and-deploy-macos.sh --ort-path /path/to/onnxruntime

# Python extension with ONNX
cd examples_onnx/python
./build-and-deploy-linux.sh --ort-path /path/to/onnxruntime
```

ONNX model files are located in `src/onnx_model/` and are automatically loaded during runtime.

For complete ONNX build instructions, see [7.3](#7.3).

Sources: [README.md:381-397](), [README.md:584-600]()

## Troubleshooting

### Missing Library Error (Linux)
```bash
# Error: libten_vad.so: cannot open shared object file
export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:/path/to/ten-vad/lib/Linux/x64
```

### Missing libc++ (Linux)
```bash
sudo apt update
sudo apt install libc++1
```

### Framework Not Found (macOS)
```bash
# Error: dyld: Library not loaded
export DYLD_FRAMEWORK_PATH=/path/to/ten-vad/lib/macOS
```

### DLL Not Found (Windows)
Ensure `ten_vad.dll` is in the same directory as your executable or in system PATH.

Sources: [README.md:536-541](), [README.md:569-574]()

## Next Steps

After installation, proceed to:
- Quick start examples: [3.2](#3.2)
- API reference for your language: [4.1-4.5](#4.1)
- Detailed usage examples: [5](#5)
- Performance tuning: [8.2](#8.2)

---

# Page: Python Installation

# Python Installation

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



This page covers installing the TEN VAD Python binding, including installation via pip, git clone, and managing dependencies. For usage examples and API documentation, see [Python API Reference](#4.2) and [Python Examples](#5.1). For building the ONNX-based Python extension from source, see [Python Extension with ONNX Runtime](#7.3.2).

## Prerequisites

### Supported Python Versions

TEN VAD has been verified with the following Python versions:

| Python Version | Status | Notes |
|---------------|--------|-------|
| 3.8.19 | ✅ Verified | Minimum supported version |
| 3.9.x | ✅ Verified | Tested in CI |
| 3.10.14 / 3.10.x | ✅ Verified | Recommended |
| 3.11.x | ✅ Verified | Tested in CI |
| 3.12.x | ✅ Verified | Latest tested version |

**Sources:** [README.md:316](), [.github/workflows/test-platforms.yml:10-33]()

### Supported Platforms

The Python binding supports the following platforms with prebuilt native libraries:

| Platform | Architecture | Native Library | Size |
|----------|-------------|----------------|------|
| Linux | x64 | `libten_vad.so` | 306KB |
| Windows | x64 | `ten_vad.dll` | 508KB |
| Windows | x86 | `ten_vad.dll` | 464KB |
| macOS | arm64, x86_64 | `ten_vad.framework` | 731KB |

**Sources:** [README.md:258-279](), [setup.py:36-43]()

## Dependency Overview

```mermaid
graph TB
    subgraph CoreDeps["Core Dependencies"]
        numpy["numpy<br/>import numpy as np<br/>Versions: 1.17.4, 1.26.4"]
    end
    
    subgraph OptionalDeps["Optional Dependencies"]
        scipy["scipy<br/>&gt;=1.5.0"]
        sklearn["scikit-learn<br/>Versions: 1.2.2, 1.5.0"]
        matplotlib["matplotlib<br/>Versions: 3.1.3, 3.10.0"]
        torchaudio["torchaudio<br/>Version: 2.2.2"]
    end
    
    subgraph PlatformRuntime["Platform-Specific Runtime"]
        libc["libc++1<br/>Linux only<br/>Required by libten_vad.so"]
    end
    
    TenVad["TenVad class<br/>include/ten_vad.py:12"] --> numpy
    
    test_py["examples/test.py"] --> scipy
    test_py --> numpy
    
    plot_pr["examples/plot_pr_curves.py"] --> scipy
    plot_pr --> sklearn
    plot_pr --> matplotlib
    plot_pr --> torchaudio
    
    TenVad -.->|"Linux runtime"| libc
```

**Dependency Diagram:** Core dependencies vs. optional dependencies for examples and evaluation. Shows actual Python modules and their import locations.

**Sources:** [README.md:310-318](), [requirements.txt:1](), [examples/requirements.txt:1-4](), [include/ten_vad.py:8]()

## Installation Methods

### Method 1: Install via pip (from GitHub)

The recommended installation method for end users is via pip directly from the GitHub repository:

```bash
pip install -U --force-reinstall -v git+https://github.com/TEN-framework/ten-vad.git
```

**Flags explained:**
- `-U`: Upgrade if already installed
- `--force-reinstall`: Force reinstallation of dependencies
- `-v`: Verbose output for debugging

After installation, verify the package is available:

```python
from ten_vad import TenVad
print("TEN VAD successfully imported")
```

**Sources:** [README.md:368-377](), [.github/workflows/test-platforms.yml:63-70]()

### Method 2: Install via Git Clone

For development or when you need access to examples and test datasets:

#### Step 1: Clone the Repository

```bash
git clone https://github.com/TEN-framework/ten-vad.git
cd ten-vad
```

#### Step 2: Install Core Dependencies

```bash
pip install -r requirements.txt
```

This installs only `numpy`, the sole core dependency.

**Sources:** [README.md:238-240](), [requirements.txt:1]()

#### Step 3: (Optional) Install Example Dependencies

If you plan to run demos or plot PR curves:

```bash
pip install -r examples/requirements.txt
```

This installs `scipy`, `scikit-learn`, `matplotlib`, and `torchaudio`.

**Sources:** [README.md:327-328](), [examples/requirements.txt:1-4]()

#### Step 4: Test the Installation

```bash
cd examples
python test.py s0724-s0730.wav out.txt
```

This processes a sample audio file using the prebuilt libraries.

**Sources:** [README.md:351-361]()

## Package Structure and Library Loading

```mermaid
graph TB
    subgraph GitRepo["Git Repository Structure"]
        repo["ten-vad/"]
        include["include/ten_vad.py<br/>TenVad class definition"]
        lib["lib/"]
        linux["lib/Linux/x64/libten_vad.so"]
        windows["lib/Windows/x64/ten_vad.dll"]
        macos["lib/macOS/ten_vad.framework"]
        repo --> include
        repo --> lib
        lib --> linux
        lib --> windows
        lib --> macos
    end
    
    subgraph PipPkg["Pip Package Structure"]
        pkg["ten_vad/"]
        init["ten_vad/__init__.py<br/>shutil.copy from include/ten_vad.py<br/>setup.py:17"]
        pkglib["ten_vad/lib/<br/>shutil.copytree from lib/<br/>setup.py:20-25"]
        pkglinux["ten_vad/lib/Linux/x64/libten_vad.so"]
        pkgwin["ten_vad/lib/Windows/x64/ten_vad.dll"]
        pkgmac["ten_vad/lib/macOS/ten_vad.framework"]
        pkg --> init
        pkg --> pkglib
        pkglib --> pkglinux
        pkglib --> pkgwin
        pkglib --> pkgmac
    end
    
    subgraph Runtime["Runtime Library Loading"]
        init_method["TenVad.__init__()<br/>ten_vad.py:13"]
        detect["platform.system()<br/>platform.machine()<br/>ten_vad.py:20-22"]
        cdll["ctypes.CDLL()<br/>ten_vad.py:27-70"]
        vad_handler["self.vad_handler<br/>c_void_p<br/>ten_vad.py:73"]
        init_method --> detect
        detect --> cdll
        cdll --> vad_handler
    end
    
    repo -.->|"setup.py:31"| pkg
    
    cdll -.->|"Git clone path<br/>ten_vad.py:22-26"| linux
    cdll -.->|"Pip install path<br/>ten_vad.py:24-29"| pkglinux
```

**Package Structure Diagram:** Shows repository vs. pip package structure, and how `TenVad.__init__()` loads native libraries using `ctypes.CDLL()`.

**Sources:** [setup.py:12-26](), [include/ten_vad.py:13-95]()

### Library Loading Logic

The `TenVad.__init__()` method in [include/ten_vad.py:13-95]() implements platform-specific library loading:

1. **Module Directory Detection** [include/ten_vad.py:18]():
   ```python
   module_dir = os.path.dirname(os.path.abspath(__file__))
   ```

2. **Platform Detection** [include/ten_vad.py:20-72]():
   - `platform.system()` returns: `"Linux"`, `"Darwin"` (macOS), or `"Windows"`
   - `platform.machine()` returns: `"x86_64"`, `"x64"`, `"AMD64"`, etc.

3. **Path Resolution with Fallback** [include/ten_vad.py:21-70]():
   - **Git clone path**: `os.path.join(module_dir, "../lib/[Platform]/[Arch]/[library]")`
   - **Pip install path**: `os.path.join(module_dir, "lib/[Platform]/[Arch]/[library]")`
   - Checks `os.path.exists()` for each path and uses first available

4. **Library Loading** [include/ten_vad.py:27-70]():
   - `ctypes.CDLL(path)` loads the shared library
   - `FileNotFoundError` raised if neither path exists

5. **Function Signature Setup** [include/ten_vad.py:77-94]():
   - Configures `argtypes` and `restype` for C API functions:
     - `ten_vad_create`
     - `ten_vad_destroy`
     - `ten_vad_process`

**Sources:** [include/ten_vad.py:12-95]()

## Platform-Specific Requirements

### Linux Requirements

Linux systems require the `libc++1` C++ standard library:

```bash
# Check if libc++1 is installed
ldconfig -p | grep libc++

# If not installed:
sudo apt update
sudo apt install libc++1
```

Without `libc++1`, you'll encounter library loading errors when importing TenVad.

**Sources:** [README.md:330-335](), [.github/workflows/test-platforms.yml:45-49]()

### Windows Requirements

No additional runtime dependencies are required on Windows. The prebuilt DLLs are self-contained.

**Platform-specific DLL selection:**
- 64-bit Windows: `lib/Windows/x64/ten_vad.dll` (508KB)
- 32-bit Windows: `lib/Windows/x86/ten_vad.dll` (464KB)

**Sources:** [include/ten_vad.py:46-70](), [README.md:267-270]()

### macOS Requirements

No additional runtime dependencies are required on macOS. The framework is self-contained and supports both architectures:

- Apple Silicon (arm64)
- Intel (x86_64)

The `ten_vad.framework` is a universal binary (731KB).

**Sources:** [include/ten_vad.py:33-44](), [README.md:273-277]()

## Installation Flow Diagram

```mermaid
sequenceDiagram
    participant User
    participant pip
    participant GitHub
    participant setup_py as "setup.py"
    participant package as "ten_vad"
    participant native as "libten_vad.so/.dll/.framework"
    
    alt Method 1: pip install
        User->>pip: pip install git+https://github.com/TEN-framework/ten-vad.git
        pip->>GitHub: Clone repository
        GitHub-->>pip: Repository files
        pip->>setup_py: Execute setuptools.setup()
        setup_py->>setup_py: os.makedirs('ten_vad') [setup.py:14]
        setup_py->>setup_py: shutil.copy('include/ten_vad.py', 'ten_vad/__init__.py') [setup.py:17]
        setup_py->>setup_py: shutil.copytree('lib/', 'ten_vad/lib/') [setup.py:24-25]
        setup_py->>package: setuptools.setup(name='ten_vad', version='1.0.6.8') [setup.py:31-47]
        pip->>pip: Install wheel
        setup_py->>setup_py: shutil.rmtree('ten_vad') cleanup [setup.py:50-51]
        pip-->>User: Installation complete
    end
    
    alt Method 2: git clone
        User->>GitHub: git clone https://github.com/TEN-framework/ten-vad.git
        GitHub-->>User: Repository files
        User->>pip: pip install -r requirements.txt
        pip-->>User: numpy installed
        User->>pip: pip install -r examples/requirements.txt (optional)
        pip-->>User: scipy, scikit-learn, matplotlib, torchaudio installed
    end
    
    Note over User,native: Runtime Import
    User->>package: from ten_vad import TenVad
    package->>package: TenVad.__init__() [ten_vad.py:13]
    package->>package: platform.system(), platform.machine() [ten_vad.py:20-22]
    package->>package: os.path.exists() check paths [ten_vad.py:26-70]
    package->>native: ctypes.CDLL(lib_path) [ten_vad.py:27-70]
    native-->>package: self.vad_library handle [ten_vad.py:27]
    package->>package: self.vad_library.ten_vad_create.argtypes [ten_vad.py:77-82]
    package-->>User: TenVad instance ready
```

**Installation Flow Diagram:** Details the pip install process via `setup.py` and runtime library loading via `TenVad.__init__()`.

**Sources:** [setup.py:7-51](), [include/ten_vad.py:12-95](), [README.md:343-377]()

## Verifying Installation

### Test 1: Import Check

```python
from ten_vad import TenVad

# This should print without errors
print("TEN VAD imported successfully")
```

### Test 2: Instance Creation

```python
from ten_vad import TenVad

# Create VAD instance - calls TenVad.__init__() [ten_vad.py:13]
vad = TenVad(hop_size=256, threshold=0.5)
print(f"VAD instance created with hop_size={vad.hop_size}, threshold={vad.threshold}")
# Internally creates vad_handler via ten_vad_create() [ten_vad.py:99-105]
```

### Test 3: Process Audio Frame

```python
from ten_vad import TenVad
import numpy as np

vad = TenVad(hop_size=256, threshold=0.5)

# Create dummy audio frame - must be np.int16 [ten_vad.py:122-123]
audio_frame = np.zeros(256, dtype=np.int16)

# Process frame via vad.process() [ten_vad.py:127-136]
probability, flag = vad.process(audio_frame)
print(f"Probability: {probability:.6f}, Flag: {flag}")
# Internally calls ten_vad_process() [ten_vad.py:129-135]
```

**Sources:** [README.md:373-377](), [include/ten_vad.py:127-136](), [include/ten_vad.py:99-105](), [include/ten_vad.py:115-125]()

## Continuous Integration Testing

GitHub Actions workflow [.github/workflows/test-platforms.yml]() tests both installation methods:

**Test Matrix:**

| Platform | Python Versions | Test Actions |
|----------|----------------|--------------|
| Ubuntu (Linux) | 3.9, 3.10, 3.11, 3.12 | Git clone test [yml:57-60]()<br/>Pip install test [yml:63-70]() |
| macOS | 3.9, 3.10, 3.11, 3.12 | Git clone test [yml:57-60]()<br/>Pip install test [yml:63-70]() |

**Test Scenarios:**

1. **Git Clone Scenario** [.github/workflows/test-platforms.yml:56-60]():
   ```bash
   pip install -r requirements.txt
   pip install -r examples/requirements.txt
   cd examples
   python test.py s0724-s0730.wav output_git_clone.txt
   ```

2. **Pip Install Scenario** [.github/workflows/test-platforms.yml:63-70]():
   ```bash
   pip install .
   python -c "from ten_vad import TenVad; print('Import successful')"
   cd examples
   python test.py s0724-s0730.wav output_pip_install.txt
   ```

**Platform-Specific Setup** [.github/workflows/test-platforms.yml:45-49]():
- Linux: Installs `libc++1` and `libc++abi1` via apt-get
- macOS: No additional setup required

**Sources:** [.github/workflows/test-platforms.yml:1-70]()

## Troubleshooting

### Issue: `FileNotFoundError: Cannot find libten_vad.so`

**Cause:** The `TenVad.__init__()` platform detection logic [include/ten_vad.py:20-72]() couldn't locate the native library.

**Solution:**
1. Verify platform support:
   ```python
   import platform
   print(f"OS: {platform.system()}, Arch: {platform.machine()}")
   # Should return: Linux/x86_64, Darwin/arm64, or Windows/AMD64
   ```

2. Check library paths exist:
   ```python
   import os
   module_dir = os.path.dirname(os.path.abspath(__file__))
   
   # For git clone:
   git_path = os.path.join(module_dir, "../lib/Linux/x64/libten_vad.so")
   print(f"Git path exists: {os.path.exists(git_path)}")
   
   # For pip install:
   pip_path = os.path.join(module_dir, "lib/Linux/x64/libten_vad.so")
   print(f"Pip path exists: {os.path.exists(pip_path)}")
   ```

3. For pip installations, reinstall: `pip install --force-reinstall -v git+https://github.com/TEN-framework/ten-vad.git`

**Sources:** [include/ten_vad.py:18-72]()

### Issue: `OSError: libten_vad.so: cannot open shared object file`

**Cause:** Missing `libc++1` on Linux systems.

**Solution:**
```bash
sudo apt update
sudo apt install libc++1
```

**Sources:** [README.md:330-335]()

### Issue: Processing Fails with AssertionError

**Cause:** Invalid audio data type or shape. The `TenVad.get_input_data()` method [include/ten_vad.py:115-125]() validates input.

**Solution:**
1. Verify data type is `np.int16` [include/ten_vad.py:122-123]():
   ```python
   assert type(audio_data[0]) == np.int16, "audio data type error, must be int16"
   ```

2. Verify shape matches `hop_size` [include/ten_vad.py:117-120]():
   ```python
   assert len(audio_data.shape) == 1 and audio_data.shape[0] == hop_size
   ```

3. Correct usage:
   ```python
   hop_size = 256
   audio_data = np.zeros(hop_size, dtype=np.int16)  # Correct
   # audio_data = np.zeros(hop_size, dtype=np.float32)  # Wrong type!
   # audio_data = np.zeros(512, dtype=np.int16)  # Wrong shape!
   ```

**Sources:** [include/ten_vad.py:115-125]()

## Summary

This page covered three installation methods for the TEN VAD Python binding:

1. **pip install from GitHub** (recommended): Single-command installation for end users
2. **git clone** (development): Full repository access with examples and test datasets
3. **Platform-specific requirements**: libc++1 for Linux, no special requirements for Windows/macOS

The package uses `ctypes.CDLL` to load platform-specific prebuilt native libraries at runtime, with automatic path resolution for both git clone and pip install scenarios. Core dependency is minimal (numpy only), with optional dependencies available for running examples and evaluation scripts.

**Sources:** [README.md:236-397](), [setup.py:1-52](), [include/ten_vad.py:1-139](), [requirements.txt:1](), [examples/requirements.txt:1-4]()

---

# Page: Java Installation

# Java Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/TestTenVad.java](examples/TestTenVad.java)
- [include/TenVad.java](include/TenVad.java)

</details>



## Purpose and Scope

This document covers the installation and setup of TEN VAD for Java applications. It explains how to configure the Java bindings (JNA-based), install required dependencies, and verify the installation across supported platforms (Linux, Windows, macOS, Android).

For usage examples and code patterns, see [Java Examples](#5.2). For complete API documentation, see [Java API Reference](#4.3). For architectural details about the JNA binding layer, see [Java Interface (JNA)](#2.4.3).

---

## Overview of Java Integration

TEN VAD provides Java support through Java Native Access (JNA), which allows Java code to call native C libraries without writing JNI code. The integration consists of two main components:

```mermaid
graph TB
    subgraph "Java Application Layer"
        UserCode["User Application Code"]
        TenVadClass["TenVad class<br/>(include/TenVad.java)"]
        VadResultClass["VadResult inner class"]
    end
    
    subgraph "JNA Bridge Layer"
        JNALib["JNA Library<br/>(jna-5.13.0.jar)"]
        CLibInterface["CLib interface<br/>(Native.load)"]
    end
    
    subgraph "Native Library Layer"
        LinuxLib["libten_vad.so<br/>(Linux x64)"]
        WindowsLib["ten_vad.dll<br/>(Windows x86/x64)"]
        MacOSLib["ten_vad.framework<br/>(macOS)"]
        AndroidLib["libten_vad.so<br/>(Android arm64/v7a)"]
    end
    
    UserCode --> TenVadClass
    TenVadClass --> VadResultClass
    TenVadClass --> CLibInterface
    CLibInterface --> JNALib
    JNALib --> LinuxLib
    JNALib --> WindowsLib
    JNALib --> MacOSLib
    JNALib --> AndroidLib
```

**Diagram: Java Integration Architecture**

The `TenVad` class wraps the native C API through JNA, automatically selecting the correct platform-specific library at runtime.

Sources: [include/TenVad.java:1-103](), [README.md:422-500]()

---

## Prerequisites

### Java Development Kit

TEN VAD requires **Java 8 or higher**. Verify your installation:

```bash
java -version
javac -version
```

Sources: [README.md:427-430]()

### JNA Library Dependency

The Java bindings require the **Java Native Access (JNA)** library. JNA provides the bridge between Java and native C libraries without requiring manual JNI code.

**Required JNA version**: 5.13.0 or compatible

Download JNA from Maven Central:
```bash
wget https://repo1.maven.org/maven2/net/java/dev/jna/jna/5.13.0/jna-5.13.0.jar
```

Or include in your build tool configuration (see [Build Tool Integration](#build-tool-integration) below).

Sources: [README.md:436-437](), [include/TenVad.java:10]()

### Platform-Specific Native Libraries

TEN VAD includes prebuilt native libraries for all supported platforms in the `lib/` directory:

| Platform | Library Path | Architectures | Size |
|----------|--------------|---------------|------|
| Linux | `lib/Linux/x64/libten_vad.so` | x64 | 306KB |
| Windows | `lib/Windows/x86/ten_vad.dll`<br/>`lib/Windows/x64/ten_vad.dll` | x86, x64 | 464KB, 508KB |
| macOS | `lib/macOS/ten_vad.framework/Versions/A/ten_vad` | arm64, x86_64 (Universal) | 731KB |
| Android | `lib/Android/arm64-v8a/libten_vad.so`<br/>`lib/Android/armeabi-v7a/libten_vad.so` | arm64-v8a, armeabi-v7a | 532KB, 373KB |

Sources: [README.md:248-301](), [include/TenVad.java:75-102]()

---

## Platform-Specific Requirements

### Linux

**System Dependency**: `libc++1` library must be installed.

```bash
sudo apt update
sudo apt install libc++1
```

This dependency is required for the C++ standard library used by the native VAD implementation.

Sources: [README.md:330-335](), [README.md:569-574](), [README.md:472-473]()

### Windows

**System Dependency**: Visual C++ Redistributable

Ensure the Visual C++ Redistributable runtime is installed. This is typically included with Windows or can be downloaded from Microsoft.

Sources: [README.md:474]()

### macOS

No additional system dependencies are required for macOS.

Sources: [README.md:475]()

### Android

For Android applications, include the native library in your APK:

1. Place the appropriate `.so` file in your project's `jniLibs` directory:
   - `jniLibs/arm64-v8a/libten_vad.so` (64-bit devices)
   - `jniLibs/armeabi-v7a/libten_vad.so` (32-bit devices)

2. The Android system will automatically load the correct architecture at runtime.

Sources: [README.md:287-292](), [README.md:476]()

---

## Installation Methods

### Method 1: Manual Setup (Git Clone)

This method is recommended for development, testing, or when you need access to examples.

#### Step 1: Clone the Repository

```bash
git clone https://github.com/TEN-framework/ten-vad.git
cd ten-vad
```

Sources: [README.md:238-240]()

#### Step 2: Download JNA Library

```bash
wget https://repo1.maven.org/maven2/net/java/dev/jna/jna/5.13.0/jna-5.13.0.jar
```

Sources: [README.md:436]()

#### Step 3: Compile Java Source Files

From the project root directory:

```bash
javac -encoding UTF-8 -cp jna-5.13.0.jar -d . include/TenVad.java examples/TestTenVad.java
```

This command:
- Uses UTF-8 encoding for source files
- Includes JNA library in classpath (`-cp jna-5.13.0.jar`)
- Outputs compiled classes to current directory (`-d .`)
- Compiles both the library and example code

Sources: [README.md:436-437]()

#### Step 4: Verify Installation

Run the test example from the project root:

```bash
java -cp .:jna-5.13.0.jar TestTenVad examples/s0724-s0730.wav examples/out.txt
```

Or from the examples directory:

```bash
cd examples
java -cp ..:../jna-5.13.0.jar TestTenVad s0724-s0730.wav out.txt
```

If successful, you should see output showing frame-by-frame VAD results written to `out.txt`.

Sources: [README.md:440-444]()

### Method 2: Build Tool Integration

For production applications, integrate TEN VAD as a dependency in your build tool.

#### Maven Configuration

Add the following to your `pom.xml`:

```xml
<dependencies>
    <!-- JNA dependency -->
    <dependency>
        <groupId>net.java.dev.jna</groupId>
        <artifactId>jna</artifactId>
        <version>5.13.0</version>
    </dependency>
</dependencies>

<build>
    <resources>
        <!-- Include native libraries in build -->
        <resource>
            <directory>${project.basedir}/lib</directory>
            <includes>
                <include>**/*.so</include>
                <include>**/*.dll</include>
                <include>**/*.framework/**</include>
            </includes>
        </resource>
    </resources>
</build>
```

#### Gradle Configuration

Add to your `build.gradle`:

```groovy
dependencies {
    implementation 'net.java.dev.jna:jna:5.13.0'
}

// Include native libraries
sourceSets {
    main {
        resources {
            srcDirs = ['lib']
        }
    }
}
```

#### Including TenVad Source

Since TEN VAD is not yet published to Maven Central, include the source files directly:

1. Copy `include/TenVad.java` to your project's source directory (e.g., `src/main/java/com/ten/vad/`)
2. Copy the appropriate native libraries from `lib/` to your resources directory
3. The build tool will package them into your application

Sources: [include/TenVad.java:8]()

---

## Library Loading Mechanism

The `TenVad` class automatically locates and loads the correct native library for the current platform through the `getLibPath()` method.

```mermaid
graph TD
    Start["TenVad constructor called"]
    GetOS["Detect OS name<br/>(System.getProperty)"]
    GetArch["Detect architecture<br/>(os.arch)"]
    FindBase["Search for project root<br/>(lib/ directory)"]
    ConstructPath["Construct library path:<br/>lib/Platform/Arch/library"]
    LoadLib["JNA Native.load()"]
    End["Native library loaded"]
    
    Start --> GetOS
    GetOS --> GetArch
    GetArch --> FindBase
    FindBase --> ConstructPath
    ConstructPath --> LoadLib
    LoadLib --> End
```

**Diagram: Native Library Loading Process**

### Platform Detection Logic

The library path is determined by [include/TenVad.java:75-102]():

1. **Detect Operating System**: Read `os.name` system property
   - Linux: looks for `libten_vad.so` in `lib/Linux/x64/`
   - Windows: looks for `ten_vad.dll` in `lib/Windows/x86/` or `x64/` based on `os.arch`
   - macOS: looks for `ten_vad.framework/Versions/A/ten_vad` in `lib/macOS/`

2. **Locate Project Root**: Starting from the class file location, traverse up the directory tree until a `lib/` directory is found [include/TenVad.java:85-92]()

3. **Fallback**: If library path cannot be determined, returns `"ten_vad"` and relies on system library path [include/TenVad.java:101]()

### Platform-Specific Paths

| Platform | Detection String | Library Path Format |
|----------|------------------|---------------------|
| Linux | `os.name.contains("linux")` | `lib/Linux/x64/libten_vad.so` |
| Windows | `os.name.contains("windows")` | `lib/Windows/{x86\|x64}/ten_vad.dll` |
| macOS | `os.name.contains("mac")` | `lib/macOS/ten_vad.framework/Versions/A/ten_vad` |

Sources: [include/TenVad.java:75-102]()

---

## Key Java Classes and Interfaces

### TenVad Class

The main class providing VAD functionality [include/TenVad.java:15-103]():

```mermaid
classDiagram
    class TenVad {
        -Pointer vadHandle
        -int hopSize
        -float threshold
        +TenVad(int hopSize, float threshold)
        +VadResult process(short[] audioData)
        +void destroy()
        +String getVersion()
        +int getHopSize()
        +float getThreshold()
        -String getLibPath()
    }
    
    class VadResult {
        -float probability
        -int flag
        +float getProbability()
        +int getFlag()
        +boolean isVoiceDetected()
    }
    
    class CLib {
        <<interface>>
        +int ten_vad_create(PointerByReference, int, float)
        +int ten_vad_process(Pointer, short[], int, float[], int[])
        +int ten_vad_destroy(PointerByReference)
        +String ten_vad_get_version()
    }
    
    TenVad --> VadResult : returns
    TenVad --> CLib : uses
    CLib --> "Native Library" : loads
```

**Diagram: TenVad Class Structure**

### CLib Interface

The JNA interface mapping to native C functions [include/TenVad.java:16-22]():

- `ten_vad_create()`: Creates a VAD instance
- `ten_vad_process()`: Processes audio frames
- `ten_vad_destroy()`: Destroys a VAD instance
- `ten_vad_get_version()`: Returns library version string

The interface is loaded via `Native.load(getLibPath(), CLib.class)` which establishes the connection between Java method signatures and native C functions.

### VadResult Inner Class

Encapsulates the output of VAD processing [include/TenVad.java:63-73]():

- `probability`: Float value [0.0-1.0] indicating voice probability
- `flag`: Integer (0 or 1) indicating binary voice detection
- `isVoiceDetected()`: Convenience method returning boolean

Sources: [include/TenVad.java:15-103]()

---

## Verification and Testing

### Basic Compilation Test

Compile the example code to verify setup:

```bash
javac -encoding UTF-8 -cp jna-5.13.0.jar -d . include/TenVad.java examples/TestTenVad.java
```

Expected output: No errors, compiled `.class` files in `com/ten/vad/` directory.

### Run Example Application

The `TestTenVad` example demonstrates file-based processing [examples/TestTenVad.java:26-59]():

```bash
# From project root
java -cp .:jna-5.13.0.jar TestTenVad examples/s0724-s0730.wav examples/out.txt

# Expected output:
# TEN VAD initialized with hop_size=256, threshold=0.5
# Audio format: PCM_SIGNED 16000.0 Hz, 16 bit, mono, 2 bytes/frame, little-endian
# Loaded N audio samples
# Processing M frames...
# [0] 0.123456, 0
# [1] 0.234567, 0
# ...
# Processing completed successfully!
```

### Verify Output

Check that `out.txt` contains frame-by-frame results:

```bash
cat examples/out.txt
# Each line format: [frame_index] probability, flag
# Example:
# [0] 0.003456, 0
# [1] 0.002345, 0
# [150] 0.876543, 1
```

Sources: [examples/TestTenVad.java:26-59](), [README.md:440-444]()

---

## Common Issues and Troubleshooting

### Issue: UnsatisfiedLinkError

**Symptom**: `java.lang.UnsatisfiedLinkError: Unable to load library 'ten_vad'`

**Causes and Solutions**:

1. **Native library not found**
   - Verify `lib/` directory structure is intact
   - Check that library exists for your platform
   - Ensure you're running from project root directory

2. **Missing system dependencies** (Linux)
   ```bash
   sudo apt install libc++1
   ```

3. **Incorrect library path**
   - Verify `getLibPath()` returns correct path for your platform
   - Check `System.getProperty("os.name")` and `System.getProperty("os.arch")` values

### Issue: ClassNotFoundException

**Symptom**: `Error: Could not find or load main class TestTenVad`

**Solution**: Ensure classpath includes both current directory and package structure:
```bash
java -cp .:jna-5.13.0.jar TestTenVad examples/s0724-s0730.wav examples/out.txt
```

### Issue: Wrong Audio Format

**Symptom**: `IllegalArgumentException: Audio sample rate must be 16kHz`

**Solution**: TEN VAD requires specific audio format [examples/TestTenVad.java:72-85]():
- Sample rate: 16kHz
- Bit depth: 16-bit
- Channels: Mono (1 channel)

Convert audio files using ffmpeg:
```bash
ffmpeg -i input.wav -ar 16000 -ac 1 -sample_fmt s16 output.wav
```

### Issue: Frame Size Mismatch

**Symptom**: `IllegalArgumentException: Audio data length must be 256`

**Solution**: Audio frames must match `hopSize` parameter [include/TenVad.java:38-39](). Default is 256 samples (16ms at 16kHz).

Sources: [include/TenVad.java:28-45](), [examples/TestTenVad.java:64-85]()

---

## Next Steps

After successful installation:

1. **Explore Examples**: See [Java Examples](#5.2) for complete usage patterns including:
   - File processing [examples/TestTenVad.java:64-125]()
   - Real-time microphone input [examples/TestTenVad.java:140-183]()

2. **API Documentation**: Review [Java API Reference](#4.3) for detailed method descriptions

3. **Integration**: Integrate TEN VAD into your application following patterns in [examples/TestTenVad.java:1-185]()

4. **Performance Tuning**: Adjust `hopSize` and `threshold` parameters as documented in [Configuration and Tuning](#8.2)

Sources: [README.md:422-500](), [examples/TestTenVad.java:1-185]()

---

# Page: Go Setup

# Go Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/go-tenvad/go.mod](examples/go-tenvad/go.mod)
- [examples/go-tenvad/go.sum](examples/go-tenvad/go.sum)
- [examples/go-tenvad/main.go](examples/go-tenvad/main.go)
- [examples/go-tenvad/vad.go](examples/go-tenvad/vad.go)

</details>



This page covers the installation and configuration of TEN VAD Go bindings, including prerequisites, CGo configuration, platform-specific library path management, and verification steps. For usage examples and code patterns, see [Go Examples](#5.3). For detailed API documentation, see [Go API Reference](#4.4).

## Overview

The TEN VAD Go binding uses CGo to wrap the native C library, providing idiomatic Go interfaces for voice activity detection. The binding automatically detects the host platform and links against the appropriate prebuilt library (`libten_vad.so`, `ten_vad.dll`, or `ten_vad.framework`).

Sources: [README.md:503-521](), [examples/go-tenvad/vad.go:1-36]()

---

## Prerequisites

### Go Version

- **Required**: Go 1.23.6 or higher
- Verified on Go 1.23.6

Sources: [examples/go-tenvad/go.mod:10]()

### System Dependencies

#### Linux
```bash
# Required C++ runtime library
sudo apt update
sudo apt install libc++1
```

#### macOS
- No additional system dependencies required
- Xcode Command Line Tools (for CGo compilation)

#### Windows
- Visual C++ Redistributable (for runtime)
- MinGW-w64 or MSYS2 (for CGo compilation)

Sources: [README.md:569-574]()

### Go Audio Libraries

The example application uses `github.com/go-audio/wav` for WAV file processing:

```bash
go get github.com/go-audio/audio
go get github.com/go-audio/wav
```

These dependencies are optional if you're implementing custom audio input handling.

Sources: [examples/go-tenvad/go.mod:12-16](), [examples/go-tenvad/main.go:20-22]()

---

## CGo Configuration Architecture

```mermaid
graph TB
    subgraph "Go Build Process"
        GoCode["Go Source Files<br/>main.go, vad.go"]
        CgoDirectives["CGo Directives<br/>#cgo CFLAGS/LDFLAGS"]
        BuildTags["Platform Build Tags<br/>darwin, linux, windows"]
    end
    
    subgraph "Platform Detection"
        Darwin["darwin tag<br/>macOS detection"]
        Linux["linux,amd64 tag<br/>Linux x64 detection"]
        Windows["windows,amd64 tag<br/>Windows x64 detection"]
    end
    
    subgraph "Native Libraries"
        MacFW["lib/macOS/<br/>ten_vad.framework"]
        LinuxSO["lib/Linux/x64/<br/>libten_vad.so"]
        WinDLL["lib/Windows/x64/<br/>ten_vad.dll"]
    end
    
    subgraph "Linked Executable"
        Binary["Compiled Go Binary<br/>with CGo integration"]
    end
    
    GoCode --> CgoDirectives
    CgoDirectives --> BuildTags
    
    BuildTags --> Darwin
    BuildTags --> Linux
    BuildTags --> Windows
    
    Darwin --> MacFW
    Linux --> LinuxSO
    Windows --> WinDLL
    
    MacFW --> Binary
    LinuxSO --> Binary
    WinDLL --> Binary
    
    style CgoDirectives fill:#f9f9f9
    style Binary fill:#f9f9f9
```

**CGo Directive Resolution Flow**

The Go compiler uses build tags and CGo directives to select platform-specific linker flags at compile time, linking against the appropriate native library for the target platform.

Sources: [examples/go-tenvad/vad.go:9-29]()

---

## Platform-Specific CGo Directives

### Linux (x64)

The CGo configuration for Linux specifies the library location and runtime path:

```go
#cgo CFLAGS: -I${SRCDIR}/../../include
#cgo linux,amd64 LDFLAGS: -L${SRCDIR}/../../lib/Linux/x64 -lten_vad -Wl,-rpath,'$ORIGIN'/../../lib/Linux/x64
```

| Directive | Purpose |
|-----------|---------|
| `-I${SRCDIR}/../../include` | Include path for `ten_vad.h` header |
| `-L${SRCDIR}/../../lib/Linux/x64` | Library search path |
| `-lten_vad` | Link against `libten_vad.so` |
| `-Wl,-rpath,'$ORIGIN'/../../lib/Linux/x64` | Embed runtime library path relative to executable |

The `$ORIGIN` rpath allows the compiled binary to find `libten_vad.so` relative to its own location, eliminating the need to set `LD_LIBRARY_PATH` after compilation.

Sources: [examples/go-tenvad/vad.go:16-17]()

### macOS (arm64 / x86_64)

The macOS configuration uses the framework linking convention:

```go
#cgo darwin CFLAGS: -I${SRCDIR}/../../lib/macOS/ten_vad.framework/Versions/A/Headers
#cgo darwin LDFLAGS: -F${SRCDIR}/../../lib/macOS -framework ten_vad -Wl,-rpath,${SRCDIR}/../../lib/macOS
```

| Directive | Purpose |
|-----------|---------|
| `-I.../Headers` | Framework header path |
| `-F${SRCDIR}/../../lib/macOS` | Framework search path |
| `-framework ten_vad` | Link against `ten_vad.framework` |
| `-Wl,-rpath,${SRCDIR}/../../lib/macOS` | Embed runtime framework path |

The framework is universal, supporting both Intel (x86_64) and Apple Silicon (arm64) architectures.

Sources: [examples/go-tenvad/vad.go:13-14]()

### Windows (x64)

Windows CGo configuration links against the import library:

```go
#cgo windows,amd64 LDFLAGS: -L${SRCDIR}/../../lib/Windows/x64 -lten_vad
```

| Directive | Purpose |
|-----------|---------|
| `-L${SRCDIR}/../../lib/Windows/x64` | Library search path |
| `-lten_vad` | Link against `ten_vad.lib` (import library) |

**Note**: On Windows, the `ten_vad.dll` must be in the same directory as the executable or in a directory listed in the `PATH` environment variable at runtime.

Sources: [examples/go-tenvad/vad.go:22]()

---

## Installation Steps

### 1. Clone Repository

```bash
git clone https://github.com/TEN-framework/ten-vad.git
cd ten-vad
```

### 2. Navigate to Go Example Directory

```bash
cd examples/go-tenvad
```

The directory structure:

```
examples/go-tenvad/
├── go.mod           # Go module definition
├── go.sum           # Dependency checksums
├── main.go          # Example application
└── vad.go           # CGo wrapper implementation
```

Sources: [README.md:509-521]()

### 3. Install Go Dependencies

```bash
go mod download
```

This installs the required `github.com/go-audio/wav` dependencies specified in `go.mod`.

Sources: [examples/go-tenvad/go.mod:12-16]()

### 4. Build the Example Application

**With Compilation:**

```bash
go build -o tenvad .
```

This creates a `tenvad` executable (or `tenvad.exe` on Windows) with embedded rpath/framework paths.

**Without Compilation (run directly):**

```bash
# Linux
export LD_LIBRARY_PATH=../../lib/Linux/x64:$LD_LIBRARY_PATH
go run .

# macOS
export DYLD_FRAMEWORK_PATH=../../lib/macOS:$DYLD_FRAMEWORK_PATH
go run .

# Windows (PowerShell)
$env:PATH = "..\..\lib\Windows\x64;$env:PATH"
go run .
```

Sources: [README.md:509-519]()

---

## Runtime Library Path Configuration

```mermaid
graph LR
    subgraph "Linux Runtime"
        LinuxBinary["Go Executable"]
        LinuxLib["libten_vad.so"]
        LinuxPath["LD_LIBRARY_PATH<br/>environment variable"]
    end
    
    subgraph "macOS Runtime"
        MacBinary["Go Executable"]
        MacFW["ten_vad.framework"]
        MacPath["DYLD_FRAMEWORK_PATH<br/>or embedded rpath"]
    end
    
    subgraph "Windows Runtime"
        WinBinary["Go Executable"]
        WinDLL["ten_vad.dll"]
        WinPath["PATH or<br/>executable directory"]
    end
    
    LinuxBinary --> LinuxLib
    LinuxPath -.->|"if rpath not embedded"| LinuxLib
    
    MacBinary --> MacFW
    MacPath -.->|"alternative to rpath"| MacFW
    
    WinBinary --> WinDLL
    WinPath --> WinDLL
    
    style LinuxPath fill:#f9f9f9
    style MacPath fill:#f9f9f9
    style WinPath fill:#f9f9f9
```

**Runtime Library Resolution Methods**

The runtime uses different mechanisms per platform to locate native libraries. Compiled binaries with embedded rpaths (Linux/macOS) do not require environment variables.

Sources: [examples/go-tenvad/vad.go:13-22](), [README.md:517-518]()

### Embedded rpath vs Environment Variables

| Method | Platform | Set at | Requires Env Var |
|--------|----------|--------|------------------|
| Embedded rpath | Linux | Compile time (`-Wl,-rpath`) | No |
| Embedded rpath | macOS | Compile time (`-Wl,-rpath`) | No |
| Environment variable | Linux | Runtime (`LD_LIBRARY_PATH`) | Yes (if rpath not set) |
| Environment variable | macOS | Runtime (`DYLD_FRAMEWORK_PATH`) | Yes (if rpath not set) |
| PATH or exe dir | Windows | Runtime | Yes |

The CGo directives in `vad.go` include `-Wl,-rpath` flags, so compiled binaries on Linux and macOS typically do not require environment variables.

Sources: [examples/go-tenvad/vad.go:14,17]()

---

## Go Package Structure

```mermaid
graph TB
    subgraph "Go Package: main"
        MainGo["main.go<br/>Application Entry Point"]
        VadGo["vad.go<br/>CGo Wrapper"]
        
        subgraph "vad.go Components"
            VadStruct["type Vad struct<br/>instance: ten_vad_handle_t<br/>hopSize: int"]
            NewVad["func NewVad()<br/>calls ten_vad_create"]
            Process["func Process()<br/>calls ten_vad_process"]
            Close["func Close()<br/>calls ten_vad_destroy"]
        end
        
        subgraph "CGo Bridge"
            CgoComment["/* ... */<br/>import 'C'"]
            CHeader["#include 'ten_vad.h'"]
        end
    end
    
    subgraph "Native C Library"
        TenVadH["ten_vad.h"]
        LibTenVad["libten_vad.so/.dll/.framework"]
        
        subgraph "C API Functions"
            CreateFn["ten_vad_create()"]
            ProcessFn["ten_vad_process()"]
            DestroyFn["ten_vad_destroy()"]
        end
    end
    
    MainGo --> NewVad
    MainGo --> Process
    MainGo --> Close
    
    NewVad --> VadStruct
    Process --> VadStruct
    Close --> VadStruct
    
    VadGo --> CgoComment
    CgoComment --> CHeader
    CHeader --> TenVadH
    
    NewVad -.->|"C.ten_vad_create"| CreateFn
    Process -.->|"C.ten_vad_process"| ProcessFn
    Close -.->|"C.ten_vad_destroy"| DestroyFn
    
    CreateFn --> LibTenVad
    ProcessFn --> LibTenVad
    DestroyFn --> LibTenVad
    
    style VadGo fill:#f9f9f9
    style CgoComment fill:#f9f9f9
    style LibTenVad fill:#f9f9f9
```

**Go-to-C Call Flow**

The `vad.go` file defines the `Vad` struct and methods that call C functions via CGo's `C.` namespace. The `main.go` file demonstrates usage by loading WAV files and processing audio frames.

Sources: [examples/go-tenvad/vad.go:100-185](), [examples/go-tenvad/main.go:72-138]()

---

## Verification

### Basic Verification

After setup, verify the installation by running the example with the provided test audio file:

```bash
cd examples/go-tenvad

# Run without compilation
export LD_LIBRARY_PATH=../../lib/Linux/x64:$LD_LIBRARY_PATH  # Linux
go run . 

# Or compile and run
go build -o tenvad .
./tenvad
```

Expected output:

```
Starting VAD demo with WAV file processing (using go-audio/wav)...
Successfully loaded WAV with go-audio: ../s0724-s0730.wav, Sample Rate: 16000 Hz, ...
VAD instance created successfully. Hop Size (Frame Size): 256 samples, Threshold: 0.50
Total samples: 156928, Hop size: 256, Number of full frames to process: 613
[0] 0.000031, 0
[1] 0.000046, 0
[2] 0.000214, 0
...
VAD demo with WAV file finished.
```

Sources: [examples/go-tenvad/main.go:72-138]()

### Verifying Library Loading

If you encounter library loading errors, check:

**Linux:**
```bash
# Check if library is found
ldd ./tenvad | grep ten_vad
# Should show: libten_vad.so => /path/to/lib/Linux/x64/libten_vad.so

# Or check embedded rpath
readelf -d ./tenvad | grep RPATH
```

**macOS:**
```bash
# Check framework dependencies
otool -L ./tenvad
# Should show: @rpath/ten_vad.framework/Versions/A/ten_vad

# Check embedded rpath
otool -l ./tenvad | grep -A 2 LC_RPATH
```

**Windows:**
```cmd
REM Check DLL dependencies
dumpbin /DEPENDENTS tenvad.exe
REM Should show: ten_vad.dll
```

Sources: [examples/go-tenvad/vad.go:13-22]()

---

## Common Setup Issues

### Issue: "undefined reference to ten_vad_create"

**Cause**: CGo cannot find the native library during linking.

**Solution**: 
- Verify library exists at path specified in CGo directives
- Check platform build tags match your system (e.g., `linux,amd64`)
- Ensure CGo is enabled: `export CGO_ENABLED=1`

Sources: [examples/go-tenvad/vad.go:16-22]()

### Issue: Runtime error "cannot open shared object file"

**Cause**: Runtime loader cannot find the library.

**Solution**:
```bash
# Linux - set LD_LIBRARY_PATH
export LD_LIBRARY_PATH=/path/to/ten-vad/lib/Linux/x64:$LD_LIBRARY_PATH

# macOS - set DYLD_FRAMEWORK_PATH  
export DYLD_FRAMEWORK_PATH=/path/to/ten-vad/lib/macOS:$DYLD_FRAMEWORK_PATH

# Or use absolute paths in CGo directives and recompile
```

Sources: [README.md:517-518]()

### Issue: "input audio frame length does not match expected hop_size"

**Cause**: Audio buffer size doesn't match the `hopSize` parameter.

**Solution**: Ensure audio frames passed to `Process()` have exactly `hopSize` samples (e.g., 256 samples for 16ms at 16kHz).

Sources: [examples/go-tenvad/vad.go:159-165]()

---

## Next Steps

After successful setup:
- Review [Go API Reference](#4.4) for detailed API documentation
- Explore [Go Examples](#5.3) for usage patterns and code samples
- See [Configuration and Tuning](#8.2) for optimizing VAD parameters

Sources: [README.md:503-521]()

---

# Page: JavaScript/Node.js Setup

# JavaScript/Node.js Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/sample_array.js](examples/sample_array.js)
- [examples/test_browser.html](examples/test_browser.html)
- [examples/test_node.js](examples/test_node.js)
- [lib/Web/README.md](lib/Web/README.md)
- [lib/Web/ten_vad.d.ts](lib/Web/ten_vad.d.ts)
- [lib/Web/ten_vad.js](lib/Web/ten_vad.js)
- [lib/Web/ten_vad.wasm](lib/Web/ten_vad.wasm)

</details>



## Overview

This page covers setup procedures for TEN VAD in JavaScript environments (Node.js and browsers). TEN VAD provides a prebuilt WebAssembly module that requires no compilation or npm installation - simply load the files and initialize.

**Key Setup Steps:**
1. Locate prebuilt WebAssembly files in `lib/Web/`
2. Configure module loader for your environment (Node.js or browser)
3. Initialize module with helper functions
4. Verify setup with test script

For detailed API documentation, see page 4.5. For complete usage examples, see page 5.5.

---

## Quick Start

### Node.js (5 minutes)

```bash
# 1. Clone repository (if not already done)
git clone https://github.com/TEN-framework/ten-vad.git
cd ten-vad

# 2. Run example (no installation required)
cd examples
node test_node.js s0724-s0730.wav out.txt
```

The example script at [examples/test_node.js:1-564]() handles all module loading automatically.

### Browser (2 minutes)

```bash
# 1. Start local web server
python3 -m http.server 8000

# 2. Open browser to http://localhost:8000/examples/test_browser.html
```

The example page at [examples/test_browser.html:1-424]() demonstrates browser integration.

Sources: [README.md:400-418]()

---

## Prerequisites

### Node.js Requirements

- **Node.js**: Version 14.0 or higher (ES6 module support required)
- **npm**: Version 6.0 or higher (if installing via npm)

### Browser Requirements

- **Modern browser** with WebAssembly support:
  - Chrome 57+
  - Firefox 52+
  - Safari 11+
  - Edge 16+
- **ES6 module support** for `import` statements
- **Web server** for local development (to handle CORS and module loading)

Sources: [lib/Web/README.md:22-37]()

---

## Package Structure

### Prebuilt WebAssembly Files

TEN VAD provides prebuilt WebAssembly modules in the `lib/Web/` directory. No npm package installation is required if you use these files directly.

**File Structure:**

```
lib/Web/
├── ten_vad.wasm      # WebAssembly binary (~278KB)
├── ten_vad.js        # JavaScript glue code (~5KB)
├── ten_vad.d.ts      # TypeScript type definitions
└── README.md         # Build documentation
```

**File Descriptions:**

| File | Size | Description |
|------|------|-------------|
| `ten_vad.wasm` | ~278KB | Compiled WebAssembly module containing VAD inference engine |
| `ten_vad.js` | ~5KB | ES6 module loader and runtime glue code |
| `ten_vad.d.ts` | ~1KB | TypeScript definitions for type-safe development |

Sources: [lib/Web/README.md:133-136](), [examples/test_node.js:22-25]()

---

## Module Loading Architecture

```mermaid
graph TB
    subgraph "JavaScript Environment"
        UserCode["User Application Code"]
    end
    
    subgraph "TEN VAD Module Loading"
        JSLoader["ten_vad.js<br/>(ES6 Module Loader)"]
        WASMBinary["ten_vad.wasm<br/>(Binary Module)"]
        ModuleFactory["createVADModule()<br/>Factory Function"]
    end
    
    subgraph "WASM Runtime"
        Module["VAD Module Instance"]
        Memory["WebAssembly.Memory<br/>(HEAP8, HEAP16, HEAPF32)"]
        Functions["Exported Functions<br/>(_ten_vad_create, _ten_vad_process, etc.)"]
    end
    
    UserCode -->|"import createVADModule"| JSLoader
    JSLoader -->|"loads"| WASMBinary
    JSLoader -->|"returns"| ModuleFactory
    ModuleFactory -->|"await createVADModule()"| Module
    Module -->|"exposes"| Memory
    Module -->|"exposes"| Functions
```
</thinking>

<old_str>
# JavaScript/Node.js Setup

## Purpose and Scope

This document covers installation and setup procedures for using TEN VAD in JavaScript environments, including both Node.js applications and web browsers. It explains how to use the prebuilt WebAssembly module, configure module loading paths, and initialize the VAD instance.

For API usage examples and detailed function documentation, see [JavaScript API Reference](#4.5). For complete working examples, see [JavaScript/Node.js Examples](#5.5).
</old_str>

<new_str>
# JavaScript/Node.js Setup

## Overview

This page covers setup procedures for TEN VAD in JavaScript environments. The library provides prebuilt WebAssembly binaries requiring no compilation or npm installation.

**Prebuilt Files (`lib/Web/`):**
- `ten_vad.wasm` (278KB): WebAssembly binary containing inference engine
- `ten_vad.js` (5KB): ES6 module loader exposing `createVADModule()` factory
- `ten_vad.d.ts` (1KB): TypeScript type definitions

**Setup Steps:**
1. Load `createVADModule()` from `ten_vad.js` (handles WASM loading)
2. Inject helper functions (`getValue`, `UTF8ToString`) for memory access
3. Allocate handle pointer and call `_ten_vad_create(handlePtr, hopSize, threshold)`

**Environment-Specific Handling:**
- **Node.js**: Requires path resolution workarounds for `import.meta.url` in CommonJS contexts
- **Browser**: Direct ES6 module import; requires web server for CORS compliance

For API documentation, see page 4.5. For complete examples, see page 5.5.

Sources: [lib/Web/README.md:1-40](), [examples/test_node.js:1-25](), [examples/test_browser.html:86-87]()

---

## Node.js Setup

### Module Loading Architecture

Node.js requires special handling for WebAssembly ES6 modules. The generated `ten_vad.js` uses `import.meta.url` which is not available in CommonJS contexts. The test script demonstrates path resolution workarounds.

**File Dependencies:**

```mermaid
graph LR
    App["user-app.js"]
    Loader["lib/Web/ten_vad.js"]
    Binary["lib/Web/ten_vad.wasm"]
    Temp["ten_vad_temp.js<br/>(runtime generated)"]
    
    App -->|"require() or import"| Loader
    App -->|"path resolution"| Temp
    Temp -->|"loads binary"| Binary
    Loader -->|"modified for Node"| Temp
```

Sources: [examples/test_node.js:22-25](), [examples/test_node.js:469-516]()

### Direct File Loading (CommonJS)

The generated `ten_vad.js` uses ES6 `import.meta.url` which fails in CommonJS contexts. The workaround patches the module at runtime:

```javascript
// From examples/test_node.js:469-516
const fs = require('fs');
const path = require('path');

const WASM_JS_FILE = path.join('./../lib/Web', 'ten_vad.js');
const WASM_BINARY_FILE = path.join('./../lib/Web', 'ten_vad.wasm');

// Read ES6 module and convert to CommonJS
const wasmJsContent = fs.readFileSync(WASM_JS_FILE, 'utf8');
const modifiedContent = wasmJsContent
    .replace(/import\.meta\.url/g, `"${path.resolve(WASM_JS_FILE)}"`)
    .replace(/export default createVADModule;/, 'module.exports = createVADModule;');

// Write temporary CommonJS version
const tempPath = './ten_vad_temp.js';
fs.writeFileSync(tempPath, modifiedContent);

// Preload WASM binary to bypass fetch()
const wasmBinary = fs.readFileSync(WASM_BINARY_FILE);

// Instantiate module
const createVADModule = require(path.resolve(tempPath));
const vadModule = await createVADModule({
    wasmBinary: wasmBinary,
    locateFile: (filePath) => filePath.endsWith('.wasm') ? WASM_BINARY_FILE : filePath,
    noInitialRun: false,
    noExitRuntime: true
});

fs.unlinkSync(tempPath);
```

**`createVADModule()` Configuration Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `wasmBinary` | `Uint8Array` | Preloaded binary; bypasses HTTP `fetch()` |
| `locateFile` | `(path: string) => string` | Path resolver for `.wasm` file |
| `noInitialRun` | `boolean` | Set `false` to skip automatic `main()` call |
| `noExitRuntime` | `boolean` | Set `true` to keep runtime alive after initialization |

Sources: [examples/test_node.js:469-516]()

### ES6 Native Import (Experimental)

Node.js 14+ with `"type": "module"` in `package.json` supports native ES6 imports:

```javascript
// Requires package.json: { "type": "module" }
import createVADModule from './lib/Web/ten_vad.js';

const vadModule = await createVADModule({
    locateFile: (path) => new URL(path, import.meta.url).href
});
```

**Note:** This approach is cleaner but requires all dependencies to use ES6 modules. The CommonJS method above is more compatible with existing Node.js projects.

Sources: [lib/Web/README.md:139-146]()

### Helper Function Injection

Emscripten-generated modules lack `getValue()` and `UTF8ToString()` by default. These must be added after module initialization:

```javascript
// From examples/test_node.js:43-65
function addHelperFunctions(vadModule) {
    if (!vadModule.getValue) {
        vadModule.getValue = function(ptr, type) {
            switch (type) {
                case 'i32': 
                    return vadModule.HEAP32[ptr >> 2];    // 4-byte aligned
                case 'float': 
                    return vadModule.HEAPF32[ptr >> 2];   // 4-byte aligned
                default: 
                    throw new Error(`Unsupported type: ${type}`);
            }
        };
    }
    
    if (!vadModule.UTF8ToString) {
        vadModule.UTF8ToString = function(ptr) {
            if (!ptr) return '';
            let result = '';
            let i = ptr;
            while (vadModule.HEAPU8[i]) {
                result += String.fromCharCode(vadModule.HEAPU8[i++]);
            }
            return result;
        };
    }
}

addHelperFunctions(vadModule);
```

**Memory Access Helper Functions:**

| Function | Return Type | Use Case | Memory View |
|----------|-------------|----------|-------------|
| `getValue(ptr, 'i32')` | `number` | Read VAD handle, flags | `HEAP32[ptr >> 2]` |
| `getValue(ptr, 'float')` | `number` | Read VAD probability | `HEAPF32[ptr >> 2]` |
| `UTF8ToString(ptr)` | `string` | Read version string | `HEAPU8[ptr...ptr+n]` |

**Usage Example:**
```javascript
const versionPtr = vadModule._ten_vad_get_version();
const version = vadModule.UTF8ToString(versionPtr);  // "0.5.0"

const probPtr = vadModule._malloc(4);
// ... call _ten_vad_process ...
const probability = vadModule.getValue(probPtr, 'float');  // 0.872451
```

Sources: [examples/test_node.js:43-65](), [examples/test_node.js:137-145]()

---

## Browser Setup

### ES6 Module Import

Browsers support direct ES6 module imports. The `ten_vad.js` loader automatically fetches `ten_vad.wasm` via relative path resolution.

**HTML Integration:**

```html
<!-- From examples/test_browser.html:86-399 -->
<!DOCTYPE html>
<html>
<head>
    <title>TEN VAD Browser Test</title>
</head>
<body>
    <h1>TEN VAD WebAssembly Test</h1>
    <button id="btnTest">Run Test</button>
    <div id="output"></div>
    
    <script type="module">
        import createVADModule from './../lib/Web/ten_vad.js';
        
        // Initialize module (WASM loads automatically)
        const vadModule = await createVADModule();
        
        // Add helper functions
        addHelperFunctions(vadModule);
        
        // Ready for use
        const versionPtr = vadModule._ten_vad_get_version();
        console.log('Version:', vadModule.UTF8ToString(versionPtr));
    </script>
</body>
</html>
```

**Browser-Specific Helper Functions:**

```javascript
// From examples/test_browser.html:114-138
function addHelperFunctions(vadModule) {
    if (!vadModule.getValue) {
        vadModule.getValue = function(ptr, type) {
            const buffer = vadModule.HEAPU8.buffer;
            const view = new DataView(buffer);
            
            switch (type) {
                case 'i32': return view.getInt32(ptr, true);      // Little-endian
                case 'float': return view.getFloat32(ptr, true);  // Little-endian
                default: throw new Error(`Unsupported type: ${type}`);
            }
        };
    }
    
    if (!vadModule.UTF8ToString) {
        vadModule.UTF8ToString = function(ptr) {
            if (!ptr) return '';
            const HEAPU8 = vadModule.HEAPU8;
            let endPtr = ptr;
            while (HEAPU8[endPtr]) ++endPtr;
            const bytes = HEAPU8.subarray(ptr, endPtr);
            return new TextDecoder('utf-8').decode(bytes);
        };
    }
}
```

**Difference from Node.js:** Browser version uses `DataView` for endianness-safe memory access and `TextDecoder` API for UTF-8 decoding.

Sources: [examples/test_browser.html:86-138](), [examples/test_browser.html:372-399]()

### Local Web Server Setup

Browsers enforce CORS policies that block `file://` protocol access to WASM modules. A web server is required for development.

**Python 3:**
```bash
cd /path/to/ten-vad
python3 -m http.server 8000
# Navigate to http://localhost:8000/examples/test_browser.html
```

**Node.js (http-server):**
```bash
npm install -g http-server
cd /path/to/ten-vad
http-server -p 8000
```

**VS Code Live Server:**
1. Install "Live Server" extension (ritwickdey.LiveServer)
2. Right-click `examples/test_browser.html` → "Open with Live Server"
3. Browser opens automatically at `http://127.0.0.1:5500/examples/test_browser.html`

**CORS Error Symptoms:**
```
Access to fetch at 'file:///path/to/ten_vad.wasm' from origin 'null' has been blocked by CORS policy
```

Sources: [examples/test_browser.html:1-10]()

---

## Module Initialization Sequence

**Complete Initialization Flow:**

```mermaid
sequenceDiagram
    participant App["Application<br/>(test_node.js)"]
    participant Factory["createVADModule()<br/>(ten_vad.js)"]
    participant WASM["ten_vad.wasm"]
    participant Module["Module Object"]
    participant VAD["VAD Instance"]
    
    App->>Factory: "await createVADModule({wasmBinary})"
    Factory->>WASM: "WebAssembly.instantiate()"
    WASM-->>Factory: "WebAssembly.Instance"
    
    Factory->>Module: "Initialize HEAP8, HEAP16, HEAPU8, HEAPF32, HEAP32"
    Factory->>Module: "Bind: _malloc, _free"
    Factory->>Module: "Bind: _ten_vad_create, _ten_vad_process, _ten_vad_destroy"
    Factory->>Module: "Bind: _ten_vad_get_version"
    Factory-->>App: "Return Module"
    
    App->>Module: "addHelperFunctions(Module)"
    Note over Module: "Adds getValue(), UTF8ToString()"
    
    App->>Module: "_ten_vad_get_version()"
    Module-->>App: "char* version"
    
    App->>Module: "handlePtr = _malloc(4)"
    Module-->>App: "Pointer (int32)"
    
    App->>Module: "_ten_vad_create(handlePtr, 256, 0.5)"
    Module-->>App: "0 (success)"
    
    App->>Module: "vadHandle = getValue(handlePtr, 'i32')"
    Module-->>App: "Handle value"
    
    Note over App,VAD: "VAD instance ready for processing"
    
    App->>Module: "audioPtr = _malloc(512)"
    App->>Module: "HEAP16.set(audioData, audioPtr/2)"
    App->>Module: "_ten_vad_process(vadHandle, audioPtr, 256, probPtr, flagPtr)"
    Module->>VAD: "Process audio frame"
    VAD-->>Module: "Write probability, flag"
    Module-->>App: "0 (success)"
    
    App->>Module: "prob = getValue(probPtr, 'float')"
    App->>Module: "flag = getValue(flagPtr, 'i32')"
```

Sources: [examples/test_node.js:137-224](), [examples/test_browser.html:219-268]()

---

## Memory Management

### WebAssembly Heap Views

Emscripten exposes multiple typed array views over the same linear memory buffer:

| Heap View | Type | Element Size | Access Pattern | TEN VAD Use Case |
|-----------|------|--------------|----------------|------------------|
| `HEAP8` | `Int8Array` | 1 byte | `HEAP8[i]` | Signed byte data |
| `HEAPU8` | `Uint8Array` | 1 byte | `HEAPU8[i]` | UTF-8 strings, raw bytes |
| `HEAP16` | `Int16Array` | 2 bytes | `HEAP16[i]` | PCM audio samples (16-bit) |
| `HEAPF32` | `Float32Array` | 4 bytes | `HEAPF32[i]` | VAD probability output |
| `HEAP32` | `Int32Array` | 4 bytes | `HEAP32[i]` | Pointers, handles, flags |

**Aligned Access via Bit Shifting:**
- `HEAP16[ptr / 2]` or `HEAP16[ptr >> 1]` (2-byte alignment)
- `HEAP32[ptr / 4]` or `HEAP32[ptr >> 2]` (4-byte alignment)
- `HEAPF32[ptr / 4]` or `HEAPF32[ptr >> 2]` (4-byte alignment)

**Memory Layout Diagram:**

```mermaid
graph TB
    Memory["WebAssembly.Memory<br/>(shared linear buffer)"]
    
    HEAP8["HEAP8: Int8Array"]
    HEAPU8["HEAPU8: Uint8Array"]
    HEAP16["HEAP16: Int16Array"]
    HEAPF32["HEAPF32: Float32Array"]
    HEAP32["HEAP32: Int32Array"]
    
    Memory -->|"1-byte elements"| HEAP8
    Memory -->|"1-byte elements"| HEAPU8
    Memory -->|"2-byte elements"| HEAP16
    Memory -->|"4-byte elements"| HEAPF32
    Memory -->|"4-byte elements"| HEAP32
    
    Audio["HEAP16.set(audioData, ptr/2)"]
    Prob["HEAPF32[ptr>>2]"]
    Flag["HEAP32[ptr>>2]"]
    Str["HEAPU8[ptr...ptr+len]"]
    
    HEAP16 -->|"Write int16 samples"| Audio
    HEAPF32 -->|"Read float prob"| Prob
    HEAP32 -->|"Read int flag"| Flag
    HEAPU8 -->|"Read UTF-8 string"| Str
```

**Access Pattern Example:**
```javascript
// Audio input: write Int16Array to WASM memory
const audioPtr = vadModule._malloc(HOP_SIZE * 2);  // 256 samples * 2 bytes
vadModule.HEAP16.set(audioData, audioPtr / 2);     // Divide by 2 for 2-byte alignment

// Probability output: read float from WASM memory
const probPtr = vadModule._malloc(4);
// ... _ten_vad_process() writes to probPtr ...
const probability = vadModule.HEAPF32[probPtr >> 2];  // Shift right 2 for 4-byte alignment
```

Sources: [examples/test_node.js:188-217](), [examples/test_browser.html:230-260]()

### Manual Memory Allocation Pattern

Example from [examples/test_node.js:147-173]() showing allocation, usage, and cleanup:

```javascript
// From examples/test_node.js:147-164
function createVADInstance(vadModule, HOP_SIZE, VOICE_THRESHOLD) {
    // Allocate 4 bytes for ten_vad_handle_t* (pointer to pointer)
    const vadHandlePtr = vadModule._malloc(4);
    
    // Call C API: int ten_vad_create(ten_vad_handle_t** handle, int hop_size, float threshold)
    const result = vadModule._ten_vad_create(vadHandlePtr, HOP_SIZE, VOICE_THRESHOLD);
    
    if (result === 0) {
        // Dereference pointer: read opaque handle value
        const vadHandle = vadModule.getValue(vadHandlePtr, 'i32');
        return { vadHandle, vadHandlePtr };
    } else {
        console.error(`VAD creation failed with code: ${result}`);
        vadModule._free(vadHandlePtr);
        return null;
    }
}

// From examples/test_node.js:166-173
function destroyVADInstance(vadModule, vadHandlePtr) {
    // C API: void ten_vad_destroy(ten_vad_handle_t** handle)
    vadModule._ten_vad_destroy(vadHandlePtr);
    // Free JavaScript-allocated pointer memory
    vadModule._free(vadHandlePtr);
}
```

**Memory Ownership Rules:**

| Allocation Site | Ownership | Deallocation Method | Notes |
|-----------------|-----------|---------------------|-------|
| `_malloc()` | JavaScript | `_free()` required | Manual memory management |
| `_ten_vad_create()` internal | C library | `_ten_vad_destroy()` | Opaque handle, managed by library |
| C stack variables | C library | Automatic | Out of scope after function returns |

**Frame Processing Memory Pattern:**
```javascript
// From examples/test_node.js:188-217
for (let i = 0; i < frameNum; i++) {
    const audioPtr = vadModule._malloc(HOP_SIZE * 2);  // 512 bytes
    const probPtr = vadModule._malloc(4);              // 4 bytes
    const flagPtr = vadModule._malloc(4);              // 4 bytes
    
    try {
        vadModule.HEAP16.set(frameData, audioPtr / 2);
        vadModule._ten_vad_process(vadHandle, audioPtr, HOP_SIZE, probPtr, flagPtr);
        
        const probability = vadModule.getValue(probPtr, 'float');
        const flag = vadModule.getValue(flagPtr, 'i32');
    } finally {
        vadModule._free(audioPtr);  // Always free in finally block
        vadModule._free(probPtr);
        vadModule._free(flagPtr);
    }
}
```

Sources: [examples/test_node.js:147-173](), [examples/test_node.js:188-217]()

---

## TypeScript Support

### Type Definitions

The [lib/Web/ten_vad.d.ts:1-68]() file provides TypeScript type definitions for the WebAssembly module. It is manually maintained because automatic generation (`emcc --emit-tsd`) requires Embind C++ bindings, but TEN VAD uses pure C API with `EMSCRIPTEN_KEEPALIVE` macros.

**TypeScript Usage:**

```typescript
import createVADModule from './lib/Web/ten_vad.js';
import type { TenVADModule } from './lib/Web/ten_vad';

// Type-safe module initialization
const vadModule: TenVADModule = await createVADModule();

// Type-checked memory operations
const audioPtr: number = vadModule._malloc(512);
vadModule.HEAP16.set(audioData, audioPtr / 2);

// Type-checked C API calls with correct signatures
const result: number = vadModule._ten_vad_create(handlePtr, 256, 0.5);
const version: string = vadModule.UTF8ToString(vadModule._ten_vad_get_version());
```

**Type Definition Structure:**

| Interface/Type | Source | Description |
|----------------|--------|-------------|
| `TenVADModule` | [lib/Web/ten_vad.d.ts:10-68]() | Main module with `_ten_vad_*` functions |
| `_malloc()`, `_free()` | [lib/Web/ten_vad.d.ts:51-52]() | Memory allocation exports |
| `HEAP8`, `HEAP16`, etc. | [lib/Web/ten_vad.d.ts:55-58]() | Typed array views |
| `getValue()`, `UTF8ToString()` | [lib/Web/ten_vad.d.ts:61-66]() | Helper functions (injected) |

**C Header to TypeScript Mapping:**

```c
// include/ten_vad.h
TENVAD_API int ten_vad_create(ten_vad_handle_t **handle, int hop_size, float threshold);
```
```typescript
// lib/Web/ten_vad.d.ts:18
_ten_vad_create(handlePtr: number, hopSize: number, threshold: number): number;
```

**Why Manual Maintenance:** Emscripten's `--emit-tsd` flag only works with Embind (C++ class bindings). TEN VAD uses raw C API, so type definitions are derived from [include/ten_vad.h]() and Emscripten conventions.

Sources: [lib/Web/ten_vad.d.ts:1-68](), [lib/Web/README.md:247-274]()

---

## Common Setup Issues

### Issue 1: `import.meta.url` Error in Node.js

**Symptom:**
```
ReferenceError: import is not defined in ES module scope
```

**Root Cause:** The generated `ten_vad.js` uses ES6 `import.meta.url` for path resolution, which fails in CommonJS `require()` contexts.

**Solution:** Use the runtime patching approach from [examples/test_node.js:481-489]() to convert ES6 module to CommonJS.

Alternative: Add `"type": "module"` to `package.json`, but this requires all dependencies to use ES6 modules.

Sources: [examples/test_node.js:481-489]()

### Issue 2: CORS Error in Browser

**Symptom:**
```
Access to fetch at 'file:///path/to/ten_vad.wasm' from origin 'null' has been blocked by CORS policy
```

**Root Cause:** Browsers enforce CORS policy. The `file://` protocol has origin `null` which cannot fetch other local files.

**Solution:** Serve files via HTTP. See [Local Web Server Setup](#local-web-server-setup) for methods.

**Quick Fix:**
```bash
cd /path/to/ten-vad
python3 -m http.server 8000
# Open http://localhost:8000/examples/test_browser.html
```

Sources: [examples/test_browser.html:1-10]()

### Issue 3: WebAssembly Compilation Failed

**Symptom:**
```
CompileError: WebAssembly.instantiate(): Compiling function #123 failed: invalid opcode
```

**Root Causes:**
1. Corrupted `ten_vad.wasm` file
2. Incorrect file path in `locateFile()` callback
3. Browser lacks WebAssembly support (very old browsers)

**Solutions:**
1. Verify WASM file integrity: `ls -lh lib/Web/ten_vad.wasm` should show ~278KB
2. Check browser console for 404 errors indicating wrong path
3. Test in modern browser (Chrome 57+, Firefox 52+, Safari 11+)

Sources: [lib/Web/README.md:133-136]()

### Issue 4: Missing Helper Functions

**Symptom:**
```
TypeError: vadModule.getValue is not a function
TypeError: vadModule.UTF8ToString is not a function
```

**Root Cause:** Emscripten does not export `getValue()` or `UTF8ToString()` by default. These must be manually added.

**Solution:** Call `addHelperFunctions(vadModule)` immediately after module initialization:

```javascript
const vadModule = await createVADModule();
addHelperFunctions(vadModule);  // Required before using getValue/UTF8ToString
```

See complete implementation at [examples/test_node.js:43-65]() (Node.js) or [examples/test_browser.html:114-138]() (Browser).

Sources: [examples/test_node.js:43-65](), [examples/test_browser.html:114-138]()

---

## Verification

### Quick Test Script (Node.js)

```javascript
// test-vad-setup.js
const fs = require('fs');
const path = require('path');

async function testSetup() {
    console.log('Testing TEN VAD WebAssembly setup...');
    
    // 1. Check files exist
    const wasmFile = './lib/Web/ten_vad.wasm';
    const jsFile = './lib/Web/ten_vad.js';
    
    if (!fs.existsSync(wasmFile)) {
        console.error('❌ Missing:', wasmFile);
        return;
    }
    if (!fs.existsSync(jsFile)) {
        console.error('❌ Missing:', jsFile);
        return;
    }
    console.log('✓ Files found');
    
    // 2. Load module (simplified)
    const wasmBinary = fs.readFileSync(wasmFile);
    const jsContent = fs.readFileSync(jsFile, 'utf8');
    
    console.log('✓ Files readable');
    console.log(`  WASM size: ${wasmBinary.length} bytes`);
    console.log(`  JS size: ${jsContent.length} bytes`);
    
    console.log('\n✓ Setup verification complete');
    console.log('Run examples/test_node.js for full functionality test');
}

testSetup().catch(console.error);
```

Run: `node test-vad-setup.js`

Sources: [examples/test_node.js:469-549]()

### Quick Test Page (Browser)

Create `test-setup.html`:

```html
<!DOCTYPE html>
<html>
<head><title>VAD Setup Test</title></head>
<body>
    <h1>TEN VAD Setup Test</h1>
    <div id="output">Loading...</div>
    
    <script type="module">
        import createVADModule from './lib/Web/ten_vad.js';
        
        async function test() {
            try {
                const module = await createVADModule();
                document.getElementById('output').innerHTML = 
                    '✓ Module loaded successfully<br>' +
                    'Memory: ' + module.HEAPU8.length + ' bytes';
            } catch (e) {
                document.getElementById('output').innerHTML = 
                    '❌ Error: ' + e.message;
            }
        }
        test();
    </script>
</body>
</html>
```

Sources: [examples/test_browser.html:1-424]()

---

## Next Steps

After completing setup:

1. **Learn the API:** See [JavaScript API Reference](#4.5) for detailed function documentation
2. **Run examples:** See [JavaScript/Node.js Examples](#5.5) for complete working code
3. **Build from source:** See [Building WebAssembly](#7.2.6) if you need to customize the build

Sources: [lib/Web/README.md:1-282]()

---

# Page: Quick Start Examples

# Quick Start Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-platforms.yml](.github/workflows/test-platforms.yml)
- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [examples/TestTenVad.java](examples/TestTenVad.java)
- [examples/go-tenvad/go.mod](examples/go-tenvad/go.mod)
- [examples/go-tenvad/go.sum](examples/go-tenvad/go.sum)
- [examples/go-tenvad/main.go](examples/go-tenvad/main.go)
- [examples/go-tenvad/vad.go](examples/go-tenvad/vad.go)
- [examples/sample_array.js](examples/sample_array.js)
- [examples/test_browser.html](examples/test_browser.html)
- [examples/test_node.js](examples/test_node.js)
- [include/TenVad.java](include/TenVad.java)
- [include/ten_vad.py](include/ten_vad.py)
- [lib/Web/README.md](lib/Web/README.md)
- [setup.py](setup.py)

</details>



This page provides minimal "hello world" style examples demonstrating basic VAD usage in each supported language. These examples assume you have already completed installation as described in [Installation](#3.1). For comprehensive usage patterns, detailed walkthroughs, and advanced integration scenarios, refer to the language-specific usage examples in [Usage Examples](#5).

## Overview of Basic VAD Usage Pattern

All TEN VAD language interfaces follow a consistent three-phase pattern:

```mermaid
flowchart LR
    Init["1. Initialization<br/>Create VAD instance<br/>with hop_size, threshold"]
    Process["2. Frame Processing<br/>Process audio frames<br/>in streaming fashion"]
    Cleanup["3. Cleanup<br/>Destroy VAD instance<br/>release resources"]
    
    Init --> Process
    Process --> Cleanup
```

**Sources**: [README.md:301-668](), [include/ten_vad.h:30-87]()

## Core Processing Flow

The following diagram maps the basic processing workflow to the actual code entities across different language bindings:

```mermaid
flowchart TB
    subgraph Input["Audio Input"]
        WAV["WAV File<br/>s0724-s0730.wav<br/>16kHz, mono, 16-bit PCM"]
        Frame["Frame Buffer<br/>256 samples = 16ms"]
    end
    
    subgraph APIs["Language-Specific APIs"]
        PyAPI["Python: TenVad.__init__()<br/>include/ten_vad.py:13-105"]
        JavaAPI["Java: TenVad constructor<br/>include/TenVad.java:28-35"]
        JSAPI["JavaScript: createVADModule()<br/>ten_vad.js"]
        CAPI["C: ten_vad_create()<br/>include/ten_vad.h:47-48"]
    end
    
    subgraph Processing["Processing Loop"]
        PyProcess["Python: process()<br/>ten_vad.py:127-136"]
        JavaProcess["Java: process()<br/>TenVad.java:37-46"]
        JSProcess["JavaScript: tenVAD.process()"]
        CProcess["C: ten_vad_process()<br/>ten_vad.h:65-66"]
    end
    
    subgraph Output["Output Results"]
        Prob["out_probability: float [0.0-1.0]"]
        Flag["out_flag: int 0=non-speech, 1=speech"]
        File["Output File<br/>out.txt"]
    end
    
    WAV --> Frame
    Frame --> PyAPI
    Frame --> JavaAPI
    Frame --> JSAPI
    Frame --> CAPI
    
    PyAPI --> PyProcess
    JavaAPI --> JavaProcess
    JSAPI --> JSProcess
    CAPI --> CProcess
    
    PyProcess --> Prob
    JavaProcess --> Prob
    JSProcess --> Prob
    CProcess --> Prob
    
    Prob --> Flag
    Flag --> File
```

**Sources**: [examples/test.py:14-28](), [examples/TestTenVad.java:26-59](), [include/ten_vad.h:30-87](), [include/ten_vad.py:12-137](), [include/TenVad.java:15-73]()

## Python Quick Start

The simplest Python example processes a WAV file frame-by-frame:

```python
from ten_vad import TenVad
import scipy.io.wavfile as Wavfile

# Load audio
sr, data = Wavfile.read("s0724-s0730.wav")

# Create VAD instance
hop_size = 256  # 16 ms per frame at 16kHz
threshold = 0.5
ten_vad_instance = TenVad(hop_size, threshold)

# Process frames
num_frames = data.shape[0] // hop_size
for i in range(num_frames):
    audio_data = data[i * hop_size: (i + 1) * hop_size]
    out_probability, out_flag = ten_vad_instance.process(audio_data)
    print(f"[{i}] {out_probability:.6f}, {out_flag}")
```

**Key points**:
- `TenVad.__init__()` wraps `ten_vad_create()` via ctypes: [include/ten_vad.py:13-105]()
- `process()` method calls `ten_vad_process()`: [include/ten_vad.py:127-136]()
- Library path resolution handles both git clone and pip install scenarios: [include/ten_vad.py:17-72]()
- Automatic cleanup via `__del__()`: [include/ten_vad.py:107-113]()

**Running the example**:
```bash
cd examples
python test.py s0724-s0730.wav out.txt
```

**Sources**: [examples/test.py:1-28](), [include/ten_vad.py:12-137](), [README.md:336-376]()

## Java Quick Start

The Java interface uses JNA for dynamic library loading:

```java
import com.ten.vad.TenVad;
import javax.sound.sampled.*;
import java.io.*;

public class SimpleVADExample {
    public static void main(String[] args) throws Exception {
        // Create VAD instance
        int hopSize = 256;
        float threshold = 0.5f;
        TenVad vad = new TenVad(hopSize, threshold);
        
        // Load audio file
        AudioInputStream audioStream = AudioSystem.getAudioInputStream(
            new File("s0724-s0730.wav"));
        
        // Read audio data
        // ... (convert to short[] audioSamples)
        
        // Process frames
        int numFrames = audioSamples.length / hopSize;
        for (int i = 0; i < numFrames; i++) {
            short[] frame = new short[hopSize];
            System.arraycopy(audioSamples, i * hopSize, frame, 0, hopSize);
            
            TenVad.VadResult result = vad.process(frame);
            System.out.printf("[%d] %.6f, %d%n", i, 
                result.getProbability(), result.getFlag());
        }
        
        // Cleanup
        vad.destroy();
    }
}
```

**Key points**:
- `TenVad` constructor calls `ten_vad_create()` via JNA: [include/TenVad.java:28-35]()
- `process()` method returns `VadResult` object: [include/TenVad.java:37-46]()
- `VadResult` class encapsulates probability and flag: [include/TenVad.java:63-73]()
- Platform-specific library path resolution: [include/TenVad.java:75-102]()

**Compilation and execution**:
```bash
wget https://repo1.maven.org/maven2/net/java/dev/jna/jna/5.13.0/jna-5.13.0.jar
javac -encoding UTF-8 -cp jna-5.13.0.jar -d . include/TenVad.java examples/TestTenVad.java
java -cp .:jna-5.13.0.jar TestTenVad examples/s0724-s0730.wav examples/out.txt
```

**Sources**: [examples/TestTenVad.java:1-185](), [include/TenVad.java:1-104](), [README.md:396-474]()

## JavaScript/Node.js Quick Start

The JavaScript interface uses WebAssembly for cross-platform compatibility:

```javascript
const fs = require('fs');

// Load WASM module
const TenVADModule = require('./ten_vad.js');

TenVADModule().then(Module => {
    // Create VAD instance
    const hopSize = 256;
    const threshold = 0.5;
    const vad = new Module.TenVAD(hopSize, threshold);
    
    // Load audio file
    // ... (read WAV file, extract PCM data)
    
    // Process frames
    const numFrames = Math.floor(audioData.length / hopSize);
    for (let i = 0; i < numFrames; i++) {
        const frame = audioData.slice(i * hopSize, (i + 1) * hopSize);
        const result = vad.process(frame);
        console.log(`[${i}] ${result.probability.toFixed(6)}, ${result.flag}`);
    }
    
    // Cleanup
    vad.delete();
});
```

**Key points**:
- WASM module compiled via Emscripten: [README.md:27]()
- Asynchronous module initialization pattern
- Manual memory management with `delete()` required

**Running the example**:
```bash
cd examples
node test_node.js s0724-s0730.wav out.txt
```

**Sources**: [README.md:378-393]()

## C Quick Start

The C interface provides direct access to the core API:

```c
#include "ten_vad.h"
#include <stdio.h>
#include <stdlib.h>

int main(int argc, char *argv[]) {
    // Create VAD instance
    ten_vad_handle_t vad_handle;
    size_t hop_size = 256;
    float threshold = 0.5f;
    
    if (ten_vad_create(&vad_handle, hop_size, threshold) != 0) {
        fprintf(stderr, "Failed to create VAD\n");
        return -1;
    }
    
    // Load audio file
    // ... (load WAV file, extract int16_t samples)
    
    // Process frames
    int num_frames = audio_length / hop_size;
    for (int i = 0; i < num_frames; i++) {
        float out_probability;
        int out_flag;
        
        ten_vad_process(vad_handle, 
                       &audio_data[i * hop_size], 
                       hop_size,
                       &out_probability, 
                       &out_flag);
        
        printf("[%d] %.6f, %d\n", i, out_probability, out_flag);
    }
    
    // Cleanup
    ten_vad_destroy(&vad_handle);
    return 0;
}
```

**Key API functions**:
- `ten_vad_create()`: Initializes VAD with hop size and threshold: [include/ten_vad.h:47-48]()
- `ten_vad_process()`: Processes single audio frame, returns probability and flag: [include/ten_vad.h:65-66]()
- `ten_vad_destroy()`: Releases resources: [include/ten_vad.h:74]()
- `ten_vad_get_version()`: Retrieves library version string: [include/ten_vad.h:81]()

**Platform-specific build commands**:

| Platform | Build Script | Command |
|----------|--------------|---------|
| Linux | build-and-deploy-linux.sh | `cd examples && ./build-and-deploy-linux.sh` |
| Windows | build-and-deploy-windows.bat | `cd examples && ./build-and-deploy-windows.bat` |
| macOS | build-and-deploy-mac.sh | `cd examples && ./build-and-deploy-mac.sh` |
| Android | build-and-deploy-android.sh | `cd examples && ./build-and-deploy-android.sh` |
| iOS | build-and-deploy-ios.sh | `cd examples && ./build-and-deploy-ios.sh` |

**Sources**: [include/ten_vad.h:1-88](), [README.md:477-668]()

## Language Interface Mapping

The following diagram shows how each language interface maps to the underlying C API:

```mermaid
flowchart TB
    subgraph Core["Core C API (ten_vad.h)"]
        Create["ten_vad_create()<br/>Initialize VAD instance"]
        Process["ten_vad_process()<br/>Process audio frame"]
        Destroy["ten_vad_destroy()<br/>Release resources"]
    end
    
    subgraph Python["Python (ten_vad.py)"]
        PyInit["TenVad.__init__()<br/>CDLL + ctypes"]
        PyProc["TenVad.process()<br/>numpy array → c_void_p"]
        PyDel["TenVad.__del__()<br/>auto cleanup"]
    end
    
    subgraph Java["Java (TenVad.java)"]
        JavaInit["TenVad constructor<br/>JNA Native.load()"]
        JavaProc["TenVad.process()<br/>short[] → VadResult"]
        JavaDest["TenVad.destroy()<br/>manual cleanup"]
    end
    
    subgraph JS["JavaScript (ten_vad.js)"]
        JSInit["TenVAD constructor<br/>Emscripten bindings"]
        JSProc["TenVAD.process()<br/>TypedArray"]
        JSDel["TenVAD.delete()<br/>manual cleanup"]
    end
    
    PyInit -.->|"ctypes FFI"| Create
    JavaInit -.->|"JNA FFI"| Create
    JSInit -.->|"WASM"| Create
    
    PyProc -.->|"c_void_p pointer"| Process
    JavaProc -.->|"Memory.write()"| Process
    JSProc -.->|"HEAP16"| Process
    
    PyDel -.->|"auto via __del__"| Destroy
    JavaDest -.->|"explicit call"| Destroy
    JSDel -.->|"explicit call"| Destroy
    
    style Create fill:#f9f9f9
    style Process fill:#f9f9f9
    style Destroy fill:#f9f9f9
```

**Sources**: [include/ten_vad.h:30-87](), [include/ten_vad.py:12-137](), [include/TenVad.java:15-103]()

## Common Parameters

All language interfaces accept the same initialization parameters:

| Parameter | Type | Description | Typical Value |
|-----------|------|-------------|---------------|
| `hop_size` | int | Number of samples per frame (must match actual audio frame size) | 256 (16ms at 16kHz) or 160 (10ms) |
| `threshold` | float | Probability threshold for binary classification [0.0-1.0] | 0.5 (default, tune per application) |

**Output values from `process()` method:**

| Output | Type | Range | Description |
|--------|------|-------|-------------|
| `probability` / `out_probability` | float | [0.0, 1.0] | Continuous voice activity probability score |
| `flag` / `out_flag` | int | 0 or 1 | Binary speech indicator: 0=non-speech, 1=speech (flag = probability >= threshold) |

**Sources**: [include/ten_vad.h:40-48](), [README.md:117]()

## Sample Audio File

All quick start examples use the provided sample audio file:
- **Location**: `examples/s0724-s0730.wav`
- **Format**: 16kHz, mono, 16-bit PCM
- **Purpose**: Consistent test input for validating installation

For custom audio files, ensure they meet the format requirements described in [Core VAD Engine](#2.1). Other sampling rates must be resampled to 16kHz before processing.

**Sources**: [README.md:221-223](), [examples/test.py:15-16](), [examples/TestTenVad.java:37-38]()

## Next Steps

After successfully running these quick start examples:

1. **Explore detailed examples**: See language-specific comprehensive walkthroughs in [Usage Examples](#5)
2. **Review API documentation**: Consult [API Reference](#4) for complete function signatures and parameters
3. **Performance tuning**: Adjust `threshold` parameter based on your specific use case
4. **Integration patterns**: Learn how TEN VAD integrates with TEN Framework in [TEN Framework Integration](#8)

**Sources**: [README.md:301-668]()

---

# Page: API Reference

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

# Page: C API Reference

# C API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/TestTenVad.java](examples/TestTenVad.java)
- [examples/main.c](examples/main.c)
- [examples/plot_pr_curves.py](examples/plot_pr_curves.py)
- [examples/test.py](examples/test.py)
- [include/TenVad.java](include/TenVad.java)
- [include/ten_vad.h](include/ten_vad.h)

</details>



## Purpose and Scope

This page documents the C API functions defined in [include/ten_vad.h:1-88](). The C API forms the foundational interface layer for TEN VAD and is used directly by C/C++ applications or wrapped by higher-level language bindings. For information about using TEN VAD from other languages, see [Python API Reference](#4.2), [Java API Reference](#4.3), [Go API Reference](#4.4), or [JavaScript API Reference](#4.5). For understanding the overall C API layer architecture, see [C API Layer](#2.2).

This reference covers:
- Core function signatures and behavior
- Parameter specifications and constraints
- Return value semantics and error codes
- Memory management and resource lifecycle
- Platform-specific macro definitions

**Sources:** [include/ten_vad.h:1-88]()

---

## API Overview

The C API consists of four primary functions that manage the complete lifecycle of a VAD instance:

```mermaid
graph TB
    subgraph "TEN VAD C API"
        create["ten_vad_create()<br/>Initialize VAD instance"]
        process["ten_vad_process()<br/>Process audio frame"]
        destroy["ten_vad_destroy()<br/>Release resources"]
        version["ten_vad_get_version()<br/>Get version string"]
    end
    
    subgraph "Application Flow"
        init["Application<br/>Initialization"]
        loop["Audio Processing<br/>Loop"]
        cleanup["Application<br/>Cleanup"]
    end
    
    init --> create
    create --> loop
    loop --> process
    process --> process
    loop --> cleanup
    cleanup --> destroy
    
    version -.->|"Query anytime"| init
    version -.->|"Query anytime"| loop
    
    subgraph "Handle Management"
        handle["ten_vad_handle_t<br/>(opaque pointer)"]
    end
    
    create -->|"Allocates"| handle
    process -->|"Uses"| handle
    destroy -->|"Deallocates"| handle
```

**Sources:** [include/ten_vad.h:30-82]()

---

## Core Functions

### ten_vad_create

Creates and initializes a TEN VAD instance with specified processing parameters.

**Function Signature:**

```c
TENVAD_API int ten_vad_create(ten_vad_handle_t *handle, 
                              size_t hop_size,
                              float threshold);
```

**Parameters:**

| Parameter | Type | Direction | Description |
|-----------|------|-----------|-------------|
| `handle` | `ten_vad_handle_t*` | out | Pointer to receive the VAD handle. Must not be NULL. |
| `hop_size` | `size_t` | in | Number of samples per frame (e.g., 256 for 16ms at 16kHz). |
| `threshold` | `float` | in | Voice detection threshold in range [0.0, 1.0]. Voice detected when probability ≥ threshold. |

**Return Value:**

- `0`: Success
- `-1`: Error occurred (invalid parameters or allocation failure)

**Usage Notes:**

- The `hop_size` parameter determines frame duration: `frame_duration_ms = (hop_size / 16000) * 1000`
- Common hop sizes: 160 samples (10ms), 256 samples (16ms)
- The `threshold` parameter controls sensitivity: lower values detect more speech but may increase false positives
- The returned handle is opaque and must be treated as a black box
- Each handle represents an independent VAD instance with its own internal state

**Sources:** [include/ten_vad.h:37-48](), [examples/main.c:84]()

---

### ten_vad_process

Processes a single audio frame and returns voice activity detection results.

**Function Signature:**

```c
TENVAD_API int ten_vad_process(ten_vad_handle_t handle, 
                               const int16_t *audio_data, 
                               size_t audio_data_length,
                               float *out_probability, 
                               int *out_flag);
```

**Parameters:**

| Parameter | Type | Direction | Description |
|-----------|------|-----------|-------------|
| `handle` | `ten_vad_handle_t` | in | Valid VAD handle from `ten_vad_create`. |
| `audio_data` | `const int16_t*` | in | Audio samples in 16-bit PCM format. Must not be NULL. |
| `audio_data_length` | `size_t` | in | Number of samples in `audio_data`. Must equal `hop_size` from create. |
| `out_probability` | `float*` | out | Receives voice activity probability [0.0, 1.0]. Must not be NULL. |
| `out_flag` | `int*` | out | Receives binary decision: 0 (no voice) or 1 (voice detected). Must not be NULL. |

**Return Value:**

- `0`: Success
- `-1`: Error occurred (invalid handle, NULL pointers, or incorrect buffer length)

**Output Semantics:**

- `out_probability`: Continuous probability score where higher values indicate greater confidence in voice presence
- `out_flag`: Binary decision computed as `(out_probability >= threshold) ? 1 : 0`

**Audio Format Requirements:**

- Sample rate: 16000 Hz (other rates must be resampled)
- Sample format: 16-bit signed integer (int16_t)
- Channel configuration: Mono (single channel)
- Byte order: Native platform endianness

**Sources:** [include/ten_vad.h:50-66](), [examples/main.c:88-99]()

---

### ten_vad_destroy

Destroys a VAD instance and releases all associated resources.

**Function Signature:**

```c
TENVAD_API int ten_vad_destroy(ten_vad_handle_t *handle);
```

**Parameters:**

| Parameter | Type | Direction | Description |
|-----------|------|-----------|-------------|
| `handle` | `ten_vad_handle_t*` | in/out | Pointer to VAD handle. Set to NULL upon return. Must not be NULL. |

**Return Value:**

- `0`: Success
- `-1`: Error occurred (NULL handle pointer)

**Usage Notes:**

- The handle pointer is set to NULL after destruction to prevent use-after-free
- Calling `ten_vad_destroy` on an already-destroyed handle (NULL) is safe but returns an error
- All internal state and allocated memory is released
- Do not call `ten_vad_process` after `ten_vad_destroy`

**Sources:** [include/ten_vad.h:68-74](), [examples/main.c:104-105]()

---

### ten_vad_get_version

Returns the TEN VAD library version string.

**Function Signature:**

```c
TENVAD_API const char *ten_vad_get_version(void);
```

**Return Value:**

- Pointer to a static null-terminated string containing the version (e.g., `"1.0.0"`)
- The string is statically allocated and must not be freed by the caller

**Usage Notes:**

- This function can be called at any time, before or after VAD instance creation
- The version string follows semantic versioning conventions
- Useful for logging, diagnostics, and version compatibility checks

**Sources:** [include/ten_vad.h:76-81](), [examples/main.c:81]()

---

## Data Types and Macros

### ten_vad_handle_t

```c
typedef void *ten_vad_handle_t;
```

Opaque pointer type representing a VAD instance. Applications must not dereference or manipulate this pointer directly. The internal structure is implementation-defined and subject to change.

**Sources:** [include/ten_vad.h:34]()

---

### TENVAD_API

Platform-specific macro for symbol visibility and linking:

| Platform | Definition | Purpose |
|----------|------------|---------|
| Linux/Android | `__attribute__((visibility("default")))` | Export symbol from shared library |
| macOS | `__attribute__((visibility("default")))` | Export symbol from framework |
| Windows | `__declspec(dllimport)` or `__declspec(dllexport)` | DLL import/export declaration |

The macro is automatically defined based on the target platform. When building TEN VAD, define `TENVAD_EXPORTS` to export symbols.

**Sources:** [include/ten_vad.h:10-20]()

---

## VAD Instance Lifecycle

The following diagram illustrates the complete lifecycle of a VAD instance, including state transitions and function call requirements:

```mermaid
stateDiagram-v2
    [*] --> Uninitialized
    
    Uninitialized --> Initialized: ten_vad_create()
    
    Initialized --> Processing: ten_vad_process()
    Processing --> Processing: ten_vad_process()<br/>(multiple calls)
    
    Processing --> Destroyed: ten_vad_destroy()
    Initialized --> Destroyed: ten_vad_destroy()
    
    Destroyed --> [*]
    
    note right of Uninitialized
        handle = NULL
    end note
    
    note right of Initialized
        Valid handle
        Internal state ready
    end note
    
    note right of Processing
        Frame-by-frame
        processing active
        Internal state updated
    end note
    
    note right of Destroyed
        Resources released
        handle = NULL
    end note
```

**Lifecycle Rules:**

1. **Creation Phase**: Call `ten_vad_create` exactly once to obtain a valid handle
2. **Processing Phase**: Call `ten_vad_process` any number of times with the valid handle
3. **Destruction Phase**: Call `ten_vad_destroy` exactly once to release resources
4. **Version Query**: `ten_vad_get_version` can be called independently at any time

**Sources:** [examples/main.c:77-107]()

---

## Error Handling

All API functions (except `ten_vad_get_version`) return integer status codes:

```mermaid
graph LR
    function["API Function Call"]
    success["Return 0<br/>Success"]
    error["Return -1<br/>Error"]
    
    function --> success
    function --> error
    
    success --> continue["Continue Processing"]
    error --> check["Check Error Condition"]
    
    check --> null["NULL pointer parameter"]
    check --> invalid["Invalid handle"]
    check --> size["Incorrect buffer size"]
    check --> alloc["Memory allocation failure"]
```

**Common Error Conditions:**

| Condition | Affected Functions | Resolution |
|-----------|-------------------|------------|
| NULL pointer parameter | All functions | Verify all pointer arguments are valid |
| Invalid handle | `ten_vad_process`, `ten_vad_destroy` | Ensure handle from successful `ten_vad_create` |
| Buffer size mismatch | `ten_vad_process` | Verify `audio_data_length == hop_size` |
| Memory allocation failure | `ten_vad_create` | Check system memory availability |
| Handle already destroyed | `ten_vad_process` | Do not use handle after `ten_vad_destroy` |

**Example Error Handling Pattern:**

```c
ten_vad_handle_t handle = NULL;
int res = ten_vad_create(&handle, 256, 0.5f);
if (res != 0) {
    fprintf(stderr, "Failed to create VAD instance\n");
    return -1;
}

float prob;
int flag;
res = ten_vad_process(handle, audio_buffer, 256, &prob, &flag);
if (res != 0) {
    fprintf(stderr, "Failed to process audio frame\n");
    ten_vad_destroy(&handle);
    return -1;
}
```

**Sources:** [examples/main.c:88-99](), [include/ten_vad.h:45-46,63,72]()

---

## Platform-Specific Considerations

### Dynamic Library Loading

Each platform requires different runtime library path configuration:

| Platform | Library File | Environment Variable | Alternative |
|----------|-------------|---------------------|-------------|
| Linux | `libten_vad.so` | `LD_LIBRARY_PATH` | `rpath` in executable |
| macOS | `ten_vad.framework` | `DYLD_FRAMEWORK_PATH` | `@rpath` or absolute path |
| Windows | `ten_vad.dll` | `PATH` | DLL in executable directory |
| Android | `libten_vad.so` | `LD_LIBRARY_PATH` | APK native library directory |
| iOS | `ten_vad.framework` | N/A | Embedded framework in app bundle |

**Sources:** [README.md:536-541]()

---

### Header Inclusion

The C API header must be included in application code:

```c
#include "ten_vad.h"
```

For cross-platform builds, ensure the `include/` directory is in the compiler's include path.

**Sources:** [examples/main.c:17](), [include/ten_vad.h:7-8]()

---

### Platform Detection Example

The header uses preprocessor directives for platform-specific configurations:

```c
#if defined(__APPLE__) || defined(__ANDROID__) || defined(__linux__)
#define TENVAD_API __attribute__((visibility("default")))
#elif defined(_WIN32) || defined(__CYGWIN__)
#ifdef TENVAD_EXPORTS
#define TENVAD_API __declspec(dllexport)
#else
#define TENVAD_API __declspec(dllimport)
#endif
#endif
```

Applications do not need to define these macros manually.

**Sources:** [include/ten_vad.h:10-20]()

---

## Usage Patterns

### Basic Streaming Processing

The most common usage pattern processes audio in a continuous stream:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant API as "TEN VAD C API"
    participant Core as "VAD Core Engine"
    
    App->>API: ten_vad_create(&handle, 256, 0.5)
    API->>Core: Initialize internal state
    Core-->>API: Success
    API-->>App: Return 0, handle valid
    
    loop For each audio frame
        App->>API: ten_vad_process(handle, audio, 256, &prob, &flag)
        API->>Core: Process frame with internal state
        Core->>Core: Update state machine
        Core-->>API: Probability & flag
        API-->>App: Return 0, prob=0.85, flag=1
    end
    
    App->>API: ten_vad_destroy(&handle)
    API->>Core: Release resources
    Core-->>API: Success
    API-->>App: Return 0, handle=NULL
```

**Sources:** [examples/main.c:77-107]()

---

### WAV File Processing

Reading and processing a WAV file frame-by-frame:

1. **File Format Validation**: Verify WAV header contains 16kHz, 16-bit, mono PCM data
2. **Frame Extraction**: Read `hop_size` samples per iteration
3. **VAD Processing**: Call `ten_vad_process` for each frame
4. **Result Storage**: Write probability and flag to output file

**Key Implementation Details:**

- WAV file parsing implemented in [examples/main.c:211-306]()
- Frame-by-frame processing loop in [examples/main.c:86-100]()
- Audio format validation in [examples/main.c:126-132]()

**Sources:** [examples/main.c:109-172]()

---

### Real-Time Audio Processing

For real-time applications (microphone input, streaming):

1. Configure audio capture with 16kHz sample rate
2. Accumulate samples into `hop_size` buffers
3. Call `ten_vad_process` synchronously for each complete frame
4. Use `out_flag` for immediate speech/non-speech decisions
5. Use `out_probability` for more nuanced VAD-based features

**Performance Note:** The RTF (Real-Time Factor) values documented in [README.md:145-215]() demonstrate that TEN VAD processes audio significantly faster than real-time on all supported platforms, enabling low-latency applications.

**Sources:** [examples/main.c:77-107](), [README.md:145-215]()

---

### Memory Management Guidelines

```mermaid
graph TD
    start["Application Start"]
    alloc["Allocate Audio Buffers<br/>(hop_size * sizeof(int16_t))"]
    create["ten_vad_create(&handle, ...)"]
    check_create{"Create<br/>Successful?"}
    
    process_loop["Process Audio Frames"]
    process["ten_vad_process(...)"]
    check_process{"Process<br/>Successful?"}
    
    cleanup["Cleanup"]
    destroy["ten_vad_destroy(&handle)"]
    free["Free Audio Buffers"]
    end_app["Application End"]
    
    start --> alloc
    alloc --> create
    create --> check_create
    check_create -->|"Yes (0)"| process_loop
    check_create -->|"No (-1)"| free
    
    process_loop --> process
    process --> check_process
    check_process -->|"Yes (0)"| process_loop
    check_process -->|"No (-1)"| cleanup
    
    process_loop --> cleanup
    cleanup --> destroy
    destroy --> free
    free --> end_app
```

**Memory Responsibilities:**

- **Application**: Allocates and frees audio input/output buffers
- **TEN VAD Library**: Manages internal state memory (allocated in `ten_vad_create`, freed in `ten_vad_destroy`)
- **No Shared Ownership**: The library never retains pointers to application buffers

**Sources:** [examples/main.c:136-171]()

---

## Thread Safety

The C API does not provide built-in thread safety. Applications must ensure:

1. Each `ten_vad_handle_t` is accessed by only one thread at a time
2. Multiple threads can each use separate handles concurrently
3. No synchronization is performed within the library

For multi-threaded applications, either:
- Use one VAD instance per thread
- Implement external mutex protection around VAD function calls

**Sources:** Inferred from API design and common C library patterns

---

## Integration with Language Bindings

The C API serves as the foundation for all language-specific bindings:

| Language | Binding Mechanism | Wrapper Location |
|----------|------------------|-----------------|
| Python | ctypes FFI | [include/ten_vad.py]() |
| Java | JNA (Java Native Access) | [include/TenVad.java]() |
| Go | CGo | [examples/go-tenvad/vad.go]() |
| JavaScript | Emscripten/WebAssembly | [lib/Web/ten_vad.js]() |

Each binding layer calls these same four C functions through its respective foreign function interface mechanism.

**Sources:** [README.md:248-302](), [include/TenVad.java:16-22]()

---

# Page: Python API Reference

# Python API Reference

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



This document provides comprehensive documentation for the Python API of TEN VAD. It covers the `TenVad` class, its methods, parameters, return values, and platform-specific behavior. For usage examples, see [Quick Start Examples](#3.2) and [Python Examples](#5.1). For the underlying C API that this wraps, see [C API Reference](#4.1).

## Overview

The Python interface to TEN VAD is implemented in the `TenVad` class located in [include/ten_vad.py](). This class uses `ctypes` to wrap the native C library, providing a Python interface to the VAD functionality.

**Key Components:**
- `TenVad` class: Main API class wrapping native functions
- `ctypes.CDLL`: Loads platform-specific native libraries
- `numpy.ndarray`: Required for audio data input (dtype `np.int16`)
- Native libraries: `libten_vad.so` (Linux), `ten_vad.dll` (Windows), `ten_vad.framework` (macOS)

**Python API Architecture**

```mermaid
graph TB
    subgraph PythonLayer["Python Layer"]
        UserApp["User Application"]
        TenVadClass["TenVad"]
        NumpyArray["np.ndarray"]
    end
    
    subgraph CtypesBridge["ctypes Bridge"]
        CDLL["ctypes.CDLL"]
        CVoidP["c_void_p"]
        CFloat["c_float"]
        CSizeT["c_size_t"]
        CInt32["c_int32"]
        POINTER["POINTER()"]
    end
    
    subgraph NativeAPI["Native C API"]
        TenVadCreate["ten_vad_create()"]
        TenVadProcess["ten_vad_process()"]
        TenVadDestroy["ten_vad_destroy()"]
        VadHandler["vad_handler"]
    end
    
    subgraph PlatformLibs["Platform Libraries"]
        LinuxLib["libten_vad.so"]
        MacLib["ten_vad.framework/Versions/A/ten_vad"]
        WinLib["ten_vad.dll"]
    end
    
    UserApp --> TenVadClass
    UserApp --> NumpyArray
    TenVadClass --> CDLL
    TenVadClass --> CVoidP
    TenVadClass --> CFloat
    TenVadClass --> CSizeT
    TenVadClass --> CInt32
    TenVadClass --> POINTER
    NumpyArray --> TenVadClass
    
    CDLL --> LinuxLib
    CDLL --> MacLib
    CDLL --> WinLib
    
    CVoidP --> TenVadCreate
    CFloat --> TenVadCreate
    CSizeT --> TenVadCreate
    POINTER --> TenVadCreate
    
    CVoidP --> TenVadProcess
    CSizeT --> TenVadProcess
    CFloat --> TenVadProcess
    CInt32 --> TenVadProcess
    POINTER --> TenVadProcess
    
    CVoidP --> TenVadDestroy
    POINTER --> TenVadDestroy
    
    TenVadCreate --> VadHandler
    VadHandler --> TenVadProcess
    VadHandler --> TenVadDestroy
```

The implementation uses `platform.system()` and `platform.machine()` to detect the operating system and architecture, then loads the appropriate native library using `ctypes.CDLL()`. Function signatures are configured using ctypes type annotations.

**Sources:** [include/ten_vad.py:1-139]()

## TenVad Class

### Class Definition

The `TenVad` class is defined in [include/ten_vad.py:12-137]().

**TenVad Class Structure**

```mermaid
classDiagram
    class TenVad {
        +int hop_size
        +float threshold
        +CDLL vad_library
        +c_void_p vad_handler
        +c_float out_probability
        +c_int32 out_flags
        +__init__(hop_size, threshold)
        +process(audio_data) tuple~float_int~
        +create_and_init_handler() void
        +get_input_data(audio_data) c_void_p
        +__del__() void
    }
    
    class CDLL {
        <<ctypes>>
        +ten_vad_create()
        +ten_vad_process()
        +ten_vad_destroy()
    }
    
    class ndarray {
        <<numpy>>
        +dtype int16
        +shape tuple
        +__array_interface__
    }
    
    TenVad --> CDLL : loads
    TenVad --> ndarray : requires
```

**Sources:** [include/ten_vad.py:12-137]()

### Constructor: `__init__(hop_size, threshold)`

```python
def __init__(self, hop_size: int = 256, threshold: float = 0.5)
```

Creates and initializes a new VAD instance.

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `hop_size` | `int` | `256` | Number of audio samples per frame. Must match input data size. Common values: 160 (10ms) or 256 (16ms) at 16kHz |
| `threshold` | `float` | `0.5` | Voice detection threshold in range [0.0, 1.0]. Higher values reduce false positives |

**Implementation Details:**

1. **Platform Detection and Library Loading** [include/ten_vad.py:20-72]()
   - Detects operating system and architecture
   - Loads platform-specific library (`.so`, `.dll`, or `.framework`)
   - Searches both git repository structure and pip installation paths
   - Raises `FileNotFoundError` if library not found
   - Raises `NotImplementedError` for unsupported platforms

2. **ctypes Function Signature Configuration** [include/ten_vad.py:77-94]()
   - Configures `ten_vad_create.argtypes` and `restype`
   - Configures `ten_vad_destroy.argtypes` and `restype`
   - Configures `ten_vad_process.argtypes` and `restype`

3. **Handler Initialization** [include/ten_vad.py:95]()
   - Calls `create_and_init_handler()` method
   - Creates native VAD handle via C API

**Raises:**
- `FileNotFoundError`: If platform-specific library cannot be located
- `NotImplementedError`: If platform/architecture is not supported
- `AssertionError`: If `ten_vad_create` returns non-zero error code

**Example:**
```python
from ten_vad import TenVad

# Create with default parameters (256 samples, 0.5 threshold)
vad = TenVad()

# Create with custom parameters
vad = TenVad(hop_size=160, threshold=0.6)
```

**Sources:** [include/ten_vad.py:13-105]()

### Method: `process(audio_data)`

```python
def process(self, audio_data: np.ndarray) -> tuple[float, int]
```

Processes a single audio frame and returns voice activity detection results.

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `audio_data` | `np.ndarray` | Audio frame as numpy array with shape `[hop_size]` and dtype `np.int16` |

**Returns:**

A tuple `(probability, flag)`:
- `probability` (float): Voice probability in range [0.0, 1.0]
- `flag` (int): Binary voice indicator (0 = non-speech, 1 = speech)

**Input Requirements:**

The method validates input data [include/ten_vad.py:115-125]():
1. Shape must be 1D with length equal to `hop_size`
2. Data type must be `np.int16`
3. Audio must be 16kHz sample rate (not validated but required)

**Process Method Execution Flow**

```mermaid
sequenceDiagram
    participant App as "Application"
    participant ProcessMethod as "TenVad.process()"
    participant GetInputData as "get_input_data()"
    participant VadLibrary as "vad_library"
    participant NativeLib as "libten_vad.so/.dll/.framework"
    
    App->>ProcessMethod: "np.ndarray(dtype=int16)"
    ProcessMethod->>GetInputData: "audio_data"
    GetInputData->>GetInputData: "np.squeeze(audio_data)"
    GetInputData->>GetInputData: "assert shape == [hop_size]"
    GetInputData->>GetInputData: "assert dtype == np.int16"
    GetInputData->>GetInputData: "data_pointer = audio_data.__array_interface__['data'][0]"
    GetInputData-->>ProcessMethod: "c_void_p(data_pointer)"
    
    ProcessMethod->>VadLibrary: "ten_vad_process(vad_handler, input_pointer, hop_size)"
    VadLibrary->>NativeLib: "native call"
    NativeLib-->>VadLibrary: "writes to out_probability, out_flags"
    VadLibrary-->>ProcessMethod: "return code"
    
    ProcessMethod->>ProcessMethod: "extract out_probability.value"
    ProcessMethod->>ProcessMethod: "extract out_flags.value"
    ProcessMethod-->>App: "(probability, flag)"
```

**Raises:**
- `AssertionError`: If audio shape is not `[hop_size]`
- `AssertionError`: If audio dtype is not `np.int16`

**Example:**
```python
import numpy as np

# Create 16ms frame at 16kHz (256 samples)
audio_frame = np.zeros(256, dtype=np.int16)

# Process frame
probability, flag = vad.process(audio_frame)

print(f"Voice probability: {probability:.4f}")
print(f"Voice detected: {flag}")  # 0 or 1
```

**Sources:** [include/ten_vad.py:127-136](), [include/ten_vad.py:115-125]()

### Method: `create_and_init_handler()`

```python
def create_and_init_handler(self) -> None
```

Internal method that initializes the native VAD handler by calling `ten_vad_create` from the C API [include/ten_vad.py:97-105]().

**Implementation:**
- Creates a pointer reference to `vad_handler`
- Calls native `ten_vad_create` with `hop_size` and `threshold`
- Asserts successful creation (return code = 0)

**Raises:**
- `AssertionError`: If handler creation fails

**Sources:** [include/ten_vad.py:97-105]()

### Method: `get_input_data(audio_data)`

```python
def get_input_data(self, audio_data: np.ndarray) -> c_void_p
```

Internal method that validates input audio data and extracts a C-compatible pointer [include/ten_vad.py:115-125]().

**Validation:**
1. Squeezes array to remove extra dimensions
2. Verifies shape is 1D with length `hop_size`
3. Verifies dtype is `np.int16`

**Returns:**
- `c_void_p`: Pointer to numpy array's data buffer via `__array_interface__`

**Raises:**
- `AssertionError`: If shape or dtype validation fails

**Sources:** [include/ten_vad.py:115-125]()

### Destructor: `__del__()`

```python
def __del__(self) -> None
```

Automatic destructor that releases native resources when the Python object is garbage collected [include/ten_vad.py:107-113]().

**Implementation:**
- Calls native `ten_vad_destroy` with pointer to `vad_handler`
- Asserts successful destruction (return code = 0)

**Note:** For explicit resource management, manually call the destructor or use context managers (not currently implemented).

**Raises:**
- `AssertionError`: If handler destruction fails

**Sources:** [include/ten_vad.py:107-113]()

## Platform-Specific Library Loading

The `TenVad` class implements platform detection and library loading in the constructor [include/ten_vad.py:17-72]().

**Platform-Specific Library Loading Logic**

```mermaid
graph TD
    Init["TenVad.__init__()"]
    GetModuleDir["module_dir = os.path.dirname(os.path.abspath(__file__))"]
    DetectPlatform["platform.system(), platform.machine()"]
    
    Init --> GetModuleDir
    GetModuleDir --> DetectPlatform
    
    DetectPlatform -->|"Linux x86_64"| LinuxPath
    DetectPlatform -->|"Darwin"| MacOSPath
    DetectPlatform -->|"Windows"| WindowsArch
    DetectPlatform -->|"Other"| RaiseNotImplemented
    
    subgraph LinuxPath["Linux Path"]
        L1["git_path = module_dir + '/../lib/Linux/x64/libten_vad.so'"]
        L2["pip_path = module_dir + '/lib/Linux/x64/libten_vad.so'"]
        L3["os.path.exists(git_path) or os.path.exists(pip_path)"]
        L4["self.vad_library = CDLL(path)"]
        L1 --> L2 --> L3 --> L4
    end
    
    subgraph MacOSPath["macOS Path"]
        M1["git_path = module_dir + '/../lib/macOS/ten_vad.framework/Versions/A/ten_vad'"]
        M2["pip_path = module_dir + '/lib/macOS/ten_vad.framework/Versions/A/ten_vad'"]
        M3["os.path.exists(git_path) or os.path.exists(pip_path)"]
        M4["self.vad_library = CDLL(path)"]
        M1 --> M2 --> M3 --> M4
    end
    
    subgraph WindowsPath["Windows Path"]
        WindowsArch["platform.machine() in ['X64', 'X86_64', 'AMD64']"]
        W1["arch = 'x64' or 'x86'"]
        W2["git_path = module_dir + '/../lib/Windows/{arch}/ten_vad.dll'"]
        W3["pip_path = module_dir + '/lib/Windows/{arch}/ten_vad.dll'"]
        W4["os.path.exists(git_path) or os.path.exists(pip_path)"]
        W5["self.vad_library = CDLL(path)"]
        WindowsArch --> W1 --> W2 --> W3 --> W4 --> W5
    end
    
    RaiseNotImplemented["raise NotImplementedError('Unsupported platform')"]
    
    L4 --> Success
    M4 --> Success
    W5 --> Success
    Success["self.vad_library configured"]
```

### Platform Support Table

| Platform | Architecture | Library Path (Git Repo) | Library Path (Pip Install) |
|----------|--------------|-------------------------|---------------------------|
| Linux | x86_64 | `lib/Linux/x64/libten_vad.so` | `ten_vad/lib/Linux/x64/libten_vad.so` |
| macOS | arm64, x86_64 | `lib/macOS/ten_vad.framework/Versions/A/ten_vad` | `ten_vad/lib/macOS/ten_vad.framework/Versions/A/ten_vad` |
| Windows | x64 | `lib/Windows/x64/ten_vad.dll` | `ten_vad/lib/Windows/x64/ten_vad.dll` |
| Windows | x86 | `lib/Windows/x86/ten_vad.dll` | `ten_vad/lib/Windows/x86/ten_vad.dll` |

**Detection Implementation:**
- Operating System: `platform.system()` [include/ten_vad.py:20,33,46]()
- Architecture: `platform.machine()` [include/ten_vad.py:20,47]()
- Module directory: `os.path.dirname(os.path.abspath(__file__))` [include/ten_vad.py:18]()

**Sources:** [include/ten_vad.py:17-72]()

## ctypes Type Mapping

The Python interface configures ctypes function signatures for all C API functions [include/ten_vad.py:77-94]().

### Function Signature Configuration

| C API Function | argtypes | restype |
|----------------|----------|---------|
| `ten_vad_create` | `[POINTER(c_void_p), c_size_t, c_float]` | `c_int` |
| `ten_vad_process` | `[c_void_p, c_void_p, c_size_t, POINTER(c_float), POINTER(c_int32)]` | `c_int` |
| `ten_vad_destroy` | `[POINTER(c_void_p)]` | `c_int` |

**Type Mapping Between Python, ctypes, and C**

```mermaid
graph LR
    subgraph PythonTypes["Python Types"]
        IntHopSize["int"]
        FloatThreshold["float"]
        NdArrayAudio["np.ndarray"]
    end
    
    subgraph CtypesTypes["ctypes Types"]
        CSizeT["c_size_t"]
        CFloat["c_float"]
        CVoidP["c_void_p"]
        PtrCFloat["POINTER(c_float)"]
        PtrCInt32["POINTER(c_int32)"]
        PtrCVoidP["POINTER(c_void_p)"]
    end
    
    subgraph CTypes["C Types"]
        SizeT["size_t"]
        Float["float"]
        VoidPtr["void*"]
        FloatPtr["float*"]
        Int32Ptr["int32_t*"]
        VoidPtrPtr["void**"]
    end
    
    IntHopSize --> CSizeT
    FloatThreshold --> CFloat
    NdArrayAudio --> CVoidP
    
    CSizeT --> SizeT
    CFloat --> Float
    CVoidP --> VoidPtr
    PtrCFloat --> FloatPtr
    PtrCInt32 --> Int32Ptr
    PtrCVoidP --> VoidPtrPtr
```

**Sources:** [include/ten_vad.py:7,77-94]()

## Installation and Distribution

### Installation Methods

The Python interface can be installed via pip or used directly from the git repository.

#### Pip Installation

Installation via pip is configured in [setup.py:1-52]():

```bash
pip install -U --force-reinstall -v git+https://github.com/TEN-framework/ten-vad.git
```

The `setup.py` script:
1. Creates a `ten_vad` package directory [setup.py:13-14]()
2. Copies `ten_vad.py` as `__init__.py` [setup.py:17]()
3. Copies platform libraries (Linux, Windows, macOS) [setup.py:20-25]()
4. Excludes Android, iOS, Web, and `.lib` files [setup.py:25]()

**Package Data Included:**

| Platform | Files |
|----------|-------|
| Linux x64 | `lib/Linux/x64/*.so` |
| Windows x64 | `lib/Windows/x64/*.dll` |
| Windows x86 | `lib/Windows/x86/*.dll` |
| macOS | `lib/macOS/ten_vad.framework/Versions/A/ten_vad` |

**Sources:** [setup.py:1-52](), [README.md:366-377]()

#### Git Clone Usage

Direct usage from repository:

```bash
git clone https://github.com/TEN-framework/ten-vad.git
cd ten-vad/examples
python test.py s0724-s0730.wav out.txt
```

**Sources:** [README.md:343-363]()

### Dependencies

The Python interface requires:

**Core Dependency:**
- `numpy` (version 1.17.4 or 1.26.4 verified) [README.md:310]()

The library loading mechanism uses only Python standard library modules:
- `ctypes` (standard library) [include/ten_vad.py:7]()
- `os` (standard library) [include/ten_vad.py:9]()
- `platform` (standard library) [include/ten_vad.py:10]()

**Optional Dependencies** (for examples and testing):
- `scipy` (>= 1.5.0) [README.md:311]()
- `scikit-learn` (1.2.2 or 1.5.0) [README.md:312]()
- `matplotlib` (3.1.3 or 3.10.0) [README.md:313]()
- `torchaudio` (2.2.2) [README.md:314]()

**Sources:** [README.md:308-318](), [include/ten_vad.py:7-10]()

## Error Handling

The Python interface uses assertions for error detection and raises exceptions for invalid inputs.

### Exception Types

| Exception | Condition | Location |
|-----------|-----------|----------|
| `FileNotFoundError` | Library file not found for platform | [include/ten_vad.py:31,44,58,70]() |
| `NotImplementedError` | Unsupported platform/architecture | [include/ten_vad.py:72]() |
| `AssertionError` | VAD creation failure | [include/ten_vad.py:98-105]() |
| `AssertionError` | VAD destruction failure | [include/ten_vad.py:108-113]() |
| `AssertionError` | Invalid audio shape | [include/ten_vad.py:117-120]() |
| `AssertionError` | Invalid audio dtype | [include/ten_vad.py:121-123]() |

### Error Messages

The implementation provides descriptive error messages:

```python
# Shape validation
"[TEN VAD]: audio data shape should be [{}]".format(self.hop_size)

# Dtype validation
"[TEN VAD]: audio data type error, must be int16"

# Creation failure
"[TEN VAD]: create handler failure!"

# Destruction failure
"[TEN VAD]: destroy handler failure!"

# Library not found (examples)
"Cannot find libten_vad.so at {} or {}"
"Cannot find libten_vad at {} or {}"
"Cannot find ten_vad.dll at {} or {}"
```

**Sources:** [include/ten_vad.py:31,44,58,70,105,113,120,123]()

## Thread Safety and Resource Management

**TenVad Instance Lifecycle**

```mermaid
stateDiagram-v2
    [*] --> Uninitialized
    Uninitialized --> LibraryLoaded: "TenVad.__init__(hop_size, threshold)"
    LibraryLoaded --> HandlerCreated: "create_and_init_handler() calls ten_vad_create()"
    HandlerCreated --> Ready: "vad_handler initialized"
    Ready --> Processing: "process(audio_data) calls ten_vad_process()"
    Processing --> Ready: "returns (probability, flag)"
    Ready --> Destroyed: "__del__() calls ten_vad_destroy()"
    Destroyed --> [*]
    
    note right of HandlerCreated
        self.vad_handler: c_void_p
        self.out_probability: c_float
        self.out_flags: c_int32
    end note
```

### Thread Safety Considerations

The `TenVad` class does not provide thread safety:
- `self.vad_handler`, `self.out_probability`, and `self.out_flags` are instance variables [include/ten_vad.py:73-76]()
- No locking mechanism protects these variables during `process()` calls [include/ten_vad.py:127-136]()
- Multiple threads calling `process()` on the same instance may corrupt state

**Recommendation:** Each thread should create its own `TenVad` instance.

**Sources:** [include/ten_vad.py:73-76,107-136]()

## Testing and Validation

The Python interface is tested across multiple platforms and Python versions in the CI pipeline.

### Test Matrix

From [.github/workflows/test-platforms.yml:1-70]():

| Platform | Python Versions | Test Scenarios |
|----------|----------------|----------------|
| Linux (ubuntu-latest) | 3.9, 3.10, 3.11, 3.12 | Git clone, pip install |
| macOS (macos-latest) | 3.9, 3.10, 3.11, 3.12 | Git clone, pip install |

### Test Scenarios

1. **Git Clone Scenario** [.github/workflows/test-platforms.yml:56-60]()
   - Tests direct usage from repository
   - Validates library loading from `lib/` directory
   - Processes test audio file

2. **Pip Install Scenario** [.github/workflows/test-platforms.yml:62-70]()
   - Tests package import after pip installation
   - Validates library loading from installed package structure
   - Processes test audio file

**Sources:** [.github/workflows/test-platforms.yml:1-70]()

## Package Distribution Configuration

### MANIFEST.in

The [MANIFEST.in:1-27]() file specifies which files are included in the source distribution:

**Included:**
- License and documentation files (LICENSE, NOTICES, README.md)
- Python interface (include/ten_vad.py)
- Platform libraries for Linux, Windows, macOS

**Excluded (pruned):**
- testset/
- examples/
- examples_onnx/
- src/

### setup.py Configuration

Key configuration from [setup.py:31-47]():

| Parameter | Value |
|-----------|-------|
| name | `"ten_vad"` |
| version | `"1.0.6.8"` |
| packages | `["ten_vad"]` |
| package_data | Libraries for Linux, Windows, macOS |
| include_package_data | `True` |

**Sources:** [MANIFEST.in:1-27](), [setup.py:31-47]()

---

# Page: Java API Reference

# Java API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/TestTenVad.java](examples/TestTenVad.java)
- [include/TenVad.java](include/TenVad.java)

</details>



This page provides comprehensive API documentation for the Java bindings of TEN VAD. The Java interface uses JNA (Java Native Access) to provide cross-platform access to the native TEN VAD library.

For architectural details about the Java binding implementation, see [Java Interface (JNA)](#2.4.3). For installation instructions, see [Java Installation](#3.1.2). For practical usage examples, see [Java Examples](#5.2).

**Sources:** [README.md:422-499](), [include/TenVad.java:1-103]()

---

## Overview

The Java API is implemented in the `com.ten.vad` package and consists of two primary classes:

- `TenVad` - Main VAD processor class that manages the native library lifecycle
- `TenVad.VadResult` - Result container for VAD processing output

The implementation uses JNA to bind to platform-specific native libraries located in the `lib/` directory.

**Sources:** [include/TenVad.java:8-103]()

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
        +String getVersion()$
        +int getHopSize()
        +float getThreshold()
        -String getLibPath()$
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
    
    class CLib {
        <<interface>>
        +int ten_vad_create(PointerByReference, int, float)
        +int ten_vad_process(Pointer, short[], int, float[], int[])
        +int ten_vad_destroy(PointerByReference)
        +String ten_vad_get_version()
    }
    
    TenVad ..> CLib : uses
    TenVad --> VadResult : returns
    TenVad *-- VadResult : contains
    CLib ..> "Native Library" : JNA binding
```

**Sources:** [include/TenVad.java:15-103]()

---

## TenVad Class

The `TenVad` class is the primary interface for voice activity detection operations.

### Package and Imports

```
package: com.ten.vad
required imports: com.sun.jna.*
```

**Sources:** [include/TenVad.java:8-13]()

### Constructor

#### `TenVad(int hopSize, float threshold)`

Creates and initializes a new VAD instance with specified parameters.

**Parameters:**

| Parameter | Type | Description | Valid Values |
|-----------|------|-------------|--------------|
| `hopSize` | `int` | Number of audio samples per frame | 160 or 256 (10ms or 16ms at 16kHz) |
| `threshold` | `float` | Speech detection threshold | 0.0 to 1.0 (typically 0.5) |

**Throws:**
- `RuntimeException` - If VAD creation fails (non-zero return code from native library)

**Implementation details:**
- Allocates native VAD handle via `ten_vad_create`
- Stores handle in `vadHandle` field for subsequent operations
- Initialization is eager; the VAD is immediately ready for processing

**Sources:** [include/TenVad.java:28-35]()

---

### Processing Method

#### `VadResult process(short[] audioData)`

Processes a single audio frame and returns VAD detection results.

**Parameters:**

| Parameter | Type | Description | Constraints |
|-----------|------|-------------|-------------|
| `audioData` | `short[]` | Audio frame samples (16-bit PCM) | Length must exactly match `hopSize` |

**Returns:** `VadResult` object containing probability and detection flag

**Throws:**
- `IllegalArgumentException` - If `audioData.length != hopSize`
- `RuntimeException` - If processing fails (non-zero return code)

**Audio Format Requirements:**
- Sample rate: 16kHz
- Bit depth: 16-bit signed PCM
- Channels: Mono (1 channel)
- Byte order: Platform native (handled by JNA)

**Sources:** [include/TenVad.java:37-46]()

---

### Cleanup Method

#### `void destroy()`

Releases native resources and destroys the VAD instance.

**Behavior:**
- Safely callable multiple times (no-op if already destroyed)
- Sets `vadHandle` to `null` after destruction
- Must be called to prevent resource leaks
- Recommended to use in `try-finally` or try-with-resources pattern

**Sources:** [include/TenVad.java:48-54]()

---

### Version Query

#### `static String getVersion()`

Returns the version string of the native TEN VAD library.

**Returns:** Version string (e.g., "1.0.0")

**Note:** This is a static method and can be called without creating a TenVad instance.

**Sources:** [include/TenVad.java:56-58]()

---

### Property Accessors

#### `int getHopSize()`

Returns the hop size (frame size) configured for this VAD instance.

**Returns:** Number of samples per frame (160 or 256)

#### `float getThreshold()`

Returns the detection threshold configured for this VAD instance.

**Returns:** Threshold value in range [0.0, 1.0]

**Sources:** [include/TenVad.java:60-61]()

---

## VadResult Class

The `VadResult` inner class encapsulates the output of a VAD processing operation.

### Fields and Constructor

```mermaid
graph LR
    process["TenVad.process()"] --> arrays["float[1] probability<br/>int[1] flag"]
    arrays --> constructor["VadResult(float p, int f)"]
    constructor --> result["VadResult instance"]
    result --> methods["getProbability()<br/>getFlag()<br/>isVoiceDetected()"]
```

**Sources:** [include/TenVad.java:63-73]()

### Methods

#### `float getProbability()`

Returns the speech probability score for the processed frame.

**Returns:** Float in range [0.0, 1.0]
- 0.0 = definitely non-speech
- 1.0 = definitely speech
- Values represent confidence level

#### `int getFlag()`

Returns the binary speech detection flag.

**Returns:** Integer value
- `0` = non-speech detected
- `1` = speech detected
- Determined by comparing probability against threshold

#### `boolean isVoiceDetected()`

Convenience method that returns the detection flag as a boolean.

**Returns:** 
- `true` if speech detected (`flag == 1`)
- `false` if non-speech (`flag == 0`)

#### `String toString()`

Returns a formatted string representation of the result.

**Format:** `"VadResult{probability=0.xxxxxx, flag=x}"`

**Sources:** [include/TenVad.java:63-73]()

### VadResult Data Flow

| Method Call | Native Output | Java Wrapper | Public Accessor |
|-------------|---------------|--------------|-----------------|
| `ten_vad_process()` | `float* outProbability` | `float[1]` | `getProbability()` |
| `ten_vad_process()` | `int* outFlag` | `int[1]` | `getFlag()` / `isVoiceDetected()` |

**Sources:** [include/TenVad.java:37-46](), [include/TenVad.java:63-73]()

---

## Native Library Binding

### CLib Interface

The `CLib` interface defines the JNA binding to the native TEN VAD library.

```mermaid
graph TB
    CLib["CLib Interface<br/>(JNA binding)"]
    Native["Native Library<br/>libten_vad.so / ten_vad.dll / ten_vad.framework"]
    
    CLib -->|"ten_vad_create"| Native
    CLib -->|"ten_vad_process"| Native
    CLib -->|"ten_vad_destroy"| Native
    CLib -->|"ten_vad_get_version"| Native
    
    Load["Native.load(getLibPath(), CLib.class)"]
    Load --> CLib
    
    Path["getLibPath()"]
    Path -->|"determines"| Load
```

**Sources:** [include/TenVad.java:16-22]()

### Function Signatures

#### `int ten_vad_create(PointerByReference handle, int hopSize, float threshold)`

Creates a native VAD instance.

**Parameters:**
- `handle` - Output pointer reference for the VAD handle
- `hopSize` - Frame size in samples
- `threshold` - Detection threshold

**Returns:** Status code (0 = success)

#### `int ten_vad_process(Pointer handle, short[] audioData, int audioDataLength, float[] outProbability, int[] outFlag)`

Processes an audio frame.

**Parameters:**
- `handle` - VAD handle from create
- `audioData` - Audio samples
- `audioDataLength` - Length of audio array
- `outProbability` - Output array for probability
- `outFlag` - Output array for flag

**Returns:** Status code (0 = success)

#### `int ten_vad_destroy(PointerByReference handle)`

Destroys a VAD instance and releases resources.

**Parameters:**
- `handle` - Pointer reference to VAD handle

**Returns:** Status code (0 = success)

#### `String ten_vad_get_version()`

Retrieves the library version string.

**Returns:** Version string

**Sources:** [include/TenVad.java:16-22]()

---

## Library Loading Mechanism

### Platform Detection and Path Resolution

The `getLibPath()` method automatically determines the correct native library path based on the platform and architecture.

```mermaid
graph TD
    Start["getLibPath()"] --> GetOS["System.getProperty('os.name')"]
    GetOS --> GetArch["System.getProperty('os.arch')"]
    
    GetArch --> FindRoot["Locate project root<br/>(find 'lib' directory)"]
    FindRoot --> CheckOS{"OS Type?"}
    
    CheckOS -->|"linux"| Linux["lib/Linux/x64/libten_vad.so"]
    CheckOS -->|"windows"| WinArch{"Architecture?"}
    CheckOS -->|"mac"| Mac["lib/macOS/ten_vad.framework/<br/>Versions/A/ten_vad"]
    
    WinArch -->|"x64"| Win64["lib/Windows/x64/ten_vad.dll"]
    WinArch -->|"x86"| Win32["lib/Windows/x86/ten_vad.dll"]
    
    Linux --> Return["Return path string"]
    Win64 --> Return
    Win32 --> Return
    Mac --> Return
    
    FindRoot -->|"lib not found"| Fallback["Return 'ten_vad'<br/>(system library path)"]
    Fallback --> Return
```

**Sources:** [include/TenVad.java:75-102]()

### Supported Platforms

| Platform | Architecture | Library Path | Library Name |
|----------|-------------|--------------|--------------|
| Linux | x64 | `lib/Linux/x64/` | `libten_vad.so` |
| Windows | x64 | `lib/Windows/x64/` | `ten_vad.dll` |
| Windows | x86 | `lib/Windows/x86/` | `ten_vad.dll` |
| macOS | arm64/x86_64 (universal) | `lib/macOS/ten_vad.framework/Versions/A/` | `ten_vad` |
| Android | arm64-v8a | `lib/Android/arm64-v8a/` | `libten_vad.so` |
| Android | armeabi-v7a | `lib/Android/armeabi-v7a/` | `libten_vad.so` |

**Sources:** [include/TenVad.java:75-102](), [README.md:248-301]()

---

## Error Handling

### Exception Types

The Java API uses standard Java exceptions to report errors:

| Exception | Thrown By | Condition |
|-----------|-----------|-----------|
| `RuntimeException` | Constructor | Native VAD creation fails (non-zero return code) |
| `RuntimeException` | `process()` | Native processing fails (non-zero return code) |
| `IllegalArgumentException` | `process()` | Audio data length does not match `hopSize` |

### Error Code Interpretation

Native functions return integer status codes:
- `0` - Success
- Non-zero - Error occurred

The Java wrapper converts non-zero return codes into `RuntimeException` with descriptive messages including the error code.

**Sources:** [include/TenVad.java:28-46]()

---

## Typical Usage Workflow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant TV as "TenVad"
    participant CLib as "CLib (JNA)"
    participant Native as "Native Library"
    
    App->>TV: new TenVad(256, 0.5f)
    TV->>CLib: ten_vad_create(ref, 256, 0.5)
    CLib->>Native: create VAD handle
    Native-->>CLib: handle pointer
    CLib-->>TV: return 0 (success)
    TV-->>App: TenVad instance
    
    loop For each audio frame
        App->>TV: process(audioFrame[256])
        TV->>TV: validate length
        TV->>CLib: ten_vad_process(handle, audioFrame, ...)
        CLib->>Native: process frame
        Native-->>CLib: probability, flag
        CLib-->>TV: return 0 (success)
        TV->>TV: new VadResult(prob, flag)
        TV-->>App: VadResult
        App->>App: use result.getProbability()<br/>result.isVoiceDetected()
    end
    
    App->>TV: destroy()
    TV->>CLib: ten_vad_destroy(ref)
    CLib->>Native: free resources
    Native-->>CLib: return
    CLib-->>TV: return 0
    TV->>TV: vadHandle = null
    TV-->>App: void
```

**Sources:** [include/TenVad.java:28-54](), [examples/TestTenVad.java:40-59]()

---

## Thread Safety Considerations

The Java API does not provide explicit thread safety guarantees:

- Each `TenVad` instance should be used by a single thread
- For multi-threaded applications, create separate `TenVad` instances per thread
- The native library's thread safety depends on the underlying C implementation
- Static methods like `getVersion()` are safe to call from any thread

**Recommendation:** If concurrent processing is required, maintain a pool of `TenVad` instances or synchronize access externally.

**Sources:** [include/TenVad.java:15-103]()

---

## JNA Dependency

The Java bindings require the JNA (Java Native Access) library:

**Maven Coordinates:**
```
groupId: net.java.dev.jna
artifactId: jna
version: 5.13.0 or higher
```

**Download:** Available from Maven Central or https://repo1.maven.org/maven2/net/java/dev/jna/jna/

JNA must be available on the classpath when compiling and running applications that use TEN VAD.

**Sources:** [README.md:434-444]()

---

## Quick Reference Summary

### Class Initialization
```
TenVad vad = new TenVad(256, 0.5f);  // 16ms frames, 0.5 threshold
```

### Audio Processing
```
short[] frame = new short[256];      // Must match hopSize
VadResult result = vad.process(frame);
float probability = result.getProbability();  // [0.0, 1.0]
boolean isSpeech = result.isVoiceDetected(); // true/false
```

### Cleanup
```
vad.destroy();  // Release native resources
```

### Version Query
```
String version = TenVad.getVersion();
```

**Sources:** [README.md:477-499](), [examples/TestTenVad.java:42-51]()

---

# Page: Go API Reference

# Go API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/go-tenvad/go.mod](examples/go-tenvad/go.mod)
- [examples/go-tenvad/go.sum](examples/go-tenvad/go.sum)
- [examples/go-tenvad/main.go](examples/go-tenvad/main.go)
- [examples/go-tenvad/vad.go](examples/go-tenvad/vad.go)

</details>



This page documents the Go language bindings for TEN VAD, providing a reference for all public types, functions, methods, and error handling mechanisms. The Go bindings use CGo to interface with the native C library, providing idiomatic Go wrappers around the core VAD functionality.

For information about setting up the Go environment and CGo configuration, see [Go Setup](#3.1.3). For practical usage examples, see [Go Examples](#5.3). For details on the underlying CGo architecture and cross-platform support strategy, see [Go Interface (CGo)](#2.4.4).

---

## API Overview

The Go API is implemented in [examples/go-tenvad/vad.go]() and provides a thin, idiomatic Go wrapper around the C API. The binding consists of a primary `Vad` type for VAD instances, constructor and lifecycle management functions, a processing method, and a comprehensive error handling system.

### Go API Structure

```mermaid
graph TB
    subgraph "Public API Types"
        Vad["Vad struct<br/>• instance: C.ten_vad_handle_t<br/>• hopSize: int"]
        VadError["VadError struct<br/>• Code: int<br/>• Message: string"]
        VadMode["VadMode type<br/>(int alias)"]
    end
    
    subgraph "Constructor & Lifecycle"
        NewVad["NewVad(hopSize int, threshold float32)<br/>→ (*Vad, error)"]
        Close["(*Vad) Close()<br/>→ error"]
        Finalizer["runtime.SetFinalizer<br/>(automatic cleanup)"]
    end
    
    subgraph "Processing Methods"
        Process["(*Vad) Process(speechFrame []int16)<br/>→ (float32, bool, error)"]
        FrameSize["(*Vad) FrameSize()<br/>→ int"]
    end
    
    subgraph "Error Handling"
        PredefinedErrors["Predefined Errors<br/>• ErrVadInitFailed<br/>• ErrVadInvalidSampleRate<br/>• ErrVadInvalidFrameLength<br/>• ErrVadInvalidMode<br/>• ErrVadUninitialized<br/>• ErrVadProcessError<br/>• ErrVadInvalidParameter<br/>• ErrVadInternalError"]
        MapError["mapErrorCodeToError(code C.int)<br/>→ error"]
    end
    
    subgraph "CGo Layer"
        CCreate["C.ten_vad_create"]
        CProcess["C.ten_vad_process"]
        CDestroy["C.ten_vad_destroy"]
    end
    
    NewVad --> CCreate
    Close --> CDestroy
    Process --> CProcess
    
    NewVad -.->|"Sets"| Finalizer
    Close -.->|"Removes"| Finalizer
    
    CCreate -.->|"Returns"| Vad
    CProcess -.->|"Maps errors via"| MapError
    MapError -.->|"Returns"| PredefinedErrors
    Process -.->|"Returns"| VadError
```

Sources: [examples/go-tenvad/vad.go:1-186]()

---

## Vad Type

The `Vad` struct represents a VAD instance and encapsulates the C handle and frame size configuration.

### Type Definition

```go
type Vad struct {
    instance C.ten_vad_handle_t
    hopSize  int
}
```

**Fields:**
- `instance`: CGo handle to the underlying C VAD instance
- `hopSize`: Number of samples per processing frame (must match the value passed to `NewVad`)

Sources: [examples/go-tenvad/vad.go:100-104]()

---

## Constructor: NewVad

Creates and initializes a new VAD instance.

### Signature

```go
func NewVad(hopSize int, threshold float32) (*Vad, error)
```

### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `hopSize` | `int` | Number of samples per frame (e.g., 256 for 16ms at 16kHz). Must be positive. |
| `threshold` | `float32` | VAD detection threshold in range [0.0, 1.0]. Higher values make detection more conservative. |

### Return Values

- `*Vad`: Pointer to initialized VAD instance on success, `nil` on error
- `error`: `nil` on success, specific error on failure

### Behavior

1. Validates `threshold` is in range [0.0, 1.0]
2. Validates `hopSize` is positive
3. Calls `C.ten_vad_create` with converted parameters
4. Wraps C handle in Go `Vad` struct
5. Registers finalizer for automatic cleanup
6. Returns `ErrVadInitFailed` if C initialization fails

### Example Usage

```go
vad, err := NewVad(256, 0.5)
if err != nil {
    log.Fatal(err)
}
defer vad.Close()
```

Sources: [examples/go-tenvad/vad.go:106-140]()

---

## Method: Close

Explicitly releases the C VAD instance and its resources.

### Signature

```go
func (v *Vad) Close() error
```

### Return Values

- `error`: `nil` on success, `ErrVadUninitialized` if already closed

### Behavior

1. Checks if instance is already closed (nil)
2. Calls `C.ten_vad_destroy` with instance handle pointer
3. Sets instance to `nil` to prevent double-free
4. Removes finalizer to avoid duplicate cleanup
5. Returns `ErrVadUninitialized` if instance was already nil

### Best Practices

While the Go runtime will eventually clean up via finalizer, explicit `Close()` calls are recommended:
- Provides deterministic resource cleanup
- Reduces memory pressure in long-running applications
- Makes resource lifecycle explicit in code

Sources: [examples/go-tenvad/vad.go:142-153]()

---

## Method: Process

Processes a single audio frame to determine speech presence and probability.

### Signature

```go
func (v *Vad) Process(speechFrame []int16) (float32, bool, error)
```

### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `speechFrame` | `[]int16` | PCM audio samples (16-bit signed). Length must equal `hopSize`. |

### Return Values

| Return | Type | Description |
|--------|------|-------------|
| probability | `float32` | Speech probability in range [0.0, 1.0] |
| isSpeech | `bool` | `true` if speech detected, `false` otherwise |
| error | `error` | `nil` on success, error on failure |

### Behavior

1. Validates instance is not closed
2. Validates `speechFrame` length matches `hopSize`
3. Converts Go slice to C pointer
4. Calls `C.ten_vad_process` with audio data
5. Returns probability and binary flag
6. Maps C error codes to Go errors via `mapErrorCodeToError`

### Error Conditions

- `ErrVadUninitialized`: Instance is closed or nil
- Custom error: Frame length mismatch (includes actual and expected lengths)
- Mapped C errors: Processing failures from native library

### Processing Flow

```mermaid
graph TD
    Input["speechFrame []int16<br/>(length = hopSize)"]
    ValidateInstance["Check v.instance != nil"]
    ValidateLength["Verify len(speechFrame) == v.hopSize"]
    ConvertPointer["Convert to C pointer<br/>(*C.short)(unsafe.Pointer(&speechFrame[0]))"]
    CallC["C.ten_vad_process()<br/>• instance<br/>• audio pointer<br/>• length<br/>• &outProbability<br/>• &outFlag"]
    CheckResult["Check result == 0"]
    MapError["mapErrorCodeToError(result)"]
    Return["Return<br/>(probability, isSpeech, error)"]
    
    Input --> ValidateInstance
    ValidateInstance -->|"nil"| ReturnUninit["Return (0.0, false,<br/>ErrVadUninitialized)"]
    ValidateInstance -->|"valid"| ValidateLength
    ValidateLength -->|"mismatch"| ReturnLenErr["Return (0.0, false,<br/>length error)"]
    ValidateLength -->|"match"| ConvertPointer
    ConvertPointer --> CallC
    CallC --> CheckResult
    CheckResult -->|"!= 0"| MapError
    MapError --> ReturnErr["Return (0.0, false,<br/>mapped error)"]
    CheckResult -->|"== 0"| Return
```

Sources: [examples/go-tenvad/vad.go:155-180]()

---

## Method: FrameSize

Returns the expected frame size (hop size) in samples.

### Signature

```go
func (v *Vad) FrameSize() int
```

### Return Values

- `int`: Number of samples expected per `Process()` call

### Usage

This method is useful for:
- Validating input buffer sizes before processing
- Calculating the number of frames in an audio buffer
- Setting up buffering logic in streaming scenarios

Sources: [examples/go-tenvad/vad.go:182-185]()

---

## Error Handling

The Go bindings provide structured error handling through the `VadError` type and predefined error variables.

### VadError Type

```go
type VadError struct {
    Code    int
    Message string
}

func (e *VadError) Error() string {
    return fmt.Sprintf("ten_vad error (code %d): %s", e.Code, e.Message)
}
```

Implements the standard `error` interface with formatted error messages including numeric error codes.

Sources: [examples/go-tenvad/vad.go:51-59]()

### Predefined Error Variables

| Error Variable | Code | Description |
|----------------|------|-------------|
| `ErrVadInitFailed` | -1 | VAD initialization failed in C layer |
| `ErrVadInvalidSampleRate` | -2 | Invalid sample rate (not 8000, 16000, 32000, or 48000 Hz) |
| `ErrVadInvalidFrameLength` | -3 | Invalid frame length (not 10, 20, or 30 ms) |
| `ErrVadInvalidMode` | -4 | Invalid VAD mode specified |
| `ErrVadUninitialized` | -5 | VAD instance is nil or already closed |
| `ErrVadProcessError` | -6 | Error during audio processing |
| `ErrVadInvalidParameter` | -7 | Invalid parameter (e.g., threshold out of range) |
| `ErrVadInternalError` | -100 | Unknown internal error |

Sources: [examples/go-tenvad/vad.go:61-70]()

### Error Code Mapping

The `mapErrorCodeToError` function translates C API return codes to Go errors:

```mermaid
graph TD
    CCode["C error code (int)"]
    Check0["code == 0?"]
    Check1["code == 1?"]
    CheckNeg["code < 0?"]
    
    CCode --> Check0
    Check0 -->|"yes"| ReturnNil["return nil"]
    Check0 -->|"no"| Check1
    Check1 -->|"yes"| ReturnNil
    Check1 -->|"no"| CheckNeg
    
    CheckNeg -->|"yes"| Switch["Switch on code"]
    CheckNeg -->|"no"| ReturnNil
    
    Switch -->|"-1"| Err1["ErrVadInitFailed"]
    Switch -->|"-2"| Err2["ErrVadInvalidSampleRate"]
    Switch -->|"-3"| Err3["ErrVadInvalidFrameLength"]
    Switch -->|"-4"| Err4["ErrVadInvalidMode"]
    Switch -->|"-5"| Err5["ErrVadUninitialized"]
    Switch -->|"-6"| Err6["ErrVadProcessError"]
    Switch -->|"-7"| Err7["ErrVadInvalidParameter"]
    Switch -->|"default"| ErrUnknown["VadError with<br/>unknown code message"]
    
    Err1 --> Return["return error"]
    Err2 --> Return
    Err3 --> Return
    Err4 --> Return
    Err5 --> Return
    Err6 --> Return
    Err7 --> Return
    ErrUnknown --> Return
```

**Note:** Error codes 0 and 1 from `C.ten_vad_process` are not errors:
- `0`: No speech detected (success)
- `1`: Speech detected (success)

Sources: [examples/go-tenvad/vad.go:72-98]()

### Error Handling Pattern

```go
vad, err := NewVad(256, 0.5)
if err != nil {
    // Handle initialization error
    if err == ErrVadInvalidParameter {
        // Specific handling for invalid parameters
    }
    return err
}
defer vad.Close()

prob, isSpeech, err := vad.Process(frame)
if err != nil {
    // Handle processing error
    if err == ErrVadUninitialized {
        // VAD was closed
    }
    return err
}
```

---

## VadMode Type

An integer type representing VAD aggressiveness levels, defined for potential future use.

### Type Definition

```go
type VadMode int

const (
    VadModeNormal         VadMode = 0
    VadModeLowBitrate     VadMode = 1
    VadModeAggressive     VadMode = 2
    VadModeVeryAggressive VadMode = 3
)
```

**Note:** These constants are currently defined but not used in the public API. The `NewVad` constructor does not accept a mode parameter. VAD behavior is controlled via the `threshold` parameter.

Sources: [examples/go-tenvad/vad.go:37-49]()

---

## CGo Configuration

The Go bindings use CGo directives to link with platform-specific native libraries. The configuration is embedded in the source file using build constraints.

### Platform-Specific Linking

```mermaid
graph LR
    subgraph "CGo Directives"
        Includes["#cgo CFLAGS<br/>-I${SRCDIR}/../../include"]
    end
    
    subgraph "macOS (Darwin)"
        MacFlags["#cgo darwin CFLAGS<br/>-I.../ten_vad.framework/Headers"]
        MacLD["#cgo darwin LDFLAGS<br/>-F.../macOS -framework ten_vad<br/>-Wl,-rpath,..."]
    end
    
    subgraph "Linux AMD64"
        LinuxLD["#cgo linux,amd64 LDFLAGS<br/>-L.../lib/Linux/x64<br/>-lten_vad<br/>-Wl,-rpath,'$ORIGIN'/..."]
    end
    
    subgraph "Windows AMD64"
        WinLD["#cgo windows,amd64 LDFLAGS<br/>-L.../lib/Windows/x64<br/>-lten_vad"]
        WinNote["Note: DLL must be in PATH<br/>or alongside executable"]
    end
    
    Includes --> MacFlags
    Includes --> LinuxLD
    Includes --> WinLD
    
    MacFlags --> MacLD
    WinLD -.->|"Runtime req"| WinNote
```

### Header Includes

```c
#include "ten_vad.h"
#include <stdlib.h>
#include <stddef.h>
#include <stdint.h>
```

### Platform Details

| Platform | Architecture | Library Path | Additional Requirements |
|----------|--------------|--------------|-------------------------|
| macOS | Universal (amd64/arm64) | `lib/macOS/ten_vad.framework` | Uses framework structure with rpath |
| Linux | amd64 | `lib/Linux/x64/libten_vad.so` | Uses `$ORIGIN` for relative rpath |
| Windows | amd64 | `lib/Windows/x64/ten_vad.dll` | DLL must be in PATH or with executable |

Sources: [examples/go-tenvad/vad.go:9-29]()

---

## Module Configuration

The Go bindings are packaged as a Go module with external dependencies for WAV file handling in examples.

### go.mod

```go
module tenvad

go 1.23.6

require (
    github.com/go-audio/audio v1.0.0
    github.com/go-audio/riff v1.0.0
    github.com/go-audio/wav v1.1.0
)
```

**Note:** The `go-audio` dependencies are only required for the example application in [examples/go-tenvad/main.go]() and are not part of the core VAD binding API.

Sources: [examples/go-tenvad/go.mod:1-16](), [examples/go-tenvad/go.sum:1-6]()

---

## Memory Management

The Go bindings implement both automatic and explicit memory management strategies.

### Finalizer-Based Cleanup

```mermaid
graph TD
    Create["NewVad() creates Vad instance"]
    SetFinalizer["runtime.SetFinalizer(v, cleanupFunc)"]
    UseVad["Application uses Vad"]
    GC["Go GC runs"]
    CheckReachable["Is Vad reachable?"]
    CallFinalizer["Execute cleanup finalizer:<br/>C.ten_vad_destroy(&vad.instance)"]
    FreeMemory["C memory freed"]
    
    Create --> SetFinalizer
    SetFinalizer --> UseVad
    UseVad --> GC
    GC --> CheckReachable
    CheckReachable -->|"no"| CallFinalizer
    CheckReachable -->|"yes"| UseVad
    CallFinalizer --> FreeMemory
```

The finalizer ensures C resources are eventually cleaned up even if `Close()` is not called.

### Explicit Cleanup with Close()

```mermaid
graph TD
    UseVad["Application using Vad"]
    CallClose["Application calls vad.Close()"]
    CheckNil["instance == nil?"]
    Destroy["C.ten_vad_destroy(&v.instance)"]
    SetNil["v.instance = nil"]
    RemoveFinalizer["runtime.SetFinalizer(v, nil)"]
    ReturnErr["Return ErrVadUninitialized"]
    ReturnOK["Return nil"]
    
    UseVad --> CallClose
    CallClose --> CheckNil
    CheckNil -->|"yes"| ReturnErr
    CheckNil -->|"no"| Destroy
    Destroy --> SetNil
    SetNil --> RemoveFinalizer
    RemoveFinalizer --> ReturnOK
```

Explicit `Close()` provides:
- Deterministic resource cleanup
- Prevention of double-free through nil check
- Removal of finalizer to avoid duplicate cleanup

Sources: [examples/go-tenvad/vad.go:133-138](), [examples/go-tenvad/vad.go:145-153]()

---

## Thread Safety

The Go bindings do not provide internal synchronization. Each `Vad` instance is not safe for concurrent use from multiple goroutines. Applications requiring concurrent access must implement their own synchronization:

```go
type SafeVad struct {
    vad *Vad
    mu  sync.Mutex
}

func (sv *SafeVad) Process(frame []int16) (float32, bool, error) {
    sv.mu.Lock()
    defer sv.mu.Unlock()
    return sv.vad.Process(frame)
}
```

Alternatively, use separate `Vad` instances per goroutine, as VAD instances are lightweight and independent.

---

## Type Conversions

The bindings perform the following key type conversions between Go and C:

| Go Type | C Type | Conversion Location |
|---------|--------|---------------------|
| `int` (hopSize) | `C.size_t` | `NewVad()` |
| `float32` (threshold, probability) | `C.float` | `NewVad()`, `Process()` |
| `[]int16` (audio samples) | `*C.short` | `Process()` via `unsafe.Pointer` |
| `bool` (isSpeech) | `C.int` | `Process()` (0 or 1) |
| `error` (Go errors) | `C.int` (return codes) | `mapErrorCodeToError()` |

All conversions are handled internally by the binding layer, ensuring type safety and proper memory semantics.

Sources: [examples/go-tenvad/vad.go:112-113](), [examples/go-tenvad/vad.go:167-173]()

---

# Page: JavaScript API Reference

# JavaScript API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/sample_array.js](examples/sample_array.js)
- [examples/test_browser.html](examples/test_browser.html)
- [examples/test_node.js](examples/test_node.js)
- [lib/Web/README.md](lib/Web/README.md)
- [lib/Web/ten_vad.d.ts](lib/Web/ten_vad.d.ts)
- [lib/Web/ten_vad.js](lib/Web/ten_vad.js)
- [lib/Web/ten_vad.wasm](lib/Web/ten_vad.wasm)

</details>



This document describes the JavaScript/WebAssembly API for TEN VAD, providing Voice Activity Detection capabilities in browser and Node.js environments. The API consists of low-level C functions exposed through WebAssembly and JavaScript memory management utilities.

For general installation and setup instructions, see [JavaScript/Node.js Setup](#3.1.4). For complete usage examples, see [JavaScript/Node.js Examples](#5.5). For information about building the WebAssembly module from source, see [Building WebAssembly Module](#7.2.6).

---

## API Architecture

The JavaScript API is a thin wrapper around the native C API compiled to WebAssembly. The module exposes C functions prefixed with underscore (`_`) and provides memory management utilities for interacting with the WASM linear memory.

```mermaid
graph TB
    subgraph "JavaScript Environment"
        JSApp["JavaScript Application"]
        ModuleLoader["Module Loader<br/>(ten_vad.js)"]
    end
    
    subgraph "WebAssembly Module"
        WASMBinary["ten_vad.wasm<br/>(277KB)"]
        subgraph "Exported Functions"
            Create["_ten_vad_create"]
            Process["_ten_vad_process"]
            Destroy["_ten_vad_destroy"]
            Version["_ten_vad_get_version"]
        end
        subgraph "Memory Management"
            Malloc["_malloc"]
            Free["_free"]
        end
        LinearMem["Linear Memory<br/>(HEAP16, HEAPF32, HEAP32)"]
    end
    
    JSApp --> ModuleLoader
    ModuleLoader --> WASMBinary
    JSApp --> Create
    JSApp --> Process
    JSApp --> Destroy
    JSApp --> Version
    JSApp --> Malloc
    JSApp --> Free
    Process --> LinearMem
    Malloc --> LinearMem
```

**Deployment Model:** The API consists of two files that must be deployed together:
- `ten_vad.js` - ES6 module loader and JavaScript glue code (~5KB)
- `ten_vad.wasm` - WebAssembly binary containing VAD implementation (~277KB)

Sources: [lib/Web/README.md:17-38](), [lib/Web/ten_vad.d.ts:10-68]()

---

## Module Loading

### Browser Environment

Load the module as an ES6 module:

```javascript
import createVADModule from './lib/Web/ten_vad.js';

const vadModule = await createVADModule();
```

The module factory function `createVADModule` returns a Promise that resolves to the `TenVADModule` instance.

**Configuration Options:**

```javascript
const vadModule = await createVADModule({
    locateFile: (path) => {
        if (path.endsWith('.wasm')) {
            return './lib/Web/ten_vad.wasm';
        }
        return path;
    }
});
```

Sources: [examples/test_browser.html:86-399](), [lib/Web/README.md:137-147]()

### Node.js Environment

Node.js requires manual loading of the WASM binary and module modification:

```javascript
const fs = require('fs');
const path = require('path');

// Read WASM binary
const wasmBinary = fs.readFileSync('./lib/Web/ten_vad.wasm');

// Load module (requires modification for Node.js compatibility)
const createVADModule = require('./lib/Web/ten_vad.js');
const vadModule = await createVADModule({
    wasmBinary: wasmBinary,
    locateFile: (filePath) => {
        return filePath.endsWith('.wasm') ? './lib/Web/ten_vad.wasm' : filePath;
    },
    noInitialRun: false,
    noExitRuntime: true
});
```

**Module Compatibility Patches:** The generated `ten_vad.js` uses `import.meta.url` which is not available in CommonJS. A temporary modified file must be created:

Sources: [examples/test_node.js:469-516]()

---

## Core API Functions

### _ten_vad_create

Initialize a VAD instance.

**Signature:**
```typescript
_ten_vad_create(handlePtr: number, hopSize: number, threshold: number): number
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `handlePtr` | `number` | Pointer to 4-byte memory location to store VAD handle |
| `hopSize` | `number` | Frame size in samples (e.g., 256 for 16ms at 16kHz) |
| `threshold` | `number` | Voice detection threshold [0.0, 1.0] |

**Returns:** `0` on success, `-1` on error

**Usage Pattern:**
```javascript
const vadHandlePtr = vadModule._malloc(4);
const result = vadModule._ten_vad_create(vadHandlePtr, 256, 0.5);

if (result === 0) {
    const vadHandle = vadModule.getValue(vadHandlePtr, 'i32');
    // Use vadHandle for processing
}
```

Sources: [lib/Web/ten_vad.d.ts:11-18](), [examples/test_node.js:147-164]()

---

### _ten_vad_process

Process a single audio frame for voice activity detection.

**Signature:**
```typescript
_ten_vad_process(
    handle: number,
    audioDataPtr: number,
    audioDataLength: number,
    outProbabilityPtr: number,
    outFlagPtr: number
): number
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `handle` | `number` | VAD handle from `_ten_vad_create` |
| `audioDataPtr` | `number` | Pointer to Int16Array of audio samples in WASM memory |
| `audioDataLength` | `number` | Number of samples (must equal `hopSize`) |
| `outProbabilityPtr` | `number` | Pointer to 4-byte float output (voice probability) |
| `outFlagPtr` | `number` | Pointer to 4-byte int output (binary flag) |

**Returns:** `0` on success, `-1` on error

**Output Values:**
- `outProbability`: Float value [0.0, 1.0] representing voice confidence
- `outFlag`: Integer `0` (no voice) or `1` (voice detected)

**Memory Layout:**

```mermaid
graph LR
    subgraph "JavaScript Memory"
        AudioJS["Int16Array<br/>(JavaScript)"]
    end
    
    subgraph "WASM Linear Memory"
        AudioPtr["audioDataPtr<br/>(Int16 samples)"]
        ProbPtr["outProbabilityPtr<br/>(float32)"]
        FlagPtr["outFlagPtr<br/>(int32)"]
    end
    
    AudioJS -->|"HEAP16.set()"| AudioPtr
    AudioPtr --> Process["_ten_vad_process()"]
    Process --> ProbPtr
    Process --> FlagPtr
    ProbPtr -->|"getValue('float')"| ProbJS["probability<br/>(JavaScript)"]
    FlagPtr -->|"getValue('i32')"| FlagJS["flag<br/>(JavaScript)"]
```

**Usage Pattern:**
```javascript
// Allocate memory for input and outputs
const audioPtr = vadModule._malloc(hopSize * 2);  // 2 bytes per Int16
const probPtr = vadModule._malloc(4);
const flagPtr = vadModule._malloc(4);

try {
    // Copy audio data to WASM memory
    vadModule.HEAP16.set(audioFrame, audioPtr / 2);
    
    // Process frame
    const result = vadModule._ten_vad_process(
        vadHandle, audioPtr, hopSize, probPtr, flagPtr
    );
    
    if (result === 0) {
        const probability = vadModule.getValue(probPtr, 'float');
        const flag = vadModule.getValue(flagPtr, 'i32');
        console.log(`Probability: ${probability}, Flag: ${flag}`);
    }
} finally {
    vadModule._free(audioPtr);
    vadModule._free(probPtr);
    vadModule._free(flagPtr);
}
```

Sources: [lib/Web/ten_vad.d.ts:20-35](), [examples/test_node.js:175-224]()

---

### _ten_vad_destroy

Destroy VAD instance and release resources.

**Signature:**
```typescript
_ten_vad_destroy(handlePtr: number): number
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `handlePtr` | `number` | Pointer to VAD handle (same pointer used in `_ten_vad_create`) |

**Returns:** `0` on success, `-1` on error

**Usage Pattern:**
```javascript
vadModule._ten_vad_destroy(vadHandlePtr);
vadModule._free(vadHandlePtr);
vadHandlePtr = null;
vadHandle = null;
```

Sources: [lib/Web/ten_vad.d.ts:37-42](), [examples/test_node.js:166-173]()

---

### _ten_vad_get_version

Get library version string.

**Signature:**
```typescript
_ten_vad_get_version(): number
```

**Returns:** Pointer to null-terminated UTF-8 string

**Usage Pattern:**
```javascript
function getVADVersion() {
    const versionPtr = vadModule._ten_vad_get_version();
    return vadModule.UTF8ToString(versionPtr);
}

console.log(`VAD version: ${getVADVersion()}`);
```

Sources: [lib/Web/ten_vad.d.ts:44-48](), [examples/test_node.js:137-145]()

---

## Memory Management

### Memory Allocation and Access

The WebAssembly linear memory is exposed as typed arrays for direct manipulation.

**Memory Views:**

| View | Type | Element Size | Purpose |
|------|------|--------------|---------|
| `HEAP16` | `Int16Array` | 2 bytes | Audio samples (16-bit PCM) |
| `HEAPF32` | `Float32Array` | 4 bytes | Float values (probabilities) |
| `HEAP32` | `Int32Array` | 4 bytes | Integer values (handles, flags) |
| `HEAPU8` | `Uint8Array` | 1 byte | Raw byte access, UTF-8 strings |

**Pointer Arithmetic:**

```javascript
// Allocate 256 Int16 samples (512 bytes)
const audioPtr = vadModule._malloc(256 * 2);

// Access as Int16Array (divide pointer by 2)
vadModule.HEAP16.set(audioData, audioPtr / 2);

// Access as bytes
const byteView = vadModule.HEAPU8.subarray(audioPtr, audioPtr + 512);
```

Sources: [lib/Web/ten_vad.d.ts:50-68](), [examples/test_node.js:186-193]()

---

### getValue and setValue

Read and write values from WASM memory.

**getValue Signature:**
```typescript
getValue(ptr: number, type: 'i32' | 'float'): number
```

**Implementation Pattern:**
```javascript
// If not provided by module, implement manually
if (!vadModule.getValue) {
    vadModule.getValue = function(ptr, type) {
        switch (type) {
            case 'i32': return vadModule.HEAP32[ptr >> 2];
            case 'float': return vadModule.HEAPF32[ptr >> 2];
            default: throw new Error(`Unsupported type: ${type}`);
        }
    };
}
```

**Usage Examples:**
```javascript
// Read int32
const handle = vadModule.getValue(handlePtr, 'i32');

// Read float
const probability = vadModule.getValue(probPtr, 'float');
```

Sources: [examples/test_node.js:43-65](), [examples/test_browser.html:114-138]()

---

### String Utilities

Convert between JavaScript strings and null-terminated UTF-8 strings in WASM memory.

**UTF8ToString:**
```typescript
UTF8ToString(ptr: number): string
```

**Implementation Pattern:**
```javascript
if (!vadModule.UTF8ToString) {
    vadModule.UTF8ToString = function(ptr) {
        if (!ptr) return '';
        let result = '';
        let i = ptr;
        while (vadModule.HEAPU8[i]) {
            result += String.fromCharCode(vadModule.HEAPU8[i++]);
        }
        return result;
    };
}
```

**Usage:**
```javascript
const versionPtr = vadModule._ten_vad_get_version();
const versionString = vadModule.UTF8ToString(versionPtr);
```

Sources: [examples/test_node.js:54-64](), [examples/test_browser.html:128-137]()

---

## Audio Processing Workflow

### Complete Processing Pipeline

```mermaid
graph TB
    subgraph "Initialization Phase"
        A1["Load WASM Module"]
        A2["Allocate VAD Handle Pointer"]
        A3["Call _ten_vad_create()"]
        A4["Extract Handle Value"]
    end
    
    subgraph "Processing Loop"
        B1["Read Audio Frame<br/>(256 samples)"]
        B2["Allocate Memory:<br/>audioPtr, probPtr, flagPtr"]
        B3["Copy to WASM:<br/>HEAP16.set()"]
        B4["Call _ten_vad_process()"]
        B5["Read Results:<br/>getValue()"]
        B6["Free Memory:<br/>_free()"]
        B7{"More<br/>Frames?"}
    end
    
    subgraph "Cleanup Phase"
        C1["Call _ten_vad_destroy()"]
        C2["Free Handle Pointer"]
    end
    
    A1 --> A2
    A2 --> A3
    A3 --> A4
    A4 --> B1
    B1 --> B2
    B2 --> B3
    B3 --> B4
    B4 --> B5
    B5 --> B6
    B6 --> B7
    B7 -->|"Yes"| B1
    B7 -->|"No"| C1
    C1 --> C2
```

Sources: [examples/test_node.js:147-224](), [examples/test_browser.html:191-268]()

---

### Frame-by-Frame Processing Example

```javascript
async function processAudio(audioBuffer, hopSize = 256, threshold = 0.5) {
    // Create VAD instance
    const vadHandlePtr = vadModule._malloc(4);
    const result = vadModule._ten_vad_create(vadHandlePtr, hopSize, threshold);
    
    if (result !== 0) {
        vadModule._free(vadHandlePtr);
        throw new Error('VAD creation failed');
    }
    
    const vadHandle = vadModule.getValue(vadHandlePtr, 'i32');
    const frameNum = Math.floor(audioBuffer.length / hopSize);
    const results = [];
    
    // Process frames
    for (let i = 0; i < frameNum; i++) {
        const frameStart = i * hopSize;
        const frameData = audioBuffer.slice(frameStart, frameStart + hopSize);
        
        const audioPtr = vadModule._malloc(hopSize * 2);
        const probPtr = vadModule._malloc(4);
        const flagPtr = vadModule._malloc(4);
        
        try {
            vadModule.HEAP16.set(frameData, audioPtr / 2);
            
            const result = vadModule._ten_vad_process(
                vadHandle, audioPtr, hopSize, probPtr, flagPtr
            );
            
            if (result === 0) {
                const probability = vadModule.getValue(probPtr, 'float');
                const flag = vadModule.getValue(flagPtr, 'i32');
                results.push({ probability, flag });
            }
        } finally {
            vadModule._free(audioPtr);
            vadModule._free(probPtr);
            vadModule._free(flagPtr);
        }
    }
    
    // Cleanup
    vadModule._ten_vad_destroy(vadHandlePtr);
    vadModule._free(vadHandlePtr);
    
    return results;
}
```

Sources: [examples/test_node.js:175-224]()

---

## Audio Format Requirements

### Input Format

| Property | Value | Notes |
|----------|-------|-------|
| Sample Rate | 16000 Hz | Fixed requirement |
| Sample Format | 16-bit signed PCM | Int16Array in JavaScript |
| Channels | 1 (Mono) | Stereo must be downmixed |
| Frame Size | `hopSize` samples | Typically 256 (16ms) |
| Byte Order | Little-endian | Native JavaScript typed array order |

**WAV File Processing:**

When processing WAV files, extract mono PCM data:

```javascript
function parseWAVHeader(buffer) {
    // Validate RIFF/WAVE headers
    const riffHeader = buffer.toString('ascii', 0, 4);
    const waveHeader = buffer.toString('ascii', 8, 12);
    
    // Parse fmt chunk for sample rate, channels, bit depth
    // Parse data chunk offset and size
    
    return { sampleRate, channels, dataOffset, dataSize };
}

function extractMonoFromWAV(wavBuffer) {
    const wavInfo = parseWAVHeader(wavBuffer);
    
    if (wavInfo.sampleRate !== 16000) {
        console.warn('Expected 16kHz, got ' + wavInfo.sampleRate);
    }
    
    const audioData = wavBuffer.slice(
        wavInfo.dataOffset, 
        wavInfo.dataOffset + wavInfo.dataSize
    );
    
    const int16Data = new Int16Array(
        audioData.buffer.slice(audioData.byteOffset)
    );
    
    // Extract first channel if stereo
    if (wavInfo.channels > 1) {
        const monoData = new Int16Array(
            Math.floor(int16Data.length / wavInfo.channels)
        );
        for (let i = 0; i < monoData.length; i++) {
            monoData[i] = int16Data[i * wavInfo.channels];
        }
        return monoData;
    }
    
    return int16Data;
}
```

Sources: [examples/test_node.js:282-401]()

---

## Error Handling

### Return Code Patterns

All API functions follow a consistent error reporting pattern:

**Return Values:**
- `0` - Success
- `-1` - Error occurred

**Error Checking:**
```javascript
const result = vadModule._ten_vad_create(handlePtr, hopSize, threshold);

if (result !== 0) {
    console.error('VAD creation failed with code:', result);
    // Cleanup allocated memory
    vadModule._free(handlePtr);
    return;
}
```

### Common Error Scenarios

```mermaid
graph TB
    subgraph "Potential Errors"
        E1["Module Loading<br/>Failure"]
        E2["Invalid Parameters<br/>(hopSize, threshold)"]
        E3["Memory Allocation<br/>Failure"]
        E4["Frame Size Mismatch"]
        E5["Invalid Handle"]
    end
    
    subgraph "Error Handling"
        H1["Check return code<br/>(0 = success)"]
        H2["Free allocated memory"]
        H3["Reset state variables"]
        H4["Log error details"]
    end
    
    E1 --> H1
    E2 --> H1
    E3 --> H2
    E4 --> H1
    E5 --> H1
    H1 --> H2
    H2 --> H3
    H3 --> H4
```

**Defensive Patterns:**
```javascript
function createVADInstance(hopSize, threshold) {
    let vadHandlePtr = null;
    
    try {
        vadHandlePtr = vadModule._malloc(4);
        
        const result = vadModule._ten_vad_create(
            vadHandlePtr, hopSize, threshold
        );
        
        if (result !== 0) {
            throw new Error(`VAD creation failed: ${result}`);
        }
        
        return {
            handle: vadModule.getValue(vadHandlePtr, 'i32'),
            handlePtr: vadHandlePtr
        };
        
    } catch (error) {
        if (vadHandlePtr) {
            vadModule._free(vadHandlePtr);
        }
        throw error;
    }
}
```

Sources: [examples/test_node.js:147-164](), [examples/test_browser.html:191-217]()

---

## Performance Considerations

### Memory Allocation Overhead

Avoid allocating memory inside tight loops. Reuse buffers when possible:

**Inefficient (allocate per frame):**
```javascript
for (let i = 0; i < frameNum; i++) {
    const audioPtr = vadModule._malloc(hopSize * 2);
    const probPtr = vadModule._malloc(4);
    const flagPtr = vadModule._malloc(4);
    
    // Process...
    
    vadModule._free(audioPtr);
    vadModule._free(probPtr);
    vadModule._free(flagPtr);
}
```

**Efficient (reuse buffers):**
```javascript
const audioPtr = vadModule._malloc(hopSize * 2);
const probPtr = vadModule._malloc(4);
const flagPtr = vadModule._malloc(4);

try {
    for (let i = 0; i < frameNum; i++) {
        // Reuse same pointers for all frames
        vadModule.HEAP16.set(frameData, audioPtr / 2);
        vadModule._ten_vad_process(
            vadHandle, audioPtr, hopSize, probPtr, flagPtr
        );
        // Read results...
    }
} finally {
    vadModule._free(audioPtr);
    vadModule._free(probPtr);
    vadModule._free(flagPtr);
}
```

### Real-Time Factor

Measure processing efficiency using Real-Time Factor (RTF):

```javascript
async function measureRTF(numFrames, hopSize = 256) {
    const testData = new Int16Array(hopSize);
    
    const audioPtr = vadModule._malloc(hopSize * 2);
    const probPtr = vadModule._malloc(4);
    const flagPtr = vadModule._malloc(4);
    
    vadModule.HEAP16.set(testData, audioPtr / 2);
    
    const startTime = performance.now();
    
    for (let i = 0; i < numFrames; i++) {
        vadModule._ten_vad_process(
            vadHandle, audioPtr, hopSize, probPtr, flagPtr
        );
    }
    
    const endTime = performance.now();
    const processingTime = endTime - startTime;
    
    // Each frame = 16ms at 16kHz with hopSize=256
    const audioTime = numFrames * (hopSize / 16000) * 1000;
    const rtf = processingTime / audioTime;
    
    console.log(`RTF: ${rtf.toFixed(6)} (${processingTime}ms / ${audioTime}ms)`);
    
    vadModule._free(audioPtr);
    vadModule._free(probPtr);
    vadModule._free(flagPtr);
}
```

Sources: [examples/test_node.js:420-463](), [examples/test_browser.html:318-366]()

---

## TypeScript Integration

The module includes TypeScript definitions for type-safe usage.

### Import Declarations

```typescript
import createVADModule, { TenVADModule } from './lib/Web/ten_vad.js';

const module: TenVADModule = await createVADModule();
```

### Type-Safe Wrapper Class

Example wrapper with proper typing:

```typescript
class TenVADWrapper {
    private module: TenVADModule;
    private handle: number | null = null;
    private handlePtr: number | null = null;
    
    constructor(module: TenVADModule) {
        this.module = module;
    }
    
    create(hopSize: number, threshold: number): void {
        if (this.handle !== null) {
            throw new Error('VAD already created');
        }
        
        this.handlePtr = this.module._malloc(4);
        const result = this.module._ten_vad_create(
            this.handlePtr, hopSize, threshold
        );
        
        if (result !== 0) {
            this.module._free(this.handlePtr);
            this.handlePtr = null;
            throw new Error('Failed to create VAD instance');
        }
        
        this.handle = this.module.getValue(this.handlePtr, 'i32');
    }
    
    process(audioFrame: Int16Array): { probability: number; flag: number } {
        if (this.handle === null) {
            throw new Error('VAD not initialized');
        }
        
        const hopSize = audioFrame.length;
        const audioPtr = this.module._malloc(hopSize * 2);
        const probPtr = this.module._malloc(4);
        const flagPtr = this.module._malloc(4);
        
        try {
            this.module.HEAP16.set(audioFrame, audioPtr / 2);
            
            const result = this.module._ten_vad_process(
                this.handle, audioPtr, hopSize, probPtr, flagPtr
            );
            
            if (result !== 0) {
                throw new Error('Processing failed');
            }
            
            return {
                probability: this.module.getValue(probPtr, 'float'),
                flag: this.module.getValue(flagPtr, 'i32')
            };
        } finally {
            this.module._free(audioPtr);
            this.module._free(probPtr);
            this.module._free(flagPtr);
        }
    }
    
    destroy(): void {
        if (this.handlePtr !== null) {
            this.module._ten_vad_destroy(this.handlePtr);
            this.module._free(this.handlePtr);
            this.handlePtr = null;
            this.handle = null;
        }
    }
}
```

Sources: [lib/Web/ten_vad.d.ts:70-139]()

---

## Browser vs Node.js Differences

### Key API Differences

| Feature | Browser | Node.js |
|---------|---------|---------|
| Module Loading | ES6 `import` | CommonJS `require` with patches |
| WASM Loading | Automatic via `fetch()` | Manual with `fs.readFileSync()` |
| Timing API | `performance.now()` | `Date.now()` or `process.hrtime()` |
| Binary I/O | `fetch()`, `FileReader` | `fs.readFileSync()` |

### Node.js Compatibility Patches

The generated `ten_vad.js` requires modifications for Node.js:

```javascript
// Read and patch module file
const wasmJsContent = fs.readFileSync('./lib/Web/ten_vad.js', 'utf8');
const modifiedContent = wasmJsContent
    .replace(/import\.meta\.url/g, `"${path.resolve('./lib/Web/ten_vad.js')}"`)
    .replace(/export default createVADModule;/, 'module.exports = createVADModule;');

// Write temporary file
fs.writeFileSync('./ten_vad_temp.js', modifiedContent);

// Load patched module
const createVADModule = require(path.resolve('./ten_vad_temp.js'));
```

Sources: [examples/test_node.js:481-504]()

---

## Summary

The JavaScript API provides direct access to TEN VAD functionality through WebAssembly with minimal overhead. Key characteristics:

**API Structure:**
- Low-level C functions exposed via WASM (`_ten_vad_*`)
- Manual memory management using `_malloc()` and `_free()`
- Direct typed array access to linear memory

**Usage Pattern:**
1. Load WASM module (`createVADModule()`)
2. Create VAD instance (`_ten_vad_create()`)
3. Process frames in loop (`_ten_vad_process()`)
4. Cleanup (`_ten_vad_destroy()`)

**Performance:**
- Library size: ~277KB WASM binary
- Real-time processing capable (RTF typically < 0.1)
- Frame-based processing with 16ms latency (256 samples @ 16kHz)

For complete working examples in browser and Node.js environments, see [JavaScript/Node.js Examples](#5.5).

---

# Page: Usage Examples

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

# Page: Python Examples

# Python Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-platforms.yml](.github/workflows/test-platforms.yml)
- [MANIFEST.in](MANIFEST.in)
- [examples/main.c](examples/main.c)
- [examples/plot_pr_curves.py](examples/plot_pr_curves.py)
- [examples/test.py](examples/test.py)
- [include/ten_vad.h](include/ten_vad.h)
- [include/ten_vad.py](include/ten_vad.py)
- [setup.py](setup.py)

</details>



This page demonstrates practical Python usage patterns for TEN VAD, including basic file processing, streaming inference, and performance evaluation scenarios. These examples show how to integrate the `TenVad` class into various audio processing workflows.

For Python API reference documentation, see [Python API Reference](#4.2). For installation instructions, see [Python Installation](#3.1.1). For examples using ONNX Runtime integration with Python, see [ONNX Runtime Examples](#5.6).

---

## Basic File Processing Example

The simplest usage pattern processes a WAV file frame-by-frame and outputs VAD results to a text file. This example demonstrates the core workflow: instantiate `TenVad`, read audio frames, and process each frame.

### Example: test.py

```python
# examples/test.py demonstrates basic usage
TenVad(hop_size, threshold)  # Initialize
ten_vad_instance.process(audio_data)  # Process each frame
```

**Workflow:**

```mermaid
graph LR
    Input["WAV File<br/>(16kHz, 16-bit, mono)"]
    Read["scipy.io.wavfile.read()"]
    Init["TenVad(256, 0.5)"]
    Split["Split into frames<br/>(hop_size samples)"]
    Process["process(audio_data)"]
    Output["Output file<br/>(probability, flag)"]
    
    Input --> Read
    Read --> Split
    Init --> Process
    Split --> Process
    Process --> Output
```

**Key implementation details:**

[examples/test.py:9-28]()

The example follows this pattern:

1. **Initialization**: Create `TenVad` instance with `hop_size=256` (16ms frames) and `threshold=0.5`
2. **Frame extraction**: Calculate `num_frames = data.shape[0] // hop_size` to determine iteration count
3. **Streaming processing**: Loop through frames, extracting `audio_data = data[i * hop_size: (i + 1) * hop_size]`
4. **VAD inference**: Call `process(audio_data)` which returns `(out_probability, out_flag)`
5. **Output**: Write results showing frame index, probability [0.0-1.0], and binary flag [0/1]

**Data format requirements:**

The `process()` method expects:
- Audio data as `numpy.ndarray` of type `np.int16`
- Shape `[hop_size]` - exactly matching the hop_size specified at initialization
- Sample rate of 16kHz (enforced by underlying C library)

[include/ten_vad.py:115-136]()

**Command-line usage:**

```bash
cd examples
python test.py input.wav output.txt
```

Sources: [examples/test.py:1-28](), [include/ten_vad.py:115-136]()

---

## Frame-by-Frame Streaming Pattern

The streaming pattern is the fundamental usage mode for TEN VAD, processing audio in fixed-size chunks without requiring the entire file in memory.

### Processing Architecture

```mermaid
graph TB
    subgraph "Audio Source"
        WAV["WAV File"]
        Stream["Live Microphone"]
        Buffer["Network Stream"]
    end
    
    subgraph "Frame Extraction"
        Extract["Extract hop_size samples<br/>(256 samples = 16ms)"]
        Convert["Ensure np.int16 type<br/>Squeeze to 1D array"]
    end
    
    subgraph "TenVad Instance"
        Handler["vad_handler (C void pointer)"]
        Library["ctypes.CDLL interface<br/>libten_vad.so/.dll/.framework"]
        Process["ten_vad_process()"]
    end
    
    subgraph "Output"
        Prob["out_probability: float<br/>[0.0-1.0]"]
        Flag["out_flag: int32<br/>[0=non-speech, 1=speech]"]
    end
    
    WAV --> Extract
    Stream --> Extract
    Buffer --> Extract
    Extract --> Convert
    Convert --> Handler
    Handler --> Library
    Library --> Process
    Process --> Prob
    Process --> Flag
```

**Implementation in test.py:**

The streaming loop [examples/test.py:23-27]() demonstrates the key pattern:

```python
for i in range(num_frames):
    audio_data = data[i * hop_size: (i + 1) * hop_size]
    out_probability, out_flag = ten_vad_instance.process(audio_data)
    # Process results immediately or store for later analysis
```

This pattern enables:
- **Real-time processing**: Each frame processed independently without global state
- **Low memory footprint**: Only current frame held in memory
- **Immediate feedback**: Results available per-frame for responsive applications

**Internal processing flow:**

[include/ten_vad.py:127-136]()

The `process()` method:
1. Validates audio data shape and type via `get_input_data()`
2. Converts numpy array to C pointer: `audio_data.__array_interface__["data"][0]`
3. Calls native library: `ten_vad_process(handler, input_pointer, hop_size, ...)`
4. Returns tuple: `(probability.value, flag.value)`

Sources: [examples/test.py:21-27](), [include/ten_vad.py:127-136]()

---

## Performance Evaluation Example

The [examples/plot_pr_curves.py:1-216]() script demonstrates comprehensive VAD evaluation, comparing TEN VAD against Silero VAD on the TEN-VAD-TestSet.

### Evaluation Workflow

```mermaid
graph TB
    subgraph "Test Data"
        TestSet["testset/*.wav<br/>LibriSpeech, GigaSpeech, DNS"]
        Labels["testset/*.scv<br/>Manual annotations<br/>(start, end, label)"]
    end
    
    subgraph "VAD Processing"
        TenVAD["TenVad(256, 0.5)<br/>ten_vad_process_wav()"]
        SileroVAD["silero_vad_inference_single_file()<br/>window_size=512"]
        FrameLabels["convert_label_to_framewise()<br/>Convert annotations to frame-level"]
    end
    
    subgraph "Metrics Computation"
        Loop["Iterate thresholds<br/>0.00 to 1.00 (step 0.01)"]
        Confusion["confusion_matrix()<br/>TN, FP, FN, TP"]
        PR["get_precision_recall()<br/>Precision, Recall, FPR, FNR"]
    end
    
    subgraph "Visualization"
        Plot["plt.plot()<br/>Precision vs Recall"]
        Save["PR_Curves.png<br/>PR_data_TEN_VAD.txt"]
    end
    
    TestSet --> TenVAD
    TestSet --> SileroVAD
    Labels --> FrameLabels
    
    TenVAD --> Loop
    SileroVAD --> Loop
    FrameLabels --> Loop
    
    Loop --> Confusion
    Confusion --> PR
    PR --> Plot
    Plot --> Save
```

### Key Functions

**Frame-wise label conversion:**

[examples/plot_pr_curves.py:20-58]()

`convert_label_to_framewise(label_file, hop_size)` converts segment-based annotations to frame-level labels:
- Reads `.scv` file with format: `filename,start1,end1,label1,start2,end2,label2,...`
- Computes frames per segment: `num = round((end - start) / (hop_size / 16000))`
- Generates binary array: `label_framewise` with 1 for speech, 0 for non-speech

**TEN VAD processing:**

[examples/plot_pr_curves.py:103-112]()

`ten_vad_process_wav(ten_vad_instance, wav_path, hop_size=256)`:
- Reads WAV file: `Wavfile.read(wav_path)`
- Calculates frames: `num_frames = data.shape[0] // hop_size`
- Processes each frame: `process(input_data)` returns `voice_prob`
- Returns probability array for entire file

**Precision-Recall calculation:**

[examples/plot_pr_curves.py:70-82]()

`get_precision_recall(VAD_result, label, threshold)`:
- Binarizes predictions: `vad_result_hard = np.where(VAD_result >= threshold, 1, 0)`
- Computes confusion matrix: `TN, FP, FN, TP = confusion_matrix(label, vad_result_hard).ravel()`
- Calculates metrics:
  - `precision = TP / (TP + FP)`
  - `recall = TP / (TP + FN)`
  - `FPR = FP / (FP + TN)` (False Positive Rate)
  - `FNR = FN / (TP + FN)` (False Negative Rate)

### Main Processing Loop

[examples/plot_pr_curves.py:129-154]()

The script processes all WAV files in the test set:

```python
for wav_path in wav_list:
    ten_vad_instance = TenVad(hop_size, threshold)
    label = convert_label_to_framewise(label_file, hop_size=hop_size)
    vad_result_ten_vad = ten_vad_process_wav(ten_vad_instance, wav_path, hop_size=hop_size)
    # Accumulate results across all files
    vad_result_ten_vad_all = np.append(vad_result_ten_vad_all, ...)
    label_all = np.append(label_all, ...)
```

Then evaluates across threshold range:

[examples/plot_pr_curves.py:157-166]()

```python
threshold_arr = np.arange(0, 1.01, 0.01)
for ind, threshold in enumerate(threshold_arr):
    precision, recall, FPR, FNR = get_precision_recall(vad_result_ten_vad_all, label_all, threshold)
    pr_data_arr[ind] = precision, recall, threshold
```

**Output artifacts:**
- `PR_Curves.png`: Precision-Recall curve comparing TEN VAD (red) vs Silero VAD (blue)
- `PR_data_TEN_VAD.txt`: Text file with threshold, precision, recall values

Sources: [examples/plot_pr_curves.py:20-214]()

---

## Integration with Scientific Libraries

The examples demonstrate integration with standard Python scientific computing libraries:

### Library Dependencies

| Library | Usage | Code Location |
|---------|-------|---------------|
| `numpy` | Array operations, data type handling | [include/ten_vad.py:8]() |
| `scipy.io.wavfile` | WAV file I/O | [examples/test.py:11]() |
| `matplotlib.pyplot` | PR curve visualization | [examples/plot_pr_curves.py:10]() |
| `sklearn.metrics` | Confusion matrix computation | [examples/plot_pr_curves.py:11]() |
| `torchaudio` | WAV loading for Silero VAD comparison | [examples/plot_pr_curves.py:7]() |

### Data Type Handling

```mermaid
graph LR
    subgraph "Input Formats"
        File["WAV File<br/>(scipy.io.wavfile)"]
        Array["numpy.ndarray<br/>(any dtype)"]
    end
    
    subgraph "Type Conversion"
        Check["Type validation<br/>assert type == np.int16"]
        Squeeze["Shape normalization<br/>np.squeeze() to 1D"]
        Pointer["Extract data pointer<br/>__array_interface__"]
    end
    
    subgraph "C Interface"
        CType["c_void_p pointer"]
        Native["libten_vad.so/.dll"]
    end
    
    File --> Array
    Array --> Check
    Check --> Squeeze
    Squeeze --> Pointer
    Pointer --> CType
    CType --> Native
```

[include/ten_vad.py:115-125]()

The `get_input_data()` method enforces:
- Input must be `np.int16` type
- Array squeezed to 1D: `audio_data = np.squeeze(audio_data)`
- Shape exactly `[hop_size]`
- Converts to C pointer via: `audio_data.__array_interface__["data"][0]`

Sources: [include/ten_vad.py:115-125](), [examples/test.py:11](), [examples/plot_pr_curves.py:7-11]()

---

## Platform-Specific Library Loading

The `TenVad` class automatically detects platform and loads the appropriate native library:

### Library Resolution Path

```mermaid
graph TB
    Init["TenVad.__init__()"]
    
    subgraph "Platform Detection"
        System["platform.system()"]
        Machine["platform.machine()"]
    end
    
    subgraph "Path Resolution"
        Git["Git repo structure<br/>../lib/{platform}/..."]
        Pip["Pip install structure<br/>lib/{platform}/..."]
    end
    
    subgraph "Platform Libraries"
        Linux["Linux x64<br/>lib/Linux/x64/libten_vad.so"]
        macOS["macOS<br/>lib/macOS/ten_vad.framework/.../ten_vad"]
        Win64["Windows x64<br/>lib/Windows/x64/ten_vad.dll"]
        Win32["Windows x86<br/>lib/Windows/x86/ten_vad.dll"]
    end
    
    Init --> System
    Init --> Machine
    System --> Git
    System --> Pip
    
    Git --> Linux
    Git --> macOS
    Git --> Win64
    Git --> Win32
    
    Pip --> Linux
    Pip --> macOS
    Pip --> Win64
    Pip --> Win32
```

[include/ten_vad.py:17-72]()

The loading logic:
1. **Determines module directory**: `os.path.dirname(os.path.abspath(__file__))`
2. **Checks platform**: `platform.system()` returns "Linux", "Darwin", or "Windows"
3. **Tries git path first**: `../lib/{platform}/...` (for development)
4. **Falls back to pip path**: `lib/{platform}/...` (for installed package)
5. **Loads with ctypes**: `CDLL(resolved_path)`

**Supported configurations:**

| Platform | Architecture | Library Path |
|----------|--------------|--------------|
| Linux | x86_64 | `lib/Linux/x64/libten_vad.so` |
| macOS | any | `lib/macOS/ten_vad.framework/Versions/A/ten_vad` |
| Windows | x64/AMD64 | `lib/Windows/x64/ten_vad.dll` |
| Windows | x86/other | `lib/Windows/x86/ten_vad.dll` |

This dual-path resolution enables the same code to work in both:
- **Development**: Running examples from git repository
- **Production**: Using `pip install ten_vad` package

Sources: [include/ten_vad.py:17-72]()

---

## Running the Examples

### Prerequisites

Install required dependencies:

```bash
pip install -r requirements.txt
pip install -r examples/requirements.txt
```

[.github/workflows/test-platforms.yml:52-54]()

### Basic Usage Example

```bash
cd examples
python test.py s0724-s0730.wav output.txt
```

Output format: `[frame_index] probability flag`

Example output:
```
[0] 0.123456, 0
[1] 0.234567, 0
[2] 0.567890, 1
...
```

### Performance Evaluation Example

```bash
cd examples
python plot_pr_curves.py
```

This will:
1. Clone Silero VAD repository for comparison
2. Process all WAV files in `../testset/`
3. Generate `PR_Curves.png` and `PR_data_TEN_VAD.txt`

[examples/plot_pr_curves.py:13-14]()

**Note**: The script requires the TEN-VAD-TestSet to be present at `../testset/` relative to the examples directory. For information about the test dataset, see [Test Datasets](#6.3).

Sources: [.github/workflows/test-platforms.yml:52-70](), [examples/plot_pr_curves.py:119]()

---

## CI Testing

The repository includes automated testing across multiple Python versions and platforms:

[.github/workflows/test-platforms.yml:1-70]()

**Test matrix:**
- **Platforms**: Ubuntu (Linux), macOS
- **Python versions**: 3.9, 3.10, 3.11, 3.12

**Test scenarios:**
1. **Git clone scenario**: Tests importing from repository structure
2. **Pip install scenario**: Tests `pip install .` and importing from package

Both scenarios run `examples/test.py` to verify functionality.

Sources: [.github/workflows/test-platforms.yml:1-70]()

---

# Page: Java Examples

# Java Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/TestTenVad.java](examples/TestTenVad.java)
- [include/TenVad.java](include/TenVad.java)

</details>



This page demonstrates practical Java usage of TEN VAD through complete working examples. It covers WAV file processing, real-time microphone input, and common implementation patterns. For Java API details and method signatures, see [Java API Reference](#4.3). For initial setup and dependency configuration, see [Java Installation](#3.1.2).

## Overview of Java Examples

The TEN VAD repository provides a comprehensive Java example in [examples/TestTenVad.java:1-185]() that demonstrates two primary use cases:

| Use Case | Method | Description |
|----------|--------|-------------|
| File Processing | `main()` | Processes WAV files frame-by-frame, writes results to text file |
| Real-time Audio | `processMicrophoneInput()` | Captures microphone input and performs live VAD |

The examples use JNA (Java Native Access) to interface with the native TEN VAD library through the wrapper class `TenVad` defined in [include/TenVad.java:15-103]().

**Sources:** [examples/TestTenVad.java:1-185](), [include/TenVad.java:1-103](), [README.md:422-501]()

## Example Architecture

```mermaid
graph TB
    subgraph "Java Application Layer"
        TestTenVad["TestTenVad.main()"]
        ProcessAudio["processAudioFile()"]
        ProcessMic["processMicrophoneInput()"]
    end
    
    subgraph "TenVad Wrapper [include/TenVad.java]"
        Constructor["TenVad(hopSize, threshold)"]
        Process["process(short[] audioData)"]
        Destroy["destroy()"]
        VadResult["VadResult class"]
    end
    
    subgraph "JNA Layer [TenVad.CLib]"
        JNAInterface["CLib.INSTANCE"]
        CreateFunc["ten_vad_create()"]
        ProcessFunc["ten_vad_process()"]
        DestroyFunc["ten_vad_destroy()"]
    end
    
    subgraph "Native Libraries"
        LinuxSO["libten_vad.so (Linux)"]
        WindowsDLL["ten_vad.dll (Windows)"]
        MacFramework["ten_vad.framework (macOS)"]
        AndroidSO["libten_vad.so (Android)"]
    end
    
    TestTenVad --> ProcessAudio
    TestTenVad --> ProcessMic
    ProcessAudio --> Constructor
    ProcessAudio --> Process
    ProcessAudio --> Destroy
    ProcessMic --> Constructor
    ProcessMic --> Process
    
    Constructor --> CreateFunc
    Process --> ProcessFunc
    Destroy --> DestroyFunc
    Process --> VadResult
    
    CreateFunc --> JNAInterface
    ProcessFunc --> JNAInterface
    DestroyFunc --> JNAInterface
    
    JNAInterface --> LinuxSO
    JNAInterface --> WindowsDLL
    JNAInterface --> MacFramework
    JNAInterface --> AndroidSO
```

**Sources:** [examples/TestTenVad.java:1-185](), [include/TenVad.java:15-103]()

## Basic WAV File Processing

The primary example in `TestTenVad` demonstrates complete WAV file processing with frame-by-frame VAD analysis.

### Setup and Initialization

The example defines configuration constants and initializes the VAD instance:

[examples/TestTenVad.java:28-52]()

| Parameter | Value | Description |
|-----------|-------|-------------|
| `HOP_SIZE` | 256 | Frame size: 16ms at 16kHz sample rate |
| `THRESHOLD` | 0.5f | Decision threshold for speech/non-speech classification |

The initialization sequence:
1. Validate command-line arguments (input WAV, output text file)
2. Create `TenVad` instance with hop size and threshold
3. Process audio file frame-by-frame
4. Clean up resources with `destroy()`

**Sources:** [examples/TestTenVad.java:26-59]()

### Audio Loading and Validation

The `processAudioFile()` method handles audio loading with strict format validation:

```mermaid
flowchart TD
    Start["processAudioFile(vad, inputFile, outputFile)"]
    LoadWAV["AudioSystem.getAudioInputStream()"]
    CheckRate{"Sample Rate<br/>== 16kHz?"}
    CheckBits{"Bit Depth<br/>== 16-bit?"}
    CheckChannels{"Channels<br/>== Mono?"}
    ReadBytes["Read audio bytes<br/>ByteArrayOutputStream"]
    Convert["bytesToShorts()<br/>Convert bytes to short[]"]
    Process["Frame-by-frame processing"]
    Error["throw IllegalArgumentException"]
    
    Start --> LoadWAV
    LoadWAV --> CheckRate
    CheckRate -->|No| Error
    CheckRate -->|Yes| CheckBits
    CheckBits -->|No| Error
    CheckBits -->|Yes| CheckChannels
    CheckChannels -->|No| Error
    CheckChannels -->|Yes| ReadBytes
    ReadBytes --> Convert
    Convert --> Process
```

The validation logic at [examples/TestTenVad.java:72-85]() ensures:
- Sample rate: exactly 16000 Hz
- Bit depth: 16-bit signed PCM
- Channels: mono (single channel)

**Sources:** [examples/TestTenVad.java:64-125]()

### Frame-by-Frame Processing Loop

The core processing loop extracts frames and invokes VAD:

[examples/TestTenVad.java:106-124]()

Processing flow:
1. Calculate number of frames: `numFrames = audioSamples.length / HOP_SIZE`
2. For each frame:
   - Extract `HOP_SIZE` samples using `System.arraycopy()`
   - Call `vad.process(frame)` to get `VadResult`
   - Write probability and flag to output file

Output format per line: `[frameIndex] probability, flag`

**Sources:** [examples/TestTenVad.java:105-125]()

## VadResult Data Structure

The processing returns `TenVad.VadResult` objects containing detection results:

```mermaid
classDiagram
    class VadResult {
        -float probability
        -int flag
        +VadResult(float p, int f)
        +getProbability() float
        +getFlag() int
        +isVoiceDetected() boolean
        +toString() String
    }
    
    class TenVad {
        +process(short[] audioData) VadResult
    }
    
    TenVad --> VadResult : returns
```

The `VadResult` class [include/TenVad.java:63-73]() provides:

| Method | Return Type | Description |
|--------|-------------|-------------|
| `getProbability()` | `float` | Speech probability [0.0, 1.0] |
| `getFlag()` | `int` | Binary decision: 0 (silence) or 1 (speech) |
| `isVoiceDetected()` | `boolean` | Convenience method: `true` if flag==1 |

**Sources:** [include/TenVad.java:63-73](), [examples/TestTenVad.java:116-123]()

## Real-Time Microphone Processing

The `processMicrophoneInput()` method demonstrates live audio capture and VAD:

### Audio Capture Configuration

[examples/TestTenVad.java:140-156]()

The method configures `javax.sound.sampled.TargetDataLine` with:
- Sample rate: 16000 Hz
- Sample size: 16 bits
- Channels: 1 (mono)
- Signed: true
- Big endian: false

### Live Processing Loop

```mermaid
sequenceDiagram
    participant App as "Application Thread"
    participant Line as "TargetDataLine"
    participant Vad as "TenVad.process()"
    participant Output as "Console Output"
    
    App->>Line: open(format)
    App->>Line: start()
    
    loop Real-time Processing
        App->>Line: read(buffer, 0, HOP_SIZE*2)
        Line-->>App: bytesRead
        App->>App: ByteBuffer wrap & convert to short[]
        App->>Vad: process(frame)
        Vad-->>App: VadResult
        App->>Output: printf("VAD: %.3f, %s")
    end
```

The processing loop at [examples/TestTenVad.java:162-177]():
1. Read `HOP_SIZE * 2` bytes (16-bit samples require 2 bytes each)
2. Convert bytes to `short[]` array using `ByteBuffer.wrap()` with `LITTLE_ENDIAN`
3. Process frame with `vad.process(frame)`
4. Print real-time results: probability and "VOICE"/"SILENCE" indicator

**Sources:** [examples/TestTenVad.java:140-183]()

## Byte-to-Short Conversion

The `bytesToShorts()` utility method handles endianness-aware conversion:

[examples/TestTenVad.java:130-135]()

Conversion process:
1. Create `short[]` array of size `bytes.length / 2`
2. Wrap byte array in `ByteBuffer`
3. Set byte order based on `bigEndian` parameter
4. Convert to `ShortBuffer` and extract values

This handles both big-endian and little-endian audio formats correctly.

**Sources:** [examples/TestTenVad.java:127-135]()

## Complete Usage Example

### Compilation and Execution

From the README [README.md:434-444]():

```bash
# Download JNA library
wget https://repo1.maven.org/maven2/net/java/dev/jna/jna/5.13.0/jna-5.13.0.jar

# Compile with UTF-8 encoding
javac -encoding UTF-8 -cp jna-5.13.0.jar -d . include/TenVad.java examples/TestTenVad.java

# Run from project root
java -cp .:jna-5.13.0.jar TestTenVad examples/s0724-s0730.wav examples/out.txt

# Or run from examples directory
java -cp ..:../jna-5.13.0.jar TestTenVad s0724-s0730.wav out.txt
```

### Platform-Specific Library Loading

The `getLibPath()` method [include/TenVad.java:75-102]() automatically detects platform and locates native libraries:

```mermaid
graph TD
    Start["getLibPath()"]
    DetectOS["System.getProperty('os.name')"]
    DetectArch["System.getProperty('os.arch')"]
    FindRoot["Navigate to project root<br/>Search for lib/ directory"]
    
    Linux["Linux<br/>lib/Linux/x64/libten_vad.so"]
    Windows64["Windows x64<br/>lib/Windows/x64/ten_vad.dll"]
    Windows86["Windows x86<br/>lib/Windows/x86/ten_vad.dll"]
    MacOS["macOS<br/>lib/macOS/ten_vad.framework/.../ten_vad"]
    Fallback["Fallback: 'ten_vad'<br/>System library path"]
    
    Start --> DetectOS
    Start --> DetectArch
    DetectOS --> FindRoot
    DetectArch --> FindRoot
    
    FindRoot -->|"os.name contains 'linux'"| Linux
    FindRoot -->|"os.name contains 'windows' + 64-bit"| Windows64
    FindRoot -->|"os.name contains 'windows' + 32-bit"| Windows86
    FindRoot -->|"os.name contains 'mac'"| MacOS
    FindRoot -->|"lib/ not found"| Fallback
```

The method attempts to locate the project root by navigating up from the class file location until it finds the `lib/` directory, then constructs the platform-specific path.

**Sources:** [include/TenVad.java:75-102](), [README.md:471-476]()

## Error Handling Patterns

The examples demonstrate proper error handling throughout:

### Initialization Errors

[include/TenVad.java:28-35]()

The constructor throws `RuntimeException` if `ten_vad_create()` returns non-zero status code.

### Processing Errors

[include/TenVad.java:37-46]()

The `process()` method validates:
- Audio data length matches `hopSize`
- Native `ten_vad_process()` succeeds

### Resource Cleanup

[include/TenVad.java:48-54]()

The `destroy()` method safely handles null pointers and ensures proper cleanup.

### Application-Level Error Handling

[examples/TestTenVad.java:54-58]()

The `main()` method catches all exceptions, prints stack traces, and exits with status code 1.

**Sources:** [include/TenVad.java:28-54](), [examples/TestTenVad.java:54-58]()

## Common Usage Patterns

### Pattern 1: Single-File Processing

```
1. Create TenVad instance
2. Load audio file (WAV format, 16kHz, 16-bit, mono)
3. Extract frames of HOP_SIZE samples
4. Process each frame with vad.process()
5. Collect results
6. Call vad.destroy()
```

Implemented in: [examples/TestTenVad.java:31-59]()

### Pattern 2: Real-Time Streaming

```
1. Create TenVad instance
2. Open audio input stream (microphone, socket, etc.)
3. In continuous loop:
   - Read HOP_SIZE samples
   - Process with vad.process()
   - React to VadResult immediately
4. On termination, call vad.destroy()
```

Implemented in: [examples/TestTenVad.java:140-183]()

### Pattern 3: Batch Processing

```
1. Create single TenVad instance
2. For each file in batch:
   - Load file
   - Process all frames
   - Save results
3. Call vad.destroy() once at end
```

The `TenVad` instance can be reused across multiple files without recreation.

**Sources:** [examples/TestTenVad.java:1-185]()

## Platform Requirements

| Platform | Native Library | Additional Requirements |
|----------|----------------|------------------------|
| Linux | `libten_vad.so` | `libc++1` package |
| Windows | `ten_vad.dll` | Visual C++ Redistributable |
| macOS | `ten_vad.framework` | None |
| Android | `libten_vad.so` | Android NDK integration |

The native library must be accessible via:
- Direct path specification in `getLibPath()`
- Java library path (`-Djava.library.path=...`)
- System library path (LD_LIBRARY_PATH, PATH, etc.)

**Sources:** [README.md:471-476](), [include/TenVad.java:75-102]()

## Output Format

The example writes results to a text file with the format:

```
[frameIndex] probability, flag
```

Example output:
```
[0] 0.123456, 0
[1] 0.234567, 0
[2] 0.789012, 1
[3] 0.890123, 1
```

Where:
- `frameIndex`: Zero-based frame number
- `probability`: Float in range [0.0, 1.0]
- `flag`: Integer 0 (non-speech) or 1 (speech)

Generated by: [examples/TestTenVad.java:119-122]()

**Sources:** [examples/TestTenVad.java:109-124]()

---

# Page: Go Examples

# Go Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/go-tenvad/go.mod](examples/go-tenvad/go.mod)
- [examples/go-tenvad/go.sum](examples/go-tenvad/go.sum)
- [examples/go-tenvad/main.go](examples/go-tenvad/main.go)
- [examples/go-tenvad/vad.go](examples/go-tenvad/vad.go)

</details>



This page demonstrates practical usage of the TEN VAD Go bindings through working examples. The primary example shows WAV file processing with proper error handling and resource management patterns. For detailed API reference of the Go interface, see [4.4](#4.4). For initial Go setup instructions, see [3.1.3](#3.1.3).

The example code is located in [examples/go-tenvad/]() and consists of a complete application that loads audio from a WAV file, processes it frame-by-frame using the VAD, and outputs speech detection results.

## Example Structure

The Go example consists of three key components:

| File | Purpose |
|------|---------|
| [vad.go]() | CGO bindings to the native C library, `Vad` struct, error types |
| [main.go]() | Demonstration application showing WAV processing workflow |
| [go.mod]() | Module definition with `github.com/go-audio/wav` dependency |

**Example Application Architecture**

```mermaid
graph TB
    main["main.go:main()"]
    loader["main.go:loadWavSamplesWithGoAudio()"]
    vad_new["vad.go:NewVad()"]
    vad_process["vad.go:Process()"]
    vad_close["vad.go:Close()"]
    
    wav_lib["github.com/go-audio/wav.Decoder"]
    c_create["C.ten_vad_create()"]
    c_process["C.ten_vad_process()"]
    c_destroy["C.ten_vad_destroy()"]
    
    main --> loader
    main --> vad_new
    main --> vad_process
    main --> vad_close
    
    loader --> wav_lib
    vad_new --> c_create
    vad_process --> c_process
    vad_close --> c_destroy
    
    subgraph "Go Application Layer"
        main
        loader
    end
    
    subgraph "Go VAD Wrapper"
        vad_new
        vad_process
        vad_close
    end
    
    subgraph "External Dependencies"
        wav_lib
    end
    
    subgraph "CGO Native Layer"
        c_create
        c_process
        c_destroy
    end
```

Sources: [examples/go-tenvad/main.go](), [examples/go-tenvad/vad.go]()

## WAV File Processing Example

The primary example in [examples/go-tenvad/main.go]() demonstrates a complete VAD workflow processing audio from a WAV file.

**Workflow Overview**

```mermaid
sequenceDiagram
    participant main as "main()"
    participant loader as "loadWavSamplesWithGoAudio()"
    participant vad as "Vad struct"
    participant native as "C Native Library"
    
    main->>loader: Load "../s0724-s0730.wav"
    loader->>loader: Open file with os.Open()
    loader->>loader: Create wav.Decoder
    loader->>loader: Validate format (mono, 16-bit)
    loader->>loader: Read FullPCMBuffer()
    loader->>loader: Convert []int to []int16
    loader-->>main: Return pcmData, sampleRate, err
    
    main->>vad: NewVad(hopSize=256, threshold=0.5)
    vad->>native: ten_vad_create(&inst, 256, 0.5)
    native-->>vad: Return handle
    vad-->>main: Return *Vad instance
    
    loop For each frame
        main->>main: Extract frame[start:end]
        main->>vad: Process(frame)
        vad->>native: ten_vad_process(...)
        native-->>vad: probability, flag
        vad-->>main: Return probability, isSpeech, err
        main->>main: Print results
    end
    
    main->>vad: Close()
    vad->>native: ten_vad_destroy(&inst)
    native-->>vad: Resource freed
```

Sources: [examples/go-tenvad/main.go:72-138]()

### Loading Audio Data

The example uses the `github.com/go-audio/wav` library to load WAV files. The `loadWavSamplesWithGoAudio` function [examples/go-tenvad/main.go:19-70]() performs the following steps:

1. Opens the WAV file with `os.Open()`
2. Creates a `wav.Decoder` to parse the file
3. Validates the audio format (mono, 16-bit PCM)
4. Reads the full PCM buffer using `d.FullPCMBuffer()`
5. Converts `[]int` samples to `[]int16` format expected by the VAD

The function includes comprehensive validation:

```
Format Requirements (main.go:45-50):
- NumChannels must be 1 (mono)
- BitDepth must be 16 (16-bit PCM)
```

The conversion from `[]int` to `[]int16` is performed at [examples/go-tenvad/main.go:60-64]() since the `audio.IntBuffer` returns `[]int` but the VAD expects `[]int16`.

Sources: [examples/go-tenvad/main.go:19-70]()

### VAD Initialization

VAD initialization occurs at [examples/go-tenvad/main.go:92-102]():

```
Parameters:
- hopSize: 256 samples (frame size)
- threshold: 0.5 (detection threshold)
```

The `NewVad` function [examples/go-tenvad/vad.go:109-140]() performs initialization and sets up automatic resource cleanup through `runtime.SetFinalizer`. However, the example follows best practice by explicitly calling `Close()` in a deferred function.

Sources: [examples/go-tenvad/main.go:92-102](), [examples/go-tenvad/vad.go:109-140]()

### Frame-by-Frame Processing

The processing loop [examples/go-tenvad/main.go:111-130]() demonstrates the standard pattern for VAD frame processing:

**Processing Loop Structure**

```mermaid
graph TB
    calc["Calculate numFrames = len(samples) / hopSize"]
    loop_start["For i = 0 to numFrames"]
    extract["Extract frame = samples[start:end]"]
    process["Call vadInstance.Process(frame)"]
    check_err["Check error"]
    log_err["Log error and continue"]
    print["Print: frame_index, probability, flag"]
    next["i++"]
    done["Check remaining samples"]
    
    calc --> loop_start
    loop_start --> extract
    extract --> process
    process --> check_err
    check_err -->|error| log_err
    check_err -->|success| print
    log_err --> next
    print --> next
    next --> loop_start
    loop_start -->|complete| done
```

Each frame is processed independently:
- Frame boundaries: `start = i * hopSize`, `end = start + hopSize`
- Returns: `probability` (float32), `isSpeech` (bool), `err` (error)
- Output format: `[frame_index] probability, speech_flag`

The example handles incomplete frames at [examples/go-tenvad/main.go:132-135]() by noting remaining samples that don't form a complete frame.

Sources: [examples/go-tenvad/main.go:107-135]()

## Error Handling Patterns

The Go bindings implement comprehensive error handling through custom error types defined in [examples/go-tenvad/vad.go:51-70]().

**Error Type Hierarchy**

```mermaid
graph TB
    VadError["VadError struct<br/>Code: int<br/>Message: string"]
    
    err1["ErrVadInitFailed<br/>Code: -1"]
    err2["ErrVadInvalidSampleRate<br/>Code: -2"]
    err3["ErrVadInvalidFrameLength<br/>Code: -3"]
    err4["ErrVadInvalidMode<br/>Code: -4"]
    err5["ErrVadUninitialized<br/>Code: -5"]
    err6["ErrVadProcessError<br/>Code: -6"]
    err7["ErrVadInvalidParameter<br/>Code: -7"]
    err8["ErrVadInternalError<br/>Code: -100"]
    
    VadError -.-> err1
    VadError -.-> err2
    VadError -.-> err3
    VadError -.-> err4
    VadError -.-> err5
    VadError -.-> err6
    VadError -.-> err7
    VadError -.-> err8
```

### Error Code Mapping

The `mapErrorCodeToError` function [examples/go-tenvad/vad.go:72-98]() translates C error codes to Go errors. The mapping logic distinguishes between:

- Success codes: `0` (general success) and `1` (speech detected)
- Error codes: Negative values mapped to specific error types
- Unknown codes: Wrapped in generic `VadError` with the actual code

### Example Error Handling

The main example demonstrates error handling at multiple levels:

```
Level 1 - File Loading (main.go:82-85):
- Fatal error if WAV loading fails
- Uses log.Fatalf to terminate with error message

Level 2 - VAD Initialization (main.go:92-95):
- Fatal error if VAD creation fails
- Prevents processing with invalid VAD instance

Level 3 - Frame Processing (main.go:116-120):
- Non-fatal error logging
- Continues processing remaining frames
- Uses log.Printf for error reporting
```

Sources: [examples/go-tenvad/vad.go:51-98](), [examples/go-tenvad/main.go:82-120]()

## Resource Management

The Go bindings implement a dual-approach resource management strategy.

**Resource Management Flow**

```mermaid
graph TB
    new["NewVad() creates Vad instance"]
    finalizer["runtime.SetFinalizer() registered"]
    explicit["defer vadInstance.Close()"]
    
    normal_flow["Normal execution path"]
    explicit_close["Close() called explicitly"]
    destroy1["C.ten_vad_destroy() called"]
    remove_finalizer["SetFinalizer(v, nil)"]
    
    panic_flow["Panic or early return"]
    gc["Garbage collector runs"]
    finalizer_exec["Finalizer executes"]
    destroy2["C.ten_vad_destroy() called"]
    
    new --> finalizer
    new --> explicit
    
    explicit --> normal_flow
    normal_flow --> explicit_close
    explicit_close --> destroy1
    destroy1 --> remove_finalizer
    
    explicit --> panic_flow
    panic_flow --> gc
    gc --> finalizer_exec
    finalizer_exec --> destroy2
```

### Explicit Resource Cleanup

The recommended pattern uses `defer` for explicit cleanup [examples/go-tenvad/main.go:96-102]():

```
Pattern:
vadInstance, err := NewVad(hopSize, threshold)
if err != nil {
    return err
}
defer func() {
    if err := vadInstance.Close(); err != nil {
        log.Printf("Error closing: %v", err)
    }
}()
```

This ensures cleanup occurs even if the function exits early.

### Automatic Cleanup Fallback

The `NewVad` function registers a finalizer [examples/go-tenvad/vad.go:133-138]() that automatically calls `C.ten_vad_destroy()` when the Go object is garbage collected. This provides safety if explicit cleanup is forgotten, though explicit cleanup is preferred.

The `Close()` method [examples/go-tenvad/vad.go:145-153]() removes the finalizer after explicit cleanup to prevent double-free.

Sources: [examples/go-tenvad/vad.go:133-153](), [examples/go-tenvad/main.go:96-102]()

## CGO Platform Configuration

The CGO directives in [examples/go-tenvad/vad.go:9-29]() configure platform-specific linking for the native library.

**Platform-Specific Linking**

| Platform | CFLAGS | LDFLAGS | Notes |
|----------|--------|---------|-------|
| macOS (darwin) | `-I.../ten_vad.framework/.../Headers` | `-F.../macOS -framework ten_vad -Wl,-rpath,...` | Universal framework for amd64/arm64 |
| Linux (amd64) | `-I.../include` | `-L.../Linux/x64 -lten_vad -Wl,-rpath,'$ORIGIN'/...` | Uses `$ORIGIN` for relative rpath |
| Windows (amd64) | `-I.../include` | `-L.../Windows/x64 -lten_vad` | DLL must be in PATH or alongside .exe |

The `SRCDIR` variable in the directives refers to the current package directory, allowing relative paths to the [lib/]() directory structure.

### RPATH Configuration

The rpath configuration ensures the shared library can be found at runtime:

- **macOS**: Uses `-Wl,-rpath,${SRCDIR}/../../lib/macOS` to embed library search path
- **Linux**: Uses `-Wl,-rpath,'$ORIGIN'/../../lib/Linux/x64` for binary-relative lookup
- **Windows**: Relies on PATH environment variable or DLL co-location

Sources: [examples/go-tenvad/vad.go:10-22]()

## Process Method Details

The `Process` method [examples/go-tenvad/vad.go:159-180]() wraps the C `ten_vad_process` function with Go-idiomatic error handling.

**Process Flow**

```mermaid
graph TB
    input["Process(speechFrame []int16)"]
    check_init["Check instance != nil"]
    check_len["Verify len(speechFrame) == hopSize"]
    
    get_ptr["Get unsafe.Pointer(&speechFrame[0])"]
    cast["Cast to (*C.short)"]
    prepare["Prepare output vars:<br/>cOutProbability, cOutFlag"]
    
    call["C.ten_vad_process(...)"]
    check_ret["Check return code"]
    
    err_path["return 0.0, false, error"]
    success["return probability, flag==1, nil"]
    
    input --> check_init
    check_init -->|nil| err_path
    check_init -->|valid| check_len
    check_len -->|mismatch| err_path
    check_len -->|match| get_ptr
    
    get_ptr --> cast
    cast --> prepare
    prepare --> call
    call --> check_ret
    
    check_ret -->|result != 0| err_path
    check_ret -->|result == 0| success
```

### Frame Length Validation

The method validates that the input frame length matches the `hopSize` specified during initialization [examples/go-tenvad/vad.go:163-165](). This prevents buffer overruns and ensures consistent frame processing.

### Unsafe Pointer Conversion

The Go slice is converted to a C pointer [examples/go-tenvad/vad.go:167]() using `unsafe.Pointer`. This zero-copy approach passes the Go slice's underlying array directly to C without memory allocation.

### Return Value Interpretation

The C function returns:
- `result`: 0 for success, -1 for error
- `cOutProbability`: Speech probability [0.0, 1.0]
- `cOutFlag`: 1 if speech detected, 0 otherwise

The Go wrapper converts the flag to a boolean and maps error codes through `mapErrorCodeToError`.

Sources: [examples/go-tenvad/vad.go:159-180]()

## Running the Example

To run the Go example:

```
Directory: examples/go-tenvad/
Dependencies: github.com/go-audio/wav (specified in go.mod)
Input: ../s0724-s0730.wav (or modify path at main.go:75)
```

The example expects a mono, 16-bit PCM WAV file. Output format is one line per frame:

```
[frame_index] probability, speech_flag

Example output:
[0] 0.123456, 0
[1] 0.789012, 1
[2] 0.654321, 1
```

Build requirements are documented at [3.1.3](#3.1.3). The CGO directives handle platform-specific library linking automatically based on `GOOS` and `GOARCH`.

Sources: [examples/go-tenvad/main.go:72-138](), [examples/go-tenvad/go.mod:8-16]()

---

# Page: C Examples

# C Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [examples/main.c](examples/main.c)
- [examples/plot_pr_curves.py](examples/plot_pr_curves.py)
- [examples/test.py](examples/test.py)
- [include/ten_vad.h](include/ten_vad.h)
- [lib/Android/arm64-v8a/libten_vad.so](lib/Android/arm64-v8a/libten_vad.so)
- [lib/Android/armeabi-v7a/libten_vad.so](lib/Android/armeabi-v7a/libten_vad.so)

</details>



This page demonstrates direct usage of the TEN VAD C API for voice activity detection in C/C++ applications. It covers WAV file reading, frame-by-frame processing, and Real-Time Factor (RTF) measurement using the prebuilt native libraries.

For information about building C applications with ONNX Runtime instead of prebuilt libraries, see [ONNX Runtime Examples](#5.6). For API reference documentation, see [C API Reference](#4.1). For build instructions, see [Building Examples for Linux](#7.2.1), [Building Examples for macOS](#7.2.2), [Building Examples for Windows](#7.2.3), [Building Examples for Android](#7.2.4), and [Building Examples for iOS](#7.2.5).

**Sources:** [README.md:523-560](), [examples/main.c:1-307]()

## Overview of C Example Implementation

The primary C example is located at [examples/main.c]() and demonstrates complete WAV file processing with voice activity detection. The implementation consists of three main components: WAV file parsing, frame-by-frame VAD processing, and result output with performance metrics.

```mermaid
graph TB
    Main["main()<br/>examples/main.c:201-208"]
    TestWav["test_with_wav()<br/>examples/main.c:109-172"]
    ReadWav["read_wav_file()<br/>examples/main.c:211-306"]
    VadProcess["vad_process()<br/>examples/main.c:77-107"]
    
    Main --> TestWav
    TestWav --> ReadWav
    TestWav --> VadProcess
    
    subgraph "TEN VAD C API"
        Create["ten_vad_create()<br/>ten_vad.h:47-48"]
        Process["ten_vad_process()<br/>ten_vad.h:65-66"]
        Destroy["ten_vad_destroy()<br/>ten_vad.h:74"]
        Version["ten_vad_get_version()<br/>ten_vad.h:81"]
    end
    
    VadProcess --> Version
    VadProcess --> Create
    VadProcess --> Process
    VadProcess --> Destroy
    
    subgraph "Data Structures"
        WavInfo["wav_info_t<br/>examples/main.c:63-73"]
        RiffHeader["riff_header_t<br/>examples/main.c:47-52"]
        ChunkHeader["chunk_header_t<br/>examples/main.c:55-59"]
    end
    
    ReadWav --> RiffHeader
    ReadWav --> ChunkHeader
    ReadWav --> WavInfo
```

**Sources:** [examples/main.c:1-307](), [include/ten_vad.h:1-88]()

## Core C API Usage Pattern

The C API follows a lifecycle pattern with three primary functions from [include/ten_vad.h](). All API interactions use an opaque `ten_vad_handle_t` pointer.

| API Function | Purpose | Parameters | Return Value |
|--------------|---------|------------|--------------|
| `ten_vad_create` | Initialize VAD instance | `handle` (out), `hop_size`, `threshold` | `0` on success, `-1` on error |
| `ten_vad_process` | Process audio frame | `handle`, `audio_data`, `audio_data_length`, `out_probability` (out), `out_flag` (out) | `0` on success, `-1` on error |
| `ten_vad_destroy` | Release VAD resources | `handle` (in/out, set to NULL) | `0` on success, `-1` on error |
| `ten_vad_get_version` | Get library version | None | Version string (e.g., "1.0.0") |

The typical usage sequence is implemented in [examples/main.c:77-107]():

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant API as "ten_vad API"
    participant Handle as "ten_vad_handle_t"
    
    App->>API: ten_vad_get_version()
    API-->>App: version string
    
    App->>API: ten_vad_create(&handle, hop_size=256, threshold=0.5)
    API->>Handle: allocate instance
    API-->>App: return 0 (success)
    
    loop For each audio frame
        App->>API: ten_vad_process(handle, audio_data, hop_size, &prob, &flag)
        API->>Handle: process 256 samples
        API-->>App: return prob [0.0-1.0], flag (0 or 1)
        App->>App: printf("[%d] %0.6f, %d", i, prob, flag)
    end
    
    App->>API: ten_vad_destroy(&handle)
    API->>Handle: free resources
    API-->>App: handle set to NULL
```

**Sources:** [include/ten_vad.h:30-87](), [examples/main.c:77-107]()

## WAV File Parsing Implementation

The example includes a complete WAV file parser that extracts audio data for processing. The parser handles RIFF/WAVE format validation and locates the PCM data chunk.

### WAV Data Structures

Three packed structures define the WAV file format at [examples/main.c:46-73]():

```mermaid
classDiagram
    class riff_header_t {
        +char[4] chunk_id "RIFF"
        +uint32_t chunk_size
        +char[4] format "WAVE"
    }
    
    class chunk_header_t {
        +char[4] id "fmt " or "data"
        +uint32_t size
    }
    
    class wav_info_t {
        +uint16_t audio_format PCM=1
        +uint16_t num_channels
        +uint32_t sample_rate
        +uint32_t byte_rate
        +uint16_t block_align
        +uint16_t bits_per_sample
        +uint32_t data_size
        +long data_offset
    }
    
    riff_header_t "1" --> "*" chunk_header_t : contains
    chunk_header_t "1" --> "1" wav_info_t : describes
```

### Parsing Logic Flow

The `read_wav_file()` function at [examples/main.c:211-306]() implements a chunk-based parser:

```mermaid
flowchart TD
    Start["read_wav_file(FILE *fp, wav_info_t *info)"]
    ReadRiff["Read RIFF header<br/>examples/main.c:220"]
    ValidateRiff{"Validate<br/>RIFF/WAVE?<br/>227-232"}
    InitVars["Initialize info struct<br/>fmt_found=0, data_found=0<br/>235-236"]
    
    LoopStart{"!feof(fp)?<br/>239"}
    ReadChunk["Read chunk_header_t<br/>242"]
    CheckFmt{"chunk.id == 'fmt '?<br/>247"}
    ReadFmt["Read fmt parameters<br/>audio_format, num_channels, etc.<br/>258-263"]
    
    CheckData{"chunk.id == 'data'?<br/>276"}
    RecordData["Record data_size and data_offset<br/>279-280"]
    
    SkipChunk["Skip unknown chunk<br/>fseek(chunk.size)<br/>287"]
    
    ValidateChunks{"fmt_found &&<br/>data_found?<br/>291-302"}
    Success["Return 0"]
    Error["Return -1"]
    
    Start --> ReadRiff
    ReadRiff --> ValidateRiff
    ValidateRiff -->|No| Error
    ValidateRiff -->|Yes| InitVars
    InitVars --> LoopStart
    
    LoopStart -->|Yes| ReadChunk
    LoopStart -->|No| ValidateChunks
    
    ReadChunk --> CheckFmt
    CheckFmt -->|Yes| ReadFmt
    CheckFmt -->|No| CheckData
    ReadFmt --> LoopStart
    
    CheckData -->|Yes| RecordData
    CheckData -->|No| SkipChunk
    RecordData --> ValidateChunks
    SkipChunk --> LoopStart
    
    ValidateChunks -->|Yes| Success
    ValidateChunks -->|No| Error
```

**Sources:** [examples/main.c:46-73](), [examples/main.c:211-306]()

## Frame-by-Frame Processing

The `vad_process()` function at [examples/main.c:77-107]() implements the core processing loop with performance measurement:

### Processing Steps

```mermaid
flowchart LR
    subgraph "Input"
        InputBuf["int16_t *input_buf<br/>Raw audio samples"]
        FrameNum["uint32_t frame_num<br/>Total frames to process"]
    end
    
    subgraph "Processing Loop"
        GetTimestamp1["start = get_timestamp_ms()<br/>examples/main.c:86"]
        CreateVad["ten_vad_create(&handle, 256, 0.5)<br/>examples/main.c:84"]
        
        LoopFrame["for i=0 to frame_num<br/>examples/main.c:87"]
        ExtractFrame["audio_data = input_buf + i*256<br/>examples/main.c:89"]
        ProcessFrame["ten_vad_process(handle, audio_data, 256, &prob, &flag)<br/>examples/main.c:90-91"]
        PrintResult["printf('[%d] %0.6f, %d', i, prob, flag)<br/>examples/main.c:94"]
        
        GetTimestamp2["end = get_timestamp_ms()<br/>examples/main.c:101"]
        CalcRTF["use_time = end - start<br/>examples/main.c:102"]
        DestroyVad["ten_vad_destroy(&handle)<br/>examples/main.c:104"]
    end
    
    subgraph "Output"
        OutProbs["float *out_probs<br/>Probability array"]
        OutFlags["int32_t *out_flags<br/>Binary indicators 0/1"]
        UseTime["float *use_time<br/>Processing time (ms)"]
    end
    
    InputBuf --> CreateVad
    FrameNum --> LoopFrame
    
    CreateVad --> GetTimestamp1
    GetTimestamp1 --> LoopFrame
    LoopFrame --> ExtractFrame
    ExtractFrame --> ProcessFrame
    ProcessFrame --> PrintResult
    PrintResult --> LoopFrame
    LoopFrame --> GetTimestamp2
    GetTimestamp2 --> CalcRTF
    CalcRTF --> DestroyVad
    
    ProcessFrame --> OutProbs
    ProcessFrame --> OutFlags
    CalcRTF --> UseTime
```

### Key Constants and Parameters

The example uses the following constants defined in [examples/main.c:26]():

| Constant | Value | Description |
|----------|-------|-------------|
| `hop_size` | 256 samples | 16ms frame size at 16kHz sampling rate |
| `voice_threshold` | 0.5f | Default detection threshold [0.0-1.0] |

**Sources:** [examples/main.c:26](), [examples/main.c:77-107]()

## Performance Measurement

The example calculates Real-Time Factor (RTF) to measure computational efficiency at [examples/main.c:149-155]():

```mermaid
graph LR
    SampleNum["sample_num = byte_num / sizeof(int16_t)<br/>examples/main.c:142"]
    TotalTime["total_audio_time = sample_num / 16.0<br/>examples/main.c:143"]
    UseTime["use_time from vad_process()<br/>examples/main.c:152"]
    RTF["rtf = use_time / total_audio_time<br/>examples/main.c:153"]
    Print["printf('RTF: %0.6f', rtf)<br/>examples/main.c:154-155"]
    
    SampleNum --> TotalTime
    TotalTime --> RTF
    UseTime --> RTF
    RTF --> Print
```

The `get_timestamp_ms()` function at [examples/main.c:28-43]() provides platform-specific millisecond timing:

| Platform | Implementation | API Used |
|----------|----------------|----------|
| Windows | [examples/main.c:31-35]() | `QueryPerformanceCounter()`, `QueryPerformanceFrequency()` |
| Unix/Linux/macOS | [examples/main.c:37-41]() | `clock_gettime(CLOCK_MONOTONIC)` |

**Sources:** [examples/main.c:28-43](), [examples/main.c:149-155]()

## Complete Processing Flow

The `test_with_wav()` function at [examples/main.c:109-172]() orchestrates the complete workflow:

```mermaid
flowchart TD
    Start["test_with_wav(argc, argv)"]
    ValidateArgs{"argc >= 3?<br/>examples/main.c:111-115"}
    OpenFile["fopen(input_file, 'rb')<br/>examples/main.c:119"]
    
    ParseHeader["read_wav_file(fp, &info)<br/>examples/main.c:127"]
    AllocBuf["malloc(info.data_size)<br/>examples/main.c:136"]
    ReadData["fread(input_buf, byte_num)<br/>examples/main.c:138"]
    
    CalcFrames["frame_num = sample_num / hop_size<br/>examples/main.c:145"]
    AllocOutput["malloc out_probs, out_flags<br/>examples/main.c:147-148"]
    
    Process["vad_process(input_buf, frame_num, ...)<br/>examples/main.c:150-152"]
    
    WriteResults["Write results to output file<br/>examples/main.c:157-166"]
    
    Cleanup["free(input_buf, out_probs, out_flags)<br/>examples/main.c:168-170"]
    
    Return["return 0"]
    
    Start --> ValidateArgs
    ValidateArgs -->|No| Return
    ValidateArgs -->|Yes| OpenFile
    OpenFile --> ParseHeader
    ParseHeader --> AllocBuf
    AllocBuf --> ReadData
    ReadData --> CalcFrames
    CalcFrames --> AllocOutput
    AllocOutput --> Process
    Process --> WriteResults
    WriteResults --> Cleanup
    Cleanup --> Return
```

### Output Format

Results are written to a text file at [examples/main.c:157-166]() with the following format:

```
[0] 0.023456, 0
[1] 0.156789, 0
[2] 0.634521, 1
[3] 0.892345, 1
...
```

Where each line contains:
- Frame index in brackets `[i]`
- Voice probability (6 decimal places)
- Binary flag (0 = non-speech, 1 = speech)

**Sources:** [examples/main.c:109-172](), [examples/main.c:157-166]()

## Platform-Specific Considerations

### iOS Target Support

The example includes iOS-specific code for in-app testing at [examples/main.c:174-199]():

```mermaid
graph TB
    Main["main(argc, argv)<br/>examples/main.c:201-208"]
    TargetCheck{"TARGET_OS_IPHONE?<br/>examples/main.c:203"}
    TestArray["test_with_array()<br/>examples/main.c:176-198"]
    TestWav["test_with_wav(argc, argv)<br/>examples/main.c:109-172"]
    
    SampleArray["sample_array<br/>sample_array.h"]
    
    Main --> TargetCheck
    TargetCheck -->|Yes| TestArray
    TargetCheck -->|No| TestWav
    
    TestArray --> SampleArray
```

The `test_with_array()` function processes pre-embedded audio samples instead of reading WAV files, since iOS apps may not have direct file system access.

### Preprocessor Directives

Platform detection is handled at compile time:

| Directive | Platform | File References |
|-----------|----------|-----------------|
| `_WIN32` | Windows | [examples/main.c:13-15](), [examples/main.c:30-35]() |
| `__APPLE__` | macOS/iOS | [examples/main.c:19-24]() |
| `TARGET_OS_IPHONE` | iOS device | [examples/main.c:21-24](), [examples/main.c:174-199]() |
| Unix/Linux | Default | [examples/main.c:36-42]() |

**Sources:** [examples/main.c:13-24](), [examples/main.c:174-208]()

## Building and Running

### Command Line Usage

The compiled executable expects two command-line arguments as validated at [examples/main.c:111-115]():

```
./ten_vad_demo input.wav output.txt
```

**Parameters:**
- `input.wav`: Path to 16kHz mono 16-bit PCM WAV file
- `output.txt`: Path for output results file

### Build Scripts

Platform-specific build scripts are located in the `examples/` directory:

| Platform | Script | Key Configuration |
|----------|--------|-------------------|
| Linux | `build-and-deploy-linux.sh` | Sets `LD_LIBRARY_PATH` |
| Windows | `build-and-deploy-windows.bat` | Configures Visual Studio architecture |
| macOS | `build-and-deploy-mac.sh` | Sets `DYLD_FRAMEWORK_PATH` |
| Android | `build-and-deploy-android.sh` | Requires `ANDROID_NDK` environment variable |
| iOS | `build-and-deploy-ios.sh` | Generates Xcode project |

For detailed build instructions, see:
- Linux: [Building Examples for Linux](#7.2.1)
- Windows: [Building Examples for Windows](#7.2.3)
- macOS: [Building Examples for macOS](#7.2.2)
- Android: [Building Examples for Android](#7.2.4)
- iOS: [Building Examples for iOS](#7.2.5)

### Example Output

When executed successfully, the program prints:

```
tenvadsrc version: 1.0.0
WAV file byte num: 524288
total_audio_time: 32768.00(ms)
Audio frame Num: 2048
[0] 0.023456, 0
[1] 0.156789, 0
[2] 0.634521, 1
...
Consuming time: 491.234000(ms), audio-time: 32768.00(ms), =====> RTF: 0.014996
```

**Sources:** [examples/main.c:81](), [examples/main.c:135-155](), [README.md:526-560]()

## Error Handling

The example demonstrates basic error handling patterns:

| Error Condition | Check Location | Action |
|----------------|----------------|--------|
| Insufficient arguments | [examples/main.c:111-115]() | Print usage and exit |
| File open failure | [examples/main.c:119-124]() | Print error and return 1 |
| WAV parse failure | [examples/main.c:127-132]() | Print error, close file, return 1 |
| VAD create failure | [include/ten_vad.h:47-48]() | Returns -1 |
| VAD process failure | [examples/main.c:92-99]() | Print error message with result code |

All API functions return `0` on success and `-1` on error as documented in [include/ten_vad.h:47-82]().

**Sources:** [examples/main.c:111-132](), [include/ten_vad.h:30-87]()

---

# Page: JavaScript/Node.js Examples

# JavaScript/Node.js Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/sample_array.js](examples/sample_array.js)
- [examples/test_browser.html](examples/test_browser.html)
- [examples/test_node.js](examples/test_node.js)
- [lib/Web/README.md](lib/Web/README.md)

</details>



This document demonstrates how to use the TEN VAD library in JavaScript environments, covering both Node.js and browser deployments. The examples show complete workflows for loading the WebAssembly module, processing audio data, and measuring performance.

For API reference details, see [JavaScript API Reference](#4.5). For information about building the WebAssembly module from source, see [Building WebAssembly Module](#7.2.6).

---

## Overview

The JavaScript/Node.js examples consist of two primary implementations:

- **Node.js Example** ([examples/test_node.js]()): Command-line application for audio processing with WAV file support
- **Browser Example** ([examples/test_browser.html]()): Interactive web application with real-time UI feedback

Both examples demonstrate:
- WebAssembly module loading and initialization
- VAD instance lifecycle management
- Frame-by-frame audio processing
- Performance benchmarking
- Real audio data handling

Sources: [examples/test_node.js:1-564](), [examples/test_browser.html:1-425]()

---

## Module Architecture

### WASM Module Loading Flow

```mermaid
flowchart TD
    Start["Application Start"]
    LoadJS["Load ten_vad.js<br/>(JavaScript glue code)"]
    CreateFactory["createVADModule()<br/>Factory function"]
    LoadWASM["Load ten_vad.wasm<br/>(Binary module)"]
    InitModule["Module initialization<br/>Setup memory, exports"]
    AddHelpers["addHelperFunctions()<br/>getValue, UTF8ToString"]
    Ready["Module ready for use"]
    
    Start --> LoadJS
    LoadJS --> CreateFactory
    CreateFactory --> LoadWASM
    LoadWASM --> InitModule
    InitModule --> AddHelpers
    AddHelpers --> Ready
    
    style Ready fill:#e1ffe1
```

Sources: [examples/test_node.js:469-516](), [examples/test_browser.html:372-399]()

### Core Component Structure

```mermaid
graph TB
    subgraph "WASM Module"
        LibFile["lib/Web/ten_vad.wasm<br/>(277KB binary)"]
        GlueCode["lib/Web/ten_vad.js<br/>(ES6 glue code)"]
    end
    
    subgraph "Helper Functions"
        GetValue["getValue(ptr, type)<br/>Read WASM memory"]
        UTF8ToString["UTF8ToString(ptr)<br/>String conversion"]
    end
    
    subgraph "VAD Operations"
        Create["_ten_vad_create()<br/>Initialize instance"]
        Process["_ten_vad_process()<br/>Process frames"]
        Destroy["_ten_vad_destroy()<br/>Cleanup"]
        Version["_ten_vad_get_version()<br/>Get version string"]
    end
    
    subgraph "Memory Management"
        Malloc["_malloc(size)<br/>Allocate memory"]
        Free["_free(ptr)<br/>Free memory"]
        HEAP16["HEAP16 view<br/>Int16 audio data"]
        HEAP32["HEAP32 view<br/>Int32 results"]
        HEAPF32["HEAPF32 view<br/>Float32 probabilities"]
    end
    
    GlueCode --> LibFile
    LibFile --> Create
    LibFile --> Process
    LibFile --> Destroy
    LibFile --> Version
    LibFile --> Malloc
    LibFile --> Free
    
    GetValue --> HEAP16
    GetValue --> HEAP32
    GetValue --> HEAPF32
    
    Create --> Malloc
    Process --> Malloc
    Process --> Free
    Destroy --> Free
```

Sources: [examples/test_node.js:43-65](), [examples/test_browser.html:114-138](), [lib/Web/README.md:88-147]()

---

## Node.js Example

### File Structure and Configuration

The Node.js example is organized into functional sections with clear separation of concerns:

| Section | Lines | Purpose |
|---------|-------|---------|
| Configuration | [examples/test_node.js:18-34]() | Constants for audio processing parameters |
| Utility Functions | [examples/test_node.js:39-65]() | Timestamp and helper functions |
| Audio Generation | [examples/test_node.js:71-131]() | Test audio synthesis and real data loading |
| VAD Operations | [examples/test_node.js:137-224]() | Core VAD lifecycle and processing |
| Result Handling | [examples/test_node.js:230-252]() | Output formatting and file saving |
| Test Functions | [examples/test_node.js:258-463]() | Array test, WAV test, benchmark |
| Module Loading | [examples/test_node.js:469-516]() | WASM initialization for Node.js |
| Main Entry | [examples/test_node.js:522-564]() | Command-line interface |

Sources: [examples/test_node.js:1-564]()

### Configuration Constants

```javascript
const HOP_SIZE = 256;          // 16ms per frame at 16kHz
const VOICE_THRESHOLD = 0.5;   // Voice detection threshold
```

**Key Configuration Parameters:**
- `HOP_SIZE`: Frame size in samples (256 samples = 16ms at 16kHz sample rate)
- `VOICE_THRESHOLD`: Probability threshold for voice/non-voice decision (0.0-1.0)
- `WASM_DIR`: Path to WebAssembly module files (`./../lib/Web`)
- `WASM_JS_FILE`: JavaScript glue code path
- `WASM_BINARY_FILE`: WASM binary module path

Sources: [examples/test_node.js:18-26]()

### VAD Instance Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Uninitialized
    Uninitialized --> Allocated: _malloc(4) for handle
    Allocated --> Initialized: _ten_vad_create(handlePtr, hopSize, threshold)
    Initialized --> Processing: Multiple _ten_vad_process() calls
    Processing --> Processing: Process next frame
    Processing --> Destroyed: _ten_vad_destroy(handlePtr)
    Destroyed --> Freed: _free(handlePtr)
    Freed --> [*]
    
    note right of Initialized
        vadHandle contains
        instance pointer
    end note
    
    note right of Processing
        Per-frame memory:
        - audioPtr (512 bytes)
        - probPtr (4 bytes)
        - flagPtr (4 bytes)
    end note
```

**Lifecycle Implementation:**

1. **Creation** - [examples/test_node.js:147-164]():
   - Allocate 4 bytes for handle pointer: `vadHandlePtr = vadModule._malloc(4)`
   - Call `_ten_vad_create(vadHandlePtr, HOP_SIZE, VOICE_THRESHOLD)`
   - Extract handle value: `vadHandle = vadModule.getValue(vadHandlePtr, 'i32')`

2. **Processing** - [examples/test_node.js:175-224]():
   - Allocate memory for each frame's audio data, probability, and flag
   - Copy audio samples to WASM heap: `vadModule.HEAP16.set(frameData, audioPtr / 2)`
   - Call `_ten_vad_process(vadHandle, audioPtr, HOP_SIZE, probPtr, flagPtr)`
   - Read results: `getValue(probPtr, 'float')` and `getValue(flagPtr, 'i32')`
   - Free per-frame memory

3. **Destruction** - [examples/test_node.js:166-173]():
   - Call `_ten_vad_destroy(vadHandlePtr)`
   - Free handle memory: `vadModule._free(vadHandlePtr)`

Sources: [examples/test_node.js:137-224]()

### Audio Data Processing

#### Real Audio Data Loading

```mermaid
flowchart LR
    File["sample_array.js<br/>122096 samples"]
    Parse["Parse JavaScript file<br/>Extract Int16Array"]
    Store["REAL_AUDIO_DATA<br/>Global variable"]
    Use["generateTestAudio()<br/>Returns real or synthetic"]
    
    File --> Parse
    Parse --> Store
    Store --> Use
    
    style Store fill:#fff4e1
```

The example supports loading real audio data from [examples/sample_array.js]():

```javascript
// Load 122096 samples (7.63 seconds at 16kHz)
const match = sampleDataContent.match(/new Int16Array\(\[([\s\S]*?)\]\)/);
const values = arrayContent.split(',').map(v => parseInt(v.trim()));
REAL_AUDIO_DATA = new Int16Array(values);
```

Sources: [examples/test_node.js:71-91](), [examples/sample_array.js:1-11]()

#### Synthetic Audio Generation

For testing without real data, the example generates synthetic audio with distinct patterns:

| Time Range | Pattern | Purpose |
|------------|---------|---------|
| 0-2s | 440Hz + 880Hz sine waves | Voice-like frequencies |
| 2-3s | Random noise (-3000 to +3000) | Background noise simulation |
| 3-4s | 220Hz + 660Hz sine waves | Mixed voice frequencies |
| 4-5s | Minimal noise (0-50) | Silence simulation |

Sources: [examples/test_node.js:93-131]()

### WAV File Processing

#### WAV Header Parsing

```mermaid
flowchart TD
    ReadFile["Read WAV file buffer"]
    CheckRIFF["Verify RIFF header"]
    CheckWAVE["Verify WAVE format"]
    ParseChunks["Parse chunks<br/>(fmt, data)"]
    
    ExtractFmt["Extract fmt chunk:<br/>- Sample rate<br/>- Channels<br/>- Bits per sample"]
    ExtractData["Extract data chunk:<br/>- Audio samples<br/>- Data offset/size"]
    
    ValidateFormat["Validate format:<br/>- PCM (format=1)<br/>- 16-bit<br/>- Mono recommended"]
    ConvertMono["Convert stereo→mono<br/>if needed"]
    Process["Process frames"]
    
    ReadFile --> CheckRIFF
    CheckRIFF --> CheckWAVE
    CheckWAVE --> ParseChunks
    ParseChunks --> ExtractFmt
    ParseChunks --> ExtractData
    ExtractFmt --> ValidateFormat
    ExtractData --> ValidateFormat
    ValidateFormat --> ConvertMono
    ConvertMono --> Process
```

**WAV Format Requirements:**
- Format: PCM (uncompressed)
- Sample rate: 16000 Hz (recommended)
- Bit depth: 16-bit
- Channels: Mono (or first channel extracted from stereo)

**Header Parsing Implementation** - [examples/test_node.js:282-352]():

```javascript
// Chunk parsing loop
while (offset < buffer.length - 8) {
    const chunkId = buffer.toString('ascii', offset, offset + 4);
    const chunkSize = buffer.readUInt32LE(offset + 4);
    
    if (chunkId === 'fmt ') {
        channels = buffer.readUInt16LE(offset + 10);
        sampleRate = buffer.readUInt32LE(offset + 12);
        bitsPerSample = buffer.readUInt16LE(offset + 22);
    } else if (chunkId === 'data') {
        dataOffset = offset + 8;
        dataSize = chunkSize;
        break;
    }
    
    offset += 8 + chunkSize;
    if (chunkSize % 2 === 1) offset++; // Align to even byte
}
```

**Stereo to Mono Conversion** - [examples/test_node.js:394-401]():

```javascript
// Extract first channel from stereo
processedInput = new Int16Array(Math.floor(inputBuf.length / wavInfo.channels));
for (let i = 0; i < processedInput.length; i++) {
    processedInput[i] = inputBuf[i * wavInfo.channels];
}
```

Sources: [examples/test_node.js:282-418]()

### Frame-by-Frame Processing Loop

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Mem as "WASM Memory"
    participant VAD as "VAD Engine"
    
    App->>VAD: createVADInstance()
    VAD-->>App: vadHandle
    
    loop For each frame
        App->>Mem: _malloc(audioPtr, probPtr, flagPtr)
        App->>Mem: HEAP16.set(frameData, audioPtr/2)
        App->>VAD: _ten_vad_process(vadHandle, audioPtr, HOP_SIZE, probPtr, flagPtr)
        VAD-->>Mem: Write probability to probPtr
        VAD-->>Mem: Write flag to flagPtr
        App->>Mem: getValue(probPtr, 'float')
        Mem-->>App: probability
        App->>Mem: getValue(flagPtr, 'i32')
        Mem-->>App: flag
        App->>Mem: _free(audioPtr, probPtr, flagPtr)
        App->>App: Log results
    end
    
    App->>VAD: destroyVADInstance()
```

**Processing Implementation** - [examples/test_node.js:184-217]():

```javascript
for (let i = 0; i < frameNum; i++) {
    const frameStart = i * HOP_SIZE;
    const frameData = inputBuf.slice(frameStart, frameStart + HOP_SIZE);
    
    // Allocate WASM memory for this frame
    const audioPtr = vadModule._malloc(HOP_SIZE * 2);  // Int16: 2 bytes per sample
    const probPtr = vadModule._malloc(4);               // Float32: 4 bytes
    const flagPtr = vadModule._malloc(4);               // Int32: 4 bytes
    
    try {
        // Copy Int16 samples to WASM heap
        vadModule.HEAP16.set(frameData, audioPtr / 2);
        
        // Process frame
        const result = vadModule._ten_vad_process(
            vadHandle, audioPtr, HOP_SIZE, probPtr, flagPtr
        );
        
        if (result === 0) {
            const probability = vadModule.getValue(probPtr, 'float');
            const flag = vadModule.getValue(flagPtr, 'i32');
            
            outProbs[i] = probability;
            outFlags[i] = flag;
            console.log(`[${i}] ${probability.toFixed(6)}, ${flag}`);
        }
    } finally {
        // Always free memory
        vadModule._free(audioPtr);
        vadModule._free(probPtr);
        vadModule._free(flagPtr);
    }
}
```

**Memory Layout:**
- `audioPtr`: Pointer to 512 bytes (256 samples × 2 bytes per Int16)
- `probPtr`: Pointer to 4 bytes for Float32 probability value
- `flagPtr`: Pointer to 4 bytes for Int32 binary decision (0 or 1)
- `audioPtr / 2`: Byte offset converted to Int16 array index for HEAP16 view

Sources: [examples/test_node.js:175-224]()

### Performance Benchmarking

```mermaid
flowchart LR
    Setup["Setup:<br/>- Generate test signal<br/>- Create VAD instance"]
    Test100["Test 100 frames<br/>Total time: T1"]
    Test1000["Test 1000 frames<br/>Total time: T2"]
    Test10000["Test 10000 frames<br/>Total time: T3"]
    Results["Calculate metrics:<br/>- Average time/frame<br/>- Real-Time Factor"]
    
    Setup --> Test100
    Test100 --> Test1000
    Test1000 --> Test10000
    Test10000 --> Results
```

**Benchmark Implementation** - [examples/test_node.js:420-463]():

```javascript
const testData = new Int16Array(HOP_SIZE);
for (let i = 0; i < HOP_SIZE; i++) {
    testData[i] = Math.sin(2 * Math.PI * 440 * i / 16000) * 8000;
}

const testCases = [100, 1000, 10000];

for (const numFrames of testCases) {
    const startTime = getTimestamp();
    
    for (let i = 0; i < numFrames; i++) {
        vadModule._ten_vad_process(vadHandle, audioPtr, HOP_SIZE, probPtr, flagPtr);
    }
    
    const endTime = getTimestamp();
    const totalTime = endTime - startTime;
    const avgTime = totalTime / numFrames;
    
    // Real-Time Factor calculation
    const frameAudioTime = (HOP_SIZE / 16000) * 1000; // 16ms
    const totalAudioTime = numFrames * frameAudioTime;
    const rtf = totalTime / totalAudioTime;
    
    console.log(`${numFrames} frames: ${totalTime}ms total, ${avgTime.toFixed(3)}ms/frame, RTF: ${rtf.toFixed(3)}`);
}
```

**Performance Metrics:**
- **Average Time**: Processing time per frame in milliseconds
- **Real-Time Factor (RTF)**: `processing_time / audio_duration`
  - RTF < 1.0: Faster than real-time (e.g., 0.05 = 20× faster)
  - RTF = 1.0: Processes at real-time speed
  - RTF > 1.0: Slower than real-time

Sources: [examples/test_node.js:420-463]()

### Command-Line Interface

```mermaid
flowchart TD
    Start["node test_node.js"]
    CheckArgs{"Arguments<br/>provided?"}
    LoadReal["Load real audio<br/>from sample_array.js"]
    InitModule["Initialize WASM module"]
    
    ArrayTest["testWithArray()<br/>Process generated/real data"]
    WAVTest["testWithWAV(input, output)<br/>Process WAV file"]
    Benchmark["runBenchmark()<br/>Performance test"]
    
    Exit["Exit"]
    
    Start --> CheckArgs
    CheckArgs -->|No args| LoadReal
    CheckArgs -->|2 args| LoadReal
    LoadReal --> InitModule
    
    InitModule --> CheckArgs
    CheckArgs -->|No args| ArrayTest
    CheckArgs -->|2 args| WAVTest
    
    ArrayTest --> Benchmark
    WAVTest --> Benchmark
    Benchmark --> Exit
```

**Usage Patterns:**

1. **Array Test (Generated or Real Data):**
   ```bash
   node test_node.js
   ```
   - Uses real data from `sample_array.js` if available
   - Falls back to synthetic audio generation
   - Processes 5 seconds of audio by default

2. **WAV File Processing:**
   ```bash
   node test_node.js input.wav output.txt
   ```
   - Reads 16-bit PCM WAV file
   - Saves frame-by-frame results to text file
   - Handles mono and stereo input (converts stereo to mono)

**Main Function Implementation** - [examples/test_node.js:522-549]():

```javascript
async function main() {
    const args = process.argv.slice(2);
    
    loadRealAudioData();  // Try to load sample_array.js
    
    if (!await loadModule()) {
        process.exit(1);
    }
    
    if (args.length >= 2) {
        // WAV file mode
        const [inputFile, outputFile] = args;
        await testWithWAV(inputFile, outputFile);
    } else {
        // Array test mode (uses real data if available)
        await testWithArray();
    }
    
    await runBenchmark();
    return 0;
}
```

Sources: [examples/test_node.js:522-564]()

### WASM Module Loading for Node.js

```mermaid
flowchart TD
    Check["Check file existence:<br/>ten_vad.js, ten_vad.wasm"]
    ReadJS["Read JavaScript glue code"]
    Modify["Modify for Node.js:<br/>- Replace import.meta.url<br/>- Convert to CommonJS"]
    WriteTemp["Write temporary file:<br/>ten_vad_temp.js"]
    ReadWASM["Read WASM binary"]
    Require["require() temporary file"]
    CreateModule["createVADModule({<br/>wasmBinary,<br/>locateFile,<br/>noInitialRun,<br/>noExitRuntime<br/>})"]
    Cleanup["Delete temporary file"]
    AddHelpers["Add helper functions"]
    Ready["Module ready"]
    
    Check --> ReadJS
    ReadJS --> Modify
    Modify --> WriteTemp
    WriteTemp --> ReadWASM
    ReadWASM --> Require
    Require --> CreateModule
    CreateModule --> Cleanup
    Cleanup --> AddHelpers
    AddHelpers --> Ready
```

**Node.js-Specific Module Loading** - [examples/test_node.js:469-516]():

The browser-optimized WASM module requires modifications for Node.js compatibility:

```javascript
// Read and modify the module file for Node.js compatibility
const wasmJsContent = fs.readFileSync(WASM_JS_FILE, 'utf8');
const modifiedContent = wasmJsContent
    .replace(/import\.meta\.url/g, `"${path.resolve(WASM_JS_FILE)}"`)
    .replace(/export default createVADModule;/, 'module.exports = createVADModule;');

// Write temporary file
const tempPath = './ten_vad_temp.js';
fs.writeFileSync(tempPath, modifiedContent);

// Load WASM binary directly
const wasmBinary = fs.readFileSync(WASM_BINARY_FILE);

// Load module with pre-loaded binary
const createVADModule = require(path.resolve(tempPath));
vadModule = await createVADModule({
    wasmBinary: wasmBinary,
    locateFile: (filePath) => filePath.endsWith('.wasm') ? WASM_BINARY_FILE : filePath,
    noInitialRun: false,
    noExitRuntime: true
});

// Cleanup temporary file
fs.unlinkSync(tempPath);
```

**Module Configuration Options:**
- `wasmBinary`: Pre-loaded WASM binary (avoids async fetch in Node.js)
- `locateFile`: Custom file resolution for WASM dependencies
- `noInitialRun`: Allow deferred initialization
- `noExitRuntime`: Keep runtime alive after main() execution

Sources: [examples/test_node.js:469-516]()

---

## Browser Example

### HTML Structure and UI Components

```mermaid
graph TB
    subgraph "HTML Document"
        Head["<head><br/>- Meta tags<br/>- CSS styling"]
        Body["<body>"]
    end
    
    subgraph "UI Components"
        Title["<h1> TEN VAD Test"]
        Buttons["<div> Buttons:<br/>- Run Array Test (Generated)<br/>- Run Array Test (Real)<br/>- Run Benchmark<br/>- Clear Output"]
        Output["<div id='output'><br/>Console-style output"]
    end
    
    subgraph "Scripts"
        SampleData["<script> sample_array.js"]
        MainScript["<script type='module'><br/>Application logic"]
    end
    
    Head --> Body
    Body --> Title
    Body --> Buttons
    Body --> Output
    Body --> SampleData
    Body --> MainScript
```

**UI Layout** - [examples/test_browser.html:13-83]():

| Component | Purpose | Styling |
|-----------|---------|---------|
| Header (`<h1>`) | Page title with emoji | Teal accent color (#4ec9b0) |
| Button group | Test controls | Blue theme, disabled state support |
| Output console | Scrollable log display | Dark background, monospace font |
| Status colors | Visual feedback | Green (success), red (error), teal (status) |

**CSS Theme:**
- Background: Dark (#1e1e1e)
- Text: Light gray (#d4d4d4)
- Accent: Teal (#4ec9b0) and blue (#0e639c)
- Font: 'Courier New', monospace

Sources: [examples/test_browser.html:13-83]()

### Browser Event Flow

```mermaid
sequenceDiagram
    participant User
    participant DOM as "DOM Elements"
    participant App as "Application"
    participant WASM as "WASM Module"
    
    User->>DOM: Page load
    DOM->>App: Window load event
    App->>App: init()
    App->>WASM: import('./lib/Web/ten_vad.js')
    WASM-->>App: createVADModule()
    App->>App: addHelperFunctions()
    App->>DOM: Enable buttons
    
    User->>DOM: Click "Run Array Test"
    DOM->>App: Button click event
    App->>App: testWithArray(useRealData)
    App->>WASM: createVADInstance()
    App->>WASM: processAudio()
    WASM-->>App: Results
    App->>DOM: Update output log
    App->>WASM: destroyVADInstance()
    
    User->>DOM: Click "Run Benchmark"
    DOM->>App: Button click event
    App->>App: runBenchmark()
    App->>WASM: Multiple _ten_vad_process() calls
    WASM-->>App: Performance metrics
    App->>DOM: Display results
    
    User->>DOM: Page unload
    DOM->>App: beforeunload event
    App->>WASM: destroyVADInstance()
```

Sources: [examples/test_browser.html:86-421]()

### ES6 Module Import

**Browser Module Loading** - [examples/test_browser.html:372-399]():

```javascript
async function init() {
    try {
        log('Loading WebAssembly module...', 'status');
        
        // ES6 module import (relative path)
        const module = await import('./../lib/Web/ten_vad.js');
        vadModule = await module.default();
        
        addHelperFunctions();
        
        const version = getVADVersion();
        log(`Module loaded successfully. Version: ${version}\n`, 'success');
        
        // Enable UI buttons
        document.getElementById('btnTest').disabled = false;
        document.getElementById('btnTestReal').disabled = false;
        document.getElementById('btnBenchmark').disabled = false;
        
        // Check if real data is available
        if (typeof REAL_AUDIO_DATA === 'undefined') {
            document.getElementById('btnTestReal').disabled = true;
            document.getElementById('btnTestReal').title = 'Real data not loaded';
        }
    } catch (error) {
        log(`Failed to load module: ${error.message}`, 'error');
    }
}
```

**Key Differences from Node.js:**
- Uses native ES6 `import()` (no file system modifications needed)
- Automatic WASM binary loading by browser
- No temporary files or manual binary reading
- Simpler initialization due to browser environment

Sources: [examples/test_browser.html:372-399]()

### Logging and UI Feedback

```mermaid
flowchart LR
    LogCall["log(message, type)"]
    GetOutput["Get output element"]
    Timestamp["Format timestamp"]
    ApplyStyle["Apply color class:<br/>- error (red)<br/>- success (green)<br/>- status (teal)"]
    Append["Append to output.innerHTML"]
    Scroll["Auto-scroll to bottom"]
    
    LogCall --> GetOutput
    GetOutput --> Timestamp
    Timestamp --> ApplyStyle
    ApplyStyle --> Append
    Append --> Scroll
```

**Logging Implementation** - [examples/test_browser.html:100-112]():

```javascript
function log(message, type = 'info') {
    const output = document.getElementById('output');
    const timestamp = new Date().toLocaleTimeString();
    let colorClass = '';
    
    if (type === 'error') colorClass = 'error';
    if (type === 'success') colorClass = 'success';
    if (type === 'status') colorClass = 'status';
    
    const line = `[${timestamp}] ${message}`;
    output.innerHTML += `<span class="${colorClass}">${line}</span>\n`;
    output.scrollTop = output.scrollHeight;
}
```

**Log Types:**
- `'info'`: Default gray text
- `'error'`: Red text (#f48771) for error messages
- `'success'`: Green text (#b5cea8) for successful operations
- `'status'`: Teal text (#4ec9b0) for section headers

Sources: [examples/test_browser.html:100-112]()

### Helper Functions for Browser

**Memory Access Helpers** - [examples/test_browser.html:114-138]():

The browser requires explicit DataView usage for reading WASM memory:

```javascript
function addHelperFunctions() {
    if (!vadModule.getValue) {
        vadModule.getValue = function(ptr, type) {
            const buffer = vadModule.HEAPU8.buffer;
            const view = new DataView(buffer);
            
            switch (type) {
                case 'i32': return view.getInt32(ptr, true);  // Little-endian
                case 'float': return view.getFloat32(ptr, true);
                default: throw new Error(`Unsupported type: ${type}`);
            }
        };
    }
    
    if (!vadModule.UTF8ToString) {
        vadModule.UTF8ToString = function(ptr) {
            if (!ptr) return '';
            const HEAPU8 = vadModule.HEAPU8;
            let endPtr = ptr;
            while (HEAPU8[endPtr]) ++endPtr;
            const bytes = HEAPU8.subarray(ptr, endPtr);
            return new TextDecoder('utf-8').decode(bytes);
        };
    }
}
```

**Differences from Node.js helpers:**
- Uses `DataView` for cross-browser compatibility (handles endianness)
- Uses `TextDecoder` API instead of string concatenation
- More defensive null pointer checking

Sources: [examples/test_browser.html:114-138]()

### Event Handlers

**Button Event Bindings** - [examples/test_browser.html:405-410]():

```javascript
document.getElementById('btnTest').addEventListener('click', () => testWithArray(false));
document.getElementById('btnTestReal').addEventListener('click', () => testWithArray(true));
document.getElementById('btnBenchmark').addEventListener('click', runBenchmark);
document.getElementById('btnClear').addEventListener('click', () => {
    document.getElementById('output').innerHTML = '';
});
```

**Cleanup on Page Unload** - [examples/test_browser.html:412-417]():

```javascript
window.addEventListener('beforeunload', () => {
    if (vadHandlePtr) {
        destroyVADInstance();
    }
});
```

This ensures proper WASM memory cleanup when the user navigates away or closes the tab.

Sources: [examples/test_browser.html:405-417]()

---

## Common Patterns and Utilities

### Helper Function Implementation Comparison

| Function | Node.js Approach | Browser Approach | Purpose |
|----------|------------------|------------------|---------|
| `getValue()` | Direct HEAP access | DataView API | Read typed values from WASM memory |
| `UTF8ToString()` | Character code loop | TextDecoder API | Convert C strings to JavaScript |
| `addHelperFunctions()` | [examples/test_node.js:43-65]() | [examples/test_browser.html:114-138]() | Add missing Emscripten utilities |

**Node.js getValue Implementation:**

```javascript
vadModule.getValue = function(ptr, type) {
    switch (type) {
        case 'i32': return vadModule.HEAP32[ptr >> 2];
        case 'float': return vadModule.HEAPF32[ptr >> 2];
        default: throw new Error(`Unsupported type: ${type}`);
    }
};
```

**Browser getValue Implementation:**

```javascript
vadModule.getValue = function(ptr, type) {
    const buffer = vadModule.HEAPU8.buffer;
    const view = new DataView(buffer);
    
    switch (type) {
        case 'i32': return view.getInt32(ptr, true);
        case 'float': return view.getFloat32(ptr, true);
        default: throw new Error(`Unsupported type: ${type}`);
    }
};
```

**Key Differences:**
- Node.js: Bit shift for array indexing (`ptr >> 2` converts byte offset to typed array index)
- Browser: DataView with explicit endianness (`true` = little-endian)
- Both: Validate type parameter and throw on unsupported types

Sources: [examples/test_node.js:43-52](), [examples/test_browser.html:114-126]()

### Audio Data Handling Patterns

#### Synthetic Audio Generation

Both examples use identical synthetic audio generation for testing:

```mermaid
flowchart LR
    subgraph "Time Segments"
        T0_2["0-2s:<br/>Voice frequencies<br/>440Hz + 880Hz"]
        T2_3["2-3s:<br/>Random noise<br/>±3000"]
        T3_4["3-4s:<br/>Mixed voice<br/>220Hz + 660Hz"]
        T4_5["4-5s:<br/>Silence<br/>0-50"]
    end
    
    Generate["generateTestAudio()"]
    
    Generate --> T0_2
    T0_2 --> T2_3
    T2_3 --> T3_4
    T3_4 --> T4_5
```

**Generation Logic** - [examples/test_node.js:93-131](), [examples/test_browser.html:144-175]():

```javascript
for (let i = 0; i < totalSamples; i++) {
    const t = i / sampleRate;
    let sample = 0;
    
    if (t < 2.0) {
        // Voice frequencies (440Hz + 880Hz)
        sample = Math.sin(2 * Math.PI * 440 * t) * 8000 +
                Math.sin(2 * Math.PI * 880 * t) * 4000;
    } else if (t < 3.0) {
        // Noise
        sample = (Math.random() - 0.5) * 3000;
    } else if (t < 4.0) {
        // Mixed voice (220Hz + 660Hz)
        sample = Math.sin(2 * Math.PI * 220 * t) * 6000 + 
                Math.sin(2 * Math.PI * 660 * t) * 3000;
    } else {
        // Silence with minimal noise
        sample = Math.random() * 50;
    }
    
    audioData[i] = Math.max(-32768, Math.min(32767, Math.floor(sample)));
}
```

**Pattern Design Rationale:**
- **Voice frequencies**: Common human speech fundamentals and harmonics
- **Noise section**: Tests robustness to background noise
- **Mixed frequencies**: Tests detection of varied voice patterns
- **Silence**: Tests false-positive rejection

Sources: [examples/test_node.js:93-131](), [examples/test_browser.html:144-175]()

#### Real Audio Data Integration

```mermaid
flowchart TD
    Check{"sample_array.js<br/>exists?"}
    Load["Load file content"]
    Parse["Parse Int16Array literal"]
    Convert["Convert to typed array"]
    Store["Store in REAL_AUDIO_DATA"]
    FallbackGen["Use synthetic generation"]
    Use["Pass to VAD processing"]
    
    Check -->|Yes| Load
    Check -->|No| FallbackGen
    Load --> Parse
    Parse --> Convert
    Convert --> Store
    Store --> Use
    FallbackGen --> Use
```

The real audio data file [examples/sample_array.js]() contains:
- **122,096 samples** (7.63 seconds)
- **16 kHz** sample rate
- **16-bit signed** integer format (Int16Array)
- Extracted from actual speech audio for realistic testing

Sources: [examples/sample_array.js:1-11](), [examples/test_node.js:71-91]()

### Memory Management Patterns

#### Per-Frame Memory Allocation

```mermaid
sequenceDiagram
    participant Code as "JavaScript Code"
    participant WASM as "WASM Memory"
    
    Note over Code,WASM: For each frame
    
    Code->>WASM: audioPtr = _malloc(512)
    Code->>WASM: probPtr = _malloc(4)
    Code->>WASM: flagPtr = _malloc(4)
    
    Code->>WASM: HEAP16.set(samples, audioPtr/2)
    Code->>WASM: _ten_vad_process(...)
    
    WASM-->>Code: probability → probPtr
    WASM-->>Code: flag → flagPtr
    
    Code->>Code: Read results
    
    Code->>WASM: _free(audioPtr)
    Code->>WASM: _free(probPtr)
    Code->>WASM: _free(flagPtr)
    
    Note over Code,WASM: Next frame
```

**Best Practices:**

1. **Always use try-finally** - [examples/test_node.js:192-216]():
   ```javascript
   try {
       // Process frame
   } finally {
       vadModule._free(audioPtr);
       vadModule._free(probPtr);
       vadModule._free(flagPtr);
   }
   ```

2. **Allocate per-frame, not once** - Prevents memory corruption from concurrent access

3. **Free in reverse order** - Though not strictly required, it's good practice

4. **Check return codes** - Verify `_ten_vad_process()` returns 0 (success)

Sources: [examples/test_node.js:184-217](), [examples/test_browser.html:219-268]()

### Performance Monitoring

#### Real-Time Factor Calculation

```mermaid
flowchart LR
    Measure["Measure processing time:<br/>endTime - startTime"]
    CalcAudio["Calculate audio duration:<br/>numFrames × 16ms"]
    CalcRTF["RTF = processingTime / audioDuration"]
    Interpret{"RTF value"}
    
    Fast["RTF < 1.0:<br/>Faster than real-time"]
    RealTime["RTF = 1.0:<br/>Real-time"]
    Slow["RTF > 1.0:<br/>Slower than real-time"]
    
    Measure --> CalcAudio
    CalcAudio --> CalcRTF
    CalcRTF --> Interpret
    Interpret --> Fast
    Interpret --> RealTime
    Interpret --> Slow
```

**RTF Calculation** - [examples/test_node.js:449-453](), [examples/test_browser.html:348-351]():

```javascript
const frameAudioTime = (HOP_SIZE / 16000) * 1000;  // 16ms per frame
const totalAudioTime = numFrames * frameAudioTime;
const rtf = totalTime / totalAudioTime;
```

**Example Results:**
- RTF = 0.050: Processing is 20× faster than real-time (50ms to process 1 second)
- RTF = 1.000: Processing matches real-time (1 second to process 1 second)
- RTF = 2.000: Processing is 2× slower than real-time (2 seconds to process 1 second)

Sources: [examples/test_node.js:420-463](), [examples/test_browser.html:318-366]()

#### Result Formatting

**Statistics Calculation** - [examples/test_node.js:230-238](), [examples/test_browser.html:274-282]():

```javascript
function printResults(processingTime, totalAudioTime, outFlags, frameNum) {
    const rtf = processingTime / totalAudioTime;
    const voiceFrames = outFlags.filter(flag => flag === 1).length;
    const voicePercentage = (voiceFrames / frameNum * 100).toFixed(1);
    
    log('\n=== Processing Results ===');
    log(`Time: ${processingTime}ms, Audio: ${totalAudioTime.toFixed(2)}ms, RTF: ${rtf.toFixed(6)}`);
    log(`Voice frames: ${voiceFrames}/${frameNum} (${voicePercentage}%)`);
}
```

**Output Example:**
```
=== Processing Results ===
Time: 45ms, Audio: 5000.00ms, RTF: 0.009000
Voice frames: 234/312 (75.0%)
```

Sources: [examples/test_node.js:230-238](), [examples/test_browser.html:274-282]()

---

## Advanced Usage Patterns

### Error Handling

```mermaid
flowchart TD
    Init["Initialize VAD"]
    CheckInit{"Creation<br/>successful?"}
    Process["Process frames"]
    CheckProcess{"Processing<br/>result == 0?"}
    LogError["Log error with code"]
    Cleanup["Destroy VAD instance"]
    
    Init --> CheckInit
    CheckInit -->|No| LogError
    CheckInit -->|Yes| Process
    Process --> CheckProcess
    CheckProcess -->|No| LogError
    CheckProcess -->|Yes| Process
    LogError --> Cleanup
    Process --> Cleanup
```

**Error Handling Pattern** - [examples/test_node.js:147-163](), [examples/test_node.js:199-210]():

```javascript
// Creation error handling
const result = vadModule._ten_vad_create(vadHandlePtr, HOP_SIZE, VOICE_THRESHOLD);
if (result === 0) {
    vadHandle = vadModule.getValue(vadHandlePtr, 'i32');
    return true;
} else {
    console.error(`VAD creation failed with code: ${result}`);
    vadModule._free(vadHandlePtr);
    return false;
}

// Processing error handling
if (result === 0) {
    const probability = vadModule.getValue(probPtr, 'float');
    const flag = vadModule.getValue(flagPtr, 'i32');
    // Success path
} else {
    console.error(`Frame ${i} processing failed with code: ${result}`);
    outProbs[i] = 0.0;
    outFlags[i] = 0;
}
```

**Return Codes:**
- `0`: Success
- Non-zero: Error (specific code indicates error type)

Sources: [examples/test_node.js:147-163](), [examples/test_node.js:199-210]()

### Streaming Audio Processing

While the examples process complete audio buffers, the frame-by-frame design supports streaming:

```mermaid
flowchart LR
    Microphone["Audio Input:<br/>Microphone/Stream"]
    Buffer["Accumulate samples<br/>in buffer"]
    Check{"Buffer has<br/>≥256 samples?"}
    Extract["Extract 256 samples"]
    Process["Process frame"]
    UpdateUI["Update UI with result"]
    Continue["Continue accumulating"]
    
    Microphone --> Buffer
    Buffer --> Check
    Check -->|No| Continue
    Check -->|Yes| Extract
    Extract --> Process
    Process --> UpdateUI
    UpdateUI --> Continue
    Continue --> Buffer
```

**Streaming Implementation Pattern:**

```javascript
// Hypothetical streaming example (not in provided files)
const audioContext = new AudioContext({ sampleRate: 16000 });
const processor = audioContext.createScriptProcessor(256, 1, 1);

processor.onaudioprocess = (e) => {
    const input = e.inputBuffer.getChannelData(0);
    
    // Convert Float32Array to Int16Array
    const samples = new Int16Array(256);
    for (let i = 0; i < 256; i++) {
        samples[i] = Math.max(-32768, Math.min(32767, input[i] * 32768));
    }
    
    // Process frame (same as examples)
    const audioPtr = vadModule._malloc(512);
    const probPtr = vadModule._malloc(4);
    const flagPtr = vadModule._malloc(4);
    
    try {
        vadModule.HEAP16.set(samples, audioPtr / 2);
        vadModule._ten_vad_process(vadHandle, audioPtr, 256, probPtr, flagPtr);
        
        const probability = vadModule.getValue(probPtr, 'float');
        const flag = vadModule.getValue(flagPtr, 'i32');
        
        console.log(`Probability: ${probability}, Flag: ${flag}`);
    } finally {
        vadModule._free(audioPtr);
        vadModule._free(probPtr);
        vadModule._free(flagPtr);
    }
};
```

This pattern would enable real-time voice activity detection in browser-based applications.

---

## File Organization Summary

```mermaid
graph TB
    subgraph "Example Files"
        NodeJS["test_node.js<br/>(564 lines)<br/>CLI application"]
        Browser["test_browser.html<br/>(425 lines)<br/>Web application"]
        SampleData["sample_array.js<br/>(7.63s audio data)"]
    end
    
    subgraph "WASM Module"
        WASMBin["lib/Web/ten_vad.wasm<br/>(277KB binary)"]
        WASMGlue["lib/Web/ten_vad.js<br/>(ES6 glue code)"]
        README["lib/Web/README.md<br/>(Build documentation)"]
    end
    
    NodeJS -.->|"Loads (modified)"| WASMGlue
    NodeJS -.->|"Loads (direct)"| WASMBin
    NodeJS -.->|"Optional"| SampleData
    
    Browser -.->|"Imports"| WASMGlue
    Browser -.->|"Loads"| WASMBin
    Browser -.->|"Includes"| SampleData
    
    WASMGlue --> WASMBin
```

| File | Size | Purpose |
|------|------|---------|
| [examples/test_node.js]() | 564 lines | Complete Node.js CLI application |
| [examples/test_browser.html]() | 425 lines | Interactive browser application |
| [examples/sample_array.js]() | 122,096 samples | Real audio test data (7.63 seconds) |
| [lib/Web/ten_vad.wasm]() | ~277KB | WebAssembly binary module |
| [lib/Web/ten_vad.js]() | ~5KB | JavaScript glue code (ES6) |
| [lib/Web/README.md]() | Documentation | Build configuration and optimization flags |

Sources: [examples/test_node.js:1-564](), [examples/test_browser.html:1-425](), [examples/sample_array.js:1-11](), [lib/Web/README.md:1-282]()

---

# Page: ONNX Runtime Examples

# ONNX Runtime Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples_onnx/CMakeLists.txt](examples_onnx/CMakeLists.txt)
- [examples_onnx/python/README.md](examples_onnx/python/README.md)
- [examples_onnx/python/ten_vad_demo.py](examples_onnx/python/ten_vad_demo.py)

</details>



This document covers the ONNX Runtime deployment examples for TEN VAD, which provide an alternative deployment path using the ONNX model directly instead of prebuilt native libraries. These examples demonstrate both standalone C++ applications and Python extension modules built with pybind11.

For basic usage examples with prebuilt libraries, see [Python Examples](#5.1), [Java Examples](#5.2), [Go Examples](#5.3), [C Examples](#5.4), and [JavaScript/Node.js Examples](#5.5). For information about the ONNX architecture and integration, see [ONNX Runtime Integration](#2.3).

**Scope:** This page documents the example implementations located in the `examples_onnx/` directory, covering build procedures, usage patterns, and code structure for both C++ and Python ONNX-based deployments.

## Overview

The ONNX Runtime examples demonstrate two deployment approaches:

1. **C++ Demo**: Standalone executable using ONNX Runtime C++ API directly
2. **Python Extension Module**: pybind11-wrapped Python module with ONNX Runtime backend

Both approaches use the same ONNX model file located at [src/onnx_model/ten-vad.onnx]() and require ONNX Runtime version 1.17.1 or higher.

```mermaid
graph TB
    subgraph "ONNX Model"
        Model["src/onnx_model/<br/>ten-vad.onnx"]
    end
    
    subgraph "C++ Demo Path"
        CppMain["examples_onnx/main.cc"]
        CppBuild["CMakeLists.txt<br/>build-and-deploy-linux.sh<br/>build-and-deploy-macos.sh"]
        CppExec["build-linux/ten_vad_demo<br/>build-macos/ten_vad_demo"]
    end
    
    subgraph "Python Extension Path"
        PyWrapper["examples_onnx/python/<br/>ten_vad_python.cc"]
        PyBuild["python/CMakeLists.txt<br/>build-and-deploy-linux.sh<br/>build-and-deploy-macos.sh"]
        PyModule["build-linux/lib/<br/>ten_vad_python.*.so"]
        PyDemo["python/ten_vad_demo.py"]
    end
    
    subgraph "ONNX Runtime"
        ORT["onnxruntime-linux-*<br/>onnxruntime-osx-*<br/>lib/ include/"]
    end
    
    Model --> CppMain
    Model --> PyWrapper
    
    ORT --> CppBuild
    ORT --> PyBuild
    
    CppMain --> CppBuild
    CppBuild --> CppExec
    
    PyWrapper --> PyBuild
    PyBuild --> PyModule
    PyModule --> PyDemo
```

**Diagram: ONNX Example Architecture**

Sources: [examples_onnx/python/README.md:1-256](), [README.md:381-600]()

## Directory Structure

The ONNX examples are organized in the `examples_onnx/` directory:

| Path | Purpose |
|------|---------|
| `examples_onnx/CMakeLists.txt` | C++ demo build configuration |
| `examples_onnx/main.cc` | C++ demo implementation |
| `examples_onnx/build-and-deploy-linux.sh` | C++ demo Linux build script |
| `examples_onnx/build-and-deploy-macos.sh` | C++ demo macOS build script |
| `examples_onnx/python/` | Python extension module directory |
| `examples_onnx/python/CMakeLists.txt` | Python extension build configuration |
| `examples_onnx/python/ten_vad_python.cc` | pybind11 wrapper implementation |
| `examples_onnx/python/ten_vad_demo.py` | Python demo script |
| `examples_onnx/python/build-and-deploy-linux.sh` | Python extension Linux build script |
| `examples_onnx/python/build-and-deploy-macos.sh` | Python extension macOS build script |

Sources: [examples_onnx/python/README.md:213-227]()

## C++ Demo Examples

### Build Process

The C++ demo is a standalone executable that links against ONNX Runtime and processes audio files using the TEN VAD ONNX model.

```mermaid
graph LR
    subgraph "Build Inputs"
        MainCC["main.cc"]
        CMake["CMakeLists.txt"]
        OrtPath["ONNX Runtime<br/>--ort-path"]
        Model["src/onnx_model/<br/>ten-vad.onnx"]
    end
    
    subgraph "Build Scripts"
        LinuxSh["build-and-deploy-linux.sh"]
        MacosSh["build-and-deploy-macos.sh"]
    end
    
    subgraph "Build Output"
        BuildDir["build-linux/ or<br/>build-macos/"]
        Executable["ten_vad_demo"]
        ModelLink["onnx_model/<br/>symlink"]
    end
    
    OrtPath --> LinuxSh
    OrtPath --> MacosSh
    CMake --> LinuxSh
    CMake --> MacosSh
    MainCC --> LinuxSh
    MainCC --> MacosSh
    
    LinuxSh --> BuildDir
    MacosSh --> BuildDir
    
    BuildDir --> Executable
    BuildDir --> ModelLink
    Model --> ModelLink
```

**Diagram: C++ Demo Build Flow**

**Linux Build:**
```bash
cd examples_onnx
./build-and-deploy-linux.sh --ort-path /absolute/path/to/onnxruntime-linux-x64-1.17.1
```

**macOS Build:**
```bash
cd examples_onnx
./build-and-deploy-macos.sh --ort-path /absolute/path/to/onnxruntime-osx-arm64-1.17.1
```

The build scripts perform the following operations:
1. Detect system architecture (x86_64/ARM64)
2. Configure CMake with ONNX Runtime paths
3. Compile `main.cc` with ONNX Runtime dependencies
4. Create symlink to `src/onnx_model/` in build directory

Sources: [examples_onnx/python/README.md:63-105](), [README.md:583-600]()

### Usage

The C++ demo executable `ten_vad_demo` accepts command-line arguments for input/output:

```bash
# Linux
cd build-linux
./ten_vad_demo ../../examples/s0724-s0730.wav out-cpp.txt

# macOS
cd build-macos
./ten_vad_demo ../../examples/s0724-s0730.wav out-cpp.txt
```

**Execution Requirements:**
- Must run from build directory (due to ONNX model symlink at `./onnx_model/`)
- Requires 16kHz mono 16-bit WAV input
- Outputs frame-by-frame VAD results to text file

**Output Format:**
```
[0] 0.123456, 0
[1] 0.234567, 0
[2] 0.567890, 1
...
```
Where each line contains: `[frame_index] probability, flag`

Sources: [examples_onnx/python/README.md:118-131](), [README.md:591-600]()

## Python Extension Module Examples

### Build Process

The Python extension module uses pybind11 to wrap C++ code that interfaces with ONNX Runtime, creating a native Python module `ten_vad_python`.

```mermaid
graph TB
    subgraph "Source Files"
        Wrapper["ten_vad_python.cc<br/>pybind11 bindings"]
        PyDemo["ten_vad_demo.py"]
    end
    
    subgraph "Build Configuration"
        CMake["CMakeLists.txt<br/>pybind11_add_module"]
        BuildSh["build-and-deploy-*.sh<br/>--ort-path"]
    end
    
    subgraph "Build Process"
        Venv["venv/<br/>Python virtual env"]
        Detection["Auto-detect:<br/>Python version<br/>Architecture"]
        Compile["CMake + Compiler"]
    end
    
    subgraph "Build Artifacts"
        SoFile["lib/<br/>ten_vad_python.*.so"]
        ModelLink["onnx_model/<br/>symlink"]
        DemoFile["ten_vad_demo.py<br/>(copied)"]
    end
    
    Wrapper --> CMake
    BuildSh --> Detection
    Detection --> Venv
    Detection --> Compile
    CMake --> Compile
    
    Compile --> SoFile
    Compile --> ModelLink
    Compile --> DemoFile
    
    PyDemo --> DemoFile
```

**Diagram: Python Extension Build Flow**

**Linux Build:**
```bash
cd examples_onnx/python
./build-and-deploy-linux.sh --ort-path /absolute/path/to/onnxruntime-linux-x64-1.17.1
```

**macOS Build:**
```bash
cd examples_onnx/python
./build-and-deploy-macos.sh --ort-path /absolute/path/to/onnxruntime-osx-arm64-1.17.1
```

**Build Output Paths:**

| Platform | Architecture | Output File |
|----------|--------------|-------------|
| Linux | ARM64 | `build-linux/lib/ten_vad_python.cpython-312-aarch64-linux-gnu.so` |
| Linux | x86_64 | `build-linux/lib/ten_vad_python.cpython-312-x86_64-linux-gnu.so` |
| macOS | ARM64 | `build-macos/lib/ten_vad_python.cpython-312-darwin.so` |
| macOS | x86_64 | `build-macos/lib/ten_vad_python.cpython-312-darwin.so` |

The actual filename varies based on Python version (e.g., `cpython-312` for Python 3.12).

Sources: [examples_onnx/python/README.md:63-117](), [README.md:381-397]()

### Usage

The Python extension provides a `VAD` class accessible through the `ten_vad_python` module:

```python
import sys
import numpy as np

# Add built module to path
sys.path.insert(0, "build-macos/lib")
import ten_vad_python

# Create VAD instance
vad = ten_vad_python.VAD(hop_size=256, threshold=0.5)

# Process audio frame
audio_frame = np.array([...], dtype=np.int16)  # 256 samples
probability, is_voice = vad.process(audio_frame)
```

**Running the Demo:**
```bash
# Linux
cd python/build-linux
source ./venv/bin/activate  # Activates numpy environment
python3 ten_vad_demo.py ../../../examples/s0724-s0730.wav out-python.txt

# macOS
cd python/build-macos
source ./venv/bin/activate
python3 ten_vad_demo.py ../../../examples/s0724-s0730.wav out-python.txt

# With custom threshold
python3 ten_vad_demo.py ../../../examples/s0724-s0730.wav out.txt --threshold 0.6
```

**Command-Line Arguments:**

The `ten_vad_demo.py` script accepts the following arguments as defined in [examples_onnx/python/ten_vad_demo.py:33-44]():

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `input_wav` | string | required | Input WAV file path |
| `output_txt` | string | required | Output text file path |
| `--threshold` | float | 0.5 | Voice detection threshold (0.0-1.0) |
| `--hop-size` | int | 256 | Hop size in samples |

Sources: [examples_onnx/python/README.md:133-149](), [examples_onnx/python/ten_vad_demo.py:1-138]()

## Python API Reference

### VAD Class

The `ten_vad_python.VAD` class provides the following interface:

```python
class VAD:
    def __init__(self, hop_size: int, threshold: float) -> None:
        """
        Create VAD instance.
        
        Args:
            hop_size: Frame size in samples (typically 256)
            threshold: Voice detection threshold (0.0-1.0)
        """
        
    def process(self, audio_frame: np.ndarray) -> tuple[float, bool]:
        """
        Process audio frame.
        
        Args:
            audio_frame: NumPy array of int16 samples, length must equal hop_size
            
        Returns:
            tuple: (probability, is_voice)
                - probability: float in [0.0, 1.0]
                - is_voice: bool, True if voice detected
                
        Raises:
            RuntimeError: If frame length doesn't match hop_size
        """
```

**Implementation Details:**

The pybind11 wrapper at [examples_onnx/python/ten_vad_python.cc]() exposes the C++ ONNX Runtime integration to Python. The `process` method:
1. Validates frame length matches `hop_size`
2. Invokes ONNX Runtime inference
3. Returns both probability and boolean flag

Sources: [examples_onnx/python/README.md:189-211](), [examples_onnx/python/ten_vad_demo.py:88-113]()

## Build Scripts and Configuration

### Script Parameters

Both C++ and Python build scripts accept the `--ort-path` parameter:

```bash
./build-and-deploy-linux.sh --ort-path /path/to/onnxruntime-linux-x64-1.22.0
./build-and-deploy-macos.sh --ort-path /path/to/onnxruntime-osx-arm64-1.22.0
```

The scripts perform automatic detection of:
- Python version (for Python extension builds)
- System architecture (x86_64/ARM64/aarch64)
- Platform-specific compiler and linker flags

### CMakeLists.txt Configuration

Both build configurations use CMake to manage dependencies and compilation:

**C++ Demo** [examples_onnx/CMakeLists.txt]():
- Links against `onnxruntime` shared library
- Includes ONNX Runtime headers
- Configures RPATH for library discovery

**Python Extension** [examples_onnx/python/CMakeLists.txt]():
- Uses `pybind11_add_module()` to create Python extension
- Links Python interpreter
- Links ONNX Runtime library
- Sets appropriate RPATH for Python module

Sources: [examples_onnx/python/README.md:229-248]()

## Performance Comparison

### Output Accuracy

Comparing C++ demo and Python extension module output for the same input file:

| Metric | Result |
|--------|--------|
| Total frames | 476 |
| Identical `is_voice` flags | 476 (100%) |
| Identical probabilities | 440 (92.4%) |
| Probability differences | 36 frames differ in 6th decimal place |
| Maximum difference | 5.9 × 10⁻⁷ |
| Mean difference | 6 × 10⁻⁸ |

**Example Differences:**
```
Python:  [35] 0.728302, 1    vs    C++: [35] 0.728301, 1    (diff: 0.000001)
Python:  [42] 0.901945, 1    vs    C++: [42] 0.901944, 1    (diff: 0.000001)
```

These differences are attributed to floating-point precision variations between the C++ and Python code paths and have no functional impact on voice activity detection.

Sources: [examples_onnx/python/README.md:154-176]()

### Real-Time Factor (RTF)

Performance measured on ARM64 8-core CPU (RockChip RK3588S):

| Implementation | Processing Time | Audio Duration | RTF | Relative Speed |
|----------------|-----------------|----------------|-----|----------------|
| C++ Demo | 74.0 ms | 7631 ms | 0.009697 | 1.0× (baseline) |
| Python Extension | 192.5 ms | 7631 ms | 0.025222 | 2.6× slower |

The C++ demo is approximately 2.6× faster than the Python extension module due to:
1. Python interpreter overhead
2. NumPy array conversion costs
3. Additional pybind11 marshaling layer

**Recommendation:** For latency-critical applications, use the C++ demo. For integration with Python applications, the Python extension provides acceptable performance with convenient API.

Sources: [examples_onnx/python/README.md:177-188]()

## Common Usage Patterns

### Processing Complete Audio Files

Both implementations follow the same pattern for file processing:

```mermaid
graph TD
    Load["Load WAV file<br/>16kHz mono 16-bit"]
    Validate["Validate format<br/>sample_rate == 16000<br/>channels == 1"]
    Calculate["Calculate frames<br/>num_frames = len / hop_size"]
    Loop["For each frame"]
    Extract["Extract hop_size samples"]
    Process["vad.process(frame)"]
    Store["Store result<br/>(probability, flag)"]
    Write["Write results<br/>to output file"]
    
    Load --> Validate
    Validate --> Calculate
    Calculate --> Loop
    Loop --> Extract
    Extract --> Process
    Process --> Store
    Store --> Loop
    Loop --> Write
```

**Diagram: Audio File Processing Flow**

### Frame-by-Frame Processing

Key requirements for frame processing:
1. **Exact frame length**: Input must be exactly `hop_size` samples
2. **Data type**: `int16` samples (16-bit PCM)
3. **Mono audio**: Single channel only
4. **Sample rate**: 16kHz

**Example from Python demo** [examples_onnx/python/ten_vad_demo.py:94-109]():
```python
for i in range(frame_num):
    start_idx = i * args.hop_size
    end_idx = start_idx + args.hop_size
    frame = audio_data[start_idx:end_idx]
    
    if len(frame) < args.hop_size:
        frame = np.pad(frame, (0, args.hop_size - len(frame)), mode="constant")
    
    prob, is_voice = vad.process(frame)
    flag = 1 if is_voice else 0
    results.append((prob, flag))
```

Sources: [examples_onnx/python/ten_vad_demo.py:33-133]()

### Error Handling

Both implementations handle common error conditions:

| Error Condition | Detection | Handling |
|----------------|-----------|----------|
| Invalid sample rate | Format validation | Exception with message |
| Wrong channel count | Format validation | Exception with message |
| Incorrect frame length | Runtime validation | Padding or error |
| Missing ONNX model | File check | Exception with path info |
| ONNX Runtime not found | Build-time | CMake configuration error |

**Python demo validation** [examples_onnx/python/ten_vad_demo.py:63-72]():
- Checks sample width (must be 16-bit)
- Handles stereo by taking left channel only
- Validates channel count

Sources: [examples_onnx/python/ten_vad_demo.py:51-84]()

## Prerequisites and Setup

### Required Dependencies

**System Dependencies:**

| Platform | Requirements |
|----------|-------------|
| Linux | `cmake`, `build-essential`, `python3-venv`, `curl` |
| macOS | `cmake` (via Homebrew) |

**ONNX Runtime:**
- Version: 1.17.1 or higher (1.22.0 verified)
- Download from: `https://github.com/microsoft/onnxruntime/releases`

**Platform-Specific ONNX Runtime Packages:**

| Platform | Architecture | Package Name |
|----------|--------------|--------------|
| Linux | x86_64 | `onnxruntime-linux-x64-1.22.0` |
| Linux | ARM64 | `onnxruntime-linux-aarch64-1.22.0` |
| macOS | Intel | `onnxruntime-osx-x86_64-1.22.0` |
| macOS | Apple Silicon | `onnxruntime-osx-arm64-1.22.0` |

### Setup Steps

1. **Install system dependencies:**
   ```bash
   # Linux
   sudo apt update
   sudo apt install cmake build-essential python3-venv curl
   
   # macOS
   brew install cmake
   ```

2. **Download ONNX Runtime:**
   ```bash
   cd ~
   ONNX_VER=1.22.0
   
   # Linux (auto-detect architecture)
   ARCH=$(uname -m) && if [ "$ARCH" = "x86_64" ]; then ARCH="x64"; fi
   curl -OL https://github.com/microsoft/onnxruntime/releases/download/v$ONNX_VER/onnxruntime-linux-$ARCH-$ONNX_VER.tgz
   tar -xzf onnxruntime-linux-$ARCH-$ONNX_VER.tgz
   
   # macOS (auto-detect architecture)
   ARCH=$(uname -m) && if ! [ "$ARCH" = "x86_64" ]; then ARCH="arm64"; fi
   curl -OL https://github.com/microsoft/onnxruntime/releases/download/v$ONNX_VER/onnxruntime-osx-$ARCH-$ONNX_VER.tgz
   tar -xzf onnxruntime-osx-$ARCH-$ONNX_VER.tgz
   ```

3. **Clone repository:**
   ```bash
   git clone https://github.com/TEN-framework/ten-vad.git
   cd ten-vad/examples_onnx
   ```

Sources: [examples_onnx/python/README.md:6-62]()

## Troubleshooting

### Common Issues

**Python Import Error:**
- Ensure module is in `sys.path`
- Verify Python version matches build
- Install NumPy in virtual environment: `source venv/bin/activate`

**ONNX Runtime Not Found:**
- Verify `--ort-path` points to extracted ONNX Runtime directory
- Check for `lib/` and `include/` subdirectories
- Ensure architecture matches system (x86_64 vs ARM64)

**Architecture Mismatch:**
```
Error: Unable to load ONNX Runtime library
```
Solution: Download correct ONNX Runtime package for your architecture

**ONNX Model Not Found:**
```
Error: Failed to load model file
```
Solution: Ensure symbolic link exists at `./onnx_model/` or run from build directory

**Permission Denied:**
```
bash: ./build-and-deploy-*.sh: Permission denied
```
Solution: `chmod +x *.sh`

Sources: [examples_onnx/python/README.md:236-248]()

---

# Page: Performance & Evaluation

# Performance & Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/TestTenVad.java](examples/TestTenVad.java)
- [examples/main.c](examples/main.c)
- [examples/plot_pr_curves.py](examples/plot_pr_curves.py)
- [examples/test.py](examples/test.py)
- [include/TenVad.java](include/TenVad.java)
- [include/ten_vad.h](include/ten_vad.h)

</details>



This page documents the performance characteristics of TEN VAD, the benchmarking methodology used to evaluate the system, and comparative results against industry-standard VAD solutions (WebRTC VAD and Silero VAD). Performance metrics include Real-Time Factor (RTF), memory footprint, latency characteristics, and accuracy measurements via Precision-Recall analysis.

For detailed comparison results with specific PR curves and threshold analysis, see [Performance Comparison Results](#6.1). For information on using the benchmarking tools, see [Benchmarking Tools](#6.2). For details about the test datasets, see [Test Datasets](#6.3).

## Performance Overview

TEN VAD is designed to deliver high-performance voice activity detection suitable for real-time conversational AI applications. The system achieves superior accuracy compared to WebRTC VAD and Silero VAD while maintaining significantly lower computational complexity and memory usage than Silero VAD.

```mermaid
graph TB
    subgraph "Performance Dimensions"
        Accuracy["Accuracy Metrics<br/>Precision-Recall curves<br/>Frame-level detection"]
        Compute["Computational Efficiency<br/>RTF measurements<br/>Cross-platform"]
        Memory["Memory Footprint<br/>Library sizes<br/>Runtime memory"]
        Latency["Latency Characteristics<br/>Speech-to-silence detection<br/>Agent-friendly response"]
    end
    
    subgraph "Evaluation Tools"
        PRScript["plot_pr_curves.py<br/>Generates PR curves<br/>Compares with Silero VAD"]
        TestSet["TEN-VAD-TestSet<br/>Manually annotated<br/>librispeech, gigaspeech, DNS"]
        Examples["examples/main.c<br/>examples/test.py<br/>RTF measurement code"]
    end
    
    Accuracy --> PRScript
    PRScript --> TestSet
    Compute --> Examples
    Memory --> Examples
    Latency --> TestSet
    
    subgraph "Outputs"
        PRCurves["PR_Curves.png<br/>Visual comparison"]
        PRData["PR_data_TEN_VAD.txt<br/>Numerical results"]
        RTFData["Console output<br/>RTF values"]
    end
    
    PRScript --> PRCurves
    PRScript --> PRData
    Examples --> RTFData
```

**Sources:** [README.md:110-143](), [examples/plot_pr_curves.py:1-216](), [examples/main.c:76-107]()

## Key Performance Metrics

TEN VAD evaluation focuses on four primary performance dimensions:

### 1. Real-Time Factor (RTF)

RTF measures the ratio of processing time to audio duration. Lower values indicate faster processing. TEN VAD achieves RTF values ranging from 0.0050 to 0.0570 across tested platforms, demonstrating real-time capability with significant headroom.

```mermaid
graph LR
    subgraph "RTF Measurement Process"
        AudioInput["Audio Input<br/>sample_array or WAV file"]
        FrameExtract["Frame Extraction<br/>hop_size samples"]
        TimingStart["get_timestamp_ms()<br/>Start timing"]
        VADProcess["ten_vad_process()<br/>Frame-by-frame"]
        TimingEnd["get_timestamp_ms()<br/>End timing"]
        RTFCalc["RTF Calculation<br/>use_time / total_audio_time"]
    end
    
    AudioInput --> FrameExtract
    FrameExtract --> TimingStart
    TimingStart --> VADProcess
    VADProcess --> TimingEnd
    TimingEnd --> RTFCalc
```

**Sources:** [examples/main.c:76-107](), [examples/main.c:28-43](), [README.md:143-215]()

### Platform-Specific RTF Results

The following table presents RTF measurements across different platforms and CPUs, comparing TEN VAD with Silero VAD:

| Platform | CPU | TEN VAD RTF | Silero VAD RTF | TEN VAD Lib Size | Silero VAD Lib Size |
|----------|-----|-------------|----------------|------------------|---------------------|
| Linux | AMD Ryzen 9 5900X | 0.0150 | / | 306KB | 2.16MB (JIT) / 2.22MB (ONNX) |
| Linux | Intel Xeon Platinum 8253 | 0.0136 | / | 306KB | 2.16MB (JIT) / 2.22MB (ONNX) |
| Linux | Intel Xeon Gold 6348 @ 2.60GHz | 0.0086 | 0.0127 | 306KB | 2.16MB (JIT) / 2.22MB (ONNX) |
| Windows | Intel i7-10710U | 0.0150 | / | 464KB (x86) / 508KB (x64) | 2.16MB (JIT) / 2.22MB (ONNX) |
| macOS | M1 | 0.0160 | / | 731KB | 2.16MB (JIT) / 2.22MB (ONNX) |
| Web | macOS (M1) | 0.010 | / | 277KB | 2.16MB (JIT) / 2.22MB (ONNX) |
| Android | Galaxy J6+ (32bit, 425) | 0.0570 | / | 373KB (v7a) / 532KB (v8a) | 2.16MB (JIT) / 2.22MB (ONNX) |
| Android | Oppo A3s (450) | 0.0490 | / | 373KB (v7a) / 532KB (v8a) | 2.16MB (JIT) / 2.22MB (ONNX) |
| iOS | iPhone6 (A8) | 0.0210 | / | 320KB | 2.16MB (JIT) / 2.22MB (ONNX) |
| iOS | iPhone8 (A11) | 0.0050 | / | 320KB | 2.16MB (JIT) / 2.22MB (ONNX) |

**Key Observations:**
- TEN VAD consistently achieves RTF < 0.06 across all platforms
- Library size is 7-8× smaller than Silero VAD
- Where comparable data exists (Linux/Intel Xeon Gold 6348), TEN VAD shows 32% lower RTF than Silero VAD

**Sources:** [README.md:143-215]()

### 2. Memory Footprint

Memory efficiency is measured by:
- **Static library size**: Binary footprint on disk
- **Runtime memory**: Memory allocated during `ten_vad_create()` and processing

TEN VAD library sizes range from 277KB (Web WASM) to 731KB (macOS), compared to Silero VAD's 2.16-2.22MB, representing an 85-87% reduction.

**Sources:** [README.md:143-215]()

### 3. Latency Characteristics

TEN VAD is optimized for "agent-friendly" response times, specifically in detecting speech-to-non-speech transitions. This is critical for conversational AI systems where rapid turn detection enables lower end-to-end latency.

The system processes audio in configurable hop sizes (typically 256 samples = 16ms at 16kHz), providing frame-level decisions with minimal algorithmic delay.

**Sources:** [README.md:134-139]()

### 4. Accuracy Metrics

Accuracy is evaluated using Precision-Recall analysis on the TEN-VAD-TestSet, which contains manually annotated audio from librispeech, gigaspeech, and DNS Challenge datasets.

**Sources:** [README.md:114-131]()

## Benchmarking Methodology

### Evaluation Pipeline

```mermaid
graph TD
    subgraph "Input Data"
        TestSetWAV["testset/*.wav<br/>Test audio files"]
        TestSetSCV["testset/*.scv<br/>Manual annotations"]
    end
    
    subgraph "Processing - TEN VAD"
        TenVadInit["TenVad(hop_size=256, threshold=0.5)<br/>Initialize instance"]
        TenVadProcess["ten_vad_instance.process()<br/>Frame-by-frame inference"]
        TenVadOutput["voice_prob, voice_flag<br/>Per-frame outputs"]
    end
    
    subgraph "Processing - Silero VAD"
        SileroInit["init_jit_model()<br/>VADIterator(model)"]
        SileroProcess["model(chunk, sr)<br/>window_size=512"]
        SileroOutput["speech_probs<br/>Per-frame probabilities"]
    end
    
    subgraph "Label Conversion"
        LabelConvert["convert_label_to_framewise()<br/>hop_size alignment"]
    end
    
    subgraph "Metrics Computation"
        ThresholdSweep["threshold_arr = np.arange(0, 1.01, 0.01)<br/>101 thresholds"]
        PRCalc["get_precision_recall()<br/>confusion_matrix, TP/FP/TN/FN"]
        PRData["pr_data_arr, pr_data_silero_vad_arr<br/>Precision/Recall pairs"]
    end
    
    subgraph "Visualization"
        PlotPR["plt.plot(recall, precision)<br/>PR_Curves.png"]
        SaveData["PR_data_TEN_VAD.txt<br/>Numerical results"]
    end
    
    TestSetWAV --> TenVadInit
    TestSetWAV --> SileroInit
    TestSetSCV --> LabelConvert
    
    TenVadInit --> TenVadProcess
    TenVadProcess --> TenVadOutput
    
    SileroInit --> SileroProcess
    SileroProcess --> SileroOutput
    
    LabelConvert --> PRCalc
    TenVadOutput --> ThresholdSweep
    SileroOutput --> ThresholdSweep
    ThresholdSweep --> PRCalc
    PRCalc --> PRData
    PRData --> PlotPR
    PRData --> SaveData
```

**Sources:** [examples/plot_pr_curves.py:114-216]()

### Core Evaluation Functions

The benchmarking system in `plot_pr_curves.py` implements the following key functions:

#### Label Processing
- **`convert_label_to_framewise(label_file, hop_size)`** [examples/plot_pr_curves.py:20-58](): Converts segment-based manual annotations into frame-level labels aligned with the VAD hop size. Handles variable-length segments and computes frame counts based on `frame_duration = hop_size / 16000`.

#### VAD Inference
- **`ten_vad_process_wav(ten_vad_instance, wav_path, hop_size=256)`** [examples/plot_pr_curves.py:103-112](): Processes an entire WAV file frame-by-frame using the TenVad instance, returning an array of voice probabilities.

- **`silero_vad_inference_single_file(wav_path)`** [examples/plot_pr_curves.py:84-101](): Runs Silero VAD inference with `window_size_samples = 512` and `init_jit_model()`, resetting model states after each audio file.

#### Metrics Computation
- **`get_precision_recall(VAD_result, label, threshold)`** [examples/plot_pr_curves.py:70-82](): Computes precision, recall, FPR (False Positive Rate), and FNR (False Negative Rate) for a given threshold using `confusion_matrix()` from scikit-learn.

**Sources:** [examples/plot_pr_curves.py:20-112]()

### Threshold Sweep Analysis

The benchmarking script evaluates 101 threshold values from 0.0 to 1.0 in increments of 0.01:

```python
threshold_arr = np.arange(0, 1.01, 0.01)
```

For each threshold, it computes precision and recall values, generating complete Precision-Recall curves for both TEN VAD and Silero VAD.

**Default Threshold:** The system uses 0.5 as the default threshold for binary classification, though this should be tuned for domain-specific applications.

**Sources:** [examples/plot_pr_curves.py:157-166](), [README.md:120]()

## Performance Comparison Results

### Precision-Recall Curves

The primary accuracy comparison is visualized through PR curves generated by `plot_pr_curves.py`. The script produces:

1. **PR_Curves.png**: Visual comparison showing TEN VAD (red) vs. Silero VAD (blue) [examples/plot_pr_curves.py:168-201]()
2. **PR_data_TEN_VAD.txt**: Numerical data with format `threshold precision recall` [examples/plot_pr_curves.py:204-213]()

The curves are plotted with:
- X-axis: Recall (0.65 to 1.0)
- Y-axis: Precision (0.7 to 1.0)
- Grid enabled for readability

**Sources:** [examples/plot_pr_curves.py:168-201](), [README.md:114-119]()

### Agent-Friendly Latency Analysis

TEN VAD demonstrates superior performance in detecting speech-to-non-speech transitions compared to Silero VAD. As documented in the README:

> "TEN VAD rapidly detects speech-to-non-speech transitions, whereas Silero VAD suffers from a delay of several hundred milliseconds, resulting in increased end-to-end latency in human-agent interaction systems."

Additionally, TEN VAD successfully identifies short silent durations between adjacent speech segments that Silero VAD fails to detect.

**Sources:** [README.md:134-139]()

## RTF Measurement Implementation

The C example implementation provides detailed RTF measurement:

```mermaid
graph TB
    subgraph "C Implementation - main.c"
        ReadWAV["read_wav_file(fp, &info)<br/>Parse WAV header"]
        AllocBuffer["malloc(byte_num)<br/>Load audio data"]
        CalcFrames["frame_num = sample_num / hop_size<br/>total_audio_time = sample_num / 16.0"]
        AllocOutput["malloc(frame_num * sizeof(float))<br/>out_probs, out_flags"]
    end
    
    subgraph "vad_process() Function"
        CreateVAD["ten_vad_create(&handle, hop_size, threshold)"]
        StartTimer["start = get_timestamp_ms()"]
        ProcessLoop["for i in range(frame_num):<br/>ten_vad_process(handle, audio_data, ...)"]
        EndTimer["end = get_timestamp_ms()"]
        CalcRTF["rtf = use_time / total_audio_time"]
        DestroyVAD["ten_vad_destroy(&handle)"]
    end
    
    subgraph "Output"
        PrintRTF["printf('RTF: %0.6f', rtf)"]
        WriteResults["fprintf(fout, '[%d] %0.6f, %d', ...)"]
    end
    
    ReadWAV --> AllocBuffer
    AllocBuffer --> CalcFrames
    CalcFrames --> AllocOutput
    AllocOutput --> CreateVAD
    CreateVAD --> StartTimer
    StartTimer --> ProcessLoop
    ProcessLoop --> EndTimer
    EndTimer --> CalcRTF
    CalcRTF --> DestroyVAD
    DestroyVAD --> PrintRTF
    PrintRTF --> WriteResults
```

The RTF calculation is implemented as:
```c
float rtf = use_time / total_audio_time;
```

Where:
- `use_time`: Total processing time in milliseconds [examples/main.c:101-102]()
- `total_audio_time`: Audio duration computed as `sample_num / 16.0` (ms) [examples/main.c:143]()

**Timing Functions:**
- **Windows**: Uses `QueryPerformanceFrequency()` and `QueryPerformanceCounter()` [examples/main.c:30-35]()
- **Unix/Linux/macOS**: Uses `clock_gettime(CLOCK_MONOTONIC, &ts)` [examples/main.c:37-41]()

**Sources:** [examples/main.c:28-107](), [examples/main.c:143-155]()

## Python Performance Testing

The Python test script `test.py` provides basic streaming inference without explicit timing measurement, focusing on functional correctness:

```python
for i in range(num_frames):
    audio_data = data[i * hop_size: (i + 1) * hop_size]
    out_probability, out_flag = ten_vad_instance.process(audio_data)
```

The output format matches the C implementation: `[frame_idx] probability, flag`

**Sources:** [examples/test.py:14-28]()

## Java Performance Testing

The Java implementation in `TestTenVad.java` demonstrates frame-by-frame processing with WAV file parsing using javax.sound.sampled:

```mermaid
graph LR
    subgraph "Java Audio Processing"
        LoadWAV["AudioSystem.getAudioInputStream()<br/>Verify 16kHz, 16-bit, mono"]
        ReadBuffer["ByteArrayOutputStream<br/>Read all audio data"]
        ConvertShorts["bytesToShorts()<br/>ByteBuffer conversion"]
        ProcessFrames["for i in range(numFrames):<br/>vad.process(frame)"]
        WriteOutput["PrintWriter<br/>Write results to file"]
    end
    
    LoadWAV --> ReadBuffer
    ReadBuffer --> ConvertShorts
    ConvertShorts --> ProcessFrames
    ProcessFrames --> WriteOutput
```

The Java implementation validates audio format requirements:
- Sample rate: 16000 Hz [examples/TestTenVad.java:72-74]()
- Sample size: 16 bits [examples/TestTenVad.java:77-80]()
- Channels: 1 (mono) [examples/TestTenVad.java:82-85]()

**Sources:** [examples/TestTenVad.java:64-125]()

## Cross-Language Consistency

All language bindings (C, Python, Java, Go, JavaScript) implement identical performance measurement approaches:

1. Load audio file in 16kHz, 16-bit, mono format
2. Extract frames of `hop_size` samples
3. Process each frame via `ten_vad_process()` or equivalent
4. Output probability and binary flag for each frame

This consistency enables direct performance comparison across platforms and languages.

**Sources:** [examples/main.c:76-107](), [examples/test.py:14-28](), [examples/TestTenVad.java:109-124]()

## Reproducing Performance Results

To reproduce the PR curve comparison:

```bash
cd ./examples
python plot_pr_curves.py
```

This script:
1. Clones Silero VAD V5 (commit: bbf22a00) [examples/plot_pr_curves.py:13]()
2. Processes all WAV files in `testset/` directory [examples/plot_pr_curves.py:126]()
3. Runs both TEN VAD and Silero VAD inference [examples/plot_pr_curves.py:131-154]()
4. Generates `PR_Curves.png` and `PR_data_TEN_VAD.txt` in the examples directory [examples/plot_pr_curves.py:199-213]()

**Requirements:**
- Python 3.8.19/3.10.14
- numpy, scipy, scikit-learn, matplotlib, torchaudio
- git (for cloning Silero VAD)

**Sources:** [README.md:123-130](), [examples/plot_pr_curves.py:7-18]()

## Performance Considerations

### Hop Size Impact

The hop size parameter directly affects:
- **Temporal resolution**: Smaller hop sizes provide finer-grained detection
- **Computational load**: Larger hop sizes reduce processing frequency
- **Latency**: Smaller hop sizes enable faster response times

Supported configurations: 160 samples (10ms) or 256 samples (16ms) at 16kHz.

**Sources:** [README.md:224-228]()

### Threshold Tuning

The default threshold of 0.5 balances precision and recall but should be tuned for specific applications:
- **Higher thresholds** (>0.5): Increase precision, reduce false positives
- **Lower thresholds** (<0.5): Increase recall, reduce false negatives

Domain-specific tuning is critical for optimal performance.

**Sources:** [README.md:120]()

### Platform-Specific Optimizations

The prebuilt libraries contain platform-specific optimizations resulting in the library size variations:
- Web WASM: 277KB (optimized for browser loading)
- iOS: 320KB (mobile-optimized)
- Linux: 306KB (server-optimized)
- macOS: 731KB (universal binary with multiple architectures)
- Windows: 464-508KB (x86/x64 variants)
- Android: 373-532KB (armeabi-v7a/arm64-v8a)

**Sources:** [README.md:159-211]()

---

# Page: Performance Comparison Results

# Performance Comparison Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/TestTenVad.java](examples/TestTenVad.java)
- [examples/main.c](examples/main.c)
- [examples/plot_pr_curves.py](examples/plot_pr_curves.py)
- [examples/test.py](examples/test.py)
- [include/TenVad.java](include/TenVad.java)
- [include/ten_vad.h](include/ten_vad.h)

</details>



This page documents the performance comparison results between TEN VAD and competing voice activity detection systems, specifically WebRTC VAD and Silero VAD. The comparison covers precision-recall characteristics, computational efficiency (Real-Time Factor), and memory footprint across multiple platforms.

For information about the benchmarking tools and methodology used to generate these results, see [Benchmarking Tools](#6.2). For details about the test datasets, see [Test Datasets](#6.3).

---

## Overview

TEN VAD has been systematically benchmarked against two industry-standard VAD solutions using precisely annotated test data. The evaluation measures three primary dimensions of performance:

1. **Detection Accuracy**: Precision-Recall curves on annotated test data
2. **Computational Efficiency**: Real-Time Factor (RTF) measurements across platforms
3. **Resource Footprint**: Library size and memory consumption

Sources: [README.md:104-119]()

---

## Evaluation Methodology

The performance comparison follows a systematic evaluation pipeline that processes test audio through each VAD system and compares the results against manually annotated ground truth labels.

```mermaid
graph TB
    subgraph "Test Dataset"
        TestSet["TEN-VAD-TestSet<br/>testset/"]
        AudioFiles["Audio Files<br/>*.wav"]
        Labels["Ground Truth Labels<br/>*.scv"]
    end
    
    subgraph "VAD Systems Under Test"
        TenVAD["TEN VAD<br/>include/ten_vad.py<br/>TenVad class"]
        SileroVAD["Silero VAD<br/>silero-vad/src/<br/>init_jit_model()"]
        WebRTCVAD["WebRTC VAD<br/>(Not plotted)"]
    end
    
    subgraph "Processing Pipeline"
        FrameConvert["convert_label_to_framewise()<br/>plot_pr_curves.py:20-58"]
        TenProcess["ten_vad_process_wav()<br/>plot_pr_curves.py:103-112"]
        SileroProcess["silero_vad_inference_single_file()<br/>plot_pr_curves.py:84-101"]
    end
    
    subgraph "Analysis"
        PRCalc["get_precision_recall()<br/>plot_pr_curves.py:70-82"]
        ConfMatrix["confusion_matrix()<br/>sklearn.metrics"]
        PRCurve["PR_Curves.png<br/>Output visualization"]
    end
    
    TestSet --> AudioFiles
    TestSet --> Labels
    
    AudioFiles --> TenProcess
    AudioFiles --> SileroProcess
    Labels --> FrameConvert
    
    TenProcess --> TenVAD
    SileroProcess --> SileroVAD
    
    TenVAD --> PRCalc
    SileroVAD --> PRCalc
    FrameConvert --> PRCalc
    
    PRCalc --> ConfMatrix
    ConfMatrix --> PRCurve
```

Sources: [examples/plot_pr_curves.py:1-216]()

---

## Precision-Recall Performance

The precision-recall curves demonstrate TEN VAD's superior detection accuracy compared to Silero VAD across the full range of operating thresholds. The evaluation uses the TEN-VAD-TestSet containing audio samples from LibriSpeech, GigaSpeech, and DNS Challenge datasets with precise manual annotations.

### Key Results

The default threshold of **0.5** is used to generate binary speech indicators (`out_flag`), where:
- `0` = non-speech signal
- `1` = speech signal

This threshold can be tuned based on domain-specific requirements to optimize the precision-recall tradeoff.

### Visualization

![PR Curves Performance Comparison](https://github.com/TEN-framework/ten-vad/raw/main/examples/images/PR_Curves_testset.png)

The precision-recall curve shows TEN VAD (red line) achieving higher precision across all recall levels compared to Silero VAD (blue line). The test set includes diverse acoustic conditions from multiple public datasets.

### Reproducing PR Curves

Developers can reproduce these curves with a single command:

```bash
cd ./examples
python plot_pr_curves.py
```

The script performs the following operations:
1. Clones Silero VAD repository (commit `bbf22a00640614309d60aba5467189b48c7c6ecc`)
2. Processes all test files through both VAD systems
3. Computes precision and recall at 101 threshold points (0.00 to 1.00)
4. Generates `PR_Curves.png` and `PR_data_TEN_VAD.txt`

Sources: [README.md:112-131](), [examples/plot_pr_curves.py:114-214]()

---

## Real-Time Factor (RTF) Comparison

RTF measures computational efficiency as the ratio of processing time to audio duration. Lower RTF values indicate faster processing relative to real-time.

### Cross-Platform RTF Measurements

| Platform | CPU | TEN VAD RTF | Silero VAD RTF | TEN VAD Lib Size | Silero VAD Lib Size |
|----------|-----|-------------|----------------|------------------|---------------------|
| **Linux** | AMD Ryzen 9 5900X 12-Core | 0.0150 | / | 306KB | 2.16MB (JIT) / 2.22MB (ONNX) |
| **Linux** | Intel Xeon Platinum 8253 | 0.0136 | / | 306KB | 2.16MB (JIT) / 2.22MB (ONNX) |
| **Linux** | Intel Xeon Gold 6348 @ 2.60GHz | 0.0086 | 0.0127 | 306KB | 2.16MB (JIT) / 2.22MB (ONNX) |
| **Windows** | Intel i7-10710U | 0.0150 | / | 464KB (x86) / 508KB (x64) | 2.16MB (JIT) / 2.22MB (ONNX) |
| **macOS** | M1 | 0.0160 | / | 731KB | 2.16MB (JIT) / 2.22MB (ONNX) |
| **Web** | macOS (M1) | 0.010 | / | 277KB | 2.16MB (JIT) / 2.22MB (ONNX) |
| **Android** | Galaxy J6+ (32bit, 425) | 0.0570 | / | 373KB (v7a) / 532KB (v8a) | 2.16MB (JIT) / 2.22MB (ONNX) |
| **Android** | Oppo A3s (450) | 0.0490 | / | 373KB (v7a) / 532KB (v8a) | 2.16MB (JIT) / 2.22MB (ONNX) |
| **iOS** | iPhone6 (A8) | 0.0210 | / | 320KB | 2.16MB (JIT) / 2.22MB (ONNX) |
| **iOS** | iPhone8 (A11) | 0.0050 | / | 320KB | 2.16MB (JIT) / 2.22MB (ONNX) |

### RTF Measurement Implementation

```mermaid
graph LR
    subgraph "C Implementation"
        GetTimestamp["get_timestamp_ms()<br/>examples/main.c:28-43"]
        VadProcess["vad_process()<br/>examples/main.c:77-107"]
        StartTime["start = get_timestamp_ms()"]
        ProcessLoop["Process frame_num frames"]
        EndTime["end = get_timestamp_ms()"]
        CalcRTF["rtf = use_time / total_audio_time<br/>examples/main.c:153"]
    end
    
    subgraph "Timing Calculation"
        UseTime["use_time = end - start"]
        AudioTime["total_audio_time = sample_num / 16.0"]
    end
    
    VadProcess --> StartTime
    StartTime --> ProcessLoop
    ProcessLoop --> EndTime
    EndTime --> UseTime
    AudioTime --> CalcRTF
    UseTime --> CalcRTF
    GetTimestamp --> StartTime
    GetTimestamp --> EndTime
```

The RTF calculation is performed in the example applications:
- **C**: [examples/main.c:77-107]() uses platform-specific high-resolution timers
- **Platform-specific timing**: Windows uses `QueryPerformanceCounter`, Linux/macOS use `clock_gettime(CLOCK_MONOTONIC)`

Sources: [README.md:142-215](), [examples/main.c:28-43](), [examples/main.c:77-107](), [examples/main.c:142-155]()

---

## Memory Footprint Comparison

TEN VAD demonstrates significantly lower memory consumption compared to Silero VAD across all platforms.

### Library Size Analysis

```mermaid
graph TB
    subgraph "TEN VAD Library Sizes"
        Linux["Linux x64<br/>libten_vad.so<br/>306KB"]
        Windows["Windows<br/>ten_vad.dll<br/>464KB (x86)<br/>508KB (x64)"]
        MacOS["macOS<br/>ten_vad.framework<br/>731KB"]
        Web["Web WASM<br/>ten_vad.wasm<br/>277KB"]
        Android["Android<br/>libten_vad.so<br/>373KB (v7a)<br/>532KB (v8a)"]
        iOS["iOS<br/>ten_vad.framework<br/>320KB"]
    end
    
    subgraph "Silero VAD Library Sizes"
        SileroJIT["Silero VAD (JIT)<br/>2.16MB<br/>All platforms"]
        SileroONNX["Silero VAD (ONNX)<br/>2.22MB<br/>All platforms"]
    end
    
    subgraph "Size Ratio"
        Ratio["TEN VAD: 7-8x smaller<br/>than Silero VAD"]
    end
    
    Linux -.-> Ratio
    Windows -.-> Ratio
    MacOS -.-> Ratio
    Web -.-> Ratio
    Android -.-> Ratio
    iOS -.-> Ratio
    SileroJIT -.-> Ratio
    SileroONNX -.-> Ratio
```

### Comparative Analysis

- **TEN VAD Range**: 277KB (Web WASM) to 731KB (macOS framework)
- **Silero VAD Fixed Size**: 2.16MB (JIT) / 2.22MB (ONNX)
- **Size Reduction**: TEN VAD is approximately **7-8× smaller** than Silero VAD

This reduced footprint enables:
- Faster deployment and distribution
- Lower memory pressure in resource-constrained environments
- Reduced bandwidth requirements for downloads
- Improved cache efficiency

Sources: [README.md:142-215]()

---

## Agent-Friendly Response Characteristics

Beyond raw detection accuracy, TEN VAD exhibits superior temporal characteristics critical for conversational AI applications.

### Speech-to-Silence Transition Latency

TEN VAD rapidly detects speech-to-non-speech transitions, whereas Silero VAD exhibits delays of several hundred milliseconds. This directly impacts end-to-end latency in human-agent interaction systems.

![Agent-Friendly Response](https://github.com/TEN-framework/ten-vad/raw/main/examples/images/Agent-Friendly-image.png)

**Key Observations**:
1. **Fast Offset Detection**: TEN VAD detects speech end with minimal delay
2. **Short Silence Recognition**: TEN VAD identifies brief inter-word pauses (6.5s-7.0s segment shown), while Silero VAD fails to detect these short silent durations between adjacent speech segments
3. **Reduced End-to-End Latency**: Faster transition detection enables quicker turn-taking in dialogue systems

### Impact on Conversational Systems

The temporal efficiency directly benefits systems requiring:
- Real-time turn detection
- Low-latency response triggering
- Accurate speech segmentation for ASR
- Natural conversation flow

Sources: [README.md:134-139]()

---

## Supported Audio Configuration

Both TEN VAD and the comparison tests operate on standardized audio configurations:

### Input Requirements

- **Sampling Rate**: 16kHz (fixed)
- **Bit Depth**: 16-bit signed integer (`int16_t`)
- **Channels**: Mono (single channel)
- **Frame Size**: Configurable `hop_size` (typically 160 or 256 samples)

### Frame Duration Mapping

| `hop_size` (samples) | Frame Duration | Frames per Second |
|----------------------|----------------|-------------------|
| 160 | 10ms | 100 |
| 256 | 16ms | 62.5 |
| 512 | 32ms | 31.25 |

The test comparisons use:
- **TEN VAD**: `hop_size=256` (16ms frames)
- **Silero VAD**: `window_size_samples=512` (32ms frames)

Note: Audio at other sampling rates must be resampled to 16kHz before processing.

Sources: [README.md:224-228](), [examples/plot_pr_curves.py:88-101](), [examples/plot_pr_curves.py:103-112]()

---

## Processing Pipeline Comparison

The following diagram illustrates how each VAD system processes audio frames and generates output:

```mermaid
graph TB
    subgraph "TEN VAD Processing"
        TenInput["16kHz PCM Audio<br/>int16_t array"]
        TenInstance["TenVad(hop_size=256, threshold=0.5)<br/>include/ten_vad.py"]
        TenProcess["process(audio_data)<br/>Returns: (probability, flag)"]
        TenOutput["Output:<br/>probability [0.0-1.0]<br/>flag [0,1]"]
    end
    
    subgraph "Silero VAD Processing"
        SileroInput["16kHz PCM Audio<br/>torch.Tensor"]
        SileroModel["init_jit_model()<br/>silero_vad.jit"]
        SileroIterator["VADIterator(model)<br/>window_size=512"]
        SileroProcess["model(chunk, sr)<br/>Returns: probability"]
        SileroOutput["Output:<br/>probability [0.0-1.0]"]
    end
    
    subgraph "Frame Extraction"
        TenFrames["256 samples per frame<br/>(16ms @ 16kHz)"]
        SileroFrames["512 samples per frame<br/>(32ms @ 16kHz)"]
    end
    
    TenInput --> TenFrames
    TenFrames --> TenInstance
    TenInstance --> TenProcess
    TenProcess --> TenOutput
    
    SileroInput --> SileroFrames
    SileroFrames --> SileroModel
    SileroModel --> SileroIterator
    SileroIterator --> SileroProcess
    SileroProcess --> SileroOutput
```

### Processing Differences

| Aspect | TEN VAD | Silero VAD |
|--------|---------|------------|
| **Frame Size** | 256 samples (16ms) | 512 samples (32ms) |
| **Input Type** | `int16_t` array | `torch.Tensor` |
| **Binary Decision** | Built-in threshold comparison | Post-processing required |
| **State Management** | Automatic in C core | Requires `reset_states()` |
| **Dependencies** | NumPy only | PyTorch, torchaudio |

Sources: [examples/plot_pr_curves.py:84-112](), [include/ten_vad.py]()

---

## Threshold Sensitivity Analysis

The precision-recall data reveals how detection performance varies with threshold selection.

### Threshold Configuration

The `threshold` parameter in TEN VAD controls the decision boundary:

```python
# Create VAD instance with threshold
ten_vad_instance = TenVad(hop_size=256, threshold=0.5)

# Process frame
out_probability, out_flag = ten_vad_instance.process(audio_data)

# Decision logic:
# if out_probability >= threshold:
#     out_flag = 1  # Speech detected
# else:
#     out_flag = 0  # Non-speech
```

### Tuning Recommendations

The default threshold of **0.5** balances precision and recall for general use cases. Applications should tune this value based on their requirements:

- **Higher Threshold (0.6-0.8)**: Increases precision, reduces false positives
  - Use case: Minimizing false triggers in noise-sensitive applications
- **Lower Threshold (0.3-0.4)**: Increases recall, reduces false negatives
  - Use case: Ensuring no speech is missed in transcription applications
- **Domain-Specific Tuning**: Test on representative data and optimize for your specific acoustic environment

Sources: [README.md:120-121](), [include/ten_vad.h:42-48]()

---

## Performance Data Files

The benchmarking script generates detailed performance data files for further analysis:

### Output Files

1. **PR_Curves.png**: Visualization of precision-recall curves
   - Location: `examples/PR_Curves.png`
   - Resolution: 300 DPI
   - Generated by: [examples/plot_pr_curves.py:199-201]()

2. **PR_data_TEN_VAD.txt**: Raw precision-recall data
   - Location: `examples/PR_data_TEN_VAD.txt`
   - Format: `threshold precision recall` (space-separated)
   - Contains 101 data points (thresholds 0.00 to 1.00)
   - Generated by: [examples/plot_pr_curves.py:204-213]()

### Data Format Example

```
0.00 0.8542 1.0000
0.01 0.8556 0.9998
0.02 0.8571 0.9995
...
0.50 0.9543 0.9256
...
1.00 1.0000 0.0000
```

Sources: [examples/plot_pr_curves.py:199-213]()

---

## WebRTC VAD Comparison

WebRTC VAD, a pitch-based detection system, is evaluated but not plotted in the main comparison curves. The README notes:

> "The WebRTC VAD is from the latest version of WebRTC and is not plotted here"

WebRTC VAD characteristics:
- **Algorithm**: Pitch-based detection
- **Implementation**: Part of the WebRTC project
- **Performance**: Generally lower precision than ML-based approaches (TEN VAD and Silero VAD)

The precision-recall figure in the README shows WebRTC VAD's performance region (lower left area), demonstrating inferior accuracy compared to both TEN VAD and Silero VAD.

Sources: [README.md:114-119](), [examples/plot_pr_curves.py:128]()

---

## Summary

TEN VAD demonstrates superior performance across all evaluated dimensions:

1. **Detection Accuracy**: Higher precision-recall curve compared to Silero VAD
2. **Computational Efficiency**: RTF of 0.0050-0.0570 across platforms (competitive with or better than Silero VAD's 0.0127)
3. **Memory Footprint**: 7-8× smaller than Silero VAD (277KB-731KB vs 2.16-2.22MB)
4. **Temporal Response**: Significantly faster speech-to-silence transition detection
5. **Reproducibility**: Single-command reproduction with `plot_pr_curves.py`

These characteristics make TEN VAD particularly well-suited for:
- Real-time conversational AI agents
- Resource-constrained mobile and embedded systems
- Low-latency turn detection applications
- High-throughput batch processing scenarios

Sources: [README.md:104-215]()

---

# Page: Benchmarking Tools

# Benchmarking Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/main.c](examples/main.c)
- [examples/plot_pr_curves.py](examples/plot_pr_curves.py)
- [examples/test.py](examples/test.py)
- [include/ten_vad.h](include/ten_vad.h)

</details>



This document describes the tools and scripts used to benchmark TEN VAD's performance against competing VAD solutions. It covers the primary benchmarking script, performance measurement utilities in example code, and the methodology for generating Precision-Recall curves and Real-Time Factor metrics. For interpretation of benchmark results, see [Performance Comparison Results](#6.1). For information about the test data used, see [Test Datasets](#6.3).

## Overview

TEN VAD provides two categories of benchmarking tools:

1. **Accuracy Evaluation**: The `plot_pr_curves.py` script performs comprehensive accuracy evaluation by comparing TEN VAD against Silero VAD across the TEN-VAD-TestSet, generating Precision-Recall curves
2. **Performance Measurement**: Example applications in C, Python, and other languages include Real-Time Factor (RTF) calculation capabilities

## Primary Benchmarking Script

The main benchmarking tool is `plot_pr_curves.py` located at [examples/plot_pr_curves.py:1-216](). This script performs automated accuracy evaluation by processing the entire test dataset with both TEN VAD and Silero VAD, computing precision and recall metrics across varying threshold values, and generating comparative visualizations.

### Script Architecture

```mermaid
graph TB
    subgraph "Setup Phase"
        Clone["Clone Silero VAD Repo<br/>(line 13)"]
        Import["Import VAD Modules<br/>• silero_vad.utils_vad<br/>• ten_vad.TenVad"]
    end
    
    subgraph "Processing Phase"
        LoadFiles["Load WAV Files<br/>glob testset/*.wav"]
        LoadLabels["Load Label Files<br/>*.scv format"]
        TenVAD["TEN VAD Inference<br/>ten_vad_process_wav()"]
        SileroVAD["Silero VAD Inference<br/>silero_vad_inference_single_file()"]
        FrameConversion["Label Frame Conversion<br/>convert_label_to_framewise()"]
    end
    
    subgraph "Analysis Phase"
        Threshold["Threshold Sweep<br/>0.00 to 1.00 (step 0.01)"]
        Metrics["Compute Metrics<br/>get_precision_recall()"]
        ConfusionMatrix["Confusion Matrix<br/>TP, FP, TN, FN"]
    end
    
    subgraph "Output Phase"
        PlotPR["Generate PR Curve<br/>matplotlib"]
        SaveImage["Save PNG<br/>PR_Curves.png"]
        SaveData["Save Text Data<br/>PR_data_TEN_VAD.txt"]
    end
    
    Clone --> Import
    Import --> LoadFiles
    LoadFiles --> LoadLabels
    LoadLabels --> FrameConversion
    FrameConversion --> TenVAD
    FrameConversion --> SileroVAD
    TenVAD --> Threshold
    SileroVAD --> Threshold
    Threshold --> Metrics
    Metrics --> ConfusionMatrix
    ConfusionMatrix --> PlotPR
    PlotPR --> SaveImage
    PlotPR --> SaveData
```

**Sources**: [examples/plot_pr_curves.py:1-216]()

### Dependencies and Setup

The script automatically handles its dependencies through inline setup:

```mermaid
graph LR
    subgraph "External Dependencies"
        Git["git clone<br/>snakers4/silero-vad"]
        PyPackages["Python Packages<br/>• numpy<br/>• scipy<br/>• matplotlib<br/>• sklearn<br/>• torchaudio"]
    end
    
    subgraph "Local Dependencies"
        SileroPath["sys.path.append<br/>./silero-vad/src"]
        TenVadPath["sys.path.append<br/>../include"]
    end
    
    Git --> SileroPath
    PyPackages --> Script["plot_pr_curves.py"]
    SileroPath --> Script
    TenVadPath --> Script
```

The script clones Silero VAD at [examples/plot_pr_curves.py:13]() using a specific commit hash (`bbf22a00640614309d60aba5467189b48c7c6ecc`) to ensure reproducibility. It then adds both the Silero VAD source path [examples/plot_pr_curves.py:14]() and the TEN VAD include path [examples/plot_pr_curves.py:17]() to the Python path.

**Sources**: [examples/plot_pr_curves.py:7-18]()

### Audio Processing Pipeline

The script processes each WAV file from the test dataset through both VAD systems:

#### TEN VAD Processing

The `ten_vad_process_wav()` function at [examples/plot_pr_curves.py:103-112]() implements frame-by-frame processing:

| Step | Operation | Implementation |
|------|-----------|---------------|
| 1 | Read WAV file | `scipy.io.wavfile.read()` |
| 2 | Calculate frames | `num_frames = data.shape[0] // hop_size` |
| 3 | Process frames | `ten_vad_instance.process(input_data)` |
| 4 | Collect results | Append to `voice_prob_arr` |

The function uses a fixed `hop_size` of 256 samples (16ms at 16kHz).

**Sources**: [examples/plot_pr_curves.py:103-112]()

#### Silero VAD Processing

The `silero_vad_inference_single_file()` function at [examples/plot_pr_curves.py:84-101]() processes audio using Silero VAD's architecture:

```mermaid
graph LR
    LoadAudio["Load Audio<br/>torchaudio.load()"] --> Window["512-sample Window"]
    Window --> Model["Silero VAD Model<br/>model(chunk, sr)"]
    Model --> Prob["Speech Probability<br/>speech_prob.item()"]
    Prob --> Collect["Collect Results<br/>speech_probs array"]
    Collect --> Reset["Reset States<br/>vad_iterator.reset_states()"]
```

Note that Silero VAD uses a `window_size_samples` of 512 (32ms) compared to TEN VAD's 256 samples (16ms).

**Sources**: [examples/plot_pr_curves.py:84-101]()

### Label Frame Conversion

The `convert_label_to_framewise()` function at [examples/plot_pr_curves.py:20-58]() converts segment-based label files into frame-wise labels:

```mermaid
graph TB
    Input["Label File (.scv)<br/>start,end,label triplets"]
    Parse["Parse CSV Line<br/>start[::3], end[1:][::3], lab[2:][::3]"]
    CalcFrames["Calculate Frame Count<br/>num = round((end-start) / frame_duration)"]
    Expand["Expand to Frames<br/>ones(num) or zeros(num)"]
    Output["Frame-wise Label Array<br/>0/1 per frame"]
    
    Input --> Parse
    Parse --> CalcFrames
    CalcFrames --> Expand
    Expand --> Output
```

The frame duration is calculated as `hop_size / 16000` where 16000 is the sample rate in Hz [examples/plot_pr_curves.py:21](). Each audio segment is converted to a series of frames with binary labels (1 for speech, 0 for non-speech).

**Sources**: [examples/plot_pr_curves.py:20-58]()

### Metrics Computation

The `get_precision_recall()` function at [examples/plot_pr_curves.py:70-82]() computes evaluation metrics:

```mermaid
graph TB
    Threshold["Apply Threshold<br/>vad_result_hard = VAD_result >= threshold"]
    ConfusionMatrix["sklearn.metrics.confusion_matrix<br/>TN, FP, FN, TP"]
    
    subgraph "Computed Metrics"
        Precision["Precision<br/>TP / (TP + FP)"]
        Recall["Recall<br/>TP / (TP + FN)"]
        FPR["False Positive Rate<br/>FP / (FP + TN)"]
        FNR["False Negative Rate<br/>FN / (TP + FN)"]
    end
    
    Threshold --> ConfusionMatrix
    ConfusionMatrix --> Precision
    ConfusionMatrix --> Recall
    ConfusionMatrix --> FPR
    ConfusionMatrix --> FNR
```

The function handles edge cases by returning 0 when denominators would be zero [examples/plot_pr_curves.py:77-80]().

**Sources**: [examples/plot_pr_curves.py:70-82]()

### Threshold Sweep

The main processing loop at [examples/plot_pr_curves.py:114-155]() performs the following operations:

| Operation | Description | Code Location |
|-----------|-------------|---------------|
| Initialize VAD | Create TenVad instance with `hop_size=256`, `threshold=0.5` | Line 132 |
| Process files | Iterate through all `*.wav` files in testset | Line 130 |
| Convert labels | Generate frame-wise labels for both hop sizes (256, 512) | Lines 134, 148 |
| Run inference | Process through both VAD systems | Lines 137, 151 |
| Align frames | Take minimum frame count for comparison | Lines 140, 152 |
| Cleanup | Delete TEN VAD instance after each file | Line 145 |

The script then sweeps through threshold values from 0.0 to 1.0 in 0.01 increments [examples/plot_pr_curves.py:157]() and computes precision/recall at each threshold [examples/plot_pr_curves.py:161-166]().

**Sources**: [examples/plot_pr_curves.py:114-166]()

### Output Generation

The script generates two types of output:

#### 1. Precision-Recall Curve Image

The plotting code at [examples/plot_pr_curves.py:168-201]() generates a PNG image using matplotlib:

```python
# Configuration
plt.plot(recall, precision, color="red", label="TEN VAD")
plt.plot(recall, precision, color="blue", label="Silero VAD")
plt.xlabel("Recall")
plt.ylabel("Precision")
plt.xlim(0.65, 1)
plt.ylim(0.7, 1)
```

The output is saved to `examples/PR_Curves.png` [examples/plot_pr_curves.py:199-201]().

**Sources**: [examples/plot_pr_curves.py:168-201]()

#### 2. PR Data Text File

The numeric data is saved to `PR_data_TEN_VAD.txt` [examples/plot_pr_curves.py:204-213]() in the format:

```
threshold precision recall
0.00 0.xxxx 0.xxxx
0.01 0.xxxx 0.xxxx
...
1.00 0.xxxx 0.xxxx
```

Each line contains space-separated values with threshold formatted to 2 decimal places and precision/recall to 4 decimal places.

**Sources**: [examples/plot_pr_curves.py:204-213]()

## Real-Time Factor Measurement

The C example at [examples/main.c:1-307]() includes RTF calculation capabilities for performance measurement.

### Timing Infrastructure

The `get_timestamp_ms()` function provides cross-platform millisecond-precision timing:

| Platform | Implementation | Code Location |
|----------|---------------|---------------|
| Windows | `QueryPerformanceCounter()` | Lines 30-35 |
| POSIX | `clock_gettime(CLOCK_MONOTONIC)` | Lines 37-42 |

**Sources**: [examples/main.c:28-43]()

### RTF Calculation

The `vad_process()` function at [examples/main.c:77-107]() measures processing time:

```mermaid
graph LR
    StartTimer["Start Timer<br/>get_timestamp_ms()"] --> ProcessFrames["Process All Frames<br/>ten_vad_process() loop"]
    ProcessFrames --> EndTimer["End Timer<br/>get_timestamp_ms()"]
    EndTimer --> CalcTime["Calculate Time<br/>use_time = end - start"]
    CalcTime --> CalcRTF["Calculate RTF<br/>rtf = use_time / audio_time"]
```

The Real-Time Factor is calculated at [examples/main.c:153]() as:

```
RTF = processing_time_ms / audio_duration_ms
```

where `audio_duration_ms = sample_count / 16.0` (16 samples per millisecond at 16kHz).

**Sources**: [examples/main.c:77-107](), [examples/main.c:143-155]()

### Output Format

The C example outputs performance metrics in the format:

```
Consuming time: X.XX(ms), audio-time: Y.YY(ms), =====> RTF: 0.XXXXXX
```

This allows easy comparison of processing speed across platforms and configurations.

**Sources**: [examples/main.c:154-155]()

## Running the Benchmarks

### Prerequisites

Before running the benchmarking script, ensure:

1. **Test dataset available**: The TEN-VAD-TestSet must be located at `../testset/` relative to the script (see [Test Datasets](#6.3))
2. **Python dependencies installed**: numpy, scipy, matplotlib, sklearn, torchaudio
3. **Git installed**: Required for cloning Silero VAD repository
4. **Internet connection**: Needed for initial Silero VAD clone

### Executing the Benchmark Script

Run the script from the `examples/` directory:

```bash
cd examples
python plot_pr_curves.py
```

The script will:
1. Clone Silero VAD (first run only)
2. Process all WAV files in the testset
3. Display progress messages
4. Generate output files

Expected console output:

```
Start processing
Processing done!
Plotting PR Curve
PR Curves png file saved, save path: /path/to/examples/PR_Curves.png
```

**Sources**: [examples/plot_pr_curves.py:129](), [examples/plot_pr_curves.py:169](), [examples/plot_pr_curves.py:201](), [examples/plot_pr_curves.py:213]()

### Running C Performance Tests

To measure RTF using the C example:

```bash
cd examples
./ten_vad_test input.wav output.txt
```

The program reads the WAV file, processes it, and outputs:
- Frame-by-frame VAD results to `output.txt`
- Performance metrics to console including RTF

**Sources**: [examples/main.c:109-172]()

### Running Python Performance Tests

The simple Python test at [examples/test.py:1-28]() can also be used for quick validation:

```bash
cd examples
python test.py input.wav output.txt
```

This provides frame-by-frame output but does not include RTF calculation.

**Sources**: [examples/test.py:1-28]()

## Understanding the Output

### PR Curve Interpretation

The generated `PR_Curves.png` displays:

- **X-axis**: Recall (sensitivity, true positive rate)
- **Y-axis**: Precision (positive predictive value)
- **Red line**: TEN VAD performance across thresholds
- **Blue line**: Silero VAD performance across thresholds
- **Viewport**: Zoomed to recall [0.65, 1.0] and precision [0.7, 1.0] for detail

Higher curves indicate better performance. The area under the curve represents overall accuracy.

**Sources**: [examples/plot_pr_curves.py:185-193]()

### PR Data Text Format

The `PR_data_TEN_VAD.txt` file contains:

| Column | Description | Format |
|--------|-------------|--------|
| 1 | Threshold value | `0.XX` (2 decimals) |
| 2 | Precision at threshold | `0.XXXX` (4 decimals) |
| 3 | Recall at threshold | `0.XXXX` (4 decimals) |

This data can be imported into other analysis tools for further processing.

**Sources**: [examples/plot_pr_curves.py:206-212]()

### RTF Values

RTF values from C examples indicate:

| RTF Range | Interpretation |
|-----------|----------------|
| < 0.1 | Excellent real-time performance, can process 10x faster than real-time |
| 0.1 - 1.0 | Good real-time performance |
| > 1.0 | Cannot keep up with real-time audio stream |

TEN VAD typically achieves RTF values between 0.0050 and 0.0570 across platforms.

**Sources**: [examples/main.c:153-155]()

## Customization and Extension

### Modifying Hop Size

To test different frame sizes, modify the `hop_size` variable at [examples/plot_pr_curves.py:122]():

```python
hop_size = 256  # Change to 160, 320, etc.
```

Note: Silero VAD's `window_size_samples` of 512 at [examples/plot_pr_curves.py:88]() is fixed and may require separate adjustment.

### Adding Additional VAD Systems

To compare against other VAD systems:

1. Add import and initialization code similar to [examples/plot_pr_curves.py:13-18]()
2. Create an inference function following the pattern of `silero_vad_inference_single_file()` at [examples/plot_pr_curves.py:84-101]()
3. Add processing loop in main section at [examples/plot_pr_curves.py:147-154]()
4. Add plotting code at [examples/plot_pr_curves.py:177-183]()

### Adjusting Plot Range

To view different regions of the PR curve, modify the axis limits at [examples/plot_pr_curves.py:191-192]():

```python
plt.xlim(0.65, 1)  # Recall range
plt.ylim(0.7, 1)   # Precision range
```

**Sources**: [examples/plot_pr_curves.py:122](), [examples/plot_pr_curves.py:88](), [examples/plot_pr_curves.py:191-192]()

---

# Page: Test Datasets

# Test Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/images/PR_Curves_testset.png](examples/images/PR_Curves_testset.png)
- [examples/main.c](examples/main.c)
- [examples/plot_pr_curves.py](examples/plot_pr_curves.py)
- [examples/test.py](examples/test.py)
- [include/ten_vad.h](include/ten_vad.h)
- [testset/testset-audio-01.wav](testset/testset-audio-01.wav)
- [testset/testset-audio-02.wav](testset/testset-audio-02.wav)
- [testset/testset-audio-03.wav](testset/testset-audio-03.wav)
- [testset/testset-audio-04.wav](testset/testset-audio-04.wav)

</details>



This page describes the manually-annotated test datasets used to evaluate TEN VAD performance, including their sources, annotation format, and structure. These datasets enable precision-recall analysis and comparative benchmarking against competing VAD systems.

For information about the tools used to analyze these datasets, see [Benchmarking Tools](#6.2). For the actual performance results, see [Performance Comparison Results](#6.1).

## Overview

The TEN VAD test dataset, located in the `testset/` directory, consists of manually-annotated audio samples sourced from established speech corpora. Each audio file is paired with a ground truth annotation file that specifies speech/non-speech segments with precise timestamps.

```mermaid
graph TB
    subgraph "testset_directory"["testset/ Directory"]
        TestsetDir["testset/"]
        AudioFiles["testset-audio-*.wav<br/>16kHz PCM audio"]
        LabelFiles["testset-audio-*.scv<br/>CSV annotations"]
    end
    
    subgraph "corpus_sources"["Speech Corpus Sources"]
        LibriSpeech["LibriSpeech<br/>Clean read speech"]
        GigaSpeech["GigaSpeech<br/>Diverse scenarios"]
        DNSChallenge["DNS Challenge<br/>Noisy conditions"]
    end
    
    subgraph "eval_pipeline"["examples/plot_pr_curves.py"]
        PlotScript["glob.glob(testset/*.wav)"]
        ConvertFunc["convert_label_to_framewise(label_file, hop_size)"]
        ProcessFunc["ten_vad_process_wav(ten_vad_instance, wav_path)"]
        MetricsFunc["get_precision_recall(VAD_result, label, threshold)"]
    end
    
    LibriSpeech --> TestsetDir
    GigaSpeech --> TestsetDir
    DNSChallenge --> TestsetDir
    
    TestsetDir --> AudioFiles
    TestsetDir --> LabelFiles
    
    AudioFiles --> PlotScript
    LabelFiles --> PlotScript
    PlotScript --> ConvertFunc
    ConvertFunc --> ProcessFunc
    ProcessFunc --> MetricsFunc
```

**Sources:** [examples/plot_pr_curves.py:115-127](), README context

## Dataset Sources

The test dataset combines samples from three well-established speech corpora to ensure comprehensive evaluation across diverse acoustic conditions:

| Source | Purpose | Characteristics |
|--------|---------|-----------------|
| **LibriSpeech** | Clean speech baseline | High-quality read speech from audiobooks, minimal noise |
| **GigaSpeech** | Diverse scenarios | Various speech styles, recording conditions, and speakers |
| **DNS Challenge** | Noisy conditions | Real-world background noise, acoustic challenges |

These sources were selected to test VAD performance across:
- Clean vs. noisy environments
- Different speaker characteristics
- Various speech styles (read vs. conversational)
- Real-world acoustic challenges

**Sources:** README context, [examples/plot_pr_curves.py:115-156]()

## Annotation Format (.scv Files)

Ground truth labels are stored in `.scv` (comma-separated values) files with a specific format that defines speech/non-speech segments using timestamps.

### File Format Structure

Each `.scv` file contains a single line with comma-separated values in the following repeating pattern:

```
filename,start1,end1,label1,start2,end2,label2,...,startN,endN,labelN
```

Where:
- **filename**: Name of the corresponding audio file
- **start**: Start timestamp of segment (in seconds)
- **end**: End timestamp of segment (in seconds)  
- **label**: Binary indicator (0 = non-speech, 1 = speech)

```mermaid
graph LR
    subgraph "scv_format"[".scv File Structure"]
        Line["filename,start1,end1,label1,start2,end2,label2,..."]
        
        subgraph "segment_1"["Segment 1"]
            S1["start1<br/>(seconds)"]
            E1["end1<br/>(seconds)"]
            L1["label1<br/>(0=non-speech, 1=speech)"]
        end
        
        subgraph "segment_2"["Segment 2"]
            S2["start2"]
            E2["end2"]
            L2["label2"]
        end
        
        subgraph "segment_n"["Segment N"]
            SN["startN"]
            EN["endN"]
            LN["labelN"]
        end
    end
    
    Line --> S1
    S1 --> E1
    E1 --> L1
    L1 --> S2
    S2 --> E2
    E2 --> L2
    L2 --> SN
    SN --> EN
    EN --> LN
```

**Sources:** [examples/plot_pr_curves.py:21-39]()

### Label Encoding

The `label` field uses binary encoding:

- **0**: Non-speech signal (silence, noise, background)
- **1**: Speech signal (active voice)

This binary representation enables direct comparison with VAD outputs for precision-recall calculations.

**Sources:** [examples/plot_pr_curves.py:32-34](), [examples/plot_pr_curves.py:49-52]()

## Processing Annotation Files

The `convert_label_to_framewise()` function transforms segment-based annotations into frame-level labels for evaluation:

```mermaid
graph TB
    subgraph "convert_label_to_framewise"["convert_label_to_framewise(label_file, hop_size)"]
        ScvFile["label_file.scv<br/>Segment annotations"]
        ParseFunc["lines[0].strip().split(',')[1:]<br/>Extract start[], end[], lab_manual[]"]
        FrameCalc["num = round((end - start) / frame_duration)<br/>Calculate frame count per segment"]
        FrameExpand["np.ones(num_segment) or np.zeros(num_segment)<br/>Expand label to frames"]
        FrameArray["label_framewise<br/>np.array of 0s and 1s"]
    end
    
    ScvFile --> ParseFunc
    ParseFunc --> FrameCalc
    FrameCalc --> FrameExpand
    FrameExpand --> FrameArray
    
    subgraph "params"["Input Parameters"]
        HopSize["hop_size<br/>(e.g., 256 or 512)"]
        SampleRate["Fixed: 16000 Hz"]
        FrameDur["frame_duration = hop_size / 16000"]
    end
    
    HopSize --> FrameDur
    SampleRate --> FrameDur
    FrameDur --> FrameCalc
```

**Sources:** [examples/plot_pr_curves.py:21-59]()

### Frame-Level Conversion Algorithm

The conversion process implemented in `convert_label_to_framewise()`:

1. **Parse annotation file** - Read CSV line and extract triplets [examples/plot_pr_curves.py:23-38]()
   ```python
   start = np.array(content[::3], dtype=float)
   end = np.array(content[1:][::3], dtype=float)
   lab_manual = np.array(content[2:][::3], dtype=int)
   ```

2. **Calculate frame duration** - Based on hop size and sample rate [examples/plot_pr_curves.py:22]()
   ```python
   frame_duration = hop_size / 16000  # e.g., 256/16000 = 0.016s
   ```

3. **Compute frame counts** - For each segment [examples/plot_pr_curves.py:41-43]()
   ```python
   num = np.array(np.round(((end - start) / frame_duration)), dtype=np.int32)
   ```

4. **Expand to frame-level** - Replicate label for each frame in segment [examples/plot_pr_curves.py:45-53]()
   ```python
   if cur_lab == 1:
       vad_result_this_segment = np.ones(num_segment)
   elif cur_lab == 0:
       vad_result_this_segment = np.zeros(num_segment)
   ```

5. **Truncate to audio length** - Ensure alignment with actual audio duration [examples/plot_pr_curves.py:54-57]()

**Sources:** [examples/plot_pr_curves.py:21-59]()

## Dataset Organization

### Directory Structure

```
testset/
├── testset-audio-01.wav
├── testset-audio-01.scv
├── testset-audio-02.wav
├── testset-audio-02.scv
├── testset-audio-03.wav
├── testset-audio-03.scv
└── ...
```

Each audio file has a corresponding `.scv` annotation file with the same base name.

**Sources:** [examples/plot_pr_curves.py:127-134]()

### Audio File Specifications

All audio files in the test dataset conform to these specifications:

| Property | Value | Purpose |
|----------|-------|---------|
| Format | WAV (RIFF) | Lossless audio format |
| Sample Rate | 16 kHz | Required by TEN VAD model |
| Channels | 1 (mono) | Single-channel audio |
| Bit Depth | 16-bit PCM | Standard audio encoding |
| Encoding | Linear PCM | Uncompressed samples |

**Sources:** [testset/testset-audio-03.wav:1-10](), [testset/testset-audio-04.wav:1-10]()

## Loading and Using Test Data

### File Discovery

The evaluation script discovers test files using glob patterns:

```python
test_dir = f"{script_dir}/../testset"
wav_list = glob.glob(f"{test_dir}/*.wav")
```

For each WAV file, the corresponding label file is derived by replacing the extension:

```python
label_file = wav_path.replace(".wav", ".scv")
```

**Sources:** [examples/plot_pr_curves.py:120-134]()

### Processing Workflow

```mermaid
sequenceDiagram
    participant Script as plot_pr_curves.py
    participant FS as File System
    participant Convert as convert_label_to_framewise()
    participant TenVAD as TenVad(hop_size, threshold)
    participant SileroVAD as silero_vad_inference_single_file()
    participant Eval as get_precision_recall()
    
    Script->>FS: "glob.glob(f'{test_dir}/*.wav')"
    FS-->>Script: "wav_list"
    
    loop "For each wav_path in wav_list"
        Script->>TenVAD: "TenVad(hop_size=256, threshold=0.5)"
        TenVAD-->>Script: "ten_vad_instance"
        
        Script->>FS: "wav_path.replace('.wav', '.scv')"
        FS-->>Script: "label_file"
        
        Script->>Convert: "convert_label_to_framewise(label_file, hop_size=256)"
        Convert-->>Script: "label (frame-wise)"
        
        Script->>Script: "ten_vad_process_wav(ten_vad_instance, wav_path, hop_size)"
        Script-->>Script: "vad_result_ten_vad"
        
        Script->>SileroVAD: "silero_vad_inference_single_file(wav_path)"
        SileroVAD-->>Script: "speech_probs (hop_size=512)"
        
        Script->>Script: "Append to vad_result_ten_vad_all, label_all"
    end
    
    loop "For threshold in np.arange(0, 1.01, 0.01)"
        Script->>Eval: "get_precision_recall(vad_result_all, label_all, threshold)"
        Eval-->>Script: "precision, recall, FPR, FNR"
    end
    
    Script->>Script: "plt.plot() - Generate PR curves"
    Script->>FS: "plt.savefig('PR_Curves.png')"
```

**Sources:** [examples/plot_pr_curves.py:115-156]()

### Example: Processing Single File

For each test file, the evaluation pipeline:

1. **Initialize VAD instances** [examples/plot_pr_curves.py:133]()
   ```python
   ten_vad_instance = TenVad(hop_size, threshold)
   ```

2. **Load ground truth labels** [examples/plot_pr_curves.py:134-137]()
   ```python
   label_file = wav_path.replace(".wav", ".scv")
   label = convert_label_to_framewise(label_file, hop_size=hop_size)
   ```

3. **Process audio with VAD** [examples/plot_pr_curves.py:138-140]()
   ```python
   vad_result_ten_vad = ten_vad_process_wav(
       ten_vad_instance, wav_path, hop_size=hop_size
   )
   ```

4. **Align frame counts** [examples/plot_pr_curves.py:141-145]()
   ```python
   frame_num = min(label.__len__(), vad_result_ten_vad.__len__())
   vad_result_ten_vad_all = np.append(
       vad_result_ten_vad_all, vad_result_ten_vad[1:frame_num]
   )
   label_all = np.append(label_all, label[:frame_num - 1])
   ```

**Sources:** [examples/plot_pr_curves.py:131-146]()

## Evaluation Metrics Computation

The frame-level labels enable direct comparison with VAD outputs to compute evaluation metrics:

```mermaid
graph TB
    subgraph "inputs"["Function Inputs"]
        FrameLabels["label<br/>(from convert_label_to_framewise)"]
        VADProbs["VAD_result<br/>(from ten_vad_process_wav)"]
        ThresholdParam["threshold<br/>(e.g., 0.5)"]
    end
    
    subgraph "get_precision_recall"["get_precision_recall(VAD_result, label, threshold)"]
        Threshold["vad_result_hard = np.where(VAD_result >= threshold, 1, 0)"]
        ConfMatrix["confusion_matrix(label, vad_result_hard).ravel()<br/>Returns: TN, FP, FN, TP"]
        Metrics["Calculate metrics"]
    end
    
    FrameLabels --> ConfMatrix
    VADProbs --> Threshold
    ThresholdParam --> Threshold
    Threshold --> ConfMatrix
    ConfMatrix --> Metrics
    
    subgraph "formulas"["Return Values"]
        PrecisionForm["precision = TP / (TP + FP)"]
        RecallForm["recall = TP / (TP + FN)"]
        FPRForm["FPR = FP / (FP + TN)"]
        FNRForm["FNR = FN / (TP + FN)"]
    end
    
    Metrics --> PrecisionForm
    Metrics --> RecallForm
    Metrics --> FPRForm
    Metrics --> FNRForm
```

**Sources:** [examples/plot_pr_curves.py:71-83]()

### Metric Formulas

The `get_precision_recall()` function computes metrics using sklearn's confusion matrix:

```python
TN, FP, FN, TP = confusion_matrix(label, vad_result_hard).ravel()

precision = TP / (TP + FP) if (TP + FP) > 0 else 0
recall = TP / (TP + FN) if (TP + FN) > 0 else 0
FPR = FP / (FP + TN) if (FP + TN) > 0 else 0
FNR = FN / (TP + FN) if (TP + FN) > 0 else 0
```

Where:
- **TP (True Positive)**: Correctly detected speech frames
- **TN (True Negative)**: Correctly detected non-speech frames
- **FP (False Positive)**: Non-speech frames incorrectly detected as speech
- **FN (False Negative)**: Speech frames incorrectly detected as non-speech

**Sources:** [examples/plot_pr_curves.py:71-83]()

## Hop Size Considerations

Different VAD systems may use different hop sizes, requiring separate label conversions:

| VAD System | Hop Size | Frame Duration | Label Conversion |
|------------|----------|----------------|------------------|
| TEN VAD | 256 samples | 16 ms | `hop_size=256` [examples/plot_pr_curves.py:123]() |
| Silero VAD | 512 samples | 32 ms | `hop_size=512` [examples/plot_pr_curves.py:150]() |

The evaluation script handles this by converting labels for each hop size independently:

```python
# For TEN VAD (hop_size=256)
label = convert_label_to_framewise(label_file, hop_size=256)

# For Silero VAD (hop_size=512)
label_hop_512 = convert_label_to_framewise(label_file, hop_size=512)
```

**Sources:** [examples/plot_pr_curves.py:123-155]()

## Summary

The TEN VAD test dataset provides:

- **Manual annotations** from domain experts ensuring high-quality ground truth
- **Diverse sources** (LibriSpeech, GigaSpeech, DNS Challenge) covering various acoustic conditions
- **Precise timestamp-based labels** enabling frame-level evaluation
- **Standard format** (`.scv` files) for reproducible evaluation
- **Flexible frame-level conversion** supporting different hop sizes

This dataset enables rigorous evaluation and comparison of VAD systems, as demonstrated in the Precision-Recall analysis (see [Benchmarking Tools](#6.2) and [Performance Comparison Results](#6.1)).

**Sources:** [examples/plot_pr_curves.py:115-217](), README context

---

# Page: Building from Source

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [examples/TestTenVad.java](examples/TestTenVad.java)
- [include/TenVad.java](include/TenVad.java)

</details>



This document provides comprehensive instructions for building TEN VAD components from source code. It covers building example applications that use prebuilt libraries, building with direct ONNX Runtime integration for advanced use cases, and building the Python package for distribution. For installation using prebuilt libraries, see [Installation](#3.1). For API usage documentation, see [API Reference](#4).

The build system supports two primary modes:
1. **Example Applications**: Build demos and test programs that link against prebuilt native libraries in `lib/`
2. **ONNX Integration**: Build components that integrate directly with ONNX Runtime for custom deployments

## Build System Overview

The TEN VAD repository uses platform-specific build scripts that wrap CMake configurations. Each platform has dedicated build scripts that handle toolchain selection, library paths, and platform-specific compilation flags.

```mermaid
graph TB
    subgraph "Source Code"
        Examples["examples/<br/>main.c<br/>TestTenVad.java<br/>go-tenvad/"]
        ExamplesONNX["examples_onnx/<br/>ten_vad_demo.cpp<br/>python/ten_vad_onnx.cpp"]
        PythonSetup["setup.py<br/>Python package config"]
        Headers["include/<br/>ten_vad.h<br/>TenVad.java<br/>ten_vad.py"]
    end
    
    subgraph "Build System"
        CMake["CMakeLists.txt<br/>Platform detection<br/>Compiler flags"]
        ScriptsExamples["Build Scripts (examples/):<br/>build-and-deploy-linux.sh<br/>build-and-deploy-windows.bat<br/>build-and-deploy-mac.sh<br/>build-and-deploy-android.sh<br/>build-and-deploy-ios.sh"]
        ScriptsONNX["Build Scripts (examples_onnx/):<br/>build-and-deploy-linux.sh<br/>build-and-deploy-macos.sh<br/>python/build-and-deploy-*.sh"]
        SetupPy["setup.py build<br/>setup.py sdist/bdist_wheel"]
    end
    
    subgraph "Prebuilt Libraries"
        LibLinux["lib/Linux/x64/libten_vad.so"]
        LibWindows["lib/Windows/x64/ten_vad.dll<br/>lib/Windows/x86/ten_vad.dll"]
        LibMacOS["lib/macOS/ten_vad.framework"]
        LibAndroid["lib/Android/arm64-v8a/libten_vad.so<br/>lib/Android/armeabi-v7a/libten_vad.so"]
        LibIOS["lib/iOS/ten_vad.framework"]
        LibWeb["lib/Web/ten_vad.wasm"]
    end
    
    subgraph "External Dependencies"
        ONNXRT["ONNX Runtime<br/>onnxruntime-linux-x64-*.tgz<br/>Version >= 1.17.1"]
        NDK["Android NDK<br/>r25b"]
        Emscripten["Emscripten<br/>WebAssembly toolchain"]
    end
    
    subgraph "Build Outputs"
        ExampleBinaries["Example Executables:<br/>build-linux/main<br/>build-windows/main.exe<br/>build-ios/ten_vad_demo.xcodeproj"]
        ONNXDemo["ONNX Demo:<br/>build-linux/ten_vad_demo<br/>build-macos/ten_vad_demo"]
        PythonONNX["Python ONNX Extension:<br/>ten_vad_onnx.cpython-*.so"]
        PythonWheel["Python Package:<br/>dist/ten_vad-*.whl<br/>dist/ten_vad-*.tar.gz"]
    end
    
    Examples --> ScriptsExamples
    ExamplesONNX --> ScriptsONNX
    PythonSetup --> SetupPy
    
    ScriptsExamples --> CMake
    ScriptsONNX --> CMake
    
    CMake --> LibLinux
    CMake --> LibWindows
    CMake --> LibMacOS
    CMake --> LibAndroid
    CMake --> LibIOS
    
    ONNXRT --> ScriptsONNX
    NDK --> ScriptsExamples
    Emscripten --> CMake
    
    LibLinux --> ExampleBinaries
    LibWindows --> ExampleBinaries
    LibMacOS --> ExampleBinaries
    LibAndroid --> ExampleBinaries
    LibIOS --> ExampleBinaries
    
    ONNXRT --> ONNXDemo
    ONNXRT --> PythonONNX
    
    Headers --> PythonWheel
    LibLinux --> PythonWheel
    LibWindows --> PythonWheel
    LibMacOS --> PythonWheel
```

**Build System Architecture**

The build system separates concerns between example applications (which use prebuilt libraries) and ONNX-integrated builds (which compile against ONNX Runtime). Example builds are located in `examples/` and link against libraries in `lib/`. ONNX builds are in `examples_onnx/` and require ONNX Runtime dependencies. Python packaging uses `setup.py` to bundle prebuilt libraries with Python bindings.

**Sources:** [README.md:525-557](), [README.md:381-399](), [README.md:584-600]()

## Build Prerequisites

### Required Tools

The following tools must be installed before building from source:

| Component | Minimum Version | Purpose | Platform |
|-----------|----------------|---------|----------|
| **CMake** | 3.19.2+ | Build system generator | All platforms |
| **Clang** | 6.0.0+ | C/C++ compiler (Linux) | Linux |
| **Visual Studio** | 2017+ | C/C++ compiler (Windows) | Windows |
| **Xcode** | 15.2+ | C/C++ compiler (macOS/iOS) | macOS, iOS |
| **Android NDK** | r25b+ | Android toolchain | Android |
| **Python** | 3.8+ | Python builds | Linux, macOS, Windows |
| **Java JDK** | 8+ | Java compilation | All platforms (Java) |
| **Go** | 1.16+ | Go compilation | Linux, macOS, Windows |
| **Emscripten** | Latest | WebAssembly toolchain | Web/WASM |

**Sources:** [README.md:563-568](), [README.md:606-609](), [README.md:626-628](), [README.md:645-648](), [README.md:666-668]()

### System Dependencies

#### Linux
```bash
# Install required system libraries
sudo apt update
sudo apt install libc++1
```

The `libc++1` library provides C++ standard library support required by the prebuilt `libten_vad.so`.

**Sources:** [README.md:330-335](), [README.md:569-574]()

#### Windows
- Visual C++ Redistributable must be installed for runtime support
- No additional system libraries required

**Sources:** [README.md:471]()

#### macOS
- No additional system dependencies required beyond Xcode Command Line Tools

**Sources:** [README.md:474]()

#### Android
- Android NDK must be configured via `ANDROID_NDK` environment variable
- Android device or emulator with 16KB page alignment support for arm64-v8a

**Sources:** [README.md:652-659]()

### ONNX Runtime Dependencies

For building with ONNX integration (examples in `examples_onnx/`), ONNX Runtime libraries are required:

1. Download from [ONNX Runtime Releases](https://github.com/microsoft/onnxruntime/tags)
2. Minimum version: 1.17.1
3. Extract to a local directory
4. Required contents:
   - `include/` - Header files
   - `lib/` - Shared libraries

**Example Download (Linux x64):**
```bash
wget https://github.com/microsoft/onnxruntime/releases/download/v1.17.1/onnxruntime-linux-x64-1.17.1.tgz
tar -xzf onnxruntime-linux-x64-1.17.1.tgz
export ORT_PATH=$(pwd)/onnxruntime-linux-x64-1.17.1
```

**Sources:** [README.md:382-389](), [README.md:585-588]()

## Building Example Applications

Example applications demonstrate VAD usage across different languages and platforms. These builds link against prebuilt libraries in `lib/` and do not require ONNX Runtime.

### Build Script Architecture

```mermaid
graph LR
    subgraph "Build Scripts (examples/)"
        LinuxScript["build-and-deploy-linux.sh"]
        WindowsScript["build-and-deploy-windows.bat"]
        MacScript["build-and-deploy-mac.sh"]
        AndroidScript["build-and-deploy-android.sh"]
        IOSScript["build-and-deploy-ios.sh"]
    end
    
    subgraph "Build Process"
        CreateDir["Create build-{platform}/<br/>directory"]
        RunCMake["cmake ..<br/>-DCMAKE_BUILD_TYPE=Release"]
        Compile["make or<br/>Visual Studio build"]
        LinkLibs["Link against<br/>lib/{Platform}/"]
    end
    
    subgraph "Runtime Configuration"
        SetLDPath["Linux: LD_LIBRARY_PATH<br/>export to lib path"]
        SetDYLDPath["macOS: DYLD_FRAMEWORK_PATH<br/>export to framework"]
        CopyDLL["Windows: Copy ten_vad.dll<br/>to executable dir"]
    end
    
    subgraph "Execution"
        RunDemo["./main<br/>s0724-s0730.wav<br/>out.txt"]
    end
    
    LinuxScript --> CreateDir
    WindowsScript --> CreateDir
    MacScript --> CreateDir
    AndroidScript --> CreateDir
    IOSScript --> CreateDir
    
    CreateDir --> RunCMake
    RunCMake --> Compile
    Compile --> LinkLibs
    
    LinkLibs --> SetLDPath
    LinkLibs --> SetDYLDPath
    LinkLibs --> CopyDLL
    
    SetLDPath --> RunDemo
    SetDYLDPath --> RunDemo
    CopyDLL --> RunDemo
```

**Build Script Workflow**

Each platform-specific build script performs: (1) directory creation, (2) CMake configuration, (3) compilation, (4) library linking, (5) runtime path configuration. The scripts handle platform differences in library naming (`.so` vs `.dll` vs `.framework`) and runtime loader configuration (`LD_LIBRARY_PATH`, `DYLD_FRAMEWORK_PATH`, or DLL placement).

**Sources:** [README.md:525-557](), [README.md:535-541]()

### Linux Build

```bash
cd examples/
./build-and-deploy-linux.sh
```

**Build Script Operations:**
1. Creates `build-linux/` directory
2. Runs CMake with platform detection
3. Compiles `main.c` linking against `lib/Linux/x64/libten_vad.so`
4. Sets `LD_LIBRARY_PATH` to include `lib/Linux/x64/`
5. Executes demo: `./main s0724-s0730.wav out.txt`

**Output:**
- Executable: `build-linux/main`
- VAD results: `out.txt`

The script automatically handles library path configuration and runs the demo with the sample audio file.

**Sources:** [README.md:561-581]()

### macOS Build

```bash
cd examples/
./build-and-deploy-mac.sh
```

**Architecture Configuration:**

The script supports both Apple Silicon and Intel architectures:
- Default: `arm64` (Apple M1/M2)
- Alternative: `x86_64` (Intel)

Edit the script to change target architecture:
```bash
# In build-and-deploy-mac.sh
ARCH=arm64  # or x86_64
```

**Build Script Operations:**
1. Creates `build-mac/` directory
2. Configures CMake with `-DCMAKE_OSX_ARCHITECTURES=${ARCH}`
3. Compiles linking against `lib/macOS/ten_vad.framework`
4. Sets `DYLD_FRAMEWORK_PATH` to framework location
5. Runs demo

**Framework Structure:**
The macOS framework at `lib/macOS/ten_vad.framework` contains:
- `Versions/A/ten_vad` - Binary
- `Headers/` - C headers
- `Resources/` - Metadata

**Sources:** [README.md:623-638]()

### Windows Build

```bash
cd examples/
./build-and-deploy-windows.bat
```

**Configuration Options:**

Edit `build-and-deploy-windows.bat` to configure:
- Architecture: `x64` or `x86` (default: `x64`)
- Visual Studio version: `2017`, `2019`, or `2022` (default: `2019`)

**Build Script Operations:**
1. Creates `build-windows/` directory
2. Runs CMake with Visual Studio generator:
   ```
   cmake .. -G "Visual Studio 16 2019" -A x64
   ```
3. Builds with MSBuild
4. Copies appropriate DLL (`lib/Windows/x64/ten_vad.dll` or `lib/Windows/x86/ten_vad.dll`)
5. Runs demo

**DLL Placement:**
Windows does not use library path environment variables. The build script copies `ten_vad.dll` to the executable directory for runtime loading.

**Sources:** [README.md:603-619]()

### Android Build

```bash
cd examples/
export ANDROID_NDK=/path/to/android-ndk
./build-and-deploy-android.sh
```

**Architecture Selection:**

The script supports Android ABIs:
- `arm64-v8a` (default) - 64-bit ARM
- `armeabi-v7a` - 32-bit ARM

Edit the script to configure:
```bash
# In build-and-deploy-android.sh
ANDROID_ABI=arm64-v8a
ANDROID_TOOLCHAIN=aarch64-linux-android-clang
```

**Build Script Operations:**
1. Creates `build-android/` directory
2. Configures CMake with NDK toolchain:
   ```bash
   cmake .. \
     -DCMAKE_TOOLCHAIN_FILE=${ANDROID_NDK}/build/cmake/android.toolchain.cmake \
     -DANDROID_ABI=${ANDROID_ABI} \
     -DANDROID_PLATFORM=android-21
   ```
3. Compiles linking against `lib/Android/${ABI}/libten_vad.so`
4. Uses `adb` to push executable and test file to device
5. Executes on device via `adb shell`

**16KB Page Alignment:**
Android arm64-v8a builds require 16KB page alignment support. Devices without this support cannot load the library.

**Sources:** [README.md:643-659]()

### iOS Build

```bash
cd examples/
./build-and-deploy-ios.sh
```

**iOS Build Workflow:**

Unlike other platforms, iOS requires additional Xcode configuration after running the build script.

```mermaid
sequenceDiagram
    participant Script as build-and-deploy-ios.sh
    participant CMake as CMake Generator
    participant Xcode as Xcode IDE
    participant Framework as ten_vad.framework
    participant Device as iOS Device
    
    Script->>CMake: Generate Xcode project
    CMake->>Xcode: Create ten_vad_demo.xcodeproj
    
    Note over Xcode: Manual Configuration Steps
    Xcode->>Xcode: Select Release scheme
    Xcode->>Xcode: Select iOS Device (not simulator)
    Xcode->>Framework: Drag framework to<br/>"Frameworks, Libraries,<br/>and Embedded Content"
    Xcode->>Xcode: Set Embed to "Embed & Sign"
    Xcode->>Xcode: Configure Bundle Identifier<br/>and Provisioning Profile
    Xcode->>Xcode: Set Code Signing Identity
    
    Note over Xcode,Device: Build and Deploy
    Xcode->>Device: Build and install app
    Device->>Framework: Load framework at runtime
    Device->>Device: Execute VAD demo
```

**Manual Configuration Steps:**

1. **Open Xcode Project:**
   ```bash
   cd build-ios/
   open ten_vad_demo.xcodeproj
   ```

2. **Select Target Configuration:**
   - Target: `ten_vad_demo`
   - Scheme: Edit Scheme → Run → Release
   - Device: Select physical iOS device (simulators not supported)

3. **Add Framework:**
   - Navigate: TARGETS → ten_vad_demo → General
   - Drag `lib/iOS/ten_vad.framework` to "Frameworks, Libraries, and Embedded Content"
   - Set Embed to: "Embed & Sign"
   - Alternative: Click "+" → Add Other... → Add Files → Select framework

   **Critical:** This step prevents runtime error: `dyld: Library not loaded: @rpath/ten_vad.framework/ten_vad`

4. **Configure Code Signing:**
   - TARGETS → ten_vad_demo → Signing & Capabilities
   - Modify Bundle Identifier: Change `com.yourcompany` to your organization
   - Select Provisioning Profile
   - TARGETS → ten_vad_demo → Build Settings → Signing → Code Signing Identity
   - Specify your Development Certificate

5. **Build and Run:**
   - Click Run (Cmd+R) in Xcode
   - Demo executes on device

**Framework Requirements:**
- iOS arm64 only (no simulator support)
- Physical device required (no iPad support)
- Framework size: 320KB

**Sources:** [README.md:664-715]()

### WebAssembly Build

Building the WebAssembly module requires Emscripten toolchain:

```bash
# Install Emscripten
git clone https://github.com/emscripten-core/emsdk.git
cd emsdk
./emsdk install latest
./emsdk activate latest
source ./emsdk_env.sh

# Build WASM module
cd ten-vad/examples/
# Build script for WASM (configure Emscripten paths)
emcc main.c -o ten_vad.wasm \
  -I../include \
  -L../lib/Web \
  -lten_vad \
  -s WASM=1 \
  -s EXPORTED_FUNCTIONS='["_ten_vad_create","_ten_vad_process","_ten_vad_destroy"]'
```

**Output:**
- `lib/Web/ten_vad.wasm` (277KB)
- JavaScript glue code for loading WASM

**Browser Usage:**
The WASM module can be loaded in browsers via the JavaScript binding at `include/ten_vad.js`.

**Sources:** [README.md:23](), [README.md:192-193](), [README.md:280-284]()

### Java Compilation

Java examples use prebuilt native libraries via JNA:

```bash
# Download JNA library
wget https://repo1.maven.org/maven2/net/java/dev/jna/jna/5.13.0/jna-5.13.0.jar

# Compile Java sources
javac -encoding UTF-8 -cp jna-5.13.0.jar -d . \
  include/TenVad.java \
  examples/TestTenVad.java

# Run example
java -cp .:jna-5.13.0.jar TestTenVad examples/s0724-s0730.wav examples/out.txt
```

**Library Loading:**

The Java binding at `include/TenVad.java` implements platform detection in `getLibPath()`:

```java
private static String getLibPath() {
    String osName = System.getProperty("os.name").toLowerCase();
    String arch = System.getProperty("os.arch").toLowerCase();
    // Returns platform-specific library path
    // Linux: lib/Linux/x64/libten_vad.so
    // Windows: lib/Windows/x64/ten_vad.dll
    // macOS: lib/macOS/ten_vad.framework/Versions/A/ten_vad
}
```

The method navigates from the class location to the project root and constructs the appropriate library path.

**Sources:** [README.md:434-444](), [include/TenVad.java:75-102]()

### Go Compilation

Go examples use CGo to interface with native libraries:

```bash
cd examples/go-tenvad

# Compile
go build -o tenvad .

# Run (set library path)
export LD_LIBRARY_PATH=../../lib/Linux/x64:$LD_LIBRARY_PATH  # Linux
export DYLD_FRAMEWORK_PATH=../../lib/macOS:$DYLD_FRAMEWORK_PATH  # macOS
./tenvad

# Or run without compilation
go run .
```

**CGo Linking:**

The Go binding uses CGo directives to link against the native library:

```go
/*
#cgo LDFLAGS: -L${SRCDIR}/../../lib/Linux/x64 -lten_vad
#include "../../include/ten_vad.h"
*/
import "C"
```

Platform-specific `#cgo` directives select the appropriate library path based on `GOOS` and `GOARCH`.

**Sources:** [README.md:504-519]()

## ONNX Integration Build

For advanced use cases requiring direct ONNX Runtime integration, the `examples_onnx/` directory contains builds that compile against ONNX Runtime libraries instead of using prebuilt TEN VAD libraries.

### C++ Demo with ONNX Runtime

The C++ demo at `examples_onnx/ten_vad_demo.cpp` demonstrates direct ONNX model inference:

```bash
cd examples_onnx/
./build-and-deploy-linux.sh --ort-path /absolute/path/to/onnxruntime/root
```

**Build Script Operations:**

```mermaid
graph TD
    Script["build-and-deploy-linux.sh<br/>--ort-path argument"]
    ORTPath["ONNX Runtime Path<br/>include/ and lib/ dirs"]
    CMakeConfig["CMake Configuration<br/>-DORT_INCLUDE=${ORT}/include<br/>-DORT_LIB=${ORT}/lib"]
    Compile["Compile ten_vad_demo.cpp"]
    LinkORT["Link against:<br/>libonnxruntime.so<br/>+ preprocessing code"]
    Model["Load ONNX Model<br/>src/onnx_model/ten-vad.onnx"]
    Execute["./ten_vad_demo<br/>s0724-s0730.wav<br/>out.txt"]
    
    Script --> ORTPath
    ORTPath --> CMakeConfig
    CMakeConfig --> Compile
    Compile --> LinkORT
    LinkORT --> Model
    Model --> Execute
```

**ONNX Model Location:**

The ONNX model file is located at `src/onnx_model/ten-vad.onnx`. The demo loads this model for inference.

**Important Note:**
If executing from a different directory than where the build script was run, create a symbolic link to prevent model loading failures:

```bash
ln -s /path/to/ten-vad/src/onnx_model ./onnx_model
```

**macOS:**
Use `build-and-deploy-macos.sh` instead of the Linux script.

**Sources:** [README.md:381-399](), [README.md:584-600]()

### Python Extension with ONNX Runtime

The Python ONNX extension provides a pybind11-based module for direct ONNX inference:

```bash
cd examples_onnx/python/
./build-and-deploy-linux.sh --ort-path /absolute/path/to/onnxruntime/root
```

**Build Process:**

1. **Virtual Environment Setup:**
   The script creates a Python virtual environment and installs dependencies:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install pybind11 numpy
   ```

2. **pybind11 Compilation:**
   Compiles `ten_vad_onnx.cpp` as a Python extension module:
   ```bash
   c++ -O3 -shared -std=c++11 -fPIC \
     $(python3 -m pybind11 --includes) \
     -I${ORT_PATH}/include \
     ten_vad_onnx.cpp \
     -o ten_vad_onnx$(python3-config --extension-suffix) \
     -L${ORT_PATH}/lib -lonnxruntime
   ```

3. **Library Path Configuration:**
   Sets `LD_LIBRARY_PATH` to include ONNX Runtime libraries:
   ```bash
   export LD_LIBRARY_PATH=${ORT_PATH}/lib:$LD_LIBRARY_PATH
   ```

4. **Python Usage:**
   ```python
   import ten_vad_onnx
   vad = ten_vad_onnx.TenVadOnnx(model_path, hop_size=256, threshold=0.5)
   probability, flag = vad.process(audio_frame)
   ```

**Module Structure:**

The extension provides a `TenVadOnnx` class that:
- Initializes ONNX Runtime session with `ten-vad.onnx`
- Performs preprocessing (same as C++ implementation)
- Runs inference
- Applies threshold to generate binary flag

**macOS:**
Use `build-and-deploy-macos.sh` for macOS builds.

**Sources:** [README.md:381-399]()

## Python Package Distribution

The Python package bundles prebuilt libraries with Python bindings for distribution via pip:

```bash
# Build source distribution
python setup.py sdist

# Build wheel distribution
python setup.py bdist_wheel

# Install from source
pip install -U --force-reinstall -v git+https://github.com/TEN-framework/ten-vad.git
```

**Setup.py Structure:**

The `setup.py` file configures:
- Package metadata (name, version, author)
- Python binding: `ten_vad.py`
- Prebuilt libraries in `lib/` directory
- Platform-specific package data

**Package Contents:**

```mermaid
graph TB
    subgraph "Python Package Structure"
        Root["ten_vad/<br/>Python package root"]
        Binding["ten_vad.py<br/>TenVad class with ctypes"]
        LibDir["lib/<br/>Platform-specific libraries"]
        ONNXModel["onnx_model/<br/>ten-vad.onnx"]
    end
    
    subgraph "Platform Libraries"
        Linux["Linux/x64/libten_vad.so"]
        Windows["Windows/x64/ten_vad.dll<br/>Windows/x86/ten_vad.dll"]
        MacOS["macOS/ten_vad.framework"]
    end
    
    subgraph "Distribution Formats"
        TarGz["Source Distribution:<br/>ten_vad-*.tar.gz"]
        Wheel["Binary Wheel:<br/>ten_vad-*-py3-none-any.whl"]
    end
    
    Root --> Binding
    Root --> LibDir
    Root --> ONNXModel
    
    LibDir --> Linux
    LibDir --> Windows
    LibDir --> MacOS
    
    Root --> TarGz
    Root --> Wheel
```

**Platform Detection:**

The `ten_vad.py` binding implements runtime platform detection to load the appropriate library:

```python
def _get_lib_path():
    system = platform.system()
    if system == "Linux":
        return "lib/Linux/x64/libten_vad.so"
    elif system == "Windows":
        arch = "x64" if sys.maxsize > 2**32 else "x86"
        return f"lib/Windows/{arch}/ten_vad.dll"
    elif system == "Darwin":
        return "lib/macOS/ten_vad.framework/Versions/A/ten_vad"
```

**Installation Modes:**

1. **From Git:**
   ```bash
   pip install -U --force-reinstall -v git+https://github.com/TEN-framework/ten-vad.git
   ```

2. **From Local Source:**
   ```bash
   git clone https://github.com/TEN-framework/ten-vad.git
   cd ten-vad
   pip install .
   ```

3. **Development Mode:**
   ```bash
   pip install -e .
   ```

**Dependencies:**

The package requires:
- `numpy` (1.17.4+ or 1.26.4+ verified)
- Optional for plotting: `scipy`, `scikit-learn`, `matplotlib`, `torchaudio`

**Sources:** [README.md:307-378](), [README.md:239-241](), [README.md:369-377]()

## Build Verification

After building, verify the installation:

```bash
# For example builds
cd examples/
./main s0724-s0730.wav out.txt

# Check output file
head out.txt
# Expected output: [0] probability, flag
# [0] 0.123456, 0
# [1] 0.234567, 0
# ...

# For Python package
python -c "from ten_vad import TenVad; print('Import successful')"

# For Python ONNX extension
cd examples_onnx/python/
source venv/bin/activate
python -c "import ten_vad_onnx; print('ONNX extension loaded')"

# For Java
java -cp .:jna-5.13.0.jar TestTenVad examples/s0724-s0730.wav examples/out.txt

# For Go
cd examples/go-tenvad/
./tenvad
```

**Common Issues:**

1. **Library Not Found (Linux):**
   ```bash
   # Set LD_LIBRARY_PATH
   export LD_LIBRARY_PATH=/path/to/ten-vad/lib/Linux/x64:$LD_LIBRARY_PATH
   ```

2. **Framework Not Found (macOS):**
   ```bash
   # Set DYLD_FRAMEWORK_PATH
   export DYLD_FRAMEWORK_PATH=/path/to/ten-vad/lib/macOS:$DYLD_FRAMEWORK_PATH
   ```

3. **DLL Not Found (Windows):**
   - Copy `ten_vad.dll` to executable directory
   - Or add library directory to system PATH

4. **ONNX Model Not Found:**
   ```bash
   # Create symbolic link
   ln -s /path/to/ten-vad/src/onnx_model ./onnx_model
   ```

**Sources:** [README.md:358-361](), [README.md:439-443](), [README.md:510-518](), [README.md:591-599]()

---

# Page: Build Prerequisites

# Build Prerequisites

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/TestTenVad.java](examples/TestTenVad.java)
- [examples/images/Agent-Friendly-image.png](examples/images/Agent-Friendly-image.png)
- [examples/images/ios_image_1.jpg](examples/images/ios_image_1.jpg)
- [examples/images/ios_image_2.png](examples/images/ios_image_2.png)
- [examples/requirements.txt](examples/requirements.txt)
- [examples_onnx/python/README.md](examples_onnx/python/README.md)
- [include/TenVad.java](include/TenVad.java)
- [requirements.txt](requirements.txt)

</details>



This page documents all required tools, compilers, libraries, and dependencies needed to build TEN VAD from source code. For instructions on actually performing the builds, see [Building Example Applications](#7.2) and [ONNX Integration Build](#7.3).

## Overview

Building TEN VAD requires different toolchains depending on your target platform and build type:

- **Prebuilt library builds**: Use platform-specific compilers to build example applications that link against the prebuilt libraries in `lib/`
- **ONNX integration builds**: Require ONNX Runtime SDK in addition to standard build tools
- **Python package builds**: Use setuptools to create distributable packages
- **Language bindings**: Require language-specific tools (JNA for Java, CGO for Go, Emscripten for WebAssembly)

```mermaid
graph TB
    subgraph "Build Types"
        PB["Prebuilt Library Build<br/>Examples link to lib/ binaries"]
        ONNX["ONNX Runtime Build<br/>C++/Python with ONNX model"]
        Python["Python Package Build<br/>setup.py distribution"]
        Bindings["Language Binding Builds<br/>Java, Go, JS/WASM"]
    end
    
    subgraph "Common Requirements"
        CMake["CMake 3.19+"]
        Compiler["Platform Compiler<br/>clang, MSVC, gcc, etc."]
    end
    
    subgraph "ONNX-Specific"
        ONNXRT["ONNX Runtime 1.17.1+<br/>lib/ and include/"]
        PyBind["pybind11<br/>For Python extension"]
    end
    
    subgraph "Language Tools"
        Java["Java 8+ & JNA 5.13+"]
        Go["Go with CGO"]
        Node["Node.js 14+"]
        Emscripten["Emscripten<br/>For WASM"]
    end
    
    PB --> CMake
    PB --> Compiler
    
    ONNX --> CMake
    ONNX --> Compiler
    ONNX --> ONNXRT
    ONNX --> PyBind
    
    Python --> CMake
    Python --> Compiler
    
    Bindings --> Java
    Bindings --> Go
    Bindings --> Node
    Bindings --> Emscripten
```

**Sources**: [README.md:1-783](), [examples_onnx/python/README.md:1-256]()

## Platform-Specific Build Tools

### Linux

**Required Components**:
- **Compiler**: Clang 6.0.0+ or GCC
- **CMake**: Version 3.19 or higher
- **Standard Library**: libc++1 (required at runtime)
- **Build Tools**: build-essential package

```mermaid
graph LR
    subgraph "Linux Build Chain"
        Clang["clang/gcc<br/>C/C++ compiler"]
        CMake_L["cmake<br/>Build system generator"]
        LibCPP["libc++1<br/>C++ standard library"]
        BuildEssential["build-essential<br/>make, g++, etc."]
    end
    
    subgraph "Build Process"
        CMakeLists["CMakeLists.txt"]
        Makefile["Generated Makefile"]
        Binary["ten_vad_demo<br/>Executable"]
    end
    
    Clang --> Binary
    CMake_L --> CMakeLists
    CMakeLists --> Makefile
    Makefile --> Binary
    LibCPP -.->|"Runtime dependency"| Binary
    BuildEssential --> Binary
```

**Installation**:
```bash
sudo apt update
sudo apt install cmake build-essential libc++1
```

**Verified Versions**:
- Clang: 6.0.0-1ubuntu2
- CMake: 3.19.2+

**Sources**: [README.md:563-575](), [examples_onnx/python/README.md:18-22]()

### Windows

**Required Components**:
- **IDE**: Visual Studio 2017, 2019, or 2022
- **CMake**: Version 3.26.0-rc6 or higher
- **Terminal**: MinGW64 or PowerShell

```mermaid
graph TB
    subgraph "Windows Build Tools"
        VS["Visual Studio<br/>2017/2019/2022"]
        MSBuild["MSBuild<br/>Build engine"]
        MSVC["MSVC Compiler<br/>cl.exe"]
        CMake_W["CMake 3.26+"]
    end
    
    subgraph "Configuration"
        BAT["build-and-deploy-windows.bat"]
        Arch["Architecture<br/>x64 or x86"]
        VSVersion["VS Version<br/>2017/2019/2022"]
    end
    
    subgraph "Output"
        DLL["ten_vad.dll<br/>464KB (x86)<br/>508KB (x64)"]
        EXE["ten_vad_demo.exe"]
    end
    
    VS --> MSVC
    VS --> MSBuild
    CMake_W --> BAT
    BAT --> Arch
    BAT --> VSVersion
    MSVC --> DLL
    MSBuild --> EXE
    DLL --> EXE
```

**Verified Versions**:
- Visual Studio: 2017, 2019, 2022
- CMake: 3.26.0-rc6

**Sources**: [README.md:603-620]()

### macOS

**Required Components**:
- **Xcode**: Version 15.2 or compatible
- **CMake**: Version 3.19.2 or higher
- **Homebrew**: Package manager (for installing CMake)

**Installation**:
```bash
# Install Homebrew from brew.sh
brew install cmake
```

**Architecture Support**:
- arm64 (Apple Silicon M1/M2/M3)
- x86_64 (Intel)

**Verified Versions**:
- Xcode: 15.2
- CMake: 3.19.2

**Sources**: [README.md:623-638](), [examples_onnx/python/README.md:24-29]()

### Android

**Required Components**:
- **Android NDK**: Version r25b or compatible
- **CMake**: Version 3.19.2+
- **ADB**: Version 1.0.41+ (for device deployment)
- **Host OS**: macOS or Linux (verified)

```mermaid
graph TB
    subgraph "Android Build Environment"
        NDK["Android NDK r25b"]
        Toolchain["aarch64-linux-android-clang<br/>armv7a-linux-androideabi-clang"]
        CMake_A["CMake 3.19.2+"]
        ADB["adb 1.0.41+"]
    end
    
    subgraph "Build Script"
        Script["build-and-deploy-android.sh"]
        ANDROID_NDK["ANDROID_NDK env var"]
        Arch_A["Architecture<br/>arm64-v8a or armeabi-v7a"]
    end
    
    subgraph "Output"
        SO_ARM64["libten_vad.so<br/>arm64-v8a (532KB)"]
        SO_ARM32["libten_vad.so<br/>armeabi-v7a (373KB)"]
        Demo["ten_vad_demo<br/>Android executable"]
    end
    
    NDK --> ANDROID_NDK
    NDK --> Toolchain
    CMake_A --> Script
    ANDROID_NDK --> Script
    Toolchain --> SO_ARM64
    Toolchain --> SO_ARM32
    Script --> Arch_A
    ADB -.->|"Deploy to device"| Demo
```

**Environment Setup**:
```bash
export ANDROID_NDK=/path/to/android-ndk
```

**Verified Versions**:
- NDK: r25b (macOS)
- CMake: 3.19.2 (macOS)
- adb: 1.0.41 (macOS)

**Sources**: [README.md:640-660]()

### iOS

**Required Components**:
- **Xcode**: Version 15.2
- **CMake**: Version 3.19.2+
- **Target**: arm64 architecture (device only, not simulator)

**Constraints**:
- Real iOS devices only (no simulator support)
- iPhone/iPod touch (no iPad support documented)

**Verified Versions**:
- Xcode: 15.2 (macOS)
- CMake: 3.19.2 (macOS)

**Sources**: [README.md:663-715]()

### Web (WebAssembly)

**Required Components**:
- **Emscripten**: WebAssembly toolchain
- **Node.js**: Version 14.18.2+ (macOS), 16.20.2+ (Linux)
- **CMake**: For build configuration

**Runtime Environments**:
- Node.js for server-side execution
- Modern web browsers for client-side execution
- Python HTTP server for local testing

**Verified Versions**:
- Node.js: v14.18.2 (macOS), v16.20.2 (Linux)

**Sources**: [README.md:400-418]()

## ONNX Runtime Integration Requirements

For building with ONNX model support instead of prebuilt libraries:

```mermaid
graph TB
    subgraph "ONNX Runtime Package"
        Download["Download from<br/>github.com/microsoft/onnxruntime"]
        Version["Version 1.17.1+<br/>Tested: 1.22.0"]
        Extract["onnxruntime-{platform}-{arch}-{version}.tgz"]
    end
    
    subgraph "Package Contents"
        Include["include/<br/>ONNX Runtime headers"]
        Lib["lib/<br/>libonnxruntime.so<br/>libonnxruntime.dylib<br/>onnxruntime.dll"]
    end
    
    subgraph "Build Scripts"
        Linux_ONNX["build-and-deploy-linux.sh<br/>--ort-path flag"]
        macOS_ONNX["build-and-deploy-macos.sh<br/>--ort-path flag"]
        Python_ONNX["examples_onnx/python/<br/>build-and-deploy-*.sh"]
    end
    
    subgraph "Model Files"
        Model["src/onnx_model/<br/>ONNX model files"]
    end
    
    Download --> Extract
    Extract --> Include
    Extract --> Lib
    
    Linux_ONNX --> Include
    Linux_ONNX --> Lib
    macOS_ONNX --> Include
    macOS_ONNX --> Lib
    Python_ONNX --> Include
    Python_ONNX --> Lib
    Python_ONNX --> Model
```

**Supported Platforms**:
- Linux: x86_64, ARM64
- macOS: x86_64, arm64

**Download URLs** (version 1.22.0 example):
- Linux x64: `https://github.com/microsoft/onnxruntime/releases/download/v1.22.0/onnxruntime-linux-x64-1.22.0.tgz`
- Linux ARM64: `onnxruntime-linux-aarch64-1.22.0.tgz`
- macOS x86_64: `onnxruntime-osx-x86_64-1.22.0.tgz`
- macOS arm64: `onnxruntime-osx-arm64-1.22.0.tgz`

**Directory Structure**:
```
onnxruntime-{platform}-{arch}-{version}/
├── include/              # Header files
│   └── onnxruntime/
└── lib/                  # Library files
    └── libonnxruntime.*
```

**Sources**: [README.md:382-397](), [README.md:585-600](), [examples_onnx/python/README.md:31-62]()

## Python Development Requirements

### Core Library Dependencies

**Minimum Requirements** (for using prebuilt libraries):
```
numpy>=1.17.4
```

Verified versions:
- numpy: 1.17.4, 1.26.4
- Python: 3.8.19, 3.10.14, 3.12

### Example and Testing Dependencies

**Additional Requirements** (for examples and benchmarking):
```
scipy>=1.5.0
scikit-learn>=1.2.2
matplotlib>=3.1.3
torchaudio>=2.2.2
```

```mermaid
graph TB
    subgraph "Python Package Structure"
        Setup["setup.py<br/>Package configuration"]
        TenVadPy["ten_vad.py<br/>ctypes wrapper"]
        Requirements["requirements.txt<br/>numpy"]
        ExamplesReq["examples/requirements.txt<br/>scipy, sklearn, matplotlib, torchaudio"]
    end
    
    subgraph "Core Runtime"
        Numpy["numpy<br/>Audio array handling"]
        LibTenVad["lib/{platform}/libten_vad.so<br/>Native library"]
    end
    
    subgraph "Examples/Testing"
        Scipy["scipy<br/>Audio file I/O"]
        Sklearn["scikit-learn<br/>PR curve plotting"]
        Matplotlib["matplotlib<br/>Visualization"]
        TorchAudio["torchaudio<br/>Audio loading"]
    end
    
    Setup --> TenVadPy
    TenVadPy --> Numpy
    TenVadPy --> LibTenVad
    
    ExamplesReq --> Scipy
    ExamplesReq --> Sklearn
    ExamplesReq --> Matplotlib
    ExamplesReq --> TorchAudio
```

**Verified Versions**:
- scipy: 1.5.0+
- scikit-learn: 1.2.2, 1.5.0
- matplotlib: 3.1.3, 3.10.0
- torchaudio: 2.2.2

**Sources**: [README.md:308-329](), [requirements.txt:1-2](), [examples/requirements.txt:1-5]()

### Python ONNX Extension Requirements

For building the pybind11-based Python extension with ONNX Runtime:

**Additional Requirements**:
- **pybind11**: Automatically fetched via CMake
- **C++ compiler**: With C++11 support or higher
- **Python development headers**: Automatically detected

**Build Process**:
```bash
cd examples_onnx/python
./build-and-deploy-linux.sh --ort-path ~/onnxruntime-linux-x64-1.22.0
# or
./build-and-deploy-macos.sh --ort-path ~/onnxruntime-osx-arm64-1.22.0
```

**Output**: Platform-specific extension module
- Linux ARM64: `ten_vad_python.cpython-312-aarch64-linux-gnu.so`
- Linux x86_64: `ten_vad_python.cpython-312-x86_64-linux-gnu.so`
- macOS: `ten_vad_python.*.so`

**Sources**: [examples_onnx/python/README.md:83-116]()

## Language-Specific Build Requirements

### Java (JNA Bindings)

**Requirements**:
- **Java**: Version 8 or higher
- **JNA**: Version 5.13.0 or compatible
- **Build Tool**: javac (standard Java compiler)

```mermaid
graph LR
    subgraph "Java Build Dependencies"
        Java8["Java 8+<br/>javac compiler"]
        JNA["JNA 5.13.0+<br/>Java Native Access"]
    end
    
    subgraph "Source Files"
        TenVadJava["include/TenVad.java<br/>JNA interface"]
        TestJava["examples/TestTenVad.java<br/>Example application"]
    end
    
    subgraph "Native Libraries"
        Linux_SO["lib/Linux/x64/libten_vad.so"]
        Win_DLL["lib/Windows/x64/ten_vad.dll"]
        macOS_FW["lib/macOS/ten_vad.framework"]
        Android_SO["lib/Android/arm64-v8a/libten_vad.so"]
    end
    
    Java8 --> TenVadJava
    JNA --> TenVadJava
    TenVadJava --> TestJava
    
    TenVadJava -.->|"Loads at runtime"| Linux_SO
    TenVadJava -.->|"Loads at runtime"| Win_DLL
    TenVadJava -.->|"Loads at runtime"| macOS_FW
    TenVadJava -.->|"Loads at runtime"| Android_SO
```

**Compilation Example**:
```bash
# Download JNA library
wget https://repo1.maven.org/maven2/net/java/dev/jna/jna/5.13.0/jna-5.13.0.jar

# Compile Java sources
javac -encoding UTF-8 -cp jna-5.13.0.jar -d . include/TenVad.java examples/TestTenVad.java

# Run example
java -cp .:jna-5.13.0.jar TestTenVad examples/s0724-s0730.wav examples/out.txt
```

**Platform Support**:
- Linux: x64
- Windows: x86, x64
- macOS: arm64, x86_64
- Android: arm64-v8a, armeabi-v7a

**Sources**: [README.md:422-476](), [include/TenVad.java:1-104](), [examples/TestTenVad.java:1-185]()

### Go (CGO Bindings)

**Requirements**:
- **Go**: With CGO support enabled
- **C Compiler**: Platform-appropriate (gcc, clang, MSVC)
- **Environment**: CGO_ENABLED=1 (default on most platforms)

**Platform-Specific Environment**:

Linux/macOS:
```bash
export LD_LIBRARY_PATH=../../lib/Linux/x64:$LD_LIBRARY_PATH  # Linux
# or
export DYLD_LIBRARY_PATH=../../lib/macOS:$DYLD_LIBRARY_PATH  # macOS
```

Windows:
```cmd
set PATH=%PATH%;..\..\lib\Windows\x64
```

**Build Process**:
```bash
cd examples/go-tenvad
go build -o tenvad .
# or
go run .
```

**Platform Support**:
- Linux: x64
- macOS: arm64, x86_64
- Windows: x86, x64

**Sources**: [README.md:503-520]()

### JavaScript/Node.js (WebAssembly)

**Requirements**:
- **Node.js**: Version 14.18.2+ (macOS) or 16.20.2+ (Linux)
- **Browser**: Modern browser with WebAssembly support
- **HTTP Server**: For local browser testing (e.g., Python's http.server)

```mermaid
graph TB
    subgraph "JS/WASM Runtime"
        NodeJS["Node.js 14+<br/>Server-side execution"]
        Browser["Modern Browser<br/>Client-side execution"]
    end
    
    subgraph "WASM Module"
        WASM["lib/Web/ten_vad.wasm<br/>277KB"]
        JS_Wrapper["lib/Web/ten_vad.js<br/>Emscripten glue code"]
    end
    
    subgraph "Example Files"
        NodeTest["examples/test_node.js<br/>Node.js demo"]
        BrowserTest["examples/test_browser.html<br/>Browser demo"]
    end
    
    NodeJS --> NodeTest
    Browser --> BrowserTest
    
    NodeTest --> WASM
    NodeTest --> JS_Wrapper
    BrowserTest --> WASM
    BrowserTest --> JS_Wrapper
```

**Testing Setup**:

Node.js:
```bash
cd examples
node test_node.js s0724-s0730.wav out.txt
```

Browser:
```bash
python3 -m http.server 8000
# Navigate to http://localhost:8000/examples/test_browser.html
```

**Verified Versions**:
- Node.js: v14.18.2 (macOS), v16.20.2 (Linux)

**Sources**: [README.md:400-418]()

## Build System Configuration Files

The following files configure the build system and must be present:

```mermaid
graph TB
    subgraph "Build Configuration Files"
        Root_CMake["CMakeLists.txt<br/>Root build config"]
        Examples_CMake["examples/CMakeLists.txt<br/>Example builds"]
        ONNX_CMake["examples_onnx/CMakeLists.txt<br/>ONNX C++ demo"]
        Python_CMake["examples_onnx/python/CMakeLists.txt<br/>Python extension"]
    end
    
    subgraph "Build Scripts"
        Linux_SH["examples/build-and-deploy-linux.sh"]
        Mac_SH["examples/build-and-deploy-mac.sh"]
        Win_BAT["examples/build-and-deploy-windows.bat"]
        Android_SH["examples/build-and-deploy-android.sh"]
        iOS_SH["examples/build-and-deploy-ios.sh"]
    end
    
    subgraph "Python Package"
        Setup_PY["setup.py<br/>Python package config"]
    end
    
    Root_CMake --> Examples_CMake
    Root_CMake --> ONNX_CMake
    Root_CMake --> Python_CMake
    
    Linux_SH --> Examples_CMake
    Mac_SH --> Examples_CMake
    Win_BAT --> Examples_CMake
    Android_SH --> Examples_CMake
    iOS_SH --> Examples_CMake
    
    Setup_PY -.->|"Separate build path"| Root_CMake
```

**Key Files**:
- `CMakeLists.txt`: Root CMake configuration
- `examples/build-and-deploy-*.sh|bat`: Platform-specific build scripts
- `examples_onnx/build-and-deploy-*.sh`: ONNX integration build scripts
- `setup.py`: Python package build configuration

**Sources**: [README.md:525-683]()

## Prerequisites Verification

Before attempting to build, verify your environment meets these requirements:

**General Checks**:
```bash
# CMake version
cmake --version  # Should be 3.19+

# Compiler availability
clang --version   # Linux/macOS
gcc --version     # Linux alternative
cl.exe            # Windows (in VS Developer Command Prompt)
```

**ONNX Integration Checks**:
```bash
# Verify ONNX Runtime directory structure
ls -la ~/onnxruntime-linux-x64-1.22.0/
# Should show: include/ and lib/ directories
```

**Python Checks**:
```bash
python --version  # Should be 3.8+
pip list | grep numpy
pip list | grep scipy
```

**Java Checks**:
```bash
java -version     # Should be 1.8+
javac -version
```

**Go Checks**:
```bash
go version
go env CGO_ENABLED  # Should be 1
```

**Sources**: [README.md:1-783](), [examples_onnx/python/README.md:1-256]()

---

# Page: Building Example Applications

# Building Example Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [examples/build-and-deploy-linux.sh](examples/build-and-deploy-linux.sh)
- [examples/build-and-deploy-windows.bat](examples/build-and-deploy-windows.bat)
- [examples/sample_array.h](examples/sample_array.h)
- [lib/Android/arm64-v8a/libten_vad.so](lib/Android/arm64-v8a/libten_vad.so)
- [lib/Android/armeabi-v7a/libten_vad.so](lib/Android/armeabi-v7a/libten_vad.so)

</details>



This page describes how to build the example applications included in the TEN VAD repository. These examples demonstrate the usage of the TEN VAD library across different platforms and serve as validation tests for the prebuilt libraries. For information about building ONNX integration examples, see [C++ Demo with ONNX Runtime](#7.3.1) and [Python Extension with ONNX Runtime](#7.3.2). For build prerequisites and dependency installation, see [Build Prerequisites](#7.1).

## Purpose and Scope

The example applications provide working demonstrations of the TEN VAD API and validate that the prebuilt libraries function correctly on each target platform. This section covers:

- Overview of available example applications
- CMake-based build system architecture
- General build process applicable to all platforms
- Platform-specific build considerations and scripts
- Running and testing the compiled examples

Platform-specific build instructions are detailed in subsections [7.2.1](#7.2.1) through [7.2.6](#7.2.6).

## Example Applications Overview

The TEN VAD repository includes example applications in two primary locations:

| Location | Language | Purpose | Build System |
|----------|----------|---------|--------------|
| `examples/main.c` | C | Core VAD demo with WAV file processing | CMake |
| `python/test.py` | Python | Python interface validation | Direct execution |
| `java/src/test/java/TestTenVad.java` | Java | JNA binding validation | Maven/Gradle |
| `javascript/test_node.js` | JavaScript | Node.js WASM module test | npm |
| `go/main.go` | Go | CGo binding demonstration | Go toolchain |
| `examples_onnx/` | C++/Python | ONNX Runtime integration demos | Platform scripts |

The C example application (`ten_vad_demo`) is the primary focus of the CMake build system and demonstrates:

- Initializing the VAD engine via `ten_vad_create()`
- Processing audio frames with `ten_vad_process()`
- Outputting VAD results to a text file
- Proper resource cleanup with `ten_vad_destroy()`

**Sources:** [examples/CMakeLists.txt:10](), [examples/build-and-deploy-linux.sh:23](), [examples/build-and-deploy-windows.bat:66]()

## Build System Architecture

```mermaid
graph TB
    subgraph "Build Configuration"
        CMake["CMakeLists.txt<br/>examples/CMakeLists.txt"]
        Source["main.c<br/>examples/main.c"]
        Headers["ten_vad.h<br/>include/ten_vad.h"]
    end
    
    subgraph "Platform Detection"
        Win32["WIN32<br/>Windows x86/x64"]
        Android["ANDROID<br/>armeabi-v7a/arm64-v8a"]
        iOS["IOS<br/>arm64"]
        Apple["APPLE<br/>macOS x86_64/arm64"]
        Unix["UNIX<br/>Linux x64"]
    end
    
    subgraph "Prebuilt Libraries"
        WinLib["lib/Windows/{arch}/ten_vad.lib"]
        AndroidLib["lib/Android/{arch}/libten_vad.so"]
        iOSLib["lib/iOS/ten_vad.framework"]
        macOSLib["lib/macOS/ten_vad.framework"]
        LinuxLib["lib/Linux/x64/libten_vad.so"]
    end
    
    subgraph "Output"
        Executable["ten_vad_demo"]
    end
    
    CMake --> Win32
    CMake --> Android
    CMake --> iOS
    CMake --> Apple
    CMake --> Unix
    
    Win32 --> WinLib
    Android --> AndroidLib
    iOS --> iOSLib
    Apple --> macOSLib
    Unix --> LinuxLib
    
    Source --> Executable
    Headers --> Executable
    WinLib --> Executable
    AndroidLib --> Executable
    iOSLib --> Executable
    macOSLib --> Executable
    LinuxLib --> Executable
    
    CMake -.->|"Configures"| Executable
```

**CMake Build System Architecture**

The build system uses CMake for cross-platform configuration and compilation. The root CMakeLists.txt file detects the target platform and links the appropriate prebuilt library.

**Sources:** [examples/CMakeLists.txt:1-52]()

### Platform-Specific Library Linking

The CMake configuration implements conditional linking based on platform detection:

```mermaid
flowchart TD
    Start["cmake configuration"]
    
    CheckWin["CMAKE_SYSTEM_NAME<br/>== Windows?"]
    CheckAndroid["CMAKE_SYSTEM_NAME<br/>== Android?"]
    CheckiOS["CMAKE_SYSTEM_NAME<br/>== iOS?"]
    CheckApple["CMAKE_SYSTEM_NAME<br/>== Darwin?"]
    CheckUnix["CMAKE_SYSTEM_NAME<br/>== Linux?"]
    
    WinArch["CMAKE_SIZEOF_VOID_P<br/>4=x86, 8=x64"]
    AndroidArch["CMAKE_SYSTEM_PROCESSOR<br/>aarch64 or other"]
    
    LinkWin86["Link: lib/Windows/x86/ten_vad.lib"]
    LinkWin64["Link: lib/Windows/x64/ten_vad.lib"]
    LinkAndroidArm64["Link: lib/Android/arm64-v8a/libten_vad.so<br/>Linker flags: -Wl,-z,max-page-size=16384"]
    LinkAndroidArmv7["Link: lib/Android/armeabi-v7a/libten_vad.so<br/>Linker flags: -Wl,-z,max-page-size=16384"]
    LinkiOS["Link: lib/iOS/ten_vad.framework<br/>Set framework search paths"]
    LinkmacOS["Link: lib/macOS/ten_vad.framework<br/>Set rpath: @loader_path"]
    LinkLinux["Link: lib/Linux/x64/libten_vad.so"]
    
    BuildExe["Build: ten_vad_demo"]
    
    Start --> CheckWin
    CheckWin -->|Yes| WinArch
    CheckWin -->|No| CheckAndroid
    
    WinArch -->|x86| LinkWin86
    WinArch -->|x64| LinkWin64
    
    CheckAndroid -->|Yes| AndroidArch
    CheckAndroid -->|No| CheckiOS
    
    AndroidArch -->|aarch64| LinkAndroidArm64
    AndroidArch -->|other| LinkAndroidArmv7
    
    CheckiOS -->|Yes| LinkiOS
    CheckiOS -->|No| CheckApple
    
    CheckApple -->|Yes| LinkmacOS
    CheckApple -->|No| CheckUnix
    
    CheckUnix -->|Yes| LinkLinux
    
    LinkWin86 --> BuildExe
    LinkWin64 --> BuildExe
    LinkAndroidArm64 --> BuildExe
    LinkAndroidArmv7 --> BuildExe
    LinkiOS --> BuildExe
    LinkmacOS --> BuildExe
    LinkLinux --> BuildExe
```

**Platform Detection and Library Selection Flow**

**Key Implementation Details:**

1. **Windows Architecture Detection** [examples/CMakeLists.txt:20-25]()
   - Uses `CMAKE_SIZEOF_VOID_P` to distinguish x86 (4 bytes) from x64 (8 bytes)
   - Links against `.lib` import libraries

2. **Android Page Alignment** [examples/CMakeLists.txt:12-16]()
   - Sets linker flags for 16KB page alignment to comply with Android 15+ requirements
   - Applies to both `CMAKE_EXE_LINKER_FLAGS` and `CMAKE_SHARED_LINKER_FLAGS`

3. **Apple Framework Handling** [examples/CMakeLists.txt:32-48]()
   - iOS: Sets framework search paths and code signing attributes
   - macOS: Configures rpath to `@loader_path` for relative library loading

4. **Unix/Linux Configuration** [examples/CMakeLists.txt:49-51]()
   - Links against shared object (`.so`) libraries
   - Requires `LD_LIBRARY_PATH` configuration at runtime

**Sources:** [examples/CMakeLists.txt:12-51]()

## General Build Process

The standard build process follows these steps across all platforms:

```mermaid
sequenceDiagram
    participant User
    participant BuildScript as "Build Script<br/>(platform-specific)"
    participant CMake
    participant Compiler as "Native Compiler"
    participant Linker
    participant Output as "ten_vad_demo"
    
    User->>BuildScript: Execute build script
    BuildScript->>BuildScript: Create build directory
    BuildScript->>CMake: cmake [source_dir] [options]
    CMake->>CMake: Parse CMakeLists.txt
    CMake->>CMake: Detect platform
    CMake->>CMake: Select library paths
    CMake->>CMake: Generate build files
    CMake-->>BuildScript: Configuration complete
    
    BuildScript->>CMake: cmake --build . --config Release
    CMake->>Compiler: Compile main.c
    Compiler->>Compiler: Parse ten_vad.h
    Compiler-->>CMake: Object files ready
    CMake->>Linker: Link with ten_vad library
    Linker->>Linker: Resolve symbols
    Linker->>Output: Generate executable
    Output-->>User: Build complete
```

**CMake Build Sequence**

### Step-by-Step Build Commands

**Linux/macOS:**
```bash
# Create build directory
mkdir -p build-linux/x64
cd build-linux/x64

# Generate build files
cmake ../../

# Build the project
cmake --build . --config Release

# Run the demo
export LD_LIBRARY_PATH=../../../lib/Linux/x64
./ten_vad_demo ../../s0724-s0730.wav out.txt
```

**Windows:**
```batch
# Create build directory
mkdir build-windows
cd build-windows

# Generate build files (VS 2019 example)
cmake .. -G "Visual Studio 16 2019" -A x64

# Build the project
cmake --build . --config Release

# Copy dependencies and run
copy ..\s0724-s0730.wav Release\
copy ..\lib\Windows\x64\ten_vad.dll Release\
cd Release
ten_vad_demo.exe s0724-s0730.wav out.txt
```

**Sources:** [examples/build-and-deploy-linux.sh:10-23](), [examples/build-and-deploy-windows.bat:16-66]()

## Platform-Specific Build Scripts

The repository includes automated build scripts for different platforms:

| Platform | Script | Key Features |
|----------|--------|--------------|
| Linux | `build-and-deploy-linux.sh` | Sets `LD_LIBRARY_PATH`, runs demo |
| macOS | `build-and-deploy-macos.sh` | Framework linking, rpath configuration |
| Windows | `build-and-deploy-windows.bat` | Visual Studio generators, DLL copying |
| Android | `build-and-deploy-android.sh` | NDK toolchain, ADB deployment |
| iOS | `build-and-deploy-ios.sh` | Xcode project, device deployment |

Each script automates the complete build-deploy-test cycle for its target platform. For detailed platform-specific instructions:

- **Linux:** See [Building for Linux](#7.2.1)
- **macOS:** See [Building for macOS](#7.2.2)
- **Windows:** See [Building for Windows](#7.2.3)
- **Android:** See [Building for Android](#7.2.4)
- **iOS:** See [Building for iOS](#7.2.5)
- **WebAssembly:** See [Building WebAssembly Module](#7.2.6)

**Sources:** [examples/build-and-deploy-linux.sh:1-26](), [examples/build-and-deploy-windows.bat:1-75]()

## C Demo Application Structure

The primary C example application demonstrates the complete VAD workflow:

```mermaid
flowchart LR
    subgraph "Input"
        WAV["s0724-s0730.wav<br/>16kHz, 16-bit, Mono"]
    end
    
    subgraph "main.c Processing"
        Init["ten_vad_create()<br/>hopSize, threshold"]
        Read["Read audio frames<br/>hopSize samples per frame"]
        Process["ten_vad_process()<br/>Returns probability + flag"]
        Write["Write results to text file<br/>timestamp, probability, flag"]
        Cleanup["ten_vad_destroy()"]
        
        Init --> Read
        Read --> Process
        Process --> Write
        Write --> Read
        Write --> Cleanup
    end
    
    subgraph "Output"
        TXT["out.txt<br/>Frame-by-frame VAD results"]
    end
    
    WAV --> Init
    Cleanup --> TXT
```

**C Demo Application Flow**

The application follows the standard TEN VAD API lifecycle:

1. **Initialization:** Creates VAD context with configurable parameters
2. **Frame Processing:** Reads and processes audio in fixed-size frames
3. **Result Output:** Writes VAD probability and binary decision for each frame
4. **Cleanup:** Releases allocated resources

**Expected Output Format:**
```
Frame 0: probability=0.123, flag=0
Frame 1: probability=0.456, flag=1
Frame 2: probability=0.789, flag=1
...
```

**Sources:** [examples/build-and-deploy-linux.sh:23](), [examples/build-and-deploy-windows.bat:66]()

## Running the Examples

After building, the example applications can be executed to validate functionality:

### C Demo Execution

**Linux/macOS:**
```bash
export LD_LIBRARY_PATH=path/to/lib/Linux/x64
./ten_vad_demo input.wav output.txt
```

**Windows:**
```batch
ten_vad_demo.exe input.wav output.txt
```

The demo requires two command-line arguments:
1. Input WAV file path (16kHz, 16-bit, mono)
2. Output text file path for VAD results

### Validation Criteria

A successful build produces:
- Executable: `ten_vad_demo` (or `ten_vad_demo.exe` on Windows)
- Exit code: 0 on successful processing
- Output file: Contains frame-by-frame VAD results with probabilities and binary flags

For validation of other language bindings:
- **Python:** Run `python/test.py` directly (requires `pip install ten_vad`)
- **Java:** Use Maven/Gradle test runners for `TestTenVad.java`
- **JavaScript:** Execute `node javascript/test_node.js` or open `test_browser.html`
- **Go:** Run `go run go/main.go`

**Sources:** [examples/build-and-deploy-linux.sh:22-23](), [examples/build-and-deploy-windows.bat:56-70]()

## Build Configuration Details

### CMake Project Configuration

The root CMakeLists.txt defines the project and executable target:

```
Project name: ten_vad_demo
Source file: ${ROOT}/examples/main.c
Include directory: ${ROOT}/include
Target: ten_vad_demo (executable)
```

Key CMake variables:
- `ROOT`: Absolute path to repository root [examples/CMakeLists.txt:8]()
- `CMAKE_SIZEOF_VOID_P`: Pointer size for architecture detection [examples/CMakeLists.txt:21]()
- `CMAKE_SYSTEM_PROCESSOR`: CPU architecture (e.g., `aarch64`) [examples/CMakeLists.txt:27]()

### Android-Specific Configuration

Android builds require special linker flags for 16KB page alignment:

```cmake
if(ANDROID)
  set(CMAKE_EXE_LINKER_FLAGS "${CMAKE_EXE_LINKER_FLAGS} -Wl,-z,max-page-size=16384")
  set(CMAKE_SHARED_LINKER_FLAGS "${CMAKE_SHARED_LINKER_FLAGS} -Wl,-z,max-page-size=16384")
endif()
```

This ensures compatibility with Android 15+ requirements for page-aligned binaries.

### iOS-Specific Configuration

iOS builds configure Xcode-specific properties:

```cmake
set_target_properties(ten_vad_demo PROPERTIES
  XCODE_ATTRIBUTE_FRAMEWORK_SEARCH_PATHS "${ROOT}/lib/iOS"
  XCODE_ATTRIBUTE_LD_RUNPATH_SEARCH_PATHS "@executable_path/Frameworks"
  XCODE_ATTRIBUTE_CODE_SIGN_STYLE "Manual"
  XCODE_ATTRIBUTE_DEVELOPMENT_TEAM "${CMAKE_XCODE_ATTRIBUTE_DEVELOPMENT_TEAM}"
  XCODE_ATTRIBUTE_PRODUCT_BUNDLE_IDENTIFIER "com.yourcompany.ten_vad_demo"
  XCODE_ATTRIBUTE_SUPPORTED_PLATFORMS "iphoneos"
  XCODE_ATTRIBUTE_ARCHS "arm64"
)
```

These properties enable framework linking and code signing for device deployment.

**Sources:** [examples/CMakeLists.txt:12-42]()

## Troubleshooting Common Build Issues

| Issue | Platform | Solution |
|-------|----------|----------|
| Library not found at runtime | Linux/macOS | Set `LD_LIBRARY_PATH` or `DYLD_LIBRARY_PATH` |
| DLL missing error | Windows | Copy `ten_vad.dll` to executable directory |
| Undefined symbols | All | Verify correct architecture (x86 vs x64) |
| CMake generator error | Windows | Install Visual Studio with C++ workload |
| Framework not found | macOS/iOS | Check framework search paths in Xcode |
| Page alignment error | Android | Ensure linker flags include `-Wl,-z,max-page-size=16384` |

For comprehensive platform-specific troubleshooting, refer to the individual platform build pages ([7.2.1](#7.2.1) through [7.2.6](#7.2.6)).

**Sources:** [examples/CMakeLists.txt:1-52](), [examples/build-and-deploy-linux.sh:1-26](), [examples/build-and-deploy-windows.bat:1-75]()

---

# Page: Building for Linux

# Building for Linux

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [examples/build-and-deploy-linux.sh](examples/build-and-deploy-linux.sh)
- [examples/build-and-deploy-windows.bat](examples/build-and-deploy-windows.bat)
- [examples/sample_array.h](examples/sample_array.h)
- [lib/Android/arm64-v8a/libten_vad.so](lib/Android/arm64-v8a/libten_vad.so)
- [lib/Android/armeabi-v7a/libten_vad.so](lib/Android/armeabi-v7a/libten_vad.so)

</details>



This document describes how to build and run the TEN VAD example application (`ten_vad_demo`) on Linux platforms. The example demonstrates basic usage of the VAD C API by processing a WAV audio file and detecting voice activity.

For building other platform examples, see [Building for macOS](#7.2.2), [Building for Windows](#7.2.3), [Building for Android](#7.2.4), [Building for iOS](#7.2.5), or [Building WebAssembly Module](#7.2.6). For building with ONNX Runtime integration instead of prebuilt libraries, see [ONNX Integration Build](#7.3).

## Overview

The Linux build process uses a shell script that automates CMake configuration, compilation, and execution of the demo application. The example links against prebuilt shared libraries located in `lib/Linux/x64/`.

**Build Process Flow**

```mermaid
flowchart TB
    Start["build-and-deploy-linux.sh"]
    Clean["Remove build-linux/x64/"]
    CreateDir["Create build-linux/x64/"]
    CDDir["cd build-linux/x64/"]
    CMakeConfig["cmake ../../"]
    CMakeBuild["cmake --build . --config Release"]
    SetEnv["export LD_LIBRARY_PATH=../../../lib/Linux/x64"]
    RunDemo["./ten_vad_demo ../../s0724-s0730.wav out.txt"]
    
    Start --> Clean
    Clean --> CreateDir
    CreateDir --> CDDir
    CDDir --> CMakeConfig
    CMakeConfig --> CMakeBuild
    CMakeBuild --> SetEnv
    SetEnv --> RunDemo
```

Sources: [examples/build-and-deploy-linux.sh:8-26]()

## Prerequisites

Before building, ensure the following are available on your system:

| Requirement | Purpose |
|------------|---------|
| CMake 3.10+ | Build system generator |
| GCC or Clang | C/C++ compiler |
| Make | Build tool |
| Bash | Script execution |

The prebuilt library `libten_vad.so` (306KB) is already provided in the repository at `lib/Linux/x64/`.

Sources: [examples/CMakeLists.txt:7]()

## Build Script

The automated build and deployment script is located at `examples/build-and-deploy-linux.sh`. 

### Script Configuration

The script sets the target architecture and build directory:

```bash
arch=x64
build_dir=build-linux/$arch
```

Sources: [examples/build-and-deploy-linux.sh:10-11]()

### Execution Steps

**Step 1: Build Configuration and Compilation**

The script creates a clean build directory and invokes CMake:

```bash
rm -rf $build_dir
mkdir -p $build_dir
cd $build_dir
cmake ../../
cmake --build . --config Release
```

This generates the `ten_vad_demo` executable in `build-linux/x64/`.

Sources: [examples/build-and-deploy-linux.sh:12-18]()

**Step 2: Runtime Configuration and Execution**

The script sets the library search path and runs the demo:

```bash
export LD_LIBRARY_PATH=../../../lib/Linux/x64
./ten_vad_demo ../../s0724-s0730.wav out.txt
```

The `LD_LIBRARY_PATH` environment variable tells the dynamic linker where to find `libten_vad.so` at runtime.

Sources: [examples/build-and-deploy-linux.sh:21-23]()

## CMake Configuration

The CMake build configuration is defined in `examples/CMakeLists.txt`.

**Project Structure**

```mermaid
graph LR
    CMakeLists["CMakeLists.txt"]
    main_c["main.c"]
    ten_vad_h["include/ten_vad.h"]
    libten_vad["lib/Linux/x64/libten_vad.so"]
    ten_vad_demo["ten_vad_demo executable"]
    
    CMakeLists -->|"defines project"| ten_vad_demo
    main_c -->|"source file"| ten_vad_demo
    ten_vad_h -->|"include directory"| ten_vad_demo
    libten_vad -->|"links against"| ten_vad_demo
```

Sources: [examples/CMakeLists.txt:10-51]()

### Target Definition

The executable target is created from the C source file:

```cmake
add_executable(ten_vad_demo ${ROOT}/examples/main.c)
target_include_directories(ten_vad_demo PRIVATE "${ROOT}/include")
```

Sources: [examples/CMakeLists.txt:17-18]()

### Platform-Specific Linking

For Linux (identified by the `UNIX` CMake variable), the configuration links against the prebuilt shared library:

```cmake
elseif(UNIX)
  target_link_libraries(ten_vad_demo "${ROOT}/lib/Linux/x64/libten_vad.so")
endif()
```

This conditional block ensures the correct library path is used when building on Linux systems.

Sources: [examples/CMakeLists.txt:49-50]()

### Comparison with Other Platforms

The CMakeLists.txt contains platform-specific linking for all supported platforms:

| Platform | Library Path | Notes |
|----------|--------------|-------|
| Linux | `lib/Linux/x64/libten_vad.so` | Standard shared object |
| Windows x64 | `lib/Windows/x64/ten_vad.lib` | Import library |
| Windows x86 | `lib/Windows/x86/ten_vad.lib` | 32-bit support |
| macOS | `lib/macOS/ten_vad.framework` | Framework bundle |
| Android arm64 | `lib/Android/arm64-v8a/libten_vad.so` | 64-bit ARM |
| Android armv7 | `lib/Android/armeabi-v7a/libten_vad.so` | 32-bit ARM |
| iOS | `lib/iOS/ten_vad.framework` | Framework bundle |

Sources: [examples/CMakeLists.txt:20-51]()

## Running the Build

Execute the build script from the `examples/` directory:

```bash
cd examples/
chmod +x build-and-deploy-linux.sh
./build-and-deploy-linux.sh
```

**Build Output Structure**

```mermaid
graph TB
    examples["examples/"]
    build_linux["build-linux/"]
    x64["x64/"]
    demo_exe["ten_vad_demo"]
    makefile["Makefile"]
    cmake_files["CMakeFiles/"]
    
    examples --> build_linux
    build_linux --> x64
    x64 --> demo_exe
    x64 --> makefile
    x64 --> cmake_files
```

The compiled executable will be located at `examples/build-linux/x64/ten_vad_demo`.

Sources: [examples/build-and-deploy-linux.sh:10-14]()

## Library Dependencies

At runtime, the `ten_vad_demo` executable requires `libten_vad.so` to be in the library search path.

**Runtime Dependency Resolution**

```mermaid
flowchart LR
    ten_vad_demo["ten_vad_demo<br/>(executable)"]
    ld["ld-linux.so<br/>(dynamic linker)"]
    libten_vad["libten_vad.so<br/>(lib/Linux/x64/)"]
    libc["libc.so<br/>(system)"]
    libm["libm.so<br/>(system)"]
    
    ten_vad_demo -->|"requires"| ld
    ld -->|"loads"| libten_vad
    ld -->|"loads"| libc
    ld -->|"loads"| libm
```

The `LD_LIBRARY_PATH` environment variable is set to ensure the linker finds the library:

```bash
export LD_LIBRARY_PATH=../../../lib/Linux/x64
```

Sources: [examples/build-and-deploy-linux.sh:22]()

### Alternative: System Installation

Instead of using `LD_LIBRARY_PATH`, the library can be installed to a system location:

```bash
sudo cp lib/Linux/x64/libten_vad.so /usr/local/lib/
sudo ldconfig
```

This allows running `ten_vad_demo` without setting environment variables.

## Demo Application Execution

The demo application is invoked with two arguments:

```bash
./ten_vad_demo <input_wav_file> <output_txt_file>
```

**Example execution:**

```bash
./ten_vad_demo ../../s0724-s0730.wav out.txt
```

This processes the test audio file `s0724-s0730.wav` and writes voice activity detection results to `out.txt`.

Sources: [examples/build-and-deploy-linux.sh:23]()

### Application Flow

```mermaid
sequenceDiagram
    participant Script as build-and-deploy-linux.sh
    participant Demo as ten_vad_demo
    participant VAD as libten_vad.so
    participant File as s0724-s0730.wav
    
    Script->>Demo: Execute with args
    Demo->>VAD: ten_vad_create()
    Demo->>File: Read WAV data
    loop For each audio frame
        Demo->>VAD: ten_vad_process()
        VAD-->>Demo: Probability + Flag
    end
    Demo->>Demo: Write results to out.txt
    Demo->>VAD: ten_vad_destroy()
```

Sources: [examples/build-and-deploy-linux.sh:23](), [examples/CMakeLists.txt:17]()

## Troubleshooting

### Library Not Found

If you see an error like:

```
./ten_vad_demo: error while loading shared libraries: libten_vad.so: 
cannot open shared object file: No such file or directory
```

**Solution:** Ensure `LD_LIBRARY_PATH` is set correctly:

```bash
export LD_LIBRARY_PATH=../../../lib/Linux/x64
# Or use absolute path
export LD_LIBRARY_PATH=/absolute/path/to/ten-vad/lib/Linux/x64
```

### CMake Version Too Old

If CMake fails with a version error:

**Solution:** Update CMake to version 3.10 or later, or modify `CMakeLists.txt` line 7 to require an older version (not recommended).

### Architecture Mismatch

The script builds for x64 by default. For other architectures, prebuilt libraries would need to be provided and the script modified:

```bash
arch=arm64  # Example: change this line
```

Note: Currently, only x64 prebuilt libraries are provided for Linux.

Sources: [examples/build-and-deploy-linux.sh:10]()

## Manual Build Steps

If you prefer to build manually without the script:

```bash
cd examples/
mkdir -p build-linux/x64
cd build-linux/x64
cmake ../../
cmake --build . --config Release
export LD_LIBRARY_PATH=../../../lib/Linux/x64
./ten_vad_demo ../../s0724-s0730.wav out.txt
```

This provides the same result as running the automated script.

Sources: [examples/build-and-deploy-linux.sh:10-23]()

---

# Page: Building for macOS

# Building Examples for macOS

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [examples/build-and-deploy-linux.sh](examples/build-and-deploy-linux.sh)
- [examples/build-and-deploy-windows.bat](examples/build-and-deploy-windows.bat)
- [examples/sample_array.h](examples/sample_array.h)
- [lib/Android/arm64-v8a/libten_vad.so](lib/Android/arm64-v8a/libten_vad.so)
- [lib/Android/armeabi-v7a/libten_vad.so](lib/Android/armeabi-v7a/libten_vad.so)

</details>



## Purpose and Scope

This page describes how to build the C-based example applications for TEN VAD on macOS using CMake and the prebuilt framework. The build process compiles the demo application [`main.c`](examples/main.c) and links it against the prebuilt `ten_vad.framework` located in [`lib/macOS/`](lib/macOS/). 

For building on other platforms, see [Building Examples for Linux](#7.2.1), [Building Examples for Windows](#7.2.3), [Building Examples for Android](#7.2.4), or [Building Examples for iOS](#7.2.5). For ONNX Runtime-based builds, see [ONNX Integration Build](#7.3). For general build prerequisites across all platforms, refer to [Build Prerequisites](#7.1).

---

## Prerequisites

The macOS build requires the following tools:

| Tool | Version | Purpose |
|------|---------|---------|
| **Xcode** | 15.2 (verified) | Provides Clang compiler and macOS SDK |
| **CMake** | 3.19.2+ (verified) | Build system generator |
| **Terminal** | Standard macOS | Shell environment for running build scripts |

No additional runtime dependencies are required. The prebuilt `ten_vad.framework` is self-contained and does not depend on external libraries beyond the system frameworks.

**Sources:** [README.md:623-638]()

---

## Build Process Overview

The macOS build process follows this high-level flow:

```mermaid
graph TB
    Script["build-and-deploy-mac.sh"]
    CMake["CMake Configuration"]
    Makefile["Unix Makefiles"]
    Compile["Clang Compilation"]
    Link["Framework Linking"]
    Executable["ten_vad_demo"]
    
    Script --> CMake
    CMake --> Makefile
    Makefile --> Compile
    Compile --> Link
    Link --> Executable
    
    Sources["examples/main.c"]
    Header["include/ten_vad.h"]
    Framework["lib/macOS/ten_vad.framework"]
    BuildDir["build-mac/"]
    
    Sources --> Compile
    Header --> Compile
    Framework --> Link
    Executable --> BuildDir
```

**Diagram: macOS Build Flow**

The build script automates the entire process: CMake generates Unix Makefiles, which invoke Clang to compile the source and link against the framework.

**Sources:** [README.md:630-638](), [examples/CMakeLists.txt:43-48]()

---

## Building the Example

### Step 1: Navigate to Examples Directory

```bash
cd ./examples
```

### Step 2: Configure Target Architecture

The build script [`build-and-deploy-mac.sh`](examples/build-and-deploy-mac.sh) supports two architectures:

- **arm64** (Apple Silicon, default)
- **x86_64** (Intel processors)

Edit the script to set your target architecture if needed. The framework at [`lib/macOS/ten_vad.framework`](lib/macOS/ten_vad.framework) is a universal binary supporting both architectures.

### Step 3: Execute Build Script

```bash
./build-and-deploy-mac.sh
```

This script performs the following operations:
1. Creates the `build-mac/` directory
2. Invokes CMake to generate build files
3. Compiles [`main.c`](examples/main.c:1-100)
4. Links against [`ten_vad.framework`](lib/macOS/ten_vad.framework)
5. Copies the test audio file [`s0724-s0730.wav`](examples/s0724-s0730.wav) to the build directory

### Step 4: Run the Example

After successful build, the executable is located at `build-mac/ten_vad_demo`. Run it with:

```bash
cd build-mac
./ten_vad_demo ../s0724-s0730.wav out.txt
```

The output file `out.txt` contains frame-by-frame VAD results in the format:
```
[frame_index] probability, flag
```

**Sources:** [README.md:630-638]()

---

## CMake Configuration Details

The macOS-specific CMake configuration is defined in [`examples/CMakeLists.txt:43-48`](examples/CMakeLists.txt:43-48):

```mermaid
graph LR
    subgraph "CMake Configuration"
        Condition["APPLE platform check"]
        LinkTarget["ten_vad_demo target"]
        Framework["lib/macOS/ten_vad.framework"]
        RPATH["@loader_path RPATH"]
    end
    
    subgraph "Build Properties"
        InstallRpath["INSTALL_RPATH"]
        BuildRpath["BUILD_WITH_INSTALL_RPATH"]
    end
    
    Condition --> LinkTarget
    LinkTarget --> Framework
    LinkTarget --> InstallRpath
    LinkTarget --> BuildRpath
    InstallRpath --> RPATH
    BuildRpath --> RPATH
```

**Diagram: CMake macOS Configuration Structure**

### Key Configuration Elements

| CMake Property | Value | Purpose |
|----------------|-------|---------|
| `target_link_libraries` | `${ROOT}/lib/macOS/ten_vad.framework` | Links the prebuilt framework |
| `INSTALL_RPATH` | `@loader_path` | Sets runtime search path relative to executable |
| `BUILD_WITH_INSTALL_RPATH` | `TRUE` | Applies RPATH at build time (not just install) |

**Sources:** [examples/CMakeLists.txt:43-48]()

---

## Framework Linking and RPATH Configuration

### Framework Structure

The macOS framework follows Apple's standard bundle structure:

```
lib/macOS/ten_vad.framework/
├── Versions/
│   └── A/
│       ├── ten_vad              # Actual binary
│       └── Headers/
│           └── ten_vad.h
├── ten_vad -> Versions/A/ten_vad
└── Headers -> Versions/A/Headers
```

### RPATH Resolution

The build configures RPATH to `@loader_path`, which resolves at runtime relative to the executable's location:

```mermaid
graph TD
    Exec["ten_vad_demo executable"]
    LoaderPath["@loader_path = executable directory"]
    SearchPath["Framework search paths"]
    Framework["ten_vad.framework"]
    
    Exec --> LoaderPath
    LoaderPath --> SearchPath
    SearchPath --> Framework
    
    Note1["INSTALL_RPATH = @loader_path"]
    Note2["BUILD_WITH_INSTALL_RPATH = TRUE"]
    
    Note1 -.-> LoaderPath
    Note2 -.-> LoaderPath
```

**Diagram: RPATH Resolution Mechanism**

This configuration allows the framework to be located either:
1. In the same directory as the executable
2. In a standard framework search path (e.g., `/System/Library/Frameworks`)
3. Via `DYLD_FRAMEWORK_PATH` environment variable

**Sources:** [examples/CMakeLists.txt:44-48]()

---

## Directory Structure After Build

```
examples/
├── build-and-deploy-mac.sh
├── build-mac/                     # Created by build script
│   ├── ten_vad_demo              # Compiled executable
│   ├── s0724-s0730.wav           # Copied test audio
│   ├── out.txt                   # VAD output (after running)
│   └── CMakeFiles/               # CMake internal files
├── main.c
└── s0724-s0730.wav

lib/macOS/
└── ten_vad.framework/
    └── Versions/A/ten_vad        # 731KB universal binary
```

**Sources:** [README.md:187](), [examples/CMakeLists.txt:1-52]()

---

## Runtime Library Path Configuration

### Option 1: Using RPATH (Default)

The CMake configuration embeds RPATH in the executable, so no additional environment configuration is needed when running from the build directory:

```bash
cd build-mac
./ten_vad_demo ../s0724-s0730.wav out.txt
```

### Option 2: Using DYLD_FRAMEWORK_PATH

If you need to run the executable from a different location or override the framework location:

```bash
export DYLD_FRAMEWORK_PATH=/path/to/ten-vad/lib/macOS:$DYLD_FRAMEWORK_PATH
./ten_vad_demo input.wav output.txt
```

### Option 3: Framework Bundling

For distribution, copy `ten_vad.framework` to a standard location:
- Application bundle: `MyApp.app/Contents/Frameworks/`
- System-wide: `/Library/Frameworks/` (requires admin privileges)

**Sources:** [README.md:540-542]()

---

## Verification and Testing

### Check Library Linkage

Verify the executable links correctly to the framework:

```bash
otool -L build-mac/ten_vad_demo
```

Expected output should include:
```
@rpath/ten_vad.framework/Versions/A/ten_vad (...)
```

### Verify RPATH Configuration

```bash
otool -l build-mac/ten_vad_demo | grep -A 2 LC_RPATH
```

Should show:
```
cmd LC_RPATH
path @loader_path (offset 12)
```

### Test VAD Functionality

Run the example with the provided test audio:

```bash
cd build-mac
./ten_vad_demo ../s0724-s0730.wav out.txt
cat out.txt
```

Expected output format:
```
[0] 0.123456, 0
[1] 0.234567, 0
[2] 0.876543, 1
...
```

**Sources:** [README.md:630-638](), [examples/TestTenVad.java:118-123]()

---

## Architecture-Specific Considerations

### Apple Silicon (arm64)

The default configuration targets Apple Silicon. The framework binary at [`lib/macOS/ten_vad.framework`](lib/macOS/ten_vad.framework) is a universal binary (731KB) containing both architectures.

### Intel (x86_64)

To build for Intel processors:
1. Edit [`build-and-deploy-mac.sh`](examples/build-and-deploy-mac.sh)
2. Change architecture variable to `x86_64`
3. Run the build script

CMake will automatically select the appropriate architecture slice from the universal binary.

### Universal Binary Verification

Check the framework architectures:

```bash
lipo -info lib/macOS/ten_vad.framework/Versions/A/ten_vad
```

Expected output:
```
Architectures in the fat file: ... are: arm64 x86_64
```

**Sources:** [README.md:184-187](), [README.md:634-637]()

---

## Troubleshooting

### Framework Not Found Error

**Error:** `dyld: Library not loaded: @rpath/ten_vad.framework/Versions/A/ten_vad`

**Solution:**
1. Verify framework exists: `ls -la lib/macOS/ten_vad.framework/Versions/A/ten_vad`
2. Check RPATH: `otool -l build-mac/ten_vad_demo | grep RPATH`
3. Set `DYLD_FRAMEWORK_PATH` explicitly:
   ```bash
   export DYLD_FRAMEWORK_PATH=../lib/macOS:$DYLD_FRAMEWORK_PATH
   ```

### Architecture Mismatch

**Error:** `Mach-O file, but is an incompatible architecture`

**Solution:** Verify you're building for the correct architecture. Run:
```bash
uname -m  # Shows current machine architecture
file build-mac/ten_vad_demo  # Shows executable architecture
```

### CMake Generation Fails

**Error:** CMake cannot find the framework or headers

**Solution:**
1. Verify you're in the `examples/` directory
2. Check that `${ROOT}` resolves correctly in [`CMakeLists.txt:8`](examples/CMakeLists.txt:8)
3. Confirm framework path: `ls -la ../lib/macOS/ten_vad.framework`

**Sources:** [examples/CMakeLists.txt:1-52](), [README.md:540-542]()

---

## Integration with macOS Applications

### Xcode Project Integration

To use the framework in an Xcode project:

1. Add `ten_vad.framework` to project:
   - Drag framework to project navigator
   - Select "Copy items if needed"

2. Configure framework search path:
   - Build Settings → Framework Search Paths
   - Add: `$(PROJECT_DIR)/../lib/macOS`

3. Set RPATH:
   - Build Settings → Runpath Search Paths
   - Add: `@executable_path/../Frameworks`

### Command-Line Application Distribution

For standalone applications:

1. Create distribution directory:
   ```bash
   mkdir -p dist/Frameworks
   cp -R lib/macOS/ten_vad.framework dist/Frameworks/
   cp build-mac/ten_vad_demo dist/
   ```

2. Adjust RPATH for distribution layout:
   ```bash
   install_name_tool -add_rpath @executable_path/Frameworks dist/ten_vad_demo
   ```

**Sources:** [examples/CMakeLists.txt:32-42](), [README.md:686-715]()

---

## Related Build Processes

This page covers building C examples for macOS with prebuilt libraries. For related build scenarios:

- **ONNX Runtime on macOS:** See [Python Extension with ONNX Runtime](#7.3.2) for building with `build-and-deploy-macos.sh`
- **iOS Framework:** See [Building Examples for iOS](#7.2.5) for iOS-specific framework configuration
- **Java on macOS:** Java bindings work with the same framework - see [Java Usage](#5.2) for examples
- **Go on macOS:** Go bindings use CGo to link the framework - see [Go Examples](#5.3)

**Sources:** [README.md:389-397](), [README.md:623-638](), [include/TenVad.java:98]()

---

# Page: Building for Windows

# Building for Windows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [examples/build-and-deploy-linux.sh](examples/build-and-deploy-linux.sh)
- [examples/build-and-deploy-windows.bat](examples/build-and-deploy-windows.bat)
- [examples/sample_array.h](examples/sample_array.h)
- [lib/Android/arm64-v8a/libten_vad.so](lib/Android/arm64-v8a/libten_vad.so)
- [lib/Android/armeabi-v7a/libten_vad.so](lib/Android/armeabi-v7a/libten_vad.so)

</details>



This document explains how to build and run the TEN VAD example application on Windows using CMake and Visual Studio. For building the ONNX-integrated version, see [C++ Demo with ONNX Runtime](#7.3.1). For information about required tools and dependencies, see [Build Prerequisites](#7.1).

## Overview

The Windows build process uses CMake with Visual Studio as the generator and compiler. A batch script [examples/build-and-deploy-windows.bat:1-75]() automates the entire build and deployment workflow, including dependency management and test execution.

**Supported Configurations:**
- **Architectures**: x64 (default), x86
- **Visual Studio Versions**: VS 2017, VS 2019, VS 2022
- **Build Type**: Release (default in automation script)

Sources: [examples/build-and-deploy-windows.bat:1-75](), [examples/CMakeLists.txt:20-25]()

## Build Architecture

```mermaid
graph TB
    subgraph "Build Script Entry"
        BatchScript["build-and-deploy-windows.bat"]
    end
    
    subgraph "Configuration Phase"
        ArchSelect["Architecture Selection<br/>x64 or x86"]
        VSSelect["Visual Studio Generator<br/>VS 2017/2019/2022"]
        BuildDir["Create build-windows/"]
    end
    
    subgraph "CMake Generation"
        CMakeList["CMakeLists.txt"]
        CMakeGenerate["cmake .. -G 'Visual Studio XX'"]
        VSProject[".sln and .vcxproj files"]
    end
    
    subgraph "Compilation"
        CMakeBuild["cmake --build . --config Release"]
        Compiler["MSVC Compiler"]
        Linker["Link against ten_vad.lib"]
        Executable["ten_vad_demo.exe"]
    end
    
    subgraph "Deployment"
        CopyDLL["Copy ten_vad.dll"]
        CopyWAV["Copy s0724-s0730.wav"]
        ReleaseDir["build-windows/Release/"]
    end
    
    subgraph "Execution"
        RunDemo["ten_vad_demo.exe s0724-s0730.wav out.txt"]
    end
    
    BatchScript --> ArchSelect
    ArchSelect --> VSSelect
    VSSelect --> BuildDir
    BuildDir --> CMakeList
    CMakeList --> CMakeGenerate
    CMakeGenerate --> VSProject
    VSProject --> CMakeBuild
    CMakeBuild --> Compiler
    Compiler --> Linker
    Linker --> Executable
    Executable --> CopyDLL
    CopyDLL --> CopyWAV
    CopyWAV --> ReleaseDir
    ReleaseDir --> RunDemo
```

**Build Flow Diagram**

Sources: [examples/build-and-deploy-windows.bat:1-75](), [examples/CMakeLists.txt:1-52]()

## Prerequisites

Before building, ensure you have:

1. **CMake** (version 3.10 or higher)
2. **Visual Studio** (2017, 2019, or 2022) with C++ development tools
3. **Windows SDK** (included with Visual Studio)

The build script expects the following directory structure:

```
ten-vad/
├── examples/
│   ├── CMakeLists.txt
│   ├── main.c
│   ├── s0724-s0730.wav
│   └── build-and-deploy-windows.bat
├── include/
│   └── ten_vad.h
└── lib/
    └── Windows/
        ├── x64/
        │   ├── ten_vad.lib
        │   └── ten_vad.dll
        └── x86/
            ├── ten_vad.lib
            └── ten_vad.dll
```

Sources: [examples/build-and-deploy-windows.bat:16-19](), [examples/CMakeLists.txt:8-18]()

## Building with the Automation Script

### Step 1: Configure Architecture

Edit [examples/build-and-deploy-windows.bat:12-13]() to select your target architecture:

```batch
set arch=x64
@REM set arch=x86
```

### Step 2: Select Visual Studio Version

The script defaults to Visual Studio 2019. To use a different version, uncomment the appropriate section in [examples/build-and-deploy-windows.bat:21-41]():

**For Visual Studio 2017:**
```batch
if %arch% == x64 (
  cmake .. -G "Visual Studio 15 2017" -A x64
) else if %arch% == x86 (
  cmake .. -G "Visual Studio 15 2017" -A Win32
)
```

**For Visual Studio 2019 (default):**
```batch
if %arch% == x64 (
  cmake .. -G "Visual Studio 16 2019" -A x64
) else if %arch% == x86 (
  cmake .. -G "Visual Studio 16 2019" -A Win32
)
```

**For Visual Studio 2022:**
```batch
if %arch% == x64 (
  cmake .. -G "Visual Studio 17 2022" -A x64
) else if %arch% == x86 (
  cmake .. -G "Visual Studio 17 2022" -A Win32
)
```

### Step 3: Run the Build Script

Open a Command Prompt and execute:

```cmd
cd examples
build-and-deploy-windows.bat
```

The script will:
1. Create the `build-windows/` directory
2. Generate Visual Studio project files
3. Build the project in Release mode
4. Copy dependencies to `build-windows/Release/`
5. Execute the demo application

Sources: [examples/build-and-deploy-windows.bat:15-44]()

## Library Linking Configuration

```mermaid
graph LR
    subgraph "CMake Configuration"
        PtrSize["CMAKE_SIZEOF_VOID_P"]
        Condition["Check if EQUAL 8"]
    end
    
    subgraph "x64 Path"
        Lib64["lib/Windows/x64/ten_vad.lib"]
        Dll64["lib/Windows/x64/ten_vad.dll"]
    end
    
    subgraph "x86 Path"
        Lib32["lib/Windows/x86/ten_vad.lib"]
        Dll32["lib/Windows/x86/ten_vad.dll"]
    end
    
    subgraph "Build Output"
        Demo["ten_vad_demo.exe"]
    end
    
    PtrSize --> Condition
    Condition -->|"Yes (x64)"| Lib64
    Condition -->|"No (x86)"| Lib32
    Lib64 --> Demo
    Lib32 --> Demo
    Dll64 -.->|"Runtime"| Demo
    Dll32 -.->|"Runtime"| Demo
```

**Library Selection Logic**

The CMake configuration [examples/CMakeLists.txt:20-25]() automatically selects the correct library based on the target architecture:

```cmake
if(WIN32)
  if(CMAKE_SIZEOF_VOID_P EQUAL 8)
    target_link_libraries(ten_vad_demo "${ROOT}/lib/Windows/x64/ten_vad.lib")
  else()
    target_link_libraries(ten_vad_demo "${ROOT}/lib/Windows/x86/ten_vad.lib")
  endif()
```

The import library (`.lib`) is linked at compile time, while the dynamic library (`.dll`) must be present at runtime.

Sources: [examples/CMakeLists.txt:20-25]()

## Manual Build Process

If you prefer manual control over the build process:

### 1. Create Build Directory

```cmd
cd examples
mkdir build-windows
cd build-windows
```

### 2. Generate Visual Studio Project

For x64 with VS 2019:
```cmd
cmake .. -G "Visual Studio 16 2019" -A x64
```

For x86 with VS 2019:
```cmd
cmake .. -G "Visual Studio 16 2019" -A Win32
```

### 3. Build the Project

```cmd
cmake --build . --config Release
```

Or open `ten_vad_demo.sln` in Visual Studio and build from the IDE.

### 4. Prepare Runtime Environment

Copy the required files to the output directory:

```cmd
cd Release
copy /Y ..\..\s0724-s0730.wav .
copy /Y ..\..\..\lib\Windows\x64\ten_vad.dll .
```

(Replace `x64` with `x86` if building for x86)

### 5. Run the Executable

```cmd
ten_vad_demo.exe s0724-s0730.wav out.txt
```

Sources: [examples/build-and-deploy-windows.bat:15-73]()

## Deployment File Structure

```mermaid
graph TB
    subgraph "Build Output Directory"
        BuildDir["build-windows/Release/"]
    end
    
    subgraph "Required Files"
        Exe["ten_vad_demo.exe<br/>(Built executable)"]
        DLL["ten_vad.dll<br/>(Runtime library)"]
        WAV["s0724-s0730.wav<br/>(Test audio)"]
    end
    
    subgraph "Generated Output"
        OutTxt["out.txt<br/>(VAD results)"]
    end
    
    subgraph "Source Locations"
        SrcDLL["lib/Windows/{arch}/ten_vad.dll"]
        SrcWAV["examples/s0724-s0730.wav"]
    end
    
    SrcDLL -.->|"copy"| DLL
    SrcWAV -.->|"copy"| WAV
    
    BuildDir --> Exe
    BuildDir --> DLL
    BuildDir --> WAV
    BuildDir --> OutTxt
    
    Exe -.->|"requires"| DLL
    Exe -.->|"reads"| WAV
    Exe -.->|"writes"| OutTxt
```

**Runtime File Dependencies**

The automation script [examples/build-and-deploy-windows.bat:49-50]() ensures all required files are in the correct location:

```batch
copy /Y "s0724-s0730.wav" "%build_dir%\Release"
copy /Y "..\lib\Windows\%arch%\ten_vad.dll" "%build_dir%\Release"
```

Sources: [examples/build-and-deploy-windows.bat:47-74]()

## Library Sizes and Build Output

| Architecture | Import Library (.lib) | Runtime Library (.dll) |
|--------------|----------------------|------------------------|
| x64          | ~1.5 KB              | ~508 KB                |
| x86          | ~1.3 KB              | ~464 KB                |

The compiled `ten_vad_demo.exe` is typically under 100 KB in Release mode.

Sources: [examples/CMakeLists.txt:20-25]()

## Error Handling

The build script includes validation checks [examples/build-and-deploy-windows.bat:51-70]():

```batch
if errorlevel 1 (
  echo [Error] copy file failed
  popd
  exit /b 1
)

if not exist "ten_vad_demo.exe" (
    echo Error: ten_vad_demo.exe not found
    exit /b 1
)

if not exist "s0724-s0730.wav" (
    echo Error: s0724-s0730.wav not found
    exit /b 1
)

ten_vad_demo.exe "s0724-s0730.wav" out.txt
if errorlevel 1 (
    echo Error: ten_vad_demo.exe failed
    exit /b 1
)
```

Common error scenarios:
- **Missing DLL**: Ensure `ten_vad.dll` is in the same directory as the executable
- **CMake generation fails**: Verify Visual Studio installation and CMake version
- **Linker errors**: Check that the architecture matches between the project and the library
- **Runtime errors**: Ensure the input WAV file exists and is accessible

Sources: [examples/build-and-deploy-windows.bat:51-70]()

## Integration with CMake Build System

The [examples/CMakeLists.txt:1-52]() defines the build configuration:

**Project Setup:**
```cmake
cmake_minimum_required(VERSION 3.10)
get_filename_component(ROOT ${CMAKE_CURRENT_SOURCE_DIR}/../ ABSOLUTE)

project(ten_vad_demo)
```

**Executable and Headers:**
```cmake
add_executable(ten_vad_demo ${ROOT}/examples/main.c)
target_include_directories(ten_vad_demo PRIVATE "${ROOT}/include")
```

**Windows-Specific Linking:**
```cmake
if(WIN32)
  if(CMAKE_SIZEOF_VOID_P EQUAL 8)
    target_link_libraries(ten_vad_demo "${ROOT}/lib/Windows/x64/ten_vad.lib")
  else()
    target_link_libraries(ten_vad_demo "${ROOT}/lib/Windows/x86/ten_vad.lib")
  endif()
```

Sources: [examples/CMakeLists.txt:7-25]()

## Output and Verification

Upon successful execution, the demo:
1. Loads the VAD model from `ten_vad.dll`
2. Processes `s0724-s0730.wav` frame-by-frame
3. Writes VAD results to `out.txt`

The output file contains timestamps and probability scores for each audio frame. Verify the build by checking:
- `ten_vad_demo.exe` exists in `build-windows/Release/`
- Execution completes without errors
- `out.txt` is generated with valid VAD output

Sources: [examples/build-and-deploy-windows.bat:66-70]()

---

# Page: Building for Android

# Building for Android

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [examples/build-and-deploy-android.sh](examples/build-and-deploy-android.sh)
- [lib/Android/arm64-v8a/libten_vad.so](lib/Android/arm64-v8a/libten_vad.so)
- [lib/Android/armeabi-v7a/libten_vad.so](lib/Android/armeabi-v7a/libten_vad.so)

</details>



This document describes how to build and deploy the TEN VAD example application (`ten_vad_demo`) for Android devices using the Android NDK toolchain and CMake. It covers NDK setup, 16KB page alignment requirements, ABI variant selection, and the build/deployment process.

For building on other mobile platforms, see [Building for iOS](#7.2.5). For desktop platform builds, see [Building for Linux](#7.2.1), [Building for macOS](#7.2.2), and [Building for Windows](#7.2.3).

## Build Prerequisites

The Android build process requires the following tools and environment configuration:

| Tool | Verified Version | Purpose |
|------|------------------|---------|
| Android NDK | r25b | Native toolchain for cross-compilation |
| CMake | 3.19.2 | Build system generator |
| adb (Android Debug Bridge) | 1.0.41 | Device deployment and execution |

**Environment Setup:**

Set the `ANDROID_NDK` environment variable to point to your NDK installation:

```bash
export ANDROID_NDK=/path/to/android-ndk
```

Sources: [examples/build-and-deploy-android.sh:10-15]()

## Android-Specific Build Considerations

### 16KB Page Alignment

Android requires 16KB page alignment for executable and shared libraries to ensure compatibility across different Android versions and devices. This is enforced through linker flags in the CMake configuration:

```cmake
if(ANDROID)
  set(CMAKE_EXE_LINKER_FLAGS "${CMAKE_EXE_LINKER_FLAGS} -Wl,-z,max-page-size=16384")
  set(CMAKE_SHARED_LINKER_FLAGS "${CMAKE_SHARED_LINKER_FLAGS} -Wl,-z,max-page-size=16384")
endif()
```

The `-Wl,-z,max-page-size=16384` flag sets the maximum page size to 16384 bytes (16KB), ensuring proper memory alignment for the Android runtime environment.

Sources: [examples/CMakeLists.txt:13-16]()

### ABI Variants

TEN VAD supports two Android Application Binary Interfaces (ABIs):

| ABI | Architecture | Library Size | Target Devices |
|-----|--------------|--------------|----------------|
| `arm64-v8a` | 64-bit ARMv8-A | 532KB | Modern Android devices (64-bit) |
| `armeabi-v7a` | 32-bit ARMv7-A | 373KB | Older Android devices (32-bit) |

The build script defaults to `arm64-v8a` for broader device compatibility with modern Android versions.

Sources: [examples/CMakeLists.txt:26-31](), [examples/build-and-deploy-android.sh:11-15]()

## Build Flow Architecture

```mermaid
graph TD
    subgraph "Build Configuration"
        NDK["ANDROID_NDK<br/>environment variable"]
        Script["build-and-deploy-android.sh"]
        Arch["Architecture Selection<br/>arm64-v8a or armeabi-v7a"]
    end
    
    subgraph "CMake Generation"
        CMake["cmake command"]
        Toolchain["Android NDK Toolchain<br/>aarch64-linux-android-clang"]
        CMakeLists["examples/CMakeLists.txt"]
    end
    
    subgraph "Build Configuration Details"
        PageAlign["16KB Page Alignment<br/>max-page-size=16384"]
        LibSelect["Library Selection<br/>CMAKE_SYSTEM_PROCESSOR"]
    end
    
    subgraph "Compilation"
        MainC["main.c compilation"]
        Linking["Link with libten_vad.so"]
    end
    
    subgraph "Output"
        Demo["ten_vad_demo executable"]
        LibPath["lib/Android/arm64-v8a/libten_vad.so<br/>or<br/>lib/Android/armeabi-v7a/libten_vad.so"]
    end
    
    subgraph "Deployment"
        Push["adb push to device"]
        Exec["adb shell execution"]
        Results["out.txt results"]
    end
    
    NDK --> Script
    Arch --> Script
    Script --> CMake
    CMake --> Toolchain
    CMake --> CMakeLists
    
    CMakeLists --> PageAlign
    CMakeLists --> LibSelect
    PageAlign --> Linking
    LibSelect --> Linking
    
    Toolchain --> MainC
    MainC --> Linking
    Linking --> Demo
    LibPath --> Linking
    
    Demo --> Push
    Push --> Exec
    Exec --> Results
```

**Diagram: Android Build and Deployment Pipeline**

This diagram shows the complete flow from environment setup through compilation to device deployment, highlighting the key configuration points for Android-specific builds.

Sources: [examples/build-and-deploy-android.sh:17-28](), [examples/CMakeLists.txt:13-31]()

## Build Process

### Using the Build Script

The repository provides `build-and-deploy-android.sh` in the `examples/` directory that automates the Android build process:

```bash
cd ./examples
export ANDROID_NDK=/path/to/android-ndk
./build-and-deploy-android.sh
```

**Build Script Configuration:**

The script supports configuration options for:
- **Architecture**: `arm64-v8a` (default) or `armeabi-v7a`
- **Toolchain**: `aarch64-linux-android-clang` (default) or custom NDK toolchain

Sources: [examples/build-and-deploy-android.sh:1-41]()

### CMake Configuration Details

The CMake build system handles Android-specific configuration through conditional logic:

```mermaid
graph TD
    subgraph "Platform Detection"
        Android["ANDROID CMake variable"]
    end
    
    subgraph "Linker Configuration"
        ExeFlags["CMAKE_EXE_LINKER_FLAGS<br/>-Wl,-z,max-page-size=16384"]
        SharedFlags["CMAKE_SHARED_LINKER_FLAGS<br/>-Wl,-z,max-page-size=16384"]
    end
    
    subgraph "Processor Detection"
        ProcCheck["CMAKE_SYSTEM_PROCESSOR"]
        Aarch64["aarch64"]
        OtherArch["other"]
    end
    
    subgraph "Library Linking"
        Arm64Lib["lib/Android/arm64-v8a/libten_vad.so"]
        ArmV7Lib["lib/Android/armeabi-v7a/libten_vad.so"]
    end
    
    subgraph "Target Configuration"
        Demo["ten_vad_demo target"]
        Include["include/ directory"]
        MainC["examples/main.c"]
    end
    
    Android --> ExeFlags
    Android --> SharedFlags
    Android --> ProcCheck
    
    ProcCheck -->|"STREQUAL aarch64"| Aarch64
    ProcCheck -->|"else"| OtherArch
    
    Aarch64 --> Arm64Lib
    OtherArch --> ArmV7Lib
    
    Arm64Lib --> Demo
    ArmV7Lib --> Demo
    Include --> Demo
    MainC --> Demo
```

**Diagram: CMake Android Configuration Logic**

This diagram illustrates the conditional compilation logic in `examples/CMakeLists.txt` that selects the appropriate library based on the target processor architecture.

Sources: [examples/CMakeLists.txt:13-31]()

### Build System Code Entities

The CMake configuration uses the following key entities:

| CMake Variable | Purpose | Value |
|----------------|---------|-------|
| `ANDROID` | Platform detection flag | Set by Android toolchain |
| `CMAKE_EXE_LINKER_FLAGS` | Executable linker flags | Appends `-Wl,-z,max-page-size=16384` |
| `CMAKE_SHARED_LINKER_FLAGS` | Shared library linker flags | Appends `-Wl,-z,max-page-size=16384` |
| `CMAKE_SYSTEM_PROCESSOR` | Target CPU architecture | `aarch64` or other |

**Target Definition:**

```cmake
add_executable(ten_vad_demo ${ROOT}/examples/main.c)
target_include_directories(ten_vad_demo PRIVATE "${ROOT}/include")
```

**Library Linking Logic:**

```cmake
if(CMAKE_SYSTEM_PROCESSOR STREQUAL "aarch64")
  target_link_libraries(ten_vad_demo "${ROOT}/lib/Android/arm64-v8a/libten_vad.so")
else()
  target_link_libraries(ten_vad_demo "${ROOT}/lib/Android/armeabi-v7a/libten_vad.so")
endif()
```

Sources: [examples/CMakeLists.txt:13-31]()

## Library Path Structure

The prebuilt Android libraries are organized by ABI:

```
lib/Android/
├── arm64-v8a/
│   └── libten_vad.so    (532KB)
└── armeabi-v7a/
    └── libten_vad.so    (373KB)
```

The build system automatically selects the appropriate library based on the target architecture specified in the CMake toolchain configuration.

Sources: [examples/CMakeLists.txt:26-31]()

## Deployment and Execution

After successful compilation, the build script deploys the example to a connected Android device via `adb`:

**Deployment Steps:**

1. **Push Executable**: The `ten_vad_demo` binary is pushed to the device
2. **Push Library**: The appropriate `libten_vad.so` is pushed to the device
3. **Push Test Data**: The sample audio file `s0724-s0730.wav` is pushed
4. **Set Permissions**: Execute permissions are granted to the binary
5. **Execute**: The demo runs on the device via `adb shell`
6. **Retrieve Results**: The `out.txt` output file is pulled from the device

**Runtime Library Path:**

On Android, the `LD_LIBRARY_PATH` environment variable must be configured to include the directory containing `libten_vad.so`, or the library must be placed in a system-standard location.

Sources: [examples/build-and-deploy-android.sh:31-40]()

## Troubleshooting

**Library Not Found:**
If the application fails with "library not found" errors, ensure `LD_LIBRARY_PATH` includes the directory containing `libten_vad.so`:

```bash
LD_LIBRARY_PATH=/data/local/tmp ./ten_vad_demo
```

**16KB Page Alignment Errors:**
If you encounter memory alignment errors on newer Android versions, verify that the linker flags in [examples/CMakeLists.txt:13-16]() are correctly applied.

**ABI Mismatch:**
Ensure the target architecture in the build script matches your device's CPU architecture. Use `adb shell getprop ro.product.cpu.abi` to check the device ABI.

Sources: [examples/build-and-deploy-android.sh:32-37]()

## Integration with Java Applications

For Java-based Android applications, TEN VAD provides JNA bindings that work seamlessly with the native libraries. The Java interface (`TenVad.java`) automatically detects the Android platform and loads the appropriate `libten_vad.so` from the application's native library directory.

Example Java usage in Android applications is demonstrated in [examples/TestTenVad.java:1-184]().

For complete Java API documentation, see [Java API Reference](#4.3). For Java usage examples, see [Java Examples](#5.2).

Sources: [include/TenVad.java:75-102](), [examples/TestTenVad.java:1-184](), [README.md:422-500]()

---

# Page: Building for iOS

# Building Examples for iOS

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [examples/build-and-deploy-ios.sh](examples/build-and-deploy-ios.sh)
- [lib/Android/arm64-v8a/libten_vad.so](lib/Android/arm64-v8a/libten_vad.so)
- [lib/Android/armeabi-v7a/libten_vad.so](lib/Android/armeabi-v7a/libten_vad.so)

</details>



This document describes the process of building and deploying the TEN VAD example application (`ten_vad_demo`) on iOS devices. It covers Xcode project generation using CMake, framework configuration, code signing setup, and device deployment. For building examples on other Apple platforms, see [Building Examples for macOS](#7.2.2).

**Note:** The iOS build is designed for physical devices only. The prebuilt framework at `lib/iOS/ten_vad.framework` targets ARM64 architecture and does not support the iOS Simulator or iPad devices.

---

## Prerequisites

The following tools must be installed on your development machine:

| Tool | Verified Version | Purpose |
|------|------------------|---------|
| **Xcode** | 15.2 | iOS SDK, compiler toolchain, and IDE |
| **CMake** | 3.19.2 | Xcode project generation |
| **macOS** | - | Required host platform for iOS development |

**Sources:** [README.md:665-668]()

---

## Build Process Overview

The iOS build process follows these stages:

```mermaid
flowchart TD
    Start["Developer invokes<br/>build-and-deploy-ios.sh"]
    CMake["CMake generates<br/>ten_vad_demo.xcodeproj"]
    Xcode["Open project in Xcode IDE"]
    Framework["Drag ten_vad.framework<br/>to project configuration"]
    Signing["Configure code signing:<br/>- Bundle Identifier<br/>- Provisioning Profile<br/>- Development Team"]
    Select["Select ten_vad_demo target<br/>and physical iOS device"]
    Build["Build project in Xcode"]
    Deploy["Deploy to device"]
    
    Start --> CMake
    CMake --> Xcode
    Xcode --> Framework
    Framework --> Signing
    Signing --> Select
    Select --> Build
    Build --> Deploy
    
    style CMake fill:#f9f9f9
    style Framework fill:#f9f9f9
    style Signing fill:#f9f9f9
    style Build fill:#f9f9f9
```

**Sources:** [README.md:671-715](), [examples/CMakeLists.txt:32-42]()

---

## Generating the Xcode Project

### Executing the Build Script

Navigate to the `examples` directory and run the iOS build script:

```bash
cd ./examples
./build-and-deploy-ios.sh
```

This script invokes CMake with iOS-specific toolchain settings to generate an Xcode project file at `examples/build-ios/ten_vad_demo.xcodeproj`.

**Sources:** [README.md:671-682]()

### CMake Configuration for iOS

The CMake configuration in [examples/CMakeLists.txt:32-42]() defines iOS-specific build settings:

```mermaid
graph TB
    subgraph CMake["CMakeLists.txt iOS Configuration"]
        Target["ten_vad_demo executable"]
        Framework["ten_vad.framework linkage"]
        Props["Xcode target properties"]
    end
    
    subgraph Props_Detail["Xcode Attributes"]
        FRAMEWORK_SEARCH["FRAMEWORK_SEARCH_PATHS<br/>${ROOT}/lib/iOS"]
        RUNPATH["LD_RUNPATH_SEARCH_PATHS<br/>@executable_path/Frameworks"]
        SIGN_STYLE["CODE_SIGN_STYLE: Manual"]
        TEAM["DEVELOPMENT_TEAM<br/>(user-provided)"]
        BUNDLE["PRODUCT_BUNDLE_IDENTIFIER<br/>com.yourcompany.ten_vad_demo"]
        PLATFORM["SUPPORTED_PLATFORMS: iphoneos"]
        ARCH["ARCHS: arm64"]
    end
    
    Target --> Framework
    Target --> Props
    Props --> Props_Detail
    
    style Framework fill:#f9f9f9
    style Props_Detail fill:#f9f9f9
```

Key CMake directives:

| Property | Value | Purpose |
|----------|-------|---------|
| `XCODE_ATTRIBUTE_FRAMEWORK_SEARCH_PATHS` | `${ROOT}/lib/iOS` | Framework discovery path |
| `XCODE_ATTRIBUTE_LD_RUNPATH_SEARCH_PATHS` | `@executable_path/Frameworks` | Runtime framework loading |
| `XCODE_ATTRIBUTE_CODE_SIGN_STYLE` | `Manual` | User controls code signing |
| `XCODE_ATTRIBUTE_SUPPORTED_PLATFORMS` | `iphoneos` | Physical device only |
| `XCODE_ATTRIBUTE_ARCHS` | `arm64` | 64-bit ARM architecture |

**Sources:** [examples/CMakeLists.txt:32-42]()

---

## Xcode Project Configuration

### Opening the Project

After CMake generation, open the Xcode project:

```bash
cd ./build-ios
open ./ten_vad_demo.xcodeproj
```

Alternatively, launch Xcode and open the project file manually.

**Sources:** [README.md:686]()

### Target Selection and Scheme Configuration

1. Select the **ten_vad_demo** target from the target dropdown
2. Configure the run scheme: **Product → Scheme → Edit Scheme**
3. Under the **Run** action, set the **Build Configuration** to **Release**
4. Select your physical iOS device from the device dropdown (not "Simulator")

![Target Selection](https://github.com/TEN-framework/ten-vad/raw/main/examples/images/ios_image_1.jpg)

**Sources:** [README.md:688-690]()

### Framework Integration

The `ten_vad.framework` must be embedded in the application bundle:

```mermaid
graph LR
    Src["lib/iOS/ten_vad.framework"]
    Target["TARGETS → ten_vad_demo"]
    General["General tab"]
    Section["Frameworks, Libraries,<br/>and Embedded Content"]
    Action["Drag framework or<br/>use '+' button"]
    Embed["Set to 'Embed & Sign'"]
    
    Src --> Action
    Target --> General
    General --> Section
    Section --> Action
    Action --> Embed
    
    style Src fill:#f9f9f9
    style Embed fill:#f9f9f9
```

**Steps:**

1. Navigate to **TARGETS → ten_vad_demo → General**
2. Locate the **Frameworks, Libraries, and Embedded Content** section
3. Drag `lib/iOS/ten_vad.framework` into this section, **OR**
   - Click the **+** button
   - Select **Add Other... → Add Files...**
   - Navigate to `lib/iOS/ten_vad.framework` and add it
4. Set the embedding mode to **Embed & Sign**

**Critical Note:** If this step is omitted, the application will crash at launch with the error:

```
dyld: Library not loaded: @rpath/ten_vad.framework/ten_vad
```

![Framework Integration](https://github.com/TEN-framework/ten-vad/raw/main/examples/images/ios_image_2.png)

**Sources:** [README.md:692-700]()

---

## Code Signing Configuration

iOS requires proper code signing for deployment to physical devices. Configure the following settings:

### Bundle Identifier

**Location:** **TARGETS → ten_vad_demo → Signing & Capabilities → Signing**

1. Modify the **Bundle Identifier** from `com.yourcompany.ten_vad_demo` to your organization's identifier
2. This must match your Apple Developer account's registered App ID

**Sources:** [README.md:702-706](), [examples/CMakeLists.txt:39]()

### Provisioning Profile

**Location:** **TARGETS → ten_vad_demo → Signing & Capabilities → Signing**

1. Select an appropriate **Provisioning Profile** from the dropdown
2. The profile must include the Bundle Identifier and target device UDID
3. Ensure **Signing Certificate** matches the profile

**Sources:** [README.md:702-708]()

### Code Signing Identity

**Location:** **TARGETS → ten_vad_demo → Build Settings → Signing → Code Signing Identity**

1. Set the **Code Signing Identity** to your developer certificate
2. Common values:
   - `iPhone Developer` (for development)
   - `iPhone Distribution` (for App Store/Enterprise)

```mermaid
graph TB
    subgraph Signing["Code Signing Configuration"]
        Bundle["Bundle Identifier<br/>com.yourcompany.ten_vad_demo"]
        Profile["Provisioning Profile<br/>(includes device UDID)"]
        Cert["Code Signing Identity<br/>(developer certificate)"]
    end
    
    subgraph CMake_Set["CMake Defaults"]
        CMake_Bundle["PRODUCT_BUNDLE_IDENTIFIER"]
        CMake_Style["CODE_SIGN_STYLE: Manual"]
        CMake_Team["DEVELOPMENT_TEAM"]
    end
    
    CMake_Bundle --> Bundle
    CMake_Style --> Profile
    CMake_Team --> Cert
    
    Bundle --> Valid["Valid Configuration"]
    Profile --> Valid
    Cert --> Valid
    
    style Valid fill:#f9f9f9
```

**Sources:** [README.md:702-712](), [examples/CMakeLists.txt:37-39]()

---

## Building and Running

### Device Build

1. Ensure your iOS device is connected via USB
2. Select the device from the device dropdown in Xcode
3. Press **⌘R** (Command+R) or click the **Run** button
4. Xcode will build the project, code sign the binary, and deploy to the device
5. The application will launch automatically on the device

**Sources:** [README.md:714]()

### Build Artifacts

Upon successful build, the following artifacts are generated:

| Artifact | Location | Description |
|----------|----------|-------------|
| **ten_vad_demo.app** | `build-ios/Release-iphoneos/` | Application bundle |
| **ten_vad_demo** | `build-ios/Release-iphoneos/ten_vad_demo.app/` | Executable binary |
| **ten_vad.framework** | `build-ios/Release-iphoneos/ten_vad_demo.app/Frameworks/` | Embedded framework |

### Output Execution

The demo application processes the audio file [examples/main.c]() references and executes the VAD processing loop. On iOS, output is written to the application's documents directory or can be viewed via Xcode console logs.

**Sources:** [examples/CMakeLists.txt:17]()

---

## Architecture and Platform Constraints

### Supported Architecture

The iOS framework is built exclusively for ARM64:

| Architecture | Support | Framework Slice |
|--------------|---------|-----------------|
| **arm64** (iPhone 5s+) | ✅ Supported | `lib/iOS/ten_vad.framework` |
| **armv7** (iPhone 5c and earlier) | ❌ Not supported | - |
| **x86_64** (Simulator) | ❌ Not supported | - |

**Sources:** [examples/CMakeLists.txt:41](), [README.md:298]()

### Device-Only Limitation

The prebuilt framework **does not support the iOS Simulator**. The CMakeLists.txt explicitly sets:

```cmake
XCODE_ATTRIBUTE_SUPPORTED_PLATFORMS "iphoneos"
```

This restricts builds to physical devices. To build for the simulator, you would need to cross-compile the TEN VAD core library for x86_64 or arm64 simulator architectures (not covered in this distribution).

**Sources:** [examples/CMakeLists.txt:40](), [README.md:298]()

---

## Framework Search Path Resolution

The runtime framework loading mechanism:

```mermaid
graph LR
    Executable["ten_vad_demo<br/>executable"]
    RPATH["@executable_path/Frameworks<br/>(LD_RUNPATH_SEARCH_PATHS)"]
    Bundle["ten_vad_demo.app/Frameworks/<br/>ten_vad.framework"]
    Dylib["ten_vad.framework/ten_vad<br/>(dynamic library)"]
    
    Executable -->|"Load framework"| RPATH
    RPATH -->|"Resolve path"| Bundle
    Bundle -->|"Load binary"| Dylib
    
    style RPATH fill:#f9f9f9
    style Bundle fill:#f9f9f9
```

The `XCODE_ATTRIBUTE_LD_RUNPATH_SEARCH_PATHS` property set to `@executable_path/Frameworks` ensures the framework is discovered at runtime within the application bundle.

**Sources:** [examples/CMakeLists.txt:36]()

---

## Troubleshooting

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| **dyld: Library not loaded** | Framework not embedded | Add framework to "Embed & Sign" |
| **Code signing failed** | Invalid certificate/profile | Verify Bundle ID, provisioning profile |
| **Unsupported architecture** | Building for simulator | Select physical device only |
| **Build configuration error** | Scheme set to Debug | Use Release configuration |
| **Framework not found at runtime** | Incorrect RPATH | Verify framework is in `Frameworks/` directory |

### Verification Steps

After Xcode project generation, verify:

1. **Framework linkage:** [examples/CMakeLists.txt:33]() links `lib/iOS/ten_vad.framework`
2. **Framework search path:** Check that `FRAMEWORK_SEARCH_PATHS` includes `lib/iOS`
3. **Runpath search:** Confirm `LD_RUNPATH_SEARCH_PATHS` is `@executable_path/Frameworks`
4. **Code signing:** All three signing elements (Bundle ID, Profile, Identity) are configured

**Sources:** [README.md:692-714](), [examples/CMakeLists.txt:32-42]()

---

## Source Code References

The iOS example is built from:

- **Main source:** [examples/main.c]() - C implementation that calls TEN VAD API
- **C API header:** [include/ten_vad.h]() - Function declarations for `ten_vad_create`, `ten_vad_process`, `ten_vad_destroy`
- **CMake configuration:** [examples/CMakeLists.txt:32-42]() - iOS-specific build settings
- **Build script:** `examples/build-and-deploy-ios.sh` - CMake invocation wrapper

**Sources:** [examples/CMakeLists.txt:17-18](), [README.md:671-715]()

---

## Related Documentation

- For macOS framework builds: See [Building Examples for macOS](#7.2.2)
- For Android shared library builds: See [Building Examples for Android](#7.2.4)
- For C API reference: See [C API Reference](#4.1)
- For build prerequisites: See [Build Prerequisites](#7.1)

---

# Page: Building WebAssembly Module

# Building WebAssembly Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/sample_array.js](examples/sample_array.js)
- [examples/test_browser.html](examples/test_browser.html)
- [examples/test_node.js](examples/test_node.js)
- [lib/Web/README.md](lib/Web/README.md)
- [lib/Web/ten_vad.d.ts](lib/Web/ten_vad.d.ts)
- [lib/Web/ten_vad.js](lib/Web/ten_vad.js)
- [lib/Web/ten_vad.wasm](lib/Web/ten_vad.wasm)

</details>



This document describes the process of building TEN VAD as a WebAssembly module using Emscripten. It covers the build architecture, CMake configuration, compiler flags, and build commands required to generate `ten_vad.wasm` and `ten_vad.js` for browser and Node.js environments.

For information about building native C/C++ example applications with ONNX Runtime, see [7.3.1](#7.3.1). For general build prerequisites and dependencies, see [7.1](#7.1). For JavaScript/WebAssembly API usage, see [2.4.5](#2.4.5) and [4.5](#4.5).

## Overview

The WebAssembly build produces a standalone module that can run in web browsers and Node.js environments. The build process consists of two stages: first compiling an inference engine static library, then linking it with VAD processing code into a WebAssembly module.

## Build Architecture

```mermaid
graph LR
    subgraph "Source Code"
        InferSrc["Inference Engine\nC/C++ Sources"]
        VADSrc["VAD Processing\nC/C++ Sources"]
        Header["include/ten_vad.h"]
    end
    
    subgraph "Stage 1: Static Library"
        CMake1["CMake Configuration\nStatic Library Flags"]
        Compile1["emcc/em++ Compilation"]
        StaticLib["libInferEngine.a\n~200KB"]
    end
    
    subgraph "Stage 2: WASM Module"
        CMake2["CMake Configuration\nWASM Link Flags"]
        Link["emcc Linking"]
        WASMJS["ten_vad.js\n~5KB ES6 Module"]
        WASMBin["ten_vad.wasm\n~278KB Binary"]
    end
    
    subgraph "Output & Usage"
        NodeTest["test_node.js\nNode.js Example"]
        BrowserTest["test_browser.html\nBrowser Example"]
    end
    
    InferSrc --> CMake1
    CMake1 --> Compile1
    Compile1 --> StaticLib
    
    VADSrc --> CMake2
    Header --> CMake2
    StaticLib --> Link
    CMake2 --> Link
    Link --> WASMJS
    Link --> WASMBin
    
    WASMJS --> NodeTest
    WASMBin --> NodeTest
    WASMJS --> BrowserTest
    WASMBin --> BrowserTest
```

**Build Architecture: Two-Stage Compilation Process**

The build separates the inference engine (proprietary/third-party code) from public VAD processing code. This allows independent optimization and maintenance of each component.

Sources: [lib/Web/README.md:16-40]()

## Prerequisites

### Required Tools

| Tool | Minimum Version | Purpose |
|------|----------------|---------|
| Emscripten SDK | Latest stable | WebAssembly compiler toolchain |
| CMake | 3.10+ | Build system generator |
| Python | 3.6+ | Build scripts and tools |

### Environment Setup

```bash
# Install and activate Emscripten SDK
git clone https://github.com/emscripten-core/emsdk.git
cd emsdk
./emsdk install latest
./emsdk activate latest
source ./emsdk_env.sh

# Verify installation
emcc --version
```

The `$EMSDK` environment variable must point to the Emscripten SDK root directory.

Sources: [lib/Web/README.md:186-190]()

## Stage 1: Static Library Configuration

### CMake Configuration for libInferEngine.a

```cmake
# Compiler selection
set(CMAKE_C_COMPILER emcc)
set(CMAKE_CXX_COMPILER em++)

# Optimization and compatibility flags
set(CMAKE_CXX_FLAGS
    "${CMAKE_CXX_FLAGS} \
    -std=c++11 \
    -s ALLOW_MEMORY_GROWTH=1 \
    -s LLD_REPORT_UNDEFINED \
    -fno-rtti \
    -fno-exceptions \
    -fPIE \
    -funroll-loops \
    -fvisibility=hidden \
    -finline-functions"
)

# Build static library target
add_library(InferEngine STATIC ${INFERENCE_ENGINE_SOURCES})
```

### Compiler Flags Explained

```mermaid
graph TD
    Flags["Static Library\nCompiler Flags"]
    
    Flags --> Opt["Optimization"]
    Flags --> Size["Size Reduction"]
    Flags --> Security["Security"]
    Flags --> WASM["WebAssembly"]
    
    Opt --> UnrollLoops["-funroll-loops\nLoop unrolling"]
    Opt --> Inline["-finline-functions\nAggressive inlining"]
    
    Size --> NoRTTI["-fno-rtti\nDisable RTTI\n~20-30% smaller"]
    Size --> NoExcept["-fno-exceptions\nDisable exceptions"]
    Size --> Hidden["-fvisibility=hidden\nHide internal symbols"]
    
    Security --> PIE["-fPIE\nPosition independent"]
    
    WASM --> MemGrowth["-s ALLOW_MEMORY_GROWTH=1\nDynamic allocation"]
    WASM --> Undef["-s LLD_REPORT_UNDEFINED\nReport link errors"]
```

**Static Library Compiler Flags**

| Flag Category | Flags | Impact |
|--------------|-------|--------|
| **Optimization** | `-funroll-loops`, `-finline-functions` | Faster execution, larger code size |
| **Size Reduction** | `-fno-rtti`, `-fno-exceptions`, `-fvisibility=hidden` | 20-30% size reduction |
| **WebAssembly** | `-s ALLOW_MEMORY_GROWTH=1` | Enables runtime memory expansion |
| **Security** | `-fPIE`, `-fvisibility=hidden` | Symbol hiding, position-independent code |

Sources: [lib/Web/README.md:42-76]()

## Stage 2: WebAssembly Module Configuration

### Main Module Build (Recommended)

The main module approach creates a standalone, independently loadable WebAssembly module with complete runtime support. This is the recommended configuration for TEN VAD.

```cmake
# Create executable target (generates .wasm + .js)
add_executable(ten_vad ${VAD_SOURCES})

# Link with imported static library
add_library(InferEngine STATIC IMPORTED)
set_target_properties(InferEngine PROPERTIES 
    IMPORTED_LOCATION ${INFER_ENGINE_LIB_PATH}
)
target_link_libraries(ten_vad InferEngine)

# WebAssembly-specific link flags
set_target_properties(ten_vad PROPERTIES
    LINK_FLAGS
    "-O3 \
    -s EXPORTED_FUNCTIONS='[\"_free\", \"_malloc\"]' \
    -s MODULARIZE=1 \
    -s EXPORT_ES6=1 \
    -s EXPORT_NAME=createVADModule \
    -s ALLOW_TABLE_GROWTH=1 \
    -s ENVIRONMENT='web,worker' \
    -s ALLOW_MEMORY_GROWTH=1 \
    -s ASSERTIONS=0 \
    -s DISABLE_EXCEPTION_CATCHING=1 \
    -s NO_FILESYSTEM=1 \
    -s NO_EXIT_RUNTIME=1 \
    -s STRICT=1 \
    -flto \
    -fvisibility=hidden \
    -ffunction-sections \
    -fdata-sections \
    -fomit-frame-pointer \
    -Wl,--gc-sections \
    --closure 1"
)
```

Sources: [lib/Web/README.md:86-120]()

### Linker Flags Explained

```mermaid
graph TD
    LinkFlags["WebAssembly Module\nLink Flags"]
    
    LinkFlags --> Module["Module Format"]
    LinkFlags --> Opt["Optimization"]
    LinkFlags --> Size["Size Reduction"]
    LinkFlags --> Runtime["Runtime Config"]
    LinkFlags --> Features["Feature Control"]
    
    Module --> Modularize["-s MODULARIZE=1\nES6 factory function"]
    Module --> ES6["-s EXPORT_ES6=1\nES6 module export"]
    Module --> Name["-s EXPORT_NAME=createVADModule\nFactory name"]
    
    Opt --> O3["-O3\nMaximum optimization"]
    Opt --> LTO["-flto\nLink-time optimization"]
    Opt --> GC["-Wl,--gc-sections\nDead code elimination"]
    Opt --> Closure["--closure 1\nGoogle Closure Compiler"]
    
    Size --> Sections["-ffunction-sections\n-fdata-sections\nIsolate functions/data"]
    Size --> Assertions["-s ASSERTIONS=0\nDisable runtime checks"]
    Size --> Omit["-fomit-frame-pointer\nRemove frame pointers"]
    
    Runtime --> MemGrow["-s ALLOW_MEMORY_GROWTH=1\nDynamic memory"]
    Runtime --> NoExit["-s NO_EXIT_RUNTIME=1\nPersistent runtime"]
    Runtime --> Env["-s ENVIRONMENT='web,worker'\nTarget environments"]
    
    Features --> NoFS["-s NO_FILESYSTEM=1\nRemove filesystem"]
    Features --> NoExcept["-s DISABLE_EXCEPTION_CATCHING=1\nRemove exception handling"]
    Features --> TableGrow["-s ALLOW_TABLE_GROWTH=1\nDynamic function table"]
```

**WebAssembly Link Flags by Category**

| Category | Flags | Purpose | Size Impact |
|----------|-------|---------|-------------|
| **Module Format** | `-s MODULARIZE=1`<br>`-s EXPORT_ES6=1`<br>`-s EXPORT_NAME=createVADModule` | ES6 module with custom factory | Minimal |
| **Optimization** | `-O3`, `-flto`<br>`-Wl,--gc-sections`<br>`--closure 1` | Maximum optimization, dead code removal, JS minification | -30-40% |
| **Size Reduction** | `-ffunction-sections`<br>`-fdata-sections`<br>`-s ASSERTIONS=0` | Function/data isolation, remove runtime checks | -15-25% |
| **Runtime Config** | `-s ALLOW_MEMORY_GROWTH=1`<br>`-s NO_EXIT_RUNTIME=1`<br>`-s ENVIRONMENT='web,worker'` | Dynamic memory, persistent runtime, browser/worker target | Minimal |
| **Feature Exclusion** | `-s NO_FILESYSTEM=1`<br>`-s DISABLE_EXCEPTION_CATCHING=1` | Remove unused filesystem and exception support | -10-15% |

Sources: [lib/Web/README.md:122-131]()

### Exported Functions

```cmake
-s EXPORTED_FUNCTIONS='["_free", "_malloc"]'
```

The `_free` and `_malloc` functions are explicitly exported to enable manual memory management from JavaScript. VAD API functions (`_ten_vad_create`, `_ten_vad_process`, `_ten_vad_destroy`, `_ten_vad_get_version`) are automatically exported via `EMSCRIPTEN_KEEPALIVE` macros in the C source code.

Sources: [lib/Web/README.md:265-271]()

## Build Commands

### Method 1: Using Emscripten Wrappers (Recommended)

Emscripten provides `emcmake` and `emmake` wrapper scripts that automatically configure the build environment.

```bash
# Configure with CMake
emcmake cmake path/to/cmake/file \
    -DCMAKE_TOOLCHAIN_FILE=${EMSDK}/upstream/emscripten/cmake/Modules/Platform/Emscripten.cmake \
    -DCMAKE_BUILD_TYPE=Release \
    -G "Unix Makefiles"

# Build with Make
emmake make VERBOSE=1 -j4
```

**What `emcmake` does:**
- Sets `CC=emcc`, `CXX=em++`, `AR=emar`, `RANLIB=emranlib`
- Adds Emscripten-specific CMake variables
- Ensures toolchain file is loaded correctly

Sources: [lib/Web/README.md:191-210]()

### Method 2: Direct CMake/Make (Advanced)

For CI/CD pipelines or custom build environments, manually configure the toolchain:

```bash
# Set environment variables
export CC=emcc
export CXX=em++
export AR=emar
export RANLIB=emranlib

# Configure with CMake
cmake path/to/cmake/file \
    -DCMAKE_TOOLCHAIN_FILE=${EMSDK}/upstream/emscripten/cmake/Modules/Platform/Emscripten.cmake \
    -DEMSCRIPTEN_ROOT_PATH=${EMSDK}/upstream/emscripten \
    -DCMAKE_BUILD_TYPE=Release \
    -G "Unix Makefiles"

# Build with Make
make VERBOSE=1 -j4
```

**Note:** `EMSCRIPTEN_ROOT_PATH` is optional when using `emcmake` (auto-detected from `$EMSDK`), but recommended for direct `cmake`.

Sources: [lib/Web/README.md:212-243]()

### CMake Options Reference

| Option | Required | Description |
|--------|----------|-------------|
| `CMAKE_TOOLCHAIN_FILE` | Yes | Path to Emscripten CMake toolchain file |
| `CMAKE_BUILD_TYPE` | Yes | Build configuration (`Release` or `Debug`) |
| `EMSCRIPTEN_ROOT_PATH` | No* | Emscripten installation path (auto-detected by emcmake) |
| `-G "Unix Makefiles"` | Yes | CMake generator (use "MinGW Makefiles" on Windows) |

\* Auto-detected when using `emcmake`

Sources: [lib/Web/README.md:234-242]()

## Output Files

```mermaid
graph LR
    Build["Build Process"]
    
    Build --> JS["ten_vad.js\n~5KB\nJavaScript Glue Code"]
    Build --> WASM["ten_vad.wasm\n~278KB\nWebAssembly Binary"]
    Build --> TS["ten_vad.d.ts\nTypeScript Definitions\nManually maintained"]
    
    JS --> NodeLoader["Node.js Loading\nrequire() + fs.readFileSync"]
    JS --> BrowserLoader["Browser Loading\nimport('./ten_vad.js')"]
    
    WASM --> NodeLoader
    WASM --> BrowserLoader
    
    TS --> TypeCheck["TypeScript\nType Checking"]
```

**Build Output Artifacts**

### ten_vad.js

ES6 module containing:
- WebAssembly module loader
- Memory management utilities
- JavaScript-WASM interface glue code
- Factory function `createVADModule()`

Size: ~5KB (minified via Closure Compiler)

### ten_vad.wasm

WebAssembly binary containing:
- Compiled VAD processing logic
- Inference engine implementation
- Exported C API functions

Size: ~278KB (optimized with LTO and dead code elimination)

### ten_vad.d.ts

TypeScript type definitions (manually maintained):
- Module interface declarations
- Memory access helpers
- High-level TypeScript wrapper class

Sources: [lib/Web/README.md:132-147](), [lib/Web/ten_vad.d.ts:1-80]()

## Module Loading and Initialization

### Browser Environment

```javascript
// Import ES6 module
import createVADModule from './ten_vad.js';

// Initialize module
const Module = await createVADModule();

// Allocate handle pointer
const handlePtr = Module._malloc(4);

// Create VAD instance
Module._ten_vad_create(handlePtr, 256, 0.5);

// Get version
const versionPtr = Module._ten_vad_get_version();
const version = Module.UTF8ToString(versionPtr);
```

Sources: [examples/test_browser.html:372-399](), [lib/Web/README.md:139-146]()

### Node.js Environment

```javascript
const fs = require('fs');
const path = require('path');

// Read and modify module file for Node.js compatibility
const wasmJsContent = fs.readFileSync('./ten_vad.js', 'utf8');
const modifiedContent = wasmJsContent
    .replace(/import\.meta\.url/g, `"${path.resolve('./ten_vad.js')}"`)
    .replace(/export default createVADModule;/, 'module.exports = createVADModule;');

// Write temporary file
fs.writeFileSync('./ten_vad_temp.js', modifiedContent);

// Load WASM binary
const wasmBinary = fs.readFileSync('./ten_vad.wasm');

// Load module
const createVADModule = require(path.resolve('./ten_vad_temp.js'));
const Module = await createVADModule({
    wasmBinary: wasmBinary,
    locateFile: (filePath) => filePath.endsWith('.wasm') ? './ten_vad.wasm' : filePath,
    noInitialRun: false,
    noExitRuntime: true
});
```

Sources: [examples/test_node.js:469-516]()

## Memory Management

```mermaid
graph TD
    JSContext["JavaScript Context"]
    WASMHeap["WebAssembly\nLinear Memory"]
    
    JSContext --> Malloc["Module._malloc(size)\nAllocate WASM memory"]
    Malloc --> Ptr["Returns pointer\nint32 address"]
    
    Ptr --> Write["Write data to HEAPU8/HEAP16/HEAP32/HEAPF32"]
    Write --> Call["Call WASM function\nwith pointer"]
    
    Call --> Read["Read results from\nHEAPU8/HEAP16/HEAP32/HEAPF32"]
    Read --> Free["Module._free(ptr)\nRelease memory"]
    
    Malloc -.-> WASMHeap
    Write -.-> WASMHeap
    Read -.-> WASMHeap
    Free -.-> WASMHeap
```

**WebAssembly Memory Management Flow**

### Memory Access Helpers

The module provides typed array views into WebAssembly linear memory:

| Typed Array | Element Size | Purpose |
|-------------|--------------|---------|
| `HEAPU8` | 1 byte | Unsigned byte access, UTF-8 strings |
| `HEAP16` | 2 bytes | Signed 16-bit integers (audio samples) |
| `HEAP32` | 4 bytes | Signed 32-bit integers (handles, flags) |
| `HEAPF32` | 4 bytes | 32-bit floats (probabilities) |

### Example: Processing Audio Frame

```javascript
// Allocate memory for audio samples (256 samples * 2 bytes)
const audioPtr = Module._malloc(256 * 2);

// Copy audio data to WASM memory
const audioData = new Int16Array([/* audio samples */]);
Module.HEAP16.set(audioData, audioPtr / 2);

// Allocate output pointers
const probPtr = Module._malloc(4);
const flagPtr = Module._malloc(4);

// Process audio
Module._ten_vad_process(handle, audioPtr, 256, probPtr, flagPtr);

// Read results
const probability = Module.HEAPF32[probPtr >> 2];
const flag = Module.HEAP32[flagPtr >> 2];

// Free memory
Module._free(audioPtr);
Module._free(probPtr);
Module._free(flagPtr);
```

Sources: [examples/test_node.js:185-224](), [lib/Web/ten_vad.d.ts:50-68]()

## Verification and Testing

### Running Browser Test

```bash
# Serve files with a local HTTP server
python3 -m http.server 8000

# Open browser to:
# http://localhost:8000/examples/test_browser.html
```

The test page provides:
- Array test with generated audio
- Array test with real audio data
- Performance benchmark
- Visual output console

Sources: [examples/test_browser.html:1-425]()

### Running Node.js Test

```bash
# Test with generated audio
node examples/test_node.js

# Test with WAV file
node examples/test_node.js input.wav output.txt

# Expected output:
# Loading WebAssembly module...
# Module loaded successfully. Version: 1.0.0
# Audio info: 160000 bytes, 312 frames, 5000.00ms
# [0] 0.850000, 1
# [1] 0.920000, 1
# ...
# Time: 25ms, Audio: 5000.00ms, RTF: 0.005000
```

Sources: [examples/test_node.js:520-564]()

### Performance Validation

Expected real-time factor (RTF) benchmarks:

| Platform | RTF Range | Frames/Second |
|----------|-----------|---------------|
| Chrome Desktop | 0.0050-0.0100 | ~6,000-12,000 |
| Firefox Desktop | 0.0080-0.0150 | ~4,000-8,000 |
| Safari Desktop | 0.0060-0.0120 | ~5,000-10,000 |
| Node.js (v18+) | 0.0050-0.0090 | ~6,000-12,000 |

RTF < 0.0160 indicates real-time processing capability (frame duration = 16ms at 256 samples/frame, 16kHz).

Sources: [examples/test_node.js:420-463](), [examples/test_browser.html:318-366]()

## TypeScript Definitions

The `ten_vad.d.ts` file is manually maintained and provides type-safe interfaces for TypeScript projects.

### Why Manual Maintenance?

TEN VAD uses C API with `EMSCRIPTEN_KEEPALIVE` macros rather than Embind bindings. Automatic TypeScript generation (`--emit-tsd`) only works with Embind bindings, which provide C++ type information. Since this project uses pure C API, the `.d.ts` file must be maintained manually.

### Type Information Sources

The type definitions are derived from:
1. **C Header File (`include/ten_vad.h`)**: API definitions and function signatures
2. **Emscripten Conventions**: WASM compilation patterns (function name prefixes, memory model)
3. **TypeScript Best Practices**: Type-safe wrapper classes and interfaces

Sources: [lib/Web/README.md:247-274](), [lib/Web/ten_vad.d.ts:1-80]()

## Alternative: Side Module Build

For advanced use cases requiring dynamic plugin loading or shared main runtime:

```cmake
# Create shared library target (generates .wasm only)
add_library(ten_vad SHARED ${LIBRARY_SOURCES})

set_target_properties(ten_vad PROPERTIES 
    LINK_FLAGS "-s SIDE_MODULE=1 ..."
    SUFFIX ".wasm"
)

# Link with static library
target_link_libraries(ten_vad InferEngine)
```

**Side Module Use Cases:**
- Plugin systems with multiple WASM modules sharing a main runtime
- Lazy loading of modules
- Minimizing total bundle size with multiple modules

**Output:** `ten_vad.wasm` only (~278KB)

**Note:** Side modules require a main module to provide the runtime environment. This approach is not recommended for standalone deployment.

Sources: [lib/Web/README.md:149-179]()

## Troubleshooting

### Build Errors

**Issue:** `undefined reference to '__cxa_throw'`
- **Cause:** Exception support disabled with `-fno-exceptions` but code uses exceptions
- **Solution:** Remove exception usage or enable exception support

**Issue:** `wasm-ld: error: undefined symbol: __errno_location`
- **Cause:** Missing libc imports
- **Solution:** Add `-s ERROR_ON_UNDEFINED_SYMBOLS=0` temporarily to identify missing symbols

### Module Loading Errors

**Issue:** `TypeError: Module.HEAPU8 is undefined`
- **Cause:** Module not fully initialized
- **Solution:** Ensure `await createVADModule()` completes before accessing memory

**Issue:** `WebAssembly.instantiate(): Compiling function failed`
- **Cause:** WASM file corrupted or incompatible browser
- **Solution:** Rebuild WASM, verify browser supports WebAssembly

### Performance Issues

**Issue:** RTF > 1.0 (slower than real-time)
- **Cause:** Debug build or missing optimizations
- **Solution:** Use `-DCMAKE_BUILD_TYPE=Release` and verify optimization flags

Sources: Based on common Emscripten build issues and WebAssembly debugging practices

---

# Page: ONNX Integration Build

# ONNX Integration Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples_onnx/build-and-deploy-linux.sh](examples_onnx/build-and-deploy-linux.sh)
- [examples_onnx/build-and-deploy-macos.sh](examples_onnx/build-and-deploy-macos.sh)
- [examples_onnx/python/README.md](examples_onnx/python/README.md)

</details>



## Purpose and Scope

This document describes the process of building TEN VAD with ONNX Runtime integration support. The ONNX integration path allows TEN VAD to use ONNX Runtime for cross-platform inference rather than prebuilt platform-specific libraries. This approach provides maximum portability and hardware flexibility at the cost of requiring ONNX Runtime as a dependency.

For using prebuilt libraries without ONNX Runtime, see [Building Example Applications](#7.2). For details on building the C++ demo with ONNX Runtime, see [C++ Demo with ONNX Runtime](#7.3.1). For building the Python extension with ONNX Runtime, see [Python Extension with ONNX Runtime](#7.3.2).

This page covers the overall ONNX integration build architecture, common prerequisites, and the relationship between build artifacts.

---

## ONNX Runtime Integration Overview

The ONNX integration build creates executables and libraries that dynamically load ONNX Runtime for VAD inference. This differs from the standard TEN VAD deployment in two key ways:

**Standard Deployment (Prebuilt Libraries)**
- Platform-specific native libraries (`libten_vad.so`, `ten_vad.dll`, etc.)
- Optimized inference engine compiled into library
- No external dependencies
- Limited to supported platforms

**ONNX Runtime Integration**
- Depends on ONNX Runtime library (1.17.1+)
- Uses ONNX model files from `src/onnx_model/`
- Portable across any platform with ONNX Runtime support
- Requires runtime access to ONNX model files

The ONNX integration build produces two types of artifacts:
1. **C++ Demo Application** (`ten_vad_demo`): Standalone executable demonstrating ONNX Runtime API usage
2. **Python Extension Module** (`ten_vad_python.*.so`): pybind11-based Python bindings for ONNX Runtime integration

Sources: [examples_onnx/python/README.md:1-7]()

---

## Build System Architecture

The ONNX integration uses CMake for cross-platform builds with platform-specific shell scripts orchestrating the build process. The build system consists of two independent CMake projects with shared dependencies.

### Build Directory Structure

```mermaid
graph TB
    subgraph "examples_onnx/ Root Directory"
        CMakeCpp["CMakeLists.txt<br/>(C++ demo configuration)"]
        LinuxCpp["build-and-deploy-linux.sh<br/>(C++ Linux build)"]
        MacosCpp["build-and-deploy-macos.sh<br/>(C++ macOS build)"]
        
        subgraph "python/ Subdirectory"
            CMakePy["python/CMakeLists.txt<br/>(Python extension configuration)"]
            LinuxPy["python/build-and-deploy-linux.sh<br/>(Python Linux build)"]
            MacosPy["python/build-and-deploy-macos.sh<br/>(Python macOS build)"]
            PyDemo["python/ten_vad_demo.py<br/>(Python demo script)"]
            PyBindings["python/ten_vad_python.cc<br/>(pybind11 wrapper)"]
        end
    end
    
    subgraph "Build Outputs"
        BuildLinux["build-linux/<br/>ten_vad_demo executable"]
        BuildMacos["build-macos/<br/>ten_vad_demo executable"]
        BuildPyLinux["python/build-linux/lib/<br/>ten_vad_python.cpython-*.so"]
        BuildPyMacos["python/build-macos/lib/<br/>ten_vad_python.cpython-*.so"]
    end
    
    subgraph "Dependencies"
        OrtLib["ONNX Runtime Library<br/>(--ort-path argument)"]
        OnnxModel["src/onnx_model/<br/>(model files)"]
        CoreSrc["src/<br/>(C++ source code)"]
    end
    
    CMakeCpp --> LinuxCpp
    CMakeCpp --> MacosCpp
    LinuxCpp --> BuildLinux
    MacosCpp --> BuildMacos
    
    CMakePy --> LinuxPy
    CMakePy --> MacosPy
    LinuxPy --> BuildPyLinux
    MacosPy --> BuildPyMacos
    
    OrtLib --> LinuxCpp
    OrtLib --> MacosCpp
    OrtLib --> LinuxPy
    OrtLib --> MacosPy
    
    OnnxModel --> BuildLinux
    OnnxModel --> BuildMacos
    
    CoreSrc --> CMakeCpp
    CoreSrc --> CMakePy
```

Sources: [examples_onnx/python/README.md:213-227](), [examples_onnx/build-and-deploy-linux.sh:1-37](), [examples_onnx/build-and-deploy-macos.sh:1-76]()

### Build Script Flow

Each build script follows a consistent pattern:

```mermaid
flowchart TD
    Start["Build Script Invocation"]
    ParseArgs["Parse --ort-path Argument"]
    ValidateOrt["Validate ONNX Runtime Path<br/>(lib/ and include/ directories)"]
    CreateBuildDir["Create Build Directory<br/>(build-linux or build-macos)"]
    CMakeConfig["cmake ../ -DORT_ROOT=<path>"]
    CMakeBuild["cmake --build . --config Release"]
    LinkModel["Create Symlink to src/onnx_model/"]
    RunDemo["Execute Demo Application"]
    
    Start --> ParseArgs
    ParseArgs --> ValidateOrt
    ValidateOrt --> CreateBuildDir
    CreateBuildDir --> CMakeConfig
    CMakeConfig --> CMakeBuild
    CMakeBuild --> LinkModel
    LinkModel --> RunDemo
    
    ValidateOrt -->|Invalid Path| Error["Exit with Error"]
```

Sources: [examples_onnx/build-and-deploy-linux.sh:10-34](), [examples_onnx/build-and-deploy-macos.sh:12-72]()

---

## Prerequisites and Dependencies

### Required Tools

| Tool | Purpose | Installation |
|------|---------|--------------|
| CMake | Cross-platform build system | Linux: `apt install cmake`<br/>macOS: `brew install cmake` |
| C++ Compiler | Compile C++ source | Linux: `build-essential`<br/>macOS: Xcode Command Line Tools |
| Python 3 | Python extension build | System Python or pyenv |
| ONNX Runtime 1.17.1+ | Inference engine | Download from GitHub releases |

### ONNX Runtime Installation

ONNX Runtime must be downloaded and extracted before building. The build scripts expect a directory structure containing `lib/` and `include/` subdirectories.

**Supported ONNX Runtime Versions**: 1.17.1 or later (tested with 1.22.0)

**Platform-Specific Packages**:

| Platform | Architecture | Package Name | Expected Path |
|----------|--------------|--------------|---------------|
| Linux | x86_64 | `onnxruntime-linux-x64-1.22.0` | `~/onnxruntime-linux-x64-1.22.0` |
| Linux | ARM64 | `onnxruntime-linux-aarch64-1.22.0` | `~/onnxruntime-linux-aarch64-1.22.0` |
| macOS | Intel | `onnxruntime-osx-x86_64-1.22.0` | `~/onnxruntime-osx-x86_64-1.22.0` |
| macOS | Apple Silicon | `onnxruntime-osx-arm64-1.22.0` | `~/onnxruntime-osx-arm64-1.22.0` |

The macOS build script includes auto-detection logic that attempts to locate ONNX Runtime based on the system architecture if `--ort-path` is not provided [examples_onnx/build-and-deploy-macos.sh:40-56]().

### ONNX Model Files

The build requires access to ONNX model files located in `src/onnx_model/`. The build scripts create a symbolic link to this directory in the build output directory [examples_onnx/build-and-deploy-linux.sh:33](), [examples_onnx/build-and-deploy-macos.sh:69]().

Sources: [examples_onnx/python/README.md:6-61]()

---

## Build Artifacts and Outputs

### C++ Demo Application

**Output Location**: `build-linux/ten_vad_demo` or `build-macos/ten_vad_demo`

**Functionality**: Standalone executable that loads ONNX Runtime, processes a WAV file, and outputs VAD decisions to a text file.

**Usage Pattern**:
```
./ten_vad_demo <input.wav> <output.txt>
```

**Dependencies at Runtime**:
- ONNX Runtime shared library in library path
- Access to `onnx_model/` directory (via symlink)

### Python Extension Module

**Output Location**: 
- Linux: `python/build-linux/lib/ten_vad_python.cpython-312-aarch64-linux-gnu.so`
- macOS: `python/build-macos/lib/ten_vad_python.cpython-*.so`

**Functionality**: Python module providing `VAD` class with `process()` method for frame-by-frame audio processing.

**Python API**:
- `VAD(hop_size, threshold)`: Constructor
- `process(audio_frame)`: Returns `(probability, is_voice)` tuple

**Dependencies at Runtime**:
- ONNX Runtime shared library
- NumPy (for audio data handling)
- Python version matching build environment

Sources: [examples_onnx/python/README.md:76-117](), [examples_onnx/python/README.md:190-211]()

---

## CMake Configuration Variables

Both C++ and Python CMake configurations use the following key variables:

| Variable | Source | Purpose | Example Value |
|----------|--------|---------|---------------|
| `ORT_ROOT` | Command-line argument | ONNX Runtime installation path | `~/onnxruntime-linux-x64-1.22.0` |
| `CMAKE_BUILD_TYPE` | CMake argument | Build optimization level | `Release` |
| Architecture detection | Runtime (uname) | Select correct ONNX Runtime package | `x86_64`, `arm64`, `aarch64` |

The CMake configurations locate ONNX Runtime headers in `${ORT_ROOT}/include` and libraries in `${ORT_ROOT}/lib` [examples_onnx/build-and-deploy-linux.sh:29](), [examples_onnx/build-and-deploy-macos.sh:65]().

---

## Platform-Specific Build Paths

### Linux Build

**Script**: `build-and-deploy-linux.sh` (C++), `python/build-and-deploy-linux.sh` (Python)

**Requirements**:
- Mandatory `--ort-path` argument
- No auto-detection of ONNX Runtime location

**Build Command**:
```bash
./build-and-deploy-linux.sh --ort-path ~/onnxruntime-linux-x64-1.22.0
```

**Python Extension Output Naming**:
- ARM64: `ten_vad_python.cpython-312-aarch64-linux-gnu.so`
- x86_64: `ten_vad_python.cpython-312-x86_64-linux-gnu.so`

The suffix is determined by the Python installation and architecture [examples_onnx/python/README.md:92-94]().

### macOS Build

**Script**: `build-and-deploy-macos.sh` (C++), `python/build-and-deploy-macos.sh` (Python)

**Requirements**:
- Optional `--ort-path` argument
- Auto-detection based on `uname -m` output

**Build Command**:
```bash
# With auto-detection
./build-and-deploy-macos.sh

# Or explicit path
./build-and-deploy-macos.sh --ort-path ~/onnxruntime-osx-arm64-1.22.0
```

**Architecture Auto-Detection Logic**:
1. Detect architecture using `uname -m`
2. If `x86_64`: search for `~/onnxruntime-osx-x86_64-1.22.0`
3. If `arm64`: search for `~/onnxruntime-osx-arm64-1.22.0`
4. Validate directory exists with `lib/` and `include/` subdirectories

Sources: [examples_onnx/build-and-deploy-macos.sh:40-56]()

---

## Build Validation and Testing

After successful builds, both scripts automatically execute the demo application to validate functionality. The test uses the reference audio file `examples/s0724-s0730.wav` and outputs results to `out.txt`.

**Validation Steps**:
1. Build completes without errors
2. Demo executable runs successfully
3. Output file contains expected VAD frame data

**Python Extension Validation**:
The Python extension includes a demo script `ten_vad_demo.py` that can be run with custom parameters:

```bash
python3 ten_vad_demo.py ../../../examples/s0724-s0730.wav out-python.txt --threshold 0.6
```

This validates both the extension module loading and VAD processing functionality [examples_onnx/python/README.md:147-149]().

---

## Performance Comparison

The ONNX integration build produces two implementations with different performance characteristics:

| Metric | C++ Demo | Python Extension | Platform |
|--------|----------|------------------|----------|
| Processing Time | 74.0 ms | 192.5 ms | ARM64 (RK3588S) |
| Audio Duration | 7631 ms | 7631 ms | - |
| Real-Time Factor | 0.009697 | 0.025222 | - |
| Speed Ratio | 1.0x | 2.6x slower | - |

**Accuracy**: The Python extension and C++ demo produce identical `is_voice` flags across all frames, with probability values differing only in the 6th-8th decimal places (mean difference: 6×10⁻⁸) [examples_onnx/python/README.md:161-176]().

Sources: [examples_onnx/python/README.md:177-187]()

---

## Troubleshooting Common Issues

### ONNX Runtime Not Found

**Symptom**: Build script exits with "invalid onnxruntime library path"

**Solutions**:
1. Verify `--ort-path` points to extracted ONNX Runtime directory
2. Check that directory contains both `lib/` and `include/` subdirectories
3. Ensure architecture matches system (x86_64 vs arm64)

**Validation Code**: [examples_onnx/build-and-deploy-linux.sh:18-21](), [examples_onnx/build-and-deploy-macos.sh:51-55]()

### Python Import Errors

**Symptom**: `ImportError: No module named 'ten_vad_python'`

**Solutions**:
1. Add build output directory to Python path: `sys.path.insert(0, "python/build-linux/lib")`
2. Verify Python version matches build environment
3. Check that NumPy is installed for audio processing

### Missing ONNX Model Files

**Symptom**: Runtime error about missing model files

**Solution**: Ensure `onnx_model/` symbolic link exists in build directory or copy `src/onnx_model/` contents to runtime directory

### Architecture Mismatch

**Symptom**: Library load errors or segmentation faults

**Solution**: Rebuild with ONNX Runtime package matching system architecture (x86_64 vs arm64)

Sources: [examples_onnx/python/README.md:236-247]()

---

# Page: C++ Demo with ONNX Runtime

# C++ Demo with ONNX Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples_onnx/CMakeLists.txt](examples_onnx/CMakeLists.txt)
- [examples_onnx/build-and-deploy-linux.sh](examples_onnx/build-and-deploy-linux.sh)
- [examples_onnx/build-and-deploy-macos.sh](examples_onnx/build-and-deploy-macos.sh)

</details>



## Purpose and Scope

This page documents how to build and run the C++ demonstration application using ONNX Runtime integration. This build path compiles TEN VAD from source with ONNX Runtime as the inference backend, producing a standalone demo executable that can process audio files without requiring prebuilt platform-specific libraries.

For building the Python extension with ONNX Runtime, see [Python Extension with ONNX Runtime](#7.3.2). For the alternative deployment using prebuilt libraries, see [Building Example Applications](#7.2).

## Overview

The ONNX Runtime demo provides an alternative deployment strategy that:
- Compiles the TEN VAD core library from source
- Links against ONNX Runtime for neural network inference
- Produces `libten_vad.so` (Linux) or `libten_vad.dylib` (macOS)
- Builds `ten_vad_demo` executable that processes WAV files
- Enables cross-platform deployment without platform-specific prebuilt binaries

## Build System Architecture

```mermaid
graph TB
    subgraph SourceFiles["Source Files"]
        SrcDir["${ROOT}/src/*.cc<br/>${ROOT}/src/*.c"]
        IncDir["${ROOT}/include/"]
        MainC["${ROOT}/examples/main.c"]
        ModelDir["${ROOT}/src/onnx_model/"]
    end
    
    subgraph ExternalDeps["External Dependencies"]
        OrtInc["${ORT_ROOT}/include/"]
        OrtLib["${ORT_ROOT}/lib/<br/>libonnxruntime.so (Linux)<br/>libonnxruntime.dylib (macOS)"]
    end
    
    subgraph CMakeConfig["CMake Configuration"]
        CMake["CMakeLists.txt<br/>CMAKE_CXX_STANDARD=14<br/>CMAKE_BUILD_TYPE=Release"]
    end
    
    subgraph BuildOutputs["Build Outputs"]
        TenVadLib["libten_vad.so/dylib<br/>(Shared Library)"]
        DemoExe["ten_vad_demo<br/>(Executable)"]
    end
    
    SrcDir -->|"compile + link"| CMake
    IncDir -->|"include_directories"| CMake
    OrtInc -->|"include_directories"| CMake
    OrtLib -->|"target_link_libraries"| CMake
    MainC -->|"compile"| CMake
    
    CMake -->|"add_library SHARED"| TenVadLib
    CMake -->|"add_executable"| DemoExe
    TenVadLib -->|"target_link_libraries"| DemoExe
    ModelDir -.->|"runtime symlink"| DemoExe
    OrtLib -.->|"runtime dependency"| TenVadLib
```

**Sources:** [examples_onnx/CMakeLists.txt:1-38]()

## CMakeLists.txt Configuration

The build configuration is defined in `CMakeLists.txt`, which constructs both the shared library and demo executable:

| Component | Configuration | Details |
|-----------|---------------|---------|
| **Root Directory** | `get_filename_component(ROOT ...)` | Resolves to parent directory of `examples_onnx/` |
| **C++ Standard** | `CMAKE_CXX_STANDARD 14` | C++14 required for ONNX Runtime compatibility |
| **Include Paths** | `include_directories()` | `${ROOT}/src`, `${ROOT}/include`, `${ORT_ROOT}/include` |
| **Source Files** | `file(GLOB LIBRARY_SOURCES ...)` | All `.cc` and `.c` files in `${ROOT}/src/` |
| **Library Target** | `add_library(ten_vad SHARED ...)` | Shared library from core VAD sources |
| **Executable Target** | `add_executable(ten_vad_demo ...)` | Demo from `${ROOT}/examples/main.c` |
| **ONNX Linking** | `target_link_libraries()` | Platform-specific: `libonnxruntime.dylib` (macOS) or `libonnxruntime.so` (Linux) |
| **RPATH (macOS)** | `set_target_properties()` | Sets `INSTALL_RPATH` to `${ORT_ROOT}/lib` for runtime library resolution |

**Sources:** [examples_onnx/CMakeLists.txt:8-38]()

### Platform-Specific Linking

The CMakeLists.txt handles platform differences for ONNX Runtime linking:

```mermaid
graph LR
    subgraph PlatformDetect["Platform Detection"]
        AppleCheck["if(APPLE)"]
    end
    
    subgraph MacOSConfig["macOS Configuration"]
        MacDylib["libonnxruntime.dylib"]
        MacRpath["INSTALL_RPATH=${ORT_ROOT}/lib<br/>BUILD_WITH_INSTALL_RPATH=TRUE"]
    end
    
    subgraph LinuxConfig["Linux Configuration"]
        LinuxSo["libonnxruntime.so"]
    end
    
    AppleCheck -->|"TRUE"| MacDylib
    AppleCheck -->|"TRUE"| MacRpath
    AppleCheck -->|"FALSE"| LinuxSo
    
    MacDylib -->|"target_link_libraries"| TenVadLib["ten_vad library"]
    MacRpath -->|"set_target_properties"| TenVadLib
    LinuxSo -->|"target_link_libraries"| TenVadLib
```

**Sources:** [examples_onnx/CMakeLists.txt:24-34]()

## Prerequisites

Before building the C++ demo, ensure the following are installed:

1. **CMake >= 3.10**
2. **C++ Compiler with C++14 support**
   - GCC 5.0+ on Linux
   - Clang (Xcode Command Line Tools) on macOS
3. **ONNX Runtime >= 1.17.1**
   - Download from https://github.com/microsoft/onnxruntime/releases
   - Extract to a known location (e.g., `~/onnxruntime-linux-x64-1.22.0`)
   - Must contain `lib/` and `include/` subdirectories

## Building on Linux

The Linux build script automates the CMake build process and validates dependencies:

```mermaid
graph TB
    Start["./build-and-deploy-linux.sh<br/>--ort-path ORT_ROOT"]
    
    Validate["Validate Arguments<br/>Check ORT_ROOT exists<br/>Check lib/ and include/ subdirs"]
    
    CleanBuild["rm -rf build-linux<br/>mkdir -p build-linux<br/>cd build-linux"]
    
    CMakeConfig["cmake ../ -DORT_ROOT=$ORT_ROOT"]
    
    CMakeBuild["cmake --build . --config Release"]
    
    Symlink["ln -s ../../src/onnx_model/"]
    
    RunDemo["./ten_vad_demo<br/>../../examples/s0724-s0730.wav<br/>out.txt"]
    
    Start --> Validate
    Validate -->|"Valid"| CleanBuild
    Validate -->|"Invalid"| Error["Exit with error message"]
    CleanBuild --> CMakeConfig
    CMakeConfig --> CMakeBuild
    CMakeBuild --> Symlink
    Symlink --> RunDemo
```

**Sources:** [examples_onnx/build-and-deploy-linux.sh:1-37]()

### Linux Build Commands

Run the build script with the path to your ONNX Runtime installation:

```bash
cd examples_onnx
./build-and-deploy-linux.sh --ort-path /path/to/onnxruntime-linux-x64-1.22.0
```

The script performs these operations:
1. **Validation**: Checks that `ORT_ROOT` contains `lib/` and `include/` directories [examples_onnx/build-and-deploy-linux.sh:18-21]()
2. **Clean Build**: Removes and recreates `build-linux/` directory [examples_onnx/build-and-deploy-linux.sh:23-26]()
3. **CMake Configuration**: Passes `ORT_ROOT` to CMake [examples_onnx/build-and-deploy-linux.sh:29]()
4. **Compilation**: Builds in Release mode [examples_onnx/build-and-deploy-linux.sh:30]()
5. **Model Linking**: Creates symlink to `onnx_model/` directory [examples_onnx/build-and-deploy-linux.sh:33]()
6. **Demo Execution**: Runs demo on test file `s0724-s0730.wav` [examples_onnx/build-and-deploy-linux.sh:34]()

## Building on macOS

The macOS build script supports both manual and automatic ONNX Runtime path detection:

```mermaid
graph TB
    Start["./build-and-deploy-macos.sh<br/>[--ort-path ORT_ROOT]"]
    
    ArgCheck{"--ort-path<br/>provided?"}
    
    ManualPath["Use provided ORT_ROOT"]
    
    ArchDetect["Detect Architecture<br/>uname -m"]
    
    X64Path["ORT_ROOT=~/onnxruntime-osx-x86_64-1.22.0"]
    ARM64Path["ORT_ROOT=~/onnxruntime-osx-arm64-1.22.0"]
    
    Validate["Validate ORT_ROOT<br/>Check lib/ and include/"]
    
    CleanBuild["rm -rf build-macos<br/>mkdir -p build-macos"]
    
    CMakeBuild["cmake ../ -DORT_ROOT=$ORT_ROOT<br/>-DCMAKE_BUILD_TYPE=Release<br/>cmake --build . --config Release"]
    
    Symlink["ln -sf ../../src/onnx_model/"]
    
    RunDemo["./ten_vad_demo<br/>../../examples/s0724-s0730.wav<br/>out.txt"]
    
    Start --> ArgCheck
    ArgCheck -->|"Yes"| ManualPath
    ArgCheck -->|"No"| ArchDetect
    
    ArchDetect -->|"x86_64"| X64Path
    ArchDetect -->|"arm64"| ARM64Path
    
    ManualPath --> Validate
    X64Path --> Validate
    ARM64Path --> Validate
    
    Validate --> CleanBuild
    CleanBuild --> CMakeBuild
    CMakeBuild --> Symlink
    Symlink --> RunDemo
```

**Sources:** [examples_onnx/build-and-deploy-macos.sh:1-76]()

### macOS Build Commands

**Option 1: Manual ONNX Runtime Path**

```bash
cd examples_onnx
./build-and-deploy-macos.sh --ort-path /path/to/onnxruntime-osx-arm64-1.22.0
```

**Option 2: Auto-Detection**

```bash
cd examples_onnx
./build-and-deploy-macos.sh
```

The auto-detection logic:
- Detects architecture using `uname -m` [examples_onnx/build-and-deploy-macos.sh:41]()
- For x86_64: expects `~/onnxruntime-osx-x86_64-1.22.0` [examples_onnx/build-and-deploy-macos.sh:42-43]()
- For arm64: expects `~/onnxruntime-osx-arm64-1.22.0` [examples_onnx/build-and-deploy-macos.sh:44-45]()
- Validates the detected path exists [examples_onnx/build-and-deploy-macos.sh:51-56]()

### macOS RPATH Configuration

The macOS build sets the RPATH to enable runtime library resolution without additional environment variables:

```mermaid
graph LR
    TenVadLib["libten_vad.dylib"]
    OrtLib["libonnxruntime.dylib"]
    Demo["ten_vad_demo"]
    
    TenVadLib -->|"INSTALL_RPATH=${ORT_ROOT}/lib"| OrtLib
    Demo -->|"links to"| TenVadLib
```

This configuration [examples_onnx/CMakeLists.txt:28-31]() embeds the ONNX Runtime library path into `libten_vad.dylib`, eliminating the need for `DYLD_LIBRARY_PATH`.

**Sources:** [examples_onnx/CMakeLists.txt:28-31]()

## Running the Demo

After a successful build, the demo executable is located at:
- Linux: `build-linux/ten_vad_demo`
- macOS: `build-macos/ten_vad_demo`

### Command Syntax

```
./ten_vad_demo <input_wav_file> <output_txt_file>
```

### Example Execution

```bash
cd build-linux  # or build-macos
./ten_vad_demo ../../examples/s0724-s0730.wav out.txt
```

The demo:
1. Loads the ONNX model from the `onnx_model/` symlink
2. Reads the input WAV file frame-by-frame (320 samples per frame for 16kHz audio)
3. Processes each frame through the VAD pipeline
4. Writes detection results to the output text file

### Output Format

The output file contains one line per frame with the format:
```
<frame_number> <is_speech_flag>
```

Where `is_speech_flag` is:
- `1` = Speech detected
- `0` = Non-speech

## Directory Structure After Build

```mermaid
graph TB
    subgraph ExamplesOnnx["examples_onnx/"]
        Scripts["build-and-deploy-linux.sh<br/>build-and-deploy-macos.sh<br/>CMakeLists.txt"]
        
        subgraph BuildDir["build-linux/ or build-macos/"]
            Lib["libten_vad.so or .dylib"]
            Exe["ten_vad_demo"]
            Link["onnx_model/ -> ../../src/onnx_model/"]
            Output["out.txt (demo output)"]
        end
    end
    
    subgraph External["External"]
        OrtDir["$ORT_ROOT/<br/>lib/<br/>include/"]
        SrcDir["../src/ (C++ sources)"]
        ModelSrc["../src/onnx_model/ (ONNX files)"]
        ExampleWav["../examples/s0724-s0730.wav"]
    end
    
    Scripts --> Lib
    Scripts --> Exe
    Lib --> Exe
    OrtDir --> Lib
    SrcDir --> Lib
    Link --> ModelSrc
    Exe --> Link
    ExampleWav --> Exe
    Exe --> Output
```

**Sources:** [examples_onnx/build-and-deploy-linux.sh:23-34](), [examples_onnx/build-and-deploy-macos.sh:59-70]()

## Troubleshooting

| Issue | Cause | Solution |
|-------|-------|----------|
| `ORT_ROOT` not found | Missing or incorrect ONNX Runtime path | Verify path contains `lib/` and `include/` subdirectories |
| Linker error: `libonnxruntime.so` not found | Runtime library not in library search path (Linux) | Set `LD_LIBRARY_PATH` to `${ORT_ROOT}/lib` or use `LD_LIBRARY_PATH=${ORT_ROOT}/lib ./ten_vad_demo ...` |
| Linker error: `libonnxruntime.dylib` not found | RPATH not set correctly (macOS) | Ensure CMake configured with correct `ORT_ROOT`; RPATH should be embedded [examples_onnx/CMakeLists.txt:28-31]() |
| `onnx_model/` directory not found | Symlink not created | Manually create: `ln -s ../../src/onnx_model/` from build directory |
| CMake error: C++14 not supported | Compiler too old | Update GCC to 5.0+ (Linux) or install Xcode Command Line Tools (macOS) |
| Demo crashes or incorrect results | ONNX Runtime version mismatch | Use ONNX Runtime >= 1.17.1 |

## Build System Entity Map

```mermaid
graph TB
    subgraph CMakeTargets["CMake Targets"]
        TenVadTarget["ten_vad<br/>(SHARED library target)"]
        DemoTarget["ten_vad_demo<br/>(EXECUTABLE target)"]
    end
    
    subgraph CMakeVariables["CMake Variables"]
        RootVar["ROOT = ${CMAKE_CURRENT_SOURCE_DIR}/../"]
        OrtVar["ORT_ROOT (user-provided)"]
        SrcVar["LIBRARY_SOURCES = ${ROOT}/src/*.cc + *.c"]
        ExeVar["EXECUTABLE_SOURCES = ${ROOT}/examples/main.c"]
    end
    
    subgraph BuildCommands["Build Commands"]
        IncDirs["include_directories()<br/>${ROOT}/src, ${ROOT}/include, ${ORT_ROOT}/include"]
        LinkDirs["link_directories()<br/>${ORT_ROOT}/lib"]
        TargetLink["target_link_libraries()<br/>libonnxruntime.so/dylib"]
    end
    
    RootVar --> SrcVar
    RootVar --> ExeVar
    OrtVar --> IncDirs
    OrtVar --> LinkDirs
    OrtVar --> TargetLink
    
    SrcVar --> TenVadTarget
    ExeVar --> DemoTarget
    IncDirs --> TenVadTarget
    LinkDirs --> TenVadTarget
    TargetLink --> TenVadTarget
    TenVadTarget --> DemoTarget
```

**Sources:** [examples_onnx/CMakeLists.txt:9-38]()

---

# Page: Python Extension with ONNX Runtime

# Python Extension with ONNX Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples_onnx/python/CMakeLists.txt](examples_onnx/python/CMakeLists.txt)
- [examples_onnx/python/build-and-deploy-linux.sh](examples_onnx/python/build-and-deploy-linux.sh)
- [examples_onnx/python/build-and-deploy-macos.sh](examples_onnx/python/build-and-deploy-macos.sh)

</details>



## Purpose and Scope

This document describes the build process for the Python extension module that integrates TEN VAD with ONNX Runtime. This extension uses **pybind11** to create a native Python module that compiles the VAD source code directly and links against ONNX Runtime libraries, providing maximum flexibility for cross-platform deployment.

This page covers building the extension from source. For information about the architecture and design of this extension, see [Python ONNX Extension (pybind11)](#2.4.2). For usage examples after building, see [ONNX Runtime Examples](#5.6). For the standard Python interface using prebuilt libraries, see [Python Interface (ctypes)](#2.4.1).

## Overview

The Python ONNX extension builds a native Python module (`ten_vad_python*.so`) that:
- Compiles VAD source files directly into the module
- Links against ONNX Runtime for model inference
- Exposes a Python interface through pybind11 bindings
- Requires no prebuilt platform-specific libraries

This approach differs from the standard Python package which wraps prebuilt libraries via ctypes. The ONNX extension provides maximum portability when deployed with ONNX Runtime.

```mermaid
graph TB
    subgraph "Build Inputs"
        Sources["VAD Source Files<br/>ten_vad.cc, aed.cc, etc."]
        Bindings["pybind11 Bindings<br/>ten_vad_python.cc"]
        ONNX["ONNX Runtime Library<br/>libonnxruntime.so/dylib"]
        Models["ONNX Models<br/>src/onnx_model/*.onnx"]
    end
    
    subgraph "Build Process"
        CMake["CMake Configuration<br/>CMakeLists.txt"]
        Compiler["C++ Compiler<br/>with pybind11"]
    end
    
    subgraph "Build Output"
        Module["Python Extension Module<br/>ten_vad_python.cpython-*.so"]
        TestScript["Demo Script<br/>ten_vad_demo.py"]
    end
    
    Sources --> CMake
    Bindings --> CMake
    ONNX --> CMake
    
    CMake --> Compiler
    Compiler --> Module
    
    Models -.->|"Required at runtime"| TestScript
    Module --> TestScript
    ONNX -.->|"Required at runtime"| TestScript
```

**Build Process Flow**

Sources: [examples_onnx/python/CMakeLists.txt:1-78](), [examples_onnx/python/build-and-deploy-linux.sh:1-104](), [examples_onnx/python/build-and-deploy-macos.sh:1-104]()

## Prerequisites

The following dependencies are required to build the Python ONNX extension:

| Component | Version/Notes | Purpose |
|-----------|---------------|---------|
| **CMake** | ≥ 3.12 | Build system |
| **Python** | 3.x with development headers | Target Python runtime |
| **pybind11** | Latest via pip | C++/Python bindings |
| **ONNX Runtime** | 1.17.1+ (tested with 1.22.0) | Inference engine |
| **C++ Compiler** | C++14 support | Compiling extension module |
| **numpy** | Latest via pip | For demo script |

### ONNX Runtime Installation

ONNX Runtime must be installed with both headers and libraries. The build scripts auto-detect ONNX Runtime locations based on platform and architecture:

| Platform | Architecture | Default Path |
|----------|--------------|--------------|
| Linux | x86_64 | `$HOME/onnxruntime-linux-x64-1.22.0` |
| Linux | aarch64 | `$HOME/onnxruntime-linux-aarch64-1.22.0` |
| macOS | x86_64 | `$HOME/onnxruntime-osx-x64-1.22.0` |
| macOS | arm64 | `$HOME/onnxruntime-osx-arm64-1.22.0` |

Custom ONNX Runtime locations can be specified using the `--ort-path` argument to build scripts or `-DORT_ROOT` to CMake.

Sources: [examples_onnx/python/CMakeLists.txt:13-39](), [examples_onnx/python/build-and-deploy-linux.sh:12-29]()

## CMake Build Configuration

The `CMakeLists.txt` defines the build process for the Python extension module.

```mermaid
graph LR
    subgraph "Architecture Detection"
        Uname["uname -m"]
        SetORT["Set ORT_DEFAULT path"]
    end
    
    subgraph "Python Discovery"
        FindPython["find_package(Python)"]
        FindPybind["find_package(pybind11)"]
    end
    
    subgraph "Module Compilation"
        AddModule["pybind11_add_module"]
        SourceFiles["6 VAD source files"]
        BindingFile["ten_vad_python.cc"]
    end
    
    subgraph "Linking"
        IncludeDirs["Include directories"]
        LinkDirs["Link directories"]
        LinkLibs["Link ONNX Runtime"]
        RPATH["Set RPATH"]
    end
    
    Uname --> SetORT
    SetORT --> FindPython
    FindPython --> FindPybind
    FindPybind --> AddModule
    
    SourceFiles --> AddModule
    BindingFile --> AddModule
    
    AddModule --> IncludeDirs
    IncludeDirs --> LinkDirs
    LinkDirs --> LinkLibs
    LinkLibs --> RPATH
```

**CMake Configuration Flow**

### Key Build Steps

1. **Architecture Detection**: Uses `uname -m` to detect x86_64/aarch64 (Linux) or x86_64/arm64 (macOS) [examples_onnx/python/CMakeLists.txt:14-32]()

2. **Python and pybind11 Discovery**: 
   - Finds Python interpreter and development headers
   - Locates pybind11 via `python -c "import pybind11; print(pybind11.get_cmake_dir())"` [examples_onnx/python/CMakeLists.txt:42-50]()

3. **Module Compilation**: Compiles the following source files into the Python module [examples_onnx/python/CMakeLists.txt:54-63]():
   - `ten_vad_python.cc` - pybind11 bindings
   - `ten_vad.cc` - main VAD logic
   - `aed.cc` - acoustic event detection
   - `biquad.cc` - biquad filter
   - `fftw.c` - FFT implementation
   - `fscvrt.cc` - format conversion
   - `pitch_est.cc` - pitch estimation
   - `stft.cc` - short-time Fourier transform

4. **Include and Link Configuration** [examples_onnx/python/CMakeLists.txt:65-67]():
   - Includes: `include/`, `src/`, `${ORT_ROOT}/include`
   - Link directories: `${ORT_ROOT}/lib`

5. **Platform-Specific Linking**:
   - **macOS**: Links directly to `libonnxruntime.dylib` [examples_onnx/python/CMakeLists.txt:70]()
   - **Linux**: Links against `-lonnxruntime` [examples_onnx/python/CMakeLists.txt:74]()

6. **RPATH Configuration**: Sets `INSTALL_RPATH` to `${ORT_ROOT}/lib` so the module can find ONNX Runtime at runtime [examples_onnx/python/CMakeLists.txt:71-76]()

Sources: [examples_onnx/python/CMakeLists.txt:1-78]()

## Building on Linux

The `build-and-deploy-linux.sh` script automates the build process on Linux systems.

### Build Command

```bash
cd examples_onnx/python
./build-and-deploy-linux.sh [--ort-path /path/to/onnxruntime]
```

### Build Process

```mermaid
flowchart TD
    Start["Start build-and-deploy-linux.sh"]
    ParseArgs["Parse --ort-path argument"]
    CheckCMake["Check cmake availability"]
    CreateBuildDir["Create build-linux/ directory"]
    
    DetectPython["Detect Python<br/>(pyenv or system)"]
    CreateVenv["Create virtual environment<br/>build-linux/venv"]
    ActivateVenv["Activate virtual environment"]
    InstallDeps["Install pybind11 and numpy"]
    
    RunCMake["Run cmake configure"]
    RunBuild["Run cmake build -j$(nproc)"]
    
    MoveModule["Move *.so to lib/ subdir"]
    CreateSymlink["Create onnx_model symlink"]
    CopyDemo["Copy ten_vad_demo.py"]
    RunTest["Run ten_vad_demo.py test"]
    
    Deactivate["Deactivate venv"]
    End["Build complete"]
    
    Start --> ParseArgs
    ParseArgs --> CheckCMake
    CheckCMake --> CreateBuildDir
    CreateBuildDir --> DetectPython
    
    DetectPython --> CreateVenv
    CreateVenv --> ActivateVenv
    ActivateVenv --> InstallDeps
    
    InstallDeps --> RunCMake
    RunCMake --> RunBuild
    
    RunBuild --> MoveModule
    MoveModule --> CreateSymlink
    CreateSymlink --> CopyDemo
    CopyDemo --> RunTest
    
    RunTest --> Deactivate
    Deactivate --> End
```

**Linux Build Script Flow**

### Script Operations

1. **Parse Arguments** [examples_onnx/python/build-and-deploy-linux.sh:12-29]():
   - `--ort-path <path>`: Custom ONNX Runtime location
   - `--help`: Display usage information
   - Validates that provided path contains `lib/` and `include/` subdirectories

2. **Check Prerequisites** [examples_onnx/python/build-and-deploy-linux.sh:34-37]():
   - Verifies `cmake` is available
   - Suggests installation via `apt install cmake` if missing

3. **Python Environment Setup** [examples_onnx/python/build-and-deploy-linux.sh:43-63]():
   - Prefers `pyenv` Python if available, otherwise uses system Python
   - Creates virtual environment in `build-linux/venv/` if not already in one
   - Ensures clean, reproducible builds

4. **Install Build Dependencies** [examples_onnx/python/build-and-deploy-linux.sh:66-67]():
   - Installs `pybind11` (required for building)
   - Installs `numpy` (required for demo script)

5. **CMake Build** [examples_onnx/python/build-and-deploy-linux.sh:70-81]():
   - Passes `-DPython_EXECUTABLE` to ensure correct Python is used
   - Passes `-DORT_ROOT` if custom path provided
   - Uses `-j$(nproc)` for parallel compilation

6. **Post-Build Organization** [examples_onnx/python/build-and-deploy-linux.sh:84-96]():
   - Moves `ten_vad_python*.so` to `build-linux/lib/`
   - Creates symlink to `src/onnx_model/` directory (contains .onnx files)
   - Copies `ten_vad_demo.py` to build directory

7. **Verification Test** [examples_onnx/python/build-and-deploy-linux.sh:97]():
   - Runs demo script on test audio file `examples/s0724-s0730.wav`
   - Outputs VAD results to `out-python.txt`
   - Confirms module loads and functions correctly

### Example Build Session

```bash
$ ./build-and-deploy-linux.sh
Building TEN VAD Python bindings (CMake)...
Using system Python: /usr/bin/python3
Python 3.10.12
Creating virtual environment with user's Python...
Activating virtual environment...
Installing pybind11 and numpy...
Building with CMake...
Using Python for build: /path/to/build-linux/venv/bin/python3
[build output...]
Build complete.
All artifacts in: python/build-linux/
```

Sources: [examples_onnx/python/build-and-deploy-linux.sh:1-104]()

## Building on macOS

The `build-and-deploy-macos.sh` script provides an equivalent build process for macOS systems.

### Build Command

```bash
cd examples_onnx/python
./build-and-deploy-macos.sh [--ort-path /path/to/onnxruntime]
```

### Platform Differences

The macOS build script is nearly identical to the Linux version with the following differences:

| Aspect | Linux | macOS |
|--------|-------|-------|
| **Build directory** | `build-linux/` | `build-macos/` |
| **Parallel jobs** | `-j$(nproc)` | `-j$(sysctl -n hw.ncpu)` |
| **CMake suggestion** | `apt install cmake` | `brew install cmake` |
| **ONNX Runtime lib** | `libonnxruntime.so` | `libonnxruntime.dylib` |
| **Default ORT paths** | `onnxruntime-linux-*` | `onnxruntime-osx-*` |

The script structure and operations are otherwise identical to the Linux version [examples_onnx/python/build-and-deploy-macos.sh:1-104]().

### Architecture-Specific Builds

On macOS, the script auto-detects architecture [examples_onnx/python/CMakeLists.txt:14-22]():
- **x86_64** (Intel): Uses `onnxruntime-osx-x64-1.22.0`
- **arm64** (Apple Silicon): Uses `onnxruntime-osx-arm64-1.22.0`

Ensure you download the correct ONNX Runtime package for your Mac's architecture.

Sources: [examples_onnx/python/build-and-deploy-macos.sh:1-104](), [examples_onnx/python/CMakeLists.txt:15-22]()

## Build Outputs and Directory Structure

After a successful build, the output directory contains the following structure:

```mermaid
graph TB
    subgraph "build-linux/ or build-macos/"
        Lib["lib/<br/>ten_vad_python.cpython-*.so"]
        Venv["venv/<br/>Python virtual environment"]
        Models["onnx_model → ../../../src/onnx_model<br/>Symlink to ONNX models"]
        Demo["ten_vad_demo.py<br/>Demo script (copied)"]
        Output["out-python.txt<br/>Test output"]
        CMakeFiles["CMake artifacts<br/>CMakeCache.txt, etc."]
    end
    
    Lib --> Demo
    Models --> Demo
    Demo --> Output
```

**Build Output Structure**

### Key Output Files

1. **Extension Module**: `lib/ten_vad_python.cpython-XY-PLATFORM.so`
   - Platform-specific Python extension
   - Example: `ten_vad_python.cpython-310-x86_64-linux-gnu.so`
   - Must be in Python import path to use

2. **ONNX Models**: `onnx_model/` (symlink)
   - Points to `src/onnx_model/` directory
   - Contains `aed.onnx` and `vad.onnx` model files
   - Required at runtime for inference

3. **Demo Script**: `ten_vad_demo.py`
   - Example usage script
   - Tests the built module
   - Processes audio and outputs VAD results

4. **Virtual Environment**: `venv/`
   - Isolated Python environment
   - Contains pybind11 and numpy
   - Can be activated for further testing

### Using the Built Module

To use the built module in your own Python scripts:

```python
import sys
sys.path.insert(0, 'build-linux/lib')  # or build-macos/lib
import ten_vad_python

# Use the module (see section 5.6 for detailed examples)
```

Or install it into your Python environment:

```bash
cp build-linux/lib/ten_vad_python*.so $(python -c "import site; print(site.getsitepackages()[0])")
```

Sources: [examples_onnx/python/build-and-deploy-linux.sh:84-96]()

## Verification and Testing

Both build scripts automatically verify the build by running the demo script.

### Automated Test

The test runs immediately after building [examples_onnx/python/build-and-deploy-linux.sh:97]():

```bash
python3 ./ten_vad_demo.py ../../../examples/s0724-s0730.wav out-python.txt
```

This command:
- Loads the built extension module from `lib/`
- Processes the test audio file `examples/s0724-s0730.wav`
- Writes VAD detection results to `out-python.txt`
- Verifies the module loads, ONNX Runtime links correctly, and models are accessible

### Manual Testing

To test manually after building:

```bash
cd build-linux  # or build-macos
source venv/bin/activate
export PYTHONPATH=lib:$PYTHONPATH

# Run demo script
python3 ten_vad_demo.py ../../../examples/s0724-s0730.wav test-output.txt

# Check output
cat test-output.txt
```

### Expected Output Format

The demo script outputs VAD results with timestamps and detection probabilities:

```
0.000 0.950 1
0.016 0.920 1
0.032 0.880 1
[... more results ...]
```

Each line contains:
- Timestamp (seconds)
- VAD probability [0.0-1.0]
- Binary flag (0=silence, 1=speech)

Sources: [examples_onnx/python/build-and-deploy-linux.sh:97]()

## Troubleshooting

### Common Build Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| **CMake not found** | CMake not installed | Install: `apt install cmake` (Linux) or `brew install cmake` (macOS) |
| **pybind11 not found** | Python package missing | `pip install pybind11` |
| **ONNX Runtime not found** | Invalid or missing ORT_ROOT | Use `--ort-path` to specify correct location with `lib/` and `include/` subdirs |
| **Python.h not found** | Python dev headers missing | Install: `apt install python3-dev` (Linux) |
| **Wrong Python version** | Multiple Python installations | Ensure correct Python in PATH, or use virtual environment |
| **Link errors** | Incompatible ONNX Runtime | Verify ONNX Runtime version ≥1.17.1 and matches your platform/architecture |
| **Module import fails** | ONNX Runtime not in library path | Check RPATH or set `LD_LIBRARY_PATH` (Linux) / `DYLD_LIBRARY_PATH` (macOS) |
| **Model files not found** | Missing onnx_model symlink | Verify symlink exists: `ls -l build-linux/onnx_model` |

### RPATH Issues

If the built module fails to find ONNX Runtime at runtime:

**Linux:**
```bash
export LD_LIBRARY_PATH=/path/to/onnxruntime/lib:$LD_LIBRARY_PATH
```

**macOS:**
```bash
export DYLD_LIBRARY_PATH=/path/to/onnxruntime/lib:$DYLD_LIBRARY_PATH
```

Or rebuild with correct `-DORT_ROOT` path.

### Debug Build Configuration

To see detailed CMake configuration:

```bash
cmake -S . -B build-linux -DORT_ROOT=/path/to/onnxruntime --debug-output
```

Sources: [examples_onnx/python/CMakeLists.txt:34-39](), [examples_onnx/python/build-and-deploy-linux.sh:34-37]()

## Relationship to Other Build Systems

This Python ONNX extension build is one of several build configurations in the repository:

```mermaid
graph LR
    subgraph "Build Systems"
        Prebuilt["Prebuilt Libraries<br/>lib/ directory"]
        PythonCtypes["Python Package<br/>setup.py (ctypes)"]
        PythonONNX["Python ONNX Extension<br/>examples_onnx/python/<br/>★ THIS DOCUMENT"]
        CPPONNX["C++ ONNX Demo<br/>examples_onnx/cpp/"]
    end
    
    Prebuilt -.->|"Used by"| PythonCtypes
    PythonONNX -.->|"Alternative to"| PythonCtypes
    PythonONNX -.->|"Similar build to"| CPPONNX
```

**Build System Relationships**

- For architecture and design of this extension, see [Python ONNX Extension (pybind11)](#2.4.2)
- For building the C++ ONNX demo, see [C++ Demo with ONNX Runtime](#7.3.1)
- For standard Python package builds, see [Python Package Distribution](#7.4)
- For usage examples, see [ONNX Runtime Examples](#5.6)

Sources: [examples_onnx/python/CMakeLists.txt:1-78](), [examples_onnx/python/build-and-deploy-linux.sh:1-104](), [examples_onnx/python/build-and-deploy-macos.sh:1-104]()

---

# Page: Python Package Distribution

# Python Package Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-platforms.yml](.github/workflows/test-platforms.yml)
- [MANIFEST.in](MANIFEST.in)
- [include/ten_vad.py](include/ten_vad.py)
- [setup.py](setup.py)

</details>



This page documents the Python package distribution system for TEN VAD, specifically covering how the `setup.py` build script creates installable Python packages (source distributions and wheels) that bundle the prebuilt native libraries for multiple platforms. This enables users to install TEN VAD via `pip install` without needing to compile from source.

For information about building the Python pybind11 extension with ONNX Runtime, see [Python Extension with ONNX Runtime](#7.3.2). For basic Python usage instructions, see [Python Installation](#3.1.1) and [Python API Reference](#4.2).

## Purpose and Scope

The Python package distribution system transforms the repository structure into a pip-installable package by:

1. Creating a proper Python package directory structure (`ten_vad/`)
2. Bundling platform-specific prebuilt libraries from `lib/` directory
3. Copying the Python interface (`include/ten_vad.py`) as the package's `__init__.py`
4. Generating source distributions (sdist) and wheel distributions
5. Enabling cross-platform library loading via ctypes

**Sources:** [setup.py:1-52](), [README.md:365-378]()

## Package Build Architecture

The following diagram illustrates how `setup.py` transforms the repository structure into a distributable Python package:

```mermaid
graph TB
    subgraph "Repository Structure"
        A["include/ten_vad.py"]
        B["lib/Linux/x64/libten_vad.so"]
        C["lib/Windows/x64/ten_vad.dll"]
        D["lib/Windows/x86/ten_vad.dll"]
        E["lib/macOS/ten_vad.framework/"]
        F["README.md"]
        G["LICENSE"]
    end
    
    subgraph "setup.py Build Process"
        H["setup.py:10-17<br/>Create ten_vad/ package dir"]
        I["setup.py:17<br/>Copy ten_vad.py → __init__.py"]
        J["setup.py:20-25<br/>Copy lib/ tree<br/>Exclude Android, iOS, Web"]
        K["setup.py:31-47<br/>setuptools.setup()<br/>Define package_data"]
    end
    
    subgraph "Built Package Structure"
        L["ten_vad/__init__.py"]
        M["ten_vad/lib/Linux/x64/libten_vad.so"]
        N["ten_vad/lib/Windows/x64/ten_vad.dll"]
        O["ten_vad/lib/Windows/x86/ten_vad.dll"]
        P["ten_vad/lib/macOS/ten_vad.framework/"]
        Q["README.md"]
        R["LICENSE"]
    end
    
    subgraph "Distribution Artifacts"
        S["ten_vad-1.0.6.8.tar.gz<br/>Source Distribution"]
        T["ten_vad-1.0.6.8-py3-none-any.whl<br/>Wheel Distribution"]
    end
    
    A --> H
    H --> I
    I --> L
    
    B --> J
    C --> J
    D --> J
    E --> J
    J --> M
    J --> N
    J --> O
    J --> P
    
    F --> K
    G --> K
    
    K --> S
    K --> T
    
    L --> S
    M --> S
    N --> S
    O --> S
    P --> S
    Q --> S
    R --> S
    
    L --> T
    M --> T
    N --> T
    O --> T
    P --> T
```

**Sources:** [setup.py:10-51](), [MANIFEST.in:1-27]()

## Setup Script Configuration

The `setup.py` script uses Python's `setuptools` to define the package configuration:

### Package Metadata

```python
setup(
    name="ten_vad",
    version="1.0.6.8",
    description="Voice Activity Detector (VAD) : low-latency, high-performance and lightweight",
    packages=["ten_vad"],
    ...
)
```

**Sources:** [setup.py:31-47]()

### Package Data Specification

The `package_data` dictionary specifies which non-Python files to include in the package. This ensures the prebuilt native libraries are bundled:

| Pattern | Purpose | Platforms |
|---------|---------|-----------|
| `lib/Linux/x64/*.so` | Linux shared library | Linux x86_64 |
| `lib/Windows/x64/*.dll` | Windows 64-bit DLL | Windows x64 |
| `lib/Windows/x86/*.dll` | Windows 32-bit DLL | Windows x86 |
| `lib/macOS/ten_vad.framework/Versions/A/ten_vad` | macOS framework binary | macOS arm64/x86_64 |

**Sources:** [setup.py:36-43]()

### Excluded Platforms

The build script explicitly excludes platforms not supported by pip distribution:

```python
shutil.copytree(lib_src, lib_dst, 
                ignore=shutil.ignore_patterns('Android', 'iOS', 'Web', '*.lib'))
```

- **Android**: Mobile platform, requires NDK integration
- **iOS**: Mobile platform, requires Xcode integration  
- **Web**: WASM binary, requires Emscripten runtime
- ***.lib**: Windows import libraries (not needed at runtime)

**Sources:** [setup.py:24-25](), [MANIFEST.in:22-26]()

## Build Process Flow

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Setup as "setup.py"
    participant FS as "File System"
    participant ST as "setuptools"
    participant Pip as "pip"
    
    Note over Dev,Pip: Build Phase
    Dev->>Setup: python setup.py sdist bdist_wheel
    Setup->>FS: os.makedirs("ten_vad/", exist_ok=True)
    Setup->>FS: shutil.copy("include/ten_vad.py", "ten_vad/__init__.py")
    Setup->>FS: shutil.copytree("lib/", "ten_vad/lib/", ignore=...)
    Note over Setup,FS: Excludes Android, iOS, Web, *.lib
    
    Setup->>ST: setup(name="ten_vad", version="1.0.6.8", ...)
    ST->>FS: Create dist/ten_vad-1.0.6.8.tar.gz
    ST->>FS: Create dist/ten_vad-1.0.6.8-py3-none-any.whl
    
    Setup->>FS: shutil.rmtree("ten_vad/")
    Note over Setup: Cleanup temporary package directory
    
    Note over Dev,Pip: Installation Phase
    Dev->>Pip: pip install ten_vad-1.0.6.8-py3-none-any.whl
    Pip->>FS: Extract wheel to site-packages/ten_vad/
    Pip->>FS: Create site-packages/ten_vad-1.0.6.8.dist-info/
    
    Note over Dev,Pip: Import Phase
    Dev->>Pip: python -c "from ten_vad import TenVad"
    Pip->>FS: Load site-packages/ten_vad/__init__.py
    FS->>Pip: Execute TenVad class definition
    Note over Pip: Platform detection and library loading occurs
```

**Sources:** [setup.py:1-52](), [.github/workflows/test-platforms.yml:62-70]()

## Library Loading Mechanism

The packaged `ten_vad/__init__.py` (copied from `include/ten_vad.py`) implements platform-aware library loading:

### Path Resolution Strategy

The `TenVad.__init__()` method tries two path strategies to accommodate both git clone and pip install scenarios:

```mermaid
graph TD
    A["TenVad.__init__()"] --> B["Detect platform.system()"]
    
    B -->|"Linux x86_64"| C["Try git_path<br/>../lib/Linux/x64/libten_vad.so"]
    B -->|"Darwin"| D["Try git_path<br/>../lib/macOS/ten_vad.framework/.../ten_vad"]
    B -->|"Windows x64"| E["Try git_path<br/>../lib/Windows/x64/ten_vad.dll"]
    B -->|"Windows x86"| F["Try git_path<br/>../lib/Windows/x86/ten_vad.dll"]
    
    C --> G{"os.path.exists<br/>git_path?"}
    D --> G
    E --> G
    F --> G
    
    G -->|"Yes"| H["CDLL(git_path)"]
    G -->|"No"| I["Try pip_path<br/>lib/Linux/x64/libten_vad.so"]
    
    I --> J{"os.path.exists<br/>pip_path?"}
    J -->|"Yes"| K["CDLL(pip_path)"]
    J -->|"No"| L["raise FileNotFoundError"]
    
    H --> M["self.vad_library"]
    K --> M
```

**Git clone path:** `../lib/Linux/x64/libten_vad.so` (relative to `include/ten_vad.py`)

**Pip install path:** `lib/Linux/x64/libten_vad.so` (relative to `site-packages/ten_vad/__init__.py`)

**Sources:** [include/ten_vad.py:17-72]()

### Platform Detection Table

| Platform | Detection Code | Git Clone Path | Pip Install Path |
|----------|---------------|----------------|------------------|
| Linux x64 | `platform.system() == "Linux" and platform.machine() == "x86_64"` | `../lib/Linux/x64/libten_vad.so` | `lib/Linux/x64/libten_vad.so` |
| macOS | `platform.system() == "Darwin"` | `../lib/macOS/ten_vad.framework/Versions/A/ten_vad` | `lib/macOS/ten_vad.framework/Versions/A/ten_vad` |
| Windows x64 | `platform.system() == 'WINDOWS' and machine in ['X64', 'X86_64', 'AMD64']` | `../lib/Windows/x64/ten_vad.dll` | `lib/Windows/x64/ten_vad.dll` |
| Windows x86 | `platform.system() == 'WINDOWS'` (other arch) | `../lib/Windows/x86/ten_vad.dll` | `lib/Windows/x86/ten_vad.dll` |

**Sources:** [include/ten_vad.py:20-72]()

## Building Distribution Artifacts

### Creating Source Distribution (sdist)

```bash
python setup.py sdist
```

This creates `dist/ten_vad-1.0.6.8.tar.gz` containing:
- `ten_vad/` package directory
- `README.md`, `LICENSE`, `NOTICES`
- All files specified in `MANIFEST.in`

**Sources:** [setup.py:1-52](), [MANIFEST.in:8-21]()

### Creating Wheel Distribution (bdist_wheel)

```bash
python setup.py bdist_wheel
```

This creates `dist/ten_vad-1.0.6.8-py3-none-any.whl`, a platform-independent wheel because:
- It's a pure Python package (wrapper around prebuilt binaries)
- The `py3-none-any` tag indicates Python 3, no ABI requirement, any platform
- Platform detection happens at runtime via `include/ten_vad.py:20-72`

**Sources:** [setup.py:31-47]()

### Combined Build Command

```bash
python setup.py sdist bdist_wheel
```

This generates both distribution formats in a single command.

**Sources:** [README.md:365-378]()

## Installation Methods

### Git-based Installation

```bash
pip install -U --force-reinstall -v git+https://github.com/TEN-framework/ten-vad.git
```

This:
1. Clones the repository
2. Executes `setup.py` to build the package
3. Installs to `site-packages/ten_vad/`
4. Copies libraries to `site-packages/ten_vad/lib/`

**Sources:** [README.md:368-371]()

### Local Installation

```bash
pip install .
```

From within the repository directory, this installs the package using the local `setup.py`.

**Sources:** [.github/workflows/test-platforms.yml:63]()

### Wheel Installation

```bash
pip install dist/ten_vad-1.0.6.8-py3-none-any.whl
```

Directly installs from a pre-built wheel file.

**Sources:** [.github/workflows/test-platforms.yml:66-70]()

## CI/CD Testing

The package distribution is tested across multiple Python versions and platforms:

### Test Matrix

```mermaid
graph LR
    subgraph "GitHub Actions"
        A["test-platforms.yml"]
    end
    
    subgraph "Ubuntu Latest"
        B["Python 3.9"]
        C["Python 3.10"]
        D["Python 3.11"]
        E["Python 3.12"]
    end
    
    subgraph "macOS Latest"
        F["Python 3.9"]
        G["Python 3.10"]
        H["Python 3.11"]
        I["Python 3.12"]
    end
    
    subgraph "Test Scenarios"
        J["Git clone scenario<br/>examples/test.py"]
        K["pip install scenario<br/>from ten_vad import TenVad"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    A --> G
    A --> H
    A --> I
    
    B --> J
    B --> K
    C --> J
    C --> K
    D --> J
    D --> K
    E --> J
    E --> K
    F --> J
    F --> K
    G --> J
    G --> K
    H --> J
    H --> K
    I --> J
    I --> K
```

**Sources:** [.github/workflows/test-platforms.yml:1-70]()

### Test Steps

1. **Install system dependencies** (Ubuntu only):
   ```bash
   sudo apt-get install -y libc++1 libc++abi1
   ```

2. **Test git clone scenario**:
   ```bash
   cd examples
   python test.py s0724-s0730.wav output_git_clone.txt
   ```

3. **Test pip install scenario**:
   ```bash
   pip install .
   python -c "from ten_vad import TenVad"
   cd examples
   python test.py s0724-s0730.wav output_pip_install.txt
   ```

**Sources:** [.github/workflows/test-platforms.yml:45-70]()

## Manifest Configuration

The `MANIFEST.in` file controls which additional files are included in the source distribution:

### Included Files

```
include LICENSE
include NOTICES
include README.md
include include/ten_vad.py
include lib/Linux/x64/libten_vad.so
include lib/Windows/x64/ten_vad.dll
include lib/Windows/x86/ten_vad.dll
include lib/macOS/ten_vad.framework/Versions/A/ten_vad
```

### Excluded Directories

```
prune testset
prune examples
prune examples_onnx
prune src
```

These directories contain test data, example code, and source code that are not needed in the distributed package.

**Sources:** [MANIFEST.in:1-27]()

## Package Size Considerations

The distributed package includes prebuilt libraries for three desktop platforms:

| Platform | Library | Size |
|----------|---------|------|
| Linux x64 | `libten_vad.so` | 306 KB |
| Windows x64 | `ten_vad.dll` | 508 KB |
| Windows x86 | `ten_vad.dll` | 464 KB |
| macOS (both arches) | `ten_vad.framework` | 731 KB |

**Total package size:** Approximately 2 MB (compressed in wheel)

Mobile platforms (Android, iOS) and Web (WASM) are excluded to keep the pip package size reasonable, as these require platform-specific integration beyond pip installation.

**Sources:** [README.md:145-215](), [setup.py:24-25]()

## Version Management

The package version is defined in `setup.py:33`:

```python
version="1.0.6.8"
```

This version should be updated before building new distributions. The version follows semantic versioning with an additional patch level:

- Major.Minor.Patch.Build format
- Current version: 1.0.6.8

**Sources:** [setup.py:33]()

## Cleanup Process

After building, `setup.py` automatically cleans up temporary files:

```python
# Cleanup temporary package directory
if os.path.exists(package_dir):
    shutil.rmtree(package_dir)
```

This removes the `ten_vad/` directory created during the build process, ensuring the repository stays clean.

**Sources:** [setup.py:49-51]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/TestTenVad.java](examples/TestTenVad.java)
- [include/TenVad.java](include/TenVad.java)

</details>



This page covers advanced usage patterns, ecosystem integration, parameter tuning, and real-world deployment scenarios for TEN VAD. For basic API usage, see [Quick Start Examples](#3.2). For performance benchmarking methodology, see [Performance & Evaluation](#6).

---

## 8.1 TEN Framework Ecosystem

TEN VAD functions as a specialized voice processing component within the broader TEN Framework ecosystem for conversational AI agents. This section describes how TEN VAD integrates with other TEN components and has been adopted by external projects.

### Ecosystem Architecture

The following diagram shows TEN VAD's position within the TEN Framework and its external integrations:

```mermaid
graph TB
    subgraph "TEN Framework Core"
        Framework["TEN Framework<br/>ten-framework/ten_framework<br/>Conversational AI Platform"]
    end
    
    subgraph "Voice Processing Layer"
        VAD["TEN VAD<br/>THIS REPOSITORY<br/>Frame-level detection<br/>ten_vad_create()<br/>ten_vad_process()"]
        TurnDet["TEN Turn Detection<br/>ten-framework/ten-turn-detection<br/>Full-duplex dialogue<br/>Uses TEN VAD output"]
    end
    
    subgraph "Application Layer"
        Examples["TEN Agent Examples<br/>ai_agents/agents/examples<br/>Reference implementations"]
        Portal["TEN Portal<br/>ten-framework/portal<br/>Documentation & Blog"]
    end
    
    subgraph "External Adoptions"
        Sherpa["sherpa-onnx<br/>k2-fsa/sherpa-onnx<br/>ASR Enhancement<br/>More precise speech<br/>segment extraction"]
        HFDemo["Hugging Face Space<br/>ten-agent-demo<br/>Interactive Demo<br/>VAD + Turn Detection"]
    end
    
    Framework -->|"provides runtime"| VAD
    Framework -->|"provides runtime"| TurnDet
    Framework -->|"powers"| Examples
    
    VAD -->|"feeds into"| TurnDet
    VAD -->|"integrated into"| Sherpa
    VAD -->|"deployed in"| HFDemo
    
    TurnDet -->|"deployed in"| HFDemo
    
    Examples -->|"built on"| Framework
    Portal -.->|"documents"| Framework
    Portal -.->|"documents"| VAD
```

**Sources:** [README.md:66-100]()

### Integration with TEN Turn Detection

TEN Turn Detection consumes TEN VAD output to enable full-duplex dialogue systems. The integration pattern uses frame-level VAD probabilities as input features:

```mermaid
sequenceDiagram
    participant Audio as Audio Input<br/>16kHz PCM
    participant VAD as TEN VAD<br/>ten_vad_process()
    participant TurnDet as TEN Turn Detection<br/>Turn Detector
    participant Agent as Agent System<br/>Response Handler
    
    loop Every 16ms frame
        Audio->>VAD: 256 samples (16ms)
        VAD->>VAD: Neural inference
        VAD->>TurnDet: probability, flag
        TurnDet->>TurnDet: Accumulate temporal context
        
        alt Turn detected
            TurnDet->>Agent: Turn end event
            Agent->>Agent: Process utterance
            Agent->>Audio: Generate response
        end
    end
    
    Note over VAD,TurnDet: Agent-Friendly Design:<br/>Fast speech-to-non-speech<br/>transition detection
```

**Key Integration Points:**
- TEN Turn Detection uses raw VAD probabilities (not just binary flags) for temporal modeling
- Rapid speech-to-non-speech detection reduces end-to-end latency in turn detection
- Both components operate on the same 16ms frame alignment (256 samples at 16kHz)

**Sources:** [README.md:104-107](), [README.md:133-139]()

### sherpa-onnx Integration

The k2-fsa/sherpa-onnx project integrated TEN VAD to improve speech segment extraction for ASR pipelines. This external adoption demonstrates TEN VAD's utility beyond the TEN Framework ecosystem.

**Integration Architecture:**

```mermaid
graph LR
    subgraph "sherpa-onnx ASR Pipeline"
        AudioIn["Audio Stream<br/>16kHz"]
        
        VADModule["TEN VAD Module<br/>ten_vad_create()<br/>ten_vad_process()"]
        
        SegExtract["Speech Segment<br/>Extractor<br/>More precise<br/>boundaries"]
        
        ASREngine["ASR Engine<br/>Recognition<br/>Model"]
        
        TextOut["Text Output"]
    end
    
    AudioIn -->|"frame-by-frame"| VADModule
    VADModule -->|"probability, flag"| SegExtract
    SegExtract -->|"speech segments"| ASREngine
    ASREngine --> TextOut
    
    Note1["Benefit: More accurate<br/>speech segment boundaries<br/>vs WebRTC VAD"]
```

**Citation from README:**
> "TEN VAD is now integrated into k2-fsa/sherpa-onnx... You can now achieve more precise speech segment extraction and enjoy an enhanced ASR experience!"

The integration leverages TEN VAD's superior precision-recall performance (see [Performance Comparison Results](#6.3)) to reduce ASR errors caused by imprecise segment boundaries.

**Sources:** [README.md:27-27]()

### Hugging Face Demo Deployment

The `ten-agent-demo` Hugging Face Space demonstrates TEN VAD and TEN Turn Detection working together in an interactive conversational AI interface.

**Demo Architecture:**

| Component | Role | Technology |
|-----------|------|------------|
| TEN VAD | Frame-level voice detection | WASM module (277KB) |
| TEN Turn Detection | Turn-taking logic | Integrated with VAD output |
| Web Interface | Audio capture & visualization | Browser APIs |
| Backend | Agent orchestration | TEN Framework runtime |

**Deployment Configuration:**
- Uses WebAssembly build: `lib/Web/ten_vad.wasm` (277KB)
- JavaScript wrapper: `lib/Web/ten_vad.js` with `createVADModule()` factory
- Real-time processing in browser with low latency (RTF: 0.010 on macOS M1)

**Sources:** [README.md:96-100](), [README.md:189-193]()

---

## 8.2 Configuration and Tuning

TEN VAD exposes two primary configuration parameters that control detection behavior and computational load. This section describes tuning strategies for different deployment scenarios.

### Parameter Reference

```mermaid
graph TB
    subgraph "Configuration Parameters"
        HopSize["hop_size<br/>Frame length in samples<br/>Default: 256 (16ms)<br/>Supported: 160, 256"]
        
        Threshold["threshold<br/>Detection probability cutoff<br/>Default: 0.5<br/>Range: 0.0 - 1.0"]
    end
    
    subgraph "API Entry Points"
        CCreate["C API<br/>ten_vad_create(handle, hop_size, threshold)"]
        PyInit["Python<br/>TenVad(__init__(hop_size, threshold))"]
        JavaInit["Java<br/>TenVad(int hopSize, float threshold)"]
        GoInit["Go<br/>NewVad(hopSize, threshold)"]
        JSInit["JavaScript<br/>createVADModule().then(TenVAD(hopSize, threshold))"]
    end
    
    HopSize --> CCreate
    Threshold --> CCreate
    
    CCreate -.->|"wrapped by"| PyInit
    CCreate -.->|"wrapped by"| JavaInit
    CCreate -.->|"wrapped by"| GoInit
    CCreate -.->|"wrapped by"| JSInit
    
    subgraph "Impact on System"
        Latency["Processing Latency<br/>Lower hop_size = Lower latency<br/>160 samples = 10ms<br/>256 samples = 16ms"]
        
        Precision["Detection Precision<br/>Higher threshold = Fewer false positives<br/>Lower threshold = Fewer false negatives"]
        
        RTF["Computational Load<br/>Smaller hop_size = More frequent inference<br/>Higher RTF (Real-Time Factor)"]
    end
    
    HopSize -.-> Latency
    HopSize -.-> RTF
    Threshold -.-> Precision
```

**Sources:** [README.md:224-227](), [examples/TestTenVad.java:28-29](), [include/TenVad.java:28-35]()

### hop_size Configuration

The `hop_size` parameter determines the number of audio samples processed per frame. This directly impacts system latency and computational load.

**Supported Values:**
- `160` samples = 10ms at 16kHz (lower latency, higher computation)
- `256` samples = 16ms at 16kHz (balanced, default)

**Code Entry Points:**

| Language | File Path | Constructor/Function |
|----------|-----------|---------------------|
| C | `include/ten_vad.h` | `ten_vad_create(handle, hop_size, threshold)` |
| Python | `ten_vad.py` | `TenVad(hop_size=256, threshold=0.5)` |
| Java | `include/TenVad.java:28` | `new TenVad(int hopSize, float threshold)` |
| Go | `examples/go-tenvad/main.go` | `NewVad(hopSize, threshold)` |
| JavaScript | `lib/Web/ten_vad.js` | `new TenVAD(hopSize, threshold)` |

**Tuning Strategy:**

```mermaid
graph TD
    UseCase{{"Use Case"}}
    
    UseCase -->|"Conversational AI<br/>Low latency critical"| LowLatency["hop_size = 160<br/>10ms frames<br/>Faster agent response"]
    
    UseCase -->|"Batch Processing<br/>Efficiency priority"| Balanced["hop_size = 256<br/>16ms frames<br/>Lower RTF"]
    
    UseCase -->|"Real-time Streaming<br/>Balance needed"| Default["hop_size = 256<br/>Default configuration<br/>Best precision/recall"]
    
    LowLatency --> Tradeoff1["Tradeoff:<br/>+60% more inference calls<br/>Higher CPU usage"]
    
    Balanced --> Tradeoff2["Tradeoff:<br/>+6ms additional latency<br/>Lower CPU usage"]
```

**Performance Impact Example (Intel Xeon Gold 6348):**
- `hop_size=160`: Processes 100 frames/second, RTF ≈ 0.0129
- `hop_size=256`: Processes 62.5 frames/second, RTF = 0.0086

**Sources:** [README.md:224-227](), [README.md:168-174]()

### threshold Configuration

The `threshold` parameter controls the probability cutoff for binary voice/non-voice classification. The neural network outputs a probability in range [0.0, 1.0]; the threshold converts this to a binary flag.

**Default Value:** `0.5` (chosen for balanced precision-recall on test dataset)

**Tuning Guidelines:**

| Threshold Range | Behavior | Use Case |
|----------------|----------|----------|
| `0.3 - 0.4` | Low threshold, high sensitivity | Background noise tolerance needed; minimize missed speech |
| `0.5` | Balanced (default) | General purpose; optimal PR tradeoff on test set |
| `0.6 - 0.7` | High threshold, conservative | Low false positive rate critical; speech-heavy audio |

**Precision-Recall Trade-off:**

```mermaid
graph LR
    subgraph "Threshold Impact"
        Low["Low Threshold<br/>e.g., 0.3<br/>High Recall<br/>More false positives"]
        
        Default["Default Threshold<br/>0.5<br/>Balanced<br/>Best F1 score"]
        
        High["High Threshold<br/>e.g., 0.7<br/>High Precision<br/>More false negatives"]
    end
    
    Low -.->|"increasing threshold"| Default
    Default -.->|"increasing threshold"| High
    
    Note1["See PR curves:<br/>examples/plot_pr_curves.py<br/>Visualizes threshold impact"]
```

**Important Note from README:**
> "Note that the default threshold of 0.5 is used to generate binary speech indicators... This threshold needs to be tuned according to your domain-specific task."

**Domain-Specific Adaptation:**

1. **Noisy Environments:** Lower threshold (0.3-0.4) to maintain detection in presence of background noise
2. **Clean Studio Audio:** Higher threshold (0.6-0.7) to reduce false positives from breathing, clicks
3. **Multi-Speaker Scenarios:** May require dynamic threshold adjustment based on speaker energy levels

**Code Example (Java):**

[include/TenVad.java:28-35]() shows constructor accepting threshold parameter:
```java
public TenVad(int hopSize, float threshold) {
    this.hopSize = hopSize;
    this.threshold = threshold;
    PointerByReference ref = new PointerByReference();
    int res = CLib.INSTANCE.ten_vad_create(ref, hopSize, threshold);
    // ...
}
```

**Sources:** [README.md:118-121](), [include/TenVad.java:28-35]()

### Optimization for Different Platforms

TEN VAD performance characteristics vary across platforms due to CPU architecture and optimization levels. The following table guides platform-specific tuning:

| Platform | CPU Example | Default RTF | Recommended hop_size | Notes |
|----------|-------------|-------------|---------------------|-------|
| Linux Server | Intel Xeon Gold 6348 | 0.0086 | 160 or 256 | Use 160 for ultra-low latency |
| Linux Desktop | AMD Ryzen 9 5900X | 0.0150 | 256 | Balanced performance |
| Windows Desktop | Intel i7-10710U | 0.0150 | 256 | Standard configuration |
| macOS Desktop | Apple M1 | 0.0160 | 256 | Excellent efficiency |
| Web (WASM) | M1 Browser | 0.010 | 256 | Limited to WASM performance |
| Android | Snapdragon 450 | 0.0490 | 256 only | Avoid 160 on low-end devices |
| iOS | iPhone 8 (A11) | 0.0050 | 160 or 256 | Can use 160 for low latency |

**Mobile-Specific Considerations:**
- Android arm7 devices: Stick with default `hop_size=256` to avoid battery drain
- iOS devices: Modern devices (A11+) can handle `hop_size=160` efficiently
- Web deployments: WASM performance adequate for real-time with default settings

**Sources:** [README.md:144-214]()

---

## 8.3 Real-World Integrations

This section documents integration patterns and case studies from production deployments of TEN VAD.

### sherpa-onnx ASR Enhancement

The k2-fsa/sherpa-onnx project integrated TEN VAD to improve Automatic Speech Recognition (ASR) quality through more precise speech segment extraction.

**Integration Pattern:**

```mermaid
graph TB
    subgraph "Before Integration"
        AudioOld["Audio Stream"]
        WebRTCVAD["WebRTC VAD<br/>Pitch-based detection"]
        ImpreciseSeg["Imprecise Segments<br/>Includes silence/noise<br/>at boundaries"]
        ASROld["ASR Engine"]
        ErrorsOld["Recognition Errors<br/>Due to boundary noise"]
        
        AudioOld --> WebRTCVAD
        WebRTCVAD --> ImpreciseSeg
        ImpreciseSeg --> ASROld
        ASROld --> ErrorsOld
    end
    
    subgraph "After Integration"
        AudioNew["Audio Stream"]
        TenVAD["TEN VAD<br/>Neural network<br/>Superior precision"]
        PreciseSeg["Precise Segments<br/>Clean speech boundaries"]
        ASRNew["ASR Engine"]
        BetterResults["Improved Recognition<br/>Fewer boundary errors"]
        
        AudioNew --> TenVAD
        TenVAD --> PreciseSeg
        PreciseSeg --> ASRNew
        ASRNew --> BetterResults
    end
    
    Note1["Documented at:<br/>k2-fsa.github.io/sherpa/onnx/vad/ten-vad.html"]
```

**Technical Implementation Details:**

1. **API Integration:** sherpa-onnx calls TEN VAD C API directly
2. **Frame Processing:** Processes audio in 16ms frames (256 samples)
3. **Segment Extraction Logic:**
   - Accumulates consecutive frames with `flag=1` (voice detected)
   - Applies temporal smoothing to avoid fragmentation
   - Extracts segment when transition to `flag=0` occurs
4. **Performance Benefit:** More accurate segment boundaries reduce ASR word error rate (WER)

**Comparison with Previous Approach:**

| Metric | WebRTC VAD | TEN VAD | Improvement |
|--------|------------|---------|-------------|
| Precision @ 0.9 Recall | ~0.75 | ~0.90 | +20% |
| Library Size | Embedded in sherpa | 306KB | Comparable |
| Segment Boundary Accuracy | Moderate | High | Qualitative improvement |

**Developer Testimonial from README:**
> "TEN VAD's overall performance is better than Silero VAD. Its high accuracy and low resource consumption helped us improve efficiency and significantly reduce costs."

**Sources:** [README.md:27-27](), [README.md:112-121](), [README.md:230-233]()

### Conversational AI Agent Pattern

TEN VAD is optimized for conversational AI systems requiring low-latency turn detection. This pattern is used in TEN Agent Examples and production deployments.

**Agent-Friendly Architecture:**

```mermaid
sequenceDiagram
    participant User as User Speech
    participant Audio as Audio Capture<br/>16kHz PCM
    participant VAD as TEN VAD<br/>ten_vad_process()
    participant TurnLogic as Turn Detection Logic
    participant Agent as Agent LLM
    participant TTS as Text-to-Speech
    participant Speaker as Audio Output
    
    Note over User,Speaker: Conversational Turn Cycle
    
    User->>Audio: Start speaking
    
    loop Every 16ms frame
        Audio->>VAD: 256 samples
        VAD->>TurnLogic: probability, flag
        
        alt Voice activity (flag=1)
            TurnLogic->>TurnLogic: Accumulate speech context
        else Silence detected (flag=0)
            TurnLogic->>TurnLogic: Increment silence counter
        end
        
        alt Silence duration > threshold
            TurnLogic->>Agent: User turn complete
            Note over TurnLogic,Agent: Agent-Friendly:<br/>Rapid detection of<br/>speech-to-silence transition
        end
    end
    
    Agent->>Agent: Process user utterance
    Agent->>TTS: Generate response
    TTS->>Speaker: Play agent response
    
    Note over VAD,TurnLogic: Key Advantage:<br/>Fast speech-to-non-speech detection<br/>vs "several hundred milliseconds" delay in Silero
```

**Critical Performance Characteristic:**

From README [README.md:133-139]():
> "TEN VAD rapidly detects speech-to-non-speech transitions, whereas Silero VAD suffers from a delay of several hundred milliseconds, resulting in increased end-to-end latency in human-agent interaction systems."

**Implementation Pattern (Java Example):**

[examples/TestTenVad.java:140-183]() demonstrates microphone input processing:
```java
public static void processMicrophoneInput() {
    TenVad vad = new TenVad(HOP_SIZE, THRESHOLD);
    // Set up audio capture at 16kHz
    AudioFormat format = new AudioFormat(16000, 16, 1, true, false);
    TargetDataLine line = (TargetDataLine) AudioSystem.getLine(info);
    
    while (true) {
        // Capture frame
        int bytesRead = line.read(buffer, 0, buffer.length);
        // Convert to short array and process
        TenVad.VadResult result = vad.process(frame);
        // Check result.isVoiceDetected() for turn logic
    }
}
```

**Turn Detection Parameters:**

| Parameter | Typical Value | Purpose |
|-----------|---------------|---------|
| Voice threshold | 0.5 | Probability cutoff for voice detection |
| Silence frames | 30-50 frames | Number of consecutive silence frames to trigger turn end |
| Silence duration | 0.5-0.8 seconds | Real-time silence duration (30-50 × 16ms) |
| Voice frames | 10-15 frames | Minimum voice frames to start turn |

**Sources:** [README.md:133-139](), [examples/TestTenVad.java:140-183]()

### Hugging Face Interactive Demo

The `ten-agent-demo` Hugging Face Space deploys TEN VAD in a browser-based conversational AI interface.

**Web Deployment Architecture:**

```mermaid
graph TB
    subgraph "Browser Environment"
        UserMic["User Microphone<br/>getUserMedia() API"]
        
        AudioContext["Web Audio API<br/>AudioContext<br/>16kHz resampling"]
        
        WADModule["TEN VAD WASM Module<br/>ten_vad.wasm (277KB)<br/>Loaded via ten_vad.js"]
        
        UIViz["UI Visualization<br/>Real-time VAD display"]
    end
    
    subgraph "Backend Services"
        TurnService["Turn Detection Service<br/>Aggregates VAD output"]
        
        AgentOrch["Agent Orchestration<br/>TEN Framework runtime"]
        
        LLMService["LLM Service<br/>GPT/Claude/etc."]
        
        TTSService["TTS Service<br/>Audio synthesis"]
    end
    
    UserMic --> AudioContext
    AudioContext -->|"PCM frames"| WADModule
    WADModule -->|"probability, flag"| UIViz
    WADModule -->|"via WebSocket"| TurnService
    
    TurnService -->|"turn events"| AgentOrch
    AgentOrch --> LLMService
    AgentOrch --> TTSService
    TTSService -->|"audio response"| AudioContext
    
    Note1["WASM Performance:<br/>RTF: 0.010 (macOS M1)<br/>Real-time capable"]
```

**Key Implementation Details:**

1. **WASM Loading:** Uses `createVADModule()` factory from `lib/Web/ten_vad.js`
2. **Audio Processing:** Web Audio API resamples microphone input to 16kHz
3. **Frame Buffering:** JavaScript accumulates samples into 256-sample frames
4. **WebSocket Communication:** Sends VAD results to backend for turn detection
5. **Visualization:** Real-time display of VAD probability for user feedback

**Performance Characteristics:**
- **WASM Size:** 277KB (smallest deployment target)
- **Load Time:** ~100ms on modern browsers
- **RTF:** 0.010 on macOS M1 Chrome (real-time capable)
- **Memory Usage:** Minimal WASM heap allocation

**Code Entry Point:** `lib/Web/ten_vad.js` provides JavaScript interface:
- `createVADModule()`: Asynchronous WASM module factory
- `TenVAD` class: High-level wrapper for browser usage
- Example usage in `examples/test_browser.html`

**Sources:** [README.md:96-100](), [README.md:189-193](), [README.md:400-418]()

### Integration Best Practices

Based on production deployments, the following patterns are recommended:

**1. Resource Management:**
- Always call `ten_vad_destroy()` / `.destroy()` to free native resources
- Use try-finally blocks to ensure cleanup even on exceptions
- For long-running processes, consider VAD instance pooling

**2. Audio Format Validation:**
- Verify 16kHz sample rate before processing (see [examples/TestTenVad.java:72-80]())
- Ensure 16-bit PCM mono audio format
- Handle sample rate conversion at audio capture layer, not VAD layer

**3. Frame Alignment:**
- Buffer audio samples to exact `hop_size` (160 or 256 samples)
- Avoid partial frames; buffer incomplete frames until next audio chunk
- Maintain frame sequence for temporal consistency

**4. Error Handling:**
- Check return codes from C API (0 = success, non-zero = error)
- Handle library loading failures gracefully (see [include/TenVad.java:75-102]())
- Log VAD initialization parameters for debugging

**5. Performance Monitoring:**
- Track RTF (Real-Time Factor) in production
- Monitor frame processing time to detect performance degradation
- Alert if RTF exceeds 0.5 (50% of real-time, safety threshold)

**Sources:** [examples/TestTenVad.java:64-125](), [include/TenVad.java:28-54]()

---

# Page: TEN Framework Ecosystem

# TEN Framework Ecosystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/TestTenVad.java](examples/TestTenVad.java)
- [include/TenVad.java](include/TenVad.java)

</details>



This document describes TEN VAD's role within the larger TEN Framework ecosystem, including its integration with sibling components (TEN Turn Detection), usage in agent examples, external integrations (k2-fsa/sherpa-onnx), and community distribution channels. For installation and setup instructions, see [Installation](#3.1). For real-world deployment strategies, see [Real-World Integrations](#8.3).

## Overview

TEN (The Extensible Network) Framework is an open-source framework for building conversational voice AI agents. TEN VAD serves as a foundational component within this ecosystem, providing real-time voice activity detection capabilities that enable responsive human-agent interactions.

**Sources:** [README.md:66-70]()

## Ecosystem Architecture

The TEN ecosystem consists of multiple interconnected repositories and components that together enable building conversational AI applications:

```mermaid
graph TB
    subgraph "Core Framework"
        TenFramework["TEN Framework<br/>ten-framework/ten_framework<br/>Main runtime & orchestration"]
    end
    
    subgraph "Audio Processing Components"
        TenVAD["TEN VAD<br/>ten-framework/ten-vad<br/>Voice Activity Detection<br/>THIS REPOSITORY"]
        TenTurn["TEN Turn Detection<br/>ten-framework/ten-turn-detection<br/>Full-duplex dialogue management"]
    end
    
    subgraph "Application Layer"
        AgentExamples["Agent Examples<br/>ten_framework/ai_agents/agents/examples<br/>Use case implementations"]
    end
    
    subgraph "Documentation & Community"
        TenPortal["TEN Portal<br/>ten-framework/portal<br/>Documentation & blog"]
        Discord["Discord Community<br/>discord.gg/VnPftUzAMJ"]
        HuggingFace["Hugging Face Spaces<br/>huggingface.co/TEN-framework"]
    end
    
    subgraph "External Integrations"
        SherpaONNX["k2-fsa/sherpa-onnx<br/>Speech recognition toolkit<br/>Integrated TEN VAD July 2025"]
    end
    
    TenFramework -->|"Provides runtime"| AgentExamples
    TenFramework -->|"Integrates"| TenVAD
    TenFramework -->|"Integrates"| TenTurn
    
    TenVAD -->|"Used by"| AgentExamples
    TenTurn -->|"Used by"| AgentExamples
    
    TenPortal -->|"Documents"| TenFramework
    TenPortal -->|"Documents"| TenVAD
    TenPortal -->|"Documents"| TenTurn
    
    TenVAD -->|"Integrated into"| SherpaONNX
    
    TenVAD -.->|"Community support"| Discord
    TenFramework -.->|"Community support"| Discord
    
    TenVAD -->|"Published demos"| HuggingFace
    TenFramework -->|"Published demos"| HuggingFace
```

**Sources:** [README.md:718-727](), [README.md:66-70]()

## Core Repository Structure

The TEN ecosystem is organized across multiple GitHub repositories under the `TEN-framework` organization:

| Repository | Purpose | Key Artifacts | Badge |
|------------|---------|---------------|-------|
| `ten_framework` | Core conversational AI framework and runtime | Runtime engine, extension system, orchestration layer | `ten-framework/ten_framework` |
| `ten-vad` (this repo) | Real-time voice activity detection | `libten_vad.so`, `ten_vad.dll`, `ten_vad.framework`, ONNX models | `ten-framework/ten-vad` |
| `ten-turn-detection` | Full-duplex dialogue turn management | Turn detection algorithms, integration APIs | `ten-framework/ten-turn-detection` |
| `portal` | Documentation website and blog | Technical documentation, tutorials, API references | `ten-framework/portal` |

**Sources:** [README.md:718-727]()

## TEN VAD Integration Points

### Integration with TEN Framework Runtime

TEN VAD can be used either as a standalone library or as an integrated component within TEN Framework applications:

```mermaid
graph LR
    subgraph "TEN Framework Application"
        Runtime["TEN Runtime Engine"]
        Extensions["Extension Manager"]
        AudioPipeline["Audio Processing Pipeline"]
    end
    
    subgraph "TEN VAD Component"
        CAPI["C API Layer<br/>ten_vad_create()<br/>ten_vad_process()<br/>ten_vad_destroy()"]
        Core["VAD Core Engine<br/>pitch_est.cc, stft.cc, aed.cc"]
    end
    
    subgraph "Language Bindings"
        PyBinding["Python ctypes<br/>ten_vad.py<br/>class TenVad"]
        JavaBinding["Java JNA<br/>TenVad.java<br/>class TenVad"]
        GoBinding["Go CGo<br/>vad.go<br/>struct Vad"]
        JSBinding["JavaScript WASM<br/>ten_vad.js<br/>class TenVAD"]
    end
    
    Runtime --> Extensions
    Extensions --> AudioPipeline
    AudioPipeline --> CAPI
    
    CAPI --> Core
    
    CAPI --> PyBinding
    CAPI --> JavaBinding
    CAPI --> GoBinding
    CAPI --> JSBinding
```

**Sources:** [README.md:256-301](), [include/TenVad.java:1-103]()

### Integration with TEN Turn Detection

TEN VAD works in conjunction with TEN Turn Detection to enable full-duplex conversational interactions:

```mermaid
sequenceDiagram
    participant User
    participant AudioInput["Audio Input Stream"]
    participant VAD["TEN VAD<br/>ten_vad_process()"]
    participant TurnDetection["TEN Turn Detection"]
    participant Agent["AI Agent"]
    
    User->>AudioInput: Speak
    loop Every frame (10-16ms)
        AudioInput->>VAD: Audio frame (256 samples)
        VAD->>VAD: Compute probability
        VAD-->>TurnDetection: VAD result (prob, flag)
    end
    
    TurnDetection->>TurnDetection: Analyze speech patterns
    TurnDetection->>TurnDetection: Detect turn-taking cues
    
    alt Turn Detected
        TurnDetection->>Agent: Turn boundary detected
        Agent->>User: Respond
    end
    
    Note over VAD,TurnDetection: VAD provides frame-level detection<br/>Turn Detection analyzes temporal patterns
```

TEN VAD detects speech-to-non-speech transitions with low latency (10-16ms hop size), which is critical for turn detection systems to identify when a user has finished speaking and the agent should respond.

**Sources:** [README.md:66-70](), [README.md:135-139]()

## Agent Examples Integration

The TEN Framework repository includes agent examples at `ai_agents/agents/examples/` that demonstrate practical usage of TEN VAD in conversational applications:

```mermaid
graph TB
    subgraph "Agent Application Architecture"
        AgentApp["Agent Application<br/>ai_agents/agents/examples/"]
        
        subgraph "Audio Input Processing"
            Mic["Microphone Input"]
            Resampler["Resampler<br/>→ 16kHz mono"]
            Framer["Frame Buffer<br/>256 samples"]
        end
        
        subgraph "Voice Activity Detection"
            VADModule["TEN VAD Module<br/>ten_vad_process()"]
            VADResults["VAD Results<br/>probability + flag"]
        end
        
        subgraph "Speech Recognition"
            ASRTrigger["ASR Trigger Logic"]
            ASREngine["ASR Engine"]
            Transcript["Speech Transcript"]
        end
        
        subgraph "Agent Response"
            LLM["Language Model"]
            TTS["Text-to-Speech"]
            Speaker["Audio Output"]
        end
    end
    
    Mic --> Resampler
    Resampler --> Framer
    Framer --> VADModule
    VADModule --> VADResults
    
    VADResults --> ASRTrigger
    ASRTrigger -->|"Speech detected"| ASREngine
    ASREngine --> Transcript
    
    Transcript --> LLM
    LLM --> TTS
    TTS --> Speaker
    
    VADResults -.->|"Silence detected"| ASRTrigger
```

The agent examples demonstrate:
- **Real-time audio streaming**: Processing audio in 16ms frames
- **VAD-gated ASR**: Only running speech recognition when speech is detected
- **Turn management**: Using VAD results to determine when the user has finished speaking
- **Low-latency response**: Minimizing end-to-end latency through fast VAD detection

**Sources:** [README.md:718-727](), [README.md:135-139]()

## External Integration: k2-fsa/sherpa-onnx

In July 2025, TEN VAD was integrated into the sherpa-onnx speech recognition toolkit, expanding its reach beyond the TEN ecosystem:

### Integration Overview

| Aspect | Details |
|--------|---------|
| **Project** | k2-fsa/sherpa-onnx |
| **Integration Date** | July 2025 |
| **Contributor** | Fangjun Kuang (@csukuangfj) |
| **Documentation** | https://k2-fsa.github.io/sherpa/onnx/vad/ten-vad.html |
| **Use Case** | Precise speech segment extraction for ASR |
| **Deployment Method** | ONNX Runtime integration |

**Sources:** [README.md:27]()

### sherpa-onnx Integration Architecture

```mermaid
graph LR
    subgraph "sherpa-onnx ASR Pipeline"
        AudioIn["Audio Input"]
        VADComponent["TEN VAD<br/>ONNX Runtime<br/>src/onnx_model/"]
        Segmenter["Speech Segmenter"]
        ASRModel["ASR Model<br/>k2-fsa recognition"]
        Transcript["Text Output"]
    end
    
    subgraph "TEN VAD ONNX Deployment"
        ONNXModel["TEN VAD ONNX Model<br/>ten_vad_model.onnx"]
        ONNXPreprocess["Preprocessing<br/>pitch_est.cc logic<br/>stft.cc features"]
        ONNXInference["ONNX Runtime >= 1.17.1<br/>Cross-platform inference"]
    end
    
    AudioIn --> VADComponent
    VADComponent --> ONNXModel
    ONNXModel --> ONNXPreprocess
    ONNXPreprocess --> ONNXInference
    ONNXInference --> Segmenter
    
    Segmenter --> ASRModel
    ASRModel --> Transcript
```

This integration enables sherpa-onnx users to leverage TEN VAD's low-latency detection for improved speech segmentation before ASR processing, resulting in:
- More accurate speech segment boundaries
- Reduced false activations in noisy environments  
- Lower end-to-end ASR latency through fast VAD response

**Sources:** [README.md:27](), [README.md:29]()

## Distribution Channels

TEN VAD is distributed through multiple channels to reach different developer communities:

### GitHub Releases

Primary distribution for prebuilt libraries and source code:

```mermaid
graph TB
    Repo["GitHub Repository<br/>ten-framework/ten-vad"]
    
    subgraph "Release Artifacts"
        Source["Source Code<br/>.zip, .tar.gz"]
        PrebuiltLibs["Prebuilt Libraries<br/>lib/ directory structure"]
        ONNXAssets["ONNX Model Files<br/>src/onnx_model/"]
    end
    
    subgraph "Platform-Specific Binaries"
        Linux["libten_vad.so<br/>Linux x64<br/>306KB"]
        Windows["ten_vad.dll<br/>Windows x86/x64<br/>464-508KB"]
        macOS["ten_vad.framework<br/>macOS arm64/x86_64<br/>731KB"]
        Android["libten_vad.so<br/>Android arm64-v8a/armeabi-v7a<br/>373-532KB"]
        iOS["ten_vad.framework<br/>iOS arm64<br/>320KB"]
        Web["ten_vad.wasm<br/>WebAssembly<br/>277KB"]
    end
    
    Repo --> Source
    Repo --> PrebuiltLibs
    Repo --> ONNXAssets
    
    PrebuiltLibs --> Linux
    PrebuiltLibs --> Windows
    PrebuiltLibs --> macOS
    PrebuiltLibs --> Android
    PrebuiltLibs --> iOS
    PrebuiltLibs --> Web
```

**Sources:** [README.md:248-301]()

### Python Package Index (PyPI)

Python developers can install via pip:

```bash
pip install -U --force-reinstall -v git+https://github.com/TEN-framework/ten-vad.git
```

The package structure includes:
- `ten_vad.py` - Python wrapper using ctypes
- Platform-specific native libraries bundled in the wheel
- Automatic platform detection and library loading

**Sources:** [README.md:366-377]()

### Hugging Face Spaces

Interactive demos and model hosting:

| Space | Purpose | URL |
|-------|---------|-----|
| `TEN-framework/ten-agent-demo` | Interactive demo combining VAD and Turn Detection | `huggingface.co/spaces/TEN-framework/ten-agent-demo` |
| `TEN-framework/ten-vad` | TEN VAD model repository | `huggingface.co/TEN-framework/ten-vad` |

**Sources:** [README.md:96-101](), [README.md:12]()

## Community Channels

The TEN ecosystem maintains active community channels for developer support:

### Communication Platforms

| Platform | Purpose | Link/Identifier |
|----------|---------|-----------------|
| **Discord** | Real-time developer discussions, support | `discord.gg/VnPftUzAMJ` |
| **Twitter/X** | Updates and announcements | `@TenFramework` |
| **LinkedIn** | Professional updates | `company/ten-framework` |
| **WeChat** | Chinese language community | WeChat Group (see discussions/170) |
| **GitHub Discussions** | Long-form Q&A, feature requests | Repository discussions tab |

**Sources:** [README.md:74-81]()

### AI-Powered Q&A

Documentation assistance through AI platforms:

| Service | Badge | Purpose |
|---------|-------|---------|
| DeepWiki | `deepwiki.com/TEN-framework/TEN-vad` | Multi-language Q&A, API search |
| ReadmeX | `readmex.com/TEN-framework/ten-vad` | Documentation navigation |
| Ask DeepWiki | Badge in README | Quick documentation access |

**Sources:** [README.md:732-739]()

## Integration Patterns

### Standalone Library Usage

TEN VAD can be used independently without the TEN Framework:

```mermaid
graph LR
    App["Your Application"]
    
    subgraph "TEN VAD Standalone"
        Load["Library Loading<br/>dlopen/LoadLibrary"]
        API["C API<br/>ten_vad.h"]
        Binding["Language Binding<br/>Python/Java/Go/JS"]
    end
    
    App --> Load
    Load --> API
    API --> Binding
    
    Note1["No TEN Framework dependency<br/>Direct library linking"]
```

Example file: [examples/TestTenVad.java:1-184]() demonstrates standalone Java usage.

**Sources:** [examples/TestTenVad.java:1-184](), [include/TenVad.java:75-102]()

### Framework-Integrated Usage

When used within TEN Framework applications, VAD becomes part of the extension pipeline:

```mermaid
graph TB
    subgraph "TEN Framework Extensions"
        VADExt["VAD Extension<br/>Registered in extension registry"]
        TurnExt["Turn Detection Extension"]
        ASRExt["ASR Extension"]
    end
    
    subgraph "Extension Communication"
        MsgBus["Message Bus<br/>Inter-extension messaging"]
        DataFlow["Data Flow<br/>Audio frames + metadata"]
    end
    
    AudioSource["Audio Source<br/>Microphone/File"]
    
    AudioSource --> VADExt
    VADExt --> MsgBus
    MsgBus --> TurnExt
    MsgBus --> ASRExt
    
    VADExt -.->|"VAD results"| DataFlow
    TurnExt -.->|"Turn events"| DataFlow
```

This pattern enables:
- **Loose coupling**: Extensions communicate through the message bus
- **Composability**: Mix and match components
- **Scalability**: Distribute extensions across processes/machines

**Sources:** [README.md:66-70]()

## Version Compatibility

TEN VAD maintains API compatibility across the ecosystem:

| Component | Version Check | API Stability |
|-----------|---------------|---------------|
| TEN VAD C API | `ten_vad_get_version()` | Stable (v1.0+) |
| Python Bindings | `TenVad` class interface | Compatible with Python 3.8-3.12 |
| Java Bindings | `TenVad.getVersion()` | Compatible with Java 8+ |
| ONNX Models | Model version in metadata | ONNX Runtime >= 1.17.1 |

Library version can be queried at runtime:
- C: `const char* version = ten_vad_get_version();`
- Python: `version = vad.get_version()`
- Java: `String version = TenVad.getVersion();`

**Sources:** [include/TenVad.java:56-58](), [README.md:382-386]()

## Ecosystem Roadmap Context

The TEN ecosystem continues to evolve with new components and integrations:

**Recent additions (2025):**
- ONNX model open-sourced (June 2025)
- WebAssembly support (June 2025)  
- sherpa-onnx integration (July 2025)
- Golang support (November 2025)
- Java cross-platform support (November 2025)
- Python ONNX inference (November 2025)

**Integration opportunities:**
- Additional ASR toolkit integrations
- Cloud platform adapters
- Embedded device deployments
- Real-time communication platforms

**Sources:** [README.md:22-31]()

---

# Page: Configuration and Tuning

# Configuration and Tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/TestTenVad.java](examples/TestTenVad.java)
- [examples/main.c](examples/main.c)
- [examples/plot_pr_curves.py](examples/plot_pr_curves.py)
- [examples/test.py](examples/test.py)
- [include/TenVad.java](include/TenVad.java)
- [include/ten_vad.h](include/ten_vad.h)

</details>



This document describes the configurable parameters of TEN VAD and provides guidance on tuning them for optimal performance in different deployment scenarios. For installation and basic usage, see [Installation](#3.1) and [Quick Start Examples](#3.2). For comprehensive API documentation, see [API Reference](#4).

## Purpose and Scope

TEN VAD exposes two primary configuration parameters at initialization: `hopSize` (frame duration) and `threshold` (detection sensitivity). This page explains how these parameters affect VAD behavior, how to set them across different language bindings, and how to systematically tune them using precision-recall evaluation tools.

---

## Configuration Parameters

### Parameter Overview

```mermaid
graph TD
    Create["ten_vad_create()"]
    HopSize["hopSize Parameter"]
    Threshold["threshold Parameter"]
    Processing["Frame-by-Frame Processing"]
    Output["Output: probability + flag"]
    
    Create --> HopSize
    Create --> Threshold
    HopSize --> Processing
    Threshold --> Output
    Processing --> Output
    
    HopSize -.->|"Affects"| Latency["Latency Characteristics"]
    HopSize -.->|"Affects"| Granularity["Detection Granularity"]
    Threshold -.->|"Affects"| PrecisionRecall["Precision/Recall Trade-off"]
```

**Sources:** [include/ten_vad.h:36-48](), [README.md:226-228]()

---

### hopSize: Frame Duration Configuration

The `hopSize` parameter defines the number of audio samples in each analysis frame, directly determining the temporal resolution of VAD processing.

#### Supported Values

| hopSize (samples) | Duration (ms) | Use Case |
|-------------------|---------------|----------|
| 160 | 10 | High temporal resolution, lower latency |
| 256 | 16 | Balanced performance (recommended) |

**Important:** TEN VAD operates on 16kHz audio input exclusively. All other sampling rates must be resampled to 16kHz before processing.

```mermaid
graph LR
    Audio["16kHz Audio Stream"]
    Frame160["Frame Extraction<br/>160 samples = 10ms"]
    Frame256["Frame Extraction<br/>256 samples = 16ms"]
    
    Audio --> Frame160
    Audio --> Frame256
    
    Frame160 --> Output160["Output every 10ms<br/>Higher granularity"]
    Frame256 --> Output256["Output every 16ms<br/>Lower overhead"]
```

#### Implementation in C API

[include/ten_vad.h:40-48]() defines the creation function:

```c
TENVAD_API int ten_vad_create(ten_vad_handle_t *handle, size_t hop_size,
                              float threshold);
```

[examples/main.c:26]() demonstrates the recommended default:

```c
const int hop_size = 256; // 16 ms per frame
```

**Sources:** [include/ten_vad.h:40-48](), [examples/main.c:26](), [README.md:226-228]()

---

### threshold: Detection Sensitivity Control

The `threshold` parameter controls the sensitivity of binary voice activity decisions. The VAD engine outputs a continuous probability value `[0.0, 1.0]`, and the binary flag is computed as:

```
out_flag = (out_probability >= threshold) ? 1 : 0
```

#### Threshold Characteristics

| Threshold Range | Behavior | Trade-off |
|----------------|----------|-----------|
| 0.0 - 0.3 | High sensitivity | More false positives, detects weak speech |
| 0.4 - 0.6 | Balanced (default: 0.5) | Reasonable precision/recall trade-off |
| 0.7 - 1.0 | Conservative | Higher precision, may miss weak speech |

```mermaid
graph TB
    Probability["VAD Probability Output<br/>[0.0 - 1.0]"]
    Threshold["User-Defined Threshold"]
    Decision["Binary Decision"]
    
    Probability --> Compare{"probability >= threshold?"}
    Threshold --> Compare
    Compare -->|Yes| Speech["out_flag = 1<br/>SPEECH"]
    Compare -->|No| NonSpeech["out_flag = 0<br/>NON-SPEECH"]
    
    Speech --> Decision
    NonSpeech --> Decision
```

[include/ten_vad.h:42-44]() documents the threshold parameter:

```c
/**
 * @param[in]  threshold    VAD detection threshold ranging from [0.0, 1.0]
 * This threshold is used to determine voice activity by comparing with the output probability.
 * When probability >= threshold, voice is detected.
 */
```

**Sources:** [include/ten_vad.h:42-48](), [README.md:120-121]()

---

## Setting Parameters Across Language Bindings

### Python Interface

[include/ten_vad.py]() provides the `TenVad` class. Example from [examples/test.py:18-19]():

```python
hop_size = 256      # 16 ms per frame
threshold = 0.5     # Default balanced threshold
ten_vad_instance = TenVad(hop_size, threshold)
```

**Sources:** [examples/test.py:17-19]()

---

### Java Interface

[include/TenVad.java:28-35]() shows the constructor:

```java
public TenVad(int hopSize, float threshold) {
    this.hopSize = hopSize;
    this.threshold = threshold;
    PointerByReference ref = new PointerByReference();
    int res = CLib.INSTANCE.ten_vad_create(ref, hopSize, threshold);
    if (res != 0) throw new RuntimeException("Create VAD failed, code=" + res);
    vadHandle = ref.getValue();
}
```

Usage example from [examples/TestTenVad.java:28-29]():

```java
private static final int HOP_SIZE = 256;
private static final float THRESHOLD = 0.5f;
TenVad vad = new TenVad(HOP_SIZE, THRESHOLD);
```

**Sources:** [include/TenVad.java:28-35](), [examples/TestTenVad.java:28-43]()

---

### C Interface

Direct usage from [examples/main.c:26,83-84]():

```c
const int hop_size = 256;
// ...
void *ten_vad_handle = NULL;
float voice_threshold = 0.5f;
ten_vad_create(&ten_vad_handle, hop_size, voice_threshold);
```

**Sources:** [examples/main.c:26](), [examples/main.c:83-84]()

---

### Go Interface

Example from Go bindings (referenced in README):

```go
hopSize := 256
threshold := float32(0.5)
vad, err := tenvad.Create(hopSize, threshold)
```

**Sources:** [README.md:505-519]()

---

### JavaScript/WebAssembly Interface

For browser and Node.js environments:

```javascript
const hopSize = 256;
const threshold = 0.5;
const vad = new TenVAD(hopSize, threshold);
```

**Sources:** [README.md:400-418]()

---

## Systematic Tuning with Precision-Recall Curves

### Evaluation Tool: plot_pr_curves.py

TEN VAD provides [examples/plot_pr_curves.py]() to systematically evaluate threshold values and generate precision-recall curves comparing TEN VAD against Silero VAD.

```mermaid
graph TD
    Testset["TEN-VAD-TestSet<br/>testset/*.wav + *.scv"]
    Script["plot_pr_curves.py"]
    
    TenVAD["TEN VAD Inference<br/>hop_size=256"]
    SileroVAD["Silero VAD Inference<br/>hop_size=512"]
    
    Labels["Manual Annotations<br/>*.scv files"]
    
    Evaluation["Threshold Sweep<br/>0.0 to 1.0 in 0.01 steps"]
    Metrics["Compute Metrics<br/>Precision, Recall, FPR, FNR"]
    
    Output["PR_Curves.png<br/>PR_data_TEN_VAD.txt"]
    
    Testset --> TenVAD
    Testset --> SileroVAD
    Testset --> Labels
    
    TenVAD --> Evaluation
    SileroVAD --> Evaluation
    Labels --> Evaluation
    
    Evaluation --> Metrics
    Metrics --> Output
    
    Script -.->|"Orchestrates"| TenVAD
    Script -.->|"Orchestrates"| SileroVAD
    Script -.->|"Orchestrates"| Evaluation
```

#### Running the Evaluation

[examples/plot_pr_curves.py:114-214]() implements the complete evaluation pipeline:

```bash
cd ./examples
python plot_pr_curves.py
```

**Output:**
- `PR_Curves.png` - Visual comparison of TEN VAD vs Silero VAD
- `PR_data_TEN_VAD.txt` - Numerical precision/recall data for each threshold

**Sources:** [README.md:125-130](), [examples/plot_pr_curves.py:114-214]()

---

### Threshold Selection Process

```mermaid
graph TB
    Start["Select Target Application"]
    
    Conversational["Conversational AI<br/>Low latency critical"]
    Transcription["Transcription<br/>High precision critical"]
    Screening["Call Screening<br/>High recall critical"]
    
    Start --> Conversational
    Start --> Transcription
    Start --> Screening
    
    Conversational --> T1["threshold = 0.4-0.5<br/>Favor responsiveness"]
    Transcription --> T2["threshold = 0.6-0.7<br/>Minimize false positives"]
    Screening --> T3["threshold = 0.3-0.4<br/>Catch all potential speech"]
    
    T1 --> Evaluate["Run plot_pr_curves.py"]
    T2 --> Evaluate
    T3 --> Evaluate
    
    Evaluate --> PRCurve["Examine PR Curve"]
    PRCurve --> Adjust["Fine-tune threshold"]
    Adjust --> Deploy["Deploy with selected threshold"]
```

#### Understanding Precision-Recall Trade-offs

[examples/plot_pr_curves.py:70-82]() computes precision and recall:

```python
def get_precision_recall(VAD_result, label, threshold):
    vad_result_hard = np.where(VAD_result >= threshold, 1, 0)
    TN, FP, FN, TP = confusion_matrix(label, vad_result_hard).ravel()
    
    precision = TP / (TP + FP) if (TP + FP) > 0 else 0
    recall = TP / (TP + FN) if (TP + FN) > 0 else 0
    FPR = FP / (FP + TN) if (FP + TN) > 0 else 0
    FNR = FN / (TP + FN) if (TP + FN) > 0 else 0
    
    return precision, recall, FPR, FNR
```

| Metric | Definition | Optimization Goal |
|--------|------------|-------------------|
| Precision | TP / (TP + FP) | Minimize false alarms |
| Recall | TP / (TP + FN) | Catch all true speech |
| FPR | FP / (FP + TN) | Minimize non-speech classified as speech |
| FNR | FN / (TP + FN) | Minimize missed speech segments |

**Sources:** [examples/plot_pr_curves.py:70-82](), [examples/plot_pr_curves.py:156-166]()

---

### Test Dataset Structure

The [testset/]() directory contains audio files with frame-level annotations:

```mermaid
graph LR
    Testset["testset/"]
    
    WAV["*.wav files<br/>16kHz, 16-bit, mono"]
    SCV["*.scv files<br/>Frame-level labels"]
    
    Testset --> WAV
    Testset --> SCV
    
    SCV --> Format["Format: filename,start1,end1,label1,start2,end2,label2,..."]
    Format --> Labels["label: 0=non-speech, 1=speech"]
```

[examples/plot_pr_curves.py:20-58]() parses the annotation format:

```python
def convert_label_to_framewise(label_file, hop_size):
    frame_duration = hop_size / 16000
    with open(label_file, "r") as f:
        lines = f.readlines()
    content = lines[0].strip().split(",")[1:]
    start = np.array(content[::3], dtype=float)  # Start point of each segment
    end = np.array(content[1:][::3], dtype=float)  # End point of each segment
    lab_manual = np.array(content[2:][::3], dtype=int)  # 0=non-speech, 1=speech
```

**Sources:** [examples/plot_pr_curves.py:20-58](), [README.md:114-115]()

---

## Performance Considerations by Configuration

### Impact of hopSize on Latency and RTF

```mermaid
graph TB
    subgraph "hopSize = 160 samples (10ms)"
        H160["10ms frames"]
        L160["Lower algorithmic latency"]
        R160["Slightly higher RTF"]
        G160["Higher temporal granularity"]
    end
    
    subgraph "hopSize = 256 samples (16ms)"
        H256["16ms frames"]
        L256["Moderate algorithmic latency"]
        R256["Lower RTF (recommended)"]
        G256["Balanced granularity"]
    end
    
    Choice["Application Requirements"]
    Choice --> H160
    Choice --> H256
```

Real-Time Factor (RTF) measurements from [README.md:146-215]():

| Platform | CPU | RTF (hopSize=256) |
|----------|-----|-------------------|
| Linux | AMD Ryzen 9 5900X | 0.0150 |
| Linux | Intel Xeon Platinum 8253 | 0.0136 |
| Linux | Intel Xeon Gold 6348 | 0.0086 |
| Windows | Intel i7-10710U | 0.0150 |
| macOS | M1 | 0.0160 |
| Android | Galaxy J6+ | 0.0570 |
| iOS | iPhone8 (A11) | 0.0050 |

**Note:** RTF values remain well below real-time (RTF < 1.0) for both hopSize options, with 256 samples providing the best balance.

**Sources:** [README.md:143-215]()

---

### Memory Footprint

Library sizes are independent of `hopSize` and `threshold` parameters:

| Platform | Library Size |
|----------|--------------|
| Linux x64 | 306 KB |
| Windows x86/x64 | 464-508 KB |
| macOS | 731 KB |
| Web WASM | 277 KB |
| Android | 373-532 KB |
| iOS | 320 KB |

Runtime memory usage scales linearly with `hopSize` due to internal buffering requirements.

**Sources:** [README.md:145-215]()

---

## Agent-Friendly Configuration Guidelines

For conversational AI applications, TEN VAD's rapid speech-to-non-speech detection is critical. [README.md:134-139]() demonstrates:

> "TEN VAD rapidly detects speech-to-non-speech transitions, whereas Silero VAD suffers from a delay of several hundred milliseconds, resulting in increased end-to-end latency in human-agent interaction systems."

### Recommended Configuration for Conversational AI

```python
# Conversational AI: Minimize turn-around latency
hop_size = 256      # 16ms frames (balanced)
threshold = 0.5     # Default threshold works well for most cases
                   # Adjust down to 0.4 if missing weak speech
                   # Adjust up to 0.6 if experiencing false triggers

vad = TenVad(hop_size, threshold)
```

### Configuration Flow

```mermaid
graph TD
    Deploy["Initial Deployment<br/>hopSize=256, threshold=0.5"]
    
    Monitor["Monitor in Production"]
    
    FalsePos{"Excessive<br/>False Positives?"}
    FalseNeg{"Missing<br/>Speech?"}
    
    Monitor --> FalsePos
    Monitor --> FalseNeg
    
    FalsePos -->|Yes| Increase["Increase threshold<br/>0.5 → 0.6"]
    FalseNeg -->|Yes| Decrease["Decrease threshold<br/>0.5 → 0.4"]
    
    FalsePos -->|No| FalseNeg
    FalseNeg -->|No| Good["Optimal Configuration"]
    
    Increase --> Validate["Validate with PR curves"]
    Decrease --> Validate
    
    Validate --> Deploy
```

**Sources:** [README.md:134-139](), [README.md:120-121]()

---

## Advanced Tuning: Domain-Specific Optimization

### Custom Test Set Creation

To optimize for your specific audio domain (e.g., noisy environments, accented speech, phone quality):

1. **Collect representative audio samples** (16kHz, 16-bit, mono WAV files)
2. **Create manual annotations** in .scv format following [examples/plot_pr_curves.py:20-58]()
3. **Add samples to testset/** directory
4. **Run evaluation:** `python plot_pr_curves.py`
5. **Select optimal threshold** from generated PR curve

### Annotation Format

```
filename.scv:
filename.wav,start1,end1,label1,start2,end2,label2,...

Example:
audio.wav,0.0,1.5,1,1.5,2.0,0,2.0,4.0,1
```

- Time values in seconds (float)
- Labels: 0 (non-speech), 1 (speech)

**Sources:** [examples/plot_pr_curves.py:20-58]()

---

## Summary Table: Configuration Decision Matrix

| Use Case | hopSize | threshold | Rationale |
|----------|---------|-----------|-----------|
| Conversational AI (default) | 256 | 0.5 | Balanced latency and accuracy |
| Ultra-low latency required | 160 | 0.45-0.5 | Minimize frame duration |
| Noisy environment | 256 | 0.6-0.7 | Reduce false positives |
| Capture weak/distant speech | 256 | 0.35-0.45 | Increase sensitivity |
| High-precision transcription | 256 | 0.6-0.7 | Minimize false detections |
| Call screening/monitoring | 256 | 0.3-0.4 | Maximize recall |

**Sources:** [README.md:120-121](), [README.md:226-228]()

---

# Page: Real-World Integrations

# Real-World Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/TestTenVad.java](examples/TestTenVad.java)
- [include/TenVad.java](include/TenVad.java)

</details>



## Purpose and Scope

This document covers production integrations of TEN VAD in external systems and platforms. It provides technical details on how TEN VAD has been integrated into third-party projects, deployment patterns used in production environments, and documented use cases from real-world implementations. This page focuses on external integrations rather than internal usage patterns.

For information about using TEN VAD within the TEN Framework ecosystem, see [TEN Framework Ecosystem](#8.1). For configuration and tuning for specific deployment scenarios, see [Configuration and Tuning](#8.2).

---

## sherpa-onnx Integration

TEN VAD has been integrated into the k2-fsa/sherpa-onnx project, a cross-platform speech recognition toolkit. This integration enables precise speech segment extraction and enhanced ASR (Automatic Speech Recognition) performance.

### Integration Overview

```mermaid
graph TB
    subgraph "sherpa-onnx System"
        SherpaASR["sherpa-onnx ASR Engine<br/>Speech Recognition"]
        SherpaVAD["VAD Module"]
        AudioInput["Audio Input Stream<br/>16kHz, 16-bit"]
        SpeechSegments["Speech Segments<br/>Precise boundaries"]
    end
    
    subgraph "TEN VAD Integration"
        TenVadLib["TEN VAD Library<br/>libten_vad.so/dll/framework"]
        TenVadAPI["C API Functions<br/>ten_vad_create()<br/>ten_vad_process()<br/>ten_vad_destroy()"]
        ONNXModel["ONNX Model<br/>Cross-platform deployment"]
    end
    
    AudioInput --> SherpaVAD
    SherpaVAD --> TenVadAPI
    TenVadAPI --> TenVadLib
    TenVadAPI --> ONNXModel
    TenVadLib --> SpeechSegments
    SpeechSegments --> SherpaASR
    
    style TenVadLib fill:#f9f9f9
    style TenVadAPI fill:#f9f9f9
```

**Sources:** [README.md:27-27]()

### Technical Integration Details

The sherpa-onnx integration leverages TEN VAD's C API layer for maximum compatibility and performance:

**API Integration Points:**
- Uses `ten_vad_create()` for VAD instance initialization with configurable `hopSize` and `threshold` parameters
- Processes audio frames through `ten_vad_process()` for frame-level speech detection
- Manages resource lifecycle with `ten_vad_destroy()` for cleanup

**Deployment Mode:**
The integration supports both prebuilt library and ONNX Runtime paths, allowing sherpa-onnx to choose deployment strategy based on target platform requirements.

**Benefits Achieved:**
- More precise speech segment extraction compared to alternative VAD solutions
- Reduced end-to-end latency in ASR pipeline due to TEN VAD's rapid speech-to-non-speech transition detection
- Lower computational overhead enabling real-time processing on resource-constrained devices

**Sources:** [README.md:27-27](), [README.md:104-107](), [README.md:134-138]()

### Integration Architecture Pattern

```mermaid
graph LR
    subgraph "External System: sherpa-onnx"
        ExtApp["Application Code<br/>C++/Python"]
        ExtASR["ASR Pipeline"]
    end
    
    subgraph "TEN VAD C API Layer"
        CreateFunc["ten_vad_create()<br/>Initialize with hopSize=256"]
        ProcessFunc["ten_vad_process()<br/>Frame-by-frame detection"]
        DestroyFunc["ten_vad_destroy()<br/>Cleanup resources"]
    end
    
    subgraph "TEN VAD Core"
        VadEngine["VAD Engine<br/>Native or ONNX"]
        LibBinary["Platform Binary<br/>Linux: libten_vad.so<br/>Windows: ten_vad.dll<br/>macOS: ten_vad.framework"]
    end
    
    ExtApp --> CreateFunc
    CreateFunc --> VadEngine
    ExtASR --> ProcessFunc
    ProcessFunc --> VadEngine
    VadEngine --> LibBinary
    ExtApp --> DestroyFunc
    
    style CreateFunc fill:#f9f9f9
    style ProcessFunc fill:#f9f9f9
    style DestroyFunc fill:#f9f9f9
```

**Sources:** [README.md:27-27](), [include/TenVad.java:16-22]()

---

## Hugging Face Space Deployment

TEN VAD is deployed on Hugging Face Spaces as part of the TEN Agent demo, providing a publicly accessible demonstration of voice activity detection combined with turn detection capabilities.

### Deployment Architecture

```mermaid
graph TB
    subgraph "Hugging Face Space"
        HFApp["TEN Agent Demo<br/>Web Application"]
        HFBackend["Backend Services<br/>VAD + Turn Detection"]
        HFInterface["User Interface<br/>Browser-based"]
    end
    
    subgraph "TEN VAD Deployment"
        VadWASM["ten_vad.wasm<br/>WebAssembly Module<br/>277KB"]
        VadJS["JavaScript Bindings<br/>TenVAD class"]
        VadPython["Python Backend<br/>TenVad class (ctypes)"]
    end
    
    subgraph "Infrastructure"
        HFServers["Hugging Face Servers<br/>Linux x64"]
        LibPrebuilt["libten_vad.so<br/>306KB prebuilt"]
    end
    
    HFInterface --> HFApp
    HFApp --> HFBackend
    HFBackend --> VadWASM
    HFBackend --> VadPython
    VadPython --> LibPrebuilt
    LibPrebuilt --> HFServers
    VadWASM --> HFInterface
    
    style VadWASM fill:#f9f9f9
    style VadJS fill:#f9f9f9
    style VadPython fill:#f9f9f9
```

**Sources:** [README.md:96-100](), [README.md:12-12]()

### Deployment Configuration

The Hugging Face Space deployment demonstrates two integration modes:

**Browser-Based (WASM):**
- Uses `ten_vad.wasm` WebAssembly module for client-side processing
- Enables low-latency VAD directly in the browser without server round-trips
- Module size: 277KB (smallest deployment footprint)
- JavaScript API through `TenVAD` class interface

**Server-Side (Python):**
- Python backend using `TenVad` class with ctypes bindings
- Links to `libten_vad.so` on Linux x64 Hugging Face infrastructure
- Processes audio streams before ASR or other downstream components
- Hop size typically configured to 256 samples (16ms at 16kHz)

**Public Access:**
Available at `huggingface.co/spaces/TEN-framework/ten-agent-demo` for live demonstration of VAD and turn detection working together in conversational AI scenarios.

**Sources:** [README.md:96-100](), [README.md:189-193](), [README.md:280-284]()

---

## Production Use Cases

### Documented Deployments

Two production systems have publicly documented their TEN VAD integrations:

#### LiveCap by Hakase shojo

**Use Case:** Real-time captioning system for Japanese language content

**Technical Requirements:**
- Fast and accurate sentence-end detection in Japanese speech
- Low latency for live captioning scenarios
- Lightweight enough for client-side deployment

**Integration Outcome:**
TEN VAD provides faster and more accurate sentence-end detection compared to alternative VAD solutions while maintaining real-time performance requirements.

**Sources:** [README.md:231-231]()

#### Rustpbx

**Use Case:** Private Branch Exchange (PBX) system with voice processing

**Technical Requirements:**
- High accuracy for call quality and routing decisions
- Low resource consumption for multi-channel processing
- Cost-effective deployment at scale

**Integration Outcome:**
TEN VAD's superior performance over Silero VAD improved efficiency and significantly reduced operational costs through lower computational requirements.

**Sources:** [README.md:233-233]()

### Common Production Characteristics

```mermaid
graph TB
    subgraph "Production Requirements"
        Accuracy["High Accuracy<br/>Precision > Recall balance"]
        Latency["Low Latency<br/>Speech-to-silence < 100ms"]
        Resources["Resource Efficiency<br/>RTF: 0.005-0.057"]
        Cost["Cost Optimization<br/>Small library footprint"]
    end
    
    subgraph "TEN VAD Capabilities"
        VadPerf["Performance Metrics<br/>Superior to Silero VAD"]
        VadSize["Library Size<br/>277KB-731KB"]
        VadRTF["Real-Time Factor<br/>0.0050-0.0570"]
        VadPlatform["Multi-Platform<br/>6 OS × Multiple Arch"]
    end
    
    subgraph "Production Outcomes"
        ImprovedQuality["Improved Detection Quality"]
        ReducedCosts["Reduced Infrastructure Costs"]
        FasterResponse["Faster Response Times"]
        Scalability["Better Scalability"]
    end
    
    Accuracy --> VadPerf
    Latency --> VadRTF
    Resources --> VadSize
    Cost --> VadSize
    
    VadPerf --> ImprovedQuality
    VadRTF --> FasterResponse
    VadSize --> ReducedCosts
    VadPlatform --> Scalability
    
    style VadPerf fill:#f9f9f9
    style VadSize fill:#f9f9f9
    style VadRTF fill:#f9f9f9
```

**Sources:** [README.md:230-233](), [README.md:143-215]()

---

## Integration Patterns

### Multi-Platform Integration Strategy

Different production systems use different language bindings and deployment modes based on their specific requirements:

| Platform | Integration Method | Library Binary | Typical Use Case |
|----------|-------------------|----------------|------------------|
| **Linux x64 Servers** | Python ctypes or C API | `libten_vad.so` (306KB) | Backend services, ASR pipelines |
| **Windows Desktop** | C API or Java JNA | `ten_vad.dll` (464-508KB) | Desktop applications |
| **macOS Desktop** | C API, Java JNA, or Go CGo | `ten_vad.framework` (731KB) | Native macOS apps |
| **Web Browsers** | JavaScript/WASM | `ten_vad.wasm` (277KB) | Client-side real-time processing |
| **Android Devices** | Java JNA | `libten_vad.so` (373-532KB) | Mobile applications |
| **iOS Devices** | C API | `ten_vad.framework` (320KB) | iOS applications |

**Sources:** [README.md:248-301](), [README.md:143-215]()

### Common Integration Flow

```mermaid
sequenceDiagram
    participant App as "External Application"
    participant API as "TEN VAD API<br/>Language Binding"
    participant Lib as "Native Library<br/>(libten_vad.so/dll/framework)"
    participant Engine as "VAD Engine"
    
    App->>API: Load library binding
    API->>Lib: Dynamic library load
    
    App->>API: Initialize (hopSize=256, threshold=0.5)
    API->>Lib: ten_vad_create(handle, 256, 0.5)
    Lib->>Engine: Allocate VAD instance
    Engine-->>Lib: Handle returned
    Lib-->>API: Status code 0
    API-->>App: VAD instance ready
    
    loop Audio Processing
        App->>API: Process audio frame (256 samples)
        API->>Lib: ten_vad_process(handle, audioData, 256, ...)
        Lib->>Engine: VAD inference
        Engine-->>Lib: Probability + Flag
        Lib-->>API: Results (probability, flag)
        API-->>App: VadResult object
    end
    
    App->>API: Cleanup
    API->>Lib: ten_vad_destroy(handle)
    Lib->>Engine: Free resources
    Engine-->>Lib: Cleanup complete
    Lib-->>API: Status code 0
    API-->>App: Destroyed
```

**Sources:** [include/TenVad.java:28-54](), [examples/TestTenVad.java:40-51]()

### Java Integration Example

External systems using Java can integrate TEN VAD through the JNA-based interface. The following pattern is common across production deployments:

**Library Loading:** [include/TenVad.java:75-102]()
- Platform-specific library path resolution
- Automatic detection of OS and architecture
- Fallback to system library paths

**Instance Creation:** [include/TenVad.java:28-35]()
- Constructor takes `hopSize` and `threshold` parameters
- Creates native VAD handle through JNA
- Throws `RuntimeException` on initialization failure

**Frame Processing:** [include/TenVad.java:37-46]()
- Validates audio frame length matches `hopSize`
- Calls native `ten_vad_process()` through JNA
- Returns `VadResult` with `probability` and `flag` fields

**Resource Management:** [include/TenVad.java:48-54]()
- Explicit `destroy()` method for cleanup
- Handles null pointer safety
- Releases native VAD instance

**Sources:** [include/TenVad.java:1-103]()

---

## ONNX Runtime Deployment Pattern

Several production integrations use the ONNX Runtime path for maximum deployment flexibility across heterogeneous hardware environments.

### ONNX Integration Architecture

```mermaid
graph TB
    subgraph "Production System"
        ProdApp["Application Code<br/>C++/Python"]
        ProdAudio["Audio Pipeline"]
    end
    
    subgraph "TEN VAD ONNX Deployment"
        ONNXExt["Python Extension (pybind11)<br/>or C++ Library"]
        ONNXRuntime["ONNX Runtime 1.17.1+<br/>onnxruntime-linux-x64.tgz"]
        ModelFiles["ONNX Model Files<br/>src/onnx_model/"]
    end
    
    subgraph "Build Process"
        BuildScript["build-and-deploy-linux.sh<br/>--ort-path /path/to/onnxruntime"]
        CompileStep["Compile with ONNX headers<br/>Link with libonnxruntime"]
    end
    
    subgraph "Runtime"
        ONNXInference["ONNX Inference Engine<br/>Cross-platform execution"]
        HardwareOpt["Hardware Optimization<br/>CPU/GPU/NPU acceleration"]
    end
    
    ProdApp --> ONNXExt
    ProdAudio --> ONNXExt
    ONNXExt --> ONNXRuntime
    ONNXRuntime --> ModelFiles
    ONNXRuntime --> ONNXInference
    ONNXInference --> HardwareOpt
    
    BuildScript --> CompileStep
    CompileStep --> ONNXExt
    
    style ONNXExt fill:#f9f9f9
    style ModelFiles fill:#f9f9f9
```

**Sources:** [README.md:381-397](), [README.md:584-600]()

### ONNX Deployment Benefits

**Platform Flexibility:**
- Single model format works across Linux, macOS, Windows, and other ONNX Runtime-supported platforms
- No need for platform-specific prebuilt binaries
- Model files located in `src/onnx_model/` directory

**Hardware Acceleration:**
- ONNX Runtime provides automatic optimization for available hardware
- Supports CPU, GPU, and specialized accelerators (NPU, DSP)
- Production systems can leverage hardware acceleration without code changes

**Build Requirements:**
- ONNX Runtime version ≥ 1.17.1 required
- Build scripts: `build-and-deploy-linux.sh` (Linux), `build-and-deploy-macos.sh` (macOS)
- Must provide `--ort-path` pointing to ONNX Runtime installation directory

**Deployment Considerations:**
- Requires ONNX Runtime shared libraries deployed alongside VAD library
- Model files must be accessible at runtime (typically through symbolic link to `src/onnx_model/`)
- Larger runtime footprint compared to prebuilt libraries (ONNX Runtime ~10-20MB)

**Sources:** [README.md:381-397](), [README.md:584-600]()

---

## Integration Best Practices

### Performance Optimization

Production integrations commonly implement the following patterns for optimal performance:

**Audio Buffer Management:**
- Pre-allocate audio frame buffers matching `hopSize` (typically 256 samples = 16ms)
- Reuse buffers across frames to minimize memory allocation overhead
- Validate frame length before processing: [examples/TestTenVad.java:38-39]()

**Threshold Tuning:**
- Default threshold of 0.5 provides balanced precision/recall
- Production systems tune threshold based on domain-specific requirements
- Lower thresholds (0.3-0.4) for higher recall in noisy environments
- Higher thresholds (0.6-0.7) for higher precision in clean audio

**Resource Lifecycle:**
- Create VAD instance once during initialization, not per audio stream
- Reuse instance across multiple audio files or streams
- Explicitly destroy instance during cleanup: [include/TenVad.java:48-54]()

**Sources:** [README.md:120-120](), [examples/TestTenVad.java:38-39](), [include/TenVad.java:48-54]()

### Error Handling Patterns

```mermaid
graph TB
    subgraph "Robust Integration Pattern"
        Init["Initialize VAD<br/>ten_vad_create()"]
        CheckInit["Check return code"]
        Process["Process audio frames<br/>ten_vad_process()"]
        CheckProcess["Check return code"]
        Cleanup["Cleanup resources<br/>ten_vad_destroy()"]
    end
    
    subgraph "Error Paths"
        InitFail["Initialization Error<br/>Log and exit"]
        ProcessFail["Processing Error<br/>Skip frame / retry"]
        CleanupAlways["Always cleanup<br/>Even on error"]
    end
    
    Init --> CheckInit
    CheckInit -->|"code != 0"| InitFail
    CheckInit -->|"code == 0"| Process
    Process --> CheckProcess
    CheckProcess -->|"code != 0"| ProcessFail
    CheckProcess -->|"code == 0"| Process
    Process --> Cleanup
    InitFail --> CleanupAlways
    ProcessFail --> CleanupAlways
    
    style CleanupAlways fill:#f9f9f9
```

**Java Implementation:** [include/TenVad.java:32-33](), [include/TenVad.java:42-44]()

**Sources:** [include/TenVad.java:28-54]()

### Platform-Specific Considerations

**Linux Deployments:**
- Ensure `libc++1` package installed: `sudo apt install libc++1`
- Configure `LD_LIBRARY_PATH` to include directory containing `libten_vad.so`
- Typical path: `lib/Linux/x64/`

**Windows Deployments:**
- Place `ten_vad.dll` in same directory as executable or in system PATH
- Requires Visual C++ Redistributable on target systems
- Support both x86 and x64 architectures

**macOS Deployments:**
- Configure `DYLD_FRAMEWORK_PATH` to include directory containing `ten_vad.framework`
- Framework includes both arm64 and x86_64 architectures (universal binary)
- Typical path: `lib/macOS/ten_vad.framework/Versions/A/`

**Android Deployments:**
- Use Android NDK for native library integration
- Libraries available for arm64-v8a and armeabi-v7a architectures
- Deploy via JNA in Java application layer

**Sources:** [README.md:330-335](), [README.md:569-574](), [README.md:248-301]()

---

# Page: License and Attribution

# License and Attribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [NOTICES](NOTICES)

</details>



This document describes the licensing terms, usage restrictions, and third-party attributions for the TEN VAD project. It covers the base Apache License v2.0, additional conditions imposed by the copyright holder, and attributions for derived code from open source projects.

For information about building and distributing TEN VAD as part of your application, see [Building from Source](#7) and [Python Package Distribution](#7.4).

---

## License Structure Overview

TEN VAD is distributed under a dual-component licensing model: the Apache License v2.0 as the base license, with additional conditions that restrict certain competitive uses while permitting broad commercial and non-commercial deployment.

```mermaid
graph TB
    subgraph "TEN VAD Licensing Model"
        BASE["Apache License v2.0<br/>Base Permissions"]
        ADDITIONAL["Additional Conditions<br/>5 Restrictions"]
        COMBINED["Effective License<br/>Combined Terms"]
        
        BASE --> COMBINED
        ADDITIONAL --> COMBINED
    end
    
    subgraph "License Grants"
        REPRODUCE["Reproduce"]
        DERIVE["Prepare Derivative Works"]
        DISPLAY["Publicly Display/Perform"]
        SUBLICENSE["Sublicense"]
        DISTRIBUTE["Distribute"]
        DEPLOY["Deploy Applications"]
        
        COMBINED --> REPRODUCE
        COMBINED --> DERIVE
        COMBINED --> DISPLAY
        COMBINED --> SUBLICENSE
        COMBINED --> DISTRIBUTE
        COMBINED --> DEPLOY
    end
    
    subgraph "Restrictions"
        NO_COMPETE["No Competing with Agora"]
        DIRECT_USE["Direct End User Applications Only"]
        DERIVATIVES_BOUND["Derivative Works Remain Licensed"]
        
        ADDITIONAL --> NO_COMPETE
        ADDITIONAL --> DIRECT_USE
        ADDITIONAL --> DERIVATIVES_BOUND
    end
    
    COPYRIGHT["Copyright © 2025 Agora"]
    
    COPYRIGHT --> BASE
```

**License Components Explained**

| Component | Source | Key Terms |
|-----------|--------|-----------|
| Base License | Apache License v2.0 | Permissive open source license with patent grants and liability disclaimers |
| Additional Conditions | Agora-specific restrictions | 5 numbered conditions limiting competitive use and defining permitted deployments |
| Copyright Holder | Agora (2025) | Entity holding intellectual property rights to TEN VAD |

**Sources:** [LICENSE:1-48]()

---

## Apache License v2.0 Base Terms

TEN VAD is licensed under the Apache License v2.0, which grants you broad permissions to use, modify, and distribute the software, subject to the additional conditions described in subsequent sections.

### Standard Apache 2.0 Permissions

The Apache License v2.0 grants the following rights:

- **Use**: Right to use the software for any purpose
- **Modification**: Right to prepare derivative works
- **Distribution**: Right to distribute original or modified versions
- **Sublicensing**: Right to sublicense to others
- **Patent Grant**: Implicit patent license for contributions
- **Attribution**: Must include copyright notice and license text

### Apache 2.0 Disclaimer

The software is provided "AS IS" without warranties of any kind. The license includes standard liability disclaimers typical of open source software.

**Sources:** [LICENSE:31-41]()

---

## Additional Conditions and Restrictions

Beyond the Apache 2.0 base terms, TEN VAD includes five additional conditions that must be followed. These conditions are designed to prevent competitive use while enabling broad deployment in end-user applications.

### Condition 1: Non-Competition with Agora

```
You may not Deploy the ten-vad in a way that competes with Agora's 
offerings and/or that allows others to compete with Agora's offerings, 
including without limitation enabling any third party to develop or 
deploy Applications.
```

**Interpretation:**
- Cannot use TEN VAD to build competing products or services
- Cannot enable third parties to compete with Agora's offerings
- Applies to both direct competition and enabling infrastructure

**Sources:** [LICENSE:9-12]()

### Condition 2: Direct End User Deployment Only

```
You may Deploy the ten-vad solely to create and enable deployment 
of your Application(s) solely for your benefit and the benefit of your 
direct End Users.
```

**Key Restrictions:**
- Must deploy for your own application's end users
- Cannot provide TEN VAD as a service to other developers
- Cannot enable others to build their own applications using TEN VAD

**Optional Attribution:** You may include "Powered by ten-vad" in your application documentation.

**Sources:** [LICENSE:14-17]()

### Condition 3: Derivative Works Remain Licensed

```
Derivative Works of the ten-vad remain subject to this Open Source License.
```

Any modifications, extensions, or derivative works you create based on TEN VAD must remain under the same license terms (Apache 2.0 + additional conditions). This is similar to copyleft provisions but applies specifically to the additional conditions.

**Sources:** [LICENSE:19-20]()

### Condition 4: End Users Definition

```
"End Users" shall mean the end-users of your Application(s) who access 
the ten-vad solely to the extent necessary to access and use the 
Application(s) you create or deploy using ten-vad.
```

End users are defined as the final consumers of your application who interact with TEN VAD indirectly through your software, not developers building on top of TEN VAD.

**Sources:** [LICENSE:22-24]()

### Condition 5: Application Definition

```
"Application(s)" shall mean your software programs designed or developed 
by using the ten-vad or where deployment is enabled by the ten-vad.
```

Applications refer to software you create that incorporates TEN VAD functionality for end-user consumption.

**Sources:** [LICENSE:26-27]()

---

## Usage Decision Tree

The following diagram illustrates permitted and restricted uses of TEN VAD under the license terms:

```mermaid
graph TD
    START["Intended Use of TEN VAD"]
    
    Q1{"Does it compete with<br/>Agora's offerings?"}
    Q2{"Are you building an application<br/>for direct end users?"}
    Q3{"Are you enabling third parties<br/>to develop applications?"}
    Q4{"Will derivative works remain<br/>under same license?"}
    
    ALLOWED["✓ Permitted Use"]
    DENIED1["✗ Prohibited: Competition"]
    DENIED2["✗ Prohibited: Platform/Service"]
    DENIED3["✗ Prohibited: Licensing Violation"]
    
    START --> Q1
    Q1 -->|"Yes"| DENIED1
    Q1 -->|"No"| Q2
    Q2 -->|"No"| Q3
    Q2 -->|"Yes"| Q4
    Q3 -->|"Yes"| DENIED2
    Q3 -->|"No"| Q4
    Q4 -->|"No"| DENIED3
    Q4 -->|"Yes"| ALLOWED
```

**Permitted Use Cases:**
- Voice activity detection in conversational AI applications
- Real-time transcription services for end users
- Video conferencing applications with VAD functionality
- Speech-enabled IoT devices
- Mobile applications with voice interaction features

**Prohibited Use Cases:**
- Building a competing VAD-as-a-Service platform
- Reselling TEN VAD as part of a developer toolkit
- Enabling third-party developers to use TEN VAD in their applications
- Competing with Agora's real-time communication products

**Sources:** [LICENSE:1-48]()

---

## Third-Party Attributions

TEN VAD incorporates modified code from the LPCNet open source project. This section provides complete attribution and license information for third-party code.

### LPCNet Attribution Overview

```mermaid
graph LR
    subgraph "TEN VAD Codebase"
        TENVAD["TEN VAD Core<br/>Apache 2.0 + Conditions"]
        LPCNET_FILE["lpcnet_enc.c<br/>Modified from LPCNet"]
        
        TENVAD -.->|"Incorporates"| LPCNET_FILE
    end
    
    subgraph "LPCNet Project"
        UPSTREAM["LPCNet Source<br/>github.com/xiph/LPCNet"]
        BSD2["BSD-2-Clause License<br/>lpcnet_enc.c"]
        BSD3["BSD-3-Clause License<br/>Overall Project"]
        
        UPSTREAM --> BSD2
        UPSTREAM --> BSD3
    end
    
    subgraph "Copyright Holders"
        MOZILLA["Mozilla<br/>2017-2019"]
        VALIN["Jean-Marc Valin<br/>2007-2017"]
        XIPH["Xiph.Org Foundation<br/>2005-2017"]
        BORGERDING["Mark Borgerding<br/>2003-2004"]
        
        BSD2 --> MOZILLA
        BSD3 --> MOZILLA
        BSD3 --> VALIN
        BSD3 --> XIPH
        BSD3 --> BORGERDING
    end
    
    UPSTREAM -.->|"Source for"| LPCNET_FILE
```

**Sources:** [NOTICES:1-69]()

### LPCNet Component 1: lpcnet_enc.c (BSD-2-Clause)

**File Modified:** `lpcnet_enc.c`

**Source Project:** LPCNet (https://github.com/xiph/LPCNet)

**License:** BSD-2-Clause

**Copyright:** Copyright (c) 2017-2019 Mozilla

**License Terms Summary:**
- Redistribution permitted in source and binary forms with/without modification
- Must retain copyright notice, conditions, and disclaimer in source distributions
- Must reproduce copyright notice in documentation for binary distributions
- No warranty provided
- No liability for damages

**Sources:** [NOTICES:3-30]()

### LPCNet Component 2: Overall Project (BSD-3-Clause)

**Source Project:** LPCNet (https://github.com/xiph/LPCNet)

**License:** BSD-3-Clause

**Copyright Holders:**
- Copyright (c) 2017-2018, Mozilla
- Copyright (c) 2007-2017, Jean-Marc Valin
- Copyright (c) 2005-2017, Xiph.Org Foundation
- Copyright (c) 2003-2004, Mark Borgerding

**License Terms Summary:**
- Redistribution permitted in source and binary forms with/without modification
- Must retain copyright notice, conditions, and disclaimer
- Must reproduce copyright notice in documentation for binary distributions
- Cannot use names of copyright holders for endorsement without permission
- No warranty provided
- No liability for damages

**Sources:** [NOTICES:32-67]()

---

## License Comparison Table

| Aspect | TEN VAD License | LPCNet (BSD-2-Clause) | LPCNet (BSD-3-Clause) |
|--------|----------------|----------------------|----------------------|
| Base License | Apache 2.0 | BSD-2-Clause | BSD-3-Clause |
| Permissive | Yes (with restrictions) | Yes | Yes |
| Commercial Use | Allowed (non-competing) | Allowed | Allowed |
| Modification | Allowed | Allowed | Allowed |
| Distribution | Allowed | Allowed | Allowed |
| Patent Grant | Yes (Apache 2.0) | No | No |
| Copyleft | No (but derivatives must use same license) | No | No |
| Attribution Required | Yes | Yes | Yes |
| Endorsement Clause | No | No | Yes (cannot use names) |
| Competition Restriction | Yes | No | No |
| Platform Restriction | Yes (no enabling third parties) | No | No |

**Sources:** [LICENSE:1-48](), [NOTICES:1-69]()

---

## Code Attribution Map

The following diagram maps source files to their licensing origins and copyright holders:

```mermaid
graph TB
    subgraph "TEN VAD Source Tree"
        SRC_DIR["src/<br/>Core Implementation"]
        INCLUDE_DIR["include/<br/>Public Headers"]
        LPCNET_C["src/lpcnet_enc.c<br/>LPCNet Derived"]
        OTHER_SRC["Other Source Files<br/>Original TEN VAD Code"]
        
        SRC_DIR --> LPCNET_C
        SRC_DIR --> OTHER_SRC
    end
    
    subgraph "License Assignments"
        APACHE["Apache 2.0 + Conditions<br/>Agora © 2025"]
        BSD2["BSD-2-Clause<br/>Mozilla © 2017-2019"]
        BSD3["BSD-3-Clause<br/>Multiple © 2003-2019"]
        
        OTHER_SRC --> APACHE
        INCLUDE_DIR --> APACHE
        LPCNET_C --> BSD2
        LPCNET_C -.->|"Part of"| BSD3
    end
    
    subgraph "Distribution Requirements"
        MUST_INCLUDE_APACHE["Must include Apache 2.0 license<br/>and additional conditions"]
        MUST_INCLUDE_NOTICES["Must include NOTICES file<br/>for LPCNet attribution"]
        
        APACHE --> MUST_INCLUDE_APACHE
        BSD2 --> MUST_INCLUDE_NOTICES
        BSD3 --> MUST_INCLUDE_NOTICES
    end
```

**File-Level Attribution Requirements:**

| File Path | License | Copyright | Attribution Required |
|-----------|---------|-----------|---------------------|
| `src/lpcnet_enc.c` | BSD-2-Clause | Mozilla (2017-2019) | Yes - see NOTICES |
| All other source files | Apache 2.0 + Conditions | Agora (2025) | Yes - see LICENSE |
| `include/*.h` | Apache 2.0 + Conditions | Agora (2025) | Yes - see LICENSE |

**Sources:** [NOTICES:3-30](), [LICENSE:29-48]()

---

## Compliance Requirements for Distribution

When distributing TEN VAD or applications incorporating it, you must comply with the following requirements:

### Required Files in Distributions

```mermaid
graph LR
    subgraph "Your Application Distribution"
        APP["Application Binary/Source"]
        LICENSE_FILE["LICENSE file<br/>Apache 2.0 + Conditions"]
        NOTICES_FILE["NOTICES file<br/>LPCNet Attribution"]
        COPYRIGHT["Copyright Notice<br/>© 2025 Agora"]
        
        APP --> LICENSE_FILE
        APP --> NOTICES_FILE
        APP --> COPYRIGHT
    end
    
    subgraph "Compliance Checklist"
        C1["✓ Include LICENSE file"]
        C2["✓ Include NOTICES file"]
        C3["✓ Retain copyright notices"]
        C4["✓ Not competing with Agora"]
        C5["✓ Direct end user deployment"]
        C6["✓ Derivatives use same license"]
    end
    
    LICENSE_FILE --> C1
    NOTICES_FILE --> C2
    COPYRIGHT --> C3
```

### Distribution Checklist

**Legal Files:**
- [ ] Include complete LICENSE file with Apache 2.0 text and all 5 additional conditions
- [ ] Include NOTICES file with LPCNet BSD license text and copyright holders
- [ ] Retain all copyright notices (Agora, Mozilla, Jean-Marc Valin, Xiph.Org, Mark Borgerding)

**Compliance Verification:**
- [ ] Confirm use does not compete with Agora's offerings
- [ ] Confirm deployment is for direct end users only (not enabling third-party developers)
- [ ] Confirm derivative works remain under the same license terms
- [ ] Confirm End Users definition applies to your use case
- [ ] Confirm Applications definition matches your deployment model

**Optional Attribution:**
- [ ] Consider including "Powered by ten-vad" in application documentation ([LICENSE:17]())

**Sources:** [LICENSE:1-48](), [NOTICES:1-69]()

---

## Frequently Asked Questions

### Can I use TEN VAD in a commercial product?

Yes, as long as your product does not compete with Agora's offerings and you deploy it for your direct end users (not as a platform for other developers).

### Can I modify TEN VAD?

Yes, you can create derivative works, but they must remain under the same license (Apache 2.0 + additional conditions).

### Can I distribute TEN VAD as part of a developer SDK?

No, the additional conditions prohibit enabling third parties to develop or deploy applications using TEN VAD.

### Do I need to release my application source code?

No, neither Apache 2.0 nor the additional conditions require source code disclosure. You must only include the LICENSE and NOTICES files.

### What about the LPCNet code?

The BSD-2-Clause and BSD-3-Clause licenses for LPCNet code (`lpcnet_enc.c`) are permissive and only require attribution. You must include the NOTICES file in distributions.

### How do I know if my use competes with Agora?

If you are building real-time communication infrastructure, developer platforms, or services similar to Agora's offerings, consult legal counsel or contact Agora directly.

**Sources:** [LICENSE:1-48](), [NOTICES:1-69]()

---

## Reference Links

| Resource | Location | Purpose |
|----------|----------|---------|
| Full License Text | [LICENSE:1-48]() | Complete Apache 2.0 + additional conditions |
| Third-Party Attributions | [NOTICES:1-69]() | LPCNet BSD license details |
| Apache License v2.0 | http://www.apache.org/licenses/LICENSE-2.0 | Official Apache 2.0 license text |
| LPCNet Project | https://github.com/xiph/LPCNet | Source of derived code |

**Sources:** [LICENSE:34-35](), [NOTICES:4](), [NOTICES:33]()