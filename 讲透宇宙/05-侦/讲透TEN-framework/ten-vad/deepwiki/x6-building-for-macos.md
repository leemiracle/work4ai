<!-- source: DeepWiki mcp.deepwiki.com · repo TEN-framework/ten-vad · extra page Building for macOS · fetched 2026-11-25 -->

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

