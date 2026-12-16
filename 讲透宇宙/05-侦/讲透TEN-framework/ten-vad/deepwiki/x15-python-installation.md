<!-- source: DeepWiki mcp.deepwiki.com · repo TEN-framework/ten-vad · extra page Python Installation · fetched 2026-11-25 -->

# Python Installation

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



This page covers installing the TEN VAD Python binding, including installation via pip, git clone, and managing dependencies. For usage examples and API documentation, see [Python API Reference](#4.2) and [Python Examples](#5.1). For building the ONNX-based Python extension from source, see [Python Extension with ONNX Runtime](#7.3.2).

## Prerequisites

### Supported Python Versions

TEN VAD has been verified with the following Python versions:

| Python Version | Status | Notes |
|---------------|--------|-------|
| 3.8.19 | ✅ Verified | Minimum supported version |
| 3.9.x | ✅ Verified | Tested in CI |
| 3.10.14 / 3.10.x | ✅ Verified | Recommended |
| 3.11.x | ✅ Verified | Tested in CI |
| 3.12.x | ✅ Verified | Latest tested version |

**Sources:** [README.md:316](), [.github/workflows/test-platforms.yml:10-33]()

### Supported Platforms

The Python binding supports the following platforms with prebuilt native libraries:

| Platform | Architecture | Native Library | Size |
|----------|-------------|----------------|------|
| Linux | x64 | `libten_vad.so` | 306KB |
| Windows | x64 | `ten_vad.dll` | 508KB |
| Windows | x86 | `ten_vad.dll` | 464KB |
| macOS | arm64, x86_64 | `ten_vad.framework` | 731KB |

**Sources:** [README.md:258-279](), [setup.py:36-43]()

## Dependency Overview

```mermaid
graph TB
    subgraph CoreDeps["Core Dependencies"]
        numpy["numpy<br/>import numpy as np<br/>Versions: 1.17.4, 1.26.4"]
    end
    
    subgraph OptionalDeps["Optional Dependencies"]
        scipy["scipy<br/>&gt;=1.5.0"]
        sklearn["scikit-learn<br/>Versions: 1.2.2, 1.5.0"]
        matplotlib["matplotlib<br/>Versions: 3.1.3, 3.10.0"]
        torchaudio["torchaudio<br/>Version: 2.2.2"]
    end
    
    subgraph PlatformRuntime["Platform-Specific Runtime"]
        libc["libc++1<br/>Linux only<br/>Required by libten_vad.so"]
    end
    
    TenVad["TenVad class<br/>include/ten_vad.py:12"] --> numpy
    
    test_py["examples/test.py"] --> scipy
    test_py --> numpy
    
    plot_pr["examples/plot_pr_curves.py"] --> scipy
    plot_pr --> sklearn
    plot_pr --> matplotlib
    plot_pr --> torchaudio
    
    TenVad -.->|"Linux runtime"| libc
```

**Dependency Diagram:** Core dependencies vs. optional dependencies for examples and evaluation. Shows actual Python modules and their import locations.

**Sources:** [README.md:310-318](), [requirements.txt:1](), [examples/requirements.txt:1-4](), [include/ten_vad.py:8]()

## Installation Methods

### Method 1: Install via pip (from GitHub)

The recommended installation method for end users is via pip directly from the GitHub repository:

```bash
pip install -U --force-reinstall -v git+https://github.com/TEN-framework/ten-vad.git
```

**Flags explained:**
- `-U`: Upgrade if already installed
- `--force-reinstall`: Force reinstallation of dependencies
- `-v`: Verbose output for debugging

After installation, verify the package is available:

```python
from ten_vad import TenVad
print("TEN VAD successfully imported")
```

**Sources:** [README.md:368-377](), [.github/workflows/test-platforms.yml:63-70]()

### Method 2: Install via Git Clone

For development or when you need access to examples and test datasets:

#### Step 1: Clone the Repository

```bash
git clone https://github.com/TEN-framework/ten-vad.git
cd ten-vad
```

#### Step 2: Install Core Dependencies

```bash
pip install -r requirements.txt
```

This installs only `numpy`, the sole core dependency.

**Sources:** [README.md:238-240](), [requirements.txt:1]()

#### Step 3: (Optional) Install Example Dependencies

If you plan to run demos or plot PR curves:

```bash
pip install -r examples/requirements.txt
```

This installs `scipy`, `scikit-learn`, `matplotlib`, and `torchaudio`.

**Sources:** [README.md:327-328](), [examples/requirements.txt:1-4]()

#### Step 4: Test the Installation

```bash
cd examples
python test.py s0724-s0730.wav out.txt
```

This processes a sample audio file using the prebuilt libraries.

**Sources:** [README.md:351-361]()

## Package Structure and Library Loading

```mermaid
graph TB
    subgraph GitRepo["Git Repository Structure"]
        repo["ten-vad/"]
        include["include/ten_vad.py<br/>TenVad class definition"]
        lib["lib/"]
        linux["lib/Linux/x64/libten_vad.so"]
        windows["lib/Windows/x64/ten_vad.dll"]
        macos["lib/macOS/ten_vad.framework"]
        repo --> include
        repo --> lib
        lib --> linux
        lib --> windows
        lib --> macos
    end
    
    subgraph PipPkg["Pip Package Structure"]
        pkg["ten_vad/"]
        init["ten_vad/__init__.py<br/>shutil.copy from include/ten_vad.py<br/>setup.py:17"]
        pkglib["ten_vad/lib/<br/>shutil.copytree from lib/<br/>setup.py:20-25"]
        pkglinux["ten_vad/lib/Linux/x64/libten_vad.so"]
        pkgwin["ten_vad/lib/Windows/x64/ten_vad.dll"]
        pkgmac["ten_vad/lib/macOS/ten_vad.framework"]
        pkg --> init
        pkg --> pkglib
        pkglib --> pkglinux
        pkglib --> pkgwin
        pkglib --> pkgmac
    end
    
    subgraph Runtime["Runtime Library Loading"]
        init_method["TenVad.__init__()<br/>ten_vad.py:13"]
        detect["platform.system()<br/>platform.machine()<br/>ten_vad.py:20-22"]
        cdll["ctypes.CDLL()<br/>ten_vad.py:27-70"]
        vad_handler["self.vad_handler<br/>c_void_p<br/>ten_vad.py:73"]
        init_method --> detect
        detect --> cdll
        cdll --> vad_handler
    end
    
    repo -.->|"setup.py:31"| pkg
    
    cdll -.->|"Git clone path<br/>ten_vad.py:22-26"| linux
    cdll -.->|"Pip install path<br/>ten_vad.py:24-29"| pkglinux
```

**Package Structure Diagram:** Shows repository vs. pip package structure, and how `TenVad.__init__()` loads native libraries using `ctypes.CDLL()`.

**Sources:** [setup.py:12-26](), [include/ten_vad.py:13-95]()

### Library Loading Logic

The `TenVad.__init__()` method in [include/ten_vad.py:13-95]() implements platform-specific library loading:

1. **Module Directory Detection** [include/ten_vad.py:18]():
   ```python
   module_dir = os.path.dirname(os.path.abspath(__file__))
   ```

2. **Platform Detection** [include/ten_vad.py:20-72]():
   - `platform.system()` returns: `"Linux"`, `"Darwin"` (macOS), or `"Windows"`
   - `platform.machine()` returns: `"x86_64"`, `"x64"`, `"AMD64"`, etc.

3. **Path Resolution with Fallback** [include/ten_vad.py:21-70]():
   - **Git clone path**: `os.path.join(module_dir, "../lib/[Platform]/[Arch]/[library]")`
   - **Pip install path**: `os.path.join(module_dir, "lib/[Platform]/[Arch]/[library]")`
   - Checks `os.path.exists()` for each path and uses first available

4. **Library Loading** [include/ten_vad.py:27-70]():
   - `ctypes.CDLL(path)` loads the shared library
   - `FileNotFoundError` raised if neither path exists

5. **Function Signature Setup** [include/ten_vad.py:77-94]():
   - Configures `argtypes` and `restype` for C API functions:
     - `ten_vad_create`
     - `ten_vad_destroy`
     - `ten_vad_process`

**Sources:** [include/ten_vad.py:12-95]()

## Platform-Specific Requirements

### Linux Requirements

Linux systems require the `libc++1` C++ standard library:

```bash
# Check if libc++1 is installed
ldconfig -p | grep libc++

# If not installed:
sudo apt update
sudo apt install libc++1
```

Without `libc++1`, you'll encounter library loading errors when importing TenVad.

**Sources:** [README.md:330-335](), [.github/workflows/test-platforms.yml:45-49]()

### Windows Requirements

No additional runtime dependencies are required on Windows. The prebuilt DLLs are self-contained.

**Platform-specific DLL selection:**
- 64-bit Windows: `lib/Windows/x64/ten_vad.dll` (508KB)
- 32-bit Windows: `lib/Windows/x86/ten_vad.dll` (464KB)

**Sources:** [include/ten_vad.py:46-70](), [README.md:267-270]()

### macOS Requirements

No additional runtime dependencies are required on macOS. The framework is self-contained and supports both architectures:

- Apple Silicon (arm64)
- Intel (x86_64)

The `ten_vad.framework` is a universal binary (731KB).

**Sources:** [include/ten_vad.py:33-44](), [README.md:273-277]()

## Installation Flow Diagram

```mermaid
sequenceDiagram
    participant User
    participant pip
    participant GitHub
    participant setup_py as "setup.py"
    participant package as "ten_vad"
    participant native as "libten_vad.so/.dll/.framework"
    
    alt Method 1: pip install
        User->>pip: pip install git+https://github.com/TEN-framework/ten-vad.git
        pip->>GitHub: Clone repository
        GitHub-->>pip: Repository files
        pip->>setup_py: Execute setuptools.setup()
        setup_py->>setup_py: os.makedirs('ten_vad') [setup.py:14]
        setup_py->>setup_py: shutil.copy('include/ten_vad.py', 'ten_vad/__init__.py') [setup.py:17]
        setup_py->>setup_py: shutil.copytree('lib/', 'ten_vad/lib/') [setup.py:24-25]
        setup_py->>package: setuptools.setup(name='ten_vad', version='1.0.6.8') [setup.py:31-47]
        pip->>pip: Install wheel
        setup_py->>setup_py: shutil.rmtree('ten_vad') cleanup [setup.py:50-51]
        pip-->>User: Installation complete
    end
    
    alt Method 2: git clone
        User->>GitHub: git clone https://github.com/TEN-framework/ten-vad.git
        GitHub-->>User: Repository files
        User->>pip: pip install -r requirements.txt
        pip-->>User: numpy installed
        User->>pip: pip install -r examples/requirements.txt (optional)
        pip-->>User: scipy, scikit-learn, matplotlib, torchaudio installed
    end
    
    Note over User,native: Runtime Import
    User->>package: from ten_vad import TenVad
    package->>package: TenVad.__init__() [ten_vad.py:13]
    package->>package: platform.system(), platform.machine() [ten_vad.py:20-22]
    package->>package: os.path.exists() check paths [ten_vad.py:26-70]
    package->>native: ctypes.CDLL(lib_path) [ten_vad.py:27-70]
    native-->>package: self.vad_library handle [ten_vad.py:27]
    package->>package: self.vad_library.ten_vad_create.argtypes [ten_vad.py:77-82]
    package-->>User: TenVad instance ready
```

**Installation Flow Diagram:** Details the pip install process via `setup.py` and runtime library loading via `TenVad.__init__()`.

**Sources:** [setup.py:7-51](), [include/ten_vad.py:12-95](), [README.md:343-377]()

## Verifying Installation

### Test 1: Import Check

```python
from ten_vad import TenVad

# This should print without errors
print("TEN VAD imported successfully")
```

### Test 2: Instance Creation

```python
from ten_vad import TenVad

# Create VAD instance - calls TenVad.__init__() [ten_vad.py:13]
vad = TenVad(hop_size=256, threshold=0.5)
print(f"VAD instance created with hop_size={vad.hop_size}, threshold={vad.threshold}")
# Internally creates vad_handler via ten_vad_create() [ten_vad.py:99-105]
```

### Test 3: Process Audio Frame

```python
from ten_vad import TenVad
import numpy as np

vad = TenVad(hop_size=256, threshold=0.5)

# Create dummy audio frame - must be np.int16 [ten_vad.py:122-123]
audio_frame = np.zeros(256, dtype=np.int16)

# Process frame via vad.process() [ten_vad.py:127-136]
probability, flag = vad.process(audio_frame)
print(f"Probability: {probability:.6f}, Flag: {flag}")
# Internally calls ten_vad_process() [ten_vad.py:129-135]
```

**Sources:** [README.md:373-377](), [include/ten_vad.py:127-136](), [include/ten_vad.py:99-105](), [include/ten_vad.py:115-125]()

## Continuous Integration Testing

GitHub Actions workflow [.github/workflows/test-platforms.yml]() tests both installation methods:

**Test Matrix:**

| Platform | Python Versions | Test Actions |
|----------|----------------|--------------|
| Ubuntu (Linux) | 3.9, 3.10, 3.11, 3.12 | Git clone test [yml:57-60]()<br/>Pip install test [yml:63-70]() |
| macOS | 3.9, 3.10, 3.11, 3.12 | Git clone test [yml:57-60]()<br/>Pip install test [yml:63-70]() |

**Test Scenarios:**

1. **Git Clone Scenario** [.github/workflows/test-platforms.yml:56-60]():
   ```bash
   pip install -r requirements.txt
   pip install -r examples/requirements.txt
   cd examples
   python test.py s0724-s0730.wav output_git_clone.txt
   ```

2. **Pip Install Scenario** [.github/workflows/test-platforms.yml:63-70]():
   ```bash
   pip install .
   python -c "from ten_vad import TenVad; print('Import successful')"
   cd examples
   python test.py s0724-s0730.wav output_pip_install.txt
   ```

**Platform-Specific Setup** [.github/workflows/test-platforms.yml:45-49]():
- Linux: Installs `libc++1` and `libc++abi1` via apt-get
- macOS: No additional setup required

**Sources:** [.github/workflows/test-platforms.yml:1-70]()

## Troubleshooting

### Issue: `FileNotFoundError: Cannot find libten_vad.so`

**Cause:** The `TenVad.__init__()` platform detection logic [include/ten_vad.py:20-72]() couldn't locate the native library.

**Solution:**
1. Verify platform support:
   ```python
   import platform
   print(f"OS: {platform.system()}, Arch: {platform.machine()}")
   # Should return: Linux/x86_64, Darwin/arm64, or Windows/AMD64
   ```

2. Check library paths exist:
   ```python
   import os
   module_dir = os.path.dirname(os.path.abspath(__file__))
   
   # For git clone:
   git_path = os.path.join(module_dir, "../lib/Linux/x64/libten_vad.so")
   print(f"Git path exists: {os.path.exists(git_path)}")
   
   # For pip install:
   pip_path = os.path.join(module_dir, "lib/Linux/x64/libten_vad.so")
   print(f"Pip path exists: {os.path.exists(pip_path)}")
   ```

3. For pip installations, reinstall: `pip install --force-reinstall -v git+https://github.com/TEN-framework/ten-vad.git`

**Sources:** [include/ten_vad.py:18-72]()

### Issue: `OSError: libten_vad.so: cannot open shared object file`

**Cause:** Missing `libc++1` on Linux systems.

**Solution:**
```bash
sudo apt update
sudo apt install libc++1
```

**Sources:** [README.md:330-335]()

### Issue: Processing Fails with AssertionError

**Cause:** Invalid audio data type or shape. The `TenVad.get_input_data()` method [include/ten_vad.py:115-125]() validates input.

**Solution:**
1. Verify data type is `np.int16` [include/ten_vad.py:122-123]():
   ```python
   assert type(audio_data[0]) == np.int16, "audio data type error, must be int16"
   ```

2. Verify shape matches `hop_size` [include/ten_vad.py:117-120]():
   ```python
   assert len(audio_data.shape) == 1 and audio_data.shape[0] == hop_size
   ```

3. Correct usage:
   ```python
   hop_size = 256
   audio_data = np.zeros(hop_size, dtype=np.int16)  # Correct
   # audio_data = np.zeros(hop_size, dtype=np.float32)  # Wrong type!
   # audio_data = np.zeros(512, dtype=np.int16)  # Wrong shape!
   ```

**Sources:** [include/ten_vad.py:115-125]()

## Summary

This page covered three installation methods for the TEN VAD Python binding:

1. **pip install from GitHub** (recommended): Single-command installation for end users
2. **git clone** (development): Full repository access with examples and test datasets
3. **Platform-specific requirements**: libc++1 for Linux, no special requirements for Windows/macOS

The package uses `ctypes.CDLL` to load platform-specific prebuilt native libraries at runtime, with automatic path resolution for both git clone and pip install scenarios. Core dependency is minimal (numpy only), with optional dependencies available for running examples and evaluation scripts.

**Sources:** [README.md:236-397](), [setup.py:1-52](), [include/ten_vad.py:1-139](), [requirements.txt:1](), [examples/requirements.txt:1-4]()

---

