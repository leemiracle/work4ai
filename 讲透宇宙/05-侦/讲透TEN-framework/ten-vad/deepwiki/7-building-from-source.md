<!-- source: DeepWiki mcp.deepwiki.com · repo TEN-framework/ten-vad · page 7 Building from Source · fetched 2026-11-25 -->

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

