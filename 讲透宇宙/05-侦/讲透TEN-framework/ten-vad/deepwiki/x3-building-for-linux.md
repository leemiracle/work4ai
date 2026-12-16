<!-- source: DeepWiki mcp.deepwiki.com · repo TEN-framework/ten-vad · extra page Building for Linux · fetched 2026-11-25 -->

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

