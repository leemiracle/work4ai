<!-- source: DeepWiki mcp.deepwiki.com · repo explosion/spaCy · page 5 Build & Distribution · fetched 2026-11-19 -->

# Build & Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/spacy_universe_alert.py](.github/spacy_universe_alert.py)
- [.github/workflows/cibuildwheel.yml](.github/workflows/cibuildwheel.yml)
- [.github/workflows/explosionbot.yml](.github/workflows/explosionbot.yml)
- [.github/workflows/issue-manager.yml](.github/workflows/issue-manager.yml)
- [.github/workflows/lock.yml](.github/workflows/lock.yml)
- [.github/workflows/spacy_universe_alert.yml](.github/workflows/spacy_universe_alert.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.github/workflows/universe_validation.yml](.github/workflows/universe_validation.yml)
- [MANIFEST.in](MANIFEST.in)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)
- [spacy/about.py](spacy/about.py)
- [spacy/cli/convert.py](spacy/cli/convert.py)
- [spacy/cli/download.py](spacy/cli/download.py)
- [spacy/cli/evaluate.py](spacy/cli/evaluate.py)
- [spacy/cli/info.py](spacy/cli/info.py)
- [spacy/cli/package.py](spacy/cli/package.py)
- [spacy/cli/profile.py](spacy/cli/profile.py)
- [spacy/cli/validate.py](spacy/cli/validate.py)
- [spacy/compat.py](spacy/compat.py)

</details>



This document covers the systems responsible for building, packaging, and distributing the spaCy library. It explains how spaCy's Python and Cython code is compiled into platform-specific binary wheels, how dependencies are managed, and how the automated CI/CD pipeline publishes releases to PyPI. This includes the build system configuration, Cython compilation, multi-platform wheel generation, and the automated release workflow.

For details on packaging trained models (not the library itself), see [Model Packaging](#5.2). For information on the build system implementation details, see [Build System](#5.1). For CI/CD workflow specifics, see [CI/CD Pipeline](#5.3).

## Build & Distribution Architecture

The spaCy build and distribution process transforms source code into installable Python packages through multiple stages. The system handles Cython compilation, platform-specific optimization, and automated multi-platform builds.

```mermaid
graph TB
    subgraph "Source Code"
        PythonSrc["Python Modules<br/>spacy/**/*.py"]
        CythonSrc["Cython Modules<br/>spacy/**/*.pyx"]
        Headers["Header Files<br/>*.pxd, *.pxi"]
        Configs["Config Files<br/>setup.py<br/>setup.cfg<br/>pyproject.toml"]
    end
    
    subgraph "Build Configuration"
        SetupPy["setup.py<br/>setup_package()"]
        PyProject["pyproject.toml<br/>[build-system]"]
        SetupCfg["setup.cfg<br/>[metadata][options]"]
        About["spacy/about.py<br/>__version__"]
    end
    
    subgraph "Compilation Stage"
        Cythonize["Cythonize<br/>*.pyx → *.cpp"]
        CompileExt["build_ext_subclass<br/>C++ Compilation"]
        LinkLibs["Link Extensions<br/>*.so / *.pyd"]
    end
    
    subgraph "Artifacts"
        SourceDist["Source Distribution<br/>spacy-X.Y.Z.tar.gz"]
        BinaryWheel["Binary Wheels<br/>spacy-X.Y.Z-*.whl"]
    end
    
    subgraph "Distribution"
        PyPI["PyPI<br/>pypi.org/project/spacy"]
    end
    
    PythonSrc --> SetupPy
    CythonSrc --> SetupPy
    Headers --> SetupPy
    Configs --> SetupPy
    
    About --> SetupPy
    PyProject --> SetupPy
    SetupCfg --> SetupPy
    
    SetupPy --> Cythonize
    Cythonize --> CompileExt
    CompileExt --> LinkLibs
    
    LinkLibs --> SourceDist
    LinkLibs --> BinaryWheel
    
    SourceDist --> PyPI
    BinaryWheel --> PyPI
```

**Build & Distribution Architecture**

The build process starts with source code (Python, Cython, and headers) combined with configuration files. The `setup_package()` function in [setup.py:167-217]() orchestrates compilation through `cythonize` and `build_ext_subclass`, producing source distributions and binary wheels that are published to PyPI.

Sources: [setup.py:167-217](), [pyproject.toml:1-11](), [setup.cfg:1-71]()

## Build System Entry Point

The build system is defined in [setup.py:167-217](), which serves as the entry point for all build operations. The `setup_package()` function orchestrates the build process.

| Component | Purpose | Key Functions |
|-----------|---------|---------------|
| `setup_package()` | Main build orchestrator | Initializes version info, copies files, configures extensions [setup.py:167-217]() |
| `build_ext_subclass` | Custom build command | Applies platform-specific compiler flags, handles parallel builds [setup.py:105-111]() |
| `write_git_info_py()` | Version tracking | Embeds git commit hash in build [setup.py:116-157]() |
| `clean()` | Cleanup utility | Removes compiled artifacts (`.so`, `.cpp`, `.html`) [setup.py:160-164]() |

The build configuration specifies 70 Cython modules in `MOD_NAMES` [setup.py:24-70]() that must be compiled, including core components like `spacy.tokens.doc` [setup.py:58](), `spacy.vocab` [setup.py:30](), `spacy.tokenizer` [setup.py:55](), and pipeline components like `spacy.pipeline.dep_parser` [setup.py:37]() and `spacy.pipeline.ner` [setup.py:41]().

Sources: [setup.py:24-70](), [setup.py:105-111](), [setup.py:116-157](), [setup.py:167-217]()

## Dependency Management

spaCy's dependencies are specified across multiple configuration files to handle different build stages and runtime requirements.

```mermaid
graph LR
    subgraph "Build-Time Dependencies"
        BuildReq["pyproject.toml<br/>[build-system]<br/>requires"]
        SetupReq["setup.cfg<br/>setup_requires"]
    end
    
    subgraph "Core Dependencies"
        Cython["cython>=3.0,<4.0"]
        Numpy["numpy>=2.0.0,<3.0.0"]
        OurLibs["cymem, preshed,<br/>murmurhash, thinc"]
    end
    
    subgraph "Runtime Dependencies"
        InstallReq["setup.cfg<br/>install_requires"]
        RequirementsTxt["requirements.txt"]
    end
    
    subgraph "Optional Dependencies"
        ExtrasReq["setup.cfg<br/>[options.extras_require]"]
        CUDA["cuda, cuda12x"]
        Transformers["transformers"]
        Languages["ja, ko, th"]
    end
    
    BuildReq --> Cython
    BuildReq --> Numpy
    BuildReq --> OurLibs
    
    SetupReq --> Cython
    SetupReq --> Numpy
    SetupReq --> OurLibs
    
    Cython --> InstallReq
    OurLibs --> InstallReq
    
    InstallReq --> RequirementsTxt
    
    ExtrasReq --> CUDA
    ExtrasReq --> Transformers
    ExtrasReq --> Languages
```

**Dependency Configuration Flow**

Dependencies are organized by usage context. Build-time dependencies in `pyproject.toml` [pyproject.toml:2-10]() are needed before compilation begins. Runtime dependencies in `setup.cfg` [setup.cfg:46-70]() are installed when users run `pip install spacy`. Optional extras provide GPU support, transformer integration, and language-specific tokenizers.

### Build-Time Dependencies

Build-time dependencies are specified in [pyproject.toml:1-11]():

- **setuptools**: Build backend
- **cython>=3.0,<4.0**: Cython compiler for `.pyx` files
- **numpy>=2.0.0,<3.0.0**: Required for C extension compilation (headers)
- **cymem, preshed, murmurhash, thinc**: spaCy's C extension libraries, needed for compilation

These dependencies must be installed before `setup.py` executes, as enforced by PEP 517/518 build isolation.

### Runtime Dependencies

Runtime dependencies are specified in [setup.cfg:46-70]() under `install_requires`:

| Dependency Category | Packages | Purpose |
|---------------------|----------|---------|
| **Core Cython Libraries** | `cymem`, `preshed`, `murmurhash` | Memory pools, hash tables, string hashing [setup.cfg:50-52]() |
| **ML Framework** | `thinc>=8.3.12,<8.4.0` | Neural network backend [setup.cfg:53]() |
| **Utilities** | `wasabi`, `srsly`, `catalogue` | Logging, serialization, function registry [setup.cfg:54-56]() |
| **CLI/Config** | `typer`, `weasel`, `jinja2`, `confection` | CLI, project management, templates, config [setup.cfg:57-67]() |
| **Data Processing** | `numpy`, `tqdm`, `requests` | Array operations, progress bars, HTTP [setup.cfg:61-65]() |
| **Validation** | `pydantic>=2.0.0,<3.0.0` | Configuration validation [setup.cfg:66]() |

### Optional Dependencies

Optional dependencies in [setup.cfg:76-128]() enable additional functionality:

- **CUDA Support** (`cuda`, `cuda12x`): GPU acceleration via CuPy [setup.cfg:81-116]()
- **Transformers** (`transformers`): Integration with `spacy-transformers` [setup.cfg:79-80]()
- **Apple Silicon** (`apple`): Optimized operations via `thinc-apple-ops` [setup.cfg:119-120]()
- **Language-Specific** (`ja`, `ko`, `th`): Japanese (SudachiPy), Korean (Natto-py), Thai (PyThaiNLP) tokenizers [setup.cfg:122-128]()

Sources: [pyproject.toml:1-11](), [setup.cfg:46-128](), [requirements.txt:1-40]()

## Cython Compilation Process

spaCy uses Cython extensively for performance-critical code. The compilation process transforms `.pyx` files into platform-specific binary extensions.

```mermaid
graph TB
    subgraph "Cython Source Files"
        PYX["*.pyx Files<br/>70 modules listed<br/>in MOD_NAMES"]
        PXD["*.pxd Headers<br/>Type definitions"]
        PXI["*.pxi Includes<br/>Shared code"]
    end
    
    subgraph "Cythonize Stage"
        CythonCompiler["cythonize()<br/>from Cython.Build"]
        Directives["COMPILER_DIRECTIVES<br/>language_level: -3<br/>embedsignature: True"]
        Options["Options.docstrings = True"]
    end
    
    subgraph "C++ Generation"
        CPP["*.cpp Files<br/>Generated C++ code"]
        IncludeDirs["Include Directories<br/>numpy.get_include()<br/>get_path('include')"]
    end
    
    subgraph "Platform Compilation"
        MSVC["MSVC Compiler<br/>/Ox /EHsc"]
        GCC["GCC/Clang<br/>-O2 -std=c++11"]
        CompileArgs["COMPILE_OPTIONS<br/>LINK_OPTIONS"]
    end
    
    subgraph "Binary Extensions"
        LinuxSO["*.so (Linux)"]
        MacOSSO["*.so (macOS)"]
        WinPYD["*.pyd (Windows)"]
    end
    
    PYX --> CythonCompiler
    PXD --> CythonCompiler
    PXI --> CythonCompiler
    
    Directives --> CythonCompiler
    Options --> CythonCompiler
    
    CythonCompiler --> CPP
    IncludeDirs --> CPP
    
    CPP --> MSVC
    CPP --> GCC
    CompileArgs --> MSVC
    CompileArgs --> GCC
    
    MSVC --> WinPYD
    GCC --> LinuxSO
    GCC --> MacOSSO
```

**Cython Compilation Pipeline**

The compilation starts with Cython source files (`.pyx`, `.pxd`, `.pxi`) processed by `cythonize()` [setup.py:208]() with specific compiler directives [setup.py:77-82](). This generates C++ code that is then compiled with platform-specific compilers (MSVC on Windows, GCC/Clang on Unix) to produce binary extensions.

### Compiler Configuration

The build system configures compiler behavior through several dictionaries in [setup.py:71-82]():

**Compile Options** (`COMPILE_OPTIONS` [setup.py:71-75]()):
- **MSVC**: `/Ox` (maximum optimization), `/EHsc` (exception handling)
- **GCC/Clang/Other**: `-O2` (optimization level 2), `-Wno-strict-prototypes`, `-Wno-unused-function`

**Link Options** (`LINK_OPTIONS` [setup.py:76]()):
- MSVC/MinGW: `-std=c++11` (C++11 standard required)

**Compiler Directives** (`COMPILER_DIRECTIVES` [setup.py:77-82]()):
- `language_level: -3`: Use Python 3 semantics
- `embedsignature: True`: Include function signatures in docstrings
- `annotation_typing: False`: Disable type annotation processing
- `profile: sys.version_info < (3, 12)`: Enable profiling for Python < 3.12

The `build_ext_subclass` class in [setup.py:105-111]() applies these options and supports parallel compilation via the `SPACY_NUM_BUILD_JOBS` environment variable [setup.py:107-108]().

### Extension Module Setup

Each Cython module is configured as an `Extension` object in [setup.py:197-206]():

```python
for name in MOD_NAMES:
    mod_path = name.replace(".", "/") + ".pyx"
    ext = Extension(
        name,
        [mod_path],
        language="c++",
        include_dirs=include_dirs,
        extra_compile_args=["-std=c++11"],
    )
    ext_modules.append(ext)
```

The `spacy.matcher.levenshtein` module receives special treatment in [setup.py:186-196](), as it includes a C source file `polyleven.c` and uses C (not C++) as its language.

Sources: [setup.py:71-111](), [setup.py:186-206]()

## Version Management

spaCy embeds version information from multiple sources to track releases and builds.

| File | Purpose | Key Information |
|------|---------|-----------------|
| `spacy/about.py` | Release version | `__version__ = "3.8.16"` [spacy/about.py:3]() |
| `spacy/git_info.py` | Build commit hash | `GIT_VERSION` (generated at build time) [setup.py:151]() |
| `setup.cfg` | Package metadata | Author, license, classifiers, Python version support [setup.cfg:1-34]() |

The `write_git_info_py()` function in [setup.py:116-157]() generates `spacy/git_info.py` at build time:

1. Attempts to run `git rev-parse --short HEAD` to get current commit [setup.py:134]()
2. Falls back to reading existing `git_info.py` if building from source distribution [setup.py:141]()
3. Writes `GIT_VERSION` constant to `spacy/git_info.py` [setup.py:153-157]()

Version constraints for Python are specified in [setup.cfg:34](): `python_requires = >=3.9,<3.15`, with wheel builds supporting Python 3.9-3.14 as indicated by classifiers in [setup.cfg:20-25]().

Sources: [spacy/about.py:1-5](), [setup.py:116-157](), [setup.cfg:20-34]()

## Multi-Platform Build Configuration

spaCy supports multiple operating systems and Python versions through automated wheel builds. Configuration is managed in [pyproject.toml:13-63]().

### cibuildwheel Configuration

The `[tool.cibuildwheel]` section configures automated multi-platform builds:

```mermaid
graph TB
    subgraph "Build Configuration"
        BuildSpec["build = '*'<br/>Build all platforms"]
        SkipSpec["skip patterns<br/>cp39* *-win32 *i686*<br/>cp3??t-* *cp310-win_arm64"]
        Archs["archs = ['native']"]
    end
    
    subgraph "Platform Images"
        ManyLinux["manylinux_2_28<br/>x86_64, aarch64"]
        MuslLinux["musllinux_1_2<br/>Alpine-based"]
        MacOS["macOS<br/>native compiler"]
        Windows["Windows<br/>MSVC"]
    end
    
    subgraph "Build Environment"
        Constraints["PIP_CONSTRAINT =<br/>build-constraints.txt"]
        BeforeBuild["pip install -r requirements.txt<br/>python setup.py clean"]
        BeforeAll["Install Rust toolchain"]
    end
    
    subgraph "Wheel Repair"
        AuditWheel["auditwheel (Linux)<br/>Bundle shared libraries"]
        DelocateWheel["delocate-wheel (macOS)<br/>Fix library paths"]
    end
    
    BuildSpec --> ManyLinux
    BuildSpec --> MuslLinux
    BuildSpec --> MacOS
    BuildSpec --> Windows
    
    SkipSpec --> ManyLinux
    SkipSpec --> Windows
    
    Constraints --> BeforeBuild
    BeforeAll --> BeforeBuild
    
    ManyLinux --> AuditWheel
    MacOS --> DelocateWheel
```

**Multi-Platform Build Flow**

cibuildwheel builds wheels for multiple platforms using Docker containers (Linux), native compilers (macOS/Windows), and specific base images. The configuration skips certain platforms (Python 3.9, 32-bit Windows, i686 architectures) [pyproject.toml:15]() and repairs wheels to bundle dependencies.

### Build Matrix

| Setting | Value | Purpose |
|---------|-------|---------|
| `build` | `"*"` | Build for all available platforms [pyproject.toml:14]() |
| `skip` | `"cp39* *-win32 *i686* cp3??t-* *cp310-win_arm64"` | Skip specific Python/Arch combinations [pyproject.toml:15]() |
| `archs` | `["native"]` | Build for native architecture only [pyproject.toml:18]() |
| `dependency-versions` | `"pinned"` | Use exact versions from constraints [pyproject.toml:22]() |

### Container Images

For Linux builds, [pyproject.toml:39-54]() specifies container images:

- **manylinux_2_28**: Used for `x86_64` and `aarch64` [pyproject.toml:41-43]().
- **manylinux2014**: Used for `i686`, `ppc64le`, `s390x` [pyproject.toml:42-48]().
- **musllinux_1_2**: Used for Alpine-based distributions across multiple architectures [pyproject.toml:50-54]().

### Build Lifecycle Hooks

[pyproject.toml:28-29]() defines hooks executed during builds:

- `before-all`: Installs Rust toolchain via `rustup.rs` [pyproject.toml:28]()
- `before-build`: Installs `requirements.txt` and runs `setup.py clean` [pyproject.toml:29]()

### Wheel Repair Commands

Platform-specific wheel repair ensures binary dependencies are bundled:

- **Linux** [pyproject.toml:57](): `auditwheel repair -w {dest_dir} {wheel}`
- **macOS** [pyproject.toml:60](): `delocate-wheel --require-archs {delocate_archs} -w {dest_dir} -v {wheel}`

Sources: [pyproject.toml:13-63]()

## CI/CD Workflow

spaCy uses GitHub Actions workflows to automate builds and releases.

```mermaid
graph TB
    subgraph "Triggers"
        Push["Push to branches"]
        PR["Pull Request"]
    end
    
    subgraph "Test Workflow"
        TestsYML[".github/workflows/tests.yml"]
        ValidateJob["Validate Job<br/>Ruff format/isort"]
        TestJob["Test Job<br/>Multi-OS / Multi-Python"]
    end
    
    subgraph "Test Steps"
        Checkout["Checkout Code"]
        InstallDeps["Install dependencies<br/>requirements.txt"]
        BuildSdist["Build sdist<br/>python -m build --sdist"]
        InstallSdist["Install from sdist<br/>pip install dist/*.tar.gz"]
        RunPytest["Run CPU tests<br/>pytest --pyargs spacy"]
    end
    
    Push --> TestsYML
    PR --> TestsYML
    
    TestsYML --> ValidateJob
    ValidateJob --> TestJob
    
    TestJob --> Checkout
    Checkout --> InstallDeps
    InstallDeps --> BuildSdist
    BuildSdist --> InstallSdist
    InstallSdist --> RunPytest
```

**CI/CD Test Pipeline**

The test process involves validation (linting) and functional testing across Ubuntu, Windows, and macOS for Python 3.10 through 3.14 [.github/workflows/tests.yml:53-54](). It verifies the integrity of the build by creating a source distribution (sdist), installing from it, and running the full test suite [.github/workflows/tests.yml:72-160]().

### Build Constraints and Reproducibility

The build environment variable `PIP_CONSTRAINT = "build-constraints.txt"` in [pyproject.toml:23]() ensures reproducible builds by pinning dependency versions during wheel compilation.

The `SPACY_NUM_BUILD_JOBS` environment variable in [setup.py:107-108]() controls parallel compilation. This is used in the test workflow to speed up installation from source distributions [.github/workflows/tests.yml:95]().

Sources: [pyproject.toml:23](), [setup.py:107-108](), [.github/workflows/tests.yml:1-167]()

## Entry Points and CLI Registration

The CLI command `spacy` is registered as a console script in [setup.cfg:72-74]():

```ini
[options.entry_points]
console_scripts =
    spacy = spacy.cli:setup_cli
```

This makes the `spacy` command available system-wide after installation, calling the `setup_cli()` function from the `spacy.cli` module. For details on CLI commands, see [Command Line Interface](#4.1).

Sources: [setup.cfg:72-74]()

---

