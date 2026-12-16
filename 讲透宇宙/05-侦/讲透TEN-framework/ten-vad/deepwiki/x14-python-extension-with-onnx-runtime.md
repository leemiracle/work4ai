<!-- source: DeepWiki mcp.deepwiki.com · repo TEN-framework/ten-vad · extra page Python Extension with ONNX Runtime · fetched 2026-11-25 -->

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

