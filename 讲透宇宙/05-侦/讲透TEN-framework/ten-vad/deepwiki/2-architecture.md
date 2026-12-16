<!-- source: DeepWiki mcp.deepwiki.com · repo TEN-framework/ten-vad · page 2 Architecture · fetched 2026-11-25 -->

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

