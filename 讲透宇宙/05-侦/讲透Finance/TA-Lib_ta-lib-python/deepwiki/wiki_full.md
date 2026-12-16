# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)
- [talib/__init__.py](talib/__init__.py)

</details>



This document provides a high-level introduction to the ta-lib-python repository, explaining its purpose as a Python wrapper for the TA-Lib C library, its core capabilities, and the three main API interfaces it provides. For detailed architectural information, see [Architecture](#2). For specific API usage patterns, see [APIs](#3). For installation procedures, see [Installation](#1.1).

## What is ta-lib-python

ta-lib-python is a Python wrapper for the [TA-Lib C library](http://ta-lib.org) built using Cython instead of SWIG. TA-Lib (Technical Analysis Library) is widely used by trading software developers for performing technical analysis of financial market data, providing 150+ indicators including ADX, MACD, RSI, Stochastic, Bollinger Bands, and candlestick pattern recognition.

The wrapper provides significantly improved performance over the original SWIG-based Python bindings, delivering results 2-4 times faster through efficient Cython compilation and NumPy array operations. The core extension module `_ta_lib` exposes all TA-Lib functions through three distinct API paradigms: direct function calls (Function API), object-oriented wrappers (Abstract API), and real-time streaming (Streaming API).

Sources: [README.md:11-27](), [talib/__init__.py:109-134]()

## Indicator Categories and Functions

ta-lib-python provides 150+ technical analysis indicators organized into 10 categories, accessible through the `get_function_groups()` function defined at [talib/__init__.py:337-342]():

| Category | Example Functions | Count | Group Key |
|----------|-------------------|-------|-----------|
| Overlap Studies | `SMA`, `EMA`, `BBANDS`, `SAR`, `KAMA` | 17 | `'Overlap Studies'` |
| Momentum Indicators | `RSI`, `MACD`, `STOCH`, `ADX`, `AROON` | 30 | `'Momentum Indicators'` |
| Volume Indicators | `OBV`, `AD`, `ADOSC` | 3 | `'Volume Indicators'` |
| Volatility Indicators | `ATR`, `NATR`, `TRANGE` | 3 | `'Volatility Indicators'` |
| Price Transform | `AVGPRICE`, `MEDPRICE`, `TYPPRICE`, `WCLPRICE` | 4 | `'Price Transform'` |
| Pattern Recognition | `CDLDOJI`, `CDLHAMMER`, `CDLENGULFING` | 61 | `'Pattern Recognition'` |
| Cycle Indicators | `HT_DCPERIOD`, `HT_DCPHASE`, `HT_SINE` | 5 | `'Cycle Indicators'` |
| Statistic Functions | `CORREL`, `BETA`, `LINEARREG`, `STDDEV` | 9 | `'Statistic Functions'` |
| Math Operators | `ADD`, `SUB`, `MULT`, `MIN`, `MAX` | 11 | `'Math Operators'` |
| Math Transform | `SIN`, `COS`, `LOG10`, `SQRT`, `ASIN` | 15 | `'Math Transform'` |

The `__function_groups__` dictionary at [talib/__init__.py:147-326]() maps category names to lists of function names. Users can retrieve this information via:
- `talib.get_functions()` - Returns flat list of all function names
- `talib.get_function_groups()` - Returns dict with category groupings

**Function Naming Convention:**
- Candlestick patterns: Prefixed with `CDL` (e.g., `CDLDOJI`, `CDLHAMMER`)
- Hilbert Transform: Prefixed with `HT_` (e.g., `HT_DCPERIOD`, `HT_TRENDLINE`)
- Moving averages: Type specified via `MA_Type` enum (lines 110, 428)

Sources: [talib/__init__.py:147-342](), [README.md:570-750]()

## Three API Interfaces

ta-lib-python provides three distinct API interfaces to accommodate different use cases:

### System Architecture Overview

```mermaid
graph TB
    subgraph "User Layer"
        UserApp["User Application"]
    end
    
    subgraph "Python API Layer"
        FuncAPI["Function API<br/>talib.SMA<br/>talib.MACD"]
        AbstractAPI["Abstract API<br/>talib.abstract.Function<br/>talib.abstract.SMA"]
        StreamAPI["Streaming API<br/>talib.stream.SMA<br/>stream_SMA"]
    end
    
    subgraph "Compatibility Layer - talib/__init__.py"
        WrapperDec["_wrapper decorator<br/>lines 40-104"]
        TypeDetect["isinstance checks<br/>_pd_Series, _pl_Series"]
        Convert["to_numpy().astype(float)<br/>Index preservation"]
    end
    
    subgraph "Cython Extension Layer"
        TalibInit["talib/__init__.py<br/>__TA_FUNCTION_NAMES__<br/>_ta_initialize/_ta_shutdown"]
        TalibPyx["talib/_ta_lib.pyx<br/>Main Cython module"]
        FuncPxi["talib/_func.pxi<br/>Batch functions<br/>Generated code"]
        AbstractPxi["talib/_abstract.pxi<br/>Function class<br/>Metadata"]
        StreamPxi["talib/_stream.pxi<br/>stream_* functions<br/>Generated code"]
        CommonPxi["talib/_common.pxi<br/>check_array<br/>check_length"]
    end
    
    subgraph "Native Library"
        TalibC["TA-Lib C Library<br/>libta-lib / libta_lib<br/>TA_* functions"]
    end
    
    UserApp --> FuncAPI
    UserApp --> AbstractAPI
    UserApp --> StreamAPI
    
    FuncAPI --> WrapperDec
    AbstractAPI --> WrapperDec
    StreamAPI --> WrapperDec
    
    WrapperDec --> TypeDetect
    TypeDetect --> Convert
    Convert --> TalibInit
    
    TalibInit --> TalibPyx
    TalibPyx --> FuncPxi
    TalibPyx --> AbstractPxi
    TalibPyx --> StreamPxi
    TalibPyx --> CommonPxi
    
    FuncPxi --> TalibC
    AbstractPxi --> TalibC
    StreamPxi --> TalibC
    CommonPxi --> TalibC
```

Sources: [talib/__init__.py:40-106](), [talib/__init__.py:109-134](), [setup.py:95-103]()

### Module Structure and Imports

```mermaid
graph TB
    subgraph "Package Root - talib/"
        InitPy["__init__.py<br/>Lines 1-345"]
        FuncModule["func module<br/>Imported from _ta_lib"]
        StreamModule["stream module<br/>stream_* functions"]
        AbstractModule["abstract module<br/>Function class"]
    end
    
    subgraph "Core Extension - talib/_ta_lib"
        TalibPyx["_ta_lib.pyx<br/>Main Cython file"]
        FuncPxi["_func.pxi<br/>~150 function wrappers<br/>SMA, MACD, RSI, etc"]
        StreamPxi["_stream.pxi<br/>stream_SMA, stream_MACD, etc"]
        AbstractPxi["_abstract.pxi<br/>Function class<br/>info/parameters/lookback"]
        CommonPxi["_common.pxi<br/>check_array<br/>check_length<br/>check_begidx"]
    end
    
    subgraph "Exports from _ta_lib"
        FuncNames["__TA_FUNCTION_NAMES__<br/>List of ~150 function names"]
        MAType["MA_Type enum<br/>SMA, EMA, DEMA, etc"]
        TaFuncs["_ta_initialize<br/>_ta_shutdown<br/>set_unstable_period<br/>get_unstable_period"]
        Version["__ta_version__"]
    end
    
    InitPy --> FuncModule
    InitPy --> StreamModule
    InitPy --> AbstractModule
    
    FuncModule --> TalibPyx
    StreamModule --> TalibPyx
    AbstractModule --> TalibPyx
    
    TalibPyx --> FuncPxi
    TalibPyx --> StreamPxi
    TalibPyx --> AbstractPxi
    TalibPyx --> CommonPxi
    
    TalibPyx --> FuncNames
    TalibPyx --> MAType
    TalibPyx --> TaFuncs
    TalibPyx --> Version
```

Sources: [talib/__init__.py:109-134](), [README.md:397-548]()

## Data Format Support

The library provides comprehensive support for multiple data formats through the `_wrapper` decorator defined in [talib/__init__.py:40-106]():

### Data Flow Through `_wrapper`

```mermaid
graph TB
    subgraph "Input Detection"
        Input["User input<br/>args, kwds"]
        CheckPL["isinstance(arg, _pl_Series)"]
        CheckPD["isinstance(arg, _pd_Series)"]
        CheckMix["Check for mixed types"]
    end
    
    subgraph "Conversion to NumPy"
        PLConvert["pl_Series.to_numpy()<br/>.astype(float)"]
        PDConvert["pd_Series.to_numpy()<br/>.astype(float)"]
        PDIndex["Extract pd.Series.index"]
        NPPass["Pass through numpy arrays"]
    end
    
    subgraph "TA-Lib Calculation"
        FuncCall["func(*_args, **_kwds)<br/>Returns numpy arrays"]
    end
    
    subgraph "Result Reconstruction"
        StreamCheck["Check is_streaming_fn_result<br/>hasattr(result, '__len__')"]
        PLResult["_pl_Series(arr)<br/>Rebuild polars"]
        PDResult["_pd_Series(arr, index=index)<br/>Rebuild pandas"]
        NPResult["Return numpy array"]
    end
    
    Input --> CheckPL
    Input --> CheckPD
    CheckPL --> CheckMix
    CheckPD --> CheckMix
    
    CheckMix -->|polars| PLConvert
    CheckMix -->|pandas| PDConvert
    CheckMix -->|numpy| NPPass
    
    PDConvert --> PDIndex
    PLConvert --> FuncCall
    PDConvert --> FuncCall
    NPPass --> FuncCall
    
    FuncCall --> StreamCheck
    
    StreamCheck -->|streaming| NPResult
    StreamCheck -->|batch polars| PLResult
    StreamCheck -->|batch pandas| PDResult
    StreamCheck -->|batch numpy| NPResult
```

**Supported Data Types:**
- **NumPy `ndarray`**: Primary internal format, passed directly to C library
- **Pandas `Series`/`DataFrame`**: Converted to NumPy with index preservation via `to_numpy().astype(float)`
- **Polars `Series`/`DataFrame`**: Converted to NumPy via `to_numpy().astype(float)`
- **Mixed format protection**: Raises `Exception("Cannot mix polars and pandas")` at line 57

Sources: [talib/__init__.py:38-106](), [README.md:407-408](), [README.md:473-476]()

## Version History and Branches

ta-lib-python maintains three feature branches to support different combinations of TA-Lib C library and NumPy versions:

| Branch | TA-Lib C Version | NumPy Version | Library Name | Latest Release |
|--------|-----------------|---------------|--------------|----------------|
| 0.4.x | TA-Lib 0.4.x | NumPy 1.x | `ta_lib` (setup.py old default) | 0.4.38 |
| 0.5.x | TA-Lib 0.4.x | NumPy 2.x | `ta_lib` | 0.5.5 |
| 0.6.x | TA-Lib 0.6.x | NumPy 2.x | `ta-lib` (renamed in 0.6.1) | 0.6.8 |

The current library name is configured in [setup.py:14]() as `lib_talib_name = 'ta-lib'` for Unix-like systems and `lib_talib_name = 'ta-lib-static'` for Windows ([setup.py:39]()). This branching strategy addresses the upstream TA-Lib C library's transition from version 0.4.x to 0.6.x, which changed the library name from `-lta_lib` to `-lta-lib`.

**Key Version Milestones:**
- **v0.4.x series**: Original compatibility with NumPy 1.x and TA-Lib 0.4.x
- **v0.5.0**: NumPy 2.0 upgrade while maintaining TA-Lib 0.4.x compatibility
- **v0.6.0**: Support for TA-Lib 0.6.1+ with new library name
- **v0.6.5**: Introduction of binary wheels for Windows, macOS, and Linux
- **v0.6.8**: Python 3.14 support, Cython 3.1.5 upgrade (current)

Sources: [README.md:33-42](), [setup.py:14-39](), [CHANGELOG:1-9](), [talib/__init__.py:135]()

## Build and Distribution System

### Build Configuration

The project uses [setup.py:1-108]() with a custom `NumpyBuildExt` class that extends `build_ext` to add NumPy's include directory to extensions. The main extension is defined as:

```python
Extension(
    'talib._ta_lib',
    ['talib/_ta_lib.pyx' if has_cython else 'talib/_ta_lib.c'],
    include_dirs=include_dirs,
    library_dirs=library_dirs,
    libraries=[lib_talib_name],
    runtime_library_dirs=[] if sys.platform == 'win32' else library_dirs
)
```

**Platform-Specific Configuration:**
- **Unix-like systems** ([setup.py:16-35]()): Searches `/usr/include`, `/usr/local/include`, `/opt/homebrew/include`, etc.
- **Windows** ([setup.py:37-49]()): Searches `c:\ta-lib\c\include`, `c:\Program Files\TA-Lib\include`
- **Environment overrides**: `TA_INCLUDE_PATH` and `TA_LIBRARY_PATH` can override default search paths ([setup.py:51-55]())

### Binary Wheel Distribution

Starting with version 0.6.5, pre-built binary wheels are available for:

| Platform | Architectures | Python Versions |
|----------|---------------|-----------------|
| Linux | x86_64, arm64 (manylinux/musllinux) | 3.9 - 3.13 |
| macOS | x86_64 (Intel), arm64 (Apple Silicon) | 3.9 - 3.13 |
| Windows | AMD64, x86, ARM64 | 3.9 - 3.13 |

The CI/CD pipeline defined in [.github/workflows/tests.yml:1-50]() runs tests across Python 3.9-3.14, including pre-releases. The `wheels.yml` workflow (referenced in README) builds binary wheels for all supported platforms.

Sources: [setup.py:1-108](), [.github/workflows/tests.yml:10-22](), [README.md:143-173]()

## Initialization and Lifecycle

The library handles TA-Lib C library lifecycle automatically:

- **Initialization**: `_ta_initialize()` called on module import
- **Shutdown**: `_ta_shutdown()` registered with `atexit` for cleanup
- **Function registration**: All TA-Lib functions wrapped and exposed via `__TA_FUNCTION_NAMES__`

This ensures proper resource management and eliminates the need for manual initialization in user code.

Sources: [talib/__init__.py:144-145](), [talib/__init__.py:109-116]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/abstract.md](docs/abstract.md)
- [docs/index.md](docs/index.md)
- [docs/install.md](docs/install.md)
- [setup.py](setup.py)
- [talib/__init__.py](talib/__init__.py)

</details>



This page documents the installation procedures for the TA-Lib Python wrapper, including binary wheel installation, platform-specific dependency setup, environment variable configuration, and troubleshooting common installation issues. For information about building from source for development purposes, see [Building from Source](#5.1).

## Installation Overview

The TA-Lib Python wrapper can be installed through multiple methods, with binary wheels being the simplest approach for most users. The installation process requires the underlying TA-Lib C library (version 0.4.x or 0.6.x depending on the Python wrapper version being installed).

### Installation Flow

```mermaid
graph TD
    USER["User"]
    
    subgraph "Installation Methods"
        PIP["pip install TA-Lib"]
        CONDA["conda install -c conda-forge ta-lib"]
        SOURCE["python setup.py install"]
    end
    
    subgraph "Binary Wheels"
        WHEELS["Pre-built .whl files<br/>from PyPI"]
        BUNDLED["Bundled TA-Lib C library<br/>v0.6.4"]
    end
    
    subgraph "Source Installation"
        SETUP_PY["setup.py"]
        ENV_VARS["TA_INCLUDE_PATH<br/>TA_LIBRARY_PATH"]
        TALIB_C["TA-Lib C Library<br/>0.4.x or 0.6.x"]
        COMPILE["C Extension Build<br/>talib/_ta_lib.c"]
    end
    
    subgraph "Installed Package"
        TALIB_MODULE["talib/__init__.py"]
        EXTENSION["talib/_ta_lib.so/.pyd"]
    end
    
    USER --> PIP
    USER --> CONDA
    USER --> SOURCE
    
    PIP --> WHEELS
    WHEELS --> BUNDLED
    BUNDLED --> TALIB_MODULE
    
    SOURCE --> SETUP_PY
    SETUP_PY --> ENV_VARS
    ENV_VARS --> TALIB_C
    TALIB_C --> COMPILE
    COMPILE --> EXTENSION
    
    EXTENSION --> TALIB_MODULE
```

**Sources:** [README.md:44-174](), [setup.py:1-108]()

## Binary Wheel Installation (Recommended)

Starting with version 0.6.5, pre-built binary wheels are available that include the TA-Lib C library, eliminating the need for manual dependency installation.

### Supported Platforms and Versions

The binary wheels support the following configurations:

| Platform | Architectures | Python Versions |
|----------|--------------|-----------------|
| Linux | x86_64, arm64 | 3.9, 3.10, 3.11, 3.12, 3.13 |
| macOS | x86_64, arm64 | 3.9, 3.10, 3.11, 3.12, 3.13 |
| Windows | x86_64, x86, arm64 | 3.9, 3.10, 3.11, 3.12, 3.13 |

**Installation command:**

```bash
python -m pip install TA-Lib
```

The wheels bundle TA-Lib C library v0.6.4 and use `manylinux_2_28` (Linux), `musllinux_1_2` (Alpine Linux), or platform-native libraries (macOS/Windows).

**Sources:** [README.md:143-174](), [.github/workflows/tests.yml:14]()

## PyPI and Conda Installation

### PyPI Installation

```bash
python -m pip install TA-Lib
```

This command attempts to install a binary wheel if available for your platform. If no wheel exists, it falls back to source installation, requiring the TA-Lib C library to be pre-installed.

**Sources:** [README.md:46-50]()

### Conda Installation

The package is available through Conda Forge:

```bash
conda install -c conda-forge ta-lib
```

This installs both the Python wrapper and the underlying TA-Lib C library (`libta-lib` package).

**Sources:** [README.md:58-66]()

## Source Installation

### Prerequisites

Source installation requires:
- TA-Lib C library (0.4.x or 0.6.x)
- Python development headers
- C compiler
- NumPy
- Cython (optional, for compiling `.pyx` files)

### Installation Command

```bash
python setup.py install
```

Or using pip in editable mode:

```bash
pip install -e .
```

**Sources:** [README.md:52-56](), [setup.py:105-108]()

## TA-Lib C Library Dependencies

When installing from source or when binary wheels are unavailable, the TA-Lib C library must be installed separately.

### Platform-Specific Dependency Paths

```mermaid
graph TB
    subgraph "macOS - Darwin Platform"
        MAC_BREW["Homebrew Installation<br/>brew install ta-lib"]
        MAC_PATHS["include_dirs:<br/>/opt/homebrew/include<br/>/opt/homebrew/opt/ta-lib/include<br/>library_dirs:<br/>/opt/homebrew/lib<br/>/opt/homebrew/opt/ta-lib/lib"]
        MAC_ARCH["Architecture-specific<br/>arch -arm64 brew install ta-lib"]
    end
    
    subgraph "Windows - win32 Platform"
        WIN_MSI["MSI Installer<br/>ta-lib-0.6.4-windows-x86_64.msi"]
        WIN_ZIP["ZIP Distribution<br/>ta-lib-0.6.4-windows-*.zip"]
        WIN_PATHS["include_dirs:<br/>c:\\ta-lib\\c\\include<br/>c:\\Program Files\\TA-Lib\\include<br/>library_dirs:<br/>c:\\ta-lib\\c\\lib<br/>c:\\Program Files\\TA-Lib\\lib"]
        WIN_LIB["lib_talib_name = 'ta-lib-static'"]
    end
    
    subgraph "Linux - linux/bsd/sunos Platform"
        LINUX_SRC["Source Tarball<br/>ta-lib-0.6.4-src.tar.gz"]
        LINUX_BUILD["Build Process<br/>./configure --prefix=/usr<br/>make<br/>sudo make install"]
        LINUX_PATHS["include_dirs:<br/>/usr/include<br/>/usr/local/include<br/>library_dirs:<br/>/usr/lib<br/>/usr/local/lib64"]
    end
    
    subgraph "setup.py Configuration"
        PLATFORM_DETECT["Platform Detection<br/>sys.platform check"]
        ENV_OVERRIDE["Environment Variables<br/>TA_INCLUDE_PATH<br/>TA_LIBRARY_PATH"]
        EXTENSION_BUILD["Extension Configuration<br/>Extension('talib._ta_lib')"]
    end
    
    MAC_BREW --> MAC_PATHS
    MAC_PATHS --> PLATFORM_DETECT
    
    WIN_MSI --> WIN_PATHS
    WIN_ZIP --> WIN_PATHS
    WIN_PATHS --> WIN_LIB
    WIN_LIB --> PLATFORM_DETECT
    
    LINUX_SRC --> LINUX_BUILD
    LINUX_BUILD --> LINUX_PATHS
    LINUX_PATHS --> PLATFORM_DETECT
    
    PLATFORM_DETECT --> ENV_OVERRIDE
    ENV_OVERRIDE --> EXTENSION_BUILD
```

**Sources:** [setup.py:16-55](), [README.md:70-142]()

### macOS Installation

#### Standard Installation

```bash
brew install ta-lib
```

The Homebrew installation places files in `/opt/homebrew` on Apple Silicon or `/usr/local` on Intel Macs.

#### Apple Silicon (M1/M2/M3) Specific

For Apple Silicon processors, ensure the correct architecture:

```bash
arch -arm64 brew install ta-lib
```

Set environment variables before installing the Python wrapper:

```bash
export TA_INCLUDE_PATH="$(brew --prefix ta-lib)/include"
export TA_LIBRARY_PATH="$(brew --prefix ta-lib)/lib"
```

Clear pip cache if previous installations failed:

```bash
python -m pip install --no-cache-dir ta-lib
```

**Sources:** [README.md:80-108](), [setup.py:16-35]()

### Windows Installation

#### Method 1: MSI Installer (Recommended)

Download and run the installer:
- [ta-lib-0.6.4-windows-x86_64.msi](https://github.com/ta-lib/ta-lib/releases/download/v0.6.4/ta-lib-0.6.4-windows-x86_64.msi)

Run via command line:
```bash
msiexec /i ta-lib-0.6.4-windows-x86_64.msi
```

#### Method 2: ZIP Distribution

Download the appropriate ZIP file:
- 64-bit: [ta-lib-0.6.4-windows-x86_64.zip](https://github.com/ta-lib/ta-lib/releases/download/v0.6.4/ta-lib-0.6.4-windows-x86_64.zip)
- 32-bit: [ta-lib-0.6.4-windows-x86_32.zip](https://github.com/ta-lib/ta-lib/releases/download/v0.6.4/ta-lib-0.6.4-windows-x86_32.zip)

Extract to `C:\ta-lib` or another location, then set environment variables accordingly.

**Library Naming:** On Windows, `setup.py` uses `lib_talib_name = 'ta-lib-static'` instead of the Unix-style `ta-lib` library name.

**Sources:** [README.md:110-122](), [setup.py:37-49]()

### Linux Installation

#### Source Compilation

Download and compile the TA-Lib C library from source:

```bash
wget https://github.com/ta-lib/ta-lib/releases/download/v0.6.4/ta-lib-0.6.4-src.tar.gz
tar -xzf ta-lib-0.6.4-src.tar.gz
cd ta-lib-0.6.4/
./configure --prefix=/usr
make
sudo make install
```

**Note on parallel builds:** Running `make -jX` may fail initially. Simply re-run `make -jX` followed by `sudo make install`.

**Note on directory paths:** The installation will fail if the directory path contains spaces.

#### ARM64 Configuration

On ARM64 systems, if the build fails, explicitly specify the build type:

```bash
./configure --build=aarch64-unknown-linux-gnu
```

Or update the `config.guess` file:

```bash
cp /usr/share/automake-1.16/config.guess /path/to/ta-lib/config.guess
./configure
```

**Sources:** [README.md:123-362](), [setup.py:16-36]()

## Environment Variables

The build system uses two environment variables to locate the TA-Lib C library when standard paths are insufficient.

### TA_INCLUDE_PATH

Specifies the directory containing TA-Lib header files (`ta_defs.h`, `ta_func.h`, etc.).

```bash
export TA_INCLUDE_PATH=/custom/path/to/include
```

Multiple paths can be specified using the OS path separator (`:` on Unix, `;` on Windows).

### TA_LIBRARY_PATH

Specifies the directory containing the TA-Lib shared library (`libta-lib.so`, `libta-lib.dylib`, `ta-lib-static.lib`).

```bash
export TA_LIBRARY_PATH=/custom/path/to/lib
```

### Environment Variable Processing

```mermaid
graph LR
    subgraph "Default Search Paths"
        DEFAULT_INC["Default include_dirs<br/>platform-specific"]
        DEFAULT_LIB["Default library_dirs<br/>platform-specific"]
    end
    
    subgraph "Environment Variables"
        TA_INC["TA_INCLUDE_PATH<br/>os.environ"]
        TA_LIB["TA_LIBRARY_PATH<br/>os.environ"]
    end
    
    subgraph "setup.py Processing"
        CHECK_ENV["Environment check<br/>'TA_INCLUDE_PATH' in os.environ"]
        OVERRIDE["Override defaults<br/>include_dirs = TA_INCLUDE_PATH.split()"]
        PATHSEP["Path separator<br/>os.pathsep"]
    end
    
    subgraph "Extension Configuration"
        EXT_INC["Extension.include_dirs"]
        EXT_LIB["Extension.library_dirs"]
        NUMPY_INC["NumpyBuildExt<br/>adds numpy.get_include()"]
    end
    
    DEFAULT_INC --> CHECK_ENV
    TA_INC --> CHECK_ENV
    CHECK_ENV --> OVERRIDE
    OVERRIDE --> PATHSEP
    PATHSEP --> EXT_INC
    
    DEFAULT_LIB --> EXT_LIB
    TA_LIB --> EXT_LIB
    
    EXT_INC --> NUMPY_INC
```

**Implementation:** [setup.py:51-55]()

**Sources:** [README.md:189-199](), [setup.py:51-55](), [.github/workflows/tests.yml:35-36]()

## Version Compatibility

The package maintains three feature branches with different compatibility requirements:

| Python Package Version | TA-Lib C Version | NumPy Version |
|----------------------|------------------|---------------|
| 0.4.x | 0.4.x | 1.x |
| 0.5.x | 0.4.x | 2.x |
| 0.6.x | 0.6.x | 2.x |

The library name changed from `-lta_lib` to `-lta-lib` in TA-Lib 0.6.1, which is reflected in the branch differences.

**Sources:** [README.md:33-42](), [setup.py:14]()

## Troubleshooting

### Common Installation Errors

#### Error: "Cannot find ta-lib library"

**Symptom:**
```
setup.py:79: UserWarning: Cannot find ta-lib library, installation may fail.
```

**Cause:** The `setup.py` script cannot locate the TA-Lib shared library in the default search paths.

**Solution:** Install the TA-Lib C library or set `TA_LIBRARY_PATH`:
```bash
export TA_LIBRARY_PATH=/path/to/ta-lib/lib
```

**Code reference:** [setup.py:60-68]() performs library detection by checking `library_dirs` for files containing `lib_talib_name`.

#### Error: "fatal error: ta-lib/ta_defs.h: No such file or directory"

**Symptom:**
```
talib/_ta_lib.c:601:10: fatal error: ta-lib/ta_defs.h: No such file or directory
```

**Cause:** The C compiler cannot find TA-Lib header files.

**Solution:** Install TA-Lib headers or set `TA_INCLUDE_PATH`:
```bash
export TA_INCLUDE_PATH=/path/to/ta-lib/include
```

**Sources:** [README.md:203-210]()

#### Error: "unresolved external symbol TA_SetUnstablePeriod"

**Symptom (Windows):**
```
common.obj : error LNK2001: unresolved external symbol TA_SetUnstablePeriod
```

**Cause:** Linker cannot find the TA-Lib library, or there's an architecture mismatch (32-bit library with 64-bit Python).

**Solution:** 
1. Verify TA-Lib installation matches Python architecture
2. Set `TA_LIBRARY_PATH` to the correct library location

**Sources:** [README.md:213-226]()

#### Error: "fatal error: pyconfig.h: No such file or directory"

**Symptom:**
```
talib/common.c:8:22: fatal error: pyconfig.h: No such file or directory
```

**Cause:** Python development headers are not installed.

**Solution (Debian/Ubuntu):**
```bash
sudo apt-get install python3-dev
```

**Sources:** [README.md:229-244]()

#### Error: Build hangs or fails with libtool error

**Symptom:**
```
../libtool: line 1717: cd: .libs/libta_lib.lax/libta_abstract.a: No such file or directory
```

**Cause:** Directory path contains spaces.

**Solution:** Extract and build TA-Lib in a path without spaces.

**Sources:** [README.md:247-260]()

#### Error: "bits/libc-header-start.h: No such file or directory"

**Symptom:**
```
/usr/include/limits.h:26:10: fatal error: bits/libc-header-start.h: No such file or directory
```

**Cause:** Missing 32-bit system headers when compiling for 32-bit architecture.

**Solution:** Install multilib support or use a 64-bit build.

**Sources:** [README.md:264-274]()

#### macOS Code Signature Error

**Symptom:**
```
code signature in <...> 'talib/_ta_lib.cpython-39-darwin.so' not valid for use in process
```

**Solution:** Use `xcrun codesign` to sign the library:
```bash
xcrun codesign --force --sign - /path/to/_ta_lib.cpython-39-darwin.so
```

**Sources:** [README.md:278-287]()

#### Low Memory / VM Issues

**Symptom:** Build appears to hang or fails with memory errors.

**Solution:** 
1. Increase VM memory to 1-2 GB
2. Add swap space:
```bash
sudo fallocate -l 1G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile
```

**Sources:** [README.md:314-323]()

#### Permission Denied Errors

**Symptom:**
```
fatal error: /usr/include/ta-lib/ta_defs.h: Permission denied
```

**Solution:** Install TA-Lib to a user-accessible location or adjust file permissions.

**Sources:** [README.md:327-337]()

#### PyInstaller Hidden Import

**Symptom:**
```
ModuleNotFoundError: No module named 'talib.stream'
```

**Solution:** Use the `--hidden-import` flag:
```bash
pyinstaller --hidden-import talib.stream your_script.py
```

**Sources:** [README.md:365-379]()

### NumPy Version Compatibility

For NumPy version compatibility:
- Use `ta-lib<0.5` for `numpy<2`
- Use `ta-lib>=0.5` for `numpy>=2`

**Sources:** [README.md:383-386]()

## Testing Installation

After installation, verify the package works correctly:

```python
import talib
import numpy as np

# Test basic function
close = np.random.random(100)
output = talib.SMA(close, timeperiod=30)
print(f"TA-Lib version: {talib.__version__}")
print(f"TA-Lib C version: {talib.__ta_version__}")
```

**Sources:** [talib/__init__.py:109-146]()

---

# Page: Project History

# Project History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [CHANGELOG](CHANGELOG)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document traces the evolution of ta-lib-python from its initial release through major architectural changes, including the development of three API paradigms, expansion of data library support, migration to NumPy 2.0, and the introduction of binary wheels. For installation instructions, see [Installation](#1.1). For details on the current architecture, see [Architecture](#2).

## Overview

The ta-lib-python project began as a reimplementation of Python bindings for the TA-Lib C library, replacing the original SWIG-based bindings with a Cython implementation. The project has evolved through multiple version branches to address breaking changes in dependencies and to expand data structure compatibility.

```mermaid
graph LR
    V040["v0.4.0<br/>Initial Release<br/>2013"]
    V043["v0.4.3<br/>Abstract API<br/>2014"]
    V048["v0.4.8<br/>Pandas Support<br/>2015"]
    V0410["v0.4.10<br/>Streaming API<br/>2015"]
    V0422["v0.4.22<br/>Polars Support<br/>2021"]
    V0426["v0.4.26<br/>Repo Move<br/>2022"]
    V050["v0.5.0<br/>NumPy 2.0<br/>2024"]
    V060["v0.6.0<br/>TA-Lib 0.6.x<br/>2024"]
    V065["v0.6.5<br/>Binary Wheels<br/>2024"]
    V068["v0.6.8<br/>Python 3.14<br/>Cython 3.1.5<br/>2024"]
    V069["v0.6.9<br/>Current<br/>Bug Fixes<br/>2024"]
    
    V040 --> V043
    V043 --> V048
    V048 --> V0410
    V0410 --> V0422
    V0422 --> V0426
    V0426 --> V050
    V0426 --> V060
    V050 --> V065
    V060 --> V065
    V065 --> V068
    V068 --> V069
```

**Timeline of Major Milestones**

Sources: [README.md:33-42](), [CHANGELOG:1-403]()

## Initial Development: The Cython Rewrite (v0.4.0)

The project was created as an alternative to the official SWIG-based Python bindings for TA-Lib. The motivation was to provide cleaner, more efficient bindings using Cython and NumPy.

### Key Design Decisions

| Aspect | Original (SWIG) | New (Cython) |
|--------|-----------------|--------------|
| Binding Technology | SWIG | Cython |
| Array Library | Generic Python | NumPy-native |
| Performance | Baseline | 2-4x faster |
| Installation | Complex | Simplified |
| Code Generation | SWIG interface files | Cython `.pyx` files |

The initial version established the foundation with direct function calls to the TA-Lib C library through Cython extensions in `_ta_lib.pyx`.

```mermaid
graph TB
    subgraph "v0.4.0 Architecture"
        FUNC["talib.func<br/>Direct function calls<br/>NumPy arrays only"]
        PYX["_ta_lib.pyx<br/>Cython bindings"]
        TALIB_C["TA-Lib C Library<br/>v0.4.0"]
    end
    
    FUNC --> PYX
    PYX --> TALIB_C
```

**Initial Function API Pattern**

Sources: [README.md:11-27](), [CHANGELOG:392-396]()

## Abstract API Introduction (v0.4.3)

Version 0.4.3 introduced the Abstract API, providing an object-oriented interface to TA-Lib functions. This was a significant architectural expansion that enabled more flexible indicator usage patterns.

### Abstract API Features

The new interface introduced the `Function` class in `_abstract.pxi` with several capabilities:

- **Dynamic function instantiation**: `abstract.Function('sma')` creates function objects by name
- **Introspection**: Access to `.info`, `.input_names`, `.parameters`, `.output_names`
- **Metadata access**: `.lookback`, `.function_flags`, `.output_flags`
- **Input flexibility**: Accept dict of arrays or DataFrame inputs

```mermaid
graph TB
    subgraph "v0.4.3: Abstract API Addition"
        USER["User Code"]
        FUNC_API["talib.func<br/>SMA, MACD, etc."]
        ABSTRACT["talib.abstract<br/>Function class"]
        ABSTRACT_PXI["_abstract.pxi<br/>Function implementation<br/>Metadata handling"]
        FUNC_PXI["_func.pxi<br/>Generated wrappers"]
        TA_LIB_PYX["_ta_lib.pyx<br/>Core bindings"]
        TALIB_C["TA-Lib C Library"]
    end
    
    USER --> FUNC_API
    USER --> ABSTRACT
    FUNC_API --> FUNC_PXI
    ABSTRACT --> ABSTRACT_PXI
    FUNC_PXI --> TA_LIB_PYX
    ABSTRACT_PXI --> TA_LIB_PYX
    TA_LIB_PYX --> TALIB_C
```

**Architecture with Abstract API**

The Abstract API enabled new usage patterns for programmatic indicator exploration and configuration.

Sources: [CHANGELOG:343-379](), [README.md:468-525]()

## Pandas Integration (v0.4.8, v0.4.17-18)

Pandas support was added in two phases:

### Phase 1: Abstract API (v0.4.8, 2015)

Initial support allowed `pandas.Series` and `pandas.DataFrame` inputs in the Abstract API.

### Phase 2: Complete Coverage (v0.4.17-18, 2018)

- **v0.4.17**: Added `pandas.Series` support to Function API
- **v0.4.18**: Added `pandas.Series` support to Streaming API

This required implementing the `_wrapper` decorator pattern to handle type detection and conversion:

```mermaid
graph TB
    subgraph "Pandas Support Implementation"
        INPUT["Input: pd.Series"]
        WRAPPER["_wrapper decorator<br/>Type detection"]
        EXTRACT["Extract index<br/>Convert to np.ndarray<br/>.to_numpy().astype(float64)"]
        CALC["TA-Lib calculation<br/>Returns np.ndarray"]
        REBUILD["Rebuild pd.Series<br/>with original index"]
        OUTPUT["Output: pd.Series"]
    end
    
    INPUT --> WRAPPER
    WRAPPER --> EXTRACT
    EXTRACT --> CALC
    CALC --> REBUILD
    REBUILD --> OUTPUT
```

**Pandas Series Conversion Flow**

The implementation preserved pandas indices through the calculation pipeline, ensuring that output Series aligned with input Series.

Sources: [CHANGELOG:246-249](), [CHANGELOG:238-243](), [CHANGELOG:302-315](), [README.md:407-409]()

## Streaming API (v0.4.10)

Version 0.4.10 introduced an experimental Streaming API optimized for real-time data processing. The key innovation was returning only the latest indicator value rather than full arrays.

### Implementation Details

The Streaming API required separate generated code in `_stream.pxi`:

```mermaid
graph LR
    subgraph "Dual API Architecture (v0.4.10)"
        FUNC["talib.func.SMA<br/>Returns: np.ndarray"]
        STREAM["talib.stream.SMA<br/>Returns: float"]
        FUNC_PXI["_func.pxi<br/>Full array processing"]
        STREAM_PXI["_stream.pxi<br/>Single value extraction"]
        GEN_FUNC["tools/generate_func.py"]
        GEN_STREAM["tools/generate_stream.py"]
    end
    
    GEN_FUNC --> FUNC_PXI
    GEN_STREAM --> STREAM_PXI
    FUNC --> FUNC_PXI
    STREAM --> STREAM_PXI
```

**Streaming API Code Generation**

The code generation workflow was expanded to produce both batch (`_func.pxi`) and streaming (`_stream.pxi`) interfaces.

Sources: [CHANGELOG:276-288](), [README.md:527-548]()

## Polars Support (v0.4.22)

In 2021, version 0.4.22 added support for the Polars data library, extending the `_wrapper` pattern to handle a third data structure type:

```mermaid
graph TD
    subgraph "Type Detection in _wrapper"
        INPUT["Input"]
        CHECK_PD{"isinstance<br/>pd.Series?"}
        CHECK_PL{"isinstance<br/>pl.Series?"}
        CHECK_NP{"isinstance<br/>np.ndarray?"}
        EXTRACT_PD["pd.Series.to_numpy()"]
        EXTRACT_PL["pl.Series.to_numpy()"]
        PASS_NP["Pass through"]
        CALC["TA-Lib C calculation"]
        REBUILD_PD["Rebuild pd.Series"]
        REBUILD_PL["Rebuild pl.Series"]
        RETURN_NP["Return np.ndarray"]
    end
    
    INPUT --> CHECK_PD
    CHECK_PD -->|Yes| EXTRACT_PD
    CHECK_PD -->|No| CHECK_PL
    CHECK_PL -->|Yes| EXTRACT_PL
    CHECK_PL -->|No| CHECK_NP
    CHECK_NP -->|Yes| PASS_NP
    
    EXTRACT_PD --> CALC
    EXTRACT_PL --> CALC
    PASS_NP --> CALC
    
    CALC -->|pd input| REBUILD_PD
    CALC -->|pl input| REBUILD_PL
    CALC -->|np input| RETURN_NP
```

**Multi-Library Type Handling**

All three APIs (Function, Abstract, Streaming) gained Polars support through the unified `_wrapper` decorator.

Sources: [CHANGELOG:199-209](), [README.md:29-31]()

## Repository Migration (v0.4.26)

Version 0.4.26 marked the project's move to the official TA-Lib organization on GitHub, relocating from the original repository to `https://github.com/ta-lib/ta-lib-python`.

Sources: [CHANGELOG:168-176]()

## NumPy 2.0 Migration (v0.5.0)

The release of NumPy 2.0 in 2024 introduced breaking API changes, necessitating a new version branch:

### Version Branch Strategy

| Branch | TA-Lib C | NumPy | Status |
|--------|----------|-------|--------|
| 0.4.x | 0.4.x | 1.x | Maintenance |
| 0.5.x | 0.4.x | 2.x | Maintained |
| 0.6.x | 0.6.x | 2.x | Current |

The 0.5.x branch maintained compatibility with TA-Lib C 0.4.x while supporting NumPy 2.0, allowing users to upgrade NumPy without upgrading the C library.

```mermaid
graph TB
    subgraph "Version Branch Tree"
        V04X["v0.4.x branch<br/>numpy<2<br/>ta-lib 0.4.x"]
        V05X["v0.5.x branch<br/>numpy>=2<br/>ta-lib 0.4.x"]
        V06X["v0.6.x branch<br/>numpy>=2<br/>ta-lib 0.6.x"]
        
        V04X -.->|numpy 1→2| V05X
        V04X -.->|full upgrade| V06X
        V05X -.->|ta-lib 0.4→0.6| V06X
    end
```

**Version Branch Migration Paths**

Sources: [README.md:33-42](), [CHANGELOG:91-95](), [CHANGELOG:77-86]()

## TA-Lib C 0.6.x Support (v0.6.0)

The upstream TA-Lib C library released version 0.6.1 with breaking changes, primarily the library name change from `-lta_lib` to `-lta-lib`. This required modifications in `setup.py` to detect and link against the new library name.

### New Indicators in 0.6.x

Version 0.6.2 added three new indicators:
- `ACCBANDS`: Acceleration Bands
- `AVGDEV`: Average Deviation  
- `IMI`: Intraday Momentum Index

These additions required regeneration of `_func.pxi` and `_stream.pxi` using the updated `tools/generate_func.py` and `tools/generate_stream.py` scripts.

Sources: [README.md:35-42](), [CHANGELOG:59-62](), [CHANGELOG:49-52]()

## Binary Wheels Era (v0.6.5)

Version 0.6.5 marked a significant improvement in distribution by introducing pre-built binary wheels through GitHub Actions.

### Build Matrix

```mermaid
graph TB
    subgraph "GitHub Actions Build Pipeline"
        WHEELS_YML[".github/workflows/wheels.yml<br/>Build orchestration"]
        
        subgraph "Platform Builds"
            LINUX["Linux builds<br/>manylinux/musllinux<br/>x86_64, arm64"]
            MACOS["macOS builds<br/>Intel x86_64<br/>Apple Silicon arm64"]
            WINDOWS["Windows builds<br/>AMD64, x86, ARM64"]
        end
        
        subgraph "Python Versions"
            PY39_14["Python 3.9-3.14<br/>Matrix builds"]
        end
        
        PYPI["PyPI Distribution<br/>Binary wheels<br/>No compilation required"]
    end
    
    WHEELS_YML --> LINUX
    WHEELS_YML --> MACOS
    WHEELS_YML --> WINDOWS
    
    LINUX --> PY39_14
    MACOS --> PY39_14
    WINDOWS --> PY39_14
    
    PY39_14 --> PYPI
```

**Binary Wheel Build Pipeline**

The introduction of binary wheels eliminated the need for users to:
- Install the TA-Lib C library separately
- Have a C compiler installed
- Configure `TA_LIBRARY_PATH` and `TA_INCLUDE_PATH` environment variables

### Platform Coverage

| Platform | Architectures | Build Type |
|----------|--------------|------------|
| Linux | x86_64, arm64 | manylinux, musllinux |
| macOS | x86_64 (Intel), arm64 (M1/M2) | Universal |
| Windows | AMD64, x86, ARM64 | Visual Studio |

### Python Version Support

Binary wheels are built for Python 3.9 through 3.14, with Python 3.14 support added in v0.6.8. Each platform × architecture × Python version combination produces a separate wheel, distributed via PyPI.

Sources: [README.md:143-173](), [CHANGELOG:8-36](), [.github/workflows/tests.yml:14]()

## Python 3.14 and Cython 3.1.5 (v0.6.8)

Version 0.6.8 added support for Python 3.14 and upgraded to Cython 3.1.5. This release also removed an accidental dependency on Cython in the runtime requirements, ensuring that end users do not need Cython installed to use the library—only NumPy and optionally pandas/polars.

Sources: [CHANGELOG:8-16](), [.github/workflows/tests.yml:14]()

## Latest Maintenance Release (v0.6.9)

Version 0.6.9 addresses issues with the new indicators added in v0.6.2:
- Fixed `ACCBANDS`, `AVGDEV`, and `IMI` missing from `get_function_groups()` output
- Added documentation pages for these three indicators

These fixes ensure that the three new indicators are properly discoverable through the introspection API and documented alongside existing indicators.

Sources: [CHANGELOG:1-6]()

## Current State (v0.6.9)

As of the latest release, the project provides:

### Three Version Branches

```mermaid
graph LR
    subgraph "Active Version Support"
        LEGACY["v0.4.x<br/>Legacy systems<br/>numpy 1.x<br/>ta-lib 0.4.x"]
        NUMPY2["v0.5.x<br/>NumPy 2 only<br/>ta-lib 0.4.x"]
        CURRENT["v0.6.x<br/>Latest<br/>numpy 2.x<br/>ta-lib 0.6.x"]
    end
    
    LEGACY -.->|maintenance| LEGACY
    NUMPY2 -.->|maintained| NUMPY2
    CURRENT -.->|active dev| CURRENT
```

**Current Version Support Matrix**

### Supported Python Versions

The project currently supports Python 3.9, 3.10, 3.11, 3.12, 3.13, and 3.14, as verified in the continuous integration pipeline defined in [.github/workflows/tests.yml:14]().

### Three API Paradigms

```mermaid
graph TB
    subgraph "API Access Patterns"
        FUNC_API["Function API<br/>talib.func.SMA<br/>talib.MACD<br/>Direct calls"]
        ABSTRACT_API["Abstract API<br/>talib.abstract.Function<br/>OOP interface"]
        STREAM_API["Streaming API<br/>talib.stream.SMA<br/>Real-time values"]
    end
    
    subgraph "Implementation Files"
        FUNC_PXI["_func.pxi<br/>~150 functions<br/>Auto-generated"]
        ABSTRACT_PXI["_abstract.pxi<br/>Function class<br/>Hand-written"]
        STREAM_PXI["_stream.pxi<br/>~150 functions<br/>Auto-generated"]
    end
    
    FUNC_API --> FUNC_PXI
    ABSTRACT_API --> ABSTRACT_PXI
    STREAM_API --> STREAM_PXI
```

**Current API Architecture**

Sources: [talib/_func.pxi](), [talib/_abstract.pxi](), [talib/_stream.pxi]()

### Data Structure Support

The project now supports three major Python data ecosystem libraries through the `_wrapper` function defined in [talib/__init__.py]():

```mermaid
graph TB
    subgraph "Data Library Compatibility"
        NUMPY["NumPy<br/>np.ndarray<br/>Core requirement"]
        PANDAS["Pandas<br/>pd.Series/DataFrame<br/>Optional"]
        POLARS["Polars<br/>pl.Series/DataFrame<br/>Optional"]
    end
    
    subgraph "Implementation"
        WRAPPER["_wrapper decorator<br/>Type detection<br/>Conversion pipeline"]
    end
    
    NUMPY --> WRAPPER
    PANDAS --> WRAPPER
    POLARS --> WRAPPER
```

**Data Library Integration**

Sources: [README.md:1-31](), [talib/__init__.py]()

## Key Architectural Patterns

Throughout the project's evolution, several architectural patterns have remained constant:

### Code Generation

The use of `tools/generate_func.py` and `tools/generate_stream.py` to auto-generate Cython wrappers from TA-Lib C headers has been consistent since early versions, ensuring synchronization between the C library and Python wrapper.

### Type Compatibility Layer

The `_wrapper` decorator pattern, introduced with pandas support, has proven extensible enough to accommodate polars without architectural changes.

### Module Organization

The split between `_func.pxi` (batch), `_abstract.pxi` (OOP), and `_stream.pxi` (real-time) has created clear separation of concerns while sharing common infrastructure in `_common.pxi`.

Sources: [README.md:397-548](), [CHANGELOG:1-396]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [setup.py](setup.py)
- [talib/__init__.py](talib/__init__.py)
- [talib/_ta_lib.c](talib/_ta_lib.c)

</details>



This document provides a comprehensive overview of the ta-lib-python system architecture, explaining how the Python wrapper interfaces with the underlying TA-Lib C library through Cython. It covers the core components, build system, code generation process, and the three main API interfaces that provide technical analysis functionality.

For information about using the APIs, see [APIs](#3). For details about building from source, see [Building from Source](#5.1).

## System Overview

The ta-lib-python project implements a sophisticated multi-layered architecture that bridges Python applications with the high-performance TA-Lib C library. The system is built around a core Cython extension module that provides efficient C-level bindings, with multiple Python API layers that offer different interfaces for various use cases.

```mermaid
graph TB
    subgraph "User Applications"
        UserCode["Python Applications<br/>Financial Analysis"]
    end
    
    subgraph "Python API Layer"
        FuncAPI["Function API<br/>talib.SMA(), talib.MACD()"]
        AbstractAPI["Abstract API<br/>abstract.Function()"]
        StreamAPI["Streaming API<br/>stream.SMA()"]
    end
    
    subgraph "Data Format Support"
        DataWrapper["Pandas/Polars Wrapper<br/>talib.__init__.py"]
        NumPySupport["NumPy Array Support<br/>Primary data format"]
    end
    
    subgraph "Core Extension Module"
        TalibInit["talib.__init__.py<br/>Module initialization"]
        CythonExt["_ta_lib Extension<br/>talib/_ta_lib.pyx"]
    end
    
    subgraph "Generated Components"
        FuncPXI["_func.pxi<br/>Generated functions"]
        StreamPXI["_stream.pxi<br/>Generated streaming"]
        AbstractPXI["_abstract.pxi<br/>Abstract implementation"]
        CommonPXI["_common.pxi<br/>Shared utilities"]
    end
    
    subgraph "External Dependencies"
        TALibC["TA-Lib C Library<br/>v0.4.x/v0.6.x"]
        NumPy["NumPy<br/>Array operations"]
    end
    
    UserCode --> FuncAPI
    UserCode --> AbstractAPI
    UserCode --> StreamAPI
    
    FuncAPI --> DataWrapper
    AbstractAPI --> DataWrapper
    StreamAPI --> DataWrapper
    
    DataWrapper --> TalibInit
    NumPySupport --> CythonExt
    
    TalibInit --> CythonExt
    
    CythonExt --> FuncPXI
    CythonExt --> StreamPXI
    CythonExt --> AbstractPXI
    CythonExt --> CommonPXI
    
    CythonExt --> TALibC
    CythonExt --> NumPy
```

**Sources:** [talib/__init__.py:1-345](), [talib/_ta_lib.pyx](), [README.md:5-26]()

## Core Extension Architecture

The heart of the system is the `_ta_lib` Cython extension module, which provides the primary interface between Python and the TA-Lib C library. This module is composed of several specialized components that handle different aspects of the functionality.

```mermaid
graph LR
    subgraph "Cython Extension Module"
        MainPYX["_ta_lib.pyx<br/>Main extension file"]
        
        subgraph "Included Components"
            CommonPXI["_common.pxi<br/>Shared utilities"]
            FuncPXI["_func.pxi<br/>150+ function bindings"]
            AbstractPXI["_abstract.pxi<br/>Function class wrapper"]
            StreamPXI["_stream.pxi<br/>Streaming variants"]
        end
    end
    
    subgraph "C Library Interface"
        TALibHeaders["TA-Lib Headers<br/>ta_defs.h, ta_func.h"]
        TALibBinary["TA-Lib Binary<br/>libta-lib.so/.dll"]
    end
    
    subgraph "Python Interface"
        CompiledExt["_ta_lib.so/.pyd<br/>Compiled extension"]
    end
    
    MainPYX --> CommonPXI
    MainPYX --> FuncPXI
    MainPYX --> AbstractPXI
    MainPYX --> StreamPXI
    
    FuncPXI --> TALibHeaders
    StreamPXI --> TALibHeaders
    AbstractPXI --> TALibHeaders
    
    MainPYX --> CompiledExt
    CompiledExt --> TALibBinary
```

**Sources:** [talib/_ta_lib.c:1-20](), [talib/_ta_lib.pyx](), [setup.py:95-103]()

### Component Responsibilities

| Component | Purpose | Generated/Manual |
|-----------|---------|------------------|
| `_ta_lib.pyx` | Main Cython extension, module initialization | Manual |
| `_common.pxi` | Shared utilities, error handling, type definitions | Manual |
| `_func.pxi` | Direct function bindings for all 150+ TA-Lib functions | Generated |
| `_stream.pxi` | Streaming variants for real-time processing | Generated |
| `_abstract.pxi` | Object-oriented Function class implementation | Manual |

**Sources:** [talib/_ta_lib.c:1364-1372]()

## Build System and Code Generation

The build process involves a sophisticated code generation system that automatically creates Cython bindings from the TA-Lib C library headers. This ensures that the Python wrapper stays in sync with the underlying C library functionality.

```mermaid
graph TD
    subgraph "Source Inputs"
        TALibHeaders["TA-Lib C Headers<br/>ta_func.h"]
        ManualSources["Manual Cython Sources<br/>_ta_lib.pyx, _abstract.pxi"]
    end
    
    subgraph "Code Generation"
        GenFunc["generate_func.py<br/>Parses headers, generates functions"]
        GenStream["generate_stream.py<br/>Creates streaming variants"]
    end
    
    subgraph "Generated Code"
        FuncPXI["_func.pxi<br/>Function bindings"]
        StreamPXI["_stream.pxi<br/>Streaming functions"]
    end
    
    subgraph "Build Process"
        CythonCompiler["Cython Compiler<br/>*.pyx → *.c"]
        CCompiler["C Compiler<br/>Links with TA-Lib"]
        SetupPy["setup.py<br/>Build orchestration"]
    end
    
    subgraph "Output"
        Extension["_ta_lib.so/.pyd<br/>Python extension module"]
    end
    
    TALibHeaders --> GenFunc
    TALibHeaders --> GenStream
    
    GenFunc --> FuncPXI
    GenStream --> StreamPXI
    
    ManualSources --> CythonCompiler
    FuncPXI --> CythonCompiler
    StreamPXI --> CythonCompiler
    
    CythonCompiler --> CCompiler
    SetupPy --> CythonCompiler
    CCompiler --> Extension
```

**Sources:** [setup.py:70-108](), [Makefile](), [tools/generate_func.py](), [tools/generate_stream.py]()

### Build Configuration

The build system supports multiple platforms and TA-Lib versions through environment-based configuration:

| Platform | Library Name | Default Paths |
|----------|-------------|---------------|
| Unix/Linux | `ta-lib` | `/usr/local/lib`, `/opt/homebrew/lib` |
| Windows | `ta-lib-static` | `C:\ta-lib\c\lib`, `C:\Program Files\TA-Lib\lib` |
| macOS | `ta-lib` | `/opt/homebrew/opt/ta-lib/lib` |

**Sources:** [setup.py:14-49]()

## API Layer Architecture

The system provides three distinct API interfaces, each optimized for different use cases while sharing the same underlying Cython extension.

```mermaid
graph TB
    subgraph "API Interfaces"
        FuncAPI["Function API<br/>Direct function calls"]
        AbstractAPI["Abstract API<br/>Function class wrapper"]
        StreamAPI["Streaming API<br/>Real-time processing"]
    end
    
    subgraph "Data Processing Layer"
        DataWrapper["Data Format Wrapper<br/>_wrapper() decorator"]
        
        subgraph "Supported Formats"
            NumPyArrays["NumPy Arrays<br/>Primary format"]
            PandasSeries["Pandas Series<br/>Financial data"]
            PolarsSeries["Polars Series<br/>Performance-focused"]
        end
    end
    
    subgraph "Core Processing"
        CythonBridge["Cython Extension<br/>_ta_lib module"]
        TALibCore["TA-Lib C Functions<br/>150+ indicators"]
    end
    
    FuncAPI --> DataWrapper
    AbstractAPI --> DataWrapper
    StreamAPI --> DataWrapper
    
    DataWrapper --> NumPyArrays
    DataWrapper --> PandasSeries
    DataWrapper --> PolarsSeries
    
    NumPyArrays --> CythonBridge
    PandasSeries --> CythonBridge
    PolarsSeries --> CythonBridge
    
    CythonBridge --> TALibCore
```

**Sources:** [talib/__init__.py:40-104](), [talib/__init__.py:122-133]()

### API Usage Patterns

The three APIs serve different use cases:

- **Function API**: Direct access via `talib.SMA(close, timeperiod=10)`
- **Abstract API**: Object-oriented access via `abstract.SMA(inputs, timeperiod=10)`
- **Streaming API**: Real-time processing via `stream.SMA(close)`

**Sources:** [README.md:390-541]()

## Data Flow and Processing

The system implements a sophisticated data flow that handles type conversion, validation, and result formatting transparently to the user.

```mermaid
graph LR
    subgraph "Input Data"
        UserData["User Input<br/>Pandas/Polars/NumPy"]
    end
    
    subgraph "Input Processing"
        TypeDetection["Type Detection<br/>isinstance() checks"]
        DataConversion["Data Conversion<br/>to_numpy().astype(float)"]
        IndexPreservation["Index Preservation<br/>Pandas index tracking"]
    end
    
    subgraph "Core Processing"
        ArrayValidation["Array Validation<br/>Length and type checks"]
        CythonCall["Cython Function Call<br/>C-level processing"]
        ErrorHandling["Error Handling<br/>TA_RetCode validation"]
    end
    
    subgraph "Output Processing"
        ResultFormatting["Result Formatting<br/>Match input type"]
        SeriesCreation["Series Creation<br/>Pandas/Polars wrapper"]
        NaNHandling["NaN Handling<br/>Lookback periods"]
    end
    
    UserData --> TypeDetection
    TypeDetection --> DataConversion
    DataConversion --> IndexPreservation
    
    IndexPreservation --> ArrayValidation
    ArrayValidation --> CythonCall
    CythonCall --> ErrorHandling
    
    ErrorHandling --> ResultFormatting
    ResultFormatting --> SeriesCreation
    SeriesCreation --> NaNHandling
```

**Sources:** [talib/__init__.py:40-102](), [talib/_common.pxi]()

## File Organization and Dependencies

The codebase follows a structured organization that separates concerns between build configuration, source code, generated code, and testing infrastructure.

```mermaid
graph TB
    subgraph "Repository Root"
        SetupPy["setup.py<br/>Build configuration"]
        Makefile["Makefile<br/>Development targets"]
        PyProject["pyproject.toml<br/>Package metadata"]
    end
    
    subgraph "Source Code"
        TalibPackage["talib/<br/>Main package"]
        TalibInit["talib/__init__.py<br/>Module initialization"]
        TalibPyx["talib/_ta_lib.pyx<br/>Main Cython file"]
        
        subgraph "Cython Includes"
            CommonPxi["talib/_common.pxi<br/>Utilities"]
            AbstractPxi["talib/_abstract.pxi<br/>Abstract API"]
            FuncPxi["talib/_func.pxi<br/>Generated functions"]
            StreamPxi["talib/_stream.pxi<br/>Generated streaming"]
        end
    end
    
    subgraph "Build Tools"
        ToolsDir["tools/<br/>Build utilities"]
        GenFunc["tools/generate_func.py<br/>Function generator"]
        GenStream["tools/generate_stream.py<br/>Stream generator"]
        BuildScripts["tools/build_*.sh<br/>Platform builds"]
    end
    
    subgraph "CI/CD"
        GithubWorkflows[".github/workflows/<br/>CI/CD pipelines"]
        TestsYml[".github/workflows/tests.yml<br/>Test automation"]
    end
    
    SetupPy --> TalibPyx
    Makefile --> GenFunc
    Makefile --> GenStream
    
    TalibInit --> TalibPyx
    TalibPyx --> CommonPxi
    TalibPyx --> AbstractPxi
    TalibPyx --> FuncPxi
    TalibPyx --> StreamPxi
    
    GenFunc --> FuncPxi
    GenStream --> StreamPxi
    
    TestsYml --> BuildScripts
```

**Sources:** [setup.py:1-108](), [Makefile](), [.github/workflows/tests.yml:1-50]()

### Key Dependencies

The system has carefully managed dependencies that support multiple versions:

| Dependency | Version Range | Purpose |
|------------|---------------|---------|
| TA-Lib C | 0.4.x, 0.6.x | Core technical analysis functions |
| NumPy | 1.x, 2.x | Array processing and data interface |
| Cython | 3.x | Python-C extension compilation |
| Pandas | Optional | Financial data structure support |
| Polars | Optional | High-performance data processing |

**Sources:** [README.md:27-36](), [setup.py:10-11]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [talib/_abstract.pxi](talib/_abstract.pxi)
- [talib/_common.pxi](talib/_common.pxi)
- [talib/_func.pxi](talib/_func.pxi)
- [talib/_stream.pxi](talib/_stream.pxi)
- [talib/_ta_lib.c](talib/_ta_lib.c)
- [talib/_ta_lib.pxd](talib/_ta_lib.pxd)
- [talib/_ta_lib.pyx](talib/_ta_lib.pyx)

</details>



This document describes the core implementation components of the TA-Lib Python wrapper, focusing on the Cython extension module and its internal architecture. The core components provide the foundation for all three APIs (Function, Abstract, and Streaming) by bridging Python code to the underlying TA-Lib C library.

For information about the build system and code generation process, see [Build System](#2.2) and [Code Generation](#2.3). For details about the user-facing APIs, see [APIs](#3).

## Cython Extension Module Structure

The core of ta-lib-python is implemented as a single Cython extension module `_ta_lib` that compiles to a native Python extension. This module is structured using Cython's include system to organize functionality across multiple `.pxi` files.

```mermaid
graph TB
    subgraph "Cython Extension Module: _ta_lib"
        MainPyx["_ta_lib.pyx<br/>Main Module File"]
        CommonPxi["_common.pxi<br/>Utilities & Infrastructure"]
        FuncPxi["_func.pxi<br/>Generated Batch Functions"]
        StreamPxi["_stream.pxi<br/>Generated Streaming Functions"] 
        AbstractPxi["_abstract.pxi<br/>Abstract API Implementation"]
    end
    
    subgraph "C Interface Layer"
        PxdFile["_ta_lib.pxd<br/>C Declarations"]
        TALibC["TA-Lib C Library<br/>ta_func.h, ta_abstract.h"]
    end
    
    subgraph "Compiled Output"
        CFile["_ta_lib.c<br/>Generated C Code"]
        SharedLib["_ta_lib.so/.pyd<br/>Python Extension"]
    end
    
    MainPyx --> CommonPxi
    MainPyx --> FuncPxi  
    MainPyx --> StreamPxi
    MainPyx --> AbstractPxi
    
    PxdFile --> TALibC
    CommonPxi --> PxdFile
    FuncPxi --> PxdFile
    StreamPxi --> PxdFile
    AbstractPxi --> PxdFile
    
    MainPyx --> CFile
    CFile --> SharedLib
```

The main module file `_ta_lib.pyx` serves as the entry point and includes all component files using Cython's `include` directive. This approach allows for modular organization while compiling to a single extension module.

Sources: [talib/_ta_lib.pyx:1-9]()

## C Interface Layer

The interface between Python and the TA-Lib C library is defined in `_ta_lib.pxd`, which contains Cython declarations (`cdef extern`) for all C functions, types, and constants used from TA-Lib.

| Component | Purpose | Key Declarations |
|-----------|---------|------------------|
| **TA-Lib Headers** | Core library interface | `ta_defs.h`, `ta_common.h`, `ta_abstract.h`, `ta_func.h` |
| **Return Codes** | Error handling constants | `TA_RetCode`, `TA_SUCCESS`, error codes |
| **Data Types** | C type mappings | `TA_Real` (double), `TA_Integer` (int) |
| **Function Declarations** | Individual indicator functions | `TA_SMA()`, `TA_MACD()`, etc. |
| **Abstract API** | Introspection interface | `TA_FuncHandle`, `TA_FuncInfo`, parameter types |

```mermaid
graph LR
    subgraph "Python Layer"
        PyFunc["Python Function<br/>talib.SMA()"]
    end
    
    subgraph "Cython Layer" 
        CythonWrapper["Cython Wrapper<br/>_func.pxi:SMA()"]
        RetCodeCheck["Error Checking<br/>_ta_check_success()"]
        ArrayValidation["Array Validation<br/>check_array()"]
    end
    
    subgraph "C Interface"
        PxdDecl["C Declaration<br/>TA_SMA() in .pxd"]
        CLib["TA-Lib C Function<br/>lib.TA_SMA()"]
    end
    
    PyFunc --> CythonWrapper
    CythonWrapper --> ArrayValidation
    CythonWrapper --> PxdDecl
    PxdDecl --> CLib
    CLib --> RetCodeCheck
    RetCodeCheck --> CythonWrapper
    CythonWrapper --> PyFunc
```

The `.pxd` file defines over 150 technical indicator functions, each with its corresponding `Lookback` function for determining required historical data points.

Sources: [talib/_ta_lib.pxd:3-195](), [talib/_ta_lib.pxd:195-450]()

## Generated Code Components

The majority of the function implementations in `_func.pxi` and `_stream.pxi` are automatically generated from TA-Lib header files. This code generation approach ensures consistency and maintainability across all 150+ indicators.

### Batch Function Generation (_func.pxi)

Each generated batch function follows a consistent pattern for processing entire arrays:

```mermaid
graph TD
    InputValidation["Input Validation<br/>check_array()"]
    LengthCheck["Length Verification<br/>check_length2/3/4()"]
    BeginIndex["Find Valid Start<br/>check_begidx()"]  
    LookbackCalc["Calculate Lookback<br/>TA_XXX_Lookback()"]
    OutputAlloc["Allocate Output<br/>make_double_array()"]
    TALibCall["Call TA-Lib Function<br/>lib.TA_XXX()"]
    ErrorCheck["Check Return Code<br/>_ta_check_success()"]
    ReturnResult["Return Result Arrays"]
    
    InputValidation --> LengthCheck
    LengthCheck --> BeginIndex
    BeginIndex --> LookbackCalc
    LookbackCalc --> OutputAlloc
    OutputAlloc --> TALibCall
    TALibCall --> ErrorCheck
    ErrorCheck --> ReturnResult
```

### Streaming Function Generation (_stream.pxi)

Streaming functions are optimized for single-value calculations, processing only the last element of input arrays:

Key differences from batch functions:
- Process only `length-1` to `length-1` (single point)
- Return scalar values instead of arrays
- Initialize outputs with `NaN` for invalid calculations
- Optimized for real-time data processing

Sources: [talib/_func.pxi:20-140](), [talib/_stream.pxi:10-48]()

## Common Utilities and Infrastructure

The `_common.pxi` file provides shared utilities and infrastructure used across all function implementations:

### Error Handling System

```mermaid
graph LR
    TALibCall["TA-Lib Function Call<br/>Returns TA_RetCode"]
    CheckSuccess["_ta_check_success()<br/>Validate Return Code"]
    ErrorMap["Error Code Mapping<br/>TA_SUCCESS, TA_BAD_PARAM, etc."]
    ExceptionRaise["Raise Python Exception<br/>With Descriptive Message"]
    
    TALibCall --> CheckSuccess
    CheckSuccess --> ErrorMap
    ErrorMap --> ExceptionRaise
```

The error checking function `_ta_check_success` maps TA-Lib return codes to descriptive Python exceptions:

- `TA_SUCCESS` (0) → Continue execution
- `TA_BAD_PARAM` (2) → "Bad Parameter" exception  
- `TA_ALLOC_ERR` (3) → "Allocation Error" exception
- And 10+ other error conditions

### Data Type Management

| Utility Function | Purpose | Usage |
|------------------|---------|--------|
| `check_array()` | Validates NumPy arrays | Ensures double precision, 1D, contiguous |
| `check_length2/3/4()` | Validates input array lengths | Ensures all inputs have same length |
| `check_begidx()` | Finds valid data start | Skips NaN values at array beginning |
| `make_double_array()` | Allocates output arrays | Pre-fills lookback period with NaN |
| `make_int_array()` | Allocates integer outputs | For pattern recognition functions |

### Library Management

The module provides functions for TA-Lib library initialization and configuration:
- `_ta_initialize()` / `_ta_shutdown()` - Library lifecycle management
- `_ta_set_unstable_period()` - Configure algorithm convergence periods  
- `_ta_set_compatibility()` - Set compatibility mode (default vs MetaStock)
- Moving average type constants (`MA_Type` class)
- Candlestick pattern settings (`CandleSettingType`, `RangeType`)

Sources: [talib/_common.pxi:6-49](), [talib/_common.pxi:60-133]()

## Data Flow and Memory Management

The core components implement a consistent data flow pattern optimized for performance and memory efficiency:

```mermaid
graph TB
    subgraph "Input Processing"
        NumpyIn["NumPy Arrays<br/>(float64, 1D)"]
        Validation["Array Validation<br/>check_array()"]
        DataPtr["Extract Data Pointers<br/><double*>array.data"]
    end
    
    subgraph "TA-Lib Processing"
        StartEnd["Calculate Start/End Indices<br/>Handle NaN values"]
        Lookback["Determine Lookback Period<br/>TA_XXX_Lookback()"]
        OutputAlloc["Allocate Output Arrays<br/>Pre-fill with NaN"]
        Calculation["TA-Lib C Function Call<br/>Process data segment"]
    end
    
    subgraph "Output Processing"
        ErrorCheck["Validate Return Code<br/>_ta_check_success()"]
        ResultArray["Return NumPy Arrays<br/>Same length as input"]
    end
    
    NumpyIn --> Validation
    Validation --> DataPtr
    DataPtr --> StartEnd
    StartEnd --> Lookback
    Lookback --> OutputAlloc
    OutputAlloc --> Calculation
    Calculation --> ErrorCheck
    ErrorCheck --> ResultArray
```

### Memory Layout Optimization

The implementation uses several optimization techniques:

1. **In-place pointer arithmetic**: Input arrays are accessed via pointer offsets to skip invalid data
2. **Pre-allocated outputs**: Output arrays are allocated once with proper lookback padding
3. **Contiguous memory access**: Arrays are converted to C-contiguous layout if necessary
4. **Minimal copying**: Direct pointer access avoids unnecessary data copying

### NaN Handling Strategy

The core components implement a consistent NaN handling approach:
- **Input validation**: `check_begidx()` functions skip leading NaN values
- **Lookback period**: Output arrays are pre-filled with NaN for the lookback period
- **Invalid results**: TA-Lib functions that cannot produce valid results return NaN
- **Streaming mode**: Single-value outputs default to NaN for invalid calculations

Sources: [talib/_func.pxi:59-119](), [talib/_func.pxi:121-139]()

---

# Page: Python API Layer

# Python API Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [setup.py](setup.py)
- [talib/__init__.py](talib/__init__.py)
- [talib/abstract.py](talib/abstract.py)
- [tests/test_stream.py](tests/test_stream.py)

</details>



## Purpose and Scope

The Python API Layer is the user-facing wrapper implementation located in [talib/__init__.py:1-348](). This layer provides transparent support for pandas and polars data structures while maintaining compatibility with NumPy arrays. It sits between the user's Python code and the Cython binding layer, handling type detection, data conversion, and result formatting.

For information about the underlying Cython modules that this layer wraps, see [Core Components](#2.1). For details about the three distinct API interfaces exposed through this layer, see [APIs](#3).

**Sources:** [talib/__init__.py:1-348](), Diagram 1, Diagram 3 from high-level architecture

---

## Architecture Overview

The Python API Layer performs three primary functions: type detection, data conversion, and function wrapping. All technical indicator functions pass through the `_wrapper` function, which transparently converts pandas and polars data structures to NumPy arrays for processing by the underlying TA-Lib C library.

```mermaid
graph TB
    subgraph "User Space"
        USER["User Code"]
        NP["numpy.ndarray"]
        PD["pandas.Series"]
        PL["polars.Series"]
    end
    
    subgraph "talib/__init__.py"
        WRAPPER["_wrapper function<br/>(lines 40-104)"]
        DETECT["Type Detection<br/>use_pl / use_pd<br/>(lines 44-54)"]
        CONVERT_IN["Convert to NumPy<br/>to_numpy().astype(float)<br/>(lines 59-74)"]
        STORE_INDEX["Store pandas.index<br/>(lines 67-69)"]
        FUNC_CALL["Wrapped Function Call<br/>(line 80)"]
        CHECK_STREAM["Check Streaming Result<br/>(lines 82-86)"]
        CONVERT_OUT["Convert Back to Original Type<br/>(lines 89-99)"]
    end
    
    subgraph "Cython Layer"
        CYTHON["_ta_lib Function<br/>e.g., SMA, MACD"]
    end
    
    USER --> NP
    USER --> PD
    USER --> PL
    
    NP --> WRAPPER
    PD --> WRAPPER
    PL --> WRAPPER
    
    WRAPPER --> DETECT
    DETECT --> CONVERT_IN
    CONVERT_IN --> STORE_INDEX
    STORE_INDEX --> FUNC_CALL
    FUNC_CALL --> CYTHON
    CYTHON --> FUNC_CALL
    FUNC_CALL --> CHECK_STREAM
    CHECK_STREAM --> CONVERT_OUT
    CONVERT_OUT --> USER
```

**Sources:** [talib/__init__.py:40-104]()

---

## Type Detection Mechanism

The wrapper uses conditional imports and type checking to detect whether pandas or polars Series are passed as arguments. This detection occurs at import time and at each function call.

### Import-Time Detection

```mermaid
graph TD
    IMPORT_START["Module Import"]
    
    TRY_POLARS["Try import polars.Series<br/>(lines 8-20)"]
    POLARS_SUCCESS["_pl_Series = polars.Series"]
    POLARS_FAIL["_pl_Series = None"]
    
    TRY_PANDAS["Try import pandas.Series<br/>(lines 24-36)"]
    PANDAS_SUCCESS["_pd_Series = pandas.Series"]
    PANDAS_FAIL["_pd_Series = None"]
    
    CHECK_ANY["if _pl_Series or _pd_Series<br/>(line 38)"]
    CREATE_WRAPPER["Define _wrapper function<br/>(lines 40-104)"]
    NO_WRAPPER["_wrapper = lambda x: x<br/>(line 106)"]
    
    IMPORT_START --> TRY_POLARS
    TRY_POLARS --> POLARS_SUCCESS
    TRY_POLARS --> POLARS_FAIL
    
    POLARS_SUCCESS --> TRY_PANDAS
    POLARS_FAIL --> TRY_PANDAS
    
    TRY_PANDAS --> PANDAS_SUCCESS
    TRY_PANDAS --> PANDAS_FAIL
    
    PANDAS_SUCCESS --> CHECK_ANY
    PANDAS_FAIL --> CHECK_ANY
    
    CHECK_ANY -->|"True"| CREATE_WRAPPER
    CHECK_ANY -->|"False"| NO_WRAPPER
```

If neither pandas nor polars are available, the wrapper becomes a no-op identity function, and functions operate directly on NumPy arrays without conversion overhead.

### Runtime Type Detection

At function call time, the wrapper inspects all positional and keyword arguments to determine if any are pandas or polars Series:

| Detection Variable | Check Logic | Code Location |
|-------------------|-------------|---------------|
| `use_pl` | `any(isinstance(arg, _pl_Series) for arg in args)` | [talib/__init__.py:44-48]() |
| `use_pd` | `any(isinstance(arg, _pd_Series) for arg in args)` | [talib/__init__.py:50-54]() |
| Mixed types | `if use_pl and use_pd: raise Exception` | [talib/__init__.py:56-57]() |

**Sources:** [talib/__init__.py:8-20](), [talib/__init__.py:24-36](), [talib/__init__.py:38-57]()

---

## Data Conversion Pipeline

The conversion pipeline transforms input data to NumPy float64 arrays before calling Cython functions, then converts results back to the original type.

```mermaid
graph LR
    subgraph "Input Processing"
        INPUT["Input Arguments"]
        TYPE_CHECK{"Type?"}
        
        POLARS_CONVERT["polars.Series.to_numpy()<br/>.astype(float)<br/>(lines 61-64)"]
        PANDAS_CONVERT["pandas.Series.to_numpy()<br/>.astype(float)<br/>(lines 71-74)"]
        INDEX_EXTRACT["Extract pandas.index<br/>(lines 67-69)"]
        NO_CONVERT["Use as-is"]
    end
    
    subgraph "Processing"
        CALL["func(*_args, **_kwds)<br/>(line 80)"]
    end
    
    subgraph "Output Processing"
        RESULT["Result from Cython"]
        STREAM_CHECK{"Streaming<br/>result?"}
        TYPE_MATCH{"Original<br/>type?"}
        
        RETURN_RAW["Return scalar/array"]
        POLARS_WRAP["Wrap in polars.Series<br/>(lines 90-93)"]
        PANDAS_WRAP["Wrap in pandas.Series<br/>with index<br/>(lines 96-99)"]
        NUMPY_RETURN["Return numpy array"]
    end
    
    INPUT --> TYPE_CHECK
    TYPE_CHECK -->|"polars"| POLARS_CONVERT
    TYPE_CHECK -->|"pandas"| PANDAS_CONVERT
    PANDAS_CONVERT --> INDEX_EXTRACT
    TYPE_CHECK -->|"numpy"| NO_CONVERT
    
    POLARS_CONVERT --> CALL
    INDEX_EXTRACT --> CALL
    NO_CONVERT --> CALL
    
    CALL --> RESULT
    RESULT --> STREAM_CHECK
    
    STREAM_CHECK -->|"Yes"| RETURN_RAW
    STREAM_CHECK -->|"No"| TYPE_MATCH
    
    TYPE_MATCH -->|"polars"| POLARS_WRAP
    TYPE_MATCH -->|"pandas"| PANDAS_WRAP
    TYPE_MATCH -->|"numpy"| NUMPY_RETURN
    
    POLARS_WRAP --> RETURN_RAW
    PANDAS_WRAP --> RETURN_RAW
    NUMPY_RETURN --> RETURN_RAW
```

### Conversion Details

**Polars to NumPy:**
```python
# Lines 61-64
_args = [arg.to_numpy().astype(float) if isinstance(arg, _pl_Series) else arg 
         for arg in args]
```

**Pandas to NumPy:**
```python
# Lines 67-74
index = next(arg.index for arg in chain(args, kwds.values()) 
             if isinstance(arg, _pd_Series))
_args = [arg.to_numpy().astype(float) if isinstance(arg, _pd_Series) else arg 
         for arg in args]
```

**NumPy to Pandas:**
```python
# Lines 96-99
if isinstance(result, tuple):
    return tuple(_pd_Series(arr, index=index) for arr in result)
else:
    return _pd_Series(result, index=index)
```

**Sources:** [talib/__init__.py:59-102]()

---

## The _wrapper Function

The `_wrapper` function is a decorator factory that wraps every TA-Lib function to provide transparent data structure support. It uses Python's `functools.wraps` to preserve function metadata.

### Function Signature Preservation

```python
# Line 40-41
def _wrapper(func):
    @wraps(func)
    def wrapper(*args, **kwds):
```

The `@wraps(func)` decorator ensures that the wrapped function retains the original function's:
- `__name__`
- `__doc__`
- `__module__`
- `__annotations__`
- `__dict__`

### Streaming Result Detection

Streaming API functions return scalar values rather than arrays. The wrapper detects this by checking if the result has a `__len__` attribute:

```python
# Lines 82-86
first_result = result[0] if isinstance(result, tuple) else result
is_streaming_fn_result = not hasattr(first_result, '__len__')
if is_streaming_fn_result:
    return result
```

This ensures streaming results bypass conversion and are returned directly.

### Multi-Output Function Handling

Many technical indicators return multiple outputs (e.g., BBANDS returns upper, middle, lower). The wrapper handles both single and tuple results:

```python
# Lines 90-93 (polars example)
if isinstance(result, tuple):
    return tuple(_pl_Series(arr) for arr in result)
else:
    return _pl_Series(result)
```

**Sources:** [talib/__init__.py:40-104](), [talib/__init__.py:82-86]()

---

## Function Registration and Wrapping

All TA-Lib functions are automatically wrapped and registered in the module's global namespace. This process occurs in three phases: import, wrap, and register.

```mermaid
graph TD
    subgraph "Phase 1: Import from Cython"
        IMPORT_FUNCS["from ._ta_lib import *<br/>(line 119)"]
        IMPORT_NAMES["Import __TA_FUNCTION_NAMES__<br/>(line 115)"]
    end
    
    subgraph "Phase 2: Wrap Functions"
        LOOP_FUNC["for func_name in<br/>__TA_FUNCTION_NAMES__<br/>(line 123)"]
        GET_FUNC["getattr(func, func_name)<br/>(line 124)"]
        APPLY_WRAPPER["_wrapper(function)<br/>(line 124)"]
        SET_FUNC["setattr(func, func_name)<br/>(line 125)"]
        SET_GLOBAL["globals()[func_name] =<br/>wrapped_func<br/>(line 126)"]
    end
    
    subgraph "Phase 3: Wrap Streaming Functions"
        STREAM_NAMES["Create stream_func_names<br/>(line 128)"]
        IMPORT_STREAM["Import stream module<br/>(line 129)"]
        LOOP_STREAM["for func_name,<br/>stream_func_name<br/>(line 130)"]
        WRAP_STREAM["_wrapper(stream.func)<br/>(line 131)"]
        SET_STREAM["setattr(stream, func_name)<br/>(line 132)"]
        SET_STREAM_GLOBAL["globals()[stream_func_name]<br/>(line 133)"]
    end
    
    IMPORT_FUNCS --> IMPORT_NAMES
    IMPORT_NAMES --> LOOP_FUNC
    
    LOOP_FUNC --> GET_FUNC
    GET_FUNC --> APPLY_WRAPPER
    APPLY_WRAPPER --> SET_FUNC
    SET_FUNC --> SET_GLOBAL
    SET_GLOBAL --> LOOP_FUNC
    
    LOOP_FUNC --> STREAM_NAMES
    STREAM_NAMES --> IMPORT_STREAM
    IMPORT_STREAM --> LOOP_STREAM
    
    LOOP_STREAM --> WRAP_STREAM
    WRAP_STREAM --> SET_STREAM
    SET_STREAM --> SET_STREAM_GLOBAL
    SET_STREAM_GLOBAL --> LOOP_STREAM
```

### Code Entity Mapping

The following table maps the conceptual function registration process to actual code entities:

| Concept | Code Entity | Location | Purpose |
|---------|-------------|----------|---------|
| Function list | `__TA_FUNCTION_NAMES__` | [talib/__init__.py:115]() | List of all ~200 TA functions |
| Function module | `func` (from `_ta_lib`) | [talib/__init__.py:122]() | Contains unwrapped Cython functions |
| Stream module | `stream` | [talib/__init__.py:129]() | Contains unwrapped streaming functions |
| Wrapped function storage | `globals()[func_name]` | [talib/__init__.py:126]() | Makes function available as `talib.SMA()` |
| Wrapped stream storage | `globals()[stream_func_name]` | [talib/__init__.py:133]() | Makes function available as `talib.stream_SMA()` |

### Example Function Registration

For a function like `SMA`, the registration creates multiple access points:

```
talib.SMA          -> wrapped function from _ta_lib.SMA
talib.stream_SMA   -> wrapped function from stream.SMA
talib.stream.SMA   -> wrapped function set on stream module
```

**Sources:** [talib/__init__.py:109-133]()

---

## Module Initialization and Lifecycle

The Python API Layer manages the lifecycle of the underlying TA-Lib C library through initialization and shutdown functions.

```mermaid
graph TD
    subgraph "Import Time"
        MODULE_LOAD["Module Import"]
        IMPORT_INIT["Import _ta_initialize<br/>_ta_shutdown<br/>(lines 109-116)"]
        CALL_INIT["_ta_initialize()<br/>(line 144)"]
        REG_SHUTDOWN["atexit.register<br/>(_ta_shutdown)<br/>(line 145)"]
    end
    
    subgraph "Runtime"
        USER_CODE["User calls<br/>talib.SMA() etc"]
        CYTHON_FUNCS["Cython functions<br/>use TA-Lib"]
    end
    
    subgraph "Process Exit"
        EXIT["Python process exit"]
        CALL_SHUTDOWN["_ta_shutdown()<br/>called by atexit"]
        CLEANUP["TA-Lib resources<br/>cleaned up"]
    end
    
    MODULE_LOAD --> IMPORT_INIT
    IMPORT_INIT --> CALL_INIT
    CALL_INIT --> REG_SHUTDOWN
    
    REG_SHUTDOWN --> USER_CODE
    USER_CODE --> CYTHON_FUNCS
    
    USER_CODE --> EXIT
    EXIT --> CALL_SHUTDOWN
    CALL_SHUTDOWN --> CLEANUP
```

### Initialization

The `_ta_initialize()` function is called exactly once when the `talib` module is first imported. This initializes internal data structures in the TA-Lib C library:

```python
# Lines 144-145
_ta_initialize()
atexit.register(_ta_shutdown)
```

### Shutdown

The `_ta_shutdown()` function is registered with Python's `atexit` module to ensure proper cleanup of TA-Lib resources when the Python process terminates. This is critical for preventing memory leaks in long-running applications.

**Sources:** [talib/__init__.py:109-116](), [talib/__init__.py:137-145]()

---

## Configuration and Metadata Functions

The Python API Layer exposes several configuration and introspection functions from the Cython layer:

### Configuration Functions

| Function | Purpose | Code Location |
|----------|---------|---------------|
| `set_unstable_period(func, period)` | Configure lookback periods for functions with unstable initial values | [talib/__init__.py:111]() |
| `get_unstable_period(func)` | Retrieve configured unstable period | [talib/__init__.py:112]() |
| `set_compatibility(mode)` | Set compatibility mode for calculations | [talib/__init__.py:113]() |
| `get_compatibility()` | Get current compatibility mode | [talib/__init__.py:114]() |

### Introspection Functions

| Function | Purpose | Code Location |
|----------|---------|---------------|
| `get_functions()` | Returns list of all function names | [talib/__init__.py:331-338]() |
| `get_function_groups()` | Returns dict of functions organized by category | [talib/__init__.py:340-345]() |
| `__TA_FUNCTION_NAMES__` | Module constant with all function names | [talib/__init__.py:115]() |

### Function Groups

The module defines `__function_groups__` dictionary organizing the ~200 functions into 9 categories:

- Cycle Indicators (5 functions)
- Math Operators (11 functions)
- Math Transform (15 functions)
- Momentum Indicators (31 functions)
- Overlap Studies (18 functions)
- Pattern Recognition (61 functions)
- Price Transform (5 functions)
- Statistic Functions (9 functions)
- Volatility Indicators (3 functions)
- Volume Indicators (3 functions)

**Sources:** [talib/__init__.py:109-116](), [talib/__init__.py:147-329](), [talib/__init__.py:331-345]()

---

## Error Handling

The Python API Layer implements specific error handling for common usage mistakes.

### Mixed Data Type Detection

The wrapper prevents mixing pandas and polars in the same function call:

```python
# Lines 56-57
if use_pl and use_pd:
    raise Exception("Cannot mix polars and pandas")
```

This check occurs after type detection but before any data conversion, ensuring early failure with a clear error message.

### Module Import Errors

The import logic carefully handles different types of import failures:

```python
# Lines 11-17 (polars example)
try:
    if not isinstance(import_error, ModuleNotFoundError) or import_error.name != 'polars':
        # Propagate the error when the module exists but failed to be imported.
        raise import_error
except NameError:
    pass  # ModuleNotFoundError doesn't exist in Python < 3.6
```

This ensures that:
1. If polars/pandas is not installed, the wrapper continues without error
2. If polars/pandas is installed but fails to import (e.g., version incompatibility), the error propagates
3. Python < 3.6 compatibility is maintained (where `ModuleNotFoundError` doesn't exist)

### Cython-Level Errors

Error handling at the Cython level (data validation, TA-Lib return codes) is handled by the Cython layer and propagates through the wrapper unchanged. See [Core Components](#2.1) for details on Cython-level error handling.

**Sources:** [talib/__init__.py:8-37](), [talib/__init__.py:56-57]()

---

## Module Exports

The Python API Layer controls what symbols are exported from the `talib` module through the `__all__` variable:

```python
# Line 347
__all__ = ['get_functions', 'get_function_groups'] + __TA_FUNCTION_NAMES__ + \
          ["stream_%s" % name for name in __TA_FUNCTION_NAMES__]
```

This includes:
- Utility functions: `get_functions`, `get_function_groups`
- All ~200 wrapped functions: `SMA`, `MACD`, `RSI`, etc.
- All ~200 streaming functions: `stream_SMA`, `stream_MACD`, `stream_RSI`, etc.

Additionally exported but not in `__all__`:
- `MA_Type` enumeration for moving average types
- `__ta_version__` string with TA-Lib C library version
- Configuration functions: `set_unstable_period`, `get_unstable_period`, etc.
- `__version__` string with Python wrapper version (currently '0.6.9')

**Sources:** [talib/__init__.py:109-116](), [talib/__init__.py:135](), [talib/__init__.py:347]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)
- [talib/__init__.py](talib/__init__.py)

</details>



## Purpose and Scope

This document explains the build configuration for ta-lib-python, covering how the Python wrapper is compiled and linked against the TA-Lib C library. The build system uses PEP-517 compliant tooling with `pyproject.toml` and `setup.py` to configure Cython extension compilation. For information about the automated code generation that precedes the build process, see [Code Generation](#2.3). For platform-specific wheel building in CI/CD, see [CI/CD Pipeline](#2.4). For step-by-step developer instructions, see [Building from Source](#5.1).

---

## Build System Overview

The ta-lib-python build system follows modern Python packaging standards (PEP-517) and consists of three main configuration files that work together to compile Cython extensions and link them against the TA-Lib C library.

```mermaid
graph TB
    subgraph "Build Configuration Files"
        PYPROJECT["pyproject.toml<br/>PEP-517 metadata<br/>Build dependencies"]
        SETUP["setup.py<br/>Extension configuration<br/>Platform detection"]
        MAKEFILE["Makefile<br/>Development commands"]
    end
    
    subgraph "Build Dependencies"
        SETUPTOOLS["setuptools"]
        WHEEL["wheel"]
        CYTHON["Cython"]
        NUMPY["numpy"]
    end
    
    subgraph "Source Files"
        PYX["talib/_ta_lib.pyx<br/>Main Cython module"]
        PXI["*.pxi files<br/>_func.pxi, _stream.pxi<br/>_common.pxi, _abstract.pxi"]
        C_FILE["talib/_ta_lib.c<br/>Pre-compiled fallback"]
    end
    
    subgraph "Build Process"
        DETECT["Platform Detection<br/>Unix/Windows/macOS"]
        PATHS["Include/Library Path<br/>Resolution"]
        COMPILE["Cython Compilation<br/>.pyx → .c → .so/.pyd"]
        LINK["Link against<br/>libta-lib.so or ta-lib-static.lib"]
    end
    
    subgraph "Build Output"
        EXTENSION["talib/_ta_lib.so<br/>or _ta_lib.pyd<br/>Compiled extension"]
    end
    
    PYPROJECT -->|"specifies"| SETUPTOOLS
    PYPROJECT -->|"specifies"| WHEEL
    PYPROJECT -->|"specifies"| CYTHON
    PYPROJECT -->|"specifies"| NUMPY
    
    SETUP -->|"reads"| PYPROJECT
    MAKEFILE -->|"invokes"| SETUP
    
    SETUP --> DETECT
    DETECT --> PATHS
    PATHS --> COMPILE
    
    PYX -->|"includes"| PXI
    PYX --> COMPILE
    C_FILE -.->|"fallback"| COMPILE
    
    COMPILE --> LINK
    LINK --> EXTENSION
    
    NUMPY -->|"provides include_dirs"| COMPILE
```

**Sources:** [pyproject.toml:1-45](), [setup.py:1-109](), [Makefile:1-34]()

---

## Build Configuration Files

### pyproject.toml

The `pyproject.toml` file defines PEP-517 compliant build system requirements and project metadata.

| Section | Purpose | Key Elements |
|---------|---------|--------------|
| `[build-system]` | Specifies build requirements | `setuptools`, `wheel`, `Cython`, `numpy` |
| `[project]` | Project metadata | Name, version, description, dependencies |
| `[tool.setuptools]` | Package configuration | Packages to include, package data |

**Build System Requirements:**

```
[build-system]
requires = ["setuptools", "wheel", "Cython", "numpy"]
build-backend = "setuptools.build_meta"
```

The build backend is `setuptools.build_meta`, which delegates to `setup.py` for extension configuration. The build requires four key dependencies:
- `setuptools`: Build orchestration
- `wheel`: Binary distribution format
- `Cython`: `.pyx` to `.c` compilation
- `numpy`: C API headers for array operations

**Project Configuration:**

```
[project]
name = "TA-Lib"
version = "0.6.8"
dependencies = ["build", "numpy"]
requires-python = '>=3.9'
```

Runtime dependencies are minimal: only `numpy` is required. The `build` package is included for PEP-517 tooling.

**Sources:** [pyproject.toml:1-45]()

### setup.py

The `setup.py` file handles platform detection, path resolution, and extension module configuration. It is the core of the build system.

```mermaid
graph TB
    subgraph "Platform Detection"
        PLATFORM{"sys.platform"}
        UNIX["Unix-like<br/>darwin/linux/bsd/sunos"]
        WINDOWS["Windows<br/>win32"]
        UNSUPPORTED["NotImplementedError"]
    end
    
    subgraph "Library Name Selection"
        UNIX_LIB["lib_talib_name = 'ta-lib'"]
        WIN_LIB["lib_talib_name = 'ta-lib-static'"]
    end
    
    subgraph "Path Configuration"
        DEFAULT_PATHS["Default include_dirs<br/>and library_dirs"]
        ENV_OVERRIDE{"Environment<br/>Variables?"}
        TA_INCLUDE["TA_INCLUDE_PATH"]
        TA_LIBRARY["TA_LIBRARY_PATH"]
    end
    
    subgraph "Extension Configuration"
        CYTHON_CHECK{"Cython<br/>Available?"}
        PYX_SOURCE["Source: _ta_lib.pyx"]
        C_SOURCE["Source: _ta_lib.c"]
        EXT_MODULE["Extension Module<br/>talib._ta_lib"]
    end
    
    PLATFORM --> UNIX
    PLATFORM --> WINDOWS
    PLATFORM --> UNSUPPORTED
    
    UNIX --> UNIX_LIB
    WINDOWS --> WIN_LIB
    
    UNIX_LIB --> DEFAULT_PATHS
    WIN_LIB --> DEFAULT_PATHS
    
    DEFAULT_PATHS --> ENV_OVERRIDE
    ENV_OVERRIDE -->|"Yes"| TA_INCLUDE
    ENV_OVERRIDE -->|"Yes"| TA_LIBRARY
    ENV_OVERRIDE -->|"No"| CYTHON_CHECK
    TA_INCLUDE --> CYTHON_CHECK
    TA_LIBRARY --> CYTHON_CHECK
    
    CYTHON_CHECK -->|"Yes"| PYX_SOURCE
    CYTHON_CHECK -->|"No"| C_SOURCE
    
    PYX_SOURCE --> EXT_MODULE
    C_SOURCE --> EXT_MODULE
```

**Sources:** [setup.py:1-109]()

#### Platform-Specific Configuration

The build system detects the platform and configures paths accordingly:

**Unix-like Systems (Linux, macOS, BSD):**
```python
lib_talib_name = 'ta-lib'
include_dirs = [
    '/usr/include',
    '/usr/local/include',
    '/opt/include',
    '/opt/local/include',
    '/opt/homebrew/include',
    '/opt/homebrew/opt/ta-lib/include',
]
library_dirs = [
    '/usr/lib',
    '/usr/local/lib',
    '/usr/lib64',
    '/usr/local/lib64',
    '/opt/lib',
    '/opt/local/lib',
    '/opt/homebrew/lib',
    '/opt/homebrew/opt/ta-lib/lib',
]
```

**Windows:**
```python
lib_talib_name = 'ta-lib-static'
include_dirs = [
    r"c:\ta-lib\c\include",
    r"c:\Program Files\TA-Lib\include",
    r"c:\Program Files (x86)\TA-Lib\include",
]
library_dirs = [
    r"c:\ta-lib\c\lib",
    r"c:\Program Files\TA-Lib\lib",
    r"c:\Program Files (x86)\TA-Lib\lib",
]
```

**Key Differences:**
- Unix uses shared library `libta-lib.so`, Windows uses static library `ta-lib-static.lib`
- Different default installation paths per platform
- Unix includes Homebrew paths for macOS support

**Sources:** [setup.py:14-49]()

#### Environment Variable Overrides

Users can override default paths using environment variables:

```python
if 'TA_INCLUDE_PATH' in os.environ:
    include_dirs = os.environ['TA_INCLUDE_PATH'].split(os.pathsep)

if 'TA_LIBRARY_PATH' in os.environ:
    library_dirs = os.environ['TA_LIBRARY_PATH'].split(os.pathsep)
```

This allows custom TA-Lib installations in non-standard locations without modifying `setup.py`.

**Sources:** [setup.py:51-55]()

#### Library Detection and Validation

Before building, `setup.py` attempts to locate the TA-Lib library:

```python
for path in library_dirs:
    try:
        files = os.listdir(path)
        if any(lib_talib_name in f for f in files):
            break
    except OSError:
        pass
else:
    warnings.warn('Cannot find ta-lib library, installation may fail.')
```

This provides early feedback if the C library is missing, though the build continues (allowing CI systems to install it later).

**Sources:** [setup.py:60-68]()

#### Custom NumpyBuildExt Class

The build system uses a custom `build_ext` command to inject NumPy's include directory:

```python
class NumpyBuildExt(build_ext):
    """
    Custom build_ext command that adds numpy's include_dir to extensions.
    """

    def build_extensions(self):
        """
        Add numpy's include directory to Extension includes.
        """
        numpy_incl = numpy.get_include()
        for ext in self.extensions:
            ext.include_dirs.append(numpy_incl)

        super().build_extensions()
```

This is necessary because NumPy's include directory location depends on the installed version and cannot be known until build time. The class inherits from `Cython.Distutils.build_ext` if Cython is available, otherwise from `setuptools.command.build_ext`.

**Sources:** [setup.py:71-93]()

#### Extension Module Configuration

The extension module is defined with platform-specific settings:

```python
ext_modules = [
    Extension(
        'talib._ta_lib',
        ['talib/_ta_lib.pyx' if has_cython else 'talib/_ta_lib.c'],
        include_dirs=include_dirs,
        library_dirs=library_dirs,
        libraries=[lib_talib_name],
        runtime_library_dirs=[] if sys.platform == 'win32' else library_dirs)
]
```

**Key Configuration Points:**

| Parameter | Purpose | Platform Variation |
|-----------|---------|-------------------|
| `name` | Module import path | `talib._ta_lib` |
| `sources` | Source file(s) | `.pyx` if Cython available, else `.c` |
| `include_dirs` | Header search paths | Platform-specific defaults + NumPy |
| `library_dirs` | Library search paths | Platform-specific defaults |
| `libraries` | Libraries to link | `ta-lib` (Unix) or `ta-lib-static` (Windows) |
| `runtime_library_dirs` | Runtime library paths | Empty on Windows, library_dirs on Unix |

The `runtime_library_dirs` setting ensures the shared library can be found at runtime on Unix systems. Windows statically links the library, so this is not needed.

**Sources:** [setup.py:95-103]()

### Makefile

The `Makefile` provides convenient development commands:

```mermaid
graph LR
    subgraph "Makefile Targets"
        BUILD["make build<br/>pip install -e ."]
        INSTALL["make install<br/>pip install ."]
        GENERATE["make generate<br/>Run generate_func.py<br/>Run generate_stream.py"]
        CYTHON["make cython<br/>cython _ta_lib.pyx"]
        TEST["make test<br/>build then pytest"]
        CLEAN["make clean<br/>Remove build artifacts"]
    end
    
    subgraph "Generated Files"
        FUNC_PXI["talib/_func.pxi"]
        STREAM_PXI["talib/_stream.pxi"]
    end
    
    subgraph "Build Tools"
        GEN_FUNC["tools/generate_func.py"]
        GEN_STREAM["tools/generate_stream.py"]
    end
    
    GENERATE --> GEN_FUNC
    GENERATE --> GEN_STREAM
    GEN_FUNC --> FUNC_PXI
    GEN_STREAM --> STREAM_PXI
    
    BUILD -.->|"requires"| FUNC_PXI
    BUILD -.->|"requires"| STREAM_PXI
```

**Target Descriptions:**

| Target | Command | Purpose |
|--------|---------|---------|
| `build` | `pip install --use-pep517 -e .` | Editable install for development |
| `install` | `pip install --use-pep517 .` | Standard installation |
| `generate` | Runs `generate_func.py` and `generate_stream.py` | Creates `.pxi` interface files |
| `cython` | `cython talib/_ta_lib.pyx` | Manually compile Cython to C |
| `test` | `pytest tests/` | Run test suite after build |
| `clean` | Remove build artifacts | Cleans `build/`, `.so`, `.pyc` files |

**Note:** The `generate` target must be run before building if the `.pxi` files are missing or need updating (see [Code Generation](#2.3)).

**Sources:** [Makefile:1-34]()

---

## Build Process Flow

The complete build process follows this sequence:

```mermaid
graph TB
    START["User runs:<br/>pip install TA-Lib"]
    
    subgraph "Build System Initialization"
        READ_PYPROJECT["Read pyproject.toml<br/>Install build dependencies"]
        INVOKE_SETUP["Invoke setup.py"]
    end
    
    subgraph "Platform Configuration"
        DETECT_PLATFORM["Detect platform<br/>sys.platform check"]
        SET_LIB_NAME["Set lib_talib_name<br/>'ta-lib' or 'ta-lib-static'"]
        CONFIGURE_PATHS["Configure include_dirs<br/>and library_dirs"]
        CHECK_ENV["Check environment vars<br/>TA_INCLUDE_PATH<br/>TA_LIBRARY_PATH"]
        VALIDATE_LIB["Validate TA-Lib library<br/>exists in library_dirs"]
    end
    
    subgraph "Extension Configuration"
        CHECK_CYTHON{"Cython<br/>available?"}
        USE_PYX["Use _ta_lib.pyx source"]
        USE_C["Use _ta_lib.c source"]
        CREATE_EXT["Create Extension object<br/>talib._ta_lib"]
    end
    
    subgraph "Compilation"
        ADD_NUMPY["Add numpy.get_include()<br/>to include_dirs"]
        CYTHON_COMPILE["Cython: .pyx → .c"]
        C_COMPILE["C Compiler: .c → .o"]
        LINK["Linker: .o + libta-lib → .so/.pyd"]
    end
    
    subgraph "Output"
        INSTALL_EXT["Install extension to<br/>site-packages/talib/"]
        COMPLETE["Build complete"]
    end
    
    START --> READ_PYPROJECT
    READ_PYPROJECT --> INVOKE_SETUP
    INVOKE_SETUP --> DETECT_PLATFORM
    
    DETECT_PLATFORM --> SET_LIB_NAME
    SET_LIB_NAME --> CONFIGURE_PATHS
    CONFIGURE_PATHS --> CHECK_ENV
    CHECK_ENV --> VALIDATE_LIB
    
    VALIDATE_LIB --> CHECK_CYTHON
    CHECK_CYTHON -->|"Yes"| USE_PYX
    CHECK_CYTHON -->|"No"| USE_C
    
    USE_PYX --> CREATE_EXT
    USE_C --> CREATE_EXT
    
    CREATE_EXT --> ADD_NUMPY
    ADD_NUMPY --> CYTHON_COMPILE
    CYTHON_COMPILE --> C_COMPILE
    
    USE_C -.->|"skip"| C_COMPILE
    
    C_COMPILE --> LINK
    LINK --> INSTALL_EXT
    INSTALL_EXT --> COMPLETE
```

**Sources:** [setup.py:1-109](), [pyproject.toml:1-45]()

---

## Cython Compilation Details

The build system compiles Cython source files through multiple stages:

### Source File Organization

```mermaid
graph LR
    subgraph "Cython Source Files"
        TA_LIB_PYX["talib/_ta_lib.pyx<br/>Main module"]
        COMMON_PXI["talib/_common.pxi<br/>Shared utilities"]
        FUNC_PXI["talib/_func.pxi<br/>~150 batch functions"]
        ABSTRACT_PXI["talib/_abstract.pxi<br/>Abstract API"]
        STREAM_PXI["talib/_stream.pxi<br/>~150 streaming functions"]
    end
    
    subgraph "Compilation Stages"
        CYTHON_STAGE["Cython Compiler<br/>.pyx → .c"]
        C_STAGE["C Compiler<br/>.c → .o"]
        LINK_STAGE["Linker<br/>.o + libs → .so"]
    end
    
    subgraph "Dependencies"
        TA_LIB_H["ta_func.h<br/>TA-Lib C headers"]
        NUMPY_H["numpy/arrayobject.h<br/>NumPy C API"]
        LIBTALIB["libta-lib.so<br/>or ta-lib-static.lib"]
    end
    
    TA_LIB_PYX -->|"include"| COMMON_PXI
    TA_LIB_PYX -->|"include"| FUNC_PXI
    TA_LIB_PYX -->|"include"| ABSTRACT_PXI
    TA_LIB_PYX -->|"include"| STREAM_PXI
    
    TA_LIB_PYX --> CYTHON_STAGE
    CYTHON_STAGE --> C_STAGE
    
    TA_LIB_H -.->|"declarations"| C_STAGE
    NUMPY_H -.->|"API"| C_STAGE
    
    C_STAGE --> LINK_STAGE
    LIBTALIB -.->|"link"| LINK_STAGE
```

**Sources:** [setup.py:95-103]()

### Compilation Options

The Cython compiler uses default settings from `setup.py`, but developers can customize compilation:

**Manual Cython Compilation:**
```bash
make cython              # Compile .pyx to .c
make annotate            # Generate HTML annotation showing Python/C interaction
```

The `annotate` target produces `_ta_lib.html` showing which lines invoke Python vs C, useful for performance optimization.

**Sources:** [Makefile:17-21]()

---

## Linking Against TA-Lib C Library

The build system must link the compiled extension against the TA-Lib C library. This process differs by platform:

### Unix Systems

```mermaid
graph LR
    EXTENSION[".o object file"]
    SHARED_LIB["libta-lib.so<br/>Shared library"]
    RUNTIME["Runtime library path<br/>Added to RPATH"]
    OUTPUT["_ta_lib.so<br/>Python extension"]
    
    EXTENSION --> LINKER["Linker<br/>ld"]
    SHARED_LIB --> LINKER
    RUNTIME --> LINKER
    LINKER --> OUTPUT
```

On Unix, the extension dynamically links to `libta-lib.so`. The `runtime_library_dirs` parameter ensures the library can be found at runtime:

```python
runtime_library_dirs=library_dirs  # Unix only
```

**Sources:** [setup.py:102]()

### Windows

```mermaid
graph LR
    EXTENSION[".obj object file"]
    STATIC_LIB["ta-lib-static.lib<br/>Static library"]
    OUTPUT["_ta_lib.pyd<br/>Python extension"]
    
    EXTENSION --> LINKER["Linker<br/>link.exe"]
    STATIC_LIB --> LINKER
    LINKER --> OUTPUT
```

On Windows, the extension statically links `ta-lib-static.lib`. No runtime paths are needed:

```python
runtime_library_dirs=[]  # Windows
```

**Sources:** [setup.py:102]()

---

## Development Workflow

Typical development workflow using the build system:

### Initial Setup

```bash
# 1. Install TA-Lib C library (platform-dependent)
# See Installation documentation

# 2. Generate Cython interface files
make generate

# 3. Build and install in development mode
make build
```

### Iterative Development

```bash
# After modifying Python code
make build

# After modifying Cython code (.pyx, .pxi)
make build

# After modifying generator scripts
make generate
make build

# Run tests
make test
```

### Clean Build

```bash
# Remove all build artifacts
make clean

# Rebuild from scratch
make generate
make build
```

**Sources:** [Makefile:1-34]()

---

## Build Artifacts

The build process produces several artifacts:

| Artifact | Location | Description |
|----------|----------|-------------|
| `_ta_lib.c` | `talib/` | Generated C code from Cython (if Cython used) |
| `_ta_lib.so` | `talib/` | Compiled extension module (Unix) |
| `_ta_lib.pyd` | `talib/` | Compiled extension module (Windows) |
| `*.o` files | `build/temp.*/` | Intermediate object files |
| `build/` | Project root | Build directory (can be removed) |
| `*.egg-info/` | Project root | Package metadata |

The only artifact needed for runtime is the compiled extension module (`_ta_lib.so` or `_ta_lib.pyd`). All other files are build-time artifacts.

**Sources:** [setup.py:95-108](), [Makefile:24]()

---

## Build Dependencies

The build system requires the following dependencies at build time:

```mermaid
graph TB
    subgraph "Build-Time Dependencies"
        SETUPTOOLS["setuptools<br/>Build orchestration"]
        WHEEL["wheel<br/>Binary format"]
        CYTHON["Cython<br/>Python to C compiler"]
        NUMPY["numpy<br/>C API headers"]
    end
    
    subgraph "System Dependencies"
        C_COMPILER["C Compiler<br/>gcc/clang/MSVC"]
        TA_LIB_C["TA-Lib C Library<br/>Headers + shared/static lib"]
    end
    
    subgraph "Runtime Dependencies"
        NUMPY_RT["numpy<br/>Array operations"]
    end
    
    SETUPTOOLS -->|"orchestrates"| BUILD["Build Process"]
    WHEEL -->|"formats"| BUILD
    CYTHON -->|"compiles"| BUILD
    NUMPY -->|"provides headers"| BUILD
    
    C_COMPILER -->|"compiles C"| BUILD
    TA_LIB_C -->|"provides functions"| BUILD
    
    BUILD -->|"produces"| EXTENSION["Python Extension"]
    EXTENSION -->|"imports"| NUMPY_RT
```

**Build-Time Only:**
- `setuptools`, `wheel`: Packaging infrastructure
- `Cython`: Only needed if building from `.pyx` source
- C compiler: Required for compiling generated C code
- TA-Lib C library: Required for linking

**Runtime:**
- `numpy`: Required for array operations (≥1.0 for v0.4.x, ≥2.0 for v0.5.x+)

**Sources:** [pyproject.toml:1-45](), [setup.py:1-109]()

---

## Troubleshooting Build Issues

Common build failures and solutions:

### Library Not Found

**Error:** `Cannot find ta-lib library, installation may fail.`

**Cause:** TA-Lib C library not installed or not in default paths.

**Solution:**
```bash
# Set environment variables
export TA_INCLUDE_PATH=/path/to/ta-lib/include
export TA_LIBRARY_PATH=/path/to/ta-lib/lib
pip install TA-Lib
```

**Sources:** [setup.py:51-68]()

### NumPy Import Error

**Error:** `ModuleNotFoundError: No module named 'numpy'`

**Cause:** NumPy must be installed before building (build-time dependency).

**Solution:**
```bash
pip install numpy
pip install TA-Lib
```

**Sources:** [setup.py:10](), [pyproject.toml:2]()

### Cython Not Found (Non-Critical)

**Warning:** Cython not available, using pre-compiled C sources.

**Cause:** Cython not installed.

**Effect:** Build uses `_ta_lib.c` instead of `_ta_lib.pyx`. This is normal for source distributions.

**Solution (if Cython needed):**
```bash
pip install Cython
```

**Sources:** [setup.py:71-76](), [setup.py:98]()

### Platform Not Supported

**Error:** `NotImplementedError: <platform>`

**Cause:** Unsupported platform.

**Solution:** Only Unix-like systems (Linux, macOS, BSD) and Windows are supported. For other platforms, manual configuration of include/library paths may be required.

**Sources:** [setup.py:57-58]()

---

# Page: Code Generation

# Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [talib/_func.pxi](talib/_func.pxi)
- [talib/_stream.pxi](talib/_stream.pxi)
- [tools/generate_func.py](tools/generate_func.py)
- [tools/generate_stream.py](tools/generate_stream.py)

</details>



The code generation system automatically produces Cython wrapper code for approximately 200 technical analysis functions by parsing the TA-Lib C library header files. This approach eliminates manual wrapper maintenance and ensures consistency across all indicator functions. The system generates two variants of each function: array-based wrappers for batch processing and streaming wrappers for real-time data analysis.

For information about the build system that invokes code generation, see [Build System](#2.3). For details on the generated output files and their integration, see [Core Components](#2.1).

---

## System Architecture

```mermaid
graph TB
    subgraph "Input Sources"
        HEADER["ta_func.h<br/>C Header File"]
        ABSTRACT["abstract API<br/>Defaults & Docs"]
        ENV["TA_INCLUDE_PATH<br/>Environment Variable"]
    end
    
    subgraph "Generator Scripts"
        GEN_FUNC["tools/generate_func.py"]
        GEN_STREAM["tools/generate_stream.py"]
    end
    
    subgraph "Generation Process"
        LOCATE["Locate Header File"]
        PARSE["Parse Function Signatures"]
        FILTER["Filter Functions"]
        TEMPLATE["Apply Code Templates"]
        VALIDATE["Generate Validation Code"]
    end
    
    subgraph "Generated Output"
        FUNC_PXI["talib/_func.pxi<br/>Array Functions<br/>~10,000 lines"]
        STREAM_PXI["talib/_stream.pxi<br/>Streaming Functions<br/>~5,000 lines"]
    end
    
    subgraph "Build Integration"
        MAKEFILE["Makefile<br/>generate target"]
        CYTHON["Cython Compilation"]
    end
    
    ENV -.configures.-> LOCATE
    HEADER --> LOCATE
    ABSTRACT --> TEMPLATE
    
    LOCATE --> GEN_FUNC
    LOCATE --> GEN_STREAM
    
    GEN_FUNC --> PARSE
    GEN_STREAM --> PARSE
    PARSE --> FILTER
    FILTER --> TEMPLATE
    TEMPLATE --> VALIDATE
    
    VALIDATE --> FUNC_PXI
    VALIDATE --> STREAM_PXI
    
    MAKEFILE --> GEN_FUNC
    MAKEFILE --> GEN_STREAM
    
    FUNC_PXI --> CYTHON
    STREAM_PXI --> CYTHON
```

**Sources:** [tools/generate_func.py:1-437](), [tools/generate_stream.py:1-294](), [Makefile:9-15]()

---

## Generator Components

### Script Organization

The code generation system consists of two parallel generator scripts that share similar logic but produce different function variants:

| Generator Script | Output File | Function Count | Primary Use Case |
|-----------------|-------------|----------------|------------------|
| `generate_func.py` | `_func.pxi` | ~200 functions | Batch array processing with lookback handling |
| `generate_stream.py` | `_stream.pxi` | ~200 functions | Real-time streaming, single-value output |

**Sources:** [tools/generate_func.py:1-10](), [tools/generate_stream.py:1-10]()

### Header File Location

Both generators search for the TA-Lib C header file using a platform-specific path hierarchy:

```mermaid
graph TD
    START["Start Generator"]
    CHECK_ENV{"TA_INCLUDE_PATH<br/>environment variable?"}
    USE_ENV["Use paths from<br/>TA_INCLUDE_PATH"]
    PLATFORM{"Platform?"}
    WIN_PATHS["Windows paths:<br/>c:\ta-lib\c\include<br/>Program Files"]
    UNIX_PATHS["Unix paths:<br/>/usr/include<br/>/usr/local/include<br/>/opt/homebrew/include"]
    SEARCH["Search for<br/>ta-lib/ta_func.h"]
    FOUND{"Header found?"}
    PARSE["Parse header file"]
    ERROR["Exit with error"]
    
    START --> CHECK_ENV
    CHECK_ENV -->|Yes| USE_ENV
    CHECK_ENV -->|No| PLATFORM
    PLATFORM -->|Windows| WIN_PATHS
    PLATFORM -->|Unix/Mac| UNIX_PATHS
    USE_ENV --> SEARCH
    WIN_PATHS --> SEARCH
    UNIX_PATHS --> SEARCH
    SEARCH --> FOUND
    FOUND -->|Yes| PARSE
    FOUND -->|No| ERROR
```

**Sources:** [tools/generate_func.py:12-39](), [tools/generate_stream.py:12-39]()

---

## Function Signature Parsing

### Parsing Logic

The generators extract function signatures from the C header file using a multi-line accumulation strategy:

```mermaid
graph LR
    subgraph "Line Processing"
        READ["Read line from<br/>ta_func.h"]
        CHECK_START{"Starts with<br/>TA_RetCode TA_<br/>or int TA_?"}
        STRIP_API["Strip TA_LIB_API prefix"]
        STRIP_COMMENT["Remove /* */ comments"]
        ACCUMULATE["Add to temporary buffer"]
        CHECK_END{"Empty line?"}
        JOIN["Join buffer lines"]
        NORMALIZE["Normalize whitespace"]
        STORE["Store function signature"]
    end
    
    READ --> STRIP_API
    STRIP_API --> STRIP_COMMENT
    STRIP_COMMENT --> CHECK_START
    CHECK_START -->|Yes| ACCUMULATE
    CHECK_START -->|No| READ
    ACCUMULATE --> CHECK_END
    CHECK_END -->|Yes| JOIN
    CHECK_END -->|No| READ
    JOIN --> NORMALIZE
    NORMALIZE --> STORE
    STORE --> READ
```

**Sources:** [tools/generate_func.py:40-55](), [tools/generate_stream.py:40-55]()

### Function Filtering

After parsing, the generators apply filters to exclude non-indicator functions:

| Filter Rule | Pattern | Purpose |
|------------|---------|---------|
| Skip lookback functions | Contains `'Lookback'` | Lookback functions handled separately |
| Skip float variants | Starts with `'TA_RetCode TA_S_'` | Only use double-precision versions |
| Skip configuration | Starts with `'TA_RetCode TA_Set'` | Configuration functions not wrapped |
| Skip restore | Starts with `'TA_RetCode TA_Restore'` | State restore functions not wrapped |

**Sources:** [tools/generate_func.py:57-62](), [tools/generate_stream.py:57-62](), [tools/generate_func.py:220-221]()

---

## Code Generation Process

### Template Structure for Array Functions

The `generate_func.py` script produces functions with the following structure:

```mermaid
graph TD
    START["Function Start"]
    
    subgraph "Header Generation"
        DECORATOR["@wraparound False<br/>@boundscheck False"]
        SIGNATURE["def FUNCNAME inputs, parameters"]
        DOCSTRING["Docstring with:<br/>- Function signature<br/>- Category<br/>- Input descriptions<br/>- Parameter defaults<br/>- Output names"]
    end
    
    subgraph "Variable Declarations"
        CDEF_VARS["Cython variables:<br/>- length np.npy_intp<br/>- begidx, endidx, lookback int<br/>- retCode TA_RetCode<br/>- output arrays"]
    end
    
    subgraph "Input Validation"
        CHECK_ARRAY["check_array each input<br/>- Verify NPY_DOUBLE<br/>- Verify 1D<br/>- Ensure C-contiguous"]
        CHECK_LENGTH["check_lengthN inputs<br/>- Verify equal lengths<br/>- Return common length"]
        CHECK_BEGIDX["check_begidxN inputs<br/>- Find first non-NaN<br/>- Return start index"]
    end
    
    subgraph "Lookback Calculation"
        CALL_LOOKBACK["Call TA_FUNCNAME_Lookback<br/>with parameters"]
        COMPUTE_LOOKBACK["lookback = begidx + result"]
    end
    
    subgraph "Output Allocation"
        ALLOC_DOUBLE["make_double_array length, lookback<br/>- Pre-fill NaN for lookback period"]
        ALLOC_INT["make_int_array length, lookback<br/>- Pre-fill 0 for lookback period"]
    end
    
    subgraph "TA-Lib Function Call"
        CALL_TA["Call lib.TA_FUNCNAME:<br/>- startIdx=0<br/>- endIdx calculated<br/>- Input pointers + begidx<br/>- Output pointers + lookback<br/>- Parameters"]
        CHECK_SUCCESS["_ta_check_success FUNCNAME, retCode"]
    end
    
    subgraph "Post-Processing"
        ADJUST_INDEX["If INDEX function:<br/>adjust output values<br/>by adding begidx"]
    end
    
    RETURN["Return output arrays<br/>exclude outBegIdx, outNBElement"]
    
    START --> DECORATOR
    DECORATOR --> SIGNATURE
    SIGNATURE --> DOCSTRING
    DOCSTRING --> CDEF_VARS
    CDEF_VARS --> CHECK_ARRAY
    CHECK_ARRAY --> CHECK_LENGTH
    CHECK_LENGTH --> CHECK_BEGIDX
    CHECK_BEGIDX --> CALL_LOOKBACK
    CALL_LOOKBACK --> COMPUTE_LOOKBACK
    COMPUTE_LOOKBACK --> ALLOC_DOUBLE
    ALLOC_DOUBLE --> ALLOC_INT
    ALLOC_INT --> CALL_TA
    CALL_TA --> CHECK_SUCCESS
    CHECK_SUCCESS --> ADJUST_INDEX
    ADJUST_INDEX --> RETURN
```

**Sources:** [tools/generate_func.py:217-435](), [talib/_func.pxi:142-179]()

### Template Structure for Streaming Functions

The `generate_stream.py` script produces simpler functions optimized for single-value processing:

```mermaid
graph TD
    START["Function Start"]
    
    subgraph "Header"
        DECORATOR["@wraparound False<br/>@boundscheck False"]
        SIGNATURE["def stream_FUNCNAME inputs, parameters"]
        DOCSTRING["Docstring<br/>same as array version"]
    end
    
    subgraph "Variable Declarations"
        CDEF_VARS["Cython variables:<br/>- length np.npy_intp<br/>- retCode TA_RetCode<br/>- input data pointers<br/>- scalar output variables"]
    end
    
    subgraph "Input Processing"
        CHECK_ARRAY["check_array each input"]
        GET_POINTERS["Get data pointers<br/>input_data = input.data"]
        CHECK_LENGTH["check_lengthN inputs"]
    end
    
    subgraph "Output Initialization"
        INIT_DOUBLE["outreal = NaN"]
        INIT_INT["outinteger = 0"]
    end
    
    subgraph "TA-Lib Call"
        CALL_STREAMING["Call lib.TA_FUNCNAME:<br/>- startIdx = length-1<br/>- endIdx = length-1<br/>- Input data pointers<br/>- Output variable addresses<br/>- Parameters"]
        CHECK_SUCCESS["_ta_check_success FUNCNAME, retCode"]
    end
    
    RETURN["Return scalar output<br/>single value or tuple"]
    
    START --> DECORATOR
    DECORATOR --> SIGNATURE
    SIGNATURE --> DOCSTRING
    DOCSTRING --> CDEF_VARS
    CDEF_VARS --> CHECK_ARRAY
    CHECK_ARRAY --> GET_POINTERS
    GET_POINTERS --> CHECK_LENGTH
    CHECK_LENGTH --> INIT_DOUBLE
    INIT_DOUBLE --> INIT_INT
    INIT_INT --> CALL_STREAMING
    CALL_STREAMING --> CHECK_SUCCESS
    CHECK_SUCCESS --> RETURN
```

**Sources:** [tools/generate_stream.py:85-293](), [talib/_stream.pxi:9-48]()

---

## Generated Helper Functions

Both output files include validation and utility functions that support the generated wrappers:

### Input Validation Utilities

| Function | Purpose | Return Value |
|----------|---------|--------------|
| `check_array(real)` | Validates array is NPY_DOUBLE, 1D, C-contiguous | Converted array if needed |
| `check_length2(a1, a2)` | Verifies two arrays have same length | Common length |
| `check_length3(a1, a2, a3)` | Verifies three arrays have same length | Common length |
| `check_length4(a1, a2, a3, a4)` | Verifies four arrays have same length | Common length |

**Sources:** [talib/_func.pxi:20-57]()

### NaN Detection Functions

These functions find the first index where all input arrays have non-NaN values:

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `check_begidx1(length, a1)` | Find first non-NaN in single array | Iterate until `val != val` fails |
| `check_begidx2(length, a1, a2)` | Find first non-NaN in two arrays | Check both arrays at each index |
| `check_begidx3(length, a1, a2, a3)` | Find first non-NaN in three arrays | Check all three at each index |
| `check_begidx4(length, a1, a2, a3, a4)` | Find first non-NaN in four arrays | Check all four at each index |

**Sources:** [talib/_func.pxi:59-119]()

### Output Array Allocation

```mermaid
graph LR
    subgraph "make_double_array"
        INPUT_D["Input:<br/>length, lookback"]
        ALLOC_D["Allocate NPY_DOUBLE<br/>array of size length"]
        PREFILL_D["Pre-fill first<br/>lookback elements<br/>with NaN"]
        RETURN_D["Return array"]
        INPUT_D --> ALLOC_D
        ALLOC_D --> PREFILL_D
        PREFILL_D --> RETURN_D
    end
    
    subgraph "make_int_array"
        INPUT_I["Input:<br/>length, lookback"]
        ALLOC_I["Allocate NPY_INT32<br/>array of size length"]
        PREFILL_I["Pre-fill first<br/>lookback elements<br/>with 0"]
        RETURN_I["Return array"]
        INPUT_I --> ALLOC_I
        ALLOC_I --> PREFILL_I
        PREFILL_I --> RETURN_I
    end
```

**Sources:** [talib/_func.pxi:121-139]()

---

## Parameter Handling

### Default Value Extraction

The generators retrieve default parameter values and documentation from the Abstract API:

```mermaid
graph TD
    FUNC_NAME["Function shortname<br/>e.g., 'BBANDS'"]
    ABSTRACT_FUNC["abstract.Function shortname"]
    GET_INFO["func_info = Function.info"]
    EXTRACT["abstract._get_defaults_and_docs<br/>func_info"]
    DEFAULTS["defaults dictionary"]
    DOCS["documentation string"]
    
    FUNC_NAME --> ABSTRACT_FUNC
    ABSTRACT_FUNC --> GET_INFO
    GET_INFO --> EXTRACT
    EXTRACT --> DEFAULTS
    EXTRACT --> DOCS
    
    HANDLE_ERROR["Exception:<br/>Use empty defaults<br/>and docs"]
    EXTRACT -.error.-> HANDLE_ERROR
```

**Sources:** [tools/generate_func.py:230-235](), [tools/generate_stream.py:97-102]()

### Parameter Name Cleanup

Variable names from C are converted to Python-friendly names:

| C Name Pattern | Python Name | Example |
|---------------|-------------|---------|
| `inReal` | `real` | Price/value input |
| `inOpen` | `open` | Open price |
| `optInTimePeriod` | `timeperiod` | Period parameter |
| `optInNbDevUp` | `nbdevup` | Deviation multiplier |
| `optInMAType` | `matype` | Moving average type |

**Sources:** [tools/generate_func.py:209-215](), [tools/generate_stream.py:76-82]()

### Default Value Assignment

```mermaid
graph TD
    PARAM["Optional parameter"]
    TYPE{"Parameter type?"}
    
    DOUBLE["double parameter"]
    HAS_DEFAULT_D{"Default in<br/>defaults dict?"}
    USE_DEFAULT_D["Use defaults value"]
    USE_SENTINEL_D["Use -4e37<br/>TA_REAL_DEFAULT"]
    
    INT["int parameter"]
    HAS_DEFAULT_I{"Default in<br/>defaults dict?"}
    USE_DEFAULT_I["Use defaults value"]
    USE_SENTINEL_I["Use -2**31<br/>TA_INTEGER_DEFAULT"]
    
    MATYPE["TA_MAType parameter"]
    HAS_DEFAULT_M{"matype in<br/>defaults dict?"}
    USE_DEFAULT_M["Use defaults matype"]
    USE_SMA["Use 0<br/>TA_MAType_SMA"]
    
    PARAM --> TYPE
    TYPE -->|double| DOUBLE
    TYPE -->|int| INT
    TYPE -->|TA_MAType| MATYPE
    
    DOUBLE --> HAS_DEFAULT_D
    HAS_DEFAULT_D -->|Yes| USE_DEFAULT_D
    HAS_DEFAULT_D -->|No| USE_SENTINEL_D
    
    INT --> HAS_DEFAULT_I
    HAS_DEFAULT_I -->|Yes| USE_DEFAULT_I
    HAS_DEFAULT_I -->|No| USE_SENTINEL_I
    
    MATYPE --> HAS_DEFAULT_M
    HAS_DEFAULT_M -->|Yes| USE_DEFAULT_M
    HAS_DEFAULT_M -->|No| USE_SMA
```

**Sources:** [tools/generate_func.py:263-279](), [tools/generate_stream.py:130-146]()

---

## Documentation Generation

The generators embed comprehensive documentation in each function's docstring:

```mermaid
graph TD
    START["Generate Documentation"]
    
    SIGNATURE["Function signature line:<br/>FUNCNAME inputs parameters"]
    CATEGORY["Category line:<br/>from C header comments"]
    
    INPUTS_SECTION["Inputs section"]
    PARSE_INPUTS["Parse input names<br/>from function signature"]
    
    PARAMS_SECTION["Parameters section"]
    LIST_PARAMS["List optional parameters<br/>with default values"]
    
    OUTPUTS_SECTION["Outputs section"]
    LIST_OUTPUTS["List output names<br/>exclude outBegIdx, outNBElement"]
    
    DETAILED_DOCS["Detailed description<br/>from Abstract API"]
    CLEAN_DOCS["Clean documentation:<br/>- Remove abstract signature<br/>- Fix typos Substraction<br/>- Replace 'price' with 'real'<br/>- Add 4-space indent"]
    
    COMBINE["Combine all sections<br/>into docstring"]
    
    START --> SIGNATURE
    SIGNATURE --> CATEGORY
    CATEGORY --> INPUTS_SECTION
    INPUTS_SECTION --> PARSE_INPUTS
    PARSE_INPUTS --> PARAMS_SECTION
    PARAMS_SECTION --> LIST_PARAMS
    LIST_PARAMS --> OUTPUTS_SECTION
    OUTPUTS_SECTION --> LIST_OUTPUTS
    LIST_OUTPUTS --> DETAILED_DOCS
    DETAILED_DOCS --> CLEAN_DOCS
    CLEAN_DOCS --> COMBINE
```

**Sources:** [tools/generate_func.py:287-303](), [tools/generate_stream.py:154-168]()

---

## Special Function Handling

### INDEX Functions

Functions that return index values (like `MAXINDEX`, `MININDEX`) require post-processing to adjust output values:

```mermaid
graph TD
    CHECK{"Function contains<br/>'INDEX'?"}
    NORMAL["Standard return:<br/>return output arrays"]
    SPECIAL["INDEX function processing"]
    
    GET_DATA["Get output array data pointer"]
    LOOP["For i in range lookback, length"]
    ADJUST["output_data i += begidx"]
    RETURN["Return adjusted array"]
    
    CHECK -->|No| NORMAL
    CHECK -->|Yes| SPECIAL
    SPECIAL --> GET_DATA
    GET_DATA --> LOOP
    LOOP --> ADJUST
    ADJUST --> RETURN
```

**Sources:** [tools/generate_func.py:405-416]()

---

## Makefile Integration

The build system invokes code generation through Makefile targets:

```mermaid
graph LR
    subgraph "Developer Actions"
        DEV["Developer runs<br/>make generate"]
    end
    
    subgraph "Makefile Targets"
        GENERATE_TARGET["generate target"]
        FUNC_TARGET["talib/_func.pxi target"]
        STREAM_TARGET["talib/_stream.pxi target"]
    end
    
    subgraph "Generator Execution"
        RUN_FUNC["python3 tools/generate_func.py"]
        RUN_STREAM["python3 tools/generate_stream.py"]
    end
    
    subgraph "Output Files"
        FUNC_PXI["talib/_func.pxi"]
        STREAM_PXI["talib/_stream.pxi"]
    end
    
    DEV --> GENERATE_TARGET
    GENERATE_TARGET --> FUNC_TARGET
    GENERATE_TARGET --> STREAM_TARGET
    
    FUNC_TARGET --> RUN_FUNC
    STREAM_TARGET --> RUN_STREAM
    
    RUN_FUNC -->|stdout redirect| FUNC_PXI
    RUN_STREAM -->|stdout redirect| STREAM_PXI
```

The Makefile defines dependency relationships that trigger regeneration when the generator scripts change:

- `talib/_func.pxi` depends on `tools/generate_func.py`
- `talib/_stream.pxi` depends on `tools/generate_stream.py`
- `generate` target depends on both output files

**Sources:** [Makefile:9-15]()

---

## Output Characteristics

### Generated Code Statistics

| Metric | _func.pxi | _stream.pxi |
|--------|-----------|-------------|
| Total lines | ~172,000 | ~86,000 |
| Number of functions | ~200 | ~200 |
| Lines per function | ~860 | ~430 |
| Helper functions | 9 utilities | Uses helpers from _func.pxi |

**Sources:** [talib/_func.pxi:1-200](), [talib/_stream.pxi:1-100]()

### Function Name List

Both generators append a `__TA_FUNCTION_NAMES__` list containing all generated function names:

```python
__TA_FUNCTION_NAMES__ = ["ACCBANDS","ACOS","AD","ADD","ADOSC",...]
```

This list is used by the Abstract API and other introspection tools to discover available functions.

**Sources:** [tools/generate_func.py:436](), [talib/_func.pxi:172428]()

---

## Key Differences: Array vs. Streaming

| Aspect | Array Functions (_func.pxi) | Streaming Functions (_stream.pxi) |
|--------|----------------------------|-----------------------------------|
| **Input handling** | Entire arrays processed | Only last element accessed |
| **NaN detection** | `check_begidxN()` finds first valid | Not applicable |
| **Lookback calculation** | Full lookback + begidx adjustment | Uses full array length |
| **Output allocation** | Arrays with NaN pre-fill | Scalar variables (NaN or 0) |
| **TA-Lib call** | `startIdx=0, endIdx=length-begidx-1` | `startIdx=length-1, endIdx=length-1` |
| **Pointer arithmetic** | `(data)+begidx` for inputs<br/>`(data)+lookback` for outputs | Direct data pointers |
| **Return values** | NumPy arrays | Scalar values or tuples |
| **Typical use** | Historical analysis, backtesting | Real-time indicators, live trading |

**Sources:** [tools/generate_func.py:332-404](), [tools/generate_stream.py:204-276]()

---

## Error Handling

Both generators include error handling for missing header files and function metadata:

```mermaid
graph TD
    SEARCH["Search for ta_func.h"]
    FOUND{"Header found?"}
    CONTINUE["Continue parsing"]
    ERROR_EXIT["Print error message<br/>Exit with status 1"]
    
    PARSE["Parse function"]
    EXTRACT{"Extract defaults<br/>from Abstract API?"}
    USE_DEFAULTS["Use default values<br/>and documentation"]
    FALLBACK["Print warning to stderr<br/>Use empty defaults"]
    
    SEARCH --> FOUND
    FOUND -->|Yes| CONTINUE
    FOUND -->|No| ERROR_EXIT
    
    CONTINUE --> PARSE
    PARSE --> EXTRACT
    EXTRACT -->|Success| USE_DEFAULTS
    EXTRACT -->|Exception| FALLBACK
```

**Sources:** [tools/generate_func.py:31-39](), [tools/generate_func.py:230-235]()

---

## Performance Optimizations

The generated Cython code includes optimization directives:

| Directive | Effect | Location |
|-----------|--------|----------|
| `@wraparound(False)` | Disables negative indexing checks | All functions |
| `@boundscheck(False)` | Disables array bounds checking | All functions |
| C-contiguous arrays | Ensures optimal memory layout | Input validation |
| Direct pointer arithmetic | Avoids Python indexing overhead | TA-Lib function calls |
| Stack-allocated variables | Minimizes heap allocations | Cython `cdef` declarations |

**Sources:** [talib/_func.pxi:142-143](), [tools/generate_func.py:237-238]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.github/workflows/wheels.yml](.github/workflows/wheels.yml)
- [LICENSE](LICENSE)
- [Makefile](Makefile)
- [README.md](README.md)
- [tools/build_talib_linux.sh](tools/build_talib_linux.sh)
- [tools/build_talib_macos.sh](tools/build_talib_macos.sh)
- [tools/build_talib_windows.cmd](tools/build_talib_windows.cmd)

</details>



## Purpose

This document describes the continuous integration and continuous delivery (CI/CD) infrastructure that automates building, testing, and distributing the TA-Lib Python wrapper across multiple platforms and Python versions. The CI/CD system uses GitHub Actions to build self-contained binary wheels that bundle the TA-Lib C library, eliminating the need for users to manually install dependencies.

For information about the build system configuration used during development, see [Build System](#2.3). For details about the testing infrastructure, see [Testing](#5.2).

## Overview

The CI/CD pipeline consists of two primary GitHub Actions workflows:

- **`wheels.yml`** - Builds binary wheels for 7 platform/architecture combinations
- **`tests.yml`** - Runs test suite across Python 3.9-3.14 on Linux

The wheel building workflow produces self-contained packages by downloading TA-Lib C library source (v0.6.4), compiling it for each platform, then building Python wheels with `cibuildwheel`. The resulting wheels are repaired using platform-specific tools (`auditwheel`, `delocate`) to bundle shared libraries, making them installable without external dependencies.

**Sources:** [.github/workflows/wheels.yml:1-250](), [.github/workflows/tests.yml:1-50](), [README.md:145-174]()

## Workflow Architecture

The following diagram shows the relationship between workflows, their triggers, and artifacts:

```mermaid
graph TB
    subgraph "Triggers"
        TAG["Git Tag Push<br/>pattern: v*.*.*"]
        MANUAL["workflow_dispatch<br/>Manual Trigger"]
        PR["Pull Request<br/>to master"]
        PUSH_MASTER["Push to master"]
    end
    
    subgraph "GitHub Actions Workflows"
        WHEELS["wheels.yml<br/>Binary Wheel Builder"]
        TESTS["tests.yml<br/>Test Suite Runner"]
    end
    
    subgraph "Outputs"
        ARTIFACTS["GitHub Artifacts<br/>*.whl files"]
        PYPI["PyPI Distribution"]
        GITHUB_REL["GitHub Releases"]
        TEST_RESULTS["Test Results<br/>pytest output"]
    end
    
    TAG --> WHEELS
    MANUAL --> WHEELS
    PR --> TESTS
    PUSH_MASTER --> TESTS
    
    WHEELS --> ARTIFACTS
    ARTIFACTS --> PYPI
    ARTIFACTS --> GITHUB_REL
    TESTS --> TEST_RESULTS
```

**Sources:** [.github/workflows/wheels.yml:3-8](), [.github/workflows/tests.yml:3-8]()

## Platform Build Matrix

The `wheels.yml` workflow defines seven separate jobs, each targeting a specific platform and architecture combination:

| Job Name | OS Runner | Architecture | Container Images |
|----------|-----------|--------------|------------------|
| `build_linux_x86_64` | `ubuntu-24.04` | `x86_64` | `manylinux_2_28`, `musllinux_1_2` |
| `build_linux_arm64` | `ubuntu-24.04-arm` | `aarch64` | `manylinux_2_28`, `musllinux_1_2` |
| `build_windows_amd64` | `windows-2022` | `AMD64` | N/A |
| `build_windows_x86` | `windows-2022` | `x86` | N/A |
| `build_windows_arm64` | `windows-11-arm` | `ARM64` | N/A |
| `build_macos_x86_64` | `macos-13` | `x86_64` | N/A |
| `build_macos_arm64` | `macos-14` | `arm64` | N/A |

Each job produces wheels for Python versions 3.9, 3.10, 3.11, 3.12, and 3.13 (PyPy and free-threaded builds are skipped via `CIBW_SKIP`).

**Sources:** [.github/workflows/wheels.yml:18-249](), [README.md:150-170]()

## Global Configuration

The workflow defines global environment variables that apply to all jobs:

```yaml
TALIB_C_VER: 0.6.4
PIP_NO_VERIFY: 0
PIP_VERBOSE: 1
CIBW_BEFORE_BUILD: pip install -U setuptools Cython wheel meson-python ninja && pip install -U numpy
CIBW_TEST_REQUIRES: pytest pandas maturin polars
CIBW_SKIP: "pp* cp313t* cp314t*"
```

- `TALIB_C_VER` controls which version of TA-Lib C library to download
- `CIBW_BEFORE_BUILD` installs build dependencies in each Python environment
- `CIBW_TEST_REQUIRES` specifies test dependencies
- `CIBW_SKIP` excludes PyPy (`pp*`) and free-threaded builds (`cp313t*`, `cp314t*`)

**Sources:** [.github/workflows/wheels.yml:9-15]()

## Build Process Pipeline

The following diagram shows the complete build process for a single platform:

```mermaid
graph TD
    START["actions/checkout@v4<br/>Clone Repository"]
    
    subgraph "TA-Lib C Library Preparation"
        DOWNLOAD["Download TA-Lib Source<br/>v0.6.4 from GitHub"]
        EXTRACT["Extract Archive<br/>unzip/tar"]
        COPY_HEADERS["Copy Headers<br/>include/*.h → include/ta-lib/"]
        CMAKE_CONFIG["cmake Configuration<br/>CMAKE_BUILD_TYPE=Release"]
        COMPILE_C["Compile TA-Lib C<br/>make or nmake"]
        INSTALL_C["Install to Prefix<br/>ta-lib-install/"]
    end
    
    subgraph "Python Wheel Building"
        CIBW_SETUP["cibuildwheel Setup<br/>Create Python Environments"]
        INSTALL_DEPS["Install Dependencies<br/>CIBW_BEFORE_BUILD"]
        SET_ENV["Set Environment Variables<br/>TA_LIBRARY_PATH<br/>TA_INCLUDE_PATH"]
        BUILD_CYTHON["Compile Cython Extension<br/>setup.py build_ext"]
        CREATE_WHEEL["Create Wheel<br/>bdist_wheel"]
    end
    
    subgraph "Wheel Repair"
        REPAIR["Platform-Specific Repair<br/>auditwheel (Linux)<br/>delocate (macOS)"]
        BUNDLE["Bundle Shared Libraries<br/>libta-lib.so/dylib"]
    end
    
    subgraph "Testing"
        PYTEST["Run pytest<br/>CIBW_TEST_COMMAND"]
        VALIDATE["Validate Imports<br/>Import talib modules"]
    end
    
    UPLOAD["actions/upload-artifact@v4<br/>Upload Wheels"]
    
    START --> DOWNLOAD
    DOWNLOAD --> EXTRACT
    EXTRACT --> COPY_HEADERS
    COPY_HEADERS --> CMAKE_CONFIG
    CMAKE_CONFIG --> COMPILE_C
    COMPILE_C --> INSTALL_C
    
    INSTALL_C --> CIBW_SETUP
    CIBW_SETUP --> INSTALL_DEPS
    INSTALL_DEPS --> SET_ENV
    SET_ENV --> BUILD_CYTHON
    BUILD_CYTHON --> CREATE_WHEEL
    
    CREATE_WHEEL --> REPAIR
    REPAIR --> BUNDLE
    
    BUNDLE --> PYTEST
    PYTEST --> VALIDATE
    
    VALIDATE --> UPLOAD
```

**Sources:** [.github/workflows/wheels.yml:24-249](), [tools/build_talib_linux.sh:1-54](), [tools/build_talib_macos.sh:1-54](), [tools/build_talib_windows.cmd:1-39]()

## Linux Builds

Linux builds use the `pypa/cibuildwheel@v3.2.1` action with specific manylinux and musllinux container images:

### Build Script Execution

The `CIBW_BEFORE_ALL` step executes [`tools/build_talib_linux.sh`]():

1. Downloads `ta-lib-${TALIB_C_VER}.zip` from GitHub releases
2. Extracts archive using `unzip -q`
3. Copies headers to `include/ta-lib/` directory
4. Creates `_build` directory for CMake out-of-source build
5. Runs `cmake` with `CMAKE_INSTALL_PREFIX=../../ta-lib-install`
6. Executes `make` and `make install`

### Environment Configuration

Key environment variables for Linux builds:

```yaml
CIBW_MANYLINUX_X86_64_IMAGE: manylinux_2_28
CIBW_MUSLLINUX_X86_64_IMAGE: musllinux_1_2
CIBW_ENVIRONMENT_LINUX: >
  TA_LIBRARY_PATH="ta-lib-install/lib"
  TA_INCLUDE_PATH="ta-lib-install/include"
  PIP_NO_BUILD_ISOLATION=false
```

### Wheel Repair

The `CIBW_REPAIR_WHEEL_COMMAND_LINUX` uses `auditwheel`:

```bash
export LD_LIBRARY_PATH="/project/ta-lib-install/lib:$LD_LIBRARY_PATH"
auditwheel repair -w {dest_dir} {wheel}
```

This command analyzes the wheel's shared library dependencies and bundles external libraries (like `libta-lib.so`) into the wheel's internal directory structure, making it portable across different Linux distributions.

**Sources:** [.github/workflows/wheels.yml:18-85](), [tools/build_talib_linux.sh:1-54]()

## Windows Builds

Windows builds require MSVC compiler setup and use different build scripts for each architecture:

### MSVC Environment Setup

Each Windows job uses `ilammy/msvc-dev-cmd@v1` to configure the Microsoft Visual C++ compiler:

- AMD64: `arch: amd64`
- x86: `arch: amd64_x86` (cross-compile from 64-bit host)
- ARM64: `arch: arm64`

### Build Script Execution

The [`tools/build_talib_windows.cmd`]() batch script:

1. Downloads `ta-lib-%TALIB_C_VER%.zip` using `curl`
2. Extracts using `tar -xzvf`
3. Copies headers to `include\ta-lib` directory
4. Creates `_build` directory
5. Runs `cmake.exe` with NMake Makefiles generator
6. Executes `nmake.exe /nologo all`
7. Copies `ta-lib-static.lib` to `ta-lib.lib`

### Environment Configuration

```yaml
CIBW_ENVIRONMENT_WINDOWS: >
  TA_LIBRARY_PATH="ta-lib-$TALIB_C_VER\\_build;$LIB"
  TA_INCLUDE_PATH="ta-lib-$TALIB_C_VER\\include;$INCLUDE"
  PIP_NO_BUILD_ISOLATION=false
```

Note: Windows wheels do not require repair since the library is statically linked.

**Sources:** [.github/workflows/wheels.yml:86-187](), [tools/build_talib_windows.cmd:1-39]()

## macOS Builds

macOS builds support both Intel (x86_64) and Apple Silicon (arm64) architectures:

### Runner Selection

- x86_64: `macos-13` (Intel-based runner)
- arm64: `macos-14` (Apple Silicon runner)

### Build Script Execution

The [`tools/build_talib_macos.sh`]() follows the same pattern as Linux:

1. Downloads and extracts TA-Lib source
2. Copies headers to `include/ta-lib/`
3. Uses CMake with Unix Makefiles generator
4. Compiles and installs to `ta-lib-install/`

### Wheel Repair with delocate

The `CIBW_REPAIR_WHEEL_COMMAND_MACOS` uses `delocate-wheel`:

```bash
export MACOSX_DEPLOYMENT_TARGET=13.7  # or 14.0 for arm64
export DYLD_LIBRARY_PATH="/Users/runner/work/${{ github.event.repository.name }}/${{ github.event.repository.name }}/ta-lib-install/lib:$DYLD_LIBRARY_PATH"
delocate-wheel --require-archs {delocate_archs} -w {dest_dir} -v {wheel}
```

The `delocate-wheel` tool:
- Analyzes dynamic library dependencies
- Copies `libta-lib.dylib` into the wheel
- Updates library paths using `@loader_path`
- Validates architecture requirements

**Sources:** [.github/workflows/wheels.yml:188-249](), [tools/build_talib_macos.sh:1-54]()

## Testing Integration

Each platform build includes automated testing via `CIBW_TEST_COMMAND`:

```yaml
CIBW_TEST_COMMAND: >
  cd .. &&
  pytest -k "not RSI and not threading" {project}/tests
```

### Test Exclusions

The `-k "not RSI and not threading"` filter excludes:
- `RSI` tests: Known to have minor floating-point differences across platforms
- `threading` tests: May be unreliable in CI environments

### Test Skips by Platform

| Platform | Skip Pattern | Reason |
|----------|--------------|--------|
| Linux musllinux | `cp*-musllinux*` | Different C library behavior |
| Windows | `cp*` | All tests skipped (static linking validation) |

### Test Dependencies

Tests require packages specified in `CIBW_TEST_REQUIRES`:
- `pytest` - Test framework
- `pandas` - DataFrame support testing
- `maturin` - Build dependency
- `polars` - DataFrame support testing

**Sources:** [.github/workflows/wheels.yml:14-15](), [.github/workflows/wheels.yml:34-37](), [.github/workflows/wheels.yml:105-108]()

## Tests Workflow

The `tests.yml` workflow provides continuous testing on pull requests and master branch pushes:

### Matrix Strategy

Tests run across Python versions:
```yaml
python-version: ["3.9", "3.10", "3.11", "3.12", "3.13", "3.14"]
```

### Build Steps

1. **Checkout**: `actions/checkout@v3`
2. **Python Setup**: `actions/setup-python@v4` with `allow-prereleases: true`
3. **Install Dependencies**: 
   - `requirements_test.txt` (pytest, pandas, polars)
   - `flake8` for linting
   - TA-Lib C library via `tools/build_talib_linux.sh`
4. **Build Extension**: `python setup.py build_ext --inplace`
5. **Lint**: `flake8 talib --count --select=E9,F63,F7,F82`
6. **Test**: `PYTHONPATH=. pytest`

### Environment Variables

```bash
TA_INCLUDE_PATH: "ta-lib-install/include"
TA_LIBRARY_PATH: "ta-lib-install/lib"
LD_LIBRARY_PATH: "ta-lib-install/lib"
```

The `LD_LIBRARY_PATH` is critical at test runtime to locate `libta-lib.so`.

**Sources:** [.github/workflows/tests.yml:1-50]()

## Artifact Management

The following diagram shows how artifacts flow through the CI/CD system:

```mermaid
graph LR
    subgraph "Build Jobs"
        L_X64["build_linux_x86_64"]
        L_ARM["build_linux_arm64"]
        W_AMD["build_windows_amd64"]
        W_X86["build_windows_x86"]
        W_ARM["build_windows_arm64"]
        M_X64["build_macos_x86_64"]
        M_ARM["build_macos_arm64"]
    end
    
    subgraph "Artifact Names"
        A1["ta_lib-${{github.ref_name}}-linux_x86_64"]
        A2["ta_lib-${{github.ref_name}}-linux_arm64"]
        A3["ta_lib-${{github.ref_name}}-win_amd64"]
        A4["ta_lib-${{github.ref_name}}-win32"]
        A5["ta_lib-${{github.ref_name}}-win_arm64"]
        A6["ta_lib-${{github.ref_name}}-macos_x86_64"]
        A7["ta_lib-${{github.ref_name}}-macos_arm64"]
    end
    
    subgraph "Distribution"
        ARTIFACTS["GitHub Artifacts<br/>90-day retention"]
        RELEASE["GitHub Release<br/>Permanent storage"]
        PYPI_DIST["PyPI<br/>pip install TA-Lib"]
    end
    
    L_X64 --> A1
    L_ARM --> A2
    W_AMD --> A3
    W_X86 --> A4
    W_ARM --> A5
    M_X64 --> A6
    M_ARM --> A7
    
    A1 --> ARTIFACTS
    A2 --> ARTIFACTS
    A3 --> ARTIFACTS
    A4 --> ARTIFACTS
    A5 --> ARTIFACTS
    A6 --> ARTIFACTS
    A7 --> ARTIFACTS
    
    ARTIFACTS --> RELEASE
    ARTIFACTS --> PYPI_DIST
```

### Upload Configuration

Each job uses `actions/upload-artifact@v4`:

```yaml
- name: Upload wheels
  uses: actions/upload-artifact@v4
  with:
    path: ./wheelhouse/*.whl
    name: "ta_lib-${{ github.ref_name }}-linux_x86_64"
```

The `github.ref_name` variable contains the tag name (e.g., `v0.6.9`), making artifacts version-specific.

**Sources:** [.github/workflows/wheels.yml:47-51](), [.github/workflows/wheels.yml:81-85](), [.github/workflows/wheels.yml:115-119]()

## Cibuildwheel Configuration

The workflow uses `pypa/cibuildwheel@v3.2.1`, which internally:

1. Creates isolated Python environments for each target version
2. Installs build dependencies via `CIBW_BEFORE_BUILD`
3. Runs `python -m build --wheel` (controlled by `CIBW_BUILD_FRONTEND: build`)
4. Executes tests in the built environment
5. Repairs wheels for portability
6. Copies repaired wheels to `./wheelhouse/`

### Build Frontend Selection

```yaml
CIBW_BUILD_FRONTEND: build
```

This uses the `build` package instead of `pip wheel`, providing better isolation and standards compliance.

### Build Isolation Control

```yaml
PIP_NO_BUILD_ISOLATION=false
```

Build isolation is explicitly enabled to ensure reproducible builds with correct dependency versions.

**Sources:** [.github/workflows/wheels.yml:28](), [.github/workflows/wheels.yml:39](), [.github/workflows/wheels.yml:43]()

## Development Workflow Integration

The `Makefile` provides targets that align with CI processes:

### Build Target

```makefile
build:
	python3 -m pip install --use-pep517 -e .
```

Installs the package in editable mode, similar to CI build process.

### Test Target

```makefile
test: build
	pytest tests/
```

Runs the same pytest suite as CI workflows.

### Generate Target

```makefile
generate: talib/_func.pxi talib/_stream.pxi

talib/_func.pxi: tools/generate_func.py
	python3 tools/generate_func.py > talib/_func.pxi

talib/_stream.pxi: tools/generate_stream.py
	python3 tools/generate_stream.py > talib/_stream.pxi
```

Regenerates Cython code from TA-Lib headers, ensuring generated files are up-to-date before CI builds.

**Sources:** [Makefile:1-34]()

## Trigger Conditions

The workflows activate under different conditions:

### Wheels Workflow Triggers

```yaml
on:
  push:
    tags:
      - "v*"
  workflow_dispatch:
```

- **Tag Push**: Automatically triggers on version tags matching `v*.*.*` pattern
- **Manual Dispatch**: Allows manual workflow execution from GitHub UI

### Tests Workflow Triggers

```yaml
on:
  push:
    branches: [ master ]
  pull_request:
    branches: [ master ]
```

- **Push to master**: Runs on direct commits
- **Pull requests**: Validates changes before merge

**Sources:** [.github/workflows/wheels.yml:3-7](), [.github/workflows/tests.yml:3-7]()

## Version Pinning

The CI system uses specific version pins for reproducibility:

| Tool | Version | Purpose |
|------|---------|---------|
| TA-Lib C Library | `0.6.4` | Native library version |
| cibuildwheel | `v3.2.1` | Wheel building orchestration |
| actions/checkout | `v4` | Repository checkout |
| actions/upload-artifact | `v4` | Artifact management |
| actions/setup-python | `v4` | Python environment setup |
| ilammy/msvc-dev-cmd | `v1` | MSVC compiler setup |

The TA-Lib C library version is configurable via the `TALIB_C_VER` environment variable, allowing updates without workflow modifications.

**Sources:** [.github/workflows/wheels.yml:10](), [.github/workflows/wheels.yml:28](), [tools/build_talib_linux.sh:3]()

## Platform-Specific Considerations

### Linux Container Images

Linux builds use specific container images for ABI compatibility:

- **manylinux_2_28**: Based on AlmaLinux 8, glibc 2.28
- **musllinux_1_2**: Alpine Linux with musl libc 1.2

These containers ensure wheels work across different Linux distributions.

### Windows Architecture Cross-Compilation

The x86 build uses `amd64_x86` architecture setting, enabling cross-compilation from 64-bit Windows runners to 32-bit targets. This is more efficient than maintaining separate 32-bit runners.

### macOS Deployment Targets

Different deployment targets ensure compatibility:

- x86_64: `MACOSX_DEPLOYMENT_TARGET=13.7`
- arm64: `MACOSX_DEPLOYMENT_TARGET=14.0`

These match the runner OS versions and ensure wheels work on older macOS versions.

**Sources:** [.github/workflows/wheels.yml:32-33](), [.github/workflows/wheels.yml:130-132](), [.github/workflows/wheels.yml:211](), [.github/workflows/wheels.yml:242]()

---

# Page: APIs

# APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [setup.py](setup.py)
- [talib/__init__.py](talib/__init__.py)
- [talib/abstract.py](talib/abstract.py)
- [tests/test_stream.py](tests/test_stream.py)

</details>



This document provides an overview of the three API interfaces provided by TA-Lib Python wrapper for accessing technical analysis indicators. Each API serves different use cases: the Function API for direct function calls, the Abstract API for dynamic indicator instantiation, and the Streaming API for real-time incremental calculations.

For detailed information about specific APIs, see:
- Function API direct calls: [3.1](#3.1)
- Abstract API dynamic functions: [3.2](#3.2)
- Streaming API incremental calculations: [3.3](#3.3)
- pandas/polars data structure support: [3.4](#3.4)

## API Architecture

The TA-Lib Python wrapper exposes three distinct API interfaces, all of which delegate to the same underlying Cython layer that calls the TA-Lib C library. The wrapper layer in `talib/__init__.py` provides transparent support for pandas and polars data structures across all APIs.

```mermaid
graph TB
    subgraph "User_Code"
        APP["Application Code"]
    end
    
    subgraph "API_Interfaces"
        FUNC["Function API<br/>talib.SMA(close)"]
        ABS["Abstract API<br/>abstract.Function('SMA')"]
        STREAM["Streaming API<br/>stream.SMA(close)"]
    end
    
    subgraph "Wrapper_Layer"
        WRAPPER["_wrapper function<br/>talib/__init__.py:40-104"]
        TYPE_DETECT["Type Detection<br/>pandas/polars/numpy"]
        CONVERT["Conversion Pipeline<br/>to_numpy() + astype(float)"]
        RESTORE["Result Restoration<br/>preserve index/type"]
    end
    
    subgraph "Cython_Layer"
        FUNC_PXI["_func.pxi<br/>200+ indicator functions"]
        STREAM_PXI["_stream.pxi<br/>streaming implementations"]
        ABS_PXI["_abstract.pxi<br/>Function class"]
    end
    
    subgraph "Native_Layer"
        TALIB_C["TA-Lib C Library<br/>libta-lib"]
    end
    
    APP --> FUNC
    APP --> ABS
    APP --> STREAM
    
    FUNC --> WRAPPER
    ABS --> WRAPPER
    STREAM --> WRAPPER
    
    WRAPPER --> TYPE_DETECT
    TYPE_DETECT --> CONVERT
    CONVERT --> FUNC_PXI
    CONVERT --> STREAM_PXI
    CONVERT --> ABS_PXI
    
    FUNC_PXI --> TALIB_C
    STREAM_PXI --> TALIB_C
    ABS_PXI --> TALIB_C
    
    TALIB_C --> RESTORE
    RESTORE --> APP
```

**Sources**: [talib/__init__.py:1-348](), [README.md:397-548]()

## Function API

The Function API provides direct access to technical indicators through top-level functions imported from the `talib` module. This is the most commonly used API and offers the simplest interface.

```python
import talib

# Direct function calls
output = talib.SMA(close, timeperiod=30)
upper, middle, lower = talib.BBANDS(close, timeperiod=20)
macd, signal, hist = talib.MACD(close)
```

Key characteristics:
- Functions are directly importable: `from talib import SMA, MACD`
- Each function corresponds to a TA-Lib C function
- Parameters have default values (e.g., `timeperiod=30` for SMA)
- Outputs include a "lookback" period filled with `NaN` values
- Supports `numpy.ndarray`, `pandas.Series`, and `polars.Series` inputs

The Function API is implemented through code generation. The [tools/generate_func.py]() script parses the TA-Lib C headers and generates Cython wrapper functions in `_func.pxi`, which are then imported and wrapped by the [talib/__init__.py:122-126]() module.

For detailed documentation, see [3.1](#3.1).

**Sources**: [README.md:397-437](), [talib/__init__.py:109-127]()

## Abstract API

The Abstract API provides a flexible, object-oriented interface for working with indicators dynamically. It is particularly useful when the indicator function needs to be determined at runtime or when working with DataFrame inputs.

```python
from talib import abstract

# Instantiate by name
sma = abstract.Function('SMA')
output = sma(inputs, timeperiod=30)

# Or use direct import
from talib.abstract import SMA
output = SMA(inputs, timeperiod=30, price='close')
```

Key characteristics:
- Dynamic function instantiation by name: `abstract.Function('SMA')`
- Accepts `dict` of arrays or `pandas.DataFrame`/`polars.DataFrame`
- Returns output with named columns when given DataFrame input
- Provides metadata through `.info` property
- Supports parameter introspection via `.input_names`, `.output_names`, `.parameters`

The Abstract API is implemented in [talib/abstract.py]() and delegates to the `Function` class defined in [_abstract.pxi](). The [abstract.py:13-20]() file maps function names to their implementations using the `_func_obj_mapping` dictionary.

For detailed documentation, see [3.2](#3.2).

**Sources**: [README.md:468-525](), [talib/abstract.py:1-28]()

## Streaming API

The Streaming API is designed for real-time applications that need to compute only the latest indicator value from streaming data. This is more efficient than recalculating the entire indicator array when only the most recent value is needed.

```python
from talib import stream

# Calculate only the latest value
latest_sma = stream.SMA(close)
latest_rsi = stream.RSI(close, timeperiod=14)

# Equivalent to the last value from Function API
output = talib.SMA(close)
assert output[-1] == stream.SMA(close)
```

Key characteristics:
- Returns a single scalar value (the latest indicator value)
- More efficient for real-time/streaming data processing
- Same function signatures as Function API
- Supports `numpy.ndarray`, `pandas.Series`, and `polars.Series`
- Uses internal state optimization for performance

The Streaming API is implemented through generated code in `_stream.pxi`, created by [tools/generate_stream.py](). Functions are imported and wrapped in [talib/__init__.py:128-133]() with the `stream_` prefix.

For detailed documentation, see [3.3](#3.3).

**Sources**: [README.md:527-548](), [talib/__init__.py:128-133](), [tests/test_stream.py:1-67]()

## Data Structure Integration

All three APIs support multiple input data structures through the `_wrapper` function, providing transparent conversion and index preservation.

```mermaid
graph LR
    subgraph "Input_Types"
        NPY["numpy.ndarray"]
        PD_S["pandas.Series"]
        PL_S["polars.Series"]
    end
    
    subgraph "Wrapper_Processing"
        DETECT["Type Detection<br/>isinstance checks"]
        TO_NUMPY["to_numpy() conversion"]
        ASTYPE["astype(float) cast"]
        STORE_INDEX["Store pandas index"]
    end
    
    subgraph "Core_Processing"
        CYTHON["Cython Functions<br/>_func.pxi / _stream.pxi"]
    end
    
    subgraph "Output_Types"
        NPY_OUT["numpy.ndarray"]
        PD_OUT["pandas.Series<br/>with index"]
        PL_OUT["polars.Series"]
    end
    
    NPY --> DETECT
    PD_S --> DETECT
    PL_S --> DETECT
    
    DETECT --> TO_NUMPY
    TO_NUMPY --> ASTYPE
    ASTYPE --> STORE_INDEX
    
    STORE_INDEX --> CYTHON
    
    CYTHON --> NPY_OUT
    CYTHON --> PD_OUT
    CYTHON --> PL_OUT
    
    NPY -.maintains type.-> NPY_OUT
    PD_S -.maintains type & index.-> PD_OUT
    PL_S -.maintains type.-> PL_OUT
```

**Sources**: [talib/__init__.py:40-106]()

The wrapper implementation is located at [talib/__init__.py:40-104]() and performs the following operations:

1. **Type Detection**: Checks if inputs are `pandas.Series` or `polars.Series` using `isinstance()` checks [talib/__init__.py:44-54]()
2. **Conversion to NumPy**: Calls `.to_numpy().astype(float)` for pandas/polars inputs [talib/__init__.py:61-74]()
3. **Index Preservation**: Stores the pandas index from the first Series found [talib/__init__.py:67-69]()
4. **Result Conversion**: Converts output back to the original type, attaching the index for pandas [talib/__init__.py:89-99]()

The wrapper is applied to all functions at import time [talib/__init__.py:123-133](), making the type conversion transparent to users.

For detailed information about data format support, see [3.4](#3.4).

**Sources**: [talib/__init__.py:1-106](), [README.md:407-409]()

## Comparison of APIs

The following table summarizes the key differences between the three APIs:

| Feature | Function API | Abstract API | Streaming API |
|---------|-------------|--------------|---------------|
| **Import** | `import talib` | `from talib import abstract` | `from talib import stream` |
| **Usage** | `talib.SMA(close)` | `abstract.Function('SMA')(inputs)` | `stream.SMA(close)` |
| **Input Format** | Single arrays or Series | Dict or DataFrame | Single arrays or Series |
| **Output Format** | Arrays with NaN lookback | Arrays or DataFrame | Single scalar value |
| **Use Case** | General indicator calculation | Dynamic/DataFrame-based workflows | Real-time streaming data |
| **Performance** | Full array calculation | Full array calculation | Optimized for latest value |
| **Metadata Access** | No | Yes (`.info`, `.parameters`) | No |
| **Implementation** | `_func.pxi` | `_abstract.pxi` | `_stream.pxi` |

**Sources**: [README.md:397-548]()

## Implementation Details

All three APIs are exposed through the `talib/__init__.py` module, which coordinates imports and applies the wrapper function:

```mermaid
graph TB
    subgraph "Import_Process"
        INIT["talib/__init__.py"]
        IMPORT_FUNC["Import __TA_FUNCTION_NAMES__<br/>from _ta_lib"]
        IMPORT_STREAM["Import stream functions"]
        WRAP["Apply _wrapper to all functions"]
        REGISTER["Register in globals()"]
    end
    
    subgraph "Generated_Code"
        FUNC_PXI["_func.pxi<br/>Generated by generate_func.py"]
        STREAM_PXI["_stream.pxi<br/>Generated by generate_stream.py"]
    end
    
    subgraph "Static_Code"
        ABS_PXI["_abstract.pxi<br/>Function class implementation"]
        COMMON_PXI["_common.pxi<br/>Utilities and validation"]
    end
    
    subgraph "Compiled_Module"
        TA_LIB["_ta_lib module<br/>Compiled Cython extension"]
    end
    
    INIT --> IMPORT_FUNC
    IMPORT_FUNC --> IMPORT_STREAM
    IMPORT_STREAM --> WRAP
    WRAP --> REGISTER
    
    FUNC_PXI --> TA_LIB
    STREAM_PXI --> TA_LIB
    ABS_PXI --> TA_LIB
    COMMON_PXI --> TA_LIB
    
    TA_LIB --> IMPORT_FUNC
```

**Sources**: [talib/__init__.py:109-134]()

Key implementation points:

1. **Function Names**: The list of all ~200 function names is defined in `__TA_FUNCTION_NAMES__` in the compiled `_ta_lib` module [talib/__init__.py:115]()

2. **Wrapper Application**: The wrapper is applied to each function at module import time [talib/__init__.py:122-126]() and [talib/__init__.py:128-133]()

3. **Global Registration**: Wrapped functions are registered in the module's global namespace, making them available as `talib.SMA`, `stream.SMA`, etc. [talib/__init__.py:126, 133]()

4. **Function Groups**: Functions are organized into groups (Momentum, Overlap Studies, etc.) in the `__function_groups__` dictionary [talib/__init__.py:147-329]()

5. **Initialization**: The TA-Lib C library is initialized on module import with `_ta_initialize()` and shut down on process exit via `atexit.register(_ta_shutdown)` [talib/__init__.py:144-145]()

**Sources**: [talib/__init__.py:109-145]()

## Configuration and Global Settings

The TA-Lib library maintains global configuration that affects all three APIs:

| Function | Purpose | Module |
|----------|---------|--------|
| `set_unstable_period(func, period)` | Set unstable period for specific function | `talib` |
| `get_unstable_period(func)` | Get unstable period for specific function | `talib` |
| `set_compatibility(value)` | Set compatibility mode | `talib` |
| `get_compatibility()` | Get compatibility mode | `talib` |
| `MA_Type` | Enumeration of moving average types | `talib` |

These functions are imported from the compiled `_ta_lib` module and re-exported by [talib/__init__.py:109-116](). They affect the behavior of indicator calculations across all three APIs.

**Sources**: [talib/__init__.py:109-116](), [README.md:428-431]()

---

# Page: Function API

# Function API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [talib/_func.pxi](talib/_func.pxi)
- [talib/_stream.pxi](talib/_stream.pxi)
- [tests/test_abstract.py](tests/test_abstract.py)
- [tests/test_func.py](tests/test_func.py)
- [tests/test_pandas.py](tests/test_pandas.py)
- [tests/test_polars.py](tests/test_polars.py)

</details>



## Purpose and Scope

The Function API provides direct access to technical analysis indicators through simple function calls. This is the primary interface for computing indicators on numpy arrays, with automatic support for pandas Series and polars Series. Functions are called directly by name (e.g., `talib.SMA`, `talib.MACD`) and return computed indicator values with appropriate handling of lookback periods and NaN values.

For dynamic function instantiation and metadata access, see [Abstract API](#3.2). For incremental calculations on streaming data, see [Streaming API](#3.3). For details on pandas and polars integration, see [Data Format Support](#3.4).

## Function Call Pattern

All functions in the Function API follow a consistent calling pattern:

```python
import numpy as np
import talib

# Single input, single output
close = np.random.random(100)
output = talib.SMA(close, timeperiod=20)

# Multiple inputs, single output
high = np.random.random(100)
low = np.random.random(100)
atr = talib.ATR(high, low, close, timeperiod=14)

# Single input, multiple outputs
upperband, middleband, lowerband = talib.BBANDS(close, timeperiod=20)
```

Functions are accessed directly from the `talib` module namespace and can also be imported from `talib.func`. Each function is defined in [talib/_func.pxi]() as a generated Cython wrapper around the corresponding TA-Lib C function.

```mermaid
graph TD
    USER["User Code<br/>talib.SMA(close, 20)"]
    WRAPPER["_wrapper function<br/>talib/__init__.py"]
    DETECT["Type Detection<br/>isinstance(pandas/polars)"]
    FUNC_PXI["Function in _func.pxi<br/>def SMA(...)"]
    CHECK["Input Validation<br/>check_array()<br/>check_length()"]
    BEGIDX["Find Start Index<br/>check_begidx1()"]
    LOOKBACK["Calculate Lookback<br/>lib.TA_SMA_Lookback()"]
    ALLOC["Allocate Output<br/>make_double_array()"]
    C_CALL["C Library Call<br/>lib.TA_SMA()"]
    ERROR["Error Checking<br/>_ta_check_success()"]
    RETURN["Return Output Array"]
    
    USER --> WRAPPER
    WRAPPER --> DETECT
    DETECT -->|numpy| FUNC_PXI
    DETECT -->|pandas/polars| WRAPPER
    WRAPPER -->|convert to numpy| FUNC_PXI
    FUNC_PXI --> CHECK
    CHECK --> BEGIDX
    BEGIDX --> LOOKBACK
    LOOKBACK --> ALLOC
    ALLOC --> C_CALL
    C_CALL --> ERROR
    ERROR --> RETURN
    RETURN --> WRAPPER
    WRAPPER -->|convert back| USER
```

**Sources:** [README.md:397-437](), [talib/_func.pxi:142-180](), [talib/__init__.py]()

## Input Requirements

### Array Type and Shape

Functions accept `numpy.ndarray` inputs that must meet specific requirements:

| Requirement | Description | Validation Function |
|-------------|-------------|---------------------|
| Data type | Must be `float64` (double precision) | `check_array()` at [talib/_func.pxi:20-27]() |
| Dimensions | Must be 1-dimensional | `check_array()` at [talib/_func.pxi:23-24]() |
| Memory layout | Must be C-contiguous | `check_array()` at [talib/_func.pxi:25-26]() |
| Array lengths | All input arrays must have same length | `check_length2/3/4()` at [talib/_func.pxi:29-57]() |

```python
# Valid input
close = np.array([1.0, 2.0, 3.0, 4.0, 5.0], dtype=np.float64)
result = talib.SMA(close, timeperiod=3)

# Invalid: wrong dtype
close_int = np.array([1, 2, 3, 4, 5], dtype=np.int32)
# Raises: Exception("input array type is not double")

# Invalid: wrong dimensions
close_2d = np.array([[1.0, 2.0], [3.0, 4.0]])
# Raises: Exception("input array has wrong dimensions")
```

### Multiple Input Arrays

Functions requiring multiple price arrays (high, low, close, volume) validate that all arrays have identical length:

```python
# Valid: all arrays same length
high = np.array([5.0, 6.0, 7.0], dtype=np.float64)
low = np.array([3.0, 4.0, 5.0], dtype=np.float64)
close = np.array([4.0, 5.0, 6.0], dtype=np.float64)
atr = talib.ATR(high, low, close, timeperiod=2)

# Invalid: mismatched lengths
volume = np.array([100.0, 200.0], dtype=np.float64)  # length 2
# Raises: Exception("input array lengths are different")
```

**Sources:** [talib/_func.pxi:20-57](), [tests/test_func.py:17-33]()

## Parameter Specification

### Required vs Optional Parameters

Most functions have optional parameters with default values. Parameters can be specified positionally or as keyword arguments:

```python
# Using default timeperiod
output = talib.SMA(close)  # defaults to timeperiod=30

# Specifying timeperiod positionally
output = talib.SMA(close, 20)

# Specifying timeperiod as keyword
output = talib.SMA(close, timeperiod=20)
```

Parameter defaults are defined in the TA-Lib C library and exposed through the function signature. For example, `SMA` has a default `timeperiod` parameter which is represented in the Cython code as `int timeperiod=-2**31`, where the sentinel value `-2**31` indicates "use default" at [talib/_func.pxi:144]().

### Moving Average Type Parameters

Some functions accept `matype` parameters to specify the type of moving average:

```python
from talib import MA_Type

# Using Simple Moving Average (default)
upper, middle, lower = talib.BBANDS(close, timeperiod=20, matype=MA_Type.SMA)

# Using Exponential Moving Average
upper, middle, lower = talib.BBANDS(close, timeperiod=20, matype=MA_Type.EMA)

# Using Triple Exponential Moving Average
upper, middle, lower = talib.BBANDS(close, timeperiod=20, matype=MA_Type.T3)
```

The `MA_Type` enum is defined in the `talib` module and includes values like `SMA` (0), `EMA` (1), `WMA` (2), `DEMA`, `TEMA`, `TRIMA`, `KAMA`, `MAMA`, and `T3`.

**Sources:** [README.md:425-436](), [talib/_func.pxi:376-405](), [tests/test_func.py:112-127]()

## Output Behavior

### Single Output Functions

Most functions return a single `numpy.ndarray` of the same length as the input:

```python
close = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
output = talib.SMA(close, timeperiod=3)
# output.shape[0] == close.shape[0]
# First (timeperiod-1) elements are NaN
```

The output array is pre-allocated in [talib/_func.pxi:121-129]() using `make_double_array()`, which initializes the lookback period elements to NaN.

### Multiple Output Functions

Some functions return multiple output arrays as a tuple:

```python
# BBANDS returns 3 arrays
upperband, middleband, lowerband = talib.BBANDS(close, timeperiod=20)

# MACD returns 3 arrays
macd, macdsignal, macdhist = talib.MACD(close)

# STOCH returns 2 arrays
slowk, slowd = talib.STOCH(high, low, close)

# AROON returns 2 arrays
aroondown, aroonup = talib.AROON(high, low, timeperiod=14)
```

Each output array is independently allocated with the appropriate lookback period. The function signatures in `_func.pxi` clearly show the output array declarations, such as at [talib/_func.pxi:164-166]() for ACCBANDS.

```mermaid
graph LR
    INPUT["Input Array<br/>length=100"]
    FUNC["Function Call<br/>talib.BBANDS(...)"]
    OUT1["upperband<br/>np.ndarray[100]"]
    OUT2["middleband<br/>np.ndarray[100]"]
    OUT3["lowerband<br/>np.ndarray[100]"]
    
    INPUT --> FUNC
    FUNC --> OUT1
    FUNC --> OUT2
    FUNC --> OUT3
```

### Pattern Recognition Functions

Candlestick pattern recognition functions return integer arrays instead of float arrays:

```python
open_prices = np.array([...], dtype=np.float64)
high_prices = np.array([...], dtype=np.float64)
low_prices = np.array([...], dtype=np.float64)
close_prices = np.array([...], dtype=np.float64)

# Returns integer array with values -100, 0, or 100
pattern = talib.CDL2CROWS(open_prices, high_prices, low_prices, close_prices)
```

Integer output arrays are allocated using `make_int_array()` at [talib/_func.pxi:131-139](), which initializes lookback elements to 0 instead of NaN.

**Sources:** [talib/_func.pxi:121-139](), [talib/_func.pxi:630-666](), [talib/_func.pxi:768-796](), [tests/test_func.py:112-127](), [tests/test_func.py:148-155]()

## Lookback Periods and NaN Handling

### Lookback Period Concept

The lookback period is the minimum number of input observations required before a function can generate its first valid output. This period depends on the indicator's calculation method and parameter values:

```python
close = np.arange(10, dtype=float)

# SMA with timeperiod=3 requires 3 values
# Lookback = 2 (index 0-1 are NaN, first valid output at index 2)
output = talib.SMA(close, timeperiod=3)
# output: [NaN, NaN, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0]

# SMA with timeperiod=5 requires 5 values
# Lookback = 4 (indices 0-3 are NaN)
output = talib.SMA(close, timeperiod=5)
# output: [NaN, NaN, NaN, NaN, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0]
```

The lookback period is computed by calling the C library's lookback function (e.g., `lib.TA_SMA_Lookback(timeperiod)`) and combining it with any leading NaN values in the input, as shown at [talib/_func.pxi:173]() for ACCBANDS.

### NaN Propagation Behavior

When input arrays contain NaN values, the TA-Lib C library propagates them to the end of the output rather than processing them inline:

```python
c = np.array([1.0, 2.0, 3.0, np.nan, 4.0, 5.0, 6.0])
result = talib.SMA(c, timeperiod=3)
# result: [nan, nan, 2.0, nan, nan, nan, nan]
```

This behavior differs from pandas rolling calculations:

```python
import pandas as pd
c = pd.Series([1.0, 2.0, 3.0, np.nan, 4.0, 5.0, 6.0])
result = c.rolling(3).mean()
# result: [NaN, NaN, 2.0, NaN, NaN, NaN, 5.0]
```

The input validation step uses `check_begidx1/2/3/4()` functions at [talib/_func.pxi:59-119]() to find the first valid (non-NaN) value across all input arrays, which determines where calculation actually begins.

```mermaid
graph TD
    INPUT["Input Array<br/>[1.0, 2.0, 3.0, NaN, 4.0, 5.0]"]
    SCAN["check_begidx1()<br/>Scan for first non-NaN"]
    FIRST["First Valid: index 0"]
    CALC["Calculate Lookback<br/>e.g., timeperiod - 1"]
    LOOKUP["Total Lookback<br/>= begidx + lookback"]
    ALLOC["Allocate Output<br/>Fill lookback with NaN"]
    CALL["Call C Library<br/>Processes until NaN found"]
    PROP["NaN Propagation<br/>Remaining outputs = NaN"]
    
    INPUT --> SCAN
    SCAN --> FIRST
    FIRST --> CALC
    CALC --> LOOKUP
    LOOKUP --> ALLOC
    ALLOC --> CALL
    CALL --> PROP
```

**Sources:** [README.md:439-466](), [talib/_func.pxi:59-129](), [tests/test_func.py:36-54]()

## Global Configuration

### Unstable Period Setting

Some indicators have an "unstable period" where initial outputs may vary due to the algorithm's initialization. This can be configured globally:

```python
# Default behavior
a = np.arange(10, dtype=float)
r = talib.EMA(a, timeperiod=3)
# r: [NaN, NaN, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0]

# Set unstable period for EMA
talib.set_unstable_period('EMA', 5)
r = talib.EMA(a, timeperiod=3)
# r: [NaN, NaN, NaN, NaN, NaN, NaN, NaN, 6.0, 7.0, 8.0]

# Reset to default
talib.set_unstable_period('EMA', 0)
```

The unstable period extends the initial NaN values beyond the normal lookback period.

### Compatibility Mode

The compatibility mode setting affects calculation behavior for certain indicators:

```python
# Default compatibility mode (0)
talib.set_compatibility(0)
r = talib.EMA(a, timeperiod=3)

# Metastock compatibility mode (1)
talib.set_compatibility(1)
r = talib.EMA(a, timeperiod=3)
# Different numerical results

# Reset to default
talib.set_compatibility(0)
```

These global settings are managed through the C library's global state and affect all subsequent function calls until changed.

**Sources:** [tests/test_func.py:56-74]()

## Data Type Support

### NumPy Arrays

The native input/output type for the Function API is `numpy.ndarray` with dtype `float64`:

```python
import numpy as np
import talib

close = np.random.random(100)
output = talib.SMA(close, timeperiod=20)
# type(output) == numpy.ndarray
```

### Pandas Series

When pandas Series are provided, the Function API automatically converts to numpy, performs the calculation, and returns a pandas Series with the original index preserved:

```python
import pandas as pd
import talib

close = pd.Series([1.0, 2.0, 3.0, 4.0, 5.0], index=[10, 20, 30, 40, 50])
output = talib.SMA(close, timeperiod=3)
# type(output) == pandas.Series
# output.index == [10, 20, 30, 40, 50]
```

The wrapper layer in `talib/__init__.py` detects pandas Series and DataFrame inputs, extracts the numpy arrays, calls the Cython function, and reconstructs the pandas object with metadata.

### Polars Series

Similarly, polars Series are supported with automatic conversion:

```python
import polars as pl
import talib

close = pl.Series([1.0, 2.0, 3.0, 4.0, 5.0])
output = talib.SMA(close, timeperiod=3)
# type(output) == polars.Series
```

```mermaid
graph TD
    CALL["Function Call<br/>talib.SMA(data)"]
    CHECK["Type Check<br/>isinstance()"]
    PD["pandas.Series/DataFrame"]
    PL["polars.Series/DataFrame"]
    NP["numpy.ndarray"]
    EXTRACT["Extract numpy array<br/>Store metadata"]
    FUNC["Call Cython Function<br/>_func.pxi"]
    RESULT["numpy result"]
    RESTORE_PD["Reconstruct pandas<br/>with original index"]
    RESTORE_PL["Reconstruct polars<br/>with schema"]
    RETURN_NP["Return numpy array"]
    
    CALL --> CHECK
    CHECK -->|pandas| PD
    CHECK -->|polars| PL
    CHECK -->|numpy| NP
    PD --> EXTRACT
    PL --> EXTRACT
    NP --> FUNC
    EXTRACT --> FUNC
    FUNC --> RESULT
    RESULT -->|was pandas| RESTORE_PD
    RESULT -->|was polars| RESTORE_PL
    RESULT -->|was numpy| RETURN_NP
```

**Sources:** [README.md:407-409](), [tests/test_pandas.py:8-26](), [tests/test_polars.py:8-21](), [tests/test_abstract.py:52-66]()

## Function Discovery

### Listing Available Functions

All available functions can be retrieved programmatically:

```python
import talib

# Get list of all function names
functions = talib.get_functions()
# Returns list of ~161 function names

# Get functions organized by group
groups = talib.get_function_groups()
# Returns dict: {'Overlap Studies': [...], 'Momentum Indicators': [...], ...}

for group, names in groups.items():
    print(f"{group}:")
    for name in names:
        print(f"  {name}")
```

The function groups include:
- Overlap Studies (e.g., SMA, EMA, BBANDS)
- Momentum Indicators (e.g., RSI, MACD, STOCH)
- Volume Indicators (e.g., AD, OBV)
- Volatility Indicators (e.g., ATR, NATR)
- Price Transform (e.g., AVGPRICE, TYPPRICE)
- Cycle Indicators (e.g., HT_DCPERIOD)
- Pattern Recognition (e.g., CDLDOJI, CDLHAMMER)
- Statistic Functions (e.g., CORREL, BETA, STDDEV)
- Math Operators and Transform (e.g., ADD, SIN, MAX)

### Function Access Patterns

Functions can be accessed through multiple paths:

```python
import talib
from talib import func

# Direct from talib module
output1 = talib.SMA(close, timeperiod=20)

# From func submodule
output2 = func.SMA(close, timeperiod=20)

# Both are equivalent
assert np.array_equal(output1, output2)
```

All function names are available in the `__TA_FUNCTION_NAMES__` list in the `talib` module, which is populated during module initialization from the TA-Lib C library's function table.

**Sources:** [README.md:550-569](), [tests/test_func.py:13-14]()

## Implementation Architecture

The Function API is implemented through a multi-layer architecture that bridges Python to C:

| Layer | Location | Responsibility |
|-------|----------|----------------|
| Python wrapper | `talib/__init__.py` | Type detection, pandas/polars conversion |
| Cython functions | `talib/_func.pxi` | Input validation, array allocation, C call wrapping |
| C library bindings | `talib/_ta_lib.pyx` | Cython declarations for TA-Lib C functions |
| TA-Lib C library | System library | Actual indicator calculations |

### Code Generation

The ~161 functions in `_func.pxi` are auto-generated by `tools/generate_func.py`, which parses the TA-Lib C header file `ta_func.h` to extract function signatures and generate consistent Cython wrapper code. This ensures that:

1. All functions follow the same validation and error-handling pattern
2. New indicators added to TA-Lib C are automatically wrapped
3. Function signatures match the C library exactly

Each generated function follows this template:
1. Validate input arrays using `check_array()`
2. Verify length consistency using `check_length2/3/4()`
3. Find first valid index using `check_begidx1/2/3/4()`
4. Calculate lookback period from C library
5. Allocate output arrays with `make_double_array()` or `make_int_array()`
6. Call C library function with pointer arithmetic
7. Check return code with `_ta_check_success()`
8. Return output arrays

**Sources:** [talib/_func.pxi:1-863](), [README.md:397-466]()

---

# Page: Abstract API

# Abstract API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [talib/_abstract.pxi](talib/_abstract.pxi)
- [talib/abstract.py](talib/abstract.py)
- [tests/test_abstract.py](tests/test_abstract.py)
- [tests/test_func.py](tests/test_func.py)
- [tests/test_pandas.py](tests/test_pandas.py)
- [tests/test_polars.py](tests/test_polars.py)
- [tests/test_stream.py](tests/test_stream.py)

</details>



The Abstract API provides an object-oriented interface for TA-Lib functions through the `Function` class. This API offers enhanced flexibility compared to the direct Function API (see [Function API](#3.1)), supporting multiple data formats including dictionaries, Pandas DataFrames, and Polars DataFrames. It also provides comprehensive introspection capabilities for function metadata, parameters, and output information.

For direct function calls with NumPy arrays, see [Function API](#3.1). For real-time single-value processing, see [Streaming API](#3.3).

## Architecture Overview

The Abstract API sits between user applications and the core TA-Lib C library, providing a flexible object-oriented wrapper.

```mermaid
graph TD
    subgraph "User Application Layer"
        UserCode["User Code"]
        DataSources["Data Sources"]
    end
    
    subgraph "Abstract API Layer"
        AbstractPy["talib/abstract.py<br/>Python Wrapper"]
        FunctionClass["Function Class<br/>_abstract.pxi"]
        ThreadLocal["Thread-Local Storage<br/>__localdata"]
        Introspection["Function Metadata<br/>_ta_getFuncInfo"]
    end
    
    subgraph "Data Format Support"
        DictSupport["Dict Support<br/>{'open': array, 'high': array}"]
        PandasSupport["Pandas Support<br/>DataFrame/Series"]
        PolarsSupport["Polars Support<br/>DataFrame/Series"]
    end
    
    subgraph "Core TA-Lib Interface"
        TALibFunctions["TA-Lib C Functions<br/>Generated from headers"]
        FunctionAPI["Function API<br/>Direct calls"]
    end
    
    UserCode --> AbstractPy
    DataSources --> DictSupport
    DataSources --> PandasSupport
    DataSources --> PolarsSupport
    
    AbstractPy --> FunctionClass
    FunctionClass --> ThreadLocal
    FunctionClass --> Introspection
    
    DictSupport --> FunctionClass
    PandasSupport --> FunctionClass
    PolarsSupport --> FunctionClass
    
    FunctionClass --> FunctionAPI
    FunctionAPI --> TALibFunctions
```

Sources: [talib/_abstract.pxi:88-115](), [talib/abstract.py:1-27]()

## Function Class Structure

The `Function` class provides the core implementation of the Abstract API with comprehensive state management and parameter handling.

```mermaid
graph LR
    subgraph "Function Class Components"
        Constructor["__init__<br/>function_name, func_object"]
        ThreadLocal["__local<br/>Thread-local data storage"]
        
        subgraph "Properties"
            Info["info<br/>Function metadata"]
            InputNames["input_names<br/>Price series mapping"]
            Parameters["parameters<br/>Optional parameters"]
            Outputs["outputs<br/>Calculated results"]
        end
        
        subgraph "Core Methods"
            SetInputArrays["set_input_arrays<br/>Data input handling"]
            SetParameters["set_parameters<br/>Parameter configuration"]
            Run["run<br/>Execute with new data"]
            Call["__call__<br/>Flexible execution"]
        end
        
        subgraph "Introspection"
            Lookback["lookback<br/>Required history length"]
            OutputNames["output_names<br/>Result field names"]
            FunctionFlags["function_flags<br/>Behavior indicators"]
        end
    end
    
    Constructor --> ThreadLocal
    ThreadLocal --> Info
    ThreadLocal --> InputNames
    ThreadLocal --> Parameters
    ThreadLocal --> Outputs
    
    SetInputArrays --> ThreadLocal
    SetParameters --> ThreadLocal
    Run --> Call
    Call --> Outputs
```

Sources: [talib/_abstract.pxi:117-128](), [talib/_abstract.pxi:130-170]()

## Data Format Support

The Abstract API supports multiple data formats through type detection and conversion mechanisms.

| Data Format | Input Type | Output Type | Key Features |
|-------------|------------|-------------|--------------|
| Dictionary | `dict` | `numpy.ndarray` or `list` | Standard OHLCV keys |
| Pandas | `pandas.DataFrame` | `pandas.Series` or `DataFrame` | Index preservation |
| Polars | `polars.DataFrame` | `polars.Series` or `DataFrame` | High performance |
| NumPy | `numpy.ndarray` | `numpy.ndarray` | Direct array support |

```mermaid
graph TD
    subgraph "Input Processing"
        InputData["Input Data"]
        TypeDetection["Type Detection<br/>isinstance checks"]
        
        subgraph "Format Handlers"
            DictHandler["Dict Handler<br/>Key validation"]
            PandasHandler["Pandas Handler<br/>Column access"]
            PolarsHandler["Polars Handler<br/>Series conversion"]
        end
    end
    
    subgraph "Core Processing"
        DataConversion["Data Conversion<br/>to numpy arrays"]
        FunctionExecution["Function Execution<br/>TA-Lib C calls"]
    end
    
    subgraph "Output Processing"
        ResultFormatting["Result Formatting<br/>Match input type"]
        IndexPreservation["Index Preservation<br/>Pandas/Polars"]
    end
    
    InputData --> TypeDetection
    TypeDetection --> DictHandler
    TypeDetection --> PandasHandler
    TypeDetection --> PolarsHandler
    
    DictHandler --> DataConversion
    PandasHandler --> DataConversion
    PolarsHandler --> DataConversion
    
    DataConversion --> FunctionExecution
    FunctionExecution --> ResultFormatting
    ResultFormatting --> IndexPreservation
```

Sources: [talib/_abstract.pxi:27-69](), [talib/_abstract.pxi:253-272](), [talib/_abstract.pxi:380-397]()

## Internal C-Level Functions

The Abstract API uses several internal C-level functions to query TA-Lib metadata and manage function execution.

```mermaid
graph TB
    subgraph "Function Information Discovery"
        GetFuncInfo["_ta_getFuncInfo<br/>Basic function metadata"]
        GetInputInfo["_ta_getInputParameterInfo<br/>Input parameter details"]
        GetOptInfo["_ta_getOptInputParameterInfo<br/>Optional parameter info"]
        GetOutputInfo["_ta_getOutputParameterInfo<br/>Output specifications"]
    end
    
    subgraph "Metadata Structure"
        FuncMeta["Function Metadata<br/>name, group, display_name"]
        InputMeta["Input Metadata<br/>name, price_series, flags"]
        ParamMeta["Parameter Metadata<br/>name, type, default_value"]
        OutputMeta["Output Metadata<br/>name, flags, type hints"]
    end
    
    subgraph "Flag Interpretation"
        FuncFlags["TA_FUNC_FLAGS<br/>Behavior indicators"]
        InputFlags["TA_INPUT_FLAGS<br/>OHLCV requirements"]
        OutputFlags["TA_OUTPUT_FLAGS<br/>Display hints"]
    end
    
    GetFuncInfo --> FuncMeta
    GetInputInfo --> InputMeta
    GetOptInfo --> ParamMeta
    GetOutputInfo --> OutputMeta
    
    FuncMeta --> FuncFlags
    InputMeta --> InputFlags
    OutputMeta --> OutputFlags
```

Sources: [talib/_abstract.pxi:648-665](), [talib/_abstract.pxi:614-646](), [talib/_abstract.pxi:732-773]()

## Usage Patterns

The Abstract API supports multiple usage patterns for different use cases and data structures.

### Function Creation and Instantiation

Functions can be created by name or imported directly from the abstract module:

```python
from talib import abstract

# Create by name
sma = abstract.Function('sma')
bbands = abstract.Function('BBANDS')

# Or import directly (all TA-Lib functions available)
from talib.abstract import SMA, BBANDS, MACD

# With initial parameters
stoch = abstract.Function('STOCH', fastk_period=14, slowk_period=3)
```

Sources: [README.md:494-503](), [talib/_abstract.pxi:117-128]()

### Setting Input Arrays

The `input_arrays` property accepts dictionaries, Pandas DataFrames, or Polars DataFrames containing OHLCV data:

```python
import numpy as np
import pandas as pd

# Dictionary of numpy arrays (all must be same length)
inputs = {
    'open': np.random.random(100),
    'high': np.random.random(100),
    'low': np.random.random(100),
    'close': np.random.random(100),
    'volume': np.random.random(100)
}

# Method 1: Set via property
sma = abstract.SMA
sma.input_arrays = inputs

# Method 2: Set in run() call
output = sma.run(inputs)

# Method 3: Pandas DataFrame (column names must match)
df = pd.DataFrame(inputs)
output = sma.run(df)  # Returns pandas.Series
```

The Abstract API validates that required keys are present and raises an exception if any are missing.

Sources: [talib/_abstract.pxi:227-272](), [README.md:481-492]()

### Setting Parameters

Function parameters can be configured in multiple ways:

```python
# Method 1: Via parameters property
sma = abstract.SMA
sma.parameters = {'timeperiod': 20}

# Method 2: Via set_parameters() method
sma.set_parameters(timeperiod=20)

# Method 3: During function call (doesn't persist)
output = sma(inputs, timeperiod=20)

# Method 4: During instantiation
sma = abstract.Function('SMA', timeperiod=20)

# View current parameters
print(sma.parameters)  # OrderedDict([('timeperiod', 20)])
```

Sources: [talib/_abstract.pxi:286-298](), [talib/_abstract.pxi:301-334]()

### Specifying Input Price Series

By default, functions use standard price series (e.g., 'close' for single-input functions). You can override this:

```python
# Default: uses 'close' price
output = abstract.SMA(inputs, timeperiod=25)

# Specify a different price series
output = abstract.SMA(inputs, timeperiod=25, price='open')

# For functions requiring multiple prices (e.g., STOCH)
slowk, slowd = abstract.STOCH(inputs, 5, 3, 0, 3, 0)  # Uses high, low, close by default

# Override input price series
slowk, slowd = abstract.STOCH(inputs, 5, 3, 0, 3, 0, prices=['high', 'low', 'open'])
```

Sources: [README.md:507-525](), [talib/_abstract.pxi:204-213]()

### Executing Functions

The Abstract API provides three main ways to execute a function:

```python
sma = abstract.SMA
sma.input_arrays = inputs
sma.parameters = {'timeperiod': 20}

# Method 1: Via outputs property (uses current state)
result = sma.outputs

# Method 2: Via run() method (can set new input_arrays)
result = sma.run(inputs)

# Method 3: Via __call__ (most flexible, non-persistent parameters)
result = sma(inputs, timeperiod=30)  # timeperiod=20 still set on object
```

Sources: [talib/_abstract.pxi:368-397](), [talib/_abstract.pxi:399-409](), [talib/_abstract.pxi:411-474]()
</old_str>

<new_str>
## Introspection and Metadata

The Abstract API provides extensive introspection capabilities to query function metadata, parameters, and output information.

### Function Information

The `info` property returns comprehensive metadata about a function:

```python
bbands = abstract.Function('BBANDS')
print(bbands.info)
# {
#     'name': 'BBANDS',
#     'display_name': 'Bollinger Bands',
#     'group': 'Overlap Studies',
#     'function_flags': ['Output scale same as input'],
#     'input_names': OrderedDict([('price', 'close')]),
#     'parameters': OrderedDict([
#         ('timeperiod', 5),
#         ('nbdevup', 2),
#         ('nbdevdn', 2),
#         ('matype', 0)
#     ]),
#     'output_names': ['upperband', 'middleband', 'lowerband'],
#     'output_flags': OrderedDict([
#         ('upperband', ['Values represent an upper limit']),
#         ('middleband', ['Line']),
#         ('lowerband', ['Values represent a lower limit'])
#     ])
# }
```

Sources: [talib/_abstract.pxi:172-177](), [tests/test_abstract.py:131-174]()

### Input Names and Price Series

The `input_names` property shows which price series are used for each input:

```python
stoch = abstract.Function('STOCH')
print(stoch.input_names)
# OrderedDict([
#     ('prices', ['high', 'low', 'close'])
# ])

# Modify input names
obv = abstract.Function('OBV')
obv.input_names = {'price': 'open', 'prices': ['volume']}
```

Sources: [talib/_abstract.pxi:193-213](), [tests/test_abstract.py:177-194]()

### Parameter Information

Access and modify function parameters:

```python
stoch = abstract.Function('STOCH')
print(stoch.parameters)
# OrderedDict([
#     ('fastk_period', 5),
#     ('slowk_period', 3),
#     ('slowk_matype', 0),
#     ('slowd_period', 3),
#     ('slowd_matype', 0)
# ])

# Modify parameters
stoch.parameters = {'fastk_period': 10, 'slowk_period': 5}
```

Sources: [talib/_abstract.pxi:276-298](), [tests/test_abstract.py:232-262]()

### Lookback Period

The `lookback` property returns the minimum number of historical data points required:

```python
sma = abstract.Function('SMA', timeperiod=10)
print(sma.lookback)  # 9 (requires timeperiod - 1 points)

stochrsi = abstract.Function('STOCHRSI', timeperiod=20, fastk_period=5, fastd_period=3)
print(stochrsi.lookback)  # 26
```

The lookback is dynamically calculated based on current parameter values.

Sources: [talib/_abstract.pxi:337-355](), [tests/test_abstract.py:265-269]()

### Output Names

The `output_names` property lists the names of all outputs returned by the function:

```python
bbands = abstract.Function('BBANDS')
print(bbands.output_names)  # ['upperband', 'middleband', 'lowerband']

macd = abstract.Function('MACD')
print(macd.output_names)  # ['macd', 'macdsignal', 'macdhist']

sma = abstract.Function('SMA')
print(sma.output_names)  # ['real']
```

Sources: [talib/_abstract.pxi:358-365](), [talib/_abstract.pxi:163-169]()

### Function Flags and Output Flags

Flags provide hints about function behavior and output characteristics:

```python
# Function flags indicate special behavior
stochrsi = abstract.Function('STOCHRSI')
print(stochrsi.function_flags)  # ['Function has an unstable period']

# Output flags describe output characteristics
bbands = abstract.Function('BBANDS')
print(bbands.output_flags)
# OrderedDict([
#     ('upperband', ['Values represent an upper limit']),
#     ('middleband', ['Line']),
#     ('lowerband', ['Values represent a lower limit'])
# ])
```

Sources: [talib/_abstract.pxi:180-191](), [talib/_abstract.pxi:614-646]()

## DataFrame Support

The Abstract API seamlessly integrates with Pandas and Polars DataFrames, preserving indices and returning results in the same format.

### Pandas DataFrame Usage

When using Pandas DataFrames, the Abstract API preserves the DataFrame index and returns results as Pandas Series or DataFrames:

```python
import pandas as pd

# Create DataFrame with OHLCV data
df = pd.DataFrame({
    'open': [...],
    'high': [...],
    'low': [...],
    'close': [...],
    'volume': [...]
}, index=pd.date_range('2020-01-01', periods=100))

# Single output: returns pandas.Series
sma = abstract.Function('SMA', df, timeperiod=10)
result = sma.outputs
print(type(result))  # <class 'pandas.core.series.Series'>
print(result.index)  # DatetimeIndex preserved

# Multiple outputs: returns pandas.DataFrame
stoch = abstract.Function('STOCH', df)
result = stoch.outputs
print(type(result))  # <class 'pandas.core.frame.DataFrame'>
print(result.columns)  # ['slowk', 'slowd']
print(result.index)  # DatetimeIndex preserved
```

Sources: [talib/_abstract.pxi:380-388](), [tests/test_abstract.py:28-72]()

### Polars DataFrame Usage

Polars DataFrames are similarly supported with automatic type conversion:

```python
import polars as pl

# Create Polars DataFrame
df = pl.DataFrame({
    'open': [...],
    'high': [...],
    'low': [...],
    'close': [...],
    'volume': [...]
})

# Single output: returns polars.Series
tema = abstract.TEMA(df, timeperiod=9)
print(type(tema))  # <class 'polars.series.series.Series'>

# Multiple outputs: returns polars.DataFrame
bbands = abstract.BBANDS(df, timeperiod=20)
print(type(bbands))  # <class 'polars.dataframe.frame.DataFrame'>
print(bbands.columns)  # ['upperband', 'middleband', 'lowerband']
```

Sources: [talib/_abstract.pxi:389-397](), [tests/test_polars.py:45-72]()

### Dictionary vs DataFrame Behavior

The return type depends on the input type:

| Input Type | Single Output | Multiple Outputs |
|------------|---------------|------------------|
| `dict` of arrays | `numpy.ndarray` | `list` of `numpy.ndarray` |
| `pandas.DataFrame` | `pandas.Series` | `pandas.DataFrame` |
| `polars.DataFrame` | `polars.Series` | `polars.DataFrame` |

```python
# Dictionary input
inputs = {'close': np.array([...]), ...}
result = abstract.SMA(inputs, 10)
print(type(result))  # <class 'numpy.ndarray'>

# DataFrame input
df = pd.DataFrame(inputs)
result = abstract.SMA(df, 10)
print(type(result))  # <class 'pandas.core.series.Series'>
```

Sources: [talib/_abstract.pxi:377-397](), [tests/test_abstract.py:34-49]()

## Practical Examples

### Example 1: Basic Workflow

```python
from talib import abstract
import numpy as np

# Prepare input data
inputs = {
    'open': np.random.random(100),
    'high': np.random.random(100),
    'low': np.random.random(100),
    'close': np.random.random(100),
    'volume': np.random.random(100)
}

# Create function and configure
sma = abstract.Function('SMA')
sma.input_arrays = inputs
sma.parameters = {'timeperiod': 20}

# Get results
output = sma.outputs
print(f"Lookback period: {sma.lookback}")  # 19
print(f"Output length: {len(output)}")  # 100 (with NaN for lookback)
```

Sources: [README.md:481-492]()

### Example 2: Multiple Indicators with DataFrame

```python
import pandas as pd
from talib import abstract

# Load data into DataFrame
df = pd.DataFrame({
    'open': [...],
    'high': [...],
    'low': [...],
    'close': [...],
    'volume': [...]
})

# Calculate multiple indicators
df['SMA_20'] = abstract.SMA(df, timeperiod=20)
df['RSI_14'] = abstract.RSI(df, timeperiod=14)

# Bollinger Bands (multiple outputs)
bbands = abstract.BBANDS(df, timeperiod=20)
df['BB_upper'] = bbands['upperband']
df['BB_middle'] = bbands['middleband']
df['BB_lower'] = bbands['lowerband']

# MACD with custom parameters
macd = abstract.Function('MACD', df)
macd.parameters = {'fastperiod': 12, 'slowperiod': 26, 'signalperiod': 9}
macd_result = macd.outputs
df['MACD'] = macd_result['macd']
df['MACD_signal'] = macd_result['macdsignal']
df['MACD_hist'] = macd_result['macdhist']
```

Sources: [tests/test_abstract.py:28-49](), [README.md:469-478]()

### Example 3: Function API Compatibility

The Abstract API supports calling with the same signature as the Function API:

```python
from talib import abstract, func
import numpy as np

# Prepare price arrays
high = np.random.random(100)
low = np.random.random(100)
close = np.random.random(100)

# Function API style
adx_func = func.ADX(high, low, close, timeperiod=14)

# Abstract API with same signature
adx_abstract = abstract.Function('ADX')
adx_result = adx_abstract(high, low, close, timeperiod=14)

# Results are identical
assert np.array_equal(adx_func, adx_result, equal_nan=True)
```

Sources: [talib/_abstract.pxi:429-460](), [tests/test_abstract.py:272-287]()

### Example 4: Custom Input Names

```python
from talib import abstract

# Data with custom column names
custom_data = {
    'my_open': [...],
    'my_close': [...],
}

# Map custom names to expected names
sma = abstract.SMA
sma.input_arrays = {'close': custom_data['my_close']}
output = sma(timeperiod=10)

# Or use the price parameter
output = abstract.SMA(custom_data, timeperiod=10, price='my_close')
```

Sources: [tests/test_abstract.py:87-88]()

## Usage Patterns

The Abstract API supports multiple usage patterns for different use cases and data structures.

### Basic Function Creation and Execution

```python
# Function instantiation with metadata discovery
sma = abstract.Function('SMA')  # Creates SMA function instance
bbands = abstract.Function('BBANDS', timeperiod=20)  # With initial parameters
```

### Data Input Methods

| Method | Use Case | Example |
|--------|----------|---------|
| Dictionary | Standard OHLCV data | `{'open': o, 'high': h, 'low': l, 'close': c, 'volume': v}` |
| DataFrame | Structured financial data | `df[['open', 'high', 'low', 'close']]` |
| Direct arrays | Function API compatibility | `sma(close_prices, timeperiod=14)` |

### Parameter Configuration

```python
# Multiple parameter setting methods
func.set_parameters(timeperiod=20, matype=0)
func.parameters = {'timeperiod': 20}
func.timeperiod = 20  # Via kwargs in __call__
```

Sources: [talib/_abstract.pxi:286-298](), [talib/_abstract.pxi:301-334](), [talib/_abstract.pxi:411-474]()

## Thread Safety and State Management

The `Function` class implements thread-local storage to ensure safe concurrent usage across multiple threads.

```mermaid
graph LR
    subgraph "Thread Safety Implementation"
        ThreadLocal["threading.local()<br/>Per-thread storage"]
        LocalProperty["__local property<br/>Lazy initialization"]
        
        subgraph "Thread-Local State"
            FunctionInfo["Function metadata<br/>info, input_names"]
            InputArrays["Input data<br/>input_arrays"]
            Parameters["Parameter values<br/>opt_inputs"]
            OutputCache["Cached results<br/>outputs, outputs_valid"]
        end
    end
    
    ThreadLocal --> LocalProperty
    LocalProperty --> FunctionInfo
    LocalProperty --> InputArrays
    LocalProperty --> Parameters
    LocalProperty --> OutputCache
```

Sources: [talib/_abstract.pxi:123-124](), [talib/_abstract.pxi:131-170]()

## Implementation Details

### C-Level Integration

The Abstract API integrates with TA-Lib's C interface through parameter holders and function handles.

```mermaid
graph TD
    subgraph "C Interface Functions"
        GetFuncHandle["__ta_getFuncHandle<br/>Function pointer retrieval"]
        ParamHolderAlloc["__ta_paramHolderAlloc<br/>Parameter container"]
        SetOptInputs["__ta_setOptInput*<br/>Parameter value setting"]
        GetLookback["__ta_getLookback<br/>History requirement"]
    end
    
    subgraph "Memory Management"
        ParamHolderFree["__ta_paramHolderFree<br/>Cleanup function"]
        ErrorHandling["_ta_check_success<br/>Return code validation"]
    end
    
    GetFuncHandle --> ParamHolderAlloc
    ParamHolderAlloc --> SetOptInputs
    SetOptInputs --> GetLookback
    GetLookback --> ParamHolderFree
    ErrorHandling --> GetFuncHandle
    ErrorHandling --> ParamHolderAlloc
```

Sources: [talib/_abstract.pxi:784-820](), [talib/_abstract.pxi:337-355]()

### Function Registration System

The abstract module creates function instances for all available TA-Lib functions through dynamic registration.

```python
# Dynamic function creation in talib/abstract.py
_func_obj_mapping = {
    func_name: getattr(_ta_lib, func_name)
    for func_name in __TA_FUNCTION_NAMES__
}

# Global function instances
for func_name in __TA_FUNCTION_NAMES__:
    globals()[func_name] = Function(func_name)
```

Sources: [talib/abstract.py:6-26]()

---

# Page: Streaming API

# Streaming API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [talib/_func.pxi](talib/_func.pxi)
- [talib/_stream.pxi](talib/_stream.pxi)
- [talib/abstract.py](talib/abstract.py)
- [tests/test_stream.py](tests/test_stream.py)

</details>



## Purpose and Scope

The Streaming API provides an experimental interface for computing the latest value of technical analysis indicators, optimized for real-time trading systems and streaming data applications. While the Function API returns complete arrays with historical values, the Streaming API returns only the most recent calculated value, eliminating unnecessary array allocations. All streaming functions are located in the `talib.stream` module and follow the naming convention `stream_FUNCTIONNAME`. For batch processing, see page 3.1. For dynamic function instantiation, see page 3.2.

Sources: [README.md:527-532](), [talib/_stream.pxi:1-10]()

## Architecture Overview

The Streaming API consists of ~200 automatically generated Cython functions in [talib/_stream.pxi]() that mirror the Function API. Each streaming function is prefixed with `stream_` (e.g., `stream_SMA`, `stream_RSI`, `stream_MACD`) and returns scalar values (`double` or `int`) instead of `np.ndarray` objects.

### API Comparison Diagram

```mermaid
graph LR
    subgraph "Input"
        A["np.ndarray close<br/>(100 elements)"]
    end
    
    subgraph "Function API"
        B["talib.SMA(close, 20)"]
        C["Returns: np.ndarray<br/>(100 elements)"]
        D["Access: output[-1]"]
    end
    
    subgraph "Streaming API"
        E["stream.SMA(close, 20)"]
        F["Returns: double<br/>(single value)"]
    end
    
    A --> B
    A --> E
    B --> C
    C --> D
    E --> F
```

### Key Differences

| Aspect | Function API | Streaming API |
|--------|-------------|---------------|
| Module | `talib` | `talib.stream` |
| Function name | `SMA`, `RSI`, `MACD` | `stream_SMA`, `stream_RSI`, `stream_MACD` |
| Implementation | [talib/_func.pxi]() | [talib/_stream.pxi]() |
| Return type | `np.ndarray` | `double` or `int` |
| Memory allocation | `make_double_array(length, lookback)` | Scalar variable initialization |
| TA-Lib call indices | `startIdx=0, endIdx=length-begidx-1` | `startIdx=endIdx=length-1` |
| Primary use case | Historical analysis | Real-time monitoring |

Sources: [README.md:527-548](), [talib/_stream.pxi:1-100](), [talib/_func.pxi:121-139]()

## Implementation Details

### Generated Cython Code Structure

Each streaming function in [talib/_stream.pxi]() follows a consistent pattern that differs from the batch Function API implementation. The functions are generated automatically and include these key elements:

**Example: stream_SMA function structure**

| Component | Code Pattern | Purpose |
|-----------|-------------|---------|
| Input validation | `check_array(real)` | Validates type, dimension, C-contiguity |
| Data pointer | `real_data = <double*>real.data` | Direct access to NumPy array data |
| Length extraction | `length = real.shape[0]` | Get array length |
| Output initialization | `outreal = NaN` | Initialize as scalar, not array |
| TA-Lib call | `lib.TA_SMA(<int>(length)-1, <int>(length)-1, real_data, ...)` | Call with last index only |
| Error checking | `_ta_check_success("TA_SMA", retCode)` | Validate return code |
| Return | `return outreal` | Return scalar value |

### Code Generation Process

```mermaid
graph TD
    A["tools/generate_stream.py"]
    B["Parse ta_func.h headers"]
    C["Extract function signatures"]
    D["Generate Cython code"]
    E["talib/_stream.pxi<br/>(~200 stream_* functions)"]
    F["Cython compiler"]
    G["_ta_lib extension module"]
    H["talib.stream module<br/>(Python interface)"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
```

Sources: [talib/_stream.pxi:9-76](), [talib/_stream.pxi:185-216](), [README.md:527-532]()

## Function Execution Flow

### Single-Input Function Example: stream_SMA

The execution flow for `stream.SMA(close, timeperiod=20)` demonstrates the core pattern used by all streaming functions:

```mermaid
graph TD
    A["stream_SMA(real, timeperiod)"]
    B["check_array(real)<br/>Validates double precision, 1D, C-contiguous"]
    C["real_data = &lt;double*&gt;real.data<br/>Extract pointer"]
    D["length = real.shape[0]<br/>Get array length"]
    E["outreal = NaN<br/>Initialize scalar output"]
    F["lib.TA_SMA(length-1, length-1, real_data, timeperiod, ...)<br/>Call TA-Lib C function"]
    G["_ta_check_success('TA_SMA', retCode)<br/>Check for errors"]
    H["return outreal<br/>Return double value"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
```

### Multi-Input Function Example: stream_MACD

Functions with multiple outputs return tuples of scalar values:

```mermaid
graph TD
    A["stream_MACD(real, fastperiod, slowperiod, signalperiod)"]
    B["check_array(real)"]
    C["real_data = &lt;double*&gt;real.data"]
    D["outmacd = NaN<br/>outmacdsignal = NaN<br/>outmacdhist = NaN"]
    E["lib.TA_MACD(length-1, length-1, real_data, ..., &amp;outmacd, &amp;outmacdsignal, &amp;outmacdhist)"]
    F["_ta_check_success('TA_MACD', retCode)"]
    G["return (outmacd, outmacdsignal, outmacdhist)"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
```

### Index Calculation Difference

| Function Type | Start Index | End Index | Effect |
|--------------|-------------|-----------|--------|
| Function API | `0` | `length - begidx - 1` | Calculates all valid output values |
| Streaming API | `length - 1` | `length - 1` | Calculates only the last value |

The key difference is in [talib/_stream.pxi:73]() where the call uses `<int>(length) - 1` for both indices, compared to [talib/_func.pxi:202-206]() which uses `0` and `endidx`.

Sources: [talib/_stream.pxi:52-75](), [talib/_stream.pxi:185-216](), [talib/_func.pxi:183-208]()

## Usage Patterns

### Basic Usage: NumPy Arrays

The Streaming API accepts `numpy.ndarray` inputs and returns scalar values:

```python
import numpy as np
from talib import stream

# Example from tests/test_stream.py
close = np.array([1, 1, 2, 3, 5, 8, 13], dtype=float)

# Single-output function returns double
result = stream.MOM(close, timeperiod=1)
# result = 5.0

# Multi-output function returns tuple of doubles  
upper, middle, lower = stream.BBANDS(close, timeperiod=5)
```

### Pandas Series Support

The `_wrapper` function in [talib/__init__.py]() provides transparent pandas support:

```python
import pandas as pd
from talib import stream

# Pandas Series input (from tests/test_stream.py)
close = pd.Series([1, 1, 2, 3, 5, 8, 13])

# Returns scalar (not Series)
result = stream.MOM(close, timeperiod=1)  # returns 5.0
```

### Pattern Recognition Functions

Pattern recognition functions return integer values (-100, 0, or 100):

```python
import numpy as np
from talib import stream

# OHLC data
o = np.array([39.0, 39.0, ..., 40.32, 40.51, 38.09, 35.0])
h = np.array([40.84, 40.84, ..., 41.69, 40.84, 38.12, 35.5])
l = np.array([35.8, 35.8, ..., 39.26, 36.73, 33.37, 30.03])
c = np.array([40.29, 40.29, ..., 40.46, 37.08, 33.37, 30.03])

# Returns integer: -100 (bearish), 0 (no pattern), or 100 (bullish)
pattern = stream.CDL3BLACKCROWS(o, h, l, c)  # returns -100
```

### Real-Time Trading System Integration

| Scenario | Implementation | Memory Benefit |
|----------|----------------|----------------|
| Tick-by-tick updates | `stream.RSI(price_buffer, 14)` on each new tick | O(1) vs O(n) output |
| Multiple indicators | Call multiple `stream.*` functions | No array allocation per indicator |
| High-frequency systems | Direct scalar returns for immediate decisions | Reduces GC pressure |

### Lookback Period Handling

Streaming functions return `NaN` when insufficient data is available:

```python
a = np.array([1, 1, 2, 3, 5, 8, 13], dtype=float)

result = stream.MOM(a, timeperiod=7)  
# Returns NaN - needs 8 values (7 + 1 for calculation)

result = stream.MOM(a, timeperiod=6)  
# Returns 12.0 - has enough data
```

Sources: [tests/test_stream.py:7-23](), [tests/test_stream.py:25-41](), [tests/test_stream.py:43-51](), [README.md:534-548]()

## Available Functions

All ~200 TA-Lib indicators have streaming variants in [talib/_stream.pxi](). The functions support identical parameters to their Function API counterparts.

### Function Coverage by Category

| Category | Example Functions | Return Type | Implementation |
|----------|------------------|-------------|----------------|
| Overlap Studies | `stream_SMA`, `stream_EMA`, `stream_BBANDS` | `double` or tuple | [talib/_stream.pxi:52-541]() |
| Momentum | `stream_RSI`, `stream_MACD`, `stream_STOCH` | `double` or tuple | [talib/_stream.pxi:185-216]() |
| Volume | `stream_AD`, `stream_OBV`, `stream_ADOSC` | `double` | [talib/_stream.pxi:79-181]() |
| Volatility | `stream_ATR`, `stream_NATR`, `stream_TRANGE` | `double` | [talib/_stream.pxi:407-438]() |
| Pattern Recognition | `stream_CDL2CROWS`, `stream_CDLDOJI`, `stream_CDLHAMMER` | `int` | [talib/_stream.pxi:649-897]() |
| Price Transform | `stream_AVGPRICE`, `stream_MEDPRICE`, `stream_TYPPRICE` | `double` | [talib/_stream.pxi:442-474]() |
| Cycle | `stream_HT_DCPERIOD`, `stream_HT_SINE` | `double` or tuple | Throughout [talib/_stream.pxi]() |
| Statistics | `stream_BETA`, `stream_CORREL`, `stream_STDDEV` | `double` | [talib/_stream.pxi:545-574]() |
| Math Operations | `stream_ADD`, `stream_DIV`, `stream_MAX`, `stream_MIN` | `double` | [talib/_stream.pxi:115-142]() |

### Multi-Output Functions

Several streaming functions return tuples of values:

| Function | Return Type | Example |
|----------|-------------|---------|
| `stream_BBANDS` | `(upper, middle, lower)` | Three band values |
| `stream_MACD` | `(macd, signal, hist)` | Three indicator lines |
| `stream_STOCH` | `(slowk, slowd)` | Two stochastic values |
| `stream_AROON` | `(aroondown, aroonup)` | Two aroon values |

### Import and Access

All streaming functions are accessed through the `talib.stream` module:

```python
from talib import stream

# Direct function access
value = stream.SMA(close, 20)
rsi = stream.RSI(close, 14)
upper, middle, lower = stream.BBANDS(close, 20, 2.0, 2.0)
```

Sources: [talib/_stream.pxi:1-100](), [talib/_stream.pxi:507-541](), [README.md:570-736]()

## Performance and Limitations

### Memory Efficiency

The Streaming API reduces memory overhead by eliminating output array allocations:

| Operation | Function API | Streaming API | Savings |
|-----------|-------------|---------------|---------|
| SMA calculation (1000 elements) | Allocates 1000-element `np.ndarray` | Allocates 1 `double` scalar | 7,992 bytes |
| BBANDS (3 outputs) | 3 x 1000-element arrays | 3 scalar variables | 23,976 bytes |
| Pattern recognition | 1000-element `np.int32` array | 1 `int` scalar | 3,996 bytes |

See [talib/_func.pxi:121-129]() for array allocation vs [talib/_stream.pxi:43-45]() for scalar initialization.

### Computational Characteristics

While streaming functions still process full input arrays internally (the TA-Lib C library requires historical context), they optimize memory and return handling:

**Shared behavior:**
- Input validation: `check_array()` enforces double precision, 1D, C-contiguous
- Length checking: `check_length2/3/4()` validates consistency
- TA-Lib C calls: Same underlying `lib.TA_*` functions

**Streaming optimizations:**
- No `make_double_array()` or `make_int_array()` calls
- Direct scalar return without array indexing
- Single TA-Lib call with `startIdx = endIdx = length - 1`

### Known Limitations

| Limitation | Description | Workaround |
|-----------|-------------|------------|
| **Experimental API** | Subject to change in future releases | Pin version in production |
| **No historical values** | Returns only the latest value | Use Function API for historical analysis |
| **Full array requirement** | Needs complete price history for context | Cannot optimize away historical data |
| **Lookback period** | Returns `NaN` with insufficient data | Ensure buffer size exceeds lookback requirement |
| **No pandas output preservation** | Returns scalar, loses DataFrame structure | Use Function API for pandas integration |

### Use Case Decision Matrix

| Requirement | Recommended API |
|-------------|----------------|
| Historical chart plotting | Function API |
| Real-time trading signals | Streaming API |
| Backtesting with full history | Function API |
| Live tick processing | Streaming API |
| DataFrame output with index | Function API |
| Minimal memory footprint | Streaming API |

Sources: [README.md:529-532](), [talib/_stream.pxi:9-75](), [talib/_func.pxi:121-139]()

## Error Handling and Validation

The streaming functions implement the same validation and error handling as the Function API:

```mermaid
graph TD
    subgraph "Input Validation"
        ArrayCheck["Array type validation<br/>Must be double precision"]
        DimensionCheck["Dimension validation<br/>Must be 1D arrays"]
        LengthCheck["Length consistency<br/>All inputs same size"]
    end
    
    subgraph "TA-Lib Execution"
        TALibCall["TA-Lib C function call<br/>Latest value calculation"]
        RetCodeCheck["Return code validation<br/>_ta_check_success()"]
    end
    
    subgraph "Error Conditions"
        TypeError["TypeError<br/>Invalid array type"]
        ValueError["ValueError<br/>Dimension/length mismatch"]
        TALibError["TA-Lib error<br/>Computation failure"]
    end
    
    ArrayCheck --> TypeError
    DimensionCheck --> ValueError
    LengthCheck --> ValueError
    TALibCall --> RetCodeCheck
    RetCodeCheck --> TALibError
    
    style "Error Conditions" fill:#ffebee
```

Sources: [tools/generate_stream.py:217](), [tools/generate_stream.py:276]()

---

# Page: Data Format Support

# Data Format Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [Dockerfile](Dockerfile)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [setup.py](setup.py)
- [talib/__init__.py](talib/__init__.py)
- [tests/test_abstract.py](tests/test_abstract.py)
- [tests/test_func.py](tests/test_func.py)
- [tests/test_pandas.py](tests/test_pandas.py)
- [tests/test_polars.py](tests/test_polars.py)

</details>



## Purpose and Scope

This document describes how ta-lib-python provides transparent support for multiple data structure formats including NumPy arrays, Pandas Series/DataFrames, and Polars Series/DataFrames. All three APIs (Function, Abstract, and Streaming) share this compatibility layer, allowing users to work with their preferred data science library while benefiting from the high-performance TA-Lib C library underneath. For details about the three API paradigms themselves, see [Function API](#3.1), [Abstract API](#3.2), and [Streaming API](#3.3).

---

## Architecture Overview

The data format support is implemented through a decorator-based compatibility layer defined in [`talib/__init__.py:40-106`](). The `_wrapper` decorator intercepts all TA-Lib function calls, detects input types, converts them to NumPy arrays for processing, and reconstructs the original data structure type for outputs.

### Core Wrapper Mechanism

```mermaid
graph TB
    subgraph "User Code"
        USER_CALL["Function Call<br/>talib.SMA(series, 30)"]
    end
    
    subgraph "_wrapper Decorator"
        DETECT["Type Detection<br/>isinstance checks<br/>lines 44-54"]
        VALIDATE["Validation<br/>Mixed type check<br/>line 56-57"]
        CONVERT["Conversion to NumPy<br/>.to_numpy().astype(float)<br/>lines 60-74"]
        INDEX_SAVE["Index Preservation<br/>(pandas only)<br/>lines 67-69"]
    end
    
    subgraph "C Extension Processing"
        FUNC_CALL["func(*_args, **_kwds)<br/>line 80"]
        TALIB_C["TA-Lib C Library<br/>Calculation"]
    end
    
    subgraph "Result Reconstruction"
        CHECK_STREAM["Check Streaming Result<br/>lines 82-86"]
        REBUILD["Rebuild Original Type<br/>lines 89-99"]
        RETURN["Return to User"]
    end
    
    USER_CALL --> DETECT
    DETECT --> VALIDATE
    VALIDATE --> CONVERT
    CONVERT --> INDEX_SAVE
    INDEX_SAVE --> FUNC_CALL
    FUNC_CALL --> TALIB_C
    TALIB_C --> CHECK_STREAM
    CHECK_STREAM --> REBUILD
    REBUILD --> RETURN
```

**Sources:** [talib/__init__.py:40-106]()

---

## Supported Input Types

The wrapper supports three data structure ecosystems, detected at runtime through conditional imports:

| Data Type | Import Check | Detection Variable | Conversion Method |
|-----------|-------------|-------------------|-------------------|
| NumPy | Built-in requirement | N/A (default) | Pass through |
| Pandas | `from pandas import Series` | `_pd_Series` | `.to_numpy().astype(float)` |
| Polars | `from polars import Series` | `_pl_Series` | `.to_numpy().astype(float)` |

### Import Detection Logic

```mermaid
graph TD
    START["Module Import<br/>talib/__init__.py"]
    
    TRY_POLARS["Try Import<br/>from polars import Series<br/>lines 8-20"]
    TRY_PANDAS["Try Import<br/>from pandas import Series<br/>lines 24-36"]
    
    POLARS_OK{"Import<br/>Success?"}
    PANDAS_OK{"Import<br/>Success?"}
    
    SET_PL_SERIES["_pl_Series = polars.Series"]
    SET_PL_NONE["_pl_Series = None"]
    SET_PD_SERIES["_pd_Series = pandas.Series"]
    SET_PD_NONE["_pd_Series = None"]
    
    CHECK_WRAPPER{"Either<br/>Available?"}
    CREATE_WRAPPER["Create _wrapper decorator<br/>lines 40-104"]
    NO_WRAPPER["_wrapper = lambda x: x<br/>line 106"]
    
    START --> TRY_POLARS
    TRY_POLARS --> POLARS_OK
    POLARS_OK -->|Yes| SET_PL_SERIES
    POLARS_OK -->|No| SET_PL_NONE
    
    SET_PL_SERIES --> TRY_PANDAS
    SET_PL_NONE --> TRY_PANDAS
    
    TRY_PANDAS --> PANDAS_OK
    PANDAS_OK -->|Yes| SET_PD_SERIES
    PANDAS_OK -->|No| SET_PD_NONE
    
    SET_PD_SERIES --> CHECK_WRAPPER
    SET_PD_NONE --> CHECK_WRAPPER
    
    CHECK_WRAPPER -->|Yes| CREATE_WRAPPER
    CHECK_WRAPPER -->|No| NO_WRAPPER
```

**Sources:** [talib/__init__.py:6-106]()

---

## Type Detection and Conversion Flow

### Runtime Type Detection

For each function call, the wrapper examines all positional and keyword arguments to determine which data structure ecosystem is in use:

```mermaid
graph LR
    ARGS["Function Arguments<br/>*args, **kwds"]
    
    CHECK_PL["Check for Polars<br/>any(isinstance(arg, _pl_Series))<br/>lines 44-48"]
    CHECK_PD["Check for Pandas<br/>any(isinstance(arg, _pd_Series))<br/>lines 50-54"]
    
    VALIDATE{"Mixed<br/>Types?"}
    ERROR["raise Exception<br/>'Cannot mix polars and pandas'<br/>lines 56-57"]
    
    CONVERT_PL["Convert Polars to NumPy<br/>lines 60-64"]
    CONVERT_PD["Convert Pandas to NumPy<br/>+ Extract index<br/>lines 66-74"]
    USE_NATIVE["Use args as-is<br/>lines 76-78"]
    
    ARGS --> CHECK_PL
    ARGS --> CHECK_PD
    
    CHECK_PL --> VALIDATE
    CHECK_PD --> VALIDATE
    
    VALIDATE -->|Yes| ERROR
    VALIDATE -->|No, Polars| CONVERT_PL
    VALIDATE -->|No, Pandas| CONVERT_PD
    VALIDATE -->|No, NumPy| USE_NATIVE
```

**Sources:** [talib/__init__.py:44-78]()

### Conversion to Float64 NumPy Arrays

All non-NumPy inputs are normalized to `float64` NumPy arrays, which is the only data type the underlying TA-Lib C library accepts:

**Polars Conversion** ([talib/__init__.py:60-64]()):
```python
_args = [arg.to_numpy().astype(float) if isinstance(arg, _pl_Series) else
         arg for arg in args]
_kwds = {k: v.to_numpy().astype(float) if isinstance(v, _pl_Series) else
            v for k, v in kwds.items()}
```

**Pandas Conversion with Index Extraction** ([talib/__init__.py:66-74]()):
```python
index = next(arg.index
             for arg in chain(args, kwds.values())
             if isinstance(arg, _pd_Series))

_args = [arg.to_numpy().astype(float) if isinstance(arg, _pd_Series) else
         arg for arg in args]
_kwds = {k: v.to_numpy().astype(float) if isinstance(v, _pd_Series) else
            v for k, v in kwds.items()}
```

**Key Implementation Detail:** For Pandas, the wrapper extracts and preserves the index from the first Series it encounters ([talib/__init__.py:67-69]()). This index is later used to reconstruct output Series with matching indices.

**Sources:** [talib/__init__.py:60-74]()

---

## Output Reconstruction

After the TA-Lib C function executes and returns NumPy arrays, the wrapper reconstructs the original data structure type.

### Streaming Function Detection

The wrapper first checks whether the result is from a streaming function (which returns scalar values rather than arrays):

```mermaid
graph TD
    RESULT["Function Result<br/>line 80"]
    
    EXTRACT{"Result<br/>is tuple?"}
    FIRST_TUPLE["first_result = result[0]<br/>line 83"]
    FIRST_SINGLE["first_result = result<br/>line 83"]
    
    CHECK_LEN["is_streaming_fn_result =<br/>not hasattr(first_result, '__len__')<br/>line 84"]
    
    IS_STREAM{"Streaming<br/>result?"}
    RETURN_AS_IS["return result<br/>line 86"]
    PROCEED["Proceed to reconstruction"]
    
    RESULT --> EXTRACT
    EXTRACT -->|Yes| FIRST_TUPLE
    EXTRACT -->|No| FIRST_SINGLE
    
    FIRST_TUPLE --> CHECK_LEN
    FIRST_SINGLE --> CHECK_LEN
    
    CHECK_LEN --> IS_STREAM
    IS_STREAM -->|Yes| RETURN_AS_IS
    IS_STREAM -->|No| PROCEED
```

Streaming functions return scalars (single float values) rather than arrays, so they bypass the reconstruction logic and are returned directly ([talib/__init__.py:82-86]()).

**Sources:** [talib/__init__.py:82-86]()

### Data Structure Reconstruction

For non-streaming results (array outputs), the wrapper reconstructs the appropriate data structure:

```mermaid
graph TD
    RESULT["NumPy Array Result(s)"]
    
    TYPE_CHECK{"Input<br/>Type?"}
    
    TUPLE_PL{"Tuple of<br/>arrays?"}
    SINGLE_PL["return _pl_Series(result)<br/>line 93"]
    MULTI_PL["return tuple(_pl_Series(arr)<br/>for arr in result)<br/>line 91"]
    
    TUPLE_PD{"Tuple of<br/>arrays?"}
    SINGLE_PD["return _pd_Series(result, index=index)<br/>line 99"]
    MULTI_PD["return tuple(_pd_Series(arr, index=index)<br/>for arr in result)<br/>line 97"]
    
    RETURN_NP["return result<br/>(NumPy arrays)<br/>line 102"]
    
    RESULT --> TYPE_CHECK
    
    TYPE_CHECK -->|Polars| TUPLE_PL
    TUPLE_PL -->|Yes| MULTI_PL
    TUPLE_PL -->|No| SINGLE_PL
    
    TYPE_CHECK -->|Pandas| TUPLE_PD
    TUPLE_PD -->|Yes| MULTI_PD
    TUPLE_PD -->|No| SINGLE_PD
    
    TYPE_CHECK -->|NumPy| RETURN_NP
```

### Pandas Index Restoration

For Pandas outputs, the preserved index from the input Series is reattached to maintain data alignment:

| Input | Preserved | Output Reconstruction |
|-------|-----------|----------------------|
| `pd.Series([1,2,3], index=['a','b','c'])` | `index=['a','b','c']` | `pd.Series(result_array, index=['a','b','c'])` |
| Multiple Series with same index | First encountered index | All outputs use same index |

This ensures that if a user passes in a Pandas Series with a datetime index or custom labels, the output Series maintains that same index structure ([talib/__init__.py:97-99]()).

**Sources:** [talib/__init__.py:89-102]()

---

## Function Wrapping Application

The `_wrapper` decorator is applied to all ~150 TA-Lib functions across both the Function API and Streaming API:

### Function API Wrapping

```mermaid
graph LR
    IMPORT["Import functions<br/>from _ta_lib<br/>line 122"]
    
    ITERATE["For each function<br/>in __TA_FUNCTION_NAMES__<br/>line 123"]
    
    WRAP["wrapped_func =<br/>_wrapper(getattr(func, func_name))<br/>line 124"]
    
    SET_MODULE["setattr(func, func_name, wrapped_func)<br/>line 125"]
    
    SET_GLOBAL["globals()[func_name] = wrapped_func<br/>line 126"]
    
    IMPORT --> ITERATE
    ITERATE --> WRAP
    WRAP --> SET_MODULE
    SET_MODULE --> SET_GLOBAL
```

**Sources:** [talib/__init__.py:122-126]()

### Streaming API Wrapping

```mermaid
graph LR
    STREAM_NAMES["stream_func_names =<br/>['stream_%s' % fname]<br/>line 128"]
    
    IMPORT_STREAM["Import stream module<br/>line 129"]
    
    ITERATE["For each stream function<br/>line 130"]
    
    WRAP["wrapped_func =<br/>_wrapper(getattr(stream, func_name))<br/>line 131"]
    
    SET_MODULE["setattr(stream, func_name, wrapped_func)<br/>line 132"]
    
    SET_GLOBAL["globals()[stream_func_name] = wrapped_func<br/>line 133"]
    
    STREAM_NAMES --> IMPORT_STREAM
    IMPORT_STREAM --> ITERATE
    ITERATE --> WRAP
    WRAP --> SET_MODULE
    SET_MODULE --> SET_GLOBAL
```

**Sources:** [talib/__init__.py:128-133]()

---

## Special Cases and Error Handling

### Mixed Type Prevention

The wrapper explicitly prevents mixing Pandas and Polars types in the same function call:

```python
if use_pl and use_pd:
    raise Exception("Cannot mix polars and pandas")
```

This validation occurs at [talib/__init__.py:56-57]() and prevents ambiguity about which output type to generate.

### Streaming Function Bypass

Streaming functions return scalar values (single floats) rather than arrays. The wrapper detects this by checking if the result has a `__len__` attribute ([talib/__init__.py:84]()):

```python
is_streaming_fn_result = not hasattr(first_result, '__len__')
```

If `True`, the result is returned as-is without reconstruction ([talib/__init__.py:86]()), preserving the scalar nature of streaming outputs.

### Optional Dependency Handling

If neither Pandas nor Polars is installed, the wrapper becomes a no-op pass-through ([talib/__init__.py:106]()):

```python
_wrapper = lambda x: x
```

This ensures that users who only need NumPy support don't pay any overhead for the compatibility layer.

**Sources:** [talib/__init__.py:56-57](), [talib/__init__.py:82-86](), [talib/__init__.py:106]()

---

## Complete Data Flow Example

Here's the complete flow for a typical function call with Pandas input:

```mermaid
sequenceDiagram
    participant User
    participant wrapper as _wrapper decorator
    participant func as TA-Lib Function
    participant C as TA-Lib C Library
    
    User->>wrapper: talib.SMA(pd_series, 30)
    
    Note over wrapper: Type Detection (lines 44-54)
    wrapper->>wrapper: isinstance(pd_series, _pd_Series) → True
    
    Note over wrapper: Index Extraction (lines 67-69)
    wrapper->>wrapper: index = pd_series.index
    
    Note over wrapper: Conversion (lines 71-74)
    wrapper->>wrapper: numpy_array = pd_series.to_numpy().astype(float)
    
    wrapper->>func: func(numpy_array, 30)
    func->>C: TA_SMA(numpy_array, 30)
    C-->>func: result_array (NumPy)
    func-->>wrapper: result_array
    
    Note over wrapper: Streaming Check (lines 82-86)
    wrapper->>wrapper: hasattr(result_array, '__len__') → True
    
    Note over wrapper: Reconstruction (lines 95-99)
    wrapper->>wrapper: pd.Series(result_array, index=index)
    
    wrapper-->>User: pd.Series with original index
```

**Sources:** [talib/__init__.py:40-106]()

---

## Usage Examples from Documentation

The README demonstrates this transparent compatibility:

### NumPy Usage
```python
import numpy as np
import talib

close = np.random.random(100)
output = talib.SMA(close)  # Returns np.ndarray
```

### Pandas Usage
```python
import pandas as pd
import talib

close = pd.Series(np.random.random(100))
output = talib.SMA(close)  # Returns pd.Series with same index
```

### Polars Usage
```python
import polars as pl
import talib

close = pl.Series(np.random.random(100))
output = talib.SMA(close)  # Returns pl.Series
```

All three examples call the same `talib.SMA` function but receive output in their respective formats, thanks to the `_wrapper` decorator's transparent conversion logic.

**Sources:** [README.md:407-409](), [README.md:397-526]()

---

## Implementation Summary

| Component | Location | Responsibility |
|-----------|----------|---------------|
| Import Detection | [talib/__init__.py:6-36]() | Detect available data libraries |
| `_wrapper` Decorator | [talib/__init__.py:40-104]() | Core conversion logic |
| Type Detection | [talib/__init__.py:44-54]() | Identify input types |
| Conversion Logic | [talib/__init__.py:60-74]() | Convert to NumPy float64 |
| Index Preservation | [talib/__init__.py:67-69]() | Save Pandas index |
| Streaming Detection | [talib/__init__.py:82-86]() | Detect scalar results |
| Output Reconstruction | [talib/__init__.py:89-102]() | Rebuild original types |
| Function Wrapping | [talib/__init__.py:122-133]() | Apply to all functions |

The data format support system is a critical layer that enables ta-lib-python to integrate seamlessly with the broader Python data science ecosystem while maintaining the performance benefits of the underlying C library. By automatically detecting, converting, and reconstructing data structures, users can choose their preferred framework without sacrificing functionality or performance.

---

# Page: Technical Indicators

# Technical Indicators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [CHANGELOG](CHANGELOG)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [talib/_func.pxi](talib/_func.pxi)
- [talib/_stream.pxi](talib/_stream.pxi)

</details>



The ta-lib-python wrapper provides access to over 200 technical analysis functions from the TA-Lib C library. These functions are organized into 10 functional categories and are accessible through three API paradigms: Function API, Abstract API, and Streaming API.

This page provides a comprehensive reference to all available indicators, their organization into functional categories, naming conventions, parameter patterns, and typical usage. The indicators span traditional technical analysis (moving averages, oscillators), candlestick pattern recognition, statistical functions, and mathematical operations.

**Indicator Library Structure**
```mermaid
graph TB
    TALIB["TA-Lib C Library<br/>~200 technical analysis functions"]
    
    subgraph "Price-Based Analysis"
        OS["Overlap Studies<br/>17 functions<br/>SMA, EMA, BBANDS"]
        MI["Momentum Indicators<br/>30 functions<br/>RSI, MACD, STOCH"]
        VOL["Volatility Indicators<br/>3 functions<br/>ATR, NATR, TRANGE"]
        PT["Price Transform<br/>4 functions<br/>AVGPRICE, TYPPRICE"]
    end
    
    subgraph "Volume and Pattern Analysis"
        VI["Volume Indicators<br/>3 functions<br/>AD, ADOSC, OBV"]
        PR["Pattern Recognition<br/>61 functions<br/>CDLDOJI, CDLHAMMER"]
    end
    
    subgraph "Advanced Analysis"
        CI["Cycle Indicators<br/>5 functions<br/>HT_DCPERIOD, HT_SINE"]
        SF["Statistic Functions<br/>9 functions<br/>BETA, CORREL, STDDEV"]
    end
    
    subgraph "Mathematical Operations"
        MT["Math Transform<br/>15 functions<br/>ACOS, ASIN, LOG, SQRT"]
        MO["Math Operators<br/>11 functions<br/>ADD, SUB, MULT, DIV"]
    end
    
    TALIB --> OS
    TALIB --> MI
    TALIB --> VOL
    TALIB --> PT
    TALIB --> VI
    TALIB --> PR
    TALIB --> CI
    TALIB --> SF
    TALIB --> MT
    TALIB --> MO
```

**Sources:** [README.md:1-31](), [README.md:550-750]()

Related topics: [Indicator Categories](#4.1), [Common Usage Patterns](#4.2), [APIs](#3)
</old_str>

<old_str>
## Discovering Available Indicators

The library provides functions to programmatically list all available indicators and their functional groupings.

```python
import talib

# Get list of all function names
all_functions = talib.get_functions()
print(f"Total indicators: {len(all_functions)}")
# Returns: ['ACOS', 'AD', 'ADD', 'ADOSC', 'ADX', 'ADXR', ...]

# Get functions organized by group
function_groups = talib.get_function_groups()
for group_name, function_names in function_groups.items():
    print(f"\n{group_name} ({len(function_names)} functions):")
    for func_name in function_names:
        print(f"  - {func_name}")

# Example output:
# Overlap Studies (17 functions):
#   - BBANDS
#   - DEMA
#   - EMA
#   ...
```

The `get_function_groups()` function returns a dictionary mapping category names to lists of function names, making it easy to discover indicators by purpose.

**Sources:** [README.md:556-568]()
</old_str>
<new_str>
## Category Overview

The technical indicators are organized into 10 functional categories. Each category serves a distinct purpose in market analysis, and complete function listings for each category are provided in [Indicator Categories](#4.1).

| Category | Function Count | Typical Inputs | Output Type | Primary Purpose |
|----------|----------------|----------------|-------------|-----------------|
| **Overlap Studies** | 17 | Close or OHLC | Real arrays | Trend-following, moving averages, bands |
| **Momentum Indicators** | 30 | Close or HLC | Real arrays | Oscillators, divergence, strength |
| **Volume Indicators** | 3 | OHLCV | Real arrays | Volume-price relationship analysis |
| **Volatility Indicators** | 3 | HLC | Real arrays | Risk measurement, volatility bands |
| **Price Transform** | 4 | OHLC | Real arrays | Price averaging formulas |
| **Cycle Indicators** | 5 | Close | Real/Integer | Market cycle detection (Hilbert Transform) |
| **Pattern Recognition** | 61 | OHLC | Integer arrays | Candlestick pattern identification |
| **Statistic Functions** | 9 | Any price data | Real arrays | Mathematical and statistical calculations |
| **Math Transform** | 15 | Any array | Real arrays | Trigonometric and logarithmic operations |
| **Math Operators** | 11 | Any arrays | Real arrays | Arithmetic operations on arrays |

**Sources:** [README.md:570-750]()

### Key Characteristics by Category

**Price-Based Indicators** (Overlap, Momentum, Volatility)
- Most widely used for technical analysis
- Typically require close prices or OHLC data
- Output continuous real values for charting
- Examples: `SMA(close, 20)`, `RSI(close, 14)`, `ATR(high, low, close, 14)`

**Pattern Recognition** (61 functions)
- Largest single category
- All require OHLC data
- Output integer values: -100 (bearish), 0 (no pattern), +100 (bullish)
- All function names prefixed with `CDL`
- Examples: `CDLDOJI(open, high, low, close)`, `CDLHAMMER(open, high, low, close)`

**Advanced Analysis** (Cycle, Statistics)
- Specialized mathematical techniques
- Cycle indicators use Hilbert Transform (`HT_` prefix)
- Statistical functions for correlation, regression, variance
- Examples: `HT_DCPERIOD(close)`, `BETA(high, low, 5)`, `CORREL(high, low, 30)`

**Utility Functions** (Math Transform, Math Operators)
- Support functions for custom calculations
- Allow building composite indicators
- Examples: `ADD(array1, array2)`, `SQRT(close)`, `LOG10(volume)`

**Sources:** [README.md:580-750](), [talib/_func.pxi:144-end]()

## Naming Conventions

All indicator functions follow consistent naming patterns across the three API paradigms (Function, Abstract, Streaming). Understanding these patterns helps identify indicator types and locate related functions.

**Naming Pattern Categories**
```mermaid
graph TB
    NAMES["All Function Names"]
    
    subgraph "Pattern Types"
        STANDARD["Standard Names<br/>65 functions<br/>SMA, RSI, MACD, ADX"]
        CDL["CDL Prefix<br/>61 functions<br/>CDLDOJI, CDLHAMMER"]
        HT["HT_ Prefix<br/>5 functions<br/>HT_DCPERIOD, HT_SINE"]
        MATH["Math Functions<br/>26 functions<br/>ACOS, ADD, SQRT"]
    end
    
    subgraph "API Access Patterns"
        FUNC["Function API<br/>talib.SMA(close, 20)"]
        ABS["Abstract API<br/>Function('SMA')(inputs, 20)"]
        STREAM["Streaming API<br/>stream.SMA(close, 20)"]
    end
    
    NAMES --> STANDARD
    NAMES --> CDL
    NAMES --> HT
    NAMES --> MATH
    
    STANDARD --> FUNC
    STANDARD --> ABS
    STANDARD --> STREAM
    
    CDL --> FUNC
    CDL --> ABS
    CDL --> STREAM
```

**Sources:** [README.md:397-548](), [README.md:570-735]()

### Naming Pattern Rules

| Prefix/Pattern | Count | Description | Examples | Output Type |
|----------------|-------|-------------|----------|-------------|
| **Standard** | ~65 | No special prefix, descriptive abbreviation | `SMA`, `EMA`, `RSI`, `MACD`, `BBANDS`, `STOCH` | Real arrays or tuples |
| **CDL*** | 61 | Candlestick pattern detection | `CDLDOJI`, `CDLHAMMER`, `CDL2CROWS`, `CDLENGULFING` | Integer arrays (-100, 0, 100) |
| **HT_*** | 5 | Hilbert Transform cycle analysis | `HT_DCPERIOD`, `HT_SINE`, `HT_TRENDLINE`, `HT_PHASOR` | Real or integer arrays |
| **Math** | ~26 | Trigonometric, arithmetic, logarithmic | `ACOS`, `ADD`, `SQRT`, `LOG10`, `MAX`, `MIN` | Real arrays |

**Important:** All function names are case-sensitive and must be **UPPERCASE**. `talib.SMA()` works, but `talib.sma()` will raise an error.

**Sources:** [README.md:570-735](), [talib/_func.pxi:144-end]()

### Name Interpretation Guide

Function names generally describe their purpose or the technique used:

- **Abbreviations**: Most standard indicators use well-known abbreviations
  - `SMA` = Simple Moving Average
  - `EMA` = Exponential Moving Average  
  - `RSI` = Relative Strength Index
  - `MACD` = Moving Average Convergence Divergence
  - `ATR` = Average True Range

- **Descriptive Names**: Some use descriptive words
  - `AROON` = Aroon indicator
  - `WILLR` = Williams' %R
  - `STOCH` = Stochastic
  - `BBANDS` = Bollinger Bands

- **Pattern Names**: Candlestick patterns describe the visual formation
  - `CDLDOJI` = Doji pattern (open equals close)
  - `CDLHAMMER` = Hammer pattern (small body, long lower shadow)
  - `CDL3BLACKCROWS` = Three Black Crows (bearish reversal)

**Sources:** [README.md:580-735]()

## Indicator Categories

The TA-Lib library organizes technical indicators into seven main functional groups, each serving different analytical purposes in financial market analysis.

```mermaid
graph TB
    subgraph "TA-Lib Indicator Categories"
        OS["Overlap Studies<br/>Price-based moving averages<br/>and trend-following indicators"]
        MI["Momentum Indicators<br/>Oscillators measuring<br/>price momentum and strength"]
        VI["Volume Indicators<br/>Volume-price relationship<br/>analysis tools"]
        VOL["Volatility Indicators<br/>Market volatility and<br/>risk measurement tools"]
        PT["Price Transform<br/>Price averaging and<br/>transformation functions"]
        CI["Cycle Indicators<br/>Hilbert Transform-based<br/>cycle analysis tools"]
        PR["Pattern Recognition<br/>Candlestick pattern<br/>identification functions"]
        SF["Statistic Functions<br/>Mathematical and<br/>statistical calculations"]
    end
    
    OS --> Examples1["SMA, EMA, BBANDS<br/>KAMA, SAR, T3"]
    MI --> Examples2["RSI, MACD, STOCH<br/>ADX, CCI, MOM"]
    VI --> Examples3["AD, ADOSC, OBV"]
    VOL --> Examples4["ATR, NATR, TRANGE"]
    PT --> Examples5["AVGPRICE, MEDPRICE<br/>TYPPRICE, WCLPRICE"]
    CI --> Examples6["HT_DCPERIOD, HT_SINE<br/>HT_TRENDLINE, HT_PHASOR"]
    PR --> Examples7["CDL2CROWS, CDLDOJI<br/>CDLHAMMER, CDLENGULFING"]
    SF --> Examples8["BETA, CORREL<br/>LINEARREG, STDDEV"]
```

**Sources:** [README.md:563-735](), [talib/_ta_lib.pyi:6-1000]()

### Indicator Distribution

The following table shows the distribution and key characteristics of each indicator category:

| Category | Count | Input Types | Output Types | Key Features |
|----------|-------|-------------|--------------|--------------|
| Overlap Studies | 17 | OHLC, Close | Real arrays | Trend-following, smoothing |
| Momentum Indicators | 30 | OHLCV combinations | Real arrays, tuples | Oscillators, divergence analysis |
| Volume Indicators | 3 | OHLCV | Real arrays | Volume-price relationships |
| Volatility Indicators | 3 | HLC | Real arrays | Risk and volatility measurement |
| Price Transform | 4 | OHLC combinations | Real arrays | Price averaging formulas |
| Cycle Indicators | 5 | Close only | Real/integer arrays | Hilbert Transform analysis |
| Pattern Recognition | 61 | OHLC | Integer arrays (-100, 0, 100) | Candlestick pattern detection |
| Statistic Functions | 9 | Various | Real arrays | Mathematical calculations |

**Sources:** [README.md:573-735](), [talib/_func.pxi:144-end]()

## Function Signatures and Parameters

Technical indicator functions accept various combinations of input arrays and parameters. Understanding common signature patterns helps with using the indicator library effectively.

**Common Function Signature Patterns**
```mermaid
graph TB
    subgraph "Single Input Functions"
        S1["talib.SMA(real, timeperiod=30)"]
        S2["talib.RSI(real, timeperiod=14)"]
        S3["talib.ROC(real, timeperiod=10)"]
    end
    
    subgraph "Dual Input Functions"
        D1["talib.AROON(high, low, timeperiod=14)"]
        D2["talib.BETA(real0, real1, timeperiod=5)"]
        D3["talib.ADD(real0, real1)"]
    end
    
    subgraph "Triple Input Functions (HLC)"
        T1["talib.ADX(high, low, close, timeperiod=14)"]
        T2["talib.CCI(high, low, close, timeperiod=14)"]
        T3["talib.ATR(high, low, close, timeperiod=14)"]
    end
    
    subgraph "Quad Input Functions (OHLC)"
        Q1["talib.CDLDOJI(open, high, low, close)"]
        Q2["talib.BOP(open, high, low, close)"]
        Q3["talib.AVGPRICE(open, high, low, close)"]
    end
    
    subgraph "Five Input Functions (OHLCV)"
        F1["talib.AD(high, low, close, volume)"]
        F2["talib.ADOSC(high, low, close, volume, fastperiod, slowperiod)"]
    end
```

**Sources:** [README.md:412-437](), [talib/_func.pxi:144-600]()

### Parameter Types

Most indicators accept one or more of these parameter types:

| Parameter Name | Type | Purpose | Typical Range | Example Functions |
|----------------|------|---------|---------------|-------------------|
| `timeperiod` | `int` | Number of periods for calculation | 2-200, default varies | `SMA`, `RSI`, `ADX`, `ATR` |
| `fastperiod` | `int` | Fast period for dual-period indicators | 2-100, default ~12 | `MACD`, `APO`, `PPO` |
| `slowperiod` | `int` | Slow period for dual-period indicators | 5-200, default ~26 | `MACD`, `APO`, `STOCH` |
| `matype` | `int` | Moving average type (0-8) | See MA_Type enum | `BBANDS`, `STOCH`, `APO` |
| `nbdevup` / `nbdevdn` | `double` | Standard deviation multipliers | 0.0-10.0, default 2.0 | `BBANDS`, `ACCBANDS` |
| `penetration` | `double` | Penetration threshold | 0.0-1.0, default ~0.3 | `CDLABANDONEDBABY`, `CDLDARKCLOUDCOVER` |

**Default Parameter Behavior**: Most parameters have sensible defaults. If omitted or set to their sentinel values (e.g., `-2**31` for integers, `-4e37` for floats), the TA-Lib C library applies its default values. Common defaults include:
- `timeperiod=14` for most single-period indicators
- `timeperiod=30` for some moving averages
- `fastperiod=12, slowperiod=26` for MACD
- `nbdevup=2.0, nbdevdn=2.0` for Bollinger Bands

**Sources:** [talib/_func.pxi:144-700](), [README.md:425-437]()

### MA_Type Enumeration

Many indicators accept a `matype` parameter specifying the moving average calculation method:

```python
from talib import MA_Type

# Available moving average types
MA_Type.SMA = 0      # Simple Moving Average
MA_Type.EMA = 1      # Exponential Moving Average  
MA_Type.WMA = 2      # Weighted Moving Average
MA_Type.DEMA = 3     # Double Exponential Moving Average
MA_Type.TEMA = 4     # Triple Exponential Moving Average
MA_Type.TRIMA = 5    # Triangular Moving Average
MA_Type.KAMA = 6     # Kaufman Adaptive Moving Average
MA_Type.MAMA = 7     # MESA Adaptive Moving Average
MA_Type.T3 = 8       # Triple Exponential Moving Average (T3)

# Example: Bollinger Bands with EMA instead of default SMA
upper, middle, lower = talib.BBANDS(close, timeperiod=20, matype=MA_Type.EMA)

# Example: APO with T3 moving average
apo = talib.APO(close, fastperiod=12, slowperiod=26, matype=MA_Type.T3)
```

**Sources:** [README.md:421-431]()

## Input and Output Patterns

Technical indicators follow predictable patterns for inputs and outputs, which helps with understanding and using the complete indicator library.

**Common Input/Output Patterns**
```mermaid
graph TB
    subgraph "Single Input Indicators"
        SI["Single price array"]
        SI_EX["SMA(close)<br/>RSI(close)<br/>MOM(close)"]
    end
    
    subgraph "OHLC Input Indicators"
        OHLC["Open, High, Low, Close"]
        OHLC_EX["CDL2CROWS(o,h,l,c)<br/>CDLDOJI(o,h,l,c)"]
    end
    
    subgraph "HLC Input Indicators"
        HLC["High, Low, Close"]
        HLC_EX["ADX(h,l,c)<br/>ATR(h,l,c)<br/>CCI(h,l,c)"]
    end
    
    subgraph "Single Output"
        SO["Single numpy array"]
        SO_EX["SMA -> array<br/>RSI -> array"]
    end
    
    subgraph "Multiple Output"
        MO["Tuple of arrays"]
        MO_EX["BBANDS -> (upper, mid, lower)<br/>MACD -> (macd, signal, hist)"]
    end
    
    SI --> SI_EX
    OHLC --> OHLC_EX
    HLC --> HLC_EX
    SO --> SO_EX
    MO --> MO_EX
```

**Sources:** [README.md:412-437](), [talib/_func.pxi:144-1860]()

### Output Type Classification

| Output Type | Description | Return Value | Example Functions |
|-------------|-------------|--------------|-------------------|
| Single Real | One floating-point array | `np.ndarray` | `SMA`, `EMA`, `RSI`, `ADX` |
| Multiple Real | Multiple floating-point arrays | `tuple[np.ndarray, ...]` | `BBANDS` (3), `MACD` (3), `STOCH` (2) |
| Integer | Pattern detection flags | `np.ndarray` of int32 | All `CDL*` functions (-100, 0, 100) |

**Sources:** [talib/_func.pxi:121-139]()

## Parameter Types

Technical indicators accept various parameter types that control calculation behavior. Understanding these parameter patterns helps with using the complete indicator library efficiently.

### Common Parameter Types

| Parameter | Type | Purpose | Example Functions |
|-----------|------|---------|-------------------|
| `timeperiod` | `int` | Number of periods for calculation | `SMA`, `RSI`, `ADX`, `ATR` |
| `fastperiod` / `slowperiod` | `int` | Dual period specifications | `MACD`, `APO`, `PPO`, `STOCH` |
| `matype` | `int` | Moving average type (0-8) | `BBANDS`, `APO`, `STOCH` |
| `nbdevup` / `nbdevdn` | `float` | Standard deviation multipliers | `BBANDS` |
| `penetration` | `float` | Penetration threshold for patterns | `CDLABANDONEDBABY`, `CDLDARKCLOUDCOVER` |

**Sources:** [README.md:412-437]()

### MA_Type Enumeration Values

Many indicators accept a `matype` parameter using the `MA_Type` enumeration:

```python
from talib import MA_Type

# Available moving average types
MA_Type.SMA = 0      # Simple Moving Average
MA_Type.EMA = 1      # Exponential Moving Average  
MA_Type.WMA = 2      # Weighted Moving Average
MA_Type.DEMA = 3     # Double Exponential Moving Average
MA_Type.TEMA = 4     # Triple Exponential Moving Average
MA_Type.TRIMA = 5    # Triangular Moving Average
MA_Type.KAMA = 6     # Kaufman Adaptive Moving Average
MA_Type.MAMA = 7     # MESA Adaptive Moving Average
MA_Type.T3 = 8       # Triple Exponential Moving Average (T3)

# Example usage
upper, middle, lower = talib.BBANDS(close, matype=MA_Type.EMA)
```

**Sources:** [README.md:421-431]()


## Usage with Different Data Types

While indicators fundamentally operate on NumPy arrays, the wrapper layer provides transparent support for pandas and polars data structures through the `_wrapper` function in [talib/__init__.py]().

```python
import numpy as np
import pandas as pd
import talib

# NumPy array (native)
close_np = np.random.random(100)
sma_np = talib.SMA(close_np, timeperiod=20)  # Returns np.ndarray

# Pandas Series (automatically converted)
close_pd = pd.Series(close_np)
sma_pd = talib.SMA(close_pd, timeperiod=20)  # Returns pd.Series with same index

# The conversion is transparent:
# 1. Input pd.Series -> converted to np.ndarray
# 2. Indicator calculated on np.ndarray  
# 3. Output np.ndarray -> converted back to pd.Series
# 4. Original index preserved
```

This wrapper behavior is documented in detail in [Data Format Support](#3.4).

**Sources:** [README.md:397-437]()

## Next Steps

- **[Indicator Categories](#4.1)** - Complete listings of all functions in each category with descriptions and parameter details
- **[Common Usage Patterns](#4.2)** - Practical examples showing typical usage patterns with real market data scenarios
- **[APIs](#3)** - Learn about the three API paradigms for accessing indicators (Function, Abstract, Streaming)
- **[Function API](#3.1)** - Direct function call interface with NumPy arrays
- **[Abstract API](#3.2)** - Dynamic instantiation with DataFrame support

## Lookback Periods and Output Structure

All technical indicators require a minimum number of historical data points (the "lookback period") before they can produce valid output values. Understanding lookback behavior is essential for correct interpretation of indicator results.

**Lookback Period Behavior**
```mermaid
graph LR
    subgraph "Input Array (100 elements)"
        I["close[0...99]"]
    end
    
    subgraph "Indicator Calculation"
        LOOKBACK["SMA(close, timeperiod=30)<br/>Requires 29 prior values"]
    end
    
    subgraph "Output Array Structure"
        NAN_REGION["Indices 0-28: NaN<br/>(Insufficient data)"]
        VALID_REGION["Indices 29-99: Valid values<br/>(Sufficient history)"]
    end
    
    I --> LOOKBACK
    LOOKBACK --> NAN_REGION
    LOOKBACK --> VALID_REGION
```

**Sources:** [README.md:439-466](), [talib/_func.pxi:59-140]()

### Understanding Lookback Requirements

The lookback period varies by indicator and its parameters:

```python
import numpy as np
import talib

close = np.random.random(100)

# Example 1: SMA with timeperiod=30 requires 29 prior values
sma30 = talib.SMA(close, timeperiod=30)
print(f"First valid index: 29")
print(f"NaN values: {np.isnan(sma30[:29]).all()}")   # True
print(f"Valid values: {np.isnan(sma30[29:]).any()}")  # False

# Example 2: RSI with timeperiod=14 requires 14 prior values  
rsi14 = talib.RSI(close, timeperiod=14)
print(f"First valid index: 14")

# Example 3: MACD has longer lookback due to multiple periods
macd, signal, hist = talib.MACD(close, fastperiod=12, slowperiod=26, signalperiod=9)
print(f"MACD lookback: ~33 (slowperiod + signalperiod)")
```

### Common Lookback Periods

| Indicator | Typical Parameters | Lookback Period | Formula |
|-----------|-------------------|-----------------|---------|
| `SMA` | `timeperiod=N` | N-1 | Requires N-1 prior values |
| `EMA` | `timeperiod=N` | N-1 | Requires N-1 prior values |
| `RSI` | `timeperiod=14` | ~14 | Internal smoothing requires timeperiod |
| `MACD` | `fastperiod=12, slowperiod=26, signalperiod=9` | ~33 | slowperiod + signalperiod - 1 |
| `BBANDS` | `timeperiod=20` | 19 | Based on MA timeperiod |
| `STOCH` | `fastk_period=5, slowk_period=3, slowd_period=3` | ~8 | Sum of all periods |
| `ATR` | `timeperiod=14` | 14 | Requires timeperiod for smoothing |

**Sources:** [talib/_func.pxi:121-140]()

### NaN Handling in Input Data

The library automatically handles NaN values in input data by finding the first valid (non-NaN) index:

```python
import numpy as np
import talib

# Input with leading NaN values
close = np.array([np.nan, np.nan, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0])

# SMA with timeperiod=3 
sma = talib.SMA(close, timeperiod=3)

# Output structure:
# Indices 0-1: NaN (input has NaN)
# Indices 2-4: NaN (lookback period for SMA)
# Indices 5-9: Valid SMA calculations

# The function skips input NaN values and calculates from first valid data
print(np.isnan(sma[:5]))  # All True
print(np.isnan(sma[5:]))  # All False (valid calculations)
```

This behavior is implemented by `check_begidx*()` functions in [talib/_func.pxi:59-119](), which scan the input arrays to find the first index where all required inputs have non-NaN values.

**Sources:** [README.md:439-466](), [talib/_func.pxi:59-119]()

## Output Patterns

Indicator functions return either single arrays or tuples of arrays, depending on whether they produce one or multiple related output values. Additionally, pattern recognition functions use a special integer output encoding.

**Output Type Patterns**
```mermaid
graph TB
    INDICATORS["Technical Indicators"]
    
    subgraph "Single Real Output"
        SINGLE["Most indicators<br/>~130 functions"]
        S_EX["SMA, RSI, ADX, ATR<br/>Returns: np.ndarray"]
    end
    
    subgraph "Multiple Real Outputs"
        MULTIPLE["Composite indicators<br/>~20 functions"]
        M_EX["BBANDS: (upper, middle, lower)<br/>MACD: (macd, signal, hist)<br/>STOCH: (slowk, slowd)"]
    end
    
    subgraph "Integer Pattern Outputs"
        PATTERN["Pattern recognition<br/>61 functions"]
        P_EX["All CDL* functions<br/>Returns: np.ndarray[int32]<br/>Values: -100, 0, +100"]
    end
    
    INDICATORS --> SINGLE
    INDICATORS --> MULTIPLE
    INDICATORS --> PATTERN
    
    SINGLE --> S_EX
    MULTIPLE --> M_EX
    PATTERN --> P_EX
```

**Sources:** [README.md:412-548](), [talib/_func.pxi:121-139]()

### Output Type Reference

| Output Pattern | Count | Return Type | Value Range | Examples |
|----------------|-------|-------------|-------------|----------|
| Single real array | ~130 | `np.ndarray` (float64) | Continuous values | `SMA`, `EMA`, `RSI`, `ADX`, `ATR` |
| Tuple of 2 arrays | ~10 | `tuple[np.ndarray, np.ndarray]` | Continuous values | `AROON`, `STOCH`, `STOCHF`, `MAMA` |
| Tuple of 3 arrays | ~5 | `tuple[np.ndarray, np.ndarray, np.ndarray]` | Continuous values | `BBANDS`, `MACD`, `MACDEXT`, `ACCBANDS` |
| Integer array | 61 | `np.ndarray` (int32) | -100, 0, or +100 | All `CDL*` pattern functions |

**Sources:** [talib/_func.pxi:121-139]()

### Pattern Recognition Output Values

All candlestick pattern recognition functions (`CDL*`) return integer arrays with three possible values:

| Value | Meaning | Interpretation |
|-------|---------|----------------|
| `+100` | Bullish pattern detected | Pattern suggests upward price movement |
| `0` | No pattern detected | No recognizable candlestick pattern at this index |
| `-100` | Bearish pattern detected | Pattern suggests downward price movement |

```python
import numpy as np
import talib

# Generate sample OHLC data
open = np.random.random(100) * 100
high = np.random.random(100) * 100 + 5
low = np.random.random(100) * 100 - 5
close = np.random.random(100) * 100

# Detect Doji patterns
doji = talib.CDLDOJI(open, high, low, close)

# Find bullish Doji occurrences
bullish_doji_indices = np.where(doji == 100)[0]
print(f"Bullish Doji at indices: {bullish_doji_indices}")

# Find bearish Doji occurrences
bearish_doji_indices = np.where(doji == -100)[0]
print(f"Bearish Doji at indices: {bearish_doji_indices}")

# Find any Doji (bullish or bearish)
any_doji_indices = np.where(doji != 0)[0]
print(f"Any Doji at indices: {any_doji_indices}")
```

**Sources:** [README.md:659-735](), [talib/_func.pxi:768-end]()

### Multi-Output Indicator Examples

Some indicators return multiple related output arrays as tuples:

```python
import numpy as np
import talib

close = np.random.random(100)
high = np.random.random(100) + 1
low = np.random.random(100) - 1

# Bollinger Bands returns 3 arrays
upperband, middleband, lowerband = talib.BBANDS(close, timeperiod=20)

# MACD returns 3 arrays
macd, macdsignal, macdhist = talib.MACD(close, fastperiod=12, slowperiod=26, signalperiod=9)

# Stochastic returns 2 arrays
slowk, slowd = talib.STOCH(high, low, close, 
                            fastk_period=5, 
                            slowk_period=3, 
                            slowd_period=3)

# AROON returns 2 arrays
aroondown, aroonup = talib.AROON(high, low, timeperiod=14)
```

When functions return multiple outputs, they are always returned as tuples in a consistent order documented in the function's docstring.

**Sources:** [README.md:412-437]()

## Moving Average Types

Many indicators accept a `matype` parameter that specifies the moving average calculation method using the `MA_Type` enumeration.

```mermaid
graph TB
    subgraph "MA_Type Enumeration"
        SMA["MA_Type.SMA = 0<br/>Simple Moving Average"]
        EMA["MA_Type.EMA = 1<br/>Exponential Moving Average"] 
        WMA["MA_Type.WMA = 2<br/>Weighted Moving Average"]
        DEMA["MA_Type.DEMA = 3<br/>Double Exponential MA"]
        TEMA["MA_Type.TEMA = 4<br/>Triple Exponential MA"]
        TRIMA["MA_Type.TRIMA = 5<br/>Triangular Moving Average"]
        KAMA["MA_Type.KAMA = 6<br/>Kaufman Adaptive MA"]
        MAMA["MA_Type.MAMA = 7<br/>MESA Adaptive MA"]
        T3["MA_Type.T3 = 8<br/>Triple Exponential T3"]
    end
    
    subgraph "Usage Examples"
        BB["talib.BBANDS(close,<br/>matype=MA_Type.EMA)"]
        APO["talib.APO(close,<br/>matype=MA_Type.T3)"]
        STOCH["talib.STOCH(high, low, close,<br/>slowk_matype=MA_Type.SMA)"]
    end
    
    SMA --> BB
    T3 --> APO
    SMA --> STOCH
```

**Sources:** [talib/_ta_lib.pyi:6-16](), [README.md:421-424]()

## Common Usage Patterns

Technical indicators follow predictable usage patterns based on their input requirements and output characteristics.

### Single Input, Single Output
```python
# Simple indicators requiring only one price series
rsi = talib.RSI(close, timeperiod=14)
sma = talib.SMA(close, timeperiod=20)
momentum = talib.MOM(close, timeperiod=10)
```

### Multiple Input, Single Output
```python
# Indicators requiring OHLC data
adx = talib.ADX(high, low, close, timeperiod=14)
cci = talib.CCI(high, low, close, timeperiod=14)
willr = talib.WILLR(high, low, close, timeperiod=14)
```

### Multiple Input, Multiple Output
```python
# Indicators returning multiple related values
upperband, middleband, lowerband = talib.BBANDS(close)
macd, macdsignal, macdhist = talib.MACD(close)
slowk, slowd = talib.STOCH(high, low, close)
```

**Sources:** [README.md:405-430](), [README.md:412-430]()

This technical indicators system provides a comprehensive suite of financial analysis tools through a consistent, well-structured interface that maintains compatibility with the underlying TA-Lib C library while offering Python-native conveniences.

---

# Page: Indicator Categories

# Indicator Categories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [setup.py](setup.py)
- [talib/__init__.py](talib/__init__.py)
- [talib/_func.pxi](talib/_func.pxi)
- [talib/_stream.pxi](talib/_stream.pxi)

</details>



This page documents the organization of the 200+ technical analysis indicators provided by TA-Lib into 9 functional categories. Each category groups related indicators based on their analytical purpose and calculation method. For information about using these indicators through the different APIs, see [Function API](#3.1), [Abstract API](#3.2), and [Streaming API](#3.3). For common usage patterns and examples, see [Common Usage Patterns](#4.2).

## Category Organization

TA-Lib organizes its indicators into 9 distinct categories, each serving a specific analytical purpose in technical analysis. The category system is defined in [talib/__init__.py:147-329]() through the `__function_groups__` dictionary and can be queried programmatically using `talib.get_function_groups()`.

```mermaid
graph TB
    subgraph "TA-Lib Indicator Categories"
        TALIB["TA-Lib Library<br/>~200 Functions"]
        
        OVERLAP["Overlap Studies<br/>17 functions"]
        MOMENTUM["Momentum Indicators<br/>30 functions"]
        VOLUME["Volume Indicators<br/>3 functions"]
        VOLATILITY["Volatility Indicators<br/>3 functions"]
        PRICE["Price Transform<br/>5 functions"]
        CYCLE["Cycle Indicators<br/>5 functions"]
        PATTERN["Pattern Recognition<br/>61 functions"]
        STATS["Statistic Functions<br/>9 functions"]
        MATH["Math Operators/Transform<br/>26 functions"]
        
        TALIB --> OVERLAP
        TALIB --> MOMENTUM
        TALIB --> VOLUME
        TALIB --> VOLATILITY
        TALIB --> PRICE
        TALIB --> CYCLE
        TALIB --> PATTERN
        TALIB --> STATS
        TALIB --> MATH
    end
    
    subgraph "Code Structure"
        FUNC_GROUPS["__function_groups__<br/>talib/__init__.py"]
        GET_GROUPS["get_function_groups()"]
        GET_FUNCS["get_functions()"]
        
        FUNC_GROUPS --> GET_GROUPS
        FUNC_GROUPS --> GET_FUNCS
    end
    
    TALIB -.defined in.-> FUNC_GROUPS
```

**Sources:** [talib/__init__.py:147-346](), [README.md:550-750]()

## Category Summary

The following table provides an overview of all indicator categories:

| Category | Function Count | Primary Purpose | Example Functions |
|----------|---------------|-----------------|-------------------|
| **Overlap Studies** | 17 | Price-based indicators that overlay on price charts | SMA, EMA, BBANDS |
| **Momentum Indicators** | 30 | Measure rate of price change and trend strength | RSI, MACD, STOCH |
| **Volume Indicators** | 3 | Analyze trading volume patterns | AD, OBV, ADOSC |
| **Volatility Indicators** | 3 | Measure price volatility and range | ATR, NATR, TRANGE |
| **Price Transform** | 5 | Calculate derived price values | AVGPRICE, TYPPRICE, MEDPRICE |
| **Cycle Indicators** | 5 | Identify market cycles using Hilbert Transform | HT_DCPERIOD, HT_SINE |
| **Pattern Recognition** | 61 | Detect candlestick patterns | CDLDOJI, CDLHAMMER, CDLENGULFING |
| **Statistic Functions** | 9 | Statistical analysis and correlation | BETA, CORREL, STDDEV |
| **Math Operators/Transform** | 26 | Mathematical operations and transformations | ADD, DIV, SIN, MAX |

**Sources:** [talib/__init__.py:147-329](), [README.md:570-750]()

## Accessing Categories Programmatically

The TA-Lib Python wrapper provides two functions to discover available indicators and their categorization:

```python
import talib

# Get dictionary of categories with function lists
groups = talib.get_function_groups()
# Returns: {'Overlap Studies': ['BBANDS', 'DEMA', ...], ...}

# Get flat list of all function names
all_functions = talib.get_functions()
# Returns: ['ACCBANDS', 'ACOS', 'AD', ...]
```

The category system is implemented through:
- `__function_groups__`: Dictionary mapping category names to function lists [talib/__init__.py:147-329]()
- `get_function_groups()`: Returns a copy of the category dictionary [talib/__init__.py:340-345]()
- `get_functions()`: Returns flattened list of all function names [talib/__init__.py:331-338]()

**Sources:** [talib/__init__.py:147-346]()

## Category Details

### Overlap Studies (17 Functions)

Overlap Studies are indicators that are plotted directly on top of price charts, providing visual reference points for trend analysis and support/resistance levels. These indicators typically use moving averages or price transformations.

**Key Functions:**
- **BBANDS**: Bollinger Bands - volatility bands around moving average
- **SMA, EMA, DEMA, TEMA**: Various moving average types
- **KAMA**: Kaufman Adaptive Moving Average
- **SAR, SAREXT**: Parabolic Stop and Reverse
- **HT_TRENDLINE**: Hilbert Transform Instantaneous Trendline

**Complete Function List:**
```
ACCBANDS, BBANDS, DEMA, EMA, HT_TRENDLINE, KAMA, MA, MAMA, MAVP,
MIDPOINT, MIDPRICE, SAR, SAREXT, SMA, T3, TEMA, TRIMA, WMA
```

**Implementation:** Each function is defined in [talib/_func.pxi]() and registered in [talib/__init__.py:218-237]()

**Sources:** [talib/__init__.py:218-237](), [README.md:580-600]()

### Momentum Indicators (30 Functions)

Momentum Indicators measure the velocity and magnitude of price movements, helping identify overbought/oversold conditions and potential trend reversals.

**Key Functions:**
- **RSI**: Relative Strength Index - momentum oscillator (0-100)
- **MACD, MACDEXT, MACDFIX**: Moving Average Convergence/Divergence variants
- **STOCH, STOCHF, STOCHRSI**: Stochastic oscillators
- **ADX, ADXR**: Average Directional Movement Index
- **CCI**: Commodity Channel Index
- **ROC, ROCP, ROCR, ROCR100**: Rate of Change variants
- **MOM**: Momentum
- **WILLR**: Williams' %R

**Complete Function List:**
```
ADX, ADXR, APO, AROON, AROONOSC, BOP, CCI, CMO, DX, IMI, MACD,
MACDEXT, MACDFIX, MFI, MINUS_DI, MINUS_DM, MOM, PLUS_DI, PLUS_DM,
PPO, ROC, ROCP, ROCR, ROCR100, RSI, STOCH, STOCHF, STOCHRSI,
TRIX, ULTOSC, WILLR
```

**Implementation:** Functions defined in [talib/_func.pxi]() and registered in [talib/__init__.py:185-217]()

**Sources:** [talib/__init__.py:185-217](), [README.md:602-635]()

### Volume Indicators (3 Functions)

Volume Indicators analyze the relationship between price movements and trading volume to confirm trends and identify potential reversals.

**Functions:**
- **AD**: Chaikin A/D Line - accumulation/distribution line
- **ADOSC**: Chaikin A/D Oscillator
- **OBV**: On Balance Volume - cumulative volume indicator

**Implementation:** Defined in [talib/_func.pxi]() (AD at line 212, ADOSC at line 275, OBV in generated code) and registered in [talib/__init__.py:324-328]()

**Sources:** [talib/__init__.py:324-328](), [README.md:637-643]()

### Volatility Indicators (3 Functions)

Volatility Indicators measure the rate and magnitude of price fluctuations, essential for risk management and position sizing.

**Functions:**
- **ATR**: Average True Range - measures market volatility
- **NATR**: Normalized Average True Range - ATR as percentage
- **TRANGE**: True Range - single-bar volatility measure

All three functions require high, low, and close prices. ATR and NATR accept a `timeperiod` parameter (default 14).

**Implementation:** Defined in [talib/_func.pxi:534-563]() and registered in [talib/__init__.py:319-323]()

**Sources:** [talib/__init__.py:319-323](), [README.md:665-670](), [talib/_func.pxi:534-563]()

### Price Transform (5 Functions)

Price Transform functions calculate derived price values from OHLC data, typically used to smooth price action or create composite price measures.

**Functions:**
- **AVGDEV**: Average Deviation from mean
- **AVGPRICE**: Average Price - (O+H+L+C)/4
- **MEDPRICE**: Median Price - (H+L)/2
- **TYPPRICE**: Typical Price - (H+L+C)/3
- **WCLPRICE**: Weighted Close Price - (H+L+2*C)/4

**Implementation:** Defined in [talib/_func.pxi]() and registered in [talib/__init__.py:301-307]()

**Sources:** [talib/__init__.py:301-307](), [README.md:655-662]()

### Cycle Indicators (5 Functions)

Cycle Indicators use Hilbert Transform mathematics to identify dominant market cycles and their phases. All functions begin with `HT_` prefix.

**Functions:**
- **HT_DCPERIOD**: Hilbert Transform - Dominant Cycle Period
- **HT_DCPHASE**: Hilbert Transform - Dominant Cycle Phase
- **HT_PHASOR**: Hilbert Transform - Phasor Components (returns 2 outputs)
- **HT_SINE**: Hilbert Transform - SineWave (returns 2 outputs)
- **HT_TRENDMODE**: Hilbert Transform - Trend vs Cycle Mode

These are advanced indicators that require understanding of signal processing concepts.

**Implementation:** Defined in [talib/_func.pxi]() and registered in [talib/__init__.py:148-154]()

**Sources:** [talib/__init__.py:148-154](), [README.md:645-653]()

### Pattern Recognition (61 Functions)

Pattern Recognition is the largest category, containing 61 candlestick pattern detection functions. All functions begin with `CDL` prefix and return integer values: -100 (bearish pattern), 0 (no pattern), or 100 (bullish pattern).

```mermaid
graph LR
    subgraph "Pattern Recognition Functions"
        INPUT["OHLC Data"]
        
        subgraph "Bullish Patterns"
            HAMMER["CDLHAMMER"]
            MORNING["CDLMORNINGSTAR"]
            PIERCING["CDLPIERCING"]
        end
        
        subgraph "Bearish Patterns"
            HANGING["CDLHANGINGMAN"]
            EVENING["CDLEVENINGSTAR"]
            DARK["CDLDARKCLOUDCOVER"]
        end
        
        subgraph "Neutral/Reversal"
            DOJI["CDLDOJI"]
            HARAMI["CDLHARAMI"]
            ENGULF["CDLENGULFING"]
        end
        
        OUTPUT["Integer Output<br/>-100, 0, or 100"]
        
        INPUT --> HAMMER
        INPUT --> MORNING
        INPUT --> PIERCING
        INPUT --> HANGING
        INPUT --> EVENING
        INPUT --> DARK
        INPUT --> DOJI
        INPUT --> HARAMI
        INPUT --> ENGULF
        
        HAMMER --> OUTPUT
        MORNING --> OUTPUT
        PIERCING --> OUTPUT
        HANGING --> OUTPUT
        EVENING --> OUTPUT
        DARK --> OUTPUT
        DOJI --> OUTPUT
        HARAMI --> OUTPUT
        ENGULF --> OUTPUT
    end
```

**Common Patterns:**
- **CDLDOJI**: Doji - market indecision
- **CDLHAMMER**: Hammer - bullish reversal
- **CDLHANGINGMAN**: Hanging Man - bearish reversal
- **CDLENGULFING**: Engulfing Pattern - strong reversal signal
- **CDLMORNINGSTAR**: Morning Star - bullish reversal
- **CDLEVENINGSTAR**: Evening Star - bearish reversal
- **CDL3BLACKCROWS**: Three Black Crows - strong bearish signal
- **CDL3WHITESOLDIERS**: Three Advancing White Soldiers - strong bullish signal

**Function Parameters:**
- Most pattern functions require OHLC data: `open, high, low, close`
- Some accept a `penetration` parameter (e.g., CDLABANDONEDBABY, CDLDARKCLOUDCOVER)
- Pattern settings can be configured globally using `set_candle_settings()` from the C library

**Complete List (61 functions):**
```
CDL2CROWS, CDL3BLACKCROWS, CDL3INSIDE, CDL3LINESTRIKE, CDL3OUTSIDE,
CDL3STARSINSOUTH, CDL3WHITESOLDIERS, CDLABANDONEDBABY, CDLADVANCEBLOCK,
CDLBELTHOLD, CDLBREAKAWAY, CDLCLOSINGMARUBOZU, CDLCONCEALBABYSWALL,
CDLCOUNTERATTACK, CDLDARKCLOUDCOVER, CDLDOJI, CDLDOJISTAR,
CDLDRAGONFLYDOJI, CDLENGULFING, CDLEVENINGDOJISTAR, CDLEVENINGSTAR,
CDLGAPSIDESIDEWHITE, CDLGRAVESTONEDOJI, CDLHAMMER, CDLHANGINGMAN,
CDLHARAMI, CDLHARAMICROSS, CDLHIGHWAVE, CDLHIKKAKE, CDLHIKKAKEMOD,
CDLHOMINGPIGEON, CDLIDENTICAL3CROWS, CDLINNECK, CDLINVERTEDHAMMER,
CDLKICKING, CDLKICKINGBYLENGTH, CDLLADDERBOTTOM, CDLLONGLEGGEDDOJI,
CDLLONGLINE, CDLMARUBOZU, CDLMATCHINGLOW, CDLMATHOLD, CDLMORNINGDOJISTAR,
CDLMORNINGSTAR, CDLONNECK, CDLPIERCING, CDLRICKSHAWMAN,
CDLRISEFALL3METHODS, CDLSEPARATINGLINES, CDLSHOOTINGSTAR, CDLSHORTLINE,
CDLSPINNINGTOP, CDLSTALLEDPATTERN, CDLSTICKSANDWICH, CDLTAKURI,
CDLTASUKIGAP, CDLTHRUSTING, CDLTRISTAR, CDLUNIQUE3RIVER,
CDLUPSIDEGAP2CROWS, CDLXSIDEGAP3METHODS
```

**Implementation:** Functions defined in [talib/_func.pxi]() starting at line 768, registered in [talib/__init__.py:238-300]()

**Sources:** [talib/__init__.py:238-300](), [README.md:672-736](), [talib/_func.pxi:768+]()

### Statistic Functions (9 Functions)

Statistic Functions provide mathematical and statistical analysis tools for correlation, regression, and variance analysis.

**Functions:**
- **BETA**: Beta coefficient between two series
- **CORREL**: Pearson's Correlation Coefficient (r)
- **LINEARREG**: Linear Regression
- **LINEARREG_ANGLE**: Linear Regression Angle
- **LINEARREG_INTERCEPT**: Linear Regression Intercept
- **LINEARREG_SLOPE**: Linear Regression Slope
- **STDDEV**: Standard Deviation
- **TSF**: Time Series Forecast
- **VAR**: Variance

These functions are useful for comparing securities, analyzing relationships, and forecasting future values based on historical data.

**Implementation:** Defined in [talib/_func.pxi]() and registered in [talib/__init__.py:308-318]()

**Sources:** [talib/__init__.py:308-318](), [README.md:738-750]()

### Math Operators and Math Transform (26 Functions)

The Math category is split into two groups in the implementation but can be considered together as mathematical utility functions.

**Math Operators (11 functions):**
```
ADD, DIV, MAX, MAXINDEX, MIN, MININDEX, MINMAX, MINMAXINDEX, MULT, SUB, SUM
```

These perform basic arithmetic operations on arrays. Functions like MINMAX return multiple outputs (both min and max values).

**Math Transform (15 functions):**
```
ACOS, ASIN, ATAN, CEIL, COS, COSH, EXP, FLOOR, LN, LOG10, SIN, SINH,
SQRT, TAN, TANH
```

These provide trigonometric and logarithmic transformations, useful for normalizing data or applying mathematical models.

**Implementation:** 
- Math Operators: [talib/__init__.py:155-167]()
- Math Transform: [talib/__init__.py:168-184]()
- Function definitions: [talib/_func.pxi]()

**Sources:** [talib/__init__.py:155-184](), [talib/_func.pxi]()

## Category Hierarchy in Code

The following diagram shows how categories are structured in the codebase:

```mermaid
graph TB
    subgraph "Category Definition"
        INIT["talib/__init__.py"]
        DICT["__function_groups__<br/>dict[str, list[str]]"]
        
        INIT --> DICT
    end
    
    subgraph "Function Implementation"
        FUNC_PXI["talib/_func.pxi<br/>~200 functions"]
        STREAM_PXI["talib/_stream.pxi<br/>streaming versions"]
        
        FUNC_PXI -.implements.-> DICT
        STREAM_PXI -.implements.-> DICT
    end
    
    subgraph "Public API"
        GET_GROUPS["get_function_groups()"]
        GET_FUNCS["get_functions()"]
        ABSTRACT["abstract.Function"]
        
        DICT --> GET_GROUPS
        DICT --> GET_FUNCS
        DICT --> ABSTRACT
    end
    
    subgraph "Function Names"
        TA_FUNC_NAMES["__TA_FUNCTION_NAMES__<br/>tuple of function names"]
        
        FUNC_PXI --> TA_FUNC_NAMES
    end
    
    DICT -.uses.-> TA_FUNC_NAMES
```

**Implementation Details:**

1. **Category Dictionary**: [talib/__init__.py:147-329]() defines `__function_groups__` as a hardcoded dictionary mapping category names to function name lists.

2. **Function Names**: `__TA_FUNCTION_NAMES__` is a tuple generated by the C extension [talib/_ta_lib.c]() containing all available function names.

3. **Discovery Functions**: 
   - `get_function_groups()` [talib/__init__.py:340-345]() returns a copy of the dictionary
   - `get_functions()` [talib/__init__.py:331-338]() flattens the dictionary into a single list

4. **Abstract API**: The `abstract.Function` class uses this categorization for metadata and introspection.

**Sources:** [talib/__init__.py:109-348](), [talib/_func.pxi](), [talib/_stream.pxi]()

## Usage Examples

### Listing Functions by Category

```python
import talib

# Get all categories and their functions
for category, functions in talib.get_function_groups().items():
    print(f"\n{category}: {len(functions)} functions")
    for func in functions:
        print(f"  - {func}")

# Get all functions in a specific category
overlap_funcs = talib.get_function_groups()['Overlap Studies']
print(overlap_funcs)  # ['ACCBANDS', 'BBANDS', 'DEMA', ...]

# Check if a function exists
all_funcs = talib.get_functions()
if 'RSI' in all_funcs:
    print("RSI is available")
```

### Finding a Function's Category

```python
import talib

def find_function_category(func_name):
    """Find which category a function belongs to"""
    groups = talib.get_function_groups()
    for category, functions in groups.items():
        if func_name in functions:
            return category
    return None

category = find_function_category('MACD')
print(f"MACD is in: {category}")  # "Momentum Indicators"

category = find_function_category('CDLDOJI')
print(f"CDLDOJI is in: {category}")  # "Pattern Recognition"
```

**Sources:** [talib/__init__.py:331-346]()

---

# Page: Common Usage Patterns

# Common Usage Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [tests/test_abstract.py](tests/test_abstract.py)
- [tests/test_func.py](tests/test_func.py)
- [tests/test_pandas.py](tests/test_pandas.py)
- [tests/test_polars.py](tests/test_polars.py)
- [tools/example.py](tools/example.py)
- [tools/perf_talib.py](tools/perf_talib.py)

</details>



This page demonstrates common usage patterns for technical indicators in TA-Lib Python. It covers basic indicator calls, multi-output functions, parameter configuration, candlestick patterns, and NaN handling. For details about the three API interfaces (Function, Abstract, Streaming), see [APIs](#3). For a complete list of available indicators organized by category, see [Indicator Categories](#4.1).

## Single-Input Indicators

Single-input indicators are the simplest pattern, accepting one price array (typically close prices) and returning a single output array. All indicators have a lookback period during which initial values are set to `NaN`.

### Basic Moving Averages

```python
import numpy as np
import talib

close = np.random.random(100)

# Simple Moving Average with default period (30)
output = talib.SMA(close)

# With explicit timeperiod parameter
output = talib.SMA(close, timeperiod=20)

# Exponential Moving Average
output = talib.EMA(close, timeperiod=12)

# Weighted Moving Average
output = talib.WMA(close, timeperiod=10)
```

**Sources:** [README.md:412-437](), [tests/test_func.py:77-88]()

### Momentum Indicators

```python
# Relative Strength Index with default period (14)
rsi = talib.RSI(close)

# Momentum with custom period
mom = talib.MOM(close, timeperiod=5)

# Rate of Change
roc = talib.ROC(close, timeperiod=10)
```

The lookback period equals `timeperiod - 1` for most indicators. For example, `SMA(close, timeperiod=20)` produces `NaN` for the first 19 values.

**Sources:** [tests/test_func.py:100-110](), [tests/test_func.py:158-170]()

### Output Structure Pattern

```mermaid
graph LR
    INPUT["Input Array<br/>[100 values]"]
    INDICATOR["talib.SMA<br/>timeperiod=20"]
    OUTPUT["Output Array<br/>[100 values]"]
    LOOKBACK["First 19: NaN<br/>Values 20-100: calculated"]
    
    INPUT --> INDICATOR
    INDICATOR --> OUTPUT
    OUTPUT --> LOOKBACK
```

**Sources:** [tests/test_func.py:77-88](), [README.md:404-410]()

## Multi-Output Functions

Several indicators return multiple output arrays that must be unpacked using tuple assignment. The most common multi-output functions are `BBANDS`, `MACD`, `STOCH`, and `AROON`.

### Bollinger Bands

`BBANDS` returns three bands: upper, middle (moving average), and lower.

```python
# Returns three arrays: upperband, middleband, lowerband
upper, middle, lower = talib.BBANDS(close, timeperiod=20, nbdevup=2.0, nbdevdn=2.0)

# Can specify moving average type
from talib import MA_Type
upper, middle, lower = talib.BBANDS(close, matype=MA_Type.T3)
```

**Sources:** [README.md:425-431](), [tests/test_func.py:112-128]()

### MACD (Moving Average Convergence Divergence)

`MACD` returns the MACD line, signal line, and histogram.

```python
# Default parameters: fastperiod=12, slowperiod=26, signalperiod=9
macd, signal, hist = talib.MACD(close)

# With custom parameters
macd, signal, hist = talib.MACD(close, fastperiod=8, slowperiod=21, signalperiod=5)
```

**Sources:** [README.md:614-616](), [tools/example.py:14-15]()

### Stochastic Indicators

```python
# STOCH returns slowk and slowd
slowk, slowd = talib.STOCH(high, low, close, 
                           fastk_period=5, 
                           slowk_period=3, 
                           slowk_matype=0,
                           slowd_period=3, 
                           slowd_matype=0)

# STOCHF (Fast Stochastic) returns fastk and fastd
fastk, fastd = talib.STOCHF(high, low, close)

# STOCHRSI applies stochastic to RSI values
fastk, fastd = talib.STOCHRSI(close)
```

**Sources:** [README.md:629-631](), [tests/test_abstract.py:91-112]()

### AROON Indicator

```python
# Returns aroondown and aroonup
aroondown, aroonup = talib.AROON(high, low, timeperiod=14)
```

**Sources:** [tests/test_func.py:48-54]()

### Multi-Output Pattern Diagram

```mermaid
graph TB
    subgraph "Single Return Value"
        INPUT1["close prices"]
        FUNC1["talib.SMA(close)"]
        OUTPUT1["single array"]
        INPUT1 --> FUNC1
        FUNC1 --> OUTPUT1
    end
    
    subgraph "Two Return Values"
        INPUT2["high, low, close"]
        FUNC2["talib.AROON(high, low)"]
        OUT2A["aroondown"]
        OUT2B["aroonup"]
        INPUT2 --> FUNC2
        FUNC2 --> OUT2A
        FUNC2 --> OUT2B
    end
    
    subgraph "Three Return Values"
        INPUT3["close prices"]
        FUNC3["talib.BBANDS(close)"]
        OUT3A["upperband"]
        OUT3B["middleband"]
        OUT3C["lowerband"]
        INPUT3 --> FUNC3
        FUNC3 --> OUT3A
        FUNC3 --> OUT3B
        FUNC3 --> OUT3C
    end
```

**Sources:** [tests/test_func.py:112-128](), [tests/test_abstract.py:91-112]()

## Multi-Input Indicators

Many technical indicators require multiple price inputs, typically OHLC (Open, High, Low, Close) data. The order of arguments must match the function signature.

### OHLC Indicator Pattern

```python
# Average Directional Index requires high, low, close
adx = talib.ADX(high, low, close, timeperiod=14)

# Average True Range requires high, low, close
atr = talib.ATR(high, low, close, timeperiod=14)

# Balance of Power requires open, high, low, close
bop = talib.BOP(open, high, low, close)
```

**Sources:** [tests/test_func.py:23-34](), [tests/test_abstract.py:272-287]()

### Input Validation

The Function API validates that all input arrays have the same length:

```python
import numpy as np

a1 = np.arange(10, dtype=float)
a2 = np.arange(11, dtype=float)

# This raises an exception due to mismatched lengths
talib.BOP(a2, a1, a1, a1)  # Error: inputs must have same length
```

**Sources:** [tests/test_func.py:23-34]()

### Common Multi-Input Patterns

| Function | Inputs Required | Description |
|----------|----------------|-------------|
| `ADX` | high, low, close | Average Directional Movement Index |
| `ATR` | high, low, close | Average True Range |
| `STOCH` | high, low, close | Stochastic Oscillator |
| `BOP` | open, high, low, close | Balance of Power |
| `OBV` | close, volume | On Balance Volume |
| All Candlestick Patterns | open, high, low, close | Pattern Recognition |

**Sources:** [README.md:580-750]()

## Candlestick Pattern Recognition

Pattern recognition functions detect candlestick patterns in OHLC data. They return integer values indicating pattern strength and direction.

### Pattern Recognition Output

All candlestick pattern functions return integers with the following meaning:
- `0`: No pattern detected
- `100`: Bullish pattern detected
- `-100`: Bearish pattern detected

```python
# Doji pattern
doji = talib.CDLDOJI(open, high, low, close)

# Hammer pattern
hammer = talib.CDLHAMMER(open, high, low, close)

# Three Black Crows pattern (bearish)
three_black_crows = talib.CDL3BLACKCROWS(open, high, low, close)

# Morning Star pattern (bullish)
morning_star = talib.CDLMORNINGSTAR(open, high, low, close)
```

**Sources:** [tests/test_func.py:148-156](), [README.md:674-736]()

### Pattern Recognition Example

```python
o = np.array([39.00, 39.00, 40.32, 40.51, 38.09, 35.00, 27.66, 30.80])
h = np.array([40.84, 40.84, 41.69, 40.84, 38.12, 35.50, 31.74, 32.51])
l = np.array([35.80, 35.80, 39.26, 36.73, 33.37, 30.03, 27.03, 28.31])
c = np.array([40.29, 40.29, 40.46, 37.08, 33.37, 30.03, 31.46, 28.31])

result = talib.CDL3BLACKCROWS(o, h, l, c)
# Returns: [0, 0, 0, 0, 0, -100, 0, 0]
# Pattern detected at index 5 (bearish signal)
```

**Sources:** [tests/test_func.py:148-156]()

### Pattern Recognition Categories

```mermaid
graph TB
    PATTERN["Candlestick Pattern<br/>Recognition"]
    
    PATTERN --> REVERSAL["Reversal Patterns<br/>CDLHAMMER, CDLENGULFING<br/>CDLMORNINGSTAR"]
    PATTERN --> CONTINUATION["Continuation Patterns<br/>CDLRISEFALL3METHODS<br/>CDLSEPARATINGLINES"]
    PATTERN --> DOJI["Doji Patterns<br/>CDLDOJI, CDLDRAGONFLYDOJI<br/>CDLGRAVESTONEDOJI"]
    
    REVERSAL --> OUTPUT1["Output: -100, 0, 100"]
    CONTINUATION --> OUTPUT2["Output: -100, 0, 100"]
    DOJI --> OUTPUT3["Output: -100, 0, 100"]
```

**Sources:** [README.md:674-736]()

## Parameter Configuration

Most indicators accept optional parameters to customize their behavior. Common parameters include `timeperiod` for lookback windows and `matype` for moving average type selection.

### Time Period Parameter

The `timeperiod` parameter controls the lookback window:

```python
# Default timeperiod varies by function
sma_default = talib.SMA(close)  # timeperiod=30

# Explicit timeperiod
sma_10 = talib.SMA(close, timeperiod=10)
sma_50 = talib.SMA(close, timeperiod=50)

# Shorter periods are more responsive
rsi_9 = talib.RSI(close, timeperiod=9)   # More sensitive
rsi_21 = talib.RSI(close, timeperiod=21) # Smoother
```

**Sources:** [README.md:419-437](), [tests/test_func.py:77-88]()

### Moving Average Type Selection

Functions like `BBANDS`, `STOCH`, and `MACDEXT` accept a `matype` parameter to specify the moving average calculation method:

```python
from talib import MA_Type

# Available MA types
MA_Type.SMA   # Simple Moving Average (0)
MA_Type.EMA   # Exponential Moving Average (1)
MA_Type.WMA   # Weighted Moving Average (2)
MA_Type.DEMA  # Double Exponential Moving Average (3)
MA_Type.TEMA  # Triple Exponential Moving Average (4)
MA_Type.TRIMA # Triangular Moving Average (5)
MA_Type.KAMA  # Kaufman Adaptive Moving Average (6)
MA_Type.MAMA  # MESA Adaptive Moving Average (7)
MA_Type.T3    # Triple Exponential Moving Average T3 (8)

# Use with BBANDS
upper, middle, lower = talib.BBANDS(close, matype=MA_Type.EMA)

# Use with STOCH
slowk, slowd = talib.STOCH(high, low, close,
                           fastk_period=5,
                           slowk_period=3,
                           slowk_matype=MA_Type.EMA,
                           slowd_period=3,
                           slowd_matype=MA_Type.SMA)
```

**Sources:** [README.md:428-431](), [tests/test_func.py:112-128]()

### Unstable Period Configuration

Some functions have an "unstable period" during which values should not be trusted. This can be configured globally:

```python
# Check default behavior
result = talib.EMA(data, 3)
# First 2 values are NaN (lookback), then calculation starts

# Set unstable period to ignore first 5 calculated values
talib.set_unstable_period('EMA', 5)
result = talib.EMA(data, 3)
# First 7 values are NaN (2 lookback + 5 unstable)

# Reset to default
talib.set_unstable_period('EMA', 0)
```

**Sources:** [tests/test_func.py:56-64]()

### Compatibility Mode

The compatibility setting affects how some calculations are performed:

```python
# Default compatibility (Metastock)
talib.set_compatibility(0)
result = talib.EMA(data, 3)

# Alternative compatibility mode
talib.set_compatibility(1)
result = talib.EMA(data, 3)  # Different calculation method

# Reset to default
talib.set_compatibility(0)
```

**Sources:** [tests/test_func.py:66-75]()

### Parameter Configuration Diagram

```mermaid
graph TB
    FUNC["Indicator Function"]
    
    FUNC --> REQUIRED["Required Parameters<br/>input arrays"]
    FUNC --> OPTIONAL["Optional Parameters<br/>timeperiod, matype, etc."]
    FUNC --> GLOBAL["Global Settings<br/>unstable_period<br/>compatibility"]
    
    REQUIRED --> EXEC["Execute Calculation"]
    OPTIONAL --> EXEC
    GLOBAL --> EXEC
    
    EXEC --> OUTPUT["Output Array(s)<br/>with NaN lookback"]
```

**Sources:** [tests/test_func.py:56-75](), [README.md:428-431]()

## Handling NaN Values

Understanding how TA-Lib handles `NaN` (Not a Number) values is crucial for proper usage. The behavior differs from libraries like pandas.

### Lookback Period NaN Values

All indicators have a "lookback period" during which insufficient data exists to calculate values. These positions are filled with `NaN`:

```python
values = np.array([90.0, 88.0, 89.0])

# MOM with timeperiod=1 needs 1 prior value
result = talib.MOM(values, timeperiod=1)
# Returns: [NaN, -2, 1]

# MOM with timeperiod=2 needs 2 prior values
result = talib.MOM(values, timeperiod=2)
# Returns: [NaN, NaN, -1]

# MOM with timeperiod=3 would need 3 values (not available)
result = talib.MOM(values, timeperiod=3)
# Returns: [NaN, NaN, NaN]
```

**Sources:** [tests/test_func.py:100-110]()

### NaN Propagation Behavior

TA-Lib propagates `NaN` values through calculations, which can be surprising. When input contains `NaN`, subsequent outputs are also `NaN`:

```python
c = np.array([1.0, 2.0, 3.0, np.nan, 4.0, 5.0, 6.0])

result = talib.SMA(c, 3)
# Returns: [nan, nan, 2.0, nan, nan, nan, nan]
#
# The NaN at index 3 causes all subsequent values to be NaN
# This differs from pandas rolling().mean() which would skip NaN
```

**Sources:** [README.md:444-449]()

### Comparison with Pandas Behavior

Pandas handles `NaN` differently by ignoring them in calculations:

```python
import pandas as pd

c = pd.Series([1.0, 2.0, 3.0, np.nan, 4.0, 5.0, 6.0])

# TA-Lib propagates NaN forward
talib_result = talib.SMA(c.values, 3)
# [nan, nan, 2.0, nan, nan, nan, nan]

# Pandas skips NaN and continues calculating
pandas_result = c.rolling(3).mean()
# 0    NaN
# 1    NaN
# 2    2.0
# 3    NaN  (insufficient non-NaN values)
# 4    NaN  (insufficient non-NaN values)
# 5    NaN  (insufficient non-NaN values)
# 6    5.0  (mean of 4.0, 5.0, 6.0)
```

**Sources:** [README.md:451-466]()

### Handling All-NaN Input

If the entire input array is `NaN`, the output will also be all `NaN`:

```python
a = np.arange(20, dtype=float)
a[:] = np.nan

result = talib.RSI(a)
# All values are NaN
assert np.all(np.isnan(result))
```

**Sources:** [tests/test_func.py:36-41]()

### NaN Handling Pattern

```mermaid
graph TB
    INPUT["Input Array"]
    CHECK{"Contains NaN?"}
    
    INPUT --> CHECK
    
    CHECK -->|"No"| CALC["Calculate normally<br/>NaN only in lookback"]
    CHECK -->|"Yes"| PROP["Propagate NaN<br/>from first occurrence<br/>forward"]
    
    CALC --> RESULT1["Output with<br/>initial NaN only"]
    PROP --> RESULT2["Output with<br/>NaN throughout"]
```

**Sources:** [README.md:439-466](), [tests/test_func.py:36-54]()

## Data Structure Integration

TA-Lib functions work seamlessly with NumPy arrays, pandas Series/DataFrame, and polars Series/DataFrame. The wrapper layer automatically detects input types and preserves metadata.

### NumPy Array Usage (Default)

NumPy arrays are the native input format:

```python
import numpy as np
import talib

# Create NumPy array
close = np.random.random(100)

# Direct function call
sma = talib.SMA(close, timeperiod=20)
# Returns: numpy.ndarray
```

**Sources:** [README.md:412-423]()

### Pandas Series Integration

Pandas Series inputs are automatically converted to NumPy for calculation, then converted back with the original index preserved:

```python
import pandas as pd

# Create pandas Series with custom index
values = pd.Series([90.0, 88.0, 89.0], index=[10, 20, 30])

result = talib.MOM(values, timeperiod=1)
# Returns: pandas.Series with same index
assert isinstance(result, pd.Series)
assert list(result.index) == [10, 20, 30]
assert list(result.values) == [np.nan, -2, 1]
```

**Sources:** [tests/test_pandas.py:8-26]()

### Pandas DataFrame with Abstract API

The Abstract API can work with entire DataFrames:

```python
import pandas as pd
from talib import abstract

# Create DataFrame with OHLC data
df = pd.DataFrame({
    'open': np.random.random(100),
    'high': np.random.random(100),
    'low': np.random.random(100),
    'close': np.random.random(100),
    'volume': np.random.random(100)
})

# Abstract API automatically extracts columns
stoch = abstract.Function('stoch', df)
output = stoch.outputs  # Returns pandas DataFrame with slowk, slowd columns
```

**Sources:** [tests/test_abstract.py:28-42]()

### Polars Series Integration

Polars Series are supported with the same automatic conversion pattern:

```python
import polars as pl

# Create polars Series
values = pl.Series([90.0, 88.0, 89.0])

result = talib.MOM(values, timeperiod=1)
# Returns: polars.Series
assert isinstance(result, pl.Series)
assert list(result.to_numpy()) == [np.nan, -2, 1]
```

**Sources:** [tests/test_polars.py:8-22]()

### Polars DataFrame with Abstract API

```python
import polars as pl
from talib import abstract

# Create DataFrame
df = pl.DataFrame({
    'open': np.random.uniform(0, 100, 50),
    'high': np.random.uniform(0, 100, 50),
    'low': np.random.uniform(0, 100, 50),
    'close': np.random.uniform(0, 100, 50),
    'volume': np.random.uniform(0, 100, 50)
})

# Calculate indicator
tema = abstract.TEMA(df, timeperiod=9)
# Returns: polars.Series
```

**Sources:** [tests/test_polars.py:45-73]()

### Data Structure Conversion Pattern

```mermaid
graph LR
    subgraph "Input Layer"
        NUMPY["numpy.ndarray"]
        PANDAS["pandas.Series"]
        POLARS["polars.Series"]
    end
    
    subgraph "Wrapper Layer"
        DETECT["Type Detection"]
        EXTRACT["Extract Values"]
        STORE["Store Metadata<br/>(index, schema)"]
    end
    
    subgraph "Processing"
        CONVERT["Convert to<br/>numpy.ndarray<br/>float64"]
        CALC["TA-Lib C Function"]
    end
    
    subgraph "Output Layer"
        RESTORE["Restore Original Type"]
        ATTACH["Attach Metadata"]
    end
    
    NUMPY --> DETECT
    PANDAS --> DETECT
    POLARS --> DETECT
    
    DETECT --> EXTRACT
    EXTRACT --> STORE
    STORE --> CONVERT
    CONVERT --> CALC
    CALC --> RESTORE
    RESTORE --> ATTACH
```

**Sources:** [tests/test_pandas.py:8-52](), [tests/test_polars.py:8-89]()

### Data Structure Comparison Table

| Feature | NumPy | Pandas Series | Polars Series |
|---------|-------|--------------|---------------|
| Input Type | `numpy.ndarray` | `pandas.Series` | `polars.Series` |
| Index Preservation | N/A | Yes | No (Series has no index) |
| Return Type | `numpy.ndarray` | `pandas.Series` | `polars.Series` |
| DataFrame Support | No | Yes (Abstract API) | Yes (Abstract API) |
| Performance | Fastest (no conversion) | Slight overhead | Slight overhead |

**Sources:** [tests/test_pandas.py:8-52](), [tests/test_polars.py:8-89]()

## Advanced Functions

Some indicators have special input requirements or behaviors that differ from standard patterns.

### MAVP - Moving Average Variable Period

`MAVP` (Moving Average with Variable Period) is unique in accepting a second array that specifies the period for each position:

```python
# Create price and period arrays
prices = np.array([1, 5, 3, 4, 7, 3, 8, 1, 4, 6], dtype=float)
periods = np.array([2, 4, 2, 4, 2, 4, 2, 4, 2, 4], dtype=float)

# MAVP calculates MA with varying period
result = talib.MAVP(prices, periods, minperiod=2, maxperiod=4)
# At position 4 (period=2): uses 2-period SMA
# At position 3 (period=4): uses 4-period SMA
```

**Sources:** [tests/test_func.py:172-186](), [tests/test_pandas.py:28-52]()

### Functions with Optional Inputs

Some functions in the Abstract API allow optional inputs:

```python
from talib import abstract

# OBV requires price and volume
obv = abstract.Function('OBV')
obv.input_names = {
    'price': 'close',
    'prices': ['volume']
}
```

**Sources:** [tests/test_abstract.py:182-195]()

### Index Functions

Index functions like `MAXINDEX` return the position (index) of extreme values rather than the values themselves:

```python
a = np.array([1., 2, 3, 4, 5, 6, 7, 8, 7, 7, 3, 4, 5, 6, 7, 8, 9, 2, 3, 4, 5, 15])
b = talib.MA(a, 10)
c = talib.MAXINDEX(b, 10)
# Returns the index positions of maximum values within the lookback window
```

**Sources:** [tests/test_func.py:188-198]()

### Special Function Categories

```mermaid
graph TB
    SPECIAL["Special Functions"]
    
    SPECIAL --> VARIABLE["Variable Period<br/>MAVP"]
    SPECIAL --> INDEX["Index Functions<br/>MAXINDEX, MININDEX"]
    SPECIAL --> MULTI["Multi-Price Input<br/>MA, AVGPRICE"]
    
    VARIABLE --> VAR_DESC["Accepts array of periods<br/>Different MA at each position"]
    INDEX --> IDX_DESC["Returns position indices<br/>Not values"]
    MULTI --> MULTI_DESC["Can specify which price<br/>open, high, low, close"]
```

**Sources:** [tests/test_func.py:172-198]()

## Performance Patterns

Understanding performance characteristics helps optimize indicator usage in production systems.

### Batch Processing Pattern

Process multiple indicators in a single pass for better performance:

```python
import talib
import numpy as np

data = np.random.random(10000)

# Process multiple indicators together
ma = talib.MA(data)
bbands = talib.BBANDS(data)
kama = talib.KAMA(data)
pattern = talib.CDLMORNINGDOJISTAR(data, data, data, data)
```

**Sources:** [tools/perf_talib.py:14-20]()

### Streaming vs Function API

For real-time applications processing latest values only, use the Streaming API instead of recalculating the entire array:

```python
from talib import stream

# Function API: calculates all values
all_values = talib.SMA(close)
latest = all_values[-1]

# Streaming API: calculates only latest value (faster)
latest = stream.SMA(close)
```

**Sources:** [README.md:534-548]()

### Memory Efficiency

Reuse arrays when possible to reduce memory allocation overhead:

```python
# Less efficient: creates new arrays each time
for i in range(1000):
    data = get_new_data()
    result = talib.SMA(data, 20)
    
# More efficient: reuse array
data = np.zeros(100)
for i in range(1000):
    data[:] = get_new_data()  # Update in-place
    result = talib.SMA(data, 20)
```

**Sources:** [tools/perf_talib.py:1-24]()

---

**Sources:** [README.md:397-750](), [tests/test_func.py:1-198](), [tests/test_abstract.py:1-375](), [tests/test_pandas.py:1-52](), [tests/test_polars.py:1-89](), [tools/example.py:1-59](), [tools/perf_talib.py:1-24]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.gitignore](.gitignore)
- [COPYRIGHT](COPYRIGHT)
- [DEVELOPMENT](DEVELOPMENT)
- [LICENSE](LICENSE)
- [Makefile](Makefile)
- [README.md](README.md)

</details>



This page provides guidance for developers and contributors working on the TA-Lib Python wrapper codebase. It covers setting up a development environment, the development workflow, code generation, testing, and contributing guidelines. For installation instructions for end users, see [Installation](#1.1). For details on the build system architecture, see [Build System](#2.3).

## Development Workflow Overview

The development workflow centers around the Makefile targets that orchestrate common development tasks. The workflow involves code generation, building, testing, and validation.

```mermaid
graph TD
    START["Developer"] --> CLONE["Clone Repository"]
    CLONE --> INSTALL_DEPS["Install TA-Lib C Library"]
    INSTALL_DEPS --> SET_ENV["Set TA_INCLUDE_PATH<br/>TA_LIBRARY_PATH"]
    
    SET_ENV --> GENERATE["make generate<br/>(if TA-Lib updated)"]
    GENERATE --> BUILD["make build<br/>(pip install -e .)"]
    
    BUILD --> CODE["Write/Modify Code"]
    CODE --> TEST_LOCAL["make test<br/>(pytest tests/)"]
    
    TEST_LOCAL --> |Pass| COMMIT["Commit Changes"]
    TEST_LOCAL --> |Fail| CODE
    
    COMMIT --> PR["Create Pull Request"]
    PR --> CI_TEST["CI: tests.yml<br/>Python 3.9-3.14"]
    
    CI_TEST --> |Pass| REVIEW["Code Review"]
    CI_TEST --> |Fail| CODE
    
    REVIEW --> MERGE["Merge"]
    
    BUILD -.optional.-> PERF["make perf<br/>(performance testing)"]
    BUILD -.optional.-> CLEAN["make clean<br/>(remove build artifacts)"]
    
    style START fill:#f9f9f9
    style GENERATE fill:#fff4e1
    style CI_TEST fill:#e8f5e9
    style MERGE fill:#e1f5ff
```

**Sources**: [Makefile:1-34](), [DEVELOPMENT:1-49](), [.github/workflows/tests.yml:1-50]()

## Makefile Targets

The [Makefile:1-34]() defines standard targets for development tasks:

| Target | Command | Purpose |
|--------|---------|---------|
| `build` | `python3 -m pip install --use-pep517 -e .` | Install package in editable mode for development |
| `install` | `python3 -m pip install --use-pep517 .` | Install package system-wide |
| `generate` | Runs `generate_func.py` and `generate_stream.py` | Regenerate `_func.pxi` and `_stream.pxi` from TA-Lib headers |
| `cython` | `cython talib/_ta_lib.pyx` | Manually compile Cython to C |
| `annotate` | `cython -a talib/_ta_lib.pyx` | Generate HTML annotation showing Python/C interaction |
| `clean` | Remove `build/`, `*.so`, `*.pyc` | Clean build artifacts |
| `test` | `pytest tests/` | Run test suite |
| `perf` | Run `tools/perf_talib.py` | Execute performance benchmarks |
| `sdist` | `python3 -m build --sdist` | Build source distribution |

**Sources**: [Makefile:1-34]()

## Code Generation System

The code generation system is a critical component of the development workflow. It automatically creates Cython wrapper functions for all ~200 TA-Lib indicators by parsing the C library headers.

```mermaid
graph LR
    subgraph "Input: TA-Lib C Library"
        HEADERS["ta_func.h<br/>TA_GetFuncHandle<br/>TA_GetFuncInfo"]
    end
    
    subgraph "Code Generation Scripts"
        GEN_FUNC["generate_func.py<br/>talib._ta_lib module<br/>TA_GetFuncHandle"]
        GEN_STREAM["generate_stream.py<br/>talib._ta_lib module<br/>TA_GetFuncHandle"]
    end
    
    subgraph "Generated Output Files"
        FUNC_PXI["_func.pxi<br/>~200 array functions<br/>SMA, MACD, RSI, etc."]
        STREAM_PXI["_stream.pxi<br/>~200 streaming functions<br/>stream.SMA, etc."]
    end
    
    subgraph "Integration"
        TA_LIB_PYX["_ta_lib.pyx<br/>include _func.pxi<br/>include _stream.pxi"]
    end
    
    HEADERS --> GEN_FUNC
    HEADERS --> GEN_STREAM
    
    GEN_FUNC --> FUNC_PXI
    GEN_STREAM --> STREAM_PXI
    
    FUNC_PXI --> TA_LIB_PYX
    STREAM_PXI --> TA_LIB_PYX
    
    style HEADERS fill:#ffe1e1
    style FUNC_PXI fill:#e8f5e9
    style STREAM_PXI fill:#e8f5e9
```

### When to Regenerate Code

The generated files [talib/_func.pxi]() and [talib/_stream.pxi]() must be regenerated when:

1. The TA-Lib C library is upgraded to a new version
2. New indicator functions are added to TA-Lib
3. Function signatures or parameters change in TA-Lib
4. The code generation logic in `generate_func.py` or `generate_stream.py` is modified

**Warning**: Direct modifications to `_func.pxi` and `_stream.pxi` will be overwritten by `make generate`.

### Code Generation Process

The generation scripts ([tools/generate_func.py]() and [tools/generate_stream.py]()) follow this process:

1. Load the TA-Lib C library using `ctypes`
2. Query available functions via `TA_GetFuncHandle` and `TA_GetFuncInfo`
3. Parse function metadata: input parameters, output parameters, types, and names
4. Generate Cython function definitions with proper type annotations
5. Add input validation logic (array checks, length checks, NaN handling)
6. Generate output allocation code with pre-filled NaN/zero values
7. Create C function call wrappers with error handling
8. Output complete Cython code to stdout

**Sources**: [Makefile:9-15](), [DEVELOPMENT:17-49](), [README.md:1-751]()

## Setting Up Development Environment

### Prerequisites

Before starting development, ensure these dependencies are installed:

- **Python**: Version 3.9 or higher
- **TA-Lib C Library**: Version 0.4.0 or 0.6.x depending on the branch
- **Build Tools**: C compiler (GCC, Clang, MSVC), make
- **Cython**: Version 3.0 or higher (installed automatically via pip)
- **NumPy**: Required for array operations
- **Git**: For version control

### Installing TA-Lib C Library

The TA-Lib C library must be installed before building the Python wrapper. Installation varies by platform:

#### Linux

```bash
# Download source
wget https://github.com/ta-lib/ta-lib/releases/download/v0.6.4/ta-lib-0.6.4-src.tar.gz
tar -xzf ta-lib-0.6.4-src.tar.gz
cd ta-lib-0.6.4/

# Build and install
./configure --prefix=/usr
make
sudo make install
```

For development, install to a local directory instead:

```bash
./configure --prefix=$HOME/ta-lib-install
make
make install

# Set environment variables
export TA_INCLUDE_PATH="$HOME/ta-lib-install/include"
export TA_LIBRARY_PATH="$HOME/ta-lib-install/lib"
export LD_LIBRARY_PATH="$HOME/ta-lib-install/lib:$LD_LIBRARY_PATH"
```

#### macOS

```bash
# Using Homebrew
brew install ta-lib

# Set environment variables (may be needed)
export TA_INCLUDE_PATH="$(brew --prefix ta-lib)/include"
export TA_LIBRARY_PATH="$(brew --prefix ta-lib)/lib"
```

#### Windows

1. Download [ta-lib-0.6.4-windows-x86_64.msi](https://github.com/ta-lib/ta-lib/releases/download/v0.6.4/ta-lib-0.6.4-windows-x86_64.msi)
2. Run the installer
3. The installer typically places files in `C:\ta-lib\`
4. Set environment variables in PowerShell:

```powershell
$env:TA_INCLUDE_PATH = "C:\ta-lib\include"
$env:TA_LIBRARY_PATH = "C:\ta-lib\lib"
```

**Sources**: [README.md:68-174](), [.github/workflows/tests.yml:24-36]()

### Cloning and Building

```bash
# Clone repository
git clone https://github.com/ta-lib/ta-lib-python.git
cd ta-lib-python

# Install in editable mode
make build

# This runs: python3 -m pip install --use-pep517 -e .
```

The `make build` command ([Makefile:3-4]()) installs the package in editable mode using pip. This allows code changes to be immediately reflected without reinstalling, except for Cython code which requires rebuilding.

**Sources**: [Makefile:3-4](), [DEVELOPMENT:1-10]()

## Project Structure for Developers

Understanding the codebase structure is essential for development:

```mermaid
graph TD
    subgraph "Source Files"
        INIT["talib/__init__.py<br/>_wrapper function<br/>pandas/polars support"]
        
        TA_LIB_PYX["talib/_ta_lib.pyx<br/>Main Cython module<br/>C declarations"]
        
        COMMON["talib/_common.pxi<br/>check_array<br/>check_length<br/>make_double_array"]
        
        FUNC["talib/_func.pxi<br/>Generated<br/>~200 array functions"]
        
        ABSTRACT["talib/_abstract.pxi<br/>Function class<br/>get_function_groups"]
        
        STREAM["talib/_stream.pxi<br/>Generated<br/>streaming functions"]
    end
    
    subgraph "Build Tools"
        GEN_FUNC["tools/generate_func.py"]
        GEN_STREAM["tools/generate_stream.py"]
        SETUP["setup.py"]
    end
    
    subgraph "Tests"
        TEST_FUNC["tests/test_func.py<br/>Function API tests"]
        TEST_ABS["tests/test_abstract.py<br/>Abstract API tests"]
        TEST_PANDAS["tests/test_pandas.py<br/>pandas integration"]
        TEST_POLARS["tests/test_polars.py<br/>polars integration"]
        TEST_STREAM["tests/test_stream.py<br/>Streaming API tests"]
    end
    
    GEN_FUNC -.generates.-> FUNC
    GEN_STREAM -.generates.-> STREAM
    
    TA_LIB_PYX --> COMMON
    TA_LIB_PYX --> FUNC
    TA_LIB_PYX --> ABSTRACT
    TA_LIB_PYX --> STREAM
    
    TEST_FUNC -.tests.-> INIT
    TEST_ABS -.tests.-> INIT
    TEST_PANDAS -.tests.-> INIT
    TEST_POLARS -.tests.-> INIT
    TEST_STREAM -.tests.-> INIT
    
    style FUNC fill:#fff4e1
    style STREAM fill:#fff4e1
    style GEN_FUNC fill:#ffe1e1
    style GEN_STREAM fill:#ffe1e1
```

### File Descriptions

| File | Purpose | Editable |
|------|---------|----------|
| `talib/__init__.py` | Public API, pandas/polars wrapper | Yes |
| `talib/_ta_lib.pyx` | Main Cython module, C declarations | Yes |
| `talib/_common.pxi` | Shared utilities, validation functions | Yes |
| `talib/_func.pxi` | Generated array function wrappers | **No** - regenerate via `make generate` |
| `talib/_stream.pxi` | Generated streaming function wrappers | **No** - regenerate via `make generate` |
| `talib/_abstract.pxi` | Abstract API implementation | Yes |
| `tools/generate_func.py` | Code generator for `_func.pxi` | Yes |
| `tools/generate_stream.py` | Code generator for `_stream.pxi` | Yes |
| `setup.py` | Build configuration | Yes |

**Sources**: [DEVELOPMENT:21-49]()

## Testing

The test suite is located in the `tests/` directory and uses pytest for test execution.

### Test Organization

```mermaid
graph TB
    subgraph "Test Suite"
        TEST_FUNC["test_func.py<br/>Function API<br/>SMA, MACD, RSI<br/>NumPy arrays"]
        
        TEST_ABS["test_abstract.py<br/>Abstract API<br/>Function class<br/>Metadata queries"]
        
        TEST_PANDAS["test_pandas.py<br/>pandas.Series<br/>pandas.DataFrame<br/>Index preservation"]
        
        TEST_POLARS["test_polars.py<br/>polars.Series<br/>polars.DataFrame<br/>Schema preservation"]
        
        TEST_STREAM["test_stream.py<br/>Streaming API<br/>stream.SMA<br/>Incremental calc"]
    end
    
    subgraph "Test Execution"
        PYTEST["pytest<br/>Test runner"]
        FIXTURES["Test fixtures<br/>Sample data<br/>Expected results"]
    end
    
    subgraph "CI Integration"
        TESTS_YML["tests.yml<br/>Python 3.9-3.14<br/>Ubuntu latest"]
    end
    
    TEST_FUNC --> PYTEST
    TEST_ABS --> PYTEST
    TEST_PANDAS --> PYTEST
    TEST_POLARS --> PYTEST
    TEST_STREAM --> PYTEST
    
    FIXTURES --> PYTEST
    
    PYTEST --> TESTS_YML
    
    style TEST_FUNC fill:#e8f5e9
    style TEST_ABS fill:#e8f5e9
    style TEST_PANDAS fill:#fff4e1
    style TEST_POLARS fill:#fff4e1
```

### Running Tests Locally

```bash
# Run all tests
make test

# This runs: pytest tests/

# Run specific test file
pytest tests/test_func.py

# Run with verbose output
pytest -v tests/

# Run specific test function
pytest tests/test_func.py::test_SMA
```

The [Makefile:29-30]() `test` target first runs `make build` to ensure the package is installed in editable mode, then executes pytest.

### Test Requirements

Test dependencies are specified in `requirements_test.txt` and include:
- pytest
- numpy
- pandas
- polars (optional, for polars integration tests)

**Sources**: [Makefile:29-30](), [.github/workflows/tests.yml:45-49]()

### Continuous Integration

The CI system uses GitHub Actions to run tests on every push and pull request. The [.github/workflows/tests.yml:1-50]() workflow:

1. Tests against Python versions: 3.9, 3.10, 3.11, 3.12, 3.13, 3.14
2. Installs TA-Lib C library using `tools/build_talib_linux.sh`
3. Builds the Cython extension with `python setup.py build_ext --inplace`
4. Runs flake8 linting on critical errors
5. Executes pytest with `PYTHONPATH=.` and `LD_LIBRARY_PATH` set

The CI environment variables are set at [.github/workflows/tests.yml:34-36]() and [.github/workflows/tests.yml:48-49]():

```yaml
TA_INCLUDE_PATH: "ta-lib-install/include"
TA_LIBRARY_PATH: "ta-lib-install/lib"
LD_LIBRARY_PATH: "ta-lib-install/lib"
```

**Sources**: [.github/workflows/tests.yml:1-50]()

## Development Best Practices

### Code Modification Workflow

```mermaid
graph TD
    MODIFY["Modify Code"] --> CHECK_TYPE{"Type of Change?"}
    
    CHECK_TYPE --> |"Python code<br/>(talib/__init__.py)"| TEST["make test"]
    
    CHECK_TYPE --> |"Cython code<br/>(_ta_lib.pyx, _common.pxi)"| REBUILD["make clean<br/>make build"]
    
    CHECK_TYPE --> |"Generation scripts<br/>(generate_*.py)"| REGEN["make generate<br/>make build"]
    
    CHECK_TYPE --> |"Build config<br/>(setup.py)"| CLEAN_BUILD["make clean<br/>make build"]
    
    REBUILD --> TEST
    REGEN --> TEST
    CLEAN_BUILD --> TEST
    
    TEST --> |Pass| COMMIT["git commit"]
    TEST --> |Fail| DEBUG["Debug Issues"]
    
    DEBUG --> MODIFY
    
    COMMIT --> PUSH["git push"]
    PUSH --> PR["Pull Request"]
    
    style MODIFY fill:#f9f9f9
    style TEST fill:#fff4e1
    style COMMIT fill:#e8f5e9
```

### Common Development Scenarios

#### Adding Support for a New TA-Lib Function

If the upstream TA-Lib C library adds a new function:

1. Update the TA-Lib C library to the version containing the new function
2. Run `make generate` to regenerate `_func.pxi` and `_stream.pxi`
3. Rebuild with `make build`
4. Add tests for the new function in `tests/test_func.py`
5. Run `make test` to verify

#### Modifying Input Validation Logic

The validation logic is in [talib/_common.pxi](). To modify:

1. Edit `talib/_common.pxi` (functions like `check_array`, `check_length`, `check_begidx`)
2. Run `make clean` to remove cached builds
3. Run `make build` to rebuild with changes
4. Run `make test` to verify changes don't break existing tests

#### Improving pandas/polars Support

The wrapper logic is in [talib/__init__.py](). To modify:

1. Edit the `_wrapper` function in `talib/__init__.py`
2. No rebuild needed for pure Python changes
3. Run `make test` immediately
4. Verify with `tests/test_pandas.py` and `tests/test_polars.py`

**Sources**: [DEVELOPMENT:1-49]()

## Performance Testing

The [tools/perf_talib.py]() script benchmarks indicator performance:

```bash
# Run performance tests
make perf

# This runs: python3 tools/perf_talib.py
```

The performance script typically measures:
- Execution time for common indicators (SMA, EMA, MACD, RSI)
- Comparison with equivalent pandas operations
- Memory usage patterns
- Performance with different array sizes

**Sources**: [Makefile:26-27]()

## Build Artifacts and Cleanup

### Generated Artifacts

The build process creates several artifacts:

| Artifact | Location | Purpose |
|----------|----------|---------|
| `_ta_lib.c` | `talib/_ta_lib.c` | Generated C code from Cython |
| Extension module | `talib/_ta_lib.*.so` (Linux/macOS)<br/>`talib/_ta_lib.*.pyd` (Windows) | Compiled Python extension |
| Build directory | `build/` | Intermediate build files |
| Egg info | `*.egg-info/` | Package metadata |

### Cleaning Build Files

```bash
# Remove build artifacts
make clean

# This removes: build/, talib/_ta_lib.so, talib/*.pyc
```

The [.gitignore:1-11]() file ensures build artifacts are not committed:

```
build/
dist/
*.so
*.pyc
*.egg-info/
```

**Sources**: [Makefile:23-24](), [.gitignore:1-11]()

## Contributing Guidelines

### Code Style

- Follow PEP 8 for Python code
- Use meaningful variable and function names
- Add docstrings for public functions
- Keep line length reasonable (127 characters is the GitHub editor width)

The CI runs flake8 linting ([.github/workflows/tests.yml:38-43]()):
```bash
flake8 talib --count --select=E9,F63,F7,F82 --show-source --statistics
```

This checks for:
- `E9`: Runtime errors
- `F63`: Invalid syntax
- `F7`: Syntax errors
- `F82`: Undefined names

### Pull Request Process

1. Fork the repository
2. Create a feature branch: `git checkout -b feature-name`
3. Make changes following the development workflow
4. Ensure all tests pass: `make test`
5. Commit with descriptive messages
6. Push to your fork: `git push origin feature-name`
7. Create a pull request against the `master` branch
8. Wait for CI tests to pass
9. Address review feedback

### Important Notes for Contributors

- **Never modify `_func.pxi` or `_stream.pxi` directly** - these files are code-generated
- Ensure the TA-Lib C library is properly installed before building
- Set `TA_INCLUDE_PATH` and `TA_LIBRARY_PATH` environment variables if TA-Lib is in a non-standard location
- Test changes on your platform before submitting
- Include test cases for new functionality

**Sources**: [DEVELOPMENT:1-49](), [.github/workflows/tests.yml:1-50](), [README.md:175-396]()

## Troubleshooting Development Issues

### Build Failures

If `make build` fails with errors about missing TA-Lib headers:
1. Verify TA-Lib C library is installed
2. Check `TA_INCLUDE_PATH` and `TA_LIBRARY_PATH` environment variables
3. Try setting explicit paths: `export TA_INCLUDE_PATH=/usr/local/include`

### Test Failures

If tests fail with import errors:
1. Ensure `make build` completed successfully
2. Check that `talib/_ta_lib.*.so` exists
3. Verify `LD_LIBRARY_PATH` includes TA-Lib library path (Linux)
4. On macOS, verify library paths with `otool -L talib/_ta_lib.*.so`

### Code Generation Issues

If `make generate` fails:
1. Ensure TA-Lib C library is installed and accessible
2. Verify Python can import `talib._ta_lib` module
3. Check that `TA_LIBRARY_PATH` is set correctly
4. Try running `python3 tools/generate_func.py` directly to see detailed errors

**Sources**: [README.md:175-396](), [DEVELOPMENT:1-49]()

---

# Page: Building from Source

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.gitignore](.gitignore)
- [COPYRIGHT](COPYRIGHT)
- [DEVELOPMENT](DEVELOPMENT)
- [LICENSE](LICENSE)
- [Makefile](Makefile)
- [README.md](README.md)
- [setup.py](setup.py)
- [talib/__init__.py](talib/__init__.py)

</details>



This page documents the process for building the ta-lib-python wrapper from source code. Building from source is required when binary wheels are unavailable for your platform or when developing/testing changes to the codebase.

The build process has three phases:
1. Install the TA-Lib C library (0.4.x or 0.6.x)
2. Generate Cython interface files (`_func.pxi`, `_stream.pxi`) from C headers
3. Compile the Python extension module (`_ta_lib.so` or `_ta_lib.pyd`)

## Prerequisites

### TA-Lib C Library

The ta-lib-python wrapper requires the TA-Lib C library (version 0.4.0 or 0.6.x) to be installed on your system before building. The Python extension links against this library at compile time.

**Linux/Unix:**

Download [ta-lib-0.6.4-src.tar.gz](https://github.com/ta-lib/ta-lib/releases/download/v0.6.4/ta-lib-0.6.4-src.tar.gz) and build:

```bash
tar -xzf ta-lib-0.6.4-src.tar.gz
cd ta-lib-0.6.4/
./configure --prefix=/usr
make
sudo make install
```

For custom installation paths:
```bash
./configure --prefix=/opt/ta-lib
make
sudo make install
```

Note: If building with `make -jX` fails, rerun `make -jX` followed by `sudo make install` as documented in [README.md:137-138]().

**macOS:**

```bash
brew install ta-lib
```

Homebrew installs to `/opt/homebrew/opt/ta-lib/` on Apple Silicon or `/usr/local/opt/ta-lib/` on Intel. These paths are included in the default search locations in [setup.py:23-24]() and [setup.py:33-34]().

For Apple Silicon, ensure ARM64 architecture:
```bash
arch -arm64 brew install ta-lib
```

**Windows:**

Download and run the installer [ta-lib-0.6.4-windows-x86_64.msi](https://github.com/ta-lib/ta-lib/releases/download/v0.6.4/ta-lib-0.6.4-windows-x86_64.msi) which installs to `C:\Program Files\TA-Lib\` by default.

Alternatively, extract the ZIP archive to `C:\ta-lib\`:
- [ta-lib-0.6.4-windows-x86_64.zip](https://github.com/ta-lib/ta-lib/releases/download/v0.6.4/ta-lib-0.6.4-windows-x86_64.zip) (64-bit)
- [ta-lib-0.6.4-windows-x86_32.zip](https://github.com/ta-lib/ta-lib/releases/download/v0.6.4/ta-lib-0.6.4-windows-x86_32.zip) (32-bit)

The directory structure should contain header files and `ta-lib-static.lib`.

Sources: [README.md:110-122](), [setup.py:37-49]()

### Python Build Dependencies

Required packages for building from source:

```bash
pip install setuptools wheel Cython numpy
```

The `setuptools`, `wheel`, and `Cython` dependencies are declared as build requirements. The minimum Python version is 3.9. NumPy 2.x is required for ta-lib-python 0.6.x (NumPy 1.x for ta-lib-python 0.4.x/0.5.x).

Sources: [README.md:40-42]()

## Build System Overview

```mermaid
graph TB
    subgraph "Source_Files"
        ta_lib_pyx["talib/_ta_lib.pyx"]
        common_pxi["talib/_common.pxi"]
        abstract_pxi["talib/_abstract.pxi"]
    end
    
    subgraph "Code_Generation"
        generate_func["tools/generate_func.py"]
        generate_stream["tools/generate_stream.py"]
        ta_func_h["ta_func.h<br/>(from installed TA-Lib)"]
        
        ta_func_h --> generate_func
        ta_func_h --> generate_stream
        
        generate_func --> func_pxi["talib/_func.pxi<br/>(generated)"]
        generate_stream --> stream_pxi["talib/_stream.pxi<br/>(generated)"]
    end
    
    subgraph "Build_System"
        setup_py["setup.py"]
        makefile["Makefile"]
        
        makefile -->|"make generate"| generate_func
        makefile -->|"make generate"| generate_stream
        makefile -->|"make build"| setup_py
    end
    
    subgraph "Cython_Compilation"
        cython_compiler["Cython"]
        
        ta_lib_pyx --> cython_compiler
        func_pxi --> cython_compiler
        stream_pxi --> cython_compiler
        common_pxi --> cython_compiler
        abstract_pxi --> cython_compiler
        
        cython_compiler --> ta_lib_c["talib/_ta_lib.c"]
    end
    
    subgraph "C_Compilation"
        c_compiler["C Compiler"]
        numpy_include["numpy.get_include()"]
        libta_lib["libta-lib.so/.dylib<br/>or ta-lib-static.lib"]
        
        ta_lib_c --> c_compiler
        numpy_include --> c_compiler
        libta_lib --> c_compiler
        
        c_compiler --> extension["talib/_ta_lib.so<br/>or _ta_lib.pyd"]
    end
    
    subgraph "Library_Detection"
        setup_py --> lib_search["Library search<br/>setup.py:60-68"]
        env_vars["TA_INCLUDE_PATH<br/>TA_LIBRARY_PATH<br/>setup.py:51-55"]
        
        env_vars -.-> lib_search
        lib_search --> libta_lib
    end
```

**Build Pipeline Architecture**

The build process uses `make generate` to create Cython wrappers from C headers, then `make build` invokes `setup.py` which uses Cython to generate C code and the C compiler to create the extension module.

Sources: [Makefile:3-15](), [setup.py:1-108]()

## Cloning the Repository

```bash
git clone https://github.com/ta-lib/ta-lib-python.git
cd ta-lib-python
```

Repository structure:

| Type | Files |
|------|-------|
| Hand-written Cython | `talib/_ta_lib.pyx`, `talib/_common.pxi`, `talib/_abstract.pxi` |
| Code generators | `tools/generate_func.py`, `tools/generate_stream.py` |
| Build configuration | `setup.py`, `Makefile` |
| Generated (not in repo) | `talib/_func.pxi`, `talib/_stream.pxi` |

The generated `.pxi` files must be created before building via `make generate`.

Sources: [Makefile:9-15](), [DEVELOPMENT:22-41]()

## Code Generation Step

Generate the Cython interface files that wrap the ~150 TA-Lib C functions:

```bash
make generate
```

This executes two code generation scripts defined in [Makefile:9-15]():

### Function API Generation

```bash
python3 tools/generate_func.py > talib/_func.pxi
```

The `generate_func.py` script parses `ta_func.h` from the installed TA-Lib C library to extract function signatures and generates Cython wrapper functions. Each generated function includes:
- Input validation via `check_array()`, `check_length()`, `check_begidx()` from `_common.pxi`
- Output array allocation via `make_double_array()`
- C function calls to `TA_*` functions (e.g., `TA_SMA`, `TA_MACD`)
- Error handling via `_ta_check_success()`

### Streaming API Generation

```bash
python3 tools/generate_stream.py > talib/_stream.pxi
```

The `generate_stream.py` script generates streaming variants prefixed with `stream_` that process only the latest data point and return scalar values instead of arrays, optimized for real-time calculations.

Both `.pxi` files are included by `talib/_ta_lib.pyx` and must exist before compilation.

Sources: [Makefile:9-13](), [DEVELOPMENT:28-30, 40-41]()

## Compilation and Installation

### Development Build (Editable Mode)

```bash
make build
```

Executes [Makefile:3-4]():
```bash
python3 -m pip install --use-pep517 -e .
```

Editable mode links to the source directory, allowing code modifications without reinstallation.

### Production Installation

```bash
make install
```

Executes [Makefile:6-7]():
```bash
python3 -m pip install --use-pep517 .
```

Copies files to site-packages.

Sources: [Makefile:3-7](), [DEVELOPMENT:8-9]()

## Build Configuration Details

### Extension Configuration

The `Extension` object is configured in [setup.py:95-103]():

| Parameter | Value | Notes |
|-----------|-------|-------|
| `name` | `'talib._ta_lib'` | Extension module name |
| `sources` | `['talib/_ta_lib.pyx']` or `['talib/_ta_lib.c']` | `.pyx` if Cython available ([setup.py:71-76]()), else `.c` |
| `include_dirs` | Platform-specific list | See [setup.py:18-25]() (Unix), [setup.py:40-44]() (Windows) |
| `library_dirs` | Platform-specific list | See [setup.py:26-35]() (Unix), [setup.py:45-49]() (Windows) |
| `libraries` | `[lib_talib_name]` | `'ta-lib'` on Unix ([setup.py:14]()), `'ta-lib-static'` on Windows ([setup.py:39]()) |
| `runtime_library_dirs` | `[]` or `library_dirs` | Empty on Windows, populated on Unix ([setup.py:102]()) |

Sources: [setup.py:95-103]()

### Platform-Specific Library Paths

```mermaid
graph TB
    sys_platform["sys.platform"]
    
    sys_platform -->|"contains 'darwin/linux/bsd/sunos'"| unix_paths
    sys_platform -->|"== 'win32'"| win_paths
    
    subgraph unix_paths["Unix/Linux/macOS Paths"]
        lib_talib_name_unix["lib_talib_name = 'ta-lib'<br/>setup.py:14"]
        include_dirs_unix["include_dirs list<br/>setup.py:18-25"]
        library_dirs_unix["library_dirs list<br/>setup.py:26-35"]
    end
    
    subgraph win_paths["Windows Paths"]
        lib_talib_name_win["lib_talib_name = 'ta-lib-static'<br/>setup.py:39"]
        include_dirs_win["include_dirs list<br/>setup.py:40-44"]
        library_dirs_win["library_dirs list<br/>setup.py:45-49"]
    end
    
    subgraph env_override["Environment Variable Override"]
        ta_include["TA_INCLUDE_PATH<br/>setup.py:51-52"]
        ta_library["TA_LIBRARY_PATH<br/>setup.py:54-55"]
    end
    
    ta_include -.-> include_dirs_unix
    ta_include -.-> include_dirs_win
    ta_library -.-> library_dirs_unix
    ta_library -.-> library_dirs_win
    
    library_dirs_unix --> lib_detect
    library_dirs_win --> lib_detect
    
    lib_detect["os.listdir() search<br/>setup.py:60-66"]
    lib_detect -->|"not found"| warn["warnings.warn()<br/>setup.py:68"]
```

**Library Path Detection**

The `setup.py` script detects the platform via `sys.platform` ([setup.py:16-49]()), sets default paths, and allows override via environment variables ([setup.py:51-55]()). It verifies library existence using `os.listdir()` ([setup.py:60-68]()).

Sources: [setup.py:16-68]()

### Unix/Linux/macOS Paths

Default include directories ([setup.py:18-25]()):
```python
'/usr/include'
'/usr/local/include'
'/opt/include'
'/opt/local/include'
'/opt/homebrew/include'
'/opt/homebrew/opt/ta-lib/include'
```

Default library directories ([setup.py:26-35]()):
```python
'/usr/lib'
'/usr/local/lib'
'/usr/lib64'
'/usr/local/lib64'
'/opt/lib'
'/opt/local/lib'
'/opt/homebrew/lib'
'/opt/homebrew/opt/ta-lib/lib'
```

Library name: `lib_talib_name = 'ta-lib'` ([setup.py:14]()) searches for `libta-lib.so` or `libta-lib.dylib`.

### Windows Paths

Default include directories ([setup.py:40-44]()):
```python
r"c:\ta-lib\c\include"
r"c:\Program Files\TA-Lib\include"
r"c:\Program Files (x86)\TA-Lib\include"
```

Default library directories ([setup.py:45-49]()):
```python
r"c:\ta-lib\c\lib"
r"c:\Program Files\TA-Lib\lib"
r"c:\Program Files (x86)\TA-Lib\lib"
```

Library name: `lib_talib_name = 'ta-lib-static'` ([setup.py:39]()) searches for `ta-lib-static.lib`.

Sources: [setup.py:37-49]()

### Custom Library Paths

Override default search paths using environment variables ([setup.py:51-55]()):

```bash
# Unix/Linux/macOS
export TA_INCLUDE_PATH="/custom/path/to/include"
export TA_LIBRARY_PATH="/custom/path/to/lib"

# Multiple paths separated by os.pathsep (: on Unix, ; on Windows)
export TA_INCLUDE_PATH="/path1:/path2:/path3"
export TA_LIBRARY_PATH="/lib1:/lib2:/lib3"

# Windows
set TA_INCLUDE_PATH="C:\custom\include"
set TA_LIBRARY_PATH="C:\custom\lib"

# Multiple paths
set TA_INCLUDE_PATH="C:\path1;C:\path2"
set TA_LIBRARY_PATH="C:\lib1;C:\lib2"
```

The `setup.py` script splits paths using `os.environ['TA_INCLUDE_PATH'].split(os.pathsep)` ([setup.py:52]()) and similar for `TA_LIBRARY_PATH` ([setup.py:55]()).

Sources: [setup.py:51-55](), [README.md:189-199]()

### Library Detection

The build system verifies that the TA-Lib library exists before compilation [setup.py:60-68]():

```python
for path in library_dirs:
    try:
        files = os.listdir(path)
        if any(lib_talib_name in f for f in files):
            break
    except OSError:
        pass
else:
    warnings.warn('Cannot find ta-lib library, installation may fail.')
```

If no library is found, a warning is issued but the build continues. The actual link failure will occur during compilation if the library is truly missing.

Sources: [setup.py:60-68]()

## Cython Compilation Process

### NumpyBuildExt Custom Command

The `NumpyBuildExt` class ([setup.py:78-91]()) extends `build_ext` to add NumPy's include directory dynamically:

```python
def build_extensions(self):
    numpy_incl = numpy.get_include()
    for ext in self.extensions:
        ext.include_dirs.append(numpy_incl)
    super().build_extensions()
```

This calls `numpy.get_include()` ([setup.py:87]()) to locate NumPy headers, which provide the C API for array operations. The custom command class is registered via `cmdclass = {'build_ext': NumpyBuildExt}` ([setup.py:93]()).

Sources: [setup.py:78-93]()

### Cython Detection

Cython availability is detected via import ([setup.py:71-76]()):

```python
try:
    from Cython.Distutils import build_ext
    has_cython = True
except ImportError:
    from setuptools.command.build_ext import build_ext
    has_cython = False
```

The `has_cython` flag determines the source file: `'talib/_ta_lib.pyx'` if `True`, else `'talib/_ta_lib.c'` ([setup.py:98]()). Source distributions include pre-generated `_ta_lib.c` for users without Cython.

Sources: [setup.py:71-76, 98]()

### Manual Cython Compilation

Manually compile Cython sources for development:

```bash
make cython    # Generates talib/_ta_lib.c
make annotate  # Generates annotated HTML
```

The `make cython` target ([Makefile:17-18]()) runs:
```bash
cython talib/_ta_lib.pyx
```

The `make annotate` target ([Makefile:20-21]()) runs:
```bash
cython -a talib/_ta_lib.pyx
```

This generates `_ta_lib.html` showing Python/C interaction analysis.

Sources: [Makefile:17-21]()

## Build Artifacts

Successful compilation produces:

| File | Description | Location |
|------|-------------|----------|
| `_ta_lib.so` | Compiled extension (Unix) | `talib/_ta_lib.so` |
| `_ta_lib.pyd` | Compiled extension (Windows) | `talib/_ta_lib.pyd` |
| `_ta_lib.c` | Generated C code | `talib/_ta_lib.c` (if Cython used) |
| `build/` | Build artifacts | `build/lib.*` directories |

The `.so` or `.pyd` file is the Python extension module that can be imported as `talib._ta_lib`.

## Testing the Build

Verify the build with the test suite:

```bash
make test
```

Executes ([Makefile:29-30]()):
```bash
pytest tests/
```

Test coverage includes:
- `test_func.py`: Function API tests for ~200 indicators
- `test_abstract.py`: Abstract API tests
- `test_stream.py`: Streaming API tests
- `test_pandas.py`: Pandas Series/DataFrame compatibility
- `test_polars.py`: Polars Series/DataFrame compatibility

Sources: [Makefile:29-30](), [DEVELOPMENT:19]()

## Cleaning Build Artifacts

Remove build artifacts:

```bash
make clean
```

Removes ([Makefile:23-24]()):
```bash
rm -rf build talib/_ta_lib.so talib/*.pyc
```

- `build/` directory
- `talib/_ta_lib.so` or `talib/_ta_lib.pyd` (compiled extension)
- `talib/*.pyc` (Python bytecode)

Generated `.pxi` files are not removed; regenerate with `make generate`.

Sources: [Makefile:23-24]()

## Troubleshooting

### Library Not Found

**Problem:** Warning from [setup.py:68](): `Cannot find ta-lib library, installation may fail.`

**Solution:** Verify TA-Lib C library installation and set `TA_LIBRARY_PATH`:

```bash
# Verify library exists
ls -l /usr/local/lib/libta-lib*  # Unix
dir C:\ta-lib\c\lib\ta-lib-static.lib  # Windows

# Set environment variable
export TA_LIBRARY_PATH="/usr/local/lib"  # Unix
set TA_LIBRARY_PATH="C:\ta-lib\c\lib"   # Windows
```

### Header Files Not Found

**Problem:** Compilation error: `fatal error: ta-lib/ta_defs.h: No such file or directory` (from [README.md:206-209]())

**Solution:** Verify headers exist and set `TA_INCLUDE_PATH`:

```bash
# Verify headers
ls -l /usr/local/include/ta-lib/ta_defs.h  # Unix
dir C:\ta-lib\c\include\ta_defs.h           # Windows

# Set environment variable
export TA_INCLUDE_PATH="/usr/local/include"  # Unix
set TA_INCLUDE_PATH="C:\ta-lib\c\include"   # Windows
```

### NumPy Version Incompatibility

**Problem:** Compilation errors related to NumPy API.

**Solution:** Match NumPy version to ta-lib-python version per [README.md:40-42]():

| ta-lib-python | NumPy Version | TA-Lib C Version |
|---------------|---------------|------------------|
| 0.4.x | 1.x | 0.4.x |
| 0.5.x | 2.x | 0.4.x |
| 0.6.x | 2.x | 0.6.x |

```bash
pip install --upgrade numpy
```

### Cython Not Found

**Problem:** Cannot compile `_ta_lib.pyx`.

**Solution:** Install Cython or use pre-generated C file:

```bash
pip install Cython
```

Source distributions include `_ta_lib.c` which is used when `has_cython = False` ([setup.py:71-76]()).

### Permission Denied

**Problem:** Cannot write to installation directory.

**Solution:** Use a virtual environment or install in user mode:

```bash
# Virtual environment (recommended)
python3 -m venv venv
source venv/bin/activate  # Unix
venv\Scripts\activate  # Windows
pip install -e .

# User installation
pip install --user -e .
```

## Source Distribution Creation

Create a source distribution:

```bash
make sdist
```

Executes ([Makefile:32-33]()):
```bash
python3 -m build --sdist
```

The `.tar.gz` contains:
- Python wrapper: `talib/__init__.py`
- Cython sources: `talib/_ta_lib.pyx`, `talib/*.pxi`
- Pre-generated C code: `talib/_ta_lib.c`
- Build files: `setup.py`, `pyproject.toml`

Users installing from the source distribution need the TA-Lib C library but not Cython.

Sources: [Makefile:32-33]()

## Platform-Specific Notes

### Apple Silicon (M1/M2/M3/M4)

Homebrew on Apple Silicon installs to `/opt/homebrew/` ([setup.py:23-24, 33-34]()). Install ARM64 version:

```bash
arch -arm64 brew install ta-lib
```

Set environment variables as documented in [README.md:96-101]():

```bash
export TA_INCLUDE_PATH="$(brew --prefix ta-lib)/include"
export TA_LIBRARY_PATH="$(brew --prefix ta-lib)/lib"
```

### Linux ARM64/aarch64

Build TA-Lib from source with explicit architecture per [README.md:346]():

```bash
./configure --build=aarch64-unknown-linux-gnu
make
sudo make install
```

Alternative: Copy newer `config.guess` ([README.md:353-355]()) to work around detection issues.

### Windows MSVC

Requires Microsoft Visual C++ compiler (Visual Studio or Build Tools). Uses static library `ta-lib-static.lib` ([setup.py:39]()), no runtime DLL needed.

Sources: [setup.py:23-24, 33-34, 39](), [README.md:88-108, 341-361]()

## Next Steps

After successfully building from source:

1. Run tests to verify functionality: [Testing](#5.2)
2. Review contribution guidelines: [Contributing](#5.3)
3. Understand the code generation workflow: [Code Generation](#2.3)
4. Explore the architecture: [Architecture](#2)

Sources: Overall documentation structure

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/wheels.yml](.github/workflows/wheels.yml)
- [Makefile](Makefile)
- [requirements.txt](requirements.txt)
- [requirements_dev.txt](requirements_dev.txt)
- [requirements_test.txt](requirements_test.txt)
- [tests/test_abstract.py](tests/test_abstract.py)
- [tests/test_func.py](tests/test_func.py)
- [tests/test_pandas.py](tests/test_pandas.py)
- [tests/test_polars.py](tests/test_polars.py)
- [tools/build_talib_linux.sh](tools/build_talib_linux.sh)
- [tools/build_talib_macos.sh](tools/build_talib_macos.sh)
- [tools/build_talib_windows.cmd](tools/build_talib_windows.cmd)

</details>



This document covers the testing infrastructure and methodologies used in the ta-lib-python project. It explains the test suite structure, execution methods, and guidelines for writing new tests.

For information about building the project from source, see [Building from Source](#5.1). For performance testing and optimization techniques, see [Performance Optimization](#5.3).

## Test Suite Structure

The ta-lib-python project uses a comprehensive test suite organized around the three main API interfaces. The testing infrastructure validates functionality across different data types, input validation, and integration scenarios.

```mermaid
graph TD
    subgraph "Test Suite Organization"
        TestDir["tests/"]
        TestFunc["test_func.py<br/>Function API Tests"]
        TestAbstract["test_abstract.py<br/>Abstract API Tests"]
        TestStream["test_stream.py<br/>Streaming API Tests"]
        TestData["test_data/<br/>Test Data Files"]
    end
    
    subgraph "Test Categories"
        UnitTests["Unit Tests<br/>Individual functions"]
        IntegrationTests["Integration Tests<br/>Data type compatibility"]
        ValidationTests["Validation Tests<br/>Input/output validation"]
        PerformanceTests["Performance Tests<br/>Threading & speed"]
    end
    
    subgraph "Test Data Types"
        NumpyTests["NumPy Array Tests"]
        PandasTests["Pandas Series/DataFrame Tests"]
        PolarsTests["Polars Integration Tests"]
        EdgeCaseTests["Edge Case Tests<br/>NaN handling, empty arrays"]
    end
    
    TestDir --> TestFunc
    TestDir --> TestAbstract
    TestDir --> TestStream
    TestDir --> TestData
    
    TestFunc --> UnitTests
    TestAbstract --> IntegrationTests
    TestFunc --> ValidationTests
    TestAbstract --> PerformanceTests
    
    UnitTests --> NumpyTests
    IntegrationTests --> PandasTests
    IntegrationTests --> PolarsTests
    ValidationTests --> EdgeCaseTests
```

**Test Suite Architecture**

Sources: [tests/test_func.py:1-198](), [tests/test_abstract.py:1-370]()

## Function API Testing

The `test_func.py` module contains comprehensive tests for the direct function call interface, focusing on input validation, mathematical accuracy, and edge case handling.

### Core Validation Tests

| Test Function | Purpose | Key Validations |
|---------------|---------|-----------------|
| `test_talib_version` | Version verification | TA-Lib C library version |
| `test_num_functions` | Function count validation | Expected 158 functions |
| `test_input_wrong_type` | Type validation | Integer array rejection |
| `test_input_lengths` | Array length validation | Mismatched input arrays |

### Data Handling Tests

```mermaid
graph LR
    subgraph "Input Validation Flow"
        InputData["Input Data"]
        TypeCheck["Type Checking<br/>test_input_wrong_type"]
        LengthCheck["Length Validation<br/>test_input_lengths"]
        NaNCheck["NaN Handling<br/>test_input_nans"]
        ProcessingStep["TA-Lib Function"]
        OutputValidation["Output Validation"]
    end
    
    subgraph "Edge Cases"
        AllNaNs["All NaN Input<br/>test_input_allnans"]
        PartialNaNs["Partial NaN Input<br/>test_input_nans"]
        EmptyArrays["Empty Arrays"]
        UnstablePeriods["Unstable Periods<br/>test_unstable_period"]
    end
    
    InputData --> TypeCheck
    TypeCheck --> LengthCheck
    LengthCheck --> NaNCheck
    NaNCheck --> ProcessingStep
    ProcessingStep --> OutputValidation
    
    AllNaNs --> ProcessingStep
    PartialNaNs --> ProcessingStep
    EmptyArrays --> ProcessingStep
    UnstablePeriods --> ProcessingStep
```

**Function API Testing Flow**

Sources: [tests/test_func.py:17-34](), [tests/test_func.py:36-54](), [tests/test_func.py:56-75]()

### Specific Function Tests

The test suite includes detailed validation for individual technical indicators:

- **Moving Averages**: `test_MIN`, `test_MAX`, `test_DEMA` validate statistical functions
- **Momentum Indicators**: `test_MOM`, `test_RSI` test momentum calculations  
- **Volatility Indicators**: `test_BBANDS` validates Bollinger Bands calculations
- **Pattern Recognition**: `test_CDL3BLACKCROWS` tests candlestick patterns
- **Variable Period Functions**: `test_MAVP`, `test_MAXINDEX` test adaptive period functions

Sources: [tests/test_func.py:77-127](), [tests/test_func.py:148-170](), [tests/test_func.py:172-198]()

## Abstract API Testing

The `test_abstract.py` module validates the object-oriented Function class interface, focusing on flexibility, metadata handling, and data type integration.

### Integration Testing

```mermaid
graph TD
    subgraph "Abstract API Test Structure"
        FunctionClass["abstract.Function<br/>Class Instance"]
        
        subgraph "Input Handling Tests"
            PandasTest["test_pandas<br/>DataFrame/Series support"]
            InputNamesTest["test_input_names<br/>Parameter mapping"]
            InputArraysTest["test_input_arrays<br/>Data validation"]
        end
        
        subgraph "Parameter Management"
            ParametersTest["test_parameters<br/>Parameter setting/getting"]
            LookbackTest["test_lookback<br/>Period calculation"]
            TypeCheckTest["test_parameter_type_checking<br/>Type validation"]
        end
        
        subgraph "Advanced Features"
            ThreadingTest["test_threading<br/>Concurrent execution"]
            InfoTest["test_info<br/>Metadata retrieval"]
            CallSignatureTest["test_call_supports_same_signature<br/>API compatibility"]
        end
    end
    
    FunctionClass --> InputNamesTest
    FunctionClass --> InputArraysTest
    FunctionClass --> ParametersTest
    
    InputNamesTest --> PandasTest
    ParametersTest --> LookbackTest
    ParametersTest --> TypeCheckTest
    
    FunctionClass --> ThreadingTest
    FunctionClass --> InfoTest
    FunctionClass --> CallSignatureTest
```

**Abstract API Testing Architecture**

Sources: [tests/test_abstract.py:23-68](), [tests/test_abstract.py:172-225](), [tests/test_abstract.py:227-258]()

### Threading Safety Tests

The test suite includes comprehensive threading validation to ensure thread-safe operation in concurrent environments:

```python
def test_threading():
    # Multi-threaded RSI calculation test
    # Tests concurrent access with different data sizes
    # Validates thread safety across THREADS=4 workers
```

Sources: [tests/test_abstract.py:327-370]()

## Test Execution Methods

### Local Development Testing

The project provides multiple ways to execute the test suite during development:

| Method | Command | Purpose |
|--------|---------|---------|
| Direct pytest | `pytest tests/` | Run all tests |
| Makefile targets | `make test` | Development workflow |
| Docker testing | `docker build --build-arg RUN_TESTS=1` | Containerized testing |
| Module-specific | `pytest tests/test_func.py` | Focused testing |

### CI/CD Integration

```mermaid
graph LR
    subgraph "CI/CD Test Pipeline"
        GitHubActions[".github/workflows/<br/>GitHub Actions"]
        DockerBuild["Dockerfile<br/>Containerized Testing"]
        TestExecution["pytest Execution<br/>RUN_TESTS=1"]
        TestResults["Test Results<br/>Pass/Fail Status"]
    end
    
    subgraph "Test Environment Setup"
        TALibInstall["TA-Lib C Library<br/>Installation"]
        PythonDeps["Python Dependencies<br/>requirements_test.txt"]
        TestData["Test Data<br/>Preparation"]
    end
    
    GitHubActions --> DockerBuild
    DockerBuild --> TALibInstall
    TALibInstall --> PythonDeps
    PythonDeps --> TestData
    TestData --> TestExecution
    TestExecution --> TestResults
```

**CI/CD Testing Pipeline**

The Docker-based testing environment ensures consistent test execution across platforms:

```dockerfile
ARG RUN_TESTS="1"
RUN if [ "$RUN_TESTS" -ne "0" ]; then \
        python -m pip install -r requirements_test.txt \
        && pytest . ; \
    else \
        echo "Skipping tests\n" ; \
    fi
```

Sources: [Dockerfile:39-45]()

## Test Data Management

### Test Fixtures

The test suite uses pytest fixtures to provide consistent test data across different test modules. The `ford_2012` fixture provides historical market data for comprehensive testing scenarios.

### Assertion Utilities

The tests utilize specialized assertion functions for numerical accuracy:

- `assert_array_equal`: Exact array matching
- `assert_array_almost_equal`: Floating-point tolerance matching  
- `assert_array_not_equal`: Inequality validation
- Custom assertion helpers for specific test scenarios

Sources: [tests/test_func.py:1-8](), [tests/test_abstract.py:19-21]()

## Writing New Tests

### Test Naming Conventions

- Function tests: `test_<function_name>()` format
- Validation tests: `test_<validation_type>()` format  
- Integration tests: `test_<feature>()` format

### Required Test Coverage

New tests should validate:

1. **Input Validation**: Type checking, array lengths, parameter ranges
2. **Mathematical Accuracy**: Expected output values with known inputs
3. **Edge Cases**: NaN handling, empty arrays, boundary conditions
4. **Integration**: Compatibility with different data types (NumPy, Pandas, Polars)
5. **Error Handling**: Appropriate exception raising for invalid inputs

### Test Structure Template

```python
def test_new_function():
    # Setup test data
    input_data = np.array([...], dtype=float)
    
    # Execute function
    result = func.NEW_FUNCTION(input_data, timeperiod=14)
    
    # Validate results
    assert_array_almost_equal(result, expected_output)
    assert len(result) == len(input_data)
```

Sources: [tests/test_func.py:100-110](), [tests/test_abstract.py:70-84]()

---

# Page: Performance Testing

# Performance Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [LICENSE](LICENSE)
- [Makefile](Makefile)
- [README.md](README.md)
- [tools/example.py](tools/example.py)
- [tools/perf_talib.py](tools/perf_talib.py)

</details>



This page documents the performance testing tools and methodologies used to benchmark TA-Lib Python wrapper. For comprehensive test suite information including functional testing, see [Testing](#5.2). For building the package from source, see [Building from Source](#5.1).

## Purpose and Scope

The TA-Lib Python wrapper provides performance testing utilities to measure and compare the execution speed of technical indicator calculations. This page covers:

- The `perf_talib.py` benchmarking script for measuring indicator performance
- The `example.py` demonstration script for visual validation
- Running performance tests via Makefile targets
- Understanding performance characteristics and metrics
- Benchmarking methodology and best practices

Performance testing is distinct from functional testing (covered in [Testing](#5.2)) and focuses on execution time measurements rather than correctness validation.

## Performance Testing Tools

The project includes two primary tools for performance evaluation and demonstration:

| Tool | Purpose | Location | Makefile Target |
|------|---------|----------|-----------------|
| `perf_talib.py` | Benchmarking script for measuring indicator execution time | `tools/perf_talib.py` | `make perf` |
| `example.py` | Demonstration script with visualization capabilities | `tools/example.py` | None (run directly) |

### perf_talib.py - Benchmarking Script

The `perf_talib.py` script measures the execution time of multiple technical indicators over repeated iterations. It accepts command-line arguments to configure the test parameters:

```bash
python3 tools/perf_talib.py [TEST_LEN] [LOOPS]
```

**Parameters:**
- `TEST_LEN`: Array length for test data (default: 10000)
- `LOOPS`: Number of iterations to run (default: 1000)

The script generates random data and measures the time required to compute several representative indicators from different categories.

**Structure:**

```mermaid
graph TB
    subgraph "Performance Test Flow"
        ARGS["Parse Command Line Args<br/>TEST_LEN, LOOPS"]
        GEN["Generate Random Data<br/>numpy.random.random(TEST_LEN)"]
        START["Record Start Time<br/>time.time()"]
        LOOP["Loop LOOPS times"]
        CALC["Calculate Indicators<br/>MA, BBANDS, KAMA, CDLMORNINGDOJISTAR"]
        END["Record End Time<br/>time.time()"]
        RESULTS["Output Results<br/>Total time, Time per loop"]
    end
    
    ARGS --> GEN
    GEN --> START
    START --> LOOP
    LOOP --> CALC
    CALC --> LOOP
    LOOP --> END
    END --> RESULTS
```

**Sources:** [tools/perf_talib.py:1-24]()

### example.py - Demonstration Script

The `example.py` script demonstrates both Function API and Abstract API usage patterns with optional visualization using matplotlib:

```bash
python3 tools/example.py [TEST_LEN] [func|abstract]
```

**Parameters:**
- `TEST_LEN`: Array length for test data (default: 100)
- `func|abstract`: API mode selection (default: func)

The script includes two execution paths:
- `func_example()`: Demonstrates Function API usage
- `abstract_example()`: Demonstrates Abstract API usage with parameter configuration

Both paths calculate multiple indicators and optionally plot results using `pylab`.

**Sources:** [tools/example.py:1-59]()

## Performance Test Implementation

### Test Data Generation

The performance test generates random price data using NumPy:

[tools/perf_talib.py:9]()

```python
data = numpy.random.random(TEST_LEN)
```

The script includes a commented-out option to test NaN handling performance by filling the array with NaN values:

[tools/perf_talib.py:11-12]()

This allows testing the NaN propagation behavior documented in the README.

**Sources:** [tools/perf_talib.py:9-12]()

### Indicator Selection

The performance test measures four representative indicators covering different functional categories:

```mermaid
graph LR
    subgraph "Tested Indicators"
        MA["talib.MA<br/>Moving Average<br/>Overlap Studies"]
        BBANDS["talib.BBANDS<br/>Bollinger Bands<br/>Multi-output"]
        KAMA["talib.KAMA<br/>Kaufman Adaptive MA<br/>Adaptive indicator"]
        CDLMORNING["talib.CDLMORNINGDOJISTAR<br/>Candlestick Pattern<br/>4 price inputs"]
    end
    
    LOOP["Main Loop<br/>(LOOPS iterations)"]
    
    LOOP --> MA
    LOOP --> BBANDS
    LOOP --> KAMA
    LOOP --> CDLMORNING
```

These indicators represent:
- **MA**: Simple moving average (basic overlap study)
- **BBANDS**: Multi-output function returning upper, middle, lower bands
- **KAMA**: Adaptive indicator with more complex calculations
- **CDLMORNINGDOJISTAR**: Candlestick pattern requiring OHLC data

[tools/perf_talib.py:16-19]()

**Sources:** [tools/perf_talib.py:15-19](), [README.md:397-437]()

### Timing Methodology

The script uses Python's `time.time()` for elapsed time measurement:

```mermaid
graph TB
    T0["t0 = time.time()<br/>Start timestamp"]
    LOOP["for _ in range(LOOPS):<br/>Execute indicators"]
    T1["t1 = time.time()<br/>End timestamp"]
    TOTAL["Total: t1 - t0"]
    AVG["Average: (t1 - t0) / LOOPS"]
    
    T0 --> LOOP
    LOOP --> T1
    T1 --> TOTAL
    T1 --> AVG
```

[tools/perf_talib.py:14-20]()

The output includes:
1. Test configuration (test_len, loops)
2. Total elapsed time (seconds)
3. Average time per loop (seconds)

[tools/perf_talib.py:21-23]()

**Sources:** [tools/perf_talib.py:14-23]()

## Running Performance Tests

### Via Makefile

The simplest way to run performance tests is using the Makefile target:

```bash
make perf
```

This executes `perf_talib.py` with default parameters (10000 data points, 1000 iterations).

[Makefile:26-27]()

**Sources:** [Makefile:26-27]()

### Custom Parameters

For custom test configurations, run the script directly:

```bash
# Test with 50000 data points, 500 iterations
python3 tools/perf_talib.py 50000 500

# Test with 1000 data points, 10000 iterations
python3 tools/perf_talib.py 1000 10000
```

**Trade-offs:**
- **Larger TEST_LEN**: Tests performance with longer time series, more realistic for production workloads
- **More LOOPS**: Provides more stable timing measurements, reduces variance
- **Smaller TEST_LEN**: Tests startup/overhead costs, useful for real-time streaming scenarios

**Sources:** [tools/perf_talib.py:6-7]()

### Example Demonstrations

The example script demonstrates API usage with visualization:

```bash
# Function API example (default)
python3 tools/example.py 100

# Abstract API example
python3 tools/example.py 100 abstract

# Function API with 500 data points
python3 tools/example.py 500 func
```

The script outputs all available indicator groups and functions before running the selected example:

[tools/example.py:48-51]()

**Sources:** [tools/example.py:1-59]()

## Performance Characteristics

### Claimed Performance

The project documentation states that the Cython-based wrapper produces results "2-4 times faster than the SWIG interface":

[README.md:26-27]()

This performance improvement comes from:
1. **Cython optimization**: Compiled Cython code with minimal Python overhead
2. **NumPy integration**: Direct buffer access without unnecessary copies
3. **Efficient memory allocation**: Pre-allocated output arrays with proper initialization

**Sources:** [README.md:24-27]()

### Performance Factors

Several factors affect indicator calculation performance:

| Factor | Impact | Details |
|--------|--------|---------|
| Array length | Linear scaling | Longer arrays take proportionally more time |
| Lookback period | Constant overhead | Affects number of NaN values, not computation time |
| Multi-output functions | Multiple allocations | Functions like BBANDS allocate multiple output arrays |
| NaN handling | Propagation overhead | NaN values propagate to end of output |
| Data type | Conversion cost | pandas/polars inputs require conversion to NumPy |

### Data Format Performance

```mermaid
graph TB
    subgraph "Input Data Formats - Performance Order"
        NUMPY["numpy.ndarray<br/>(fastest)<br/>Direct C access"]
        PANDAS["pandas.Series<br/>(overhead)<br/>Conversion + index preservation"]
        POLARS["polars.Series<br/>(overhead)<br/>Conversion + schema preservation"]
        DF["DataFrame inputs<br/>(highest overhead)<br/>Column extraction + conversion"]
    end
    
    subgraph "Processing Pipeline"
        DETECT["Type Detection"]
        CONVERT["to_numpy() conversion"]
        CALC["C Library Call"]
        REVERT["Convert back to original type"]
    end
    
    NUMPY --> CALC
    PANDAS --> DETECT
    POLARS --> DETECT
    DF --> DETECT
    DETECT --> CONVERT
    CONVERT --> CALC
    CALC --> REVERT
```

**NumPy arrays** provide the best performance because they bypass the wrapper layer and directly access the C library. **pandas and polars inputs** incur additional overhead for type detection and bidirectional conversion.

**Sources:** [README.md:407-409](), [README.md:468-477]()

## Benchmarking Best Practices

### Test Configuration Guidelines

For reliable performance measurements:

1. **Use realistic data sizes**: Test with array lengths similar to production use cases (e.g., 1000-10000 for intraday data, 250-1000 for daily data)

2. **Sufficient iterations**: Use enough loops to minimize timing variance (typically 100-1000 iterations for stable results)

3. **Warm-up runs**: Consider discarding the first few iterations to account for cache warming

4. **Consistent environment**: Run tests on the same machine with minimal background processes

5. **Multiple runs**: Execute the test multiple times and report mean/median/variance

### NaN Performance Testing

To test NaN handling performance, modify the script to fill arrays with NaN values:

[tools/perf_talib.py:11-12]()

This tests the performance characteristics of NaN propagation documented in the README:

[README.md:441-449]()

**Sources:** [tools/perf_talib.py:11-12](), [README.md:439-466]()

### Comparative Testing

To compare performance across different versions or configurations:

```bash
# Baseline: numpy arrays
python3 tools/perf_talib.py 10000 1000

# Compare with different data lengths
python3 tools/perf_talib.py 1000 1000    # Short series
python3 tools/perf_talib.py 100000 1000  # Long series

# Compare indicator complexity
# Modify script to test different indicator combinations
```

### Profiling Integration

For detailed profiling, the performance test can be run under Python profilers:

```bash
# Using cProfile
python3 -m cProfile -s cumtime tools/perf_talib.py 10000 100

# Using line_profiler
kernprof -l -v tools/perf_talib.py 10000 100
```

These tools help identify performance bottlenecks in the wrapper layer versus the C library.

**Sources:** [tools/perf_talib.py:1-24]()

## CI/CD Performance Validation

While the primary CI/CD pipeline focuses on functional testing, performance tests can be integrated into the development workflow:

### Local Development

Developers can run performance tests during development:

```bash
# Build the package
make build

# Run performance tests
make perf
```

[Makefile:1-27]()

### CI Integration Considerations

The current CI pipeline ([.github/workflows/tests.yml]()) runs functional tests across Python 3.9-3.14 but does not include performance benchmarks. Performance tests could be added to CI with considerations:

- **Timing variability**: CI runners have variable performance; absolute times are less meaningful
- **Regression detection**: Compare relative performance between commits rather than absolute values
- **Resource limits**: CI environments may have CPU/memory constraints affecting results

**Sources:** [Makefile:1-34](), [.github/workflows/tests.yml:1-50]()

## Visualization and Analysis

The `example.py` script provides visualization capabilities for visual validation of indicator calculations:

[tools/example.py:37-45]()

The plotting function displays:
- Original price data (blue)
- Moving average (green)
- Bollinger Bands (upper, middle, lower in red)
- KAMA adaptive moving average (green)

This visual output helps validate that indicators are calculating correctly and can reveal performance-related issues like unexpected NaN propagation or calculation errors.

```mermaid
graph LR
    subgraph "Visualization Pipeline"
        CALC["Calculate Indicators<br/>MA, BBANDS, KAMA"]
        PLOT["pylab.plot<br/>Multiple series"]
        LEGEND["pylab.legend<br/>Label series"]
        SHOW["pylab.show<br/>Display"]
    end
    
    CALC --> PLOT
    PLOT --> LEGEND
    LEGEND --> SHOW
```

**Sources:** [tools/example.py:37-45]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.gitignore](.gitignore)
- [COPYRIGHT](COPYRIGHT)
- [DEVELOPMENT](DEVELOPMENT)
- [LICENSE](LICENSE)
- [Makefile](Makefile)
- [README.md](README.md)

</details>



## Purpose and Scope

This guide covers the process and conventions for contributing to the ta-lib-python project. It includes development setup, code organization, the automated code generation workflow, testing requirements, and the pull request process. 

For building the project from source, see [Building from Source](#5.1). For running the test suite, see [Testing](#5.2). For documentation generation, see [Documentation Generation](#5.4).

---

## Prerequisites

Before contributing, ensure you have the following installed:

| Requirement | Purpose | Installation Notes |
|------------|---------|-------------------|
| **TA-Lib C Library** | Core dependency for wrapper | See [Installation](#1.1) for platform-specific instructions |
| **Python 3.9+** | Development environment | Must match one of the supported versions (3.9-3.14) |
| **Git** | Version control | Clone repository from github.com/ta-lib/ta-lib-python |
| **C Compiler** | Building Cython extensions | gcc/clang on Linux/macOS, MSVC on Windows |
| **Cython** | Extension compilation | Installed automatically via build dependencies |
| **pytest** | Running tests | Installed automatically via build dependencies |

**Sources:** [Makefile:1-34](), [DEVELOPMENT:1-49]()

---

## Development Setup

### Cloning the Repository

```bash
git clone git://github.com/ta-lib/ta-lib-python.git
cd ta-lib-python
```

### Building the Project

The development workflow uses the `Makefile` to orchestrate common tasks:

```bash
# Build in development mode (editable install)
make build

# Run the test suite
make test

# Clean build artifacts
make clean
```

The `make build` command executes `python3 -m pip install --use-pep517 -e .`, which creates an editable installation where changes to Python files are immediately reflected without reinstallation.

### Available Make Targets

```mermaid
graph LR
    subgraph "Development Commands"
        BUILD["make build<br/>Install in dev mode"]
        TEST["make test<br/>Run pytest suite"]
        GENERATE["make generate<br/>Regenerate .pxi files"]
        CLEAN["make clean<br/>Remove artifacts"]
        CYTHON["make cython<br/>Compile .pyx manually"]
        PERF["make perf<br/>Run performance tests"]
        SDIST["make sdist<br/>Build source dist"]
    end
    
    subgraph "Generated Files"
        FUNC_PXI["talib/_func.pxi"]
        STREAM_PXI["talib/_stream.pxi"]
    end
    
    subgraph "Build Artifacts"
        SO["talib/_ta_lib.so"]
        EGG["*.egg-info"]
        BUILD_DIR["build/"]
    end
    
    BUILD --> SO
    BUILD --> EGG
    BUILD --> BUILD_DIR
    
    GENERATE --> FUNC_PXI
    GENERATE --> STREAM_PXI
    
    CLEAN -.removes.-> SO
    CLEAN -.removes.-> EGG
    CLEAN -.removes.-> BUILD_DIR
    
    TEST --> BUILD
```

**Sources:** [Makefile:1-34](), [DEVELOPMENT:1-20]()

---

## Project File Structure

Understanding the organization of key files is essential for contributors:

```mermaid
graph TB
    subgraph "Repository Root"
        MAKEFILE["Makefile<br/>Build commands"]
        SETUP["setup.py<br/>Extension config"]
        PYPROJECT["pyproject.toml<br/>PEP-517 metadata"]
        CHANGELOG["CHANGELOG<br/>Version history"]
        DEVELOPMENT["DEVELOPMENT<br/>Dev guide"]
    end
    
    subgraph "talib/ Package"
        INIT["__init__.py<br/>Module entry point"]
        TA_LIB["_ta_lib.pyx<br/>Main Cython module"]
        COMMON["_common.pxi<br/>Shared utilities"]
        ABSTRACT["_abstract.pxi<br/>Abstract API"]
    end
    
    subgraph "Generated Files (Do Not Edit)"
        FUNC["_func.pxi<br/>~150 batch functions<br/>AUTO-GENERATED"]
        STREAM["_stream.pxi<br/>~150 stream functions<br/>AUTO-GENERATED"]
    end
    
    subgraph "tools/ Scripts"
        GEN_FUNC["generate_func.py<br/>Creates _func.pxi"]
        GEN_STREAM["generate_stream.py<br/>Creates _stream.pxi"]
        PERF["perf_talib.py<br/>Performance testing"]
    end
    
    subgraph "tests/ Suite"
        TEST_FILES["test_*.py<br/>pytest test cases"]
    end
    
    subgraph "Build System"
        WHEELS_YML[".github/workflows/<br/>wheels.yml"]
        TESTS_YML[".github/workflows/<br/>tests.yml"]
    end
    
    MAKEFILE --> GEN_FUNC
    MAKEFILE --> GEN_STREAM
    
    GEN_FUNC --> FUNC
    GEN_STREAM --> STREAM
    
    TA_LIB --> COMMON
    TA_LIB --> ABSTRACT
    TA_LIB --> FUNC
    TA_LIB --> STREAM
    
    SETUP --> TA_LIB
```

### Files You Should Edit

| File | Purpose | When to Modify |
|------|---------|----------------|
| `talib/_common.pxi` | Shared validation and utilities | Adding new validation logic |
| `talib/_abstract.pxi` | Abstract API implementation | Enhancing Function class features |
| `talib/__init__.py` | Module initialization | Adding new exports or module-level functions |
| `tests/test_*.py` | Test cases | Adding tests for new features or bug fixes |
| `setup.py` | Build configuration | Changing compilation flags or dependencies |
| `CHANGELOG` | Version history | Documenting changes for releases |

### Files You Should NOT Edit Directly

| File | Why | How to Update |
|------|-----|---------------|
| `talib/_func.pxi` | Auto-generated from C headers | Run `make generate` |
| `talib/_stream.pxi` | Auto-generated from C headers | Run `make generate` |
| `talib/_ta_lib.c` | Cython compiler output | Automatically created during build |

**Sources:** [DEVELOPMENT:21-46](), [talib/_ta_lib.pyx](), [Makefile:9-15]()

---

## Code Generation Workflow

The project uses automated code generation to maintain synchronization with the TA-Lib C library. This is a critical aspect of the architecture that prevents manual maintenance of ~150 function wrappers.

```mermaid
graph TB
    subgraph "TA-Lib C Library"
        HEADERS["ta_func.h<br/>Function signatures<br/>Parameter types<br/>Input/output specs"]
    end
    
    subgraph "Generator Scripts"
        GEN_FUNC["tools/generate_func.py<br/>1. Parse ta_func.h<br/>2. Extract function metadata<br/>3. Generate Cython wrappers"]
        GEN_STREAM["tools/generate_stream.py<br/>1. Parse ta_func.h<br/>2. Create scalar versions<br/>3. Generate stream wrappers"]
    end
    
    subgraph "Generated Interface Files"
        FUNC_PXI["talib/_func.pxi<br/>Batch functions<br/>Array inputs/outputs<br/>NaN handling<br/>Type conversion"]
        STREAM_PXI["talib/_stream.pxi<br/>Stream functions<br/>Scalar output<br/>Latest value only"]
    end
    
    subgraph "Manual Integration"
        TA_LIB["talib/_ta_lib.pyx<br/>include _func.pxi<br/>include _stream.pxi"]
        INIT["talib/__init__.py<br/>Expose func/stream APIs"]
    end
    
    HEADERS --> GEN_FUNC
    HEADERS --> GEN_STREAM
    
    GEN_FUNC -->|stdout redirect| FUNC_PXI
    GEN_STREAM -->|stdout redirect| STREAM_PXI
    
    FUNC_PXI --> TA_LIB
    STREAM_PXI --> TA_LIB
    
    TA_LIB --> INIT
```

### Running Code Generation

```bash
# Regenerate both .pxi files
make generate

# Or generate individually
python3 tools/generate_func.py > talib/_func.pxi
python3 tools/generate_stream.py > talib/_stream.pxi
```

**When to regenerate:**
- After upgrading the TA-Lib C library version
- When adding support for new indicators in TA-Lib
- After modifying the generator script templates

**Sources:** [Makefile:9-15](), [DEVELOPMENT:29-45](), [tools/generate_func.py](), [tools/generate_stream.py]()

---

## Contribution Areas

### 1. Bug Fixes

Common areas for bug fixes include:

- **Input validation errors** in [talib/_common.pxi]()
- **Type conversion issues** in the `_wrapper` decorator in [talib/__init__.py]()
- **Platform-specific build failures** in [setup.py]()
- **Pandas/Polars compatibility** as these libraries evolve

### 2. Adding New Indicators

If TA-Lib C library adds new indicators, the process is:

1. Update your local TA-Lib C library to the new version
2. Run `make generate` to regenerate interface files
3. Add test cases in `tests/` for the new indicators
4. Update documentation
5. Update [CHANGELOG]() with `[NEW]: Adding indicators X, Y, Z`

**Example from changelog:** [CHANGELOG:52]() shows adding ACCBANDS, AVGDEV, IMI

### 3. Documentation Improvements

Documentation can be improved in:

- Docstrings in generated functions
- Example usage in `tools/` or `tests/`
- README.md updates
- Wiki contributions

### 4. Platform Support

Contributions for new platforms or architecture support:

- Modify [setup.py]() to add library search paths
- Update [.github/workflows/wheels.yml]() for CI/CD
- Test on target platform
- Document platform-specific requirements

**Sources:** [CHANGELOG:1-395](), [DEVELOPMENT:47-49]()

---

## Coding Conventions

### Cython Style

When modifying `.pxi` or `.pyx` files:

```cython
# Use explicit type declarations
cdef int retCode
cdef int outBegIdx
cdef int outNBElement

# Use numpy array types
cdef np.ndarray output

# Check return codes
if retCode != 0:
    raise Exception("TA-Lib Error")
```

### Python Style

Follow PEP 8 for Python code:

- Use 4 spaces for indentation
- Maximum line length: 120 characters
- Use descriptive variable names
- Add type hints where beneficial

### Testing Requirements

Every contribution should include tests:

```python
# tests/test_func.py
def test_SMA():
    result = talib.SMA(close, timeperiod=30)
    assert result is not None
    assert len(result) == len(close)
```

**Sources:** [talib/_common.pxi](), [talib/_abstract.pxi](), [tests/]()

---

## Testing Guidelines

### Running Tests

```bash
# Run all tests
make test

# Run specific test file
pytest tests/test_func.py

# Run with verbose output
pytest -v tests/

# Run specific test function
pytest tests/test_func.py::test_SMA
```

### Test Coverage Areas

```mermaid
graph TB
    subgraph "Test Suite Organization"
        FUNC_TESTS["tests/test_func.py<br/>Function API tests<br/>All ~150 indicators"]
        ABSTRACT_TESTS["tests/test_abstract.py<br/>Abstract API tests<br/>Function class behavior"]
        STREAM_TESTS["tests/test_stream.py<br/>Streaming API tests<br/>Scalar output validation"]
        DATA_TESTS["tests/test_pandas.py<br/>tests/test_polars.py<br/>Data type compatibility"]
    end
    
    subgraph "Test Data"
        FIXTURES["Test fixtures<br/>Sample OHLCV arrays<br/>Edge cases (NaN, zeros)"]
    end
    
    subgraph "CI Matrix"
        PYTHON_VERSIONS["Python 3.9-3.14"]
        PLATFORMS["Linux, Windows, macOS"]
        NUMPY["NumPy 2.x"]
    end
    
    FIXTURES --> FUNC_TESTS
    FIXTURES --> ABSTRACT_TESTS
    FIXTURES --> STREAM_TESTS
    FIXTURES --> DATA_TESTS
    
    FUNC_TESTS --> PYTHON_VERSIONS
    ABSTRACT_TESTS --> PYTHON_VERSIONS
    STREAM_TESTS --> PYTHON_VERSIONS
    DATA_TESTS --> PYTHON_VERSIONS
```

### Writing New Tests

When adding new functionality, include tests that verify:

1. **Correct output values** for known inputs
2. **Error handling** for invalid inputs
3. **Type compatibility** with NumPy, Pandas, and Polars
4. **Edge cases** like all-NaN inputs, zero-length arrays
5. **Thread safety** for Abstract API modifications

**Sources:** [Makefile:29-30](), [DEVELOPMENT:19](), [tests/]()

---

## Submitting Pull Requests

### Branch Naming

Use descriptive branch names:

```
fix/pandas-index-handling
feature/add-new-indicator-xyz
docs/improve-installation-guide
test/increase-coverage-abstract-api
```

### Commit Messages

Follow conventional commit style:

```
[FIX]: Fix pandas index handling in _wrapper decorator

- Preserve original index after TA-Lib calculation
- Add test case for multi-level index
- Closes #123
```

```
[NEW]: Add support for XYZ indicator

- Update TA-Lib C library to v0.6.x
- Run make generate to add XYZ wrappers
- Add comprehensive tests
- Update documentation
```

Common prefixes from [CHANGELOG]():
- `[FIX]:` Bug fixes
- `[NEW]:` New features or indicators
- `[DOC]:` Documentation improvements
- `[BUG]:` Critical bug fixes requiring immediate attention

### Pull Request Process

```mermaid
graph LR
    subgraph "Contributor Workflow"
        FORK["1. Fork repository"]
        BRANCH["2. Create feature branch"]
        CODE["3. Make changes"]
        TEST["4. Run tests locally"]
        COMMIT["5. Commit with clear message"]
        PUSH["6. Push to fork"]
        PR["7. Create Pull Request"]
    end
    
    subgraph "CI/CD Verification"
        LINUX_CI["Linux tests<br/>Python 3.9-3.14"]
        WIN_CI["Windows tests"]
        MAC_CI["macOS tests"]
        WHEEL_BUILD["Wheel builds<br/>7 platforms"]
    end
    
    subgraph "Review Process"
        REVIEW["Code review"]
        CHANGES["Address feedback"]
        APPROVE["Approval"]
        MERGE["Merge to main"]
    end
    
    FORK --> BRANCH
    BRANCH --> CODE
    CODE --> TEST
    TEST --> COMMIT
    COMMIT --> PUSH
    PUSH --> PR
    
    PR --> LINUX_CI
    PR --> WIN_CI
    PR --> MAC_CI
    PR --> WHEEL_BUILD
    
    LINUX_CI --> REVIEW
    WIN_CI --> REVIEW
    MAC_CI --> REVIEW
    WHEEL_BUILD --> REVIEW
    
    REVIEW --> CHANGES
    CHANGES --> COMMIT
    REVIEW --> APPROVE
    APPROVE --> MERGE
```

### PR Description Template

```markdown
## Description
Brief description of changes

## Motivation
Why this change is needed

## Changes Made
- List specific changes
- Include file paths

## Testing
- [ ] All existing tests pass
- [ ] New tests added for new functionality
- [ ] Tested on Linux/Windows/macOS (if applicable)

## Checklist
- [ ] CHANGELOG updated
- [ ] Documentation updated (if applicable)
- [ ] Code follows project conventions
- [ ] Commit messages follow [PREFIX]: format
```

**Sources:** [CHANGELOG:1-395](), [.github/workflows/tests.yml](), [.github/workflows/wheels.yml]()

---

## Release Process Overview

While most contributors won't perform releases, understanding the process is helpful:

### Version Numbering

The project follows semantic versioning with three active branches:

| Version Branch | TA-Lib C Version | NumPy Version | Status |
|---------------|------------------|---------------|--------|
| 0.4.x | 0.4.0 | 1.x | Legacy support |
| 0.5.x | 0.4.0 | 2.x | Stable |
| 0.6.x | 0.6.x | 2.x | Current development |

### Release Artifacts

```mermaid
graph TB
    subgraph "Release Artifacts"
        SDIST["Source Distribution<br/>.tar.gz<br/>Requires C library"]
        WHEELS["Binary Wheels<br/>Platform-specific<br/>.whl files"]
    end
    
    subgraph "Distribution Channels"
        PYPI["PyPI<br/>pip install TA-Lib"]
        CONDA["conda-forge<br/>conda install ta-lib"]
        GITHUB["GitHub Releases<br/>Release notes + artifacts"]
    end
    
    SDIST --> PYPI
    WHEELS --> PYPI
    
    SDIST --> GITHUB
    WHEELS --> GITHUB
    
    PYPI -.mirrored to.-> CONDA
```

### Platform Matrix for Binary Wheels

Starting from v0.6.5, binary wheels are built for:

- **Linux**: x86_64, arm64, aarch64 (manylinux, musllinux)
- **Windows**: AMD64, x86, ARM64
- **macOS**: x86_64, ARM64 (Apple Silicon)

This eliminates the need for users to compile from source or install the TA-Lib C library separately.

**Sources:** [CHANGELOG:28-36](), [.github/workflows/wheels.yml](), [pyproject.toml]()

---

## Best Practices Summary

| Practice | Rationale |
|----------|-----------|
| **Always run `make test` before submitting** | Ensures no regressions |
| **Never edit `_func.pxi` or `_stream.pxi` directly** | They're auto-generated; changes will be lost |
| **Update CHANGELOG for all changes** | Maintains version history transparency |
| **Include tests with all PRs** | Prevents future breakage |
| **Test with pandas and polars if modifying `_wrapper`** | Ensures data type compatibility |
| **Check CI results before requesting review** | Saves reviewer time |
| **Use descriptive commit messages with prefixes** | Makes history searchable |
| **Document platform-specific code** | Helps future maintainers |

**Sources:** [DEVELOPMENT:1-49](), [Makefile:1-34](), [CHANGELOG:1-395]()

---

# Page: Documentation Generation

# Documentation Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [docs/abstract.md](docs/abstract.md)
- [docs/generate_html_pages.py](docs/generate_html_pages.py)
- [docs/index.md](docs/index.md)
- [docs/install.md](docs/install.md)
- [tests/conftest.py](tests/conftest.py)

</details>



This document describes the automated documentation generation system that creates the HTML documentation website from markdown source files and function metadata. The system uses the Abstract API to introspect function information and generates comprehensive reference documentation for all 150+ technical indicators.

For information about building the library itself, see [Building from Source](#5.1). For details about the Abstract API used for introspection, see [Abstract API](#3.2).

## Overview

The documentation generation system consists of two main phases:

1. **Markdown Generation**: Automated generation of function group documentation by introspecting the Abstract API
2. **HTML Conversion**: Conversion of markdown files to styled HTML pages with syntax highlighting

The entire process is orchestrated by the `generate_html_pages.py` script, which produces a static documentation website suitable for hosting on GitHub Pages.

Sources: [docs/generate_html_pages.py:1-256]()

## Documentation Generation Workflow

```mermaid
graph TB
    subgraph "Phase 1: Markdown Generation"
        TALIB["talib module<br/>get_function_groups()"]
        ABSTRACT["talib.abstract.Function<br/>info, parameters, display_name"]
        TADOC["tadoc.org<br/>External documentation links"]
        
        GEN_GROUPS["generate_groups_markdown()<br/>Function"]
        GET_GROUPS["get_groups_markdown()<br/>Function"]
        GET_LINKS["get_doc_links()<br/>Function"]
        
        MD_FILES["Function Group Markdown Files<br/>func_groups/*.md"]
    end
    
    subgraph "Phase 2: HTML Conversion"
        MD_SOURCE["Markdown Source Files<br/>*.md"]
        RENDERER["_get_markdown_renderer()<br/>PygmentsHighlighter"]
        MISTUNE["mistune.Markdown<br/>Parser"]
        PYGMENTS["pygments<br/>Syntax highlighting"]
        
        CONVERT["run_convert_to_html()<br/>Function"]
        HTML_FILES["HTML Documentation<br/>html/*.html"]
    end
    
    subgraph "Templates"
        HEADER_TPL["HEADER constant<br/>HTML header template"]
        FOOTER_TPL["FOOTER constant<br/>HTML footer template"]
    end
    
    TALIB --> GET_GROUPS
    ABSTRACT --> GET_GROUPS
    TADOC --> GET_LINKS
    GET_LINKS --> GET_GROUPS
    
    GET_GROUPS --> GEN_GROUPS
    GEN_GROUPS --> MD_FILES
    
    MD_FILES --> MD_SOURCE
    MD_SOURCE --> CONVERT
    RENDERER --> CONVERT
    MISTUNE --> RENDERER
    PYGMENTS --> RENDERER
    
    HEADER_TPL --> CONVERT
    FOOTER_TPL --> CONVERT
    
    CONVERT --> HTML_FILES
    
    style TALIB fill:#f9f9f9
    style ABSTRACT fill:#f9f9f9
    style MD_FILES fill:#e8f4f8
    style HTML_FILES fill:#e8f8e8
```

**Workflow Description**: The documentation generation follows a two-phase pipeline. In Phase 1, the system queries the `talib` module for all function groups and uses the Abstract API's `Function` class to introspect each indicator's metadata (inputs, outputs, parameters, descriptions). It also fetches external documentation links from tadoc.org. This metadata is formatted into markdown files, one per function group. In Phase 2, all markdown files (both generated and hand-written) are converted to HTML using a custom mistune renderer that integrates Pygments for syntax highlighting. The HTML pages are wrapped with header and footer templates to create a complete static website.

Sources: [docs/generate_html_pages.py:120-256]()

## Core Components

### Main Script Structure

The `generate_html_pages.py` script defines several constants and functions that work together to produce documentation:

| Component | Type | Purpose |
|-----------|------|---------|
| `INPUT_DIR` | Constant | Source directory containing markdown files |
| `FUNCTION_GROUPS_DIR` | Constant | Output directory for generated function group markdown |
| `OUTPUT_DIR` | Constant | Output directory for final HTML files |
| `HEADER` | Constant | HTML template for page header (lines 36-71) |
| `FOOTER` | Constant | HTML template for page footer (lines 73-89) |
| `generate_groups_markdown()` | Function | Entry point for markdown generation |
| `get_groups_markdown()` | Function | Core logic for generating function documentation |
| `get_doc_links()` | Function | Fetches external documentation URLs |
| `run_convert_to_html()` | Function | Converts all markdown to HTML |
| `_get_markdown_renderer()` | Function | Creates custom mistune renderer |

Sources: [docs/generate_html_pages.py:31-89](), [docs/generate_html_pages.py:92-256]()

### Markdown Generation Components

```mermaid
graph LR
    subgraph "Function Introspection"
        FUNC_CLASS["Function class<br/>from talib.abstract"]
        INFO_DICT["info dictionary<br/>input_names, parameters<br/>output_names, display_name"]
        FLAGS["function_flags<br/>unstable period detection"]
    end
    
    subgraph "Documentation Builder"
        GET_GROUPS["get_groups_markdown()"]
        UNPLURALIZE["unpluralize()<br/>helper function"]
        FORMAT["String formatting<br/>Code blocks, headers"]
    end
    
    subgraph "External Resources"
        DOC_LINKS["get_doc_links()"]
        TADOC_HTML[".tadoc.org.html<br/>cached HTML"]
        BEAUTIFULSOUP["BeautifulSoup<br/>HTML parsing"]
    end
    
    subgraph "Output"
        GROUP_DICT["Dictionary<br/>group_name -> markdown"]
        MD_FILE["*.md files<br/>One per function group"]
    end
    
    FUNC_CLASS --> INFO_DICT
    FUNC_CLASS --> FLAGS
    INFO_DICT --> GET_GROUPS
    FLAGS --> GET_GROUPS
    
    TADOC_HTML --> BEAUTIFULSOUP
    BEAUTIFULSOUP --> DOC_LINKS
    DOC_LINKS --> GET_GROUPS
    
    UNPLURALIZE --> GET_GROUPS
    GET_GROUPS --> FORMAT
    FORMAT --> GROUP_DICT
    GROUP_DICT --> MD_FILE
    
    style FUNC_CLASS fill:#f9f9f9
    style INFO_DICT fill:#f9f9f9
    style GROUP_DICT fill:#e8f4f8
    style MD_FILE fill:#e8f8e8
```

**Component Interaction**: The markdown generation process centers around the `get_groups_markdown()` function, which iterates through all function groups obtained from `talib.get_function_groups()`. For each function, it instantiates a `Function` object from the Abstract API and extracts metadata from its `info` dictionary. This includes input names, parameter defaults, output names, and display names. The function also checks for special flags like unstable periods. External documentation links are fetched from tadoc.org using BeautifulSoup to parse the cached HTML. All this information is formatted into markdown syntax with code blocks showing function signatures, and the results are stored in a dictionary keyed by function group name.

Sources: [docs/generate_html_pages.py:129-191](), [docs/generate_html_pages.py:96-119]()

## Function Metadata Introspection

The documentation system heavily relies on the Abstract API's introspection capabilities to automatically generate accurate documentation for all indicators.

### Information Extracted per Function

```python
# Example introspection for a function
from talib.abstract import Function

f = Function('SMA')

# Extracted metadata:
# - f.info['display_name'] -> "Simple Moving Average"
# - f.info['input_names'] -> dict of input parameter names
# - f.info['parameters'] -> dict of parameter names and defaults
# - f.info['output_names'] -> list of output names
# - f.function_flags -> special flags (e.g., unstable period)
```

The system uses this metadata to generate function signatures with proper parameter names and default values:

```python
# Generated documentation format:
output = SMA(close, timeperiod=30)
```

Sources: [docs/generate_html_pages.py:146-185]()

### Input Name Resolution

The system handles different input patterns intelligently:

| Input Type | Resolution Strategy | Example |
|------------|-------------------|---------|
| Single price input | Uses default 'close' | `SMA(close, timeperiod=30)` |
| Multiple prices | Lists all required inputs | `STOCH(high, low, close, ...)` |
| Price + prices | Combines both | Shows all required inputs |

Sources: [docs/generate_html_pages.py:148-158]()

## HTML Conversion Pipeline

### Custom Markdown Renderer

```mermaid
graph TB
    subgraph "Markdown Parsing"
        MD_INPUT["Markdown input<br/>*.md files"]
        MISTUNE_BASE["mistune.Markdown"]
    end
    
    subgraph "Custom Renderer"
        PYGMENTS_HIGHLIGHTER["PygmentsHighlighter<br/>extends mistune.HTMLRenderer"]
        BLOCK_CODE["block_code() method<br/>override"]
        
        LEXER["get_lexer_by_name()<br/>pygments.lexers"]
        FORMATTER["HtmlFormatter<br/>classprefix='highlight '"]
        HIGHLIGHT["highlight()<br/>pygments function"]
    end
    
    subgraph "Output Processing"
        HTML_OUTPUT["Raw HTML"]
        LINK_FIX["Replace .md -> .html"]
        TEMPLATE["Wrap with HEADER/FOOTER"]
        FINAL_HTML["Complete HTML page"]
    end
    
    MD_INPUT --> MISTUNE_BASE
    MISTUNE_BASE --> PYGMENTS_HIGHLIGHTER
    
    PYGMENTS_HIGHLIGHTER --> BLOCK_CODE
    BLOCK_CODE --> LEXER
    LEXER --> FORMATTER
    FORMATTER --> HIGHLIGHT
    HIGHLIGHT --> HTML_OUTPUT
    
    HTML_OUTPUT --> LINK_FIX
    LINK_FIX --> TEMPLATE
    TEMPLATE --> FINAL_HTML
    
    style PYGMENTS_HIGHLIGHTER fill:#f9f9f9
    style FINAL_HTML fill:#e8f8e8
```

**Rendering Process**: The `_get_markdown_renderer()` function creates a custom mistune renderer by subclassing `mistune.HTMLRenderer` and overriding the `block_code()` method. When a code block is encountered, the method uses Pygments to apply syntax highlighting based on the language identifier (e.g., `python`). The Pygments `HtmlFormatter` is configured with a class prefix of `'highlight '` to match the CSS stylesheet. All HTML output is then post-processed to convert `.md` links to `.html` links and wrapped with the HTML header and footer templates.

Sources: [docs/generate_html_pages.py:208-218](), [docs/generate_html_pages.py:220-249]()

## File Organization

The documentation system uses a well-defined directory structure:

```
docs/
├── generate_html_pages.py       # Main generation script
├── index.md                      # Homepage markdown
├── doc_index.md                  # Documentation index
├── install.md                    # Installation guide
├── func.md                       # Function API docs
├── funcs.md                      # Function list
├── abstract.md                   # Abstract API docs
├── func_groups/                  # Generated function group docs
│   ├── overlap_studies.md
│   ├── momentum_indicators.md
│   ├── volume_indicators.md
│   ├── volatility_indicators.md
│   ├── cycle_indicators.md
│   ├── price_transform.md
│   ├── pattern_recognition.md
│   └── statistic_functions.md
├── .tadoc.org.html              # Cached tadoc.org page
└── html/                         # Generated HTML output
    ├── index.html
    ├── doc_index.html
    ├── install.html
    ├── func.html
    ├── funcs.html
    ├── abstract.html
    ├── func_groups/
    │   ├── overlap_studies.html
    │   ├── momentum_indicators.html
    │   └── ...
    └── stylesheets/
        └── pygments_style.css    # Syntax highlighting styles
```

Sources: [docs/generate_html_pages.py:31-33](), [docs/generate_html_pages.py:193-205]()

## Documentation Generation Process

### Step-by-Step Workflow

1. **Generate Function Group Markdown**
   ```bash
   # Called from generate_html_pages.py
   generate_groups_markdown()  # Creates func_groups/*.md
   ```
   - Queries `talib.get_function_groups()` for all indicator groups
   - For each group, iterates through all functions
   - Uses `Function(func_name)` to introspect metadata
   - Formats markdown with function signatures and descriptions
   - Saves one `.md` file per function group

2. **Fetch External Documentation Links**
   ```bash
   # Fetches or loads cached tadoc.org page
   get_doc_links()  # Returns dict of func_name -> URL
   ```
   - Downloads tadoc.org homepage (or uses cached `.tadoc.org.html`)
   - Parses HTML with BeautifulSoup to find indicator links
   - Extracts function names and URLs
   - Returns mapping for inclusion in generated docs

3. **Convert All Markdown to HTML**
   ```bash
   # Main conversion process
   run_convert_to_html(output_dir)
   ```
   - Gets list of all markdown files (hand-written + generated)
   - Creates custom mistune renderer with Pygments support
   - Converts each markdown file to HTML with syntax highlighting
   - Post-processes links (`.md` → `.html`)
   - Wraps with HTML header and footer templates
   - Adjusts relative paths for nested directories
   - Writes final HTML files to output directory

Sources: [docs/generate_html_pages.py:121-127](), [docs/generate_html_pages.py:96-119](), [docs/generate_html_pages.py:220-249]()

## Usage

### Generating Documentation

The script can be run from the command line:

```bash
# Generate to default output directory (docs/html/)
python docs/generate_html_pages.py

# Generate to custom output directory
python docs/generate_html_pages.py /path/to/output/dir
```

The script performs both phases automatically:
1. Generates/updates function group markdown files
2. Converts all markdown to HTML

Sources: [docs/generate_html_pages.py:251-256]()

### Generating Syntax Highlighting Styles

The documentation uses Pygments for code syntax highlighting. To generate or customize the CSS stylesheet:

```bash
# Generate stylesheet with a specific style
pygmentize -f html -S [STYLE_NAME] -a .highlight > stylesheets/pygments_style.css

# List available styles in Python:
# >>> from pygments import styles
# >>> sorted(styles.get_all_styles())
```

Popular styles include `default`, `lovelace`, and `xcode`.

Sources: [docs/generate_html_pages.py:7-14]()

## Generated Documentation Structure

### Function Group Pages

Each function group page includes:

- **Group Header**: Category name (e.g., "Momentum Indicator Functions")
- **Function Sections**: One per function with:
  - Function name and display name
  - Code block showing signature with parameters and defaults
  - Link to external tadoc.org documentation (if available)
  - Unstable period warning (if applicable)
- **Navigation Links**: Back to documentation index and function group list

Example generated markdown structure:

```markdown
# Momentum Indicator Functions

### RSI - Relative Strength Index
output = RSI(close, timeperiod=14)

Learn more about the Relative Strength Index at [tadoc.org](...).

### MACD - Moving Average Convergence/Divergence
macd, macdsignal, macdhist = MACD(close, fastperiod=12, slowperiod=26, signalperiod=9)

Learn more about the Moving Average Convergence/Divergence at [tadoc.org](...).
```

Sources: [docs/generate_html_pages.py:142-189]()

## Integration with Build System

While the documentation generation is independent of the library build process, it's typically run as part of the release workflow to ensure documentation stays synchronized with the codebase.

The Makefile does not include a documentation target, but one could be added:

```makefile
# Example target (not in actual Makefile)
docs:
    python docs/generate_html_pages.py
```

The documentation should be regenerated whenever:
- Function signatures change
- New indicators are added
- Documentation markdown files are updated
- The Abstract API's introspection metadata changes

Sources: [Makefile:1-34]()

## Dependencies

The documentation generation system requires several Python libraries:

| Library | Purpose | Usage |
|---------|---------|-------|
| `mistune` | Markdown parsing | Converts markdown to HTML |
| `pygments` | Syntax highlighting | Highlights code blocks |
| `beautifulsoup4` | HTML parsing | Extracts links from tadoc.org |
| `talib` | Function introspection | Uses Abstract API for metadata |

These dependencies are separate from the core library dependencies and are only needed for documentation generation, not for using the library.

Sources: [docs/generate_html_pages.py:20-28]()

## Customization Points

### HTML Templates

The `HEADER` and `FOOTER` constants define the HTML structure for all pages. These can be customized to:
- Change page styling
- Add navigation menus
- Include analytics
- Modify branding

The header includes:
- Meta tags and CSS links
- Navigation menu with Home and Documentation links
- Project title and description
- Download links for source archives

Sources: [docs/generate_html_pages.py:36-89]()

### Markdown Formatting

The `get_groups_markdown()` function controls how function documentation is formatted. Customization options include:
- Function signature format
- Section headers
- Code block styling
- External link formatting
- Warning messages for special cases

Sources: [docs/generate_html_pages.py:129-191]()

### File Selection

The `get_markdown_file_paths()` function defines which markdown files are processed. Add or remove files from the returned list to include/exclude documentation pages:

```python
file_names = [
    'index.md',
    'doc_index.md',
    'install.md',
    'func.md',
    'funcs.md',
    'abstract.md',
]
file_names.extend(
    ['func_groups/%s' % x for x in os.listdir(FUNCTION_GROUPS_DIR) if x.endswith('.md')]
)
```

Sources: [docs/generate_html_pages.py:193-206]()