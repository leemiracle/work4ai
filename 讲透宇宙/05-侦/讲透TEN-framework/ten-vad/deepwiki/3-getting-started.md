<!-- source: DeepWiki mcp.deepwiki.com · repo TEN-framework/ten-vad · page 3 Getting Started · fetched 2026-11-25 -->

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

