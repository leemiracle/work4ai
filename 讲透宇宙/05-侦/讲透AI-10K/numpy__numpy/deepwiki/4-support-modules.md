<!-- source: DeepWiki mcp.deepwiki.com · repo numpy/numpy · page 4 Support Modules · fetched 2026-11-19 -->

# Support Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/check-warnings/msvc-allowed-warnings.txt](.github/check-warnings/msvc-allowed-warnings.txt)
- [doc/postprocess.py](doc/postprocess.py)
- [numpy/__config__.py.in](numpy/__config__.py.in)
- [numpy/f2py/auxfuncs.py](numpy/f2py/auxfuncs.py)
- [numpy/f2py/capi_maps.py](numpy/f2py/capi_maps.py)
- [numpy/f2py/cb_rules.py](numpy/f2py/cb_rules.py)
- [numpy/f2py/cfuncs.py](numpy/f2py/cfuncs.py)
- [numpy/f2py/common_rules.py](numpy/f2py/common_rules.py)
- [numpy/f2py/crackfortran.py](numpy/f2py/crackfortran.py)
- [numpy/f2py/f2py2e.py](numpy/f2py/f2py2e.py)
- [numpy/f2py/f90mod_rules.py](numpy/f2py/f90mod_rules.py)
- [numpy/f2py/func2subr.py](numpy/f2py/func2subr.py)
- [numpy/f2py/rules.py](numpy/f2py/rules.py)
- [numpy/f2py/src/fortranobject.c](numpy/f2py/src/fortranobject.c)
- [numpy/f2py/src/fortranobject.h](numpy/f2py/src/fortranobject.h)
- [numpy/f2py/symbolic.py](numpy/f2py/symbolic.py)
- [numpy/f2py/tests/src/array_from_pyobj/wrapmodule.c](numpy/f2py/tests/src/array_from_pyobj/wrapmodule.c)
- [numpy/f2py/tests/src/inplace/foo.f](numpy/f2py/tests/src/inplace/foo.f)
- [numpy/f2py/tests/test_inplace.py](numpy/f2py/tests/test_inplace.py)
- [numpy/f2py/tests/test_symbolic.py](numpy/f2py/tests/test_symbolic.py)
- [numpy/f2py/use_rules.py](numpy/f2py/use_rules.py)
- [numpy/fft/_helper.py](numpy/fft/_helper.py)
- [numpy/fft/_pocketfft.py](numpy/fft/_pocketfft.py)
- [numpy/fft/_pocketfft_umath.cpp](numpy/fft/_pocketfft_umath.cpp)
- [numpy/fft/tests/test_pocketfft.py](numpy/fft/tests/test_pocketfft.py)
- [numpy/lib/_datasource.py](numpy/lib/_datasource.py)
- [numpy/lib/_iotools.py](numpy/lib/_iotools.py)
- [numpy/lib/_npyio_impl.py](numpy/lib/_npyio_impl.py)
- [numpy/lib/_polynomial_impl.py](numpy/lib/_polynomial_impl.py)
- [numpy/lib/format.py](numpy/lib/format.py)
- [numpy/lib/npyio.py](numpy/lib/npyio.py)
- [numpy/lib/recfunctions.py](numpy/lib/recfunctions.py)
- [numpy/lib/tests/test__datasource.py](numpy/lib/tests/test__datasource.py)
- [numpy/lib/tests/test__iotools.py](numpy/lib/tests/test__iotools.py)
- [numpy/lib/tests/test_format.py](numpy/lib/tests/test_format.py)
- [numpy/lib/tests/test_io.py](numpy/lib/tests/test_io.py)
- [numpy/lib/tests/test_loadtxt.py](numpy/lib/tests/test_loadtxt.py)
- [numpy/lib/tests/test_recfunctions.py](numpy/lib/tests/test_recfunctions.py)
- [numpy/lib/tests/test_utils.py](numpy/lib/tests/test_utils.py)
- [numpy/random/_bounded_integers.pxd.in](numpy/random/_bounded_integers.pxd.in)
- [numpy/random/_bounded_integers.pyx.in](numpy/random/_bounded_integers.pyx.in)
- [numpy/random/_common.pxd](numpy/random/_common.pxd)
- [numpy/random/_common.pyx](numpy/random/_common.pyx)
- [numpy/random/_generator.pyx](numpy/random/_generator.pyx)
- [numpy/random/bit_generator.pxd](numpy/random/bit_generator.pxd)
- [numpy/random/bit_generator.pyx](numpy/random/bit_generator.pyx)
- [numpy/random/include/legacy-distributions.h](numpy/random/include/legacy-distributions.h)
- [numpy/random/mtrand.pyx](numpy/random/mtrand.pyx)
- [numpy/random/src/distributions/distributions.c](numpy/random/src/distributions/distributions.c)
- [numpy/random/src/distributions/random_hypergeometric.c](numpy/random/src/distributions/random_hypergeometric.c)
- [numpy/random/src/legacy/legacy-distributions.c](numpy/random/src/legacy/legacy-distributions.c)
- [numpy/random/tests/test_generator_mt19937.py](numpy/random/tests/test_generator_mt19937.py)
- [numpy/random/tests/test_generator_mt19937_regressions.py](numpy/random/tests/test_generator_mt19937_regressions.py)
- [numpy/random/tests/test_random.py](numpy/random/tests/test_random.py)
- [numpy/random/tests/test_randomstate.py](numpy/random/tests/test_randomstate.py)
- [numpy/random/tests/test_randomstate_regression.py](numpy/random/tests/test_randomstate_regression.py)
- [numpy/random/tests/test_regression.py](numpy/random/tests/test_regression.py)
- [numpy/random/tests/test_seed_sequence.py](numpy/random/tests/test_seed_sequence.py)

</details>



NumPy provides several additional modules beyond its core array implementation and mathematical functions. These support modules extend NumPy with specialized functionality for input/output operations, random number generation, Fortran code interfacing, Fast Fourier Transforms (FFT), and polynomial arithmetic.

For information about the core array implementation, see [Core Array Implementation](#2), and for array operations and mathematical functions, see [Array Operations and Mathematical Functions](#3).

## Overview of Support Modules

NumPy's support modules provide additional capabilities that complement the core array functionality:

1.  **Input/Output Operations** - Tools for saving and loading arrays in binary and text formats.
2.  **Random Number Generation** - Modern and legacy facilities for stochastic simulations.
3.  **Fortran Interfacing (F2PY)** - Bridge for calling Fortran routines from Python.
4.  **FFT and Polynomials** - Specialized mathematical domains for signal processing and algebra.

Title: Support Module Architecture
```mermaid
graph TD
    subgraph "NumPy Support Modules"
        io["I/O Operations
            - Binary .npy/.npz
            - Text loadtxt/genfromtxt"]
        random["Random Number Generation
                - BitGenerators
                - Distributions"]
        f2py["F2PY
              - Fortran Wrapping
              - Extension Building"]  
        math_ext["FFT & Polynomials
                 - PocketFFT
                 - Polynomial Classes"]
    end
    
    core["Core NumPy Array"]
    
    core --> io
    core --> random
    core --> f2py
    core --> math_ext
```

Sources: [numpy/lib/npyio.py:1-2](), [numpy/random/_generator.pyx:142-158](), [numpy/f2py/f2py2e.py:1-30](), [numpy/lib/recfunctions.py:1-24]()

## Input/Output Operations

NumPy provides a comprehensive set of functions for saving and loading array data. The primary binary formats are `.npy` (single array) and `.npz` (zipped archive of multiple arrays).

### Key I/O Capabilities

| Function | Purpose | File Path |
| :--- | :--- | :--- |
| `save`, `savez` | Save arrays to binary `.npy` or `.npz` | [numpy/lib/tests/test_io.py:192-202]() |
| `load` | Load arrays from binary files | [numpy/lib/tests/test_io.py:122-122]() |
| `NpzFile` | Interface for loading multiple arrays from `.npz` | [numpy/lib/_npyio_impl.py:1-2]() |
| `DataSource` | Transparently load local or remote files | [numpy/lib/_npyio_impl.py:1-2]() |

The `NpzFile` class acts as a lazy-loading dictionary for `.npz` archives [numpy/lib/npyio.py:1-1](). For complex structured data, `numpy.lib.recfunctions` provides utilities like `recursive_fill_fields` and `get_names` [numpy/lib/recfunctions.py:32-133]() to manipulate array schemas.

For details, see [Input/Output Operations](#4.1).

Sources: [numpy/lib/npyio.py:1-2](), [numpy/lib/format.py:1-24](), [numpy/lib/recfunctions.py:1-24](), [numpy/lib/tests/test_io.py:85-132]()

## Random Number Generation

The `numpy.random` module uses a tiered architecture separating the generation of random bits from the transformation into probability distributions.

### Modern Infrastructure
The modern interface centers on the `Generator` class [numpy/random/_generator.pyx:142-189](), which is initialized with a `BitGenerator` such as `PCG64` [numpy/random/_generator.pyx:23-23]().

Title: Random Generation Data Flow
```mermaid
graph LR
    subgraph "Code Entity Space"
        Seed["SeedSequence"] --> BG["PCG64 (BitGenerator)"]
        BG --> Gen["Generator"]
        Gen --> Dist["standard_normal()"]
    end
    subgraph "Natural Language Space"
        S["Entropy Source"] --> Algo["Core Algorithm"]
        Algo --> User["User Interface"]
        User --> Out["Random Values"]
    end
    Gen -.-> User
    BG -.-> Algo
```

### Legacy Support
The `RandomState` class [numpy/random/mtrand.pyx:121-156]() provides backward compatibility for the legacy Mersenne Twister (`MT19937`) implementation [numpy/random/mtrand.pyx:19-19]().

For details, see [Random Number Generation](#4.2).

Sources: [numpy/random/_generator.pyx:142-205](), [numpy/random/mtrand.pyx:121-160](), [numpy/random/tests/test_random.py:19-57]()

## Fortran to Python Interface (F2PY)

F2PY is a build tool and library for creating Python C/API extensions from Fortran code. It "cracks" Fortran source files to determine signatures and generates wrapper code.

### Core Components
*   **crackfortran**: Scans Fortran code to extract declarations into a dictionary structure known as a `postlist` [numpy/f2py/crackfortran.py:33-41]().
*   **rules**: Defines how Fortran types map to C/API calls and generates the module body [numpy/f2py/rules.py:162-240]().
*   **f2py2e**: The main entry point for the command-line tool, orchestrating the conversion and build backends [numpy/f2py/f2py2e.py:40-125]().

Title: F2PY Transformation Pipeline
```mermaid
flowchart TD
    F["Fortran Source (.f90/.f77)"] --> Crack["crackfortran.py"]
    Crack --> Sign["Signature (.pyf)"]
    Sign --> Rules["rules.py / cfuncs.py"]
    Rules --> C["C Wrapper (.c)"]
    C --> Mod["Python Extension (.so/.pyd)"]
```

For details, see [Fortran to Python Interface (F2PY)](#4.3).

Sources: [numpy/f2py/f2py2e.py:1-30](), [numpy/f2py/crackfortran.py:1-138](), [numpy/f2py/rules.py:1-48](), [numpy/f2py/cfuncs.py:32-51]()

## FFT and Polynomial Modules

These modules provide specialized mathematical tools that leverage the core array system for high-performance computing.

### Fast Fourier Transform (FFT)
NumPy includes an FFT implementation based on `pocketfft` [numpy/fft/_pocketfft.py:1-10](). It provides functions for 1D and n-dimensional discrete Fourier transforms, utilizing a C++ backend for performance [numpy/fft/_pocketfft_umath.cpp:1-20]().

### Polynomial Package
The `numpy.polynomial` package provides a class-based interface for various polynomial series. This infrastructure is defined in `_polybase.py` and implemented across specific series:
*   `Polynomial`: Standard power series.
*   `Chebyshev`: Chebyshev T-series.
*   `Legendre`, `Hermite`, `Laguerre`: Classical orthogonal polynomials.

These classes handle domain scaling and numerical stability more robustly than the legacy `poly1d` interface [numpy/lib/_polynomial_impl.py:1-30]().

For details, see [FFT and Polynomial Modules](#4.4).

Sources: [numpy/fft/_pocketfft.py:1-20](), [numpy/fft/_pocketfft_umath.cpp:1-20](), [numpy/lib/_polynomial_impl.py:1-50]()

---

