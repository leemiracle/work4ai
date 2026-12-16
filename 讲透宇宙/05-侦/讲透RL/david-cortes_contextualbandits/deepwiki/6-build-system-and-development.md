<!-- source: DeepWiki mcp.deepwiki.com · repo david-cortes/contextualbandits · page 6 Build System and Development · fetched 2026-12-07 -->

# Build System and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



This document covers the build system architecture, compilation pipeline, and development setup for the contextualbandits package. It focuses on the custom build configuration that enables cross-platform compilation of high-performance Cython extensions with automatic compiler optimization detection.

For detailed build configuration mechanics, see [Build Configuration](#6.1). For package structure and distribution setup, see [Package Structure and Distribution](#6.2). For dependency management and environment requirements, see [Dependencies and Requirements](#6.3).

## Build System Overview

The contextualbandits package uses a sophisticated custom build system built on top of setuptools and Cython. The build process is designed to automatically detect and apply optimal compiler flags across different platforms while managing multiple compiled extensions for numerical performance.

The build system consists of three main components:
- **Build Configuration**: Custom `build_ext_subclass` with automatic optimization detection
- **Extension Modules**: Three Cython extensions providing numerical operations
- **Dependency Management**: Modern pyproject.toml configuration with legacy setup.py support

## Compilation Pipeline

### Build Process Flow

```mermaid
flowchart TD
    pyproject["pyproject.toml<br/>Build Dependencies"]
    setup_py["setup.py<br/>Custom Build Logic"]
    
    subgraph "Source Files"
        pyx_files["*.pyx Files<br/>linreg_double.pyx<br/>linreg_float.pyx<br/>_cy_utils.pyx"]
        py_files["*.py Files<br/>Python Modules"]
    end
    
    subgraph "build_ext_subclass"
        compiler_detect["Compiler Detection<br/>MSVC vs GCC/Clang"]
        optimization["Optimization Detection<br/>check_cflags_contain_arch()<br/>add_march_native()"]
        openmp["OpenMP Detection<br/>add_openmp_linkage()"]
    end
    
    subgraph "Platform-Specific Compilation"
        msvc["MSVC Compilation<br/>/O2 /openmp"]
        unix["Unix Compilation<br/>-O3 -march=native -fopenmp"]
    end
    
    subgraph "Extension Modules"
        linreg_double["_wrapper_double<br/>Double precision linear regression"]
        linreg_float["_wrapper_float<br/>Float precision linear regression"]
        cy_utils["_cy_utils<br/>C++ numerical utilities"]
    end
    
    pyproject --> setup_py
    setup_py --> pyx_files
    setup_py --> compiler_detect
    
    compiler_detect --> optimization
    optimization --> openmp
    
    openmp -->|"MSVC"| msvc
    openmp -->|"GCC/Clang"| unix
    
    msvc --> linreg_double
    msvc --> linreg_float  
    msvc --> cy_utils
    
    unix --> linreg_double
    unix --> linreg_float
    unix --> cy_utils
```

Sources: [setup.py:1-203](), [pyproject.toml:1-3]()

### Compiler Optimization Detection

The build system implements sophisticated compiler capability detection through the `build_ext_subclass`. This custom class extends setuptools' `build_ext` to automatically determine optimal compilation flags:

```mermaid
flowchart TD
    build_extensions["build_extensions()"]
    
    subgraph "Compiler Type Detection"
        msvc_check["compiler_type == 'msvc'"]
        unix_path["Non-MSVC Compilation"]
    end
    
    subgraph "Architecture Flag Detection"
        env_check["check_cflags_contain_arch()<br/>check_cxxflags_contain_arch()"]
        dont_set["check_for_variable_dont_set_march()"]
        add_march["add_march_native()"]
    end
    
    subgraph "OpenMP Detection"
        test_compile["test_supports_compile_arg()"]
        omp_variants["-fopenmp<br/>-fopenmp=libomp<br/>-Xclang -fopenmp<br/>-qopenmp<br/>-xopenmp"]
        apple_specific["Apple-specific Logic<br/>Homebrew libomp detection"]
    end
    
    build_extensions --> msvc_check
    build_extensions --> unix_path
    
    unix_path --> env_check
    unix_path --> dont_set
    env_check -->|"No arch flags found"| add_march
    dont_set -->|"DONT_SET_MARCH not set"| add_march
    
    unix_path --> test_compile
    test_compile --> omp_variants
    test_compile --> apple_specific
```

Sources: [setup.py:19-37](), [setup.py:39-74](), [setup.py:75-130]()

## Cross-Platform Compilation Handling

The build system handles three distinct compilation scenarios:

### MSVC (Windows) Compilation
For Microsoft Visual C++ compiler, the system applies:
- `/O2` optimization flag
- `/openmp` for OpenMP support
- Standard C++ compilation without additional architecture detection

### Unix-like System Compilation  
For GCC/Clang compilers, the system implements:
- Architecture optimization detection via `add_march_native()`
- Complex OpenMP linkage detection via `add_openmp_linkage()`
- `-O3` optimization with conditional `-march=native`

### Apple-Specific Handling
The build system includes specialized logic for macOS:
- Homebrew libomp detection using `brew --prefix libomp`
- Clang-specific OpenMP flags (`-Xclang -fopenmp`)
- Multiple fallback paths for different OpenMP installations

Sources: [setup.py:21-37](), [setup.py:66-74](), [setup.py:81-113]()

## Extension Module Configuration

The package builds three Cython extensions, each serving specific numerical computation needs:

| Extension | Source File | Language | Purpose |
|-----------|-------------|----------|---------|
| `contextualbandits.linreg._wrapper_double` | `linreg_double.pyx` | Cython | Double-precision linear regression |
| `contextualbandits.linreg._wrapper_float` | `linreg_float.pyx` | Cython | Single-precision linear regression |
| `contextualbandits._cy_utils` | `_cy_utils.pyx` | C++ | High-performance numerical utilities |

### Extension Build Configuration

```mermaid
flowchart LR
    subgraph "Extension Definitions"
        ext_double["_wrapper_double<br/>linreg_double.pyx"]
        ext_float["_wrapper_float<br/>linreg_float.pyx"] 
        ext_utils["_cy_utils<br/>_cy_utils.pyx<br/>language='c++'"]
    end
    
    subgraph "Build Configuration"
        numpy_include["include_dirs=[np.get_include()]"]
        cpp_std["extra_compile_args+=['-std=c++11']"]
        optimization["extra_compile_args+=['-O3']"]
    end
    
    subgraph "Platform-Specific Flags"
        march_native["-march=native"]
        openmp_flags["-fopenmp"]
        msvc_flags["/O2 /openmp"]
    end
    
    ext_double --> numpy_include
    ext_float --> numpy_include
    ext_utils --> numpy_include
    ext_utils --> cpp_std
    
    numpy_include --> optimization
    optimization --> march_native
    optimization --> openmp_flags
    optimization --> msvc_flags
```

Sources: [setup.py:192-202](), [setup.py:29-36]()

## Development Environment Setup

### Build Dependencies
The package specifies build-time dependencies in `pyproject.toml`:
- `cython>=3.1.0` for Cython compilation
- `setuptools` and `wheel` for packaging
- `numpy>=2.0.0` for C API headers
- `scipy` for additional numerical libraries

### Runtime Dependencies
Core runtime dependencies specified in `setup.py`:
- `numpy>=1.17`
- `scipy` 
- `pandas>=0.25.0`
- `scikit-learn>=0.22`
- `joblib>=0.13`
- `cython`

### Compiler Testing Infrastructure
The build system includes a comprehensive compiler testing framework via `test_supports_compile_arg()`:

```mermaid
flowchart TD
    test_start["test_supports_compile_arg(comm, with_omp, with_c_comp)"]
    
    subgraph "Test File Creation"
        temp_file["Create temporary .cpp file<br/>contextualbandits_compiler_testing.cpp"]
        basic_code["Basic: int main() {return 0;}"]
        omp_code["OpenMP: #include <omp.h>"]
    end
    
    subgraph "Compilation Test"
        cpp_test["Test C++ compiler"]
        c_test["Test C compiler (if with_c_comp)"]
        subprocess_run["subprocess.run() compilation"]
    end
    
    subgraph "Result Evaluation"
        returncode["Check returncode == EXIT_SUCCESS"]
        cleanup["Remove temporary file"]
        return_result["Return boolean success"]
    end
    
    test_start --> temp_file
    temp_file --> basic_code
    temp_file -->|"with_omp=True"| omp_code
    
    basic_code --> cpp_test
    omp_code --> cpp_test
    cpp_test --> c_test
    c_test --> subprocess_run
    
    subprocess_run --> returncode
    returncode --> cleanup
    cleanup --> return_result
```

Sources: [setup.py:131-171]()

This build system enables the contextualbandits package to achieve high performance across different platforms while maintaining compatibility with various compiler toolchains and optimization levels.

---

