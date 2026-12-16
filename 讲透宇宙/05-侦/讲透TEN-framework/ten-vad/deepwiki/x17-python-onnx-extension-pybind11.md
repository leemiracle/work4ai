<!-- source: DeepWiki mcp.deepwiki.com · repo TEN-framework/ten-vad · extra page Python ONNX Extension (pybind11) · fetched 2026-11-25 -->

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

