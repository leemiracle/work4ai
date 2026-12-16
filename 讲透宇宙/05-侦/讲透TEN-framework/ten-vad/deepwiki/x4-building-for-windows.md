<!-- source: DeepWiki mcp.deepwiki.com · repo TEN-framework/ten-vad · extra page Building for Windows · fetched 2026-11-25 -->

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

