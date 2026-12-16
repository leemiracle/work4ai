<!-- source: DeepWiki mcp.deepwiki.com · repo TEN-framework/ten-vad · extra page C++ Demo with ONNX Runtime · fetched 2026-11-25 -->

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

