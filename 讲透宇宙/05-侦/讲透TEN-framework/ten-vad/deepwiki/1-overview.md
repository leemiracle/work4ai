<!-- source: DeepWiki mcp.deepwiki.com · repo TEN-framework/ten-vad · page 1 Overview · fetched 2026-11-25 -->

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

