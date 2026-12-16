<!-- source: DeepWiki mcp.deepwiki.com · repo TEN-framework/ten-vad · extra page Python Interface (ctypes) · fetched 2026-11-25 -->

# Python Interface (ctypes)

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



## Purpose and Scope

This page documents the ctypes-based Python wrapper for TEN VAD, which provides high-level Python bindings to the native C library. The `TenVad` class in [include/ten_vad.py]() implements platform-specific dynamic library loading and exposes frame-by-frame voice activity detection through a Pythonic interface.

For the alternative ONNX Runtime Python extension using pybind11, see [Python ONNX Extension (pybind11)](#2.4.2). For details on the underlying C API that this wrapper calls, see [C API Layer](#2.2).

**Sources:** [include/ten_vad.py:1-139](), [README.md:304-378]()

---

## Architecture Overview

The Python ctypes interface operates as a thin wrapper layer between Python application code and platform-specific native libraries. The implementation handles platform detection, library path resolution, and ctypes type conversions.

```mermaid
graph TB
    subgraph "Python Application Layer"
        UserCode["User Application Code"]
        NumpyArray["numpy.ndarray<br/>(int16 audio data)"]
    end
    
    subgraph "ten_vad.py ctypes Wrapper"
        TenVadClass["TenVad Class"]
        PlatformDetect["Platform Detection<br/>platform.system()<br/>platform.machine()"]
        PathResolver["Library Path Resolver<br/>git vs pip structure"]
        CtypesBindings["ctypes Function Bindings<br/>ten_vad_create<br/>ten_vad_process<br/>ten_vad_destroy"]
    end
    
    subgraph "Native Library Loading"
        CDLL["ctypes.CDLL"]
        LibLinux["libten_vad.so<br/>(Linux x64)"]
        LibMacOS["ten_vad.framework<br/>(macOS)"]
        LibWinX64["ten_vad.dll<br/>(Windows x64)"]
        LibWinX86["ten_vad.dll<br/>(Windows x86)"]
    end
    
    subgraph "C API Layer"
        CreateFunc["ten_vad_create()"]
        ProcessFunc["ten_vad_process()"]
        DestroyFunc["ten_vad_destroy()"]
    end
    
    UserCode --> TenVadClass
    NumpyArray --> TenVadClass
    TenVadClass --> PlatformDetect
    TenVadClass --> PathResolver
    TenVadClass --> CtypesBindings
    
    PathResolver --> CDLL
    CDLL --> LibLinux
    CDLL --> LibMacOS
    CDLL --> LibWinX64
    CDLL --> LibWinX86
    
    CtypesBindings --> CreateFunc
    CtypesBindings --> ProcessFunc
    CtypesBindings --> DestroyFunc
```

**Diagram: Python ctypes wrapper architecture and library loading flow**

**Sources:** [include/ten_vad.py:12-96]()

---

## Platform Detection and Library Loading

The `TenVad.__init__` constructor performs automatic platform detection and loads the appropriate native library. The implementation supports two directory structures: git repository layout and pip-installed package layout.

### Platform Detection Logic

```mermaid
graph TD
    Start["TenVad.__init__()"]
    GetModuleDir["module_dir = os.path.dirname(__file__)"]
    
    CheckPlatform{"platform.system()"}
    
    Linux["Linux x86_64"]
    Darwin["macOS (Darwin)"]
    Windows{"Windows"}
    
    CheckArch{"platform.machine()"}
    WinX64["x64/AMD64"]
    WinX86["x86 (other)"]
    
    TryGitPath["Try ../lib/.../library"]
    TryPipPath["Try lib/.../library"]
    
    LoadSuccess["CDLL(library_path)"]
    LoadFail["raise FileNotFoundError"]
    
    Start --> GetModuleDir
    GetModuleDir --> CheckPlatform
    
    CheckPlatform -->|"Linux"| Linux
    CheckPlatform -->|"Darwin"| Darwin
    CheckPlatform -->|"Windows"| Windows
    
    Linux --> TryGitPath
    Darwin --> TryGitPath
    
    Windows --> CheckArch
    CheckArch --> WinX64
    CheckArch --> WinX86
    
    WinX64 --> TryGitPath
    WinX86 --> TryGitPath
    
    TryGitPath -->|"exists"| LoadSuccess
    TryGitPath -->|"not found"| TryPipPath
    TryPipPath -->|"exists"| LoadSuccess
    TryPipPath -->|"not found"| LoadFail
```

**Diagram: Platform detection and library path resolution flow**

**Sources:** [include/ten_vad.py:17-72]()

### Library Path Resolution

The implementation tries two path patterns for each platform:

| Platform | Git Clone Path | Pip Install Path |
|----------|---------------|------------------|
| **Linux x64** | `../lib/Linux/x64/libten_vad.so` | `lib/Linux/x64/libten_vad.so` |
| **macOS** | `../lib/macOS/ten_vad.framework/Versions/A/ten_vad` | `lib/macOS/ten_vad.framework/Versions/A/ten_vad` |
| **Windows x64** | `../lib/Windows/x64/ten_vad.dll` | `lib/Windows/x64/ten_vad.dll` |
| **Windows x86** | `../lib/Windows/x86/ten_vad.dll` | `lib/Windows/x86/ten_vad.dll` |

The path resolution logic is implemented in [include/ten_vad.py:20-72](). For git clones, the library is located relative to `include/`, while for pip installations, the library is bundled inside the package directory.

**Sources:** [include/ten_vad.py:20-72](), [setup.py:20-25]()

---

## TenVad Class Implementation

The `TenVad` class encapsulates the VAD lifecycle: creation, processing, and destruction. It maintains internal state and provides Python-friendly method signatures.

### Class Structure

```mermaid
classDiagram
    class TenVad {
        +int hop_size
        +float threshold
        -CDLL vad_library
        -c_void_p vad_handler
        -c_float out_probability
        -c_int32 out_flags
        
        +__init__(hop_size, threshold)
        +create_and_init_handler()
        +process(audio_data) tuple
        +get_input_data(audio_data) c_void_p
        +__del__()
    }
    
    class CDLL {
        <<ctypes>>
        +ten_vad_create()
        +ten_vad_process()
        +ten_vad_destroy()
    }
    
    class numpy_ndarray {
        <<numpy>>
        int16 audio samples
    }
    
    TenVad --> CDLL : uses
    TenVad --> numpy_ndarray : processes
```

**Diagram: TenVad class structure and dependencies**

**Sources:** [include/ten_vad.py:12-137]()

### Constructor Parameters

The constructor accepts two configuration parameters:

- **`hop_size`** (int, default=256): Number of audio samples per frame (160 or 256 samples corresponding to 10ms or 16ms at 16kHz)
- **`threshold`** (float, default=0.5): Probability threshold for binary speech/non-speech classification

The constructor performs the following operations:
1. Stores configuration parameters [include/ten_vad.py:13-15]()
2. Detects platform and loads native library [include/ten_vad.py:17-72]()
3. Initializes ctypes structures for output values [include/ten_vad.py:73-75]()
4. Configures ctypes function signatures [include/ten_vad.py:77-94]()
5. Creates VAD handler via `create_and_init_handler()` [include/ten_vad.py:95]()

**Sources:** [include/ten_vad.py:13-95]()

---

## ctypes Function Bindings

The Python wrapper defines ctypes signatures for three C API functions. These signatures specify argument types and return types for type-safe FFI calls.

### Function Signature Configuration

```mermaid
graph LR
    subgraph "Python ctypes Configuration"
        CreateSig["ten_vad_create<br/>argtypes: [POINTER(c_void_p), c_size_t, c_float]<br/>restype: c_int"]
        ProcessSig["ten_vad_process<br/>argtypes: [c_void_p, c_void_p, c_size_t, POINTER(c_float), POINTER(c_int32)]<br/>restype: c_int"]
        DestroySig["ten_vad_destroy<br/>argtypes: [POINTER(c_void_p)]<br/>restype: c_int"]
    end
    
    subgraph "C API Functions"
        CreateFunc["ten_vad_create"]
        ProcessFunc["ten_vad_process"]
        DestroyFunc["ten_vad_destroy"]
    end
    
    CreateSig -.->|"binds to"| CreateFunc
    ProcessSig -.->|"binds to"| ProcessFunc
    DestroySig -.->|"binds to"| DestroyFunc
```

**Diagram: ctypes function signature bindings to C API**

The binding configuration is established in [include/ten_vad.py:77-94]():

- **`ten_vad_create`**: Takes pointer to handler, hop size, and threshold. Returns status code.
- **`ten_vad_process`**: Takes handler, audio buffer pointer, length, and output pointers. Returns status code.
- **`ten_vad_destroy`**: Takes pointer to handler for cleanup. Returns status code.

**Sources:** [include/ten_vad.py:77-94]()

---

## API Methods

### create_and_init_handler()

Invokes `ten_vad_create` to allocate and initialize the native VAD instance. Asserts successful creation (return code 0).

```
Method: create_and_init_handler()
Location: include/ten_vad.py:97-105
Called by: __init__() during construction
Raises: AssertionError if creation fails
```

**Sources:** [include/ten_vad.py:97-105]()

### process()

The main processing method that performs frame-level VAD inference.

**Method Signature:**
```python
def process(self, audio_data: np.ndarray) -> tuple[float, int]
```

**Parameters:**
- `audio_data`: numpy array of shape `(hop_size,)` with dtype `int16`

**Returns:**
- Tuple of `(probability, flag)` where:
  - `probability`: float in range [0.0, 1.0] indicating speech likelihood
  - `flag`: int (0 or 1) indicating non-speech or speech after threshold

**Processing Flow:**

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Process as "process()"
    participant GetInput as "get_input_data()"
    participant CLib as "vad_library.ten_vad_process"
    
    App->>Process: process(audio_data)
    Process->>Process: Validate shape & dtype
    Process->>GetInput: get_input_data(audio_data)
    GetInput->>GetInput: Extract __array_interface__
    GetInput-->>Process: c_void_p(data_pointer)
    Process->>CLib: ten_vad_process(handler, pointer, size, &prob, &flag)
    CLib-->>Process: Updates out_probability, out_flags
    Process-->>App: (probability.value, flags.value)
```

**Diagram: process() method execution sequence**

**Sources:** [include/ten_vad.py:127-136]()

### get_input_data()

Helper method that validates audio data and extracts a memory pointer for ctypes FFI.

**Validation Logic:**
1. Squeezes array to 1D [include/ten_vad.py:116]()
2. Asserts shape is `(hop_size,)` [include/ten_vad.py:117-120]()
3. Asserts dtype is `np.int16` [include/ten_vad.py:121-123]()
4. Extracts data pointer via `__array_interface__` [include/ten_vad.py:124]()

**Sources:** [include/ten_vad.py:115-125]()

### __del__()

Destructor that ensures cleanup of native resources when the Python object is garbage collected.

Invokes `ten_vad_destroy` with a pointer to the handler. Asserts successful destruction (return code 0).

**Sources:** [include/ten_vad.py:107-113]()

---

## Platform-Specific Implementation Details

### Linux x64

- **Library Path**: `lib/Linux/x64/libten_vad.so`
- **Platform Check**: `platform.system() == "Linux" and platform.machine() == "x86_64"`
- **Runtime Dependency**: Requires `libc++1` system package
- **Library Size**: 306KB

**Sources:** [include/ten_vad.py:20-31](), [README.md:330-335]()

### macOS (Darwin)

- **Library Path**: `lib/macOS/ten_vad.framework/Versions/A/ten_vad`
- **Platform Check**: `platform.system() == "Darwin"`
- **Architecture Support**: Universal binary (arm64 + x86_64)
- **Library Size**: 731KB
- **Note**: Framework structure requires loading the versioned binary, not the top-level framework

**Sources:** [include/ten_vad.py:33-44](), [README.md:623-638]()

### Windows

Windows support includes both x64 and x86 architectures with separate binaries.

#### Windows x64
- **Library Path**: `lib/Windows/x64/ten_vad.dll`
- **Platform Check**: `platform.system() == 'WINDOWS' and platform.machine() in ['X64', 'X86_64', 'AMD64']`
- **Library Size**: 508KB

#### Windows x86
- **Library Path**: `lib/Windows/x86/ten_vad.dll`
- **Platform Check**: `platform.system() == 'WINDOWS'` and architecture not x64
- **Library Size**: 464KB

**Sources:** [include/ten_vad.py:46-70](), [README.md:603-619]()

---

## Package Distribution

The Python package is distributed with platform-specific native libraries bundled inside. The `setup.py` script handles package creation for PyPI distribution.

### Package Structure

```mermaid
graph TB
    subgraph "Source Repository"
        IncludePy["include/ten_vad.py"]
        LibDir["lib/<Platform>/<Arch>/library"]
    end
    
    subgraph "setup.py Build Process"
        CreatePkgDir["Create ten_vad/ package dir"]
        CopyInit["Copy ten_vad.py → __init__.py"]
        CopyLibs["Copy lib/ → ten_vad/lib/<br/>(exclude Android, iOS, Web)"]
    end
    
    subgraph "Installed Package"
        InitPy["ten_vad/__init__.py<br/>(TenVad class)"]
        PkgLibs["ten_vad/lib/Linux/x64/<br/>ten_vad/lib/Windows/x64/<br/>ten_vad/lib/macOS/..."]
    end
    
    IncludePy --> CopyInit
    LibDir --> CopyLibs
    
    CopyInit --> InitPy
    CopyLibs --> PkgLibs
```

**Diagram: Package distribution structure transformation**

### setup.py Configuration

The setup script [setup.py:1-52]() performs these operations:

1. **Creates package directory structure** [setup.py:12-14]()
2. **Copies Python interface to `__init__.py`** [setup.py:16-17]()
3. **Copies library directory** [setup.py:19-25]() excluding mobile and web platforms
4. **Configures package metadata** [setup.py:31-47]()
5. **Specifies `package_data`** [setup.py:36-43]() to include platform-specific binaries
6. **Cleans up temporary directory** [setup.py:49-51]()

### Included Platforms

The package includes libraries for desktop platforms only:

| Platform | Binary Path in Package |
|----------|------------------------|
| Linux x64 | `ten_vad/lib/Linux/x64/libten_vad.so` |
| Windows x64 | `ten_vad/lib/Windows/x64/ten_vad.dll` |
| Windows x86 | `ten_vad/lib/Windows/x86/ten_vad.dll` |
| macOS | `ten_vad/lib/macOS/ten_vad.framework/Versions/A/ten_vad` |

Mobile platforms (Android, iOS) and Web (WebAssembly) are excluded via `ignore_patterns` [setup.py:25]().

**Sources:** [setup.py:1-52](), [MANIFEST.in:1-27]()

---

## Usage Patterns

### Git Clone Scenario

When using TEN VAD from a git clone, the Python script runs from the `examples/` directory, and the library is located at `../lib/`:

```
Project Structure:
ten-vad/
├── include/
│   └── ten_vad.py
├── lib/
│   ├── Linux/x64/libten_vad.so
│   ├── Windows/x64/ten_vad.dll
│   └── macOS/ten_vad.framework/
└── examples/
    └── test.py  ← execution context
```

The path resolver tries `../lib/` first [include/ten_vad.py:22]().

**Sources:** [README.md:343-363](), [.github/workflows/test-platforms.yml:56-60]()

### Pip Install Scenario

After `pip install`, the package structure embeds libraries inside the `ten_vad` package:

```
site-packages/
└── ten_vad/
    ├── __init__.py  ← TenVad class (was ten_vad.py)
    └── lib/
        ├── Linux/x64/libten_vad.so
        ├── Windows/x64/ten_vad.dll
        └── macOS/ten_vad.framework/
```

The path resolver tries `lib/` relative to `__init__.py` [include/ten_vad.py:24]().

**Sources:** [README.md:366-378](), [.github/workflows/test-platforms.yml:62-70]()

---

## CI/CD Testing

The GitHub Actions workflow [.github/workflows/test-platforms.yml]() validates both usage scenarios across multiple Python versions and platforms.

### Test Matrix

| Platform | Python Versions | Scenarios Tested |
|----------|----------------|------------------|
| **Ubuntu** | 3.9, 3.10, 3.11, 3.12 | Git clone + pip install |
| **macOS** | 3.9, 3.10, 3.11, 3.12 | Git clone + pip install |

### Workflow Steps

1. **System Dependencies**: Installs `libc++1` on Linux [.github/workflows/test-platforms.yml:45-49]()
2. **Git Clone Test**: Runs `python test.py` from examples/ [.github/workflows/test-platforms.yml:56-60]()
3. **Pip Install**: Runs `pip install .` [.github/workflows/test-platforms.yml:62-63]()
4. **Import Test**: Validates `from ten_vad import TenVad` succeeds [.github/workflows/test-platforms.yml:66-67]()
5. **Pip Usage Test**: Runs `python test.py` with installed package [.github/workflows/test-platforms.yml:68-70]()

**Sources:** [.github/workflows/test-platforms.yml:1-70]()

---

