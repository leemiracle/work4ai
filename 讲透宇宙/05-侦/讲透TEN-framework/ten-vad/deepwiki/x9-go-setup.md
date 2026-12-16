<!-- source: DeepWiki mcp.deepwiki.com · repo TEN-framework/ten-vad · extra page Go Setup · fetched 2026-11-25 -->

# Go Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/go-tenvad/go.mod](examples/go-tenvad/go.mod)
- [examples/go-tenvad/go.sum](examples/go-tenvad/go.sum)
- [examples/go-tenvad/main.go](examples/go-tenvad/main.go)
- [examples/go-tenvad/vad.go](examples/go-tenvad/vad.go)

</details>



This page covers the installation and configuration of TEN VAD Go bindings, including prerequisites, CGo configuration, platform-specific library path management, and verification steps. For usage examples and code patterns, see [Go Examples](#5.3). For detailed API documentation, see [Go API Reference](#4.4).

## Overview

The TEN VAD Go binding uses CGo to wrap the native C library, providing idiomatic Go interfaces for voice activity detection. The binding automatically detects the host platform and links against the appropriate prebuilt library (`libten_vad.so`, `ten_vad.dll`, or `ten_vad.framework`).

Sources: [README.md:503-521](), [examples/go-tenvad/vad.go:1-36]()

---

## Prerequisites

### Go Version

- **Required**: Go 1.23.6 or higher
- Verified on Go 1.23.6

Sources: [examples/go-tenvad/go.mod:10]()

### System Dependencies

#### Linux
```bash
# Required C++ runtime library
sudo apt update
sudo apt install libc++1
```

#### macOS
- No additional system dependencies required
- Xcode Command Line Tools (for CGo compilation)

#### Windows
- Visual C++ Redistributable (for runtime)
- MinGW-w64 or MSYS2 (for CGo compilation)

Sources: [README.md:569-574]()

### Go Audio Libraries

The example application uses `github.com/go-audio/wav` for WAV file processing:

```bash
go get github.com/go-audio/audio
go get github.com/go-audio/wav
```

These dependencies are optional if you're implementing custom audio input handling.

Sources: [examples/go-tenvad/go.mod:12-16](), [examples/go-tenvad/main.go:20-22]()

---

## CGo Configuration Architecture

```mermaid
graph TB
    subgraph "Go Build Process"
        GoCode["Go Source Files<br/>main.go, vad.go"]
        CgoDirectives["CGo Directives<br/>#cgo CFLAGS/LDFLAGS"]
        BuildTags["Platform Build Tags<br/>darwin, linux, windows"]
    end
    
    subgraph "Platform Detection"
        Darwin["darwin tag<br/>macOS detection"]
        Linux["linux,amd64 tag<br/>Linux x64 detection"]
        Windows["windows,amd64 tag<br/>Windows x64 detection"]
    end
    
    subgraph "Native Libraries"
        MacFW["lib/macOS/<br/>ten_vad.framework"]
        LinuxSO["lib/Linux/x64/<br/>libten_vad.so"]
        WinDLL["lib/Windows/x64/<br/>ten_vad.dll"]
    end
    
    subgraph "Linked Executable"
        Binary["Compiled Go Binary<br/>with CGo integration"]
    end
    
    GoCode --> CgoDirectives
    CgoDirectives --> BuildTags
    
    BuildTags --> Darwin
    BuildTags --> Linux
    BuildTags --> Windows
    
    Darwin --> MacFW
    Linux --> LinuxSO
    Windows --> WinDLL
    
    MacFW --> Binary
    LinuxSO --> Binary
    WinDLL --> Binary
    
    style CgoDirectives fill:#f9f9f9
    style Binary fill:#f9f9f9
```

**CGo Directive Resolution Flow**

The Go compiler uses build tags and CGo directives to select platform-specific linker flags at compile time, linking against the appropriate native library for the target platform.

Sources: [examples/go-tenvad/vad.go:9-29]()

---

## Platform-Specific CGo Directives

### Linux (x64)

The CGo configuration for Linux specifies the library location and runtime path:

```go
#cgo CFLAGS: -I${SRCDIR}/../../include
#cgo linux,amd64 LDFLAGS: -L${SRCDIR}/../../lib/Linux/x64 -lten_vad -Wl,-rpath,'$ORIGIN'/../../lib/Linux/x64
```

| Directive | Purpose |
|-----------|---------|
| `-I${SRCDIR}/../../include` | Include path for `ten_vad.h` header |
| `-L${SRCDIR}/../../lib/Linux/x64` | Library search path |
| `-lten_vad` | Link against `libten_vad.so` |
| `-Wl,-rpath,'$ORIGIN'/../../lib/Linux/x64` | Embed runtime library path relative to executable |

The `$ORIGIN` rpath allows the compiled binary to find `libten_vad.so` relative to its own location, eliminating the need to set `LD_LIBRARY_PATH` after compilation.

Sources: [examples/go-tenvad/vad.go:16-17]()

### macOS (arm64 / x86_64)

The macOS configuration uses the framework linking convention:

```go
#cgo darwin CFLAGS: -I${SRCDIR}/../../lib/macOS/ten_vad.framework/Versions/A/Headers
#cgo darwin LDFLAGS: -F${SRCDIR}/../../lib/macOS -framework ten_vad -Wl,-rpath,${SRCDIR}/../../lib/macOS
```

| Directive | Purpose |
|-----------|---------|
| `-I.../Headers` | Framework header path |
| `-F${SRCDIR}/../../lib/macOS` | Framework search path |
| `-framework ten_vad` | Link against `ten_vad.framework` |
| `-Wl,-rpath,${SRCDIR}/../../lib/macOS` | Embed runtime framework path |

The framework is universal, supporting both Intel (x86_64) and Apple Silicon (arm64) architectures.

Sources: [examples/go-tenvad/vad.go:13-14]()

### Windows (x64)

Windows CGo configuration links against the import library:

```go
#cgo windows,amd64 LDFLAGS: -L${SRCDIR}/../../lib/Windows/x64 -lten_vad
```

| Directive | Purpose |
|-----------|---------|
| `-L${SRCDIR}/../../lib/Windows/x64` | Library search path |
| `-lten_vad` | Link against `ten_vad.lib` (import library) |

**Note**: On Windows, the `ten_vad.dll` must be in the same directory as the executable or in a directory listed in the `PATH` environment variable at runtime.

Sources: [examples/go-tenvad/vad.go:22]()

---

## Installation Steps

### 1. Clone Repository

```bash
git clone https://github.com/TEN-framework/ten-vad.git
cd ten-vad
```

### 2. Navigate to Go Example Directory

```bash
cd examples/go-tenvad
```

The directory structure:

```
examples/go-tenvad/
├── go.mod           # Go module definition
├── go.sum           # Dependency checksums
├── main.go          # Example application
└── vad.go           # CGo wrapper implementation
```

Sources: [README.md:509-521]()

### 3. Install Go Dependencies

```bash
go mod download
```

This installs the required `github.com/go-audio/wav` dependencies specified in `go.mod`.

Sources: [examples/go-tenvad/go.mod:12-16]()

### 4. Build the Example Application

**With Compilation:**

```bash
go build -o tenvad .
```

This creates a `tenvad` executable (or `tenvad.exe` on Windows) with embedded rpath/framework paths.

**Without Compilation (run directly):**

```bash
# Linux
export LD_LIBRARY_PATH=../../lib/Linux/x64:$LD_LIBRARY_PATH
go run .

# macOS
export DYLD_FRAMEWORK_PATH=../../lib/macOS:$DYLD_FRAMEWORK_PATH
go run .

# Windows (PowerShell)
$env:PATH = "..\..\lib\Windows\x64;$env:PATH"
go run .
```

Sources: [README.md:509-519]()

---

## Runtime Library Path Configuration

```mermaid
graph LR
    subgraph "Linux Runtime"
        LinuxBinary["Go Executable"]
        LinuxLib["libten_vad.so"]
        LinuxPath["LD_LIBRARY_PATH<br/>environment variable"]
    end
    
    subgraph "macOS Runtime"
        MacBinary["Go Executable"]
        MacFW["ten_vad.framework"]
        MacPath["DYLD_FRAMEWORK_PATH<br/>or embedded rpath"]
    end
    
    subgraph "Windows Runtime"
        WinBinary["Go Executable"]
        WinDLL["ten_vad.dll"]
        WinPath["PATH or<br/>executable directory"]
    end
    
    LinuxBinary --> LinuxLib
    LinuxPath -.->|"if rpath not embedded"| LinuxLib
    
    MacBinary --> MacFW
    MacPath -.->|"alternative to rpath"| MacFW
    
    WinBinary --> WinDLL
    WinPath --> WinDLL
    
    style LinuxPath fill:#f9f9f9
    style MacPath fill:#f9f9f9
    style WinPath fill:#f9f9f9
```

**Runtime Library Resolution Methods**

The runtime uses different mechanisms per platform to locate native libraries. Compiled binaries with embedded rpaths (Linux/macOS) do not require environment variables.

Sources: [examples/go-tenvad/vad.go:13-22](), [README.md:517-518]()

### Embedded rpath vs Environment Variables

| Method | Platform | Set at | Requires Env Var |
|--------|----------|--------|------------------|
| Embedded rpath | Linux | Compile time (`-Wl,-rpath`) | No |
| Embedded rpath | macOS | Compile time (`-Wl,-rpath`) | No |
| Environment variable | Linux | Runtime (`LD_LIBRARY_PATH`) | Yes (if rpath not set) |
| Environment variable | macOS | Runtime (`DYLD_FRAMEWORK_PATH`) | Yes (if rpath not set) |
| PATH or exe dir | Windows | Runtime | Yes |

The CGo directives in `vad.go` include `-Wl,-rpath` flags, so compiled binaries on Linux and macOS typically do not require environment variables.

Sources: [examples/go-tenvad/vad.go:14,17]()

---

## Go Package Structure

```mermaid
graph TB
    subgraph "Go Package: main"
        MainGo["main.go<br/>Application Entry Point"]
        VadGo["vad.go<br/>CGo Wrapper"]
        
        subgraph "vad.go Components"
            VadStruct["type Vad struct<br/>instance: ten_vad_handle_t<br/>hopSize: int"]
            NewVad["func NewVad()<br/>calls ten_vad_create"]
            Process["func Process()<br/>calls ten_vad_process"]
            Close["func Close()<br/>calls ten_vad_destroy"]
        end
        
        subgraph "CGo Bridge"
            CgoComment["/* ... */<br/>import 'C'"]
            CHeader["#include 'ten_vad.h'"]
        end
    end
    
    subgraph "Native C Library"
        TenVadH["ten_vad.h"]
        LibTenVad["libten_vad.so/.dll/.framework"]
        
        subgraph "C API Functions"
            CreateFn["ten_vad_create()"]
            ProcessFn["ten_vad_process()"]
            DestroyFn["ten_vad_destroy()"]
        end
    end
    
    MainGo --> NewVad
    MainGo --> Process
    MainGo --> Close
    
    NewVad --> VadStruct
    Process --> VadStruct
    Close --> VadStruct
    
    VadGo --> CgoComment
    CgoComment --> CHeader
    CHeader --> TenVadH
    
    NewVad -.->|"C.ten_vad_create"| CreateFn
    Process -.->|"C.ten_vad_process"| ProcessFn
    Close -.->|"C.ten_vad_destroy"| DestroyFn
    
    CreateFn --> LibTenVad
    ProcessFn --> LibTenVad
    DestroyFn --> LibTenVad
    
    style VadGo fill:#f9f9f9
    style CgoComment fill:#f9f9f9
    style LibTenVad fill:#f9f9f9
```

**Go-to-C Call Flow**

The `vad.go` file defines the `Vad` struct and methods that call C functions via CGo's `C.` namespace. The `main.go` file demonstrates usage by loading WAV files and processing audio frames.

Sources: [examples/go-tenvad/vad.go:100-185](), [examples/go-tenvad/main.go:72-138]()

---

## Verification

### Basic Verification

After setup, verify the installation by running the example with the provided test audio file:

```bash
cd examples/go-tenvad

# Run without compilation
export LD_LIBRARY_PATH=../../lib/Linux/x64:$LD_LIBRARY_PATH  # Linux
go run . 

# Or compile and run
go build -o tenvad .
./tenvad
```

Expected output:

```
Starting VAD demo with WAV file processing (using go-audio/wav)...
Successfully loaded WAV with go-audio: ../s0724-s0730.wav, Sample Rate: 16000 Hz, ...
VAD instance created successfully. Hop Size (Frame Size): 256 samples, Threshold: 0.50
Total samples: 156928, Hop size: 256, Number of full frames to process: 613
[0] 0.000031, 0
[1] 0.000046, 0
[2] 0.000214, 0
...
VAD demo with WAV file finished.
```

Sources: [examples/go-tenvad/main.go:72-138]()

### Verifying Library Loading

If you encounter library loading errors, check:

**Linux:**
```bash
# Check if library is found
ldd ./tenvad | grep ten_vad
# Should show: libten_vad.so => /path/to/lib/Linux/x64/libten_vad.so

# Or check embedded rpath
readelf -d ./tenvad | grep RPATH
```

**macOS:**
```bash
# Check framework dependencies
otool -L ./tenvad
# Should show: @rpath/ten_vad.framework/Versions/A/ten_vad

# Check embedded rpath
otool -l ./tenvad | grep -A 2 LC_RPATH
```

**Windows:**
```cmd
REM Check DLL dependencies
dumpbin /DEPENDENTS tenvad.exe
REM Should show: ten_vad.dll
```

Sources: [examples/go-tenvad/vad.go:13-22]()

---

## Common Setup Issues

### Issue: "undefined reference to ten_vad_create"

**Cause**: CGo cannot find the native library during linking.

**Solution**: 
- Verify library exists at path specified in CGo directives
- Check platform build tags match your system (e.g., `linux,amd64`)
- Ensure CGo is enabled: `export CGO_ENABLED=1`

Sources: [examples/go-tenvad/vad.go:16-22]()

### Issue: Runtime error "cannot open shared object file"

**Cause**: Runtime loader cannot find the library.

**Solution**:
```bash
# Linux - set LD_LIBRARY_PATH
export LD_LIBRARY_PATH=/path/to/ten-vad/lib/Linux/x64:$LD_LIBRARY_PATH

# macOS - set DYLD_FRAMEWORK_PATH  
export DYLD_FRAMEWORK_PATH=/path/to/ten-vad/lib/macOS:$DYLD_FRAMEWORK_PATH

# Or use absolute paths in CGo directives and recompile
```

Sources: [README.md:517-518]()

### Issue: "input audio frame length does not match expected hop_size"

**Cause**: Audio buffer size doesn't match the `hopSize` parameter.

**Solution**: Ensure audio frames passed to `Process()` have exactly `hopSize` samples (e.g., 256 samples for 16ms at 16kHz).

Sources: [examples/go-tenvad/vad.go:159-165]()

---

## Next Steps

After successful setup:
- Review [Go API Reference](#4.4) for detailed API documentation
- Explore [Go Examples](#5.3) for usage patterns and code samples
- See [Configuration and Tuning](#8.2) for optimizing VAD parameters

Sources: [README.md:503-521]()

---

